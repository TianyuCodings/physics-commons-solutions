#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons PC-000498 (PC-498):
"Operator-Certified Eliashberg Ceilings, Bimodal Stability Transitions,
and Sub-Megabar Necessary Conditions for Near-Room-Temperature Hydride Superconductivity"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no numba).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import csv
import hashlib
import time
from pathlib import Path

import numpy as np
from scipy.linalg import eigh
from scipy.optimize import brentq, linprog, minimize, minimize_scalar

t_start = time.perf_counter()

# ==============================================================================
# 0. EXACT SI / CODATA 2018 PHYSICAL CONSTANTS
# ==============================================================================
HBAR = 1.054571817e-34      # J s
KB   = 1.380649e-23         # J K^-1
EV   = 1.602176634e-19      # J eV^-1
AMU  = 1.66053906660e-27    # kg
M_H  = 1.00784 * AMU        # kg (standard atomic weight of H)
ANG  = 1.0e-10              # m
PHI_0 = 2.067833848e-15     # Wb = T m^2
GAMMA_B_MHZ_G = 2.802       # MHz G^-1 (NV-center electron gyromagnetic ratio)

# Conversion: sqrt(I_2) [K] corresponding to Hopfield parameter eta_H = 1 eV / A^2
W_1EV_A2_K = (HBAR / KB) * np.sqrt((EV / ANG**2) / M_H)  # 747.3564 K
K_TO_MEV   = (KB / EV) * 1.0e3                           # 0.08617333 meV / K

def sqrtI2_K_to_etaH(sqrtI2_K):
    return (sqrtI2_K / W_1EV_A2_K) ** 2

print("=" * 86)
print("PC-000498 VERIFICATION SUITE")
print("=" * 86)
print(f"Physical scale: eta_H = 1 eV/A^2 <-> sqrt(I_2) = {W_1EV_A2_K:.4f} K = {W_1EV_A2_K * K_TO_MEV:.4f} meV")
assert abs(W_1EV_A2_K - 747.3564) < 0.001

# ==============================================================================
# 1. LEMMA 1: EXACT LEE-RAINER SPECIFIC-HEAT KERNEL g(x) & ANALYTICAL IDENTITIES
# ==============================================================================
print("\n[SECTION 1] Lemma 1: Lee-Rainer Kernel g(x) Exact Series, Monotonicity & Negative Lobe")

def g_exact(x, N=500):
    """Exact Matsubara-sum evaluation of g(x) = 6x^2 - 12x^4 sum_{n>=1} n(3n^2-x^2)/(n^2+x^2)^3
    with asymptotic Euler-Maclaurin tail."""
    x = np.asarray(x, dtype=float)
    shp = x.shape
    xf = x.ravel()
    u = xf * xf
    n = np.arange(1, N + 1, dtype=float)[:, None]
    n2 = n * n
    s = np.sum(n * (3.0 * n2 - u[None, :]) / (n2 + u[None, :]) ** 3, axis=0)
    M2 = (N + 0.5) ** 2
    V = M2 + u
    tail = 1.5 / V - u / (V * V)
    return (6.0 * u - 12.0 * (u * u) * (s + tail)).reshape(shp)

def g_polygamma_direct(x, M=200):
    """Exact complex evaluation of g(x) = 6x^2 + 12x^3 Im psi'(ix) + 6x^4 Re psi''(ix)
    using exact shift recurrence + Stirling expansion at z = M + ix (accurate to < 1e-14)."""
    z = 1j * x
    k = np.arange(0, M, dtype=float)
    zm = z + M
    psi1 = np.sum(1.0 / (z + k) ** 2) + (1.0 / zm + 0.5 / zm**2 + 1.0 / (6.0 * zm**3) - 1.0 / (30.0 * zm**5))
    psi2 = -2.0 * np.sum(1.0 / (z + k) ** 3) + (-1.0 / zm**2 - 1.0 / zm**3 - 0.5 / zm**4 + 1.0 / (6.0 * zm**6))
    return float(6.0 * x * x + 12.0 * (x ** 3) * np.imag(psi1) + 6.0 * (x ** 4) * np.real(psi2))

max_id_err = max(abs(g_exact(xv, N=2000) - g_polygamma_direct(xv))
                 for xv in [0.05, 0.2, 0.327321, 0.519989, 1.0, 1.26848, 2.5, 5.0])
print(f"  Algebraic identity max |g_series - g_polygamma| over x in [0.05, 5.0]: {max_id_err:.2e}")
assert max_id_err < 1e-9

res_max = minimize_scalar(lambda x: -g_exact(x, N=800), bounds=(0.2, 0.45),
                          method="bounded", options={"xatol": 1e-13})
res_min = minimize_scalar(lambda x: g_exact(x, N=800), bounds=(0.8, 1.8),
                          method="bounded", options={"xatol": 1e-13})
X_MAX, G_MAX = float(res_max.x), float(-res_max.fun)
X_MIN, G_MIN = float(res_min.x), float(res_min.fun)
X_ZERO = float(brentq(lambda x: g_exact(x, N=800), 0.4, 0.7, xtol=1e-13))
X_MONO = float(np.sqrt(4.0 - np.sqrt(13.0)))
LAM_STAR_E = 1.0 / G_MAX

print(f"  x_max = {X_MAX:.8f}, g_max = {G_MAX:.8f}, lam_*^E = 1/g_max = {LAM_STAR_E:.8f}")
print(f"  x_0 (sign change) = {X_ZERO:.8f}, x_mono = sqrt(4-sqrt(13)) = {X_MONO:.8f}")
print(f"  x_min = {X_MIN:.8f}, g_min = {G_MIN:.8f}, |g_min|/g_max = {-G_MIN / G_MAX:.6f}, x_min/x_max = {X_MIN / X_MAX:.6f}")

a_test = np.linspace(1e-4, 1.0, 2000)
min_lem1_margin = float(np.min(g_exact(a_test * X_MAX, N=800) - (a_test ** 2) * G_MAX))
g_large_x = float(g_exact(100.0, N=1500))
print(f"  Lemma 1 min_{'{a in (0,1]}'} [g(a*x_max) - a^2*g_max] = {min_lem1_margin:.2e}; g(100) = {g_large_x:.6f} -> -1")
assert abs(X_MAX - 0.32732148) < 1e-6
assert abs(G_MAX - 0.27089315) < 1e-6
assert abs(LAM_STAR_E - 3.69149237) < 1e-5
assert abs(X_ZERO - 0.51998894) < 1e-6
assert abs(X_MIN - 1.26848061) < 1e-6
assert abs(G_MIN - (-1.48481215)) < 1e-6
assert min_lem1_margin >= -1e-12
assert abs(g_large_x + 1.0) < 1e-3

# ==============================================================================
# 2. EXACT LINEARIZED MATSUBARA ELIASHBERG OPERATOR & WEYL-LP DUAL CERTIFIER
# ==============================================================================
N_PH_STD = 80  # Converged Matsubara rank (verified against N_ph=120 below)

