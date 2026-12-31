#!/usr/bin/env python3
"""
Deterministic production simulation runner for Physics Commons problem PC-008759:
  "Height fluctuation laws in two-dimensional strong-coupling KPZ growth"

Dependencies: Python 3 standard library + numpy + scipy ONLY (NO numba, NO network).
Generates all reproducible per-run JSON outputs and raw MCMC sample archives under `outputs/`:
  - Stage 0: `outputs/stage0_1d_validation.json` + `outputs/stage0_1d_samples.npz`
             (1+1)D Gaussian bond DPRM PT-pCN + BFGS-MBAR validation vs exact TW-GOE/GUE.
  - Stage 1: `outputs/stage1_bulk_table1.json`
             Exact Theorem 1 pointwise dominance + 5-model (2+1)D bulk scaling (Table 1).
  - Stage 2: `outputs/stage2_prod_<run_id>.json` + `outputs/stage2_samples_<run_id>.npz`
             + `outputs/stage2_summary.json`
             All seven (2+1)D production PT-MBAR runs across 4 models, 3 sizes, 2 widths.

Usage:
  python3 run_production.py --all --workers 32
  python3 run_production.py --stage 0
  python3 run_production.py --stage 1 --workers 32
  python3 run_production.py --stage 2 --workers 24
"""
import argparse
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

# Prevent nested BLAS oversubscription inside worker processes
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
import kpz_core as kc  # noqa: E402

OUT_DIR = BASE_DIR / "outputs"


# ==============================================================================
# STAGE 0: (1+1)D GAUSSIAN BOND DPRM VALIDATION
# ==============================================================================
def _bulk_1d_bond_v_inf(seed=10001):
    """Estimate v_inf, a_g, b_g, sigma_flat(L=128) for (1+1)D alternating Gaussian bond DPRM."""
    rng = np.random.default_rng(seed)
    rows_A, rows_y, rows_w = [], [], []
    per_L = []
    for L, M, N in [(32, 64, 4000), (64, 96, 3000), (128, 128, 2500), (256, 192, 1600)]:
        c = M // 2
        cf = np.zeros((N, M), dtype=np.float64)
        cc = np.full((N, M), kc.NEG, dtype=np.float64)
        cc[:, c] = 0.0
        for t in range(L):
            sh = 1 if (t & 1) == 0 else -1
            e = rng.standard_normal((N, M, 2))
            cf = np.maximum(cf + e[:, :, 0], np.roll(cf, sh, axis=1) + e[:, :, 1])
            cc = np.maximum(cc + e[:, :, 0], np.roll(cc, sh, axis=1) + e[:, :, 1])
        mf_r = cf.mean(axis=1)
        hc = cc[:, c]
        vf = float(cf.var())
        vc = float(hc.var())
        rec = {
            "L": L, "M": M, "N": N,
            "flat_mean": float(mf_r.mean()), "flat_mean_se": float(mf_r.std(ddof=1) / math.sqrt(N)),
            "flat_var": vf, "flat_std": math.sqrt(vf),
            "curv_mean": float(hc.mean()), "curv_mean_se": float(hc.std(ddof=1) / math.sqrt(N)),
            "curv_var": vc, "curv_std": math.sqrt(vc),
            "vr_curv": vc / vf,
        }
        per_L.append(rec)
        for gi, (m, se) in enumerate([(rec["flat_mean"], rec["flat_mean_se"]), (rec["curv_mean"], rec["curv_mean_se"])]):
            row = np.zeros(5)
            row[0] = 1.0
            row[1 + gi] = L ** (kc.BETA_1D - 1.0)
            row[3 + gi] = L ** (-1.0)
            rows_A.append(row)
            rows_y.append(m / L)
            rows_w.append(1.0 / (se / L))

    Aw = np.array(rows_A) * np.array(rows_w)[:, None]
    yw = np.array(rows_y) * np.array(rows_w)
    coef = np.linalg.lstsq(Aw, yw, rcond=None)[0]
    resid = yw - Aw @ coef
    chi2_red = float(np.sum(resid ** 2) / max(len(yw) - 5, 1))
    cov = np.linalg.inv(Aw.T @ Aw) * max(1.0, chi2_red)
    se = np.sqrt(np.diag(cov))
    sig128 = [r["flat_std"] for r in per_L if r["L"] == 128][0]
    return {
        "seed": seed,
        "per_L": per_L,
        "v_inf": float(coef[0]), "v_inf_se": float(se[0]),
        "a_g": {"flat": float(coef[1]), "curv": float(coef[2])},
        "b_g": {"flat": float(coef[3]), "curv": float(coef[4])},
        "sigma_flat_128": float(sig128),
        "chi2_red": chi2_red,
    }


def _stage0_pt_worker(args):
    geom, gname, L, M, thetas, n_tune, n_burn, n_meas, seed = args
    smp, diag = kc.run_pt_1d_bond(L, M, thetas, geom, n_tune=n_tune, n_burn=n_burn, n_meas=n_meas, seed=seed)
    return gname, smp, diag


