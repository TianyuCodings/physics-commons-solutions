#!/usr/bin/env python3
"""
prod_ss12_vc.py — Direct measurement of the self-induced disorder correlation volume V_c
and correlation length xi_h for 3D-SS12-NA (T0 = 0.06), addressing Reviewer Request #2.

Two independent, cross-validated methods (branch-parallelized across 32 workers):
  Method V1 (Two-Replica Zero-Bias Fourier Spectrum):
    On M = 20 independent N = 512 (L = 8.0) T0 = 0.06 reference configurations, runs TWO
    independent trajectories (high-start and low-start) at three homogeneous state points:
      - T = 0.18, eps = 0.210 (Widom line just above T_c ~ 0.17)
      - T = 0.20, eps = 0.235 (higher along Widom line)
      - T = 0.15, eps = 0.230 (homogeneous high-overlap phase below T_c)
    Computes exact continuous-space Fourier modes, zero-bias S_dis^(12)(k), S_con(k),
    Delta(k) = T^2 S_dis(k) / S_con(k)^2, and bare LG stiffness K from T/S_con(k) = m^2 + K k^2.

  Method V2 (Real-Space Box-Size Variance Scaling):
    Runs 1D PT-UI (high+low starts) on M = 16 independent T0 = 0.06 cubic boxes of
    N = 64, 125, 216 (L = 4, 5, 6) at T = 0.15 to measure N * Var(eps*_N) vs box volume V = N.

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
from prod_ss12_interface import analyze_1d_ui

SUB_DATA = SCRIPT_DIR.parent / "data"
WORK_DATA = SUB_DATA


def build_k_vectors(L, n_max=5):
    dk = 2.0 * math.pi / L
    vecs = []
    n2s = []
    for nx in range(-n_max, n_max + 1):
        for ny in range(-n_max, n_max + 1):
            for nz in range(-n_max, n_max + 1):
                n2 = nx * nx + ny * ny + nz * nz
                if n2 <= n_max * n_max:
                    vecs.append([nx * dk, ny * dk, nz * dk])
                    n2s.append(n2)
    kvecs = np.array(vecs, dtype=np.float64)
    n2s = np.array(n2s, dtype=np.int32)
    k2s = n2s * (dk * dk)
    unique_n2 = np.unique(n2s)
    return kvecs, n2s, k2s, unique_n2


def _worker_fourier_replica(args):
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
    }


def analyze_fourier_statepoint(pairs_list, L, T, n2s, k2s, unique_n2):
    M = len(pairs_list)
    V = L ** 3
    q_ens = float(np.mean([0.5 * (r1["Q_mean"] + r2["Q_mean"]) for r1, r2 in pairs_list]))
    S_dis_mat = np.empty((M, len(n2s)), dtype=np.float64)
    S_con_mat = np.empty((M, len(n2s)), dtype=np.float64)
    S_ref_mat = np.empty((M, len(n2s)), dtype=np.float64)
    for m, (r1, r2) in enumerate(pairs_list):
        df1 = r1["f_raw"] - q_ens * r1["rho0_k"]
        df2 = r2["f_raw"] - q_ens * r2["rho0_k"]
        S_dis_mat[m] = np.real(df1 * np.conj(df2)) / V
        S_con_mat[m] = 0.5 * (r1["S_con"] + r2["S_con"])
        S_ref_mat[m] = r1["S_ref"]

    n_sh = len(unique_n2)
    dk = 2.0 * math.pi / L
    k_sh = np.sqrt(unique_n2) * dk
    k2_sh = unique_n2 * (dk * dk)
    mult_sh = np.array([int(np.sum(n2s == u)) for u in unique_n2], dtype=np.int32)

    S_con_sh = np.empty((M, n_sh), dtype=np.float64)
    S_dis_sh = np.empty((M, n_sh), dtype=np.float64)
    S_ref_sh = np.empty((M, n_sh), dtype=np.float64)
    for j, u in enumerate(unique_n2):
        mask = (n2s == u)
        S_con_sh[:, j] = S_con_mat[:, mask].mean(axis=1)
        S_dis_sh[:, j] = S_dis_mat[:, mask].mean(axis=1)
        S_ref_sh[:, j] = S_ref_mat[:, mask].mean(axis=1)

    def fit_from_means(sc_sh, sd_sh):
        Delta_sh = (T * T) * sd_sh / (sc_sh * sc_sh)
        fit_mask = (k_sh <= 3.1) & (Delta_sh > 0)
        k2f = k2_sh[fit_mask]; Df = Delta_sh[fit_mask]
        wf = 1.0 / np.sqrt(np.maximum(mult_sh[fit_mask], 1))
        try:
            pG, _ = curve_fit(lambda x2, D0, xi: D0 * np.exp(-0.5 * xi * xi * x2),
                              k2f, Df, p0=[max(Df[0], 1e-4), 0.9], sigma=wf, bounds=([0.0, 0.05], [10.0, 5.0]))
            D0_G, xi_G = float(pG[0]), float(pG[1])
            Vc_G = ((2.0 * math.pi) ** 1.5) * (xi_G ** 3)
        except Exception:
            D0_G, xi_G, Vc_G = float(Delta_sh[0]), np.nan, np.nan
        try:
            pE, _ = curve_fit(lambda x2, D0, xi: D0 / ((1.0 + xi * xi * x2) ** 2),
                              k2f, Df, p0=[max(Df[0], 1e-4), 0.65], sigma=wf, bounds=([0.0, 0.05], [10.0, 5.0]))
            D0_E, xi_E = float(pE[0]), float(pE[1])
            Vc_E = 8.0 * math.pi * (xi_E ** 3)
        except Exception:
            D0_E, xi_E, Vc_E = float(Delta_sh[0]), np.nan, np.nan
        k_uv = (6.0 * math.pi * math.pi) ** (1.0 / 3.0)
        uv_mask = (k_sh <= k_uv)
        h2_parseval = float(np.sum(mult_sh[uv_mask] * np.maximum(Delta_sh[uv_mask], 0.0)) / V)
        Vc_pars = float(D0_G / h2_parseval) if h2_parseval > 1e-12 else np.nan
        gm = (k_sh <= 2.2)
        inv_chi = T / sc_sh[gm]
        c_lin = np.polyfit(k2_sh[gm], inv_chi, 1, w=np.sqrt(mult_sh[gm]))
        K_lg = float(c_lin[0]); m2_lg = float(c_lin[1])
        xi_th = math.sqrt(max(K_lg, 0.0) / max(m2_lg, 1e-9))
        return {
            "Delta_sh": Delta_sh, "D0_G": D0_G, "xi_G": xi_G, "Vc_G": Vc_G,
            "D0_E": D0_E, "xi_E": xi_E, "Vc_E": Vc_E,
            "h2_parseval": h2_parseval, "Vc_pars": Vc_pars,
            "K_lg": K_lg, "m2_lg": m2_lg, "xi_th": xi_th,
        }

    sc_m = S_con_sh.mean(0); sd_m = S_dis_sh.mean(0); sr_m = S_ref_sh.mean(0)
    full = fit_from_means(sc_m, sd_m)
    jk_keys = ["D0_G", "xi_G", "Vc_G", "D0_E", "xi_E", "Vc_E", "Vc_pars", "K_lg", "xi_th"]
    jk_vals = {k: [] for k in jk_keys}
    jk_Delta = np.empty((M, n_sh), dtype=np.float64)
    for m in range(M):
        sc_j = (sc_m * M - S_con_sh[m]) / (M - 1)
        sd_j = (sd_m * M - S_dis_sh[m]) / (M - 1)
        fj = fit_from_means(sc_j, sd_j)
        jk_Delta[m] = fj["Delta_sh"]
        for k in jk_keys:
            jk_vals[k].append(fj[k])
    se_out = {}
    for k in jk_keys:
        arr = np.array(jk_vals[k], dtype=np.float64)
        arr = arr[np.isfinite(arr)]
        se_out[k + "_se"] = float(np.sqrt((len(arr) - 1) / len(arr) * np.sum((arr - arr.mean()) ** 2))) if len(arr) > 2 else np.nan
    Delta_se = np.sqrt((M - 1) / M * np.sum((jk_Delta - jk_Delta.mean(0)) ** 2, axis=0))

    summary = {
        "T": T, "L": L, "M": M, "Q_ens": q_ens,
        "Q_hi_lo_diff_mean": float(np.mean([abs(r1["Q_mean"] - r2["Q_mean"]) for r1, r2 in pairs_list])),
        "msd_mean": float(np.mean([0.5 * (r1["msd"] + r2["msd"]) for r1, r2 in pairs_list])),
        "tau_int_mean": float(np.mean([0.5 * (r1["tau"] + r2["tau"]) for r1, r2 in pairs_list])),
        "swap_acc_mean": float(np.mean([0.5 * (r1["swap_acc"] + r2["swap_acc"]) for r1, r2 in pairs_list])),
        "sqrt_Delta0_G": math.sqrt(max(full["D0_G"], 0.0)),
        "sqrt_Delta0_E": math.sqrt(max(full["D0_E"], 0.0)),
        "k_shells": k_sh.tolist(), "mult_shells": mult_sh.tolist(),
        "S_con_sh": sc_m.tolist(), "S_dis_sh": sd_m.tolist(), "S_ref_sh": sr_m.tolist(),
        "Delta_sh": full["Delta_sh"].tolist(), "Delta_sh_se": Delta_se.tolist(),
    }
    for k in jk_keys:
        summary[k] = float(full[k])
        summary[k + "_se"] = float(se_out[k + "_se"])
    return summary, S_con_sh, S_dis_sh, S_ref_sh


def _worker_box_branch(args):
    tag, idx, init_high, T, ref_pos, ref_sig, L, kappa, n_blocks, seed = args
    Q_targets = np.linspace(0.08, 0.84, 16)
    qm, _, ts, msd, pt, sw = eng.run_1d_pt_ui_hybrid(
        ref_pos, ref_sig, L, L, L, T, Q_targets, kappa, n_blocks, init_high, seed
    )
    return {
        "tag": tag, "idx": idx, "init_high": init_high,
        "Q_targets": Q_targets, "Q_mean": qm,
        "msd": float(np.mean(msd)), "pt_acc": float(pt),
    }


def main():
    t0 = time.time()
    SUB_DATA.mkdir(parents=True, exist_ok=True)
    ref_path = WORK_DATA / "ss12_refs_T0_0.06.npz"
    if not ref_path.exists():
        raise FileNotFoundError(f"Missing {ref_path}; run scripts/prod_ss12_refs.py first.")
    refs = np.load(ref_path)
    eng.audit_engine()

    pos512 = refs["cube512_pos"]
    sig512 = refs["cube512_sig"]
    L512 = float(refs["cube512_box"][0])
    M512 = len(pos512)
    kvecs, n2s, k2s, unique_n2 = build_k_vectors(L512, n_max=5)

    sp_specs = [
        ("T018_Widom", 0.18, 0.210, 1600),
        ("T020_Widom", 0.20, 0.235, 1500),
        ("T015_HighQ", 0.15, 0.230, 1600),
    ]

    npz_out = {"k_vecs": kvecs, "k2_shells": unique_n2 * ((2.0 * math.pi / L512) ** 2)}
    json_out = {"T0": 0.06, "method_V1_fourier": {}, "method_V2_box_scaling": {}}

    with ProcessPoolExecutor(max_workers=32) as pool:
        tasks_v1 = []
        for s_i, (sp_key, T, eps, nblk) in enumerate(sp_specs):
            for idx in range(M512):
                for rep_id, init_hi, off in [(0, True, 0), (1, False, 50000)]:
                    tasks_v1.append((sp_key, idx, rep_id, init_hi, T, eps, pos512[idx], sig512[idx], L512, kvecs, nblk,
                                     500000 + s_i * 100000 + idx * 100 + off))

        print(f"=== Method V1: Running {len(tasks_v1)} Single-Replica Fourier tasks (N=512, L=8.0, 32 workers) ===", flush=True)
        res_v1 = list(pool.map(_worker_fourier_replica, tasks_v1))
        map_v1 = {(r["sp_key"], r["idx"], r["rep_id"]): r for r in res_v1}

        for sp_key, T, eps, nblk in sp_specs:
            pairs = [(map_v1[(sp_key, idx, 0)], map_v1[(sp_key, idx, 1)]) for idx in range(M512)]
            summ, S_con_sh, S_dis_sh, S_ref_sh = analyze_fourier_statepoint(pairs, L512, T, n2s, k2s, unique_n2)
            summ["eps"] = eps
            json_out["method_V1_fourier"][sp_key] = summ
            npz_out[f"{sp_key}_S_con_sh"] = S_con_sh
            npz_out[f"{sp_key}_S_dis_sh"] = S_dis_sh
            npz_out[f"{sp_key}_S_ref_sh"] = S_ref_sh
            npz_out[f"{sp_key}_Q_mean1"] = np.array([p[0]["Q_mean"] for p in pairs])
            npz_out[f"{sp_key}_Q_mean2"] = np.array([p[1]["Q_mean"] for p in pairs])
            npz_out[f"{sp_key}_msd"] = np.array([0.5 * (p[0]["msd"] + p[1]["msd"]) for p in pairs])
            npz_out[f"{sp_key}_tau"] = np.array([0.5 * (p[0]["tau"] + p[1]["tau"]) for p in pairs])
            print(f"  {sp_key:11s} (T={T:.2f}, eps={eps:.3f}, <Q>={summ['Q_ens']:.3f}, |hi-lo|={summ['Q_hi_lo_diff_mean']:.4f}, MSD={summ['msd_mean']:.2f}):", flush=True)
            print(f"    Gauss: xi_G={summ['xi_G']:.3f}±{summ['xi_G_se']:.3f} -> Vc_G={summ['Vc_G']:.2f}±{summ['Vc_G_se']:.2f}, sqrt(D0)={summ['sqrt_Delta0_G']:.4f}", flush=True)
            print(f"    ExpOU: xi_E={summ['xi_E']:.3f}±{summ['xi_E_se']:.3f} -> Vc_E={summ['Vc_E']:.2f}±{summ['Vc_E_se']:.2f}, sqrt(D0)={summ['sqrt_Delta0_E']:.4f}", flush=True)
            print(f"    Parseval: Vc_pars={summ['Vc_pars']:.2f}±{summ['Vc_pars_se']:.2f} | LG stiffness K={summ['K_lg']:.4f}±{summ['K_lg_se']:.4f}, xi_th={summ['xi_th']:.3f}", flush=True)

        # Method V2: Box-size scaling N = 64, 125, 216 (M = 16 amorphous configs each, filtered by Q6 < 0.12)
        with open(SUB_DATA / "ss12_refs_audit.json") as fa:
            aud_all = json.load(fa)["audits"]
        box_specs = [
            ("cube64",  64,  4.0, 12.0, 1000, 16),
            ("cube125", 125, 5.0,  7.0, 1000, 16),
            ("cube216", 216, 6.0,  4.5, 1000, 16),
        ]
        selected_idx = {}
        tasks_v2 = []
        for b_i, (tag, N, L, kap, nblk, M_b) in enumerate(box_specs):
            pa = refs[f"{tag}_pos"]; sa = refs[f"{tag}_sig"]
            # Select M_b amorphous configurations with lowest Q6 (filters any tiny-box crystallization)
            aud_tag = sorted([a for a in aud_all if a["tag"] == tag], key=lambda x: x["Q6"])
            idxs = [a["idx"] for a in aud_tag[:M_b]]
            selected_idx[tag] = idxs
            for pos_k, orig_idx in enumerate(idxs):
                for init_hi, off in [(True, 0), (False, 50000)]:
                    tasks_v2.append((tag, pos_k, init_hi, 0.15, pa[orig_idx], sa[orig_idx], L, kap, nblk,
                                     800000 + b_i * 100000 + pos_k * 100 + off))

        print(f"\n=== Method V2: Running {len(tasks_v2)} Box-Size 1D PT-UI branch tasks (N=64, 125, 216) ===", flush=True)
        res_v2 = list(pool.map(_worker_box_branch, tasks_v2))
        map_v2 = {(r["tag"], r["idx"], r["init_high"]): r for r in res_v2}

        for tag, N, L, kap, nblk, M_b in box_specs:
            eps_list, eps_hi_l, eps_lo_l, dq_l, df_l, msd_l = [], [], [], [], [], []
            for idx in range(M_b):
                rh = map_v2[(tag, idx, True)]; rl = map_v2[(tag, idx, False)]
                Qt = rh["Q_targets"]; qm = 0.5 * (rh["Q_mean"] + rl["Q_mean"])
                ah = analyze_1d_ui(Qt, rh["Q_mean"], kap, N)
                al = analyze_1d_ui(Qt, rl["Q_mean"], kap, N)
                aa = analyze_1d_ui(Qt, qm, kap, N)
                eps_list.append(aa["eps_star"]); eps_hi_l.append(ah["eps_star"]); eps_lo_l.append(al["eps_star"])
                dq_l.append(aa["dQ"]); df_l.append(aa["dF_1D"]); msd_l.append(0.5 * (rh["msd"] + rl["msd"]))
            eps_a = np.array(eps_list); eps_hi = np.array(eps_hi_l); eps_lo = np.array(eps_lo_l)
            dq_a = np.array(dq_l); df_a = np.array(df_l); msd_a = np.array(msd_l)
            var_e = float(np.var(eps_a, ddof=1)); n_var = float(N * var_e)
            jk = np.array([math.sqrt(N * float(np.var(np.delete(eps_a, m), ddof=1))) for m in range(M_b)])
            sig_e = math.sqrt(n_var)
            sig_e_se = float(np.sqrt((M_b - 1) / M_b * np.sum((jk - jk.mean()) ** 2)))
            print(f"  {tag:8s} (N={N:3d}, L={L:.1f}, M={M_b:2d}): eps*={eps_a.mean():.4f}±{eps_a.std(ddof=1)/np.sqrt(M_b):.4f} "
                  f"(|hi-lo|={np.mean(np.abs(eps_hi-eps_lo)):.4f}), dQ={dq_a.mean():.3f}, sqrt(N*Var)={sig_e:.4f}±{sig_e_se:.4f}, MSD={msd_a.mean():.2f}", flush=True)
            npz_out[f"box_{tag}_eps_star"] = eps_a
            npz_out[f"box_{tag}_eps_hi"] = eps_hi
            npz_out[f"box_{tag}_eps_lo"] = eps_lo
            npz_out[f"box_{tag}_dQ"] = dq_a
            npz_out[f"box_{tag}_dF_1D"] = df_a
            npz_out[f"box_{tag}_msd"] = msd_a
            json_out["method_V2_box_scaling"][tag] = {
                "N": N, "L": L, "M": M_b,
                "eps_star_mean": float(eps_a.mean()), "eps_star_se": float(eps_a.std(ddof=1) / np.sqrt(M_b)),
                "eps_hi_lo_diff_mean": float(np.mean(np.abs(eps_hi - eps_lo))),
                "dQ_mean": float(dq_a.mean()), "var_eps": var_e, "N_var_eps": n_var,
                "sigma_eps": sig_e, "sigma_eps_se": sig_e_se,
                "sigma_df": float(dq_a.mean() * sig_e), "msd_mean": float(msd_a.mean()),
            }

    np.savez_compressed(SUB_DATA / "ss12_vc.npz", **npz_out)
    with open(SUB_DATA / "ss12_vc.json", "w") as f:
        json.dump(json_out, f, indent=2)
    print(f"Saved {SUB_DATA / 'ss12_vc.npz'} and .json in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
