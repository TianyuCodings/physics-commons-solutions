#!/usr/bin/env python3
"""
Standalone verification script for PC-7789 (PC-007789):
Present global rate of lava extrusion on Venus (Revised Submission).

Embeds all published parameters and tables directly from opened primary sources:
  - Garcia et al. (2026), arXiv:2603.18070 (Tables 1-5 & digitized EruptionEventPlot)
  - Sulcanese, Mitri & Mastrogiuseppe (2024), Nat. Astron. 8, 973-982 & Supp. Info (Tables 1-4, Figs. 1-2)
  - Bhiravarasu et al. (2026), Nat. Astron. 10, 485-488 (s41550-026-02832-7)
  - Sulcanese, Mitri & Mastrogiuseppe (2026), Nat. Astron. 10, 489-492 & Supp. Info (Table 1)
  - Campbell (1995), USGS Open-File Report 95-519 (Magellan Muhleman calibration & Tables 1A-1D)
  - Ruiz et al. (2026), Commun. Earth Environ. 7, 286 (global conductive heat loss from T_e)
  - Tian, Tackley & Lourenco (2023), arXiv:2302.10821 / Icarus 399, 115539 (Table 2)
  - Campbell & Campbell (2021), 52nd LPSC Abstract #2339 (Arecibo 1988-2017 Sif Mons comparison)
  - Campbell & Campbell (2022), Planet. Sci. J. 3, 55 (Arecibo 1988-2020 PDS map boundaries & Table 2)
  - Nolan, Carter & Rivera-Valentin (2026), Rev. Mod. Phys. 98, 011003, arXiv:2604.00332
  - Papale (2018), Sci. Rep. 8, 6838, PMC5931572 (Table 2, Smithsonian GVP MLE rates & alpha=1.95)
  - Herrick et al. (2026), Space Sci. Rev. 222, 95, PMC13862569 (Tables 1-3, Magellan & VenSAR parameters)
  - Wilson et al. (2024), Space Sci. Rev. 220, 31, PMC10997549 (resurfacing & outgassing compilation)

No network access, no external file reads, stdlib + numpy + scipy only.
"""

import math
import time
import numpy as np
from scipy import stats


