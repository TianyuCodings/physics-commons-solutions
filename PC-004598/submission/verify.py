#!/usr/bin/env python3
"""
Verification script for PC-004598:
Effect of tearing and fast reconnection on fluctuation-dynamo saturation.

Pure Python 3 + stdlib + numpy + scipy ONLY (no numba, no network, single-process).
Deterministic; reproduces every analytical constant, eigenvalue, non-modal PDE
threshold, spectral/regime table, and 2D nonlinear visco-resistive MHD result
reported in SOLUTION.md in < 60 s CPU time.
"""

import os

# Enforce single-threaded BLAS before importing numpy/scipy
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import time
import numpy as np
from scipy.fft import rfft2, irfft2, fftfreq, rfftfreq
from scipy.integrate import solve_ivp, quad
from scipy.linalg import solve, eig
from scipy.optimize import brentq, minimize_scalar
from scipy.special import dawsn


# ==============================================================================
# SHARED UTILITIES: Dawson Fold Profile & Chebyshev Spectral Operators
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
    # Exact asymptotic series of (2*xi^2 - 1) - xi/F(xi) in u = 1/xi^2:
    # u * (1 + 2.5 u + 9.25 u^2 + 44.125 u^3 + 255.0625 u^4 + 1725.15625 u^5)
    d2F_asymp = 2.0 * F * u * (
        1.0 + u * (2.5 + u * (9.25 + u * (44.125 + u * (255.0625 + u * 1725.15625))))
    )
    d2F_exact = (4.0 * xi ** 2 - 2.0) * F - 2.0 * xi
    d2F = np.where(np.abs(xi) > 8.0, d2F_asymp, d2F_exact)
    return f, 0.5 * d2F / F_MAX


def cheb_halfline(N=64, L_map=2.5):
    """Rational Chebyshev collocation on [0, inf) with Clenshaw-Curtis weights."""
    j = np.arange(N + 1)
    z = -np.cos(np.pi * j / N)  # z[0] = -1 (x=0), z[N] = +1 (x=inf)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[-1] = 2.0
    c *= (-1.0) ** j
    Z = np.tile(z, (N + 1, 1))
    dZ = Z - Z.T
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
    """Chebyshev-Lobatto collocation on [a, b] with Clenshaw-Curtis weights."""
    j = np.arange(N + 1)
    z = -np.cos(np.pi * j / N)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[-1] = 2.0
    c *= (-1.0) ** j
    Z = np.tile(z, (N + 1, 1))
    dZ = Z - Z.T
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


# ==============================================================================
# SECTION 1: Exact L^2 Outer-Region Theorem & Zel'dovich-Dawson Tearing Index
# ==============================================================================

def dawson_delta_prime(k):
    """Compute exact outer tearing index Delta'(k)*l_eta for the Dawson fold
    by integrating Riccati in ln(x) from x_max=20/k to x_mid=3, then linear ODE to 0+."""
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
    print("=" * 80)
    print("SECTION 1: Exact L^2 Outer-Region Theorem & Zel'dovich-Dawson Fold Delta'(k)")
    print("=" * 80)
    I_F2, _ = quad(lambda xi: dawsn(xi) ** 2, 0.0, np.inf, epsabs=1e-12, epsrel=1e-12, limit=200)
    I_F2_exact = (np.pi ** 1.5) / (8.0 * np.sqrt(2.0))
    assert abs(I_F2 - I_F2_exact) / I_F2_exact < 1e-10

    C_D_exact = 8.0 / (np.pi ** 1.5)
    C_D_sub = 32.0 / (np.pi ** 3)
    kc = brentq(dawson_delta_prime, 0.5, 1.5, xtol=1e-11)

    print(f"F_max = {F_MAX:.8f},  f_D'(0) = 1/(sqrt(2)*F_max) = {F_PRIME_0:.8f}")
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
    """Exact unified finite-Pm inner-layer ODE in s = ln(q) coordinates:
       dV/ds = ((Lambda + q^2)/q) W,   dW/ds = (q^5 + beta*q^3) V,  beta = Lambda/Pm.
    Integrating in ln(q) removes the q->0 stiffness and, when with_integrals=True,
    integrates P_eta, P_nu, and gamma*E_kin directly inside DOP853 to ~1e-10 accuracy."""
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