def run_stage0(workers=2):
    t0 = time.time()
    print("=" * 78)
    print("STAGE 0: (1+1)D Gaussian Bond DPRM Validation vs Exact TW-GOE & TW-GUE")
    print("=" * 78)
    tw = kc.run_part1_tw_benchmark(verbose=True)
    bulk1d = _bulk_1d_bond_v_inf(seed=10001)
    L, M = 128, 128
    sig_f = bulk1d["sigma_flat_128"]
    print(f"  1D bulk bond DPRM: v_inf={bulk1d['v_inf']:.6f}({bulk1d['v_inf_se']:.6f}), "
          f"sigma_flat(128)={sig_f:.4f}, b_flat={bulk1d['b_g']['flat']:+.3f}, b_curv={bulk1d['b_g']['curv']:+.3f}")

    # 20-replica theta ladders in common-Gamma units s = theta * sigma_flat(128)
    # 12 negative replicas (left tail down to -ln P ~ 80), 0.0, 7 positive replicas (right tail down to -ln P ~ 40)
    s_neg_flat = -np.array([24.0, 20.5, 17.3, 14.4, 11.8, 9.5, 7.5, 5.7, 4.2, 2.9, 1.8, 0.85])
    s_pos_flat = np.array([0.55, 1.15, 1.80, 2.48, 3.18, 3.85, 4.45])
    s_neg_curv = -np.array([19.5, 16.6, 14.0, 11.6, 9.5, 7.6, 5.9, 4.5, 3.3, 2.25, 1.35, 0.65])
    s_pos_curv = np.array([0.60, 1.25, 1.95, 2.68, 3.42, 4.12, 4.75])

    thetas_map = {
        "flat": np.concatenate([s_neg_flat, [0.0], s_pos_flat]) / sig_f,
        "curv": np.concatenate([s_neg_curv, [0.0], s_pos_curv]) / sig_f,
    }
    seeds = {"flat": 11000, "curv": 11002}
    n_tune, n_burn, n_meas = 100, 200, 1400

    jobs = [
        (0, "flat", L, M, thetas_map["flat"], n_tune, n_burn, n_meas, seeds["flat"]),
        (2, "curv", L, M, thetas_map["curv"], n_tune, n_burn, n_meas, seeds["curv"]),
    ]
    samples_map = {}
    diag_map = {}
    if workers >= 2:
        with ProcessPoolExecutor(max_workers=2) as ex:
            for gname, smp, diag in ex.map(_stage0_pt_worker, jobs):
                samples_map[gname] = smp
                diag_map[gname] = diag
    else:
        for j in jobs:
            gname, smp, diag = _stage0_pt_worker(j)
            samples_map[gname] = smp
            diag_map[gname] = diag

    analysis = kc.analyze_pt_run_from_samples(
        samples_map=samples_map,
        thetas_map=thetas_map,
        L=L,
        v_inf=bulk1d["v_inf"],
        b_g=bulk1d["b_g"],
        beta=kc.BETA_1D,
        eta_p_th=kc.ETA_P_1D,
        eta_m_th=kc.ETA_M_1D,
        fit_windows=kc.DEFAULT_FIT_WINDOWS_1D,
        v_inf_se=bulk1d["v_inf_se"],
        w_eval_target=10.0,
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        OUT_DIR / "stage0_1d_samples.npz",
        flat_samples=samples_map["flat"],
        curv_samples=samples_map["curv"],
        flat_thetas=thetas_map["flat"],
        curv_thetas=thetas_map["curv"],
    )
    payload = {
        "model": "1d_gauss_bond",
        "L": L, "M": M, "K": len(thetas_map["flat"]),
        "n_tune": n_tune, "n_burn": n_burn, "n_meas": n_meas,
        "seeds": seeds,
        "fit_windows": kc.DEFAULT_FIT_WINDOWS_1D,
        "thetas": {k: v.tolist() for k, v in thetas_map.items()},
        "tw_exact_benchmark": tw,
        "bulk_1d": bulk1d,
        "diagnostics": diag_map,
        "analysis": analysis,
        "runtime_total_s": float(time.time() - t0),
    }
    with open(OUT_DIR / "stage0_1d_validation.json", "w") as f:
        json.dump(payload, f, indent=2)

    for mode in ("raw", "shift_corr"):
        tr = analysis[mode]["tails"]
        cg = analysis[mode]["cgf"]
        gf, gc = tr["geoms"]["flat"], tr["geoms"]["curv"]
        rt = tr["ratios"]
        print(f"  1D [{mode:10s}]: eta_+={gf['eta_p_free']:.3f}/{gc['eta_p_free']:.3f} (exact 1.500), "
              f"c_+^c/f={rt['c_p_curv_over_flat']:.4f}({rt['c_p_curv_over_flat_se']:.4f}) | "
              f"eta_-={gf['eta_m_free']:.3f}/{gc['eta_m_free']:.3f} (exact 3.000), "
              f"c_-^c/f={rt['c_m_curv_over_flat']:.4f}({rt['c_m_curv_over_flat_se']:.4f}) | "
              f"R_CGF({cg['w_ref']:.1f})={cg['R_CGF_ref']:.4f}, viol=({cg['left_violations']},{cg['right_violations']})")
    print(f"  [DONE] Stage 0 saved to outputs/stage0_1d_validation.json ({time.time()-t0:.1f}s)\n")
    return payload


# ==============================================================================
# STAGE 1: TABLE 1 (5-MODEL (2+1)D BULK SCALING + EXACT THEOREM 1 CHECK)
# ==============================================================================
STAGE1_MODELS = [
    {
        "id": "softplus5_T0", "label": "Softplus5 (T=0)", "model": "softplus5", "T": 0.0,
        "seed_base": 21000,
        "schedule": [
            (16, 32, 6000, 200), (24, 36, 6000, 200), (32, 40, 6000, 200),
            (48, 48, 4000, 200), (64, 56, 3000, 150), (96, 64, 2000, 100), (128, 72, 1600, 80),
        ],
    },
    {
        "id": "softplus5_SHE_T025", "label": "Softplus5 SHE (T=0.25)", "model": "softplus5", "T": 0.25,
        "seed_base": 22000,
        "schedule": [
            (16, 32, 4000, 200), (24, 36, 4000, 200), (32, 40, 4000, 200),
            (48, 48, 3000, 150), (64, 56, 2000, 100),
        ],
    },
    {
        "id": "moore9_T0", "label": "Moore9 Gauss (T=0)", "model": "moore9", "T": 0.0,
        "seed_base": 23000,
        "schedule": [
            (16, 32, 6000, 200), (24, 36, 6000, 200), (32, 40, 6000, 200),
            (48, 48, 4000, 200), (64, 56, 3000, 150), (96, 64, 2000, 100),
        ],
    },
    {
        "id": "bcc_bond_T0", "label": "BCC Gauss bond (T=0)", "model": "bcc_bond", "T": 0.0,
        "seed_base": 24000,
        "schedule": [
            (16, 32, 6000, 200), (24, 36, 6000, 200), (32, 40, 6000, 200),
            (48, 48, 4000, 200), (64, 56, 3000, 150), (96, 64, 2000, 100),
        ],
    },
    {
        "id": "bcc_bond_SHE_T030", "label": "BCC SHE bond (T=0.30)", "model": "bcc_bond", "T": 0.30,
        "seed_base": 25000,
        "schedule": [
            (16, 32, 4000, 200), (24, 36, 4000, 200), (32, 40, 4000, 200),
            (48, 48, 3000, 150), (64, 56, 2000, 100),
        ],
    },
]


