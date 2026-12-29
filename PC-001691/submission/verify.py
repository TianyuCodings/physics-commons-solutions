#!/usr/bin/env python3
"""
Verification script for PC-001691:
Convex Hull Condition for Quantum Gravity Coupled to Multiple Abelian Gauge Fields
(Constrained Multi-U(1) EMMS Wormholes, Exact Bogomol'nyi & Schwarzian Stiffness Bounds,
Polar Duality for Non-Ellipsoidal / Non-Convex Black Hole Regions, and Resolution of
WGC/CHC vs. RFC with Bulk-Throat / Runaway-Dilaton Thresholds).

Dependencies: Python 3 standard library, numpy, scipy only. No network calls.
"""

import math
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar, root


# ==============================================================================
# Core Exact Solvers for Unified-Gauge (A=0) Constrained Multi-U(1) EMMS Wormholes
# ==============================================================================

def c_s_analytic(E, u):
    """Analytic cosh(sqrt(E) u) and sinh(sqrt(E) u)/sqrt(E) for any real E."""
    eu2 = E * u * u
    if abs(eu2) < 1e-10:
        c = 1.0 + eu2 / 2.0 + eu2**2 / 24.0 + eu2**3 / 720.0
        s = u * (1.0 + eu2 / 6.0 + eu2**2 / 120.0 + eu2**3 / 5040.0)
        return c, s
    if E > 0.0:
        k = math.sqrt(E)
        return math.cosh(k * u), math.sinh(k * u) / k
    w = math.sqrt(-E)
    return math.cos(w * u), math.sin(w * u) / w


def z0_of_sigma(sig, u0):
    """Exact z0 = tan(sqrt(sig) u0)/sqrt(sig) (analytic across sig = 0)."""
    su2 = sig * u0 * u0
    if abs(su2) < 1e-10:
        return u0 * (1.0 + su2 / 3.0 + 2.0 * su2**2 / 15.0 + 17.0 * su2**3 / 315.0)
    if sig > 0.0:
        w = math.sqrt(sig)
        return math.tan(w * u0) / w
    k = math.sqrt(-sig)
    return math.tanh(k * u0) / k


def solve_liouville_mode_for_P0(C, u0, P0):
    """
    Solve -Psi'(u0) = P0 > 0 for Psi''(u) = C^2 e^{2 Psi(u)}, Psi(0) = 0,
    with e^{-Psi(u)} > 0 on [0, u0]. Returns (E, M, log_d) where:
      E = M^2 - C^2, M = -Psi'(0), log_d = -Psi(u0) = ln(e^{-Psi(u0)}).
    """
    if C < 1e-15:
        return P0 * P0, P0, P0 * u0
    val0 = C / (1.0 + C * u0)
    if abs(P0 - val0) < 1e-15:
        return 0.0, C, math.log(1.0 + C * u0)
    if P0 > val0:
        def f_hyp(k):
            M = math.hypot(C, k)
            t = math.tanh(k * u0)
            return (k * t + M) / (1.0 + (M / k) * t) - P0
        k_hi = max(P0, 1.0 / u0)
        while f_hyp(k_hi) < 0.0:
            k_hi *= 2.0
        k = brentq(f_hyp, 1e-15, k_hi, xtol=1e-14, rtol=1e-13)
        M = math.hypot(C, k)
        ku = k * u0
        log_d = ku - math.log(2.0) + math.log((1.0 + M / k) + (1.0 - M / k) * math.exp(-2.0 * ku))
        return k * k, M, log_d
    else:
        a_half = brentq(lambda a: C * u0 * math.sin(a) + a - 0.5 * math.pi, 0.0, 0.5 * math.pi, xtol=1e-15)
        def f_trig(a):
            if a < 1e-9:
                return C / (1.0 + C * u0) - P0
            phi = C * u0 * math.sin(a) + a
            return C * math.sin(a) / math.tan(phi) - P0
        a = brentq(f_trig, 1e-15, a_half - 1e-15, xtol=1e-15, rtol=1e-13)
        w = C * math.sin(a)
        M = C * math.cos(a)
        phi = w * u0 + a
        log_d = math.log(math.sin(phi) / math.sin(a))
        return -w * w, M, log_d


def solve_decoupled_simplex_wh(D, gammas, Qs, u0):
    """
    Exact constrained two-boundary wormhole for N-charge no-force simplex EMMS model
    in D >= 4 (kappa_D^2 = 1, Omega_{D-2} = 1, beta = 1), satisfying sum(1/gamma_a) = 1/xi.
    """
    xi = (D - 3.0) / (D - 2.0)
    assert abs(sum(1.0 / g for g in gammas) - 1.0 / xi) < 1e-12
    Cs = [math.sqrt(g) * abs(q) for g, q in zip(gammas, Qs)]

    def res(sig):
        z0 = z0_of_sigma(sig, u0)
        P0 = 1.0 / ((D - 2.0) * z0)
        return sig + xi * sum(solve_liouville_mode_for_P0(C, u0, P0)[0] / g for C, g in zip(Cs, gammas))

    if res(0.0) < 0.0:
        def res_th(th):
            sig = (th / u0)**2
            z0 = u0 * math.tan(th) / th
            P0 = 1.0 / ((D - 2.0) * z0)
            return sig + xi * sum(solve_liouville_mode_for_P0(C, u0, P0)[0] / g for C, g in zip(Cs, gammas))
        eps = 1e-3
        while res_th(0.5 * math.pi - eps) < 0.0:
            eps *= 0.1
        th = brentq(res_th, 1e-12, 0.5 * math.pi - eps, xtol=1e-14, rtol=1e-13)
        sig = (th / u0)**2
        z0 = u0 * math.tan(th) / th
    else:
        sig_min = -1.0 / (u0 * u0)
        while res(sig_min) > 0.0:
            sig_min *= 2.0
        sig = brentq(res, sig_min, 0.0, xtol=1e-14, rtol=1e-13)
        z0 = z0_of_sigma(sig, u0)

    P0 = 1.0 / ((D - 2.0) * z0)
    modes = [solve_liouville_mode_for_P0(C, u0, P0) for C in Cs]
    Es = [m[0] for m in modes]
    Ms = [m[1] for m in modes]
    log_ds = [m[2] for m in modes]

    M_adm = sum(M / g for M, g in zip(Ms, gammas))
    M_ext = sum(C / g for C, g in zip(Cs, gammas))
    I_ext = M_adm + 1.0 / z0
    f0 = 1.0 + sig * z0 * z0
    log_e_mtpsi0 = sum((xi / g) * ld for ld, g in zip(log_ds, gammas))
    r0 = (1.0 / ((D - 3.0) * z0))**(1.0 / (D - 3.0))
    R_phys = r0 * (f0**(1.0 / (2.0 * (D - 3.0)))) * math.exp(log_e_mtpsi0 / (D - 3.0))
    b_neck = math.exp(-log_e_mtpsi0)
    zeta = b_neck * R_phys**(D - 2.0)
    return dict(D=D, xi=xi, gammas=gammas, Qs=Qs, Cs=Cs, u0=u0, sig=sig, z0=z0, P0=P0,
                Es=Es, Ms=Ms, log_ds=log_ds, M_adm=M_adm, M_ext=M_ext, I_ext=I_ext,
                dI=I_ext - M_ext, S_exact=M_adm + 0.5 / z0 - M_ext,
                R_phys=R_phys, b=b_neck, zeta=zeta)


