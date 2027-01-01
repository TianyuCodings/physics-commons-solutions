#!/usr/bin/env python3
"""
mock_hi_generator.py
====================
Synthetic 3D 21 cm HI data cube generator and 1-to-1 matched dynamical-equilibrium
control galaxy builder for Physics Commons PC-5805 (PC-005805).

Dependencies: Python 3 standard library, numpy, scipy ONLY.

Provides:
  - SURVEY_CONFIGS: exact survey specifications for S1_LV, S1_4Mpc, and S2_WALLABY.
  - sample_survey_geometries(gal_id, survey_name): deterministic stratified
    isotropic inclination (cos i), azimuth, sky PA, and volume-weighted distance.
  - generate_matched_equilibrium_galaxy(gal, mode, seed): constructs a strictly
    axisymmetric, steady-state (eps_steady == 0) Jeans-equilibrium HI particle
    cloud matched 1-to-1 to a FIRE-2 dwarf's enclosed-mass profile v_ref(r),
    radial HI surface-density profile Sigma_HI(R), total M_HI, radial velocity
    dispersion profile sigma_1D(R), and vertical scale height (either matched
    thick h_z / (c/a)_HI in 'EQ_Matched' or thin h_z = 0.15 kpc in 'EQ_Thin').
  - generate_null_thin_disc(seed): analytical thin equilibrium benchmark disc.
  - generate_mock_cube(...): optically thin 21 cm CIC spatial + exact erf
    spectral deposition, Gaussian telescope beam convolution, and spatially
    beam-correlated Gaussian thermal noise at exact channel RMS sigma_ch.
"""

import hashlib
import math
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.optimize import least_squares
from scipy.special import erf

# Exact 21 cm constants
FLUX_MASS_CONST = 2.356e5                         # Msun / (Jy km/s Mpc^2)
BEAM_OMEGA_FACTOR = math.pi / (4.0 * math.log(2.0))
PC_PER_ARCSEC_1MPC = (1e6 * math.pi) / (180.0 * 3600.0)
SIGMA_HI_CONST = FLUX_MASS_CONST / (BEAM_OMEGA_FACTOR * PC_PER_ARCSEC_1MPC ** 2)  # ~8846.29

SURVEY_CONFIGS = {
    "S1_LV": {
        "code": 0,
        "d_min_mpc": 2.0,
        "d_max_mpc": 10.0,
        "n_orient": 12,
        "beam_arcsec": 12.0,
        "pix_arcsec": 3.0,
        "dv_kms": 2.6,
        "sigma_ch_jy": 5.0e-4,  # 0.50 mJy/beam
    },
    "S1_4Mpc": {
        "code": 1,
        "d_min_mpc": 4.0,
        "d_max_mpc": 4.0,
        "n_orient": 6,
        "beam_arcsec": 12.0,
        "pix_arcsec": 3.0,
        "dv_kms": 2.6,
        "sigma_ch_jy": 5.0e-4,
    },
    "S2_WALLABY": {
        "code": 2,
        "d_min_mpc": 3.0,
        "d_max_mpc": 15.0,
        "n_orient": 6,
        "beam_arcsec": 30.0,
        "pix_arcsec": 6.0,
        "dv_kms": 4.0,
        "sigma_ch_jy": 1.6e-3,  # 1.60 mJy/beam
    },
}


def stable_seed(*tokens) -> int:
    """Platform-independent deterministic 32-bit integer seed from arbitrary tokens."""
    h = hashlib.sha256("|".join(str(t) for t in tokens).encode("utf-8")).digest()
    return int.from_bytes(h[:4], "little")


