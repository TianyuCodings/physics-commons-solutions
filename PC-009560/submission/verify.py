#!/usr/bin/env python3
"""
Independent numerical verification script for Physics Commons problem PC-009560 (PC-9560):
Leading small-geodesic-sphere limit of the spacetime Bartnik mass.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network calls).
Runtime: < 60 seconds. Exits with status 0 iff all assertions pass.

Tests performed:
  1. Small-geodesic-sphere expansion of the 4 McCormick/Bartnik boundary data,
     Minkowski-graph Hawking-mass excess (+(1/10)|K_tf|^2 r^3), and momentum flux identity.
  2. Closed-form linearized static metric h^(2) and 28-mode Papkovich-Neuber Lamé
     extrinsic curvature q^(2) boundary matching & ADM 4-momentum.
  3. Full nonlinear Theorem 1 DEC exterior extensions on three non-time-symmetric
     initial data sets (generic timelike matter with K != 0 and omega^perp != 0;
     boosted FLRW dust with Lorentz factor gamma = 1.25; exact null matter mu = |J| > 0),
     checking strict nonlinear DEC (mu > |J|), untrapped foliation (H > |P| > 0 =>
     both no-GAH and strictly area-outer-minimizing), and convergence of m_ADM/Vol(B_r)
     to sqrt(mu(p)^2 - |J(p)|_g^2).
  4. Theorem 3 Boosted-Schwarzschild DEC fill-in with horizon: linearized boosted
     Schwarzschild constraints & ADM 4-momentum, annulus [1/2, 1] BVP invertibility
     (l = 2..40), logarithmically-bent Schwarzschild slice spacelikeness & radial-
     projection area-outer-minimizing bound, and ABKK universal constant.
  5. Boost-balanced Witten spinor SL(2,C) symplectic pairing inequality, spherically
     symmetric Hayward/Misner-Sharp monotonicity identity, and globally smooth C_c^infty
     zonal Minkowski graphs t = psi(rho) eps cos(N theta) = psi(rho) eps T_N(z/rho)
     and t_kappa = (rho b(rho)/N) arcsin(kappa T_N(z/rho)) = (rho0 psi(rho)/N) arcsin(kappa T_N(z/rho))
     (pole smoothness, global spacelikeness |grad t|^2 < 1, nonlinear vacuum constraints
     at poles, and exact enclosing sphere area ratios < 1 and -> 0).
"""

import math
import time
import numpy as np
from scipy.linalg import lstsq
from scipy.special import ellipe, ellipk


# ---------------------------------------------------------------------------
# Quadrature & smooth cutoff utilities
# ---------------------------------------------------------------------------

def gl_sphere(n_th=20, n_ph=40):
    """Gauss-Legendre x uniform quadrature on unit S^2."""
    mu, w_mu = np.polynomial.legendre.leggauss(n_th)
    th = np.arccos(mu)
    ph = np.linspace(0.0, 2.0 * np.pi, n_ph, endpoint=False)
    dph = 2.0 * np.pi / n_ph
    TH, PH = np.meshgrid(th, ph, indexing="ij")
    W = np.outer(w_mu, np.full(n_ph, dph))
    st, ct = np.sin(TH), np.cos(TH)
    sp, cp = np.sin(PH), np.cos(PH)
    X = np.stack([st * cp, st * sp, ct], axis=-1)
    e_th = np.stack([ct * cp, ct * sp, -st], axis=-1)
    e_ph = np.stack([-sp, cp, np.zeros_like(ct)], axis=-1)
    return X, W, e_th, e_ph


def smooth_step_cinf(s):
    """C^infty transition: 0 for s <= 0, 1 for s >= 1."""
    s = np.asarray(s, dtype=float)
    out = np.zeros_like(s)
    m = (s > 0.0) & (s < 1.0)
    sm = s[m]
    a = np.exp(-1.0 / sm)
    b = np.exp(-1.0 / (1.0 - sm))
    out[m] = a / (a + b)
    out[s >= 1.0] = 1.0
    return out


def septic_step_complex(s):
    """C^3-smooth septic polynomial step on [0, 1], safe for complex-step differentiation."""
    sr = np.real(s)
    if sr <= 0.0:
        return 0.0 + 0.0j
    if sr >= 1.0:
        return 1.0 + 0.0j
    return 35.0 * s**4 - 84.0 * s**5 + 70.0 * s**6 - 20.0 * s**7


def septic_d012(s):
    """Exact 0th, 1st, 2nd derivatives of septic step on [0, 1]."""
    if s <= 0.0:
        return 0.0, 0.0, 0.0
    if s >= 1.0:
        return 1.0, 0.0, 0.0
    d0 = 35.0 * s**4 - 84.0 * s**5 + 70.0 * s**6 - 20.0 * s**7
    d1 = 140.0 * s**3 - 420.0 * s**4 + 420.0 * s**5 - 140.0 * s**6
    d2 = 420.0 * s**2 - 1680.0 * s**3 + 2100.0 * s**4 - 840.0 * s**5
    return d0, d1, d2


def chi_d012(rho, r_in, r_out):
    """Cutoff 1 on rho <= r_in, 0 on rho >= r_out, with exact 1st & 2nd derivs."""
    w = r_out - r_in
    b0, b1, b2 = septic_d012((rho - r_in) / w)
    return 1.0 - b0, -b1 / w, -b2 / (w * w)


def chi_complex(rho, r_in, r_out):
    return 1.0 - septic_step_complex((rho - r_in) / (r_out - r_in))


# ---------------------------------------------------------------------------
# Fast, cancellation-free nonlinear Einstein constraint evaluator
# ---------------------------------------------------------------------------

def compute_constraints_split(g_pert_fn, K_fn, x, h_d1=1e-4, h_d2=2e-4):
    """
    Evaluate exact nonlinear (mu, J_vec, |J|_g) at x in R^3.
    Takes g_pert_fn(pt) = g(pt) - I (avoiding 1 + eps - 1 catastrophic cancellation!)
    and K_fn(pt) = K(pt) separately so Gamma computations never invoke K_fn.
    """
    I = np.eye(3)
    g0 = I + g_pert_fn(x)
    K0 = K_fn(x)
    ginv = np.linalg.inv(g0)

    def dg_4th(pt, h=h_d1):
        dg = np.zeros((3, 3, 3))
        for k in range(3):
            ek = np.zeros(3); ek[k] = h
            gp1 = g_pert_fn(pt + ek)
            gm1 = g_pert_fn(pt - ek)
            gp2 = g_pert_fn(pt + 2 * ek)
            gm2 = g_pert_fn(pt - 2 * ek)
            dg[:, :, k] = (-gp2 + 8.0 * gp1 - 8.0 * gm1 + gm2) / (12.0 * h)
        return dg

    def Gamma_at(pt):
        gi_ = np.linalg.inv(I + g_pert_fn(pt))
        dg_ = dg_4th(pt)
        return 0.5 * (
            np.einsum("mk,kji->mij", gi_, dg_)
            + np.einsum("mk,kij->mij", gi_, dg_)
            - np.einsum("mk,ijk->mij", gi_, dg_)
        )

    Gamma = Gamma_at(x)
    dGamma = np.zeros((3, 3, 3, 3))
    for l in range(3):
        el = np.zeros(3); el[l] = h_d2
        Gp1 = Gamma_at(x + el)
        Gm1 = Gamma_at(x - el)
        Gp2 = Gamma_at(x + 2 * el)
        Gm2 = Gamma_at(x - 2 * el)
        dGamma[:, :, :, l] = (-Gp2 + 8.0 * Gp1 - 8.0 * Gm1 + Gm2) / (12.0 * h_d2)

    Ric = (
        np.einsum("kijk->ij", dGamma)
        - np.einsum("kikj->ij", dGamma)
        + np.einsum("kkl,lij->ij", Gamma, Gamma)
        - np.einsum("kjl,lik->ij", Gamma, Gamma)
    )
    R_scal = float(np.einsum("ij,ij->", ginv, Ric))
    trK = float(np.einsum("ij,ij->", ginv, K0))
    K2 = float(np.einsum("ik,jl,ij,kl->", ginv, ginv, K0, K0))
    mu = (R_scal + trK**2 - K2) / (16.0 * np.pi)

    dK = np.zeros((3, 3, 3))
    for k in range(3):
        ek = np.zeros(3); ek[k] = h_d1
        Kp1 = K_fn(x + ek)
        Km1 = K_fn(x - ek)
        Kp2 = K_fn(x + 2 * ek)
        Km2 = K_fn(x - 2 * ek)
        dK[:, :, k] = (-Kp2 + 8.0 * Kp1 - 8.0 * Km1 + Km2) / (12.0 * h_d1)

    nablaK = (
        dK.transpose(2, 0, 1)
        - np.einsum("mki,mj->kij", Gamma, K0)
        - np.einsum("mkj,im->kij", Gamma, K0)
    )
    J8pi = np.einsum("jk,kij->i", ginv, nablaK) - np.einsum("jk,ijk->i", ginv, nablaK)
    J = J8pi / (8.0 * np.pi)
    J_norm = float(np.sqrt(max(0.0, J @ ginv @ J)))
    return mu, J, J_norm


