#!/usr/bin/env python3
"""
Verification script for PC-000029:
Localized scalar collapse and a boundary-reaching singularity in AdS_4.

Uses Python standard library, numpy, and scipy ONLY (no network).
Tested with Python 3.12.16, NumPy 2.2.6, SciPy 1.15.3 (and designed to be
solver- and platform-independent across Python/NumPy/SciPy versions).

Verifies:
  1. Exact PET criticality alpha_c of the Hertog-Horowitz-Maeda (HHM) double-well
     potential V(phi) = -3 + 50*phi^2 - 81*phi^3 + alpha*phi^6 via:
       - Cancellation-free bidirectional fake-superpotential matching at phi_m = 0.45
         cross-checked across DOP853, RK45, and LSODA and multiple Taylor radii eps;
       - Verified single-sided bracket [alpha_c - 1e-8, alpha_c + 1e-8];
       - Exact algebraic BPS first-integral identity against HHM/Garfinkle's
         3rd-order variational ODE (gr-qc/0307102 Eq. 8, gr-qc/0403078 Eq. 13);
       - Independent singularity-free 3-variable HHM variational ODE shooting
         (eliminating the removable 0/0 pole of the 3rd-order form), cross-checked
         across DOP853, RK45, Radau, and LSODA at alpha = 45.9270 (undershoot,
         PET holds) and alpha = 45.9280 (overshoot, PET fails), plus direct
         variational root-finding of alpha_c.
  2. Theorem 1 constructive PET failure (explicit smooth compactly supported
     regular negative-mass initial data whenever P_+ folds) for alpha > alpha_c
     (including HHM's published alpha = 45.928 and alpha = 46.0) and for the 1D
     saxion slice of the Engelhardt-Nally (arXiv:2611.21722) 2-instanton KKLT
     toy model at Z = 2e-7 (nontachyonic false vacuum).
  3. Corollary 1.1 flat-core mass obstruction M / R_c^3 -> (2/3) e^{-H_inf} (P_+'(phi_c))^2
     and universal bounded-core constant c(delta) at criticality alpha_c and at
     the strictly subcritical safety point alpha_c - 1e-6 (refuting gr-qc/0405050 p. 4).
  4. Convergence-tested 1+1D spherical Einstein-scalar-AdS_4 nonlinear PDE evolutions
     (2nd-order IMEX iterated Crank-Nicolson in compactified polar-radial coords):
       4A. 4-level convergence study (N = 128, 256, 512, 1024) for a non-time-symmetric
           outward-boosted bubble at alpha = alpha_c (mass, momentum constraint, field,
           and calibration monotonicity dC/dx >= 0 using the exact Theorem 1 C^1 weak
           fake superpotential P(phi)).
       4B. Phase transition scan across alpha_c, huge flat-core collapse (r_AH < r_SAdS),
           and outward-boosted bubble contrast (alpha_c vs alpha = 47.5).
       4C. 3-level convergence study (N = 256, 512, 1024) of the PET-violating
           expanding AdS crunch at alpha = 48.0.
"""

import platform
import sys
import time
import numpy as np
import scipy
from scipy.integrate import solve_ivp, cumulative_trapezoid, trapezoid
from scipy.optimize import brentq


# ==============================================================================
# HHM Double-Well Potential: V(phi) = -3 + 50*phi^2 - 81*phi^3 + alpha*phi^6
# ==============================================================================
BETA_EXACT = (np.sqrt(409.0) - 3.0) / 2.0
# Exact critical-branch Taylor coefficients at phi = 0:
# P_+(phi) = 1 + D2*phi^2 + D3*phi^3 + D4*phi^4 + D5*phi^5 + O(phi^6)
_D2 = -BETA_EXACT / 4.0
_D3 = -81.0 / (24.0 * _D2 - 6.0)
_D4 = (3.0 * _D2**2 - 18.0 * _D3**2) / (32.0 * _D2 - 6.0)
_D5 = (6.0 * _D2 * _D3 - 48.0 * _D3 * _D4) / (40.0 * _D2 - 6.0)


def V_hhm(phi, alpha):
    return -3.0 + 50.0 * phi**2 - 81.0 * phi**3 + alpha * phi**6


def dV_hhm(phi, alpha):
    return 100.0 * phi - 243.0 * phi**2 + 6.0 * alpha * phi**5


def d2V_hhm(phi, alpha):
    return 100.0 - 486.0 * phi + 30.0 * alpha * phi**4


def find_phi1(alpha):
    return brentq(lambda p: dV_hhm(p, alpha), 0.55, 0.95, xtol=1e-15)


def U_phi1_minus_z(z, phi1, alpha):
    """Exact cancellation-free polynomial for V(phi1 - z) - V(phi1)."""
    V2 = 100.0 - 486.0 * phi1 + 30.0 * alpha * phi1**4
    V3 = -486.0 + 120.0 * alpha * phi1**3
    V4 = 360.0 * alpha * phi1**2
    V5 = 720.0 * alpha * phi1
    V6 = 720.0 * alpha
    return z**2 * (
        0.5 * V2
        - (V3 / 6.0) * z
        + (V4 / 24.0) * z**2
        - (V5 / 120.0) * z**3
        + (V6 / 720.0) * z**4
    )


def U_phi1_plus_z(z, phi1, alpha):
    """Exact cancellation-free polynomial for V(phi1 + z) - V(phi1)."""
    return U_phi1_minus_z(-z, phi1, alpha)


def dV_nl_phi1_plus_u(u, phi1, alpha):
    """Exact cancellation-free polynomial for V'(phi1 + u) - V''(phi1) * u."""
    V3 = -486.0 + 120.0 * alpha * phi1**3
    V4 = 360.0 * alpha * phi1**2
    V5 = 720.0 * alpha * phi1
    V6 = 720.0 * alpha
    return u**2 * (0.5 * V3 + (V4 / 6.0) * u + (V5 / 24.0) * u**2 + (V6 / 120.0) * u**3)


def _phi1_taylor_coeffs(alpha, phi1=None):
    if phi1 is None:
        phi1 = find_phi1(alpha)
    V1 = -V_hhm(phi1, alpha) / 3.0
    invL = np.sqrt(V1)
    m2 = d2V_hhm(phi1, alpha)
    Dp = 1.5 + np.sqrt(2.25 + m2 / V1)
    V3 = -486.0 + 120.0 * alpha * phi1**3
    V4 = 360.0 * alpha * phi1**2
    c2 = Dp * invL / 4.0
    c3 = (-V3 / 6.0) / (24.0 * c2 - 6.0 * invL)
    c4 = (V4 / 24.0 + 3.0 * c2**2 - 18.0 * c3**2) / (32.0 * c2 - 6.0 * invL)
    return phi1, V1, invL, Dp, c2, c3, c4


def r_SAdS(M, L):
    if M <= 0.0:
        return 0.0
    hi = max(M, (M * L**2) ** (1.0 / 3.0)) + 1.0
    return brentq(lambda r: r + r**3 / L**2 - M, 0.0, hi, xtol=1e-14)


def integrate_Pplus_hhm(alpha, phi_stop=0.0, eps=1e-5, method="DOP853", rtol=1e-13, atol=1e-15):
    """
    Cancellation-free leftward integration of w(z) = P_+(phi1 - z) - 1/L
    from phi = phi1 - eps down to phi = phi_stop (default 0.0).
    Returns (ok, phi_end, P_end, phi1, V1, Dp, sol_w, invL, c2, c3, c4).
    """
    phi1, V1, invL, Dp, c2, c3, c4 = _phi1_taylor_coeffs(alpha)
    w0 = c2 * eps**2 + c3 * eps**3 + c4 * eps**4
    z_end = phi1 - phi_stop

    def rhs(z, y):
        w = y[0]
        arg = 0.5 * (U_phi1_minus_z(z, phi1, alpha) + 6.0 * invL * w + 3.0 * w**2)
        return [np.sqrt(max(arg, 0.0))]

    def fold_event(z, y):
        w = y[0]
        return U_phi1_minus_z(z, phi1, alpha) + 6.0 * invL * w + 3.0 * w**2

    fold_event.terminal = True
    fold_event.direction = -1

    sol = solve_ivp(
        rhs, [eps, z_end], [w0], method=method,
        rtol=rtol, atol=atol, events=fold_event, dense_output=True
    )
    if len(sol.t_events[0]) > 0:
        z_fold = sol.t_events[0][0]
        P_fold = invL + sol.y_events[0][0][0]
        return False, phi1 - z_fold, P_fold, phi1, V1, Dp, sol, invL, c2, c3, c4
    P_end = invL + sol.y[0, -1]
    return True, phi_stop, P_end, phi1, V1, Dp, sol, invL, c2, c3, c4


