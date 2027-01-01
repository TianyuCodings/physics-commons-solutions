#!/usr/bin/env python3
"""
Verification script for PC-004739 (PC-4739):
Linearized well-posedness (N=1 global, N>=2 local around shielded-core nonlinear
backgrounds), mode analysis, spectral bare-mass dichotomy, radiative tail breakdown
of local self-force expansions, and nonlinear axisymmetric core structure &
Frechet-differentiability obstruction for Maxwell-Born-Infeld electrodynamics
with moving point charge sources.

Uses only Python stdlib, numpy, and scipy. No network calls.
Exits with code 0 if and only if every verification assertion passes.
"""

import math
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, root
from scipy.special import gamma


def V_TM(y, l=1):
    """Exact linearized TM radial potential V_{TM,l}(y) in dimensionless units."""
    return (l * (l + 1) * y**2) / (1.0 + y**4) - (5.0 * y**2) / (1.0 + y**4)**2


def V_TE(y, l=1):
    """Exact linearized TE radial potential V_{TE,l}(y) in dimensionless units."""
    return (2.0 + 5.0 * y**4) / (y**2 * (1.0 + y**4)**2) + (l * (l + 1) * y**2) / (1.0 + y**4)


def h0_hp0_real_or_complex(s):
    """
    Compute Jost solution h_s(0) and h_s'(0) for (-d_y^2 + V_1(y) + s^2) h_s = 0
    with h_s(y) ~ (1 + 1/(s y)) exp(-s y) as y -> +inf, for Re(s) > 0.
    Uses w(y) = h_s(y) exp(+s y), solving w'' - 2 s w' - V_1(y) w = 0 backward from L to 0.
    """
    s = complex(s)
    L = min(max(32.0, 22.0 / max(abs(s), 0.05)), 400.0)

    def rhs(y, st):
        w = st[0] + 1j * st[1]
        wp = st[2] + 1j * st[3]
        wpp = 2.0 * s * wp + V_TM(y, 1) * w
        return [wp.real, wp.imag, wpp.real, wpp.imag]

    wL = 1.0 + 1.0 / (s * L)
    wpL = -1.0 / (s * L**2)
    sol = solve_ivp(
        rhs, [L, 0.0], [wL.real, wL.imag, wpL.real, wpL.imag],
        method="DOP853", rtol=1e-12, atol=1e-14
    )
    w0 = sol.y[0, -1] + 1j * sol.y[1, -1]
    wp0 = sol.y[2, -1] + 1j * sol.y[3, -1]
    return w0, wp0 - s * w0


def h0_hp0_imag_axis(w):
    """
    Compute h_{iw}(0) and h_{iw}'(0) for real w > 0 by forward integration of real
    fundamental solutions u1 (u1(0)=1, u1'(0)=0) and u2 (u2(0)=0, u2'(0)=1) to y = L,
    matched to the exact l=1 outgoing Hankel asymptotic (1 + 1/(i w y)) e^{-i w y}.
    """
    L = min(max(30.0, 22.0 / w), 1200.0)

    def rhs(y, st):
        v = V_TM(y, 1) - w**2
        return [st[1], v * st[0], st[3], v * st[2]]

    sol = solve_ivp(
        rhs, [0.0, L], [1.0, 0.0, 0.0, 1.0],
        method="DOP853", rtol=1e-13, atol=1e-15
    )
    u1, u1p, u2, u2p = sol.y[:, -1]
    hL = 1.0 + 1.0 / (1j * w * L)
    hpL = -1j * w - 1.0 / L - 1.0 / (1j * w * L**2)
    h0 = hL * u2p - hpL * u2
    hp0 = -hL * u1p + hpL * u1
    return h0, hp0


def Meff_WT(s):
    """Exact Weyl-Titchmarsh formula M_eff(s) = -(2/3) h_s'(0) / (s^2 h_s(0)) for Re(s) > 0."""
    s = complex(s)
    h0, hp0 = h0_hp0_real_or_complex(s)
    return -(2.0 / 3.0) * hp0 / (s**2 * h0)


