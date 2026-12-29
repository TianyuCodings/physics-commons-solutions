#!/usr/bin/env python3
"""
Verification script for PC-005813 (PC-5813):
Correlation between end-of-the-world brane tension and inflationary energy scale
in explicit Type IIB O3/O7 Calabi-Yau orientifold compactifications.

Uses ONLY Python standard library, numpy, and scipy (no network, no numba).
"""

import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, minimize_scalar


def logsumexp(arr):
    arr = np.asarray(arr, dtype=float)
    m = np.max(arr)
    return float(m + np.log(np.sum(np.exp(arr - m))))


def bos_action(V_inf, T4):
    """Exact thin-wall Bubble of Something action |S_bos| for T4 > 0 (M_P = 1)."""
    H = np.sqrt(V_inf / 3.0)
    S_dS = 24.0 * np.pi**2 / V_inf
    tau = T4 / (2.0 * H)
    s = np.sqrt(1.0 + tau * tau)
    return 0.5 * S_dS / (s * (s + tau))


def bdy_action(V_inf, T4_abs):
    """Exact thin-wall Boundary Proposal action |S_b| for T4 = -T4_abs < 0 (M_P = 1)."""
    H = np.sqrt(V_inf / 3.0)
    S_dS = 24.0 * np.pi**2 / V_inf
    tau = T4_abs / (2.0 * H)
    return S_dS * tau / np.sqrt(1.0 + tau * tau)


# ==============================================================================
# CHECK 1: Exact Frame Dictionary, No-Scale Exponent, and Thin-Wall Limits
# ==============================================================================
def check_1_identities():
    print("=" * 78)
    print("CHECK 1: Frame Dictionary, No-Scale Cancellation & Thin-Wall Identities")
    print("=" * 78)
    n = 6
    alpha = -np.sqrt(n / (2.0 * (n + 2)))   # -sqrt(3/8)
    beta = -2.0 * alpha / n                 # +1/(2*sqrt(6))
    lam_5brane = -3.0 * (alpha + beta)      # sqrt(3/2)
    cancel = 0.25 - (lam_5brane**2) / 6.0
    assert np.isclose(alpha, -np.sqrt(3.0 / 8.0), rtol=1e-14)
    assert np.isclose(beta, 1.0 / (2.0 * np.sqrt(6.0)), rtol=1e-14)
    assert np.isclose(6.0 * beta, np.sqrt(1.5), rtol=1e-14)
    assert np.isclose(lam_5brane, np.sqrt(1.5), rtol=1e-14)
    assert abs(cancel) < 1e-15

    for gs, VE in [(0.1, 1e4), (0.03, 1e7)]:
        Vs = VE * gs**1.5
        MP_Ms = np.sqrt(4.0 * np.pi * Vs) / gs
        assert np.isclose(MP_Ms, np.sqrt(4.0 * np.pi * VE) / gs**0.25, rtol=1e-14)
        MKK_MP = (1.0 / Vs**(1.0 / 6.0)) / MP_Ms
        assert np.isclose(MKK_MP, 1.0 / (np.sqrt(4.0 * np.pi) * VE**(2.0 / 3.0)), rtol=1e-14)
        TD5_MP3 = (2.0 * np.pi * Vs**0.5 / gs) / MP_Ms**3
        TNS5_MP3 = (2.0 * np.pi * Vs**0.5 / gs**2) / MP_Ms**3
        assert np.isclose(TD5_MP3, np.sqrt(gs) / (4.0 * np.sqrt(np.pi) * VE), rtol=1e-14)
        assert np.isclose(TNS5_MP3, 1.0 / (4.0 * np.sqrt(np.pi) * np.sqrt(gs) * VE), rtol=1e-14)

    # Check thin-wall limits
    V_test = 1e-12
    H_test = np.sqrt(V_test / 3.0)
    T_big = 1e4 * 2.0 * H_test
    T_small = 1e-4 * 2.0 * H_test
    assert np.isclose(bos_action(V_test, T_big), 8.0 * np.pi**2 / T_big**2, rtol=1e-7)
    assert np.isclose(bdy_action(V_test, T_small), 4.0 * np.pi**2 * T_small / H_test**3, rtol=1e-7)

    # Universal LVS destabilization bound for V(x) = -x^{-3}(1 + 3 ln x) + D x^{-4/3}
    x_crit = np.exp(0.6)
    D_crit = 81.0 / (20.0 * np.e)
    delta_max = 1.25 * np.exp(-1.8)
    # Check V'(x_crit) == 0 and V''(x_crit) == 0
    Vp = 9.0 * x_crit**(-4) * np.log(x_crit) - (4.0 / 3.0) * D_crit * x_crit**(-7.0 / 3.0)
    Vpp = 9.0 * x_crit**(-5) * (1.0 - 4.0 * np.log(x_crit)) + (28.0 / 9.0) * D_crit * x_crit**(-10.0 / 3.0)
    V_crit = -x_crit**(-3) * (1.0 + 3.0 * np.log(x_crit)) + D_crit * x_crit**(-4.0 / 3.0)
    assert abs(Vp) < 1e-14 and abs(Vpp) < 1e-14 and np.isclose(V_crit, delta_max, rtol=1e-14)

    # Universal zero-energy barrier V_bar / |V_ads| at delta = 0
    def min_u(D):
        r = minimize_scalar(lambda x: -(1.0 + 3.0 * np.log(x)) / x**3 + D / x**(4.0 / 3.0),
                            bounds=(1.0, 2.0), method='bounded', options={'xatol': 1e-13})
        return r.x, r.fun
    D0 = brentq(lambda d: min_u(d)[1], 1.0, 1.4, xtol=1e-14)
    xm0, _ = min_u(D0)
    rb0 = minimize_scalar(lambda x: -(-(1.0 + 3.0 * np.log(x)) / x**3 + D0 / x**(4.0 / 3.0)),
                          bounds=(xm0 + 1e-4, 10.0), method='bounded', options={'xatol': 1e-13})
    Vbar0 = -rb0.fun
    print(f"  alpha = {alpha:.6f}, beta = {beta:.6f}, lam_5brane = {lam_5brane:.6f}")
    print(f"  No-scale cancellation 1/4 - lam_T^2/6 = {cancel:.2e} (EXACT)")
    print(f"  Universal LVS uplift destabilization: x_crit = {x_crit:.4f}, delta_max = {delta_max:.4f}")
    print(f"  Universal LVS barrier (delta=0): x_min = {xm0:.4f}, x_bar = {rb0.x:.4f}, V_bar/|V_ads| = {Vbar0:.4f}")
    print("  [PASS] Check 1 passed.\n")


