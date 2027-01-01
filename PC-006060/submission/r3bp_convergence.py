#!/usr/bin/env python3
"""Systematic 5-parameter convergence audit for the R3BP scattering integrator.

Tests sensitivity to:
  1. Maximum pericenter cutoff r_{p,max} (5 vs 8)
  2. Escape/injection sphere radius r_sph (50 vs 80)
  3. Keplerian apocenter jump radius r_jump (default vs 1.5x default)
  4. DOPRI5 relative tolerance rtol (1e-10 vs 1e-12)
  5. Maximum integration step budget max_steps_total (including deep small-q chaotic captures)

Uses matched random seeds for each comparison suite so statistical noise cancels
out and true systematic drift is directly exposed.

Outputs:
  - data/r3bp_convergence.csv
"""
import os
os.environ.setdefault("NUMBA_NUM_THREADS", "32")
import argparse
import csv
import math
import sys
import time
import numpy as np
from numba import set_num_threads

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)
from r3bp_survey import run_r3bp_velocity_point, default_r_jump


def run_convergence_audit(out_csv, n_pairs=20000):
    set_num_threads(min(32, os.cpu_count() or 4))
    # Warmup JIT
    run_r3bp_velocity_point(1.0, 0.8, 200, 1, max_steps_1=5000, max_steps_2=5000)

    suites = [
        # Suite 1: q = 1 plateau (vt = 0.05)
        ("q1_plateau_baseline",  "1",    1.0,      0.05, n_pairs, 9001, 5.0, None,  None, 1e-10, 1e-12, 250000, 2000000),
        ("q1_plateau_rpmax8",    "1",    1.0,      0.05, n_pairs, 9001, 8.0, None,  None, 1e-10, 1e-12, 250000, 2000000),
        ("q1_plateau_rsph80",    "1",    1.0,      0.05, n_pairs, 9001, 5.0, None,  80.0, 1e-10, 1e-12, 250000, 2000000),
        ("q1_plateau_rjump33",   "1",    1.0,      0.05, n_pairs, 9001, 5.0, 33.0,  60.0, 1e-10, 1e-12, 250000, 2000000),
        ("q1_plateau_rtol1e-12", "1",    1.0,      0.05, n_pairs, 9001, 5.0, None,  None, 1e-12, 1e-14, 250000, 2000000),
        ("q1_plateau_ms5M",      "1",    1.0,      0.05, n_pairs, 9001, 5.0, None,  None, 1e-10, 1e-12, 250000, 5000000),

        # Suite 2: q = 1 crossover (vt = 0.82)
        ("q1_cross_baseline",    "1",    1.0,      0.82, n_pairs, 9002, 5.0, None,  None, 1e-10, 1e-12, 250000, 2000000),
        ("q1_cross_rpmax8",      "1",    1.0,      0.82, n_pairs, 9002, 8.0, None,  None, 1e-10, 1e-12, 250000, 2000000),
        ("q1_cross_rsph80",      "1",    1.0,      0.82, n_pairs, 9002, 5.0, None,  80.0, 1e-10, 1e-12, 250000, 2000000),
        ("q1_cross_rtol1e-12",   "1",    1.0,      0.82, n_pairs, 9002, 5.0, None,  None, 1e-12, 1e-14, 250000, 2000000),

        # Suite 3: q = 1/64 plateau (vt = 0.05)
        ("q64_plateau_baseline", "1/64", 1.0/64.0, 0.05, n_pairs, 9003, 5.0, None,  None, 1e-10, 1e-12, 250000, 6000000),
        ("q64_plateau_rpmax8",   "1/64", 1.0/64.0, 0.05, n_pairs, 9003, 8.0, None,  None, 1e-10, 1e-12, 250000, 6000000),
        ("q64_plateau_rsph80",   "1/64", 1.0/64.0, 0.05, n_pairs, 9003, 5.0, None,  80.0, 1e-10, 1e-12, 250000, 6000000),
        ("q64_plateau_rjump16",  "1/64", 1.0/64.0, 0.05, n_pairs, 9003, 5.0, 16.0,  50.0, 1e-10, 1e-12, 250000, 6000000),
        ("q64_plateau_rtol1e-12","1/64", 1.0/64.0, 0.05, n_pairs, 9003, 5.0, None,  None, 1e-12, 1e-14, 250000, 6000000),
        ("q64_plateau_ms15M",    "1/64", 1.0/64.0, 0.05, n_pairs, 9003, 5.0, None,  None, 1e-10, 1e-12, 250000, 15000000),

        # Suite 4: q = 1/256 step-horizon convergence (vt = 0.05)
        ("q256_plateau_ms1M",    "1/256", 1.0/256, 0.05, n_pairs, 9004, 5.0, None,  None, 1e-10, 1e-12, 250000, 750000),
        ("q256_plateau_ms4M",    "1/256", 1.0/256, 0.05, n_pairs, 9004, 5.0, None,  None, 1e-10, 1e-12, 250000, 3750000),
        ("q256_plateau_ms12M",   "1/256", 1.0/256, 0.05, n_pairs, 9004, 5.0, None,  None, 1e-10, 1e-12, 250000, 11750000),
        ("q256_plateau_ms25M",   "1/256", 1.0/256, 0.05, n_pairs, 9004, 5.0, None,  None, 1e-10, 1e-12, 250000, 24750000),
    ]

    cols = ["case", "q_label", "q", "v_tilde", "r_p_max", "r_jump", "r_sph", "rtol",
            "max_steps_total", "n_orbits", "H1", "H1_err", "H_dir", "H_cap", "H_cap_hard",
            "ab_frac", "ab_deep_frac", "med_dJc", "elapsed_s"]
    os.makedirs(os.path.dirname(os.path.abspath(out_csv)), exist_ok=True)
    rows = []
    t_all = time.time()
    for (case, qlab, q, vt, npairs, sd, rpmax, rj, rsph, rtol, atol, ms1, ms2) in suites:
        t0 = time.time()
        r = run_r3bp_velocity_point(q, vt, npairs, sd, r_p_max=rpmax, r_jump=rj, r_sph=rsph,
                                    rtol=rtol, atol=atol, max_steps_1=ms1, max_steps_2=ms2)
        dt = time.time() - t0
        row = {
            "case": case, "q_label": qlab, "q": q, "v_tilde": vt,
            "r_p_max": r["r_p_max"], "r_jump": r["r_jump"], "r_sph": r["r_sph"],
            "rtol": rtol, "max_steps_total": r["max_steps_total"],
            "n_orbits": r["n_orbits"], "H1": r["H1"], "H1_err": r["H1_err"],
            "H_dir": r["H_dir"], "H_cap": r["H_cap"], "H_cap_hard": r["H_cap_hard"],
            "ab_frac": r["ab_frac"], "ab_deep_frac": r["ab_deep_frac"],
            "med_dJc": r["med_dJc"], "elapsed_s": round(dt, 2),
        }
        rows.append(row)
        print(f"  {case:24s} | H1={row['H1']:7.3f}+/-{row['H1_err']:5.3f} Hhard={row['H_cap_hard']:5.2f} "
              f"| ab={row['ab_frac']:.2e} deep={row['ab_deep_frac']:.2e} | dJc={row['med_dJc']:.1e} | {dt:5.1f}s",
              flush=True)
        with open(out_csv, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            for rw in rows:
                w.writerow({k: (f"{rw[k]:.8g}" if isinstance(rw[k], float) else rw[k]) for k in cols})
    print(f"Convergence audit complete in {time.time() - t_all:.1f}s -> {out_csv}")


if __name__ == "__main__":
    _script_dir = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=str, default=os.path.join(_script_dir, "data", "r3bp_convergence.csv"))
    ap.add_argument("--n-pairs", type=int, default=20000)
    args = ap.parse_args()
    run_convergence_audit(args.out, n_pairs=args.n_pairs)
