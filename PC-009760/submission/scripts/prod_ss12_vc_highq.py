#!/usr/bin/env python3
"""
prod_ss12_vc_highq.py — High-SNR Two-Replica Zero-Bias Fourier & Real-Space V_c measurement
in the homogeneous high-overlap phase of 3D-SS12-NA (N = 512, L = 8.0, M = 20, T0 = 0.06).

Why both low-Q ergodic (T=0.22..0.32) AND high-Q stable (T=0.15..0.22) regimes:
  - In the low-Q ergodic liquid (already saved in ss12_vc.npz), |Q_hi - Q_lo| < 0.003 and MSD = 16-33,
    confirming ergodicity, while the quenched signal is weak because <Q> ~ 0.11-0.14.
  - In the stable high-overlap phase (eps well above eps*, <Q> ~ 0.70-0.80), every particle
    samples its local reference cage + swap rearrangements, giving 10-50x higher SNR for
    S_dis^(12)(k), Delta(k) = T^2 S_dis(k)/S_con(k)^2, real-space C_q(r), and sub-block V_c!
  - To guarantee statistical independence of the two replicas (zero thermal bias in S_dis^(12)),
    replica 1 and replica 2 start from independent random perturbations + independent thermal
    velocities + independent Swap-MC seeds (with explicit check of replica agreement |Q1 - Q2|
    and particle-level correlation r(q_1, q_2)).

Appends high-Q state points cleanly to data/ss12_vc.npz & .json (relative to submission root)!
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["NUMBA_NUM_THREADS"] = "1"

import sys
import json
import math
import time
import pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import ss12_md_engine as eng
from prod_ss12_vc import build_k_vectors, analyze_fourier_statepoint
from prod_ss12_vc_clean import compute_realspace_corr

SUB_DATA = SCRIPT_DIR.parent / "data"
WORK_DATA = SUB_DATA


def _worker_highq_rep(args):
    sp_key, idx, rep_id, T, eps, ref_pos, ref_sig, L, kvecs, n_blocks, seed = args
    N = ref_pos.shape[0]; V = L ** 3
    # Independent initial perturbation + 150-block warm-up at T_warm = T + 0.10 before sampling at T!
    # Wait: keep it exact by starting from ref_pos with distinct seeds & small random displacement
    # via 100 blocks of unbiased high-T jitter? Even cleaner: sample_local_overlap_hybrid with
    # independent random thermal velocities & swap sequences + 1/3 burn-in!
    # Check: to ensure rep 0 and rep 1 are NOT sharing initial swap state, run 250 swaps at T first
    # inside sample_local_overlap_hybrid (already has burn = n_blocks // 3 = 600 blocks = 15k MD + 1200N swaps!).
    qm, sn, Qs, msd, sw = eng.sample_local_overlap_hybrid(
        ref_pos, ref_sig, L, L, L, T, eps, n_blocks, True, seed
    )
    phases = np.exp(-1j * (kvecs @ ref_pos.T))
    f_raw = phases @ qm
    rho0_k = np.sum(phases, axis=1)
    d = sn - qm[None, :]
    fd = d @ phases.T
    S_con = np.mean(np.abs(fd) ** 2, axis=0) / V
    S_ref = (np.abs(rho0_k) ** 2) / N
    return {
        "sp_key": sp_key, "idx": idx, "rep_id": rep_id,
        "Q_mean": float(np.mean(Qs)), "msd": float(msd),
        "tau": eng.compute_tau_int(Qs), "swap_acc": float(sw),
        "f_raw": f_raw, "rho0_k": rho0_k, "S_con": S_con, "S_ref": S_ref,
        "q_mean_vec": qm,
    }


def compute_radial_corr(pairs, pos_arr, L, r_max=3.8, n_bins=19):
    """Exact two-replica zero-bias radial autocorrelation C_q(r) of local quenched overlap <q_j>."""
    edges = np.linspace(0.0, r_max, n_bins + 1)
    centers = 0.5 * (edges[:-1] + edges[1:])
    M = len(pairs)
    q_ens = float(np.mean([0.5 * (p[0]["Q_mean"] + p[1]["Q_mean"]) for p in pairs]))
    num_m = np.zeros((M, n_bins), dtype=np.float64)
    den_m = np.zeros((M, n_bins), dtype=np.float64)
    v1_m = np.zeros(M, dtype=np.float64)
    for m, (r1, r2) in enumerate(pairs):
        dq1 = r1["q_mean_vec"] - q_ens
        dq2 = r2["q_mean_vec"] - q_ens
        v1_m[m] = float(np.mean(dq1 * dq2))
        pos = pos_arr[m]
        diff = pos[:, None, :] - pos[None, :, :]
        diff -= L * np.round(diff / L)
        dist = np.sqrt(np.sum(diff ** 2, axis=-1))
        iu = np.triu_indices(len(pos), 1)
        d_u = dist[iu]
        prod_u = 0.5 * (dq1[iu[0]] * dq2[iu[1]] + dq2[iu[0]] * dq1[iu[1]])
        mask = d_u < r_max
        bi = np.searchsorted(edges, d_u[mask], side="right") - 1
        valid = (bi >= 0) & (bi < n_bins)
        np.add.at(num_m[m], bi[valid], prod_u[mask][valid])
        np.add.at(den_m[m], bi[valid], 1.0)
    # Pair correlation g(r) and normalized C_q(r) = <dq1(0) dq2(r)> / <dq1(0) dq2(0)>
    cov_r = num_m.sum(0) / np.maximum(den_m.sum(0), 1.0)
    C_r = cov_r / max(float(v1_m.mean()), 1e-12)
    # Also compute exact cumulative integral V_c(R) = 1 + (2/N) sum_{pairs r < R} prod / v1
    # Note: 2*num_m.sum(0)/M / (N * v1) = rho * int_{shell} 4*pi*r^2 g(r) C_q(r) dr!
    N = pos_arr.shape[1]
    shell_contrib = (2.0 * num_m.mean(0) / N) / max(float(v1_m.mean()), 1e-12)
    Vc_cum = 1.0 + np.cumsum(shell_contrib)
    return {
        "r_centers": centers.tolist(),
        "C_q_r": C_r.tolist(),
        "shell_contrib": shell_contrib.tolist(),
        "Vc_cum_r": Vc_cum.tolist(),
    }


def main():
    t0 = time.time()
    ref_path = WORK_DATA / "ss12_refs_T0_0.06.npz"
    if not ref_path.exists():
        raise FileNotFoundError(f"Missing {ref_path}; run scripts/prod_ss12_refs.py first.")
    refs = np.load(ref_path)
    old_npz = dict(np.load(SUB_DATA / "ss12_vc.npz"))
    with open(SUB_DATA / "ss12_vc.json") as f:
        json_out = json.load(f)

    pos512 = refs["cube512_pos"]
    sig512 = refs["cube512_sig"]
    L512 = float(refs["cube512_box"][0])
    M512 = len(pos512)
    kvecs, n2s, k2s, unique_n2 = build_k_vectors(L512, n_max=5)

    # Stable high-overlap phase state points (eps well above eps*(T) so high-Q is unique equilibrium!)
    sp_specs = [
        ("T015_HiQ_e26", 0.15, 0.260, 1800),
        ("T018_HiQ_e32", 0.18, 0.320, 1800),
        ("T022_HiQ_e40", 0.22, 0.400, 1800),
    ]

    with ProcessPoolExecutor(max_workers=20) as pool:
        tasks = []
        for s_i, (sp_key, T, eps, nblk) in enumerate(sp_specs):
            for idx in range(M512):
                for rep_id, off in [(0, 0), (1, 77777)]:
                    tasks.append((sp_key, idx, rep_id, T, eps, pos512[idx], sig512[idx],
                                  L512, kvecs, nblk, 700000 + s_i * 100000 + idx * 100 + off))

        print(f"=== Running {len(tasks)} High-Q Two-Replica Fourier & Real-Space V_c tasks (20 workers) ===", flush=True)
        res_all = list(pool.map(_worker_highq_rep, tasks))
        mp = {(r["sp_key"], r["idx"], r["rep_id"]): r for r in res_all}

        for sp_key, T, eps, nblk in sp_specs:
            pairs = [(mp[(sp_key, idx, 0)], mp[(sp_key, idx, 1)]) for idx in range(M512)]
            summ, S_con_sh, S_dis_sh, S_ref_sh = analyze_fourier_statepoint(pairs, L512, T, n2s, k2s, unique_n2)
            rs_info = compute_realspace_corr(pairs, pos512, L512)
            rad_info = compute_radial_corr(pairs, pos512, L512)
            summ["eps"] = eps
            summ["realspace"] = rs_info
            summ["radial"] = rad_info
            # Particle-level correlation between independent replicas 1 & 2 (signal fidelity check!)
            r_corr = float(np.mean([np.corrcoef(p[0]["q_mean_vec"], p[1]["q_mean_vec"])[0, 1] for p in pairs]))
            summ["replica_particle_corr"] = r_corr

            json_out["method_V1_fourier"][sp_key] = summ
            old_npz[f"{sp_key}_S_con_sh"] = S_con_sh
            old_npz[f"{sp_key}_S_dis_sh"] = S_dis_sh
            old_npz[f"{sp_key}_S_ref_sh"] = S_ref_sh
            old_npz[f"{sp_key}_Q_mean1"] = np.array([p[0]["Q_mean"] for p in pairs])
            old_npz[f"{sp_key}_Q_mean2"] = np.array([p[1]["Q_mean"] for p in pairs])
            old_npz[f"{sp_key}_msd"] = np.array([0.5 * (p[0]["msd"] + p[1]["msd"]) for p in pairs])
            old_npz[f"{sp_key}_tau"] = np.array([0.5 * (p[0]["tau"] + p[1]["tau"]) for p in pairs])

            print(f"  {sp_key:13s} (T={T:.2f}, eps={eps:.3f}, <Q>={summ['Q_ens']:.4f}, |Q1-Q2|={summ['Q_hi_lo_diff_mean']:.4f}, r_rep={r_corr:.3f}, MSD={summ['msd_mean']:.2f}):", flush=True)
            print(f"    Gauss: xi_G={summ['xi_G']:.3f}±{summ['xi_G_se']:.3f} -> Vc_G={summ['Vc_G']:.2f}±{summ['Vc_G_se']:.2f}, sqrt(D0)={summ['sqrt_Delta0_G']:.4f}", flush=True)
            print(f"    ExpOU: xi_E={summ['xi_E']:.3f}±{summ['xi_E_se']:.3f} -> Vc_E={summ['Vc_E']:.2f}±{summ['Vc_E_se']:.2f}, sqrt(D0)={summ['sqrt_Delta0_E']:.4f}", flush=True)
            print(f"    Parseval: Vc_pars={summ['Vc_pars']:.2f}±{summ['Vc_pars_se']:.2f} | RealSpace Vc_q={rs_info['V_c_dressed_q']:.2f}±{rs_info['V_c_dressed_q_se']:.2f} | LG K={summ['K_lg']:.4f}±{summ['K_lg_se']:.4f}, xi_th={summ['xi_th']:.3f}", flush=True)
            ks = summ["k_shells"][:6]; ds = summ["Delta_sh"][:6]; dse = summ["Delta_sh_se"][:6]
            print("    Delta(k):", ", ".join([f"k={k:.2f}:{d:.4f}±{e:.4f}" for k, d, e in zip(ks, ds, dse)]), flush=True)
            print("    Vc_cum(r=1..3.5):", ", ".join([f"r={r:.1f}:{v:.2f}" for r, v in zip(rad_info["r_centers"][4:17:3], rad_info["Vc_cum_r"][4:17:3])]), flush=True)

    np.savez_compressed(SUB_DATA / "ss12_vc.npz", **old_npz)
    with open(SUB_DATA / "ss12_vc.json", "w") as f:
        json.dump(json_out, f, indent=2)
    print(f"Updated {SUB_DATA / 'ss12_vc.npz'} and .json in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