# ==============================================================================
# Potential Builders & Coupled 4D Einstein-Modulus ODE Solvers
# ==============================================================================
def make_lvs_potential(gs=0.1, W0=10.0, xi=0.5, a_s=2*np.pi/6, A_s=1.0, alpha=1.0, lam_s=1.0,
                       uplift_power=4.0/3.0, delta_V_frac=0.05):
    pref = gs / (8.0 * np.pi)
    xi_hat = xi / (gs**1.5)
    c1 = 8.0 * (a_s * A_s)**2 / (3.0 * alpha * lam_s)
    c2 = 4.0 * a_s * A_s * W0
    c3 = 0.75 * xi_hat * W0**2

    def tau_s_min_of_V(VE):
        def eq(tau):
            if tau <= 1.001 / a_s:
                return -1e10
            return a_s * tau - np.log((c1 * VE) / c2 * (2*a_s*tau - 0.5) / (np.sqrt(tau) * (a_s*tau - 1.0)))
        t_lo = 1.005 / a_s
        t_hi = max(5.0 / a_s, (np.log(max(VE, 10.0)) + 25.0) / a_s)
        while eq(t_hi) < 0:
            t_hi *= 2.0
        if eq(t_lo) > 0:
            return t_lo
        return brentq(eq, t_lo, t_hi, xtol=1e-13)

    def V_no_up(VE):
        ts = tau_s_min_of_V(VE)
        return pref * (c1 * np.sqrt(ts) * np.exp(-2*a_s*ts) / VE - c2 * ts * np.exp(-a_s*ts) / VE**2 + c3 / VE**3)

    ts_est = (xi_hat / (2.0 * alpha * lam_s))**(2.0 / 3.0)
    VE_est = (3.0 * alpha * lam_s * np.sqrt(ts_est) * W0) / (4.0 * a_s * A_s) * np.exp(a_s * ts_est)
    logV_grid = np.linspace(np.log(VE_est) - 4.0, np.log(VE_est) + 4.0, 200)
    vals = [V_no_up(np.exp(lv)) for lv in logV_grid]
    idx = int(np.argmin(vals))
    res = minimize_scalar(lambda lv: V_no_up(np.exp(lv)),
                          bounds=(logV_grid[max(0, idx - 2)], logV_grid[min(len(logV_grid) - 1, idx + 2)]),
                          method='bounded', options={'xatol': 1e-12})
    VE_ads, V_ads = np.exp(res.x), res.fun
    delta_V_inf = delta_V_frac * abs(V_ads)

    def min_with_Dup(Dup):
        r = minimize_scalar(lambda lv: V_no_up(np.exp(lv)) + Dup * np.exp(-uplift_power * lv),
                            bounds=(np.log(VE_ads) - 0.5, np.log(VE_ads) + 1.5),
                            method='bounded', options={'xatol': 1e-12})
        return np.exp(r.x), r.fun

    Dup_est = (-V_ads + delta_V_inf) * (VE_ads**uplift_power)
    Dup = brentq(lambda d: min_with_Dup(d)[1] - delta_V_inf, 0.3 * Dup_est, 3.0 * Dup_est,
                 xtol=1e-14 * max(abs(Dup_est), 1e-30))
    VE_min, V_min = min_with_Dup(Dup)

    res_bar = minimize_scalar(lambda lv: -(V_no_up(np.exp(lv)) + Dup * np.exp(-uplift_power * lv)),
                              bounds=(np.log(VE_min) + 0.01, np.log(VE_min) + 6.0),
                              method='bounded', options={'xatol': 1e-12})
    VE_bar, V_bar = np.exp(res_bar.x), -res_bar.fun

    phi0 = np.sqrt(2.0 / 3.0) * np.log(VE_min)
    phi_bar = np.sqrt(2.0 / 3.0) * np.log(VE_bar)
    phi_turn = brentq(lambda p: V_no_up(np.exp(np.sqrt(1.5) * p)) + Dup * np.exp(-uplift_power * np.sqrt(1.5) * p) - V_min,
                      phi_bar + 1e-4, phi_bar + 25.0, xtol=1e-11)

    phi_lo = max(0.2, phi0 - 3.5)
    phi_hi = phi_turn + 2.0
    Ngrid = 800
    pgrid = np.linspace(phi_lo, phi_hi, Ngrid)
    h = pgrid[1] - pgrid[0]
    inv_h = 1.0 / h
    V_scale = abs(V_ads)
    Vgrid = np.array([V_no_up(np.exp(np.sqrt(1.5) * p)) + Dup * np.exp(-uplift_power * np.sqrt(1.5) * p)
                      for p in pgrid]) / V_scale
    cs = CubicSpline(pgrid, Vgrid)
    C0, C1, C2, C3 = cs.c[3], cs.c[2], cs.c[1], cs.c[0]

    def V_and_dV(phi):
        i = int((phi - phi_lo) * inv_h)
        if i < 0:
            i = 0
        elif i >= Ngrid - 1:
            i = Ngrid - 2
        dx = phi - (phi_lo + i * h)
        v = ((C3[i] * dx + C2[i]) * dx + C1[i]) * dx + C0[i]
        dv = (3.0 * C3[i] * dx + 2.0 * C2[i]) * dx + C1[i]
        return V_scale * v, V_scale * dv

    # Refine phi0 to the exact minimum of the spline so shooting around phi0 has zero spline-offset artifact
    phi0 = brentq(lambda p: V_and_dV(p)[1], phi0 - 1e-3, phi0 + 1e-3, xtol=1e-14)
    V_min = V_and_dV(phi0)[0]

    ps_q = np.linspace(phi0 + 1e-6, phi_turn - 1e-6, 2000)
    lam_ns = np.sqrt(1.5)
    q_vals = np.array([np.exp(lam_ns * (p - phi0)) * np.sqrt(max(2.0 * (V_and_dV(p)[0] - V_min), 0.0)) / lam_ns
                       for p in ps_q])
    T0_crit = float(np.max(q_vals))

    return {
        'VE_ads': VE_ads, 'V_ads': V_ads, 'VE_min': VE_min, 'V_min': V_min,
        'phi0': phi0, 'phi_bar': phi_bar, 'phi_turn': phi_turn,
        'VE_bar': VE_bar, 'V_bar': V_bar, 'V_and_dV': V_and_dV,
        'phi_lo': phi_lo, 'phi_hi': phi_hi, 'T0_crit': T0_crit
    }


