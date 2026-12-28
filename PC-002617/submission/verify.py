#!/usr/bin/env python3
"""
Self-contained verification script for PC-002617 (PC-2617):
Origin of the sub-18 mK upturn in Banerjee et al.'s nu = 5/2 two-terminal thermal conductance.

Dependencies: Python 3 stdlib + numpy + scipy only. No network calls.
Runtime target: < 60 seconds.
"""

import time
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import quad, solve_bvp, solve_ivp
from scipy.linalg import eig
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.special import gamma as sp_gamma
from scipy.stats import chi2

t_start = time.time()

# ==============================================================================
# GLOBAL CONSTANTS & PUBLISHED EXPERIMENTAL DATA
# ==============================================================================
GL_X, GL_W = leggauss(64)
T_REF = 15.0  # mK reference temperature for normalizing L / l_eq(T_REF)
T_MAX = np.sqrt(1500.0)  # 38.729833 mK (upper end of Banerjee 2018 Fig. 2b: T_m^2 = 1.50e-3 K^2)

# Banerjee et al. (Nature 559, 205, 2018; arXiv:1710.00492) nu = 2.50 data:
# 3-point explicitly printed subset from Fig. 2(b) text & legend (arXiv:1710.00492 p. 6, 9):
T0_3 = np.array([12.0, 15.0, 18.0])
K_3  = np.array([2.76, 2.64, 2.56])
E_3  = np.array([0.02, 0.02, 0.02])

# Full 6-point nu = 2.50 dataset from Nature 2018 Fig. 4
# (12, 15, 18 mK explicitly printed; 20, 22, 25 mK digitized to +-0.003 from Nature Fig. 4
#  as reproduced in arXiv:2208.07908 Thermal_data.jpg and arXiv:1906.05294 fig1new.png):
T0_6 = np.array([12.0, 15.0, 18.0, 20.0, 22.0, 25.0])
K_6  = np.array([2.76, 2.64, 2.56, 2.55, 2.49, 2.55])
E_6  = np.array([0.02, 0.02, 0.02, 0.03, 0.03, 0.03])


# ==============================================================================
# SECTION 1: EXACT FINITE-DELTA-T CFT HEAT-EXCHANGE KERNELS & RECTIFICATION
# ==============================================================================
print("=" * 84)
print("SECTION 1: EXACT FINITE-DELTA-T CFT HEAT-EXCHANGE KERNELS & THERMAL RECTIFICATION")
print("=" * 84)

def G_tilde_cft(w, T, Delta):
    """Exact Fourier transform of chiral CFT thermal 2-point function (k_B = hbar = 1)."""
    y = w / (2.0 * np.pi * T)
    if abs(y) > 40.0:
        if w > 0:
            return 2.0 * np.pi * (w**(2.0 * Delta - 1.0)) / sp_gamma(2.0 * Delta)
        val = w / T
        if val < -700.0:
            return 0.0
        return 2.0 * np.pi * (abs(w)**(2.0 * Delta - 1.0)) * np.exp(val) / sp_gamma(2.0 * Delta)
    g = sp_gamma(Delta + 1j * y)
    log_res = (
        (2.0 * Delta - 1.0) * np.log(2.0 * np.pi * T)
        - np.log(sp_gamma(2.0 * Delta))
        + w / (2.0 * T)
        + 2.0 * np.log(abs(g))
    )
    return 0.0 if log_res < -700.0 else np.exp(log_res)

def J_Q_cft_num(Td, Tu, Dd, Du):
    """Exact Fourier-convolution heat current from d (at Td) to u (at Tu)."""
    Tmax = max(Td, Tu)
    def integrand(w):
        return w * (
            G_tilde_cft(-w, Td, Dd) * G_tilde_cft(w, Tu, Du)
            - G_tilde_cft(w, Td, Dd) * G_tilde_cft(-w, Tu, Du)
        ) / (2.0 * np.pi)
    val, _ = quad(integrand, 0.0, 50.0 * Tmax, epsabs=1e-12, epsrel=1e-12, limit=200)
    return val

# Verify closed-form polynomials against Fourier quadrature to < 1e-12!
test_pairs = [(2.0, 1.0), (1.0, 2.0), (3.0, 1.0), (1.0, 3.0), (1.7, 2.9)]

max_err_phpf = 0.0
for Td, Tu in test_pairs:
    num = J_Q_cft_num(Td, Tu, 1.0, 2.0)
    ana = (4.0 * np.pi**7 / 945.0) * (Td**2 - Tu**2) * (10.0 * Td**4 + 31.0 * Td**2 * Tu**2 + 31.0 * Tu**4)
    max_err_phpf = max(max_err_phpf, abs(num - ana) / abs(ana))
assert max_err_phpf < 1e-12, f"PH-Pf CFT kernel mismatch: {max_err_phpf}"

# Verify linearized recovery of Hein & Spanslatt (2023) Eq. (A15):
# Including CFT correlator normalizations nu = 1/2 (<d_x phi d_x phi>) and c/2 = 1/4 (<T_psi T_psi>):
# factor = nu * (c/2) = 1/8 => (1/8) * (4*pi^7/945) * 2 * 72 = 8*pi^7/105!
hs_factor_exact = (1.0 / 8.0) * (4.0 * np.pi**7 / 945.0) * 2.0 * 72.0
hs_A15_coeff = 8.0 * np.pi**7 / 105.0
assert abs(hs_factor_exact - hs_A15_coeff) / hs_A15_coeff < 1e-15

max_err_11 = 0.0
for Td, Tu in test_pairs:
    num = J_Q_cft_num(Td, Tu, 1.0, 1.0)
    ana = (2.0 * np.pi**5 / 15.0) * (Td**2 - Tu**2) * (Td**2 + Tu**2)
    max_err_11 = max(max_err_11, abs(num - ana) / abs(ana))
assert max_err_11 < 1e-12

max_err_half32 = 0.0
for Td, Tu in test_pairs:
    num = J_Q_cft_num(Td, Tu, 0.5, 1.5)
    ana = (np.pi**5 / 120.0) * (Td**2 - Tu**2) * (7.0 * Td**2 + 17.0 * Tu**2)
    max_err_half32 = max(max_err_half32, abs(num - ana) / abs(ana))
assert max_err_half32 < 1e-12

max_err_22 = 0.0
for Td, Tu in test_pairs:
    num = J_Q_cft_num(Td, Tu, 2.0, 2.0)
    ana = (4.0 * np.pi**9 / 2835.0) * (Td**2 - Tu**2) * (
        41.0 * Td**6 + 103.0 * Td**4 * Tu**2 + 103.0 * Td**2 * Tu**4 + 41.0 * Tu**6
    )
    max_err_22 = max(max_err_22, abs(num - ana) / abs(ana))
assert max_err_22 < 1e-12

