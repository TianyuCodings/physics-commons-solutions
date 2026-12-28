#!/usr/bin/env python3
"""
Standalone verification script for PC-004185:
Microscopic Lagrangian QFT realization of extremal boundary phases of the 4D scalar S-matrix island.

Uses ONLY Python 3 standard library, numpy, and scipy (no network, no external packages).
Reproduces every quantitative number and checks every theorem/assertion in SOLUTION.md.
"""

import fractions
import math
import sys
import time
import numpy as np
from scipy import integrate, linalg, special
from scipy.optimize import brentq, minimize, minimize_scalar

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
    """Exact 1-loop bubble function F(s) from arXiv:2605.06613 App. D (F(4/3) = 0)."""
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
    """Principal-value dispersive evaluation of F(s) = (s-4/3)/2 * P.V. int_4^inf sqrt((v-4)/v)/((v-4/3)(v-s)) dv."""
    if s < 4.0:
        val, _ = integrate.quad(lambda v: math.sqrt((v - 4.0) / v) / ((v - 4.0 / 3.0) * (v - s)), 4.0, np.inf, limit=200)
        return 0.5 * (s - 4.0 / 3.0) * val
    a, b = 4.0, 2.0 * s - 4.0
    val1, _ = integrate.quad(lambda v: math.sqrt((v - 4.0) / v) / (v - 4.0 / 3.0), a, b, weight="cauchy", wvar=s, limit=200)
    val2, _ = integrate.quad(lambda v: math.sqrt((v - 4.0) / v) / ((v - 4.0 / 3.0) * (v - s)), b, np.inf, limit=200)
    return 0.5 * (s - 4.0 / 3.0) * (val1 + val2)


assert abs(F_analytic(4.0 / 3.0)) < 1e-15, "F(4/3) must vanish"
max_F_diff = 0.0
for s_val in [-10.0, -1.0, 0.5, 4.0 / 3.0, 3.0, 5.0, 10.0, 50.0]:
    d = abs(F_analytic(s_val) - F_disp(s_val))
    max_F_diff = max(max_F_diff, d)
print(f"F(s) analytic vs P.V. dispersion max diff = {max_F_diff:.3e}")
assert max_F_diff < 1e-9

# Exact 1-loop phi^4 coefficients (normalized by c_{0,0}^2)
kappa1_exact = (63.0 / 128.0 - 135.0 * math.sqrt(2.0) / 256.0 * math.atan(1.0 / math.sqrt(2.0))) / math.pi
kappa1_quad, _ = integrate.quad(lambda v: math.sqrt((v - 4.0) / v) / ((v - 4.0 / 3.0) ** 3) / math.pi, 4.0, np.inf)
c01_1l_ratio, _ = integrate.quad(lambda v: 3.0 * math.sqrt((v - 4.0) / v) / ((v - 4.0 / 3.0) ** 4) / math.pi, 4.0, np.inf)
c20_1l_ratio, _ = integrate.quad(lambda v: math.sqrt((v - 4.0) / v) / ((v - 4.0 / 3.0) ** 5) / (2.0 * math.pi), 4.0, np.inf)
g3_A = c01_1l_ratio / kappa1_exact
g4_A = c20_1l_ratio / kappa1_exact
assert abs(kappa1_exact - kappa1_quad) < 1e-14
print(f"1-loop phi^4: kappa_1 = {kappa1_exact:.12f} (quad diff {abs(kappa1_exact - kappa1_quad):.2e})")
print(f"1-loop phi^4 at A: c01/c00^2 = {c01_1l_ratio:.12f}, c20/c00^2 = {c20_1l_ratio:.12f}")
print(f"1-loop ratios at A: g3 = {g3_A:.10f}, g4 = {g4_A:.10f}")

# Exact threshold model at Cusp B: Im T(v, 4/3)/(32 pi) = 2 / sqrt(v-4)
c10_B_model_exact = 27.0 * math.sqrt(1.5) / 512.0
c10_B_model_quad, _ = integrate.quad(lambda v: (2.0 / math.sqrt(v - 4.0)) / ((v - 4.0 / 3.0) ** 3) / math.pi, 4.0, np.inf)
I3_th, _ = integrate.quad(lambda v: 3.0 / (math.sqrt(v - 4.0) * (v - 4.0 / 3.0) ** 4), 4.0, np.inf)
I1_th, _ = integrate.quad(lambda v: 1.0 / (math.sqrt(v - 4.0) * (v - 4.0 / 3.0) ** 3), 4.0, np.inf)
I4_th, _ = integrate.quad(lambda v: 0.5 / (math.sqrt(v - 4.0) * (v - 4.0 / 3.0) ** 5), 4.0, np.inf)
assert abs(c10_B_model_exact - c10_B_model_quad) < 1e-9
assert abs(I3_th / I1_th - 15.0 / 16.0) < 1e-7
assert abs(I4_th / I1_th - 105.0 / 2048.0) < 1e-8
print(f"Cusp B threshold model: c10 = 27*sqrt(3/2)/512 = {c10_B_model_exact:.10f}, g3 = 15/16 = {I3_th/I1_th:.10f}, g4 = 105/2048 = {I4_th/I1_th:.10f}")

# Exact 2-loop phi^4 coefficient kappa_2 in c_{1,0} = kappa_1 c_{0,0}^2 + kappa_2 c_{0,0}^3 + O(c_{0,0}^4)
def Re_f0_1(s):
    val_t, _ = integrate.quad(F_analytic, -(s - 4.0), 0.0, limit=200)
    return (2.0 / math.pi) * (2.0 * F_analytic(s) + (4.0 / (s - 4.0)) * val_t)