def sample_survey_geometries(gal_id: str, survey_name: str):
    """
    Deterministic stratified isotropic viewing geometries for one galaxy in a survey:
      - cos(i_m) = (m + 0.5) / N_o (exact stratified isotropic inclination)
      - phi_m ~ Uniform[0, 360) deg (azimuth in disc plane)
      - pa_m  ~ Uniform[0, 360) deg (sky position angle, testing blind PA recovery)
      - D_m   drawn from p(D) propto D^2 via stratified uniform-volume sampling
    """
    cfg = SURVEY_CONFIGS[survey_name]
    n_o = cfg["n_orient"]
    rng = np.random.default_rng(stable_seed("geom", gal_id, survey_name))
    cos_i = (np.arange(n_o) + 0.5) / float(n_o)
    inc_deg = np.degrees(np.arccos(cos_i))
    phi_deg = rng.uniform(0.0, 360.0, size=n_o)
    pa_deg = rng.uniform(0.0, 360.0, size=n_o)

    dmin, dmax = cfg["d_min_mpc"], cfg["d_max_mpc"]
    if dmax > dmin:
        u = (np.arange(n_o) + rng.uniform(0.0, 1.0, size=n_o)) / float(n_o)
        rng.shuffle(u)
        dist_mpc = np.cbrt(dmin ** 3 + u * (dmax ** 3 - dmin ** 3))
    else:
        dist_mpc = np.full(n_o, dmin, dtype=np.float64)

    geoms = []
    for m in range(n_o):
        geoms.append({
            "orient_idx": m,
            "inc_deg": float(inc_deg[m]),
            "phi_deg": float(phi_deg[m]),
            "pa_deg": float(pa_deg[m]),
            "dist_mpc": float(dist_mpc[m]),
            "noise_seed": stable_seed("noise", gal_id, survey_name, m),
        })
    return geoms


def fit_smooth_sigma_profile(r_mid: np.ndarray, sigma_hi: np.ndarray, r90_hi: float, m_hi_tot: float):
    """
    Fit smooth Bureau & Carignan / Iorio+17 surface density profile
      Sigma(R) = f0 * (rc + 1) / (rc + exp(R / rd))
    to a galaxy's measured radial HI surface density profile so the equilibrium
    control matches M_HI, R_50, R_90, and has an exact analytic radial derivative.
    """
    r = np.asarray(r_mid, dtype=np.float64)
    s = np.asarray(sigma_hi, dtype=np.float64)
    ok = (s > 1e-3) & (r <= max(1.35 * r90_hi, 2.5))
    r_max = float(np.clip(max(1.35 * r90_hi, 2.5), 2.5, r[-1]))

    if np.sum(ok) < 4:
        rd = max(r90_hi / 3.9, 0.4)
        rc = 0.5
        f0 = 1.0
    else:
        ru, su = r[ok], s[ok]
        smax = max(float(np.max(su)), 1e-6)
        yn = su / smax
        rd0 = max(float(r90_hi) / 3.5, 0.4)

        def resid(par):
            f0_, rc_, rd_ = np.exp(par)
            x = np.clip(ru / rd_, 0.0, 40.0)
            mod = f0_ * (rc_ + 1.0) / (rc_ + np.exp(x))
            # Weight by radius * sqrt(sigma) to match mass-bearing disc well
            w = np.sqrt(np.maximum(ru * yn, 1e-4))
            return w * (np.log(np.maximum(mod, 1e-8)) - np.log(np.maximum(yn, 1e-8)))

        res = least_squares(
            resid,
            [0.0, 0.0, math.log(rd0)],
            bounds=([-4.0, -6.0, math.log(0.15)], [4.0, 6.0, math.log(max(20.0, 5.0 * rd0))]),
            max_nfev=400,
        )
        f0, rc, rd = [float(v) for v in np.exp(res.x)]

    # Normalize exact radial mass integral on [0, r_max] to m_hi_tot
    rg = np.linspace(0.0, r_max, 2000)
    xg = np.clip(rg / rd, 0.0, 40.0)
    shape = (rc + 1.0) / (rc + np.exp(xg))
    # Integral 2*pi * R * Sigma(R) dR in pc^2 (1 kpc^2 = 1e6 pc^2)
    integ = float(np.trapezoid(2.0 * math.pi * rg * shape, rg)) * 1e6
    sig0 = m_hi_tot / max(integ, 1e-12)
    return sig0, rc, rd, r_max


