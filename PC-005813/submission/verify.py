#!/usr/bin/env python3
"""
Revised verification script for PC-005813 (PC-5813):
Correlation between end-of-the-world brane tension and inflationary energy scale
in explicit Type IIB O3/O7 Calabi-Yau orientifold compactifications.

Addresses all three reviewer requests on issue #12946:
  1. Enforces explicit 4D EFT slab-thickness cut 2*r_b*M_KK >= Lambda_EFT (1, 3, 10)
     and brane radius cut R_b*M_KK >= Lambda_EFT across all channels and ensembles;
     audits previous COBE benchmarks and self-consistent COBE benchmarks; proves
     Theorem 3 (4D EFT slab-thickness floor & no-go for scale-flatness/inversion).
  2. Evaluates both signs of the uncomputed clean-wall tension correction:
     Hypothesis H_- (T4_clean < 0, Boundary Proposal) and Branch H_+ (T4_clean > 0,
     sub-critical clean BoS vs. supercritical quenched regime).
  3. Repairs Theorem 1: reproduces the reviewer's exact counterexample
     (T0 / T0_crit = 2.6994 at phi(0) = 0), verifies hypotheses (H1)-(H3) on LVS
     and KKLT potentials, and scans ALL four starting-point regions including
     beyond the barrier and beyond the turnaround point.

Uses ONLY Python standard library, numpy, and scipy (no network).
"""

import os
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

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


def bdy_geometry(V_inf, T4_abs):
    """Thin-wall Boundary Proposal slab thickness 2*r_b and ETW brane radius R_b (M_P = 1)."""
    H = np.sqrt(V_inf / 3.0)
    tau = T4_abs / (2.0 * H)
    L_slab = (2.0 / H) * np.arctan(tau)
    R_b = 1.0 / (H * np.sqrt(1.0 + tau * tau))
    return L_slab, R_b, tau


def bos_geometry(V_inf, T4_pos):
    """Thin-wall positive-tension BoS proper radius r_b and ETW brane radius R_b (M_P = 1)."""
    H = np.sqrt(V_inf / 3.0)
    tau = T4_pos / (2.0 * H)
    r_b = (1.0 / H) * np.arctan(1.0 / np.maximum(tau, 1e-300))
    R_b = 1.0 / (H * np.sqrt(1.0 + tau * tau))
    return r_b, R_b, tau


def eft_floor_action(V_inf, M_KK, lam_eft=1.0):
    """Exact universal 4D EFT Boundary action floor for 2*r_b*M_KK >= lam_eft (Theorem 3)."""
    H = np.sqrt(V_inf / 3.0)
    S_dS = 24.0 * np.pi**2 / V_inf
    arg = np.minimum(0.5 * lam_eft * H / M_KK, 0.5 * np.pi)
    return S_dS * np.sin(arg)


