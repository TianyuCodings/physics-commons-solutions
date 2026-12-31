#!/usr/bin/env python3
"""
Standalone verification script for PC-004185 (Revision 2):
Microscopic Lagrangian QFT realization of extremal boundary phases of the 4D scalar S-matrix island.

Uses ONLY Python 3 standard library, numpy, and scipy (no network, no external packages).
Reproduces every quantitative number and checks every theorem/assertion in SOLUTION.md.
"""

import fractions
import itertools
import math
import sys
import time
import numpy as np
from scipy import integrate, linalg, special
from scipy.optimize import brentq, minimize_scalar

t_start = time.time()


def section(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def Q_ell(l, x):
    """Legendre function of the second kind Q_l(x) for x > 1 (avoids scipy lqn(0) quirk)."""
    if l == 0:
        return 0.5 * math.log((x + 1.0) / (x - 1.0))
    if x < 50.0:
        return float(special.lqn(l, x)[0][l])
    c = math.sqrt(math.pi) * special.gamma(l + 1) / (2.0 ** (l + 1) * special.gamma(l + 1.5))
    return float(c * (x ** (-l - 1)) * special.hyp2f1(0.5 * (l + 1), 0.5 * (l + 2), l + 1.5, 1.0 / (x * x)))


# ==============================================================================
# SECTION 1: CONVENTIONS, 1-LOOP & 2-LOOP PHI^4 TRAJECTORY, THRESHOLD MODEL
# ==============================================================================
section("SECTION 1: Conventions, 1-Loop/2-Loop phi^4, and Cusp B Threshold Model")


def F_analytic(s):
    """1-loop bubble function F(s) from arXiv:2605.06613 App. D (F(4/3) = 0)."""
    c0 = math.sqrt(2.0) * math.atan(1.0 / math.sqrt(2.0))
    if s < 0.0:
        r = math.sqrt((4.0 - s) / (-s))
        return c0 - 0.5 * r * math.log((r + 1.0) / (r - 1.0))
    elif s == 0.0:
        return c0 - 1.0
    elif s < 4.0:
        return c0 - math.sqrt((4.0 - s) / s) * math.atan(math.sqrt(s / (4.0 - s)))
    elif s == 4.0:
        return c0
    else:
        r = math.sqrt((s - 4.0) / s)
        return c0 - 0.5 * r * math.log((1.0 + r) / (1.0 - r))


def F_disp(s):
    """Principal-value dispersive evaluation of F(s)."""
    if s < 4.0:
        val, _ = integrate.quad(lambda v: math.sqrt((v - 4.0) / v) / ((v - 4.0 / 3.0) * (v - s)), 4.0, np.inf, limit=200)
        return 0.5 * (s - 4.0 / 3.0) * val
    a, b = 4.0, 2.0 * s - 4.0
    val1, _ = integrate.quad(lambda v: math.sqrt((v - 4.0) / v) / (v - 4.0 / 3.0), a, b, weight="cauchy", wvar=s, limit=200)
    val2, _ = integrate.quad(lambda v: math.sqrt((v - 4.0) / v) / ((v - 4.0 / 3.0) * (v - s)), b, np.inf, limit=200)
    return 0.5 * (s - 4.0 / 3.0) * (val1 + val2)


assert abs(F_analytic(4.0 / 3.0)) < 1e-15, "F(4/3) must vanish"
max_F_diff = max(abs(F_analytic(sv) - F_disp(sv)) for sv in [-10.0, -1.0, 0.5, 4.0 / 3.0, 3.0, 5.0, 10.0, 50.0])
print(f"F(s) analytic vs P.V. dispersion max diff = {max_F_diff:.3e}")
assert max_F_diff < 1e-9

kappa1_exact = (63.0 / 128.0 - 135.0 * math.sqrt(2.0) / 256.0 * math.atan(1.0 / math.sqrt(2.0))) / math.pi
kappa1_quad, _ = integrate.quad(lambda v: math.sqrt((v - 4.0) / v) / ((v - 4.0 / 3.0) ** 3) / math.pi, 4.0, np.inf)
c01_1l_ratio, _ = integrate.quad(lambda v: 3.0 * math.sqrt((v - 4.0) / v) / ((v - 4.0 / 3.0) ** 4) / math.pi, 4.0, np.inf)
c20_1l_ratio, _ = integrate.quad(lambda v: math.sqrt((v - 4.0) / v) / ((v - 4.0 / 3.0) ** 5) / (2.0 * math.pi), 4.0, np.inf)
g3_A = c01_1l_ratio / kappa1_exact
g4_A = c20_1l_ratio / kappa1_exact
assert abs(kappa1_exact - kappa1_quad) < 1e-14
print(f"1-loop phi^4: kappa_1 = {kappa1_exact:.12f} (quad diff {abs(kappa1_exact - kappa1_quad):.2e})")
print(f"1-loop ratios at A: g3 = {g3_A:.10f}, g4 = {g4_A:.10f}")

c10_B_model_exact = 27.0 * math.sqrt(1.5) / 512.0
c10_B_model_quad, _ = integrate.quad(lambda v: (2.0 / math.sqrt(v - 4.0)) / ((v - 4.0 / 3.0) ** 3) / math.pi, 4.0, np.inf)
I3_th, _ = integrate.quad(lambda v: 3.0 / (math.sqrt(v - 4.0) * (v - 4.0 / 3.0) ** 4), 4.0, np.inf)
I1_th, _ = integrate.quad(lambda v: 1.0 / (math.sqrt(v - 4.0) * (v - 4.0 / 3.0) ** 3), 4.0, np.inf)
I4_th, _ = integrate.quad(lambda v: 0.5 / (math.sqrt(v - 4.0) * (v - 4.0 / 3.0) ** 5), 4.0, np.inf)
assert abs(c10_B_model_exact - c10_B_model_quad) < 1e-9
assert abs(I3_th / I1_th - 15.0 / 16.0) < 1e-7
assert abs(I4_th / I1_th - 105.0 / 2048.0) < 1e-8
print(f"Cusp B threshold model: c10 = 27*sqrt(3/2)/512 = {c10_B_model_exact:.10f}, g3 = {I3_th/I1_th:.10f}, g4 = {I4_th/I1_th:.10f}")


def Re_f0_1(s):
    val_t, _ = integrate.quad(F_analytic, -(s - 4.0), 0.0, limit=200)
    return (2.0 / math.pi) * (2.0 * F_analytic(s) + (4.0 / (s - 4.0)) * val_t)


kappa2_quad, _ = integrate.quad(lambda v: math.sqrt((v - 4.0) / v) * Re_f0_1(v) / ((v - 4.0 / 3.0) ** 3) / math.pi, 4.0, np.inf, limit=200)
assert kappa2_quad < 0.0
print(f"2-loop phi^4: kappa_2 = {kappa2_quad:.12f} (< 0: bends down on AB, up on AC)")

M2to4_threshold_coeff = -(4 * fractions.Fraction(1, 8) + 6 * fractions.Fraction(-1, 4))
assert M2to4_threshold_coeff == fractions.Fraction(1, 1)
print(f"Tree-level 2->4 threshold amplitude in phi^4: M(16m^2) / (lambda^2/m^2) = +{M2to4_threshold_coeff} (!= 0)")


# ==============================================================================
# SECTION 2: THEOREM 1 — CERTIFIED DUAL BOUNDS, CROSSING KERNEL, INELASTICITY DEFICIT
# ==============================================================================
section("SECTION 2: Theorem 1 — Certified Fixed-t Dual Bounds & Inelasticity Deficits")

S_MAX = 16.0 / 3.0
L_WIN = S_MAX - 4.0
GL_S_X, GL_S_W = np.polynomial.legendre.leggauss(28)
GL_T_X, GL_T_W = np.polynomial.legendre.leggauss(28)
s_nodes = 4.0 + 0.5 * L_WIN * (1.0 + GL_S_X)
ds_w = 0.5 * L_WIN * GL_S_W


def w0_unit(s):
    if s <= 4.0 or s >= S_MAX:
        return 0.0
    u = 2.0 * (s - 4.0) / L_WIN - 1.0
    return 0.5 * (3.0 / (2.0 * L_WIN)) * (1.0 - u * u)


def c10_l(l, v):
    return float(special.eval_legendre(l, 1.0 + (8.0 / 3.0) / (v - 4.0))) / (32.0 * math.pi ** 2 * (v - 4.0 / 3.0) ** 3)


def wbar_unit(l, v):
    def Al(s):
        t_vals = -0.5 * (s - 4.0) * (1.0 - GL_T_X)
        return float(np.sum(GL_T_W * special.eval_legendre(l, 1.0 + 2.0 * t_vals / (v - 4.0)))) / (32.0 * math.pi ** 2)

    def kreg(s):
        t_vals = -0.5 * (s - 4.0) * (1.0 - GL_T_X)
        x_t = 1.0 + 2.0 * t_vals / (v - 4.0)
        x_t0 = 1.0 + (8.0 / 3.0) / (v - 4.0)
        Pl_t = special.eval_legendre(l, x_t)
        Pl_t0 = special.eval_legendre(l, x_t0)
        denom = v - 4.0 + t_vals + 4.0 / 3.0
        term = (
            Pl_t * (1.0 / (v - 4.0 + s + t_vals) - 1.0 / (v - 4.0 / 3.0))
            + Pl_t0 * (1.0 / (v - t_vals) - 2.0 / (v - 4.0 / 3.0))
            + (Pl_t0 - Pl_t) / denom
        )
        return float(np.sum(GL_T_W * term)) / (32.0 * math.pi ** 2)

    if v <= 4.0 or v >= S_MAX:
        return sum(ds_w[i] * w0_unit(s_nodes[i]) * (Al(s_nodes[i]) / (v - s_nodes[i]) + kreg(s_nodes[i])) for i in range(len(s_nodes)))
    gv = w0_unit(v) * Al(v)
    sm = sum(
        ds_w[i] * ((w0_unit(s_nodes[i]) * Al(s_nodes[i]) - gv) / (v - s_nodes[i]) + w0_unit(s_nodes[i]) * kreg(s_nodes[i]))
        for i in range(len(s_nodes))
    )
    return sm + gv * math.log((v - 4.0) / (S_MAX - v))


M2_test = 15.0
xM_test = (3.0 * M2_test - 4.0) / (M2_test - 4.0)


def T_ok(s, t):
    u = 4.0 - s - t
    return 1.0 / ((M2_test - s) * (M2_test - t)) + 1.0 / ((M2_test - t) * (M2_test - u)) + 1.0 / ((M2_test - u) * (M2_test - s))


roy_lhs = sum(
    ds_w[i] * w0_unit(s_nodes[i]) * integrate.quad(lambda z: T_ok(s_nodes[i], -0.5 * (s_nodes[i] - 4.0) * (1.0 - z)) / (32.0 * math.pi), -1.0, 1.0)[0]
    for i in range(len(s_nodes))
)
roy_rhs = T_ok(4.0 / 3.0, 4.0 / 3.0) / (32.0 * math.pi) + sum(
    math.pi * (2 * l + 1) * (4.0 / (M2_test - 4.0)) * Q_ell(l, xM_test) * wbar_unit(l, M2_test)
    for l in range(0, 22, 2)
)
assert abs(roy_lhs - roy_rhs) < 1e-14
print(f"Integrated Roy identity check on T_ok(M^2=15): diff = {abs(roy_lhs - roy_rhs):.3e}")


def P_l_derivs(l, x0):
    P = np.zeros(l + 1)
    P1 = np.zeros(l + 1)
    P2 = np.zeros(l + 1)
    P[0] = 1.0
    if l >= 1:
        P[1] = x0
        P1[1] = 1.0
    for k in range(1, l):
        P[k + 1] = ((2 * k + 1) * x0 * P[k] - k * P[k - 1]) / (k + 1)
        P1[k + 1] = (2 * k + 1) * P[k] + P1[k - 1]
        P2[k + 1] = (2 * k + 1) * P1[k] + P2[k - 1]
    return float(P[l]), float(P1[l]), float(P2[l])


def eval_F31(l, v):
    if l == 0:
        return 0.0
    x0 = 1.0 + (8.0 / 3.0) / (v - 4.0)
    _, p1, p2 = P_l_derivs(l, x0)
    return 2.0 / (math.pi * (v - 4.0) * (v - 4.0 / 3.0) ** 4) * (2.0 * x0 * p2 - 3.0 * p1)


assert eval_F31(0, 10.0) == 0.0 and eval_F31(2, 10.0) < 0.0
for l_chk in [4, 6, 8, 12, 20]:
    for v_chk in [4.1, 10.0, 100.0]:
        assert eval_F31(l_chk, v_chk) > 0.0
v0 = 10.0
x0_10 = 1.0 + (8.0 / 3.0) / (v0 - 4.0)
assert abs(eval_F31(2, v0) - (-6.0 * x0_10 / (math.pi * (v0 - 4.0) * (v0 - 4.0 / 3.0) ** 4))) < 1e-18
print(f"Crossing kernel F_l^(3,1)(10): l=0 -> 0, l=2 -> {eval_F31(2, 10.0):+.6e}, l=4 -> {eval_F31(4, 10.0):+.6e}, l=6 -> {eval_F31(6, 10.0):+.6e}")

F_frac = fractions.Fraction
R_inf_exact = F_frac(10, 3) * F_frac(4, 9) * F_frac(3, 5) + F_frac(16, 1) * F_frac(2, 3) * F_frac(1, 2) + F_frac(64, 3) * F_frac(1, 2)
assert R_inf_exact == F_frac(152, 9)
print(f"Analytic large-v limit R_inf = {R_inf_exact} = {float(R_inf_exact):.10f}")


def ratio_wbar_c10_safe(l, v):
    x_t0 = 1.0 + (8.0 / 3.0) / (v - 4.0)
    phi, wphi = np.polynomial.legendre.leggauss(64)
    phi = 0.5 * math.pi * (1.0 + phi)
    wphi = 0.5 * wphi
    y0 = x_t0 + math.sqrt(x_t0 * x_t0 - 1.0)
    base0 = (x_t0 + math.sqrt(x_t0 * x_t0 - 1.0) * np.cos(phi)) / y0
    P0_scaled = float(np.sum(wphi * (base0 ** l)))

    def Pl_ratio(x_arr):
        res = np.zeros_like(x_arr)
        for idx, x in enumerate(x_arr):
            ax = abs(x)
            if ax <= 1.0:
                val = float(special.eval_legendre(l, ax))
                res[idx] = val / (P0_scaled * (y0 ** l)) if l * math.log(y0) < 700.0 else 0.0
            else:
                b = (ax + math.sqrt(ax * ax - 1.0) * np.cos(phi)) / y0
                res[idx] = float(np.sum(wphi * (b ** l))) / P0_scaled
        return res

    def Al_rat(s):
        t_vals = -0.5 * (s - 4.0) * (1.0 - GL_T_X)
        return float(np.sum(GL_T_W * Pl_ratio(1.0 + 2.0 * t_vals / (v - 4.0))))

    def kreg_rat(s):
        t_vals = -0.5 * (s - 4.0) * (1.0 - GL_T_X)
        r_t = Pl_ratio(1.0 + 2.0 * t_vals / (v - 4.0))
        denom = v - 4.0 + t_vals + 4.0 / 3.0
        term = (
            r_t * (1.0 / (v - 4.0 + s + t_vals) - 1.0 / (v - 4.0 / 3.0))
            + (1.0 / (v - t_vals) - 2.0 / (v - 4.0 / 3.0))
            + (1.0 - r_t) / denom
        )
        return float(np.sum(GL_T_W * term))

    if v <= 4.0 or v >= S_MAX:
        tot = sum(ds_w[i] * w0_unit(s_nodes[i]) * (Al_rat(s_nodes[i]) / (v - s_nodes[i]) + kreg_rat(s_nodes[i])) for i in range(len(s_nodes)))
    else:
        gv = w0_unit(v) * Al_rat(v)
        tot = sum(
            ds_w[i] * ((w0_unit(s_nodes[i]) * Al_rat(s_nodes[i]) - gv) / (v - s_nodes[i]) + w0_unit(s_nodes[i]) * kreg_rat(s_nodes[i]))
            for i in range(len(s_nodes))
        ) + gv * math.log((v - 4.0) / (S_MAX - v))
    return ((v - 4.0 / 3.0) ** 3) * tot


v_scan = [4.0 + 1e-6, 4.01, 4.5, 5.2, 5.34, 8.0, 20.0, 200.0, 1e4]
r_min, r_max = 1e30, -1e30
for l in [2, 4, 6, 12, 30, 100]:
    for v in v_scan:
        rv = ratio_wbar_c10_safe(l, v)
        r_min = min(r_min, rv)
        r_max = max(r_max, rv)
assert 5.30 < r_min and r_max <= float(R_inf_exact) + 1e-5
print(f"All-spin kernel ratio bounds (l in [2..100], v in [4+1e-6, 1e4]): min = {r_min:.6f} > 0, max = {r_max:.6f} <= 152/9")


def analytic_upper_v_ge_16_3(v, l_min=2):
    x_t0 = 1.0 + (8.0 / 3.0) / (v - 4.0)
    Pl_min = float(special.eval_legendre(l_min, x_t0))
    B2_s, B1_s = 0.0, 0.0
    for i, s in enumerate(s_nodes):
        t_vals = -0.5 * (s - 4.0) * (1.0 - GL_T_X)
        B2 = 2.0 * (t_vals - 4.0 / 3.0) ** 2 / ((v - 4.0 / 3.0) * (v - t_vals) * (v - 8.0 / 3.0 + t_vals))
        B1 = (s - 4.0 / 3.0) * (s + t_vals - 8.0 / 3.0) * (2.0 * v - 4.0 + t_vals) / (
            (v - s) * (v - 4.0 + s + t_vals) * (v - 4.0 / 3.0) * (v - 8.0 / 3.0 + t_vals)
        )
        B2_s += ds_w[i] * w0_unit(s) * float(np.sum(GL_T_W * B2))
        B1_s += ds_w[i] * w0_unit(s) * float(np.sum(GL_T_W * B1))
    return ((v - 4.0 / 3.0) ** 3) * (B2_s + B1_s / Pl_min)


ub_all_l2 = max(analytic_upper_v_ge_16_3(v, 2) for v in np.concatenate([np.linspace(5.335, 16.0, 40), np.geomspace(16.0, 1e5, 30)]))
assert ub_all_l2 < 17.0
print(f"Analytic l-independent upper bound on v >= 16/3 for all l >= 2: {ub_all_l2:.6f} < 17")


def compute_dual_bounds_quad():
    n0 = 16.0 * math.pi
    u_max = math.sqrt(L_WIN)

    def make_integrand(mode):
        def f_u(u):
            v = 4.0 + u * u
            w0 = w0_unit(v)
            wb0 = wbar_unit(0, v)
            c0 = c10_l(0, v)
            mu = -wb0 if mode == "B" else (-17.0 * c0 + wb0 if mode == "AC17" else -20.0 * c0 + wb0)
            return 2.0 * math.sqrt(v) * (n0 * mu + math.sqrt(w0 * w0 + (n0 * mu) ** 2))

        def f_v(v):
            wb0 = wbar_unit(0, v)
            c0 = c10_l(0, v)
            mu = -wb0 if mode == "B" else (-17.0 * c0 + wb0 if mode == "AC17" else -20.0 * c0 + wb0)
            return (1.0 / math.sqrt((v - 4.0) / v)) * (n0 * mu + abs(n0 * mu))

        def f_y(y):
            v = 16.0 / y
            wb0 = wbar_unit(0, v)
            c0 = c10_l(0, v)
            mu = -wb0 if mode == "B" else (-17.0 * c0 + wb0 if mode == "AC17" else -20.0 * c0 + wb0)
            return (16.0 / (y * y)) / math.sqrt((v - 4.0) / v) * (n0 * mu + abs(n0 * mu))

        i1, _ = integrate.quad(f_u, 0.0, u_max, epsabs=1e-10, epsrel=1e-10, limit=200)
        i2, _ = integrate.quad(f_v, S_MAX, 16.0, epsabs=1e-10, epsrel=1e-10, limit=200)
        i3, _ = integrate.quad(f_y, 0.0, 1.0, epsabs=1e-10, epsrel=1e-10, limit=200)
        return i1 + i2 + i3

    return make_integrand("B"), make_integrand("AC17"), make_integrand("AC20")


def compute_dual_bounds_gl(n_seg):
    x1, w1 = np.polynomial.legendre.leggauss(n_seg)
    u_max = math.sqrt(L_WIN)
    u1 = 0.5 * u_max * (1.0 + x1)
    v1 = 4.0 + u1 ** 2
    wv1 = 2.0 * np.sqrt(v1) * (0.5 * u_max * w1)
    x2, w2 = np.polynomial.legendre.leggauss(n_seg)
    v2 = 0.5 * (16.0 - S_MAX) * (1.0 + x2) + S_MAX
    wv2 = 0.5 * (16.0 - S_MAX) * w2 / np.sqrt((v2 - 4.0) / v2)
    x3, w3 = np.polynomial.legendre.leggauss(n_seg + 8)
    y3 = 0.5 * (1.0 + x3)
    v3 = 16.0 / y3
    wv3 = (0.5 * w3 * 16.0 / (y3 ** 2)) / np.sqrt((v3 - 4.0) / v3)
    V = np.concatenate([v1, v2, v3])
    WV = np.concatenate([wv1, wv2, wv3])
    n0 = 16.0 * math.pi
    w0_arr = np.array([w0_unit(v) for v in V])
    wb0 = np.array([wbar_unit(0, v) for v in V])
    c10_0 = np.array([c10_l(0, v) for v in V])
    D_B = float(np.sum(WV * (-n0 * wb0 + np.sqrt(w0_arr ** 2 + (n0 * wb0) ** 2))))
    D_AC17 = float(np.sum(WV * (n0 * (-17.0 * c10_0 + wb0) + np.sqrt(w0_arr ** 2 + (n0 * (-17.0 * c10_0 + wb0)) ** 2))))
    D_AC20 = float(np.sum(WV * (n0 * (-20.0 * c10_0 + wb0) + np.sqrt(w0_arr ** 2 + (n0 * (-20.0 * c10_0 + wb0)) ** 2))))
    return D_B, D_AC17, D_AC20


D_B_2, D_AC17_2, D_AC20_2 = compute_dual_bounds_quad()
D_B_1, D_AC17_1, D_AC20_1 = compute_dual_bounds_gl(80)
assert abs(D_B_1 - D_B_2) < 1e-5 and abs(D_AC17_1 - D_AC17_2) < 1e-4 and abs(D_AC20_1 - D_AC20_2) < 1e-4
print(f"Certified B-direction bound:    c_{{0,0}} <= {D_B_2:.6f} - Delta_inel^B      (GL80 diff {abs(D_B_1-D_B_2):.2e})")
print(f"Certified AC-line (gamma=17):  -c_{{0,0}} - 17 c_{{1,0}} <= {D_AC17_2:.6f} - Delta_inel^(AC,17) (GL80 diff {abs(D_AC17_1-D_AC17_2):.2e})")
print(f"Certified AC-line (gamma=20):  -c_{{0,0}} - 20 c_{{1,0}} <= {D_AC20_2:.6f} - Delta_inel^(AC,20) (GL80 diff {abs(D_AC20_1-D_AC20_2):.2e})")

for s_aks in [64.0 / 3.0 + 0.1, 25.0, 50.0, 200.0]:
    assert 4.0 * s_aks / (s_aks - 16.0) < 16.0 < 16.0 * s_aks / (s_aks - 4.0)
print("Aks large-spin strip verified: for s > 64/3, t_cr(s) = 4s/(s-16) < 16 < 16s/(s-4) = t_el(s).")


# ==============================================================================
# SECTION 3: THEOREM 2 — UNIVERSAL FROISSART-GRIBOV VIRTUAL-STATE TOWER
# ==============================================================================
section("SECTION 3: Theorem 2 — Universal Froissart-Gribov Virtual-State Asymptotics")

W8 = float(np.real(special.lambertw(8.0)))
W8_sq = W8 * W8
assert abs(W8 * math.exp(W8) - 8.0) < 1e-14
print(f"Class II constant: W_0(8) = {W8:.12f}, [W_0(8)]^2 = {W8_sq:.12f}")

c00_v = 0.25
ratios_I = []
for l in [2, 4, 10, 20]:
    def f_l_1l(s):
        def ig(t):
            v = 4.0 + t * t
            return 2.0 * t * 32.0 * math.pi * (c00_v ** 2) * (t / math.sqrt(v)) * Q_ell(l, 2.0 * v / (4.0 - s) - 1.0)
        return integrate.quad(ig, 0.0, np.inf, limit=200)[0] / (4.0 * math.pi ** 2 * (4.0 - s))
    root_I = brentq(lambda s: 1.0 - math.sqrt((4.0 - s) / s) * f_l_1l(s), 1e-18, 3.99)
    asymp_I = 4.0 * (c00_v ** 4) / ((l + 0.5) ** 6)
    ratios_I.append(root_I / asymp_I)
    print(f"  Class I (c00=0.25) l={l:2d}: root={root_I:.6e}, asymp={asymp_I:.6e}, ratio={root_I/asymp_I:.6f}")
assert abs(ratios_I[-1] - 1.0) < 5e-4

mV4_C_pred = 4.0 * (1.75 ** 4) / (4.5 ** 6)
print(f"Cusp C (a0 ~ -1.75) Class I prediction at l=4: m_{{V,4}}^2 = {mV4_C_pred:.4e} (2605.06613: ~4.5e-3)")

ratios_II = []
mV4_B_exact = None
for l in [2, 4, 10, 30]:
    def f_l_B(s):
        def ig(t):
            v = 4.0 + t * t
            return 2.0 * 32.0 * math.pi * math.sqrt(v) * Q_ell(l, 2.0 * v / (4.0 - s) - 1.0)
        return integrate.quad(ig, 0.0, np.inf, limit=200)[0] / (4.0 * math.pi ** 2 * (4.0 - s))
    root_II = brentq(lambda s: 1.0 - math.sqrt((4.0 - s) / s) * f_l_B(s), 1e-12, 3.99)
    asymp_II = W8_sq / ((l + 0.5) ** 2)
    ratios_II.append(root_II / asymp_II)
    if l == 4:
        mV4_B_exact = root_II
    print(f"  Class II (Cusp B)  l={l:2d}: root={root_II:.6e}, asymp={asymp_II:.6e}, ratio={root_II/asymp_II:.6f}")
assert abs(ratios_II[-1] - 1.0) < 1e-4 and abs(mV4_B_exact - 0.125) / 0.125 < 0.02

for xi in [0.0, 1.0, 5.0, 20.0]:
    def H_xi(a):
        return (2.0 / math.pi) * integrate.quad(lambda y: (y * y / (y * y + xi * xi)) * special.k0(math.sqrt(y * y + a * a)), 0.0, np.inf, limit=200)[0]
    a_sol = brentq(lambda a: a - 8.0 * H_xi(a), 1e-12, 2.0)
    if xi == 0.0:
        assert abs(a_sol - W8) < 1e-10
    if xi == 20.0:
        assert abs(a_sol / (8.0 / xi ** 2) - 1.0) < 0.03
    print(f"  Crossover xi={xi:4.1f}: alpha = {a_sol:.8f}, alpha^2 = {a_sol**2:.8f}")


# ==============================================================================
# SECTION 4: THEOREM 3 — PHASE AB TWO-SCALAR PORTAL L_2S & TAF EMBEDDING
# ==============================================================================
section("SECTION 4: Theorem 3 — Stable Two-Scalar Portal L_2S & UV-Complete TAF Embedding")


def g_max_exact(MS, lp, lps, lS):
    res = minimize_scalar(
        lambda lv: math.exp(-lv) + 0.5 * lps * math.exp(lv) + 2.0 * math.sqrt(lp * MS ** 2 / 12.0 + lp * lS * math.exp(2.0 * lv) / 144.0),
        bounds=(-12.0, 12.0),
        method="bounded",
    )
    return float(res.fun)


def g_max_closed_upper(MS, lp, lps, lS):
    Lam_eff = lps + math.sqrt(lp * lS) / 3.0
    return math.sqrt(lp / 3.0) * MS + math.sqrt(2.0 * Lam_eff)


lp_t, lps_t, lS_t, MS_t = 4.0, 4.0, 1.0, 5.0
gm_t = g_max_exact(MS_t, lp_t, lps_t, lS_t)
gm_ub_t = g_max_closed_upper(MS_t, lp_t, lps_t, lS_t)
assert gm_t <= gm_ub_t + 1e-12


def V_2S(phi, S, g, MS, lp, lps, lS):
    return 0.5 * phi ** 2 + 0.5 * MS ** 2 * S ** 2 + 0.5 * g * S * phi ** 2 + (lp / 24.0) * phi ** 4 + (lps / 4.0) * phi ** 2 * S ** 2 + (lS / 24.0) * S ** 4


def min_V_nontrivial(g_val):
    best = 1e30
    for v0 in np.geomspace(0.05, 50.0, 40):
        u_opt = max(0.0, (12.0 / lp_t) * (0.5 * g_val * v0 - 0.5 - 0.25 * lps_t * v0 ** 2))
        if u_opt > 1e-10:
            best = min(best, V_2S(math.sqrt(u_opt), -v0, g_val, MS_t, lp_t, lps_t, lS_t))
    return best


vmin_below = min_V_nontrivial(0.999 * gm_t)
vmin_above = min_V_nontrivial(1.005 * gm_t)
assert vmin_below > 0.0 and vmin_above < 0.0
print(f"Global stability check (MS=5, lp=4, lps=4, lS=1): g_max = {gm_t:.8f} <= upper {gm_ub_t:.8f}")
print(f"  min V(u>0) at 0.999*g_max = {vmin_below:+.6e} (>0), at 1.005*g_max = {vmin_above:+.6e} (<0)")

coeff_B_max = (3.0 / 8.0) * (4.0 / 3.0 + 4.0 * math.sqrt(6.0) + 6.0)
lambda_min_B = (32.0 * math.pi * 2.66) / coeff_B_max
assert lambda_min_B > 41.0
print(f"Perturbative obstruction at Cusp B (c00=2.66, MS>2, lp=lps=lam, lS=0): lam >= {lambda_min_B:.2f}")

Delta_SS_bench = None
for c00_b in [0.005, 0.05]:
    MS_max = brentq(lambda M: 3.0 * g_max_exact(M, lp_t, lps_t, lS_t) ** 2 / (M ** 2 - 4.0 / 3.0) - lp_t - 32.0 * math.pi * c00_b, 2.05, 5000.0)
    MS = 0.9 * MS_max
    g = math.sqrt((32.0 * math.pi * c00_b + lp_t) * (MS ** 2 - 4.0 / 3.0) / 3.0)
    Gamma_over_M = g ** 2 / (32.0 * math.pi * MS ** 2) * math.sqrt(1.0 - 4.0 / MS ** 2)
    c10_tree = g ** 2 / (32.0 * math.pi * (MS ** 2 - 4.0 / 3.0) ** 3)
    c10_1l = kappa1_exact * c00_b ** 2

    def f0_2S(s):
        return (-lp_t + g ** 2 / (MS ** 2 - s)) / (16.0 * math.pi) - (g ** 2 / (8.0 * math.pi * (4.0 - s))) * math.log(1.0 - (4.0 - s) / MS ** 2)

    def f2_2S(s):
        f2_t = (g ** 2 / (4.0 * math.pi * (4.0 - s))) * Q_ell(2, 2.0 * MS ** 2 / (4.0 - s) - 1.0)
        f2_1l, _ = integrate.quad(lambda t: 2.0 * t * 32.0 * math.pi * c00_b ** 2 * (t / math.sqrt(4.0 + t * t)) * Q_ell(2, 2.0 * (4.0 + t * t) / (4.0 - s) - 1.0), 0.0, np.inf, limit=150)
        return f2_t + f2_1l / (4.0 * math.pi ** 2 * (4.0 - s))

    mV0 = brentq(lambda s: 1.0 - math.sqrt((4.0 - s) / s) * f0_2S(s), 1e-14, 3.999)
    mV0_AB = 16.0 * c00_b ** 2 / (1.0 + 4.0 * c00_b ** 2)
    mV2 = brentq(lambda s: 1.0 - math.sqrt((4.0 - s) / s) * f2_2S(s), 1e-20, 3.99)
    mV2_1l = 4.0 * c00_b ** 4 / (2.5 ** 6)

    def eta_SS_fn(l, v):
        if v <= 4.0 * MS ** 2:
            return 0.0
        p = 0.5 * math.sqrt(v - 4.0)
        kS = 0.5 * math.sqrt(v - 4.0 * MS ** 2)
        x = (0.5 * v - MS ** 2) / (2.0 * p * kS)
        fSS = (-lps_t / (16.0 * math.pi) if l == 0 else 0.0) - (g ** 2 / (16.0 * math.pi * p * kS)) * Q_ell(l, x)
        return math.sqrt((v - 4.0) / v) * math.sqrt((v - 4.0 * MS ** 2) / v) * (fSS ** 2)

    c10_inel_SS = sum(
        integrate.quad(
            lambda y: (4.0 * MS ** 2 / y ** 2) * (2 * l + 1) * float(special.eval_legendre(l, 1.0 + (8.0 / 3.0) / (4.0 * MS ** 2 / y - 4.0)))
            * eta_SS_fn(l, 4.0 * MS ** 2 / y) / (math.sqrt((4.0 * MS ** 2 / y - 4.0) / (4.0 * MS ** 2 / y)) * ((4.0 * MS ** 2 / y - 4.0 / 3.0) ** 3)),
            1e-6, 1.0, limit=150,
        )[0] / (4.0 * math.pi)
        for l in [0, 2, 4]
    )

    if abs(c00_b - 0.05) < 1e-12:
        d0_sum, dB_sum, dAC20_sum = 0.0, 0.0, 0.0
        for l in [0, 2, 4]:
            nl = 16.0 * math.pi * (2 * l + 1)
            for mode in (0, 1, 2):
                def ig(y, l=l, nl=nl, mode=mode):
                    v = 4.0 * MS ** 2 / y
                    dv = 4.0 * MS ** 2 / (y * y)
                    e = eta_SS_fn(l, v)
                    rho = math.sqrt((v - 4.0) / v)
                    fac = dv * (1.0 - math.sqrt(max(0.0, 1.0 - e))) / rho * nl
                    if mode == 0:
                        return fac * c10_l(l, v)
                    elif mode == 1:
                        return fac * abs(wbar_unit(l, v))
                    return fac * abs(-20.0 * c10_l(l, v) + wbar_unit(l, v))
                val = integrate.quad(ig, 1e-6, 1.0, limit=100)[0]
                if mode == 0:
                    d0_sum += val
                elif mode == 1:
                    dB_sum += val
                else:
                    dAC20_sum += val
        Delta_SS_bench = (d0_sum, dB_sum, dAC20_sum)

    print(
        f"  L_2S c00={c00_b:5.3f}: MS={MS:6.3f}, Gam/M={Gamma_over_M:.4f}, "
        f"mV0^2={mV0:.4e} (AB {mV0_AB:.4e}, r={mV0/mV0_AB:.4f}), mV2^2={mV2:.3e} (1L {mV2_1l:.3e}), "
        f"c10_tree/c10_1L={c10_tree/c10_1l:.3f}, c10_inel_SS={c10_inel_SS:.3e}"
    )

assert Delta_SS_bench is not None and all(x > 0.0 for x in Delta_SS_bench)
print(f"  L_2S (c00=0.05) Theorem 1 deficits: D0={Delta_SS_bench[0]:.6e}, DB={Delta_SS_bench[1]:.6e}, DAC20={Delta_SS_bench[2]:.6e}")

Nc2, Nf2, C2F_3 = 3, 10, 4.0 / 3.0
b0_2S = (11.0 / 3.0) * Nc2 - (2.0 / 3.0) * Nf2
ky_2S = (6.0 * C2F_3 - b0_2S) / (2 * Nc2 * Nf2 + 2)
B_2S = 2.0 * b0_2S + 8 * Nc2 * Nf2 * ky_2S
C_2S = 48 * Nc2 * Nf2 * ky_2S ** 2
kl_2S = (-B_2S + math.sqrt(B_2S ** 2 + (40.0 / 3.0) * C_2S)) / (20.0 / 3.0)


def rg_taf_2S(t, z):
    g, y, lam = z
    return [
        -(b0_2S / (16.0 * math.pi ** 2)) * g ** 3,
        (y / (16.0 * math.pi ** 2)) * ((2 * Nc2 * Nf2 + 2) * y ** 2 - 6.0 * C2F_3 * g ** 2),
        (1.0 / (16.0 * math.pi ** 2)) * ((10.0 / 3.0) * lam ** 2 + 8 * Nc2 * Nf2 * lam * y ** 2 - 48 * Nc2 * Nf2 * y ** 4),
    ]


g_M2 = 1.8
lp_M2 = kl_2S * g_M2 ** 2
sol_2S_uv = integrate.solve_ivp(rg_taf_2S, (0.0, 50.0), [g_M2, math.sqrt(ky_2S) * g_M2, lp_M2], method="DOP853", rtol=1e-13, atol=1e-15)
g_uv2, y_uv2, lp_uv2 = sol_2S_uv.y[:, -1]
assert lp_uv2 > 0.0 and abs(y_uv2 ** 2 / g_uv2 ** 2 - ky_2S) < 1e-9 and abs(lp_uv2 / g_uv2 ** 2 - kl_2S) < 1e-8
Mmax_p = brentq(lambda M: 3.0 * g_max_exact(M, lp_M2, lp_M2 / 3.0, lp_M2) ** 2 / (M ** 2 - 4.0 / 3.0) - lp_M2 - 32.0 * math.pi * 0.002, 2.05, 500.0)
Ms_p = 0.9 * Mmax_p
g_p = math.sqrt((32.0 * math.pi * 0.002 + lp_M2) * (Ms_p ** 2 - 4.0 / 3.0) / 3.0)
mV0_p = brentq(lambda s: 1.0 - math.sqrt((4.0 - s) / s) * ((-lp_M2 + g_p ** 2 / (Ms_p ** 2 - s)) / (16.0 * math.pi) - (g_p ** 2 / (8.0 * math.pi * (4.0 - s))) * math.log(1.0 - (4.0 - s) / Ms_p ** 2)), 1e-12, 3.999)
print(f"L_{{TAF,2S}} (SU(3), Nf=10): ky*={ky_2S:.6f}, kl*={kl_2S:.6f}; mu=e^50 M_psi: lam={lp_uv2:.6f} > 0; c00=+0.002 -> MS={Ms_p:.3f}, mV0^2={mV0_p:.4e}")


# ==============================================================================
# SHARED DIRAC ALGEBRA FOR SECTIONS 5 & 6
# ==============================================================================
I2 = np.eye(2, dtype=complex)
Z2 = np.zeros((2, 2), dtype=complex)
s1 = np.array([[0, 1], [1, 0]], dtype=complex)
s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
s3 = np.array([[1, 0], [0, -1]], dtype=complex)
g0 = np.block([[I2, Z2], [Z2, -I2]])
gi = [np.block([[Z2, s], [-s, Z2]]) for s in (s1, s2, s3)]
gam = [g0, gi[0], gi[1], gi[2]]
g5 = 1j * g0 @ gi[0] @ gi[1] @ gi[2]
eta_diag = [1.0, -1.0, -1.0, -1.0]
gam_contra = [eta_diag[mu] * gam[mu] for mu in range(4)]


def slash(v):
    return v[0] * gam[0] - v[1] * gam[1] - v[2] * gam[2] - v[3] * gam[3]


def dot4(a, b):
    return a[0] * b[0] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3]


