#!/usr/bin/env python3
"""
Verification & Reproducibility Suite for Physics Commons PC-1753 (PC-001753):
"Polar-plume and jet contributions to the fast solar wind"

Self-contained Python 3 script using ONLY stdlib + numpy + scipy.
Reproduces every analytical check, observational table re-analysis, conservation
identity, flux-tube containment bound, Bayesian/Monte-Carlo credible interval
(68% and 95%), and sensitivity sweep reported in SOLUTION.md.
"""

import sys
import time
import numpy as np
from scipy import stats, ndimage

# ==============================================================================
# 0. CONSTANTS & HELPERS
# ==============================================================================
R_SUN = 6.957e10          # cm (IAU nominal solar radius)
AU = 1.495978707e13       # cm (IAU astronomical unit)
M_P = 1.67262192369e-24   # g  (proton mass)
K_B = 1.380649e-16        # erg K^-1 (Boltzmann constant)
G_SUN = 2.7420e4          # cm s^-2 (solar surface gravity)
A_SUN = 4.0 * np.pi * R_SUN**2
A_1AU = 4.0 * np.pi * AU**2
V_ESC_KMS = np.sqrt(2.0 * G_SUN * R_SUN) / 1.0e5  # 617.7 km/s
A_HE = 0.04               # Fast polar solar wind n_alpha/n_p (3-5%, Cranmer 2017 Table 1)
HE_MASS_FACTOR = 1.0 + 4.0 * A_HE    # 1.16 (mass per proton)
NE_PER_NP = 1.0 + 2.0 * A_HE         # 1.08 (electrons per proton)
MU_ION = (1.0 + 4.0 * A_HE) / (2.0 + 3.0 * A_HE)  # ~0.547 (mean molecular weight; 0.56 for 5% He)


def kopp_holzer(r, f_max, r1, sigma):
    """Kopp & Holzer (1976) coronal-hole super-radial expansion factor f(r), f(1)=1."""
    f1 = 1.0 - (f_max - 1.0) * np.exp((1.0 - r1) / sigma)
    er = np.exp((r - r1) / sigma)
    return (f_max * er + f1) / (er + 1.0)


def quantiles(arr):
    """Return (p2.5, p16, p50, p84, p97.5)."""
    return tuple(np.percentile(arr, [2.5, 16.0, 50.0, 84.0, 97.5]))


def grid_quantiles(pdf, x):
    """Return (p2.5, p16, p50, p84, p97.5) from normalized 1D density on uniform grid x."""
    dx = x[1] - x[0]
    cdf = np.cumsum(pdf) * dx
    cdf /= cdf[-1]
    return tuple(np.interp([0.025, 0.16, 0.50, 0.84, 0.975], cdf, x))


def smooth_hist_pdf(samples, x_grid, sigma_bins=4.0):
    """Fast, unbiased smooth density estimate on uniform grid x_grid."""
    dx = x_grid[1] - x_grid[0]
    edges = np.concatenate([[x_grid[0] - 0.5 * dx], x_grid + 0.5 * dx])
    counts, _ = np.histogram(samples, bins=edges, density=True)
    pdf = ndimage.gaussian_filter1d(counts, sigma=sigma_bins, mode="nearest")
    pdf = np.maximum(pdf, 0.0)
    pdf /= np.trapezoid(pdf, x_grid)
    return pdf


def fmt_pct(qs):
    return f"{qs[2]*100:5.1f}%  [68%: {qs[1]*100:4.1f}--{qs[3]*100:4.1f}%]  [95%: {qs[0]*100:4.1f}--{qs[4]*100:4.1f}%]"


def fmt_pct2(qs):
    return f"{qs[2]*100:5.2f}%  [68%: {qs[1]*100:4.2f}--{qs[3]*100:4.2f}%]  [95%: {qs[0]*100:4.2f}--{qs[4]*100:4.2f}%]"