def match_critical_alpha_hhm(alpha, phi_m=0.45, eps=1e-5, method="DOP853", rtol=1e-13, atol=1e-15):
    """
    Smooth, cancellation-free bidirectional matching residual P_R(phi_m) - P_L(phi_m):
      - P_R integrates w(z) = P_+(phi1 - z) - 1/L leftward from phi1 to phi_m;
      - P_L integrates u(phi) = P_+(phi) - 1 rightward from phi = 0 to phi_m.
    Both integrations stay strictly in the smooth region V + 3P^2 > 0 with zero
    catastrophic cancellation and zero sqrt(0) endpoint singularity.
    """
    phi1, V1, invL, Dp, c2, c3, c4 = _phi1_taylor_coeffs(alpha)
    w0 = c2 * eps**2 + c3 * eps**3 + c4 * eps**4

    def rhs_w(z, y):
        w = y[0]
        arg = 0.5 * (U_phi1_minus_z(z, phi1, alpha) + 6.0 * invL * w + 3.0 * w**2)
        return [np.sqrt(max(arg, 0.0))]

    solR = solve_ivp(rhs_w, [eps, phi1 - phi_m], [w0], method=method, rtol=rtol, atol=atol)
    assert solR.success, f"solR failed: {solR.message}"
    P_R = invL + solR.y[0, -1]

    u0 = _D2 * eps**2 + _D3 * eps**3 + _D4 * eps**4 + _D5 * eps**5

    def rhs_u(phi, y):
        u = y[0]
        arg = 0.5 * (50.0 * phi**2 - 81.0 * phi**3 + alpha * phi**6 + 6.0 * u + 3.0 * u**2)
        return [-np.sqrt(max(arg, 0.0))]

    solL = solve_ivp(rhs_u, [eps, phi_m], [u0], method=method, rtol=rtol, atol=atol)
    assert solL.success, f"solL failed: {solL.message}"
    P_L = 1.0 + solL.y[0, -1]
    return P_R - P_L


def find_alpha_c_hhm(eps=1e-5, method="DOP853", rtol=1e-13, atol=1e-15):
    return brentq(
        lambda a: match_critical_alpha_hhm(a, eps=eps, method=method, rtol=rtol, atol=atol),
        45.92, 45.935, xtol=1e-15
    )


def build_global_weak_P_hhm(alpha_c, phi_m=0.45, eps=1e-5, strict_critical=False):
    """
    Build the exact Theorem 1 global C^1 weak fake superpotential P(phi) at
    criticality alpha = alpha_c:
      - phi <= 0:            P(phi) = 1  (constant weak extension, E = V + 3 >= 0)
      - 0 <= phi <= phi_m:   rightward cancellation-free u(phi) = P(phi) - 1
      - phi_m <= phi <= phi1: leftward cancellation-free w(z) = P(phi1 - z) - 1/L
      - phi >= phi1:         rightward cancellation-free w_R(z) = P(phi1 + z) - 1/L
    """
    phi1, V1, invL, Dp, c2, c3, c4 = _phi1_taylor_coeffs(alpha_c)

    def rhs_u(phi, y):
        u = y[0]
        arg = 0.5 * (50.0 * phi**2 - 81.0 * phi**3 + alpha_c * phi**6 + 6.0 * u + 3.0 * u**2)
        return [-np.sqrt(max(arg, 0.0))]

    def rhs_wL(z, y):
        w = y[0]
        arg = 0.5 * (U_phi1_minus_z(z, phi1, alpha_c) + 6.0 * invL * w + 3.0 * w**2)
        return [np.sqrt(max(arg, 0.0))]

    def rhs_wR(z, y):
        w = y[0]
        arg = 0.5 * (U_phi1_plus_z(z, phi1, alpha_c) + 6.0 * invL * w + 3.0 * w**2)
        return [np.sqrt(max(arg, 0.0))]

    u0 = _D2 * eps**2 + _D3 * eps**3 + _D4 * eps**4 + _D5 * eps**5
    solL = solve_ivp(rhs_u, [eps, phi_m], [u0], method="DOP853", rtol=1e-13, atol=1e-15, dense_output=True)
    w0L = c2 * eps**2 + c3 * eps**3 + c4 * eps**4
    solR_in = solve_ivp(rhs_wL, [eps, phi1 - phi_m], [w0L], method="DOP853", rtol=1e-13, atol=1e-15, dense_output=True)
    w0R = c2 * eps**2 - c3 * eps**3 + c4 * eps**4
    solR_out = solve_ivp(rhs_wR, [eps, 1.0], [w0R], method="DOP853", rtol=1e-13, atol=1e-15, dense_output=True)

    match_err = abs((invL + solR_in.y[0, -1]) - (1.0 + solL.y[0, -1]))
    if strict_critical:
        assert match_err < 1e-11, f"Bidirectional matching error too large: {match_err:.3e}"
    elif match_err >= 1e-11:
        # Strictly subcritical alpha < alpha_c: P_+(0) > 1 strictly, so single-sided
        # leftward integration yields a globally C^2 superpotential with no phi = 0 branch point.
        ok_sub, _, P0_sub, _, _, _, sol_sub, _, _, _, _ = integrate_Pplus_hhm(alpha_c, phi_stop=0.0, eps=eps)
        assert ok_sub and P0_sub > 1.0, (
            f"alpha={alpha_c} neither matches criticality (match_err={match_err:.3e}) "
            f"nor admits a global subcritical P_+ (PET fails)"
        )

        def rhs_neg(s, y):
            P = y[0]
            return [np.sqrt(max(0.5 * (V_hhm(-s, alpha_c) + 3.0 * P**2), 0.0))]

        sol_neg = solve_ivp(rhs_neg, [0.0, 1.0], [P0_sub], method="DOP853", rtol=1e-13, atol=1e-15, dense_output=True)

        def P_eval_sub(phi_arr):
            scalar_in = np.ndim(phi_arr) == 0
            phi_arr = np.atleast_1d(np.asarray(phi_arr, dtype=float))
            out = np.empty_like(phi_arr)
            z = phi1 - phi_arr
            m_neg = phi_arr < 0.0
            m_in = (phi_arr >= 0.0) & (z > eps)
            m_1 = np.abs(z) <= eps
            m_R_out = z < -eps
            if np.any(m_neg):
                out[m_neg] = sol_neg.sol(-phi_arr[m_neg])[0]
            if np.any(m_in):
                out[m_in] = invL + sol_sub.sol(z[m_in])[0]
            if np.any(m_1):
                zm = z[m_1]
                out[m_1] = invL + c2 * zm**2 + c3 * zm**3 + c4 * zm**4
            if np.any(m_R_out):
                out[m_R_out] = invL + solR_out.sol(-z[m_R_out])[0]
            return float(out[0]) if scalar_in else out

        return P_eval_sub, match_err

    def P_eval(phi_arr):
        scalar_in = np.ndim(phi_arr) == 0
        phi_arr = np.atleast_1d(np.asarray(phi_arr, dtype=float))
        out = np.empty_like(phi_arr)
        z = phi1 - phi_arr

        m_neg = phi_arr <= 0.0
        m_0 = (phi_arr > 0.0) & (phi_arr <= eps)
        m_L = (phi_arr > eps) & (phi_arr <= phi_m)
        m_R_in = (phi_arr > phi_m) & (z > eps)
        m_1 = np.abs(z) <= eps
        m_R_out = z < -eps

        out[m_neg] = 1.0
        if np.any(m_0):
            p = phi_arr[m_0]
            out[m_0] = 1.0 + _D2 * p**2 + _D3 * p**3 + _D4 * p**4 + _D5 * p**5
        if np.any(m_L):
            out[m_L] = 1.0 + solL.sol(phi_arr[m_L])[0]
        if np.any(m_R_in):
            out[m_R_in] = invL + solR_in.sol(z[m_R_in])[0]
        if np.any(m_1):
            zm = z[m_1]
            out[m_1] = invL + c2 * zm**2 + c3 * zm**3 + c4 * zm**4
        if np.any(m_R_out):
            out[m_R_out] = invL + solR_out.sol(-z[m_R_out])[0]

        return float(out[0]) if scalar_in else out

    return P_eval, match_err


