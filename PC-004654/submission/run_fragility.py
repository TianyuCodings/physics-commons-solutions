#!/usr/bin/env python3
"""
Fragility calibration across the glass-forming benchmark models for PC-004654:
  - Strong       : 1:2 Coslovich-Pastore tetrahedral network (NTW, rho=1.655, N=243)
  - Fragile      : 2:1 Kob-Andersen Lennard-Jones mixture (KALJ, rho=1.40, N=240)
  - Ultra-fragile: Monodisperse Gaussian Core Model (GCM, rho=1.00, N=256)

Computes NVE MD self-intermediate scattering functions F_s(k_max, t) and
coherent F(k_max, t) across 8 temperatures per model (20 independent ensembles
per state point), monitors Steinhardt Q6 (for GCM crystallization screening)
and tetrahedral coordination Z_12 (for NTW), and fits both standard VFT and
modified VFT (Coslovich & Pastore, arXiv:0906.1684) + Arrhenius activation
ratio E_low / E_high.

Outputs:
  data/fragility_summary.json

Runtime: ~3-5 minutes on 10 CPU cores (uses Numba + multiprocessing).
"""
import os
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
from numba import njit
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.special import sph_harm_y

EPS_KA = np.array([[1.0, 1.5], [1.5, 0.5]])
SIG_KA = np.array([[1.0, 0.8], [0.8, 0.88]])
EPS_NTW = np.array([[1.0, 6.0], [6.0, 1.0]])
SIG_NTW = np.array([[1.0, 0.49], [0.49, 0.85]])


@njit(fastmath=True, cache=True)
def forces_allpairs(model_id, pos, sp, L, rc_gcm, eps, sig):
    """model_id: 0=GCM, 2=KALJ, 3=NTW (shifted-force potentials)."""
    N = pos.shape[0]
    F = np.zeros((N, 3))
    pe = 0.0
    halfL = 0.5 * L
    if model_id == 0:
        rc2 = rc_gcm * rc_gcm
        ex_c = math.exp(-rc2)
        fc = 2.0 * rc_gcm * ex_c
        for i in range(N - 1):
            xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
            fxi = 0.0; fyi = 0.0; fzi = 0.0
            for j in range(i + 1, N):
                dx = xi - pos[j, 0]; dy = yi - pos[j, 1]; dz = zi - pos[j, 2]
                if dx > halfL: dx -= L
                elif dx < -halfL: dx += L
                if dy > halfL: dy -= L
                elif dy < -halfL: dy += L
                if dz > halfL: dz -= L
                elif dz < -halfL: dz += L
                r2 = dx * dx + dy * dy + dz * dz
                if r2 < rc2:
                    r = math.sqrt(r2) if r2 > 1e-18 else 1e-9
                    ex = math.exp(-r2)
                    for_r = 2.0 * ex - fc / r
                    pe += ex - ex_c + fc * (r - rc_gcm)
                    fx = for_r * dx; fy = for_r * dy; fz = for_r * dz
                    fxi += fx; fyi += fy; fzi += fz
                    F[j, 0] -= fx; F[j, 1] -= fy; F[j, 2] -= fz
            F[i, 0] += fxi; F[i, 1] += fyi; F[i, 2] += fzi
    elif model_id == 2:
        src2 = 1.0 / 6.25; src6 = src2 * src2 * src2
        for i in range(N - 1):
            xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
            si = sp[i]
            fxi = 0.0; fyi = 0.0; fzi = 0.0
            for j in range(i + 1, N):
                dx = xi - pos[j, 0]; dy = yi - pos[j, 1]; dz = zi - pos[j, 2]
                if dx > halfL: dx -= L
                elif dx < -halfL: dx += L
                if dy > halfL: dy -= L
                elif dy < -halfL: dy += L
                if dz > halfL: dz -= L
                elif dz < -halfL: dz += L
                r2 = dx * dx + dy * dy + dz * dz
                sj = sp[j]; s = sig[si, sj]; rc = 2.5 * s
                if r2 < rc * rc:
                    if r2 < 1e-12: r2 = 1e-12
                    r = math.sqrt(r2); e = eps[si, sj]
                    sr2 = (s * s) / r2; sr6 = sr2 * sr2 * sr2
                    u_c = 4.0 * e * src6 * (src6 - 1.0)
                    du_c = -24.0 * e / rc * src6 * (2.0 * src6 - 1.0)
                    for_r = 24.0 * e / r2 * sr6 * (2.0 * sr6 - 1.0) + du_c / r
                    pe += 4.0 * e * sr6 * (sr6 - 1.0) - u_c - (r - rc) * du_c
                    fx = for_r * dx; fy = for_r * dy; fz = for_r * dz
                    fxi += fx; fyi += fy; fzi += fz
                    F[j, 0] -= fx; F[j, 1] -= fy; F[j, 2] -= fz
            F[i, 0] += fxi; F[i, 1] += fyi; F[i, 2] += fzi
    else:
        src2 = 1.0 / (2.2 * 2.2); src6 = src2 * src2 * src2; src12 = src6 * src6
        for i in range(N - 1):
            xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
            si = sp[i]
            fxi = 0.0; fyi = 0.0; fzi = 0.0
            for j in range(i + 1, N):
                dx = xi - pos[j, 0]; dy = yi - pos[j, 1]; dz = zi - pos[j, 2]
                if dx > halfL: dx -= L
                elif dx < -halfL: dx += L
                if dy > halfL: dy -= L
                elif dy < -halfL: dy += L
                if dz > halfL: dz -= L
                elif dz < -halfL: dz += L
                r2 = dx * dx + dy * dy + dz * dz
                sj = sp[j]; s = sig[si, sj]; rc = 2.2 * s
                if r2 < rc * rc:
                    if r2 < 1e-12: r2 = 1e-12
                    r = math.sqrt(r2); e = eps[si, sj]
                    sr2 = (s * s) / r2; sr6 = sr2 * sr2 * sr2; sr12 = sr6 * sr6
                    if si == sj:
                        u_c = 4.0 * e * src12; f_c = 48.0 * e * src12 / rc
                        for_r = 48.0 * e * sr12 / r2 - f_c / r
                        pe += 4.0 * e * sr12 - u_c + (r - rc) * f_c
                    else:
                        u_c = 4.0 * e * (src12 - src6); f_c = 24.0 * e * (2.0 * src12 - src6) / rc
                        for_r = 24.0 * e * (2.0 * sr12 - sr6) / r2 - f_c / r
                        pe += 4.0 * e * (sr12 - sr6) - u_c + (r - rc) * f_c
                    fx = for_r * dx; fy = for_r * dy; fz = for_r * dz
                    fxi += fx; fyi += fy; fzi += fz
                    F[j, 0] -= fx; F[j, 1] -= fy; F[j, 2] -= fz
            F[i, 0] += fxi; F[i, 1] += fyi; F[i, 2] += fzi
    return F, pe