def main():
    t0 = time.perf_counter()
    rng = np.random.default_rng(202607789)

    # =========================================================================
    # EMBEDDED PUBLISHED CONSTANTS & PRIMARY-SOURCE DATA
    # =========================================================================
    R_VENUS_KM = 6051.8                         # km (IAU standard; Garcia+26 uses 6052.8 km)
    A_VENUS_KM2 = 4.0 * math.pi * R_VENUS_KM**2 # 4.6023e8 km^2
    SEC_PER_YR = 3.15576e7                      # s/yr
    DAYS_PER_YR = 365.25
    RHO_BASALT_MIN = 2900.0                     # kg/m^3 (Ruiz+26 / basaltic crust)
    RHO_BASALT_NOM = 3000.0                     # kg/m^3 (magma reference density)
    C_MAN = 1265.0                              # J/(kg K) (Garcia+26 Table consttable)
    L_MELT = 320.0e3                            # J/kg     (Garcia+26 Table consttable)
    D_H2O = 0.01                                # H2O partition coeff (Garcia+26 consttable)
    KAPPA_LITH = 1.0e-6                         # m^2/s    (Ruiz+26 & Garcia+26)

    # Papale (2018, Sci. Rep. 8:6838, PMC5931572) Table 2: MLE Poisson rates lambda (day^-1)
    PAPALE_LAM_DAY = np.array([
        0.16401e-1,  # VEI 0 (< 1e-5 km^3)
        0.38609e-1,  # VEI 1 (1e-5 - 1e-3 km^3)
        0.41752e-1,  # VEI 2 (1e-3 - 1e-2 km^3)
        0.12473e-1,  # VEI 3 (1e-2 - 1e-1 km^3)
        0.14904e-2,  # VEI 4 (1e-1 - 1e0  km^3)
        0.20026e-3,  # VEI 5 (1e0  - 1e1  km^3)
        0.38165e-4,  # VEI 6 (1e1  - 1e2  km^3)
        0.97473e-6,  # VEI 7 (1e2  - 1e3  km^3)
        0.35126e-7,  # VEI 8 (1e3  - 1e4  km^3)
    ], dtype=float)
    PAPALE_VEI_EDGES_KM3 = np.array([1e-6, 1e-5, 1e-3, 1e-2, 1e-1, 1.0, 10.0, 100.0, 1000.0, 1e4])
    ALPHA_PAPALE = 1.95

    # Sulcanese, Mitri & Mastrogiuseppe (2024, Nat. Astron. 8, 973-982 & Supp. Info)
    A_SIF_KM2 = 30.0
    A_NIOBE_KM2 = 45.0
    H_MIN_KM = 0.003     # 3 m
    H_MAX_KM = 0.020     # 20 m
    N_VANZELST_ALL = 42.0
    N_VANZELST_INTRA = 12.0
    N_BYRNE_K = 120.0
    F_AREA_MGN_C1C3 = 0.16
    DT_MGN_C1C3_YR = 16.0 / 12.0
    E_MGN = F_AREA_MGN_C1C3 * DT_MGN_C1C3_YR  # 0.21333 planet-yr

    # Garcia et al. (2026, arXiv:2603.18070) digitized EruptionEventPlot histograms
    # Verified against Table 5 (tab:finalvaluestats): N=808 runs, min=0.00060, max=6.89, mean=1.67, stdev=1.32 km^3/yr
    edges_I = 0.0130 * 10.0 ** (0.25 * np.arange(11))
    h_I = [0.003, 0.002, 0.005, 0.005, 0.010, 0.030, 0.081, 0.200, 0.389, 0.275]
    edges_II = np.geomspace(0.00060, 0.0320, 6)
    h_II = [0.029, 0.268, 0.437, 0.233, 0.033]
    edges_III = np.geomspace(0.93, 6.89, 11)
    h_III = [0.015, 0.000, 0.015, 0.000, 0.042, 0.085, 0.206, 0.398, 0.124, 0.124]
    bins_II_III = [(0.00187, 0.00237, 4.0 / 7.0), (0.00237, 0.00330, 2.0 / 7.0), (0.00360, 0.00460, 1.0 / 7.0)]
    bins_IV = [(2.42, 2.93, 0.25), (3.06, 3.42, 0.25), (3.45, 4.18, 0.50)]

    GARCIA_TYPES = {
        "Type I":      {"prior": 575.0 / 808.0, "bins": [(edges_I[i], edges_I[i + 1], h_I[i]) for i in range(10)]},
        "Type II":     {"prior": 144.0 / 808.0, "bins": [(edges_II[i], edges_II[i + 1], h_II[i]) for i in range(5)]},
        "Type III":    {"prior": 78.0 / 808.0,  "bins": [(edges_III[i], edges_III[i + 1], h_III[i]) for i in range(10) if h_III[i] > 0]},
        "Type II+III": {"prior": 7.0 / 808.0,   "bins": bins_II_III},
        "Type IV":     {"prior": 4.0 / 808.0,   "bins": bins_IV},
    }

    # Tian, Tackley & Lourenco (2023, arXiv:2302.10821) Table 2:
    # (name, eps_erupt, age_Myr, crust_km, erupt_km_per_Gyr, cond_heat_mW_m2, fits_age_150_1000)
    TIAN_MODELS = [
        ("E20P03Pl",   0.20, 285, 36.7,   3.46, 44.37, True),
        ("E20P03Ol",   0.20, 510, 69.7,   5.22, 26.60, True),
        ("E20P03Pl_D", 0.20,  25, 85.3, 331.46, 90.59, False),
        ("E20P03Ol_D", 0.20,  45,110.4, 316.90, 17.48, False),
        ("E20P00Pl",   0.20, 194, 42.8,  11.62, 37.73, True),
        ("E20P50Pl",   0.20, 220, 35.3, 134.42, 48.00, True),   # pre-overturn snapshot at 4.39 Gyr
        ("E20P00Ol",   0.20, 576, 74.9,   3.38, 35.72, True),
        ("E20P50Ol",   0.20, 263, 76.7,   2.05, 30.32, True),
        ("E40P03Pl",   0.40,  87, 34.2,  36.20, 47.98, False),
        ("E80P03Pl",   0.80,  70, 18.9,  43.26, 51.63, False),
        ("E100P03Pl",  1.00,  36, 16.2, 109.34, 61.19, False),
        ("E40P03Ol",   0.40, 248, 70.1,   9.14, 31.18, True),
        ("E80P03Ol",   0.80,  65, 50.3, 191.48, 36.62, False),
        ("E100P03Ol",  1.00,  27, 41.9, 472.26, 48.16, False),
    ]

    # =========================================================================
    # HELPER FUNCTIONS (TRUNCATED PARETO & RADAR SCATTERING)
    # =========================================================================
    def pareto_bin_mean(a, b, alpha):
        if abs(alpha - 2.0) < 1e-9:
            num = math.log(b / a)
        else:
            num = (b**(2.0 - alpha) - a**(2.0 - alpha)) / (2.0 - alpha)
        den = (a**(1.0 - alpha) - b**(1.0 - alpha)) / (alpha - 1.0)
        return num / den

    def pareto_moments(alpha, vmin, vmax):
        c = (alpha - 1.0) / (vmin**(1.0 - alpha) - vmax**(1.0 - alpha))
        if abs(alpha - 2.0) < 1e-9:
            ev = c * math.log(vmax / vmin)
        else:
            ev = c * (vmax**(2.0 - alpha) - vmin**(2.0 - alpha)) / (2.0 - alpha)
        if abs(alpha - 3.0) < 1e-9:
            ev2 = c * math.log(vmax / vmin)
        else:
            ev2 = c * (vmax**(3.0 - alpha) - vmin**(3.0 - alpha)) / (3.0 - alpha)
        return ev, ev2

    def pareto_S_B(alpha, vmin, vmax, vdet):
        if vdet <= vmin:
            return 1.0, 1.0
        if vdet >= vmax:
            return 0.0, 0.0
        S = (vdet**(1.0 - alpha) - vmax**(1.0 - alpha)) / (vmin**(1.0 - alpha) - vmax**(1.0 - alpha))
        if abs(alpha - 2.0) < 1e-9:
            B = math.log(vmax / vdet) / math.log(vmax / vmin)
        else:
            B = (vmax**(2.0 - alpha) - vdet**(2.0 - alpha)) / (vmax**(2.0 - alpha) - vmin**(2.0 - alpha))
        return S, B

    def sample_trunc_pareto(alpha, vmin, vmax, size):
        u = rng.uniform(0.0, 1.0, size=size)
        a1 = 1.0 - alpha
        return (vmin**a1 + u * (vmax**a1 - vmin**a1)) ** (1.0 / a1)

    def sample_garcia_type(bins, n):
        ws = np.array([b[2] for b in bins], dtype=float)
        ws /= ws.sum()
        idx = rng.choice(len(bins), size=n, p=ws)
        out = np.empty(n)
        for k, (a, b, _) in enumerate(bins):
            m = (idx == k)
            out[m] = 10.0 ** rng.uniform(math.log10(a), math.log10(b), size=int(m.sum()))
        return out

    def summarize_loggrid(R_grid, weights):
        """Trapezoidal integration in ln(R) with linear interpolation for quantiles and survival probs."""
        lnR = np.log(R_grid)
        w = np.asarray(weights, dtype=float)
        seg = 0.5 * (w[:-1] + w[1:]) * np.diff(lnR)
        cdf = np.empty_like(R_grid)
        cdf[0] = 0.0
        cdf[1:] = np.cumsum(seg)
        cdf /= cdf[-1]
        q025 = float(np.exp(np.interp(0.025, cdf, lnR)))
        q50  = float(np.exp(np.interp(0.500, cdf, lnR)))
        q95  = float(np.exp(np.interp(0.950, cdf, lnR)))
        q975 = float(np.exp(np.interp(0.975, cdf, lnR)))
        p378 = float(max(0.0, 1.0 - np.interp(math.log(3.78), lnR, cdf)))
        p252 = float(max(0.0, 1.0 - np.interp(math.log(25.2), lnR, cdf)))
        return q025, q50, q95, q975, p378, p252

    # =========================================================================
    # SECTION 1: SULCANESE+2024 AUDIT & MAGELLAN EXPOSURE-BASED INVERSION
    # =========================================================================
    print("=========================================================================")
    print("1. AUDIT OF SULCANESE+2024 RECIPE & DIRECT MAGELLAN EXPOSURE INVERSION")
    print("=========================================================================")
    V_sif_min, V_sif_max = A_SIF_KM2 * H_MIN_KM, A_SIF_KM2 * H_MAX_KM
    V_niobe_min, V_niobe_max = A_NIOBE_KM2 * H_MIN_KM, A_NIOBE_KM2 * H_MAX_KM
    sulc_min_lo, sulc_min_hi = N_VANZELST_ALL * V_sif_min, N_VANZELST_ALL * V_niobe_min
    sulc_max_lo, sulc_max_hi = N_VANZELST_ALL * V_sif_max, N_VANZELST_ALL * V_niobe_max

    assert abs(sulc_min_lo - 3.78) < 1e-12
    assert abs(sulc_min_hi - 5.67) < 1e-12
    assert abs(sulc_max_lo - 25.20) < 1e-12
    assert abs(sulc_max_hi - 37.80) < 1e-12
    print("Sulcanese+2024 arithmetic decomposition (42/yr x single-event V_obs):")
    print(f"  Sif Mons  (30 km^2, h=3-20 m): V = [{V_sif_min:.3f}, {V_sif_max:.3f}] km^3 -> [{sulc_min_lo:.2f}, {sulc_max_lo:.1f}] km^3/yr")
    print(f"  Niobe Pl. (45 km^2, h=3-20 m): V = [{V_niobe_min:.3f}, {V_niobe_max:.3f}] km^3 -> [{sulc_min_hi:.2f}, {sulc_max_hi:.1f}] km^3/yr")

    # Conditional internal-consistency check against Papale (2018) Smithsonian GVP catalog
    lam_yr = PAPALE_LAM_DAY * DAYS_PER_YR
    lam_gvp_tot = float(lam_yr.sum())
    frac_012 = float(lam_yr[:3].sum() / lam_gvp_tot)
    frac_3 = float(lam_yr[3] / lam_gvp_tot)
    frac_ge4 = float(lam_yr[4:].sum() / lam_gvp_tot)
    assert abs(lam_gvp_tot - 40.530) < 0.01
    assert abs(frac_012 - 0.8720) < 0.001
    assert abs(frac_ge4 - 0.01559) < 0.0001
    print("\nConditional internal-consistency check (if Venus had Earth-like GVP size distribution, Papale 2018):")
    print(f"  GVP total rate = {lam_gvp_tot:.3f} yr^-1 | VEI 0-2 (<0.01 km^3): {100*frac_012:.2f}% | VEI 3: {100*frac_3:.2f}% | VEI >=4 (>=0.1 km^3): {100*frac_ge4:.3f}%")

    bin_means = np.array([pareto_bin_mean(PAPALE_VEI_EDGES_KM3[i], PAPALE_VEI_EDGES_KM3[i + 1], ALPHA_PAPALE) for i in range(9)])
    gvp_fluxes_42 = {}
    for vmax_idx in [5, 6, 7, 8]:
        flux_gvp = float(np.sum(lam_yr[:vmax_idx + 1] * bin_means[:vmax_idx + 1]))
        flux_42 = flux_gvp * (N_VANZELST_ALL / lam_gvp_tot)
        ev_gvp = flux_gvp / float(lam_yr[:vmax_idx + 1].sum())
        vmax_val = PAPALE_VEI_EDGES_KM3[vmax_idx + 1]
        gvp_fluxes_42[vmax_val] = flux_42
        print(f"  VEI <= {vmax_idx} (Vmax={vmax_val:6.0f} km^3): Earth GVP flux={flux_gvp:.3f}, 42/yr-scaled={flux_42:.3f} km^3/yr, E[V]={ev_gvp:.4f} km^3")
    assert abs(gvp_fluxes_42[10.0] - 0.511) < 0.002
    assert abs(gvp_fluxes_42[1e4] - 1.019) < 0.002

    # Algebraic Malmquist selection-bias identity check: B_sel = E[V | V>=Vdet] / E[V] == B_det / S
    for alpha_t, vmax_t, vdet_t in [(1.95, 100.0, 0.09), (1.70, 100.0, 0.09), (1.60, 1000.0, 0.09)]:
        ev_all, _ = pareto_moments(alpha_t, 1e-4, vmax_t)
        ev_tail, _ = pareto_moments(alpha_t, vdet_t, vmax_t)
        S_t, B_t = pareto_S_B(alpha_t, 1e-4, vmax_t, vdet_t)
        assert abs((ev_tail / ev_all) - (B_t / S_t)) < 1e-10
        print(f"  Algebraic Malmquist identity (alpha={alpha_t}, Vmax={vmax_t:g}, Vdet={vdet_t}): B_sel = B_det/S = {B_t/S_t:.1f}x (S={S_t:.4f}, B_det={B_t:.3f})")

    # Internal consistency with Magellan C1-C3 exposure E_MGN = 0.2133 planet-yr
    f_in_vei3 = (0.09**(1.0 - ALPHA_PAPALE) - 0.10**(1.0 - ALPHA_PAPALE)) / (0.01**(1.0 - ALPHA_PAPALE) - 0.10**(1.0 - ALPHA_PAPALE))
    S_gvp_009 = float((lam_yr[4:].sum() + f_in_vei3 * lam_yr[3]) / lam_gvp_tot)
    print(f"\nExpected detections inside E_Mgn = {E_MGN:.4f} planet-yr under Earth-GVP S(V>=0.09) = {S_gvp_009:.4f}:")
    for lam_tot, lbl in [(N_VANZELST_ALL, "van Zelst all (42/yr)"),
                         (N_VANZELST_INTRA, "van Zelst intraplate (12/yr)"),
                         (N_BYRNE_K, "Byrne & Krishnamoorthy (120/yr)")]:
        mu = E_MGN * lam_tot * S_gvp_009
        p_ge2 = 1.0 - stats.poisson.cdf(1, mu)
        print(f"  {lbl:32s}: mu_exp = {mu:.4f} events, P(K>=2) = {100.0*p_ge2:.3f}%")

    # Direct Magellan exposure-based inversion (no Earth frequency assumed)
    print("\nDirect Magellan exposure-based Poisson inversion (k events in E_Mgn = 0.2133 planet-yr):")
    for k in [0, 1, 2]:
        lo = 0.0 if k == 0 else 0.5 * stats.chi2.ppf(0.025, 2 * k) / E_MGN
        hi = 0.5 * stats.chi2.ppf(0.975, 2 * (k + 1)) / E_MGN
        ul95 = 0.5 * stats.chi2.ppf(0.95, 2 * (k + 1)) / E_MGN
        print(f"  k={k}: lambda_det MLE = {k/E_MGN:5.2f}/yr, 95% Garwood CI = [{lo:5.2f}, {hi:5.2f}]/yr, 95% 1-sided UL = {ul95:5.2f}/yr")
    flux_obs_3m = (V_sif_min + V_niobe_min) / E_MGN
    flux_obs_20m = (V_sif_max + V_niobe_max) / E_MGN
    assert abs(flux_obs_3m - 1.0546875) < 1e-6
    assert abs(flux_obs_20m - 7.03125) < 1e-6
    _, B_195 = pareto_S_B(1.95, 1e-4, 100.0, 0.09)
    _, B_170 = pareto_S_B(1.70, 1e-4, 100.0, 0.09)
    print(f"  Direct detected flux (k=2, V>=0.09 km^3 only): h=3 m -> {flux_obs_3m:.2f} km^3/yr; h=20 m -> {flux_obs_20m:.2f} km^3/yr")
    print(f"  Sub-threshold bias-corrected direct flux (divided by B_det):")
    print(f"    alpha=1.95, Vmax=100 (B_det={B_195:.3f}): [{flux_obs_3m/B_195:.2f}, {flux_obs_20m/B_195:.2f}] km^3/yr")
    print(f"    alpha=1.70, Vmax=100 (B_det={B_170:.3f}): [{flux_obs_3m/B_170:.2f}, {flux_obs_20m/B_170:.2f}] km^3/yr")
    print(f"  Ratio of Sulcanese rate (42/yr) to direct exposure rate (9.38/yr) = {N_VANZELST_ALL/(2.0/E_MGN):.2f}x")

    # =========================================================================
    # SECTION 2: MUHLEMAN & HAGFORS VIEWING-GEOMETRY ARTIFACT ANALYSIS
    # Calibrated to published angles in Sulcanese+2024 Supp. Tables 1-4 & Campbell 1995
    # =========================================================================
    print("\n=========================================================================")
    print("2. RADAR VIEWING-GEOMETRY ARTIFACTS (PUBLISHED SULCANESE+2024/2026 ANGLES)")
    print("=========================================================================")
    ALPHA_M_ALT  = 0.0188   # Alternative multiplicative prefactor (arbitrary scaling check)
    ALPHA_M_PROC = 0.0118   # Magellan processor value (Campbell 1995 Eq. 1)
    K2_NOM = 0.111          # Nominal Magellan Muhleman roughness parameter

    def sigma_M(th_deg, K2=K2_NOM, alpha=ALPHA_M_PROC):
        th = np.deg2rad(th_deg)
        return alpha * np.cos(th) / (np.sin(th) + K2 * np.cos(th)) ** 3

    def sigma_H_pure(th_deg, C):
        th = np.deg2rad(th_deg)
        return (np.cos(th)**4 + C * np.sin(th)**2) ** (-1.5)

    def sigma_H_diff(th_deg, C_hag, rho0=0.12, A_diff=0.015):
        th = math.radians(th_deg)
        return 0.5 * rho0 * C_hag * (math.cos(th)**4 + C_hag * math.sin(th)**2)**(-1.5) + A_diff * math.cos(th)**1.5

    # Algebraic cancellation of any multiplicative prefactor alpha (e.g. 0.0118 vs 0.0188) in inter-cycle ratios
    r_alt = sigma_M(30.6, K2_NOM, ALPHA_M_ALT) / sigma_M(44.8, K2_NOM, ALPHA_M_ALT)
    r_proc = sigma_M(30.6, K2_NOM, ALPHA_M_PROC) / sigma_M(44.8, K2_NOM, ALPHA_M_PROC)
    assert abs(r_alt - r_proc) < 1e-15
    # Check inadvertent +0.5 deg processing shift documented in Campbell (1995, Eq. 1):
    # Norm ratio shifts by (d_shift05 - d_noshift) < 0; normalized image ratio (which divides by norm) shifts by -(d_shift05 - d_noshift) > 0.
    d_noshift_sif = 10.0 * math.log10(sigma_M(30.6, K2_NOM) / sigma_M(44.8, K2_NOM))
    d_shift05_sif = 10.0 * math.log10(sigma_M(31.1, K2_NOM) / sigma_M(45.3, K2_NOM))
    d_noshift_nio = 10.0 * math.log10(sigma_M(25.3, K2_NOM) / sigma_M(44.8, K2_NOM))
    d_shift05_nio = 10.0 * math.log10(sigma_M(25.8, K2_NOM) / sigma_M(45.3, K2_NOM))
    print(f"Processor alpha cancellation: |r_alt - r_proc| = {abs(r_alt-r_proc):.2e}")
    print(f"Campbell (1995) +0.5 deg shift on C3/C1 Muhleman norm ratio: Sif {d_shift05_sif-d_noshift_sif:+.3f} dB, Niobe {d_shift05_nio-d_noshift_nio:+.3f} dB (normalized image shift: +{d_noshift_sif-d_shift05_sif:.3f} / +{d_noshift_nio-d_shift05_nio:.3f} dB)")

    # Verify reproduction of all 60 entries in Sulcanese+2024 Supp. Tables 1-4 (Muhleman & Hagfors):
    # s=0 deg: Sif 44.8->30.6, Niobe C1-C3 44.8->25.3, Niobe |C3-C2| 25.3 vs 24.9;
    # s=5 deg: Sif W-facing 39.8->25.6, Niobe E-facing C1-C3 49.8->30.3 and |C3-C2| 30.3 vs 19.9 deg
    # (Supp. Tables 1-4 list positive |C3-C2| magnitudes).
    supp_t1_published = {0.001: (5.1, 7.5, 0.2), 0.006: (5.0, 7.5, 0.2), 0.032: (4.8, 7.1, 0.2), 0.178: (3.8, 5.5, 0.1), 1.0: (1.2, 1.8, 0.0)}
    supp_t3_published = {0.001: (5.8, 6.7, 5.5), 0.006: (5.7, 6.6, 5.4), 0.032: (5.5, 6.3, 5.1), 0.178: (4.2, 5.0, 3.7), 1.0: (1.4, 1.6, 1.2)}
    supp_t2_published = {10: (3.3, 4.9, 0.1), 50: (4.0, 6.1, 0.2), 200: (4.2, 6.4, 0.2), 400: (4.2, 6.5, 0.2), 1000: (4.2, 6.5, 0.2)}
    supp_t4_published = {10: (3.7, 4.3, 3.0), 50: (4.8, 5.2, 4.6), 200: (5.0, 5.3, 5.0), 400: (5.1, 5.4, 5.0), 1000: (5.1, 5.4, 5.1)}
    print("\nVerification against all 60 entries in Sulcanese+2024 Supp. Tables 1-4 (unnormalized Muhleman & Hagfors dB):")
    for K2, (pub_sif, pub_nio, pub_n32) in supp_t1_published.items():
        calc_sif = 10.0 * math.log10(sigma_M(30.6, K2) / sigma_M(44.8, K2))
        calc_nio = 10.0 * math.log10(sigma_M(25.3, K2) / sigma_M(44.8, K2))
        calc_n32 = abs(10.0 * math.log10(sigma_M(25.3, K2) / sigma_M(24.9, K2)))
        assert abs(calc_sif - pub_sif) <= 0.11, f"Supp Table 1 Sif mismatch at K2={K2}: {calc_sif} vs {pub_sif}"
        assert abs(calc_nio - pub_nio) <= 0.11, f"Supp Table 1 Niobe mismatch at K2={K2}: {calc_nio} vs {pub_nio}"
        assert abs(calc_n32 - pub_n32) <= 0.11, f"Supp Table 1 Niobe |C3-C2| mismatch at K2={K2}: {calc_n32} vs {pub_n32}"
        p_s5, p_n13_5, p_n32_5 = supp_t3_published[K2]
        c_s5 = 10.0 * math.log10(sigma_M(25.6, K2) / sigma_M(39.8, K2))
        c_n13_5 = 10.0 * math.log10(sigma_M(30.3, K2) / sigma_M(49.8, K2))
        c_n32_5 = 10.0 * math.log10(sigma_M(19.9, K2) / sigma_M(30.3, K2))
        assert abs(c_s5 - p_s5) <= 0.11 and abs(c_n13_5 - p_n13_5) <= 0.11 and abs(c_n32_5 - p_n32_5) <= 0.11
        print(f"  K2={K2:5.3f}: s=0 -> Sif +{calc_sif:.2f} (pub {pub_sif:.1f}), Niobe C3-C1 +{calc_nio:.2f} (pub {pub_nio:.1f}), |C3-C2| {calc_n32:.2f} (pub {pub_n32:.1f}) | s=5deg -> Sif +{c_s5:.2f}, Niobe |C3-C2| +{c_n32_5:.2f} (pub {p_n32_5:.1f}) dB")
    for C_h, (pub_sif, pub_nio, pub_n32) in supp_t2_published.items():
        cs = 10.0 * math.log10(sigma_H_pure(30.6, C_h) / sigma_H_pure(44.8, C_h))
        cn = 10.0 * math.log10(sigma_H_pure(25.3, C_h) / sigma_H_pure(44.8, C_h))
        cn32_0 = abs(10.0 * math.log10(sigma_H_pure(25.3, C_h) / sigma_H_pure(24.9, C_h)))
        p_s5, p_n13_5, p_n32_5 = supp_t4_published[C_h]
        cs5 = 10.0 * math.log10(sigma_H_pure(25.6, C_h) / sigma_H_pure(39.8, C_h))
        cn13 = 10.0 * math.log10(sigma_H_pure(30.3, C_h) / sigma_H_pure(49.8, C_h))
        cn32 = 10.0 * math.log10(sigma_H_pure(19.9, C_h) / sigma_H_pure(30.3, C_h))
        assert abs(cs - pub_sif) <= 0.11 and abs(cn - pub_nio) <= 0.11 and abs(cn32_0 - pub_n32) <= 0.11
        assert abs(cs5 - p_s5) <= 0.11 and abs(cn13 - p_n13_5) <= 0.11 and abs(cn32 - p_n32_5) <= 0.11
    print("  Verified all 30 Muhleman + 30 Hagfors = 60 entries in Sulcanese+2024 Supp. Tables 1-4 to <= 0.11 dB.")

    # Analytical slope sensitivity derivative verified against finite difference
    def g_M(th_deg, K2=K2_NOM):
        th = math.radians(th_deg)
        return math.tan(th) + 3.0 * (math.cos(th) - K2 * math.sin(th)) / (math.sin(th) + K2 * math.cos(th))

    def dB_slope(th1, th3, s_deg, K2=K2_NOM):
        r_sig = (sigma_M(th3 - s_deg, K2) / sigma_M(th3, K2)) / (sigma_M(th1 - s_deg, K2) / sigma_M(th1, K2))
        r_area = (math.sin(math.radians(th3)) / math.sin(math.radians(th3 - s_deg))) / (
            math.sin(math.radians(th1)) / math.sin(math.radians(th1 - s_deg))
        )
        return 10.0 * math.log10(r_sig), 10.0 * math.log10(r_sig * r_area)

    eps_s = 1e-5
    print("\nAnalytical slope sensitivity d(delta_sigma^0)/ds at s=0 (verified vs finite diff < 1e-8):")
    for th1, th3, lbl in [(44.8, 30.6, "Sif Mons C1->C3 (44.8->30.6 deg)"),
                          (44.8, 25.3, "Niobe Pl C1->C3 (44.8->25.3 deg)"),
                          (35.0, 33.0, "Matched SAR     (35.0->33.0 deg)")]:
        dsig_num = (dB_slope(th1, th3, eps_s)[0] - dB_slope(th1, th3, -eps_s)[0]) / (2.0 * eps_s)
        dsig_ana = (10.0 / math.log(10.0)) * (g_M(th3) - g_M(th1)) * (math.pi / 180.0)
        dtot_num = (dB_slope(th1, th3, eps_s)[1] - dB_slope(th1, th3, -eps_s)[1]) / (2.0 * eps_s)
        dtot_ana = dsig_ana + (10.0 / math.log(10.0)) * (1.0 / math.tan(math.radians(th3)) - 1.0 / math.tan(math.radians(th1))) * (math.pi / 180.0)
        assert abs(dsig_num - dsig_ana) < 1e-8 and abs(dtot_num - dtot_ana) < 1e-8
        vals = [f"s={s:g}deg: +{dB_slope(th1,th3,s)[0]:.2f} (+{dB_slope(th1,th3,s)[1]:.2f} w/FS)" for s in [1.31, 5.0, 8.0]]
        print(f"  {lbl}: d/ds = +{dsig_ana:.4f} (+{dtot_ana:.4f} w/FS) dB/deg | " + " | ".join(vals))

    # Flat-planet normalized K2 roughness residuals (relative to K2_0=0.111 and rough surround)
    def dB_rough_M(th1, th3, k2_u, k2_ref=K2_NOM):
        r = (sigma_M(th3, k2_u) / sigma_M(th3, k2_ref)) / (sigma_M(th1, k2_u) / sigma_M(th1, k2_ref))
        return 10.0 * math.log10(r)

    def dB_hagfors_contrast(th1, th3, C_u, Ad_u, C_bg, Ad_bg):
        r = (sigma_H_diff(th3, C_u, 0.12, Ad_u) / sigma_H_diff(th3, C_bg, 0.12, Ad_bg)) / (
            sigma_H_diff(th1, C_u, 0.12, Ad_u) / sigma_H_diff(th1, C_bg, 0.12, Ad_bg)
        )
        return 10.0 * math.log10(r)

    print("\nFlat-terrain (s=0) K2 & Hagfors+diffuse residuals after Magellan Muhleman (K2_0=0.111) normalization:")
    for th1, th3, lbl in [(44.8, 30.6, "Sif Mons  (44.8->30.6)"),
                          (44.8, 25.3, "Niobe Pl  (44.8->25.3)"),
                          (35.0, 33.0, "Matched   (35.0->33.0)")]:
        r_sm_001 = dB_rough_M(th1, th3, 0.001, K2_NOM)
        r_sm_032 = dB_rough_M(th1, th3, 0.032, K2_NOM)
        r_bg_040 = dB_rough_M(th1, th3, 0.400, K2_NOM)
        r_bg_100 = dB_rough_M(th1, th3, 1.000, K2_NOM)
        r_rel_040 = r_sm_032 - r_bg_040
        r_rel_100 = r_sm_001 - r_bg_100
        h_con = dB_hagfors_contrast(th1, th3, 200, 0.008, 12, 0.040)
        print(f"  {lbl}: K2=0.032..0.001 vs 0.111 = {r_sm_032:+.2f}..{r_sm_001:+.2f} dB | rough bg(K2=0.40..1.00) = {r_bg_040:+.2f}..{r_bg_100:+.2f} dB | rel contrast = {r_rel_040:+.2f}..{r_rel_100:+.2f} dB | Hagfors+diff = {h_con:+.2f} dB")
    # Verify matched geometry suppresses both artifacts below 0.24 dB (< 1.1 dB VenSAR)
    assert dB_slope(35.0, 33.0, 8.0)[1] < 0.25
    assert abs(dB_rough_M(35.0, 33.0, 0.032, 0.20)) < 0.20
    assert abs(dB_hagfors_contrast(35.0, 33.0, 200, 0.008, 12, 0.040)) < 0.20

    # Opposite-look Niobe C2 (24.9 deg R) -> C3 (25.3 deg L) with west-facing slope s=5 deg:
    # C3 local = 25.3 - 5 = 20.3 deg; C2 local = 24.9 + 5 = 29.9 deg
    r_nio_c2c3_5_001 = 10.0 * math.log10((sigma_M(20.3, 0.001) / sigma_M(25.3, K2_NOM)) / (sigma_M(29.9, 0.001) / sigma_M(24.9, K2_NOM)))
    r_nio_c2c3_5_111 = 10.0 * math.log10((sigma_M(20.3, K2_NOM) / sigma_M(25.3, K2_NOM)) / (sigma_M(29.9, K2_NOM) / sigma_M(24.9, K2_NOM)))
    fs_nio_c2c3_5 = 10.0 * math.log10((math.sin(math.radians(25.3)) / math.sin(math.radians(20.3))) / (math.sin(math.radians(24.9)) / math.sin(math.radians(29.9))))
    print(f"  Niobe opposite-look C2(24.9 R)->C3(25.3 L) at s=5 deg W-facing: Muhleman K2=0.111..0.001 = {r_nio_c2c3_5_111:+.2f}..{r_nio_c2c3_5_001:+.2f} dB (foreshort adds +{fs_nio_c2c3_5:.2f} dB)")

    # =========================================================================
    # SECTION 3: CONDUCTIVE (T_e) VS ADVECTIVE HEAT & EPS_ERUPT ENERGY BUDGET
    # =========================================================================
    print("\n=========================================================================")
    print("3. CONDUCTIVE VS. ADVECTIVE HEAT FLOW & EPS_ERUPT-DEPENDENT ENERGY BUDGET")
    print("=========================================================================")
    dT_extr = 710.0    # K (T_erupt ~1450 K - T_surf 740 K)
    dT_intr = 350.0    # K (intrusion emplaced near base of ~25 km crust at ~1100 K)
    q_V_extr = RHO_BASALT_NOM * (C_MAN * dT_extr + L_MELT)
    q_V_intr = RHO_BASALT_NOM * (C_MAN * dT_intr + L_MELT)
    q_V_sens = RHO_BASALT_NOM * (C_MAN * dT_extr)
    P1_extr = (q_V_extr * 1e9) / SEC_PER_YR / 1e12
    P1_intr = (q_V_intr * 1e9) / SEC_PER_YR / 1e12
    P1_sens = (q_V_sens * 1e9) / SEC_PER_YR / 1e12
    assert abs(P1_extr - 0.11579) < 0.001
    assert abs(P1_intr - 0.07249) < 0.001
    print(f"Magmatic enthalpy conversions:")
    print(f"  Extrusive cooling (dT=710 K + L_melt): q_V = {q_V_extr/1e9:.3f} GJ/m^3 -> P_1 = {P1_extr:.4f} TW/(km^3/yr)")
    print(f"  Crustal intrusive (dT=350 K + L_melt): q_V = {q_V_intr/1e9:.3f} GJ/m^3 -> P_1,intr = {P1_intr:.4f} TW/(km^3/yr) ({100*P1_intr/P1_extr:.1f}% of P_1)")
    print(f"  Sensible only     (dT=710 K, no L)   : q_V = {q_V_sens/1e9:.3f} GJ/m^3 -> P_1,sens = {P1_sens:.4f} TW/(km^3/yr)")
    print(f"  Direct advective power of 25.2-37.8 km^3/yr (extrusive only): Q_extr = {P1_extr*25.2:.2f}-{P1_extr*37.8:.2f} TW (vs Q_rad = 11-16 TW)")
    print(f"  Mass-flux conversion: 1 km^3/yr = {RHO_BASALT_MIN*1e9:.2e}-{RHO_BASALT_NOM*1e9:.2e} kg/yr = {RHO_BASALT_MIN*1e9/SEC_PER_YR:.2e}-{RHO_BASALT_NOM*1e9/SEC_PER_YR:.2e} kg/s")

    # 1D steady advection-diffusion (heat-pipe) conductive suppression: kappa T'' - v T' = 0
    # Exact solution: T(z) = T_s + (T_b - T_s) * (exp(Pe * z/D) - 1) / (exp(Pe) - 1)
    # => F_cond(0) / F_cond0 = Pe / (exp(Pe) - 1) < 1 for Pe > 0
    D_L_m = 40.5e3  # Ruiz+26 global mean T_e = 40.5 km
    print(f"\n1D steady heat-pipe conductive suppression (D_L = {D_L_m/1e3:.1f} km, kappa = 1e-6 m^2/s):")
    for R_val in [1.0, 3.78, 25.2, 37.8, 100.0, 200.0]:
        v_bur = (R_val / A_VENUS_KM2) * 1e3 / SEC_PER_YR
        Pe = v_bur * D_L_m / KAPPA_LITH
        supp = Pe / (math.exp(Pe) - 1.0)
        # Verify against finite-difference derivative of exact profile at z=0
        dz = 1e-6 * D_L_m
        dT_dz_num = ((math.exp(Pe * dz / D_L_m) - 1.0) / (math.exp(Pe) - 1.0)) / (dz / D_L_m)
        assert abs(dT_dz_num - supp) < 1e-5
        assert supp < 1.0
        print(f"  R={R_val:5.1f} km^3/yr: v={v_bur*1e12:5.2f} pm/s, Pe={Pe:.4f}, F_cond/F_cond0={supp:.4f}, Q_extr={P1_extr*R_val:5.2f} TW")

    # Energy-budget ceilings explicitly mapped across eps_erupt in [0.05, 1.00]
    print("\nSteady-state energy-budget ceilings vs. eruption efficiency eps_erupt (NOT model-independent):")
    print("  eps   | Q_mag(25.2-37.8) | Intrusive-cond cap [9.3..11.0 TW] (full P1 .. crustal P1_intr) | Rad cap(11-16 TW) | Earth-34 TW")
    for eps in [0.05, 0.064, 0.10, 0.20, 0.30, 0.50, 0.80, 1.00]:
        q25, q38 = (25.2 / eps) * P1_extr, (37.8 / eps) * P1_extr
        if eps < 1.0:
            fac = eps / (1.0 - eps)
            ic_lo_full = fac * (9.3 / P1_extr)   # 14.4 - 5.1 = 9.3 TW
            ic_hi_full = fac * (11.0 / P1_extr)  # 16.1 - 5.1 = 11.0 TW
            ic_hi_cr   = fac * (11.0 / P1_intr)  # crustal emplacement enthalpy
            ic_str = f"{ic_lo_full:5.1f}..{ic_hi_full:5.1f} (crustal: {ic_hi_cr:5.1f})"
        else:
            ic_str = "  inf..  inf (no T_e cond cap)"
        rad_lo = eps * (11.0 / P1_extr)
        rad_hi = eps * (16.0 / P1_extr)
        earth_cap = eps * (34.0 / P1_extr)
        print(f"  {eps:5.3f} | {q25:5.1f} - {q38:5.1f} TW | {ic_str:38s} | {rad_lo:5.1f} - {rad_hi:5.1f} km^3/yr | {earth_cap:5.1f} km^3/yr")

    # Tian+2023 Table 2 verification: conductive vs extrusive power separation & surface age
    km_gyr_to_km3_yr = A_VENUS_KM2 * 1e-9
    tian_steady_ok = [m[4] * km_gyr_to_km3_yr for m in TIAN_MODELS if m[6] and m[0] != "E20P50Pl"]
    tian_young_fail = [m[4] * km_gyr_to_km3_yr for m in TIAN_MODELS if not m[6]]
    print("\nTian, Tackley & Lourenco (2023, Table 2) conductive vs. extrusive heat & surface age:")
    for name, eps, age, cr, rate_kgyr, f_cond, ok in TIAN_MODELS:
        if name in ("E20P03Pl", "E20P03Ol_D", "E80P03Ol", "E100P03Ol"):
            v_ex = rate_kgyr * km_gyr_to_km3_yr
            q_ex = v_ex * P1_extr
            q_cd = f_cond * 1e-3 * A_VENUS_KM2 * 1e6 / 1e12  # TW
            print(f"  {name:10s} (eps={eps:.2f}, age={age:3d} Myr): V_extr={v_ex:6.2f} km^3/yr -> Q_extr={q_ex:5.2f} TW vs. Q_cond={q_cd:5.2f} TW ({f_cond:.2f} mW/m^2)")
    print(f"  Non-overturn age-matching (150-1000 Myr): [{min(tian_steady_ok):.2f}, {max(tian_steady_ok):.2f}] km^3/yr (flagship E20P03Pl={3.46*km_gyr_to_km3_yr:.2f})")
    print(f"  Too-young (<90 Myr) models: V_extr >= {min(tian_young_fail):.2f} km^3/yr")

    # Crater-retention resurfacing time at 25.2-37.8 km^3/yr & equilibrium range
    v_cr_lo = A_VENUS_KM2 * 0.5 / 1000e6
    v_cr_nom = A_VENUS_KM2 * 1.0 / 500e6
    v_cr_hi = A_VENUS_KM2 * 2.0 / 240e6
    tau_252_1km = A_VENUS_KM2 * 1.0 / 25.2 / 1e6
    tau_378_1km = A_VENUS_KM2 * 1.0 / 37.8 / 1e6
    tau_252_2km = A_VENUS_KM2 * 2.0 / 25.2 / 1e6
    tau_378_2km = A_VENUS_KM2 * 2.0 / 37.8 / 1e6
    print(f"\nCrater-retention resurfacing (A_V = {A_VENUS_KM2:.4e} km^2):")
    print(f"  Steady equilibrium: [0.5 km, 1000 Myr]={v_cr_lo:.3f} | [1.0 km, 500 Myr]={v_cr_nom:.3f} | [2.0 km, 240 Myr]={v_cr_hi:.3f} km^3/yr")
    print(f"  Implied steady surface age at 25.2-37.8 km^3/yr: h=1 km -> {tau_378_1km:.1f}-{tau_252_1km:.1f} Myr; h=2 km -> {tau_378_2km:.1f}-{tau_252_2km:.1f} Myr (vs. 240-1000 Myr)")

    # Garcia+2026 H2O fractional melting & escape balance
    enrich_II = (1.0 - (1.0 - 0.002) ** (1.0 / D_H2O)) / 0.002
    enrich_I = (1.0 - (1.0 - 0.16) ** (1.0 / D_H2O)) / 0.16
    assert abs(enrich_II - 90.72) < 0.1 and abs(enrich_I - 6.25) < 0.01
    mol_h2o_ion = 0.5 * 1.0e25 * SEC_PER_YR / 6.02214076e23
    v_min_ion_1wt = (mol_h2o_ion * 0.018015) / (RHO_BASALT_NOM * 1e9 * 0.01)
    v_min_garcia_1wt = (4.5e11 * 0.018015) / (RHO_BASALT_NOM * 1e9 * 0.01)
    print(f"Garcia+2026 H2O fractional-melting enrichment: F_UM=0.002 -> {enrich_II:.1f}x vs F_UM=0.16 -> {enrich_I:.2f}x")
    print(f"  H2O replenishment (1 wt% exsolved): ion escape (1e25 H+/s) -> {v_min_ion_1wt:.2e} km^3/yr; Garcia diffusion-limited (4.5e11 mol/yr) -> {v_min_garcia_1wt:.3f} km^3/yr")

    # =========================================================================
    # SECTION 4: ASSUMPTION-DEPENDENT BAYESIAN INVERSIONS & SENSITIVITY SWEEPS
    # =========================================================================
    print("\n=========================================================================")
    print("4. ASSUMPTION-DEPENDENT BAYESIAN INVERSIONS & FULL SENSITIVITY ANALYSIS")
    print("=========================================================================")
    # 4.0 Verify reconstructed Garcia+2026 ensemble against Table 5 (tab:finalvaluestats)
    ens_check = np.concatenate([sample_garcia_type(d["bins"], int(round(200000 * d["prior"]))) for d in GARCIA_TYPES.values()])
    assert abs(ens_check.mean() - 1.67) < 0.05
    assert abs(ens_check.std() - 1.32) < 0.10
    assert ens_check.min() >= 0.00059 and ens_check.max() <= 6.90
    print(f"Digitized Garcia+2026 ensemble check (Table 5: Mean=1.67, SD=1.32, [0.00060, 6.89]):")
    print(f"  Reconstructed: Mean={ens_check.mean():.3f}, SD={ens_check.std():.3f}, Range=[{ens_check.min():.5f}, {ens_check.max():.3f}] km^3/yr")

    type_samples = {t: sample_garcia_type(d["bins"], 50000) for t, d in GARCIA_TYPES.items()}

    # 4A. PRIMARY OBSERVATIONAL BASELINE: MAGELLAN-ONLY (NO ARECIBO, NO THERMAL CAP, NO CRATERING)
    print("\n--- 4A. PRIMARY MAGELLAN-ONLY BASELINE (NO ARECIBO, NO THERMAL CAP, NO CRATERING) ---")
    R_grid_wide = np.geomspace(1e-4, 300.0, 12000)
    for alpha, vmax in [(1.95, 100.0), (1.70, 100.0), (1.95, 1000.0), (1.60, 100.0), (1.95, 10.0)]:
        ev, _ = pareto_moments(alpha, 1e-4, vmax)
        S_mgn, _ = pareto_S_B(alpha, 1e-4, vmax, 0.09)
        c_mgn = (S_mgn / ev) * E_MGN
        # Exact analytical Gamma posteriors for k=1,2 under log-uniform (R^-1 -> Gamma(k, c)) and Jeffreys (R^-1/2 -> Gamma(k+0.5, c))
        ul_freq = -math.log(0.05) / c_mgn
        ul_jeff = float(stats.gamma.ppf(0.95, a=0.5, scale=1.0 / c_mgn))
        k1_lu = stats.gamma.ppf([0.025, 0.50, 0.95, 0.975], a=1.0, scale=1.0 / c_mgn)
        k2_lu = stats.gamma.ppf([0.025, 0.50, 0.95, 0.975], a=2.0, scale=1.0 / c_mgn)
        k1_jf = stats.gamma.ppf([0.025, 0.50, 0.975], a=1.5, scale=1.0 / c_mgn)
        k2_jf = stats.gamma.ppf([0.025, 0.50, 0.975], a=2.5, scale=1.0 / c_mgn)
        p378_k2 = float(1.0 - stats.gamma.cdf(3.78, a=2.0, scale=1.0 / c_mgn))
        p252_k2 = float(1.0 - stats.gamma.cdf(25.2, a=2.0, scale=1.0 / c_mgn))
        p252_k2_jf = float(1.0 - stats.gamma.cdf(25.2, a=2.5, scale=1.0 / c_mgn))

        # Verify analytical Gamma matches numerical trapezoidal log-grid integration for k=2 to < 1e-4
        num_q025, num_q50, _, num_q975, num_p378, num_p252 = summarize_loggrid(R_grid_wide, stats.poisson.pmf(2, R_grid_wide * c_mgn))
        assert abs(num_q50 - k2_lu[1]) / k2_lu[1] < 1e-4
        assert abs(num_q975 - k2_lu[3]) / k2_lu[3] < 1e-4
        assert abs(num_p252 - p252_k2) < 1e-4

        print(f"  [alpha={alpha:.2f}, Vmax={vmax:4.0f}] c_mgn={c_mgn:.4f}/(km^3/yr):")
        print(f"    k=0: Freq/Flat 95% UL={ul_freq:5.2f} | Jeffreys(R^-1/2) 95% UL={ul_jeff:5.2f} km^3/yr (prior-cutoff independent)")
        print(f"    k=1: Log-unif med={k1_lu[1]:5.2f}, 95%CI=[{k1_lu[0]:.2f}, {k1_lu[3]:5.2f}] | Jeffreys med={k1_jf[1]:5.2f}, 95%CI=[{k1_jf[0]:.2f}, {k1_jf[2]:5.2f}]")
        print(f"    k=2: Log-unif med={k2_lu[1]:5.2f}, 95%CI=[{k2_lu[0]:.2f}, {k2_lu[3]:5.2f}], P(>3.78)={100*p378_k2:4.1f}%, P(>25.2)={100*p252_k2:5.2f}% | Jeffreys med={k2_jf[1]:5.2f}, 95%CI=[{k2_jf[0]:.2f}, {k2_jf[2]:5.2f}], P(>25.2)={100*p252_k2_jf:4.1f}%")

        # Garcia+2026 regime posteriors (Magellan-only, independent of R_min!)
        for k_mgn in [0, 1, 2]:
            evid = {t: float(np.mean(stats.poisson.pmf(k_mgn, s * c_mgn))) for t, s in type_samples.items()}
            Zg = sum(GARCIA_TYPES[t]["prior"] * evid[t] for t in GARCIA_TYPES)
            pg = {t: GARCIA_TYPES[t]["prior"] * evid[t] / Zg for t in GARCIA_TYPES}
            assert abs(sum(pg.values()) - 1.0) < 1e-12
            p_low = pg["Type II"] + pg["Type II+III"]
            p_act_pr = GARCIA_TYPES["Type I"]["prior"] + GARCIA_TYPES["Type III"]["prior"] + GARCIA_TYPES["Type IV"]["prior"]
            p_low_pr = GARCIA_TYPES["Type II"]["prior"] + GARCIA_TYPES["Type II+III"]["prior"]
            ev_act = (GARCIA_TYPES["Type I"]["prior"]*evid["Type I"] + GARCIA_TYPES["Type III"]["prior"]*evid["Type III"] + GARCIA_TYPES["Type IV"]["prior"]*evid["Type IV"]) / p_act_pr
            ev_low = (GARCIA_TYPES["Type II"]["prior"]*evid["Type II"] + GARCIA_TYPES["Type II+III"]["prior"]*evid["Type II+III"]) / p_low_pr
            bf = ev_act / ev_low
            print(f"    Garcia(k={k_mgn}): I={100*pg['Type I']:4.1f}%, II+II/III={100*p_low:4.1f}%, III={100*pg['Type III']:4.1f}%, IV={100*pg['Type IV']:3.1f}% | BF(Act/Low)={bf:.3g}")

    # 4B. ZERO-DETECTION (k=0) LOG-UNIFORM LOWER-CUTOFF SENSITIVITY
    print("\n--- 4B. ZERO-DETECTION (k=0) PRIOR LOWER-CUTOFF SENSITIVITY (alpha=1.95, Vmax=100) ---")
    ev_base, _ = pareto_moments(1.95, 1e-4, 100.0)
    S_mgn_base, _ = pareto_S_B(1.95, 1e-4, 100.0, 0.09)
    c_mgn_base = (S_mgn_base / ev_base) * E_MGN
    ul_prev_rmin = -1.0
    for rmin in [1e-6, 1e-5, 1e-4, 1e-3, 1e-2]:
        Rg = np.geomspace(rmin, 300.0, 20000)
        _, q50, q95, q975, _, _ = summarize_loggrid(Rg, np.exp(-c_mgn_base * Rg))
        assert q95 > ul_prev_rmin, "Log-uniform 95% UL must increase monotonically with R_min"
        ul_prev_rmin = q95
        print(f"  Magellan-only k=0, log-uniform R_min={rmin:.0e}: median={q50:.4f}, 95% UL={q95:.2f}, 97.5%={q975:.2f} km^3/yr")

    # 4C. CONDITIONAL EQUILIBRIUM-CRATERING SENSITIVITY (MAGELLAN-ONLY + LOGNORMAL CRATERING)
    print("\n--- 4C. CONDITIONAL EQUILIBRIUM-CRATERING SENSITIVITY (Magellan-only, alpha=1.95, Vmax=100) ---")
    z975 = float(stats.norm.ppf(0.975))
    for m_cr in [0.30, 0.95, 3.00]:
        sig_ln = 0.70
        pr_lo, pr_hi = m_cr * math.exp(-z975 * sig_ln), m_cr * math.exp(z975 * sig_ln)
        L_cr = np.exp(-0.5 * (np.log(R_grid_wide / m_cr) / sig_ln) ** 2)
        print(f"  Cratering lognormal median={m_cr:.2f} (sigma_ln={sig_ln:.2f}, prior-only 95% CI=[{pr_lo:.2f}, {pr_hi:.2f}] km^3/yr):")
        for k_mgn in [0, 1, 2]:
            L = stats.poisson.pmf(k_mgn, R_grid_wide * c_mgn_base) * L_cr
            q025, q50, q95, q975, p378, p252 = summarize_loggrid(R_grid_wide, L)
            print(f"    k={k_mgn}: med={q50:4.2f}, 95%CI=[{q025:4.2f}, {q975:5.2f}], 95%UL={q95:5.2f} | P(>3.78)={100*p378:4.1f}%, P(>25.2)={100*p252:.3f}%")

    # 4D. CONDITIONAL STEADY-STATE INTRUSIVE-CONDUCTION PRIOR SENSITIVITY (Magellan k=2 + Ruiz+26)
    print("\n--- 4D. CONDITIONAL STEADY-STATE INTRUSIVE-CONDUCTION PRIOR SENSITIVITY (Magellan k=2) ---")
    n_th = 200000
    Q_cond_s = np.clip(rng.normal(14.4, 0.6, n_th), 12.0, 16.1)
    Q_bg_s = rng.uniform(5.1, 10.7, n_th)
    P1_intr_s = rng.uniform(P1_intr, P1_extr, n_th)
    Rg_th = np.geomspace(1e-4, 300.0, 4000)
    k2_base_ref = stats.gamma.ppf([0.025, 0.50, 0.975], a=2.0, scale=1.0 / c_mgn_base)
    p252_base_ref = float(stats.gamma.sf(25.2, a=2.0, scale=1.0 / c_mgn_base))
    for lbl, eps_mode in [
        ("Plutonic-dominated log-unif [0.01, 0.20] (Garcia+26)", "garcia"),
        ("Terrestrial range log-unif  [0.05, 0.60] (Crisp 1984)", "crisp"),
        ("Full physical uniform       [0.01, 1.00]", "full_unif"),
        ("Fixed eps=0.20", "fix020"),
        ("Fixed eps=0.50 (Driscoll & Bercovici 2014 nominal)", "fix050"),
        ("Fixed eps=1.00 (pure heat-pipe -> no T_e cond cap)", "fix100"),
    ]:
        if eps_mode == "garcia":
            eps_s = 10.0 ** rng.uniform(-2.0, math.log10(0.20), n_th)
        elif eps_mode == "crisp":
            eps_s = 10.0 ** rng.uniform(math.log10(0.05), math.log10(0.60), n_th)
        elif eps_mode == "full_unif":
            eps_s = rng.uniform(0.01, 1.00, n_th)
        elif eps_mode == "fix020":
            eps_s = np.full(n_th, 0.20)
        elif eps_mode == "fix050":
            eps_s = np.full(n_th, 0.50)
        else:
            eps_s = np.full(n_th, 1.00)
        with np.errstate(divide="ignore"):
            R_cap_s = np.where(eps_s < 0.999999, (eps_s / (1.0 - eps_s)) * np.maximum(Q_cond_s - Q_bg_s, 0.5) / P1_intr_s, np.inf)
        R_cap_sorted = np.sort(R_cap_s)
        L_th = 1.0 - np.searchsorted(R_cap_sorted, Rg_th, side="left") / float(n_th)
        L = stats.poisson.pmf(2, Rg_th * c_mgn_base) * L_th
        q025, q50, q95, q975, p378, p252 = summarize_loggrid(Rg_th, L)
        if eps_mode in ("crisp", "full_unif", "fix050", "fix100"):
            assert p252 > 0.01, f"Expected non-zero P(>25.2) for {lbl}, got {p252}"
        if eps_mode == "fix100":
            assert abs(q50 - k2_base_ref[1]) < 1e-3 and abs(p252 - p252_base_ref) < 1e-4
        print(f"  {lbl:52s} | med={q50:4.2f}, 95%CI=[{q025:4.2f}, {q975:5.2f}] | P(>3.78)={100*p378:4.1f}%, P(>25.2)={100*p252:4.2f}%")

    # 4E. ARECIBO PRIMARY-SOURCE GEOMETRIC AUDIT & HYPOTHETICAL ("WHAT-IF") SENSITIVITY
    print("\n--- 4E. ARECIBO GEOMETRIC COVERAGE AUDIT (Campbell & Campbell 2021, 2022) & HYPOTHETICAL SENSITIVITY ---")
    # PDS map boundaries (Campbell & Campbell 2022, PSJ 3:55): 15 <= phi <= 76 deg, excluding +-450 km of Doppler equator
    # Cell-centered spherical grid, great-circle Doppler equator, and separate N/S hemisphere SRPs from Table 2.
    lat_cut_deg = math.degrees(450.0 / R_VENUS_KM)
    nlat, nlon = 900, 1800
    dlat_deg = 180.0 / nlat
    dlon_deg = 360.0 / nlon
    lats = -90.0 + (np.arange(nlat) + 0.5) * dlat_deg
    lons = (np.arange(nlon) + 0.5) * dlon_deg
    dlat = math.radians(dlat_deg)
    dlon = math.radians(dlon_deg)
    LAT, LON = np.meshgrid(np.deg2rad(lats), np.deg2rad(lons), indexing="ij")
    w_sph = np.cos(LAT) * dlat * dlon / (4.0 * math.pi)
    assert abs(float(w_sph.sum()) - 1.0) < 1e-5

    def arecibo_epoch_mask(latN_deg, lonN_deg, latS_deg, lonS_deg):
        def hemi(lat0_d, lon0_d, sign):
            p0, l0 = math.radians(lat0_d), math.radians(lon0_d)
            cp = np.sin(LAT) * math.sin(p0) + np.cos(LAT) * math.cos(p0) * np.cos(LON - l0)
            ph = np.rad2deg(np.arccos(np.clip(cp, -1.0, 1.0)))
            # Angular distance from great-circle Doppler equator perpendicular to sky-projected spin axis
            s_d = np.sin(LAT) * math.cos(p0) - np.cos(LAT) * math.sin(p0) * np.cos(LON - l0)
            ang_d = np.rad2deg(np.arcsin(np.clip(s_d, -1.0, 1.0)))
            return (ph >= 15.0) & (ph <= 76.0) & (sign * ang_d >= lat_cut_deg)
        return hemi(latN_deg, lonN_deg, +1.0) | hemi(latS_deg, lonS_deg, -1.0)

    # Single-epoch annulus analytical check & masked fraction (equatorial SRP)
    f_ann_ana = 0.5 * (math.cos(math.radians(15.0)) - math.cos(math.radians(76.0)))
    m_single = arecibo_epoch_mask(0.0, 335.0, 0.0, 335.0)
    f_single = float(w_sph[m_single].sum())
    # Two-epoch overlaps using Campbell & Campbell (2022) Table 2 separate N/S hemisphere SRP coordinates:
    # 1988: N (+1.36, 334.24), S (-1.53, 322.56); 2017: N (-9.45, 343.26), S (-9.41, 343.50); 2020: N (-2.69, 335.32), S (-2.99, 333.78)
    m88 = arecibo_epoch_mask(1.36, 334.24, -1.53, 322.56)
    m17 = arecibo_epoch_mask(-9.45, 343.26, -9.41, 343.50)
    m20 = arecibo_epoch_mask(-2.69, 335.32, -2.99, 333.78)
    f_88_17 = float(w_sph[m88 & m17].sum())
    f_88_20 = float(w_sph[m88 & m20].sum())
    E_pot_88_17 = f_88_17 * 29.0
    E_pot_88_20 = f_88_20 * 32.0
    assert abs(f_ann_ana - 0.3620) < 0.001
    print(f"  PDS annulus 15-76 deg: {f_ann_ana:.4f} | minus +-450 km (+-{lat_cut_deg:.2f} deg) Doppler-eq strip: {f_single:.4f}")
    print(f"  1988-2017 overlap: f_A={f_88_17:.4f} (29 yr -> potential E={E_pot_88_17:.2f} pl-yr)")
    print(f"  1988-2020 overlap: f_A={f_88_20:.4f} (32 yr -> potential E={E_pot_88_20:.2f} pl-yr)")
    print("  NOTE: Per Campbell & Campbell (2021, LPSC #2339), only Sif Mons was visually compared (10x10 km = 100 km^2,")
    print("  Pu'u O'o 4.4 km^3 scale), explicitly NOT establishing rate limits. Below are HYPOTHETICAL what-if sensitivities:")
    for lbl, E_are_h, V_are_h in [
        (f"Hypothetical full 1988-2017 search, Pu'u O'o scale (E={E_pot_88_17:.2f}, V>=4.4 km^3)", E_pot_88_17, 4.4),
        ("Hypothetical previous-submission params (E=5.0, V>=1.0 km^3, unverified)", 5.0, 1.0),
    ]:
        S_ah, _ = pareto_S_B(1.95, 1e-4, 100.0, V_are_h)
        c_tot = c_mgn_base + (S_ah / ev_base) * E_are_h
        ul_f = -math.log(0.05) / c_tot
        ul_j = float(stats.gamma.ppf(0.95, a=0.5, scale=1.0 / c_tot))
        k2_q = stats.gamma.ppf([0.025, 0.50, 0.975], a=2.0, scale=1.0 / c_tot)
        p378_h = float(1.0 - stats.gamma.cdf(3.78, a=2.0, scale=1.0 / c_tot))
        p252_h = float(1.0 - stats.gamma.cdf(25.2, a=2.0, scale=1.0 / c_tot))
        print(f"  {lbl}:")
        print(f"    k_Mgn=0: Freq/Flat 95% UL={ul_f:4.2f}, Jeffreys={ul_j:4.2f} | k_Mgn=2 (log-unif): med={k2_q[1]:4.2f}, 95%CI=[{k2_q[0]:.2f}, {k2_q[2]:5.2f}], P(>3.78)={100*p378_h:4.1f}%, P(>25.2)={100*p252_h:.2f}%")

    # 4F. AUDIT REPRODUCTION OF REVIEWER CHECKS ON PREVIOUS SUBMISSION (FOR CHANGES.md)
    print("\n--- 4F. REPRODUCING ISSUE #15137 REVIEWER DIAGNOSTICS ON PREVIOUS MODEL (FOR CHANGES.md) ---")
    old_hard_cap = 0.20 * (16.5 - 5.1) / 0.105
    assert abs(old_hard_cap - 21.714) < 0.01
    print(f"  Previous verify.py hard ceiling: 0.20 * (16.5 - 5.1) / 0.105 = {old_hard_cap:.2f} km^3/yr (< 25.2 by construction)")
    # Reproduce previous thermal + Arecibo model (high-N converged check against previous n_th=25000 run)
    rng_old = np.random.default_rng(202607789)
    n_old = 200000
    Q_t_o = np.clip(rng_old.normal(14.4, 0.6, n_old), 12.0, 16.5)
    Q_b_o = rng_old.uniform(5.1, 10.7, n_old)
    eps_o = 10.0 ** rng_old.uniform(-2.0, math.log10(0.20), n_old)
    P1_o = rng_old.uniform(0.105, 0.135, n_old)
    R_cap_o = np.sort(eps_o * np.maximum(Q_t_o - Q_b_o, 0.5) / P1_o)
    assert float(R_cap_o[-1]) < 21.72
    S_are1_base, _ = pareto_S_B(1.95, 1e-4, 100.0, 1.0)
    c_are1_base = (S_are1_base / ev_base) * 5.0
    # Check previous k=0 UL shift for R_min in [1e-6, 1e-4, 1e-2]
    old_k0_uls = {}
    for rmin in [1e-6, 1e-4, 1e-2]:
        Rg_o = np.geomspace(rmin, 50.0, 4000)
        L_th_o = 1.0 - np.searchsorted(R_cap_o, Rg_o, side="left") / float(n_old)
        L_o = np.exp(-(c_mgn_base + c_are1_base) * Rg_o) * L_th_o
        _, _, q95_o, _, _, _ = summarize_loggrid(Rg_o, L_o)
        old_k0_uls[rmin] = q95_o
    print(f"  Previous k=0 95% UL vs R_min: 1e-6 -> {old_k0_uls[1e-6]:.2f}, 1e-4 -> {old_k0_uls[1e-4]:.2f}, 1e-2 -> {old_k0_uls[1e-2]:.2f} km^3/yr")
    assert abs(old_k0_uls[1e-6] - 0.50) < 0.02 and abs(old_k0_uls[1e-2] - 1.15) < 0.02
    # Check previous k=2 cratering median shift (0.3, 0.95, 3.0) and No-Arecibo P(>3.78)
    Rg_o = np.geomspace(1e-4, 50.0, 4000)
    L_th_o = 1.0 - np.searchsorted(R_cap_o, Rg_o, side="left") / float(n_old)
    _, _, _, _, p378_old_noare, _ = summarize_loggrid(Rg_o, stats.poisson.pmf(2, Rg_o * c_mgn_base) * L_th_o)
    print(f"  Previous No-Arecibo k=2 P(>3.78) = {100*p378_old_noare:.1f}%")
    assert abs(p378_old_noare - 0.465) < 0.015
    for m_cr in [0.30, 0.95, 3.00]:
        L_o = stats.poisson.pmf(2, Rg_o * c_mgn_base) * np.exp(-c_are1_base * Rg_o) * L_th_o * np.exp(-0.5 * (np.log(Rg_o / m_cr) / 0.70) ** 2)
        q025_o, q50_o, _, q975_o, _, _ = summarize_loggrid(Rg_o, L_o)
        print(f"  Previous k=2 + cratering (m_cr={m_cr:.2f}): 95% CI = [{q025_o:.2f}, {q975_o:.2f}] km^3/yr (med={q50_o:.2f})")

    # =========================================================================
    # SECTION 5: PART (ii) — COMPOUND-POISSON TRUNCATED-PARETO KYR-MYR BRIDGE
    # =========================================================================
    print("\n=========================================================================")
    print("5. PART (ii): MULTI-YEAR OBSERVATION TO KYR-MYR INTERIOR AVERAGE BRIDGE")
    print("=========================================================================")
    R_REF = 1.67  # Garcia+2026 ensemble mean (km^3/yr)

    def test_compound_poisson(R_true, alpha, vmin, vmax, vdet, E_exp, n_sim=60000):
        ev, _ = pareto_moments(alpha, vmin, vmax)
        lam_tot = R_true / ev
        S_det, B_det = pareto_S_B(alpha, vmin, vmax, vdet)
        lam_det = lam_tot * S_det
        ev_det, ev2_det = pareto_moments(alpha, vdet, vmax)
        mean_ana = lam_det * ev_det
        assert abs(mean_ana - B_det * R_true) / R_true < 1e-10
        var_ana = lam_det * ev2_det / E_exp
        cv_ana = math.sqrt(var_ana) / mean_ana
        E_conv_05 = (ev2_det / (lam_det * ev_det**2)) / (0.5**2)

        N = rng.poisson(lam_det * E_exp, size=n_sim)
        R_hat = np.zeros(n_sim)
        tot = int(N.sum())
        if tot > 0:
            vols = sample_trunc_pareto(alpha, vdet, vmax, tot)
            nz = np.where(N > 0)[0]
            starts = np.cumsum(N[nz]) - N[nz]
            R_hat[nz] = np.add.reduceat(vols, starts) / E_exp
        mean_mc = float(R_hat.mean())
        cv_mc = float(R_hat.std() / mean_mc) if mean_mc > 0 else float("nan")
        med = float(np.median(R_hat))
        q95 = float(np.percentile(R_hat, 95))
        p_zero = float(np.mean(N == 0))
        se_mean = math.sqrt(var_ana / n_sim)
        assert abs(mean_mc - mean_ana) < 5.0 * se_mean + 1e-9, f"Mean mismatch: MC={mean_mc}, ana={mean_ana}"
        return {
            "B_det": B_det, "mean_ana": mean_ana, "mean_mc": mean_mc,
            "cv_ana": cv_ana, "cv_mc": cv_mc, "E_conv_05": E_conv_05,
            "med_ratio": med / R_true, "q95_ratio": q95 / R_true, "p_zero": p_zero,
        }

    print(f"Reference kyr mean R_true = {R_REF} km^3/yr (Vmin = 1e-4 km^3):")
    for alpha in [1.60, 1.80, 1.95]:
        for vmax in [10.0, 100.0, 1000.0]:
            r_full = test_compound_poisson(R_REF, alpha, 1e-4, vmax, 1e-4, E_exp=4.0, n_sim=60000)
            r_mgn = test_compound_poisson(R_REF, alpha, 1e-4, vmax, 0.09, E_exp=E_MGN, n_sim=60000)
            print(
                f"  alpha={alpha:.2f}, Vmax={vmax:4.0f} | E_conv(CV=0.5)={r_full['E_conv_05']:6.1f} pl-yr | "
                f"Full E=4: Med/True={r_full['med_ratio']:.3f}, Q95/True={r_full['q95_ratio']:.2f}, CV={r_full['cv_ana']:.2f} (MC {r_full['cv_mc']:.2f}) | "
                f"Mgn E=0.213: B_det={r_mgn['B_det']:.2f}, P(0)={r_mgn['p_zero']:.2f}, Q95/True={r_mgn['q95_ratio']:.2f}"
            )

    print("\nMission-Design Exposure Criterion: E* = (f_A * Delta_t)* to separate Type II (<=0.032) vs Type I (1.0 km^3/yr):")
    # Closed-form chi-square exposure constants for R_I / R_II = 1.0 / 0.032 = 31.25:
    # Feasible critical counts: k_c >= 2 (95/95) and k_c >= 3 (99/99); consecutive feasible intervals overlap,
    # ensuring zero discrete-jump power dips for all E >= E*.
    x95_ana = 0.5 * float(stats.chi2.ppf(0.95, 4))  # 4.743865 (k>=2)
    x99_ana = 0.5 * float(stats.chi2.ppf(0.99, 6))  # 8.405947 (k>=3)
    for kc_chk, alp_chk, pwr_chk in [(2, 0.05, 0.95), (3, 0.01, 0.99)]:
        for kc in range(kc_chk, kc_chk + 5):
            assert 0.5 * stats.chi2.ppf(pwr_chk, 2 * (kc + 1)) / 1.0 < 0.5 * stats.chi2.ppf(alp_chk, 2 * kc) / 0.032
    print(f"  Closed-form Poisson-chi2 constants: x*(95/95)={x95_ana:.4f} (k>=2), x*(99/99)={x99_ana:.4f} (k>=3); zero jump dips verified.")
    for alpha, vmax in [(1.95, 100.0), (1.70, 100.0), (1.95, 1000.0), (1.60, 100.0), (1.60, 1000.0)]:
        ev, _ = pareto_moments(alpha, 1e-4, vmax)
        print(f"  [alpha={alpha:.2f}, Vmax={vmax:g} km^3]:")
        for vdet, lbl in [(0.003, "30 m matched SAR (V>=0.003 km^3)"),
                          (0.010, "Conservative 30 m SAR (V>=0.01 km^3)"),
                          (0.090, "Magellan-to-2030s 40 yr (V>=0.09 km^3)")]:
            S_d, _ = pareto_S_B(alpha, 1e-4, vmax, vdet)
            rpf = S_d / ev
            lam_II = 0.032 * rpf
            lam_I = 1.00 * rpf
            E_95 = x95_ana / lam_I
            E_99 = x99_ana / lam_I
            # Verify false-positive rate and power directly at E_95 and E_99
            assert 1.0 - stats.poisson.cdf(1, lam_II * E_95) <= 0.05
            assert abs((1.0 - stats.poisson.cdf(1, lam_I * E_95)) - 0.95) < 1e-10
            assert 1.0 - stats.poisson.cdf(2, lam_II * E_99) <= 0.01
            assert abs((1.0 - stats.poisson.cdf(2, lam_I * E_99)) - 0.99) < 1e-10
            k_env = int(stats.poisson.ppf(0.95, lam_II * 0.08)) + 1
            pow_env = 1.0 - stats.poisson.cdf(k_env - 1, lam_I * 0.08)
            print(
                f"    {lbl:39s}: lam_II={lam_II:5.3f}/yr, lam_I={lam_I:5.2f}/yr | "
                f"E*(95/95)={E_95:6.3f} (k>=2), E*(99/99)={E_99:6.3f} (k>=3) pl-yr | EnVision(E=0.08) pow={100*pow_env:4.1f}%"
            )

    dt_run = time.perf_counter() - t0
    print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {dt_run:.2f} s.")


if __name__ == "__main__":
    main()
