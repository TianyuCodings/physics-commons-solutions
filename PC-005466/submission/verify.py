#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-005466 (revision round 2):
Doping and disorder dependence of the resistivity upturn in Nd_{1-x}Sr_xNiO_2 films.

Uses Python 3 standard library, numpy, and scipy ONLY (no network, no external files).
Specifically verifies:
  - Part A (Round-1 point 2, preserved): Fixed-x = 0 disorder scaling (Parzyck et al., PRX 2025,
    arXiv:2410.02007), direct AICc/BIC/residual comparison between constant-DeltaSigma + f_int
    (Model M4) and zero-intercept power laws (M7: u = a*rho_0^b, M9: saturating power law),
    clean-limit discrimination threshold rho_0*, V-shaped atomic-H annealing and XAS trends,
    and explicit zero-dof audit of the 2-film x = 0.075 LSAT vs. STO solve.
  - Part B (Round-1 point 1, preserved): Algebraic audit of Lee et al. (Nature 2023, arXiv:2203.02580)
    SI Table S2; exact multiband conductivity-space Hall formula S_Hall = 2*w_h*mu_h - 2*w_e*mu_e
    verifying the hole-band WL + EEI counterexample (S ~ +10.4, gamma_H ~ 4); Stage 1 / Stage 2
    crossover at T ~ 8 K; exact 2D Zeeman-EEI + HLN MR audit; Brillouin nonlinearity check;
    and Shao et al. (NSR 2023) audit.
  - Part C (Round-2 points 1 & 2, thoroughly revised):
      (C1, Round-2 point 2) Honest per-film audit of Eq. (11) T_upturn(14 T)/rho_0 vs. the
        weak-coupling RPA band [14.96, 17.27] K/(mOhm cm) (C_slab in [0.75, 1.00]), verifying
        that x = 0.275 (11.50, C_slab = 0.471) and x = 0.300 (13.44, C_slab = 0.536) fall
        10-33% below it; exact Zala-Narozhny-Aleiner (PRB 64, 214204, 2001; PRB 65, 020201, 2002)
        diffusive 2D Fermi-liquid Zeeman EEI function K_d(h, F_0^sigma) cross-verified against
        Lee-Ramakrishnan g_2(h_Z) to < 5e-4, accounting for C_slab = 0.47-0.54 via correlated
        F_0^sigma ~ -0.56 to -0.60 plus partial slab-to-multilayer decoupling at x = 0.325
        (L_{T,perp}(4 K) = 1.57-3.67 nm < t = 5.04 nm); and thickness-tolerance check.
      (C2, Round-2 point 1) Unconditional single-film Nyquist HLN bounds at x = 0.300 (>= 60.0%
        magnetic share of 14 T MR at 1 K; >= 51.9% at 2 K) vs. virtually unconstrained x = 0.325
        (>= 1.3% at 2 K); exact two-film (w_ratio, eta) coexistence map proving conditional
        thresholds (eta <= 1.78 iff w_ratio >= 0.358; defect-proportional eta = 2.23 admissible
        for all w_ratio <= 0.260; crossover threshold eta_cross(w_ratio) = 1.25-1.52); and exact
        verification of BOTH reviewer counterexamples:
          - Counterexample A (eta = 1.60, w_ratio = 0.80): satisfies 2 K, 14 T data and both
            HLN ceilings with f_mag(0.325) = 55.1-69.2% (still magnetic-dominated!).
          - Counterexample B (eta = 2.23, w_ratio = 0.20): satisfies 2 K, 14 T data and both
            HLN ceilings with phi_1(0.300) = 63.5% (f_mag(0.300) = 58.1%, f_mag(0.325) = 52.7-66.2%).