def generate_matched_equilibrium_galaxy(gal: dict, mode: str = "EQ_Matched", seed: int = 0, n_part: int = 60000):
    """
    Generate a strictly axisymmetric, steady-state (eps_steady == 0) dynamical-
    equilibrium HI particle cloud matched 1-to-1 to a real FIRE-2 galaxy.

    Parameters
    ----------
    gal : dict or NpzFile
        Extracted FIRE-2 galaxy data containing r_grid, v_ref_grid, r_mid,
        sigma_hi, hz_rms, sig_th_3d, sig_1d_tot, m_hi, r90_hi, ca_hi, x_star_rot.
    mode : str
        - 'EQ_Matched': matched v_ref(r), Sigma_HI(R), M_HI, sigma_1D(R),
          thermal/turbulent split, AND matched vertical thickness h_z / (c/a)_HI
          (plus matched stellar-center offset).
        - 'EQ_Matched_ZeroOff': identical to 'EQ_Matched' but with zero center offset
          (ablation isolating the ~91 pc optical centering offset).
        - 'EQ_Thin': matched v_ref(r), Sigma_HI(R), M_HI, sigma_1D(R), thermal/
          turbulent split, but thin vertical scale height h_z = 0.15 kpc and
          zero center offset (isolating blind geometry + beam + noise + ADC error).
    seed : int
        Deterministic RNG seed.
    n_part : int
        Number of equal-mass HI tracer particles.

    Returns
    -------
    dict with hi_pos, hi_vel, hi_m, hi_sig_th, x_star_rot, hz_used, ca_eq,
         pressure_floor_frac, sig_tot_med, rd_kpc, rc_param.
    """
    rng = np.random.default_rng(seed)

    r_grid = np.asarray(gal["r_grid"], dtype=np.float64)
    v_ref_grid = np.asarray(gal["v_ref_grid"], dtype=np.float64)
    r_mid = np.asarray(gal["r_mid"], dtype=np.float64)
    sigma_hi = np.asarray(gal["sigma_hi"], dtype=np.float64)
    hz_rms = np.asarray(gal["hz_rms"], dtype=np.float64)
    sig_th_3d = np.asarray(gal["sig_th_3d"], dtype=np.float64)
    # Match local 0.35 kpc ISM velocity dispersion (thermal + local turbulence,
    # excluding large-scale coherent non-circular streaming that inflates global ring dispersion)
    sig_1d_tot = np.asarray(gal["sig_1d_loc"] if "sig_1d_loc" in gal else gal["sig_1d_tot"], dtype=np.float64)
    m_hi_tot = float(gal["m_hi"])
    r90_hi = float(gal["r90_hi"])

    # 1. Fit smooth analytic Sigma_HI(R) matching M_HI and radial profile
    sig0, rc, rd, r_max = fit_smooth_sigma_profile(r_mid, sigma_hi, r90_hi, m_hi_tot)

    # 2. Smooth velocity dispersion profile sigma_tot(R) matched to FIRE-2 galaxy
    ok = (sigma_hi > 1e-3) & (sig_1d_tot > 0.5) & (r_mid <= r_max)
    if np.sum(ok) >= 3:
        w_s = sigma_hi[ok] * r_mid[ok]
        s_med = float(np.sum(w_s * sig_1d_tot[ok]) / np.sum(w_s))
        f_th = float(np.clip(np.sum(w_s * (sig_th_3d[ok] ** 2)) / max(np.sum(w_s * (sig_1d_tot[ok] ** 2)), 1e-6), 0.15, 0.90))
        if np.sum(ok) >= 4:
            p = np.polyfit(r_mid[ok], sig_1d_tot[ok], 1, w=np.sqrt(w_s))
            # Enforce non-increasing dispersion profile (physical ISM)
            slope = float(np.clip(p[0], -2.0, 0.0))
            inter = float(p[1])
        else:
            slope, inter = 0.0, s_med
    else:
        s_med, f_th, slope, inter = 9.0, 0.5, 0.0, 9.0

    def sigma_tot_fn(R):
        val = inter + slope * R
        return np.clip(val, max(3.5, 0.6 * s_med), min(35.0, 1.4 * s_med))

    # 3. Matched vertical Gaussian scale height h_z
    #    First sample cylindrical radii R_p so we can match 3D (c/a)_HI exactly for EQ_Matched.
    rg = np.linspace(0.0, r_max, 4000)
    xg = np.clip(rg / rd, 0.0, 40.0)
    pdf = rg * (rc + 1.0) / (rc + np.exp(xg))
    cdf = np.cumsum(0.5 * (pdf[:-1] + pdf[1:]) * np.diff(rg))
    cdf = np.concatenate([[0.0], cdf / max(cdf[-1], 1e-30)])

    u = rng.uniform(0.0, 1.0, size=n_part)
    R_p = np.interp(u, cdf, rg)
    phi_p = rng.uniform(0.0, 2.0 * math.pi, size=n_part)
    z_unit = rng.normal(0.0, 1.0, size=n_part)

    if mode == "EQ_Thin":
        hz = 0.15
    elif mode in ("EQ_Matched", "EQ_Matched_ZeroOff"):
        # Match the FIRE-2 galaxy's actual 3D minor-to-major axis ratio (c/a)_HI
        # within R_90,HI via 3 fixed-point steps (prevents halo-tail outliers from
        # over-inflating h_z while preserving constant h_z for exact radial Jeans balance).
        ca_target = float(np.clip(float(gal["ca_hi"]), 0.06, 0.90))
        r_ref_rad = float(np.sqrt(0.5 * np.mean(R_p[R_p <= max(r90_hi, 1.0)] ** 2))) if np.any(R_p <= max(r90_hi, 1.0)) else max(0.5 * r90_hi, 0.4)
        hz = float(np.clip(ca_target * r_ref_rad, 0.12, 0.85 * max(r90_hi, 1.0)))
        for _ in range(3):
            z_try = hz * z_unit
            in90_t = (R_p * R_p + z_try * z_try) <= max(r90_hi, 1.0) ** 2
            if np.sum(in90_t) < 50:
                break
            sig_r2 = 0.5 * float(np.mean(R_p[in90_t] ** 2))
            sig_z2 = float(np.mean(z_try[in90_t] ** 2))
            ca_cur = math.sqrt(max(sig_z2, 1e-12) / max(sig_r2, 1e-12))
            if ca_cur > 1e-6:
                hz = float(np.clip(hz * (ca_target / ca_cur), 0.12, 0.90 * max(r90_hi, 1.0)))
    else:
        raise ValueError(f"Unknown equilibrium control mode: {mode}")

    z_p = hz * z_unit
    r3d_p = np.sqrt(R_p * R_p + z_p * z_p)

    # 5. Exact 3D cylindrical Jeans radial equilibrium v_phi(R, z)
    #    -g_R(R, z) = v_ref(r3d)^2 * R / r3d^2
    #    (1/rho) d(rho * sigma_tot^2)/dR = sigma_tot^2 * d(ln Sigma)/dR + d(sigma_tot^2)/dR
    vref_p = np.interp(r3d_p, r_grid, v_ref_grid)
    sig_tot_p = sigma_tot_fn(R_p)
    xp = np.clip(R_p / rd, 0.0, 40.0)
    dln_sig_dR = -np.exp(xp) / (rd * (rc + np.exp(xp)))
    # Derivative of sigma_tot^2 where unclipped
    uncl = (inter + slope * R_p > max(3.5, 0.6 * s_med)) & (inter + slope * R_p < min(35.0, 1.4 * s_med))
    ds2_dR = np.where(uncl, 2.0 * sig_tot_p * slope, 0.0)

    grav_term = (vref_p * vref_p) * (R_p * R_p) / np.maximum(r3d_p * r3d_p, 1e-8)
    press_term = R_p * (sig_tot_p * sig_tot_p * dln_sig_dR + ds2_dR)
    vphi2_raw = grav_term + press_term
    pressure_floor_frac = float(np.mean(vphi2_raw < 0.0))
    vphi_p = np.sqrt(np.maximum(vphi2_raw, 0.0))

    # Split dispersion into resolved isotropic turbulence + sub-particle thermal broadening
    sig_th_p = math.sqrt(f_th) * sig_tot_p
    sig_turb_p = math.sqrt(max(1.0 - f_th, 0.0)) * sig_tot_p

    px = R_p * np.cos(phi_p)
    py = R_p * np.sin(phi_p)
    vx = -vphi_p * np.sin(phi_p) + rng.normal(0.0, sig_turb_p)
    vy = vphi_p * np.cos(phi_p) + rng.normal(0.0, sig_turb_p)
    vz = rng.normal(0.0, sig_turb_p)

    hi_pos = np.column_stack([px, py, z_p]).astype(np.float64)
    hi_vel = np.column_stack([vx, vy, vz]).astype(np.float64)
    hi_m = np.full(n_part, m_hi_tot / float(n_part), dtype=np.float64)

    # Measure resulting 3D (c/a) of the control cloud within R_90
    in90 = r3d_p <= max(r90_hi, 1.0)
    if np.sum(in90) > 20:
        p90 = hi_pos[in90]
        I_t = (p90.T @ p90) / float(len(p90))
        ev = np.sort(np.maximum(np.linalg.eigvalsh(I_t), 1e-12))
        ca_eq = float(math.sqrt(ev[0] / ev[2]))
    else:
        ca_eq = float("nan")

    x_star_rot = np.asarray(gal["x_star_rot"], dtype=np.float64) if mode == "EQ_Matched" else np.zeros(3, dtype=np.float64)

    return {
        "hi_pos": hi_pos,
        "hi_vel": hi_vel,
        "hi_m": hi_m,
        "hi_sig_th": sig_th_p.astype(np.float64),
        "x_star_rot": x_star_rot,
        "r_grid": r_grid,
        "v_ref_grid": v_ref_grid,
        "v_cmid_grid": v_ref_grid,  # spherical equilibrium potential
        "v_ref_max": float(gal["v_ref_max"]),
        "r_fid": float(gal["r_fid"]),
        "m_hi": m_hi_tot,
        "hz_used": hz,
        "ca_eq": ca_eq,
        "pressure_floor_frac": pressure_floor_frac,
        "sig_tot_med": s_med,
        "rd_kpc": rd,
        "rc_param": rc,
    }


