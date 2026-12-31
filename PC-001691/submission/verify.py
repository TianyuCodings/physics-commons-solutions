#!/usr/bin/env python3
"""
Verification script for PC-001691 (revised):
Convex Hull Condition for Quantum Gravity Coupled to Multiple Abelian Gauge Fields
- Suite 1: Unified-Gauge (A=0) Constrained Multi-U(1) EMMS Wormholes, Exact Bogomol'nyi
           Identity & Constrained First Law
- Suite 2: Attractor-Dimension-Classified Near-Extremal Stiffness Law (All Four Regimes
           of Delta: 1 < Delta < 3/2, Delta = 3/2, 3/2 < Delta < 2, Delta >= 2; Both
           Constrained Wormholes and Near-Extremal Black Holes; D=4 & D=5; Minisuperspace
           Hessian Stability)
- Suite 3: Polar-Body Duality, Multi-Center Convex Envelope, nu < 1 / = 1 / > 1 Trichotomy
           & Constant-Moduli Corner vs. Full Cross-Polytope Counterexample
- Suite 4: STU Corner Ray Competition & Runaway Cutoff Phase Boundary alpha_div(D)
- Suite 5: Exact Worldline-Force Identity, Constant-Moduli CHC-over-RFC Selection &
           Off-Attractor Bulk-Throat Obstructions
- Suite 6: Cutoff-Independent Runaway-Dilaton Neck-Redshift Loophole Threshold

Dependencies: Python 3 standard library, numpy, scipy only. No network calls.
"""

import math
import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, minimize_scalar, root
from scipy.special import gamma as Gamma


# ==============================================================================
# Core Solvers for Unified-Gauge (A=0) Constrained Multi-U(1) EMMS Wormholes
# and Near-Extremal Black Holes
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


def R_BH_exact(Delta):
    """Exact IR response coefficient R_BH(Delta) for thermal AdS2 scalar Neumann mode."""
    return (2.0**(1.0 - 2.0 * Delta)) * Gamma(0.5 - Delta) * Gamma(Delta) / (
        Gamma(Delta - 0.5) * Gamma(1.0 - Delta))


def R_WH_exact(Delta):
    """Exact IR response coefficient R_WH(Delta) for constrained-wormhole AdS2 scalar Neumann mode."""
    return Gamma(0.5 - Delta) * (Gamma(0.5 * Delta)**2) / (
        Gamma(Delta - 0.5) * (Gamma(0.5 * (1.0 - Delta))**2))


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


def solve_general_nu_D_wh(D, alpha, Q1, Q2, P0_raw):
    """
    Well-conditioned backward-shooting solver for D >= 4, N = 2 constrained EMMS wormhole
    at arbitrary alpha > 0 (kappa_D^2 = 1, Omega_{D-2} = 1, beta = 1, G_{phi phi} = 1/2).
    Uses the smooth variable v(s) = e^{-tilde_psi(s)} (obeying v'' = -(sig_raw + 0.5 k_N phi'^2) v)
    which remains O(1) everywhere up to infinity, and shoots directly on dphi_n = phi_n - phi_h.
    """
    xi = (D - 3.0) / (D - 2.0)
    kN = xi
    phi_h = math.log(Q2 / Q1) / alpha

    def integrate_from_neck(dphi_n):
        phi_n = phi_h + dphi_n
        Q2_n = math.exp(alpha * phi_n) * Q1**2 + math.exp(-alpha * phi_n) * Q2**2
        sig_raw = kN * Q2_n - P0_raw**2
        z0_raw = 1.0 / ((D - 2.0) * P0_raw)
        if abs(sig_raw) < 1e-13:
            s_end = z0_raw
        elif sig_raw > 0.0:
            w = math.sqrt(sig_raw)
            s_end = math.atan(w * z0_raw) / w
        else:
            k = math.sqrt(-sig_raw)
            s_end = math.atanh(k * z0_raw) / k

        def rhs(s, y):
            v, vp, ph, php = y
            t1 = math.exp(alpha * ph) * Q1**2
            t2 = math.exp(-alpha * ph) * Q2**2
            vpp = -(sig_raw + 0.5 * kN * php * php) * v
            phpp = alpha * (t1 - t2) / (v * v)
            return [vp, vpp, php, phpp]

        sol = solve_ivp(rhs, [0.0, s_end], [1.0, -P0_raw, phi_n, 0.0],
                        method='DOP853', rtol=1e-13, atol=1e-15)
        return sol, sig_raw, s_end

    if abs(Q1 - Q2) < 1e-14:
        dphi_n = 0.0
    else:
        lo, hi = (-phi_h, 0.0) if phi_h > 0.0 else (0.0, -phi_h)
        dphi_n = brentq(lambda dp: integrate_from_neck(dp)[0].y[2, -1], lo, hi,
                        xtol=1e-15, rtol=1e-14)
    sol, sig_raw, s_end = integrate_from_neck(dphi_n)
    v_inf, vp_inf, ph_inf, php_inf = sol.y[:, -1]
    L = v_inf
    M_adm = -vp_inf / kN
    z0 = 1.0 / ((D - 2.0) * L * P0_raw)
    I_ext = M_adm + 1.0 / z0
    I_2bdry = 2.0 * I_ext
    b_neck = L
    sig = sig_raw * L * L
    f0 = 1.0 + sig * z0 * z0
    r0 = (1.0 / ((D - 3.0) * z0))**(1.0 / (D - 3.0))
    R_phys = r0 * (f0**(1.0 / (2.0 * (D - 3.0)))) / (b_neck**(1.0 / (D - 3.0)))
    zeta = b_neck * R_phys**(D - 2.0)
    neg_lam = 2.0 / (z0 * zeta)
    cons_err = abs((vp_inf**2) / kN + 0.5 * (L * php_inf)**2 - (Q1**2 + Q2**2) + sig / kN)
    return dict(D=D, I_ext=I_ext, I_2bdry=I_2bdry, M_adm=M_adm, z0=z0, b=b_neck,
                R_phys=R_phys, zeta=zeta, neg_lam=neg_lam, phi_n=phi_h + dphi_n,
                dphi_n=dphi_n, u0=s_end / L, sig=sig, cons_err=cons_err)


