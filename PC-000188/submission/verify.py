#!/usr/bin/env python3
"""Self-contained verification script for PC-000188 (Free-Neutron Lifetime Discrepancy).

Reproduces every analytical identity, numerical ODE solution, regression audit,
and end-2026 global disappearance bound reported in SOLUTION.md.
Uses only Python stdlib, numpy, and scipy; performs no network or disk I/O.
"""

import math
import time
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq, minimize_scalar
from scipy.special import erf, gamma as GammaFn, zeta
from scipy.stats import chi2, norm


def main() -> None:
    t0 = time.perf_counter()

    # =========================================================================
    # PART 1: EXACT MATHEMATICAL & NUMERICAL AUDIT OF OKS (2025, NPB 1014, 116879)
    # =========================================================================
    print("=" * 80)
    print("PART 1: EXACT AUDIT OF OKS (2025, Nucl. Phys. B 1014, 116879)")
    print("=" * 80)

    # CODATA 2022 / PDG 2026 fundamental constants
    alpha = 7.2973525643e-3
    hbar_c_MeV_fm = 197.3269804
    m_e_MeV = 0.51099895069
    h_eV_s = 4.135667696e-15
    lam_C_fm = hbar_c_MeV_fm / m_e_MeV  # 386.15926744 fm
    r_p_codata_fm = 0.84075             # CODATA 2022 rms proton charge radius
    r_p_oks_fm = 0.85                   # Oks (2025) Sec. 3 value
    R_p = r_p_codata_fm / lam_C_fm      # in natural units hbar = m_e = c = 1
    R_oks = r_p_oks_fm / lam_C_fm
    gamma_d = math.sqrt(1.0 - alpha**2)
    E_1s = gamma_d

    print(f"alpha = {alpha:.10e}, gamma = {gamma_d:.12f}")
    print(f"lambda_C = {lam_C_fm:.6f} fm | R_p(CODATA22) = {R_p:.8f} n.u. | R_oks = {R_oks:.8f} n.u.")

    # 1.1 Universal Theorem 1 on Oks Eq. (2)
    print("\n--- 1.1 Universal Impossibility of Oks Eq. (2) ---")
    for lbl, R in [("Oks R=0.85 fm", R_oks), ("CODATA22 r_p=0.84075 fm", R_p)]:
        rhs = 1.0 / (-alpha / (2.0 * R**2) - (1.0 + E_1s) / R)
        # Sharp upper bound |int_0^R V r^2 dr| <= 0.5 * alpha * R^2 for all rho >= 0, Q <= +e
        lhs_point = -0.5 * alpha * R**2 + (1.0 - E_1s) * R**3 / 3.0
        lhs_unif_R = -0.4 * alpha * R**2 + (1.0 - E_1s) * R**3 / 3.0
        Ru = math.sqrt(5.0 / 3.0) * R
        lhs_unif_rms = -(alpha / (2.0 * Ru)) * (R**3 - R**5 / (5.0 * Ru**2)) + (1.0 - E_1s) * R**3 / 3.0
        Lam = math.sqrt(12.0) / R
        I_dip, _ = quad(
            lambda r: -(alpha / r) * (1.0 - (1.0 + 0.5 * Lam * r) * math.exp(-Lam * r)) * r**2,
            0.0, R, epsabs=1e-22, epsrel=1e-13
        )
        lhs_dip = I_dip + (1.0 - E_1s) * R**3 / 3.0
        a_g = 1.5 / R**2
        I_gau, _ = quad(
            lambda r: -(alpha / r) * erf(math.sqrt(a_g) * r) * r**2,
            0.0, R, epsabs=1e-22, epsrel=1e-13
        )
        lhs_gau = I_gau + (1.0 - E_1s) * R**3 / 3.0
        bound_formula = 2.0 / (alpha * (1.0 + E_1s) * R + 0.5 * alpha**2)

        assert abs(rhs / lhs_point) > bound_formula
        assert abs(rhs / lhs_dip) > abs(rhs / lhs_unif_R) > abs(rhs / lhs_point)
        print(f"[{lbl}] RHS = {rhs:.6e} n.u. | Analytic lower bound = {bound_formula:.2f}")
        print(f"  Point-charge limit     : LHS = {lhs_point:.6e}, RHS/LHS = {rhs/lhs_point:.2f}")
        print(f"  Uniform sphere (rad R) : LHS = {lhs_unif_R:.6e}, RHS/LHS = {rhs/lhs_unif_R:.2f}")
        print(f"  Uniform sphere (rms R) : LHS = {lhs_unif_rms:.6e}, RHS/LHS = {rhs/lhs_unif_rms:.2f}")
        print(f"  Dipole proton  (rms R) : LHS = {lhs_dip:.6e}, RHS/LHS = {rhs/lhs_dip:.2f}")
        print(f"  Gaussian proton(rms R) : LHS = {lhs_gau:.6e}, RHS/LHS = {rhs/lhs_gau:.2f}")

    lim_r0 = 4.0 / alpha**2
    print(f"  Universal R -> 0 limit 4/alpha^2 = {lim_r0:.2f}")

    # 1.2 Exact Wronskian second exterior solution at E = E_1S & Eq. (6) error
    print("\n--- 1.2 Wronskian Second Solution at E = E_1S & Eq. (6) Spinor Ratio ---")
    r_init = R_p
    G1_i = r_init**gamma_d * math.exp(-alpha * r_init)
    F1_i = -(alpha / (1.0 + gamma_d)) * G1_i
    u_i = -(alpha / (2.0 * gamma_d)) * r_init**(-2.0 * gamma_d)
    G2_i = u_i * G1_i
    F2_i = u_i * F1_i + 1.0 / G1_i

    def dirac_coulomb_u(u, y):
        r = math.exp(u)
        G, F = y
        V = -alpha / r
        return [G + r * (E_1s + 1.0 - V) * F, -F - r * (E_1s - 1.0 - V) * G]

    sol2 = solve_ivp(
        dirac_coulomb_u, [math.log(r_init), math.log(3000.0)], [G2_i, F2_i],
        method="DOP853", rtol=1e-13, atol=1e-15, dense_output=True
    )
    for r_chk in [R_p, 1.0, 100.0, 1000.0, 1500.0, 2000.0, 3000.0]:
        G2v, F2v = sol2.sol(math.log(r_chk))
        G1v = r_chk**gamma_d * math.exp(-alpha * r_chk)
        F1v = -(alpha / (1.0 + gamma_d)) * G1v
        W_v = G1v * F2v - F1v * G2v
        asym = ((1.0 + gamma_d) / (2.0 * alpha)) * r_chk**(-gamma_d) * math.exp(alpha * r_chk)
        assert abs(W_v - 1.0) < 1e-6, f"Wronskian drift {W_v}"
        print(f"  r={r_chk:8.4f} n.u.: G2={G2v:+12.4e}, F2/G2={F2v/G2v:+10.4f}, W={W_v:.10f}, G2/asym={G2v/asym:.4f}")
    assert sol2.sol(math.log(3000.0))[0] > 1e8, "Second solution must diverge exponentially"

    r_reg_0 = (gamma_d - 1.0) / alpha
    r_irr_0 = -(1.0 + gamma_d) / alpha
    r_oks_eq6 = -2.0 * alpha
    discrep_eq6 = r_irr_0 / r_oks_eq6
    assert abs(discrep_eq6 - (1.0 + gamma_d) / (2.0 * alpha**2)) < 1e-10
    print(f"  Exact regular  f1/g1 (r->0) = {r_reg_0:.6e}")
    print(f"  Exact singular f2/g2 (r->0) = {r_irr_0:.6e}  (dominant component is f2, NOT g2)")
    print(f"  Oks Eq. (6)    f2/g2        = {r_oks_eq6:.6e}  (off by factor {discrep_eq6:.2f})")

    # 1.3 Full finite-size Dirac 1S_1/2 shooting (DOP853 + independent RK45 cross-check)
    print("\n--- 1.3 Exact Finite-Size 1S_1/2 Dirac Eigenstate (r_p = 0.84075 fm) ---")
    R_u = math.sqrt(5.0 / 3.0) * R_p
    Lam_dip = math.sqrt(12.0) / R_p
    a_gauss = 1.5 / R_p**2

    def V_unif(r, Z=1.0):
        return -Z * alpha / (2.0 * R_u) * (3.0 - (r / R_u)**2) if r < R_u else -Z * alpha / r

    def V_dip(r, Z=1.0):
        x_d = Lam_dip * r
        if x_d < 1e-6:
            return -Z * alpha * Lam_dip * (0.5 - x_d**2 / 12.0 + x_d**3 / 24.0)
        return -Z * alpha / r * (1.0 - (1.0 + 0.5 * x_d) * math.exp(-x_d))

    def V_gauss(r, Z=1.0):
        s_g = math.sqrt(a_gauss) * r
        if s_g < 1e-6:
            return -Z * alpha * (2.0 / math.sqrt(math.pi)) * math.sqrt(a_gauss) * (1.0 - s_g**2 / 3.0 + s_g**4 / 10.0)
        return -Z * alpha / r * erf(s_g)

    N1_sq = ((2.0 * alpha)**(2.0 * gamma_d + 1.0) / GammaFn(2.0 * gamma_d + 1.0)) * ((1.0 + gamma_d) / 2.0)

    def pt_radial_dens(r):
        return N1_sq * (2.0 / (1.0 + gamma_d)) * r**(2.0 * gamma_d - 2.0) * math.exp(-2.0 * alpha * r)

    def solve_fns_1s(Vfunc, r_m_factor=20.0, method="DOP853", rtol=1e-13, atol=1e-16):
        r_m = r_m_factor * R_p
        r_inf = 3500.0
        r0 = 1e-6 * R_p

        def shoot_in(E):
            V0 = Vfunc(0.0)
            def rhs(r, y):
                G, F = y
                V = Vfunc(r)
                return [G / r + (E + 1.0 - V) * F, -F / r - (E - 1.0 - V) * G]
            return solve_ivp(
                rhs, [r0, r_m], [r0, -(E - 1.0 - V0) * r0**2 / 3.0],
                method=method, rtol=rtol, atol=atol, dense_output=True
            )

        def shoot_out(E):
            def rhs_u(u, y):
                r = math.exp(u)
                G, F = y
                V = -alpha / r
                return [G + r * (E + 1.0 - V) * F, -F - r * (E - 1.0 - V) * G]
            rat_inf = -math.sqrt((1.0 - E) / (1.0 + E))
            return solve_ivp(
                rhs_u, [math.log(r_inf), math.log(r_m)], [1.0, rat_inf],
                method=method, rtol=rtol, atol=atol, dense_output=True
            )

        dE = brentq(
            lambda de: shoot_in(E_1s + de).y[1, -1] / shoot_in(E_1s + de).y[0, -1]
                     - shoot_out(E_1s + de).y[1, -1] / shoot_out(E_1s + de).y[0, -1],
            0.0, 1e-11, xtol=1e-22, rtol=1e-12
        )
        E = E_1s + dE
        si = shoot_in(E)
        so = shoot_out(E)
        scale = si.y[0, -1] / so.y[0, -1]

        r_in = np.linspace(r0, r_m, 4000)
        y_in = si.sol(r_in)
        norm_in = float(np.trapezoid(y_in[0]**2 + y_in[1]**2, r_in))
        u_out = np.linspace(math.log(r_m), math.log(r_inf), 8000)
        r_out = np.exp(u_out)
        y_out = so.sol(u_out) * scale
        norm_out = float(np.trapezoid((y_out[0]**2 + y_out[1]**2) * r_out, u_out))
        norm_tot = norm_in + norm_out

        y_Rp = si.sol(R_p)
        EF_Rp = float(((y_Rp[0]**2 + y_Rp[1]**2) / (norm_tot * R_p**2)) / pt_radial_dens(R_p))
        y_Ru = si.sol(R_u)
        EF_Ru = float(((y_Ru[0]**2 + y_Ru[1]**2) / (norm_tot * R_u**2)) / pt_radial_dens(R_u))
        r_in_Ru = float(y_Ru[1] / y_Ru[0])
        c_irr_reg = (r_in_Ru - r_reg_0) / (r_irr_0 - r_in_Ru)
        dens0_ratio = float((y_in[0, 0] / r0)**2 / (norm_tot * 4.0 * alpha**3))
        dE_MHz = dE * m_e_MeV * 1e6 / (h_eV_s * 1e6)
        return dE_MHz, EF_Rp, EF_Ru, c_irr_reg, dens0_ratio

    ef_dip = None
    for name, Vf in [("Uniform sphere", V_unif), ("Dipole proton", V_dip), ("Gaussian", V_gauss)]:
        dE1, ef_rp1, ef_ru1, cir1, d0_1 = solve_fns_1s(Vf, r_m_factor=20.0, method="DOP853", rtol=1e-13, atol=1e-16)
        dE2, ef_rp2, ef_ru2, cir2, d0_2 = solve_fns_1s(Vf, r_m_factor=30.0, method="RK45", rtol=1e-10, atol=1e-13)
        assert abs(dE1 - dE2) < 1e-6, f"Solver disagreement on dE: {dE1} vs {dE2}"
        assert abs(ef_rp1 - ef_rp2) < 1e-7, f"Solver disagreement on EF: {ef_rp1} vs {ef_rp2}"
        assert ef_rp1 < 1.0, "Finite proton size must suppress, not enhance, |Psi(r_p)|^2"
        if name == "Dipole proton":
            ef_dip = ef_rp1
        print(
            f"  {name:14s}: dE={dE1:.6f} MHz (chk={abs(dE1-dE2):.1e}) | "
            f"EF(r_p)={ef_rp1:.10f} (d={ef_rp1-1:+.3e}, chk={abs(ef_rp1-ef_rp2):.1e}) | "
            f"EF(R_u)={ef_ru1:.10f} | c_irr/c_reg(R_u)={cir1:.4e} | g(0)^2/(4a^3)={d0_1:.6f}"
        )

    dE_an_MHz = (2.0 / 3.0) * alpha**4 * R_p**2 * m_e_MeV * 1e6 / (h_eV_s * 1e6)
    print(f"  Leading analytic FNS shift (2/3) alpha^4 R_p^2 m_e = {dE_an_MHz:.6f} MHz")

    # Standard Model bound-state beta decay BR(n -> H + nu_bar)
    Delta_MeV = 1.29333251  # CODATA 2022 / PDG 2026
    x_me = m_e_MeV / Delta_MeV
    f_static = (
        (1.0 / 60.0) * math.sqrt(1.0 - x_me**2) * (2.0 - 9.0 * x_me**2 - 8.0 * x_me**4)
        + 0.25 * x_me**4 * math.log((1.0 + math.sqrt(1.0 - x_me**2)) / x_me)
    )
    f_static_quad, _ = quad(lambda y: y * (1.0 - y)**2 * math.sqrt(y**2 - x_me**2), x_me, 1.0, epsabs=1e-15, epsrel=1e-14)
    assert abs(f_static - f_static_quad) < 1e-14
    R_RC_ref = (1.0 + 45.37e-3) * (1.0 + 27.059e-3) / (1.0 + 24.67e-3)
    br_2body_tree = (2.0 * math.pi * alpha**3 * x_me**3 * (1.0 - x_me)**2 * float(zeta(3))) / f_static
    br_2body_rc = br_2body_tree / R_RC_ref
    print(
        f"  SM BR(n -> H nu_bar): tree = {br_2body_tree:.4e}, w/ 3-body outer RC = {br_2body_rc:.4e} "
        f"(1S fraction = {100.0/float(zeta(3)):.3f}%)"
    )
    print(f"  Dipole FNS shift to BR(n -> H nu_bar): delta_BR = {(ef_dip - 1.0) * br_2body_rc:.3e}")

    # 1.4 Inverse Criticality Threshold (Uniform sphere R_u)
    def G_at_Ru(Z, E=E_1s):
        r0 = 1e-6 * R_p
        V0 = V_unif(0.0, Z)
        def rhs(r, y):
            G, F = y
            V = V_unif(r, Z)
            return [G / r + (E + 1.0 - V) * F, -F / r - (E - 1.0 - V) * G]
        sol = solve_ivp(rhs, [r0, R_u], [r0, -(E - 1.0 - V0) * r0**2 / 3.0], method="DOP853", rtol=1e-12, atol=1e-15)
        return float(sol.y[0, -1]), float(sol.y[1, -1])

    Z_zero = brentq(lambda z: G_at_Ru(z)[0], 300.0, 350.0)
    Z_match_inf = brentq(lambda z: G_at_Ru(z)[1] / G_at_Ru(z)[0] - r_irr_0, 320.0, Z_zero - 0.05)
    r_irr_Ru = -1.0 / (0.5 * alpha + (1.0 + E_1s) * R_u)
    Z_match_Ru = brentq(lambda z: G_at_Ru(z)[1] / G_at_Ru(z)[0] - r_irr_Ru, 300.0, Z_zero - 0.2)
    print(f"\n--- 1.4 Inverse Criticality Threshold (Uniform sphere R_u = {R_u * lam_C_fm:.4f} fm) ---")
    print(f"  Match F_in/G_in = F_2(R_u)/G_2(R_u) ({r_irr_Ru:.2f}): Z_eff = {Z_match_Ru:.3f}, |V(0)| = {1.5*Z_match_Ru*alpha/R_u*m_e_MeV:.2f} MeV")
    print(f"  Match F_in/G_in = -2/alpha ({r_irr_0:.2f})        : Z_eff = {Z_match_inf:.3f}, |V(0)| = {1.5*Z_match_inf*alpha/R_u*m_e_MeV:.2f} MeV")
    print(f"  First interior node G_in(R_u) = 0           : Z_eff = {Z_zero:.3f}, |V(0)| = {1.5*Z_zero*alpha/R_u*m_e_MeV:.2f} MeV")
    dE_Z2_shift_MHz = -4.0 * dE_an_MHz  # (1/2 - 4/5)/(1/2 - 2/5) = -3, shift from +1 to -3 is -4 * dE_an
    print(f"  Perturbative 1S shift at Z_in = 2 (relative to Z_in = 1): {dE_Z2_shift_MHz:.3f} MHz")

    # =========================================================================
    # PART 2: BEAM SYSTEMATICS AUDIT (J-PARC / FUWA 2024 & NIST BL1 / CAYLOR 2025)
    # =========================================================================
    print("\n" + "=" * 80)
    print("PART 2: BEAM SYSTEMATICS AUDIT (J-PARC & NIST BL1)")
    print("=" * 80)

    # 2.1 J-PARC (Fuwa et al., arXiv:2412.19519 Table II)
    vals = np.array([870.9, 868.3, 868.2, 884.8])
    stat = np.array([3.5, 4.0, 7.7, 2.4])
    cut_p = np.array([1.8, 1.5, 2.7, 0.8])
    cut_m = np.array([2.8, 2.9, 0.9, 1.3])
    cut_sym = 0.5 * (cut_p + cut_m)
    oth_sym = 0.5 * (np.array([5.5, 3.8, 4.8, 3.2]) + np.array([4.9, 3.2, 3.9, 3.0]))
    sig_sc = np.sqrt(stat**2 + cut_sym**2)
    P = np.array([100.0, 100.0, 50.0, 50.0])
    SFC = np.array([0.0, 1.0, 0.0, 1.0])
    I_beam = np.array([1.0, 2.8, 1.0, 2.8])

    def c2_asym_const(mu):
        s = np.where(vals >= mu, np.sqrt(stat**2 + cut_m**2), np.sqrt(stat**2 + cut_p**2))
        return float(np.sum(((vals - mu) / s)**2))

    res_asym = minimize_scalar(c2_asym_const, bounds=(860.0, 890.0), method="bounded")
    assert abs(res_asym.x - 877.2) < 0.1 and abs(res_asym.fun - 15.8) < 0.15
    print(f"J-PARC Constant Fit (asym cut): tau = {res_asym.x:.2f} s, chi2/dof = {res_asym.fun:.2f}/3 (p = {1-chi2.cdf(res_asym.fun, 3):.5f})")

    # 2x2 factorial contrasts
    dP_old = vals[2] - vals[0]
    sP_old_st = math.hypot(stat[2], stat[0])
    sP_old_sc = math.hypot(sig_sc[2], sig_sc[0])
    dP_new = vals[3] - vals[1]
    sP_new_st = math.hypot(stat[3], stat[1])
    sP_new_sc = math.hypot(sig_sc[3], sig_sc[1])
    d_int = dP_new - dP_old
    s_int_st = math.hypot(sP_new_st, sP_old_st)
    s_int_sc = math.hypot(sP_new_sc, sP_old_sc)
    print(f"  Delta_P (old SFC): {dP_old:+.2f} +/- {sP_old_st:.2f} (stat) / {sP_old_sc:.2f} (stat+cut) s ({dP_old/sP_old_sc:+.2f} sigma)")
    print(f"  Delta_P (new SFC): {dP_new:+.2f} +/- {sP_new_st:.2f} (stat, {dP_new/sP_new_st:+.2f}s) / {sP_new_sc:.2f} (stat+cut, {dP_new/sP_new_sc:+.2f}s)")
    print(f"  2x2 Interaction  : {d_int:+.2f} +/- {s_int_st:.2f} (stat, {d_int/s_int_st:.2f}s) / {s_int_sc:.2f} (stat+cut, {d_int/s_int_sc:.2f}s)")

    # Empirical comparison of 1- to 3-parameter models on Fuwa et al. Table II
    # (M1 is our own empirical linear-in-pressure test, not attributed to Desai 2026)
    models = [
        ("M0: Constant [1]",           np.ones((4, 1))),
        ("M1: Linear P [1, P]",        np.column_stack([np.ones(4), P])),
        ("M2: SFC shift [1, SFC]",     np.column_stack([np.ones(4), SFC])),
        ("M3: Additive [1, P, SFC]",   np.column_stack([np.ones(4), P, SFC])),
        ("M4: Overlap I/P [1, I/P]",   np.column_stack([np.ones(4), I_beam / P])),
        ("M5: Single-cell 50/new",     np.column_stack([np.ones(4), np.array([0.0, 0.0, 0.0, 1.0])])),
    ]
    for lbl_cov, rho in [("Stat+Cut (rho_oth=1)", 1.0), ("Partial-corr (rho_oth=0.8)", 0.8), ("Partial-corr (rho_oth=0.5)", 0.5)]:
        if rho == 1.0:
            C_rel = np.diag(sig_sc**2)
            C_tot = np.diag(sig_sc**2) + np.outer(oth_sym, oth_sym)
        else:
            C_tot = np.diag(sig_sc**2) + rho * np.outer(oth_sym, oth_sym) + (1.0 - rho) * np.diag(oth_sym**2)
            C_rel = C_tot
        Cinv = np.linalg.inv(C_rel)
        print(f"\n  [{lbl_cov}]")
        for mname, X in models:
            cov_b = np.linalg.inv(X.T @ Cinv @ X)
            beta = cov_b @ X.T @ Cinv @ vals
            res_v = vals - X @ beta
            c2_v = float(res_v.T @ Cinv @ res_v)
            dof = 4 - X.shape[1]
            pval = float(1.0 - chi2.cdf(c2_v, dof))
            W_hat = cov_b @ X.T @ Cinv
            cov_tot = W_hat @ C_tot @ W_hat.T
            eb_rel = np.sqrt(np.diag(cov_b))
            eb_tot = np.sqrt(np.diag(cov_tot))
            # Also conservative quadrature with Table III global sys 3.8 s for rho=1:
            eb_cons = math.hypot(eb_rel[0], 3.8) if rho == 1.0 else eb_tot[0]
            print(
                f"    {mname:25s}: tau0={beta[0]:6.2f}+/-{eb_rel[0]:.2f}(rel)/{eb_tot[0]:.2f}(T2)/{eb_cons:.2f}(T3) | "
                f"params={np.round(beta[1:], 4)}+/-{np.round(eb_rel[1:], 4)} | chi2/dof={c2_v:5.2f}/{dof} (p={pval:.4f})"
            )

    # Discriminating predictions (Stat+Cut)
    Cinv_sc = np.diag(1.0 / sig_sc**2)
    def fit_sc(X):
        cov = np.linalg.inv(X.T @ Cinv_sc @ X)
        return cov @ X.T @ Cinv_sc @ vals, cov
    b_M1, cov_M1 = fit_sc(models[1][1])
    b_M4, cov_M4 = fit_sc(models[4][1])
    b_M5, cov_M5 = fit_sc(models[5][1])
    print("\n  Discriminating Future J-PARC / LiNA Test Predictions (stat+cut errors):")
    for desc, p_t, i_t, is50new in [
        ("75 kPa / new SFC (I=2.8)", 75.0, 2.8, 0.0),
        ("50 kPa / low I   (I=1.0)", 50.0, 1.0, 0.0),
        ("50 kPa / new SFC (I=2.8)", 50.0, 2.8, 1.0),
    ]:
        x1 = np.array([1.0, p_t])
        x4 = np.array([1.0, i_t / p_t])
        x5 = np.array([1.0, is50new])
        print(
            f"    {desc:25s}: M1(P)={x1@b_M1:.1f}+/-{math.sqrt(x1@cov_M1@x1):.1f} s | "
            f"M4(I/P)={x4@b_M4:.1f}+/-{math.sqrt(x4@cov_M4@x4):.1f} s | "
            f"M5(50/new)={x5@b_M5:.1f}+/-{math.sqrt(x5@cov_M5@x5):.1f} s"
        )

    # Background decomposition under two-point linear extrapolation B(P) = B0 + b1*P
    # arXiv:2412.19519 (p. 3) quotes ranges (NOT Gaussian standard errors):
    #   Observed: 4.9-5.4% of S_beta at 100 kPa, 3.1-3.3% at 50 kPa
    #   MC pred.: 1.2-1.3% of S_beta at 100 kPa, 0.65-0.67% at 50 kPa
    B100_lo, B100_hi = 4.9, 5.4
    B50_lo, B50_hi = 3.1, 3.3
    MC100_lo, MC100_hi = 1.2, 1.3
    MC50_lo, MC50_hi = 0.65, 0.67

    rat_obs_lo, rat_obs_hi = B100_lo / B50_hi, B100_hi / B50_lo
    rat_obs_mid = (0.5 * (B100_lo + B100_hi)) / (0.5 * (B50_lo + B50_hi))
    rat_mc_lo, rat_mc_hi = MC100_lo / MC50_hi, MC100_hi / MC50_lo
    rat_mc_mid = (0.5 * (MC100_lo + MC100_hi)) / (0.5 * (MC50_lo + MC50_hi))

    b1_obs_lo, b1_obs_hi = (B100_lo - B50_hi) / 50.0, (B100_hi - B50_lo) / 50.0
    b1_obs_mid = 0.5 * (b1_obs_lo + b1_obs_hi)
    B0_obs_lo, B0_obs_hi = 2.0 * B50_lo - B100_hi, 2.0 * B50_hi - B100_lo
    B0_obs_mid = 0.5 * (B0_obs_lo + B0_obs_hi)

    b1_mc_lo, b1_mc_hi = (MC100_lo - MC50_hi) / 50.0, (MC100_hi - MC50_lo) / 50.0
    B0_mc_lo, B0_mc_hi = 2.0 * MC50_lo - MC100_hi, 2.0 * MC50_hi - MC100_lo

    assert abs(B0_obs_lo - 0.80) < 1e-12 and abs(B0_obs_hi - 1.70) < 1e-12
    assert abs(B0_mc_lo - 0.00) < 1e-12 and abs(B0_mc_hi - 0.14) < 1e-12
    print("\n  J-PARC Background Ranges (two-point linear extrapolation B(P) = B0 + b1*P; no Gaussian sigma):")
    print(
        f"    Observed B(100)/B(50) in [{rat_obs_lo:.3f}, {rat_obs_hi:.3f}] (midpoint {rat_obs_mid:.3f}) | "
        f"MC in [{rat_mc_lo:.3f}, {rat_mc_hi:.3f}] (midpoint {rat_mc_mid:.3f})"
    )
    print(
        f"    Observed linear slope b1 in [{b1_obs_lo:.4f}, {b1_obs_hi:.4f}] %/kPa (midpoint {b1_obs_mid:.4f}; "
        f"MC [{b1_mc_lo:.4f}, {b1_mc_hi:.4f}])"
    )
    print(
        f"    Observed linear intercept B0 in [{B0_obs_lo:.2f}%, {B0_obs_hi:.2f}%] of S_beta "
        f"(midpoint {B0_obs_mid:.2f}%; MC [{B0_mc_lo:.2f}%, {B0_mc_hi:.2f}%])"
    )

    # 2.2 NIST BL1 13-Series Joint Backscatter + H2+ Audit (Nico 2005 Table V/IX + Caylor 2025 Table IV)
    print("\n--- 2.2 NIST BL1 13-Series Audit (Nico 2005 Table V/IX + Caylor 2025 Table IV) ---")
    Au = np.array([20, 20, 20, 20, 20, 20, 20, 60, 60, 0, 0, 40, 0], dtype=float)
    f_Bsc = np.array([0.664, 0.664, 0.578, 0.578, 0.477, 0.477, 0.477, 2.374, 1.819, 0.194, 0.183, 1.490, 0.242]) / 100.0
    tau_L = np.array([892.3, 884.1, 885.8, 889.0, 889.3, 891.8, 892.2, 902.7, 897.4, 886.2, 889.4, 897.7, 886.2])
    sig_n = np.array([3.1, 4.0, 4.8, 5.0, 3.0, 2.4, 2.3, 2.6, 2.6, 2.2, 2.5, 4.4, 3.5])
    eps_p = np.array([99.3, 99.3, 99.4, 99.4, 99.5, 99.5, 99.5, 96.7, 97.8, 99.6, 99.7, 98.3, 99.4]) / 100.0
    eps_H2 = np.array([99.8, 99.8, 99.7, 99.7, 99.9, 99.9, 99.9, 85.3, 95.3, 93.6, 95.5, 96.3, 91.0]) / 100.0
    d_rel = (eps_p - eps_H2) / eps_p

    W_n = np.diag(1.0 / sig_n**2)
    A1 = np.column_stack([np.ones(13), f_Bsc])
    cov1 = np.linalg.inv(A1.T @ W_n @ A1)
    b1_n = cov1 @ A1.T @ W_n @ tau_L
    c2_1 = float(np.sum(((tau_L - A1 @ b1_n) / sig_n)**2))
    assert abs(b1_n[0] - 886.6) < 0.05 and abs(b1_n[1] / b1_n[0] - 0.74) < 0.01
    print(f"  Linear (Nico 2005 Eq. 38): tau0={b1_n[0]:.2f}+/-{math.sqrt(cov1[0,0]):.2f} s, X={b1_n[1]/b1_n[0]:.3f}+/-{math.sqrt(cov1[1,1])/b1_n[0]:.3f}, chi2/dof={c2_1:.2f}/11 (p={1-chi2.cdf(c2_1, 11):.3f})")

    # Gold SB only & PIPS raw mean
    m_au = Au > 0
    A_au = np.column_stack([np.ones(np.sum(m_au)), f_Bsc[m_au]])
    W_au = np.diag(1.0 / sig_n[m_au]**2)
    cov_au = np.linalg.inv(A_au.T @ W_au @ A_au)
    b_au = cov_au @ A_au.T @ W_au @ tau_L[m_au]
    c2_au = float(np.sum(((tau_L[m_au] - A_au @ b_au) / sig_n[m_au])**2))
    m_pips = Au == 0
    w_pips = 1.0 / sig_n[m_pips]**2
    tau_pips = float(np.sum(w_pips * tau_L[m_pips]) / np.sum(w_pips))
    stau_pips = float(1.0 / math.sqrt(np.sum(w_pips)))
    print(f"  Gold SB only (10 series) : tau0={b_au[0]:.2f}+/-{math.sqrt(cov_au[0,0]):.2f} s, X={b_au[1]/b_au[0]:.3f}+/-{math.sqrt(cov_au[1,1])/b_au[0]:.3f}, chi2/dof={c2_au:.2f}/8")
    print(f"  PIPS raw weighted mean   : tau={tau_pips:.2f}+/-{stau_pips:.2f} s (mean f_Bsc={100*np.mean(f_Bsc[m_pips]):.3f}%)")

    A2 = np.column_stack([np.ones(13), f_Bsc, f_Bsc**2])
    cov2 = np.linalg.inv(A2.T @ W_n @ A2)
    b2_n = cov2 @ A2.T @ W_n @ tau_L
    c2_2 = float(np.sum(((tau_L - A2 @ b2_n) / sig_n)**2))
    print(f"  Quadratic in f_Bsc       : tau0={b2_n[0]:.2f}+/-{math.sqrt(cov2[0,0]):.2f} s, chi2/dof={c2_2:.2f}/10 (delta_chi2={c2_1-c2_2:.3f})")

    Ah = np.column_stack([np.ones(13), f_Bsc, d_rel])
    covh = np.linalg.inv(Ah.T @ W_n @ Ah)
    bh = covh @ Ah.T @ W_n @ tau_L
    c2_h = float(np.sum(((tau_L - Ah @ bh) / sig_n)**2))
    fH2_hat = float(bh[2] / bh[0])
    sfH2_hat = float(math.sqrt(covh[2, 2]) / bh[0])
    p0_h = float(norm.cdf(-fH2_hat / sfH2_hat))
    ul95_h = float(fH2_hat + sfH2_hat * norm.ppf(p0_h + 0.95 * (1.0 - p0_h)))
    tau_L_1pct = tau_L / (1.0 + 0.01 * d_rel)
    b1_1pct = cov1 @ A1.T @ W_n @ tau_L_1pct
    print(f"  Joint [f_Bsc, H2+]       : tau0={bh[0]:.2f}+/-{math.sqrt(covh[0,0]):.2f} s, X={bh[1]/bh[0]:.3f}+/-{math.sqrt(covh[1,1])/bh[0]:.3f}, chi2/dof={c2_h:.2f}/10 (p={1-chi2.cdf(c2_h, 10):.3f})")
    print(f"                             f_H2+ = {100*fH2_hat:+.2f}% +/- {100*sfH2_hat:.2f}% -> 95% CL UL: f_H2+ < {100*ul95_h:.2f}%")
    print(f"  Shift in tau0 at f_H2+ = 1.0%: {b1_1pct[0] - b1_n[0]:+.3f} s (at 4.36% UL: {(b1_1pct[0]-b1_n[0])*4.36:+.3f} s)")

    # =========================================================================
    # PART 3: END-2026 GLOBAL MASTER FORMULA, BR_EXO BOUNDS & 4-OBSERVABLE TEST
    # =========================================================================
    print("\n" + "=" * 80)
    print("PART 3: END-2026 MASTER FORMULA, BR_EXO BOUNDS & 4-OBSERVABLE DIAGNOSTIC")
    print("=" * 80)

    hbar_GeV_s = 6.582119569e-25
    G_F = 1.1663788e-5
    Delta_GeV = 1.29333251e-3
    sig_Delta_GeV = 0.00000038e-3
    m_e_GeV = 0.51099895069e-3
    x = m_e_GeV / Delta_GeV
    f_n0 = (Delta_GeV / m_e_GeV)**5 * f_static
    K_n = 2.0 * math.pi**3 * hbar_GeV_s / (G_F**2 * Delta_GeV**5 * f_static)
    df_dx = (
        quad(lambda y: y * (1.0 - y)**2 * math.sqrt(y**2 - (x + 1e-8)**2), x + 1e-8, 1.0)[0]
        - quad(lambda y: y * (1.0 - y)**2 * math.sqrt(y**2 - (x - 1e-8)**2), x - 1e-8, 1.0)[0]
    ) / 2e-8
    dln_D5f_dlnD = 5.0 - (x / f_static) * df_dx
    sig_Kn = K_n * math.hypot(dln_D5f_dlnD * sig_Delta_GeV / Delta_GeV, 2.0 * 0.0000006 / 1.1663788)

    Delta_R_UV = 45.37e-3    # +/- 0.27e-3 (2501.17916)
    sig_DR_UV = 0.27e-3
    delta_R_26 = (29.199 - 2.06 - 0.08) * 1e-3  # 27.059e-3 (2611.34804 [25 Nov 2026], 2612.02397 [1 Dec 2026])
    sig_dR_26 = 0.02e-3
    C_eff = K_n / ((1.0 + Delta_R_UV) * (1.0 + delta_R_26))
    sig_C_eff = C_eff * math.sqrt((sig_Kn / K_n)**2 + (sig_DR_UV / (1.0 + Delta_R_UV))**2 + (sig_dR_26 / (1.0 + delta_R_26))**2)
    C_eff_bFAL = K_n / ((1.0 + Delta_R_UV + 0.26e-3) * (1.0 + delta_R_26))

    Delta_R_V_sup = 24.67e-3  # PDG 2026 Eq. (67.4)
    R_RC = (1.0 + Delta_R_UV) * (1.0 + delta_R_26) / (1.0 + Delta_R_V_sup)
    sig_R_RC = R_RC * (sig_dR_26 / (1.0 + delta_R_26))
    prefac_Ft = 2.0 / (math.log(2.0) * f_n0 * R_RC)

    print(f"K_n (CODATA 2022) = {K_n:.4f} +/- {sig_Kn:.4f} s | f_static = {f_static:.10f} | f_n^0 = {f_n0:.8f}")
    print(f"C_eff (Nov-Dec 2026 QED)  = {C_eff:.2f} +/- {sig_C_eff:.2f} s  (Czarnecki18: 4908.60 +/- 1.90 s; PDG26 Eq.67.5: 4904.00 +/- 1.27 s)")
    print(f"C_eff (+2606.05643 bFAL)  = {C_eff_bFAL:.2f} +/- {sig_C_eff:.2f} s")
    print(f"R_RC (Delta_R^V cancelled)= {R_RC:.6f} +/- {sig_R_RC:.6f}")

    # Superallowed Ft benchmarks (Delta_R^V cancelled)
    K_ft = 8120.27648e-10
    Ft_HT20 = 3072.24
    sig_Ft_HT20_noDR = Ft_HT20 * 2.0 * math.hypot(0.00011, 0.00027) / 0.97367
    M_HT20 = prefac_Ft * Ft_HT20
    sig_M_HT20 = M_HT20 * math.hypot(sig_Ft_HT20_noDR / Ft_HT20, sig_R_RC / R_RC)

    # Novario et al. (2611.18830): Eq. (8) V_ud^{0+} = 0.9739(6), Table I universal single-nucleon (12)_{g_V}
    Ft_EFT = K_ft / (2.0 * G_F**2 * (1.0 + Delta_R_V_sup) * 0.9739**2)
    sig_Ft_EFT_noDR = Ft_EFT * 2.0 * math.sqrt(0.00060**2 - 0.00012**2) / 0.9739
    M_EFT = prefac_Ft * Ft_EFT
    sig_M_EFT = M_EFT * math.hypot(sig_Ft_EFT_noDR / Ft_EFT, sig_R_RC / R_RC)

    Ft_He26, sig_Ft_He26 = 3070.16, 1.68
    M_He26 = prefac_Ft * Ft_He26
    sig_M_He26 = M_He26 * math.hypot(sig_Ft_He26 / Ft_He26, sig_R_RC / R_RC)

    # CKM unitarity & global fit
    Vus, sVus = 0.22431, 0.00085
    Vub, sVub = 0.00389, 0.00016
    Vud_unit = math.sqrt(1.0 - Vus**2 - Vub**2)
    sVud_unit = math.hypot(Vus * sVus, Vub * sVub) / Vud_unit
    M_unit = C_eff / Vud_unit**2
    sig_M_unit = M_unit * math.hypot(sig_C_eff / C_eff, 2.0 * sVud_unit / Vud_unit)
    M_unit_bFAL = C_eff_bFAL / Vud_unit**2

    Vud_glob, sVud_glob = 0.97431, 0.00016
    M_glob = C_eff / Vud_glob**2
    sig_M_glob = M_glob * math.hypot(sig_C_eff / C_eff, 2.0 * sVud_glob / Vud_glob)

    print("M = tau_beta*(1+3 lam^2) [Delta_R^V cancelled]:")
    print(f"  PDG 2026 / HT20 superallowed: {M_HT20:.2f} +/- {sig_M_HT20:.2f} s")
    print(f"  Nov 2026 EFT superallowed   : {M_EFT:.2f} +/- {sig_M_EFT:.2f} s")
    print(f"  May 2026 26mAl ab-initio    : {M_He26:.2f} +/- {sig_M_He26:.2f} s")
    print(f"  PDG 2026 CKM Unitarity      : {M_unit:.2f} +/- {sig_M_unit:.2f} s (Vud_unit = {Vud_unit:.5f} +/- {sVud_unit:.5f})")
    print(f"  PDG 2026 CKM Global Fit     : {M_glob:.2f} +/- {sig_M_glob:.2f} s")

    # Axial coupling subsets (PDG 2026)
    # 4-entry post-2002 polarized-neutron asymmetries: MAERKISCH 19 (A), BROWN 18 (A), MUND 13 (A), SCHUMANN 08 (C)
    lam_A_vals = np.array([1.27641, 1.2772, 1.2748, 1.275])
    lam_A_errs = np.array([math.hypot(0.00045, 0.00033), 0.0020, math.hypot(0.0008, 0.00105), math.hypot(0.006, 0.015)])
    w_A = 1.0 / lam_A_errs**2
    lam_A_avg = float(np.sum(w_A * lam_A_vals) / np.sum(w_A))
    sig_lam_A = float(1.0 / math.sqrt(np.sum(w_A)))
    c2_lam_A = float(np.sum(w_A * (lam_A_vals - lam_A_avg)**2))
    # Cross-check: 3-entry pure electron asymmetry A (omitting SCHUMANN 08 C)
    w_A3 = 1.0 / lam_A_errs[:3]**2
    lam_A3_avg = float(np.sum(w_A3 * lam_A_vals[:3]) / np.sum(w_A3))
    sig_lam_A3 = float(1.0 / math.sqrt(np.sum(w_A3)))
    c2_lam_A3 = float(np.sum(w_A3 * (lam_A_vals[:3] - lam_A3_avg)**2))
    assert abs(lam_A_avg - lam_A3_avg) < 2e-6 and abs(sig_lam_A - sig_lam_A3) < 2e-6

    lam_a_vals = np.array([1.2677, 1.2712])
    lam_a_errs = np.array([0.0028, 0.0061])
    w_a = 1.0 / lam_a_errs**2
    lam_a_avg = float(np.sum(w_a * lam_a_vals) / np.sum(w_a))
    sig_lam_a = float(1.0 / math.sqrt(np.sum(w_a)))
    print("\nAxial coupling subsets:")
    print(f"  Post-02 pol-n   : {lam_A_avg:.5f} +/- {sig_lam_A:.5f} (chi2/dof={c2_lam_A:.2f}/3; pure-A 3-entry: {lam_A3_avg:.5f} +/- {sig_lam_A3:.5f}, chi2/dof={c2_lam_A3:.2f}/2)")
    print("  PERKEO III      : 1.27641 +/- 0.00056")
    print("  PDG 2026 avg    : 1.27530 +/- 0.00130 (S=2.7)")
    print(f"  a-corr avg      : {lam_a_avg:.5f} +/- {sig_lam_a:.5f} ({(lam_A_avg-lam_a_avg)/math.hypot(sig_lam_A,sig_lam_a):.2f} sigma vs post-02 pol-n)")

    tau_ucntau, s_ucntau = 877.82, math.hypot(0.22, 0.185)  # 0.2874 s
    tau_pdg26, s_pdg26 = 878.30, 0.40
    tau_beam_p, s_beam_p = 888.00, 2.00
    tau_jparc, s_jparc = 877.20, math.hypot(1.7, 3.8)       # 4.163 s

    # |V_ud| extracted from neutron decay (Nov-Dec 2026 QED):
    for lbl_n, tn, stn, lv, slv in [
        ("UCNtau + PERKEO III  ", tau_ucntau, s_ucntau, 1.27641, 0.00056),
        ("UCNtau + Post-02 pol ", tau_ucntau, s_ucntau, lam_A_avg, sig_lam_A),
        ("Beam(p) + PERKEO III ", tau_beam_p, s_beam_p, 1.27641, 0.00056),
    ]:
        Vud_n = math.sqrt(C_eff / (tn * (1.0 + 3.0 * lv**2)))
        e_t = 0.5 * Vud_n * stn / tn
        e_l = Vud_n * 3.0 * lv * slv / (1.0 + 3.0 * lv**2)
        e_c = 0.5 * Vud_n * sig_C_eff / C_eff
        e_tot = math.sqrt(e_t**2 + e_l**2 + e_c**2)
        unit_def = Vud_n**2 + Vus**2 + Vub**2 - 1.0
        s_unit_def = math.hypot(2.0 * Vud_n * e_tot, 2.0 * Vus * sVus)
        print(f"  |V_ud|({lbl_n:20s}) = {Vud_n:.5f} +/- {e_tot:.5f} ({e_t*1e5:.0f}_tau, {e_l*1e5:.0f}_lam, {e_c*1e5:.0f}_RC) | Delta_CKM = {100*unit_def:+.2f}+/-{100*s_unit_def:.2f}% ({unit_def/s_unit_def:+.2f}s)")

    def bayes_upper_95(x_obs, sigma):
        p0 = float(norm.cdf(-x_obs / sigma))
        return float(x_obs + sigma * norm.ppf(p0 + 0.95 * (1.0 - p0)))

    def fc_upper_95(x_obs, sigma):
        z_obs = x_obs / sigma
        def p_in_interval(m):
            c = (z_obs - m)**2 if z_obs >= 0.0 else (m**2 - 2.0 * m * z_obs)
            z_hi = m + math.sqrt(c)
            if m == 0.0:
                z_lo = -math.inf
            elif m**2 <= c:
                z_lo = (m**2 - c) / (2.0 * m)
            else:
                z_lo = m - math.sqrt(c)
            return float(norm.cdf(z_hi - m) - norm.cdf(z_lo - m))
        return float(sigma * brentq(lambda m: p_in_interval(m) - 0.95, max(0.0, z_obs) + 1e-9, max(0.0, z_obs) + 4.5))

    M_sets = [
        ("PDG26 Superallowed (DR-canc)", M_HT20, sig_M_HT20),
        ("Nov26 EFT Superall (DR-canc)", M_EFT,  sig_M_EFT),
        ("May26 26mAl ab-in  (DR-canc)", M_He26, sig_M_He26),
        ("PDG26 CKM Unitarity (Vus)   ", M_unit, sig_M_unit),
        ("PDG26 CKM Global Fit        ", M_glob, sig_M_glob),
    ]
    lam_sets = [
        ("Post-02 pol-n", lam_A_avg, sig_lam_A),
        ("PERKEO III   ", 1.27641,   0.00056),
        ("PDG 2026 avg ", 1.27530,   0.00130),
    ]

    print("\n=== MODEL-INDEPENDENT BR_exo BOUNDS (vs UCNtau 877.82 +/- 0.29 s) ===")
    print(f"{'V_ud / Ft prior':29s} | {'lambda set':13s} | {'tau_SM (s)':13s} | {'BR_exo (%)':13s} | {'95% Bay':7s} | {'95% FC':7s} | {'vs beam':7s}")
    print("-" * 107)
    for m_lbl, Mv, sMv in M_sets:
        for l_lbl, lv, slv in lam_sets:
            denom = 1.0 + 3.0 * lv**2
            tau_sm = Mv / denom
            stau_sm = tau_sm * math.hypot(sMv / Mv, 6.0 * lv * slv / denom)
            br = 1.0 - tau_ucntau / tau_sm
            sbr = (tau_ucntau / tau_sm) * math.hypot(s_ucntau / tau_ucntau, stau_sm / tau_sm)
            ul_b = bayes_upper_95(br, sbr)
            ul_fc = fc_upper_95(br, sbr)
            pull_beam = (tau_beam_p - tau_sm) / math.hypot(s_beam_p, stau_sm)
            print(f"{m_lbl:29s} | {l_lbl:13s} | {tau_sm:6.2f}+/-{stau_sm:4.2f} | {100*br:+5.2f}+/-{100*sbr:4.2f} | <{100*ul_b:5.2f}% | <{100*ul_fc:5.2f}% | {pull_beam:+5.2f}s")

    # Sensitivity checks: PDG 2026 8-UCN average (878.3 +/- 0.4 s) & beyond-FAL gamma-W Born
    print("\n--- Sensitivity Checks (PDG26 8-UCN bottle 878.3(4) s, bFAL, a-corr, required lambda) ---")
    for m_lbl, Mv, sMv in [M_sets[0], M_sets[3]]:
        denom = 1.0 + 3.0 * lam_A_avg**2
        tau_sm = Mv / denom
        stau_sm = tau_sm * math.hypot(sMv / Mv, 6.0 * lam_A_avg * sig_lam_A / denom)
        br_p = 1.0 - tau_pdg26 / tau_sm
        sbr_p = (tau_pdg26 / tau_sm) * math.hypot(s_pdg26 / tau_pdg26, stau_sm / tau_sm)
        print(f"  vs PDG26 bottle [{m_lbl.strip()} + Post-02 pol-n]: BR={100*br_p:+.2f}+/-{100*sbr_p:.2f}%, 95% Bay<{100*bayes_upper_95(br_p,sbr_p):.2f}%, FC<{100*fc_upper_95(br_p,sbr_p):.2f}%")

    # bFAL shift on CKM unitarity + Post-02 pol-n:
    tau_sm_bFAL = M_unit_bFAL / (1.0 + 3.0 * lam_A_avg**2)
    stau_sm_bFAL = tau_sm_bFAL * math.hypot(sig_M_unit / M_unit, 6.0 * lam_A_avg * sig_lam_A / (1.0 + 3.0 * lam_A_avg**2))
    br_bf = 1.0 - tau_ucntau / tau_sm_bFAL
    sbr_bf = (tau_ucntau / tau_sm_bFAL) * math.hypot(s_ucntau / tau_ucntau, stau_sm_bFAL / tau_sm_bFAL)
    print(f"  CKM Unitarity + bFAL + Post-02 pol-n: tau_SM={tau_sm_bFAL:.2f}+/-{stau_sm_bFAL:.2f} s, BR={100*br_bf:+.2f}+/-{100*sbr_bf:.2f}%, 95% Bay<{100*bayes_upper_95(br_bf,sbr_bf):.2f}%, FC<{100*fc_upper_95(br_bf,sbr_bf):.2f}%")

    for m_lbl, Mv, sMv in [M_sets[0], M_sets[3]]:
        denom_a = 1.0 + 3.0 * lam_a_avg**2
        t_a = Mv / denom_a
        st_a = t_a * math.hypot(sMv / Mv, 6.0 * lam_a_avg * sig_lam_a / denom_a)
        br_a = 1.0 - tau_ucntau / t_a
        sbr_a = (tau_ucntau / t_a) * math.hypot(s_ucntau / tau_ucntau, st_a / t_a)
        print(f"  a-corr [{m_lbl.strip()}]: tau_SM={t_a:.2f}+/-{st_a:.2f} s, BR={100*br_a:+.2f}+/-{100*sbr_a:.2f}%, 95% Bay<{100*bayes_upper_95(br_a,sbr_a):.2f}%")

    for m_lbl, Mv, sMv in [M_sets[0], M_sets[1], M_sets[3]]:
        lam_req = math.sqrt((Mv / tau_beam_p - 1.0) / 3.0)
        rat = Mv / tau_beam_p
        srat = rat * math.hypot(sMv / Mv, s_beam_p / tau_beam_p)
        slam_req = srat / (6.0 * lam_req)
        pull_A = (lam_A_avg - lam_req) / math.hypot(sig_lam_A, slam_req)
        print(f"  Required |lambda| for 888.0(2.0) s [{m_lbl.strip()}]: {lam_req:.5f} +/- {slam_req:.5f} ({pull_A:.2f} sigma below post-02 pol-n)")

    # Beam-bottle required BR:
    br_bb = 1.0 - tau_ucntau / tau_beam_p
    sbr_bb = (tau_ucntau / tau_beam_p) * math.hypot(s_ucntau / tau_ucntau, s_beam_p / tau_beam_p)
    print(f"  Beam-bottle gap BR_req = 1 - tau_UCNtau/tau_beam^(p) = ({100*br_bb:.2f} +/- {100*sbr_bb:.2f})% ({(tau_beam_p-tau_ucntau)/math.hypot(s_beam_p,s_ucntau):.2f} sigma)")

    # 4-Observable Hypothesis Matrix
    print("\n=== 4-OBSERVABLE CHANNEL DIAGNOSTIC (tau_UCNtau, tau_beam^(p), tau_JPARC, tau_SM) ===")
    jparc_p0, sjparc_p0 = 896.60, math.hypot(5.85, 3.8)  # 6.98 s conservative (our empirical M1 P->0 fit)
    for lbl_sm, Mv, sMv, lv, slv in [
        ("PDG26 Superall + Post-02 pol-n", M_HT20, sig_M_HT20, lam_A_avg, sig_lam_A),
        ("PDG26 Superall + PDG26 lam    ", M_HT20, sig_M_HT20, 1.27530, 0.00130),
        ("CKM Unitarity  + Post-02 pol-n", M_unit, sig_M_unit, lam_A_avg, sig_lam_A),
    ]:
        denom = 1.0 + 3.0 * lv**2
        t_sm = Mv / denom
        st_sm = t_sm * math.hypot(sMv / Mv, 6.0 * lv * slv / denom)
        print(f"\n  [{lbl_sm.strip()} -> tau_SM = {t_sm:.2f} +/- {st_sm:.2f} s]")
        for h_lbl, y, s in [
            ("H1 (proton-beam syst)       ", np.array([tau_ucntau, tau_jparc, t_sm]), np.array([s_ucntau, s_jparc, st_sm])),
            ("H2/H3 (bottle loss / dark)  ", np.array([tau_beam_p, tau_jparc, t_sm]), np.array([s_beam_p, s_jparc, st_sm])),
            ("H2/H3 w/ M1 P->0 (896.6s)   ", np.array([tau_beam_p, jparc_p0, t_sm]),  np.array([s_beam_p, sjparc_p0, st_sm])),
        ]:
            w = 1.0 / s**2
            mu = float(np.sum(w * y) / np.sum(w))
            smu = float(1.0 / math.sqrt(np.sum(w)))
            c2_h = float(np.sum(w * (y - mu)**2))
            p_h = float(1.0 - chi2.cdf(c2_h, 2))
            print(f"    {h_lbl}: tau={mu:.2f}+/-{smu:.2f} s, chi2/dof={c2_h:5.2f}/2 (p={p_h:.6f})")

    elapsed = time.perf_counter() - t0
    print(f"\nALL VERIFICATION CHECKS PASSED (runtime: {elapsed:.2f} s)")


if __name__ == "__main__":
    main()