# ==============================================================================
# SECTION 5: THEOREM 4 — HEAVY-FERMION GLUEBALL AUDIT & RESONANT-FERMION TAF (M2)
# ==============================================================================
section("SECTION 5: Theorem 4 — Heavy-Fermion Glueball Audit & Resonant-Fermion TAF (M2)")


def compute_box_gg(E, theta, h1, h2, M=1.0, n_gl=6):
    """Exact 6-diagram 1-loop heavy-fermion box phi(p1)phi(p2) -> g^A(k1,h1)g^B(k2,h2)
    divided by N_f * y^2 * (alpha_s/pi) * T_R * delta^{AB}. Precomputes S4 per permutation."""
    p1 = np.array([E, E * math.sin(theta), 0.0, E * math.cos(theta)], dtype=complex)
    p2 = np.array([E, -E * math.sin(theta), 0.0, -E * math.cos(theta)], dtype=complex)
    k1 = np.array([E, 0.0, 0.0, E], dtype=complex)
    k2 = np.array([E, 0.0, 0.0, -E], dtype=complex)
    e1s = np.array([0.0, 1.0, -1j * h1, 0.0], dtype=complex) / math.sqrt(2.0)
    e2s = np.array([0.0, 1.0, +1j * h2, 0.0], dtype=complex) / math.sqrt(2.0)
    all_verts = [g5, g5, 1j * slash(e1s), 1j * slash(e2s)]
    all_moms = [p1, p2, -k1, -k2]
    perms = [(0,) + perm for perm in itertools.permutations([1, 2, 3])]

    nodes, weights = np.polynomial.legendre.leggauss(n_gl)
    u = 0.5 * (nodes + 1.0)
    w = 0.5 * weights

    # Precompute S4 and VG matrices per permutation (huge speedup!)
    perm_data = []
    for perm in perms:
        V = [all_verts[idx] for idx in perm]
        moms = [all_moms[idx] for idx in perm]
        s_vec = [moms[0], moms[0] + moms[1], moms[0] + moms[1] + moms[2], np.zeros(4, dtype=complex)]
        s_sq = [dot4(sv, sv) for sv in s_vec]
        S4 = 0.0j
        for mu in range(4):
            gm, em = gam_contra[mu], eta_diag[mu]
            V0m, V1m, V2m, V3m = V[0] @ gm, V[1] @ gm, V[2] @ gm, V[3] @ gm
            for nu in range(4):
                gn, en = gam_contra[nu], eta_diag[nu]
                V1n, V2n, V3n = V[1] @ gn, V[2] @ gn, V[3] @ gn
                S4 += em * en * (
                    np.trace(V0m @ V1m @ V2n @ V3n)
                    + np.trace(V0m @ V1n @ V2m @ V3n)
                    + np.trace(V0m @ V1n @ V2n @ V3m)
                )
        VG = [[V[k] @ gam_contra[mu] for k in range(4)] for mu in range(4)]
        perm_data.append((V, s_vec, s_sq, S4, VG))

    I_tot = 0.0j
    UV_tot = 0.0j
    eye4 = M * np.eye(4, dtype=complex)
    for i1 in range(n_gl):
        u1, w1 = u[i1], w[i1]
        for i2 in range(n_gl):
            u2, w2 = u[i2], w[i2]
            for i3 in range(n_gl):
                u3, w3 = u[i3], w[i3]
                jac = w1 * w2 * w3 * ((1.0 - u1) ** 2) * (1.0 - u2)
                x = (u1, (1.0 - u1) * u2, (1.0 - u1) * (1.0 - u2) * u3, (1.0 - u1) * (1.0 - u2) * (1.0 - u3))
                for V, s_vec, s_sq, S4, VG in perm_data:
                    Psh = x[0] * s_vec[0] + x[1] * s_vec[1] + x[2] * s_vec[2]
                    Delta = M * M + dot4(Psh, Psh) - (x[0] * s_sq[0] + x[1] * s_sq[1] + x[2] * s_sq[2])
                    M0 = [V[k] @ (slash(s_vec[k] - Psh) + eye4) for k in range(4)]
                    C0 = np.trace(M0[0] @ M0[1] @ M0[2] @ M0[3])
                    C2 = 0.0j
                    for mu in range(4):
                        G0 = VG[mu]
                        C2 += eta_diag[mu] * (
                            np.trace(G0[0] @ G0[1] @ M0[2] @ M0[3])
                            + np.trace(G0[0] @ M0[1] @ G0[2] @ M0[3])
                            + np.trace(G0[0] @ M0[1] @ M0[2] @ G0[3])
                            + np.trace(M0[0] @ G0[1] @ G0[2] @ M0[3])
                            + np.trace(M0[0] @ G0[1] @ M0[2] @ G0[3])
                            + np.trace(M0[0] @ M0[1] @ G0[2] @ G0[3])
                        )
                    I_tot += jac * (C0 / (Delta * Delta) - C2 / (2.0 * Delta) - 0.25 * S4 * np.log(Delta))
                    UV_tot += jac * 0.25 * S4
    return -0.25 * I_tot, -0.25 * UV_tot