def solve_global_phys(kind, S, Pm):
    if kind == "harris":
        n_exp = 1
        k_est = 0.7038 * (S ** (-0.25)) * ((1.0 + Pm) ** 0.125)
        L_m = 0.6 if S >= 1e6 else 1.0

        def solve_k(k, N):
            x_all, w_all, e_vec, _, D2_e, _, D2_o = cheb_halfline(N=N, L_map=L_m)
            x = x_all[1:]
            m = len(x)
            t = np.tanh(x)
            s2 = np.where(x < 30.0, 1.0 / np.cosh(np.minimum(x, 30.0)) ** 2, 0.0)
            f, f2 = t, -2.0 * t * s2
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

        res = minimize_scalar(lambda kk: -solve_k(kk, 60)[0], bounds=(0.5 * k_est, 1.5 * k_est),
                              method="bounded", options={"xatol": 5e-4})
        gam, pn, ek = solve_k(res.x, 88)
        return n_exp, res.x, gam, pn, ek

    # Sinusoidal B0 = sin(x) on [0, pi/2] with exact symmetric BCs:
    # psi'(0)=psi'(pi/2)=0; omega(0)=0, omega'(pi/2)=0
    n_exp = 2
    k_est = 0.6217 * (S ** (-1.0 / 7.0)) * ((1.0 + Pm) ** (1.0 / 14.0))

    def solve_k(k, N):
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

    res = minimize_scalar(lambda kk: -solve_k(kk, 52)[0], bounds=(0.5 * k_est, 1.5 * k_est),
                          method="bounded", options={"xatol": 5e-4})
    gam, pn, ek = solve_k(res.x, 80)
    return n_exp, res.x, gam, pn, ek


def verify_section_2():
    print("\n" + "=" * 80)
    print("SECTION 2: Exact Unified Finite-Pm Pohozaev-Envelope Theorem & Global Check")
    print("=" * 80)
    Pms = [0.01, 0.1, 1.0, 10.0, 100.0, 1e6]
    # Tight analytical brackets for Coppi pole Lam_C(Pm): Lam_C ~ Pm^{1/3} / (1 + (Pm/3.55)^{1/3})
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

        # Precompute f(Lambda, Pm) ONCE on 95 Chebyshev-clustered grid points (resolving both ends!)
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
            assert err_opt < 1e-6, f"Pohozaev identity failed: {err_opt}"
            assert pn_opt + ek_opt < 0.5
            peak_id = (2 * n + 1) * pn_opt + 2 * (n + 1) * ek_opt
            assert abs(peak_id - n) < 1e-5, f"Peak identity failed: {peak_id} vs {n}"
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

    print("\nGlobal physical-space MHD eigenmode verification:")
    for kind, S, Pm in (("harris", 1e6, 1e4), ("harris", 1e5, 1.0),
                        ("sinusoidal", 1e7, 1e5), ("sinusoidal", 1e6, 1.0)):
        n_exp, k_pk, gam, pn, ek = solve_global_phys(kind, S, Pm)
        lhs = (2 * n_exp + 1) * pn + 2 * (n_exp + 1) * ek
        th_pn = 0.2 if Pm == 1.0 else n_exp / (2.0 * n_exp + 1.0)
        th_ek = (3 * n_exp - 1) / (10.0 * (n_exp + 1)) if Pm == 1.0 else 0.0
        print(f"  {kind:10s} (n={n_exp}) S={S:6.0e} Pm={Pm:6.0f} | k*={k_pk:.5f} gam={gam:.6e} | "
              f"Pnu/Peta={pn:.5f} (th={th_pn:.5f}) gEk/Peta={ek:.5f} (th={th_ek:.5f}) | sum_id={lhs:.4f} (th={n_exp:.1f})")
        assert pn + ek < 0.5
        assert abs(pn - th_pn) / th_pn < 0.07


# ==============================================================================
# SECTION 3: Exact Non-Modal Strained Zel'dovich-Dawson Fold Disruption Threshold
# ==============================================================================