_IDX_CACHE = {}
def _get_indices(N_ph):
    if N_ph not in _IDX_CACHE:
        n = np.arange(N_ph)
        idx_diff = np.abs(n[:, None] - n[None, :])
        idx_sum = n[:, None] + n[None, :] + 1
        ks = np.arange(0, 2 * N_ph + 1, dtype=float)
        inv_k2 = np.zeros(2 * N_ph + 1)
        inv_k2[1:] = 1.0 / (np.arange(1, 2 * N_ph + 1, dtype=float) ** 2)
        cs2 = np.concatenate([[0.0], np.cumsum(inv_k2[1:N_ph])])
        M2 = inv_k2[idx_diff] + inv_k2[idx_sum] - np.diag(2.0 * cs2)
        _IDX_CACHE[N_ph] = (n, idx_diff, idx_sum, ks, M2)
    return _IDX_CACHE[N_ph]

def build_B0(T, mu_star, wc, N_ph=N_PH_STD):
    n = np.arange(N_ph, dtype=float)
    mask = np.clip((wc - 2.0 * n * np.pi * T) / (2.0 * np.pi * T), 0.0, 1.0)
    return np.diag(2.0 * n + 1.0) + 2.0 * mu_star * np.outer(mask, mask)

def compute_rho_E_and_cinf(T, w_grid, mu_star, wc, N_ph=N_PH_STD):
    """Exact modewise Eliashberg operator norm rho_E(w) = lam_max(B0^{-1/2} M(w) B0^{-1/2})
    and exact w -> 0+ asymptotic coefficient c_inf such that rho_E(w) ~ (c_inf / T)^2 w^2."""
    n, idx_diff, idx_sum, ks, M2 = _get_indices(N_ph)
    B0 = build_B0(T, mu_star, wc, N_ph)
    evals_B, evecs_B = eigh(B0)
    B_inv_sqrt = (evecs_B / np.sqrt(evals_B)) @ evecs_B.T
    nu2 = (2.0 * np.pi * T * ks) ** 2
    rho_E = np.empty(len(w_grid), dtype=float)
    for j, w in enumerate(w_grid):
        w2 = w * w
        lb = w2 / (w2 + nu2)
        cs = np.concatenate([[0.0], np.cumsum(lb[1:N_ph])])
        L_mat = lb[idx_diff] + lb[idx_sum] - np.diag(lb[0] + 2.0 * cs)
        H = B_inv_sqrt @ L_mat @ B_inv_sqrt
        rho_E[j] = eigh(H, eigvals_only=True, subset_by_index=[N_ph - 1, N_ph - 1])[0]
    H2 = B_inv_sqrt @ M2 @ B_inv_sqrt
    c_inf = np.sqrt(eigh(H2, eigvals_only=True, subset_by_index=[N_ph - 1, N_ph - 1])[0]) / (2.0 * np.pi)
    return rho_E, c_inf

def exact_eliashberg_rho(T, w_grid, lam, mu_star, wc, N_ph=N_PH_STD):
    n, idx_diff, idx_sum, ks, _ = _get_indices(N_ph)
    B0 = build_B0(T, mu_star, wc, N_ph)
    nu2 = (2.0 * np.pi * T * ks) ** 2
    w2 = np.asarray(w_grid, dtype=float)[:, None] ** 2
    lb = np.asarray(lam, dtype=float) @ (w2 / (w2 + nu2[None, :]))
    cs = np.concatenate([[0.0], np.cumsum(lb[1:N_ph])])
    L_mat = lb[idx_diff] + lb[idx_sum] - np.diag(lb[0] + 2.0 * cs)
    return eigh(L_mat, B0, eigvals_only=True, subset_by_index=[N_ph - 1, N_ph - 1])[0]

def solve_einstein_Tc(lam, mu_star, wc, w_E=1.0, N_ph=N_PH_STD):
    def f(T):
        return exact_eliashberg_rho(T, [w_E], [lam], mu_star, wc, N_ph) - 1.0
    lo = 0.002 * w_E
    if f(lo) < 0.0:
        return 0.0
    hi = 0.6 * w_E * np.sqrt(max(lam, 1.0))
    while f(hi) > 0.0:
        hi *= 2.0
    return float(brentq(f, lo, hi, rtol=1e-7))

def true_xi(w_grid, lam):
    w_arr = np.asarray(w_grid, dtype=float)
    l_arr = np.asarray(lam, dtype=float)
    nz = np.where(l_arr > 1e-12)[0]
    ws, ls = w_arr[nz], l_arr[nz]
    taus = np.geomspace(np.min(ws) * 0.05, np.max(ws) * 15.0, 450)
    return float(np.max(g_exact(ws[None, :] / taus[:, None], N=300) @ ls))

# Matsubara rank convergence verification: N_ph = 80 vs N_ph = 120
_r80, _c80 = compute_rho_E_and_cinf(0.12, np.geomspace(0.05, 3.0, 20), 0.13, 10.0, N_ph=80)
_r120, _c120 = compute_rho_E_and_cinf(0.12, np.geomspace(0.05, 3.0, 20), 0.13, 10.0, N_ph=120)
_nph_err = float(np.max(np.abs(_r80 - _r120) / _r120))
print(f"  Matsubara rank convergence (N_ph=80 vs 120 at T=0.12, mu*=0.13): max rel err = {_nph_err:.2e}")
assert _nph_err < 1e-5