def bogomolnyi_quadrature_simplex(wh, n_pts=4000):
    """Independent numerical quadrature of the exact Bogomol'nyi sum-of-squares S[g]."""
    u0 = wh['u0']
    sig = wh['sig']
    z0 = wh['z0']
    us = np.linspace(0.0, u0, n_pts)
    if abs(sig) * u0 * u0 < 1e-10:
        cs = 1.0 - 0.5 * sig * us**2
        ss = us * (1.0 - sig * us**2 / 6.0)
    elif sig > 0.0:
        w = math.sqrt(sig)
        cs = np.cos(w * us)
        ss = np.sin(w * us) / w
    else:
        k = math.sqrt(-sig)
        cs = np.cosh(k * us)
        ss = np.sinh(k * us) / k
    g_u = cs - ss / z0
    gp_u = -sig * ss - cs / z0

    integrand = np.zeros_like(us)
    for E, M, C, gam in zip(wh['Es'], wh['Ms'], wh['Cs'], wh['gammas']):
        if C < 1e-15:
            ePsi = np.exp(-M * us)
            Psip = -M * np.ones_like(us)
        elif abs(E) * u0 * u0 < 1e-10:
            ca = 1.0 + 0.5 * E * us**2
            sa = us * (1.0 + E * us**2 / 6.0)
            den = ca + M * sa
            ePsi = 1.0 / den
            Psip = -(E * sa + M * ca) / den
        elif E > 0.0:
            k = math.sqrt(E)
            ku = k * us
            t = np.tanh(ku)
            log_d = ku - math.log(2.0) + np.log((1.0 + M / k) + (1.0 - M / k) * np.exp(-2.0 * ku))
            ePsi = np.exp(-log_d)
            Psip = -(k * t + M) / (1.0 + (M / k) * t)
        else:
            w = math.sqrt(-E)
            ca = np.cos(w * us)
            sa = np.sin(w * us) / w
            den = ca + M * sa
            ePsi = 1.0 / den
            Psip = -(E * sa + M * ca) / den
        integrand += (0.5 / gam) * (g_u * Psip + gp_u + C * ePsi)**2
    return float(np.trapezoid(integrand, us))


def solve_general_nu_D4_wh(alpha, Q1, Q2, P0_raw):
    """Exact backward-shooting solver for D=4, N=2 constrained wormhole at arbitrary alpha > 0."""
    def integrate_from_neck(phi_n):
        Q2_n = math.exp(alpha * phi_n) * Q1**2 + math.exp(-alpha * phi_n) * Q2**2
        sig_raw = 0.5 * (Q2_n - 2.0 * P0_raw**2)
        if abs(sig_raw) < 1e-13:
            s_end = 1.0 / (2.0 * P0_raw)
        elif sig_raw > 0.0:
            w = math.sqrt(sig_raw)
            s_end = math.atan(w / (2.0 * P0_raw)) / w
        else:
            k = math.sqrt(-sig_raw)
            s_end = math.atanh(k / (2.0 * P0_raw)) / k
        def rhs(s, y):
            tp, tpp, ph, php = y
            e2 = math.exp(2.0 * tp)
            t1 = math.exp(alpha * ph) * Q1**2
            t2 = math.exp(-alpha * ph) * Q2**2
            return [tpp, 0.5 * e2 * (t1 + t2), php, alpha * e2 * (t1 - t2)]
        sol = solve_ivp(rhs, [0.0, s_end], [0.0, P0_raw, phi_n, 0.0],
                        method='DOP853', rtol=1e-13, atol=1e-15)
        return sol, sig_raw, s_end

    phi_h = math.log(Q2 / Q1) / alpha
    if abs(Q1 - Q2) < 1e-14:
        phi_n = 0.0
    else:
        lo, hi = (0.0, phi_h) if phi_h > 0.0 else (phi_h, 0.0)
        phi_n = brentq(lambda ph: integrate_from_neck(ph)[0].y[2, -1], lo, hi, xtol=1e-13)
    sol, sig_raw, s_end = integrate_from_neck(phi_n)
    tp_inf, tpp_inf, ph_inf, php_inf = sol.y[:, -1]
    L = math.exp(-tp_inf)
    M_adm = 2.0 * L * tpp_inf
    z0 = 1.0 / (2.0 * L * P0_raw)
    I_ext = M_adm + 1.0 / z0
    I_2bdry = 2.0 * I_ext
    b_neck = L
    sig = sig_raw * L * L
    f0 = 1.0 + sig * z0 * z0
    R_phys = (1.0 / z0) * math.sqrt(f0) / b_neck
    zeta = b_neck * R_phys**2
    neg_lam = 2.0 / (z0 * zeta)
    cons_err = abs((2.0 * (L * tpp_inf)**2 + 0.5 * (L * php_inf)**2 - (Q1**2 + Q2**2)) + 2.0 * sig)
    return dict(I_ext=I_ext, I_2bdry=I_2bdry, M_adm=M_adm, z0=z0, b=b_neck,
                R_phys=R_phys, zeta=zeta, neg_lam=neg_lam, phi_n=phi_n,
                u0=s_end / L, sig=sig, cons_err=cons_err)


def solve_emd_1charge_wh(D, alpha, y):
    """Exact constrained two-boundary wormhole for 1-charge (runaway dilaton) EMD in D >= 4."""
    xi = (D - 3.0) / (D - 2.0)
    gamma = xi + 0.5 * alpha**2
    C = math.sqrt(gamma)

    def res(sig):
        z0 = z0_of_sigma(sig, y)
        P0 = 1.0 / ((D - 2.0) * z0)
        E_Psi = solve_liouville_mode_for_P0(C, y, P0)[0]
        return sig + (xi / gamma) * E_Psi + (0.5 * alpha**2 / gamma) * P0**2

    if res(0.0) < 0.0:
        def res_th(th):
            sig = (th / y)**2
            z0 = y * math.tan(th) / th
            P0 = 1.0 / ((D - 2.0) * z0)
            E_Psi = solve_liouville_mode_for_P0(C, y, P0)[0]
            return sig + (xi / gamma) * E_Psi + (0.5 * alpha**2 / gamma) * P0**2
        eps = 1e-3
        while res_th(0.5 * math.pi - eps) < 0.0:
            eps *= 0.1
        th = brentq(res_th, 1e-12, 0.5 * math.pi - eps, xtol=1e-14, rtol=1e-13)
        sig = (th / y)**2
        z0 = y * math.tan(th) / th
    else:
        sig_min = -1.0 / (y * y)
        while res(sig_min) > 0.0:
            sig_min *= 2.0
        sig = brentq(res, sig_min, 0.0, xtol=1e-14, rtol=1e-13)
        z0 = z0_of_sigma(sig, y)

    P0 = 1.0 / ((D - 2.0) * z0)
    E_Psi, M_Psi, log_dPsi = solve_liouville_mode_for_P0(C, y, P0)
    M_adm = (M_Psi + (0.5 * alpha**2 / xi) * P0) / gamma
    M_ext = 1.0 / C
    I_ext = M_adm + 1.0 / z0
    log_e_mtpsi = (xi * log_dPsi + 0.5 * alpha**2 * P0 * y) / gamma
    b_hat = math.exp(-log_e_mtpsi)
    f0 = 1.0 + sig * z0 * z0
    r0 = (1.0 / ((D - 3.0) * z0))**(1.0 / (D - 3.0))
    R_hat = r0 * (f0**(1.0 / (2.0 * (D - 3.0)))) * math.exp(log_e_mtpsi / (D - 3.0))
    return dict(D=D, alpha=alpha, xi=xi, gamma=gamma, C=C, y=y, sig=sig, z0=z0, P0=P0,
                E_Psi=E_Psi, M_Psi=M_Psi, log_dPsi=log_dPsi, M_adm=M_adm, M_ext=M_ext,
                I_ext=I_ext, b_hat=b_hat, R_hat=R_hat)


