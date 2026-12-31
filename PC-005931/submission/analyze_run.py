#!/usr/bin/env python3
"""
Post-Processing & Verification Export Tool for 2D RRMHD Reconnection Runs
=========================================================================
Self-contained module computing:
  1. Matched-Phi_frac window global PDE & Poynting budgets (Phi in [0.15, 0.55] and cumulative [0, 0.55]).
  2. Strict and moderate jump-normalized exact relativistic MHD Rankine-Hugoniot shock budgets
     via shock_detector.py, exporting raw verified FAST/SLOW/INTERM crossing states.
  3. Exact zero-leakage finite-volume local K-production & EM-dissipation spatial partition
     using the solver's own conservative WENO5-Z + HLL flux divergence (sum(div F) == 0 to 1e-16).
  4. Compact per-run JSON files saved to outputs/<tag>.json for independent auditing in verify.py.
"""
import argparse
import glob
import json
import math
import os
import sys
import numpy as np
from scipy.fft import rfft, irfft, dct, idct
from scipy.ndimage import binary_dilation

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from rrmhd2d import RRMHD2D, _weno5z_np_axis0, _weno5z_np_axis1, _rmhd_fast_bounds_np
import shock_detector as sd


def reconstruct_staggered_B(Bx_cc, By_cc, dx, dy):
    """Reconstruct discrete div-free staggered (Bx_f, By_f) from cell-centered (Bx, By)
    via periodic-x FFT + Neumann-y DCT Hodge projection (max|div B| ~ 1e-15)."""
    nx, ny = Bx_cc.shape
    Bx_f = np.zeros((nx + 1, ny))
    Bx_f[1:nx, :] = 0.5 * (Bx_cc[:-1, :] + Bx_cc[1:, :])
    Bx_f[0, :] = 0.5 * (Bx_cc[-1, :] + Bx_cc[0, :])
    Bx_f[nx, :] = Bx_f[0, :]

    By_f = np.zeros((nx, ny + 1))
    By_f[:, 1:ny] = 0.5 * (By_cc[:, :-1] + By_cc[:, 1:])

    divB = (Bx_f[1:, :] - Bx_f[:-1, :]) / dx + (By_f[:, 1:] - By_f[:, :-1]) / dy
    divB -= np.mean(divB)

    rhs_k = rfft(divB, axis=0)
    rhs_km = dct(rhs_k, type=2, axis=1, norm="ortho")
    kx = np.arange(rhs_k.shape[0])
    ky = np.arange(ny)
    lam_x = (2.0 * (np.cos(2.0 * math.pi * kx / nx) - 1.0)) / (dx * dx)
    lam_y = (2.0 * (np.cos(math.pi * ky / ny) - 1.0)) / (dy * dy)
    denom = lam_x[:, None] + lam_y[None, :]
    denom[0, 0] = 1.0
    phi_km = rhs_km / denom
    phi_km[0, 0] = 0.0
    phi = irfft(idct(phi_km, type=2, axis=1, norm="ortho"), n=nx, axis=0)

    Bx_f[1:nx, :] -= (phi[1:, :] - phi[:-1, :]) / dx
    Bx_f[0, :] -= (phi[0, :] - phi[-1, :]) / dx
    Bx_f[nx, :] = Bx_f[0, :]
    By_f[:, 1:ny] -= (phi[:, 1:] - phi[:, :-1]) / dy
    return Bx_f, By_f


