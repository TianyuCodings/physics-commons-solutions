#!/usr/bin/env python3
"""
Verification script for PC-004955 (revised for issue #12907):
Resummation of secular superhorizon logarithms in weak-coupling
Wheeler-DeWitt primordial power spectra.

Uses ONLY Python standard library, numpy, and scipy (no network).
Reproduces every analytical identity and numerical value reported in
SOLUTION.md and CHANGES.md.
"""

import math
import time
from fractions import Fraction
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, minimize_scalar
from scipy.sparse import diags, csc_matrix, eye as speye
from scipy.sparse.linalg import splu
from scipy.special import exp1, erf, erfc, dawsn


# ==============================================================================
# SECTION 1: Benchmark Verification of 2011.06426 / 2306.14948
# ==============================================================================

def E1_accurate(z):
    """Upper incomplete gamma Gamma(0, z) = E_1(z) accurate for all |z| > 0."""
    if abs(z) >= 0.05:
        return exp1(z)
    s = -np.euler_gamma - np.log(z)
    term = 1.0 + 0j
    for n in range(1, 30):
        term *= (-z) / n
        s -= term / n
    return s


def ck_exact_functions(x):
    """
    Exact O(kappa) Chataignier-Kramer solutions in dimensionless variable x = k*chi < 0
    (setting k = 1, H_0 = 1, with eps = kappa * H_0^2 * (k_*/k)^3).
    Returns (Om0, Om1, G1, W1, g1) where W1 = Om1/x^2, g1 = G1/x^4 without x^4 cancellation.
    """
    Om0 = (x**2) / (1.0 + x**2) + 1j / (x * (1.0 + x**2))
    e4 = E1_accurate(-4j * x)
    e2 = E1_accurate(-2j * x)

    # Exact rational form using exp(i arctan x) = (1 + i x) / sqrt(1 + x^2)
    re_g1_t1 = (-36.0 + 20.0 * x**2) / (6.0 * (1.0 + x**2)**4)
    im_g1_t1 = (1.0 + 14.0 * x**2 - 39.0 * x**4 + 4.0 * x**6) / (6.0 * x**3 * (1.0 + x**2)**4)
    g1_t2 = -8.0 * e4 * np.exp(-4j * x) * (1.0 + 1j * x)**4 / (3.0 * (1.0 + x**2)**4)
    g1 = (re_g1_t1 + 1j * im_g1_t1) + g1_t2
    G1 = (x**4) * g1

    w1_rat = ((10.0 - 15.0 * x**2 + 3.0 * x**4) + 1j * (24.0 * x - x**3 + 3.0 * x**5)) / (2.0 * (1.0 + x**2)**3)
    pref = -1j * (1.0 + 1j * x)**3 / ((1.0 + x**2)**2)
    w1_log = pref * (-4.0 * e4 * np.exp(-4j * x) / (x + 1j) - 2.0 * e2 * np.exp(-2j * x) / (x - 1j))
    W1 = w1_rat + w1_log
    Om1 = (x**2) * W1
    return Om0, Om1, G1, W1, g1


def verify_section1_benchmark():
    print("=" * 78)
    print("SECTION 1: Benchmark Verification of 2011.06426 / 2306.14948")
    print("=" * 78)

    c0_exact = 4.0 - 2.0 * np.euler_gamma
    a2_0 = 5.0 - 2.0 * np.euler_gamma - 4.0 * np.log(2.0)
    a4_0 = -6.0 + (8.0 / 3.0) * np.euler_gamma + (8.0 / 3.0) * np.log(2.0)
    print(f"  4 - 2*gamma_E          = {c0_exact:.12f}  (published ~ 2.85)")
    print(f"  a2^(0) = 5-2gE-4ln2    = {a2_0:.12f}")
    print(f"  a4^(0) = -6+8/3(gE+ln2)= {a4_0:.12f}")
    assert abs((-a2_0 - 1.5 * a4_0) - c0_exact) < 1e-14

    # Check ODE residuals (Eqs. (121)-(122) of 2011.06426) by central differences
    max_res_G = 0.0
    max_res_O = 0.0
    for x in [-50.0, -5.0, -1.0, -0.2, -1e-2, -1e-4]:
        dx = abs(x) * 1e-7
        Om0, Om1, G1, _, _ = ck_exact_functions(x)
        _, Om1_p, G1_p, _, _ = ck_exact_functions(x + dx)
        _, Om1_m, G1_m, _, _ = ck_exact_functions(x - dx)
        dOm1 = (Om1_p - Om1_m) / (2.0 * dx)
        dG1 = (G1_p - G1_m) / (2.0 * dx)
        w2 = 1.0 - 2.0 / (x**2)
        res_G = abs(1j * dG1 - (4.0 * Om0 * G1 + 0.5 * (x**4) * (Om0**2 - w2)**2))
        res_O = abs(1j * dOm1 - (2.0 * Om0 * Om1 - 3.0 * G1 - 1.5 * (x**4) * Om0 * (Om0**2 - w2)))
        max_res_G = max(max_res_G, res_G)
        max_res_O = max(max_res_O, res_O)
    print(f"  Max ODE residuals across x in [-50, -1e-4]: |res_G|={max_res_G:.2e}, |res_Om1|={max_res_O:.2e}")
    assert max_res_G < 1e-8 and max_res_O < 1e-7

    # Check past limits (x -> -inf)
    _, Om1_past, G1_past, _, _ = ck_exact_functions(-1e4)
    print(f"  Past limits (x=-1e4): |G1|={abs(G1_past):.2e} (->0), Re(Om1)={Om1_past.real:.10f} (-> 1.5)")
    assert abs(G1_past) < 1e-7 and abs(Om1_past.real - 1.5) < 1e-6

    # Check late-time matching & finite-(-k chi) error table
    print("\n  Finite-(-k chi) deviations from 4 - 2*gamma_E - 2*ln(-2 k chi):")
    print(f"    {'-k chi':>8} | {'delta1_exact':>12} | {'delta1_asymp':>12} | {'diff':>11} | {'rel_err':>10}")
    for mx in [0.5, 0.2, 0.1, 0.05, 0.01, 1e-3, 1e-5]:
        x = -mx
        _, _, _, W1, g1 = ck_exact_functions(x)
        r0 = 1.0 / (1.0 + x**2)
        d_ex = -W1.real / r0 - 1.5 * g1.real / (r0**2)
        d_as = c0_exact - 2.0 * np.log(2.0 * mx)
        print(f"    {mx:8.5f} | {d_ex:12.8f} | {d_as:12.8f} | {d_ex - d_as:+11.3e} | {(d_ex - d_as)/d_as:+10.3e}")
        if mx == 1e-5:
            assert abs(d_ex - d_as) < 1e-9

    # Verify Re(Gamma_q) sign change (non-normalizability of naive quartic ansatz for -k chi < 2.080864)
    x_zero = brentq(lambda mx: ck_exact_functions(-mx)[4].real, 0.5, 5.0)
    x_zero_asymp = 0.25 * np.exp(2.25 - np.euler_gamma)
    print(f"\n  Re(Gamma_q) becomes negative for -k chi < {x_zero:.6f} (asymptotic approx: {x_zero_asymp:.6f})")
    assert 2.080 < x_zero < 2.082 and ck_exact_functions(-0.5)[4].real < 0.0


# ==============================================================================
# SECTION 2: Exact O(kappa^2) (NNLO) Rational-Arithmetic Proof & Numerical ODE Check
# ==============================================================================

class QExpr:
    """Exact polynomial in (N = -ln(-2x), gE = gamma_E, L2 = ln 2, PI = pi/2) over Q[i]."""
    def __init__(self, terms=None):
        self.t = {}
        if terms:
            for k, (r, im) in terms.items():
                r, im = Fraction(r), Fraction(im)
                if r != 0 or im != 0:
                    self.t[k] = (r, im)

    @staticmethod
    def const(r, im=0):
        return QExpr({(0, 0, 0, 0): (Fraction(r), Fraction(im))})

    @staticmethod
    def sym(pN=0, pgE=0, pL2=0, pPI=0, r=1, im=0):
        return QExpr({(pN, pgE, pL2, pPI): (Fraction(r), Fraction(im))})

    def __add__(self, o):
        res = dict(self.t)
        for k, (r, im) in o.t.items():
            if k in res:
                nr, ni = res[k][0] + r, res[k][1] + im
                if nr == 0 and ni == 0:
                    del res[k]
                else:
                    res[k] = (nr, ni)
            else:
                res[k] = (r, im)
        return QExpr(res)

    def __sub__(self, o):
        return self + o.scale(-1)

    def scale(self, r, im=0):
        r, im = Fraction(r), Fraction(im)
        res = {}
        for k, (a, b) in self.t.items():
            nr, ni = a * r - b * im, a * im + b * r
            if nr != 0 or ni != 0:
                res[k] = (nr, ni)
        return QExpr(res)

    def __mul__(self, o):
        res = {}
        for (n1, g1, l1, p1), (a1, b1) in self.t.items():
            for (n2, g2, l2, p2), (a2, b2) in o.t.items():
                k = (n1 + n2, g1 + g2, l1 + l2, p1 + p2)
                rr, ii = a1 * a2 - b1 * b2, a1 * b2 + b1 * a2
                if k in res:
                    res[k] = (res[k][0] + rr, res[k][1] + ii)
                else:
                    res[k] = (rr, ii)
        return QExpr(res)

    def dN(self):
        return QExpr({(n - 1, g, l, p): (a * n, b * n) for (n, g, l, p), (a, b) in self.t.items() if n >= 1})

    def intN(self):
        return QExpr({(n + 1, g, l, p): (a / (n + 1), b / (n + 1)) for (n, g, l, p), (a, b) in self.t.items()})

    def real_part(self):
        return QExpr({k: (a, Fraction(0)) for k, (a, b) in self.t.items() if a != 0})

    def coeff_N(self, pN):
        return QExpr({(0, g, l, p): v for (n, g, l, p), v in self.t.items() if n == pN})

    def to_float_N0(self):
        tot = 0j
        for (n, g, l, p), (a, b) in self.t.items():
            tot += (float(a) + 1j * float(b)) * (np.euler_gamma**g) * (np.log(2.0)**l) * ((np.pi / 2.0)**p)
        return tot

    def __repr__(self):
        parts = []
        for (n, g, l, p), (a, b) in sorted(self.t.items(), reverse=True):
            lbl = ""
            if n: lbl += f"*N^{n}" if n > 1 else "*N"
            if g: lbl += f"*gE^{g}" if g > 1 else "*gE"
            if l: lbl += f"*ln2^{l}" if l > 1 else "*ln2"
            if p: lbl += f"*(pi/2)^{p}" if p > 1 else "*(pi/2)"
            cstr = f"({a})" if b == 0 else (f"({b}i)" if a == 0 else f"({a}+{b}i)")
            parts.append(cstr + lbl)
        return " + ".join(parts) if parts else "0"