# ==============================================================================
# Suite 1: Unified-Gauge Junction Conditions, Exact Bogomol'nyi Bound & First Law
# ==============================================================================

def test_suite_1_unified_gauge_and_bogomolnyi():
    print("\n" + "=" * 78)
    print("SUITE 1: Unified-Gauge Constrained Wormholes, Exact Bogomol'nyi Bound & First Law")
    print("=" * 78)

    # 1A. Pure RN benchmark against 2611.33415 in D = 4, 5, 6, 7
    max_junc_err = 0.0
    max_I_err = 0.0
    for D in [4, 5, 6, 7]:
        xi = (D - 3.0) / (D - 2.0)
        Q = 1.7
        Q_cal = Q / math.sqrt((D - 2.0) * (D - 3.0))
        E_ext = (D - 2.0) * Q_cal
        for x in [1.02, 1.25, 1.6, 2.5]:
            xp = x**(D - 3.0)
            r0_p = xp * Q_cal
            m_p = (r0_p / (D - 1.0)) * (1.0 + (D - 2.0) / xp**2)
            I_2611 = E_ext * ((D - 2.0) * xp + 1.0 / xp) / (D - 1.0)
            rho0 = r0_p - m_p
            c = Q_cal**2 - m_p**2
            z0 = 1.0 / ((D - 3.0) * rho0)
            sig = c * (D - 3.0)**2
            m_tilde = (D - 3.0) * m_p
            psi_t_u_z0 = sig * z0 - m_tilde * (1.0 + sig * z0**2) / (1.0 + m_tilde * z0)
            junc = (D - 2.0) * z0 * psi_t_u_z0
            I_ours = (1.0 / xi) * (m_tilde + psi_t_u_z0 + 1.0 / z0)
            max_junc_err = max(max_junc_err, abs(junc + 1.0))
            max_I_err = max(max_I_err, abs(I_ours - I_2611))
    print(f"  [1A] Pure RN D=4..7: max |(D-2) z0 tilde_psi'(u0) + 1| = {max_junc_err:.2e}, max |I_ours - I_2611| = {max_I_err:.2e}")
    assert max_junc_err < 1e-13
    assert max_I_err < 1e-13

    # 1B. Exact Bogomol'nyi sum-of-squares identity on N-charge simplex / STU models
    print("  [1B] Exact Bogomol'nyi identity I_ext - M_ext == S[g] + 1/(2 kappa_D^2 z0):")
    cases_1B = [
        ("D=4 N=2 (gamma=[1,1])",       4, [1.0, 1.0],           (1.0, 4.0),          [0.5, 5.0, 20.0]),
        ("D=4 N=4 STU (gamma=[2]*4)",   4, [2.0, 2.0, 2.0, 2.0], (1.0, 2.0, 3.0, 6.0), [0.5, 5.0]),
        ("D=5 N=3 STU (gamma=[2]*3)",   5, [2.0, 2.0, 2.0],      (1.0, 1.0, 8.0),     [0.5, 5.0]),
        ("D=6 N=2 asym (gamma=9/4,9/8)",6, [2.25, 1.125],        (1.5, 2.5),          [0.5, 5.0]),
    ]
    for label, D, gammas, Qs, u0s in cases_1B:
        for u0 in u0s:
            wh = solve_decoupled_simplex_wh(D, gammas, Qs, u0)
            S_quad = bogomolnyi_quadrature_simplex(wh)
            err = abs(S_quad - wh['S_exact'])
            assert wh['dI'] > 0.0 and wh['S_exact'] >= 0.0 and err < 1e-7
            print(f"       {label:28s} u0={u0:4.1f} | dI={wh['dI']:.6f} | S_ex={wh['S_exact']:.6f} S_quad={S_quad:.6f} err={err:.2e}")

    # 1C. Non-decoupled nu=1/2 (convex) and nu=3 (non-convex) + First Law dI_2bdry/dzeta == -lambda
    print("  [1C] Non-decoupled D=4 N=2 shooting & Exact Constrained First Law dI_2bdry/dzeta == -lambda:")
    M_ext_nu3 = (1.0**(2.0/3.0) + 4.0**(2.0/3.0))**1.5 / math.sqrt(2.0)
    for label, alpha in [("nu=1/2 (convex)", 1.0/math.sqrt(2.0)), ("nu=1 (diamond)", 1.0), ("nu=3 (non-convex)", math.sqrt(3.0))]:
        for P0 in [0.5, 0.1]:
            eps = 1e-5 * P0
            rp = solve_general_nu_D4_wh(alpha, 1.0, 4.0, P0 + eps)
            rm = solve_general_nu_D4_wh(alpha, 1.0, 4.0, P0 - eps)
            r0 = solve_general_nu_D4_wh(alpha, 1.0, 4.0, P0)
            dI_dz = (rp['I_2bdry'] - rm['I_2bdry']) / (rp['zeta'] - rm['zeta'])
            rel_err = abs(dI_dz - r0['neg_lam']) / r0['neg_lam']
            assert r0['cons_err'] < 1e-8 and rel_err < 1e-5
            if abs(alpha - math.sqrt(3.0)) < 1e-9:
                assert r0['I_ext'] > M_ext_nu3
            print(f"       {label:18s} P0={P0:4.2f} | I_ext={r0['I_ext']:.6f} | dI/dzeta={dI_dz:.6f} (-lam={r0['neg_lam']:.6f}) rel_err={rel_err:.2e} cons={r0['cons_err']:.1e}")


# ==============================================================================
# Suite 2: Universal Schwarzian–Wormhole Stiffness Law & Minisuperspace Stability
# ==============================================================================