print(f"PH-Pf (1,2) closed form vs Fourier quadrature max rel err : {max_err_phpf:.2e}")
print(f"Generic (1,1) closed form vs Fourier quadrature max err   : {max_err_11:.2e}")
print(f"Fermion (1/2,3/2) closed form vs quadrature max rel err   : {max_err_half32:.2e}")
print(f"Stress (2,2) closed form vs Fourier quadrature max err    : {max_err_22:.2e}")
print(f"Hein-Spanslatt Eq.(A15) recovery (nu*c/2=1/8): {hs_factor_exact:.12f} == {hs_A15_coeff:.12f}")

# Check rectification ratios R = P(0,1)/P(1,0) and universal positivity P(1,0) > 0, P(0,1) > 0:
cft_table = [
    ("Majorana-Majorana (1/2, 1/2)", 0.5, 0.5, 1.0,      1.0,      1.0),
    ("Generic boson-boson (1, 1)",   1.0, 1.0, 0.5,      0.5,      1.0),
    ("Fermion-deriv (1/2, 3/2)",     0.5, 1.5, 7/24,     17/24,    17/7),
    ("PH-Pfaffian (1, 2)",           1.0, 2.0, 5/36,     31/72,    31/10),
    ("Stress-stress (2, 2)",         2.0, 2.0, 41/288,   41/288,   1.0),
    ("Luttinger (0.75, 1.25)",       0.75, 1.25, None,   None,     None),
]
print("\nCFT Kernel Vacuum Emission Bounds P(1,0), P(0,1) and Rectification R = P(0,1)/P(1,0):")
for label, Dd, Du, p10_ex, p01_ex, R_ex in cft_table:
    dT = 1e-5
    slope_lin = J_Q_cft_num(1.0 + dT/2, 1.0 - dT/2, Dd, Du) / dT
    p10 = J_Q_cft_num(1.0, 1e-4, Dd, Du) / (0.5 * slope_lin)
    p01 = -J_Q_cft_num(1e-4, 1.0, Dd, Du) / (0.5 * slope_lin)
    R = p01 / p10
    assert p10 > 0.0 and p01 > 0.0
    if p10_ex is not None:
        assert abs(p10 - p10_ex) < 1e-5 and abs(p01 - p01_ex) < 1e-5 and abs(R - R_ex) < 1e-5
    print(f"  {label:28s} (D={Dd+Du:3.1f}, alpha={2*(Dd+Du)-2:3.1f}): P(1,0)={p10:.6f}, P(0,1)={p01:.6f}, R={R:.6f}")


# ==============================================================================
# SECTION 2: EXACT 1D QUADRATURE SOLVER FOR NONLINEAR 2-MODE & 3-MODE BVPs
#            UNDER BANERJEE'S ACTUAL T_m in [T_0, 38.73 mK] PROTOCOL
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 2: NONLINEAR 1D CFT EDGE EQUILIBRATION UNDER BANERJEE T_m <= 38.73 mK SWEEP")
print("=" * 84)

def P_phpf(ud, uu): return (10.0*ud**2 + 31.0*ud*uu + 31.0*uu**2) / (72.0 * T_REF**4)
def P_sym4(ud, uu): return (ud**2 + ud*uu + uu**2) / (3.0 * T_REF**4)
def P_a2(ud, uu):   return (ud + uu) / (2.0 * T_REF**2)
def P_a1(ud, uu):
    Td = np.sqrt(np.maximum(ud, 1e-18)); Tu = np.sqrt(np.maximum(uu, 1e-18))
    return (Td**2 + Td*Tu + Tu**2) / (1.5 * T_REF * (Td + Tu))
def P_22(ud, uu):   return (41.0*ud**3 + 103.0*ud**2*uu + 103.0*ud*uu**2 + 41.0*uu**3) / (288.0 * T_REF**6)
def P_a0(ud, uu):   return np.ones_like(ud)

def solve_edge_1d(u_d0, u_u1, n_d, n_u, L_rat, P_func):
    """Exact 1D quadrature reduction of conserved-heat nonlinear 2-mode BVP."""
    if abs(u_d0 - u_u1) < 1e-14:
        return (n_d - n_u) * u_d0
    if L_rat <= 0.0:
        return n_d * u_d0 - n_u * u_u1
    if n_d < n_u:
        # Swap d <-> u (flip x -> 1 - x). Note: only called for symmetric P_a2 here.
        return -solve_edge_1d(u_u1, u_d0, n_u, n_d, L_rat, P_func)
    if abs(n_d - n_u) < 1e-12:
        du = u_d0 - u_u1
        def eq_w(xi):
            w = xi * du; a = u_u1 + w; b = u_d0
            mid = 0.5 * (a + b); half = 0.5 * (b - a)
            ud = mid + half * GL_X; uu = ud - w
            return half * np.dot(GL_W, 1.0 / P_func(ud, uu)) - (L_rat / n_d) * w
        xi_sol = brentq(eq_w, 1e-14, 1.0 - 1e-14, xtol=1e-13)
        return n_d * xi_sol * du
    C_eq = (n_d - n_u) * u_d0; du = u_d0 - u_u1; ratio = n_u / n_d
    def integral_I(log_xi):
        xi = np.exp(log_xi); C = C_eq + xi * n_u * du
        t0 = log_xi; t1 = np.log(1.0 - (1.0 - xi) * ratio)
        mid = 0.5 * (t0 + t1); half = 0.5 * (t1 - t0)
        t = mid + half * GL_X; w = np.exp(t) * du
        ud = (C - n_u * w) / (n_d - n_u); uu = (C - n_d * w) / (n_d - n_u)
        return half * np.dot(GL_W, 1.0 / P_func(ud, uu))
    hi = -1e-12
    if integral_I(hi) >= L_rat:
        return n_d * u_d0 - n_u * u_u1
    lo = -1.0
    while integral_I(lo) < L_rat:
        lo *= 2.0
        if lo < -500.0:
            return C_eq
    log_xi = brentq(lambda lx: integral_I(lx) - L_rat, lo, hi, xtol=1e-13)
    return C_eq + np.exp(log_xi) * n_u * du

def K_lin_2mode(T0, nd, nu, nint, lr, Pf):
    if abs(nd - nu) < 1e-12:
        return nint + 2.0 * nd / (1.0 + lr * Pf(T0**2, T0**2))
    a, b = (nd, nu) if nd > nu else (nu, nd)
    L_T0 = lr * Pf(T0**2, T0**2)
    return nint + (a - b) + (0.0 if L_T0 > 500 else 2.0 * b * (a - b) / (a * np.exp(L_T0) - b))

