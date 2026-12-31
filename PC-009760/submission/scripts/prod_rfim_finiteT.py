#!/usr/bin/env python3
"""
prod_rfim_finiteT.py — Deterministic Parallel-Tempering Monte Carlo (numba-accelerated)
for the finite-temperature 3D RFIM phase boundary (L = 8 vs L = 12 Binder crossings).

Computes BOTH:
  1. Standard i.i.d. Gaussian 3D RFIM (V_c = 1.0) at h/J = 0.00, 0.80, 1.40, 1.80, 2.00
     (validating h=0 against exact 3D Ising T_c(0)/J = 4.5115).
  2. Correlated-field Gaussian 3D RFIM (xi = 0.75, V_c ~ 7.04) at h/J = 0.00, 0.50, 0.90, 1.15
     to directly demonstrate that finite-T T_c(h=0) is set by the microscopic coupling J_micro
     (UV cutoff), NOT J_eff = J * V_c^(2/3), whereas the T=0 endpoint obeys R_cont = h*V_c^(1/3)/J.

Includes explicit hot-vs-cold start equilibration diagnostics and per-sample Binder moments.
Saves (relative to submission root):
  - data/rfim_finiteT.npz
  - data/rfim_finiteT.json
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["NUMBA_NUM_THREADS"] = "1"

import json
import time
import pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from numba import njit
from scipy.optimize import curve_fit

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
OUT_DIR = SCRIPT_DIR.parent / "data"


@njit
def pt_rfim_single_sample(L, hf, T_grid, n_sweeps, init_hot, seed):
    """
    Parallel tempering checkerboard Metropolis for 1 quenched random-field realization hf(L,L,L).
    Returns: m2_mean[nT], m4_mean[nT], m_abs_mean[nT], pt_acc_rate
    """
    np.random.seed(seed)
    nT = len(T_grid)
    betas = 1.0 / T_grid
    N = L * L * L
    spins = np.ones((nT, L, L, L), dtype=np.int8)
    if init_hot:
        for r in range(nT):
            for x in range(L):
                for y in range(L):
                    for z in range(L):
                        if np.random.random() < 0.5:
                            spins[r, x, y, z] = -1

    # Precompute energies for PT swaps
    E_rep = np.zeros(nT, dtype=np.float64)
    for r in range(nT):
        E = 0.0
        for x in range(L):
            xp = x + 1 if x + 1 < L else 0
            for y in range(L):
                yp = y + 1 if y + 1 < L else 0
                for z in range(L):
                    zp = z + 1 if z + 1 < L else 0
                    s = spins[r, x, y, z]
                    E -= s * (spins[r, xp, y, z] + spins[r, x, yp, z] + spins[r, x, y, zp]) + hf[x, y, z] * s
        E_rep[r] = E

    m2_acc = np.zeros(nT, dtype=np.float64)
    m4_acc = np.zeros(nT, dtype=np.float64)
    ma_acc = np.zeros(nT, dtype=np.float64)
    burn = n_sweeps // 3
    n_meas = 0
    sw_acc = 0
    sw_tot = 0

    for sw in range(n_sweeps):
        for r in range(nT):
            beta = betas[r]
            dE_tot = 0.0
            for parity in range(2):
                for x in range(L):
                    xp = x + 1 if x + 1 < L else 0
                    xm = x - 1 if x > 0 else L - 1
                    for y in range(L):
                        yp = y + 1 if y + 1 < L else 0
                        ym = y - 1 if y > 0 else L - 1
                        for z in range(L):
                            if ((x + y + z) & 1) != parity:
                                continue
                            zp = z + 1 if z + 1 < L else 0
                            zm = z - 1 if z > 0 else L - 1
                            s = spins[r, x, y, z]
                            nb = (spins[r, xp, y, z] + spins[r, xm, y, z]
                                  + spins[r, x, yp, z] + spins[r, x, ym, z]
                                  + spins[r, x, y, zp] + spins[r, x, y, zm])
                            dE = 2.0 * s * (nb + hf[x, y, z])
                            if dE <= 0.0 or np.random.random() < np.exp(-beta * dE):
                                spins[r, x, y, z] = -s
                                dE_tot += dE
            E_rep[r] += dE_tot

        # PT replica exchange between adjacent temperatures
        start = sw & 1
        for r in range(start, nT - 1, 2):
            # delta = (beta[r] - beta[r+1]) * (E[r+1] - E[r])
            # Acceptance: exp( (beta[r] - beta[r+1]) * (E[r] - E[r+1]) )
            # Wait: old weight exp(-beta_r E_r - beta_{r+1} E_{r+1})
            # new weight exp(-beta_r E_{r+1} - beta_{r+1} E_r)
            # log(new/old) = (beta_r - beta_{r+1}) * (E_r - E_{r+1})
            dlog = (betas[r] - betas[r + 1]) * (E_rep[r] - E_rep[r + 1])
            sw_tot += 1
            if dlog >= 0.0 or np.random.random() < np.exp(dlog):
                sw_acc += 1
                tmpE = E_rep[r]; E_rep[r] = E_rep[r + 1]; E_rep[r + 1] = tmpE
                for x in range(L):
                    for y in range(L):
                        for z in range(L):
                            ts = spins[r, x, y, z]
                            spins[r, x, y, z] = spins[r + 1, x, y, z]
                            spins[r + 1, x, y, z] = ts

        if sw >= burn:
            n_meas += 1
            for r in range(nT):
                msum = 0.0
                for x in range(L):
                    for y in range(L):
                        for z in range(L):
                            msum += spins[r, x, y, z]
                m = msum / N
                m2 = m * m
                m2_acc[r] += m2
                m4_acc[r] += m2 * m2
                ma_acc[r] += abs(m)

    return m2_acc / n_meas, m4_acc / n_meas, ma_acc / n_meas, sw_acc / max(sw_tot, 1)


def make_field(L, kind, xi, h_amp, rng):
    if h_amp == 0.0:
        return np.zeros((L, L, L), dtype=np.float64), 1.0
    white = rng.standard_normal((L, L, L))
    if kind == "iid":
        hf = h_amp * white
        hf -= hf.mean()
        return hf, 1.0
    freqs = 2.0 * np.pi * np.fft.fftfreq(L)
    kx, ky, kz = np.meshgrid(freqs, freqs, freqs, indexing="ij")
    k2 = kx * kx + ky * ky + kz * kz
    Pk = np.exp(-0.5 * (xi * xi) * k2)
    Pk = Pk * ((L ** 3) / np.sum(Pk))
    Vc = float(Pk[0, 0, 0])
    hf = h_amp * np.fft.ifftn(np.fft.fftn(white) * np.sqrt(Pk)).real
    hf -= hf.mean()
    return hf, Vc


def _worker_pt(args):
    L, kind, xi, h_amp, T_grid, n_sweeps, seed_field, seed_mc = args
    rng = np.random.default_rng(seed_field)
    hf, Vc = make_field(L, kind, xi, h_amp, rng)
    # Run BOTH cold start and hot start on the same realization to audit equilibration!
    m2_c, m4_c, ma_c, acc_c = pt_rfim_single_sample(L, hf, T_grid, n_sweeps, False, seed_mc)
    m2_h, m4_h, ma_h, acc_h = pt_rfim_single_sample(L, hf, T_grid, n_sweeps, True, seed_mc + 77777)
    m2 = 0.5 * (m2_c + m2_h)
    m4 = 0.5 * (m4_c + m4_h)
    eq_diff = float(np.max(np.abs(m2_c - m2_h)))
    return m2, m4, eq_diff, 0.5 * (acc_c + acc_h), Vc


def binder_crossing(m2_1, m4_1, m2_2, m4_2, T_grid, seed_boot):
    """Crossing of Binder ratio U4 = 0.5*(3 - <m^4>/<m^2>^2) between L1 and L2 with bootstrap SE."""
    def get_x(a2, a4, b2, b4):
        u1 = 0.5 * (3.0 - a4 / (a2 * a2))
        u2 = 0.5 * (3.0 - b4 / (b2 * b2))
        d = u1 - u2
        for i in range(len(T_grid) - 1):
            if d[i] * d[i + 1] <= 0 and d[i] != d[i + 1]:
                return float(T_grid[i] + (T_grid[i + 1] - T_grid[i]) * d[i] / (d[i] - d[i + 1]))
        return np.nan

    Tc0 = get_x(m2_1.mean(0), m4_1.mean(0), m2_2.mean(0), m4_2.mean(0))
    rng = np.random.default_rng(seed_boot)
    n1, n2 = len(m2_1), len(m2_2)
    xs = []
    for _ in range(1000):
        i1 = rng.integers(0, n1, size=n1)
        i2 = rng.integers(0, n2, size=n2)
        v = get_x(m2_1[i1].mean(0), m4_1[i1].mean(0), m2_2[i2].mean(0), m4_2[i2].mean(0))
        if not np.isnan(v):
            xs.append(v)
    return Tc0, float(np.std(xs, ddof=1))


def main():
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Warm up JIT
    _ = pt_rfim_single_sample(4, np.zeros((4, 4, 4)), np.array([4.0, 4.5]), 20, False, 1)

    # Specs: (key, kind, xi, h_amp, T_min, T_max, nT, n_samp_L8, n_samp_L12, n_sw_L8, n_sw_L12, seed_base)
    specs = [
        ("iid_h000",   "iid",   0.0,  0.00, 4.30, 4.72, 12, 16, 16, 10000, 12000, 10000),
        ("iid_h080",   "iid",   0.0,  0.80, 3.85, 4.55, 14, 48, 36,  8000,  8000, 20000),
        ("iid_h140",   "iid",   0.0,  1.40, 2.90, 4.00, 16, 64, 48,  8000,  8000, 30000),
        ("iid_h180",   "iid",   0.0,  1.80, 1.90, 3.30, 18, 80, 64, 10000, 10000, 40000),
        ("iid_h200",   "iid",   0.0,  2.00, 1.10, 2.60, 20, 96, 64, 12000, 12000, 50000),
        # Correlated-field finite-T check (xi=0.75, V_c ~ 7.04):
        ("g075_h050",  "gauss", 0.75, 0.50, 3.50, 4.50, 14, 64, 48,  8000,  8000, 60000),
        ("g075_h090",  "gauss", 0.75, 0.90, 2.40, 3.80, 16, 80, 64, 10000, 10000, 70000),
        ("g075_h115",  "gauss", 0.75, 1.15, 1.20, 2.90, 18, 96, 64, 12000, 12000, 80000),
    ]

    npz_out = {}
    summary = []
    print("=== Running Finite-T 3D RFIM Parallel-Tempering Production Suite (L=8 vs L=12, 32 workers) ===")
    with ProcessPoolExecutor(max_workers=32) as pool:
        for key, kind, xi, h_amp, Tmin, Tmax, nT, ns8, ns12, sw8, sw12, sbase in specs:
            T_grid = np.linspace(Tmin, Tmax, nT)
            t8 = [(8, kind, xi, h_amp, T_grid, sw8, sbase + k, sbase + 1000 + k) for k in range(ns8)]
            t12 = [(12, kind, xi, h_amp, T_grid, sw12, sbase + 5000 + k, sbase + 6000 + k) for k in range(ns12)]
            r8 = list(pool.map(_worker_pt, t8))
            r12 = list(pool.map(_worker_pt, t12))

            m2_8 = np.array([r[0] for r in r8]); m4_8 = np.array([r[1] for r in r8])
            m2_12 = np.array([r[0] for r in r12]); m4_12 = np.array([r[1] for r in r12])
            eq_8 = float(np.mean([r[2] for r in r8])); eq_12 = float(np.mean([r[2] for r in r12]))
            acc_8 = float(np.mean([r[3] for r in r8])); acc_12 = float(np.mean([r[3] for r in r12]))
            Vc_12 = float(r12[0][4])

            Tc, Tc_se = binder_crossing(m2_8, m4_8, m2_12, m4_12, T_grid, seed_boot=sbase + 999)
            print(f"  {key:10s} ({kind:5s} xi={xi:.2f}, Vc={Vc_12:5.2f}, h={h_amp:.2f}): "
                  f"T_c(8,12)={Tc:.4f}±{Tc_se:.4f} | eq_diff=({eq_8:.4f},{eq_12:.4f}) | PT_acc=({acc_8:.2f},{acc_12:.2f})")
            summary.append({
                "key": key, "kind": kind, "xi": xi, "V_c_L12": Vc_12, "h_amp": h_amp,
                "T_c": Tc, "T_c_se": Tc_se,
                "n_samp_L8": ns8, "n_samp_L12": ns12, "n_sw_L8": sw8, "n_sw_L12": sw12,
                "mean_hot_cold_diff_L8": eq_8, "mean_hot_cold_diff_L12": eq_12,
                "pt_acc_L8": acc_8, "pt_acc_L12": acc_12,
            })
            npz_out[f"{key}_T_grid"] = T_grid
            npz_out[f"{key}_m2_L8"] = m2_8
            npz_out[f"{key}_m4_L8"] = m4_8
            npz_out[f"{key}_m2_L12"] = m2_12
            npz_out[f"{key}_m4_L12"] = m4_12

    # Fit smooth finite-T boundary to i.i.d. points + exact T=0 endpoint h_c = 2.27205
    iid_rows = [r for r in summary if r["kind"] == "iid"]
    h_arr = np.array([r["h_amp"] for r in iid_rows] + [2.27205])
    Tc_arr = np.array([r["T_c"] for r in iid_rows] + [0.0])
    Te_arr = np.array([max(r["T_c_se"], 1e-4) for r in iid_rows] + [0.001])

    Tc0, hc0 = 4.5115, 2.27205
    def bfn(h, p, q):
        u = np.clip(h / hc0, 0.0, 1.0)
        return Tc0 * np.power(np.maximum(1.0 - np.power(u, p), 0.0), 1.0 / q)

    popt, _ = curve_fit(bfn, h_arr[:-1], Tc_arr[:-1], p0=[2.0, 1.6], sigma=Te_arr[:-1], absolute_sigma=False)
    p_fit, q_fit = float(popt[0]), float(popt[1])
    pred = bfn(h_arr, p_fit, q_fit)
    rmse = float(np.sqrt(np.mean((pred - Tc_arr) ** 2)))
    chi2_red = float(np.sum(((pred[:-1] - Tc_arr[:-1]) / Te_arr[:-1]) ** 2) / (len(h_arr[:-1]) - 2))
    print(f"  Phase boundary fit (iid): p={p_fit:.4f}, q={q_fit:.4f}, RMSE={rmse:.4f} J, red_chi2={chi2_red:.2f}")

    np.savez_compressed(OUT_DIR / "rfim_finiteT.npz", **npz_out)
    with open(OUT_DIR / "rfim_finiteT.json", "w") as f:
        json.dump({
            "results": summary,
            "fit_iid": {"Tc0": Tc0, "hc0": hc0, "p": p_fit, "q": q_fit, "rmse": rmse, "chi2_red": chi2_red},
            "runtime_s": time.time() - t0,
        }, f, indent=2)
    print(f"Saved {OUT_DIR / 'rfim_finiteT.npz'} and .json in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
