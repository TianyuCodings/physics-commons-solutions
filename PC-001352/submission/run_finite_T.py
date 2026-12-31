#!/usr/bin/env python3
"""
Production script for Table 3: Complete Finite-Temperature (c, Gamma^{-1}) Phase Diagram
at N = 2500 (50x50, L_eff = 46.53 a_0, Deutschlaender FOV).

For each pinning fraction c in {0.000, 0.002, 0.004, 0.006, 0.008, 0.013, 0.018, 0.025, 0.034, 0.056}
and M = 6 independent disorder realizations (identical pin_seed & md_seed to fss_t0_N2500.npz):
  1. Prepare the energy-certified T -> 0 inherent structure via VGS annealing.
  2. Perform a heating sweep across 9 coupling values
       Gamma in [180, 95, 72, 65, 62, 59.5, 57.5, 55.5, 53.0]
     (following the Deutschlaender et al. PRL 2013 experimental melting protocol).
  3. At each Gamma, equilibrate (1500 steps for Gamma >= 72; 2500 steps for Gamma <= 65,
     dt = 0.04, gamma_damp = 0.5) and average G_T(r), g_6(r), f_def, n_iso_disl,
     n_free_discl, and |Psi_6|^2 over 5-6 production snapshots separated by 200 MD steps.

Saves complete per-realization, per-Gamma radial profiles and observables to
/workspace/submission/PC-001352/data/finite_T_N2500.npz.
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
    generate_horn_pins, embed_pins_in_crystal,
    langevin_baoab, vgs_anneal_and_relax, voronoi_analysis, compute_correlations,
)

OUT_DIR = pathlib.Path(__file__).resolve().parent / "data"
GAMMA_LIST = np.array([180.0, 95.0, 72.0, 65.0, 62.0, 59.5, 57.5, 55.5, 53.0], dtype=np.float64)
C_SPEC = [
    (0.000, 6), (0.002, 6), (0.004, 6), (0.006, 6), (0.008, 6),
    (0.013, 6), (0.018, 6), (0.025, 6), (0.034, 6), (0.056, 6),
]


def _worker_finite_T(task):
    c_val, rep = task
    nx, ny = 50, 50
    N = nx * ny
    Lx, Ly = float(nx), float(ny) * V0
    n_pin = int(round(c_val * N))
    pin_seed = 1000000 * (N // 100) + int(round(c_val * 100000)) * 100 + rep
    md_seed = pin_seed * 17 + 31

    pins = generate_horn_pins(Lx, Ly, n_pin, pin_seed, r_excl=R_EXCL_HORN) if n_pin > 0 else np.zeros((0, 2))
    pos_init, pinned, _, _ = embed_pins_in_crystal(nx, ny, pins)
    vgs = vgs_anneal_and_relax(pos_init, pinned, Lx, Ly, md_seed)
    pos_t0 = vgs["pos_best"]

    va0 = voronoi_analysis(pos_t0, Lx, Ly)
    rs, gt0, g60, _, _, _ = compute_correlations(pos_t0, va0["psi6"], Lx, Ly, fix_G_mag=True)
    n_shells = len(rs)
    nG = len(GAMMA_LIST) + 1

    gt_all = np.zeros((nG, n_shells), dtype=np.float64)
    g6_all = np.zeros((nG, n_shells), dtype=np.float64)
    f_def_all = np.zeros(nG, dtype=np.float64)
    disl_all = np.zeros(nG, dtype=np.float64)
    discl_all = np.zeros(nG, dtype=np.float64)
    p6_all = np.zeros(nG, dtype=np.float64)

    gt_all[0] = gt0
    g6_all[0] = g60
    f_def_all[0] = va0["f_def"]
    disl_all[0] = va0["n_iso_disl"]
    discl_all[0] = va0["n_free_discl"]
    p6_all[0] = float(abs(np.mean(va0["psi6"])) ** 2)

    pos = pos_t0.copy()
    for ig, G in enumerate(GAMMA_LIST, start=1):
        beta_eff = G * E_TO_GAMMA
        base_seed = md_seed + 10000 + ig * 100
        n_eq = 1500 if G >= 72.0 else 2500
        n_snaps = 5 if G >= 72.0 else 6
        n_sep = 200
        langevin_baoab(pos, pinned, Lx, Ly, RC_HORN, beta_eff, n_eq,
                       dt=DEFAULT_DT, gamma_damp=DEFAULT_GAMMA_DAMP, seed=base_seed)
        gt_acc = np.zeros(n_shells, dtype=np.float64)
        g6_acc = np.zeros(n_shells, dtype=np.float64)
        fd_acc = 0.0; dl_acc = 0.0; dc_acc = 0.0; p6_acc = 0.0
        for s in range(n_snaps):
            langevin_baoab(pos, pinned, Lx, Ly, RC_HORN, beta_eff, n_sep,
                           dt=DEFAULT_DT, gamma_damp=DEFAULT_GAMMA_DAMP, seed=base_seed + 1 + s)
            va = voronoi_analysis(pos, Lx, Ly)
            _, gt_s, g6_s, _, _, _ = compute_correlations(pos, va["psi6"], Lx, Ly, fix_G_mag=True)
            gt_acc += gt_s
            g6_acc += g6_s
            fd_acc += va["f_def"]
            dl_acc += va["n_iso_disl"]
            dc_acc += va["n_free_discl"]
            p6_acc += float(abs(np.mean(va["psi6"])) ** 2)
        gt_all[ig] = gt_acc / n_snaps
        g6_all[ig] = g6_acc / n_snaps
        f_def_all[ig] = fd_acc / n_snaps
        disl_all[ig] = dl_acc / n_snaps
        discl_all[ig] = dc_acc / n_snaps
        p6_all[ig] = p6_acc / n_snaps

    return {
        "c": c_val, "rep": rep, "pin_seed": pin_seed,
        "rs": rs, "gt": gt_all, "g6": g6_all,
        "f_def": f_def_all, "n_iso_disl": disl_all, "n_free_discl": discl_all, "psi6_sq": p6_all,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=5)
    args = parser.parse_args()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tasks = [(c_val, rep) for c_val, M in C_SPEC for rep in range(M)]
    t0 = time.time()
    print(f"Running finite-T N=2500 phase diagram: {len(tasks)} trajectories x {len(GAMMA_LIST)} Gammas on {args.workers} workers...", flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        res = list(ex.map(_worker_finite_T, tasks))
    print(f"Completed {len(res)} trajectories in {time.time() - t0:.1f}s", flush=True)

    gammas_ext = np.concatenate([[np.inf], GAMMA_LIST])
    inv_gammas_ext = np.concatenate([[0.0], 1.0 / GAMMA_LIST])
    out_path = OUT_DIR / "finite_T_N2500.npz"
    np.savez_compressed(
        out_path,
        N=np.int32(2500), nx=np.int32(50), ny=np.int32(50),
        Lx=np.float64(50.0), Ly=np.float64(50.0 * V0),
        gammas=gammas_ext, inv_gammas=inv_gammas_ext,
        c=np.array([r["c"] for r in res], dtype=np.float64),
        rep=np.array([r["rep"] for r in res], dtype=np.int32),
        pin_seed=np.array([r["pin_seed"] for r in res], dtype=np.int64),
        rs=res[0]["rs"],
        gt=np.array([r["gt"] for r in res], dtype=np.float64),
        g6=np.array([r["g6"] for r in res], dtype=np.float64),
        f_def=np.array([r["f_def"] for r in res], dtype=np.float64),
        n_iso_disl=np.array([r["n_iso_disl"] for r in res], dtype=np.float64),
        n_free_discl=np.array([r["n_free_discl"] for r in res], dtype=np.float64),
        psi6_sq=np.array([r["psi6_sq"] for r in res], dtype=np.float64),
    )
    print(f"Saved {out_path} ({out_path.stat().st_size / 1024:.1f} KB)", flush=True)


if __name__ == "__main__":
    main()