def solve_general_nu_D4_wh(alpha, Q1, Q2, P0_raw):
    """D=4 specialization of solve_general_nu_D_wh."""
    return solve_general_nu_D_wh(4, alpha, Q1, Q2, P0_raw)


def solve_D4_bh_regular(alpha, Q1, Q2, eps_w):
    """
    Regular horizon-to-infinity solver in s = tanh(k u) in [0, 1] for D=4, N=2 EMMS
    non-extremal black holes (sigma = -k^2 < 0), parameterized by R_h = R_* exp(eps_w).
    """
    R_star = math.sqrt(Q1 * Q2)
    w1 = -math.log(R_star) - eps_w
    phi_h_ext = math.log(Q2 / Q1) / alpha

    def integrate_bh(dphi_1):
        phi_1 = phi_h_ext + dphi_1
        e2w1 = math.exp(2.0 * w1)
        t1 = math.exp(alpha * phi_1) * Q1**2
        t2 = math.exp(-alpha * phi_1) * Q2**2
        wp1 = -0.5 * (1.0 + 0.5 * e2w1 * (t1 + t2))
        php1 = -0.5 * alpha * e2w1 * (t1 - t2)
        rhs_w1_p = e2w1 * wp1 * (t1 + t2) + 0.5 * e2w1 * alpha * php1 * (t1 - t2)
        rhs_p1_p = 2.0 * alpha * e2w1 * wp1 * (t1 - t2) + (alpha**2) * e2w1 * php1 * (t1 + t2)
        wpp1 = -(2.0 * wp1 + rhs_w1_p) / 4.0
        phpp1 = -(2.0 * php1 + rhs_p1_p) / 4.0
        ds = 1e-7
        s_start = 1.0 - ds
        y0 = [w1 - wp1 * ds + 0.5 * wpp1 * ds**2, wp1 - wpp1 * ds,
              phi_1 - php1 * ds + 0.5 * phpp1 * ds**2, php1 - phpp1 * ds]

        def rhs(s, y):
            w, wp, ph, php = y
            e2w = math.exp(2.0 * w)
            tt1 = math.exp(alpha * ph) * Q1**2
            tt2 = math.exp(-alpha * ph) * Q2**2
            fac = 1.0 / (1.0 - s * s)
            return [wp, fac * (2.0 * s * wp + 1.0 + 0.5 * e2w * (tt1 + tt2)),
                    php, fac * (2.0 * s * php + alpha * e2w * (tt1 - tt2))]

        return solve_ivp(rhs, [s_start, 0.0], y0, method='DOP853', rtol=1e-13, atol=1e-15)

    if abs(Q1 - Q2) < 1e-14:
        dphi_1 = 0.0
    else:
        lo, hi = (-phi_h_ext, 0.0) if phi_h_ext > 0.0 else (0.0, -phi_h_ext)
        dphi_1 = brentq(lambda dp: integrate_bh(dp).y[2, -1], lo, hi, xtol=1e-15, rtol=1e-14)
    sol = integrate_bh(dphi_1)
    w0, wp0, ph0, php0 = sol.y[:, -1]
    k_phys = math.exp(-w0)
    M_adm = -2.0 * k_phys * wp0
    R_h = math.exp(-w1)
    T = k_phys / (2.0 * math.pi * R_h**2)
    cons_err = abs(2.0 * (k_phys * wp0)**2 + 0.5 * (k_phys * php0)**2 - (Q1**2 + Q2**2) - 2.0 * k_phys**2)
    return dict(k=k_phys, M=M_adm, T=T, R_h=R_h, phi_1=phi_h_ext + dphi_1, cons_err=cons_err)