def solve_weyl_and_certify(w_lp, taus_lp, G_lp, w_dense, G_dense, mu_star, wc, xi_0, T_lo, T_hi,
                           I2_max=None, A_max=None, bounded_support=False,
                           N_ph=N_PH_STD, fast_dual_only=False):
    rows_A = [G_lp]
    rows_b = [np.full(len(taus_lp), xi_0)]
    if I2_max is not None:
        rows_A.append((w_lp ** 2)[None, :])
        rows_b.append(np.array([I2_max]))
    if A_max is not None:
        rows_A.append((0.5 * w_lp)[None, :])
        rows_b.append(np.array([A_max]))
    A_ub = np.vstack(rows_A)
    b_ub = np.concatenate(rows_b)

    def lp_obj(T):
        rho_lp, _ = compute_rho_E_and_cinf(T, w_lp, mu_star, wc, N_ph)
        res = linprog(-rho_lp, A_ub=A_ub, b_ub=b_ub, bounds=(0, None), method="highs")
        return float(-res.fun), res

    T_lp = float(brentq(lambda T: lp_obj(T)[0] - 1.0, T_lo, T_hi, rtol=2e-4))
    w_hi = None if bounded_support else np.geomspace(w_lp[-1], 25.0, 12)

    def continuous_U(T):
        _, res = lp_obj(T)
        duals = -res.ineqlin.marginals
        y_tau = np.maximum(duals[:len(taus_lp)], 0.0)
        idx_extra = len(taus_lp)
        alpha = max(float(duals[idx_extra]), 0.0) if I2_max is not None else 0.0
        if I2_max is not None:
            idx_extra += 1
        beta = max(float(duals[idx_extra]), 0.0) if A_max is not None else 0.0
        nz_y = np.where(y_tau > 1e-10)[0]
        y_sp, t_sp = y_tau[nz_y], taus_lp[nz_y]
        rho_d, c_inf = compute_rho_E_and_cinf(T, w_dense, mu_star, wc, N_ph)
        rhs_d = (G_dense[:, nz_y] @ y_sp) + alpha * (w_dense ** 2) + 0.5 * beta * w_dense
        slope_lhs = (c_inf / T) ** 2
        slope_rhs = float(np.sum(6.0 * y_sp / (t_sp ** 2))) + alpha
        if I2_max is not None:
            slack_d = float(np.max(np.maximum(0.0, (rho_d - rhs_d) / (w_dense ** 2))))
            slack_0 = max(0.0, slope_lhs - slope_rhs)
            slack_hi = 0.0
            if w_hi is not None:
                rho_hi, _ = compute_rho_E_and_cinf(T, w_hi, mu_star, wc, N_ph)
                rhs_hi = (g_exact(w_hi[:, None] / t_sp[None, :], N=300) @ y_sp) + alpha * (w_hi ** 2)
                slack_hi = float(np.max(np.maximum(0.0, (rho_hi - rhs_hi) / (w_hi ** 2))))
            alpha_cert = alpha + max(slack_d, slack_0, slack_hi)
            U = xi_0 * float(np.sum(y_sp)) + alpha_cert * I2_max
            return U, res.x, list(zip(t_sp.tolist(), y_sp.tolist())), alpha_cert, 0.0
        elif A_max is not None:
            rho_hi, _ = compute_rho_E_and_cinf(T, w_hi, mu_star, wc, N_ph)
            rhs_hi = (g_exact(w_hi[:, None] / t_sp[None, :], N=300) @ y_sp) + 0.5 * beta * w_hi
            slack_d = float(np.max(np.maximum(0.0, (rho_d - rhs_d) / (0.5 * w_dense))))
            slack_hi = float(np.max(np.maximum(0.0, (rho_hi - rhs_hi) / (0.5 * w_hi))))
            beta_cert = beta + max(slack_d, slack_hi)
            U = xi_0 * float(np.sum(y_sp)) + beta_cert * A_max
            return U, res.x, list(zip(t_sp.tolist(), y_sp.tolist())), 0.0, beta_cert
        else:
            wmax = w_lp[-1]
            g_lem = g_exact(w_dense * X_MAX / wmax, N=300)
            slack_d = float(np.max(np.maximum(0.0, (rho_d - rhs_d) / g_lem)))
            slack_0 = max(0.0, (slope_lhs - slope_rhs) / (6.0 * (X_MAX / wmax) ** 2))
            y_extra = max(slack_d, slack_0)
            U = xi_0 * (float(np.sum(y_sp)) + y_extra)
            duals_out = list(zip(t_sp.tolist(), y_sp.tolist()))
            if y_extra > 0.0:
                duals_out.append((float(wmax / X_MAX), y_extra))
            return U, res.x, duals_out, 0.0, 0.0

    # Fast exact certification: evaluate continuous_U(T_lp) once; if U0 > 1, step analytically to U(T_cert) <= 1!
    U0, lam0, duals0, al0, be0 = continuous_U(T_lp)
    T_cert = T_lp
    if U0 > 1.0:
        # Exact power-law step: U(T) ~ T^{-p} with p ~ 1.7-2.0 (I2) or ~ 1.0 (A/wmax)
        p_est = 1.65 if I2_max is not None else 1.0
        T_try = T_lp * (U0 ** (1.0 / p_est)) * 1.0005
        U1, lam1, duals1, al1, be1 = continuous_U(T_try)
        # At most 1-2 refinement steps until strictly certified U <= 1.0
        for _ in range(4):
            if U1 <= 1.0:
                T_cert, U0, lam0, duals0, al0, be0 = T_try, U1, lam1, duals1, al1, be1
                break
            slope = (U1 - U0) / (T_try - T_lp) if T_try != T_lp else -U1 / T_try
            step = (1.0 - U1) / min(slope, -0.5 / T_try)
            T_try = T_try + max(step * 1.15, 0.0005 * T_try)
            U1, lam1, duals1, al1, be1 = continuous_U(T_try)
        else:
            T_cert, U0, lam0, duals0, al0, be0 = T_try, U1, lam1, duals1, al1, be1
    assert U0 <= 1.0 + 1e-6, f"Continuous dual certificate failed: U0={U0}"

    if fast_dual_only:
        return T_cert, T_cert, lam0, duals0, al0, be0

    scale = true_xi(w_lp, lam0) / xi_0
    if I2_max is not None:
        scale = max(scale, float(np.sum(lam0 * (w_lp ** 2))) / I2_max)
    if A_max is not None:
        scale = max(scale, float(np.sum(0.5 * lam0 * w_lp)) / A_max)
    lam_feas = lam0 / scale
    T_pr = float(brentq(lambda T: exact_eliashberg_rho(T, w_lp, lam_feas, mu_star, wc, N_ph) - 1.0,
                        max(0.005, T_lo * 0.5), T_cert + 0.01, rtol=1e-5))
    return T_pr, T_cert, lam_feas, duals0, al0, be0

# ==============================================================================
# 3. THEOREM 1: CUTOFF-LIMITED BOUNDS & COUNTEREXAMPLES TO EINSTEIN OPTIMALITY
# ==============================================================================
print("\n[SECTION 2] Theorem 1: Certified Cutoff Bounds Tc <= c_w(xi_0, mu*) * w_max (wc = 10 w_max)")
w_grid1 = np.concatenate([np.geomspace(0.015, 0.1, 14, endpoint=False), np.linspace(0.1, 1.0, 42)])
taus1 = np.geomspace(0.005, 10.0, 120)
G1 = g_exact(w_grid1[None, :] / taus1[:, None], N=300)
w_dense1 = np.concatenate([np.geomspace(1e-3, w_grid1[0], 18, endpoint=False), np.geomspace(w_grid1[0], 1.0, 160)])
Gdense1 = g_exact(w_dense1[:, None] / taus1[None, :], N=300)

RHS_SPINODAL = 6.0 * (X_MAX ** 2) / G_MAX

def xi1_crit_fn(xi, mu_s):
    lam0 = xi / G_MAX
    tc_E = solve_einstein_Tc(lam0, mu_s, 10.0, 1.0)
    if tc_E <= 0.0:
        return 1e6
    _, ci = compute_rho_E_and_cinf(tc_E, np.array([1.0]), mu_s, 10.0)
    return lam0 * ((ci / tc_E) ** 2) - RHS_SPINODAL

mu_star_xi1_05 = float(brentq(lambda m: xi1_crit_fn(0.5, m), 0.15, 0.30, xtol=1e-5))
print(f"  Exact crossing xi_1^crit(mu*) = 0.5 occurs at mu* = {mu_star_xi1_05:.5f}")
assert abs(mu_star_xi1_05 - 0.23173) < 5e-4

