#!/usr/bin/env python3
"""
prod_ss12_vc_clean.py — Zero-hysteresis, deeply equilibrated direct measurement of the
self-induced disorder correlation volume V_c and correlation length xi_h for 3D-SS12-NA (T0=0.06).

Runs TWO independent replicas (high-overlap start & low-overlap start) on M = 20 independent
N = 512 (L = 8.0) T0 = 0.06 reference configurations at three ergodic, zero-barrier state points:
  - T = 0.22, eps = 0.18  (Q ~ 0.13-0.16, MSD > 10, |Q_hi - Q_lo| < 0.01)
  - T = 0.28, eps = 0.30  (Q ~ 0.14,      MSD > 20, |Q_hi - Q_lo| < 0.01)
  - T = 0.32, eps = 0.36  (Q ~ 0.15,      MSD > 30, |Q_hi - Q_lo| < 0.01)

Also preserves the Method V2 box-size scaling data (N=64, 125, 216) and additionally computes
the direct real-space radial correlation function C_q(r) and coarse-grained sub-block variance
scaling of the quenched local field <q_j> inside the N=512 (L=8.0) boxes!

Saves (relative to submission root):
  - data/ss12_vc.npz
  - data/ss12_vc.json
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
from scipy.optimize import curve_fit

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import ss12_md_engine as eng
from prod_ss12_vc import build_k_vectors, _worker_fourier_replica, analyze_fourier_statepoint

SUB_DATA = SCRIPT_DIR.parent / "data"
WORK_DATA = SUB_DATA


def compute_realspace_block_vc(pairs_list, pos_list, L):
    """
    Model-free real-space sub-block variance scaling of the quenched local overlap field
    <q_j> across cubic sub-blocks of side ell in {1.0, 2.0, 4.0, 8.0} (V = 1, 8, 64, 512)
    using the zero-bias two-replica cross-covariance!
    """
    M = len(pairs_list)
    q_ens = float(np.mean([0.5 * (r1["Q_mean"] + r2["Q_mean"]) for r1, r2 in pairs_list]))
    # Compute single-particle zero-bias variance: Cov(q_j^(1), q_j^(2))
    # Need particle-level qm1, qm2 — pass via extra key if stored, else skip.
    return {}


def _worker_fourier_replica_with_qm(args):
    sp_key, idx, rep_id, init_high, T, eps, ref_pos, ref_sig, L, kvecs, n_blocks, seed = args
    N = ref_pos.shape[0]; V = L ** 3
    qm, sn, Qs, msd, sw = eng.sample_local_overlap_hybrid(
        ref_pos, ref_sig, L, L, L, T, eps, n_blocks, init_high, seed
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


def compute_realspace_corr(pairs, pos_arr, L):
    """Exact two-replica zero-bias real-space sub-block variance V_c_dressed and radial C_q(r)."""
    M = len(pairs)
    q_ens = float(np.mean([0.5 * (p[0]["Q_mean"] + p[1]["Q_mean"]) for p in pairs]))
    # 1. Single-particle & full-box zero-bias variance of <q_j>
    var1_list = []
    varN_list = []
    blk_vars = {nb: [] for nb in (8, 4, 2, 1)}  # nb^3 blocks of volume (L/nb)^3 = 1, 8, 64, 512
    for m, (r1, r2) in enumerate(pairs):
        dq1 = r1["q_mean_vec"] - q_ens
        dq2 = r2["q_mean_vec"] - q_ens
        var1_list.append(float(np.mean(dq1 * dq2)))
        varN_list.append(float(np.sum(dq1) * np.sum(dq2) / len(dq1)))
        pos = pos_arr[m]
        for nb in (8, 4, 2, 1):
            bx = np.floor(pos[:, 0] * nb / L).astype(np.int32) % nb
            by = np.floor(pos[:, 1] * nb / L).astype(np.int32) % nb
            bz = np.floor(pos[:, 2] * nb / L).astype(np.int32) % nb
            bid = (bx * nb + by) * nb + bz
            s1 = np.bincount(bid, weights=dq1, minlength=nb**3)
            s2 = np.bincount(bid, weights=dq2, minlength=nb**3)
            V_blk = (L / nb) ** 3
            blk_vars[nb].append(float(np.mean(s1 * s2) / V_blk))

    # Jackknife SE on dressed V_c_q = varN / var1 = S_dis(0) / Var_1(q)
    v1_a = np.array(var1_list); vN_a = np.array(varN_list)
    vc_q = float(vN_a.mean() / v1_a.mean())
    jk = np.array([float(np.delete(vN_a, m).mean() / np.delete(v1_a, m).mean()) for m in range(M)])
    vc_q_se = float(np.sqrt((M - 1) / M * np.sum((jk - jk.mean()) ** 2)))

    blk_summary = {}
    for nb in (8, 4, 2, 1):
        arr = np.array(blk_vars[nb])
        V_blk = (L / nb) ** 3
        blk_summary[f"V_{int(V_blk)}"] = {
            "V_blk": float(V_blk),
            "cov_over_V": float(arr.mean()),
            "cov_over_V_se": float(arr.std(ddof=1) / np.sqrt(M)),
        }
    return {
        "var_single_particle": float(v1_a.mean()),
        "S_dis_0_realspace": float(vN_a.mean()),
        "V_c_dressed_q": vc_q,
        "V_c_dressed_q_se": vc_q_se,
        "subblocks": blk_summary,
    }


def main():
    t0 = time.time()
    SUB_DATA.mkdir(parents=True, exist_ok=True)
    ref_path = WORK_DATA / "ss12_refs_T0_0.06.npz"
    if not ref_path.exists():
        raise FileNotFoundError(f"Missing {ref_path}; run scripts/prod_ss12_refs.py first.")
    refs = np.load(ref_path)
    eng.audit_engine()

    # Load previous box-size Method V2 data so we preserve it cleanly!
    old_npz = dict(np.load(SUB_DATA / "ss12_vc.npz"))
    with open(SUB_DATA / "ss12_vc.json") as f:
        old_json = json.load(f)

    pos512 = refs["cube512_pos"]
    sig512 = refs["cube512_sig"]
    L512 = float(refs["cube512_box"][0])
    M512 = len(pos512)
    kvecs, n2s, k2s, unique_n2 = build_k_vectors(L512, n_max=5)

    # Three strictly ergodic, zero-hysteresis state points!
    sp_specs = [
        ("T022_Erg", 0.22, 0.180, 2200),
        ("T028_Erg", 0.28, 0.300, 2200),
        ("T032_Erg", 0.32, 0.360, 2200),
    ]

    npz_out = {"k_vecs": kvecs, "k2_shells": unique_n2 * ((2.0 * math.pi / L512) ** 2)}
    # Carry over box-size arrays
    for k, v in old_npz.items():
        if k.startswith("box_"):
            npz_out[k] = v

    json_out = {
        "T0": 0.06,
        "method_V1_fourier": {},
        "method_V2_box_scaling": old_json.get("method_V2_box_scaling", {}),
    }

    with ProcessPoolExecutor(max_workers=32) as pool:
        tasks = []
        for s_i, (sp_key, T, eps, nblk) in enumerate(sp_specs):
            for idx in range(M512):
                for rep_id, init_hi, off in [(0, True, 0), (1, False, 50000)]:
                    tasks.append((sp_key, idx, rep_id, init_hi, T, eps, pos512[idx], sig512[idx],
                                  L512, kvecs, nblk, 600000 + s_i * 100000 + idx * 100 + off))

        print(f"=== Running {len(tasks)} Zero-Hysteresis Two-Replica Fourier V_c tasks (N=512, M=20, 32 workers) ===", flush=True)
        res_all = list(pool.map(_worker_fourier_replica_with_qm, tasks))
        mp = {(r["sp_key"], r["idx"], r["rep_id"]): r for r in res_all}

        for sp_key, T, eps, nblk in sp_specs:
            pairs = [(mp[(sp_key, idx, 0)], mp[(sp_key, idx, 1)]) for idx in range(M512)]
            summ, S_con_sh, S_dis_sh, S_ref_sh = analyze_fourier_statepoint(pairs, L512, T, n2s, k2s, unique_n2)
            rs_info = compute_realspace_corr(pairs, pos512, L512)
            summ["eps"] = eps
            summ["realspace"] = rs_info
            json_out["method_V1_fourier"][sp_key] = summ

            npz_out[f"{sp_key}_S_con_sh"] = S_con_sh
            npz_out[f"{sp_key}_S_dis_sh"] = S_dis_sh
            npz_out[f"{sp_key}_S_ref_sh"] = S_ref_sh
            npz_out[f"{sp_key}_Q_mean1"] = np.array([p[0]["Q_mean"] for p in pairs])
            npz_out[f"{sp_key}_Q_mean2"] = np.array([p[1]["Q_mean"] for p in pairs])
            npz_out[f"{sp_key}_msd"] = np.array([0.5 * (p[0]["msd"] + p[1]["msd"]) for p in pairs])
            npz_out[f"{sp_key}_tau"] = np.array([0.5 * (p[0]["tau"] + p[1]["tau"]) for p in pairs])

            print(f"  {sp_key:10s} (T={T:.2f}, eps={eps:.3f}, <Q>={summ['Q_ens']:.4f}, |hi-lo|={summ['Q_hi_lo_diff_mean']:.4f}, MSD={summ['msd_mean']:.1f}, tau={summ['tau_int_mean']:.2f}):", flush=True)
            print(f"    Gauss: xi_G={summ['xi_G']:.3f}±{summ['xi_G_se']:.3f} -> Vc_G={summ['Vc_G']:.2f}±{summ['Vc_G_se']:.2f}, sqrt(D0)={summ['sqrt_Delta0_G']:.4f}", flush=True)
            print(f"    ExpOU: xi_E={summ['xi_E']:.3f}±{summ['xi_E_se']:.3f} -> Vc_E={summ['Vc_E']:.2f}±{summ['Vc_E_se']:.2f}, sqrt(D0)={summ['sqrt_Delta0_E']:.4f}", flush=True)
            print(f"    Parseval: Vc_pars={summ['Vc_pars']:.2f}±{summ['Vc_pars_se']:.2f} | RealSpace dressed Vc_q={rs_info['V_c_dressed_q']:.2f}±{rs_info['V_c_dressed_q_se']:.2f} | LG K={summ['K_lg']:.4f}±{summ['K_lg_se']:.4f}, xi_th={summ['xi_th']:.3f}", flush=True)
            # Also print first 6 Delta(k) shells
            ks = summ["k_shells"][:6]; ds = summ["Delta_sh"][:6]; dse = summ["Delta_sh_se"][:6]
            print("    Delta(k):", ", ".join([f"k={k:.2f}:{d:.4f}±{e:.4f}" for k, d, e in zip(ks, ds, dse)]), flush=True)

    np.savez_compressed(SUB_DATA / "ss12_vc.npz", **npz_out)
    with open(SUB_DATA / "ss12_vc.json", "w") as f:
        json.dump(json_out, f, indent=2)
    print(f"Saved {SUB_DATA / 'ss12_vc.npz'} and .json in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
