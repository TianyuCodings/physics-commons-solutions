#!/usr/bin/env python3
"""
Independent verification suite for PC-004958 (Revision addressing Issue #14976):
Relation between the perturbative Bunch-Davies Wheeler-DeWitt state and the
Hartle-Hawking and Vilenkin wave functions through O(kappa), kappa = 4 pi G / 3.

Uses ONLY Python standard library + numpy + scipy. No network access.
Exit status 0 iff every analytical identity, sign, factor of 2, and numerical
benchmark passes all assertions.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import cmath
import math
import time
from fractions import Fraction
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.special import exp1, gamma, hankel1e, hankel2e, jv, yv

t_start = time.time()

# ==============================================================================
# SHARED EXACT CLOSED-S^3 DE SITTER FUNCTIONS (K = H_0 = 1, hbar = c = 1)
# ==============================================================================

def y_z(n, z):
    z = complex(z)
    return (z ** (n / 2.0)) * ((n - 1) * z - (n + 1)) / (z - 1.0)

def ys_z(n, z):
    z = complex(z)
    return (z ** (-n / 2.0)) * ((n + 1) * z - (n - 1)) / (z - 1.0)

def Om0_z(n, z):
    z = complex(z)
    return n + 2.0 * z * (n - 1) / ((n - 1) * z - (n + 1)) - 2.0 * z / (z - 1.0)

def Q_z(n, z):
    z = complex(z)
    return 8.0 * (z ** (n + 1)) * ((n - 1) * z**2 - (n + 1)) / ((z - 1.0) ** 4)

def g_z(z):
    z = complex(z)
    return ((z - 1.0) ** 4) / (4.0 * z * ((z + 1.0) ** 2))

def cint_radial(func, zf):
    r, _ = quad(lambda s: (func(s * zf) * zf).real, 0.0, 1.0, epsabs=1e-13, epsrel=1e-12, limit=300)
    im, _ = quad(lambda s: (func(s * zf) * zf).imag, 0.0, 1.0, epsabs=1e-13, epsrel=1e-12, limit=300)
    return r + 1j * im

def U12_exact(n, np_, w):
    """Exact closed-form partial-fraction primitive U_{n,n'}^{HH}(w) with stable recurrence."""
    w = complex(w)
    m = n + np_
    p = n * np_
    B4 = -4.0
    B3 = 4.0 * (m - 1)
    B2 = -(4.0 * p - 2.0 * m + 3.0)
    B1 = float(m)
    def I1(M):
        r = np.arange(1, M + 1)
        return np.sum((w ** r) / r) + cmath.log(1.0 - w)
    def Ik(k, mm):
        if k == 1:
            return I1(mm)
        cur = [I1(mm - k + 1 + j) for j in range(k)]
        for kk in range(2, k + 1):
            cur = [(-(w ** (mm - k + kk + j)) / ((w - 1.0) ** (kk - 1))
                    + (mm - k + kk + j) * cur[j]) / (kk - 1)
                   for j in range(k - kk + 1)]
        return cur[0]
    return -(w ** (m + 1)) / (w + 1.0) + B1 * Ik(1, m) + B2 * Ik(2, m) + B3 * Ik(3, m) + B4 * Ik(4, m)

def wdw_hh_single(n, th_f):
    zf = cmath.exp(2j * th_f)
    def dU(w):
        return -4.0 * (w ** (2 * n)) * (((n - 1) * w**2 - (n + 1)) ** 2) / (((w + 1.0) ** 2) * ((w - 1.0) ** 4))
    U = cint_radial(dU, zf)
    yf = y_z(n, zf)
    Gam = U / (yf ** 4)
    N_n = n * (n**2 - 1.0)
    def K(w):
        return (1.5 / N_n) * (ys_z(n, w) / y_z(n, w)) * dU(w) + (0.75 / w) * g_z(w) * Om0_z(n, w) * Q_z(n, w)
    V = -(1.5 / N_n) * (ys_z(n, zf) / yf) * U + cint_radial(K, zf)
    Om1_tilde = V / (yf ** 2)
    Om0 = Om0_z(n, zf)
    Om1_Psi = Om1_tilde - 0.5 * g_z(zf) * (Q_z(n, zf) / (yf ** 2))
    return Om0, Gam, Om1_tilde, Om1_Psi

def wdw_hh_two_mode(n1, n2, th_f):
    zf = cmath.exp(2j * th_f)
    U12 = U12_exact(n1, n2, zf)
    Lam = U12 / (y_z(n1, zf) ** 2 * y_z(n2, zf) ** 2)
    N2 = n2 * (n2**2 - 1.0)
    def K_sp(w):
        t1 = (0.5 / N2) * (-4.0 * (w ** n1) * ((n2 + 1) * w - (n2 - 1))
                           * ((n1 - 1) * w**2 - (n1 + 1)) * ((n2 - 1) * w**2 - (n2 + 1))) / (
             ((n2 - 1) * w - (n2 + 1)) * ((w + 1.0) ** 2) * ((w - 1.0) ** 4))
        t2 = (0.25 / w) * g_z(w) * Om0_z(n2, w) * Q_z(n1, w)
        return t1 + t2
    V12 = -(0.5 / N2) * (ys_z(n2, zf) / y_z(n2, zf)) * U12 + cint_radial(K_sp, zf)
    Om1_1_from_2_tilde = V12 / (y_z(n1, zf) ** 2)
    return Lam, Om1_1_from_2_tilde

def wdw_hh_U_vilenkin(n, z0):
    def dU(w):
        return -4.0 * (w ** (2 * n)) * (((n - 1) * w**2 - (n + 1)) ** 2) / (((w + 1.0) ** 2) * ((w - 1.0) ** 4))
    def seg(a, b):
        r, _ = quad(lambda s: (dU(a + s * (b - a)) * (b - a)).real, 0.0, 1.0, epsabs=1e-13, epsrel=1e-12, limit=300)
        im, _ = quad(lambda s: (dU(a + s * (b - a)) * (b - a)).imag, 0.0, 1.0, epsabs=1e-13, epsrel=1e-12, limit=300)
        return r + 1j * im
    U = seg(0.0, 1j) + seg(1j, z0 + 1j) + seg(z0 + 1j, z0)
    return U, U / (y_z(n, z0) ** 4)


# ==============================================================================
# SUITE 1: PILLAR 1 -- DIRECT O(kappa^1) GRAVITATIONAL PATH INTEGRAL
# ==============================================================================
print("======================================================================")
print("SUITE 1: DIRECT O(kappa^1) GRAVITATIONAL PATH INTEGRAL (HH & VILENKIN)")
print("======================================================================")

def cheb_first_order(K):
    j = np.arange(K + 1)
    x = np.cos(np.pi * j / K)
    t = 0.5 * (1.0 - x)
    c = np.ones(K + 1); c[0] = 2.0; c[-1] = 2.0
    c = c * ((-1.0) ** j)
    X = np.tile(x, (K + 1, 1))
    dX = X.T - X
    D = np.outer(c, 1.0 / c) / (dX + np.eye(K + 1))
    D = D - np.diag(np.sum(D, axis=1))
    return t, -2.0 * D

def cheb_bary_eval(t_nodes, vals, t_eval):
    K = len(t_nodes) - 1
    w = np.ones(K + 1); w[0] = 0.5; w[-1] = 0.5
    w = w * ((-1.0) ** np.arange(K + 1))
    diff = t_eval - t_nodes
    idx = np.argmin(np.abs(diff))
    if abs(diff[idx]) < 1e-14:
        return vals[idx]
    tmp = w / diff
    return np.sum(tmp * vals) / np.sum(tmp)

def solve_1st_order_cheb(modes, tau0, th_f, v_fs, kap, K=64, branch="HH",
                         v_bc="dirichlet", v_robin_gamma=None, v_quartic_gamma_ini=None):
    t, Dt = cheb_first_order(K)
    M = len(modes)
    chi_f = th_f
    chi_0 = -0.5 * np.pi + (1j * tau0 if branch == "HH" else -1j * tau0)
    N0 = chi_f - chi_0
    chi_t = chi_0 + N0 * t
    a0_t = -1.0 / np.sin(chi_t)
    pa0_t = np.cos(chi_t) / (np.sin(chi_t) ** 2)
    a_i = float(a0_t[0].real)
    a_f = float(a0_t[-1].real)
    z_t = np.exp(2j * chi_t)
    z0, zf = z_t[0], z_t[-1]

    v_init, pv_init = [], []
    for n, vf in zip(modes, v_fs):
        yt = np.array([y_z(n, z) for z in z_t])
        if v_bc == "dirichlet":
            yst = np.array([ys_z(n, z) for z in z_t])
            y0, ys0 = y_z(n, z0), ys_z(n, z0)
            yf, ysf = y_z(n, zf), ys_z(n, zf)
            v0 = vf * (yt * ys0 - yst * y0) / (yf * ys0 - ysf * y0)
        else:
            v0 = vf * yt / y_z(n, zf)
        v_init.append(v0)
        pv_init.append((Dt @ v0) / N0)

    blk = K + 1
    n_tot = 2 * (1 + M) * blk + 1
    U = np.zeros(n_tot, dtype=np.complex128)
    U[0:blk] = a0_t
    U[blk:2 * blk] = pa0_t
    for j in range(M):
        U[2 * (j + 1) * blk:(2 * (j + 1) + 1) * blk] = v_init[j]
        U[(2 * (j + 1) + 1) * blk:2 * (j + 2) * blk] = pv_init[j]
    U[-1] = N0
    if v_robin_gamma is None:
        v_robin_gamma = [0j] * M
    if v_quartic_gamma_ini is None:
        v_quartic_gamma_ini = [0j] * M

    def res_jac(U):
        a = U[0:blk]; pa = U[blk:2 * blk]
        vs = [U[2 * (j + 1) * blk:(2 * (j + 1) + 1) * blk] for j in range(M)]
        pvs = [U[(2 * (j + 1) + 1) * blk:2 * (j + 2) * blk] for j in range(M)]
        N = U[-1]
        sum_v2 = sum(v ** 2 for v in vs)
        R = np.zeros(n_tot, dtype=np.complex128)
        J = np.zeros((n_tot, n_tot), dtype=np.complex128)

        R0 = Dt @ a - N * pa
        J[0:blk, 0:blk] = Dt
        J[0:blk, blk:2 * blk] = -N * np.eye(blk)
        J[0:blk, -1] = -pa
        R0[0] = a[0] - a_i
        J[0, :] = 0.0; J[0, 0] = 1.0
        R[0:blk] = R0

        R1 = Dt @ pa + N * (a - 2.0 * a**3 + 2.0 * kap * a * sum_v2)
        J[blk:2 * blk, blk:2 * blk] = Dt
        J[blk:2 * blk, 0:blk] = np.diag(N * (1.0 - 6.0 * a**2 + 2.0 * kap * sum_v2))
        J[blk:2 * blk, -1] = a - 2.0 * a**3 + 2.0 * kap * a * sum_v2
        for j in range(M):
            J[blk:2 * blk, 2 * (j + 1) * blk:(2 * (j + 1) + 1) * blk] = np.diag(4.0 * kap * N * a * vs[j])
        R1[K] = a[K] - a_f
        J[blk + K, :] = 0.0; J[blk + K, K] = 1.0
        R[blk:2 * blk] = R1

        for j, (n, vf) in enumerate(zip(modes, v_fs)):
            rv = slice(2 * (j + 1) * blk, (2 * (j + 1) + 1) * blk)
            rp = slice((2 * (j + 1) + 1) * blk, 2 * (j + 2) * blk)
            v, pv = vs[j], pvs[j]
            Rv = Dt @ v - N * pv
            J[rv, rv] = Dt
            J[rv, rp] = -N * np.eye(blk)
            J[rv, -1] = -pv
            if v_bc == "dirichlet":
                Rv[0] = v[0]
                J[2 * (j + 1) * blk, :] = 0.0; J[2 * (j + 1) * blk, 2 * (j + 1) * blk] = 1.0
            else:
                gam0 = v_robin_gamma[j]; G0 = v_quartic_gamma_ini[j]
                Rv[0] = pv[0] - 1j * gam0 * v[0] - 1j * kap * G0 * (v[0] ** 3)
                J[2 * (j + 1) * blk, :] = 0.0
                J[2 * (j + 1) * blk, 2 * (j + 1) * blk] = -1j * gam0 - 3j * kap * G0 * (v[0] ** 2)
                J[2 * (j + 1) * blk, (2 * (j + 1) + 1) * blk] = 1.0
            R[rv] = Rv

            Rp = Dt @ pv + N * (n**2 - 2.0 * a**2) * v
            J[rp, rp] = Dt
            J[rp, rv] = np.diag(N * (n**2 - 2.0 * a**2))
            J[rp, 0:blk] = np.diag(-4.0 * N * a * v)
            J[rp, -1] = (n**2 - 2.0 * a**2) * v
            Rp[K] = v[K] - vf
            J[(2 * (j + 1) + 1) * blk + K, :] = 0.0
            J[(2 * (j + 1) + 1) * blk + K, 2 * (j + 1) * blk + K] = 1.0
            R[rp] = Rp

        H_v = sum(pvs[j][K] ** 2 + (modes[j] ** 2 - 2.0 * a[K] ** 2) * (vs[j][K] ** 2) for j in range(M))
        R[-1] = pa[K] ** 2 + (a[K] ** 2) * (1.0 - a[K] ** 2) - kap * H_v
        J[-1, K] = 2.0 * a[K] - 4.0 * a[K] ** 3 + 4.0 * kap * a[K] * sum(vs[j][K] ** 2 for j in range(M))
        J[-1, blk + K] = 2.0 * pa[K]
        for j in range(M):
            J[-1, 2 * (j + 1) * blk + K] = -2.0 * kap * (modes[j] ** 2 - 2.0 * a[K] ** 2) * vs[j][K]
            J[-1, (2 * (j + 1) + 1) * blk + K] = -2.0 * kap * pvs[j][K]
        return R, J

    for _ in range(20):
        R, J = res_jac(U)
        nr = np.max(np.abs(R))
        if nr < 1e-13:
            break
        dU = np.linalg.solve(J, -R)
        U += dU
        if np.max(np.abs(dU)) < 1e-14:
            break
    assert nr < 1e-10, f"Chebyshev Newton failed: nr={nr}"
    a = U[0:blk]; pa = U[blk:2 * blk]
    vs = [U[2 * (j + 1) * blk:(2 * (j + 1) + 1) * blk] for j in range(M)]
    pvs = [U[(2 * (j + 1) + 1) * blk:2 * (j + 2) * blk] for j in range(M)]
    N = U[-1]
    return a, pa, vs, pvs, N, [pv[K] for pv in pvs], t, J

def compute_1loop_logpref(a, vs, N, modes, kap, t, J_full):
    M = len(modes)
    dXdN = np.linalg.solve(J_full[:-1, :-1], -J_full[:-1, -1])
    d2SdN2 = (1.0 / (2.0 * kap)) * (J_full[-1, :-1] @ dXdN + J_full[-1, -1])

    D = 1 + M
    def rhs(tau, y_flat):
        Phi = y_flat[:D * D].reshape((D, D))
        dPhi = y_flat[D * D:].reshape((D, D))
        at = cheb_bary_eval(t, a, tau)
        vts = [cheb_bary_eval(t, v, tau) for v in vs]
        sv2 = sum(vt ** 2 for vt in vts)
        Mmat = np.zeros((D, D), dtype=np.complex128)
        Mmat[0, 0] = (N ** 2) * (1.0 - 6.0 * at**2 + 2.0 * kap * sv2)
        for j in range(M):
            Mmat[0, j + 1] = +4.0 * np.sqrt(kap) * (N ** 2) * at * vts[j]
            Mmat[j + 1, 0] = -4.0 * np.sqrt(kap) * (N ** 2) * at * vts[j]
            Mmat[j + 1, j + 1] = (N ** 2) * (modes[j] ** 2 - 2.0 * at**2)
        return np.concatenate([dPhi.ravel(), (-Mmat @ Phi).ravel()])

    y0 = np.concatenate([np.zeros((D, D), dtype=np.complex128).ravel(),
                         np.eye(D, dtype=np.complex128).ravel()])
    sol = solve_ivp(rhs, (0.0, 1.0), y0, method="DOP853", rtol=1e-13, atol=1e-14)
    Phi1 = sol.y[:D * D, -1].reshape((D, D))
    detPhi1 = np.linalg.det(Phi1)
    return -0.5 * cmath.log(d2SdN2) - 0.5 * cmath.log((N ** (1 + M)) * detPhi1)

# 1A-i. Direct verification of Theorem 1.1B: exact all-orders-in-v_f 1-loop WdW transport equation
print("\n[1A-i] Exact All-Modes 1-Loop WdW Transport Identity (Theorem 1.1B):")
def eval_A2_P(af_val, v1_val, v2_val, tau0_tr=2.5, K_tr=56):
    th_eff = -np.arcsin(1.0 / af_val)
    a, pa, vs, pvs, N, _, t_tr, J_tr = solve_1st_order_cheb([2, 3], tau0_tr, th_eff, [v1_val, v2_val], 1.0, K=K_tr)
    lnA = compute_1loop_logpref(a, vs, N, [2, 3], 1.0, t_tr, J_tr)
    return lnA, np.array([pa[-1], pvs[0][-1], pvs[1][-1]])

af0_tr = -1.0 / np.sin(-0.5)
v10_tr, v20_tr = 0.08, 0.06  # large finite amplitudes testing nonlinear backreaction!
h_tr = 1e-4
lnA0_tr, P0_tr = eval_A2_P(af0_tr, v10_tr, v20_tr)
dlnA_tr = np.zeros(3, dtype=complex); dP_tr = np.zeros(3, dtype=complex)
for idx, delta in enumerate([(h_tr, 0, 0), (0, h_tr, 0), (0, 0, h_tr)]):
    lp, Pp = eval_A2_P(af0_tr + delta[0], v10_tr + delta[1], v20_tr + delta[2])
    lm, Pm = eval_A2_P(af0_tr - delta[0], v10_tr - delta[1], v20_tr - delta[2])
    dlnA_tr[idx] = (lp - lm) / (2.0 * h_tr)
    dP_tr[idx] = (Pp[idx] - Pm[idx]) / (2.0 * h_tr)
div_P_tr = np.sum(dP_tr)
tr_res = abs(div_P_tr + 2.0 * np.sum(P0_tr * dlnA_tr)) / abs(div_P_tr)
print(f"  Coupled 2-mode (2,3) at finite (v1={v10_tr}, v2={v20_tr}, kap=1): "
      f"|div(A^2 P)|/(|div P| A^2) = {tr_res:.3e}")
assert tr_res < 1e-7

# 1A-ii. HH direct coupled path-integral (single-mode n=2,3,4 + coupled 2-mode (2,3),(2,4),(3,4))
#        + exact finite-cap z0^(n-1) law & Richardson a0 -> 0^+ extrapolation
print("\n[1A-ii] HH Path Integral (Tree Backreaction + 1-Loop Mixed GY + Exact Finite-Cap Law) vs WdW:")
th_f = -0.5; zf = cmath.exp(2j * th_f); kap_pi = 1.0; vf_tree = 1e-3; vf_1l = 1e-2

def gy_spectator_1d(t_nodes, a_arr, N_val, n_sp):
    def rhs(tau, y):
        at = cheb_bary_eval(t_nodes, a_arr, tau)
        return [y[1], -(N_val ** 2) * (n_sp**2 - 2.0 * at**2) * y[0]]
    sol = solve_ivp(rhs, (0.0, 1.0), [0j, 1.0 + 0j], method="DOP853", rtol=1e-13, atol=1e-14)
    return -0.5 * cmath.log(N_val * sol.y[0, -1])

# Single-mode n=2, 3 (with z0^(n-1) extrapolation) and n=4 (direct tau0=3.0)
saved_n2_1m = {}
for n, taus in [(2, [4.0, 4.5]), (3, [3.0, 3.5])]:
    Om0_w, Gam_w, Om1t_w, Om1P_w = wdw_hh_single(n, th_f)
    yn = y_z(n, zf)
    om1p_list = []
    sp_lists = {nsp: [] for nsp in [2, 3, 4] if nsp != n}
    for tau0 in taus:
        a0, _, v0, _, N0, _, t_n, J0 = solve_1st_order_cheb([n], tau0, th_f, [0.0], kap_pi, K=72)
        a1, _, v1, _, N1, _, _, J1 = solve_1st_order_cheb([n], tau0, th_f, [vf_1l], kap_pi, K=72)
        a2, _, v2, _, N2, _, _, J2 = solve_1st_order_cheb([n], tau0, th_f, [2 * vf_1l], kap_pi, K=72)
        lp0 = compute_1loop_logpref(a0, v0, N0, [n], kap_pi, t_n, J0)
        lp1 = compute_1loop_logpref(a1, v1, N1, [n], kap_pi, t_n, J1)
        lp2 = compute_1loop_logpref(a2, v2, N2, [n], kap_pi, t_n, J2)
        if n == 2:
            saved_n2_1m[tau0] = (lp1 - lp0, lp2 - lp0)
        Om1P_PI = -2.0 * (16.0 * (lp1 - lp0) - (lp2 - lp0)) / (12.0 * kap_pi * vf_1l**2)
        om1p_list.append(Om1P_PI)
        for nsp in sp_lists:
            s0 = gy_spectator_1d(t_n, a0, N0, nsp)
            s1 = gy_spectator_1d(t_n, a1, N1, nsp)
            s2 = gy_spectator_1d(t_n, a2, N2, nsp)
            sp_lists[nsp].append(-2.0 * (16.0 * (s1 - s0) - (s2 - s0)) / (12.0 * kap_pi * vf_1l**2))
        if tau0 == taus[-1]:
            _, _, _, _, _, p1t, _, _ = solve_1st_order_cheb([n], tau0, th_f, [vf_tree], kap_pi, K=72)
            _, _, _, _, _, p2t, _, _ = solve_1st_order_cheb([n], tau0, th_f, [2 * vf_tree], kap_pi, K=72)
            Om0_PI = -1j * (4.0 * p1t[0] - 0.5 * p2t[0]) / (3.0 * vf_tree)
            Gam_PI = -1j * (0.5 * p2t[0] - p1t[0]) / (3.0 * kap_pi * vf_tree**3)
            err_Om0 = abs(Om0_PI - Om0_w)
            err_Gam = abs(Gam_PI - Gam_w) / abs(Gam_w)
            err_Om1P_raw = abs(Om1P_PI - Om1P_w) / abs(Om1P_w)
    zA = (-np.exp(-2.0 * taus[0])) ** (n - 1)
    zB = (-np.exp(-2.0 * taus[1])) ** (n - 1)
    Om1P_ext = (zA * om1p_list[1] - zB * om1p_list[0]) / (zA - zB)
    Om1t_ext = Om1P_ext + 0.5 * g_z(zf) * (Q_z(n, zf) / (yn ** 2))
    err_Om1P_ext = abs(Om1P_ext - Om1P_w) / abs(Om1P_w)
    err_Om1t_ext = abs(Om1t_ext - Om1t_w) / abs(Om1t_w)
    print(f"  Single-mode n={n} (tau0={taus[-1]}, z0^(n-1)-extrap from {taus[0]},{taus[1]}): "
          f"|dOm0|={err_Om0:.2e}, rel|dGam|={err_Gam:.2e}, raw rel|dOm1_Psi|={err_Om1P_raw:.2e}, "
          f"extrap rel|dOm1_Psi|={err_Om1P_ext:.2e}, rel|dOm1_FP|={err_Om1t_ext:.2e}")
    assert err_Om0 < 1e-7 and err_Gam < 1e-6 and err_Om1P_ext < 5e-5 and err_Om1t_ext < 5e-5
    for nsp, vals_sp in sp_lists.items():
        _, Om1_sp_w = wdw_hh_two_mode(n, nsp, th_f)
        # Check exact analytical finite-cap law at tau0=taus[-1]: (y_n^2) * (Om1_PI - Om1_w) / z0^(n-1) == n^2 (n+1)^2 n' / 4
        C_sp_obs = (yn ** 2) * (vals_sp[1] - Om1_sp_w) / zB
        C_sp_pred = 0.25 * (n ** 2) * ((n + 1) ** 2) * nsp
        Om1_sp_ext = (zA * vals_sp[1] - zB * vals_sp[0]) / (zA - zB)
        err_sp_ext = abs(Om1_sp_ext - Om1_sp_w) / abs(Om1_sp_w)
        print(f"    Cross-mode ({n}<-{nsp}): finite-cap C/z0^(n-1)={C_sp_obs.real:+.3f} (exact={C_sp_pred:.2f}), "
              f"extrap rel|dOm1_{n}^({nsp})|={err_sp_ext:.2e}")
        assert abs(C_sp_obs - C_sp_pred) / C_sp_pred < 0.03 and err_sp_ext < 4e-5

# Single-mode n=4 direct check at tau0=3.0 (z0^3 ~ -1.5e-8 already tiny!)
Om0_w4, Gam_w4, Om1t_w4, Om1P_w4 = wdw_hh_single(4, th_f)
a0, _, v0, _, N0, _, t4, J0 = solve_1st_order_cheb([4], 3.0, th_f, [0.0], kap_pi, K=72)
a1, _, v1, _, N1, _, _, J1 = solve_1st_order_cheb([4], 3.0, th_f, [vf_1l], kap_pi, K=72)
a2, _, v2, _, N2, _, _, J2 = solve_1st_order_cheb([4], 3.0, th_f, [2 * vf_1l], kap_pi, K=72)
_, _, _, _, _, p1t4, _, _ = solve_1st_order_cheb([4], 3.0, th_f, [vf_tree], kap_pi, K=72)
_, _, _, _, _, p2t4, _, _ = solve_1st_order_cheb([4], 3.0, th_f, [2 * vf_tree], kap_pi, K=72)
Om0_PI4 = -1j * (4.0 * p1t4[0] - 0.5 * p2t4[0]) / (3.0 * vf_tree)
Gam_PI4 = -1j * (0.5 * p2t4[0] - p1t4[0]) / (3.0 * kap_pi * vf_tree**3)
lp0 = compute_1loop_logpref(a0, v0, N0, [4], kap_pi, t4, J0)
lp1 = compute_1loop_logpref(a1, v1, N1, [4], kap_pi, t4, J1)
lp2 = compute_1loop_logpref(a2, v2, N2, [4], kap_pi, t4, J2)
Om1P_PI4 = -2.0 * (16.0 * (lp1 - lp0) - (lp2 - lp0)) / (12.0 * kap_pi * vf_1l**2)
Om1t_PI4 = Om1P_PI4 + 0.5 * g_z(zf) * (Q_z(4, zf) / (y_z(4, zf) ** 2))
print(f"  Single-mode n=4 (tau0=3.0 direct): |dOm0|={abs(Om0_PI4-Om0_w4):.2e}, "
      f"rel|dGam|={abs(Gam_PI4-Gam_w4)/abs(Gam_w4):.2e}, rel|dOm1_Psi|={abs(Om1P_PI4-Om1P_w4)/abs(Om1P_w4):.2e}, "
      f"rel|dOm1_FP|={abs(Om1t_PI4-Om1t_w4)/abs(Om1t_w4):.2e}")
assert abs(Om0_PI4 - Om0_w4) < 1e-8 and abs(Gam_PI4 - Gam_w4) / abs(Gam_w4) < 1e-6 and abs(Om1P_PI4 - Om1P_w4) / abs(Om1P_w4) < 3e-5

# Full coupled 3x3 Matrix Gel'fand-Yaglom check for (2, 3) (confirming exact block factorization + Lam_23!)
Lam23_w, Om1_2_from_3_w = wdw_hh_two_mode(2, 3, th_f)
om1_23_full = []
for tau0_2m in [4.0, 4.5]:
    a00, _, v00, _, N00, _, t2, J00 = solve_1st_order_cheb([2, 3], tau0_2m, th_f, [0.0, 0.0], kap_pi, K=72)
    a10, _, v10, _, N10, _, _, J10 = solve_1st_order_cheb([2, 3], tau0_2m, th_f, [vf_1l, 0.0], kap_pi, K=72)
    a20, _, v20, _, N20, _, _, J20 = solve_1st_order_cheb([2, 3], tau0_2m, th_f, [2 * vf_1l, 0.0], kap_pi, K=72)
    if tau0_2m == 4.0:
        _, _, _, _, _, p10t, _, _ = solve_1st_order_cheb([2, 3], tau0_2m, th_f, [vf_tree, 0.0], kap_pi, K=72)
        _, _, _, _, _, p11t, _, _ = solve_1st_order_cheb([2, 3], tau0_2m, th_f, [vf_tree, vf_tree], kap_pi, K=72)
        Lam23_PI = -1j * (p11t[0] - p10t[0]) / (kap_pi * vf_tree * vf_tree**2)
        err_Lam23 = abs(Lam23_PI - Lam23_w) / abs(Lam23_w)
    lp00_2m = compute_1loop_logpref(a00, v00, N00, [2, 3], kap_pi, t2, J00)
    d1_2m = compute_1loop_logpref(a10, v10, N10, [2, 3], kap_pi, t2, J10) - lp00_2m
    d2_2m = compute_1loop_logpref(a20, v20, N20, [2, 3], kap_pi, t2, J20) - lp00_2m
    d1_1m, d2_1m = saved_n2_1m[tau0_2m]
    om1_23_full.append(-2.0 * ((16.0 * (d1_2m - d1_1m) - (d2_2m - d2_1m)) / 12.0) / (kap_pi * vf_1l**2))
zA23, zB23 = -np.exp(-8.0), -np.exp(-9.0)
raw_err_23 = abs(om1_23_full[0] - Om1_2_from_3_w) / abs(Om1_2_from_3_w)
pred_raw_23 = abs(27.0 * zA23 / (y_z(2, zf) ** 2)) / abs(Om1_2_from_3_w)
ext_23 = (zA23 * om1_23_full[1] - zB23 * om1_23_full[0]) / (zA23 - zB23)
ext_err_23 = abs(ext_23 - Om1_2_from_3_w) / abs(Om1_2_from_3_w)
print(f"  Full coupled 3x3 GY (2,3): rel|dLam_23|={err_Lam23:.2e}, "
      f"raw(tau0=4.0) rel|dOm1_2^(3)|={raw_err_23:.2e} (exact 27*z0/y2^2 pred={pred_raw_23:.2e}), "
      f"extrap(4.0,4.5) rel|dOm1_2^(3)|={ext_err_23:.2e}")
assert err_Lam23 < 5e-6 and ext_err_23 < 6e-5

# 1B. Finite-c covariant boundary action (2610.39965) bridge
print("\n[1B] Finite-c Covariant Boundary Action Map (2610.39965 Eqs. 57 & 86):")
for ch2 in [1e-2, 1e-3, 1e-4]:
    q0_hat = 0.5 * (1.0 - np.sqrt(1.0 - 16.0 * ch2))
    tau0_sad = np.sqrt(1.0 - q0_hat)
    z0_ex = -(1.0 - tau0_sad) / (1.0 + tau0_sad)
    z0_ser = -ch2 - 6.0 * (ch2 ** 2)
    rel = abs(z0_ex - z0_ser) / abs(z0_ex)
    print(f"  c H0^2={ch2:.0e}: z0={z0_ex:+.10e}, series={z0_ser:+.10e}, rel_err={rel:.2e}")
    assert rel < 6e-3 * (ch2 / 1e-2) ** 2 + 1e-12

# 1C. Exact analysis of 1808.02032 Appendix A (Eqs. A.13-A.18 / PRD Eqs. 96-101) & Obstruction 1
print("\n[1C] Exact Resolution of 1808.02032 Appendix A & Vilenkin-Yamada Obstruction 1:")
def phi_m(n, tau):
    return 0.5 * (n + 1) * np.exp(-(n - 1) * tau) + 0.5 * (n - 1) * np.exp(-(n + 1) * tau)
def dphi_m(n, tau):
    return -0.5 * (n + 1) * (n - 1) * np.exp(-(n - 1) * tau) - 0.5 * (n - 1) * (n + 1) * np.exp(-(n + 1) * tau)
def ddphi_m(n, tau):
    return 0.5 * (n + 1) * ((n - 1) ** 2) * np.exp(-(n - 1) * tau) + 0.5 * (n - 1) * ((n + 1) ** 2) * np.exp(-(n + 1) * tau)
def phi_p(n, tau):
    return 0.5 * (n - 1) * np.exp((n + 1) * tau) + 0.5 * (n + 1) * np.exp((n - 1) * tau)
def dphi_p(n, tau):
    return 0.5 * (n - 1) * (n + 1) * np.exp((n + 1) * tau) + 0.5 * (n + 1) * (n - 1) * np.exp((n - 1) * tau)
def ddphi_p(n, tau):
    return 0.5 * (n - 1) * ((n + 1) ** 2) * np.exp((n + 1) * tau) + 0.5 * (n + 1) * ((n - 1) ** 2) * np.exp((n - 1) * tau)

# Verify exact two-exponential mode solutions and non-cancellation of 1808.02032 Eq. (A.13)-(A.14) boundary action
tau_chk = -0.7; tau0_bd = -4.0; a0_bd = 1.0 / np.cosh(tau0_bd)
for n in [2, 3, 4]:
    ode_m = abs(ddphi_m(n, tau_chk) - 2.0 * np.tanh(tau_chk) * dphi_m(n, tau_chk) - (n**2 - 1) * phi_m(n, tau_chk))
    ode_p = abs(ddphi_p(n, tau_chk) - 2.0 * np.tanh(tau_chk) * dphi_p(n, tau_chk) - (n**2 - 1) * phi_p(n, tau_chk))
    rob_res = dphi_m(n, tau0_bd) + (n + 1) * phi_m(n, tau0_bd)
    rob_ex = (n + 1) * np.exp(-(n - 1) * tau0_bd)
    iS_B0 = -0.5 * (a0_bd ** 2) * phi_m(n, tau0_bd) * rob_res
    iS_B0_as = -(n**2 - 1) * np.exp(-2.0 * (n - 1) * tau0_bd)
    assert ode_m < 1e-12 and ode_p < 1e-12 and abs(rob_res - rob_ex) / rob_ex < 1e-11
    assert abs(iS_B0 / iS_B0_as - 1.0) < 2e-3
    print(f"  n={n} (tau0={tau0_bd}): (d_tau+n+1)phi^- == (n+1)e^(-(n-1)tau) (rel={abs(rob_res-rob_ex)/rob_ex:.1e}), "
          f"iS_B0[phi^-]={iS_B0:+.4e} vs -(n^2-1)e^(-2(n-1)tau0)={iS_B0_as:+.4e}")

# Exact Gaussian path integral of 1808.02032 Eqs. (A.17)-(A.18) [PRD Eqs. (100)-(101)]
def vy_exact_gaussian_pi(n, tau0, tau1, gamma_tilde=None):
    a0 = 1.0 / np.cosh(tau0); a1 = 1.0 / np.cosh(tau1)
    M = np.array([[phi_m(n, tau0), phi_p(n, tau0)],
                  [phi_m(n, tau1), phi_p(n, tau1)]], dtype=np.complex128)
    AB0 = np.linalg.solve(M, [1.0, 0.0])
    AB1 = np.linalg.solve(M, [0.0, 1.0])
    d0_0 = AB0[0] * dphi_m(n, tau0) + AB0[1] * dphi_p(n, tau0)
    d0_1 = AB0[0] * dphi_m(n, tau1) + AB0[1] * dphi_p(n, tau1)
    d1_0 = AB1[0] * dphi_m(n, tau0) + AB1[1] * dphi_p(n, tau0)
    d1_1 = AB1[0] * dphi_m(n, tau1) + AB1[1] * dphi_p(n, tau1)
    gt = float(n + 1) if gamma_tilde is None else gamma_tilde
    alpha0 = (a0 ** 2) * (d0_0 + gt)
    gamma0 = -(a1 ** 2) * d1_1
    beta0 = 0.5 * ((a1 ** 2) * d0_1 - (a0 ** 2) * d1_0)
    return alpha0, gamma0 - (beta0 ** 2) / alpha0

tau1_ub = -0.5; a1_ub = 1.0 / np.cosh(tau1_ub)
tau1_lor = -1j * (th_f + 0.5 * np.pi); a1_lor = (1.0 / np.cosh(tau1_lor)).real
for n in [2, 3]:
    R_wdw_ub = -(a1_ub ** 2) * dphi_m(n, tau1_ub) / phi_m(n, tau1_ub)
    R_anti_ub = -(a1_ub ** 2) * dphi_p(n, tau1_ub) / phi_p(n, tau1_ub)
    al_ub, R_pi_ub = vy_exact_gaussian_pi(n, -6.0, tau1_ub)
    R_wdw_L = -(a1_lor ** 2) * dphi_m(n, tau1_lor) / phi_m(n, tau1_lor)
    R_anti_L = -(a1_lor ** 2) * dphi_p(n, tau1_lor) / phi_p(n, tau1_lor)
    al_L, R_pi_L = vy_exact_gaussian_pi(n, -6.0, tau1_lor)
    # Also check exact tuned width gamma_tilde = -dphi_m(tau0)/phi_m(tau0): alpha0_tuned < 0 under barrier!
    al_tuned, R_pi_tuned = vy_exact_gaussian_pi(n, -2.5, tau1_ub, gamma_tilde=-dphi_m(n, -2.5) / phi_m(n, -2.5))
    print(f"  Eq.(A.18) PI n={n} (tau0=-6): under-barrier alpha0={al_ub.real:+.3e}>0, "
          f"R_PI={R_pi_ub.real:+.6f} -> R_anti={R_anti_ub.real:+.6f} (vs R_WDW={R_wdw_ub.real:+.6f}) | "
          f"Lorentzian |R_PI-R_anti|={abs(R_pi_L-R_anti_L):.2e} | tuned(tau0=-2.5) alpha0={al_tuned.real:+.3e}<0 (|R-R_WDW|={abs(R_pi_tuned-R_wdw_ub):.1e})")
    assert al_ub.real > 0 and abs(R_pi_ub - R_anti_ub) < 2e-4 and abs(R_pi_L - R_anti_L) < 1e-4
    assert al_tuned.real < 0 and abs(R_pi_tuned - R_wdw_ub) < 1e-9

# Asymptotic c2/c1 divergence check for n = 2, 3, 4, 5
tau0_ob1 = 6.0; z0_ob1 = -np.exp(2.0 * tau0_ob1); a0_ob1 = 1.0 / np.cosh(tau0_ob1)
for n in [2, 3, 4, 5]:
    dlog_y = 1j * Om0_z(n, z0_ob1)
    dlog_ys = 1j * (-n + 2.0 * z0_ob1 * (n + 1) / ((n + 1) * z0_ob1 - (n - 1)) - 2.0 * z0_ob1 / (z0_ob1 - 1.0))
    r_const = -(y_z(n, z0_ob1) / ys_z(n, z0_ob1)) * (dlog_y - 1j * n) / (dlog_ys - 1j * n)
    as_const = ((-1) ** (n - 1)) * (2.0 / (n * (n + 1))) * ((4.0 / a0_ob1**2) ** (n - 1))
    gam_vy = (n + 1) - np.tanh(tau0_ob1)
    r_vy = -(y_z(n, z0_ob1) / ys_z(n, z0_ob1)) * (dlog_y - 1j * gam_vy) / (dlog_ys - 1j * gam_vy)
    as_vy = ((-1) ** (n - 1)) * (1.0 / n) * ((4.0 / a0_ob1**2) ** (n - 1))
    print(f"  n={n} c2/c1 asymp: const(gam=n) ratio={abs(r_const/as_const):.7f} | VY-Eq(A.18) ratio={abs(r_vy/as_vy):.7f}")
    assert abs(r_const / as_const - 1.0) < 1e-4 and abs(r_vy / as_vy - 1.0) < 1e-4

# 1D. Vilenkin-Yamada Obstruction 2 (O(kappa^1)) direct nonlinear path integral + exact counterterm
print("\n[1D] Vilenkin-Yamada Obstruction 2 (O(kappa^1)) Direct Nonlinear Path Integral:")
kap_v = 1e-4
for (n, tau0_v, vf_v) in [(2, 1.5, 1e-3), (2, 2.0, 1e-3), (3, 1.5, 1e-3)]:
    Om0_w, Gam_w, _, _ = wdw_hh_single(n, th_f)
    chi_0 = -0.5 * np.pi - 1j * tau0_v
    z0_v = cmath.exp(2j * chi_0)
    gam_ex = Om0_z(n, z0_v)
    U_z0, Gam_HH_z0 = wdw_hh_U_vilenkin(n, z0_v)
    _, _, _, _, _, p1v, _, _ = solve_1st_order_cheb([n], tau0_v, th_f, [vf_v], kap_v, K=64, branch="V",
                                                    v_bc="robin", v_robin_gamma=[gam_ex], v_quartic_gamma_ini=[0.0])
    _, _, _, _, _, p2v, _, _ = solve_1st_order_cheb([n], tau0_v, th_f, [2 * vf_v], kap_v, K=64, branch="V",
                                                    v_bc="robin", v_robin_gamma=[gam_ex], v_quartic_gamma_ini=[0.0])
    Om0_V = -1j * (4.0 * p1v[0] - 0.5 * p2v[0]) / (3.0 * vf_v)
    Gam_V = -1j * (0.5 * p2v[0] - p1v[0]) / (3.0 * kap_v * vf_v**3)
    C_Gam_PI = (Gam_V - Gam_w) * (y_z(n, zf) ** 4)
    rel_CG = abs(C_Gam_PI + U_z0) / abs(U_z0)
    print(f"  n={n}, tau0={tau0_v}: |dOm0_V|={abs(Om0_V-Om0_w):.2e}, C_Gam_PI={C_Gam_PI.real:+.6e}, "
          f"-U(z0)={-U_z0.real:+.6e}, rel_err={rel_CG:.2e}")
    assert abs(Om0_V - Om0_w) < 1e-9 and rel_CG < 5e-5

n_ct, tau0_ct, vf_ct = 2, 1.5, 1e-2
_, Gam_w2, _, _ = wdw_hh_single(n_ct, th_f)
z0_ct = cmath.exp(2j * (-0.5 * np.pi - 1j * tau0_ct))
_, Gam_HH_z0_ct = wdw_hh_U_vilenkin(n_ct, z0_ct)
_, _, _, _, _, p1c, _, _ = solve_1st_order_cheb([n_ct], tau0_ct, th_f, [vf_ct], kap_v, K=64, branch="V",
                                                v_bc="robin", v_robin_gamma=[Om0_z(n_ct, z0_ct)],
                                                v_quartic_gamma_ini=[Gam_HH_z0_ct])
_, _, _, _, _, p2c, _, _ = solve_1st_order_cheb([n_ct], tau0_ct, th_f, [2 * vf_ct], kap_v, K=64, branch="V",
                                                v_bc="robin", v_robin_gamma=[Om0_z(n_ct, z0_ct)],
                                                v_quartic_gamma_ini=[Gam_HH_z0_ct])
Gam_Vc = -1j * (0.5 * p2c[0] - p1c[0]) / (3.0 * kap_v * vf_ct**3)
rel_ct = abs(Gam_Vc - Gam_w2) / abs(Gam_w2)
print(f"  Counterterm restoration (n=2, tau0=1.5, Gamma_ini=Gamma_HH(z0)): rel|Gam_V - Gam_HH|={rel_ct:.2e}")
assert rel_ct < 1e-3

tau0_as = 5.0; z0_as = -np.exp(2.0 * tau0_as); a0_as = 1.0 / np.cosh(tau0_as)
ratios_as = []
for n in [2, 3, 4]:
    U_as, _ = wdw_hh_U_vilenkin(n, z0_as)
    pred_as = (4.0 * ((n - 1) ** 2) / (2 * n - 1.0)) * ((4.0 / a0_as**2) ** (2 * n - 1))
    ratio = U_as.real / pred_as
    ratios_as.append(f"n={n}:{ratio:.6f}")
    assert abs(ratio - 1.0) < 1e-3 and abs(U_as.imag) / abs(U_as.real) < 1e-9
print("  Asymptotic blow-up C_Gam^V(a0) ratios at tau0=5.0:", ", ".join(ratios_as))
def dU_cross_23(w):
    return -4.0 * (w ** 5) * (w**2 - 3.0) * (2.0 * w**2 - 4.0) / (((w + 1.0) ** 2) * ((w - 1.0) ** 4))
def seg_c(a, b):
    r, _ = quad(lambda s: (dU_cross_23(a + s * (b - a)) * (b - a)).real, 0.0, 1.0, epsabs=1e-13, epsrel=1e-12, limit=300)
    im, _ = quad(lambda s: (dU_cross_23(a + s * (b - a)) * (b - a)).imag, 0.0, 1.0, epsabs=1e-13, epsrel=1e-12, limit=300)
    return r + 1j * im
U23_as = seg_c(0.0, 1j) + seg_c(1j, z0_as + 1j) + seg_c(z0_as + 1j, z0_as)
pred_23_as = ((-1) ** (2 + 3)) * (4.0 * 1.0 * 2.0 / 4.0) * ((4.0 / a0_as**2) ** 4)
ratio_23 = U23_as.real / pred_23_as
print(f"  Asymptotic cross-mode blow-up C_Lam23^V(a0) = -U_23(z0) ratio at tau0=5.0: {ratio_23:.6f} (Im/Re={abs(U23_as.imag/U23_as.real):.1e})")
assert abs(ratio_23 - 1.0) < 1e-3 and abs(U23_as.imag / U23_as.real) < 1e-9


# ==============================================================================
# SUITE 2: PILLAR 2 -- COUPLED MULTI-MODE UNITARY FP HIERARCHY & CLOSURE
# ==============================================================================
print("\n======================================================================")
print("SUITE 2: COUPLED MULTI-MODE UNITARY FP HIERARCHY & ALGEBRAIC CLOSURE")
print("======================================================================")

# 2A. Exact 2-mode Gauss-Hermite correlators & FP unitarity conservation
print("\n[2A] Two-Mode Connected 4-pt Correlator, Variance Shift & FP Unitarity:")
th_2m = -0.35; zf_2m = cmath.exp(2j * th_2m)
Om0_2, Gam_2, Om1_2_self, _ = wdw_hh_single(2, th_2m)
Om0_3, Gam_3, Om1_3_self, _ = wdw_hh_single(3, th_2m)
Lam_23, Om1_2_from_3 = wdw_hh_two_mode(2, 3, th_2m)
_, Om1_3_from_2 = wdw_hh_two_mode(3, 2, th_2m)
Om1_2_tot = Om1_2_self + Om1_2_from_3
Om1_3_tot = Om1_3_self + Om1_3_from_2

kap_q = 1e-5
u1, u2 = Om0_2.real, Om0_3.real
xg, wg = np.polynomial.hermite.hermgauss(24)
V1, V2 = np.meshgrid(xg / np.sqrt(u1), xg / np.sqrt(u2), indexing="ij")
W2D = np.outer(wg, wg)
f_pert = np.exp(-kap_q * (Om1_2_tot.real * V1**2 + Om1_3_tot.real * V2**2)
                - 0.5 * kap_q * (Gam_2.real * V1**4 + Gam_3.real * V2**4)
                - kap_q * Lam_23.real * (V1**2) * (V2**2))
Z = np.sum(W2D * f_pert)
ev1_2 = np.sum(W2D * f_pert * V1**2) / Z
ev2_2 = np.sum(W2D * f_pert * V2**2) / Z
ev12 = np.sum(W2D * f_pert * (V1**2) * (V2**2)) / Z
C23_num = (ev12 - ev1_2 * ev2_2) / ((0.5 / u1) * (0.5 / u2))
C23_th = -kap_q * Lam_23.real / (u1 * u2)
d1_num = (ev1_2 / (0.5 / u1) - 1.0) / kap_q
d1_th = -Om1_2_tot.real / u1 - 1.5 * Gam_2.real / (u1 ** 2) - Lam_23.real / (2.0 * u1 * u2)
print(f"  Connected 4-pt C_23/kap: Gauss-Hermite={C23_num/kap_q:+.10f} vs analytic={C23_th/kap_q:+.10f} "
      f"(rel={abs(C23_num-C23_th)/abs(C23_th):.2e})")
print(f"  2-mode variance delta_2: Gauss-Hermite={d1_num:+.10f} vs analytic={d1_th:+.10f} "
      f"(rel={abs(d1_num-d1_th)/abs(d1_th):.2e})")
assert abs(C23_num - C23_th) / abs(C23_th) < 1e-4 and abs(d1_num - d1_th) / abs(d1_th) < 1e-4

h_th = 1e-6
def two_mode_state_coeffs(th):
    zf_l = cmath.exp(2j * th)
    o1, g1, o1s, _ = wdw_hh_single(2, th)
    o2, g2, o2s, _ = wdw_hh_single(3, th)
    l12, o1c = wdw_hh_two_mode(2, 3, th)
    _, o2c = wdw_hh_two_mode(3, 2, th)
    return o1, o2, g1, g2, l12, o1s + o1c, o2s + o2c, g_z(zf_l), 4.0 - 2.0 / (np.sin(th) ** 2), 9.0 - 2.0 / (np.sin(th) ** 2)

c0 = two_mode_state_coeffs(th_2m)
cp = two_mode_state_coeffs(th_2m + h_th)
cm = two_mode_state_coeffs(th_2m - h_th)
o1, o2, g1, g2, l12, O1, O2, gval, w1s, w2s = c0
do1, do2, dg1, dg2, dl12, dO1, dO2 = [(cp[i] - cm[i]) / (2.0 * h_th) for i in range(7)]
res_L = 1j * dl12 - 2.0 * (o1 + o2) * l12 - 0.5 * gval * (o1**2 - w1s) * (o2**2 - w2s)
res_O1 = 1j * dO1 - 2.0 * o1 * O1 + 3.0 * g1 + l12 + 1.5 * gval * o1 * (o1**2 - w1s) + 0.5 * gval * o2 * (o1**2 - w1s)
res_O2 = 1j * dO2 - 2.0 * o2 * O2 + 3.0 * g2 + l12 + 1.5 * gval * o2 * (o2**2 - w2s) + 0.5 * gval * o1 * (o2**2 - w2s)
d_lnN2_kap0 = 2.0 * (0.5 * (o1 + o2)).imag
d_lnN2_kap1 = 2.0 * (0.5 * (O1 + O2) - 0.5 * gval * (0.25 * (o1 + o2) ** 2 + 0.5 * (o1**2 - w1s) + 0.5 * (o2**2 - w2s))).imag
def log_int_kap(c):
    oo1, oo2, gg1, gg2, ll12, OO1, OO2 = c[:7]
    uu1, uu2 = oo1.real, oo2.real
    l0 = -0.5 * np.log(uu1 * uu2)
    l1 = -0.5 * (OO1.real / uu1 + OO2.real / uu2) - 0.375 * (gg1.real / uu1**2 + gg2.real / uu2**2) - 0.25 * ll12.real / (uu1 * uu2)
    return l0, l1
l0p, l1p = log_int_kap(cp); l0m, l1m = log_int_kap(cm)
d_Z_kap0 = d_lnN2_kap0 + (l0p - l0m) / (2.0 * h_th)
d_Z_kap1 = d_lnN2_kap1 + (l1p - l1m) / (2.0 * h_th)
print(f"  2-mode coupled ODE residuals: |res_Lam|={abs(res_L):.2e}, |res_Om1_1|={abs(res_O1):.2e}, |res_Om1_2|={abs(res_O2):.2e}")
print(f"  2-mode FP norm conservation d(ln Z)/dtheta: O(kap^0)={abs(d_Z_kap0):.2e}, O(kap^1)={abs(d_Z_kap1):.2e}")
assert max(abs(res_L), abs(res_O1), abs(res_O2)) < 1e-8 and abs(d_Z_kap0) < 1e-9 and abs(d_Z_kap1) < 1e-8

# 2B. Exact Fraction partial-fraction & late-time Re(Lambda_{n,n'}^HH)/theta^4 for ALL 45 pairs 2<=n<=n'<=10
print("\n[2B] Exact Rational Late-Time Re(Lambda_{n,n'}^HH)/theta^4 (45 pairs) & Flat Limit:")
def H_frac(m):
    return sum((Fraction(1, r) for r in range(1, m + 1)), Fraction(0))

def exact_S_r(m, r):
    return sum((Fraction(((-1) ** j) * math.comb(m, j), j - r) for j in range(m + 1) if j != r), Fraction(0))

def exact_R_nn(n, np_):
    m = n + np_; p = n * np_
    B4 = Fraction(-4); B3 = Fraction(4 * (m - 1)); B2 = Fraction(-(4 * p - 2 * m + 3)); B1 = Fraction(m)
    A_m3 = B4 / 3
    A_m2 = -Fraction(m, 2) * B4 - B3 / 2
    A_m1 = Fraction(m * (m - 1), 2) * B4 + m * B3 + B2
    A_0 = Fraction(-1, 2) + sum(((-1) ** k) * Bk * exact_S_r(m, k - 1)
                                for k, Bk in [(1, B1), (2, B2), (3, B3), (4, B4)])
    U_m3 = A_m3 * Fraction(1, 8)
    U_m2 = A_m3 * Fraction(3, 8) + A_m2 * Fraction(1, 4)
    U_0 = A_m3 * Fraction(3, 8) + A_m2 * Fraction(5, 12) + A_m1 * Fraction(1, 2) + A_0
    c_2 = Fraction(n**2 + np_**2) - Fraction(4, 3)
    c_3 = -Fraction(2, 3) * (n * (n**2 - 1) + np_ * (np_**2 - 1))
    return U_0 + c_2 * U_m2 + c_3 * U_m3

for n in range(2, 11):
    for np_ in range(n, 11):
        m = n + np_; p = n * np_
        Clog = Fraction(4, 3) * (n * (n**2 - 1) + np_ * (np_**2 - 1))
        R_poly = (Fraction(2, 3) + Fraction(7, 3) * m - Fraction(2, 3) * m**2 + Fraction(2) * p
                  - Fraction(5, 3) * m**3 + Fraction(11, 3) * m * p)
        assert exact_R_nn(n, np_) == Clog * H_frac(m) + R_poly
print("  Exact Fraction match across ALL 45 pairs 2<=n<=n'<=10: PASS (zero remainder)!")

def Lam_flat_closed(k1, k2, chi):
    s = k1 + k2; p = k1 * k2
    U = (cmath.exp(2j * s * chi) * (1j / (6.0 * chi**3) + s / (3.0 * chi**2) + 1j * (2.0 * s**2 / 3.0 - 2.0 * p) / chi)
         - (4.0 / 3.0) * (k1**3 + k2**3) * exp1(-2j * s * chi)) / (k1**2 * k2**2)
    y1 = cmath.exp(1j * k1 * chi) * (1.0 + 1j / (k1 * chi))
    y2 = cmath.exp(1j * k2 * chi) * (1.0 + 1j / (k2 * chi))
    return U / (y1**2 * y2**2)

for (k1, k2) in [(1.0, 1.0), (1.0, 1.7), (0.8, 2.3)]:
    chi0 = -0.37; h_fd = 1e-6
    L0 = Lam_flat_closed(k1, k2, chi0)
    dL = (Lam_flat_closed(k1, k2, chi0 + h_fd) - Lam_flat_closed(k1, k2, chi0 - h_fd)) / (2.0 * h_fd)
    Om1 = (k1**3 * chi0**2 + 1j / chi0) / (1.0 + k1**2 * chi0**2)
    Om2 = (k2**3 * chi0**2 + 1j / chi0) / (1.0 + k2**2 * chi0**2)
    res = 1j * dL - 2.0 * (Om1 + Om2) * L0 - 0.5 * (chi0**4) * (Om1**2 - (k1**2 - 2.0 / chi0**2)) * (Om2**2 - (k2**2 - 2.0 / chi0**2))
    chi_lt = -1e-5; s = k1 + k2; p = k1 * k2
    val_lt = Lam_flat_closed(k1, k2, chi_lt).real / (chi_lt ** 4)
    as_lt = (4.0 / 3.0) * (k1**3 + k2**3) * (np.euler_gamma + np.log(-2.0 * s * chi_lt)) - (5.0 / 3.0) * s**3 + (11.0 / 3.0) * s * p
    assert abs(res) < 1e-8 and abs(val_lt - as_lt) / abs(as_lt) < 1e-7
print("  Flat-dS closed-form Lambda_{k1,k2}^{BD}(chi) ODE residual <1e-8 & late-time rel_err <1e-7: PASS!")

# 2C. Exact Three-Term Algebraic Closure Identity on S^3 & Universal Slow-Roll Mean-Field Theorem
print("\n[2C] Exact Three-Term Algebraic Closure on S^3 & Universal Slow-Roll Mean-Field Theorem:")
n_probe = 2; u_probe = Om0_z(n_probe, zf_2m).real
a2_w = lambda w: -4.0 * w / ((w - 1.0) ** 2)
c1_ct = -(cint_radial(lambda w: (0.25 / w) * g_z(w) * Q_z(n_probe, w), zf_2m) / (y_z(n_probe, zf_2m) ** 2)).real / u_probe
cm1_ct = -(cint_radial(lambda w: (0.25 / w) * g_z(w) * (-a2_w(w)) * Q_z(n_probe, w), zf_2m) / (y_z(n_probe, zf_2m) ** 2)).real / u_probe
cm3_ct = -(cint_radial(lambda w: (0.25 / w) * g_z(w) * (-0.5 * a2_w(w) ** 2) * Q_z(n_probe, w), zf_2m) / (y_z(n_probe, zf_2m) ** 2)).real / u_probe
max_ct_err = 0.0
for np_ in [2, 3, 4, 5, 7, 10, 20, 50]:
    Lam_sp, Om1_sp = wdw_hh_two_mode(n_probe, np_, th_2m)
    u_sp = Om0_z(np_, zf_2m).real
    d_sp = -Om1_sp.real / u_probe - Lam_sp.real / (2.0 * u_probe * u_sp)
    d_pred = c1_ct * np_ + cm1_ct / np_ + cm3_ct / (np_ * (np_**2 - 1.0))
    max_ct_err = max(max_ct_err, abs(d_sp - d_pred))
    a_val = -1.0 / np.sin(th_2m)
    om_np = Om0_z(np_, zf_2m)
    E0_num = (abs(om_np) ** 2 + (np_**2 - 2.0 * a_val**2)) / (4.0 * om_np.real)
    E0_ex = 0.5 * (np_ - (a_val**2) / np_ - (a_val**4) / (2.0 * np_ * (np_**2 - 1.0)))
    assert abs(E0_num - E0_ex) < 1e-13
print(f"  Exact 3-term algebraic closure max |delta_{{2<-n'}} - (c1 n' + c_-1/n' + c_-3/(n'(n'^2-1)))| "
      f"(n'=2..50): {max_ct_err:.2e}")
assert max_ct_err < 1e-14

# Verify physical (covariant) cutoff n_max(a) = a * Lam_phys scaling on de Sitter:
# quartic (t0) and quadratic (t2) scale as a^4, while logarithmic (t4) scales as a^4 * ln(a * Lam_phys) (trace anomaly).
Lam_phys = 400.0
a_test1, a_test2 = 2.0, 5.0
def uv_terms_phys(a_v):
    Nmax = int(round(a_v * Lam_phys))
    ns_arr = np.arange(2, Nmax + 1, dtype=float)
    g_deg = ns_arr ** 2  # scalar S^3 degeneracy
    t0 = np.sum(g_deg * 0.5 * ns_arr)
    t2 = np.sum(g_deg * (-0.5 * (a_v**2) / ns_arr))
    t4 = np.sum(g_deg * (-0.25 * (a_v**4) / (ns_arr * (ns_arr**2 - 1.0))))
    return t0 / (a_v**4), t2 / (a_v**4), t4 / (a_v**4 * np.log(a_v * Lam_phys))
u_a1, u_a2 = uv_terms_phys(a_test1), uv_terms_phys(a_test2)
print(f"  Physical-cutoff scaling (a={a_test1} vs a={a_test2}): "
      f"quartic E0/a^4={u_a1[0]:.2e} vs {u_a2[0]:.2e} (rel={abs(u_a1[0]-u_a2[0])/u_a1[0]:.2e}), "
      f"quadratic E2/a^4={u_a1[1]:.2e} vs {u_a2[1]:.2e} (rel={abs(u_a1[1]-u_a2[1])/abs(u_a1[1]):.2e}), "
      f"log E4/(a^4 ln(a Lam))={u_a1[2]:.4f} vs {u_a2[2]:.4f} (asymp -0.2500)")
assert abs(u_a1[0] - u_a2[0]) / abs(u_a1[0]) < 3e-3 and abs(u_a1[1] - u_a2[1]) / abs(u_a1[1]) < 3e-3
assert abs(u_a1[2] + 0.25) < 0.03 and abs(u_a2[2] + 0.25) < 0.03 and abs(u_a2[2] + 0.25) < abs(u_a1[2] + 0.25)

# Universal Mean-Field Factorization verified in slow-roll scalar-tensor coupled ODE
def y_k(nu, k, x):
    z = -k * complex(x)
    return (1.0 / np.sqrt(k)) * cmath.exp(1j * k * x) * cmath.sqrt(0.5 * np.pi * z) * cmath.exp(-0.5j * np.pi * (nu + 0.5)) * hankel2e(nu, z)

def dy_k(nu, k, x):
    z = -k * complex(x)
    pref = np.sqrt(k) * cmath.exp(1j * k * x) * cmath.sqrt(0.5 * np.pi * z) * cmath.exp(-0.5j * np.pi * (nu + 0.5))
    return -pref * (((nu + 0.5) / z) * hankel2e(nu, z) - hankel2e(nu + 1.0, z))

def yt_k(nu, k, x):
    z = -k * complex(x)
    return (1.0 / np.sqrt(k)) * cmath.exp(-1j * k * x) * cmath.sqrt(0.5 * np.pi * z) * cmath.exp(+0.5j * np.pi * (nu + 0.5)) * hankel1e(nu, z)

def dyt_k(nu, k, x):
    z = -k * complex(x)
    pref = np.sqrt(k) * cmath.exp(-1j * k * x) * cmath.sqrt(0.5 * np.pi * z) * cmath.exp(+0.5j * np.pi * (nu + 0.5))
    return -pref * (((nu + 0.5) / z) * hankel1e(nu, z) - hankel1e(nu + 1.0, z))

nu1, k1, nu2, k2, ag_mf, xf_mf = 1.53, 1.0, 1.57, 1.4, 0.06, -0.15
def rhs_mf(x, Y):
    Lam, Om1, Imf = Y
    o1 = -1j * dy_k(nu1, k1, x) / y_k(nu1, k1, x)
    o2 = -1j * dy_k(nu2, k2, x) / y_k(nu2, k2, x)
    w1 = k1**2 - (nu1**2 - 0.25) / (x**2)
    w2 = k2**2 - (nu2**2 - 0.25) / (x**2)
    q1 = o1**2 - w1; q2 = o2**2 - w2
    gx = (-complex(x)) ** (4.0 + ag_mf)
    E2 = 0.25 * (dy_k(nu2, k2, x) * dyt_k(nu2, k2, x) + w2 * y_k(nu2, k2, x) * yt_k(nu2, k2, x))
    Q1 = (y_k(nu1, k1, x) ** 2) * q1
    return [-1j * (2.0 * (o1 + o2) * Lam + 0.5 * gx * q1 * q2),
            -1j * (2.0 * o1 * Om1 - Lam - 0.5 * gx * o2 * q1),
            gx * E2 * Q1]

sol_mf1 = solve_ivp(lambda s, Y: [-1j * v for v in rhs_mf(-1.0 + 1j * (20.0 - s), Y)],
                    (0.0, 20.0), [0j, 0j, 0j], method="DOP853", rtol=1e-13, atol=1e-14)
sol_mf2 = solve_ivp(rhs_mf, (-1.0, xf_mf), sol_mf1.y[:, -1], method="DOP853", rtol=1e-13, atol=1e-14)
Lf_mf, O1f_mf, Imf_f = sol_mf2.y[:, -1]
u1_mf = (-1j * dy_k(nu1, k1, xf_mf) / y_k(nu1, k1, xf_mf)).real
u2_mf = (-1j * dy_k(nu2, k2, xf_mf) / y_k(nu2, k2, xf_mf)).real
d_cpl = -O1f_mf.real / u1_mf - Lf_mf.real / (2.0 * u1_mf * u2_mf)
y1f_mf = y_k(nu1, k1, xf_mf)
d_mf = (1.0 / (abs(y1f_mf) ** 2)) * ((y1f_mf.conjugate() ** 2) * Imf_f).imag
print(f"  Universal slow-roll scalar-tensor mean-field check: coupled={d_cpl:+.12f}, "
      f"mean-field={d_mf:+.12f}, diff={abs(d_cpl - d_mf):.2e}")
print(f"  UV-finite scalar-tensor connected 4-pt C_{{T,S}}/kap = {-Lf_mf.real/(u1_mf*u2_mf):+.10f}")
assert abs(d_cpl - d_mf) < 1e-11


# ==============================================================================
# SUITE 3: PILLAR 3 -- QUASI-DE SITTER SLOW-ROLL 2D FP UNITARY HIERARCHY
# ==============================================================================
print("\n======================================================================")
print("SUITE 3: QUASI-DE SITTER SLOW-ROLL 2D FP UNITARIZATION & POWER SPECTRA")
print("======================================================================")

# 3A. Exact all-orders-in-epsilon 2D power-law WdW, FP reduction & 2D HJ tree-level backreaction
print("\n[3A] Exact All-Orders 2D (alpha, phi_tilde) Power-Law WdW, FP & 2D HJ Backreaction:")
eps_2d = 0.09; H0_2d = 1.2
chi_2d, sig_2d = -0.7, 0.3
a_of = lambda c, s: -(1.0 / (1.0 - eps_2d)) * np.log(-(1.0 - eps_2d) * H0_2d * c) + (np.sqrt(3.0 * eps_2d) / (1.0 - eps_2d)) * s
p_of = lambda c, s: -(np.sqrt(eps_2d / 3.0) / (1.0 - eps_2d)) * np.log(-(1.0 - eps_2d) * H0_2d * c) + (1.0 / (1.0 - eps_2d)) * s
H_of = lambda p: H0_2d * np.exp(-np.sqrt(3.0 * eps_2d) * p)
mu0_cs = lambda c, s: np.exp(2.0 * a_of(c, s)) / ((1.0 - eps_2d) * (-c))
c_cc = (1.0 - 3.0 * eps_2d) / (1.0 - eps_2d)
c_cs = (2.0 * np.sqrt(eps_2d)) / (np.sqrt(3.0) * (1.0 - eps_2d))
c_ss = -(1.0 - eps_2d / 3.0) / (1.0 - eps_2d)

a0_2d, p0_2d = a_of(chi_2d, sig_2d), p_of(chi_2d, sig_2d)
mu0_v = mu0_cs(chi_2d, sig_2d)
F_cs = lambda c, s: np.exp(0.4 * c + 0.7 * s) * np.cos(1.3 * c - 0.9 * s)
F_ap = lambda a, p: F_cs(-np.exp(-a) / ((1.0 - eps_2d) * H_of(p)), p - np.sqrt(eps_2d / 3.0) * a)
h2 = 1e-5
box_ap = np.exp(-2.0 * a0_2d) * ((F_ap(a0_2d + h2, p0_2d) - 2.0 * F_ap(a0_2d, p0_2d) + F_ap(a0_2d - h2, p0_2d)) / h2**2
                                 - (F_ap(a0_2d, p0_2d + h2) - 2.0 * F_ap(a0_2d, p0_2d) + F_ap(a0_2d, p0_2d - h2)) / h2**2)
dFc = (F_cs(chi_2d + h2, sig_2d) - F_cs(chi_2d - h2, sig_2d)) / (2.0 * h2)
d2Fc = (F_cs(chi_2d + h2, sig_2d) - 2.0 * F_cs(chi_2d, sig_2d) + F_cs(chi_2d - h2, sig_2d)) / h2**2
d2Fs = (F_cs(chi_2d, sig_2d + h2) - 2.0 * F_cs(chi_2d, sig_2d) + F_cs(chi_2d, sig_2d - h2)) / h2**2
d2Fcs = (F_cs(chi_2d + h2, sig_2d + h2) - F_cs(chi_2d + h2, sig_2d - h2)
         - F_cs(chi_2d - h2, sig_2d + h2) + F_cs(chi_2d - h2, sig_2d - h2)) / (4.0 * h2**2)
box_cs = (1.0 / mu0_v) * (c_cc * (-chi_2d) * d2Fc - c_cc * dFc + 2.0 * c_cs * d2Fcs + (c_ss / (-chi_2d)) * d2Fs)
rel_box = abs(box_ap - box_cs) / abs(box_ap)
G_cc = c_cc * (-chi_2d) / mu0_v
G_cc_exact = (1.0 - 3.0 * eps_2d) * ((1.0 - eps_2d) ** 2) * (H_of(p0_2d) ** 2) * (chi_2d ** 4)
# Also verify 2D Hamilton-Jacobi metric contraction e^{-2a}[(dchi/da)^2 - (dchi/dphi)^2] == G^{chi,chi}
chi_ap = lambda a, p: -np.exp(-a) / ((1.0 - eps_2d) * H_of(p))
dchi_da = (chi_ap(a0_2d + h2, p0_2d) - chi_ap(a0_2d - h2, p0_2d)) / (2.0 * h2)
dchi_dp = (chi_ap(a0_2d, p0_2d + h2) - chi_ap(a0_2d, p0_2d - h2)) / (2.0 * h2)
G_cc_hj = np.exp(-2.0 * a0_2d) * (dchi_da**2 - dchi_dp**2)
print(f"  2D box_DW (alpha,phi) vs (chi,sigma) rel_err={rel_box:.2e}")
print(f"  G^{{chi,chi}} = {G_cc:.12f} vs (1-3eps)(1-eps)^2 H^2 chi^4 = {G_cc_exact:.12f} "
      f"(diff={abs(G_cc-G_cc_exact):.2e}; 2D HJ diff={abs(G_cc_hj-G_cc_exact):.2e})")
assert rel_box < 1e-6 and abs(G_cc - G_cc_exact) < 1e-14 and abs(G_cc_hj - G_cc_exact) < 1e-9

# 3B. Zero-cancellation Bessel master formula, exact slow-roll asymptotics, and Planck-like benchmark
print("\n[3B] Zero-Cancellation Master Formula, Exact Slow-Roll Expansion & r^(1)/r^(0):")
def c_minus_sq(nu):
    return (4.0 ** nu) * (gamma(nu) ** 2) / (2.0 * np.pi)

def phase_e2(nu):
    return -cmath.exp(1j * np.pi * (nu + 0.5))

def eval_F_vert(nu, ag, x):
    z = -complex(x)
    p2 = cmath.sqrt(0.5 * np.pi * z) * cmath.exp(-0.5j * np.pi * (nu + 0.5))
    p1 = cmath.sqrt(0.5 * np.pi * z) * cmath.exp(+0.5j * np.pi * (nu + 0.5))
    f2 = p2 * hankel2e(nu, z)
    df2 = -p2 * (((nu + 0.5) / z) * hankel2e(nu, z) - hankel2e(nu + 1.0, z))
    f1 = p1 * hankel1e(nu, z)
    df1 = -p1 * (((nu + 0.5) / z) * hankel1e(nu, z) - hankel1e(nu + 1.0, z))
    w2 = 1.0 - (nu**2 - 0.25) / (x**2)
    E0 = 0.25 * (df2 * df1 + w2 * f2 * f1)
    Q_env = -(df2**2 + w2 * f2**2)
    return phase_e2(nu) * cmath.exp(2j * x) * ((-complex(x)) ** (4.0 + ag)) * E0 * Q_env

def eval_F_real(nu, ag, t):
    s = np.sqrt(0.5 * np.pi * t)
    Jv, Jvp1 = jv(nu, t), jv(nu + 1.0, t)
    Yv, Yvp1 = yv(nu, t), yv(nu + 1.0, t)
    uJ = s * Jv; duJ = s * (((nu + 0.5) / t) * Jv - Jvp1)
    uY = s * Yv; duY = s * (((nu + 0.5) / t) * Yv - Yvp1)
    w2 = 1.0 - (nu**2 - 0.25) / (t**2)
    HY = duY**2 + w2 * (uY**2)
    HJ = duJ**2 + w2 * (uJ**2)
    E0 = 0.25 * (HY + HJ)
    g = t ** (4.0 + ag)
    return g * E0 * (-HY + HJ), g * E0 * (-2.0 * (duY * duJ + w2 * uY * uJ))

def exact_asymp_params(nu, ag):
    c2 = c_minus_sq(nu)
    beta = ag - 2.0 * (nu - 1.5)
    Ea = -(2.0 * nu - 1.0) / 8.0 * c2
    a0 = -4.0 * Ea**2
    b0 = ((2.0 * nu - 1.0) * (4.0 * nu**2 - 1.0) / (16.0 * nu)) * c2
    Im_r = -1.0 / (2.0 * nu * c2)
    J1_i, _ = quad(lambda s: (-1j * eval_F_vert(nu, ag, -1.0 + 1j * s)).imag, 0.0, 35.0, epsabs=1e-14, epsrel=1e-13, limit=400)
    def im_reg(t):
        if t < 1e-14:
            return 0.0
        return eval_F_real(nu, ag, t)[1] - b0 * (t ** (-1.0 + beta))
    I_reg_i, _ = quad(im_reg, 0.0, 1.0, epsabs=1e-14, epsrel=1e-13, limit=400)
    return 3.0 * b0, 3.0 * (2.0 * Im_r * a0 / (3.0 + ag - 4.0 * nu)), 3.0 * (J1_i + I_reg_i), beta

def delta_exact_z(nu, ag, z_f):
    J1_r, _ = quad(lambda s: (-1j * eval_F_vert(nu, ag, -1.0 + 1j * s)).real, 0.0, 35.0, epsabs=1e-14, epsrel=1e-13, limit=400)
    J1_i, _ = quad(lambda s: (-1j * eval_F_vert(nu, ag, -1.0 + 1j * s)).imag, 0.0, 35.0, epsabs=1e-14, epsrel=1e-13, limit=400)
    I2_r, _ = quad(lambda u: eval_F_real(nu, ag, np.exp(u))[0] * np.exp(u), np.log(z_f), 0.0, epsabs=1e-13, epsrel=1e-12, limit=400)
    I2_i, _ = quad(lambda u: eval_F_real(nu, ag, np.exp(u))[1] * np.exp(u), np.log(z_f), 0.0, epsabs=1e-13, epsrel=1e-12, limit=400)
    Jr = J1_r + I2_r; Ji = J1_i + I2_i
    s = np.sqrt(0.5 * np.pi * z_f)
    uY, uJ = s * yv(nu, z_f), s * jv(nu, z_f)
    denom = uY**2 + uJ**2
    return 3.0 * (((uY**2 - uJ**2) / denom) * Ji - (2.0 * uY * uJ / denom) * Jr)

Cp0, Cf0, Cc0, _ = exact_asymp_params(1.5, 0.0)
gE = np.euler_gamma; ln2 = np.log(2.0)
err_dS0 = abs((Cf0 + Cc0) - (4.0 - 2.0 * gE - 2.0 * ln2))
print(f"  Exact dS check: C_pow={Cp0:+.15f}, C_fin={Cf0:+.15f}, |const - (4-2gE-2ln2)|={err_dS0:.2e}")
assert abs(Cp0 - 2.0) < 1e-14 and abs(Cf0 + 1.0 / 6.0) < 1e-14 and err_dS0 < 1e-13

nu_sr, ag_sr, xf_sr = 1.55, 0.06, -0.05
def rhs_sr_ode(x, Y):
    G, O1 = Y
    o0 = -1j * dy_k(nu_sr, 1.0, x) / y_k(nu_sr, 1.0, x)
    q = o0**2 - (1.0 - (nu_sr**2 - 0.25) / (x**2))
    gx = (-complex(x)) ** (4.0 + ag_sr)
    return [-1j * (4.0 * o0 * G + 0.5 * gx * q**2),
            -1j * (2.0 * o0 * O1 - 3.0 * G - 1.5 * gx * o0 * q)]
s1 = solve_ivp(lambda s, Y: [-1j * v for v in rhs_sr_ode(-1.0 + 1j * (20.0 - s), Y)],
               (0.0, 20.0), [0j, 0j], method="DOP853", rtol=1e-13, atol=1e-14)
s2 = solve_ivp(rhs_sr_ode, (-1.0, xf_sr), s1.y[:, -1], method="DOP853", rtol=1e-13, atol=1e-14)
Gf, O1f = s2.y[:, -1]
uf_sr = (-1j * dy_k(nu_sr, 1.0, xf_sr) / y_k(nu_sr, 1.0, xf_sr)).real
d_ode_sr = -O1f.real / uf_sr - 1.5 * Gf.real / (uf_sr ** 2)
d_mas_sr = delta_exact_z(nu_sr, ag_sr, -xf_sr)
print(f"  Master formula vs direct (Gamma,Om1) ODE (nu=1.55, ag=0.06, x=-0.05): diff={abs(d_mas_sr - d_ode_sr):.2e}")
assert abs(d_mas_sr - d_ode_sr) < 1e-9

Cp_sr, Cf_sr, Cc_sr, bt_sr = exact_asymp_params(nu_sr, ag_sr)
d_as4 = Cp_sr * (1.0 - (1e-4) ** bt_sr) / bt_sr + Cf_sr * ((1e-4) ** bt_sr) + Cc_sr
d_ex4 = delta_exact_z(nu_sr, ag_sr, 1e-4)
print(f"  Slow-roll asymp vs exact at z=1e-4: asymp={d_as4:+.10f}, exact={d_ex4:+.10f}, diff={d_as4-d_ex4:+.2e}")
assert abs(d_as4 - d_ex4) < 1e-7

h_d = 1e-5
_, Cf_pa, Cc_pa, _ = exact_asymp_params(1.5, +h_d)
_, Cf_ma, Cc_ma, _ = exact_asymp_params(1.5, -h_d)
dS_dag_num = ((Cf_pa + Cc_pa) - (Cf_ma + Cc_ma)) / (2.0 * h_d)
dS_dag_ex = 61.0 / 12.0 - (25.0 / 6.0) * (gE + ln2) + (gE + ln2) ** 2 - np.pi**2 / 12.0
print(f"  Analytic Mellin-Gamma D_ag const: exact={dS_dag_ex:+.12f} vs num={dS_dag_num:+.12f} "
      f"(diff={abs(dS_dag_ex-dS_dag_num):.2e})")
assert abs(dS_dag_ex - dS_dag_num) < 1e-8

dS_nu_vals = []
for hv in [2e-5, 1e-5]:
    _, Cfp, Ccp, _ = exact_asymp_params(1.5 + hv, 0.0)
    _, Cfm, Ccm, _ = exact_asymp_params(1.5 - hv, 0.0)
    dS_nu_vals.append(((Cfp + Ccp) - (Cfm + Ccm)) / (2.0 * hv))
dS_nu_R = (4.0 * dS_nu_vals[1] - dS_nu_vals[0]) / 3.0
dCp_ex = 35.0 / 3.0 - 4.0 * gE - 4.0 * ln2
nu_L0 = 2.0 * ln2**2 - (1.0 / 3.0 - dCp_ex) * ln2 + dS_nu_R
nu_L1 = -34.0 / 3.0 + 4.0 * gE
D_ag_0 = 61.0 / 12.0 - (25.0 / 6.0) * gE + gE**2 - np.pi**2 / 12.0 + (2.0 * gE - 4.0) * ln2
cT0_2D = -5.0 * (4.0 - 2.0 * gE) + 2.0 * D_ag_0 + nu_L0
cT0_1D = (-11.0 / 3.0) * (4.0 - 2.0 * gE) + 2.0 * D_ag_0 + nu_L0
print(f"  D_nu(L) = +2 L^2 + ({nu_L1:+.10f}) L + ({nu_L0:+.10f}) | c_T^(0): 2D={cT0_2D:+.9f}, 1D={cT0_1D:+.9f}")
assert abs(nu_L0 - 13.035519717) < 1e-6 and abs(cT0_2D - (-0.759161529)) < 1e-6 and abs(cT0_1D - 3.034930031) < 1e-6

eps_p, del_p, z_p = 0.005, -0.015, 1e-3
L_p = np.log(2.0 * z_p)
dT_ex = (1.0 - 5.0 * eps_p) * delta_exact_z(1.5 + eps_p, 2.0 * eps_p, z_p)
dS_ex = (1.0 - 5.0 * eps_p) * delta_exact_z(1.5 + 2.0 * eps_p - del_p, 2.0 * eps_p, z_p)
dr_ex = dT_ex - dS_ex
dr_1st = (del_p - eps_p) * (2.0 * L_p**2 + nu_L1 * L_p + nu_L0)
dr_bkk = 2.56 * (del_p - eps_p)
print(f"  Planck benchmark (eps=0.005, del=-0.015, z=1e-3): 1st-order dT-dS={dr_1st:+.6f} ({abs(dr_1st/dr_bkk):.1f}x BKK), "
      f"const-(nu,ag) resummed={dr_ex:+.6f} (dT={dT_ex:+.6f}, dS={dS_ex:+.6f}, {abs(dr_ex/dr_bkk):.1f}x BKK) vs BKK={dr_bkk:+.6f}")
assert abs(dr_1st / dr_bkk) > 55.0 and abs(dr_ex / dr_bkk) > 60.0 and abs(dr_ex - dr_1st) / abs(dr_ex) < 0.12

# 3C. Closed-S^3 real-tunneling slow-roll bounce turning-point zero-residue
print("\n[3C] Closed-S^3 Real-Tunneling Slow-Roll Bounce Turning-Point Zero-Residue:")
a_sr = lambda c: 1.0 + 0.52 * c**2 + 0.21 * c**4
V_sr = lambda c: 0.5 * (1.0 - 0.03 * c**2 + 0.004 * c**4)
g_b = lambda c: 1.0 / (a_sr(c) ** 2 * (2.0 * a_sr(c) ** 2 * V_sr(c) - 1.0))
w2_T = lambda c: 9.0 - 2.04 * a_sr(c) ** 2
w2_S = lambda c: 16.0 - 2.11 * a_sr(c) ** 2 - 0.08 * c**2
def eval_Q_bounce(w2_fn, y0, dy0, z_end):
    sol = solve_ivp(lambda s, Y: [z_end * Y[1], -z_end * w2_fn(s * z_end) * Y[0]],
                    (0.0, 1.0), [y0, dy0], method="DOP853", rtol=1e-13, atol=1e-14)
    yf, dyf = sol.y[:, -1]
    return -(dyf**2 + w2_fn(z_end) * yf**2)
rad = 0.05; Npts = 64
res_val = sum(g_b(zk) * eval_Q_bounce(w2_T, 1.2 + 0.3j, -0.7 + 1.1j, zk)
              * eval_Q_bounce(w2_S, 0.8 - 0.5j, 1.4 + 0.2j, zk) * zk
              for zk in rad * np.exp(1j * np.linspace(0.0, 2.0 * np.pi, Npts, endpoint=False))) / Npts
print(f"  |Res_{{chi_*}}[g_SR Q_T Q_S]| = {abs(res_val):.3e} (IDENTICALLY ZERO!)")
assert abs(res_val) < 1e-11

elapsed = time.time() - t_start
print(f"\nALL VERIFICATION SUITES PASSED IN {elapsed:.2f}s (EXIT 0).")
