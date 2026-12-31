#!/usr/bin/env python3
"""
Non-intermittent Gaussian sweeping & PDE-RHS surrogate control suite for Physics Commons PC-1653.

Addresses Reviewer Point 2 across ALL 16 N=256 DNS cases (9 polar TTSH + 7 Stokes-Brinkman
active nematics). For each DNS case, constructs three matched non-intermittent Gaussian controls:
  1. DYN  : Strictly spatially Gaussian 2D incompressible field matching exact DNS E(k),
            exact Gaussian-kernel intrinsic decorrelation C_0(tau) = exp(-Gamma_0^2 tau^2),
            and smooth Gaussian random sweeping V(t) ~ N(0, sigma_V^2 I_2) matching DNS sweeping.
  2. UNSW : Same strictly Gaussian spatiotemporal field with zero sweeping (sigma_V = 0).
  3. FRZ  : Pure frozen-field Gaussian sweeping (Gamma_0 = 0, constant V ~ N(0, sigma_V^2 I_2)),
            providing the exact upper bound on pure-sweeping non-Gaussianity (K -> 27/4 = 6.75).
  4. GRHS : (TTSH only) Instantaneous TTSH PDE time derivatives (du/dt, Du/Dt|_1, Du/Dt|_lam)
            evaluated on strictly Gaussian random-phase spatial velocity fields matching E(k).

Outputs compact pickle-free archive: gaussian_surrogate.npz (loaded & audited by verify.py).
"""
import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import sys
import time
import numpy as np
from concurrent.futures import ProcessPoolExecutor

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import verify as core