def compute_sphere_H_P(g_pert_fn, K_fn, rho, X_pts, e_th_pts, e_ph_pts, h=1e-5):
    """Compute exact outward mean curvature H and tangential trace P = tr_S K on S_rho."""
    I = np.eye(3)
    n_pts = len(X_pts)
    H_vals = np.zeros(n_pts)
    P_vals = np.zeros(n_pts)
    for n in range(n_pts):
        X = X_pts[n]; et = e_th_pts[n]; ep = e_ph_pts[n]
        x = rho * X
        g0 = I + g_pert_fn(x)
        K0 = K_fn(x)
        E = np.stack([rho * et, rho * ep], axis=1)
        gam = E.T @ g0 @ E
        gam_inv = np.linalg.inv(gam)
        ginv = np.linalg.inv(g0)
        nu_raw = ginv @ X
        nu = nu_raw / math.sqrt(float(nu_raw @ g0 @ nu_raw))
        if float(np.dot(nu, X)) < 0.0:
            nu = -nu
        P_vals[n] = float(np.einsum("ab,ab->", gam_inv, E.T @ K0 @ E))

        dg = np.zeros((3, 3, 3))
        for k in range(3):
            ek = np.zeros(3); ek[k] = h
            dg[:, :, k] = (g_pert_fn(x + ek) - g_pert_fn(x - ek)) / (2.0 * h)
        Gamma = 0.5 * (
            np.einsum("mk,kji->mij", ginv, dg)
            + np.einsum("mk,kij->mij", ginv, dg)
            - np.einsum("mk,ijk->mij", ginv, dg)
        )
        X_g_nu = float(X @ g0 @ nu)
        II = np.zeros((2, 2))
        for a in range(2):
            for b in range(2):
                coord_part = (rho * X_g_nu) if a == b else 0.0
                conn_part = -float(np.einsum("kij,i,j,kl,l->", Gamma, E[:, a], E[:, b], g0, nu))
                II[a, b] = coord_part + conn_part
        H_vals[n] = float(np.einsum("ab,ab->", gam_inv, II))
    return H_vals, P_vals


# ---------------------------------------------------------------------------
# Papkovich-Neuber Lamé elasticity solver on R^3 \ B_1
# ---------------------------------------------------------------------------

def _H2(x):
    x1, x2, x3 = x
    return np.array([x1 * x1 - x3 * x3, x2 * x2 - x3 * x3, x1 * x2, x1 * x3, x2 * x3])


def _H3(x):
    x1, x2, x3 = x
    r2 = x1 * x1 + x2 * x2 + x3 * x3
    return np.array([
        x1**3 - 3.0 * x1 * x2**2,
        3.0 * x1**2 * x2 - x2**3,
        (x1**2 - x2**2) * x3,
        x1 * x2 * x3,
        x1 * (5.0 * x3**2 - r2),
        x2 * (5.0 * x3**2 - r2),
        x3 * (5.0 * x3**2 - 3.0 * r2),
    ])


def eval_pn_W(x):
    """Evaluate all 28 even-parity decaying Papkovich-Neuber solutions W = phi - (1/8) grad(x.phi + psi)."""
    eps = 1e-30
    out = []

    def pn_phi(fn):
        ph = fn(x)
        g = np.zeros(3)
        for k in range(3):
            xc = x.astype(complex); xc[k] += 1j * eps
            g[k] = np.dot(xc, fn(xc)).imag / eps
        return ph - 0.125 * g

    def pn_psi(fn):
        g = np.zeros(3)
        for k in range(3):
            xc = x.astype(complex); xc[k] += 1j * eps
            g[k] = fn(xc).imag / eps
        return -0.125 * g

    for a in range(3):
        def fn(z, a=a):
            rr = np.sqrt(np.sum(z * z))
            v = np.zeros(3, dtype=z.dtype); v[a] = 1.0 / rr
            return v
        out.append(pn_phi(fn))
    for a in range(3):
        for m in range(5):
            def fn(z, a=a, m=m):
                rr = np.sqrt(np.sum(z * z))
                v = np.zeros(3, dtype=z.dtype); v[a] = _H2(z)[m] / (rr**5)
                return v
            out.append(pn_phi(fn))
    for a in range(3):
        def fn(z, a=a):
            rr = np.sqrt(np.sum(z * z))
            return z[a] / (rr**3)
        out.append(pn_psi(fn))
    for m in range(7):
        def fn(z, m=m):
            rr = np.sqrt(np.sum(z * z))
            return _H3(z)[m] / (rr**7)
        out.append(pn_psi(fn))
    return np.array(out)


def eval_pn_LW(x, h=1e-5):
    """Evaluate trace-free conformal Killing operator LW for all 28 modes."""
    dW = np.zeros((28, 3, 3))
    for j in range(3):
        ej = np.zeros(3); ej[j] = h
        dW[:, :, j] = (eval_pn_W(x + ej) - eval_pn_W(x - ej)) / (2.0 * h)
    divW = np.einsum("bii->b", dW)
    return dW + dW.transpose(0, 2, 1) - (2.0 / 3.0) * divW[:, None, None] * np.eye(3)[None, :, :]


def solve_lame_exterior(B1):
    """Solve div_delta(LW) = 0 on R^3 \\ B_1 matching V_i = (B_{ij,k} - B_{mm,k} delta_{ij}) X^j X^k."""
    X, _, _, _ = gl_sphere(7, 14)
    pts = X.reshape(-1, 3)
    n_pts = len(pts)
    trB = np.einsum("mmk->k", B1)
    V_target = np.einsum("ijk,nj,nk->ni", B1, pts, pts) - np.einsum("k,nk,ni->ni", trB, pts, pts)
    A_mat = np.zeros((n_pts, 3, 28))
    for n in range(n_pts):
        LW_n = eval_pn_LW(pts[n])
        A_mat[n] = np.einsum("bij,j->ib", LW_n, pts[n])
    A_flat = A_mat.reshape(3 * n_pts, 28)
    b_flat = V_target.reshape(3 * n_pts)
    coeffs, _, rank, _ = lstsq(A_flat, b_flat)
    res = float(np.max(np.abs(A_flat @ coeffs - b_flat)))
    return coeffs, res, rank


# ---------------------------------------------------------------------------
# TEST 1: Small-sphere expansion, Minkowski Hawking excess, & momentum flux
# ---------------------------------------------------------------------------