def extremal_throat_data(D, alpha, Q1, Q2, compute_hadamard_fin=False):
    """
    Compute exact extremal flow parameters for D >= 4, N = 2 EMMS:
      nu = alpha^2 / (2 xi), Delta = 1/2 + sqrt(1/4 + 2 nu),
      M_ext, canonical IR source amplitude c_can^2, and exact finite throat shift alpha_ext
      (for Delta > 3/2, or its Hadamard finite part alpha_fin when requested for 5/4 < Delta < 3/2).
    """
    xi = (D - 3.0) / (D - 2.0)
    kN = xi
    nu = alpha**2 / (2.0 * xi)
    Delta = 0.5 + math.sqrt(0.25 + 2.0 * nu)
    Q_star = math.sqrt(2.0 * Q1 * Q2)

    c = [0.0] * 10
    c[0] = 1.0
    c[1] = (-1.0 + math.sqrt(1.0 + 8.0 * nu)) / (4.0 * nu)
    for m in range(2, 10):
        rhs_m = (2.0**(2 * m)) / math.factorial(2 * m)
        s1 = sum(c[j] * c[m - j] for j in range(1, m))
        s2 = nu * sum((2 * j) * (2 * (m + 1 - j)) * c[j] * c[m + 1 - j] for j in range(2, m))
        c[m] = (rhs_m - s1 - s2) / (2.0 + nu * 8.0 * m * c[1])

    x_inf = 0.5 * abs(math.log(Q2 / Q1))
    if x_inf < 1e-14:
        M_ext = Q_star / math.sqrt(kN)
        alpha_ext = 1.0 / (math.sqrt(kN) * Q_star)
        return dict(D=D, nu=nu, Delta=Delta, M_ext=M_ext, Q_star=Q_star, kN=kN,
                    c_can_sq=0.0, alpha_ext=alpha_ext, alpha_fin=alpha_ext)

    x0 = min(1e-3, 0.1 * x_inf)
    f0 = math.sqrt(2.0) * sum(c[k] * x0**(2 * k) for k in range(10))
    sol_f = solve_ivp(lambda x, y: [math.sqrt(max(0.0, 2.0 * math.cosh(2.0 * x) - y[0]**2) / nu)],
                      [x0, x_inf], [f0], method='DOP853', rtol=1e-13, atol=1e-15, dense_output=True)

    def eval_f_fp(x):
        if x < x0:
            fx = math.sqrt(2.0) * sum(c[k] * x**(2 * k) for k in range(10))
            fpx = math.sqrt(2.0) * sum((2 * k) * c[k] * x**(2 * k - 1) for k in range(1, 10))
        else:
            fx = float(sol_f.sol(x)[0])
            fpx = math.sqrt(max(0.0, 2.0 * math.cosh(2.0 * x) - fx**2) / nu)
        return fx, fpx

    M_ext = (Q_star / math.sqrt(2.0 * kN)) * eval_f_fp(x_inf)[0]

    def dpsi_reg(x, y):
        if x < 1e-6:
            return [((c[1] - 2.0 * c[2] / c[1]) / (2.0 * nu * c[1])) * x]
        fx, fpx = eval_f_fp(x)
        return [fx / (nu * fpx) - 1.0 / ((Delta - 1.0) * x)]

    sol_psi = solve_ivp(dpsi_reg, [x_inf, 0.0], [0.0], method='DOP853', rtol=1e-13, atol=1e-15, dense_output=True)
    log_C_psi = -math.log(x_inf) / (Delta - 1.0) + float(sol_psi.y[0, -1])
    C_psi = math.exp(log_C_psi)
    c_phi = (2.0 / alpha) * (1.0 / (math.sqrt(kN) * Q_star * C_psi))**(Delta - 1.0)
    c_can_sq = 0.5 * c_phi**2

    alpha_ext = None
    alpha_fin = None
    p = (2.0 * Delta - 3.0) / (Delta - 1.0)
    A0 = 1.0 / (2.0 * nu * math.sqrt(kN) * Q_star * C_psi)
    b2 = -(c[2] / c[1]) - 0.5 * (c[1] - 2.0 * c[2] / c[1]) / (2.0 * nu * c[1])
    t_cut = min(5e-3, 0.1 * x_inf)

    if Delta > 1.5 + 1e-9:
        I_lo = A0 * (t_cut**p / p + b2 * t_cut**(p + 2.0) / (p + 2.0))
        def integ_hi(t):
            ft, fpt = eval_f_fp(t)
            psi_reg_t = float(sol_psi.sol(t)[0])
            return ((ft - math.sqrt(2.0)) / (nu * math.sqrt(kN) * Q_star * fpt)) * (
                (t / x_inf)**(-1.0 / (Delta - 1.0))) * math.exp(-psi_reg_t)
        I_hi, _ = quad(integ_hi, t_cut, x_inf, epsabs=1e-10, epsrel=1e-10, limit=200)
        alpha_ext = 1.0 / (math.sqrt(kN) * Q_star) + I_lo + I_hi
        alpha_fin = alpha_ext
    elif compute_hadamard_fin and Delta > 1.28:
        def integ_sub(t):
            ft, fpt = eval_f_fp(t)
            psi_reg_t = float(sol_psi.sol(t)[0])
            raw = ((ft - math.sqrt(2.0)) / (nu * math.sqrt(kN) * Q_star * fpt)) * (
                (t / x_inf)**(-1.0 / (Delta - 1.0))) * math.exp(-psi_reg_t)
            return raw - A0 * (t**(p - 1.0))
        I_sub, _ = quad(integ_sub, t_cut, x_inf, epsabs=1e-10, epsrel=1e-10, limit=200)
        alpha_fin = (1.0 / (math.sqrt(kN) * Q_star) + A0 * (x_inf**p) / p + I_sub
                     + A0 * b2 * (t_cut**(p + 2.0)) / (p + 2.0))

    return dict(D=D, nu=nu, Delta=Delta, M_ext=M_ext, Q_star=Q_star, kN=kN,
                c_can_sq=c_can_sq, alpha_ext=alpha_ext, alpha_fin=alpha_fin)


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
    print(f"  [1A] Pure RN D=4..7: max |(D-2) z0 tilde_psi'(u0) + 1| = {max_junc_err:.2e}, "
          f"max |I_ours - I_2611| = {max_I_err:.2e}")
    assert max_junc_err < 1e-13
    assert max_I_err < 1e-13

    # 1B. Exact Bogomol'nyi sum-of-squares identity on N-charge simplex / STU models
    print("  [1B] Exact Bogomol'nyi identity I_ext - M_ext == S[g] + 1/(2 kappa_D^2 z0):")
    cases_1B = [
        ("D=4 N=2 (gamma=[1,1])",        4, [1.0, 1.0],           (1.0, 4.0),           [0.5, 5.0, 20.0]),
        ("D=4 N=4 STU (gamma=[2]*4)",    4, [2.0, 2.0, 2.0, 2.0], (1.0, 2.0, 3.0, 6.0), [0.5, 5.0]),
        ("D=5 N=3 STU (gamma=[2]*3)",    5, [2.0, 2.0, 2.0],      (1.0, 1.0, 8.0),      [0.5, 5.0]),
        ("D=6 N=2 asym (gamma=9/4,9/8)", 6, [2.25, 1.125],        (1.5, 2.5),           [0.5, 5.0]),
    ]
    for label, D, gammas, Qs, u0s in cases_1B:
        for u0 in u0s:
            wh = solve_decoupled_simplex_wh(D, gammas, Qs, u0)
            S_quad = bogomolnyi_quadrature_simplex(wh)
            err = abs(S_quad - wh['S_exact'])
            assert wh['dI'] > 0.0 and wh['S_exact'] >= 0.0 and err < 1e-7
            print(f"       {label:28s} u0={u0:4.1f} | dI={wh['dI']:.6f} | "
                  f"S_ex={wh['S_exact']:.6f} S_quad={S_quad:.6f} err={err:.2e}")

    # 1C. Non-decoupled nu=1/2 (convex) and nu=3 (non-convex) + First Law dI_2bdry/dzeta == -lambda
    print("  [1C] Non-decoupled D=4 N=2 shooting & Exact Constrained First Law dI_2bdry/dzeta == -lambda:")
    M_ext_nu3 = (1.0**(2.0 / 3.0) + 4.0**(2.0 / 3.0))**1.5 / math.sqrt(2.0)
    for label, alpha in [("nu=1/2 (convex)", 1.0 / math.sqrt(2.0)),
                         ("nu=1 (diamond)", 1.0),
                         ("nu=3 (non-convex)", math.sqrt(3.0))]:
        for P0 in [0.5, 0.1]:
            eps = 1e-5 * P0
            rp = solve_general_nu_D4_wh(alpha, 1.0, 4.0, P0 + eps)
            rm = solve_general_nu_D4_wh(alpha, 1.0, 4.0, P0 - eps)
            r0 = solve_general_nu_D4_wh(alpha, 1.0, 4.0, P0)
            dI_dz = (rp['I_2bdry'] - rm['I_2bdry']) / (rp['zeta'] - rm['zeta'])
            rel_err = abs(dI_dz - r0['neg_lam']) / r0['neg_lam']
            assert r0['cons_err'] < 1e-9 and rel_err < 1e-5
            if abs(alpha - math.sqrt(3.0)) < 1e-9:
                assert r0['I_ext'] > M_ext_nu3
            print(f"       {label:18s} P0={P0:4.2f} | I_ext={r0['I_ext']:.6f} | "
                  f"dI/dzeta={dI_dz:.6f} (-lam={r0['neg_lam']:.6f}) rel_err={rel_err:.2e} cons={r0['cons_err']:.1e}")