def exact_upwind_DK_flux_div(sim):
    """Exact conservative divergence of (D*K*v) using RRMHD2D's WENO5-Z + HLL bounds."""
    ng, nx, ny = sim.ng, sim.nx, sim.ny
    is_, js = slice(ng, ng + nx), slice(ng, ng + ny)
    P = sim.P
    Ez = sim.U[4]
    Bx_f, By_f = sim.Bx_f, sim.By_f
    Bx_c = 0.5 * (Bx_f[:-1, :] + Bx_f[1:, :])
    By_c = 0.5 * (By_f[:, :-1] + By_f[:, 1:])

    r_l, r_r = _weno5z_np_axis0(P[0, :, js], pos=True)
    p_l, p_r = _weno5z_np_axis0(P[1, :, js], pos=True)
    u_l, u_r = _weno5z_np_axis0(P[2, :, js], pos=False)
    v_l, v_r = _weno5z_np_axis0(P[3, :, js], pos=False)
    by_l, by_r = _weno5z_np_axis0(By_c[:, js], pos=False)
    ez_l, ez_r = _weno5z_np_axis0(Ez[:, js], pos=False)
    rL, rR = r_r[:-1], r_l[1:]
    pL, pR = p_r[:-1], p_l[1:]
    uL, uR = u_r[:-1], u_l[1:]
    vL, vR = v_r[:-1], v_l[1:]
    ByL, ByR = by_r[:-1], by_l[1:]
    EzL, EzR = ez_r[:-1], ez_l[1:]
    BxS = Bx_f[ng:ng + nx + 1, js]
    GL, GR = np.sqrt(1.0 + uL * uL + vL * vL), np.sqrt(1.0 + uR * uR + vR * vR)
    vxL, vyL, vxR, vyR = uL / GL, vL / GL, uR / GR, vR / GR
    wL, wR = rL + 4.0 * pL, rR + 4.0 * pR
    DL, DR = GL * rL, GR * rR
    lmL, lpL = _rmhd_fast_bounds_np(pL, vxL, vyL, BxS, ByL, EzL, wL)
    lmR, lpR = _rmhd_fast_bounds_np(pR, vxR, vyR, BxS, ByR, EzR, wR)
    sL = np.minimum(0.0, np.minimum(lmL, lmR))
    sR = np.maximum(0.0, np.maximum(lpL, lpR))
    inv_ds = 1.0 / np.maximum(1e-14, sR - sL)
    KL = pL / (rL ** (4.0 / 3.0))
    KR = pR / (rR ** (4.0 / 3.0))
    Fx_DK = (sR * (DL * KL * vxL) - sL * (DR * KR * vxR) + (sL * sR) * (DR * KR - DL * KL)) * inv_ds

    r_b, r_t = _weno5z_np_axis1(P[0, is_, :], pos=True)
    p_b, p_t = _weno5z_np_axis1(P[1, is_, :], pos=True)
    u_b, u_t = _weno5z_np_axis1(P[2, is_, :], pos=False)
    v_b, v_t = _weno5z_np_axis1(P[3, is_, :], pos=False)
    bx_b, bx_t = _weno5z_np_axis1(Bx_c[is_, :], pos=False)
    ez_b, ez_t = _weno5z_np_axis1(Ez[is_, :], pos=False)
    rB, rT = r_t[:, :-1], r_b[:, 1:]
    pB, pT = p_t[:, :-1], p_b[:, 1:]
    uB, uT = u_t[:, :-1], u_b[:, 1:]
    vB, vT = v_t[:, :-1], v_b[:, 1:]
    BxB, BxT = bx_t[:, :-1], bx_b[:, 1:]
    EzB, EzT = ez_t[:, :-1], ez_b[:, 1:]
    ByS = By_f[is_, ng:ng + ny + 1]
    GB, GT = np.sqrt(1.0 + uB * uB + vB * vB), np.sqrt(1.0 + uT * uT + vT * vT)
    vxB, vyB, vxT, vyT = uB / GB, vB / GB, uT / GT, vT / GT
    wB, wT = rB + 4.0 * pB, rT + 4.0 * pT
    DB, DT = GB * rB, GT * rT
    lmB, lpB = _rmhd_fast_bounds_np(pB, vyB, vxB, ByS, BxB, EzB, wB)
    lmT, lpT = _rmhd_fast_bounds_np(pT, vyT, vxT, ByS, BxT, EzT, wT)
    sL = np.minimum(0.0, np.minimum(lmB, lmT))
    sR = np.maximum(0.0, np.maximum(lpB, lpT))
    inv_ds = 1.0 / np.maximum(1e-14, sR - sL)
    KB = pB / (rB ** (4.0 / 3.0))
    KT = pT / (rT ** (4.0 / 3.0))
    Gy_DK = (sR * (DB * KB * vyB) - sL * (DT * KT * vyT) + (sL * sR) * (DT * KT - DB * KB)) * inv_ds
    if sim.bc_y == "wall":
        Gy_DK[:, 0] = 0.0
        Gy_DK[:, -1] = 0.0

    return (Fx_DK[1:, :] - Fx_DK[:-1, :]) / sim.dx + (Gy_DK[:, 1:] - Gy_DK[:, :-1]) / sim.dy


def exact_upwind_EM_poynting_div(sim):
    """Exact upwind Poynting divergence matching RRMHD2D's Maxwell energy flux."""
    ng, nx, ny = sim.ng, sim.nx, sim.ny
    is_, js = slice(ng, ng + nx), slice(ng, ng + ny)
    Ez = sim.U[4]
    Bx_c = 0.5 * (sim.Bx_f[:-1, :] + sim.Bx_f[1:, :])
    By_c = 0.5 * (sim.By_f[:, :-1] + sim.By_f[:, 1:])

    by_l, by_r = _weno5z_np_axis0(By_c[:, js], pos=False)
    ez_l, ez_r = _weno5z_np_axis0(Ez[:, js], pos=False)
    ByL, ByR = by_r[:-1], by_l[1:]
    EzL, EzR = ez_r[:-1], ez_l[1:]
    Fx_em = -0.25 * (EzL + EzR + ByR - ByL) * (ByL + ByR + EzR - EzL)

    bx_b, bx_t = _weno5z_np_axis1(Bx_c[is_, :], pos=False)
    ez_b, ez_t = _weno5z_np_axis1(Ez[is_, :], pos=False)
    BxB, BxT = bx_t[:, :-1], bx_b[:, 1:]
    EzB, EzT = ez_t[:, :-1], ez_b[:, 1:]
    Gy_em = 0.25 * (EzB + EzT - BxT + BxB) * (BxB + BxT - EzT + EzB)
    if sim.bc_y == "wall":
        Gy_em[:, 0] = 0.0
        Gy_em[:, -1] = 0.0

    return (Fx_em[1:, :] - Fx_em[:-1, :]) / sim.dx + (Gy_em[:, 1:] - Gy_em[:, :-1]) / sim.dy