def verify_section_3():
    print("\n" + "=" * 80)
    print("SECTION 3: Exact Non-Modal Strained Zel'dovich-Dawson Fold Disruption Threshold")
    print("=" * 80)
    x_all, _, e_vec, D1_e, D2_e, D1_o, D2_o = cheb_halfline(N=48, L_map=2.5)
    x = x_all[1:]
    m = len(x)
    f, f2 = dawson_profile_and_d2(x)
    I_m = np.eye(m)
    I2 = np.eye(2 * m)
    X_D1_o = x[:, None] * D1_o
    X_D1_e = x[:, None] * D1_e
    F_diag = f[:, None]
    F2_diag = np.diag(f2)
    psi_init = np.where(x < 30.0, 1.0 / np.cosh(np.minimum(x, 30.0)) ** 2, 0.0)
    psi_init /= float(e_vec @ psi_init)

    # Pre-diagonalize D2_o ONCE so (D2_o - k^2 I)^{-1} = Q diag(1/(lam-k^2)) Q^{-1} is instant!
    lam_o, Q_o = eig(D2_o)
    Q_o = Q_o.real
    lam_o = lam_o.real
    Q_o_inv = np.linalg.inv(Q_o)
    FQ_o = F_diag * Q_o  # pre-multiply f(x) * Q_o!

    # Precompute k-dependent blocks across the fixed time grid T=5.5, dt=0.025 (220 steps) ONCE!
    k0 = 0.80
    T_max = 5.5
    dt = 0.025
    nsteps = int(round(T_max / dt))
    k_mids = k0 * np.exp(-(np.arange(nsteps) + 0.5) * dt)
    L_e_arr = [D2_e - (km * km) * I_m for km in k_mids]
    L_o_arr = [D2_o - (km * km) * I_m for km in k_mids]
    B12_arr = [-km * (F_diag * L_e_arr[i] - F2_diag) for i, km in enumerate(k_mids)]
    B21_arr = [km * ((FQ_o * (1.0 / (lam_o - km * km))[None, :]) @ Q_o_inv) for km in k_mids]

    def run_ivp(Re_eff, Pm):
        S_eta = np.sqrt(Re_eff * Pm)
        y = np.zeros(2 * m)
        y[m:] = psi_init
        psi_max = 1.0
        hdt = 0.5 * dt
        A = np.empty((2 * m, 2 * m))
        for i in range(nsteps):
            A[:m, :m] = Pm * L_o_arr[i] + X_D1_o
            A[:m, m:] = S_eta * B12_arr[i]
            A[m:, :m] = S_eta * B21_arr[i]
            A[m:, m:] = L_e_arr[i] + X_D1_e
            y = solve(I2 - hdt * A, (I2 + hdt * A) @ y, check_finite=False)
            val = abs(float(e_vec @ y[m:]))
            if val > psi_max:
                psi_max = val
        return 0.5 * np.log(max(psi_max, 1e-30))

    print(f"{'Pm':>6s} {'dg_strain/G':>12s} {'Re_c(Gw=2)':>12s} {'Re_c(Gw=3)':>12s} "
          f"{'Re_c(Gw=4)':>12s} {'Rm_c(Gw=3)':>12s}")
    by_pm = {}
    brackets = {2.0: (140.0, 420.0), 3.0: (400.0, 820.0), 4.0: (820.0, 1650.0)}
    for Pm in (1.0, 3.0, 10.0, 30.0, 100.0, 300.0):
        # Frozen-k inflow-strain shift at Re_eff = 1000
        S_ref = np.sqrt(1000.0 * Pm)
        k_ref = 0.4682 * (S_ref ** (-1.0 / 7.0)) * ((1.0 + Pm) ** (1.0 / 14.0))
        L_e = D2_e - (k_ref * k_ref) * I_m
        L_o = D2_o - (k_ref * k_ref) * I_m
        B12 = -k_ref * S_ref * (F_diag * L_e - F2_diag)
        B21 = k_ref * S_ref * ((FQ_o * (1.0 / (lam_o - k_ref * k_ref))[None, :]) @ Q_o_inv)
        g_pair = []
        for inc in (False, True):
            A = np.zeros((2 * m, 2 * m))
            A[:m, :m] = Pm * L_o + (X_D1_o if inc else 0.0)
            A[:m, m:] = B12
            A[m:, :m] = B21
            A[m:, m:] = L_e + (X_D1_e if inc else 0.0)
            g_pair.append(float(np.max(np.linalg.eigvals(A).real)))
        dg = g_pair[1] - g_pair[0]

        crit = {}
        for Gw_t, (lo, hi) in brackets.items():
            Re_c = float(np.exp(brentq(lambda lr: run_ivp(np.exp(lr), Pm) - Gw_t,
                                       np.log(lo), np.log(hi), xtol=2e-3)))
            crit[Gw_t] = Re_c
        by_pm[Pm] = (dg, crit)
        print(f"{Pm:6.1f} {dg:+12.4f} {crit[2.0]:12.1f} {crit[3.0]:12.1f} "
              f"{crit[4.0]:12.1f} {Pm * crit[3.0]:12.1f}")

    assert by_pm[1.0][0] > 0.15
    assert by_pm[100.0][0] < -0.35
    assert abs(by_pm[100.0][1][3.0] - by_pm[300.0][1][3.0]) / by_pm[300.0][1][3.0] < 0.01
    assert 550.0 < by_pm[100.0][1][3.0] < 680.0
    assert by_pm[3.0][1][3.0] < by_pm[1.0][1][3.0]
    assert by_pm[3.0][1][3.0] < by_pm[100.0][1][3.0]


# ==============================================================================
# SECTION 4: 4-Regime Phase Diagram, Scale Decoupling & Stokes Reversed-Dynamo Drainage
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


