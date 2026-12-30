#!/usr/bin/env python3
"""
Standalone verification script for PC-7789 (PC-007789):
Present global rate of lava extrusion on Venus.

Embeds all published parameters and tables directly from opened primary sources:
  - Garcia et al. (2026), arXiv:2603.18070 (Tables 1, 2, 4 & digitized Fig. EruptionEventPlot)
  - Papale (2018), Sci. Rep. 8:6838, PMC5931572 (Tables 1 & 2, Smithsonian GVP MLE rates)
  - Sulcanese, Mitri & Mastrogiuseppe (2024), Nat. Astron. 8, 973-982 (Sif Mons & Niobe Planitia)
  - Bhiravarasu et al. (2026), Nat. Astron. s41550-026-02832-7 & Filiberto et al. (2025) NTRS 20250006679
  - Ford & Pettengill (1992) / Ford et al. (1993) Magellan Muhleman backscatter law
  - Ruiz et al. (2026), Commun. Earth Environ. 7:286 (global lithospheric heat loss)
  - Tian, Tackley & Lourenco (2023), arXiv:2302.10821 (Table 2, 2D magmatic-tectonic models)
  - Herrick et al. (2026), Space Sci. Rev., PMC13862569 (Magellan & VenSAR coverage/parameters)
  - Campbell & Campbell (2022), PSJ 3:55 (Arecibo 1988-2020 polarimetric radar non-detection)
  - Wilson et al. (2024), Space Sci. Rev., PMC10997549 (SO2, 40Ar, cratering compilation)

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
    # EMBEDDED PUBLISHED CONSTANTS & DATA
    # =========================================================================
    R_VENUS_KM = 6051.8                      # km (Garcia+2026 / standard)
    A_VENUS_KM2 = 4.0 * math.pi * R_VENUS_KM**2  # 4.6023e8 km^2
    SEC_PER_YR = 3.15576e7                   # s/yr
    DAYS_PER_YR = 365.25
    RHO_BASALT_MIN = 2900.0                  # kg/m^3 (Tian+2023 Table 3)
    RHO_BASALT_NOM = 3000.0                  # kg/m^3 (Garcia+2026 mantle/melt scale)
    C_MAN = 1265.0                           # J/(kg K) (Garcia+2026 Table consttable)
    L_MELT = 320.0e3                         # J/kg     (Garcia+2026 Table consttable)
    D_H2O = 0.01                             # H2O partition coeff (Garcia+2026 consttable)

    # Papale (2018, Sci. Rep. 8:6838, PMC5931572) Table 2: MLE Poisson rates lambda (day^-1)
    # for Smithsonian GVP / LaMEVE global subaerial VEI 0..8 eruptions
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

    # Sulcanese, Mitri & Mastrogiuseppe (2024, Nat. Astron. 8, 973-982)
    A_SIF_KM2 = 30.0
    A_NIOBE_KM2 = 45.0
    H_MIN_KM = 0.003     # 3 m
    H_MAX_KM = 0.020     # 20 m
    N_VANZELST_ALL = 42.0
    N_VANZELST_INTRA = 12.0
    N_BYRNE_K = 120.0
    F_AREA_MGN_C1C3 = 0.16
    DT_MGN_C1C3_YR = 16.0 / 12.0   # Sep 1990-May 1991 to Jan-Sep 1992 (~16 months)
    E_MGN = F_AREA_MGN_C1C3 * DT_MGN_C1C3_YR

    # Garcia et al. (2026, arXiv:2603.18070) digitized EruptionEventPlot histograms
    # Calibrated to cyan lines at 3.78 and 37.8 km^3/yr & verified against Table 4
    # (N=808 runs, min=0.00060, max=6.89, mean=1.67, stdev=1.32 km^3/yr)
    edges_I = 0.0130 * 10.0 ** (0.25 * np.arange(11))       # 10 equal 0.25-dex bins [0.0130, 4.111]
    h_I = [0.003, 0.002, 0.005, 0.005, 0.010, 0.030, 0.081, 0.200, 0.389, 0.275]
    edges_II = np.geomspace(0.00060, 0.0320, 6)             # 5 equal log bins
    h_II = [0.029, 0.268, 0.437, 0.233, 0.033]
    edges_III = np.geomspace(0.93, 6.89, 11)                # 10 equal log bins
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
    # (name, eps_erupt, age_Myr, crust_km, erupt_km_per_Gyr, heat_mW_m2, fits_age_150_1000)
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
    # HELPER FUNCTIONS (TRUNCATED PARETO & MUHLEMAN/HAGFORS)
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

    # =========================================================================
    # SECTION 1: EXACT AUDIT OF SULCANESE+2024 & SIZE-SELECTION (MALMQUIST) BIAS
    # =========================================================================
    print("=========================================================================")
    print("1. AUDIT OF SULCANESE+2024 EXTRAPOLATION & SIZE-SELECTION BIAS")
    print("=========================================================================")
    V_sif_min, V_sif_max = A_SIF_KM2 * H_MIN_KM, A_SIF_KM2 * H_MAX_KM
    V_niobe_min, V_niobe_max = A_NIOBE_KM2 * H_MIN_KM, A_NIOBE_KM2 * H_MAX_KM
    sulc_min_lo, sulc_min_hi = N_VANZELST_ALL * V_sif_min, N_VANZELST_ALL * V_niobe_min
    sulc_max_lo, sulc_max_hi = N_VANZELST_ALL * V_sif_max, N_VANZELST_ALL * V_niobe_max

    assert abs(sulc_min_lo - 3.78) < 1e-12
    assert abs(sulc_min_hi - 5.67) < 1e-12
    assert abs(sulc_max_lo - 25.20) < 1e-12
    assert abs(sulc_max_hi - 37.80) < 1e-12
    print(f"Exact Sulcanese+2024 decomposition (42/yr x V_obs):")
    print(f"  Sif Mons  (30 km^2, h=3-20 m): V = [{V_sif_min:.3f}, {V_sif_max:.3f}] km^3 -> [{sulc_min_lo:.2f}, {sulc_max_lo:.1f}] km^3/yr")
    print(f"  Niobe Pl. (45 km^2, h=3-20 m): V = [{V_niobe_min:.3f}, {V_niobe_max:.3f}] km^3 -> [{sulc_min_hi:.2f}, {sulc_max_hi:.1f}] km^3/yr")

    # Papale (2018) exact GVP rate analysis
    lam_yr = PAPALE_LAM_DAY * DAYS_PER_YR
    lam_gvp_tot = float(lam_yr.sum())
    frac_012 = float(lam_yr[:3].sum() / lam_gvp_tot)
    frac_3 = float(lam_yr[3] / lam_gvp_tot)
    frac_ge4 = float(lam_yr[4:].sum() / lam_gvp_tot)
    assert abs(lam_gvp_tot - 40.530) < 0.01
    assert abs(frac_012 - 0.8720) < 0.001
    assert abs(frac_ge4 - 0.01559) < 0.0001
    print(f"\nPapale (2018) Smithsonian GVP MLE catalog:")
    print(f"  Total rate = {lam_gvp_tot:.3f} yr^-1 | VEI 0-2 (<0.01 km^3): {100*frac_012:.2f}% | VEI 3: {100*frac_3:.2f}% | VEI >=4 (>=0.1 km^3): {100*frac_ge4:.3f}%")

    bin_means = np.array([pareto_bin_mean(PAPALE_VEI_EDGES_KM3[i], PAPALE_VEI_EDGES_KM3[i + 1], ALPHA_PAPALE) for i in range(9)])
    for vmax_idx in [5, 6, 7, 8]:
        flux_gvp = float(np.sum(lam_yr[:vmax_idx + 1] * bin_means[:vmax_idx + 1]))
        flux_42 = flux_gvp * (N_VANZELST_ALL / lam_gvp_tot)
        ev_gvp = flux_gvp / float(lam_yr[:vmax_idx + 1].sum())
        print(f"  VEI <= {vmax_idx} (Vmax={PAPALE_VEI_EDGES_KM3[vmax_idx+1]:6.0f} km^3): GVP flux={flux_gvp:.3f}, 42/yr-scaled={flux_42:.3f} km^3/yr, E[V]={ev_gvp:.4f} km^3 | Sulc inflation = {sulc_min_lo/flux_42:.2f}x - {sulc_max_hi/flux_42:.1f}x")

    # Verify exact analytical Malmquist selection-bias identity: B_sel = E[V | V>=Vdet] / E[V] == B_det / S_det
    for alpha_t, vmax_t, vdet_t in [(1.95, 100.0, 0.09), (1.70, 100.0, 0.09), (1.60, 1000.0, 0.09)]:
        ev_all, _ = pareto_moments(alpha_t, 1e-4, vmax_t)
        ev_tail, _ = pareto_moments(alpha_t, vdet_t, vmax_t)
        S_t, B_t = pareto_S_B(alpha_t, 1e-4, vmax_t, vdet_t)
        assert abs((ev_tail / ev_all) - (B_t / S_t)) < 1e-10
        print(f"  Malmquist bias identity check (alpha={alpha_t}, Vmax={vmax_t:g}, Vdet={vdet_t}): E[V|V>=Vdet]/E[V] = B_det/S = {B_t/S_t:.1f}x (S={S_t:.4f}, B_det={B_t:.3f})")

    # Internal consistency test with Magellan C1-C3 exposure E_mgn = 0.2133 planet-yr
    f_in_vei3 = (0.09**(1.0 - ALPHA_PAPALE) - 0.10**(1.0 - ALPHA_PAPALE)) / (0.01**(1.0 - ALPHA_PAPALE) - 0.10**(1.0 - ALPHA_PAPALE))
    S_gvp_009 = float((lam_yr[4:].sum() + f_in_vei3 * lam_yr[3]) / lam_gvp_tot)
    print(f"\nMagellan C1-C3 exposure E_mgn = {E_MGN:.4f} planet-yr, GVP S(V>=0.09 km^3) = {S_gvp_009:.4f}:")
    for lam_tot, lbl in [(N_VANZELST_ALL, "van Zelst all (42/yr)"),
                         (N_VANZELST_INTRA, "van Zelst intraplate (12/yr)"),
                         (N_BYRNE_K, "Byrne & Krishnamoorthy (120/yr)")]:
        mu = E_MGN * lam_tot * S_gvp_009
        p_ge2 = 1.0 - stats.poisson.cdf(1, mu)
        print(f"  {lbl:32s}: mu_exp = {mu:.4f} events, P(K>=2) = {100.0*p_ge2:.3f}%")

    print("\nExposure-based Poisson inversion (k events in E_mgn = 0.2133 planet-yr):")
    for k in [0, 1, 2]:
        lo = 0.0 if k == 0 else 0.5 * stats.chi2.ppf(0.025, 2 * k) / E_MGN
        hi = 0.5 * stats.chi2.ppf(0.975, 2 * (k + 1)) / E_MGN
        ul95 = 0.5 * stats.chi2.ppf(0.95, 2 * (k + 1)) / E_MGN
        print(f"  k={k}: lambda_det MLE = {k/E_MGN:5.2f}/yr, 95% Garwood CI = [{lo:5.2f}, {hi:5.2f}]/yr, 95% 1-sided UL = {ul95:5.2f}/yr")
    # Direct observed flux for k=2:
    flux_obs_3m = (V_sif_min + V_niobe_min) / E_MGN
    flux_obs_20m = (V_sif_max + V_niobe_max) / E_MGN
    assert abs(flux_obs_3m - 1.0546875) < 1e-6
    assert abs(flux_obs_20m - 7.03125) < 1e-6
    print(f"  Direct detected flux (k=2, without sub-threshold correction): h=3 m -> {flux_obs_3m:.2f} km^3/yr; h=20 m -> {flux_obs_20m:.2f} km^3/yr")
    print(f"  Ratio Sulcanese(42/yr) / Exposure-based(9.38/yr) = {N_VANZELST_ALL/(2.0/E_MGN):.2f}x")

    # =========================================================================
    # SECTION 2: MUHLEMAN & HAGFORS VIEWING-GEOMETRY ARTIFACT THRESHOLD
    # =========================================================================
    print("\n=========================================================================")
    print("2. RADAR VIEWING-GEOMETRY ARTIFACT RESIDUALS (MUHLEMAN & HAGFORS)")
    print("=========================================================================")
    ALPHA_M_TRUE = 0.0188
    ALPHA_M_PROC = 0.0118   # Magellan processor typo (Ford & Pettengill 1992)
    BETA_M = 0.111

    def sigma_M(th_deg, beta=BETA_M, alpha=ALPHA_M_TRUE):
        th = np.deg2rad(th_deg)
        return alpha * np.cos(th) / (np.sin(th) + beta * np.cos(th)) ** 3

    # Prove exact algebraic cancellation of processor alpha error in inter-cycle ratios
    r_true = sigma_M(25.0, BETA_M, ALPHA_M_TRUE) / sigma_M(44.0, BETA_M, ALPHA_M_TRUE)
    r_proc = sigma_M(25.0, BETA_M, ALPHA_M_PROC) / sigma_M(44.0, BETA_M, ALPHA_M_PROC)
    assert abs(r_true - r_proc) < 1e-15
    print(f"Verified exact cancellation of Magellan alpha_proc=0.0118 vs 0.0188 in ratios: |diff| = {abs(r_true-r_proc):.2e}")

    # Verify analytical small-slope sensitivity derivative g_M(th) = -d ln(sigma_M)/d(th)
    def g_M(th_deg, beta=BETA_M):
        th = math.radians(th_deg)
        return math.tan(th) + 3.0 * (math.cos(th) - beta * math.sin(th)) / (math.sin(th) + beta * math.cos(th))

    def dB_slope(th1, th3, s_deg, beta=BETA_M):
        r_sig = (sigma_M(th3 - s_deg, beta) / sigma_M(th3, beta)) / (sigma_M(th1 - s_deg, beta) / sigma_M(th1, beta))
        r_area = (math.sin(math.radians(th3)) / math.sin(math.radians(th3 - s_deg))) / (
            math.sin(math.radians(th1)) / math.sin(math.radians(th1 - s_deg))
        )
        return 10.0 * math.log10(r_sig), 10.0 * math.log10(r_sig * r_area)

    # Check finite-difference derivative against analytical formula at s=0
    eps_s = 1e-5
    dsig_num = (dB_slope(44.0, 25.0, eps_s)[0] - dB_slope(44.0, 25.0, -eps_s)[0]) / (2.0 * eps_s)
    dsig_ana = (10.0 / math.log(10.0)) * (g_M(25.0) - g_M(44.0)) * (math.pi / 180.0)
    assert abs(dsig_num - dsig_ana) < 1e-8
    dtot_num = (dB_slope(44.0, 25.0, eps_s)[1] - dB_slope(44.0, 25.0, -eps_s)[1]) / (2.0 * eps_s)
    dtot_ana = dsig_ana + (10.0 / math.log(10.0)) * (1.0 / math.tan(math.radians(25.0)) - 1.0 / math.tan(math.radians(44.0))) * (math.pi / 180.0)
    assert abs(dtot_num - dtot_ana) < 1e-8
    print(f"Verified analytical slope derivative at (44->25 deg): sigma-only = +{dsig_ana:.4f} dB/deg, w/foreshort = +{dtot_ana:.4f} dB/deg")

    print("Spurious C3-vs-C1 brightening on UNCHANGED radar-facing slope s:")
    for th1, th3, lbl in [(44.0, 25.0, "Magellan C1->C3 (44->25 deg)"),
                          (42.0, 22.0, "Magellan C1->C3 (42->22 deg)"),
                          (35.0, 33.0, "Matched VERITAS/EnVision (35->33 deg)")]:
        parts = []
        for s in [2.0, 5.0, 8.0, 10.0]:
            ds, dt = dB_slope(th1, th3, s)
            parts.append(f"s={s:.0f}deg: +{ds:.2f} (+{dt:.2f} w/FS) dB")
        print(f"  {lbl:37s}: " + " | ".join(parts))

    # Scattering-law roughness mismatch (smooth unit beta_u=0.03..0.05 vs Muhleman 0.111 and rough bg 0.20)
    def dB_rough_muhleman(th1, th3, b_unit, b_ref=BETA_M):
        r = (sigma_M(th3, b_unit) / sigma_M(th3, b_ref)) / (sigma_M(th1, b_unit) / sigma_M(th1, b_ref))
        return 10.0 * math.log10(r)

    def sigma_hagfors_diff(th_deg, C_hag, rho0=0.12, A_diff=0.015):
        th = math.radians(th_deg)
        return 0.5 * rho0 * C_hag * (math.cos(th)**4 + C_hag * math.sin(th)**2)**(-1.5) + A_diff * math.cos(th)**1.5

    def dB_hagfors_contrast(th1, th3, C_u, Ad_u, C_bg, Ad_bg):
        # Relative C3/C1 brightening of unit vs surrounding background (independent of flat-planet norm!)
        r = (sigma_hagfors_diff(th3, C_u, 0.12, Ad_u) / sigma_hagfors_diff(th3, C_bg, 0.12, Ad_bg)) / (
            sigma_hagfors_diff(th1, C_u, 0.12, Ad_u) / sigma_hagfors_diff(th1, C_bg, 0.12, Ad_bg)
        )
        return 10.0 * math.log10(r)

    print("Spurious brightening from scattering-law mismatch (even at s=0 deg, tracing prior flow boundaries):")
    for th1, th3, lbl in [(44.0, 25.0, "44->25 deg"), (42.0, 22.0, "42->22 deg"), (35.0, 33.0, "35->33 deg (matched)")]:
        m_vs_avg = dB_rough_muhleman(th1, th3, 0.03, BETA_M)
        m_vs_rgh = dB_rough_muhleman(th1, th3, 0.03, 0.20)
        h_contrast = dB_hagfors_contrast(th1, th3, 200, 0.008, 12, 0.040)
        print(f"  {lbl:22s}: Muhleman(bu=0.03 vs 0.111) = {m_vs_avg:+.2f} dB | (vs bg 0.20) = {m_vs_rgh:+.2f} dB | Hagfors smooth(C=200) vs rough(C=12) = {h_contrast:+.2f} dB")

    # =========================================================================
    # SECTION 3: INDEPENDENT PLANETARY BOUNDS (THERMAL, CRATER, TIAN+23, H2O, ARECIBO)
    # =========================================================================
    print("\n=========================================================================")
    print("3. INDEPENDENT PLANETARY BOUNDS ON PRESENT EXTRUSION RATE")
    print("=========================================================================")
    dT_melt_nom = 710.0  # K (T_erupt ~1450 K - T_surf 740 K)
    q_V = RHO_BASALT_NOM * (C_MAN * dT_melt_nom + L_MELT)  # J/m^3
    P1_TW = (q_V * 1e9) / SEC_PER_YR / 1e12                # TW per (km^3/yr)
    assert abs(P1_TW - 0.11579) < 0.001
    print(f"Magma cooling enthalpy: q_V = {q_V/1e9:.3f} GJ/m^3 -> P_1 = {P1_TW:.4f} TW per (km^3/yr)")
    print(f"Mass-flux conversion: 1 km^3/yr = {RHO_BASALT_MIN*1e9:.2e}-{RHO_BASALT_NOM*1e9:.2e} kg/yr = {RHO_BASALT_MIN*1e9/SEC_PER_YR:.2e}-{RHO_BASALT_NOM*1e9/SEC_PER_YR:.2e} kg/s")

    for Q_tot, Q_bg, lbl in [(14.4, 0.0, "Ruiz+26 nominal 14.4 TW (Q_bg=0 absolute)"),
                             (16.1, 0.0, "Ruiz+26 ceiling 16.1 TW (Q_bg=0 absolute)"),
                             (14.4, 5.1, "Ruiz+26 14.4 TW minus 11 mW/m^2 quiet lid"),
                             (16.1, 5.1, "Ruiz+26 16.1 TW minus 11 mW/m^2 quiet lid"),
                             (14.4, 10.7, "Ruiz+26 14.4 TW minus 10.7 TW linear cond")]:
        vmag = (Q_tot - Q_bg) / P1_TW
        print(f"  {lbl:44s}: V_mag <= {vmag:5.1f} | eps=0.20: <= {0.20*vmag:5.2f} | eps=0.064: <= {0.064*vmag:4.2f} km^3/yr")

    # Crater retention equilibrium bounds
    v_cr_lo = A_VENUS_KM2 * 0.5 / 1000e6
    v_cr_nom = A_VENUS_KM2 * 1.0 / 500e6
    v_cr_hi = A_VENUS_KM2 * 2.0 / 240e6
    print(f"\nCrater-retention equilibrium resurfacing (A_V = {A_VENUS_KM2:.4e} km^2):")
    print(f"  [h=0.5 km, tau=1000 Myr] = {v_cr_lo:.3f} | [1.0 km, 500 Myr] = {v_cr_nom:.3f} | [2.0 km, 240 Myr] = {v_cr_hi:.3f} km^3/yr")

    # Tian, Tackley & Lourenco (2023) conversion (1 km/Gyr = A_V * 1e-9 = 0.46023 km^3/yr)
    km_gyr_to_km3_yr = A_VENUS_KM2 * 1e-9
    tian_steady_ok = [m[4] * km_gyr_to_km3_yr for m in TIAN_MODELS if m[6] and m[0] != "E20P50Pl"]
    tian_young_fail = [m[4] * km_gyr_to_km3_yr for m in TIAN_MODELS if not m[6]]
    print(f"Tian+2023 (arXiv:2302.10821) Table 2:")
    print(f"  Flagship E20P03Pl = {3.46*km_gyr_to_km3_yr:.2f} km^3/yr | All non-overturn age-matching = [{min(tian_steady_ok):.2f}, {max(tian_steady_ok):.2f}] km^3/yr")
    print(f"  All too-young (<90 Myr) models have extrusion >= {min(tian_young_fail):.2f} km^3/yr")

    # Garcia+2026 H2O melt enrichment & outgassing balance check
    enrich_II = (1.0 - (1.0 - 0.002) ** (1.0 / D_H2O)) / 0.002
    enrich_I = (1.0 - (1.0 - 0.16) ** (1.0 / D_H2O)) / 0.16
    assert abs(enrich_II - 90.72) < 0.1
    assert abs(enrich_I - 6.25) < 0.01
    # Venus Express H+ escape 1e25 s^-1 -> mol H2O/yr
    mol_h2o_ion = 0.5 * 1.0e25 * SEC_PER_YR / 6.02214076e23
    v_min_ion_1wt = (mol_h2o_ion * 0.018015) / (RHO_BASALT_NOM * 1e9 * 0.01)
    v_min_garcia_1wt = (4.5e11 * 0.018015) / (RHO_BASALT_NOM * 1e9 * 0.01)
    print(f"Garcia+2026 H2O fractional-melting enrichment: F_UM=0.002 (Type II) -> {enrich_II:.1f}x vs F_UM=0.16 (Type I) -> {enrich_I:.2f}x")
    print(f"  H2O replenishment lower bound (at 1 wt% exsolved): ion escape (1e25 H+/s) -> {v_min_ion_1wt:.2e} km^3/yr; Garcia diffusion-limited (4.5e11 mol/yr) -> {v_min_garcia_1wt:.3f} km^3/yr")

    # =========================================================================
    # SECTION 4: JOINT MULTI-CONSTRAINT BAYESIAN INVERSION & GARCIA+2026 TEST
    # =========================================================================
    print("\n=========================================================================")
    print("4. JOINT MULTI-CONSTRAINT BAYESIAN POSTERIOR & GARCIA+2026 REGIME TEST")
    print("=========================================================================")
    # Verify reconstructed Garcia+2026 ensemble matches Table 4 (Mean=1.67, SD=1.32, [0.00060, 6.89])
    ens_check = np.concatenate([sample_garcia_type(d["bins"], int(round(200000 * d["prior"]))) for d in GARCIA_TYPES.values()])
    assert abs(ens_check.mean() - 1.67) < 0.05
    assert abs(ens_check.std() - 1.32) < 0.10
    assert ens_check.min() >= 0.00059 and ens_check.max() <= 6.90
    print(f"Digitized Garcia+2026 ensemble verification (Table 4: Mean=1.67, SD=1.32, [0.00060, 6.89]):")
    print(f"  Reconstructed: Mean={ens_check.mean():.3f}, SD={ens_check.std():.3f}, Range=[{ens_check.min():.5f}, {ens_check.max():.3f}] km^3/yr")

    # Pre-draw thermal ceiling realizations from Ruiz+2026 & Garcia+2026 priors
    n_th = 25000
    Q_tot_s = np.clip(rng.normal(14.4, 0.6, n_th), 12.0, 16.5)   # Ruiz+2026 nominal 14.4, max 16.1 TW
    Q_bg_s = rng.uniform(5.1, 10.7, n_th)                        # 11 mW/m^2 quiet lid to 10.7 TW linear cond
    eps_s = 10.0 ** rng.uniform(-2.0, math.log10(0.20), n_th)    # Garcia+2026 log-uniform [0.01, 0.20]
    P1_s = rng.uniform(0.105, 0.135, n_th)                       # TW per (km^3/yr) across dT=650-900 K
    R_cap_s = eps_s * np.maximum(Q_tot_s - Q_bg_s, 0.5) / P1_s

    def lik_thermal(R_arr):
        # Vectorized chunked evaluation to keep memory small
        out = np.empty_like(R_arr, dtype=float)
        for i in range(0, len(R_arr), 500):
            chunk = R_arr[i:i + 500]
            out[i:i + 500] = np.mean(R_cap_s[:, None] >= chunk[None, :], axis=0)
        return out

    def lik_crater_eq(R_arr):
        # Log-normal equilibrium cratering likelihood: median 0.95 km^3/yr, 95% CI ~[0.24, 3.74] km^3/yr
        return np.exp(-0.5 * (np.log(R_arr / 0.95) / 0.70) ** 2)

    R_grid = np.geomspace(1e-4, 50.0, 2000)
    dlnR = math.log(R_grid[1] / R_grid[0])
    L_th_grid = lik_thermal(R_grid)
    L_cr_grid = lik_crater_eq(R_grid)

    # Pre-draw fixed samples per Garcia type for reproducible evidence integrals
    type_samples = {t: sample_garcia_type(d["bins"], 40000) for t, d in GARCIA_TYPES.items()}
    type_L_th = {t: lik_thermal(s) for t, s in type_samples.items()}
    type_L_cr = {t: lik_crater_eq(s) for t, s in type_samples.items()}

    configs = [
        ("Baseline (alpha=1.95, Vmax=100, Arecibo E=5)",         1.95, 100.0, 5.0, False),
        ("Baseline + Equilibrium Cratering",                     1.95, 100.0, 5.0, True),
        ("No-Arecibo Sensitivity (Magellan + Ruiz+26 only)",     1.95, 100.0, 0.0, False),
        ("Basaltic Tail Sensitivity (alpha=1.70, Vmax=100)",     1.70, 100.0, 5.0, False),
        ("Basaltic Tail + Equilibrium Cratering",                1.70, 100.0, 5.0, True),
        ("Mega-Flow Sensitivity (alpha=1.95, Vmax=1000)",        1.95,1000.0, 5.0, False),
    ]

    for cname, alpha, vmax, E_are, use_cr in configs:
        ev, _ = pareto_moments(alpha, 1e-4, vmax)
        S_mgn, _ = pareto_S_B(alpha, 1e-4, vmax, 0.09)
        S_are, _ = pareto_S_B(alpha, 1e-4, vmax, 1.0)
        r_mgn = S_mgn / ev
        r_are = S_are / ev
        print(f"\n--- {cname} ---")
        for k_mgn in [0, 1, 2]:
            L = stats.poisson.pmf(k_mgn, R_grid * r_mgn * E_MGN) * L_th_grid
            if E_are > 0:
                L = L * stats.poisson.pmf(0, R_grid * r_are * E_are)
            if use_cr:
                L = L * L_cr_grid
            Z = float(np.sum(L) * dlnR)
            post = L / Z
            cdf = np.cumsum(post * dlnR)
            cdf = np.clip(cdf / cdf[-1], 0.0, 1.0)
            q025 = float(R_grid[np.searchsorted(cdf, 0.025)])
            q50 = float(R_grid[np.searchsorted(cdf, 0.50)])
            q95 = float(R_grid[np.searchsorted(cdf, 0.95)])
            q975 = float(R_grid[np.searchsorted(cdf, 0.975)])
            p_gt_378 = float(max(0.0, 1.0 - cdf[np.searchsorted(R_grid, 3.78)]))
            p_gt_252 = float(max(0.0, 1.0 - cdf[np.searchsorted(R_grid, 25.2)]))
            assert p_gt_252 < 1e-4, f"Unexpected mass above 25.2 km^3/yr: {p_gt_252}"

            # Garcia+2026 Type evidences
            evid = {}
            for t, s in type_samples.items():
                Lt = stats.poisson.pmf(k_mgn, s * r_mgn * E_MGN) * type_L_th[t]
                if E_are > 0:
                    Lt = Lt * stats.poisson.pmf(0, s * r_are * E_are)
                if use_cr:
                    Lt = Lt * type_L_cr[t]
                evid[t] = float(np.mean(Lt))
            Zg = sum(GARCIA_TYPES[t]["prior"] * evid[t] for t in GARCIA_TYPES)
            pg = {t: GARCIA_TYPES[t]["prior"] * evid[t] / Zg for t in GARCIA_TYPES}
            assert abs(sum(pg.values()) - 1.0) < 1e-12
            p_low = pg["Type II"] + pg["Type II+III"]
            # Marginal Bayes factor Active (I,III,IV) vs Low-Melt (II,II+III)
            p_act_prior = GARCIA_TYPES["Type I"]["prior"] + GARCIA_TYPES["Type III"]["prior"] + GARCIA_TYPES["Type IV"]["prior"]
            p_low_prior = GARCIA_TYPES["Type II"]["prior"] + GARCIA_TYPES["Type II+III"]["prior"]
            ev_act = (GARCIA_TYPES["Type I"]["prior"] * evid["Type I"] +
                      GARCIA_TYPES["Type III"]["prior"] * evid["Type III"] +
                      GARCIA_TYPES["Type IV"]["prior"] * evid["Type IV"]) / p_act_prior
            ev_low = (GARCIA_TYPES["Type II"]["prior"] * evid["Type II"] +
                      GARCIA_TYPES["Type II+III"]["prior"] * evid["Type II+III"]) / p_low_prior
            BF_act_low = ev_act / ev_low if ev_low > 0 else float("inf")

            print(f"  k={k_mgn}: Med={q50:5.3f}, 95%CI=[{q025:6.4f}, {q975:5.2f}], 95%UL={q95:5.2f} km^3/yr | P(>3.78)={100*p_gt_378:4.1f}%, P(>25.2)={100*p_gt_252:.4f}%")
            print(f"       Garcia Post: I={100*pg['Type I']:5.1f}%, II+II/III={100*p_low:5.1f}%, III={100*pg['Type III']:4.1f}%, IV={100*pg['Type IV']:3.1f}% | BF(Act/Low)={BF_act_low:.3g}")

    # =========================================================================
    # SECTION 5: PART (ii) — COMPOUND-POISSON TRUNCATED-PARETO KYR-MYR BRIDGE
    # =========================================================================
    print("\n=========================================================================")
    print("5. PART (ii): MULTI-YEAR OBSERVATION TO KYR-MYR INTERIOR AVERAGE BRIDGE")
    print("=========================================================================")
    R_REF = 1.67  # Garcia+2026 ensemble mean (km^3/yr)

    def test_compound_poisson(R_true, alpha, vmin, vmax, vdet, E_exp, n_sim=80000):
        ev, _ = pareto_moments(alpha, vmin, vmax)
        lam_tot = R_true / ev
        S_det, B_det = pareto_S_B(alpha, vmin, vmax, vdet)
        lam_det = lam_tot * S_det
        ev_det, ev2_det = pareto_moments(alpha, vdet, vmax)
        # Analytical mean, variance, CV, and convergence exposure E_conv(eps=0.5)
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
        # Verify analytical mean agrees with Monte Carlo within 5 standard errors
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

    # Mission-design exposure theorem: E* to separate Type II ceiling (0.032) vs Type I (1.0 km^3/yr)
    print("\nMission Exposure Theorem: E* = (f_A * Delta_t)* to separate Type II (<=0.032) vs Type I (1.0 km^3/yr):")
    for alpha, vmax in [(1.95, 100.0), (1.70, 100.0), (1.95, 1000.0)]:
        ev, _ = pareto_moments(alpha, 1e-4, vmax)
        print(f"  [alpha={alpha:.2f}, Vmax={vmax:g} km^3]:")
        for vdet, lbl in [(0.003, "30 m matched SAR (V>=0.003 km^3)"),
                          (0.010, "Conservative 30 m SAR (V>=0.01 km^3)"),
                          (0.090, "Magellan-to-2030s 40 yr (V>=0.09 km^3)")]:
            S_d, _ = pareto_S_B(alpha, 1e-4, vmax, vdet)
            rpf = S_d / ev
            lam_II = 0.032 * rpf
            lam_I = 1.00 * rpf
            E_95 = E_99 = math.nan
            kc95 = kc99 = 0
            for E in np.geomspace(0.005, 50.0, 2500):
                k5 = int(stats.poisson.ppf(0.95, lam_II * E)) + 1
                p5 = 1.0 - stats.poisson.cdf(k5 - 1, lam_I * E)
                k1 = int(stats.poisson.ppf(0.99, lam_II * E)) + 1
                p1 = 1.0 - stats.poisson.cdf(k1 - 1, lam_I * E)
                if math.isnan(E_95) and p5 >= 0.95:
                    E_95, kc95 = float(E), k5
                if math.isnan(E_99) and p1 >= 0.99:
                    E_99, kc99 = float(E), k1
                    break
            # EnVision baseline requirement: 2% x 4 yr = 0.08 planet-yr
            k_env = int(stats.poisson.ppf(0.95, lam_II * 0.08)) + 1
            pow_env = 1.0 - stats.poisson.cdf(k_env - 1, lam_I * 0.08)
            assert not math.isnan(E_95) and not math.isnan(E_99)
            print(
                f"    {lbl:39s}: lam_II={lam_II:5.3f}/yr, lam_I={lam_I:5.2f}/yr | "
                f"E*(95/95)={E_95:5.3f} (k>={kc95}), E*(99/99)={E_99:6.3f} (k>={kc99}) pl-yr | EnVision(E=0.08) pow={100*pow_env:4.1f}%"
            )

    dt_run = time.perf_counter() - t0
    print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {dt_run:.2f} s.")


if __name__ == "__main__":
    main()
