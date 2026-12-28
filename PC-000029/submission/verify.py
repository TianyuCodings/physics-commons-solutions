#!/usr/bin/env python3
"""
Verification script for PC-000029:
Localized scalar collapse and a boundary-reaching singularity in AdS_4.

Uses Python standard library, numpy, and scipy ONLY (no network).
Verifies:
  1. Exact PET criticality alpha_c of the Hertog-Horowitz-Maeda (HHM) double-well
     potential V(phi) = -3 + 50*phi^2 - 81*phi^3 + alpha*phi^6, exact first-integral
     identity between the maximal fake-superpotential BPS flow and HHM/Garfinkle's
     3rd-order variational ODE, and HHM variational shooting comparison.
  2. Theorem 1 constructive PET failure (explicit regular compactly supported
     negative-mass initial data) for alpha > alpha_c (including HHM's published
     alpha = 45.928 and alpha = 46.0) and for the 1D saxion slice of the
     Engelhardt-Nally (arXiv:2611.21722) 2-instanton KKLT toy model at Z = 2e-7
     (nontachyonic false vacuum).
  3. Corollary 1.1 flat-core mass obstruction M / R_c^3 -> (2/3) e^{-H_inf} (P_+'(phi_c))^2
     at exact criticality alpha = alpha_c (refuting gr-qc/0405050 p. 4).
  4. Convergence-tested 1+1D spherical Einstein-scalar-AdS_4 nonlinear PDE evolutions
     (2nd-order IMEX iterated Crank-Nicolson in compactified polar-radial coords):
       4A. 4-level convergence study (N = 128, 256, 512, 1024) for a non-time-symmetric
           outward-boosted bubble at alpha = alpha_c (mass, momentum constraint, field,
           and calibration monotonicity dC/dx >= 0).
       4B. Phase transition scan across alpha_c, huge flat-core collapse (r_AH < r_SAdS),
           and outward-boosted bubble contrast (alpha_c vs alpha = 47.5).
       4C. 3-level convergence study (N = 256, 512, 1024) of the PET-violating
           expanding AdS crunch at alpha = 48.0.
"""

import time
import numpy as np
from scipy.integrate import solve_ivp, cumulative_trapezoid, trapezoid
from scipy.optimize import brentq, minimize_scalar


# ==============================================================================
# HHM Double-Well Potential: V(phi) = -3 + 50*phi^2 - 81*phi^3 + alpha*phi^6
# ==============================================================================
def V_hhm(phi, alpha):
    return -3.0 + 50.0 * phi**2 - 81.0 * phi**3 + alpha * phi**6


def dV_hhm(phi, alpha):
    return 100.0 * phi - 243.0 * phi**2 + 6.0 * alpha * phi**5


def d2V_hhm(phi, alpha):
    return 100.0 - 486.0 * phi + 30.0 * alpha * phi**4


def find_phi1(alpha):
    return brentq(lambda p: dV_hhm(p, alpha), 0.55, 0.95, xtol=1e-15)


def r_SAdS(M, L):
    if M <= 0.0:
        return 0.0
    hi = max(M, (M * L**2) ** (1.0 / 3.0)) + 1.0
    return brentq(lambda r: r + r**3 / L**2 - M, 0.0, hi, xtol=1e-14)


def integrate_Pplus_hhm(alpha, eps=1e-7):
    """Integrate the maximal branch P_+(phi) leftward from phi1 toward phi = 0."""
    phi1 = find_phi1(alpha)
    V1 = -V_hhm(phi1, alpha) / 3.0
    invL = np.sqrt(V1)
    m2 = d2V_hhm(phi1, alpha)
    Dp = 1.5 + np.sqrt(2.25 + m2 / V1)
    V3 = -486.0 + 120.0 * alpha * phi1**3
    c2 = Dp * invL / 4.0
    c3 = (-V3 / 6.0) / (24.0 * c2 - 6.0 * invL)
    P0 = invL + c2 * eps**2 + c3 * eps**3

    def rhs(z, y):
        P = y[0]
        phi = phi1 - z
        arg = 0.5 * (V_hhm(phi, alpha) + 3.0 * P**2)
        return [np.sqrt(max(arg, 0.0))]

    def fold_event(z, y):
        P = y[0]
        return V_hhm(phi1 - z, alpha) + 3.0 * P**2

    fold_event.terminal = True
    fold_event.direction = -1

    sol = solve_ivp(
        rhs, [eps, phi1], [P0], method="DOP853",
        rtol=1e-13, atol=1e-14, events=fold_event, dense_output=True
    )
    if len(sol.t_events[0]) > 0:
        z_fold = sol.t_events[0][0]
        P_fold = sol.y_events[0][0][0]
        return False, phi1 - z_fold, P_fold, phi1, V1, Dp, sol
    return True, 0.0, sol.y[0, -1], phi1, V1, Dp, sol