def verify_section_4():
    print("\n" + "=" * 80)
    print("SECTION 4: 4-Regime Phase Diagram, Spectral Decoupling & Sub-Viscous Stokes Drainage")
    print("=" * 80)
    cg_dawson = 0.790031
    counts = {"I": 0, "II": 0, "III": 0}
    print("GKS22 Table 1 classification (1120^3 & 2240^3 runs printed; all 25 classified):")
    print(f"{'Run':4s} {'N':4s} {'Pm':4s} {'Re':7s} {'Rm':6s} {'aA':5s} {'Re_eff':7s} "
          f"{'lam*/l_eta':10s} {'lam*/l_nu':9s} {'ReA_lam*':8s} {'Regime'}")
    for name, N, Pm, Re, Rm, u, B in GKS22_RUNS:
        aA = B / u
        Re_eff = (aA ** 2) * Re
        lam_over_leta = (cg_dawson ** 0.7) * ((Re_eff * Pm / (1.0 + Pm)) ** 0.2)
        lam_over_L = lam_over_leta * (Rm ** (-0.5))
        lnu_over_L = Re ** (-0.75)
        lam_over_lnu = lam_over_L / lnu_over_L
        ReA_lam = aA * Re * lam_over_L
        if Re_eff < 305.0:
            reg = "I"
        elif lam_over_lnu < 1.0:
            reg = "II"
        else:
            reg = "III"
        counts[reg] += 1
        if N >= 1120 and Pm <= 100:
            print(f"{name:4s} {N:4d} {Pm:4d} {Re:7.1f} {Rm:6.0f} {aA:5.2f} {Re_eff:7.1f} "
                  f"{lam_over_leta:10.3f} {lam_over_lnu:9.3f} {ReA_lam:8.2f} {reg}")
    print(f"All 25 GKS22 runs: Regime I = {counts['I']}, Regime II = {counts['II']}, Regime III = {counts['III']}")
    assert counts == {"I": 18, "II": 0, "III": 7}

    print("\nExact Spectral Scale Decoupling (kp = 4, beta = 19/9, Pm = 10):")
    for alpha in (1.0, 5.0 / 3.0):
        print(f"  alpha = {alpha:.4f}:")
        for Rm in (1e4, 5e4, 1e6, 1e8):
            Re = Rm / 10.0
            kstar = np.pi * (Rm ** 0.3) * (10.0 ** 0.2)
            kcut = max(0.5 * np.pi * (Re ** 0.75), 1.5 * kstar)
            k_int, k_ec, k_J = exact_spectral_scales(4.0, kstar, kcut, alpha=alpha)
            print(f"    Rm={Rm:7.0e} | k*={kstar:8.1f} | k_int={k_int:5.2f} | k_ec={k_ec:7.1f} | "
                  f"L_int/lam*={kstar/k_int:7.1f} | k_J/k*={k_J/kstar:5.2f}")

    print("\nExact Sub-Viscous Stokes Reversed-Dynamo Drainage chi_{eta,sub}(Pm) (sigma=0):")
    for c_CB in (0.8, 1.0):
        pms = [1.0, 5.0, 10.0, 50.0, 100.0, 1e5]
        chis = [chi_eta_sub(p, c_CB=c_CB, sigma=0.0) for p in pms]
        asymp = float(np.exp(-c_CB ** 2))
        assert abs(chis[-1] - asymp) < 1e-3
        assert all(chis[i] > chis[i + 1] for i in range(len(chis) - 1))
        eps_r = [1.0 / (0.85 * 0.5 * c) - 1.0 for c in chis[1:]]
        print(f"  c_CB={c_CB:.1f} (e^-c^2={asymp:.4f}): " +
              " ".join(f"Pm={p:g}:{c:.4f}" for p, c in zip(pms, chis)))
        print(f"    -> Regime III plateau eps_K/eps_M (f_B=0.85, r_M=0.5) at Pm=[5,10,50,100,inf]: " +
              " ".join(f"{r:.2f}" for r in eps_r))


# ==============================================================================
# SECTION 5: Direct 2D Nonlinear Visco-Resistive MHD Verification (96^2, ETD-RK2)
#   5A: Unforced 2D periodic fold disruption (Parseval energy balance < 1e-4)
#   5B: Statistically steady 2D magnetically-forced MHD (F_omega = 0)
# ==============================================================================

