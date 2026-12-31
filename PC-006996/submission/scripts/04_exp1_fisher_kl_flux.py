#!/usr/bin/env python3
"""
04_exp1_fisher_kl_flux.py — Verification item 4 for PC-006996:
  (a) Paired common-random-number (CRN) nonlinear forward-TF test of the
      1st-order Fisher-projection bias law Delta_psi = +I_{psi,psi}^{-1} I_{psi,s} s,
      Schur-complement profile identity, and 2nd-order KL scatter-partition theorem
      (Delta sigma_int^2 = Var_sky(S_perp)/gamma^2, Delta sigma_v^2 = 0)
      on CF4 W1 and CF4 SDSS footprints (N=4000, pure Watkins+25 l=2 shear).
  (b) Apparent-magnitude flux-limited selection test (m_lim=14.2, N=3246, W1,
      Vm=600, Rm=220) demonstrating eta-r selection coupling into TF slope b_TFR
      and confirming the 2nd-order KL scatter-partition law at high shear amplitude.

Outputs:
  /workspace/submission/PC-006996/outputs/exp1_fisher_kl_flux.json
  /workspace/submission/PC-006996/outputs/exp1_fisher_kl_flux.txt
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import sys, json, time
import multiprocessing as mp
import numpy as np
from scipy import linalg

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
OUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUT_DIR, exist_ok=True)
sys.path.insert(0, SCRIPT_DIR)
import tfr_core as core


def watkins_shear_vec(Vm=300.0, Rm=220.0, l_deg=295.0, b_deg=-3.0):
    Rhat_m = core.lb_to_rhat(l_deg, b_deg)
    mu_q, w_q = np.polynomial.legendre.leggauss(24)
    phi_q = np.linspace(0.0, 2.0 * np.pi, 48, endpoint=False)
    MU, PH = np.meshgrid(mu_q, phi_q, indexing="ij")
    ST = np.sqrt(1.0 - MU**2)
    rh_q = np.column_stack([(ST * np.cos(PH)).ravel(), (ST * np.sin(PH)).ravel(), MU.ravel()])
    W_q = (w_q[:, None] * np.full((1, len(phi_q)), 1.0 / (2.0 * len(phi_q)))).ravel()
    s_unit = W_q @ (core.real_harmonics_l2(rh_q) * (core.R0_NORM * (3.0 * (rh_q @ Rhat_m)**2 - 1.0))[:, None])
    return (Vm / Rm) * s_unit


def run_case(args):
    label, fp, N, Vm, m_lim, seed = args
    box = core.generate_lcdm_split_box(seed=42, L_box=1024.0, N_grid=96, R_max=200.0)
    s_inj = watkins_shear_vec(Vm=Vm, Rm=220.0)
    d_inj = core.generate_tfr_mock(box, N=N, footprint=fp, ext_mode="shear_only",
                                   attractor_params={"s_vec": s_inj}, seed=seed, m_lim=m_lim)
    d_nul = core.generate_tfr_mock(box, N=N, footprint=fp, ext_mode="constant",
                                   seed=seed, m_lim=m_lim)

    f0_inj = core.ForwardTFRModel(d_inj, "M0").fit()
    f0_nul = core.ForwardTFRModel(d_nul, "M0").fit()
    f1_inj = core.ForwardTFRModel(d_inj, "M1", "wide").fit(x0=np.concatenate([f0_inj["theta"], s_inj]))

    I_full, _ = core.ForwardTFRModel(d_nul, "M1").compute_hessian(
        np.concatenate([f0_nul["theta"], np.zeros(5)]), include_prior=False)
    d_fisher = linalg.solve(I_full[:15, :15], I_full[:15, 15:20] @ s_inj)
    d_schur = linalg.solve(f1_inj["H"][:15, :15], f1_inj["H"][:15, 15:20] @ f1_inj["theta"][15:20])
    d_crn = f0_inj["theta"] - f0_nul["theta"]
    d_prof = f0_inj["theta"] - f1_inj["theta"][:15]

    S_sky = d_nul["Y2"] @ s_inj / core.R0_NORM
    X_md = np.column_stack([np.ones(len(S_sky)), d_nul["rhat"]])
    S_perp = S_sky - X_md @ linalg.lstsq(X_md, S_sky)[0]
    gamma = (np.log(10.0) / 5.0) * core.H0_H
    sint_nul = float(np.exp(f0_nul["theta"][3]))
    sint_inj = float(np.exp(f0_inj["theta"][3]))
    dsint_kl = float(np.sqrt(sint_nul**2 + np.var(S_perp) / gamma**2) - sint_nul)
    dsint_crn = sint_inj - sint_nul
    dsv_crn = float(np.exp(f0_inj["theta"][5]) - np.exp(f0_nul["theta"][5]))

    # Analytic monopole approximation for a_TFR
    S_mat = core.s_vec_to_tensor(s_inj, core.R0_NORM)
    M_sky = (d_nul["rhat"].T @ d_nul["rhat"]) / len(d_nul["rhat"])
    da_mono = float(-(5.0 / np.log(10.0)) * np.trace(S_mat @ M_sky) / core.H0_H)

    # Correlation between eta_obs and r_true (measures flux-limit coupling)
    rho_eta_r = float(np.corrcoef(d_nul["eta_obs"], d_nul["r_true"])[0, 1])

    idx_map = {"a_TFR": 0, "b_TFR": 1, "c_TFR": 2, "beta": 4, "Vx": 12, "Vy": 13, "Vz": 14}
    params = {}
    for pname, idx in idx_map.items():
        params[pname] = {
            "crn": float(d_crn[idx]),
            "fisher": float(d_fisher[idx]),
            "prof": float(d_prof[idx]),
            "schur": float(d_schur[idx]),
            "std_M0": float(f0_nul["std"][idx]),
        }
    return label, {
        "footprint": fp, "N": N, "Vm": Vm, "m_lim": m_lim, "seed": seed,
        "rho_eta_r": rho_eta_r,
        "da_mono_analytic": da_mono,
        "params": params,
        "dsint_crn": dsint_crn, "dsint_kl": dsint_kl,
        "dsv_crn": dsv_crn, "dsv_kl": 0.0,
        "dsv_err_M0": float(np.exp(f0_nul["theta"][5]) * f0_nul["std"][5]),
    }


def main():
    t0 = time.time()
    cases = [
        ("cf4_w1_N4000_Vm300",      "cf4_w1",   4000, 300.0, None, 888),
        ("cf4_sdss_N4000_Vm300",    "cf4_sdss", 4000, 300.0, None, 888),
        ("cf4_w1_N3246_Vm600_noflx","cf4_w1",   3246, 600.0, None, 777),
        ("cf4_w1_N3246_Vm600_flx142","cf4_w1",  3246, 600.0, 14.2, 777),
    ]
    with mp.Pool(4) as pool:
        results = dict(pool.map(run_case, cases))

    with open(os.path.join(OUT_DIR, "exp1_fisher_kl_flux.json"), "w") as f:
        json.dump(results, f, indent=2)

    lines = ["=" * 90, "EXP 1: FISHER PROJECTION, SCHUR COMPLEMENT, KL SCATTER PARTITION & FLUX SELECTION", "=" * 90]
    for label, _, _, _, _, _ in cases:
        r = results[label]
        lines.append(f"\n--- {label} (fp={r['footprint']}, N={r['N']}, Vm={r['Vm']}, m_lim={r['m_lim']}, corr(eta,r)={r['rho_eta_r']:+.3f}) ---")
        lines.append(f"  Analytic monopole Da_TFR = {r['da_mono_analytic']:+.4f} mag")
        lines.append(f"  {'Param':8s} {'CRN':>10s} {'Fisher':>10s} {'Prof':>10s} {'Schur':>10s} {'1sig_M0':>10s}")
        for pn in ["a_TFR", "b_TFR", "c_TFR", "beta", "Vx", "Vy", "Vz"]:
            p = r["params"][pn]
            lines.append(f"  {pn:8s} {p['crn']:+10.5f} {p['fisher']:+10.5f} {p['prof']:+10.5f} {p['schur']:+10.5f} {p['std_M0']:10.5f}")
        lines.append(f"  Dsint: CRN={r['dsint_crn']:+.5f} vs KL={r['dsint_kl']:+.5f} mag | "
                     f"Dsv: CRN={r['dsv_crn']:+.2f} vs KL=0.00 km/s (1sig={r['dsv_err_M0']:.1f} km/s)")
    lines.append(f"\nElapsed: {time.time() - t0:.1f}s")
    report = "\n".join(lines)
    with open(os.path.join(OUT_DIR, "exp1_fisher_kl_flux.txt"), "w") as f:
        f.write(report + "\n")
    print(report)


if __name__ == "__main__":
    main()