# ==============================================================================
# CHECK 1: Frame Dictionary, No-Scale Cancellation, Thin-Wall & EFT Identities
# ==============================================================================
def check_1_identities():
    print("=" * 78)
    print("CHECK 1: Frame Dictionary, No-Scale Cancellation, Slab & Theorem 1/3 Checks")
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

    # Check thin-wall limits & exact Boundary action-thickness identity |S_b| = S_dS * sin(H * L_slab / 2)
    V_test = 1e-12
    H_test = np.sqrt(V_test / 3.0)
    S_dS_test = 24.0 * np.pi**2 / V_test
    T_big = 1e4 * 2.0 * H_test
    T_small = 1e-4 * 2.0 * H_test
    assert np.isclose(bos_action(V_test, T_big), 8.0 * np.pi**2 / T_big**2, rtol=1e-7)
    assert np.isclose(bdy_action(V_test, T_small), 4.0 * np.pi**2 * T_small / H_test**3, rtol=1e-7)
    for tau_val in [1e-6, 1e-3, 0.2, 1.0, 10.0, 1e4]:
        T_val = 2.0 * H_test * tau_val
        L_slab, R_b, _ = bdy_geometry(V_test, T_val)
        Sb_exact = bdy_action(V_test, T_val)
        assert np.isclose(Sb_exact, S_dS_test * np.sin(0.5 * H_test * L_slab), rtol=1e-14)
    # Check small-tension slab thickness 2*r_b ~ |T4| / H^2
    L_sm, _, _ = bdy_geometry(V_test, T_small)
    assert np.isclose(L_sm, T_small / (H_test**2), rtol=1e-7)

    # Universal LVS destabilization bound for V(x) = -x^{-3}(1 + 3 ln x) + D x^{-4/3}
    x_crit = np.exp(0.6)
    D_crit = 81.0 / (20.0 * np.e)
    delta_max = 1.25 * np.exp(-1.8)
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

    # Verify Theorem 1 hypotheses (H1)-(H3) on universal LVS shape (x in [1e-3, 1e3])
    # and on KKLT potential (a*tau in [1.5, 200])
    xs = np.geomspace(1e-3, 1e3, 20000)
    for delta_test in [0.005, 0.05, 0.15]:
        D_t = brentq(lambda d: min_u(d)[1] - delta_test, D0, D_crit - 1e-6, xtol=1e-13)
        xm_t, Vm_t = min_u(D_t)
        rb_t = minimize_scalar(lambda x: -(-(1.0 + 3.0 * np.log(x)) / x**3 + D_t / x**(4.0 / 3.0)),
                               bounds=(xm_t + 1e-4, 10.0), method='bounded', options={'xatol': 1e-13})
        xb_t = rb_t.x
        Vx = -(1.0 + 3.0 * np.log(xs)) / xs**3 + D_t / xs**(4.0 / 3.0)
        dVx = 9.0 * np.log(xs) / xs**4 - (4.0 / 3.0) * D_t / xs**(7.0 / 3.0)
        assert np.all(Vx > 0.0), "LVS universal shape must satisfy H1 (V >= 0)"
        assert np.all(dVx[xs < xm_t * (1.0 - 1e-5)] < 0.0), "LVS universal shape must satisfy H2 (V' < 0 for x < x0)"
        assert np.all(dVx[xs > xb_t * (1.0 + 1e-5)] < 0.0), "LVS universal shape must satisfy H3 (V' < 0 for x > x_bar)"

    # Analytic KKLT H1-H3 check across a*tau in [1.5, 200] (W0=1e-10, a=pi/3, gamma_inf=0.1)
    a_k, W0_k, gs_k = 2.0 * np.pi / 6.0, 1e-10, 0.1
    pref_k = gs_k / (8.0 * np.pi)
    def Vk_no(t):
        e1 = np.exp(-a_k * t)
        return pref_k * ((4.0 / 3.0) * a_k**2 * e1**2 / t * (1.0 + 3.0 / (a_k * t)) - 4.0 * a_k * W0_k * e1 / t**2)
    t_ads_k = minimize_scalar(Vk_no, bounds=(15.0, 35.0), method='bounded', options={'xatol': 1e-13}).x
    V_ads_k = Vk_no(t_ads_k)
    Dup_k = brentq(lambda d: minimize_scalar(lambda t: Vk_no(t) + d / t**2, bounds=(t_ads_k - 1.0, t_ads_k + 3.0),
                   method='bounded', options={'xatol': 1e-13}).fun - 0.1 * abs(V_ads_k),
                   0.5 * 1.1 * abs(V_ads_k) * t_ads_k**2, 2.0 * 1.1 * abs(V_ads_k) * t_ads_k**2, xtol=1e-40)
    t0_k = minimize_scalar(lambda t: Vk_no(t) + Dup_k / t**2, bounds=(t_ads_k - 1.0, t_ads_k + 3.0),
                           method='bounded', options={'xatol': 1e-13}).x
    tbar_k = minimize_scalar(lambda t: -(Vk_no(t) + Dup_k / t**2), bounds=(t0_k + 1e-3, t0_k + 10.0),
                             method='bounded', options={'xatol': 1e-13}).x
    ts_k = np.linspace(1.5 / a_k, 200.0 / a_k, 20000)
    xk = a_k * ts_k
    ek = np.exp(-xk)
    Vk_arr = Vk_no(ts_k) + Dup_k / ts_k**2
    # Exact derivative of Vk_no + Dup/tau^2 (with A=1): 2x^2 + 7x + 6 = (2x + 3)(x + 2)
    dVk_arr = (-pref_k * 4.0 * a_k * ek / ts_k**3 * ((1.0 / 3.0) * ek * (2*xk**2 + 7*xk + 6) - W0_k * (xk + 2))
               - 2.0 * Dup_k / ts_k**3)
    # Cross-check exact derivative formula against finite difference in all three regions
    for t_chk in [2.0 / a_k, 0.5 * (t0_k + tbar_k), 50.0 / a_k]:
        x_chk = a_k * t_chk; e_chk = np.exp(-x_chk)
        d_an = (-pref_k * 4.0 * a_k * e_chk / t_chk**3 * ((1.0 / 3.0) * e_chk * (2*x_chk**2 + 7*x_chk + 6) - W0_k * (x_chk + 2))
                - 2.0 * Dup_k / t_chk**3)
        dt = 1e-6 * t_chk
        d_fd = ((Vk_no(t_chk + dt) + Dup_k / (t_chk + dt)**2) - (Vk_no(t_chk - dt) + Dup_k / (t_chk - dt)**2)) / (2.0 * dt)
        assert abs(d_an - d_fd) <= 1e-8 * max(abs(d_an), abs(d_fd))
    assert np.all(Vk_arr > 0.0), "KKLT must satisfy H1 (V >= 0)"
    assert np.all(dVk_arr[ts_k < t0_k - 1e-4] < 0.0), "KKLT must satisfy H2 (V' < 0 for tau < tau0)"
    assert np.all(dVk_arr[ts_k > tbar_k + 1e-4] < 0.0), "KKLT must satisfy H3 (V' < 0 for tau > tau_bar)"
    # Verify exact algebraic factorization (2x^2+7x+6)=(2x+3)(x+2) & strict unimodality of tau^(p+1) V'_no_up for p>=2
    assert np.allclose(2*xk**2 + 7*xk + 6, (2*xk + 3) * (xk + 2), rtol=1e-14)
    c_k = 1.0 / (3.0 * W0_k)
    xk_gt = xk[xk > a_k * t_ads_k + 1e-4]
    ak_v = c_k * np.exp(-xk_gt) * (2*xk_gt + 1.0)
    bk_v = c_k * np.exp(-xk_gt) * (2*xk_gt + 3.0)
    da_v = c_k * np.exp(-xk_gt) * (1.0 - 2*xk_gt)
    assert np.all(bk_v < 1.0) and np.all((da_v * (1.0 - bk_v) - ak_v**2) < 0.0)

    print(f"  alpha = {alpha:.6f}, beta = {beta:.6f}, lam_5brane = {lam_5brane:.6f}")
    print(f"  No-scale cancellation 1/4 - lam_T^2/6 = {cancel:.2e} (EXACT)")
    print(f"  Exact Boundary identity |S_b| = S_dS * sin(H * L_slab / 2) verified to 1e-14")
    print(f"  Universal LVS uplift destabilization: x_crit = {x_crit:.4f}, delta_max = {delta_max:.4f}")
    print(f"  Universal LVS barrier (delta=0): x_min = {xm0:.4f}, x_bar = {rb0.x:.4f}, V_bar/|V_ads| = {Vbar0:.4f}")
    print(f"  Analytic Theorem 1 hypotheses (H1)-(H3) verified on LVS (x in [1e-3,1e3]) & KKLT (a*tau in [1.5,200]).")
    print("  [PASS] Check 1 passed.\n")


# ==============================================================================
# Potential Builders & Coupled 4D Einstein-Modulus ODE Solvers
# ==============================================================================
def make_lvs_potential(gs=0.1, W0=10.0, xi=0.5, a_s=2*np.pi/6, A_s=1.0, alpha=1.0, lam_s=1.0,
                       uplift_power=4.0/3.0, delta_V_frac=0.05, phi_hi_pad=6.0):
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

    phi_lo = max(0.5, phi0 - 3.5)
    phi_hi = phi_turn + phi_hi_pad
    Ngrid = 1000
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


def make_kklt_potential(gs=0.1, W0=1e-10, a=2*np.pi/6, A=1.0, uplift_power=4.0/3.0, gamma_inf=0.1, phi_hi_pad=5.0):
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

    phi_lo = max(0.5, phi0 - 1.5)
    phi_hi = phi_turn + phi_hi_pad
    Ngrid = 1000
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
    r_b = sol.t_events[0][0] * r_scale
    f_b = F_b * r_scale
    phi_p_b = dphi_b / r_scale
    T4_b = T0 * np.exp(-lam_T * (phi_b - phi0))
    res = phi_p_b - lam_T * T4_b
    us, Fs, phis = sol.t, sol.y[0], sol.y[2]
    Vs = np.array([V_and_dV(p)[0] for p in phis])
    bulk_int = np.trapezoid((Fs * r_scale)**3 * Vs, us * r_scale)
    S_E = -2.0 * np.pi**2 * bulk_int - np.pi**2 * (f_b**3) * T4_b
    return {'r_b': r_b, 'f_b': f_b, 'phi_b': phi_b, 'T4_b': T4_b, 'res': res, 'S_E': S_E, 'dF_b': dF_b}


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
    r_b = sol.t_events[0][0] * r_scale
    f_b = F_b * r_scale
    phi_p_b = dphi_b / r_scale
    T4a_b = T0_abs * np.exp(-lam_T * (phi_b - phi0))
    res = phi_p_b + lam_T * T4a_b
    us, Fs, phis = sol.t, sol.y[0], sol.y[2]
    Vs = np.array([V_and_dV(p)[0] for p in phis])
    bulk_int = np.trapezoid((Fs * r_scale)**3 * Vs, us * r_scale)
    S_E = 2.0 * (-2.0 * np.pi**2 * bulk_int + np.pi**2 * (f_b**3) * T4a_b)
    return {'r_b': r_b, 'f_b': f_b, 'phi_b': phi_b, 'T4a_b': T4a_b, 'res': res, 'S_E': S_E, 'dF_b': dF_b}