# ==============================================================================
# Singularity-Free 3-Variable HHM Variational ODE
# ==============================================================================
def shoot_hhm_variational(alpha, method="DOP853", rtol=1e-12, atol=1e-13, p0=1e-5):
    """
    Integrate the exact singularity-free 3-variable HHM variational ODE
    (algebraically identical to gr-qc/0307102 Eq. 8 and gr-qc/0403078 Eq. 13,
    without the removable 0/0 pole at V*dp + V' = 0):
        dphi/dx = p,
        dp/dx   = -(V'(phi) + V(phi)*p) / rho_V,
        drho_V/dx = V(phi) - (3 + 0.5*p^2) * rho_V,
    where rho_V(x) = exp(-H - 3x) * S(x) stays strictly negative (in [-1, -0.3]).

    Terminates cleanly on whichever event occurs first:
      - OVERSHOOT  (alpha > alpha_c, PET fails): phi crosses phi_1 with dp > 0, rho_V + V_1 < 0;
      - UNDERSHOOT (alpha < alpha_c, PET holds): dp crosses 0 at phi_max < phi_1, rho_V + V_1 > 0.
    """
    phi1 = find_phi1(alpha)
    V1 = -V_hhm(phi1, alpha) / 3.0
    c2_v = -81.0 / (BETA_EXACT + 1.0)
    r2 = (50.0 + 0.5 * BETA_EXACT**2) / (2.0 * BETA_EXACT + 3.0)
    r3 = (-81.0 + BETA_EXACT * c2_v) / (3.0 * BETA_EXACT + 3.0)

    dp0 = BETA_EXACT * p0 + c2_v * p0**2
    rhoV0 = -1.0 + r2 * p0**2 + r3 * p0**3

    def rhs(x, Y):
        phi, dp, rhoV = Y
        V = V_hhm(phi, alpha)
        Vp = dV_hhm(phi, alpha)
        return [dp, -(Vp + V * dp) / rhoV, V - (3.0 + 0.5 * dp**2) * rhoV]

    def hit_phi1(x, Y):
        return Y[0] - phi1

    hit_phi1.terminal = True
    hit_phi1.direction = 1

    def turn_back(x, Y):
        return Y[1]

    turn_back.terminal = True
    turn_back.direction = -1

    sol = solve_ivp(
        rhs, [0.0, 20.0], [p0, dp0, rhoV0],
        method=method, rtol=rtol, atol=atol, events=[hit_phi1, turn_back]
    )
    assert sol.status == 1, f"HHM variational ODE failed at alpha={alpha} ({method}): {sol.message}"
    if len(sol.t_events[0]) > 0:
        phi_e, dp_e, rhoV_e = sol.y_events[0][0]
        return "OVERSHOOT", phi_e, dp_e, rhoV_e + V1, phi1
    assert len(sol.t_events[1]) > 0
    phi_e, dp_e, rhoV_e = sol.y_events[1][0]
    return "UNDERSHOOT", phi_e, dp_e, rhoV_e + V1, phi1


# ==============================================================================
# CHECK 1: Exact HHM Criticality & BPS First-Integral Verification
# ==============================================================================
def check_1_hhm_criticality():
    print("=" * 78)
    print("CHECK 1: Exact HHM Criticality & BPS First Integral of Variational ODE")
    print("=" * 78)

    # 1A: Bidirectional cancellation-free matching across eps and ODE solvers
    alpha_eps = []
    for eps in [1e-4, 1e-5, 1e-6]:
        ac = find_alpha_c_hhm(eps=eps, method="DOP853", rtol=1e-13, atol=1e-15)
        alpha_eps.append(ac)
        print(f"  Bidirectional DOP853 (eps={eps:.0e}): alpha_c = {ac:.14f}")
    assert max(alpha_eps) - min(alpha_eps) < 1e-11, "alpha_c failed eps-convergence!"

    ac_rk45 = find_alpha_c_hhm(eps=1e-5, method="RK45", rtol=1e-12, atol=1e-14)
    ac_lsoda = find_alpha_c_hhm(eps=1e-5, method="LSODA", rtol=1e-12, atol=1e-14)
    print(f"  Cross-solver check: RK45 = {ac_rk45:.14f}, LSODA = {ac_lsoda:.14f}")
    alpha_c = alpha_eps[1]  # eps = 1e-5, DOP853
    assert abs(ac_rk45 - alpha_c) < 1e-11 and abs(ac_lsoda - alpha_c) < 1e-10

    # 1B: Verify single-sided leftward bracket [alpha_c - 1e-8, alpha_c + 1e-8]
    ok_lo, pf_lo, P0_lo, *_ = integrate_Pplus_hhm(alpha_c - 1e-8)
    ok_hi, pf_hi, P0_hi, *_ = integrate_Pplus_hhm(alpha_c + 1e-8)
    print(f"  Single-sided bracket alpha_c - 1e-8: ok={ok_lo}, P_+(0)={P0_lo:.12f} (> 1, PET holds)")
    print(f"  Single-sided bracket alpha_c + 1e-8: ok={ok_hi}, folds at phi*={pf_hi:.3e}, P*={P0_hi:.12f} (PET fails)")
    assert ok_lo and P0_lo > 1.0 and (not ok_hi) and pf_hi > 0.0

    # Build global C^1 weak fake superpotential at alpha_c and check E >= 0 everywhere
    P_c, match_err = build_global_weak_P_hhm(alpha_c, strict_critical=True)
    phi1_c, V1_c, invL_c, Dp_c, *_ = _phi1_taylor_coeffs(alpha_c)
    L_c = 1.0 / invL_c
    phi_b = brentq(lambda p: dV_hhm(p, alpha_c), 0.1, 0.6, xtol=1e-15)
    print(f"  Exact critical parameters (matching err = {match_err:.2e}):")
    print(f"    alpha_c  = {alpha_c:.14f}  (HHM gr-qc/0307102 quoted 45.928)")
    print(f"    phi_1    = {phi1_c:.14f}, V_1 = {V1_c:.14f}, L = {L_c:.14f}")
    print(f"    phi_b    = {phi_b:.14f}, V(phi_b) = {V_hhm(phi_b, alpha_c):.14f}")
    print(f"    Delta_+  = {Dp_c:.12f}, -Delta_-(0) = (sqrt(409)-3)/2 = {BETA_EXACT:.12f}")
    print(f"    P_+(0)   = {P_c(0.0):.14f}, V(0)+3P_+(0)^2 = {V_hhm(0.0, alpha_c)+3*P_c(0.0)**2:.3e}")

    # 1C: Verify BPS flow identically solves HHM/Garfinkle 3rd-order ODE (gr-qc/0403078 Eq. 13)
    max_rel_err = 0.0
    for phi in [0.05, 0.15, 0.30, 0.45, 0.60, 0.70]:
        P = P_c(phi)
        V = V_hhm(phi, alpha_c)
        Vp = dV_hhm(phi, alpha_c)
        Vpp = d2V_hhm(phi, alpha_c)
        Pp = -np.sqrt(0.5 * (V + 3.0 * P**2))
        Ppp = (Vp + 6.0 * P * Pp) / (4.0 * Pp)
        Pppp = (Vpp + 6.0 * Pp**2 + 6.0 * P * Ppp - 4.0 * Ppp**2) / (4.0 * Pp)
        f = -2.0 * Pp / P
        df = -2.0 * (Ppp * P - Pp**2) / P**2
        d2f = -2.0 * ((Pppp * P - Pp * Ppp) * P - 2.0 * (Ppp * P - Pp**2) * Pp) / P**3
        dphi = f
        d2phi = df * f
        d3phi = (d2f * f + df**2) * f
        rhs_hhm = d2phi * (
            3.0 + 0.5 * dphi**2
            + (2.0 * V * d2phi + Vp * dphi**2 + Vpp * dphi) / (V * dphi + Vp)
        )
        rel = abs(d3phi - rhs_hhm) / abs(d3phi)
        max_rel_err = max(max_rel_err, rel)
    print(f"  BPS flow vs HHM/Garfinkle 3rd-order ODE max rel residual = {max_rel_err:.3e}")
    assert max_rel_err < 1e-13, "BPS flow residual too large!"

    # 1D: Independent singularity-free 3-variable HHM variational ODE check across solvers
    for a_test, exp_kind in [(45.9270, "UNDERSHOOT"), (45.9280, "OVERSHOOT")]:
        vals = {}
        for m in ["DOP853", "RK45", "Radau", "LSODA"]:
            kind, pe, dpe, rv_plus_V1, p1 = shoot_hhm_variational(a_test, method=m)
            assert kind == exp_kind, f"Expected {exp_kind} at alpha={a_test} ({m}), got {kind}"
            vals[m] = rv_plus_V1
        spread = max(vals.values()) - min(vals.values())
        tag = "> 0, PET holds (undershoots phi_1)" if exp_kind == "UNDERSHOOT" else "< 0, PET FAILS (overshoots phi_1)"
        print(f"  HHM smooth 3-var ODE alpha={a_test:.4f}: rho_V+V_1 = {vals['DOP853']:+.6e} ({tag}; 4-solver spread={spread:.2e})")
        assert spread < 1e-10
        if exp_kind == "UNDERSHOOT":
            assert vals["DOP853"] > 0.0
        else:
            assert vals["DOP853"] < 0.0

    # Independent root-find of alpha_c from the smooth HHM variational ODE itself
    def hhm_signed(a):
        kind, pe, dpe, _, p1 = shoot_hhm_variational(a, method="DOP853", rtol=1e-13, atol=1e-14)
        return (p1 - pe) if kind == "UNDERSHOOT" else (-dpe)

    ac_hhm = brentq(hhm_signed, 45.9270, 45.9280, xtol=1e-13)
    print(f"  Independent HHM variational ODE root: alpha_c = {ac_hhm:.14f} (diff = {abs(ac_hhm - alpha_c):.2e})")
    assert abs(ac_hhm - alpha_c) < 1e-11
    print("  [PASS] Check 1 complete.\n")
    return alpha_c


