#!/usr/bin/env python3
"""
hi_cube_pipeline.py
===================
Unified 3D 21 cm HI data-cube analysis pipeline for Physics Commons PC-5805 (PC-005805):
  1. 3D smooth-and-clip source masking (2x beam FWHM, 2.5 sigma_sm, >=3 consecutive channels).
  2. Moment 0/1/2 maps, deconvolved sigma_LOS, A_morph, i_morph, and R_HI.
  3. Blind global kinematic geometry fit (PA, i_kin, v_sys, V_0, R_t; plus x_c, y_c in kin_blind)
     via pseudo-Huber MAP with gentle morphological inclination prior (zero ground-truth leakage).
  4. 2D tilted-ring extraction, approaching/receding asymmetry A_kin, m'=1,2,3 harmonic
     non-circular power A_NCM, and residual velocity fraction sigma_res / V_max_rot.
  5. 3D self-adjoint beam-smeared forward-model fit (3DBarolo NORM=LOCAL physics, L-BFGS-B).
  6. Iorio et al. (2017) regularized asymmetric-drift correction (ADC).
  7. Automated rotation-curve quality-cut tiers (T0_Resolved, T1_Standard, T2_Strict, T3_Gold)
     and inner/outer bias calibration against known v_ref(r) = sqrt(G M(<r)/r) and v_c,mid(r).

Dependencies: Python 3 standard library, numpy, scipy ONLY.
"""

import math
import numpy as np
from scipy.ndimage import binary_dilation, gaussian_filter, label
from scipy.optimize import least_squares, minimize

from mock_hi_generator import BEAM_OMEGA_FACTOR, FLUX_MASS_CONST, SIGMA_HI_CONST