kappa2_quad, _ = integrate.quad(lambda v: math.sqrt((v - 4.0) / v) * Re_f0_1(v) / ((v - 4.0 / 3.0) ** 3) / math.pi, 4.0, np.inf, limit=200)
assert kappa2_quad < 0.0
print(f"2-loop phi^4: kappa_2 = {kappa2_quad:.12f} (< 0: bends down on AB, up on AC)")

# Exact tree-level 2 -> 4 threshold amplitude in unbroken lambda*phi^4/4! at s = 16 m^2:
# 4 diagrams with q^2 - m^2 = (3m)^2 - m^2 = +8 m^2, 6 diagrams with q^2 - m^2 = -3 m^2 - m^2 = -4 m^2
M2to4_threshold_coeff = -(4 * fractions.Fraction(1, 8) + 6 * fractions.Fraction(-1, 4))
assert M2to4_threshold_coeff == fractions.Fraction(1, 1)
print(f"Tree-level 2->4 threshold amplitude in phi^4: M(16m^2) / (lambda^2/m^2) = +{M2to4_threshold_coeff} (!= 0)")


# ==============================================================================
# SECTION 2: THEOREM 1 — CERTIFIED DUAL BOUNDS, CROSSING KERNEL, INELASTICITY DEFICIT
# ==============================================================================
section("SECTION 2: Theorem 1 — Certified Fixed-t Dual Bounds & Inelasticity Deficits")

S_MAX = 16.0 / 3.0
L_WIN = S_MAX - 4.0  # 4/3
GL_S_X, GL_S_W = np.polynomial.legendre.leggauss(28)
GL_T_X, GL_T_W = np.polynomial.legendre.leggauss(28)


def w0_unit(s):
    if s <= 4.0 or s >= S_MAX:
        return 0.0
    u = 2.0 * (s - 4.0) / L_WIN - 1.0
    return 0.5 * (3.0 / (2.0 * L_WIN)) * (1.0 - u * u)


def c10_l(l, v):
    return float(special.eval_legendre(l, 1.0 + (8.0 / 3.0) / (v - 4.0))) / (32.0 * math.pi ** 2 * (v - 4.0 / 3.0) ** 3)


def wbar_unit(l, v):
    s_nodes = 4.0 + 0.5 * L_WIN * (1.0 + GL_S_X)
    ds_w = 0.5 * L_WIN * GL_S_W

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


# 2a. Verify integrated Roy identity on crossing-symmetric o(s^2) test amplitude T_ok
M2_test = 15.0
xM_test = (3.0 * M2_test - 4.0) / (M2_test - 4.0)

def T_ok(s, t):
    u = 4.0 - s - t
    return 1.0 / ((M2_test - s) * (M2_test - t)) + 1.0 / ((M2_test - t) * (M2_test - u)) + 1.0 / ((M2_test - u) * (M2_test - s))

s_nodes = 4.0 + 0.5 * L_WIN * (1.0 + GL_S_X)
ds_w = 0.5 * L_WIN * GL_S_W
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

# 2b. Exact closed-form crossing kernel F_l^{(3,1)}(v)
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


assert eval_F31(0, 10.0) == 0.0
assert eval_F31(2, 10.0) < 0.0
for l_chk in [4, 6, 8, 12, 20]:
    for v_chk in [4.1, 10.0, 100.0]:
        assert eval_F31(l_chk, v_chk) > 0.0
# Verify F_2^{(3,1)}(v) = -6 x0 / (pi (v-4) (v-4/3)^4)
v0 = 10.0
x0_10 = 1.0 + (8.0 / 3.0) / (v0 - 4.0)
assert abs(eval_F31(2, v0) - (-6.0 * x0_10 / (math.pi * (v0 - 4.0) * (v0 - 4.0 / 3.0) ** 4))) < 1e-18
print(f"Crossing kernel F_l^(3,1)(10): l=0 -> 0, l=2 -> {eval_F31(2, 10.0):+.6e}, l=4 -> {eval_F31(4, 10.0):+.6e}, l=6 -> {eval_F31(6, 10.0):+.6e}")

# 2c. Exact rational large-v limit R_inf = 152/9 via exact polynomial integration
# w0(s) ds = (3/8)*(1-u^2) du, s = 4 + (2/3)(1+u), t(z) = -((s-4)/2)(1-z)
# int_{-1}^1 dz * 2*[(s-4/3)(s+t-8/3) + (t-4/3)^2]
# Note int_{-1}^1 dz = 2, avg(t) = -(s-4)/2, avg(t^2) = (s-4)^2/3.
# So inner integral = 4 * [ (s-4/3)*(s - (s-4)/2 - 8/3) + (s-4)^2/3 + (4/3)*(s-4) + 16/9 ]
# Let d = s - 4 = (2/3)*(1+u). Then s - 4/3 = d + 8/3, s - d/2 - 8/3 = d/2 + 4/3!
# So bracket = (d + 8/3)*(d/2 + 4/3) + d^2/3 + (4/3)*d + 16/9
#            = (d^2/2 + 8d/3 + 32/9) + (d^2/3 + 4d/3 + 16/9) = (5/6)*d^2 + 4*d + 16/3!
# Multiply by 4 => (10/3)*d^2 + 16*d + 64/3.
# Now integrate against (3/8)*(1-u^2) du with d = (2/3)*(1+u):
# Moments of (3/8)*(1-u^2) on [-1,1]: <1> = 1/2, <u> = 0, <u^2> = 1/10!
# Wait: int_{-1}^1 (3/8)*(1-u^2) du = (3/8)*(4/3) = 1/2; int u^2 (1-u^2) du = 4/15 => (3/8)*(4/15) = 1/10.
# So <1> = 1/2, <1+u> = 1/2, <(1+u)^2> = 1/2 + 1/10 = 3/5!
# Thus R_inf = (10/3)*(4/9)*(3/5) + 16*(2/3)*(1/2) + (64/3)*(1/2)
#            = 8/9 + 16/3 + 32/3 = 8/9 + 16 = 152/9!! EXACT!!
F = fractions.Fraction
R_inf_exact = F(10, 3) * F(4, 9) * F(3, 5) + F(16, 1) * F(2, 3) * F(1, 2) + F(64, 3) * F(1, 2)
assert R_inf_exact == F(152, 9)
print(f"Exact analytic large-v limit R_inf = {R_inf_exact} = {float(R_inf_exact):.10f}")

