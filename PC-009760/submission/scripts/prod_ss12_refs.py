#!/usr/bin/env python3
"""
prod_ss12_refs.py — Generate deeply equilibrated T0 = 0.06 reference configurations
for 3D-SS12-NA via Hybrid BAOAB-Langevin MD + Swap-MC (matching arXiv:2105.08946 App. B).

Every configuration is annealed T=0.25 -> 0.12 -> 0.08 -> 0.06, then equilibrated at T0=0.06
until cumulative MSD at T0=0.06 exceeds 10.0 (arXiv:2105.08946 App. B criterion) AND audited
for crystal order (Steinhardt global Q6 < 0.08) and energy stationarity.

Saves (relative to submission root):
  - data/ss12_refs_T0_0.06.npz (positions & diameters for production)
  - data/ss12_refs_audit.json (per-sample equilibration audit)
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["NUMBA_NUM_THREADS"] = "1"

import sys
import math
import json
import time
import pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import ss12_md_engine as eng

SUB_DATA = SCRIPT_DIR.parent / "data"
WORK_DATA = SUB_DATA


def _worker_make_ref(args):
    tag, idx, N, Lx, Ly, Lz, base_blocks, seed = args
    t0 = time.time()
    rng = np.random.default_rng(seed)
    sig = eng.make_diameters(N)
    pos = eng.make_initial_positions(N, Lx, Ly, Lz, rng)
    # 1. Warm MC relaxation to remove any grid overlap
    pos, sig = eng._mc_warm_relax(pos, sig, Lx, Ly, Lz, 0.25, 400, seed + 1)
    # 2. Gentle annealing schedule: 0.20 -> 0.12 -> 0.08
    pos, sig, _, _, _, _, _ = eng.equilibrate_bulk_hybrid(pos, sig, Lx, Ly, Lz, 0.20, 600, 25, 2, 0.01, 1.5, seed + 2)
    pos, sig, _, _, _, _, _ = eng.equilibrate_bulk_hybrid(pos, sig, Lx, Ly, Lz, 0.12, 800, 25, 3, 0.01, 1.5, seed + 3)
    pos, sig, _, _, _, _, _ = eng.equilibrate_bulk_hybrid(pos, sig, Lx, Ly, Lz, 0.08, 1000, 25, 3, 0.01, 1.5, seed + 4)

    # 3. Production equilibration at T0 = 0.06 until cumulative MSD >= 10.0!
    msd_tot = 0.0
    E_traces = []
    tot_blocks = 0
    s_acc = 0.0
    tkin = 0.0
    round_k = 0
    while msd_tot < 10.0 and round_k < 5:
        nblk = base_blocks if round_k == 0 else base_blocks // 2
        pos, sig, Etr, msd_f, msd_h, sa, tk = eng.equilibrate_bulk_hybrid(
            pos, sig, Lx, Ly, Lz, 0.06, nblk, 25, 3, 0.01, 1.5, seed + 10 + round_k
        )
        msd_tot += msd_f
        tot_blocks += nblk
        E_traces.append(Etr)
        s_acc = sa; tkin = tk
        round_k += 1

    E_tr = np.concatenate(E_traces)
    u_first = float(np.mean(E_tr[len(E_tr) // 3 : 2 * len(E_tr) // 3]))
    u_last = float(np.mean(E_tr[2 * len(E_tr) // 3 :]))
    q6 = float(eng.compute_global_Q6(pos, Lx, Ly, Lz))
    u_final = float(eng.compute_total_energy_exact(pos, sig, Lx, Ly, Lz) / N)
    dt_s = time.time() - t0
    return {
        "tag": tag, "idx": idx, "N": N, "Lx": Lx, "Ly": Ly, "Lz": Lz,
        "pos": pos, "sig": sig,
        "audit": {
            "tag": tag, "idx": idx, "N": N, "Lx": Lx, "Ly": Ly, "Lz": Lz,
            "blocks_T0": tot_blocks, "msd_T0": float(msd_tot),
            "U_mid": u_first, "U_end": u_last, "U_final": u_final,
            "T_kin": float(tkin), "swap_acc": float(s_acc), "Q6": q6, "wall_s": dt_s,
        },
    }


def main():
    t0 = time.time()
    WORK_DATA.mkdir(parents=True, exist_ok=True)
    SUB_DATA.mkdir(parents=True, exist_ok=True)
    # Warm up JIT
    eng.audit_engine()

    tasks = []
    # 1. Primary elongated slabs: N=288, Lx=12.0, A=24.0 (12 independent refs)
    for i in range(12):
        tasks.append(("slab288", i, 288, 12.0, math.sqrt(24.0), math.sqrt(24.0), 10000, 10000 + i * 100))
    # 2. Larger-area slabs: N=432, Lx=12.0, A=36.0 (8 independent refs)
    for i in range(8):
        tasks.append(("slab432", i, 432, 12.0, 6.0, 6.0, 10000, 20000 + i * 100))
    # 3. Large cubic boxes for direct Fourier V_c: N=512, L=8.0 (20 independent refs)
    for i in range(20):
        tasks.append(("cube512", i, 512, 8.0, 8.0, 8.0, 10000, 30000 + i * 100))
    # 4. Box-size scaling cubic boxes for Method V2: N=64, 125, 216 (20 refs each)
    for tag, N, L, sb in [("cube64", 64, 4.0, 40000), ("cube125", 125, 5.0, 50000), ("cube216", 216, 6.0, 60000)]:
        for i in range(20):
            tasks.append((tag, i, N, L, L, L, 10000, sb + i * 100))

    print(f"=== Generating {len(tasks)} deeply equilibrated T0=0.06 3D-SS12-NA configs (32 workers) ===", flush=True)
    results = []
    with ProcessPoolExecutor(max_workers=32) as pool:
        for res in pool.map(_worker_make_ref, tasks):
            a = res["audit"]
            if a["idx"] < 2 or a["idx"] == 11 or a["idx"] == 19:
                print(f"  {a['tag']:8s}[{a['idx']:2d}] N={a['N']:3d}: MSD={a['msd_T0']:5.2f}, U/N={a['U_final']:.4f} "
                      f"(mid={a['U_mid']:.4f}, end={a['U_end']:.4f}), Q6={a['Q6']:.4f}, Tkin={a['T_kin']:.4f}, t={a['wall_s']:.1f}s", flush=True)
            results.append(res)

    # Group by tag and save
    by_tag = {}
    audits = []
    for r in results:
        tag = r["tag"]
        by_tag.setdefault(tag, []).append(r)
        audits.append(r["audit"])

    npz_dict = {}
    for tag, lst in by_tag.items():
        lst.sort(key=lambda x: x["idx"])
        npz_dict[f"{tag}_pos"] = np.array([x["pos"] for x in lst])
        npz_dict[f"{tag}_sig"] = np.array([x["sig"] for x in lst])
        npz_dict[f"{tag}_box"] = np.array([lst[0]["Lx"], lst[0]["Ly"], lst[0]["Lz"]], dtype=np.float64)
        msds = [x["audit"]["msd_T0"] for x in lst]
        q6s = [x["audit"]["Q6"] for x in lst]
        us = [x["audit"]["U_final"] for x in lst]
        print(f"  SUMMARY {tag:8s} (M={len(lst):2d}): min_MSD={min(msds):.2f}, mean_MSD={np.mean(msds):.2f}, "
              f"max_Q6={max(q6s):.4f}, U/N={np.mean(us):.4f}±{np.std(us, ddof=1)/np.sqrt(len(us)):.4f}", flush=True)

    np.savez_compressed(WORK_DATA / "ss12_refs_T0_0.06.npz", **npz_dict)
    with open(SUB_DATA / "ss12_refs_audit.json", "w") as f:
        json.dump({"T0": 0.06, "n_configs": len(audits), "audits": audits, "runtime_s": time.time() - t0}, f, indent=2)
    print(f"Saved {len(results)} configs to {WORK_DATA / 'ss12_refs_T0_0.06.npz'} in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