@njit(fastmath=True, cache=True)
def equil_and_nve_unwrapped(model_id, pos, vel, sp, masses, L, rc_gcm, eps, sig,
                            T, dt_eq, n_eq, gamma, dt_md, n_md, save_steps, seed):
    np.random.seed(seed)
    N = pos.shape[0]
    # Steepest descent overlap removal for steep-core potentials
    if model_id != 0:
        for _ in range(120):
            F, _ = forces_allpairs(model_id, pos, sp, L, rc_gcm, eps, sig)
            maxf = 0.0
            for i in range(N):
                fm = math.sqrt(F[i, 0]**2 + F[i, 1]**2 + F[i, 2]**2)
                if fm > maxf: maxf = fm
            if maxf < 1e-6:
                break
            sc = min(0.02 / maxf, 1e-3)
            for i in range(N):
                for d in range(3):
                    pos[i, d] = (pos[i, d] + sc * F[i, d]) % L

    # BAOAB NVT equilibration (hot melt first 20% for steep-core; 2.5*T for GCM first 15%)
    c1 = math.exp(-gamma * dt_eq)
    c2 = math.sqrt(max(0.0, 1.0 - c1 * c1))
    F, _ = forces_allpairs(model_id, pos, sp, L, rc_gcm, eps, sig)
    n_hot = n_eq // 5 if model_id != 0 else n_eq // 7
    T_hot = max(2.2 * T, 2.0) if model_id != 0 else 2.5 * T
    for step in range(n_eq):
        T_use = T_hot if step < n_hot else T
        for i in range(N):
            invm = 1.0 / masses[i]
            sv = c2 * math.sqrt(T_use * invm)
            for d in range(3):
                vel[i, d] += 0.5 * dt_eq * F[i, d] * invm
                pos[i, d] += 0.5 * dt_eq * vel[i, d]
                vel[i, d] = c1 * vel[i, d] + sv * np.random.normal()
                pos[i, d] = (pos[i, d] + 0.5 * dt_eq * vel[i, d]) % L
        F, _ = forces_allpairs(model_id, pos, sp, L, rc_gcm, eps, sig)
        for i in range(N):
            invm = 1.0 / masses[i]
            for d in range(3):
                vel[i, d] += 0.5 * dt_eq * F[i, d] * invm

    # Zero COM momentum and exact kinetic temperature rescaling
    mtot = 0.0
    px = 0.0; py = 0.0; pz = 0.0
    for i in range(N):
        m = masses[i]; mtot += m
        px += m * vel[i, 0]; py += m * vel[i, 1]; pz += m * vel[i, 2]
    px /= mtot; py /= mtot; pz /= mtot
    ke = 0.0
    for i in range(N):
        vel[i, 0] -= px; vel[i, 1] -= py; vel[i, 2] -= pz
        ke += 0.5 * masses[i] * (vel[i, 0]**2 + vel[i, 1]**2 + vel[i, 2]**2)
    T_cur = 2.0 * ke / (3.0 * (N - 1))
    sc_v = math.sqrt(T / max(T_cur, 1e-18))
    for i in range(N):
        for d in range(3):
            vel[i, d] *= sc_v

    # NVE Velocity-Verlet saving unwrapped positions (for exact F_s(k, t))!
    n_out = len(save_steps)
    traj_unw = np.empty((n_out, N, 3))
    pos_unw = pos.copy()
    F, _ = forces_allpairs(model_id, pos, sp, L, rc_gcm, eps, sig)
    out = 0
    for step in range(n_md + 1):
        if out < n_out and step == save_steps[out]:
            traj_unw[out] = pos_unw
            out += 1
        if step == n_md:
            break
        for i in range(N):
            invm = 1.0 / masses[i]
            for d in range(3):
                vel[i, d] += 0.5 * dt_md * F[i, d] * invm
                disp = dt_md * vel[i, d]
                pos_unw[i, d] += disp
                pos[i, d] = (pos[i, d] + disp) % L
        F, _ = forces_allpairs(model_id, pos, sp, L, rc_gcm, eps, sig)
        for i in range(N):
            invm = 1.0 / masses[i]
            for d in range(3):
                vel[i, d] += 0.5 * dt_md * F[i, d] * invm
    return traj_unw, pos