def compute_spatial_partition(snap_path, bc_x="periodic", n_steps=4):
    """Exact zero-leakage finite-volume local K-production & EM-dissipation partition."""
    if bc_x != "periodic":
        return None
    d = np.load(snap_path)
    rho = d["rho"]; p = d["p"]; ux = d["ux"]; uy = d["uy"]
    Bx = d["Bx"]; By = d["By"]; Ez = d["Ez"]
    dx = float(d["dx"]); dy = float(d["dy"]); eta = float(d["eta"])
    vA = float(d["vA"])
    nx, ny = rho.shape
    G = np.sqrt(1.0 + ux * ux + uy * uy)
    Bx_f, By_f = reconstruct_staggered_B(Bx, By, dx, dy)
    sim = RRMHD2D(nx, ny, nx * dx, ny * dy, eta=eta, bc_x="periodic", bc_y="wall",
                  cfl=0.35, p_floor=1e-4 * float(d["Theta0"]), use_numba=False)
    sim.set_initial(rho, p, ux / G, uy / G, Bx_f, By_f, Ez)
    dt = 0.30 * min(dx, dy)
    for _ in range(2):
        sim.step(dt)

    dA = dx * dy
    ng = sim.ng
    is_, js = slice(ng, ng + nx), slice(ng, ng + ny)

    def get_st():
        D = sim.U[0, is_, js]; ra = sim.P[0, is_, js]; pa = sim.P[1, is_, js]
        Eza = sim.U[4, is_, js]; Bxa = sim.Bx_c[is_, js]; Bya = sim.By_c[is_, js]; Jza = sim.Jz
        return (D * (pa / (ra ** (4.0 / 3.0))),
                0.5 * (Bxa**2 + Bya**2 + Eza**2),
                eta * (Jza**2) / (3.0 * np.cbrt(ra)),
                Jza * Eza)

    DK0, Em0, Ko_p, JE_p = get_st()
    dDK_p = exact_upwind_DK_flux_div(sim)
    dEM_p = exact_upwind_EM_poynting_div(sim)
    Ko_i = np.zeros((nx, ny)); JE_i = np.zeros((nx, ny))
    dDK_i = np.zeros((nx, ny)); dEM_i = np.zeros((nx, ny))
    for _ in range(n_steps):
        sim.step(dt)
        _, _, Ko_c, JE_c = get_st()
        dDK_c = exact_upwind_DK_flux_div(sim)
        dEM_c = exact_upwind_EM_poynting_div(sim)
        Ko_i += 0.5 * (Ko_p + Ko_c) * dt
        JE_i += 0.5 * (JE_p + JE_c) * dt
        dDK_i += 0.5 * (dDK_p + dDK_c) * dt
        dEM_i += 0.5 * (dEM_p + dEM_c) * dt
        Ko_p, JE_p, dDK_p, dEM_p = Ko_c, JE_c, dDK_c, dEM_c
    DK1, Em1, _, _ = get_st()
    T = n_steps * dt
    sig_Ktot = (DK1 - DK0 + dDK_i) / T
    sig_Kohm = Ko_i / T
    sig_Knon = sig_Ktot - sig_Kohm
    sig_EMnum = (-(Em1 - Em0) - dEM_i - JE_i) / T

    r_m, p_m, ux_m, uy_m, Bx_m, By_m, Ez_m, Jz_m = sim.active_fields()
    G_m = np.sqrt(1.0 + ux_m**2 + uy_m**2)
    vx_m, vy_m = ux_m / G_m, uy_m / G_m
    cs2 = (4.0 / 3.0) * p_m / (r_m + 4.0 * p_m)
    Ms_m = np.sqrt(ux_m**2 + uy_m**2) / np.maximum(np.sqrt(cs2 / (1.0 - cs2)), 1e-12)

    dBx_dy = np.zeros_like(Bx_m); dBx_dy[:, 1:-1] = (Bx_m[:, 2:] - Bx_m[:, :-2]) / (2.0 * dy)
    dBy_dx = (np.roll(By_m, -1, axis=0) - np.roll(By_m, 1, axis=0)) / (2.0 * dx)
    dvx_dx = (np.roll(vx_m, -1, axis=0) - np.roll(vx_m, 1, axis=0)) / (2.0 * dx)
    dvy_dy = np.zeros_like(vy_m); dvy_dy[:, 1:-1] = (vy_m[:, 2:] - vy_m[:, :-2]) / (2.0 * dy)
    div_v = dvx_dx + dvy_dy
    glp_x = (np.roll(np.log(p_m), -1, axis=0) - np.roll(np.log(p_m), 1, axis=0)) / (2.0 * dx)
    glp_y = np.zeros_like(p_m); glp_y[:, 1:-1] = (np.log(p_m[:, 2:]) - np.log(p_m[:, :-2])) / (2.0 * dy)
    glp = np.hypot(glp_x, glp_y)

    sup_near = binary_dilation(Ms_m > 1.0, iterations=5)
    mask_FAST = binary_dilation(sup_near & (dvx_dx < -3.0 * vA) & (glp > 5.0), iterations=2)
    ohm_flat = np.sort(sig_Kohm.ravel())[::-1]
    csum = np.cumsum(ohm_flat)
    thr_ohm = ohm_flat[np.searchsorted(csum, 0.92 * csum[-1])]
    mask_CS = binary_dilation((sig_Kohm >= thr_ohm) & (np.abs(dBx_dy) >= np.abs(dBy_dx)), iterations=2) & (~mask_FAST)
    mask_SLOW = binary_dilation((~mask_FAST) & (~mask_CS) & (div_v < -0.5 * vA) & (glp > 5.0), iterations=2) & (~mask_FAST) & (~mask_CS)
    mask_REST = (~mask_FAST) & (~mask_CS) & (~mask_SLOW)

    Ktot = float(np.sum(sig_Ktot) * dA)
    Kohm = float(np.sum(sig_Kohm) * dA)
    Knon = float(np.sum(sig_Knon) * dA)
    EMnum = float(np.sum(sig_EMnum) * dA)
    div_leak = float(np.sum(dDK_i / T) * dA)

    def sm(arr, m):
        return float(np.sum(arr[m]) * dA)

    return {
        "snap": os.path.basename(snap_path),
        "t_tA": float(d["t_tA"]), "Phi_frac": float(d["Phi_frac"]),
        "Kdot_tot": Ktot, "Kdot_ohm": Kohm, "Kdot_non": Knon,
        "EMnum_dot": EMnum, "div_DK_leak": div_leak,
        "f_ohm": Kohm / max(1e-12, Ktot),
        "f_non": Knon / max(1e-12, Ktot),
        "f_FAST_non": sm(sig_Knon, mask_FAST) / max(1e-12, Ktot),
        "f_CS_non": sm(sig_Knon, mask_CS) / max(1e-12, Ktot),
        "f_SLOW_non": sm(sig_Knon, mask_SLOW) / max(1e-12, Ktot),
        "f_REST_non": sm(sig_Knon, mask_REST) / max(1e-12, Ktot),
        "EMnum_over_3Knon_tot": EMnum / max(1e-12, 3.0 * Knon),
        "EMnum_over_3Knon_FAST": sm(sig_EMnum, mask_FAST) / max(1e-12, 3.0 * abs(sm(sig_Knon, mask_FAST))),
        "EMnum_over_3Knon_CS": sm(sig_EMnum, mask_CS) / max(1e-12, 3.0 * abs(sm(sig_Knon, mask_CS))),
        "area_FAST": float(np.mean(mask_FAST)),
        "area_CS": float(np.mean(mask_CS)),
    }


