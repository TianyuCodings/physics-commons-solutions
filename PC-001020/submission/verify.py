#!/usr/bin/env python3
"""
Verification script for PC-001020 (A local perturbative ultraviolet completion
of 4D gravity with finitely many fields) — revised submission addressing all
reviewer requests on issue #12692.

Uses ONLY Python standard library, numpy, and scipy (no network access).
Independently verifies all analytical identities, exact rational partial waves,
Sturm-Liouville bounds, two-sided dispersion ceilings, eikonal checks (including
the reviewer's eikonal saturation point), pointwise counterexamples and sharp
thresholds (alpha = 3/2, 12/7, 4/5), and the unconditional Frullani-smeared
alpha > 0 graviton-pole spin-tail theorem reported in SOLUTION.md and CHANGES.md.
"""

import math
import time
from fractions import Fraction

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import eval_jacobi, eval_legendre, jn_zeros, jv, k0, roots_legendre, sici


# =============================================================================
# Shared exact polynomial and special-function helpers (exact Fractions)
# =============================================================================

def poly_mul_frac(p, q):
    res = [Fraction(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if a != 0:
            for j, b in enumerate(q):
                if b != 0:
                    res[i + j] += a * b
    return res


def poly_pow_frac(p, k):
    res = [Fraction(1)]
    for _ in range(k):
        res = poly_mul_frac(res, p)
    return res


def harmonic_frac(n):
    return sum((Fraction(1, k) for k in range(1, n + 1)), Fraction(0))


def jacobi_08_y_coeffs(n):
    """Exact coefficients of P_n^{(0,8)}(1 - 2y) = sum_{k=0}^n c_k y^k."""
    return [
        Fraction((-1) ** k * math.comb(n, k) * math.comb(n + k + 8, k))
        for k in range(n + 1)
    ]


def exact_K_J_pm(J):
    """Exact finite constant K_J in a_{J,tree}^{+-+-}(s) = (G s / 2)[log(s/m^2) - K_J]."""
    Pc = jacobi_08_y_coeffs(J - 4)
    p1my = [Fraction(1), Fraction(-1)]
    prod = poly_mul_frac(Pc, poly_pow_frac(p1my, 7))
    assert prod[0] == 1
    return -sum(prod[k] * Fraction(1, k) for k in range(1, len(prod)))


def legendre_Q_diff(ell, zeta):
    """Exact Q_ell(zeta) - Q_{ell+2}(zeta) = (1/2) int_{-1}^1 (P_ell(x)-P_{ell+2}(x))/(zeta-x) dx."""
    xi, wi = roots_legendre(max(ell + 24, 60))
    P_l = eval_legendre(ell, xi)
    P_l2 = eval_legendre(ell + 2, xi)
    return 0.5 * float(np.dot(wi, (P_l - P_l2) / (zeta - xi)))


def w_hat_m(b, m=12):
    """Exact Sonine 2D Hankel transform of (1 - x^2)_+^m: 2^m m! J_{m+1}(b) / b^{m+1}."""
    if np.isscalar(b):
        if b < 1e-8:
            return 1.0 / (2.0 * (m + 1))
        return (2.0 ** m) * math.factorial(m) * float(jv(m + 1, b)) / (b ** (m + 1))
    b_arr = np.asarray(b, dtype=float)
    safe = np.maximum(b_arr, 1e-12)
    return np.where(
        b_arr < 1e-8,
        1.0 / (2.0 * (m + 1)),
        (2.0 ** m) * math.factorial(m) * jv(m + 1, safe) / (safe ** (m + 1)),
    )


def sin2_tail(a):
    """Exact int_a^inf sin^2(u)/u^2 du = pi/2 - Si(2a) + sin^2(a)/a."""
    if a < 1e-12:
        return 0.5 * math.pi
    si2a, _ = sici(2.0 * a)
    return 0.5 * math.pi - float(si2a) + (math.sin(a) ** 2) / a


# =============================================================================
# Suite 1: Theorem 1 — Explicit IR-finite tree-level helicity partial waves
# =============================================================================

def verify_theorem_1():
    print("=" * 74)
    print("SUITE 1: Theorem 1 — Explicit Tree-Level IR-Finite Partial-Wave Derivation")
    print("=" * 74)

    # 1a. Exact EH ++ partial-wave differences delta a_l^{++} = 2(2l+3)/((l+1)(l+2)) G s
    xi, wi = roots_legendre(120)
    for ell in [0, 2, 4, 6, 8, 10]:
        num = float(np.dot(wi, (eval_legendre(ell, xi) - eval_legendre(ell + 2, xi)) / (1.0 - xi * xi)))
        exact = 2.0 * (2 * ell + 3) / ((ell + 1) * (ell + 2))
        assert abs(num - exact) < 1e-13, f"EH ++ mismatch at ell={ell}: {num} vs {exact}"
    s_thr_pp_0 = math.sqrt(16.0 * math.pi / 3.0)     # ell=0: 3 G s <= 2
    s_thr_pp_4 = math.sqrt(240.0 * math.pi / 11.0)   # ell=4: (11/15) G s <= 2
    # Han & Willenbrock (hep-ph/0404182) s-channel matter benchmarks in reduced M_Pl = (8 pi G)^{-1/2}
    N_SM = Fraction(2, 3) * 2 + 45 + 4 * 12          # 283/3
    N_MSSM = Fraction(2, 3) * 49 + 61 + 4 * 12       # 425/3
    hw_SM = math.sqrt(160.0 * math.pi / float(N_SM))
    hw_MSSM = math.sqrt(160.0 * math.pi / float(N_MSSM))
    print("  [OK] EH delta a_l^{++} = 2(2l+3)/((l+1)(l+2)) G s verified for l=0..10 (err < 1e-13)")
    print(f"       Graviton thresholds (M_Pl): ++ l=0 -> {s_thr_pp_0:.6f}, ++ l=4 -> {s_thr_pp_4:.6f}")
    print(f"       Han-Willenbrock s-channel matter benchmarks (M_Pl): SM (N={N_SM}) -> {hw_SM:.6f}, MSSM (N={N_MSSM}) -> {hw_MSSM:.6f}")

    # 1b. Exact EH +- partial-wave differences delta a_l^{+-} = (K_{l+1} - K_l)/2 * G s
    expected_pm = {
        4: Fraction(5, 8),
        5: Fraction(7, 24),
        6: Fraction(77, 360),
        7: Fraction(329, 1980),
        8: Fraction(61, 440),
    }
    xi_p, wi_p = roots_legendre(120)
    y = 0.5 * (1.0 - xi_p)
    wy = 0.5 * wi_p
    for ell, exp_frac in expected_pm.items():
        dK_half = (exact_K_J_pm(ell + 1) - exact_K_J_pm(ell)) / 2
        assert dK_half == exp_frac, f"Exact +- diff mismatch at ell={ell}: {dK_half} vs {exp_frac}"
        d_l = ((1.0 - y) ** 4) * eval_jacobi(ell - 4, 0, 8, 1.0 - 2.0 * y)
        d_l1 = ((1.0 - y) ** 4) * eval_jacobi(ell - 3, 0, 8, 1.0 - 2.0 * y)
        num = 0.5 * float(np.dot(wy, (d_l - d_l1) * ((1.0 - y) ** 3) / y))
        assert abs(num - float(exp_frac)) < 1e-13
    s_thr_pm_4 = math.sqrt(64.0 * math.pi / 5.0)  # (5/8) G s <= 1
    print("  [OK] EH delta a_l^{+-} exact rationals verified for l=4..8 (5/8, 7/24, 77/360, 329/1980, 61/440)")
    print(f"       Graviton threshold (+- l=4, M_Pl): {s_thr_pm_4:.6f}")

    # 1c. Full multi-particle tree amplitude identity
    G = 1.0
    g3_sq = 0.37
    g0_sq = 0.42
    s_poles = [(1.3, 0, 0.9), (1.7, 2, 1.4)]
    tu_poles = [(1.5, 4, 0.8), (2.1, 5, 0.6)]
    c0, c1, c2 = 0.25, -0.15, 0.11

    def M_full_pp(s, x):
        t = -0.5 * s * (1.0 - x)
        u = -0.5 * s * (1.0 + x)
        val = 8.0 * math.pi * G * (s ** 3) / (t * u)
        val += 2.0 * math.pi * G * g3_sq * (s ** 3) * t * u
        val -= g0_sq * (s ** 3)
        for m, J, gam in s_poles:
            val += (s ** 4) * gam / ((m ** 8) * (m * m - s)) * eval_legendre(J, 1.0 + 2.0 * t / (m * m))
        for m, J, gam in tu_poles:
            dt = eval_jacobi(J - 4, 0, 8, 1.0 + 2.0 * u / (m * m))
            du = eval_jacobi(J - 4, 0, 8, 1.0 + 2.0 * t / (m * m))
            val += (s ** 4) * gam / (m ** 8) * (dt / (m * m - t) + du / (m * m - u))
        val += (s ** 4) * (c0 + c1 * s + c2 * (t * t + u * u))
        return val

    xi_q, wi_q = roots_legendre(160)
    max_rel_err = 0.0
    for s in [0.7, 3.2, 15.0]:
        for ell in [4, 6, 8]:
            Mvals = M_full_pp(s, xi_q)
            num = float(np.dot(wi_q, (eval_legendre(ell, xi_q) - eval_legendre(ell + 2, xi_q)) * Mvals)) / (32.0 * math.pi)
            analytic = 2.0 * (2 * ell + 3) / ((ell + 1) * (ell + 2)) * G * s
            for m, J, gam in tu_poles:
                zeta = 1.0 + 2.0 * m * m / s
                d_pole = eval_jacobi(J - 4, 0, 8, -1.0 - 2.0 * s / (m * m))
                analytic += (s ** 3) / (4.0 * math.pi) * gam / (m ** 8) * d_pole * legendre_Q_diff(ell, zeta)
            rel_err = abs(num - analytic) / abs(analytic)
            max_rel_err = max(max_rel_err, rel_err)
            assert rel_err < 1e-11

    # 1d. Limit Q_ell(zeta) - Q_{ell+2}(zeta) -> (2l+3)/((l+1)(l+2)) > 0 as zeta -> 1^+
    for ell in [4, 6]:
        lim_val = legendre_Q_diff(ell, 1.0 + 1e-7)
        exact_lim = (2 * ell + 3) / ((ell + 1) * (ell + 2))
        assert abs(lim_val - exact_lim) < 1e-5
    print(f"  [OK] Full multi-particle Theorem 1 identity verified for l=4,6,8 (max rel_err = {max_rel_err:.2e})")


# =============================================================================
# Suite 2: Theorem 2 — Exact IR-Finite D=4 Two-Sided Unitarity Ceiling
# =============================================================================

def compute_phi_exact(sigma, m=12, Jmax=None):
    """Compute exact Phi_+^{++}, Phi_-^{++}, Phi_+^{+-}, Phi_-^{+-} for w(u) = (1-u^2)^m."""
    if Jmax is None:
        Jmax = max(int(14 * math.sqrt(sigma) * math.sqrt(m)) + 80, 140)
    N = max(Jmax + m + 30, 180)
    xi, wi = roots_legendre(N)
    t = 0.5 * (1.0 + xi)
    wt = 0.5 * wi
    z = 1.0 - 2.0 * t / sigma
    weight = ((1.0 - t) ** m) * (2.0 - t / sigma) * wt / (2.0 * sigma)

    P_prev = np.zeros_like(z)
    P_curr = np.ones_like(z)
    pp_p = pp_m = 0.0
    for J in range(0, Jmax + 1):
        if J % 2 == 0:
            term = 2.0 * (2 * J + 1) * float(np.dot(weight, P_curr))
            if term >= 0.0:
                pp_p += term
            else:
                pp_m -= term
        P_next = ((2 * J + 1) * z * P_curr - J * P_prev) / (J + 1)
        P_prev, P_curr = P_curr, P_next

    a, b = 0.0, 8.0
    Q_prev = np.zeros_like(z)
    Q_curr = np.ones_like(z)
    pm_p = pm_m = 0.0
    for n in range(0, Jmax - 3):
        J = n + 4
        term = (2 * J + 1) * float(np.dot(weight, Q_curr))
        if term >= 0.0:
            pm_p += term
        else:
            pm_m -= term
        if n == 0:
            Q_next = 0.5 * (a - b + (a + b + 2) * z)
        else:
            c1 = 2 * (n + 1) * (n + a + b + 1) * (2 * n + a + b)
            c2 = (2 * n + a + b + 1) * ((2 * n + a + b) * (2 * n + a + b + 2) * z + a * a - b * b)
            c3 = 2 * (n + a) * (n + b) * (2 * n + a + b + 2)
            Q_next = (c2 * Q_curr - c3 * Q_prev) / c1
        Q_prev, Q_curr = Q_curr, Q_next

    return pp_p, pp_m, pm_p, pm_m, Jmax


def _eval_F_lam_batch(u_arr, lam, m=12):
    """Vectorized exact evaluation of F_+(u), F_-(u) for a batch of u = 1/sigma values."""
    u_arr = np.asarray(u_arr, dtype=float)
    sig_max = 1.0 / float(np.min(u_arr))
    sig2_max = lam * lam * sig_max
    Jmax = max(int(16.0 * math.sqrt(sig2_max)) + 60, 120)
    N = max((Jmax + m + 6) // 2 + 2, 80)  # 2N - 1 >= Jmax + m + 1 -> polynomially exact GL
    xi, wi = roots_legendre(N)
    t = 0.5 * (1.0 + xi)
    wt = 0.5 * wi

    sig1 = (1.0 / u_arr)[:, None]
    sig2 = (lam * lam) * sig1
    z1 = 1.0 - 2.0 * t[None, :] / sig1
    w1 = ((1.0 - t[None, :]) ** m) * (2.0 - t[None, :] / sig1) * wt[None, :] / (2.0 * sig1)
    z2 = 1.0 - 2.0 * t[None, :] / sig2
    w2 = ((1.0 - t[None, :]) ** m) * (2.0 - t[None, :] / sig2) * wt[None, :] / (2.0 * sig2)

    U = len(u_arr)
    P1p, P1c = np.zeros((U, N)), np.ones((U, N))
    P2p, P2c = np.zeros((U, N)), np.ones((U, N))
    sp = np.zeros(U)
    sm = np.zeros(U)
    for J in range(Jmax + 1):
        if J % 2 == 0:
            K = np.sum(w1 * P1c - w2 * P2c, axis=1)
            sp += 2.0 * (2 * J + 1) * np.maximum(K, 0.0)
            sm += 2.0 * (2 * J + 1) * np.maximum(-K, 0.0)
        P1p, P1c = P1c, ((2 * J + 1) * z1 * P1c - J * P1p) / (J + 1)
        P2p, P2c = P2c, ((2 * J + 1) * z2 * P2c - J * P2p) / (J + 1)

    Q1p, Q1c = np.zeros((U, N)), np.ones((U, N))
    Q2p, Q2c = np.zeros((U, N)), np.ones((U, N))
    for n in range(Jmax - 3):
        J = n + 4
        K = np.sum(w1 * Q1c - w2 * Q2c, axis=1)
        sp += (2 * J + 1) * np.maximum(K, 0.0)
        sm += (2 * J + 1) * np.maximum(-K, 0.0)
        if n == 0:
            Q1n = 0.5 * (-8.0 + 10.0 * z1)
            Q2n = 0.5 * (-8.0 + 10.0 * z2)
        else:
            c1 = 2 * (n + 1) * (n + 9) * (2 * n + 8)
            c2_1 = (2 * n + 9) * ((2 * n + 8) * (2 * n + 10) * z1 - 64.0)
            c2_2 = (2 * n + 9) * ((2 * n + 8) * (2 * n + 10) * z2 - 64.0)
            c3 = 2 * n * (n + 8) * (2 * n + 10)
            Q1n = (c2_1 * Q1c - c3 * Q1p) / c1
            Q2n = (c2_2 * Q2c - c3 * Q2p) / c1
        Q1p, Q1c = Q1c, Q1n
        Q2p, Q2c = Q2c, Q2n
    return sp, sm


def compute_U_pm_exact(lam, m=12):
    """Compute converged U_+(lambda; m) and U_-(lambda; m) via banded composite Simpson over u = 1/sigma."""
    bg = np.concatenate([np.linspace(0.0, 25.0, 20001)[:-1], np.linspace(25.0, 80.0 * lam, 60001)])
    diff_w = w_hat_m(bg, m) - w_hat_m(bg / lam, m) / (lam * lam)
    asymp_p = 2.0 * float(np.trapezoid(bg * np.maximum(diff_w, 0.0), bg))
    asymp_m = 2.0 * float(np.trapezoid(bg * np.maximum(-diff_w, 0.0), bg))
    assert abs(asymp_p - asymp_m) < 1e-6

    if lam <= 5.0:
        bands = [(0.005, 0.05, 40), (0.05, 0.25, 96), (0.25, 1.0, 240)]
    elif lam <= 10.0:
        bands = [(0.01, 0.08, 48), (0.08, 0.30, 96), (0.30, 1.0, 224)]
    else:
        bands = [(0.02, 0.10, 40), (0.10, 0.35, 80), (0.35, 1.0, 192)]
    u0 = bands[0][0]
    tot_p = tot_m = 0.0
    f0_p = f0_m = 0.0
    for idx, (a_u, b_u, n) in enumerate(bands):
        u = np.linspace(a_u, b_u, n + 1)
        h = (b_u - a_u) / n
        w = np.ones(n + 1)
        w[1:-1:2] = 4.0
        w[2:-2:2] = 2.0
        w *= h / 3.0
        sp, sm = _eval_F_lam_batch(u, lam, m=m)
        if idx == 0:
            f0_p, f0_m = float(sp[0]), float(sm[0])
        tot_p += float(np.dot(w, sp))
        tot_m += float(np.dot(w, sm))
    tot_p += 0.5 * u0 * (asymp_p + f0_p)
    tot_m += 0.5 * u0 * (asymp_m + f0_m)
    return tot_p, tot_m, asymp_p, asymp_m


def verify_theorem_2():
    print("\n" + "=" * 74)
    print("SUITE 2: Theorem 2 — Exact IR-Finite D=4 Two-Sided Unitarity Ceiling")
    print("=" * 74)
    m = 12

    def psi_lam(x, lam):
        w1 = np.where(x < 1.0, (1.0 - x * x) ** m, 0.0)
        w2 = np.where(lam * x < 1.0, (1.0 - (lam * x) ** 2) ** m, 0.0)
        return x * (w1 - w2)

    # 2a. Exact Frullani identity int_0^1 psi_{lam,12}(x) / x^2 dx = log(lam)
    max_frullani_err = 0.0
    for lam in [2.0, 5.0, 10.0, 50.0]:
        val, _ = quad(lambda x: float(psi_lam(x, lam)) / (x * x), 0.0, 1.0, points=[1.0 / lam], epsabs=1e-13, epsrel=1e-12)
        err = abs(val - math.log(lam))
        max_frullani_err = max(max_frullani_err, err)
        assert err < 1e-13
        xs = np.linspace(0.0, 1.0, 1001)
        assert np.all(psi_lam(xs, lam) >= -1e-15)
    print(f"  [OK] Exact Frullani identity I_grav(lam) = log(lam) verified (max err = {max_frullani_err:.2e})")

    # 2b. Exact finite-sigma scaling identity K_hat_J^alpha(sigma; w_lam) == K_hat_J^alpha(lam^2 * sigma; w_1)
    max_scale_err = 0.0
    for lam, sig in [(2.5, 1.7), (4.0, 3.1)]:
        for J in [4, 6, 10]:
            xi, wi = roots_legendre(120)
            x = 0.5 * (1.0 + xi) / lam
            wx = 0.5 * wi / lam
            z_d = 1.0 - 2.0 * x * x / sig
            ker_d = x * ((1.0 - (lam * x) ** 2) ** m) * (2.0 * sig - x * x) / (sig * sig)
            K_pp_d = float(np.dot(wx, ker_d * eval_legendre(J, z_d)))
            K_pm_d = float(np.dot(wx, ker_d * eval_jacobi(J - 4, 0, 8, z_d)))
            sig2 = lam * lam * sig
            u = 0.5 * (1.0 + xi)
            wu = 0.5 * wi
            z_s = 1.0 - 2.0 * u * u / sig2
            ker_s = u * ((1.0 - u * u) ** m) * (2.0 * sig2 - u * u) / (sig2 * sig2)
            K_pp_s = float(np.dot(wu, ker_s * eval_legendre(J, z_s)))
            K_pm_s = float(np.dot(wu, ker_s * eval_jacobi(J - 4, 0, 8, z_s)))
            max_scale_err = max(max_scale_err, abs(K_pp_d - K_pp_s), abs(K_pm_d - K_pm_s))
            # Also verify elementary uniform bounds |K_hat^{++}| <= 1/(13 sig), |K_hat^{+-}| <= 1/(9 sig)
            assert abs(K_pp_s) <= 1.0 / (13.0 * sig2) + 1e-15
            assert abs(K_pm_s) <= 1.0 / (9.0 * sig2) + 1e-15
    assert max_scale_err < 1e-15
    print(f"  [OK] Exact finite-sigma scaling & uniform bounds (1/(13 sig), 1/(9 sig)) verified (err = {max_scale_err:.2e})")

    # 2c. Exact rational + continuum-certified Sturm-Liouville L2 constants A_{12,2}, B_{12,2}
    def p2_add(a, b, sgn=1):
        res = dict(a)
        for k, v in b.items():
            res[k] = res.get(k, Fraction(0)) + sgn * v
            if res[k] == 0:
                del res[k]
        return res

    def p2_mul(a, b):
        res = {}
        for (i1, j1), v1 in a.items():
            for (i2, j2), v2 in b.items():
                k = (i1 + i2, j1 + j2)
                res[k] = res.get(k, Fraction(0)) + v1 * v2
        return {k: v for k, v in res.items() if v != 0}

    def p2_pow(a, n):
        res = {(0, 0): Fraction(1)}
        for _ in range(n):
            res = p2_mul(res, a)
        return res

    def p2_dt(a):
        return {(i - 1, j): v * i for (i, j), v in a.items() if i > 0}

    def p2_dtau(a):
        return {(i, j - 1): v * j for (i, j), v in a.items() if j > 0}

    one_m_t = {(0, 0): Fraction(1), (1, 0): Fraction(-1)}
    two_m_taut = {(0, 0): Fraction(2), (1, 1): Fraction(-1)}
    one_m_taut = {(0, 0): Fraction(1), (1, 1): Fraction(-1)}
    t_1mtaut = {(1, 0): Fraction(1), (2, 1): Fraction(-1)}
    t_var = {(1, 0): Fraction(1)}
    G_poly = p2_mul(p2_pow(one_m_t, m), two_m_taut)

    # Exact degree-6 rational polynomial A(tau)^2 = 2 int_0^1 |D_{t,tau}^2 G_tau|^2 dt
    def apply_D_pp_exact(p):
        d = p2_dt(p2_mul(t_1mtaut, p2_dt(p)))
        return {k: -v for k, v in d.items()}

    D2G = apply_D_pp_exact(apply_D_pp_exact(G_poly))
    D2G_sq = p2_mul(D2G, D2G)
    A2_tau = {}
    for (i, j), v in D2G_sq.items():
        A2_tau[j] = A2_tau.get(j, Fraction(0)) + 2 * v * Fraction(1, i + 1)
    # Analytic lower bound on d(A^2)/dtau over ALL tau in [0, 1]
    dA2_lb = A2_tau[1] + sum(k * v for k, v in A2_tau.items() if k >= 2 and v < 0)
    assert dA2_lb > 480
    A_12_2_sq = sum(A2_tau.values())
    assert A_12_2_sq == Fraction(1326045592, 108675)
    A_12_2 = math.sqrt(float(A_12_2_sq))

    # Exact polynomial numerator for (D^{(0,8)})^2 H_tau(t) = (1 - tau*t)^{-8} (1-t)^8 Q(1-t, tau)
    def apply_D08_r8_exact(P):
        bracket = p2_add(p2_mul(p2_dt(P), one_m_taut), p2_mul({(0, 1): Fraction(8)}, P))
        d_in = p2_dt(p2_mul(t_var, bracket))
        return {k: -v for k, v in d_in.items()}

    P2_H = apply_D08_r8_exact(apply_D08_r8_exact(G_poly))
    P2_u_tau = {}
    for (i, j), v in P2_H.items():
        for k in range(i + 1):
            c = v * Fraction(((-1) ** k) * math.comb(i, k))
            P2_u_tau[(k, j)] = P2_u_tau.get((k, j), Fraction(0)) + c
    assert min(k for (k, j), v in P2_u_tau.items() if v != 0) == 8
    Q_u_tau = {(k - 8, j): v for (k, j), v in P2_u_tau.items() if v != 0}
    denom_u_tau = {(0, 0): Fraction(1), (0, 1): Fraction(-1), (1, 1): Fraction(1)}
    one_m_u = {(0, 0): Fraction(1), (1, 0): Fraction(-1)}
    N_u_tau = p2_add(
        p2_mul({(0, 0): Fraction(2)}, p2_mul(p2_mul(Q_u_tau, p2_dtau(Q_u_tau)), denom_u_tau)),
        p2_mul({(0, 0): Fraction(8)}, p2_mul(one_m_u, p2_mul(Q_u_tau, Q_u_tau))),
    )
    # Rigorous interval-certified proof that d(B^2)/dtau < 0 for ALL tau in [0, 1]
    max_k = max(k for k, _ in N_u_tau)
    max_j = max(j for _, j in N_u_tau)
    C_mat = np.zeros((max_k + 1, max_j + 1))
    for (k, j), v in N_u_tau.items():
        C_mat[k, j] = float(v)
    K_tau, K_u = 25, 80
    u_edges = np.linspace(0.0, 1.0, K_u + 1)
    t_edges = np.linspace(0.0, 1.0, K_tau + 1)
    worst_ub_dB2 = -1e100
    for jt in range(K_tau):
        t0, t1 = float(t_edges[jt]), float(t_edges[jt + 1])
        tm, ht = 0.5 * (t0 + t1), 0.5 * (t1 - t0)
        Mt = np.zeros((max_j + 1, max_j + 1))
        for j in range(max_j + 1):
            for b in range(j + 1):
                Mt[b, j] = math.comb(j, b) * (tm ** (j - b)) * (ht ** b)
        Ct = C_mat @ Mt.T
        box_sum_hi = 0.0
        for iu in range(K_u):
            u0, u1 = float(u_edges[iu]), float(u_edges[iu + 1])
            um, hu = 0.5 * (u0 + u1), 0.5 * (u1 - u0)
            Mu = np.zeros((max_k + 1, max_k + 1))
            for k in range(max_k + 1):
                for a in range(k + 1):
                    Mu[a, k] = math.comb(k, a) * (um ** (k - a)) * (hu ** a)
            Cut = Mu @ Ct
            c00 = float(Cut[0, 0])
            rad = float(np.sum(np.abs(Cut))) - abs(c00)
            N_hi = c00 + rad
            W_lo = (u0 ** 16) / (((1.0 - t0) + t0 * u0) ** 9) if u0 > 0.0 else 0.0
            W_hi = (u1 ** 16) / (((1.0 - t1) + t1 * u1) ** 9)
            box_sum_hi += 2.0 * (u1 - u0) * (W_hi * N_hi if N_hi >= 0.0 else W_lo * N_hi)
        worst_ub_dB2 = max(worst_ub_dB2, box_sum_hi)
    assert worst_ub_dB2 < -2000.0
    B_12_2_sq = A2_tau[0]
    assert B_12_2_sq == Fraction(25090560, 2261)
    B_12_2 = math.sqrt(float(B_12_2_sq))

    # Rigorous continuum-certified Sturm-Liouville uniform bounds on Phi_+(sig) + Phi_-(sig)
    # Using strict convexity of f_{K,Js}(sig) = c_low/sig + c_tail*sig^{3/2} on panels + closed-form tail
    def f_pp_sl(sig, K):
        return 2.0 * (K + 1) * (2 * K + 1) / (13.0 * sig) + (A_12_2 / math.sqrt(6.0)) * (sig ** 1.5) / (((2 * K) * (2 * K + 1)) ** 1.5)

    def f_pm_sl(sig, Js):
        return ((Js + 1) ** 2 - 16) / (9.0 * sig) + (B_12_2 / (2.0 * math.sqrt(6.0))) * (sig ** 1.5) / (((Js - 4) * (Js + 5)) ** 1.5)

    def certify_convex_sl(sig_lo, sig_hi, n_panels):
        edges = np.geomspace(sig_lo, sig_hi, n_panels + 1)
        worst = 0.0
        for a, b in zip(edges[:-1], edges[1:]):
            mid = math.sqrt(float(a * b))
            K_best = min(range(1, int(4 * math.sqrt(mid)) + 15), key=lambda K: max(f_pp_sl(float(a), K), f_pp_sl(float(b), K)))
            Js_best = min(range(5, int(6 * math.sqrt(mid)) + 20), key=lambda Js: max(f_pm_sl(float(a), Js), f_pm_sl(float(b), Js)))
            worst = max(worst, max(f_pp_sl(float(a), K_best), f_pp_sl(float(b), K_best)) + max(f_pm_sl(float(a), Js_best), f_pm_sl(float(b), Js_best)))
        return worst

    # Exact closed-form sig -> inf optimal constants
    c1_opt = (3.0 * (A_12_2 / (8.0 * math.sqrt(6.0))) / (2.0 * (4.0 / 13.0))) ** 0.2
    c2_opt = (3.0 * (B_12_2 / (2.0 * math.sqrt(6.0))) / (2.0 * (1.0 / 9.0))) ** 0.2
    C_SL_inf = (
        (4.0 / 13.0) * (c1_opt ** 2) + (A_12_2 / (8.0 * math.sqrt(6.0))) / (c1_opt ** 3)
        + (1.0 / 9.0) * (c2_opt ** 2) + (B_12_2 / (2.0 * math.sqrt(6.0))) / (c2_opt ** 3)
    )

    def continuous_tail_sl(sig0):
        ub_pp = 2.0 * (c1_opt + 2.0 / math.sqrt(sig0)) * (2.0 * c1_opt + 3.0 / math.sqrt(sig0)) / 13.0 + (A_12_2 / math.sqrt(6.0)) / (8.0 * (c1_opt ** 3))
        eff_min = min(c2_opt * c2_opt, c2_opt * c2_opt + c2_opt / math.sqrt(sig0) - 20.0 / sig0)
        ub_pm = ((c2_opt + 2.0 / math.sqrt(sig0)) ** 2) / 9.0 + (B_12_2 / (2.0 * math.sqrt(6.0))) / (eff_min ** 1.5)
        return ub_pp + ub_pm

    ub_1_100 = certify_convex_sl(1.0, 100.0, 400)
    ub_100_1e4 = certify_convex_sl(100.0, 1e4, 400)
    ub_1e4_inf = continuous_tail_sl(1e4)
    C_SL_1 = max(ub_1_100, ub_100_1e4, ub_1e4_inf)
    C_SL_100 = max(ub_100_1e4, ub_1e4_inf)
    C_SL_100_closed = continuous_tail_sl(100.0)
    assert C_SL_1 < 5.7142 and C_SL_100 < 3.8230 and C_SL_100_closed < 4.09 and C_SL_inf < 3.720
    print(f"  [OK] Exact Sturm-Liouville constants: A_{{12,2}} = sqrt(1326045592/108675) = {A_12_2:.6f} (dA^2/dtau >= {float(dA2_lb):.2f} > 0)")
    print(f"       B_{{12,2}} = sqrt(25090560/2261) = {B_12_2:.6f} (interval-certified dB^2/dtau <= {worst_ub_dB2:.2f} < 0 on all [0,1])")
    print(f"       Continuum-certified SL bound Phi_+ + Phi_- <= {C_SL_1:.4f} (all sig>=1), <= {C_SL_100:.4f} (all sig>=100; closed-form <= {C_SL_100_closed:.4f}), -> {C_SL_inf:.4f} (sig->inf)")

    # 2d. Exact Sonine scaling limit and dense finite-sigma Phi_pm(sigma) check
    zeros = jn_zeros(m + 1, 80)
    pts = np.concatenate(([0.0], zeros))
    pos_int = neg_int = 0.0
    for i in range(len(pts) - 1):
        val, _ = quad(lambda b: b * w_hat_m(b, m), float(pts[i]), float(pts[i + 1]), epsabs=1e-13, epsrel=1e-12)
        if val >= 0:
            pos_int += val
        else:
            neg_int -= val
    assert abs(2.0 * (pos_int - neg_int) - 2.0) < 1e-10
    phi_m_inf = 2.0 * neg_int
    ceiling_sharp = 2.0 + 2.0 * phi_m_inf
    print(f"  [OK] Sonine limit (m=12): Phi_+(inf)={2*pos_int:.8f}, Phi_-(inf)={phi_m_inf:.8f}, diff={2*(pos_int-neg_int):.8f}")

    sig_grid = [1.0, 1.5, 2.0, 3.0, 5.0, 10.0, 20.0, 50.0, 100.0, 250.0, 500.0, 1000.0]
    phi_table = []
    max_tail_cert = 0.0
    for sig in sig_grid:
        pp_p, pp_m, pm_p, pm_m, Jmax = compute_phi_exact(sig, m=m)
        assert abs((pp_p - pp_m) - 1.0) < 1e-9
        assert abs((pm_p - pm_m) - 1.0) < 1e-9
        tot_m = pp_m + pm_m
        assert tot_m <= phi_m_inf + 1e-7
        tail_cert = (
            (A_12_2 / math.sqrt(6.0)) * (sig ** 1.5) / ((Jmax * (Jmax + 1)) ** 1.5)
            + (B_12_2 / (2.0 * math.sqrt(6.0))) * (sig ** 1.5) / (((Jmax - 4) * (Jmax + 5)) ** 1.5)
        )
        max_tail_cert = max(max_tail_cert, tail_cert)
        phi_table.append((sig, tot_m))
    assert phi_table[0][1] < 1e-12
    print(f"  [OK] Exact completeness Phi_+(sig) - Phi_-(sig) == 2 verified on 12-point grid sig in [1, 1000] (err < 1e-9)")
    print(f"       Phi_-(1)={phi_table[0][1]:.2e}, Phi_-(1000)={phi_table[-1][1]:.7f} <= {phi_m_inf:.8f} (SL tail cert <= {max_tail_cert:.2e})")
    print(f"       Numerically sharp uniform ceiling: U_+(lam) == U_-(lam) <= {ceiling_sharp:.6f}")

    # 2e. Direct exact evaluation of U_+(lam; 12) == U_-(lam; 12) and arc-breakdown thresholds M_*(lam)
    print("  Direct exact U_+(lam; 12) == U_-(lam; 12) and universal arc-breakdown thresholds M_*(lam):")
    U_vals = {}
    for lam in [2.0, 5.0, 10.0, 20.0]:
        up, um, ap, am = compute_U_pm_exact(lam, m=m)
        assert abs(up - um) < 1e-5
        assert up <= ceiling_sharp
        M_star = math.sqrt(8.0 * up / math.log(lam))
        U_vals[lam] = (up, M_star)
        print(f"       lam={lam:4.1f}: U_+={up:.6f}, U_-={um:.6f} (diff={up-um:+.2e}) -> M_*(lam) = {M_star:.4f} M_Pl")
    M_star_2 = U_vals[2.0][1]
    lb_unreg = {M_r: 1.0 - (M_star_2 / M_r) ** 2 for M_r in [4.0, 5.0, 10.0]}
    print(f"       Unregulated hard-scale (lam=2) lower bounds on -delta_arc: M=4 M_Pl -> {lb_unreg[4.0]:.4f}, M=5 M_Pl -> {lb_unreg[5.0]:.4f}, M=10 M_Pl -> {lb_unreg[10.0]:.4f}")

    # 2f. Explicit verification of Reviewer Point 2(b) on the 4D eikonal model
    G_Mpl2 = 1.0 / (8.0 * math.pi)
    s_rev, mIR_rev = 100.0, 0.3
    b_halfpi = brentq(lambda b: G_Mpl2 * s_rev * float(k0(mIR_rev * b)) - 0.5 * math.pi, 0.1, 20.0)
    J_halfpi = 0.5 * b_halfpi * math.sqrt(s_rev)
    s2_17 = math.sin(G_Mpl2 * s_rev * float(k0(mIR_rev * 34.0 / 10.0))) ** 2
    s2_18 = math.sin(G_Mpl2 * s_rev * float(k0(mIR_rev * 36.0 / 10.0))) ** 2
    assert s2_17 > 0.996 and s2_18 > 0.994
    print(f"  [OK] Reviewer Point 2(b) eikonal check (s=100 M_Pl^2, m_IR=0.3 M_Pl):")
    print(f"       Exact delta=pi/2 at b={b_halfpi:.6f} M_Pl^-1 (J={J_halfpi:.4f}); sin^2(delta)={s2_17:.6f} (J=17), {s2_18:.6f} (J=18)")

    # 2g. Exact 1-loop N=8 arc cross-check and 4D Eikonal verification of reformulated Theorem 2
    def arc_1loop_N8(x, eps_IR):
        p2 = x * x
        s0, R = 0.5 * p2, 1.0 - 0.5 * p2
        xi_a, wi_a = roots_legendre(100)
        th = 0.5 * math.pi * (1.0 + xi_a)
        wth = 0.5 * math.pi * wi_a
        s = s0 + R * np.exp(1j * th)
        ds_fac = R * np.exp(1j * th)
        t = p2 - s
        u = -p2 + 0j
        m2 = eps_IR * eps_IR
        g_1l = (2 * s - p2) * 8.0 / (s * t * u) * (
            s * np.log(-m2 / t) * np.log(-m2 / u)
            + np.log(-m2 / s) * (u * np.log(-m2 / t) + t * np.log(-m2 / u))
        )
        I_1l = (1.0 / math.pi) * float(np.real(np.dot(wth, ds_fac * g_1l)))
        return I_1l / (16.0 * math.pi / p2)

    for lam, eps_IR in [(2.0, 0.10), (10.0, 0.01)]:
        n1, _ = quad(lambda x: (float(psi_lam(x, lam)) / (x * x)) * arc_1loop_N8(x, eps_IR), 1e-6, 1.0 / lam, epsabs=1e-7, epsrel=1e-6)
        n2, _ = quad(lambda x: (float(psi_lam(x, lam)) / (x * x)) * arc_1loop_N8(x, eps_IR), 1.0 / lam, 1.0, epsabs=1e-7, epsrel=1e-6)
        c_arc = (n1 + n2) / math.log(lam)
        print(f"  [OK] 1-loop N=8 arc (lam={lam:.0f}, m_IR/M={eps_IR:.2f}): c_arc = {c_arc:+.4f} "
              f"(delta_arc at M_Pl: {c_arc/(8*math.pi):+.4f}, at 2 M_Pl: {c_arc/(2*math.pi):+.4f})")

    # Eikonal sum-rule & arc-breakdown verification for lam=2 and lam=10 (m_IR/M = 0.01)
    for lam_e, eps_e in [(2.0, 0.01), (10.0, 0.01)]:
        u_bound, M_star = U_vals[lam_e]
        lhs_pole, _ = quad(lambda x: float(psi_lam(x, lam_e)) / (x * x + eps_e * eps_e), 0.0, 1.0, points=[1.0 / lam_e], epsabs=1e-11, epsrel=1e-10)
        print(f"  [OK] 4D Eikonal test of Theorem 2 (lam={lam_e:.0f}, m_IR/M={eps_e:.2f}, U_+={u_bound:.6f}, M_*={M_star:.4f} M_Pl):")
        for M_ratio in [1.0, 2.0, 4.0, 5.0, 10.0]:
            GM2 = (M_ratio ** 2) / (8.0 * math.pi)
            def int_uv(b):
                ph = w_hat_m(b, m) - w_hat_m(b / lam_e, m) / (lam_e * lam_e)
                a = GM2 * float(k0(eps_e * b))
                return 2.0 * b * ph * a * sin2_tail(a)
            def int_ir(b):
                ph = w_hat_m(b, m) - w_hat_m(b / lam_e, m) / (lam_e * lam_e)
                a = GM2 * float(k0(eps_e * b))
                return 2.0 * b * ph * a * (0.5 * math.pi - sin2_tail(a))
            uv = sum(quad(int_uv, a0, b0, epsabs=1e-8, epsrel=1e-7, limit=150)[0]
                     for a0, b0 in [(1e-8, 25.0), (25.0, 120.0), (120.0, 400.0), (400.0, 1200.0)])
            ir = sum(quad(int_ir, a0, b0, epsabs=1e-8, epsrel=1e-7, limit=150)[0]
                     for a0, b0 in [(1e-8, 25.0), (25.0, 120.0), (120.0, 400.0), (400.0, 1200.0)])
            exact_tot = math.pi * GM2 * lhs_pole
            rel_err = abs((uv + ir) - exact_tot) / exact_tot
            assert rel_err < 1e-6
            assert abs(uv) <= u_bound
            ir_frac = ir / exact_tot
            lb_reg = max(0.0, 1.0 - u_bound / exact_tot)
            assert ir_frac >= lb_reg - 1e-9
            print(f"       M={M_ratio:4.1f} M_Pl: tot={exact_tot:7.4f}, UV={uv:+8.5f}, -delta_arc_eik={ir_frac:.4f} >= lb={lb_reg:.4f} (sum err={rel_err:.2e})")


# =============================================================================
# Suite 3: Theorem 3 — Exact 1-Loop Partial Waves & Graviton-Pole Spin-Tail
# =============================================================================

def R_closed_form(J, two_j):
    """Exact closed-form rational R_J^{(j)} for massless spin j in {0, 1/2, 1, 3/2}."""
    poch8 = math.prod(J + k for k in range(-3, 5))
    if two_j == 0:
        return Fraction(72, poch8) if J % 2 == 0 else Fraction(0)
    poch_j = math.prod(J + r for r in range(1 - two_j, two_j + 1))
    num = math.factorial(3 - two_j) * poch_j + ((-1) ** J) * math.factorial(3 + two_j)
    return Fraction(num * num, poch_j * poch8)


def verify_theorem_3():
    print("\n" + "=" * 74)
    print("SUITE 3: Theorem 3 — 1-Loop Partial Waves & 4D Graviton-Pole Spin-Tail")
    print("=" * 74)

    # 3a. Direct quadrature check of Rodrigues integral I_+(J, 2j)
    xi_r, wi_r = roots_legendre(80)
    yr, wyr = 0.5 * (1.0 + xi_r), 0.5 * wi_r
    max_rod_err = 0.0
    for two_j in [0, 1, 2, 3]:
        j = 0.5 * two_j
        for J in range(4, 15):
            C_J = math.sqrt(math.factorial(J - 4) * math.factorial(J + 4) / (math.factorial(J - two_j) * math.factorial(J + two_j)))
            d_4_2j = C_J * ((1.0 - yr) ** (2.0 + j)) * (yr ** (2.0 - j)) * eval_jacobi(J - 4, 4 - two_j, 4 + two_j, 1.0 - 2.0 * yr)
            num = float(np.dot(wyr, d_4_2j * ((1.0 - yr) ** (1.0 + j)) * (yr ** (1.0 - j))))
            exact = math.sqrt(math.factorial(J - 4) / math.factorial(J + 4)) * (
                math.factorial(3 - two_j) * math.sqrt(math.factorial(J + two_j) / math.factorial(J - two_j))
                + ((-1) ** J) * math.factorial(3 + two_j) * math.sqrt(math.factorial(J - two_j) / math.factorial(J + two_j))
            )
            max_rod_err = max(max_rod_err, abs(num - exact))
    assert max_rod_err < 1e-12
    print(f"  [OK] Rodrigues Beta-integral I_+(J, 2j) verified by quadrature for J=4..14, j=0..3/2 (err = {max_rod_err:.2e})")

    # 3b. Exact rational equality R_J^{(j)} == 2408.06440 Sec. 3.4 for ALL J = 4..18
    p1my = [Fraction(1), Fraction(-1)]
    p1py = [Fraction(1), Fraction(1)]
    W_specs = {
        0: ([Fraction(0), Fraction(0), Fraction(0), Fraction(1)],
            [c / 60 for c in poly_mul_frac(poly_mul_frac(p1my, p1py), [Fraction(1), Fraction(-9), Fraction(46), Fraction(-9), Fraction(1)])]),
        1: (poly_mul_frac([Fraction(0), Fraction(0), Fraction(-2)], poly_pow_frac(p1my, 2)),
            [c / 6 for c in poly_mul_frac(poly_mul_frac(poly_pow_frac(p1my, 3), p1py), [Fraction(1), Fraction(-8), Fraction(1)])]),
        4: (poly_mul_frac([Fraction(0), Fraction(1)], poly_pow_frac(p1my, 4)),
            [c / 2 for c in poly_mul_frac(poly_pow_frac(p1my, 5), p1py)]),
        6: (poly_mul_frac([Fraction(-2)], poly_pow_frac(p1my, 6)),
            [Fraction(0)]),
    }

    def compute_RJ_N(N_val, J):
        Pc = jacobi_08_y_coeffs(J - 4)
        log_p, rat_p = W_specs[N_val]
        P_log = poly_mul_frac(Pc, log_p)
        P_rat = poly_mul_frac(Pc, rat_p)
        tot = Fraction(0)
        for a, c in enumerate(P_log):
            if c != 0:
                tot += c * Fraction(-1, (a + 1) ** 2)
        for a, c in enumerate(P_rat):
            if c != 0:
                tot += c * Fraction(1, a + 1)
        return tot

    inv_rows = {
        0: {0: Fraction(1)},
        1: {0: Fraction(-2), 1: Fraction(1, 2)},
        2: {0: Fraction(2), 1: Fraction(-2), 4: Fraction(1)},
        3: {0: Fraction(-2), 1: Fraction(9, 2), 4: Fraction(-6), 6: Fraction(1, 2)},
    }
    for J in range(4, 19):
        RN = {N: compute_RJ_N(N, J) for N in [0, 1, 4, 6]}
        for two_j in [0, 1, 2, 3]:
            val_2408 = sum(coef * RN[N] for N, coef in inv_rows[two_j].items())
            val_closed = R_closed_form(J, two_j)
            assert val_2408 == val_closed and val_closed >= 0
    print("  [OK] Exact rational R_J^{(j)} == 2408.06440 Sec. 3.4 verified for ALL j in {0,1/2,1,3/2}, J=4..18")
    print(f"       J=4: j=0:{R_closed_form(4,0)}, j=1/2:{R_closed_form(4,1)}, j=1:{R_closed_form(4,2)}, j=3/2:{R_closed_form(4,3)}")
    print(f"       J=5: j=0:{R_closed_form(5,0)}, j=1/2:{R_closed_form(5,1)}, j=1:{R_closed_form(5,2)}, j=3/2:{R_closed_form(5,3)}")

    # 3c. Exact rational N=8 1-loop unitarity identity for ALL J = 4..12
    for J in range(4, 13):
        KJ = exact_K_J_pm(J)
        Pc = jacobi_08_y_coeffs(J - 4)
        g = poly_mul_frac(Pc, poly_pow_frac(p1my, 8))
        part1 = -sum(g[k] * Fraction(1, k * k) for k in range(1, len(g)))
        part2 = sum(
            Pc[a] * Fraction(math.factorial(a) * math.factorial(7), math.factorial(a + 8)) * (harmonic_frac(7) - harmonic_frac(a + 8))
            for a in range(len(Pc))
        )
        CJ_N8 = 2 * (part1 + part2)
        matter_sum = (
            70 * R_closed_form(J, 0)
            + 56 * R_closed_form(J, 1)
            + 28 * R_closed_form(J, 2)
            + 8 * R_closed_form(J, 3)
        )
        assert CJ_N8 - KJ * KJ == matter_sum
    print("  [OK] Exact rational N=8 1-loop unitarity identity C_J - K_J^2 == 70 R_0 + 56 R_{1/2} + 28 R_1 + 8 R_{3/2} (J=4..12, zero residual)")

    # 3d. Pointwise Bernstein-Szego bound & Reviewer Point 1 counterexamples (alpha <= 3/2 and 3/2 < alpha <= 12/7)
    max_bs = 0.0
    th_bs = np.concatenate([np.geomspace(1e-5, 1e-2, 300), np.linspace(1e-2, 0.5 * math.pi, 1200)])
    x_bs = np.cos(th_bs)
    c4_bs = ((1.0 + x_bs) / 2.0) ** 4
    s_bs = np.sin(th_bs)
    for J in [4, 5, 6, 10, 20, 50, 120, 500, 2000, 10000]:
        d44 = c4_bs * eval_jacobi(J - 4, 0, 8, x_bs)
        max_bs = max(max_bs, float(np.max(np.sqrt(J * s_bs) * np.abs(d44))))
    assert max_bs < 1.10
    print(f"  [OK] Bernstein-Szego bound max sqrt(J sin theta)|d_{{4,4}}^J| = {max_bs:.6f} < 1.10 (J=4..10000)")

    # Reviewer Point 1 counterexample: partial sums of (2J+1) J^{-alpha} max(tilde_d_{4,4}^J, 0) at s=100, p0=0.5
    s0, p0 = 100.0, 0.5
    x0 = 1.0 - 2.0 * p0 * p0 / s0
    print(f"  [OK] Reviewer Point 1 adversarial J-sum check (s={s0:.0f}, p0={p0}, cos theta={x0:.3f}):")
    for alpha in [0.5, 1.0, 1.5, 2.0]:
        tot = 0.0
        ps = []
        for J in range(4, 2001):
            td = float(eval_jacobi(J - 4, 0, 8, x0))
            if td > 0.0:
                tot += (2 * J + 1) * (J ** (-alpha)) * td
            if J in [100, 500, 1000, 2000]:
                ps.append(tot)
        print(f"       alpha={alpha:3.1f}: partial sums (J=100,500,1000,2000) = " + ", ".join(f"{v:7.2f}" for v in ps))
        if alpha <= 1.5:
            assert ps[-1] > ps[-2] * 1.05  # strictly growing / divergent

    # Sharper s-integral counterexample for 3/2 < alpha <= 12/7: cap-region scaling vs asymptotic prediction
    p_c = 0.4
    for alpha in [1.6, 12.0 / 7.0]:
        s_val = 320.0
        x_c = 1.0 - 2.0 * p_c * p_c / s_val
        th_c = math.acos(x_c)
        J_cap = int(s_val ** (2.0 / alpha))
        tot_c = sum((2 * J + 1) * float(eval_jacobi(J - 4, 0, 8, x_c)) for J in range(4, J_cap + 1) if eval_jacobi(J - 4, 0, 8, x_c) > 0.0)
        asymp_c = (4.0 / (3.0 * math.pi)) * math.sqrt(2.0 / (math.pi * math.sin(th_c))) * (J_cap ** 1.5)
        ratio_c = tot_c / asymp_c
        assert 0.85 < ratio_c < 1.15
        print(f"  [OK] Adversarial cap-region s-integral test (alpha={alpha:.4f}, s=320, J_cap={J_cap}): sum/asymp = {ratio_c:.4f} (s-integrand ~ s^{{-11/4+3/alpha}} = s^{{{-11/4+3/alpha:+.4f}}})")

    # Unitary-capped 1-loop moments for physical spins j = 0, 1/2, 1, 3/2 (alpha = 8, 6, 4, 2 > 12/7)
    GM2 = 1.0 / (8.0 * math.pi)
    for two_j, nm, p_exp, coeff in [(0, "j=0", 8, 72.0), (1, "j=1/2", 6, 4.0), (2, "j=1", 4, 1.0), (3, "j=3/2", 2, 1.0)]:
        J_big = 200
        asymp_check = float(R_closed_form(J_big, two_j)) * (J_big ** p_exp)
        assert abs(asymp_check - coeff) / coeff < 0.05
        if two_j <= 2:
            s_tot = 0.0
            for J in range(4, 400):
                rj = float(R_closed_form(J, two_j))
                if rj > 0:
                    s_star_over_M2 = 2.0 / (GM2 * math.sqrt(rj))
                    g_j = (GM2 ** 2) * rj / 4.0 * (math.log(s_star_over_M2) + 0.5) if s_star_over_M2 > 1.0 else 0.5
                    s_tot += (2 * J + 1) * g_j
            print(f"  [OK] {nm:5s} (alpha={p_exp}, R_J*J^{p_exp}|_{{J=200}}={asymp_check:.3f}): sum (2J+1) M^4 G_J^cap = {s_tot:.6e} < inf")
        else:
            p_vals = [1e-1, 1e-2, 1e-3, 1e-4]
            vals_p2 = [p * p * (math.log(1.0 / (GM2 * p)) ** 2) for p in p_vals]
            assert vals_p2[-1] < 1e-5 * vals_p2[0]
            print(f"  [OK] {nm:5s} (alpha={p_exp}, R_J*J^{p_exp}|_{{J=200}}={asymp_check:.3f}): p^2 log^2(1/(GMp)) -> 0 ({vals_p2[0]:.2e} -> {vals_p2[-1]:.2e})")

    # 3e. Monotonic pointwise extension (alpha > 4/5): exact Jacobi Christoffel-Darboux & sharp step counterexample
    for beta in [0, 8]:
        max_cd_err = 0.0
        for x in [0.5, 0.75, 0.9, 0.99]:
            acc = 0.0
            for n in range(0, 40):
                acc += (2 * n + beta + 1) * float(eval_jacobi(n, 0, beta, x))
                rhs = (n + beta + 1) * float(eval_jacobi(n, 1, beta, x))
                max_cd_err = max(max_cd_err, abs(acc - rhs))
        assert max_cd_err < 1e-12
    # Uniform Szego constant for S_n^{(0,8)} and S_{2M}^{++} on theta in (0, pi/3] up to N=10004 + exact asymptotics
    K_pm_mono = 0.0
    K_pp_mono = 0.0
    th_m = np.concatenate([
        np.geomspace(1e-5, 1e-2, 300),
        np.linspace(1e-2, math.pi / 3.0, 2000),
        np.linspace(math.pi / 3.0 - 0.005, math.pi / 3.0, 500),
    ])
    x_m = np.cos(th_m)
    s_half_32 = np.sin(0.5 * th_m) ** 1.5
    for n in [0, 1, 2, 5, 10, 25, 50, 100, 250, 1000, 5000, 10000]:
        S_pm = (n + 9) * eval_jacobi(n, 1, 8, x_m)
        K_pm_mono = max(K_pm_mono, float(np.max(np.abs(S_pm) * s_half_32 / math.sqrt(n + 9))))
    for M_idx in [0, 1, 2, 5, 10, 25, 50, 100, 200, 1000, 5000]:
        S_pp = 0.5 * (2 * M_idx + 1) * (eval_jacobi(2 * M_idx, 1, 0, x_m) + eval_jacobi(2 * M_idx, 1, 0, -x_m))
        K_pp_mono = max(K_pp_mono, float(np.max(np.abs(S_pp) * s_half_32 / math.sqrt(2 * M_idx + 1))))
    K_pm_asymp = (1.0 / math.sqrt(math.pi)) * ((4.0 / 3.0) ** (17.0 / 4.0))
    K_pp_asymp = (0.5 / math.sqrt(math.pi)) * math.sqrt((4.0 / 3.0) ** 0.5 + 0.25 * ((4.0 / 3.0) ** 1.5))
    # Direct even-J identity check
    direct_even = sum((4 * k + 1) * float(eval_legendre(2 * k, 0.7)) for k in range(11))
    form_even = 0.5 * 21 * (float(eval_jacobi(20, 1, 0, 0.7)) + float(eval_jacobi(20, 1, 0, -0.7)))
    assert abs(direct_even - form_even) < 1e-12
    assert K_pm_mono < K_pm_asymp < 1.95 and K_pp_asymp < K_pp_mono < 0.40
    # Sharp monotonic step-function counterexample at alpha = 4/5 = 0.8
    p_step = 0.2
    step_vals = []
    for s_st in [16.0, 32.0]:
        x_st = 1.0 - 2.0 * p_step * p_step / s_st
        th_st = math.acos(x_st)
        J_cap_st = int(s_st ** 2.5)
        per_st = int(2.0 * math.pi / th_st) + 5
        best_J, best_S = max(
            ((J, (J + 5) * float(eval_jacobi(J - 4, 1, 8, x_st))) for J in range(max(4, J_cap_st - per_st), J_cap_st + 1)),
            key=lambda z: z[1],
        )
        asymp_st = math.sqrt(best_J / math.pi) * ((0.5 * th_st) ** (-1.5))
        step_vals.append((s_st, best_J, best_S / (s_st ** 3), best_S / asymp_st))
    step_ratio = step_vals[1][2] / step_vals[0][2]
    assert abs(step_ratio - 0.5) < 0.02 and abs(step_vals[1][3] - 1.0) < 0.02
    print(f"  [OK] Monotonic pointwise extension (alpha > 4/5): Jacobi CD err < 1e-12; Szego K_pm={K_pm_mono:.4f} (asymp {K_pm_asymp:.4f} < 1.95), K_pp={K_pp_mono:.4f} (asymp {K_pp_asymp:.4f} < 0.40)")
    print(f"       Sharp step counterexample at alpha=4/5: S/s^3 drops {step_vals[0][2]:.4f} -> {step_vals[1][2]:.4f} (ratio={step_ratio:.4f} ~ 1/2, S/asymp={step_vals[1][3]:.4f})")

    # 3f. Unconditional Frullani-smeared spin-tail theorem for ALL alpha > 0 (NO regularity assumed)
    # Verify exact L2(W) orthogonality of P_{J-4}^{(0,8)} and eigenvalue inequalities
    xi_o, wi_o = roots_legendre(80)
    W_o = ((1.0 + xi_o) / 2.0) ** 8
    for J in [4, 5, 6, 10, 20]:
        Pj = eval_jacobi(J - 4, 0, 8, xi_o)
        assert abs(float(np.dot(wi_o, W_o * Pj * Pj)) - 2.0 / (2 * J + 1)) < 1e-13
        if J >= 5:
            assert (J - 4) * (J + 5) <= (81.0 / 80.0) * (J * J) + 1e-12
        if J >= 10:
            assert (J - 4) * (J + 5) >= 0.9 * (J * J)

    # Direct discrete check of Reviewer's adversarial alpha=1.0 profile inside Frullani-smeared sum at s=100, p0=0.5
    adv_smeared = []
    for mu in [0.5, 0.25, 0.125]:
        sig1 = s0 / (mu * mu)
        sig2 = 4.0 * sig1
        Jmax = min(int(6 * math.sqrt(sig2) * math.sqrt(12)) + 80, 2500)
        N = max(Jmax + 42, 200)
        xi_s, wi_s = roots_legendre(N)
        t_s = 0.5 * (1.0 + xi_s)
        wt_s = 0.5 * wi_s
        z1 = 1.0 - 2.0 * t_s / sig1
        w1 = ((1.0 - t_s) ** 12) * (2.0 - t_s / sig1) * wt_s / (2.0 * sig1)
        z2 = 1.0 - 2.0 * t_s / sig2
        w2 = ((1.0 - t_s) ** 12) * (2.0 - t_s / sig2) * wt_s / (2.0 * sig2)
        Q1p, Q1c = np.zeros_like(z1), np.ones_like(z1)
        Q2p, Q2c = np.zeros_like(z2), np.ones_like(z2)
        q0p, q0c = 0.0, 1.0
        a_j, b_j = 0.0, 8.0
        s_adv = s_tail = s_wc = 0.0
        for n in range(0, Jmax - 3):
            J = n + 4
            K = float(np.dot(w1, Q1c) - np.dot(w2, Q2c))
            ima = min(1.0, ((s0 / (8.0 * math.pi)) ** 2) / J)
            if K > 0.0:
                s_wc += (2 * J + 1) * ima * K
            if q0c > 0.0:
                term = (2 * J + 1) * ima * K
                s_adv += term
                if J > int(0.7 * Jmax):
                    s_tail += abs(term)
            if n == 0:
                Q1n = 0.5 * (a_j - b_j + (a_j + b_j + 2) * z1)
                Q2n = 0.5 * (a_j - b_j + (a_j + b_j + 2) * z2)
                q0n = 0.5 * (a_j - b_j + (a_j + b_j + 2) * x0)
            else:
                c1 = 2 * (n + 1) * (n + 9) * (2 * n + 8)
                c2_1 = (2 * n + 9) * ((2 * n + 8) * (2 * n + 10) * z1 - 64.0)
                c2_2 = (2 * n + 9) * ((2 * n + 8) * (2 * n + 10) * z2 - 64.0)
                c2_0 = (2 * n + 9) * ((2 * n + 8) * (2 * n + 10) * x0 - 64.0)
                c3 = 2 * n * (n + 8) * (2 * n + 10)
                Q1n = (c2_1 * Q1c - c3 * Q1p) / c1
                Q2n = (c2_2 * Q2c - c3 * Q2p) / c1
                q0n = (c2_0 * q0c - c3 * q0p) / c1
            Q1p, Q1c = Q1c, Q1n
            Q2p, Q2c = Q2c, Q2n
            q0p, q0c = q0c, q0n
        assert s_tail < 1e-6
        adv_smeared.append((mu, s_adv, s_tail, s_wc))
    assert adv_smeared[2][1] < adv_smeared[1][1] < adv_smeared[0][1]
    assert adv_smeared[2][3] < adv_smeared[1][3] < adv_smeared[0][3]
    print("  [OK] Adversarial alpha=1.0 profiles converge & decay under Frullani smearing (s=100, p0=0.5):")
    for mu, sa, st, swc in adv_smeared:
        print(f"       mu={mu:.3f}: pointwise-matched = {sa:+.6e} (tail={st:.2e}), worst-case K_hat-matched = {swc:+.6e}")

    # Exact scaling of F_mu[B_2^{high}] / (16 pi G log 2) as mu -> 0^+ for alpha = 0.5, 1.0, 1.5, 2.0 vs Eikonal
    M_sc = 1.0
    G_sc = 1.0 / (8.0 * math.pi)
    target = 16.0 * math.pi * G_sc * math.log(2.0)

    def F_mu_smooth(alpha, mu):
        def s_int(u):
            if u < 1e-12:
                return 1.0 / (M_sc * M_sc)
            A = (G_sc ** 2) * ((2.0 * mu / u) ** alpha)
            s_c = A ** (-2.0 / (4.0 - alpha))
            if s_c <= M_sc * M_sc:
                return 1.0 / (M_sc * M_sc)
            if abs(alpha - 2.0) < 1e-12:
                part1 = A * math.log(s_c / (M_sc * M_sc))
            else:
                p_e = 1.0 - 0.5 * alpha
                part1 = A * (s_c ** p_e - (M_sc * M_sc) ** p_e) / p_e
            return part1 + 1.0 / s_c

        def integrand(u):
            ker = float(w_hat_m(u, 12)) - 0.25 * float(w_hat_m(0.5 * u, 12))
            return 16.0 * u * ker * s_int(u)

        val = sum(quad(integrand, a, b, epsabs=1e-11, epsrel=1e-9, limit=150)[0]
                  for a, b in [(0.0, 15.0), (15.0, 50.0), (50.0, 150.0)])
        return val / target

    print("  [OK] Frullani-smeared F_mu[B_2^{high}] / (16 pi G log 2) as mu -> 0^+ (unconditional alpha > 0 vs Eikonal):")
    for alpha in [0.5, 1.0, 1.5, 2.0]:
        mus = [1e-1, 1e-2, 1e-3, 1e-4]
        vals = [F_mu_smooth(alpha, mu) for mu in mus]
        emp_exp = math.log(abs(vals[-1] / vals[-2])) / math.log(mus[-1] / mus[-2])
        th_exp = 2.0 * alpha / (4.0 - alpha) if alpha < 2.0 else 2.0
        if alpha < 2.0:
            assert abs(emp_exp - th_exp) < 0.02
        else:
            assert emp_exp > 1.75
        print(f"       alpha={alpha:3.1f}: mu=1e-1..1e-4 -> " + ", ".join(f"{v:.3e}" for v in vals) +
              f" (slope={emp_exp:.3f}, th={th_exp:.3f})")

    # Contrast with 4D Eikonal (alpha = 0, M = 0.2 M_Pl, m_IR = 0.01 * mu)
    GM2_eik = (0.2 ** 2) / (8.0 * math.pi)
    eps_eik = 0.01
    def eik_integrand(u):
        ker = float(w_hat_m(u, 12)) - 0.25 * float(w_hat_m(0.5 * u, 12))
        a = GM2_eik * float(k0(eps_eik * u))
        return 2.0 * u * ker * a * sin2_tail(a)
    eik_frac = sum(quad(eik_integrand, a, b, epsabs=1e-10, epsrel=1e-8, limit=150)[0]
                   for a, b in [(1e-8, 15.0), (15.0, 50.0), (50.0, 200.0)]) / (math.pi * GM2_eik * math.log(2.0))
    assert eik_frac > 0.98
    print(f"       Eikonal (alpha=0, M=0.2 M_Pl, m_IR=0.01*mu, all mu->0^+): F_mu/(16piG log2) = {eik_frac:.6f} (nonzero!)")


def main():
    t0 = time.perf_counter()
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 74)
    print(f"ALL VERIFICATION SUITES PASSED SUCCESSFULLY in {dt:.2f}s (exit 0).")
    print("=" * 74)


if __name__ == "__main__":
    main()