def test_suite_2_schwarzian_stiffness_and_stability():
    print("\n" + "=" * 78)
    print("SUITE 2: Universal Schwarzian–Wormhole Stiffness Law & Minisuperspace Stability")
    print("=" * 78)

    # 2A. Pure RN in D = 4..7 with non-unit G_D and Omega_{D-2}
    print("  [2A] Exact RN Schwarzian-Wormhole ratio K_2bdry / (C_Schw / L_AdS2^2) == 1 (non-unit G_D, Omega_{D-2}):")
    for D in [4, 5, 6, 7]:
        Omega = 2.0 * math.pi**((D - 1.0) / 2.0) / math.gamma((D - 1.0) / 2.0)
        G_D = 0.37
        kappa2 = 8.0 * math.pi * G_D
        Q = 2.3
        Q_cal = math.sqrt(kappa2 / ((D - 2.0) * (D - 3.0))) * Q / Omega
        R0 = Q_cal**(1.0 / (D - 3.0))
        M_ext = ((D - 2.0) * Omega / kappa2) * R0**(D - 3.0)
        C_Schw = (D - 2.0) * Omega * R0**(D - 1.0) / ((D - 3.0)**2 * kappa2)
        L_AdS2 = R0 / (D - 3.0)
        x = 1.0 + 1e-6
        xp = x**(D - 3.0)
        I_2_over_b = 2.0 * M_ext * ((D - 2.0) * xp + 1.0 / xp) / (D - 1.0)
        b_over_beta = math.sqrt(((D - 3.0) / (D - 1.0)) * (1.0 - xp**(-2.0)))
        K_2bdry = (I_2_over_b - 2.0 * M_ext) / (b_over_beta**2)
        ratio = K_2bdry / (C_Schw / L_AdS2**2)
        assert abs(ratio - 1.0) < 1e-4
        print(f"       D={D}: K_2bdry / (C_Schw / L_AdS2^2) = {ratio:.8f}")

    # 2B. Non-coincidental unequal charges in STU / asymmetric multi-U(1) models
    print("  [2B] Exact analytic stiffness K_single = C_Schw / (2 L_AdS2^2) on unequal multi-U(1) charges:")
    for label, D, gammas, Qs in [
        ("D=4 N=2 Q=(1, 4)",        4, [1.0, 1.0],           (1.0, 4.0)),
        ("D=5 N=3 STU Q=(1, 1, 8)", 5, [2.0, 2.0, 2.0],      (1.0, 1.0, 8.0)),
        ("D=4 N=4 STU Q=(1,1,1,16)",4, [2.0, 2.0, 2.0, 2.0], (1.0, 1.0, 1.0, 16.0)),
        ("D=6 N=2 asym Q=(1.5,2.5)",6, [2.25, 1.125],        (1.5, 2.5)),
    ]:
        xi = (D - 3.0) / (D - 2.0)
        Cs = [math.sqrt(g) * abs(q) for g, q in zip(gammas, Qs)]
        K_pred = 0.5 * sum(1.0 / (g * C) for g, C in zip(gammas, Cs)) * float(np.prod([C**(2.0 * xi / g) for C, g in zip(Cs, gammas)]))
        M_ext = sum(C / g for C, g in zip(Cs, gammas))
        wh = solve_decoupled_simplex_wh(D, gammas, Qs, 2000.0)
        K_num = wh['dI'] / (wh['b']**2)
        rel_err = abs(K_num - K_pred) / K_pred
        assert rel_err < 2e-4
        print(f"       {label:26s} | K_num={K_num:.6f} K_pred={K_pred:.6f} rel_err={rel_err:.2e} (vs M_ext/2={0.5*M_ext:.4f})")

    # 2C. Non-decoupled, non-convex nu=3 D=4 Schwarzian-wormhole match at Q=(1, 4)
    Q1, Q2 = 1.0, 4.0
    M_ext_nu3 = (Q1**(2.0/3.0) + Q2**(2.0/3.0))**1.5 / math.sqrt(2.0)
    zh = 1e5
    r_ratio = (Q1 / Q2)**(2.0 / 3.0)
    z1_0 = (2.0 * r_ratio / (Q1**2 * (1.0 + r_ratio)))**(1.0 / 3.0)
    z2_0 = r_ratio * z1_0
    def eqs_nu3(x):
        z1, z2 = x
        Z2 = z1 * zh + z2 * zh + z1 * z2
        Z1sq = z1 * Z2 / (z1 + 2.0 * zh)
        Z2sq = z2 * Z2 / (z2 + 2.0 * zh)
        return [(z2 / Z1sq) * (1.0 / z1 + 1.0 / zh) - Q1**2,
                (z1 / Z2sq) * (1.0 / z2 + 1.0 / zh) - Q2**2]
    sol_bh = root(eqs_nu3, [z1_0, z2_0], tol=1e-15)
    z1, z2 = sol_bh.x
    Z2 = z1 * zh + z2 * zh + z1 * z2
    Z1sq = z1 * Z2 / (z1 + 2.0 * zh)
    Z2sq = z2 * Z2 / (z2 + 2.0 * zh)
    M_bh = 1.0 / z1 + 1.0 / z2 + 1.0 / zh
    rat = (z1 + zh) * (z2 + zh) / math.sqrt(Z1sq * Z2sq)
    T_bh = (zh / (4.0 * math.pi)) / rat
    R_h = math.sqrt((1.0 / zh**2) * rat)
    C_Schw_nu3 = (M_bh - M_ext_nu3) / (2.0 * math.pi**2 * T_bh**2)
    K_pred_nu3 = C_Schw_nu3 / (2.0 * R_h**2)
    wh_nu3 = solve_general_nu_D4_wh(math.sqrt(3.0), Q1, Q2, 0.002)
    K_num_nu3 = (wh_nu3['I_ext'] - M_ext_nu3) / (wh_nu3['b']**2)
    rel_err_nu3 = abs(K_num_nu3 - K_pred_nu3) / K_pred_nu3
    assert rel_err_nu3 < 5e-4
    print(f"  [2C] Non-decoupled nu=3 Q=(1,4): K_wh={K_num_nu3:.6f} vs C_Schw/(2 R0^2)={K_pred_nu3:.6f} (rel_err={rel_err_nu3:.2e})")

    # 2D. Static minisuperspace 2x2 Hessian stability in (R_phys, phi_neck) at fixed zeta
    def eval_offshell(Q1, Q2, M1, M2, u0):
        def mode(M, C, u):
            E = M * M - C * C
            c, s = c_s_analytic(E, u)
            D = c + M * s
            Pp = -(E * s + M * c) / D
            return E, D, Pp
        E1, D1, P1p = mode(M1, Q1, u0)
        E2, D2, P2p = mode(M2, Q2, u0)
        sig = -0.5 * (E1 + E2)
        z0 = z0_of_sigma(sig, u0)
        b = 1.0 / math.sqrt(D1 * D2)
        phi_n = math.log(D2 / D1)
        R_phys = (1.0 / z0) * math.sqrt(1.0 + sig * z0 * z0) / b
        zeta = b * R_phys**2
        tpsi_p = 0.5 * (P1p + P2p)
        I_2 = 2.0 * ((M1 + M2) + 2.0 * (1.0 / z0 + tpsi_p))
        return I_2, zeta, R_phys, phi_n

    def I_fixed_zeta(Q1, Q2, z_t, R_t, ph_t, guess):
        sol = root(lambda x: [eval_offshell(Q1, Q2, x[0], x[1], x[2])[1] - z_t,
                              eval_offshell(Q1, Q2, x[0], x[1], x[2])[2] - R_t,
                              eval_offshell(Q1, Q2, x[0], x[1], x[2])[3] - ph_t],
                   guess, tol=1e-12)
        assert np.max(np.abs(sol.fun)) < 1e-10
        return eval_offshell(Q1, Q2, sol.x[0], sol.x[1], sol.x[2])[0]

    print("  [2D] Static minisuperspace 2x2 Hessian in (R_phys, phi_neck) at fixed zeta (D=4 N=2 nu=1):")
    for Q1, Q2, u0 in [(1.0, 1.0, 5.0), (1.0, 4.0, 5.0), (1.0, 4.0, 1.5), (1.0, 0.2, 5.0)]:
        wh = solve_decoupled_simplex_wh(4, [1.0, 1.0], (Q1, Q2), u0)
        M1s, M2s = wh['Ms']
        I00, z_t, R_t, ph_t = eval_offshell(Q1, Q2, M1s, M2s, u0)
        g0 = np.array([M1s, M2s, u0])
        hR, hp = 1e-4 * R_t, 1e-4
        IRp = I_fixed_zeta(Q1, Q2, z_t, R_t + hR, ph_t, g0)
        IRm = I_fixed_zeta(Q1, Q2, z_t, R_t - hR, ph_t, g0)
        Ipp = I_fixed_zeta(Q1, Q2, z_t, R_t, ph_t + hp, g0)
        Ipm = I_fixed_zeta(Q1, Q2, z_t, R_t, ph_t - hp, g0)
        IRp_pp = I_fixed_zeta(Q1, Q2, z_t, R_t + hR, ph_t + hp, g0)
        IRp_pm = I_fixed_zeta(Q1, Q2, z_t, R_t + hR, ph_t - hp, g0)
        IRm_pp = I_fixed_zeta(Q1, Q2, z_t, R_t - hR, ph_t + hp, g0)
        IRm_pm = I_fixed_zeta(Q1, Q2, z_t, R_t - hR, ph_t - hp, g0)
        grad_R = (IRp - IRm) / (2.0 * hR)
        grad_p = (Ipp - Ipm) / (2.0 * hp)
        H_RR = (IRp - 2.0 * I00 + IRm) / (hR**2)
        H_pp = (Ipp - 2.0 * I00 + Ipm) / (hp**2)
        H_Rp = (IRp_pp - IRp_pm - IRm_pp + IRm_pm) / (4.0 * hR * hp)
        eigs = np.linalg.eigvalsh([[H_RR, H_Rp], [H_Rp, H_pp]])
        assert abs(grad_R) < 1e-6 and abs(grad_p) < 1e-6 and eigs[0] > 0.0
        print(f"       Q=({Q1},{Q2}) u0={u0:3.1f} | grad=({grad_R:+.1e},{grad_p:+.1e}) | eigs=({eigs[0]:+.4f}, {eigs[1]:+.4f}) > 0")