def generate_null_thin_disc(seed: int = 7, n_part: int = 80000):
    """
    Analytical thin equilibrium benchmark disc (v_c = 65 tanh(R/1.5),
    Sigma propto exp(-R/2.5), sigma = 8 km/s, h_z = 0.15 kpc, M_HI = 5e8 Msun).
    """
    rng = np.random.default_rng(seed)
    r_d = rng.exponential(scale=2.5, size=int(n_part * 1.05))
    r_d = r_d[r_d < 11.0][:n_part]
    n_p = len(r_d)
    phi_d = rng.uniform(0.0, 2.0 * math.pi, size=n_p)
    z_d = rng.normal(0.0, 0.15, size=n_p)
    r3d = np.sqrt(r_d * r_d + z_d * z_d)
    v_c = 65.0 * np.tanh(r3d / 1.5)
    v_phi = np.sqrt(np.maximum((v_c * v_c) * (r_d * r_d) / np.maximum(r3d * r3d, 1e-8) - (r_d / 2.5) * 64.0, 0.0))

    px = r_d * np.cos(phi_d)
    py = r_d * np.sin(phi_d)
    vx = -v_phi * np.sin(phi_d) + rng.normal(0.0, 4.0, size=n_p)
    vy = v_phi * np.cos(phi_d) + rng.normal(0.0, 4.0, size=n_p)
    vz = rng.normal(0.0, 4.0, size=n_p)
    sig_th = np.full(n_p, math.sqrt(64.0 - 16.0), dtype=np.float64)

    r_grid = np.linspace(0.05, 15.0, 300)
    v_ref_grid = 65.0 * np.tanh(r_grid / 1.5)

    return {
        "hi_pos": np.column_stack([px, py, z_d]),
        "hi_vel": np.column_stack([vx, vy, vz]),
        "hi_m": np.full(n_p, 5e8 / float(n_p), dtype=np.float64),
        "hi_sig_th": sig_th,
        "x_star_rot": np.zeros(3, dtype=np.float64),
        "r_grid": r_grid,
        "v_ref_grid": v_ref_grid,
        "v_cmid_grid": v_ref_grid,
        "v_ref_max": 65.0,
        "r_fid": 65.0 / 35.0,
        "m_hi": 5e8,
    }