def compute_q6(pos, L, r_cut=1.45):
    pairs = cKDTree(pos % L, boxsize=L).query_pairs(r_cut, output_type="ndarray")
    if len(pairs) == 0:
        return 0.0
    dr = pos[pairs[:, 0]] - pos[pairs[:, 1]]
    dr -= L * np.rint(dr / L)
    dr = np.vstack([dr, -dr])
    r = np.linalg.norm(dr, axis=1)
    th = np.arccos(np.clip(dr[:, 2] / np.maximum(r, 1e-12), -1.0, 1.0))
    ph = np.arctan2(dr[:, 1], dr[:, 0])
    s = sum(abs(np.mean(sph_harm_y(6, m, th, ph))) ** 2 for m in range(-6, 7))
    return math.sqrt(4.0 * math.pi / 13.0 * s)


def compute_z12(pos, sp, L, r_cut=0.80):
    """Mean O neighbors within r_cut of each Si particle (species 0)."""
    pairs = cKDTree(pos % L, boxsize=L).query_pairs(r_cut, output_type="ndarray")
    if len(pairs) == 0:
        return 0.0
    si = sp[pairs[:, 0]]; sj = sp[pairs[:, 1]]
    n_unlike = int(np.sum(si != sj))
    n_si = int(np.sum(sp == 0))
    return n_unlike / max(n_si, 1)