def build_global_weak_P_hhm(alpha):
    """Build global C^1 weak fake superpotential P_+(phi) for alpha <= alpha_c."""
    phi1 = find_phi1(alpha)
    V1 = -V_hhm(phi1, alpha) / 3.0
    invL = np.sqrt(V1)
    m2 = d2V_hhm(phi1, alpha)
    Dp = 1.5 + np.sqrt(2.25 + m2 / V1)
    V3 = -486.0 + 120.0 * alpha * phi1**3
    c2 = Dp * invL / 4.0
    c3 = (-V3 / 6.0) / (24.0 * c2 - 6.0 * invL)
    eps = 1e-7

    def rhs_left(z, y):
        P = y[0]
        return [np.sqrt(max(0.5 * (V_hhm(phi1 - z, alpha) + 3.0 * P**2), 0.0))]

    def rhs_right(z, y):
        P = y[0]
        return [np.sqrt(max(0.5 * (V_hhm(phi1 + z, alpha) + 3.0 * P**2), 0.0))]

    solL = solve_ivp(
        rhs_left, [eps, phi1], [invL + c2 * eps**2 + c3 * eps**3],
        method="DOP853", rtol=1e-13, atol=1e-14, dense_output=True
    )
    P_at_0 = solL.y[0, -1]
    solL_neg = solve_ivp(
        rhs_left, [phi1, phi1 + 1.0], [P_at_0],
        method="DOP853", rtol=1e-13, atol=1e-14, dense_output=True
    )
    solR = solve_ivp(
        rhs_right, [eps, 1.0], [invL + c2 * eps**2 - c3 * eps**3],
        method="DOP853", rtol=1e-13, atol=1e-14, dense_output=True
    )

    def P_eval(phi_arr):
        phi_arr = np.asarray(phi_arr, dtype=float)
        out = np.empty_like(phi_arr)
        z = phi1 - phi_arr
        m_near = np.abs(z) <= eps
        m_left_pos = (z > eps) & (z <= phi1)
        m_left_neg = z > phi1
        m_right = z < -eps
        out[m_near] = invL + c2 * z[m_near] ** 2 + c3 * z[m_near] ** 3
        if np.any(m_left_pos):
            out[m_left_pos] = solL.sol(z[m_left_pos])[0]
        if np.any(m_left_neg):
            out[m_left_neg] = solL_neg.sol(z[m_left_neg])[0]
        if np.any(m_right):
            out[m_right] = solR.sol(-z[m_right])[0]
        return out

    return P_eval