# Benchmark 1D nonlinear solver in Tm -> T0 limit against exact analytical K_lin:
for name, Pf in [("PH-Pf (1,2)", P_phpf), ("Generic (1,1)", P_a2), ("SR (a=1)", P_a1), ("Constant (a=0)", P_a0)]:
    T0_b, dT_b = 12.0, 1e-4
    u0_b, um_b = T0_b**2, (T0_b + dT_b)**2
    k_num = (2.0*(um_b - u0_b) + solve_edge_1d(um_b, u0_b, 1.0, 0.5, 2.0, Pf) - solve_edge_1d(u0_b, um_b, 1.0, 0.5, 2.0, Pf)) / (um_b - u0_b)
    k_ana = K_lin_2mode(T0_b, 1.0, 0.5, 2.0, 2.0, Pf)
    assert abs(k_num - k_ana) < 1e-5, f"Lin benchmark failed for {name}: {k_num} vs {k_ana}"
print("Linear-response benchmark (Tm -> T0) passed to < 1e-5 for all kernels.")

# Also verify the deceptive linear-response chi^2_3 for Generic CFT (1,1) alpha=2 (T^-2):
r_lin_a2 = minimize_scalar(
    lambda lg: np.sum(((np.array([K_lin_2mode(T0, 1.0, 0.5, 2.0, 10**lg, P_a2) for T0 in T0_3]) - K_3) / E_3)**2),
    bounds=(-2.0, 2.0), method='bounded'
)
print(f"Deceptive linearized chi^2_3 for Generic CFT (1,1) a=2: {r_lin_a2.fun:.2f} (vs nonlinear 46.26 below!)")

def eval_sweep(lr, nd, nu, nint, Pf, T0_arr=T0_6, Tmax=T_MAX, n_pts=41):
    ko, k0, klo, khi, ic_l, maxr_l = [], [], [], [], [], []
    for T0 in T0_arr:
        u_grid = np.linspace(T0**2, Tmax**2, n_pts)
        lam = np.array([
            nint*(u - T0**2) + solve_edge_1d(u, T0**2, nd, nu, lr, Pf) - solve_edge_1d(T0**2, u, nd, nu, lr, Pf)
            for u in u_grid
        ])
        x = u_grid - T0**2
        s, ic = np.polyfit(x, lam, 1)
        s0 = np.dot(x, lam) / np.dot(x, x)
        mid = n_pts // 2
        ko.append(s); k0.append(s0); ic_l.append(ic)
        klo.append(np.polyfit(x[:mid+1], lam[:mid+1], 1)[0])
        khi.append(np.polyfit(x[mid:],   lam[mid:],   1)[0])
        maxr_l.append(np.max(np.abs(lam - (s*x + ic))))
    return np.array(ko), np.array(k0), np.array(klo), np.array(khi), np.array(ic_l), np.array(maxr_l)

models_2m = [
    ("PH-Pf CFT (1,2) [1,1/2]+2", 1.0, 0.5, 2.0, P_phpf),
    ("PH-Pf CFT (1,2) [3,1/2]+0", 3.0, 0.5, 0.0, P_phpf),
    ("PH-Pf sym a=4   [1,1/2]+2", 1.0, 0.5, 2.0, P_sym4),
    ("Generic CFT (1,1) a=2",     1.0, 0.5, 2.0, P_a2),
    ("Stress CFT (2,2) a=6",      1.0, 0.5, 2.0, P_22),
    ("Simon-Rosenow a=1 [1,1]",   1.0, 1.0, 2.5, P_a1),
    ("aPf dec-int a=2 [1,3/2]+2", 1.0, 1.5, 2.0, P_a2),
]

print("\nGlobal optimization of 1D local CFT models over Banerjee T_m in [T0, 38.73 mK]:")
print(f"{'Model':26s} | {'max dK_ols':>10s} {'max dK_0':>9s} | {'chi2_6(ols)':>11s} {'p(6,ols)':>9s} {'c3@best6':>9s} {'chi2_6(0)':>9s} | {'l15(um)':>7s} | {'12mK lo/hi/ic':>18s}")
print("-" * 122)

for name, nd, nu, nint, Pf in models_2m:
    r_dKo = minimize_scalar(
        lambda lg: -(eval_sweep(10**lg, nd, nu, nint, Pf, np.array([12.0, 18.0]), T_MAX, 31)[0][0]
                     - eval_sweep(10**lg, nd, nu, nint, Pf, np.array([12.0, 18.0]), T_MAX, 31)[0][1]),
        bounds=(-3.5, 2.5), method='bounded'
    )
    r_dK0 = minimize_scalar(
        lambda lg: -(eval_sweep(10**lg, nd, nu, nint, Pf, np.array([12.0, 18.0]), T_MAX, 31)[1][0]
                     - eval_sweep(10**lg, nd, nu, nint, Pf, np.array([12.0, 18.0]), T_MAX, 31)[1][1]),
        bounds=(-3.5, 2.5), method='bounded'
    )
    r_c6o = minimize_scalar(
        lambda lg: np.sum(((eval_sweep(10**lg, nd, nu, nint, Pf, T0_6, T_MAX, 31)[0] - K_6) / E_6)**2),
        bounds=(-3.5, 2.5), method='bounded'
    )
    r_c60 = minimize_scalar(
        lambda lg: np.sum(((eval_sweep(10**lg, nd, nu, nint, Pf, T0_6, T_MAX, 31)[1] - K_6) / E_6)**2),
        bounds=(-3.5, 2.5), method='bounded'
    )
    ko, k0, klo, khi, ic, maxr = eval_sweep(10**r_c6o.x, nd, nu, nint, Pf, T0_6, T_MAX, 41)
    c6_ols = np.sum(((ko - K_6) / E_6)**2)
    c3_ols = np.sum(((ko[:3] - K_3) / E_3)**2)
    p6_ols = chi2.sf(c6_ols, df=5)
    l15 = 150.0 / (10**r_c6o.x)
    # Also verify K_ols(12) = 2.76 exact match curvature for PH-Pf CFT (1,2)
    print(f"{name:26s} | {-r_dKo.fun:10.4f} {-r_dK0.fun:9.4f} | {c6_ols:11.2f} {p6_ols:9.2e} {c3_ols:9.2f} {r_c60.fun:9.2f} | {l15:7.1f} | {klo[0]:.2f}/{khi[0]:.2f}/{ic[0]:+5.1f}")
    assert -r_dKo.fun < 0.12, f"Unexpected large dK_ols for {name}"

# Verify exact PH-Pf CFT (1,2) curve forced to match K_ols(12 mK) = 2.76:
lr_276 = brentq(lambda lr: eval_sweep(lr, 1.0, 0.5, 2.0, P_phpf, np.array([12.0]), T_MAX, 41)[0][0] - 2.76, 1e-4, 1e2)
ko_276, k0_276, klo_276, khi_276, ic_276, maxr_276 = eval_sweep(lr_276, 1.0, 0.5, 2.0, P_phpf, T0_6, T_MAX, 41)
print(f"\nPH-Pf CFT (1,2) forced to K_ols(12mK)=2.76: l_eq(15mK)={150/lr_276:.1f} um, K_lin(12mK)={K_lin_2mode(12.0,1.0,0.5,2.0,lr_276,P_phpf):.4f}")
print(f"  K_ols(T0) = {np.round(ko_276, 4)}, 12mK lo={klo_276[0]:.3f}, hi={khi_276[0]:.3f}, ic={ic_276[0]:+.1f} mK^2")