# 5a. Verify Pauli-Villars subtracted 1-loop heavy-fermion EFT matching:
#     L_eff = c_G phi^2 G^2 + c_T (d_mu phi)(d_nu phi) T_YM^{mu nu}
#     c_G = +N_f T_R y^2 alpha_s / (12 pi M_psi^2), c_T = +N_f T_R y^2 alpha_s / (12 pi M_psi^4)
print("5a. Pauli-Villars 1-loop box matching phi phi -> g g (M_psi = 1, M_PV = 1e4):")
for h1, h2, label in [(+1, +1, "++ (J=0, c_G)"), (+1, -1, "+- (J=2, c_T)")]:
    for E, th in [(0.01, math.pi / 2), (0.05, math.pi / 2), (0.05, math.pi / 4)]:
        s = 4.0 * E * E
        a1, uv1 = compute_box_gg(E, th, h1, h2, M=1.0, n_gl=6)
        aPV, _ = compute_box_gg(E, th, h1, h2, M=1e4, n_gl=6)
        assert abs(uv1) < 1e-14
        a = (a1 - aPV).real
        if h1 == h2:
            val = a / s
            assert abs(val - 1.0 / 3.0) < 1e-3
            print(f"  {label} E={E:.2f}, th={th:.3f}: M_PV/s = {val:+.10f} (exact +1/3 = +0.3333333333)")
        else:
            val = 4.0 * a / (s * s * math.sin(th) ** 2)
            assert abs(val - 1.0 / 12.0) < 1e-4
            print(f"  {label} E={E:.2f}, th={th:.3f}: 4*M_PV/(s^2 sin^2 th) = {val:+.10f} (exact +1/12 = +0.0833333333)")