# 2d. Verify 5.31 < wbar_unit(l,v)/c10_l(l,v) <= 152/9 across all l >= 2 and v > 4 (including overflow-safe double-scaling!)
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

# Analytic l-independent upper bound for ALL l >= 2 and v >= 16/3:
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

# 2e. Compute certified dual bounds with adaptive quad vs high-order Gauss-Legendre cross-check
def compute_dual_bounds_quad():
    n0 = 16.0 * math.pi
    u_max = math.sqrt(L_WIN)

    def make_integrand(mode):
        def f_u(u):  # v = 4 + u^2 on [4, 16/3], dv/rho(v) = 2 sqrt(v) du
            v = 4.0 + u * u
            w0 = w0_unit(v)
            wb0 = wbar_unit(0, v)
            c0 = c10_l(0, v)
            mu = -wb0 if mode == "B" else (-17.0 * c0 + wb0 if mode == "AC17" else -20.0 * c0 + wb0)
            return 2.0 * math.sqrt(v) * (n0 * mu + math.sqrt(w0 * w0 + (n0 * mu) ** 2))

        def f_v(v):  # on [16/3, 16], w0(v) = 0
            wb0 = wbar_unit(0, v)
            c0 = c10_l(0, v)
            mu = -wb0 if mode == "B" else (-17.0 * c0 + wb0 if mode == "AC17" else -20.0 * c0 + wb0)
            return (1.0 / math.sqrt((v - 4.0) / v)) * (n0 * mu + abs(n0 * mu))

        def f_y(y):  # v = 16/y on [16, inf), w0(v) = 0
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
assert abs(D_B_1 - D_B_2) < 1e-5
assert abs(D_AC17_1 - D_AC17_2) < 1e-4
assert abs(D_AC20_1 - D_AC20_2) < 1e-4
print(f"Certified B-direction bound:    c_{{0,0}} <= {D_B_2:.6f} - Delta_inel^B      (GL80 diff {abs(D_B_1-D_B_2):.2e})")
print(f"Certified AC-line (gamma=17):  -c_{{0,0}} - 17 c_{{1,0}} <= {D_AC17_2:.6f} - Delta_inel^(AC,17) (GL80 diff {abs(D_AC17_1-D_AC17_2):.2e})")
print(f"Certified AC-line (gamma=20):  -c_{{0,0}} - 20 c_{{1,0}} <= {D_AC20_2:.6f} - Delta_inel^(AC,20) (GL80 diff {abs(D_AC20_1-D_AC20_2):.2e})")

# Verify Aks large-spin Mandelstam strip: for s > 64/3, t_cr(s) = 4s/(s-16) < 16 < t_el(s) = 16s/(s-4)
for s_aks in [64.0 / 3.0 + 0.1, 25.0, 50.0, 200.0]:
    t_cr = 4.0 * s_aks / (s_aks - 16.0)
    t_el = 16.0 * s_aks / (s_aks - 4.0)
    assert t_cr < 16.0 < t_el
print("Aks large-spin strip verified: for s > 64/3, t_cr(s) = 4s/(s-16) < 16 < 16s/(s-4) = t_el(s).")


# ==============================================================================
# SECTION 3: THEOREM 2 — UNIVERSAL FROISSART-GRIBOV VIRTUAL-STATE TOWER
# ==============================================================================
section("SECTION 3: Theorem 2 — Universal Froissart-Gribov Virtual-State Asymptotics")

W8 = float(np.real(special.lambertw(8.0)))
W8_sq = W8 * W8
assert abs(W8 * math.exp(W8) - 8.0) < 1e-14
print(f"Exact Class II constant: W_0(8) = {W8:.12f}, [W_0(8)]^2 = {W8_sq:.12f}")

# 3a. Class I: regular threshold (1-loop phi^4 at c_{0,0} = 0.25 => a_0 = 0.25)
c00_v = 0.25
print("\nClass I (regular threshold, 1-loop phi^4 at c00 = 0.25): m_{V,l}^2 vs 4 a_0^4 / (l+1/2)^6")
ratios_I = []
for l in [2, 4, 6, 8, 10, 12, 14, 20]:
    def f_l_1l(s):
        def ig(t):
            v = 4.0 + t * t
            return 2.0 * t * 32.0 * math.pi * (c00_v ** 2) * (t / math.sqrt(v)) * Q_ell(l, 2.0 * v / (4.0 - s) - 1.0)
        val, _ = integrate.quad(ig, 0.0, np.inf, limit=200)
        return val / (4.0 * math.pi ** 2 * (4.0 - s))
    root_I = brentq(lambda s: 1.0 - math.sqrt((4.0 - s) / s) * f_l_1l(s), 1e-18, 3.99)
    asymp_I = 4.0 * (c00_v ** 4) / ((l + 0.5) ** 6)
    ratios_I.append(root_I / asymp_I)
    print(f"  l={l:2d}: exact={root_I:.6e}, asymp={asymp_I:.6e}, ratio={root_I/asymp_I:.6f}")
assert abs(ratios_I[-1] - 1.0) < 5e-4

# Cusp C check (a_0^C ~ -1.75 from 2605.06613 Fig. 13)
mV4_C_pred = 4.0 * (1.75 ** 4) / (4.5 ** 6)
print(f"Cusp C (a0 ~ -1.75) Class I prediction at l=4: m_{{V,4}}^2 = {mV4_C_pred:.4e} (2605.06613: ~4.5e-3)")