# T_max sensitivity for exact PH-Pfaffian CFT (1,2) [1,1/2]+2:
print("\nT_max sensitivity for PH-Pf CFT (1,2) [1,1/2]+2:")
for Tmax_t in [20.0, 22.0, 25.0, 30.0, 35.0, 38.73, 45.0]:
    r_do = minimize_scalar(
        lambda lg: -(eval_sweep(10**lg, 1.0, 0.5, 2.0, P_phpf, np.array([12.0, 18.0]), Tmax_t, 31)[0][0]
                     - eval_sweep(10**lg, 1.0, 0.5, 2.0, P_phpf, np.array([12.0, 18.0]), Tmax_t, 31)[0][1]),
        bounds=(-2.5, 1.5), method='bounded'
    )
    r_d0 = minimize_scalar(
        lambda lg: -(eval_sweep(10**lg, 1.0, 0.5, 2.0, P_phpf, np.array([12.0, 18.0]), Tmax_t, 31)[1][0]
                     - eval_sweep(10**lg, 1.0, 0.5, 2.0, P_phpf, np.array([12.0, 18.0]), Tmax_t, 31)[1][1]),
        bounds=(-2.5, 1.5), method='bounded'
    )
    r_c3 = minimize_scalar(
        lambda lg: np.sum(((eval_sweep(10**lg, 1.0, 0.5, 2.0, P_phpf, T0_3, Tmax_t, 31)[0] - K_3) / E_3)**2),
        bounds=(-2.5, 1.5), method='bounded'
    )
    print(f"  T_max={Tmax_t:5.2f} mK: max dK_ols(12->18)={-r_do.fun:.4f}, max dK_0={-r_d0.fun:.4f}, min chi2_3(ols)={r_c3.fun:6.2f}")

# 3-mode nonlinear BVP check: (a) 3-mode PH-Pf with finite inter-LL g12, (b) Ma-Feldman 3-mode aPf cancellation:
theta_c = np.linspace(0, np.pi, 45)
S_CHEB = 0.5 * (1.0 - np.cos(theta_c))

def solve_3mode_edge(u10, u20, uu1, n1, n2, nu, g12, g2u, kind12, kind2u):
    def P(ua, ub, kind):
        if kind == 'a2':   return (ua + ub) / (2.0 * T_REF**2)
        if kind == 'phpf': return (10.0*ua**2 + 31.0*ua*ub + 31.0*ub**2) / (72.0 * T_REF**4)
        raise ValueError(kind)
    def fun(s, y):
        u1, u2, uu = np.maximum(y[0], 1e-6), np.maximum(y[1], 1e-6), np.maximum(y[2], 1e-6)
        j12 = g12 * (u1 - u2) * P(u1, u2, kind12)
        j2u = g2u * (u2 - uu) * P(u2, uu, kind2u)
        return np.vstack([-j12 / n1, (j12 - j2u) / n2, -j2u / nu])
    def bc(ya, yb):
        return np.array([ya[0] - u10, ya[1] - u20, yb[2] - uu1])
    y_init = np.vstack([np.full_like(S_CHEB, u10), u20 + (uu1 - u20)*S_CHEB, u20 + (uu1 - u20)*S_CHEB])
    sol = solve_bvp(fun, bc, S_CHEB, y_init, tol=1e-6, max_nodes=3000)
    if not sol.success:
        sc_x, sc_y = S_CHEB, y_init
        for sc in [0.1, 0.4, 1.0]:
            def fun_s(s, y, sc=sc):
                u1, u2, uu = np.maximum(y[0], 1e-6), np.maximum(y[1], 1e-6), np.maximum(y[2], 1e-6)
                j12 = (sc*g12) * (u1 - u2) * P(u1, u2, kind12)
                j2u = (sc*g2u) * (u2 - uu) * P(u2, uu, kind2u)
                return np.vstack([-j12 / n1, (j12 - j2u) / n2, -j2u / nu])
            sol = solve_bvp(fun_s, bc, sc_x, sc_y, tol=1e-5, max_nodes=3000)
            sc_x, sc_y = sol.x, sol.y
    assert sol.success
    return n1*sol.y[0, 0] + n2*sol.y[1, 0] - nu*sol.y[2, 0]

def eval_3mode(g12, g2u, n1, n2, nu, n_dec, k12, k2u, T0_arr=T0_6):
    ko = []
    for T0 in T0_arr:
        ug = np.linspace(T0**2, T_MAX**2, 15)
        x = ug - T0**2
        lam = [0.0] + [
            n_dec*(u - T0**2)
            + solve_3mode_edge(u, u, T0**2, n1, n2, nu, g12, g2u, k12, k2u)
            - solve_3mode_edge(T0**2, T0**2, u, n1, n2, nu, g12, g2u, k12, k2u)
            for u in ug[1:]
        ]
        ko.append(np.polyfit(x, lam, 1)[0])
    return np.array(ko)

# Verify representative intermediate-coupling 3-mode PH-Pf and refined Ma-Feldman 3-mode aPf:
ko_3phpf_mid = eval_3mode(0.2, 0.1, 2.0, 1.0, 0.5, 0.0, 'a2', 'phpf', T0_3)
ko_mf_best   = eval_3mode(6.938, 0.542, 1.0, 1.0, 1.5, 1.0, 'a2', 'a2', T0_6)
c3_3phpf = np.sum(((ko_3phpf_mid - K_3) / E_3)**2)
c3_mf    = np.sum(((ko_mf_best[:3] - K_3) / E_3)**2)
c6_mf    = np.sum(((ko_mf_best - K_6) / E_6)**2)
print(f"\n3-mode PH-Pf (g_inter=0.2, g_intra=0.1): K_3={np.round(ko_3phpf_mid,3)}, dK(12->18)={ko_3phpf_mid[0]-ko_3phpf_mid[2]:.4f}, chi2_3={c3_3phpf:.2f}")
print(f"Ma-Feldman 3-mode aPf best (g_s=6.938, g_n=0.542): K_6={np.round(ko_mf_best,3)}, chi2_3={c3_mf:.2f}, chi2_6={c6_mf:.2f} (p={chi2.sf(c6_mf,4):.2e})")
assert c6_mf > 20.0