def _run_surrogate_for_case(args):
    idx, r = args
    name = r["name"]
    dt_s = r["dt_s"]
    n_samp = r["n_samp"]
    ge = 1.0 / r["tau_E_k"]
    G0_est = float(np.mean(ge[:2]))

    if r["kind"] == "ttsh":
        tau_ref = r["G2"] / (r["G0"] ** 2)
        t_lo, t_hi = 1.5 * tau_ref, 10.0 * tau_ref
        sig_E = r["lam"] * r["u_rms"] / np.sqrt(2.0)
        sig_L = abs(r["lam"] - 1.0) * r["u_rms"] / np.sqrt(2.0)
    else:
        tau_ref = r["tau_a"]
        t_lo, t_hi = 0.35 * tau_ref, 3.5 * tau_ref
        sig_E = r["u_rms"] / np.sqrt(2.0)
        sig_L = 0.0

    # 1. Dynamic matched-spectrum Gaussian sweeping surrogate (DYN) + unswept baseline (UNSW)
    s_dyn = core.run_gaussian_sweeping_surrogate(
        r["ks"], r["Ek"], r["N"], r["L"], n_samp, dt_s,
        sigma_V_E=sig_E, sigma_V_L=sig_L, Gamma_0=G0_est, tau_V=1.0 / G0_est,
        n_probes=1024, seed=9000 + 2 * idx, v_mode="dynamic_G", n_seg=4,
    )
    # 2. Pure frozen-field Gaussian sweeping upper bound (FRZ)
    s_frz = core.run_gaussian_sweeping_surrogate(
        r["ks"], r["Ek"], r["N"], r["L"], n_samp, dt_s,
        sigma_V_E=sig_E, sigma_V_L=sig_L, Gamma_0=0.0, tau_V=None,
        n_probes=1024, seed=9001 + 2 * idx, v_mode="frozen_V", n_seg=4,
    )

    # Extract summary statistics & curves
    K_Et_dyn = float(s_dyn["Sp_Et"][3, 0] / (s_dyn["Sp_Et"][1, 0] ** 2 + 1e-30))
    K_0_dyn = float(s_dyn["Sp_0"][3, 0] / (s_dyn["Sp_0"][1, 0] ** 2 + 1e-30))
    K2_0_dyn = float(s_dyn["Sigp_0"][3, 0] / (s_dyn["Sigp_0"][1, 0] ** 2 + 1e-30))
    _, r_Et_dyn, e_Et_dyn = core.ess_exponents(s_dyn["Sp_Et"], s_dyn["taus"], t_lo, t_hi)
    _, r_0_dyn, e_0_dyn = core.ess_exponents(s_dyn["Sp_0"], s_dyn["taus"], t_lo, t_hi)

    K_Et_frz = float(s_frz["Sp_Et"][3, 0] / (s_frz["Sp_Et"][1, 0] ** 2 + 1e-30))
    _, r_Et_frz, e_Et_frz = core.ess_exponents(s_frz["Sp_Et"], s_frz["taus"], t_lo, t_hi)

    if sig_L > 0:
        K_L_dyn = float(s_dyn["Sp_L"][3, 0] / (s_dyn["Sp_L"][1, 0] ** 2 + 1e-30))
        _, r_L_dyn, e_L_dyn = core.ess_exponents(s_dyn["Sp_L"], s_dyn["taus"], t_lo, t_hi)
        K_L_frz = float(s_frz["Sp_L"][3, 0] / (s_frz["Sp_L"][1, 0] ** 2 + 1e-30))
        _, r_L_frz, e_L_frz = core.ess_exponents(s_frz["Sp_L"], s_frz["taus"], t_lo, t_hi)
    else:
        K_L_dyn, r_L_dyn, e_L_dyn = K_0_dyn, r_0_dyn, e_0_dyn
        K_L_frz, r_L_frz, e_L_frz = np.nan, np.full(6, np.nan), np.full(6, np.nan)

    # PSD agreement log10-RMS between DYN surrogate and DNS in energetic band
    om1 = r["omega"][1:]
    if r["kind"] == "nematic":
        m_e = (om1 * r["tau_a"] >= 0.4) & (om1 * r["tau_a"] <= 5.0) & (r["E_E"][1:] > 0) & (s_dyn["E_E"][1:] > 0)
    else:
        m_e = (om1 * tau_ref >= 0.3) & (om1 * tau_ref <= 5.0) & (r["E_E"][1:] > 0) & (s_dyn["E_E"][1:] > 0)
    psd_lrms_dyn = float(np.sqrt(np.mean((np.log10(r["E_E"][1:][m_e]) - np.log10(s_dyn["E_E"][1:][m_e])) ** 2))) if np.sum(m_e) >= 3 else np.nan

    # Analytical Gaussian-sweeping small-tau kurtosis prediction:
    # From E_E(omega) kernel sig_k^2 = 2*Gamma_0^2 + sigma_V^2 * k^2:
    #   < (d_t u_x)^2 > / < u_x^2 > = 2*Gamma_0^2 (intrinsic) + sigma_V^2 * <k^2> (sweeping).
    ks, Ek = r["ks"], r["Ek"]
    dk = np.gradient(ks)
    valid = (ks > 0) & (Ek > 0)
    k2_mean = float(np.sum((ks[valid] ** 2) * Ek[valid] * dk[valid]) / (np.sum(Ek[valid] * dk[valid]) + 1e-30))
    sig_sw_sq = (sig_E**2) * k2_mean
    sig_int_sq = 2.0 * (G0_est**2)
    K_Et_theory = float(core.gaussian_sweeping_kurtosis_theory(sig_sw_sq, sig_int_sq))

    out = dict(
        name=name, kind=r["kind"], G0_est=G0_est, sig_E=sig_E, sig_L=sig_L,
        K1_E_space_dyn=s_dyn["K1_E_space"], K1_E_space_frz=s_frz["K1_E_space"],
        u_rms_dyn=s_dyn["u_rms"], u_rms_dns=r["u_rms"],
        psd_lrms_dyn=psd_lrms_dyn, K_Et_theory=K_Et_theory,
        K_Et_dyn=K_Et_dyn, z6_Et_dyn=float(r_Et_dyn[5]), e6_Et_dyn=float(e_Et_dyn[5]),
        K_L_dyn=K_L_dyn, z6_L_dyn=float(r_L_dyn[5]), e6_L_dyn=float(e_L_dyn[5]),
        K_0_dyn=K_0_dyn, K2_0_dyn=K2_0_dyn, z6_0_dyn=float(r_0_dyn[5]), e6_0_dyn=float(e_0_dyn[5]),
        K_Et_frz=K_Et_frz, z6_Et_frz=float(r_Et_frz[5]), e6_Et_frz=float(e_Et_frz[5]),
        K_L_frz=K_L_frz, z6_L_frz=float(r_L_frz[5]), e6_L_frz=float(e_L_frz[5]),
        taus=s_dyn["taus"], Sp_Et_dyn=s_dyn["Sp_Et"], Sp_0_dyn=s_dyn["Sp_0"],
        Sp_Et_frz=s_frz["Sp_Et"], omega=s_dyn["omega"], E_E_dyn=s_dyn["E_E"],
    )
    if sig_L > 0:
        out["Sp_L_dyn"] = s_dyn["Sp_L"]
        out["Sp_L_frz"] = s_frz["Sp_L"]

    # Instantaneous TTSH PDE-RHS on 100% Gaussian random-phase spatial field
    if r["kind"] == "ttsh":
        gk = core.ttsh_gaussian_rhs_kurtosis(
            r["ks"], r["Ek"], r["N"], r["L"], r["alpha"], 0.5, r["G0"], r["G2"], r["lam"], r["mu"],
            n_real=40, seed=9500 + idx,
        )
        for k_g, v_g in gk.items():
            out[f"grhs_K_{k_g}"] = v_g

    return name, out