def project_to_sky(pos_3d: np.ndarray, vel_3d: np.ndarray, inc_deg: float, phi_deg: float, pa_deg: float):
    """
    Rotate disc-frame (x, y, z) by azimuth phi_deg, incline by inc_deg around
    major axis, and rotate on sky by kinematic position angle pa_deg (measured
    counter-clockwise from +x axis to the receding major axis).

    Convention:
      - At pa_deg = 0: receding major axis lies along +x_sky, minor axis along +y_sky,
        so a circular orbit with v_phi > 0 has v_los = +v_phi * sin(i) * cos(theta)
        where cos(theta) = x_maj / R.
    """
    phi = math.radians(phi_deg)
    cp, sp = math.cos(phi), math.sin(phi)
    x1 = pos_3d[:, 0] * cp - pos_3d[:, 1] * sp
    y1 = pos_3d[:, 0] * sp + pos_3d[:, 1] * cp
    z1 = pos_3d[:, 2]

    vx1 = vel_3d[:, 0] * cp - vel_3d[:, 1] * sp
    vy1 = vel_3d[:, 0] * sp + vel_3d[:, 1] * cp
    vz1 = vel_3d[:, 2]

    inc = math.radians(inc_deg)
    ci, si = math.cos(inc), math.sin(inc)
    # Incline: major axis along x1, minor axis along y_inc = y1*ci - z1*si, LOS = y1*si + z1*ci
    x_maj = x1
    y_min = y1 * ci - z1 * si
    v_los = vy1 * si + vz1 * ci

    pa = math.radians(pa_deg)
    cpa, spa = math.cos(pa), math.sin(pa)
    x_sky = x_maj * cpa - y_min * spa
    y_sky = x_maj * spa + y_min * cpa
    return x_sky, y_sky, v_los