# ==============================================================================
# CHECK 2: Theorem 1 Constructive PET Failure (HHM & 2-Instanton KKLT Toy Model)
# ==============================================================================
def construct_hhm_negative_mass(alpha, eps_dip, Y1, R):
    ok, phi_star, P_star, phi1, V1, Dp, sol_w, invL, c2, c3, c4 = integrate_Pplus_hhm(alpha)
    assert not ok, f"alpha={alpha} did not fold!"
    L2 = 1.0 / V1
    Vp_star = dV_hhm(phi_star, alpha)
    t0 = 1e-5
    eps_t = 1e-5
    phi_t0 = phi_star + (Vp_star / (2.0 * P_star**2)) * t0**2

    def rhs_bps(t, y):
        phi = y[0]
        z = phi1 - phi
        if z <= 1e-12:
            return [0.0]
        if z < eps_t:
            w = c2 * z**2 + c3 * z**3 + c4 * z**4
            P = invL + w
            Pp_abs = 2.0 * c2 * z + 3.0 * c3 * z**2 + 4.0 * c4 * z**3
        else:
            w = sol_w.sol(z)[0]
            P = invL + w
            Pp_abs = np.sqrt(max(0.5 * (U_phi1_minus_z(z, phi1, alpha) + 6.0 * invL * w + 3.0 * w**2), 0.0))
        return [2.0 * Pp_abs / P]

    sol_bps = solve_ivp(
        rhs_bps, [t0, np.log(Y1)], [phi_t0],
        method="DOP853", rtol=1e-12, atol=1e-13, dense_output=True
    )
    phi_Y1 = sol_bps.y[0, -1]
    dphi_dt_Y1 = rhs_bps(np.log(Y1), [phi_Y1])[0]

    y_in = np.linspace(0.0, 1.0, 2001)
    y_mid = np.geomspace(1.0, Y1, 4001)[1:]
    y_out = np.linspace(Y1, 2.0 * Y1, 1001)[1:]
    y = np.concatenate([y_in, y_mid, y_out])

    def psi_bump(yv):
        out = np.zeros_like(yv)
        out[yv <= 0.5] = 1.0
        m2 = (yv > 0.5) & (yv < 1.0)
        s = (yv[m2] - 0.5) / 0.5
        out[m2] = 1.0 - 10.0 * s**3 + 15.0 * s**4 - 6.0 * s**5
        return out

    phi = np.empty_like(y)
    n1 = len(y_in)
    n2 = n1 + len(y_mid)
    phi[:n1] = phi_star - eps_dip * psi_bump(y_in)
    t_mid = np.log(y_mid)
    phi_mid = np.empty_like(y_mid)
    sm = t_mid <= t0
    phi_mid[sm] = phi_star + (Vp_star / (2.0 * P_star**2)) * t_mid[sm] ** 2
    phi_mid[~sm] = sol_bps.sol(t_mid[~sm])[0]
    phi[n1:n2] = phi_mid
    u = (y_out - Y1) / Y1
    phi[n2:] = phi1 + (phi_Y1 - phi1) * (2 * u**3 - 3 * u**2 + 1) + dphi_dt_Y1 * (u**3 - 2 * u**2 + u)

    r = R * y
    dphi_dr = np.gradient(phi, r, edge_order=2)
    H = cumulative_trapezoid(0.5 * r * dphi_dr**2, r, initial=0.0)
    U = V_hhm(phi, alpha) - V_hhm(phi1, alpha)
    rhs_int = np.exp(H) * r**2 * (U + 0.5 * (1.0 + r**2 / L2) * dphi_dr**2)
    mu = np.exp(-H) * cumulative_trapezoid(rhs_int, r, initial=0.0)
    F = np.ones_like(r)
    F[1:] = 1.0 + r[1:] ** 2 / L2 - mu[1:] / r[1:]
    return mu[-1], float(np.min(F)), phi_star, P_star


def W0_kklt2(sigma_s, A, Z):
    e2 = np.exp(2.0 * np.pi * sigma_s)
    e4 = e2 * e2
    t1 = -(1.0 / 3.0) * (1.0 / e4) * (-A * (8.0 * np.pi * sigma_s + 3.0) + e2 * (4.0 * np.pi * sigma_s + 3.0))
    t2 = -Z * e4 / (np.pi * (e2 * (1.0 + np.pi * sigma_s) - 2.0 * A * (1.0 + 2.0 * np.pi * sigma_s)))
    return t1 + t2


def V_kklt2_sigma(sigma, W0, A, Z):
    em2 = np.exp(-2.0 * np.pi * sigma)
    em4 = em2 * em2
    W = W0 + em2 - A * em4
    Wp = 2.0 * np.pi * em2 - 4.0 * np.pi * A * em4
    DW = Wp + 1.5 * W / sigma
    VF = (1.0 / (8.0 * sigma**3)) * ((4.0 * sigma**2 / 3.0) * DW**2 - 3.0 * W**2)
    return VF + Z / (sigma**2)