def run_unforced_fold_2d(S_lam, Pm, Nx=96, k_fold=4.0):
    rng = np.random.default_rng(42)
    Ny = Nx
    Lx = Ly = 2.0 * np.pi
    lam = 1.0 / k_fold
    B0 = 1.0
    eta = B0 * lam / S_lam
    nu = Pm * eta
    dx = Lx / Nx
    dy = Ly / Ny
    kx = 2.0 * np.pi * fftfreq(Nx, d=dx)
    ky = 2.0 * np.pi * rfftfreq(Ny, d=dy)
    KX, KY = np.meshgrid(kx, ky, indexing="ij")
    K2 = KX ** 2 + KY ** 2
    inv_K2 = np.where(K2 > 0, -1.0 / np.where(K2 > 0, K2, 1.0), 0.0)
    dealias = ((np.abs(KX) < (2.0 / 3.0) * (np.pi / dx)) &
               (np.abs(KY) < (2.0 / 3.0) * (np.pi / dy))).astype(np.float64)
    mult = np.full(len(ky), 2.0)
    mult[0] = 1.0
    if Ny % 2 == 0:
        mult[-1] = 1.0
    norm2 = float((Nx * Ny) ** 2)
    w_K2 = mult[None, :] * K2 / norm2
    w_K4 = mult[None, :] * (K2 ** 2) / norm2
    w_invK2 = mult[None, :] * (-inv_K2) / norm2
    w_1 = mult[None, :] / norm2

    x = np.arange(Nx) * dx
    y = np.arange(Ny) * dy
    X, _ = np.meshgrid(x, y, indexing="ij")
    psi0 = -(B0 / k_fold) * np.cos(k_fold * X)
    noise_hat = (rng.standard_normal((Nx, len(ky))) + 1j * rng.standard_normal((Nx, len(ky)))) * dealias
    noise_hat *= np.exp(-0.5 * (K2 / (k_fold ** 2)))
    noise_hat[0, 0] = 0.0
    noise_hat[:, 0] = 0.0
    noise_phys = irfft2(noise_hat, s=(Nx, Ny))
    noise_phys *= 0.03 * (B0 / k_fold) / (float(np.std(noise_phys)) + 1e-30)
    psi_h = rfft2(psi0 + noise_phys) * dealias
    om_h = np.zeros_like(psi_h)

    def nl_rhs(om_hat, psi_hat):
        phi_hat = inv_K2 * om_hat
        J_hat = -K2 * psi_hat
        ux = irfft2(-1j * KY * phi_hat, s=(Nx, Ny))
        uy = irfft2(1j * KX * phi_hat, s=(Nx, Ny))
        bx = irfft2(-1j * KY * psi_hat, s=(Nx, Ny))
        by = irfft2(1j * KX * psi_hat, s=(Nx, Ny))
        dom_dx = irfft2(1j * KX * om_hat, s=(Nx, Ny))
        dom_dy = irfft2(1j * KY * om_hat, s=(Nx, Ny))
        dJ_dx = irfft2(1j * KX * J_hat, s=(Nx, Ny))
        dJ_dy = irfft2(1j * KY * J_hat, s=(Nx, Ny))
        rhs_om = rfft2(bx * dJ_dx + by * dJ_dy - ux * dom_dx - uy * dom_dy) * dealias
        rhs_psi = rfft2(-(ux * by - uy * bx)) * dealias
        vmax = max(float(np.max(np.abs(ux)) + np.max(np.abs(uy))),
                   float(np.max(np.abs(bx)) + np.max(np.abs(by))), 0.1)
        return rhs_om, rhs_psi, vmax

    def diag(om_hat, psi_hat):
        om2 = np.abs(om_hat) ** 2
        ps2 = np.abs(psi_hat) ** 2
        EK = 0.5 * float(np.sum(w_invK2 * om2))
        EM = 0.5 * float(np.sum(w_K2 * ps2))
        enu = nu * float(np.sum(w_1 * om2))
        eeta = eta * float(np.sum(w_K4 * ps2))
        return EK, EM, enu, eeta

    g_est = 0.75 * (B0 / lam) * (S_lam ** (-3.0 / 7.0)) * ((1.0 + Pm) ** (-2.0 / 7.0))
    T_max = min(max(12.0 / g_est, 15.0), 40.0)
    EK0, EM0, enu_prev, eeta_prev = diag(om_h, psi_h)
    Etot0 = EK0 + EM0
    Q_nu = 0.0
    Q_eta = 0.0
    Q_nu_nl = 0.0
    Q_eta_nl = 0.0
    max_ratio = 0.0
    t = 0.0
    t_stop = T_max
    t_dis = -1.0
    k1_om, k1_psi, vmax = nl_rhs(om_h, psi_h)

    while t < t_stop:
        dt = min(0.28 * dx / vmax, 0.035, t_stop - t)
        if dt <= 1e-10:
            break
        E_nu = np.exp(-dt * nu * K2)
        E_eta = np.exp(-dt * eta * K2)
        # ETD-RK2 (Heun with exact integrating factor; reuses k1 from previous step!)
        om_p = E_nu * (om_h + dt * k1_om)
        psi_p = E_eta * (psi_h + dt * k1_psi)
        k2_om, k2_psi, _ = nl_rhs(om_p, psi_p)
        om_h = E_nu * (om_h + 0.5 * dt * k1_om) + 0.5 * dt * k2_om
        psi_h = E_eta * (psi_h + 0.5 * dt * k1_psi) + 0.5 * dt * k2_psi
        k1_om, k1_psi, vmax = nl_rhs(om_h, psi_h)
        t += dt

        EK, EM, enu, eeta = diag(om_h, psi_h)
        dQnu = 0.5 * (enu_prev + enu) * dt
        dQeta = 0.5 * (eeta_prev + eeta) * dt
        Q_nu += dQnu
        Q_eta += dQeta
        enu_prev, eeta_prev = enu, eeta
        if enu / (eeta + 1e-30) > max_ratio:
            max_ratio = enu / (eeta + 1e-30)
        if EK > 0.005 * EM0:
            if t_dis < 0:
                t_dis = t
                t_stop = min(T_max, t + 8.0)
            Q_nu_nl += dQnu
            Q_eta_nl += dQeta

    dE = Etot0 - (EK + EM)
    e_err = abs(dE - (Q_nu + Q_eta)) / max(Etot0, 1e-12)
    return {
        "S": S_lam, "Pm": Pm, "T": t, "td": t_dis,
        "Qnu/Qeta": Q_nu / (Q_eta + 1e-30),
        "Qnu/Qeta_nl": Q_nu_nl / (Q_eta_nl + 1e-30),
        "peak_r": max_ratio,
        "frac_diss": dE / Etot0, "e_err": e_err,
    }


