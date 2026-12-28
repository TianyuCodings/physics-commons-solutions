#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-000208 (PC-208):
Astrophysical sources and relative yields of r-process elements.

Dependencies: Python 3 standard library + numpy + scipy ONLY.
Network calls: NONE (100% offline; reads local battistini16_bensby14.tsv).
Reproduces every quantitative result, table, posterior interval, Bayes factor,
and exact algebraic / Fisher identifiability theorem reported in SOLUTION.md.
"""

from pathlib import Path
import time
import numpy as np
from scipy.integrate import quad
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, minimize
from scipy.special import logsumexp
from scipy.stats import gamma

T_START_WALL = time.time()


# ==============================================================================
# SHARED UTILITIES: COSMOLOGY, SFHs, DTDs, AND EXACT 3-QUANTILE SAMPLER
# ==============================================================================

def build_cosmology(H0=70.0, Om=0.3, Ol=0.7, z_max=10.0):
    tH = 977.79222168 / H0  # Gyr
    def E(z):
        return np.sqrt(Om * (1.0 + z)**3 + Ol)
    def t_of_z(z):
        val, _ = quad(lambda zp: 1.0 / ((1.0 + zp) * E(zp)), z, np.inf, epsrel=1e-10)
        return tH * val
    zg = np.concatenate([np.linspace(0.0, 1.0, 500), np.linspace(1.005, z_max, 1000)])
    tg = np.array([t_of_z(z) for z in zg])[::-1]
    zg = zg[::-1]
    return t_of_z(0.0), t_of_z(z_max), tg, zg, E


def fit_3quantile(q05, q50, q95):
    """
    Smooth, positive, unimodal distribution matching published (5th, 50th, 95th)
    percentiles to machine precision without overflow:
      - Shifted log-normal X = x0 + exp(mu + s*Z) when closed-form x0 >= 0;
      - Log-space Generalized Gamma X = exp(lscale + log(Gamma(a,1))/c) otherwise.
    """
    z95 = 1.6448536269514722
    ratio_skew = (q95 - q50) / (q50 - q05)
    s_ln = np.log(ratio_skew) / z95
    e_mu = (q50 - q05) / (1.0 - np.exp(-s_ln * z95))
    x0 = q50 - e_mu
    if x0 >= 0.0:
        pred = np.array([x0 + e_mu * np.exp(-s_ln * z95), q50, x0 + e_mu * np.exp(s_ln * z95)])
        err = np.max(np.abs(pred - np.array([q05, q50, q95])) / np.array([q05, q50, q95]))
        return ("sln", x0, np.log(e_mu), s_ln, err)

    z_q = np.array([0.05, 0.50, 0.95])
    target_log = np.log(np.array([q05, q50, q95]))
    def loss(p):
        a = np.exp(np.clip(p[0], -3.0, 5.0))
        c = np.exp(np.clip(p[1], -1.0, 2.5))
        lg = np.log(gamma.ppf(z_q, a=a)) / c
        lscale = target_log[1] - lg[1]
        return np.sum((lscale + lg - target_log)**2)

    best = None
    for init in ([0.5, 0.0], [1.0, -0.3], [0.2, 0.3], [1.5, -0.5]):
        res = minimize(loss, init, method="Nelder-Mead",
                       options={"xatol": 1e-11, "fatol": 1e-15, "maxiter": 6000})
        if best is None or res.fun < best.fun:
            best = res
    a = np.exp(np.clip(best.x[0], -3.0, 5.0))
    c = np.exp(np.clip(best.x[1], -1.0, 2.5))
    lg = np.log(gamma.ppf(z_q, a=a)) / c
    lscale = target_log[1] - lg[1]
    pred = np.exp(lscale + lg)
    err = np.max(np.abs(pred - np.array([q05, q50, q95])) / np.array([q05, q50, q95]))
    return ("gg", a, c, lscale, err)


def sample_3quantile(spec, N, rng):
    if spec[0] == "sln":
        _, x0, mu, s, _ = spec
        return x0 + np.exp(mu + s * rng.normal(0.0, 1.0, size=N))
    _, a, c, lscale, _ = spec
    return np.exp(lscale + np.log(rng.gamma(a, 1.0, size=N)) / c)


def split_normal_samples(med, err_plus, err_minus, N, rng):
    u = rng.normal(0.0, 1.0, size=N)
    return med + np.where(u >= 0.0, u * err_plus, u * err_minus)


def sfh_eval(name, t_arr, z_arr, t0, t_start):
    """Published SFHs in Msun Gyr^-1 Mpc^-3 (normalized to 5.4e10 Msun at rho_MW=0.01 for MW-only SFHs)."""
    age_arr = t0 - t_arr
    if name == "MF17":
        return 1e9 * 0.01 * (1.0 + z_arr)**2.6 / (1.0 + ((1.0 + z_arr) / 3.2)**6.2)
    if name == "MD14":
        return 1e9 * 0.015 * (1.0 + z_arr)**2.7 / (1.0 + ((1.0 + z_arr) / 2.9)**5.6)
    if name == "MW_ThickThin":
        thick_s = 0.30 * np.exp(-0.5 * ((age_arr - 10.5) / 1.0)**2) / (np.sqrt(2.0 * np.pi) * 1.0)
        thin_s = 0.70 * (1.0 / 10.0) / (1.0 + np.exp((age_arr - 10.0) / 0.5))
        s = thick_s + thin_s
        return s * (5.4e10 * 0.01 / np.trapezoid(s, t_arr))
    if name == "MW_Exp6Gyr":
        s = np.exp(-(t_arr - t_start) / 6.0)
        return s * (5.4e10 * 0.01 / np.trapezoid(s, t_arr))
    if name == "Constant":
        s = np.ones_like(t_arr)
        return s * (5.4e10 * 0.01 / np.trapezoid(s, t_arr))
    raise ValueError(f"Unknown SFH: {name}")


def dtd_convolve(psi, t_arr, kind, alpha=-1.0, tmin=0.03, a1=-1.1, a2=-1.9, log10A=1.95):
    dt = t_arr[1] - t_arr[0]
    tau = t_arr - t_arr[0]
    if kind == "prompt":
        return psi.copy()
    if kind == "pl":
        k = np.where(tau >= tmin, np.maximum(tau, 1e-12)**alpha, 0.0)
    elif kind == "maoz25":
        I1, _ = quad(lambda x: x**a1, tmin, 13.5)
        I2, _ = quad(lambda x: x**a2, tmin, 13.5)
        k = np.where(
            tau >= tmin,
            (np.maximum(tau, 1e-12)**a1 / I1) + (10.0**log10A) * (np.maximum(tau, 1e-12)**a2 / I2),
            0.0,
        )
    else:
        raise ValueError(kind)
    return np.convolve(psi, k, mode="full")[:len(t_arr)] * dt


def compute_C_SFH(sfh_name, t_arr, z_arr, t0, t_start, kind, tau_gal=13.0, **kw):
    psi = sfh_eval(sfh_name, t_arr, z_arr, t0, t_start)
    R = dtd_convolve(psi, t_arr, kind, **kw)
    return (np.trapezoid(R, t_arr) / tau_gal) / R[-1]


# ==============================================================================
# MODULE 1: GCE-INDEPENDENT POST-GWTC-5.0 HEAVY (Z >= 56) r-PROCESS MASS BUDGET
# ==============================================================================

def run_module1():
    print("=" * 92)
    print("MODULE 1: GCE-INDEPENDENT POST-GWTC-5.0 HEAVY (Z >= 56) r-PROCESS MASS BUDGET")
    print("=" * 92)

    t0_70, t10_70, tg_70, zg_70, _ = build_cosmology(70.0, 0.3, 0.7, 10.0)
    t0_p18, t10_p18, tg_p18, zg_p18, _ = build_cosmology(67.4, 0.315, 0.685, 10.0)
    t_70 = np.linspace(t10_70, t0_70, 3000)
    z_70 = np.interp(t_70, tg_70, zg_70)
    t_p18 = np.linspace(t10_p18, t0_p18, 3000)
    z_p18 = np.interp(t_p18, tg_p18, zg_p18)

    # Exact Solar Eu vs Z>=56 heavy r-process conversion
    X_Eu_solar = 10.0**(-11.48) * (151.964 / 1.008) * 0.7154  # Asplund+09 / Lodders+25
    X_r_Z56 = 3.18e-8  # Fishbach+26 (Lodders+25 + Sneden+08)
    f_Eu_in_Z56 = (X_Eu_solar * 0.97) / X_r_Z56
    f_heavy_in_A69 = X_r_Z56 / ((X_Eu_solar * 0.97) / 1.04e-3)
    print(f"Solar calibrations: X_Eu_sun={X_Eu_solar:.3e}, f_Eu(Z>=56)={f_Eu_in_Z56:.5f} ({100*f_Eu_in_Z56:.2f}%), "
          f"M_(Z>=56)/M_(A>=69)={100*f_heavy_in_A69:.2f}%")
    print(f"  0.01 Msun of Z>=56 <=> {0.01*f_Eu_in_Z56:.3e} Msun Eu; MW M_r(Z>=56)=3800 Msun <=> {3800*f_Eu_in_Z56:.1f} Msun Eu")

    # 1.1 Exact 3-quantile fits to GWTC-5.0 (2605.27226) and GWTC-4.0 (2508.18083 / 2604.05059)
    lvk_specs_raw = {
        "GWTC5_PixelPop_BNS":  (5.1, 23.4, 78.1),
        "GWTC5_FullPop_BNS":   (15.4, 59.3, 154.7),
        "GWTC5_PixelPop_NSBH": (7.1, 15.9, 32.8),
        "GWTC5_FullPop_NSBH":  (6.7, 14.2, 26.3),
        "GWTC4_BGP_BNS":       (8.0, 49.0, 170.0),
        "GWTC4_Fishbach_BNS":  (28.0, 110.0, 302.0),
    }
    lvk_fits = {}
    print("\n1.1 Exact 3-Quantile LVK Rate Posterior Fits:")
    for name, (q05, q50, q95) in lvk_specs_raw.items():
        spec = fit_3quantile(q05, q50, q95)
        lvk_fits[name] = spec
        assert spec[-1] < 1e-6, f"Quantile fit error too large for {name}: {spec[-1]}"
        print(f"  {name:22s}: [{q05:5.1f}, {q50:5.1f}, {q95:5.1f}] Gpc^-3 yr^-1 | type={spec[0]}, max_rel_err={spec[-1]:.2e}")

    # 1.2 Exact C_SFH matrix
    print("\n1.2 Exact SFH/DTD Enhancement Factor C_SFH (tau_gal = 13.0 Gyr; h=0.7 [Planck18]):")
    dtd_defs = [
        ("Canonical_030", "pl", {"alpha": -1.0, "tmin": 0.03}),
        ("Canonical_100", "pl", {"alpha": -1.0, "tmin": 0.10}),
        ("Zevin22",       "pl", {"alpha": -1.83, "tmin": 0.184}),
        ("Maoz25",        "maoz25", {"tmin": 0.01, "a1": -1.1, "a2": -1.9, "log10A": 1.95}),
        ("Prompt",        "prompt", {}),
    ]
    C_exact = {}
    hdr = "  " + f"{'SFH':14s}" + "".join(f" | {d[0]:15s}" for d in dtd_defs)
    print(hdr)
    for sname in ("MD14", "MF17", "MW_ThickThin", "MW_Exp6Gyr", "Constant"):
        row = []
        for dname, kind, kw in dtd_defs:
            c70 = compute_C_SFH(sname, t_70, z_70, t0_70, t10_70, kind, 13.0, **kw)
            cp18 = compute_C_SFH(sname, t_p18, z_p18, t0_p18, t10_p18, kind, 13.0, **kw)
            C_exact[(sname, dname)] = c70
            row.append(f"{c70:5.3f} [{cp18:5.3f}]")
        print(f"  {sname:14s}" + "".join(f" | {r:15s}" for r in row))

    # Verify agreement with Fishbach+26 benchmarks (MD14 Canonical_100 ~ 1.6-1.7, Zevin22 ~ 3.0, Prompt ~ 4.0)
    assert abs(C_exact[("MD14", "Zevin22")] - 2.978) < 0.02
    assert abs(C_exact[("MD14", "Prompt")] - 4.053) < 0.02

    # 1.3 Posterior C_SFH distributions over published Zevin+22 & Maoz+25 DTD uncertainties
    rng = np.random.default_rng(20260527)
    N_dtd = 300
    t_coarse = np.linspace(t10_70, t0_70, 1200)
    z_coarse = np.interp(t_coarse, tg_70, zg_70)
    z_alpha = split_normal_samples(-1.83, 0.35, 0.39, N_dtd, rng)
    z_tmin = np.clip(split_normal_samples(0.184, 0.067, 0.079, N_dtd, rng), 0.01, 1.0)
    m_a1 = rng.normal(-1.1, 0.15, N_dtd)
    m_a2 = np.clip(rng.normal(-1.9, 0.4, N_dtd), -3.5, -1.05)
    m_logA = split_normal_samples(1.95, 0.7, 0.9, N_dtd, rng)

    C_post = {}
    for sname in ("MD14", "MF17", "MW_ThickThin"):
        C_post[(sname, "Zevin22")] = np.array([
            compute_C_SFH(sname, t_coarse, z_coarse, t0_70, t10_70, "pl", 13.0, alpha=a, tmin=tm)
            for a, tm in zip(z_alpha, z_tmin)
        ])
        C_post[(sname, "Maoz25")] = np.array([
            compute_C_SFH(sname, t_coarse, z_coarse, t0_70, t10_70, "maoz25", 13.0, tmin=0.01, a1=a1, a2=a2, log10A=la)
            for a1, a2, la in zip(m_a1, m_a2, m_logA)
        ])

    # 1.4 Monte Carlo Fractional Budget (N = 200,000 deterministic draws)
    N_mc = 200000
    rng_mc = np.random.default_rng(42)
    M_r_CGM = np.clip(rng_mc.normal(3800.0, 800.0, N_mc), 500.0, None)
    M_r_noCGM = np.clip(rng_mc.normal(2064.0, 454.0, N_mc), 300.0, None)

    R_pp_bns = sample_3quantile(lvk_fits["GWTC5_PixelPop_BNS"], N_mc, rng_mc)
    R_fp_bns = sample_3quantile(lvk_fits["GWTC5_FullPop_BNS"], N_mc, rng_mc)
    mix_mask = rng_mc.random(N_mc) < 0.5
    R_mix_bns = np.where(mix_mask, R_pp_bns, R_fp_bns)
    R_g4_bgp = sample_3quantile(lvk_fits["GWTC4_BGP_BNS"], N_mc, rng_mc)
    R_g4_fish = sample_3quantile(lvk_fits["GWTC4_Fishbach_BNS"], N_mc, rng_mc)

    R_pp_nsbh = sample_3quantile(lvk_fits["GWTC5_PixelPop_NSBH"], N_mc, rng_mc)
    R_fp_nsbh = sample_3quantile(lvk_fits["GWTC5_FullPop_NSBH"], N_mc, rng_mc)
    R_mix_nsbh = np.where(mix_mask, R_pp_nsbh, R_fp_nsbh)

    # NSBH EM-bright parameters: f_disrupt ~ U(0.02, 0.25), m_ej,Z>=56 ~ LogU(0.01, 0.03) Msun
    f_disrupt = rng_mc.uniform(0.02, 0.25, N_mc)
    m_ej_nsbh = 10.0**rng_mc.uniform(np.log10(0.01), np.log10(0.03), N_mc)

    # BNS heavy (Z>=56) yield priors:
    m_bns_high = np.full(N_mc, 0.01)  # Fishbach+26 conservative-high fixed benchmark
    m_bns_sim = 0.006 * 10.0**(rng_mc.normal(0.0, 0.25, N_mc))  # GRMHD + 8-KN log-normal

    conv_116 = 13.0 / 0.0116  # 1120.69 Msun per (100 Gpc^-3 yr^-1 * 0.01 Msun * C=1)
    conv_010 = 13.0 / 0.0100  # 1300.00 Msun

    budget_samples = {}
    def eval_budget(key, label, R_b, m_b, C_b_in, R_n, C_n, M_r, conv_f=conv_116):
        C_b = np.full(N_mc, C_b_in) if np.ndim(C_b_in) == 0 else rng_mc.choice(C_b_in, size=N_mc, replace=True)
        f_b = (conv_f * R_b * m_b * C_b) / M_r
        f_n = (conv_f * R_n * f_disrupt * m_ej_nsbh * C_n) / M_r
        f_tot = f_b + f_n
        f_pmin = np.maximum(0.0, 1.0 - f_tot)
        qb = np.percentile(f_b, [5, 50, 95])
        qn = np.percentile(f_n, [5, 50, 95])
        qt = np.percentile(f_tot, [5, 50, 95])
        qp = np.percentile(f_pmin, [5, 50, 95])
        p1 = 100.0 * np.mean(f_tot < 1.0)
        p5 = 100.0 * np.mean(f_tot < 0.5)
        budget_samples[key] = (f_b, f_n, f_tot)
        print(f"  {label:46s} | f_BNS={qb[1]:.3f}[{qb[0]:.3f},{qb[2]:.3f}] | f_NSBH={qn[1]:.3f}[{qn[0]:.3f},{qn[2]:.3f}] "
              f"| f_NSM={qt[1]:.3f}[{qt[0]:.3f},{qt[2]:.3f}] | f_p>={qp[1]:.3f}[{qp[0]:.3f},{qp[2]:.3f}] | P(<1)={p1:5.1f}% P(<.5)={p5:5.1f}%")

    print("\n1.3 Post-GWTC-5.0 Heavy (Z >= 56) r-Process Budget (CGM-inclusive M_r = 3800 +/- 800 Msun):")
    print("  [A. Conservative-High Fixed Yield m_ej,Z>=56 = 0.01 Msun]")
    eval_budget("mix_md14_can_01",  "GWTC5-Mix  | MD14 + Canonical(a=-1,0.03)", R_mix_bns, m_bns_high, C_exact[("MD14","Canonical_030")], R_mix_nsbh, C_exact[("MD14","Canonical_030")], M_r_CGM)
    eval_budget("pp_md14_can_01",   "GWTC5-PP   | MD14 + Canonical(a=-1,0.03)", R_pp_bns,  m_bns_high, C_exact[("MD14","Canonical_030")], R_pp_nsbh,  C_exact[("MD14","Canonical_030")], M_r_CGM)
    eval_budget("fp_md14_can_01",   "GWTC5-FP   | MD14 + Canonical(a=-1,0.03)", R_fp_bns,  m_bns_high, C_exact[("MD14","Canonical_030")], R_fp_nsbh,  C_exact[("MD14","Canonical_030")], M_r_CGM)
    eval_budget("mix_md14_zev_01",  "GWTC5-Mix  | MD14 + Zevin+22 sGRB DTD",   R_mix_bns, m_bns_high, C_post[("MD14","Zevin22")],         R_mix_nsbh, C_exact[("MD14","Prompt")],        M_r_CGM)
    eval_budget("pp_md14_zev_01",   "GWTC5-PP   | MD14 + Zevin+22 sGRB DTD",   R_pp_bns,  m_bns_high, C_post[("MD14","Zevin22")],         R_pp_nsbh,  C_exact[("MD14","Prompt")],        M_r_CGM)
    eval_budget("fp_md14_zev_01",   "GWTC5-FP   | MD14 + Zevin+22 sGRB DTD",   R_fp_bns,  m_bns_high, C_post[("MD14","Zevin22")],         R_fp_nsbh,  C_exact[("MD14","Prompt")],        M_r_CGM)
    eval_budget("mix_md14_maoz_01", "GWTC5-Mix  | MD14 + Maoz+25 2-pop DNS",   R_mix_bns, m_bns_high, C_post[("MD14","Maoz25")],          R_mix_nsbh, C_exact[("MD14","Prompt")],        M_r_CGM)
    eval_budget("mix_mwtt_can_01",  "GWTC5-Mix  | MW-ThickThin + Canonical",   R_mix_bns, m_bns_high, C_exact[("MW_ThickThin","Canonical_030")], R_mix_nsbh, C_exact[("MW_ThickThin","Prompt")], M_r_CGM)
    eval_budget("mix_mwtt_zev_01",  "GWTC5-Mix  | MW-ThickThin + Zevin+22",    R_mix_bns, m_bns_high, C_post[("MW_ThickThin","Zevin22")], R_mix_nsbh, C_exact[("MW_ThickThin","Prompt")], M_r_CGM)
    eval_budget("mix_mwtt_maoz_01", "GWTC5-Mix  | MW-ThickThin + Maoz+25",     R_mix_bns, m_bns_high, C_post[("MW_ThickThin","Maoz25")],  R_mix_nsbh, C_exact[("MW_ThickThin","Prompt")], M_r_CGM)
    eval_budget("mix_lspin_zev_01", "GWTC5-Mix  | Low-Spin(chi<0.05) MD14+Zev",R_mix_bns/1.9, m_bns_high, C_post[("MD14","Zevin22")],     R_mix_nsbh, C_exact[("MD14","Prompt")],        M_r_CGM)

    print("\n  [B. GRMHD + 8-KN Informed Yield Prior: log10(m_ej,Z>=56) ~ N(log10 0.006, 0.25^2)]")
    eval_budget("mix_md14_can_sim", "GWTC5-Mix  | MD14 + Canonical(a=-1,0.03)", R_mix_bns, m_bns_sim, C_exact[("MD14","Canonical_030")], R_mix_nsbh, C_exact[("MD14","Canonical_030")], M_r_CGM)
    eval_budget("mix_md14_zev_sim", "GWTC5-Mix  | MD14 + Zevin+22 sGRB DTD",   R_mix_bns, m_bns_sim, C_post[("MD14","Zevin22")],         R_mix_nsbh, C_exact[("MD14","Prompt")],        M_r_CGM)
    eval_budget("mix_md14_maoz_sim","GWTC5-Mix  | MD14 + Maoz+25 2-pop DNS",   R_mix_bns, m_bns_sim, C_post[("MD14","Maoz25")],          R_mix_nsbh, C_exact[("MD14","Prompt")],        M_r_CGM)
    eval_budget("mix_mwtt_can_sim", "GWTC5-Mix  | MW-ThickThin + Canonical",   R_mix_bns, m_bns_sim, C_exact[("MW_ThickThin","Canonical_030")], R_mix_nsbh, C_exact[("MW_ThickThin","Prompt")], M_r_CGM)
    eval_budget("mix_mwtt_zev_sim", "GWTC5-Mix  | MW-ThickThin + Zevin+22",    R_mix_bns, m_bns_sim, C_post[("MW_ThickThin","Zevin22")], R_mix_nsbh, C_exact[("MW_ThickThin","Prompt")], M_r_CGM)
    eval_budget("mix_mwtt_maoz_sim","GWTC5-Mix  | MW-ThickThin + Maoz+25",     R_mix_bns, m_bns_sim, C_post[("MW_ThickThin","Maoz25")],  R_mix_nsbh, C_exact[("MW_ThickThin","Prompt")], M_r_CGM)
    eval_budget("mix_lspin_zev_sim","GWTC5-Mix  | Low-Spin(chi<0.05) MD14+Zev",R_mix_bns/1.9, m_bns_sim, C_post[("MD14","Zevin22")],     R_mix_nsbh, C_exact[("MD14","Prompt")],        M_r_CGM)

    print("\n  [C. Sensitivity & GWTC-4.0 vs GWTC-5.0 Comparison]")
    eval_budget("nocgm_md14_can",   "GWTC5-Mix  | No-CGM + MD14 + Can (0.01)", R_mix_bns, m_bns_high, C_exact[("MD14","Canonical_030")], R_mix_nsbh, C_exact[("MD14","Canonical_030")], M_r_noCGM)
    eval_budget("nocgm_md14_zev",   "GWTC5-Mix  | No-CGM + MD14 + Zev (0.01)", R_mix_bns, m_bns_high, C_post[("MD14","Zevin22")],         R_mix_nsbh, C_exact[("MD14","Prompt")],        M_r_noCGM)
    eval_budget("nocgm_mwtt_sim",   "GWTC5-Mix  | No-CGM + MW-TT + Zev(0.006)",R_mix_bns, m_bns_sim,  C_post[("MW_ThickThin","Zevin22")], R_mix_nsbh, C_exact[("MW_ThickThin","Prompt")], M_r_noCGM)
    eval_budget("n01_md14_zev",     "GWTC5-Mix  | n=0.01 + MD14 + Zev (0.01)", R_mix_bns, m_bns_high, C_post[("MD14","Zevin22")],         R_mix_nsbh, C_exact[("MD14","Prompt")],        M_r_CGM, conv_f=conv_010)
    eval_budget("g4_bgp_can",       "GWTC4-BGP  | MD14 + Canonical (0.01)",    R_g4_bgp,  m_bns_high, C_exact[("MD14","Canonical_030")], R_mix_nsbh, C_exact[("MD14","Canonical_030")], M_r_CGM)
    eval_budget("g4_fish_can",      "GWTC4-Fish | MD14 + Canonical (0.01)",    R_g4_fish, m_bns_high, C_exact[("MD14","Canonical_030")], R_mix_nsbh, C_exact[("MD14","Canonical_030")], M_r_CGM)
    eval_budget("g4_fish_zev",      "GWTC4-Fish | MD14 + Zevin+22 (0.01)",     R_g4_fish, m_bns_high, C_post[("MD14","Zevin22")],         R_mix_nsbh, C_exact[("MD14","Prompt")],        M_r_CGM)

    # 1.5 Rastinejad+25 (2409.02158 Table 3) uniform 8-KN ejecta check
    kn_tot = np.array([0.003+0.029+0.015, 0.014+0.029+0.146, 0.006+0.075+0.023, 0.003+0.011+0.011,
                       0.004+0.019+0.052, 0.046+0.020+0.019, 0.007+0.010+0.130, 0.012+0.025+0.054])
    kn_red = np.array([0.015, 0.146, 0.023, 0.011, 0.052, 0.019, 0.130, 0.054])
    print(f"\n1.4 Rastinejad+25 (8 uniformly modeled KNe): median M_ej,tot={np.median(kn_tot):.4f} Msun "
          f"(GW170817={kn_tot[4]:.4f}) => solar-pattern Z>=56={np.median(kn_tot)*f_heavy_in_A69:.5f} Msun "
          f"(GW170817={kn_tot[4]*f_heavy_in_A69:.5f}); median M_ej,red={np.median(kn_red):.4f} Msun")

    return {"lvk_fits": lvk_fits, "budget_samples": budget_samples, "f_Eu_in_Z56": f_Eu_in_Z56,
            "R_pp_bns": R_pp_bns, "R_fp_bns": R_fp_bns, "R_mix_bns": R_mix_bns, "m_bns_sim": m_bns_sim}


# ==============================================================================
# MODULE 2: GCE-DEPENDENT 378-STAR MW DISK INFERENCE ([Eu/Mg] & [Eu/Fe])
# ==============================================================================

def load_star_catalog():
    tsv_path = Path(__file__).resolve().parent / "battistini16_bensby14.tsv"
    assert tsv_path.exists(), f"Missing catalog: {tsv_path}"
    cols = ["HIP", "FeH", "e_FeH", "EuH", "EuFe", "MgFe", "e_MgFe", "MgH", "EuMg",
            "YFe", "e_YFe", "BaFe", "e_BaFe", "SrH", "Age", "b_Age", "B_Age", "TD_D"]
    data = {c: [] for c in cols}
    with open(tsv_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or line.startswith("HIP"):
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 18:
                continue
            for c, val in zip(cols, parts):
                data[c].append(np.nan if val.strip() == "" else float(val))
    cat = {c: np.array(v, dtype=float) for c, v in data.items()}
    assert len(cat["HIP"]) == 378, f"Expected 378 stars, got {len(cat['HIP'])}"
    return cat


def run_module2(mod1):
    print("\n" + "=" * 92)
    print("MODULE 2: GCE-DEPENDENT 378-STAR MILKY WAY DISK INFERENCE ([Eu/Mg] & [Eu/Fe])")
    print("=" * 92)

    cat = load_star_catalog()
    N_star = len(cat["HIP"])
    thick = cat["TD_D"] > 2.0
    thin = cat["TD_D"] < 0.5
    sig_EuMg_E2 = np.sqrt(0.094**2 + cat["e_MgFe"]**2)

    # Empirical summary & weighted OLS
    w = 1.0 / sig_EuMg_E2**2
    A_mat = np.vstack([np.ones(N_star), cat["Age"]]).T
    cov_lin = np.linalg.inv((A_mat.T * w) @ A_mat)
    beta_lin = cov_lin @ ((A_mat.T * w) @ cat["EuMg"])

    m115 = cat["Age"] <= 11.5
    w115 = 1.0 / sig_EuMg_E2[m115]**2
    A115 = np.vstack([np.ones(m115.sum()), cat["Age"][m115]]).T
    c115 = np.linalg.inv((A115.T * w115) @ A115)
    b115 = c115 @ ((A115.T * w115) @ cat["EuMg"][m115])

    print(f"2.1 Empirical 378-Star Catalog (Battistini+16 x Bensby+14):")
    print(f"  Thick disk (TD/D>2,   N={thick.sum():3d}): med Age={np.median(cat['Age'][thick]):5.2f} Gyr, "
          f"[Fe/H]={np.median(cat['FeH'][thick]):+.3f}, [Mg/Fe]={np.median(cat['MgFe'][thick]):+.3f}, "
          f"[Eu/Fe]={np.median(cat['EuFe'][thick]):+.3f}, [Eu/Mg]={np.median(cat['EuMg'][thick]):+.3f} "
          f"(mean={np.mean(cat['EuMg'][thick]):+.3f}+/-{np.std(cat['EuMg'][thick])/np.sqrt(thick.sum()):.3f})")
    print(f"  Thin disk  (TD/D<0.5, N={thin.sum():3d}): med Age={np.median(cat['Age'][thin]):5.2f} Gyr, "
          f"[Fe/H]={np.median(cat['FeH'][thin]):+.3f}, [Mg/Fe]={np.median(cat['MgFe'][thin]):+.3f}, "
          f"[Eu/Fe]={np.median(cat['EuFe'][thin]):+.3f}, [Eu/Mg]={np.median(cat['EuMg'][thin]):+.3f} "
          f"(mean={np.mean(cat['EuMg'][thin]):+.3f}+/-{np.std(cat['EuMg'][thin])/np.sqrt(thin.sum()):.3f})")
    print(f"  Weighted OLS [Eu/Mg] vs Age (N=378):       slope={beta_lin[1]:+.5f}+/-{np.sqrt(cov_lin[1,1]):.5f} dex/Gyr "
          f"=> 10-Gyr old->young rise = {-10*beta_lin[1]:+.4f}+/-{10*np.sqrt(cov_lin[1,1]):.4f} dex")
    print(f"  Weighted OLS [Eu/Mg] vs Age (Age<=11.5, N={m115.sum()}): slope={b115[1]:+.5f}+/-{np.sqrt(c115[1,1]):.5f} dex/Gyr "
          f"=> 10-Gyr old->young rise = {-10*b115[1]:+.4f}+/-{10*np.sqrt(c115[1,1]):.4f} dex")

    # One-zone GCE integrator (Saleem+25 Appendix A / Siegel+19 / Weinberg+17 eta bracket)
    t0, t_start, tg, zg, _ = build_cosmology(70.0, 0.3, 0.7, 10.0)
    N_T = 2000
    t_arr = np.linspace(t_start, t0, N_T)
    dt = t_arr[1] - t_arr[0]
    age_arr = t0 - t_arr
    z_arr = np.interp(t_arr, tg, zg)

    def integrate_oz(S, Lambda):
        M = np.zeros_like(S)
        for i in range(N_T - 1):
            Lm = 0.5 * (Lambda[i] + Lambda[i + 1])
            Sm = 0.5 * (S[i] + S[i + 1])
            dec = np.exp(-Lm * dt)
            M[i + 1] = M[i] * dec + Sm * ((1.0 - dec) / Lm if Lm * dt > 1e-8 else dt)
        return M

    gce_cache = {}
    def solve_gce(sfh_name, eta, dtd_name, t_Ia_min=0.4, rho_MW=0.01):
        key = (sfh_name, eta, dtd_name, t_Ia_min, rho_MW)
        if key in gce_cache:
            return gce_cache[key]
        psi = sfh_eval(sfh_name, t_arr, z_arr, t0, t_start)
        psi_MW = psi / rho_MW
        M_ISM = 1e10 * (psi_MW / psi_MW[-1])**(1.0 / 1.4)
        M_H = 0.75 * M_ISM
        Lambda = (1.0 + eta) * psi_MW / M_ISM
        S_p = psi_MW / psi_MW[-1]
        I_p = integrate_oz(S_p, Lambda)

        if dtd_name == "Canonical_030":
            R_d = dtd_convolve(psi, t_arr, "pl", alpha=-1.0, tmin=0.03)
        elif dtd_name == "Zevin22":
            R_d = dtd_convolve(psi, t_arr, "pl", alpha=-1.83, tmin=0.184)
        elif dtd_name == "Maoz25":
            R_d = dtd_convolve(psi, t_arr, "maoz25", tmin=0.01, a1=-1.1, a2=-1.9, log10A=1.95)
        else:
            raise ValueError(dtd_name)
        S_d = R_d / R_d[-1]
        I_d = integrate_oz(S_d, Lambda)

        int_Sp = np.trapezoid(S_p, t_arr)
        int_Sd = np.trapezoid(S_d, t_arr)
        ratio_int_to_ISM = (int_Sd / int_Sp) * (I_p[-1] / I_d[-1])
        g = np.where(I_p > 0, (I_d / I_d[-1]) / np.maximum(I_p / I_p[-1], 1e-30), 0.0)

        R_CCSN_MW = (7.05e4 / rho_MW) * S_p
        norm_Ia, _ = quad(lambda x: x**(-1.0), t_Ia_min, 13.0)
        R_Ia_MW = (1.3e-3 / norm_Ia) * dtd_convolve(psi_MW, t_arr, "pl", alpha=-1.0, tmin=t_Ia_min)
        M_Fe = integrate_oz(0.074 * R_CCSN_MW + 0.7 * R_Ia_MW, Lambda)
        FeH = np.log10(np.maximum(M_Fe / M_H, 1e-30) * (1.008 / 55.845)) + 4.50

        M_Mg_u = integrate_oz(R_CCSN_MW, Lambda)
        idx_sun = np.argmin(np.abs(age_arr - 4.6))
        m_Mg = (10.0**(-4.40) * (24.305 / 1.008) * M_H[idx_sun]) / M_Mg_u[idx_sun]
        MgH = np.log10(np.maximum(m_Mg * M_Mg_u / M_H, 1e-30) * (1.008 / 24.305)) + 4.40
        MgFe = MgH - FeH

        out = {"g": g, "ratio_int_to_ISM": ratio_int_to_ISM, "FeH": FeH, "MgH": MgH, "MgFe": MgFe}
        gce_cache[key] = out
        return out

    # Helper to summarize smooth logL(f) on 26 knots -> 401 fine grid via cubic spline
    f_knots = np.linspace(0.0, 1.0, 26)
    f_fine = np.linspace(0.0, 1.0, 401)
    def summarize_logL(logL_knots):
        cs = CubicSpline(f_knots, logL_knots)
        ll_fine = cs(f_fine)
        post = np.exp(ll_fine - logsumexp(ll_fine))
        cdf = np.cumsum(post); cdf /= cdf[-1]
        # Exact trapezoidal marginal evidence on [0,1] vs pure delayed f=1
        ln_ev = logsumexp(ll_fine) - np.log(len(f_fine))
        lnB = ln_ev - ll_fine[-1]
        return {
            "q05": float(np.interp(0.05, cdf, f_fine)),
            "q50": float(np.interp(0.50, cdf, f_fine)),
            "q90": float(np.interp(0.90, cdf, f_fine)),
            "q95": float(np.interp(0.95, cdf, f_fine)),
            "lnB": float(lnB),
            "ll_fine": ll_fine,
        }

    # --- 2A. SN-Ia-independent [Eu/Mg] vs Stellar Age ---
    def infer_age(sfh_name, eta, dtd_name, max_star_age=99.0, sig_eu=0.094):
        res = solve_gce(sfh_name, eta, dtd_name)
        sel = cat["Age"] <= max_star_age
        age_s = cat["Age"][sel]
        sig_lo = np.maximum(age_s - cat["b_Age"][sel], 0.4)
        sig_hi = np.maximum(cat["B_Age"][sel] - age_s, 0.4)
        y_obs = cat["EuMg"][sel]
        sig_m = np.sqrt(sig_eu**2 + cat["e_MgFe"][sel]**2)

        age_q = np.linspace(0.1, 12.2, 25)
        diff_a = age_q[None, :] - age_s[:, None]
        sig_a = np.where(diff_a >= 0, sig_hi[:, None], sig_lo[:, None])
        log_W = -0.5 * (diff_a / sig_a)**2
        log_W -= logsumexp(log_W, axis=1, keepdims=True)

        g_q = np.interp(age_q, age_arr[::-1], res["g"][::-1])
        assert g_q.min() > 0.15, f"Edge artifact detected: min(g)={g_q.min()}"
        r_conv = res["ratio_int_to_ISM"]
        f_ism_k = f_knots / (f_knots + (1.0 - f_knots) * r_conv)
        D0_g = np.linspace(-0.15, 0.25, 21)
        si_g = np.linspace(0.0, 0.16, 9)

        var_tot = sig_m[None, :, None]**2 + si_g[:, None, None]**2
        inv_2v = -0.5 / var_tot
        norm_c = -0.5 * np.log(2.0 * np.pi * var_tot)

        logL_k = np.zeros(len(f_knots))
        for i_f, f_ism in enumerate(f_ism_k):
            shape_q = np.log10(np.maximum((1.0 - f_ism) + f_ism * g_q, 1e-12))
            resid2 = ((y_obs[:, None] - shape_q[None, :])[None, :, :] - D0_g[:, None, None])**2
            ll_ds = np.zeros((len(D0_g), len(si_g)))
            for i_s in range(len(si_g)):
                lp = log_W[None, :, :] + norm_c[i_s][None, :, :] + inv_2v[i_s][None, :, :] * resid2
                ll_ds[:, i_s] = np.sum(logsumexp(lp, axis=2), axis=1)
            logL_k[i_f] = logsumexp(ll_ds) - np.log(ll_ds.size)
        out = summarize_logL(logL_k)
        out["N"] = int(sel.sum())
        out["min_g"] = float(g_q.min())
        return out

    # --- 2B. SN-Ia-independent ([Mg/H], [Eu/Mg]) with exact 2x2 covariance ---
    def infer_mgh(sfh_name, eta, dtd_name, cov_model="E1", max_mgh=9.0):
        res = solve_gce(sfh_name, eta, dtd_name)
        sel = cat["MgH"] <= max_mgh
        mask = (res["MgH"] >= -1.6) & (res["MgH"] <= max_mgh + 0.1) & (res["g"] >= 0.005)
        MgH_tr = res["MgH"][mask]; g_tr = res["g"][mask]
        idx_sub = np.linspace(0, len(MgH_tr) - 1, 60).astype(int)
        MgH_tr = MgH_tr[idx_sub]; g_tr = g_tr[idx_sub]
        log_dMg = np.log(np.maximum(np.abs(np.gradient(MgH_tr)), 1e-12))
        r_conv = res["ratio_int_to_ISM"]

        f_ism_k = f_knots / (f_knots + (1.0 - f_knots) * r_conv)
        D0_g = np.linspace(-0.15, 0.25, 21)
        si_g = np.linspace(0.0, 0.16, 9)

        e_FeH, e_MgFe = cat["e_FeH"][sel], cat["e_MgFe"][sel]
        if cov_model == "E1":
            s_xx = e_FeH**2 + e_MgFe**2; s_yy0 = 0.080**2 + s_xx; s_xy = -s_xx
        else:
            s_xx = e_FeH**2 + e_MgFe**2; s_yy0 = 0.094**2 + e_MgFe**2; s_xy = -e_MgFe**2

        dx = MgH_tr[None, :] - cat["MgH"][sel, None]
        logL_k = np.zeros(len(f_knots))
        for i_f, f_ism in enumerate(f_ism_k):
            shape_tr = np.log10(np.maximum((1.0 - f_ism) + f_ism * g_tr, 1e-12))
            dy_all = (shape_tr[None, :] - cat["EuMg"][sel, None])[None, :, :] + D0_g[:, None, None]
            ll_ds = np.zeros((len(D0_g), len(si_g)))
            for i_s, si in enumerate(si_g):
                s_yy = s_yy0 + si**2
                det = s_xx * s_yy - s_xy**2
                inv_xx = (s_yy / det)[:, None]; inv_yy = (s_xx / det)[:, None]; inv_xy = (-s_xy / det)[:, None]
                norm_c = (-np.log(2.0 * np.pi) - 0.5 * np.log(det))[:, None] + log_dMg[None, :]
                lp = norm_c[None, :, :] - 0.5 * (
                    (inv_xx * dx**2)[None, :, :] + (2.0 * inv_xy * dx)[None, :, :] * dy_all + inv_yy[None, :, :] * dy_all**2
                )
                ll_ds[:, i_s] = np.sum(logsumexp(lp, axis=2), axis=1)
            logL_k[i_f] = logsumexp(ll_ds) - np.log(ll_ds.size)
        return summarize_logL(logL_k)

    # --- 2C. Classic ([Fe/H], [Eu/Fe]) SN Ia sensitivity comparison ---
    def infer_feh(sfh_name, eta, dtd_name, t_Ia_min=0.4):
        res = solve_gce(sfh_name, eta, dtd_name, t_Ia_min=t_Ia_min)
        mask = (res["FeH"] >= -1.8) & (res["g"] >= 0.005)
        FeH_tr = res["FeH"][mask]; MgFe_tr = res["MgFe"][mask]; g_tr = res["g"][mask]
        idx_sub = np.linspace(0, len(FeH_tr) - 1, 60).astype(int)
        FeH_tr = FeH_tr[idx_sub]; MgFe_tr = MgFe_tr[idx_sub]; g_tr = g_tr[idx_sub]
        log_dFe = np.log(np.maximum(np.abs(np.gradient(FeH_tr)), 1e-12))
        r_conv = res["ratio_int_to_ISM"]

        f_ism_k = f_knots / (f_knots + (1.0 - f_knots) * r_conv)
        D0_g = np.linspace(-0.20, 0.30, 21)
        si_g = np.linspace(0.0, 0.16, 9)

        sig_x = cat["e_FeH"]
        dx = FeH_tr[None, :] - cat["FeH"][:, None]
        qx = -0.5 * (dx / sig_x[:, None])**2 - np.log(np.sqrt(2.0 * np.pi) * sig_x[:, None]) + log_dFe[None, :]

        logL_k = np.zeros(len(f_knots))
        for i_f, f_ism in enumerate(f_ism_k):
            EuFe_base = MgFe_tr + np.log10(np.maximum((1.0 - f_ism) + f_ism * g_tr, 1e-12))
            dy_all = (EuFe_base[None, :] - cat["EuFe"][:, None])[None, :, :] + D0_g[:, None, None]
            ll_ds = np.zeros((len(D0_g), len(si_g)))
            for i_s, si in enumerate(si_g):
                sy2 = 0.094**2 + si**2
                lp = qx[None, :, :] - 0.5 * np.log(2.0 * np.pi * sy2) - 0.5 * (dy_all**2) / sy2
                ll_ds[:, i_s] = np.sum(logsumexp(lp, axis=2), axis=1)
            logL_k[i_f] = logsumexp(ll_ds) - np.log(ll_ds.size)
        return summarize_logL(logL_k)

    # Pure-delayed rise diagnostics
    idx_10 = np.argmin(np.abs(age_arr - 10.2))
    idx_30 = np.argmin(np.abs(age_arr - 3.0))
    print("\n2.2 Pure-Delayed (f_BNS=1) Predicted [Eu/Mg] Rise from Age 10.2 -> 3.0 Gyr (and 10.2 -> 0 Gyr):")
    for sname, eta in (("MF17", 0.25), ("MD14", 0.25), ("MW_ThickThin", 0.25), ("MW_Exp6Gyr", 0.25), ("Constant", 0.25)):
        parts = []
        for dname in ("Canonical_030", "Zevin22", "Maoz25"):
            g = solve_gce(sname, eta, dname)["g"]
            d30 = np.log10(g[idx_30] / g[idx_10])
            d00 = np.log10(g[-1] / g[idx_10])
            parts.append(f"{dname}: +{d30:.2f}/+{d00:.2f}")
        print(f"  {sname:12s} (eta={eta:.2f}) | " + " | ".join(parts))

    print("\n2.3 SN-Ia-Independent [Eu/Mg] vs Stellar Age (378 Stars, Flat Prior on f_BNS^int in [0,1]):")
    age_results = {}
    for sname, eta in (("MF17", 0.25), ("MF17", 2.50), ("MD14", 0.25), ("MW_ThickThin", 0.25),
                       ("MW_ThickThin", 2.50), ("MW_Exp6Gyr", 0.25), ("Constant", 0.25)):
        for dname in ("Canonical_030", "Zevin22", "Maoz25"):
            o = infer_age(sname, eta, dname)
            age_results[(sname, eta, dname)] = o
            print(f"  {sname:12s} eta={eta:4.2f} {dname:14s} | f_BNS^int={o['q50']:.3f} [{o['q05']:.3f},{o['q95']:.3f}] "
                  f"(<{o['q90']:.3f}@90%) | lnB(p+d/d)={o['lnB']:+7.2f}")

    print("\n  [Sensitivity: Age <= 11.5 Gyr (N=282) & sigma_Eu = 0.05 dex]")
    for tag, ma, seu in (("Age<=11.5 (N=282)", 11.5, 0.094), ("All 378 (sig_Eu=0.05)", 99.0, 0.050)):
        for dname in ("Canonical_030", "Zevin22", "Maoz25"):
            o = infer_age("MF17", 0.25, dname, max_star_age=ma, sig_eu=seu)
            print(f"  {tag:22s} MF17 {dname:14s} | f_BNS^int={o['q50']:.3f} [{o['q05']:.3f},{o['q95']:.3f}] "
                  f"(<{o['q90']:.3f}@90%) | lnB={o['lnB']:+7.2f}")

    print("\n2.4 SN-Ia-Independent ([Mg/H], [Eu/Mg]) with Exact 2x2 Error Covariance (E1 & E2):")
    for tag, sname, eta, covm, mmgh in (
        ("E1 All378", "MF17", 0.25, "E1", 9.0),
        ("E1 All378", "MF17", 2.50, "E1", 9.0),
        ("E1 All378", "MW_ThickThin", 0.25, "E1", 9.0),
        ("E1 All378", "Constant", 0.25, "E1", 9.0),
        ("E1 MgH<=.1", "MW_ThickThin", 0.25, "E1", 0.10),
        ("E2 All378", "MF17", 0.25, "E2", 9.0),
    ):
        for dname in ("Canonical_030", "Zevin22", "Maoz25"):
            o = infer_mgh(sname, eta, dname, cov_model=covm, max_mgh=mmgh)
            print(f"  {tag:10s} {sname:12s} eta={eta:4.2f} {dname:14s} | f_BNS^int={o['q50']:.3f} "
                  f"[{o['q05']:.3f},{o['q95']:.3f}] (<{o['q90']:.3f}@90%) | lnB={o['lnB']:+7.2f}")

    print("\n2.5 Classic ([Fe/H], [Eu/Fe]) Shape-Only — Demonstrating Strong SN Ia t_Ia,min Sensitivity:")
    for tia in (0.40, 0.04):
        for sname in ("MF17", "MW_ThickThin"):
            for dname in ("Canonical_030", "Zevin22", "Maoz25"):
                o = infer_feh(sname, 0.25, dname, t_Ia_min=tia)
                print(f"  t_Ia={tia:.2f} {sname:12s} {dname:14s} | f_BNS^int={o['q50']:.3f} "
                      f"[{o['q05']:.3f},{o['q95']:.3f}] (<{o['q90']:.3f}@90%) | lnB={o['lnB']:+7.2f}")

    # --- 2.6 JOINT MULTI-PROBE POSTERIOR (Module 1 GWTC-5.0 Budget x Module 2A [Eu/Mg] vs Age) ---
    print("\n2.6 Joint Multi-Probe Posterior (Module 1 GWTC-5.0 Prior x Module 2A [Eu/Mg] vs Age):")
    # Importance-reweight Module 1 samples (f_BNS, f_NSBH) with physical condition f_BNS + f_NSBH <= 1
    # using the exact Module 2A [Eu/Mg] likelihood L(f_BNS) (treating NSBH as prompt or delayed):
    joint_configs = [
        ("MD14 + Canonical (0.01 Msun)",       "mix_md14_can_01",  ("MD14", 0.25, "Canonical_030")),
        ("MD14 + Canonical (sim 0.006 Msun)",  "mix_md14_can_sim", ("MD14", 0.25, "Canonical_030")),
        ("MD14 + Zevin+22  (0.01 Msun)",       "mix_md14_zev_01",  ("MD14", 0.25, "Zevin22")),
        ("MD14 + Zevin+22  (sim 0.006 Msun)",  "mix_md14_zev_sim", ("MD14", 0.25, "Zevin22")),
        ("MD14 + Maoz+25   (0.01 Msun)",       "mix_md14_maoz_01", ("MD14", 0.25, "Maoz25")),
        ("MD14 + Maoz+25   (sim 0.006 Msun)",  "mix_md14_maoz_sim",("MD14", 0.25, "Maoz25")),
        ("MW-TT + Canonical (0.01 Msun)",      "mix_mwtt_can_01",  ("MW_ThickThin", 0.25, "Canonical_030")),
        ("MW-TT + Zevin+22  (0.01 Msun)",      "mix_mwtt_zev_01",  ("MW_ThickThin", 0.25, "Zevin22")),
        ("MW-TT + Zevin+22  (sim 0.006 Msun)", "mix_mwtt_zev_sim", ("MW_ThickThin", 0.25, "Zevin22")),
        ("MW-TT + Maoz+25   (0.01 Msun)",      "mix_mwtt_maoz_01", ("MW_ThickThin", 0.25, "Maoz25")),
        ("MW-TT + Maoz+25   (sim 0.006 Msun)", "mix_mwtt_maoz_sim",("MW_ThickThin", 0.25, "Maoz25")),
    ]
    def weighted_quantile(vals, weights, qs):
        idx = np.argsort(vals)
        v_s = vals[idx]
        w_s = np.cumsum(weights[idx])
        w_s /= w_s[-1]
        return np.interp(qs, w_s, v_s)

    for label, bkey, akey in joint_configs:
        f_b, f_n, f_tot = mod1["budget_samples"][bkey]
        phys = f_tot <= 1.0
        fb_p = f_b[phys]; fn_p = f_n[phys]; ft_p = f_tot[phys]
        fp_p = 1.0 - ft_p
        ll_f = np.interp(fb_p, f_fine, age_results[akey]["ll_fine"])
        w_j = np.exp(ll_f - np.max(ll_f))
        w_j /= np.sum(w_j)
        qb = weighted_quantile(fb_p, w_j, [0.05, 0.50, 0.90, 0.95])
        qt = weighted_quantile(ft_p, w_j, [0.05, 0.50, 0.90, 0.95])
        qp = weighted_quantile(fp_p, w_j, [0.05, 0.50, 0.95])
        print(f"  {label:35s} | f_BNS={qb[1]:.3f}[{qb[0]:.3f},{qb[3]:.3f}] (<{qb[2]:.3f}@90%) "
              f"| f_NSM={qt[1]:.3f}[{qt[0]:.3f},{qt[3]:.3f}] | f_prompt={qp[1]:.3f}[{qp[0]:.3f},{qp[2]:.3f}]")


# ==============================================================================
# MODULE 3: PROMPT-CHANNEL DECOMPOSITION & 2025-2026 LITERATURE RECONCILIATION
# ==============================================================================

def run_module3(mod1):
    print("\n" + "=" * 92)
    print("MODULE 3: PROMPT-CHANNEL DECOMPOSITION, DNS TENSION & 2025-2026 LITERATURE RECONCILIATION")
    print("=" * 92)

    rng = np.random.default_rng(2026)
    N = 200000
    dns_spec = fit_3quantile(23.0, 32.0, 51.0)  # Grunthal+21: 32 (+19, -9) Myr^-1 (90% CI)
    assert dns_spec[-1] < 1e-12
    R_dns_mw = sample_3quantile(dns_spec, N, rng)

    print("3.1 Galactic DNS Pulsar Rate (Grunthal+21: 32 +19/-9 Myr^-1) vs GWTC-5.0 BNS Rate:")
    for n_lab, n_mw in (("n=1.16e-2 Mpc^-3 (Abadie+10/Fishbach+26)", 1.16e-2),
                        ("n=1.00e-2 Mpc^-3 (Saleem+25/Chen+25)",    1.00e-2)):
        print(f"  -- {n_lab} --")
        for name, R_gw in (("GWTC-5.0 PixelPop", mod1["R_pp_bns"]),
                           ("GWTC-5.0 FullPop",  mod1["R_fp_bns"]),
                           ("GWTC-5.0 Mixture",  mod1["R_mix_bns"]),
                           ("GWTC-5.0 Mix Low-Spin (chi<0.05)", mod1["R_mix_bns"] / 1.9)):
            R_gw_mw = R_gw / (n_mw * 1e3)
            ratio = R_dns_mw / R_gw_mw
            q_gw = np.percentile(R_gw_mw, [5, 50, 95])
            q_rt = np.percentile(ratio, [5, 50, 95])
            p_t = 100.0 * np.mean(R_dns_mw > R_gw_mw)
            print(f"    {name:34s}: R_GW={q_gw[1]:5.2f}[{q_gw[0]:4.2f},{q_gw[2]:5.2f}] Myr^-1 | "
                  f"R_DNS/R_GW={q_rt[1]:5.1f}x [{q_rt[0]:4.1f},{q_rt[2]:5.1f}] | P(R_DNS>R_GW)={p_t:5.2f}%")

    # Reconciliation with Zenati, Beniamini & Hotokezaka (2026, arXiv:2604.11885)
    f_Eu_Z56 = mod1["f_Eu_in_Z56"]
    Y_zen_Eu = 90.0 * 2.17e-4
    Y_zen_Z56 = Y_zen_Eu / f_Eu_Z56
    Y_g5_high = mod1["R_mix_bns"] * 0.01
    Y_g5_sim = mod1["R_mix_bns"] * mod1["m_bns_sim"]
    Y_g5_pp_sim = mod1["R_pp_bns"] * mod1["m_bns_sim"]
    print("\n3.2 Reconciliation with Zenati, Beniamini & Hotokezaka (2026, arXiv:2604.11885 Table 1):")
    print(f"  m_(B,Eu)=2.17e-4 Msun => m_ej(Z>=56)={2.17e-4/f_Eu_Z56:.4f} Msun (or {2.17e-4/1.04e-3:.3f} Msun A>=69 solar)")
    print(f"  Y_(Z>=56) = R_BNS * m_ej(Z>=56) = {Y_zen_Z56:.3f} Msun Gpc^-3 yr^-1 (R_BNS=90 Gpc^-3 yr^-1)")
    for lab, arr in (("GWTC-5.0 Mix * 0.01 Msun", Y_g5_high),
                     ("GWTC-5.0 Mix * sim+KN (0.006)", Y_g5_sim),
                     ("GWTC-5.0 PixelPop * sim+KN", Y_g5_pp_sim)):
        q = np.percentile(arr, [5, 50, 95])
        pct = 100.0 * np.mean(arr < Y_zen_Z56)
        print(f"    {lab:32s}: med={q[1]:.3f}[{q[0]:.3f},{q[2]:.3f}] | Zenati+26 ratio={Y_zen_Z56/q[1]:.1f}x, exceeds {pct:.2f}% of posterior")

    # Prompt heavy (Z >= 56) channel rarity + SNe Ic-BL binomial UL + MGFs
    R_ufd_lo, R_ufd_hi = 2.5e-4 * 7.05e4, 1.4e-3 * 1.066e5
    m_ufd_lo, m_ufd_hi = 3e-5 / f_Eu_Z56, 2e-4 / f_Eu_Z56
    p_icbl_90 = 1.0 - (1.0 - 0.90)**(1.0 / 25.0)
    p_icbl_95 = 1.0 - (1.0 - 0.95)**(1.0 / 25.0)
    conv = 13.0 / 0.0116
    Rm_MD14 = (0.75 * 3800.0) / (conv * 4.053)
    Rm_MWTT = (0.75 * 3800.0) / (conv * 1.097)
    print("\n3.3 Prompt Heavy (Z >= 56) Channel Rarity & Collapsar / SNe Ic-BL Binomial Bounds:")
    print(f"  Beniamini+16 UFDs: R_rp/CCSN in [2.5e-4, 1.4e-3] => R_prompt in [{R_ufd_lo:.1f}, {R_ufd_hi:.1f}] Gpc^-3 yr^-1 "
          f"({R_ufd_lo/11.6:.1f}-{R_ufd_hi/11.6:.1f} Myr^-1/MW), m_(Z>=56) in [{m_ufd_lo:.4f}, {m_ufd_hi:.4f}] Msun")
    print(f"  Required prompt rate*yield (f_prompt=0.75, M_r=3800 Msun): {Rm_MD14:.2f} (MD14) to {Rm_MWTT:.2f} (MW-TT) Msun Gpc^-3 yr^-1")
    print(f"  Anand+24 (0/25 SNe Ic-BL NIR excess): exact 1-sided binomial UL: <{100*p_icbl_90:.1f}% (90% CL), <{100*p_icbl_95:.1f}% (95% CL)")
    print(f"    For R_IcBL ~ 2000-3500 Gpc^-3 yr^-1 (~3% of CCSNe) => R_(prolific Ic-BL) < {p_icbl_95*2000:.0f}-{p_icbl_95*3500:.0f} Gpc^-3 yr^-1 (95% CL)")
    print(f"  Patel+25a MGFs (SGR 1806-20): ~1e-6 Msun/flare => ~1-10% total r-process (~1-5% heavy Z>=56)")


# ==============================================================================
# MODULE 4: EXACT MATHEMATICAL & 3G FISHER IDENTIFIABILITY AUDIT OF arXiv:2605.23554
# ==============================================================================

def run_module4():
    print("\n" + "=" * 92)
    print("MODULE 4: EXACT MATHEMATICAL & 3G FISHER IDENTIFIABILITY AUDIT OF arXiv:2605.23554")
    print("=" * 92)

    # --- Theorem 1: Logarithmic fraction F_BNS,z0 (Eqs. 3.7 & A16) & offset dependence ---
    def F_of_f(f, A0):
        return (A0 + np.log10(f)) / (2.0 * A0 + np.log10(f * (1.0 - f)))
    def dF_df(f, A0):
        den = 2.0 * A0 + np.log10(f * (1.0 - f))
        num = (A0 + np.log10(1.0 - f)) / f + (A0 + np.log10(f)) / (1.0 - f)
        return num / (np.log(10.0) * den**2)
    def f_of_F(Ft, A0):
        lo = 10.0**(-A0) * (1.0 + 1e-12)
        return brentq(lambda f: F_of_f(f, A0) - Ft, lo, 1.0 - lo, xtol=1e-15, rtol=1e-14)

    print("4.1 Theorem 1 — Exact Jacobian & Arbitrary Offset Dependence of Eq. (3.7)/(A16):")
    for lab, A0 in (("A0=5.20 ([Eu/H]_0=0.20, c=5)", 5.20),
                    ("A0=5.87 (Fig. 1 of 2605.23554)", 5.87),
                    ("A0=10.20 (offset c=10)", 10.20)):
        jac_exact = np.log(10.0) * (A0 - np.log10(2.0))
        jac_gen = 1.0 / dF_df(0.5, A0)
        eps = 1e-5
        jac_fd = (2.0 * eps) / (F_of_f(0.5 + eps, A0) - F_of_f(0.5 - eps, A0))
        assert abs(jac_exact - jac_gen) < 1e-12 and abs(jac_exact - jac_fd) < 1e-7
        f09 = f_of_F(0.9, A0); f01 = f_of_F(0.1, A0)
        F005 = F_of_f(0.05, A0); F095 = F_of_f(0.95, A0)
        print(f"  {lab:32s}: (df/dF)|_(1/2)={jac_exact:.4f} | sig(F)=0.03 => sig(f_phys)={0.03*jac_exact:.3f} ({100*0.03*jac_exact/0.5:.1f}% rel)")
        print(f"    F=0.90 <=> f_phys={f09:.8f} (1-f={1-f09:.3e}); F=0.10 <=> f_phys={f01:.3e}; f in [0.05,0.95] => F in [{F005:.4f},{F095:.4f}]")

    # --- Setup Planck18 3G (2CE+ET, 1 yr) forward model ---
    H0_p, Om_p, Ol_p = 67.4, 0.315, 0.685
    c_km = 299792.458
    t0_p, t10_p, tg_p, zg_p, E_p = build_cosmology(H0_p, Om_p, Ol_p, 10.0)
    def dC_Gpc(z):
        return (c_km / H0_p / 1e3) * quad(lambda zp: 1.0 / E_p(zp), 0.0, z, epsrel=1e-10)[0]
    def dVdz_Gpc3(z):
        dc = dC_Gpc(z)
        return 4.0 * np.pi * (c_km / H0_p / 1e3) * dc**2 / E_p(z)

    N_T = 1800
    t_arr = np.linspace(t10_p, t0_p, N_T)
    dt = t_arr[1] - t_arr[0]
    z_arr = np.interp(t_arr, tg_p, zg_p)
    psi_arr = 0.01 * (1.0 + z_arr)**2.6 / (1.0 + ((1.0 + z_arr) / 3.2)**6.2)
    psi_MW = (psi_arr * 1e9) / 0.01
    M_ISM = 1e10 * (psi_MW / psi_MW[-1])**(1.0 / 1.4)
    M_H = 0.75 * M_ISM

    # 2CE+ET selection function phi(z) & sigma_z from 2605.23554 Appendix D Eq. (D1)
    rng_d = np.random.default_rng(12345)
    m1 = np.clip(rng_d.normal(1.4, 0.2, 20000), 1.0, 2.4)
    m2 = np.clip(rng_d.normal(1.4, 0.2, 20000), 1.0, 2.4)
    Mc_src = (m1 * m2)**0.6 / (m1 + m2)**0.2
    Th = rng_d.uniform(0.0, 1.0, 20000)
    rho_star = np.sqrt(2.0 * 81.08**2 + 61.5**2)

    z_edges = np.linspace(0.05, 1.85, 17)
    z_bins = 0.5 * (z_edges[:-1] + z_edges[1:])
    phi_b, sigz_dk, sigz_br = np.zeros(16), np.zeros(16), np.zeros(16)
    for i, zb in enumerate(z_bins):
        dc = dC_Gpc(zb)
        rho = rho_star * Th * (Mc_src * (1.0 + zb))**(5.0 / 6.0) * (1000.0 / ((1.0 + zb) * dc * 1e3))
        det = rho > 12.0
        phi_b[i] = np.mean(det)
        ddL_dz = dc + (1.0 + zb) * (c_km / H0_p / 1e3) / E_p(zb)
        sigz_dk[i] = (np.median(2.0 / rho[det]) * (1.0 + zb) * dc) / ddL_dz
        sigz_br[i] = 1e-4 * (1.0 + zb)

    u_nodes, u_w = np.polynomial.legendre.leggauss(64)
    u_01 = 0.5 * (u_nodes + 1.0); w_01 = 0.5 * u_w

    def integrate_ode(S, eta):
        Lam = (1.0 + eta) * psi_MW / M_ISM
        M = np.zeros_like(S)
        for i in range(N_T - 1):
            Lm = 0.5 * (Lam[i] + Lam[i + 1]); Sm = 0.5 * (S[i] + S[i + 1])
            dec = np.exp(-Lm * dt)
            M[i + 1] = M[i] * dec + Sm * ((1.0 - dec) / Lm if Lm * dt > 1e-8 else dt)
        return M

    # Precompute dV/dz on fine bin sub-grids for speed
    zs_sub = np.array([np.linspace(z_edges[i], z_edges[i + 1], 9) for i in range(16)])
    dVz_sub = np.array([[dVdz_Gpc3(zz) for zz in row] for row in zs_sub])

    def forward_NA(f_phys, tmin, b, A0, eta, R0=100.0, mode="EuH"):
        R_raw = np.zeros(N_T)
        ln_tm = np.log(tmin)
        for idx in range(N_T):
            tmax = t_arr[idx] - t_arr[0]
            if tmax <= tmin:
                continue
            span = np.log(tmax) - ln_tm
            tau = np.exp(ln_tm + span * u_01)
            R_raw[idx] = span * np.sum(w_01 * (tau**(b + 1.0)) * np.interp(t_arr[idx] - tau, t_arr, psi_arr))
        R_norm = R_raw / R_raw[-1]
        R_z = R0 * R_norm
        N_bins = np.zeros(16)
        for i in range(16):
            Rz = np.interp(zs_sub[i], z_arr[::-1], R_z[::-1])
            N_bins[i] = phi_b[i] * np.trapezoid(Rz * dVz_sub[i] / (1.0 + zs_sub[i]), zs_sub[i])

        Ip = integrate_ode(psi_arr / psi_arr[-1], eta)
        Id = integrate_ode(R_norm, eta)
        if mode == "EuH":
            Xp = (Ip / M_H) / (Ip[-1] / M_H[-1])
            Xd = (Id / M_H) / (Id[-1] / M_H[-1])
            Ab_arr = A0 + np.log10(np.maximum((1.0 - f_phys) * Xp + f_phys * Xd, 1e-30))
        else:  # [Eu/alpha](z)
            g = (Id / Id[-1]) / np.maximum(Ip / Ip[-1], 1e-30)
            Ab_arr = A0 + np.log10(np.maximum((1.0 - f_phys) + f_phys * g, 1e-30))
        Ab_bins = np.interp(z_bins, z_arr[::-1], Ab_arr[::-1])
        return N_bins, Ab_bins

    # --- Theorem 2: Chain-rule error in Eqs. (2.10) & (2.13) ---
    N_fid, A_fid = forward_NA(0.5, 0.2, -1.0, 5.20, 0.25, R0=100.0, mode="EuH")
    K_fid = N_fid / A_fid
    dN_dz = np.gradient(N_fid, z_bins); dA_dz = np.gradient(A_fid, z_bins); dK_dz = np.gradient(K_fid, z_bins)
    sigA_p = 0.004 * (1.0 + z_bins) * A_fid
    r_KA = ((dK_dz / dA_dz)**2 * sigA_p**2) / ((N_fid**2 / A_fid**4) * sigA_p**2)
    # Fine-grid check of BOTH the N'(z)=0 pole and the K'(z)=0 zero of Eq. (2.10)
    z_fine_chk = np.linspace(0.1, 1.8, 171)
    R_raw_f = dtd_convolve(psi_arr, t_arr, "pl", alpha=-1.0, tmin=0.2); R_raw_f /= R_raw_f[-1]
    Ip_f = integrate_ode(psi_arr / psi_arr[-1], 0.25); Id_f = integrate_ode(R_raw_f, 0.25)
    Xp_f = (Ip_f / M_H) / (Ip_f[-1] / M_H[-1]); Xd_f = (Id_f / M_H) / (Id_f[-1] / M_H[-1])
    Ab_f = 5.20 + np.log10(np.maximum(0.5 * Xp_f + 0.5 * Xd_f, 1e-30))
    phi_f = np.interp(z_fine_chk, z_bins, phi_b)
    Nz_f = phi_f * (100.0 * np.interp(z_fine_chk, z_arr[::-1], R_raw_f[::-1])) * np.array([dVdz_Gpc3(z) for z in z_fine_chk]) / (1.0 + z_fine_chk) * 0.1125
    Az_f = np.interp(z_fine_chk, z_arr[::-1], Ab_f[::-1])
    Kz_f = Nz_f / Az_f
    dNf = np.gradient(Nz_f, z_fine_chk); dKf = np.gradient(Kz_f, z_fine_chk)
    r_KN_f = ((dKf / dNf)**2) / (1.0 / Az_f**2)
    i_pole = np.argmin(np.abs(dNf))
    i_zero = np.argmin(np.abs(dKf))
    assert r_KN_f[i_pole] > 100.0 and r_KN_f[i_zero] < 0.05
    print(f"\n4.2 Theorem 2 — Multivariable Chain-Rule Error in Eqs. (2.10) & (2.13):")
    print(f"  Total detected 2CE+ET BNS/yr (R0=100, z in [0.05,1.85]): {np.sum(N_fid):.0f} events")
    print(f"  Eq. (2.10) pole at N'(z)=0 (z={z_fine_chk[i_pole]:.3f}): sig^2_(K-N,paper)/sig^2_(K-N,exact) = {r_KN_f[i_pole]:.1f}x (-> +inf at exact root)")
    print(f"  Eq. (2.10) zero at K'(z)=0 (z={z_fine_chk[i_zero]:.3f}): sig^2_(K-N,paper)/sig^2_(K-N,exact) = {r_KN_f[i_zero]:.5f}x (-> 0 at exact root)")
    print(f"  Eq. (2.13) across 16 bins: median sig^2_(K-A,paper)/sig^2_(K-A,exact) = {np.median(r_KA):.1f}x (max {np.max(r_KA):.0f}x at z={z_bins[np.argmax(r_KA)]:.3f})")

    # --- Theorem 3 & Full 3G Fisher Matrix Comparison ---
    def fisher_eval(f_phys=0.5, tmin=0.2, b=-1.0, A0=5.20, eta=0.25, R0=100.0,
                    bright=True, sig_Ab0=0.02, noise_mode="invariant",
                    prior_A0=None, prior_eta=None, obs_mode="EuH"):
        N0, Ab0 = forward_NA(f_phys, tmin, b, A0, eta, R0, obs_mode)
        p0 = [f_phys, tmin, b, A0, eta]
        steps = [1e-4, 1e-4, 1e-4, 1e-4, 1e-3]
        dN = np.zeros((5, 16)); dA = np.zeros((5, 16)); dK = np.zeros((5, 16))
        for k in range(5):
            pp = list(p0); pm = list(p0)
            pp[k] += steps[k]; pm[k] -= steps[k]
            Np, Ap = forward_NA(*pp, R0=R0, mode=obs_mode)
            Nm, Am = forward_NA(*pm, R0=R0, mode=obs_mode)
            dN[k] = (Np - Nm) / (2.0 * steps[k])
            dA[k] = (Ap - Am) / (2.0 * steps[k])
            dK[k] = (Np / Ap - Nm / Am) / (2.0 * steps[k])

        sig_z = sigz_br if bright else sigz_dk
        var_N = N0 + (np.gradient(N0, z_bins) * sig_z)**2
        sig_A = (0.004 * (1.0 + z_bins) * Ab0) if noise_mode == "paper" else (sig_Ab0 * (1.0 + z_bins))
        var_A = sig_A**2

        idx = [0, 1, 2]
        if prior_A0 is not None: idx.append(3)
        if prior_eta is not None: idx.append(4)
        np_a = len(idx)

        F_NA = np.zeros((np_a, np_a))
        F_KA_ex = np.zeros((np_a, np_a))
        F_KA_diag = np.zeros((np_a, np_a))
        for i in range(16):
            dn = dN[idx, i]; da = dA[idx, i]; dk = dK[idx, i]
            F_NA += np.outer(dn, dn) / var_N[i] + np.outer(da, da) / var_A[i]
            if obs_mode == "EuH" and A0 > 0.5:
                J = np.array([[1.0 / Ab0[i], -N0[i] / Ab0[i]**2], [0.0, 1.0]])
                Sig_KA = J @ np.diag([var_N[i], var_A[i]]) @ J.T
                D_KA = np.vstack([dk, da])
                F_KA_ex += D_KA.T @ np.linalg.inv(Sig_KA) @ D_KA
                F_KA_diag += np.outer(dk, dk) / Sig_KA[0, 0] + np.outer(da, da) / var_A[i]

        if obs_mode == "EuH" and A0 > 0.5:
            equiv_err = np.max(np.abs(F_NA - F_KA_ex)) / np.max(np.abs(F_NA))
            assert equiv_err < 1e-7, f"Theorem 3 equivalence failed: {equiv_err}"
            dc_ratio = F_KA_diag[0, 0] / F_NA[0, 0]
        else:
            equiv_err = 0.0; dc_ratio = np.nan

        if prior_A0 is not None:
            F_NA[idx.index(3), idx.index(3)] += 1.0 / prior_A0**2
        if prior_eta is not None:
            F_NA[idx.index(4), idx.index(4)] += 1.0 / prior_eta**2
        cov = np.linalg.inv(F_NA)
        sigs = np.sqrt(np.diag(cov))
        c_f_eta = cov[0, idx.index(4)] / (sigs[0] * sigs[idx.index(4)]) if 4 in idx else np.nan
        return sigs, c_f_eta, equiv_err, dc_ratio

    print("\n4.3 Theorem 3 Verification & Corrected 3G (2CE+ET, 1 yr) Physical Identifiability Forecasts:")
    print("  [A. [Eu/H](z) — Proving exact (K,A) == (N,A) equivalence, double-counting, and +0.989 outflow degeneracy]")
    rows_euh = [
        ("Fixed (A0,eta) | Dark   | R0=100 | sig=0.02", 0.5, 100.0, False, 0.02, None, None),
        ("Fixed (A0,eta) | Bright | R0=100 | sig=0.02", 0.5, 100.0, True,  0.02, None, None),
        ("Fixed (A0,eta) | Dark   | R0=40  | sig=0.02", 0.5,  40.0, False, 0.02, None, None),
        ("Free A0(0.06)  | Bright | R0=40  | sig=0.02", 0.5,  40.0, True,  0.02, 0.06, None),
        ("Free A0(0.06), eta(0.5) | R0=40 Br | 0.02",   0.5,  40.0, True,  0.02, 0.06, 0.5),
        ("Free A0(0.06), eta(1.0) | R0=40 Br | 0.02",   0.5,  40.0, True,  0.02, 0.06, 1.0),
        ("Free A0(0.06), eta(1.0) | R0=40 Dk | 0.02",   0.5,  40.0, False, 0.02, 0.06, 1.0),
        ("Free A0(0.06), eta(1.0) | R0=40 Br | 0.05",   0.5,  40.0, True,  0.05, 0.06, 1.0),
        ("Free A0(0.06), eta(1.0) | f=0.20, R0=40 0.05",0.2,  40.0, True,  0.05, 0.06, 1.0),
    ]
    for lab, fp, R0, br, sab, pA, pe in rows_euh:
        s, cfe, eqe, dcr = fisher_eval(f_phys=fp, R0=R0, bright=br, sig_Ab0=sab, prior_A0=pA, prior_eta=pe, obs_mode="EuH")
        print(f"    {lab:46s} | sig(f)={s[0]:.3f}, sig(tmin)={s[1]:.3f}, sig(b)={s[2]:.3f}, "
              f"corr(f,eta)={cfe:+.3f} | F_diag/F_ex={dcr:.3f}, equiv={eqe:.1e}")

    print("\n  [B. Constructive Remedy — Replacing [Eu/H](z) with [Eu/alpha](z) Breaks Outflow Degeneracy!]")
    rows_alp = [
        ("[Eu/alpha] | A0(0.06), eta(1.0) | f=0.50, 0.02", 0.50, 40.0, True, 0.02, 0.06, 1.0),
        ("[Eu/alpha] | A0(0.06), eta(1.0) | f=0.50, 0.05", 0.50, 40.0, True, 0.05, 0.06, 1.0),
        ("[Eu/alpha] | A0(0.06), eta(1.0) | f=0.20, 0.02", 0.20, 40.0, True, 0.02, 0.06, 1.0),
        ("[Eu/alpha] | A0(0.06), eta(1.0) | f=0.20, 0.05", 0.20, 40.0, True, 0.05, 0.06, 1.0),
    ]
    for lab, fp, R0, br, sab, pA, pe in rows_alp:
        s, cfe, _, _ = fisher_eval(f_phys=fp, A0=0.0, R0=R0, bright=br, sig_Ab0=sab, prior_A0=pA, prior_eta=pe, obs_mode="EuAlpha")
        print(f"    {lab:46s} | sig(f)={s[0]:.3f}, sig(tmin)={s[1]:.3f}, sig(b)={s[2]:.3f}, corr(f,eta)={cfe:+.3f}")

    print("\n4.4 Theorem 4 — Arbitrary Offset Non-Invariance Check (c = 2, 5, 10, 20):")
    sigs_inv = []
    for c_val in (2.0, 5.0, 10.0, 20.0):
        A0_c = 0.20 + c_val
        s_p, _, _, _ = fisher_eval(f_phys=0.5, A0=A0_c, R0=100.0, bright=True, noise_mode="paper")
        s_i, _, _, _ = fisher_eval(f_phys=0.5, A0=A0_c, R0=100.0, bright=True, noise_mode="invariant", sig_Ab0=0.02)
        sigs_inv.append(s_i[0])
        df_fac = dF_df(0.5, A0_c)
        print(f"  c={c_val:4.1f} (A0={A0_c:5.2f}): Paper noise -> sig(f)={s_p[0]:.3f}, sig(F_log)={s_p[0]*df_fac:.4f} | "
              f"Shift-invariant 0.02(1+z) -> sig(f)={s_i[0]:.3f}, sig(F_log)={s_i[0]*df_fac:.4f}")
    assert np.ptp(sigs_inv) < 1e-9, "Shift-invariant noise must give c-independent sig(f_phys)"


def main():
    mod1 = run_module1()
    run_module2(mod1)
    run_module3(mod1)
    run_module4()
    elapsed = time.time() - T_START_WALL
    print("\n" + "=" * 92)
    print(f"ALL MODULES & ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s")
    print("=" * 92)


if __name__ == "__main__":
    main()