# ==============================================================================
# CHECK 2: Repaired Theorem 1 (Counterexample + Full 4-Region Beyond-Barrier Scan),
#          Sub-Critical BoS Floors (LVS & KKLT), and Coupled Boundary ODE Thickness
# ==============================================================================
def check_2_coupled_odes():
    print("=" * 78)
    print("CHECK 2: Repaired Theorem 1 (Counterexample + Full-Domain Scan) & Theorem 2")
    print("=" * 78)
    lam_ns = np.sqrt(1.5)

    # [2A] Exact reproduction of the reviewer's counterexample to unrepaired Theorem 1
    def V_ce(phi):
        t1 = 0.5 * (1.0 + np.tanh(2.0 * phi))
        e6 = np.exp(np.clip(6.0 * (phi - 2.6), -500.0, 500.0))
        t2 = 1.0 / (1.0 + e6)
        g = 0.002 * np.exp(-100.0 * (phi - 1.5)**2)
        return t1 * t2 - g

    def dV_ce(phi):
        th = np.tanh(2.0 * phi)
        dt1 = 1.0 - th * th
        t1 = 0.5 * (1.0 + th)
        e6 = np.exp(np.clip(6.0 * (phi - 2.6), -500.0, 500.0))
        t2 = 1.0 / (1.0 + e6)
        dt2 = -6.0 * e6 * t2 * t2
        dg = -0.002 * (-200.0 * (phi - 1.5)) * np.exp(-100.0 * (phi - 1.5)**2)
        return dt1 * t2 + t1 * dt2 - dg

    r_min = minimize_scalar(V_ce, bounds=(1.3, 1.7), method='bounded', options={'xatol': 1e-13})
    phi0_ce, Vinf_ce = r_min.x, r_min.fun
    r_bar = minimize_scalar(lambda p: -V_ce(p), bounds=(phi0_ce + 1e-4, 2.5), method='bounded', options={'xatol': 1e-13})
    phibar_ce, Vbar_ce = r_bar.x, -r_bar.fun
    phiturn_ce = brentq(lambda p: V_ce(p) - Vinf_ce, phibar_ce + 1e-4, 3.0, xtol=1e-13)
    assert np.min(V_ce(np.linspace(-10.0, 10.0, 20001))) >= 0.0
    assert V_ce(0.0) < Vinf_ce and dV_ce(0.0) > 0.0  # Explicitly violates H2!

    ps_ce = np.linspace(phi0_ce, phiturn_ce, 5000)
    T0_crit_ce = float(np.max(np.exp(lam_ns * (ps_ce - phi0_ce)) * np.sqrt(np.maximum(2.0 * (V_ce(ps_ce) - Vinf_ce), 0.0)) / lam_ns))

    pot_ce = {'V_and_dV': lambda p: (V_ce(p), dV_ce(p)), 'phi0': phi0_ce, 'phi_lo': -8.0, 'phi_hi': 8.0}
    rat_sol = brentq(lambda r: solve_bos_ode(pot_ce, r * T0_crit_ce, lam_ns, 0.0)['res'], 2.0, 3.5, xtol=1e-12)
    sol_ce = solve_bos_ode(pot_ce, rat_sol * T0_crit_ce, lam_ns, 0.0)
    israel_res_ce = sol_ce['dF_b'] - 0.5 * sol_ce['f_b'] * sol_ce['T4_b']
    assert 2.69 < rat_sol < 2.71 and abs(sol_ce['res']) < 1e-10 and abs(israel_res_ce) < 1e-10
    print("  [2A] Reviewer Counterexample to Unrepaired Theorem 1 (violates H2: V'(phi)>0, V(0)<V_inf):")
    print(f"       phi0={phi0_ce:.6f}, V_inf={Vinf_ce:.6f}, phi_bar={phibar_ce:.6f}, phi_turn={phiturn_ce:.6f}, V(0)={V_ce(0.0):.6f}")
    print(f"       T0_crit={T0_crit_ce:.6f}; exact BoS root at phi(0)=0 has T0/T0_crit = {rat_sol:.6f} (~2.70x),")
    print(f"       phi_b={sol_ce['phi_b']:.6f} (< phi0), f'(r_b)={sol_ce['dF_b']:.6f}, Israel_res={israel_res_ce:.1e}, scalar_res={sol_ce['res']:.1e}")

    # [2B] Verify (H1)-(H3) & Full 4-Region Beyond-Barrier Scan on LVS and KKLT
    print("  [2B] Repaired Theorem 1 (H1)-(H3) & Full 4-Region Starting-Point Scan (LVS & KKLT):")
    lvs_scan = make_lvs_potential(gs=0.1, W0=10.0, xi=0.5, a_s=2*np.pi/6, delta_V_frac=0.05, phi_hi_pad=6.0)
    kklt_scan = make_kklt_potential(gs=0.1, W0=1e-10, a=2*np.pi/6, gamma_inf=0.10, phi_hi_pad=5.0)
    for name, pot, T_flux in [
        ("LVS (delta=0.05)", lvs_scan, 1.0 / (4.0 * np.sqrt(np.pi) * lvs_scan['VE_min'])),
        ("KKLT (W0=1e-10) ", kklt_scan, np.sqrt(0.1) / (4.0 * np.sqrt(np.pi) * kklt_scan['VE_min'])),
    ]:
        phi0, phibar, phiturn = pot['phi0'], pot['phi_bar'], pot['phi_turn']
        Vinf = pot['V_min']
        ps_chk = np.linspace(pot['phi_lo'], pot['phi_hi'], 4000)
        Vs_c = np.array([pot['V_and_dV'](p)[0] for p in ps_chk])
        dVs_c = np.array([pot['V_and_dV'](p)[1] for p in ps_chk])
        assert np.all(Vs_c >= 0.0), f"{name} fails H1"
        assert np.all(dVs_c[ps_chk < phi0 - 1e-5] < 0.0), f"{name} fails H2"
        assert np.all(dVs_c[ps_chk > phibar + 1e-5] < 0.0), f"{name} fails H3"
        assert np.all(Vs_c[(ps_chk >= phi0) & (ps_chk <= phiturn)] >= Vinf * (1.0 - 1e-12))

        regions = [
            ("left (<phi0)", np.linspace(pot['phi_lo'] + 0.15, phi0 - 1e-4, 14)),
            ("basin (phi0,bar)", np.linspace(phi0 + 1e-4, phibar - 1e-4, 18)),
            ("beyond bar (bar,turn)", np.linspace(phibar + 1e-4, phiturn - 1e-4, 18)),
            ("beyond turn (>turn)", np.linspace(phiturn + 1e-4, pot['phi_hi'] - 0.15, 16)),
        ]
        max_res_all = {}
        for tlab, T_val in [("T_flux", T_flux), ("1.05*T0_crit", 1.05 * pot['T0_crit'])]:
            rmax = -np.inf
            for rname, pgrid in regions:
                for p in pgrid:
                    o = solve_bos_ode(pot, T_val, lam_ns, p)
                    if o is not None:
                        rmax = max(rmax, o['res'])
            assert rmax < 0.0, f"{name} {tlab} unexpectedly had non-negative residual {rmax}!"
            max_res_all[tlab] = rmax
        print(f"       {name}: H1,H2,H3=PASS; T_flux/T0_crit={T_flux/pot['T0_crit']:.3e}; "
              f"4-region max_res(T_flux)={max_res_all['T_flux']:.2e}, max_res(1.05*T0_crit)={max_res_all['1.05*T0_crit']:.2e} (<0)")

    # [2C] Sub-critical positive-tension BoS universal barrier floor (LVS & KKLT, scanning basin + beyond barrier)
    print("  [2C] Sub-Critical Positive-Tension BoS Barrier Floor & 4D EFT Validity (LVS & KKLT):")
    lvs_floors = []
    for df in [0.10, 0.03, 0.01, 0.003]:
        lvs = make_lvs_potential(gs=0.1, W0=10.0, xi=0.5, a_s=2*np.pi/6, delta_V_frac=df, phi_hi_pad=2.0)
        V_inf, V_bar = lvs['V_min'], lvs['V_bar']
        S_dS, S_bar = 24.0 * np.pi**2 / V_inf, 24.0 * np.pi**2 / V_bar
        T_ads = 2.0 * np.sqrt(abs(lvs['V_ads']) / 3.0)
        T_flux = 1.0 / (4.0 * np.sqrt(np.pi) * lvs['VE_min'])
        M_KK = 1.0 / (np.sqrt(4.0 * np.pi) * lvs['VE_min']**(2.0 / 3.0))
        assert T_flux > lvs['T0_crit']
        best_S, max_kap, best_rbMKK, best_RbMKK = np.inf, 0.0, 0.0, 0.0
        for kap in [0.10, 0.20, 0.25]:
            T0 = kap * T_ads
            for p_grid in [np.linspace(lvs['phi0'] + 1e-4, lvs['phi_bar'] - 1e-4, 28),
                           np.linspace(lvs['phi_bar'] + 1e-4, lvs['phi_turn'] - 1e-4, 14)]:
                pts = [(p, o['res']) for p in p_grid if (o := solve_bos_ode(lvs, T0, lam_ns, p)) is not None]
                for i in range(len(pts) - 1):
                    if pts[i][1] * pts[i + 1][1] <= 0:
                        p_sol = brentq(lambda p: solve_bos_ode(lvs, T0, lam_ns, p)['res'],
                                       pts[i][0], pts[i + 1][0], xtol=1e-9)
                        ex = solve_bos_ode(lvs, T0, lam_ns, p_sol)
                        max_kap = max(max_kap, kap)
                        if abs(ex['S_E']) < best_S:
                            best_S = abs(ex['S_E'])
                            best_rbMKK, best_RbMKK = ex['r_b'] * M_KK, ex['f_b'] * M_KK
        ratio_bar = best_S / S_bar
        lvs_floors.append(ratio_bar)
        assert best_rbMKK > 10.0 and best_RbMKK > 10.0
        print(f"       LVS  V_inf/|V_ads|={df:5.3f}: V_bar/V_inf={V_bar/V_inf:5.2f}, T_flux/T0_crit={T_flux/lvs['T0_crit']:4.1f}, "
              f"min|S|/S_dS(V_bar)={ratio_bar:.4f}, r_b*MKK={best_rbMKK:.1e}, R_b*MKK={best_RbMKK:.1e}")
    assert all(0.34 < r < 0.42 for r in lvs_floors)

    kklt_floors = []
    for ginf in [0.10, 0.03, 0.01]:
        kklt = make_kklt_potential(gs=0.1, W0=1e-10, a=2*np.pi/6, gamma_inf=ginf, phi_hi_pad=1.5)
        V_inf, V_bar = kklt['V_min'], kklt['V_bar']
        S_bar = 24.0 * np.pi**2 / V_bar
        T_ads = 2.0 * np.sqrt(abs(kklt['V_ads']) / 3.0)
        M_KK = 1.0 / (np.sqrt(4.0 * np.pi) * kklt['VE_min']**(2.0 / 3.0))
        best_S, best_pin, best_pb, best_RbMKK = np.inf, np.nan, np.nan, 0.0
        for kap in [0.25, 0.35]:
            T0 = kap * T_ads
            # Beyond-barrier oscillating trajectories in (phi_bar, phi_turn) give lowest-action KKLT BoS!
            p_grid = np.linspace(kklt['phi_bar'] + 1e-4, kklt['phi_turn'] - 1e-4, 24)
            pts = [(p, o['res']) for p in p_grid if (o := solve_bos_ode(kklt, T0, lam_ns, p)) is not None]
            for i in range(len(pts) - 1):
                if pts[i][1] * pts[i + 1][1] <= 0:
                    p_sol = brentq(lambda p: solve_bos_ode(kklt, T0, lam_ns, p)['res'],
                                   pts[i][0], pts[i + 1][0], xtol=1e-9)
                    ex = solve_bos_ode(kklt, T0, lam_ns, p_sol)
                    if abs(ex['S_E']) < best_S:
                        best_S = abs(ex['S_E'])
                        best_pin, best_pb, best_RbMKK = p_sol, ex['phi_b'], ex['f_b'] * M_KK
        ratio_bar = best_S / S_bar
        kklt_floors.append(ratio_bar)
        assert kklt['phi0'] < best_pb < kklt['phi_turn'] and best_RbMKK > 10.0
        print(f"       KKLT gamma_inf={ginf:4.2f}: V_bar/V_inf={V_bar/V_inf:5.2f}, min|S|/S_dS(V_bar)={ratio_bar:.4f}, "
              f"beyond-bar phi_in={best_pin:.3f}->phi_b={best_pb:.3f}, R_b*MKK={best_RbMKK:.1e}")
    assert all(0.34 < r < 0.42 for r in kklt_floors)

    # [2D] Negative-tension Boundary Proposal ODEs: exact vs thin-wall slab thickness
    print("  [2D] LVS Negative-Tension Boundary ODEs (Exact vs Thin-Wall Slab Thickness, V_inf/|V_ads|=0.05):")
    lvs5 = lvs_scan
    phi0, V_inf = lvs5['phi0'], lvs5['V_min']
    H_inf = np.sqrt(V_inf / 3.0)
    M_KK = 1.0 / (np.sqrt(4.0 * np.pi) * lvs5['VE_min']**(2.0 / 3.0))
    m32 = np.sqrt(0.1 / (8.0 * np.pi)) * 10.0 / lvs5['VE_min']
    T_ads = 2.0 * np.sqrt(abs(lvs5['V_ads']) / 3.0)
    T_ap3 = abs(lvs5['V_ads']) / M_KK
    T_kklp = (1.0 / (16.0 * np.pi)) * m32**2 * M_KK
    T_3dlp = (1.0 / (16.0 * np.pi)) * m32**3
    T_O5 = np.sqrt(0.1) / (4.0 * np.sqrt(np.pi) * lvs5['VE_min'])

    cases = [
        ("clean_3Dlp [SUB-KK]", T_3dlp, False),
        ("clean_KKlp [SUB-KK]", T_kklp, False),
        ("clean_ap3  [4D EFT]", T_ap3, True),
        ("clean_AdS(0.5)[EFT]", 0.5 * T_ads, True),
        ("clean_AdS(1.0)[EFT]", 1.0 * T_ads, True),
        ("bare_O5(k=1)  [EFT]", T_O5, True),
    ]
    dphis = np.concatenate([-np.geomspace(1e-1, 1e-14, 55), [0.0]])
    for label, T0_abs, expect_eft in cases:
        L_thin, _, tau0 = bdy_geometry(V_inf, T0_abs)
        S_thin = bdy_action(V_inf, T0_abs)
        pts = [(dp, o['res']) for dp in dphis if (o := solve_boundary_ode(lvs5, T0_abs, lam_ns, phi0 + dp)) is not None]
        found = False
        for i in range(len(pts) - 1):
            if pts[i][1] * pts[i + 1][1] <= 0:
                dp_sol = brentq(lambda dp: solve_boundary_ode(lvs5, T0_abs, lam_ns, phi0 + dp)['res'],
                                pts[i][0], pts[i + 1][0], xtol=1e-14)
                ex = solve_boundary_ode(lvs5, T0_abs, lam_ns, phi0 + dp_sol)
                L_ex_MKK = 2.0 * ex['r_b'] * M_KK
                R_ex_MKK = ex['f_b'] * M_KK
                ratio = abs(ex['S_E']) / S_thin
                assert 0.98 < ratio < 1.08
                if expect_eft:
                    assert L_ex_MKK >= 10.0 and R_ex_MKK >= 10.0
                else:
                    assert L_ex_MKK < 1e-2
                print(f"       {label}: |tau0|={tau0:8.2e}, 2r_b_thin*MKK={L_thin*M_KK:9.3e}, "
                      f"2r_b_ex*MKK={L_ex_MKK:9.3e}, R_b_ex*MKK={R_ex_MKK:8.2e}, |S_ex|/|S_thin|={ratio:.5f}")
                found = True
                break
        assert found, f"Boundary ODE root not found for {label}"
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
        val = (nc / nb) * (g2 - g1) / np.log(g2 / g1)
        prods.append(val)
        print(f"       gs in [{g1:.2f}, {g2:.2f}]: N_bulk={nb:6d}, N_clean={nc:3d}, "
              f"f_clean*(dg/d ln g)={val:.6f} (ratio to analytic={val/theory_const:.4f})")
    assert all(0.90 < p / theory_const < 1.08 for p in prods)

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
        print(f"       |W_hat| < {w:4.2f}: N_clean = {n:6d}, N_clean/w = {n/w:9.1f}")
    print(f"       Fitted cumulative exponent: {slope_clean:.4f} (analytic: 1.0000 vs bulk 2.0000)")
    assert 0.95 < slope_clean < 1.12
    print("  [PASS] Check 3 passed.\n")


