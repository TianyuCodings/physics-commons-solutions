#!/usr/bin/env python3
"""
Production simulation driver for PC-001344:
80-replica N=4,000 hard-sphere ECMC+Swap campaign across 10 packing fractions
phi in [0.495, 0.540] (4% deterministic Gaussian size polydispersity).

Protocol (uniform across all 10 packing fractions):
  - System        : N = 4,000 hard spheres, sigma_i = 1 + 0.04 * Phi^{-1}((i+0.5)/N)
  - Replicas      : 8 independent replicas per phi (80 replicas total)
  - Initialization: Uniform random gas in [0, L)^3 -> 5-stage Barker-Henderson
                    harmonic Langevin relaxation -> exact zero-overlap projection
  - Equilibration : 400 ECMC+Swap sweeps per replica (160 chains/axis x 3 axes,
                    chain_len = 0.5 * L, 4,000 diameter-swap proposals/sweep;
                    ~6,000-9,500 collisions/particle, 400 swap proposals/particle)
  - Production    : 250 snapshots/replica (2,000 snapshots/phi = 8.0e6 particle-samples/phi;
                    8.0e7 particle-samples total), spaced by 3 ECMC+Swap sweeps
                    (160 chains/axis x 3 axes, chain_len = 0.5 * L, 4,000 swaps/sweep)
  - Measurements  : Exact per-cluster records for SANN-raw (tr, with full morphology),
                    SANN-symmetric-union (tu), and experimental-error-matched (ob:
                    sigma_xyz = 0.05, 1.5% random particle deletion) saved to
                    campaign_N4000_data.npz.

Usage:
  python3 run_campaign.py                 # Full 80-replica N=4,000 campaign
  python3 run_campaign.py --smoke-test    # Fast 2-replica N=400 smoke test
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import argparse
import sys
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import ecmc_engine as eng

CAMPAIGN_PHIS = np.array(
    [0.495, 0.500, 0.505, 0.510, 0.515, 0.520, 0.525, 0.530, 0.535, 0.540],
    dtype=np.float64,
)

# Production protocol constants
PROD_CFG = {
    "N": 4000,
    "polydispersity": 0.04,
    "n_reps": 8,
    "eq_sweeps": 400,
    "n_snaps": 250,
    "samp_sweeps": 3,
    "chains_per_axis": 160,
    "chain_len_mult": 0.5,
    "swaps_per_sweep": 4000,
    "d6_cut": 0.7,
    "xi_min": 5,
    "obs_noise_sd": 0.05,
    "obs_delete_frac": 0.015,
    "seed_base": 100000,
    "obs_seed_base": 900000,
}


def run_single_replica(task):
    """Run one independent replica and return all per-cluster and per-snapshot arrays."""
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"

    phi_idx, phi, rep, cfg = task
    N = int(cfg["N"])
    seed = int(cfg["seed_base"]) + 1000 * int(phi_idx) + int(rep)
    obs_seed = int(cfg["obs_seed_base"]) + 1000 * int(phi_idx) + int(rep)
    t0 = time.time()

    sim = eng.ECMCSimulator(
        N=N,
        phi=float(phi),
        seed=seed,
        polydispersity=float(cfg["polydispersity"]),
        max_occ=16,
        use_numba=True,
    )
    chain_len = float(cfg["chain_len_mult"]) * sim.L
    chains_per_axis = int(cfg["chains_per_axis"])
    swaps_per_sweep = int(cfg["swaps_per_sweep"])

    # Equilibration
    z_eq, eq_coll, eq_sw_att, eq_sw_acc = sim.run_sweeps(
        int(cfg["eq_sweeps"]), chains_per_axis, chain_len, swaps_per_sweep=swaps_per_sweep
    )
    nov_eq = sim.count_overlaps()
    assert nov_eq == 0, f"Overlap {nov_eq} after equilibration at phi={phi}, rep={rep}"

    # Production sampling
    n_snaps = int(cfg["n_snaps"])
    samp_sweeps = int(cfg["samp_sweeps"])
    d6_cut = float(cfg["d6_cut"])
    xi_min = int(cfg["xi_min"])
    obs_noise_sd = float(cfg["obs_noise_sd"])
    n_obs_keep = int(round((1.0 - float(cfg["obs_delete_frac"])) * N))
    rng_obs = np.random.default_rng(obs_seed)

    tr_rows = []
    tu_rows = []
    ob_rows = []
    snap_meta = np.empty((n_snaps, 10), dtype=np.float64)

    prod_coll = 0
    prod_sw_att = 0
    prod_sw_acc = 0

    for s in range(n_snaps):
        z_s, c_s, sa_s, acc_s = sim.run_sweeps(
            samp_sweeps, chains_per_axis, chain_len, swaps_per_sweep=swaps_per_sweep
        )
        prod_coll += c_s
        prod_sw_att += sa_s
        prod_sw_acc += acc_s

        # True coordinates: SANN raw (with full morphology) + SANN symmetric union
        cl_tr, n1_tr, xfl, max_tr, cl_tu, n1_tu, max_tu = eng.sann_q6_clusters_numpy(
            sim.pos, sim.L, d6_cut=d6_cut, xi_min=xi_min, k_cand=24, full_morph=True, also_union=True
        )
        for row in cl_tr:
            # (phi_idx, rep, snap, n, Rg, z_int, r_nn, kap2, xi_xt, xi_fl)
            tr_rows.append((phi_idx, rep, s) + row)
        for n_u, rg_u in cl_tu:
            # (phi_idx, rep, snap, n, Rg)
            tu_rows.append((phi_idx, rep, s, n_u, rg_u))

        # Experimental-error-matched coordinates (5% Gaussian noise + 1.5% random deletion)
        keep = rng_obs.choice(N, size=n_obs_keep, replace=False)
        pos_ob = eng.safe_wrap(sim.pos[keep] + rng_obs.normal(0.0, obs_noise_sd, size=(n_obs_keep, 3)), sim.L)
        cl_ob, n1_ob, _, max_ob = eng.sann_q6_clusters_numpy(
            pos_ob, sim.L, d6_cut=d6_cut, xi_min=xi_min, k_cand=24, full_morph=False, also_union=False
        )
        for n_o, rg_o in cl_ob:
            ob_rows.append((phi_idx, rep, s, n_o, rg_o))

        snap_meta[s] = (
            z_s, xfl, n1_tr, n1_tu, n1_ob, max_tr, max_tu, max_ob, len(cl_tr), len(cl_ob)
        )

    nov_end = sim.count_overlaps()
    assert nov_end == 0, f"Overlap {nov_end} after production at phi={phi}, rep={rep}"

    half = n_snaps // 2
    z_h1 = float(np.mean(snap_meta[:half, 0]))
    z_h2 = float(np.mean(snap_meta[half:, 0]))
    n1_series = snap_meta[:, 2]
    if n_snaps >= 4 and np.std(n1_series[:-1]) > 0 and np.std(n1_series[1:]) > 0:
        ac1_n1 = float(np.corrcoef(n1_series[:-1], n1_series[1:])[0, 1])
    else:
        ac1_n1 = 0.0
    ncl_series = snap_meta[:, 8]
    if n_snaps >= 4 and np.std(ncl_series[:-1]) > 0 and np.std(ncl_series[1:]) > 0:
        ac1_ncl = float(np.corrcoef(ncl_series[:-1], ncl_series[1:])[0, 1])
    else:
        ac1_ncl = 0.0

    elapsed = time.time() - t0
    rep_meta = np.array([
        phi_idx, rep, seed, obs_seed,
        eq_coll / float(N), prod_coll / float(N),
        eq_sw_att / float(N), eq_sw_acc / float(max(eq_sw_att, 1)),
        prod_sw_att / float(N), prod_sw_acc / float(max(prod_sw_att, 1)),
        z_eq, z_h1, z_h2,
        sim.nov_init, nov_eq, nov_end,
        ac1_n1, ac1_ncl,
        float(np.max(snap_meta[:, 5])), float(np.max(snap_meta[:, 7])),
        elapsed,
    ], dtype=np.float64)

    return {
        "phi_idx": phi_idx,
        "rep": rep,
        "tr": np.array(tr_rows, dtype=np.float64) if tr_rows else np.empty((0, 10), dtype=np.float64),
        "tu": np.array(tu_rows, dtype=np.float64) if tu_rows else np.empty((0, 5), dtype=np.float64),
        "ob": np.array(ob_rows, dtype=np.float64) if ob_rows else np.empty((0, 5), dtype=np.float64),
        "snap_meta": snap_meta,
        "rep_meta": rep_meta,
    }


def main():
    parser = argparse.ArgumentParser(description="Run PC-001344 hard-sphere ECMC+Swap campaign.")
    parser.add_argument("--workers", type=int, default=40, help="Max parallel worker processes (default: 40, capped <=48)")
    parser.add_argument("--output", type=str, default=os.path.join(SCRIPT_DIR, "campaign_N4000_data.npz"), help="Output .npz path")
    parser.add_argument("--smoke-test", action="store_true", help="Run a tiny fast smoke test (N=400, 2 phis, 2 reps)")
    args = parser.parse_args()

    cfg = dict(PROD_CFG)
    phis = CAMPAIGN_PHIS.copy()
    out_path = args.output

    if args.smoke_test:
        phis = np.array([0.495, 0.540], dtype=np.float64)
        cfg.update({
            "N": 400,
            "n_reps": 2,
            "eq_sweeps": 40,
            "n_snaps": 20,
            "samp_sweeps": 2,
            "chains_per_axis": 10,
            "swaps_per_sweep": 400,
        })
        if out_path == os.path.join(SCRIPT_DIR, "campaign_N4000_data.npz"):
            out_path = os.path.join(SCRIPT_DIR, "smoke_test_data.npz")

    n_workers = max(1, min(int(args.workers), 48, os.cpu_count() or 1))
    tasks = [
        (pi, float(phi), rep, cfg)
        for pi, phi in enumerate(phis)
        for rep in range(int(cfg["n_reps"]))
    ]
    print(f"PC-001344 Production Campaign: {len(phis)} phis x {cfg['n_reps']} reps = {len(tasks)} replicas")
    print(f"  N={cfg['N']}, poly={cfg['polydispersity']}, eq_sweeps={cfg['eq_sweeps']}, n_snaps={cfg['n_snaps']}, samp_sweeps={cfg['samp_sweeps']}")
    print(f"  chains_per_axis={cfg['chains_per_axis']}, chain_len={cfg['chain_len_mult']}*L, swaps_per_sweep={cfg['swaps_per_sweep']}")
    print(f"  workers={n_workers}, numba={eng.HAS_NUMBA}, output={out_path}")

    # Warm up Numba JIT cache in parent before forking/spawning workers
    if eng.HAS_NUMBA:
        t_jit = time.time()
        _w = eng.ECMCSimulator(128, 0.50, seed=1, use_numba=True)
        _w.run_sweeps(1, 2, _w.L, swaps_per_sweep=10)
        print(f"  Numba JIT warmup complete in {time.time() - t_jit:.2f}s")

    t0 = time.time()
    results = []
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for res in ex.map(run_single_replica, tasks):
            results.append(res)
            rm = res["rep_meta"]
            pi, rep = int(res["phi_idx"]), int(res["rep"])
            if rep == int(cfg["n_reps"]) - 1 or len(tasks) <= 8:
                print(
                    f"  [t={time.time()-t0:6.1f}s] finished phi={phis[pi]:.3f} rep={rep}: "
                    f"eq_c/N={rm[4]:.0f}, prod_c/N={rm[5]:.0f}, Z_h1={rm[11]:.3f}, Z_h2={rm[12]:.3f}, "
                    f"max_n_tr={int(rm[18])}, Ncl_tr={len(res['tr'])}, Ncl_ob={len(res['ob'])}, dt={rm[20]:.1f}s",
                    flush=True,
                )

    # Sort deterministically by (phi_idx, rep)
    results.sort(key=lambda d: (d["phi_idx"], d["rep"]))
    tr_all = np.vstack([r["tr"] for r in results]) if any(len(r["tr"]) for r in results) else np.empty((0, 10))
    tu_all = np.vstack([r["tu"] for r in results]) if any(len(r["tu"]) for r in results) else np.empty((0, 5))
    ob_all = np.vstack([r["ob"] for r in results]) if any(len(r["ob"]) for r in results) else np.empty((0, 5))
    snap_meta_all = np.stack([r["snap_meta"] for r in results], axis=0).reshape(
        len(phis), int(cfg["n_reps"]), int(cfg["n_snaps"]), 10
    )
    rep_meta_all = np.stack([r["rep_meta"] for r in results], axis=0).reshape(
        len(phis), int(cfg["n_reps"]), 21
    )

    # Save compact compressed NPZ containing EVERY individual cluster and full metadata
    np.savez_compressed(
        out_path,
        phis=phis,
        N=np.int64(cfg["N"]),
        polydispersity=np.float64(cfg["polydispersity"]),
        n_reps=np.int64(cfg["n_reps"]),
        eq_sweeps=np.int64(cfg["eq_sweeps"]),
        n_snaps=np.int64(cfg["n_snaps"]),
        samp_sweeps=np.int64(cfg["samp_sweeps"]),
        chains_per_axis=np.int64(cfg["chains_per_axis"]),
        chain_len_mult=np.float64(cfg["chain_len_mult"]),
        swaps_per_sweep=np.int64(cfg["swaps_per_sweep"]),
        d6_cut=np.float64(cfg["d6_cut"]),
        xi_min=np.int64(cfg["xi_min"]),
        obs_noise_sd=np.float64(cfg["obs_noise_sd"]),
        obs_delete_frac=np.float64(cfg["obs_delete_frac"]),
        seed_base=np.int64(cfg["seed_base"]),
        obs_seed_base=np.int64(cfg["obs_seed_base"]),
        tr_clusters=tr_all,
        tu_clusters=tu_all,
        ob_clusters=ob_all,
        snap_meta=snap_meta_all,
        rep_meta=rep_meta_all,
    )

    tot_time = time.time() - t0
    sz_mb = os.path.getsize(out_path) / (1024.0 * 1024.0)
    print(f"\nCampaign COMPLETE in {tot_time:.1f}s -> {out_path} ({sz_mb:.2f} MB)")
    print(f"  Total particle-samples: {len(phis)*cfg['n_reps']*cfg['n_snaps']*cfg['N']:.2e}")
    print(f"  Total clusters saved  : tr={len(tr_all)}, tu={len(tu_all)}, ob={len(ob_all)}")


if __name__ == "__main__":
    main()
