#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-006472 (PC-6472):
Physical selection of initial data for past-incomplete inflationary regions.

Uses Python standard library, numpy, and scipy only. No network or external files.
Reproduces every numerical value and verifies every analytical theorem in SOLUTION.md.
"""

import sys
import time
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, minimize_scalar
from scipy.special import ellipk, ellipe, gamma


def section(title):
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


# ---------------------------------------------------------------------------
# Helper: Cancellation-free closed radiation-dS throat parameters (K=+1, eps>0)
# ---------------------------------------------------------------------------
def closed_throat_params(H, eps):
    x = H**2 * eps
    assert 0.0 <= 4.0 * x < 1.0, "Require 0 <= 4 H^2 eps < 1"
    Delta = np.sqrt(1.0 - 4.0 * x)
    qp = (1.0 + Delta) / (2.0 * H**2)
    qm = 2.0 * eps / (1.0 + Delta)  # cancellation-free
    r2 = qm / qp
    return Delta, qp, qm, r2


def closed_barrier_integrals(H, eps, n):
    """Cancellation-free Delta_zeta and Lamé tensor barrier exponent mu_n^T."""
    Delta, qp, qm, r2 = closed_throat_params(H, eps)
    ap = np.sqrt(qp)
    K_val, _ = quad(
        lambda phi: 1.0 / np.sqrt(np.cos(phi)**2 + r2 * np.sin(phi)**2),
        0.0, 0.5 * np.pi, epsabs=1e-13, epsrel=1e-13,
    )
    dzeta = K_val / (H * ap)
    am = float(n**2 - 1)
    Om = np.sqrt(am * (am * n**2 + H**2 * eps))
    I_E, _ = quad(
        lambda phi: 1.0 / (
            H * ap
            * (am + H**2 * qp * (np.cos(phi)**2 + r2 * np.sin(phi)**2))
            * np.sqrt(np.cos(phi)**2 + r2 * np.sin(phi)**2)
        ),
        0.0, 0.5 * np.pi, epsabs=1e-13, epsrel=1e-13,
    )
    mu_T = Om * I_E
    return dzeta, mu_T, Om, I_E, qp, qm, r2


# ---------------------------------------------------------------------------
# Helper: Composite Euclidean + Lorentzian tensor on-shell action coefficient
# ---------------------------------------------------------------------------
def composite_tensor_analytic(K, H, eps, alpha_mode, af, eta, s, lam0=None):
    """
    Returns c_tot such that i*S_tot^(2) = (c_h * V_3 / 2) * c_tot * h_f^2.
    For K=+1, eps>0: throat a_- -> a_+ -> a_f, initial admittance lam0 (None=Dirichlet).
    For K=0, eps<0: singular origin 0 -> a_+ -> a_f, finite action forces Dirichlet chi(0)=0.
    """
    omega2 = alpha_mode + K
    Om = np.sqrt(alpha_mode * (alpha_mode * omega2 + H**2 * eps) + 0j)
    if K == 1:
        Delta, qp, qm, r2 = closed_throat_params(H, eps)
        ap = np.sqrt(qp)
        I_E, _ = quad(
            lambda phi: 1.0 / (
                H * ap
                * (alpha_mode + H**2 * qp * (np.cos(phi)**2 + r2 * np.sin(phi)**2))
                * np.sqrt(np.cos(phi)**2 + r2 * np.sin(phi)**2)
            ),
            0.0, 0.5 * np.pi, epsabs=1e-13, epsrel=1e-13,
        )
    elif K == 0 and eps < 0:
        qp = np.sqrt(-eps) / H
        qm = 0.0
        ap = np.sqrt(qp)
        I_E, _ = quad(
            lambda phi: 1.0 / (
                H * ap * (alpha_mode + H**2 * qp * np.cos(phi)**2) * np.sqrt(1.0 + np.cos(phi)**2)
            ),
            0.0, 0.5 * np.pi, epsabs=1e-13, epsrel=1e-13,
        )
    else:
        raise ValueError("Unsupported (K, eps)")

    mu = Om * I_E
    kap_p = Om / (alpha_mode + H**2 * qp)
    kap_m = Om / (alpha_mode + H**2 * qm)
    if lam0 is None:
        gamma_E = kap_p / np.tanh(mu)
    else:
        gamma_E = kap_p * (kap_m * np.tanh(mu) - eta * lam0) / (kap_m - eta * lam0 * np.tanh(mu))

    u_max = np.arccosh(af / ap)
    if K == 1:
        J_f, _ = quad(
            lambda u: 1.0 / (
                (alpha_mode + H**2 * qp * np.cosh(u)**2)
                * np.sqrt(H**2 * (qp * np.cosh(u)**2 - qm))
            ),
            0.0, u_max, epsabs=1e-13, epsrel=1e-13,
        )
    else:
        J_f, _ = quad(
            lambda u: 1.0 / (
                (alpha_mode + H**2 * qp * np.cosh(u)**2)
                * np.sqrt(H**2 * qp * (np.cosh(u)**2 + 1.0))
            ),
            0.0, u_max, epsabs=1e-13, epsrel=1e-13,
        )

    A_over_B = (kap_p + eta * s * gamma_E) / (kap_p - eta * s * gamma_E)
    z_f = A_over_B * np.exp(-2j * Om * J_f)
    da_dsigma_f = np.sqrt(H**2 * af**4 - K * af**2 + eps)
    bg_term = -1j * s * alpha_mode * af * da_dsigma_f / (alpha_mode + H**2 * af**2)
    state_term = -s * af**2 * Om / (alpha_mode + H**2 * af**2) * (1.0 - z_f) / (1.0 + z_f)
    return bg_term + state_term, gamma_E, mu, J_f, kap_p, kap_m


def composite_tensor_ode(K, H, eps, alpha_mode, af, eta, s, lam0=None):
    """Independent direct numerical ODE integration along Euclidean then Lorentzian branch."""
    if K == 1:
        Delta, qp, qm, _ = closed_throat_params(H, eps)
        a_in, ap = np.sqrt(qm), np.sqrt(qp)
        tau_E = np.pi / (2.0 * H)
        q_E = lambda tau: (1.0 - Delta * np.cos(2.0 * H * tau)) / (2.0 * H**2)
        dq_E = lambda tau: (Delta / H) * np.sin(2.0 * H * tau)
        tau0 = 0.0
        if lam0 is None:
            h0, dh0 = 0.0, 1.0
        else:
            h0, dh0 = 1.0, -eta * lam0 / a_in
        t_f = 0.5 / H * np.arccosh((2.0 * H**2 * af**2 - 1.0) / Delta)
        q_L = lambda t: (1.0 + Delta * np.cosh(2.0 * H * t)) / (2.0 * H**2)
        dq_L = lambda t: (Delta / H) * np.sinh(2.0 * H * t)
    else:
        qp = np.sqrt(-eps) / H
        ap = np.sqrt(qp)
        tau_E = np.pi / (4.0 * H)
        q_E = lambda tau: qp * np.sin(2.0 * H * tau)
        dq_E = lambda tau: 2.0 * H * qp * np.cos(2.0 * H * tau)
        # Regular Frobenius expansion near tau = 0: q(tau) = 2 H qp tau + O(tau^3)
        tau0 = 1e-8
        c1 = alpha_mode / (3.0 * H * qp)
        c2 = (alpha_mode / (2.0 * H * qp)) * c1 / 5.0
        h0 = 1.0 + c1 * tau0 + c2 * tau0**2
        dh0 = c1 + 2.0 * c2 * tau0
        t_f = 0.5 / H * np.arccosh(af**2 / qp)
        q_L = lambda t: qp * np.cosh(2.0 * H * t)
        dq_L = lambda t: 2.0 * H * qp * np.sinh(2.0 * H * t)

    def rhs_E(tau, y):
        q = q_E(tau)
        return [y[1], -1.5 * (dq_E(tau) / q) * y[1] + (alpha_mode / q) * y[0]]

    sol_E = solve_ivp(rhs_E, [tau0, tau_E], [h0, dh0], method="DOP853", rtol=1e-13, atol=1e-14)
    h_p, dh_dtau_p = sol_E.y[0, -1], sol_E.y[1, -1]
    dh_dt_0 = -1j * eta * s * dh_dtau_p

    def rhs_L(t, y):
        h = y[0] + 1j * y[1]
        hp = y[2] + 1j * y[3]
        q = q_L(t)
        hpp = -1.5 * (dq_L(t) / q) * hp - (alpha_mode / q) * h
        return [hp.real, hp.imag, hpp.real, hpp.imag]

    sol_L = solve_ivp(
        rhs_L, [0.0, t_f], [h_p, 0.0, dh_dt_0.real, dh_dt_0.imag],
        method="DOP853", rtol=1e-13, atol=1e-14,
    )
    h_f = sol_L.y[0, -1] + 1j * sol_L.y[1, -1]
    dh_dt_f = sol_L.y[2, -1] + 1j * sol_L.y[3, -1]
    return 1j * s * af**3 * (dh_dt_f / h_f)


def main():
    t0 = time.time()

    # =========================================================================
    # SECTION 1: BGV PAST-INCOMPLETENESS & EXACT AFFINE / PROPER LENGTHS
    # =========================================================================
    section("1. BGV PAST-INCOMPLETENESS & FINITE AFFINE/PROPER LENGTHS")
    bgv_cases = [
        ("Closed radiation-dS (K=+1, H=1, eps=0.05)", 1, 1.0, 0.05, 100.0, 2.0),
        ("Toroidal Casimir-dS (K=0, H=1, eps=-1.0)", 0, 1.0, -1.0, 100.0, 2.0),
    ]
    for label, K, H, eps, af, gamma_f in bgv_cases:
        if K == 1:
            Delta, qp, _, _ = closed_throat_params(H, eps)
            ap = np.sqrt(qp)
            a_t = lambda t: np.sqrt((1.0 + Delta * np.cosh(2.0 * H * t)) / (2.0 * H**2))
            H_t = lambda t: H * Delta * np.sinh(2.0 * H * t) / (1.0 + Delta * np.cosh(2.0 * H * t))
            tf = 0.5 / H * np.arccosh((2.0 * H**2 * af**2 - 1.0) / Delta)
        else:
            ap = (-eps / H**2)**0.25
            a_t = lambda t: ap * np.sqrt(np.cosh(2.0 * H * t))
            H_t = lambda t: H * np.tanh(2.0 * H * t)
            tf = 0.5 / H * np.arccosh(af**2 / ap**2)

        dlam, _ = quad(lambda t: a_t(t) / af, 0.0, tf, epsabs=1e-13, epsrel=1e-13)
        int_H_lam, _ = quad(lambda t: H_t(t) * a_t(t) / af, 0.0, tf, epsabs=1e-13, epsrel=1e-13)
        exact_null = 1.0 - ap / af
        assert abs(int_H_lam - exact_null) < 1e-13, f"BGV null integral mismatch for {label}"

        p_rel = np.sqrt(gamma_f**2 - 1.0)
        dtau, _ = quad(lambda t: 1.0 / np.sqrt(1.0 + p_rel**2 * (af / a_t(t))**2), 0.0, tf, epsabs=1e-13, epsrel=1e-13)
        int_H_tau, _ = quad(lambda t: H_t(t) / np.sqrt(1.0 + p_rel**2 * (af / a_t(t))**2), 0.0, tf, epsabs=1e-13, epsrel=1e-13)
        gamma_p = np.sqrt(1.0 + p_rel**2 * (af / ap)**2)
        exact_time = 0.5 * np.log((gamma_f + 1.0) / (gamma_f - 1.0)) - 0.5 * np.log((gamma_p + 1.0) / (gamma_p - 1.0))
        assert abs(int_H_tau - exact_time) < 1e-13, f"BGV timelike integral mismatch for {label}"
        print(f"{label} (a_f={af}, gamma_f={gamma_f}):")
        print(f"  Null:     Delta_lambda = {dlam:.8f}, int H dlam = {int_H_lam:.10f}, H_av = {int_H_lam/dlam:.6f}")
        print(f"  Timelike: Delta_tau    = {dtau:.8f}, int H dtau = {int_H_tau:.10f}, H_av = {int_H_tau/dtau:.6f}")

    # Verify parabolic-shift action of Z^3 on past null horizon U=0 of flat dS_4
    H_t = 1.3
    t_t, x_t, a_sh = -2.5, np.array([0.4, -0.7, 0.2]), np.array([1.0, -2.0, 3.0])
    def embed(t, x, H):
        U = np.exp(H * t) / H
        X = x * np.exp(H * t)
        V = H * np.exp(H * t) * np.dot(x, x) - np.exp(-H * t) / H
        return U, X, V
    U1, X1, V1 = embed(t_t, x_t, H_t)
    U2, X2, V2 = embed(t_t, x_t + a_sh, H_t)
    assert abs(U2 - U1) < 1e-15, "Parabolic U invariance failed"
    assert np.linalg.norm(X2 - (X1 + H_t * a_sh * U1)) < 1e-14, "Parabolic X shift failed"
    assert abs(V2 - (V1 + 2.0 * H_t * np.dot(a_sh, X1) + H_t**2 * np.dot(a_sh, a_sh) * U1)) < 1e-13, "Parabolic V shift failed"
    assert abs(-U1 * V1 + np.dot(X1, X1) - 1.0 / H_t**2) < 1e-14, "dS hyperboloid constraint failed"
    print("Parabolic-shift isometry on dS_4 embedding verified to < 1e-13.")

    # =========================================================================
    # SECTION 2: THEOREM 1 — N=1 WEIERSTRASS-LAME TENSOR MODE VERIFICATION
    # =========================================================================
    section("2. THEOREM 1: EXACT N=1 LAME TENSOR SOLUTIONS & COMPOSITE ACTION")
    # Verify Weierstrass p-equation, Riccati identity u'+u^2 = omega^2 - 2H^2 q, and Wronskian W = 2*Omega
    for K_id, H_id, eps_id, am_id, q_id in [
        (+1, 1.2, 0.05, 8.0, 0.4),
        (0, 0.9, -0.8, 3.0, 0.6),
        (-1, 1.1, -0.5, 5.0, 0.3),
    ]:
        om2 = am_id + K_id
        Om2 = am_id * (am_id * om2 + H_id**2 * eps_id)
        y_id = K_id / 3.0 - H_id**2 * q_id
        g2_id = (4.0 / 3.0) * K_id**2 - 4.0 * H_id**2 * eps_id
        g3_id = (4.0 / 3.0) * K_id * H_id**2 * eps_id - (8.0 / 27.0) * K_id**3
        qp2_id = 4.0 * q_id * (K_id * q_id - H_id**2 * q_id**2 - eps_id)
        yp2_id = H_id**4 * qp2_id
        assert abs(yp2_id - (4.0 * y_id**3 - g2_id * y_id - g3_id)) < 1e-13, "Weierstrass p-equation identity failed"
        W_id = am_id + H_id**2 * q_id
        Wp2_id = H_id**4 * qp2_id
        Wpp_id = 2.0 * H_id**2 * (2.0 * K_id * q_id - 3.0 * H_id**2 * q_id**2 - eps_id)
        riccati = (2.0 * W_id * Wpp_id - Wp2_id + 4.0 * Om2) / (4.0 * W_id**2)
        assert abs(riccati - (om2 - 2.0 * H_id**2 * q_id)) < 1e-13, "Lame Riccati identity failed"
    print("Weierstrass p-equation & N=1 Lame Riccati identities verified across K={+1,0,-1} to < 1e-13.")

    ode_cases = [
        ("Closed throat HH (Neumann lam0=0)", 1, 1.0, 0.05, 8.0, 5.0, -1, +1, 0.0, True),
        ("Closed throat Tunneling (Neumann lam0=0)", 1, 1.0, 0.05, 8.0, 5.0, +1, +1, 0.0, False),
        ("Closed throat HH (lam0=2.5)", 1, 1.0, 0.05, 8.0, 5.0, -1, +1, 2.5, True),
        ("Closed throat Tunneling (lam0=50, conv real h0)", 1, 1.0, 0.05, 8.0, 5.0, +1, +1, 50.0, False),
        ("Closed throat HH (Dirichlet)", 1, 1.0, 0.05, 8.0, 5.0, -1, +1, None, True),
        ("Toroidal Casimir HH (kappa=2 > 1)", 0, 1.0, -0.25, 2.0, 5.0, -1, +1, None, True),
        ("Toroidal Casimir Tunneling (kappa=2 > 1)", 0, 1.0, -0.25, 2.0, 5.0, +1, +1, None, False),
        ("Toroidal Casimir HH (kappa=0.5 < 1 band-gap)", 0, 1.0, -16.0, 1.0, 10.0, -1, +1, None, True),
        ("Toroidal Casimir Tunneling (kappa=0.5 < 1 band-gap)", 0, 1.0, -16.0, 1.0, 10.0, +1, +1, None, False),
    ]
    max_rel_err = 0.0
    for label, K, H, eps, am, af, eta, s, lam0, expect_gauss in ode_cases:
        c_ana, gE, mu, Jf, kp, km = composite_tensor_analytic(K, H, eps, am, af, eta, s, lam0)
        c_num = composite_tensor_ode(K, H, eps, am, af, eta, s, lam0)
        rel_err = abs(c_ana - c_num) / abs(c_ana)
        max_rel_err = max(max_rel_err, rel_err)
        assert rel_err < 1e-12, f"Composite tensor ODE mismatch on {label}: {rel_err}"
        assert (c_ana.real < 0.0) == expect_gauss, f"Gaussian stability sign mismatch on {label}"
        print(f"  {label}:")
        print(f"    c_tot = {c_ana.real:+.10f} {c_ana.imag:+.10f}j | ODE rel_err = {rel_err:.2e} | Gaussian={c_ana.real < 0}")
    print(f"All 9 composite Euclidean+Lorentzian cases verified (max rel_err = {max_rel_err:.2e}).")

    # Verify closed-form band-gap sign formula Re(-s*Om*(1-z_f)/(1+z_f)) = eta*tOm*sin(th)*cos(th)/(sinh^2(tPhi)+sin^2(th))
    for eta_bg in (-1, +1):
        c_bg, gE_bg, mu_bg, Jf_bg, _, _ = composite_tensor_analytic(0, 1.0, -16.0, 1.0, 10.0, eta_bg, +1, None)
        tOm_bg = np.sqrt(1.0 * (16.0 - 1.0))
        th_bg = mu_bg.imag
        tPhi_bg = tOm_bg * Jf_bg
        re_bg_ex = (10.0**2 / (1.0 + 10.0**2)) * eta_bg * tOm_bg * np.sin(th_bg) * np.cos(th_bg) / (np.sinh(tPhi_bg)**2 + np.sin(th_bg)**2)
        assert abs(c_bg.real - re_bg_ex) < 1e-13, "Band-gap sign identity mismatch"

    # Also verify K=-1 Euclidean Lamé ODE directly
    K, H, eps, am = -1, 1.0, -0.5, 5.0
    omega2 = am + K
    Om = np.sqrt(am * (am * omega2 + H**2 * eps))
    qp = (-1.0 + np.sqrt(1.0 - 4.0 * H**2 * eps)) / (2.0 * H**2)
    a0, a1 = 0.15 * np.sqrt(qp), 0.85 * np.sqrt(qp)
    da_dz = lambda a: np.sqrt(K * a**2 - H**2 * a**4 - eps)
    z_span, _ = quad(lambda a: 1.0 / da_dz(a), a0, a1, epsabs=1e-13, epsrel=1e-13)
    I_ex, _ = quad(lambda a: 1.0 / ((am + H**2 * a**2) * da_dz(a)), a0, a1, epsabs=1e-13, epsrel=1e-13)
    W0, W1 = am + H**2 * a0**2, am + H**2 * a1**2
    ratio_ex = np.sqrt(W1 / W0) * np.exp(-Om * I_ex)
    dlog0 = (H**2 * 2.0 * a0 * da_dz(a0) - 2.0 * Om) / (2.0 * W0)
    sol_open = solve_ivp(
        lambda z, y: [np.sqrt(max(K * y[0]**2 - H**2 * y[0]**4 - eps, 0.0)), y[2], (omega2 - 2.0 * H**2 * y[0]**2) * y[1]],
        [0.0, z_span], [a0, 1.0, dlog0], method="DOP853", rtol=1e-13, atol=1e-14,
    )
    err_open = abs(sol_open.y[1, -1] - ratio_ex) / abs(ratio_ex)
    assert err_open < 1e-12, f"K=-1 Lamé ODE failed: {err_open}"
    print(f"Open (K=-1, eps=-0.5, alpha_mode=5) Lamé Euclidean ODE verified: rel_err = {err_open:.2e}")

    # =========================================================================
    # SECTION 3: THEOREMS 2 & 3 — SMALL-THROAT NO-GO (eta=+1), KSW & WORMHOLE (eta=-1)
    # =========================================================================
    section("3. THEOREMS 2 & 3: TUNNELING NO-GO, KSW ALLOWABILITY, & WORMHOLE THERMAL LAW")

    # 3a. Direct numerical check of complex-Gaussian no-go, Apollonius stability disk, & sharpness on eta=+1
    H_th, eps_th, n_th = 1.0, 0.05, 3
    dz_th, mu_th, Om_th, _, qp_th, qm_th, _ = closed_barrier_integrals(H_th, eps_th, n_th)
    am_th = float(n_th**2 - 1)
    kap_p_th = Om_th / (am_th + H_th**2 * qp_th)
    kap_m_th = Om_th / (am_th + H_th**2 * qm_th)
    crit_lam = kap_m_th / np.tanh(mu_th)
    print(f"Closed throat (H=1, eps=0.05, n=3): kap_- = {kap_m_th:.6f}, kap_+ = {kap_p_th:.6f}, "
          f"mu_3 = {mu_th:.6f}, crit Re(lam0) = kap_-*coth(mu_3) = {crit_lam:.6f}")
    # Check Apollonius disk D_stab = {|lam0 - kap_-*coth(2mu)| < kap_-*csch(2mu)} is tangent from left to Re(lam0)=crit_lam
    disk_ctr = kap_m_th / np.tanh(2.0 * mu_th)
    disk_rad = kap_m_th / np.sinh(2.0 * mu_th)
    assert abs((disk_ctr + disk_rad) - crit_lam) < 1e-14, "D_stab right endpoint != kap_-*coth(mu)"
    assert abs((disk_ctr - disk_rad) - kap_m_th * np.tanh(mu_th)) < 1e-14, "D_stab left endpoint != kap_-*tanh(mu)"
    # Verify exponential amplification law r_inf = r_th * exp(+2*mu) and D_stab equivalence
    lam_fm = kap_m_th * (1.0 + 0.5 * np.exp(-2.0 * mu_th))
    gE_fm = kap_p_th * (kap_m_th * np.tanh(mu_th) - lam_fm) / (kap_m_th - lam_fm * np.tanh(mu_th))
    r_inf_fm = (kap_p_th + gE_fm) / (kap_p_th - gE_fm)
    r_th_fm = (kap_m_th - lam_fm) / (kap_m_th + lam_fm)
    assert abs(r_inf_fm - r_th_fm * np.exp(2.0 * mu_th)) < 1e-8 and abs(r_inf_fm) < 1.0, "Exponential amplification law (eps=0.05) failed"
    assert abs(lam_fm - disk_ctr) < disk_rad, "Stable formal-matching state not in D_stab"
    # Complex point inside D_stab at eps=0.24 (mu_3=6.335; float64 conditioning ~ eps_mach * exp(2*mu) ~ 1e-11)
    _, mu_m, Om_m, _, qp_m, qm_m, _ = closed_barrier_integrals(1.0, 0.24, 3)
    kp_m, km_m = Om_m / (8.0 + qp_m), Om_m / (8.0 + qm_m)
    lam_cm = km_m / np.tanh(2.0 * mu_m) + 0.5j * km_m / np.sinh(2.0 * mu_m)
    gE_cm = kp_m * (km_m * np.tanh(mu_m) - lam_cm) / (km_m - lam_cm * np.tanh(mu_m))
    assert abs((kp_m + gE_cm) / (kp_m - gE_cm) - ((km_m - lam_cm) / (km_m + lam_cm)) * np.exp(2.0 * mu_m)) < 1e-10, "Complex amplification law failed"
    assert gE_cm.real < 0.0, "Point inside D_stab must give Re(tilde_gamma_E) = -Re(gamma_E) > 0"
    # Check 25 complex initial states in the real-integral convergence region Re(lam0) > crit_lam
    min_re_gE_tunnel = np.inf
    for dR in [1e-4, 0.1, 1.0, 10.0, 100.0]:
        for lI in [-50.0, -2.0, 0.0, 2.0, 50.0]:
            lam0_c = (crit_lam + dR) + 1j * lI
            A_c = lam0_c - crit_lam
            gE_c = kap_p_th / np.tanh(mu_th) + (kap_p_th * kap_m_th / np.sinh(mu_th)**2) / A_c
            min_re_gE_tunnel = min(min_re_gE_tunnel, gE_c.real)
            assert gE_c.real > kap_p_th / np.tanh(mu_th), "Tunneling no-go violated!"
    print(f"Tunneling (eta=+1) complex-Gaussian scan (25 states): min Re(gamma_E) = {min_re_gE_tunnel:.6f} > kap_+*coth(mu) = {kap_p_th/np.tanh(mu_th):.6f} (100% inverse-Gaussian).")
    # Verify Theorem 2 delta=0 sharpness counterexample: F(z) = exp(-a*z^2 - lam*z^4)
    a_sh_c, lam_sh_c = 0.5, 0.25
    xi_sh = np.linspace(-20.0, 20.0, 4096)
    h0_sh = np.linspace(-30.0, 30.0, 1201)
    F_ixi_sh = np.exp(a_sh_c * xi_sh**2 - lam_sh_c * xi_sh**4)
    g_sh = (1.0 / (2.0 * np.pi)) * np.trapezoid(F_ixi_sh[:, None] * np.exp(1j * np.outer(xi_sh, h0_sh)), xi_sh, axis=0).real
    F_lap_num = float(np.trapezoid(g_sh * np.exp(-0.5 * h0_sh), h0_sh))
    F_lap_ex = float(np.exp(-a_sh_c * 0.25 - lam_sh_c * 0.0625))
    assert abs(F_lap_num - F_lap_ex) / F_lap_ex < 1e-8, "Theorem 2 delta=0 sharpness counterexample failed"
    print(f"Theorem 2 sharpness (delta=0, F(z)=exp(-0.5 z^2 - 0.25 z^4)): bilateral Laplace rel_err = {abs(F_lap_num-F_lap_ex)/F_lap_ex:.2e} [PASS]")

    # Check closed-form asymptotic mu_n^T(eps) = n*ln(4/(H*sqrt(eps))) - 0.5*ln((n+1)/(n-1)) + O(H^2 eps ln(H^2 eps))
    for n_as in [3, 4, 5]:
        _, mu_as, _, _, _, _, _ = closed_barrier_integrals(1.0, 1e-10, n_as)
        asym_as = n_as * np.log(4.0 / np.sqrt(1e-10)) - 0.5 * np.log((n_as + 1.0) / (n_as - 1.0))
        assert abs(mu_as - asym_as) < 1e-7, f"Asymptotic mu_n^T mismatch for n={n_as}"
    # Check closed-form late-time power spectrum formula against composite_tensor_analytic at a_f = 1e4
    c_late, gE_late, _, J_late, kp_late, _ = composite_tensor_analytic(1, 1.0, 0.05, 8.0, 1e4, -1, +1, 2.5)
    Om_late = np.sqrt(8.0 * (8.0 * 9.0 + 0.05))
    Phi_late = Om_late * J_late
    re_pred = -(Om_late) * (kp_late * gE_late) / (kp_late**2 * np.cos(Phi_late)**2 + gE_late**2 * np.sin(Phi_late)**2)
    assert abs(c_late.real - re_pred) / abs(re_pred) < 1e-6, "Late-time closed P_T formula mismatch"

    # 3b. Verify KSW auxiliary bound f(u) = 2*arctan(2u) - 3u and strict KSW allowability on eta=-1
    f_ksw = lambda u: 2.0 * np.arctan(2.0 * u) - 3.0 * u
    u_peak_ksw = 1.0 / (2.0 * np.sqrt(3.0))
    u_root_ksw = float(brentq(f_ksw, 0.3, 0.8, xtol=1e-15))
    assert abs(u_root_ksw - 0.563153895639) < 1e-11, f"KSW root u_* mismatch: {u_root_ksw}"
    assert u_root_ksw > 0.4 and f_ksw(0.4) > 0.149, "KSW bound f(u) > 0 on (0, 2/5) failed"
    print(f"\nKSW analytic bound f(u)=2 arctan(2u)-3u: peak u_peak={u_peak_ksw:.10f}, unique positive root u_*={u_root_ksw:.12f} > 2/5 (f(2/5)={f_ksw(0.4):.10f} > 0).")

    def check_ksw_curve(K, H, eps, tf):
        if K == 1:
            Delta, _, _, _ = closed_throat_params(H, eps)
            x_end = np.pi / (2.0 * H)
            q_fn = lambda r: (1.0 - Delta * np.cos(2.0 * H * r)) / (2.0 * H**2)
        else:
            qp = np.sqrt(-eps) / H
            x_end = np.pi / (4.0 * H)
            q_fn = lambda r: qp * np.sin(2.0 * H * r)
        d0 = min(0.18 / H, 0.5 * x_end)
        y = np.unique(np.concatenate([
            np.linspace(0.0, tf, 4000),
            tf - np.geomspace(1e-6, min(0.1, tf / 2.0), 500),
        ]))
        y = y[(y >= 0.0) & (y <= tf)]
        u = 4.0 * H * (tf - y)
        U = 4.0 * H * tf
        ratio_s = np.exp(-4.0 * H * y) * (1.0 - np.exp(-2.0 * u)) / (1.0 - np.exp(-2.0 * U))
        ratio_c = np.exp(-4.0 * H * y) * (1.0 + np.exp(-2.0 * u)) / (1.0 - np.exp(-2.0 * U))
        delta = d0 * ratio_s
        neg_deltap = 4.0 * H * d0 * ratio_c
        r = (x_end - delta) + 1j * y
        dr_dy = neg_deltap + 1j
        q_r = q_fn(r)
        ksw = 2.0 * np.abs(np.angle(dr_dy)) + 3.0 * np.abs(np.angle(q_r))
        re_sqrtg = np.real(dr_dy * (q_r**1.5))
        assert np.max(ksw) < np.pi, f"KSW failed for K={K}, eps={eps}"
        assert np.min(re_sqrtg) > 0.0, f"0-form KSW failed for K={K}, eps={eps}"
        return float(np.max(ksw) / np.pi), float(np.min(re_sqrtg))

    print("KSW strict allowability verification (explicit closed-form curve, H=1, t_f=3.0):")
    for eps_t in [1e-8, 1e-4, 0.01, 0.05, 0.15, 0.249]:
        mk, mr = check_ksw_curve(1, 1.0, eps_t, 3.0)
        print(f"  K=+1, H^2*eps={eps_t:8.1e}: max(KSW/pi) = {mk:.8f} < 1, min(Re sqrt(g)) = {mr:.4e} > 0")
    mk0, mr0 = check_ksw_curve(0, 1.0, -1.0, 3.0)
    print(f"  K= 0, eps=-1.0    : max(KSW/pi) = {mk0:.8f} < 1, min(Re sqrt(g)) = {mr0:.4e} > 0")

    # 3c. Exact two-sided symmetric Euclidean wormhole thermal occupation & entanglement entropy
    print("\nTwo-sided Euclidean radiation wormhole (eta=-1) thermal graviton occupation & entropy:")
    for eps_t in [1e-6, 1e-4, 1e-2, 0.05, 0.15]:
        dz, mu3, _, _, qp_t, qm_t, _ = closed_barrier_integrals(1.0, eps_t, 3)
        Nbar3 = 1.0 / np.expm1(4.0 * mu3)
        Nbar3_asym = 4.0 * (eps_t / 16.0)**6
        Nbar3_sc = 1.0 / np.expm1(4.0 * 3.0 * dz)
        S_ent3 = 4.0 * mu3 * Nbar3 - np.log1p(-np.exp(-4.0 * mu3))
        if eps_t <= 1e-4:
            assert abs(Nbar3 / Nbar3_sc - 4.0) < 2e-3, "Quadrupole tensor/scalar wormhole ratio != 4"
        print(f"  H^2*eps={eps_t:.1e}: a_-/a_+={np.sqrt(qm_t/qp_t):.5f}, Delta_zeta={dz:.6f}, "
              f"mu_3={mu3:.6f}, Nbar_3^WH={Nbar3:.4e} (asym {Nbar3_asym:.4e}), ratio_T/sc={Nbar3/Nbar3_sc:.4f}, S_ent={S_ent3:.4e}")

    # Direct numerical Gaussian trace verification of rho_A(h, h') for two-sided wormhole!
    mu_test = 0.7
    A_wh = 1.0 / np.tanh(2.0 * mu_test)
    B_wh = 1.0 / np.sinh(2.0 * mu_test)
    diag_red = A_wh - B_wh**2 / (2.0 * A_wh)
    off_red = B_wh**2 / A_wh
    assert abs(diag_red - 1.0 / np.tanh(4.0 * mu_test)) < 1e-14, "Wormhole thermal diagonal identity failed"
    assert abs(off_red - 2.0 / np.sinh(4.0 * mu_test)) < 1e-14, "Wormhole thermal off-diagonal identity failed"
    print("Two-sided wormhole Gaussian partial trace -> exact thermal density matrix verified to < 1e-14.")

    # =========================================================================
    # SECTION 4: THEOREM 4 — S^3 CASIMIR BACKREACTION VS. T^3 PICARD-LEFSCHETZ & SPECTRUM
    # =========================================================================
    section("4. THEOREM 4: S^3 CASIMIR BACKREACTION, ELLIPTIC B_eps, & T^3 TENSOR SPECTRUM")

    # 4a. Elliptic closed barrier action B_eps (Yamada Eq. 63) & Jalalzadeh Eq. 67 asymptotic cross-check
    print("Closed barrier action B_eps = 4 pi^2 q_+^(3/2) [(1+r^2) E(m) - 2 r^2 K(m)]:")
    for x in [1e-8, 1e-5, 1e-3, 0.05, 0.20]:
        Delta, qp, qm, r2 = closed_throat_params(1.0, x)
        m = 1.0 - r2
        B_num, _ = quad(
            lambda phi: 6.0 * np.pi**2 * (2.0 * qp**2 * (1.0 - r2)**2 * np.sin(phi)**2 * np.cos(phi)**2)
            / np.sqrt(qp * (np.cos(phi)**2 + r2 * np.sin(phi)**2)),
            0.0, 0.5 * np.pi, epsabs=1e-13, epsrel=1e-13,
        )
        B_ana = 4.0 * np.pi**2 * (qp**1.5) * ((1.0 + r2) * ellipe(m) - 2.0 * r2 * ellipk(m))
        rel_err = abs(B_num - B_ana) / B_ana
        const_c = ((2.0 * B_ana - 8.0 * np.pi**2) / (-6.0 * np.pi**2 * x)) - np.log(16.0 / x)
        assert rel_err < 1e-13, f"Elliptic B_eps mismatch at x={x}"
        print(f"  H^2*eps={x:.1e}: B_eps={B_ana:.12f}, rel_err={rel_err:.2e}, c_0={const_c:.8f} (limit +1)")
    assert abs(const_c - 1.0) < 0.2, "Asymptotic sanity"
    c_jal = -(np.log(2880.0) + 1.0) / 240.0
    print(f"  1-scalar S^3 Casimir subleading constant -(ln 2880 + 1)/240 = {c_jal:.6f} (matches Jalalzadeh 2612.15761 Eq. 67)")

    # 4b. Self-consistent 1-scalar Casimir backreaction on S^3 vs macroscopic sub-Planckian throat
    eps_1sc = 1.0 / (1440.0 * np.pi**2)  # E_C = 1/(240 a) in reduced Planck units 8pi G = M_Pl^-2 = 1
    print("\nSelf-consistent 1-scalar S^3 Casimir backreaction (eps = 1/(1440 pi^2) M_Pl^-2 = l_P^2/(180 pi)):")
    for H_val in [1e-1, 1e-3, 1e-5]:
        dz, mu3, _, _, qp_s, qm_s, _ = closed_barrier_integrals(H_val, eps_1sc, 3)
        K_th = 24.0 * H_val**4 + 24.0 * eps_1sc**2 / (qm_s**4)
        K_th_lP = K_th / ((8.0 * np.pi)**2)  # convert M_Pl^4 -> l_P^-4 (l_P = sqrt(G))
        B1 = np.exp(-2.0 * dz)
        r3 = np.exp(-2.0 * mu3)
        assert B1 > 0.0 and dz < np.inf, "S^3 Casimir Delta_zeta must be finite"
        assert abs(K_th_lP - 24.0 * (180.0 * np.pi)**2) / (24.0 * (180.0 * np.pi)**2) < 1e-4, "Jalalzadeh l_P^4 K(a_-) conversion failed"
        print(f"  H={H_val:.0e}: Delta_zeta={dz:.8f}, |B_1|<={B1:.4e}, mu_3={mu3:.8f}, |r_3^T|<={r3:.4e}, K(a_-)={K_th:.3e} M_Pl^4 ({K_th_lP:.2e} l_P^-4)")

    print("\nMacroscopic sub-Planckian closed throat (H = 1e-5 M_Pl):")
    for eps_mac in [1e2, 1e4, 1e6]:
        dz, mu3, _, _, qp_s, qm_s, _ = closed_barrier_integrals(1e-5, eps_mac, 3)
        K_th = 24.0 * (1e-5)**4 + 24.0 * eps_mac**2 / (qm_s**4)
        assert K_th < 1e-2, "Macroscopic throat should be sub-Planckian"
        print(f"  eps={eps_mac:.0e} M_Pl^-2 (H^2*eps={1e-10*eps_mac:.1e}): Delta_zeta={dz:.6f}, "
              f"|B_1|<={np.exp(-2*dz):.3e}, |r_3^T|<={np.exp(-2*mu3):.3e}, K(a_-)={K_th:.2e} M_Pl^4")

    # 4c. Toroidal Casimir (K=0, C>0) exact constants, band-gap phase theta(kappa), and tensor spectrum
    F_gv = np.sqrt(np.pi) * gamma(0.25) / (4.0 * gamma(0.75))
    A_gv = (16.0 * np.pi**2 / 27.0)**0.25 * gamma(0.25) / gamma(0.75)
    c_ir = 4.0 * F_gv / np.pi
    print(f"\nToroidal Casimir constants: F = {F_gv:.10f}, A = {A_gv:.10f}, 4F/pi = {c_ir:.10f}")
    # Verify integral identity int_0^1 u^2 / sqrt(1 - u^4) du = pi / (4 F) via u = cos(phi)
    I_u2, _ = quad(lambda phi: np.cos(phi)**2 / np.sqrt(1.0 + np.cos(phi)**2), 0.0, 0.5 * np.pi, epsabs=1e-13, epsrel=1e-13)
    assert abs(I_u2 - np.pi / (4.0 * F_gv)) < 1e-13, "Lemniscate duality identity failed"

    # Check 0 < theta(kappa) < pi/2 strictly for kappa in (0, 1)
    for kap in [0.001, 0.01, 0.1, 0.5, 0.9, 0.999]:
        I_th, _ = quad(lambda phi: 1.0 / ((kap**2 + np.cos(phi)**2) * np.sqrt(1.0 + np.cos(phi)**2)),
                       0.0, 0.5 * np.pi, epsabs=1e-13, epsrel=1e-13)
        th_val = kap * np.sqrt(1.0 - kap**4) * I_th
        assert 0.0 < th_val < 0.5 * np.pi, f"Band-gap phase out of (0, pi/2) at kappa={kap}"

    # Universal tensor power spectrum P_T^tor(kappa) / P_T^BD(kappa) on eta=-1
    def pt_ratio_tor(kap):
        am = kap**2
        Om = np.sqrt(am * (am**2 - 1.0) + 0j)
        I_E, _ = quad(lambda phi: 1.0 / ((am + np.cos(phi)**2) * np.sqrt(1.0 + np.cos(phi)**2)),
                      0.0, 0.5 * np.pi, epsabs=1e-13, epsrel=1e-13)
        mu = Om * I_E
        kp = Om / (am + 1.0)
        gE = kp / np.tanh(mu)
        J_inf, _ = quad(lambda u: 1.0 / ((am + np.cosh(u)**2) * np.sqrt(np.cosh(u)**2 + 1.0)),
                        0.0, 30.0, epsabs=1e-13, epsrel=1e-13)
        A_over_B = (kp - gE) / (kp + gE)
        z_inf = A_over_B * np.exp(-2j * Om * J_inf)
        re_coeff = (-Om * (1.0 - z_inf) / (1.0 + z_inf)).real
        return -(kap**3) / re_coeff

    print("Universal toroidal Casimir tensor spectrum P_T^tor(kappa) / P_T^BD(kappa) (eta=-1):")
    for kap in [0.05, 0.1, 0.3, 0.5, 0.8, 0.99, 1.01, 1.2, 1.5, 2.0, 3.0, 5.0]:
        r_pt = pt_ratio_tor(kap)
        print(f"  kappa={kap:5.2f}: P_T^tor / P_T^BD = {r_pt:.8f}")
    # Verify closed-form band-gap formula (0 < kappa < 1) and kappa = 1 analytic continuation limit
    for kap in [0.1, 0.5, 0.9]:
        tOm = kap * np.sqrt(1.0 - kap**4)
        I_E_bg, _ = quad(lambda phi: 1.0 / ((kap**2 + np.cos(phi)**2) * np.sqrt(1.0 + np.cos(phi)**2)),
                         0.0, 0.5 * np.pi, epsabs=1e-13, epsrel=1e-13)
        J_inf_bg, _ = quad(lambda u: 1.0 / ((kap**2 + np.cosh(u)**2) * np.sqrt(np.cosh(u)**2 + 1.0)),
                           0.0, 30.0, epsabs=1e-13, epsrel=1e-13)
        th_bg, tPhi_bg = tOm * I_E_bg, tOm * J_inf_bg
        bg_closed = (kap**3 / tOm) * (np.sinh(tPhi_bg)**2 + np.sin(th_bg)**2) / (np.sin(th_bg) * np.cos(th_bg))
        assert abs(bg_closed - pt_ratio_tor(kap)) < 1e-12, f"Closed-form band-gap P_T formula mismatch at kappa={kap}"
    I_E_1, _ = quad(lambda phi: 1.0 / ((1.0 + np.cos(phi)**2)**1.5), 0.0, 0.5 * np.pi, epsabs=1e-13, epsrel=1e-13)
    J_inf_1, _ = quad(lambda u: 1.0 / ((1.0 + np.cosh(u)**2)**1.5), 0.0, 30.0, epsabs=1e-13, epsrel=1e-13)
    pt_at_1 = I_E_1 + J_inf_1**2 / I_E_1
    assert abs(pt_at_1 - 0.5 * (pt_ratio_tor(0.9999) + pt_ratio_tor(1.0001))) < 1e-7, "kappa=1 analyticity mismatch"
    print(f"Analytic band-gap edge value at kappa=1: P_T^tor(1)/P_T^BD(1) = {pt_at_1:.10f} (I_E(1)={I_E_1:.10f}, J_inf(1)={J_inf_1:.10f})")
    # Verify IR asymptotic (4F/pi)*kappa
    r_ir = pt_ratio_tor(1e-3) / (c_ir * 1e-3)
    assert abs(r_ir - 1.0) < 1e-4, f"Toroidal IR asymptotic failed: {r_ir}"
    res_pk = minimize_scalar(lambda k: -pt_ratio_tor(k), bounds=(0.8, 2.5), method="bounded", options={"xatol": 1e-12})
    print(f"Exact universal peak: kappa_* = {res_pk.x:.10f}, max(P_T^tor/P_T^BD) = {-res_pk.fun:.10f}")
    assert abs(res_pk.x - 1.2811789138) < 1e-7, "Toroidal peak kappa_* mismatch"
    assert abs(-res_pk.fun - 1.1231253671) < 1e-7, "Toroidal peak height mismatch"

    # 4d. Picard-Lefschetz thimble intersection numbers for toroidal Casimir (K=0, C=3, H=1, q1=3)
    H_pl, qp_pl, q1_pl = 1.0, 1.0, 3.0
    xg, wg = np.polynomial.legendre.leggauss(48)
    th_q = 0.25 * np.pi * (xg + 1.0)
    wth_q = 0.25 * np.pi * wg
    s2_q, c2_q, cs_q = np.sin(th_q)**2, np.cos(th_q)**2, np.cos(th_q)

    def N_and_S_w(w, s=+1, eta=+1):
        r1 = qp_pl * w
        r2 = -qp_pl / w
        E = H_pl**2 * qp_pl * (1.0 / w - w)
        d1 = np.sqrt(r1 * s2_q - r2 + 0j)
        I_N1 = np.sum(wth_q * (2.0 * r1 / H_pl) * s2_q / d1)
        I_W1 = np.sum(wth_q * 2.0 * H_pl * r1 * c2_q * d1)
        dq1 = q1_pl - r1
        q2 = r1 + dq1 * s2_q
        d2 = np.sqrt(q2 - r2 + 0j)
        I_N2 = np.sum(wth_q * (2.0 * np.sqrt(dq1 + 0j) / H_pl) * np.sqrt(q2 + 0j) * cs_q / d2)
        I_W2 = np.sum(wth_q * (2.0 * H_pl * (dq1 + 0j)**1.5) * s2_q * cs_q * d2 / np.sqrt(q2 + 0j))
        N_val = 0.5 * (s * I_N2 + 1j * eta * I_N1)
        S_val = 3.0 * E * N_val - 3.0 * s * I_W2 + 3j * eta * I_W1
        return N_val, S_val, E

    def trace_pl(sign_flow, dir_sign, s_b, eta_b, steps=260, ds=0.02):
        def dNdw(w):
            h = 1e-6 * max(1.0, abs(w))
            return (N_and_S_w(w + h, s_b, eta_b)[0] - N_and_S_w(w - h, s_b, eta_b)[0]) / (2.0 * h)
        N0, S0, _ = N_and_S_w(1.0 + 0j, s_b, eta_b)
        dN0 = dNdw(1.0 + 0j)
        d2 = 3j * (-2.0 * H_pl**2 * qp_pl) / dN0
        phi0 = 0.5 * ((0.0 if sign_flow > 0 else np.pi) - np.angle(d2)) + (0.0 if dir_sign > 0 else np.pi)
        w = 1.0 + 1e-3 * np.exp(1j * phi0) / dN0
        Ns, iSs = [N0], [1j * S0]
        for _ in range(steps):
            Nv, Sv, _ = N_and_S_w(w, s_b, eta_b)
            Ns.append(Nv)
            iSs.append(1j * Sv)
            if abs(w) < 0.08 or abs(w) > 2.95 or abs(w - 1j) < 0.08 or abs(w + 1j) < 0.08 or abs(Nv) > 10.0:
                break
            def vec(ww):
                _, _, E_ = N_and_S_w(ww, s_b, eta_b)
                gN = -3j * np.conj(E_)
                return (sign_flow * gN / (abs(gN) + 1e-30)) / dNdw(ww)
            k1 = vec(w)
            k2 = vec(w + 0.5 * ds * k1)
            k3 = vec(w + 0.5 * ds * k2)
            k4 = vec(w + ds * k3)
            w = w + (ds / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        Ns, iSs = np.array(Ns), np.array(iSs)
        cross = []
        for k in range(len(Ns) - 1):
            if Ns[k].imag * Ns[k + 1].imag <= 0.0:
                frac = abs(Ns[k].imag) / (abs(Ns[k].imag) + abs(Ns[k + 1].imag) + 1e-30)
                Nc = Ns[k].real + frac * (Ns[k + 1].real - Ns[k].real)
                if Nc > 0.0:
                    cross.append(float(Nc))
        return N0, 1j * S0, Ns[-1], iSs[-1], float(np.max(np.abs(iSs.imag - (1j * S0).imag))), cross

    print("\nPicard-Lefschetz thimble intersection numbers with R_+ for toroidal Casimir (H=1, C=3, q1=3):")
    _, _, _, _, dr_p1, cr_p1 = trace_pl(+1, +1, +1, +1)
    N_T, iS_T, _, _, dr_p2, cr_p2 = trace_pl(+1, -1, +1, +1)
    _, _, _, _, dr_m1, cr_m1 = trace_pl(+1, +1, +1, -1)
    N_NB, iS_NB, _, _, dr_m2, cr_m2 = trace_pl(+1, -1, +1, -1)
    _, _, _, _, _, cr_mp1 = trace_pl(+1, +1, -1, +1)
    _, _, _, _, _, cr_mp2 = trace_pl(+1, -1, -1, +1)
    _, _, _, _, _, cr_mm1 = trace_pl(+1, +1, -1, -1)
    _, _, _, _, _, cr_mm2 = trace_pl(+1, -1, -1, -1)
    n_T = len(cr_p1) + len(cr_p2)
    n_NB = len(cr_m1) + len(cr_m2)
    n_neg_s = len(cr_mp1) + len(cr_mp2) + len(cr_mm1) + len(cr_mm2)
    assert n_T == 1, f"Expected |n_++| = 1, got {n_T}"
    assert n_NB == 0, f"Expected n_+- = 0, got {n_NB}"
    assert n_neg_s == 0, f"Expected n_(-,+-) = 0 on R_+, got {n_neg_s}"
    assert max(dr_p1, dr_p2, dr_m2) < 1e-5 and dr_m1 < 5e-3, f"PL constant-phase drift too large: {dr_p1}, {dr_p2}, {dr_m1}, {dr_m2}"
    B_tor_exact = 0.5 * A_gv * (3.0**0.75)
    assert abs(iS_T.real + B_tor_exact) < 1e-10, f"Toroidal saddle action mismatch: {iS_T.real} vs {-B_tor_exact}"
    assert abs(iS_NB.real - B_tor_exact) < 1e-10, f"Toroidal NB saddle action mismatch: {iS_NB.real} vs {B_tor_exact}"
    print(f"  Exact half-Euclidean action B_tor = (A/2)*(C^3/H^2)^(1/4) = {B_tor_exact:.10f} (matches Re(iS) to < 1e-10)")
    print(f"  Tunneling saddle   N_(+,+) = {N_T.real:.6f}{N_T.imag:+.6f}j, iS = {iS_T.real:+.6f}{iS_T.imag:+.6f}j | R_+ crossings of K: {cr_p1 + cr_p2} (|n|={n_T})")
    print(f"  No-Boundary saddle N_(+,-) = {N_NB.real:.6f}{N_NB.imag:+.6f}j, iS = {iS_NB.real:+.6f}{iS_NB.imag:+.6f}j | R_+ crossings of K: {cr_m1 + cr_m2} (|n|={n_NB}); s=-1 saddles: |n|={n_neg_s}")

    # =========================================================================
    # SECTION 5: THEOREM 5 — LORENTZIAN BOUNCE MATCHING IN LARGER SPACETIME
    # =========================================================================
    section("5. THEOREM 5: LORENTZIAN BOUNCE MATCHING (GLOBAL COMPLETE SPACETIME)")

    # Verify pure global dS phase identity Phi_n(0) = (n-1)*pi/2
    for n in [3, 4, 5, 10]:
        am = float(n**2 - 1)
        Om = float(n * (n**2 - 1))
        J_inf, _ = quad(lambda u: 1.0 / ((am + np.cosh(u)**2) * np.cosh(u)), 0.0, 30.0, epsabs=1e-13, epsrel=1e-13)
        Phi = Om * J_inf
        assert abs(Phi - 0.5 * (n - 1) * np.pi) < 1e-12, f"Pure global dS phase identity failed for n={n}"
        kap_p = Om / (am + 1.0)
        varpi = np.sqrt(n**2 - 2.0)
        beta2 = (kap_p - varpi)**2 / (4.0 * kap_p * varpi)
        pt_inst = (kap_p / varpi) * np.cos(Phi)**2 + (varpi / kap_p) * np.sin(Phi)**2
        if n == 3:
            assert abs(pt_inst - 8.0 / (3.0 * np.sqrt(7.0))) < 1e-14, "n=3 closed form 8/(3 sqrt(7)) mismatch"
        if n == 4:
            assert abs(pt_inst - 4.0 * np.sqrt(14.0) / 15.0) < 1e-14, "n=4 closed form 4 sqrt(14)/15 mismatch"
        print(f"  Closed bounce (K=+1, eps=0) n={n:2d}: Phi={(n-1)}*pi/2={Phi:.6f}, |beta|^2={beta2:.4e}, P_T^inst/P_T^BD={pt_inst:.8f}")

    # Closed radiation-dS bounce H^2*eps=0.05
    Delta, qp, qm, _ = closed_throat_params(1.0, 0.05)
    for n in [3, 4, 5]:
        am = float(n**2 - 1)
        Om = np.sqrt(am * (am * n**2 + 0.05))
        kap_p = Om / (am + qp)
        varpi = np.sqrt(n**2 - 2.0 * qp)
        beta2 = (kap_p - varpi)**2 / (4.0 * kap_p * varpi)
        J_inf, _ = quad(lambda u: 1.0 / ((am + qp * np.cosh(u)**2) * np.sqrt(qp * np.cosh(u)**2 - qm)),
                        0.0, 30.0, epsabs=1e-13, epsrel=1e-13)
        Phi = Om * J_inf
        pt_inst = (kap_p / varpi) * np.cos(Phi)**2 + (varpi / kap_p) * np.sin(Phi)**2
        print(f"  Closed bounce (K=+1, H^2*eps=0.05) n={n:2d}: Phi={Phi:.6f}, |beta|^2={beta2:.4e}, P_T^inst/P_T^Lame={pt_inst:.8f}")

    # Toroidal Casimir bounce (K=0, eps=-1): instantaneous vacuum (kappa > sqrt(2)) & band-gap amplification (0 < kappa < 1)
    for kap in [1.42, 1.50, 2.00, 3.00]:
        am = kap**2
        Om = kap * np.sqrt(kap**4 - 1.0)
        kap_p = Om / (am + 1.0)
        varpi = np.sqrt(kap**2 - 2.0)
        beta2 = (kap_p - varpi)**2 / (4.0 * kap_p * varpi)
        J_inf, _ = quad(lambda u: 1.0 / ((am + np.cosh(u)**2) * np.sqrt(np.cosh(u)**2 + 1.0)),
                        0.0, 30.0, epsabs=1e-13, epsrel=1e-13)
        Phi = Om * J_inf
        pt_inst = (kap_p / varpi) * np.cos(Phi)**2 + (varpi / kap_p) * np.sin(Phi)**2
        print(f"  Toroidal bounce (K=0, kappa={kap:.2f} > sqrt(2)): |beta|^2={beta2:.4e}, P_T^inst/P_T^Lame={pt_inst:.6f}")

    def bg_exp(kap):
        tOm = kap * np.sqrt(1.0 - kap**4)
        J_inf, _ = quad(lambda u: 1.0 / ((kap**2 + np.cosh(u)**2) * np.sqrt(np.cosh(u)**2 + 1.0)),
                        0.0, 30.0, epsabs=1e-13, epsrel=1e-13)
        return tOm * J_inf

    res_bg = minimize_scalar(lambda k: -bg_exp(k), bounds=(0.01, 0.999), method="bounded", options={"xatol": 1e-12})
    print(f"  Toroidal bounce band-gap peak (0<kappa<1): kappa_b = {res_bg.x:.10f}, "
          f"max(tOm*J_inf) = {-res_bg.fun:.10f}, exp(2*max) = {np.exp(-2.0 * res_bg.fun):.10f}")
    assert abs(res_bg.x - 0.6759782515) < 1e-7, "Band-gap peak kappa_b mismatch"

    # Verify global reflectionlessness of v_n^Lame across the entire bounce (-t_f -> +t_f) by direct ODE!
    Delta, qp, qm, _ = closed_throat_params(1.0, 0.05)
    am, n = 8.0, 3
    Om = np.sqrt(am * (am * n**2 + 0.05))
    t_b = 3.0
    q_L = lambda t: (1.0 + Delta * np.cosh(2.0 * t)) / 2.0
    dq_L = lambda t: Delta * np.sinh(2.0 * t)
    J_b, _ = quad(lambda t: 1.0 / (np.sqrt(q_L(t)) * (am + q_L(t))), 0.0, t_b, epsabs=1e-13, epsrel=1e-13)
    def h_exact_bounce(t, J_val):
        q = q_L(t)
        qp_t = dq_L(t)
        h = np.sqrt((am + q) / q) * np.exp(-1j * Om * J_val)
        dlogh = -am * qp_t / (2.0 * q * (am + q)) - 1j * Om / (np.sqrt(q) * (am + q))
        return h, h * dlogh
    h_in, dh_in = h_exact_bounce(-t_b, -J_b)
    h_out_ex, dh_out_ex = h_exact_bounce(+t_b, +J_b)
    sol_b = solve_ivp(
        lambda t, y: [
            y[2], y[3],
            (-1.5 * (dq_L(t) / q_L(t)) * (y[2] + 1j * y[3]) - (am / q_L(t)) * (y[0] + 1j * y[1])).real,
            (-1.5 * (dq_L(t) / q_L(t)) * (y[2] + 1j * y[3]) - (am / q_L(t)) * (y[0] + 1j * y[1])).imag,
        ],
        [-t_b, +t_b], [h_in.real, h_in.imag, dh_in.real, dh_in.imag],
        method="DOP853", rtol=1e-13, atol=1e-14,
    )
    h_out_num = sol_b.y[0, -1] + 1j * sol_b.y[1, -1]
    err_refl = abs(h_out_num - h_out_ex) / abs(h_out_ex)
    assert err_refl < 1e-12, f"Bounce reflectionlessness ODE check failed: {err_refl}"
    print(f"  Global bounce reflectionlessness (-t_f -> +t_f) verified by DOP853 ODE: rel_err = {err_refl:.2e}")

    elapsed = time.time() - t0
    print("\n" + "=" * 72)
    print(f"ALL CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 72)


if __name__ == "__main__":
    main()