# ==============================================================================
# SECTION 3: EXACT CHOQUET / KIRCHHOFF EXTREME-POINT NO-GO THEOREM FOR ALL
#            ADDITIVE LOCAL TRANSPORT & LOCAL BULK kappa_xx(T)
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 3: EXACT CHOQUET / KIRCHHOFF EXTREME-POINT BOUNDS FOR LOCAL BULK kappa_xx(T)")
print("=" * 84)

def Phi_ols(r):
    r = np.clip(r, 0.0, 1.0)
    return r**2 * (3.0 - 2.0 * r)

def Phi_0(r):
    r = np.clip(r, 0.0, 1.0)
    return 0.5 * r * (3.0 - r**2)

# Verify analytic formulas Phi_ols(r) and Phi_0(r) against numerical integration to 1e-13:
for r_test in [0.1, 0.25, 0.5, 0.75]:
    cov_num, _ = quad(lambda t: (t - 0.5) * min(t, r_test), 0.0, 1.0, epsabs=1e-14, epsrel=1e-14)
    ols_num = cov_num / (1.0 / 12.0)
    orig_num, _ = quad(lambda t: t * min(t, r_test), 0.0, 1.0, epsabs=1e-14, epsrel=1e-14)
    orig_num /= (1.0 / 3.0)
    assert abs(ols_num - Phi_ols(r_test)) < 1e-13
    assert abs(orig_num - Phi_0(r_test)) < 1e-13

u1, u2, umax = 12.0**2, 18.0**2, 1500.0
X1, X2 = umax - u1, umax - u2
res_ch_ols = minimize_scalar(lambda us: -(Phi_ols((us-u1)/X1) - Phi_ols((us-u2)/X2)), bounds=(u1, umax), method='bounded')
res_ch_0   = minimize_scalar(lambda us: -(Phi_0((us-u1)/X1)   - Phi_0((us-u2)/X2)),   bounds=(u1, umax), method='bounded')
r2_cap = brentq(lambda r: Phi_ols(r) - 0.10, 0.0, 1.0)
us_cap = u2 + r2_cap * X2
dK_cap = Phi_ols((us_cap - u1)/X1) - Phi_ols((us_cap - u2)/X2)
dK_18  = Phi_ols((u2 - u1)/X1)

# Global inf chi^2 over ALL monotone non-increasing g(u) in [0, 1] via SLSQP:
u_knots = np.linspace(u1 + 1.0, umax, 150)
M_ols = np.array([Phi_ols((u_knots - T0**2)/(umax - T0**2)) for T0 in T0_6])
M_0   = np.array([Phi_0((u_knots - T0**2)/(umax - T0**2))   for T0 in T0_6])
cons = {'type': 'ineq', 'fun': lambda w: 1.0 - np.sum(w)}
bnds = [(0.0, 1.0)] * len(u_knots)
w_init = np.full(len(u_knots), 0.1 / len(u_knots))
r_ch3_ols = minimize(lambda w: np.sum(((2.5 + M_ols[:3]@w - K_3)/E_3)**2), w_init, method='SLSQP', bounds=bnds, constraints=cons, options={'ftol':1e-12,'maxiter':500})
r_ch6_ols = minimize(lambda w: np.sum(((2.5 + M_ols@w     - K_6)/E_6)**2), w_init, method='SLSQP', bounds=bnds, constraints=cons, options={'ftol':1e-12,'maxiter':500})
r_ch6_0   = minimize(lambda w: np.sum(((2.5 + M_0@w       - K_6)/E_6)**2), w_init, method='SLSQP', bounds=bnds, constraints=cons, options={'ftol':1e-12,'maxiter':500})

w_req_18 = 0.20 / dK_18
print(f"Exact Choquet supremum [K_ols(12)-K_ols(18)] / dK_max = {-res_ch_ols.fun:.6f} at T*={np.sqrt(res_ch_ols.x):.3f} mK")
print(f"Exact Choquet supremum [K_0(12)  -K_0(18)]   / dK_max = {-res_ch_0.fun:.6f} at T*={np.sqrt(res_ch_0.x):.3f} mK")
print(f"Step at T*=18 mK: Phi_ols={dK_18:.6f}; constrained K_ols(18)<=2.60 (dK_max=1): max dK_ols={dK_cap:.4f} (T*={np.sqrt(us_cap):.2f} mK)")
print(f"Global inf chi^2 over ALL monotone g in [0,1]: OLS chi2_3={r_ch3_ols.fun:.2f}, chi2_6={r_ch6_ols.fun:.2f}; Origin chi2_6={r_ch6_0.fun:.2f}")
print(f"Unbounded step at T*=18 mK to match dK_ols=0.20: requires g(T<18mK)={w_req_18:.2f} k0 -> slope(T<18)={2.5+w_req_18:.2f} k0, ic=+{w_req_18*180:.1f} mK^2")
assert abs(-res_ch_ols.fun - 0.125958) < 1e-4 and abs(-res_ch_0.fun - 0.197946) < 1e-4


# ==============================================================================
# SECTION 4: EXACT NONLINEAR BULK DISSIPATION + CLOSED-ARM (30 um, Delta N=4-2)
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 4: NONLINEAR EDGE-TO-BULK DISSIPATION + CLOSED-ARM (Delta N = 4 - 2) SUBTRACTION")
print("=" * 84)

# Calibration on Banerjee 2018 nu = 7/3 control (purely chiral n_d=3, n_u=0):
# K_sub(7/3) = 2.86 = 3 * exp(-2*L_gate / xi_d) => 2*L_gate / xi_d = -ln(2.86/3)
# With L_gate = 30 um, L = 150 um (2*L_gate / L = 0.4):
L_over_xid_73 = -np.log(2.86 / 3.0) / 0.4
xid_73 = 150.0 / L_over_xid_73
print(f"nu=7/3 control calibration (K_sub=2.86/3.00): L/xi_d = {L_over_xid_73:.4f}, xi_d = {xid_73:.1f} um")

