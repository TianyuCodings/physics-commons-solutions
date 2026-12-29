#!/usr/bin/env python3
"""
Verification script for PC-004598 (revised submission for issue #11939):
Exact L^2 fold tearing class, unified finite-Pm linear inner-layer Pohozaev-Envelope
identities, corrected non-modal strained Zel'dovich-Dawson fold stability, asymptotic
four-regime (Rm, Pm) scalings, GKS22 sensitivity analysis, and heuristic dissipation-
partition diagnostic audit.

Pure Python 3 + stdlib + numpy + scipy ONLY (no numba, no network, single-process).
Deterministic; runs under `python3 -W error` in < 60 s and exits 0.
"""

import os

# Enforce single-threaded BLAS before importing numpy/scipy
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import time
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.linalg import solve, eig
from scipy.optimize import brentq, minimize_scalar
from scipy.special import dawsn


# ==============================================================================
# SHARED UTILITIES: Dawson Fold Profile & Verified Chebyshev/FD Operators
# ==============================================================================

F_MAX = float(dawsn(minimize_scalar(lambda z: -dawsn(z), bounds=(0.5, 1.5),
                                    method="bounded", options={"xatol": 1e-13}).x))
F_PRIME_0 = 1.0 / (np.sqrt(2.0) * F_MAX)  # f_D'(0) = 1 / (sqrt(2) * F_max)


def dawson_profile_and_d2(x):
    """Exact steady Zel'dovich-Dawson fold f_D(x) = F(x/sqrt(2))/F_max and f_D''(x),
    using exact asymptotic expansion for |xi| > 8 to avoid cancellation."""
    x = np.asarray(x, dtype=np.float64)
    xi = x / np.sqrt(2.0)
    F = dawsn(xi)
    f = F / F_MAX
    xi_safe = np.where(np.abs(xi) > 8.0, xi, 10.0)
    u = 1.0 / (xi_safe ** 2)
    d2F_asymp = 2.0 * F * u * (
        1.0 + u * (2.5 + u * (9.25 + u * (44.125 + u * (255.0625 + u * 1725.15625))))
    )
    d2F_exact = (4.0 * xi ** 2 - 2.0) * F - 2.0 * xi
    d2F = np.where(np.abs(xi) > 8.0, d2F_asymp, d2F_exact)
    return f, 0.5 * d2F / F_MAX