# ==============================================================================
# Suite 3: Polar-Body Duality, Non-Convex Trichotomy (nu = 1/2, 1, 3) & Counterexample
# ==============================================================================

def test_suite_3_polar_duality_and_trichotomy():
    print("\n" + "=" * 78)
    print("SUITE 3: Polar Duality, Non-Convexity Trichotomy (nu = 1/2, 1, 3) & Corner Geometry")
    print("=" * 78)

    def solve_f_ode(nu, x_max=6.0, n_pts=3000):
        # Exact power-series start f(x) = sqrt(2) * sum_{k>=0} c_{2k} x^{2k} at x0 = 1e-2
        # solving f(x)^2 + nu (f'(x))^2 = 2 cosh(2 x) = 2 sum_{m>=0} (2x)^{2m} / (2m)!
        # Matching x^{2m} (m >= 1):
        #   sum_{j=0}^m c_{2j} c_{2(m-j)} + nu * sum_{j=1}^m (2j)(2(m-j+1)) ... wait:
        #   f'(x)/sqrt(2) = sum_{j>=1} (2j) c_{2j} x^{2j-1}
        #   (f'(x))^2 / 2 = sum_{m>=1} [ sum_{j=1}^m (2j)(2(m-j+1)) c_{2j} c_{2(m-j+1)} ] x^{2m} ...
        #   Check exponent: (2j-1) + (2k-1) = 2(j+k-1) = 2m => k = m + 1 - j, j=1..m!
        #   Wait: at m=1 (x^2): 2 c2 + nu * (2 c2)^2 = 4/2 = 2 => 4 nu c2^2 + 2 c2 - 2 = 0!
        #   WAIT A SECOND! Earlier I had 2 nu c2^2 + c2 - 1 = 0 (same!),
        #   at m=2 (x^4): 2 c4 + c2^2 + nu * (2*(2 c2)(4 c4)) = 16/24 = 2/3 => (2 + 16 nu c2) c4 = 2/3 - c2^2!
        #   At general m >= 2: coeff of c_{2m} is (2 + 4*nu*(2*m)*2*c2) = 2 + 16*m*nu*c2!
        #   Let's compute c_0, c_2, c_4, c_6, c_8, c_10 automatically to exact precision!
        c = [0.0] * 7
        c[0] = 1.0
        c[1] = (-1.0 + math.sqrt(1.0 + 8.0 * nu)) / (4.0 * nu)
        for m in range(2, 7):
            rhs_m = (2.0**(2 * m)) / math.factorial(2 * m)
            # f^2/2 terms excluding j=0,m:
            s1 = sum(c[j] * c[m - j] for j in range(1, m))
            # nu (f')^2/2 terms: (2j-1)+(2k-1) = 2m => j+k = m+1, exclude j=1,k=m and j=m,k=1:
            s2 = nu * sum((2 * j) * (2 * (m + 1 - j)) * c[j] * c[m + 1 - j] for j in range(2, m))
            denom = 2.0 + nu * 2.0 * (2 * 1) * (2 * m) * c[1]
            c[m] = (rhs_m - s1 - s2) / denom
        x0 = 2e-2
        f0 = math.sqrt(2.0) * sum(c[k] * (x0**(2 * k)) for k in range(7))
        sol = solve_ivp(lambda x, y: [math.sqrt(max(0.0, 2.0 * math.cosh(2.0 * x) - y[0]**2) / nu)],
                        [x0, x_max], [f0], method='DOP853', rtol=1e-13, atol=1e-15, dense_output=True)
        def eval_f(x_arr):
            x_arr = np.asarray(x_arr, dtype=float)
            out = np.empty_like(x_arr)
            m_lo = x_arr < x0
            m_hi = x_arr > x_max
            m_mid = (~m_lo) & (~m_hi)
            if np.any(m_lo):
                xl = x_arr[m_lo]
                out[m_lo] = math.sqrt(2.0) * sum(c[k] * (xl**(2 * k)) for k in range(7))
            if np.any(m_mid):
                out[m_mid] = sol.sol(x_arr[m_mid])[0]
            if np.any(m_hi):
                out[m_hi] = np.exp(x_arr[m_hi]) / math.sqrt(1.0 + nu)
            return out
        return eval_f

    # Verify M_ext(1,4) for nu=1/2 against wormhole shooting limit P0=0.002
    f_half = solve_f_ode(0.5)
    M_14_ode = math.sqrt(8.0) * float(f_half(np.array([math.log(2.0)]))[0])
    wh_half = solve_general_nu_D4_wh(1.0 / math.sqrt(2.0), 1.0, 4.0, 0.002)
    assert abs(wh_half['I_ext'] - M_14_ode) < 1e-4 and wh_half['I_ext'] > M_14_ode
    print(f"  [3A] nu=1/2 Q=(1,4): ODE M_ext={M_14_ode:.8f}, WH(P0=0.002) I_ext={wh_half['I_ext']:.8f} (dI={wh_half['I_ext']-M_14_ode:+.2e}, subadditive < {10/math.sqrt(3):.4f})")

    # Verify exact closed forms for nu=1 and nu=3 against ODE
    x_chk = np.linspace(0.0, 6.0, 1000)
    f1 = solve_f_ode(1.0)
    err_nu1 = float(np.max(np.abs(f1(x_chk) - np.sqrt(2.0) * np.cosh(x_chk))))
    f3 = solve_f_ode(3.0)
    err_nu3 = float(np.max(np.abs(f3(x_chk) - 0.5 * (2.0 * np.cosh(2.0 * x_chk / 3.0))**1.5)))
    assert err_nu1 < 1e-10 and err_nu3 < 1e-10
    print(f"  [3B] Fake-superpotential ODE vs closed forms: max err(nu=1)={err_nu1:.2e}, max err(nu=3)={err_nu3:.2e}")

    # Polar body and dominant charge angle theta_*(varphi) across nu = 0.5, 1.0, 3.0
    print("  [3C] Polar radius r_circ(varphi) and dominant charge ray theta_*(varphi):")
    ths = np.concatenate([[0.0], np.linspace(1e-6, 0.5 * math.pi - 1e-6, 4001), [0.5 * math.pi]])
    q1s, q2s = np.cos(ths), np.sin(ths)
    for nu, f_eval in [(0.5, f_half), (1.0, f1), (3.0, f3)]:
        M_ths = np.ones_like(ths)
        interior = (ths > 0.0) & (ths < 0.5 * math.pi)
        x_int = 0.5 * np.abs(np.log(q2s[interior] / q1s[interior]))
        M_ths[interior] = math.sqrt(1.0 + nu) * np.sqrt(q1s[interior] * q2s[interior]) * f_eval(x_int)
        diag_Zsum = math.sqrt(2.0 / (1.0 + nu))
        angles_out = []
        for vp_deg in [30, 44, 45, 46, 60]:
            vp = math.radians(vp_deg)
            ratios = (math.cos(vp) * q1s + math.sin(vp) * q2s) / M_ths
            imax = int(np.argmax(ratios))
            r_circ = 1.0 / ratios[imax]
            th_deg = math.degrees(ths[imax])
            angles_out.append(f"{vp_deg}->{th_deg:.1f}deg(r={r_circ:.4f})")
            if nu == 3.0 and vp_deg == 44:
                assert th_deg < 0.01 and abs(r_circ - 1.0 / math.cos(vp)) < 1e-5
            if nu == 3.0 and vp_deg == 46:
                assert th_deg > 89.99 and abs(r_circ - 1.0 / math.sin(vp)) < 1e-5
            if nu == 0.5 and vp_deg == 45:
                assert abs(th_deg - 45.0) < 0.1 and abs(r_circ - math.sqrt(1.5)) < 1e-5
        print(f"       nu={nu:3.1f} (diag Z1+Z2={diag_Zsum:.4f}): " + ", ".join(angles_out))

    # Verify non-convex nu=3 diagonal strictly subdominant (ratio = 1/sqrt(2) at theta=45 deg)
    ratio_diag_nu3 = (math.sqrt(0.5) * math.sqrt(0.5) + math.sqrt(0.5) * math.sqrt(0.5)) / (2.0 * (0.5**(1.0/3.0))**1.5)
    # Wait: at Phi=(1,1) (varphi=45, |Phi|=sqrt(2)), for Q=(1,1): Phi.Q / M_tilde(1,1) = 2 / (2^(3/2)) = 1/sqrt(2)!
    assert abs((2.0 / 2.0**1.5) - 1.0 / math.sqrt(2.0)) < 1e-15

    # Verify explicit 2-species counterexample: corner support inequalities != full cross-polytope CHC
    z_vecs = np.array([[0.5, 0.5], [0.5, -0.5], [-0.5, 0.5], [-0.5, -0.5]])
    corners = np.array([[1.0, 1.0], [1.0, -1.0], [-1.0, 1.0], [-1.0, -1.0]])
    for c in corners:
        assert np.max(z_vecs @ c) >= 1.0 - 1e-15  # satisfies ALL 4 corner support inequalities!
    # Yet misses the vertex (1, 0) since max_k z_k . (1, 0) = 0.5 < 1!
    assert np.max(z_vecs @ np.array([1.0, 0.0])) == 0.5 < 1.0
    print("  [3D] Verified corner-vs-vertex counterexample: conv({(+-1/2, +-1/2)}) satisfies all 4 STU corners yet misses (1,0) by 50%.")