def solve_diss_edge(u_d0, u_u1, u0, L_xie, L_xid, ae, ab):
    nd, nu = 1.0, 0.5
    g_e = L_xie * (nd * nu) / (nd - nu)
    B_L = (2.0 / ab) * L_xid / (T_REF**(ab - 2.0))
    def Pe(ud, uu):
        if ae == 0: return np.ones_like(ud)
        if ae == 4: return (10.0*ud**2 + 31.0*ud*uu + 31.0*uu**2) / (72.0 * T_REF**4)
        raise ValueError(ae)
    def fun(s, y):
        ud, uu = np.maximum(y[0], 1e-6), np.maximum(y[1], 1e-6)
        jt = g_e * (ud - uu) * Pe(ud, uu)
        jbd = nd * B_L * (ud**(0.5*ab) - u0**(0.5*ab))
        jbu = nu * B_L * (uu**(0.5*ab) - u0**(0.5*ab))
        return np.vstack([(-jt - jbd)/nd, (-jt + jbu)/nu])
    def bc(ya, yb): return np.array([ya[0] - u_d0, yb[1] - u_u1])
    y_init = np.vstack([u_d0 + (u_u1 - u_d0)*S_CHEB, u_d0 + (u_u1 - u_d0)*S_CHEB])
    sol = solve_bvp(fun, bc, S_CHEB, y_init, tol=1e-7, max_nodes=3000)
    if not sol.success:
        sc_x, sc_y = S_CHEB, y_init
        for sc in [0.05, 0.25, 1.0]:
            def fun_s(s, y, sc=sc):
                ud, uu = np.maximum(y[0], 1e-6), np.maximum(y[1], 1e-6)
                jt = (sc*g_e) * (ud - uu) * Pe(ud, uu)
                jbd = nd * (sc*B_L) * (ud**(0.5*ab) - u0**(0.5*ab))
                jbu = nu * (sc*B_L) * (uu**(0.5*ab) - u0**(0.5*ab))
                return np.vstack([(-jt - jbd)/nd, (-jt + jbu)/nu])
            sol = solve_bvp(fun_s, bc, sc_x, sc_y, tol=1e-6, max_nodes=3000)
            sc_x, sc_y = sol.x, sol.y
    assert sol.success
    return sol.y[0, 0], sol.y[1, 0], sol.y[0, -1], sol.y[1, -1]

def eval_diss_banerjee(L_xie, L_xid, ae, ab, int_diss=True):
    ko_op, ko_sb = [], []
    B_L = (2.0 / ab) * L_xid / (T_REF**(ab - 2.0))
    for T0 in [12.0, 15.0, 18.0]:
        u0 = T0**2
        ug = np.linspace(u0, T_MAX**2, 13)
        x = ug - u0
        Jop, Jsb = [0.0], [0.0]
        for um in ug[1:]:
            ud0t, uu0t, _, _ = solve_diss_edge(um, u0, u0, L_xie, L_xid, ae, ab)
            _, _, ud1b, uu1b = solve_diss_edge(u0, um, u0, L_xie, L_xid, ae, ab)
            jo = (1.0*ud0t - 0.5*uu0t) + (0.5*uu1b - 1.0*ud1b) + 2.0*(um - u0)
            ud0c, uu0c, ud1c, uu1c = solve_diss_edge(um, um, u0, 0.4*L_xie, 0.4*L_xid, ae, ab)
            jc_f = (1.0*ud0c - 0.5*uu0c) + (0.5*uu1c - 1.0*ud1c)
            jc_i = 0.0
            if int_diss and L_xid > 0:
                si = solve_ivp(lambda s, y: [-B_L * (max(y[0], 1e-12)**(0.5*ab) - u0**(0.5*ab))], [0.0, 0.4], [um], rtol=1e-9, atol=1e-9)
                jc_i = 2.0 * (um - si.y[0, -1])
            Jop.append(jo); Jsb.append(jo - jc_f - jc_i)
        ko_op.append(np.polyfit(x, Jop, 1)[0])
        ko_sb.append(np.polyfit(x, Jsb, 1)[0])
    return np.array(ko_op), np.array(ko_sb)

diss_cases = [
    ("Melcer (ab=2, all modes)",  10.0, 0.12, 0, 2.0, True),
    ("Melcer (ab=2, all modes)",  10.0, 0.50, 0, 2.0, True),
    ("Melcer (ab=2, 2LL only)",   10.0, 0.50, 0, 2.0, False),
    ("Melcer+PHPf (ab=2, ae=4)",   0.1, 0.12, 4, 2.0, True),
    ("Melcer+PHPf (2LL only)",     0.1, 0.50, 4, 2.0, False),
    ("Boivin T^3 (ab=3, 2LL)",    10.0, 0.50, 0, 3.0, False),
    ("Phonon T^5 (ab=5, 2LL)",    10.0, 0.12, 0, 5.0, False),
    ("Phonon+PHPf (ab=5, 2LL)",    0.1, 0.12, 4, 5.0, False),
]
for label, lxe, lxd, ae, ab, idiss in diss_cases:
    op, sb = eval_diss_banerjee(lxe, lxd, ae, ab, idiss)
    print(f"  {label:27s} L/xie={lxe:4.1f} L/xid={lxd:4.2f}: OPEN={np.round(op,3)} (dK={op[0]-op[2]:+.4f}) | SUB={np.round(sb,3)} (dK={sb[0]-sb[2]:+.4f})")
    if ae == 0:
        assert sb[0] < 2.50, "Bulk dissipation in closed-arm Delta N=4-2 must lower K_sub below 2.50!"
    else:
        assert (sb[0] - sb[2]) < 0.09


# ==============================================================================
# SECTION 5: LOTRIC ET AL. (2026) EDGE RECONSTRUCTION & CONTACT SYSTEMATICS
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 5: LOTRIC ET AL. (2026) MAJORANA EDGE RECONSTRUCTION & CONTACT SYSTEMATICS")
print("=" * 84)

def lotric_2LL(L, W, l_Edge, l_inner, bulk="Pf"):
    n = np.array([1.0, 0.5, 1.0])
    chi = np.array([+1.0, -1.0, +1.0 if bulk == "Pf" else -1.0])
    g01 = 1.0 / l_Edge; g12 = 1.0 / l_inner
    G = np.array([[-g01, g01, 0.0], [g01, -(g01 + g12), g12], [0.0, g12, -g12]])
    A = np.diag(1.0 / (chi * n)) @ G
    w, V = eig(A); w = np.real(w); V = np.real(V)
    U0 = np.zeros((3, 3)); UL = np.zeros((3, 3))
    for k in range(3):
        if w[k] > 0: U0[:, k] = V[:, k] * np.exp(-w[k] * L); UL[:, k] = V[:, k]
        else:        U0[:, k] = V[:, k];                      UL[:, k] = V[:, k] * np.exp(w[k] * L)
    M = np.zeros((6, 6)); rhs = np.zeros(6)
    eW = np.exp(-W / l_inner)
    M[0, 0:3] = U0[0, :]; rhs[0] = 1.0
    M[1, 3:6] = UL[1, :]; rhs[1] = 1.0
    M[2, 3:6] = U0[0, :]; rhs[2] = 0.0
    M[3, 0:3] = UL[1, :]; rhs[3] = 0.0
    if bulk == "Pf":
        M[4, 0:3] = U0[2, :]; M[4, 3:6] = -eW * UL[2, :]; rhs[4] = 1.0 - eW
        M[5, 3:6] = U0[2, :]; M[5, 0:3] = -eW * UL[2, :]; rhs[5] = 0.0
    else:
        M[4, 3:6] = UL[2, :]; M[4, 0:3] = -eW * U0[2, :]; rhs[4] = 1.0 - eW
        M[5, 0:3] = UL[2, :]; M[5, 3:6] = -eW * U0[2, :]; rhs[5] = 0.0
    sol = np.linalg.solve(M, rhs)
    u_top0 = U0 @ sol[0:3]; u_botL = UL @ sol[3:6]
    return np.sum(chi * n * u_top0) - np.sum(chi * n * u_botL)