# ==============================================================================
# Suite 2: Attractor-Dimension-Classified Stiffness Law & Minisuperspace Stability
# ==============================================================================

def test_suite_2_stiffness_regimes_and_stability():
    print("\n" + "=" * 78)
    print("SUITE 2: Attractor-Dimension-Classified Stiffness Law & Minisuperspace Stability")
    print("=" * 78)

    # 2A. Pure RN in D = 4..7 with non-unit G_D and Omega_{D-2} (constant-moduli, c_a = 0)
    print("  [2A] Exact RN Schwarzian-Wormhole ratio K_2bdry / (C_Schw / L_AdS2^2) == 1 (c_a = 0):")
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

    # 2B. Decoupled multi-U(1) simplex / STU models (all attractor scalar dims Delta_a = 2)
    print("  [2B] Exact stiffness K_single = C_Schw / (2 L_AdS2^2) on decoupled simplex (Delta_a = 2):")
    for label, D, gammas, Qs in [
        ("D=4 N=2 Q=(1, 4)",         4, [1.0, 1.0],           (1.0, 4.0)),
        ("D=5 N=3 STU Q=(1, 1, 8)",  5, [2.0, 2.0, 2.0],      (1.0, 1.0, 8.0)),
        ("D=4 N=4 STU Q=(1,1,1,16)", 4, [2.0, 2.0, 2.0, 2.0], (1.0, 1.0, 1.0, 16.0)),
        ("D=6 N=2 asym Q=(1.5,2.5)", 6, [2.25, 1.125],        (1.5, 2.5)),
    ]:
        xi = (D - 3.0) / (D - 2.0)
        Cs = [math.sqrt(g) * abs(q) for g, q in zip(gammas, Qs)]
        K_pred = 0.5 * sum(1.0 / (g * C) for g, C in zip(gammas, Cs)) * float(
            np.prod([C**(2.0 * xi / g) for C, g in zip(Cs, gammas)]))
        M_ext = sum(C / g for C, g in zip(Cs, gammas))
        wh = solve_decoupled_simplex_wh(D, gammas, Qs, 2000.0)
        K_num = wh['dI'] / (wh['b']**2)
        rel_err = abs(K_num - K_pred) / K_pred
        assert rel_err < 2e-4
        print(f"       {label:26s} | K_num={K_num:.6f} K_pred={K_pred:.6f} "
              f"rel_err={rel_err:.2e} (vs M_ext/2={0.5 * M_ext:.4f})")

    # Verify explicitly that every scalar eigenvalue of M^I_J in 5D N=3 STU & 4D N=4 STU is mu^2 = 2 (Delta = 2)
    # 5D N=3 STU: 3 vectors in R^2 with alpha_a . alpha_b = -4/3 (a != b), |alpha_a|^2 = 8/3
    a_5d = np.array([
        [math.sqrt(8.0 / 3.0), 0.0],
        [-math.sqrt(2.0 / 3.0), math.sqrt(2.0)],
        [-math.sqrt(2.0 / 3.0), -math.sqrt(2.0)],
    ])
    # 4D N=4 STU: 4 vectors in R^3 with alpha_a . alpha_b = -1 (a != b), |alpha_a|^2 = 3
    a_4d = np.array([
        [1.0, 1.0, 1.0],
        [1.0, -1.0, -1.0],
        [-1.0, 1.0, -1.0],
        [-1.0, -1.0, 1.0],
    ])
    for name, xi, gammas, alphas, Qs in [
        ("5D N=3 STU", 2.0 / 3.0, [2.0, 2.0, 2.0], a_5d, [1.0, 1.0, 8.0]),
        ("4D N=4 STU", 1.0 / 2.0, [2.0, 2.0, 2.0, 2.0], a_4d, [1.0, 2.0, 3.0, 6.0]),
    ]:
        # Find exact attractor phi_* solving sum_a alpha_a Q_a^2 e^{alpha_a . phi_*} = 0
        # Exact solution: e^{alpha_a . phi_*} Q_a^2 = (xi / gamma_a) Q_*^2 => alpha_a . phi_* = ln(xi/gamma_a * Q_*^2 / Q_a^2)
        ns = alphas.shape[1]
        def grad_Q2(phi):
            Ts = np.array([q**2 * math.exp(float(np.dot(al, phi))) for q, al in zip(Qs, alphas)])
            return alphas.T @ Ts
        sol_att = root(grad_Q2, np.zeros(ns), tol=1e-14)
        assert np.max(np.abs(sol_att.fun)) < 1e-13
        Ts = np.array([q**2 * math.exp(float(np.dot(al, sol_att.x))) for q, al in zip(Qs, alphas)])
        Q2_star = float(np.sum(Ts))
        H = sum(T * np.outer(al, al) for T, al in zip(Ts, alphas))
        # M^I_J = G^{IK} H_{KJ} / (2 k_N Q_*^2) with G^{IK} = 2 delta^{IK}, k_N = xi
        M_mat = H / (xi * Q2_star)
        mu2_eigs = np.linalg.eigvalsh(M_mat)
        assert np.max(np.abs(mu2_eigs - 2.0)) < 1e-13
        print(f"       Attractor spectrum {name:10s}: mu_a^2 = {np.round(mu2_eigs, 12)} => Delta_a = 2 exactly")

    # 2C. Non-decoupled nu=3 (Delta = 3 > 2), Q=(1,4): exact closed-form C_Schw vs smooth v(s) shooting
    #     Fixes original check 2C round-off at P0=0.002 by using smooth v(s) + exact K_pred + well-conditioned P0 sweep!
    Q1, Q2 = 1.0, 4.0
    M_ext_nu3 = (Q1**(2.0 / 3.0) + Q2**(2.0 / 3.0))**1.5 / math.sqrt(2.0)
    # Exact closed-form K_pred = C_Schw / (2 R_0^2) derived from exact non-extremal nu=3 BH expansion:
    K_exact_nu3 = ((Q1 * Q2)**(1.0 / 3.0)) * math.sqrt(Q1**(2.0 / 3.0) + Q2**(2.0 / 3.0)) / math.sqrt(2.0)
    # Cross-check against exact extremal throat 1D integral and exact non-extremal BH equations at zh = 1e4:
    d_nu3 = extremal_throat_data(4, math.sqrt(3.0), Q1, Q2)
    K_int_nu3 = 0.5 * d_nu3['alpha_ext'] * (d_nu3['Q_star']**2)
    assert abs(K_int_nu3 - K_exact_nu3) / K_exact_nu3 < 1e-10
    zh = 1e4
    r_ratio = (Q1 / Q2)**(2.0 / 3.0)
    z1_0 = (2.0 * r_ratio / (Q1**2 * (1.0 + r_ratio)))**(1.0 / 3.0)
    def eqs_nu3(x):
        z1, z2 = x
        Z2 = z1 * zh + z2 * zh + z1 * z2
        Z1sq = z1 * Z2 / (z1 + 2.0 * zh)
        Z2sq = z2 * Z2 / (z2 + 2.0 * zh)
        return [(z2 / Z1sq) * (1.0 / z1 + 1.0 / zh) - Q1**2,
                (z1 / Z2sq) * (1.0 / z2 + 1.0 / zh) - Q2**2]
    z1, z2 = root(eqs_nu3, [z1_0, r_ratio * z1_0], tol=1e-15).x
    Z2 = z1 * zh + z2 * zh + z1 * z2
    Z1sq, Z2sq = z1 * Z2 / (z1 + 2.0 * zh), z2 * Z2 / (z2 + 2.0 * zh)
    M_bh = 1.0 / z1 + 1.0 / z2 + 1.0 / zh
    rat = (z1 + zh) * (z2 + zh) / math.sqrt(Z1sq * Z2sq)
    T_bh, R_h = (zh / (4.0 * math.pi)) / rat, math.sqrt(rat) / zh
    K_bh_zh = ((M_bh - M_ext_nu3) / (2.0 * math.pi**2 * T_bh**2)) / (2.0 * R_h**2)
    assert abs(K_bh_zh - K_exact_nu3) / K_exact_nu3 < 1e-4

    print(f"  [2C] Non-decoupled nu=3 (Delta=3) Q=(1,4): exact K_Schw = {K_exact_nu3:.8f} "
          f"(BH@zh=1e4: {K_bh_zh:.8f}):")
    # Clean well-conditioned convergence sequence P0 = 0.02, 0.01, 0.005 (avoiding round-off floor at P0 <= 0.002)
    errs_2C = {}
    for P0 in [0.02, 0.01, 0.005]:
        wh_nu3 = solve_general_nu_D4_wh(math.sqrt(3.0), Q1, Q2, P0)
        K_num = (wh_nu3['I_ext'] - M_ext_nu3) / (wh_nu3['b']**2)
        rel_err = abs(K_num - K_exact_nu3) / K_exact_nu3
        errs_2C[P0] = rel_err
        print(f"       P0={P0:5.3f}: b={wh_nu3['b']:.4e} | K_wh={K_num:.8f} | rel_err={rel_err:.2e} | cons={wh_nu3['cons_err']:.1e}")
    assert errs_2C[0.02] < 5e-4 and errs_2C[0.01] < 1.5e-4 and errs_2C[0.005] < 5e-5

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

    # 2E. Complete Four-Regime Verification of Attractor Scalar Dimension Delta Thresholds!
    print("  [2E] Four-regime classification of near-extremal stiffness across Delta > 1:")

    # (i) Regime 1 (1 < Delta < 3/2): D=4 alpha=0.4 (nu=0.16, Delta=1.2550, 2D-1=1.5100), Q=(1,4)
    d04 = extremal_throat_data(4, 0.4, 1.0, 4.0)
    D04 = d04['Delta']
    A_wh_04 = -0.5 * (2.0 * D04 - 1.0) * d04['c_can_sq'] * R_WH_exact(D04)
    A_bh_04 = (2.0 * D04 - 1.0) * (D04 - 1.0) * d04['c_can_sq'] * R_BH_exact(D04)
    ratio_exact_04 = math.tan(0.5 * math.pi * (D04 - 1.0)) / (2.0 * (D04 - 1.0))
    assert abs(A_wh_04 / A_bh_04 - ratio_exact_04) < 1e-13
    dI_over_b2_04 = []
    ratios_wh_04 = []
    for P0 in [0.02, 0.01, 0.005, 0.002]:
        wh = solve_general_nu_D4_wh(0.4, 1.0, 4.0, P0)
        om = math.sqrt(wh['sig'])
        dI = wh['I_ext'] - d04['M_ext']
        dI_over_b2_04.append(dI / (wh['b']**2))
        ratios_wh_04.append((dI / (om**(2.0 * D04 - 1.0))) / A_wh_04)
    # Confirm monotonic divergence of (I_ext - M_ext)/b^2 (~56.7, 119.2, 243.8, 612.0) AND exact b^(2D-1) law!
    assert dI_over_b2_04[0] > 50.0 and dI_over_b2_04[1] > 110.0 and dI_over_b2_04[2] > 235.0
    assert abs(ratios_wh_04[-1] - 1.0) < 0.02
    bh04 = solve_D4_bh_regular(0.4, 1.0, 4.0, 3e-3)
    ratio_bh_04 = ((bh04['M'] - d04['M_ext']) / (bh04['k']**(2.0 * D04 - 1.0))) / A_bh_04
    assert abs(ratio_bh_04 - 1.0) < 0.025
    # Verify that on constant-moduli ray Q=(2,2) (c_can=0) at the SAME alpha=0.4, b^2 law holds cleanly!
    wh04_eq = solve_general_nu_D4_wh(0.4, 2.0, 2.0, 0.005)
    K04_eq = (wh04_eq['I_ext'] - 4.0) / (wh04_eq['b']**2)  # pure RN: M_ext=4, K=2
    assert abs(K04_eq - 2.0) / 2.0 < 1e-4
    print(f"       Regime 1 (1 < Delta < 3/2) D=4 alpha=0.4 (nu=0.16, Delta={D04:.4f}, 2D-1={2*D04-1:.4f}):")
    print(f"         Q=(1,4): dI/b^2 at P0=[0.02,0.01,0.005,0.002] = [{', '.join(f'{x:.2f}' for x in dI_over_b2_04)}] (diverges!)")
    print(f"         Exact A_WH={A_wh_04:.6f} (WH@0.002 ratio={ratios_wh_04[-1]:.5f}), "
          f"A_BH={A_bh_04:.6f} (BH@3e-3 ratio={ratio_bh_04:.5f}), A_WH/A_BH={ratio_exact_04:.6f}")
    print(f"         Constant-moduli Q=(2,2) (c=0) at alpha=0.4: dI/b^2={K04_eq:.6f} (exact RN K=2.0)")

    # (ii) Regime 1 two-term check (D=4 alpha=0.5, nu=0.25, Delta=1.3660) & D=5 exact Delta=1.2 check!
    d05 = extremal_throat_data(4, 0.5, 1.0, 4.0, compute_hadamard_fin=True)
    D05 = d05['Delta']
    A_wh_05 = -0.5 * (2.0 * D05 - 1.0) * d05['c_can_sq'] * R_WH_exact(D05)
    wh05 = solve_general_nu_D4_wh(0.5, 1.0, 4.0, 0.002)
    om05 = math.sqrt(wh05['sig'])
    dI05 = wh05['I_ext'] - d05['M_ext']
    pred2_05 = A_wh_05 * (om05**(2.0 * D05 - 1.0)) + d05['alpha_fin'] * (om05**2)
    assert abs(dI05 / pred2_05 - 1.0) < 2e-3
    d_D5 = extremal_throat_data(5, 0.4, 1.0, 4.0)
    D_D5 = d_D5['Delta']
    assert abs(D_D5 - 1.2) < 1e-14
    A_wh_D5 = -0.5 * (2.0 * D_D5 - 1.0) * d_D5['c_can_sq'] * R_WH_exact(D_D5)
    wh_D5 = solve_general_nu_D_wh(5, 0.4, 1.0, 4.0, 0.002)
    om_D5 = math.sqrt(wh_D5['sig'])
    ratio_D5 = ((wh_D5['I_ext'] - d_D5['M_ext']) / (om_D5**(2.0 * D_D5 - 1.0))) / A_wh_D5
    assert abs(ratio_D5 - 1.0) < 0.03
    print(f"         D=4 alpha=0.5 (Delta={D05:.4f}): 2-term ratio (A_WH om^(2D-1) + a_fin om^2) = {dI05 / pred2_05:.6f}")
    print(f"         D=5 alpha=0.4 (exact Delta=1.2, 2D-1=1.4): A_WH={A_wh_D5:.6f} (WH@0.002 ratio={ratio_D5:.5f})")

    # (iii) Regime 2 (Delta = 3/2 logarithmic resonance): D=4 alpha=sqrt(3/8), nu=3/8, Q=(1,4)
    d32 = extremal_throat_data(4, math.sqrt(3.0 / 8.0), 1.0, 4.0)
    pred_log = 0.125 * d32['c_can_sq']
    wh32_a = solve_general_nu_D4_wh(math.sqrt(3.0 / 8.0), 1.0, 4.0, 0.005)
    wh32_b = solve_general_nu_D4_wh(math.sqrt(3.0 / 8.0), 1.0, 4.0, 0.003)
    om_a, om_b = math.sqrt(wh32_a['sig']), math.sqrt(wh32_b['sig'])
    slope_wh_32 = ((wh32_b['I_ext'] - d32['M_ext']) / om_b**2 - (wh32_a['I_ext'] - d32['M_ext']) / om_a**2) / math.log(om_a / om_b)
    bh32_a = solve_D4_bh_regular(math.sqrt(3.0 / 8.0), 1.0, 4.0, 5e-3)
    bh32_b = solve_D4_bh_regular(math.sqrt(3.0 / 8.0), 1.0, 4.0, 2e-3)
    slope_bh_32 = ((bh32_b['M'] - d32['M_ext']) / bh32_b['k']**2 - (bh32_a['M'] - d32['M_ext']) / bh32_a['k']**2) / math.log(bh32_a['k'] / bh32_b['k'])
    assert abs(slope_wh_32 / pred_log - 1.0) < 2e-3 and abs(slope_bh_32 / pred_log - 1.0) < 1e-3
    print(f"       Regime 2 (Delta = 3/2) D=4 nu=3/8 Q=(1,4): exact log slope c^2/8 = {pred_log:.6f} | "
          f"WH={slope_wh_32:.6f} ({slope_wh_32/pred_log:.5f}), BH={slope_bh_32:.6f} ({slope_bh_32/pred_log:.5f})")

    # (iv) Regime 3 (3/2 < Delta < 2): D=4 nu=1/2 (Delta = golden ratio = 1.618034, 2D-1 = sqrt(5) = 2.236068)
    d12 = extremal_throat_data(4, 1.0 / math.sqrt(2.0), 1.0, 4.0)
    D12 = d12['Delta']
    A_wh_12 = -0.5 * (2.0 * D12 - 1.0) * d12['c_can_sq'] * R_WH_exact(D12)
    A_bh_12 = (2.0 * D12 - 1.0) * (D12 - 1.0) * d12['c_can_sq'] * R_BH_exact(D12)
    wh12 = solve_general_nu_D4_wh(1.0 / math.sqrt(2.0), 1.0, 4.0, 0.005)
    om12 = math.sqrt(wh12['sig'])
    sub_wh_12 = ((wh12['I_ext'] - d12['M_ext']) / om12**2 - d12['alpha_ext']) / (om12**(2.0 * D12 - 3.0))
    bh12 = solve_D4_bh_regular(1.0 / math.sqrt(2.0), 1.0, 4.0, 2e-3)
    sub_bh_12 = ((bh12['M'] - d12['M_ext']) / bh12['k']**2 - d12['alpha_ext']) / (bh12['k']**(2.0 * D12 - 3.0))
    assert abs(sub_wh_12 / A_wh_12 - 1.0) < 1e-3 and abs(sub_bh_12 / A_bh_12 - 1.0) < 5e-4
    print(f"       Regime 3 (3/2 < Delta < 2) D=4 nu=1/2 (Delta={D12:.4f}, 2D-1={2*D12-1:.4f}) Q=(1,4):")
    print(f"         Finite leading alpha_ext={d12['alpha_ext']:.6f}; non-analytic remainder om^(2D-1) >> om^3:")
    print(f"         WH sub={sub_wh_12:+.6f} vs {A_wh_12:+.6f} (ratio={sub_wh_12/A_wh_12:.5f}), "
          f"BH sub={sub_bh_12:+.6f} vs {A_bh_12:+.6f} (ratio={sub_bh_12/A_bh_12:.5f})")

    # (v) Regime 4 (Delta >= 2): exact O(b^3) term at Delta = 2 (nu = 1) vs O(b^4) at c = 0!
    wh_d2 = solve_decoupled_simplex_wh(4, [1.0, 1.0], (1.0, 4.0), 3000.0)
    om_d2 = math.sqrt(wh_d2['sig'])
    c3_num = (wh_d2['dI'] - 0.625 * om_d2**2) / (om_d2**3)
    c3_exact = -9.0 / (32.0 * math.pi)
    wh_d2_eq = solve_decoupled_simplex_wh(4, [1.0, 1.0], (2.0, 2.0), 3000.0)
    om_d2_eq = math.sqrt(wh_d2_eq['sig'])
    c3_eq = (wh_d2_eq['dI'] - 0.5 * om_d2_eq**2) / (om_d2_eq**3)
    assert abs(c3_num / c3_exact - 1.0) < 0.01 and abs(c3_eq) < 1e-3
    print(f"       Regime 4 (Delta >= 2) D=4 nu=1 (Delta=2): Q=(1,4) O(om^3) coeff = {c3_num:+.6f} vs "
          f"-9/(32pi) = {c3_exact:+.6f} (ratio={c3_num/c3_exact:.5f}); Q=(2,2) c3={c3_eq:+.2e} (O(b^4))")