# Verify massive spin-2 polarization sum sum_pol |eps_{mu nu} p1^mu p1^nu|^2 = (2/3) |p1|^4
e_pol = [
    np.array([[1, 0, 0], [0, -1, 0], [0, 0, 0]], dtype=float) / math.sqrt(2.0),
    np.array([[1, 0, 0], [0, 1, 0], [0, 0, -2]], dtype=float) / math.sqrt(6.0),
    np.array([[0, 1, 0], [1, 0, 0], [0, 0, 0]], dtype=float) / math.sqrt(2.0),
    np.array([[0, 0, 1], [0, 0, 0], [1, 0, 0]], dtype=float) / math.sqrt(2.0),
    np.array([[0, 0, 0], [0, 0, 1], [0, 1, 0]], dtype=float) / math.sqrt(2.0),
]
p3_chk = np.array([0.0, 0.0, 0.5])
pol_sum = sum((p3_chk @ e @ p3_chk) ** 2 for e in e_pol)
assert abs(pol_sum - (2.0 / 3.0) * (np.dot(p3_chk, p3_chk) ** 2)) < 1e-15

# Continuum SU(3) lattice glueball matrix elements from Meyer (arXiv:0808.3151, JHEP 01 (2009) 071):
# M_S r_0 = 3.958(47), M_T r_0 = 5.878(77), s r_0^3 = 11.6(1.1), t r_0^3 = 7.1(1.4), Lambda_MS r_0 = 0.60(5)
f0_theta = 11.6 / (3.958 ** 3)
f2_T = math.sqrt(2.0) * 7.1 / (5.878 ** 3)
r_TS_meyer = 5.878 / 3.958
print(f"\n5b. Meyer (0808.3151) continuum SU(3) glueball matrix elements:")
print(f"  f_0^(theta) = {f0_theta:.5f}, f_2 = {f2_T:.5f}, M_T/M_S = {r_TS_meyer:.4f} (< 2 => G_2++ pure-glue stable)")
print("  Previous Theorem 4 (SU(3), Nf=6, ky*=1/39) heavy-fermion glueball partial widths:")
ky_old = 1.0 / 39.0
for gM, rM2 in [(1.8, 0.5), (1.8, 0.2), (1.8, 0.1), (1.4, 0.1)]:
    yM = math.sqrt(ky_old) * gM
    asM = gM ** 2 / (4.0 * math.pi)
    rM0 = rM2 / r_TS_meyer
    G0_M0 = (f0_theta ** 2 / (8712.0 * math.pi)) * (36.0 * (yM ** 4)) * (rM0 ** 4)
    G2_M2 = (f2_T ** 2 / (552960.0 * math.pi ** 3)) * (36.0 * (yM ** 4) * (asM ** 2)) * (rM2 ** 8)
    assert G2_M2 < 1e-13
    print(f"    g={gM:.1f}, M_2/M_psi={rM2:.1f}: Gamma_0/M_0 = {G0_M0:.3e}, Gamma_2/M_2 = {G2_M2:.3e} (<< AC ~0.15)")