def make_kklt_potential(gs=0.1, W0=1e-10, a=2*np.pi/6, A=1.0, uplift_power=4.0/3.0, gamma_inf=0.1):
    pref = gs / (8.0 * np.pi)

    def V_no_up(VE):
        tau = VE**(2.0 / 3.0)
        e1 = np.exp(-a * tau)
        return pref * ((4.0 / 3.0) * (a * A)**2 * e1 * e1 / tau * (1.0 + 3.0 / (a * tau))
                       - 4.0 * a * A * W0 * e1 / (tau * tau))

    tau_est = np.log(1.0 / W0) / a
    for _ in range(12):
        tau_est = np.log(2.0 * a * A * tau_est / (3.0 * W0)) / a
    VE_est = tau_est**1.5
    res = minimize_scalar(lambda lv: V_no_up(np.exp(lv)),
                          bounds=(np.log(VE_est) - 1.0, np.log(VE_est) + 1.0),
                          method='bounded', options={'xatol': 1e-12})
    VE_ads, V_ads = np.exp(res.x), res.fun
    delta_V_inf = gamma_inf * abs(V_ads)

    def min_with_Dup(Dup):
        r = minimize_scalar(lambda lv: V_no_up(np.exp(lv)) + Dup * np.exp(-uplift_power * lv),
                            bounds=(np.log(VE_ads) - 0.3, np.log(VE_ads) + 0.5),
                            method='bounded', options={'xatol': 1e-12})
        return np.exp(r.x), r.fun

    Dup_est = (-V_ads + delta_V_inf) * (VE_ads**uplift_power)
    Dup = brentq(lambda d: min_with_Dup(d)[1] - delta_V_inf, 0.5 * Dup_est, 2.0 * Dup_est,
                 xtol=1e-14 * max(abs(Dup_est), 1e-300))
    VE_min, V_min = min_with_Dup(Dup)

    res_bar = minimize_scalar(lambda lv: -(V_no_up(np.exp(lv)) + Dup * np.exp(-uplift_power * lv)),
                              bounds=(np.log(VE_min) + 0.005, np.log(VE_min) + 2.0),
                              method='bounded', options={'xatol': 1e-12})
    VE_bar, V_bar = np.exp(res_bar.x), -res_bar.fun

    phi0 = np.sqrt(2.0 / 3.0) * np.log(VE_min)
    phi_bar = np.sqrt(2.0 / 3.0) * np.log(VE_bar)
    phi_turn = brentq(lambda p: V_no_up(np.exp(np.sqrt(1.5) * p)) + Dup * np.exp(-uplift_power * np.sqrt(1.5) * p) - V_min,
                      phi_bar + 1e-4, phi_bar + 15.0, xtol=1e-11)

    phi_lo = max(0.2, phi0 - 1.5)
    phi_hi = phi_turn + 1.5
    Ngrid = 800
    pgrid = np.linspace(phi_lo, phi_hi, Ngrid)
    h = pgrid[1] - pgrid[0]
    inv_h = 1.0 / h
    V_scale = abs(V_ads)
    Vgrid = np.array([V_no_up(np.exp(np.sqrt(1.5) * p)) + Dup * np.exp(-uplift_power * np.sqrt(1.5) * p)
                      for p in pgrid]) / V_scale
    cs = CubicSpline(pgrid, Vgrid)
    C0, C1, C2, C3 = cs.c[3], cs.c[2], cs.c[1], cs.c[0]

    def V_and_dV(phi):
        i = int((phi - phi_lo) * inv_h)
        if i < 0:
            i = 0
        elif i >= Ngrid - 1:
            i = Ngrid - 2
        dx = phi - (phi_lo + i * h)
        v = ((C3[i] * dx + C2[i]) * dx + C1[i]) * dx + C0[i]
        dv = (3.0 * C3[i] * dx + 2.0 * C2[i]) * dx + C1[i]
        return V_scale * v, V_scale * dv

    # Refine phi0 to the exact minimum of the spline so shooting around phi0 has zero spline-offset artifact
    phi0 = brentq(lambda p: V_and_dV(p)[1], phi0 - 1e-3, phi0 + 1e-3, xtol=1e-14)
    V_min = V_and_dV(phi0)[0]

    ps_q = np.linspace(phi0 + 1e-6, phi_turn - 1e-6, 2000)
    lam_ns = np.sqrt(1.5)
    q_vals = np.array([np.exp(lam_ns * (p - phi0)) * np.sqrt(max(2.0 * (V_and_dV(p)[0] - V_min), 0.0)) / lam_ns
                       for p in ps_q])
    T0_crit = float(np.max(q_vals))

    return {
        'VE_ads': VE_ads, 'V_ads': V_ads, 'VE_min': VE_min, 'V_min': V_min,
        'phi0': phi0, 'phi_bar': phi_bar, 'phi_turn': phi_turn,
        'VE_bar': VE_bar, 'V_bar': V_bar, 'V_and_dV': V_and_dV,
        'phi_lo': phi_lo, 'phi_hi': phi_hi, 'T0_crit': T0_crit
    }


def solve_bos_ode(pot, T0, lam_T, phi_in):
    V_and_dV, phi0 = pot['V_and_dV'], pot['phi0']
    V0, dV0 = V_and_dV(phi_in)
    H0 = np.sqrt(max(V0, 1e-300) / 3.0)
    r_scale = min(1.0 / H0, 2.0 / max(T0, 1e-300))
    r2 = r_scale * r_scale

    def rhs(u, y):
        F, dF, phi, dphi = y
        if phi < pot['phi_lo'] + 0.02 or phi > pot['phi_hi'] - 0.02:
            return [0.0, 0.0, 0.0, 0.0]
        V, dV = V_and_dV(phi)
        if F < 1e-12:
            return [dF, 0.0, dphi, 0.25 * r2 * dV]
        return [dF, -(F / 3.0) * (dphi * dphi + r2 * V), dphi, -3.0 * (dF / F) * dphi + r2 * dV]

    def ev_israel(u, y):
        if u < 1e-6:
            return 1.0
        T4 = T0 * np.exp(-lam_T * (y[2] - phi0))
        return y[1] - 0.5 * y[0] * r_scale * T4
    ev_israel.terminal = True
    ev_israel.direction = -1

    def ev_bounds(u, y):
        return min(y[2] - (pot['phi_lo'] + 0.05), (pot['phi_hi'] - 0.05) - y[2])
    ev_bounds.terminal = True

    u0 = 1e-5
    y0 = [u0 - (r2 * V0 / 18.0) * u0**3, 1.0 - (r2 * V0 / 6.0) * u0**2,
          phi_in + (r2 * dV0 / 8.0) * u0**2, (r2 * dV0 / 4.0) * u0]
    sol = solve_ivp(rhs, (u0, 80.0), y0, events=[ev_israel, ev_bounds], rtol=1e-9, atol=1e-11)
    if len(sol.t_events[0]) == 0:
        return None
    F_b, dF_b, phi_b, dphi_b = sol.y_events[0][0]
    f_b = F_b * r_scale
    phi_p_b = dphi_b / r_scale
    T4_b = T0 * np.exp(-lam_T * (phi_b - phi0))
    res = phi_p_b - lam_T * T4_b
    us, Fs, phis = sol.t, sol.y[0], sol.y[2]
    Vs = np.array([V_and_dV(p)[0] for p in phis])
    bulk_int = np.trapezoid((Fs * r_scale)**3 * Vs, us * r_scale)
    S_E = -2.0 * np.pi**2 * bulk_int - np.pi**2 * (f_b**3) * T4_b
    return {'f_b': f_b, 'phi_b': phi_b, 'T4_b': T4_b, 'res': res, 'S_E': S_E, 'dF_b': dF_b}