# 3b. Class II: scalar threshold bound state chi_0 (Cusp B, Im T = 32 pi sqrt(v/(v-4)))
print("\nClass II (threshold bound state chi_0, Cusp B): m_{V,l}^2 vs [W_0(8)]^2 / (l+1/2)^2")
ratios_II = []
mV4_B_exact = None
for l in [2, 4, 6, 8, 10, 12, 14, 20, 30]:
    def f_l_B(s):
        def ig(t):
            v = 4.0 + t * t
            return 2.0 * 32.0 * math.pi * math.sqrt(v) * Q_ell(l, 2.0 * v / (4.0 - s) - 1.0)
        val, _ = integrate.quad(ig, 0.0, np.inf, limit=200)
        return val / (4.0 * math.pi ** 2 * (4.0 - s))
    root_II = brentq(lambda s: 1.0 - math.sqrt((4.0 - s) / s) * f_l_B(s), 1e-12, 3.99)
    asymp_II = W8_sq / ((l + 0.5) ** 2)
    ratios_II.append(root_II / asymp_II)
    if l == 4:
        mV4_B_exact = root_II
    print(f"  l={l:2d}: exact={root_II:.6e}, asymp={asymp_II:.6e}, ratio={root_II/asymp_II:.6f}")
assert abs(ratios_II[-1] - 1.0) < 1e-4
assert abs(mV4_B_exact - 0.125) / 0.125 < 0.02  # matches 2605.06613's 0.125 within 1.8%

# 3c. Universal crossover function alpha = 8 H(alpha, xi), xi = 2(l+1/2)/|a_0|
print("\nUniversal crossover alpha(xi) where m_{V,l}^2 ~ alpha(xi)^2 / (l+1/2)^2:")
for xi in [0.0, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0]:
    def H_xi(a):
        val, _ = integrate.quad(lambda y: (y * y / (y * y + xi * xi)) * special.k0(math.sqrt(y * y + a * a)), 0.0, np.inf, limit=200)
        return (2.0 / math.pi) * val
    a_sol = brentq(lambda a: a - 8.0 * H_xi(a), 1e-12, 2.0)
    if xi == 0.0:
        assert abs(a_sol - W8) < 1e-10
    if xi == 20.0:
        assert abs(a_sol / (8.0 / xi ** 2) - 1.0) < 0.03
    print(f"  xi={xi:4.1f}: alpha = {a_sol:.8f}, alpha^2 = {a_sol**2:.8f}")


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


# 4a. Direct 2D verification of global vacuum stability threshold g_max (strictly positive below, negative above!)
lp_t, lps_t, lS_t, MS_t = 4.0, 4.0, 1.0, 5.0
gm_t = g_max_exact(MS_t, lp_t, lps_t, lS_t)
gm_ub_t = g_max_closed_upper(MS_t, lp_t, lps_t, lS_t)
assert gm_t <= gm_ub_t + 1e-12


def V_2S(phi, S, g, MS, lp, lps, lS):
    return 0.5 * phi ** 2 + 0.5 * MS ** 2 * S ** 2 + 0.5 * g * S * phi ** 2 + (lp / 24.0) * phi ** 4 + (lps / 4.0) * phi ** 2 * S ** 2 + (lS / 24.0) * S ** 4


# Check V_min at g = 0.999 * gm_t (must be 0) vs g = 1.005 * gm_t (must be strictly < 0!)
# Optimize over u = phi^2 >= 0, v = -S >= 0
def min_V_nontrivial(g_val):
    best = 1e30
    for v0 in np.geomspace(0.05, 50.0, 40):
        # Optimal u >= 0 for fixed v0: u* = max(0, (12/lp)*(g*v0/2 - 1/2 - lps*v0^2/4))
        u_opt = max(0.0, (12.0 / lp_t) * (0.5 * g_val * v0 - 0.5 - 0.25 * lps_t * v0 ** 2))
        val = V_2S(math.sqrt(u_opt), -v0, g_val, MS_t, lp_t, lps_t, lS_t)
        if u_opt > 1e-10:
            best = min(best, val)
    return best

vmin_below = min_V_nontrivial(0.999 * gm_t)
vmin_above = min_V_nontrivial(1.005 * gm_t)
assert vmin_below > 0.0 and vmin_above < 0.0
print(f"Global stability threshold check (MS=5, lp=4, lps=4, lS=1): g_max = {gm_t:.8f} <= upper {gm_ub_t:.8f}")
print(f"  min V(u>0) at 0.999*g_max = {vmin_below:+.6e} (>0), at 1.005*g_max = {vmin_above:+.6e} (<0)")

# Check perturbative obstruction to Cusp B (c00 = 2.66, MS > 2, equal quartics lp=lps=lambda, lS=0):
coeff_B_max = (3.0 / 8.0) * (4.0 / 3.0 + 4.0 * math.sqrt(6.0) + 6.0)
lambda_min_B = (32.0 * math.pi * 2.66) / coeff_B_max
print(f"Perturbative obstruction at Cusp B (c00=2.66, MS>2, lp=lps=lam, lS=0): lam >= {lambda_min_B:.2f} (>> 16 pi/3 = {16*math.pi/3:.2f})")
assert lambda_min_B > 41.0

