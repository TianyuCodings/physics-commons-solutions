#!/usr/bin/env python3
"""
prod_ss12_interface.py — Production Hybrid MD + Swap-MC interface measurements for 3D-SS12-NA
at T0 = 0.06 across T = 0.15 (A=24 & A=36 area-scaling check), T = 0.12, and T = 0.10.

Every reference configuration is run from BOTH high-overlap and low-overlap initial states
to rigorously audit equilibration (high-vs-low convergence, MSD, tau_int, PT acceptance,
endpoint saturation, and swap acceptance).

Computes:
  A. 1D Global Overlap PT-UI: eps*, Q_low, Q_high, dQ, Delta F_1D, Y_1D, sigma_eps, sigma_df
  B. NEW Valid Symmetrized Wall-Pinned Domain-Wall TI:
       Delta F_DW = (1/2) int_{eps_lo}^{eps_hi} (<Q_W2>_{+, eps2} - <Q_W2>_{-, eps2}) d(eps2)
       -> Y_DW_raw = Delta F_DW / (2*A), Y_DW_corr = (Delta F_DW + 2*T*ln(d_int)) / (2*A),
       and area-slope tension Y_area = (Delta F_DW(A=36) - Delta F_DW(A=24)) / (2*(36-24)).
  C. Direct Staggered-D diagnostic on 4 slabs at T=0.15 confirming Reviewer Request #1
     (Lx/4-shifted two-interface slab at D=0) directly in 3D-SS12-NA.

Saves all per-sample arrays and equilibration diagnostics to (relative to submission root):
  - data/ss12_interface.npz
  - data/ss12_interface.json
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["NUMBA_NUM_THREADS"] = "1"

import sys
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


def analyze_1d_ui(Q_targets, Q_mean, kappa, N):
    """Integrate V'(Q*_k) = kappa * (Q_targets[k] - Q_mean[k]) -> Maxwell coexistence eps*, dQ, dF_1D."""
    order = np.argsort(Q_mean)
    Qs = Q_mean[order]
    dV = kappa * (Q_targets[order] - Qs)
    V = np.zeros_like(Qs)
    for i in range(1, len(Qs)):
        V[i] = V[i - 1] + 0.5 * (dV[i] + dV[i - 1]) * (Qs[i] - Qs[i - 1])
    V -= np.min(V)

    qf = np.linspace(Qs[0], Qs[-1], 801)
    Vf = np.interp(qf, Qs, V)

    eps_scan = np.linspace(0.02, 0.35, 1321)
    best_eps = float(np.interp(0.45, Qs, dV))
    best_gap = 1e9
    best_tuple = (best_eps, 0.15, 0.70, 0.0, False)

    for eps in eps_scan:
        Fe = Vf - eps * qf
        mins = []
        for k in range(1, len(qf) - 1):
            if Fe[k] <= Fe[k - 1] and Fe[k] < Fe[k + 1]:
                mins.append(k)
        if len(mins) >= 2:
            lo_cands = [k for k in mins if qf[k] < 0.45]
            hi_cands = [k for k in mins if qf[k] >= 0.45]
            if lo_cands and hi_cands:
                k_lo = min(lo_cands, key=lambda k: Fe[k])
                k_hi = min(hi_cands, key=lambda k: Fe[k])
                gap = abs(Fe[k_hi] - Fe[k_lo])
                if gap < best_gap:
                    best_gap = gap
                    k_bar = k_lo + int(np.argmax(Fe[k_lo:k_hi + 1]))
                    dF_bar = float(N * (Fe[k_bar] - 0.5 * (Fe[k_lo] + Fe[k_hi])))
                    best_tuple = (float(eps), float(qf[k_lo]), float(qf[k_hi]), max(dF_bar, 0.0), True)

    if not best_tuple[4]:
        idx_c = int(np.argmin(np.abs(Qs - 0.42)))
        best_tuple = (float(dV[idx_c]), float(Qs[idx_c]), float(Qs[idx_c]), 0.0, False)

    eps_s, q_lo, q_hi, dF_1d, is_bimod = best_tuple
    return {
        "eps_star": eps_s, "Q_low": q_lo, "Q_high": q_hi, "dQ": q_hi - q_lo,
        "dF_1D": dF_1d, "is_bimodal": is_bimod, "Qs": Qs, "V": V, "dV": dV,
    }