# ==============================================================================
# CHECK 4: 4D EFT Slab-Thickness Audit, EFT-Valid Weighting (H_- & H_+ Branches),
#          Theorem 3 Verification, and COBE Benchmarks
# ==============================================================================
C_CY_UNIT = 8.0 * (np.pi**0.25)  # arXiv:2310.06021 Sec. 3.4 (B_CY) at 2*pi*eta = 1, theta = 0


def summarize_ensemble(title, Vinf_v, MKK_v, Ms_v, w_bulk, w_clean, bdy_tdict, bos_actions, alpha_min_theory):
    lV = np.log(Vinf_v)
    log10V = lV / np.log(10.0)
    S_dS = 24.0 * np.pi**2 / Vinf_v
    print(f"\n  --- {title}: N_ctrl={len(Vinf_v)}, log10(V_inf/M_P^4) in [{log10V.min():.2f}, {log10V.max():.2f}] ---")

    # Part A: 4D EFT Slab-Thickness & Radius Audit for ALL Boundary Channels
    print(f"    [4D EFT Audit: Boundary Proposal channels (T4 < 0)]")
    print(f"    {'Channel':14s} | {'2r_b*MKK [min, max]':21s} | {'max 2rb*Ms':10s} | {'L>=1':6s} | {'L>=3':6s} | {'L>=10':6s} | {'rb>=1':6s} | {'R_b*MKK>=1':10s} | {'Status':10s}")
    bdy_pass = {}
    S_fl1 = eft_floor_action(Vinf_v, MKK_v, 1.0)
    for ch, T4 in bdy_tdict.items():
        L_slab, R_b, _ = bdy_geometry(Vinf_v, T4)
        LM = L_slab * MKK_v
        LMs = L_slab * Ms_v
        RM = R_b * MKK_v
        p1 = 100.0 * np.mean(LM >= 1.0)
        p3 = 100.0 * np.mean(LM >= 3.0)
        p10 = 100.0 * np.mean(LM >= 10.0)
        pr1 = 100.0 * np.mean(0.5 * LM >= 1.0)
        pR1 = 100.0 * np.mean(RM >= 1.0)
        joint1 = (LM >= 1.0) & (RM >= 1.0)
        bdy_pass[ch] = joint1
        # Pointwise verification of Theorem 3 action floor on all vacua passing 2*r_b*M_KK >= 1
        if np.any(LM >= 1.0):
            Sb_ch = bdy_action(Vinf_v, T4)
            assert np.all(Sb_ch[LM >= 1.0] >= S_fl1[LM >= 1.0] * (1.0 - 1e-12)), f"Theorem 3 floor violated for {ch}!"
        status = "PASS" if np.all(joint1) else ("PARTIAL" if np.any(joint1) else "FAIL(subKK)")
        print(f"    {ch:14s} | [{LM.min():8.2e}, {LM.max():8.2e}] | {LMs.max():10.2e} | {p1:5.1f}% | {p3:5.1f}% | {p10:5.1f}% | {pr1:5.1f}% | {pR1:9.1f}% | {status}")

    # Assert 0% pass for ALL radiative loop & sequestered channels!
    for subkk_ch in ['clean_KKlp', 'clean_3Dlp', 'clean_seqS', 'clean_seqG']:
        if subkk_ch in bdy_pass:
            assert not np.any(bdy_pass[subkk_ch]), f"{subkk_ch} must fail 4D EFT cut!"
    # Assert 100% pass for clean_ap3, clean_AdS, bare_O5 (even at Lambda_EFT = 10)!
    for ok_ch in ['clean_ap3', 'clean_AdS(1.0)', 'clean_AdS(0.2)', 'bare_O5']:
        L_slab, R_b, _ = bdy_geometry(Vinf_v, bdy_tdict[ok_ch])
        assert np.all(L_slab * MKK_v >= 10.0) and np.all(R_b * MKK_v >= 10.0), f"{ok_ch} failed Lambda_EFT=10!"

    # Part B: EFT-Valid Linde-Vilenkin Scale Weighting (BOTH H_- and H_+ branches!)
    print(f"    [EFT-Controlled Channels ONLY (2r_b*MKK >= 1 & R_b*MKK >= 1; Theorem 3 floor alpha_min = {alpha_min_theory:.3f})]")
    print(f"    {'Channel (Branch)':24s} | {'gamma_T':8s} | {'-alpha_S':8s} | {'min|S|':9s} | {'max|S|':9s} | {'log10 V* (LV peak)'}")
    fine_bins = np.linspace(log10V.min(), log10V.max(), 80)
    slopes = {}

    rows = [
        ("NB_S4 (bulk)", S_dS, None, w_bulk, np.ones(len(Vinf_v), dtype=bool)),
        ("EFT_floor L=1 (H-)", eft_floor_action(Vinf_v, MKK_v, 1.0), None, w_clean, np.ones(len(Vinf_v), dtype=bool)),
        ("EFT_floor L=10 (H-)", eft_floor_action(Vinf_v, MKK_v, 10.0), None, w_clean, np.ones(len(Vinf_v), dtype=bool)),
        ("clean_ap3 (H-)", bdy_action(Vinf_v, bdy_tdict['clean_ap3']), bdy_tdict['clean_ap3'], w_clean, bdy_pass['clean_ap3']),
        ("clean_AdS(0.2) (H-)", bdy_action(Vinf_v, bdy_tdict['clean_AdS(0.2)']), bdy_tdict['clean_AdS(0.2)'], w_clean, bdy_pass['clean_AdS(0.2)']),
        ("clean_AdS(1.0) (H-)", bdy_action(Vinf_v, bdy_tdict['clean_AdS(1.0)']), bdy_tdict['clean_AdS(1.0)'], w_clean, bdy_pass['clean_AdS(1.0)']),
        ("bare_O5 (H-/H+_sup)", bdy_action(Vinf_v, bdy_tdict['bare_O5']), bdy_tdict['bare_O5'], w_clean, bdy_pass['bare_O5']),
    ]
    if np.any(bdy_pass['shrink_CY']):
        rows.append(("shrink_CY (bulk,R>=1)", bdy_action(Vinf_v, bdy_tdict['shrink_CY']), bdy_tdict['shrink_CY'], w_bulk, bdy_pass['shrink_CY']))
    for blab, bS, bT in bos_actions:
        rows.append((blab, bS, bT, w_clean, np.ones(len(Vinf_v), dtype=bool)))

    uv_edge = log10V.max()
    for rlab, S_ch, T_ch, w_ch, m_eft in rows:
        lVm = lV[m_eft]
        Sm = S_ch[m_eft]
        wm = w_ch[m_eft]
        log10Vm = log10V[m_eft]
        wn = wm / np.sum(wm)
        mV = np.sum(wn * lVm)
        varV = np.sum(wn * (lVm - mV)**2)
        lS = np.log(np.maximum(Sm, 1e-300))
        mS = np.sum(wn * lS)
        sl_S = float(np.sum(wn * (lVm - mV) * (lS - mS)) / varV)
        if T_ch is None:
            sl_T = np.nan
            sl_T_s = "    --  "
        else:
            lT = np.log(T_ch[m_eft])
            mT = np.sum(wn * lT)
            sl_T = float(np.sum(wn * (lVm - mV) * (lT - mT)) / varV)
            sl_T_s = f"{sl_T:+8.4f}"
        slopes[rlab] = (sl_T, sl_S)

        best_lw, best_v = -np.inf, np.nan
        for b1, b2 in zip(fine_bins[:-1], fine_bins[1:]):
            mb = (log10Vm >= b1) & (log10Vm < b2)
            if not np.any(mb):
                continue
            lw = logsumexp(np.log(wm[mb]) - Sm[mb])
            if lw > best_lw:
                best_lw, best_v = lw, 0.5 * (b1 + b2)
        # Every EFT-valid channel must have strictly negative d ln|S|/d ln V (high-scale UV preference!)
        uv_edge_m = log10Vm.max()
        assert sl_S < -0.45, f"EFT-valid channel {rlab} violated Theorem 3 high-scale preference: sl_S={sl_S}"
        assert best_v > uv_edge_m - 2.0, f"EFT-valid channel {rlab} did not peak at UV edge: {best_v} vs {uv_edge_m}"
        print(f"    {rlab:24s} | {sl_T_s} | {sl_S:+8.4f} | {Sm.min():9.2e} | {Sm.max():9.2e} | {best_v:8.2f}")

    # Availability scaling
    bins7 = np.linspace(log10V.min(), log10V.max(), 8)
    f_list = []
    for b1, b2 in zip(bins7[:-1], bins7[1:]):
        m = (log10V >= b1) & (log10V < b2)
        if np.sum(m) >= 5:
            f_list.append((0.5 * (b1 + b2), np.sum(w_clean[m]) / np.sum(w_bulk[m])))
    return slopes, f_list