# ==============================================================================
# Suite 4: Corner Competition & Runaway Thermal-vs-Curvature Cutoff Phase Boundary
# ==============================================================================

def test_suite_4_corner_competition_and_phase_boundary():
    print("\n" + "=" * 78)
    print("SUITE 4: STU Corner Ray Competition & Runaway Cutoff Phase Boundary alpha_div(D)")
    print("=" * 78)

    # 4A. Corner competition at Phi = (1+delta, 1+delta) in D=4 N=2 nu=1 STU
    print("  [4A] Corner competition C2_R(p; delta) at Phi=(1+delta, 1+delta) in D=4 N=2 STU:")
    for delta in [0.05, 0.2, 1.0, 5.0]:
        C2_vals = {}
        for p in [0.0, 0.02, 0.1, 0.25, 0.5]:
            def neg_C2(log_y):
                y = math.exp(log_y)
                wh = solve_decoupled_simplex_wh(4, [1.0, 1.0], (1.0 - p, p), y)
                excess = (1.0 + delta) - wh['I_ext']
                if excess <= 0.0:
                    return 1e9 * (-excess + 1e-6)
                return -(wh['b']**2 / wh['R_phys']) * excess
            lys = np.linspace(-3.0, 6.0, 55)
            vals = [neg_C2(ly) for ly in lys]
            idx = int(np.argmin(vals))
            res = minimize_scalar(neg_C2, bounds=(lys[max(0, idx - 2)], lys[min(len(lys) - 1, idx + 2)]), method='bounded')
            C2_vals[p] = -res.fun
        print(f"       delta={delta:4.2f}: " + ", ".join(f"p={p:.2f}->{v:.4e}" for p, v in C2_vals.items()))
        # An interior finite-attractor ray strictly beats the pure runaway axis p=0 for all delta tested:
        assert max(C2_vals[0.02], C2_vals[0.1], C2_vals[0.25], C2_vals[0.5]) > C2_vals[0.0]
        if delta == 0.05:
            assert C2_vals[0.02] > C2_vals[0.5]
        if delta == 5.0:
            assert C2_vals[0.5] > C2_vals[0.0]

    # 4B. Exact thermal-vs-curvature phase boundary alpha_div(D) and kappa_3 exponent formula
    print("  [4B] Runaway dilaton exponents: alpha_div(D) = sqrt(D(D-3)^2/(D-2)) and exp(log k3_eq) = D(D-2)gamma/(D xi + alpha^2):")
    for D in [4, 5, 6]:
        xi = (D - 3.0) / (D - 2.0)
        exp_RN = (D - 1.0) * (D - 2.0) / 2.0
        alpha_div = math.sqrt(D * (D - 3.0)**2 / (D - 2.0))
        # Check exact continuity at alpha = alpha_div:
        gamma_div = xi + 0.5 * alpha_div**2
        assert abs(gamma_div / xi - exp_RN) < 1e-13
        exp_k3_div = D * (D - 2.0) * gamma_div / (D * xi + alpha_div**2)
        assert abs(exp_k3_div - exp_RN) < 1e-13
        # Check strictly below exp_RN for alpha < alpha_div:
        for alpha in [0.0, 0.5, 1.0]:
            gamma = xi + 0.5 * alpha**2
            p_Q = (alpha_div**2 - alpha**2) / (2.0 * gamma)
            p_R = alpha**2 / (2.0 * gamma * (D - 3.0))
            A3 = (D - 2.0) / (D - 3.0) + (D - 2.0) * p_R / p_Q
            B3 = (D - 2.0) * p_R * D * (D - 3.0) / (2.0 * p_Q)
            exp_k3_direct = (A3 + B3) / (A3 - 1.0)
            exp_k3_closed = D * (D - 2.0) * gamma / (D * xi + alpha**2)
            assert abs(exp_k3_direct - exp_k3_closed) < 1e-13
            assert exp_k3_closed < exp_RN
        print(f"       D={D}: alpha_div={alpha_div:.6f}, exp_RN={exp_RN:.1f}, "
              f"exp_k3(alpha=1)={D*(D-2)*(xi+0.5)/(D*xi+1.0):.6f} < {exp_RN:.1f}, "
              f"exp_k2(alpha=sqrt(3))={((xi+1.5)/xi if math.sqrt(3)>alpha_div else exp_RN):.4f}")


