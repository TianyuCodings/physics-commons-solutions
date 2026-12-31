#!/usr/bin/env python3
"""Fast (~6-7 min on 3 cores) script to save exact float64 N=2000 (seed 201) and N=400 (seed 401)
witnesses + audit verified N=2400 multi-grain witnesses from previous/verify.py."""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMBA_NUM_THREADS"] = "3"

import base64
import io
import json
import math
import re
import time
import numpy as np

from engine import (
    CHI2_CELL, K_from_chi, get_kvecs_half, run_stage1, run_unreg_stage2, run_alm
)
from run_amorphous_suite import full_eval


def main():
    t0 = time.time()
    out = {"N2000_s201": {}, "N400_s401": {}, "N2400_mg": {}}
    arrays = {}

    # 1. N=2000 seed 201 (3 Numba threads -> ~6 min total!)
    print("=== 1. Generating N=2000 seed=201 exact Stage-1 + Stage-2 witnesses (3 Numba threads) ===", flush=True)
    N = 2000
    L = math.sqrt(float(N))
    pos1, edges, l1 = run_stage1(N, seed=201, chi1=0.37, n_iters=260, lr0=0.04)
    arrays["N2000_s201_edges"] = edges
    arrays["N2000_s201_stage1"] = pos1
    out["N2000_s201"]["stage1"] = full_eval(pos1, edges, L, CHI2_CELL)
    print(f"  N=2000 Stage-1 done in {time.time()-t0:.1f}s: a={out['N2000_s201']['stage1']['a']:.4f}, b={out['N2000_s201']['stage1']['b']:.2f}d", flush=True)

    for tag, c2 in [("024", 0.24), ("cell", CHI2_CELL)]:
        for obj in ("src", "src_raw", "plain"):
            ts = time.time()
            p, _ = run_unreg_stage2(pos1, edges, L, c2, objective=obj, maxiter=400, target_maxX=1e-15)
            k = f"unreg_{obj.replace('_','')}_{tag}"
            ev = full_eval(p, edges, L, c2)
            out["N2000_s201"][k] = ev
            arrays[f"N2000_s201_{k}"] = p
            print(f"  N2000 {k:18s} ({time.time()-ts:5.1f}s): a={ev['a']:.4f} b={ev['b']:5.2f}d c={ev['c']:.4f} minL={ev['min_ell']:.3f} ov={ev['ov_valid']} maxX={ev['max_chiV']:.2e}", flush=True)

    for tag, wc, wa in [("alm_bal_cell", 4.5, 2.0), ("alm_ang_cell", 2.5, 2.0)]:
        ts = time.time()
        p, _ = run_alm(pos1, edges, L, CHI2_CELL, w_cv=wc, w_angle=wa, n_outer=6, inner_iters=(55, 100))
        ev = full_eval(p, edges, L, CHI2_CELL)
        out["N2000_s201"][tag] = ev
        arrays[f"N2000_s201_{tag}"] = p
        print(f"  N2000 {tag:18s} ({time.time()-ts:5.1f}s): a={ev['a']:.4f} b={ev['b']:5.2f}d c={ev['c']:.4f} minL={ev['min_ell']:.3f} ov={ev['ov_valid']} maxX={ev['max_chiV']:.2e}", flush=True)

    # 2. N=400 seed 401 (Maxwell 0.04, lowA cell, highchi 0.4535) — ~60s on 3 threads
    print("\n=== 2. Generating N=400 seed=401 Maxwell & Beyond-Honeycomb witnesses ===", flush=True)
    N4 = 400
    L4 = math.sqrt(float(N4))
    p4_1, e4, _ = run_stage1(N4, seed=401, chi1=0.37, n_iters=280)
    arrays["N400_s401_edges"] = e4
    for tag, c2 in [("004", 0.04), ("cell", CHI2_CELL)]:
        p, _ = run_alm(p4_1, e4, L4, c2, w_cv=120.0, w_angle=0.0, w_area=0.0,
                       n_outer=7, rho_init=80.0, rho_mult=4.0, inner_iters=(70, 120),
                       ell_min_bar=0.50, area_min_bar=1.05, w_bar_ell=40.0, w_bar_area=10.0)
        ev = full_eval(p, e4, L4, c2)
        out["N400_s401"][f"maxwell_{tag}"] = ev
        arrays[f"N400_s401_maxwell_{tag}"] = p
        print(f"  N400 maxwell_{tag:5s}: a={ev['a']:.6f} b={ev['b']:5.2f}d ov={ev['ov_valid']} maxX={ev['max_chiV']:.2e}", flush=True)

    p_prev = p4_1.copy()
    for tag, c2 in [("040", 0.40), ("044", 0.44), ("04535", 0.4535)]:
        p, _ = run_alm(p_prev, e4, L4, c2, w_cv=2.0, w_angle=0.3, w_area=0.05,
                       n_outer=8, rho_init=200.0, rho_mult=4.0, inner_iters=(85, 160),
                       ell_min_bar=0.505, area_min_bar=1.05, w_bar_ell=80.0, w_bar_area=15.0)
        ev = full_eval(p, e4, L4, c2, k_bragg=7.0)
        out["N400_s401"][f"highchi_{tag}"] = ev
        if tag == "04535":
            arrays["N400_s401_highchi_04535"] = p
        p_prev = p
        print(f"  N400 highchi_{tag:5s}: a={ev['a']:.4f} b={ev['b']:5.2f}d ov={ev['ov_valid']} maxX={ev['max_chiV']:.2e} bragg={ev['bragg_max']:.2f}", flush=True)

    # 3. Audit & extract verified N=2400 G=9 multi-grain witnesses (from local witnesses.npz or previous/verify.py)
    print("\n=== 3. Auditing Verified N=2400 G=9 Multi-Grain Witnesses ===", flush=True)
    out_dir = os.path.dirname(os.path.abspath(__file__))
    local_witnesses = os.path.join(out_dir, "witnesses.npz")
    if os.path.exists(local_witnesses):
        prev_data = np.load(local_witnesses)
        e24 = prev_data["N2400_mg_edges"]
    else:
        src_prev = open("/workspace/files/PC-001335/previous/verify.py").read()
        m = re.search(r'WITNESSES_B64 = """(.*?)"""', src_prev, re.S)
        prev_data = np.load(io.BytesIO(base64.b64decode(m.group(1))))
        e24 = prev_data["N2400_edges"]
    arrays["N2400_mg_edges"] = e24
    for pname, c2 in [("N2400_mg_lowA_cell", CHI2_CELL), ("N2400_mg_lowB_cell", CHI2_CELL), ("N2400_mg_aboveMpt_036", 0.3600)]:
        p24 = prev_data[pname]
        arrays[pname] = p24
        ev = full_eval(p24, e24, math.sqrt(2400.0), c2)
        out["N2400_mg"][pname] = ev
        print(f"  {pname:22s}: a={ev['a']:.4f} b={ev['b']:5.2f}d c={ev['c']:.4f} ov={ev['ov_valid']} maxX={ev['max_chiV']:.2e} phi2_src={ev['phi2_src']:.2e} Psi6={ev['global_Psi6']:.3f} I6={ev['I6']:.3f} g6t={ev['g6_tail']:+.4f} bragg={ev['bragg_max']:.2f}(/N={ev['bragg_over_N']:.4f})", flush=True)

    with open(os.path.join(out_dir, "n2000_extra_summary.json"), "w") as f:
        json.dump(out, f, indent=2)
    np.savez_compressed(os.path.join(out_dir, "n2000_extra_coords.npz"), **arrays)
    print(f"\nALL EXTRA WITNESSES SAVED in {time.time()-t0:.1f}s!", flush=True)


if __name__ == "__main__":
    main()