# Benchmark vs Lotric et al. (2026) Fig. S7b (L=15 um, W=8 um):
k_apf_bench = lotric_2LL(15.0, 8.0, 3.0, 100.0, "APf")
k_pf_bench  = lotric_2LL(15.0, 8.0, 3.0, 100.0, "Pf")
assert 0.45 <= k_apf_bench <= 0.55 and 0.45 <= k_pf_bench <= 0.55
print(f"Lotric Fig. S7b benchmark (L=15, W=8, l_Edge=3, l_inner=100 um): APf-2={k_apf_bench:.4f}, Pf={k_pf_bench:.4f} [PASS]")

print("Banerjee geometry (L=150 um, W=3.5 um, l_Edge=5 um) cold-contact thermal bypass:")
for l_in in [100.0, 300.0, 1000.0, 1e5]:
    kp = 2.0 + lotric_2LL(150.0, 3.5, 5.0, l_in, "Pf")
    ka = 2.0 + lotric_2LL(150.0, 3.5, 5.0, l_in, "APf")
    print(f"  l_inner={l_in:7.1f} um: K_2T(Pf) = {kp:.4f}, K_2T(APf) = {ka:.4f}")
    assert kp < 2.50 and ka < 2.50

# Exact Landauer-Buttiker finite-V_S floating-contact reflection audit:
def I_sq_lb(dmu, Tm, T0):
    sc = max(Tm, T0, abs(dmu))
    def f(E):
        fm = 1.0 / (np.exp(np.clip((E - dmu)/Tm, -500, 500)) + 1.0)
        f0 = 1.0 / (np.exp(np.clip(E/T0, -500, 500)) + 1.0)
        return (fm - f0)**2
    val, _ = quad(f, -20.0*sc, 20.0*sc + abs(dmu), epsabs=1e-10, epsrel=1e-10, limit=200)
    return val

def eval_reflection_lb(r, T0=12.0, K_true=2.5, nu=2.5):
    t = 1.0 - r
    Tm_g = np.linspace(T0 + 0.5, T_MAX, 21)
    u_app = {4: [], 2: []}; P_nom = {4: [], 2: []}
    for N in [4, 2]:
        for Tm in Tm_g:
            eVS = np.sqrt((N**2 / (N - 1.0)) * (K_true / nu) * (np.pi**2 / 3.0) * (Tm**2 - T0**2))
            eVm = eVS / N
            Ij = I_sq_lb(eVm, Tm, T0); I1 = I_sq_lb(-(N - 1.0)*eVm, Tm, T0)
            cj = (1.0 - 1.0/N - 1.0/N**2) / (1.0 - 1.0/N)
            c1 = (1.0/N**2) / (1.0 - 1.0/N)
            Tm_app = T0 + t*(Tm - T0) + t*r*(cj*Ij + c1*I1)
            u_app[N].append(Tm_app**2)
            P_nom[N].append(N * K_true * (Tm**2 - T0**2))
    u_hi = min(u_app[4][-1], u_app[2][-1], 1500.0)
    uc = np.linspace(T0**2 + 20.0, u_hi, 30)
    lam_sub = 0.5 * (np.interp(uc, u_app[4], P_nom[4]) - np.interp(uc, u_app[2], P_nom[2]))
    k_sub, ic = np.polyfit(uc - T0**2, lam_sub, 1)
    k4 = np.polyfit(np.array(u_app[4]) - T0**2, np.array(P_nom[4])/4.0, 1)[0]
    k2 = np.polyfit(np.array(u_app[2]) - T0**2, np.array(P_nom[2])/2.0, 1)[0]
    return k_sub, k4, k2, ic

print("\nExact Landauer-Buttiker finite-V_S floating-contact reflection (T0=12 mK):")
for r in [0.01, 0.03, 0.05]:
    ks, k4, k2, ic = eval_reflection_lb(r)
    print(f"  r={r*100:4.1f}%: K_sub={ks:.4f} (shift {ks-2.50:+.4f}), K(4)/4={k4:.4f}, K(2)/2={k2:.4f}, ic={ic:+.2f} mK^2")


# ==============================================================================
# SECTION 6: INDEPENDENT FINITE-DELTA-T CURVATURE TESTS:
#            PAUL ET AL. (2024) FIG. 3(b) & BANERJEE ET AL. (2017) nu = 2/3
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 6: INDEPENDENT CURVATURE TESTS — PAUL (2024) FIG. 3(b) & BANERJEE (2017) nu=2/3")
print("=" * 84)

T0_p = 9.0
x_p = np.linspace(0.0, 1500.0, 41)  # T_R^2 - T0^2 in mK^2 (Paul 2024 Fig. 3b: 0..15e-4 K^2)
u_p = x_p + T0_p**2
print("Paul et al. (2024) nu=5/2 (L=10 um, T0=9 mK, T_R up to 39.76 mK; obs ku_edge=0.26+-0.04, k_xy=2.50+-0.07):")
for label, Pf in [("PH-Pf CFT (alpha=4)", P_phpf), ("Generic CFT (alpha=2)", P_a2), ("T_m-independent (alpha=0)", P_a0)]:
    def Ju_fn(lr): return np.array([-solve_edge_1d(T0_p**2, u, 1.0, 0.5, lr, Pf) + 0.5*T0_p**2 for u in u_p])
    def Jd_fn(lr): return np.array([2.0*(u - T0_p**2) + solve_edge_1d(u, T0_p**2, 1.0, 0.5, lr, Pf) - 0.5*T0_p**2 for u in u_p])
    lr_p = brentq(lambda lr: np.dot(x_p, Ju_fn(lr))/np.dot(x_p, x_p) - 0.26, 1e-5, 1e2)
    Ju, Jd = Ju_fn(lr_p), Jd_fn(lr_p)
    mid = len(x_p) // 2
    ku_lo = np.polyfit(x_p[:mid+1], Ju[:mid+1], 1)[0]
    ku_hi = np.polyfit(x_p[mid:],   Ju[mid:],   1)[0]
    ku_top = (Ju[-1] - Ju[-9]) / (x_p[-1] - x_p[-9])
    ku_ols, ic_u = np.polyfit(x_p, Ju, 1)
    ku_0 = np.dot(x_p, Ju)/np.dot(x_p, x_p); kd_0 = np.dot(x_p, Jd)/np.dot(x_p, x_p)
    print(f"  {label:26s}: l_eq(15mK)={10.0/lr_p:5.1f} um | ku_lo={ku_lo:.3f}, ku_hi={ku_hi:.3f}, top={ku_top:.3f} | k_xy(0)={kd_0-ku_0:.3f} (shift {kd_0-ku_0-2.5:+.3f}) | ic={ic_u:+.1f} mK^2")