print(f"  {'mu*':>5s} | {'xi0':>4s} | {'xi1_crit':>8s} | {'Tc_Einst':>8s} | {'Tc_Primal':>9s} | {'Tc_CertUp':>9s} | {'Gap%':>5s} | {'Gain%':>6s} | {'wmax_min(273/290 K)':>20s}")
thm1_res = {}
for mu_s in [0.00, 0.10, 0.13, 0.16, 0.20, 0.25, 0.35, 0.39]:
    xi_lo_s = 0.15 if mu_s == 0.0 else 0.25
    xi_c1 = float(brentq(lambda xi: xi1_crit_fn(xi, mu_s), xi_lo_s, 0.85, xtol=1e-5))
    for xi_0 in [0.5, 1.0]:
        tc_E = solve_einstein_Tc(xi_0 / G_MAX, mu_s, 10.0, 1.0)
        if xi_0 >= xi_c1 + 1e-4:
            T_pr, T_cert = tc_E, tc_E
            wd = np.linspace(0.005, 1.0, 120)
            rd, ci = compute_rho_E_and_cinf(tc_E, wd, mu_s, 10.0)
            assert np.max(rd / rd[-1] - g_exact(wd * X_MAX, N=300) / G_MAX) <= 1e-8
            assert (ci / tc_E) ** 2 / rd[-1] <= RHS_SPINODAL + 1e-8
        else:
            T_pr, T_cert, lam_f, _, _, _ = solve_weyl_and_certify(
                w_grid1, taus1, G1, w_dense1, Gdense1, mu_s, 10.0, xi_0, tc_E * 0.9, 0.30, bounded_support=True)
            def neg_rho_t1(p):
                w1 = 1.0 / (1.0 + np.exp(-p[0]))
                r_l = np.exp(p[1])
                sc = true_xi([w1, 1.0], [r_l, 1.0]) / xi_0
                return -exact_eliashberg_rho(max(T_pr, tc_E), [w1, 1.0], [r_l / sc, 1.0 / sc], mu_s, 10.0)
            opt1 = minimize(neg_rho_t1, [np.log(0.25 / 0.75), np.log(4.0)], method="Nelder-Mead",
                            options={"xatol": 1e-4, "fatol": 1e-5, "maxiter": 90})
            w1_o, rl_o = 1.0 / (1.0 + np.exp(-opt1.x[0])), np.exp(opt1.x[1])
            sc_o = true_xi([w1_o, 1.0], [rl_o, 1.0]) / xi_0
            T_2pk = float(brentq(lambda T: exact_eliashberg_rho(T, [w1_o, 1.0], [rl_o / sc_o, 1.0 / sc_o], mu_s, 10.0) - 1.0,
                                 tc_E * 0.95, T_cert + 0.01, rtol=1e-6))
            T_pr = max(T_pr, T_2pk, tc_E)
        gap = (T_cert - T_pr) / T_pr * 100.0
        gain = (T_pr - tc_E) / tc_E * 100.0
        thm1_res[(mu_s, xi_0)] = (xi_c1, tc_E, T_pr, T_cert)
        print(f"  {mu_s:5.2f} | {xi_0:4.1f} | {xi_c1:8.4f} | {tc_E:8.5f} | {T_pr:9.5f} | {T_cert:9.5f} | {gap:4.2f}% | {gain:+5.2f}% | {273.15 / T_cert:8.1f} / {290.0 / T_cert:8.1f} K")

assert abs(thm1_res[(0.00, 0.5)][3] - 0.19948) < 1e-4
assert abs(thm1_res[(0.00, 1.0)][3] - 0.31748) < 1e-4
assert abs(thm1_res[(0.13, 0.5)][3] - 0.15218) < 1e-4
assert abs(thm1_res[(0.13, 1.0)][3] - 0.25888) < 1e-4
assert thm1_res[(0.39, 0.5)][2] > thm1_res[(0.39, 0.5)][1] * 1.02

print("\n  Explicit Counterexamples Disproving Unrestricted Einstein Optimality on (0, w_max] (mu* = 0, xi < 0.2873):")
for xi_0, exp_gain_lb in [(0.15, 35.0), (0.20, 9.0), (0.25, 1.0)]:
    tc_E = solve_einstein_Tc(xi_0 / G_MAX, 0.0, 10.0, 1.0)
    T_pr, T_cert, lam_f, _, _, _ = solve_weyl_and_certify(
        w_grid1, taus1, G1, w_dense1, Gdense1, 0.0, 10.0, xi_0, tc_E, 0.16, bounded_support=True)
    def neg_rho_ce(p):
        w1 = 1.0 / (1.0 + np.exp(-p[0]))
        r_l = np.exp(p[1])
        sc = true_xi([w1, 1.0], [r_l, 1.0]) / xi_0
        return -exact_eliashberg_rho(T_pr, [w1, 1.0], [r_l / sc, 1.0 / sc], 0.0, 10.0)
    opt_c = minimize(neg_rho_ce, [np.log(0.16 / 0.84), np.log(5.5)], method="Nelder-Mead",
                     options={"xatol": 1e-4, "fatol": 1e-5, "maxiter": 90})
    w1_c, rl_c = 1.0 / (1.0 + np.exp(-opt_c.x[0])), np.exp(opt_c.x[1])
    sc_c = true_xi([w1_c, 1.0], [rl_c, 1.0]) / xi_0
    l1_c, l2_c = rl_c / sc_c, 1.0 / sc_c
    T_2c = float(brentq(lambda T: exact_eliashberg_rho(T, [w1_c, 1.0], [l1_c, l2_c], 0.0, 10.0) - 1.0,
                        tc_E * 0.95, T_cert + 0.01, rtol=1e-6))
    T_best = max(T_pr, T_2c)
    xi_chk = true_xi([w1_c, 1.0], [l1_c, l2_c])
    gain = (T_best - tc_E) / tc_E * 100.0
    gap = (T_cert - T_best) / T_best * 100.0
    print(f"    xi={xi_0:.2f}: Einstein={tc_E:.5f} | 2-Peak Primal={T_best:.5f} ({gain:+.2f}%) | CertUp={T_cert:.5f} (gap={gap:.2f}%) | w1={w1_c:.4f}(lam1={l1_c:.3f}), w2=1.0(lam2={l2_c:.3f}), xi={xi_chk:.5f}")
    assert xi_chk <= xi_0 + 1e-6
    assert gain > exp_gain_lb

# ==============================================================================
# 4. THEOREM 2: HOPFIELD SECOND-MOMENT BOUNDS & BIMODAL STABILIZATION TRANSITION
# ==============================================================================
print("\n[SECTION 3] Theorem 2: Certified Hopfield Bounds Tc <= c_2(xi_0, mu*) * sqrt(I_2) (wc = 10 sqrt(I_2))")
w_grid2 = np.geomspace(0.04, 3.0, 56)
taus2 = np.geomspace(0.012, 12.0, 120)
G2 = g_exact(w_grid2[None, :] / taus2[:, None], N=300)
w_dense2 = np.concatenate([np.geomspace(1e-3, w_grid2[0], 18, endpoint=False), np.geomspace(w_grid2[0], 3.0, 160)])
Gdense2 = g_exact(w_dense2[:, None] / taus2[None, :], N=300)