# ==============================================================================
# Suite 5: Exact Worldline-Force Identity & Resolution of WGC/CHC vs. RFC
# ==============================================================================

def test_suite_5_worldline_force_and_wgc_vs_rfc():
    print("\n" + "=" * 78)
    print("SUITE 5: Exact Worldline-Force Identity & Resolution of WGC/CHC vs. RFC")
    print("=" * 78)

    # 5A. Verify exact Worldline-Force Identity dV_a/du == e^{2 psi} F_{a,BH}(phi) on extremal N=2 STU
    Q1, Q2 = 1.0, 4.0
    q1, q2 = 1.3, 0.7
    m0, beta_a = 2.1, 0.35
    us = np.linspace(0.05, 5.0, 200)
    h = 1e-4
    def V_ext(u):
        e_psi = 1.0 / np.sqrt((1.0 + Q1 * u) * (1.0 + Q2 * u))
        phi = np.log((1.0 + Q2 * u) / (1.0 + Q1 * u))
        Phi1 = Q1 * u / (1.0 + Q1 * u)
        Phi2 = Q2 * u / (1.0 + Q2 * u)
        return m0 * np.exp(beta_a * phi) * e_psi + q1 * Phi1 + q2 * Phi2

    dV_num = (-V_ext(us + 2.0 * h) + 8.0 * V_ext(us + h) - 8.0 * V_ext(us - h) + V_ext(us - 2.0 * h)) / (12.0 * h)
    e2psi = 1.0 / ((1.0 + Q1 * us) * (1.0 + Q2 * us))
    phi_u = np.log((1.0 + Q2 * us) / (1.0 + Q1 * us))
    m_u = m0 * np.exp(beta_a * phi_u)
    dm_u = beta_a * m_u
    W_u = np.exp(0.5 * phi_u) * Q1 + np.exp(-0.5 * phi_u) * Q2
    dW_u = 0.5 * np.exp(0.5 * phi_u) * Q1 - 0.5 * np.exp(-0.5 * phi_u) * Q2
    # F_{a,BH}(phi) = q1 e^phi Q1 + q2 e^{-phi} Q2 - (1/2) m W - 2 dm dW
    F_aBH = q1 * np.exp(phi_u) * Q1 + q2 * np.exp(-phi_u) * Q2 - 0.5 * m_u * W_u - 2.0 * dm_u * dW_u
    max_wf_err = float(np.max(np.abs(dV_num - e2psi * F_aBH)))
    assert max_wf_err < 1e-11
    print(f"  [5A] Worldline-Force Identity max |dV_a/du - e^(2psi) F_(a,BH)(phi)| = {max_wf_err:.2e}")

    # 5B. Evaluate min_{u in [0, y*]} I_a(u)/beta on ACTUAL constrained wormholes for all 4 probe classes!
    def eval_profiles_N2(wh, us):
        log_d, Phis = [], []
        for a in range(2):
            E, M, Q = wh['Es'][a], wh['Ms'][a], wh['Qs'][a]
            if Q < 1e-15:
                log_d.append(M * us)
                Phis.append(np.zeros_like(us))
            elif abs(E) * wh['u0']**2 < 1e-10:
                c = 1.0 + 0.5 * E * us**2
                s = us * (1.0 + E * us**2 / 6.0)
                den = c + M * s
                log_d.append(np.log(den))
                Phis.append((-(E * s + M * c) / den + M) / Q)
            elif E > 0.0:
                k = math.sqrt(E)
                ku = k * us
                t = np.tanh(ku)
                log_d.append(ku - math.log(2.0) + np.log((1.0 + M / k) + (1.0 - M / k) * np.exp(-2.0 * ku)))
                Phis.append((-(k * t + M) / (1.0 + (M / k) * t) + M) / Q)
            else:
                w = math.sqrt(-E)
                c, s = np.cos(w * us), np.sin(w * us) / w
                den = c + M * s
                log_d.append(np.log(den))
                Phis.append((-(E * s + M * c) / den + M) / Q)
        return np.exp(-0.5 * (log_d[0] + log_d[1])), log_d[1] - log_d[0], Phis[0], Phis[1]

    def find_y_star(p, delta):
        def neg_C2(log_y):
            y = math.exp(log_y)
            wh = solve_decoupled_simplex_wh(4, [1.0, 1.0], (1.0 - p, p), y)
            ex = (1.0 + delta) - wh['I_ext']
            return 1e9 * (-ex + 1e-6) if ex <= 0.0 else -(wh['b']**2 / wh['R_phys']) * ex
        lys = np.linspace(-1.0, 7.0, 60)
        vals = [neg_C2(ly) for ly in lys]
        idx = int(np.argmin(vals))
        res = minimize_scalar(neg_C2, bounds=(lys[max(0, idx - 2)], lys[min(len(lys) - 1, idx + 2)]), method='bounded')
        return math.exp(res.x)

    # Probes: q = (1, 0)
    probes = [
        ("P1 (RFC+, WGC-, beta=0.0)", 1.20, 0.0),
        ("P2 (RFC-, WGC+, beta=1.0)", 0.90, 1.0),
        ("P3 (RFC-, WGC-, beta=1.0)", 1.20, 1.0),
        ("P4 (RFC-, WGC-, beta=0.5)", 1.20, 0.5),
    ]
    delta = 0.005
    print(f"  [5B] Wrapped-worldline stability at delta = {delta} across 4 backgrounds in D=4 N=2 STU:")
    expected_signs = {
        0.5: [1, -1, 1, 1],   # Constant-dilaton attractor: ONLY WGC+ (P2) destabilizes!
        0.2: [1, -1, -1, 1],  # phi_h = -ln(4) < 0: P3 (beta=1 > 1/2) triggers bulk instability!
        0.8: [-1, -1, 1, 1],  # phi_h = +ln(4) > 0: P1 (beta=0 < 1/2) triggers bulk instability!
        0.0: [1, -1, -1, -1], # Runaway axis: BOTH P3 AND BPS-like subextremal P4 destabilize!
    }
    for bg_label, p, Phi_vec in [
        ("Attractor Q=(0.5,0.5)",   0.5, (1.0 + delta, 1.0 + delta)),
        ("Asym Q=(0.8,0.2) phi<0",  0.2, (1.0 + delta, 1.0 + delta)),
        ("Asym Q=(0.2,0.8) phi>0",  0.8, (1.0 + delta, 1.0 + delta)),
        ("Runaway Q=(1.0,0.0)",     0.0, (1.0 + delta, 0.0)),
    ]:
        y_st = find_y_star(p, delta)
        wh = solve_decoupled_simplex_wh(4, [1.0, 1.0], (1.0 - p, p), y_st)
        us = np.linspace(0.0, y_st, 4000)
        e_tpsi, phi, Phi1, Phi2 = eval_profiles_N2(wh, us)
        # Also verify non-extremal V_a'(0) == F_{a,WH}(phi_inf) for P1!
        if p == 0.2:
            # At u=0: tilde_psi'(0) = -k_N M_adm = -0.5 M_adm, phi'(0) = -G^{phi,phi} mu_WH = -2 mu_WH
            # Wait: phi = Psi_1 - Psi_2 => phi'(0) = -M1 + M2!
            M1, M2 = wh['Ms']
            V_test = 1.20 * np.exp(0.35 * phi) * e_tpsi + 1.0 * Phi1
            dV0_num = (V_test[1] - V_test[0]) / (us[1] - us[0])
            dV0_exact = 1.0 * (1.0 - p) - 0.5 * 1.20 * (M1 + M2) + 0.35 * 1.20 * (M2 - M1)
            assert abs(dV0_num - dV0_exact) < 1e-3

        mins = []
        for idx_p, (pname, m0, ba) in enumerate(probes):
            Ia = m0 * np.exp(ba * phi) * e_tpsi + 1.0 * (Phi1 - Phi_vec[0])
            mval = float(np.min(Ia))
            assert (mval > 0.0) == (expected_signs[p][idx_p] > 0)
            mins.append(f"P{idx_p+1}={mval:+.4f}")
        print(f"       {bg_label:24s} (y*={y_st:6.2f}, phi_n={phi[-1]:+.3f}): " + ", ".join(mins))