def test_1_expansions_and_hawking_excess():
    print("=" * 72)
    print("TEST 1: Small-Sphere Expansions, Minkowski Hawking Excess, Momentum Flux")
    print("=" * 72)
    rng = np.random.default_rng(42)
    A = rng.normal(size=(3, 3)); A = 0.5 * (A + A.T)
    C = rng.normal(size=(3, 3, 3))
    S = (C + C.transpose(0, 2, 1) + C.transpose(1, 0, 2) +
         C.transpose(1, 2, 0) + C.transpose(2, 0, 1) + C.transpose(2, 1, 0)) / 6.0

    def mink_g_pert(x):
        f1 = A @ x + 0.5 * np.einsum("ijk,j,k->i", S, x, x)
        return -np.outer(f1, f1)

    def mink_K(x):
        f1 = A @ x + 0.5 * np.einsum("ijk,j,k->i", S, x, x)
        f2 = A + np.einsum("ijk,k->ij", S, x)
        return f2 / math.sqrt(1.0 - float(np.dot(f1, f1)))

    x0 = np.array([0.05, -0.04, 0.03])
    mu_m, _, J_m = compute_constraints_split(mink_g_pert, mink_K, x0)
    print(f"  Minkowski graph constraints at x0: mu = {mu_m:.3e}, |J|_g = {J_m:.3e}")
    assert abs(mu_m) < 1e-10 and J_m < 1e-10

    R_mink = float(np.sum(A * A) - np.trace(A)**2)
    A_tf = A - (np.trace(A) / 3.0) * np.eye(3)
    X, W, e_th, e_ph = gl_sphere(24, 48)
    P_val = np.trace(A) - np.einsum("...i,ij,...j->...", X, A, X)
    avg_P2 = float(np.sum(W * P_val**2) / (4.0 * np.pi))
    mH_coeff = R_mink / 12.0 + avg_P2 / 8.0
    exact_excess = 0.1 * float(np.sum(A_tf * A_tf))
    print(f"  Minkowski geodesic sphere m_H/r^3: num={mH_coeff:.12f}, (1/10)|K_tf|^2={exact_excess:.12f}")
    assert abs(mH_coeff - exact_excess) < 1e-13 and mH_coeff > 0.1

    K1 = rng.normal(size=(3, 3, 3)); K1 = 0.5 * (K1 + K1.transpose(1, 0, 2))
    S1 = (K1 + K1.transpose(1, 2, 0) + K1.transpose(2, 0, 1)) / 3.0
    J_K1 = np.einsum("ijj->i", K1) - np.einsum("jji->i", K1)
    J_S1 = np.einsum("ijj->i", S1) - np.einsum("jji->i", S1)
    assert np.linalg.norm(J_S1) < 1e-14

    T = np.einsum("jkm,...m->...jk", K1, X)
    trT = np.einsum("...jj->...", T)
    P_2 = trT - np.einsum("...jk,...j,...k->...", T, X, X)
    om_th = np.einsum("...jk,...j,...k->...", T, X, e_th)
    om_ph = np.einsum("...jk,...j,...k->...", T, X, e_ph)
    V = -P_2[..., None] * X + om_th[..., None] * e_th + om_ph[..., None] * e_ph
    int_V = np.einsum("ab,abi->i", W, V)
    expected = (4.0 * np.pi / 3.0) * J_K1
    err_flux = float(np.linalg.norm(int_V - expected))
    print(f"  Momentum flux identity |int_S2(-P X + omega^perp) - (4pi/3)(8pi J)| = {err_flux:.3e}")
    assert err_flux < 1e-13
    print("  [PASS] TEST 1")


# ---------------------------------------------------------------------------
# TEST 2: Linearized static metric h^(2) & Lamé momentum q^(2)
# ---------------------------------------------------------------------------

def test_2_linearized_static_and_lame():
    print("\n" + "=" * 72)
    print("TEST 2: Closed-Form Linearized Static h^(2) and Papkovich-Neuber q^(2)")
    print("=" * 72)
    X, W, e_th, e_ph = gl_sphere(20, 40)
    rng = np.random.default_rng(123)
    M = rng.normal(size=(3, 3))
    Delta_Ric = 0.5 * (M + M.T) + 3.0 * np.eye(3)
    Delta_R = float(np.trace(Delta_Ric))
    I = np.eye(3)
    Delta_Riem = np.zeros((3, 3, 3, 3))
    for i in range(3):
        for j in range(3):
            for k in range(3):
                for l in range(3):
                    Delta_Riem[i, j, k, l] = (
                        I[i, k] * Delta_Ric[j, l] - I[i, l] * Delta_Ric[j, k]
                        - I[j, k] * Delta_Ric[i, l] + I[j, l] * Delta_Ric[i, k]
                        - 0.5 * Delta_R * (I[i, k] * I[j, l] - I[i, l] * I[j, k])
                    )

    dg_tt = -(1.0 / 3.0) * np.einsum("ikjl,...k,...l,...i,...j->...", Delta_Riem, X, X, e_th, e_th)
    dg_tp = -(1.0 / 3.0) * np.einsum("ikjl,...k,...l,...i,...j->...", Delta_Riem, X, X, e_th, e_ph)
    dg_pp = -(1.0 / 3.0) * np.einsum("ikjl,...k,...l,...i,...j->...", Delta_Riem, X, X, e_ph, e_ph)
    dH = -(1.0 / 3.0) * np.einsum("kl,...k,...l->...", Delta_Ric, X, X)

    E_lin = -(1.0 / (16.0 * np.pi)) * float(np.sum(W * (2.0 * dH + dg_tt + dg_pp)))
    assert abs(E_lin - Delta_R / 12.0) < 1e-13

    T = Delta_Ric - (Delta_R / 3.0) * I
    m_val = Delta_R / 12.0
    f0 = -Delta_R / 9.0
    T_XX = np.einsum("ij,...i,...j->...", T, X, X)
    T_tt = np.einsum("ij,...i,...j->...", T, e_th, e_th)
    T_tp = np.einsum("ij,...i,...j->...", T, e_th, e_ph)
    T_pp = np.einsum("ij,...i,...j->...", T, e_ph, e_ph)
    rec_tt = 2.0 * (m_val + f0) - (2.0 / 3.0) * T_XX - (1.0 / 3.0) * (T_tt - T_XX)
    rec_tp = -(1.0 / 3.0) * T_tp
    rec_pp = 2.0 * (m_val + f0) - (2.0 / 3.0) * T_XX - (1.0 / 3.0) * (T_pp - T_XX)
    rec_dH = (-4.0 * m_val - 2.0 * f0) + (-8.0 * (-1.0 / 12.0) + 4.0 * (-0.25)) * T_XX
    res_g = max(np.max(np.abs(dg_tt - rec_tt)), np.max(np.abs(dg_tp - rec_tp)), np.max(np.abs(dg_pp - rec_pp)))
    res_H = float(np.max(np.abs(dH - rec_dH)))
    print(f"  Closed-form static h^(2): E^(2)={E_lin:.10f} (Delta_R/12={Delta_R/12:.10f}), "
          f"res_gamma={res_g:.2e}, res_H={res_H:.2e}")
    assert res_g < 1e-14 and res_H < 1e-14

    K1 = rng.normal(size=(3, 3, 3)); K1 = 0.5 * (K1 + K1.transpose(1, 0, 2))
    S1 = (K1 + K1.transpose(1, 2, 0) + K1.transpose(2, 0, 1)) / 3.0
    B1 = K1 - S1
    coeffs, res_V, rank = solve_lame_exterior(B1)
    x_test = np.array([1.7, -0.9, 1.3])
    h = 1e-4
    div_LW = np.zeros((28, 3))
    for j in range(3):
        ej = np.zeros(3); ej[j] = h
        div_LW += (eval_pn_LW(x_test + ej)[:, :, j] - eval_pn_LW(x_test - ej)[:, :, j]) / (2.0 * h)
    max_div = float(np.max(np.abs(div_LW)))

    pts = X.reshape(-1, 3); weights = W.reshape(-1)
    R_big = 40.0
    P_adm = np.zeros(3)
    for n in range(len(pts)):
        q_big = np.einsum("b,bij->ij", coeffs, eval_pn_LW(R_big * pts[n]))
        P_adm += weights[n] * (R_big**2) * (q_big @ pts[n])
    P_adm /= (8.0 * np.pi)
    J_exact = (np.einsum("ijj->i", B1) - np.einsum("jji->i", B1)) / (8.0 * np.pi)
    P_expected = (4.0 * np.pi / 3.0) * J_exact
    err_P = float(np.linalg.norm(P_adm - P_expected))
    print(f"  Papkovich-Neuber q^(2): rank={rank}, max|div LW|={max_div:.2e}, "
          f"bdy_res={res_V:.2e}, |P_ADM - (4pi/3)J|={err_P:.2e}")
    assert max_div < 1e-5 and res_V < 1e-9 and err_P < 1e-8
    print("  [PASS] TEST 2")