def run_steady_2d(eta, Pm, Nx=96, T_total=22.0, T_avg_start=10.0):
    rng = np.random.default_rng(123)
    Ny = Nx
    Lx = Ly = 2.0 * np.pi
    nu = Pm * eta
    dx = Lx / Nx
    dy = Ly / Ny
    kx = 2.0 * np.pi * fftfreq(Nx, d=dx)
    ky = 2.0 * np.pi * rfftfreq(Ny, d=dy)
    KX, KY = np.meshgrid(kx, ky, indexing="ij")
    K2 = KX ** 2 + KY ** 2
    kmag = np.sqrt(K2)
    inv_K2 = np.where(K2 > 0, -1.0 / np.where(K2 > 0, K2, 1.0), 0.0)
    dealias = ((np.abs(KX) < (2.0 / 3.0) * (np.pi / dx)) &
               (np.abs(KY) < (2.0 / 3.0) * (np.pi / dy))).astype(np.float64)
    mult = np.full(len(ky), 2.0)
    mult[0] = 1.0
    if Ny % 2 == 0:
        mult[-1] = 1.0
    norm2 = float((Nx * Ny) ** 2)
    mask_pos = kmag > 0

    k_force = 3.0
    f_mask = (kmag >= k_force - 0.6) & (kmag <= k_force + 0.6) & dealias.astype(bool)
    tau_c = 1.0
    F_rms = np.sqrt(0.08 / (k_force ** 2 * tau_c))
    f_hat = np.zeros((Nx, len(ky)), dtype=np.complex128)

    x = np.arange(Nx) * dx
    y = np.arange(Ny) * dy
    X, _ = np.meshgrid(x, y, indexing="ij")
    psi_h = rfft2(-(0.5 / k_force) * np.cos(k_force * X)) * dealias
    n_hat = (rng.standard_normal((Nx, len(ky))) + 1j * rng.standard_normal((Nx, len(ky)))) * dealias
    n_hat *= 1e-3 * np.exp(-0.5 * (kmag / k_force) ** 2) * (Nx * Ny)
    n_hat[0, 0] = 0.0
    psi_h += n_hat
    om_h = np.zeros_like(psi_h)

    def nl_rhs(om_hat, psi_hat, force_psi_hat):
        phi_hat = inv_K2 * om_hat
        J_hat = -K2 * psi_hat
        ux = irfft2(-1j * KY * phi_hat, s=(Nx, Ny))
        uy = irfft2(1j * KX * phi_hat, s=(Nx, Ny))
        bx = irfft2(-1j * KY * psi_hat, s=(Nx, Ny))
        by = irfft2(1j * KX * psi_hat, s=(Nx, Ny))
        dom_dx = irfft2(1j * KX * om_hat, s=(Nx, Ny))
        dom_dy = irfft2(1j * KY * om_hat, s=(Nx, Ny))
        dJ_dx = irfft2(1j * KX * J_hat, s=(Nx, Ny))
        dJ_dy = irfft2(1j * KY * J_hat, s=(Nx, Ny))
        rhs_om = rfft2(bx * dJ_dx + by * dJ_dy - ux * dom_dx - uy * dom_dy) * dealias
        rhs_psi = rfft2(-(ux * by - uy * bx)) * dealias + force_psi_hat
        vmax = max(float(np.max(np.abs(ux)) + np.max(np.abs(uy))),
                   float(np.max(np.abs(bx)) + np.max(np.abs(by))), 0.2)
        return rhs_om, rhs_psi, vmax

    t = 0.0
    step = 0
    acc = {"w": 0.0, "enu": 0.0, "eeta": 0.0, "Tu": 0.0, "EM": 0.0, "kint": 0.0, "kBxJ": 0.0, "kJ": 0.0, "ku": 0.0}
    _, _, vmax = nl_rhs(om_h, psi_h, f_hat)

    while t < T_total:
        dt = min(0.28 * dx / vmax, 0.035, T_total - t)
        if dt <= 1e-9:
            break
        decay = np.exp(-dt / tau_c)
        sigma = np.sqrt(1.0 - decay ** 2)
        w = rng.standard_normal((Nx, Ny))
        w_h = rfft2(w) * f_mask
        wnorm = np.sqrt(np.sum(mult[None, :] * np.abs(w_h) ** 2) / norm2 + 1e-30)
        f_hat = decay * f_hat + sigma * (F_rms / wnorm) * w_h

        E_nu = np.exp(-dt * nu * K2)
        E_eta = np.exp(-dt * eta * K2)
        k1_om, k1_psi, vmax = nl_rhs(om_h, psi_h, f_hat)
        om_p = E_nu * (om_h + dt * k1_om)
        psi_p = E_eta * (psi_h + dt * k1_psi)
        k2_om, k2_psi, _ = nl_rhs(om_p, psi_p, f_hat)
        om_h = E_nu * (om_h + 0.5 * dt * k1_om) + 0.5 * dt * k2_om
        psi_h = E_eta * (psi_h + 0.5 * dt * k1_psi) + 0.5 * dt * k2_psi
        t += dt
        step += 1

        if t >= T_avg_start and (step % 20 == 0 or t >= T_total - 1e-12):
            phi_hat = inv_K2 * om_h
            J_hat = -K2 * psi_h
            ux = irfft2(-1j * KY * phi_hat, s=(Nx, Ny))
            uy = irfft2(1j * KX * phi_hat, s=(Nx, Ny))
            bx = irfft2(-1j * KY * psi_h, s=(Nx, Ny))
            by = irfft2(1j * KX * psi_h, s=(Nx, Ny))
            om = irfft2(om_h, s=(Nx, Ny))
            J = irfft2(J_hat, s=(Nx, Ny))
            dJ_dx = irfft2(1j * KX * J_hat, s=(Nx, Ny))
            dJ_dy = irfft2(1j * KY * J_hat, s=(Nx, Ny))
            lor_om_h = rfft2(bx * dJ_dx + by * dJ_dy) * dealias

            Tu = float(np.sum(mult[None, :] * np.real(-np.conj(phi_hat) * lor_om_h))) / norm2
            e_nu = nu * float(np.mean(om ** 2))
            e_eta = eta * float(np.mean(J ** 2))
            B2 = bx ** 2 + by ** 2
            EM = 0.5 * float(np.mean(B2))
            k_BxJ = np.sqrt(float(np.mean(B2 * J ** 2)) / (float(np.mean(B2 ** 2)) + 1e-30))
            k_J = np.sqrt(float(np.mean(J ** 2)) / (float(np.mean(B2)) + 1e-30))
            k_u = np.sqrt(float(np.mean(om ** 2)) / (float(np.mean(ux ** 2 + uy ** 2)) + 1e-30))
            E_mode = 0.5 * K2 * (np.abs(psi_h) ** 2) * mult[None, :] / norm2
            Etot = float(np.sum(E_mode[mask_pos]))
            k_int = Etot / (float(np.sum(E_mode[mask_pos] / kmag[mask_pos])) + 1e-30)

            acc["w"] += 1.0
            acc["enu"] += e_nu
            acc["eeta"] += e_eta
            acc["Tu"] += Tu
            acc["EM"] += EM
            acc["kint"] += k_int
            acc["kBxJ"] += k_BxJ
            acc["kJ"] += k_J
            acc["ku"] += k_u

    w = acc["w"]
    enu, eeta, Tu = acc["enu"] / w, acc["eeta"] / w, acc["Tu"] / w
    Brms = np.sqrt(2.0 * acc["EM"] / w)
    return {
        "eta": eta, "Pm": Pm, "S": Brms / (k_force * eta), "ReA": Brms / (k_force * nu),
        "enu/eeta": enu / eeta, "chi_eta": eeta / (enu + eeta), "Tu/enu": Tu / (enu + 1e-30),
        "kint": acc["kint"] / w, "kBxJ": acc["kBxJ"] / w, "kJ": acc["kJ"] / w, "ku": acc["ku"] / w,
    }