def xi2_tangency_fn(xi, mu_s):
    lam0 = xi / G_MAX
    w_E = 1.0 / np.sqrt(lam0)
    tc_E = solve_einstein_Tc(lam0, mu_s, 10.0, w_E)
    eps = 1e-4 * w_E
    rho_3, ci = compute_rho_E_and_cinf(tc_E, np.array([w_E - eps, w_E, w_E + eps]), mu_s, 10.0)
    al = (rho_3[2] - rho_3[0]) / (4.0 * eps * w_E)
    y1 = (rho_3[1] - al * (w_E ** 2)) / G_MAX
    return (ci / tc_E) ** 2 - (6.0 * (X_MAX ** 2) / (w_E ** 2) * y1 + al)

mu_star_xi2_1 = float(brentq(lambda m: xi2_tangency_fn(1.0, m), 0.05, 0.25, xtol=1e-5))
print(f"  Exact crossing xi_2^crit(mu*) = 1.0 occurs at mu* = {mu_star_xi2_1:.5f}")
assert abs(mu_star_xi2_1 - 0.13443) < 5e-4

print(f"  {'mu*':>5s} | {'xi0':>4s} | {'xi2_crit':>8s} | {'Tc_Einst':>8s} | {'Tc_Primal':>9s} | {'Tc_CertUp':>9s} | {'Gap%':>5s} | {'Gain%':>6s} | {'etaH_min(273/290 eV/A2)':>23s}")
thm2_res = {}
bimodal_details = []
for mu_s in [0.00, 0.10, 0.13, 0.16, 0.20, 0.25, 0.35, 0.39]:
    xi_c2 = float(brentq(lambda xi: xi2_tangency_fn(xi, mu_s), 0.55, 1.85, xtol=1e-4))
    for xi_0 in [0.3, 0.5, 1.0]:
        lam_E = xi_0 / G_MAX
        w_E = 1.0 / np.sqrt(lam_E)
        tc_E = solve_einstein_Tc(lam_E, mu_s, 10.0, w_E)
        if xi_0 >= xi_c2 + 1e-3:
            T_pr, T_cert = tc_E, tc_E
            duals, al, lam_f = [(w_E / X_MAX, 1.0)], 0.0, None
        else:
            T_pr, T_cert, lam_f, duals, al, _ = solve_weyl_and_certify(
                w_grid2, taus2, G2, w_dense2, Gdense2, mu_s, 10.0, xi_0,
                max(0.02, tc_E * 0.95), min(0.18, tc_E * 2.1 + 0.02),
                I2_max=1.0, bounded_support=False)
            T_pr = max(T_pr, tc_E)
        if xi_0 == 0.5 and mu_s in [0.00, 0.13, 0.25, 0.39] and lam_f is not None:
            nz = np.where(lam_f > 1e-3)[0]
            clusters = []
            for idx in nz:
                if not clusters or idx > clusters[-1][-1] + 2:
                    clusters.append([idx])
                else:
                    clusters[-1].append(idx)
            peaks = sorted([(float(np.sum(lam_f[c] * w_grid2[c]) / np.sum(lam_f[c])),
                             float(np.sum(lam_f[c]))) for c in clusters],
                           key=lambda p: -(p[1] * p[0] ** 2))[:2]
            peaks.sort(key=lambda p: p[0])
            w1_0, l1_0 = peaks[0]
            w2_0, l2_0 = peaks[1]
            r0 = np.clip(l2_0 * w2_0 ** 2 / (l1_0 * w1_0 ** 2 + l2_0 * w2_0 ** 2), 0.05, 0.95)
            def neg_rho_2pk(p):
                w1, w2, r = np.exp(p[0]), np.exp(p[1]), 1.0 / (1.0 + np.exp(-p[2]))
                l1, l2 = (1.0 - r) / (w1 * w1), r / (w2 * w2)
                sc = max(1.0, true_xi([w1, w2], [l1, l2]) / xi_0)
                return -exact_eliashberg_rho(T_pr, [w1, w2], [l1 / sc, l2 / sc], mu_s, 10.0)
            opt = minimize(neg_rho_2pk, [np.log(w1_0), np.log(w2_0), np.log(r0 / (1.0 - r0))],
                           method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-5, "maxiter": 90})
            w1_o, w2_o, r_o = np.exp(opt.x[0]), np.exp(opt.x[1]), 1.0 / (1.0 + np.exp(-opt.x[2]))
            l1_o, l2_o = (1.0 - r_o) / (w1_o ** 2), r_o / (w2_o ** 2)
            sc_o = max(1.0, true_xi([w1_o, w2_o], [l1_o, l2_o]) / xi_0)
            l1_o, l2_o = l1_o / sc_o, l2_o / sc_o
            T_2pk = float(brentq(lambda T: exact_eliashberg_rho(T, [w1_o, w2_o], [l1_o, l2_o], mu_s, 10.0) - 1.0,
                                 T_pr * 0.95, T_cert + 0.01, rtol=1e-6))
            T_pr = max(T_pr, T_2pk)
            min_Tm = min(t / (2.0 * np.pi) for (t, y) in duals if y > 1e-5)
            bimodal_details.append((mu_s, w1_o, l1_o, w2_o, l2_o, T_2pk, T_cert, min_Tm, duals, al))
        gap = (T_cert - T_pr) / T_pr * 100.0
        gain = (T_pr - tc_E) / tc_E * 100.0
        e273, e290 = sqrtI2_K_to_etaH(273.15 / T_cert), sqrtI2_K_to_etaH(290.0 / T_cert)
        thm2_res[(mu_s, xi_0)] = (xi_c2, tc_E, T_pr, T_cert, e273, e290)
        print(f"  {mu_s:5.2f} | {xi_0:4.1f} | {xi_c2:8.4f} | {tc_E:8.5f} | {T_pr:9.5f} | {T_cert:9.5f} | {gap:4.2f}% | {gain:+5.2f}% | {e273:9.2f} / {e290:9.2f}")

print("\n  Universal Optimal Bimodal Architecture & Normal-State Dual Certificate Check (xi <= 0.5):")
for (mu_s, w1, l1, w2, l2, T2, Tce, min_Tm, duals, al) in bimodal_details:
    print(f"    mu*={mu_s:.2f}: w1={w1:.4f}(lam1={l1:.3f}), w2={w2:.4f}(lam2={l2:.3f}), w2/w1={w2 / w1:.2f}, lam_tot={l1 + l2:.2f}, r2={l2 * w2 ** 2:.3f} | min(T_m)={min_Tm:.4f} vs Tc={Tce:.4f}")
    if mu_s >= 0.13:
        assert min_Tm > Tce, f"Expected strictly normal-state dual temperatures for mu*={mu_s}"

assert abs(thm2_res[(0.13, 0.5)][3] - 0.1194) < 5e-4
assert abs(thm2_res[(0.13, 0.5)][4] - 9.37) < 0.08
assert abs(thm2_res[(0.13, 0.5)][5] - 10.56) < 0.08
assert abs(thm2_res[(0.39, 0.5)][3] - 0.0960) < 5e-4