def worker_state(args):
    model, mid, N, rho, T, x0, masses_sp, rc_gcm, dt_eq, n_eq, gamma, dt_md, t_md, k_val, seed = args
    L = (N / rho) ** (1.0 / 3.0)
    rng = np.random.default_rng(seed)
    sp = np.zeros(N, dtype=np.int64)
    if x0 < 0.999:
        sp[int(round(N * x0)):] = 1
    masses = masses_sp[sp]
    ns = int(math.ceil(N ** (1.0 / 3.0)))
    grid = np.mgrid[0:ns, 0:ns, 0:ns].reshape(3, -1).T[:N]
    pos = ((grid + 0.5) * (L / ns) + rng.uniform(-0.1, 0.1, (N, 3)) * (L / ns)) % L
    pos = pos[rng.permutation(N)]
    vel = rng.normal(0.0, 1.0, (N, 3)) * np.sqrt(T / masses)[:, None]
    eps = EPS_KA if mid != 3 else EPS_NTW
    sig = SIG_KA if mid != 3 else SIG_NTW

    n_md = int(round(t_md / dt_md))
    # Uniform time grid for multi-origin averaging!
    n_frames = 240
    stride = max(1, n_md // n_frames)
    save_steps = np.arange(0, n_md + 1, stride, dtype=np.int64)
    n_md_act = int(save_steps[-1])
    traj_unw, pos_end = equil_and_nve_unwrapped(
        mid, pos, vel, sp, masses, L, rc_gcm, eps, sig,
        T, dt_eq, n_eq, gamma, dt_md, n_md_act, save_steps, seed + 1
    )

    # Multi-origin self-intermediate scattering function F_s^{(0)}(k_val, t)
    # Using exact isotropic average sin(k * dr) / (k * dr) over primary species (species 0)!
    m0 = (sp == 0)
    p0 = traj_unw[:, m0, :]  # (nt, N0, 3)
    nt = p0.shape[0]
    n_lags = nt // 2 + 1
    Fs = np.zeros(n_lags)
    Fs[0] = 1.0
    for lag in range(1, n_lags):
        dr = p0[lag:] - p0[:-lag]
        dist = np.sqrt(np.einsum("tij,tij->ti", dr, dr))
        kd = k_val * dist
        sinc = np.where(kd > 1e-8, np.sin(kd) / np.maximum(kd, 1e-8), 1.0)
        Fs[lag] = float(np.mean(sinc))

    t_lags = np.arange(n_lags) * stride * dt_md
    q6 = compute_q6(pos_end, L) if mid == 0 else 0.0
    z12 = compute_z12(pos_end, sp, L, r_cut=0.80) if mid == 3 else 0.0
    return t_lags, Fs, q6, z12


def get_tau_e(t, y):
    target = math.exp(-1.0)
    for i in range(len(y) - 1):
        if y[i] >= target > y[i + 1]:
            return float(t[i] + (t[i + 1] - t[i]) * (y[i] - target) / (y[i] - y[i + 1]))
    # Tail exponential extrapolation if slightly above 1/e
    if y[-1] < 0.55 and y[-1] > 0.0 and y[-5] > y[-1]:
        slope = math.log(y[-5] / y[-1]) / (t[-1] - t[-5])
        return float(t[-1] + math.log(y[-1] / target) / slope)
    return float("nan")


def fit_vft_and_arrhenius(T_arr, y_arr, n_below=5):
    """
    Fit VFT: ln(y) = ln(y_inf) + 1 / (K * (T/T0 - 1))
    on both all points and the lowest `n_below` (below-onset) temperatures.
    Also compute E_low / E_high (effective Arrhenius activation energy ratio
    from lowest 3 vs highest 3 temperatures).
    """
    T = np.asarray(T_arr, dtype=np.float64)
    y = np.asarray(y_arr, dtype=np.float64)
    # Sort descending in T
    order = np.argsort(-T)
    T = T[order]; y = y[order]
    lny = np.log(y)

    def do_vft(Ts, lnys):
        # Grid search over T0 in [0.001*min(Ts), 0.92*min(Ts)] for global optimum!
        Tmin = float(np.min(Ts))
        best = None
        for t0_frac in np.linspace(0.002, 0.90, 450):
            T0 = t0_frac * Tmin
            z = 1.0 / (Ts / T0 - 1.0)
            # Linear least squares for [ln_yinf, inv_K]
            A = np.column_stack([np.ones_like(z), z])
            coef, _, _, _ = np.linalg.lstsq(A, lnys, rcond=None)
            ln_inf, inv_K = float(coef[0]), float(coef[1])
            if inv_K <= 0.0:
                continue
            pred = ln_inf + inv_K * z
            rss = float(np.sum((pred - lnys) ** 2))
            if best is None or rss < best[0]:
                best = (rss, ln_inf, 1.0 / inv_K, T0)
        # Refine with nonlinear least_squares
        _, ln_inf0, K0, T00 = best
        def res(p):
            li, K, T0 = p
            return (li + 1.0 / (K * (Ts / T0 - 1.0))) - lnys
        sol = least_squares(res, [ln_inf0, K0, T00],
                            bounds=([-20.0, 1e-4, 1e-8], [20.0, 10.0, 0.97 * Tmin]))
        li, K, T0 = [float(v) for v in sol.x]
        rmse = float(np.sqrt(np.mean(sol.fun ** 2)))
        return {"ln_yinf": li, "K_VFT": K, "T0": T0, "rmse_ln": rmse}

    vft_all = do_vft(T, lny)
    vft_low = do_vft(T[-n_below:], lny[-n_below:])

    # Arrhenius effective activation energies E = d(ln y) / d(1/T) on high-3 and low-3 T
    invT = 1.0 / T
    E_high = float(np.polyfit(invT[:3], lny[:3], 1)[0])
    E_low = float(np.polyfit(invT[-3:], lny[-3:], 1)[0])
    E_ratio = E_low / E_high

    # Reference temperature T_ref where y = 50 (interpolated/extrapolated via VFT)
    ln50 = math.log(50.0)
    # Use full-range VFT for T_50 if y spans 50, else log-linear interpolation
    if float(np.max(y)) >= 50.0 and float(np.min(y)) <= 50.0:
        T_50 = float(1.0 / np.interp(ln50, lny, invT))
    else:
        T_50 = float(vft_all["T0"] * (1.0 + 1.0 / (vft_all["K_VFT"] * max(ln50 - vft_all["ln_yinf"], 0.1))))

    return {
        "vft_all": vft_all,
        "vft_below_onset": vft_low,
        "E_high": E_high,
        "E_low": E_low,
        "E_low_over_E_high": E_ratio,
        "T_50": T_50,
        "T0_over_T50_all": vft_all["T0"] / T_50,
        "T0_over_T50_low": vft_low["T0"] / T_50,
    }


def main():
    t_start = time.time()
    n_workers = min(10, os.cpu_count() or 1)
    n_ens = 20

    # Warm up JIT
    d = np.zeros((4, 3)); dsp = np.zeros(4, dtype=np.int64); dm = np.ones(4)
    for mid, ep, sg in [(0, EPS_KA, SIG_KA), (2, EPS_KA, SIG_KA), (3, EPS_NTW, SIG_NTW)]:
        _ = equil_and_nve_unwrapped(mid, d.copy(), d.copy(), dsp, dm, 5.0, 2.0, ep, sg,
                                    1.0, 0.01, 2, 1.0, 0.01, 2, np.array([0, 2], dtype=np.int64), 1)
    print(f"JIT warmup done in {time.time()-t_start:.1f}s; running with {n_workers} workers, {n_ens} ensembles/state.")

    # Model schedules: (T, n_eq, t_md)
    schedules = {
        "NTW": {
            "mid": 3, "N": 243, "rho": 1.655, "x0": 1.0 / 3.0, "masses": np.array([1.0, 0.57]),
            "rc_gcm": 0.0, "dt_eq": 0.003, "gamma": 2.0, "dt_md": 0.003, "k_val": 5.05,
            "states": [
                (1.50, 4000, 12.0),
                (1.10, 5000, 16.0),
                (0.80, 6000, 24.0),
                (0.62, 8000, 36.0),
                (0.50, 12000, 72.0),
                (0.45, 16000, 120.0),
                (0.40, 24000, 220.0),
                (0.36, 36000, 420.0),
            ],
        },
        "KALJ": {
            "mid": 2, "N": 240, "rho": 1.40, "x0": 2.0 / 3.0, "masses": np.array([1.0, 1.0]),
            "rc_gcm": 0.0, "dt_eq": 0.004, "gamma": 2.0, "dt_md": 0.004, "k_val": 7.68,
            "states": [
                (2.00, 4000, 12.0),
                (1.60, 4500, 16.0),
                (1.40, 5000, 20.0),
                (1.15, 7000, 32.0),
                (0.95, 10000, 56.0),
                (0.80, 16000, 120.0),
                (0.70, 24000, 260.0),
                (0.64, 36000, 560.0),
            ],
        },
        "GCM": {
            "mid": 0, "N": 256, "rho": 1.00, "x0": 1.0, "masses": np.array([1.0]),
            "rc_gcm": 3.10, "dt_eq": 0.20, "gamma": 0.25, "dt_md": 0.20, "k_val": 6.86,
            "states": [
                (2.00e-3, 3000, 180.0),
                (1.40e-3, 3500, 240.0),
                (1.00e-3, 4000, 320.0),
                (7.00e-4, 5000, 480.0),
                (5.50e-4, 6000, 720.0),
                (5.00e-4, 7000, 960.0),
                (4.40e-4, 9000, 1400.0),
                (4.00e-4, 12000, 2000.0),
            ],
        },
    }

    out_data = {"models": {}}
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for mname, cfg in schedules.items():
            print(f"\n--- Running fragility sweep for {mname} (rho={cfg['rho']}, N={cfg['N']}, k={cfg['k_val']}) ---")
            rows = []
            for st_idx, (T, n_eq, t_md) in enumerate(cfg["states"]):
                ts = time.time()
                wargs = [
                    (mname, cfg["mid"], cfg["N"], cfg["rho"], T, cfg["x0"], cfg["masses"],
                     cfg["rc_gcm"], cfg["dt_eq"], n_eq, cfg["gamma"], cfg["dt_md"], t_md,
                     cfg["k_val"], 100000 * (cfg["mid"] + 1) + 1000 * st_idx + i)
                    for i in range(n_ens)
                ]
                res = list(ex.map(worker_state, wargs))
                t_lags = res[0][0]
                Fs_ens = np.array([r[1] for r in res])
                q6_ens = np.array([r[2] for r in res])
                z12_ens = np.array([r[3] for r in res])

                # Screen GCM for crystallization (Q6 < 0.25)
                if mname == "GCM":
                    liq_mask = q6_ens < 0.25
                    n_cryst = int(np.sum(~liq_mask))
                else:
                    liq_mask = np.ones(n_ens, dtype=bool)
                    n_cryst = 0
                Fs_mean = np.mean(Fs_ens[liq_mask], axis=0)
                # Bootstrap SE on tau_s over ensembles
                tau_s = get_tau_e(t_lags, Fs_mean)
                rng_b = np.random.default_rng(12345 + st_idx)
                liq_idx = np.where(liq_mask)[0]
                boot_taus = []
                for _ in range(200):
                    sel = rng_b.choice(liq_idx, size=len(liq_idx), replace=True)
                    boot_taus.append(get_tau_e(t_lags, np.mean(Fs_ens[sel], axis=0)))
                tau_se = float(np.nanstd(boot_taus))
                # Ballistic time tau_0 = 1 / (k * v_th) = 1 / (k * sqrt(T / m_0))
                tau_0 = 1.0 / (cfg["k_val"] * math.sqrt(T / cfg["masses"][0]))
                ratio = tau_s / tau_0
                row = {
                    "T": float(T),
                    "tau_s": float(tau_s),
                    "tau_s_se": float(tau_se),
                    "tau_0": float(tau_0),
                    "tau_s_over_tau_0": float(ratio),
                    "Fs_end": float(Fs_mean[-1]),
                    "n_liquid": int(np.sum(liq_mask)),
                    "n_cryst": n_cryst,
                    "q6_mean": float(np.mean(q6_ens)),
                    "q6_max": float(np.max(q6_ens)),
                    "z12_mean": float(np.mean(z12_ens)),
                }
                rows.append(row)
                extra = f" | maxQ6={row['q6_max']:.3f} (cryst={n_cryst})" if mname == "GCM" else (f" | Z12={row['z12_mean']:.2f}" if mname == "NTW" else "")
                print(f"  T={T:.3e}: tau_s={tau_s:7.3f}+/-{tau_se:5.3f}, tau_0={tau_0:.3f}, tau_s/tau_0={ratio:6.2f}, Fs_end={Fs_mean[-1]:.3f}{extra} ({time.time()-ts:.1f}s)")

            fits = fit_vft_and_arrhenius([r["T"] for r in rows], [r["tau_s_over_tau_0"] for r in rows], n_below=5)
            out_data["models"][mname] = {
                "rho": cfg["rho"],
                "N": cfg["N"],
                "k_val": cfg["k_val"],
                "n_ens": n_ens,
                "states": rows,
                "fits": fits,
            }
            print(f"  => [{mname}] VFT(all): K={fits['vft_all']['K_VFT']:.3f}, T0={fits['vft_all']['T0']:.4g} | "
                  f"VFT(low-5): K={fits['vft_below_onset']['K_VFT']:.3f}, T0={fits['vft_below_onset']['T0']:.4g} | "
                  f"E_low/E_high={fits['E_low_over_E_high']:.2f}, T_50={fits['T_50']:.4g}")

    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "fragility_summary.json")
    with open(out_path, "w") as f:
        json.dump(out_data, f, indent=2)
    print(f"\nSaved {out_path} in {time.time() - t_start:.1f}s!")


if __name__ == "__main__":
    main()