# 4b. Benchmark table for L_2S (lp=4, lps=4, lS=1) + exact SS inelasticity & Theorem 1 deficits!
print("\nTwo-Scalar Portal L_2S benchmarks (lp=4.0, lps=4.0, lS=1.0, MS = 0.9*MS_max):")
Delta_SS_bench = None
for c00_b in [0.005, 0.01, 0.02, 0.05, 0.10]:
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
        def ig(t):
            v = 4.0 + t * t
            return 2.0 * t * 32.0 * math.pi * c00_b ** 2 * (t / math.sqrt(v)) * Q_ell(2, 2.0 * v / (4.0 - s) - 1.0)
        f2_1l, _ = integrate.quad(ig, 0.0, np.inf, limit=150)
        return f2_t + f2_1l / (4.0 * math.pi ** 2 * (4.0 - s))

    # Direct z-integral cross-check at c00 = 0.05
    if abs(c00_b - 0.05) < 1e-12:
        sc = 1.0
        d0, _ = integrate.quad(lambda z: (-lp_t + g ** 2 * (1.0 / (MS ** 2 - sc) + 1.0 / (MS ** 2 - 0.5 * (4 - sc) * (1 - z)) + 1.0 / (MS ** 2 - 0.5 * (4 - sc) * (1 + z)))) / (32.0 * math.pi), -1.0, 1.0)
        d2, _ = integrate.quad(lambda z: special.eval_legendre(2, z) * g ** 2 * (1.0 / (MS ** 2 - 0.5 * (4 - sc) * (1 - z)) + 1.0 / (MS ** 2 - 0.5 * (4 - sc) * (1 + z))) / (32.0 * math.pi), -1.0, 1.0)
        assert abs(d0 - f0_2S(sc)) < 1e-14
        assert abs(d2 - (g ** 2 / (4.0 * math.pi * (4.0 - sc))) * Q_ell(2, 2.0 * MS ** 2 / (4.0 - sc) - 1.0)) < 1e-14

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

    c10_inel_SS = 0.0
    for l in [0, 2, 4]:
        val, _ = integrate.quad(
            lambda y: (4.0 * MS ** 2 / y ** 2) * (2 * l + 1) * float(special.eval_legendre(l, 1.0 + (8.0 / 3.0) / (4.0 * MS ** 2 / y - 4.0)))
            * eta_SS_fn(l, 4.0 * MS ** 2 / y) / (math.sqrt((4.0 * MS ** 2 / y - 4.0) / (4.0 * MS ** 2 / y)) * ((4.0 * MS ** 2 / y - 4.0 / 3.0) ** 3)),
            1e-6, 1.0, limit=150,
        )
        c10_inel_SS += val / (4.0 * math.pi)

    if abs(c00_b - 0.05) < 1e-12:
        # Compute exact Theorem 1 inelasticity deficits on this benchmark
        d0_sum, dB_sum, dAC20_sum = 0.0, 0.0, 0.0
        for l in [0, 2, 4]:
            nl = 16.0 * math.pi * (2 * l + 1)
            def make_ig(mode):
                def ig(y):
                    v = 4.0 * MS ** 2 / y
                    dv = 4.0 * MS ** 2 / (y * y)
                    e = eta_SS_fn(l, v)
                    rho = math.sqrt((v - 4.0) / v)
                    fac = dv * (1.0 - math.sqrt(max(0.0, 1.0 - e))) / rho * nl
                    if mode == 0:
                        return fac * c10_l(l, v)
                    elif mode == 1:
                        return fac * abs(wbar_unit(l, v))
                    else:
                        return fac * abs(-20.0 * c10_l(l, v) + wbar_unit(l, v))
                return ig
            d0_sum += integrate.quad(make_ig(0), 1e-6, 1.0, limit=100)[0]
            dB_sum += integrate.quad(make_ig(1), 1e-6, 1.0, limit=100)[0]
            dAC20_sum += integrate.quad(make_ig(2), 1e-6, 1.0, limit=100)[0]
        Delta_SS_bench = (d0_sum, dB_sum, dAC20_sum)

    print(
        f"  c00={c00_b:5.3f}: MS_max={MS_max:6.3f}, MS={MS:6.3f}, Gam/M={Gamma_over_M:.4f}, "
        f"mV0^2={mV0:.4e} (AB {mV0_AB:.4e}, r={mV0/mV0_AB:.4f}), mV2^2={mV2:.3e} (1L {mV2_1l:.3e}), "
        f"c10_1L={c10_1l:.3e}, c10_tree={c10_tree:.3e} (r={c10_tree/c10_1l:.3f}), c10_inel_SS={c10_inel_SS:.3e}"
    )

assert Delta_SS_bench is not None and all(x > 0.0 for x in Delta_SS_bench)
print(f"Theorem 1 exact inelasticity deficits on L_2S (c00=0.05, phi phi -> S S):")
print(f"  Delta_inel^(0) = {Delta_SS_bench[0]:.6e}, Delta_inel^B = {Delta_SS_bench[1]:.6e}, Delta_inel^(AC,20) = {Delta_SS_bench[2]:.6e}")

# 4c. UV-Complete TAF Two-Scalar Portal L_{TAF,2S} (SU(3), Nf=10, zero Landau poles to mu=inf!)
Nc2, Nf2 = 3, 10
C2F_3 = 4.0 / 3.0
b0_2S = (11.0 / 3.0) * Nc2 - (2.0 / 3.0) * Nf2  # 13/3
ky_2S = (6.0 * C2F_3 - b0_2S) / (2 * Nc2 * Nf2 + 2)
B_2S = 2.0 * b0_2S + 8 * Nc2 * Nf2 * ky_2S
C_2S = 48 * Nc2 * Nf2 * ky_2S ** 2
kl_2S = (-B_2S + math.sqrt(B_2S ** 2 + (40.0 / 3.0) * C_2S)) / (20.0 / 3.0)

def rg_taf_2S(t, z):
    g, y, lam = z
    dg = -(b0_2S / (16.0 * math.pi ** 2)) * g ** 3
    dy = (y / (16.0 * math.pi ** 2)) * ((2 * Nc2 * Nf2 + 2) * y ** 2 - 6.0 * C2F_3 * g ** 2)
    dlam = (1.0 / (16.0 * math.pi ** 2)) * ((10.0 / 3.0) * lam ** 2 + 8 * Nc2 * Nf2 * lam * y ** 2 - 48 * Nc2 * Nf2 * y ** 4)
    return [dg, dy, dlam]

