#!/usr/bin/env python3
"""
Production script for Five-Size T->0 Finite-Size Scaling (N = 400, 1024, 2500, 4900, 10000),
T=0 Static Mechanical Shear Modulus (N = 400), and Equilibrated Fluid-Pin Robustness Check (N = 1024).

Uses the energy-certified Variational Multi-Branch Ground-State (VGS) protocol:
for every disorder realization, relaxes (0) B1 direct crystal quench, (1) warm anneal W
(Gamma = 67 -> 280, 5500 BAOAB steps at dt=0.04, gamma=0.5), and (2) cool anneal C
(Gamma = 75 -> 190, 4000 BAOAB steps), followed by L-BFGS-B to max|F_i| < 1e-5, and selects
the strictly lowest-energy T=0 inherent structure (guaranteeing du = u_VGS - u_B1 <= 0 on
every realization and zero trapped defects in the clean crystal c=0).

Saves complete per-realization raw data (including full radial profiles G_T(r) and g_6(r))
into /workspace/submission/PC-001352/data/.
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import math
import time
import pathlib
import argparse
import numpy as np
from concurrent.futures import ProcessPoolExecutor

from sim_engine import (
    V0, E_TO_GAMMA, RC_HORN, R_EXCL_HORN, DEFAULT_DT, DEFAULT_GAMMA_DAMP,
    make_tri_lattice, generate_horn_pins, embed_pins_in_crystal,
    langevin_baoab, relax_to_zero_T, vgs_anneal_and_relax, voronoi_analysis, compute_correlations,
)

OUT_DIR = pathlib.Path(__file__).resolve().parent / "data"


# Five-size production specification: (nx, ny, [(c, M_realizations), ...])
FSS_SPECS = {
    400: (20, 20, [
        (0.000, 4), (0.005, 20), (0.010, 20), (0.015, 20), (0.020, 20), (0.025, 20),
        (0.032, 20), (0.042, 20), (0.055, 20), (0.070, 20), (0.085, 20), (0.105, 20), (0.130, 20),
    ]),
    1024: (32, 32, [
        (0.000, 4), (0.004, 16), (0.007, 16), (0.010, 16), (0.013, 16), (0.016, 16),
        (0.020, 16), (0.028, 16), (0.038, 16), (0.048, 16), (0.060, 16), (0.075, 16), (0.095, 16),
    ]),
    2500: (50, 50, [
        (0.000, 4), (0.002, 14), (0.004, 14), (0.006, 14), (0.008, 14), (0.010, 14),
        (0.013, 14), (0.018, 14), (0.025, 14), (0.034, 14), (0.044, 14), (0.056, 14), (0.072, 14),
    ]),
    4900: (70, 70, [
        (0.000, 4), (0.002, 10), (0.0035, 12), (0.005, 12), (0.007, 12), (0.009, 12),
        (0.012, 12), (0.016, 10), (0.024, 10), (0.034, 10), (0.044, 10), (0.056, 10), (0.072, 10),
    ]),
    10000: (100, 100, [
        (0.002, 8), (0.004, 8), (0.006, 10), (0.008, 10), (0.010, 10), (0.013, 10),
        (0.018, 8), (0.025, 8), (0.035, 8), (0.046, 8), (0.062, 8),
    ]),
}


def _worker_fss(task):
    nx, ny, c_val, rep = task
    N = nx * ny
    Lx, Ly = float(nx), float(ny) * V0
    n_pin = int(round(c_val * N))
    pin_seed = 1000000 * (N // 100) + int(round(c_val * 100000)) * 100 + rep
    md_seed = pin_seed * 17 + 31

    pins = generate_horn_pins(Lx, Ly, n_pin, pin_seed, r_excl=R_EXCL_HORN) if n_pin > 0 else np.zeros((0, 2))
    pos_init, pinned, _, _ = embed_pins_in_crystal(nx, ny, pins)
    vgs = vgs_anneal_and_relax(pos_init, pinned, Lx, Ly, md_seed)

    va = voronoi_analysis(vgs["pos_best"], Lx, Ly)
    rs, gt, g6, cnt, gm, ag = compute_correlations(vgs["pos_best"], va["psi6"], Lx, Ly, fix_G_mag=True)
    va_b1 = voronoi_analysis(vgs["pos_b1"], Lx, Ly)
    return {
        "c": c_val, "n_pin": n_pin, "rep": rep, "pin_seed": pin_seed, "md_seed": md_seed,
        "winner": vgs["winner"],
        "u_b1": vgs["E_b1"] / N, "u_w": vgs["E_w"] / N, "u_c": vgs["E_c"] / N, "u_best": vgs["E_best"] / N,
        "fmax": vgs["fm_best"],
        "f_def": va["f_def"], "n_iso_disl": va["n_iso_disl"], "n_quartet": va["n_quartet"],
        "n_other_neutral": va["n_other_neutral"], "n_free_discl": va["n_free_discl"],
        "psi6_sq": float(abs(np.mean(va["psi6"])) ** 2),
        "f_def_b1": va_b1["f_def"], "n_iso_disl_b1": va_b1["n_iso_disl"],
        "rs": rs, "gt": gt, "g6": g6,
    }


def _worker_shear(task):
    c_val, rep = task
    nx, ny = 20, 20
    N = nx * ny
    Lx, Ly = float(nx), float(ny) * V0
    n_pin = int(round(c_val * N))
    pin_seed = 4000000 + int(round(c_val * 100000)) * 100 + rep
    md_seed = pin_seed * 17 + 31

    pins = generate_horn_pins(Lx, Ly, n_pin, pin_seed, r_excl=R_EXCL_HORN) if n_pin > 0 else np.zeros((0, 2))
    pos_init, pinned, _, _ = embed_pins_in_crystal(nx, ny, pins)
    vgs = vgs_anneal_and_relax(pos_init, pinned, Lx, Ly, md_seed, ftol=1e-8)
    pos0, E0, fm0 = vgs["pos_best"], vgs["E_best"], vgs["fm_best"]

    lat, _, _ = make_tri_lattice(nx, ny)
    _, El0, _ = relax_to_zero_T(lat, np.zeros(N, dtype=np.bool_), Lx, Ly, RC_HORN, ftol=1e-9)
    eps = 2e-4
    lp = lat.copy(); lp[:, 0] *= (1.0 + eps); lp[:, 1] /= (1.0 + eps)
    _, Elp, _ = relax_to_zero_T(lp, np.zeros(N, dtype=np.bool_), Lx * (1.0 + eps), Ly / (1.0 + eps), RC_HORN, ftol=1e-9)
    mu_sf = (Elp - El0) / (2.0 * Lx * Ly * eps * eps)

    pp = pos0.copy(); pp[:, 0] *= (1.0 + eps); pp[:, 1] /= (1.0 + eps)
    _, Ep, fmp = relax_to_zero_T(pp, pinned, Lx * (1.0 + eps), Ly / (1.0 + eps), RC_HORN, ftol=1e-8, maxiter=800)
    pm = pos0.copy(); pm[:, 0] /= (1.0 + eps); pm[:, 1] *= (1.0 + eps)
    _, Em, fmm = relax_to_zero_T(pm, pinned, Lx / (1.0 + eps), Ly * (1.0 + eps), RC_HORN, ftol=1e-8, maxiter=800)
    mu_mech = (Ep + Em - 2.0 * E0) / (4.0 * Lx * Ly * eps * eps)

    va = voronoi_analysis(pos0, Lx, Ly)
    return {
        "c": c_val, "rep": rep, "pin_seed": pin_seed,
        "mu_ratio": mu_mech / mu_sf, "f_def": va["f_def"],
        "psi6_sq": float(abs(np.mean(va["psi6"])) ** 2), "fmax": max(fm0, fmp, fmm),
    }


def _worker_fluid_pins(task):
    c_val, rep = task
    nx, ny = 32, 32
    N = nx * ny
    Lx, Ly = float(nx), float(ny) * V0
    n_pin = int(round(c_val * N))
    fluid_seed = 5100000 + int(round(c_val * 100000)) * 100 + rep

    lat, _, _ = make_tri_lattice(nx, ny)
    pos_f = lat.copy()
    langevin_baoab(pos_f, np.zeros(N, dtype=np.bool_), Lx, Ly, RC_HORN, 40.0 * E_TO_GAMMA, 2500,
                   dt=DEFAULT_DT, gamma_damp=DEFAULT_GAMMA_DAMP, seed=fluid_seed)
    rng = np.random.default_rng(fluid_seed + 7)
    chosen = rng.choice(N, size=n_pin, replace=False)
    pins = pos_f[chosen].copy()

    pos_init, pinned, _, _ = embed_pins_in_crystal(nx, ny, pins)
    vgs = vgs_anneal_and_relax(pos_init, pinned, Lx, Ly, fluid_seed * 13 + 5)
    va = voronoi_analysis(vgs["pos_best"], Lx, Ly)
    rs, gt, g6, _, _, _ = compute_correlations(vgs["pos_best"], va["psi6"], Lx, Ly, fix_G_mag=True)
    return {
        "c": c_val, "rep": rep, "seed": fluid_seed, "winner": vgs["winner"],
        "u_b1": vgs["E_b1"] / N, "u_best": vgs["E_best"] / N, "fmax": vgs["fm_best"],
        "f_def": va["f_def"], "n_iso_disl": va["n_iso_disl"], "n_free_discl": va["n_free_discl"],
        "psi6_sq": float(abs(np.mean(va["psi6"])) ** 2),
        "rs": rs, "gt": gt, "g6": g6,
    }


def run_size(N_target, workers=6):
    nx, ny, c_spec = FSS_SPECS[N_target]
    N = nx * ny
    Lx, Ly = float(nx), float(ny) * V0
    tasks = [(nx, ny, c_val, rep) for c_val, M in c_spec for rep in range(M)]
    t0 = time.time()
    print(f"\n=== Running VGS FSS N={N} ({nx}x{ny}, L_eff={math.sqrt(Lx*Ly):.3f} a_0): {len(tasks)} runs on {workers} workers ===", flush=True)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        res = list(ex.map(_worker_fss, tasks))
    dt = time.time() - t0
    print(f"Completed N={N} ({len(res)} runs) in {dt:.1f}s (max fmax = {max(r['fmax'] for r in res):.2e})", flush=True)

    out_path = OUT_DIR / f"fss_t0_N{N}.npz"
    np.savez_compressed(
        out_path,
        N=np.int32(N), nx=np.int32(nx), ny=np.int32(ny), Lx=np.float64(Lx), Ly=np.float64(Ly),
        c=np.array([r["c"] for r in res], dtype=np.float64),
        n_pin=np.array([r["n_pin"] for r in res], dtype=np.int32),
        rep=np.array([r["rep"] for r in res], dtype=np.int32),
        pin_seed=np.array([r["pin_seed"] for r in res], dtype=np.int64),
        md_seed=np.array([r["md_seed"] for r in res], dtype=np.int64),
        winner=np.array([r["winner"] for r in res], dtype=np.int8),
        u_b1=np.array([r["u_b1"] for r in res], dtype=np.float64),
        u_w=np.array([r["u_w"] for r in res], dtype=np.float64),
        u_c=np.array([r["u_c"] for r in res], dtype=np.float64),
        u_best=np.array([r["u_best"] for r in res], dtype=np.float64),
        fmax=np.array([r["fmax"] for r in res], dtype=np.float64),
        f_def=np.array([r["f_def"] for r in res], dtype=np.float64),
        n_iso_disl=np.array([r["n_iso_disl"] for r in res], dtype=np.int32),
        n_quartet=np.array([r["n_quartet"] for r in res], dtype=np.int32),
        n_other_neutral=np.array([r["n_other_neutral"] for r in res], dtype=np.int32),
        n_free_discl=np.array([r["n_free_discl"] for r in res], dtype=np.int32),
        psi6_sq=np.array([r["psi6_sq"] for r in res], dtype=np.float64),
        f_def_b1=np.array([r["f_def_b1"] for r in res], dtype=np.float64),
        n_iso_disl_b1=np.array([r["n_iso_disl_b1"] for r in res], dtype=np.int32),
        rs=res[0]["rs"],
        gt=np.array([r["gt"] for r in res], dtype=np.float64),
        g6=np.array([r["g6"] for r in res], dtype=np.float64),
    )
    print(f"Saved {out_path} ({out_path.stat().st_size / 1024:.1f} KB)", flush=True)

    rs = res[0]["rs"]
    for c_val, M in c_spec:
        sub = [r for r in res if abs(r["c"] - c_val) < 1e-12]
        gt_m = np.mean([r["gt"] for r in sub], axis=0)
        g6_m = np.mean([r["g6"] for r in sub], axis=0)
        mt = (rs >= 3.0) & (gt_m > 2e-3)
        m6 = (rs >= 3.0) & (g6_m > 2e-3)
        et = -float(np.polyfit(np.log(rs[mt]), np.log(gt_m[mt]), 1)[0]) if np.sum(mt) >= 4 else float("nan")
        e6 = -float(np.polyfit(np.log(rs[m6]), np.log(g6_m[m6]), 1)[0]) if np.sum(m6) >= 4 else float("nan")
        du = np.mean([r["u_best"] - r["u_b1"] for r in sub]) * 1e4
        w_ann = sum(1 for r in sub if r["winner"] > 0)
        print(f"  c={c_val:6.4f} (M={M:2d}, ann={w_ann:2d}/{M:2d}): du={du:+6.2f}e-4 | disl={np.mean([r['n_iso_disl'] for r in sub]):6.2f} "
              f"discl={np.mean([r['n_free_discl'] for r in sub]):5.2f} fdef={np.mean([r['f_def'] for r in sub]):.4f} "
              f"| etaT={et:6.3f} eta6={e6:6.3f} |Psi6|^2={np.mean([r['psi6_sq'] for r in sub]):.4f}", flush=True)


def run_aux(workers=6):
    t0 = time.time()
    tasks_s = [(c, rep) for c in [0.005, 0.018, 0.030, 0.050, 0.080] for rep in range(12)]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        res_s = list(ex.map(_worker_shear, tasks_s))
    out_s = OUT_DIR / "shear_modulus_N400.npz"
    np.savez_compressed(
        out_s,
        c=np.array([r["c"] for r in res_s]),
        rep=np.array([r["rep"] for r in res_s], dtype=np.int32),
        pin_seed=np.array([r["pin_seed"] for r in res_s], dtype=np.int64),
        mu_ratio=np.array([r["mu_ratio"] for r in res_s]),
        f_def=np.array([r["f_def"] for r in res_s]),
        psi6_sq=np.array([r["psi6_sq"] for r in res_s]),
        fmax=np.array([r["fmax"] for r in res_s]),
    )
    print(f"\nShear modulus N=400 ({len(res_s)} runs) saved to {out_s} in {time.time()-t0:.1f}s", flush=True)
    for c in [0.005, 0.018, 0.030, 0.050, 0.080]:
        vals = [r["mu_ratio"] for r in res_s if abs(r["c"] - c) < 1e-9]
        print(f"  c={c:.3f} (M=12): mu_mech/mu_sf = {np.mean(vals):.4f} +- {np.std(vals, ddof=1)/math.sqrt(len(vals)):.4f}", flush=True)

    t1 = time.time()
    tasks_f = [(c, rep) for c in [0.013, 0.020, 0.038, 0.060] for rep in range(10)]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        res_f = list(ex.map(_worker_fluid_pins, tasks_f))
    out_f = OUT_DIR / "fluid_pins_N1024.npz"
    np.savez_compressed(
        out_f,
        c=np.array([r["c"] for r in res_f]),
        rep=np.array([r["rep"] for r in res_f], dtype=np.int32),
        seed=np.array([r["seed"] for r in res_f], dtype=np.int64),
        winner=np.array([r["winner"] for r in res_f], dtype=np.int8),
        u_b1=np.array([r["u_b1"] for r in res_f]),
        u_best=np.array([r["u_best"] for r in res_f]),
        f_def=np.array([r["f_def"] for r in res_f]),
        n_iso_disl=np.array([r["n_iso_disl"] for r in res_f], dtype=np.int32),
        n_free_discl=np.array([r["n_free_discl"] for r in res_f], dtype=np.int32),
        psi6_sq=np.array([r["psi6_sq"] for r in res_f]),
        rs=res_f[0]["rs"],
        gt=np.array([r["gt"] for r in res_f]),
        g6=np.array([r["g6"] for r in res_f]),
    )
    print(f"\nFluid-pin N=1024 ({len(res_f)} runs) saved to {out_f} in {time.time()-t1:.1f}s", flush=True)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    parser = argparse.ArgumentParser()
    parser.add_argument("--sizes", type=int, nargs="*", default=[400, 1024, 2500, 4900, 10000])
    parser.add_argument("--aux", action="store_true")
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()
    for N_t in args.sizes:
        run_size(N_t, workers=args.workers)
    if args.aux:
        run_aux(workers=args.workers)


if __name__ == "__main__":
    main()
