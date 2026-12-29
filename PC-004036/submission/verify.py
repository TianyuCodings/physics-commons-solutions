#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons Problem PC-004036 (PC-4036, Revision 1):
"Formation channels and observational discrimination of intermediate-mass black hole seeds"

Uses ONLY Python 3 stdlib + numpy + scipy. Zero network calls, zero external file reads.
Reproduces every numerical result in SOLUTION.md and CHANGES.md across all four pillars:
  Part I   : Local nuclear IMBH model extrapolation (10^2 - 10^5 Msun) with full
             Zou+2025 occupation-fraction uncertainty propagation (both delta log M_{*,1/2}
             = +0.2/-0.4 dex shift and full 16th-84th percentile posterior envelope) and
             explicit separation of directly constrained (M_* >= 10^8 Msun) vs extrapolated
             (10^6 <= M_* < 10^8 Msun) contributions
             [Zou+2025 arXiv:2510.05252; Driver+2022 arXiv:2203.08539;
              Greene+2020 arXiv:1911.09678; Burke+2025 arXiv:2410.11177]
  Part II  : Planck-2018 EPS progenitor-consumption lower bounds, Recoil-Reseeding Floor
             Theorem verification across xi_sink_min in {0.03, 0.10, 0.30}, and quantitative
             withdrawal diagnostic of the previous mass-blind 1D merger-ODE off-nuclear census
             [Fakhouri+2010 arXiv:1001.2304; Moster+2013 arXiv:1205.5807;
              Lousto & Zlochower 2013 arXiv:1211.7099; Regan & Volonteri 2024 arXiv:2405.17975]
  Part III : High-z JWST Kerr/slim-disk growth bounds (z_form=20 & 30), non-LRD number
             conservation, Fei+2025 vs Zou+2025 comparison with uncertainties, and conditional
             z=8->5 Soltan continuity analysis anchored to published BHAD(z) measurements
             and exact break-even BHAD(5)/BHAD(8) ratios
             [Taylor+2026 arXiv:2610.37564; Fei+2025 arXiv:2509.20452;
              Umeda+2026 arXiv:2512.04208; Shen+2020 arXiv:2001.02696;
              Pouliasis+2024 arXiv:2401.13515; Aird+2015 arXiv:1503.01120;
              Yang+2023 arXiv:2303.11736; Juodzbalis+2025/26 arXiv:2508.21748]
  Part IV  : Multi-generation (M_k, chi_k) hierarchical BH-BH merger Markov survival chain,
             LVK O3/GWTC-4 Waste-to-Seed Ratio bound (with Zou+25 dwarf-occupation uncertainty),
             core-collapse GC rate limit, and universal Omega Centauri birth-mass survival cliff
             [Hofmann+2016 arXiv:1605.01938; Lousto & Zlochower 2013 arXiv:1211.7099;
              Martinez+2026 arXiv:2602.23431; LVK O3 arXiv:2105.15120;
              Xia+2026 arXiv:2605.05563; Goold+2026 arXiv:2612.17784]