def build_3d_mask(
    cube: np.ndarray,
    sig_beam_pix: float,
    beam_pix: float,
    prior_center=None,
):
    """
    3D smooth-and-clip masking:
      - Spatially smooth by 2x beam FWHM (sigma = 2 * sig_beam_pix)
      - Threshold at 2.5 * sigma_sm (MAD on outer line-free channels)
      - Retain voxels belonging to runs of >= 3 consecutive channels
      - Keep connected 3D components with smoothed peak >= 3.5 * sigma_sm
        and footprint >= 0.4 * beam area (selecting primary galaxy component)
      - Dilate surviving mask by 1 channel along velocity axis for line wings
    """
    nv, ny, nx = cube.shape
    c64 = np.asarray(cube, dtype=np.float64)

    n_edge = max(3, min(6, nv // 8))
    edge_raw = np.concatenate([c64[:n_edge].ravel(), c64[-n_edge:].ravel()])
    sigma_ch = 1.4826 * float(np.median(np.abs(edge_raw - np.median(edge_raw))))
    sigma_ch = max(sigma_ch, 1e-12)

    c_sm = gaussian_filter(c64, sigma=(0.0, 2.0 * sig_beam_pix, 2.0 * sig_beam_pix), mode="constant")
    edge_sm = np.concatenate([c_sm[:n_edge].ravel(), c_sm[-n_edge:].ravel()])
    sigma_sm = 1.4826 * float(np.median(np.abs(edge_sm - np.median(edge_sm))))
    sigma_sm = max(sigma_sm, 1e-12)

    above = c_sm > (2.5 * sigma_sm)
    # Require >= 3 consecutive channels at each (y, x)
    run3 = np.zeros_like(above)
    if nv >= 3:
        trip = above[:-2] & above[1:-1] & above[2:]
        run3[:-2] |= trip
        run3[1:-1] |= trip
        run3[2:] |= trip

    if not np.any(run3):
        return np.zeros_like(above), sigma_ch, sigma_sm

    # Connected 3D components (26-connectivity)
    lbl, n_comp = label(run3, structure=np.ones((3, 3, 3), dtype=np.int32))
    if n_comp == 0:
        return np.zeros_like(above), sigma_ch, sigma_sm

    n_pix_beam = BEAM_OMEGA_FACTOR * beam_pix * beam_pix
    min_vox = max(int(round(1.5 * n_pix_beam)), 9)

    comps = []
    for cid in range(1, n_comp + 1):
        cm = lbl == cid
        nvox = int(np.sum(cm))
        if nvox < min_vox:
            continue
        peak_sn = float(np.max(c_sm[cm]) / sigma_sm)
        if peak_sn < 3.5:
            continue
        flux = float(np.sum(np.maximum(c64[cm], 0.0)))
        if flux <= 0:
            continue
        # Flux-weighted spatial centroid
        m0_c = np.sum(np.maximum(c64 * cm, 0.0), axis=0)
        tot_m0 = float(np.sum(m0_c))
        if tot_m0 <= 0:
            continue
        yy, xx = np.mgrid[:ny, :nx]
        cx = float(np.sum(m0_c * xx) / tot_m0)
        cy = float(np.sum(m0_c * yy) / tot_m0)
        area = int(np.sum(m0_c > 0))
        if area < max(int(round(0.4 * n_pix_beam)), 4):
            continue
        dist_p = math.hypot(cx - prior_center[0], cy - prior_center[1]) if prior_center is not None else 0.0
        comps.append({"id": cid, "flux": flux, "cx": cx, "cy": cy, "area": area, "dist_p": dist_p, "peak_sn": peak_sn})

    if not comps:
        return np.zeros_like(above), sigma_ch, sigma_sm

    # Identify primary galaxy component
    if prior_center is not None:
        # Prefer bright component close to optical/prior center; if multiple within 6 beams, take brightest
        near = [c for c in comps if c["dist_p"] < max(6.0 * beam_pix, 0.25 * min(nx, ny))]
        prim = max(near, key=lambda c: c["flux"]) if near else min(comps, key=lambda c: c["dist_p"])
    else:
        prim = max(comps, key=lambda c: c["flux"])

    prim_r = math.sqrt(prim["area"] / math.pi)
    keep_ids = {prim["id"]}
    # Also retain nearby emission clouds clearly belonging to the same galaxy (within 1.5*R_prim + 2 beams)
    r_assoc = max(1.6 * prim_r + 2.0 * beam_pix, 4.0 * beam_pix)
    for c in comps:
        if math.hypot(c["cx"] - prim["cx"], c["cy"] - prim["cy"]) <= r_assoc and c["flux"] >= 0.015 * prim["flux"]:
            keep_ids.add(c["id"])

    mask = np.isin(lbl, list(keep_ids))
    # Dilate by 1 channel along velocity axis to include faint line wings
    v_struct = np.zeros((3, 3, 3), dtype=bool)
    v_struct[:, 1, 1] = True
    mask = binary_dilation(mask, structure=v_struct)
    return mask, sigma_ch, sigma_sm


def compute_moments_and_morphology(
    cube: np.ndarray,
    mask: np.ndarray,
    vel: np.ndarray,
    dv: float,
    bmaj_arcsec: float,
    bmin_arcsec: float,
    pix_arcsec: float,
    dist_mpc: float,
    center_xy=None,
):
    """Compute Moments 0, 1, 2, deconvolved sigma_LOS, A_morph, q, i_morph, PA_morph."""
    nv, ny, nx = cube.shape
    c64 = np.asarray(cube, dtype=np.float64)
    c_cl = np.where(mask, np.maximum(c64, 0.0), 0.0)
    m0_sum = np.sum(c_cl, axis=0)
    has_sig = m0_sum > 0.0

    beam_pix_maj = bmaj_arcsec / pix_arcsec
    beam_pix_min = bmin_arcsec / pix_arcsec
    n_pix_beam = BEAM_OMEGA_FACTOR * beam_pix_maj * beam_pix_min
    sig_beam_pix = math.sqrt(beam_pix_maj * beam_pix_min) / 2.354820045
    sig_inst = abs(dv) / 2.354820045

    sigma_obs = SIGMA_HI_CONST * (m0_sum * abs(dv)) / (bmaj_arcsec * bmin_arcsec)
    tot_flux_jy_kms = float(np.sum(m0_sum) * abs(dv) / n_pix_beam)
    m_hi_obs = tot_flux_jy_kms * FLUX_MASS_CONST * (dist_mpc ** 2)

    m1 = np.where(has_sig, np.sum(c_cl * vel[:, None, None], axis=0) / np.maximum(m0_sum, 1e-30), np.nan)
    var_v = np.where(
        has_sig,
        np.sum(c_cl * ((vel[:, None, None] - np.where(has_sig, m1, 0.0)[None, :, :]) ** 2), axis=0) / np.maximum(m0_sum, 1e-30),
        np.nan,
    )
    m2 = np.where(has_sig, np.sqrt(np.maximum(var_v - sig_inst * sig_inst, 1.0)), np.nan)

    # Deconvolved sigma_LOS over Sigma_obs >= 1 Msun/pc^2 (fallback: all masked pixels)
    hi_col = has_sig & (sigma_obs >= 1.0)
    if np.sum(hi_col) >= 12:
        sigma_los = float(np.nanmedian(m2[hi_col]))
    elif np.any(has_sig):
        sigma_los = float(np.nanmedian(m2[has_sig]))
    else:
        sigma_los = float("nan")

    yy, xx = np.mgrid[:ny, :nx]
    tot_m0 = float(np.sum(m0_sum))
    if tot_m0 > 0:
        xc_m0 = float(np.sum(m0_sum * xx) / tot_m0)
        yc_m0 = float(np.sum(m0_sum * yy) / tot_m0)
    else:
        xc_m0, yc_m0 = nx / 2.0, ny / 2.0

    xc, yc = (float(center_xy[0]), float(center_xy[1])) if center_xy is not None else (xc_m0, yc_m0)

    # 180-degree morphological asymmetry about (xc, yc)
    ix_r = np.rint(2.0 * xc - xx).astype(np.int32)
    iy_r = np.rint(2.0 * yc - yy).astype(np.int32)
    inb = (ix_r >= 0) & (ix_r < nx) & (iy_r >= 0) & (iy_r < ny)
    m0_rot = np.zeros_like(m0_sum)
    m0_rot[inb] = m0_sum[iy_r[inb], ix_r[inb]]
    a_morph = float(np.sum(np.abs(m0_sum - m0_rot)) / max(2.0 * tot_m0, 1e-30))

    # Morphological axis ratio q and inclination i_morph (beam-deconvolved, q0 = 0.20)
    w_m = np.where(hi_col if np.sum(hi_col) >= 15 else has_sig, m0_sum, 0.0)
    ws = float(np.sum(w_m))
    if ws > 0:
        xm = float(np.sum(w_m * xx) / ws)
        ym = float(np.sum(w_m * yy) / ws)
        dx = xx - xm
        dy = yy - ym
        Ixx = float(np.sum(w_m * dx * dx) / ws)
        Iyy = float(np.sum(w_m * dy * dy) / ws)
        Ixy = float(np.sum(w_m * dx * dy) / ws)
        tr = Ixx + Iyy
        det_term = math.sqrt(max((Ixx - Iyy) ** 2 + 4.0 * Ixy * Ixy, 0.0))
        lam1 = max(0.5 * (tr + det_term) - sig_beam_pix ** 2, 0.25)
        lam2 = max(0.5 * (tr - det_term) - sig_beam_pix ** 2, 0.04)
        q = float(np.clip(math.sqrt(lam2 / lam1), 0.15, 1.0))
        q0 = 0.20
        cos2_i = float(np.clip((q * q - q0 * q0) / (1.0 - q0 * q0), 0.0, 1.0))
        i_morph_deg = float(math.degrees(math.acos(math.sqrt(cos2_i))))
        pa_morph_deg = float(math.degrees(0.5 * math.atan2(2.0 * Ixy, Ixx - Iyy)) % 180.0)
    else:
        q, i_morph_deg, pa_morph_deg = 1.0, 45.0, 0.0

    return {
        "m0_sum": m0_sum,
        "sigma_obs": sigma_obs,
        "m1": m1,
        "m2": m2,
        "m_hi_obs": m_hi_obs,
        "tot_flux_jy_kms": tot_flux_jy_kms,
        "sigma_los": sigma_los,
        "xc_m0": xc_m0,
        "yc_m0": yc_m0,
        "a_morph": a_morph,
        "q_morph": q,
        "i_morph_deg": i_morph_deg,
        "pa_morph_deg": pa_morph_deg,
        "n_pix_beam": n_pix_beam,
        "sig_beam_pix": sig_beam_pix,
        "n_det_pix": int(np.sum(has_sig)),
    }


def fit_global_kinematics(
    m0_sum: np.ndarray,
    m1: np.ndarray,
    center_xy: tuple,
    i_morph_deg: float,
    kpc_per_pix: float,
    n_pix_beam: float,
    fixed_inc_deg: float = None,
    fit_center: bool = False,
    beam_pix: float = 4.0,
):
    """
    Blind pseudo-Huber MAP global kinematic geometry fit on Moment-1:
      v_mod(x, y) = v_sys + V_0 * tanh(R / R_t) * sin(i) * cos(theta)
    Initialized strictly from observed Moments 0 & 1 (zero ground-truth leakage).
    Includes a mild morphological inclination prior (sigma = 12 deg) when
    fixed_inc_deg is None to break the solid-body V-i degeneracy in dwarfs.
    """
    ny, nx = m0_sum.shape
    yy, xx = np.mgrid[:ny, :nx]
    ok = np.isfinite(m1) & (m0_sum > 0.0)
    if np.sum(ok) < 12:
        return None

    x_u = xx[ok].astype(np.float64)
    y_u = yy[ok].astype(np.float64)
    v_u = m1[ok].astype(np.float64)
    w_raw = m0_sum[ok].astype(np.float64)
    w_norm = w_raw / max(float(np.mean(w_raw)), 1e-30)
    # Effective independent beam scaling for Bayesian prior balance
    n_eff = max(float(np.sum(ok)) / max(n_pix_beam, 1.0), 1.0)
    scale_data = n_eff / max(float(np.sum(w_norm)), 1e-30)

    xc0, yc0 = float(center_xy[0]), float(center_xy[1])
    # Initial v_sys & PA from weighted linear plane fit to Moment-1 (blind!)
    v_sys0 = float(np.sum(w_raw * v_u) / np.sum(w_raw))
    dx0 = x_u - xc0
    dy0 = y_u - yc0
    A = np.column_stack([np.ones_like(dx0), dx0, dy0])
    sw = np.sqrt(w_norm)
    coef, _, _, _ = np.linalg.lstsq(A * sw[:, None], v_u * sw, rcond=None)
    pa0 = math.atan2(coef[2], coef[1]) % (2.0 * math.pi)
    v_sys0 = float(coef[0])

    v_span = float(np.percentile(v_u, 95) - np.percentile(v_u, 5))
    r_max_kpc = max(float(np.percentile(np.hypot(dx0, dy0), 95)) * kpc_per_pix, 0.5)
    rt0 = max(0.35 * r_max_kpc, 0.3)

    delta_h = 5.0  # km/s pseudo-Huber transition scale
    sig_i_prior = math.radians(12.0)
    i_morph_rad = math.radians(float(np.clip(i_morph_deg, 15.0, 82.0)))

    def eval_loss(pa, inc, vsys, v0, rt, xc, yc):
        cpa, spa = math.cos(pa), math.sin(pa)
        dx = (x_u - xc) * kpc_per_pix
        dy = (y_u - yc) * kpc_per_pix
        xm = dx * cpa + dy * spa
        ym = -dx * spa + dy * cpa
        ci = max(math.cos(inc), 0.05)
        si = math.sin(inc)
        R = np.hypot(xm, ym / ci)
        ct = xm / np.maximum(R, 1e-6)
        vmod = vsys + v0 * np.tanh(R / max(rt, 0.05)) * si * ct
        res = (v_u - vmod) / delta_h
        loss = float(np.sum(w_norm * (np.sqrt(1.0 + res * res) - 1.0)) * (delta_h * delta_h) * scale_data)
        if fixed_inc_deg is None:
            # Gentle morphological prior + weak penalty against extreme unphysical i < 15 or > 84
            loss += 0.5 * ((inc - i_morph_rad) / sig_i_prior) ** 2 * 25.0
        return loss

    if fixed_inc_deg is not None:
        inc_fix = math.radians(float(np.clip(fixed_inc_deg, 8.0, 86.0)))
        v0_init = float(np.clip(0.55 * v_span / max(math.sin(inc_fix), 0.15), 8.0, 220.0))

        def obj_fix(par):
            pa, vsys, v0, rt = par
            return eval_loss(pa, inc_fix, vsys, v0, rt, xc0, yc0)

        res = minimize(
            obj_fix,
            [pa0, v_sys0, v0_init, rt0],
            method="L-BFGS-B",
            bounds=[
                (pa0 - math.pi, pa0 + math.pi),
                (v_sys0 - 40.0, v_sys0 + 40.0),
                (3.0, 280.0),
                (0.10, max(3.0 * r_max_kpc, 4.0)),
            ],
            options={"maxiter": 80},
        )
        pa_f, vsys_f, v0_f, rt_f = res.x
        return {
            "pa_deg": float(math.degrees(pa_f) % 360.0),
            "inc_deg": float(math.degrees(inc_fix)),
            "v_sys": float(vsys_f),
            "v0": float(v0_f),
            "rt_kpc": float(rt_f),
            "xc": xc0,
            "yc": yc0,
        }

    # Blind inclination (and optional blind center) with multi-start over inclination guesses
    inc_starts = [float(np.clip(i_morph_deg, 22.0, 76.0)), 45.0, 65.0]
    best_res = None
    best_val = 1e30
    max_shift = max(2.5 * beam_pix, 4.0)

    for i_deg_s in inc_starts:
        inc0 = math.radians(i_deg_s)
        v0_init = float(np.clip(0.55 * v_span / max(math.sin(inc0), 0.2), 8.0, 220.0))
        if fit_center:
            x_init = [pa0, inc0, v_sys0, v0_init, rt0, xc0, yc0]
            bnds = [
                (pa0 - math.pi, pa0 + math.pi),
                (math.radians(12.0), math.radians(84.0)),
                (v_sys0 - 40.0, v_sys0 + 40.0),
                (3.0, 280.0),
                (0.10, max(3.0 * r_max_kpc, 4.0)),
                (xc0 - max_shift, xc0 + max_shift),
                (yc0 - max_shift, yc0 + max_shift),
            ]
            def obj_b(par):
                return eval_loss(par[0], par[1], par[2], par[3], par[4], par[5], par[6])
        else:
            x_init = [pa0, inc0, v_sys0, v0_init, rt0]
            bnds = [
                (pa0 - math.pi, pa0 + math.pi),
                (math.radians(12.0), math.radians(84.0)),
                (v_sys0 - 40.0, v_sys0 + 40.0),
                (3.0, 280.0),
                (0.10, max(3.0 * r_max_kpc, 4.0)),
            ]
            def obj_b(par):
                return eval_loss(par[0], par[1], par[2], par[3], par[4], xc0, yc0)

        r_opt = minimize(obj_b, x_init, method="L-BFGS-B", bounds=bnds, options={"maxiter": 80})
        if r_opt.fun < best_val:
            best_val = float(r_opt.fun)
            best_res = r_opt.x

    return {
        "pa_deg": float(math.degrees(best_res[0]) % 360.0),
        "inc_deg": float(math.degrees(best_res[1])),
        "v_sys": float(best_res[2]),
        "v0": float(best_res[3]),
        "rt_kpc": float(best_res[4]),
        "xc": float(best_res[5]) if fit_center else xc0,
        "yc": float(best_res[6]) if fit_center else yc0,
    }


def fit_adc_iorio17(r_kpc: np.ndarray, sigma_int: np.ndarray, vdisp: np.ndarray) -> np.ndarray:
    """
    Regularized asymmetric-drift correction (Iorio et al. 2017, MNRAS 466, 4159, Sec. 4.3):
      - Smooth sigma_v(R) with a non-increasing linear fit or constant median.
      - Fit Sigma_int(R) * sigma_sm(R)^2 = f_0 * (R_c + 1) / (R_c + exp(R / R_d)).
      - Return V_A(R) = sqrt(R * sigma_sm(R)^2 * exp(R/R_d) / (R_d * (R_c + exp(R/R_d)))).
    """
    r = np.asarray(r_kpc, dtype=np.float64)
    sig = np.maximum(np.asarray(sigma_int, dtype=np.float64), 1e-4)
    vd = np.clip(np.asarray(vdisp, dtype=np.float64), 2.0, 60.0)
    vmed = float(np.median(vd))
    if len(r) >= 4:
        p = np.polyfit(r, vd, 1)
        vd_sm = np.clip(np.polyval(p, r), 0.6 * vmed, 1.4 * vmed) if p[0] <= 0.0 else np.full_like(r, vmed)
        vd_sm = np.clip(vd_sm, 3.0, 45.0)
    else:
        vd_sm = np.full_like(r, np.clip(vmed, 3.0, 45.0))

    y = sig * (vd_sm ** 2)
    y_norm = y / max(float(np.max(y)), 1e-30)
    r_sc = max(float(np.median(r)), 0.5)

    def resid(par):
        f0, rc, rd = np.exp(par)
        x = np.clip(r / rd, 0.0, 40.0)
        return np.log(np.maximum(f0 * (rc + 1.0) / (rc + np.exp(x)), 1e-12)) - np.log(np.maximum(y_norm, 1e-12))

    res = least_squares(
        resid,
        [0.0, 0.0, math.log(r_sc)],
        bounds=([-3.0, -6.0, math.log(0.15 * r_sc)], [3.0, 6.0, math.log(10.0 * r_sc)]),
        max_nfev=300,
    )
    _, rc, rd = np.exp(res.x)
    x = np.clip(r / rd, 0.0, 40.0)
    return np.sqrt(np.maximum(r * (vd_sm ** 2) * np.exp(x) / (rd * (rc + np.exp(x))), 0.0))


def fit_3d_adjoint_cube(
    cube: np.ndarray,
    mask: np.ndarray,
    vel: np.ndarray,
    dv: float,
    r_map: np.ndarray,
    ct_map: np.ndarray,
    r_mid: np.ndarray,
    v_init: np.ndarray,
    sig_init: float,
    v_sys: float,
    inc_rad: float,
    sig_beam_y: float,
    sig_beam_x: float,
    sigma_ch: float,
    maxiter: int = 35,
):
    """
    3D beam-smeared forward-model tilted-ring fit (3DBarolo NORM=LOCAL physics)
    using exact self-adjoint Gaussian-filter backpropagation and L-BFGS-B.
    Crops tightly to the masked emission bounding box for high speed.
    """
    n_r = len(r_mid)
    # Tight 3D bounding box with beam padding
    m_xy = np.any(mask, axis=0)
    m_v = np.any(mask, axis=(1, 2))
    ys = np.where(np.any(m_xy, axis=1))[0]
    xs = np.where(np.any(m_xy, axis=0))[0]
    vs = np.where(m_v)[0]
    if len(ys) < 3 or len(xs) < 3 or len(vs) < 3:
        return v_init.copy(), np.full(n_r, sig_init, dtype=np.float64)

    pad_y = int(math.ceil(3.0 * sig_beam_y)) + 1
    pad_x = int(math.ceil(3.0 * sig_beam_x)) + 1
    y0, y1 = max(0, int(ys[0]) - pad_y), min(cube.shape[1], int(ys[-1]) + pad_y + 1)
    x0, x1 = max(0, int(xs[0]) - pad_x), min(cube.shape[2], int(xs[-1]) + pad_x + 1)
    v0, v1 = max(0, int(vs[0]) - 2), min(cube.shape[0], int(vs[-1]) + 3)

    sc_b = np.asarray(cube[v0:v1, y0:y1, x0:x1], dtype=np.float64)
    sm_b = mask[v0:v1, y0:y1, x0:x1]
    v_sub = vel[v0:v1] - v_sys
    r_b = r_map[y0:y1, x0:x1]
    ct_b = ct_map[y0:y1, x0:x1]

    si = math.sin(inc_rad)
    sig_inst = abs(dv) / 2.354820045
    inv_sq = abs(dv) / math.sqrt(2.0 * math.pi)
    v_col = v_sub[:, None, None]

    r_cl = np.clip(r_b, r_mid[0], r_mid[-1])
    idx_hi = np.clip(np.searchsorted(r_mid, r_cl, side="right"), 1, n_r - 1)
    idx_lo = idx_hi - 1
    fr = (r_cl - r_mid[idx_lo]) / np.maximum(r_mid[idx_hi] - r_mid[idx_lo], 1e-6)
    w_lo, w_hi = 1.0 - fr, fr
    ilo_f, ihi_f = idx_lo.ravel(), idx_hi.ravel()

    w_3d = np.where(sm_b, np.abs(ct_b)[None, :, :], 0.0)
    w_norm = float(np.sum(w_3d * np.abs(sc_b))) + 1e-30
    m0_t = np.sum(np.maximum(sc_b, 0.0) * sm_b, axis=0)
    dh = max(0.25 * sigma_ch, 1e-7)

    def obj(par):
        vr, vd = par[:n_r], par[n_r:]
        vrm = vr[idx_lo] * w_lo + vr[idx_hi] * w_hi
        vdm = vd[idx_lo] * w_lo + vd[idx_hi] * w_hi
        vc = vrm * (si * ct_b)
        st = np.sqrt(vdm * vdm + sig_inst * sig_inst)
        z = (v_col - vc[None, :, :]) / st[None, :, :]
        mi = m0_t[None, :, :] * (inv_sq / st[None, :, :]) * np.exp(-0.5 * z * z)
        mc = gaussian_filter(mi, sigma=(0.0, sig_beam_y, sig_beam_x), mode="constant")
        ms = np.sum(mc * sm_b, axis=0, keepdims=True)
        ss = np.maximum(ms, 1e-30)
        sc = np.where(ms > 1e-30, m0_t[None, :, :] / ss, 0.0)
        mn = mc * sc
        df = mn - sc_b
        hp = np.sqrt(df * df + dh * dh)
        L = float(np.sum(w_3d * (hp - dh)) / w_norm)
        dL_mn = (w_3d / w_norm) * (df / hp)
        dL_mc = sc * dL_mn - np.where(
            ms > 1e-30, (sc / ss) * np.sum(dL_mn * mc * sm_b, axis=0, keepdims=True) * sm_b, 0.0
        )
        dL_mi = gaussian_filter(dL_mc, sigma=(0.0, sig_beam_y, sig_beam_x), mode="constant")
        pr = dL_mi * mi
        dL_vrm = (np.sum(pr * z, axis=0) / st) * (si * ct_b)
        dL_vdm = (np.sum(pr * (z * z - 1.0), axis=0) / st) * (vdm / st)
        gvr = np.bincount(ilo_f, (dL_vrm * w_lo).ravel(), minlength=n_r) + np.bincount(ihi_f, (dL_vrm * w_hi).ravel(), minlength=n_r)
        gvd = np.bincount(ilo_f, (dL_vdm * w_lo).ravel(), minlength=n_r) + np.bincount(ihi_f, (dL_vdm * w_hi).ravel(), minlength=n_r)
        return L, np.concatenate([gvr, gvd])

    x0 = np.concatenate([
        np.clip(v_init, 1.0, 260.0),
        np.full(n_r, float(np.clip(sig_init, 4.0, 30.0)), dtype=np.float64),
    ])
    bounds = [(0.0, 300.0)] * n_r + [(2.5, 45.0)] * n_r
    opt = minimize(obj, x0, jac=True, method="L-BFGS-B", bounds=bounds, options={"maxiter": maxiter})
    return opt.x[:n_r].copy(), opt.x[n_r:].copy()


def pass_tier(metrics: dict, tier: str) -> bool:
    """Automated rotation-curve quality-cut tiers calibrated on real VLA THINGS cubes."""
    if not metrics or not metrics.get("detected", False) or not metrics.get("resolved", False):
        return False
    nb = metrics["n_beams"]
    nr = metrics["n_rings"]
    if nb < 3.0 or nr < 3:
        return False
    if tier == "T0_Resolved":
        return True
    inc = metrics["inc_kin"]
    vos = metrics["v_over_sig"]
    ak = metrics["a_kin"]
    am = metrics["a_morph"]
    rf = metrics["res_frac"]
    an = metrics.get("a_ncm_rel")
    if tier == "T1_Standard":
        return (30.0 <= inc <= 80.0) and (vos >= 2.0) and (ak <= 0.30) and (rf <= 0.35) and (am <= 0.45)
    if tier == "T2_Strict":
        ncm_ok = True if (an is None or not math.isfinite(an)) else (an <= 0.25)
        return (nb >= 4.0) and (35.0 <= inc <= 75.0) and (vos >= 3.0) and (ak <= 0.15) and (rf <= 0.20) and (am <= 0.35) and ncm_ok
    if tier == "T3_Gold":
        ncm_ok = True if (an is None or not math.isfinite(an)) else (an <= 0.18)
        return (nb >= 4.0) and (40.0 <= inc <= 75.0) and (vos >= 3.5) and (ak <= 0.12) and (rf <= 0.15) and (am <= 0.30) and ncm_ok
    raise ValueError(f"Unknown tier: {tier}")


def analyze_hi_cube(
    cube: np.ndarray,
    vel: np.ndarray,
    dv: float,
    bmaj_arcsec: float,
    bmin_arcsec: float,
    pix_arcsec: float,
    dist_mpc: float,
    center_xy=None,
    fixed_inc_deg: float = None,
    fit_center: bool = False,
    truth: dict = None,
    precomputed_mask=None,
    maxiter_3d: int = 35,
):
    """
    Run the full 3D HI rotation-curve pipeline on a synthetic or real VLA cube.

    Parameters
    ----------
    center_xy : (xc, yc) or None
        Known optical/stellar center in pixel coords (for opt_blind / opt_true_i / THINGS),
        or None for purely 21 cm Moment-0/kinematic centering (kin_blind).
    fixed_inc_deg : float or None
        If None, inclination is fitted BLINDLY from the cube.
        If provided, inclination is fixed (opt_true_i ablation or SPARC literature i test).
    fit_center : bool
        If True, optimize (xc, yc) jointly in the kinematic MAP fit (kin_blind).
    truth : dict or None
        Optional simulation ground truth {'r_grid', 'v_ref_grid', 'v_cmid_grid', 'r_fid'}
        for evaluating inner/outer bias metrics.
    """
    kpc_per_pix = pix_arcsec * (1e6 * math.pi / (180.0 * 3600.0)) * dist_mpc / 1000.0
    beam_eq_arcsec = math.sqrt(bmaj_arcsec * bmin_arcsec)
    beam_pix = beam_eq_arcsec / pix_arcsec
    b_fwhm_kpc = beam_pix * kpc_per_pix
    sig_beam_y = (bmaj_arcsec / pix_arcsec) / 2.354820045
    sig_beam_x = (bmin_arcsec / pix_arcsec) / 2.354820045
    sig_beam_eq = beam_pix / 2.354820045

    if precomputed_mask is not None:
        mask, sigma_ch, sigma_sm = precomputed_mask
    else:
        mask, sigma_ch, sigma_sm = build_3d_mask(cube, sig_beam_eq, beam_pix, prior_center=center_xy)

    moms = compute_moments_and_morphology(
        cube, mask, vel, dv, bmaj_arcsec, bmin_arcsec, pix_arcsec, dist_mpc, center_xy=center_xy
    )
    n_pix_beam = moms["n_pix_beam"]
    n_beams_area = moms["n_det_pix"] / max(n_pix_beam, 1.0)
    snr_int = moms["tot_flux_jy_kms"] / max(sigma_ch * abs(dv) * math.sqrt(max(n_beams_area, 1.0) * 3.0), 1e-30)
    detected = (moms["n_det_pix"] >= max(int(round(1.5 * n_pix_beam)), 10)) and (snr_int >= 5.0)
    if not detected:
        return {"detected": False, "resolved": False}

    init_center = center_xy if center_xy is not None else (moms["xc_m0"], moms["yc_m0"])
    geom = fit_global_kinematics(
        moms["m0_sum"], moms["m1"], init_center, moms["i_morph_deg"],
        kpc_per_pix, n_pix_beam, fixed_inc_deg=fixed_inc_deg, fit_center=fit_center, beam_pix=beam_pix
    )
    if geom is None:
        return {"detected": True, "resolved": False}

    xc, yc = geom["xc"], geom["yc"]
    pa_rad = math.radians(geom["pa_deg"])
    inc_rad = math.radians(geom["inc_deg"])
    ci = max(math.cos(inc_rad), 0.05)
    si = max(math.sin(inc_rad), 0.05)
    v_sys = geom["v_sys"]

    ny, nx = moms["m0_sum"].shape
    yy, xx = np.mgrid[:ny, :nx]
    dx = (xx - xc) * kpc_per_pix
    dy = (yy - yc) * kpc_per_pix
    cpa, spa = math.cos(pa_rad), math.sin(pa_rad)
    xm = dx * cpa + dy * spa
    ym = -dx * spa + dy * cpa
    r_map = np.hypot(xm, ym / ci)
    theta_map = np.arctan2(ym / ci, xm)
    ct_map = xm / np.maximum(r_map, 1e-6)

    # Recompute A_morph at final fitted center if kin_blind shifted it
    if fit_center:
        ix_r = np.rint(2.0 * xc - xx).astype(np.int32)
        iy_r = np.rint(2.0 * yc - yy).astype(np.int32)
        inb = (ix_r >= 0) & (ix_r < nx) & (iy_r >= 0) & (iy_r < ny)
        m0_rot = np.zeros_like(moms["m0_sum"])
        m0_rot[inb] = moms["m0_sum"][iy_r[inb], ix_r[inb]]
        a_morph = float(np.sum(np.abs(moms["m0_sum"] - m0_rot)) / max(2.0 * float(np.sum(moms["m0_sum"])), 1e-30))
    else:
        a_morph = moms["a_morph"]

    has_sig = moms["m0_sum"] > 0.0
    r_max_kpc = float(np.percentile(r_map[has_sig], 96))
    n_beams = r_max_kpc / max(b_fwhm_kpc, 1e-6)
    dr = max(b_fwhm_kpc, 0.30)
    n_r = min(28, int(math.floor(r_max_kpc / dr)))
    if n_r < 3 or n_beams < 2.0:
        return {
            "detected": True,
            "resolved": False,
            "m_hi_obs": moms["m_hi_obs"],
            "n_beams": float(n_beams),
            "n_rings": int(n_r),
            "inc_kin": geom["inc_deg"],
        }

    r_edges = np.arange(n_r + 1, dtype=np.float64) * dr
    r_mid = 0.5 * (r_edges[:-1] + r_edges[1:])

    vr_2d = np.zeros(n_r, dtype=np.float64)
    vd_2d = np.full(n_r, moms["sigma_los"], dtype=np.float64)
    sig_int = np.zeros(n_r, dtype=np.float64)
    ak_list = []
    ancm_list = []

    m1_c = moms["m1"] - v_sys
    m2 = moms["m2"]
    sig_obs = moms["sigma_obs"]

    for k in range(n_r):
        inr = (r_map >= r_edges[k]) & (r_map < r_edges[k + 1])
        if np.any(inr):
            sig_int[k] = float(np.mean(sig_obs[inr]) * ci)
        vok = inr & np.isfinite(m1_c)
        n_vok = int(np.sum(vok))
        if n_vok >= 5:
            ctk = ct_map[vok]
            vk = m1_c[vok]
            wk = np.abs(ctk) + 0.05
            denom = si * float(np.sum(wk * ctk * ctk))
            if denom > 1e-6:
                vr_2d[k] = max(float(np.sum(wk * vk * ctk) / denom), 0.5)
            m2k = m2[vok]
            if np.any(np.isfinite(m2k)):
                vd_2d[k] = float(np.nanmedian(m2k))

            # Approaching vs receding asymmetry A_kin
            rec = ctk > 0.20
            app = ctk < -0.20
            if np.sum(rec) >= 3 and np.sum(app) >= 3:
                vr_r = float(np.sum(vk[rec] * ctk[rec]) / (si * max(float(np.sum(ctk[rec] ** 2)), 1e-6)))
                vr_a = float(np.sum(vk[app] * ctk[app]) / (si * max(float(np.sum(ctk[app] ** 2)), 1e-6)))
                ak_list.append(abs(vr_a - vr_r) / max(abs(vr_a) + abs(vr_r), 2.0))

            # m'=1,2,3 harmonic decomposition for A_NCM
            if n_vok >= 12:
                thk = theta_map[vok]
                # Require azimuthal coverage across at least 3 quadrants
                quads = len(set(np.floor(((thk + math.pi) / (0.5 * math.pi)) % 4).astype(int)))
                if quads >= 3:
                    X = np.column_stack([
                        np.cos(thk), np.sin(thk),
                        np.cos(2.0 * thk), np.sin(2.0 * thk),
                        np.cos(3.0 * thk), np.sin(3.0 * thk),
                    ])
                    try:
                        beta, _, _, _ = np.linalg.lstsq(X, vk, rcond=None)
                        c1 = abs(float(beta[0]))
                        ncm = math.sqrt(float(np.sum(beta[1:] ** 2)))
                        if c1 > 2.0:
                            ancm_list.append(ncm / c1)
                    except np.linalg.LinAlgError:
                        pass

    # Fill any empty inner ring by interpolation
    good_r = vr_2d > 0.5
    if np.sum(good_r) >= 2 and not np.all(good_r):
        vr_2d = np.interp(r_mid, r_mid[good_r], vr_2d[good_r])
    elif not np.any(good_r):
        vr_2d = np.maximum(geom["v0"] * np.tanh(r_mid / max(geom["rt_kpc"], 0.1)), 1.0)

    # R_HI at Sigma_int = 1.0 Msun/pc^2
    above1 = np.where(sig_int >= 1.0)[0]
    if len(above1) > 0:
        last_i = int(above1[-1])
        if last_i + 1 < n_r and sig_int[last_i] > sig_int[last_i + 1]:
            frac = (sig_int[last_i] - 1.0) / max(sig_int[last_i] - sig_int[last_i + 1], 1e-9)
            r_hi_kpc = float(r_mid[last_i] + frac * (r_mid[last_i + 1] - r_mid[last_i]))
        else:
            r_hi_kpc = float(r_edges[last_i + 1])
    else:
        r_hi_kpc = r_max_kpc

    # 3D beam-smeared forward-model fit
    vr_3d, vd_3d = fit_3d_adjoint_cube(
        cube, mask, vel, dv, r_map, ct_map, r_mid, vr_2d,
        moms["sigma_los"], v_sys, inc_rad, sig_beam_y, sig_beam_x, sigma_ch, maxiter=maxiter_3d
    )

    # Iorio+17 regularized asymmetric-drift correction
    vd_for_adc = np.minimum(vd_3d, np.clip(vd_2d, 2.5, 45.0))
    v_adc_term = fit_adc_iorio17(r_mid, sig_int, vd_for_adc)
    v_rc_adc = np.sqrt(vr_3d * vr_3d + v_adc_term * v_adc_term)

    # Summary kinematic quality diagnostics
    v_max_rot = float(np.percentile(vr_3d, 90)) if n_r >= 4 else float(np.max(vr_3d))
    v_max_adc = float(np.max(v_rc_adc))
    sigma_los = moms["sigma_los"]
    sigma_3d = float(np.median(vd_3d))
    v_over_sig = v_max_rot / max(sigma_los, 1.0)
    a_kin = float(np.median(ak_list)) if ak_list else 1.0
    a_ncm_rel = float(np.median(ancm_list)) if ancm_list else None

    # 2D velocity residual fraction sigma_res / V_max_rot
    v_mod_2d = np.interp(r_map, r_mid, vr_3d) * si * ct_map
    v_ok = np.isfinite(m1_c) & (r_map <= r_edges[-1])
    if np.sum(v_ok) >= 10:
        res_v = m1_c[v_ok] - v_mod_2d[v_ok]
        sigma_res = 1.4826 * float(np.median(np.abs(res_v - np.median(res_v))))
        res_frac = sigma_res / max(v_max_rot * si, 3.0)
    else:
        sigma_res, res_frac = float("nan"), 1.0

    out = {
        "detected": True,
        "resolved": True,
        "m_hi_obs": float(moms["m_hi_obs"]),
        "r_hi_kpc": float(r_hi_kpc),
        "r_max_kpc": float(r_max_kpc),
        "b_fwhm_kpc": float(b_fwhm_kpc),
        "n_beams": float(n_beams),
        "n_rings": int(n_r),
        "inc_kin": float(geom["inc_deg"]),
        "pa_kin": float(geom["pa_deg"]),
        "v_sys": float(v_sys),
        "xc": float(xc),
        "yc": float(yc),
        "i_morph_deg": float(moms["i_morph_deg"]),
        "sigma_los": float(sigma_los),
        "sigma_3d": float(sigma_3d),
        "v_max_rot": float(v_max_rot),
        "v_max_adc": float(v_max_adc),
        "v_over_sig": float(v_over_sig),
        "a_kin": float(a_kin),
        "a_morph": float(a_morph),
        "a_ncm_rel": a_ncm_rel,
        "sigma_res": float(sigma_res),
        "res_frac": float(res_frac),
        "r_mid": r_mid,
        "sig_int": sig_int,
        "vr_2d": vr_2d,
        "vr_3d": vr_3d,
        "vd_3d": vd_3d,
        "v_adc_term": v_adc_term,
        "v_rc_adc": v_rc_adc,
    }

    # Evaluate bias metrics against known mass profile if provided
    if truth is not None:
        r_g = np.asarray(truth["r_grid"], dtype=np.float64)
        vref_g = np.asarray(truth["v_ref_grid"], dtype=np.float64)
        vcmid_g = np.asarray(truth["v_cmid_grid"], dtype=np.float64)
        r_fid = float(truth["r_fid"])

        v_ref_r = np.interp(r_mid, r_g, vref_g)
        v_cmid_r = np.interp(r_mid, r_g, vcmid_g)

        r_in_lo = max(b_fwhm_kpc, 0.40)
        r_in_hi = min(max(r_fid, 1.50), float(r_mid[-1]))
        in_m = (r_mid >= r_in_lo) & (r_mid <= r_in_hi) & (v_ref_r > 1.0)
        out["has_inner"] = bool(np.any(in_m))

        def summarize_bias(v_est, v_true, mask_r):
            if not np.any(mask_r):
                return None, None
            frac = (v_est[mask_r] - v_true[mask_r]) / np.maximum(v_true[mask_r], 1.0)
            return float(np.median(np.abs(frac))), float(np.median(frac))

        out["in_abs"], out["in_sgn"] = summarize_bias(v_rc_adc, v_ref_r, in_m)
        out["in_mid_abs"], out["in_mid_sgn"] = summarize_bias(v_rc_adc, v_cmid_r, in_m)
        out["raw3d_abs"], out["raw3d_sgn"] = summarize_bias(vr_3d, v_ref_r, in_m)
        out["b2d_abs"], out["b2d_sgn"] = summarize_bias(vr_2d, v_ref_r, in_m)

        # Fixed [0.5, 2.0] kpc
        m05 = (r_mid >= max(b_fwhm_kpc, 0.50)) & (r_mid <= 2.0) & (v_ref_r > 1.0)
        out["r05_abs"], out["r05_sgn"] = summarize_bias(v_rc_adc, v_ref_r, m05)

        # Single-point r = R_fid and r = 2.0 kpc (if covered by fitted rings)
        if r_mid[0] <= r_fid <= r_mid[-1]:
            vr_f = float(np.interp(r_fid, r_mid, v_rc_adc))
            vt_f = float(np.interp(r_fid, r_g, vref_g))
            f_rf = (vr_f - vt_f) / max(vt_f, 1.0)
            out["rfid_abs"], out["rfid_sgn"] = abs(f_rf), f_rf
        else:
            out["rfid_abs"], out["rfid_sgn"] = None, None

        if r_mid[0] <= 2.0 <= r_mid[-1]:
            vr_2 = float(np.interp(2.0, r_mid, v_rc_adc))
            vt_2 = float(np.interp(2.0, r_g, vref_g))
            f_r2 = (vr_2 - vt_2) / max(vt_2, 1.0)
            out["r2_abs"], out["r2_sgn"] = abs(f_r2), f_r2
        else:
            out["r2_abs"], out["r2_sgn"] = None, None

        # Outer disc (last 35% of rings)
        n_out = max(1, int(math.ceil(0.35 * n_r)))
        m_out = np.zeros(n_r, dtype=bool)
        m_out[-n_out:] = True
        m_out &= v_ref_r > 1.0
        out["out_abs"], out["out_sgn"] = summarize_bias(v_rc_adc, v_ref_r, m_out)

    return out