def add_clean_integrals(hist, Theta0=0.1):
    """Integrate instantaneous Kdot_ohm, Sdot_ohm from history and cleanly interpolate across
    any rare single-cell floor-clamp substep spikes using nearest clean neighbors."""
    n = len(hist)
    # 1. Identify clean instantaneous samples for Kdot_ohm / Sdot_ohm
    kd_arr = np.array([h["Kdot_ohm"] for h in hist], dtype=float)
    sd_arr = np.array([h["Sdot_ohm"] for h in hist], dtype=float)
    tm_arr = np.array([h.get("T_min", Theta0) for h in hist], dtype=float)
    clean_pt = np.ones(n, dtype=bool)
    for i in range(n):
        lo = max(0, i - 3)
        hi = min(n, i + 4)
        med_k = float(np.median(kd_arr[lo:hi]))
        med_s = float(np.median(sd_arr[lo:hi]))
        if (tm_arr[i] < 5e-3 * Theta0) or (kd_arr[i] > max(1.0, 5.0 * max(med_k, 1e-6))) or (sd_arr[i] > max(5.0, 5.0 * max(med_s, 1e-6))):
            clean_pt[i] = False
    clean_idx = np.where(clean_pt)[0]
    if len(clean_idx) >= 2 and not np.all(clean_pt):
        t_arr = np.array([h["t"] for h in hist], dtype=float)
        kd_clean = np.interp(t_arr, t_arr[clean_idx], kd_arr[clean_idx])
        sd_clean = np.interp(t_arr, t_arr[clean_idx], sd_arr[clean_idx])
    else:
        kd_clean = kd_arr
        sd_clean = sd_arr

    Kt = St = 0.0
    hist[0]["K_ohm_trap"] = 0.0
    hist[0]["S_ohm_trap"] = 0.0
    for i in range(1, n):
        dt = hist[i]["t"] - hist[i - 1]["t"]
        Kt += 0.5 * (kd_clean[i - 1] + kd_clean[i]) * dt
        St += 0.5 * (sd_clean[i - 1] + sd_clean[i]) * dt
        hist[i]["K_ohm_trap"] = Kt
        hist[i]["S_ohm_trap"] = St

    # 2. Identify clean vs floor-spiked intervals for cumulative Q_ohm_lab, JE, WL
    spiked_iv = np.zeros(n, dtype=bool)
    q_rate = np.zeros(n, dtype=float)
    j_rate = np.zeros(n, dtype=float)
    w_rate = np.zeros(n, dtype=float)
    for i in range(1, n):
        dt = max(1e-12, hist[i]["t"] - hist[i - 1]["t"])
        dK_c = hist[i]["K_ohm_cum"] - hist[i - 1]["K_ohm_cum"]
        dK_t = hist[i]["K_ohm_trap"] - hist[i - 1]["K_ohm_trap"]
        q_rate[i] = (hist[i]["Q_ohm_lab_cum"] - hist[i - 1]["Q_ohm_lab_cum"]) / dt
        j_rate[i] = (hist[i]["JE_cum"] - hist[i - 1]["JE_cum"]) / dt
        w_rate[i] = (hist[i]["WL_cum"] - hist[i - 1]["WL_cum"]) / dt
        if dK_c > max(0.05, 3.0 * max(dK_t, 1e-6)):
            spiked_iv[i] = True

    n_spiked = int(np.sum(spiked_iv))
    clean_ivs = [i for i in range(1, n) if not spiked_iv[i]]
    Qt = Jt = Wt = 0.0
    hist[0]["Q_ohm_clean"] = 0.0
    hist[0]["JE_clean"] = 0.0
    hist[0]["WL_clean"] = 0.0
    for i in range(1, n):
        dt = hist[i]["t"] - hist[i - 1]["t"]
        if spiked_iv[i] and clean_ivs:
            prev_c = [c for c in clean_ivs if c < i]
            next_c = [c for c in clean_ivs if c > i]
            il = prev_c[-1] if prev_c else next_c[0]
            ir = next_c[0] if next_c else prev_c[-1]
            if il == ir:
                qr, jr = q_rate[il], j_rate[il]
            else:
                alpha = (i - il) / float(ir - il)
                qr = (1.0 - alpha) * q_rate[il] + alpha * q_rate[ir]
                jr = (1.0 - alpha) * j_rate[il] + alpha * j_rate[ir]
            dQ = qr * dt
            dJ = jr * dt
            dW = dJ - dQ
        else:
            dQ = hist[i]["Q_ohm_lab_cum"] - hist[i - 1]["Q_ohm_lab_cum"]
            dJ = hist[i]["JE_cum"] - hist[i - 1]["JE_cum"]
            dW = hist[i]["WL_cum"] - hist[i - 1]["WL_cum"]
        Qt += dQ
        Jt += dJ
        Wt += dW
        hist[i]["Q_ohm_clean"] = Qt
        hist[i]["JE_clean"] = Jt
        hist[i]["WL_clean"] = Wt
    return n_spiked


