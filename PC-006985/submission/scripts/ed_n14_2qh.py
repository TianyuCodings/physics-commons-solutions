#!/usr/bin/env python3
"""
Compute N=14, 2Q=24 (even parity 2QH sector) on the Haldane sphere for
Qav and planar MLG n=3 pseudopotentials at (+0.05,-0.05) and (+0.08,-0.08).
Allowed 2QH angular momenta for N=14: l_QH = (14+2)/4 = 4, 2*l_QH = 8,
odd L_rel in {1, 3, 5, 7} => L in {7, 5, 3, 1}!
Note: dim(L_z = 1) ~ 200,000, so CSR H has ~100M nnz (~1.2 GB RAM) — very tractable!
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "16")
os.environ.setdefault("NUMBA_NUM_THREADS", "24")

import math
import time
import json
import numpy as np

from ed_2qh_deep import (
    pseudopotentials_sphere_mlg,
    build_two_body_packed,
    generate_basis_sorted,
    orbital_occupations,
)
from ed_2qh_fast import solve_sector_fast


def main():
    t0 = time.time()
    N, twoQ = 14, 24
    norb = twoQ + 1
    l = 0.5 * twoQ
    lp_arr = np.array([math.sqrt(l * (l + 1.0) - (m - l) * (m - l + 1.0)) for m in range(norb - 1)], dtype=np.float64)
    # 2QH L set: L = 7, 5, 3, 1 (twoL = 14, 10, 6, 2)
    # Let's also check non-2QH L = 8, 6, 4, 2, 0? Start with 2QH set {14, 10, 6, 2} first (fast & clean!),
    # plus L=6 (twoL=12) and L=4 (twoL=8) and L=2 (twoL=4) to see if any non-2QH state sits below L=1!
    twoL_list = [14, 10, 6, 2]  # L = 7, 5, 3, 1

    # Pre-generate bases for twoL and twoL+2 once!
    bases = {}
    for twoL in twoL_list:
        for tL in (twoL, twoL + 2):
            if tL not in bases:
                ts = (tL + N * twoQ) // 2
                bases[tL] = generate_basis_sorted(norb, N, ts)
                print(f"  Generated basis N={N}, 2Q={twoQ}, 2Lz={tL:2d}: dim={len(bases[tL])}")

    out = {}
    for mode in ["Qav", "planar"]:
        out[mode] = {}
        for (dV1, dV3) in [(0.05, -0.05), (0.08, -0.08)]:
            key = f"({dV1:+.2f},{dV3:+.2f})"
            t1 = time.time()
            V = pseudopotentials_sphere_mlg(3, twoQ, mode)
            V[1] += dV1; V[3] += dV3
            pair_to_id, offsets, out_j1, out_j2, out_v = build_two_body_packed(twoQ, V)
            res = {}
            for twoL in twoL_list:
                ts0 = time.time()
                matched = solve_sector_fast(
                    N, twoQ, twoL, bases[twoL], bases[twoL + 2],
                    pair_to_id, offsets, out_j1, out_j2, out_v, lp_arr, k_want=1
                )
                e0, lv, v0 = matched[0]
                n_occ = orbital_occupations(bases[twoL], norb, v0)
                res[str(twoL)] = {
                    "L": 0.5 * twoL,
                    "Lrel": 8 - twoL // 2,
                    "dim_Lz": int(len(bases[twoL])),
                    "E0": float(e0),
                    "n_occ0": n_occ.tolist(),
                }
                print(f"  [{mode} {key}] N=14 L={twoL//2} (Lrel={8-twoL//2}): E0={e0:.6f} ({time.time()-ts0:.1f}s)")

            e_ref = res["2"]["E0"]  # L=1, Lrel=7
            best_tL = min(twoL_list, key=lambda tL: res[str(tL)]["E0"])
            R = math.sqrt(0.5 * twoQ)
            corr = 1.0 / (32.0 * R)
            dE_raw = res[str(best_tL)]["E0"] - e_ref
            dE_corr = dE_raw + corr
            print(f"==> SUMMARY N=14 {mode} {key} ({time.time()-t1:.1f}s): "
                  f"best L={best_tL//2} (Lrel*={8-best_tL//2}) vs ref L=1 (Lrel=7): "
                  f"dE_raw={dE_raw:+.6f}, 1/(32R)={corr:.6f}, dE_corr={dE_corr:+.6f}")
            out[mode][key] = {
                "sectors": res,
                "best_L": best_tL // 2,
                "best_Lrel": 8 - best_tL // 2,
                "dE_raw": float(dE_raw),
                "corr_1_32R": float(corr),
                "dE_corr": float(dE_corr),
            }

    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "outputs", "ed_n14_2qh.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nALL N=14 DONE in {time.time()-t0:.1f}s!")


if __name__ == "__main__":
    main()