def analyze_lvs_class(model='fibre', n_rank=6, xi=0.5, Lmax=500, n_gs=320, n_W0=260):
    a_s = 2.0 * np.pi / n_rank
    A_s = 1.0
    if model == 'fibre':
        alpha, gamma = 0.5, 1.0
        C1KK, C2KK, C12W = 0.15, 0.08, 1.0
        phi_star = 5.7
        plateau_fac = 1.0 - (4.0 / 3.0) * np.exp(-phi_star / np.sqrt(3.0))
        alpha_min_th = 0.70
    else:
        alpha, gamma = 1.0, 1.0
        alpha_min_th = 13.0 / 18.0

    gs_min, gs_max = 1.0 / Lmax, 0.25
    W0_min, W0_max = 1e-2, np.sqrt(Lmax)
    lgs_grid = np.linspace(np.log(gs_min), np.log(gs_max), n_gs)
    lW0_grid = np.linspace(np.log(W0_min), np.log(W0_max), n_W0)
    dlgs = lgs_grid[1] - lgs_grid[0]
    dlW0 = lW0_grid[1] - lW0_grid[0]
    LGS, LW0 = np.meshgrid(lgs_grid, lW0_grid, indexing='ij')
    GS, W0 = np.exp(LGS), np.exp(LW0)

    xi_hat = xi / (GS**1.5)
    tau_s = (xi_hat / (2.0 * alpha * gamma))**(2.0 / 3.0)
    ln_VE = np.log((3.0 * alpha * gamma * np.sqrt(tau_s)) / (4.0 * a_s * A_s)) + LW0 + a_s * tau_s
    ln_Vads = np.log((GS / (8.0 * np.pi)) * (3.0 * alpha * gamma * np.sqrt(tau_s)) / (2.0 * a_s)) + 2.0 * LW0 - 3.0 * ln_VE
    ln_MKK = -0.5 * np.log(4.0 * np.pi) - (2.0 / 3.0) * ln_VE
    ln_Ms = 0.25 * LGS - 0.5 * np.log(4.0 * np.pi) - 0.5 * ln_VE

    if model == 'fibre':
        R_lp = 2.0 * (GS**4) * (C1KK * C2KK / C12W)**2
        ln_tau1_min = (2.0 / 3.0) * (np.log(4.0 * (GS * C1KK)**2 / (4.0 * alpha * C12W)) + ln_VE)
        ln_t1_star = ln_VE - (ln_tau1_min + 2.0 * phi_star / np.sqrt(3.0))
        ln_Vinf = (np.log((3.0 / (8.0 * np.pi)) * ((alpha * C12W)**(4.0 / 3.0) / (C1KK**(2.0 / 3.0))) * plateau_fac)
                   + (1.0 / 3.0) * LGS + 2.0 * LW0 - (10.0 / 3.0) * ln_VE)
        ln_Hinf = 0.5 * (ln_Vinf - np.log(3.0))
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

    gs_v, W0_v = GS[mask], W0[mask]
    VE_v = np.exp(ln_VE[mask])
    Vads_v = np.exp(ln_Vads[mask])
    Vinf_v = np.exp(ln_Vinf[mask])
    MKK_v = np.exp(ln_MKK[mask])
    Ms_v = np.exp(ln_Ms[mask])
    m32_v = np.sqrt(gs_v / (8.0 * np.pi)) * W0_v / VE_v
    T_ads_v = 2.0 * np.sqrt(Vads_v / 3.0)

    Vbar_v = np.maximum(Vinf_v, 0.1078 * Vads_v + 0.37 * Vinf_v)
    S_bar_floor = 0.367 * (24.0 * np.pi**2 / Vbar_v)

    bdy_tdict = {
        'shrink_CY':      C_CY_UNIT / VE_v,
        'bare_O5':        np.sqrt(gs_v) / (4.0 * np.sqrt(np.pi) * VE_v),
        'clean_AdS(1.0)': T_ads_v,
        'clean_AdS(0.2)': 0.20 * T_ads_v,
        'clean_ap3':      Vads_v / MKK_v,
        'clean_KKlp':     (1.0 / (16.0 * np.pi)) * (m32_v**2) * MKK_v,
        'clean_3Dlp':     (1.0 / (16.0 * np.pi)) * (m32_v**3),
        'clean_seqS':     (1.0 / (16.0 * np.pi)) * (m32_v**4.5),
        'clean_seqG':     (1.0 / (16.0 * np.pi)) * (m32_v**6.0),
    }

    # Check 4D EFT validity of positive-tension BoS channels (Branch H_+_sub)
    rb_bos_ads, Rb_bos_ads, _ = bos_geometry(Vinf_v, 0.20 * T_ads_v)
    rb_bos_sm, Rb_bos_sm, _ = bos_geometry(Vinf_v, Vads_v / MKK_v)
    assert np.all(rb_bos_ads * MKK_v >= 10.0) and np.all(Rb_bos_ads * MKK_v >= 10.0)
    assert np.all(rb_bos_sm * MKK_v >= 10.0) and np.all(Rb_bos_sm * MKK_v >= 10.0)

    bos_actions = [
        ("clean_BoS_AdS (H+_sub)", np.maximum(bos_action(Vinf_v, 0.20 * T_ads_v), S_bar_floor), 0.20 * T_ads_v),
        ("clean_BoS_sm  (H+_sub)", bos_action(Vinf_v, Vads_v / MKK_v), Vads_v / MKK_v),
    ]

    w_bulk = gs_v * (W0_v**2) * dlgs * dlW0
    w_clean = W0_v * dlgs * dlW0
    slopes, f_list = summarize_ensemble(
        f"{model.upper()} (n={n_rank}, xi={xi}, Lmax={Lmax})",
        Vinf_v, MKK_v, Ms_v, w_bulk, w_clean, bdy_tdict, bos_actions, alpha_min_th
    )
    f_boost = f_list[0][1] / f_list[-1][1]
    print(f"    Availability enhancement low-V vs high-V: f_clean({f_list[0][0]:.1f})/f_clean({f_list[-1][0]:.1f}) = {f_boost:.2f}x")
    return slopes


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
    M_s = GS**0.25 / np.sqrt(4.0 * np.pi * VE)
    mask = (a * TAU >= 5.0) & (H_inf < 0.1 * M_KK)

    gs_v, W0_v, VE_v = GS[mask], W0[mask], VE[mask]
    Vads_v, Vinf_v, MKK_v, Ms_v = V_ads_abs[mask], V_inf[mask], M_KK[mask], M_s[mask]
    m32_v = np.sqrt(gs_v / (8.0 * np.pi)) * W0_v / VE_v
    T_ads_v = 2.0 * np.sqrt(Vads_v / 3.0)

    # KKLT barrier height V_bar ~ 0.807 * |V_ads| (from Check 2C), universal floor c_bar ~ 0.360
    Vbar_v = 0.807 * Vads_v
    S_bar_floor_k = 0.360 * (24.0 * np.pi**2 / Vbar_v)

    bdy_tdict = {
        'shrink_CY':      C_CY_UNIT / VE_v,
        'bare_O5':        np.sqrt(gs_v) / (4.0 * np.sqrt(np.pi) * VE_v),
        'clean_AdS(1.0)': T_ads_v,
        'clean_AdS(0.2)': 0.20 * T_ads_v,
        'clean_ap3':      Vads_v / MKK_v,
        'clean_KKlp':     (1.0 / (16.0 * np.pi)) * (m32_v**2) * MKK_v,
        'clean_3Dlp':     (1.0 / (16.0 * np.pi)) * (m32_v**3),
    }
    # Check 4D EFT validity of KKLT BoS channels
    rb_bos_k, Rb_bos_k, _ = bos_geometry(Vinf_v, 0.35 * T_ads_v)
    assert np.all(rb_bos_k * MKK_v >= 10.0) and np.all(Rb_bos_k * MKK_v >= 10.0)

    bos_actions = [
        ("clean_BoS_AdS (H+_sub)", np.maximum(bos_action(Vinf_v, 0.35 * T_ads_v), S_bar_floor_k), 0.35 * T_ads_v),
        ("clean_BoS_sm  (H+_sub)", bos_action(Vinf_v, Vads_v / MKK_v), Vads_v / MKK_v),
    ]

    w_bulk = gs_v * (W0_v**2) * dlgs * dlW0
    w_clean = W0_v * dlgs * dlW0
    slopes, f_list = summarize_ensemble(
        f"KKLT (n={n_rank}, gamma_inf={gamma_inf}, Lmax={Lmax})",
        Vinf_v, MKK_v, Ms_v, w_bulk, w_clean, bdy_tdict, bos_actions, 0.50
    )
    slope_f = float(np.polyfit([x[0] for x in f_list], np.log10([x[1] for x in f_list]), 1)[0])
    print(f"    KKLT availability scaling: f_clean(V_inf) ~ V_inf^({slope_f:+.4f}) (analytic: -0.5000)")
    assert -0.52 < slope_f < -0.43
    return slopes