def _stage1_chunk_worker(args):
    mid, model, T, L, M, B, chunk_seed, h_ref_est = args
    h_ref, mf, my, mc = kc.run_bulk_chunk(model, T, L, M, B, chunk_seed, h_ref_est=h_ref_est)
    return mid, L, chunk_seed, h_ref, mf, my, mc


def run_stage1(workers=32):
    t0 = time.time()
    print("=" * 78)
    print(f"STAGE 1: Theorem 1 Verification & 5-Model (2+1)D Bulk Table 1 (workers={workers})")
    print("=" * 78)

    # 1a. Exact Theorem 1 pointwise dominance across all 5 models (L=16, M=20, B=200)
    thm1_results = []
    for cfg in STAGE1_MODELS:
        gaps, mid_err = kc.test_theorem1_vectorized(cfg["model"], cfg["T"], L=16, M=20, B=200, seed=cfg["seed_base"] + 999)
        tol = 0.0 if cfg["T"] > 0.0 else -1e-11
        assert all(g >= tol for g in gaps) and mid_err < 1e-12
        thm1_results.append({
            "id": cfg["id"], "label": cfg["label"], "L": 16, "M": 20, "B": 200,
            "seed": cfg["seed_base"] + 999,
            "min_gaps": list(gaps), "site_mid_fac_err": mid_err,
        })
        print(f"  Thm1 {cfg['label']:24s}: min_gaps=({gaps[0]:+.2e}, {gaps[1]:+.2e}, {gaps[2]:+.2e}, {gaps[3]:+.2e}) mid={mid_err:.1e}")

    # 1b. Quick h_ref_est per (model, L) from 1 tiny pilot so all parallel chunks share identical h_ref
    jobs = []
    chunk_meta = {}
    for cfg in STAGE1_MODELS:
        mid = cfg["id"]
        for li, (L, M, N_tot, B) in enumerate(cfg["schedule"]):
            assert N_tot % B == 0
            n_chunks = N_tot // B
            # Deterministic pilot estimate for h_ref (exact average independent of h_ref, just prevents float cancellation)
            h_ref_est, _, _, _ = kc.run_bulk_chunk(cfg["model"], cfg["T"], L, min(M, 24), 4, seed=cfg["seed_base"] + 500 + li)
            chunk_meta[(mid, L)] = {
                "M": M, "N_real": N_tot, "chunk_size": B, "n_chunks": n_chunks,
                "seed_first": cfg["seed_base"] + li * 100,
                "h_ref": float(h_ref_est),
                "boot_seed": cfg["seed_base"] + 800 + li,
            }
            for ci in range(n_chunks):
                cseed = cfg["seed_base"] + li * 100 + ci
                jobs.append((mid, cfg["model"], cfg["T"], L, M, B, cseed, float(h_ref_est)))

    print(f"  Dispatching {len(jobs)} vectorized bulk chunks across {workers} workers...")
    collected = {}
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for mid, L, cseed, h_ref, mf, my, mc in ex.map(_stage1_chunk_worker, jobs):
            collected.setdefault((mid, L), []).append((cseed, mf, my, mc))

    models_out = {}
    for cfg in STAGE1_MODELS:
        mid = cfg["id"]
        per_L_list = []
        for (L, M, N_tot, B) in cfg["schedule"]:
            chunks = sorted(collected[(mid, L)], key=lambda x: x[0])
            mf = np.concatenate([x[1] for x in chunks], axis=0)
            my = np.concatenate([x[2] for x in chunks], axis=0)
            mc = np.concatenate([x[3] for x in chunks], axis=0)
            meta = chunk_meta[(mid, L)]
            st = kc.summarize_bulk_realizations(mf, my, mc, meta["h_ref"], n_boot=400, boot_seed=meta["boot_seed"])
            st.update({
                "L": L, "M": M, "chunk_size": B, "n_chunks": meta["n_chunks"],
                "seed_first": meta["seed_first"], "seed_last": meta["seed_first"] + meta["n_chunks"] - 1,
                "boot_seed": meta["boot_seed"],
            })
            per_L_list.append(st)

        fit = kc.fit_stage1_model(per_L_list, beta=kc.BETA_2D, L_min_avg=32)
        # Also record sensitivity to beta in [0.2398, 0.2414]
        fit_b_lo = kc.fit_stage1_model(per_L_list, beta=0.2398, L_min_avg=32)
        fit_b_hi = kc.fit_stage1_model(per_L_list, beta=0.2414, L_min_avg=32)
        fit["beta_sensitivity"] = {
            "beta_0.2398": {"v_inf": fit_b_lo["v_inf"], "a_cyl_f": fit_b_lo["a_cyl_over_a_flat"], "a_curv_f": fit_b_lo["a_curv_over_a_flat"]},
            "beta_0.2414": {"v_inf": fit_b_hi["v_inf"], "a_cyl_f": fit_b_hi["a_cyl_over_a_flat"], "a_curv_f": fit_b_hi["a_curv_over_a_flat"]},
        }
        models_out[mid] = {
            "id": mid, "label": cfg["label"], "model": cfg["model"], "T": cfg["T"],
            "per_L": per_L_list, "fit": fit,
        }
        fc = fit["cumulants_Lge32"]["flat"]
        print(f"  {cfg['label']:24s}: v_inf={fit['v_inf']:.5f}({fit['v_inf_se']:.5f}) | "
              f"vr_y={fit['vr_cyl']:.4f}({fit['vr_cyl_se']:.4f}), vr_c={fit['vr_curv']:.4f}({fit['vr_curv_se']:.4f}) | "
              f"a_y/f={fit['a_cyl_over_a_flat']:.3f}, a_c/f={fit['a_curv_over_a_flat']:.3f} | "
              f"R=({fit['R_g']['flat']:.2f},{fit['R_g']['cyl']:.2f},{fit['R_g']['curv']:.2f}) | "
              f"flat(S={fc['S']:.3f},K={fc['K']:.3f},C5={fc['C5']:.3f},C6={fc['C6']:.2f})")

    # 5-model summary (mean +/- sample SD across the 5 models)
    def agg5(fn):
        arr = np.array([fn(models_out[c["id"]]["fit"]) for c in STAGE1_MODELS], dtype=float)
        return {"mean": float(arr.mean()), "sd": float(arr.std(ddof=1)), "min": float(arr.min()), "max": float(arr.max())}

    summary5 = {
        "vr_cyl": agg5(lambda f: f["vr_cyl"]),
        "vr_curv": agg5(lambda f: f["vr_curv"]),
        "a_cyl_over_a_flat": agg5(lambda f: f["a_cyl_over_a_flat"]),
        "a_curv_over_a_flat": agg5(lambda f: f["a_curv_over_a_flat"]),
        "R_flat": agg5(lambda f: f["R_g"]["flat"]),
        "R_cyl": agg5(lambda f: f["R_g"]["cyl"]),
        "R_curv": agg5(lambda f: f["R_g"]["curv"]),
        "cumulants": {
            g: {ck: agg5(lambda f, _g=g, _ck=ck: f["cumulants_Lge32"][_g][_ck]) for ck in ("S", "K", "C5", "C6")}
            for g in ("flat", "cyl", "curv")
        },
    }
    print(f"  5-Model Summary: vr_cyl={summary5['vr_cyl']['mean']:.3f}+/-{summary5['vr_cyl']['sd']:.3f}, "
          f"vr_curv={summary5['vr_curv']['mean']:.3f}+/-{summary5['vr_curv']['sd']:.3f}, "
          f"a_cyl/f={summary5['a_cyl_over_a_flat']['mean']:.3f}+/-{summary5['a_cyl_over_a_flat']['sd']:.3f}, "
          f"a_curv/f={summary5['a_curv_over_a_flat']['mean']:.3f}+/-{summary5['a_curv_over_a_flat']['sd']:.3f}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "beta_fit": kc.BETA_2D,
        "L_min_avg": 32,
        "n_boot": 400,
        "theorem1_pointwise": thm1_results,
        "models": models_out,
        "five_model_summary": summary5,
        "runtime_total_s": float(time.time() - t0),
    }
    with open(OUT_DIR / "stage1_bulk_table1.json", "w") as f:
        json.dump(payload, f, indent=2)
    print(f"  [DONE] Stage 1 saved to outputs/stage1_bulk_table1.json ({time.time()-t0:.1f}s)\n")
    return payload