# 5c. Pseudoscalar Yukawa 1-loop box limit M^4 c10_box(t=0)/(d_R Nf y^4) = 1/(30720 pi^3)
def ImT_yukawa_asymp(x):
    val, _ = integrate.quad(lambda z: 8.0 * (1.0 + (x - 1.0) * (1.0 - z * z)) * (x - 1.0) * z * z / ((x - (x - 1.0) * z * z) ** 2), -1.0, 1.0, limit=200)
    return (1.0 / (32.0 * math.pi)) * (math.sqrt(x - 1.0) / (2.0 * math.sqrt(x))) * val


exact_eh = 1.0 / (30720.0 * math.pi ** 3)
asymp_eh, _ = integrate.quad(lambda x: ImT_yukawa_asymp(x) / (16.0 * x ** 3), 1.0, np.inf, limit=200)
asymp_eh /= (32.0 * math.pi ** 2)
assert abs(asymp_eh / exact_eh - 1.0) < 1e-6
print(f"\n5c. Pseudoscalar 1-loop box limit: M^4 c10(t=0)/(N_D y^4) = {asymp_eh:.12e} vs 1/(30720 pi^3) = {exact_eh:.12e}")

# 5d. Resonant-fermion TAF models (M_psi ~ Lambda): 1-loop & 2-loop b0, b1, fixed rays, 50 e-folds UV & IR-attractor, constituent B_2
print("\n5d. Resonant-fermion TAF models (M_psi = r*Lambda) — UV fixed rays & constituent B_2:")
taf_models = [
    ("SU(3), Nf=6 fund (3)", 3, 6, 3, 0.5, 4.0 / 3.0, 3.0, 1.8),
    ("SU(2), Nf=1 adj  (3)", 2, 1, 3, 2.0, 2.0, 2.0, 1.8),
    ("SU(3), Nf=1 sym  (6)", 3, 1, 6, 2.5, 10.0 / 3.0, 3.0, 1.5),
]
for name, Nc, Nf, dR, TR, C2R, C2G, g_init in taf_models:
    b0 = (11.0 / 3.0) * C2G - (4.0 / 3.0) * Nf * TR
    b1 = (34.0 / 3.0) * (C2G ** 2) - (20.0 / 3.0) * C2G * Nf * TR - 4.0 * C2R * Nf * TR
    ND = Nf * dR
    ky = (6.0 * C2R - b0) / (2.0 * ND + 3.0)
    B_q = 2.0 * b0 + 8.0 * ND * ky
    C_q = 48.0 * ND * (ky ** 2)
    kl = (-B_q + math.sqrt(B_q * B_q + 12.0 * C_q)) / 6.0
    assert b0 > 0.0 and b1 > 0.0 and ky > 0.0 and kl > 0.0

    def rg_mod(t, z, b0=b0, ND=ND, C2R=C2R):
        g, y, lp = z
        return [
            -(b0 / (16.0 * math.pi ** 2)) * (g ** 3),
            (y / (16.0 * math.pi ** 2)) * ((2.0 * ND + 3.0) * (y ** 2) - 6.0 * C2R * (g ** 2)),
            (1.0 / (16.0 * math.pi ** 2)) * (3.0 * (lp ** 2) + 8.0 * ND * lp * (y ** 2) - 48.0 * ND * (y ** 4)),
        ]

    g50_exact = g_init / math.sqrt(1.0 + 2.0 * b0 * (g_init ** 2) * 50.0 / (16.0 * math.pi ** 2))
    sol_fwd = integrate.solve_ivp(rg_mod, (0.0, 50.0), [g_init, math.sqrt(ky) * g_init, kl * g_init * g_init], method="DOP853", rtol=1e-13, atol=1e-15)
    gu, yu, lu = sol_fwd.y[:, -1]
    assert lu > 0.0 and abs(gu - g50_exact) < 1e-10 and abs(yu * yu / (gu * gu) - ky) < 1e-9 and abs(lu / (gu * gu) - kl) < 1e-7
    sol_bwd = integrate.solve_ivp(rg_mod, (50.0, 0.0), [g50_exact, 0.9 * math.sqrt(ky) * g50_exact, 1.1 * kl * g50_exact ** 2], method="DOP853", rtol=1e-12, atol=1e-14)
    gi_b, yi_b, li_b = sol_bwd.y[:, -1]
    assert abs(yi_b ** 2 / gi_b ** 2 - ky) < abs(0.81 * ky - ky) and li_b > 0.0
    if Nc == 2 or dR == 6:
        assert abs(yi_b ** 2 / gi_b ** 2 - ky) / ky < 0.02 and abs(li_b / gi_b ** 2 - kl) / kl < 0.02
    # Constituent ^3P_2 -> phi phi / ^3P_2 -> gg ratio at r -> 0: (1/12) * (dR/(TR*C2R)) * ky^2
    rat_pp_gg = (1.0 / 12.0) * (dR / (TR * C2R)) * (ky ** 2)
    B2_const = rat_pp_gg / (1.0 + rat_pp_gg)
    print(f"  {name:21s}: b0={b0:5.2f}, b1={b1:5.2f}, ky*={ky:.6f}, kl*={kl:.6f}, g(e^50)={gu:.5f}, G(pp)/G(gg)={rat_pp_gg:.5f}, B_2={B2_const:.5f}")