def solve_boundary_ode(pot, T0_abs, lam_T, phi_eq):
    V_and_dV, phi0 = pot['V_and_dV'], pot['phi0']
    Veq, _ = V_and_dV(phi_eq)
    if Veq <= 0:
        return None
    r_scale = np.sqrt(3.0 / Veq)
    r2 = r_scale * r_scale

    def rhs(u, y):
        F, dF, phi, dphi = y
        if phi < pot['phi_lo'] + 0.02 or phi > pot['phi_hi'] - 0.02 or F < 1e-8:
            return [0.0, 0.0, 0.0, 0.0]
        V, dV = V_and_dV(phi)
        return [dF, -(F / 3.0) * (dphi * dphi + r2 * V), dphi, -3.0 * (dF / F) * dphi + r2 * dV]

    def ev_israel(u, y):
        if u < 1e-9:
            return 1.0
        T4a = T0_abs * np.exp(-lam_T * (y[2] - phi0))
        return y[1] + 0.5 * y[0] * r_scale * T4a
    ev_israel.terminal = True
    ev_israel.direction = -1

    def ev_bounds(u, y):
        return min(y[0] - 1e-6, y[2] - (pot['phi_lo'] + 0.05), (pot['phi_hi'] - 0.05) - y[2])
    ev_bounds.terminal = True

    sol = solve_ivp(rhs, (0.0, 4.0), [1.0, 0.0, phi_eq, 0.0], events=[ev_israel, ev_bounds], rtol=1e-9, atol=1e-11)
    if len(sol.t_events[0]) == 0:
        return None
    F_b, dF_b, phi_b, dphi_b = sol.y_events[0][0]
    f_b = F_b * r_scale
    phi_p_b = dphi_b / r_scale
    T4a_b = T0_abs * np.exp(-lam_T * (phi_b - phi0))
    res = phi_p_b + lam_T * T4a_b
    us, Fs, phis = sol.t, sol.y[0], sol.y[2]
    Vs = np.array([V_and_dV(p)[0] for p in phis])
    bulk_int = np.trapezoid((Fs * r_scale)**3 * Vs, us * r_scale)
    S_E = 2.0 * (-2.0 * np.pi**2 * bulk_int + np.pi**2 * (f_b**3) * T4a_b)
    return {'f_b': f_b, 'phi_b': phi_b, 'T4a_b': T4a_b, 'res': res, 'S_E': S_E, 'dF_b': dF_b}


# ==============================================================================
# CHECK 2: Coupled ODE Verification of Theorem 1 (Quenching + Barrier Floor)
#          and Theorem 2 (Negative-Tension Boundary Proposal)
# ==============================================================================
def check_2_coupled_odes():
    print("=" * 78)
    print("CHECK 2: Coupled Einstein-Modulus ODEs (Theorem 1 Quenching & Theorem 2 Bdy)")
    print("=" * 78)
    lam_ns = np.sqrt(1.5)

    # 2A: LVS BoS quenching & universal barrier floor across delta_V_frac
    print("  [2A] LVS Positive-Tension BoS Barrier Floor (gs=0.1, W0=10, xi=0.5, n=6):")
    floor_ratios = []
    for df in [0.10, 0.03, 0.01, 0.003]:
        lvs = make_lvs_potential(gs=0.1, W0=10.0, xi=0.5, a_s=2*np.pi/6, delta_V_frac=df)
        V_inf, V_bar = lvs['V_min'], lvs['V_bar']
        S_dS = 24.0 * np.pi**2 / V_inf
        S_bar = 24.0 * np.pi**2 / V_bar
        T_ads = 2.0 * np.sqrt(abs(lvs['V_ads']) / 3.0)
        T_flux = 1.0 / (4.0 * np.sqrt(np.pi) * lvs['VE_min'])
        assert T_flux > lvs['T0_crit'], f"Flux wall must violate exact algebraic quenching bound! ratio={T_flux/lvs['T0_crit']}"

        # Verify flux wall is quenched on ODE grid
        phi0, phi_bar = lvs['phi0'], lvs['phi_bar']
        flux_res = [solve_bos_ode(lvs, T_flux, lam_ns, p)['res']
                    for p in np.linspace(phi0 + 1e-4, phi_bar - 1e-4, 15)]
        assert max(flux_res) < 0.0, "Flux-discharging BoS must have strictly negative residual!"

        # Find best surviving sub-critical kappa
        best_S = np.inf
        max_kap = 0.0
        for kap in [0.10, 0.20, 0.25, 0.35]:
            T0 = kap * T_ads
            pts = []
            for pin in np.linspace(phi0 + 1e-4, phi_bar - 1e-4, 24):
                out = solve_bos_ode(lvs, T0, lam_ns, pin)
                if out is not None:
                    pts.append((pin, out['res']))
            for i in range(len(pts) - 1):
                if pts[i][1] * pts[i + 1][1] <= 0:
                    p_sol = brentq(lambda p: solve_bos_ode(lvs, T0, lam_ns, p)['res'],
                                   pts[i][0], pts[i + 1][0], xtol=1e-9)
                    ex = solve_bos_ode(lvs, T0, lam_ns, p_sol)
                    max_kap = max(max_kap, kap)
                    best_S = min(best_S, abs(ex['S_E']))
                    break
        ratio_bar = best_S / S_bar
        floor_ratios.append(ratio_bar)
        print(f"    V_inf/|V_ads|={df:5.3f}: V_bar/V_inf={V_bar/V_inf:6.2f}, T_flux/T0_crit={T_flux/lvs['T0_crit']:6.1f}, "
              f"max_kap={max_kap:.2f}, min|S_ex|/S_dS={best_S/S_dS:.5f}, min|S_ex|/S_dS(V_bar)={ratio_bar:.4f}")
    assert all(0.34 < r < 0.42 for r in floor_ratios), f"Barrier floor ratio out of range: {floor_ratios}"

    # 2B: KKLT quenching verification
    kklt = make_kklt_potential(gs=0.1, W0=1e-10, a=2*np.pi/6, gamma_inf=0.1)
    T_ads_k = 2.0 * np.sqrt(abs(kklt['V_ads']) / 3.0)
    T_flux_k = np.sqrt(0.1) / (4.0 * np.sqrt(np.pi) * kklt['VE_min'])
    q_ratio_k = T_flux_k / kklt['T0_crit']
    res_k = [solve_bos_ode(kklt, T_flux_k, lam_ns, p)['res']
             for p in np.linspace(kklt['phi0'] + 1e-4, kklt['phi_bar'] - 1e-4, 15)]
    assert q_ratio_k > 1e9 and max(res_k) < 0.0
    print(f"  [2B] KKLT Quenching (W0=1e-10, n=6): T_flux/T0_crit = {q_ratio_k:.3e} >> 1, max(res) = {max(res_k):.2e} < 0")

    # 2C: Negative-tension Boundary Proposal ODE verification across 6 decades of |tau0|
    print("  [2C] LVS Negative-Tension Boundary Proposal (V_inf/|V_ads|=0.05, lam=sqrt(3/2)):")
    lvs5 = make_lvs_potential(gs=0.1, W0=10.0, xi=0.5, a_s=2*np.pi/6, delta_V_frac=0.05)
    phi0 = lvs5['phi0']
    V_inf = lvs5['V_min']
    H_inf = np.sqrt(V_inf / 3.0)
    ell_inf = 1.0 / H_inf
    S_dS = 8.0 * np.pi**2 * ell_inf**2
    T_ads = 2.0 * np.sqrt(abs(lvs5['V_ads']) / 3.0)
    T_O5_bare = np.sqrt(0.1) / (4.0 * np.sqrt(np.pi) * lvs5['VE_min'])

    cases = [
        ("3D loop (1e-4*2H)", 1e-4 * 2.0 * H_inf),
        ("KK loop (1e-2*2H)", 1e-2 * 2.0 * H_inf),
        ("Hubble  (1.0*2H) ", 1.0 * 2.0 * H_inf),
        ("AdS (0.5*T_ads)  ", 0.5 * T_ads),
        ("Bare O5- (k=1)   ", T_O5_bare),
        ("Bare O5- (k=10)  ", 10.0 * T_O5_bare),
    ]
    dphis = np.concatenate([-np.geomspace(1e-1, 1e-14, 55), [0.0]])
    for label, T0_abs in cases:
        tau0 = T0_abs / (2.0 * H_inf)
        S_thin = bdy_action(V_inf, T0_abs)
        pts = []
        for dp in dphis:
            out = solve_boundary_ode(lvs5, T0_abs, lam_ns, phi0 + dp)
            if out is not None:
                pts.append((dp, out['res']))
        found = False
        for i in range(len(pts) - 1):
            if pts[i][1] * pts[i + 1][1] <= 0:
                dp_sol = brentq(lambda dp: solve_boundary_ode(lvs5, T0_abs, lam_ns, phi0 + dp)['res'],
                                pts[i][0], pts[i + 1][0], xtol=1e-14)
                ex = solve_boundary_ode(lvs5, T0_abs, lam_ns, phi0 + dp_sol)
                ratio = abs(ex['S_E']) / S_thin
                assert 0.98 < ratio < 1.08, f"Boundary ODE mismatch for {label}: ratio={ratio}"
                print(f"    {label} (|tau0|={tau0:8.2e}): dphi_eq={dp_sol:+.2e}, dphi_b={ex['phi_b']-phi0:+.4f}, "
                      f"|S_ex|/|S_thin|={ratio:.5f}, |S_ex|/S_dS={abs(ex['S_E'])/S_dS:.5f}")
                found = True
                break
        assert found, f"Boundary Proposal root not found for {label}!"
    print("  [PASS] Check 2 passed.\n")