# ==============================================================================
# STAGE 2: SEVEN (2+1)D PRODUCTION PT-MBAR RUNS
# ==============================================================================
STAGE2_RUNS = [
    {"run_id": "softplus5_T0_L32_M40",       "stage1_id": "softplus5_T0",       "model": "softplus5", "T": 0.0,  "L": 32, "M": 40, "n_tune": 120, "n_burn": 220, "n_meas": 1600, "seed_base": 31000, "bottleneck_free": True},
    {"run_id": "softplus5_T0_L48_M48",       "stage1_id": "softplus5_T0",       "model": "softplus5", "T": 0.0,  "L": 48, "M": 48, "n_tune": 120, "n_burn": 220, "n_meas": 1600, "seed_base": 32000, "bottleneck_free": True},
    {"run_id": "softplus5_T0_L48_M64",       "stage1_id": "softplus5_T0",       "model": "softplus5", "T": 0.0,  "L": 48, "M": 64, "n_tune": 120, "n_burn": 220, "n_meas": 1600, "seed_base": 33000, "bottleneck_free": True},
    {"run_id": "softplus5_T0_L64_M56",       "stage1_id": "softplus5_T0",       "model": "softplus5", "T": 0.0,  "L": 64, "M": 56, "n_tune": 120, "n_burn": 220, "n_meas": 1600, "seed_base": 34000, "bottleneck_free": True},
    {"run_id": "softplus5_SHE_T025_L48_M48", "stage1_id": "softplus5_SHE_T025", "model": "softplus5", "T": 0.25, "L": 48, "M": 48, "n_tune": 120, "n_burn": 220, "n_meas": 1600, "seed_base": 35000, "bottleneck_free": True},
    {"run_id": "moore9_T0_L48_M48",          "stage1_id": "moore9_T0",          "model": "moore9",    "T": 0.0,  "L": 48, "M": 48, "n_tune": 120, "n_burn": 220, "n_meas": 1600, "seed_base": 36000, "bottleneck_free": False},
    {"run_id": "bcc_bond_T0_L32_M40",        "stage1_id": "bcc_bond_T0",        "model": "bcc_bond",  "T": 0.0,  "L": 32, "M": 40, "n_tune": 120, "n_burn": 220, "n_meas": 1600, "seed_base": 37000, "bottleneck_free": False},
]