def check_2_constructive_pet_failure():
    print("=" * 78)
    print("CHECK 2: Theorem 1 Constructive Negative-Mass Data (HHM & KKLT 2-Instanton)")
    print("=" * 78)

    # 2A: HHM potential for alpha > alpha_c (including HHM's published alpha = 45.928!)
    for alpha, eps_dip, Y1, R in [
        (45.928, 0.004, 20.0, 5000.0),
        (46.000, 0.020, 10.0, 200.0),
    ]:
        M, minF, pstar, Pstar = construct_hhm_negative_mass(alpha, eps_dip, Y1, R)
        print(f"  HHM alpha={alpha:.3f} (phi*={pstar:.6f}, P*={Pstar:.6f}): R={R:6.1f} -> M={M:+.6e}, min(F)={minF:.6f}")
        assert M < 0.0 and minF > 0.99

    # 2B: Engelhardt-Nally (2611.21722) 2-instanton KKLT toy model (A=146, sigma_*=0.98)
    A_k, sig_s = 146.0, 0.98
    for Z, m2_ref in [(2.0e-7, 9.35), (3.2e-7, -1.19)]:
        W0 = W0_kklt2(sig_s, A_k, Z)
        V0 = V_kklt2_sigma(sig_s, W0, A_k, Z)
        L2 = -3.0 / V0

        def Vhat(phi):
            return L2 * V_kklt2_sigma(sig_s * np.exp(np.sqrt(2.0 / 3.0) * phi), W0, A_k, Z)

        h = 1e-5
        m2L2 = (Vhat(h) - 2.0 * Vhat(0.0) + Vhat(-h)) / h**2
        V3h = (Vhat(2 * h) - 2 * Vhat(h) + 2 * Vhat(-h) - Vhat(-2 * h)) / (2 * h**3)
        Dp = 1.5 + np.sqrt(2.25 + m2L2)
        c2 = Dp / 4.0
        c3 = (V3h / 6.0) / (24.0 * c2 - 6.0)
        eps = 1e-5

        def rhs_P(phi, y):
            return [np.sqrt(max(0.5 * (Vhat(phi) + 3.0 * y[0] ** 2), 0.0))]

        def ev_fold(phi, y):
            return Vhat(phi) + 3.0 * y[0] ** 2

        ev_fold.terminal = True
        ev_fold.direction = -1
        solP = solve_ivp(
            rhs_P, [eps, 0.2], [1.0 + c2 * eps**2 + c3 * eps**3],
            method="DOP853", rtol=1e-12, atol=1e-13, events=ev_fold, dense_output=True
        )
        assert len(solP.t_events[0]) > 0
        phi_f = solP.t_events[0][0]
        P_f = solP.y_events[0][0][0]
        print(f"  KKLT 2-inst (Z={Z:.1e}): m^2*L^2={m2L2:+.4f} (2611.21722: {m2_ref:+.2f}), P_+ folds at phi*={phi_f:.6f}, P*={P_f:.8f}")
        assert abs(m2L2 - m2_ref) < 0.01

        # Build explicit negative-mass regular compactly supported data at nontachyonic Z = 2e-7!
        if abs(Z - 2.0e-7) < 1e-12:
            Vp_f = (Vhat(phi_f + h) - Vhat(phi_f - h)) / (2 * h)
            assert Vp_f < 0.0  # drops to the right (larger phi)
            t0 = 1e-5
            phi_t0 = phi_f - (abs(Vp_f) / (2.0 * P_f**2)) * t0**2

            def rhs_bps_k(t, y):
                ph = y[0]
                if ph <= 1e-12:
                    return [0.0]
                if ph < eps:
                    P = 1.0 + c2 * ph**2
                    Pp = 2.0 * c2 * ph
                else:
                    P = solP.sol(ph)[0]
                    Pp = np.sqrt(max(0.5 * (Vhat(ph) + 3.0 * P**2), 0.0))
                return [-2.0 * Pp / P]

            Y1 = 20.0
            sol_b = solve_ivp(rhs_bps_k, [t0, np.log(Y1)], [phi_t0], method="DOP853", rtol=1e-12, atol=1e-13, dense_output=True)
            y_in = np.linspace(0.0, 1.0, 1501)
            y_mid = np.geomspace(1.0, Y1, 3001)[1:]
            y_out = np.linspace(Y1, 2.0 * Y1, 801)[1:]
            y = np.concatenate([y_in, y_mid, y_out])

            psi = np.zeros_like(y_in)
            psi[y_in <= 0.5] = 1.0
            m2 = (y_in > 0.5) & (y_in < 1.0)
            s = (y_in[m2] - 0.5) / 0.5
            psi[m2] = 1.0 - 10 * s**3 + 15 * s**4 - 6 * s**5

            phi = np.empty_like(y)
            n1, n2 = len(y_in), len(y_in) + len(y_mid)
            phi[:n1] = phi_f + 0.01 * psi
            tm = np.log(y_mid)
            pm = np.empty_like(y_mid)
            sm = tm <= t0
            pm[sm] = phi_f - (abs(Vp_f) / (2.0 * P_f**2)) * tm[sm] ** 2
            pm[~sm] = sol_b.sol(tm[~sm])[0]
            phi[n1:n2] = pm
            pY1 = sol_b.y[0, -1]
            dpY1 = rhs_bps_k(np.log(Y1), [pY1])[0]
            u = (y_out - Y1) / Y1
            phi[n2:] = pY1 * (2 * u**3 - 3 * u**2 + 1) + dpY1 * (u**3 - 2 * u**2 + u)

            R_k = 500.0  # in L=1 units
            r = R_k * y
            dph = np.gradient(phi, r, edge_order=2)
            H = cumulative_trapezoid(0.5 * r * dph**2, r, initial=0.0)
            U = Vhat(phi) + 3.0
            mu = np.exp(-H) * cumulative_trapezoid(np.exp(H) * r**2 * (U + 0.5 * (1.0 + r**2) * dph**2), r, initial=0.0)
            F = np.ones_like(r)
            F[1:] = 1.0 + r[1:] ** 2 - mu[1:] / r[1:]
            print(f"    -> Explicit negative-mass data at nontachyonic Z=2e-7 (L=1, R={R_k:.0f}): M={mu[-1]:+.6e}, min(F)={np.min(F):.6f}")
            assert mu[-1] < 0.0 and np.min(F) > 0.99

    print("  [PASS] Check 2 complete.\n")