def cheb_halfline(N=64, L_map=2.5):
    """Rational Chebyshev collocation on [0, inf) with Clenshaw-Curtis weights.
    Uses dZ = z_i - z_j so Dz = +d/dz (fixing the -d/dz sign error of issue #11939)."""
    j = np.arange(N + 1)
    z = -np.cos(np.pi * j / N)  # z[0] = -1 (x=0), z[N] = +1 (x=inf)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[-1] = 2.0
    c *= (-1.0) ** j
    dZ = z[:, None] - z[None, :]  # z_i - z_j => Dz = +d/dz
    Dz = (np.outer(c, 1.0 / c)) / (dZ + np.eye(N + 1))
    Dz -= np.diag(np.sum(Dz, axis=1))

    theta = np.pi * j / N
    w_cc = np.zeros(N + 1)
    for k in range(N + 1):
        s_sum = 0.0
        for m in range(1, N // 2 + 1):
            bf = 1.0 if (2 * m == N) else 2.0
            s_sum += bf * np.cos(2 * m * theta[k]) / (4 * m ** 2 - 1)
        w_cc[k] = (1.0 - s_sum) * (2.0 / N)
    w_cc[0] *= 0.5
    w_cc[-1] *= 0.5

    zm = z[:-1]
    x = L_map * (1.0 + zm) / (1.0 - zm)
    dxdz = 2.0 * L_map / ((1.0 - zm) ** 2)
    dzdx = 1.0 / dxdz
    w_x = w_cc[:-1] * dxdz

    D1 = dzdx[:, None] * Dz[:-1, :-1]
    D2 = D1 @ D1
    e_vec = -D1[0, 1:] / D1[0, 0]
    D1_e = D1[1:, 1:] + np.outer(D1[1:, 0], e_vec)
    D2_e = D2[1:, 1:] + np.outer(D2[1:, 0], e_vec)
    D1_o = D1[1:, 1:]
    D2_o = D2[1:, 1:]
    return x, w_x, e_vec, D1_e, D2_e, D1_o, D2_o


def cheb_interval(a, b, N=80):
    """Chebyshev-Lobatto collocation on [a, b] with Clenshaw-Curtis weights and Dz = +d/dz."""
    j = np.arange(N + 1)
    z = -np.cos(np.pi * j / N)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[-1] = 2.0
    c *= (-1.0) ** j
    dZ = z[:, None] - z[None, :]  # z_i - z_j => Dz = +d/dz
    Dz = (np.outer(c, 1.0 / c)) / (dZ + np.eye(N + 1))
    Dz -= np.diag(np.sum(Dz, axis=1))

    theta = np.pi * j / N
    w_cc = np.zeros(N + 1)
    for k in range(N + 1):
        s_sum = 0.0
        for m in range(1, N // 2 + 1):
            bf = 1.0 if (2 * m == N) else 2.0
            s_sum += bf * np.cos(2 * m * theta[k]) / (4 * m ** 2 - 1)
        w_cc[k] = (1.0 - s_sum) * (2.0 / N)
    w_cc[0] *= 0.5
    w_cc[-1] *= 0.5

    x = 0.5 * (b - a) * (z + 1.0) + a
    w_x = 0.5 * (b - a) * w_cc
    D1 = (2.0 / (b - a)) * Dz
    D2 = D1 @ D1
    return x, w_x, D1, D2


def fd_stretched_halfline(N=220, Xmax=50.0, L=0.5):
    """Independent 2nd-order finite-difference operators on x(s) = L*sinh(s) over [0, Xmax],
    used to cross-check the rational Chebyshev strained-fold solver."""
    smax = np.arcsinh(Xmax / L)
    ds = smax / N
    s = np.arange(N + 1) * ds
    x = L * np.sinh(s)
    xp = L * np.cosh(s)
    xpp = L * np.sinh(s)
    m_e = N
    D1_e = np.zeros((m_e, m_e))
    D2_e = np.zeros((m_e, m_e))
    D2_e[0, 0] = -2.0 / (xp[0] ** 2 * ds ** 2)
    D2_e[0, 1] = 2.0 / (xp[0] ** 2 * ds ** 2)
    for i in range(1, m_e):
        a = 1.0 / (xp[i] ** 2 * ds ** 2)
        b = 1.0 / (2.0 * ds * xp[i])
        c = xpp[i] / (2.0 * ds * xp[i] ** 3)
        D1_e[i, i - 1] = -b
        if i + 1 < m_e:
            D1_e[i, i + 1] = b
        D2_e[i, i - 1] = a + c
        D2_e[i, i] = -2.0 * a
        if i + 1 < m_e:
            D2_e[i, i + 1] = a - c
    return x[:m_e], x[1:m_e], D1_e, D2_e, D1_e[1:, 1:].copy(), D2_e[1:, 1:].copy()


# ==============================================================================
# SECTION 1: Exact L^2 Outer-Region Theorem & Zel'dovich-Dawson Tearing Index
# ==============================================================================

def dawson_delta_prime(k):
    """Exact outer tearing index Delta'_D(k)*l_eta via ln(x)-Riccati + DOP853."""
    x_max = max(20.0, 20.0 / max(k, 1e-4))
    r_inf = -k - 1.0 / (x_max * (k * x_max + 1.0))

    def ratio_f2_over_f(x):
        xi = x / np.sqrt(2.0)
        if abs(xi) < 1e-3:
            return -2.0 + (4.0 / 3.0) * xi * xi - (16.0 / 45.0) * (xi ** 4)
        if abs(xi) > 8.0:
            u = 1.0 / (xi * xi)
            return u * (1.0 + u * (2.5 + u * (9.25 + u * (44.125 + u * (255.0625 + u * 1725.15625)))))
        F = dawsn(xi)
        return (2.0 * xi * xi - 1.0) - xi / F

    x_mid = 3.0
    sol_r = solve_ivp(lambda s, y: [np.exp(s) * (k * k + ratio_f2_over_f(np.exp(s)) - y[0] ** 2)],
                      [np.log(x_max), np.log(x_mid)], [r_inf],
                      method="DOP853", rtol=1e-13, atol=1e-15)
    r_mid = float(sol_r.y[0, -1])
    sol_l = solve_ivp(lambda x, y: [y[1], (k * k + ratio_f2_over_f(x)) * y[0]],
                      [x_mid, 0.0], [1.0, r_mid],
                      method="DOP853", rtol=1e-13, atol=1e-15)
    return 2.0 * float(sol_l.y[1, -1]) / float(sol_l.y[0, -1])


def verify_section_1():
    print("=" * 84)
    print("SECTION 1: Exact L^2 Outer-Region Theorem & Zel'dovich-Dawson Fold Delta'_D(k)")
    print("=" * 84)
    # 1A. Verify derivative operator sign on test functions
    xi, _, D1i, _ = cheb_interval(0.0, 2.0, N=24)
    assert np.max(np.abs(D1i @ xi - 1.0)) < 1e-11
    x_hl, _, _, D1_e, D2_e, _, _ = cheb_halfline(N=32, L_map=2.5)
    x_int = x_hl[1:]
    ft = 1.0 / (1.0 + x_int ** 2)
    assert np.max(np.abs(D1_e @ ft - (-2.0 * x_int / (1.0 + x_int ** 2) ** 2))) < 1e-8
    assert np.max(np.abs(D2_e @ ft - ((6.0 * x_int ** 2 - 2.0) / (1.0 + x_int ** 2) ** 3))) < 1e-7

    # 1B. Verify exact Fourier sine transform of Dawson integral: (pi/4)*exp(-omega^2/4)
    for om in (0.5, 1.0, 2.0):
        val, _ = quad(lambda z: dawsn(z), 0.0, 200.0, weight="sin", wvar=om, limit=200)
        tail = np.cos(200.0 * om) / (400.0 * om)
        ex = 0.25 * np.pi * np.exp(-0.25 * om * om)
        assert abs((val + tail) - ex) < 5e-5

    I_F2, _ = quad(lambda z: dawsn(z) ** 2, 0.0, np.inf, epsabs=1e-12, epsrel=1e-12, limit=200)
    I_F2_exact = (np.pi ** 1.5) / (8.0 * np.sqrt(2.0))
    assert abs(I_F2 - I_F2_exact) / I_F2_exact < 1e-10

    C_D_exact = 8.0 / (np.pi ** 1.5)
    C_D_sub = 32.0 / (np.pi ** 3)
    kc = brentq(dawson_delta_prime, 0.5, 1.5, xtol=1e-11)

    print(f"F_max = {F_MAX:.8f},  f_D'(0) = 1/(sqrt(2)*F_max) = {F_PRIME_0:.8f}")
    print(f"Fourier sine transform verified: int_0^inf F(xi) sin(om xi) dxi = (pi/4) exp(-om^2/4)")
    print(f"int_0^inf F(xi)^2 dxi = {I_F2:.10f}  (exact pi^(3/2)/(8*sqrt(2)) = {I_F2_exact:.10f})")
    print(f"Exact small-k asymptote: Delta'_D(k)*l_eta = {C_D_exact:.8f}/k^2 + {C_D_sub:.8f}/k + O(1)")
    print(f"Exact stability cutoff:  k_c * l_eta = {kc:.8f}")

    print(f"{'k*l_eta':>10s} {'Delta_exact':>14s} {'8/(pi^1.5 k^2)':>16s} {'2-term asymp':>16s} {'rel_err_2term':>14s}")
    for k in (0.005, 0.01, 0.02, 0.05, 0.10, 0.20, 0.50, 1.00):
        dp = dawson_delta_prime(k)
        lead = C_D_exact / (k ** 2)
        two = lead + C_D_sub / k
        rel2 = abs(dp - two) / abs(dp)
        print(f"{k:10.4f} {dp:14.6f} {lead:16.6f} {two:16.6f} {rel2:14.2e}")
        if k <= 0.01:
            assert rel2 < 1e-4
    assert abs(kc - 1.11872850) < 1e-6


# ==============================================================================
# SECTION 2: Exact Unified Finite-Pm Pohozaev-Envelope Theorem & Global Check
# ==============================================================================

def solve_unified_inner(Lambda, Pm, with_integrals=False, qmin=1e-4):
    """Exact unified finite-Pm inner-layer ODE in s = ln(q) coordinates."""
    beta = Lambda / Pm if Pm < 1e12 else 0.0
    qmax = 5.2
    while (qmax ** 3 / 3.0 + 0.5 * np.sqrt(beta) * qmax ** 2) > 55.0 and qmax > 0.5:
        qmax *= 0.85
    while (qmax ** 3 / 3.0 + 0.5 * np.sqrt(beta) * qmax ** 2) < 35.0:
        qmax *= 1.15

    g1 = (Lambda + qmax ** 2) / (qmax ** 2)
    g2 = qmax ** 4 + beta * qmax ** 2
    R_init = -np.sqrt(g2 / g1)
    V_init = 1e-12
    W_init = R_init * V_init
    s_span = [np.log(qmax), np.log(qmin)]

    if not with_integrals:
        def rhs2(s, y):
            q = np.exp(s)
            q2 = q * q
            return [((Lambda + q2) / q) * y[1], (q2 * q2 + beta * q2) * q * y[0]]

        sol = solve_ivp(rhs2, s_span, [V_init, W_init], method="DOP853", rtol=1e-10, atol=1e-30)
        V_end, W_end = float(sol.y[0, -1]), float(sol.y[1, -1])
        V_norm = V_end / (-W_end)
        V0 = V_norm - Lambda / qmin - (beta * Lambda * Lambda - 1.0) * qmin
        f_val = (np.pi * Lambda) / V0 if abs(V0) > 1e-15 else np.inf
        return f_val, V0

    def rhs5(s, y):
        q = np.exp(s)
        q2 = q * q
        V, W = y[0], y[1]
        return [
            ((Lambda + q2) / q) * W,
            (q2 * q2 + beta * q2) * q * V,
            -q * (W * W),
            -q * (q2 * q2) * (V * V),
            -0.5 * beta * q * q2 * (V * V),
        ]

    sol = solve_ivp(rhs5, s_span, [V_init, W_init, 0.0, 0.0, 0.0],
                    method="DOP853", rtol=1e-11, atol=1e-32)
    V_end, W_end = float(sol.y[0, -1]), float(sol.y[1, -1])
    scale = -W_end
    V0 = V_end / scale - Lambda / qmin - (beta * Lambda * Lambda - 1.0) * qmin
    f_val = (np.pi * Lambda) / V0 if abs(V0) > 1e-15 else np.inf
    P_eta = float(sol.y[2, -1]) / (scale * scale) + qmin
    P_nu = float(sol.y[3, -1]) / (scale * scale)
    g_Ek = float(sol.y[4, -1]) / (scale * scale) + 0.5 * beta * (Lambda ** 2) * qmin
    V0_id = 2.0 * P_eta - 4.0 * P_nu - 4.0 * g_Ek
    id_err = abs(V0 - V0_id) / (2.0 * P_eta)
    return f_val, V0, P_nu / P_eta, g_Ek / P_eta, id_err


def exact_dawson_cgamma(Pm):
    """Exact asymptotic Dawson (n=2) peak prefactor c_gamma^{visc}(Pm) in
    gamma_max * tau_A = c_gamma^{visc}(Pm) * S^{-3/7} * Pm^{-2/7}."""
    C_D = 8.0 / (np.pi ** 1.5)
    pref_D = (F_PRIME_0 ** (4.0 / 7.0)) * (C_D ** (2.0 / 7.0))
    lam_g = min(1.53, Pm ** (1.0 / 3.0)) if Pm < 1e12 else 1.5255
    lam_c = brentq(lambda l: solve_unified_inner(l, Pm)[1], 0.5 * lam_g, 1.5 * lam_g, xtol=1e-10)
    res = minimize_scalar(
        lambda l: -l * (solve_unified_inner(l, Pm)[0] ** (-2.0 / 7.0)),
        bounds=(0.15 * lam_c, 0.95 * lam_c), method="bounded", options={"xatol": 1e-9}
    )
    lam_opt = float(res.x)
    f_opt = solve_unified_inner(lam_opt, Pm)[0]
    return pref_D * lam_opt * (f_opt ** (-2.0 / 7.0))


def solve_global_phys_k(kind, S, Pm, k, N=88):
    """Global physical-space Chebyshev linear visco-resistive MHD eigenmode solver."""
    if kind in ("harris", "dawson"):
        L_m = 0.5 if S >= 1e6 else 0.9
        x_all, w_all, e_vec, _, D2_e, _, D2_o = cheb_halfline(N=N, L_map=L_m)
        x = x_all[1:]
        m = len(x)
        if kind == "harris":
            t = np.tanh(x)
            s2 = np.where(x < 30.0, 1.0 / np.cosh(np.minimum(x, 30.0)) ** 2, 0.0)
            f, f2 = t, -2.0 * t * s2
        else:
            f, f2 = dawson_profile_and_d2(x)
        I_m = np.eye(m)
        L_e = D2_e - (k * k) * I_m
        L_o = D2_o - (k * k) * I_m
        A = np.zeros((2 * m, 2 * m))
        A[:m, :m] = (Pm / S) * L_o
        A[:m, m:] = -k * (f[:, None] * L_e - np.diag(f2))
        A[m:, :m] = k * (f[:, None] * np.linalg.inv(L_o))
        A[m:, m:] = (1.0 / S) * L_e
        vals, vecs = eig(A)
        idx = np.argmax(vals.real)
        gam = float(vals[idx].real)
        v = vecs[:, idx].real
        om, psi = v[:m], v[m:]
        chi = solve(L_o, om)
        J = L_e @ psi
        J0 = float(e_vec @ J)
        om_f = np.concatenate([[0.0], om])
        chi_f = np.concatenate([[0.0], chi])
        J_f = np.concatenate([[J0], J])
        P_nu = (Pm / S) * float(np.sum(w_all * (om_f ** 2)))
        P_eta = (1.0 / S) * float(np.sum(w_all * (J_f ** 2)))
        g_Ek = -0.5 * gam * float(np.sum(w_all * chi_f * om_f))
        return gam, P_nu / P_eta, g_Ek / P_eta

    # Sinusoidal B0 = sin(x) on [0, pi/2]
    x, w_x, D1, D2 = cheb_interval(0.0, 0.5 * np.pi, N=N)
    m = N - 1
    xi = x[1:-1]
    B_ee = np.array([[D1[0, 0], D1[0, N]], [D1[N, 0], D1[N, N]]])
    E_ee = -np.linalg.solve(B_ee, np.vstack([D1[0, 1:-1], D1[N, 1:-1]]))
    D2_e = D2[1:-1, 1:-1] + D2[1:-1, [0, N]] @ E_ee
    e_dn = -D1[N, 1:-1] / D1[N, N]
    D2_o = D2[1:-1, 1:-1] + np.outer(D2[1:-1, N], e_dn)
    f = np.sin(xi)
    f2 = -f
    I_m = np.eye(m)
    L_e = D2_e - (k * k) * I_m
    L_o = D2_o - (k * k) * I_m
    A = np.zeros((2 * m, 2 * m))
    A[:m, :m] = (Pm / S) * L_o
    A[:m, m:] = -k * (f[:, None] * L_e - np.diag(f2))
    A[m:, :m] = k * (f[:, None] * np.linalg.inv(L_o))
    A[m:, m:] = (1.0 / S) * L_e
    vals, vecs = eig(A)
    idx = np.argmax(vals.real)
    gam = float(vals[idx].real)
    v = vecs[:, idx].real
    om, psi = v[:m], v[m:]
    chi = solve(L_o, om)
    J = L_e @ psi
    om_f = np.concatenate([[0.0], om, [float(e_dn @ om)]])
    chi_f = np.concatenate([[0.0], chi, [float(e_dn @ chi)]])
    J_bd = E_ee @ J
    J_f = np.concatenate([[J_bd[0]], J, [J_bd[1]]])
    P_nu = (Pm / S) * float(np.sum(w_x * (om_f ** 2)))
    P_eta = (1.0 / S) * float(np.sum(w_x * (J_f ** 2)))
    g_Ek = -0.5 * gam * float(np.sum(w_x * chi_f * om_f))
    return gam, P_nu / P_eta, g_Ek / P_eta


def verify_section_2():
    print("\n" + "=" * 84)
    print("SECTION 2: Exact Unified Finite-Pm Pohozaev-Envelope Theorem & Global Convergence")
    print("=" * 84)
    Pms = [0.01, 0.1, 1.0, 10.0, 100.0, 1e6]
    print(f"{'Pm':>8s} {'n':>2s} {'Lam_C':>9s} {'Lam*':>9s} {'f*':>9s} {'Phi_visc':>9s} "
          f"{'Pnu/Peta':>9s} {'gEk/Peta':>9s} {'id_err':>9s} {'I_n(Pm)':>9s}")
    phi_inf = {}
    f_inf = {}
    for Pm in Pms:
        lam_g = min(1.53, Pm ** (1.0 / 3.0))
        lam_c = brentq(lambda l: solve_unified_inner(l, Pm)[1], 0.5 * lam_g, 1.5 * lam_g, xtol=1e-10)
        _, _, pn_c, ek_c, err_c = solve_unified_inner(lam_c, Pm, with_integrals=True)
        assert abs((pn_c + ek_c) - 0.5) < 1e-6
        assert err_c < 1e-6

        j_u = np.arange(1, 96)
        u = 0.5 * (1.0 - np.cos(np.pi * j_u / 96.0))
        lam_arr = lam_c * (np.sin(0.5 * np.pi * u) ** 2)
        f_arr = np.array([solve_unified_inner(l, Pm)[0] for l in lam_arr])
        lnf = np.log(f_arr)

        for n in (1, 2):
            res = minimize_scalar(
                lambda l: -l * (solve_unified_inner(l, Pm)[0] ** (-2.0 / (3 * n + 1))),
                bounds=(0.15 * lam_c, 0.95 * lam_c), method="bounded", options={"xatol": 1e-9}
            )
            lam_opt = float(res.x)
            f_opt, _, pn_opt, ek_opt, err_opt = solve_unified_inner(lam_opt, Pm, with_integrals=True)
            phi_visc = lam_opt * (f_opt ** (-2.0 / (3 * n + 1)))

            y_int = (lam_arr / lam_opt) * ((f_arr / f_opt) ** (-2.0 / (3 * n + 1)))
            I_num = (3.0 / (3 * n + 1)) * float(np.trapezoid(y_int, lnf))
            left_tail = (3.0 / (3 * n + 1)) * y_int[0] / (1.0 - 2.0 / (3 * n + 1))
            right_tail = (3.0 / (3 * n + 1)) * y_int[-1] / (2.0 / (3 * n + 1))
            I_tot = I_num + left_tail + right_tail

            print(f"{Pm:8.2g} {n:2d} {lam_c:9.6f} {lam_opt:9.6f} {f_opt:9.5f} {phi_visc:9.6f} "
                  f"{pn_opt:9.5f} {ek_opt:9.5f} {err_opt:9.1e} {I_tot:9.5f}")
            assert err_opt < 1e-6
            assert pn_opt + ek_opt < 0.5
            peak_id = (2 * n + 1) * pn_opt + 2 * (n + 1) * ek_opt
            assert abs(peak_id - n) < 1e-5
            if Pm == 1.0:
                assert abs(pn_opt - 0.2) < 1e-7
                assert abs(ek_opt - (3 * n - 1) / (10.0 * (n + 1))) < 1e-6
            if Pm == 1e6:
                assert abs(pn_opt - n / (2.0 * n + 1.0)) < 1e-5
                phi_inf[n] = phi_visc
                f_inf[n] = f_opt

    c_g_harris = (2.0 ** 0.5) * phi_inf[1]
    c_k_harris = (2.0 / f_inf[1]) ** 0.75
    c_g_sin = ((8.0 / np.pi) ** (2.0 / 7.0)) * phi_inf[2]
    c_k_sin = ((8.0 / np.pi) / f_inf[2]) ** (3.0 / 7.0)
    C_D = 8.0 / (np.pi ** 1.5)
    c_g_dawson = (F_PRIME_0 ** (4.0 / 7.0)) * (C_D ** (2.0 / 7.0)) * phi_inf[2]
    c_k_dawson = (F_PRIME_0 ** (-1.0 / 7.0)) * ((C_D / f_inf[2]) ** (3.0 / 7.0))
    print("\nExact high-Pm peak prefactors:")
    print(f"  Harris (n=1):     c_gamma = {c_g_harris:.6f},  c_k = {c_k_harris:.6f}")
    print(f"  Sinusoidal (n=2): c_gamma = {c_g_sin:.6f},  c_k = {c_k_sin:.6f}")
    print(f"  Dawson (n=2):     c_gamma = {c_g_dawson:.6f},  c_k = {c_k_dawson:.6f}")
    assert abs(c_g_harris - 0.615297) < 1e-4
    assert abs(c_g_sin - 0.798428) < 1e-4
    assert abs(c_g_dawson - 0.790031) < 1e-4

    print("\nGlobal physical-space linear MHD eigenmode convergence (Harris, Sinusoidal, Dawson):")
    cases = [
        ("harris",     1, 1e5, 1.0,  0.7038 * (1e5 ** -0.25) * (2.0 ** 0.125)),
        ("harris",     1, 1e6, 1e4,  0.7038 * (1e6 ** -0.25) * (1e4 ** 0.125)),
        ("sinusoidal", 2, 1e5, 1.0,  0.6217 * (1e5 ** (-1.0 / 7.0)) * (2.0 ** (1.0 / 14.0))),
        ("sinusoidal", 2, 1e6, 1.0,  0.6217 * (1e6 ** (-1.0 / 7.0)) * (2.0 ** (1.0 / 14.0))),
        ("sinusoidal", 2, 1e6, 1e4,  0.6217 * (1e6 ** (-1.0 / 7.0)) * (1e4 ** (1.0 / 14.0))),
        ("sinusoidal", 2, 1e7, 1e5,  0.6217 * (1e7 ** (-1.0 / 7.0)) * (1e5 ** (1.0 / 14.0))),
        ("dawson",     2, 1e5, 1.0,  0.4682 * (1e5 ** (-1.0 / 7.0)) * (2.0 ** (1.0 / 14.0))),
        ("dawson",     2, 1e6, 1.0,  0.4682 * (1e6 ** (-1.0 / 7.0)) * (2.0 ** (1.0 / 14.0))),
        ("dawson",     2, 1e6, 1e4,  0.4682 * (1e6 ** (-1.0 / 7.0)) * (1e4 ** (1.0 / 14.0))),
        ("dawson",     2, 1e7, 1e5,  0.4682 * (1e7 ** (-1.0 / 7.0)) * (1e5 ** (1.0 / 14.0))),
    ]
    k_peaks = {}
    for kind, n_exp, S, Pm, k_est in cases:
        res = minimize_scalar(lambda kk: -solve_global_phys_k(kind, S, Pm, kk, N=56)[0],
                              bounds=(0.45 * k_est, 1.6 * k_est), method="bounded", options={"xatol": 5e-4})
        k_pk = float(res.x)
        gam, pn, ek = solve_global_phys_k(kind, S, Pm, k_pk, N=88)
        k_peaks[(kind, S, Pm)] = k_pk
        lhs = (2 * n_exp + 1) * pn + 2 * (n_exp + 1) * ek
        th_pn = 0.2 if Pm == 1.0 else n_exp / (2.0 * n_exp + 1.0)
        th_ek = (3 * n_exp - 1) / (10.0 * (n_exp + 1)) if Pm == 1.0 else 0.0
        print(f"  {kind:10s} (n={n_exp}) S={S:5.0e} Pm={Pm:6.0f} | k*={k_pk:.4f} gam={gam:.5e} | "
              f"Pnu/Peta={pn:.5f} (th={th_pn:.5f}) gEk/Peta={ek:.5f} (th={th_ek:.5f}) | sum={lhs:.4f} (th={n_exp:.1f})")
        assert pn + ek < 0.5
        assert abs(pn - th_pn) / th_pn < 0.10

    print("\nOff-peak wavenumber scan at Pm=1, S=1e6 (verifying k-independent Pnu/Peta -> 1/5 & Coppi bound < 0.5):")
    for kind in ("sinusoidal", "dawson"):
        k_pk = k_peaks[(kind, 1e6, 1.0)]
        print(f"  {kind:10s} (S=1e6, Pm=1, k*={k_pk:.4f}):")
        prev_sum = 1.0
        for mult in (0.25, 0.50, 1.00, 2.00, 3.50):
            kk = mult * k_pk
            gam, pn, ek = solve_global_phys_k(kind, 1e6, 1.0, kk, N=88)
            tot = pn + ek
            print(f"    k={kk:.4f} ({mult:4.2f} k*): gam={gam:.5e} | Pnu/Peta={pn:.5f} (th=0.20000) | "
                  f"gEk/Peta={ek:.5f} | (Pnu+gEk)/Peta={tot:.5f} (<0.5)")
            assert abs(pn - 0.2) < 0.015
            assert tot < 0.5
            assert tot < prev_sum
            prev_sum = tot


# ==============================================================================
# SECTION 3: Corrected Non-Modal Strained Zel'dovich-Dawson Fold Stability
# ==============================================================================

def verify_section_3():
    print("\n" + "=" * 84)
    print("SECTION 3: Corrected Non-Modal Strained Zel'dovich-Dawson Fold Stability (Fixed D1)")
    print("=" * 84)
    x_all, _, e_vec, D1_e, D2_e, D1_o, D2_o = cheb_halfline(N=64, L_map=2.5)
    x = x_all[1:]
    m = len(x)
    f, f2 = dawson_profile_and_d2(x)
    I_m = np.eye(m)
    I2 = np.eye(2 * m)
    X_D1_e = x[:, None] * D1_e
    X_D1_o = x[:, None] * D1_o
    F_diag = f[:, None]
    F2_diag = np.diag(f2)
    psi_init = np.where(x < 30.0, 1.0 / np.cosh(np.minimum(x, 30.0)) ** 2, 0.0)
    psi_init /= float(e_vec @ psi_init)

    # 3A. Pure inflow advection-diffusion check: d_tau psi = d_x^2 psi + x d_x psi
    # Exact spectrum must be <= -1 (zero spurious positive modes!), and psi(0,tau) matches exact Green's fn.
    ev_e = np.sort(np.linalg.eigvals(D2_e + X_D1_e).real)[::-1]
    ev_o = np.sort(np.linalg.eigvals(D2_o + X_D1_o).real)[::-1]
    assert ev_e[0] < -0.999 and ev_o[0] < -0.999
    y_ad = psi_init.copy()
    dt_ad = 0.01
    M_ad = D2_e + X_D1_e
    for step in range(1, 301):
        y_ad = solve(I_m - 0.5 * dt_ad * M_ad, (I_m + 0.5 * dt_ad * M_ad) @ y_ad, check_finite=False)
        if step in (100, 200, 300):
            tau = step * dt_ad
            sig = 0.5 * (np.exp(2.0 * tau) - 1.0)
            val_ex, _ = quad(lambda u: (1.0 / np.cosh(u) ** 2) * np.exp(-u * u / (4.0 * sig)), 0.0, 40.0)
            psi_ex = 2.0 * val_ex / np.sqrt(4.0 * np.pi * sig)
            psi_num = float(e_vec @ y_ad)
            assert abs(psi_num - psi_ex) / psi_ex < 1e-4
    print(f"Pure inflow advection-diffusion verified: top eigs(D2_e+xD1_e) = {ev_e[0]:.6f}, {ev_e[2]:.6f}; "
          f"Green's fn err < 1e-4 at tau=1,2,3.")

    # 3B. Independent stretched finite-difference cross-check of strained eigenvalues at Re_eff=1000
    lam_o, Q_o = eig(D2_o)
    Q_o = Q_o.real
    lam_o = lam_o.real
    Q_o_inv = np.linalg.inv(Q_o)
    FQ_o = F_diag * Q_o

    xe, xo, D1e_fd, D2e_fd, D1o_fd, D2o_fd = fd_stretched_halfline(N=220, Xmax=50.0, L=0.5)
    me, mo = len(xe), len(xo)
    fe_fd, _ = dawson_profile_and_d2(xe)
    fo_fd, f2o_fd = dawson_profile_and_d2(xo)

    print("\nInflow-strain growth-rate shift Delta_gamma_strain/Gamma at Re_eff=1000 (Chebyshev vs independent FD):")
    print(f"{'Pm':>7s} {'k_ref':>7s} {'g_nostr':>9s} {'g_str':>9s} {'dg_both':>9s} {'dg_psi':>9s} {'dg_om':>9s} {'FD_dg':>9s}")
    dg_by_pm = {}
    for Pm in (1.0, 3.0, 10.0, 30.0, 100.0, 300.0):
        S_ref = np.sqrt(1000.0 * Pm)
        k_ref = 0.4682 * (S_ref ** (-1.0 / 7.0)) * ((1.0 + Pm) ** (1.0 / 14.0))
        L_e = D2_e - (k_ref * k_ref) * I_m
        L_o = D2_o - (k_ref * k_ref) * I_m
        B12 = -k_ref * S_ref * (F_diag * L_e - F2_diag)
        B21 = k_ref * S_ref * ((FQ_o * (1.0 / (lam_o - k_ref * k_ref))[None, :]) @ Q_o_inv)
        gs = {}
        for tag, ce, co in (("nostr", 0, 0), ("both", 1, 1), ("psi", 1, 0), ("om", 0, 1)):
            A = np.zeros((2 * m, 2 * m))
            A[:m, :m] = Pm * L_o + co * X_D1_o
            A[:m, m:] = B12
            A[m:, :m] = B21
            A[m:, m:] = L_e + ce * X_D1_e
            gs[tag] = float(np.max(np.linalg.eigvals(A).real))
        dg_both = gs["both"] - gs["nostr"]
        dg_psi = gs["psi"] - gs["nostr"]
        dg_om = gs["om"] - gs["nostr"]
        dg_by_pm[Pm] = dg_both

        # Cross-check with FD at Pm = 1, 10, 100
        fd_str = "      ---"
        if Pm in (1.0, 10.0, 100.0):
            Le_fd = D2e_fd - (k_ref * k_ref) * np.eye(me)
            Lo_fd = D2o_fd - (k_ref * k_ref) * np.eye(mo)
            Lo_fd_inv = np.linalg.inv(Lo_fd)
            g_fd = []
            for inc in (0, 1):
                Afd = np.zeros((mo + me, mo + me))
                Afd[:mo, :mo] = Pm * Lo_fd + inc * (xo[:, None] * D1o_fd)
                Afd[:mo, mo:] = -k_ref * S_ref * (fo_fd[:, None] * Le_fd[1:, :] - np.hstack([np.zeros((mo, 1)), np.diag(f2o_fd)]))
                Afd[mo + 1:, :mo] = k_ref * S_ref * (fo_fd[:, None] * Lo_fd_inv)
                Afd[mo:, mo:] = Le_fd + inc * (xe[:, None] * D1e_fd)
                g_fd.append(float(np.max(np.linalg.eigvals(Afd).real)))
            dg_fd = g_fd[1] - g_fd[0]
            assert abs(dg_fd - dg_both) < 5e-4
            fd_str = f"{dg_fd:+9.5f}"
        print(f"{Pm:7.1f} {k_ref:7.4f} {gs['nostr']:9.5f} {gs['both']:9.5f} {dg_both:+9.5f} "
              f"{dg_psi:+9.5f} {dg_om:+9.5f} {fd_str}")

    assert dg_by_pm[1.0] < -0.10
    assert dg_by_pm[3.0] > 0.05
    assert dg_by_pm[100.0] > 0.45

    # 3C. Non-modal PDE amplification G_psi = max_tau ln|psi(0,tau)/psi(0,0)| (= 2*G_w)
    k0 = 0.80
    T_max = 8.0
    dt = 0.025
    nsteps = int(round(T_max / dt))
    k_mids = k0 * np.exp(-(np.arange(nsteps) + 0.5) * dt)
    L_e_arr = [D2_e - (km * km) * I_m for km in k_mids]
    L_o_arr = [D2_o - (km * km) * I_m for km in k_mids]
    B12_arr = [-km * (F_diag * L_e_arr[i] - F2_diag) for i, km in enumerate(k_mids)]
    B21_arr = [km * ((FQ_o * (1.0 / (lam_o - km * km))[None, :]) @ Q_o_inv) for i, km in enumerate(k_mids)]
    inv_Lo2_arr = [(Q_o * (1.0 / (lam_o - km * km) ** 2)[None, :]) @ Q_o_inv for km in k_mids]

    def run_pde_Gpsi(Re_eff, Pm, tau_cap=None):
        n_run = nsteps if tau_cap is None else min(nsteps, int(round(tau_cap / dt)))
        hdt = 0.5 * dt
        if Pm >= 1e9:
            psi = psi_init.copy()
            pmax = 1.0
            for i in range(n_run):
                km = k_mids[i]
                M = L_e_arr[i] + X_D1_e + (km * km * Re_eff) * (
                    F_diag * (inv_Lo2_arr[i] @ (F_diag * L_e_arr[i] - F2_diag))
                )
                psi = solve(I_m - hdt * M, (I_m + hdt * M) @ psi, check_finite=False)
                val = abs(float(e_vec @ psi))
                if val > pmax:
                    pmax = val
            return np.log(max(pmax, 1e-30))
        S_eta = np.sqrt(Re_eff * Pm)
        y = np.zeros(2 * m)
        y[m:] = psi_init
        pmax = 1.0
        A = np.empty((2 * m, 2 * m))
        for i in range(n_run):
            A[:m, :m] = Pm * L_o_arr[i] + X_D1_o
            A[:m, m:] = S_eta * B12_arr[i]
            A[m:, :m] = S_eta * B21_arr[i]
            A[m:, m:] = L_e_arr[i] + X_D1_e
            y = solve(I2 - hdt * A, (I2 + hdt * A) @ y, check_finite=False)
            val = abs(float(e_vec @ y[m:]))
            if val > pmax:
                pmax = val
        return np.log(max(pmax, 1e-30))

    # Exact strained WKB comparison on steady Dawson fold at Pm=100
    def wkb_steady_Gpsi(Re_eff, Pm, include_strain=True):
        S_eta = np.sqrt(Re_eff * Pm)
        idx = np.linspace(0, nsteps - 1, 65).astype(int)
        taus = (idx + 0.5) * dt
        gs = []
        for i in idx:
            A = np.empty((2 * m, 2 * m))
            A[:m, :m] = Pm * L_o_arr[i] + (X_D1_o if include_strain else 0.0)
            A[:m, m:] = S_eta * B12_arr[i]
            A[m:, :m] = S_eta * B21_arr[i]
            A[m:, m:] = L_e_arr[i] + (X_D1_e if include_strain else 0.0)
            gs.append(max(float(np.max(np.linalg.eigvals(A).real)), 0.0))
        return float(np.trapezoid(gs, taus))

    cg_100 = exact_dawson_cgamma(100.0)
    I2_100 = 3.10615
    print("\nSteady-fold PDE vs Strained WKB vs Naive Asymptotic WKB vs Thinning-Fold (Pm=100, matched G_psi = 2*G_w):")
    print(f"{'Re_eff':>8s} {'Gpsi_PDE':>10s} {'Gw_PDE':>8s} {'WKB_str':>10s} {'WKB_nostr':>10s} {'Asymp_WKB':>10s} {'Thin_fold':>10s}")
    for Re_eff in (100.0, 244.0, 447.0, 1000.0, 3000.0, 10000.0):
        gp_pde = run_pde_Gpsi(Re_eff, 100.0)
        gp_ws = wkb_steady_Gpsi(Re_eff, 100.0, True)
        gp_wn = wkb_steady_Gpsi(Re_eff, 100.0, False)
        g_asymp = cg_100 * (Re_eff ** (2.0 / 7.0))
        print(f"{Re_eff:8.0f} {gp_pde:10.3f} {0.5 * gp_pde:8.3f} {gp_ws:10.3f} {gp_wn:10.3f} "
              f"{I2_100 * g_asymp:10.3f} {0.7 * g_asymp:10.3f}")
        if Re_eff >= 3000.0:
            assert abs(gp_pde - gp_ws) / gp_pde < 0.04

    # Critical Re_eff,c table: Steady-fold PDE vs Thinning-fold closed form at matched G_psi
    cg_cache = {}
    for Pm in (1.0, 3.0, 10.0, 30.0, 50.0, 100.0, 200.0, 300.0, 500.0, 1e6):
        cg_cache[Pm] = exact_dawson_cgamma(Pm)

    print("\nCritical Re_eff,c at MATCHED flux e-folding G_psi (= 2*G_w): Steady-fold PDE vs Thinning-fold closed form:")
    print(f"{'Pm':>6s} | {'Gpsi=3 PDE':>10s} {'Thin':>8s} | {'Gpsi=4 PDE':>10s} {'Thin':>8s} | "
          f"{'Gpsi=6 PDE':>10s} {'Thin':>8s} | {'Gpsi=8 PDE':>10s} {'Thin':>8s}")
    pde_table = {}
    for Pm in (1.0, 3.0, 10.0, 30.0, 100.0, 300.0, 1e12):
        cg = cg_cache[1e6] if Pm >= 1e9 else cg_cache[Pm]
        lbl = "inf" if Pm >= 1e9 else f"{Pm:6.1f}"
        row = f"{lbl:>6s} |"
        pde_table[Pm] = {}
        for Gp in (3.0, 4.0, 6.0, 8.0):
            rc_pde = float(np.exp(brentq(lambda lr: run_pde_Gpsi(np.exp(lr), Pm) - Gp,
                                         np.log(10.0), np.log(20000.0), xtol=1e-3)))
            rc_thin = (Gp / (0.7 * cg)) ** 3.5
            pde_table[Pm][Gp] = (rc_pde, rc_thin)
            row += f" {rc_pde:10.1f} {rc_thin:8.1f} |"
        print(row)

    # Monotonic decrease with Pm toward finite Stokes limit, and huge factor mismatch vs thinning-fold
    for Gp in (3.0, 4.0, 6.0, 8.0):
        assert pde_table[1.0][Gp][0] > pde_table[10.0][Gp][0] > pde_table[100.0][Gp][0] > pde_table[1e12][Gp][0]
        assert pde_table[100.0][Gp][1] > 4.0 * pde_table[100.0][Gp][0]

    return run_pde_Gpsi, cg_cache


# ==============================================================================
# SECTION 4: Phase Map, GKS22 Table I Sensitivity, Spectral Moments & Heuristic Audit
# ==============================================================================

GKS22_RUNS = [
    ("a1", 280,   1,    920,    920, 0.12, 0.06),
    ("a2", 280,  10,     76,    760, 0.10, 0.07),
    ("a3", 280,  50,   12.9,    640, 0.08, 0.08),
    ("a4", 280, 100,    7.0,    700, 0.09, 0.10),
    ("a5", 280, 200,    3.6,    720, 0.09, 0.11),
    ("a6", 280, 300,    2.5,    750, 0.09, 0.12),
    ("a7", 280, 500,   1.45,    720, 0.09, 0.12),
    ("b1", 560,   1,   2200,   2200, 0.14, 0.09),
    ("b2", 560,  10,    189,   1890, 0.12, 0.09),
    ("b3", 560,  50,     33,   1640, 0.10, 0.11),
    ("b4", 560, 100,   18.7,   1870, 0.12, 0.13),
    ("b5", 560, 200,   10.2,   2000, 0.13, 0.16),
    ("b6", 560, 300,    7.2,   2200, 0.14, 0.18),
    ("b7", 560, 500,    4.7,   2300, 0.15, 0.19),
    ("c1", 1120,  1,  10400,  10400, 0.16, 0.12),
    ("c2", 1120, 10,    940,   9400, 0.15, 0.13),
    ("c3", 1120, 50,    163,   8200, 0.13, 0.13),
    ("c4", 1120,100,     82,   8200, 0.13, 0.14),
    ("c5", 1120,200,     47,   9300, 0.15, 0.17),
    ("c6", 1120,300,     33,  10000, 0.16, 0.19),
    ("c7", 1120,500,     22,  11200, 0.18, 0.23),
    ("d1", 2240,  1,  50000,  50000, 0.19, 0.16),
    ("d2", 2240, 10,   4800,  48000, 0.18, 0.17),
    ("d3", 2240, 50,    870,  43000, 0.16, 0.17),
    ("d4", 2240,100,    430,  43000, 0.16, 0.16),
]


def exact_spectral_scales(kp, kstar, kcut, alpha=1.0, beta=19.0 / 9.0, s=1.5, k0=1.0):
    def int_pow(a, b, p):
        if abs(p + 1.0) < 1e-12:
            return np.log(b / a)
        return (b ** (p + 1.0) - a ** (p + 1.0)) / (p + 1.0)

    def moment(m):
        I1 = (kp ** (-s)) * int_pow(k0, kp, m + s) if kp > k0 else 0.0
        I2 = (kp ** alpha) * int_pow(kp, kstar, m - alpha)
        I3 = ((kstar / kp) ** (-alpha)) * (kstar ** beta) * int_pow(kstar, kcut, m - beta)
        return I1 + I2 + I3

    M_m1, M_0, M_1, M_2 = moment(-1.0), moment(0.0), moment(1.0), moment(2.0)
    return M_0 / M_m1, M_1 / M_0, np.sqrt(M_2 / M_0)


def chi_eta_sub(Pm, c_CB=1.0, sigma=0.0):
    val, _ = quad(
        lambda u: np.exp(-(c_CB ** 2 / (1.0 + sigma)) * (1.0 - (1.0 + Pm * u) ** (-(1.0 + sigma))) - u),
        0.0, np.inf, epsabs=1e-12, epsrel=1e-12
    )
    return float(val)


def verify_section_4(run_pde_Gpsi, cg_cache):
    print("\n" + "=" * 84)
    print("SECTION 4: Consistent GKS22 Table I Sensitivity, Spectral Decoupling & Heuristic Audit")
    print("=" * 84)
    print("GKS22 Table I sensitivity (consistent thinning-fold lam*/l_eta & lam*/l_nu vs G_psi,")
    print("plus steady-fold PDE G_psi over full transit T=8 and finite lifetime tau<=2):")
    print(f"{'Run':4s} {'Pm':4s} {'Re':7s} {'Rm':6s} {'Re_eff':7s} | "
          f"{'l*/le(1)':>8s} {'(2)':>6s} {'(3)':>6s} {'(4)':>6s} {'(6)':>6s} | "
          f"{'l*/lnu(3)':>9s} {'(4)':>6s} | {'G_PDE':>6s} {'(t<=2)':>6s}")

    counts_by_G = {Gs: {"I": 0, "II": 0, "III": 0} for Gs in (1.0, 2.0, 3.0, 4.0, 6.0)}
    high_res_info = {}
    for name, N, Pm, Re, Rm, u, B in GKS22_RUNS:
        aA = B / u
        Re_eff = (aA ** 2) * Re
        cg = cg_cache[float(Pm)]
        lles = {}
        llnus = {}
        for Gs in (1.0, 2.0, 3.0, 4.0, 6.0):
            lle = ((0.7 * cg / Gs) ** 0.7) * (Re_eff ** 0.2)
            llnu = lle * (Rm ** -0.5) / (Re ** -0.75)
            lles[Gs] = lle
            llnus[Gs] = llnu
            if lle < 1.0:
                counts_by_G[Gs]["I"] += 1
            elif llnu < 1.0:
                counts_by_G[Gs]["II"] += 1
            else:
                counts_by_G[Gs]["III"] += 1
        if N >= 1120 and Pm <= 100 or name in ("b1", "b2"):
            gp_full = run_pde_Gpsi(Re_eff, float(Pm))
            gp_t2 = run_pde_Gpsi(Re_eff, float(Pm), tau_cap=2.0)
            high_res_info[name] = (lles, llnus, gp_full, gp_t2)
            print(f"{name:4s} {Pm:4d} {Re:7.1f} {Rm:6.0f} {Re_eff:7.1f} | "
                  f"{lles[1.0]:8.3f} {lles[2.0]:6.3f} {lles[3.0]:6.3f} {lles[4.0]:6.3f} {lles[6.0]:6.3f} | "
                  f"{llnus[3.0]:9.3f} {llnus[4.0]:6.3f} | {gp_full:6.2f} {gp_t2:6.2f}")

    print("\nAll 25 GKS22 Table I runs classified consistently by thinning-fold criterion (lam*/l_eta >= 1, lam*/l_nu >= 1):")
    for Gs in (1.0, 2.0, 3.0, 4.0, 6.0):
        c = counts_by_G[Gs]
        print(f"  G_psi = {Gs:3.1f}: Regime I = {c['I']:2d}, Regime II (sub-viscous) = {c['II']:2d}, Regime III (inertial) = {c['III']:2d}")

    # Verify reviewer's exact diagnostic facts on d3, d4, and d1:
    assert high_res_info["d3"][0][3.0] > 1.0 and high_res_info["d3"][1][3.0] < 1.0  # d3 in Regime II at G_psi=3
    assert high_res_info["d4"][0][3.0] > 1.0 and high_res_info["d4"][1][3.0] < 1.0  # d4 in Regime II at G_psi=3
    assert counts_by_G[6.0]["III"] == 1 and counts_by_G[6.0]["II"] == 0  # Only d1 keeps lam* > l_eta at G_psi=6

    print("\nExact Spectral Scale Decoupling (kp = 4, beta = 19/9, Pm = 10):")
    for alpha in (1.0, 5.0 / 3.0):
        print(f"  alpha = {alpha:.4f}:")
        for Rm in (1e4, 5e4, 1e6, 1e8):
            Re = Rm / 10.0
            kstar = np.pi * (Rm ** 0.3) * (10.0 ** 0.2)
            kcut = max(0.5 * np.pi * (Re ** 0.75), 1.5 * kstar)
            k_int, k_ec, k_J = exact_spectral_scales(4.0, kstar, kcut, alpha=alpha)
            print(f"    Rm={Rm:7.0e} | k*={kstar:8.1f} | k_int={k_int:5.2f} | k_ec={k_ec:7.1f} | "
                  f"L_int/lam*={kstar / k_int:7.1f} | k_J/k*={k_J / kstar:5.2f}")

    print("\nHeuristic Sub-Viscous Stokes Drainage Ansatz chi_{eta,sub}(Pm) (sigma=0) & Diagnostic Audit:")
    for c_CB in (0.0, 0.8, 1.0):
        pms = [1.0, 5.0, 10.0, 50.0, 100.0, 1e5]
        chis = [chi_eta_sub(p, c_CB=c_CB, sigma=0.0) for p in pms]
        asymp = float(np.exp(-c_CB ** 2))
        assert abs(chis[-1] - asymp) < 1e-3
        eps_r = [1.0 / (0.85 * 0.5 * c) - 1.0 for c in chis]
        print(f"  c_CB={c_CB:.1f} (e^-c^2={asymp:.4f}): chi_sub(Pm=1,5,10,50,100,inf) = " +
              " ".join(f"{c:.4f}" for c in chis))
        print(f"    -> ansatz large-Rm eps_K/eps_M (f_B=0.85, r_M=0.5): Pm=1:{eps_r[0]:.3f}, "
              f"Pm=10:{eps_r[2]:.3f}, Pm=50:{eps_r[3]:.3f}, Pm=100:{eps_r[4]:.3f}, inf:{eps_r[5]:.3f}")
    pre_tear = 1.0 / 0.85 - 1.0
    pm1_nodrain = 1.0 / (0.85 * 0.5) - 1.0
    pm1_c08 = 1.0 / (0.85 * 0.5 * chi_eta_sub(1.0, c_CB=0.8)) - 1.0
    print(f"  Diagnostic failure vs GKS22 Fig. 11 (f_B=0.85, r_M=0.5):")
    print(f"    Pre-tearing (phi_tear=0):  eps_K/eps_M = {pre_tear:.4f} (flat in Pm, vs GKS22 ~Pm^(1/3) for Pm<=10)")
    print(f"    Pm=1 large-Rm (c_CB=0.0):  eps_K/eps_M = {pm1_nodrain:.4f} (jumps from 0.176, vs GKS22 flat ~0.43-0.50)")
    print(f"    Pm=1 large-Rm (c_CB=0.8):  eps_K/eps_M = {pm1_c08:.4f} (jumps from 0.176, vs GKS22 flat ~0.43-0.50)")
    assert abs(pre_tear - 0.1765) < 1e-3
    assert abs(pm1_nodrain - 1.3529) < 1e-3
    assert abs(pm1_c08 - 2.0165) < 1e-3


def main():
    t_wall0 = time.perf_counter()
    t_cpu0 = time.process_time()

    ts = time.perf_counter()
    verify_section_1()
    print(f"[Sec 1 completed in {time.perf_counter() - ts:.2f}s]")

    ts = time.perf_counter()
    verify_section_2()
    print(f"[Sec 2 completed in {time.perf_counter() - ts:.2f}s]")

    ts = time.perf_counter()
    run_pde_Gpsi, cg_cache = verify_section_3()
    print(f"[Sec 3 completed in {time.perf_counter() - ts:.2f}s]")

    ts = time.perf_counter()
    verify_section_4(run_pde_Gpsi, cg_cache)
    print(f"[Sec 4 completed in {time.perf_counter() - ts:.2f}s]")

    print("\n" + "=" * 84)
    print(f"ALL VERIFICATIONS PASSED | wall={time.perf_counter() - t_wall0:.2f}s | "
          f"cpu={time.process_time() - t_cpu0:.2f}s")
    print("=" * 84)


if __name__ == "__main__":
    main()
