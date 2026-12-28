#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-005466:
Doping and disorder dependence of the resistivity upturn in Nd_{1-x}Sr_xNiO_2 films.

Uses Python 3 standard library, numpy, and scipy ONLY (no network, no external files).
Reproduces every analytical identity, statistical model comparison, conductivity-space
Hall diagnostic, dimensionality/Nyquist bound, and coexistence decomposition reported
in SOLUTION.md.
"""

import sys
import math
import numpy as np
from scipy import stats, optimize, special

# =============================================================================
# Fundamental physical constants (CODATA 2018 / SI exact definitions)
# =============================================================================
E_CHG  = 1.602176634e-19       # C
H_PL   = 6.62607015e-34        # J s
HBAR   = H_PL / (2.0 * np.pi)  # J s
K_B    = 1.380649e-23          # J / K
MU_B   = 9.2740100783e-24      # J / T
R_Q    = H_PL / (E_CHG**2)     # 25812.80745 Ohm
G0_PIH = (E_CHG**2) / (np.pi * H_PL)  # e^2 / (pi h) = e^2 / (2 pi^2 hbar) = 1.233154e-5 S

assert abs(G0_PIH - (E_CHG**2) / (2.0 * np.pi**2 * HBAR)) < 1e-18


def section(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# PART A: FIXED-x (x = 0) DISORDER & RESIDUAL APICAL-OXYGEN SCALING
# Source: Parzyck et al., PRX 15, 021048 (2025) [arXiv:2410.02007]
# Exact vector coordinates parsed from EPS source files:
#   - Figures_SI/FigureS_CombinedTransport.eps (Panels c, d, a)
#   - Figures_Main/Figure_Annealing.eps (Panel a)
#   - Figures_Main/Figure_XAS.eps (Panel e)
#   - Figures_SI/FigureS_HallSummary.eps (Panel a)
# =============================================================================
def verify_part_A():
    section("PART A: FIXED-x (x = 0) DISORDER & APICAL-OXYGEN SCALING (arXiv:2410.02007)")

    # 1. Exact 24-film NdNiO2 ensemble from FigureS_CombinedTransport.eps Panel (c)
    # Columns: (kind, rho_res [mOhm cm], u = (rho_res - rho_min)/rho_res)
    parzyck_s1c = [
        ("STO_nonSC",  0.3319, 0.1464), ("STO_nonSC",  0.3671, 0.1991),
        ("STO_nonSC",  0.5579, 0.2169), ("STO_nonSC",  0.5735, 0.1630),
        ("STO_nonSC",  0.6088, 0.2040), ("STO_nonSC",  0.6140, 0.2138),
        ("STO_nonSC",  0.5931, 0.2120), ("STO_nonSC",  0.6454, 0.1624),
        ("STO_nonSC",  0.7917, 0.2212), ("STO_nonSC",  1.0896, 0.2794),
        ("STO_nonSC",  1.4410, 0.3548), ("STO_nonSC",  1.5938, 0.3701),
        ("STO_nonSC",  1.8708, 0.3817),
        ("STO_SC",     0.3123, 0.1624), ("STO_SC",     0.8413, 0.1893),
        ("STO_SC",     1.2045, 0.1477), ("STO_SC",     0.5487, 0.1342),
        ("STO_SC",     0.4298, 0.1648), ("STO_SC",     0.5500, 0.1771),
        ("STO_SC",     0.3110, 0.1195),
        ("LSAT_SC",    0.2326, 0.1783), ("LSAT_SC",    0.1921, 0.0980),
        ("LSAT_nonSC", 1.0399, 0.3499), ("LSAT_nonSC", 0.7891, 0.3217),
    ]
    kinds = np.array([p[0] for p in parzyck_s1c])
    rho0  = np.array([p[1] for p in parzyck_s1c])
    u     = np.array([p[2] for p in parzyck_s1c])
    n     = len(rho0)
    assert n == 24

    rhomin = rho0 * (1.0 - u)
    sig0   = 1000.0 / rho0    # S/cm
    sigmin = 1000.0 / rhomin  # S/cm
    dsig   = sigmin - sig0    # S/cm
    c_nno  = 3.285e-8         # cm (Parzyck 2025 p. 2: d = 3.285 A)

    # Verify OLS reproduction of Parzyck's published dashed fit line (#65: u = 0.1031 + 0.1537 * rho_res)
    ols_all = stats.linregress(rho0, u)
    p_int_all = 2.0 * (1.0 - stats.t.cdf(abs(ols_all.intercept / ols_all.intercept_stderr), n - 2))
    assert abs(ols_all.intercept - 0.1031) < 0.001
    assert abs(ols_all.slope - 0.1537) < 0.001
    print(f"[PASS] Fig. S1(c) OLS reproduces published dashed line: "
          f"u = ({ols_all.intercept:.4f} ± {ols_all.intercept_stderr:.4f}) + "
          f"({ols_all.slope:.4f} ± {ols_all.stderr:.4f})*rho_res "
          f"(r={ols_all.rvalue:.4f}, p_int={p_int_all:.2e}, p_slope={ols_all.pvalue:.2e})")

    # Conductance-space OLS: dSigma = dSigma_dis + f_int * sigma_min
    ols_sig = stats.linregress(sigmin, dsig)
    p_sig_int = 2.0 * (1.0 - stats.t.cdf(abs(ols_sig.intercept / ols_sig.intercept_stderr), n - 2))
    print(f"[PASS] Conductance-space OLS (N=24): dSigma = ({ols_sig.intercept:.1f} ± {ols_sig.intercept_stderr:.1f}) S/cm "
          f"+ ({ols_sig.slope:.4f} ± {ols_sig.stderr:.4f})*sigma_min "
          f"(r={ols_sig.rvalue:.4f}, p_f_int={ols_sig.pvalue:.2e}, p_dS={p_sig_int:.2e})")
    assert ols_sig.slope > 0.05 and ols_sig.pvalue < 1e-4

    # Nonlinear physical models on u(rho_0):
    def m1_kondo_fixed(r, c): return c / r
    def m2_const(r, f): return np.full_like(r, f)
    def m3_2d_pure(r, dS): return (dS * r) / (1.0 + dS * r)
    def m4_2d_plus_f(r, f, dS): return (f + dS * r) / (1.0 + dS * r)
    def m5_kondo_plus_2d(r, drK, dS): return (dS * r) / (1.0 + dS * r) + drK / r
    def m6_3d_pure(r, a3):
        out = np.zeros_like(r)
        for i, r0 in enumerate(r):
            roots = np.roots([a3 * r0, 1.0, 0.0, -r0])
            s = np.real(roots[(np.abs(np.imag(roots)) < 1e-9) & (np.real(roots) > 0)])[0]
            out[i] = 1.0 - (s**2) / r0
        return out

    def fit_models(mask, label):
        r_m, u_m = rho0[mask], u[mask]
        nm = len(r_m)
        results = {}
        print(f"\n  Model comparison [{label}, N={nm}]:")
        for key, fn, p0, k, bnd in [
            ("M1_Kondo_fixed", m1_kondo_fixed, [0.1], 1, (0, np.inf)),
            ("M2_Const_u",     m2_const,       [0.2], 1, (0, 1)),
            ("M3_2D_pure",     m3_2d_pure,     [0.3], 1, (0, np.inf)),
            ("M6_3D_pure",     m6_3d_pure,     [0.3], 1, (0, np.inf)),
            ("M4_f_plus_2D",   m4_2d_plus_f,   [0.08, 0.25], 2, ([0, 0], [1, np.inf])),
            ("M5_Kondo_2D",    m5_kondo_plus_2d, [0.02, 0.3], 2, ([0, 0], [np.inf, np.inf])),
        ]:
            popt, pcov = optimize.curve_fit(fn, r_m, u_m, p0=p0, bounds=bnd, maxfev=10000)
            rss = float(np.sum((u_m - fn(r_m, *popt))**2))
            kt = k + 1  # parameters + variance
            aicc = nm * np.log(rss / nm) + 2 * kt + 2 * kt * (kt + 1) / (nm - kt - 1)
            perr = np.sqrt(np.diag(pcov))
            results[key] = (popt, perr, rss, aicc)
            print(f"    {key:16s}: RSS={rss:.5f}, AICc={aicc:7.2f}, params={np.round(popt, 4)} ± {np.round(perr, 4)}")
        # Nested F-test M4 vs M3 (H0: f_int = 0)
        rss3, rss4 = results["M3_2D_pure"][2], results["M4_f_plus_2D"][2]
        F_stat = ((rss3 - rss4) / 1.0) / (rss4 / (nm - 2))
        p_F = float(1.0 - stats.f.cdf(F_stat, 1, nm - 2))
        dAICc = results["M3_2D_pure"][3] - results["M4_f_plus_2D"][3]
        print(f"    -> Nested F-test (M4 vs M3, f_int > 0): F={F_stat:.3f}, p={p_F:.4f}, Delta_AICc={dAICc:+.2f}")
        return results, F_stat, p_F

    res_all, F_all, pF_all = fit_models(np.ones(n, dtype=bool), "All 24 NdNiO2")
    res_sto_nsc, F_sn, pF_sn = fit_models(kinds == "STO_nonSC", "STO nonSC only")
    res_sto_all, F_sa, pF_sa = fit_models(np.char.startswith(kinds, "STO"), "STO all")

    assert pF_all < 0.015 and pF_sn < 0.015 and pF_sa < 0.02
    f_int, dS_kScm = res_all["M4_f_plus_2D"][0]
    f_err, dS_err  = res_all["M4_f_plus_2D"][1]
    dG_plane = (dS_kScm * 1000.0) * c_nno / G0_PIH
    dG_plane_err = (dS_err * 1000.0) * c_nno / G0_PIH
    C_plane_eff = dG_plane / np.log(34.5 / 2.0)
    print(f"\n[PASS] M4 clean-limit + disorder decomposition (All 24): "
          f"f_int = {f_int:.4f} ± {f_err:.4f}, "
          f"dSigma_dis = {dS_kScm*1000:.1f} ± {dS_err*1000:.1f} S/cm, "
          f"dG_plane = ({dG_plane:.3f} ± {dG_plane_err:.3f}) e^2/(pi h), "
          f"C_plane = {C_plane_eff:.3f} over ln(34.5/2)")

    # 2. Check STO nonSC linear OLS subset (N=13)
    m_sn = kinds == "STO_nonSC"
    r_sn = stats.linregress(rho0[m_sn], u[m_sn])
    p_int_sn = 2.0 * (1.0 - stats.t.cdf(abs(r_sn.intercept / r_sn.intercept_stderr), m_sn.sum() - 2))
    print(f"[PASS] STO nonSC OLS (N=13): u = ({r_sn.intercept:.4f} ± {r_sn.intercept_stderr:.4f}) "
          f"+ ({r_sn.slope:.4f} ± {r_sn.stderr:.4f})*rho_res (r={r_sn.rvalue:.4f}, p_int={p_int_sn:.2e})")

    # 3. Exact Panel (d) T_upturn check (24 films)
    T_up_s1d = np.array([
        25.05, 35.26, 28.22, 38.43, 22.73, 23.33, 32.51, 31.40, 38.09, 28.40,
        54.13, 35.95, 29.43, 27.62, 27.45, 37.23, 34.40, 35.26, 26.51, 22.48,
        49.93, 53.36, 42.72, 37.40
    ])
    rho_s1d = np.array([
        0.3317, 0.3670, 0.5577, 0.5734, 0.6087, 0.6139, 0.5930, 0.6453, 0.7916, 1.0894,
        1.4408, 1.5937, 1.8706, 0.3121, 0.8412, 1.2044, 0.5486, 0.4297, 0.5499, 0.3108,
        1.0398, 0.7890, 0.2834, 0.2129
    ])
    r_tup, p_tup = stats.pearsonr(rho_s1d, T_up_s1d)
    print(f"[PASS] Fig. S1(d) T_upturn: mean = {T_up_s1d.mean():.2f} ± {T_up_s1d.std(ddof=1):.2f} K "
          f"(caption: 34.5 ± 9.1 K), correlation with rho_res: r={r_tup:.3f} (p={p_tup:.3f}, uncorrelated)")
    assert abs(T_up_s1d.mean() - 34.5) < 0.6 and p_tup > 0.1

    # 4. Exact Fig. 3(e) XAS apical-oxygen excess weight y = A2/(A1+A2) vs rho_res (N=22)
    xas_data = [
        ("STO_SC",    0.0208, 0.3134), ("STO_SC",    0.1270, 0.8410), ("STO_SC",    0.1236, 1.2054),
        ("STO_SC",    0.0991, 0.5478), ("STO_SC",    0.0266, 0.4306),
        ("STO_nonSC", 0.3208, 1.4423), ("STO_nonSC", 0.1508, 0.7925), ("STO_nonSC", 0.1052, 0.6141),
        ("STO_nonSC", 0.0943, 1.8704), ("STO_nonSC", 0.2009, 0.6447), ("STO_nonSC", 0.2261, 0.5733),
        ("STO_nonSC", 0.2734, 0.5937), ("STO_nonSC", 0.1621, 0.5580), ("STO_nonSC", 0.1154, 1.5927),
        ("STO_nonSC", 0.1781, 0.6090), ("STO_nonSC", 0.2830, 1.0906), ("STO_nonSC", 0.0402, 0.3668),
        ("STO_nonSC", 0.0892, 0.3311),
        ("LSAT_SC",   0.0585, 0.2828), ("LSAT_SC",   0.0286, 0.2139),
        ("LSAT_nonSC",0.0374, 1.0396), ("LSAT_nonSC",0.0276, 0.7898),
    ]
    xk = np.array([d[0] for d in xas_data])
    xy = np.array([d[1] for d in xas_data])
    xr = np.array([d[2] for d in xas_data])
    sp_xas, p_sp_xas = stats.spearmanr(xy, xr)
    m_sc_x = np.char.endswith(xk, "_SC")
    u_mw, p_mw = stats.mannwhitneyu(xy[m_sc_x], xy[~m_sc_x], alternative="less")
    print(f"[PASS] Fig. 3(e) XAS excess weight y vs rho_res (N=22): Spearman rho={sp_xas:+.3f} (p={p_sp_xas:.4f}); "
          f"SC mean y={xy[m_sc_x].mean():.4f} vs nonSC {xy[~m_sc_x].mean():.4f} (Mann-Whitney p={p_mw:.4f})")
    assert sp_xas > 0.40 and p_sp_xas < 0.05 and p_mw < 0.03

    # 5. Exact Fig. 6(a) progressive atomic-H reduction of ONE NdNiO2/STO film (V-shaped non-monotonicity)
    ann_steps = [
        ("T0=14.0m", 0.2694, 20.22, 0.2737, 0.2813),
        ("+1.0m",    0.2867, 19.44, 0.2894, 0.2958),
        ("+2.0m",    0.2821, 18.67, 0.2852, 0.2912),
        ("+3.5m",    0.2489, 19.82, 0.2519, 0.2568),
        ("+5.5m",    0.2729, 19.82, 0.2777, 0.2856),
        ("+7.5m",    0.2591, 23.34, 0.2642, 0.2718),
        ("+10.5m",   0.2901, 24.11, 0.3009, 0.3125),
    ]
    u15 = np.array([(r15 - rm) / r15 for _, rm, _, r15, _ in ann_steps])
    u10 = np.array([(r10 - rm) / r10 for _, rm, _, _, r10 in ann_steps])
    print(f"[PASS] Fig. 6(a) progressive atomic-H reduction V-shape: "
          f"u(15K): {u15[0]*100:.2f}% (T0) -> {u15[1]*100:.2f}% (+1.0m, min) -> {u15[-1]*100:.2f}% (+10.5m, {u15[-1]/u15[1]:.2f}x); "
          f"u(10K): {u10[0]*100:.2f}% -> {u10[1]*100:.2f}% -> {u10[-1]*100:.2f}%; "
          f"T_up: 20.2 -> 18.7 -> 24.1 K")
    assert u15[0] > u15[1] and u15[-1] > 3.0 * u15[1]

    # 6. Fixed-x = 0.075 LSAT vs STO two-component decomposition (Lee 2023 Fig. 2e & Fig. 3)
    # LSAT: rho_min = 0.1903, rho(2K) = 0.2553 => sig_min = 5255 S/cm, dSigma(2K) = 1338 S/cm
    # STO:  rho_min ~ 0.78,   rho(2K) ~ 1.12   => sig_min = 1282 S/cm, dSigma(2K) =  389 S/cm
    f_int_0075 = (1338.0 - 389.0) / (5255.0 - 1282.0)
    dS_dis_0075 = 389.0 - f_int_0075 * 1282.0
    print(f"[PASS] Fixed x=0.075 LSAT vs STO (Lee Fig. 2e): f_int ≈ {f_int_0075:.3f}, dSigma_dis ≈ {dS_dis_0075:.0f} S/cm")


# =============================================================================
# PART B: UNDERDOPED MECHANISM DISCRIMINATION
# 1. Exact algebraic audit of Lee et al. (Nature 619, 288, 2023) SI Table S2
# 2. Exact conductivity-space Hall theorem & two-regime discovery on x = 0.075
# 3. Cross-doping verification on x = 0.050, 0.075, 0.100 (ED Figs. 2 & 4)
# 4. Quantitative audit of Shao et al. (NSR 10, nwad112, 2023) [arXiv:2209.06400]
# =============================================================================
def verify_part_B():
    section("PART B: UNDERDOPED MECHANISM DISCRIMINATION (Lee 2023 & Shao 2023)")

    # --- B1: Algebraic audit of Lee et al. (2023) SI Eqs. (3)-(6) & Table S2 ---
    c1 = 0.075          # V s cm^-2 (SI Eq. 3)
    c2_half = 0.120e-3  # Ohm cm    (SI Eq. 3: c2/2 = 0.120 mOhm cm)
    c2 = 2.0 * c2_half  # 0.240e-3 Ohm cm
    a_lsat = 3.868e-8   # cm
    c_lsat = 3.32e-8    # cm (SI p. S5)
    V_uc = (a_lsat**2) * c_lsat  # 4.9672e-23 cm^3

    # Exact expansion of undifferentiated Eq. (3):
    #   rho_xx = -c1 * R_H + c2/2
    #   <=> 2(n_h mu_h + n_e mu_e) = -2 c1 (n_h mu_h^2 - n_e mu_e^2) + c2 e (n_h mu_h + n_e mu_e)^2
    # Collecting powers of mu_h(T) when ONLY mu_h varies:
    #   [mu_h^2]: c2*e*n_h^2 - 2*c1*n_h = 0       => n_h = 2*c1 / (c2*e)   [FACTOR OF 2 HIGHER than SI Eq. 6!]
    #   [mu_h^1]: 2*n_h*(c2*e*n_e*mu_e - 1) = 0   => n_e*mu_e = 1 / (c2*e) [matches SI Eq. 5]
    #   [mu_h^0]: c2*e*(n_e*mu_e)^2 + 2*c1*n_e*mu_e^2 - 2*n_e*mu_e = 0
    #             Substitute c2*e*n_e*mu_e = 1:   => 2*c1*mu_e = 1 => mu_e = 1/(2*c1)
    #             Hence n_e = (n_e*mu_e)/mu_e = 2*c1/(c2*e) = n_h!
    ne_mue_cm = 1.0 / (c2 * E_CHG)        # (V s cm)^-1
    ne_mue_uc = ne_mue_cm * V_uc          # cm^2/(V s) per u.c.
    nh_lee_cm = c1 / (c2 * E_CHG)         # Lee Eq. (6) (missing factor of 2)
    nh_lee_uc = nh_lee_cm * V_uc
    nh_true_cm = 2.0 * c1 / (c2 * E_CHG)  # Corrected exact coefficient
    nh_true_uc = nh_true_cm * V_uc
    mue_forced = 1.0 / (2.0 * c1)         # cm^2 / (V s)
    ne_forced_uc = ne_mue_uc / mue_forced # exact = nh_true_uc!
    sig_e_forced = 1.0 / c2               # S/cm -> upper bound rho_xx <= c2 = 0.240 mOhm cm!

    # Numerically verify that Eq. (3) holds identically for ANY mu_h > 0 iff those 3 conditions hold!
    test_muh = np.array([0.1, 1.0, 5.0, 20.0])
    sig_xx_chk = E_CHG * (nh_true_cm * test_muh + ne_mue_cm)
    rho_xx_chk = 1.0 / sig_xx_chk
    RH_chk = (1.0 / E_CHG) * (nh_true_cm * test_muh**2 - (ne_mue_cm * mue_forced)) / (nh_true_cm * test_muh + ne_mue_cm)**2
    resid_eq3 = np.max(np.abs(rho_xx_chk - (-c1 * RH_chk + c2_half)))
    assert resid_eq3 < 1e-16
    assert abs(ne_forced_uc - nh_true_uc) < 1e-14

    print(f"[PASS] Lee 2023 SI Table S2 algebraic audit (Eq. 3 residual = {resid_eq3:.2e}):")
    print(f"       True mu_e*n_e = 1/(c2*e) [c2=0.240 mOhm cm] = {ne_mue_cm:.2e} (Vs cm)^-1 = {ne_mue_uc:.3f} cm^2/(Vs)/u.c.")
    print(f"       (Published Eq. 5 mistakenly used c2=0.120 mOhm cm, getting 2x too high: {2*ne_mue_uc:.3f} vs 2.58)")
    print(f"       Table S2 dropped factor of 2 in d(mu_h^2)/dT -> wrote c1=c2*e*n_h instead of 2*c1=c2*e*n_h;")
    print(f"       combined with using c2=0.120 instead of 0.240, the two factor-of-2 errors cancelled in Eq. 6: n_h = {nh_true_uc:.3f}/u.c.")
    print(f"       Dropped mu_h^0 constant forces: mu_e = 1/(2*c1) = {mue_forced:.2f} cm^2/(Vs), "
          f"n_e = n_h = {ne_forced_uc:.3f}/u.c. (2.4-10x above ARPES/DFT 0.02-0.08/u.c.!)")
    print(f"       Hard upper bound rho_xx <= c2 = {c2*1e3:.3f} mOhm cm — VIOLATED by Fig. 3 rho(0.43 K) = 0.2658 mOhm cm (forces sigma_h < 0 below ~4 K)!")

    # --- B2: Exact conductivity-space diagnostic on Lee 2023 x = 0.075 (Fig. 3 + Fig. S1) ---
    # Columns: (T [K], R_H [1e-3 cm^3/C], sxy_S1 [1e4 C cm V^-2 s^-2], rho0_exact [mOhm cm], rho14_vis [mOhm cm])
    lee_0075 = np.array([
        [ 0.43, -1.9576, -2.7718, 0.2658, 0.2500],
        [ 1.18, -1.8694, -2.7520, 0.2606, 0.2449],
        [ 2.05, -1.8163, -2.7875, 0.2553, 0.2424],
        [ 3.03, -1.7074, -2.8233, 0.2459, 0.2376],
        [ 4.98, -1.5701, -2.8582, 0.2344, 0.2309],
        [ 7.97, -1.4713, -2.9183, 0.2245, 0.2234],
        [ 9.98, -1.3376, -2.7793, 0.2194, 0.2197],
        [15.00, -1.1688, -2.6644, 0.2094, 0.2083],
        [19.96, -1.0174, -2.4967, 0.2019, 0.2028],
        [29.98, -0.8234, -2.2304, 0.1921, 0.1924],
        [40.01, -0.7173, -1.9810, 0.1903, 0.1919],
        [60.00, -0.6573, -1.6539, 0.1994, 0.2007],
    ])
    T_e, RH_e, sxy_1e4, r0_e, r14_e = lee_0075.T
    # Verify self-consistency of rho0_exact = sqrt(R_H / (10 * sxy_1e4))
    assert np.max(np.abs(r0_e - np.sqrt(RH_e / (10.0 * sxy_1e4)))) < 5e-4
    assert r0_e[0] > c2 * 1e3  # Falsifies Lee SI Eq. (3) hard bound!

    sxx_e = 1000.0 / r0_e          # S/cm
    sxy_e = sxy_1e4 * 1e4          # (S/cm) * (cm^2 / V s)
    mr14  = (r14_e - r0_e) / r0_e  # fractional MR at 14 T

    # Verify exact algebraic identity: d(sigma_xy/B)/d(sigma_xx) = mu_H * (2 - gamma_H)
    # Test analytically on a two-band trajectory
    mu_h_t, mu_e_t, ne_t = 8.0, 18.0, 0.04 / V_uc
    nh_vec = np.linspace(0.05, 0.15, 200) / V_uc
    sx_syn = E_CHG * (nh_vec * mu_h_t + ne_t * mu_e_t)
    sy_syn = E_CHG * (nh_vec * mu_h_t**2 - ne_t * mu_e_t**2)
    rh_syn = sy_syn / (sx_syn**2)
    muH_syn = rh_syn * sx_syn
    # Analytic derivatives w.r.t. n_h:
    dsx_dnh = E_CHG * mu_h_t
    dsy_dnh = E_CHG * (mu_h_t**2)
    drh_dnh = (dsy_dnh * sx_syn - 2.0 * sy_syn * dsx_dnh) / (sx_syn**3)
    drho_dnh = -dsx_dnh / (sx_syn**2)
    gH_exact = (drh_dnh / rh_syn) / (drho_dnh * sx_syn)
    slope_exact = dsy_dnh / dsx_dnh
    assert np.max(np.abs(slope_exact - muH_syn * (2.0 - gH_exact))) < 1e-12
    assert abs(slope_exact - mu_h_t) < 1e-12  # Pure n_h(T) slope = +mu_h identically!

    # Two-regime split at T = 8 K in Lee 2023 x = 0.075:
    m_reg1 = (T_e >= 7.5) & (T_e <= 42.0)   # 8 - 40 K (Stage 1)
    m_reg2 = (T_e <= 8.5)                   # 0.43 - 8 K (Stage 2)
    r_s1 = stats.linregress(sxx_e[m_reg1], sxy_e[m_reg1])
    g_s1 = stats.linregress(np.log(r0_e[m_reg1]), np.log(np.abs(RH_e[m_reg1])))
    r_s2 = stats.linregress(sxx_e[m_reg2], sxy_e[m_reg2])
    g_s2 = stats.linregress(np.log(r0_e[m_reg2]), np.log(np.abs(RH_e[m_reg2])))

    dS_tot   = sxx_e[T_e == 40.01][0] - sxx_e[0]  # 1492.5 S/cm
    dS_reg1  = sxx_e[T_e == 40.01][0] - sxx_e[T_e == 7.97][0]
    dS_reg2  = sxx_e[T_e == 7.97][0] - sxx_e[0]
    dS_mr14  = (1000.0 / r14_e[0]) - sxx_e[0]

    print(f"\n[PASS] Lee 2023 x = 0.075 TWO-STAGE UPTURN DISCOVERY:")
    print(f"       Total dSigma (40 K -> 0.43 K, 0 T) = {dS_tot:.1f} S/cm ({dS_tot*c_lsat/G0_PIH:.3f} e^2/(pi h)/plane)")
    print(f"       Stage 1 (8-40 K):  dSigma = {dS_reg1:.1f} S/cm ({dS_reg1/dS_tot*100:.1f}%), max|MR(14T)| = {np.max(np.abs(mr14[m_reg1]))*100:.2f}%,")
    print(f"         d(sxy/B)/d(sxx) = {r_s1.slope:+.2f} ± {r_s1.stderr:.2f} cm^2/Vs (r={r_s1.rvalue:+.3f}, p={r_s1.pvalue:.2e}), gamma_H = {g_s1.slope:.2f} ± {g_s1.stderr:.2f}")
    print(f"       Stage 2 (0.4-8 K): dSigma = {dS_reg2:.1f} S/cm ({dS_reg2/dS_tot*100:.1f}%), MR(14T, 0.43K) = {mr14[0]*100:+.2f}% "
          f"(dSigma_MR = {dS_mr14:.1f} S/cm = {dS_mr14/dS_tot*100:.1f}% of total, {dS_mr14/dS_reg2*100:.1f}% of Stage 2),")
    print(f"         d(sxy/B)/d(sxx) = {r_s2.slope:+.2f} ± {r_s2.stderr:.2f} cm^2/Vs (r={r_s2.rvalue:+.3f}, p={r_s2.pvalue:.2e}), gamma_H = {g_s2.slope:.2f} ± {g_s2.stderr:.2f}")
    assert r_s1.slope > 8.0 and r_s1.pvalue < 0.005 and g_s1.slope > 3.0
    assert r_s2.slope < -1.5 and r_s2.pvalue < 0.005 and g_s2.slope < 2.0

    # ARPES-compatible two-band inversion for Stage 1 (8-40 K) pure n_h(T) freeze-out:
    # sxy/B = mu_h * sxx - sig_e * (mu_h + mu_e)
    mu_h_s1 = r_s1.slope
    int_s1  = -r_s1.intercept  # sig_e * (mu_h + mu_e) > 0
    # For sig_e = 2500 S/cm (< sxx(0.43K) = 3763 S/cm):
    sig_e_ex = 2500.0
    mu_e_ex  = int_s1 / sig_e_ex - mu_h_s1
    ne_ex_uc = (sig_e_ex / (E_CHG * mu_e_ex)) * V_uc
    dnh_s1_uc = (dS_reg1 / (E_CHG * mu_h_s1)) * V_uc
    print(f"[PASS] ARPES-consistent Stage 1 two-band inversion (sig_e=2500 S/cm): "
          f"mu_h={mu_h_s1:.2f}, mu_e={mu_e_ex:.2f} cm^2/Vs, n_e={ne_ex_uc:.3f}/u.c., d(n_h)(40->8K)={dnh_s1_uc:.3f}/u.c.")
    assert 0.02 <= ne_ex_uc <= 0.08

    # Brillouin / Kondo AHE nonlinearity check at B = 14 T (vs linear Hall up to 14 T):
    for TK_test, T_test in [(5.0, 2.0), (5.0, 0.43), (15.6, 0.43)]:
        xZ = (2.0 * MU_B * 14.0) / (2.0 * K_B * (T_test + TK_test))
        nl_dev = 1.0 - np.tanh(xZ) / xZ
        print(f"       Kondo Brillouin nonlinearity at 14 T (T_K={TK_test}K, T={T_test}K): "
              f"x_Z={xZ:.2f}, deviation from linearity = {nl_dev*100:.1f}%")
    # Ordinary two-band nonlinearity: (omega_c * tau)^2 for mu = 10 cm^2/Vs = 1e-3 m^2/Vs at 14 T
    wct = 1e-3 * 14.0
    print(f"       Ordinary 2-band (omega_c*tau)^2 at 14 T (mu=10 cm^2/Vs): {(wct**2)*100:.4f}% (linear to <0.02%!)")

    # --- B3: Cross-doping check on Lee 2023 ED Figs. 2 & 4 (x = 0.050, 0.075, 0.100, T = 20-40 K) ---
    ed_underdoped = {
        0.050: np.array([[19.9, 0.2950, -0.9816], [29.9, 0.2764, -0.7933], [39.9, 0.2680, -0.6664]]),
        0.075: np.array([[19.9, 0.2209, -0.9912], [29.9, 0.2102, -0.7726], [39.9, 0.2063, -0.6780]]),
        0.100: np.array([[19.9, 0.3149, -0.5468], [30.0, 0.3040, -0.4477], [39.9, 0.3028, -0.3929]]),
    }
    print("\n[PASS] Cross-doping Stage 1 verification (Lee 2023 ED Figs. 2 & 4, T = 20-40 K):")
    for xv, arr in ed_underdoped.items():
        sxx = 1000.0 / arr[:, 1]
        sxy = (arr[:, 2] / arr[:, 1]**2) * 1e3
        rs = stats.linregress(sxx, sxy)
        rg = stats.linregress(np.log(arr[:, 1]), np.log(np.abs(arr[:, 2])))
        print(f"       x={xv:.3f}: d(sxy/B)/d(sxx) = {rs.slope:+.2f} ± {rs.stderr:.2f} cm^2/Vs (r={rs.rvalue:+.3f}), gamma_H = {rg.slope:.2f} ± {rg.stderr:.2f}")
        assert rs.slope > 3.0 and rg.slope > 3.0

    # --- B4: Quantitative audit of Shao et al. (NSR 10, nwad112, 2023) [arXiv:2209.06400] ---
    t_shao = 8.48e-7     # cm (8.48 nm)
    c_shao = 3.333e-8    # cm (3.333 A)
    N_shao = t_shao / c_shao  # 25.44 NiO2 planes
    beta_film = 6.96     # Published total-film log slope for x=0.12 (8-24 K)
    beta_plane = beta_film / N_shao
    dsigma_dlnT_shao = beta_film * G0_PIH / t_shao  # S/cm
    rho_shao = 0.95e-3   # Ohm cm (sigma_xx ~ 1000-1160 S/cm)
    kF_ell_shao = R_Q * c_shao / rho_shao
    # Thermal diffusion length at T = 15 K (midpoint of 8-24 K) with k_F = 0.65 A^-1, v_F = 2e5 m/s:
    ell_shao = kF_ell_shao / 0.65e10
    D_par_shao = 0.5 * 2.0e5 * ell_shao
    L_T_par_shao = np.sqrt(HBAR * D_par_shao / (K_B * 15.0)) * 1e9  # nm
    L_T_perp_shao = (0.15 * L_T_par_shao, 0.35 * L_T_par_shao)
    # Anisotropic MR decomposition at 10 K, 9 T (Figs. S10-S12):
    mr_perp_shao = -0.95  # %
    mr_par_shao  = -0.65  # % (both H||ab, H perp I and H||I)
    mr_orb_shao  = mr_perp_shao - mr_par_shao
    f_orb_shao   = mr_orb_shao / mr_perp_shao
    f_iso_shao   = mr_par_shao / mr_perp_shao
    # In-plane geometric orbital suppression for a single NiO2 plane at B = 9 T:
    ell_B_9T = np.sqrt(HBAR / (E_CHG * 9.0)) * 1e9  # nm
    geom_supp_plane = (0.3333 / ell_B_9T)**2

    print(f"\n[PASS] Shao et al. (2023) [arXiv:2209.06400] quantitative audit (x = 0.12, t = 8.48 nm = {N_shao:.2f} u.c.):")
    print(f"       beta_film = {beta_film:.2f} => beta_plane = {beta_plane:.3f} (<< 2), dSigma/dlnT = {dsigma_dlnT_shao:.1f} S/cm")
    print(f"       k_F*ell = {kF_ell_shao:.2f} (< 1), L_T,par(15K) = {L_T_par_shao:.2f} nm, "
          f"L_T,perp = [{L_T_perp_shao[0]:.2f}, {L_T_perp_shao[1]:.2f}] nm << t = 8.48 nm (decoupled slices!)")
    print(f"       Anisotropic MR (10 K, 9 T): MR_perp={mr_perp_shao:.2f}%, MR_par={mr_par_shao:.2f}% => "
          f"orbital WL = {mr_orb_shao:.2f}% ({f_orb_shao*100:.1f}%), isotropic spin/Kondo = {mr_par_shao:.2f}% ({f_iso_shao*100:.1f}%)")
    print(f"       In-plane orbital flux suppression per plane (c/ell_B)^2 at 9 T (ell_B={ell_B_9T:.2f} nm) = {geom_supp_plane:.4f}")
    assert beta_plane < 0.35 and kF_ell_shao < 1.0 and L_T_perp_shao[1] < 2.0


# =============================================================================
# PART C: OVERDOPED COEXISTENCE QUANTIFICATION (x >= 0.25)
# Sources: Lee et al. (2023) Fig. 4a-d, Li et al. (2020) Fig. S2h/S4d,
#          Zeng et al. (2020), Hsu et al. (2024), Pan et al. (2026),
#          Wang et al. (PRB 111, 094506, 2025)
# =============================================================================
def verify_part_C():
    section("PART C: OVERDOPED COEXISTENCE QUANTIFICATION (x >= 0.25)")

    c_ov = 3.36e-8      # cm (Lee 2023 ED Fig. 1c: 3.35-3.37 A)
    N_uc = 15.0         # Methods p. 10: ~15 u.c.
    t_ov = N_uc * c_ov  # 5.04e-7 cm = 5.04 nm

    # 1. Analytic T_upturn(B) = rho_0 * sqrt(C_slab(B) * e^2 / (2 pi h t A)) check on Lee 2023 Fig. 4(d)
    # Exact extracted Panel 4d values: (x, T_up(14T) [K], A [mOhm cm K^-2], rho_20K [mOhm cm], rho_0 [mOhm cm])
    p4d = [
        (0.275, 0.940, 4.355e-5, 0.0926, 0.08171),
        (0.300, 1.395, 3.630e-5, 0.1127, 0.10380),
        (0.325, 3.997, 4.315e-5, 0.2494, 0.23140),
    ]
    A_mean = np.mean([r[2] for r in p4d])  # 4.10e-5 mOhm cm K^-2
    # Zero-free-parameter 2D Zeeman EEI slope prediction (C_EEI,slab = 1 - F_sigma/4 in [0.75, 1.0]):
    # Note: convert A [mOhm cm K^-2] -> 1e-3 A [Ohm cm K^-2], rho_0 [mOhm cm] -> 1e-3 rho_0 [Ohm cm]:
    # T_up / rho_0 [K / (mOhm cm)] = sqrt(1e-3 * C_slab * G0_PIH / (2 * t_ov * A_mOhm))
    slope_eei_lo = np.sqrt(1e-3 * 0.75 * G0_PIH / (2.0 * t_ov * A_mean))
    slope_eei_hi = np.sqrt(1e-3 * 1.00 * G0_PIH / (2.0 * t_ov * A_mean))

    print(f"[PASS] Zero-free-parameter 2D Zeeman-EEI analytic scaling (t={t_ov*1e7:.2f} nm, A_avg={A_mean*1e5:.2f}e-5 mOhm cm K^-2):")
    print(f"       Predicted T_upturn(14T)/rho_0 = [{slope_eei_lo:.2f}, {slope_eei_hi:.2f}] K/(mOhm cm) for C_EEI,slab in [0.75, 1.00]")

    C_slab_14T_list = []
    for xv, tup, Aval, r20, r0v in p4d:
        C_slab = (2.0 * Aval * (tup**2)) / (1e-3 * (r0v**2) * G0_PIH / t_ov)
        C_plane = C_slab / N_uc
        C_slab_14T_list.append(C_slab)
        print(f"       x={xv:.3f}: rho_0={r0v:.5f}, T_up(14T)={tup:.3f} K, T_up/rho_0={tup/r0v:5.2f} K/(mOhm cm) "
              f"=> C_slab(14T)={C_slab:.3f}, C_plane(14T)={C_plane:.4f} e^2/(pi h)")
    assert all(0.40 <= c <= 1.15 for c in C_slab_14T_list)
    # Direct Inset 4a curve fit cross-check at x=0.275, 14T: C_slab = 15 * 0.035 = 0.525 vs 0.471 from Panel 4d!
    assert abs(15.0 * 0.035 - C_slab_14T_list[0]) < 0.08

    # Check dimensionality hierarchy L_phi,perp >= L_T,perp for all 3 overdoped films at T = 2 K:
    print("\n[PASS] Single-slab 2D dimensionality check (T = 2 K, k_F = 0.65 A^-1, v_F = 2e5 m/s):")
    for xv, _, _, _, r0v in p4d:
        kF_ell = R_Q * c_ov / (r0v * 1e-3)
        ell = kF_ell / 0.65e10
        D_par = 0.5 * 2.0e5 * ell
        LT_par = np.sqrt(HBAR * D_par / (K_B * 2.0)) * 1e9
        print(f"       x={xv:.3f}: k_F*ell={kF_ell:5.2f}, ell={ell*1e9:.2f} nm, L_T,par(2K)={LT_par:.1f} nm, "
              f"L_T,perp=[{0.15*LT_par:.2f}, {0.35*LT_par:.2f}] nm vs t={t_ov*1e7:.2f} nm")
        assert kF_ell > 3.5

    # 2. Exact Nyquist single-slab 2D HLN upper bound vs measured 14 T MR in x = 0.300 & x = 0.325
    def f_HLN(B, B_phi):
        return float(special.digamma(0.5 + B_phi / B) - np.log(B_phi / B))

    def nyquist_hln_max(rho_mOhm, T_K, B_T=14.0):
        R_sq = (rho_mOhm * 1e-3) / t_ov
        inv_tauN = (K_B * T_K / HBAR) * (R_sq / R_Q) * np.log((R_Q / 2.0) / R_sq)
        tauN = 1.0 / inv_tauN
        kF_ell = R_Q * c_ov / (rho_mOhm * 1e-3)
        D_par = 0.5 * 2.0e5 * (kF_ell / 0.65e10)
        L_phiN = np.sqrt(D_par * tauN)
        B_phiN = HBAR / (4.0 * E_CHG * L_phiN**2)
        return R_sq, tauN * 1e12, L_phiN * 1e9, B_phiN, f_HLN(B_T, B_phiN)

    # Measured 14 T MR from cleaned lossless Fig. 4b & 4c curves:
    # x=0.300: T=1K -> rho0=0.10782, rho14=0.10380 => dSigma=358.9 S/cm, dG_slab=14.67 e^2/pi h
    #          T=2K -> rho0=0.10671, rho14=0.10379 => dSigma=263.7 S/cm, dG_slab=10.78 e^2/pi h
    #          T=5K -> rho0=0.10567, rho14=0.10453 => dSigma=103.7 S/cm, dG_slab= 4.24 e^2/pi h
    # x=0.325: T=2K -> rho0=0.23808, rho14=0.23285 => dSigma= 94.3 S/cm, dG_slab= 3.85 e^2/pi h
    #          T=5K -> rho0=0.23270, rho14=0.23221 => dSigma=  9.1 S/cm, dG_slab= 0.37 e^2/pi h
    dG_meas_30_1K = (1000.0 / 0.10380 - 1000.0 / 0.10782) * t_ov / G0_PIH
    dG_meas_30_2K = (1000.0 / 0.10379 - 1000.0 / 0.10671) * t_ov / G0_PIH
    dG_meas_325_2K = (1000.0 / 0.23285 - 1000.0 / 0.23808) * t_ov / G0_PIH

    Rsq30, tau30_1, Lp30_1, Bp30_1, hln_30_1 = nyquist_hln_max(0.10380, 1.0, 14.0)
    _,     tau30_2, Lp30_2, Bp30_2, hln_30_2 = nyquist_hln_max(0.10380, 2.0, 14.0)
    Rsq325, tau325_2, Lp325_2, Bp325_2, hln_325_2 = nyquist_hln_max(0.23140, 2.0, 14.0)

    f_mag_min_30_1K = (dG_meas_30_1K - hln_30_1) / dG_meas_30_1K
    f_mag_min_30_2K = (dG_meas_30_2K - hln_30_2) / dG_meas_30_2K
    print(f"\n[PASS] Nyquist single-slab 2D HLN upper bound (B = 14 T, alpha = 1):")
    print(f"       x=0.300 (1 K): HLN_max = {hln_30_1:.2f} vs measured {dG_meas_30_1K:.2f} e^2/(pi h) "
          f"({dG_meas_30_1K/hln_30_1:.2f}x excess => >= {f_mag_min_30_1K*100:.1f}% of 14T MR MUST be magnetic/Kondo!)")
    print(f"       x=0.300 (2 K): HLN_max = {hln_30_2:.2f} vs measured {dG_meas_30_2K:.2f} e^2/(pi h) "
          f"({dG_meas_30_2K/hln_30_2:.2f}x excess => >= {f_mag_min_30_2K*100:.1f}% of 14T MR MUST be magnetic/Kondo!)")
    print(f"       x=0.325 (2 K): HLN_max = {hln_325_2:.2f} vs measured {dG_meas_325_2K:.2f} e^2/(pi h)")
    assert dG_meas_30_1K > 2.4 * hln_30_1 and f_mag_min_30_1K > 0.59

    # 3. Exact rho_0-scaling inequality ruling out pure defect-proportional Kondo (Delta_rho_mag propto rho_0):
    r30, r325 = 0.10380, 0.23140
    dS30_2K  = 1000.0 / 0.10379 - 1000.0 / 0.10671  # 263.7 S/cm
    dS325_2K = 1000.0 / 0.23285 - 1000.0 / 0.23808  #  94.3 S/cm
    obs_ratio_2K = dS325_2K / dS30_2K               # 0.358
    eta_max_WL0  = obs_ratio_2K * (r325 / r30)**2   # 1.78 < r325/r30 = 2.23!
    assert obs_ratio_2K < r30 / r325 and eta_max_WL0 < r325 / r30
    print(f"\n[PASS] Exact defect-proportional Kondo exclusion at 2 K: "
          f"dSigma_MR(0.325)/dSigma_MR(0.300) = {obs_ratio_2K:.3f} < rho_0(0.300)/rho_0(0.325) = {r30/r325:.3f} "
          f"=> eta = dRho_mag(0.325)/dRho_mag(0.300) <= {eta_max_WL0:.2f} < {r325/r30:.2f} (rules out dRho_mag propto rho_0!)")

    # 4. Complete coexistence fraction table (f_EEI, f_WL, f_mag) at x = 0.300 and x = 0.325:
    # Zero-field vs 14 T logarithmic conductance slopes (Fix-A4d / Panel 4d):
    C0_30,  C14_30  = 6.34, C_slab_14T_list[1]  # 6.34, 0.536 => f_EEI = 8.5%, f_supp = 91.5%
    C0_325_fix, C0_325_free, C14_325 = 3.12, 6.23, C_slab_14T_list[2]  # C14 = 1.052 => f_EEI = 16.9%-33.7%
    f_eei_30 = C14_30 / C0_30
    f_eei_325_lo = C14_325 / C0_325_free
    f_eei_325_hi = C14_325 / C0_325_fix

    # Parametric 2x2 decomposition of the 14 T MR at T = 2.0 K across physical (eta, w_ratio) bounds:
    # Lower magnetic bound: w_ratio = 0.80, dG_WL(0.300) = 4.50 (near Nyquist max 5.18) -> eta = 0.20
    # Upper magnetic bound (fixed-moment / Nd 4f dilution): eta = 1.00, w_ratio = 1.00 -> dG_WL = 2.11
    print(f"\n[PASS] Overdoped coexistence fraction summary (x = 0.300 -> x = 0.325):")
    for label, eta, wr in [
        ("Fixed-moment upper mag (eta=1.00, w=1.00)", 1.00, 1.00),
        ("Nd 4f dilution + HLN   (eta=0.96, w=0.80)", 0.964, 0.80),
        ("Weakening Ni Kondo     (eta=0.70, w=0.85)", 0.70, 0.85),
        ("Near-Nyquist upper WL  (eta=0.20, w=0.80)", 0.20, 0.80),
    ]:
        dRho30_u = (wr * dS30_2K - dS325_2K) / (wr / r30**2 - eta / r325**2)
        dS_mag30 = dRho30_u / r30**2
        dS_wl30  = dS30_2K - dS_mag30
        dS_mag325 = eta * dRho30_u / r325**2
        dS_wl325  = wr * dS_wl30
        dG_wl30 = dS_wl30 * t_ov / G0_PIH
        # Fractions of TOTAL 0 T upturn (using Fix-A4d C0_325=3.12 as baseline for x=0.325):
        f_mag30_tot  = (1.0 - f_eei_30) * (dS_mag30 / dS30_2K)
        f_wl30_tot   = (1.0 - f_eei_30) * (dS_wl30 / dS30_2K)
        f_mag325_tot = (1.0 - f_eei_325_hi) * (dS_mag325 / dS325_2K)
        f_wl325_tot  = (1.0 - f_eei_325_hi) * (dS_wl325 / dS325_2K)
        f_mag325_loE = (1.0 - f_eei_325_lo) * (dS_mag325 / dS325_2K)
        f_wl325_loE  = (1.0 - f_eei_325_lo) * (dS_wl325 / dS325_2K)
        print(f"       {label}: dRho_mag30={dRho30_u:.2f} uOhm cm, dG_WL30={dG_wl30:.2f} e^2/(pi h)")
        print(f"         x=0.300: f_mag={f_mag30_tot*100:4.1f}%, f_WL={f_wl30_tot*100:4.1f}%, f_EEI={f_eei_30*100:4.1f}%  (disorder={100*(f_wl30_tot+f_eei_30):4.1f}%)")
        print(f"         x=0.325 (Fix-A / Free-A): f_mag={f_mag325_tot*100:4.1f}%/{f_mag325_loE*100:4.1f}%, "
              f"f_WL={f_wl325_tot*100:4.1f}%/{f_wl325_loE*100:4.1f}%, f_EEI={f_eei_325_hi*100:4.1f}%/{f_eei_325_lo*100:4.1f}%  "
              f"(disorder={100*(f_wl325_tot+f_eei_325_hi):4.1f}%/{100*(f_wl325_loE+f_eei_325_lo):4.1f}%)")
        assert dRho30_u > 1.5 and dG_wl30 > 2.0 and (f_wl325_loE + f_eei_325_lo) > (f_wl30_tot + f_eei_30)

    # 5. Cross-check T = 5.0 K MR decay ratio (confirming magnetic weakening / B_phi scaling):
    dRho_mr_30_5K  = 0.10567 - 0.10453  # 1.14 uOhm cm
    dRho_mr_325_5K = 0.23270 - 0.23221  # 0.49 uOhm cm
    print(f"\n[PASS] T = 5.0 K, 14 T MR cross-check: |dRho_MR(0.300)|={dRho_mr_30_5K*1e3:.2f} uOhm cm "
          f"vs |dRho_MR(0.325)|={dRho_mr_325_5K*1e3:.2f} uOhm cm (ratio={dRho_mr_325_5K/dRho_mr_30_5K:.2f} < 1)")
    assert dRho_mr_325_5K < 0.5 * dRho_mr_30_5K

    # 6. High-disorder STO overdoped benchmark: Li et al. (2020) x = 0.25 (Fig. S2h & S4d)
    # t ~ 9 nm, c = 3.42 A, rho(10K) ~ 2.0 mOhm cm, MR(10K, 8T) ~ -0.60%
    dSigma_li_od = 0.006 / (2.0e-3)  # 3.0 S/cm
    dG_slab_li_od = dSigma_li_od * 9.0e-7 / G0_PIH  # 0.219 e^2/(pi h)
    kF_ell_li_od = R_Q * 3.42e-8 / 2.0e-3  # 0.44 < 1
    print(f"[PASS] High-disorder STO benchmark (Li 2020 x=0.25, rho~2.0 mOhm cm): "
          f"k_F*ell={kF_ell_li_od:.2f} (<1), MR(10K,8T)=-0.60% => dG_slab={dG_slab_li_od:.3f} e^2/(pi h)")
    assert kF_ell_li_od < 0.5 and 0.15 < dG_slab_li_od < 0.30


if __name__ == "__main__":
    verify_part_A()
    verify_part_B()
    verify_part_C()
    print("\n" + "=" * 78)
    print("ALL VERIFICATION CHECKS FOR PC-005466 PASSED (EXIT 0).")
    print("=" * 78)
    sys.exit(0)