# ==============================================================================
# CHECK 3: Corollary 1.1 Flat-Core & Bounded-Core Obstruction at alpha_c
# ==============================================================================
def check_3_flat_core_obstruction(alpha_c=None):
    """
    Standalone-safe verification of Corollary 1.1 at alpha = alpha_c (and
    cross-checked at strictly subcritical alpha_safe = alpha_c - 1e-6).
    Integrates the cancellation-free w(z) = P_+(phi1 - z) - 1/L strictly on
    [0.04, phi_1] away from the critical phi = 0 branch point, so this check
    never suffers boundary-separatrix sign flips regardless of rounding in alpha_c.
    """
    if alpha_c is None:
        alpha_c = find_alpha_c_hhm()
    print("=" * 78)
    print("CHECK 3: Corollary 1.1 Flat-Core Obstruction at alpha = alpha_c")
    print("=" * 78)

    eps_t = 1e-5
    # Integrate leftward ONLY down to phi_stop = 0.04 (strictly inside V + 3P^2 > 0.06)
    ok_cut, _, _, phi1_c, V1_c, Dp_c, sol_w, invL_c, c2_c, c3_c, c4_c = integrate_Pplus_hhm(
        alpha_c, phi_stop=0.04, eps=eps_t
    )
    assert ok_cut, "P_+ unexpectedly folded above phi = 0.04!"

    # Also verify global single-sided existence all the way to phi = 0 at alpha_c - 1e-6
    ok_safe, _, P0_safe, *_ = integrate_Pplus_hhm(alpha_c - 1e-6, phi_stop=0.0, eps=eps_t)
    assert ok_safe and P0_safe > 1.0, "Subcritical safety point alpha_c - 1e-6 failed!"
    print(f"  Verified single-sided global P_+ at alpha_c - 1e-6: P_+(0) = {P0_safe:.12f} (> 1)")

    for phi_c in [0.05, 0.10, 0.20, 0.30]:
        z_c = phi1_c - phi_c
        w_c = sol_w.sol(z_c)[0]
        P_c = invL_c + w_c
        Pp_c = np.sqrt(0.5 * (U_phi1_minus_z(z_c, phi1_c, alpha_c) + 6.0 * invL_c * w_c + 3.0 * w_c**2))
        Y1 = 50.0

        def rhs_bps(t, y):
            phi = y[0]
            z = phi1_c - phi
            if z <= 1e-12:
                return [0.0]
            if z < eps_t:
                w = c2_c * z**2 + c3_c * z**3 + c4_c * z**4
                P = invL_c + w
                Pp_abs = 2.0 * c2_c * z + 3.0 * c3_c * z**2 + 4.0 * c4_c * z**3
            else:
                w = sol_w.sol(z)[0]
                P = invL_c + w
                Pp_abs = np.sqrt(max(0.5 * (U_phi1_minus_z(z, phi1_c, alpha_c) + 6.0 * invL_c * w + 3.0 * w**2), 0.0))
            return [2.0 * Pp_abs / P]

        sol_b = solve_ivp(rhs_bps, [0.0, np.log(Y1)], [phi_c], method="DOP853", rtol=1e-12, atol=1e-13, dense_output=True)
        y_mid = np.geomspace(1.0, Y1, 4001)
        phi_mid = sol_b.sol(np.log(y_mid))[0]
        dphi_dy = np.gradient(phi_mid, y_mid, edge_order=2)
        H_inf = trapezoid(0.5 * y_mid * dphi_dy**2, y_mid)
        pred_coeff = (2.0 / 3.0) * np.exp(-H_inf) * Pp_c**2

        R_c = 1000.0
        y_all = np.concatenate([np.linspace(0.0, 1.0, 501)[:-1], y_mid])
        phi_all = np.concatenate([np.full(500, phi_c), phi_mid])
        r = R_c * y_all
        dphi_dr = np.gradient(phi_all, r, edge_order=2)
        H = cumulative_trapezoid(0.5 * r * dphi_dr**2, r, initial=0.0)
        U = V_hhm(phi_all, alpha_c) - V_hhm(phi1_c, alpha_c)
        mu = np.exp(-H) * cumulative_trapezoid(
            np.exp(H) * r**2 * (U + 0.5 * (1.0 + r**2 * V1_c) * dphi_dr**2), r, initial=0.0
        )
        num_coeff = mu[-1] / R_c**3
        rel_diff = abs(num_coeff - pred_coeff) / pred_coeff
        print(f"  phi_c={phi_c:.2f}: exact (2/3)e^-H (P')^2 = {pred_coeff:.8f}, M/R_c^3 (R_c=1000) = {num_coeff:.8f}, rel_diff={rel_diff:.2e}")
        assert rel_diff < 5e-4

    # Universal Corollary 1.1 constant c(delta) for delta = 0.05 on [0.05, phi1_c - 0.05]
    delta = 0.05
    phis = np.linspace(delta, phi1_c - delta, 4001)
    zs = phi1_c - phis
    ws = sol_w.sol(zs)[0]
    Ps = invL_c + ws
    Pps = np.sqrt(0.5 * (U_phi1_minus_z(zs, phi1_c, alpha_c) + 6.0 * invL_c * ws + 3.0 * ws**2))
    p_delta = float(np.min(Pps))
    G_delta = float(trapezoid(Ps / (2.0 * Pps), phis))
    c_univ = min(
        V1_c / (64.0 * np.exp(3.0 * G_delta)),
        3.0 * (np.log(2.0) ** 2) * V1_c * p_delta**2 / (8.0 * 1.0 * np.exp(3.0 * G_delta)),
    )
    print(f"  Universal bounded-core lower bound (delta={delta}): p_delta={p_delta:.5f}, G_delta={G_delta:.5f}, c(delta)={c_univ:.6e}")
    assert c_univ > 0.0
    print("  [PASS] Check 3 complete.\n")


# ==============================================================================
# CHECK 4: Convergence-Tested 1+1D Spherical Einstein-Scalar-AdS_4 PDE Evolution
# ==============================================================================
def solve_constraints_2nd(u, Phi, Pi, x, alpha, phi1, L):
    N = len(x) - 1
    dx = x[1] - x[0]
    U = U_phi1_plus_z(u, phi1, alpha)
    S = Phi**2 + Pi**2
    sinx, cosx = np.sin(x), np.cos(x)

    f_d = -0.5 * sinx * cosx * S
    df = 0.5 * dx * (f_d[:-1] + f_d[1:])
    delta = np.zeros(N + 1)
    delta[:-1] = -np.cumsum(df[::-1])[::-1]

    g = np.zeros(N + 1)
    g[:-1] = np.exp(-delta[:-1]) * (
        (L**3) * (sinx[:-1] ** 2 / cosx[:-1] ** 4) * U[:-1]
        + 0.5 * L * (sinx[:-1] ** 2 / cosx[:-1] ** 2) * S[:-1]
    )
    dg = 0.5 * dx * (g[:-1] + g[1:])
    mu_exp = np.zeros(N + 1)
    mu_exp[1:] = np.cumsum(dg)
    mu = np.exp(delta) * mu_exp

    A = np.ones(N + 1)
    A[1:N] = 1.0 - mu[1:N] * (cosx[1:N] ** 3) / (L * sinx[1:N])
    return A, delta, mu


def make_bubble_compact(phi_c, x_b):
    def phi_fn(x, phi1, L):
        x_cut = min(x_b * 1.4, 0.45 * np.pi)
        core = np.zeros_like(x)
        m = x < x_cut
        cut = np.exp(-0.5 / np.maximum(1.0 - (x[m] / x_cut) ** 2, 1e-12) + 0.5)
        core[m] = np.exp(-(x[m] / x_b) ** 6) * cut
        core[0] = 1.0
        return phi1 - (phi1 - phi_c) * core
    return phi_fn


def make_boosted_Pi(phi_fn, v_out):
    def Pi_fn(x, phi1, L):
        dx = x[1] - x[0]
        phi = phi_fn(x, phi1, L)
        Phi = np.zeros_like(x)
        Phi[1:-1] = (phi[2:] - phi[:-2]) / (2.0 * dx)
        return -v_out * Phi
    return Pi_fn