def build_stage2_thetas(model, sig_flat):
    """
    20-replica common-Gamma theta ladders (12 negative, 0.0, 7 positive) tailored so every
    geometry (flat, cyl, curv) cleanly populates both left (-ln P in [10, 65]) and right
    (u in [2.2, 14], -ln P in [4, 38]) windows with high PT swap overlap (med_swap ~ 0.50-0.65).
    """
    if model == "softplus5":
        s_neg = {
            "flat": -np.array([28.5, 24.0, 19.9, 16.3, 13.1, 10.4, 8.0, 6.1, 4.4, 3.0, 1.85, 0.85]),
            "cyl":  -np.array([23.0, 19.4, 16.1, 13.2, 10.6, 8.4,  6.5, 4.9, 3.6, 2.45, 1.50, 0.70]),
            "curv": -np.array([17.5, 14.8, 12.3, 10.1, 8.1,  6.4,  5.0, 3.8, 2.75, 1.85, 1.15, 0.55]),
        }
        s_pos = {
            "flat": np.array([0.44, 0.90, 1.38, 1.86, 2.34, 2.78, 3.16]),
            "cyl":  np.array([0.45, 0.92, 1.40, 1.88, 2.36, 2.82, 3.22]),
            "curv": np.array([0.48, 0.98, 1.48, 1.98, 2.48, 2.94, 3.36]),
        }
    elif model == "moore9":
        s_neg = {
            "flat": -np.array([21.5, 18.2, 15.2, 12.6, 10.3, 8.3, 6.5, 5.0, 3.65, 2.55, 1.55, 0.75]),
            "cyl":  -np.array([18.0, 15.2, 12.7, 10.5, 8.6,  6.9, 5.4, 4.1, 3.00, 2.10, 1.30, 0.60]),
            "curv": -np.array([14.0, 11.9, 9.9,  8.2,  6.7,  5.3, 4.15, 3.15, 2.30, 1.60, 0.95, 0.45]),
        }
        s_pos = {
            "flat": np.array([0.44, 0.90, 1.38, 1.86, 2.34, 2.78, 3.16]),
            "cyl":  np.array([0.46, 0.94, 1.42, 1.90, 2.38, 2.84, 3.24]),
            "curv": np.array([0.48, 0.98, 1.48, 1.98, 2.48, 2.94, 3.38]),
        }
    else:  # bcc_bond
        s_neg = {
            "flat": -np.array([16.0, 13.6, 11.4, 9.5, 7.8, 6.3, 5.0, 3.85, 2.85, 2.00, 1.25, 0.60]),
            "cyl":  -np.array([13.5, 11.5, 9.6,  8.0, 6.6, 5.3, 4.2, 3.25, 2.40, 1.65, 1.05, 0.50]),
            "curv": -np.array([11.0, 9.4,  7.9,  6.5, 5.3, 4.25, 3.35, 2.55, 1.85, 1.30, 0.80, 0.40]),
        }
        s_pos = {
            "flat": np.array([0.42, 0.86, 1.32, 1.78, 2.24, 2.68, 3.08]),
            "cyl":  np.array([0.45, 0.92, 1.40, 1.88, 2.36, 2.82, 3.25]),
            "curv": np.array([0.48, 0.98, 1.48, 1.98, 2.48, 2.94, 3.38]),
        }
    return {g: np.concatenate([s_neg[g], [0.0], s_pos[g]]) / sig_flat for g in ("flat", "cyl", "curv")}


def _stage2_chain_worker(args):
    run_id, model, T, L, M, geom, gname, thetas, n_tune, n_burn, n_meas, seed = args
    smp, diag, inst = kc.run_pt_2d(model, T, L, M, thetas, geom, n_tune=n_tune, n_burn=n_burn, n_meas=n_meas, seed=seed)
    return run_id, gname, smp, diag, inst


