#!/usr/bin/env python3
"""
07_real_cf4_fits.py — Forward Tully-Fisher model comparison (M0, M1_lcdm,
M1_wide, M2_lcdm, M3, M3_a1, M4) directly on the real public CosmicFlows-4
Tully-Fisher catalogs (Kourkchi+2020, ApJ 902, 145; VizieR J/ApJ/902/145)
conditioned on two published real-space 2MRS reconstructions (R_max=200 Mpc/h):
  - Lilow & Nusser (2021, MNRAS 507, 1557, CORAS): linear Wiener-filter 2MRS
    (zLG primary, zCMB cross-check; constant CF3 offset (+95,-172,+28) km/s
     subtracted inside R<=200 h^-1 Mpc to isolate the purely internal field).
  - Lilow, Ganeschaiah Veena & Nusser (2024, arXiv:2404.02278, 2MRS-NeuralNet):
    neural-network 2MRS reconstruction (linear and power-law galaxy bias).

Runs completely offline from /workspace/submission/PC-006996/data/*.npz.
Outputs:
  /workspace/submission/PC-006996/outputs/real_cf4_fits.json
  /workspace/submission/PC-006996/outputs/real_cf4_fits.txt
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
DATA_DIR = os.path.join(BASE_DIR, "data")
OUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUT_DIR, exist_ok=True)
sys.path.insert(0, SCRIPT_DIR)
import tfr_core as core


def load_real_dataset(band, recon, clip_sigma=4.0, bias_mode="linear"):
    z = np.load(os.path.join(DATA_DIR, f"cf4_{band}_2mrs_los.npz"))
    r_grid = z["r_grid"].astype(np.float64)
    rhat = z["rhat"].astype(np.float64)
    cz_obs = z["cz_obs"].astype(np.float64)
    m_obs = z["m_obs"].astype(np.float64)
    eta_obs = z["eta_obs"].astype(np.float64)
    sigma_eta = z["sigma_eta"].astype(np.float64)
    delta_los = z[f"delta_{recon}"].astype(np.float64)
    if recon.startswith("coras_"):
        # CORAS stores deltaNorm = delta / sigma_8 (Planck-2018 sigma_8 = 0.8102);
        # convert to physical delta so 1 + delta > 0 everywhere (min ~ +0.186).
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
            "a_TFR": -19.95 if band == "w1" else -19.50,
            "b_TFR": -9.50 if band == "w1" else -8.20,
            "c_TFR": 8.0, "sigma_int": 0.35, "beta": 0.85, "sigma_v": 280.0,
            "b1": 0.8 if bias_mode == "linear" else 0.7,
            "p": 1.8, "R": 40.0, "q": 1.4,
            "eta_hat": -0.02, "w_eta": 0.15, "V0": np.array([60.0, -140.0, 0.0]),
        },
    }
    n_drop = 0
    if clip_sigma is not None:
        m0_init = core.ForwardTFRModel(data, "M0", bias_mode=bias_mode)
        f0_init = m0_init.fit()
        th = f0_init["theta"]
        r_hat, _ = m0_init.infer_velocities(th)
        mu_hat = core.r_to_distmod(r_hat)
        M_hat = th[0] + th[1] * eta_obs + np.where(eta_obs > 0, th[2] * eta_obs**2, 0.0)
        res = m_obs - (mu_hat + M_hat)
        sig_tot = np.sqrt(np.exp(th[3])**2 + 0.05**2 + (th[1] * sigma_eta)**2)
        keep = np.abs(res) < clip_sigma * sig_tot
        n_drop = int((~keep).sum())
        for k in ["rhat", "cz_obs", "m_obs", "eta_obs", "sigma_m", "sigma_eta",
                  "delta_los", "v_int_los", "Y2", "Y3"]:
            data[k] = data[k][keep]
        data["N"] = int(keep.sum())
    return data, n_drop


def run_one_combo(spec):
    key, band, recon, clip_sigma, bias_mode, run_is = spec
    t0 = time.time()
    data, n_drop = load_real_dataset(band, recon, clip_sigma=clip_sigma, bias_mode=bias_mode)
    n_is = 150 if run_is else 0

    m0 = core.ForwardTFRModel(data, "M0", bias_mode=bias_mode)
    f0 = m0.fit(compute_is=run_is, n_is=n_is, seed=101)

    m1l = core.ForwardTFRModel(data, "M1", "lcdm", bias_mode=bias_mode)
    f1l = m1l.fit(x0=np.concatenate([f0["theta"], np.zeros(5)]), compute_is=run_is, n_is=n_is, seed=102)

    m1w = core.ForwardTFRModel(data, "M1", "wide", bias_mode=bias_mode)
    f1w = m1w.fit(x0=np.concatenate([f0["theta"], np.zeros(5)]), compute_is=run_is, n_is=n_is, seed=103)

    m2l = core.ForwardTFRModel(data, "M2", "lcdm", bias_mode=bias_mode)
    f2l = m2l.fit(x0=np.concatenate([f1l["theta"], np.zeros(7)]), compute_is=False)

    f3 = core.fit_best_m3(data, f0, "M3", lam_starts=(0.05, 0.25, 0.55, 0.80),
                          compute_is=run_is, n_is=n_is, seed=104, bias_mode=bias_mode)
    m3 = core.ForwardTFRModel(data, "M3", bias_mode=bias_mode)
    lnZ_q3, lam_g3, lnZ15_3, ll15_3 = core.m3_profile_quadrature_lnZ(
        data, f0, "M3", bias_mode=bias_mode, n_lam=9)

    f3a1 = core.fit_best_m3(data, f0, "M3_a1", lam_starts=(0.05, 0.25, 0.55, 0.80),
                            compute_is=run_is, n_is=n_is, seed=105, bias_mode=bias_mode)
    m3a1 = core.ForwardTFRModel(data, "M3_a1", bias_mode=bias_mode)
    lnZ_q3a1, lam_g3a1, lnZ15_3a1, ll15_3a1 = core.m3_profile_quadrature_lnZ(
        data, f0, "M3_a1", bias_mode=bias_mode, n_lam=9)

    m4 = core.ForwardTFRModel(data, "M4", bias_mode=bias_mode)
    f4 = m4.fit(x0=np.concatenate([f0["theta"], np.zeros(3)]), compute_is=run_is, n_is=n_is, seed=106)

    # Inferred velocities & distances comparison (outer r > 100 h^-1 Mpc under M0)
    r0, v0 = m0.infer_velocities(f0["theta"])
    out_m = r0 > 100.0
    v_models = {
        "M0": v0,
        "M1_lcdm": m1l.infer_velocities(f1l["theta"])[1],
        "M1_wide": m1w.infer_velocities(f1w["theta"])[1],
        "M2_lcdm": m2l.infer_velocities(f2l["theta"])[1],
        "M3": m3.infer_velocities(f3["theta"])[1],
        "M3_a1": m3a1.infer_velocities(f3a1["theta"])[1],
        "M4": m4.infer_velocities(f4["theta"])[1],
    }

    models_out = {}
    for mlabel, f in [("M0", f0), ("M1_lcdm", f1l), ("M1_wide", f1w),
                      ("M2_lcdm", f2l), ("M3", f3), ("M3_a1", f3a1), ("M4", f4)]:
        th, se = f["theta"], f["std"]
        Vnorm, Vl, Vb = core.vec_to_lb(th[12:15])
        entry = {
            "ll": float(f["ll"]),
            "2dlnL": float(2.0 * (f["ll"] - f0["ll"])),
            "lnZ_lap": float(f["lnZ_lap"]),
            "dlnZ_lap": float(f["lnZ_lap"] - f0["lnZ_lap"]),
            "lnZ_is": float(f["lnZ_is"]),
            "dlnZ_is": float(f["lnZ_is"] - f0["lnZ_is"]),
            "lnZ_is_err": float(f["lnZ_is_err"]),
            "a_TFR": float(th[0]), "a_TFR_err": float(se[0]),
            "b_TFR": float(th[1]), "b_TFR_err": float(se[1]),
            "c_TFR": float(th[2]), "c_TFR_err": float(se[2]),
            "sigma_int": float(np.exp(th[3])),
            "beta": float(th[4]), "beta_err": float(se[4]),
            "sigma_v": float(np.exp(th[5])),
            "b1": float(th[6]),
            "V0_vec": [float(x) for x in th[12:15]],
            "V0_mag": Vnorm, "V0_l": Vl, "V0_b": Vb,
            "dv_rms_all": float(np.sqrt(np.mean((v_models[mlabel] - v0)**2))),
            "dv_rms_gt100": float(np.sqrt(np.mean((v_models[mlabel][out_m] - v0[out_m])**2))) if out_m.any() else 0.0,
            "success": f["success"],
        }
        if mlabel.startswith("M1") or mlabel == "M2_lcdm":
            s_vec = th[15:20]
            s_rms_200 = float(np.sqrt(np.sum(s_vec**2)))
            S_mat = core.s_vec_to_tensor(s_vec, core.R0_NORM)
            evals, evecs = np.linalg.eigh(S_mat)
            # Principal outflow (max eval) and inflow (min eval) axes
            _, l_out, b_out = core.vec_to_lb(evecs[:, 2])
            _, l_in, b_in = core.vec_to_lb(evecs[:, 0])
            entry["s_vec"] = [float(x) for x in s_vec]
            entry["s_rms_200"] = s_rms_200
            entry["shear_pct_H0"] = float(s_rms_200 / 200.0)  # % of H0 (since H0=100 km/s/(h^-1 Mpc))
            entry["shear_evals_km_s_Mpc"] = [float(x) for x in evals]
            entry["shear_outflow_lb"] = [l_out, b_out]
            entry["shear_inflow_lb"] = [l_in, b_in]
        elif mlabel in ("M3", "M3_a1"):
            lam = float(th[15])
            entry["lam"] = lam
            entry["lam_err"] = float(se[15])
            entry["lam_at_bound"] = bool(f["at_bound"][15])
            entry["Rm_hMpc"] = float(core.R0_NORM / lam) if lam > 1e-4 else float("inf")
            lnZ_q = lnZ_q3 if mlabel == "M3" else lnZ_q3a1
            entry["lnZ_quad"] = float(lnZ_q)
            entry["dlnZ_quad"] = float(lnZ_q - f0["lnZ_lap"])
            entry["lam_profile"] = {
                "lam": lam_g3 if mlabel == "M3" else lam_g3a1,
                "dlnZ15": [float(v - f0["lnZ_lap"]) for v in (lnZ15_3 if mlabel == "M3" else lnZ15_3a1)],
                "2dlnL": [float(2.0 * (v - f0["ll"])) for v in (ll15_3 if mlabel == "M3" else ll15_3a1)],
            }
        elif mlabel == "M4":
            dn, dl, db = core.vec_to_lb(th[15:18])
            entry["Delta_ZP_vec"] = [float(x) for x in th[15:18]]
            entry["Delta_ZP_mag"] = dn
            entry["Delta_ZP_err"] = float(np.linalg.norm(se[15:18]) / np.sqrt(3.0))
            entry["Delta_ZP_l"] = dl
            entry["Delta_ZP_b"] = db
        models_out[mlabel] = entry

    return key, {
        "band": band, "recon": recon, "clip_sigma": clip_sigma, "bias_mode": bias_mode,
        "N": data["N"], "n_dropped": n_drop, "N_r_gt_100": int(out_m.sum()),
        "elapsed_s": round(time.time() - t0, 1),
        "models": models_out,
    }


def main():
    t0 = time.time()
    specs = [
        # Primary 4 suites (with IS + exact 1D-quadrature M3 evidence, C^inf smooth powerlaw bias):
        ("W1_coras_zCMB_clip4",  "w1", "coras_zCMB", 4.0,  "powerlaw", True),
        ("W1_lilow24_nn_clip4",  "w1", "lilow24_nn", 4.0,  "powerlaw", True),
        ("i_coras_zCMB_clip4",   "i",  "coras_zCMB", 4.0,  "powerlaw", True),
        ("i_lilow24_nn_clip4",   "i",  "lilow24_nn", 4.0,  "powerlaw", True),
        # Robustness cross-checks (CORAS zLG frame & unclipped full Q=5 catalogs):
        ("W1_coras_zLG_clip4",   "w1", "coras_zLG",  4.0,  "powerlaw", True),
        ("i_coras_zLG_clip4",    "i",  "coras_zLG",  4.0,  "powerlaw", True),
        ("W1_coras_zCMB_raw",    "w1", "coras_zCMB", None, "powerlaw", False),
        ("i_coras_zCMB_raw",     "i",  "coras_zCMB", None, "powerlaw", False),
    ]
    print(f"Running {len(specs)} real CF4 forward-TF model suites in parallel (Pool(8))...", flush=True)
    results = {}
    with mp.Pool(8) as pool:
        for key, res in pool.imap_unordered(run_one_combo, specs):
            results[key] = res
            m1l = res["models"]["M1_lcdm"]
            m3 = res["models"]["M3"]
            m4 = res["models"]["M4"]
            print(f"  [DONE {key:22s}] N={res['N']} ({res['elapsed_s']}s) | "
                  f"M0 |V0|={res['models']['M0']['V0_mag']:.1f} beta={res['models']['M0']['beta']:.3f} | "
                  f"M1L dlnZ_L={m1l['dlnZ_lap']:+.2f} IS={m1l['dlnZ_is']:+.2f} (s={m1l['shear_pct_H0']:.2f}%H0) | "
                  f"M3 dlnZ_Q={m3['dlnZ_quad']:+.2f} IS={m3['dlnZ_is']:+.2f} (lam={m3['lam']:.3f}) | "
                  f"M4 dlnZ_L={m4['dlnZ_lap']:+.2f} IS={m4['dlnZ_is']:+.2f} (DZP={m4['Delta_ZP_mag']:.4f})", flush=True)

    out_json = os.path.join(OUT_DIR, "real_cf4_fits.json")
    with open(out_json, "w") as f:
        json.dump(results, f, indent=2)

    lines = []
    lines.append("=" * 108)
    lines.append("REAL PUBLIC COSMICFLOWS-4 TULLY-FISHER FORWARD FITS (Kourkchi+2020 J/ApJ/902/145 + 2MRS Reconstructions)")
    lines.append("=" * 108)
    for key, _, _, _, _, _ in specs:
        r = results[key]
        lines.append(f"\n--- {key}: CF4 {r['band'].upper()} + {r['recon']} (bias={r['bias_mode']}, clip={r['clip_sigma']}, N={r['N']}, dropped={r['n_dropped']}, N_r>100={r['N_r_gt_100']}, {r['elapsed_s']}s) ---")
        lines.append(f"{'Model':8s} {'2dlnL':>7s} {'dlnZ_L':>7s} {'dlnZ_IS':>12s} {'a_TFR':>8s} {'b_TFR':>7s} {'sint':>6s} {'beta':>11s} {'sv':>5s} {'|V0| (l,b)':>18s} {'dv>100':>6s}  Extra")
        for mlabel in ["M0", "M1_lcdm", "M1_wide", "M2_lcdm", "M3", "M3_a1", "M4"]:
            m = r["models"][mlabel]
            extra = ""
            if mlabel.startswith("M1") or mlabel == "M2_lcdm":
                extra = f"s_rms={m['s_rms_200']:5.1f} ({m['shear_pct_H0']:.2f}% H0) out=({m['shear_outflow_lb'][0]:.0f},{m['shear_outflow_lb'][1]:+.0f})"
            elif mlabel in ("M3", "M3_a1"):
                extra = f"lam={m['lam']:.3f} (Rm={m['Rm_hMpc']:.0f}) dlnZ_Q={m['dlnZ_quad']:+.2f}"
            elif mlabel == "M4":
                extra = f"DZP={m['Delta_ZP_mag']:.4f} mag ({m['Delta_ZP_l']:.0f},{m['Delta_ZP_b']:+.0f})"
            is_str = f"{m['dlnZ_is']:+6.2f}+-{m['lnZ_is_err']:.2f}" if m['lnZ_is_err'] > 0 else "     --     "
            lines.append(
                f"{mlabel:8s} {m['2dlnL']:+7.2f} {m['dlnZ_lap']:+7.2f} {is_str:>12s} "
                f"{m['a_TFR']:8.4f} {m['b_TFR']:7.3f} {m['sigma_int']:6.4f} "
                f"{m['beta']:5.3f}+-{m['beta_err']:.3f} {m['sigma_v']:5.1f} "
                f"{m['V0_mag']:5.1f} ({m['V0_l']:3.0f},{m['V0_b']:+3.0f}) {m['dv_rms_gt100']:6.1f}  {extra}"
            )
    lines.append(f"\nTotal wall time: {time.time() - t0:.1f}s")
    report = "\n".join(lines)
    with open(os.path.join(OUT_DIR, "real_cf4_fits.txt"), "w") as f:
        f.write(report + "\n")
    print(report)


if __name__ == "__main__":
    main()
