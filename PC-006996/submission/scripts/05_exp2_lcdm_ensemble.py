#!/usr/bin/env python3
"""
05_exp2_lcdm_ensemble.py — Verification item 5 for PC-006996:
3D correlated Planck-2018 LCDM ensemble (L=1024 h^-1 Mpc, N_grid=128^3,
exact real-space spherical Poisson split at R_max) evaluating constant-V_ext
(M0) biases and Bayesian evidence of harmonic tidal shear (M1, LCDM & wide
priors) across three realistic CF4 survey regimes (N=3246 each):
  (a) R_max = 200 h^-1 Mpc (2M++ / Carrick+15), CF4 W1 (|b|>7.5 deg), 12 boxes
  (b) R_max = 200 h^-1 Mpc (2M++ / Carrick+15), CF4 SDSS i-band footprint, 12 boxes
  (c) R_max = 155 h^-1 Mpc (BORG / CSiBORG2),   CF4 W1 (|b|>7.5 deg), 10 boxes

For each box, compares paired CRN fits:
  - M0 fitted to the full correlated 3D LCDM external field (v_ext_box)
  - M0 fitted to the constant-V0 control (v_ext = V0_true . rhat)
  - M1 (LCDM shear prior & wide shear prior) fitted to the full 3D LCDM field.

Outputs:
  /workspace/submission/PC-006996/outputs/exp2_lcdm_ensemble.json
  /workspace/submission/PC-006996/outputs/exp2_lcdm_ensemble.txt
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


def run_single_box(args):
    regime, idx, seed_box, seed_mock, R_max, fp, N, s_sig = args
    box = core.generate_lcdm_split_box(seed=seed_box, L_box=1024.0, N_grid=128, R_max=R_max)
    # Full 3D LCDM exterior field mock
    d_full = core.generate_tfr_mock(box, N=N, footprint=fp, ext_mode="lcdm_box",
                                    seed=seed_mock, cz_max=15000.0)
    # Paired CRN control with ONLY constant V0_true . rhat as exterior field
    d_const = core.generate_tfr_mock(box, N=N, footprint=fp, ext_mode="constant",
                                     seed=seed_mock, cz_max=15000.0)
    # Override d_const with box["V0_true"] so the dipole matches identically
    rng_c = np.random.default_rng(seed_mock + 99999)
    # Instead of redrawing, use exact CRN shift on cz_obs using the same r_true and noise!
    # Wait: d_const and d_full share the exact same sky positions, r_true, eta_obs, m_obs;
    # only v_ext_true differs. Re-center constant-V0 control cleanly on box["V0_true"]:
    V0_true = box["V0_true"]
    d_full["true_params"]["V0"] = V0_true.copy()

    # Build exact CRN constant-V0 dataset sharing identical galaxy positions & noise draws
    d_ctrl = dict(d_full)
    v_ext_const = d_full["rhat"] @ V0_true
    dv_ext = v_ext_const - d_full["v_ext_true"]
    z_cosmo = core.r_to_zcosmo(d_full["r_true"])
    d_ctrl["cz_obs"] = d_full["cz_obs"] + (1.0 + z_cosmo) * dv_ext
    d_ctrl["v_ext_true"] = v_ext_const
    d_ctrl["v_pec_true"] = d_full["v_pec_true"] + dv_ext

    m0_full = core.ForwardTFRModel(d_full, "M0")
    m0_ctrl = core.ForwardTFRModel(d_ctrl, "M0")
    m1_lcdm = core.ForwardTFRModel(d_full, "M1", "lcdm", lcdm_s_sigma=s_sig)
    m1_wide = core.ForwardTFRModel(d_full, "M1", "wide", lcdm_s_sigma=s_sig)

    f0_full = m0_full.fit()
    f0_ctrl = m0_ctrl.fit(x0=f0_full["theta"])
    f1_lcdm = m1_lcdm.fit(x0=np.concatenate([f0_full["theta"], np.zeros(5)]))
    f1_wide = m1_wide.fit(x0=np.concatenate([f0_full["theta"], np.zeros(5)]))

    # CRN misspecification biases (M0 on full 3D exterior vs M0 on constant-dipole control)
    dth = f0_full["theta"] - f0_ctrl["theta"]
    da = float(dth[0])
    db = float(dth[1])
    dc = float(dth[2])
    dsint = float(np.exp(f0_full["theta"][3]) - np.exp(f0_ctrl["theta"][3]))
    dbeta = float(dth[4])
    dsv = float(np.exp(f0_full["theta"][5]) - np.exp(f0_ctrl["theta"][5]))
    dV0 = float(np.linalg.norm(dth[12:15]))

    # Outer velocity RMSE (r_true > 100 h^-1 Mpc)
    _, v0_hat = m0_full.infer_velocities(f0_full["theta"])
    _, v1l_hat = m1_lcdm.infer_velocities(f1_lcdm["theta"])
    _, v1w_hat = m1_wide.infer_velocities(f1_wide["theta"])
    out_m = d_full["r_true"] > 100.0
    vrmse_m0 = float(np.sqrt(np.mean((v0_hat[out_m] - d_full["v_pec_true"][out_m])**2)))
    vrmse_m1l = float(np.sqrt(np.mean((v1l_hat[out_m] - d_full["v_pec_true"][out_m])**2)))
    vrmse_m1w = float(np.sqrt(np.mean((v1w_hat[out_m] - d_full["v_pec_true"][out_m])**2)))

    return {
        "regime": regime, "idx": idx, "seed_box": seed_box, "seed_mock": seed_mock,
        "V0_true_mag": float(np.linalg.norm(V0_true)),
        "s_true_rms_200": float(np.linalg.norm(box["s_true"])),
        "mono_r100": float(box["mono_check_r100"]),
        "da_TFR": da, "db_TFR": db, "dc_TFR": dc, "dsint": dsint,
        "dbeta": dbeta, "dsv": dsv, "dV0_mag": dV0,
        "vrmse_out100_M0": vrmse_m0, "vrmse_out100_M1_lcdm": vrmse_m1l, "vrmse_out100_M1_wide": vrmse_m1w,
        "dlnZ_M1_lcdm": float(f1_lcdm["lnZ_lap"] - f0_full["lnZ_lap"]),
        "dlnZ_M1_wide": float(f1_wide["lnZ_lap"] - f0_full["lnZ_lap"]),
        "2dlnL_M1_wide": float(2.0 * (f1_wide["ll"] - f0_full["ll"])),
    }


def summarize_regime(rows):
    def st(key):
        vals = np.array([r[key] for r in rows], dtype=float)
        return {
            "rms": float(np.sqrt(np.mean(vals**2))),
            "mean": float(np.mean(vals)),
            "std": float(np.std(vals, ddof=1)),
            "median": float(np.median(vals)),
            "iqr": [float(np.percentile(vals, 25)), float(np.percentile(vals, 75))],
            "min": float(np.min(vals)),
            "max": float(np.max(vals)),
            "max_abs": float(np.max(np.abs(vals))),
        }
    return {
        "n_boxes": len(rows),
        "da_TFR": st("da_TFR"), "db_TFR": st("db_TFR"), "dc_TFR": st("dc_TFR"),
        "dsint": st("dsint"), "dbeta": st("dbeta"), "dsv": st("dsv"), "dV0_mag": st("dV0_mag"),
        "vrmse_out100_M0": st("vrmse_out100_M0"),
        "vrmse_out100_M1_lcdm": st("vrmse_out100_M1_lcdm"),
        "vrmse_out100_M1_wide": st("vrmse_out100_M1_wide"),
        "dlnZ_M1_lcdm": st("dlnZ_M1_lcdm"),
        "dlnZ_M1_wide": st("dlnZ_M1_wide"),
        "s_true_rms_200": st("s_true_rms_200"),
        "boxes": rows,
    }


def main():
    t0 = time.time()
    # Exact LCDM single-component shear prior std at R0=200:
    # For R_max=200: v_shear_rms(200)=74.42 -> sigma_s = 74.42 / sqrt(5) = 33.28 km/s
    # For R_max=155: v_shear_rms(155)=85.53 -> at R0=200, v_shear_rms(200)=85.53*(200/155)=110.36 -> sigma_s = 49.35 km/s
    tasks = []
    for i in range(12):
        tasks.append(("R200_W1", i, 1000 + i, 2000 + i, 200.0, "cf4_w1", 3246, 33.28))
    for i in range(12):
        tasks.append(("R200_SDSS", i, 1000 + i, 3000 + i, 200.0, "cf4_sdss", 3246, 33.28))
    for i in range(10):
        tasks.append(("R155_W1", i, 1500 + i, 4000 + i, 155.0, "cf4_w1", 3246, 49.35))

    print(f"Running {len(tasks)} 3D LCDM 128^3 box fits in parallel (Pool(16))...")
    with mp.Pool(16) as pool:
        all_rows = pool.map(run_single_box, tasks)

    by_reg = {}
    for reg in ["R200_W1", "R200_SDSS", "R155_W1"]:
        by_reg[reg] = summarize_regime([r for r in all_rows if r["regime"] == reg])

    with open(os.path.join(OUT_DIR, "exp2_lcdm_ensemble.json"), "w") as f:
        json.dump(by_reg, f, indent=2)

    lines = ["=" * 102, "EXP 2: 3D CORRELATED LCDM ENSEMBLE (L=1024 h^-1 Mpc, 128^3, N=3246, z_CMB<0.05)", "=" * 102]
    for reg in ["R200_W1", "R200_SDSS", "R155_W1"]:
        s = by_reg[reg]
        lines.append(
            f"\n[{reg}] n={s['n_boxes']} boxes | true s_rms(200) med={s['s_true_rms_200']['median']:.1f} km/s:\n"
            f"  RMS(Da_TFR) = {s['da_TFR']['rms']:.4f} mag (max|Da|={s['da_TFR']['max_abs']:.4f}) | "
            f"RMS(Db_TFR) = {s['db_TFR']['rms']:.4f} | RMS(Dc_TFR) = {s['dc_TFR']['rms']:.4f}\n"
            f"  RMS(Dsint)  = {s['dsint']['rms']:.5f} mag | "
            f"RMS(Dbeta)  = {s['dbeta']['rms']:.4f} (mean={s['dbeta']['mean']:+.4f}, max|Db|={s['dbeta']['max_abs']:.4f}) | "
            f"RMS(Dsv)    = {s['dsv']['rms']:.2f} km/s\n"
            f"  |DV0|       = mean {s['dV0_mag']['mean']:.1f}, med {s['dV0_mag']['median']:.1f}, max {s['dV0_mag']['max']:.1f} km/s\n"
            f"  v_RMSE(r>100): M0={s['vrmse_out100_M0']['mean']:.1f} (med {s['vrmse_out100_M0']['median']:.1f}) | "
            f"M1_lcdm={s['vrmse_out100_M1_lcdm']['mean']:.1f} | M1_wide={s['vrmse_out100_M1_wide']['mean']:.1f} km/s\n"
            f"  dlnZ(M1-M0): LCDM mean={s['dlnZ_M1_lcdm']['mean']:+.2f} [med {s['dlnZ_M1_lcdm']['median']:+.2f}, range {s['dlnZ_M1_lcdm']['min']:+.2f}..{s['dlnZ_M1_lcdm']['max']:+.2f}] | "
            f"wide mean={s['dlnZ_M1_wide']['mean']:+.2f} [med {s['dlnZ_M1_wide']['median']:+.2f}]"
        )
    lines.append(f"\nElapsed: {time.time() - t0:.1f}s")
    report = "\n".join(lines)
    with open(os.path.join(OUT_DIR, "exp2_lcdm_ensemble.txt"), "w") as f:
        f.write(report + "\n")
    print(report)


if __name__ == "__main__":
    main()