def run_stage2(workers=21, only_runs=None):
    t0 = time.time()
    stage1_path = OUT_DIR / "stage1_bulk_table1.json"
    if not stage1_path.exists():
        raise RuntimeError("Stage 1 output not found; run `--stage 1` first.")
    with open(stage1_path) as f:
        stage1 = json.load(f)

    runs_to_do = [r for r in STAGE2_RUNS if (only_runs is None or r["run_id"] in only_runs)]
    print("=" * 78)
    print(f"STAGE 2: {len(runs_to_do)} Production (2+1)D PT-MBAR Runs (workers={workers})")
    print("=" * 78)

    # Prepare all (run_id, geom) jobs simultaneously for maximum parallel efficiency
    jobs = []
    run_configs = {}
    for cfg in runs_to_do:
        rid = cfg["run_id"]
        s1_mod = stage1["models"][cfg["stage1_id"]]
        fit = s1_mod["fit"]
        # Get sigma_flat(L) directly from Stage 1's matching L!
        L_rec = [r for r in s1_mod["per_L"] if r["L"] == cfg["L"]][0]
        sig_flat = math.sqrt(L_rec["flat"]["var"])
        thetas_map = build_stage2_thetas(cfg["model"], sig_flat)
        seeds = {"flat": cfg["seed_base"] + 0, "cyl": cfg["seed_base"] + 1, "curv": cfg["seed_base"] + 2}
        run_configs[rid] = {
            **cfg,
            "v_inf": fit["v_inf"],
            "v_inf_se": fit["v_inf_se"],
            "b_g": fit["b_g"],
            "stage1_sigma_flat_L": sig_flat,
            "thetas_map": thetas_map,
            "seeds": seeds,
        }
        for geom, gname in ((0, "flat"), (1, "cyl"), (2, "curv")):
            jobs.append((
                rid, cfg["model"], cfg["T"], cfg["L"], cfg["M"], geom, gname,
                thetas_map[gname], cfg["n_tune"], cfg["n_burn"], cfg["n_meas"], seeds[gname],
            ))

    print(f"  Dispatching {len(jobs)} independent (run, geometry) PT-pCN chains across {workers} workers...")
    results_by_run = {}
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for rid, gname, smp, diag, inst in ex.map(_stage2_chain_worker, jobs):
            results_by_run.setdefault(rid, {})[gname] = (smp, diag, inst)
            print(f"    [chain done] {rid:28s} {gname:4s} | {diag['runtime_s']:6.1f}s | "
                  f"med_swap={diag['median_swap_rate']:.3f} (min={diag['min_swap_rate']:.3f}) | "
                  f"drift={diag['end_drift_err']:.1e}", flush=True)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    all_payloads = {}
    for cfg in runs_to_do:
        rid = cfg["run_id"]
        rc = run_configs[rid]
        samples_map = {g: results_by_run[rid][g][0] for g in ("flat", "cyl", "curv")}
        diag_map = {g: results_by_run[rid][g][1] for g in ("flat", "cyl", "curv")}
        inst_map = {g: results_by_run[rid][g][2] for g in ("flat", "cyl", "curv")}

        analysis = kc.analyze_pt_run_from_samples(
            samples_map=samples_map,
            thetas_map=rc["thetas_map"],
            L=rc["L"],
            v_inf=rc["v_inf"],
            b_g=rc["b_g"],
            beta=kc.BETA_2D,
            eta_p_th=kc.ETA_P_2D,
            eta_m_th=kc.ETA_M_2D,
            fit_windows=kc.DEFAULT_FIT_WINDOWS_2D,
            v_inf_se=rc["v_inf_se"],
            w_eval_target=10.0,
        )

        # Save raw MCMC samples for complete downstream reproducibility
        np.savez_compressed(
            OUT_DIR / f"stage2_samples_{rid}.npz",
            flat_samples=samples_map["flat"],
            cyl_samples=samples_map["cyl"],
            curv_samples=samples_map["curv"],
            flat_thetas=rc["thetas_map"]["flat"],
            cyl_thetas=rc["thetas_map"]["cyl"],
            curv_thetas=rc["thetas_map"]["curv"],
        )

        payload = {
            "run_id": rid,
            "stage1_id": rc["stage1_id"],
            "model": rc["model"],
            "T": rc["T"],
            "L": rc["L"],
            "M": rc["M"],
            "K": len(rc["thetas_map"]["flat"]),
            "bottleneck_free": rc["bottleneck_free"],
            "n_tune": rc["n_tune"],
            "n_burn": rc["n_burn"],
            "n_meas": rc["n_meas"],
            "seeds": rc["seeds"],
            "v_inf": rc["v_inf"],
            "v_inf_se": rc["v_inf_se"],
            "b_g": rc["b_g"],
            "stage1_sigma_flat_L": rc["stage1_sigma_flat_L"],
            "fit_windows": kc.DEFAULT_FIT_WINDOWS_2D,
            "thetas": {g: rc["thetas_map"][g].tolist() for g in ("flat", "cyl", "curv")},
            "diagnostics": diag_map,
            "instanton": inst_map,
            "analysis": analysis,
        }
        with open(OUT_DIR / f"stage2_prod_{rid}.json", "w") as f:
            json.dump(payload, f, indent=2)
        all_payloads[rid] = payload

        for mode in ("raw", "shift_corr"):
            tr = analysis[mode]["tails"]
            cg = analysis[mode]["cgf"]
            gs = tr["geoms"]
            rt = tr["ratios"]
            print(f"  {rid:28s} [{mode:10s}]: "
                  f"eta_+={gs['flat']['eta_p_free']:.2f}/{gs['cyl']['eta_p_free']:.2f}/{gs['curv']['eta_p_free']:.2f} "
                  f"c+^c/f={rt['c_p_curv_over_flat']:.3f}({rt['c_p_curv_over_flat_se']:.3f}) | "
                  f"eta_-={gs['flat']['eta_m_free']:.2f}/{gs['cyl']['eta_m_free']:.2f}/{gs['curv']['eta_m_free']:.2f} "
                  f"c-^c/f={rt['c_m_curv_over_flat']:.3f}({rt['c_m_curv_over_flat_se']:.3f}) "
                  f"c-^y/f={rt['c_m_cyl_over_flat']:.3f} | R_CGF({cg['w_ref']:.1f})={cg['R_CGF_ref']:.4f}")

    # Build combined summary across all available production runs
    if only_runs is None:
        # Exact zero-parameter finite-L Theorem 2 CGF test: softplus5 curv(L=64) vs 2*flat(L=32)
        d64 = np.load(OUT_DIR / "stage2_samples_softplus5_T0_L64_M56.npz")
        d32 = np.load(OUT_DIR / "stage2_samples_softplus5_T0_L32_M40.npz")
        h_c64, lw_c64, _, _ = kc.solve_mbar(d64["curv_thetas"], d64["curv_samples"])
        h_f32, lw_f32, _, _ = kc.solve_mbar(d32["flat_thetas"], d32["flat_samples"])
        v_inf_sp5 = stage1["models"]["softplus5_T0"]["fit"]["v_inf"]
        zero_param_64_32 = kc.compute_zero_param_cgf_test(
            h_c64, lw_c64, d64["curv_thetas"],
            h_f32, lw_f32, d32["flat_thetas"],
            L_half=32, v_inf=v_inf_sp5,
        )

        # Aggregate ranges across ALL 7 runs AND across the pre-specified bottleneck-free L>=48 subset
        def collect_ranges(run_subset):
            out_r = {}
            for mode in ("raw", "shift_corr"):
                eta_p_all, eta_m_all = [], []
                cp_cf, cp_yf, cm_cf, cm_yf = [], [], [], []
                std_cp = {"flat": [], "cyl": [], "curv": []}
                std_cm = {"flat": [], "cyl": [], "curv": []}
                for rid in run_subset:
                    tr = all_payloads[rid]["analysis"][mode]["tails"]
                    for g in ("flat", "cyl", "curv"):
                        eta_p_all.append(tr["geoms"][g]["eta_p_free"])
                        eta_m_all.append(tr["geoms"][g]["eta_m_free"])
                        std_cp[g].append(tr["geoms"][g]["c_p_std"])
                        std_cm[g].append(tr["geoms"][g]["c_m_std"])
                    cp_cf.append(tr["ratios"]["c_p_curv_over_flat"])
                    cp_yf.append(tr["ratios"]["c_p_cyl_over_flat"])
                    cm_cf.append(tr["ratios"]["c_m_curv_over_flat"])
                    cm_yf.append(tr["ratios"]["c_m_cyl_over_flat"])
                out_r[mode] = {
                    "eta_p_range": [float(min(eta_p_all)), float(max(eta_p_all))],
                    "eta_m_range": [float(min(eta_m_all)), float(max(eta_m_all))],
                    "c_p_curv_over_flat_range": [float(min(cp_cf)), float(max(cp_cf))],
                    "c_p_cyl_over_flat_range": [float(min(cp_yf)), float(max(cp_yf))],
                    "c_m_curv_over_flat_range": [float(min(cm_cf)), float(max(cm_cf))],
                    "c_m_cyl_over_flat_range": [float(min(cm_yf)), float(max(cm_yf))],
                    "c_p_std_ranges": {g: [float(min(std_cp[g])), float(max(std_cp[g]))] for g in ("flat", "cyl", "curv")},
                    "c_m_std_ranges": {g: [float(min(std_cm[g])), float(max(std_cm[g]))] for g in ("flat", "cyl", "curv")},
                }
            # Combined across both raw & shift_corr
            out_r["both_centerings_combined"] = {
                "eta_p_range": [
                    min(out_r["raw"]["eta_p_range"][0], out_r["shift_corr"]["eta_p_range"][0]),
                    max(out_r["raw"]["eta_p_range"][1], out_r["shift_corr"]["eta_p_range"][1]),
                ],
                "eta_m_range": [
                    min(out_r["raw"]["eta_m_range"][0], out_r["shift_corr"]["eta_m_range"][0]),
                    max(out_r["raw"]["eta_m_range"][1], out_r["shift_corr"]["eta_m_range"][1]),
                ],
                "c_p_curv_over_flat_range": [
                    min(out_r["raw"]["c_p_curv_over_flat_range"][0], out_r["shift_corr"]["c_p_curv_over_flat_range"][0]),
                    max(out_r["raw"]["c_p_curv_over_flat_range"][1], out_r["shift_corr"]["c_p_curv_over_flat_range"][1]),
                ],
                "c_p_cyl_over_flat_range": [
                    min(out_r["raw"]["c_p_cyl_over_flat_range"][0], out_r["shift_corr"]["c_p_cyl_over_flat_range"][0]),
                    max(out_r["raw"]["c_p_cyl_over_flat_range"][1], out_r["shift_corr"]["c_p_cyl_over_flat_range"][1]),
                ],
                "c_m_curv_over_flat_range": [
                    min(out_r["raw"]["c_m_curv_over_flat_range"][0], out_r["shift_corr"]["c_m_curv_over_flat_range"][0]),
                    max(out_r["raw"]["c_m_curv_over_flat_range"][1], out_r["shift_corr"]["c_m_curv_over_flat_range"][1]),
                ],
                "c_m_cyl_over_flat_range": [
                    min(out_r["raw"]["c_m_cyl_over_flat_range"][0], out_r["shift_corr"]["c_m_cyl_over_flat_range"][0]),
                    max(out_r["raw"]["c_m_cyl_over_flat_range"][1], out_r["shift_corr"]["c_m_cyl_over_flat_range"][1]),
                ],
            }
            return out_r

        all_ids = [r["run_id"] for r in STAGE2_RUNS]
        bf_ge48_ids = [r["run_id"] for r in STAGE2_RUNS if r["bottleneck_free"] and r["L"] >= 48]
        summary = {
            "all_run_ids": all_ids,
            "bottleneck_free_Lge48_ids": bf_ge48_ids,
            "exclusion_criterion": (
                "Pre-specified bottleneck-free asymptotic subset excludes pure-Gaussian runs "
                "(moore9 k_deg=9, bcc_bond k_deg=4) where Sec. 4.4 predicts finite-L negative "
                "microscopic endpoint-bottleneck softening toward eta=2, and excludes L<48 "
                "(softplus5 L=32) to reduce O(L^-beta) finite-size shift effects. Full ranges "
                "over ALL 7 runs (both raw and shift-corrected centering) are always reported alongside."
            ),
            "ranges_all_7_runs": collect_ranges(all_ids),
            "ranges_bottleneck_free_Lge48": collect_ranges(bf_ge48_ids),
            "zero_param_curv64_vs_2flat32": zero_param_64_32,
            "runtime_total_s": float(time.time() - t0),
        }
        with open(OUT_DIR / "stage2_summary.json", "w") as f:
            json.dump(summary, f, indent=2)
        print(f"  [DONE] Stage 2 summary saved to outputs/stage2_summary.json ({time.time()-t0:.1f}s)\n")