def generate_mock_cube(
    hi_pos: np.ndarray,
    hi_vel: np.ndarray,
    hi_m: np.ndarray,
    hi_sig_th: np.ndarray,
    inc_deg: float,
    phi_deg: float,
    pa_deg: float,
    dist_mpc: float,
    survey_cfg: dict,
    seed: int,
    x_star_rot: np.ndarray = None,
    max_npix: int = 141,
):
    """
    Synthesize a noisy 3D 21 cm HI data cube (Jy/beam) via optically thin flux
    deposition with Cloud-in-Cell spatial interpolation, exact error-function
    channel integration, Gaussian telescope beam convolution, and spatially
    beam-correlated Gaussian thermal noise at exact RMS sigma_ch_jy.
    """
    beam_arcsec = float(survey_cfg["beam_arcsec"])
    pix_arcsec = float(survey_cfg["pix_arcsec"])
    dv = float(survey_cfg["dv_kms"])
    sigma_ch = float(survey_cfg["sigma_ch_jy"])

    sig_inst = dv / 2.354820045
    kpc_per_pix = pix_arcsec * PC_PER_ARCSEC_1MPC * dist_mpc / 1000.0
    beam_pix = beam_arcsec / pix_arcsec
    n_pix_beam = BEAM_OMEGA_FACTOR * beam_pix * beam_pix
    sig_beam = beam_pix / 2.354820045

    x_sky, y_sky, v_los = project_to_sky(hi_pos, hi_vel, inc_deg, phi_deg, pa_deg)

    # Project stellar/optical center onto sky
    if x_star_rot is not None:
        xs_s, ys_s, _ = project_to_sky(
            np.asarray(x_star_rot, dtype=np.float64).reshape(1, 3),
            np.zeros((1, 3), dtype=np.float64),
            inc_deg, phi_deg, pa_deg,
        )
        star_dx_kpc, star_dy_kpc = float(xs_s[0]), float(ys_s[0])
    else:
        star_dx_kpc, star_dy_kpc = 0.0, 0.0

    # Adaptive compact field-of-view covering >= 99% of HI emission + beam padding
    r_sky = np.hypot(x_sky, y_sky)
    ord_r = np.argsort(r_sky)
    cdf_r = np.cumsum(hi_m[ord_r]) / max(float(np.sum(hi_m)), 1e-30)
    r98_kpc = float(np.interp(0.985, cdf_r, r_sky[ord_r]))
    half_pix = int(math.ceil(max(r98_kpc * 1.45 / kpc_per_pix, 3.0 * beam_pix) + 4.0 * beam_pix))
    half_pix = int(np.clip(half_pix, 24, max_npix // 2))
    nx = ny = 2 * half_pix + 1
    xc_dyn = yc_dyn = float(half_pix)

    # Adaptive velocity axis covering >= 99.5% of HI velocity range + >= 14 line-free channels
    ord_v = np.argsort(v_los)
    cdf_v = np.cumsum(hi_m[ord_v]) / max(float(np.sum(hi_m)), 1e-30)
    v_lo_p = float(np.interp(0.002, cdf_v, v_los[ord_v]))
    v_hi_p = float(np.interp(0.998, cdf_v, v_los[ord_v]))
    vmax_span = max(abs(v_lo_p), abs(v_hi_p)) + 35.0
    n_half_v = int(np.clip(math.ceil(vmax_span / dv), 28, 95))
    vel = np.arange(-n_half_v, n_half_v + 1, dtype=np.float64) * dv
    v_edges = (np.arange(-n_half_v, n_half_v + 2, dtype=np.float64) - 0.5) * dv
    nv = len(vel)

    # Optically thin flux per particle: F_j [Jy km/s] = M_HI / (2.356e5 * D_Mpc^2)
    flux_j = hi_m / (FLUX_MASS_CONST * (dist_mpc ** 2))
    px = x_sky / kpc_per_pix + xc_dyn
    py = y_sky / kpc_per_pix + yc_dyn
    ok = (px >= 1.0) & (px < nx - 2.0) & (py >= 1.0) & (py < ny - 2.0)

    cube = np.zeros((nv, ny, nx), dtype=np.float64)
    if np.any(ok):
        px_u, py_u, vl_u = px[ok], py[ok], v_los[ok]
        fl_u = flux_j[ok] / dv  # Jy (flux density averaged over dv)
        sv_u = np.sqrt(hi_sig_th[ok] ** 2 + sig_inst ** 2)
        inv_s2 = 1.0 / (math.sqrt(2.0) * sv_u)

        ix0 = np.floor(px_u).astype(np.int32)
        iy0 = np.floor(py_u).astype(np.int32)
        fx = px_u - ix0
        fy = py_u - iy0
        w00 = (1.0 - fx) * (1.0 - fy) * fl_u
        w10 = fx * (1.0 - fy) * fl_u
        w01 = (1.0 - fx) * fy * fl_u
        w11 = fx * fy * fl_u
        i00 = iy0 * nx + ix0
        i10 = i00 + 1
        i01 = i00 + nx
        i11 = i01 + 1
        nxy = ny * nx

        for iv in range(nv):
            near = np.abs(vl_u - vel[iv]) < (4.2 * sv_u + dv)
            if not np.any(near):
                continue
            fv = 0.5 * (
                erf((v_edges[iv + 1] - vl_u[near]) * inv_s2[near])
                - erf((v_edges[iv] - vl_u[near]) * inv_s2[near])
            )
            cube[iv] = (
                np.bincount(i00[near], w00[near] * fv, minlength=nxy)
                + np.bincount(i10[near], w10[near] * fv, minlength=nxy)
                + np.bincount(i01[near], w01[near] * fv, minlength=nxy)
                + np.bincount(i11[near], w11[near] * fv, minlength=nxy)
            ).reshape(ny, nx)

    # Convolve with synthesized Gaussian beam and convert Jy/pix -> Jy/beam
    cube = gaussian_filter(cube, sigma=(0.0, sig_beam, sig_beam), mode="constant") * n_pix_beam

    # Add spatially beam-correlated Gaussian thermal noise with exact RMS sigma_ch
    rng = np.random.default_rng(seed)
    raw_noise = rng.standard_normal(cube.shape)
    corr_noise = gaussian_filter(raw_noise, sigma=(0.0, sig_beam / math.sqrt(2.0), sig_beam / math.sqrt(2.0)), mode="nearest")
    n_std = float(np.std(corr_noise))
    if n_std > 0:
        cube += corr_noise * (sigma_ch / n_std)

    return {
        "cube": cube.astype(np.float32),
        "vel": vel,
        "dv": dv,
        "beam_arcsec": beam_arcsec,
        "pix_arcsec": pix_arcsec,
        "dist_mpc": dist_mpc,
        "kpc_per_pix": kpc_per_pix,
        "beam_pix": beam_pix,
        "b_fwhm_kpc": beam_pix * kpc_per_pix,
        "sigma_ch_jy": sigma_ch,
        "xc_dyn": xc_dyn,
        "yc_dyn": yc_dyn,
        "xc_star": xc_dyn + star_dx_kpc / kpc_per_pix,
        "yc_star": yc_dyn + star_dy_kpc / kpc_per_pix,
        "true_inc_deg": inc_deg,
        "true_pa_deg": pa_deg,
        "true_phi_deg": phi_deg,
    }
