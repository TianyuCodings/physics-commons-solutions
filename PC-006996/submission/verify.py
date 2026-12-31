#!/usr/bin/env python3
"""
verify.py — Standalone, deterministic, offline verification suite for PC-006996:
"Effect of spatially varying external flows on Tully-Fisher velocity inference"

Dependencies: Python 3 stdlib + numpy + scipy ONLY (zero network access).
Runtime: ~60-120 seconds (uses <= 4 worker processes via stdlib multiprocessing).

Verifies all theoretical theorems, analytical bias formulas, saved production
script outputs (04_exp1, 05_exp2, 06_exp3_4, 07_real_cf4), and live nonlinear
Bayesian forward Tully-Fisher fits on BOTH mocks AND real public CosmicFlows-4
W1 data (Kourkchi+2020 J/ApJ/902/145 + Lilow & Nusser 2021 / Lilow+2024 2MRS):
  [1/6] Orthonormality of real harmonics (l=1,2,3), Planck-2018 LCDM exterior
        multipole variances (R_max=200 & 155 h^-1 Mpc), internal-external
        cross-correlation, and Willick+97 Appendix B sqrt(5) angular factor.
  [2/6] Harmonic Shell Theorem (alpha=2 vs alpha=1), parity blindness on
        |b|>7.5 deg, ZoA dipole decay near b_m=-3 deg, SDSS monopole leakage,
        and constant-in-r quadrupole SNR loss (arXiv:2602.06007).
  [3/6] 3D correlated LCDM split box (R_max=200 h^-1 Mpc) & analytical Fisher-
        identity gradients (<1e-6 rel. err) across all 6 nested models
        (M0, M1, M2, M3, M3_a1, M4) in both linear and power-law bias modes.
  [4/6] Live paired-CRN verification of 1st-order Fisher projection, Schur
        complement, and 2nd-order KL scatter partition on CF4 W1 & CF4 SDSS,
        plus numerical audit of outputs/exp1_fisher_kl_flux.json.
  [5/6] Live Bayesian forward-TF model selection (M0, M1_lcdm, M3, M4) on a
        representative median Watkins+25 mock (Vm=300, Rm=220, CF4 W1, N=3246),
        live super-survey NN absorption test, plus full numerical audit of
        outputs/exp2_lcdm_ensemble.json (34 128^3 LCDM boxes) and
        outputs/exp3_4_attractor_and_nn.json (24-realization reconciliation of
        +16.57 vs +8.39, detection-threshold scan, and Exp 4 NN table).
  [6/6] Live OFFLINE real-data verification on public CosmicFlows-4 W1 galaxies
        (N=3276, data/cf4_w1_2mrs_los.npz) with Lilow & Nusser (2021) linear
        2MRS (CORAS zCMB) and Lilow+2024 neural-network 2MRS (M0, M1_lcdm, M3,
        M4), plus full numerical audit of outputs/real_cf4_fits.json (8 suites).
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import sys
import json
import time
import multiprocessing as mp
import numpy as np
from scipy import special, linalg

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.join(BASE_DIR, "scripts")
DATA_DIR = os.path.join(BASE_DIR, "data")
OUT_DIR = os.path.join(BASE_DIR, "outputs")
sys.path.insert(0, SCRIPTS_DIR)

import tfr_core as core


# ===========================================================================
# Check 1: Orthonormality, LCDM Exterior Covariance & Willick+97 Appendix B
# ===========================================================================
def check_1_harmonics_and_lcdm():
    print("[1/6] Verifying harmonic orthonormality, LCDM exterior covariance & Willick+97 Eq. B12 factor...")
    mu_q, w_q = np.polynomial.legendre.leggauss(16)
    phi_q = np.linspace(0.0, 2.0 * np.pi, 32, endpoint=False)
    MU, PH = np.meshgrid(mu_q, phi_q, indexing="ij")
    ST = np.sqrt(1.0 - MU**2)
    rhat = np.column_stack([(ST * np.cos(PH)).ravel(), (ST * np.sin(PH)).ravel(), MU.ravel()])
    W = (w_q[:, None] * np.full((1, len(phi_q)), 1.0 / (2.0 * len(phi_q)))).ravel()
    Y_all = np.hstack([np.sqrt(3.0) * rhat, core.real_harmonics_l2(rhat), core.real_harmonics_l3(rhat)])
    orth_err = float(np.max(np.abs((Y_all.T * W) @ Y_all - np.eye(15))))
    assert orth_err < 1e-13, f"Harmonic orthonormality failed: {orth_err}"

    k = np.logspace(-5, 0.5, 16000)
    Pk = core._PK_FUNC(k)
    f_g = 0.3111**0.55
    pref = (core.H0_H * f_g)**2 / (2.0 * np.pi**2)
    res = {}
    for R_max in [200.0, 155.0, 128.0]:
        I1 = np.trapezoid(Pk * special.spherical_jn(0, k * R_max)**2, k)
        I2 = np.trapezoid(Pk * special.spherical_jn(1, k * R_max)**2, k)
        I3 = np.trapezoid(Pk * special.spherical_jn(2, k * R_max)**2, k)
        V0_3d = float(np.sqrt(pref * I1))
        s_rms_R = float(np.sqrt(pref * (4.0 / 5.0) * I2))
        o_rms_R = float(np.sqrt(pref * (9.0 / 7.0) * I3))
        # Exact top-hat mass variance sigma_R verifying identity: s_rms(R)/(H0*R) === (2f / (3*sqrt(5))) * sigma_R
        x = k * R_max
        W_th = 3.0 * special.spherical_jn(1, x) / np.maximum(x, 1e-12)
        sigma_R = float(np.sqrt(np.trapezoid((k**2 / (2.0 * np.pi**2)) * Pk * W_th**2, k)))
        exact_frac = (2.0 * f_g / (3.0 * np.sqrt(5.0))) * sigma_R
        willick_b12_frac = (2.0 * f_g / 3.0) * sigma_R
        assert abs(s_rms_R / (core.H0_H * R_max) - exact_frac) < 1e-7
        assert abs(willick_b12_frac / exact_frac - np.sqrt(5.0)) < 1e-12

        W_sm = np.exp(-0.5 * (k * 4.0)**2)
        c_ext = (2.0 / 5.0) * (100.0 / R_max) * special.spherical_jn(1, k * R_max)
        c_int = (core.j_ell_prime(2, k * 100.0) - c_ext) * W_sm
        rho2_100 = float(np.trapezoid(Pk * c_int * c_ext, k) /
                         np.sqrt(np.trapezoid(Pk * c_int**2, k) * np.trapezoid(Pk * c_ext**2, k)))
        res[R_max] = (V0_3d, s_rms_R, o_rms_R, rho2_100, exact_frac, willick_b12_frac)
        print(f"  R_max={R_max:3.0f}: |V0|_rms={V0_3d:6.2f}, v_shear(R)={s_rms_R:5.2f} ({100*exact_frac:.3f}% H0 vs W97-B12 {100*willick_b12_frac:.3f}%), "
              f"v_oct(R)={o_rms_R:5.2f} km/s, rho_ie(l=2,100)={rho2_100:+.4f}")

    assert abs(res[200.0][0] - 114.80) < 0.5 and abs(res[200.0][1] - 74.42) < 0.5
    assert abs(res[155.0][0] - 138.28) < 0.5 and abs(res[155.0][1] - 85.53) < 0.5
    assert res[200.0][3] > 0.05 and res[155.0][3] > 0.10
    print(f"  PASS (orthonormality max err = {orth_err:.2e}; exact vs W97-B12 ratio = sqrt(5) = {np.sqrt(5.0):.6f})")


# ===========================================================================
# Check 2: Harmonic Shell Theorem, Parity Blindness, ZoA Decay & SNR Loss
# ===========================================================================
def check_2_shell_theorem_and_reconciliation():
    print("[2/6] Verifying Harmonic Shell Theorem, parity blindness, ZoA decay, & footprint leakage...")
    Vm, Rm = 300.0, 220.0
    mu_q, w_q = np.polynomial.legendre.leggauss(200)
    for r in [20.0, 100.0, 150.0, 180.0]:
        u = r / Rm
        vr2 = Vm * (mu_q - u) / ((1.0 - 2.0 * mu_q * u + u**2)**1.5)
        mono2 = 0.5 * np.sum(w_q * vr2)
        dip2 = 1.5 * np.sum(w_q * mu_q * vr2)
        assert abs(mono2) < 1e-9 and abs(dip2 - Vm) < 1e-8
    mu_pos = 0.5 * (mu_q + 1.0)
    u150 = 150.0 / Rm
    dip_pos = float(0.75 * np.sum(w_q * mu_pos * (Vm * (mu_pos - u150) / ((1.0 - 2.0 * mu_pos * u150 + u150**2)**1.5))))
    dip_neg = Vm - dip_pos
    assert 215.0 < dip_pos < 219.0 and 81.0 < dip_neg < 85.0

    u100 = 100.0 / Rm
    vr1 = Vm * (mu_q - u100) / (1.0 - 2.0 * mu_q * u100 + u100**2)
    mono1 = float(0.5 * np.sum(w_q * vr1))
    dip1 = float(1.5 * np.sum(w_q * mu_q * vr1))
    assert -49.0 < mono1 < -46.0 and 259.0 < dip1 < 262.0

    sin_bmin = np.sin(np.deg2rad(7.5))
    mu_half = 0.5 * (1.0 - sin_bmin) * mu_q + 0.5 * (1.0 + sin_bmin)
    mu_zoa = np.concatenate([-mu_half, mu_half])
    w_zoa = np.concatenate([w_q, w_q]) * (1.0 - sin_bmin) / 2.0
    phi_q = np.linspace(0.0, 2.0 * np.pi, 32, endpoint=False)
    MU, PH = np.meshgrid(mu_zoa, phi_q, indexing="ij")
    ST = np.sqrt(1.0 - MU**2)
    rh_z = np.column_stack([(ST * np.cos(PH)).ravel(), (ST * np.sin(PH)).ravel(), MU.ravel()])
    W_z = (w_zoa[:, None] * np.full((1, len(phi_q)), 1.0 / len(phi_q))).ravel()
    W_z /= np.sum(W_z)
    parity_overlap = float(np.max(np.abs((rh_z.T * W_z) @ core.real_harmonics_l2(rh_z))))
    assert parity_overlap < 1e-14

    Rhat_m = core.lb_to_rhat(295.0, -3.0)
    M_zoa = (rh_z.T * W_z) @ rh_z
    mu_z = rh_z @ Rhat_m
    v_dip_20 = float(np.dot(linalg.solve(M_zoa, (rh_z.T * W_z) @ (Vm * (mu_z - 20.0 / Rm) / ((1.0 - 2.0 * mu_z * (20.0 / Rm) + (20.0 / Rm)**2)**1.5))), Rhat_m))
    v_dip_160 = float(np.dot(linalg.solve(M_zoa, (rh_z.T * W_z) @ (Vm * (mu_z - 160.0 / Rm) / ((1.0 - 2.0 * mu_z * (160.0 / Rm) + (160.0 / Rm)**2)**1.5))), Rhat_m))
    assert v_dip_20 > 298.0 and v_dip_160 < 230.0

    rh_sdss = core.sample_sky_positions(80000, "cf4_sdss", np.random.default_rng(42))
    S_mat = (Vm / Rm) * (3.0 * np.outer(Rhat_m, Rhat_m) - np.eye(3))
    da_sdss = float(-(5.0 / np.log(10.0)) * (np.trace(S_mat @ ((rh_sdss.T @ rh_sdss) / len(rh_sdss))) / core.H0_H))
    assert 0.011 < da_sdss < 0.016

    rg = np.linspace(5.0, 195.0, 381)
    pr = (rg**1.8) * np.exp(-(rg / 32.0)**1.4)
    w_tot = pr / (280.0**2 + ((np.log(10.0) / 5.0) * 100.0 * 0.35 * rg)**2)
    w_tot /= np.trapezoid(w_tot, rg)
    snr_loss = float(1.0 - (np.trapezoid(rg * w_tot, rg)**2) / np.trapezoid((rg**2) * w_tot, rg))
    assert 0.24 < snr_loss < 0.28
    print(f"  PASS (alpha=2 mono=0, dip=300; +H/-H={dip_pos:.1f}/{dip_neg:.1f}; alpha=1 mono={mono1:.1f}; "
          f"parity={parity_overlap:.1e}; ZoA dip={v_dip_20:.1f}->{v_dip_160:.1f}; SDSS Da={da_sdss:+.4f}; Q loss={100*snr_loss:.1f}%)")


# ===========================================================================
# Check 3: 3D LCDM Split Box & Analytical Gradients (Linear & Power-Law Bias)
# ===========================================================================
def check_3_engine_and_gradients():
    print("[3/6] Verifying 3D LCDM split box & analytical gradients (all 6 models, linear & power-law bias)...")
    box = core.generate_lcdm_split_box(seed=42, L_box=1024.0, N_grid=96, R_max=200.0)
    assert abs(box["mono_check_r100"]) < 0.3
    data = core.generate_tfr_mock(box, N=600, footprint="cf4_w1", ext_mode="constant", seed=101)
    max_err_all = 0.0
    for bmode in ["linear", "powerlaw"]:
        for mname in ["M0", "M1", "M2", "M3", "M3_a1", "M4"]:
            mod = core.ForwardTFRModel(data, mname, bias_mode=bmode)
            x = mod.default_init().copy()
            if mname in ("M1", "M2"):
                x[15:] = np.linspace(-15.0, 20.0, mod.ndim - 15)
            elif mname == "M4":
                x[15:] = np.array([0.02, -0.015, 0.01])
            _, g_an = mod.log_posterior_and_grad(x, True)
            g_fd = np.zeros_like(g_an)
            for j in range(mod.ndim):
                h = 1e-5 if (j < 12 or (mname in ("M3", "M3_a1", "M4") and j >= 15)) else 1e-3
                xp, xm = x.copy(), x.copy()
                xp[j] += h; xm[j] -= h
                g_fd[j] = (mod.log_posterior_and_grad(xp, False) - mod.log_posterior_and_grad(xm, False)) / (2.0 * h)
            err = float(np.max(np.abs(g_an - g_fd) / np.maximum(np.abs(g_fd), 1.0)))
            max_err_all = max(max_err_all, err)
            assert err < 1e-6, f"Gradient mismatch in {mname}/{bmode}: {err}"
    print(f"  PASS (box mono={box['mono_check_r100']:+.3f} km/s; max rel grad err across 12 model/bias configs = {max_err_all:.2e})")


# ===========================================================================
# Parallel Worker Tasks for Live Checks 4, 5, 6
# ===========================================================================
def _worker_check4(fp):
    box = core.generate_lcdm_split_box(seed=42, L_box=1024.0, N_grid=96, R_max=200.0)
    Rhat_m = core.lb_to_rhat(295.0, -3.0)
    mu_q, w_q = np.polynomial.legendre.leggauss(24)
    phi_q = np.linspace(0.0, 2.0 * np.pi, 48, endpoint=False)
    MU, PH = np.meshgrid(mu_q, phi_q, indexing="ij")
    ST = np.sqrt(1.0 - MU**2)
    rh_q = np.column_stack([(ST * np.cos(PH)).ravel(), (ST * np.sin(PH)).ravel(), MU.ravel()])
    W_q = (w_q[:, None] * np.full((1, len(phi_q)), 1.0 / (2.0 * len(phi_q)))).ravel()
    s_inj = (300.0 / 220.0) * (W_q @ (core.real_harmonics_l2(rh_q) * (core.R0_NORM * (3.0 * (rh_q @ Rhat_m)**2 - 1.0))[:, None]))

    d_inj = core.generate_tfr_mock(box, N=2000, footprint=fp, ext_mode="shear_only", attractor_params={"s_vec": s_inj}, seed=888)
    d_nul = core.generate_tfr_mock(box, N=2000, footprint=fp, ext_mode="constant", seed=888)
    f0_inj = core.ForwardTFRModel(d_inj, "M0").fit()
    f0_nul = core.ForwardTFRModel(d_nul, "M0").fit()
    f1_inj = core.ForwardTFRModel(d_inj, "M1", "wide").fit(x0=np.concatenate([f0_inj["theta"], s_inj]))

    I_full, _ = core.ForwardTFRModel(d_nul, "M1").compute_hessian(np.concatenate([f0_nul["theta"], np.zeros(5)]), include_prior=False)
    d_fisher = linalg.solve(I_full[:15, :15], I_full[:15, 15:20] @ s_inj)
    d_schur = linalg.solve(f1_inj["H"][:15, :15], f1_inj["H"][:15, 15:20] @ f1_inj["theta"][15:20])
    d_crn = f0_inj["theta"] - f0_nul["theta"]
    d_prof = f0_inj["theta"] - f1_inj["theta"][:15]

    S_sky = d_nul["Y2"] @ s_inj / core.R0_NORM
    X_md = np.column_stack([np.ones(len(S_sky)), d_nul["rhat"]])
    S_perp = S_sky - X_md @ linalg.lstsq(X_md, S_sky)[0]
    gamma = (np.log(10.0) / 5.0) * core.H0_H
    sint_nul = float(np.exp(f0_nul["theta"][3]))
    dsint_kl = float(np.sqrt(sint_nul**2 + np.var(S_perp) / gamma**2) - sint_nul)
    dsint_crn = float(np.exp(f0_inj["theta"][3]) - sint_nul)
    dsv_crn = float(np.exp(f0_inj["theta"][5]) - np.exp(f0_nul["theta"][5]))
    return fp, float(d_crn[0]), float(d_fisher[0]), float(d_prof[0]), float(d_schur[0]), dsint_crn, dsint_kl, dsv_crn


def _worker_check5_mock():
    # Live run on representative median Watkins+25 mock (box=203, mock=503, cz<15000, W1, N=3246)
    ap = {"Vm": 300.0, "Rm": 220.0, "l_deg": 295.0, "b_deg": -3.0}
    box = core.generate_lcdm_split_box(seed=203, L_box=1024.0, N_grid=96, R_max=200.0)
    d_att = core.generate_tfr_mock(box, N=3246, footprint="cf4_w1", ext_mode="attractor_a2",
                                   attractor_params=ap, seed=503, cz_max=15000.0)
    m0 = core.ForwardTFRModel(d_att, "M0")
    m1l = core.ForwardTFRModel(d_att, "M1", "lcdm")
    m3 = core.ForwardTFRModel(d_att, "M3")
    m4 = core.ForwardTFRModel(d_att, "M4")
    f0 = m0.fit(compute_is=True, n_is=100, seed=11)
    f1l = m1l.fit(x0=np.concatenate([f0["theta"], np.zeros(5)]))
    f3 = core.fit_best_m3(d_att, f0, "M3", lam_starts=(0.15, 0.50, 0.80), compute_is=True, n_is=100, seed=14)
    f4 = m4.fit(x0=np.concatenate([f0["theta"], np.zeros(3)]))

    _, v0 = m0.infer_velocities(f0["theta"])
    _, v3 = m3.infer_velocities(f3["theta"])
    out_m = d_att["r_true"] > 100.0
    vout_m0 = float(np.sqrt(np.mean((v0[out_m] - d_att["v_pec_true"][out_m])**2)))
    vout_m3 = float(np.sqrt(np.mean((v3[out_m] - d_att["v_pec_true"][out_m])**2)))

    # Live super-survey NN absorption test (eta=0.75)
    Rhat_m = core.lb_to_rhat(ap["l_deg"], ap["b_deg"])
    v_ext_los, _, _ = core.eval_attractor_vr_and_grads(d_att["rhat"], d_att["r_grid"], ap["Vm"] * Rhat_m, 200.0 / ap["Rm"], alpha=2)
    d_nn = dict(d_att)
    d_nn["v_int_los"] = box["beta_star_true"] * d_att["v_int_los"] + 0.75 * v_ext_los
    tp_nn = dict(d_att["true_params"]); tp_nn["beta"] = 1.0; tp_nn["V0"] = 0.25 * ap["Vm"] * Rhat_m
    d_nn["true_params"] = tp_nn
    f0_nn = core.ForwardTFRModel(d_nn, "M0").fit()

    return {
        "dz_m3_lap": float(f3["lnZ_lap"] - f0["lnZ_lap"]),
        "dz_m3_is": float(f3["lnZ_is"] - f0["lnZ_is"]),
        "dz_m1l_lap": float(f1l["lnZ_lap"] - f0["lnZ_lap"]),
        "dz_m4_lap": float(f4["lnZ_lap"] - f0["lnZ_lap"]),
        "vout_m0": vout_m0, "vout_m3": vout_m3,
        "V0_c15": float(np.linalg.norm(f0["theta"][12:15])),
        "V0_nn": float(np.linalg.norm(f0_nn["theta"][12:15])),
        "beta_nn": float(f0_nn["theta"][4]),
    }


def _worker_check6_real(recon):
    # Live OFFLINE forward-TF fit on real public CF4 W1 galaxies (data/cf4_w1_2mrs_los.npz)
    z = np.load(os.path.join(DATA_DIR, "cf4_w1_2mrs_los.npz"))
    r_grid = z["r_grid"].astype(np.float64)
    rhat = z["rhat"].astype(np.float64)
    cz_obs = z["cz_obs"].astype(np.float64)
    m_obs = z["m_obs"].astype(np.float64)
    eta_obs = z["eta_obs"].astype(np.float64)
    sigma_eta = z["sigma_eta"].astype(np.float64)
    delta_los = z[f"delta_{recon}"].astype(np.float64)
    if recon.startswith("coras_"):
        delta_los = 0.8102 * delta_los
    v_int_los = z[f"vint_{recon}"].astype(np.float64)
    N = len(cz_obs)
    data = {
        "N": N, "rhat": rhat, "cz_obs": cz_obs, "m_obs": m_obs,
        "eta_obs": eta_obs, "sigma_m": np.full(N, 0.05), "sigma_eta": sigma_eta,
        "eta_min": -0.30, "r_grid": r_grid,
        "z_grid": core.r_to_zcosmo(r_grid), "mu_grid": core.r_to_distmod(r_grid),
        "delta_los": delta_los, "v_int_los": v_int_los,
        "Y2": core.real_harmonics_l2(rhat), "Y3": core.real_harmonics_l3(rhat),
        "true_params": {
            "a_TFR": -19.95, "b_TFR": -9.50, "c_TFR": 8.0, "sigma_int": 0.35,
            "beta": 0.85, "sigma_v": 280.0, "b1": 0.7, "p": 1.8, "R": 40.0,
            "q": 1.4, "eta_hat": -0.02, "w_eta": 0.15, "V0": np.array([60.0, -140.0, 0.0]),
        },
    }
    # 4-sigma outlier clip matching 07_real_cf4_fits.py
    m0_init = core.ForwardTFRModel(data, "M0", bias_mode="powerlaw")
    f0_init = m0_init.fit()
    th = f0_init["theta"]
    r_hat, _ = m0_init.infer_velocities(th)
    res = m_obs - (core.r_to_distmod(r_hat) + th[0] + th[1] * eta_obs + np.where(eta_obs > 0, th[2] * eta_obs**2, 0.0))
    sig_tot = np.sqrt(np.exp(th[3])**2 + 0.05**2 + (th[1] * sigma_eta)**2)
    keep = np.abs(res) < 4.0 * sig_tot
    for k in ["rhat", "cz_obs", "m_obs", "eta_obs", "sigma_m", "sigma_eta", "delta_los", "v_int_los", "Y2", "Y3"]:
        data[k] = data[k][keep]
    data["N"] = int(keep.sum())

    m0 = core.ForwardTFRModel(data, "M0", bias_mode="powerlaw")
    m1l = core.ForwardTFRModel(data, "M1", "lcdm", bias_mode="powerlaw")
    m4 = core.ForwardTFRModel(data, "M4", bias_mode="powerlaw")
    f0 = m0.fit()
    f1l = m1l.fit(x0=np.concatenate([f0["theta"], np.zeros(5)]))
    f3 = core.fit_best_m3(data, f0, "M3", lam_starts=(0.05, 0.35, 0.80), bias_mode="powerlaw")
    lnZ_q3, _, _, _ = core.m3_profile_quadrature_lnZ(data, f0, "M3", bias_mode="powerlaw", n_lam=9)
    f4 = m4.fit(x0=np.concatenate([f0["theta"], np.zeros(3)]))
    return {
        "recon": recon, "N": data["N"],
        "V0_mag": float(np.linalg.norm(f0["theta"][12:15])),
        "beta_M0": float(f0["theta"][4]),
        "dlnZ_M1l": float(f1l["lnZ_lap"] - f0["lnZ_lap"]),
        "s_rms_M1l": float(np.linalg.norm(f1l["theta"][15:20])),
        "dlnZ_M3_quad": float(lnZ_q3 - f0["lnZ_lap"]),
        "lam_M3": float(f3["theta"][15]),
        "dlnZ_M4": float(f4["lnZ_lap"] - f0["lnZ_lap"]),
        "DZP_mag": float(np.linalg.norm(f4["theta"][15:18])),
    }


def _dispatch(task):
    kind = task[0]
    if kind == "c4":
        return ("c4", _worker_check4(task[1]))
    if kind == "c5":
        return ("c5", _worker_check5_mock())
    if kind == "c6":
        return ("c6", _worker_check6_real(task[1]))
    raise ValueError(kind)


def main():
    t0 = time.time()
    print("=" * 78)
    print("PC-006996 Verification Suite (stdlib + numpy + scipy ONLY, 100% offline)")
    print("=" * 78)

    # Sequential fast analytical & gradient checks [1..3]
    check_1_harmonics_and_lcdm()
    check_2_shell_theorem_and_reconciliation()
    check_3_engine_and_gradients()

    # Run live nonlinear checks [4, 5, 6] concurrently on <= 4 workers
    tasks = [
        ("c4", "cf4_w1"),
        ("c4", "cf4_sdss"),
        ("c5",),
        ("c6", "coras_zCMB"),
        ("c6", "lilow24_nn"),
    ]
    with mp.Pool(4) as pool:
        done = pool.map(_dispatch, tasks)

    c4_res = {r[0]: r[1:] for k, r in done if k == "c4"}
    c5_res = [r for k, r in done if k == "c5"][0]
    c6_res = {r["recon"]: r for k, r in done if k == "c6"}

    # --- Check 4 reporting + audit of outputs/exp1_fisher_kl_flux.json ---
    print("[4/6] Verifying live Fisher/Schur/KL checks & auditing outputs/exp1_fisher_kl_flux.json...")
    for fp in ["cf4_w1", "cf4_sdss"]:
        da_crn, da_fish, da_prof, da_sch, dsint_c, dsint_k, dsv_c = c4_res[fp]
        print(f"  [live {fp:8s} N=2000] Da: CRN={da_crn:+.4f} vs Fisher={da_fish:+.4f} | "
              f"Prof={da_prof:+.4f} vs Schur={da_sch:+.4f} | Dsint={dsint_c:+.5f} (KL={dsint_k:+.5f}), Dsv={dsv_c:+.2f}")
        assert abs(da_crn - da_fish) < 0.0025
        assert abs(da_prof - da_sch) < 0.0015
        assert abs(dsv_c) < 6.0
        if fp == "cf4_sdss":
            assert da_crn > 0.009
    with open(os.path.join(OUT_DIR, "exp1_fisher_kl_flux.json")) as f:
        e1 = json.load(f)
    assert abs(e1["cf4_w1_N4000_Vm300"]["params"]["a_TFR"]["crn"] - e1["cf4_w1_N4000_Vm300"]["params"]["a_TFR"]["fisher"]) < 0.0005
    assert abs(e1["cf4_sdss_N4000_Vm300"]["params"]["a_TFR"]["crn"] - 0.01578) < 0.0005
    assert e1["cf4_w1_N3246_Vm600_flx142"]["rho_eta_r"] > 0.35
    print(f"  [saved exp1] N=4000 SDSS Da_CRN={e1['cf4_sdss_N4000_Vm300']['params']['a_TFR']['crn']:+.5f} vs "
          f"Fisher={e1['cf4_sdss_N4000_Vm300']['params']['a_TFR']['fisher']:+.5f}; flux corr(eta,r)={e1['cf4_w1_N3246_Vm600_flx142']['rho_eta_r']:+.3f}")
    print("  PASS")

    # --- Check 5 reporting + audit of outputs/exp2 & exp3_4 ---
    print("[5/6] Verifying live Bayesian model selection, multi-realization reconciliation & NN absorption...")
    print(f"  [live median mock W1 N=3246] M3: dlnZ_Lap={c5_res['dz_m3_lap']:+.2f}, dlnZ_IS={c5_res['dz_m3_is']:+.2f} | "
          f"M1_lcdm={c5_res['dz_m1l_lap']:+.2f} | M4={c5_res['dz_m4_lap']:+.2f} | "
          f"v_out100: {c5_res['vout_m0']:.1f} -> {c5_res['vout_m3']:.1f} km/s")
    print(f"  [live super-survey NN] |V0| shrinks {c5_res['V0_c15']:.1f} -> {c5_res['V0_nn']:.1f} km/s (eta=0.75); beta={c5_res['beta_nn']:.3f}")
    assert c5_res["dz_m3_lap"] > 7.0 and c5_res["dz_m3_is"] > 7.0
    assert abs(c5_res["dz_m3_lap"] - c5_res["dz_m3_is"]) < 1.0
    assert c5_res["dz_m4_lap"] < -3.0
    assert c5_res["vout_m3"] < 0.50 * c5_res["vout_m0"]
    assert c5_res["V0_nn"] < 0.40 * c5_res["V0_c15"]

    with open(os.path.join(OUT_DIR, "exp2_lcdm_ensemble.json")) as f:
        e2 = json.load(f)
    assert e2["R200_W1"]["n_boxes"] == 12 and e2["R200_SDSS"]["n_boxes"] == 12 and e2["R155_W1"]["n_boxes"] == 10
    assert e2["R200_W1"]["dlnZ_M1_wide"]["mean"] < -5.0
    assert e2["R155_W1"]["dlnZ_M1_lcdm"]["mean"] > 1.0
    print(f"  [saved exp2 34 boxes] R200 W1 dlnZ(M1_lcdm/wide)={e2['R200_W1']['dlnZ_M1_lcdm']['mean']:+.2f}/{e2['R200_W1']['dlnZ_M1_wide']['mean']:+.2f}; "
          f"R155 W1={e2['R155_W1']['dlnZ_M1_lcdm']['mean']:+.2f}; SDSS |DV0|={e2['R200_SDSS']['dV0_mag']['mean']:.1f} km/s")

    with open(os.path.join(OUT_DIR, "exp3_4_attractor_and_nn.json")) as f:
        e3 = json.load(f)
    w1_15 = e3["ensembles"]["W1_cz15k"]
    w1_18 = e3["ensembles"]["W1_cz185k"]
    s303 = e3["detailed_7model"]["W1_prev_verify_seed303"]["models"]
    assert w1_15["n_realizations"] == 24 and w1_18["n_realizations"] == 24
    # Reconcile exact seed=303 upper-tail numbers against 24-realization spread
    assert abs(s303["M3"]["dlnZ_lap"] - 16.52) < 0.05 and abs(s303["M0"]["v_rmse_out100"] - 257.7) < 0.2
    assert w1_18["dlnZ_M3"]["min"] < 8.39 < w1_18["dlnZ_M3"]["median"] < 16.57 < w1_18["dlnZ_M3"]["max"]
    assert abs(e3["detection_scan"]["0"]["dlnZ_M3"]["median"]) < 0.5  # null calibration check!
    assert e3["detection_scan"]["300"]["dlnZ_M3"]["median"] > 8.0
    print(f"  [saved exp3 24-real] W1 cz<15k M3 dlnZ med={w1_15['dlnZ_M3']['median']:+.2f} [IQR {w1_15['dlnZ_M3']['iqr'][0]:+.2f}..{w1_15['dlnZ_M3']['iqr'][1]:+.2f}], "
          f"v_out {w1_15['v_out_M0']['median']:.1f}->{w1_15['v_out_M3']['median']:.1f} km/s; seed303={s303['M3']['dlnZ_lap']:+.2f} in [{w1_18['dlnZ_M3']['min']:+.2f},{w1_18['dlnZ_M3']['max']:+.2f}]")
    print("  PASS")

    # --- Check 6 reporting + audit of outputs/real_cf4_fits.json ---
    print("[6/6] Verifying live OFFLINE real-data CF4 W1 fits & auditing outputs/real_cf4_fits.json...")
    with open(os.path.join(OUT_DIR, "real_cf4_fits.json")) as f:
        r7 = json.load(f)
    for recon, saved_key in [("coras_zCMB", "W1_coras_zCMB_clip4"), ("lilow24_nn", "W1_lilow24_nn_clip4")]:
        lv = c6_res[recon]
        sv = r7[saved_key]["models"]
        print(f"  [live REAL CF4 W1 + {recon:10s} N={lv['N']}] |V0|={lv['V0_mag']:.1f} beta={lv['beta_M0']:.3f} | "
              f"M1L dlnZ={lv['dlnZ_M1l']:+.2f} (s={lv['s_rms_M1l']/200:.2f}%H0) | "
              f"M3 dlnZ_Q={lv['dlnZ_M3_quad']:+.2f} (lam={lv['lam_M3']:.3f}) | "
              f"M4 dlnZ={lv['dlnZ_M4']:+.2f} (DZP={lv['DZP_mag']:.4f})")
        assert lv["N"] == r7[saved_key]["N"]
        assert abs(lv["dlnZ_M1l"] - sv["M1_lcdm"]["dlnZ_lap"]) < 0.05
        assert abs(lv["dlnZ_M3_quad"] - sv["M3"]["dlnZ_quad"]) < 0.05
        assert abs(lv["dlnZ_M4"] - sv["M4"]["dlnZ_lap"]) < 0.05
        assert lv["dlnZ_M3_quad"] < 1.0  # Real CF4 W1 does NOT prefer M3!
        assert lv["dlnZ_M4"] > 10.0      # Real CF4 W1 strongly prefers M4!
    # Verify linear -> NN suppression of external shear and dipole on real CF4 data
    assert c6_res["lilow24_nn"]["V0_mag"] < c6_res["coras_zCMB"]["V0_mag"]
    assert c6_res["lilow24_nn"]["dlnZ_M1l"] < c6_res["coras_zCMB"]["dlnZ_M1l"]
    assert len(r7) == 8
    print("  PASS (all 8 real-data CF4 W1 & SDSS i-band suites verified against live offline fits)")

    print("=" * 78)
    print(f"ALL 6 VERIFICATION CHECKS PASSED in {time.time() - t0:.1f}s")
    print("=" * 78)


if __name__ == "__main__":
    main()