# ==============================================================================
# 5. DIRECT FULL-BANDWIDTH BARE-mu CROSS-CHECK (BOZIER & PICKARD 2610.12563)
# ==============================================================================
print("\n[SECTION 4] Direct Full-Bandwidth Bare-mu Theorem 2 Bounds for Bozier-Pickard (2610.12563) RPA Hydrides (xi <= 0.5)")
w_fbw = np.geomspace(0.04, 3.0, 44)
taus_fbw = np.geomspace(0.015, 10.0, 90)
G_fbw = g_exact(w_fbw[None, :] / taus_fbw[:, None], N=280)
w_dfbw = np.concatenate([np.geomspace(1e-3, w_fbw[0], 14, endpoint=False), np.geomspace(w_fbw[0], 3.0, 110)])
Gdfbw = g_exact(w_dfbw[:, None] / taus_fbw[None, :], N=280)

bp_cases = [
    ("CaH6",      0.14, 15.0),
    ("LaH10",     0.18, 15.0),
    ("LaSc2H24",  0.24, 12.0),
    ("H3S",       0.30, 15.0),
    ("YSbH6",     0.33, 10.0),
    ("Mg2IrH6",   0.62,  5.0),
]
bp_results = {}
for name, mu_bare, Eel_eV in bp_cases:
    mu_tma0 = mu_bare / (1.0 + mu_bare * np.log(Eel_eV / 2.4))
    _, T_tma0, _, _, _, _ = solve_weyl_and_certify(
        w_fbw, taus_fbw, G_fbw, w_dfbw, Gdfbw, mu_tma0, 10.0, 0.5, 0.08, 0.14,
        I2_max=1.0, N_ph=80, fast_dual_only=True)
    s273_eV = (273.15 / T_tma0) * K_TO_MEV * 1e-3
    wc_ratio = Eel_eV / s273_eV
    mu_tma = mu_bare / (1.0 + mu_bare * np.log(wc_ratio / 10.0))
    _, T_tma, _, _, _, _ = solve_weyl_and_certify(
        w_fbw, taus_fbw, G_fbw, w_dfbw, Gdfbw, mu_tma, 10.0, 0.5, T_tma0 * 0.96, T_tma0 * 1.04,
        I2_max=1.0, N_ph=80, fast_dual_only=True)
    # Direct bare-mu full-bandwidth certification (N_ph=160 resolves wc up to 2*160*pi*0.0938 = 94 > 78!)
    _, T_fbw, _, _, _, _ = solve_weyl_and_certify(
        w_fbw, taus_fbw, G_fbw, w_dfbw, Gdfbw, mu_bare, wc_ratio, 0.5, T_tma * 0.990, T_tma * 1.005,
        I2_max=1.0, N_ph=160, fast_dual_only=True)
    diff_pct = (T_fbw - T_tma) / T_fbw * 100.0
    e273, e290 = sqrtI2_K_to_etaH(273.15 / T_fbw), sqrtI2_K_to_etaH(290.0 / T_fbw)
    bp_results[name] = (T_fbw, T_tma, mu_tma, e273, e290)
    print(f"  {name:10s}: mu={mu_bare:.2f}, E_el={Eel_eV:4.1f} eV (wc/sI2={wc_ratio:4.1f}) | Direct FBW c2={T_fbw:.5f} vs TMA(mu*={mu_tma:.3f}) c2={T_tma:.5f} ({diff_pct:+.2f}%) | etaH_min(273/290)={e273:5.2f}/{e290:5.2f} eV/A2")
    assert abs(diff_pct) < 0.35

assert bp_results["CaH6"][3] > 8.80 and bp_results["Mg2IrH6"][3] > 15.0

# ==============================================================================
# 6. THEOREM 3 (SPECTRAL AREA) & THEOREM 4 (JOINT (I_2, w_max) MASTER CURVES)
# ==============================================================================
print("\n[SECTION 5] Theorem 3 (Generalized Leavens Area Bound) & Theorem 4 (Unified Joint (I_2, w_max) Master Bound)")
w_gridA = np.geomspace(0.05, 5.0, 52)
tausA = np.geomspace(0.015, 20.0, 100)
GA = g_exact(w_gridA[None, :] / tausA[:, None], N=300)
w_denseA = np.concatenate([np.geomspace(1e-3, w_gridA[0], 14, endpoint=False), np.geomspace(w_gridA[0], 5.0, 140)])
GdenseA = g_exact(w_denseA[:, None] / tausA[None, :], N=300)

def leavens_opt_lam(mu_s):
    res = minimize_scalar(lambda lam: -solve_einstein_Tc(lam, mu_s, 10.0, 2.0 / lam),
                          bounds=(0.8, 3.0), method="bounded", options={"xatol": 1e-5})
    return float(res.x), float(-res.fun)

mu_star_A_05 = float(brentq(lambda m: leavens_opt_lam(m)[0] - 0.5 / G_MAX, 0.10, 0.25, xtol=1e-5))
print(f"  Exact Theorem 3 activation crossing (Leavens lam_opt = 0.5/g_max = 1.8457): mu* = {mu_star_A_05:.5f}")
assert abs(mu_star_A_05 - 0.16666) < 5e-4

for mu_s in [0.00, 0.10, 0.13, 0.16, 0.20, 0.25, 0.35, 0.39]:
    for xi_0 in ([0.5, 1.0] if mu_s in [0.00, 0.13, 0.25, 0.35, 0.39] else [0.5]):
        T_pr, T_cert, lam_f, _, _, _ = solve_weyl_and_certify(
            w_gridA, tausA, GA, w_denseA, GdenseA, mu_s, 10.0, xi_0, 0.08, 0.26, A_max=1.0, bounded_support=False)
        gap = (T_cert - T_pr) / T_pr * 100.0
        a273, a290 = 273.15 / T_cert, 290.0 / T_cert
        print(f"  Thm 3 | mu*={mu_s:.2f}, xi<={xi_0:.1f}: Primal={T_pr:.5f}, CertUp={T_cert:.5f} (gap={gap:.2f}%), lam_opt={lam_f.sum():.3f} | A_min(273/290)={a273:6.1f}/{a290:6.1f} K ({a273*K_TO_MEV:5.1f}/{a290*K_TO_MEV:5.1f} meV)")
        if mu_s == 0.0 and xi_0 == 0.5:
            assert abs(T_cert - 0.2309) < 3e-4
        if mu_s == 0.13 and xi_0 == 0.5:
            assert abs(T_cert - 0.1651) < 3e-4

print("\n  Theorem 4: Certified Unified Joint (I_2, w_max) Master Curves Tc / w_max vs lam_eff = I_2 / w_max^2 (wc = 10 w_max):")
for mu_s in [0.00, 0.13, 0.25]:
    for xi_0 in [0.5, 1.0]:
        le_max = xi_0 / G_MAX
        les = [0.2, 0.3, 0.5, 0.7, 1.0, 1.5, le_max] if xi_0 == 0.5 else [0.3, 0.5, 1.0, 2.0, 3.0, le_max]
        outs = []
        for le in les:
            T_pr, T_cert, _, _, _, _ = solve_weyl_and_certify(
                w_grid1, taus1, G1, w_dense1, Gdense1, mu_s, 10.0, xi_0, 0.02, 0.35, I2_max=le, bounded_support=True)
            T_pr = max(T_pr, solve_einstein_Tc(le, mu_s, 10.0, 1.0))
            outs.append(f"le={le:.2f}:{T_pr:.4f}/{T_cert:.4f}")
            if abs(le - le_max) < 1e-6:
                assert abs(T_cert - thm1_res[(mu_s, xi_0)][3]) < 6e-4
        print(f"    mu*={mu_s:.2f}, xi<={xi_0:.1f}: " + " | ".join(outs))