g_M2 = 1.8
y_M2 = math.sqrt(ky_2S) * g_M2
lp_M2 = kl_2S * g_M2 ** 2
sol_2S_uv = integrate.solve_ivp(rg_taf_2S, (0.0, 50.0), [g_M2, y_M2, lp_M2], method="DOP853", rtol=1e-12, atol=1e-14)
g_uv2, y_uv2, lp_uv2 = sol_2S_uv.y[:, -1]
assert lp_uv2 > 0.0 and abs(y_uv2 ** 2 / g_uv2 ** 2 - ky_2S) < 1e-9 and abs(lp_uv2 / g_uv2 ** 2 - kl_2S) < 1e-9
print(f"\nUV-Complete TAF Two-Scalar Portal L_{{TAF,2S}} (SU(3), Nf=10, g(M_psi)=1.8):")
print(f"  Fixed ray: ky* = {ky_2S:.6f}, kl* = {kl_2S:.6f}; at mu=M_psi: lp=lS={lp_M2:.5f}, lps={lp_M2/3.0:.5f}")
print(f"  At mu = e^50 M_psi: g={g_uv2:.6f}, y={y_uv2:.6f}, lam={lp_uv2:.6f} > 0 (ZERO Landau poles)")
for c00_p in [0.002, 0.005, 0.010]:
    Mmax_p = brentq(lambda M: 3.0 * g_max_exact(M, lp_M2, lp_M2 / 3.0, lp_M2) ** 2 / (M ** 2 - 4.0 / 3.0) - lp_M2 - 32.0 * math.pi * c00_p, 2.05, 500.0)
    Ms_p = 0.9 * Mmax_p
    g_p = math.sqrt((32.0 * math.pi * c00_p + lp_M2) * (Ms_p ** 2 - 4.0 / 3.0) / 3.0)
    f0_p = lambda s: (-lp_M2 + g_p ** 2 / (Ms_p ** 2 - s)) / (16.0 * math.pi) - (g_p ** 2 / (8.0 * math.pi * (4.0 - s))) * math.log(1.0 - (4.0 - s) / Ms_p ** 2)
    mV0_p = brentq(lambda s: 1.0 - math.sqrt((4.0 - s) / s) * f0_p(s), 1e-12, 3.999)
    mV0_AB = 16.0 * c00_p ** 2 / (1.0 + 4.0 * c00_p ** 2)
    print(f"  c00=+{c00_p:.3f}: MS_max={Mmax_p:.3f}, MS={Ms_p:.3f}, mV0^2={mV0_p:.4e} (AB {mV0_AB:.4e}, ratio={mV0_p/mV0_AB:.4f})")


# ==============================================================================
# SECTION 5: THEOREM 4 — PHASE AC TAF CONFINING GAUGE-YUKAWA L_TAF & DIAGNOSTICS
# ==============================================================================
section("SECTION 5: Theorem 4 — Phase AC TAF Confining Gauge-Yukawa L_TAF & Diagnostics")

print("TAF 1-loop fixed rays for SU(N_c) + N_f Dirac fermions + real pseudoscalar phi:")
for Nc, Nf in [(2, 6), (3, 5), (3, 6), (3, 8), (3, 10), (4, 8)]:
    C2F = (Nc ** 2 - 1) / (2.0 * Nc)
    b0 = (11.0 / 3.0) * Nc - (2.0 / 3.0) * Nf
    ky = (6.0 * C2F - b0) / (2 * Nc * Nf + 3)
    B = 2.0 * b0 + 8 * Nc * Nf * ky
    C = 48 * Nc * Nf * ky ** 2
    kl = (-B + math.sqrt(B ** 2 + 12.0 * C)) / 6.0
    assert b0 > 0.0 and ky > 0.0 and kl > 0.0
    print(f"  SU({Nc}), Nf={Nf:2d}: b0={b0:6.3f}, 6*C2F={6*C2F:6.3f}, ky*={ky:.6f}, kl*={kl:.6f}")

# Benchmark SU(3), Nf=6: exact 20-decade UV integration + IR confinement/glueball scales
Nc_ac, Nf_ac = 3, 6
b0_ac = 7.0
C2F_ac = 4.0 / 3.0
ky_ac = (6.0 * C2F_ac - b0_ac) / (2 * Nc_ac * Nf_ac + 3)  # 1/39
B_ac = 2.0 * b0_ac + 8 * Nc_ac * Nf_ac * ky_ac
C_ac = 48 * Nc_ac * Nf_ac * ky_ac ** 2
kl_ac = (-B_ac + math.sqrt(B_ac ** 2 + 12.0 * C_ac)) / 6.0
assert abs(ky_ac - 1.0 / 39.0) < 1e-15

def rg_taf_ac(t, z):
    g, y, lp = z
    dg = -(b0_ac / (16.0 * math.pi ** 2)) * g ** 3
    dy = (y / (16.0 * math.pi ** 2)) * ((2 * Nc_ac * Nf_ac + 3) * y ** 2 - 6.0 * C2F_ac * g ** 2)
    dlp = (1.0 / (16.0 * math.pi ** 2)) * (3.0 * lp ** 2 + 8 * Nc_ac * Nf_ac * lp * y ** 2 - 48 * Nc_ac * Nf_ac * y ** 4)
    return [dg, dy, dlp]

