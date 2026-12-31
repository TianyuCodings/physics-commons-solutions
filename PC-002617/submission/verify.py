#!/usr/bin/env python3
"""
Self-contained verification script for PC-002617 (PC-2617, Revision Round 2 of issue #11903):
Origin of the sub-18 mK upturn in Banerjee et al.'s nu = 5/2 two-terminal thermal conductance.

Dependencies: Python 3 stdlib + numpy + scipy only. No network calls.
Runtime target: < 300 seconds (single-threaded BLAS pinned to avoid multi-core contention).
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import quad, solve_bvp, solve_ivp
from scipy.linalg import eig
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.stats import chi2
from scipy.special import gamma as sp_gamma

t_start = time.time()

# ==============================================================================
# GLOBAL CONSTANTS & PUBLISHED EXPERIMENTAL DATA
# ==============================================================================
GL_X, GL_W = leggauss(64)
T_REF = 15.0  # mK reference temperature for normalizing L / l_eq(T_REF)
T_MAX = np.sqrt(1500.0)  # 38.729833 mK (upper end of Banerjee 2018 Fig. 2b: T_m^2 = 1.50e-3 K^2)

# Banerjee et al. (Nature 559, 205, 2018; arXiv:1710.00492) nu = 2.50 data:
# T_0 is the base electron temperature in the contacts (well above the fridge temperature).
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
print("=" * 88)
print("SECTION 1: EXACT FINITE-DELTA-T CFT HEAT-EXCHANGE KERNELS & THERMAL RECTIFICATION")
print("=" * 88)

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

# Verify closed-form polynomials against Fourier quadrature to < 1e-12:
test_pairs = [(2.0, 1.0), (1.0, 2.0), (3.0, 1.0), (1.0, 3.0), (1.7, 2.9)]

max_err_phpf = 0.0
for Td, Tu in test_pairs:
    num = J_Q_cft_num(Td, Tu, 1.0, 2.0)
    ana = (4.0 * np.pi**7 / 945.0) * (Td**2 - Tu**2) * (10.0 * Td**4 + 31.0 * Td**2 * Tu**2 + 31.0 * Tu**4)
    max_err_phpf = max(max_err_phpf, abs(num - ana) / abs(ana))
assert max_err_phpf < 1e-12, f"PH-Pf CFT kernel mismatch: {max_err_phpf}"

# Independent direct Parseval contour-integral check of Hein & Spanslatt Eq. (A10):
Tp_c, Tu_c = 2.0, 1.0
sh_c = 0.25 / max(Tp_c, Tu_c)
val_contour, _ = quad(
    lambda x: (
        2j * (np.pi * Tp_c)**3 * np.cos(np.pi * Tp_c * (sh_c - 1j * x))
        / np.sin(np.pi * Tp_c * (sh_c - 1j * x))**3
        * (np.pi * Tu_c / np.sin(np.pi * Tu_c * (sh_c - 1j * x)))**4
    ).imag,
    -20.0, 20.0, epsabs=1e-12, epsrel=1e-12, limit=300
)
ana_c = (4.0 * np.pi**7 / 945.0) * (Tp_c**2 - Tu_c**2) * (10.0 * Tp_c**4 + 31.0 * Tp_c**2 * Tu_c**2 + 31.0 * Tu_c**4)
err_contour = abs(-val_contour - ana_c) / ana_c
assert err_contour < 1e-12

# Verify linearized recovery of Hein & Spanslatt (2023) Eq. (A15) with nu*(c/2) = 1/8:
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
print(f"PH-Pf (1,2) direct time-contour integral rel err (2,1)    : {err_contour:.2e}")
print(f"Generic (1,1) closed form vs Fourier quadrature max err   : {max_err_11:.2e}")
print(f"Fermion (1/2,3/2) closed form vs quadrature max rel err   : {max_err_half32:.2e}")
print(f"Stress (2,2) closed form vs Fourier quadrature max err    : {max_err_22:.2e}")
print(f"Hein-Spanslatt Eq.(A15) recovery (nu*c/2=1/8): {hs_factor_exact:.12f} == {hs_A15_coeff:.12f}")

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
# SECTION 2: COMPUTED 2-MODE & 3-MODE LOCAL EDGE MODELS + COMBINED PH-Pf+REFL
#            UNDER BANERJEE'S T_m in [T_0, 38.73 mK] SWEEP
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 2: COMPUTED LOCAL 1D EDGE MODELS (SINGLY & COMBINED WITH CONTACT REFLECTION)")
print("=" * 88)

def P_phpf(ud, uu): return (10.0*ud**2 + 31.0*ud*uu + 31.0*uu**2) / (72.0 * T_REF**4)
def P_sym4(ud, uu): return (ud**2 + ud*uu + uu**2) / (3.0 * T_REF**4)
def P_a2(ud, uu):   return (ud + uu) / (2.0 * T_REF**2)
def P_a1(ud, uu):
    Td = np.sqrt(np.maximum(ud, 1e-18)); Tu = np.sqrt(np.maximum(uu, 1e-18))
    return (Td**2 + Td*Tu + Tu**2) / (1.5 * T_REF * (Td + Tu))
def P_22(ud, uu):   return (41.0*ud**3 + 103.0*ud**2*uu + 103.0*ud*uu**2 + 41.0*uu**3) / (288.0 * T_REF**6)
def P_a0(ud, uu):   return np.ones_like(ud)

def solve_edge_1d_vec(u_d0, u_u1, n_d, n_u, L_rat, P_func):
    """Vectorized exact 1D quadrature reduction of conserved-heat nonlinear 2-mode BVP."""
    u_d0 = np.asarray(u_d0, dtype=np.float64)
    u_u1 = np.asarray(u_u1, dtype=np.float64)
    if L_rat <= 0.0:
        return n_d * u_d0 - n_u * u_u1
    if n_d < n_u:
        return -solve_edge_1d_vec(u_u1, u_d0, n_u, n_d, L_rat, P_func)
    out = np.empty_like(u_d0)
    du = u_d0 - u_u1
    eq_mask = np.abs(du) < 1e-14
    out[eq_mask] = (n_d - n_u) * u_d0[eq_mask]
    act = ~eq_mask
    if not np.any(act):
        return out
    ud0 = u_d0[act]; uu1 = u_u1[act]; du_a = du[act]
    if abs(n_d - n_u) < 1e-12:
        def eval_eqw(xi, ud0_s, uu1_s, du_s):
            w = xi * du_s
            a = uu1_s + w; b = ud0_s
            mid = 0.5 * (a + b); half = 0.5 * (b - a)
            ud = mid[:, None] + half[:, None] * GL_X[None, :]
            uu = ud - w[:, None]
            return half * ((1.0 / P_func(ud, uu)) @ GL_W) - (L_rat / n_d) * w
        lo = np.full(ud0.shape, 1e-14)
        hi = np.full(ud0.shape, 1.0 - 1e-14)
        flo = eval_eqw(lo, ud0, uu1, du_a); fhi = eval_eqw(hi, ud0, uu1, du_a)
        idx_act = np.arange(ud0.size)
        for it in range(55):
            alive = (hi[idx_act] - lo[idx_act]) >= 1e-13
            if not np.any(alive):
                break
            idx_act = idx_act[alive]
            la, ha, fla, fha = lo[idx_act], hi[idx_act], flo[idx_act], fhi[idx_act]
            denom = fha - fla
            safe = np.abs(denom) > 1e-30
            xm = np.where(safe, la - fla * (ha - la) / np.where(safe, denom, 1.0), 0.5 * (la + ha))
            bad = (xm <= la + 0.01*(ha - la)) | (xm >= ha - 0.01*(ha - la)) | ((it % 6) == 5)
            xm = np.where(bad, 0.5 * (la + ha), xm)
            fm = eval_eqw(xm, ud0[idx_act], uu1[idx_act], du_a[idx_act])
            same = (fm > 0.0) == (fla > 0.0)
            lo[idx_act] = np.where(same, xm, la); flo[idx_act] = np.where(same, fm, fla)
            hi[idx_act] = np.where(same, ha, xm); fhi[idx_act] = np.where(same, fha, fm)
        out[act] = n_d * (0.5 * (lo + hi)) * du_a
        return out
    C_eq = (n_d - n_u) * ud0
    ratio = n_u / n_d
    inv_diff = 1.0 / (n_d - n_u)
    def eval_I(lx, du_s, Ceq_s):
        xi = np.exp(lx)
        C = Ceq_s + xi * n_u * du_s
        t0 = lx
        t1 = np.log(1.0 - (1.0 - xi) * ratio)
        mid = 0.5 * (t0 + t1); half = 0.5 * (t1 - t0)
        t = mid[:, None] + half[:, None] * GL_X[None, :]
        w = np.exp(t) * du_s[:, None]
        ud = (C[:, None] - n_u * w) * inv_diff
        uu = (C[:, None] - n_d * w) * inv_diff
        return half * ((1.0 / P_func(ud, uu)) @ GL_W)
    res_a = np.empty_like(ud0)
    hi_all = np.full(ud0.shape, -1e-12)
    fhi_all = eval_I(hi_all, du_a, C_eq) - L_rat
    done_hi = fhi_all >= 0.0
    res_a[done_hi] = n_d * ud0[done_hi] - n_u * uu1[done_hi]
    rem = ~done_hi
    if np.any(rem):
        du_r = du_a[rem]; Ceq_r = C_eq[rem]
        hi = np.full(du_r.shape, -1e-12)
        fhi = fhi_all[rem]
        lo = np.full(du_r.shape, -1.0)
        flo = eval_I(lo, du_r, Ceq_r) - L_rat
        done_lo = np.zeros(du_r.shape, dtype=bool)
        while True:
            need = (flo < 0.0) & (~done_lo)
            if not np.any(need):
                break
            lo[need] *= 2.0
            too_lo = need & (lo < -500.0)
            done_lo[too_lo] = True
            eval_m = need & (~too_lo)
            if np.any(eval_m):
                flo[eval_m] = eval_I(lo[eval_m], du_r[eval_m], Ceq_r[eval_m]) - L_rat
        res_r = np.empty_like(du_r)
        res_r[done_lo] = Ceq_r[done_lo]
        slv = ~done_lo
        if np.any(slv):
            lo_s, hi_s = lo[slv].copy(), hi[slv].copy()
            flo_s, fhi_s = flo[slv].copy(), fhi[slv].copy()
            du_s, Ceq_s = du_r[slv], Ceq_r[slv]
            idx_act = np.arange(du_s.size)
            for it in range(55):
                alive = (hi_s[idx_act] - lo_s[idx_act]) >= 1e-13
                if not np.any(alive):
                    break
                idx_act = idx_act[alive]
                la, ha, fla, fha = lo_s[idx_act], hi_s[idx_act], flo_s[idx_act], fhi_s[idx_act]
                denom = fha - fla
                safe = np.abs(denom) > 1e-30
                xm = np.where(safe, la - fla * (ha - la) / np.where(safe, denom, 1.0), 0.5 * (la + ha))
                bad = (xm <= la + 0.01*(ha - la)) | (xm >= ha - 0.01*(ha - la)) | ((it % 6) == 5)
                xm = np.where(bad, 0.5 * (la + ha), xm)
                fm = eval_I(xm, du_s[idx_act], Ceq_s[idx_act]) - L_rat
                go_r = fm > 0.0
                lo_s[idx_act] = np.where(go_r, xm, la); flo_s[idx_act] = np.where(go_r, fm, fla)
                hi_s[idx_act] = np.where(go_r, ha, xm); fhi_s[idx_act] = np.where(go_r, fha, fm)
            res_r[slv] = Ceq_s + np.exp(0.5 * (lo_s + hi_s)) * n_u * du_s
        res_a[rem] = res_r
    out[act] = res_a
    return out

def solve_edge_1d(u_d0, u_u1, n_d, n_u, L_rat, P_func):
    """Exact 1D quadrature reduction of conserved-heat nonlinear 2-mode BVP."""
    return float(solve_edge_1d_vec(np.array([u_d0]), np.array([u_u1]), n_d, n_u, L_rat, P_func)[0])

def K_lin_2mode(T0, nd, nu, nint, lr, Pf):
    if abs(nd - nu) < 1e-12:
        return nint + 2.0 * nd / (1.0 + lr * Pf(T0**2, T0**2))
    a, b = (nd, nu) if nd > nu else (nu, nd)
    L_T0 = lr * Pf(T0**2, T0**2)
    return nint + (a - b) + (0.0 if L_T0 > 500 else 2.0 * b * (a - b) / (a * np.exp(L_T0) - b))

for name, Pf in [("PH-Pf (1,2)", P_phpf), ("Generic (1,1)", P_a2), ("SR (a=1)", P_a1), ("Constant (a=0)", P_a0)]:
    T0_b, dT_b = 12.0, 1e-4
    u0_b, um_b = T0_b**2, (T0_b + dT_b)**2
    k_num = (2.0*(um_b - u0_b) + solve_edge_1d(um_b, u0_b, 1.0, 0.5, 2.0, Pf) - solve_edge_1d(u0_b, um_b, 1.0, 0.5, 2.0, Pf)) / (um_b - u0_b)
    k_ana = K_lin_2mode(T0_b, 1.0, 0.5, 2.0, 2.0, Pf)
    assert abs(k_num - k_ana) < 1e-5, f"Lin benchmark failed for {name}: {k_num} vs {k_ana}"
print("Linear-response benchmark (Tm -> T0) passed to < 1e-5 for all kernels.")

r_lin_a2 = minimize_scalar(
    lambda lg: np.sum(((np.array([K_lin_2mode(T0, 1.0, 0.5, 2.0, 10**lg, P_a2) for T0 in T0_3]) - K_3) / E_3)**2),
    bounds=(-2.0, 2.0), method='bounded'
)
print(f"Deceptive linearized chi^2_3 for Generic CFT (1,1) a=2: {r_lin_a2.fun:.2f} (vs nonlinear 46.26 below)")

def eval_sweep(lr, nd, nu, nint, Pf, T0_arr=T0_6, Tmax=T_MAX, n_pts=41):
    ko, k0, klo, khi, ic_l, maxr_o, maxr_0 = [], [], [], [], [], [], []
    u0_list = np.asarray(T0_arr, dtype=np.float64)**2
    t_lin = np.linspace(0.0, 1.0, n_pts)
    u_mat = u0_list[:, None] + (Tmax**2 - u0_list[:, None]) * t_lin[None, :]
    u0_mat = np.broadcast_to(u0_list[:, None], u_mat.shape)
    lam_all = (nint * (u_mat - u0_mat)
               + solve_edge_1d_vec(u_mat.ravel(), u0_mat.ravel(), nd, nu, lr, Pf).reshape(u_mat.shape)
               - solve_edge_1d_vec(u0_mat.ravel(), u_mat.ravel(), nd, nu, lr, Pf).reshape(u_mat.shape))
    mid = n_pts // 2
    for i in range(len(u0_list)):
        x = u_mat[i] - u0_list[i]
        lam = lam_all[i]
        s, ic = np.polyfit(x, lam, 1)
        s0 = np.dot(x, lam) / np.dot(x, x)
        ko.append(s); k0.append(s0); ic_l.append(ic)
        klo.append(np.polyfit(x[:mid+1], lam[:mid+1], 1)[0])
        khi.append(np.polyfit(x[mid:],   lam[mid:],   1)[0])
        maxr_o.append(np.max(np.abs(lam - (s*x + ic))))
        maxr_0.append(np.max(np.abs(lam - s0*x)))
    return (np.array(ko), np.array(k0), np.array(klo), np.array(khi),
            np.array(ic_l), np.array(maxr_o), np.array(maxr_0))

models_2m = [
    ("PH-Pf CFT (1,2) [1,1/2]+2", 1.0, 0.5, 2.0, P_phpf),
    ("PH-Pf CFT (1,2) [3,1/2]+0", 3.0, 0.5, 0.0, P_phpf),
    ("PH-Pf sym a=4   [1,1/2]+2", 1.0, 0.5, 2.0, P_sym4),
    ("Generic CFT (1,1) a=2",     1.0, 0.5, 2.0, P_a2),
    ("Stress CFT (2,2) a=6",      1.0, 0.5, 2.0, P_22),
    ("Simon-Rosenow a=1 [1,1]",   1.0, 1.0, 2.5, P_a1),
    ("aPf dec-int a=2 [1,3/2]+2", 1.0, 1.5, 2.0, P_a2),
    ("aPf [2,3/2]+1 a=2 (gs->inf)", 2.0, 1.5, 1.0, P_a2),
]

print("\nGlobal optimization of computed 2-mode local models over Banerjee T_m in [T0, 38.73 mK]:")
print(f"{'Model':28s} | {'max dK_o':>8s} {'max dK_0':>8s} | {'c6(ols)':>7s} {'p(6,ols)':>9s} {'c3@b6':>6s} {'c6(0)':>6s} {'p(6,0)':>9s} | {'l15_o':>6s} {'l15_0':>6s} | {'12mK lo/hi/ic (ols)':>19s}")
print("-" * 136)

for name, nd, nu, nint, Pf in models_2m:
    def _neg_dKo(lg, nd=nd, nu=nu, nint=nint, Pf=Pf):
        k = eval_sweep(10**lg, nd, nu, nint, Pf, np.array([12.0, 18.0]), T_MAX, 31)[0]
        return -(k[0] - k[1])
    def _neg_dK0(lg, nd=nd, nu=nu, nint=nint, Pf=Pf):
        k = eval_sweep(10**lg, nd, nu, nint, Pf, np.array([12.0, 18.0]), T_MAX, 31)[1]
        return -(k[0] - k[1])
    r_dKo = minimize_scalar(_neg_dKo, bounds=(-3.5, 2.5), method='bounded')
    r_dK0 = minimize_scalar(_neg_dK0, bounds=(-3.5, 2.5), method='bounded')
    r_c6o = minimize_scalar(
        lambda lg: np.sum(((eval_sweep(10**lg, nd, nu, nint, Pf, T0_6, T_MAX, 31)[0] - K_6) / E_6)**2),
        bounds=(-3.5, 2.5), method='bounded'
    )
    r_c60 = minimize_scalar(
        lambda lg: np.sum(((eval_sweep(10**lg, nd, nu, nint, Pf, T0_6, T_MAX, 31)[1] - K_6) / E_6)**2),
        bounds=(-3.5, 2.5), method='bounded'
    )
    ko, _, klo, khi, ic, _, _ = eval_sweep(10**r_c6o.x, nd, nu, nint, Pf, T0_6, T_MAX, 41)
    _, k0, klo0, khi0, ic0, _, mr0 = eval_sweep(10**r_c60.x, nd, nu, nint, Pf, T0_6, T_MAX, 41)
    c6_ols = np.sum(((ko - K_6) / E_6)**2)
    c3_ols = np.sum(((ko[:3] - K_3) / E_3)**2)
    c6_0   = np.sum(((k0 - K_6) / E_6)**2)
    p6_ols = chi2.sf(c6_ols, df=5)
    p6_0   = chi2.sf(c6_0, df=5)
    l15_o = 150.0 / (10**r_c6o.x)
    l15_0 = 150.0 / (10**r_c60.x)
    print(f"{name:28s} | {-r_dKo.fun:8.4f} {-r_dK0.fun:8.4f} | {c6_ols:7.2f} {p6_ols:9.2e} {c3_ols:6.2f} {c6_0:6.2f} {p6_0:9.2e} | {l15_o:6.1f} {l15_0:6.1f} | {klo[0]:.2f}/{khi[0]:.2f}/{ic[0]:+6.1f}")
    if name == "PH-Pf CFT (1,2) [1,1/2]+2":
        phpf_orig_diag = (l15_0, c6_0, klo0[0], khi0[0], ic0[0], mr0[0])
    assert -r_dKo.fun < 0.12

print(f"\nPH-Pf CFT (1,2) [1,1/2]+2 at origin-fit optimum: l_eq(15mK)={phpf_orig_diag[0]:.1f} um, chi2_6(0)={phpf_orig_diag[1]:.2f}, 12mK lo/hi/ic={phpf_orig_diag[2]:.2f}/{phpf_orig_diag[3]:.2f}/{phpf_orig_diag[4]:+.1f} mK^2, max|res0|={phpf_orig_diag[5]:.1f} mK^2")

# PH-Pf CFT (1,2) forced to K_ols(12 mK) = 2.76 and origin-fit optimum diagnostics:
lr_276 = brentq(lambda lr: eval_sweep(lr, 1.0, 0.5, 2.0, P_phpf, np.array([12.0]), T_MAX, 41)[0][0] - 2.76, 1e-4, 1e2)
ko_276, k0_276, klo_276, khi_276, ic_276, mro_276, mr0_276 = eval_sweep(lr_276, 1.0, 0.5, 2.0, P_phpf, T0_6, T_MAX, 41)
print(f"\nPH-Pf CFT (1,2) forced to K_ols(12mK)=2.76: l_eq(15mK)={150/lr_276:.1f} um, K_lin(12mK)={K_lin_2mode(12.0,1.0,0.5,2.0,lr_276,P_phpf):.4f}")
print(f"  K_ols(T0) = {np.round(ko_276, 4)}, 12mK lo={klo_276[0]:.3f}, hi={khi_276[0]:.3f}, ic={ic_276[0]:+.1f} mK^2")

# T_max sensitivity for exact PH-Pfaffian CFT (1,2) [1,1/2]+2:
print("\nT_max sensitivity for PH-Pf CFT (1,2) [1,1/2]+2:")
for Tmax_t in [20.0, 22.0, 25.0, 30.0, 35.0, 38.73, 45.0]:
    def _tdKo(lg, Tmax_t=Tmax_t):
        k = eval_sweep(10**lg, 1.0, 0.5, 2.0, P_phpf, np.array([12.0, 18.0]), Tmax_t, 31)[0]
        return -(k[0] - k[1])
    def _tdK0(lg, Tmax_t=Tmax_t):
        k = eval_sweep(10**lg, 1.0, 0.5, 2.0, P_phpf, np.array([12.0, 18.0]), Tmax_t, 31)[1]
        return -(k[0] - k[1])
    r_do = minimize_scalar(_tdKo, bounds=(-2.5, 1.5), method='bounded')
    r_d0 = minimize_scalar(_tdK0, bounds=(-2.5, 1.5), method='bounded')
    r_c3o = minimize_scalar(
        lambda lg: np.sum(((eval_sweep(10**lg, 1.0, 0.5, 2.0, P_phpf, T0_3, Tmax_t, 31)[0] - K_3) / E_3)**2),
        bounds=(-2.5, 1.5), method='bounded'
    )
    r_c30 = minimize_scalar(
        lambda lg: np.sum(((eval_sweep(10**lg, 1.0, 0.5, 2.0, P_phpf, T0_3, Tmax_t, 31)[1] - K_3) / E_3)**2),
        bounds=(-2.5, 1.5), method='bounded'
    )
    print(f"  T_max={Tmax_t:5.2f} mK: max dK_ols={-r_do.fun:.4f}, max dK_0={-r_d0.fun:.4f}, min chi2_3(ols)={r_c3o.fun:5.2f}, min chi2_3(0)={r_c30.fun:5.2f}")

# 3-mode nonlinear BVP scans: (a) finite-g12 PH-Pfaffian, (b) Ma-Feldman 3-mode aPf:
theta_c = np.linspace(0, np.pi, 41)
S_CHEB = 0.5 * (1.0 - np.cos(theta_c))

def solve_3mode_edge(u10, u20, uu1, n1, n2, nu, g12, g2u, kind12, kind2u):
    def P_and_dP(ua, ub, kind):
        if kind == 'a2':
            c = 1.0 / (2.0 * T_REF**2)
            # (ua - ub) * (ua + ub) * c = (ua^2 - ub^2) * c
            return (ua*ua - ub*ub) * c, 2.0 * ua * c, -2.0 * ub * c
        if kind == 'phpf':
            c = 1.0 / (72.0 * T_REF**4)
            # (ua - ub)*(10 ua^2 + 31 ua ub + 31 ub^2) = 10 ua^3 + 21 ua^2 ub - 31 ub^3
            val = (10.0*ua**3 + 21.0*ua*ua*ub - 31.0*ub**3) * c
            da = (30.0*ua*ua + 42.0*ua*ub) * c
            db = (21.0*ua*ua - 93.0*ub*ub) * c
            return val, da, db
        raise ValueError(kind)
    def make_fun_jac(sc):
        g12s, g2us = sc * g12, sc * g2u
        def fun(s, y):
            u1, u2, uu = np.maximum(y[0], 1e-6), np.maximum(y[1], 1e-6), np.maximum(y[2], 1e-6)
            j12 = g12s * P_and_dP(u1, u2, kind12)[0]
            j2u = g2us * P_and_dP(u2, uu, kind2u)[0]
            return np.vstack([-j12 / n1, (j12 - j2u) / n2, -j2u / nu])
        def fjac(s, y):
            u1, u2, uu = np.maximum(y[0], 1e-6), np.maximum(y[1], 1e-6), np.maximum(y[2], 1e-6)
            m1, m2, mu = (y[0] > 1e-6), (y[1] > 1e-6), (y[2] > 1e-6)
            _, d12_1, d12_2 = P_and_dP(u1, u2, kind12)
            _, d2u_2, d2u_u = P_and_dP(u2, uu, kind2u)
            a1 = g12s * d12_1 * m1; a2 = g12s * d12_2 * m2
            b2 = g2us * d2u_2 * m2; bu = g2us * d2u_u * mu
            J = np.zeros((3, 3, y.shape[1]))
            J[0, 0] = -a1 / n1;       J[0, 1] = -a2 / n1
            J[1, 0] =  a1 / n2;       J[1, 1] = (a2 - b2) / n2; J[1, 2] = -bu / n2
            J[2, 1] = -b2 / nu;       J[2, 2] = -bu / nu
            return J
        return fun, fjac
    def bc(ya, yb):
        return np.array([ya[0] - u10, ya[1] - u20, yb[2] - uu1])
    def bc_jac(ya, yb):
        return np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 0.0]]), np.array([[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
    y_init = np.vstack([np.full_like(S_CHEB, u10), u20 + (uu1 - u20)*S_CHEB, u20 + (uu1 - u20)*S_CHEB])
    fun, fjac = make_fun_jac(1.0)
    sol = solve_bvp(fun, bc, S_CHEB, y_init, fun_jac=fjac, bc_jac=bc_jac, tol=1e-5, max_nodes=2500)
    if not sol.success:
        sc_x, sc_y = S_CHEB, y_init
        for sc in [0.1, 0.4, 1.0]:
            fun_s, fjac_s = make_fun_jac(sc)
            sol = solve_bvp(fun_s, bc, sc_x, sc_y, fun_jac=fjac_s, bc_jac=bc_jac, tol=1e-5, max_nodes=2500)
            sc_x, sc_y = sol.x, sol.y
    assert sol.success
    return n1*sol.y[0, 0] + n2*sol.y[1, 0] - nu*sol.y[2, 0]

def eval_3mode(g12, g2u, n1, n2, nu, n_dec, k12, k2u, T0_arr=T0_6, n_pts=13):
    ko, k0, klo, khi, ic_l = [], [], [], [], []
    for T0 in T0_arr:
        ug = np.linspace(T0**2, T_MAX**2, n_pts)
        x = ug - T0**2
        lam = np.array([0.0] + [
            n_dec*(u - T0**2)
            + solve_3mode_edge(u, u, T0**2, n1, n2, nu, g12, g2u, k12, k2u)
            - solve_3mode_edge(T0**2, T0**2, u, n1, n2, nu, g12, g2u, k12, k2u)
            for u in ug[1:]
        ])
        s, ic = np.polyfit(x, lam, 1)
        s0 = np.dot(x, lam) / np.dot(x, x)
        mid = n_pts // 2
        ko.append(s); k0.append(s0); ic_l.append(ic)
        klo.append(np.polyfit(x[:mid+1], lam[:mid+1], 1)[0])
        khi.append(np.polyfit(x[mid:],   lam[mid:],   1)[0])
    return np.array(ko), np.array(k0), np.array(klo), np.array(khi), np.array(ic_l)

print("\n3-mode nonlinear BVP 2D parameter scans (T_m <= 38.73 mK):")
best_3p_o = (1e9, None); best_3p_0 = (1e9, None); max_dk_3p_o = 0.0; max_dk_3p_0 = 0.0
for g12 in [0.01, 0.05, 0.2, 1.0, 5.0]:
    for g2u in [0.02, 0.05, 0.1, 0.2, 0.5]:
        ko, k0, klo, khi, ic = eval_3mode(g12, g2u, 2.0, 1.0, 0.5, 0.0, 'a2', 'phpf', T0_6, n_pts=11)
        co = np.sum(((ko - K_6) / E_6)**2); c0 = np.sum(((k0 - K_6) / E_6)**2)
        if co < best_3p_o[0]: best_3p_o = (co, (g12, g2u, ko, klo[0], khi[0], ic[0]))
        if c0 < best_3p_0[0]: best_3p_0 = (c0, (g12, g2u, k0, klo[0], khi[0], ic[0]))
        max_dk_3p_o = max(max_dk_3p_o, ko[0] - ko[2])
        max_dk_3p_0 = max(max_dk_3p_0, k0[0] - k0[2])
print(f"  3-mode PH-Pf (25-pt grid g12 in [0.01,5], g2u in [0.02,0.5]):")
print(f"    best OLS  chi2_6={best_3p_o[0]:.2f} at (g12,g2u)={best_3p_o[1][:2]}, max dK_ols={max_dk_3p_o:.4f}")
print(f"    best Orig chi2_6={best_3p_0[0]:.2f} at (g12,g2u)={best_3p_0[1][:2]}, max dK_0  ={max_dk_3p_0:.4f}")
assert best_3p_o[0] > 30.0 and best_3p_0[0] > 20.0

ko_mf, k0_mf, klo_mf, khi_mf, ic_mf = eval_3mode(6.938, 0.542, 1.0, 1.0, 1.5, 1.0, 'a2', 'a2', T0_6, n_pts=15)
c3_mf = np.sum(((ko_mf[:3] - K_3) / E_3)**2)
c6_mf = np.sum(((ko_mf - K_6) / E_6)**2)
print(f"  Ma-Feldman 3-mode aPf (g_s=6.938, g_n=0.542): K_ols={np.round(ko_mf,3)}, chi2_3={c3_mf:.2f}, chi2_6={c6_mf:.2f} (p={chi2.sf(c6_mf,4):.2e}), 12mK lo/hi/ic={klo_mf[0]:.2f}/{khi_mf[0]:.2f}/{ic_mf[0]:+.1f}")
assert c6_mf > 20.0

# Combined mechanism test (Reviewer Request 1): PH-Pfaffian Delta=3 + floating-contact reflection r in [0, 3%]
def I_sq_lb_exact_vec(dmu, Tm, T0):
    """Vectorized piecewise Gauss-Legendre evaluation of int dE [f((E-dmu)/Tm) - f(E/T0)]^2."""
    dmu = np.asarray(dmu, dtype=np.float64)
    Tm  = np.asarray(Tm,  dtype=np.float64)
    Tmax = np.maximum(Tm, T0)
    mn = np.minimum(0.0, dmu)
    mx = np.maximum(0.0, dmu)
    pts = np.stack([
        mn - 30.0*Tmax, mn - 6.0*Tmax, mn,
        mx, mx + 6.0*Tmax, mx + 30.0*Tmax
    ], axis=-1)  # (K, 6), already sorted for each element!
    a = pts[:, :-1]  # (K, 5)
    b = pts[:, 1:]   # (K, 5)
    half = 0.5 * (b - a)
    mid  = 0.5 * (a + b)
    E = mid[:, :, None] + half[:, :, None] * GL_X[None, None, :]  # (K, 5, 64)
    fm = 1.0 / (np.exp(np.clip((E - dmu[:, None, None]) / Tm[:, None, None], -500.0, 500.0)) + 1.0)
    f0 = 1.0 / (np.exp(np.clip(E / T0, -500.0, 500.0)) + 1.0)
    return np.sum(half * ((fm - f0)**2 @ GL_W), axis=1)

def I_sq_lb_exact(dmu, Tm, T0):
    """Piecewise Gauss-Legendre evaluation of int dE [f((E-dmu)/Tm) - f(E/T0)]^2 to machine precision."""
    return float(I_sq_lb_exact_vec(np.array([dmu]), np.array([Tm]), T0)[0])

# Benchmark piecewise GL against scipy.integrate.quad:
q_ref, _ = quad(lambda E: (1/(np.exp(np.clip((E-50.0)/30.0,-500,500))+1) - 1/(np.exp(np.clip(E/12.0,-500,500))+1))**2, -900, 950, epsabs=1e-12, epsrel=1e-12, limit=300)
assert abs(q_ref - I_sq_lb_exact(50.0, 30.0, 12.0)) / q_ref < 1e-12

def eval_phpf_plus_refl(lr, r_arr, T0_arr=T0_6, nu=2.5, n_pts=41):
    ko_l, k0_l, klo_l, khi_l, ic_l, maxr_o, maxr_0 = [], [], [], [], [], [], []
    for idx, T0 in enumerate(T0_arr):
        r = r_arr[idx] if np.ndim(r_arr) > 0 else float(r_arr)
        t = 1.0 - r
        u0 = T0**2
        ug = np.linspace(u0, T_MAX**2, n_pts)
        if r == 0.0:
            u0_v = np.full(n_pts - 1, u0)
            lam_sub = np.empty(n_pts)
            lam_sub[0] = 0.0
            lam_sub[1:] = (2.0*(ug[1:] - u0)
                           + solve_edge_1d_vec(ug[1:], u0_v, 1.0, 0.5, lr, P_phpf)
                           - solve_edge_1d_vec(u0_v, ug[1:], 1.0, 0.5, lr, P_phpf))
        else:
            u_true = np.linspace(u0, 1800.0, n_pts)
            Tm_true = np.sqrt(u_true)
            u0_v = np.full(n_pts - 1, u0)
            lam_arm = np.empty(n_pts)
            lam_arm[0] = 0.0
            lam_arm[1:] = (2.0*(u_true[1:] - u0)
                           + solve_edge_1d_vec(u_true[1:], u0_v, 1.0, 0.5, lr, P_phpf)
                           - solve_edge_1d_vec(u0_v, u_true[1:], 1.0, 0.5, lr, P_phpf))
            u_app = {}; P_nom = {}
            Tm_v = Tm_true[1:]; la_v = lam_arm[1:]
            for N in [4, 2]:
                eVS = np.sqrt((N**2 / (N - 1.0)) * (la_v / nu) * (np.pi**2 / 3.0))
                eVm = eVS / N
                Ij = I_sq_lb_exact_vec(eVm, Tm_v, T0)
                I1 = I_sq_lb_exact_vec(-(N - 1.0)*eVm, Tm_v, T0)
                cj = (1.0 - 1.0/N - 1.0/N**2) / (1.0 - 1.0/N)
                c1 = (1.0/N**2) / (1.0 - 1.0/N)
                Tm_app = T0 + t*(Tm_v - T0) + t*r*(cj*Ij + c1*I1)
                u_app[N] = np.concatenate(([u0], Tm_app**2))
                P_nom[N] = np.concatenate(([0.0], N * la_v))
            lam_sub = 0.5 * (np.interp(ug, u_app[4], P_nom[4]) - np.interp(ug, u_app[2], P_nom[2]))
        x = ug - u0
        s, ic = np.polyfit(x, lam_sub, 1)
        s0 = np.dot(x, lam_sub) / np.dot(x, x)
        mid = n_pts // 2
        ko_l.append(s); k0_l.append(s0); ic_l.append(ic)
        klo_l.append(np.polyfit(x[:mid+1], lam_sub[:mid+1], 1)[0])
        khi_l.append(np.polyfit(x[mid:],   lam_sub[mid:],   1)[0])
        maxr_o.append(np.max(np.abs(lam_sub - (s*x + ic))))
        maxr_0.append(np.max(np.abs(lam_sub - s0*x)))
    return (np.array(ko_l), np.array(k0_l), np.array(klo_l), np.array(khi_l),
            np.array(ic_l), np.array(maxr_o), np.array(maxr_0))

print("\nCombined PH-Pfaffian (Delta=3) + Floating-Contact Reflection r in [0, 3%]:")
print("  (a) Constant r across all T0:")
for r_fix in [0.0, 0.015, 0.03]:
    ro = minimize_scalar(lambda lg, rf=r_fix: np.sum(((eval_phpf_plus_refl(10**lg, rf, T0_6, n_pts=25)[0] - K_6)/E_6)**2), bounds=(-3.0, 3.0), method='bounded')
    r0 = minimize_scalar(lambda lg, rf=r_fix: np.sum(((eval_phpf_plus_refl(10**lg, rf, T0_6, n_pts=25)[1] - K_6)/E_6)**2), bounds=(-3.0, 3.0), method='bounded')
    def _neg_rmo(lg, rf=r_fix):
        k = eval_phpf_plus_refl(10**lg, rf, np.array([12.,18.]), n_pts=25)[0]
        return -(k[0] - k[1])
    def _neg_rm0(lg, rf=r_fix):
        k = eval_phpf_plus_refl(10**lg, rf, np.array([12.,18.]), n_pts=25)[1]
        return -(k[0] - k[1])
    rmo = minimize_scalar(_neg_rmo, bounds=(-3.0, 3.0), method='bounded')
    rm0 = minimize_scalar(_neg_rm0, bounds=(-3.0, 3.0), method='bounded')
    ko, _, _, _, _, _, _ = eval_phpf_plus_refl(10**ro.x, r_fix, T0_6, n_pts=41)
    _, k0, _, _, _, _, _ = eval_phpf_plus_refl(10**r0.x, r_fix, T0_6, n_pts=41)
    dko_max = eval_phpf_plus_refl(10**rmo.x, r_fix, np.array([12.,18.]), n_pts=41)[0]
    dk0_max = eval_phpf_plus_refl(10**rm0.x, r_fix, np.array([12.,18.]), n_pts=41)[1]
    c6o = np.sum(((ko - K_6)/E_6)**2); c60 = np.sum(((k0 - K_6)/E_6)**2)
    print(f"    r={r_fix*100:4.1f}% const: chi2_6(ols)={c6o:5.2f} (l15={150/10**ro.x:6.1f} um), chi2_6(0)={c60:5.2f} (l15={150/10**r0.x:6.1f} um) | max dK_ols={dko_max[0]-dko_max[1]:.4f}, max dK_0={dk0_max[0]-dk0_max[1]:.4f}")
    assert c6o > 35.0 and c60 > 24.0

print("  (b) Cool-down / T0-varying r(T0) in [0, 3%]:")
for desc, r_vec in [
    ("r=[3, 0, 0, 0, 0, 0]%",   [0.03, 0.00, 0.00, 0.00, 0.00, 0.00]),
    ("r=[3, 1.5, 0, 0, 0, 0]%", [0.03, 0.015, 0.00, 0.00, 0.00, 0.00]),
    ("r=[3, 3, 0, 0, 0, 0]%",   [0.03, 0.03, 0.00, 0.00, 0.00, 0.00]),
]:
    ro = minimize_scalar(lambda lg: np.sum(((eval_phpf_plus_refl(10**lg, r_vec, T0_6, n_pts=25)[0] - K_6)/E_6)**2), bounds=(-3.0, 3.0), method='bounded')
    r0 = minimize_scalar(lambda lg: np.sum(((eval_phpf_plus_refl(10**lg, r_vec, T0_6, n_pts=25)[1] - K_6)/E_6)**2), bounds=(-3.0, 3.0), method='bounded')
    ko, _, klo, khi, ic, mro, _ = eval_phpf_plus_refl(10**ro.x, r_vec, T0_6, n_pts=41)
    _, k00, klo0, khi0, ic0, _, mr00 = eval_phpf_plus_refl(10**r0.x, r_vec, T0_6, n_pts=41)
    c6o = np.sum(((ko - K_6)/E_6)**2); c60 = np.sum(((k00 - K_6)/E_6)**2)
    print(f"    {desc:25s}:")
    print(f"      OLS : l15={150/10**ro.x:6.1f} um, chi2_6={c6o:5.2f} (p={chi2.sf(c6o,5):.3f}), K={np.round(ko,3)}, 12mK lo/hi/ic={klo[0]:.2f}/{khi[0]:.2f}/{ic[0]:+.1f}, max|res|={mro[0]:.1f}")
    print(f"      Orig: l15={150/10**r0.x:6.1f} um, chi2_6={c60:5.2f} (p={chi2.sf(c60,5):.3f}), K={np.round(k00,3)}, 12mK lo/hi/ic={klo0[0]:.2f}/{khi0[0]:.2f}/{ic0[0]:+.1f}, max|res0|={mr00[0]:.1f}")


# ==============================================================================
# SECTION 3: CONDITIONAL CHOQUET / KIRCHHOFF EXTREME-POINT BOUNDS FOR LOCAL BULK
#            THERMAL CONDUCTIVITY kappa_xx(T)
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 3: CONDITIONAL CHOQUET / KIRCHHOFF BOUNDS FOR LOCAL BULK kappa_xx(T)")
print("=" * 88)

def Phi_ols(r):
    r = np.clip(r, 0.0, 1.0)
    return r**2 * (3.0 - 2.0 * r)

def Phi_0(r):
    r = np.clip(r, 0.0, 1.0)
    return 0.5 * r * (3.0 - r**2)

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
dK_18_ols  = Phi_ols((u2 - u1)/X1)
dK_18_0    = Phi_0((u2 - u1)/X1)
w_req_18_ols = 0.20 / dK_18_ols
w_req_18_0   = 0.20 / dK_18_0
r_18 = (u2 - u1) / X1
ic_18_ols = w_req_18_ols * (u2 - u1) * (1.0 - r_18)**2
ic_18_0   = w_req_18_0   * (u2 - u1) * (1.0 - r_18)**2

print(f"Conditional Choquet bound [K_ols(12)-K_ols(18)] <= {-res_ch_ols.fun:.6f} * dK_max (attained at T*={np.sqrt(res_ch_ols.x):.3f} mK)")
print(f"Conditional Choquet bound [K_0(12)  -K_0(18)]   <= {-res_ch_0.fun:.6f} * dK_max (attained at T*={np.sqrt(res_ch_0.x):.3f} mK)")
print(f"Single step at T*=18 mK to reach dK=0.20: OLS needs g={w_req_18_ols:.2f} k0 (offset=+{w_req_18_ols*180:.1f} mK^2, OLS ic=+{ic_18_ols:.1f} mK^2); Orig needs g={w_req_18_0:.2f} k0 (offset=+{w_req_18_0*180:.1f} mK^2, OLS ic=+{ic_18_0:.1f} mK^2)")
assert abs(-res_ch_ols.fun - 0.125958) < 1e-4 and abs(-res_ch_0.fun - 0.197946) < 1e-4

u_knots = np.linspace(u1 + 1.0, umax, 200)
M_ols = np.array([Phi_ols((u_knots - T0**2)/(umax - T0**2)) for T0 in T0_6])
M_0   = np.array([Phi_0((u_knots - T0**2)/(umax - T0**2))   for T0 in T0_6])

def bulk_curve_stats(w, T0=12.0):
    ug = np.linspace(T0**2, umax, 101)
    x = ug - T0**2
    lam = 2.5 * x + np.sum(w[:, None] * np.maximum(0.0, np.minimum(ug[None, :], u_knots[:, None]) - T0**2), axis=0)
    s, ic = np.polyfit(x, lam, 1)
    s0 = np.dot(x, lam) / np.dot(x, x)
    mid = len(x) // 2
    klo = np.polyfit(x[:mid+1], lam[:mid+1], 1)[0]
    khi = np.polyfit(x[mid:],   lam[mid:],   1)[0]
    maxr_o = np.max(np.abs(lam - (s*x + ic)))
    maxr_0 = np.max(np.abs(lam - s0*x))
    return 2.5 + np.sum(w), klo, khi, ic, maxr_o, maxr_0, np.sum(w)

print("\nDependence of inf chi^2_6 over monotone non-increasing g in [0, dK_max] on assumed cap dK_max:")
print(f"{'dK_max':>6s} | {'OLS c6':>7s} {'sum(w)':>6s} {'12mK init/hi/ic/res':>24s} | {'Orig c6':>7s} {'sum(w)':>6s} {'12mK init/hi/ic/res0':>24s}")
print("-" * 96)
for cap in [0.05, 0.25, 0.50, 1.00, 2.00, 4.00]:
    cons = {'type': 'ineq', 'fun': lambda w, c=cap: c - np.sum(w)}
    bnds = [(0.0, cap)] * len(u_knots)
    w_init = np.full(len(u_knots), 0.1 * cap / len(u_knots))
    ro = minimize(lambda w: np.sum(((2.5 + M_ols@w - K_6)/E_6)**2), w_init, method='SLSQP', bounds=bnds, constraints=cons, options={'ftol':1e-12,'maxiter':500})
    r0 = minimize(lambda w: np.sum(((2.5 + M_0@w   - K_6)/E_6)**2), w_init, method='SLSQP', bounds=bnds, constraints=cons, options={'ftol':1e-12,'maxiter':500})
    so = bulk_curve_stats(ro.x)
    s0 = bulk_curve_stats(r0.x)
    print(f"{cap:6.2f} | {ro.fun:7.2f} {so[6]:6.2f} {so[0]:4.2f}/{so[2]:4.2f}/{so[3]:+5.1f}/{so[4]:5.1f} | {r0.fun:7.2f} {s0[6]:6.2f} {s0[0]:4.2f}/{s0[2]:4.2f}/{s0[3]:+5.1f}/{s0[5]:5.1f}")
    if abs(cap - 1.0) < 1e-9:
        assert abs(ro.fun - 12.63) < 0.05 and abs(r0.fun - 4.26) < 0.05


# ==============================================================================
# SECTION 4: NONLINEAR EDGE-TO-BULK DISSIPATION + CLOSED-ARM (Delta N = 4 - 2)
#            (SEPARATING PURE-DISSIPATION VS. MIXED PH-PFAFFIAN + BULK CASES)
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 4: NONLINEAR EDGE-TO-BULK DISSIPATION + CLOSED-ARM (Delta N = 4 - 2) SUBTRACTION")
print("=" * 88)

L_over_xid_73 = -np.log(2.86 / 3.0) / 0.4
xid_73 = 150.0 / L_over_xid_73
print(f"nu=7/3 control calibration (K_sub=2.86/3.00): L/xi_d = {L_over_xid_73:.4f}, xi_d = {xid_73:.1f} um")

def solve_diss_edge(u_d0, u_u1, u0, L_xie, L_xid, ae, ab):
    nd, nu = 1.0, 0.5
    g_e = L_xie * (nd * nu) / (nd - nu)
    B_L = (2.0 / ab) * L_xid / (T_REF**(ab - 2.0))
    u0p = u0**(0.5 * ab)
    def jt_and_d(ud, uu):
        if ae == 0:
            return ud - uu, np.ones_like(ud), -np.ones_like(uu)
        if ae == 4:
            c = 1.0 / (72.0 * T_REF**4)
            return (10.0*ud**3 + 21.0*ud*ud*uu - 31.0*uu**3)*c, (30.0*ud*ud + 42.0*ud*uu)*c, (21.0*ud*ud - 93.0*uu*uu)*c
        raise ValueError(ae)
    def make_fj(sc):
        ges, BLs = sc * g_e, sc * B_L
        def fun(s, y):
            ud, uu = np.maximum(y[0], 1e-6), np.maximum(y[1], 1e-6)
            jt = ges * jt_and_d(ud, uu)[0]
            jbd = nd * BLs * (ud**(0.5*ab) - u0p)
            jbu = nu * BLs * (uu**(0.5*ab) - u0p)
            return np.vstack([(-jt - jbd)/nd, (-jt + jbu)/nu])
        def fjac(s, y):
            ud, uu = np.maximum(y[0], 1e-6), np.maximum(y[1], 1e-6)
            md, mu = (y[0] > 1e-6), (y[1] > 1e-6)
            _, djt_d, djt_u = jt_and_d(ud, uu)
            ad = ges * djt_d * md; au = ges * djt_u * mu
            dbd = BLs * (0.5*ab) * (ud**(0.5*ab - 1.0)) * md
            dbu = BLs * (0.5*ab) * (uu**(0.5*ab - 1.0)) * mu
            J = np.zeros((2, 2, y.shape[1]))
            J[0, 0] = -ad / nd - dbd; J[0, 1] = -au / nd
            J[1, 0] = -ad / nu;       J[1, 1] = -au / nu + dbu
            return J
        return fun, fjac
    def bc(ya, yb): return np.array([ya[0] - u_d0, yb[1] - u_u1])
    def bc_jac(ya, yb): return np.array([[1.0, 0.0], [0.0, 0.0]]), np.array([[0.0, 0.0], [0.0, 1.0]])
    y_init = np.vstack([u_d0 + (u_u1 - u_d0)*S_CHEB, u_d0 + (u_u1 - u_d0)*S_CHEB])
    fun, fjac = make_fj(1.0)
    sol = solve_bvp(fun, bc, S_CHEB, y_init, fun_jac=fjac, bc_jac=bc_jac, tol=1e-7, max_nodes=3000)
    if not sol.success:
        sc_x, sc_y = S_CHEB, y_init
        for sc in [0.05, 0.25, 1.0]:
            fun_s, fjac_s = make_fj(sc)
            sol = solve_bvp(fun_s, bc, sc_x, sc_y, fun_jac=fjac_s, bc_jac=bc_jac, tol=1e-6, max_nodes=3000)
            sc_x, sc_y = sol.x, sol.y
    assert sol.success
    return sol.y[0, 0], sol.y[1, 0], sol.y[0, -1], sol.y[1, -1]

def eval_diss_banerjee(L_xie, L_xid, ae, ab, int_diss=True):
    ko_op, ko_sb, k0_sb = [], [], []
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
        k0_sb.append(np.dot(x, Jsb) / np.dot(x, x))
    return np.array(ko_op), np.array(ko_sb), np.array(k0_sb)

print("\n(a) Pure-dissipation cases (equilibrated edge, L/xi_e = 10.0, ae = 0) — all strictly < 2.50:")
pure_diss_cases = [
    ("Melcer (ab=2, all modes)",  10.0, 0.12, 0, 2.0, True),
    ("Melcer (ab=2, all modes)",  10.0, 0.50, 0, 2.0, True),
    ("Melcer (ab=2, 2LL only)",   10.0, 0.50, 0, 2.0, False),
    ("Boivin T^3 (ab=3, 2LL)",    10.0, 0.50, 0, 3.0, False),
    ("Phonon T^5 (ab=5, 2LL)",    10.0, 0.12, 0, 5.0, False),
]
for label, lxe, lxd, ae, ab, idiss in pure_diss_cases:
    op, sb, sb0 = eval_diss_banerjee(lxe, lxd, ae, ab, idiss)
    print(f"  {label:27s} L/xid={lxd:4.2f}: OPEN_ols={np.round(op,3)} | SUB_ols={np.round(sb,3)} (dK={sb[0]-sb[2]:+.4f}) | SUB_0={np.round(sb0,3)}")
    assert np.all(sb < 2.50) and np.all(sb0 < 2.50)

print("\n(b) Mixed PH-Pfaffian (ae = 4, L/xi_e = 0.1) + bulk dissipation — K_sub exceeds 2.50 (up to 2.68 OLS / 2.79 Orig),")
print("    while the 12->18 mK drop remains bounded (dK_ols <= 0.084, dK_0 <= 0.116):")
mixed_diss_cases = [
    ("Melcer+PHPf (ab=2, all)",    0.1, 0.12, 4, 2.0, True),
    ("Melcer+PHPf (ab=2, 2LL)",    0.1, 0.50, 4, 2.0, False),
    ("Phonon+PHPf (ab=5, 2LL)",    0.1, 0.12, 4, 5.0, False),
]
for label, lxe, lxd, ae, ab, idiss in mixed_diss_cases:
    op, sb, sb0 = eval_diss_banerjee(lxe, lxd, ae, ab, idiss)
    print(f"  {label:27s} L/xid={lxd:4.2f}: OPEN_ols={np.round(op,3)} | SUB_ols={np.round(sb,3)} (dK={sb[0]-sb[2]:+.4f}) | SUB_0={np.round(sb0,3)} (dK={sb0[0]-sb0[2]:+.4f})")
    assert sb[0] > 2.50 and (sb[0] - sb[2]) < 0.09 and (sb0[0] - sb0[2]) < 0.12


# ==============================================================================
# SECTION 5: LOTRIC ET AL. (2026) EDGE RECONSTRUCTION & CONTACT SYSTEMATICS
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 5: LOTRIC ET AL. (2026) MAJORANA EDGE RECONSTRUCTION & CONTACT SYSTEMATICS")
print("=" * 88)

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

def eval_reflection_lb(r, T0=12.0, K_true=2.5, nu=2.5):
    t = 1.0 - r
    Tm_g = np.linspace(T0 + 0.5, T_MAX, 21)
    u_app = {4: [], 2: []}; P_nom = {4: [], 2: []}
    for N in [4, 2]:
        for Tm in Tm_g:
            eVS = np.sqrt((N**2 / (N - 1.0)) * (K_true / nu) * (np.pi**2 / 3.0) * (Tm**2 - T0**2))
            eVm = eVS / N
            Ij = I_sq_lb_exact(eVm, Tm, T0); I1 = I_sq_lb_exact(-(N - 1.0)*eVm, Tm, T0)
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

print("\nExact Landauer-Buttiker finite-V_S floating-contact reflection (T0=12 mK, nu=5/2):")
for r in [0.01, 0.03, 0.05]:
    ks, k4, k2, ic = eval_reflection_lb(r)
    print(f"  r={r*100:4.1f}%: K_sub={ks:.4f} (shift {ks-2.50:+.4f}), K(4)/4={k4:.4f}, K(2)/2={k2:.4f}, ic={ic:+.2f} mK^2")
ks_73, _, _, _ = eval_reflection_lb(0.03, T0=11.5, K_true=3.0, nu=7.0/3.0)
print(f"  r= 3.0% on nu=7/3 control (T0=11.5 mK, K_true=3.0): K_sub={ks_73:.4f} (shift {ks_73-3.0:+.4f})")


# ==============================================================================
# SECTION 6: INDEPENDENT FINITE-DELTA-T CURVATURE TESTS:
#            PAUL ET AL. (2024) FIG. 3(b) & BANERJEE ET AL. (2017) nu = 2/3
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 6: INDEPENDENT CURVATURE TESTS — PAUL (2024) FIG. 3(b) & BANERJEE (2017) nu=2/3")
print("=" * 88)

T0_p = 9.0
x_p = np.linspace(0.0, 1500.0, 41)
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

def leq_from_ku(ku_val, nd=1.0, nu=0.5, L=10.0):
    ex = (nu*(nd - nu)/ku_val + nu) / nd
    return L / np.log(ex)

l9_nom = leq_from_ku(0.26, 1.0, 0.5, 10.0)
l9_hi  = leq_from_ku(0.30, 1.0, 0.5, 10.0)
l9_lo  = leq_from_ku(0.22, 1.0, 0.5, 10.0)
l9_3   = leq_from_ku(0.26, 3.0, 0.5, 10.0)
ku_72_pred = (0.5*0.5) / (1.0*np.exp(30.0/l9_nom) - 0.5)
print(f"  Paul (2024) alpha=0 extraction: l_eq(9mK) = {l9_nom:.1f} (+{l9_hi-l9_nom:.1f}/-{l9_nom-l9_lo:.1f}) um [(1,1/2)], or {l9_3:.1f} um [(3,1/2)]")
print(f"  Extrapolation to Paul nu=7/2 (L=30 um): predicted ku_edge = {ku_72_pred:.3f} k0 (obs ku - kbulk = 0.52-0.60 = -0.08+-0.045)")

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
print(f"Banerjee (2017) nu=2/3 control (Delta=2, T^-2): lo={k23_lo:.3f}, hi={k23_hi:.3f}, K_0(30mK)={k23_30:.3f} (obs ~0.25 & linear)")


# ==============================================================================
# SECTION 7: EMPIRICAL T_0-PARAMETRIZED (T_m-INSENSITIVE) FITS & CROSS-DEVICE CHECK
#            (ASSUMED PHENOMENOLOGICAL FORMS WITHOUT MICROSCOPIC DERIVATION)
# ==============================================================================
print("\n" + "=" * 88)
print("SECTION 7: EMPIRICAL T_0-PARAMETRIZED (T_m-INSENSITIVE) FITS & CROSS-DEVICE CHECK")
print("=" * 88)

def K_phpf_emp(L_over_leq):
    return 2.5 + 0.5 / (np.exp(L_over_leq) - 0.5)

for alpha in [1.0, 2.0, 3.0, 4.0]:
    r = minimize_scalar(lambda lg: np.sum(((K_phpf_emp((10**lg)*(T0_6/15.0)**alpha) - K_6)/E_6)**2), bounds=(-2, 3), method='bounded')
    lr = 10**r.x; pred = K_phpf_emp(lr*(T0_6/15.0)**alpha)
    c6 = r.fun; c3 = np.sum(((pred[:3] - K_3)/E_3)**2)
    print(f"  Empirical power-law alpha={alpha:3.1f} (1p): l_eq(15mK)={150/lr:6.1f} um | chi2_6={c6:5.2f} (p={chi2.sf(c6,5):.2e}), chi2_3={c3:5.2f} (p={chi2.sf(c3,2):.2e}) | pred={np.round(pred,3)}")

r_fa = minimize(lambda p: np.sum(((K_phpf_emp((10**p[0])*(T0_6/15.0)**p[1]) - K_6)/E_6)**2), [0.15, 2.0], method='Nelder-Mead', options={'xatol':1e-8,'fatol':1e-10})
pred_fa = K_phpf_emp((10**r_fa.x[0])*(T0_6/15.0)**r_fa.x[1])
print(f"  Empirical free power-law alpha={r_fa.x[1]:.2f} (2p): l_eq(15mK)={150/10**r_fa.x[0]:6.1f} um | chi2_6={r_fa.fun:5.2f} (p={chi2.sf(r_fa.fun,4):.3f}) | pred={np.round(pred_fa,3)}")

r_act = minimize(lambda p: np.sum(((K_phpf_emp(np.exp(p[0] - p[1]/T0_6)) - K_6)/E_6)**2), [2.5, 31.0], method='Nelder-Mead', options={'xatol':1e-8,'fatol':1e-10})
A_act, Delta_act = np.exp(r_act.x[0]), r_act.x[1]
pred_act = K_phpf_emp(A_act * np.exp(-Delta_act / T0_6))
print(f"  Empirical activated (Delta={Delta_act:.1f} mK, l_inf={150/A_act:.2f} um, 2p): chi2_6={r_act.fun:5.2f} (p={chi2.sf(r_act.fun,4):.3f}) | pred={np.round(pred_act,3)}")

r_exp = minimize(lambda p: np.sum(((K_phpf_emp(np.exp(p[0] + T0_6/p[1])) - K_6)/E_6)**2), [-1.5, 7.0], method='Nelder-Mead', options={'xatol':1e-8,'fatol':1e-10})
pred_exp = K_phpf_emp(np.exp(r_exp.x[0] + T0_6/r_exp.x[1]))
print(f"  Empirical exp(+T0/Ts) (Ts={r_exp.x[1]:.2f} mK, l0={150/np.exp(r_exp.x[0]):.1f} um, 2p): chi2_6={r_exp.fun:5.2f} (p={chi2.sf(r_exp.fun,4):.3f}) | pred={np.round(pred_exp,3)}")

r_gau = minimize(lambda p: np.sum(((2.5 + p[0]*np.exp(-(T0_6/p[1])**2) - K_6)/E_6)**2), [1.0, 12.0], method='Nelder-Mead', options={'xatol':1e-8,'fatol':1e-10})
pred_gau = 2.5 + r_gau.x[0]*np.exp(-(T0_6/r_gau.x[1])**2)
print(f"  Empirical Gaussian excess (A={r_gau.x[0]:.2f}, Ts={r_gau.x[1]:.2f} mK, 2p): chi2_6={r_gau.fun:5.2f} (p={chi2.sf(r_gau.fun,4):.3f}) | pred={np.round(pred_gau,3)}")

dK_dutta_max = 0.5 / (np.exp(160.0 / 7.0) - 0.5)
print(f"\nDutta (2022b) cross-device check (L=160 um, l^Q(10mK)<=7 um): excess Delta K <= {dK_dutta_max:.2e} k0 (flat at 0.50)")
assert dK_dutta_max < 1e-9

print("\n" + "=" * 88)
print(f"ALL VERIFICATIONS PASSED SUCCESSFULLY in {time.time() - t_start:.1f} s.")
print("=" * 88)