# ==============================================================================
# 7. SUB-MEGABAR AUDIT: HOPFIELD INVARIANCE, PUBLISHED HYDRIDES & 244-HYDRIDE DB
# ==============================================================================
print("\n[SECTION 6] Sub-Megabar Audit: Hopfield Invariance, Experimental/DFT Hydrides & Belli-Zurek 244-Hydride Database")

li2auh6_modes = [("Harmonic", 3.86, 724.0), ("SSCHA-Aux", 2.10, 982.0), ("SSCHA-Hessian", 2.67, 870.0)]
s_li = [np.sqrt(l) * w2 for _, l, w2 in li2auh6_modes]
e_li = [sqrtI2_K_to_etaH(s) for s in s_li]
spread_pct = (max(e_li) - min(e_li)) / np.mean(e_li) * 100.0
print("  Li2AuH6 (0 GPa, 2502.18281 Table S1) Hopfield Invariance:")
for (lbl, l, w2), s, e in zip(li2auh6_modes, s_li, e_li):
    print(f"    {lbl:14s}: lam={l:.2f}, w2={w2:.0f} K => sqrt(I_2)={s:.1f} K, eta_H={e:.3f} eV/A^2")
print(f"    Total spread in eta_H across 46% anharmonic drop in lam: {spread_pct:.2f}%")
assert spread_pct < 0.30

print("\n  Exact Pressure Evolution of eta_H(P) from Published Second Moments:")
mg2rhh6 = [(0, 1.02, 1003.0, 42.5), (30, 0.81, 1294.0, 36.4), (50, 0.77, 1348.0, 35.4)]
for P, l, w2, Tc in mg2rhh6:
    s = np.sqrt(l) * w2
    print(f"    Mg2RhH6 ({P:2d} GPa, 2612.13328): lam={l:.2f}, nu2={w2:.0f} K => sqrt(I_2)={s:.1f} K, eta_H={sqrtI2_K_to_etaH(s):.3f} eV/A^2 (Tc_SPIA={Tc:.1f} K; expt 24-29 K @ 30-53 GPa)")
ba_lah = [(130, 3.54, 1056.0, 183.2), (140, 2.90, 1171.0, 175.6), (160, 2.46, 1297.0, 171.1), (200, 2.03, 1464.0, 159.0)]
eta_ba = []
for P, l, w2, Tc in ba_lah:
    s = np.sqrt(l) * w2
    e = sqrtI2_K_to_etaH(s)
    eta_ba.append((P, e))
    print(f"    Ba0.25La0.75H5.75 ({P:3d} GPa, 2601.02966): lam={l:.2f}, w2={w2:.0f} K => sqrt(I_2)={s:.1f} K, eta_H={e:.3f} eV/A^2 (Tc_AD={Tc:.1f} K)")
s_lah575 = np.sqrt(1.66) * 1332.0
print(f"    A15 LaH5.75 (120 GPa, 2601.02966): lam=1.66, w2=1332 K => sqrt(I_2)={s_lah575:.1f} K, eta_H={sqrtI2_K_to_etaH(s_lah575):.3f} eV/A^2 (expt 98 K @ 94 GPa, PRL 2026)")
slope_ba = (eta_ba[-1][1] - eta_ba[0][1]) / (eta_ba[-1][0] - eta_ba[0][0])
print(f"    Mean pressure slope d(eta_H)/dP in Ba0.25La0.75H5.75 (130-200 GPa): {slope_ba:.4f} eV/(A^2 GPa)")
assert abs(sqrtI2_K_to_etaH(s_lah575) - 5.27) < 0.02

print("\n  Published Hydrides vs Certified Thresholds & Semenok 2P Empirical Ceiling:")
pub_hydrides = [
    ("PdH (0 GPa)",             "2608.14949",   0,   8.5, 0.48,  510.6, None),
    ("LaBeH8 (80/81 GPa, anh)", "2608.14949",  80, 110.0, 1.62,  986.4, None),
    ("(La,Ce)H9 (123 GPa)",     "2407.12922", 123, 190.0, 2.27,  915.0, 0.33),
    ("H3S (157 GPa)",           "2407.12922", 157, 190.0, 1.84, 1078.0, 0.32),
    ("H3S (200 GPa, anh)",      "2608.14949", 200, 184.0, 1.49, 1473.8, None),
    ("YH6 (165 GPa)",           "2407.12922", 165, 224.0, 1.71, 1333.0, 0.39),
    ("YH6 (166 GPa, anh)",      "2608.14949", 166, 224.0, 1.74, 1346.1, None),
    ("LaH10 (214 GPa)",         "2407.12922", 214, 245.0, 2.06, 1340.0, 0.43),
    ("(La,Y)H10 (180 GPa)",     "2407.12922", 180, 253.0, 3.87,  868.0, 0.47),
    ("YH9 (205 GPa)",           "2407.12922", 205, 235.0, 2.66, 1054.0, 0.36),
    ("ScH12 (200 GPa, DFT)",    "2407.12922", 200, 325.0, 2.85, 1189.0, 0.47),
    ("Li2MgH16 (250 GPa, DFT)", "2407.12922", 250, 473.0, 3.30, 1111.0, 0.49),
    ("Atomic H (500 GPa, DFT)", "2407.12922", 500, 374.0, 2.85, 1616.0, 0.45),
]
for name, src, P, Tc, lam, wlog, xi in pub_hydrides:
    s_lb = np.sqrt(lam) * wlog
    e_lb = sqrtI2_K_to_etaH(s_lb)
    xi_str = f"{xi:.2f}" if xi is not None else "  --"
    ratio_2p = f"{Tc / (2.0 * P):.2f}" if P > 0 else "  --"
    print(f"    {name:24s} ({src}): Tc={Tc:5.1f} K, lam={lam:.2f}, wlog={wlog:6.1f} K => etaH_LB={e_lb:5.2f} eV/A^2, xi={xi_str}, Tc/(2P)={ratio_2p}")
    if "DFT" not in name and P > 0:
        assert Tc <= 2.0 * P

csv_path = Path(__file__).resolve().parent / "belli_zurek_244.csv"
expected_sha = "6f8f70ae4a2b529bf80646d551204bb89410387e6bd261fd9059e5ca0157a41b"
actual_sha = hashlib.sha256(csv_path.read_bytes()).hexdigest()
print(f"\n  Belli-Zurek 244-Hydride Database Audit ({csv_path.name}, SHA-256={actual_sha[:16]}...):")
assert actual_sha == expected_sha, f"SHA-256 mismatch: {actual_sha}"