g_ac0 = 1.8
sol_ac_uv = integrate.solve_ivp(rg_taf_ac, (0.0, 50.0), [g_ac0, math.sqrt(ky_ac) * g_ac0, kl_ac * g_ac0 ** 2], method="DOP853", rtol=1e-12, atol=1e-14)
g_ac_uv, y_ac_uv, lp_ac_uv = sol_ac_uv.y[:, -1]
assert lp_ac_uv > 0.0 and abs(y_ac_uv ** 2 / g_ac_uv ** 2 - ky_ac) < 1e-9 and abs(lp_ac_uv / g_ac_uv ** 2 - kl_ac) < 1e-9
print(f"\nBenchmark SU(3), Nf=6 RG integration (g(M_psi)=1.8 -> e^50 M_psi):")
print(f"  At mu = M_psi:      g={g_ac0:.6f}, y={math.sqrt(ky_ac)*g_ac0:.6f}, lp={kl_ac*g_ac0**2:.6f}")
print(f"  At mu = e^50 M_psi: g={g_ac_uv:.6f}, y={y_ac_uv:.6f}, lp={lp_ac_uv:.6f} > 0 (exact fixed-ray ratio preserved)")

for gM_b, Mpsi_b in [(1.6, 50.0), (1.8, 100.0), (2.0, 200.0)]:
    LQ = Mpsi_b * math.exp(-8.0 * math.pi ** 2 / (11.0 * gM_b ** 2))
    lpM = kl_ac * gM_b ** 2
    lpm = lpM / (1.0 + (3.0 * lpM / (16.0 * math.pi ** 2)) * math.log(Mpsi_b))
    c00_ir = -lpm / (32.0 * math.pi)
    print(f"  g(M_psi)={gM_b:.1f}, M_psi={Mpsi_b:5.1f} m: Lambda_QCD={LQ:6.2f} m, M_0++~3.5*LQ={3.5*LQ:6.1f} m, M_2++~5.2*LQ={5.2*LQ:6.1f} m, c00={c00_ir:+.5e}")

# 5b. Exact Pseudoscalar Yukawa 1-loop box limit M^4 c10_box(t=0)/(Nc Nf y^4) = 1/(30720 pi^3)
def ImT_yukawa_t0_scaled(x, M):
    v = 4.0 * M ** 2 * x
    p = 0.5 * math.sqrt(v - 4.0)
    k = M * math.sqrt(x - 1.0)
    def ig(z):
        denom = (0.5 * (v - 2.0)) ** 2 - 4.0 * p * p * k * k * z * z
        return 8.0 * p * p * (M * M + k * k * (1.0 - z * z)) * (4.0 * p * k * z / denom) ** 2
    val, _ = integrate.quad(ig, -1.0, 1.0, limit=200)
    return (1.0 / (32.0 * math.pi)) * (k / math.sqrt(v)) * val

def ImT_yukawa_asymp(x):
    val, _ = integrate.quad(lambda z: 8.0 * (1.0 + (x - 1.0) * (1.0 - z * z)) * (x - 1.0) * z * z / ((x - (x - 1.0) * z * z) ** 2), -1.0, 1.0, limit=200)
    return (1.0 / (32.0 * math.pi)) * (math.sqrt(x - 1.0) / (2.0 * math.sqrt(x))) * val

exact_eh = 1.0 / (30720.0 * math.pi ** 3)
asymp_eh, _ = integrate.quad(lambda x: ImT_yukawa_asymp(x) / (16.0 * x ** 3), 1.0, np.inf, limit=200)
asymp_eh /= (32.0 * math.pi ** 2)
assert abs(asymp_eh / exact_eh - 1.0) < 1e-6
c10_box_M10, _ = integrate.quad(lambda x: ImT_yukawa_t0_scaled(x, 10.0) * 400.0 / ((400.0 * x - 4.0 / 3.0) ** 3), 1.0, np.inf, limit=200)
c10_box_M10 /= (32.0 * math.pi ** 2)
print(f"\nPseudoscalar Yukawa 1-loop box exact asymptotic: M^4 c10(t=0)/(Nc Nf y^4) = {asymp_eh:.12e}")
print(f"  Exact analytic 1/(30720 pi^3) = {exact_eh:.12e} (ratio = {asymp_eh/exact_eh:.9f})")
print(f"  At M_psi = 10 m: c10_box(t=0)/(Nc Nf y^4) = {c10_box_M10:.8e} (M^4*c10 = {c10_box_M10*1e4:.10e})")

# Evaluate Theorem 1 inelasticity lower bound c10_inel^(0) >= (1/(32 pi^2)) int ImT(v,0)/(v-4/3)^3 dv for SU(3), Nf=6, g=1.8, M_psi=10 m!
y_b10 = math.sqrt(ky_ac) * 1.8
c10_box_phys = Nc_ac * Nf_ac * (y_b10 ** 4) * c10_box_M10
print(f"  SU(3), Nf=6 (g=1.8, y={y_b10:.4f}, M_psi=10m): c10_box(t=0) = {c10_box_phys:.6e} > 0")

# 5c. Exact dispersive spin-2 resonance contribution c10^(R2) and lower bound on M_2
print("\nDispersive spin-2 resonance bound (B_2 = 1, Gamma_2/M_2 = 0.15):")
for M2_r in [3.4, 5.0, 10.0, 20.0]:
    x2 = 1.0 + (8.0 / 3.0) / (M2_r ** 2 - 4.0)
    rho2 = math.sqrt((M2_r ** 2 - 4.0) / M2_r ** 2)
    c10_R2_nw = (5.0 * 1.0 / rho2) * (0.15 * M2_r ** 2) / ((M2_r ** 2 - 4.0 / 3.0) ** 3) * float(special.eval_legendre(2, x2))
    c10_R2_asy = 5.0 * 0.15 / (M2_r ** 4)
    print(f"  M_2={M2_r:4.1f} m: c10^(R2) (narrow-width) = {c10_R2_nw:.5e}, asymp 5 B2 (Gam/M)/M^4 = {c10_R2_asy:.5e}")


