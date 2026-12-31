#!/usr/bin/env python3
"""
Production script for Reviewer Point 3:
1. Exhaustive two-pin defect scan at N=480 (20x24) over d in [0.525, 3.0] a_0 and
   theta in [0, 7.5, 15, 22.5, 30] deg (110 configurations), comparing direct T=0
   relaxation (B1) and 6-seed thermal annealing (B2). Saves all energies, defect
   classifications, and exact coordinates of all defective ground states.
2. Pin-pair exclusion-radius control experiment at N=2500 (50x50) for
   c in {0.010, 0.015, 0.022} and r_excl in {a_WS=0.5250, 2.0, 3.0, 4.0} a_0
   (M=8 independent disorder realizations each, using the energy-certified VGS
   multi-branch annealing protocol), plus spatial pin-proximity statistics for
   every isolated 5-7 dislocation.

Outputs: /workspace/submission/PC-001352/data/pair_and_exclusion.npz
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


def _worker_two_pin(task):
    d, th_deg = task
    nx, ny = 20, 24
    lat, Lx, Ly = make_tri_lattice(nx, ny)
    _, E0, _ = relax_to_zero_T(lat, np.zeros(len(lat), dtype=np.bool_), Lx, Ly, RC_HORN, ftol=1e-8)
    p1 = lat[int(np.argmin(np.hypot(lat[:, 0] - Lx / 2, lat[:, 1] - Ly / 2)))].copy()
    th = math.radians(th_deg)
    p2 = (p1 + np.array([d * math.cos(th), d * math.sin(th)])) % np.array([Lx, Ly])
    pins = np.vstack([p1, p2])
    pos_init, pinned, _, _ = embed_pins_in_crystal(nx, ny, pins)

    pos_b1, E_b1, fm1 = relax_to_zero_T(pos_init, pinned, Lx, Ly, RC_HORN, ftol=1e-7)
    va1 = voronoi_analysis(pos_b1, Lx, Ly)

    best_E = E_b1
    best_va = va1
    best_pos = pos_b1
    best_iso_E = float("inf")

    for s in range(6):
        pt = pos_b1.copy()
        seed_base = int(round(d * 1000)) * 100 + int(round(th_deg * 10)) * 10 + s
        sched = [(60.0, 500), (68.0, 600), (85.0, 500), (140.0, 400), (260.0, 300)] if s < 3 else \
                [(52.0, 500), (62.0, 600), (72.0, 600), (100.0, 400), (240.0, 300)]
        for k, (G, nst) in enumerate(sched):
            langevin_baoab(pt, pinned, Lx, Ly, RC_HORN, G * E_TO_GAMMA, nst, dt=0.04, gamma_damp=1.0, seed=seed_base * 13 + k)
        pr, Er, _ = relax_to_zero_T(pt, pinned, Lx, Ly, RC_HORN, ftol=1e-7)
        var = voronoi_analysis(pr, Lx, Ly)
        if Er < best_E - 1e-6:
            best_E = Er
            best_va = var
            best_pos = pr
        if var["n_iso_disl"] > 0 and Er < best_iso_E:
            best_iso_E = Er

    return {
        "d": d, "th": th_deg, "Lx": Lx, "Ly": Ly,
        "dE_b1": E_b1 - E0, "dE_best": best_E - E0, "dE_gain": best_E - E_b1,
        "b1_ndef": int(np.sum(va1["z"] != 6)),
        "b1_quartet": va1["n_quartet"], "b1_iso": va1["n_iso_disl"], "b1_discl": va1["n_free_discl"],
        "best_ndef": int(np.sum(best_va["z"] != 6)),
        "best_quartet": best_va["n_quartet"], "best_iso": best_va["n_iso_disl"], "best_discl": best_va["n_free_discl"],
        "best_iso_excess_E": (best_iso_E - best_E) if math.isfinite(best_iso_E) else float("nan"),
        "pins": pins, "best_pos": best_pos if np.sum(best_va["z"] != 6) > 0 else None,
        "best_z": best_va["z"] if np.sum(best_va["z"] != 6) > 0 else None,
    }


def _worker_excl(task):
    c_val, r_excl, rep = task
    nx, ny = 50, 50
    N = nx * ny
    Lx, Ly = float(nx), float(ny) * V0
    n_pin = int(round(c_val * N))
    pin_seed = 750000 + int(round(c_val * 10000)) * 1000 + int(round(r_excl * 100)) * 10 + rep
    md_seed = pin_seed * 19 + 7
    pins = generate_horn_pins(Lx, Ly, n_pin, pin_seed, r_excl=r_excl)
    pos_init, pinned, _, _ = embed_pins_in_crystal(nx, ny, pins)
    vgs = vgs_anneal_and_relax(pos_init, pinned, Lx, Ly, md_seed)
    E_b1, pos_b2, E_b2, fm_b2 = vgs["E_b1"], vgs["pos_best"], vgs["E_best"], vgs["fm_best"]
    va = voronoi_analysis(pos_b2, Lx, Ly)
    rs, gt, g6, _, _, _ = compute_correlations(pos_b2, va["psi6"], Lx, Ly, fix_G_mag=True)

    # Pin pair counts
    dxp = pins[:, None, 0] - pins[None, :, 0]
    dyp = pins[:, None, 1] - pins[None, :, 1]
    dxp -= Lx * np.round(dxp / Lx)
    dyp -= Ly * np.round(dyp / Ly)
    dp = np.hypot(dxp, dyp)
    iu = np.triu_indices(n_pin, k=1)
    n_pairs_lt2 = int(np.sum(dp[iu] < 2.0))
    n_pairs_lt3 = int(np.sum(dp[iu] < 3.0))

    # Closest-pin distances for each isolated 5-7 dislocation
    r1_l, r2_l, d12_l = [], [], []
    disl_c = va["iso_disl_centers"]
    if len(disl_c) > 0 and n_pin >= 2:
        for dc in disl_c:
            dx = pins[:, 0] - dc[0]
            dy = pins[:, 1] - dc[1]
            dx -= Lx * np.round(dx / Lx)
            dy -= Ly * np.round(dy / Ly)
            ds = np.hypot(dx, dy)
            idx = np.argsort(ds)
            r1_l.append(float(ds[idx[0]]))
            r2_l.append(float(ds[idx[1]]))
            ddx = pins[idx[0], 0] - pins[idx[1], 0]
            ddy = pins[idx[0], 1] - pins[idx[1], 1]
            ddx -= Lx * round(ddx / Lx)
            ddy -= Ly * round(ddy / Ly)
            d12_l.append(float(math.hypot(ddx, ddy)))

    return {
        "c": c_val, "r_excl": r_excl, "rep": rep, "pin_seed": pin_seed,
        "u_b1": E_b1 / N, "u_b2": E_b2 / N, "fmax": fm_b2,
        "f_def": va["f_def"], "n_iso_disl": va["n_iso_disl"], "n_quartet": va["n_quartet"],
        "n_free_discl": va["n_free_discl"], "psi6_sq": float(abs(np.mean(va["psi6"])) ** 2),
        "n_pairs_lt2": n_pairs_lt2, "n_pairs_lt3": n_pairs_lt3,
        "rs": rs, "gt": gt, "g6": g6,
        "r1": np.array(r1_l, dtype=np.float64),
        "r2": np.array(r2_l, dtype=np.float64),
        "d12": np.array(d12_l, dtype=np.float64),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    out_dir = pathlib.Path(__file__).resolve().parent / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    # Part A: 110 two-pin configurations
    ds = [0.525, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95,
          1.00, 1.10, 1.20, 1.30, 1.40, 1.50, 1.60, 1.732, 1.85, 2.00, 2.50, 3.00]
    ths = [0.0, 7.5, 15.0, 22.5, 30.0]
    tasks_a = [(d, th) for th in ths for d in ds]
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        res_a = list(ex.map(_worker_two_pin, tasks_a))
    print(f"Part A (110 two-pin configs) finished in {time.time() - t0:.1f}s", flush=True)

    # Part B: Exclusion-radius control experiment at N=2500 (3 c x 4 r_excl x 8 reps = 96 runs)
    t1 = time.time()
    tasks_b = [(c, rx, rep) for c in [0.010, 0.015, 0.022]
               for rx in [R_EXCL_HORN, 2.0, 3.0, 4.0]
               for rep in range(8)]
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        res_b = list(ex.map(_worker_excl, tasks_b))
    print(f"Part B (96 N=2500 exclusion control runs) finished in {time.time() - t1:.1f}s", flush=True)

    # Collect defective two-pin ground-state snapshots
    def_snaps = [r for r in res_a if r["best_pos"] is not None]
    print(f"Two-pin defective ground states: {len(def_snaps)} / {len(res_a)} (isolated 5-7 count = {sum(r['best_iso'] for r in res_a)})")
    for r in def_snaps:
        print(f"  d={r['d']:.3f}, th={r['th']:.1f}: best_ndef={r['best_ndef']}, quartets={r['best_quartet']}, iso={r['best_iso']}, dE_gain={r['dE_gain']:+.4f}")

    # Save compact compressed npz
    save_dict = {
        "tp_d": np.array([r["d"] for r in res_a]),
        "tp_th": np.array([r["th"] for r in res_a]),
        "tp_dE_b1": np.array([r["dE_b1"] for r in res_a]),
        "tp_dE_best": np.array([r["dE_best"] for r in res_a]),
        "tp_dE_gain": np.array([r["dE_gain"] for r in res_a]),
        "tp_b1_ndef": np.array([r["b1_ndef"] for r in res_a], dtype=np.int32),
        "tp_b1_quartet": np.array([r["b1_quartet"] for r in res_a], dtype=np.int32),
        "tp_b1_iso": np.array([r["b1_iso"] for r in res_a], dtype=np.int32),
        "tp_best_ndef": np.array([r["best_ndef"] for r in res_a], dtype=np.int32),
        "tp_best_quartet": np.array([r["best_quartet"] for r in res_a], dtype=np.int32),
        "tp_best_iso": np.array([r["best_iso"] for r in res_a], dtype=np.int32),
        "tp_best_discl": np.array([r["best_discl"] for r in res_a], dtype=np.int32),
        "tp_iso_excess_E": np.array([r["best_iso_excess_E"] for r in res_a]),
        # Defective pair snapshots
        "def_d": np.array([r["d"] for r in def_snaps]),
        "def_th": np.array([r["th"] for r in def_snaps]),
        "def_pins": np.array([r["pins"] for r in def_snaps]),
        "def_pos": np.array([r["best_pos"] for r in def_snaps]),
        "def_z": np.array([r["best_z"] for r in def_snaps], dtype=np.int32),
        # Exclusion control runs (N=2500)
        "ex_c": np.array([r["c"] for r in res_b]),
        "ex_r_excl": np.array([r["r_excl"] for r in res_b]),
        "ex_rep": np.array([r["rep"] for r in res_b], dtype=np.int32),
        "ex_pin_seed": np.array([r["pin_seed"] for r in res_b], dtype=np.int64),
        "ex_u_b1": np.array([r["u_b1"] for r in res_b]),
        "ex_u_b2": np.array([r["u_b2"] for r in res_b]),
        "ex_fmax": np.array([r["fmax"] for r in res_b]),
        "ex_f_def": np.array([r["f_def"] for r in res_b]),
        "ex_n_iso_disl": np.array([r["n_iso_disl"] for r in res_b], dtype=np.int32),
        "ex_n_quartet": np.array([r["n_quartet"] for r in res_b], dtype=np.int32),
        "ex_n_free_discl": np.array([r["n_free_discl"] for r in res_b], dtype=np.int32),
        "ex_psi6_sq": np.array([r["psi6_sq"] for r in res_b]),
        "ex_n_pairs_lt2": np.array([r["n_pairs_lt2"] for r in res_b], dtype=np.int32),
        "ex_n_pairs_lt3": np.array([r["n_pairs_lt3"] for r in res_b], dtype=np.int32),
        "ex_rs": res_b[0]["rs"],
        "ex_gt": np.array([r["gt"] for r in res_b]),
        "ex_g6": np.array([r["g6"] for r in res_b]),
        # Concatenated pin-dislocation proximity arrays for Horn r_excl=0.525 runs
        "prox_c": np.concatenate([np.full(len(r["r1"]), r["c"]) for r in res_b if abs(r["r_excl"] - R_EXCL_HORN) < 1e-6 and len(r["r1"]) > 0]),
        "prox_r1": np.concatenate([r["r1"] for r in res_b if abs(r["r_excl"] - R_EXCL_HORN) < 1e-6 and len(r["r1"]) > 0]),
        "prox_r2": np.concatenate([r["r2"] for r in res_b if abs(r["r_excl"] - R_EXCL_HORN) < 1e-6 and len(r["r2"]) > 0]),
        "prox_d12": np.concatenate([r["d12"] for r in res_b if abs(r["r_excl"] - R_EXCL_HORN) < 1e-6 and len(r["d12"]) > 0]),
    }
    out_path = out_dir / "pair_and_exclusion.npz"
    np.savez_compressed(out_path, **save_dict)
    print(f"Saved {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")

    # Print summary table
    print("\nExclusion-radius control summary (N=2500, M=8 per row):")
    for c_val in [0.010, 0.015, 0.022]:
        for rx in [R_EXCL_HORN, 2.0, 3.0, 4.0]:
            sub = [r for r in res_b if abs(r["c"] - c_val) < 1e-9 and abs(r["r_excl"] - rx) < 1e-9]
            gt_mean = np.mean([r["gt"] for r in sub], axis=0)
            rs = sub[0]["rs"]
            m = (rs >= 3.0) & (gt_mean > 2e-3)
            etaT = -float(np.polyfit(np.log(rs[m]), np.log(gt_mean[m]), 1)[0])
            print(f"  c={c_val:.3f} r_excl={rx:.3f}: pairs<2={np.mean([r['n_pairs_lt2'] for r in sub]):4.1f} "
                  f"pairs<3={np.mean([r['n_pairs_lt3'] for r in sub]):4.1f} | "
                  f"du={(np.mean([r['u_b2']-r['u_b1'] for r in sub])*1e4):+6.2f}e-4 | "
                  f"iso_disl={np.mean([r['n_iso_disl'] for r in sub]):5.2f}+-{np.std([r['n_iso_disl'] for r in sub],ddof=1)/math.sqrt(len(sub)):4.2f} | "
                  f"f_def={np.mean([r['f_def'] for r in sub]):.5f} | eta_T(ens)={etaT:.3f}")


if __name__ == "__main__":
    main()