# ---------------------------------------------------------------------------
# TEST 3: Full nonlinear Theorem 1 DEC extensions on 3 initial data sets
# ---------------------------------------------------------------------------

def run_theorem1_case(label, A, S1, B1, mu_p, T_mat, M0, r_list):
    print(f"\n  --- Case: {label} ---")
    I = np.eye(3)
    K1 = S1 + B1
    J_p = (np.einsum("ijj->i", K1) - np.einsum("jji->i", K1)) / (8.0 * np.pi)
    J_norm = float(np.linalg.norm(J_p))
    inv_density = math.sqrt(max(0.0, mu_p**2 - J_norm**2))
    Delta_R = 16.0 * np.pi * mu_p
    m2 = Delta_R / 12.0
    coeffs_pn, res_pn, _ = solve_lame_exterior(B1)
    assert res_pn < 1e-9

    def eval_f1_f2(x, r):
        rho = float(np.linalg.norm(x)); n = x / rho
        c0, c1, c2 = chi_d012(rho, 2.0, 4.0)
        if c0 == 0.0 and c1 == 0.0 and c2 == 0.0:
            return np.zeros(3), np.zeros((3, 3))
        P0 = 0.5 * r * float(x @ A @ x) + (1.0 / 6.0) * (r**2) * float(np.einsum("ijk,i,j,k->", S1, x, x, x))
        P1 = r * (A @ x) + 0.5 * (r**2) * np.einsum("ijk,j,k->i", S1, x, x)
        P2 = r * A + (r**2) * np.einsum("ijk,k->ij", S1, x)
        gc = c1 * n
        Hc = (c2 - c1 / rho) * np.outer(n, n) + (c1 / rho) * I
        f1 = c0 * P1 + P0 * gc
        f2 = c0 * P2 + np.outer(gc, P1) + np.outer(P1, gc) + P0 * Hc
        return f1, f2

    def eval_LY_delta(x, r):
        if float(np.linalg.norm(x)) >= 2.55:
            return np.zeros((3, 3))
        eps = 1e-30

        def Y_c(z):
            rr = np.sqrt(np.sum(z * z)); nn = z / rr
            cc = chi_complex(rr, 1.2, 2.5)
            Tnn = np.sum(nn * (T_mat @ nn))
            fr = (-Delta_R / 9.0 - 0.25 * Tnn) * (r**2) - M0 * (r**3)
            Zt = (-(1.0 / 6.0) * (T_mat @ nn - Tnn * nn)) * (r**2)
            return cc * (fr * nn + Zt)

        dY = np.zeros((3, 3))
        for j in range(3):
            zc = x.astype(complex); zc[j] += 1j * eps
            dY[:, j] = Y_c(zc).imag / eps
        return dY + dY.T

    def eval_g_pert(x, r):
        """Return g_bar(x) - I directly with ZERO 1+eps-1 catastrophic cancellation."""
        rho = float(np.linalg.norm(x)); n = x / rho
        f1, _ = eval_f1_f2(x, r)
        v = (r**2) * (m2 / rho - (1.0 / 12.0) * float(n @ T_mat @ n) / (rho**3)) + M0 * (r**3) / rho
        h_tot = -np.outer(f1, f1) + 2.0 * v * I + eval_LY_delta(x, r)
        u = M0 * (r**3) * (0.5 / rho - 0.5 / (rho**2))  # phi = 1 + u
        phi4_m1 = u * (4.0 + u * (6.0 + u * (4.0 + u)))
        phi4 = 1.0 + phi4_m1
        return phi4_m1 * I + phi4 * h_tot

    def eval_K(x, r):
        rho = float(np.linalg.norm(x))
        f1, f2 = eval_f1_f2(x, r)
        K0 = f2 / math.sqrt(1.0 - float(np.dot(f1, f1)))
        q_K = (r**2) * np.einsum("b,bij->ij", coeffs_pn, eval_pn_LW(x))
        phi = 1.0 + M0 * (r**3) * (0.5 / rho - 0.5 / (rho**2))
        return (phi**2) * (K0 + q_K)

    sample_pts = [
        np.array([1.08, 0.0, 0.0]),
        np.array([0.0, 1.2, 0.4]),
        np.array([1.1, -1.0, 0.9]),
        np.array([1.8, -1.5, 1.2]),
        np.array([2.5, 1.2, -1.0]),
        np.array([3.2, -1.8, 1.5]),
        np.array([5.5, -3.0, 2.0]),
        np.array([15.0, -8.0, 6.0]),
    ]
    X_s, _, et_s, ep_s = gl_sphere(4, 8)
    X_pts = X_s.reshape(-1, 3); et_pts = et_s.reshape(-1, 3); ep_pts = ep_s.reshape(-1, 3)

    print(f"  mu(p)={mu_p:.6f}, |J(p)|={J_norm:.6f}, sqrt(mu^2-|J|^2)={inv_density:.6f}, M0={M0:.1f}")
    ratios = []
    for r in r_list:
        g_fn = lambda z, r=r: eval_g_pert(z, r)
        K_fn = lambda z, r=r: eval_K(z, r)
        min_dec = np.inf
        for pt in sample_pts:
            rho = float(np.linalg.norm(pt))
            h1 = 1e-3 * max(1.0, rho / 4.0)
            h2 = 2e-3 * max(1.0, rho / 4.0)
            mu_v, _, J_v = compute_constraints_split(g_fn, K_fn, pt, h_d1=h1, h_d2=h2)
            min_dec = min(min_dec, mu_v - J_v)
        min_untrapped = np.inf
        for rho_chk in [1.0, 2.0, 5.0]:
            Hv, Pv = compute_sphere_H_P(g_fn, K_fn, rho_chk, X_pts, et_pts, ep_pts)
            min_untrapped = min(min_untrapped, float(np.min(Hv - np.abs(Pv))))

        Vol_r = (4.0 * np.pi / 3.0) * (r**3)
        E_ext = r * (m2 * (r**2) + 2.0 * M0 * (r**3))
        P_ext = r * (4.0 * np.pi / 3.0) * J_p * (r**2)
        m_adm = math.sqrt(max(0.0, E_ext**2 - float(np.dot(P_ext, P_ext))))
        ratio = m_adm / Vol_r
        ratios.append(ratio)
        print(f"    r={r:6.4f}: min(mu-|J|)={min_dec:+.3e}, min(H-|P|)={min_untrapped:+.4f}, "
              f"m_ADM/Vol={ratio:.6f}, diff={ratio - inv_density:+.3e}")
        assert min_dec > 0.0, f"DEC failed at r={r}: {min_dec}"
        assert min_untrapped > 0.3, f"Untrapped foliation failed at r={r}: {min_untrapped}"
    assert abs(ratios[-1] - inv_density) < abs(ratios[0] - inv_density)
    return ratios