# 5e. Dispersive spin-2 resonance lower bound & RG exponential ceiling check
x2_D = 1.0 + (8.0 / 3.0) / (3.4 ** 2 - 4.0)
c10_R2_D = (5.0 / math.sqrt((3.4 ** 2 - 4.0) / 3.4 ** 2)) * (0.15 * 3.4 ** 2) / ((3.4 ** 2 - 4.0 / 3.0) ** 3) * float(special.eval_legendre(2, x2_D))
print(f"\n5e. Dispersive spin-2 bound at prevertex D (M_2=3.4, Gam/M=0.15, B_2=1): c10^(R2) = {c10_R2_D:.5f} (< c10^D = 0.034)")
print(f"    1-loop RG ceiling exp(pi/(6|c00|)): at |c00|=0.25 -> {math.exp(math.pi/(6*0.25)):.2f} m; at |c00|=0.10 -> {math.exp(math.pi/(6*0.10)):.1f} m; at |c00|=0.05 -> {math.exp(math.pi/(6*0.05)):.1e} m")


# ==============================================================================
# SECTION 6: THEOREM 5 — PHASE BC LINEAR YUKAWA REALIZATION (ALL EVEN J) & OBSTRUCTIONS
# ==============================================================================
section("SECTION 6: Theorem 5 — Revised L_BC^(Yuk) All-Spin Decays & Spin-2 Obstructions")


def u_spinor(p, s):
    E = p[0]
    M = math.sqrt(max(0.0, dot4(p, p)))
    chi = np.array([1.0, 0.0], dtype=complex) if s == 0 else np.array([0.0, 1.0], dtype=complex)
    pdotS = p[1] * s1 + p[2] * s2 + p[3] * s3
    return math.sqrt(E + M) * np.concatenate([chi, (pdotS @ chi) / (E + M)])


def v_spinor(p, s):
    E = p[0]
    M = math.sqrt(max(0.0, dot4(p, p)))
    eta_s = np.array([0.0, 1.0], dtype=complex) if s == 0 else np.array([-1.0, 0.0], dtype=complex)
    pdotS = p[1] * s1 + p[2] * s2 + p[3] * s3
    return math.sqrt(E + M) * np.concatenate([(pdotS @ eta_s) / (E + M), eta_s])


def triplet_uvbar(k_vec, Sz, M=1.0):
    E = math.sqrt(M * M + float(np.dot(k_vec, k_vec)))
    k1 = np.array([E, k_vec[0], k_vec[1], k_vec[2]])
    k2 = np.array([E, -k_vec[0], -k_vec[1], -k_vec[2]])

    def outer(s1_i, s2_i):
        u = u_spinor(k1, s1_i)
        v = v_spinor(k2, s2_i)
        return np.outer(u, v.conj() @ g0)

    if Sz == +1:
        return outer(0, 0)
    elif Sz == 0:
        return (outer(0, 1) + outer(1, 0)) / math.sqrt(2.0)
    return outer(1, 1)


def amp_qq_phiphi(k_vec, Sz, m_phi, M=1.0):
    E = math.sqrt(M * M + float(np.dot(k_vec, k_vec)))
    k1 = np.array([E, k_vec[0], k_vec[1], k_vec[2]])
    p_mag = math.sqrt(E * E - m_phi * m_phi)
    p1 = np.array([E, 0.0, 0.0, p_mag])
    p2 = np.array([E, 0.0, 0.0, -p_mag])
    q1, q2 = k1 - p1, k1 - p2
    O = (g5 @ (slash(q1) + M * np.eye(4)) @ g5) / (dot4(q1, q1) - M * M) + (g5 @ (slash(q2) + M * np.eye(4)) @ g5) / (dot4(q2, q2) - M * M)
    return -np.trace(triplet_uvbar(k_vec, Sz, M=M) @ O)