def main():
    t0 = time.perf_counter()
    configs = core.get_n256_configs()
    n_workers = min(len(configs), max(1, min(8, os.cpu_count() or 1)))
    print(f"[run_gaussian_surrogate] Step 1: Running {len(configs)} N=256 reference DNS cases on {n_workers} workers...", flush=True)
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        dns_list = list(ex.map(core._dispatch, configs))
    dns_by_name = {r["name"]: r for r in dns_list}
    dns_out_path = os.path.join(BASE_DIR, "dns_256.npz")
    core.save_results_npz(dns_out_path, dns_by_name)
    print(f"[run_gaussian_surrogate] Step 1 done in {time.perf_counter()-t0:.1f}s (saved {dns_out_path}, {os.path.getsize(dns_out_path)/1024:.1f} KB). Step 2: Running matched Gaussian surrogates...", flush=True)

    t1 = time.perf_counter()
    tasks = [(i, dns_by_name[cfg["name"]]) for i, cfg in enumerate(configs)]
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        sur_pairs = list(ex.map(_run_surrogate_for_case, tasks))
    sur_by_name = dict(sur_pairs)

    out_path = os.path.join(BASE_DIR, "gaussian_surrogate.npz")
    core.save_results_npz(out_path, sur_by_name)
    print(f"\n[run_gaussian_surrogate] Saved {out_path} ({os.path.getsize(out_path)/1024:.1f} KB) in {time.perf_counter()-t1:.1f}s (total {time.perf_counter()-t0:.1f}s):")
    for cfg in configs:
        name = cfg["name"]
        sd = sur_by_name[name]
        r = dns_by_name[name]
        if r["kind"] == "ttsh":
            m = core.analyze_ttsh_result(r)
            print(f"  {name:12s} | DNS: K_Et={m['K_Et_min']:5.2f} z6Et={m['z6_et']:.3f} K_L={m['K_L_min']:5.2f} z6L={m['z6_L']:.3f} K_C={m['K_C_min']:5.2f} | "
                  f"DYN: K_Et={sd['K_Et_dyn']:5.2f}(th={sd['K_Et_theory']:.2f}) z6Et={sd['z6_Et_dyn']:.3f} K_L={sd['K_L_dyn']:5.2f} z6L={sd['z6_L_dyn']:.3f} PSD_lrms={sd['psd_lrms_dyn']:.3f} | "
                  f"GRHS: E={sd['grhs_K_E']:.2f} L={sd['grhs_K_L']:.2f} C={sd['grhs_K_C']:.2f}")
        else:
            m = core.analyze_nematic_result(r)
            print(f"  {name:12s} | DNS: K_Et={m['K1_Et']:5.2f} z6Et={m['z6_et1']:.3f} K_L={m['K1_L']:5.2f} z6L={m['z6_l1']:.3f} | "
                  f"DYN: K_Et={sd['K_Et_dyn']:5.2f}(th={sd['K_Et_theory']:.2f}) z6Et={sd['z6_Et_dyn']:.3f} PSD_lrms={sd['psd_lrms_dyn']:.3f} | "
                  f"FRZ: K_Et={sd['K_Et_frz']:5.2f} z6Et={sd['z6_Et_frz']:.3f} | UNSW: K0={sd['K_0_dyn']:.2f} z6_0={sd['z6_0_dyn']:.3f}")


if __name__ == "__main__":
    main()