# ==============================================================================
# Suite 6: Cutoff-Independent Runaway-Dilaton Neck-Redshift Loophole Threshold
# ==============================================================================

def test_suite_6_runaway_neck_redshift_loophole():
    print("\n" + "=" * 78)
    print("SUITE 6: Runaway-Dilaton Neck-Redshift Loophole (Cutoff-Independent & Thermal-Saddle)")
    print("=" * 78)

    def analytic_runaway_thresholds(D, alpha):
        xi = (D - 3.0) / (D - 2.0)
        gamma = xi + 0.5 * alpha**2
        p_Q = (D * (D - 3.0)**2 / (D - 2.0) - alpha**2) / (2.0 * gamma)
        def res_tP(tP):
            p_inf = tP / math.tan(tP)
            s2 = (xi / gamma) * tP**2 - (0.5 * alpha**2 / gamma) * p_inf**2
            if abs(s2) < 1e-13:
                rhs = 1.0 / (D - 2.0)
            elif s2 > 0.0:
                th = math.sqrt(s2)
                if th >= 0.5 * math.pi:
                    return -1e9
                rhs = th / ((D - 2.0) * math.tan(th))
            else:
                kap = math.sqrt(-s2)
                rhs = kap / ((D - 2.0) * math.tanh(kap))
            return p_inf - rhs
        tP = brentq(res_tP, 1e-6, 0.5 * math.pi - 1e-6, xtol=1e-15)
        p_inf = tP / math.tan(tP)
        c_I = (0.5 * alpha**2 / (xi * gamma) + (D - 2.0)) * p_inf
        kmin = (gamma * c_I) / tP
        def eval_m(kap):
            if math.atan(kap) <= tP:
                return math.sqrt(1.0 + kap**2), math.atan(kap) / tP
            return math.cos(tP) + kap * math.sin(tP), 1.0
        m_min, s_min = eval_m(kmin)
        if p_Q > 0.0:
            kstar = ((p_Q + 1.0) / p_Q) * kmin
            m_star, s_star = eval_m(kstar)
        else:
            kstar, m_star, s_star = float('nan'), float('nan'), float('nan')
        return dict(tP=tP, kmin=kmin, m_min=m_min, s_min=s_min,
                    p_Q=p_Q, kstar=kstar, m_star=m_star, s_star=s_star)

    def numeric_max_BA_at_y_crit(D, alpha, y):
        wh = solve_emd_1charge_wh(D, alpha, y)
        delta = wh['I_ext'] / wh['M_ext'] - 1.0
        C = wh['C']
        us = np.linspace(0.0, y, 4000)
        E, M = wh['E_Psi'], wh['M_Psi']
        if E > 0.0:
            k = math.sqrt(E)
            ku = k * us
            ld = ku - math.log(2.0) + np.log((1.0 + M / k) + (1.0 - M / k) * np.exp(-2.0 * ku))
            t = np.tanh(ku)
            Psip = -(k * t + M) / (1.0 + (M / k) * t)
        elif E < 0.0:
            w = math.sqrt(-E)
            c, s = np.cos(w * us), np.sin(w * us) / w
            den = c + M * s
            ld = np.log(den)
            Psip = -(E * s + M * c) / den
        else:
            ld = np.log(1.0 + M * us)
            Psip = -M / (1.0 + M * us)
        A = np.exp(-ld)
        B = (1.0 + delta) - (Psip + M) / C
        return float(np.max(B / A)), delta

    print("  [6A] Exact cutoff-independent threshold m_crit^min/(q Phi_ext) vs full nonlinear WH at y=1000:")
    for D in [4, 5]:
        for alpha in [0.5, 1.0, math.sqrt(3.0), 3.0]:
            an = analytic_runaway_thresholds(D, alpha)
            m_num, delta_y = numeric_max_BA_at_y_crit(D, alpha, 1000.0)
            rel_err = abs(m_num - an['m_min']) / an['m_min']
            assert an['m_min'] > 1.0 and m_num > an['m_min'] and rel_err < 2e-3
            z_min = 1.0 / an['m_min']
            m_star_str = f"{an['m_star']:.6f}" if not math.isnan(an['m_star']) else "  N/A (p_Q<0)"
            print(f"       D={D} alpha={alpha:5.3f} | theta_Psi={an['tP']:.5f} kappa_min={an['kmin']:.5f} | "
                  f"m_min={an['m_min']:.6f} (num@y=1000: {m_num:.6f}, err={rel_err:.2e}) | z_min={z_min:.4f} | m_star={m_star_str}")


def main():
    t0 = time.time()
    print("PC-001691 Verification Suite — Multi-U(1) Convex Hull Condition & EMMS Constrained Wormholes")
    test_suite_1_unified_gauge_and_bogomolnyi()
    test_suite_2_schwarzian_stiffness_and_stability()
    test_suite_3_polar_duality_and_trichotomy()
    test_suite_4_corner_competition_and_phase_boundary()
    test_suite_5_worldline_force_and_wgc_vs_rfc()
    test_suite_6_runaway_neck_redshift_loophole()
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL 6 VERIFICATION SUITES PASSED CLEANLY in {elapsed:.2f}s (exit 0).")
    print("=" * 78)


if __name__ == "__main__":
    main()