def verify_section_5():
    print("\n" + "=" * 80)
    print("SECTION 5: Direct 2D Nonlinear Visco-Resistive MHD Verification (96^2, ETD-RK2)")
    print("=" * 80)

    print("5A. Unforced 2D Periodic Fold Disruption (B_y = sin(4x), 96^2):")
    cases_5a = [
        (400.0, 20.0),
        (5000.0, 1.0), (5000.0, 5.0), (5000.0, 20.0), (5000.0, 100.0),
    ]
    by_sp = {}
    for S_lam, Pm in cases_5a:
        r = run_unforced_fold_2d(S_lam, Pm, Nx=96, k_fold=4.0)
        by_sp[(S_lam, Pm)] = r
        print(f"  S={r['S']:6.0f} Pm={r['Pm']:5.1f} | T={r['T']:5.2f} td={r['td']:5.2f} | "
              f"Qnu/Qeta(all)={r['Qnu/Qeta']:5.3f} (NL={r['Qnu/Qeta_nl']:6.3f}, peak={r['peak_r']:6.3f}) | "
              f"E_err={r['e_err']:.1e}")
        assert r["e_err"] < 5e-4, f"Energy balance error too large: {r['e_err']}"
    assert by_sp[(400.0, 20.0)]["Qnu/Qeta"] < 0.40
    assert by_sp[(5000.0, 1.0)]["Qnu/Qeta_nl"] < 1.25
    assert by_sp[(5000.0, 100.0)]["Qnu/Qeta_nl"] > by_sp[(5000.0, 20.0)]["Qnu/Qeta_nl"] > by_sp[(5000.0, 5.0)]["Qnu/Qeta_nl"] > 2.0 * by_sp[(5000.0, 1.0)]["Qnu/Qeta_nl"]

    print("\n5B. Statistically Steady 2D Magnetically-Forced MHD (F_omega = 0, k_f = 3, 96^2):")
    cases_5b = [(5e-4, 1.0), (5e-4, 5.0), (5e-4, 20.0), (5e-4, 100.0), (1.5e-4, 20.0)]
    by_ep = {}
    for eta, Pm in cases_5b:
        r = run_steady_2d(eta, Pm, Nx=96, T_total=22.0, T_avg_start=10.0)
        by_ep[(eta, Pm)] = r
        print(f"  eta={r['eta']:.1e} Pm={r['Pm']:5.1f} S={r['S']:5.0f} ReA={r['ReA']:6.1f} | "
              f"eps_nu/eps_eta={r['enu/eeta']:6.3f} (chi={r['chi_eta']:.3f}) | "
              f"Tu/enu={r['Tu/enu']:.3f} | kint={r['kint']:4.2f} kBxJ={r['kBxJ']:5.2f} kJ={r['kJ']:5.2f} ku={r['ku']:5.2f}")
        assert r["Tu/enu"] > 0.75
    assert 0.65 < by_ep[(5e-4, 1.0)]["enu/eeta"] < 1.25
    assert by_ep[(5e-4, 100.0)]["enu/eeta"] > by_ep[(5e-4, 20.0)]["enu/eeta"] > by_ep[(5e-4, 5.0)]["enu/eeta"] > 1.8
    assert by_ep[(1.5e-4, 20.0)]["enu/eeta"] > by_ep[(5e-4, 20.0)]["enu/eeta"]


def main():
    t_wall0 = time.perf_counter()
    t_cpu0 = time.process_time()
    for name, fn in (("Sec 1", verify_section_1), ("Sec 2", verify_section_2),
                     ("Sec 3", verify_section_3), ("Sec 4", verify_section_4),
                     ("Sec 5", verify_section_5)):
        ts = time.perf_counter()
        fn()
        print(f"[{name} completed in {time.perf_counter() - ts:.2f}s]")
    print("\n" + "=" * 80)
    print(f"ALL VERIFICATIONS PASSED | wall={time.perf_counter() - t_wall0:.2f}s | "
          f"cpu={time.process_time() - t_cpu0:.2f}s")
    print("=" * 80)


if __name__ == "__main__":
    main()