with csv_path.open("r", newline="") as f:
    bz_rows = list(csv.DictReader(f))
assert len(bz_rows) == 244

bins = [
    ("P = 0 GPa (ambient)",  lambda p: p == 0.0),
    ("0 < P < 50 GPa",       lambda p: 0.0 < p < 50.0),
    ("50 <= P < 100 GPa",    lambda p: 50.0 <= p < 100.0),
    ("P = 100 GPa (exact)",  lambda p: p == 100.0),
    ("100 < P <= 200 GPa",   lambda p: 100.0 < p <= 200.0),
    ("P > 200 GPa",          lambda p: p > 200.0),
]
for label, pred in bins:
    sub = [r for r in bz_rows if pred(float(r["Pressure"]))]
    tcs = [float(r["Tc(K)"]) for r in sub]
    n273 = sum(t >= 273.0 for t in tcs)
    n290 = sum(t >= 290.0 for t in tcs)
    best = max(sub, key=lambda r: float(r["Tc(K)"]))
    print(f"    {label:20s}: N={len(sub):3d}, >=273K:{n273:2d}, >=290K:{n290:2d}, max={max(tcs):5.1f} K ({best['Stoichiometry']} @ {float(best['Pressure']):.0f} GPa, {best['Type']})")

sub_le100 = [r for r in bz_rows if float(r["Pressure"]) <= 100.0]
sub_lt100 = [r for r in bz_rows if float(r["Pressure"]) < 100.0]
assert len(sub_le100) == 68 and len(sub_lt100) == 38
assert sum(float(r["Tc(K)"]) >= 273.0 for r in sub_le100) == 0
assert max(float(r["Tc(K)"]) for r in sub_lt100) == 191.0
assert max(float(r["Tc(K)"]) for r in sub_le100) == 238.0

# ==============================================================================
# 8. SUB-100 GPa MEISSNER / NV-ODMR / LONDON-GRAIN / SQUID OBSERVABILITY BOUNDS
# ==============================================================================
print("\n[SECTION 7] Sub-100 GPa Meissner Observability: London Grain Suppression, NV-ODMR Window & SQUID Scaling")

def Hc1_gauss(lam_nm, xi_nm, c_const=0.497):
    lam = lam_nm * 1.0e-9
    kappa = lam_nm / xi_nm
    return (PHI_0 / (4.0 * np.pi * lam * lam)) * (np.log(kappa) + c_const) * 1.0e4

def london_sphere_fraction(r_over_lam):
    x = float(r_over_lam)
    if x < 1e-3:
        return (x * x) / 15.0
    return 1.0 - (3.0 / x) * (1.0 / np.tanh(x)) + 3.0 / (x * x)

def nv_min_field_G(two_Pi_perp_MHz, f_screen=0.5, delta_min_MHz=10.0):
    def sig(Hz):
        d1 = np.sqrt(two_Pi_perp_MHz ** 2 + (2.0 * GAMMA_B_MHZ_G * Hz) ** 2)
        d0 = np.sqrt(two_Pi_perp_MHz ** 2 + (2.0 * GAMMA_B_MHZ_G * (1.0 - f_screen) * Hz) ** 2)
        return d1 - d0 - delta_min_MHz
    return float(brentq(sig, 0.1, 5000.0, xtol=1e-8))

hc1_220 = Hc1_gauss(220.0, 2.73, 0.497)
hc1_100 = Hc1_gauss(100.0, 2.00, 0.497)
hc1_40  = Hc1_gauss(40.0,  2.00, 0.497)
print(f"  London B_c1(0): dirty/granular (lam_L=220 nm, xi=2.73 nm, 2611.20170) = {hc1_220:.1f} G")
print(f"                  clean hydride  (lam_L=100 nm, xi=2.00 nm)             = {hc1_100:.1f} G")
print(f"                  ultra-clean    (lam_L= 40 nm, xi=2.00 nm)             = {hc1_40:.1f} G")
assert abs(hc1_220 - 166.1) < 0.5

print("\n  Exact London Spherical-Grain Equilibrium Meissner Screening Fraction f_L(r / lambda_L):")
for r_ratio in [0.10, 0.25, 0.50, 1.00, 2.00, 5.00, 10.00]:
    fl = london_sphere_fraction(r_ratio)
    print(f"    r / lambda_L = {r_ratio:5.2f} (r={r_ratio*220:6.1f} nm if lam_L=220 nm): f_L = {fl*100:6.2f}% of bulk Meissner")
r_10pct = float(brentq(lambda x: london_sphere_fraction(x) - 0.10, 0.5, 3.0))
r_50pct = float(brentq(lambda x: london_sphere_fraction(x) - 0.50, 2.0, 8.0))
print(f"    Threshold grain radii: 10% screening requires r >= {r_10pct:.2f} lambda_L; 50% requires r >= {r_50pct:.2f} lambda_L")
assert abs(r_10pct - 1.32) < 0.02 and abs(r_50pct - 4.73) < 0.05

print("\n  Pressure-Dependent DAC NV-ODMR Meissner Window & SQUID Volume Gain (f_screen=0.5, delta_min=10 MHz):")
dac_configs = [
    ("Megabar 150 GPa (LaH9.6 ref)", 150,  60, 10.0, 1.5, 134.0 * 150.0 / 137.0),
    ("Megabar 137 GPa (CeH9 ref)",   137,  60, 10.0, 1.5, 134.0),
    ("Sub-Mbar  90 GPa",              90, 120, 20.0, 3.0, 134.0 *  90.0 / 137.0),
    ("Sub-Mbar  60 GPa",              60, 200, 35.0, 5.0, 134.0 *  60.0 / 137.0),
    ("Low-P DAC 30 GPa",              30, 300, 50.0, 8.0, 134.0 *  30.0 / 137.0),
]
V_ref = np.pi * (10.0 ** 2) * 1.5
for label, P, d_cul, R_um, d_um, pi2 in dac_configs:
    one_m_N = np.pi * d_um / (4.0 * R_um)
    Hp_dirty = one_m_N * hc1_220
    Hp_clean = one_m_N * hc1_100
    Hz_min = nv_min_field_G(pi2, f_screen=0.5, delta_min_MHz=10.0)
    vol_gain = (np.pi * (R_um ** 2) * d_um) / V_ref
    print(f"    {label:28s}: 2Pi_perp={pi2:5.1f} MHz, 1-N={one_m_N:.3f} | Hz_min={Hz_min:5.2f} G | Hp(220/100nm)={Hp_dirty:4.1f}/{Hp_clean:5.1f} G | Win(220/100nm)={Hp_dirty/Hz_min:4.2f}x/{Hp_clean/Hz_min:5.2f}x | SQUID gain={vol_gain:5.1f}x")
    if P == 150:
        assert Hp_dirty / Hz_min < 2.0
    if P == 30:
        assert Hp_clean / Hz_min > 15.0 and vol_gain > 130.0

elapsed = time.perf_counter() - t_start
print("\n" + "=" * 86)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {elapsed:.2f} s")
print("=" * 86)
