#!/usr/bin/env python3
"""
06_exp3_4_attractor_and_nn.py — Verification item 6 & Reviewer Request 1
multi-realization reconciliation for PC-006996:

  (A) Multi-realization Watkins+25 external mass concentration benchmark
      (Vm=300 km/s, Rm=220 h^-1 Mpc, l=295 deg, b=-3 deg, alpha=2, CF4 W1, N=3246):
      - 24 independent realizations with cz_max=15000 (Stiskalek+25 z_CMB<0.05)
      - 24 independent realizations with cz_max=18500 (matching previous verify.py)
      - Exact reproduction of previous verify.py single seed (box=42, mock=303,
        N_draw=int(N*1.25), cz_max=18500) showing precisely where it sits in the
        24-realization distribution!
      - Full 7-model Laplace + Student-t IS comparison on representative CF4 W1,
        CF4 SDSS i-band (N=5027, 12 realizations + full IS table), Combined CF4
        (N=8305), and isothermal alpha=1 true halo (N=3246).
  (B) Multi-realization detection-threshold scan over Vm in {0, 120, 180, 240,
      300, 380} km/s (8 realizations per Vm on CF4 W1, N=3246, Rm=220).
  (C) Experiment 4: Super-survey mode absorption (modelling Lilow+24 NN vs
      Carrick+15/CORAS linear reconstructions) over eta_learn in {0, 0.25, 0.50,
      0.75, 1.00} and internal scale mismatch alpha_int in {0.90, 1.00, 1.10}.

Outputs:
  /workspace/submission/PC-006996/outputs/exp3_4_attractor_and_nn.json
  /workspace/submission/PC-006996/outputs/exp3_4_attractor_and_nn.txt
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import sys, json, time
import multiprocessing as mp
import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
OUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUT_DIR, exist_ok=True)
sys.path.insert(0, SCRIPT_DIR)
import tfr_core as core

WATKINS_AP = {"Vm": 300.0, "Rm": 220.0, "l_deg": 295.0, "b_deg": -3.0}


def eval_vel_metrics(data, v_hat, Rhat_m):
    out_m = data["r_true"] > 100.0
    diff = v_hat[out_m] - data["v_pec_true"][out_m]
    rmse = float(np.sqrt(np.mean(diff**2)))
    mu = data["rhat"][out_m] @ Rhat_m
    pos = mu > 0.0
    neg = ~pos
    # Signed bias in +H (toward attractor) and -H (opposite) hemispheres:
    # mean(v_true - v_hat) shows the uncaptured flow residual in each hemisphere
    # (or mean(v_hat - v_true) = estimator bias; report v_true - v_hat matching prev SOLUTION.md sign!)
    bias_pos = float(np.mean(data["v_pec_true"][out_m][pos] - v_hat[out_m][pos])) if pos.any() else 0.0
    bias_neg = float(np.mean(data["v_pec_true"][out_m][neg] - v_hat[out_m][neg])) if neg.any() else 0.0
    return rmse, bias_pos, bias_neg, int(out_m.sum())


def run_ensemble_realization(args):
    tag, idx, seed_box, seed_mock, fp, N, cz_max, ap, ext_mode, full_models = args
    box = core.generate_lcdm_split_box(seed=seed_box, L_box=1024.0, N_grid=96, R_max=200.0)
    data = core.generate_tfr_mock(box, N=N, footprint=fp, ext_mode=ext_mode,
                                  attractor_params=ap, seed=seed_mock, cz_max=cz_max)
    Rhat_m = core.lb_to_rhat(ap["l_deg"], ap["b_deg"])
    m0 = core.ForwardTFRModel(data, "M0")
    m1w = core.ForwardTFRModel(data, "M1", "wide")
    m1l = core.ForwardTFRModel(data, "M1", "lcdm")
    m3 = core.ForwardTFRModel(data, "M3")
    m4 = core.ForwardTFRModel(data, "M4")

    f0 = m0.fit()
    f1w = m1w.fit(x0=np.concatenate([f0["theta"], np.zeros(5)]))
    f1l = m1l.fit(x0=np.concatenate([f0["theta"], np.zeros(5)]))
    f3 = core.fit_best_m3(data, f0, "M3", lam_starts=(0.15, 0.50, 0.80))
    # Use exact 1D Laplace-profile quadrature whenever M3 hits a boundary or lambda is weakly constrained
    if f3["at_bound"][15] or f3["std"][15] > 0.25 or ap["Vm"] < 150.0:
        lnZ_m3_val, _, _, _ = core.m3_profile_quadrature_lnZ(data, f0, "M3", n_lam=9)
    else:
        lnZ_m3_val = f3["lnZ_lap"]
    f4 = m4.fit(x0=np.concatenate([f0["theta"], np.zeros(3)]))

    _, v0 = m0.infer_velocities(f0["theta"])
    _, v1l = m1l.infer_velocities(f1l["theta"])
    _, v3 = m3.infer_velocities(f3["theta"])
    _, v4 = m4.infer_velocities(f4["theta"])

    rm0, bp0, bn0, nout = eval_vel_metrics(data, v0, Rhat_m)
    rm1l, bp1l, bn1l, _ = eval_vel_metrics(data, v1l, Rhat_m)
    rm3, bp3, bn3, _ = eval_vel_metrics(data, v3, Rhat_m)
    rm4, bp4, bn4, _ = eval_vel_metrics(data, v4, Rhat_m)

    out = {
        "tag": tag, "idx": idx, "seed_box": seed_box, "seed_mock": seed_mock,
        "N_out100": nout,
        "max_vext_out100": float(np.max(np.abs(data["v_ext_true"][data["r_true"] > 100.0]))),
        "dlnZ_M1w": float(f1w["lnZ_lap"] - f0["lnZ_lap"]),
        "dlnZ_M1l": float(f1l["lnZ_lap"] - f0["lnZ_lap"]),
        "dlnZ_M3": float(lnZ_m3_val - f0["lnZ_lap"]),
        "dlnZ_M4": float(f4["lnZ_lap"] - f0["lnZ_lap"]),
        "2dlnL_M3": float(2.0 * (f3["ll"] - f0["ll"])),
        "v_out_M0": rm0, "v_out_M1l": rm1l, "v_out_M3": rm3, "v_out_M4": rm4,
        "bpos_M0": bp0, "bneg_M0": bn0, "bpos_M3": bp3, "bneg_M3": bn3,
        "da_M0_vs_true": float(f0["theta"][0] - (-19.95)),
        "da_M3_vs_true": float(f3["theta"][0] - (-19.95)),
        "da_M0_minus_M3": float(f0["theta"][0] - f3["theta"][0]),
        "dbeta_M0_minus_M3": float(f0["theta"][4] - f3["theta"][4]),
        "lam_M3": float(f3["theta"][15]),
    }
    if full_models:
        m2 = core.ForwardTFRModel(data, "M2", "lcdm")
        f2 = m2.fit(x0=np.concatenate([f1l["theta"], np.zeros(7)]))
        f3a1 = core.fit_best_m3(data, f0, "M3_a1", lam_starts=(0.15, 0.50, 0.80))
        out["dlnZ_M2"] = float(f2["lnZ_lap"] - f0["lnZ_lap"])
        out["dlnZ_M3a1"] = float(f3a1["lnZ_lap"] - f0["lnZ_lap"])
    return out


def run_detailed_7model(args):
    label, seed_box, seed_mock, fp, N, cz_max, ap, ext_mode, run_is, oversamp_compat = args
    box = core.generate_lcdm_split_box(seed=seed_box, L_box=1024.0, N_grid=96, R_max=200.0)
    if oversamp_compat:
        # Exact RNG match to previous verify.py (N_draw = int(N * 1.25))
        rng = np.random.default_rng(seed_mock)
        tp = {
            "a_TFR": -19.95, "b_TFR": -9.60, "c_TFR": 10.50,
            "sigma_int": 0.34, "sigma_m": 0.05, "sigma_eta": 0.02,
            "eta_hat": -0.05, "w_eta": 0.14, "eta_min": -0.30,
            "beta": box["beta_star_true"], "sigma_v": 280.0,
            "b1": 1.15, "p": 1.80, "R": 32.0, "q": 1.40,
            "V0": np.array([60.0, -140.0, -45.0]),
        }
        r_grid = np.linspace(1.0, 199.0, 100)
        N_draw = int(N * 1.25)
        rhat_all = core.sample_sky_positions(N_draw, footprint=fp, rng=rng)
        d_int_all, v_int_all, _ = core.eval_box_along_los(box, rhat_all, r_grid)
        f_r = (r_grid**tp["p"]) * np.exp(-((r_grid / tp["R"])**tp["q"]))
        w_r = np.maximum(0.0, 1.0 + tp["b1"] * d_int_all) * f_r[None, :]
        cdf = np.cumsum(w_r, axis=1); cdf /= np.maximum(cdf[:, -1:], 1e-30)
        u_r = rng.uniform(0.0, 1.0, N_draw)
        idx_r = np.clip(np.array([np.searchsorted(cdf[i], u_r[i]) for i in range(N_draw)]), 0, len(r_grid) - 1)
        dr = r_grid[1] - r_grid[0]
        r_true = np.clip(r_grid[idx_r] + rng.uniform(-0.5 * dr, 0.5 * dr, N_draw), 1.0, 198.5)
        v_int_true = np.array([np.interp(r_true[i], r_grid, v_int_all[i]) for i in range(N_draw)])
        Rhat_m = core.lb_to_rhat(ap["l_deg"], ap["b_deg"])
        alpha = 1 if ext_mode == "attractor_a1" else 2
        mu = rhat_all @ Rhat_m; u = r_true / ap["Rm"]
        v_ext_true = ap["Vm"] * (mu - u) / ((1.0 - 2.0 * mu * u + u**2)**(0.5 * (alpha + 1.0)))
        v_pec_true = tp["beta"] * v_int_true + v_ext_true
        z_true = (1.0 + core.r_to_zcosmo(r_true)) * (1.0 + v_pec_true / core.C_LIGHT) - 1.0
        cz_obs = core.C_LIGHT * z_true + rng.normal(0.0, tp["sigma_v"], N_draw)
        eta_true = rng.normal(tp["eta_hat"], tp["w_eta"], N_draw)
        eta_obs = eta_true + rng.normal(0.0, tp["sigma_eta"], N_draw)
        M_true = tp["a_TFR"] + tp["b_TFR"] * eta_true + np.where(eta_true > 0, tp["c_TFR"] * eta_true**2, 0.0)
        m_obs = core.r_to_distmod(r_true) + M_true + rng.normal(0.0, np.sqrt(tp["sigma_int"]**2 + tp["sigma_m"]**2), N_draw)
        sel = np.flatnonzero((eta_obs > tp["eta_min"]) & (cz_obs > 300.0) & (cz_obs < cz_max))[:N]
        data = {
            "N": N, "rhat": rhat_all[sel], "cz_obs": cz_obs[sel], "m_obs": m_obs[sel], "eta_obs": eta_obs[sel],
            "sigma_m": np.full(N, tp["sigma_m"]), "sigma_eta": np.full(N, tp["sigma_eta"]),
            "eta_min": tp["eta_min"], "r_grid": r_grid, "z_grid": core.r_to_zcosmo(r_grid),
            "mu_grid": core.r_to_distmod(r_grid), "delta_los": d_int_all[sel], "v_int_los": v_int_all[sel],
            "Y2": core.real_harmonics_l2(rhat_all[sel]), "Y3": core.real_harmonics_l3(rhat_all[sel]),
            "r_true": r_true[sel], "v_pec_true": v_pec_true[sel], "v_ext_true": v_ext_true[sel],
            "true_params": tp,
        }
    else:
        data = core.generate_tfr_mock(box, N=N, footprint=fp, ext_mode=ext_mode,
                                      attractor_params=ap, seed=seed_mock, cz_max=cz_max)
    Rhat_m = core.lb_to_rhat(ap["l_deg"], ap["b_deg"])
    n_is = 180 if run_is else 0
    m0 = core.ForwardTFRModel(data, "M0")
    m1w = core.ForwardTFRModel(data, "M1", "wide")
    m1l = core.ForwardTFRModel(data, "M1", "lcdm")
    m2 = core.ForwardTFRModel(data, "M2", "lcdm")
    m3 = core.ForwardTFRModel(data, "M3")
    m3a1 = core.ForwardTFRModel(data, "M3_a1")
    m4 = core.ForwardTFRModel(data, "M4")

    f0 = m0.fit(compute_is=run_is, n_is=n_is, seed=11)
    f1w = m1w.fit(x0=np.concatenate([f0["theta"], np.zeros(5)]), compute_is=run_is, n_is=n_is, seed=12)
    f1l = m1l.fit(x0=np.concatenate([f0["theta"], np.zeros(5)]), compute_is=run_is, n_is=n_is, seed=13)
    f2 = m2.fit(x0=np.concatenate([f1l["theta"], np.zeros(7)]), compute_is=False)
    f3 = core.fit_best_m3(data, f0, "M3", lam_starts=(0.15, 0.50, 0.80), compute_is=run_is, n_is=n_is, seed=14)
    f3a1 = core.fit_best_m3(data, f0, "M3_a1", lam_starts=(0.15, 0.50, 0.80), compute_is=run_is, n_is=n_is, seed=15)
    f4 = m4.fit(x0=np.concatenate([f0["theta"], np.zeros(3)]), compute_is=run_is, n_is=n_is, seed=16)

    models = {}
    for mname, mod, f in [("M0", m0, f0), ("M1_wide", m1w, f1w), ("M1_lcdm", m1l, f1l),
                          ("M2_lcdm", m2, f2), ("M3", m3, f3), ("M3_a1", m3a1, f3a1), ("M4", m4, f4)]:
        _, vh = mod.infer_velocities(f["theta"])
        rm, bp, bn, nout = eval_vel_metrics(data, vh, Rhat_m)
        models[mname] = {
            "2dlnL": float(2.0 * (f["ll"] - f0["ll"])),
            "dlnZ_lap": float(f["lnZ_lap"] - f0["lnZ_lap"]),
            "dlnZ_is": float(f["lnZ_is"] - f0["lnZ_is"]),
            "lnZ_is_err": float(f["lnZ_is_err"]),
            "a_TFR": float(f["theta"][0]), "beta": float(f["theta"][4]),
            "sigma_int": float(np.exp(f["theta"][3])), "sigma_v": float(np.exp(f["theta"][5])),
            "V0_mag": float(np.linalg.norm(f["theta"][12:15])),
            "v_rmse_out100": rm, "bias_posH": bp, "bias_negH": bn, "N_out100": nout,
            "lam": float(f["theta"][15]) if mname in ("M3", "M3_a1") else None,
        }
    return label, {"seed_box": seed_box, "seed_mock": seed_mock, "footprint": fp, "N": N,
                   "cz_max": cz_max, "ext_mode": ext_mode, "models": models}


def run_exp4_nn_case(args):
    eta_learn, alpha_int = args
    box = core.generate_lcdm_split_box(seed=42, L_box=1024.0, N_grid=96, R_max=200.0)
    ap = {"Vm": 250.0, "Rm": 220.0, "l_deg": 295.0, "b_deg": -3.0}
    d_base = core.generate_tfr_mock(box, N=3246, footprint="cf4_w1", ext_mode="attractor_a2",
                                    attractor_params=ap, seed=505, cz_max=15000.0)
    Rhat_m = core.lb_to_rhat(ap["l_deg"], ap["b_deg"])
    v_ext_los, _, _ = core.eval_attractor_vr_and_grads(d_base["rhat"], d_base["r_grid"],
                                                       ap["Vm"] * Rhat_m, 200.0 / ap["Rm"], alpha=2)
    v_int_true_los = box["beta_star_true"] * d_base["v_int_los"]
    d_nn = dict(d_base)
    d_nn["v_int_los"] = alpha_int * v_int_true_los + eta_learn * v_ext_los
    tp_nn = dict(d_base["true_params"])
    tp_nn["beta"] = 1.0 / alpha_int
    tp_nn["V0"] = max(0.0, 1.0 - eta_learn / alpha_int) * ap["Vm"] * Rhat_m
    d_nn["true_params"] = tp_nn

    f0 = core.ForwardTFRModel(d_nn, "M0").fit()
    f1w = core.ForwardTFRModel(d_nn, "M1", "wide").fit(x0=np.concatenate([f0["theta"], np.zeros(5)]))
    f1l = core.ForwardTFRModel(d_nn, "M1", "lcdm").fit(x0=np.concatenate([f0["theta"], np.zeros(5)]))
    return {
        "eta_learn": eta_learn, "alpha_int": alpha_int,
        "V0_mag": float(np.linalg.norm(f0["theta"][12:15])),
        "V0_pred": float(abs(1.0 - eta_learn / alpha_int) * ap["Vm"]),
        "beta_fit": float(f0["theta"][4]), "beta_err": float(f0["std"][4]),
        "a_TFR": float(f0["theta"][0]),
        "dlnZ_M1w": float(f1w["lnZ_lap"] - f0["lnZ_lap"]),
        "dlnZ_M1l": float(f1l["lnZ_lap"] - f0["lnZ_lap"]),
    }


def summarize_ens(rows):
    def st(k):
        a = np.array([r[k] for r in rows], dtype=float)
        return {
            "median": float(np.median(a)),
            "iqr": [float(np.percentile(a, 25)), float(np.percentile(a, 75))],
            "mean": float(np.mean(a)), "std": float(np.std(a, ddof=1)),
            "min": float(np.min(a)), "max": float(np.max(a)),
        }
    return {
        "n_realizations": len(rows),
        "N_out100": st("N_out100"), "max_vext_out100": st("max_vext_out100"),
        "dlnZ_M3": st("dlnZ_M3"), "dlnZ_M1l": st("dlnZ_M1l"), "dlnZ_M1w": st("dlnZ_M1w"), "dlnZ_M4": st("dlnZ_M4"),
        "v_out_M0": st("v_out_M0"), "v_out_M1l": st("v_out_M1l"), "v_out_M3": st("v_out_M3"), "v_out_M4": st("v_out_M4"),
        "bpos_M0": st("bpos_M0"), "bneg_M0": st("bneg_M0"), "bpos_M3": st("bpos_M3"), "bneg_M3": st("bneg_M3"),
        "da_M0_minus_M3": st("da_M0_minus_M3"), "dbeta_M0_minus_M3": st("dbeta_M0_minus_M3"),
        "lam_M3": st("lam_M3"),
        "realizations": rows,
    }


def main():
    t0 = time.time()
    # 1. Multi-realization ensembles (W1 cz<15000 x24, W1 cz<18500 x24, SDSS cz<15000 x12)
    ens_tasks = []
    for i in range(24):
        ens_tasks.append(("W1_cz15k", i, 200 + i, 500 + i, "cf4_w1", 3246, 15000.0, WATKINS_AP, "attractor_a2", False))
    for i in range(24):
        ens_tasks.append(("W1_cz185k", i, 200 + i, 500 + i, "cf4_w1", 3246, 18500.0, WATKINS_AP, "attractor_a2", False))
    for i in range(12):
        ens_tasks.append(("SDSS_cz15k", i, 200 + i, 600 + i, "cf4_sdss", 5027, 15000.0, WATKINS_AP, "attractor_a2", False))

    # 2. Detection-threshold scan (8 realizations x 6 Vm values = 48 fits)
    scan_tasks = []
    for Vm in [0.0, 120.0, 180.0, 240.0, 300.0, 380.0]:
        ap_v = {"Vm": Vm, "Rm": 220.0, "l_deg": 295.0, "b_deg": -3.0}
        for i in range(8):
            scan_tasks.append((f"scan_Vm{int(Vm)}", i, 300 + i, 700 + i, "cf4_w1", 3246, 15000.0, ap_v, "attractor_a2", False))

    # 3. Detailed 7-model IS benchmark suites (including exact prev verify.py seed=42/303!)
    det_tasks = [
        ("W1_prev_verify_seed303", 42,  303, "cf4_w1",   3246, 18500.0, WATKINS_AP, "attractor_a2", True,  True),
        ("W1_median_rep",          203, 503, "cf4_w1",   3246, 15000.0, WATKINS_AP, "attractor_a2", True,  False),
        ("SDSS_rep",               203, 603, "cf4_sdss", 5027, 15000.0, WATKINS_AP, "attractor_a2", True,  False),
        ("Comb_N8305",             203, 803, "cf4_w1",   8305, 15000.0, WATKINS_AP, "attractor_a2", False, False),
        ("W1_alpha1_true",         203, 903, "cf4_w1",   3246, 15000.0, WATKINS_AP, "attractor_a1", True,  False),
    ]

    # 4. Exp 4: Super-survey mode absorption (eta_learn & alpha_int)
    nn_tasks = [
        (0.00, 1.00), (0.25, 1.00), (0.50, 1.00), (0.75, 1.00), (1.00, 1.00),
        (0.75, 0.90), (0.75, 1.10), (0.50, 1.10),
    ]

    print(f"Running {len(ens_tasks)} ensemble + {len(scan_tasks)} scan + {len(det_tasks)} detailed + {len(nn_tasks)} NN fits (Pool(16))...")
    with mp.Pool(16) as pool:
        ens_res = pool.map(run_ensemble_realization, ens_tasks)
        scan_res = pool.map(run_ensemble_realization, scan_tasks)
        det_res = dict(pool.map(run_detailed_7model, det_tasks))
        nn_res = pool.map(run_exp4_nn_case, nn_tasks)

    ensembles = {
        tag: summarize_ens([r for r in ens_res if r["tag"] == tag])
        for tag in ["W1_cz15k", "W1_cz185k", "SDSS_cz15k"]
    }
    scan = {}
    for Vm in [0, 120, 180, 240, 300, 380]:
        tag = f"scan_Vm{Vm}"
        scan[str(Vm)] = summarize_ens([r for r in scan_res if r["tag"] == tag])

    out_all = {
        "ensembles": ensembles,
        "detailed_7model": det_res,
        "detection_scan": scan,
        "exp4_super_survey_nn": nn_res,
    }
    with open(os.path.join(OUT_DIR, "exp3_4_attractor_and_nn.json"), "w") as f:
        json.dump(out_all, f, indent=2)

    lines = ["=" * 102, "EXP 3 & 4: WATKINS+25 ATTRACTOR MULTI-REALIZATION RECONCILIATION, 7-MODEL IS, & NN ABSORPTION", "=" * 102]
    lines.append("\n[A] MULTI-REALIZATION ENSEMBLES (Vm=300 km/s, Rm=220 h^-1 Mpc, l=295, b=-3, alpha=2):")
    for tag in ["W1_cz15k", "W1_cz185k", "SDSS_cz15k"]:
        e = ensembles[tag]
        lines.append(
            f"  {tag:10s} (n={e['n_realizations']:2d}):\n"
            f"    dlnZ(M3-M0)   : med={e['dlnZ_M3']['median']:+6.2f} [IQR {e['dlnZ_M3']['iqr'][0]:+6.2f}..{e['dlnZ_M3']['iqr'][1]:+6.2f}], "
            f"mean={e['dlnZ_M3']['mean']:+6.2f}+-{e['dlnZ_M3']['std']:.2f}, range=[{e['dlnZ_M3']['min']:+6.2f},{e['dlnZ_M3']['max']:+6.2f}]\n"
            f"    dlnZ(M1L-M0)  : med={e['dlnZ_M1l']['median']:+6.2f} [IQR {e['dlnZ_M1l']['iqr'][0]:+6.2f}..{e['dlnZ_M1l']['iqr'][1]:+6.2f}] | "
            f"dlnZ(M1W-M0): med={e['dlnZ_M1w']['median']:+6.2f} | dlnZ(M4-M0): med={e['dlnZ_M4']['median']:+6.2f}\n"
            f"    v_out100 M0->M3: med {e['v_out_M0']['median']:5.1f} [IQR {e['v_out_M0']['iqr'][0]:5.1f}..{e['v_out_M0']['iqr'][1]:5.1f}, max {e['v_out_M0']['max']:5.1f}] "
            f"-> {e['v_out_M3']['median']:5.1f} [IQR {e['v_out_M3']['iqr'][0]:5.1f}..{e['v_out_M3']['iqr'][1]:5.1f}] km/s\n"
            f"    +H/-H bias M0 : med {e['bpos_M0']['median']:+5.1f}/{e['bneg_M0']['median']:+5.1f} -> M3: {e['bpos_M3']['median']:+5.1f}/{e['bneg_M3']['median']:+5.1f} km/s | "
            f"Da(M0-M3) med={e['da_M0_minus_M3']['median']:+.4f} mag, Dbeta(M0-M3) med={e['dbeta_M0_minus_M3']['median']:+.4f}"
        )

    lines.append("\n[B] DETAILED 7-MODEL LAPLACE + IMPORTANCE-SAMPLING BENCHMARKS:")
    for label, d in det_res.items():
        lines.append(f"\n  --- {label} (fp={d['footprint']}, N={d['N']}, cz_max={d['cz_max']}, mode={d['ext_mode']}, box={d['seed_box']}, mock={d['seed_mock']}) ---")
        for mname in ["M0", "M1_wide", "M1_lcdm", "M2_lcdm", "M3", "M3_a1", "M4"]:
            m = d["models"][mname]
            is_s = f"{m['dlnZ_is']:+6.2f}+-{m['lnZ_is_err']:.2f}" if m["lnZ_is_err"] > 0 else "     --     "
            lines.append(
                f"    {mname:8s}: 2dlnL={m['2dlnL']:+7.2f} dlnZ_L={m['dlnZ_lap']:+6.2f} dlnZ_IS={is_s:>12s} | "
                f"a={m['a_TFR']:.4f} beta={m['beta']:.4f} sint={m['sigma_int']:.4f} | "
                f"v_out100={m['v_rmse_out100']:5.1f} (+H/-H={m['bias_posH']:+5.1f}/{m['bias_negH']:+5.1f})"
            )

    lines.append("\n[C] DETECTION-THRESHOLD SCAN (8 realizations/Vm, CF4 W1 N=3246, Rm=220, cz<15000):")
    for Vm in [0, 120, 180, 240, 300, 380]:
        s = scan[str(Vm)]
        lines.append(
            f"  Vm={Vm:3d} km/s: dlnZ(M3) med={s['dlnZ_M3']['median']:+6.2f} [IQR {s['dlnZ_M3']['iqr'][0]:+6.2f}..{s['dlnZ_M3']['iqr'][1]:+6.2f}] | "
            f"dlnZ(M1L) med={s['dlnZ_M1l']['median']:+6.2f} | dlnZ(M1W) med={s['dlnZ_M1w']['median']:+6.2f} | "
            f"v_out100 M0->M3 med={s['v_out_M0']['median']:5.1f}->{s['v_out_M3']['median']:5.1f} km/s"
        )

    lines.append("\n[D] EXP 4: SUPER-SURVEY MODE ABSORPTION (Vm=250, Rm=220, CF4 W1 N=3246):")
    for r in nn_res:
        lines.append(
            f"  eta={r['eta_learn']:.2f}, alpha_int={r['alpha_int']:.2f}: |V0|={r['V0_mag']:5.1f} (pred {r['V0_pred']:5.1f}) km/s | "
            f"beta={r['beta_fit']:.3f}+-{r['beta_err']:.3f} | dlnZ(M1w)={r['dlnZ_M1w']:+6.2f}, dlnZ(M1l)={r['dlnZ_M1l']:+6.2f}"
        )

    lines.append(f"\nElapsed: {time.time() - t0:.1f}s")
    report = "\n".join(lines)
    with open(os.path.join(OUT_DIR, "exp3_4_attractor_and_nn.txt"), "w") as f:
        f.write(report + "\n")
    print(report)


if __name__ == "__main__":
    main()