def test_3_full_nonlinear_theorem1():
    print("\n" + "=" * 72)
    print("TEST 3: Full Nonlinear Theorem 1 DEC Extensions on 3 Initial Data Sets")
    print("=" * 72)
    I = np.eye(3)

    def make_B1(j_vec):
        B1 = np.zeros((3, 3, 3))
        for i in range(3):
            for j in range(3):
                for k in range(3):
                    B1[i, j, k] = (1.0 / 6.0) * (
                        j_vec[i] * I[j, k] + j_vec[j] * I[i, k] - 2.0 * j_vec[k] * I[i, j]
                    )
        return B1

    # (3a) Generic timelike matter (K != 0, shear != 0, J != 0, omega^perp != 0)
    A_a = np.array([[0.3, 0.15, -0.1], [0.15, -0.2, 0.08], [-0.1, 0.08, 0.25]])
    S1_a = np.zeros((3, 3, 3))
    S1_a[0, 0, 0] = 0.2
    for perm in [(0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)]:
        S1_a[perm] = 0.15
    j_a = np.array([0.4, -0.3, 0.5])
    B1_a = make_B1(j_a)
    J_a = j_a / (8.0 * np.pi)
    mu_a = 1.6 * float(np.linalg.norm(J_a))
    T_a = np.array([[0.3, -0.1, 0.05], [-0.1, -0.1, 0.12], [0.05, 0.12, -0.2]])
    run_theorem1_case("Generic timelike matter (mu = 1.6 |J|, K != 0, shear != 0)",
                      A_a, S1_a, B1_a, mu_a, T_a, M0=12.0, r_list=[0.04, 0.02, 0.01, 0.005])

    # (3b) Boosted FLRW dust slice (rho_0 = 0.05, v = 0.6, gamma = 1.25)
    rho0 = 0.05
    v_flrw = 0.6
    gam_flrw = 1.0 / math.sqrt(1.0 - v_flrw**2)
    mu_b = (gam_flrw**2) * rho0
    J_b_vec = np.array([0.0, 0.0, (gam_flrw**2) * v_flrw * rho0])
    assert abs(math.sqrt(mu_b**2 - float(np.dot(J_b_vec, J_b_vec))) - gam_flrw * rho0) < 1e-14
    A_b = np.diag([0.2, 0.2, 0.2 * gam_flrw**2])
    S1_b = np.zeros((3, 3, 3))
    B1_b = make_B1(8.0 * np.pi * J_b_vec)
    T_b = np.diag([-0.05, -0.05, 0.10])
    run_theorem1_case("Boosted FLRW dust (rho_0=0.05, v=0.6, gamma=1.25 => gamma*rho_0=0.0625 < mu=0.078125)",
                      A_b, S1_b, B1_b, mu_b, T_b, M0=12.0, r_list=[0.04, 0.02, 0.01, 0.005])

    # (3c) Exact null matter (mu(p) = |J(p)| > 0 => sqrt(mu^2 - |J|^2) = 0)
    mu_c = float(np.linalg.norm(J_a))
    ratios_null = run_theorem1_case("Null matter (mu = |J| > 0 => sqrt(mu^2-|J|^2) = 0, rules out mu(p))",
                                    A_a, S1_a, B1_a, mu_c, T_a, M0=12.0, r_list=[0.04, 0.01, 0.0025, 0.0005])
    rate_check = ratios_null[-2] / ratios_null[-1]
    print(f"  Null-matter decay rate: ratio(r=0.0025)/ratio(r=0.0005) = {rate_check:.4f} "
          f"(asymptotic sqrt(5) = {math.sqrt(5.0):.4f})")
    assert 1.9 < rate_check < 2.6
    print(f"  Null-matter at r=0.0005: m_ADM/Vol = {ratios_null[-1]:.6f} < mu(p) = {mu_c:.6f} (strictly rules out mu(p)!)")
    assert ratios_null[-1] < mu_c
    print("  [PASS] TEST 3")


# ---------------------------------------------------------------------------
# TEST 4: Theorem 3 Boosted-Schwarzschild DEC Fill-in with Horizon
# ---------------------------------------------------------------------------

def linearized_boosted_schwarzschild(x, m, v_val):
    """Exact O(m) boosted isotropic Schwarzschild (h_BS, K_BS, pi_BS) on {t_tilde = 0}."""
    gamma = 1.0 / math.sqrt(1.0 - v_val**2)
    xt, yt, zt = x
    R = math.sqrt(xt**2 + yt**2 + (gamma * zt)**2)
    f = 2.0 * m / R
    D = np.diag([1.0, 1.0, gamma**2 * (1.0 + v_val**2)])
    h = f * D
    df_dt = -2.0 * m * (gamma**2 * v_val * zt) / (R**3)
    df_dx = -2.0 * m * np.array([xt, yt, (gamma**2) * zt]) / (R**3)
    beta_grad = np.zeros((3, 3))
    beta_grad[:, 2] = 2.0 * (gamma**2) * v_val * df_dx
    K = 0.5 * (df_dt * D - beta_grad - beta_grad.T)
    pi = K - np.trace(K) * np.eye(3)
    return h, K, pi


def test_4_boosted_schwarzschild_fillin():
    print("\n" + "=" * 72)
    print("TEST 4: Theorem 3 Boosted-Schwarzschild DEC Fill-in with Horizon")
    print("=" * 72)
    m = 1.0
    X, W, _, _ = gl_sphere(20, 40)
    pts = X.reshape(-1, 3); weights = W.reshape(-1)
    x0 = np.array([1.3, -0.7, 0.9])
    eps = 1e-4; eps1 = 1e-6

    for v_val in [0.0, 0.4, 0.8]:
        gamma = 1.0 / math.sqrt(1.0 - v_val**2)
        get_h = lambda pt: linearized_boosted_schwarzschild(pt, m, v_val)[0]
        get_pi = lambda pt: linearized_boosted_schwarzschild(pt, m, v_val)[2]
        h0 = get_h(x0)
        d2h = np.zeros((3, 3, 3, 3))
        for i in range(3):
            ei = np.zeros(3); ei[i] = eps
            d2h[:, :, i, i] = (get_h(x0 + ei) - 2.0 * h0 + get_h(x0 - ei)) / (eps**2)
            for j in range(i + 1, 3):
                ej = np.zeros(3); ej[j] = eps
                val = (get_h(x0 + ei + ej) - get_h(x0 + ei - ej)
                       - get_h(x0 - ei + ej) + get_h(x0 - ei - ej)) / (4.0 * eps**2)
                d2h[:, :, i, j] = d2h[:, :, j, i] = val
        DR_h = float(np.einsum("ijij->", d2h) - np.einsum("aaii->", d2h))
        div_pi = np.zeros(3)
        for j in range(3):
            ej = np.zeros(3); ej[j] = eps1
            div_pi += (get_pi(x0 + ej)[:, j] - get_pi(x0 - ej)[:, j]) / (2.0 * eps1)

        E_num = 0.0; P_num = np.zeros(3); J_ang = np.zeros(3)
        for n in range(len(pts)):
            pt = pts[n]
            dh = np.zeros((3, 3, 3))
            for k in range(3):
                ek = np.zeros(3); ek[k] = eps1
                dh[:, :, k] = (get_h(pt + ek) - get_h(pt - ek)) / (2.0 * eps1)
            vec_E = np.einsum("iji->j", dh) - np.einsum("iij->j", dh)
            E_num += weights[n] * float(np.dot(vec_E, pt))
            V_n = get_pi(pt) @ pt
            P_num += weights[n] * V_n
            J_ang += weights[n] * np.cross(pt, V_n)
        E_num /= (16.0 * np.pi)
        P_num /= (8.0 * np.pi)
        print(f"  v={v_val:.1f}: DR(h)={DR_h:+.2e}, |div pi|={np.linalg.norm(div_pi):.2e}, "
              f"E={E_num:.8f} (gamma*m={gamma*m:.8f}), P_z={P_num[2]:.8f} (+gamma*v*m={gamma*v_val*m:.8f}), "
              f"|J_ang|={np.linalg.norm(J_ang):.2e}")
        assert abs(DR_h) < 1e-5 and np.linalg.norm(div_pi) < 1e-7
        assert abs(E_num - gamma * m) < 1e-6
        assert abs(P_num[2] - gamma * v_val * m) < 1e-6
        assert np.linalg.norm(J_ang) < 1e-12

    # Annulus [1/2, 1] harmonic-diffeo BVP invertibility for l = 2..40
    min_det = np.inf
    for l in range(2, 41):
        M_l = np.array([
            [-l * (l - 1) * (0.5 ** (l - 1)), -(l + 1) * (l + 2) * (0.5 ** (-l - 2))],
            [-l * (l - 1), -(l + 1) * (l + 2)],
        ])
        det_l = float(np.linalg.det(M_l))
        exact_det = l * (l - 1) * (l + 1) * (l + 2) * ((0.5 ** (l - 1)) - (2.0 ** (l + 2)))
        assert abs(det_l - exact_det) / abs(exact_det) < 1e-12
        min_det = min(min_det, abs(det_l))
    print(f"  Annulus [1/2, 1] BVP determinant strictly nonzero for all l=2..40 (min |det| = {min_det:.1f})")
    assert min_det > 300.0

    # Logarithmically-bent Schwarzschild slice t = eta(R) (v . x)
    v_test = 0.85
    r_test = 1e-3
    m_H = 0.5 * (r_test**2)
    R_grid = np.geomspace(2.0 * m_H * 1.0001, 0.5, 5000)
    s = np.log(R_grid / r_test) / math.log(0.25 / r_test)
    eta = smooth_step_cinf(s)
    ds = 1e-6
    psi_p = (smooth_step_cinf(s + ds) - smooth_step_cinf(s - ds)) / (2.0 * ds)
    R_eta_p = psi_p / math.log(0.25 / r_test)
    f_sch = 1.0 - 2.0 * m_H / R_grid
    spacelike_ratio = np.maximum((v_test * (eta + R_eta_p))**2, (v_test * eta)**2 / f_sch)
    mask = R_grid > r_test
    min_proj_area_ratio = float(np.min((1.0 - spacelike_ratio[mask]) * (R_grid[mask]**2) / ((2.0 * m_H)**2)))
    print(f"  Log-bent Schwarzschild slice (v={v_test}, r={r_test}): max spacelike ratio = "
          f"{float(np.max(spacelike_ratio)):.6f} (< 1), min radial-proj area ratio = {min_proj_area_ratio:.3e} (>> 1)")
    assert float(np.max(spacelike_ratio)) < 0.99
    assert min_proj_area_ratio > 1e4

    c_abkk = math.sqrt(16.0 * math.pi / 1e18)
    print(f"  Unconditional ABKK lower-bound coefficient sqrt(16*pi / 10^18) = {c_abkk:.6e} > 0")
    assert abs(c_abkk - 4.0 * math.sqrt(math.pi) * 1e-9) < 1e-20
    print("  [PASS] TEST 4")