def amp_qq_gg(k_vec, Sz, h1, h2, M=1.0):
    E = math.sqrt(M * M + float(np.dot(k_vec, k_vec)))
    k1 = np.array([E, k_vec[0], k_vec[1], k_vec[2]])
    p1 = np.array([E, 0.0, 0.0, E])
    p2 = np.array([E, 0.0, 0.0, -E])
    e1 = np.array([0.0, 1.0, 1j * h1, 0.0]) / math.sqrt(2.0)
    e2 = np.array([0.0, 1.0, -1j * h2, 0.0]) / math.sqrt(2.0)
    q1, q2 = k1 - p1, k1 - p2
    O = (slash(e1.conj()) @ (slash(q1) + M * np.eye(4)) @ slash(e2.conj())) / (dot4(q1, q1) - M * M) + (
        slash(e2.conj()) @ (slash(q2) + M * np.eye(4)) @ slash(e1.conj())
    ) / (dot4(q2, q2) - M * M)
    return -np.trace(triplet_uvbar(k_vec, Sz, M=M) @ O)


# 6a. Cross-check Barbieri-Gatto-Kogerler ^3P_0, ^3P_2 -> gamma gamma normalization
e_sph = {
    +1: np.array([-1.0, -1j, 0.0]) / math.sqrt(2.0),
    0: np.array([0.0, 0.0, 1.0]),
    -1: np.array([+1.0, -1j, 0.0]) / math.sqrt(2.0),
}


def grad_k(func, eps=1e-5):
    g = np.zeros(3, dtype=complex)
    for i in range(3):
        dk = np.zeros(3)
        dk[i] = eps
        g[i] = (func(dk) - func(-dk)) / (2.0 * eps)
    return g


pref_P = math.sqrt(3.0 / (4.0 * math.pi))


def M_3P_gg(J, Jz, h1, h2):
    cg_map = {
        (0, 0): [(+1, -1, 1 / math.sqrt(3)), (0, 0, -1 / math.sqrt(3)), (-1, +1, 1 / math.sqrt(3))],
        (2, 2): [(+1, +1, 1.0)],
        (2, 1): [(+1, 0, 1 / math.sqrt(2)), (0, +1, 1 / math.sqrt(2))],
        (2, 0): [(+1, -1, 1 / math.sqrt(6)), (0, 0, 2 / math.sqrt(6)), (-1, +1, 1 / math.sqrt(6))],
        (2, -1): [(-1, 0, 1 / math.sqrt(2)), (0, -1, 1 / math.sqrt(2))],
        (2, -2): [(-1, -1, 1.0)],
    }
    return -1j * pref_P * sum(c * np.dot(e_sph[mL], grad_k(lambda kv: amp_qq_gg(kv, Sz, h1, h2))) for mL, Sz, c in cg_map[(J, Jz)])


c_P0_gg = (16.0 * math.pi ** 2) / (64.0 * math.pi) * sum(abs(M_3P_gg(0, 0, h1, h2)) ** 2 for h1 in (+1, -1) for h2 in (+1, -1))
c_P2_gg = (16.0 * math.pi ** 2) / (64.0 * math.pi * 5.0) * sum(abs(M_3P_gg(2, Jz, h1, h2)) ** 2 for Jz in (-2, -1, 0, 1, 2) for h1 in (+1, -1) for h2 in (+1, -1))
assert abs(c_P0_gg - 9.0) < 1e-8 and abs(c_P2_gg - 2.4) < 1e-8 and abs(c_P2_gg / c_P0_gg - 4.0 / 15.0) < 1e-9
print(f"6a. BGK ^3P_J -> gamma gamma cross-check: P0={c_P0_gg:.8f} (9), P2={c_P2_gg:.8f} (12/5), ratio={c_P2_gg/c_P0_gg:.8f} (4/15)")

# 6b. Exact 3D spherical-harmonic verification of ^3P_0 and ^3(J-1)_J -> phi phi for J = 0, 2, 4, 6
def Y_lm(l, m, th, ph):
    if hasattr(special, "sph_harm_y"):
        return special.sph_harm_y(l, m, th, ph)
    return special.sph_harm(m, l, ph, th)


def project_c_Lm(L, mL, Sz, r_val, k_rad, n_th=20, n_ph=8):
    z_nodes, z_w = np.polynomial.legendre.leggauss(n_th)
    ph_nodes = np.linspace(0.0, 2.0 * math.pi, n_ph, endpoint=False)
    dph = 2.0 * math.pi / n_ph
    tot = 0.0j
    for iz in range(n_th):
        cth = z_nodes[iz]
        sth = math.sqrt(max(0.0, 1.0 - cth * cth))
        th = math.acos(cth)
        for ph in ph_nodes:
            kv = np.array([k_rad * sth * math.cos(ph), k_rad * sth * math.sin(ph), k_rad * cth])
            tot += z_w[iz] * dph * np.conj(Y_lm(L, mL, th, ph)) * amp_qq_phiphi(kv, Sz, r_val, M=1.0)
    return tot / (k_rad ** L)


print("6b. Exact Dirac-spinor 3D projection vs closed-form all-even-J formula for ^3(J-1)_J -> phi phi:")
# Check ^3P_0 (J=0, L=1)
for r_val in [0.0, 0.3, 0.6]:
    beta = math.sqrt(1.0 - r_val * r_val)
    cg_P0 = [(+1, -1, 1 / math.sqrt(3)), (0, 0, -1 / math.sqrt(3)), (-1, +1, 1 / math.sqrt(3))]
    M_P0 = -1j * pref_P * sum(c * np.dot(e_sph[mL], grad_k(lambda kv: amp_qq_phiphi(kv, Sz, r_val))) for mL, Sz, c in cg_P0)
    G_P0_num = beta / (64.0 * math.pi) * (abs(M_P0) ** 2)
    G_P0_ana = (1.0 / (2.0 * math.pi ** 2)) * (beta ** 5) / ((2.0 - r_val ** 2) ** 4)
    assert abs(G_P0_num / G_P0_ana - 1.0) < 1e-7
    print(f"  J=0 (^3P_0), r={r_val:.1f}: num={G_P0_num:.8e}, analytic={G_P0_ana:.8e}, ratio={G_P0_num/G_P0_ana:.9f}")

# Check J = 2, 4, 6 (^3P_2, ^3F_4, ^3H_6)
for J in [2, 4, 6]:
    L = J - 1
    cg = {+1: math.sqrt(L / (2.0 * (2 * L + 1))), 0: math.sqrt((L + 1) / (2 * L + 1)), -1: math.sqrt(L / (2.0 * (2 * L + 1)))}
    pref = float(special.factorial2(2 * L + 1)) / (4.0 * math.pi * math.factorial(L))
    for r_val in [0.0, 0.3, 0.6]:
        beta = math.sqrt(1.0 - r_val * r_val)
        k1, k2 = (0.01, 0.02) if J <= 4 else (0.04, 0.06)

        def get_M(kr):
            return ((-1j) ** L) * pref * sum(cg[mL] * project_c_Lm(L, mL, -mL, r_val, kr) for mL in (+1, 0, -1))

        M1, M2 = get_M(k1), get_M(k2)
        M0 = (k2 * k2 * M1 - k1 * k1 * M2) / (k2 * k2 - k1 * k1)
        G_num = beta / (64.0 * math.pi) * (abs(M0) ** 2) / (2 * J + 1)
        rel_fac = 1.0 if J == 2 else (4.0 - 4.0 * r_val ** 2 - r_val ** 4) / (8.0 * (1.0 - r_val ** 2))
        G_ana = ((2.0 ** (2 * J - 5)) * J / (math.pi ** 2 * (2 * J + 1))) * (rel_fac ** 2) * (beta ** (2 * J + 1)) / ((2.0 - r_val ** 2) ** (2 * J))
        assert abs(G_num / G_ana - 1.0) < 1e-4
        print(f"  J={J} (L={L}),   r={r_val:.1f}: num={G_num:.8e}, analytic={G_ana:.8e}, ratio={G_num/G_ana:.9f}")

# 6c. Large-N_c benchmark table for revised L_BC^(Yuk) (M_psi = 4m, lam_t = 3.0, y_tilde = 1.5)
M_psi_bc, lam_t_bc, yt_bc = 4.0, 3.0, 1.5
r_bc = 1.0 / M_psi_bc
beta_bc = math.sqrt(1.0 - r_bc * r_bc)
print(f"\n6c. Large-N_c benchmark for L_BC^(Yuk) (M_psi={M_psi_bc:.1f}m, lam_t={lam_t_bc:.1f}, y_tilde={yt_bc:.1f}):")
BR_inf_bc = (16.0 / 3.0 * (beta_bc ** 5) / ((2.0 - r_bc ** 2) ** 4) * (yt_bc ** 4) / (lam_t_bc ** 2))
BR_inf_bc = BR_inf_bc / (1.0 + BR_inf_bc)
for Nc in [10, 30, 100, 1000]:
    a_eff = ((Nc ** 2 - 1.0) / (2.0 * Nc ** 2)) * (lam_t_bc / (4.0 * math.pi))
    M2 = 2.0 * M_psi_bc - 0.25 * M_psi_bc * (a_eff ** 2) / 4.0
    R1_sq = ((M_psi_bc * a_eff) ** 5) / 768.0
    R3_sq = (36.0 / 40320.0) * ((M_psi_bc * a_eff / 4.0) ** 9)
    G_P2_pp = (1.0 / (5.0 * math.pi ** 2)) * (yt_bc ** 4 / Nc) * (beta_bc ** 5 / ((2.0 - r_bc ** 2) ** 4)) * R1_sq / (M_psi_bc ** 4)
    G_P2_gg = (3.0 / (80.0 * math.pi ** 2)) * ((Nc ** 2 - 1.0) / (Nc ** 3)) * (lam_t_bc ** 2) * R1_sq / (M_psi_bc ** 4)
    BR_P2 = G_P2_pp / (G_P2_pp + G_P2_gg)
    x2 = 1.0 + (8.0 / 3.0) / (M2 ** 2 - 4.0)
    Dc10_P2 = 5.0 * G_P2_pp * M2 * (0.5 * (3.0 * x2 * x2 - 1.0)) / (math.sqrt((M2 ** 2 - 4.0) / M2 ** 2) * ((M2 ** 2 - 4.0 / 3.0) ** 3))
    fac_J4 = (4.0 - 4.0 * r_bc ** 2 - r_bc ** 4) / (8.0 * (1.0 - r_bc ** 2))
    G_F4_pp = (32.0 / (9.0 * math.pi ** 2)) * (fac_J4 ** 2) * (yt_bc ** 4 / Nc) * (beta_bc ** 9 / ((2.0 - r_bc ** 2) ** 8)) * R3_sq / (M_psi_bc ** 8)
    print(f"  N_c={Nc:4d}: M_2={M2:.4f}m, G(P2->pp)={G_P2_pp:.4e}, G(P2->gg)={G_P2_gg:.4e}, BR(P2->pp)={BR_P2:.6f}, N_c*Dc10={Nc*Dc10_P2:.4e}, N_c*G(F4->pp)={Nc*G_F4_pp:.4e}")