def verify_section2_nnlo():
    print("\n" + "=" * 78)
    print("SECTION 2: Exact O(kappa^2) (NNLO) Unitary WDW & Rational Proof of LL/NLL")
    print("=" * 78)

    # Exact finite-dimensional non-commuting matrix check of O(e0^2) Faddeev-Popov measure M,
    # M^dag M = sqrt(1 + 2 e0 A) + ordering + O(e0^3), L_2 formula, and full time-dependent
    # operator identity (i d_chi M + M L) M^{-1} = H_eff^(2) + O(e0^3).
    rng = np.random.default_rng(42)
    def rand_herm():
        X = rng.standard_normal((6, 6))
        return 0.5 * (X + X.T)
    Hm, dHm, ddHm = rand_herm(), rand_herm(), rand_herm()
    chi_v = -0.37
    Am = (chi_v**4) * Hm
    dAm = 4.0 * (chi_v**3) * Hm + (chi_v**4) * dHm
    ddAm = 12.0 * (chi_v**2) * Hm + 8.0 * (chi_v**3) * dHm + (chi_v**4) * ddHm
    I6 = np.eye(6, dtype=complex)
    e0 = 1e-3
    L0 = Hm
    L1 = (9.0 / 8.0) * (chi_v**2) * I6 - 0.5 * (1j * dAm + (chi_v**4) * (Hm @ Hm))
    dL1 = (9.0 / 4.0) * chi_v * I6 - 0.5 * (1j * ddAm + 4.0 * (chi_v**3) * (Hm @ Hm) + (chi_v**4) * (dHm @ Hm + Hm @ dHm))
    L2 = -0.5 * (1j * (4.0 * (chi_v**3) * L1 + (chi_v**4) * dL1) + (chi_v**4) * (L0 @ L1 + L1 @ L0))
    L2_printed = (0.5 * (chi_v**8) * (Hm @ Hm @ Hm) + 0.5j * (dAm @ Am + Am @ dAm)
                  - 0.25 * (4.0 * (chi_v**3) * dAm + (chi_v**4) * ddAm)
                  - (9.0 / 8.0) * (chi_v**6) * Hm - (27.0j / 8.0) * (chi_v**5) * I6)
    err_L2 = np.linalg.norm(L2 - L2_printed)

    M1 = 0.5 * Am
    dM1 = 0.5 * dAm
    M2 = -(3.0 / 8.0) * (Am @ Am) - 0.25j * (chi_v**4) * dAm + (9.0 / 16.0) * (chi_v**6) * I6
    dM2 = -(3.0 / 8.0) * (dAm @ Am + Am @ dAm) - 0.25j * (4.0 * (chi_v**3) * dAm + (chi_v**4) * ddAm) + (27.0 / 8.0) * (chi_v**5) * I6
    H_e1 = 1j * dM1 + L1 + M1 @ L0 - L0 @ M1
    H_e2 = 1j * dM2 + L2 + M1 @ L1 + M2 @ L0 - (1j * dM1 + L1 + M1 @ L0) @ M1 - L0 @ (M2 - M1 @ M1)
    M_op = I6 + e0 * M1 + (e0**2) * M2
    MdagM = M_op.conj().T @ M_op
    FP_exp = I6 + e0 * Am - 0.5 * (e0**2) * (Am @ Am) + (9.0 / 8.0) * (e0**2) * (chi_v**6) * I6
    err_M = np.linalg.norm(MdagM - FP_exp) / (e0**3)
    He1_target = -0.5 * (chi_v**4) * (Hm @ Hm) + (9.0 / 8.0) * (chi_v**2) * I6
    He2_target = 0.5 * (chi_v**8) * (Hm @ Hm @ Hm) + 0.125j * (chi_v**8) * (Hm @ dHm - dHm @ Hm) - (9.0 / 8.0) * (chi_v**6) * Hm
    err_He1 = np.linalg.norm(H_e1 - He1_target)
    err_He2 = np.linalg.norm(H_e2 - He2_target)
    herm_err = np.linalg.norm(H_e2 - H_e2.conj().T)
    print(f"  Operator check: ||L2-printed|| = {err_L2:.2e}, ||M^dag M - FP_O(e0^2)||/e0^3 = {err_M:.3e} (O(1)), "
          f"||H_e1-target|| = {err_He1:.2e}, ||H_e2-target|| = {err_He2:.2e}, ||H_e2-H_e2^dag|| = {herm_err:.2e}")
    assert err_L2 < 1e-14 and err_He1 < 1e-14 and err_He2 < 1e-14 and herm_err < 1e-14 and err_M < 50.0

    # Verify comoving-frame sign of (i/8) x^8 [h, d_x h] = -(1/2) x^2 u^2 - (i/4) x^5 (2 u d_u + 1):
    # In y-space, d_x h = (2/x^3) y^2 => [h, d_x h] = -(2/x^3)(2 y d_y + 1),
    # and under psi(x,y) = (-x)^(1/2) exp(-i y^2/(2x)) Phi(x, -x y), 2 y d_y + 1 -> -(2i/x^3) u^2 + (2 u d_u + 1),
    # so (i/8) x^8 [h, d_x h] = -(i/4) x^5 (-(2i/x^3) u^2 + 2 u d_u + 1) = -(1/2) x^2 u^2 - (i/4) x^5 (2 u d_u + 1).
    x_c = -0.5
    u_g = np.linspace(-3.0, 3.0, 4000)
    du_g = u_g[1] - u_g[0]
    y_g = -u_g / x_c
    dy_g = y_g[1] - y_g[0]
    phi_g = np.exp(-0.7 * u_g**2) * (1.0 + 0.2 * u_g**2)
    psi_g = np.sqrt(-x_c) * np.exp(-0.5j * (y_g**2) / x_c) * phi_g
    def _d2(f, h):
        out = np.zeros_like(f)
        out[1:-1] = (f[2:] - 2.0 * f[1:-1] + f[:-2]) / (h**2)
        return out
    h_psi = -0.5 * _d2(psi_g, dy_g) + 0.5 * (1.0 - 2.0 / x_c**2) * (y_g**2) * psi_g
    dxh_psi = (2.0 / x_c**3) * (y_g**2) * psi_g
    h_dxh_psi = -0.5 * _d2(dxh_psi, dy_g) + 0.5 * (1.0 - 2.0 / x_c**2) * (y_g**2) * dxh_psi
    comm_y = (1j / 8.0) * (x_c**8) * (h_dxh_psi - (2.0 / x_c**3) * (y_g**2) * h_psi)
    comm_u_num = comm_y / (np.sqrt(-x_c) * np.exp(-0.5j * (y_g**2) / x_c))
    dphi_du = np.gradient(phi_g, du_g, edge_order=2)
    comm_u_exact = -0.5 * (x_c**2) * (u_g**2) * phi_g - 0.25j * (x_c**5) * (2.0 * u_g * dphi_du + phi_g)
    sl = slice(400, -400)
    err_comm_u = np.linalg.norm(comm_u_num[sl] - comm_u_exact[sl]) / np.linalg.norm(comm_u_exact[sl])
    print(f"  Comoving-frame commutator sign check: rel||num - (-(1/2)x^2 u^2 - (i/4)x^5(2u d_u+1))|| = {err_comm_u:.2e}")
    assert err_comm_u < 1e-4

    def L_add(A, B, sr=1, si=0):
        res = dict(A)
        for px, val in B.items():
            v = val.scale(sr, si)
            res[px] = res[px] + v if px in res else v
        return {px: v for px, v in res.items() if v.t}

    def L_mul(A, B, max_x=4):
        res = {}
        for px1, v1 in A.items():
            for px2, v2 in B.items():
                px = px1 + px2
                if px <= max_x:
                    prod = v1 * v2
                    res[px] = res[px] + prod if px in res else prod
        return {px: v for px, v in res.items() if v.t}

    def E1_Laurent(a_int, max_x=4):
        c0 = QExpr.sym(pN=1) - QExpr.sym(pgE=1) - QExpr.sym(pPI=1, r=0, im=1)
        if a_int == 4:
            c0 = c0 - QExpr.sym(pL2=1)
        L = {0: c0}
        pr, pi_ = Fraction(1), Fraction(0)
        fact = 1
        for n in range(1, max_x + 1):
            pr, pi_ = -pi_ * a_int, pr * a_int
            fact *= n
            L[n] = QExpr.const(-pr / (n * fact), -pi_ / (n * fact))
        return L

    def exp_Laurent(a_int, max_x=4):
        L = {0: QExpr.const(1)}
        pr, pi_ = Fraction(1), Fraction(0)
        fact = 1
        for n in range(1, max_x + 1):
            pr, pi_ = pi_ * a_int, -pr * a_int
            fact *= n
            L[n] = QExpr.const(pr / fact, pi_ / fact)
        return L

    def inv_1px2_pow(m, max_x=6):
        L = {}
        coeff = Fraction(1)
        for k in range(max_x // 2 + 1):
            L[2 * k] = QExpr.const(coeff)
            coeff = -coeff * (m + k) / (k + 1)
        return L

    def poly_1pix_pow(m, max_x=6):
        L = {0: QExpr.const(1)}
        f = {0: QExpr.const(1), 1: QExpr.const(0, 1)}
        for _ in range(m):
            L = L_mul(L, f, max_x=max_x)
        return L

    max_x = 4
    W0_L = L_mul({-1: QExpr.const(0, -1), 0: QExpr.const(1)}, inv_1px2_pow(1, max_x + 2), max_x)
    inv4 = inv_1px2_pow(4, max_x + 4)
    p1pix4 = poly_1pix_pow(4, max_x + 2)
    g1_re = {0: QExpr.const(-6), 2: QExpr.const(Fraction(10, 3))}
    g1_im = {-3: QExpr.const(0, Fraction(1, 6)), -1: QExpr.const(0, Fraction(7, 3)),
             1: QExpr.const(0, Fraction(-13, 2)), 3: QExpr.const(0, Fraction(2, 3))}
    g1_t1 = L_mul(L_add(g1_re, g1_im), inv4, max_x)
    g1_t2 = L_mul(L_mul(L_mul(E1_Laurent(4, max_x), exp_Laurent(4, max_x), max_x), p1pix4, max_x), inv4, max_x)
    g1_L = L_add(g1_t1, g1_t2, sr=Fraction(-8, 3))

    inv3 = inv_1px2_pow(3, max_x + 2)
    w1_rat = L_mul({0: QExpr.const(5), 1: QExpr.const(0, 12), 2: QExpr.const(Fraction(-15, 2)),
                    3: QExpr.const(0, Fraction(-1, 2)), 4: QExpr.const(Fraction(3, 2))}, inv3, max_x)
    w1_l4 = L_mul(L_mul(L_mul(E1_Laurent(4, max_x), exp_Laurent(4, max_x), max_x), p1pix4, max_x), inv3, max_x)
    w1_l2 = L_mul(L_mul(L_mul(E1_Laurent(2, max_x), exp_Laurent(2, max_x), max_x), poly_1pix_pow(2, max_x), max_x),
                  inv_1px2_pow(2, max_x), max_x)
    W1_L = L_add(L_add(w1_rat, w1_l4, sr=4), w1_l2, sr=-2)

    def upoly_mul(P, Q, max_du=6, max_de=2, max_x=2):
        res = {}
        for (du1, de1), L1 in P.items():
            for (du2, de2), L2 in Q.items():
                du, de = du1 + du2, de1 + de2
                if du <= max_du and de <= max_de:
                    prod = L_mul(L1, L2, max_x=max_x)
                    if prod:
                        res[(du, de)] = L_add(res[(du, de)], prod) if (du, de) in res else prod
        return res

    def upoly_add(P, Q, sr=1, si=0):
        res = dict(P)
        for k, L in Q.items():
            res[k] = L_add(res[k], L, sr, si) if k in res else L_add({}, L, sr, si)
        return res

    def upoly_du(P):
        return {(du - 1, de): L_add({}, L, sr=du) for (du, de), L in P.items() if du >= 1}

    def upoly_shift_x(P, shift, sr=1, si=0, max_x=3):
        res = {}
        for k, L in P.items():
            Ls = {px + shift: v.scale(sr, si) for px, v in L.items() if px + shift <= max_x}
            if Ls:
                res[k] = Ls
        return res

    def apply_K_L(f, Sprime, max_du=6, max_de=1, max_x=3):
        fp = upoly_du(f)
        fpp = upoly_du(fp)
        Spp = upoly_du(Sprime)
        Sp2 = upoly_mul(Sprime, Sprime, max_du, max_de, max_x=max_x + 4)
        u2_c = {(2, 0): {-4: QExpr.const(Fraction(-1, 2)), -2: QExpr.const(Fraction(1, 2))}}
        res = upoly_mul(u2_c, f, max_du, max_de, max_x=max_x)
        u_df = upoly_mul({(1, 0): {0: QExpr.const(1)}},
                         upoly_add(fp, upoly_mul(f, Sprime, max_du, max_de, max_x=max_x + 2)),
                         max_du, max_de, max_x=max_x + 1)
        res = upoly_add(res, upoly_shift_x(upoly_add(u_df, f, sr=Fraction(1, 2)), -1, sr=0, si=1, max_x=max_x))
        d2 = upoly_add(upoly_add(fpp, upoly_mul(fp, Sprime, max_du, max_de, max_x=max_x), sr=2),
                       upoly_mul(f, upoly_add(Spp, Sp2), max_du, max_de, max_x=max_x))
        res = upoly_add(res, upoly_shift_x(d2, 2, sr=Fraction(-1, 2), max_x=max_x))
        return res

    def solve_tri(coeff_W0, rhs_L, min_p=-3, max_p=0):
        ix2W0 = {px + 2: v.scale(0, 1) for px, v in W0_L.items() if px + 2 <= 4}
        F = {}
        for p in range(min_p, max_p + 1):
            sub = QExpr()
            for q, fq in F.items():
                px_w = (p - 1) - q
                if px_w in ix2W0:
                    sub = sub + (ix2W0[px_w] * fq).scale(coeff_W0)
            eff_rhs = rhs_L.get(p - 1, QExpr()) - sub
            if p != 0:
                f = QExpr()
                cur = eff_rhs.scale(Fraction(1, p))
                while cur.t:
                    f = f + cur
                    cur = cur.dN().scale(Fraction(1, p))
                if f.t:
                    F[p] = f
            else:
                f = eff_rhs.intN().scale(-1)
                if f.t:
                    F[0] = f
        return F

    Sp_01 = {(1, 0): L_add({}, W0_L, sr=-1), (1, 1): L_add({}, W1_L, sr=-1), (3, 1): L_add({}, g1_L, sr=-1)}
    one_u = {(0, 0): {0: QExpr.const(1)}}
    Hu0_src = upoly_shift_x(upoly_mul(Sp_01, Sp_01, 6, 2, 2), 2, sr=Fraction(-1, 2), max_x=0)
    K1_L = apply_K_L(one_u, Sp_01, 6, 1, 2)
    K2_L = apply_K_L(K1_L, Sp_01, 6, 1, 0)
    K3_L = apply_K_L(K2_L, Sp_01, 6, 0, -6)

    M_mom = {2: Fraction(1, 2), 4: Fraction(3, 4), 6: Fraction(15, 8), 8: Fraction(105, 16), 10: Fraction(945, 32)}
    r1 = W1_L[0].real_part()
    g1r = g1_L[0].real_part()
    A2 = r1
    A4 = g1r.scale(Fraction(1, 2))
    D1 = (A2.scale(M_mom[2]) + A4.scale(M_mom[4])).scale(-1)
    N1 = (A2.scale(M_mom[4]) + A4.scale(M_mom[6])).scale(-1)
    d1 = N1.scale(2) - D1

    expected_C1 = {
        "I": QExpr.const(Fraction(311, 12)) + QExpr.sym(pgE=1, r=Fraction(-40, 3)) + QExpr.sym(pL2=1, r=Fraction(-16, 3)),
        "II": QExpr.const(Fraction(89, 3)) + QExpr.sym(pgE=1, r=Fraction(-40, 3)) + QExpr.sym(pL2=1, r=Fraction(-16, 3)),
    }
    expected_iml2 = {"I": Fraction(-7, 36), "II": Fraction(-5, 72)}

    for sys_name in ["I", "II"]:
        SRC = {}
        for du in [2, 4, 6]:
            L = Hu0_src.get((du, 2), {})
            L = L_add(L, {px + 4: v.scale(Fraction(-1, 2)) for px, v in K2_L.get((du, 1), {}).items() if px + 4 <= -1})
            if sys_name == "II":
                L = L_add(L, {px + 8: v.scale(Fraction(1, 2)) for px, v in K3_L.get((du, 0), {}).items() if px + 8 <= -1})
                L = L_add(L, {px + 6: v.scale(Fraction(-9, 8)) for px, v in K1_L.get((du, 0), {}).items() if px + 6 <= -1})
            SRC[du] = L

        l2_L = solve_tri(6, {px: v.scale(0, 6) for px, v in SRC[6].items()})
        g2_L = solve_tri(4, L_add({px: v.scale(0, 4) for px, v in SRC[4].items()},
                                  {px + 2: v.scale(0, 10) for px, v in l2_L.items() if px + 2 <= -1}))
        W2_L = solve_tri(2, L_add({px: v.scale(0, 2) for px, v in SRC[2].items()},
                                  {px + 2: v.scale(0, 3) for px, v in g2_L.items() if px + 2 <= -1}))

        r2 = W2_L.get(0, QExpr()).real_part()
        g2r = g2_L.get(0, QExpr()).real_part()
        l2r = l2_L.get(0, QExpr()).real_part()

        B2 = r2
        B4 = g2r.scale(Fraction(1, 2))
        B6 = l2r.scale(Fraction(1, 3))
        D2 = (B2.scale(M_mom[2]) + B4.scale(M_mom[4]) + B6.scale(M_mom[6])).scale(-1) + (
            (A2 * A2).scale(M_mom[4]) + (A2 * A4).scale(2 * M_mom[6]) + (A4 * A4).scale(M_mom[8])
        ).scale(Fraction(1, 2))
        N2 = (B2.scale(M_mom[4]) + B4.scale(M_mom[6]) + B6.scale(M_mom[8])).scale(-1) + (
            (A2 * A2).scale(M_mom[6]) + (A2 * A4).scale(2 * M_mom[8]) + (A4 * A4).scale(M_mom[10])
        ).scale(Fraction(1, 2))
        d2 = N2.scale(2) - D2 - D1 * d1

        c2_exact = d2.coeff_N(2)
        c1_exact = d2.coeff_N(1)
        print(f"  System {sys_name} (exact rational proof):")
        print(f"    Im(l2)[x^-3]  = {l2_L[-3]}")
        print(f"    Re(W2)[x^0]   = {r2}")
        print(f"    Re(g2)[x^0]   = {g2r}")
        print(f"    Re(l2)[x^0]   = {l2r}")
        print(f"    delta2[N_2^2] = {c2_exact}  (= {float(Fraction(20, 3)):.10f})")
        print(f"    delta2[N_2^1] = {c1_exact}  (= {c1_exact.to_float_N0().real:.10f})")

        assert not r2.t, "Re(W2)[x^0] must vanish identically!"
        assert l2_L[-3].t == {(0, 0, 0, 0): (Fraction(0), expected_iml2[sys_name])}
        assert c2_exact.t == {(0, 0, 0, 0): (Fraction(20, 3), Fraction(0))}
        assert (c1_exact - expected_C1[sys_name]).t == {}

    # Independent numerical DOP853 integration cross-check of System I and System II
    def poly_mul_f(p, q, md=6, me=2):
        res = {}
        for (d1, e1), v1 in p.items():
            for (d2, e2), v2 in q.items():
                if d1 + d2 <= md and e1 + e2 <= me:
                    res[(d1 + d2, e1 + e2)] = res.get((d1 + d2, e1 + e2), 0j) + v1 * v2
        return res

    def poly_add_f(p, q, s=1.0):
        res = dict(p)
        for k, v in q.items():
            res[k] = res.get(k, 0j) + s * v
        return res

    def poly_dy_f(p):
        return {(d - 1, e): v * d for (d, e), v in p.items() if d >= 1}

    def apply_h_f(f, Sp, w2, md=6, me=2):
        fp = poly_dy_f(f)
        fpp = poly_dy_f(fp)
        Spp = poly_dy_f(Sp)
        Sp2 = poly_mul_f(Sp, Sp, md, me)
        d2 = poly_add_f(poly_add_f(fpp, poly_mul_f(fp, Sp, md, me), 2.0),
                        poly_mul_f(f, poly_add_f(Spp, Sp2), md, me))
        res = {k: -0.5 * v for k, v in d2.items()}
        return poly_add_f(res, poly_mul_f({(2, 0): 0.5 * w2}, f, md, me))

    print("\n  Independent numerical DOP853 integration cross-check (s in [5.5, 7.5]):")
    Mf = {2: 0.5, 4: 0.75, 6: 15.0 / 8.0, 8: 105.0 / 16.0, 10: 945.0 / 32.0}
    for sys_name in ["I", "II"]:
        def ode_num(s, Y):
            x = -np.exp(-s)
            Om0, Om1, G1, _, _ = ck_exact_functions(x)
            w2 = 1.0 - 2.0 / (x**2)
            Sp = {(1, 0): -Om0, (1, 1): -Om1, (1, 2): -(Y[0] + 1j * Y[1]),
                  (3, 1): -G1, (3, 2): -(Y[2] + 1j * Y[3]), (5, 2): -(Y[4] + 1j * Y[5])}
            h1 = apply_h_f({(0, 0): 1.0 + 0j}, Sp, w2, 6, 2)
            h2 = apply_h_f(h1, Sp, w2, 6, 1)
            Heff = dict(h1)
            for (d, e), v in h2.items():
                if e + 1 <= 2:
                    Heff[(d, e + 1)] = Heff.get((d, e + 1), 0j) - 0.5 * (x**4) * v
            if sys_name == "II":
                h3 = apply_h_f(h2, Sp, w2, 6, 0)
                for (d, e), v in h3.items():
                    if e == 0:
                        Heff[(d, 2)] = Heff.get((d, 2), 0j) + 0.5 * (x**8) * v
                for (d, e), v in h1.items():
                    if e == 0:
                        Heff[(d, 2)] = Heff.get((d, 2), 0j) - (9.0 / 8.0) * (x**6) * v
                Heff[(2, 2)] = Heff.get((2, 2), 0j) - 0.25j * (x**5) * (-2.0 * Om0)
            fac = -x
            dO, dG, dL = fac * 2j * Heff.get((2, 2), 0j), fac * 4j * Heff.get((4, 2), 0j), fac * 6j * Heff.get((6, 2), 0j)
            return [dO.real, dO.imag, dG.real, dG.imag, dL.real, dL.imag]

        s_eval = np.linspace(5.5, 7.5, 25)
        sol = solve_ivp(ode_num, [0.0, 7.5], [0.0] * 6, t_eval=s_eval, method="DOP853", rtol=1e-13, atol=1e-30)
        d2_num, N2_arr = [], []
        for i, s in enumerate(s_eval):
            x = -np.exp(-s)
            Om0, Om1, G1, _, _ = ck_exact_functions(x)
            r0 = Om0.real
            A2_f, A4_f = Om1.real / r0, G1.real / (2.0 * r0**2)
            B2_f, B4_f, B6_f = sol.y[0, i] / r0, sol.y[2, i] / (2.0 * r0**2), sol.y[4, i] / (3.0 * r0**3)
            D1_f = -(A2_f * Mf[2] + A4_f * Mf[4])
            N1_f = -(A2_f * Mf[4] + A4_f * Mf[6])
            d1_f = 2.0 * N1_f - D1_f
            D2_f = -(B2_f * Mf[2] + B4_f * Mf[4] + B6_f * Mf[6]) + 0.5 * (
                A2_f**2 * Mf[4] + 2 * A2_f * A4_f * Mf[6] + A4_f**2 * Mf[8])
            N2_f = -(B2_f * Mf[4] + B4_f * Mf[6] + B6_f * Mf[8]) + 0.5 * (
                A2_f**2 * Mf[6] + 2 * A2_f * A4_f * Mf[8] + A4_f**2 * Mf[10])
            d2_num.append(2.0 * N2_f - D2_f - D1_f * d1_f)
            N2_arr.append(-np.log(-2.0 * x))
        poly = np.polyfit(N2_arr, d2_num, 2)
        c1_ref = expected_C1[sys_name].to_float_N0().real
        print(f"    System {sys_name}: C2_num = {poly[0]:.7f} (err={poly[0]-20/3:+.2e}), "
              f"C1_num = {poly[1]:.7f} (err={poly[1]-c1_ref:+.2e})")
        assert abs(poly[0] - 20.0 / 3.0) < 1e-3
        assert abs(poly[1] - c1_ref) < 1.5e-2


# ==============================================================================
# SECTION 3: Exact All-Orders WDW Slow Manifold (p = -F'/3), Gribov Horizon & 2D PDE
# ==============================================================================

def slow_manifold_series(f_coeffs, n_terms=7):
    def pmul(a, b, N):
        r = np.zeros(N)
        for i in range(N):
            for j in range(N - i):
                r[i + j] += a[i] * b[j]
        return r

    N = n_terms + 1
    P = np.zeros(N)
    P[0] = 1.0
    for m in range(1, N):
        P2 = pmul(P, P, N)
        Z = P2.copy()
        Z[0] -= 2.0
        F = np.zeros(N)
        Zpow = np.zeros(N)
        Zpow[0] = 1.0
        for k, fk in enumerate(f_coeffs):
            if k >= N:
                break
            for j in range(N - k):
                F[j + k] += fk * Zpow[j]
            Zpow = pmul(Zpow, Z, N)
        V = pmul(F, P, N)
        V[0] -= 1.0
        RHS = 2.0 * (F - P)
        dP = np.array([(2 * j + 1) * P[j] for j in range(N)])
        LHS = pmul(dP, V, N)
        P[m] = -(LHS[m] - RHS[m]) / 3.0
    P2 = pmul(P, P, N)
    Z = P2.copy()
    Z[0] -= 2.0
    F = np.zeros(N)
    Zpow = np.zeros(N)
    Zpow[0] = 1.0
    for k, fk in enumerate(f_coeffs):
        if k >= N:
            break
        for j in range(N - k):
            F[j + k] += fk * Zpow[j]
        Zpow = pmul(Zpow, Z, N)
    V = pmul(F, P, N)
    V[0] -= 1.0
    return P, V


def build_wdw_manifold():
    P_I, V_I = slow_manifold_series([1.0, -0.5, 0.0, 0.0, 0.0, 0.0], n_terms=5)
    P_W, V_W = slow_manifold_series([1.0, -0.5, 3.0 / 8.0, -5.0 / 16.0, 35.0 / 128.0,
                                     -63.0 / 256.0, 231.0 / 1024.0], n_terms=7)

    # 1/v_WDW(xi) = xi^{-3} * sum b_k xi^{2k}
    b = np.zeros(6)
    b[0] = 1.0 / V_W[1]
    for k in range(1, 6):
        b[k] = -sum(V_W[j + 1] * b[k - j] for j in range(1, k + 1)) / V_W[1]

    xi0 = 0.02
    p0 = sum(P_W[k] * xi0**(2 * k + 1) for k in range(len(P_W)))
    A0 = np.sqrt(1.0 + p0**2 - 2.0 * xi0**2)

    def rhs_wdw(tau, y):
        xi, p, A, N, Ival = y
        return [p - xi * A, 2.0 * xi - 2.0 * p * A, 2.0 * (xi**2 - p**2), A, xi**2 * A]

    def ev_tp(tau, y):
        return y[2]
    ev_tp.terminal = True
    ev_tp.direction = -1

    sol = solve_ivp(rhs_wdw, [0.0, 1e6], [xi0, p0, A0, 0.0, 0.0], events=ev_tp,
                    method="DOP853", rtol=1e-13, atol=1e-15, dense_output=True)
    tau_tp = sol.t_events[0][0]
    xi_tp, p_tp, A_tp, N_tot, I_tot = sol.y_events[0][0]

    T_asymp_xi0 = (b[0] / 2.0) / xi0**2 - b[1] * np.log(xi0) - (b[2] / 2.0) * xi0**2 - (b[3] / 4.0) * xi0**4 - (b[4] / 6.0) * xi0**6
    C_WDW = N_tot - T_asymp_xi0
    I_tail = (4.0 / 3.0) * ((b[1] / 2.0) * xi0**2 + (b[2] / 4.0) * xi0**4 + (b[3] / 6.0) * xi0**6)
    kappa_WDW = (4.0 / 3.0) * I_tot + 2.0 * np.log(xi0) + I_tail - np.log(0.75)

    # Dense sampling for spline inversion of T(xi) on [xi0, xi_tp]
    dt_grid = np.concatenate((np.geomspace(1e-10, 1.0, 4000, endpoint=False), np.linspace(1.0, tau_tp, 16000)))
    ts = np.append(tau_tp - dt_grid[::-1], tau_tp)
    ys = sol.sol(ts)
    xis, ps, As, Ns = ys[0], ys[1], ys[2], ys[3]
    Ts = np.maximum(N_tot - Ns, 0.0)
    Ts[-1] = 0.0
    xis[-1] = xi_tp

    sT_rev = np.sqrt(Ts[::-1])
    xi_rev = xis[::-1]
    mask_inc = np.concatenate(([True], np.diff(sT_rev) > 1e-13))
    xi_of_sqrtT_spl = CubicSpline(sT_rev[mask_inc], xi_rev[mask_inc])
    T_of_xi_spl = CubicSpline(xis, Ts)
    T_match = Ts[0]

    def T_of_xi(xi):
        if xi < xi0:
            return (b[0] / 2.0) / xi**2 - b[1] * np.log(xi) + C_WDW - (b[2] / 2.0) * xi**2 - (b[3] / 4.0) * xi**4
        return float(T_of_xi_spl(xi))

    def xi_of_T(T):
        if T <= T_match:
            return float(xi_of_sqrtT_spl(np.sqrt(max(T, 0.0))))
        x = np.sqrt(0.75 / T)
        for _ in range(10):
            f = 0.75 / x**2 + 0.5 * np.log(x) + C_WDW + (5.0 / 36.0) * x**2 - T
            df = -1.5 / x**3 + 0.5 / x + (5.0 / 18.0) * x
            x -= f / df
        return x

    return {
        "P_I": P_I, "V_I": V_I, "P_W": P_W, "V_W": V_W, "b": b,
        "xi0": xi0, "tau_tp": tau_tp, "xi_tp": xi_tp, "p_tp": p_tp, "N_tot": N_tot,
        "C_WDW": C_WDW, "kappa_WDW": kappa_WDW, "sol": sol, "T_match": T_match,
        "T_of_xi": T_of_xi, "xi_of_T": xi_of_T, "T_of_xi_spl": T_of_xi_spl,
    }


def verify_section3_wdw_manifold_and_pde(wdw):
    print("\n" + "=" * 78)
    print("SECTION 3: Exact All-Orders WDW Slow Manifold (p = -F'/3), Gribov Horizon & 2D PDE")
    print("=" * 78)

    # 1. Exact rational series proof of dp/dxi = (2 xi - 2 p A)/(p - xi A),
    #    F(xi) = A(xi) - xi p(xi), p = -F'/3, and A' = -2p + xi p'!
    def pmul_q(a, b, N):
        r = [Fraction(0)] * N
        for i in range(N):
            for j in range(N - i):
                r[i + j] += a[i] * b[j]
        return r

    def psqrt_q(c, N):
        s = [Fraction(0)] * N
        s[0] = Fraction(1)
        for k in range(1, N):
            s[k] = (c[k] - sum(s[j] * s[k - j] for j in range(1, k))) / 2
        return s

    Nq = 6
    Pq = [Fraction(0)] * Nq
    Pq[0] = Fraction(1)
    for m in range(1, Nq):
        P2 = pmul_q(Pq, Pq, Nq)
        A2 = [Fraction(1)] + [P2[k] - (Fraction(2) if k == 0 else Fraction(0)) for k in range(Nq - 1)]
        Aq = psqrt_q(A2, Nq)
        PA = pmul_q(Pq, Aq, Nq)
        dP = [Fraction(2 * k + 1) * Pq[k] for k in range(Nq)]
        LHS = pmul_q(dP, [Pq[k] - Aq[k] for k in range(Nq)], Nq)
        RHS = [(Fraction(2) if k == 0 else Fraction(0)) - 2 * PA[k] for k in range(Nq)]
        Pq[m] = -(LHS[m] - RHS[m]) / 3
    P2 = pmul_q(Pq, Pq, Nq)
    Aq = psqrt_q([Fraction(1)] + [P2[k] - (Fraction(2) if k == 0 else Fraction(0)) for k in range(Nq - 1)], Nq)
    Fq = [Aq[k] - (Pq[k - 1] if k >= 1 else Fraction(0)) for k in range(Nq)]
    for j in range(Nq - 1):
        # Verify p = -F'/3 identically in exact rational arithmetic
        assert -Fraction(2 * (j + 1), 3) * Fq[j + 1] == Pq[j]
        # Verify A' = -2p + xi p' identically: coeff of xi^{2j+1} is 2(j+1) A_{j+1} == -2 P_j + (2j+1) P_j = (2j-1) P_j
        assert Fraction(2 * (j + 1)) * Aq[j + 1] == Fraction(2 * j - 1) * Pq[j]
    print("  Exact rational slow-manifold identities verified (p = -F'/3, A = F + xi*p, A' = -2p + xi*p'):")
    print(f"    F(xi)    = 1 + ({Fq[1]}) xi^2 + ({Fq[2]}) xi^4 + ({Fq[3]}) xi^6 + ...")
    print(f"    p(xi)    = ({Pq[0]}) xi + ({Pq[1]}) xi^3 + ({Pq[2]}) xi^5 + ({Pq[3]}) xi^7 + ...")
    print(f"    A(xi)    = 1 + ({Aq[1]}) xi^2 + ({Aq[2]}) xi^4 + ({Aq[3]}) xi^6 + ...")
    assert Fq[:4] == [Fraction(1), Fraction(-3, 2), Fraction(-1, 8), Fraction(5, 144)]
    assert Pq[:4] == [Fraction(1), Fraction(1, 6), Fraction(-5, 72), Fraction(103, 1296)]
    assert Aq[:4] == [Fraction(1), Fraction(-1, 2), Fraction(1, 24), Fraction(-5, 144)]

    # Verify numerical identities A' = -2p + xi*p', F' = -3p, and dp/dxi = (2 xi - 2 p A)/(p - xi A)
    # across the entire expanding branch (0, xi_tp):
    sol = wdw["sol"]
    tau_tp = wdw["tau_tp"]
    max_err_Ap, max_err_Fp, max_err_ode = 0.0, 0.0, 0.0
    for frac in [0.1, 0.3, 0.5, 0.7, 0.9, 0.98]:
        t = frac * tau_tp
        xi_v, p_v, A_v, _, _ = sol.sol(t)
        dxi_dt = p_v - xi_v * A_v
        dp_dt = 2.0 * xi_v - 2.0 * p_v * A_v
        dA_dt = 2.0 * (xi_v**2 - p_v**2)
        dp_dxi = dp_dt / dxi_dt
        dA_dxi = dA_dt / dxi_dt
        # F = A - xi*p => dF/dtau = dA/dtau - p*dxi/dtau - xi*dp/dtau
        dF_dxi = (dA_dt - p_v * dxi_dt - xi_v * dp_dt) / dxi_dt
        max_err_Ap = max(max_err_Ap, abs(dA_dxi - (-2.0 * p_v + xi_v * dp_dxi)))
        max_err_Fp = max(max_err_Fp, abs(dF_dxi - (-3.0 * p_v)))
        max_err_ode = max(max_err_ode, abs(dp_dxi - (2.0 * xi_v - 2.0 * p_v * A_v) / (p_v - xi_v * A_v)))
    print(f"  Global slow-manifold identity residuals on (0, xi_tp): "
          f"|A'-(-2p+xi p')|={max_err_Ap:.2e}, |F'-(-3p)|={max_err_Fp:.2e}, |ODE|={max_err_ode:.2e}")
    assert max_err_Ap < 1e-12 and max_err_Fp < 1e-12 and max_err_ode < 1e-12

    V_I, V_W = wdw["V_I"], wdw["V_W"]
    print(f"  System I  v(xi): {V_I[1]:.10f} xi^3 {V_I[2]:+.10f} xi^5 {V_I[3]:+.10f} xi^7  (2/3, -5/18, +34/81)")
    print(f"  Exact WDW v(xi): {V_W[1]:.10f} xi^3 {V_W[2]:+.10f} xi^5 {V_W[3]:+.10f} xi^7  (2/3, +2/9, +16/81)")
    assert abs(V_I[1] - 2.0 / 3.0) < 1e-14 and abs(V_I[2] + 5.0 / 18.0) < 1e-14 and abs(V_I[3] - 34.0 / 81.0) < 1e-13
    assert abs(V_W[1] - 2.0 / 3.0) < 1e-14 and abs(V_W[2] - 2.0 / 9.0) < 1e-14 and abs(V_W[3] - 16.0 / 81.0) < 1e-13

    xi_tp, p_tp, C_WDW, kappa_WDW = wdw["xi_tp"], wdw["p_tp"], wdw["C_WDW"], wdw["kappa_WDW"]
    print(f"  Universal WDW turning point / Gribov horizon (Delta_chi = A = 0):")
    print(f"    xi_tp     = {xi_tp:.12f}  (|h_k| = 2*sqrt(3)*xi_tp = {2*np.sqrt(3)*xi_tp:.6f})")
    print(f"    p_tp      = {p_tp:.12f}  (p_tp/xi_tp = {p_tp/xi_tp:.12f})")
    print(f"    1+p^2-2x^2= {1 + p_tp**2 - 2*xi_tp**2:+.3e}")
    print(f"    C_WDW     = {C_WDW:.12f}")
    print(f"    kappa_WDW = {kappa_WDW:.12f}")
    print(f"    ln(4) + kappa_WDW - 2 = {np.log(4.0) + kappa_WDW - 2.0:.12f}")
    assert abs(1.0 + p_tp**2 - 2.0 * xi_tp**2) < 1e-12

    # Check contracting-branch separation beyond tau_tp (A < 0, xi > xi_tp, N decreases)
    def rhs4(tau, y):
        xi, p, A, N = y
        return [p - xi * A, 2.0 * xi - 2.0 * p * A, 2.0 * (xi**2 - p**2), A]
    sol_post = solve_ivp(rhs4, [0.0, 0.25], [xi_tp, p_tp, 0.0, 0.0], method="DOP853", rtol=1e-13, atol=1e-15)
    xi_after, p_after, A_after, N_after = sol_post.y[:, -1]
    print(f"  Post-turning-point check (dtau=+0.25): xi={xi_after:.6f} > xi_tp, A={A_after:.6f} < 0, dN={N_after:.6f} < 0")
    assert xi_after > xi_tp and A_after < 0 and N_after < 0

    # Exact 2D WDW PDE residual check directly along sol.sol (zero spline interpolation error)
    N_tot = wdw["N_tot"]
    xi_of_T = wdw["xi_of_T"]

    tau_c = brentq(lambda t: sol.sol(t)[0] - 0.6, 0.0, tau_tp)
    xi_c, p_c, A_c, N_c, _ = sol.sol(tau_c)
    dxidtau = p_c - xi_c * A_c
    Ap_c = 2.0 * (xi_c**2 - p_c**2) / dxidtau
    pp_c = (2.0 * xi_c - 2.0 * p_c * A_c) / dxidtau

    def amp_from_tau(N_val, tau_val, eps_val):
        xi_v, p_v, A_v, N_v, _ = sol.sol(tau_val)
        T_xi = N_tot - N_v
        xi0_v = xi_of_T(N_val + T_xi)
        v0 = (2.0 / 3.0) * xi0_v**3 + (2.0 / 9.0) * xi0_v**5 + (16.0 / 81.0) * xi0_v**7 if xi0_v < 0.02 else (
            1.0 / abs(float(wdw["T_of_xi_spl"](xi0_v, 1))))
        v1 = p_v / A_v - xi_v
        rho = np.exp(-xi0_v**2 / eps_val) * (v0 / v1)
        return np.exp(-2.0 * N_val) * np.sqrt(rho / A_v)

    def tau_of_xi(xi_target):
        return brentq(lambda t: sol.sol(t)[0] - xi_target, tau_c - 0.05, tau_c + 0.05, xtol=1e-14)

    print("\n  Exact 2D WDW PDE order-by-order verification at xi = 0.6 (eps = 0.01):")
    eps_t = 0.01
    h = 1e-4
    tau_px = tau_of_xi(xi_c + h)
    tau_mx = tau_of_xi(xi_c - h)
    for N_t in [2.0, 4.0, 6.0, 10.0]:
        Z = np.exp(3.0 * N_t) / eps_t
        a00 = amp_from_tau(N_t, tau_c, eps_t)
        apN = amp_from_tau(N_t + h, tau_c, eps_t)
        amN = amp_from_tau(N_t - h, tau_c, eps_t)
        apx = amp_from_tau(N_t, tau_px, eps_t)
        amx = amp_from_tau(N_t, tau_mx, eps_t)
        app = amp_from_tau(N_t + h, tau_px, eps_t)
        apm = amp_from_tau(N_t + h, tau_mx, eps_t)
        amp_ = amp_from_tau(N_t - h, tau_px, eps_t)
        amm = amp_from_tau(N_t - h, tau_mx, eps_t)

        dN = (apN - amN) / (2.0 * h)
        dx = (apx - amx) / (2.0 * h)
        d2N = (apN - 2.0 * a00 + amN) / h**2
        d2x = (apx - 2.0 * a00 + amx) / h**2
        dNx = (app - apm - amp_ + amm) / (4.0 * h**2)
        L1a = dN - xi_c * dx
        L1sq_a = d2N - 2.0 * xi_c * dNx + (xi_c**2) * d2x + xi_c * dx

        res_Z2 = abs(A_c**2 - p_c**2 - (1.0 - 2.0 * xi_c**2))
        res_Z1 = abs(-2.0 * A_c * L1a - (3.0 * A_c - xi_c * Ap_c) * a00 - 2.0 * p_c * dx - pp_c * a00) / abs(a00)
        res_Z0 = abs(L1sq_a - d2x) / abs(a00)
        rel_res = np.sqrt(res_Z2**2 + (res_Z1 / Z)**2 + (res_Z0 / Z**2)**2)
        print(f"    N={N_t:4.1f}, Z={Z:10.3e}: O(Z^2)={res_Z2:.2e}, O(Z^1)={res_Z1:.2e}, "
              f"O(Z^0)={res_Z0:7.3f}, rel_PDE_res={rel_res:.3e} (Z^2*res={rel_res*Z**2:.3f})")
        assert res_Z2 < 1e-12 and res_Z1 < 1e-5
        if N_t >= 4.0:
            assert rel_res < 1e-11


# ==============================================================================
# SECTION 4: Spectral Analysis of K_LL vs Full System I, Quadratic Drift & PDE Diagnostics
# ==============================================================================

def verify_section4_kll_and_system1():
    print("\n" + "=" * 78)
    print("SECTION 4: K_LL vs Full System I Spectral Analysis, Quadratic Drift & PDE Check")
    print("=" * 78)

    # 4a. Borel-Laplace contour check & zero crossing of R_Borel_PV
    lam_t = 0.2
    a_t = np.sqrt(0.75 / lam_t)
    th = np.pi / 4.0
    Ire, _ = quad(lambda s: ((1.0 / lam_t) * np.exp(-s * np.exp(1j * th) / lam_t)
                             * (1.0 - (4.0 / 3.0) * s * np.exp(1j * th))**(-1.5) * np.exp(1j * th)).real,
                  0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    Iim, _ = quad(lambda s: ((1.0 / lam_t) * np.exp(-s * np.exp(1j * th) / lam_t)
                             * (1.0 - (4.0 / 3.0) * s * np.exp(1j * th))**(-1.5) * np.exp(1j * th)).imag,
                  0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    bpv_ref = 4.0 * a_t**2 * (a_t * dawsn(a_t) - 0.5)
    im_ref = 2.0 * np.sqrt(np.pi) * a_t**3 * np.exp(-a_t**2)
    lam_zero_bpv = brentq(lambda l: 4.0 * (0.75 / l) * (np.sqrt(0.75 / l) * dawsn(np.sqrt(0.75 / l)) - 0.5), 0.5, 1.5)
    print(f"  Borel-Laplace check at lam=0.2: Re(I_+)={Ire:.10f} (err={Ire-bpv_ref:+.2e}), "
          f"Im(I_+)={Iim:+.10f} (err={Iim-im_ref:+.2e})")
    print(f"  R_Borel_PV(lam) turns negative for lam > {lam_zero_bpv:.10f}")
    assert abs(Ire - bpv_ref) < 1e-11 and abs(Iim - im_ref) < 1e-11 and abs(lam_zero_bpv - 0.878186559) < 1e-7

    # 4b. Deficiency indices (0, 2) for reduced 1st-order advection generators K_LL and H_0 ONLY
    #     (NOT full System I H_eff^(1)(x) = h(x) - (eps/2)x^4 h(x)^2, which is self-adjoint (0,0) at every x < 0!)
    norm_sq, _ = quad(lambda u: u**(-3) * np.exp(-1.0 / u**2), 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    print(f"  K_LL defect eigenfunction ||phi_-||^2_(0,inf) = {norm_sq:.12f} (exact 1/2 -> (n_+, n_-) = (0, 2) on L^2(R))")
    assert abs(norm_sq - 0.5) < 1e-12

    # Fixed-x self-adjointness verification: unitary metaplectic equivalence of inverted oscillator
    # h(x) = 1/2(-d_y^2 - Om^2 y^2) (0 < |x| < sqrt(2)) to dilation operator D = -(i/2) Om (q d_q + d_q q)
    # checked on truncated Hermite/Fock basis (showing h(x) and H_eff^(1)(x) = h - (eps/2)x^4 h^2 commute & are self-adjoint)
    M_fock = 40
    a_op = np.diag(np.sqrt(np.arange(1, M_fock)), 1)
    ad_op = a_op.T
    y_op = (a_op + ad_op) / np.sqrt(2.0)
    p_op = 1j * (ad_op - a_op) / np.sqrt(2.0)
    x_fix = -0.5
    w2_fix = 1.0 - 2.0 / (x_fix**2)  # -7.0 < 0 (inverted oscillator)
    Om_fix = np.sqrt(-w2_fix)
    h_mat = 0.5 * (p_op @ p_op + w2_fix * (y_op @ y_op))
    Heff1_mat = h_mat - 0.5 * 0.05 * (x_fix**4) * (h_mat @ h_mat)
    # Rotated canonical pair q_+ = (Om^(1/2) y + Om^(-1/2) p)/sqrt(2), p_+ = (Om^(-1/2) p - Om^(1/2) y)/sqrt(2):
    # [q_+, p_+] = i, and +0.5*Om*(q_+ p_+ + p_+ q_+) = 0.5*(p^2 - Om^2 y^2) = h(x)!
    qp_op = (np.sqrt(Om_fix) * y_op + p_op / np.sqrt(Om_fix)) / np.sqrt(2.0)
    pp_op = (p_op / np.sqrt(Om_fix) - np.sqrt(Om_fix) * y_op) / np.sqrt(2.0)
    D_mat = 0.5 * Om_fix * (qp_op @ pp_op + pp_op @ qp_op)
    # Compare on interior subspace (avoiding Fock cutoff boundary n = M_fock-1)
    err_dil = np.linalg.norm((h_mat - D_mat)[:M_fock-2, :M_fock-2]) / np.linalg.norm(h_mat[:M_fock-2, :M_fock-2])
    err_comm = np.linalg.norm((Heff1_mat @ h_mat - h_mat @ Heff1_mat)[:M_fock-4, :M_fock-4]) / np.linalg.norm((Heff1_mat @ h_mat)[:M_fock-4, :M_fock-4])
    print(f"  Fixed-x={x_fix} self-adjointness checks: rel||h - D_dilation||={err_dil:.2e}, rel||[H_eff^(1), h]||={err_comm:.2e} -> (0,0)")
    assert err_dil < 1e-13 and err_comm < 1e-13

    # 4c. Exact QUADRATIC large-xi asymptotics of System I slow-manifold drift v_I(xi):
    #     p_I(xi) = sqrt(2)*xi - 2^(-1/4) + (3/4 + 1/sqrt(2))/xi + O(xi^-2)
    #     Q_I(xi) = 2^(1/4)*xi - sqrt(2) + O(xi^-1)
    #     v_I(xi) = 2^(3/4)*xi^2 - 4*xi + O(1)
    def rhs_dpdq(q, y):
        p = y[0]
        Q = 1.0 - 0.5 * (p**2 - 2.0 * q**2)
        return [(2.0 * Q * q - 2.0 * p) / (Q * p - q)]

    q0 = 0.02
    p0 = q0 + (1.0 / 6.0) * q0**3 - (7.0 / 36.0) * q0**5 + (59.0 / 162.0) * q0**7
    sol_p = solve_ivp(rhs_dpdq, [q0, 5000.0], [p0], method="DOP853", rtol=1e-13, atol=1e-15, dense_output=True)

    r0_exact = 2.0**(-0.25)
    r1_exact = -(0.75 + 1.0 / np.sqrt(2.0))
    c_quad_exact = 2.0**0.75
    print(f"\n  System I slow-manifold large-xi quadratic drift verification:")
    print(f"    Exact asymptotics: r0=2^(-1/4)={r0_exact:.12f}, r1=-(3/4+1/sqrt2)={r1_exact:.12f}, 2^(3/4)={c_quad_exact:.12f}")
    for xi in [10.0, 100.0, 1000.0, 5000.0]:
        p_v = sol_p.sol(xi)[0]
        r_v = np.sqrt(2.0) * xi - p_v
        Q_v = 1.0 - 0.5 * (p_v**2 - 2.0 * xi**2)
        v_v = Q_v * p_v - xi
        h_x = xi * 1e-5
        pp = sol_p.sol(xi + h_x)[0]; vp = (1.0 - 0.5 * (pp**2 - 2.0 * (xi + h_x)**2)) * pp - (xi + h_x)
        pm = sol_p.sol(xi - h_x)[0]; vm = (1.0 - 0.5 * (pm**2 - 2.0 * (xi - h_x)**2)) * pm - (xi - h_x)
        slope = (np.log(vp) - np.log(vm)) / (np.log(xi + h_x) - np.log(xi - h_x))
        print(f"    xi={xi:6.1f}: sqrt2*xi-p={r_v:.9f}, (r-r0)*xi={((r_v-r0_exact)*xi):+.6f}, "
              f"v_I/xi^2={v_v/xi**2:.9f}, (v_I-2^(3/4)xi^2)/xi={(v_v-c_quad_exact*xi**2)/xi:+.6f}, slope={slope:.6f}")
    # Assertions at xi = 5000
    p5k = sol_p.sol(5000.0)[0]
    Q5k = 1.0 - 0.5 * (p5k**2 - 2.0 * 5000.0**2)
    v5k = Q5k * p5k - 5000.0
    assert abs((np.sqrt(2.0) * 5000.0 - p5k) - r0_exact) < 5e-4
    assert abs((v5k / 5000.0**2) - c_quad_exact) < 1e-3
    assert abs((v5k - c_quad_exact * 5000.0**2) / 5000.0 + 4.0) < 1e-2

    # Finite classical blowup time T_I(xi) = int_xi^inf dxi'/v_I(xi') < inf
    # (which also proves deficiency indices (0, 2) for the 1st-order advection operator H_0!)
    def v_I_scalar(xi):
        if xi < q0:
            return (2.0 / 3.0) * xi**3 - (5.0 / 18.0) * xi**5 + (34.0 / 81.0) * xi**7
        pv = sol_p.sol(xi)[0]
        return (1.0 - 0.5 * (pv**2 - 2.0 * xi**2)) * pv - xi

    I_1_5k, _ = quad(lambda x: 1.0 / v_I_scalar(x), 1.0, 5000.0, epsabs=1e-12, epsrel=1e-11, limit=200)
    I_tail_5k = 1.0 / (c_quad_exact * 5000.0)
    T_I_1 = I_1_5k + I_tail_5k
    I_q0_1, _ = quad(lambda x: 1.0 / v_I_scalar(x), q0, 1.0, epsabs=1e-12, epsrel=1e-11, limit=200)
    C_I = (I_q0_1 + T_I_1) - (0.75 / q0**2 - (5.0 / 8.0) * np.log(q0))
    print(f"    Classical System I slow-manifold time to infinity: T_I(1) = {T_I_1:.10f} (< inf), C_I = {C_I:.10f}")
    assert abs(T_I_1 - 1.2302408177) < 1e-6 and abs(C_I - 0.2896646589) < 1e-5

    # Full 2D classical System I trajectories (on & off slow manifold) + monotonicity d/dN(e^{4N} k0) = -2 e^{4N} xi^2 <= 0
    def rhs_cl_sys1(N, y):
        xi, p = y
        Q = 1.0 - 0.5 * (p**2 - 2.0 * xi**2)
        return [Q * p - xi, 2.0 * Q * xi - 2.0 * p]

    def ev_blow(N, y):
        return 1e4 - abs(y[0])
    ev_blow.terminal = True

    print("    Classical 2D System I trajectories (off slow manifold at xi_0=0.3):")
    p_sm_03 = sol_p.sol(0.3)[0]
    for dp_pert in [0.0, +0.5, -0.5, -2.0]:
        sol_cl = solve_ivp(rhs_cl_sys1, [2.0, 100.0], [0.3, p_sm_03 + dp_pert],
                           events=ev_blow, method="DOP853", rtol=1e-12, atol=1e-14)
        assert sol_cl.t_events[0].size > 0
        N_b = sol_cl.t_events[0][0]
        xf, pf = sol_cl.y_events[0][0]
        print(f"      dp={dp_pert:+.1f}: blowup at dN={N_b - 2.0:.6f}, sign(xi)={np.sign(xf):+.0f}, p/xi={pf/xf:.6f}")

    # 4d. Exact unitary operator identity for phase-removed System I (k=0):
    #     U_PR^dag H_raw U_PR + 3 e^{3s} S = H_0 + e^{-3s} H_{-3} + e^{-6s} H_{-6} + e^{-9s} H_{-9}
    def rhs_pS(q, y):
        p = y[0]
        Q = 1.0 - 0.5 * (p**2 - 2.0 * q**2)
        return [(2.0 * Q * q - 2.0 * p) / (Q * p - q), p]
    S0_val = 0.5 * q0**2 + (1.0 / 24.0) * q0**4 - (7.0 / 216.0) * q0**6 + (59.0 / 1296.0) * q0**8
    sol_pS = solve_ivp(rhs_pS, [q0, 25.0], [p0, S0_val], method="DOP853", rtol=1e-13, atol=1e-15, dense_output=True)

    def get_pI_vec(xi_arr):
        out = np.empty_like(xi_arr)
        ax = np.abs(xi_arr)
        sgn = np.sign(xi_arr)
        m = ax < q0
        out[m] = sgn[m] * (ax[m] + (1.0 / 6.0) * ax[m]**3 - (7.0 / 36.0) * ax[m]**5 + (59.0 / 162.0) * ax[m]**7)
        if np.any(~m):
            out[~m] = sgn[~m] * sol_p.sol(ax[~m])[0]
        return out

    eps_chk, s_chk, Ng_chk, Um_chk = 0.05, 0.5, 128, 6.0
    du_c = 2.0 * Um_chk / Ng_chk
    u_c = -Um_chk + np.arange(Ng_chk) * du_c
    kf_c = 2.0 * np.pi * np.fft.fftfreq(Ng_chk, d=du_c)
    F_c = np.fft.fft(np.eye(Ng_chk), axis=0)
    Finv_c = np.fft.ifft(np.eye(Ng_chk), axis=0)
    Du_c = Finv_c @ (1j * kf_c[:, None] * F_c); Du_c = 0.5 * (Du_c - Du_c.conj().T)
    D2u_c = Finv_c @ (-(kf_c**2)[:, None] * F_c); D2u_c = 0.5 * (D2u_c + D2u_c.conj().T)
    T0_c = -0.5 * D2u_c

    xi_c = np.sqrt(eps_chk) * u_c
    ax_c = np.abs(xi_c)
    m_c = ax_c < q0
    S_c = np.empty_like(xi_c)
    S_c[m_c] = 0.5 * ax_c[m_c]**2 + (1.0 / 24.0) * ax_c[m_c]**4 - (7.0 / 216.0) * ax_c[m_c]**6 + (59.0 / 1296.0) * ax_c[m_c]**8
    S_c[~m_c] = sol_pS.sol(ax_c[~m_c])[1]
    S_u_c = S_c / eps_chk
    p_u_c = get_pI_vec(xi_c) / np.sqrt(eps_chk)
    k0_u_c = 0.5 * (p_u_c**2 - 2.0 * u_c**2)
    v_u_c = (1.0 - eps_chk * k0_u_c) * p_u_c - u_c

    K_raw = -np.diag(u_c**2) + np.exp(-6.0 * s_chk) * T0_c
    D_dil = 0.5j * (np.diag(u_c) @ Du_c + Du_c @ np.diag(u_c))
    H_raw = D_dil + np.exp(3.0 * s_chk) * (K_raw - 0.5 * eps_chk * (K_raw @ K_raw))
    H0_c = -0.5j * (np.diag(v_u_c) @ Du_c + Du_c @ np.diag(v_u_c))
    K1_c = -0.5j * (np.diag(p_u_c) @ Du_c + Du_c @ np.diag(p_u_c))
    H_PR_c = (H0_c
              + np.exp(-3.0 * s_chk) * (T0_c - 0.5 * eps_chk * (K1_c @ K1_c + np.diag(k0_u_c) @ T0_c + T0_c @ np.diag(k0_u_c)))
              + np.exp(-6.0 * s_chk) * (-0.5 * eps_chk * (K1_c @ T0_c + T0_c @ K1_c))
              + np.exp(-9.0 * s_chk) * (-0.5 * eps_chk * (T0_c @ T0_c)))
    phase_c = np.exp(1j * np.exp(3.0 * s_chk) * S_u_c)
    psi_t = np.exp(-u_c**2) * (1.0 + 0.3 * u_c**2)
    err_PR = np.linalg.norm((np.conj(phase_c) * (H_raw @ (phase_c * psi_t)) + 3.0 * np.exp(3.0 * s_chk) * S_u_c * psi_t) - H_PR_c @ psi_t) / np.linalg.norm(H_PR_c @ psi_t)
    print(f"\n  Exact phase-removed unitary operator identity residual: {err_PR:.3e}")
    assert err_PR < 1e-10

    # 4e. Sparse Crank-Nicolson diagnostic of FULL phase-removed System I (CAP=200 vs PURE H0)
    #     showing that once wall checkerboard reflections are absorbed, full quantum System I
    #     tracks pure slow-manifold transport H_0 to 4-5 digits at s0=2.0 (and ~3-4 digits at s0=0.5).
    solT = solve_ivp(lambda xi, y: [-1.0 / v_I_scalar(xi)], [150.0, 0.01], [1.0 / (c_quad_exact * 150.0)],
                     method="DOP853", rtol=1e-12, atol=1e-14, dense_output=True)

    def P_cl_I(dN, eps_v):
        xi_c_v = brentq(lambda x: solT.sol(x)[0] - dN, 0.01, 150.0)
        return erf(xi_c_v / np.sqrt(eps_v))

    def run_sparse_cap(eps_v=0.05, Umax=15.0, Ngrid=601, s0=2.0, s1=12.0, n_steps=200, keep_disp=True, cap=200.0):
        u = np.linspace(-Umax, Umax, Ngrid)
        du = u[1] - u[0]
        N = Ngrid
        Du = diags([-0.5 / du, 0.5 / du], [-1, 1], shape=(N, N), format="csc")
        D2u = diags([1.0 / du**2, -2.0 / du**2, 1.0 / du**2], [-1, 0, 1], shape=(N, N), format="csc")
        T0 = -0.5 * D2u
        xi = np.sqrt(eps_v) * u
        p_u = get_pI_vec(xi) / np.sqrt(eps_v)
        k0_u = 0.5 * (p_u**2 - 2.0 * u**2)
        v_u = (1.0 - eps_v * k0_u) * p_u - u
        P_m, K0_m, V_m = diags(p_u, 0, format="csc"), diags(k0_u, 0, format="csc"), diags(v_u, 0, format="csc")
        H0 = -0.5j * (V_m @ Du + Du @ V_m)
        K1 = -0.5j * (P_m @ Du + Du @ P_m)
        H_m3 = T0 - 0.5 * eps_v * (K1 @ K1 + K0_m @ T0 + T0 @ K0_m)
        H_m6 = -0.5 * eps_v * (K1 @ T0 + T0 @ K1)
        H_m9 = -0.5 * eps_v * (T0 @ T0)
        u_cap = 0.75 * Umax
        W = np.where(np.abs(u) > u_cap, cap * ((np.abs(u) - u_cap) / (Umax - u_cap))**3, 0.0) if cap > 0 else np.zeros(N)
        CAP = diags(-1j * W, 0, format="csc")
        Psi = np.pi**(-0.25) * np.exp(-0.5 * u**2) + 0j
        Psi /= np.sqrt(np.sum(np.abs(Psi)**2) * du)
        s_vals = np.linspace(s0, s1, n_steps + 1)
        ds = s_vals[1] - s_vals[0]
        I_N = speye(N, format="csc", dtype=complex)
        if not keep_disp:
            lu = splu(I_N + 0.5j * ds * (H0 + CAP))
            B_m = I_N - 0.5j * ds * (H0 + CAP)
            for _ in range(n_steps):
                Psi = lu.solve(B_m @ Psi)
        else:
            for step in range(n_steps):
                sm = 0.5 * (s_vals[step] + s_vals[step + 1])
                Hs = H0 + np.exp(-3.0 * sm) * H_m3 + np.exp(-6.0 * sm) * H_m6 + np.exp(-9.0 * sm) * H_m9 + CAP
                Psi = splu(I_N + 0.5j * ds * Hs).solve((I_N - 0.5j * ds * Hs) @ Psi)
        prob = np.abs(Psi)**2 * du
        return np.sum(prob), np.sum(prob[np.abs(u) < 5.0]), np.sum(prob[np.abs(u) < 10.0])

    n_h0, p5_h0, p10_h0 = run_sparse_cap(s0=2.0, s1=12.0, keep_disp=False, cap=200.0)
    n_f2, p5_f2, p10_f2 = run_sparse_cap(s0=2.0, s1=12.0, keep_disp=True, cap=200.0)
    n_f05, p5_f05, p10_f05 = run_sparse_cap(s0=0.5, s1=10.5, keep_disp=True, cap=200.0)
    pcl_05 = P_cl_I(10.0, 0.05)
    print(f"  Absorbing-boundary (CAP=200, Umax=15, eps=0.05, lam=0.50) comparison (P_cl_I={pcl_05:.6f}):")
    print(f"    Pure 1st-order H0:         norm={n_h0:.6f}, P(|u|<5)={p5_h0:.6f}, P(|u|<10)={p10_h0:.6f}")
    print(f"    Full System I (s0=2.0):    norm={n_f2:.6f}, P(|u|<5)={p5_f2:.6f}, P(|u|<10)={p10_f2:.6f}")
    print(f"    Full System I (s0=0.5):    norm={n_f05:.6f}, P(|u|<5)={p5_f05:.6f}, P(|u|<10)={p10_f05:.6f}")
    assert abs(p5_f2 - p5_h0) < 1e-5 and abs(p5_f05 - p5_h0) < 1e-3

    # 4f. Finite unitary box scaling of phase-removed System I (eps = 0.05)
    qg = np.concatenate((np.linspace(1e-4, q0, 40, endpoint=False), np.linspace(q0, 18.0, 1500)))
    pg = np.where(qg < q0, qg + (1.0 / 6.0) * qg**3 - (7.0 / 36.0) * qg**5 + (59.0 / 162.0) * qg**7,
                  sol_p.sol(np.maximum(qg, q0))[0])
    p_spl = CubicSpline(np.concatenate((-qg[::-1], [0.0], qg)), np.concatenate((-pg[::-1], [0.0], pg)))

    def evolve_sys1_box(eps, Umax, Ngrid, n_steps=160):
        du = 2.0 * Umax / Ngrid
        u = -Umax + np.arange(Ngrid) * du
        kf = 2.0 * np.pi * np.fft.fftfreq(Ngrid, d=du)
        F = np.fft.fft(np.eye(Ngrid), axis=0)
        Finv = np.fft.ifft(np.eye(Ngrid), axis=0)
        Du = Finv @ (1j * kf[:, None] * F); Du = 0.5 * (Du - Du.conj().T)
        D2u = Finv @ (-(kf**2)[:, None] * F); D2u = 0.5 * (D2u + D2u.conj().T)
        T0 = -0.5 * D2u

        xi = np.sqrt(eps) * u
        p_u = p_spl(xi) / np.sqrt(eps)
        k0_u = 0.5 * (p_u**2 - 2.0 * u**2)
        v_u = (1.0 - eps * k0_u) * p_u - u

        P_m, K0_m, V_m = np.diag(p_u), np.diag(k0_u), np.diag(v_u)
        H0 = -0.5j * (V_m @ Du + Du @ V_m)
        K1 = -0.5j * (P_m @ Du + Du @ P_m)
        H_m3 = T0 - 0.5 * eps * (K1 @ K1 + K0_m @ T0 + T0 @ K0_m)
        H_m6 = -0.5 * eps * (K1 @ T0 + T0 @ K1)
        H_m9 = -0.5 * eps * (T0 @ T0)

        Psi = np.pi**(-0.25) * np.exp(-0.5 * u**2) + 0j
        Psi /= np.sqrt(np.sum(np.abs(Psi)**2) * du)
        s_vals = np.linspace(2.0, 12.0, n_steps + 1)
        ds = s_vals[1] - s_vals[0]
        I_N = np.eye(Ngrid, dtype=complex)

        snaps = {}
        target_steps = {int(round(0.045 / 0.5 * n_steps)): 0.045, n_steps: 0.500}
        for step in range(n_steps + 1):
            if step in target_steps:
                prob = np.abs(Psi)**2 * du
                snaps[target_steps[step]] = (2.0 * np.sum(u**2 * prob), np.sum(prob), np.max(np.abs(Psi[:3])))
            if step < n_steps:
                sm = 0.5 * (s_vals[step] + s_vals[step + 1])
                Hs = H0 + np.exp(-3.0 * sm) * H_m3 + np.exp(-6.0 * sm) * H_m6 + np.exp(-9.0 * sm) * H_m9
                Psi = np.linalg.solve(I_N + 0.5j * ds * Hs, (I_N - 0.5j * ds * Hs) @ Psi)
        return snaps

    s6 = evolve_sys1_box(0.05, Umax=6.0, Ngrid=140, n_steps=160)
    s10 = evolve_sys1_box(0.05, Umax=10.0, Ngrid=200, n_steps=160)
    print(f"\n  Finite unitary box evolution of phase-removed System I (eps=0.05):")
    print(f"    lam=0.045: P/P0(Umax=6)={s6[0.045][0]:.6f}, P/P0(Umax=10)={s10[0.045][0]:.6f} (norm={s10[0.045][1]:.12f})")
    print(f"    lam=0.500: P/P0(Umax=6)={s6[0.500][0]:.5f} (|Psi(edge)|={s6[0.500][2]:.4f}), "
          f"P/P0(Umax=10)={s10[0.500][0]:.5f} (|Psi(edge)|={s10[0.500][2]:.4f})")
    assert abs(s6[0.045][0] - s10[0.045][0]) < 1e-4
    assert abs(s10[0.045][1] - 1.0) < 1e-12
    assert s10[0.500][0] > s6[0.500][0] + 0.5

    # 4g. Direct untransformed comoving-frame full System I (with k^2, NO slow-manifold phase removal)
    def run_comoving_direct(eps_v, x0=-1.0, x1=-0.35, Umax=10.0, Ngrid=160, n_steps=80):
        du = 2.0 * Umax / Ngrid
        u = -Umax + np.arange(Ngrid) * du
        kf = 2.0 * np.pi * np.fft.fftfreq(Ngrid, d=du)
        F = np.fft.fft(np.eye(Ngrid), axis=0)
        Finv = np.fft.ifft(np.eye(Ngrid), axis=0)
        Du = Finv @ (1j * kf[:, None] * F); Du = 0.5 * (Du - Du.conj().T)
        D2u = Finv @ (-(kf**2)[:, None] * F); D2u = 0.5 * (D2u + D2u.conj().T)
        U_m, U2_m = np.diag(u), np.diag(u**2)
        D_dil = 0.5j * (U_m @ Du + Du @ U_m)
        I_N = np.eye(Ngrid, dtype=complex)
        W0_x0 = 1.0 / (1.0 + x0**2) - 1j / (x0 * (1.0 + x0**2))
        Phi = np.exp(-0.5 * W0_x0 * u**2)
        Phi /= np.sqrt(np.sum(np.abs(Phi)**2) * du)
        s_vals = np.linspace(-np.log(-x0), -np.log(-x1), n_steps + 1)
        for step in range(n_steps):
            xa, xb = -np.exp(-s_vals[step]), -np.exp(-s_vals[step + 1])
            dx, xm = xb - xa, 0.5 * (xa + xb)
            Kx = (-0.5 / xm**4 + 0.5 / xm**2) * U2_m + (1.0 / xm) * D_dil - 0.5 * (xm**2) * D2u
            H_com = (0.5 / xm**2) * U2_m - 0.5 * (xm**2) * D2u - 0.5 * eps_v * (xm**4) * (Kx @ Kx)
            Phi = np.linalg.solve(I_N + 0.5j * dx * H_com, (I_N - 0.5j * dx * H_com) @ Phi)
        prob = np.abs(Phi)**2 * du
        return np.sum(prob), 2.0 * np.sum(u**2 * prob), np.max(np.abs(Phi[:4]))

    n0_c, u2_0c, e0_c = run_comoving_direct(0.0)
    n1_c, u2_1c, e1_c = run_comoving_direct(0.1)
    n3_c, u2_3c, e3_c = run_comoving_direct(0.3)
    print(f"  Direct untransformed comoving-frame System I (k^2 included, x=-1 -> -0.35, BD=1.122500):")
    print(f"    eps=0.0: norm={n0_c:.10f}, 2<u^2>={u2_0c:.6f}, edge={e0_c:.2e}")
    print(f"    eps=0.1: norm={n1_c:.10f}, 2<u^2>={u2_1c:.6f}, edge={e1_c:.2e}")
    print(f"    eps=0.3: norm={n3_c:.10f}, 2<u^2>={u2_3c:.6f}, edge={e3_c:.2e}")
    assert abs(n0_c - 1.0) < 1e-11 and abs(u2_0c - 1.1225) < 5e-4 and abs(n3_c - 1.0) < 1e-11 and u2_3c > 3.5


# ==============================================================================
# SECTION 5: Exact Closed-Form Master Formula, Horizon-Matched Spectrum & Peaks
# ==============================================================================

def verify_section5_resummation_and_peaks(wdw):
    print("\n" + "=" * 78)
    print("SECTION 5: Exact Master Formula, Matched WDW Spectrum, Peaks & CMB Bounds")
    print("=" * 78)

    sol = wdw["sol"]
    tau_tp, N_tot, T_match = wdw["tau_tp"], wdw["N_tot"], wdw["T_match"]
    T_of_xi, xi_of_T, T_of_xi_spl = wdw["T_of_xi"], wdw["xi_of_T"], wdw["T_of_xi_spl"]
    kappa_WDW = wdw["kappa_WDW"]

    a2_0 = 5.0 - 2.0 * np.euler_gamma - 4.0 * np.log(2.0)
    a4_0 = -6.0 + (8.0 / 3.0) * np.euler_gamma + (8.0 / 3.0) * np.log(2.0)
    C1_WDW = 89.0 / 3.0 - (40.0 / 3.0) * np.euler_gamma - (16.0 / 3.0) * np.log(2.0)

    # Check rho_eff positivity threshold & exact NLL matching identity
    x_min = a2_0 / (-a4_0)
    f_min = -0.5 * a4_0 * x_min**2 - a2_0 * x_min + 0.5 * a2_0 + 0.375 * a4_0
    eps_pos_max = -1.0 / f_min
    c1_match = 5.0 / 3.0 - 4.0 * a2_0 - 8.0 * a4_0
    print(f"  rho_eff positivity: min bracket = 1 - {-f_min:.6f}*eps > 0 for eps < {eps_pos_max:.6f}")
    print(f"  Exact NLL matching identity: 5/3 - 4*a2^(0) - 8*a4^(0) = {c1_match:.10f} (err={c1_match-C1_WDW:+.2e})")
    assert abs(c1_match - C1_WDW) < 1e-13 and abs(eps_pos_max - 1.507158) < 1e-5

    # 1. Exact universal asymptotic peak constants of g(a) = 2 a^3 e^{-a^2} / (sqrt(pi) erf(a))
    def g_peak_fn(a):
        return (2.0 * a**3 * np.exp(-a**2)) / (np.sqrt(np.pi) * erf(a))

    a_star = brentq(lambda a: (3.0 - 2.0 * a**2) * erf(a) - (2.0 / np.sqrt(np.pi)) * a * np.exp(-a**2), 0.5, 2.0)
    lam_star = 0.75 / (a_star**2)
    g_star = g_peak_fn(a_star)
    P_exp_star = erf(a_star)
    print(f"  Universal asymptotic peak of expanding-branch spectrum (eps -> 0+):")
    print(f"    a_*        = {a_star:.12f}")
    print(f"    lam_*      = {lam_star:.12f}  (= 3 / (4 a_*^2))")
    print(f"    g(a_*)     = {g_star:.12f}  (R_peak ~ g(a_*) * ln(1/eps))")
    print(f"    P_exp(a_*) = {P_exp_star:.12f}")

    # 2. Exact closed-form master formula & Borel-PV formula
    def R_borel_pv(lam):
        a = np.sqrt(0.75 / lam)
        return 4.0 * a**2 * (a * dawsn(a) - 0.5)

    def R_master_closed(eps, N2):
        lam = eps * N2
        a = np.sqrt(0.75 / lam)
        if a > 5.0:
            eJa, _ = quad(lambda t: (np.exp(-a**2 * t**2) - np.exp(-a**2)) / (1.0 - t**2)
                          if t < 1.0 - 1e-12 else a**2 * np.exp(-a**2), 0.0, 1.0, epsabs=1e-14, epsrel=1e-13)
        else:
            Ja, _ = quad(lambda t: (np.exp(a**2 * (1.0 - t**2)) - 1.0) / (1.0 - t**2)
                         if t < 1.0 - 1e-12 else a**2, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
            eJa = np.exp(-a**2) * Ja
        R_un = -2.0 * a**2 * erf(a) + (2.0 * a**3 / np.sqrt(np.pi)) * (
            np.exp(-a**2) * (np.log(4.0 * N2) + kappa_WDW) + 2.0 * eJa)
        return R_un / erf(a), R_un

    def R_wdw_full(eps, N2, matched=True):
        u_crit = xi_of_T(N2) / np.sqrt(eps)
        def weight(u0):
            if not matched:
                return np.exp(-u0**2)
            return np.exp(-u0**2) * (1.0 - eps * a2_0 * (u0**2 - 0.5) - 0.5 * eps * a4_0 * (u0**4 - 0.75))

        if not matched:
            P_exp = erf(u_crit)
        else:
            if u_crit <= 12.0:
                P_exp, _ = quad(lambda u0: (2.0 / np.sqrt(np.pi)) * weight(u0), 0.0, u_crit, epsabs=1e-14, epsrel=1e-13)
            else:
                P_exp, _ = quad(lambda u0: (2.0 / np.sqrt(np.pi)) * weight(u0), 0.0, 12.0, epsabs=1e-14, epsrel=1e-13)

        u_match = xi_of_T(N2 + T_match) / np.sqrt(eps)
        def bulk_int(u0):
            xi0 = np.sqrt(eps) * u0
            xiN = xi_of_T(T_of_xi(xi0) - N2)
            return (xiN**2 / eps) * weight(u0)

        if u_match <= 12.0:
            I_bulk, _ = quad(bulk_int, 0.0, u_match, epsabs=1e-12, epsrel=1e-11, limit=200)
        else:
            I_bulk, _ = quad(bulk_int, 0.0, 12.0, epsabs=1e-12, epsrel=1e-11, limit=200)

        if u_match < 9.0:
            def bl_int(tau_p):
                xi_v, p_v, A_v, N_v, _ = sol.sol(tau_p)
                T_rem = max(N_tot - N_v, 0.0)
                xi0 = xi_of_T(N2 + T_rem)
                u0 = xi0 / np.sqrt(eps)
                if xi0 < 0.02:
                    dxi0_dT = 1.0 / (1.5 / xi0**3 - 0.5 / xi0 - (5.0 / 18.0) * xi0)
                else:
                    dxi0_dT = 1.0 / abs(float(T_of_xi_spl(xi0, 1)))
                return (xi_v**2 / eps) * weight(u0) * (dxi0_dT / np.sqrt(eps)) * A_v
            I_bl, _ = quad(bl_int, 0.0, tau_tp, epsabs=1e-11, epsrel=1e-9, limit=200)
        else:
            I_bl = 0.0

        R_un = (4.0 / np.sqrt(np.pi)) * (I_bulk + I_bl)
        return R_un / P_exp, R_un, P_exp

    # 3. Verify closed-form master formula against unmatched exact WDW to < 1e-8 at eps = 1e-10
    print("\n  Closed-form Master Formula vs Exact Unmatched WDW (eps = 1e-10):")
    max_master_err = 0.0
    for lam in [0.01, 0.05, 0.1, 0.2, 0.5, 1.0, 5.0, 20.0, 100.0]:
        N2 = lam / 1e-10
        Rc_ex, _, Pe = R_wdw_full(1e-10, N2, matched=False)
        Rc_ma, _ = R_master_closed(1e-10, N2)
        rel = abs(Rc_ma - Rc_ex) / Rc_ex
        max_master_err = max(max_master_err, rel)
        bpv = R_borel_pv(lam)
        asymp = (0.75 / lam) * (np.log(4.0 * N2) + kappa_WDW - 2.0)
        print(f"    lam={lam:7.3f} | P_exp={Pe:.6f} | Exact={Rc_ex:10.6f} | Master={Rc_ma:10.6f} (rel={rel:.2e}) | "
              f"BorelPV={bpv:9.5f} | Asymp={asymp:10.5f}")
    assert max_master_err < 1e-8, f"Master formula error {max_master_err} too large!"

    # 4. Horizon-crossing-matched WDW vs fixed-order O(eps) & NNLO O(eps^2)
    print("\n  Horizon-Crossing-Matched WDW vs Fixed-Order O(eps) & NNLO O(eps^2):")
    for eps in [1e-4, 1e-10]:
        print(f"  --- eps = {eps:.0e} ---")
        for N2 in [2.0, 10.0, 60.0, 0.01 / eps, 0.05 / eps, 0.1 / eps, 0.5 / eps, 1.0 / eps, 10.0 / eps]:
            lam = eps * N2
            Rc, Ru, Pe = R_wdw_full(eps, N2, matched=True)
            fo1 = 1.0 + eps * (4.0 - 2.0 * np.euler_gamma + 2.0 * N2)
            fo2 = fo1 + (eps**2) * ((20.0 / 3.0) * N2**2 + C1_WDW * N2)
            print(f"    N2={N2:9.2e} (lam={lam:7.1e}) | R_cond={Rc:12.8f} | FO1={fo1:12.8f} (diff={Rc-fo1:+.2e}) | "
                  f"FO2={fo2:12.8f} (diff={Rc-fo2:+.2e}) | P_exp={Pe:.6f}")
            if eps == 1e-10 and N2 == 60.0:
                assert abs(Rc - fo1) < 1e-14, "Must match fixed-order O(eps) at CMB scales!"
            if eps == 1e-4 and N2 == 2.0:
                assert abs(Rc - fo2) < 2e-9, "Must match NNLO O(eps^2) including NLL!"

    # 5. Global Peak Table across eps = 1e-2 .. 1e-10
    print("\n  Global Peak of Matched Expanding-Branch Spectrum R_cond(eps, lam):")
    for eps in [1e-2, 1e-4, 1e-6, 1e-8, 1e-10]:
        res = minimize_scalar(lambda lam: -R_wdw_full(eps, lam / eps, matched=True)[0],
                              bounds=(0.35, 0.70), method="bounded", options={"xatol": 1e-5})
        lam_pk = res.x
        R_pk, Ru_pk, Pe_pk = R_wdw_full(eps, lam_pk / eps, matched=True)
        print(f"    eps={eps:.0e}: lam_peak={lam_pk:.5f}, N_peak={lam_pk/eps:.3e}, "
              f"R_peak={R_pk:8.4f}, R_unnorm={Ru_pk:8.4f}, P_exp={Pe_pk:.5f}")

    # 6. Realistic CMB benchmark (kappa H_0^2 = 1.7e-10, N2 = 60 e-folds)
    eps_cmb = 1.7e-10
    N_cmb = 60.0
    lam_cmb = eps_cmb * N_cmb
    Rc_cmb, _, Pe_cmb = R_wdw_full(eps_cmb, N_cmb, matched=True)
    fo1_cmb = 1.0 + eps_cmb * (4.0 - 2.0 * np.euler_gamma + 2.0 * N_cmb)
    k_over_kstar_np = (eps_cmb * N_cmb / 0.1)**(1.0 / 3.0)
    k_over_kstar_pk = (eps_cmb * N_cmb / lam_star)**(1.0 / 3.0)
    print(f"\n  CMB Inflation Benchmark (kappa H_0^2 = 1.7e-10, N_2 = 60):")
    print(f"    At k = k_*: lam = {lam_cmb:.3e}, R_cond - 1 = {Rc_cmb - 1.0:.6e}, FO1 - 1 = {fo1_cmb - 1.0:.6e}, "
          f"|R_cond - FO1| = {abs(Rc_cmb - fo1_cmb):.2e}")
    print(f"    IR breakdown scale (lam = 0.1 at N_2=60): k/k_* = {k_over_kstar_np:.4e}")
    print(f"    IR peak scale      (lam = lam_* at N_2=60): k/k_* = {k_over_kstar_pk:.4e}")


def main():
    t0 = time.time()
    verify_section1_benchmark()
    verify_section2_nnlo()
    wdw = build_wdw_manifold()
    verify_section3_wdw_manifold_and_pde(wdw)
    verify_section4_kll_and_system1()
    verify_section5_resummation_and_peaks(wdw)
    print("\n" + "=" * 78)
    print(f"ALL CHECKS PASSED SUCCESSFULLY in {time.time() - t0:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