# ==============================================================================
# CHECK 1: Exact HHM Criticality & BPS First-Integral Verification
# ==============================================================================
def check_1_hhm_criticality():
    print("=" * 78)
    print("CHECK 1: Exact HHM Criticality & BPS First Integral of Variational ODE")
    print("=" * 78)

    alpha_cs = []
    for eps in [1e-5, 1e-6, 1e-7]:
        def res(a):
            ok, phi_f, P_end, *_ = integrate_Pplus_hhm(a, eps=eps)
            return (P_end - 1.0) if ok else (-phi_f - 1e-15)
        ac = brentq(res, 45.92, 45.935, xtol=1e-14)
        alpha_cs.append(ac)
        print(f"  eps={eps:.0e}: alpha_c = {ac:.14f}")

    assert abs(alpha_cs[-1] - alpha_cs[-2]) < 1e-11, "alpha_c did not converge!"
    alpha_c = alpha_cs[-1]

    ok, phi_f, P_end, phi1_c, V1_c, Dp_c, solP_c = integrate_Pplus_hhm(alpha_c)
    L_c = 1.0 / np.sqrt(V1_c)
    phi_b = brentq(lambda p: dV_hhm(p, alpha_c), 0.1, 0.6, xtol=1e-15)
    beta_exact = (np.sqrt(409.0) - 3.0) / 2.0
    print(f"  Exact critical parameters:")
    print(f"    alpha_c  = {alpha_c:.14f}  (HHM gr-qc/0307102 quoted 45.928)")
    print(f"    phi_1    = {phi1_c:.14f}, V_1 = {V1_c:.14f}, L = {L_c:.14f}")
    print(f"    phi_b    = {phi_b:.14f}, V(phi_b) = {V_hhm(phi_b, alpha_c):.14f}")
    print(f"    Delta_+  = {Dp_c:.12f}, -Delta_-(0) = (sqrt(409)-3)/2 = {beta_exact:.12f}")
    print(f"    P_+(0)   = {P_end:.14f}, V(0)+3P_+(0)^2 = {V_hhm(0.0, alpha_c)+3*P_end**2:.3e}")

    # Verify BPS flow identically solves HHM/Garfinkle 3rd-order ODE (gr-qc/0403078 Eq. 14)
    max_rel_err = 0.0
    for phi in [0.05, 0.15, 0.30, 0.45, 0.60, 0.70]:
        z = phi1_c - phi
        P = solP_c.sol(z)[0]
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

    # Independent verification via HHM's variational shooting ODE across alpha_c
    k3 = 81.0 / (6.0 * (beta_exact + 1.0))

    def shoot_hhm_ode(alpha):
        phi1 = find_phi1(alpha)
        V1 = -V_hhm(phi1, alpha) / 3.0
        p0 = 1e-5
        dp0 = beta_exact * p0 - 6.0 * k3 * p0**2
        d2p0 = (beta_exact - 12.0 * k3 * p0) * dp0

        def rhs(x, Y):
            phi, dp, d2p, H, S = Y
            V = V_hhm(phi, alpha)
            Vp = dV_hhm(phi, alpha)
            Vpp = d2V_hhm(phi, alpha)
            denom = V * dp + Vp
            d3p = d2p * (3.0 + 0.5 * dp**2 + (2.0 * V * d2p + Vp * dp**2 + Vpp * dp) / denom)
            return [dp, d2p, d3p, 0.5 * dp**2, np.exp(H + 3.0 * x) * V]

        def hit_phi1(x, Y):
            return Y[0] - phi1

        hit_phi1.terminal = True
        hit_phi1.direction = 1
        sol = solve_ivp(
            rhs, [0.0, 20.0], [p0, dp0, d2p0, 0.0, -1.0],
            method="DOP853", rtol=1e-12, atol=1e-13, events=hit_phi1
        )
        assert len(sol.t_events[0]) > 0
        xe = sol.t_events[0][0]
        _, _, _, He, Se = sol.y_events[0][0]
        rho_V = Se * np.exp(-He - 3.0 * xe)
        return rho_V + V1

    rv_below = shoot_hhm_ode(45.9270)
    rv_45928 = shoot_hhm_ode(45.9280)
    print(f"  HHM variational ODE check: alpha=45.9270 -> rho_V+V_1 = {rv_below:+.6e} (> 0, PET holds)")
    print(f"  HHM variational ODE check: alpha=45.9280 -> rho_V+V_1 = {rv_45928:+.6e} (< 0, PET FAILS!)")
    assert rv_below > 0.0 and rv_45928 < 0.0
    print("  [PASS] Check 1 complete.\n")
    return alpha_c