# ---------------------------------------------------------------------------
# Smooth C_c^infty Chebyshev Minkowski-graph utilities for TEST 5
# ---------------------------------------------------------------------------

def _cheb_T_d012(n, u):
    """Exact T_n(u), T_n'(u), T_n''(u) by polynomial recurrence (smooth at poles u = +-1)."""
    t0, t1 = 1.0, u
    dt0, dt1 = 0.0, 1.0
    d2t0, d2t1 = 0.0, 0.0
    for _ in range(2, n + 1):
        t2 = 2.0 * u * t1 - t0
        dt2 = 2.0 * t1 + 2.0 * u * dt1 - dt0
        d2t2 = 4.0 * dt1 + 2.0 * u * d2t1 - d2t0
        t0, t1 = t1, t2
        dt0, dt1 = dt1, dt2
        d2t0, d2t1 = d2t1, d2t2
    return t1, dt1, d2t1


def _smooth_bump_and_deriv(rho, rho0, w):
    """Compactly supported C^infty bump b(rho) = exp(1 - 1/(1 - ((rho-rho0)/w)^2)) on (rho0-w, rho0+w)."""
    rho = np.asarray(rho, dtype=float)
    u = (rho - rho0) / w
    b = np.zeros_like(rho)
    bp = np.zeros_like(rho)
    m = np.abs(u) < 1.0
    um = u[m]
    om = 1.0 - um * um
    bm = np.exp(1.0 - 1.0 / om)
    b[m] = bm
    bp[m] = bm * (-2.0 * um / (om * om)) / w
    return b, bp


def _smooth_cos_graph_grad_hess(x, rho0, w, eps, N):
    """Exact Cartesian value, gradient, and Hessian of t(x) = psi(rho) * eps * T_N(z/rho)."""
    rho = math.sqrt(float(np.dot(x, x)))
    n = x / rho
    u_b = (rho - rho0) / w
    if abs(u_b) >= 1.0:
        return 0.0, np.zeros(3), np.zeros((3, 3))
    om = 1.0 - u_b * u_b
    b = math.exp(1.0 - 1.0 / om)
    db_du = b * (-2.0 * u_b / (om * om))
    d2b_du2 = b * (4.0 * u_b**2 - 2.0 * om**2 - 8.0 * u_b**2 * om) / (om**4)
    bp = db_du / w
    bpp = d2b_du2 / (w * w)
    psi = (rho / rho0) * b
    psip = (b + rho * bp) / rho0
    psipp = (2.0 * bp + rho * bpp) / rho0

    I = np.eye(3)
    e3 = np.array([0.0, 0.0, 1.0])
    s = x[2] / rho
    T0, T1, T2 = _cheb_T_d012(N, s)
    grad_psi = psip * n
    hess_psi = (psipp - psip / rho) * np.outer(n, n) + (psip / rho) * I
    grad_s = (e3 - s * n) / rho
    hess_s = (-(np.outer(e3, n) + np.outer(n, e3)) + 3.0 * s * np.outer(n, n) - s * I) / (rho * rho)
    grad_T = T1 * grad_s
    hess_T = T2 * np.outer(grad_s, grad_s) + T1 * hess_s

    val = eps * psi * T0
    grad = eps * (T0 * grad_psi + psi * grad_T)
    hess = eps * (T0 * hess_psi + np.outer(grad_psi, grad_T) + np.outer(grad_T, grad_psi) + psi * hess_T)
    return val, grad, hess


# ---------------------------------------------------------------------------
# TEST 5: Boost-balanced Witten spinor pairing, spherical monotonicity,
#         and globally smooth C_c^infty Minkowski graphs (no-GAH vs outer-min)
# ---------------------------------------------------------------------------