def _worker_1d_branch(args):
    ckey, idx, init_high, T, ref_pos, ref_sig, Lx, Ly, Lz, kappa, n_blocks, seed = args
    Q_targets = np.linspace(0.08, 0.84, 18)
    qm, qv, ts, msd, pt_acc, sw_acc = eng.run_1d_pt_ui_hybrid(
        ref_pos, ref_sig, Lx, Ly, Lz, T, Q_targets, kappa, n_blocks, init_high, seed
    )
    tau_mid = eng.compute_tau_int(ts[len(Q_targets) // 2])
    return {
        "ckey": ckey, "idx": idx, "init_high": init_high,
        "Q_targets": Q_targets, "Q_mean": qm, "Q_var": qv,
        "msd_mean": float(np.mean(msd)), "msd_min": float(np.min(msd)),
        "pt_acc": float(pt_acc), "swap_acc": float(sw_acc), "tau_mid": float(tau_mid),
    }


def _worker_dw_branch(args):
    ckey, idx, w1_sign, init_high, T, ref_pos, ref_sig, Lx, Ly, Lz, eps_bulk, w_wall, d_eps_w, n_blocks, seed = args
    N = ref_pos.shape[0]
    ref_group = np.zeros(N, dtype=np.int32)
    ref_group[ref_pos[:, 0] < w_wall] = 1
    ref_group[(ref_pos[:, 0] >= 0.5 * Lx) & (ref_pos[:, 0] < 0.5 * Lx + w_wall)] = 2
    n_w1 = int(np.sum(ref_group == 1))
    n_w2 = int(np.sum(ref_group == 2))

    eps_w1 = eps_bulk + w1_sign * d_eps_w
    u = np.linspace(-1.0, 1.0, 16)
    eps_w2_grid = eps_bulk + d_eps_w * (0.60 * u + 0.40 * (u ** 3))

    qw2, qbulk, qw1, ts, msd, pt_acc, sw_acc, qx_prof = eng.run_wall_dw_pt_hybrid(
        ref_pos, ref_sig, ref_group, Lx, Ly, Lz, T, eps_bulk, eps_w1, eps_w2_grid, n_blocks, init_high, seed
    )
    tau_mid = eng.compute_tau_int(ts[len(eps_w2_grid) // 2])
    return {
        "ckey": ckey, "idx": idx, "w1_sign": w1_sign, "init_high": init_high,
        "n_w1": n_w1, "n_w2": n_w2, "eps_w2_grid": eps_w2_grid,
        "qw2": qw2, "qbulk": qbulk, "qw1": qw1, "qx_prof": qx_prof,
        "msd_mean": float(np.mean(msd)), "msd_min": float(np.min(msd)),
        "pt_acc": float(pt_acc), "swap_acc": float(sw_acc), "tau_mid": float(tau_mid),
    }


def _worker_stag_diag(args):
    idx, ref_pos, ref_sig, Lx, Ly, Lz, T, eps_bulk, Q_mid, dQ_ref, seed = args
    N = ref_pos.shape[0]; A = Ly * Lz
    D_targets = np.linspace(0.0, max(0.55, dQ_ref + 0.05), 13)
    kappa_q = 6.0; kappa_D = 6.0
    Dm, Qbm, Dsh = eng.run_staggered_diag_hybrid(
        ref_pos, ref_sig, Lx, Ly, Lz, T, eps_bulk, Q_mid, D_targets, kappa_q, kappa_D, 1400, seed
    )
    dF_dD = N * kappa_D * (D_targets - Dm)
    F_D = np.zeros_like(Dm)
    for i in range(1, len(Dm)):
        F_D[i] = F_D[i - 1] + 0.5 * (dF_dD[i] + dF_dD[i - 1]) * (Dm[i] - Dm[i - 1])
    return {
        "idx": idx, "D_targets": D_targets, "D_meas": Dm, "Qb_meas": Qbm,
        "Dshift_abs": Dsh, "F_D": F_D, "Area": A, "dQ_ref": dQ_ref,
    }


def main():
    t0 = time.time()
    SUB_DATA.mkdir(parents=True, exist_ok=True)
    ref_path = WORK_DATA / "ss12_refs_T0_0.06.npz"
    if not ref_path.exists():
        raise FileNotFoundError(f"Missing {ref_path}; run scripts/prod_ss12_refs.py first.")
    refs = np.load(ref_path)
    eng.audit_engine()

    # Conditions: (cond_key, tag, M_use, T, kappa_1d, nblk_1d, nblk_dw, d_eps_w)
    # 8 slabs x 4 conditions = 32 slabs total -> exact 32-core balance!
    conds = [
        ("T015_A24", "slab288", 8, 0.15, 3.5, 1100, 1100, 0.48),
        ("T015_A36", "slab432", 8, 0.15, 2.5, 1100, 1100, 0.48),
        ("T012_A24", "slab288", 8, 0.12, 3.5, 1200, 1200, 0.52),
        ("T010_A24", "slab288", 8, 0.10, 3.5, 1400, 1400, 0.56),
    ]

    npz_out = {}
    json_out = {"T0": 0.06, "conditions": {}}

    with ProcessPoolExecutor(max_workers=32) as pool:
        # Step 1: 1D PT-UI (64 independent branch tasks: 32 slabs x {hi, lo})
        tasks_1d = []
        for c_i, (ckey, tag, M_u, T, kap, nb1, nbdw, dew) in enumerate(conds):
            pos_arr = refs[f"{tag}_pos"][:M_u]
            sig_arr = refs[f"{tag}_sig"][:M_u]
            Lx, Ly, Lz = refs[f"{tag}_box"]
            for idx in range(M_u):
                for init_hi, off in [(True, 0), (False, 50000)]:
                    tasks_1d.append((ckey, idx, init_hi, T, pos_arr[idx], sig_arr[idx],
                                     float(Lx), float(Ly), float(Lz), kap, nb1,
                                     100000 + c_i * 100000 + idx * 100 + off))

        print(f"=== Step 1: Running {len(tasks_1d)} 1D PT-UI branch tasks (32 workers) ===", flush=True)
        res_1d = list(pool.map(_worker_1d_branch, tasks_1d))
        map_1d = {(r["ckey"], r["idx"], r["init_high"]): r for r in res_1d}

        by_cond_1d = {}
        for ckey, tag, M_u, T, kap, nb1, nbdw, dew in conds:
            Lx, Ly, Lz = refs[f"{tag}_box"]
            N_c = int(refs[f"{tag}_pos"].shape[1]); A_c = float(Ly * Lz)
            lst = []
            for idx in range(M_u):
                rh = map_1d[(ckey, idx, True)]
                rl = map_1d[(ckey, idx, False)]
                Qt = rh["Q_targets"]
                qm_avg = 0.5 * (rh["Q_mean"] + rl["Q_mean"])
                ah = analyze_1d_ui(Qt, rh["Q_mean"], kap, N_c)
                al = analyze_1d_ui(Qt, rl["Q_mean"], kap, N_c)
                aa = analyze_1d_ui(Qt, qm_avg, kap, N_c)
                lst.append({
                    "idx": idx, "N": N_c, "Area": A_c,
                    "eps_star": aa["eps_star"], "eps_hi": ah["eps_star"], "eps_lo": al["eps_star"],
                    "Q_low": aa["Q_low"], "Q_high": aa["Q_high"], "dQ": aa["dQ"],
                    "dF_1D": aa["dF_1D"], "dF_1D_hi": ah["dF_1D"], "dF_1D_lo": al["dF_1D"],
                    "Y_1D": aa["dF_1D"] / (2.0 * A_c), "is_bimodal": aa["is_bimodal"],
                    "Q_targets": Qt, "Q_mean": qm_avg, "Q_mean_hi": rh["Q_mean"], "Q_mean_lo": rl["Q_mean"],
                    "msd_mean": 0.5 * (rh["msd_mean"] + rl["msd_mean"]),
                    "pt_acc": 0.5 * (rh["pt_acc"] + rl["pt_acc"]),
                    "swap_acc": 0.5 * (rh["swap_acc"] + rl["swap_acc"]),
                    "tau_mid": 0.5 * (rh["tau_mid"] + rl["tau_mid"]),
                })
            by_cond_1d[ckey] = lst
            eps_a = np.array([x["eps_star"] for x in lst])
            dq_a = np.array([x["dQ"] for x in lst])
            y1d_a = np.array([x["Y_1D"] for x in lst])
            hl_e = np.array([abs(x["eps_hi"] - x["eps_lo"]) for x in lst])
            sig_eps = float(np.sqrt(N_c * np.var(eps_a, ddof=1)))
            sig_df = float(np.mean(dq_a) * sig_eps)
            print(f"  1D {ckey:10s} (M={M_u:2d}): eps*={eps_a.mean():.4f}±{eps_a.std(ddof=1)/np.sqrt(M_u):.4f} "
                  f"(|hi-lo|={hl_e.mean():.4f}), dQ={dq_a.mean():.3f}, Y_1D={y1d_a.mean():.5f}±{y1d_a.std(ddof=1)/np.sqrt(M_u):.5f}, "
                  f"sig_eps={sig_eps:.4f}, sig_df={sig_df:.5f}, PT={np.mean([x['pt_acc'] for x in lst]):.2f}, MSD={np.mean([x['msd_mean'] for x in lst]):.2f}", flush=True)

        # Step 2: Symmetrized Wall-Pinned DW-TI (128 branch tasks: 32 slabs x {+1, -1} x {hi, lo})
        tasks_dw = []
        w_wall = 1.2
        for c_i, (ckey, tag, M_u, T, kap, nb1, nbdw, dew) in enumerate(conds):
            pos_arr = refs[f"{tag}_pos"][:M_u]
            sig_arr = refs[f"{tag}_sig"][:M_u]
            Lx, Ly, Lz = refs[f"{tag}_box"]
            lst1d = by_cond_1d[ckey]
            for idx in range(M_u):
                eps_b = lst1d[idx]["eps_star"]
                for w1_sign, so in [(+1, 0), (-1, 20000)]:
                    for init_hi, io in [(True, 0), (False, 10000)]:
                        tasks_dw.append((ckey, idx, w1_sign, init_hi, T, pos_arr[idx], sig_arr[idx],
                                         float(Lx), float(Ly), float(Lz), eps_b, w_wall, dew, nbdw,
                                         500000 + c_i * 100000 + idx * 1000 + so + io))

        print(f"\n=== Step 2: Running {len(tasks_dw)} Symmetrized Wall-Pinned DW-TI branch tasks (32 workers) ===", flush=True)
        res_dw = list(pool.map(_worker_dw_branch, tasks_dw))
        map_dw = {(r["ckey"], r["idx"], r["w1_sign"], r["init_high"]): r for r in res_dw}

        for ckey, tag, M_u, T, kap, nb1, nbdw, dew in conds:
            Lx, Ly, Lz = refs[f"{tag}_box"]
            N_c = int(refs[f"{tag}_pos"].shape[1]); A_c = float(Ly * Lz); d_int = 0.5 * float(Lx) - w_wall
            lst1d = by_cond_1d[ckey]
            lstdw = []
            for idx in range(M_u):
                p_hi = map_dw[(ckey, idx, +1, True)]
                p_lo = map_dw[(ckey, idx, +1, False)]
                m_hi = map_dw[(ckey, idx, -1, True)]
                m_lo = map_dw[(ckey, idx, -1, False)]
                grid = p_hi["eps_w2_grid"]
                qw2_p = 0.5 * (p_hi["qw2"] + p_lo["qw2"])
                qw2_m = 0.5 * (m_hi["qw2"] + m_lo["qw2"])
                dF_hi = 0.5 * float(np.trapezoid(p_hi["qw2"] - m_hi["qw2"], grid))
                dF_lo = 0.5 * float(np.trapezoid(p_lo["qw2"] - m_lo["qw2"], grid))
                dF = 0.5 * float(np.trapezoid(qw2_p - qw2_m, grid))
                n_w2 = p_hi["n_w2"]
                lstdw.append({
                    "idx": idx, "dF_DW": dF, "dF_DW_hi": dF_hi, "dF_DW_lo": dF_lo,
                    "Y_DW_raw": dF / (2.0 * A_c),
                    "Y_DW_corr": (dF + 2.0 * T * np.log(d_int)) / (2.0 * A_c),
                    "sat_lo": abs(float(qw2_p[0] - qw2_m[0])) / max(n_w2, 1),
                    "sat_hi": abs(float(qw2_p[-1] - qw2_m[-1])) / max(n_w2, 1),
                    "eps_w2_grid": grid, "qw2_p": qw2_p, "qw2_m": qw2_m,
                    "qw2_p_hi": p_hi["qw2"], "qw2_p_lo": p_lo["qw2"],
                    "qw2_m_hi": m_hi["qw2"], "qw2_m_lo": m_lo["qw2"],
                    "qx_prof_pm": 0.5 * (p_hi["qx_prof"] + p_lo["qx_prof"]),
                    "qx_prof_mp": 0.5 * (m_hi["qx_prof"] + m_lo["qx_prof"]),
                    "msd_mean": 0.25 * (p_hi["msd_mean"] + p_lo["msd_mean"] + m_hi["msd_mean"] + m_lo["msd_mean"]),
                    "pt_acc": 0.25 * (p_hi["pt_acc"] + p_lo["pt_acc"] + m_hi["pt_acc"] + m_lo["pt_acc"]),
                    "swap_acc": 0.25 * (p_hi["swap_acc"] + p_lo["swap_acc"] + m_hi["swap_acc"] + m_lo["swap_acc"]),
                    "tau_mid": 0.25 * (p_hi["tau_mid"] + p_lo["tau_mid"] + m_hi["tau_mid"] + m_lo["tau_mid"]),
                })
            df_arr = np.array([x["dF_DW"] for x in lstdw])
            df_hi = np.array([x["dF_DW_hi"] for x in lstdw])
            df_lo = np.array([x["dF_DW_lo"] for x in lstdw])
            y_raw = np.array([x["Y_DW_raw"] for x in lstdw])
            y_corr = np.array([x["Y_DW_corr"] for x in lstdw])
            sat_lo = np.array([x["sat_lo"] for x in lstdw])
            sat_hi = np.array([x["sat_hi"] for x in lstdw])
            print(f"  DW {ckey:10s} (M={M_u:2d}, A={A_c:.0f}): dF_DW={df_arr.mean():.4f}±{df_arr.std(ddof=1)/np.sqrt(M_u):.4f} "
                  f"(hi={df_hi.mean():.4f}, lo={df_lo.mean():.4f}), Y_DW_raw={y_raw.mean():.5f}±{y_raw.std(ddof=1)/np.sqrt(M_u):.5f}, "
                  f"Y_DW_corr={y_corr.mean():.5f}±{y_corr.std(ddof=1)/np.sqrt(M_u):.5f}, "
                  f"sat=({sat_lo.mean():.3f},{sat_hi.mean():.3f}), PT={np.mean([x['pt_acc'] for x in lstdw]):.2f}, MSD={np.mean([x['msd_mean'] for x in lstdw]):.2f}", flush=True)

            # Save per-sample arrays
            npz_out[f"{ckey}_eps_star"] = np.array([x["eps_star"] for x in lst1d])
            npz_out[f"{ckey}_eps_hi"] = np.array([x["eps_hi"] for x in lst1d])
            npz_out[f"{ckey}_eps_lo"] = np.array([x["eps_lo"] for x in lst1d])
            npz_out[f"{ckey}_Q_low"] = np.array([x["Q_low"] for x in lst1d])
            npz_out[f"{ckey}_Q_high"] = np.array([x["Q_high"] for x in lst1d])
            npz_out[f"{ckey}_dQ"] = np.array([x["dQ"] for x in lst1d])
            npz_out[f"{ckey}_dF_1D"] = np.array([x["dF_1D"] for x in lst1d])
            npz_out[f"{ckey}_dF_1D_hi"] = np.array([x["dF_1D_hi"] for x in lst1d])
            npz_out[f"{ckey}_dF_1D_lo"] = np.array([x["dF_1D_lo"] for x in lst1d])
            npz_out[f"{ckey}_Y_1D"] = np.array([x["Y_1D"] for x in lst1d])
            npz_out[f"{ckey}_1d_msd"] = np.array([x["msd_mean"] for x in lst1d])
            npz_out[f"{ckey}_1d_tau"] = np.array([x["tau_mid"] for x in lst1d])
            npz_out[f"{ckey}_1d_pt_acc"] = np.array([x["pt_acc"] for x in lst1d])
            npz_out[f"{ckey}_1d_Q_mean"] = np.array([x["Q_mean"] for x in lst1d])
            npz_out[f"{ckey}_1d_Q_targets"] = lst1d[0]["Q_targets"]

            npz_out[f"{ckey}_dF_DW"] = df_arr
            npz_out[f"{ckey}_dF_DW_hi"] = df_hi
            npz_out[f"{ckey}_dF_DW_lo"] = df_lo
            npz_out[f"{ckey}_Y_DW_raw"] = y_raw
            npz_out[f"{ckey}_Y_DW_corr"] = y_corr
            npz_out[f"{ckey}_dw_sat_lo"] = sat_lo
            npz_out[f"{ckey}_dw_sat_hi"] = sat_hi
            npz_out[f"{ckey}_dw_msd"] = np.array([x["msd_mean"] for x in lstdw])
            npz_out[f"{ckey}_dw_tau"] = np.array([x["tau_mid"] for x in lstdw])
            npz_out[f"{ckey}_dw_pt_acc"] = np.array([x["pt_acc"] for x in lstdw])
            npz_out[f"{ckey}_dw_swap_acc"] = np.array([x["swap_acc"] for x in lstdw])
            npz_out[f"{ckey}_dw_eps_grid"] = np.array([x["eps_w2_grid"] for x in lstdw])
            npz_out[f"{ckey}_dw_qw2_p"] = np.array([x["qw2_p"] for x in lstdw])
            npz_out[f"{ckey}_dw_qw2_m"] = np.array([x["qw2_m"] for x in lstdw])
            npz_out[f"{ckey}_dw_qx_prof_pm"] = np.array([x["qx_prof_pm"] for x in lstdw])
            npz_out[f"{ckey}_dw_qx_prof_mp"] = np.array([x["qx_prof_mp"] for x in lstdw])
            npz_out[f"{ckey}_meta"] = np.array([N_c, A_c, float(Lx), w_wall, d_int, T], dtype=np.float64)

            eps_a = npz_out[f"{ckey}_eps_star"]
            dq_a = npz_out[f"{ckey}_dQ"]
            sig_eps = float(np.sqrt(N_c * np.var(eps_a, ddof=1)))
            sig_df = float(np.mean(dq_a) * sig_eps)
            json_out["conditions"][ckey] = {
                "T": T, "N": int(N_c), "Area": A_c, "Lx": float(Lx),
                "w_wall": w_wall, "d_int": d_int, "M": M_u,
                "eps_star_mean": float(eps_a.mean()), "eps_star_se": float(eps_a.std(ddof=1) / np.sqrt(M_u)),
                "eps_hi_lo_diff_mean": float(np.mean(np.abs(npz_out[f"{ckey}_eps_hi"] - npz_out[f"{ckey}_eps_lo"]))),
                "Q_low_mean": float(npz_out[f"{ckey}_Q_low"].mean()),
                "Q_high_mean": float(npz_out[f"{ckey}_Q_high"].mean()),
                "dQ_mean": float(dq_a.mean()),
                "sigma_eps": sig_eps, "sigma_df": sig_df,
                "Y_1D_mean": float(npz_out[f"{ckey}_Y_1D"].mean()),
                "Y_1D_se": float(npz_out[f"{ckey}_Y_1D"].std(ddof=1) / np.sqrt(M_u)),
                "dF_DW_mean": float(df_arr.mean()), "dF_DW_se": float(df_arr.std(ddof=1) / np.sqrt(M_u)),
                "dF_DW_hi_mean": float(df_hi.mean()), "dF_DW_lo_mean": float(df_lo.mean()),
                "Y_DW_raw_mean": float(y_raw.mean()), "Y_DW_raw_se": float(y_raw.std(ddof=1) / np.sqrt(M_u)),
                "Y_DW_corr_mean": float(y_corr.mean()), "Y_DW_corr_se": float(y_corr.std(ddof=1) / np.sqrt(M_u)),
                "dw_sat_lo_mean": float(sat_lo.mean()), "dw_sat_hi_mean": float(sat_hi.mean()),
                "dw_msd_mean": float(npz_out[f"{ckey}_dw_msd"].mean()),
                "dw_pt_acc_mean": float(npz_out[f"{ckey}_dw_pt_acc"].mean()),
                "dw_swap_acc_mean": float(npz_out[f"{ckey}_dw_swap_acc"].mean()),
                "dw_tau_int_mean": float(npz_out[f"{ckey}_dw_tau"].mean()),
            }

        # Step 3: Staggered-D diagnostic directly in 3D-SS12-NA (4 slabs at T=0.15)
        print("\n=== Step 3: Staggered-D Diagnostic directly in 3D-SS12-NA (4 slabs, T=0.15) ===", flush=True)
        pos288 = refs["slab288_pos"]; sig288 = refs["slab288_sig"]
        Lx, Ly, Lz = refs["slab288_box"]
        lst15 = by_cond_1d["T015_A24"]
        stag_tasks = []
        for idx in range(4):
            qm = 0.5 * (lst15[idx]["Q_low"] + lst15[idx]["Q_high"])
            stag_tasks.append((idx, pos288[idx], sig288[idx], float(Lx), float(Ly), float(Lz),
                               0.15, lst15[idx]["eps_star"], qm, lst15[idx]["dQ"], 900000 + idx * 100))
        stag_res = list(pool.map(_worker_stag_diag, stag_tasks))
        D_m_all = np.array([x["D_meas"] for x in stag_res])
        Dsh_all = np.array([x["Dshift_abs"] for x in stag_res])
        FD_all = np.array([x["F_D"] for x in stag_res])
        A24 = float(Ly * Lz)
        print(f"  At D=0: mean <|D_shifted|> = {Dsh_all[:, 0].mean():.3f} (Lx/4-shifted 2-interface slab!)", flush=True)
        print(f"  At D={D_m_all[:, 7].mean():.3f}: mean (F(D)-F(0))/(2A) = {(FD_all[:, 7]/(2*A24)).mean():+.5f}", flush=True)
        print(f"  At D={D_m_all[:, -1].mean():.3f}: mean (F(D)-F(0))/(2A) = {(FD_all[:, -1]/(2*A24)).mean():+.5f}", flush=True)

        npz_out["stag_diag_D_meas"] = D_m_all
        npz_out["stag_diag_Dshift_abs"] = Dsh_all
        npz_out["stag_diag_F_D"] = FD_all
        json_out["stag_diag_ss12"] = {
            "n_slabs": 4, "T": 0.15, "Area": A24,
            "Dshift_abs_at_D0_mean": float(Dsh_all[:, 0].mean()),
            "D_meas_mean": D_m_all.mean(0).tolist(),
            "Dshift_abs_mean": Dsh_all.mean(0).tolist(),
            "F_D_over_2A_mean": (FD_all / (2.0 * A24)).mean(0).tolist(),
        }

    c24 = json_out["conditions"]["T015_A24"]
    c36 = json_out["conditions"]["T015_A36"]
    Y_area_15 = (c36["dF_DW_mean"] - c24["dF_DW_mean"]) / (2.0 * (36.0 - 24.0))
    Y_area_15_se = float(np.sqrt(c36["dF_DW_se"]**2 + c24["dF_DW_se"]**2) / (2.0 * 12.0))
    json_out["T015_area_slope"] = {"Y_area": float(Y_area_15), "Y_area_se": Y_area_15_se}
    print(f"\n  Area-slope tension at T=0.15 (A=24->36): Y_area = {Y_area_15:.5f} ± {Y_area_15_se:.5f}", flush=True)

    np.savez_compressed(SUB_DATA / "ss12_interface.npz", **npz_out)
    with open(SUB_DATA / "ss12_interface.json", "w") as f:
        json.dump(json_out, f, indent=2)
    print(f"Saved {SUB_DATA / 'ss12_interface.npz'} and .json in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