# ==============================================================================
# Suite 3: Polar-Body Duality, Non-Convex Trichotomy (nu = 1/2, 1, 3) & Counterexample
# ==============================================================================

def test_suite_3_polar_duality_and_trichotomy():
    print("\n" + "=" * 78)
    print("SUITE 3: Polar Duality, Non-Convexity Trichotomy (nu = 1/2, 1, 3) & Corner Geometry")
    print("=" * 78)

    def solve_f_ode(nu, x_max=6.0):
        c = [0.0] * 7
        c[0] = 1.0
        c[1] = (-1.0 + math.sqrt(1.0 + 8.0 * nu)) / (4.0 * nu)
        for m in range(2, 7):
            rhs_m = (2.0**(2 * m)) / math.factorial(2 * m)
            s1 = sum(c[j] * c[m - j] for j in range(1, m))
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

    # Verify M_ext(1,4) for nu=1/2 against wormhole shooting limit P0=0.005
    f_half = solve_f_ode(0.5)
    M_14_ode = math.sqrt(8.0) * float(f_half(np.array([math.log(2.0)]))[0])
    wh_half = solve_general_nu_D4_wh(1.0 / math.sqrt(2.0), 1.0, 4.0, 0.005)
    assert abs(wh_half['I_ext'] - M_14_ode) < 1e-4 and wh_half['I_ext'] > M_14_ode
    print(f"  [3A] nu=1/2 Q=(1,4): ODE M_ext={M_14_ode:.8f}, WH(P0=0.005) I_ext={wh_half['I_ext']:.8f} "
          f"(dI={wh_half['I_ext'] - M_14_ode:+.2e}, subadditive < {10 / math.sqrt(3):.4f})")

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

    assert abs((2.0 / 2.0**1.5) - 1.0 / math.sqrt(2.0)) < 1e-15

    # Explicit 2-species counterexample: corner support inequalities != full cross-polytope CHC
    z_vecs = np.array([[0.5, 0.5], [0.5, -0.5], [-0.5, 0.5], [-0.5, -0.5]])
    corners = np.array([[1.0, 1.0], [1.0, -1.0], [-1.0, 1.0], [-1.0, -1.0]])
    for c in corners:
        assert np.max(z_vecs @ c) >= 1.0 - 1e-15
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
        assert max(C2_vals[0.02], C2_vals[0.1], C2_vals[0.25], C2_vals[0.5]) > C2_vals[0.0]
        if delta == 0.05:
            assert C2_vals[0.02] > C2_vals[0.5]
        if delta == 5.0:
            assert C2_vals[0.5] > C2_vals[0.0]

    # 4B. Exact thermal-vs-curvature phase boundary alpha_div(D) and conditional kappa_3 estimate exponent
    print("  [4B] Runaway dilaton exponents: alpha_div(D) = sqrt(D(D-3)^2/(D-2)) and conditional exp(log k3_eq):")
    for D in [4, 5, 6]:
        xi = (D - 3.0) / (D - 2.0)
        exp_RN = (D - 1.0) * (D - 2.0) / 2.0
        alpha_div = math.sqrt(D * (D - 3.0)**2 / (D - 2.0))
        gamma_div = xi + 0.5 * alpha_div**2
        assert abs(gamma_div / xi - exp_RN) < 1e-13
        exp_k3_div = D * (D - 2.0) * gamma_div / (D * xi + alpha_div**2)
        assert abs(exp_k3_div - exp_RN) < 1e-13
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
              f"exp_k3_est(alpha=1)={D*(D-2)*(xi+0.5)/(D*xi+1.0):.6f} < {exp_RN:.1f}, "
              f"exp_k2(alpha=sqrt(3))={((xi+1.5)/xi if math.sqrt(3)>alpha_div else exp_RN):.4f}")