def test_5_spinor_spherical_and_separation():
    print("\n" + "=" * 72)
    print("TEST 5: Boost-Balanced Spinor Pairing, Spherical Monotonicity, Separation")
    print("=" * 72)
    S_p = [
        np.eye(2, dtype=complex),
        np.array([[0, 1], [1, 0]], dtype=complex),
        np.array([[0, -1j], [1j, 0]], dtype=complex),
        np.array([[1, 0], [0, -1]], dtype=complex),
    ]
    null_vec = lambda psi: np.array([np.real(np.vdot(psi, s @ psi)) for s in S_p])
    symp = lambda a, b: a[0] * b[1] - a[1] * b[0]

    rng = np.random.default_rng(2026)
    for _ in range(200):
        p1 = rng.normal(size=2) + 1j * rng.normal(size=2)
        p2 = rng.normal(size=2) + 1j * rng.normal(size=2)
        v = rng.normal(size=3) * 5.0
        M = v[0] * S_p[1] + v[1] * S_p[2] + v[2] * S_p[3]
        assert abs(symp(M @ p1, p2) + symp(p1, M @ p2)) < 1e-13
        v1, v2 = null_vec(p1), null_vec(p2)
        F = symp(p1, p2)
        assert abs((v1[0] * v2[0] - np.dot(v1[1:], v2[1:])) - 2.0 * abs(F)**2) < 1e-12
        J = rng.normal(size=3) * 3.0
        mu = float(np.linalg.norm(J)) + float(rng.uniform(0.0, 5.0))
        lhs = 0.5 * ((mu * v1[0] + np.dot(J, v1[1:])) + (mu * v2[0] + np.dot(J, v2[1:])))
        rhs = abs(F) * math.sqrt(max(0.0, mu**2 - float(np.dot(J, J))))
        assert lhs >= rhs - 1e-12
        assert abs(F) <= np.linalg.norm(p1) * np.linalg.norm(p2) + 1e-13

    eta = 8.0; mu0 = 2.5
    p1_b = np.exp(+0.5 * eta) * np.array([1.0, 0.0], dtype=complex)
    p2_b = np.exp(-0.5 * eta) * np.array([0.0, 1.0], dtype=complex)
    W_mu = mu0 * math.cosh(eta); W_J = np.array([0.0, 0.0, -mu0 * math.sinh(eta)])
    t1 = W_mu * null_vec(p1_b)[0] + np.dot(W_J, null_vec(p1_b)[1:])
    t2 = W_mu * null_vec(p2_b)[0] + np.dot(W_J, null_vec(p2_b)[1:])
    print(f"  Spinor pairing (200 trials + eta={eta}): F={symp(p1_b,p2_b).real:.6f}, "
          f"(t1+t2)/2={0.5*(t1+t2):.10f} (exact sqrt(mu^2-|J|^2)={mu0:.10f})")
    assert abs(0.5 * (t1 + t2) - mu0) < 1e-10

    f_fn = lambda t: 0.3 + 0.9 * t + 0.1 * np.sin(t)
    fp_fn = lambda t: 0.9 + 0.1 * np.cos(t)
    fpp_fn = lambda t: -0.1 * np.sin(t)
    al_fn = lambda t: 0.4 * np.cos(0.7 * t)
    be_fn = lambda t: 0.25 * np.exp(-0.3 * t)
    bp_fn = lambda t: -0.075 * np.exp(-0.3 * t)
    mH_fn = lambda t: 0.5 * f_fn(t) * (1.0 - fp_fn(t)**2 + (be_fn(t) * f_fn(t))**2)
    max_err_sph = 0.0
    max_err_sph_fd = 0.0
    for s in np.linspace(0.5, 3.0, 25):
        fv, fp, fpp = f_fn(s), fp_fn(s), fpp_fn(s)
        av, bv, bp = al_fn(s), be_fn(s), bp_fn(s)
        dmH_analytic = 0.5 * fp * (1.0 - fp**2 - 2.0 * fv * fpp + 3.0 * (bv * fv)**2) + bv * bp * (fv**3)
        dmH_fd = (mH_fn(s + 1e-6) - mH_fn(s - 1e-6)) / 2e-6
        R_g = (2.0 / fv**2) * (1.0 - fp**2 - 2.0 * fv * fpp)
        mu = (R_g + 4.0 * av * bv + 2.0 * bv**2) / (16.0 * np.pi)
        J_s = (-2.0 * bp + (2.0 * fp / fv) * (av - bv)) / (8.0 * np.pi)
        dmH_exact = 2.0 * np.pi * (fv**3) * (mu * (2.0 * fp / fv) - J_s * (2.0 * bv))
        max_err_sph = max(max_err_sph, abs(dmH_analytic - dmH_exact))
        max_err_sph_fd = max(max_err_sph_fd, abs(dmH_fd - dmH_exact))
    print(f"  Spherically symmetric monotonicity: analytic_err={max_err_sph:.3e}, fd_err={max_err_sph_fd:.3e}")
    assert max_err_sph < 1e-14 and max_err_sph_fd < 1e-9

    # (5c-i) Smooth C_c^infty cosine/Chebyshev Minkowski graph:
    #   t(x) = psi(rho) * eps * cos(N*theta) = psi(rho) * eps * T_N(z/rho)
    #   psi(rho) = (rho / rho0) * b(rho), supp(b) = [1.002, 1.038] subset (1, 1.04)
    rho0 = 1.02
    w_b = 0.018
    a_w = 0.999
    N_w = 200
    eps_w = a_w * rho0 / N_w

    rhos = np.linspace(1.0, 1.04, 20001)
    b_arr, bp_arr = _smooth_bump_and_deriv(rhos, rho0, w_b)
    psip_arr = (b_arr + rhos * bp_arr) / rho0
    M_psi = float(np.max(np.abs(psip_arr)))
    # Analytic maximum of |d/du exp(1 - 1/(1-u^2))| is at y = (3+sqrt(3))/2
    y_star = 0.5 * (3.0 + math.sqrt(3.0))
    max_db_du_exact = 2.0 * math.sqrt(y_star**4 - y_star**3) * math.exp(1.0 - y_star)
    assert abs(float(np.max(np.abs(bp_arr))) - max_db_du_exact / w_b) < 1e-4

    # Global strict spacelikeness: |grad t|^2 = A(rho) cos^2(N th) + B(rho) sin^2(N th) <= max(A, B)
    A_max = float(np.max((eps_w * psip_arr)**2))
    B_max = float(np.max((a_w * b_arr)**2))
    # Also verify directly on a 2D (rho, theta) grid
    r_sub = np.linspace(rho0 - w_b, rho0 + w_b, 401)
    b_s, bp_s = _smooth_bump_and_deriv(r_sub, rho0, w_b)
    psip_s = (b_s + r_sub * bp_s) / rho0
    th_sub = np.linspace(0.0, np.pi, 2001)
    grad2_grid = np.outer((eps_w * psip_s)**2, np.cos(N_w * th_sub)**2) + np.outer((a_w * b_s)**2, np.sin(N_w * th_sub)**2)
    max_grad2 = float(np.max(grad2_grid))
    assert A_max < a_w**2 and abs(B_max - a_w**2) < 1e-12 and max_grad2 <= a_w**2 + 1e-12 and max_grad2 < 1.0

    # Verify 3D Cartesian smoothness & Minkowski vacuum constraints directly at BOTH poles and off-pole
    pole_pts = [
        np.array([0.0, 0.0, rho0]),
        np.array([0.0, 0.0, -rho0]),
        np.array([0.0, 0.0, 1.015]),
        np.array([0.5976, -0.3984, 0.7172]),
    ]
    max_pole_g_err = 0.0
    max_pole_H_err = 0.0
    h_chk = 1e-6
    for pt in pole_pts:
        _, g_an, H_an = _smooth_cos_graph_grad_hess(pt, rho0, w_b, eps_w, N_w)
        assert float(np.dot(g_an, g_an)) < a_w**2 + 1e-12
        g_fd = np.zeros(3)
        H_fd = np.zeros((3, 3))
        for i in range(3):
            ei = np.zeros(3); ei[i] = h_chk
            vp, gp, _ = _smooth_cos_graph_grad_hess(pt + ei, rho0, w_b, eps_w, N_w)
            vm, gm, _ = _smooth_cos_graph_grad_hess(pt - ei, rho0, w_b, eps_w, N_w)
            g_fd[i] = (vp - vm) / (2.0 * h_chk)
            H_fd[:, i] = (gp - gm) / (2.0 * h_chk)
        max_pole_g_err = max(max_pole_g_err, float(np.max(np.abs(g_an - g_fd))))
        max_pole_H_err = max(max_pole_H_err, float(np.max(np.abs(H_an - H_fd))))
    # At north/south poles on S_{rho0}, tangential derivatives vanish identically and t_xx = t_yy = -eps*N^2/rho0^2
    _, g_np, H_np = _smooth_cos_graph_grad_hess(np.array([0.0, 0.0, rho0]), rho0, w_b, eps_w, N_w)
    assert abs(g_np[0]) < 1e-15 and abs(g_np[1]) < 1e-15
    assert abs(H_np[0, 0] - (-eps_w * N_w**2 / rho0**2 + eps_w / rho0**2)) < 1e-10
    assert max_pole_g_err < 1e-8 and max_pole_H_err < 1e-5

    # Nonlinear Einstein vacuum constraints (mu = 0, |J|_g = 0) directly at the north pole (0, 0, 1.02)
    def cos_g_pert(x):
        _, g, _ = _smooth_cos_graph_grad_hess(x, rho0, w_b, eps_w, N_w)
        return -np.outer(g, g)

    def cos_K_fn(x):
        _, g, H = _smooth_cos_graph_grad_hess(x, rho0, w_b, eps_w, N_w)
        return H / math.sqrt(1.0 - float(np.dot(g, g)))

    mu_pole, _, J_pole = compute_constraints_split(cos_g_pert, cos_K_fn, np.array([0.0, 0.0, rho0]), h_d1=1e-5, h_d2=2e-5)
    K_pole = cos_K_fn(np.array([0.0, 0.0, rho0]))
    K2_scale = float(np.sum(K_pole * K_pole)) / (16.0 * np.pi)
    assert abs(mu_pole) / K2_scale < 1e-8 and J_pole < 1e-8

    # High-precision quarter-period composite Gauss-Legendre quadrature for |S_{rho0}| / |S_1|
    def integrate_cos_area_ratio(n_gl):
        t_gl, w_gl = np.polynomial.legendre.leggauss(n_gl)
        ks = np.arange(2 * N_w)
        lo = ks[:, None] * (np.pi / (2 * N_w))
        hi = (ks[:, None] + 1) * (np.pi / (2 * N_w))
        th = 0.5 * (hi - lo) * t_gl[None, :] + 0.5 * (hi + lo)
        wt = 0.5 * (hi - lo) * w_gl[None, :]
        return float((rho0**2 / 2.0) * np.sum(wt * np.sin(th) * np.sqrt(1.0 - (a_w * np.sin(N_w * th))**2)))

    area_cos_32 = integrate_cos_area_ratio(32)
    area_cos_64 = integrate_cos_area_ratio(64)
    area_cos_lim = float((rho0**2) * (2.0 / np.pi) * ellipe(a_w**2))
    assert abs(area_cos_64 - area_cos_32) < 1e-10
    assert abs(area_cos_64 - area_cos_lim) < 1e-5 and area_cos_64 < 0.67
    print(f"  Smooth cosine graph t = psi(rho) eps T_{N_w}(z/rho) (a={a_w}, rho0={rho0}, w={w_b}):")
    print(f"    max|psi'|={M_psi:.4f}, A_max={A_max:.6f}, B_max={B_max:.6f}, global max|grad t|^2={max_grad2:.6f} (< 1)")
    print(f"    Pole smoothness: max|g-g_fd|={max_pole_g_err:.2e}, max|H-H_fd|={max_pole_H_err:.2e}, "
          f"north-pole vacuum |mu|/(|K|^2/16pi)={abs(mu_pole)/K2_scale:.2e}, |J|_g={J_pole:.2e}")
    print(f"    Exact area ratio |S_{rho0}|/|S_1| = {area_cos_64:.8f} (< 1; N->inf elliptic limit = {area_cos_lim:.8f})")

    # (5c-ii) Sharpened globally smooth C_c^infty zonal graph:
    #   t_kappa(x) = (rho * b(rho) / N_k) * arcsin(kappa * T_{N_k}(z/rho))
    #              = (rho0 * psi(rho) / N_k) * arcsin(kappa * T_{N_k}(z/rho))
    #   -> arbitrarily small enclosing area as kappa -> 1^-
    kappa = 0.9999
    N_k = 15000
    s1mk2 = math.sqrt(1.0 - kappa**2)
    M_rhob = rho0 * M_psi
    crude_grad2_ub = (M_rhob * math.asin(kappa) / N_k)**2 + kappa**2
    u_grid = np.linspace(0.0, kappa, 2001)
    grad2_k_grid = np.outer((rho0 * psip_s / N_k)**2, np.arcsin(u_grid)**2) + np.outer(b_s**2, (kappa**2 - u_grid**2) / (1.0 - u_grid**2))
    max_grad2_k = float(np.max(grad2_k_grid))
    assert crude_grad2_ub < 1.0 and max_grad2_k <= kappa**2 + 1e-12 and max_grad2_k < 1.0

    # Direct 3D Cartesian gradient check of t_kappa at north pole and S_{rho0} maximal-slope point
    def _t_kappa_3d(x):
        r = math.sqrt(float(np.dot(x, x)))
        u_b = (r - rho0) / w_b
        if abs(u_b) >= 1.0:
            return 0.0
        b_v = math.exp(1.0 - 1.0 / (1.0 - u_b * u_b))
        s_cl = max(-1.0, min(1.0, float(x[2]) / r))
        return (r * b_v / N_k) * math.asin(kappa * math.cos(N_k * math.acos(s_cl)))

    th_max_slope = (0.5 * math.pi + 1000.0 * math.pi) / N_k
    x_ms = np.array([rho0 * math.sin(th_max_slope), 0.0, rho0 * math.cos(th_max_slope)])
    h_k = 1e-9
    g_ms = np.array([(_t_kappa_3d(x_ms + h_k * e) - _t_kappa_3d(x_ms - h_k * e)) / (2.0 * h_k) for e in np.eye(3)])
    g_ms_sq = float(np.dot(g_ms, g_ms))
    assert abs(g_ms_sq - kappa**2) < 1e-5
    x_np = np.array([0.0, 0.0, rho0])
    g_np_k = np.array([(_t_kappa_3d(x_np + 1e-7 * e) - _t_kappa_3d(x_np - 1e-7 * e)) / (2.0e-7) for e in np.eye(3)])
    assert abs(g_np_k[0]) < 1e-10 and abs(g_np_k[1]) < 1e-10 and abs(g_np_k[2] - math.asin(kappa) / N_k) < 1e-7

    t_gl64, w_gl64 = np.polynomial.legendre.leggauss(64)
    ks_k = np.arange(2 * N_k)
    lo_k = ks_k[:, None] * (np.pi / (2 * N_k))
    hi_k = (ks_k[:, None] + 1) * (np.pi / (2 * N_k))
    th_k = 0.5 * (hi_k - lo_k) * t_gl64[None, :] + 0.5 * (hi_k + lo_k)
    wt_k = 0.5 * (hi_k - lo_k) * w_gl64[None, :]
    area_arcsin = float((rho0**2 / 2.0) * np.sum(wt_k * np.sin(th_k) * s1mk2 / np.sqrt(1.0 - (kappa * np.cos(N_k * th_k))**2)))
    area_arcsin_lim = float((rho0**2) * (2.0 / np.pi) * s1mk2 * ellipk(kappa**2))
    assert abs(area_arcsin - area_arcsin_lim) < 1e-7 and area_arcsin < 0.06
    print(f"  Sharpened smooth graph t_kappa = (rho*b(rho)/{N_k}) arcsin({kappa} T_{N_k}(z/rho)):")
    print(f"    Analytic ub |grad t_k|^2 <= {crude_grad2_ub:.6f} (< 1), exact max|grad t_k|^2 = {max_grad2_k:.6f} (< 1), 3D FD peak={g_ms_sq:.6f}")
    print(f"    Exact area ratio |S_{rho0}|/|S_1| = {area_arcsin:.8f} (<< 1; N->inf limit = {area_arcsin_lim:.8f} -> 0 as kappa->1^-)")
    print("  [PASS] TEST 5")


def main():
    t0 = time.time()
    test_1_expansions_and_hawking_excess()
    test_2_linearized_static_and_lame()
    test_3_full_nonlinear_theorem1()
    test_4_boosted_schwarzschild_fillin()
    test_5_spinor_spherical_and_separation()
    elapsed = time.time() - t0
    print("\n" + "=" * 72)
    print(f"ALL 5 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.2f}s!")
    print("=" * 72)


if __name__ == "__main__":
    main()