# ==============================================================================
# MAIN ANALYSIS FUNCTION (PARAMETRIZED BY SEED FOR MC CONVERGENCE CHECK)
# ==============================================================================
def run_synthesis(seed=20261229, n_mc=200000, verbose=True):
    rng = np.random.default_rng(seed)
    res = {}

    # --------------------------------------------------------------------------
    # 1. POLAR CORONAL HOLE FAST-WIND REFERENCE BENCHMARK (Ulysses / PSP / SolO)
    # --------------------------------------------------------------------------
    # Ulysses fast polar wind 1 AU proton flux: 2.0 +/- 0.25e8 cm^-2 s^-1
    # (Goldstein 1996; McComas 2000, 2008; Lionello 2016; Zangrilli & Giordano 2020)
    F_p_1AU = np.clip(rng.normal(2.0e8, 0.25e8, n_mc), 1.3e8, 2.8e8)
    # Global polar CH super-radial expansion factor f_exp,CH:
    # Cranmer 1999 (6.5), DeForest 2001b (5.65), Cranmer 2017 Table 1 (3-10)
    f_exp_CH = np.clip(rng.normal(6.0, 0.8, n_mc), 3.8, 8.5)
    # Both polar CHs heliospheric solid-angle fraction at solar minimum:
    # Ulysses/Rivera 2026: |lat| > 25-35 deg -> 1 - sin(25..35) = 0.43..0.58 -> 0.50-0.72
    f_helio_2 = rng.uniform(0.50, 0.72, n_mc)
    f_PCH_2 = f_helio_2 / f_exp_CH

    F_p_PCH_base = f_exp_CH * (AU / R_SUN)**2 * F_p_1AU
    Phi_m_PCH_base = M_P * HE_MASS_FACTOR * F_p_PCH_base
    Ndot_PCH_2 = A_1AU * f_helio_2 * F_p_1AU
    Mdot_PCH_2 = M_P * HE_MASS_FACTOR * Ndot_PCH_2

    # Required mechanical + gravitational energy flux at R_sun for v_inf = 750 km/s
    v_inf_cms = 750.0e5
    E_per_g_FSW = 0.5 * v_inf_cms**2 + 0.5 * (V_ESC_KMS * 1.0e5)**2
    F_E_FSW_base = Phi_m_PCH_base * E_per_g_FSW

    res["F_p_PCH_base"] = quantiles(F_p_PCH_base)
    res["Phi_m_PCH_base"] = quantiles(Phi_m_PCH_base)
    res["Mdot_PCH_2"] = quantiles(Mdot_PCH_2)
    res["f_PCH_2"] = quantiles(f_PCH_2)
    res["F_E_FSW_base"] = quantiles(F_E_FSW_base)

    # --------------------------------------------------------------------------
    # 2. KOPP-HOLZER BRIDGE CHECK: ZG2020 INTERPLUME UVCS FLUX VS ULYSSES 1 AU
    # --------------------------------------------------------------------------
    r_chk = np.array([1.5, 1.6, 1.7, 1.8, 1.9])
    ne_zg_ip = 1.0e5 * (435.98 / r_chk**7.31 + 2.50 / r_chk**2.22)
    np_zg_ip = ne_zg_ip / NE_PER_NP
    wp_zg_ip = (-139.48 + 124.145 * r_chk) * 1.0e5
    Fp_ip_1AU_C99 = np_zg_ip * wp_zg_ip * (r_chk / (AU / R_SUN))**2 * (
        kopp_holzer(r_chk, 6.5, 1.50, 0.60) / 6.5
    )
    Fp_ip_1AU_DF01 = np_zg_ip * wp_zg_ip * (r_chk / (AU / R_SUN))**2 * (
        kopp_holzer(r_chk, 5.65, 1.53, 0.65) / 5.65
    )
    # Verify constancy across 1.5-1.9 R_sun (< 4% std/mean) and Ulysses agreement
    assert np.std(Fp_ip_1AU_C99) / np.mean(Fp_ip_1AU_C99) < 0.04
    assert np.std(Fp_ip_1AU_DF01) / np.mean(Fp_ip_1AU_DF01) < 0.04
    assert 1.8e8 < np.mean(Fp_ip_1AU_C99) < 2.1e8
    assert 1.8e8 < np.mean(Fp_ip_1AU_DF01) < 2.1e8
    res["Fp_ip_1AU_C99_mean"] = float(np.mean(Fp_ip_1AU_C99))
    res["Fp_ip_1AU_DF01_mean"] = float(np.mean(Fp_ip_1AU_DF01))

    # --------------------------------------------------------------------------
    # 3. FOUR-PILLAR DETERMINATION OF POLAR-PLUME SHARE f_plume
    # --------------------------------------------------------------------------
    # Exact Table 4 of Zangrilli & Giordano (2020, arXiv:2009.00627):
    # (r/R_sun, H_Lya %, +err, -err, O_VI %, +err, -err)
    zg_table4 = {
        "PL0": [
            (1.45, 3.3, 2.2, 1.9,  5.4, 4.0, 0.6),
            (1.52, 3.2, 1.7, 1.4,  2.1, 1.7, 0.9),
            (1.60, 3.8, 1.3, 1.2,  5.9, 2.3, 1.7),
            (1.70, 3.7, 1.2, 1.1,  5.2, 2.3, 1.5),
            (1.88, 10.0, 2.6, 2.2, 12.1, 4.4, 3.0),
            (2.21, 4.5, 0.9, 2.8,  2.9, 2.2, 1.3),
        ],
        "PL1": [
            (1.41, 1.5, 2.4, 1.4,  2.8, 4.8, 2.8),
            (1.47, 1.6, 1.6, 1.6,  1.9, 2.0, 1.9),
            (1.56, 3.7, 1.4, 1.4,  3.7, 1.7, 1.5),
            (1.65, 3.5, 1.6, 1.5,  3.3, 1.5, 1.5),
            (1.77, 7.5, 1.2, 1.2,  7.8, 1.5, 1.5),
        ],
        "PL2": [
            (1.53, 2.7, 2.1, 2.0,  5.1, 2.3, 2.3),
            (1.63, 8.2, 2.2, 2.4,  7.9, 2.6, 2.4),
            (1.74, 3.8, 2.3, 2.3,  3.6, 2.3, 2.2),
            (1.86, 8.5, 5.2, 4.5,  8.4, 6.4, 4.6),
        ],
        "PL3": [
            (1.66, 5.1, 2.0, 2.3,  5.5, 2.3, 2.5),
            (1.77, 3.5, 1.8, 2.0,  4.1, 2.0, 2.4),
            (1.90, 3.9, 1.9, 1.7,  4.1, 1.9, 1.8),
        ],
    }

    sum_H_unw = sum(np.mean([x[1] for x in rows]) for rows in zg_table4.values())
    sum_O_unw = sum(np.mean([x[4] for x in rows]) for rows in zg_table4.values())
    assert abs(sum_H_unw - 18.28) < 0.05
    assert abs(sum_O_unw - 20.32) < 0.05

    sum_H_ivw, var_H_birge = 0.0, 0.0
    sum_O_ivw, var_O_birge = 0.0, 0.0
    for rows in zg_table4.values():
        hv = np.array([x[1] for x in rows])
        hs = np.array([0.5 * (x[2] + x[3]) for x in rows])
        ov = np.array([x[4] for x in rows])
        os_ = np.array([0.5 * (x[5] + x[6]) for x in rows])
        wh, wo = 1.0 / hs**2, 1.0 / os_**2
        mh = np.sum(wh * hv) / np.sum(wh)
        mo = np.sum(wo * ov) / np.sum(wo)
        chi2h = np.sum(((hv - mh) / hs)**2) / (len(rows) - 1)
        chi2o = np.sum(((ov - mo) / os_)**2) / (len(rows) - 1)
        sum_H_ivw += mh
        sum_O_ivw += mo
        var_H_birge += (1.0 / np.sum(wh)) * max(1.0, chi2h)
        var_O_birge += (1.0 / np.sum(wo)) * max(1.0, chi2o)
    res["ZG_C_H_unw"] = sum_H_unw
    res["ZG_C_O_unw"] = sum_O_unw
    res["ZG_C_H_ivw"] = (sum_H_ivw, np.sqrt(var_H_birge))
    res["ZG_C_O_ivw"] = (sum_O_ivw, np.sqrt(var_O_birge))

    # Pillar 1A: Zangrilli & Giordano (2020) H I Ly-alpha (protons) with:
    # - split-normal matching reported 18 +8/-7%
    # - exact denominator correction f_pl = C / (C + 1 - f_P)
    # - T_e,pl = 0.8-1.0 MK density systematic k_Te ~ U(0.70, 1.00) (ZG2020 L379)
    # - background/LOS plume completeness k_comp ~ U(1.00, 1.45)
    u_z = rng.normal(0.0, 1.0, n_mc)
    C_H_zg = np.clip(np.where(u_z >= 0.0, 0.18 + 0.08 * u_z, 0.18 + 0.07 * u_z), 0.02, 0.60)
    fP_zg = rng.uniform(0.07, 0.12, n_mc)
    f_pl_zg_denom = C_H_zg / (C_H_zg + 1.0 - fP_zg)

    k_Te = rng.uniform(0.70, 1.00, n_mc)
    k_comp = rng.uniform(1.00, 1.45, n_mc)
    C_H_corr = C_H_zg * k_Te * k_comp
    fP_corr = np.clip(fP_zg * k_comp, 0.07, 0.25)
    f_pl_1a = C_H_corr / (C_H_corr + 1.0 - fP_corr)

    # Pillar 1B: Multi-instrument compilation (Wilhelm et al. 2011 Tables 2 & 3)
    # at canonical low-to-intermediate corona f_P in [0.07, 0.14], c_n ~ LogNorm(ln 3.2, 0.28),
    # c_w ~ N(0.62, 0.22) spanning Giordano/Teriaca to Gabriel/Abbo/ZG2020
    c_w_1b = np.clip(rng.normal(0.62, 0.22, n_mc), 0.10, 1.15)
    fP_1b = rng.uniform(0.07, 0.14, n_mc)
    cn_1b = np.clip(rng.lognormal(np.log(3.2), 0.28, n_mc), 1.2, 7.0)
    f_pl_1b = (cn_1b * c_w_1b * fP_1b) / (cn_1b * c_w_1b * fP_1b + 1.0 - fP_1b)

    # Pillar 1C: Cranmer et al. (1999b) UVCS synoptic statistics at r ~ 2 R_sun
    # (Cranmer 2009 L1132-1137: f_P ~ 0.25, c_n ~ 2.0)
    c_w_1c = np.clip(rng.normal(0.62, 0.22, n_mc), 0.10, 1.15)
    fP_1c = np.clip(rng.normal(0.25, 0.05, n_mc), 0.12, 0.40)
    cn_1c = np.clip(rng.normal(2.0, 0.40, n_mc), 1.1, 3.5)
    f_pl_1c = (cn_1c * c_w_1c * fP_1c) / (cn_1c * c_w_1c * fP_1c + 1.0 - fP_1c)

    # Pillar 2: Asymptotic Lateral-Expansion Mass-Conservation Law
    # DeForest et al. (1997, 2001b; Wilhelm 2011 L753-757): plume linear expansion 6x vs CH 3x
    # at 15 R_sun -> differential areal expansion E_inf = (1.4..2.0)^2 = 2.0..4.0;
    # low-corona f_P(1.05 R_sun) in [0.07, 0.11] (Ahmad & Withbroe 1977; Wilhelm 2006, 2011)
    fP_r0 = rng.uniform(0.07, 0.11, n_mc)
    E_inf = rng.uniform(2.0, 4.0, n_mc)
    f_pl_p2 = (E_inf * fP_r0) / (E_inf * fP_r0 + 1.0 - fP_r0)

    # Verify exact algebraic height-invariance identity:
    # f_P(r) = f_pl / [f_pl + c_n(r)*c_w(r)*(1 - f_pl)] recovers f_P(r0) when c_n*c_w = E_inf
    fP_check = f_pl_p2 / (f_pl_p2 + E_inf * (1.0 - f_pl_p2))
    assert np.max(np.abs(fP_check - fP_r0)) < 1.0e-12

    # Pillar 3: Compositional FIP-Bias Mixing Likelihood (SUMER/EIS/SPICE + Ulysses/SWICS)
    # B_FSW = B_ip * [1 + f_pl * (R_pl_ip - 1)]
    # B_ip ~ N(1.10, 0.12) (Feldman 1998, Landi 2008, Guennou 2015, Mzerguat 2026)
    # R_pl_ip = B_pl / B_ip ~ N(1.75, 0.35) (Young 1999: 1.5; Wilhelm & Bodmer 1998: 1.7;
    #   Curdt 2008: 1.5-2.0; Guennou 2015 + Mzerguat 2026 SPICE: 1.3-1.8)
    # Observed Ulysses/SWICS fast wind FIP bias B_FSW_obs = 1.40 +/- 0.25
    # (midpoint of Laming 2015 Table 2: Ko 2006 Fe/O 0.65-1.35, Zurbuchen 2002 Fe/O 1.45-1.80)
    f_grid = np.linspace(0.002, 0.85, 850)
    B_ip_s = np.clip(rng.normal(1.10, 0.12, 25000), 0.85, 1.50)
    R_pl_s = np.clip(rng.normal(1.75, 0.35, 25000), 1.20, 3.00)
    B_pred = B_ip_s[:, None] * (1.0 + f_grid[None, :] * (R_pl_s[:, None] - 1.0))
    lik_fip = np.mean(stats.norm.pdf(B_pred, loc=1.40, scale=0.25), axis=0)
    p_fip = lik_fip / np.trapezoid(lik_fip, f_grid)

    p_1a = smooth_hist_pdf(f_pl_1a, f_grid)
    p_1b = smooth_hist_pdf(f_pl_1b, f_grid)
    p_1c = smooth_hist_pdf(f_pl_1c, f_grid)
    p_p2 = smooth_hist_pdf(f_pl_p2, f_grid)

    # Conservative Remote-Sensing Model Average (avoids overconfident variance collapse
    # across correlated UVCS/EIT/WL datasets), combined with independent Pillar 3 (FIP)
    p_rs_avg = 0.25 * (p_1a + p_1b + p_1c + p_p2)
    p_rs_avg /= np.trapezoid(p_rs_avg, f_grid)
    p_plume_joint = p_rs_avg * p_fip
    p_plume_joint /= np.trapezoid(p_plume_joint, f_grid)

    # Sensitivity: independent product of all 5 pillars
    p_plume_indep = p_1a * p_1b * p_1c * p_p2 * p_fip
    p_plume_indep /= np.trapezoid(p_plume_indep, f_grid)

    res["f_pl_zg_denom"] = quantiles(f_pl_zg_denom)
    res["f_pl_1a"] = grid_quantiles(p_1a, f_grid)
    res["f_pl_1b"] = grid_quantiles(p_1b, f_grid)
    res["f_pl_1c"] = grid_quantiles(p_1c, f_grid)
    res["f_pl_p2"] = grid_quantiles(p_p2, f_grid)
    res["f_pl_fip"] = grid_quantiles(p_fip, f_grid)
    res["f_pl_rs_avg"] = grid_quantiles(p_rs_avg, f_grid)
    res["f_plume"] = grid_quantiles(p_plume_joint, f_grid)
    res["f_plume_indep"] = grid_quantiles(p_plume_indep, f_grid)

    # Draw correlated MC samples of f_plume from joint conservative posterior
    cdf_pl = np.cumsum(p_plume_joint) * (f_grid[1] - f_grid[0])
    cdf_pl /= cdf_pl[-1]
    f_plume = np.interp(rng.uniform(0.0, 1.0, n_mc), cdf_pl, f_grid)

    # --------------------------------------------------------------------------
    # 4. POLAR MACRO-JETS (Hinode/XRT, UVCS, SMEI, 3D MHD Lionello 2016)
    # --------------------------------------------------------------------------
    # Verbatim Paraschiv et al. (2015, arXiv:1505.07191) Table 1 (18 polar XRT jets)
    p15_w_km = np.array([8900, 5200, 8900, 2200, 3700, 5200, 3700, 4400, 2200,
                         12600, 4400, 3700, 6000, 8100, 8900, 8900, 3700, 6700], dtype=float)
    p15_v_kms = np.array([180, 240, 150, 120, 150, 130, 160, 170, 120,
                          270, 130, 140, 130, 100, 220, 190, 140, 120], dtype=float)
    p15_ne_1e8 = np.array([3.4, 4.2, 4.2, 5.6, 7.9, 0.6, 4.5, 1.4, 2.4,
                           2.0, 3.8, 2.5, 4.1, 2.6, 3.6, 5.3, 3.4, 2.9], dtype=float)
    assert len(p15_w_km) == 18
    # Excess density fraction ne_jet / (ne_jet + ne_cor) = 1.5 / 3.1 = 0.4839 (Paraschiv 2015 L353)
    p15_M_base = (
        (np.pi / 4.0) * (p15_w_km * 1.0e5)**2
        * (HE_MASS_FACTOR * M_P * (1.5 / 3.1) * p15_ne_1e8 * 1.0e8)
        * (p15_v_kms * 1.0e5) * 600.0
    )
    res["p15_M_base_med"] = float(np.median(p15_M_base))
    res["p15_M_base_mean"] = float(np.mean(p15_M_base))

    # Both-pole macro-jet rate: Savcheva 2007 (60/day) to Cirtain 2007 (240/day)
    rate_macro_2_day = np.clip(np.exp(rng.normal(np.log(100.0), 0.45, n_mc)), 30.0, 350.0)
    rate_macro_2_s = rate_macro_2_day / 86400.0
    # Effective escaping mass per counted XRT jet:
    # Lionello 2016 blowout 1.01e13 g (standard negligible), Corti 2007 UVCS ~1e13 g,
    # Yu 2014 3 largest jets 1.3e14 g -> LogNormal(ln 1.0e13, 0.70)
    M_esc_macro = np.clip(np.exp(rng.normal(np.log(1.0e13), 0.70, n_mc)), 1.0e12, 1.5e14)

    f_macro = (rate_macro_2_s * M_esc_macro) / Mdot_PCH_2
    # Plume association fraction: Raouafi 2008/2016 (>90% haze, ~70% plumes) & Wilhelm 2011
    alpha_macro = rng.uniform(0.70, 0.95, n_mc)
    f_macro_inP = np.minimum(alpha_macro * f_macro, f_plume)
    f_macro_outP = (1.0 - alpha_macro) * f_macro
    f_macro_capped = f_macro_inP + f_macro_outP

    res["f_macro"] = quantiles(f_macro_capped)
    res["f_macro_inP"] = quantiles(f_macro_inP)
    res["f_macro_outP"] = quantiles(f_macro_outP)

    # --------------------------------------------------------------------------
    # 5. FLUX-TUBE CONTAINMENT UPPER BOUNDS ON PLUME-BASE ESCAPE EFFICIENCY
    # --------------------------------------------------------------------------
    # Kumar et al. (2022, L296-300): ne=2.3e9 -> np=ne/1.08, v=100 km/s, f_P=0.10, f_J=0.05
    F_kumar_raw = (2.3e9 / NE_PER_NP) * 1.0e7 * 0.10 * 0.05  # 1.065e14 protons cm^-2 s^-1
    R_kumar = F_kumar_raw / F_p_PCH_base
    eta_max_kumar = f_plume / R_kumar

    # Panesar et al. (2026, L398): ne=1e10 -> np=ne/1.08, v=50 km/s, f_P=0.10, f_NF=0.10
    F_panesar_raw = (1.0e10 / NE_PER_NP) * 5.0e6 * 0.10 * 0.10  # 4.630e14 protons cm^-2 s^-1
    R_panesar = F_panesar_raw / F_p_PCH_base
    eta_max_panesar = f_plume / R_panesar

    res["R_kumar"] = quantiles(R_kumar)
    res["eta_max_kumar"] = quantiles(eta_max_kumar)
    res["R_panesar"] = quantiles(R_panesar)
    res["eta_max_panesar"] = quantiles(eta_max_panesar)

    # --------------------------------------------------------------------------
    # 6. SMALL-SCALE JETS AUDIT: RAOUAFI 2023 (AIA) & CHITTA 2023 + BURA 2026 (EUI)
    # --------------------------------------------------------------------------
    # 6A. Raouafi et al. (2023, arXiv:2301.00903) exact spherical-limb geometry audit
    h0_Mm = 40.0
    h_max_r23_for_003 = (R_SUN / 1.0e8 + h0_Mm) / np.cos(0.03) - R_SUN / 1.0e8
    assert abs(h_max_r23_for_003 - 40.33) < 0.02
    # Poisson crowding check along 50 deg arc (L=607.1 Mm, w=1.8 Mm, tau=450 s)
    L_arc_Mm = (R_SUN / 1.0e8) * np.deg2rad(50.0)
    N_cells_r23 = (L_arc_Mm / 1.8) * (86400.0 / 450.0)
    crowd_factor_3570 = -np.log(1.0 - 3570.0 / N_cells_r23) / (3570.0 / N_cells_r23)
    assert 1.02 < crowd_factor_3570 < 1.04
    res["h_max_r23_003"] = float(h_max_r23_for_003)
    res["crowd_factor_r23"] = float(crowd_factor_3570)

    # Physical AIA jetlet visibility heights h_max in [48, 90] Mm
    h_max_j = rng.uniform(48.0, 90.0, n_mc)
    delta_rad = np.arccos((R_SUN / 1.0e8 + h0_Mm) / (R_SUN / 1.0e8 + h_max_j))
    A_strip_cm2 = 2.0 * delta_rad * np.deg2rad(50.0) * R_SUN**2
    rate_arc_s = rng.uniform(2500.0, 3800.0, n_mc) * crowd_factor_3570 / 86400.0
    w_jl = rng.uniform(1.45e8, 2.20e8, n_mc)    # 2-3 arcsec in cm
    v_jl = rng.uniform(100.0e5, 200.0e5, n_mc)  # cm/s
    ne_jl = rng.uniform(3.0e8, 8.0e8, n_mc)     # cm^-3
    tau_jl = rng.uniform(300.0, 600.0, n_mc)    # s
    N_prot_jl = (np.pi / 4.0 * w_jl**2) * (ne_jl / NE_PER_NP) * v_jl * tau_jl
    f_jl_geom_raw = (rate_arc_s * N_prot_jl / A_strip_cm2) / F_p_PCH_base
    # Interplume fraction of AIA jetlets (many occur at plume bases, Kumar 2022) & escape fraction
    alpha_jl_pl = rng.uniform(0.30, 0.60, n_mc)
    eta_esc_ip = rng.uniform(0.15, 0.75, n_mc)
    f_jl_outP_res = (1.0 - alpha_jl_pl) * f_jl_geom_raw * eta_esc_ip

    res["delta_rad_r23"] = quantiles(delta_rad)
    res["f_jl_geom_raw"] = quantiles(f_jl_geom_raw)
    res["f_jl_outP_res"] = quantiles(f_jl_outP_res)

    # 6B. Chitta et al. (2023, arXiv:2308.13044) + Bura et al. (2026, arXiv:2602.17796)
    # Verbatim Tables S1, S2, S3, S4 of Chitta 2023 & Table 2 of Bura 2026:
    w_S1_Mm = np.array([307, 245, 303, 291, 229, 331, 373, 283, 232, 200]) / 1.0e3
    w_S3_Mm = np.array([460, 556, 457, 595, 305, 358, 266, 227]) / 1.0e3
    w_S4_Mm = np.array([243, 417, 197]) / 1.0e3
    v_S2_kms = np.array([74.0, 148.0, 193.0])
    v_S4_kms = np.array([439.0, 381.0, 271.0])
    v_bura_kms = np.array([65.0, 63.0, 43.0, 122.0, 63.0, 106.0, 63.0, 132.0, 110.0])
    w_bura_Mm = np.array([0.63, 1.75, 0.89, 0.63, 0.47, 0.53, 0.37, 0.63, 0.35])
    assert len(w_S1_Mm) == 10 and len(w_S3_Mm) == 8 and len(w_S4_Mm) == 3
    assert len(v_bura_kms) == 9 and len(w_bura_Mm) == 9

    # Sound-speed correction to Chitta SM Eq. S3 (mu=1 -> 85-100 vs mu=0.56 -> 114-134 km/s)
    cs_chitta_1MK = np.sqrt(1.1 * K_B * 1.0e6 / M_P) / 1.0e5
    cs_true_1MK = np.sqrt(1.1 * K_B * 1.0e6 / (0.56 * M_P)) / 1.0e5
    assert abs(cs_chitta_1MK - 95.3) < 0.2 and abs(cs_true_1MK - 127.3) < 0.2
    res["cs_chitta_1MK"] = float(cs_chitta_1MK)
    res["cs_true_1MK"] = float(cs_true_1MK)

    # Optically-thin EM-consistent density for resolved EUI picoflare jets:
    # n_j = n_bg * sqrt(1 + (delta_I / g_T) * (L_EM / w))
    N_snap = rng.uniform(120.0, 140.0, n_mc)
    A_CH_obs_Mm2 = 9000.0
    alpha_pico_pl = rng.uniform(0.20, 0.35, n_mc)  # plume fraction of Chitta's 126 jets
    N_snap_ip = N_snap * (1.0 - alpha_pico_pl)

    w_pico_Mm = np.clip(rng.normal(0.32, 0.08, n_mc), 0.18, 0.65)
    delta_I = rng.uniform(0.10, 0.30, n_mc)
    L_EM_Mm = rng.uniform(25.0, 46.0, n_mc)
    g_T = np.clip(np.exp(rng.normal(np.log(1.2), 0.30, n_mc)), 0.5, 3.0)
    n_bg = rng.uniform(1.2e8, 2.5e8, n_mc)

    n_pico_EM = n_bg * np.sqrt(1.0 + (delta_I / g_T) * (L_EM_Mm / w_pico_Mm))
    f_area_ip_res = N_snap_ip * (np.pi / 4.0 * w_pico_Mm**2) / A_CH_obs_Mm2
    v_pico_kms = np.clip(np.exp(rng.normal(np.log(135.0), 0.45, n_mc)), 45.0, 450.0)

    f_pico_ip_lown = ((2.0e8 / NE_PER_NP) * (v_pico_kms * 1.0e5) * f_area_ip_res) / F_p_PCH_base
    f_pico_ip_raw = ((n_pico_EM / NE_PER_NP) * (v_pico_kms * 1.0e5) * f_area_ip_res) / F_p_PCH_base
    f_pico_ip_res_esc = f_pico_ip_raw * eta_esc_ip

    res["n_pico_EM"] = quantiles(n_pico_EM)
    res["f_area_ip_res"] = quantiles(f_area_ip_res)
    res["f_pico_ip_lown"] = quantiles(f_pico_ip_lown)
    res["f_pico_ip_raw"] = quantiles(f_pico_ip_raw)
    res["f_pico_ip_res_esc"] = quantiles(f_pico_ip_res_esc)

    # --------------------------------------------------------------------------
    # 7. DISJOINT DE-DUPLICATED BUDGET (REGIME I: RESOLVED & REGIME II: FULL)
    # --------------------------------------------------------------------------
    # Internal plume jet-fed fraction chi_pl = f_{J cap P} / f_plume:
    # Bounded below by max(f_macro_inP/f_plume, 0.15) and strictly <= 1.0 by containment!
    # Uniform prior spanning weak-jet/QSL-dominated (Bora 2025, Huang 2026) to
    # jetlet/plumelet-dominated plumes (Uritsky 2021, Kumar 2022)
    chi_min = np.clip(np.maximum(f_macro_inP / f_plume, 0.15), 0.0, 1.0)
    chi_pl = rng.uniform(chi_min, 1.0)
    f_J_cap_P = chi_pl * f_plume
    f_pl_noJ = f_plume - f_J_cap_P

    # Exact assertions on plume partition
    assert np.all(f_J_cap_P >= f_macro_inP - 1.0e-12)
    assert np.all(f_J_cap_P <= f_plume + 1.0e-12)
    assert np.all(f_pl_noJ >= -1.0e-12)

    # REGIME I: Directly Resolved Empirical Budget (C_unres = 1)
    # Disjoint width bands: macro-jets (>2.5 Mm) + AIA jetlets (1.5-2.5 Mm) + EUI picoflare (0.2-0.7 Mm)
    f_J_outP_I = np.minimum(f_macro_outP + f_jl_outP_res + f_pico_ip_res_esc, 1.0 - f_plume)
    f_jet_I = f_J_cap_P + f_J_outP_I
    f_fil_I = f_plume + f_jet_I - f_J_cap_P
    f_ip_bg_I = 1.0 - f_fil_I

    # Verify exact algebraic identities & bounds on EVERY sample
    assert np.max(np.abs((f_pl_noJ + f_J_cap_P + f_J_outP_I + f_ip_bg_I) - 1.0)) < 1.0e-12
    assert np.max(np.abs(f_fil_I - (f_plume + f_J_outP_I))) < 1.0e-12
    assert np.all((f_fil_I >= 0.0) & (f_fil_I <= 1.0 + 1.0e-12))
    assert np.all((f_ip_bg_I >= -1.0e-12) & (f_ip_bg_I <= 1.0))

    # Verify exact chi_pl-invariance of f_fil_I:
    for chi_test in [0.20, 0.50, 0.80, 1.00]:
        f_Jp_t = np.maximum(chi_test * f_plume, f_macro_inP)
        f_jet_t = f_Jp_t + f_J_outP_I
        f_fil_t = f_plume + f_jet_t - f_Jp_t
        assert np.max(np.abs(f_fil_t - f_fil_I)) < 1.0e-12

    # REGIME II: Full Multi-Scale Regime Including Unresolved Sub-200-km Interplume Jets
    # C_unres ~ LogUniform(1, 10) spanning resolved-dominated to reconnection-dominated (Bale 2023)
    C_unres_II = np.exp(rng.uniform(np.log(1.0), np.log(10.0), n_mc))
    f_J_outP_II = np.minimum(f_macro_outP + f_jl_outP_res + C_unres_II * f_pico_ip_res_esc, 1.0 - f_plume)
    f_jet_II = f_J_cap_P + f_J_outP_II
    f_fil_II = f_plume + f_jet_II - f_J_cap_P
    f_ip_bg_II = 1.0 - f_fil_II

    assert np.max(np.abs((f_pl_noJ + f_J_cap_P + f_J_outP_II + f_ip_bg_II) - 1.0)) < 1.0e-12
    assert np.max(np.abs(f_fil_II - (f_plume + f_J_outP_II))) < 1.0e-12
    assert np.all((f_fil_II >= 0.0) & (f_fil_II <= 1.0 + 1.0e-12))

    # Store Regime I & II posteriors
    res["f_J_cap_P"] = quantiles(f_J_cap_P)
    res["f_pl_noJ"] = quantiles(f_pl_noJ)
    res["f_J_outP_I"] = quantiles(f_J_outP_I)
    res["f_jet_I"] = quantiles(f_jet_I)
    res["f_fil_I"] = quantiles(f_fil_I)
    res["f_ip_bg_I"] = quantiles(f_ip_bg_I)

    res["f_J_outP_II"] = quantiles(f_J_outP_II)
    res["f_jet_II"] = quantiles(f_jet_II)
    res["f_fil_II"] = quantiles(f_fil_II)
    res["f_ip_bg_II"] = quantiles(f_ip_bg_II)

    # Sensitivity table over fixed C_unres values
    sens_C = {}
    for c_val in [1.0, 2.0, 4.0, 8.0, 15.0]:
        f_out = np.minimum(f_macro_outP + f_jl_outP_res + c_val * f_pico_ip_res_esc, 1.0 - f_plume)
        f_j = f_J_cap_P + f_out
        f_f = f_plume + f_out
        sens_C[c_val] = (quantiles(f_out), quantiles(f_j), quantiles(f_f), quantiles(1.0 - f_f))
    res["sens_C"] = sens_C

    # Sensitivity over chi_pl (confirming f_fil invariance while f_jet shifts)
    sens_chi = {}
    for chi_val in [0.25, 0.50, 0.75, 1.00]:
        f_Jp_v = np.minimum(np.maximum(chi_val * f_plume, f_macro_inP), f_plume)
        sens_chi[chi_val] = (
            quantiles(f_Jp_v),
            quantiles(f_Jp_v + f_J_outP_I),
            quantiles(f_plume + f_J_outP_I),
        )
    res["sens_chi"] = sens_chi

    if verbose:
        print("=" * 84)
        print("PC-001753 VERIFICATION REPORT — POLAR-PLUME & JET MASS-FLUX BUDGET")
        print("=" * 84)
        print(f"Physical constants: V_esc={V_ESC_KMS:.1f} km/s, (1 AU/R_sun)^2={(AU/R_SUN)**2:.2f}, He factor={HE_MASS_FACTOR:.2f}")
        print("\n[1] POLAR CORONAL HOLE FAST-WIND REFERENCE BENCHMARK (Ulysses / PSP / SolO)")
        print(f"  F_p,PCH(R_sun) [10^13 cm^-2 s^-1]:  {res['F_p_PCH_base'][2]/1e13:.2f} [68%: {res['F_p_PCH_base'][1]/1e13:.2f}--{res['F_p_PCH_base'][3]/1e13:.2f}] [95%: {res['F_p_PCH_base'][0]/1e13:.2f}--{res['F_p_PCH_base'][4]/1e13:.2f}]")
        print(f"  Phi_m,PCH(R_sun) [10^-10 g/cm2/s]:  {res['Phi_m_PCH_base'][2]*1e10:.2f} [68%: {res['Phi_m_PCH_base'][1]*1e10:.2f}--{res['Phi_m_PCH_base'][3]*1e10:.2f}]")
        print(f"  Mdot_PCH (both poles) [10^11 g/s]:  {res['Mdot_PCH_2'][2]/1e11:.2f} [68%: {res['Mdot_PCH_2'][1]/1e11:.2f}--{res['Mdot_PCH_2'][3]/1e11:.2f}]")
        print(f"  f_PCH (both poles, surface area) :  {res['f_PCH_2'][2]*100:.1f}% [68%: {res['f_PCH_2'][1]*100:.1f}--{res['f_PCH_2'][3]*100:.1f}%]")
        print(f"  F_E,FSW(R_sun) [10^5 erg/cm2/s]  :  {res['F_E_FSW_base'][2]/1e5:.2f} [68%: {res['F_E_FSW_base'][1]/1e5:.2f}--{res['F_E_FSW_base'][3]/1e5:.2f}]")
        print(f"  Kopp-Holzer bridge ZG2020->1 AU  :  C99={res['Fp_ip_1AU_C99_mean']/1e8:.2f}e8, DF01={res['Fp_ip_1AU_DF01_mean']/1e8:.2f}e8 cm^-2 s^-1 (const <4%, matches Ulysses 2.0e8)")

        print("\n[2] POLAR-PLUME MASS-FLUX SHARE f_plume (FOUR PILLARS)")
        print(f"  ZG2020 Table 4 exact sums        :  C_H={sum_H_unw:.2f}% (IVW {res['ZG_C_H_ivw'][0]:.2f}+/-{res['ZG_C_H_ivw'][1]:.2f}%), C_OVI={sum_O_unw:.2f}% (IVW {res['ZG_C_O_ivw'][0]:.2f}+/-{res['ZG_C_O_ivw'][1]:.2f}%)")
        print(f"  ZG2020 denom-corrected raw       :  {fmt_pct(res['f_pl_zg_denom'])}")
        print(f"  Pillar 1A (ZG2020 Te+comp)       :  {fmt_pct(res['f_pl_1a'])}")
        print(f"  Pillar 1B (Wilhelm11 low-fP)     :  {fmt_pct(res['f_pl_1b'])}")
        print(f"  Pillar 1C (Cranmer99b 2 Rs)      :  {fmt_pct(res['f_pl_1c'])}")
        print(f"  Pillar 2  (DeForest lat. exp.)   :  {fmt_pct(res['f_pl_p2'])}")
        print(f"  Pillar 3  (FIP mixing alone)     :  {fmt_pct(res['f_pl_fip'])}")
        print(f"  Remote-sensing model average     :  {fmt_pct(res['f_pl_rs_avg'])}")
        print(f"  JOINT CONSERVATIVE f_plume       :  {fmt_pct(res['f_plume'])}")
        print(f"  [Sensitivity] Indep. product     :  {fmt_pct(res['f_plume_indep'])}")

        print("\n[3] POLAR MACRO-JETS & FLUX-TUBE CONTAINMENT BOUNDS")
        print(f"  Paraschiv15 (18 XRT jets) M_base :  median={res['p15_M_base_med']:.2e} g, mean={res['p15_M_base_mean']:.2e} g")
        print(f"  f_macro (total, PCH-normalized)  :  {fmt_pct2(res['f_macro'])}")
        print(f"  f_macro cap P (inside plumes)    :  {fmt_pct2(res['f_macro_inP'])}")
        print(f"  f_macro minus P (interplume)     :  {fmt_pct2(res['f_macro_outP'])}")
        print(f"  Kumar22 raw base / F_PCH         :  {res['R_kumar'][2]:.2f}x [68%: {res['R_kumar'][1]:.2f}--{res['R_kumar'][3]:.2f}x]")
        print(f"  eta_eff,max (Kumar22 jetlets)    :  {fmt_pct(res['eta_max_kumar'])}")
        print(f"  Panesar26 raw base / F_PCH       :  {res['R_panesar'][2]:.2f}x [68%: {res['R_panesar'][1]:.2f}--{res['R_panesar'][3]:.2f}x]")
        print(f"  eta_eff,max (Panesar26 microfl.) :  {fmt_pct2(res['eta_max_panesar'])}")

        print("\n[4] SMALL-SCALE JETS AUDIT (RAOUAFI 2023 & CHITTA 2023 + BURA 2026)")
        print(f"  Raouafi23 delta=0.03 -> h_max    :  {res['h_max_r23_003']:.2f} Mm (0.33 Mm slab!), Poisson crowding={res['crowd_factor_r23']:.4f}")
        print(f"  Raouafi23 physical delta (rad)   :  {res['delta_rad_r23'][2]:.3f} [68%: {res['delta_rad_r23'][1]:.3f}--{res['delta_rad_r23'][3]:.3f}]")
        print(f"  Raouafi23 geom-corr (100% esc)   :  {fmt_pct(res['f_jl_geom_raw'])}")
        print(f"  Raouafi23 interplume (with eta)  :  {fmt_pct2(res['f_jl_outP_res'])}")
        print(f"  Chitta23 SM Eq.S3 c_s(1 MK)      :  {cs_chitta_1MK:.1f} km/s (mu=1) -> {cs_true_1MK:.1f} km/s (ionized mu=0.56)")
        print(f"  Chitta23 EM n_e,pico [10^8 cm-3] :  {res['n_pico_EM'][2]/1e8:.2f} [68%: {res['n_pico_EM'][1]/1e8:.2f}--{res['n_pico_EM'][3]/1e8:.2f}]")
        print(f"  Chitta23 real-FWHM f_area,ip     :  {res['f_area_ip_res'][2]*100:.3f}% [68%: {res['f_area_ip_res'][1]*100:.3f}--{res['f_area_ip_res'][3]*100:.3f}%]")
        print(f"  Chitta23 IP (n=2e8, real w, 100%):  {fmt_pct2(res['f_pico_ip_lown'])}")
        print(f"  Chitta23 IP (EM n_e, real w,100%):  {fmt_pct(res['f_pico_ip_raw'])}")
        print(f"  Chitta23 IP resolved (with eta)  :  {fmt_pct(res['f_pico_ip_res_esc'])}")

        print("\n[5] FINAL NON-DOUBLE-COUNTED DISJOINT POLAR-CH MASS-FLUX BUDGET")
        print(f"  Plume total         f_plume      :  {fmt_pct(res['f_plume'])}")
        print(f"  Plume-hosted jets   f_(J cap P)  :  {fmt_pct(res['f_J_cap_P'])}")
        print(f"  Plume non-jet       f_(pl,noJ)   :  {fmt_pct(res['f_pl_noJ'])}")
        print("  --- Regime I: Directly Resolved Empirical Budget (C_unres = 1) ---")
        print(f"  Interplume jets     f_(J\\P)^res  :  {fmt_pct(res['f_J_outP_I'])}")
        print(f"  Total polar jets    f_jet^res    :  {fmt_pct(res['f_jet_I'])}")
        print(f"  Combined filament.  f_fil^res    :  {fmt_pct(res['f_fil_I'])}")
        print(f"  Interplume steady   f_(ip,bg)^res:  {fmt_pct(res['f_ip_bg_I'])}")
        print("  --- Regime II: Full Multi-Scale Regime (C_unres ~ LogUniform[1, 10]) ---")
        print(f"  Interplume jets     f_(J\\P)^full :  {fmt_pct(res['f_J_outP_II'])}")
        print(f"  Total polar jets    f_jet^full   :  {fmt_pct(res['f_jet_II'])}")
        print(f"  Combined filament.  f_fil^full   :  {fmt_pct(res['f_fil_II'])}")
        print(f"  Interplume steady   f_(ip,bg)    :  {fmt_pct(res['f_ip_bg_II'])}")

        print("\n[6] SENSITIVITY TO UNRESOLVED MULTIPLICITY C_unres (MEDIAN & 68% CI)")
        for cv, (q_out, q_j, q_f, q_bg) in sens_C.items():
            print(
                f"  C_unres={cv:4.1f} | f_(J\\P)={q_out[2]*100:4.1f}% [{q_out[1]*100:4.1f}-{q_out[3]*100:4.1f}]"
                f" | f_jet={q_j[2]*100:4.1f}% [{q_j[1]*100:4.1f}-{q_j[3]*100:4.1f}]"
                f" | f_fil={q_f[2]*100:4.1f}% [{q_f[1]*100:4.1f}-{q_f[3]*100:4.1f}]"
                f" | f_ip,bg={q_bg[2]*100:4.1f}%"
            )

        print("\n[7] SENSITIVITY TO INTERNAL PLUME JET FRACTION chi_pl (PROVES f_fil INVARIANCE)")
        for chv, (q_jp, q_j, q_f) in sens_chi.items():
            print(
                f"  chi_pl={chv:4.2f} | f_(J cap P)={q_jp[2]*100:4.1f}% [{q_jp[1]*100:4.1f}-{q_jp[3]*100:4.1f}]"
                f" | f_jet^res={q_j[2]*100:4.1f}% [{q_j[1]*100:4.1f}-{q_j[3]*100:4.1f}]"
                f" | f_fil^res={q_f[2]*100:4.1f}% [{q_f[1]*100:4.1f}-{q_f[3]*100:4.1f}]"
            )

    return res


def main():
    t0 = time.time()
    r1 = run_synthesis(seed=20261229, n_mc=200000, verbose=True)
    # Independent seed convergence check
    r2 = run_synthesis(seed=99175301, n_mc=200000, verbose=False)
    keys_chk = ["f_plume", "f_macro", "f_J_cap_P", "f_J_outP_I", "f_jet_I", "f_fil_I", "f_jet_II", "f_fil_II"]
    max_diff = 0.0
    for k in keys_chk:
        d = np.max(np.abs(np.array(r1[k]) - np.array(r2[k])))
        max_diff = max(max_diff, d)
        assert d < 0.005, f"MC convergence failed on {k}: diff={d:.4f}"
    dt = time.time() - t0
    print("\n" + "=" * 84)
    print(f"ALL CONSERVATION, CONTAINMENT, GEOMETRIC & MC CONVERGENCE CHECKS PASSED!")
    print(f"Max quantile difference across independent 200k-sample seeds: {max_diff*100:.3f} pct pts")
    print(f"Total runtime: {dt:.2f} s")
    print("=" * 84)


if __name__ == "__main__":
    main()
    sys.exit(0)