def check_4_landscape_sampling():
    print("=" * 78)
    print("CHECK 4: 4D EFT Slab-Thickness Cut, Both Tension Signs (H- & H+) & Benchmarks")
    print("=" * 78)
    sl_f = analyze_lvs_class('fibre', n_rank=6, xi=0.5, Lmax=500)
    sl_k = analyze_lvs_class('kmi', n_rank=6, xi=0.5, Lmax=500)
    sl_kk = analyze_kklt_class(n_rank=6, Lmax=500, gamma_inf=0.1)

    # Assert exact analytical correlation law alpha_eff = 3/2 - gamma_T for EFT-valid small-|tau| clean_ap3
    for name, sl in [('Fibre', sl_f), ('KMI', sl_k), ('KKLT', sl_kk)]:
        gT, neg_aS = sl['clean_ap3 (H-)']
        assert abs(neg_aS - (gT - 1.5)) < 0.01, f"{name} clean_ap3: {neg_aS} vs {gT - 1.5}"

    # Audit of PREVIOUS benchmarks (reproducing reviewer's exact slab-thickness numbers)
    print("\n  --- Audit of Previous Benchmarks (Reproducing Reviewer Point 1 Exact Numbers) ---")
    V_fib_prev = 24.0 * np.pi**2 * 2.1e-9 * (0.005 / 16.0)
    V_kmi_prev = 24.0 * np.pi**2 * 2.1e-9 * 1e-13
    for label, VE_b, gs_b, W0_b, V_b in [
        ("Prev Fibre (VE=2.5e3, gs=0.15, W0=15)", 2.5e3, 0.15, 15.0, V_fib_prev),
        ("Prev KMI   (VE=1.0e6, gs=0.06, W0=10)", 1.0e6, 0.06, 10.0, V_kmi_prev),
    ]:
        M_KK = 1.0 / (np.sqrt(4.0 * np.pi) * VE_b**(2.0 / 3.0))
        m32 = np.sqrt(gs_b / (8.0 * np.pi)) * W0_b / VE_b
        L_kklp, _, _ = bdy_geometry(V_b, (1.0 / (16.0 * np.pi)) * m32**2 * M_KK)
        L_3dlp, _, _ = bdy_geometry(V_b, (1.0 / (16.0 * np.pi)) * m32**3)
        L_seqS, _, _ = bdy_geometry(V_b, (1.0 / (16.0 * np.pi)) * m32**4.5)
        assert L_kklp * M_KK < 1e-3 and L_3dlp * M_KK < 1e-4 and L_seqS * M_KK < 1e-9
        print(f"    {label}: 1/M_KK={1/M_KK:7.1f} M_P^-1 | 2r_b(KKlp)={L_kklp:.3f} (xMKK={L_kklp*M_KK:.2e}), "
              f"2r_b(3Dlp)={L_3dlp:.4f} (xMKK={L_3dlp*M_KK:.2e}), 2r_b(seqS)={L_seqS:.2e} -> ALL FAIL 4D EFT")

    # Self-consistent COBE-normalized benchmarks satisfying ALL control cuts (including V_inf < 0.20*|V_ads|)
    print("\n  --- Self-Consistent COBE-Normalized Benchmarks (4D EFT-Valid Channels ONLY) ---")
    # Fibre COBE: n=10 (a_s=pi/5 as in 0808.0691 SV1), xi=0.75, alpha=0.2, gamma=2.0, gs=0.15, W0=50
    a_f, alpha_f, gamma_f, xi_f, gs_f, W0_f = 2*np.pi/10, 0.2, 2.0, 0.75, 0.15, 50.0
    ts_f = (xi_f / (gs_f**1.5 * 2.0 * alpha_f * gamma_f))**(2.0 / 3.0)
    VE_f = (3.0 * alpha_f * gamma_f * np.sqrt(ts_f) * W0_f) / (4.0 * a_f) * np.exp(a_f * ts_f)
    Vads_f = (gs_f / (8.0 * np.pi)) * (3.0 * alpha_f * gamma_f * W0_f**2 * np.sqrt(ts_f)) / (2.0 * a_f * VE_f**3)
    pf_f = 1.0 - (4.0 / 3.0) * np.exp(-5.7 / np.sqrt(3.0))
    Vinf_f = (3.0 / (8.0 * np.pi)) * ((alpha_f * 1.0)**(4.0 / 3.0) / (0.15**(2.0 / 3.0))) * pf_f * gs_f**(1.0 / 3.0) * W0_f**2 / VE_f**(10.0 / 3.0)
    assert Vinf_f < 0.20 * Vads_f

    # KMI COBE: n=6, xi=0.5, alpha=1.0, gamma=1.0, gs=0.04, W0=20
    a_k, alpha_k, gamma_k, xi_k, gs_k, W0_k = 2*np.pi/6, 1.0, 1.0, 0.5, 0.04, 20.0
    ts_k = (xi_k / (gs_k**1.5 * 2.0 * alpha_k * gamma_k))**(2.0 / 3.0)
    VE_k = (3.0 * alpha_k * gamma_k * np.sqrt(ts_k) * W0_k) / (4.0 * a_k) * np.exp(a_k * ts_k)
    Vads_k = (gs_k / (8.0 * np.pi)) * (3.0 * alpha_k * gamma_k * W0_k**2 * np.sqrt(ts_k)) / (2.0 * a_k * VE_k**3)
    Vinf_k = (1.0 / (12.0 * np.log(VE_k))) * (3.0 * xi_k * W0_k**2) / (32.0 * np.pi * np.sqrt(gs_k) * VE_k**3)
    assert Vinf_k < 0.20 * Vads_k

    h21 = 100
    dN_avail = (h21 + 1) * np.log(2.0 * np.pi * np.e * 500.0 / (2.0 * (h21 + 1)))
    for label, VE_b, gs_b, Vads_b, Vinf_b in [
        ("Fibre COBE (VE=3.33e3, gs=0.15, W0=50)", VE_f, gs_f, Vads_f, Vinf_f),
        ("KMI COBE   (VE=1.47e6, gs=0.04, W0=20)", VE_k, gs_k, Vads_k, Vinf_k),
    ]:
        M_KK = 1.0 / (np.sqrt(4.0 * np.pi) * VE_b**(2.0 / 3.0))
        S_dS = 24.0 * np.pi**2 / Vinf_b
        V_bar = 0.1078 * Vads_b + 0.37 * Vinf_b
        T_ap3 = Vads_b / M_KK
        T_ads = 2.0 * np.sqrt(Vads_b / 3.0)
        T_O5 = np.sqrt(gs_b) / (4.0 * np.sqrt(np.pi) * VE_b)
        L_ap3, R_ap3, _ = bdy_geometry(Vinf_b, T_ap3)
        S_floor1 = eft_floor_action(Vinf_b, M_KK, 1.0)
        S_ap3 = bdy_action(Vinf_b, T_ap3)
        S_ads1 = bdy_action(Vinf_b, T_ads)
        S_bos = max(bos_action(Vinf_b, 0.20 * T_ads), 0.367 * (24.0 * np.pi**2 / V_bar))
        S_O5 = bdy_action(Vinf_b, T_O5)
        assert L_ap3 * M_KK >= 10.0 and R_ap3 * M_KK >= 10.0
        assert (S_dS - S_ap3) > 1e6 * dN_avail and (S_dS - S_bos) > 1e6 * dN_avail
        print(f"    {label}: V_inf={Vinf_b:.2e}, V_inf/|V_ads|={Vinf_b/Vads_b:.3f}, 1/M_KK={1/M_KK:.0f}")
        print(f"      S_dS={S_dS:.2e}, |S_floor(L=1)|={S_floor1:.2e}, |S_ap3(H-)|={S_ap3:.2e} (2r_b*MKK={L_ap3*M_KK:.1f}),")
        print(f"      |S_AdS(H-)|={S_ads1:.2e}, |S_BoS(H+_sub)|={S_bos:.2e}, |S_bareO5|={S_O5:.2e} (ln(1/f)={dN_avail:.0f})")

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