def reanalyze_from_saved():
    """Re-run BFGS-MBAR + jackknife + summary aggregation deterministically from saved .npz raw samples."""
    t0 = time.time()
    print("=" * 78)
    print("REANALYZE: Recomputing Stage 0 & Stage 2 JSONs from saved raw .npz samples")
    print("=" * 78)
    # Stage 0
    s0_jpath = OUT_DIR / "stage0_1d_validation.json"
    s0_spath = OUT_DIR / "stage0_1d_samples.npz"
    if s0_jpath.exists() and s0_spath.exists():
        with open(s0_jpath) as f:
            s0 = json.load(f)
        r0 = np.load(s0_spath)
        s0["tw_exact_benchmark"] = kc.run_part1_tw_benchmark(verbose=False)
        s0["analysis"] = kc.analyze_pt_run_from_samples(
            samples_map={"flat": r0["flat_samples"], "curv": r0["curv_samples"]},
            thetas_map={"flat": r0["flat_thetas"], "curv": r0["curv_thetas"]},
            L=s0["L"], v_inf=s0["bulk_1d"]["v_inf"], b_g=s0["bulk_1d"]["b_g"],
            beta=kc.BETA_1D, eta_p_th=kc.ETA_P_1D, eta_m_th=kc.ETA_M_1D,
            fit_windows=s0["fit_windows"], v_inf_se=s0["bulk_1d"]["v_inf_se"], w_eval_target=10.0,
        )
        with open(s0_jpath, "w") as f:
            json.dump(s0, f, indent=2)
        print("  Updated outputs/stage0_1d_validation.json")

    # Stage 2
    with open(OUT_DIR / "stage1_bulk_table1.json") as f:
        stage1 = json.load(f)
    all_payloads = {}
    for cfg in STAGE2_RUNS:
        rid = cfg["run_id"]
        jpath = OUT_DIR / f"stage2_prod_{rid}.json"
        spath = OUT_DIR / f"stage2_samples_{rid}.npz"
        with open(jpath) as f:
            p = json.load(f)
        raw = np.load(spath)
        p["analysis"] = kc.analyze_pt_run_from_samples(
            samples_map={g: raw[f"{g}_samples"] for g in ("flat", "cyl", "curv")},
            thetas_map={g: raw[f"{g}_thetas"] for g in ("flat", "cyl", "curv")},
            L=p["L"], v_inf=p["v_inf"], b_g=p["b_g"],
            beta=kc.BETA_2D, eta_p_th=kc.ETA_P_2D, eta_m_th=kc.ETA_M_2D,
            fit_windows=p["fit_windows"], v_inf_se=p["v_inf_se"], w_eval_target=10.0,
        )
        with open(jpath, "w") as f:
            json.dump(p, f, indent=2)
        all_payloads[rid] = p
        for mode in ("raw", "shift_corr"):
            gs = p["analysis"][mode]["tails"]["geoms"]
            rt = p["analysis"][mode]["tails"]["ratios"]
            print(f"  {rid:27s} [{mode:10s}]: eta_+={gs['flat']['eta_p_free']:.2f}/{gs['cyl']['eta_p_free']:.2f}/{gs['curv']['eta_p_free']:.2f} "
                  f"c+c/f={rt['c_p_curv_over_flat']:.3f}({rt['c_p_curv_over_flat_se']:.3f}) | "
                  f"eta_-={gs['flat']['eta_m_free']:.2f}/{gs['cyl']['eta_m_free']:.2f}/{gs['curv']['eta_m_free']:.2f} "
                  f"c-c/f={rt['c_m_curv_over_flat']:.3f}({rt['c_m_curv_over_flat_se']:.3f}) c-y/f={rt['c_m_cyl_over_flat']:.3f}")

    # Rebuild summary
    d64 = np.load(OUT_DIR / "stage2_samples_softplus5_T0_L64_M56.npz")
    d32 = np.load(OUT_DIR / "stage2_samples_softplus5_T0_L32_M40.npz")
    h_c64, lw_c64, _, _ = kc.solve_mbar(d64["curv_thetas"], d64["curv_samples"])
    h_f32, lw_f32, _, _ = kc.solve_mbar(d32["flat_thetas"], d32["flat_samples"])
    v_inf_sp5 = stage1["models"]["softplus5_T0"]["fit"]["v_inf"]
    zero_param_64_32 = kc.compute_zero_param_cgf_test(
        h_c64, lw_c64, d64["curv_thetas"], h_f32, lw_f32, d32["flat_thetas"], L_half=32, v_inf=v_inf_sp5,
    )

    def collect_ranges(run_subset):
        out_r = {}
        for mode in ("raw", "shift_corr"):
            eta_p_all, eta_m_all = [], []
            cp_cf, cp_yf, cm_cf, cm_yf = [], [], [], []
            std_cp = {"flat": [], "cyl": [], "curv": []}
            std_cm = {"flat": [], "cyl": [], "curv": []}
            for rid in run_subset:
                tr = all_payloads[rid]["analysis"][mode]["tails"]
                for g in ("flat", "cyl", "curv"):
                    eta_p_all.append(tr["geoms"][g]["eta_p_free"])
                    eta_m_all.append(tr["geoms"][g]["eta_m_free"])
                    std_cp[g].append(tr["geoms"][g]["c_p_std"])
                    std_cm[g].append(tr["geoms"][g]["c_m_std"])
                cp_cf.append(tr["ratios"]["c_p_curv_over_flat"])
                cp_yf.append(tr["ratios"]["c_p_cyl_over_flat"])
                cm_cf.append(tr["ratios"]["c_m_curv_over_flat"])
                cm_yf.append(tr["ratios"]["c_m_cyl_over_flat"])
            out_r[mode] = {
                "eta_p_range": [float(min(eta_p_all)), float(max(eta_p_all))],
                "eta_m_range": [float(min(eta_m_all)), float(max(eta_m_all))],
                "c_p_curv_over_flat_range": [float(min(cp_cf)), float(max(cp_cf))],
                "c_p_cyl_over_flat_range": [float(min(cp_yf)), float(max(cp_yf))],
                "c_m_curv_over_flat_range": [float(min(cm_cf)), float(max(cm_cf))],
                "c_m_cyl_over_flat_range": [float(min(cm_yf)), float(max(cm_yf))],
                "c_p_std_ranges": {g: [float(min(std_cp[g])), float(max(std_cp[g]))] for g in ("flat", "cyl", "curv")},
                "c_m_std_ranges": {g: [float(min(std_cm[g])), float(max(std_cm[g]))] for g in ("flat", "cyl", "curv")},
            }
        out_r["both_centerings_combined"] = {
            k: [min(out_r["raw"][k][0], out_r["shift_corr"][k][0]), max(out_r["raw"][k][1], out_r["shift_corr"][k][1])]
            for k in ("eta_p_range", "eta_m_range", "c_p_curv_over_flat_range", "c_p_cyl_over_flat_range", "c_m_curv_over_flat_range", "c_m_cyl_over_flat_range")
        }
        return out_r

    all_ids = [r["run_id"] for r in STAGE2_RUNS]
    bf_ge48_ids = [r["run_id"] for r in STAGE2_RUNS if r["bottleneck_free"] and r["L"] >= 48]
    with open(OUT_DIR / "stage2_summary.json") as f:
        old_sum = json.load(f)
    summary = {
        "all_run_ids": all_ids,
        "bottleneck_free_Lge48_ids": bf_ge48_ids,
        "exclusion_criterion": old_sum["exclusion_criterion"],
        "ranges_all_7_runs": collect_ranges(all_ids),
        "ranges_bottleneck_free_Lge48": collect_ranges(bf_ge48_ids),
        "zero_param_curv64_vs_2flat32": zero_param_64_32,
        "runtime_total_s": old_sum["runtime_total_s"],
    }
    with open(OUT_DIR / "stage2_summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    print(f"  [DONE] Reanalysis complete ({time.time()-t0:.1f}s)\n")


def main():
    parser = argparse.ArgumentParser(description="PC-008759 deterministic production simulation runner")
    parser.add_argument("--stage", type=int, choices=[0, 1, 2], help="Run a single stage (0, 1, or 2)")
    parser.add_argument("--all", action="store_true", help="Run all stages (0, 1, 2)")
    parser.add_argument("--reanalyze", action="store_true", help="Re-run MBAR & tail fits from saved .npz archives")
    parser.add_argument("--workers", type=int, default=min(os.cpu_count() or 1, 32), help="Max worker processes (<=32)")
    parser.add_argument("--only-runs", nargs="+", help="For --stage 2, run only specified run_ids")
    args = parser.parse_args()

    workers = max(1, min(args.workers, 32))
    if not args.all and args.stage is None and not args.reanalyze:
        parser.error("Specify --all, --reanalyze, or --stage {0,1,2}")

    if args.reanalyze:
        reanalyze_from_saved()
        return
    if args.all or args.stage == 0:
        run_stage0(workers=min(workers, 2))
    if args.all or args.stage == 1:
        run_stage1(workers=workers)
    if args.all or args.stage == 2:
        run_stage2(workers=min(workers, 21), only_runs=args.only_runs)


if __name__ == "__main__":
    main()
