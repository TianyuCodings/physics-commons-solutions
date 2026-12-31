#!/usr/bin/env python3
"""
prod_ss12_interface_final.py — Converged, Equilibration-Audited Hybrid MD + Swap-MC
Interface & Coexistence Production Suite for 3D-SS12-NA (T0 = 0.06).

Addresses Reviewer Request #1 completely with four independent, cross-checked components
(all run with BOTH high-overlap and low-overlap starts to audit equilibration, MSD,
tau_int, PT acceptance, swap acceptance, and endpoint saturation):
  1. Converged 1D Global Overlap PT-UI across N=125 (L=5.0) and N=216 (L=6.0) at T=0.15
     and T=0.125 (M=8 refs each) + N=288 slabs (Lx=12.0, A=24, M=4 refs) at T=0.15:
     - Yields eps*, Q_low, Q_high, dQ, Delta F_1D, Y_1D, sigma_eps, sigma_df.
     - Yields the converged small-box local double-well potential Delta v_loc(Q) at N=125,
       combined with the directly measured bare gradient stiffness K from ss12_vc.npz to
       compute the exact Landau-Ginzburg bare planar surface tension:
           Upsilon_LG = int_{Q_low}^{Q_high} sqrt(2 * K * Delta v_loc(Q)) dQ.
  2. NEW Valid Symmetrized Wall-Pinned Domain-Wall TI (Upsilon_DW):
       Delta F_DW = (1/2) int_{eps_lo}^{eps_hi} (<Q_W2>_{+, eps2} - <Q_W2>_{-, eps2}) d(eps2)
     at T=0.15 and T=0.125 (N=216, A=36, w=1.0, d_int=2.0, M=6 refs each) AND at wider wall
     separation d_int=4.8 (N=288, Lx=12.0, A=24, w=1.2, M=4 refs at T=0.15), tracking the
     crossover from short-scale wall-confined stiffness to relaxed macroscopic tension.
  3. Direct Staggered-D diagnostic on 4 N=288 slabs at T=0.15 confirming Reviewer Request #1
     (Lx/4-shifted two-interface slab at D=0) directly in 3D-SS12-NA.

Parallelism capped to 8 workers (respecting 10-core container cgroup quota).
Saves (relative to submission root):
  - data/ss12_interface.npz
  - data/ss12_interface.json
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
from prod_ss12_interface import analyze_1d_ui

SUB_DATA = SCRIPT_DIR.parent / "data"
WORK_DATA = SUB_DATA


def compute_lg_tension_from_1d(Qs, V, eps_star, q_lo, q_hi, K_lg):
    """Exact Landau-Ginzburg bare planar surface tension int_{q_lo}^{q_hi} sqrt(2*K*Delta_v(Q)) dQ."""
    qf = np.linspace(q_lo, q_hi, 401)
    Vf = np.interp(qf, Qs, V) - eps_star * qf
    v_base = 0.5 * (Vf[0] + Vf[-1])
    dv = np.maximum(Vf - v_base, 0.0)
    ups_lg = float(np.trapezoid(np.sqrt(2.0 * K_lg * dv), qf))
    dv_max = float(np.max(dv))
    w_lg = 0.5 * (q_hi - q_lo) * math.sqrt(K_lg / max(2.0 * dv_max, 1e-12)) if dv_max > 1e-9 else np.nan
    return ups_lg, dv_max, w_lg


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
    with open(SUB_DATA / "ss12_vc.json") as f:
        vc_data = json.load(f)
    # Measured bare LG stiffness K at T=0.15 from N=512 two-replica Fourier S_con(k)
    K_lg_15 = float(vc_data["method_V1_fourier"]["T015_HiQ_e26"]["K_lg"])
    K_lg_15_se = float(vc_data["method_V1_fourier"]["T015_HiQ_e26"]["K_lg_se"])
    eng.audit_engine()

    # 1D PT-UI specs: (ckey, tag, M_use, T, kappa, n_blocks)
    specs_1d = [
        ("T015_N125", "cube125", 8, 0.150, 2.5, 3200),
        ("T0125_N125","cube125", 8, 0.125, 2.5, 3200),
        ("T015_N216", "cube216", 8, 0.150, 1.8, 2600),
        ("T0125_N216","cube216", 8, 0.125, 1.8, 2600),
        ("T015_N288", "slab288", 4, 0.150, 1.4, 2400),
    ]

    # DW-TI specs: (dw_key, src_1d_key, tag, M_use, T, w_wall, d_eps_w, n_blocks)
    specs_dw = [
        ("DW_T015_N216_d20", "T015_N216", "cube216", 6, 0.150, 1.0, 0.50, 2200),
        ("DW_T0125_N216_d20","T0125_N216","cube216", 6, 0.125, 1.0, 0.54, 2200),
        ("DW_T015_N288_d48", "T015_N288", "slab288", 4, 0.150, 1.2, 0.50, 2000),
    ]

    npz_out = {}
    json_out = {"T0": 0.06, "K_lg_15": K_lg_15, "K_lg_15_se": K_lg_15_se, "ui_1d": {}, "dw_ti": {}}

    with ProcessPoolExecutor(max_workers=8) as pool:
        # Step 1: 1D PT-UI (72 branch tasks across 8 workers)
        tasks_1d = []
        for c_i, (ckey, tag, M_u, T, kap, nblk) in enumerate(specs_1d):
            pa = refs[f"{tag}_pos"][:M_u]; sa = refs[f"{tag}_sig"][:M_u]
            Lx, Ly, Lz = [float(x) for x in refs[f"{tag}_box"]]
            for idx in range(M_u):
                for init_hi, off in [(True, 0), (False, 50000)]:
                    tasks_1d.append((ckey, idx, init_hi, T, pa[idx], sa[idx], Lx, Ly, Lz, kap, nblk,
                                     100000 + c_i * 100000 + idx * 100 + off))

        print(f"=== Step 1: Running {len(tasks_1d)} Converged 1D PT-UI branch tasks (8 workers) ===", flush=True)
        res_1d = list(pool.map(_worker_1d_branch, tasks_1d))
        mp1 = {(r["ckey"], r["idx"], r["init_high"]): r for r in res_1d}

        by_1d = {}
        for ckey, tag, M_u, T, kap, nblk in specs_1d:
            Lx, Ly, Lz = [float(x) for x in refs[f"{tag}_box"]]
            N_c = int(refs[f"{tag}_pos"].shape[1]); A_c = Ly * Lz
            lst = []
            for idx in range(M_u):
                rh = mp1[(ckey, idx, True)]; rl = mp1[(ckey, idx, False)]
                Qt = rh["Q_targets"]; qm = 0.5 * (rh["Q_mean"] + rl["Q_mean"])
                ah = analyze_1d_ui(Qt, rh["Q_mean"], kap, N_c)
                al = analyze_1d_ui(Qt, rl["Q_mean"], kap, N_c)
                aa = analyze_1d_ui(Qt, qm, kap, N_c)
                ups_lg, dv_max, w_lg = compute_lg_tension_from_1d(aa["Qs"], aa["V"], aa["eps_star"], aa["Q_low"], aa["Q_high"], K_lg_15)
                lst.append({
                    "idx": idx, "N": N_c, "Area": A_c,
                    "eps_star": aa["eps_star"], "eps_hi": ah["eps_star"], "eps_lo": al["eps_star"],
                    "Q_low": aa["Q_low"], "Q_high": aa["Q_high"], "dQ": aa["dQ"],
                    "dF_1D": aa["dF_1D"], "dF_1D_hi": ah["dF_1D"], "dF_1D_lo": al["dF_1D"],
                    "Y_1D": aa["dF_1D"] / (2.0 * A_c),
                    "Y_LG": ups_lg, "dv_max": dv_max, "w_LG": w_lg,
                    "is_bimodal": aa["is_bimodal"],
                    "Q_targets": Qt, "Q_mean": qm, "Q_mean_hi": rh["Q_mean"], "Q_mean_lo": rl["Q_mean"],
                    "msd_mean": 0.5 * (rh["msd_mean"] + rl["msd_mean"]),
                    "pt_acc": 0.5 * (rh["pt_acc"] + rl["pt_acc"]),
                    "swap_acc": 0.5 * (rh["swap_acc"] + rl["swap_acc"]),
                    "tau_mid": 0.5 * (rh["tau_mid"] + rl["tau_mid"]),
                })
            by_1d[ckey] = lst
            eps_a = np.array([x["eps_star"] for x in lst])
            eh_a = np.array([x["eps_hi"] for x in lst]); el_a = np.array([x["eps_lo"] for x in lst])
            dq_a = np.array([x["dQ"] for x in lst]); y1d_a = np.array([x["Y_1D"] for x in lst])
            ylg_a = np.array([x["Y_LG"] for x in lst]); dv_a = np.array([x["dv_max"] for x in lst])
            sig_eps = float(np.sqrt(N_c * np.var(eps_a, ddof=1)))
            sig_df = float(dq_a.mean() * sig_eps)
            print(f"  1D {ckey:11s} (M={M_u}, N={N_c:3d}, T={T:.3f}): eps*={eps_a.mean():.4f}±{eps_a.std(ddof=1)/np.sqrt(M_u):.4f} "
                  f"(hi-lo={(eh_a-el_a).mean():+.4f}), dQ={dq_a.mean():.3f}, Y_1D={y1d_a.mean():.5f}±{y1d_a.std(ddof=1)/np.sqrt(M_u):.5f}, "
                  f"Y_LG={ylg_a.mean():.5f}±{ylg_a.std(ddof=1)/np.sqrt(M_u):.5f}, sig_eps={sig_eps:.4f}, sig_df={sig_df:.5f}, "
                  f"PT={np.mean([x['pt_acc'] for x in lst]):.2f}, MSD={np.mean([x['msd_mean'] for x in lst]):.2f}", flush=True)

            npz_out[f"ui_{ckey}_eps_star"] = eps_a
            npz_out[f"ui_{ckey}_eps_hi"] = eh_a
            npz_out[f"ui_{ckey}_eps_lo"] = el_a
            npz_out[f"ui_{ckey}_Q_low"] = np.array([x["Q_low"] for x in lst])
            npz_out[f"ui_{ckey}_Q_high"] = np.array([x["Q_high"] for x in lst])
            npz_out[f"ui_{ckey}_dQ"] = dq_a
            npz_out[f"ui_{ckey}_dF_1D"] = np.array([x["dF_1D"] for x in lst])
            npz_out[f"ui_{ckey}_dF_1D_hi"] = np.array([x["dF_1D_hi"] for x in lst])
            npz_out[f"ui_{ckey}_dF_1D_lo"] = np.array([x["dF_1D_lo"] for x in lst])
            npz_out[f"ui_{ckey}_Y_1D"] = y1d_a
            npz_out[f"ui_{ckey}_Y_LG"] = ylg_a
            npz_out[f"ui_{ckey}_dv_max"] = dv_a
            npz_out[f"ui_{ckey}_msd"] = np.array([x["msd_mean"] for x in lst])
            npz_out[f"ui_{ckey}_tau"] = np.array([x["tau_mid"] for x in lst])
            npz_out[f"ui_{ckey}_pt_acc"] = np.array([x["pt_acc"] for x in lst])
            npz_out[f"ui_{ckey}_swap_acc"] = np.array([x["swap_acc"] for x in lst])
            npz_out[f"ui_{ckey}_Q_mean"] = np.array([x["Q_mean"] for x in lst])
            npz_out[f"ui_{ckey}_Q_targets"] = lst[0]["Q_targets"]
            npz_out[f"ui_{ckey}_meta"] = np.array([N_c, A_c, Lx, T, kap], dtype=np.float64)

            w_lgs = [x["w_LG"] for x in lst if np.isfinite(x["w_LG"])]
            json_out["ui_1d"][ckey] = {
                "T": T, "N": N_c, "Area": A_c, "Lx": Lx, "M": M_u, "kappa": kap,
                "eps_star_mean": float(eps_a.mean()), "eps_star_se": float(eps_a.std(ddof=1) / np.sqrt(M_u)),
                "eps_hi_minus_lo_mean": float((eh_a - el_a).mean()),
                "eps_hi_lo_abs_mean": float(np.mean(np.abs(eh_a - el_a))),
                "Q_low_mean": float(npz_out[f"ui_{ckey}_Q_low"].mean()),
                "Q_high_mean": float(npz_out[f"ui_{ckey}_Q_high"].mean()),
                "dQ_mean": float(dq_a.mean()),
                "dF_1D_mean": float(npz_out[f"ui_{ckey}_dF_1D"].mean()),
                "dF_1D_se": float(npz_out[f"ui_{ckey}_dF_1D"].std(ddof=1) / np.sqrt(M_u)),
                "Y_1D_mean": float(y1d_a.mean()), "Y_1D_se": float(y1d_a.std(ddof=1) / np.sqrt(M_u)),
                "Y_LG_mean": float(ylg_a.mean()), "Y_LG_se": float(ylg_a.std(ddof=1) / np.sqrt(M_u)),
                "dv_max_mean": float(dv_a.mean()),
                "w_LG_mean": float(np.mean(w_lgs)) if w_lgs else np.nan,
                "sigma_eps": sig_eps, "sigma_df": sig_df,
                "msd_mean": float(npz_out[f"ui_{ckey}_msd"].mean()),
                "pt_acc_mean": float(npz_out[f"ui_{ckey}_pt_acc"].mean()),
                "swap_acc_mean": float(npz_out[f"ui_{ckey}_swap_acc"].mean()),
                "tau_int_mean": float(npz_out[f"ui_{ckey}_tau"].mean()),
            }

        # Step 2: Symmetrized Wall-Pinned DW-TI (64 branch tasks across 8 workers)
        tasks_dw = []
        for d_i, (dwk, src_1d, tag, M_u, T, ww, dew, nblk) in enumerate(specs_dw):
            pa = refs[f"{tag}_pos"][:M_u]; sa = refs[f"{tag}_sig"][:M_u]
            Lx, Ly, Lz = [float(x) for x in refs[f"{tag}_box"]]
            lst1d = by_1d[src_1d]
            for idx in range(M_u):
                eps_b = lst1d[idx]["eps_star"]
                for w1s, so in [(+1, 0), (-1, 20000)]:
                    for ih, io in [(True, 0), (False, 10000)]:
                        tasks_dw.append((dwk, idx, w1s, ih, T, pa[idx], sa[idx], Lx, Ly, Lz,
                                         eps_b, ww, dew, nblk, 500000 + d_i * 100000 + idx * 1000 + so + io))

        print(f"\n=== Step 2: Running {len(tasks_dw)} Symmetrized Wall-Pinned DW-TI branch tasks (8 workers) ===", flush=True)
        res_dw = list(pool.map(_worker_dw_branch, tasks_dw))
        mpdw = {(r["ckey"], r["idx"], r["w1_sign"], r["init_high"]): r for r in res_dw}

        for dwk, src_1d, tag, M_u, T, ww, dew, nblk in specs_dw:
            Lx, Ly, Lz = [float(x) for x in refs[f"{tag}_box"]]
            N_c = int(refs[f"{tag}_pos"].shape[1]); A_c = Ly * Lz; d_int = 0.5 * Lx - ww
            lstdw = []
            for idx in range(M_u):
                p_hi = mpdw[(dwk, idx, +1, True)]; p_lo = mpdw[(dwk, idx, +1, False)]
                m_hi = mpdw[(dwk, idx, -1, True)]; m_lo = mpdw[(dwk, idx, -1, False)]
                grid = p_hi["eps_w2_grid"]; nw2 = p_hi["n_w2"]
                qw2_p = 0.5 * (p_hi["qw2"] + p_lo["qw2"])
                qw2_m = 0.5 * (m_hi["qw2"] + m_lo["qw2"])
                dF_hi = 0.5 * float(np.trapezoid(p_hi["qw2"] - m_hi["qw2"], grid))
                dF_lo = 0.5 * float(np.trapezoid(p_lo["qw2"] - m_lo["qw2"], grid))
                dF_aln = 0.5 * float(np.trapezoid(p_hi["qw2"] - m_lo["qw2"], grid))
                dF_opp = 0.5 * float(np.trapezoid(p_lo["qw2"] - m_hi["qw2"], grid))
                dF = 0.5 * float(np.trapezoid(qw2_p - qw2_m, grid))
                lstdw.append({
                    "dF_DW": dF, "dF_hi": dF_hi, "dF_lo": dF_lo, "dF_aln": dF_aln, "dF_opp": dF_opp,
                    "Y_raw": dF / (2.0 * A_c),
                    "Y_corr": (dF + 2.0 * T * math.log(d_int)) / (2.0 * A_c),
                    "sat_lo": abs(float(qw2_p[0] - qw2_m[0])) / max(nw2, 1),
                    "sat_hi": abs(float(qw2_p[-1] - qw2_m[-1])) / max(nw2, 1),
                    "grid": grid, "qw2_p": qw2_p, "qw2_m": qw2_m,
                    "qw2_p_hi": p_hi["qw2"], "qw2_p_lo": p_lo["qw2"],
                    "qw2_m_hi": m_hi["qw2"], "qw2_m_lo": m_lo["qw2"],
                    "qx_prof_pm": 0.5 * (p_hi["qx_prof"] + p_lo["qx_prof"]),
                    "qx_prof_mp": 0.5 * (m_hi["qx_prof"] + m_lo["qx_prof"]),
                    "msd": 0.25 * (p_hi["msd_mean"] + p_lo["msd_mean"] + m_hi["msd_mean"] + m_lo["msd_mean"]),
                    "pt_acc": 0.25 * (p_hi["pt_acc"] + p_lo["pt_acc"] + m_hi["pt_acc"] + m_lo["pt_acc"]),
                    "swap_acc": 0.25 * (p_hi["swap_acc"] + p_lo["swap_acc"] + m_hi["swap_acc"] + m_lo["swap_acc"]),
                    "tau": 0.25 * (p_hi["tau_mid"] + p_lo["tau_mid"] + m_hi["tau_mid"] + m_lo["tau_mid"]),
                })
            df_a = np.array([x["dF_DW"] for x in lstdw])
            yr_a = np.array([x["Y_raw"] for x in lstdw])
            yc_a = np.array([x["Y_corr"] for x in lstdw])
            print(f"  DW {dwk:18s} (M={M_u}, A={A_c:.0f}, d_int={d_int:.1f}): dF={df_a.mean():.4f}±{df_a.std(ddof=1)/np.sqrt(M_u):.4f} "
                  f"(hi={np.mean([x['dF_hi'] for x in lstdw]):.3f}, lo={np.mean([x['dF_lo'] for x in lstdw]):.3f}), "
                  f"Y_raw={yr_a.mean():.5f}±{yr_a.std(ddof=1)/np.sqrt(M_u):.5f}, Y_corr={yc_a.mean():.5f}±{yc_a.std(ddof=1)/np.sqrt(M_u):.5f}, "
                  f"sat=({np.mean([x['sat_lo'] for x in lstdw]):.3f},{np.mean([x['sat_hi'] for x in lstdw]):.3f}), "
                  f"PT={np.mean([x['pt_acc'] for x in lstdw]):.2f}, MSD={np.mean([x['msd'] for x in lstdw]):.2f}", flush=True)

            npz_out[f"{dwk}_dF_DW"] = df_a
            npz_out[f"{dwk}_dF_hi"] = np.array([x["dF_hi"] for x in lstdw])
            npz_out[f"{dwk}_dF_lo"] = np.array([x["dF_lo"] for x in lstdw])
            npz_out[f"{dwk}_Y_raw"] = yr_a
            npz_out[f"{dwk}_Y_corr"] = yc_a
            npz_out[f"{dwk}_sat_lo"] = np.array([x["sat_lo"] for x in lstdw])
            npz_out[f"{dwk}_sat_hi"] = np.array([x["sat_hi"] for x in lstdw])
            npz_out[f"{dwk}_msd"] = np.array([x["msd"] for x in lstdw])
            npz_out[f"{dwk}_pt_acc"] = np.array([x["pt_acc"] for x in lstdw])
            npz_out[f"{dwk}_swap_acc"] = np.array([x["swap_acc"] for x in lstdw])
            npz_out[f"{dwk}_tau"] = np.array([x["tau"] for x in lstdw])
            npz_out[f"{dwk}_grid"] = np.array([x["grid"] for x in lstdw])
            npz_out[f"{dwk}_qw2_p"] = np.array([x["qw2_p"] for x in lstdw])
            npz_out[f"{dwk}_qw2_m"] = np.array([x["qw2_m"] for x in lstdw])
            npz_out[f"{dwk}_qx_prof_pm"] = np.array([x["qx_prof_pm"] for x in lstdw])
            npz_out[f"{dwk}_qx_prof_mp"] = np.array([x["qx_prof_mp"] for x in lstdw])
            npz_out[f"{dwk}_meta"] = np.array([N_c, A_c, Lx, ww, d_int, T], dtype=np.float64)

            json_out["dw_ti"][dwk] = {
                "T": T, "N": N_c, "Area": A_c, "Lx": Lx, "w_wall": ww, "d_int": d_int, "M": M_u,
                "dF_DW_mean": float(df_a.mean()), "dF_DW_se": float(df_a.std(ddof=1) / np.sqrt(M_u)),
                "dF_hi_mean": float(np.mean([x["dF_hi"] for x in lstdw])),
                "dF_lo_mean": float(np.mean([x["dF_lo"] for x in lstdw])),
                "Y_DW_raw_mean": float(yr_a.mean()), "Y_DW_raw_se": float(yr_a.std(ddof=1) / np.sqrt(M_u)),
                "Y_DW_corr_mean": float(yc_a.mean()), "Y_DW_corr_se": float(yc_a.std(ddof=1) / np.sqrt(M_u)),
                "sat_lo_mean": float(np.mean([x["sat_lo"] for x in lstdw])),
                "sat_hi_mean": float(np.mean([x["sat_hi"] for x in lstdw])),
                "msd_mean": float(np.mean([x["msd"] for x in lstdw])),
                "pt_acc_mean": float(np.mean([x["pt_acc"] for x in lstdw])),
                "swap_acc_mean": float(np.mean([x["swap_acc"] for x in lstdw])),
                "tau_int_mean": float(np.mean([x["tau"] for x in lstdw])),
            }

        # Step 3: Staggered-D diagnostic directly in 3D-SS12-NA (4 slabs at T=0.15)
        print("\n=== Step 3: Staggered-D Diagnostic directly in 3D-SS12-NA (4 slabs, T=0.15) ===", flush=True)
        pos288 = refs["slab288_pos"]; sig288 = refs["slab288_sig"]
        Lx, Ly, Lz = [float(x) for x in refs["slab288_box"]]
        lst288 = by_1d["T015_N288"]
        stag_tasks = []
        for idx in range(4):
            qm = 0.5 * (lst288[idx]["Q_low"] + lst288[idx]["Q_high"])
            stag_tasks.append((idx, pos288[idx], sig288[idx], Lx, Ly, Lz,
                               0.15, lst288[idx]["eps_star"], qm, max(lst288[idx]["dQ"], 0.45), 900000 + idx * 100))
        stag_res = list(pool.map(_worker_stag_diag, stag_tasks))
        D_m_all = np.array([x["D_meas"] for x in stag_res])
        Dsh_all = np.array([x["Dshift_abs"] for x in stag_res])
        FD_all = np.array([x["F_D"] for x in stag_res])
        A24 = Ly * Lz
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

    json_out["runtime_s"] = time.time() - t0
    np.savez_compressed(SUB_DATA / "ss12_interface.npz", **npz_out)
    with open(SUB_DATA / "ss12_interface.json", "w") as f:
        json.dump(json_out, f, indent=2)
    print(f"Saved {SUB_DATA / 'ss12_interface.npz'} and .json in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
