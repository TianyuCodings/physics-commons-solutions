#!/usr/bin/env python3
"""High-statistics, deep-step-horizon small-q boost survey for q in {1/64, 1/256, 1/1024}.

Why a dedicated small-q boost is needed:
  In the small-q regime (q <= 1/64), two non-perturbative effects increase computational cost:
    1. Heavy-tail variance: rare gambler's-ruin deep captures (probability O(q)) eject with
       O(1) energy (dE/mu ~ O(1/q)), inflating single-orbit variance as Var[H_1] ~ O(1/q).
    2. Long chaotic-sea residence times: diffusive escape and hard Rutherford ejection off m_2
       share timescale N_esc ~ O(q^{-2}) binary orbits (Tomaselli & Spieksma 2026; Section 5).
       Premature step truncation artificially depresses H_0(q) at q <= 1/256.

This script uses the exact same unsoftened adaptive DOPRI5 + Keplerian-jump integrator from
`r3bp_survey.py`, with boosted orbit counts and deep two-stage continuation caps, and writes
its raw H_1(v) points and diagnostics to `data/r3bp_smallq_boost_raw.csv`.

Caps Numba threads to <= 32.
"""
import os
os.environ.setdefault("NUMBA_NUM_THREADS", "32")
import argparse
import csv
import math
import sys
import time
from numba import set_num_threads

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)
from r3bp_survey import run_r3bp_velocity_point, default_r_jump, CSV_COLUMNS


def run_smallq_boost(out_csv, q_filter=None, scale=1.0):
    set_num_threads(min(32, os.cpu_count() or 4))
    # Warmup JIT
    run_r3bp_velocity_point(1.0 / 64.0, 0.8, 200, 1, max_steps_1=5000, max_steps_2=5000)

    # Focused grids for q = 1/64 (extra boost on plateau + crossover), 1/256, and 1/1024
    configs = [
        # (label, q, vt_list, base_orbs, ms1, ms2_plat, ms2_cross)
        ("1/64", 1.0 / 64.0,
         [0.02, 0.05, 0.65, 0.72, 0.78, 0.82, 0.86, 0.90, 0.94, 0.98, 1.05],
         160000, 250000, 4500000, 3500000),
        ("1/256", 1.0 / 256.0,
         [0.02, 0.05, 0.10, 0.25, 0.50,
          0.65, 0.72, 0.78, 0.82, 0.86, 0.90, 0.94, 0.98, 1.05,
          1.50, 1.75, 2.50],
         140000, 250000, 8000000, 5000000),
        ("1/1024", 1.0 / 1024.0,
         [0.02, 0.05, 0.30,
          0.68, 0.76, 0.82, 0.86, 0.90, 0.94, 1.02,
          1.75],
         90000, 250000, 12000000, 8000000),
    ]

    os.makedirs(os.path.dirname(os.path.abspath(out_csv)), exist_ok=True)
    rows = []
    t_all = time.time()

    for q_idx, (qlab, q, vt_list, base_orbs, ms1, ms2_plat, ms2_cross) in enumerate(configs):
        if q_filter is not None and qlab not in q_filter:
            continue
        print(f"\n=== Small-q Boost: q = {qlab} (r_jump={default_r_jump(q):.2f}, ms2={ms2_plat}/{ms2_cross}) ===",
              flush=True)
        for v_idx, vt in enumerate(vt_list):
            v_inf = vt * math.sqrt(q / (1.0 + q))
            if vt <= 0.05:
                n_orbs = int(round(base_orbs * 1.3 * scale))
                ms2 = ms2_plat
            elif 0.65 <= vt <= 1.08:
                n_orbs = int(round(base_orbs * 1.15 * scale))
                ms2 = ms2_cross
            elif vt >= 1.50:
                n_orbs = int(round(base_orbs * 1.2 * scale))
                ms2 = min(ms2_cross, 4000000)
            else:
                n_orbs = int(round(base_orbs * 0.75 * scale))
                ms2 = ms2_cross
            n_pairs = max(1000, n_orbs // 2)
            # Distinct seed namespace (800000+) so q=1/64 boost is 100% statistically independent of r3bp_survey.py!
            seed = 800000 + 100000 * (q_idx + 1) + 1000 * (v_idx + 1) + 31
            t0 = time.time()
            r = run_r3bp_velocity_point(q, vt, n_pairs, seed, max_steps_1=ms1, max_steps_2=ms2)
            r["q_label"] = qlab
            rows.append(r)
            dt = time.time() - t0
            print(f"  vt={vt:6.4f} (v/Vb={v_inf:6.4f}) | N={r['n_orbits']:6d} | "
                  f"H1={r['H1']:7.3f}+/-{r['H1_err']:5.3f} | Hdir={r['H_dir']:6.2f} Hcap={r['H_cap']:6.2f} "
                  f"H1p={r['H_1pass']:+6.2f} Hhard={r['H_cap_hard']:5.2f} | "
                  f"ab={r['ab_frac']:.1e} (deep={r['ab_deep_frac']:.1e}) | dJc={r['med_dJc']:.1e} | {dt:5.1f}s",
                  flush=True)

            with open(out_csv, "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
                w.writeheader()
                for row in rows:
                    w.writerow({k: (f"{row[k]:.8g}" if isinstance(row[k], float) else row[k]) for k in CSV_COLUMNS})

    print(f"\nSmall-q boost complete: {len(rows)} points written to {out_csv} in {time.time() - t_all:.1f}s.")


if __name__ == "__main__":
    _script_dir = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=str, default=os.path.join(_script_dir, "data", "r3bp_smallq_boost_raw.csv"))
    ap.add_argument("--q", type=str, nargs="*", default=None)
    ap.add_argument("--scale", type=float, default=1.0)
    args = ap.parse_args()
    run_smallq_boost(args.out, q_filter=args.q, scale=args.scale)