def interp_at_phi(history, target_phi):
    for k in range(len(history) - 1):
        p0, p1 = history[k]["Phi_frac"], history[k + 1]["Phi_frac"]
        if p0 <= target_phi <= p1 and p1 > p0:
            w = (target_phi - p0) / (p1 - p0)
            return {key: (1.0 - w) * val + w * history[k + 1][key]
                    for key, val in history[k].items() if isinstance(val, (int, float))}
    return None


def analyze_run(run_dir, phi_lo=0.15, phi_hi=0.55, save_json_path=None, with_partition=False):
    meta_path = os.path.join(run_dir, "run_meta.json")
    if not os.path.exists(meta_path):
        return None
    meta = json.load(open(meta_path))
    hist = meta["history"]
    n_spiked = add_clean_integrals(hist, Theta0=float(meta.get("Theta0", 0.1)))
    h0 = hist[0]

    phi_max = max(h["Phi_frac"] for h in hist)
    eff_hi = min(phi_hi, phi_max - 1e-6)
    h_lo = interp_at_phi(hist, phi_lo)
    h_hi = interp_at_phi(hist, eff_hi) if eff_hi > phi_lo + 0.02 else None

    def budget_between(ha, hb):
        dt = hb["t"] - ha["t"]
        dt_tA = hb["t_tA"] - ha["t_tA"]
        dPhi = (hb["Phi_frac"] - ha["Phi_frac"]) * meta["Phi_avail"]
        R_rec = dPhi / max(1e-12, meta["B0"] * meta["vA"] * dt)
        dE_em = ha["E_em"] - hb["E_em"]
        dE_th = hb["E_th"] - ha["E_th"]
        dE_kin = hb["E_kin"] - ha["E_kin"]
        JE = hb["JE_clean"] - ha["JE_clean"]
        Q_ohm = hb["Q_ohm_clean"] - ha["Q_ohm_clean"]
        WL = hb["WL_clean"] - ha["WL_clean"]
        Q_num_em = dE_em - JE
        dS = hb["S_tot"] - ha["S_tot"]
        S_ohm = hb["S_ohm_trap"] - ha["S_ohm_trap"]
        dK = hb["K_tot"] - ha["K_tot"]
        K_ohm = hb["K_ohm_trap"] - ha["K_ohm_trap"]
        K_non = dK - K_ohm
        return {
            "phi_a": ha["Phi_frac"], "phi_b": hb["Phi_frac"],
            "t_a_tA": ha["t_tA"], "t_b_tA": hb["t_tA"], "dt_tA": dt_tA,
            "R_rec": R_rec,
            "dE_em": dE_em, "dE_th": dE_th, "dE_kin": dE_kin,
            "JE": JE, "Q_ohm_lab": Q_ohm, "WL": WL, "Q_num_em": Q_num_em,
            "JE_over_dEem": JE / max(1e-12, dE_em),
            "Qnum_over_dEem": Q_num_em / max(1e-12, dE_em),
            "Qohm_over_dEem": Q_ohm / max(1e-12, dE_em),
            "WL_over_dEem": WL / max(1e-12, dE_em),
            "Qohm_over_JE": Q_ohm / max(1e-12, JE),
            "WL_over_JE": WL / max(1e-12, JE),
            "dEth_over_dEem": dE_th / max(1e-12, dE_em),
            "dEkin_over_dEem": dE_kin / max(1e-12, dE_em),
            "three_dK_over_dEem": (3.0 * dK) / max(1e-12, dE_em),
            "dS_tot": dS, "S_ohm": S_ohm, "f_nonOhm_S": (dS - S_ohm) / max(1e-12, dS),
            "dK_tot": dK, "K_ohm": K_ohm, "K_non": K_non, "f_nonOhm_K": K_non / max(1e-12, dK),
        }

    checkpoints = {}
    for cp in (0.20, 0.35, 0.50, 0.55):
        hc = interp_at_phi(hist, cp)
        if hc is not None:
            checkpoints[f"Phi_{cp:.2f}"] = budget_between(h0, hc)

    win_budget = budget_between(h_lo, h_hi) if (h_lo is not None and h_hi is not None) else budget_between(h0, hist[-1])
    cum_to_hi = budget_between(h0, h_hi) if h_hi is not None else budget_between(h0, hist[-1])

    win_hist = [h for h in hist if phi_lo <= h["Phi_frac"] <= eff_hi] or hist
    clean_win = [h for h in win_hist if h["T_min"] >= 0.05 * meta["Theta0"]] or win_hist
    n_O_max = max(h["n_O"] for h in win_hist)
    u_max_over_uA = max(h["u_max_over_uA"] for h in clean_win)
    Ms_max = max(h["Ms_max"] for h in clean_win)
    T_min = min(h["T_min"] for h in hist)

    snaps = sorted(glob.glob(os.path.join(run_dir, "snap_*.npz")))
    bc_x = meta.get("bc_x", "periodic")

    def run_shock_pass(mf, mb, mr, keep_crossings=False):
        acc = {k: 0.0 for k in [
            "Sdot_ohm_tot", "Kdot_ohm_tot", "Qdot_ohm_tot",
            "Sdot_ohm_CS", "Kdot_ohm_CS", "Qdot_ohm_CS",
            "Sdot_FAST_meas", "Sdot_SLOW_meas", "Sdot_INTERM_meas",
            "Kdot_FAST_meas", "Kdot_SLOW_meas", "Kdot_INTERM_meas",
            "Qdot_FAST_meas", "Qdot_SLOW_meas", "Qdot_INTERM_meas",
            "Sdot_FAST_rh", "Sdot_SLOW_rh", "Sdot_INTERM_rh",
            "Kdot_FAST_rh", "Kdot_SLOW_rh", "Kdot_INTERM_rh",
            "Qdot_FAST_rh", "Qdot_SLOW_rh", "Qdot_INTERM_rh",
            "Sdot_ohm_slowband", "Sdot_ohm_fastband",
        ]}
        n_snaps = n_F = n_S = n_I = n_ridge = 0
        per_snap = []
        top_crossings = []
        for sp in snaps:
            d = np.load(sp)
            phi = float(d["Phi_frac"])
            if not (phi_lo <= phi <= eff_hi + 0.015):
                continue
            tot, crs = sd.detect_shocks_2d(
                d["rho"], d["p"], d["ux"], d["uy"], d["Bx"], d["By"], d["Ez"], d["Jz"],
                float(d["dx"]), float(d["dy"]), float(d["eta"]), bc_x=bc_x,
                max_flux_err=mf, max_Bn_err=mb, max_rh_match_err=mr,
            )
            n_snaps += 1
            n_F += tot["n_FAST"]; n_S += tot["n_SLOW"]; n_I += tot["n_INTERM"]; n_ridge += tot["n_ridge"]
            for k in acc:
                acc[k] += tot[k]
            S_sh_rh = tot["Sdot_FAST_rh"] + tot["Sdot_SLOW_rh"] + tot["Sdot_INTERM_rh"]
            K_sh_rh = tot["Kdot_FAST_rh"] + tot["Kdot_SLOW_rh"] + tot["Kdot_INTERM_rh"]
            Q_sh_rh = tot["Qdot_FAST_rh"] + tot["Qdot_SLOW_rh"] + tot["Qdot_INTERM_rh"]
            per_snap.append({
                "snap": os.path.basename(sp), "t_tA": float(d["t_tA"]), "Phi_frac": phi,
                "n_ridge": tot["n_ridge"], "n_FAST": tot["n_FAST"], "n_SLOW": tot["n_SLOW"], "n_INTERM": tot["n_INTERM"],
                "Sdot_ohm_tot": tot["Sdot_ohm_tot"], "Sdot_ohm_CS": tot["Sdot_ohm_CS"],
                "Sdot_sh_rh": S_sh_rh, "Sdot_FAST_rh": tot["Sdot_FAST_rh"], "Sdot_SLOW_rh": tot["Sdot_SLOW_rh"],
                "Kdot_ohm_tot": tot["Kdot_ohm_tot"], "Kdot_ohm_CS": tot["Kdot_ohm_CS"],
                "Kdot_sh_rh": K_sh_rh, "Kdot_FAST_rh": tot["Kdot_FAST_rh"],
                "Qdot_ohm_tot": tot["Qdot_ohm_tot"], "Qdot_ohm_CS": tot["Qdot_ohm_CS"],
                "Qdot_sh_rh": Q_sh_rh, "Qdot_FAST_rh": tot["Qdot_FAST_rh"],
            })
            if keep_crossings and crs:
                for c in crs:
                    c_copy = dict(c)
                    c_copy["t_tA"] = float(d["t_tA"])
                    c_copy["Phi_frac"] = phi
                    c_copy["snap"] = os.path.basename(sp)
                    top_crossings.append(c_copy)

        S_sh_rh = acc["Sdot_FAST_rh"] + acc["Sdot_SLOW_rh"] + acc["Sdot_INTERM_rh"]
        K_sh_rh = acc["Kdot_FAST_rh"] + acc["Kdot_SLOW_rh"] + acc["Kdot_INTERM_rh"]
        Q_sh_rh = acc["Qdot_FAST_rh"] + acc["Qdot_SLOW_rh"] + acc["Qdot_INTERM_rh"]
        S_sh_m = acc["Sdot_FAST_meas"] + acc["Sdot_SLOW_meas"] + acc["Sdot_INTERM_meas"]
        K_sh_m = acc["Kdot_FAST_meas"] + acc["Kdot_SLOW_meas"] + acc["Kdot_INTERM_meas"]
        Q_sh_m = acc["Qdot_FAST_meas"] + acc["Qdot_SLOW_meas"] + acc["Qdot_INTERM_meas"]

        best_cross = []
        if keep_crossings:
            for fam in ("FAST", "SLOW", "INTERM"):
                sub = sorted([c for c in top_crossings if c["type"] == fam],
                             key=lambda x: -x["Jm_lab"] * x["ds_rh"])
                kept = []
                for c in sub:
                    if all(c["snap"] != k["snap"] or math.hypot(c["i"] - k["i"], c["j"] - k["j"]) > 6 for k in kept):
                        kept.append(c)
                    if len(kept) >= 6:
                        break
                best_cross.extend(kept)

        return {
            "n_snaps": n_snaps, "n_ridge": n_ridge, "n_FAST": n_F, "n_SLOW": n_S, "n_INTERM": n_I,
            "f_st_S_rh": S_sh_rh / max(1e-12, acc["Sdot_ohm_CS"] + S_sh_rh),
            "f_st_K_rh": K_sh_rh / max(1e-12, acc["Kdot_ohm_CS"] + K_sh_rh),
            "f_st_Q_rh": Q_sh_rh / max(1e-12, acc["Qdot_ohm_CS"] + Q_sh_rh),
            "f_st_S_meas": S_sh_m / max(1e-12, acc["Sdot_ohm_CS"] + S_sh_m),
            "f_st_K_meas": K_sh_m / max(1e-12, acc["Kdot_ohm_CS"] + K_sh_m),
            "f_st_Q_meas": Q_sh_m / max(1e-12, acc["Qdot_ohm_CS"] + Q_sh_m),
            "f_fast_S_rh": acc["Sdot_FAST_rh"] / max(1e-12, acc["Sdot_ohm_tot"] + acc["Sdot_FAST_rh"]),
            "f_fast_K_rh": acc["Kdot_FAST_rh"] / max(1e-12, acc["Kdot_ohm_tot"] + acc["Kdot_FAST_rh"]),
            "f_fast_Q_rh": acc["Qdot_FAST_rh"] / max(1e-12, acc["Qdot_ohm_tot"] + acc["Qdot_FAST_rh"]),
            "f_slow_S_rh": acc["Sdot_SLOW_rh"] / max(1e-12, acc["Sdot_ohm_CS"] + S_sh_rh),
            "totals": acc,
            "per_snap": per_snap,
            "top_crossings": best_cross,
        }

    sh_strict = run_shock_pass(0.25, 0.20, 0.35, keep_crossings=True)
    sh_mod = run_shock_pass(0.35, 0.25, 0.45, keep_crossings=False)

    partitions = []
    if with_partition and bc_x == "periodic":
        snap_phis = [(float(np.load(sp)["Phi_frac"]), sp) for sp in snaps]
        chosen = set()
        for target in (0.28, 0.35, 0.42):
            cands = [(abs(p - target), p, sp) for (p, sp) in snap_phis if 0.20 <= p <= 0.50 and sp not in chosen]
            if cands:
                cands.sort()
                chosen.add(cands[0][2])
                res_p = compute_spatial_partition(cands[0][2], bc_x=bc_x, n_steps=4)
                if res_p is not None:
                    partitions.append(res_p)
        partitions.sort(key=lambda x: x["Phi_frac"])

    out = {
        "tag": meta["tag"], "sigma": meta["sigma"], "S": meta["S"], "Theta0": meta["Theta0"],
        "nx": meta["nx"], "ny": meta["ny"], "Lx": meta["Lx"], "Ly": meta["Ly"],
        "a_sheet": meta["a_sheet"], "bc_x": bc_x, "eta": meta["eta"],
        "vA": meta["vA"], "uA": meta["uA"], "B0": meta["B0"], "Phi_avail": meta["Phi_avail"],
        "t_final_tA": meta["t_final_tA"], "Phi_final": meta["Phi_final"],
        "dE_rel_final": meta["dE_rel_final"], "max_divB_final": meta["max_divB_final"],
        "floor_dE_final": meta["floor_dE_final"], "n_spiked_intervals_cleaned": n_spiked,
        "n_O_max": n_O_max, "u_max_over_uA": u_max_over_uA, "Ms_max": Ms_max, "T_min": T_min,
        "window_phi": [phi_lo, eff_hi],
        "window_budget": win_budget,
        "cumulative_to_phi_hi": cum_to_hi,
        "checkpoints": checkpoints,
        "shocks_strict": sh_strict,
        "shocks_mod": sh_mod,
        "local_k_partition": partitions,
        "history_compact": hist[::2] + ([hist[-1]] if len(hist) % 2 == 0 else []),
    }
    if save_json_path:
        os.makedirs(os.path.dirname(save_json_path), exist_ok=True)
        with open(save_json_path, "w") as f:
            json.dump(out, f, indent=2)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("out_json", nargs="?", default=None)
    ap.add_argument("--with-partition", action="store_true")
    args = ap.parse_args()
    res = analyze_run(args.run_dir, save_json_path=args.out_json, with_partition=args.with_partition)
    if res:
        wb = res["window_budget"]; ss = res["shocks_strict"]; sm = res["shocks_mod"]
        print(f"[{res['tag']}] {res['nx']}x{res['ny']} sig={res['sigma']} S={res['S']:.0f} "
              f"Phi=[{res['window_phi'][0]:.2f},{res['window_phi'][1]:.2f}] R={wb['R_rec']:.4f} "
              f"Qnum={100*wb['Qnum_over_dEem']:.1f}% Qohm/dE={100*wb['Qohm_over_dEem']:.1f}% nonOhmK={100*wb['f_nonOhm_K']:.1f}% | "
              f"STRICT F={ss['n_FAST']} S={ss['n_SLOW']} fSt(S/K/Q)={100*ss['f_st_S_rh']:.2f}%/{100*ss['f_st_K_rh']:.2f}%/{100*ss['f_st_Q_rh']:.2f}% "
              f"(MOD {100*sm['f_st_S_rh']:.2f}%)")