def evolve_polar_imex(
    alpha, phi_init_fn, Pi_init_fn, N=512, t_max=2.5, cfl=0.25,
    fixed_dt_ratio=None, stop_A=0.05, r_wall_stop=15.0, P_fn=None, ko_scale=1.0
):
    phi1 = find_phi1(alpha)
    V1 = -V_hhm(phi1, alpha) / 3.0
    L = 1.0 / np.sqrt(V1)
    m2 = d2V_hhm(phi1, alpha)
    x = np.linspace(0.0, 0.5 * np.pi, N + 1)
    dx = x[1] - x[0]
    sinx, cosx = np.sin(x), np.cos(x)
    cos2 = cosx**2
    x_half = 0.5 * (x[:-1] + x[1:])
    tan2_half = np.tan(x_half) ** 2
    vol = np.zeros(N + 1)
    vol[0] = np.tan(x_half[0]) - x_half[0]
    vol[1:N] = (np.tan(x_half[1:]) - x_half[1:]) - (np.tan(x_half[:-1]) - x_half[:-1])

    u = phi_init_fn(x, phi1, L) - phi1
    u[-1] = 0.0
    Pi = Pi_init_fn(x, phi1, L)
    Pi[-1] = 0.0

    def compute_Phi(u_v):
        Phi_v = np.zeros_like(u_v)
        Phi_v[1:N] = (u_v[2:N + 1] - u_v[0:N - 1]) / (2.0 * dx)
        return Phi_v

    def ko4_even(f, eps):
        d = np.zeros_like(f)
        c = -eps / (16.0 * dx)
        d[2:N - 1] = c * (f[0:N - 3] - 4 * f[1:N - 2] + 6 * f[2:N - 1] - 4 * f[3:N] + f[4:N + 1])
        d[0] = c * (2 * f[2] - 8 * f[1] + 6 * f[0])
        d[1] = c * (f[1] - 4 * f[0] + 6 * f[1] - 4 * f[2] + f[3])
        return d

    Phi = compute_Phi(u)
    A, delta, mu = solve_constraints_2nd(u, Phi, Pi, x, alpha, phi1, L)
    M0 = mu[-1]
    r_sads = r_SAdS(M0, L)
    w_lin = np.zeros(N + 1)
    w_lin[:-1] = (L**2) * m2 / cos2[:-1]
    r_grid = np.zeros(N + 1)
    r_grid[:-1] = L * np.tan(x[:-1])

    def eval_rhs(u_v, Pi_v):
        Phi_v = compute_Phi(u_v)
        A_v, d_v, m_v = solve_constraints_2nd(u_v, Phi_v, Pi_v, x, alpha, phi1, L)
        ed = np.exp(-d_v)
        Ae = A_v * ed
        Ae_half = 0.5 * (Ae[:-1] + Ae[1:])
        flux = tan2_half * Ae_half * (u_v[1:] - u_v[:-1]) / dx
        lap = np.zeros_like(u_v)
        lap[0] = flux[0] / vol[0]
        lap[1:N] = (flux[1:] - flux[:-1]) / vol[1:N]
        Vnl = np.zeros_like(u_v)
        Vnl[:-1] = (L**2) * ed[:-1] / cos2[:-1] * dV_nl_phi1_plus_u(u_v[:-1], phi1, alpha)
        ru = ko4_even(u_v, 0.002 * ko_scale)
        rP = lap - Vnl + ko4_even(Pi_v, 0.006 * ko_scale)
        ru[-1] = 0.0
        rP[-1] = 0.0
        return ru, rP, A_v, d_v, m_v, Ae, ed

    t = 0.0
    step = 0
    max_mass_err = 0.0
    max_mom_L2 = 0.0
    max_mom_Linf = 0.0
    max_mu_ex = -1e99
    min_dC_dx = 1e99
    max_r_wall = 0.0
    t_r5 = np.nan
    t_r10 = np.nan
    merr_r5 = np.nan
    merr_r10 = np.nan
    r_AH = np.nan
    mu_at_AH = np.nan
    outcome = "evolved"

    if fixed_dt_ratio is not None:
        n_fixed = int(round(t_max / (fixed_dt_ratio * dx)))
        dt_const = t_max / n_fixed
    else:
        n_fixed = None
        dt_const = None

    while True:
        if n_fixed is not None:
            if step >= n_fixed:
                break
            dt = dt_const
        else:
            if t >= t_max - 1e-14:
                break
            max_spd = np.max(np.abs(A * np.exp(-delta)))
            dt = min(cfl * dx / max(max_spd, 1.0), t_max - t)

        A_prev, d_prev, Phi_prev, Pi_prev = A.copy(), delta.copy(), Phi.copy(), Pi.copy()
        ru_n, rP_n, A_n, d_n, m_n, Ae_n, ed_n = eval_rhs(u, Pi)
        u_k, Pi_k = u.copy(), Pi.copy()
        for _ in range(3):
            ru_k, rP_k, A_k, d_k, m_k, Ae_k, ed_k = eval_rhs(u_k, Pi_k)
            a = 0.5 * dt * Ae_k
            b = 0.5 * dt * ed_k * w_lin
            rhs1 = u + 0.5 * dt * (Ae_n * Pi + ru_n + ru_k)
            rhs2 = Pi + 0.5 * dt * (-ed_n * w_lin * u + rP_n + rP_k)
            det = 1.0 + a * b
            u_k = (rhs1 + a * rhs2) / det
            Pi_k = (rhs2 - b * rhs1) / det
            u_k[-1] = 0.0
            Pi_k[-1] = 0.0

        u, Pi = u_k, Pi_k
        t += dt
        step += 1

        Phi = compute_Phi(u)
        A, delta, mu = solve_constraints_2nd(u, Phi, Pi, x, alpha, phi1, L)

        # Momentum constraint check
        A_m = 0.5 * (A_prev + A)
        d_m = 0.5 * (d_prev + delta)
        Ph_m = 0.5 * (Phi_prev + Phi)
        Pi_m = 0.5 * (Pi_prev + Pi)
        mom = (A - A_prev) / dt + sinx * cosx * (A_m**2) * np.exp(-d_m) * Ph_m * Pi_m
        max_mom_L2 = max(max_mom_L2, float(np.sqrt(np.mean(mom[:-1] ** 2))))
        max_mom_Linf = max(max_mom_Linf, float(np.max(np.abs(mom[:-1]))))

        mass_err = abs(mu[-1] - M0) / max(abs(M0), 1.0)
        max_mass_err = max(max_mass_err, mass_err)
        max_mu_ex = max(max_mu_ex, float(np.max(mu - M0)))

        if P_fn is not None and (step % 20 == 0 or (n_fixed is not None and step == n_fixed)):
            P_vals = P_fn(u[:-1] + phi1)
            f_H = 0.5 * sinx * cosx * Phi**2
            H_sp = np.zeros(N + 1)
            H_sp[1:] = np.cumsum(0.5 * dx * (f_H[:-1] + f_H[1:]))
            C_vals = np.exp(H_sp[:-1]) * (mu[:-1] + (r_grid[:-1] ** 3) * (P_vals**2 - V1))
            dC = np.diff(C_vals) / dx
            min_dC_dx = min(min_dC_dx, float(np.min(dC[:-5])))

        phi_now = u + phi1
        idx_w = np.where(phi_now < 0.5 * phi1)[0]
        if len(idx_w) > 0:
            iw = idx_w[-1]
            if iw < N - 1:
                frac = (0.5 * phi1 - phi_now[iw]) / (phi_now[iw + 1] - phi_now[iw])
                xw = x[iw] + frac * dx
            else:
                xw = x[iw]
            r_wall = L * np.tan(xw)
        else:
            r_wall = 0.0
        max_r_wall = max(max_r_wall, r_wall)
        if np.isnan(t_r5) and r_wall >= 5.0:
            t_r5 = t
            merr_r5 = mass_err
        if np.isnan(t_r10) and r_wall >= 10.0:
            t_r10 = t
            merr_r10 = mass_err

        idx_minA = int(np.argmin(A))
        if stop_A is not None and A[idx_minA] < stop_A:
            r_AH = L * np.tan(x[idx_minA])
            mu_at_AH = mu[idx_minA]
            outcome = "AH_formed"
            break
        if r_wall_stop is not None and r_wall >= r_wall_stop:
            outcome = "CRUNCH_expanding"
            break

    return dict(
        alpha=alpha, N=N, M0=M0, r_sads=r_sads, t=t, outcome=outcome,
        r_AH=r_AH, mu_at_AH=mu_at_AH, minA=float(np.min(A)),
        max_r_wall=max_r_wall, t_r5=t_r5, t_r10=t_r10,
        merr_r5=merr_r5, merr_r10=merr_r10,
        mass_err=max_mass_err, mom_L2=max_mom_L2, mom_Linf=max_mom_Linf,
        max_mu_ex=max_mu_ex, min_dC_dx=min_dC_dx, u=u, A=A, mu=mu, x=x
    )