"""

import time
import numpy as np
from scipy import integrate, interpolate, optimize

T_START = time.perf_counter()

# =============================================================================
# PHYSICAL & PLANCK 2018 FLAT-LCDM COSMOLOGICAL CONSTANTS
# =============================================================================
G_SI = 6.67430e-11
C_SI = 2.99792458e8
M_P_SI = 1.67262192369e-27
SIGMA_T_SI = 6.6524587321e-29
MSUN_SI = 1.98847e30
LSUN_ERG_S = 3.828e33
PC_SI = 3.0856775814913673e16
MPC_SI = 1e6 * PC_SI
YR_S = 365.25 * 86400.0
GYR_S = 1e9 * YR_S

# Planck 2018 flat LCDM (TT,TE,EE+lowE+lensing, T_CMB=2.7255 K, N_eff=3.046)
H = 0.6736
OM_M = 0.3153
OM_B = 0.0493
OM_R = 2.4728e-5 * (1.0 + 0.2271073 * 3.046) / (H**2)  # 9.220e-5
OM_L = 1.0 - OM_M - OM_R
N_S = 0.9649
SIGMA_8 = 0.8111
H0_SI = (H * 100.0) * 1e3 / MPC_SI
RHO_CRIT_0 = 2.77536627e11 * H**2   # Msun cMpc^-3
RHO_M_0 = RHO_CRIT_0 * OM_M         # Msun cMpc^-3
DELTA_C0 = 1.686

T_EDD_PURE_H_GYR = (SIGMA_T_SI * C_SI) / (4.0 * np.pi * G_SI * M_P_SI) / GYR_S
MU_E_COSMIC = 2.0 / (1.0 + 0.76)
T_EDD_COSMIC_GYR = T_EDD_PURE_H_GYR / MU_E_COSMIC


def Ez(z):
    return np.sqrt(OM_R * (1.0 + z)**4 + OM_M * (1.0 + z)**3 + OM_L)


def dt_dz_yr(z):
    return 1.0 / ((1.0 + z) * H0_SI * Ez(z) * YR_S)


def cosmic_age_gyr(z):
    val, _ = integrate.quad(lambda zp: 1.0 / ((1.0 + zp) * Ez(zp)), z, np.inf, epsrel=1e-11)
    return val / (H0_SI * GYR_S)


def _D_unnorm(z):
    val, _ = integrate.quad(lambda zp: (1.0 + zp) / Ez(zp)**3, z, np.inf, epsrel=1e-11)
    return 2.5 * OM_M * Ez(z) * val


D0_NORM = _D_unnorm(0.0)


def growth_factor(z):
    return _D_unnorm(z) / D0_NORM


def delta_c(z):
    return DELTA_C0 / growth_factor(z)


# =============================================================================
# PART I: LOCAL NUCLEAR IMBH MODEL EXTRAPOLATION & UNCERTAINTY PROPAGATION
# =============================================================================
def gsmf_driver22(log_mstar, renorm=True):
    """Driver et al. (2022, arXiv:2203.08539) Table 7 double-Schechter GSMF [cMpc^-3 dex^-1]."""
    shift = 0.0807 if renorm else 0.0
    x = 10.0 ** (log_mstar - 10.745)
    phi1 = 10.0 ** (-2.437 + shift)
    phi2 = 10.0 ** (-3.201 + shift)
    return np.log(10.0) * np.exp(-x) * (phi1 * x**(-0.466 + 1.0) + phi2 * x**(-1.530 + 1.0))


def gsmf_driver22_morph(log_mstar, kind='early'):
    """Driver+2022 Table 9 morphological single-Schechter GSMFs (+0.0866 dex z=0 renorm)."""
    renorm = 0.0866
    if kind == 'early':
        comps = [(10.954, -2.994 + renorm, -0.524), (10.499, -2.469 + renorm, +0.003)]
    else:
        comps = [(10.513, -3.065 + renorm, -1.264), (10.436, -3.332 + renorm, -1.569)]
    tot = np.zeros_like(log_mstar, dtype=float)
    for lm, lp, a in comps:
        x = 10.0 ** (log_mstar - lm)
        tot += np.log(10.0) * np.exp(-x) * (10.0**lp) * x**(a + 1.0)
    return tot


def f_occ_zou25_param(log_mstar, log_M0=9.46, delta=3.91, theta=0.80):
    """Zou et al. (2025, arXiv:2510.05252) Eq. (2) evaluated at Fig. 5 marginal medians."""
    arg = np.clip(-theta * delta * (log_mstar - log_M0), -500.0, 500.0)
    return (1.0 + delta * np.exp(arg)) ** (-1.0 / delta)


# Pointwise posterior percentiles of f_occ(log M_*) directly from Zou+2025 Table 2 & Fig. 6
# (reproducing Table 2 at log M_* = 7.0..7.4 to <= 0.001 and bin intervals [8,9]=33+13/-9%, [9,10]=66+8/-7%).
ZOU25_LM_GRID = np.array([6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0, 10.5, 11.0, 11.5, 12.0])
ZOU25_F_P02 = np.array([0.0010, 0.0041, 0.0138, 0.0387, 0.0930, 0.1903, 0.3414, 0.5454, 0.7343, 0.8405, 0.8990, 0.9346, 0.9579])
ZOU25_F_P16 = np.array([0.0125, 0.0240, 0.0457, 0.0849, 0.1525, 0.2598, 0.4160, 0.6127, 0.7932, 0.9012, 0.9554, 0.9800, 0.9911])
ZOU25_F_P50 = np.array([0.0469, 0.0706, 0.1063, 0.1596, 0.2387, 0.3524, 0.5059, 0.6851, 0.8537, 0.9536, 0.9884, 0.9973, 0.9994])
ZOU25_F_P84 = np.array([0.1303, 0.1685, 0.2184, 0.2831, 0.3679, 0.4763, 0.6103, 0.7618, 0.9084, 0.9845, 0.9985, 0.9999, 1.0000])
ZOU25_F_P98 = np.array([0.3265, 0.3718, 0.4249, 0.4837, 0.5524, 0.6319, 0.7255, 0.8383, 0.9507, 0.9965, 0.9999, 1.0000, 1.0000])


def f_occ_zou25_pct(log_mstar, pct='50'):
    """Smooth piecewise-linear interpolation of Zou+2025 Fig. 6 / Table 2 posterior percentiles."""
    table = {'2.3': ZOU25_F_P02, '16': ZOU25_F_P16, '50': ZOU25_F_P50, '84': ZOU25_F_P84, '97.7': ZOU25_F_P98}
    return np.interp(log_mstar, ZOU25_LM_GRID, table[pct])


def bhmf_zou25_poly(log_mbh):
    """Zou+2025 Eq. (42) quartic polynomial fit (4 < log M_BH < 10)."""
    x = log_mbh
    return 10.0 ** (-0.0420 - 0.941*x + 0.0592*x**2 + 0.0142*x**3 - 0.00156*x**4)


def compute_bhmf(log_mbh_arr, scaling, focc_fn, mstar_min=6.0, mstar_max=12.5, ngrid=2000, renorm=True):
    lm_grid = np.linspace(mstar_min, mstar_max, ngrid)
    dlm = lm_grid[1] - lm_grid[0]
    if scaling == 'GS19':
        mu = 8.13 + 1.72 * (lm_grid - 11.0)
        sig = 0.61
        w = focc_fn(lm_grid) * gsmf_driver22(lm_grid, renorm=renorm)
        kern = np.exp(-0.5 * ((log_mbh_arr[:, None] - mu[None, :]) / sig)**2) / (np.sqrt(2.0*np.pi) * sig)
        return np.sum(kern * w[None, :], axis=1) * dlm
    elif scaling == 'GSH20_all_lim':
        mu = 7.43 + 1.61 * (lm_grid - np.log10(3e10))
        sig = 0.81
        w = focc_fn(lm_grid) * gsmf_driver22(lm_grid, renorm=renorm)
        kern = np.exp(-0.5 * ((log_mbh_arr[:, None] - mu[None, :]) / sig)**2) / (np.sqrt(2.0*np.pi) * sig)
        return np.sum(kern * w[None, :], axis=1) * dlm
    elif scaling == 'GSH20_all_nolim':
        mu = 7.56 + 1.39 * (lm_grid - np.log10(3e10))
        sig = 0.79
        w = focc_fn(lm_grid) * gsmf_driver22(lm_grid, renorm=renorm)
        kern = np.exp(-0.5 * ((log_mbh_arr[:, None] - mu[None, :]) / sig)**2) / (np.sqrt(2.0*np.pi) * sig)
        return np.sum(kern * w[None, :], axis=1) * dlm
    elif scaling == 'GSH20_morph':
        mu_e = 7.89 + 1.33 * (lm_grid - np.log10(3e10))
        sig_e = 0.65
        mu_l = 6.70 + 1.61 * (lm_grid - np.log10(3e10))
        sig_l = 0.65
        phi_e = gsmf_driver22_morph(lm_grid, 'early')
        phi_l = gsmf_driver22_morph(lm_grid, 'late')
        phi_tot = gsmf_driver22(lm_grid, renorm=renorm)
        scale = np.where((phi_e + phi_l) > 0, phi_tot / (phi_e + phi_l), 1.0)
        w_e = focc_fn(lm_grid) * phi_e * scale
        w_l = focc_fn(lm_grid) * phi_l * scale
        ke = np.exp(-0.5 * ((log_mbh_arr[:, None] - mu_e[None, :]) / sig_e)**2) / (np.sqrt(2.0*np.pi) * sig_e)
        kl = np.exp(-0.5 * ((log_mbh_arr[:, None] - mu_l[None, :]) / sig_l)**2) / (np.sqrt(2.0*np.pi) * sig_l)
        return (np.sum(ke * w_e[None, :], axis=1) + np.sum(kl * w_l[None, :], axis=1)) * dlm
    raise ValueError(scaling)


def _gsmf_weighted_avg(focc_fn, lo, hi, npts=2000):
    lm = np.linspace(lo, hi, npts)
    g = gsmf_driver22(lm, renorm=True)
    return float(np.trapezoid(focc_fn(lm) * g, lm) / np.trapezoid(g, lm))


def run_part1():
    print("=" * 78)
    print("PART I: LOCAL NUCLEAR IMBH MODEL EXTRAPOLATION & UNCERTAINTIES (10^2-10^5 Msun)")
    print("=" * 78)

    # Benchmark 1: Zou+2025 parametric Eq. (2) AND exact Fig. 6 / Table 2 posterior curves
    m_half_par = optimize.brentq(lambda lm: f_occ_zou25_param(lm) - 0.5, 7.0, 11.0)
    m_half_p50 = optimize.brentq(lambda lm: f_occ_zou25_pct(lm, '50') - 0.5, 7.0, 11.0)
    m_half_p16 = optimize.brentq(lambda lm: f_occ_zou25_pct(lm, '16') - 0.5, 7.0, 11.0)
    m_half_p84 = optimize.brentq(lambda lm: f_occ_zou25_pct(lm, '84') - 0.5, 7.0, 11.0)
    f89_par = _gsmf_weighted_avg(f_occ_zou25_param, 8.0, 9.0)
    f910_par = _gsmf_weighted_avg(f_occ_zou25_param, 9.0, 10.0)
    f1112_par = _gsmf_weighted_avg(f_occ_zou25_param, 11.0, 12.0)

    f89_p50 = _gsmf_weighted_avg(lambda lm: f_occ_zou25_pct(lm, '50'), 8.0, 9.0)
    f89_p16 = _gsmf_weighted_avg(lambda lm: f_occ_zou25_pct(lm, '16'), 8.0, 9.0)
    f89_p84 = _gsmf_weighted_avg(lambda lm: f_occ_zou25_pct(lm, '84'), 8.0, 9.0)
    f910_p50 = _gsmf_weighted_avg(lambda lm: f_occ_zou25_pct(lm, '50'), 9.0, 10.0)
    f910_p16 = _gsmf_weighted_avg(lambda lm: f_occ_zou25_pct(lm, '16'), 9.0, 10.0)
    f910_p84 = _gsmf_weighted_avg(lambda lm: f_occ_zou25_pct(lm, '84'), 9.0, 10.0)
    f1112_p50 = _gsmf_weighted_avg(lambda lm: f_occ_zou25_pct(lm, '50'), 11.0, 12.0)

    print(f"  Zou+25 parametric Eq.2 median: log M_*,1/2 = {m_half_par:.3f}; "
          f"bins [8,9]={100*f89_par:.1f}%, [9,10]={100*f910_par:.1f}%, [11,12]={100*f1112_par:.1f}%")
    print(f"  Zou+25 Fig.6/Table 2 posterior: log M_*,1/2 = {m_half_p50:.3f} (16-84%: [{m_half_p84:.3f}, {m_half_p16:.3f}], pub: 9.0 +0.2/-0.4)")
    print(f"    bin [8,9]  = {100*f89_p50:.1f}% (16-84%: [{100*f89_p16:.1f}%, {100*f89_p84:.1f}%]; pub: 33 +13/-9% = [24%, 46%])")
    print(f"    bin [9,10] = {100*f910_p50:.1f}% (16-84%: [{100*f910_p16:.1f}%, {100*f910_p84:.1f}%]; pub: 66 +8/-7% = [59%, 74%])")
    print(f"    bin [11,12]= {100*f1112_p50:.1f}% (pub: >93% at 2sig)")
    assert abs(m_half_par - 9.051) < 0.01
    assert abs(m_half_p50 - 8.985) < 0.03
    assert abs(f89_p50 - 0.334) < 0.005 and abs(f89_p16 - 0.243) < 0.005 and abs(f89_p84 - 0.458) < 0.005
    assert abs(f910_p50 - 0.660) < 0.005 and abs(f910_p16 - 0.584) < 0.01 and abs(f910_p84 - 0.741) < 0.005

    # Benchmark 2: Zou+2025 Eq. (42) BHMF reproduction (raw Driver+22 normalization)
    x_chk = np.array([4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0])
    phi_raw_par = compute_bhmf(x_chk, 'GS19', f_occ_zou25_param, mstar_min=5.0, renorm=False)
    phi_raw_p50 = compute_bhmf(x_chk, 'GS19', lambda lm: f_occ_zou25_pct(lm, '50'), mstar_min=5.0, renorm=False)
    diff_par = np.log10(phi_raw_par) - np.log10(bhmf_zou25_poly(x_chk))
    diff_p50 = np.log10(phi_raw_p50) - np.log10(bhmf_zou25_poly(x_chk))
    print(f"  Zou+25 Eq.42 check (raw Driver+22): param max|diff| [4-7]/[4-10] = {np.max(np.abs(diff_par[:4])):.3f}/{np.max(np.abs(diff_par)):.3f} dex; "
          f"Fig.6 50% = {np.max(np.abs(diff_p50[:4])):.3f}/{np.max(np.abs(diff_p50)):.3f} dex")
    assert np.max(np.abs(diff_par[:4])) < 0.03 and np.max(np.abs(diff_p50[:4])) < 0.03

    # Occupied galaxy counts (with Zou+25 16% / 50% / 84% uncertainty)
    n_occ_summary = {}
    print("\n  Occupied local galaxy densities (Driver+22 z=0 renorm * Zou+25 Fig.6 50% [16%, 84%]):")
    for mmin in [6.0, 7.0, 8.0, 9.0, 10.0]:
        lm = np.linspace(mmin, 12.5, 3000)
        g = gsmf_driver22(lm, renorm=True)
        ng = float(np.trapezoid(g, lm))
        n16 = float(np.trapezoid(f_occ_zou25_pct(lm, '16') * g, lm))
        n50 = float(np.trapezoid(f_occ_zou25_pct(lm, '50') * g, lm))
        n84 = float(np.trapezoid(f_occ_zou25_pct(lm, '84') * g, lm))
        npar = float(np.trapezoid(f_occ_zou25_param(lm) * g, lm))
        n_occ_summary[mmin] = (n50, n16, n84, npar)
        print(f"    M_* >= 10^{mmin:.0f}: n_gal={ng:.4e} | n_occ(Fig6 50% [16-84%])={n50:.4e} [{n16:.4e}, {n84:.4e}] (param={npar:.4e})")

    lm_dw = np.linspace(8.0, 10.0, 2000)
    g_dw = gsmf_driver22(lm_dw, renorm=True)
    n_dw_50 = float(np.trapezoid(f_occ_zou25_pct(lm_dw, '50') * g_dw, lm_dw))
    n_dw_16 = float(np.trapezoid(f_occ_zou25_pct(lm_dw, '16') * g_dw, lm_dw))
    n_dw_84 = float(np.trapezoid(f_occ_zou25_pct(lm_dw, '84') * g_dw, lm_dw))
    n_dw_par = float(np.trapezoid(f_occ_zou25_param(lm_dw) * g_dw, lm_dw))
    print(f"    Dwarfs 10^8-10^10: n_occ_dwarf = {n_dw_50:.4e} [{n_dw_16:.4e}, {n_dw_84:.4e}] cMpc^-3 (param={n_dw_par:.4e})")

    # Nuclear IMBH census across 4 scalings, 3 M_* thresholds (10^6, 10^7, 10^8), and ALL Zou+25 uncertainty models
    scalings = ['GS19', 'GSH20_all_lim', 'GSH20_morph', 'GSH20_all_nolim']
    occ_models = [
        ('Param_lo',  lambda lm: f_occ_zou25_param(lm - 0.2)),   # log M_{*,1/2} +0.2 dex (lower f_occ)
        ('Param_med', f_occ_zou25_param),
        ('Param_hi',  lambda lm: f_occ_zou25_param(lm + 0.4)),   # log M_{*,1/2} -0.4 dex (higher f_occ)
        ('Fig6_16',   lambda lm: f_occ_zou25_pct(lm, '16')),
        ('Fig6_50',   lambda lm: f_occ_zou25_pct(lm, '50')),
        ('Fig6_84',   lambda lm: f_occ_zou25_pct(lm, '84')),
        ('Unity',     lambda lm: np.ones_like(lm)),
    ]
    xbins = [(2.0, 3.0), (3.0, 4.0), (4.0, 5.0), (2.0, 5.0), (5.0, 6.0), (6.0, 10.5)]
    results_p1 = {}
    for mmin in [6.0, 7.0, 8.0]:
        for sc in scalings:
            for olbl, ffn in occ_models:
                vals = {}
                for lo, hi in xbins:
                    xg = np.linspace(lo, hi, 300)
                    phi = compute_bhmf(xg, sc, ffn, mstar_min=mmin, renorm=True)
                    vals[(lo, hi)] = (float(np.trapezoid(phi, xg)), float(np.trapezoid(phi * 10.0**xg, xg)))
                results_p1[(mmin, sc, olbl)] = vals

    print("\n  [A] Per-scaling Nuclear IMBH Model Extrapolation (M_* >= 10^6) vs Directly Constrained (M_* >= 10^8):")
    for sc in scalings:
        n6_m, r6_m = results_p1[(6.0, sc, 'Fig6_50')][(2.0, 5.0)]
        n6_16, r6_16 = results_p1[(6.0, sc, 'Fig6_16')][(2.0, 5.0)]
        n6_84, r6_84 = results_p1[(6.0, sc, 'Fig6_84')][(2.0, 5.0)]
        n6_plo, _ = results_p1[(6.0, sc, 'Param_lo')][(2.0, 5.0)]
        n6_pmed, r6_pmed = results_p1[(6.0, sc, 'Param_med')][(2.0, 5.0)]
        n6_phi, _ = results_p1[(6.0, sc, 'Param_hi')][(2.0, 5.0)]
        n7_m, _ = results_p1[(7.0, sc, 'Fig6_50')][(2.0, 5.0)]
        n8_m, r8_m = results_p1[(8.0, sc, 'Fig6_50')][(2.0, 5.0)]
        n8_16, r8_16 = results_p1[(8.0, sc, 'Fig6_16')][(2.0, 5.0)]
        n8_84, r8_84 = results_p1[(8.0, sc, 'Fig6_84')][(2.0, 5.0)]
        f_ex8 = 100.0 * (1.0 - n8_m / n6_m)
        f_ex7 = 100.0 * (1.0 - n7_m / n6_m)
        frho_ex8 = 100.0 * (1.0 - r8_m / r6_m)
        # Decade-by-decade extrapolated fractions (<10^8)
        dec_ex = [100.0 * (1.0 - results_p1[(8.0, sc, 'Fig6_50')][b][0] / results_p1[(6.0, sc, 'Fig6_50')][b][0])
                  for b in [(2.0, 3.0), (3.0, 4.0), (4.0, 5.0)]]
        print(f"    {sc:15s}:")
        print(f"      M_*>=10^8 (direct): n={n8_m:.3e} [{n8_16:.3e}, {n8_84:.3e}] | rho={r8_m:5.1f} [{r8_16:5.1f}, {r8_84:5.1f}]")
        print(f"      M_*>=10^6 (extrap): n={n6_m:.3e} [Fig6 16-84%: {n6_16:.3e}-{n6_84:.3e}; dM1/2 shift: {n6_plo:.3e}-{n6_phi:.3e}, par_med={n6_pmed:.3e}]")
        print(f"                          rho={r6_m:5.1f} [{r6_16:5.1f}, {r6_84:5.1f}] | extrap(<10^8): n={f_ex8:4.1f}% (<10^7:{f_ex7:4.1f}%), rho={frho_ex8:4.1f}% | dec[2-3,3-4,4-5]={np.round(dec_ex,1)}%")

    print("\n  [B] Decade-by-decade Nuclear IMBH Densities (Zou+25 Fig.6 50% [16-84%], M_* >= 10^6 & M_* >= 10^8):")
    for mmin in [8.0, 6.0]:
        print(f"    M_* >= 10^{mmin:.0f} Msun:")
        for sc in scalings:
            d23 = results_p1[(mmin, sc, 'Fig6_50')][(2.0, 3.0)][0]
            d34 = results_p1[(mmin, sc, 'Fig6_50')][(3.0, 4.0)][0]
            d45 = results_p1[(mmin, sc, 'Fig6_50')][(4.0, 5.0)][0]
            n_ge5_m = results_p1[(mmin, sc, 'Fig6_50')][(5.0, 6.0)][0] + results_p1[(mmin, sc, 'Fig6_50')][(6.0, 10.5)][0]
            n_ge5_16 = results_p1[(mmin, sc, 'Fig6_16')][(5.0, 6.0)][0] + results_p1[(mmin, sc, 'Fig6_16')][(6.0, 10.5)][0]
            n_ge5_84 = results_p1[(mmin, sc, 'Fig6_84')][(5.0, 6.0)][0] + results_p1[(mmin, sc, 'Fig6_84')][(6.0, 10.5)][0]
            rho_smbh = results_p1[(mmin, sc, 'Fig6_50')][(6.0, 10.5)][1]
            print(f"      {sc:15s}: [2-3]={d23:.2e}, [3-4]={d34:.2e}, [4-5]={d45:.2e} | n(>=10^5)={n_ge5_m:.3e} [{n_ge5_16:.3e},{n_ge5_84:.3e}] | rho(>=10^6)={rho_smbh:.2e}")

    # Envelope summaries & assertions
    def env(mmin, olbls, sc_list=scalings):
        ns = [results_p1[(mmin, s, o)][(2.0, 5.0)][0] for s in sc_list for o in olbls]
        rs = [results_p1[(mmin, s, o)][(2.0, 5.0)][1] for s in sc_list for o in olbls]
        return min(ns), max(ns), min(rs), max(rs)

    n8_med_lo, n8_med_hi, r8_med_lo, r8_med_hi = env(8.0, ['Fig6_50'])
    n8_pmed_lo, n8_pmed_hi, _, _ = env(8.0, ['Param_med'])
    n8_sh_lo, n8_sh_hi, r8_sh_lo, r8_sh_hi = env(8.0, ['Param_lo', 'Param_hi'])
    n8_f16_lo, n8_f84_hi, r8_f16_lo, r8_f84_hi = env(8.0, ['Fig6_16', 'Fig6_84'])

    n6_pmed_lo, n6_pmed_hi, r6_pmed_lo, r6_pmed_hi = env(6.0, ['Param_med'])
    n6_med_lo, n6_med_hi, r6_med_lo, r6_med_hi = env(6.0, ['Fig6_50'])
    n6_sh_lo, n6_sh_hi, r6_sh_lo, r6_sh_hi = env(6.0, ['Param_lo', 'Param_hi'])
    n6_f16_lo, n6_f84_hi, r6_f16_lo, r6_f84_hi = env(6.0, ['Fig6_16', 'Fig6_84'])
    n6_lim_lo, n6_lim_hi, _, _ = env(6.0, ['Fig6_16', 'Fig6_84'], ['GS19', 'GSH20_all_lim', 'GSH20_morph'])
    n6_uni_lo, n6_uni_hi, r6_uni_lo, r6_uni_hi = env(6.0, ['Unity'])

    print("\n  SUMMARY ENVELOPES (4 scalings):")
    print(f"    M_* >= 10^8 (directly constrained):")
    print(f"      Zou+25 median (Fig6 / Param)     : n = [{n8_med_lo:.3e}, {n8_med_hi:.3e}] / [{n8_pmed_lo:.3e}, {n8_pmed_hi:.3e}] cMpc^-3")
    print(f"      + delta log M_*,1/2 (+0.2/-0.4)  : n = [{n8_sh_lo:.3e}, {n8_sh_hi:.3e}] cMpc^-3, rho = [{r8_sh_lo:.1f}, {r8_sh_hi:.1f}]")
    print(f"      + full Zou+25 16-84% posterior   : n = [{n8_f16_lo:.3e}, {n8_f84_hi:.3e}] cMpc^-3, rho = [{r8_f16_lo:.1f}, {r8_f84_hi:.1f}]")
    print(f"    M_* >= 10^6 (model extrapolation; 35.7-78.8% from M_* < 10^8):")
    print(f"      Zou+25 median (Fig6 / Param)     : n = [{n6_med_lo:.3e}, {n6_med_hi:.3e}] / [{n6_pmed_lo:.3e}, {n6_pmed_hi:.3e}] cMpc^-3")
    print(f"      + delta log M_*,1/2 (+0.2/-0.4)  : n = [{n6_sh_lo:.3e}, {n6_sh_hi:.3e}] cMpc^-3, rho = [{r6_sh_lo:.1f}, {r6_sh_hi:.1f}]")
    print(f"      + full Zou+25 16-84% posterior   : n = [{n6_f16_lo:.3e}, {n6_f84_hi:.3e}] cMpc^-3 (3 limit-aware: [{n6_lim_lo:.3e}, {n6_lim_hi:.3e}]), rho = [{r6_f16_lo:.1f}, {r6_f84_hi:.1f}]")
    print(f"      Unity occupation (Burke+25 upper): n = [{n6_uni_lo:.3e}, {n6_uni_hi:.3e}] cMpc^-3, rho = [{r6_uni_lo:.1f}, {r6_uni_hi:.1f}]")

    assert 0.0060 < n8_pmed_lo and n8_pmed_hi < 0.0115
    assert 0.0045 < n8_f16_lo and n8_f84_hi < 0.0160
    assert 0.0145 < n6_sh_lo and n6_sh_hi < 0.0400
    assert 0.0120 < n6_f16_lo and n6_f84_hi < 0.0600
    return results_p1, n_occ_summary, (n_dw_50, n_dw_16, n_dw_84)


# =============================================================================
# SHARED NR RECOIL (LZ13) & FINAL SPIN (HBR16) + COSMOLOGY HMF/EPS UTILITIES
# =============================================================================
def isco_EL(a):
    a_clip = np.clip(a, -0.99999, 0.99999)
    Z1 = 1.0 + (1.0 - a_clip**2)**(1.0/3.0) * ((1.0 + a_clip)**(1.0/3.0) + (1.0 - a_clip)**(1.0/3.0))
    Z2 = np.sqrt(3.0 * a_clip**2 + Z1**2)
    sgn = np.where(a_clip >= 0.0, 1.0, -1.0)
    r_isco = 3.0 + Z2 - sgn * np.sqrt(np.maximum((3.0 - Z1) * (3.0 + Z1 + 2.0 * Z2), 0.0))
    E_isco = np.sqrt(1.0 - 2.0 / (3.0 * r_isco))
    L_isco = (2.0 / (3.0 * np.sqrt(3.0))) * (1.0 + 2.0 * np.sqrt(3.0 * r_isco - 2.0))
    return E_isco, L_isco, r_isco


def final_spin_hbr16(q, a1_vec, a2_vec):
    """Hofmann, Barausse & Rezzolla (2016, arXiv:1605.01938) 6-coeff model + k00=-3.82115."""
    nu = q / (1.0 + q)**2
    k00, k01, k02 = -3.82115, -1.2019, -1.20764
    k10, k11, k12 = 3.79245, 1.18385, 4.90494
    xi = 0.41616
    a1_par, a2_par = a1_vec[..., 2], a2_vec[..., 2]
    a_tot_par = (a1_par + a2_par * q**2) / (1.0 + q)**2
    a_eff = a_tot_par + xi * nu * (a1_par + a2_par)
    E_isco, L_isco, _ = isco_EL(a_eff)
    ell = (L_isco - 2.0 * a_tot_par * (E_isco - 1.0)
           + (k00 + k01 * a_eff + k02 * a_eff**2) * nu
           + (k10 + k11 * a_eff + k12 * a_eff**2) * nu**2)
    a_tot_vec = (a1_vec + a2_vec * q[..., None]**2) / (1.0 + q[..., None])**2
    a_fin_vec = a_tot_vec.copy()
    a_fin_vec[..., 2] += ell * nu
    return np.minimum(np.linalg.norm(a_fin_vec, axis=-1), 0.998)


def radiated_mass_frac(q, a1_par, a2_par):
    """Barausse, Morozova & Rezzolla (2012) NR radiated energy fraction E_rad/M."""
    nu = q / (1.0 + q)**2
    a_tilde = (a1_par + q**2 * a2_par) / (1.0 + q)**2
    E_isco, _, _ = isco_EL(a_tilde)
    p0, p1 = 0.04827, 0.01707
    return np.clip((1.0 - E_isco) * nu + 4.0 * nu**2 * (4.0 * p0 + 16.0 * p1 * a_tilde * (a_tilde + 1.0) + E_isco - 1.0), 0.0, 0.12)


def recoil_lz13(q, a1_vec, a2_vec, rng):
    """Lousto & Zlochower (2013, arXiv:1211.7099) NR GW recoil velocity [km/s]."""
    eta = q / (1.0 + q)**2
    Vm = 1.2e4 * eta**2 * ((1.0 - q) / (1.0 + q)) * (1.0 - 0.93 * eta)
    a1_par, a2_par = a1_vec[..., 2], a2_vec[..., 2]
    a1_perp, a2_perp = a1_vec[..., :2], a2_vec[..., :2]
    V_perp = 6900.0 * (eta**2 / (1.0 + q)) * (a2_par - q * a1_par)
    Delta_perp = np.linalg.norm((q[..., None] * a2_perp - a1_perp) / (1.0 + q[..., None]), axis=-1)
    Delta_par = (q * a2_par - a1_par) / (1.0 + q)
    S_perp = np.linalg.norm((a1_perp + q[..., None]**2 * a2_perp) / (1.0 + q[..., None])**2, axis=-1)
    S_par = (a1_par + q**2 * a2_par) / (1.0 + q)**2
    phi1 = rng.uniform(0.0, 2.0 * np.pi, size=np.shape(q))
    phi2 = rng.uniform(0.0, 2.0 * np.pi, size=np.shape(q))
    V_par = 16.0 * eta**2 * (
        Delta_perp * (3677.76 + 2.0*2481.21*S_par + 4.0*1792.45*S_par**2 + 8.0*1506.52*S_par**3) * np.cos(phi1)
        + S_perp * Delta_par * (2.0*1140.0 + 4.0*2481.0*S_par) * np.cos(phi2)
    )
    xi = np.deg2rad(145.0)
    return np.sqrt((Vm + V_perp * np.cos(xi))**2 + (V_perp * np.sin(xi))**2 + V_par**2)


# =============================================================================
# PART II: EPS PROGENITOR-CONSUMPTION, RECOIL-RESEEDING FLOOR & WITHDRAWAL AUDIT
# =============================================================================
def _build_sigma_spline():
    omh2 = OM_M * H**2
    obh2 = OM_B * H**2
    fb = OM_B / OM_M
    theta27 = 2.7255 / 2.7
    s = 44.5 * np.log(9.83 / omh2) / np.sqrt(1.0 + 10.0 * obh2**0.75)
    alpha_gam = 1.0 - 0.328 * np.log(431.0 * omh2) * fb + 0.38 * np.log(22.3 * omh2) * fb**2

    k_grid = np.logspace(-5, 4.5, 4000)
    ln_k = np.log(k_grid)
    gam_eff = OM_M * H * (alpha_gam + (1.0 - alpha_gam) / (1.0 + (0.43 * k_grid * s)**4))
    q_eh = k_grid * theta27**2 / gam_eff
    L0 = np.log(2.0 * np.e + 1.8 * q_eh)
    C0 = 14.2 + 731.0 / (1.0 + 62.5 * q_eh)
    pk_raw = k_grid**N_S * (L0 / (L0 + C0 * q_eh**2))**2

    def s2_raw(R_mpc):
        x = k_grid * R_mpc
        w = np.where(x > 1e-3, 3.0 * (np.sin(x) - x * np.cos(x)) / np.where(x > 1e-3, x**3, 1.0),
                     1.0 - x**2 / 10.0 + x**4 / 280.0)
        return np.trapezoid(k_grid**3 * pk_raw * w**2 / (2.0 * np.pi**2), ln_k)

    pk_norm = SIGMA_8**2 / s2_raw(8.0 / H)
    lm_spl = np.linspace(4.5, 16.0, 450)
    r_spl = (3.0 * 10.0**lm_spl / (4.0 * np.pi * RHO_M_0))**(1.0/3.0)
    s2_spl = np.array([pk_norm * s2_raw(r) for r in r_spl])
    return interpolate.CubicSpline(lm_spl, np.log(s2_spl))


SPL_LNS2 = _build_sigma_spline()


def sigma2_of_M(M):
    return np.exp(SPL_LNS2(np.log10(M)))


def hmf_st(M, z):
    dc = delta_c(z)
    sig = np.sqrt(sigma2_of_M(M))
    nu = dc / sig
    f_st = 0.3222 * np.sqrt(2.0 * 0.707 / np.pi) * (1.0 + (0.707 * nu**2)**(-0.3)) * nu * np.exp(-0.5 * 0.707 * nu**2)
    return (RHO_M_0 / M) * f_st * 0.5 * np.abs(SPL_LNS2(np.log10(M), 1))


def n_hmf_above(M_min, z):
    lm = np.linspace(np.log10(M_min), 15.5, 500)
    return float(np.trapezoid(hmf_st(10.0**lm, z), lm))


def m_ach(z, T_vir=1e4, mu=1.22):
    return (1e8 / H) * (T_vir / 1.98e4)**1.5 * (mu / 0.6)**(-1.5) * OM_M**(-0.5) * ((1.0 + z) / 10.0)**(-1.5)


def n_prog_eps(M0, M_min, z_s, z_0=0.0):
    if M_min >= M0:
        return 0.0
    dw = delta_c(z_s) - delta_c(z_0)
    S0 = sigma2_of_M(M0)
    lm1 = np.linspace(np.log10(M_min), np.log10(M0) - 1e-4, 600)
    M1 = 10.0**lm1
    S1 = sigma2_of_M(M1)
    dS = np.maximum(S1 - S0, 1e-12)
    dS_dlm = np.abs(S1 * SPL_LNS2(lm1, 1))
    dN_dlm = (M0 / M1) * (dw / np.sqrt(2.0 * np.pi)) * dS**(-1.5) * np.exp(-0.5 * dw**2 / dS) * dS_dlm
    return float(np.trapezoid(dN_dlm, lm1))


def mstar_moster13(Mh, z=0.0):
    a = 1.0 / (1.0 + z)
    logM1 = 11.590 + 1.195 * (1.0 - a)
    N = 0.0351 - 0.0247 * (1.0 - a)
    beta = 1.376 - 0.826 * (1.0 - a)
    gamma = 0.608 + 0.329 * (1.0 - a)
    x = Mh / (10.0**logM1)
    return Mh * 2.0 * N / (x**(-beta) + x**gamma)


def mh_moster13(Mstar, z=0.0):
    return 10.0 ** optimize.brentq(lambda lmh: np.log10(mstar_moster13(10.0**lmh, z)) - np.log10(Mstar), 7.5, 15.5)


def v_esc_nfw(Mh, z):
    G_kpc = 4.30091e-6
    H_kpc = (H * 100.0) * Ez(z) * 1e-3
    rho_c = 3.0 * H_kpc**2 / (8.0 * np.pi * G_kpc)
    r_vir = (3.0 * Mh / (4.0 * np.pi * 200.0 * rho_c))**(1.0/3.0)
    v_vir = np.sqrt(G_kpc * Mh / r_vir)
    b = -0.101 + 0.026 * np.minimum(z, 3.8)
    a = 0.520 + (0.905 - 0.520) * np.exp(-0.617 * z**1.21)
    c = np.clip(10.0**(a + b * np.log10(Mh * H / 1e12)), 3.0, 30.0)
    f_c = np.log(1.0 + c) - c / (1.0 + c)
    return v_vir * np.sqrt(2.0 * c / f_c)


def build_recoil_cdf_table(spin_mode, n_mc=8000, seed=7):
    rng = np.random.default_rng(seed)
    q_grid = np.geomspace(0.03, 1.0, 20)
    v_grid = np.concatenate([[0.0], np.geomspace(10.0, 4000.0, 60)])
    cdf = np.zeros((len(q_grid), len(v_grid)))
    for i, qv in enumerate(q_grid):
        if spin_mode == 'no_recoil':
            cdf[i, :] = 1.0
            continue
        qa = np.full(n_mc, qv)
        if spin_mode == 'dry_iso':
            c1, c2 = rng.uniform(0.5, 0.9, n_mc), rng.uniform(0.5, 0.9, n_mc)
            th1, th2 = np.arccos(rng.uniform(-1.0, 1.0, n_mc)), np.arccos(rng.uniform(-1.0, 1.0, n_mc))
        elif spin_mode == 'mod_iso':
            c1, c2 = rng.uniform(0.2, 0.6, n_mc), rng.uniform(0.2, 0.6, n_mc)
            th1, th2 = np.arccos(rng.uniform(-1.0, 1.0, n_mc)), np.arccos(rng.uniform(-1.0, 1.0, n_mc))
        elif spin_mode == 'wet_aligned':
            c1, c2 = rng.uniform(0.5, 0.9, n_mc), rng.uniform(0.5, 0.9, n_mc)
            th1, th2 = rng.uniform(0.0, np.deg2rad(10.0), n_mc), rng.uniform(0.0, np.deg2rad(10.0), n_mc)
        ph1, ph2 = rng.uniform(0.0, 2.0*np.pi, n_mc), rng.uniform(0.0, 2.0*np.pi, n_mc)
        a1 = c1[:, None] * np.stack([np.sin(th1)*np.cos(ph1), np.sin(th1)*np.sin(ph1), np.cos(th1)], axis=-1)
        a2 = c2[:, None] * np.stack([np.sin(th2)*np.cos(ph2), np.sin(th2)*np.sin(ph2), np.cos(th2)], axis=-1)
        vk = recoil_lz13(qa, a1, a2, rng)
        cdf[i, :] = np.searchsorted(np.sort(vk), v_grid) / n_mc
    return interpolate.RegularGridInterpolator((np.log10(q_grid), v_grid), cdf, bounds_error=False, fill_value=None)


def fmbk10_merger_rate_dxi_dz(M, xi, z):
    """Fakhouri, Ma & Boylan-Kolchin (2010, arXiv:1001.2304) Eq. (1)."""
    return 0.0104 * (M / 1e12)**0.133 * xi**(-1.995) * np.exp((xi / 9.72e-3)**0.263) * (1.0 + z)**0.0993


def solve_bottom_up_master(M_min_seed, z_s, p_seed, rec_tables, spin_mode='dry_iso',
                           xi_sink_min=0.1, nuc_esc_frac=0.4, nz=60, nM=80):
    z_grid = np.linspace(z_s, 0.0, nz)
    logM_grid = np.linspace(np.log10(M_min_seed) - 0.5, 14.5, nM)
    M_grid = 10.0**logM_grid
    f_cen = np.where(M_grid >= M_min_seed, p_seed, 0.0)
    n_wdf = np.zeros(nM)
    n_wrec = np.zeros(nM)
    n_ej = np.zeros(nM)

    ln_xi = np.linspace(np.log(1e-3), 0.0, 40)
    xi_arr = np.exp(ln_xi)
    rec_interp = rec_tables[spin_mode]
    t0_gyr = cosmic_age_gyr(0.0)
    t_z_gyr = np.array([cosmic_age_gyr(z) for z in z_grid])

    for iz in range(nz - 1):
        z_hi, z_lo = z_grid[iz], z_grid[iz + 1]
        dz = z_hi - z_lo
        z_mid = 0.5 * (z_hi + z_lo)
        dt_yr = dz * dt_dz_yr(z_mid)
        t_rem_gyr = t0_gyr - 0.5 * (t_z_gyr[iz] + t_z_gyr[iz + 1])

        tau_dyn_gyr = 0.1 / (H0_SI * Ez(z_mid) * GYR_S)
        t_df_xi = 0.558 * ((1.0 / xi_arr)**1.3 / np.log(1.0 + 1.0 / xi_arr)) * tau_dyn_gyr
        S_sink_xi = ((t_df_xi <= t_rem_gyr) & (xi_arr >= xi_sink_min)).astype(float)

        C_z = 46.1 * (1e-12)**1.1 * (1.0 + 1.11 * z_mid) * Ez(z_mid)
        M_prev = (M_grid**(-0.1) + 0.1 * C_z * dt_yr)**(-10.0)
        M_mid = np.sqrt(M_grid * M_prev)
        lm_prev = np.log10(M_prev)

        fc_old = np.interp(lm_prev, logM_grid, f_cen, left=0.0, right=f_cen[-1])
        wdf_old = np.interp(lm_prev, logM_grid, n_wdf, left=0.0, right=n_wdf[-1])
        wrec_old = np.interp(lm_prev, logM_grid, n_wrec, left=0.0, right=n_wrec[-1])
        ej_old = np.interp(lm_prev, logM_grid, n_ej, left=0.0, right=n_ej[-1])

        lm_sat = np.log10(M_mid[:, None] * xi_arr[None, :])
        rate_dlnxi = xi_arr[None, :] * fmbk10_merger_rate_dxi_dz(M_mid[:, None], xi_arr[None, :], z_mid)
        fc_sat = np.interp(lm_sat, logM_grid, f_cen, left=0.0, right=f_cen[-1])
        wdf_sat = np.interp(lm_sat, logM_grid, n_wdf, left=0.0, right=n_wdf[-1])
        wrec_sat = np.interp(lm_sat, logM_grid, n_wrec, left=0.0, right=n_wrec[-1])

        q_bh_xi = np.clip(xi_arr**1.3, 0.03, 1.0)
        vesc_h = v_esc_nfw(M_mid, z_mid)
        vesc_n = nuc_esc_frac * vesc_h
        pts_h = np.stack([np.broadcast_to(np.log10(q_bh_xi)[None, :], (nM, len(xi_arr))),
                          np.broadcast_to(np.clip(vesc_h, 0.0, 4000.0)[:, None], (nM, len(xi_arr)))], axis=-1)
        pts_n = np.stack([np.broadcast_to(np.log10(q_bh_xi)[None, :], (nM, len(xi_arr))),
                          np.broadcast_to(np.clip(vesc_n, 0.0, 4000.0)[:, None], (nM, len(xi_arr)))], axis=-1)
        P_ret_halo = np.clip(rec_interp(pts_h), 0.0, 1.0)
        P_ret_nuc = np.clip(rec_interp(pts_n), 0.0, 1.0)
        P_wand_rec = np.maximum(P_ret_halo - P_ret_nuc, 0.0)
        P_ej_halo = np.maximum(1.0 - P_ret_halo, 0.0)

        S_mat = S_sink_xi[None, :]
        G_reseed = np.trapezoid(rate_dlnxi * S_mat * fc_sat, ln_xi, axis=1)
        G_evac = np.trapezoid(rate_dlnxi * S_mat * fc_sat * (1.0 - P_ret_nuc), ln_xi, axis=1)
        G_tot = G_reseed + G_evac
        f_eq = np.where(G_tot > 1e-12, G_reseed / np.maximum(G_tot, 1e-12), fc_old)
        f_cen = np.clip(f_eq + (fc_old - f_eq) * np.exp(-G_tot * dz), 0.0, 1.0)

        n_wdf = wdf_old + np.trapezoid(rate_dlnxi * ((1.0 - S_mat) * fc_sat + wdf_sat), ln_xi, axis=1) * dz
        n_wrec = wrec_old + np.trapezoid(rate_dlnxi * (S_mat * fc_old[:, None] * fc_sat * P_wand_rec + wrec_sat), ln_xi, axis=1) * dz
        n_ej = ej_old + np.trapezoid(rate_dlnxi * (S_mat * fc_old[:, None] * fc_sat * P_ej_halo), ln_xi, axis=1) * dz

    return logM_grid, f_cen, n_wdf, n_wrec, n_ej


def run_part2(n_occ_summary):
    print("\n" + "=" * 78)
    print("PART II: EPS PROGENITOR-CONSUMPTION, RECOIL-RESEEDING FLOOR & WITHDRAWAL AUDIT")
    print("=" * 78)

    eval_lm = np.array([7.0, 8.0, 8.5, 9.0, 9.5, 10.0, 10.5, 11.0])
    eval_mh = np.array([mh_moster13(10.0**lm) for lm in eval_lm])
    eval_lmh = np.log10(eval_mh)
    f_z25_p50 = f_occ_zou25_pct(eval_lm, '50')
    f_z25_p02 = f_occ_zou25_pct(eval_lm, '2.3')
    f_z25_par = f_occ_zou25_param(eval_lm)

    # 1. Pure-EPS (no-recoil, instant-sinking) lower bounds on p_seed and n_seed
    print("  [A] Pure-EPS Progenitor-Consumption Lower Bounds (Zero Recoil, Instant Sinking; vs Zou+25 Fig.6 50% & 2.3%):")
    n_occ_7_p50 = n_occ_summary[7.0][0]
    eps_bounds = {}
    for name, z_s, m_min in [
        ("PopIII minihalo (3.7e6, z=17)", 17.0, 3.7e6),
        ("ACH (z=15)",                    15.0, m_ach(15.0)),
        ("ACH (z=12)",                    12.0, m_ach(12.0)),
        ("ACH (z=10)",                    10.0, m_ach(10.0)),
        ("Rapid halo (9.3e7, z=15)",      15.0, 9.3e7),
    ]:
        nprogs = np.array([n_prog_eps(mh, m_min, z_s) for mh in eval_mh])
        idx = (eval_lm >= 8.0) & (eval_lm <= 10.5)
        res = optimize.minimize_scalar(
            lambda lp: float(np.sum(((1.0 - np.exp(-10.0**lp * nprogs[idx])) - f_z25_p50[idx])**2)),
            bounds=(-6.0, 0.0), method='bounded')
        p_best = 10.0**res.x
        # 2-sigma lower bound from Zou+25 Fig.6 2.3% curve at log M_* = 8.5 (0.190) and 9.5 (0.545)
        p_2sig = max(-np.log(1.0 - f_z25_p02[2]) / nprogs[2], -np.log(1.0 - f_z25_p02[4]) / nprogs[4])
        # Also conservative bin-2sig check (0.17 at 8.5, 0.52 at 9.5)
        p_2sig_cons = max(-np.log(1.0 - 0.17) / nprogs[2], -np.log(1.0 - 0.52) / nprogs[4])
        n_hmf = n_hmf_above(m_min, z_s)
        rms = np.sqrt(res.fun / np.sum(idx))
        c_merge = (p_best * n_hmf) / n_occ_7_p50
        eps_bounds[name] = (p_best, p_best * n_hmf, p_2sig, p_2sig * n_hmf, p_2sig_cons * n_hmf, rms, c_merge)
        print(f"    {name:30s}: p_best={100*p_best:5.2f}% (n_s={p_best*n_hmf:.3e}, RMS={rms:.3f}, C_mrg={c_merge:4.1f}x) "
              f"| 2sig: p>={100*p_2sig:5.2f}% (n_s>={p_2sig*n_hmf:.3e}; cons>={p_2sig_cons*n_hmf:.3e})")

    assert eps_bounds["ACH (z=10)"][5] < 0.030
    assert eps_bounds["ACH (z=10)"][3] / 1e-5 > 1.2e4
    assert eps_bounds["PopIII minihalo (3.7e6, z=17)"][2] > 4.5e-3

    # 2. Recoil-Reseeding Floor Theorem verification across xi_sink_min in {0.03, 0.10, 0.30}
    rec_tables = {m: build_recoil_cdf_table(m) for m in ['no_recoil', 'wet_aligned', 'mod_iso', 'dry_iso']}
    m_ach12 = m_ach(12.0)
    print("\n  [B] Recoil-Reseeding Floor Theorem Verification (p_seed=1.0, ACH z_s=12, across xi_sink_min & spin):")
    for xsm in [0.03, 0.10, 0.30]:
        print(f"    xi_sink_min = {xsm:.2f}:")
        for nef in [0.4, 1.0]:
            for sm in ['wet_aligned', 'mod_iso', 'dry_iso']:
                lg, fc, _, _, _ = solve_bottom_up_master(m_ach12, 12.0, 1.0, rec_tables, spin_mode=sm,
                                                         xi_sink_min=xsm, nuc_esc_frac=nef)
                fc_e = np.interp(eval_lmh[[0, 1, 2, 3, 5, 7]], lg, fc)
                if xsm == 0.10 or sm in ('wet_aligned', 'dry_iso'):
                    print(f"      nef={nef:.1f} {sm:11s}: f_cen(7,8,8.5,9,10,11) = {np.round(fc_e, 3)}")
                assert np.all(fc_e > 0.50)  # Theorem: f_cen >= 0.50 strictly for all xi_sink_min, nef, spin!
                if sm == 'dry_iso':
                    assert fc_e[-1] < 0.91  # Violates Zou+25 >93% (2sig) massive-galaxy bound everywhere

    # 3. Quantitative Withdrawal Diagnostic of Previous Mass-Blind 1D Merger-ODE Off-Nuclear Census
    print("\n  [C] Withdrawal Audit of Previous 1D Merger-ODE Off-Nuclear Census (ACH z_s=12):")
    n_hmf12 = n_hmf_above(m_ach12, 12.0)
    lmh_7 = np.log10(mh_moster13(1e7))
    lmh_int = np.linspace(lmh_7, 14.5, 400)
    hmf_z0 = hmf_st(10.0**lmh_int, 0.0)
    fit_idx = [1, 2, 3, 4, 5, 7]  # log M_* = 8, 8.5, 9, 9.5, 10, 11
    rms_all = []
    for nef in [0.4, 1.0]:
        for sm in ['no_recoil', 'wet_aligned', 'mod_iso', 'dry_iso']:
            if nef == 1.0 and sm == 'no_recoil':
                continue
            def loss(lp):
                lg, fc, _, _, _ = solve_bottom_up_master(m_ach12, 12.0, 10.0**lp, rec_tables, spin_mode=sm, nuc_esc_frac=nef)
                return float(np.sum((np.interp(eval_lmh[fit_idx], lg, fc) - f_z25_par[fit_idx])**2))
            res = optimize.minimize_scalar(loss, bounds=(-4.0, 0.0), method='bounded')
            p_opt = 10.0**res.x
            lg, fc, _, _, _ = solve_bottom_up_master(m_ach12, 12.0, p_opt, rec_tables, spin_mode=sm, nuc_esc_frac=nef)
            fc_at = np.interp(eval_lmh[fit_idx], lg, fc)
            rms = float(np.sqrt(np.mean((fc_at - f_z25_par[fit_idx])**2)))
            rms_all.append(rms)
            print(f"    Misfit audit (nef={nef:.1f} {sm:11s}): RMS={rms:.3f}, "
                  f"f_cen(8,10)=({fc_at[0]:.3f},{fc_at[4]:.3f}) vs Zou+25=({f_z25_par[1]:.3f},{f_z25_par[5]:.3f})")
    assert min(rms_all) > 0.09 and max(rms_all) > 0.21

    print("    Sensitivity of off-to-nuclear ratio to uncalibrated xi_sink_min (nef=0.4, wet_aligned):")
    ratios_xsm = {}
    for xsm in [0.01, 0.03, 0.10, 0.20, 0.30]:
        def loss_x(lp):
            lg, fc, _, _, _ = solve_bottom_up_master(m_ach12, 12.0, 10.0**lp, rec_tables, spin_mode='wet_aligned',
                                                     xi_sink_min=xsm, nuc_esc_frac=0.4)
            return float(np.sum((np.interp(eval_lmh[fit_idx], lg, fc) - f_z25_par[fit_idx])**2))
        res = optimize.minimize_scalar(loss_x, bounds=(-4.0, 0.0), method='bounded')
        p_opt = 10.0**res.x
        lg, fc, wdf, wrec, ej = solve_bottom_up_master(m_ach12, 12.0, p_opt, rec_tables, spin_mode='wet_aligned',
                                                       xi_sink_min=xsm, nuc_esc_frac=0.4)
        rms = float(np.sqrt(np.mean((np.interp(eval_lmh[fit_idx], lg, fc) - f_z25_par[fit_idx])**2)))
        n_cen_7 = float(np.trapezoid(hmf_z0 * np.interp(lmh_int, lg, fc), lmh_int))
        n_off_7 = float(np.trapezoid(hmf_z0 * (np.interp(lmh_int, lg, wdf) + np.interp(lmh_int, lg, wrec) + np.interp(lmh_int, lg, ej)), lmh_int))
        rat = n_off_7 / n_cen_7
        ratios_xsm[xsm] = rat
        print(f"      xi_sink_min={xsm:4.2f}: p_opt={p_opt:.4f} (n_s={p_opt*n_hmf12:.3e}), RMS={rms:.3f}, off/cen={rat:6.1f}x")
    assert ratios_xsm[0.03] < 6.5 and 14.0 < ratios_xsm[0.10] < 16.0 and ratios_xsm[0.30] > 130.0


# =============================================================================
# PART III: HIGH-Z JWST GROWTH, NUMBER CONSERVATION & CONDITIONAL SOLTAN ANALYSIS
# =============================================================================
def slim_disk_growth(mdot, eps_thin=0.1, mdot_c=1.0, t_edd=T_EDD_PURE_H_GYR):
    lam = mdot if mdot <= mdot_c else mdot_c * (1.0 + np.log(mdot / mdot_c))
    eps_eff = eps_thin * (lam / mdot)
    rate = ((1.0 - eps_eff) / eps_thin) * mdot / t_edd
    return lam, eps_eff, rate


def lbol_density_to_bhad(rho_L_erg_s_mpc3, eps=0.1):
    return rho_L_erg_s_mpc3 * 1e-7 * ((1.0 - eps) / (eps * C_SI**2)) * (YR_S / MSUN_SI)


def shen20_bhad(z, fit='A', eps=0.1):
    """Shen et al. (2020, arXiv:2001.02696) Table 4 Global Fits A & B bolometric QLF BHAD (43<=log Lbol<=48)."""
    zref = 2.0
    x = (1.0 + z) / (1.0 + zref)
    if fit == 'A':
        a0, a1, a2 = 0.8569, -0.2614, 0.0200
        b0, b1, b2 = 2.5375, -1.0425, 1.1201
        c0, c1, c2 = 13.0088, -0.5759, 0.4554
        d0, d1 = -3.5426, -0.3936
        g1 = a0 + a1 * (1.0 + z) + a2 * (2.0 * (1.0 + z)**2 - 1.0)
    else:
        a0, a1 = 0.3653, -0.6006
        b0, b1, b2 = 2.4709, -0.9963, 1.0716
        c0, c1, c2 = 12.9656, -0.5758, 0.4698
        d0, d1 = -3.6276, -0.3444
        g1 = a0 * x**a1
    g2 = 2.0 * b0 / (x**b1 + x**b2)
    logLstar_erg = 2.0 * c0 / (x**c1 + x**c2) + np.log10(LSUN_ERG_S)
    logphistar = d0 + d1 * (1.0 + z)
    if fit == 'A' and z > 7.0:
        g1 = g2
    logL = np.linspace(43.0, 48.0, 800)
    u = 10.0**(logL - logLstar_erg)
    phi = 10.0**logphistar / (u**g1 + u**g2)
    rho_L = float(np.trapezoid(10.0**logL * phi, logL))
    return lbol_density_to_bhad(rho_L, eps=eps)


def run_part3(results_p1):
    print("\n" + "=" * 78)
    print("PART III: HIGH-Z JWST GROWTH, NUMBER CONSERVATION & CONDITIONAL SOLTAN BOUNDS")
    print("=" * 78)

    # Kerr ISCO thin-disk efficiencies
    for a in [0.0, 0.7, 0.998]:
        E_i, _, r_i = isco_EL(a)
        eps_t = 1.0 - E_i
        print(f"  Kerr spin a={a:5.3f}: r_ISCO/M={r_i:.4f}, eps_thin={eps_t:.5f}, t_Salp(pure H)={T_EDD_PURE_H_GYR*eps_t/(1-eps_t)*1000:.2f} Myr")
    assert abs((1.0 - isco_EL(0.0)[0]) - (1.0 - np.sqrt(8.0/9.0))) < 1e-12
    assert abs(T_EDD_PURE_H_GYR - 0.45063) < 0.0005

    # [A] Extreme z=7-10.6 JWST anchors (z_form = 20 and sensitivity z_form = 30)
    t_z20 = cosmic_age_gyr(20.0)
    t_z30 = cosmic_age_gyr(30.0)
    t_salp_01 = T_EDD_PURE_H_GYR * 0.1 / 0.9
    anchors = [
        ("GN-z11 (Maiolino+24)",         10.60,  1.6e6),
        ("UHZ1 cons (Bogdan+24)",        10.07,  1.0e7),
        ("UHZ1 fid (Bogdan+24)",         10.07,  4.0e7),
        ("GHZ9 G=1.8 (Napolitano+25)",   10.145, 4.8e7),
        ("GHZ9 G=2.3 (Napolitano+25)",   10.145, 1.6e8),
        ("CAPERS-LRD-z9 fid (Taylor+26)", 9.288, 2.7e7),
        ("CAPERS-LRD-z9 0.1x (LRD sys)",  9.288, 2.7e6),
        ("QSO1a DYN (Juodzbalis+25/26)",  7.040, 5.0e7),
    ]
    print(f"\n  [A] Required <f_d*lam> & slim-disk mdot (z_form=20 [t={t_z20*1000:.1f} Myr], z_form=30 [t={t_z30*1000:.1f} Myr], eps_0=0.1):")
    for name, z_o, m_bh in anchors:
        dt20 = cosmic_age_gyr(z_o) - t_z20
        dt30 = cosmic_age_gyr(z_o) - t_z30
        lams20 = [float(np.log(m_bh / ms) * t_salp_01 / dt20) for ms in [1e2, 1e3, 1e4, 1e5]]
        lam30_100 = float(np.log(m_bh / 1e2) * t_salp_01 / dt30)
        mdot_100 = float(optimize.brentq(lambda m: slim_disk_growth(m, 0.1, 1.0)[2] * dt20 - np.log(m_bh / 1e2), 1e-4, 1e4))
        print(f"    {name:30s} (dt20={dt20*1000:5.1f} Myr): <f_d*lam>(10^2..5)={[round(v, 2) for v in lams20]} | z30(10^2)={lam30_100:.2f} | slim mdot={mdot_100:.2f}")
        if "QSO1a" in name or "0.1x" in name or "GHZ9" in name or "UHZ1" in name:
            assert lams20[0] > 1.0
            assert lam30_100 >= 1.0

    # [B] Taylor+2026 (2610.37564) Tables 2, 4, 5, 6 & Fei+2025 (2509.20452) Table 3 (with uncertainties)
    t26_z8 = [(6.75, 19.1, 9.6, 12.5), (7.25, 17.1, 7.1, 5.9), (7.75, 6.36, 3.19, 3.58), (8.25, 0.84, 1.25, 0.73)]
    t26_z5_all = [(6.25, 880.0, 447.0, 430.0), (6.75, 399.0, 101.0, 113.0), (7.25, 140.0, 34.1, 35.4),
                  (7.75, 37.8, 12.3, 14.6), (8.25, 6.20, 7.95, 4.04)]
    t26_z5_nonlrd = [(6.25, 871.0, 571.0, 382.0), (6.75, 336.0, 113.0, 97.0), (7.25, 87.1, 28.2, 31.4), (7.75, 15.8, 8.3, 10.3)]
    t26_z5_lrd = [(6.75, 62.8, 41.3, 38.8), (7.25, 53.0, 18.3, 21.8), (7.75, 21.9, 8.7, 11.5), (8.25, 2.20, 4.69, 1.84)]

    def integrate_bhmf_err(bins, dlogm=0.5, scale=1e-6, eta_m=1.0):
        corr = (10.0**(dlogm/2.0) - 10.0**(-dlogm/2.0)) / (dlogm * np.log(10.0))
        n = sum(p * scale * dlogm for _, p, _, _ in bins)
        n_ep = np.sqrt(sum((ep * scale * dlogm)**2 for _, _, ep, _ in bins))
        n_em = np.sqrt(sum((em * scale * dlogm)**2 for _, _, _, em in bins))
        rho = sum(p * scale * dlogm * (eta_m * 10.0**x) * corr for x, p, _, _ in bins)
        rho_ep = np.sqrt(sum((ep * scale * dlogm * (eta_m * 10.0**x) * corr)**2 for x, _, ep, _ in bins))
        rho_em = np.sqrt(sum((em * scale * dlogm * (eta_m * 10.0**x) * corr)**2 for x, _, _, em in bins))
        return n, n_ep, n_em, rho, rho_ep, rho_em

    n_z8, _, _, rho_z8, r8_p, r8_m = integrate_bhmf_err(t26_z8)
    n_z5_all, _, _, rho_z5_all, r5a_p, r5a_m = integrate_bhmf_err(t26_z5_all)
    n_z5_non, n5n_p, n5n_m, rho_z5_non, r5n_p, r5n_m = integrate_bhmf_err(t26_z5_nonlrd)
    _, _, _, rho_z5_lrd, r5l_p, r5l_m = integrate_bhmf_err(t26_z5_lrd)
    rho_z5_eta01 = rho_z5_non + 0.1 * rho_z5_lrd
    rho_z8_eta01 = 0.1 * rho_z8

    drho_eta1 = rho_z5_all - rho_z8
    drho_eta1_p = float(np.sqrt(r5a_p**2 + r8_m**2))
    drho_eta1_m = float(np.sqrt(r5a_m**2 + r8_p**2))
    drho_eta01 = rho_z5_eta01 - rho_z8_eta01
    drho_eta01_p = float(np.sqrt(r5n_p**2 + (0.1*r5l_p)**2 + (0.1*r8_m)**2))
    drho_eta01_m = float(np.sqrt(r5n_m**2 + (0.1*r5l_m)**2 + (0.1*r8_p)**2))

    # Fei+2025 Table 3 (4.5<z<7.0) with published statistical uncertainties
    f25_corr = [(5.50, 12.70, 6.73, 1.0), (6.25, 0.64, 0.29, 0.5), (6.75, 0.50, 0.25, 0.5), (7.25, 0.18, 0.11, 0.5)]
    f25_raw = [(5.50, 4.45, 2.36, 1.0), (6.25, 0.22, 0.10, 0.5), (6.75, 0.17, 0.09, 0.5), (7.25, 0.06, 0.04, 0.5)]
    n_fei_corr = sum(p * 1e-3 * d for _, p, _, d in f25_corr)
    n_fei_corr_err = float(np.sqrt(sum((e * 1e-3 * d)**2 for _, _, e, d in f25_corr)))
    n_fei_raw = sum(p * 1e-3 * d for _, p, _, d in f25_raw)
    n_fei_raw_err = float(np.sqrt(sum((e * 1e-3 * d)**2 for _, _, e, d in f25_raw)))

    # Part I z=0 n_nuc(M_BH >= 10^5) with Zou+25 Fig.6 50% and 16-84% uncertainty
    lim_sc = ['GS19', 'GSH20_all_lim', 'GSH20_morph']
    n_z0_ge5_med = [results_p1[(6.0, s, 'Fig6_50')][(5.0, 6.0)][0] + results_p1[(6.0, s, 'Fig6_50')][(6.0, 10.5)][0] for s in lim_sc]
    n_z0_ge5_1684 = [results_p1[(6.0, s, o)][(5.0, 6.0)][0] + results_p1[(6.0, s, o)][(6.0, 10.5)][0] for s in lim_sc for o in ('Fig6_16', 'Fig6_84')]
    n_z0_ge5_all4 = [results_p1[(6.0, s, o)][(5.0, 6.0)][0] + results_p1[(6.0, s, o)][(6.0, 10.5)][0]
                     for s in lim_sc + ['GSH20_all_nolim'] for o in ('Fig6_16', 'Fig6_84')]

    print(f"\n  [B] JWST Comoving Number-Conservation Bounds:")
    print(f"    Taylor+26 z~8 (all LRDs)   : n_act = {n_z8:.3e} cMpc^-3 (> {n_z8/1e-5:.2f}x LW-DCBH UL 1e-5), rho_act = {rho_z8:.1f} +{r8_p:.1f}/-{r8_m:.1f}")
    print(f"    Taylor+26 z~5 All / Non-LRD: n_act = {n_z5_all:.3e} / {n_z5_non:.3e} (+{n5n_p:.2e}/-{n5n_m:.2e}) cMpc^-3 (> {n_z5_non/1e-5:.1f}x LW-DCBH UL)")
    print(f"    Taylor+26 z~5 rho_act      : All = {rho_z5_all:.1f} +{r5a_p:.1f}/-{r5a_m:.1f}, Non-LRD = {rho_z5_non:.1f}, LRD = {rho_z5_lrd:.1f}, eta=0.1 -> {rho_z5_eta01:.1f}")
    print(f"    Fei+25 z~5.7 (10^5-10^7.5) : n_act = ({n_fei_corr*1e2:.3f} +/- {n_fei_corr_err*1e2:.3f})e-2 [raw: ({n_fei_raw*1e3:.2f} +/- {n_fei_raw_err*1e3:.2f})e-3] cMpc^-3")
    print(f"    z=0 n_nuc(>=10^5) [3 limit-aware]: median [{min(n_z0_ge5_med):.3e}, {max(n_z0_ge5_med):.3e}], "
          f"1sig [{min(n_z0_ge5_1684):.3e}, {max(n_z0_ge5_1684):.3e}] (all 4: [{min(n_z0_ge5_all4):.3e}, {max(n_z0_ge5_all4):.3e}])")
    print(f"    Fei+25 median / z=0 ratio  : 3 limit-aware median = {n_fei_corr/max(n_z0_ge5_med):.2f}-{n_fei_corr/min(n_z0_ge5_med):.2f} "
          f"(with Zou 1sig: {n_fei_corr/max(n_z0_ge5_1684):.2f}-{n_fei_corr/min(n_z0_ge5_1684):.2f})")
    assert n_z5_non / 1e-5 > 65.0

    # [C] Conditional z=8->5 Soltan Continuity Analysis with Measured BHAD(z) & Break-Even Ratios
    dt_85_yr = (cosmic_age_gyr(5.0) - cosmic_age_gyr(8.0)) * 1e9
    dt_mid_yr = (cosmic_age_gyr(4.75) - cosmic_age_gyr(8.25)) * 1e9
    bhad_z8_med, bhad_z8_lo, bhad_z8_hi = 4.8e-7, 2.2e-7, 10.6e-7  # Taylor+26 4.8 +5.8/-2.6 e-7

    print(f"\n  [C] Conditional z=8 -> z=5 Soltan Continuity Analysis (dt(8->5)={dt_85_yr/1e6:.1f} Myr; dt(8.25->4.75)={dt_mid_yr/1e6:.1f} Myr):")
    print(f"    Observed active growth: drho(eta=1.0) = {drho_eta1:.1f} +{drho_eta1_p:.1f}/-{drho_eta1_m:.1f}; "
          f"drho(eta=0.1) = {drho_eta01:.1f} +{drho_eta01_p:.1f}/-{drho_eta01_m:.1f} Msun/cMpc^3")

    def solve_R_eq(b8, drho, dt_yr):
        target = drho / (b8 * dt_yr)
        if target <= 1.0:
            return 1.0
        return float(optimize.brentq(lambda R: (R - 1.0) / np.log(R) - target, 1.0001, 1e6))

    print("    Break-even ratio R_eq = BHAD(5)/BHAD(8) where deficit vanishes (f_duty=1, eps_r=0.1):")
    for lbl, b8, dt_use in [
        ("Taylor+26 med (4.8e-7, z=8->5)",      bhad_z8_med, dt_85_yr),
        ("Taylor+26 +1sig (10.6e-7, z=8->5)",   bhad_z8_hi,  dt_85_yr),
        ("Taylor+26 -1sig (2.2e-7, z=8->5)",    bhad_z8_lo,  dt_85_yr),
        ("Taylor+26 sum (2.3e-7, z=8->5)",      2.3e-7,      dt_85_yr),
        ("Taylor+26 med (4.8e-7, z=8.25->4.75)", bhad_z8_med, dt_mid_yr),
    ]:
        r01 = solve_R_eq(b8, drho_eta01, dt_use)
        r10 = solve_R_eq(b8, drho_eta1, dt_use)
        print(f"      {lbl:38s}: R_eq(eta=0.1)={r01:5.1f} [BHAD(5)={b8*r01:.2e}] | R_eq(eta=1.0)={r10:5.1f} [BHAD(5)={b8*r10:.2e}]")
    r_eq_01_med = solve_R_eq(bhad_z8_med, drho_eta01, dt_85_yr)
    r_eq_10_med = solve_R_eq(bhad_z8_med, drho_eta1, dt_85_yr)
    # Full 1-sigma combined uncertainty on R_eq (varying both BHAD_8 and drho_act in opposite directions)
    r_eq_01_lo = solve_R_eq(bhad_z8_hi, drho_eta01 - drho_eta01_m, dt_85_yr)
    r_eq_01_hi = solve_R_eq(bhad_z8_lo, drho_eta01 + drho_eta01_p, dt_85_yr)
    r_eq_10_lo = solve_R_eq(bhad_z8_hi, drho_eta1 - drho_eta1_m, dt_85_yr)
    r_eq_10_hi = solve_R_eq(bhad_z8_lo, drho_eta1 + drho_eta1_p, dt_85_yr)
    print(f"      Joint 1sig R_eq envelope (z=8->5): eta=0.1 -> [{r_eq_01_lo:.1f}, {r_eq_01_hi:.1f}]; eta=1.0 -> [{r_eq_10_lo:.1f}, {r_eq_10_hi:.1f}]")
    assert 48.0 < r_eq_01_med < 53.0 and 76.0 < r_eq_10_med < 82.0

    # Published observational BHAD(z) integrations across z=8 -> 5 (all at eps_r = 0.1)
    print("\n    Published observational BHAD(z) integrations across z=8->5 (eps_r=0.1, f_duty=1):")
    zg85 = np.linspace(5.0, 8.0, 200)
    dtdz85 = np.array([dt_dz_yr(z) for z in zg85])
    zg010 = np.linspace(0.0, 10.0, 400)
    dtdz010 = np.array([dt_dz_yr(z) for z in zg010])
    for fit in ['A', 'B']:
        b85 = np.array([shen20_bhad(z, fit=fit) for z in zg85])
        drho_sh = float(np.trapezoid(b85 * dtdz85, zg85))
        rho0_sh = float(np.trapezoid(np.array([shen20_bhad(z, fit=fit) for z in zg010]) * dtdz010, zg010))
        print(f"      Shen+2020 Bolometric QLF Fit {fit}: BHAD(8)={b85[-1]:.2e}, BHAD(5)={b85[0]:.2e}, int_8^5={drho_sh:6.1f} Msun/cMpc^3 "
              f"[rho_BH(0)={rho0_sh:.2e}] | drho/int = {drho_eta01/drho_sh:.2f}x (eta=0.1) / {drho_eta1/drho_sh:.2f}x (eta=1)")
        assert 4.5e5 < rho0_sh < 6.0e5

    def exp_int(b8, b5):
        R = b5 / b8
        fac = 1.0 if abs(R - 1.0) < 1e-9 else (R - 1.0) / np.log(R)
        return b8 * dt_85_yr * fac, R

    # Measured anchor pairs (from Taylor+26, Pouliasis+24, Aird+15, Umeda+26, Yang+23)
    obs_pairs = [
        ("X-ray (Taylor+26 z~8 -> Pouliasis+24 z=5)",  4.8e-7, 1.8e-6, 1.1e-6, 2.8e-6),
        ("X-ray (Taylor+26 z~8 -> Aird+15 z=5)",       4.8e-7, 2.5e-6, 1.3e-6, 4.5e-6),
        ("BHE-LRDs (Umeda+26 z~8 -> z=5 extrap)",      1.09e-6, 6.4e-6, 4.5e-6, 9.1e-6),
        ("Obscured MIRI (Taylor+26 z~8 -> Yang+23 z=4-5)", 4.8e-7, 3.59e-5, 2.32e-5, 4.83e-5),
    ]
    for lbl, b8, b5, b5_lo, b5_hi in obs_pairs:
        val, R = exp_int(b8, b5)
        # Propagate 1sig of b5 (and for Umeda+26 also b8=0.75-1.58e-6)
        b8_lo_u = 0.75e-6 if "Umeda" in lbl else bhad_z8_lo
        b8_hi_u = 1.58e-6 if "Umeda" in lbl else bhad_z8_hi
        v_lo, _ = exp_int(b8_lo_u, b5_lo)
        v_hi, _ = exp_int(b8_hi_u, b5_hi)
        print(f"      {lbl:48s}: R={R:5.1f}, int={val:6.1f} [{v_lo:6.1f}, {v_hi:6.1f}] | "
              f"drho/int = {drho_eta01/val:.2f}x (eta=0.1) / {drho_eta1/val:.2f}x (eta=1)")

    # Conditional scenario grid (anchored to Taylor+26 median BHAD_8 = 4.8e-7)
    print("\n    Conditional scenario grid (anchored to Taylor+26 median BHAD_8 = 4.8e-7, eps_r=0.1, f_duty=1):")
    for R_bhad in [1.0, 5.0, 10.0, 20.0, r_eq_01_med, r_eq_10_med]:
        fac = 1.0 if R_bhad == 1.0 else (R_bhad - 1.0) / np.log(R_bhad)
        drho_acc = bhad_z8_med * dt_85_yr * fac
        rat_fid = drho_eta1 / drho_acc
        rat_01 = drho_eta01 / drho_acc
        eps_max_fid = 1.0 / (1.0 + 9.0 * rat_fid)
        eps_max_01 = 1.0 / (1.0 + 9.0 * rat_01)
        f_obsc_min_01 = max(0.0, 1.0 - 1.0 / rat_01)
        print(f"      R={R_bhad:5.1f} (BHAD5={bhad_z8_med*R_bhad:.2e}): int={drho_acc:6.1f} | "
              f"eta=1: {rat_fid:5.2f}x (eps_max={eps_max_fid:.3f}) | "
              f"eta=0.1: {rat_01:5.2f}x (eps_max={eps_max_01:.3f}, f_obsc_min={100*f_obsc_min_01:4.1f}%)")


# =============================================================================
# PART IV: MULTI-GENERATION HIERARCHICAL SURVIVAL & LVK WASTE-TO-SEED BOUND
# =============================================================================
def peters_F_clean(e0):
    """Singularity-free Peters (1964) eccentricity factor F(e0) via s = 1/sqrt(1-e^2)."""
    if e0 < 1e-6:
        return 19.0 / 48.0
    s_max = 1.0 / np.sqrt(1.0 - e0**2)
    def integrand(s):
        e2 = 1.0 - 1.0 / (s * s)
        return (e2**(5.0/19.0)) * ((1.0 + (121.0/304.0) * e2)**(1181.0/2299.0))
    val, _ = integrate.quad(integrand, 1.0, s_max, epsrel=1e-10)
    pref = (e0**(-12.0/19.0) * (1.0 - e0**2) * (1.0 + (121.0/304.0) * e0**2)**(-870.0/2299.0))**4
    return pref * val


E0_GRID = np.concatenate([[0.0], 1.0 - np.geomspace(1.0, 1e-6, 200)[1:]])
F_E0_GRID = np.array([peters_F_clean(e) for e in E0_GRID])

M26_Q = np.array([0.01, 0.02, 0.03, 0.06, 0.1, 0.2, 0.3, 0.6])
M26_A = np.array([0.33, 0.49, 0.67, 0.73, 0.79, 0.81, 0.78, 0.81])
M26_W = np.array([5400.0, 1200.0, 350.0, 140.0, 44.0, 26.0, 20.0, 21.0])
M26_N = np.array([6.8, 2.0, 1.2, 1.2, 1.1, 1.2, 1.4, 1.5])
M26_P = np.array([2.3, 3.7, 5.3, 5.6, 8.3, 7.9, 8.3, 5.8])


def martinez26_f_ej(m00_msun, q, v_inf_kms, n_pc3=1e6):
    lq = np.log10(np.clip(q, 0.01, 0.6))
    lq_arr = np.log10(M26_Q)
    A = float(np.interp(lq, lq_arr, M26_A))
    w = float(10.0**np.interp(lq, lq_arr, np.log10(M26_W)))
    n_h = float(np.interp(lq, lq_arr, M26_N))
    p_h = float(np.interp(lq, lq_arr, M26_P))
    delta_a = 0.14 * (1.0 - np.exp(-5.0 * q / (1.0 + q)))
    v_inf = v_inf_kms * 1e3
    m00 = m00_msun * MSUN_SI
    n_m3 = n_pc3 / PC_SI**3
    pref_t = (304.0 / (150.0 * np.pi)) * (v_inf**6 / (n_m3 * G_SI**3 * m00**3)) * (v_inf / C_SI)**5 * q / ((1.0 + q)**4 * (1.0 + 2.0*q))
    vt = np.geomspace(2.0, 500.0, 250)
    P_ej = A * (1.0 + (w / vt)**n_h)**(-p_h / n_h)
    P_cap = np.minimum(1.0, 5.36 * 2.61 * 15.0 * q**(2.0/7.0) * (1.0 + q)**(-4.0/7.0) * (vt * v_inf / C_SI)**(10.0/7.0))
    F_crit = pref_t * vt**10
    e_crit = np.interp(F_crit, F_E0_GRID[::-1], E0_GRID[::-1], left=1.0, right=0.0)
    P_insp = np.clip(1.0 - e_crit**2, 0.0, 1.0)
    jac = 2.0 / (vt * delta_a)
    h_ej = P_ej * (1.0 - P_cap) * jac
    h_tot = h_ej + (P_cap + P_insp) * jac
    H_cum = np.concatenate([[0.0], np.cumsum(0.5 * (h_tot[:-1] + h_tot[1:]) * np.diff(vt))])
    return float(np.trapezoid(h_ej * np.exp(-H_cum), vt))


def simulate_hierarchical_chain(v_esc, M0=50.0, M_target=1000.0, m_comp=30.0, chi_1g=0.1,
                                spin_align=False, include_dyn_ej=True, n_pc3=1e6, n_chains=30000, seed=42):
    rng = np.random.default_rng(seed)
    M = np.full(n_chains, float(M0))
    chi = np.full(n_chains, float(chi_1g))
    alive = np.ones(n_chains, dtype=bool)
    reached = np.zeros(n_chains, dtype=bool)
    n_mrg_100_400 = np.zeros(n_chains, dtype=int)
    ej_dyn, ej_gw = 0, 0
    v_inf_kms = max(2.0, v_esc / 3.0)

    step = 0
    while np.any(alive & (~reached)) and step < 600:
        step += 1
        idx = np.where(alive & (~reached))[0]
        M_act, chi_act = M[idx], chi[idx]
        mc = np.full(len(idx), float(m_comp))
        m1, m2 = np.maximum(M_act, mc), np.minimum(M_act, mc)
        q = m2 / m1

        if include_dyn_ej:
            if len(idx) > 10 and np.max(M_act) > 1.05 * np.min(M_act):
                ms_q = np.geomspace(np.min(M_act), np.max(M_act), 6)
                fe_q = np.array([martinez26_f_ej(ms, min(m_comp/ms, ms/m_comp), v_inf_kms, n_pc3) for ms in ms_q])
                p_dyn = np.interp(np.log(M_act), np.log(ms_q), fe_q)
            else:
                p_dyn = np.full(len(idx), martinez26_f_ej(float(np.median(M_act)), float(np.median(q)), v_inf_kms, n_pc3))
            lost = rng.random(len(idx)) < p_dyn
            ej_dyn += int(np.sum(lost))
            alive[idx[lost]] = False
            keep = ~lost
            if not np.any(keep):
                break
            idx, M_act, chi_act, mc, m1, m2, q = idx[keep], M_act[keep], chi_act[keep], mc[keep], m1[keep], m2[keep], q[keep]

        M_tot = m1 + m2
        n_mrg_100_400[idx[(M_tot >= 100.0) & (M_tot <= 400.0)]] += 1

        s1 = np.where(M_act >= mc, chi_act, chi_1g)
        s2 = np.where(M_act >= mc, chi_1g, chi_act)
        if spin_align:
            th1 = rng.uniform(0.0, np.deg2rad(10.0), len(idx))
            th2 = rng.uniform(0.0, np.deg2rad(10.0), len(idx))
        else:
            th1 = np.arccos(rng.uniform(-1.0, 1.0, len(idx)))
            th2 = np.arccos(rng.uniform(-1.0, 1.0, len(idx)))
        ph1, ph2 = rng.uniform(0.0, 2.0*np.pi, len(idx)), rng.uniform(0.0, 2.0*np.pi, len(idx))
        a1 = s1[:, None] * np.stack([np.sin(th1)*np.cos(ph1), np.sin(th1)*np.sin(ph1), np.cos(th1)], axis=-1)
        a2 = s2[:, None] * np.stack([np.sin(th2)*np.cos(ph2), np.sin(th2)*np.sin(ph2), np.cos(th2)], axis=-1)

        vk = recoil_lz13(q, a1, a2, rng)
        a_fin = final_spin_hbr16(q, a1, a2)
        M_new = M_tot * (1.0 - radiated_mass_frac(q, a1[:, 2], a2[:, 2]))

        gw_lost = vk > v_esc
        ej_gw += int(np.sum(gw_lost))
        alive[idx[gw_lost]] = False
        surv = ~gw_lost
        idx_s = idx[surv]
        M[idx_s] = M_new[surv]
        chi[idx_s] = a_fin[surv]
        reached[idx_s] = M[idx_s] >= M_target

    p_surv = float(np.mean(reached))
    mean_lvk = float(np.mean(n_mrg_100_400))
    return {
        'p_surv': p_surv,
        'n_surv': int(np.sum(reached)),
        'n_chains': int(n_chains),
        'mean_lvk': mean_lvk,
        'W': (mean_lvk / p_surv) if p_surv > 0 else np.inf,
        'dyn_ej': ej_dyn / n_chains,
        'gw_ej': ej_gw / n_chains,
    }


def run_part4(n_dw_tuple):
    n_dw_50, n_dw_16, n_dw_84 = n_dw_tuple
    print("\n" + "=" * 78)
    print("PART IV: HIERARCHICAL SURVIVAL CHAIN, LVK WASTE-TO-SEED & OMEGA CEN CLIFF")
    print("=" * 78)

    # Benchmark checks: HBR16 & LZ13 non-spinning peak recoil
    rng_chk = np.random.default_rng(1)
    a_q1_0 = float(final_spin_hbr16(np.array([1.0]), np.zeros((1, 3)), np.zeros((1, 3)))[0])
    v_ns_peak = float(recoil_lz13(np.array([0.36]), np.zeros((1, 3)), np.zeros((1, 3)), rng_chk)[0])
    print(f"  NR cross-checks: a_fin(q=1, a=0) = {a_q1_0:.5f} (exact: 0.68646); v_kick(q=0.36, a=0) = {v_ns_peak:.2f} km/s (~175 km/s)")
    assert abs(a_q1_0 - 0.68646) < 1e-4
    assert 174.0 < v_ns_peak < 177.0

    # 1. Multi-generation survival & Waste-to-Seed Ratio W_{100-400}(v_esc) with Zou+25 1sig dwarf uncertainty
    print(f"\n  [A] Multi-Generation Hierarchical Survival M0=50 -> 1000 Msun (m_c=30 Msun, chi_1g=0.1; "
          f"n_occ,dwarf={n_dw_50*1e9:.2e} [{n_dw_16*1e9:.2e}, {n_dw_84*1e9:.2e}] Gpc^-3):")
    dt_lowz_yr = 1.0e10  # 10 Gyr low-z window (z <= 1.8)
    r_gw190521 = 0.08    # LVK O3 arXiv:2105.15120 Gpc^-3 yr^-1
    r_ul_200_q05 = 0.20  # LVK O3 Table I (M=200, q=1/2, non-spinning) Gpc^-3 yr^-1
    W_map = {}
    for vesc in [62, 100, 150, 200, 300, 400, 600]:
        nc = 250000 if vesc in (150, 200) else 60000
        r = simulate_hierarchical_chain(vesc, M0=50.0, M_target=1000.0, m_comp=30.0, chi_1g=0.1,
                                        spin_align=False, include_dyn_ej=True, n_chains=nc, seed=42)
        W_map[vesc] = r
        r_pred = (n_dw_50 * 1e9 / dt_lowz_yr) * r['W'] if np.isfinite(r['W']) else np.inf
        r_lo = (n_dw_16 * 1e9 / dt_lowz_yr) * r['W'] if np.isfinite(r['W']) else np.inf
        r_hi = (n_dw_84 * 1e9 / dt_lowz_yr) * r['W'] if np.isfinite(r['W']) else np.inf
        f08 = (r_gw190521 / r_pred, r_gw190521 / r_hi, r_gw190521 / r_lo) if r_pred > 0 else (0.0, 0.0, 0.0)
        f20 = (r_ul_200_q05 / r_pred, r_ul_200_q05 / r_hi, r_ul_200_q05 / r_lo) if r_pred > 0 else (0.0, 0.0, 0.0)
        print(f"    v_esc={vesc:3d} km/s (N={nc:6d}, k={r['n_surv']:5d}): P_surv={r['p_surv']:.5f} | W={r['W']:7.1f} | "
              f"R_pred(f=1)={r_pred:6.3f} [{r_lo:6.3f},{r_hi:6.3f}] | "
              f"cap<0.08: {100*min(1,f08[0]):5.2f}% [{100*min(1,f08[1]):4.2f}-{100*min(1,f08[2]):4.2f}%] | "
              f"cap<0.20: {100*min(1,f20[0]):5.2f}% [{100*min(1,f20[1]):4.2f}-{100*min(1,f20[2]):4.2f}%]")

    # Sensitivity sweeps
    r_300_norec_dyn = simulate_hierarchical_chain(300, M0=50.0, M_target=1000.0, m_comp=30.0, chi_1g=0.1,
                                                  spin_align=False, include_dyn_ej=False, n_chains=60000, seed=42)
    r_200_align = simulate_hierarchical_chain(200, M0=50.0, M_target=1000.0, m_comp=30.0, chi_1g=0.1,
                                              spin_align=True, include_dyn_ej=True, n_chains=100000, seed=42)
    r_300_align = simulate_hierarchical_chain(300, M0=50.0, M_target=1000.0, m_comp=30.0, chi_1g=0.1,
                                              spin_align=True, include_dyn_ej=True, n_chains=60000, seed=42)
    print(f"    Cross-check v_esc=300 (GW recoil ONLY): P_surv={r_300_norec_dyn['p_surv']:.5f}, W={r_300_norec_dyn['W']:.1f}")
    print(f"    Cross-check gas-aligned (<10 deg): v_esc=200 P_surv={r_200_align['p_surv']:.5f} (k={r_200_align['n_surv']}); "
          f"v_esc=300 P_surv={r_300_align['p_surv']:.5f}, W={r_300_align['W']:.1f}")
    print("    Sensitivity across (m_c, chi_1g) at v_esc = 150 / 200 / 300 km/s:")
    for mc_s, c1_s in [(15.0, 0.1), (20.0, 0.1), (45.0, 0.1), (30.0, 0.0), (30.0, 0.2)]:
        r150 = simulate_hierarchical_chain(150, M0=50.0, M_target=1000.0, m_comp=mc_s, chi_1g=c1_s, n_chains=50000, seed=42)
        r200 = simulate_hierarchical_chain(200, M0=50.0, M_target=1000.0, m_comp=mc_s, chi_1g=c1_s, n_chains=100000, seed=42)
        r300 = simulate_hierarchical_chain(300, M0=50.0, M_target=1000.0, m_comp=mc_s, chi_1g=c1_s, n_chains=40000, seed=42)
        print(f"      m_c={mc_s:4.1f}, chi_1g={c1_s:.1f}: P(150)={r150['p_surv']:.5f}, "
              f"P(200)={r200['p_surv']:.5f} (W={r200['W']:6.1f}), P(300)={r300['p_surv']:.5f} (W={r300['W']:5.1f})")
        assert r150['p_surv'] < 1e-4
    assert W_map[150]['p_surv'] < 2e-5
    assert W_map[200]['W'] > 1000.0
    assert 60.0 < W_map[300]['W'] < 120.0

    # 2. GWTC-4 Core-Collapse IMBH GC Bound (Xia+2026 arXiv:2605.05563 + Greene+2020 Sec. 2.4.1)
    n_massive_gc_gpc3 = 3.1e9
    r_cc_ul = 0.077
    gamma_cc_max = r_cc_ul / n_massive_gc_gpc3
    print(f"\n  [B] GWTC-4 Core-Collapse IMBH GC Bound (Xia+26 R_CC < {r_cc_ul} Gpc^-3 yr^-1, n_massive_GC = {n_massive_gc_gpc3:.1e} Gpc^-3):")
    print(f"    f_form * Gamma_mrg,CC(z=0) < {gamma_cc_max:.2e} yr^-1 per massive GC (< {gamma_cc_max*1.38e10:.3f} mergers/Hubble time/cluster)")
    assert gamma_cc_max < 3.0e-11

    # 3. Universal Dimensionless Birth-Mass Cliff for Omega Centauri (Goold+2026)
    print("\n  [C] Omega Centauri (v_esc = 62 km/s, Goold+2026 M >= 1.66e4 Msun) Universal Birth-Mass Cliff:")
    for mc in [15.0, 20.0, 30.0]:
        ratios = [10.0, 13.33, 16.67]
        probs = []
        for rat in ratios:
            mb = rat * mc
            r = simulate_hierarchical_chain(62.0, M0=mb, M_target=5000.0, m_comp=mc, chi_1g=0.1,
                                            spin_align=False, include_dyn_ej=True, n_chains=5000, seed=77)
            probs.append(r['p_surv'])
        print(f"    m_c={mc:4.1f} Msun: P_surv at M_birth/m_c = (10.0, 13.3, 16.7) -> {[round(p, 4) for p in probs]}")
        assert probs[0] < 0.03 and probs[1] > 0.50 and probs[2] > 0.90


if __name__ == "__main__":
    results_p1, n_occ_summary, n_dw_tuple = run_part1()
    run_part2(n_occ_summary)
    run_part3(results_p1)
    run_part4(n_dw_tuple)
    elapsed = time.perf_counter() - T_START
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {elapsed:.1f} s.")
    print("=" * 78)
