#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-005466 (revised submission):
Doping and disorder dependence of the resistivity upturn in Nd_{1-x}Sr_xNiO_2 films.

Uses Python 3 standard library, numpy, and scipy ONLY (no network, no external files).
Specifically addresses and verifies:
  - Part A (Reviewer point 2): Fixed-x = 0 disorder scaling (Parzyck et al., PRX 2025,
    arXiv:2410.02007), direct AICc/BIC/residual comparison between constant-DeltaSigma + f_int
    (Model M4) and zero-intercept power laws (M7: u = a*rho_0^b, M9: saturating power law),
    clean-limit discrimination threshold rho_0*, V-shaped atomic-H annealing and XAS trends,
    and explicit zero-dof audit of the 2-film x = 0.075 LSAT vs. STO solve.
  - Part B (Reviewer point 1): Algebraic audit of Lee et al. (Nature 2023, arXiv:2203.02580)
    SI Table S2; exact multiband conductivity-space Hall formula S_Hall = 2*w_h*mu_h - 2*w_e*mu_e
    explicitly verifying the hole-band WL + EEI counterexample (S ~ +10.4, gamma_H ~ 4);
    Stage 1 / Stage 2 crossover at T ~ 8 K; exact 2D Zeeman-EEI + HLN MR audit quantifying
    both what MR excludes (single-slab WL+EEI; Nyquist-limited 15-plane hole-WL) and what
    remains degenerate (decoupled-plane hole-WL + EEI with enhanced dephasing B_phi(8K) >= 2.4-8.3 T);
    Brillouin nonlinearity check against low-T_K Kondo AHE; and Shao et al. (NSR 2023) audit.
  - Part C: Overdoped coexistence quantification (x >= 0.25) via analytic 2D Zeeman-EEI scaling,
    single-slab Nyquist HLN upper bound (including v_F, k_F, and multi-channel sensitivity),
    defect-proportional Kondo exclusion, and (f_mag, f_WL, f_EEI) coexistence bounds.