def check_4_pde_evolutions(alpha_c=None):
    if alpha_c is None:
        alpha_c = find_alpha_c_hhm()
    print("=" * 78)
    print("CHECK 4: Convergence-Tested 1+1D Spherical Einstein-Scalar-AdS_4 Evolutions")
    print("=" * 78)
    P_c, _ = build_global_weak_P_hhm(alpha_c)
    bub = make_bubble_compact(0.05, 0.65)
    Pi_out = make_boosted_Pi(bub, 0.5)
    zero_Pi = lambda x, p, L: np.zeros_like(x)

    # 4A: 4-level convergence study on non-time-symmetric boosted bubble at alpha_c
    print("  [4A] 4-level convergence study (non-time-symmetric outward-boosted v_out=0.5 at alpha_c, t=1.0):")
    conv = []
    for N in [128, 256, 512, 1024]:
        r = evolve_polar_imex(
            alpha_c, bub, Pi_out, N=N, t_max=1.0, fixed_dt_ratio=0.20,
            stop_A=None, r_wall_stop=None, P_fn=P_c, ko_scale=1.0
        )
        conv.append(r)
        print(
            f"    N={N:4d}: M0={r['M0']:.7f}, minA={r['minA']:.5f}, mass_err={r['mass_err']:.3e}, "
            f"mom_L2={r['mom_L2']:.3e}, max(mu-M0)={r['max_mu_ex']:+.3e}, min(dC/dx)={r['min_dC_dx']:+.3e}"
        )

    u_diffs = []
    for i in range(len(conv) - 1):
        r1, r2 = conv[i], conv[i + 1]
        ud = float(np.sqrt(np.mean((r1["u"] - r2["u"][::2]) ** 2)))
        u_diffs.append(ud)
        mr = r1["mass_err"] / r2["mass_err"]
        pr = r1["mom_L2"] / r2["mom_L2"]
        print(f"    Ratio {r1['N']:4d}->{r2['N']:4d}: mass_err={mr:.2f}x, mom_L2={pr:.2f}x, L2(u_N-u_2N)={ud:.3e}")
        assert pr > 3.8, f"Expected ~4x 2nd-order momentum convergence, got {pr:.2f}"
    field_ratio = u_diffs[0] / u_diffs[1]
    field_ratio2 = u_diffs[1] / u_diffs[2]
    print(f"    Field L2 self-convergence ratios: {field_ratio:.3f}x, {field_ratio2:.3f}x (exact 2nd order = 4.000x)")
    assert field_ratio > 3.9 and field_ratio2 > 3.9
    assert conv[-1]["max_mu_ex"] < 1e-5 and conv[-1]["min_dC_dx"] > -1e-4

    # 4B: Direct phase transition scan across alpha_c (time-symmetric) + boosted & large flat-core
    print("\n  [4B] Phase transition across alpha_c (time-symmetric bubble phi_c=0.05, x_b=0.65, N=512):")
    for alpha in [44.0, 45.0, alpha_c, 47.0, 47.5, 48.0, 49.0]:
        tag = "PET_SAFE" if alpha <= alpha_c + 1e-12 else "PET_VIOL"
        r = evolve_polar_imex(alpha, bub, zero_Pi, N=512, t_max=2.5, cfl=0.25, stop_A=0.05, r_wall_stop=12.0, ko_scale=1.5)
        mu_rat = r["mu_at_AH"] / r["M0"] if np.isfinite(r["mu_at_AH"]) else np.nan
        print(
            f"    alpha={alpha:9.5f} [{tag}]: M0={r['M0']:+.5f}, r_SAdS={r['r_sads']:.4f}, "
            f"outcome={r['outcome']:16s}, t={r['t']:.4f}, mu(AH)/M0={mu_rat:.4f}, max_r_wall={r['max_r_wall']:.3f}"
        )
        if alpha <= alpha_c + 1e-12:
            assert r["outcome"] == "AH_formed" and mu_rat <= 1.0 + 1e-4 and r["max_mu_ex"] < 1e-4
        if alpha >= 47.5:
            assert r["outcome"] == "CRUNCH_expanding"

    print("\n  [4B-ii] Outward-boosted (v_out=0.5) & huge flat-core (x_b=1.05) contrast:")
    r_b_safe = evolve_polar_imex(alpha_c, bub, Pi_out, N=512, t_max=2.5, cfl=0.25, stop_A=0.02, r_wall_stop=12.0, ko_scale=1.5)
    r_b_viol = evolve_polar_imex(47.5, bub, Pi_out, N=512, t_max=2.5, cfl=0.25, stop_A=0.02, r_wall_stop=12.0, ko_scale=1.5)
    print(f"    Boosted v_out=0.5 at alpha_c: M0={r_b_safe['M0']:+.5f}, outcome={r_b_safe['outcome']:16s}, max_r_wall={r_b_safe['max_r_wall']:.3f}, max(mu-M0)={r_b_safe['max_mu_ex']:+.2e}")
    print(f"    Boosted v_out=0.5 at 47.5000: M0={r_b_viol['M0']:+.5f}, outcome={r_b_viol['outcome']:16s}, max_r_wall={r_b_viol['max_r_wall']:.3f}, t_hit={r_b_viol['t']:.4f}")
    assert r_b_safe["outcome"] != "CRUNCH_expanding" and r_b_safe["max_r_wall"] < 1.5
    assert r_b_viol["outcome"] == "CRUNCH_expanding"

    bub_big = make_bubble_compact(0.02, 1.05)
    r_big = evolve_polar_imex(alpha_c, bub_big, zero_Pi, N=512, t_max=2.5, cfl=0.25, stop_A=0.005, r_wall_stop=12.0, ko_scale=1.5)
    print(f"    Huge flat-core (x_b=1.05) at alpha_c: M0={r_big['M0']:+.5f}, r_SAdS={r_big['r_sads']:.5f}, r_AH={r_big['r_AH']:.5f}, r_AH/r_SAdS={r_big['r_AH']/r_big['r_sads']:.5f}")
    assert r_big["outcome"] == "AH_formed" and r_big["r_AH"] < r_big["r_sads"]

    # 4C: 3-level convergence study of expanding AdS crunch at alpha = 48.0
    print("\n  [4C] 3-level convergence study of PET-violating expanding AdS crunch (alpha=48.0):")
    cr = []
    for N in [256, 512, 1024]:
        r = evolve_polar_imex(48.0, bub, zero_Pi, N=N, t_max=2.5, cfl=0.25, stop_A=0.02, r_wall_stop=12.0, ko_scale=1.5)
        cr.append(r)
        print(
            f"    N={N:4d}: M0={r['M0']:+.6f}, t(r_wall=5)={r['t_r5']:.6f} (m_err={r['merr_r5']:.2e}), "
            f"t(r_wall=10)={r['t_r10']:.6f} (m_err={r['merr_r10']:.2e})"
        )
    r5_ratio = cr[0]["merr_r5"] / cr[1]["merr_r5"]
    r5_ratio2 = cr[1]["merr_r5"] / cr[2]["merr_r5"]
    t10_ratio = abs(cr[0]["t_r10"] - cr[1]["t_r10"]) / abs(cr[1]["t_r10"] - cr[2]["t_r10"])
    print(f"    Crunch convergence ratios: m_err(r=5)={r5_ratio:.2f}x, {r5_ratio2:.2f}x; t(r=10)={t10_ratio:.2f}x")
    assert r5_ratio > 3.7 and r5_ratio2 > 3.7 and t10_ratio > 3.5
    print("  [PASS] Check 4 complete.\n")


if __name__ == "__main__":
    print(
        f"Environment: Python {platform.python_version()}, "
        f"NumPy {np.__version__}, SciPy {scipy.__version__}\n"
    )
    t0 = time.time()
    alpha_c = check_1_hhm_criticality()
    check_2_constructive_pet_failure()
    check_3_flat_core_obstruction(alpha_c)
    check_4_pde_evolutions(alpha_c)
    print(f"ALL CHECKS PASSED in {time.time() - t0:.2f}s.")