"""

import sys
import numpy as np
from scipy import stats, optimize, special, integrate

# =============================================================================
# Fundamental physical constants (CODATA 2018 / SI exact definitions)
# =============================================================================
E_CHG   = 1.602176634e-19       # C
H_PL    = 6.62607015e-34        # J s
HBAR    = H_PL / (2.0 * np.pi)  # J s
K_B     = 1.380649e-23          # J / K
MU_B    = 9.2740100783e-24      # J / T
R_Q     = H_PL / (E_CHG**2)     # 25812.80745 Ohm
G0_PIH  = (E_CHG**2) / (np.pi * H_PL)  # e^2 / (pi h) = e^2 / (2 pi^2 hbar) = 1.233154e-5 S
EULER_C = 0.5772156649015328606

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


def zna_Kd_diffusive(h: float, F0s: float, Nsum: int = 30000) -> float:
    """
    Exact 2D diffusive Zeeman magnetoconductivity function K_d(h, F_0^sigma) from
    Zala, Narozhny & Aleiner, PRB 65, 020201(R) (2002) [cond-mat/0109531], Eq. (15) (with Eq. (11)):
        sigma(H, T) - sigma(0, T) = (e^2 / (pi hbar)) * K_d(E_z / (2 pi k_B T), F_0^sigma)
                                  = 2 * pi * (e^2 / (pi h)) * K_d(h, F_0^sigma).
    As F_0^sigma -> 0^-, K_d(h, F_0^sigma) -> +(F_0^sigma / (2 pi)) * g_2(2 pi h) < 0 (positive MR).
    """
    n = np.arange(1, Nsum + 1, dtype=np.float64)
    a = 1.0 + F0s
    term1 = (1.0 / n) * np.log((n**2 + h**2) / (n**2 + (h / a)**2))
    term2 = -(4.0 * h / n**2) * (np.arctan(h / n) - np.arctan(h / (n * a)))
    psi_term = EULER_C + np.real(special.digamma(1.0 - 1j * h / a))
    return float(-(1.0 / (2.0 * np.pi * F0s)) * np.sum(term1 + term2) - (1.0 / np.pi) * psi_term)


def zna_C_eff(h: float, F0s: float) -> float:
    """
    Exact effective 2D diffusive ln(T) conductance coefficient C_eff(h, F_0^sigma) in units of e^2/(pi h):
        C_eff(h, F_0^sigma) = 1 + 3*c_t(F_0^sigma) - 2*pi * d[K_d(h, F_0^sigma)]/d(ln h),
    where c_t(F_0^sigma) = 1 - ln(1 + F_0^sigma)/F_0^sigma and h = g*mu_B*B / (2*pi*k_B*T).
    As h -> infinity, C_eff -> 1 + c_t(F_0^sigma) = 2 - ln(1 + F_0^sigma)/F_0^sigma.
    """
    eps = 1e-4
    dKd_dlnh = (zna_Kd_diffusive(h * np.exp(eps), F0s) - zna_Kd_diffusive(h * np.exp(-eps), F0s)) / (2.0 * eps)
    ct = 1.0 - np.log(1.0 + F0s) / F0s
    return float(1.0 + 3.0 * ct - 2.0 * np.pi * dKd_dlnh)


# =============================================================================
# PART A: FIXED-x DISORDER & APICAL-OXYGEN SCALING (ROUND-1 POINT 2, PRESERVED)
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
    f_int_0075 = (dsig_lsat - dsig_sto) / (sigmin_lsat - sigmin_sto)
    dS_dis_0075 = dsig_sto - f_int_0075 * sigmin_sto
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
# (ROUND-1 POINT 1, PRESERVED)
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

    # --- B3: EXACT MULTIBAND HALL FORMULA & HOLE-WL + EEI COUNTEREXAMPLE ---
    mu_h_ex = r_s1.slope                         # 10.37 cm^2/Vs
    int_s1  = -r_s1.intercept                    # sig_e*(mu_h + mu_e)
    sig_e_ex = 2500.0                            # S/cm
    mu_e_ex  = int_s1 / sig_e_ex - mu_h_ex       # 19.86 cm^2/Vs
    ne_ex_uc = (sig_e_ex / (E_CHG * mu_e_ex)) * V_uc
    sig_h_40 = sxx_e[10] - sig_e_ex              # 2754.9 S/cm
    sxy_40_m = mu_h_ex * sig_h_40 - mu_e_ex * sig_e_ex

    sxx_s1 = sxx_e[m_reg1]
    dsig_s1 = sxx_s1 - sxx_e[10]
    rho_s1 = 1000.0 / sxx_s1

    sxy_ce_lin = sxy_40_m + 2.0 * mu_h_ex * (0.50 * dsig_s1)
    RH_ce_lin  = sxy_ce_lin / (sxx_s1**2)
    r_ce_lin   = stats.linregress(sxx_s1, sxy_ce_lin)
    g_ce_lin   = stats.linregress(np.log(rho_s1), np.log(np.abs(RH_ce_lin)))

    RH_h0 = mu_h_ex / sig_h_40
    sxy_ce_nl50 = RH_h0 * (sig_h_40 + 0.50 * dsig_s1)**2 - mu_e_ex * sig_e_ex
    RH_ce_nl50  = sxy_ce_nl50 / (sxx_s1**2)
    r_ce_nl50   = stats.linregress(sxx_s1, sxy_ce_nl50)
    g_ce_nl50   = stats.linregress(np.log(rho_s1), np.log(np.abs(RH_ce_nl50)))

    sxy_ce_nl54 = RH_h0 * (sig_h_40 + 0.54 * dsig_s1)**2 - mu_e_ex * sig_e_ex
    RH_ce_nl54  = sxy_ce_nl54 / (sxx_s1**2)
    r_ce_nl54   = stats.linregress(sxx_s1, sxy_ce_nl54)
    g_ce_nl54   = stats.linregress(np.log(rho_s1), np.log(np.abs(RH_ce_nl54)))

    muH_40 = sxy_40_m / sxx_e[10]
    gamma_analytic_50 = 2.0 + (2.0 * 0.50 * mu_h_ex) / abs(muH_40)
    assert abs(r_ce_lin.slope - mu_h_ex) < 1e-10
    assert 3.8 < g_ce_lin.slope < 4.3 and 3.7 < g_ce_nl50.slope < 4.2
    assert abs(r_ce_nl54.slope - r_s1.slope) < 0.1

    print(f"\n[PASS] HOLE-WL + EEI COUNTEREXAMPLE VERIFIED (mu_h={mu_h_ex:.2f}, mu_e={mu_e_ex:.2f}, sig_e={sig_e_ex:.0f} S/cm, n_e={ne_ex_uc:.3f}/u.c.):")
    print(f"       50% hole-WL + 50% EEI (linearized):      S_Hall = {r_ce_lin.slope:+.2f} cm^2/Vs, gamma_H = {g_ce_lin.slope:.2f} ± {g_ce_lin.stderr:.2f} (40K inst. gamma_H={gamma_analytic_50:.2f})")
    print(f"       50% hole-WL + 50% EEI (exact R_Hh=const): S_Hall = {r_ce_nl50.slope:+.2f} cm^2/Vs, gamma_H = {g_ce_nl50.slope:.2f} ± {g_ce_nl50.stderr:.2f}")
    print(f"       54% hole-WL + 46% EEI (exact R_Hh=const): S_Hall = {r_ce_nl54.slope:+.2f} cm^2/Vs, gamma_H = {g_ce_nl54.slope:.2f} ± {g_ce_nl54.stderr:.2f} (matches Stage 1 obs!)")

    # --- B4: INDEPENDENT QUANTITATIVE MR & AMPLITUDE AUDIT OF STAGE 1 HOLE-WL + EEI ---
    N_uc_0075 = 15.0
    t_0075 = N_uc_0075 * c_lsat
    C_slab_tot_s1 = dS_reg1 * t_0075 / (G0_PIH * np.log(40.0 / 8.0))
    C_slab_half   = 0.50 * C_slab_tot_s1
    C_plane_half  = C_slab_half / N_uc_0075

    g2_01 = lee_ramakrishnan_g2(0.1)
    assert abs(g2_01 / 0.01 - 3.0 * special.zeta(3) / (4.0 * np.pi**2)) < 1e-4
    hZ_8K = 2.0 * MU_B * 14.0 / (K_B * 8.0)
    g2_8K = lee_ramakrishnan_g2(hZ_8K)
    hZ_043K = 2.0 * MU_B * 14.0 / (K_B * 0.43)
    g2_043K = lee_ramakrishnan_g2(hZ_043K)
    assert abs(g2_043K - np.log(hZ_043K / 1.3)) < 1e-3

    F_max_50 = (4.0 / 3.0) * (1.0 - C_plane_half)
    dS_Z_max_8K = N_uc_0075 * (F_max_50 / 2.0) * g2_8K * G0_PIH / t_0075
    dS_Z_max_043K = N_uc_0075 * (F_max_50 / 2.0) * g2_043K * G0_PIH / t_0075

    nyq_results = []
    for sig_h_v in [2000.0, 2755.0]:
        rho_h = 1.0 / sig_h_v
        Rsq_pl = rho_h / c_lsat
        g_pl = R_Q / Rsq_pl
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

    print(f"\n[PASS] Stage 1 MR & amplitude audit of 50/50 hole-band WL + EEI (t={t_0075*1e7:.2f} nm, N={N_uc_0075:.0f} planes):")
    print(f"       Amplitude: C_slab_tot = {C_slab_tot_s1:.2f} (50% WL -> C_slab={C_slab_half:.2f} >> 2-3, EXCLUDES single-slab N_eff=1!);")
    print(f"       Decoupled 15-plane limit: C_plane_WL = C_plane_EEI = {C_plane_half:.3f} => F_tilde <= {F_max_50:.3f},")
    print(f"       Max positive Zeeman EEI MR at 8 K, 14 T (h_Z={hZ_8K:.2f}, g2={g2_8K:.3f}): |dSigma_Z| <= {dS_Z_max_8K:.1f} S/cm (+{dS_Z_max_8K/sxx_e[5]*100:.2f}%).")
    for sig_h_v, vF_val, g_pl, ell_nm, Bp_N, dS_N, mr_wl, mr_net in nyq_results:
        print(f"       AAK Nyquist 15-plane hole-WL (sig_h={sig_h_v:.0f}, g={g_pl:.2f}, ell={ell_nm:.2f} nm, vF={vF_val:.0e}): "
              f"B_phi,N(8K)={Bp_N:.2f} T -> WL MR={mr_wl:+.2f}%, net w/ max Zeeman={mr_net:+.2f}% (vs obs {mr14[5]*100:+.2f}%)")
    assert abs(nyq_results[1][7] - mr14[5] * 100.0) < 0.25

    for p_exp in [1.0, 2.0]:
        N_alpha = C_slab_half / p_exp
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
        assert bp_bounds[1][2] > 1.0

    print(f"       At 0.43 K, 14 T (h_Z={hZ_043K:.1f}, g2={g2_043K:.2f}): max positive Zeeman EEI |dSigma_Z| = {dS_Z_max_043K:.0f} S/cm.")

    # --- B5: Brillouin nonlinearity check against low-T_K Kondo AHE ---
    for TK_test, T_test in [(5.0, 2.0), (5.0, 0.43), (15.6, 0.43)]:
        xZ = (2.0 * MU_B * 14.0) / (2.0 * K_B * (T_test + TK_test))
        nl_dev = 1.0 - np.tanh(xZ) / xZ
        print(f"[PASS] Kondo Brillouin nonlinearity at 14 T (T_K={TK_test}K, T={T_test}K): "
              f"x_Z={xZ:.2f}, curvature = {nl_dev*100:.1f}% (vs strictly linear rho_yx(B) up to 14 T)")
    wct = 1e-3 * 14.0
    print(f"       Ordinary 2-band (omega_c*tau)^2 at 14 T (mu=10 cm^2/Vs): {(wct**2)*100:.4f}%")

    # --- B6: Cross-doping check on Lee 2023 ED Figs. 2 & 4 ---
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
    t_shao = 8.48e-7
    c_shao = 3.333e-8
    N_shao = t_shao / c_shao
    beta_film = 6.96
    beta_plane = beta_film / N_shao
    dsigma_dlnT_shao = beta_film * G0_PIH / t_shao
    rho_shao = 0.95e-3
    kF_ell_shao = R_Q * c_shao / rho_shao
    ell_shao = kF_ell_shao / 0.65e10
    D_par_shao = 0.5 * 2.0e5 * ell_shao
    L_T_par_shao = np.sqrt(HBAR * D_par_shao / (K_B * 15.0)) * 1e9
    L_T_perp_shao = (0.15 * L_T_par_shao, 0.35 * L_T_par_shao)
    mr_perp_shao, mr_par_shao = -0.95, -0.65
    mr_orb_shao = mr_perp_shao - mr_par_shao
    f_orb_shao  = mr_orb_shao / mr_perp_shao
    f_iso_shao  = mr_par_shao / mr_perp_shao
    ell_B_9T = np.sqrt(HBAR / (E_CHG * 9.0)) * 1e9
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
# (ROUND-2 POINTS 1 & 2 — HONEST SHORTFALL ACCOUNTING & CONDITIONAL COEXISTENCE MAP)
# Sources: Lee et al. (2023) Fig. 4a-d, Zala-Narozhny-Aleiner (PRB 2001/2002),
#          Li et al. (2020) Fig. S2h/S4d, Zeng et al. (2020), Wang et al. (PRB 2025)
# =============================================================================
def verify_part_C():
    section("PART C: OVERDOPED 14 T EEI SHORTFALL AUDIT & CONDITIONAL COEXISTENCE MAP (x >= 0.25)")

    c_ov = 3.36e-8      # cm (Lee 2023 ED Fig. 1c: 3.35-3.37 A)
    N_uc = 15.0         # Methods p. 10: ~15 u.c.
    t_ov = N_uc * c_ov  # 5.04e-7 cm = 5.04 nm
    Ez_14T_K = 2.0 * MU_B * 14.0 / K_B  # 18.81 K

    # --- C1 (ROUND-2 POINT 2): Honest audit of T_upturn(14 T)/rho_0 vs C_slab in [0.75, 1.00] ---
    # Columns: (x, T_upturn(14T) [K], A [mOhm cm K^-2], rho(20K) [mOhm cm], rho_0 [mOhm cm])
    p4d = [
        (0.275, 0.940, 4.355e-5, 0.0926, 0.08171),
        (0.300, 1.395, 3.630e-5, 0.1127, 0.10380),
        (0.325, 3.997, 4.315e-5, 0.2494, 0.23140),
    ]
    A_mean = float(np.mean([r[2] for r in p4d]))  # 4.10e-5 mOhm cm K^-2
    slope_rpa_avg_lo = np.sqrt(1e-3 * 0.75 * G0_PIH / (2.0 * t_ov * A_mean))
    slope_rpa_avg_hi = np.sqrt(1e-3 * 1.00 * G0_PIH / (2.0 * t_ov * A_mean))

    print(f"[PASS] ROUND-2 POINT 2 AUDIT — Weak-coupling RPA band C_slab in [0.75, 1.00] vs. Lee Fig. 4(d):")
    print(f"       t = {t_ov*1e7:.2f} nm ({N_uc:.0f} u.c.), A_avg = {A_mean*1e5:.2f}e-5 mOhm cm K^-2 -> RPA band [{slope_rpa_avg_lo:.2f}, {slope_rpa_avg_hi:.2f}] K/(mOhm cm)")

    C_slab_14T_list = []
    for xv, tup, Aval, r20, r0v in p4d:
        obs_slope = tup / r0v
        C_slab = (2.0 * Aval * (tup**2)) / (1e-3 * (r0v**2) * G0_PIH / t_ov)
        C_plane = C_slab / N_uc
        C_slab_14T_list.append(C_slab)
        s_ind_lo = np.sqrt(1e-3 * 0.75 * G0_PIH / (2.0 * t_ov * Aval))
        s_ind_hi = np.sqrt(1e-3 * 1.00 * G0_PIH / (2.0 * t_ov * Aval))
        short_avg = (obs_slope / slope_rpa_avg_lo - 1.0) * 100.0, (obs_slope / slope_rpa_avg_hi - 1.0) * 100.0
        short_ind = (obs_slope / s_ind_lo - 1.0) * 100.0, (obs_slope / s_ind_hi - 1.0) * 100.0
        N_req_075 = N_uc * (0.75 / C_slab)
        print(f"       x={xv:.3f}: obs T_up/rho_0 = {obs_slope:5.2f} K/(mOhm cm), C_slab(14T) = {C_slab:.3f} (C_plane={C_plane:.4f})")
        print(f"         vs A_avg RPA [{slope_rpa_avg_lo:.2f}, {slope_rpa_avg_hi:.2f}]: delta = [{short_avg[0]:+.1f}%, {short_avg[1]:+.1f}%]; "
              f"vs A(x) RPA [{s_ind_lo:.2f}, {s_ind_hi:.2f}]: delta = [{short_ind[0]:+.1f}%, {short_ind[1]:+.1f}%]; "
              f"forcing C=0.75 via thickness alone needs {N_req_075:.1f} u.c.")
    # Explicitly assert that x=0.275 and x=0.300 fall strictly BELOW the RPA [0.75, 1.00] band:
    assert p4d[0][1] / p4d[0][4] < slope_rpa_avg_lo and C_slab_14T_list[0] < 0.55
    assert p4d[1][1] / p4d[1][4] < slope_rpa_avg_lo and C_slab_14T_list[1] < 0.60
    assert C_slab_14T_list[2] > 1.00  # x=0.325 sits at/slightly above C=1
    assert abs(15.0 * 0.035 - C_slab_14T_list[0]) < 0.08  # Inset 4a direct C_slab = 0.525 check

    # Exact cross-check of Zala-Narozhny-Aleiner K_d(h, F_0^sigma) against Lee-Ramakrishnan g_2(h_Z) as F_0^sigma -> 0^-:
    # K_d(h, F_0^sigma) -> +(F_0^sigma / (2 pi)) * g_2(2 pi h) < 0 for F_0^sigma < 0 (positive MR).
    max_zna_lr_diff = 0.0
    for hZ_chk in [0.5, 2.35, 4.71, 13.48, 20.01]:
        g2_lr  = lee_ramakrishnan_g2(hZ_chk)
        kd_val = zna_Kd_diffusive(hZ_chk / (2.0 * np.pi), -1e-4)
        assert kd_val < 0.0
        g2_zna = 2.0 * np.pi * kd_val / (-1e-4)
        max_zna_lr_diff = max(max_zna_lr_diff, abs(g2_lr - g2_zna))
    assert max_zna_lr_diff < 5e-4

    # Weak-coupling RPA lower edge C = 0.75 corresponds to F_0^sigma = -0.371 (Stoner 1.59):
    F0_rpa_edge = optimize.brentq(lambda f: (2.0 - np.log(1.0 + f) / f) - 0.75, -0.95, -0.01)
    F0_275 = optimize.brentq(lambda f: zna_C_eff(Ez_14T_K / (2.0 * np.pi * 0.940), f) - C_slab_14T_list[0], -0.90, -0.05)
    F0_275_ins = optimize.brentq(lambda f: zna_C_eff(Ez_14T_K / (2.0 * np.pi * 0.940), f) - 0.525, -0.90, -0.05)
    F0_300 = optimize.brentq(lambda f: zna_C_eff(Ez_14T_K / (2.0 * np.pi * 1.395), f) - C_slab_14T_list[1], -0.90, -0.05)
    C_325_zna_lo = zna_C_eff(Ez_14T_K / (2.0 * np.pi * 3.997), -0.60)
    C_325_zna_hi = zna_C_eff(Ez_14T_K / (2.0 * np.pi * 3.997), -0.55)
    dGZ_1K_300 = 2.0 * np.pi * zna_Kd_diffusive(Ez_14T_K / (2.0 * np.pi * 1.0), F0_300)
    dGZ_1K_275 = 2.0 * np.pi * zna_Kd_diffusive(Ez_14T_K / (2.0 * np.pi * 1.0), F0_275)
    assert abs(F0_rpa_edge - (-0.371)) < 0.005
    assert -0.62 < F0_275 < -0.58 and -0.59 < F0_300 < -0.54
    assert dGZ_1K_275 < -3.4 and dGZ_1K_300 < -3.0

    print(f"\n[PASS] Exact ZNA (2001/2002) Fermi-liquid triplet accounting (ZNA vs LR85 g_2 max diff = {max_zna_lr_diff:.2e}):")
    print(f"       Weak-coupling C >= 0.75 requires F_0^sigma >= {F0_rpa_edge:.3f} (Stoner <= {1/(1+F0_rpa_edge):.2f}).")
    print(f"       Exact finite-h ZNA C_eff(h, F_0^sigma) matches:")
    print(f"         x=0.275 (h={Ez_14T_K/(2*np.pi*0.940):.2f}, C_slab={C_slab_14T_list[0]:.3f}): F_0^sigma = {F0_275:.3f} (Stoner={1/(1+F0_275):.2f}); Inset 4a (0.525): F_0^sigma = {F0_275_ins:.3f}")
    print(f"         x=0.300 (h={Ez_14T_K/(2*np.pi*1.395):.2f}, C_slab={C_slab_14T_list[1]:.3f}): F_0^sigma = {F0_300:.3f} (Stoner={1/(1+F0_300):.2f})")
    print(f"         x=0.325 (h={Ez_14T_K/(2*np.pi*3.997):.2f}): single-slab ZNA rises to C_eff in [{C_325_zna_lo:.3f}, {C_325_zna_hi:.3f}] (F_0^sigma in [-0.60, -0.55])")
    print(f"         Associated 1 K, 14 T positive Zeeman EEI MR at fitted F_0^sigma in [{F0_275:.3f}, {F0_300:.3f}]: "
          f"dG_Z = [{dGZ_1K_275:.2f}, {dGZ_1K_300:.2f}] e^2/(pi h) (strengthens x=0.300 magnetic bound!).")

    # Dimensionality check BOTH at T = 2 K AND at each film's actual T_upturn(14 T):
    print("\n[PASS] Dimensionality check at T = 2 K and at actual T_upturn(14 T) (k_F = 0.65 A^-1, v_F = 2e5 m/s):")
    for xv, tup, _, _, r0v in p4d:
        kF_ell = R_Q * c_ov / (r0v * 1e-3)
        ell = kF_ell / 0.65e10
        D_par = 0.5 * 2.0e5 * ell
        LT2_par   = np.sqrt(HBAR * D_par / (K_B * 2.0)) * 1e9
        LTup_par  = np.sqrt(HBAR * D_par / (K_B * tup)) * 1e9
        print(f"       x={xv:.3f}: k_F*ell={kF_ell:5.2f}, ell={ell*1e9:.2f} nm | "
              f"L_T,perp(2K)=[{0.15*LT2_par:.2f}, {0.35*LT2_par:.2f}] nm | "
              f"L_T,perp(T_up={tup:.2f}K)=[{0.15*LTup_par:.2f}, {0.35*LTup_par:.2f}] nm vs t={t_ov*1e7:.2f} nm")
        assert kF_ell > 3.5
    # Verify partial decoupling at x=0.325, T_up=4.00 K (L_T,perp < t):
    kFe_325 = R_Q * c_ov / (p4d[2][4] * 1e-3)
    LTup_325_hi = 0.35 * np.sqrt(HBAR * (0.5 * 2.0e5 * (kFe_325 / 0.65e10)) / (K_B * p4d[2][1])) * 1e9
    assert LTup_325_hi < t_ov * 1e7

    # --- C2 (ROUND-2 POINT 1): Single-film HLN bounds + exact conditional (w_ratio, eta) map ---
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

    r30, r325 = 0.10380, 0.23140
    r_ratio = r325 / r30       # 2.2293
    r_sq = r_ratio**2          # 4.9697

    dS30_1K  = 1000.0 / 0.10380 - 1000.0 / 0.10782
    dS30_2K  = 1000.0 / 0.10379 - 1000.0 / 0.10671  # 263.65 S/cm
    dS325_2K = 1000.0 / 0.23285 - 1000.0 / 0.23808  #  94.34 S/cm
    dG_meas_30_1K  = dS30_1K * t_ov / G0_PIH        # 14.68 e^2/(pi h)
    dG_meas_30_2K  = dS30_2K * t_ov / G0_PIH        # 10.78 e^2/(pi h)
    dG_meas_325_2K = dS325_2K * t_ov / G0_PIH       #  3.86 e^2/(pi h)
    R_sig = dS325_2K / dS30_2K                      # 0.3578

    _, _, _, BpN_30_1,  hln_30_1  = nyquist_hln_max(r30, 1.0, 14.0)
    _, _, _, BpN_30_2,  hln_30_2  = nyquist_hln_max(r30, 2.0, 14.0)
    _, _, _, BpN_325_2, hln_325_2 = nyquist_hln_max(r325, 2.0, 14.0)

    phi1_min_1K = (dG_meas_30_1K - hln_30_1) / dG_meas_30_1K    # 0.6000
    phi1_min_2K = (dG_meas_30_2K - hln_30_2) / dG_meas_30_2K    # 0.5190
    phi2_min_2K = max(0.0, (dG_meas_325_2K - hln_325_2) / dG_meas_325_2K)  # 0.0127
    w_nyq_ratio = hln_325_2 / hln_30_2                          # 0.7345

    hln_grid_1K = [nyquist_hln_max(r30, 1.0, 14.0, vF=vf, kF_A=kf)[4]
                   for vf in (1.0e5, 2.0e5, 4.0e5) for kf in (0.50, 0.65, 0.80)]
    f_mag_grid_1K = [(dG_meas_30_1K - h) / dG_meas_30_1K for h in hln_grid_1K]

    C0_30,  C14_30 = 6.34, C_slab_14T_list[1]
    C0_325_fix, C0_325_free, C14_325 = 3.12, 6.23, C_slab_14T_list[2]
    f_14T_30     = C14_30 / C0_30         # 8.45%
    f_14T_325_lo = C14_325 / C0_325_free  # 16.89%
    f_14T_325_hi = C14_325 / C0_325_fix   # 33.73%

    print(f"\n[PASS] UNCONDITIONAL single-film Nyquist HLN bounds (B = 14 T, alpha = 1):")
    print(f"       x=0.300 (1 K): HLN_max = {hln_30_1:.2f} vs meas {dG_meas_30_1K:.2f} e^2/(pi h) "
          f"({dG_meas_30_1K/hln_30_1:.2f}x => phi_1 >= {phi1_min_1K*100:.1f}%, f_mag in [{(1-f_14T_30)*phi1_min_1K*100:.1f}%, {(1-f_14T_30)*100:.1f}%])")
    print(f"         (v_F=1-4e5 m/s, k_F=0.5-0.8 A^-1: HLN_max in [{min(hln_grid_1K):.2f}, {max(hln_grid_1K):.2f}] "
          f"=> phi_1 >= [{min(f_mag_grid_1K)*100:.1f}%, {max(f_mag_grid_1K)*100:.1f}%]; even alpha=2 => >={(1-2*hln_30_1/dG_meas_30_1K)*100:.1f}%)")
    print(f"       x=0.300 (2 K): HLN_max = {hln_30_2:.2f} vs meas {dG_meas_30_2K:.2f} e^2/(pi h) "
          f"({dG_meas_30_2K/hln_30_2:.2f}x => phi_1 >= {phi1_min_2K*100:.1f}%, f_mag in [{(1-f_14T_30)*phi1_min_2K*100:.1f}%, {(1-f_14T_30)*100:.1f}%])")
    print(f"       x=0.325 (2 K): HLN_max = {hln_325_2:.2f} vs meas {dG_meas_325_2K:.2f} e^2/(pi h) "
          f"({dG_meas_325_2K/hln_325_2:.2f}x => phi_2 in [{phi2_min_2K*100:.1f}%, 100.0%], f_mag in [{(1-f_14T_325_hi)*phi2_min_2K*100:.1f}%, {(1-f_14T_325_lo)*100:.1f}%] UNCONSTRAINED!)")
    assert dG_meas_30_1K > 2.4 * hln_30_1 and min(f_mag_grid_1K) > 0.53 and dG_meas_30_1K > 2.0 * hln_30_1
    assert phi2_min_2K < 0.02

    # Exact two-film conditional thresholds in (w_ratio, eta) space:
    eta_max_wR     = r_sq * R_sig                     # 1.778 (holds iff w_ratio >= R_sig = 0.3578)
    eta_max_global = r_sq * R_sig / phi1_min_2K       # 3.427 (achieved at w_ratio = 0)
    w_max_defprop_2K = (R_sig - phi1_min_2K / r_ratio) / (1.0 - phi1_min_2K)  # 0.2599
    w_max_defprop_1K = (R_sig - phi1_min_1K / r_ratio) / (1.0 - phi1_min_1K)  # 0.2217

    print(f"\n[PASS] ROUND-2 POINT 1 — Exact conditional thresholds in (w_ratio, eta) space (2 K, 14 T):")
    print(f"       R_sigma = dS(0.325)/dS(0.300) = {R_sig:.4f}, r = rho_0(0.325)/rho_0(0.300) = {r_ratio:.4f} (r^2 = {r_sq:.4f})")
    print(f"       eta <= r^2*R_sigma = {eta_max_wR:.3f} holds ONLY IF w_ratio >= R_sigma = {R_sig:.4f} (~0.36)!")
    print(f"       Global HLN-admissible ceiling over all w_ratio >= 0: eta_max = {eta_max_global:.3f} (at w_ratio = 0)")
    print(f"       Defect-proportional Kondo (eta = r = {r_ratio:.3f}) is ADMISSIBLE for ALL w_ratio <= {w_max_defprop_2K:.3f} "
          f"(or <= {w_max_defprop_1K:.3f} if 1 K phi_1 >= 60.0% is also imposed at 2 K)!")

    # Exact crossover threshold eta_cross(w_ratio) where f_mag(0.325) = 50%:
    phi2_c_fix  = 0.50 / (1.0 - f_14T_325_hi)  # 0.7544
    phi2_c_free = 0.50 / (1.0 - f_14T_325_lo)  # 0.6015
    w_min_cross_fix  = R_sig * (1.0 - phi2_c_fix)  / (1.0 - phi1_min_2K)  # 0.1827
    w_min_cross_free = R_sig * (1.0 - phi2_c_free) / (1.0 - phi1_min_2K)  # 0.2965
    assert abs(w_min_cross_fix - 0.1827) < 0.002 and abs(w_min_cross_free - 0.2965) < 0.002
    print(f"       Exact disorder-dominance crossover eta_cross(w_ratio) [f_mag(0.325) < 50% iff w >= w_min_cross and eta < eta_cross]:")
    print(f"         HLN-admissible domain: w_ratio >= w_min_cross = {w_min_cross_fix:.3f} (Fix-A) / {w_min_cross_free:.3f} (Free-A) "
          f"(below this, x=0.300 HLN ceiling forces magnetic dominance at x=0.325 for ALL admissible eta!)")
    for w_v in [1.00, 0.80, w_nyq_ratio, 0.60]:
        ec_free = r_sq * R_sig * phi2_c_free / (1.0 - (R_sig / w_v) * (1.0 - phi2_c_free))
        ec_fix  = r_sq * R_sig * phi2_c_fix  / (1.0 - (R_sig / w_v) * (1.0 - phi2_c_fix))
        print(f"         w_ratio = {w_v:.3f}: eta_cross = {ec_free:.3f} (Free-A) to {ec_fix:.3f} (Fix-A)")
    assert abs(eta_max_wR - 1.778) < 0.005 and eta_max_global > 3.4 and 0.25 < w_max_defprop_2K < 0.27

    # Exact 2x2 coexistence solver covering BOTH conditional disorder-dominated AND magnetic-dominated counterexamples:
    def solve_coexistence(eta, wr):
        dRho30_u  = (wr * dS30_2K - dS325_2K) / (wr / r30**2 - eta / r325**2)
        dS_mag30  = dRho30_u / r30**2
        dS_wl30   = dS30_2K - dS_mag30
        dS_mag325 = eta * dRho30_u / r325**2
        dS_wl325  = wr * dS_wl30
        dG_wl30   = dS_wl30 * t_ov / G0_PIH
        dG_wl325  = dS_wl325 * t_ov / G0_PIH
        phi1 = dS_mag30 / dS30_2K
        phi2 = dS_mag325 / dS325_2K
        f_mag30 = (1.0 - f_14T_30) * phi1
        f_wl30  = (1.0 - f_14T_30) * (1.0 - phi1)
        f_mag325_fix  = (1.0 - f_14T_325_hi) * phi2
        f_wl325_fix   = (1.0 - f_14T_325_hi) * (1.0 - phi2)
        f_mag325_free = (1.0 - f_14T_325_lo) * phi2
        f_wl325_free  = (1.0 - f_14T_325_lo) * (1.0 - phi2)
        Bp30  = optimize.brentq(lambda b: f_HLN(14.0, b) - dG_wl30,  1e-6, 1e4) if dG_wl30  > 1e-6 else np.inf
        Bp325 = optimize.brentq(lambda b: f_HLN(14.0, b) - dG_wl325, 1e-6, 1e4) if dG_wl325 > 1e-6 else np.inf
        Lp30  = np.sqrt(HBAR / (4.0 * E_CHG * Bp30))  * 1e9 if np.isfinite(Bp30)  else 0.0
        Lp325 = np.sqrt(HBAR / (4.0 * E_CHG * Bp325)) * 1e9 if np.isfinite(Bp325) else 0.0
        ok = (dS_mag30 >= -1e-9 and dS_wl30 >= -1e-9 and dS_mag325 >= -1e-9 and dS_wl325 >= -1e-9
              and dG_wl30 <= hln_30_2 + 1e-9 and dG_wl325 <= hln_325_2 + 1e-9
              and abs((dS_mag30 + dS_wl30) - dS30_2K) < 1e-9
              and abs((dS_mag325 + dS_wl325) - dS325_2K) < 1e-9)
        return dict(
            ok=ok, dRho30=dRho30_u, dRho325=eta*dRho30_u, dG_wl30=dG_wl30, dG_wl325=dG_wl325,
            phi1=phi1, phi2=phi2, f_mag30=f_mag30, f_wl30=f_wl30,
            f_mag325_fix=f_mag325_fix, f_wl325_fix=f_wl325_fix,
            f_mag325_free=f_mag325_free, f_wl325_free=f_wl325_free,
            Bp30=Bp30, Bp325=Bp325, Lp30=Lp30, Lp325=Lp325,
        )

    print(f"\n[PASS] Full conditional coexistence map (including BOTH Reviewer Counterexamples A & B):")
    scenarios = [
        ("Near-Nyquist upper WL     (eta=0.20, w=0.80)", 0.20, 0.80),
        ("Weakening Ni Kondo        (eta=0.70, w=0.85)", 0.70, 0.85),
        ("Nd 4f dilution + Nyquist  (eta=0.96, w=0.734)", 0.964, w_nyq_ratio),
        ("Fixed-moment benchmark    (eta=1.00, w=1.00)", 1.00, 1.00),
        ("COUNTEREXAMPLE A [mag x=.325] (eta=1.60, w=0.80)", 1.60, 0.80),
        ("COUNTEREXAMPLE B [def-prop]   (eta=2.23, w=0.20)", r_ratio, 0.20),
        ("Global eta_max limit          (eta=3.43, w=0.00)", eta_max_global, 0.00),
    ]
    res_map = {}
    for label, eta, wr in scenarios:
        res = solve_coexistence(eta, wr)
        res_map[label] = res
        assert res["ok"], f"Scenario failed admissibility: {label}"
        regime = "MAG-DOMINATED" if res["f_mag325_fix"] > 0.50 else "DISORDER-DOMINATED"
        print(f"       {label}: [{regime}]")
        print(f"         dRho_mag = ({res['dRho30']:.2f}, {res['dRho325']:.2f}) uOhm cm; "
              f"dG_WL = ({res['dG_wl30']:.2f}/{hln_30_2:.2f}, {res['dG_wl325']:.2f}/{hln_325_2:.2f}) e^2/(pi h); "
              f"B_phi = ({res['Bp30']:.2f}, {res['Bp325']:.2f}) T, L_phi = ({res['Lp30']:.1f}, {res['Lp325']:.1f}) nm")
        print(f"         x=0.300: phi_1={res['phi1']*100:4.1f}%, (f_mag, f_WL, f_14T)=({res['f_mag30']*100:4.1f}%, {res['f_wl30']*100:4.1f}%, {f_14T_30*100:4.1f}%)")
        print(f"         x=0.325 (Fix-A / Free-A): phi_2={res['phi2']*100:4.1f}%, f_mag={res['f_mag325_fix']*100:4.1f}%/{res['f_mag325_free']*100:4.1f}%, "
              f"f_WL={res['f_wl325_fix']*100:4.1f}%/{res['f_wl325_free']*100:4.1f}%, f_14T={f_14T_325_hi*100:4.1f}%/{f_14T_325_lo*100:4.1f}%")

    # Explicit assertions on BOTH reviewer counterexamples:
    ceA = res_map["COUNTEREXAMPLE A [mag x=.325] (eta=1.60, w=0.80)"]
    ceB = res_map["COUNTEREXAMPLE B [def-prop]   (eta=2.23, w=0.20)"]
    assert ceA["ok"] and 0.54 < ceA["f_mag325_fix"] < 0.57 and 0.68 < ceA["f_mag325_free"] < 0.71
    assert ceA["Lp30"] > 5.0 and ceA["Lp325"] > 5.0  # Well inside diffusive regime (ell = 1.29, 0.58 nm)
    assert ceB["ok"] and 0.62 < ceB["phi1"] < 0.65 and ceB["f_mag325_fix"] > 0.50
    assert ceB["Lp30"] > 5.0 and ceB["Lp325"] > 5.0

    # --- C3: 5 K vs 2 K raw MR ratio audit & Li 2020 high-disorder STO benchmark ---
    dRho_mr_30_5K  = 0.10567 - 0.10453
    dRho_mr_325_5K = 0.23270 - 0.23221
    dRho_mr_30_2K  = 0.10671 - 0.10379
    dRho_mr_325_2K = 0.23808 - 0.23285
    print(f"\n[PASS] Temperature-evolution check of raw |dRho_MR(0.325)|/|dRho_MR(0.300)|:")
    print(f"       5 K: {dRho_mr_325_5K*1e3:.2f} / {dRho_mr_30_5K*1e3:.2f} uOhm cm = {dRho_mr_325_5K/dRho_mr_30_5K:.2f}; "
          f"2 K: {dRho_mr_325_2K*1e3:.2f} / {dRho_mr_30_2K*1e3:.2f} uOhm cm = {dRho_mr_325_2K/dRho_mr_30_2K:.2f} (5 K ratio does NOT bound eta(2 K) <= 1!)")
    assert dRho_mr_325_5K / dRho_mr_30_5K < 0.5 and dRho_mr_325_2K / dRho_mr_30_2K > 1.7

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
    print("ALL VERIFICATION CHECKS FOR PC-005466 (ROUND 2) PASSED (EXIT 0).")
    print("=" * 78)
    sys.exit(0)