# ==============================================================================
# CHECK 3: Exact Discrete Flux-Lattice Availability (Rigid CY3 & 2-Modulus T^6)
# ==============================================================================
def map_to_fund_domain(tau):
    x, y = tau.real, tau.imag
    for _ in range(1000):
        x = x - np.round(x)
        r2 = x * x + y * y
        if r2 >= 1.0 - 1e-12:
            break
        x, y = -x / r2, y / r2
    return complex(x, y)


def check_3_discrete_lattices():
    print("=" * 78)
    print("CHECK 3: Exact Discrete Flux-Lattice Verification of Clean O5/D5 Availability")
    print("=" * 78)

    # 3A: Rigid CY3 (Lmax=500): f_clean(g_s) = 2 / (pi * Lmax * g_s)
    Lmax = 500
    gs_bulk = []
    for L in range(1, Lmax + 1):
        r = int(np.sqrt(L))
        divs = []
        for d in range(1, r + 1):
            if L % d == 0:
                divs.append(d)
                if d * d != L:
                    divs.append(L // d)
        for a1 in divs:
            b2 = L // a1
            for b1 in range(a1):
                tau = map_to_fund_domain(complex(-b1 / a1, b2 / a1))
                gs_bulk.append(1.0 / tau.imag)
    gs_bulk = np.array(gs_bulk)

    gs_clean = []
    for hB in range(1, int(np.sqrt(Lmax)) + 1):
        for fA in range(hB, Lmax // hB + 1):
            gs_clean.append(hB / fA)
    gs_clean = np.array(gs_clean)

    theory_const = 2.0 / (np.pi * Lmax)
    print(f"  [3A] Rigid CY3 (Lmax={Lmax}): N_bulk = {len(gs_bulk)}, N_clean = {len(gs_clean)}, "
          f"analytic f_clean*g_s = 2/(pi*Lmax) = {theory_const:.6f}")
    edges = np.array([0.01, 0.02, 0.04, 0.08, 0.16, 0.32, 0.64])
    prods = []
    for g1, g2 in zip(edges[:-1], edges[1:]):
        nb = int(np.sum((gs_bulk >= g1) & (gs_bulk < g2)))
        nc = int(np.sum((gs_clean >= g1) & (gs_clean < g2)))
        # Exact bin-averaged f_clean * g_harm: E[1/g] on [g1, g2] is ln(g2/g1)/(g2-g1)
        # => (N_clean/N_bulk) / (ln(g2/g1)/(g2-g1)) = (N_clean/N_bulk) * (g2-g1)/ln(g2/g1) == 2/(pi*Lmax)!
        val = (nc / nb) * (g2 - g1) / np.log(g2 / g1)
        prods.append(val)
        print(f"    gs in [{g1:.2f}, {g2:.2f}]: N_bulk={nb:6d}, N_clean={nc:3d}, "
              f"f_clean*(dg/d ln g)={val:.6f} (ratio to analytic={val/theory_const:.4f})")
    assert all(0.90 < p / theory_const < 1.08 for p in prods), f"Rigid CY3 scaling off: {prods}"

    # 3B: 2-Modulus T^6/(Z2xZ2) clean O5/D5 lattice (Lmax=200): Kahler-invariant |W_hat| = |sqrt(A)-sqrt(B)|
    L2 = 200
    What_nz = []
    for m0 in range(1, L2 + 1):
        for n3 in range(1, L2 // m0 + 1):
            A = m0 * n3
            rem = L2 - A
            if rem < 1:
                continue
            yu = m0 / n3
            for n1 in range(1, rem + 1):
                n2_max = rem // n1
                if n2_max < 1:
                    continue
                n2 = np.arange(1, n2_max + 1, dtype=float)
                y = np.sqrt(yu * (n1 / n2))
                u = np.sqrt(yu * (n2 / n1))
                mask = (y >= 1.0) & (u >= 1.0)
                if not np.any(mask):
                    continue
                B = n1 * n2[mask]
                wh = np.abs(np.sqrt(A) - np.sqrt(B))
                wh = wh[(wh > 1e-12) & (wh < 4.0)]
                if len(wh) > 0:
                    What_nz.append(wh)
    What_nz = np.concatenate(What_nz)
    ws = np.array([0.2, 0.4, 0.8, 1.6, 3.2])
    ns = np.array([int(np.sum(What_nz < w)) for w in ws])
    slope_clean = float(np.polyfit(np.log(ws), np.log(ns), 1)[0])
    print(f"  [3B] 2-Modulus T^6/(Z2xZ2) Clean O5/D5 (Lmax={L2}):")
    for w, n in zip(ws, ns):
        print(f"    |W_hat| < {w:4.2f}: N_clean = {n:6d}, N_clean/w = {n/w:9.1f}")
    print(f"    Fitted cumulative exponent: {slope_clean:.4f} (analytic: 1.0000 vs bulk 2.0000)")
    assert 0.95 < slope_clean < 1.12, f"Clean |W_hat| exponent out of bounds: {slope_clean}"
    print("  [PASS] Check 3 passed.\n")


# ==============================================================================
# CHECK 4: Full Landscape Sampling, Tension Correlations, & LV Scale Weighting
#          across LVS Fibre Inflation, LVS Blow-up KMI, and KKLT
# ==============================================================================
C_CY_UNIT = 8.0 * (np.pi**0.25)  # 2310.06021 Eq. (511) at 2*pi*eta = 1, theta = 0


def analyze_lvs_class(model='fibre', n_rank=6, xi=0.5, Lmax=500, n_gs=320, n_W0=260):
    a_s = 2.0 * np.pi / n_rank
    A_s = 1.0
    if model == 'fibre':
        alpha, gamma = 0.5, 1.0
        C1KK, C2KK, C12W = 0.15, 0.08, 1.0
        phi_star = 5.7
        exp_kphi = np.exp(2.0 * phi_star / np.sqrt(3.0))
        plateau_fac = 1.0 - (4.0 / 3.0) * np.exp(-phi_star / np.sqrt(3.0))
    else:
        alpha, gamma = 1.0, 1.0

    # Work completely in log-space to avoid any float64 overflow at tiny g_s!
    gs_min, gs_max = 1.0 / Lmax, 0.25
    W0_min, W0_max = 1e-2, np.sqrt(Lmax)
    lgs_grid = np.linspace(np.log(gs_min), np.log(gs_max), n_gs)
    lW0_grid = np.linspace(np.log(W0_min), np.log(W0_max), n_W0)
    dlgs = lgs_grid[1] - lgs_grid[0]
    dlW0 = lW0_grid[1] - lW0_grid[0]
    LGS, LW0 = np.meshgrid(lgs_grid, lW0_grid, indexing='ij')
    GS = np.exp(LGS)
    W0 = np.exp(LW0)

    xi_hat = xi / (GS**1.5)
    tau_s = (xi_hat / (2.0 * alpha * gamma))**(2.0 / 3.0)
    ln_VE = np.log((3.0 * alpha * gamma * np.sqrt(tau_s)) / (4.0 * a_s * A_s)) + LW0 + a_s * tau_s
    ln_Vads = np.log((GS / (8.0 * np.pi)) * (3.0 * alpha * gamma * np.sqrt(tau_s)) / (2.0 * a_s)) + 2.0 * LW0 - 3.0 * ln_VE
    ln_MKK = -0.5 * np.log(4.0 * np.pi) - (2.0 / 3.0) * ln_VE

    if model == 'fibre':
        R_lp = 2.0 * (GS**4) * (C1KK * C2KK / C12W)**2
        ln_tau1_min = (2.0 / 3.0) * (np.log(4.0 * (GS * C1KK)**2 / (4.0 * alpha * C12W)) + ln_VE)
        ln_t1_star = ln_VE - (ln_tau1_min + 2.0 * phi_star / np.sqrt(3.0))
        ln_Vinf = (np.log((3.0 / (8.0 * np.pi)) * ((alpha * C12W)**(4.0 / 3.0) / (C1KK**(2.0 / 3.0))) * plateau_fac)
                   + (1.0 / 3.0) * LGS + 2.0 * LW0 - (10.0 / 3.0) * ln_VE)
        ln_Hinf = 0.5 * (ln_Vinf - np.log(3.0))
        # Exact LVS volume-stability bound V_inf < 0.20 * |V_ads| (from Check 1: delta_max = 0.2066)
        mask = (
            (tau_s >= 2.0) & (a_s * tau_s >= 3.0) & (ln_VE >= np.log(10.0 * xi_hat)) &
            (R_lp <= 3e-5) & (ln_t1_star >= 0.0) & (ln_tau1_min >= np.log(2.0)) &
            (ln_Hinf < ln_MKK + np.log(0.1)) & (ln_Vinf < ln_Vads + np.log(0.20)) &
            (ln_Vinf > np.log(1e-120))
        )
    else:
        rho_kmi = 1.0 / (12.0 * np.maximum(ln_VE, 2.0))
        ln_Vinf = np.log(rho_kmi * 3.0 * xi / (32.0 * np.pi)) - 0.5 * LGS + 2.0 * LW0 - 3.0 * ln_VE
        ln_Hinf = 0.5 * (ln_Vinf - np.log(3.0))
        mask = (
            (tau_s >= 2.0) & (a_s * tau_s >= 3.0) & (ln_VE >= np.log(10.0 * xi_hat)) &
            (ln_Hinf < ln_MKK + np.log(0.1)) & (ln_Vinf > np.log(1e-120))
        )

    gs_v = GS[mask]
    W0_v = W0[mask]
    lnVE_v = ln_VE[mask]
    VE_v = np.exp(lnVE_v)
    Vads_v = np.exp(ln_Vads[mask])
    Vinf_v = np.exp(ln_Vinf[mask])
    MKK_v = np.exp(ln_MKK[mask])
    m32_v = np.sqrt(gs_v / (8.0 * np.pi)) * W0_v / VE_v
    ell_ads_inv = np.sqrt(Vads_v / 3.0)

    # Exact universal LVS barrier height V_bar(V_inf, |V_ads|) ~ max(V_inf, 0.1078*|V_ads| + 0.37*V_inf)
    Vbar_v = np.maximum(Vinf_v, 0.1078 * Vads_v + 0.37 * Vinf_v)
    S_dS = 24.0 * np.pi**2 / Vinf_v
    S_bar_floor = 0.367 * (24.0 * np.pi**2 / Vbar_v)

    tdict = {
        'shrink_CY':  C_CY_UNIT / VE_v,
        'bare_O5':    np.sqrt(gs_v) / (4.0 * np.sqrt(np.pi) * VE_v),
        'clean_AdS':  0.20 * 2.0 * ell_ads_inv,
        'clean_ap3':  Vads_v / MKK_v,
        'clean_KKlp': (1.0 / (16.0 * np.pi)) * (m32_v**2) * MKK_v,
        'clean_3Dlp': (1.0 / (16.0 * np.pi)) * (m32_v**3),
        'clean_seqS': (1.0 / (16.0 * np.pi)) * (m32_v**4.5),
        'clean_seqG': (1.0 / (16.0 * np.pi)) * (m32_v**6.0),
    }

    actions = {
        'NB_S4':      S_dS,
        'CY_bdy':     bdy_action(Vinf_v, tdict['shrink_CY']),
        'bareO5_bdy': bdy_action(Vinf_v, tdict['bare_O5']),
        'clean_BoS':  np.maximum(bos_action(Vinf_v, tdict['clean_AdS']), S_bar_floor),
        'clean_ap3':  bdy_action(Vinf_v, tdict['clean_ap3']),
        'clean_KKlp': bdy_action(Vinf_v, tdict['clean_KKlp']),
        'clean_3Dlp': bdy_action(Vinf_v, tdict['clean_3Dlp']),
        'clean_seqS': bdy_action(Vinf_v, tdict['clean_seqS']),
        'clean_seqG': bdy_action(Vinf_v, tdict['clean_seqG']),
    }

    # Exact measure weights on log(gs) x log(W0) grid:
    # Bulk:  dg_s * W0 dW0 = gs * W0^2 * dlgs * dlW0
    # Clean: (dg_s/gs) * dW0 = W0 * dlgs * dlW0
    w_bulk = gs_v * (W0_v**2) * dlgs * dlW0
    w_clean = W0_v * dlgs * dlW0

    lV = np.log(Vinf_v)
    log10V = lV / np.log(10.0)
    print(f"  --- {model.upper()} (n={n_rank}, xi={xi}, Lmax={Lmax}): N_ctrl={len(Vinf_v)}, "
          f"log10(V_inf/M_P^4) in [{log10V.min():.2f}, {log10V.max():.2f}] ---")
    print(f"    {'Channel':11s} | {'gamma_T':8s} | {'-alpha_S':8s} | {'min|S|':9s} | {'max|S|':9s} | {'log10 V* (LV peak)':18s}")

    slopes = {}
    fine_bins = np.linspace(log10V.min(), log10V.max(), 80)
    for ch in ['NB_S4', 'CY_bdy', 'bareO5_bdy', 'clean_BoS', 'clean_ap3', 'clean_KKlp', 'clean_3Dlp', 'clean_seqS', 'clean_seqG']:
        S_ch = actions[ch]
        w_ch = w_bulk if ch in ['NB_S4', 'CY_bdy'] else w_clean
        wn = w_ch / np.sum(w_ch)
        mV = np.sum(wn * lV)
        varV = np.sum(wn * (lV - mV)**2)
        lS = np.log(np.maximum(S_ch, 1e-300))
        mS = np.sum(wn * lS)
        sl_S = float(np.sum(wn * (lV - mV) * (lS - mS)) / varV)
        if ch == 'NB_S4':
            sl_T = np.nan
            sl_T_s = "    --  "
        else:
            tk = {'CY_bdy': 'shrink_CY', 'bareO5_bdy': 'bare_O5', 'clean_BoS': 'clean_AdS',
                  'clean_ap3': 'clean_ap3', 'clean_KKlp': 'clean_KKlp', 'clean_3Dlp': 'clean_3Dlp',
                  'clean_seqS': 'clean_seqS', 'clean_seqG': 'clean_seqG'}[ch]
            lT = np.log(tdict[tk])
            mT = np.sum(wn * lT)
            sl_T = float(np.sum(wn * (lV - mV) * (lT - mT)) / varV)
            sl_T_s = f"{sl_T:+8.4f}"
        slopes[ch] = (sl_T, sl_S)

        best_lw, best_v = -np.inf, np.nan
        for b1, b2 in zip(fine_bins[:-1], fine_bins[1:]):
            m = (log10V >= b1) & (log10V < b2)
            if not np.any(m):
                continue
            lw = logsumexp(np.log(w_ch[m]) - S_ch[m])
            if lw > best_lw:
                best_lw, best_v = lw, 0.5 * (b1 + b2)
        print(f"    {ch:11s} | {sl_T_s} | {sl_S:+8.4f} | {S_ch.min():9.2e} | {S_ch.max():9.2e} | {best_v:8.2f}")

    # Relative availability across bins
    bins7 = np.linspace(log10V.min(), log10V.max(), 8)
    f_list = []
    for b1, b2 in zip(bins7[:-1], bins7[1:]):
        m = (log10V >= b1) & (log10V < b2)
        if np.sum(m) >= 5:
            f_list.append((0.5 * (b1 + b2), np.sum(w_clean[m]) / np.sum(w_bulk[m])))
    f_boost = f_list[0][1] / f_list[-1][1]
    print(f"    Availability enhancement low-V vs high-V: f_clean({f_list[0][0]:.1f})/f_clean({f_list[-1][0]:.1f}) = {f_boost:.2f}x")
    return slopes, actions, Vinf_v, VE_v, gs_v, W0_v


def analyze_kklt_class(n_rank=6, Lmax=500, gamma_inf=0.1, n_gs=150, n_W0=300):
    a = 2.0 * np.pi / n_rank
    A = 1.0
    gs_min, gs_max = 1.0 / Lmax, 0.25
    W0_min, W0_max = 1e-20, 1e-2
    lgs_grid = np.linspace(np.log(gs_min), np.log(gs_max), n_gs)
    lW0_grid = np.linspace(np.log(W0_min), np.log(W0_max), n_W0)
    dlgs = lgs_grid[1] - lgs_grid[0]
    dlW0 = lW0_grid[1] - lW0_grid[0]

    W0_arr = np.exp(lW0_grid)
    tau_arr = np.zeros_like(W0_arr)
    for j, w0 in enumerate(W0_arr):
        t = np.log(1.0 / w0) / a
        for _ in range(15):
            t = np.log((2.0 * a * A * t) / (3.0 * w0) * (1.0 + 2.5 / (a * t))) / a
        tau_arr[j] = t

    GS, W0 = np.meshgrid(np.exp(lgs_grid), W0_arr, indexing='ij')
    TAU = np.broadcast_to(tau_arr[None, :], GS.shape)
    VE = TAU**1.5
    V_ads_abs = (3.0 * GS * W0**2) / (8.0 * np.pi * VE**2)
    V_inf = gamma_inf * V_ads_abs
    H_inf = np.sqrt(V_inf / 3.0)
    M_KK = 1.0 / (np.sqrt(4.0 * np.pi) * VE**(2.0 / 3.0))
    mask = (a * TAU >= 5.0) & (H_inf < 0.1 * M_KK)

    gs_v, W0_v, VE_v, Vads_v, Vinf_v, MKK_v = GS[mask], W0[mask], VE[mask], V_ads_abs[mask], V_inf[mask], M_KK[mask]
    m32_v = np.sqrt(gs_v / (8.0 * np.pi)) * W0_v / VE_v
    w_bulk = gs_v * (W0_v**2) * dlgs * dlW0
    w_clean = W0_v * dlgs * dlW0

    tdict = {
        'shrink_CY':  C_CY_UNIT / VE_v,
        'bare_O5':    np.sqrt(gs_v) / (4.0 * np.sqrt(np.pi) * VE_v),
        'clean_ap3':  Vads_v / MKK_v,
        'clean_KKlp': (1.0 / (16.0 * np.pi)) * (m32_v**2) * MKK_v,
        'clean_3Dlp': (1.0 / (16.0 * np.pi)) * (m32_v**3),
    }
    actions = {
        'NB_S4':      24.0 * np.pi**2 / Vinf_v,
        'CY_bdy':     bdy_action(Vinf_v, tdict['shrink_CY']),
        'bareO5_bdy': bdy_action(Vinf_v, tdict['bare_O5']),
        'clean_ap3':  bdy_action(Vinf_v, tdict['clean_ap3']),
        'clean_KKlp': bdy_action(Vinf_v, tdict['clean_KKlp']),
        'clean_3Dlp': bdy_action(Vinf_v, tdict['clean_3Dlp']),
    }
    lV = np.log(Vinf_v)
    log10V = lV / np.log(10.0)
    print(f"  --- KKLT (n={n_rank}, gamma_inf={gamma_inf}, Lmax={Lmax}): N_ctrl={len(Vinf_v)}, "
          f"log10(V_inf/M_P^4) in [{log10V.min():.2f}, {log10V.max():.2f}] ---")
    print(f"    {'Channel':11s} | {'gamma_T':8s} | {'-alpha_S':8s} | {'min|S|':9s} | {'max|S|':9s} | {'log10 V* (LV peak)':18s}")
    slopes = {}
    fine_bins = np.linspace(log10V.min(), log10V.max(), 80)
    for ch in ['NB_S4', 'CY_bdy', 'bareO5_bdy', 'clean_ap3', 'clean_KKlp', 'clean_3Dlp']:
        S_ch = actions[ch]
        w_ch = w_bulk if ch in ['NB_S4', 'CY_bdy'] else w_clean
        wn = w_ch / np.sum(w_ch)
        mV = np.sum(wn * lV)
        varV = np.sum(wn * (lV - mV)**2)
        lS = np.log(np.maximum(S_ch, 1e-300))
        mS = np.sum(wn * lS)
        sl_S = float(np.sum(wn * (lV - mV) * (lS - mS)) / varV)
        if ch == 'NB_S4':
            sl_T = np.nan
            sl_T_s = "    --  "
        else:
            tk = {'CY_bdy': 'shrink_CY', 'bareO5_bdy': 'bare_O5',
                  'clean_ap3': 'clean_ap3', 'clean_KKlp': 'clean_KKlp', 'clean_3Dlp': 'clean_3Dlp'}[ch]
            lT = np.log(tdict[tk])
            mT = np.sum(wn * lT)
            sl_T = float(np.sum(wn * (lV - mV) * (lT - mT)) / varV)
            sl_T_s = f"{sl_T:+8.4f}"
        slopes[ch] = (sl_T, sl_S)

        best_lw, best_v = -np.inf, np.nan
        for b1, b2 in zip(fine_bins[:-1], fine_bins[1:]):
            m = (log10V >= b1) & (log10V < b2)
            if not np.any(m):
                continue
            lw = logsumexp(np.log(w_ch[m]) - S_ch[m])
            if lw > best_lw:
                best_lw, best_v = lw, 0.5 * (b1 + b2)
        print(f"    {ch:11s} | {sl_T_s} | {sl_S:+8.4f} | {S_ch.min():9.2e} | {S_ch.max():9.2e} | {best_v:8.2f}")

    # Exact constancy check for KKLT 3D-loop action: pi / (4 * gamma_inf^{3/2})
    S_3d_exact = np.pi / (4.0 * gamma_inf**1.5)
    assert np.allclose(actions['clean_3Dlp'], S_3d_exact, rtol=1e-4)

    bins7 = np.linspace(log10V.min(), log10V.max(), 8)
    f_pts = []
    for b1, b2 in zip(bins7[:-1], bins7[1:]):
        m = (log10V >= b1) & (log10V < b2)
        if np.sum(m) >= 5:
            f_pts.append((0.5 * (b1 + b2), np.sum(w_clean[m]) / np.sum(w_bulk[m])))
    slope_f = float(np.polyfit([x[0] for x in f_pts], np.log10([x[1] for x in f_pts]), 1)[0])
    print(f"    KKLT 3D-loop exact flat action: |S_b| = pi/(4*gamma^(3/2)) = {S_3d_exact:.4f} (verified to 1e-4)")
    print(f"    KKLT availability scaling: f_clean(V_inf) ~ V_inf^({slope_f:+.4f}) (analytic: -0.5000)")
    assert -0.52 < slope_f < -0.43
    return slopes


def check_4_landscape_sampling():
    print("=" * 78)
    print("CHECK 4: Landscape Correlations & Linde-Vilenkin Scale Weighting")
    print("=" * 78)
    sl_f, _, _, _, _, _ = analyze_lvs_class('fibre', n_rank=6, xi=0.5, Lmax=500)
    sl_k, _, _, _, _, _ = analyze_lvs_class('kmi', n_rank=6, xi=0.5, Lmax=500)
    sl_kk = analyze_kklt_class(n_rank=6, Lmax=500, gamma_inf=0.1)

    # Assert exact analytical correlation law alpha_eff = 3/2 - gamma_T for small-|tau| Boundary channels
    for name, sl in [('Fibre', sl_f), ('KMI', sl_k), ('KKLT', sl_kk)]:
        for ch in ['clean_ap3', 'clean_KKlp', 'clean_3Dlp']:
            gT, neg_aS = sl[ch]
            # Exact relation: d ln|S_b|/d ln V = d ln|T4|/d ln V - 3/2 = gamma_T - 1.5!
            assert abs(neg_aS - (gT - 1.5)) < 0.01, f"{name} {ch}: {neg_aS} vs {gT - 1.5}"

    # Verify exact sign reversal of d ln|S_b|/d ln V for sequestered LVS channels:
    assert sl_k['clean_seqS'][1] > 0.0 and sl_k['clean_seqG'][1] > 0.0
    assert sl_f['clean_seqG'][1] > 0.0 and sl_f['clean_3Dlp'][1] < 0.0

    # COBE-normalized benchmark comparison: Fibre (0808.0691 SV1) vs Blow-up KMI (0509012)
    print("\n  --- COBE-Normalized Benchmark Comparison: Fibre Inflation vs Blow-up KMI ---")
    # Fibre SV1 (0808.0691 Table 1-2): VE=1710, gs=0.3 -> let us use perturbative gs=0.1, VE=2.5e3, W0=15, r=0.005
    # With COBE A_s = V_inf / (24*pi^2 * eps) = 2.1e-9:
    #   Fibre: eps = r/16 = 0.005/16 = 3.125e-4 => V_inf = 1.55e-10 M_P^4 (V_inf^{1/4} = 8.6e15 GeV)
    #   KMI:   eps = 1e-13 (0509012 Sec. 3.1)   => V_inf = 4.97e-20 M_P^4 (V_inf^{1/4} = 3.6e13 GeV)
    V_fib_cobe = 24.0 * np.pi**2 * 2.1e-9 * (0.005 / 16.0)
    V_kmi_cobe = 24.0 * np.pi**2 * 2.1e-9 * 1e-13
    # Corresponding representative LVS parameters (VE=2.5e3, gs=0.15, W0=15 for Fibre; VE=1e6, gs=0.06, W0=10 for KMI)
    for label, VE_b, gs_b, W0_b, V_b in [
        ("Fibre COBE (r=0.005, VE=2.5e3)", 2.5e3, 0.15, 15.0, V_fib_cobe),
        ("KMI COBE   (r=1.6e-12, VE=1e6)", 1.0e6, 0.06, 10.0, V_kmi_cobe),
    ]:
        S_dS = 24.0 * np.pi**2 / V_b
        M_KK = 1.0 / (np.sqrt(4.0 * np.pi) * VE_b**(2.0 / 3.0))
        m32 = np.sqrt(gs_b / (8.0 * np.pi)) * W0_b / VE_b
        S_KKlp = bdy_action(V_b, (1.0 / (16.0 * np.pi)) * m32**2 * M_KK)
        S_3Dlp = bdy_action(V_b, (1.0 / (16.0 * np.pi)) * m32**3)
        S_seqS = bdy_action(V_b, (1.0 / (16.0 * np.pi)) * m32**4.5)
        # Topological clean availability penalty for h^{2,1}_- = 100, Lmax = 500:
        # ln(1/f_clean) ~ (h^{2,1}_- + 1) * ln(2*pi*e*Lmax / (2*(h^{2,1}_-+1)))
        h21 = 100
        dN_avail = (h21 + 1) * np.log(2.0 * np.pi * np.e * 500.0 / (2.0 * (h21 + 1)))
        assert S_dS - S_3Dlp > 1e6 * dN_avail, "Clean ETW creation advantage must crush availability penalty!"
        print(f"    {label}: V_inf={V_b:.2e}, S_dS={S_dS:.2e}, |S_KKlp|={S_KKlp:.2e}, "
              f"|S_3Dlp|={S_3Dlp:.2e}, |S_seqS|={S_seqS:.2e} (avail penalty ln(1/f)={dN_avail:.0f})")

    print("  [PASS] Check 4 passed.\n")


if __name__ == "__main__":
    t_start = time.time()
    check_1_identities()
    check_2_coupled_odes()
    check_3_discrete_lattices()
    check_4_landscape_sampling()
    print("=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {time.time() - t_start:.2f}s!")
    print("=" * 78)