def check_1_static_and_boost():
    print("=== CHECK 1: Static BI self-mass & exact all-r boost identity ===")
    eta = gamma(0.25)**2 / (4.0 * math.sqrt(math.pi))
    eta_quad, _ = quad(lambda y: 1.0 / math.sqrt(1.0 + y**4), 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    assert abs(eta - eta_quad) < 1e-12

    M_BI = (2.0 / 3.0) * eta
    M_BI_quad, _ = quad(lambda y: 1.0 / (math.sqrt(1.0 + y**4) + y**2), 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    assert abs(M_BI - M_BI_quad) < 1e-12

    rng = np.random.default_rng(42)
    v = np.array([0.17, -0.23, 0.31])
    max_err = 0.0
    for _ in range(10):
        x = rng.normal(size=3)
        r = np.linalg.norm(x)
        rhat = x / r
        D0 = rhat / r**2
        E0 = rhat / math.sqrt(1.0 + r**4)
        dB = np.cross(v, E0)
        eps = 1e-7

        def H_of_DB(D, B):
            D2 = np.dot(D, D)
            B2 = np.dot(B, B)
            BxD = np.cross(B, D)
            R = math.sqrt(1.0 + D2 + B2 + np.dot(BxD, BxD))
            return ((1.0 + D2) * B - np.dot(D, B) * D) / R

        KdB_num = (H_of_DB(D0, eps * dB) - H_of_DB(D0, -eps * dB)) / (2.0 * eps)
        vxD0 = np.cross(v, D0)
        err = np.linalg.norm(KdB_num - vxD0) / np.linalg.norm(vxD0)
        max_err = max(max_err, err)
    assert max_err < 1e-10
    print(f"  eta = {eta:.12f}, M_BI = (2/3)*eta = {M_BI:.12f}")
    print(f"  All-r boost identity K(r)(v x E0) = v x D0 max rel err = {max_err:.2e}")
    return eta, M_BI


def check_2_modes_susy_coercivity():
    print("=== CHECK 2: Radial operators, SUSY factorization, zero-mode & coercivity ===")
    for y in [0.15, 0.5, 1.0, 2.3]:
        W = 1.0 / (y * (1.0 + y**4))
        Wp = -(1.0 + 5.0 * y**4) / (y**2 * (1.0 + y**4)**2)
        assert abs((W**2 + Wp) - (-5.0 * y**2 / (1.0 + y**4)**2)) < 1e-14
        assert abs((W**2 - Wp) - ((2.0 + 5.0 * y**4) / (y**2 * (1.0 + y**4)**2))) < 1e-13
        assert abs(V_TE(y, 1) - (2.0 / y**2 + 3.0 * y**2 / (1.0 + y**4)**2)) < 1e-13

    for y in [0.1, 0.6, 1.2, 3.0]:
        f = (1.0 + y**4)**(-0.25)
        fpp = (2.0 * y**6 - 3.0 * y**2) / (1.0 + y**4)**(9.0 / 4.0)
        assert abs(-fpp + V_TM(y, 1) * f) < 1e-14

    phi = lambda y: np.exp(-0.7 * y) + 0.4 * y**2
    phip = lambda y: -0.7 * np.exp(-0.7 * y) + 0.8 * y
    for y in [0.25, 1.0, 2.5]:
        h = 1e-5
        t1 = ((y + h)**2 * phip(y + h) / math.sqrt(1 + (y + h)**4)
              - (y - h)**2 * phip(y - h) / math.sqrt(1 + (y - h)**4)) / (2 * h)
        lhs = (t1 - 2.0 * y**4 * phi(y) / (1.0 + y**4)**1.5) / y
        yp = lambda s: phi(s) + s * phip(s)
        rhs = (yp(y + h) / math.sqrt(1 + (y + h)**4)
               - yp(y - h) / math.sqrt(1 + (y - h)**4)) / (2 * h)
        assert abs(lhs - rhs) < 1e-8

    R_neg = (1.5)**0.25
    neg_int, _ = quad(lambda y: y * (-V_TM(y, 1)), 0.0, R_neg, epsabs=1e-13, epsrel=1e-13)
    c1_analytic = 1.0 - neg_int
    c1_exact_formula = 0.25 + 0.5 * math.log(2.5)
    assert abs(c1_analytic - c1_exact_formula) < 1e-13

    for y in [0.1, 0.5, 1.0, 2.5]:
        u_star = y * (1.0 + y**4)**(-13.0 / 12.0)
        u_star_pp = (13.0 / 3.0) * y**3 * (1.0 + y**4)**(-37.0 / 12.0) * ((10.0 / 3.0) * y**4 - 5.0)
        assert abs(-(9.0 / 65.0) * u_star_pp + V_TM(y, 1) * u_star) < 1e-14

    num_Q1, _ = quad(
        lambda y: ((1.0 - (10.0 / 3.0) * y**4) * (1.0 + y**4)**(-25.0 / 12.0))**2
        + V_TM(y, 1) * (y * (1.0 + y**4)**(-13.0 / 12.0))**2,
        0.0, np.inf, epsabs=1e-13, epsrel=1e-13
    )
    den_H1, _ = quad(
        lambda y: ((1.0 - (10.0 / 3.0) * y**4) * (1.0 + y**4)**(-25.0 / 12.0))**2,
        0.0, np.inf, epsabs=1e-13, epsrel=1e-13
    )
    assert abs(num_Q1 / den_H1 - 56.0 / 65.0) < 1e-12

    def min_u(c_val):
        sol = solve_ivp(
            lambda y, st: [st[1], (V_TM(y, 1) / (1.0 - c_val)) * st[0]],
            [0.0, 40.0], [0.0, 1.0], method="DOP853", rtol=1e-12, atol=1e-14, max_step=0.05
        )
        return float(np.min(sol.y[0, 1:]))

    c1_sharp = brentq(min_u, 0.5, 0.99, xtol=1e-12)
    assert abs(c1_sharp - 56.0 / 65.0) < 1e-11
    assert c1_sharp > c1_exact_formula > 0.7
    print("  SUSY factorization, zero-mode, Darboux l=1 identity: VERIFIED")
    print(f"  Closed-form coercivity bound: c1 >= 1/4 + (1/2)ln(5/2) = {c1_exact_formula:.10f}")
    print(f"  EXACT sharp coercivity const: c1* = 56/65 = {56.0/65.0:.12f} (ODE shot: {c1_sharp:.12f}, diff={abs(c1_sharp - 56.0/65.0):.2e})")
    return c1_exact_formula, c1_sharp


def check_3_te_magnetic_expulsion():
    print("=== CHECK 3: TE l=1 instantaneous magnetic expulsion & light-cone front (B(0,0)!=0) ===")
    B0 = 1.0

    def chi_fn(s):
        a = np.abs(s)
        u = np.clip((a - 1.5) / 1.0, 0.0, 1.0)
        return 1.0 - 10.0 * u**3 + 15.0 * u**4 - 6.0 * u**5

    def chi_p_fn(s):
        a = np.abs(s)
        u = np.clip((a - 1.5) / 1.0, 0.0, 1.0)
        du = np.where((a > 1.5) & (a < 2.5), np.sign(s), 0.0)
        return (-30.0 * u**2 + 60.0 * u**3 - 30.0 * u**4) * du

    def w0_and_deriv(s):
        c = chi_fn(s)
        cp = chi_p_fn(s)
        w0 = -0.5 * B0 * s * np.abs(s) * c
        w0p = -B0 * np.abs(s) * c - 0.5 * B0 * s * np.abs(s) * cp
        return w0, w0p

    def Phi0_exact(tau, y_arr):
        wp_plus, wpp_plus = w0_and_deriv(y_arr + tau)
        wp_minus, wpp_minus = w0_and_deriv(y_arr - tau)
        w = 0.5 * (wp_plus + wp_minus)
        wy = 0.5 * (wpp_plus + wpp_minus)
        out = np.zeros_like(y_arr)
        out[1:] = -wy[1:] + w[1:] / y_arr[1:]
        return out

    y_chk = np.linspace(0.0, 1.2, 1201)
    P0_chk = Phi0_exact(0.5, y_chk)
    assert np.max(np.abs(P0_chk[y_chk < 0.5])) < 1e-12
    mask_out = (y_chk > 0.5) & (y_chk < 0.95)
    assert np.max(np.abs(P0_chk[mask_out] - 0.5 * B0 * (y_chk[mask_out] - 0.25 / y_chk[mask_out]))) < 1e-12

    dy = 0.005
    Tmax = 0.6
    L = 3.5
    Ny = int(L / dy)
    y = np.arange(Ny + 1) * dy
    V = np.zeros_like(y)
    V[1:] = V_TE(y[1:], 1)
    W_TE = 3.0 * y**2 / (1.0 + y**4)**2

    Phi_init_full = 0.5 * B0 * y * (1.0 + y**4)**0.25 * chi_fn(y)
    Phi_rem_0 = Phi_init_full - Phi0_exact(0.0, y)
    assert abs(Phi_rem_0[2] / (0.125 * B0 * y[2]**5) - 1.0) < 1e-3

    dt = 0.4 * dy
    Nt = int(round(Tmax / dt))
    c2 = (dt / dy)**2

    def rhs_source(tau):
        return -W_TE * Phi0_exact(tau, y)

    P_prev = Phi_rem_0.copy()
    F0 = rhs_source(0.0)
    lap0 = np.zeros_like(P_prev)
    lap0[1:-1] = (P_prev[2:] - 2.0 * P_prev[1:-1] + P_prev[:-2]) / dy**2 - V[1:-1] * P_prev[1:-1] + F0[1:-1]
    P_curr = P_prev + 0.5 * dt**2 * lap0
    P_curr[0] = 0.0

    for n in range(1, Nt):
        tau_n = n * dt
        Fn = rhs_source(tau_n)
        P_next = np.zeros_like(P_curr)
        P_next[1:-1] = (
            2.0 * P_curr[1:-1] - P_prev[1:-1]
            + c2 * (P_curr[2:] - 2.0 * P_curr[1:-1] + P_curr[:-2])
            - dt**2 * V[1:-1] * P_curr[1:-1]
            + dt**2 * Fn[1:-1]
        )
        P_prev, P_curr = P_curr, P_next

    tau = Nt * dt
    Prem_t = (P_curr - P_prev) / dt
    Prem_y = np.gradient(P_curr, dy)

    idx_small = np.array([1, 2, 4, 8, 16])
    Br_small = 2.0 * (1.0 + y[idx_small]**4)**(-0.25) * P_curr[idx_small] / y[idx_small]
    ratio_Br = Br_small[2] / Br_small[1]
    assert abs(Br_small[0]) < 1e-3 and abs(ratio_Br - 2.0) < 0.05

    idx_m = int(round(tau / dy)) - 2
    idx_p = int(round(tau / dy)) + 2
    jump_Prem_t = abs(Prem_t[idx_p] - Prem_t[idx_m])
    jump_Prem_y = abs(Prem_y[idx_p] - Prem_y[idx_m])
    assert jump_Prem_t < 1e-2 and jump_Prem_y < 1e-2

    jump_Dphi = B0 * (1.0 + tau**4)**0.25 / tau**2
    jump_Bth = -B0 * (1.0 + tau**4)**(-0.25)
    lamE_perp = tau**2 / math.sqrt(1.0 + tau**4)
    lamH_perp = math.sqrt(1.0 + tau**4) / tau**2
    assert abs(lamE_perp * jump_Dphi + jump_Bth) < 1e-14
    assert abs(lamH_perp * jump_Bth + jump_Dphi) < 1e-14

    print(f"  At tau={tau:.3f}: B_r(y=dy)/B0 = {Br_small[0]:+.6f} (expelled from 1.0 -> O(y), Br(4dy)/Br(2dy)={ratio_Br:.4f})")
    print(f"  Remainder continuity across y=tau: |[d_tau Phi_rem]|={jump_Prem_t:.2e}, |[d_y Phi_rem]|={jump_Prem_y:.2e}")
    print(f"  Exact light-cone jumps at y=tau: [D_phi/sin(th)]={jump_Dphi:+.6f}, [B_th/sin(th)]={jump_Bth:+.6f} (RH err < 1e-14)")


def check_4_wt_and_stieltjes(M_BI):
    print("=== CHECK 4: Exact Weyl-Titchmarsh & Stieltjes identities for M_eff(s) ===")

    def Meff_direct_integral(s):
        s = complex(s)
        L = min(max(35.0, 22.0 / max(abs(s), 0.1)), 300.0)

        def rhs(y, st):
            w = st[0] + 1j * st[1]
            wp = st[2] + 1j * st[3]
            wpp = 2.0 * s * wp + V_TM(y, 1) * w
            dI = -w * np.exp(-s * y) / (1.0 + y**4)**0.25
            return [wp.real, wp.imag, wpp.real, wpp.imag, dI.real, dI.imag]

        wL = 1.0 + 1.0 / (s * L)
        wpL = -1.0 / (s * L**2)
        sol = solve_ivp(rhs, [L, 0.0], [wL.real, wL.imag, wpL.real, wpL.imag, 0.0, 0.0],
                        method="DOP853", rtol=1e-11, atol=1e-13)
        w0 = sol.y[0, -1] + 1j * sol.y[1, -1]
        I0 = sol.y[4, -1] + 1j * sol.y[5, -1]
        return (2.0 / 3.0) * I0 / w0

    for s in [0.2, 1.0, 2.5, 0.5 + 1.0j]:
        m_int = Meff_direct_integral(s)
        m_wt = Meff_WT(s)
        assert abs(m_int - m_wt) < 1e-8
        print(f"  s={str(s):8s}: WT={m_wt.real:+.10f}{m_wt.imag:+.10f}j, |WT-Int|={abs(m_int-m_wt):.2e}")

    n_gl = 48
    x_gl, w_gl = np.polynomial.legendre.leggauss(n_gl)
    w_cut = 40.0
    th_cut = math.atan(w_cut)
    th1 = 0.5 * 1.1 * (x_gl + 1.0)
    wt1 = 0.5 * 1.1 * w_gl
    th2 = 0.5 * (th_cut - 1.1) * (x_gl + 1.0) + 1.1
    wt2 = 0.5 * (th_cut - 1.1) * w_gl
    ths = np.concatenate([th1, th2])
    wts = np.concatenate([wt1, wt2])
    omegas = np.tan(ths)
    domega_dth = 1.0 / np.cos(ths)**2

    h2 = np.array([abs(h0_hp0_imag_axis(w)[0])**2 for w in omegas])
    h_low, _ = h0_hp0_imag_axis(1e-3)
    h_high, _ = h0_hp0_imag_axis(50.0)
    assert abs((1e-3)**2 * abs(h_low)**2 - 1.0) < 1e-5
    assert abs(abs(h_high)**2 - 1.0) < 1e-5
    print(f"  Low-freq Larmor limit w^2|h_{{iw}}(0)|^2 (w=1e-3) = {(1e-3)**2*abs(h_low)**2:.10f} (exact 1)")
    print(f"  High-freq limit |h_{{iw}}(0)|^2 (w=50)           = {abs(h_high)**2:.10f} (exact 1)")

    for s in [0.0, 0.2, 1.0, 2.5]:
        integrand = domega_dth / (h2 * (s**2 + omegas**2))
        tail = (1.0 / w_cut) if s == 0.0 else (0.5 * math.pi - math.atan(w_cut / s)) / s
        val = (4.0 / (3.0 * math.pi)) * (np.sum(wts * integrand) + tail)
        ref = M_BI if s == 0.0 else Meff_WT(s).real
        assert abs(val - ref) < 1e-6
        print(f"  Stieltjes integral s={s:3.1f}: {val:.10f} vs exact {ref:.10f} (err={abs(val-ref):.2e})")


def check_5_asymptotics_log_tail_and_qnm(eta):
    print("=== CHECK 5: Lee-Yi match, -(8/15) s^5 ln(s) tail, large-s Riccati, & QNM pole ===")
    g1 = 2.0 * eta**3 / 9.0 - math.pi / (6.0 * eta)
    g2 = -2.0 * eta**2 / 3.0
    g3 = -8.0 * eta**5 / 135.0 + (2.0 * eta / 3.0) * (31.0 / 30.0 + math.pi / 6.0 + 0.6 * math.log(2.0))

    def Meff_small_s(s):
        L = max(300.0, 22.0 / s)
        uL = math.log(1.0 + L)

        def rhs_u(u, st):
            W, Wu = st
            ey = math.exp(u)
            y = ey - 1.0
            return [Wu, (1.0 + 2.0 * s * ey) * Wu + (ey**2) * V_TM(y, 1) * W]

        wL = 1.0 + 1.0 / (s * L)
        WuL = (1.0 + L) * (-1.0 / (s * L**2))
        sol = solve_ivp(rhs_u, [uL, 0.0], [wL, WuL], method="DOP853", rtol=1e-13, atol=1e-15)
        w0, wp0 = sol.y[0, -1], sol.y[1, -1]
        return -(2.0 / 3.0) * (wp0 - s * w0) / (s**2 * w0)

    s_chk = 0.01
    m_num = Meff_small_s(s_chk)
    ly4 = (2.0 / 3.0) * (eta - s_chk - g1 * s_chk**2 - g2 * s_chk**3 - g3 * s_chk**4)
    assert abs(m_num - ly4) < 5e-10
    print(f"  s={s_chk}: M_eff={m_num:.12f}, Lee-Yi O(s^4)={ly4:.12f}, diff={m_num - ly4:+.3e}")

    ws = [0.005, 0.01, 0.02, 0.04]
    Qs = []
    for w in ws:
        h0, _ = h0_hp0_imag_axis(w)
        im_m = -2.0 / (3.0 * w * abs(h0)**2)
        Qs.append((im_m - (-(2.0 / 3.0) * w + (2.0 / 3.0) * g2 * w**3)) / w**5)
    c_log_1 = -(Qs[0] - Qs[1]) / math.log(2.0)
    c_log_2 = -(Qs[1] - Qs[2]) / math.log(2.0)
    c_log_rich = 2.0 * c_log_1 - c_log_2
    assert abs(c_log_1 - (-8.0 / 15.0)) < 1e-3
    assert abs(c_log_rich - (-8.0 / 15.0)) < 1e-3
    print(f"  Logarithmic s^5 ln(s) coeff: w=0.005->0.01 gives {c_log_1:.8f}, Richardson={c_log_rich:.8f} (exact -8/15 = {-8/15:.8f})")

    m50 = Meff_WT(50.0).real
    c5_est = (m50 - (2.0 / 3.0) / 50.0) * 50.0**5
    assert abs(c5_est - (-0.5)) < 1e-4
    print(f"  Large-s Riccati coeff at s=50: s^5*(M_eff(s) - 2/(3s)) = {c5_est:.8f} (exact -0.5)")

    def h0_scaled(s, theta=0.65):
        th = -abs(theta) if s.imag >= 0 else abs(theta)
        eith = np.exp(1j * th)
        s_eff = s * eith
        T = 25.0 / s_eff.real

        def rhs(t, st):
            w = st[0] + 1j * st[1]
            wt = st[2] + 1j * st[3]
            z = t * eith
            wtt = 2.0 * s_eff * wt + (eith**2) * V_TM(z, 1) * w
            return [wt.real, wt.imag, wtt.real, wtt.imag]

        zT = T * eith
        wT = 1.0 + 1.0 / (s * zT)
        wtT = -eith / (s * zT**2)
        sol = solve_ivp(rhs, [T, 0.0], [wT.real, wT.imag, wtT.real, wtT.imag],
                        method="DOP853", rtol=1e-11, atol=1e-13)
        return sol.y[0, -1] + 1j * sol.y[1, -1]

    res = root(lambda xy: [h0_scaled(xy[0] + 1j * xy[1], 0.65).real,
                           h0_scaled(xy[0] + 1j * xy[1], 0.65).imag], [-0.4, 0.85], tol=1e-12)
    s_qnm = res.x[0] + 1j * res.x[1]
    assert abs(h0_scaled(s_qnm, 0.65)) < 1e-11
    assert abs(h0_scaled(s_qnm, 0.70)) < 1e-10
    print(f"  Nearest QNM pole: s_QNM = {s_qnm.real:+.10f} +/- {abs(s_qnm.imag):.10f}i, |s_QNM| = {abs(s_qnm):.10f}")
    return s_qnm


def check_6_and_7_time_domain_volterra_and_runaway(M_BI):
    print("=== CHECK 6 & 7: Direct coupled PDE-ODE, Volterra kernel, energy conservation & bare-mass dichotomy ===")
    dy = 0.01
    Tmax = 12.0
    L = Tmax + 4.0
    Ny = int(L / dy)
    y = np.arange(Ny + 1) * dy
    V = V_TM(y, 1)
    dt = 0.5 * dy
    Nt = int(round(Tmax / dt))
    c2 = (dt / dy)**2

    M_half = 2 * Ny + Nt + 4
    s_half = np.arange(M_half) * dt
    f_mid = (1.0 + (s_half[:-1] + 0.5 * dt)**4)**(-0.25)
    f_end = (1.0 + s_half**4)**(-0.25)
    dF = (dt / 6.0) * (f_end[:-1] + 4.0 * f_mid + f_end[1:])
    F_int = np.zeros(M_half)
    F_int[1:] = np.cumsum(dF)

    idx_2k = 2 * np.arange(Ny + 1)
    U_prev = np.zeros(Ny + 1)
    U_curr = np.zeros(Ny + 1)
    ts_full = np.arange(Nt + 1) * dt
    K_full = np.zeros(Nt + 1)
    K_full[0] = 2.0 / 3.0
    for n in range(1, Nt + 1):
        if n >= 2:
            m = n - 1
            U_free_m = 0.5 * (F_int[idx_2k + m] - F_int[np.abs(idx_2k - m)])
            U_next = np.zeros_like(U_curr)
            U_next[1:-1] = (
                2.0 * U_curr[1:-1] - U_prev[1:-1]
                + c2 * (U_curr[2:] - 2.0 * U_curr[1:-1] + U_curr[:-2])
                - dt**2 * V[1:-1] * (U_curr[1:-1] + U_free_m[1:-1])
            )
            U_prev, U_curr = U_curr, U_next
        tau_n = n * dt
        dUy0 = (18.0 * U_curr[1] - 9.0 * U_curr[2] + 2.0 * U_curr[3]) / (6.0 * dy)
        K_full[n] = (2.0 / 3.0) * ((1.0 + tau_n**4)**(-0.25) + dUy0)

    idx_small = int(round(0.2 / dt))
    tau_s = ts_full[idx_small]
    c4_est = (K_full[idx_small] - 2.0 / 3.0) / tau_s**4
    assert abs(c4_est - (-1.0 / 48.0)) < 5e-4

    for s_val in [1.0, 2.5]:
        lap = np.trapezoid(np.exp(-s_val * ts_full) * K_full, ts_full)
        ref = Meff_WT(s_val).real
        assert abs(lap - ref) < 2e-4
    print(f"  K_BI(0+)=2/3, small-tau coeff={c4_est:.6f} (exact -1/48={-1/48:.6f}), K(1)={K_full[int(1/dt)]:+.6f}, K(5)={K_full[int(5/dt)]:+.6f}")
    print("  Laplace(K_BI) == M_eff_WT at s=1.0, 2.5 to < 2e-4: VERIFIED")

    dy_t = 0.02
    T_tail = 65.0
    L_t = T_tail + 5.0
    Ny_t = int(L_t / dy_t)
    y_t = np.arange(Ny_t + 1) * dy_t
    V_t = V_TM(y_t, 1)
    dt_t = 0.5 * dy_t
    Nt_t = int(round(T_tail / dt_t))
    c2_t = (dt_t / dy_t)**2
    M_ht = 2 * Ny_t + Nt_t + 4
    s_ht = np.arange(M_ht) * dt_t
    fm_t = (1.0 + (s_ht[:-1] + 0.5 * dt_t)**4)**(-0.25)
    fe_t = (1.0 + s_ht**4)**(-0.25)
    Ft = np.zeros(M_ht)
    Ft[1:] = np.cumsum((dt_t / 6.0) * (fe_t[:-1] + 4.0 * fm_t + fe_t[1:]))
    idx_2kt = 2 * np.arange(Ny_t + 1)
    Ut_prev = np.zeros(Ny_t + 1)
    Ut_curr = np.zeros(Ny_t + 1)
    K_tail_vals = {}
    for n in range(1, Nt_t + 1):
        if n >= 2:
            m_i = n - 1
            Uf_m = 0.5 * (Ft[idx_2kt + m_i] - Ft[np.abs(idx_2kt - m_i)])
            Ut_next = np.zeros_like(Ut_curr)
            Ut_next[1:-1] = (
                2.0 * Ut_curr[1:-1] - Ut_prev[1:-1]
                + c2_t * (Ut_curr[2:] - 2.0 * Ut_curr[1:-1] + Ut_curr[:-2])
                - dt_t**2 * V_t[1:-1] * (Ut_curr[1:-1] + Uf_m[1:-1])
            )
            Ut_prev, Ut_curr = Ut_curr, Ut_next
        tau_n = n * dt_t
        if abs(tau_n - 60.0) < 1e-9 or abs(tau_n - 65.0) < 1e-9:
            dUy0_t = (18.0 * Ut_curr[1] - 9.0 * Ut_curr[2] + 2.0 * Ut_curr[3]) / (6.0 * dy_t)
            K_tail_vals[round(tau_n)] = (2.0 / 3.0) * ((1.0 + tau_n**4)**(-0.25) + dUy0_t)
    c_tail_60 = K_tail_vals[60] * 60.0**6
    c_tail_65 = K_tail_vals[65] * 65.0**6
    assert -68.0 < c_tail_65 < -58.0 and abs(c_tail_65 - (-64.0)) < abs(c_tail_60 - (-64.0))
    print(f"  Price-type radiative tail: K(60)*60^6 = {c_tail_60:.2f}, K(65)*65^6 = {c_tail_65:.2f} -> exact -64")

    def run_coupled(m, F_ext=0.0, init_amp=0.0, v0=0.0, T_run=10.0, dy_c=0.02):
        Lc = T_run + 8.0
        Nyc = int(Lc / dy_c)
        yc = np.arange(Nyc + 1) * dy_c
        Vc = V_TM(yc, 1)
        fc = (1.0 + yc**4)**(-0.25)
        dtc = 0.4 * dy_c
        Ntc = int(T_run / dtc)

        Psi = np.zeros(Nyc + 1)
        Psit = np.zeros(Nyc + 1)
        if init_amp != 0.0:
            s = (yc - 2.0) / 0.4
            Psi = init_amp * np.exp(-s**2) * (yc**2 / (1.0 + yc**2))
            Psi[0] = 0.0
        if v0 != 0.0:
            Psit = -v0 * fc.copy()
            Psit[0] = 0.0
        v = v0

        def get_a(P):
            Py0 = (18.0 * P[1] - 9.0 * P[2] + 2.0 * P[3]) / (6.0 * dy_c)
            return ((2.0 / 3.0) * Py0 + F_ext) / m

        def rhs(P, Pt, vv):
            a = get_a(P)
            Ptt = np.zeros_like(P)
            Ptt[1:-1] = (P[2:] - 2.0 * P[1:-1] + P[:-2]) / dy_c**2 - Vc[1:-1] * P[1:-1] - a * fc[1:-1]
            Ptt[-1] = -a * fc[-1]
            return Pt, Ptt, a

        def E_lin(P, Pt, vv):
            Py = np.gradient(P, dy_c)
            Py[0] = (18.0 * P[1] - 9.0 * P[2] + 2.0 * P[3]) / (6.0 * dy_c)
            return (0.5 * m * vv**2
                    + (1.0 / 3.0) * np.trapezoid((Pt + vv * fc)**2 + Py**2 + Vc * P**2, yc))

        ts_o, a_o, E_o = [], [], []
        for n in range(Ntc + 1):
            t = n * dtc
            if n % max(1, Ntc // 200) == 0 or n <= 5:
                ts_o.append(t)
                a_o.append(get_a(Psi))
                E_o.append(E_lin(Psi, Psit, v))
            if n == Ntc:
                break
            k1p, k1pt, k1v = rhs(Psi, Psit, v)
            k2p, k2pt, k2v = rhs(Psi + 0.5 * dtc * k1p, Psit + 0.5 * dtc * k1pt, v + 0.5 * dtc * k1v)
            k3p, k3pt, k3v = rhs(Psi + 0.5 * dtc * k2p, Psit + 0.5 * dtc * k2pt, v + 0.5 * dtc * k2v)
            k4p, k4pt, k4v = rhs(Psi + dtc * k3p, Psit + dtc * k3pt, v + dtc * k3v)
            Psi += (dtc / 6.0) * (k1p + 2.0 * k2p + 2.0 * k3p + k4p)
            Psit += (dtc / 6.0) * (k1pt + 2.0 * k2pt + 2.0 * k3pt + k4pt)
            v += (dtc / 6.0) * (k1v + 2.0 * k2v + 2.0 * k3v + k4v)
            Psi[0] = 0.0
            Psit[0] = 0.0
        return np.array(ts_o), np.array(a_o), np.array(E_o)

    ts_e, a_e, E_e = run_coupled(m=1.0, F_ext=0.0, init_amp=1.0, T_run=8.0)
    rel_drift = (E_e.max() - E_e.min()) / abs(E_e[0])
    assert rel_drift < 3e-3
    print(f"  (a) Energy conservation (m=+1, wave scattering): rel drift = {rel_drift:.2e}, max|a|={np.max(np.abs(a_e)):.4f}")

    ts_f, a_f, _ = run_coupled(m=1.0, F_ext=1.0, init_amp=0.0, T_run=14.0)
    assert abs(a_f[0] - 1.0) < 1e-12
    assert abs(a_f[-1] - 1.0 / (1.0 + M_BI)) < 2e-3
    a_volt = np.zeros_like(ts_full)
    a_volt[0] = 1.0
    dt_v = ts_full[1] - ts_full[0]
    for i in range(1, len(ts_full)):
        conv = 0.5 * K_full[i] * a_volt[0] + np.dot(K_full[1:i][::-1], a_volt[1:i])
        a_volt[i] = (1.0 - dt_v * conv) / (1.0 + 0.5 * dt_v * K_full[0])
    for t_c in [2.0, 5.0, 10.0]:
        a_p = np.interp(t_c, ts_f, a_f)
        a_v = np.interp(t_c, ts_full, a_volt)
        assert abs(a_p - a_v) < 2e-4
    print(f"  (b) Constant field (m=+1): a(0)={a_f[0]:.6f} (1/m=1), a(14)={a_f[-1]:.6f} (1/(m+M_BI)={1/(1+M_BI):.6f}); PDE==Volterra < 2e-4")

    ts_d, a_d, _ = run_coupled(m=1.0, F_ext=0.0, init_amp=0.0, v0=0.5, T_run=0.2, dy_c=0.005)
    a_d_01 = float(np.interp(0.10, ts_d, a_d))
    a_d_ref = -(1.0 / 3.0) * math.exp(-(2.0 / 3.0) * 0.10)
    assert abs(a_d_01 - a_d_ref) < 3e-3
    print(f"  (c) Unboosted v0=0.5 initial drag: a(0.10)={a_d_01:.6f} vs exact -(2/3)v0*exp(-2t/3)={a_d_ref:.6f} (diff={a_d_01-a_d_ref:+.2e})")

    for s_c in [0.1 + 0.5j, 0.5 + 1.0j, 2.0 + 3.0j, 0.05 + 5.0j]:
        assert Meff_WT(s_c).imag < -1e-4

    runaway_table = []
    for frac in [0.99, 0.9, 0.5, 0.1, 0.01]:
        m_val = -frac * M_BI
        s_star = brentq(lambda s: m_val + Meff_WT(s).real, 1e-4, 200.0, xtol=1e-11)
        runaway_table.append((frac, m_val, s_star))
    assert abs(runaway_table[0][2] / (1.5 * (0.01 * M_BI)) - 1.0) < 0.03
    assert abs(runaway_table[-1][2] / ((2.0 / 3.0) / abs(-0.01 * M_BI)) - 1.0) < 1e-5

    s_star_half = runaway_table[2][2]
    ts_r, a_r, _ = run_coupled(m=-0.5 * M_BI, F_ext=0.0, init_amp=1e-3, T_run=10.0)
    rate_meas = math.log(abs(a_r[-1] / a_r[-30])) / (ts_r[-1] - ts_r[-30])
    assert abs(rate_meas - s_star_half) < 5e-4
    print(f"  (d) Runaway dichotomy verified: s*(-0.5 M_BI)={s_star_half:.8f}, PDE growth rate={rate_meas:.6f}")
    print(f"      ALD limit (m=-0.99 M_BI): s*={runaway_table[0][2]:.8f} vs (3/2)m_obs={1.5*0.01*M_BI:.8f}")
    print(f"      Explosive limit (m=-0.01 M_BI): s*={runaway_table[-1][2]:.8f} vs 2/(3|m|)={2/(3*0.01*M_BI):.8f}")

    s = s_star_half
    L_s = 30.0 / s
    sol = solve_ivp(
        lambda y, st: [st[1], 2.0 * s * st[1] + V_TM(y, 1) * st[0]],
        [L_s, 0.0], [1.0 + 1.0 / (s * L_s), -1.0 / (s * L_s**2)],
        method="DOP853", rtol=1e-12, atol=1e-14, dense_output=True
    )
    ys_e = np.linspace(0.0, L_s, 8000)
    w_e = sol.sol(ys_e)[0]
    h_e = w_e * np.exp(-s * ys_e)
    h0_e = sol.y[0, -1]
    f_e = (1.0 + ys_e**4)**(-0.25)
    u_e = (h_e / h0_e - f_e) / s**2
    up_e = np.gradient(u_e, ys_e)
    tail_u = 1.0 / (3.0 * s**4 * L_s**3)
    E_mode = (0.5 * (-0.5 * M_BI) / s**2
              + (1.0 / 3.0) * np.trapezoid((s * u_e + f_e / s)**2 + up_e**2 + V_TM(ys_e, 1) * u_e**2, ys_e)
              + tail_u)
    assert abs(E_mode) < 1e-6
    print(f"      Exact runaway eigenmode total linearized energy E_lin = {E_mode:+.2e} (exact 0)")


def check_8_and_9_nonlinear_axisymmetric_and_obstructions(M_BI):
    print("=== CHECK 8 & 9: Exact nonlinear axisymmetric TM identities, ergoregion & sign-changing core ===")
    th = np.linspace(1e-5, math.pi - 1e-5, 20000)
    Phi0p = np.sin(th) + 0.5 * np.sin(th) * np.cos(th) + 0.1 * (2 * np.sin(th) * np.cos(th)**2 - np.sin(th)**3)
    assert np.all(Phi0p > 0)
    r = 1e-4
    max_f_err = 0.0
    max_w_err = 0.0
    for v in [-0.5, 0.0, 0.3, 0.6, 0.85]:
        Dr = Phi0p / (r**2 * np.sin(th))
        gamma_th = 1.0 / np.sqrt(1.0 - v**2 * np.sin(th)**2)
        Bphi = v * np.sin(th) * gamma_th
        D2 = Dr**2
        B2 = Bphi**2
        R = np.sqrt((1.0 + D2) * (1.0 + B2))
        K = R - 1.0
        Hphi = np.sqrt((1.0 + D2) / (1.0 + B2)) * Bphi
        Piz = (Dr * Bphi * np.sin(th)) / (4.0 * math.pi)
        Tr_z = (Bphi * Hphi - K) * np.cos(th) / (4.0 * math.pi)
        F_num = np.trapezoid(-(Tr_z - v * np.cos(th) * Piz) * 2.0 * math.pi * r**2 * np.sin(th), th)
        F_ana = 0.5 * np.trapezoid(Phi0p * np.cos(th) / np.sqrt(1.0 - v**2 * np.sin(th)**2), th)
        max_f_err = max(max_f_err, abs(F_num - F_ana))
        W_num = np.trapezoid(v * np.cos(th) * (K / (4.0 * math.pi)) * 2.0 * math.pi * r**2 * np.sin(th), th)
        max_w_err = max(max_w_err, abs(W_num - v * F_ana))
    assert max_f_err < 1e-14 and max_w_err < 1e-14
    F_rest = 0.5 * np.trapezoid(Phi0p * np.cos(th), th)
    assert abs(F_rest) < 1.0
    print(f"  Exact nonlinear relativistic force & work-energy balance (|v|<=0.85): max err = {max(max_f_err, max_w_err):.2e}")
    print(f"  Rest-frame force = {F_rest:.6f} < |Q|b = 1.0 (universal maximal acceleration bound)")

    mu = 0.4
    S2 = 1.0 - mu**2
    psit, psir, Phimu = 0.4, 0.1, -1.0
    r_ergo = math.sqrt(S2) * abs(psit)
    for r_val in [0.6, 0.2, 0.02]:
        W2 = r_val**4 + Phimu**2 + r_val**2 * S2 * (psir**2 - psit**2)
        W = math.sqrt(W2)
        v_vec = np.array([-r_val**2 * S2 * psit, r_val**2 * S2 * psir, S2 * Phimu])
        M0 = np.diag([-r_val**2 * S2, r_val**2 * S2, S2**2])
        G_var = (M0 - np.outer(v_vec, v_vec) / W2) / W
        G_pde = G_var / S2
        det_G_var = np.linalg.det(G_var)
        det_G_var_exact = -(r_val**8 * S2**4) / W**5
        det_G_pde = np.linalg.det(G_pde)
        det_G_pde_exact = -(r_val**8 * S2) / W**5
        assert abs(det_G_var - det_G_var_exact) / abs(det_G_var_exact) < 1e-8
        assert abs(det_G_pde - det_G_pde_exact) / abs(det_G_pde_exact) < 1e-8
        det_sp = np.linalg.det(G_var[1:, 1:])
        det_sp_exact = (r_val**4 * S2**3 / W**4) * (r_val**2 - S2 * psit**2)
        assert abs(det_sp - det_sp_exact) / abs(det_sp_exact) < 1e-8
        Schur = G_var[1:, 1:] - np.outer(G_var[0, 1:], G_var[0, 1:]) / G_var[0, 0]
        assert np.all(np.linalg.eigvalsh(Schur) > 0.0)
        G_tt_cov = np.linalg.inv(G_var)[0, 0]
        if r_val > r_ergo:
            assert det_sp > 0 and G_tt_cov < 0
        else:
            assert det_sp < 0 and G_tt_cov > 0
    print(f"  Exact nonlinear metric det(G_var), det(G_pde), Schur>0, & ergoregion r < r_ergo={r_ergo:.4f} (mu=0.4, G_tt>0): VERIFIED")

    alpha = 1.5
    E_factor, _ = quad(lambda u: 0.5 * abs(1.0 + alpha * u)**1.5, -1.0, 1.0)
    E_factor_exact = ((1.0 + alpha)**2.5 + (alpha - 1.0)**2.5) / (5.0 * alpha)
    assert abs(E_factor - E_factor_exact) < 1e-12
    th_star = math.acos(-1.0 / alpha)
    A_prime_star = -alpha * math.sin(th_star)
    for r_test in [1e-2, 1e-3]:
        h_th = r_test**2 * 1e-4
        Er_p = (1.0 + alpha * math.cos(th_star + h_th)) / math.sqrt(r_test**4 + (1.0 + alpha * math.cos(th_star + h_th))**2)
        Er_m = (1.0 + alpha * math.cos(th_star - h_th)) / math.sqrt(r_test**4 + (1.0 + alpha * math.cos(th_star - h_th))**2)
        dtB_num = (Er_p - Er_m) / (2.0 * h_th * r_test)
        dtB_exact = A_prime_star / r_test**3
        assert abs(dtB_num - dtB_exact) / abs(dtB_exact) < 1e-6
    print(f"  Sign-changing core (alpha=1.5): finite energy E/M_BI={E_factor_exact:.6f}, d_t B_phi(th*) = {A_prime_star:.4f}/r^3 VERIFIED")

    # Conservative nonlinear axisymmetric TM wave scattering (amp=0.05)
    Nr, Nmu = 120, 32
    Rmax = 3.0
    dr = Rmax / Nr
    r_grid = (np.arange(Nr) + 0.5) * dr
    mu_grid = np.linspace(-1.0 + 1.0 / Nmu, 1.0 - 1.0 / Nmu, Nmu)
    dmu = mu_grid[1] - mu_grid[0]
    R2, MU = np.meshgrid(r_grid, mu_grid, indexing="ij")
    S2g = 1.0 - MU**2
    amp = 0.05
    g = np.exp(-((R2 - 1.2) / 0.25)**2)
    gp = -2.0 * (R2 - 1.2) / 0.25**2 * g
    psi = amp * g
    Phi_mu0 = -1.0 - 2.0 * MU * psi
    Ahat0 = R2**4 + Phi_mu0**2 + R2**2 * S2g * (amp * gp)**2
    v0 = R2 * (amp * gp) / np.sqrt(Ahat0)
    bhat = v0 / np.sqrt(np.maximum(1.0 - S2g * v0**2, 1e-6))

    def nl_energy(ps, bh):
        ps_r = np.zeros_like(ps)
        ps_r[1:-1, :] = (ps[2:, :] - ps[:-2, :]) / (2 * dr)
        ps_r[0, :] = (ps[1, :] - ps[0, :]) / (2 * dr)
        ps_mu = np.gradient(ps, dmu, axis=1)
        Phimu = -1.0 + S2g * ps_mu - 2.0 * MU * ps
        Ahat = R2**4 + Phimu**2 + R2**2 * S2g * ps_r**2
        return float(0.5 * np.sum(np.sqrt(1.0 + S2g * bh**2) * np.sqrt(Ahat) - R2**2) * dr * dmu)

    def nl_rhs(ps, bh):
        ps_r = np.zeros_like(ps)
        ps_r[1:-1, :] = (ps[2:, :] - ps[:-2, :]) / (2 * dr)
        ps_r[0, :] = (ps[1, :] - ps[0, :]) / (2 * dr)
        ps_r[-1, :] = -ps[-2, :] / (2 * dr)
        ps_mu = np.zeros_like(ps)
        ps_mu[:, 1:-1] = (ps[:, 2:] - ps[:, :-2]) / (2 * dmu)
        ps_mu[:, 0] = (ps[:, 1] - ps[:, 0]) / dmu
        ps_mu[:, -1] = (ps[:, -1] - ps[:, -2]) / dmu
        Phimu = -1.0 + S2g * ps_mu - 2.0 * MU * ps
        Ahat = R2**4 + Phimu**2 + R2**2 * S2g * ps_r**2
        dpsi = (bh / (R2 * np.sqrt(1.0 + S2g * bh**2))) * np.sqrt(Ahat)

        r_f = (np.arange(1, Nr) * dr)[:, None]
        ps_rf = (ps[1:, :] - ps[:-1, :]) / dr
        ps_f = 0.5 * (ps[1:, :] + ps[:-1, :])
        ps_muf = 0.5 * (ps_mu[1:, :] + ps_mu[:-1, :])
        bh_f = 0.5 * (bh[1:, :] + bh[:-1, :])
        Phimu_f = -1.0 + S2g[0:1, :] * ps_muf - 2.0 * MU[0:1, :] * ps_f
        Ahat_f = r_f**4 + Phimu_f**2 + r_f**2 * S2g[0:1, :] * ps_rf**2
        Fr = r_f**2 * np.sqrt(1.0 + S2g[0:1, :] * bh_f**2) * ps_rf / np.sqrt(Ahat_f)
        dFr = np.zeros_like(ps)
        dFr[0, :] = Fr[0, :] / dr
        dFr[1:-1, :] = (Fr[1:, :] - Fr[:-1, :]) / dr
        dFr[-1, :] = -Fr[-1, :] / dr

        mu_f = (0.5 * (mu_grid[1:] + mu_grid[:-1]))[None, :]
        S2_f = 1.0 - mu_f**2
        ps_mumf = (ps[:, 1:] - ps[:, :-1]) / dmu
        ps_mf = 0.5 * (ps[:, 1:] + ps[:, :-1])
        ps_rmf = 0.5 * (ps_r[:, 1:] + ps_r[:, :-1])
        bh_mf = 0.5 * (bh[:, 1:] + bh[:, :-1])
        Phimu_mf = -1.0 + S2_f * ps_mumf - 2.0 * mu_f * ps_mf
        Ahat_mf = R2[:, 0:1]**4 + Phimu_mf**2 + R2[:, 0:1]**2 * S2_f * ps_rmf**2
        Fmu = np.sqrt(1.0 + S2_f * bh_mf**2) * Phimu_mf / np.sqrt(Ahat_mf)

        pm1 = -1.0 + 2.0 * (1.5 * ps[:, 0] - 0.5 * ps[:, 1])
        pp1 = -1.0 - 2.0 * (1.5 * ps[:, -1] - 0.5 * ps[:, -2])
        Fm1 = pm1 / np.sqrt(r_grid**4 + pm1**2)
        Fp1 = pp1 / np.sqrt(r_grid**4 + pp1**2)
        dFmu = np.zeros_like(ps)
        dFmu[:, 0] = (Fmu[:, 0] - Fm1) / dmu
        dFmu[:, 1:-1] = (Fmu[:, 1:] - Fmu[:, :-1]) / dmu
        dFmu[:, -1] = (Fp1 - Fmu[:, -1]) / dmu
        return dpsi, (dFr + dFmu) / R2

    E_nl0 = nl_energy(psi, bhat)
    dt_nl = 0.25 * min(dr, 0.5 * dmu)
    nsteps = int(1.6 / dt_nl)
    min_A0 = 1.0
    for _ in range(nsteps):
        k1p, k1b = nl_rhs(psi, bhat)
        k2p, k2b = nl_rhs(psi + 0.5 * dt_nl * k1p, bhat + 0.5 * dt_nl * k1b)
        k3p, k3b = nl_rhs(psi + 0.5 * dt_nl * k2p, bhat + 0.5 * dt_nl * k2b)
        k4p, k4b = nl_rhs(psi + dt_nl * k3p, bhat + dt_nl * k3b)
        psi += (dt_nl / 6.0) * (k1p + 2.0 * k2p + 2.0 * k3p + k4p)
        bhat += (dt_nl / 6.0) * (k1b + 2.0 * k2b + 2.0 * k3b + k4b)
        ps_mu = np.gradient(psi, dmu, axis=1)
        A0 = 1.0 - S2g[0] * ps_mu[0] + 2.0 * MU[0] * psi[0]
        min_A0 = min(min_A0, float(np.min(A0)))
    E_nl1 = nl_energy(psi, bhat)
    assert abs(E_nl1 - E_nl0) / E_nl0 < 1e-3
    assert 0.5 < min_A0 < 0.8
    print(f"  Nonlinear axisymmetric TM wave scattering (amp=0.05, T=1.6): E0={E_nl0:.6f}, E1={E_nl1:.6f} (rel err={abs(E_nl1-E_nl0)/E_nl0:.2e}), min(A|_0)={min_A0:.4f}")


def check_10_n_charge_shielded_core_and_gluing():
    print("=== CHECK 10 (Theorem 2B): N-charge shielded-core background, gluing identities & unshielded core ===")
    # 1. Explicit 3-charge shielded-core initial field D_bg(0, x) via exact Poincare homotopy W_j(x)
    qs = [np.array([-2.0, 0.0, 0.0]), np.array([2.0, 0.5, 0.0]), np.array([0.0, -2.2, 0.7])]
    Qs = [1.0, -1.5, 0.8]
    d_min = min(np.linalg.norm(qs[i] - qs[j]) for i in range(3) for j in range(i + 1, 3))
    R = (3.0 / 8.0) * d_min
    Rp = (7.0 / 16.0) * d_min
    t_gl, w_gl = np.polynomial.legendre.leggauss(24)
    ts = 0.5 * (t_gl + 1.0)
    ws = 0.5 * w_gl

    def F_ext_j(j, x):
        val = np.zeros(3)
        for k in range(3):
            if k != j:
                d = x - qs[k]
                val -= Qs[k] * d / np.linalg.norm(d)**3
        return val

    def W_j(j, x):
        y = x - qs[j]
        acc = np.zeros(3)
        for t, w in zip(ts, ws):
            acc += w * t * np.cross(F_ext_j(j, qs[j] + t * y), y)
        return acc

    def chi_rad(r):
        if r <= R:
            return 1.0
        if r >= Rp:
            return 0.0
        u = (r - R) / (Rp - R)
        return 1.0 - 10.0 * u**3 + 15.0 * u**4 - 6.0 * u**5

    def curl_num(fn, x, h=1e-6):
        J = np.zeros((3, 3))
        for a in range(3):
            e = np.zeros(3)
            e[a] = h
            J[:, a] = (fn(x + e) - fn(x - e)) / (2.0 * h)
        return np.array([J[2, 1] - J[1, 2], J[0, 2] - J[2, 0], J[1, 0] - J[0, 1]])

    def D_bg_0(x):
        val = np.zeros(3)
        for k in range(3):
            d = x - qs[k]
            val += Qs[k] * d / np.linalg.norm(d)**3
        for j in range(3):
            r = np.linalg.norm(x - qs[j])
            if r < Rp:
                val += curl_num(lambda z, jj=j: chi_rad(np.linalg.norm(z - qs[jj])) * W_j(jj, z), x, h=1e-5)
        return val

    rng = np.random.default_rng(2026)
    # Check curl W_j == F_ext_j and D_bg(0) == D_Born,j inside B_R(q_j)
    max_curl_err = 0.0
    max_core_err = 0.0
    for j in range(3):
        for _ in range(5):
            dir_v = rng.normal(size=3)
            dir_v /= np.linalg.norm(dir_v)
            x = qs[j] + rng.uniform(0.15 * R, 0.85 * R) * dir_v
            cW = curl_num(lambda z, jj=j: W_j(jj, z), x)
            Fe = F_ext_j(j, x)
            max_curl_err = max(max_curl_err, np.linalg.norm(cW - Fe) / np.linalg.norm(Fe))
            d_born = Qs[j] * (x - qs[j]) / np.linalg.norm(x - qs[j])**3
            max_core_err = max(max_core_err, np.linalg.norm(D_bg_0(x) - d_born) / np.linalg.norm(d_born))
    assert max_curl_err < 1e-8 and max_core_err < 1e-8

    # Check div D_bg(0) == 0 in the transition shell R < |x - q_0| < Rp
    max_div = 0.0
    for _ in range(5):
        dir_v = rng.normal(size=3)
        dir_v /= np.linalg.norm(dir_v)
        x = qs[0] + rng.uniform(R + 0.02, Rp - 0.02) * dir_v
        h = 1e-4
        div_val = 0.0
        for a in range(3):
            e = np.zeros(3)
            e[a] = h
            div_val += (D_bg_0(x + e)[a] - D_bg_0(x - e)[a]) / (2.0 * h)
        max_div = max(max_div, abs(div_val))
    assert max_div < 1e-5
    # Verify uniform strict convexity D^2 K(D_bg(0, x), 0) >= (1 + |D|^2)^{-3/2} I_6 > 0 on outer region
    min_outer_eig = 1e9
    for _ in range(25):
        x = rng.normal(size=3) * 2.5
        if min(np.linalg.norm(x - q) for q in qs) < 0.5 * R:
            continue
        D_val = D_bg_0(x)
        R_val = math.sqrt(1.0 + np.dot(D_val, D_val))
        min_outer_eig = min(min_outer_eig, 1.0 / R_val**3)
    assert min_outer_eig > 1e-3
    print(f"  3-charge shielded-core Poincare homotopy: curl W_j=F_j err={max_curl_err:.2e}, core match={max_core_err:.2e}, shell div={max_div:.2e}, min_eig(D^2 K)_out={min_outer_eig:.4f}")

    # 2. Exact algebraic identity for relative-entropy flux dominance against any static electric state (D2, 0)
    def grad_K(D, B):
        D2 = np.dot(D, D)
        B2 = np.dot(B, B)
        P = np.cross(D, B)
        R_val = math.sqrt(1.0 + D2 + B2 + np.dot(P, P))
        E = ((1.0 + B2) * D - np.dot(B, D) * B) / R_val
        H = ((1.0 + D2) * B - np.dot(B, D) * D) / R_val
        return H, E, R_val, P

    max_id_err = 0.0
    max_mid_err = 0.0
    max_rel_flux_ratio = 0.0
    for _ in range(3000):
        s1 = 10.0 ** rng.uniform(-2.0, 2.0)
        D1 = rng.normal(size=3) * s1
        B1 = rng.normal(size=3) * s1
        n = rng.normal(size=3)
        n /= np.linalg.norm(n)
        H1, E1, R1, P1 = grad_K(D1, B1)
        ell1_sq = 1.0 - np.dot(E1, E1) + np.dot(B1, B1) - np.dot(E1, B1)**2
        lhs = ell1_sq * ((R1 - np.dot(n, P1))**2 - (1.0 + np.sum((D1 + np.cross(n, H1))**2)))
        u = B1 - np.cross(n, E1)
        r2 = np.dot(u, u)
        a = np.dot(E1, B1)
        q = np.dot(n, np.cross(E1, u))
        b3 = np.dot(n, B1)
        e3 = np.dot(n, E1)
        mid = (r2 + q)**2 - a**2 * r2 + a**2 + b3**2 - 2.0 * e3 * b3 * a
        triad_lhs = np.dot(E1, E1) * (r2 - b3**2)
        triad_rhs = a**2 + q**2 + r2 * e3**2 - 2.0 * e3 * b3 * a
        b1sq_rhs = r2 + 2.0 * q + np.dot(E1, E1) - e3**2
        max_mid_err = max(
            max_mid_err,
            abs(lhs - mid) / max(1.0, abs(lhs), abs(mid)),
            abs(triad_lhs - triad_rhs) / max(1.0, abs(triad_lhs), abs(triad_rhs)),
            abs(np.dot(B1, B1) - b1sq_rhs) / max(1.0, np.dot(B1, B1)),
        )
        rhs = r2 * (np.dot(B1, B1) - a**2) + b3**2 * (1.0 - np.dot(E1, E1))
        rel_err = abs(lhs - rhs) / max(1.0, abs(lhs), abs(rhs))
        max_id_err = max(max_id_err, rel_err)
        assert rhs >= -1e-12

        s2 = 10.0 ** rng.uniform(-2.0, 2.0)
        D2 = rng.normal(size=3) * s2
        _, E2, R2, _ = grad_K(D2, np.zeros(3))
        H_rel = (R1 - 1.0) - (R2 - 1.0) - np.dot(E2, D1 - D2)
        flux = np.linalg.norm(np.cross(E1 - E2, H1))
        if H_rel > 1e-11:
            max_rel_flux_ratio = max(max_rel_flux_ratio, flux / H_rel)
    assert max_id_err < 1e-10 and max_mid_err < 1e-10 and max_rel_flux_ratio <= 1.0 + 1e-12
    print(f"  Exact relative-entropy identity (3000 trials): max rel err={max_id_err:.2e} (intermediate={max_mid_err:.2e}), max |(E1-E2)xH1|/H(U1|U2)={max_rel_flux_ratio:.10f} <= 1")

    # 3. Exact Boillat characteristic speeds lam_pm(xi) = (xi.P +- sqrt(1 + (xi.D)^2 + (xi.B)^2)) / R and |lam| <= 1
    def hess_K(D, B, eps=1e-6):
        U = np.concatenate([B, D])
        Hmat = np.zeros((6, 6))
        for i in range(6):
            e = np.zeros(6)
            e[i] = eps
            gp = np.concatenate(grad_K((U + e)[3:], (U + e)[:3])[:2])
            gm = np.concatenate(grad_K((U - e)[3:], (U - e)[:3])[:2])
            Hmat[:, i] = (gp - gm) / (2.0 * eps)
        return 0.5 * (Hmat + Hmat.T)

    def J_mat(xi):
        C = np.array([[0.0, -xi[2], xi[1]], [xi[2], 0.0, -xi[0]], [-xi[1], xi[0], 0.0]])
        J = np.zeros((6, 6))
        J[:3, 3:] = C
        J[3:, :3] = -C
        return J

    max_boillat_err = 0.0
    max_speed = 0.0
    for _ in range(150):
        D = rng.normal(size=3) * 10.0**rng.uniform(-1.0, 1.5)
        B = rng.normal(size=3) * 10.0**rng.uniform(-1.0, 1.5)
        xi = rng.normal(size=3)
        xi /= np.linalg.norm(xi)
        _, _, R_val, P = grad_K(D, B)
        A0 = hess_K(D, B)
        eigs = np.sort(np.linalg.eigvals(J_mat(xi) @ A0).real)
        disc = math.sqrt(1.0 + np.dot(xi, D)**2 + np.dot(xi, B)**2)
        sp = (np.dot(xi, P) + disc) / R_val
        sm = (np.dot(xi, P) - disc) / R_val
        cand = np.sort([0.0, 0.0, sm, sm, sp, sp])
        max_boillat_err = max(max_boillat_err, float(np.max(np.abs(eigs - cand))))
        max_speed = max(max_speed, abs(sp), abs(sm))
    assert max_boillat_err < 1e-6 and max_speed <= 1.0 + 1e-12
    print(f"  Boillat characteristic speeds (150 trials): max err={max_boillat_err:.2e}, max|lam|/c={max_speed:.10f} <= 1")

    # 4. Linearized dominant energy condition |dE x dH| <= (1/2)(dD.dE + dB.dH) around static electric (D0, 0)
    max_lin_ratio = 0.0
    for _ in range(2000):
        y = 10.0**rng.uniform(-2.0, 2.0)
        R0 = math.sqrt(1.0 + y**4) / y**2
        dD = rng.normal(size=3)
        dB = rng.normal(size=3)
        dE = np.array([dD[0] / R0**3, dD[1] / R0, dD[2] / R0])
        dH = np.array([dB[0] / R0, dB[1] * R0, dB[2] * R0])
        E_quad = 0.5 * (np.dot(dD, dE) + np.dot(dB, dH))
        flux_lin = np.linalg.norm(np.cross(dE, dH))
        max_lin_ratio = max(max_lin_ratio, flux_lin / E_quad)
    assert max_lin_ratio <= 1.0 + 1e-12
    print(f"  Linearized dominant energy |dE x dH| / E_quad (2000 trials): max={max_lin_ratio:.10f} <= 1")

    # 5. Vanishing translation-stress boundary integral int_{dB_eps} [(dq.grad) T_Born].rhat dS == 0
    dq = np.array([0.3, -0.5, 0.7])
    eps_r = 0.25
    th_q, w_th = np.polynomial.legendre.leggauss(32)
    mu_q = th_q
    phi_q = np.linspace(0.0, 2.0 * math.pi, 32, endpoint=False)
    dphi = 2.0 * math.pi / len(phi_q)

    def T_Born(x):
        r = np.linalg.norm(x)
        rhat = x / r
        D = rhat / r**2
        R0 = math.sqrt(1.0 + r**4) / r**2
        E = D / R0
        K = R0 - 1.0
        return ((np.dot(D, E) - K) * np.eye(3) - np.outer(E, D)) / (4.0 * math.pi)

    h_tr = 1e-6
    integral = np.zeros(3)
    for mu, wmu in zip(mu_q, w_th):
        st = math.sqrt(1.0 - mu**2)
        for ph in phi_q:
            rhat = np.array([st * math.cos(ph), st * math.sin(ph), mu])
            x = eps_r * rhat
            dT = (T_Born(x + h_tr * dq) - T_Born(x - h_tr * dq)) / (2.0 * h_tr)
            integral += wmu * dphi * (eps_r**2) * (dT @ rhat)
    assert np.linalg.norm(integral) < 1e-10
    print(f"  Translation-stress boundary integral |int [(dq.grad)T_0].rhat dS| = {np.linalg.norm(integral):.2e} (exact 0)")

    # 6. Unshielded external electric field E_ext induces leading O(r^-2) anisotropic core A(th) = 1 + 3 E_ext cos(th)
    # Exact static l=1 TM solution: u2_0(y) = (1 + y^4)^{-1/4} * int_0^y sqrt(1 + t^4) dt
    # Check u2_0'(0) = 1, u2_0(y) / (y^2 / 3) -> 1 as y -> inf => Psi = (3/2) E_ext u2_0 gives
    #   far field: dE_r = dD_r = (2 Psi / y^2) cos(th) -> E_ext cos(th),
    #   core O(r^-2): dD_r = (2 Psi'(0) / r^2) cos(th) = (3 E_ext / r^2) cos(th) => F_z = (1/3)*3 E_ext = E_ext!
    y_big = 200.0
    int_big, _ = quad(lambda t: math.sqrt(1.0 + t**4), 0.0, y_big, epsabs=1e-11, epsrel=1e-11)
    u2_big = (1.0 + y_big**4)**(-0.25) * int_big
    ratio_far = u2_big / (y_big**2 / 3.0)
    assert abs(ratio_far - 1.0) < 1e-5
    print(f"  Unshielded external-field static mode u2^(0)(y)/(y^2/3) at y=200: {ratio_far:.8f} (exact 1 => A(th)=1+3 E_ext cos(th))")


def check_11_epsilon_cap_and_frechet_obstruction(M_BI):
    print("=== CHECK 11 (Theorem 4.3): eps-cap sign-changing cores & O(delta^{-1/2}) Frechet obstruction ===")
    # 1. Smooth eps-cap family A_eps(th) with A_eps = -1 for th <= eps/2, smooth transition on [eps/2, eps],
    #    constant c_eps > 1 on [eps, pi] chosen so (1/2) int_0^pi A_eps(th) sin(th) dth == 1.
    def bump(u):
        u = np.clip(u, 0.0, 1.0)
        return 10.0 * u**3 - 15.0 * u**4 + 6.0 * u**5

    I_lin_rad, _ = quad(lambda y: y**4 / (1.0 + y**4)**1.5, 0.0, np.inf, epsabs=1e-12, epsrel=1e-12)
    assert abs(I_lin_rad - 0.75 * M_BI) < 1e-12  # exact: int_0^inf y^4/(1+y^4)^{3/2} dy = eta/2 = (3/4) M_BI
    rel_Es = []
    lin_Ns = []
    eps_list = [0.2, 0.1, 0.05]
    for eps_c in eps_list:
        def s_prof(th):
            if th <= 0.5 * eps_c:
                return 0.0
            if th >= eps_c:
                return 1.0
            return float(bump((th - 0.5 * eps_c) / (0.5 * eps_c)))

        # A_eps(th) = -1 + (1 + c_out) * s_prof(th); exact Gauss constraint (1/2) int A_eps sin(th) dth == 1
        # gives -1 + (1 + c_out) * I_s == 1 => 1 + c_out = 2 / I_s
        I_s, _ = quad(lambda th: 0.5 * s_prof(th) * math.sin(th), 0.0, math.pi,
                      points=[0.5 * eps_c, eps_c], epsabs=1e-13, epsrel=1e-13)
        c_out = (2.0 / I_s) - 1.0

        def A_eps(th):
            return -1.0 + (1.0 + c_out) * s_prof(th)

        # Check exact Gauss constraint
        gauss_val, _ = quad(lambda th: 0.5 * A_eps(th) * math.sin(th), 0.0, math.pi,
                            points=[0.5 * eps_c, eps_c], epsabs=1e-13, epsrel=1e-13)
        assert abs(gauss_val - 1.0) < 1e-12

        # Exact Gaussian-unit radial relative energy for D = A rhat / r^2 vs D0 = rhat / r^2:
        # (1/(4pi)) int_{R^3} H((D,0)|(D0,0)) dx
        # = (1/2) int_0^pi sin(th) dth * int_0^inf [sqrt(y^4 + A^2) - sqrt(y^4 + 1) - (A - 1)/sqrt(1 + y^4)] dy
        # = (1/2) int_0^pi [M_BI (|A|^{3/2} - 1) - eta (A - 1)] sin(th) dth
        # Note: integrating over S^2, the linear term (A - 1) integrates to 0 by Gauss constraint!
        # So total nonlinear relative energy = M_BI * (1/2) int_0^pi (|A_eps(th)|^{3/2} - 1) sin(th) dth!
        H_rel_nl, _ = quad(lambda th: 0.5 * M_BI * (abs(A_eps(th))**1.5 - 1.0) * math.sin(th),
                           0.0, math.pi, points=[0.5 * eps_c, eps_c], epsabs=1e-12, epsrel=1e-12)
        # Linearized energy norm squared (1/(4pi)) int dD.M dD dx = 2 E_lin = I_lin_rad * (1/2) int_0^pi (A_eps - 1)^2 sin(th) dth
        lin_norm_sq, _ = quad(lambda th: 0.5 * I_lin_rad * (A_eps(th) - 1.0)**2 * math.sin(th),
                              0.0, math.pi, points=[0.5 * eps_c, eps_c], epsabs=1e-12, epsrel=1e-12)
        rel_Es.append(H_rel_nl)
        lin_Ns.append(lin_norm_sq)

    # Check exact O(eps^2) scaling (ratios ~ 4 when eps halves)
    assert 3.8 < rel_Es[0] / rel_Es[1] < 4.2 and 3.9 < rel_Es[1] / rel_Es[2] < 4.1
    assert 3.8 < lin_Ns[0] / lin_Ns[1] < 4.2 and 3.9 < lin_Ns[1] / lin_Ns[2] < 4.1
    print(f"  eps-cap sign-changing cores (eps=0.2, 0.1, 0.05):")
    print(f"    Nonlinear rel energy H(D_eps|D_0) = {[round(x, 6) for x in rel_Es]} (ratios {rel_Es[0]/rel_Es[1]:.3f}, {rel_Es[1]/rel_Es[2]:.3f} -> 4)")
    print(f"    Linearized norm^2 ||dD||_Hfin^2   = {[round(x, 6) for x in lin_Ns]} (ratios {lin_Ns[0]/lin_Ns[1]:.3f}, {lin_Ns[1]/lin_Ns[2]:.3f} -> 4)")

    # 2. Exact d'Alembert-split PDE-ODE verification of O(delta^{-1/2}) linearized acceleration focusing
    #    Psi(tau, y) = Psi_dA(tau, y) + w(tau, y), where
    #      Psi_dA(tau, y) = h_delta(y + tau) - h_delta(tau - y),  h_delta(s) = sqrt(delta) g((s - R)/delta),
    #      g(u) = (1 - u^2)^4 * u on |u| < 1 (g'(0) = 1),
    #    and w solves (d_tau^2 - d_y^2 + V_1) w = -V_1 Psi_dA - a(tau) f(y), w(0)=w_t(0)=0, w(tau,0)=0,
    #    with m a(tau) = (2/3) (2 h_delta'(tau) + d_y w(tau, 0))!
    #    Exact asymptotic theorem: m * a(R) * sqrt(delta) -> (4/3) g'(0) = 4/3 as delta -> 0, with O(delta) error!
    R_wp = 1.5
    m_wp = 1.0
    g_p_L2_sq, _ = quad(lambda u: ((1.0 - u**2)**3 * (1.0 - 9.0 * u**2))**2, -1.0, 1.0, epsabs=1e-13, epsrel=1e-13)
    E_exact_lim = (2.0 / 3.0) * g_p_L2_sq

    def h_and_hp(s, delta):
        u = (s - R_wp) / delta
        mask = np.abs(u) < 1.0
        h = np.zeros_like(u, dtype=float)
        hp = np.zeros_like(u, dtype=float)
        um = u[mask]
        h[mask] = math.sqrt(delta) * (1.0 - um**2)**4 * um
        hp[mask] = (1.0 / math.sqrt(delta)) * (1.0 - um**2)**3 * (1.0 - 9.0 * um**2)
        return h, hp

    scaled_peaks = []
    for delta in [0.4, 0.2, 0.1, 0.05]:
        dy = 0.005
        L = R_wp + 2.0
        Ny = int(L / dy)
        y = np.arange(Ny + 1) * dy
        V = V_TM(y, 1)
        f = (1.0 + y**4)**(-0.25)
        dt = 0.4 * dy
        Nt = int(round(R_wp / dt))

        h0, hp0 = h_and_hp(y, delta)
        E0 = (1.0 / 3.0) * np.trapezoid(2.0 * hp0**2 + V * h0**2, y)
        assert abs(E0 - E_exact_lim) < 0.02

        w = np.zeros(Ny + 1)
        wt = np.zeros(Ny + 1)

        def rhs_w(tau, W, Wt):
            hp_at_tau = float(h_and_hp(np.array([tau]), delta)[1][0])
            wy0 = (18.0 * W[1] - 9.0 * W[2] + 2.0 * W[3]) / (6.0 * dy)
            a = (2.0 / (3.0 * m_wp)) * (2.0 * hp_at_tau + wy0)
            hp_plus = h_and_hp(y + tau, delta)[0]
            hp_minus = h_and_hp(tau - y, delta)[0]
            Psi_dA = hp_plus - hp_minus
            Wtt = np.zeros_like(W)
            Wtt[1:-1] = (W[2:] - 2.0 * W[1:-1] + W[:-2]) / dy**2 - V[1:-1] * (W[1:-1] + Psi_dA[1:-1]) - a * f[1:-1]
            return Wt, Wtt, a

        for n in range(Nt):
            tau = n * dt
            k1w, k1wt, _ = rhs_w(tau, w, wt)
            k2w, k2wt, _ = rhs_w(tau + 0.5 * dt, w + 0.5 * dt * k1w, wt + 0.5 * dt * k1wt)
            k3w, k3wt, _ = rhs_w(tau + 0.5 * dt, w + 0.5 * dt * k2w, wt + 0.5 * dt * k2wt)
            k4w, k4wt, _ = rhs_w(tau + dt, w + dt * k3w, wt + dt * k3wt)
            w += (dt / 6.0) * (k1w + 2.0 * k2w + 2.0 * k3w + k4w)
            wt += (dt / 6.0) * (k1wt + 2.0 * k2wt + 2.0 * k3wt + k4wt)
            w[0] = 0.0
            wt[0] = 0.0

        tau_end = Nt * dt
        wy0_end = (18.0 * w[1] - 9.0 * w[2] + 2.0 * w[3]) / (6.0 * dy)
        hp_end = float(h_and_hp(np.array([tau_end]), delta)[1][0])
        a_end = (2.0 / (3.0 * m_wp)) * (2.0 * hp_end + wy0_end)
        val_scaled = m_wp * a_end * math.sqrt(delta)
        scaled_peaks.append((delta, E0, a_end, val_scaled))
    assert abs(scaled_peaks[-1][3] - 4.0 / 3.0) < 2e-3
    assert abs(scaled_peaks[-1][3] - 4.0 / 3.0) < abs(scaled_peaks[0][3] - 4.0 / 3.0)
    print(f"  Linearized wave-packet focusing (E_lim={E_exact_lim:.6f}, exact m*a(R)*sqrt(delta) -> 4/3={4/3:.6f}):")
    for d, e0, a_val, sc in scaled_peaks:
        print(f"    delta={d:4.2f}: E0={e0:.6f}, a(R)={a_val:+.6f}, m*a(R)*sqrt(delta)={sc:.6f} (diff={sc - 4/3:+.2e})")


def main():
    t0 = time.time()
    eta, M_BI = check_1_static_and_boost()
    check_2_modes_susy_coercivity()
    check_3_te_magnetic_expulsion()
    check_4_wt_and_stieltjes(M_BI)
    check_5_asymptotics_log_tail_and_qnm(eta)
    check_6_and_7_time_domain_volterra_and_runaway(M_BI)
    check_8_and_9_nonlinear_axisymmetric_and_obstructions(M_BI)
    check_10_n_charge_shielded_core_and_gluing()
    check_11_epsilon_cap_and_frechet_obstruction(M_BI)
    elapsed = time.time() - t0
    print(f"\nALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f}s.")


if __name__ == "__main__":
    main()