assert abs(BR_P2 - BR_inf_bc) < 1e-5
a_eff_inf = lam_t_bc / (8.0 * math.pi)
Delta1_sq = yt_bc * math.sqrt(2.0 * M_psi_bc / math.pi) * math.sqrt(0.5 * (M_psi_bc * a_eff_inf) ** 3)
theta1 = Delta1_sq / ((2.0 * M_psi_bc) ** 2 - 1.0)
print(f"  N_c->inf limit: BR(P2->pp) = {BR_inf_bc:.6f} (O(1) in (0,1)!), phi-eta_1 mixing theta_1 = {theta1:.5f} (Z_phi = {1.0/(1.0+theta1**2):.6f})")

# 6d. Retained Theorem 5.2 spin-2 threshold obstructions (Yukawa BGM + interlacing, hard-core, lattice YM ordering)
def shoot_yukawa_zero_E(g, l, R=40.0):
    r0 = 1e-5
    c1 = -g / (2.0 * (l + 1))
    c2 = g * (1.0 - c1) / (4.0 * l + 6.0)
    u0 = (r0 ** (l + 1)) * (1.0 + c1 * r0 + c2 * r0 * r0)
    up0 = (r0 ** l) * ((l + 1) + (l + 2) * c1 * r0 + (l + 3) * c2 * r0 * r0)
    sol = integrate.solve_ivp(lambda r, y: [y[1], (l * (l + 1) / (r * r) - g * math.exp(-r) / r) * y[0]], (r0, R), [u0, up0], method="DOP853", rtol=1e-12, atol=1e-14)
    return R * sol.y[1, -1] + l * sol.y[0, -1]


yukawa_specs = [("1s", 0, 1.5, 1.8), ("2s", 0, 6.0, 6.8), ("2p", 1, 8.8, 9.3), ("3s", 0, 14.0, 14.8), ("3p", 1, 17.4, 18.0), ("3d", 2, 21.5, 22.3), ("4s", 0, 24.5, 26.0)]
g_crits = {}
print("\n6d. Yukawa critical couplings (BGM ordering, DOP853 shooting R=40 vs R=50):")
for name, l, lo, hi in yukawa_specs:
    gc40 = brentq(lambda g: shoot_yukawa_zero_E(g, l, R=40.0), lo, hi, xtol=1e-12)
    gc50 = brentq(lambda g: shoot_yukawa_zero_E(g, l, R=50.0), lo, hi, xtol=1e-12)
    assert abs(gc40 - gc50) < 1e-11
    g_crits[name] = gc40
    print(f"  {name} (l={l}): g_crit = {gc40:.10f} (R=50 diff {abs(gc40-gc50):.2e})")
assert g_crits["1s"] < g_crits["2s"] < g_crits["2p"] < g_crits["3s"] < g_crits["3p"] < g_crits["3d"] < g_crits["4s"]


def fd_hardcore_ground(g, l, r_core, N=800, R=30.0):
    h = (R - r_core) / (N + 1)
    r = np.linspace(r_core + h, R - h, N)
    diag = 2.0 / (h * h) + l * (l + 1) / (r * r) - g * np.exp(-r) / r
    off = -np.ones(N - 1) / (h * h)
    return float(linalg.eigh_tridiagonal(diag, off, eigvals_only=True, select="i", select_range=(0, 0))[0])


for rc in [0.1, 0.5, 1.0]:
    g_3d_rc = brentq(lambda g: fd_hardcore_ground(g, 2, rc), 20.0, 45.0, xtol=1e-5)
    E_1s_rc = fd_hardcore_ground(g_3d_rc, 0, rc)
    assert E_1s_rc < -1.0
    print(f"  Hard-core r_core*M_S = {rc:.1f}: g_3d = {g_3d_rc:.4f}, E_1s = {E_1s_rc:.4f} < 0")

def g3_spin2_pole(M2):
    v = M2 * M2
    x = 1.0 + (8.0 / 3.0) / (v - 4.0)
    P2 = 0.5 * (3.0 * x * x - 1.0)
    P2p = 3.0 * x
    return 3.0 / (v - 4.0 / 3.0) - 4.0 * P2p / ((v - 4.0) * P2)


# Exact algebraic identity and strict monotonicity of g3^(J=2)(M2) for u = 3*(M2^2 - 4) > 0:
# g3(u) = -9 * (3 u^2 + 40 u + 160) / ((u + 8) * (u^2 + 24 u + 96))
# d/du [g3(u)] = 9 * (P*Q' - P'*Q) / Q^2, with P = 3u^2 + 40u + 160, Q = u^3 + 32u^2 + 288u + 768
def _poly_mul(a, b):
    res = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            res[i + j] += ai * bj
    return res


P_g3, Pp_g3 = [160, 40, 3], [40, 6]
Q_g3, Qp_g3 = [768, 288, 32, 1], [288, 64, 3]
pq_m_qp = [a - b for a, b in zip(_poly_mul(P_g3, Qp_g3), _poly_mul(Pp_g3, Q_g3))]
assert pq_m_qp == [15360, 5632, 896, 80, 3] and all(c > 0 for c in pq_m_qp)
for M2_chk in [2.001, 2.5, 2.8294, 2.8746, 2.9941, 3.4, 5.0]:
    u_chk = 3.0 * (M2_chk * M2_chk - 4.0)
    g3_rat = -9.0 * (3.0 * u_chk ** 2 + 40.0 * u_chk + 160.0) / ((u_chk + 8.0) * (u_chk ** 2 + 24.0 * u_chk + 96.0))
    assert abs(g3_spin2_pole(M2_chk) - g3_rat) < 1e-14

g3_l2_th = g3_spin2_pole(2.0 + 1e-7)
assert abs(g3_l2_th - (-15.0 / 8.0)) < 1e-5
print("\n6e. Single spin-2 pole g3^(J=2)(M_2): exact monotonicity & pure-YM vs q-qbar benchmarks:")
print(f"  General M_0++ < M_2++ with M_0++ >= 2m => M_2++ > 2m only => g3^(J=2) > {g3_l2_th:.6f} (-15/8; Cusp C: -1.946)")
print(f"  Algebraic dg3/du numerator coeffs (ascending u = 3(M_2^2-4)): {pq_m_qp} (all > 0 => strictly increasing)")

# Pure SU(N_c) Yang-Mills glueball lattice benchmarks ONLY (Athenodorou & Teper 2007.06422, 2106.00364)
ym_benchmarks = [
    ("Pure SU(2) YM (2106.00364)",   3.781, 0.023, 5.349, 0.020),
    ("Pure SU(3) YM (2007.06422/21)", 3.405, 0.021, 4.894, 0.022),
    ("Pure SU(inf) YM (2106.00364)", 3.072, 0.014, 4.599, 0.014),
]
for label, m0, e0, m2, e2 in ym_benchmarks:
    r = m2 / m0
    er = r * math.sqrt((e2 / m2) ** 2 + (e0 / m0) ** 2)
    M2_min = 2.0 * r
    eM2 = 2.0 * er
    g3_min = g3_spin2_pole(M2_min)
    print(f"  {label:30s}: M_2++/M_0++ = {r:.4f}({int(round(er*10000))}) => M_2++ >= {M2_min:.3f}({int(round(eM2*1000))}) m, g3 >= {g3_min:.6f}")

# Contrast with PDG 2024 q-qbar (L=1 P-wave) mesons (central-potential L=0 vs L=2 does NOT apply)
qq_benchmarks = [
    ("Charmonium chi_c2/chi_c0 (1P)", 3414.71, 3556.17),
    ("Bottomonium chi_b2/chi_b0 (1P)", 9859.44, 9912.21),
    ("Light q-qbar a_2(1320)/a_0(1450)", 1439.0, 1318.2),
]
for label, m0, m2 in qq_benchmarks:
    r = m2 / m0
    if r > 1.0:
        M2_min = 2.0 * r
        print(f"  {label:33s}: M_2++/M_0++ = {r:.4f} => if M_0++>=2m: M_2++ >= {M2_min:.3f} m, g3 >= {g3_spin2_pole(M2_min):.6f}")
    else:
        print(f"  {label:33s}: M_2++/M_0++ = {r:.4f} (< 1: inverted L=1 ordering!)")

elapsed = time.time() - t_start
print("\n" + "=" * 78)
print(f"ALL VERIFICATIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 78)
sys.exit(0)