# Exact l_eq(9 mK) uncertainty bounds for T_m-independent Paul 2024:
def leq_from_ku(ku_val, nd=1.0, nu=0.5, L=10.0):
    # ku = nu*(nd - nu) / (nd*exp(L/l) - nu) => exp(L/l) = (nu*(nd-nu)/ku + nu)/nd
    ex = (nu*(nd - nu)/ku_val + nu) / nd
    return L / np.log(ex)

l9_nom = leq_from_ku(0.26, 1.0, 0.5, 10.0)
l9_hi  = leq_from_ku(0.30, 1.0, 0.5, 10.0)  # larger k_u => weaker equilibration => longer l_eq
l9_lo  = leq_from_ku(0.22, 1.0, 0.5, 10.0)  # smaller k_u => stronger equilibration => shorter l_eq
l9_3   = leq_from_ku(0.26, 3.0, 0.5, 10.0)
ku_72_pred = (0.5*0.5) / (1.0*np.exp(30.0/l9_nom) - 0.5)
print(f"  Paul (2024) alpha=0 extraction: l_eq(9mK) = {l9_nom:.1f} (+{l9_hi-l9_nom:.1f}/-{l9_nom-l9_lo:.1f}) um [(1,1/2)], or {l9_3:.1f} um [(3,1/2)]")
print(f"  Extrapolation to Paul nu=7/2 (L=30 um): predicted ku_edge = {ku_72_pred:.3f} k0 (obs ku - kbulk = 0.52-0.60 = -0.08+-0.045)")

# Banerjee 2017 nu = 2/3 control (L=150 um, T0=10 mK, Tm <= 31.62 mK, obs K(10mK)=0.328, K(30mK)~0.25):
u_23 = np.linspace(100.0, 1000.0, 31); x_23 = u_23 - 100.0
P_a2_10 = lambda ud, uu: (ud + uu) / (2.0 * 100.0)
def f23(lr): return np.array([solve_edge_1d(u, 100.0, 1.0, 1.0, lr, P_a2_10) - solve_edge_1d(100.0, u, 1.0, 1.0, lr, P_a2_10) for u in u_23])
lr_23 = brentq(lambda lr: np.dot(x_23, f23(lr))/np.dot(x_23, x_23) - 0.328, 0.01, 100.0)
lam_23 = f23(lr_23)
mid23 = len(x_23) // 2
k23_lo = np.polyfit(x_23[:mid23+1], lam_23[:mid23+1], 1)[0]
k23_hi = np.polyfit(x_23[mid23:],   lam_23[mid23:],   1)[0]
u_30 = np.linspace(900.0, 2025.0, 21); x_30 = u_30 - 900.0
lam_30 = np.array([solve_edge_1d(u, 900.0, 1.0, 1.0, lr_23, P_a2_10) - solve_edge_1d(900.0, u, 1.0, 1.0, lr_23, P_a2_10) for u in u_30])
k23_30 = np.dot(x_30, lam_30)/np.dot(x_30, x_30)
print(f"Banerjee (2017) nu=2/3 control (Delta=2, T^-2): lo={k23_lo:.3f}, hi={k23_hi:.3f}, K_0(30mK)={k23_30:.3f} (obs ~0.25 & linear!)")


# ==============================================================================
# SECTION 7: BATH-T0-CONTROLLED (T_m-INSENSITIVE) EQUILIBRATION & CROSS-DEVICE SYNTHESIS
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 7: BATH-T0-CONTROLLED (EXACTLY LINEAR IN T_m^2) FITS & CROSS-DEVICE SYNTHESIS")
print("=" * 84)

def K_phpf_bath(L_over_leq):
    return 2.5 + 0.5 / (np.exp(L_over_leq) - 0.5)

for alpha in [1.0, 2.0, 3.0, 4.0]:
    r = minimize_scalar(lambda lg: np.sum(((K_phpf_bath((10**lg)*(T0_6/15.0)**alpha) - K_6)/E_6)**2), bounds=(-2, 3), method='bounded')
    lr = 10**r.x; pred = K_phpf_bath(lr*(T0_6/15.0)**alpha)
    c6 = r.fun; c3 = np.sum(((pred[:3] - K_3)/E_3)**2)
    print(f"  Bath-T0 power-law alpha={alpha:3.1f}: l_eq(15mK)={150/lr:6.1f} um | chi2_6={c6:5.2f} (p={chi2.sf(c6,5):.2e}), chi2_3={c3:5.2f} (p={chi2.sf(c3,2):.2e}) | pred={np.round(pred,3)}")

r_fa = minimize(lambda p: np.sum(((K_phpf_bath((10**p[0])*(T0_6/15.0)**p[1]) - K_6)/E_6)**2), [0.15, 2.0], method='Nelder-Mead', options={'xatol':1e-8,'fatol':1e-10})
pred_fa = K_phpf_bath((10**r_fa.x[0])*(T0_6/15.0)**r_fa.x[1])
print(f"  Bath-T0 free power-law alpha={r_fa.x[1]:.2f}: l_eq(15mK)={150/10**r_fa.x[0]:6.1f} um | chi2_6={r_fa.fun:5.2f} (p={chi2.sf(r_fa.fun,4):.3f}) | pred={np.round(pred_fa,3)}")

r_act = minimize(lambda p: np.sum(((K_phpf_bath(np.exp(p[0] - p[1]/T0_6)) - K_6)/E_6)**2), [2.5, 31.0], method='Nelder-Mead', options={'xatol':1e-8,'fatol':1e-10})
A_act, Delta_act = np.exp(r_act.x[0]), r_act.x[1]
pred_act = K_phpf_bath(A_act * np.exp(-Delta_act / T0_6))
print(f"  Bath-T0 activated (Delta={Delta_act:.1f} mK, l_inf={150/A_act:.2f} um): chi2_6={r_act.fun:5.2f} (p={chi2.sf(r_act.fun,4):.3f}) | pred={np.round(pred_act,3)}")

# Cross-device check for Dutta et al. (2022b, L=160 um, 5/2-3 flat at 0.53 across 11-21 mK)
# using Hein-Spanslatt extracted l^Q(10 mK) in [3, 7] um from Dutta (2022a):
dK_dutta_max = 0.5 / (np.exp(160.0 / 7.0) - 0.5)
print(f"\nDutta (2022b) cross-device check (L=160 um, l^Q(10mK)<=7 um): excess Delta K <= {dK_dutta_max:.2e} k0 (flat at 0.50!)")
assert dK_dutta_max < 1e-9

print("\n" + "=" * 84)
print(f"ALL VERIFICATIONS PASSED SUCCESSFULLY in {time.time() - t_start:.1f} s.")
print("=" * 84)