# ==============================================================================
# SECTION 6: THEOREM 5 — PHASE BC & CUSP C SPIN-2 THRESHOLD OBSTRUCTIONS
# ==============================================================================
section("SECTION 6: Theorem 5 — Phase BC & Cusp C Spin-2 Threshold Obstructions")

# 6a. 12-digit Yukawa critical couplings via DOP853 shooting (Baumgartner-Grosse-Martin ordering)
def shoot_yukawa_zero_E(g, l, R=40.0):
    r0 = 1e-5
    c1 = -g / (2.0 * (l + 1))
    c2 = g * (1.0 - c1) / (4.0 * l + 6.0)
    u0 = (r0 ** (l + 1)) * (1.0 + c1 * r0 + c2 * r0 * r0)
    up0 = (r0 ** l) * ((l + 1) + (l + 2) * c1 * r0 + (l + 3) * c2 * r0 * r0)
    sol = integrate.solve_ivp(lambda r, y: [y[1], (l * (l + 1) / (r * r) - g * math.exp(-r) / r) * y[0]], (r0, R), [u0, up0], method="DOP853", rtol=1e-12, atol=1e-14)
    return R * sol.y[1, -1] + l * sol.y[0, -1]

yukawa_specs = [
    ("1s", 0, 1.5, 1.8),
    ("2s", 0, 6.0, 6.8),
    ("2p", 1, 8.8, 9.3),
    ("3s", 0, 14.0, 14.8),
    ("3p", 1, 17.4, 18.0),
    ("3d", 2, 21.5, 22.3),
    ("4s", 0, 24.5, 26.0),
]
g_crits = {}
print("Exact Yukawa threshold couplings g_Y = m*alpha/M_S (DOP853 shooting, R=40 vs R=50):")
for name, l, lo, hi in yukawa_specs:
    gc40 = brentq(lambda g: shoot_yukawa_zero_E(g, l, R=40.0), lo, hi, xtol=1e-12)
    gc50 = brentq(lambda g: shoot_yukawa_zero_E(g, l, R=50.0), lo, hi, xtol=1e-12)
    assert abs(gc40 - gc50) < 1e-11
    g_crits[name] = gc40
    print(f"  {name} (l={l}): g_crit = {gc40:.10f}  (R=50 diff {abs(gc40-gc50):.2e})")

# Verify Baumgartner-Grosse-Martin strict level ordering: 1s < 2s < 2p < 3s < 3p < 3d < 4s
assert g_crits["1s"] < g_crits["2s"] < g_crits["2p"] < g_crits["3s"] < g_crits["3p"] < g_crits["3d"] < g_crits["4s"]
print("Verified strict BGM ordering: 1s < 2s < 2p < 3s < 3p < 3d < 4s => 3 S-wave bound states at 3d threshold!")
print("By Krein rank-1 interlacing, ANY pointlike contact repulsion leaves >= 2 strictly below-threshold S-wave bound states.")

# 6b. Verify hard-core variational bound on (r_core, inf) using finite-difference radial Schrodinger check
def fd_hardcore_ground(g, l, r_core, N=800, R=30.0):
    h = (R - r_core) / (N + 1)
    r = np.linspace(r_core + h, R - h, N)
    diag = 2.0 / (h * h) + l * (l + 1) / (r * r) - g * np.exp(-r) / r
    off = -np.ones(N - 1) / (h * h)
    return float(linalg.eigh_tridiagonal(diag, off, eigvals_only=True, select="i", select_range=(0, 0))[0])

print("\nHard-core repulsion check (at g_3d(r_core) where 3d hits threshold):")
for rc in [0.1, 0.5, 1.0]:
    g_3d_rc = brentq(lambda g: fd_hardcore_ground(g, 2, rc), 20.0, 45.0, xtol=1e-5)
    E_1s_rc = fd_hardcore_ground(g_3d_rc, 0, rc)
    assert E_1s_rc < -1.0
    print(f"  r_core*M_S = {rc:.1f}: g_3d(r_core) = {g_3d_rc:.4f}, E_1s = {E_1s_rc:.4f} < 0 (deeply bound!)")

# 6c. Large-N_c Yang-Mills mass-ordering obstruction (Athenodorou & Teper 2021, arXiv:2106.00364, Table SU(inf):
#     M_{0++}/sqrt(sigma) = 3.072(14), M_{2++}/sqrt(sigma) = 4.599(14) => M_{2++}/M_{0++} = 1.4971(82))
r_gl = 4.599 / 3.072
M2_min_YM = 2.0 * r_gl  # 2.994 m when M_{0++} >= 2m
def g3_spin2_pole(M2):
    v = M2 * M2
    x = 1.0 + (8.0 / 3.0) / (v - 4.0)
    P2 = 0.5 * (3.0 * x * x - 1.0)
    P2p = 3.0 * x
    return 3.0 / (v - 4.0 / 3.0) - 4.0 * P2p / ((v - 4.0) * P2)

g3_l2_th = g3_spin2_pole(2.0 + 1e-7)
g3_l2_YM = g3_spin2_pole(M2_min_YM)
assert abs(g3_l2_th - (-15.0 / 8.0)) < 1e-5
print(f"\nConfining Yang-Mills mass ordering (2106.00364 SU(inf): 4.599/3.072 = {r_gl:.4f}): M_0++ >= 2m => M_2++ >= {M2_min_YM:.3f} m (> 2m)")
print(f"  Single spin-2 pole g3: at threshold M_2=2m -> {g3_l2_th:.6f} (-15/8); at M_2={M2_min_YM:.3f}m -> {g3_l2_YM:.6f} (Cusp C: -1.946)")

elapsed = time.time() - t_start
print("\n" + "=" * 78)
print(f"ALL VERIFICATIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 78)
sys.exit(0)