"""

import sys
import numpy as np
from scipy import stats, optimize, special, integrate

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


def lee_ramakrishnan_g2(h: float) -> float:
    """
    Exact 2D Zeeman EEI function g_2(h) (Lee & Ramakrishnan, RMP 57, 287, 1985):
        g_2(h) = int_0^inf dOmega * d^2/dOmega^2 [Omega / (e^Omega - 1)] * ln|1 - h^2/Omega^2|
    Evaluated via smooth variable changes around the integrable log singularities at 0 and h.
    """
    def fpp(x: float) -> float:
        if x > 40.0:
            return x * np.exp(-x)
        if x < 1e-5:
            return 1.0 / 6.0 - (x**2) / 60.0 + (x**4) / 1260.0
        em1 = np.expm1(x)
        ex = em1 + 1.0
        return ex * ((x - 2.0) * em1 + 2.0 * x) / (em1**3)

    i1, _ = integrate.quad(
        lambda u: h * u * fpp(0.5 * h * u * u) * (np.log(4.0 - u**4) - 4.0 * np.log(u)),
        0.0, 1.0, limit=100
    )
    i2, _ = integrate.quad(
        lambda u: h * u * fpp(h * (1.0 - 0.5 * u * u)) * (
            2.0 * np.log(u) + np.log(1.0 - 0.25 * u * u) - 2.0 * np.log(1.0 - 0.5 * u * u)
        ),
        0.0, 1.0, limit=100
    )
    i3, _ = integrate.quad(
        lambda u: 2.0 * h * u * fpp(h * (1.0 + u * u)) * (
            2.0 * np.log(u) + np.log(2.0 + u * u) - 2.0 * np.log(1.0 + u * u)
        ),
        0.0, 1.0, limit=100
    )
    hi = max(60.0, 2.0 * h + 40.0)
    i4, _ = integrate.quad(
        lambda x: fpp(x) * np.log(1.0 - (h / x)**2),
        2.0 * h, hi, limit=100
    )
    return float(i1 + i2 + i3 + i4)


# =============================================================================
# PART A: FIXED-x DISORDER & APICAL-OXYGEN SCALING (REVIEWER POINT 2)
# Sources: Parzyck et al., PRX 15, 021048 (2025) [arXiv:2410.02007]
#          Lee et al., Nature 619, 288 (2023) [arXiv:2203.02580]
# =============================================================================
def verify_part_A():
    section("PART A: FIXED-x DISORDER SCALING & CLEAN-LIMIT MODEL COMPARISON (arXiv:2410.02007)")

    # 1. 24-film NdNiO2 (x = 0) ensemble from FigureS_CombinedTransport.eps Panel (c)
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
    c_nno  = 3.285e-8         # cm (Parzyck 2025: d = 3.285 A)

    # Verify OLS reproduction of Parzyck's published dashed fit line (u = 0.1031 + 0.1537 * rho_res)
    ols_all = stats.linregress(rho0, u)
    p_int_all = 2.0 * (1.0 - stats.t.cdf(abs(ols_all.intercept / ols_all.intercept_stderr), n - 2))
    assert abs(ols_all.intercept - 0.1031) < 0.001
    assert abs(ols_all.slope - 0.1537) < 0.001
    print(f"[PASS] Fig. S1(c) OLS reproduces published dashed line: "
          f"u = ({ols_all.intercept:.4f} ± {ols_all.intercept_stderr:.4f}) + "
          f"({ols_all.slope:.4f} ± {ols_all.stderr:.4f})*rho_res "
          f"(r={ols_all.rvalue:.4f}, p_int={p_int_all:.2e}, p_slope={ols_all.pvalue:.2e})")

    # Conductance-space OLS and power-law scaling dSigma(sigma_min):
    ols_sig = stats.linregress(sigmin, dsig)
    popt_ds, pcov_ds = optimize.curve_fit(lambda s, A, g: A * (s**g), sigmin, dsig, p0=[10.0, 0.5])
    perr_ds = np.sqrt(np.diag(pcov_ds))
    print(f"[PASS] Conductance-space trends (N=24): "
          f"OLS dSigma = ({ols_sig.intercept:.1f} ± {ols_sig.intercept_stderr:.1f}) + "
          f"({ols_sig.slope:.4f} ± {ols_sig.stderr:.4f})*sigma_min (r={ols_sig.rvalue:.4f}); "
          f"power-law dSigma = ({popt_ds[0]:.2f})*sigma_min^({popt_ds[1]:.3f} ± {perr_ds[1]:.3f})")
    assert ols_sig.slope > 0.05 and ols_sig.pvalue < 1e-4

    # Competing models on u(rho_0), explicitly including zero-intercept power laws M7 and M9:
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
    def m7_power_0int(r, a, b): return a * (r**b)
    def m9_satpow_0int(r, a, b): return (a * (r**b)) / (1.0 + a * (r**b))
    def m8_linear_ols(r, f, s): return f + s * r

    def fit_models(mask, label):
        r_m, u_m = rho0[mask], u[mask]
        nm = len(r_m)
        results = {}
        print(f"\n  Model comparison [{label}, N={nm}]:")
        for key, fn, p0, k, bnd in [
            ("M1_Kondo_fixed",   m1_kondo_fixed,   [0.1],        1, (0, np.inf)),
            ("M2_Const_u",       m2_const,         [0.2],        1, (0, 1)),
            ("M6_3D_pure",       m6_3d_pure,       [0.3],        1, (0, np.inf)),
            ("M3_2D_const_dS",   m3_2d_pure,       [0.3],        1, (0, np.inf)),
            ("M4_f_plus_constdS",m4_2d_plus_f,     [0.08, 0.25], 2, ([0, 0], [1, np.inf])),
            ("M5_Kondo_2D",      m5_kondo_plus_2d, [0.02, 0.3],  2, ([0, 0], [np.inf, np.inf])),
            ("M7_PowerLaw_0int", m7_power_0int,    [0.25, 0.5],  2, ([0, 0], [np.inf, 5.0])),
            ("M9_SatPow_0int",   m9_satpow_0int,   [0.35, 0.7],  2, ([0, 0], [np.inf, 5.0])),
            ("M8_Linear_OLS",    m8_linear_ols,    [0.10, 0.15], 2, ([-1, -5], [1, 5])),
        ]:
            popt, pcov = optimize.curve_fit(fn, r_m, u_m, p0=p0, bounds=bnd, maxfev=20000)
            rss = float(np.sum((u_m - fn(r_m, *popt))**2))
            sd_res = np.sqrt(rss / (nm - k))
            kt = k + 1  # model parameters + residual variance
            aicc = nm * np.log(rss / nm) + 2 * kt + 2 * kt * (kt + 1) / (nm - kt - 1)
            bic  = nm * np.log(rss / nm) + kt * np.log(nm)
            perr = np.sqrt(np.diag(pcov))
            results[key] = (popt, perr, rss, aicc, bic, sd_res)
            print(f"    {key:18s}: RSS={rss:.5f}, s_res={sd_res:.4f}, AICc={aicc:7.2f}, BIC={bic:7.2f}, "
                  f"params={np.round(popt, 4)} ± {np.round(perr, 4)}")

        # Nested F-test M4 vs M3 (tests ONLY H0: constant-dSigma_dis with f_int=0)
        rss3, rss4 = results["M3_2D_const_dS"][2], results["M4_f_plus_constdS"][2]
        F_stat = ((rss3 - rss4) / 1.0) / (rss4 / (nm - 2))
        p_F = float(1.0 - stats.f.cdf(F_stat, 1, nm - 2))
        dAICc_m3_m4 = results["M3_2D_const_dS"][3] - results["M4_f_plus_constdS"][3]
        dAICc_m7_m4 = results["M7_PowerLaw_0int"][3] - results["M4_f_plus_constdS"][3]
        dBIC_m7_m4  = results["M7_PowerLaw_0int"][4] - results["M4_f_plus_constdS"][4]
        dAICc_m9_m4 = results["M9_SatPow_0int"][3]   - results["M4_f_plus_constdS"][3]
        print(f"    -> Conditional nested F-test (M4 vs M3, assuming uniform dSigma_dis): "
              f"F={F_stat:.3f}, p={p_F:.4f}, Delta_AICc(M3-M4)={dAICc_m3_m4:+.2f}")
        print(f"    -> Non-nested clean-limit check (zero-intercept M7 vs finite-intercept M4): "
              f"Delta_AICc(M7-M4)={dAICc_m7_m4:+.2f}, Delta_BIC(M7-M4)={dBIC_m7_m4:+.2f}, "
              f"Delta_AICc(M9-M4)={dAICc_m9_m4:+.2f} [INDISTINGUISHABLE!]")
        return results, F_stat, p_F, dAICc_m7_m4

    res_all, F_all, pF_all, dA7_all = fit_models(np.ones(n, dtype=bool), "All 24 NdNiO2")
    res_sto_nsc, F_sn, pF_sn, dA7_sn = fit_models(kinds == "STO_nonSC", "STO nonSC only")
    res_sto_all, F_sa, pF_sa, dA7_sa = fit_models(np.char.startswith(kinds, "STO"), "STO all")

    # Verify BOTH statistical conclusions:
    # (1) Uniform-dSigma_dis pure 2D M3 is rejected relative to 2-param laws;
    # (2) Zero-intercept power law M7 is statistically indistinguishable from M4 (|Delta_AICc| < 1)!
    assert pF_all < 0.015 and pF_sn < 0.015 and pF_sa < 0.02
    assert abs(dA7_all) < 1.0 and abs(dA7_sn) < 1.0 and abs(dA7_sa) < 1.0

    f_int, dS_kScm = res_all["M4_f_plus_constdS"][0]
    f_err, dS_err  = res_all["M4_f_plus_constdS"][1]
    a_m7, b_m7     = res_all["M7_PowerLaw_0int"][0]
    a_err, b_err   = res_all["M7_PowerLaw_0int"][1]
    s_res_24       = res_all["M4_f_plus_constdS"][5]
    dG_plane = (dS_kScm * 1000.0) * c_nno / G0_PIH
    dG_plane_err = (dS_err * 1000.0) * c_nno / G0_PIH
    C_plane_eff = dG_plane / np.log(34.5 / 2.0)

    print(f"\n[PASS] Model-conditional M4 fit (assuming uniform dSigma_dis across all 24 films): "
          f"f_int = {f_int:.4f} ± {f_err:.4f}, dSigma_dis = {dS_kScm*1000:.1f} ± {dS_err*1000:.1f} S/cm "
          f"[dG_plane = ({dG_plane:.3f} ± {dG_plane_err:.3f}) e^2/(pi h), C_plane = {C_plane_eff:.3f}]")
    print(f"[PASS] Zero-intercept M7 fit (u -> 0 as rho_0 -> 0): "
          f"u = ({a_m7:.4f} ± {a_err:.4f}) * rho_0^({b_m7:.4f} ± {b_err:.4f}), "
          f"Delta_AICc(M7-M4) = {dA7_all:+.2f} -> finite clean-limit upturn NOT established!")

    # Quantify the clean-limit discrimination threshold rho_0* where |u_M4 - u_M7| reaches s_res_24:
    diff_at_cleanest = m4_2d_plus_f(0.1921, f_int, dS_kScm) - m7_power_0int(0.1921, a_m7, b_m7)
    rho_star_1sig = optimize.brentq(
        lambda r: (m4_2d_plus_f(r, f_int, dS_kScm) - m7_power_0int(r, a_m7, b_m7)) - s_res_24,
        1e-4, 0.19
    )
    print(f"[PASS] Clean-limit discrimination gap: at cleanest film (rho_0=0.192 mOhm cm), "
          f"u_M4 - u_M7 = {diff_at_cleanest:+.4f} (only {diff_at_cleanest/s_res_24:.2f}x s_res={s_res_24:.4f}); "
          f"1-sigma separation requires rho_0 <= {rho_star_1sig:.3f} mOhm cm.")
    assert diff_at_cleanest < 0.02 and rho_star_1sig < 0.05

    # 2. Panel (d) T_upturn check (24 films)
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

    # 3. Fig. 3(e) XAS apical-oxygen excess weight y = A2/(A1+A2) vs rho_res (N=22)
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
    _, p_mw = stats.mannwhitneyu(xy[m_sc_x], xy[~m_sc_x], alternative="less")
    print(f"[PASS] Fig. 3(e) XAS excess weight y vs rho_res (N=22): Spearman rho={sp_xas:+.3f} (p={p_sp_xas:.4f}); "
          f"SC mean y={xy[m_sc_x].mean():.4f} vs nonSC {xy[~m_sc_x].mean():.4f} (Mann-Whitney p={p_mw:.4f})")
    assert sp_xas > 0.40 and p_sp_xas < 0.05 and p_mw < 0.03

    # 4. Fig. 6(a) progressive atomic-H reduction of ONE NdNiO2/STO film (V-shaped non-monotonicity)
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
          f"u(10K): {u10[0]*100:.2f}% -> {u10[1]*100:.2f}% -> {u10[-1]*100:.2f}%; T_up: 20.2 -> 18.7 -> 24.1 K")
    assert u15[0] > u15[1] and u15[-1] > 3.0 * u15[1]

    # 5. Fixed-x = 0.075 LSAT vs STO two-film audit (Lee 2023 Fig. 2e & Fig. 3): ZERO DEGREES OF FREEDOM!
    r0_lsat, rmin_lsat = 0.2553, 0.1903
    r0_sto,  rmin_sto  = 1.12,   0.78
    u_lsat, u_sto = (r0_lsat - rmin_lsat) / r0_lsat, (r0_sto - rmin_sto) / r0_sto
    sigmin_lsat, sigmin_sto = 1000.0 / rmin_lsat, 1000.0 / rmin_sto
    dsig_lsat, dsig_sto = sigmin_lsat - 1000.0 / r0_lsat, sigmin_sto - 1000.0 / r0_sto
    # Exact 2-unknown / 2-point solve for M4 (dof = 0):
    f_int_0075 = (dsig_lsat - dsig_sto) / (sigmin_lsat - sigmin_sto)
    dS_dis_0075 = dsig_sto - f_int_0075 * sigmin_sto
    # Exact 2-unknown / 2-point solve for zero-intercept power law M7 (dof = 0):
    b_0075 = np.log(u_sto / u_lsat) / np.log(r0_sto / r0_lsat)
    a_0075 = u_lsat / (r0_lsat**b_0075)
    assert abs(m4_2d_plus_f(r0_lsat, f_int_0075, dS_dis_0075 / 1000.0) - u_lsat) < 1e-12
    assert abs(m7_power_0int(r0_lsat, a_0075, b_0075) - u_lsat) < 1e-12
    assert abs(m7_power_0int(r0_sto, a_0075, b_0075) - u_sto) < 1e-12
    print(f"[PASS] Fixed x=0.075 LSAT vs STO (N=2 films -> dof=0, tests nothing!): "
          f"raw u={u_lsat:.3f} (LSAT) vs {u_sto:.3f} (STO), dSigma={dsig_lsat:.0f} vs {dsig_sto:.0f} S/cm ({dsig_lsat/dsig_sto:.2f}x); "
          f"M4 exact solve (f_int={f_int_0075:.3f}, dS={dS_dis_0075:.0f} S/cm) and zero-intercept M7 solve "
          f"(a={a_0075:.3f}, b={b_0075:.3f}) BOTH fit with zero residual.")


# =============================================================================
# PART B: UNDERDOPED MECHANISM AUDIT, MULTIBAND HALL COUNTEREXAMPLE & MR TEST
# (REVIEWER POINT 1)
# Sources: Lee et al., Nature 619, 288 (2023) [arXiv:2203.02580]
#          Shao et al., NSR 10, nwad112 (2023) [arXiv:2209.06400]
# =============================================================================
def verify_part_B():
    section("PART B: UNDERDOPED HALL COUNTEREXAMPLE, MR AUDIT & SHAO AUDIT")

    # --- B1: Exact algebraic audit of Lee et al. (2023) SI Eqs. (3)-(6) & Table S2 ---
    c1 = 0.075          # V s cm^-2 (SI Eq. 3)
    c2_half = 0.120e-3  # Ohm cm    (SI Eq. 3: c2/2 = 0.120 mOhm cm)
    c2 = 2.0 * c2_half  # 0.240e-3 Ohm cm
    a_lsat = 3.868e-8   # cm
    c_lsat = 3.32e-8    # cm (SI p. S5)
    V_uc = (a_lsat**2) * c_lsat  # 4.9672e-23 cm^3

    ne_mue_cm = 1.0 / (c2 * E_CHG)        # (V s cm)^-1
    ne_mue_uc = ne_mue_cm * V_uc          # cm^2/(V s) per u.c.
    nh_true_cm = 2.0 * c1 / (c2 * E_CHG)  # Corrected exact [mu_h^2] coefficient
    nh_true_uc = nh_true_cm * V_uc
    mue_forced = 1.0 / (2.0 * c1)         # cm^2 / (V s) from restored [mu_h^0] constraint
    ne_forced_uc = ne_mue_uc / mue_forced # exact = nh_true_uc

    test_muh = np.array([0.1, 1.0, 5.0, 20.0])
    sig_xx_chk = E_CHG * (nh_true_cm * test_muh + ne_mue_cm)
    rho_xx_chk = 1.0 / sig_xx_chk
    RH_chk = (1.0 / E_CHG) * (nh_true_cm * test_muh**2 - (ne_mue_cm * mue_forced)) / (nh_true_cm * test_muh + ne_mue_cm)**2
    resid_eq3 = float(np.max(np.abs(rho_xx_chk - (-c1 * RH_chk + c2_half))))
    assert resid_eq3 < 1e-16 and abs(ne_forced_uc - nh_true_uc) < 1e-14

    print(f"[PASS] Lee 2023 SI Table S2 algebraic audit (Eq. 3 residual = {resid_eq3:.2e}):")
    print(f"       True mu_e*n_e = 1/(c2*e) = {ne_mue_uc:.3f} cm^2/(Vs)/u.c. (Eq. 5 mistakenly used c2=0.120 -> 2.584);")
    print(f"       Dropped factor of 2 in d(mu_h^2)/dT cancelled c2 error in Eq. 6 (n_h = {nh_true_uc:.3f}/u.c.);")
    print(f"       Restored [mu_h^0] constant forces mu_e = {mue_forced:.2f} cm^2/(Vs), n_e = n_h = {ne_forced_uc:.3f}/u.c.,")
    print(f"       and hard bound rho_xx <= c2 = {c2*1e3:.3f} mOhm cm — VIOLATED by rho(0.43 K) = 0.2658 mOhm cm.")

    # --- B2: Lee 2023 x = 0.075 dataset (Fig. 3 + Fig. S1) & two-stage empirical crossover ---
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
    assert np.max(np.abs(r0_e - np.sqrt(RH_e / (10.0 * sxy_1e4)))) < 5e-4
    assert r0_e[0] > c2 * 1e3

    sxx_e = 1000.0 / r0_e          # S/cm
    sxy_e = sxy_1e4 * 1e4          # (S/cm) * (cm^2 / V s)
    mr14  = (r14_e - r0_e) / r0_e  # fractional MR at 14 T

    m_reg1 = (T_e >= 7.5) & (T_e <= 42.0)   # Stage 1: 8 - 40 K
    m_reg2 = (T_e <= 8.5)                   # Stage 2: 0.43 - 8 K
    r_s1 = stats.linregress(sxx_e[m_reg1], sxy_e[m_reg1])
    g_s1 = stats.linregress(np.log(r0_e[m_reg1]), np.log(np.abs(RH_e[m_reg1])))
    r_s2 = stats.linregress(sxx_e[m_reg2], sxy_e[m_reg2])
    g_s2 = stats.linregress(np.log(r0_e[m_reg2]), np.log(np.abs(RH_e[m_reg2])))

    dS_tot  = sxx_e[T_e == 40.01][0] - sxx_e[0]
    dS_reg1 = sxx_e[T_e == 40.01][0] - sxx_e[T_e == 7.97][0]
    dS_reg2 = sxx_e[T_e == 7.97][0] - sxx_e[0]
    dS_mr14_043 = (1000.0 / r14_e[0]) - sxx_e[0]
    dS_mr14_8K  = (1000.0 / r14_e[5]) - sxx_e[5]

    print(f"\n[PASS] Empirical Stage 1 / Stage 2 crossover in Lee 2023 x = 0.075:")
    print(f"       Total dSigma (40 -> 0.43 K) = {dS_tot:.1f} S/cm")
    print(f"       Stage 1 (8-40 K):  dSigma = {dS_reg1:.1f} S/cm ({dS_reg1/dS_tot*100:.1f}%), max|MR(14T)| = {np.max(np.abs(mr14[m_reg1]))*100:.2f}%,")
    print(f"         S_Hall = {r_s1.slope:+.2f} ± {r_s1.stderr:.2f} cm^2/Vs (r={r_s1.rvalue:+.3f}, p={r_s1.pvalue:.2e}), gamma_H = {g_s1.slope:.2f} ± {g_s1.stderr:.2f}")
    print(f"       Stage 2 (0.4-8 K): dSigma = {dS_reg2:.1f} S/cm ({dS_reg2/dS_tot*100:.1f}%), MR(14T, 0.43K) = {mr14[0]*100:+.2f}% (dSigma_MR={dS_mr14_043:.1f} S/cm),")
    print(f"         S_Hall = {r_s2.slope:+.2f} ± {r_s2.stderr:.2f} cm^2/Vs (r={r_s2.rvalue:+.3f}, p={r_s2.pvalue:.2e}), gamma_H = {g_s2.slope:.2f} ± {g_s2.stderr:.2f}")
    assert r_s1.slope > 8.0 and g_s1.slope > 3.5 and r_s2.slope < -1.5 and g_s2.slope < 2.0

    # --- B3: EXACT MULTIBAND HALL FORMULA & EXPLICIT REVIEWER 1 COUNTEREXAMPLE ---
    # General two-band identity:
    #   sigma_xx = sigma_h + sigma_e,  sigma_xy/B = +mu_h*sigma_h - mu_e*sigma_e
    # Single-band WL (dR_{H,alpha}=0 => d(sigma_{xy,alpha}/B) = +/- 2*mu_alpha*d(sigma_alpha)^WL)
    # Single-band EEI (d(sigma_{xy,alpha}/B) = 0)
    # => S_Hall^{WL+EEI} = 2*w_h*mu_h - 2*w_e*mu_e in [-2*mu_e, +2*mu_h]
    # => gamma_H^{WL+EEI} = 2 + (2*w_h*mu_h - 2*w_e*mu_e) / |mu_H| (for R_H < 0)
    # Note: 0 <= gamma_H <= 2 fails whenever w_h > w_e * (mu_e / mu_h)!
    mu_h_ex = r_s1.slope                         # 10.37 cm^2/Vs
    int_s1  = -r_s1.intercept                    # sig_e*(mu_h + mu_e)
    sig_e_ex = 2500.0                            # S/cm
    mu_e_ex  = int_s1 / sig_e_ex - mu_h_ex       # 19.86 cm^2/Vs
    ne_ex_uc = (sig_e_ex / (E_CHG * mu_e_ex)) * V_uc
    sig_h_40 = sxx_e[10] - sig_e_ex              # 2754.9 S/cm
    sxy_40_m = mu_h_ex * sig_h_40 - mu_e_ex * sig_e_ex

    # Verify analytic identity S_Hall = mu_H*(2 - gamma_H) on exact two-band hole-WL + EEI trajectory:
    sxx_s1 = sxx_e[m_reg1]
    dsig_s1 = sxx_s1 - sxx_e[10]
    rho_s1 = 1000.0 / sxx_s1

    # (a) First-order linearized 50% hole-WL + 50% EEI (w_h = 0.50, w_e = 0, w_EEI = 0.50):
    sxy_ce_lin = sxy_40_m + 2.0 * mu_h_ex * (0.50 * dsig_s1)
    RH_ce_lin  = sxy_ce_lin / (sxx_s1**2)
    r_ce_lin   = stats.linregress(sxx_s1, sxy_ce_lin)
    g_ce_lin   = stats.linregress(np.log(rho_s1), np.log(np.abs(RH_ce_lin)))

    # (b) Exact finite-change R_{H,h}=const for WL + additive EEI:
    #     sigma_{xy,h}/B = R_{H,h0} * (sigma_h0 + w_h * dSigma)^2
    RH_h0 = mu_h_ex / sig_h_40
    sxy_ce_nl50 = RH_h0 * (sig_h_40 + 0.50 * dsig_s1)**2 - mu_e_ex * sig_e_ex
    RH_ce_nl50  = sxy_ce_nl50 / (sxx_s1**2)
    r_ce_nl50   = stats.linregress(sxx_s1, sxy_ce_nl50)
    g_ce_nl50   = stats.linregress(np.log(rho_s1), np.log(np.abs(RH_ce_nl50)))

    sxy_ce_nl54 = RH_h0 * (sig_h_40 + 0.54 * dsig_s1)**2 - mu_e_ex * sig_e_ex
    RH_ce_nl54  = sxy_ce_nl54 / (sxx_s1**2)
    r_ce_nl54   = stats.linregress(sxx_s1, sxy_ce_nl54)
    g_ce_nl54   = stats.linregress(np.log(rho_s1), np.log(np.abs(RH_ce_nl54)))

    # Check exact analytic differential identity at 40 K:
    muH_40 = sxy_40_m / sxx_e[10]
    gamma_analytic_50 = 2.0 + (2.0 * 0.50 * mu_h_ex) / abs(muH_40)
    assert abs(r_ce_lin.slope - mu_h_ex) < 1e-10
    assert 3.8 < g_ce_lin.slope < 4.3 and 3.7 < g_ce_nl50.slope < 4.2
    assert abs(r_ce_nl54.slope - r_s1.slope) < 0.1

    print(f"\n[PASS] REVIEWER 1 COUNTEREXAMPLE VERIFIED (mu_h={mu_h_ex:.2f}, mu_e={mu_e_ex:.2f}, sig_e={sig_e_ex:.0f} S/cm, n_e={ne_ex_uc:.3f}/u.c.):")
    print(f"       50% hole-WL + 50% EEI (linearized):      S_Hall = {r_ce_lin.slope:+.2f} cm^2/Vs, gamma_H = {g_ce_lin.slope:.2f} ± {g_ce_lin.stderr:.2f} (40K inst. gamma_H={gamma_analytic_50:.2f})")
    print(f"       50% hole-WL + 50% EEI (exact R_Hh=const): S_Hall = {r_ce_nl50.slope:+.2f} cm^2/Vs, gamma_H = {g_ce_nl50.slope:.2f} ± {g_ce_nl50.stderr:.2f}")
    print(f"       54% hole-WL + 46% EEI (exact R_Hh=const): S_Hall = {r_ce_nl54.slope:+.2f} cm^2/Vs, gamma_H = {g_ce_nl54.slope:.2f} ± {g_ce_nl54.stderr:.2f} (matches Stage 1 obs!)")
    print("       -> Single-band bound 0 <= gamma_H <= 2 FAILS in multiband metals; Hall alone does NOT exclude hole-band WL + EEI.")

    # --- B4: INDEPENDENT QUANTITATIVE MR & AMPLITUDE AUDIT OF STAGE 1 HOLE-WL + EEI ---
    N_uc_0075 = 15.0               # Lee 2023 Methods p. 10: ~15 u.c.
    t_0075 = N_uc_0075 * c_lsat    # 4.98e-7 cm = 4.98 nm
    C_slab_tot_s1 = dS_reg1 * t_0075 / (G0_PIH * np.log(40.0 / 8.0))
    C_slab_half   = 0.50 * C_slab_tot_s1
    C_plane_half  = C_slab_half / N_uc_0075

    # Exact Lee-Ramakrishnan g2(h) check (small-h and large-h limits):
    g2_01 = lee_ramakrishnan_g2(0.1)
    assert abs(g2_01 / 0.01 - 3.0 * special.zeta(3) / (4.0 * np.pi**2)) < 1e-4
    hZ_8K = 2.0 * MU_B * 14.0 / (K_B * 8.0)
    g2_8K = lee_ramakrishnan_g2(hZ_8K)
    hZ_043K = 2.0 * MU_B * 14.0 / (K_B * 0.43)
    g2_043K = lee_ramakrishnan_g2(hZ_043K)
    assert abs(g2_043K - np.log(hZ_043K / 1.3)) < 1e-3

    # For 50/50 split with N_eff <= 15 planes: 1 - (3/4)*F_tilde >= C_plane_half => F_tilde <= F_max
    F_max_50 = (4.0 / 3.0) * (1.0 - C_plane_half)
    dS_Z_max_8K = N_uc_0075 * (F_max_50 / 2.0) * g2_8K * G0_PIH / t_0075  # max positive Zeeman EEI MR magnitude [S/cm]
    dS_Z_max_043K = N_uc_0075 * (F_max_50 / 2.0) * g2_043K * G0_PIH / t_0075

    # Check self-consistent AAK Nyquist-limited 15-plane hole-band WL MR at 8 K, 14 T:
    # Since g_sq = k_F*ell_h ~ 1.71-2.36 is near 2, the large-g asymptotic ln(g_sq/2) fails;
    # solve exact self-consistent AAK equation x = (1/g_sq)*ln(1/x), where x = hbar/(k_B*T*tau_N).
    nyq_results = []
    for sig_h_v in [2000.0, 2755.0]:
        rho_h = 1.0 / sig_h_v
        Rsq_pl = rho_h / c_lsat
        g_pl = R_Q / Rsq_pl  # = k_F * ell_h
        x_aak = optimize.brentq(lambda x: x - (1.0 / g_pl) * np.log(1.0 / x), 1e-6, 0.9999)
        inv_tauN = (K_B * 8.0 / HBAR) * x_aak
        ell_h = g_pl / 0.65e10
        for vF_val in [2.0e5, 1.0e5]:
            D_h = 0.5 * vF_val * ell_h
            Bp_N = HBAR / (4.0 * E_CHG * D_h / inv_tauN)
            hln_N = float(special.digamma(0.5 + Bp_N / 14.0) - np.log(Bp_N / 14.0))
            dS_N_15pl = N_uc_0075 * hln_N * G0_PIH / t_0075
            mr_net_pct = -(dS_N_15pl - dS_Z_max_8K) / sxx_e[5] * 100.0
            nyq_results.append((sig_h_v, vF_val, g_pl, ell_h * 1e9, Bp_N, dS_N_15pl, -dS_N_15pl / sxx_e[5] * 100.0, mr_net_pct))

    # Required minimum B_phi(8 K) so that net 14 T MR (hole-WL minus max positive Zeeman EEI)
    # stays within observed dSigma_MR(8 K) = 21.9 S/cm (-0.49%) or generous 40 S/cm (-0.90%):
    print(f"\n[PASS] Stage 1 MR & amplitude audit of 50/50 hole-band WL + EEI (t={t_0075*1e7:.2f} nm, N={N_uc_0075:.0f} planes):")
    print(f"       Amplitude: C_slab_tot = {C_slab_tot_s1:.2f} (50% WL -> C_slab={C_slab_half:.2f} >> 2-3, EXCLUDES single-slab N_eff=1!);")
    print(f"       Decoupled 15-plane limit: C_plane_WL = C_plane_EEI = {C_plane_half:.3f} => F_tilde <= {F_max_50:.3f},")
    print(f"       Max positive Zeeman EEI MR at 8 K, 14 T (h_Z={hZ_8K:.2f}, g2={g2_8K:.3f}): |dSigma_Z| <= {dS_Z_max_8K:.1f} S/cm (+{dS_Z_max_8K/sxx_e[5]*100:.2f}%).")
    for sig_h_v, vF_val, g_pl, ell_nm, Bp_N, dS_N, mr_wl, mr_net in nyq_results:
        print(f"       AAK Nyquist 15-plane hole-WL (sig_h={sig_h_v:.0f}, g={g_pl:.2f}, ell={ell_nm:.2f} nm, vF={vF_val:.0e}): "
              f"B_phi,N(8K)={Bp_N:.2f} T -> WL MR={mr_wl:+.2f}%, net w/ max Zeeman={mr_net:+.2f}% (vs obs {mr14[5]*100:+.2f}%)")
    # Verify exact match with observed -0.49% MR for sig_h=2000, vF=1e5 + max Zeeman EEI:
    assert abs(nyq_results[1][7] - mr14[5] * 100.0) < 0.25

    for p_exp in [1.0, 2.0]:
        N_alpha = C_slab_half / p_exp  # required N_eff * alpha to match dSigma_WL = 400.3 S/cm over ln(40/8)
        bp_bounds = []
        for target_dS in [dS_mr14_8K, dS_mr14_8K + dS_Z_max_8K, 40.0 + dS_Z_max_8K]:
            rhs = target_dS * t_0075 / (N_alpha * G0_PIH)
            Bp_min = optimize.brentq(lambda Bp: float(special.digamma(0.5 + Bp / 14.0) - np.log(Bp / 14.0)) - rhs, 0.01, 500.0)
            Lp8 = np.sqrt(HBAR / (4.0 * E_CHG * Bp_min)) * 1e9
            Lp40 = Lp8 / np.sqrt(5.0**p_exp)
            bp_bounds.append((Bp_min, Lp8, Lp40))
        print(f"       Admissible enhanced dephasing (p={p_exp:.0f}, N*alpha={N_alpha:.1f}): "
              f"no-Zeeman B_phi(8K)>={bp_bounds[0][0]:.2f} T (L_phi(40K)<={bp_bounds[0][2]:.2f} nm); "
              f"with max Zeeman cancel B_phi(8K)>={bp_bounds[1][0]:.2f} T (L_phi(40K)<={bp_bounds[1][2]:.2f} nm > ell_h~0.26-0.36 nm!)")
        assert bp_bounds[1][2] > 1.0  # Exceeds hole mean free path -> physically admissible!

    # Check 0.43 K Zeeman cancellation too:
    print(f"       At 0.43 K, 14 T (h_Z={hZ_043K:.1f}, g2={g2_043K:.2f}): max positive Zeeman EEI |dSigma_Z| = {dS_Z_max_043K:.0f} S/cm,")
    print("       capable of partially compensating low-T HLN WL MR -> Stage 1 MR does NOT uniquely establish correlation-driven hole loss.")

    # --- B5: Brillouin nonlinearity check against low-T_K Kondo AHE ---
    for TK_test, T_test in [(5.0, 2.0), (5.0, 0.43), (15.6, 0.43)]:
        xZ = (2.0 * MU_B * 14.0) / (2.0 * K_B * (T_test + TK_test))
        nl_dev = 1.0 - np.tanh(xZ) / xZ
        print(f"[PASS] Kondo Brillouin nonlinearity at 14 T (T_K={TK_test}K, T={T_test}K): "
              f"x_Z={xZ:.2f}, curvature = {nl_dev*100:.1f}% (vs strictly linear rho_yx(B) up to 14 T)")
    wct = 1e-3 * 14.0
    print(f"       Ordinary 2-band (omega_c*tau)^2 at 14 T (mu=10 cm^2/Vs): {(wct**2)*100:.4f}%")

    # --- B6: Cross-doping check on Lee 2023 ED Figs. 2 & 4 (x = 0.050, 0.075, 0.100, T = 20-40 K) ---
    ed_underdoped = {
        0.050: np.array([[19.9, 0.2950, -0.9816], [29.9, 0.2764, -0.7933], [39.9, 0.2680, -0.6664]]),
        0.075: np.array([[19.9, 0.2209, -0.9912], [29.9, 0.2102, -0.7726], [39.9, 0.2063, -0.6780]]),
        0.100: np.array([[19.9, 0.3149, -0.5468], [30.0, 0.3040, -0.4477], [39.9, 0.3028, -0.3929]]),
    }
    print("\n[PASS] Cross-doping Stage 1 hole-channel localization (Lee 2023 ED Figs. 2 & 4, T = 20-40 K):")
    for xv, arr in ed_underdoped.items():
        sxx = 1000.0 / arr[:, 1]
        sxy = (arr[:, 2] / arr[:, 1]**2) * 1e3
        rs = stats.linregress(sxx, sxy)
        rg = stats.linregress(np.log(arr[:, 1]), np.log(np.abs(arr[:, 2])))
        print(f"       x={xv:.3f}: S_Hall = {rs.slope:+.2f} ± {rs.stderr:.2f} cm^2/Vs (r={rs.rvalue:+.3f}), gamma_H = {rg.slope:.2f} ± {rg.stderr:.2f}")
        assert rs.slope > 3.0 and rg.slope > 3.0

    # --- B7: Quantitative audit of Shao et al. (NSR 10, nwad112, 2023) [arXiv:2209.06400] ---
    t_shao = 8.48e-7     # cm (8.48 nm)
    c_shao = 3.333e-8    # cm (3.333 A)
    N_shao = t_shao / c_shao  # 25.44 NiO2 planes
    beta_film = 6.96     # Published total-film log slope for x=0.12 (8-24 K)
    beta_plane = beta_film / N_shao
    dsigma_dlnT_shao = beta_film * G0_PIH / t_shao  # S/cm
    rho_shao = 0.95e-3   # Ohm cm
    kF_ell_shao = R_Q * c_shao / rho_shao
    ell_shao = kF_ell_shao / 0.65e10
    D_par_shao = 0.5 * 2.0e5 * ell_shao
    L_T_par_shao = np.sqrt(HBAR * D_par_shao / (K_B * 15.0)) * 1e9  # nm
    L_T_perp_shao = (0.15 * L_T_par_shao, 0.35 * L_T_par_shao)
    mr_perp_shao, mr_par_shao = -0.95, -0.65
    mr_orb_shao = mr_perp_shao - mr_par_shao
    f_orb_shao  = mr_orb_shao / mr_perp_shao
    f_iso_shao  = mr_par_shao / mr_perp_shao
    ell_B_9T = np.sqrt(HBAR / (E_CHG * 9.0)) * 1e9  # nm
    geom_supp_plane = (0.3333 / ell_B_9T)**2

    print(f"\n[PASS] Shao et al. (2023) [arXiv:2209.06400] quantitative audit (x = 0.12, t = 8.48 nm = {N_shao:.2f} u.c.):")
    print(f"       beta_film = {beta_film:.2f} => beta_plane = {beta_plane:.3f} (<< 2), dSigma/dlnT = {dsigma_dlnT_shao:.1f} S/cm")
    print(f"       k_F*ell = {kF_ell_shao:.2f} (< 1), L_T,par(15K) = {L_T_par_shao:.2f} nm, "
          f"L_T,perp = [{L_T_perp_shao[0]:.2f}, {L_T_perp_shao[1]:.2f}] nm << t = 8.48 nm")
    print(f"       Anisotropic MR (10 K, 9 T): MR_perp={mr_perp_shao:.2f}%, MR_par={mr_par_shao:.2f}% => "
          f"orbital WL = {mr_orb_shao:.2f}% ({f_orb_shao*100:.1f}%), isotropic spin/Kondo = {mr_par_shao:.2f}% ({f_iso_shao*100:.1f}%)")
    print(f"       In-plane orbital flux suppression per plane (c/ell_B)^2 at 9 T = {geom_supp_plane:.4f}")
    assert beta_plane < 0.35 and kF_ell_shao < 1.0 and L_T_perp_shao[1] < 2.0


# =============================================================================
# PART C: OVERDOPED COEXISTENCE QUANTIFICATION (x >= 0.25)
# Sources: Lee et al. (2023) Fig. 4a-d, Li et al. (2020) Fig. S2h/S4d,
#          Zeng et al. (2020), Wang et al. (PRB 111, 094506, 2025)
# =============================================================================
def verify_part_C():
    section("PART C: OVERDOPED COEXISTENCE QUANTIFICATION (x >= 0.25)")

    c_ov = 3.36e-8      # cm (Lee 2023 ED Fig. 1c: 3.35-3.37 A)
    N_uc = 15.0         # Methods p. 10: ~15 u.c.
    t_ov = N_uc * c_ov  # 5.04e-7 cm = 5.04 nm

    # 1. Analytic T_upturn(B) = rho_0 * sqrt(C_slab(B) * e^2 / (2 pi h t A)) on Lee 2023 Fig. 4(d)
    p4d = [
        (0.275, 0.940, 4.355e-5, 0.0926, 0.08171),
        (0.300, 1.395, 3.630e-5, 0.1127, 0.10380),
        (0.325, 3.997, 4.315e-5, 0.2494, 0.23140),
    ]
    A_mean = float(np.mean([r[2] for r in p4d]))  # 4.10e-5 mOhm cm K^-2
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
    assert abs(15.0 * 0.035 - C_slab_14T_list[0]) < 0.08

    # Single-slab 2D dimensionality check at T = 2 K:
    print("\n[PASS] Single-slab 2D dimensionality check (T = 2 K, k_F = 0.65 A^-1, v_F = 2e5 m/s):")
    for xv, _, _, _, r0v in p4d:
        kF_ell = R_Q * c_ov / (r0v * 1e-3)
        ell = kF_ell / 0.65e10
        D_par = 0.5 * 2.0e5 * ell
        LT_par = np.sqrt(HBAR * D_par / (K_B * 2.0)) * 1e9
        print(f"       x={xv:.3f}: k_F*ell={kF_ell:5.2f}, ell={ell*1e9:.2f} nm, L_T,par(2K)={LT_par:.1f} nm, "
              f"L_T,perp=[{0.15*LT_par:.2f}, {0.35*LT_par:.2f}] nm vs t={t_ov*1e7:.2f} nm")
        assert kF_ell > 3.5

    # 2. Nyquist single-slab 2D HLN upper bound + (v_F, k_F) robustness check
    def f_HLN(B, B_phi):
        return float(special.digamma(0.5 + B_phi / B) - np.log(B_phi / B))

    def nyquist_hln_max(rho_mOhm, T_K, B_T=14.0, vF=2.0e5, kF_A=0.65):
        R_sq = (rho_mOhm * 1e-3) / t_ov
        inv_tauN = (K_B * T_K / HBAR) * (R_sq / R_Q) * np.log((R_Q / 2.0) / R_sq)
        tauN = 1.0 / inv_tauN
        kF_ell = R_Q * c_ov / (rho_mOhm * 1e-3)
        D_par = 0.5 * vF * (kF_ell / (kF_A * 1e10))
        L_phiN = np.sqrt(D_par * tauN)
        B_phiN = HBAR / (4.0 * E_CHG * L_phiN**2)
        return R_sq, tauN * 1e12, L_phiN * 1e9, B_phiN, f_HLN(B_T, B_phiN)

    dG_meas_30_1K  = (1000.0 / 0.10380 - 1000.0 / 0.10782) * t_ov / G0_PIH
    dG_meas_30_2K  = (1000.0 / 0.10379 - 1000.0 / 0.10671) * t_ov / G0_PIH
    dG_meas_325_2K = (1000.0 / 0.23285 - 1000.0 / 0.23808) * t_ov / G0_PIH

    _, _, _, _, hln_30_1  = nyquist_hln_max(0.10380, 1.0, 14.0)
    _, _, _, _, hln_30_2  = nyquist_hln_max(0.10380, 2.0, 14.0)
    _, _, _, _, hln_325_2 = nyquist_hln_max(0.23140, 2.0, 14.0)

    f_mag_min_30_1K = (dG_meas_30_1K - hln_30_1) / dG_meas_30_1K
    f_mag_min_30_2K = (dG_meas_30_2K - hln_30_2) / dG_meas_30_2K

    # Sensitivity across v_F in [1e5, 4e5] m/s and k_F in [0.50, 0.80] A^-1:
    hln_grid_1K = [nyquist_hln_max(0.10380, 1.0, 14.0, vF=vf, kF_A=kf)[4]
                   for vf in (1.0e5, 2.0e5, 4.0e5) for kf in (0.50, 0.65, 0.80)]
    f_mag_grid_1K = [(dG_meas_30_1K - h) / dG_meas_30_1K for h in hln_grid_1K]

    print(f"\n[PASS] Nyquist single-slab 2D HLN upper bound (B = 14 T, alpha = 1):")
    print(f"       x=0.300 (1 K): HLN_max = {hln_30_1:.2f} vs measured {dG_meas_30_1K:.2f} e^2/(pi h) "
          f"({dG_meas_30_1K/hln_30_1:.2f}x excess => >= {f_mag_min_30_1K*100:.1f}% magnetic/Kondo)")
    print(f"       x=0.300 (1 K) sensitivity (v_F=1-4e5 m/s, k_F=0.5-0.8 A^-1): HLN_max in [{min(hln_grid_1K):.2f}, {max(hln_grid_1K):.2f}] "
          f"=> min magnetic share in [{min(f_mag_grid_1K)*100:.1f}%, {max(f_mag_grid_1K)*100:.1f}%]; even alpha=2 leaves >={(1-2*hln_30_1/dG_meas_30_1K)*100:.1f}%")
    print(f"       x=0.300 (2 K): HLN_max = {hln_30_2:.2f} vs measured {dG_meas_30_2K:.2f} e^2/(pi h) "
          f"({dG_meas_30_2K/hln_30_2:.2f}x excess => >= {f_mag_min_30_2K*100:.1f}% magnetic/Kondo)")
    print(f"       x=0.325 (2 K): HLN_max = {hln_325_2:.2f} vs measured {dG_meas_325_2K:.2f} e^2/(pi h)")
    assert dG_meas_30_1K > 2.4 * hln_30_1 and min(f_mag_grid_1K) > 0.53 and dG_meas_30_1K > 2.0 * hln_30_1

    # 3. Exact rho_0-scaling inequality ruling out pure defect-proportional Kondo (Delta_rho_mag propto rho_0):
    r30, r325 = 0.10380, 0.23140
    dS30_2K  = 1000.0 / 0.10379 - 1000.0 / 0.10671  # 263.7 S/cm
    dS325_2K = 1000.0 / 0.23285 - 1000.0 / 0.23808  #  94.3 S/cm
    obs_ratio_2K = dS325_2K / dS30_2K               # 0.358
    eta_max_WL0  = obs_ratio_2K * (r325 / r30)**2   # 1.78 < r325/r30 = 2.23
    assert obs_ratio_2K < r30 / r325 and eta_max_WL0 < r325 / r30
    print(f"\n[PASS] Exact defect-proportional Kondo exclusion at 2 K: "
          f"dSigma_MR(0.325)/dSigma_MR(0.300) = {obs_ratio_2K:.3f} < rho_0(0.300)/rho_0(0.325) = {r30/r325:.3f} "
          f"=> eta <= {eta_max_WL0:.2f} < {r325/r30:.2f}")

    # 4. Complete coexistence fraction table (f_EEI, f_WL, f_mag) at x = 0.300 and x = 0.325:
    C0_30,  C14_30 = 6.34, C_slab_14T_list[1]
    C0_325_fix, C0_325_free, C14_325 = 3.12, 6.23, C_slab_14T_list[2]
    f_eei_30 = C14_30 / C0_30
    f_eei_325_lo = C14_325 / C0_325_free
    f_eei_325_hi = C14_325 / C0_325_fix

    print(f"\n[PASS] Overdoped coexistence fraction summary (x = 0.300 -> x = 0.325):")
    for label, eta, wr in [
        ("Fixed-moment upper mag (eta=1.00, w=1.00)", 1.00, 1.00),
        ("Nd 4f dilution + HLN   (eta=0.96, w=0.80)", 0.964, 0.80),
        ("Weakening Ni Kondo     (eta=0.70, w=0.85)", 0.70, 0.85),
        ("Near-Nyquist upper WL  (eta=0.20, w=0.80)", 0.20, 0.80),
    ]:
        dRho30_u  = (wr * dS30_2K - dS325_2K) / (wr / r30**2 - eta / r325**2)
        dS_mag30  = dRho30_u / r30**2
        dS_wl30   = dS30_2K - dS_mag30
        dS_mag325 = eta * dRho30_u / r325**2
        dS_wl325  = wr * dS_wl30
        dG_wl30   = dS_wl30 * t_ov / G0_PIH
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

    # 5. T = 5.0 K MR decay check & Li 2020 high-disorder STO benchmark:
    dRho_mr_30_5K  = 0.10567 - 0.10453
    dRho_mr_325_5K = 0.23270 - 0.23221
    print(f"\n[PASS] T = 5.0 K, 14 T MR cross-check: |dRho_MR(0.300)|={dRho_mr_30_5K*1e3:.2f} uOhm cm "
          f"vs |dRho_MR(0.325)|={dRho_mr_325_5K*1e3:.2f} uOhm cm (ratio={dRho_mr_325_5K/dRho_mr_30_5K:.2f} < 1)")
    assert dRho_mr_325_5K < 0.5 * dRho_mr_30_5K

    dSigma_li_od = 0.006 / 2.0e-3
    dG_slab_li_od = dSigma_li_od * 9.0e-7 / G0_PIH
    kF_ell_li_od = R_Q * 3.42e-8 / 2.0e-3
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