# ==============================================================================
# CHECK 2: Theorem 1 Constructive PET Failure (HHM & 2-Instanton KKLT Toy Model)
# ==============================================================================
def construct_hhm_negative_mass(alpha, eps_dip, Y1, R):
    ok, phi_star, P_star, phi1, V1, Dp, solP = integrate_Pplus_hhm(alpha)
    assert not ok, f"alpha={alpha} did not fold!"
    L2 = 1.0 / V1
    Vp_star = dV_hhm(phi_star, alpha)
    t0 = 1e-5
    phi_t0 = phi_star + (Vp_star / (2.0 * P_star**2)) * t0**2

    def rhs_bps(t, y):
        phi = y[0]
        z = phi1 - phi
        if z <= 1e-12:
            return [0.0]
        if z < 1e-7:
            invL = np.sqrt(V1)
            P = invL + (Dp * invL / 4.0) * z**2
            Pp_abs = (Dp * invL / 2.0) * z
        else:
            P = solP.sol(z)[0]
            Pp_abs = np.sqrt(max(0.5 * (V_hhm(phi, alpha) + 3.0 * P**2), 0.0))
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
def check_3_flat_core_obstruction(alpha_c):
    print("=" * 78)
    print("CHECK 3: Corollary 1.1 Flat-Core Obstruction at alpha = alpha_c")
    print("=" * 78)
    ok, _, _, phi1_c, V1_c, Dp_c, solP_c = integrate_Pplus_hhm(alpha_c)
    assert ok

    for phi_c in [0.05, 0.10, 0.20, 0.30]:
        z_c = phi1_c - phi_c
        P_c = solP_c.sol(z_c)[0]
        Pp_c = np.sqrt(0.5 * (V_hhm(phi_c, alpha_c) + 3.0 * P_c**2))
        Y1 = 50.0

        def rhs_bps(t, y):
            phi = y[0]
            z = phi1_c - phi
            if z <= 1e-12:
                return [0.0]
            if z < 1e-7:
                invL = np.sqrt(V1_c)
                P = invL + (Dp_c * invL / 4.0) * z**2
                Pp_abs = (Dp_c * invL / 2.0) * z
            else:
                P = solP_c.sol(z)[0]
                Pp_abs = np.sqrt(max(0.5 * (V_hhm(phi, alpha_c) + 3.0 * P**2), 0.0))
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

    # Also compute universal Corollary 1.1 constant c(delta) for delta = 0.05 on [0.05, phi1_c - 0.05]
    delta = 0.05
    phis = np.linspace(delta, phi1_c - delta, 4001)
    Ps = np.array([solP_c.sol(phi1_c - ph)[0] for ph in phis])
    Pps = np.sqrt(0.5 * (V_hhm(phis, alpha_c) + 3.0 * Ps**2))
    p_delta = float(np.min(Pps))
    G_delta = float(trapezoid(Ps / (2.0 * Pps), phis))
    c_univ = min(V1_c / (64.0 * np.exp(3.0 * G_delta)), 3.0 * (np.log(2.0) ** 2) * V1_c * p_delta**2 / (8.0 * 1.0 * np.exp(3.0 * G_delta)))
    print(f"  Universal bounded-core lower bound (delta={delta}): p_delta={p_delta:.5f}, G_delta={G_delta:.5f}, c(delta)={c_univ:.6e}")
    assert c_univ > 0.0
    print("  [PASS] Check 3 complete.\n")


# ==============================================================================
# CHECK 4: Convergence-Tested 1+1D Spherical Einstein-Scalar-AdS_4 PDE Evolution
# ==============================================================================
def solve_constraints_2nd(phi, Phi, Pi, x, alpha, phi1, L):
    N = len(x) - 1
    dx = x[1] - x[0]
    U = V_hhm(phi, alpha) - V_hhm(phi1, alpha)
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
    A, delta, mu = solve_constraints_2nd(u + phi1, Phi, Pi, x, alpha, phi1, L)
    M0 = mu[-1]
    r_sads = r_SAdS(M0, L)
    w_lin = np.zeros(N + 1)
    w_lin[:-1] = (L**2) * m2 / cos2[:-1]
    r_grid = np.zeros(N + 1)
    r_grid[:-1] = L * np.tan(x[:-1])

    def eval_rhs(u_v, Pi_v):
        Phi_v = compute_Phi(u_v)
        A_v, d_v, m_v = solve_constraints_2nd(u_v + phi1, Phi_v, Pi_v, x, alpha, phi1, L)
        ed = np.exp(-d_v)
        Ae = A_v * ed
        Ae_half = 0.5 * (Ae[:-1] + Ae[1:])
        flux = tan2_half * Ae_half * (u_v[1:] - u_v[:-1]) / dx
        lap = np.zeros_like(u_v)
        lap[0] = flux[0] / vol[0]
        lap[1:N] = (flux[1:] - flux[:-1]) / vol[1:N]
        Vnl = np.zeros_like(u_v)
        Vnl[:-1] = (L**2) * ed[:-1] / cos2[:-1] * (dV_hhm(phi1 + u_v[:-1], alpha) - m2 * u_v[:-1])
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
        A, delta, mu = solve_constraints_2nd(u + phi1, Phi, Pi, x, alpha, phi1, L)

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


def check_4_pde_evolutions(alpha_c):
    print("=" * 78)
    print("CHECK 4: Convergence-Tested 1+1D Spherical Einstein-Scalar-AdS_4 Evolutions")
    print("=" * 78)
    P_c = build_global_weak_P_hhm(alpha_c)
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
    t0 = time.time()
    alpha_c = check_1_hhm_criticality()
    check_2_constructive_pet_failure()
    check_3_flat_core_obstruction(alpha_c)
    check_4_pde_evolutions(alpha_c)
    print(f"ALL CHECKS PASSED in {time.time() - t0:.2f}s.")