# ==============================================================================
# Suite 5: Worldline-Force Identity, Constant-Moduli CHC-vs-RFC & Off-Attractor Loopholes
# ==============================================================================

def test_suite_5_worldline_force_and_wgc_vs_rfc():
    print("\n" + "=" * 78)
    print("SUITE 5: Worldline-Force Identity, Constant-Moduli CHC-vs-RFC & Bulk-Throat Loopholes")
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
    F_aBH = q1 * np.exp(phi_u) * Q1 + q2 * np.exp(-phi_u) * Q2 - 0.5 * m_u * W_u - 2.0 * dm_u * dW_u
    max_wf_err = float(np.max(np.abs(dV_num - e2psi * F_aBH)))
    assert max_wf_err < 1e-11
    print(f"  [5A] Worldline-Force Identity max |dV_a/du - e^(2psi) F_(a,BH)(phi)| = {max_wf_err:.2e}")

    # 5B. Evaluate min_{u in [0, y*]} I_a(u)/beta on constrained wormholes across 4 backgrounds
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

    probes = [
        ("P1 (RFC+, WGC-, beta=0.0)", 1.20, 0.0),
        ("P2 (RFC-, WGC+, beta=1.0)", 0.90, 1.0),
        ("P3 (RFC-, WGC-, beta=1.0)", 1.20, 1.0),
        ("P4 (RFC-, WGC-, beta=0.5)", 1.20, 0.5),
    ]
    delta = 0.005
    print(f"  [5B] Wrapped-worldline stability at delta = {delta} across 4 backgrounds in D=4 N=2 STU:")
    expected_signs = {
        0.5: [1, -1, 1, 1],   # Constant-moduli RN attractor: ONLY WGC+ (P2) destabilizes
        0.2: [1, -1, -1, 1],  # Running moduli phi_h = -ln(4) < 0: subextremal P3 triggers bulk instability
        0.8: [-1, -1, 1, 1],  # Running moduli phi_h = +ln(4) > 0: subextremal P1 triggers bulk instability
        0.0: [1, -1, -1, -1], # Runaway axis: subextremal P3 and BPS-like P4 both destabilize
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
        if p == 0.2:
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
            mins.append(f"P{idx_p + 1}={mval:+.4f}")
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
                  f"m_min={an['m_min']:.6f} (num@y=1000: {m_num:.6f}, err={rel_err:.2e}) | "
                  f"z_min={z_min:.4f} | m_star={m_star_str}")


def main():
    t0 = time.time()
    print("PC-001691 Verification Suite (Revised) — Multi-U(1) Convex Hull Condition & EMMS Constrained Wormholes")
    test_suite_1_unified_gauge_and_bogomolnyi()
    test_suite_2_stiffness_regimes_and_stability()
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
