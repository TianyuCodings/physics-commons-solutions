#!/usr/bin/env python3
"""Production Experiment Suite 1: Purely Amorphous Stage-1 (chi_1 = 0.37) Ensembles.

Runs with 3 single-threaded worker processes (total <= 3 CPU cores):
  1. 6-seed N = 800 ensemble (seeds 101..106) comparing:
     - Unreg[src]:     exact arXiv:2607.13199 Stage-2 objective Phi_2^src = sum_{0<|k|<=K_2} chi_V(k)^2 / |k|
                       (via exact monotone log-scaling to prevent L-BFGS-B underflow near 1e-30)
     - Unreg[src_raw]: un-transformed raw Phi_2^src = sum chi_V(k)^2 / |k| with constant scalar rescaling
     - Unreg[plain]:   previous-submission objective Phi_2^plain = sum_{0<|k|<=K_2} chi_V(k)
     - ALM-bal:        geometry-regularized ALM (w_cv=4.5, w_angle=2.0, ell_min=0.52, A_min=1.10)
     - ALM-ang:        angle-favored ALM (w_cv=2.5, w_angle=2.0)
     - ALM-len:        length-favored ALM (w_cv=8.0, w_angle=1.5)
     across chi_2 in {0.24, 0.28, pi^2/32, 0.335, 0.36, 0.40}.
  2. Full amorphous (a, b) Pareto curve at c = 0 on N = 800 (seed 101) at chi_2 = 0.24, pi^2/32, 0.335.
  3. 3-seed N = 2000 ensemble (seeds 201..203, matching arXiv:2607.13199 system size!) + N = 400, 1600 scaling.
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMBA_NUM_THREADS"] = "1"

import json
import math
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np

from engine import (
    CHI2_CELL, K_from_chi, get_kvecs_half, disk_form_factor, gl_wall_nodes,
    run_stage1, run_unreg_stage2, run_alm, extract_faces_and_geometry,
    check_non_overlap, compute_g6_cell_centers, _compute_I_numba
)


def full_eval(pos, edges, L, chi2, k_bragg=6.0):
    inf = extract_faces_and_geometry(pos, edges, L)
    ov = check_non_overlap(pos, edges, L)
    g6 = compute_g6_cell_centers(inf["face_centers"], inf["dual_edges"], L)
    K = K_from_chi(chi2)
    kv_all = get_kvecs_half(L, max(K, k_bragg), inclusive=True)
    dh_all, km_all = disk_form_factor(kv_all)
    m_st = km_all <= K + 1e-12
    y6, om6, h6 = gl_wall_nodes(6)
    y2, om2, h2 = gl_wall_nodes(2)
    cv_st, _, _ = _compute_I_numba(pos, edges, kv_all[m_st], dh_all[m_st], L, y6, om6, h6)
    cv_hi, _, _ = _compute_I_numba(pos, edges, kv_all[~m_st], dh_all[~m_st], L, y2, om2, h2)
    # Exact arXiv:2607.13199 Stage-2 loss value on full k-set: 2 * sum_{K+} chi_V^2 / k
    phi2_src = float(2.0 * np.sum((cv_st * cv_st) / km_all[m_st]))
    phi2_plain = float(2.0 * np.sum(cv_st))
    # Azimuthal 6-sector isotropy in first peak shell k in [4.2, 5.2]
    kv_hi = kv_all[~m_st]
    km_hi = km_all[~m_st]
    shell = (km_hi >= 4.2) & (km_hi <= 5.2)
    ang_hi = np.mod(np.arctan2(kv_hi[shell, 1], kv_hi[shell, 0]), math.pi)
    sectors = []
    for s in range(6):
        lo = s * (math.pi / 6.0)
        hi = (s + 1) * (math.pi / 6.0)
        ms = (ang_hi >= lo) & (ang_hi < hi)
        sectors.append(float(np.mean(cv_hi[shell][ms])) if np.any(ms) else 0.0)
    vals, cnts = np.unique(inf["face_sides"], return_counts=True)
    rings = {int(v): int(c) for v, c in zip(vals, cnts)}
    return {
        "N": int(pos.shape[0]),
        "chi2": float(chi2),
        "a": float(inf["a"]),
        "b": float(inf["b"]),
        "c": float(inf["c"]),
        "min_ell": float(inf["min_ell"]),
        "max_ell": float(inf["max_ell"]),
        "mean_ell": float(inf["mean_ell"]),
        "min_area": float(inf["min_area"]),
        "min_angle_deg": float(inf["min_angle_deg"]),
        "p_non6": float(inf["p_non6"]),
        "planar_ok": bool(inf["planar_ok"]),
        "ov_valid": bool(ov["valid"]),
        "min_vv": float(ov["min_vv"]),
        "min_ve": float(ov["min_ve"]),
        "min_ee": float(ov["min_ee"]),
        "max_chiV": float(np.max(cv_st)),
        "med_chiV": float(np.median(cv_st)),
        "phi2_src": phi2_src,
        "phi2_plain": phi2_plain,
        "bragg_max": float(np.max(cv_hi)),
        "bragg_over_N": float(np.max(cv_hi) / pos.shape[0]),
        "global_Psi6": float(g6["global_Psi6"]),
        "I6": float(g6["I6"]),
        "g6_tail": float(g6["g6_tail"]),
        "g6_r": g6["r_mid"].tolist(),
        "g6_val": g6["g6"].tolist(),
        "sectors_4p2_5p2": sectors,
        "rings": rings,
    }


def worker_n800_seed(seed):
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    os.environ["NUMBA_NUM_THREADS"] = "1"

    t0 = time.time()
    N = 800
    L = math.sqrt(float(N))
    pos1, edges, l1 = run_stage1(N, seed=seed, chi1=0.37, n_iters=300, lr0=0.04)
    st1 = full_eval(pos1, edges, L, CHI2_CELL)
    st1["stage1_loss"] = float(l1)

    runs = {}
    coords = {"edges": edges, "stage1": pos1}

    # 1. Exact source objective Unreg[src] across chi2
    for tag, c2 in [("024", 0.24), ("028", 0.28), ("cell", CHI2_CELL), ("0335", 0.335), ("036", 0.36)]:
        p, _ = run_unreg_stage2(pos1, edges, L, c2, objective="src", maxiter=400, target_maxX=1e-16)
        key = f"unreg_src_{tag}"
        runs[key] = full_eval(p, edges, L, c2)
        if seed == 101 or tag in ("024", "cell"):
            coords[key] = p

    # 2. Direct un-transformed raw source objective Unreg[src_raw] at 0.24 and cell
    for tag, c2 in [("024", 0.24), ("cell", CHI2_CELL)]:
        p, _ = run_unreg_stage2(pos1, edges, L, c2, objective="src_raw", maxiter=400, target_maxX=1e-16)
        key = f"unreg_srcraw_{tag}"
        runs[key] = full_eval(p, edges, L, c2)
        if seed == 101:
            coords[key] = p

    # 3. Plain-sum unregularized Unreg[plain] at 0.24 and cell
    for tag, c2 in [("024", 0.24), ("cell", CHI2_CELL)]:
        p, _ = run_unreg_stage2(pos1, edges, L, c2, objective="plain", maxiter=400, target_maxX=1e-16)
        key = f"unreg_plain_{tag}"
        runs[key] = full_eval(p, edges, L, c2)
        if seed == 101:
            coords[key] = p

    # 4. ALM-bal (w_cv=4.5, w_angle=2.0) across chi2
    for tag, c2 in [("024", 0.24), ("028", 0.28), ("cell", CHI2_CELL), ("0335", 0.335), ("036", 0.36), ("040", 0.40)]:
        p, _ = run_alm(pos1, edges, L, c2, w_cv=4.5, w_angle=2.0, n_outer=6, inner_iters=(55, 100))
        key = f"alm_bal_{tag}"
        runs[key] = full_eval(p, edges, L, c2)
        if seed == 101 or tag in ("024", "cell"):
            coords[key] = p

    # 5. ALM-ang (w_cv=2.5, w_angle=2.0) across chi2
    for tag, c2 in [("024", 0.24), ("cell", CHI2_CELL), ("0335", 0.335), ("036", 0.36), ("040", 0.40)]:
        p, _ = run_alm(pos1, edges, L, c2, w_cv=2.5, w_angle=2.0, n_outer=6, inner_iters=(55, 100))
        key = f"alm_ang_{tag}"
        runs[key] = full_eval(p, edges, L, c2)
        if seed == 101 or tag == "cell":
            coords[key] = p

    # 6. ALM-len (w_cv=8.0, w_angle=1.5) at cell
    p, _ = run_alm(pos1, edges, L, CHI2_CELL, w_cv=8.0, w_angle=1.5, n_outer=6, inner_iters=(55, 100))
    runs["alm_len_cell"] = full_eval(p, edges, L, CHI2_CELL)
    if seed == 101:
        coords["alm_len_cell"] = p

    # 7. On seed 101, trace full Pareto curves at chi2 = 0.24, pi^2/32, 0.335
    pareto = {}
    if seed == 101:
        pareto_weights_cell = [
            ("w0.5_4.0", 0.5, 4.0),
            ("w1.5_3.0", 1.5, 3.0),
            ("w2.5_2.0", 2.5, 2.0),
            ("w3.5_2.0", 3.5, 2.0),
            ("w4.5_2.0", 4.5, 2.0),
            ("w6.0_2.0", 6.0, 2.0),
            ("w10_1.5", 10.0, 1.5),
            ("w20_1.5", 20.0, 1.5),
            ("w40_0.5", 40.0, 0.5),
            ("w80_0.2", 80.0, 0.2),
        ]
        pareto["cell"] = {}
        for wtag, wc, wa in pareto_weights_cell:
            p, _ = run_alm(pos1, edges, L, CHI2_CELL, w_cv=wc, w_angle=wa, n_outer=6, inner_iters=(55, 100))
            pareto["cell"][wtag] = full_eval(p, edges, L, CHI2_CELL)
        for ctag, c2 in [("024", 0.24), ("0335", 0.335), ("036", 0.36)]:
            pareto[ctag] = {}
            for wtag, wc, wa in [("w1.0_4.0", 1.0, 4.0), ("w2.5_2.0", 2.5, 2.0), ("w4.5_2.0", 4.5, 2.0), ("w10_1.5", 10.0, 1.5), ("w30_0.5", 30.0, 0.5)]:
                p, _ = run_alm(pos1, edges, L, c2, w_cv=wc, w_angle=wa, n_outer=6, inner_iters=(55, 100))
                pareto[ctag][wtag] = full_eval(p, edges, L, c2)

    dt = time.time() - t0
    print(f"[N=800 seed={seed}] DONE in {dt:.1f}s | src024=({runs['unreg_src_024']['a']:.4f},{runs['unreg_src_024']['b']:.2f}d,ov={runs['unreg_src_024']['ov_valid']}) | srcCell=({runs['unreg_src_cell']['a']:.4f},{runs['unreg_src_cell']['b']:.2f}d,ov={runs['unreg_src_cell']['ov_valid']},minL={runs['unreg_src_cell']['min_ell']:.3f}) | almBalCell=({runs['alm_bal_cell']['a']:.4f},{runs['alm_bal_cell']['b']:.2f}d,ov={runs['alm_bal_cell']['ov_valid']})", flush=True)
    return seed, st1, runs, pareto, coords


def worker_scaling(args):
    N, seed = args
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    os.environ["NUMBA_NUM_THREADS"] = "1"

    t0 = time.time()
    L = math.sqrt(float(N))
    n_it = 300 if N <= 1600 else 260
    pos1, edges, l1 = run_stage1(N, seed=seed, chi1=0.37, n_iters=n_it, lr0=0.04)
    st1 = full_eval(pos1, edges, L, CHI2_CELL)
    st1["stage1_loss"] = float(l1)

    runs = {}
    coords = {"edges": edges, "stage1": pos1}

    for tag, c2 in [("024", 0.24), ("cell", CHI2_CELL)]:
        p, _ = run_unreg_stage2(pos1, edges, L, c2, objective="src", maxiter=400, target_maxX=1e-15)
        runs[f"unreg_src_{tag}"] = full_eval(p, edges, L, c2)
        coords[f"unreg_src_{tag}"] = p

        p, _ = run_unreg_stage2(pos1, edges, L, c2, objective="plain", maxiter=400, target_maxX=1e-15)
        runs[f"unreg_plain_{tag}"] = full_eval(p, edges, L, c2)
        if seed in (201, 401, 1601):
            coords[f"unreg_plain_{tag}"] = p

    if seed == 201:
        for tag, c2 in [("024", 0.24), ("cell", CHI2_CELL)]:
            p, _ = run_unreg_stage2(pos1, edges, L, c2, objective="src_raw", maxiter=400, target_maxX=1e-15)
            runs[f"unreg_srcraw_{tag}"] = full_eval(p, edges, L, c2)

    for tag, c2 in [("024", 0.24), ("cell", CHI2_CELL), ("0335", 0.335)]:
        if N < 2000 and tag != "cell":
            continue
        p, _ = run_alm(pos1, edges, L, c2, w_cv=4.5, w_angle=2.0, n_outer=6, inner_iters=(55, 100))
        runs[f"alm_bal_{tag}"] = full_eval(p, edges, L, c2)
        coords[f"alm_bal_{tag}"] = p

    p, _ = run_alm(pos1, edges, L, CHI2_CELL, w_cv=2.5, w_angle=2.0, n_outer=6, inner_iters=(55, 100))
    runs["alm_ang_cell"] = full_eval(p, edges, L, CHI2_CELL)
    coords["alm_ang_cell"] = p

    dt = time.time() - t0
    print(f"[N={N} seed={seed}] DONE in {dt:.1f}s | src024=({runs['unreg_src_024']['a']:.4f},{runs['unreg_src_024']['b']:.2f}d,ov={runs['unreg_src_024']['ov_valid']}) | srcCell=({runs['unreg_src_cell']['a']:.4f},{runs['unreg_src_cell']['b']:.2f}d,ov={runs['unreg_src_cell']['ov_valid']},minL={runs['unreg_src_cell']['min_ell']:.3f}) | almBalCell=({runs['alm_bal_cell']['a']:.4f},{runs['alm_bal_cell']['b']:.2f}d,ov={runs['alm_bal_cell']['ov_valid']}) | almAngCell=({runs['alm_ang_cell']['a']:.4f},{runs['alm_ang_cell']['b']:.2f}d)", flush=True)
    return N, seed, st1, runs, coords


def print_ensemble_summary(title, seed_runs_dict):
    print("\n" + "=" * 105)
    print(title)
    print("=" * 105)
    keys = [k for k in next(iter(seed_runs_dict.values())).keys() if all(k in sr for sr in seed_runs_dict.values())]
    for k in keys:
        vals = [sr[k] for sr in seed_runs_dict.values()]
        a_arr = [v["a"] for v in vals]
        b_arr = [v["b"] for v in vals]
        c_arr = [v["c"] for v in vals]
        ml_arr = [v["min_ell"] for v in vals]
        ov_pct = 100.0 * np.mean([v["ov_valid"] for v in vals])
        mx_med = float(np.median([v["max_chiV"] for v in vals]))
        p6_m = float(np.mean([v["global_Psi6"] for v in vals]))
        i6_m = float(np.mean([v["I6"] for v in vals]))
        br_m = float(np.mean([v["bragg_max"] for v in vals]))
        print(
            f"  {k:20s} | a={np.mean(a_arr):.4f}+/-{np.std(a_arr,ddof=1) if len(a_arr)>1 else 0:.4f} | "
            f"b={np.mean(b_arr):5.2f}+/-{np.std(b_arr,ddof=1) if len(b_arr)>1 else 0:4.2f}d | "
            f"c={np.mean(c_arr):.4f} | minL={np.min(ml_arr):.3f}(mean {np.mean(ml_arr):.3f}) | "
            f"ov={ov_pct:5.1f}% | medMaxX={mx_med:.2e} | Psi6={p6_m:.3f} I6={i6_m:.3f} bragg={br_m:.2f}"
        )


def main():
    t_all = time.time()
    out_summary = {"N800": {}, "N800_stage1": {}, "N800_pareto": {}, "scaling": {}}
    save_arrays = {}

    print("=== PHASE 1: 6-seed N=800 Purely Amorphous Ensemble (3 parallel workers) ===", flush=True)
    with ProcessPoolExecutor(max_workers=3) as ex:
        for seed, st1, runs, pareto, coords in ex.map(worker_n800_seed, [101, 102, 103, 104, 105, 106]):
            out_summary["N800"][str(seed)] = runs
            out_summary["N800_stage1"][str(seed)] = st1
            if pareto:
                out_summary["N800_pareto"] = pareto
            for ck, arr in coords.items():
                save_arrays[f"N800_s{seed}_{ck}"] = arr

    print_ensemble_summary("N=800 (6 seeds) SUMMARY", out_summary["N800"])

    out_dir = os.path.dirname(os.path.abspath(__file__))
    # Save checkpoint after Phase 1
    with open(os.path.join(out_dir, "amorphous_summary.json"), "w") as f:
        json.dump(out_summary, f, indent=2)
    np.savez_compressed(os.path.join(out_dir, "amorphous_coords.npz"), **save_arrays)
    print(f"\nPhase 1 saved at t={time.time()-t_all:.1f}s. Starting Phase 2 (N=400, 1600, 3x N=2000)...", flush=True)

    tasks_p2 = [(400, 401), (1600, 1601), (2000, 201), (2000, 202), (2000, 203)]
    n2000_runs = {}
    with ProcessPoolExecutor(max_workers=3) as ex:
        for N, seed, st1, runs, coords in ex.map(worker_scaling, tasks_p2):
            key = f"N{N}_s{seed}"
            out_summary["scaling"][key] = {"stage1": st1, "runs": runs}
            if N == 2000:
                n2000_runs[str(seed)] = runs
            for ck, arr in coords.items():
                save_arrays[f"{key}_{ck}"] = arr

    print_ensemble_summary("N=2000 (3 seeds) SUMMARY", n2000_runs)

    with open(os.path.join(out_dir, "amorphous_summary.json"), "w") as f:
        json.dump(out_summary, f, indent=2)
    np.savez_compressed(os.path.join(out_dir, "amorphous_coords.npz"), **save_arrays)
    print(f"\nALL AMORPHOUS SUITE DONE in {time.time()-t_all:.1f}s!", flush=True)


if __name__ == "__main__":
    main()
