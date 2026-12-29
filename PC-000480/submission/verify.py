#!/usr/bin/env python3
"""
Verification script for PC-000480:
Spinon Fermi surface and criticality at a two-dimensional Mott transition.

Reproduces and verifies all analytical and numerical results reported in SOLUTION.md
using only Python stdlib, numpy, and scipy (zero network access).
"""

import math
import time
import numpy as np
from scipy import integrate, special
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq


# Fundamental dimensionless constants (hbar = k_B = e = 1)
THETA_LARGE_N = 2.0 * math.log((1.0 + math.sqrt(5.0)) / 2.0)  # 2 ln(phi) = 0.9624236501...
L0 = (math.pi ** 2) / 3.0                                      # Fermi-liquid Lorenz number (k_B/e)^2
R_K_KOHM = 25.81280745                                         # h / e^2 in kOhm

# Published 3D O(2) conformal bootstrap data: Chester et al., JHEP 06 (2020) 142 (arXiv:1912.03324)
DELTA_PHI_CB = 0.519088
DELTA_S_CB = 1.51136
CJ_RATIO_CB = 0.904395
TWO_PI_SIGMA_INF_CB = 0.355155
SIGMA_INF_CB = TWO_PI_SIGMA_INF_CB / (2.0 * math.pi)           # e^2 / hbar
SIGMA_INF_LARGE_N = 1.0 / 16.0                                 # e^2 / hbar


def n_bose(e):
    return 1.0 / np.expm1(np.minimum(e, 500.0))


# =============================================================================
# Quadrature nodes (module-level for speed and determinism)
# =============================================================================
_XG24, _WG24 = np.polynomial.legendre.leggauss(24)
_PHI24 = 0.5 * math.pi * _XG24
_WPHI24 = 0.5 * math.pi * _WG24
_SINPHI24 = np.sin(_PHI24)
_TI24 = 5.0 * (_XG24 + 1.0)
_WTI24 = 5.0 * _WG24
_COSHTI24 = np.cosh(_TI24)

_TH24 = 0.5 * math.pi * (_XG24 + 1.0)
_WTH24 = 0.5 * _WG24
_COSTH24 = np.cos(_TH24)

_XG48, _WG48 = np.polynomial.legendre.leggauss(48)
_X01_48 = 0.5 * (_XG48 + 1.0)
_W01_48 = 0.5 * _WG48
_X1MX_48 = _X01_48 * (1.0 - _X01_48)


# =============================================================================
# SECTION 1: Exact static current polarization Pi_b^j(0, q) in d=2 and d=3-eps
# =============================================================================
def Pi_b_j_2d_vec(q, m=THETA_LARGE_N):
    """Exact cancellation-free closed-form static current polarization in d=2 (T=1) for 1 complex scalar."""
    q = np.asarray(q, dtype=float)
    q2 = _X1MX_48[None, :] * (q[:, None] ** 2)
    M = np.sqrt(m * m + q2)
    dM = q2 / (M + m)
    # log((1 - e^{-M})/(1 - e^{-m})) = log(1 + e^{-m}*(1 - e^{-dM})/(1 - e^{-m}))
    log_ratio = np.log1p(math.exp(-m) * (-np.expm1(-dM)) / (-math.expm1(-m)))
    integrand = 0.5 * dM + log_ratio
    return (integrand @ _W01_48) / math.pi


def F_a_2d_vec(p_arr, m=THETA_LARGE_N):
    """One-loop static gauge-field scattering rate F_a(p) in d=2 (T=1), Witczak-Krempa et al. (2012) Eq. (29)."""
    p_arr = np.asarray(p_arr, dtype=float)
    y = _X01_48
    wy = _W01_48
    out = np.zeros_like(p_arr)
    gamma2 = (math.cosh(0.5 * m) / math.sinh(0.5 * m)) / (24.0 * math.pi * m)
    for i, p in enumerate(p_arr):
        ep = math.sqrt(p * p + m * m)
        if p < 1e-8:
            out[i] = 1.0 / (2.0 * m * gamma2)
        else:
            piq = Pi_b_j_2d_vec(2.0 * p * y, m=m)
            val = np.sum(wy * (y ** 2) * np.sqrt(1.0 - y ** 2) / piq)
            out[i] = (8.0 * p * p / (math.pi * ep)) * val
    return out


def J_d_exact(M, d):
    """Thermal integral J_d(M) = int_0^inf dp p^{d-1} n(sqrt(p^2+M^2)) / sqrt(p^2+M^2)."""
    def f(u):
        E = M + u
        if E > 400.0:
            return 0.0
        p2 = u * (u + 2.0 * M)
        return (p2 ** (0.5 * (d - 2.0))) / math.expm1(E)
    val, _ = integrate.quad(f, 0.0, 200.0, epsabs=1e-13, epsrel=1e-12)
    return val


def eval_eps_transport(eps, m_mode="WF", N=2):
    """
    Evaluate static-gauge transport (sigma_b, K_lower, K_upper, L_b) in d = 3 - eps
    at fixed N (N=2 is Senthil's physical Mott QCP).
    """
    d = 3.0 - eps
    if m_mode == "WF":
        m = math.sqrt(((N + 2.0) / (N + 8.0)) * (2.0 * math.pi ** 2 / 3.0) * eps)
    elif m_mode == "largeN":
        def gap_eq(mm):
            vac = (mm ** (d - 1.0)) * special.gamma(0.5 * (1.0 - d)) / ((4.0 * math.pi) ** (0.5 * (d + 1.0)))
            th = (2.0 / (((4.0 * math.pi) ** (0.5 * d)) * special.gamma(0.5 * d))) * J_d_exact(mm, d)
            return vac + th
        m = brentq(gap_eq, 1e-4, 5.0)
    else:
        m = float(m_mode)

    s_grid = np.concatenate([
        np.geomspace(1e-7, 0.5, 45, endpoint=False) * m,
        np.linspace(0.5 * m, 5.0 * m, 35, endpoint=False),
        np.linspace(5.0 * m, 40.0, 70),
    ])
    M_grid = np.concatenate([[m], m + s_grid])
    J_vals = np.array([J_d_exact(M, d) for M in M_grid])
    J_cs = CubicSpline(M_grid, J_vals)
    Jm = J_vals[0]

    pref_vac = 2.0 * special.gamma(0.5 * (1.0 - d)) / ((4.0 * math.pi) ** (0.5 * (d + 1.0)))
    pref_th = 4.0 / (((4.0 * math.pi) ** (0.5 * d)) * special.gamma(0.5 * d))

    q_grid = np.concatenate([
        [1e-6 * m],
        np.geomspace(1e-5 * m, 5.0 * m, 55, endpoint=False),
        np.geomspace(5.0 * m, 65.0, 75),
    ])
    pq2_vals = np.zeros_like(q_grid)
    for i, q in enumerate(q_grid):
        Mx = np.sqrt(m * m + _X1MX_48 * q * q)
        diff_vac = -(m ** (d - 1.0)) * np.expm1(0.5 * (d - 1.0) * np.log1p(_X1MX_48 * (q * q) / (m * m)))
        vac = pref_vac * np.sum(_W01_48 * diff_vac)
        th = pref_th * np.sum(_W01_48 * (Jm - J_cs(Mx)))
        pq2_vals[i] = (vac + th) / (q * q)
    pq2_cs = CubicSpline(np.log(q_grid), pq2_vals)

    Omega_dm1 = 2.0 * (math.pi ** (0.5 * (d - 1.0))) / special.gamma(0.5 * (d - 1.0))
    pref_Fa = (2.0 ** (d - 1.0) * Omega_dm1) / ((2.0 * math.pi) ** (d - 1.0))
    y = _X01_48
    w_y = _W01_48 * (y ** (d - 2.0)) * ((1.0 - y * y) ** (0.5 * (d - 1.0)))

    edges = np.concatenate([
        [0.0],
        np.geomspace(1e-4 * m, 10.0 * m, 18, endpoint=False),
        np.geomspace(10.0 * m, 30.0, 18),
    ])
    xg, wg = np.polynomial.legendre.leggauss(16)
    p = np.concatenate([0.5 * (b - a) * xg + 0.5 * (a + b) for a, b in zip(edges[:-1], edges[1:])])
    w = np.concatenate([0.5 * (b - a) * wg for a, b in zip(edges[:-1], edges[1:])])
    ep = np.sqrt(p * p + m * m)
    dn = n_bose(ep) * (1.0 + n_bose(ep))

    Fa = np.zeros_like(p)
    for i, pv in enumerate(p):
        pq2 = pq2_cs(np.log(2.0 * pv * y))
        Fa[i] = pref_Fa * (pv ** (d - 2.0) / ep[i]) * np.sum(w_y / pq2)

    pref_cond = (2.0 / d) * (2.0 / (((4.0 * math.pi) ** (0.5 * d)) * special.gamma(0.5 * d)))
    sig_a = pref_cond * N * np.sum(w * (p ** (d + 1.0)) * dn / (ep ** 2 * Fa))
    I0 = np.sum(w * (p ** (d + 1.0)) * dn)
    IF = np.sum(w * (p ** (d + 1.0)) * dn * Fa)
    Iinv = np.sum(w * (p ** (d + 1.0)) * dn / Fa)
    K_lo = (N / 2.0) * pref_cond * N * (I0 ** 2 / IF)
    K_hi = (N / 2.0) * pref_cond * N * Iinv
    return m, sig_a, K_lo, K_hi


# =============================================================================
# SECTION 2: Full d=2 Large-N QBE solver (reproducing Witczak-Krempa et al. 2012
#            + exact Kohler thermal conductivity sandwich + QC fan scaling)
# =============================================================================
def A_lambda_vec(W, q_arr, m, region):
    """Exact spectral function A(W, q) = -Im(1 / Pi_b(W, q)) in d=2 (T=1)."""
    q = np.asarray(q_arr, dtype=float)
    if region == 1:
        s = np.sqrt(np.maximum(1e-24, q * q - W * W))
        A = q * np.sqrt(1.0 + 4.0 * m * m / np.maximum(1e-24, q * q - W * W))
        E1 = 0.5 * (A[:, None] * _COSHTI24[None, :] - W)
        E2 = 0.5 * (A[:, None] * _COSHTI24[None, :] + W)
        n1 = np.where(E1 < 400.0, 1.0 / np.expm1(np.minimum(E1, 400.0)), 0.0)
        n2 = np.where(E2 < 400.0, 1.0 / np.expm1(np.minimum(E2, 400.0)), 0.0)
        im_pi = ((n1 - n2) @ _WTI24) / (4.0 * math.pi * s)

        re0 = np.arctan(s / (2.0 * m)) / (4.0 * math.pi * s)
        u0_p = np.arcsin(np.clip((2.0 * m + W) / A, -1.0, 1.0))
        hp = 0.5 * (0.5 * math.pi - u0_p)
        mp = 0.5 * (0.5 * math.pi + u0_p)
        E_p = 0.5 * (A[:, None] * np.sin(mp[:, None] + hp[:, None] * _XG24[None, :]) - W)
        sgn_p = np.where(q * q - W * W - 2.0 * m * W >= 0.0, 1.0, -1.0)
        I_p = sgn_p * hp * (n_bose(E_p) @ _WG24) / (2.0 * s)

        u0_m = np.arcsin(np.clip((2.0 * m - W) / A, -1.0, 1.0))
        hm = 0.5 * (0.5 * math.pi - u0_m)
        mm = 0.5 * (0.5 * math.pi + u0_m)
        E_m = 0.5 * (A[:, None] * np.sin(mm[:, None] + hm[:, None] * _XG24[None, :]) + W)
        I_m = hm * (n_bose(E_m) @ _WG24) / (2.0 * s)

        re_pi = re0 + (I_p + I_m) / (2.0 * math.pi)
        return im_pi / (re_pi * re_pi + im_pi * im_pi)
    else:
        s = np.sqrt(np.maximum(1e-24, W * W - q * q))
        B = q * np.sqrt(np.maximum(0.0, 1.0 - 4.0 * m * m / np.maximum(1e-24, W * W - q * q)))
        E = 0.5 * (W + B[:, None] * _SINPHI24[None, :])
        nE = np.where(E < 400.0, 1.0 / np.expm1(np.minimum(E, 400.0)), 0.0)
        im_pi = (1.0 / (8.0 * s)) + (nE @ _WPHI24) / (4.0 * math.pi * s)

        re0 = np.log((s + 2.0 * m) / np.maximum(1e-24, s - 2.0 * m)) / (8.0 * math.pi * s)
        B_safe = np.maximum(B, 1e-12)
        t0 = np.arccosh(np.maximum(1.0, (2.0 * m + W) / B_safe))
        E_p = 0.5 * (B_safe[:, None] * np.cosh(t0[:, None] + 6.0 * (_XG24[None, :] + 1.0)) - W)
        I_p = -6.0 * (n_bose(E_p) @ _WG24) / (2.0 * s)

        t1_max = np.arccosh(np.maximum(1.0, (W - 2.0 * m) / B_safe))
        E_m1 = 0.5 * (W - B_safe[:, None] * np.cosh(0.5 * t1_max[:, None] * (_XG24[None, :] + 1.0)))
        sgn_m1 = np.where(2.0 * m * W - (W * W - q * q) >= 0.0, 1.0, -1.0)
        I_m1 = sgn_m1 * 0.5 * t1_max * (n_bose(E_m1) @ _WG24) / (2.0 * s)

        E_m2 = 0.5 * (W + B_safe[:, None] * np.cosh(6.0 * (_XG24[None, :] + 1.0)))
        I_m2 = 6.0 * (n_bose(E_m2) @ _WG24) / (2.0 * s)

        re_th = np.where(B > 1e-9, (I_p + I_m1 + I_m2) / (2.0 * math.pi), 0.0)
        re_pi = re0 + re_th
        return im_pi / (re_pi * re_pi + im_pi * im_pi)


def solve_full_qbe_2d(m=THETA_LARGE_N, N_pts=45, pmax=18.0, gauge_scale=1.0):
    """Solve full d=2 large-N electrical QBE (pure O(N), gauge-only, and Mott QCP) + Kohler K sandwich."""
    n1 = int(0.6 * N_pts)
    n2 = N_pts - n1
    x1, w1 = np.polynomial.legendre.leggauss(n1)
    x2, w2 = np.polynomial.legendre.leggauss(n2)
    p = np.concatenate([2.0 * (x1 + 1.0), 0.5 * (pmax - 4.0) * x2 + 0.5 * (pmax + 4.0)])
    wp = np.concatenate([2.0 * w1, 0.5 * (pmax - 4.0) * w2])
    N = len(p)
    ep = np.sqrt(p * p + m * m)
    np_b = n_bose(ep)
    dn = np_b * (1.0 + np_b)

    M_lam = np.zeros((N, N))
    F_lam = np.zeros(N)
    for i in range(N):
        pi_v, epi, ni = p[i], ep[i], np_b[i]
        for j in range(N):
            pj_v, epj, nj = p[j], ep[j], np_b[j]
            q_th = np.sqrt(np.maximum(1e-24, pi_v * pi_v + pj_v * pj_v + 2.0 * pi_v * pj_v * _COSTH24))
            if i == j:
                W_sc = 1e-5
                gam_ij = gam_ji = 1.0 / W_sc
            else:
                W_sc = abs(epi - epj)
                nW = n_bose(W_sc)
                if epj > epi:
                    gam_ij, gam_ji = nW - nj, 1.0 + nW + ni
                else:
                    gam_ij, gam_ji = 1.0 + nW + nj, nW - ni
            A_sc_th = A_lambda_vec(W_sc, q_th, m, region=1)
            A_sc = np.sum(_WTH24 * A_sc_th)
            Ac_sc = np.sum(_WTH24 * A_sc_th * (-_COSTH24))

            W_dh = epi + epj
            nW_dh = n_bose(W_dh)
            gam_dh_ij, gam_dh_ji = nj - nW_dh, ni - nW_dh
            A_dh_th = A_lambda_vec(W_dh, q_th, m, region=2)
            A_dh = np.sum(_WTH24 * A_dh_th)
            Ac_dh = np.sum(_WTH24 * A_dh_th * (-_COSTH24))

            pref = pj_v / (2.0 * math.pi * epi * epj)
            F_lam[i] += wp[j] * pref * (A_sc * gam_ij + A_dh * gam_dh_ij)
            M_lam[i, j] = wp[j] * pref * (Ac_sc * gam_ji - Ac_dh * gam_dh_ji) * (pj_v / pi_v)

    Fa = F_a_2d_vec(p, m) / gauge_scale
    rhs = dn / ep
    Phi_full = np.linalg.solve(np.diag(F_lam + Fa) - M_lam, rhs)
    Phi_pure = np.linalg.solve(np.diag(F_lam) - M_lam, rhs)
    Phi_gonly = rhs / Fa

    Sig_full = np.sum(wp * p ** 3 * Phi_full / ep) / (2.0 * math.pi)
    Sig_pure = np.sum(wp * p ** 3 * Phi_pure / ep) / (2.0 * math.pi)
    Sig_gonly = np.sum(wp * p ** 3 * Phi_gonly / ep) / (2.0 * math.pi)

    I0 = np.sum(wp * p ** 3 * dn)
    IF = np.sum(wp * p ** 3 * dn * Fa)
    Iinv = np.sum(wp * p ** 3 * dn / Fa)
    K_lo = (1.0 / math.pi) * (I0 ** 2 / IF)
    K_hi = (1.0 / math.pi) * Iinv

    return {
        "Sig_pure": Sig_pure, "R_pure": 1.0 / (2.0 * Sig_pure),
        "Sig_gonly": Sig_gonly, "R_gonly": 1.0 / (2.0 * Sig_gonly),
        "Sig_full": Sig_full, "R_full": 1.0 / (2.0 * Sig_full),
        "K_lo": K_lo, "K_hi": K_hi,
    }


# =============================================================================
# SECTION 3: Zero sound, F_0^s + F_1^s Landau FL, & Bipartite Fluctuation Crossover
# =============================================================================
def Pi_f_free(w, k, DF=2.0, vF=0.5):
    """Cancellation-free 2D Lindhard density polarization."""
    vk = vF * k
    r = np.sqrt(w * w + vk * vk)
    return DF * (vk * vk) / (r * (w + r))


def Pi_b_j_T0_ins(P, Delta):
    """Exact T=0 massive 2D complex-scalar transverse polarization."""
    if P < 1e-8 * Delta:
        return P * P / (24.0 * math.pi * Delta)
    return ((P * P + 4.0 * Delta * Delta) / (4.0 * P) * math.atan(P / (2.0 * Delta)) - 0.5 * Delta) / (2.0 * math.pi)


def Pi_FL_ssf_ratio(F0, F1):
    """Exact 2D Landau FL static structure factor ratio Pi_FL(k) / Pi_free(k) with F_0^s and F_1^s."""
    def integrand(u):
        L0u = 1.0 - u / math.sqrt(u * u + 1.0)
        denom = 1.0 + F0 * L0u - (2.0 * F1 / (1.0 + F1)) * (u * u) * L0u
        return L0u / denom
    val, _ = integrate.quad(integrand, 0.0, np.inf, epsabs=1e-12, epsrel=1e-11)
    return val


def Pi_crit_general(k, mode="free", gamma=1.0, a_mfl=0.5, rho_f=0.0, DF=2.0, vF0=0.5, c=1.0, sig=SIGMA_INF_CB, Lambda=10.0):
    D_f_over_pi = 0.5 * DF * vF0 * vF0
    def pif_fn(w):
        if mode == "free":
            return Pi_f_free(w, k, DF=DF, vF=vF0)
        elif mode == "mfl_ward":
            if w < 1e-30:
                return DF
            z = w * (1.0 + a_mfl * math.log(1.0 + Lambda / w))
            vk = vF0 * k
            r = math.sqrt(z * z + vk * vk)
            return DF * (vk * vk) / (r * (z + r))
        elif mode == "ward_sigma_power":
            return 1.0 / (1.0 / DF + (w ** (1.0 + gamma)) / (D_f_over_pi * k * k))
        elif mode == "diffusive_disorder":
            sig_f = 1.0 / rho_f
            return 1.0 / (1.0 / DF + w / (sig_f * k * k) + (w * w) / (D_f_over_pi * k * k))
        raise ValueError(mode)

    def integrand(w):
        pf = pif_fn(w)
        pb = sig * k * k / math.sqrt(w * w + (c * k) ** 2)
        return (pf * pb / (pf + pb)) / math.pi

    pts = sorted(set([0.0, 0.01 * c * k, 0.1 * c * k, c * k, 10.0 * c * k, 100.0 * c * k,
                      math.sqrt(c * k), 0.1, 1.0, 10.0, 100.0, np.inf]))
    tot = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        v, _ = integrate.quad(integrand, a, b, epsabs=0.0, epsrel=1e-12, limit=200)
        tot += v
    return tot


def main():
    t_start = time.time()
    print("=" * 78)
    print("PC-000480 VERIFICATION SUITE")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # CHECK 1: 3D O(2) conformal bootstrap exponents & exact d=2 Pi_b^j(0, q)
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] 3D O(2) bootstrap relations & exact d=2 Pi_b^j(0, q) identity")
    nu_cb = 1.0 / (3.0 - DELTA_S_CB)
    eta_cb = 2.0 * DELTA_PHI_CB - 1.0
    two_beta_cb = nu_cb * (1.0 + eta_cb)
    y_v_cb = 3.0 - 2.0 * DELTA_S_CB
    CJ_XY = 2.0 * SIGMA_INF_CB / (math.pi ** 2)
    Delta_rho_opt = 1.0 / SIGMA_INF_CB
    gamma2_exact = math.sqrt(5.0) / (48.0 * math.pi * math.log((1.0 + math.sqrt(5.0)) / 2.0))
    pi_small_q = Pi_b_j_2d_vec([1e-4])[0] / (1e-4 ** 2)
    pi_large_q = Pi_b_j_2d_vec([100.0])[0] / 100.0
    Fa0_exact = 1.0 / (2.0 * THETA_LARGE_N * gamma2_exact)
    Fainf_exact = 64.0 / (3.0 * math.pi)
    Fa_check = F_a_2d_vec([0.0, 1.0, 20.0])

    print(f"  3D XY bootstrap: nu={nu_cb:.5f}, eta={eta_cb:.5f}, 2*beta={two_beta_cb:.5f}, y_v={y_v_cb:.5f}")
    print(f"  C_J^(XY) = C_rho = {CJ_XY:.8f}, sigma_inf = {SIGMA_INF_CB:.8f} e^2/hbar")
    print(f"  Delta_rho_opt = {Delta_rho_opt:.4f} hbar/e^2 = {Delta_rho_opt/(2*math.pi):.5f} h/e^2 ({Delta_rho_opt/(2*math.pi)*R_K_KOHM:.2f} kOhm)")
    print(f"  Exact gamma_2 = sqrt(5)/(48 pi ln phi) = {gamma2_exact:.10f} (num q->0: {pi_small_q:.10f})")
    print(f"  Large-q slope Pi_b^j(0,100)/100 = {pi_large_q:.8f} (exact 1/16 = {1/16:.8f})")
    print(f"  F_a(0)={Fa_check[0]:.6f} (exact {Fa0_exact:.6f}), F_a(1)={Fa_check[1]:.6f}, F_a(20)={Fa_check[2]:.6f} (inf={Fainf_exact:.6f})")
    assert abs(nu_cb - 0.67175) < 1e-4
    assert y_v_cb < 0.0 and abs(y_v_cb - (-0.02272)) < 1e-4
    assert abs(CJ_XY - 0.01145429) < 1e-7
    assert abs(pi_small_q - gamma2_exact) < 1e-9
    assert abs(pi_large_q - 1.0 / 16.0) < 1e-4
    assert abs(Fa_check[0] - Fa0_exact) < 1e-10

    # -------------------------------------------------------------------------
    # CHECK 2: Exact d = 3 - eps dimensional expansion (leading + NLO O(sqrt(eps)))
    # -------------------------------------------------------------------------
    print("\n[CHECK 2] Controlled d = 3 - eps expansion (N=2, WF mass & large-N mass)")
    sig0_eps = 1.0 / (54.0 * math.pi)
    K0_eps = 2.0 * math.pi / 135.0
    Lb0_over_L0 = 12.0 / 5.0
    c1_exact = 12.0 / (math.pi * math.sqrt(15.0))
    print(f"  Exact eps->0 limits: eps*sigma_b -> 1/(54pi)={sig0_eps:.8f}, eps*K -> 2pi/135={K0_eps:.8f}, L_b/L_0 -> 12/5={Lb0_over_L0:.6f}")
    print(f"  Exact O(sqrt(eps)) coefficient c_1 = 12/(pi sqrt(15)) = {c1_exact:.8f}")

    eps_list = [1e-5, 1e-4, 1e-3, 1e-2, 0.1, 0.5, 1.0]
    wf_results = {}
    for eps in eps_list:
        m, sig_a, K_lo, K_hi = eval_eps_transport(eps, m_mode="WF", N=2)
        wf_results[eps] = (m, sig_a, K_lo, K_hi)
        gap = 100.0 * (K_hi - K_lo) / (K_hi + K_lo)
        print(f"  WF eps={eps:7.1e}: m/T={m:.4f}, eps*sig={eps*sig_a:.7f}, eps*K=[{eps*K_lo:.7f},{eps*K_hi:.7f}] ({gap:.3f}%), L_b/L_0={K_hi/(sig_a*L0):.5f}")

    # Verify exact convergence to analytical leading & NLO O(sqrt(eps)) asymptotics at eps=1e-5
    _, sig_tiny, Klo_tiny, Khi_tiny = wf_results[1e-5]
    assert abs(1e-5 * sig_tiny / sig0_eps - 1.0) < 4e-3
    assert abs(1e-5 * Khi_tiny / K0_eps - 1.0) < 1e-4
    assert abs(Khi_tiny / (sig_tiny * L0) - Lb0_over_L0) < 1e-2
    assert (Khi_tiny - Klo_tiny) / (Khi_tiny + Klo_tiny) < 1e-6
    # Verify NLO O(sqrt(eps)) coefficient approaches c_1 = 0.986247 (within O(sqrt(eps) ln(1/eps)))
    c1_sig_num = -(1e-5 * sig_tiny / sig0_eps - 1.0) / math.sqrt(1e-5)
    c1_L_num = (Khi_tiny / (sig_tiny * L0 * Lb0_over_L0) - 1.0) / math.sqrt(1e-5)
    c1_K_num = (1e-5 * Khi_tiny / K0_eps - 1.0) / math.sqrt(1e-5)
    print(f"  At eps=1e-5: c1_sig={c1_sig_num:.5f}, c1_L={c1_L_num:.5f} (exact {c1_exact:.5f}), c1_K={c1_K_num:.5f} (exact 0)")
    assert abs(c1_sig_num - c1_exact) < 0.09
    assert abs(c1_L_num - c1_exact) < 0.07
    assert abs(c1_K_num) < 0.02

    # Check continuous large-N interpolation to d=2 (eps=1)
    m_d2, sig_d2, Klo_d2, Khi_d2 = eval_eps_transport(1.0, m_mode="largeN", N=2)
    print(f"  Large-N eps=1.0 (d=2): m/T={m_d2:.6f} (Theta={THETA_LARGE_N:.6f}), R_a={1/sig_d2:.4f}, K=[{Klo_d2:.6f},{Khi_d2:.6f}]")
    assert abs(m_d2 - THETA_LARGE_N) < 1e-6
    assert abs(1.0 / sig_d2 - 43.8415) < 1e-2

    # -------------------------------------------------------------------------
    # CHECK 3: Full d=2 Large-N QBE, Kohler K sandwich, CB scaling & QC fan
    # -------------------------------------------------------------------------
    print("\n[CHECK 3] Full d=2 Large-N QBE (benchmark vs WK 2012) + Kohler K sandwich + WF bound")
    res_Ninf = solve_full_qbe_2d(m=THETA_LARGE_N, N_pts=45, pmax=18.0, gauge_scale=1.0)
    res_CB = solve_full_qbe_2d(m=THETA_LARGE_N, N_pts=45, pmax=18.0, gauge_scale=CJ_RATIO_CB)

    for label, res, sig_inf in [
        ("Large-N (N=2)", res_Ninf, SIGMA_INF_LARGE_N),
        ("CB-scaled Pi_b^j", res_CB, SIGMA_INF_CB),
    ]:
        Rm, Rp, Klo, Khi = res["R_full"], res["R_pure"], res["K_lo"], res["K_hi"]
        Kmid = 0.5 * (Klo + Khi)
        Kerr = 0.5 * (Khi - Klo)
        Lb_lo, Lb_hi = Klo * Rm, Khi * Rm
        Lcr_lo = L0 + Lb_lo + 2.0 * math.sqrt(L0 * Lb_lo)
        Lcr_hi = L0 + Lb_hi + 2.0 * math.sqrt(L0 * Lb_hi)
        S_mott = sig_inf * Rm
        S_pure = sig_inf * Rp
        print(f"  [{label}]")
        print(f"    Pure O(2): Sig_I={res['Sig_pure']:.6f}, R_pure={Rp:.4f} hbar/e^2 = {Rp/(2*math.pi):.4f} h/e^2")
        print(f"    Mott QCP:  Sig_I={res['Sig_full']:.6f}, R_Mott={Rm:.4f} hbar/e^2 = {Rm/(2*math.pi):.4f} h/e^2 ({Rm/(2*math.pi)*R_K_KOHM:.2f} kOhm)")
        print(f"    Kohler K:  [{Klo:.6f}, {Khi:.6f}] ({Kmid:.6f} +/- {Kerr:.6f}, +/- {100*Kerr/Kmid:.3f}%) k_B^2/hbar")
        print(f"    L_b/L_0:   [{Lb_lo/L0:.4f}, {Lb_hi/L0:.4f}], min total L_cr/L_0 >= {Lcr_lo/L0:.4f}")
        print(f"    S = (pi^2/2) C_rho Delta_rho_DC: S_Mott={S_mott:.4f} vs S_pure={S_pure:.4f} ({S_mott/S_pure:.2f}x)")

    # Verify agreement with Witczak-Krempa et al. (2012) published 3-digit values (0.085, 5.88, 0.010, 49.8)
    assert abs(res_Ninf["Sig_pure"] - 0.085) < 5e-4
    assert abs(res_Ninf["R_pure"] - 5.88) < 0.01
    assert abs(res_Ninf["Sig_full"] - 0.010) < 5e-4
    assert abs(res_Ninf["R_full"] - 49.8) < 0.05
    # Verify exact Kohler enclosure and minimum Wiedemann-Franz bound
    assert res_Ninf["K_lo"] < res_Ninf["K_hi"]
    assert abs(res_Ninf["K_lo"] - 0.21921) < 2e-4
    assert abs(res_Ninf["K_hi"] - 0.22508) < 2e-4
    assert (res_Ninf["K_hi"] - res_Ninf["K_lo"]) / (res_Ninf["K_hi"] + res_Ninf["K_lo"]) < 0.014
    # Verify AM-GM lower bound numerically over a sweep of disorder rho_m
    K_test = res_Ninf["K_lo"]
    R_test = res_Ninf["R_full"]
    rho_m_grid = np.geomspace(1e-3, 1e4, 2000)
    L_cr_vals = (rho_m_grid + R_test) * (L0 / rho_m_grid + K_test)
    L_cr_min_exact = L0 + K_test * R_test + 2.0 * math.sqrt(L0 * K_test * R_test)
    assert abs(np.min(L_cr_vals) - L_cr_min_exact) / L_cr_min_exact < 1e-4
    assert L_cr_min_exact / L0 > 7.95

    # QC fan scaling checks at representative detunings delta/T
    print("  QC fan scaling (delta/T -> m/T, R_Mott, K sandwich, L_b/L_0):")
    for dbar in [-0.25, -0.10, 0.0, 0.10, 0.25]:
        m_val = 2.0 * math.asinh(0.5 * math.exp(2.0 * math.pi * dbar))
        rf = solve_full_qbe_2d(m=m_val, N_pts=35, pmax=max(18.0, 12.0 + 4.0 * m_val))
        gap = 100.0 * (rf["K_hi"] - rf["K_lo"]) / (rf["K_hi"] + rf["K_lo"])
        print(f"    delta/T={dbar:+5.2f} (m/T={m_val:.4f}): R_Mott={rf['R_full']:8.3f}, K=[{rf['K_lo']:.5f},{rf['K_hi']:.5f}] ({gap:.2f}%), L_b/L_0=[{rf['K_lo']*rf['R_full']/L0:.3f},{rf['K_hi']*rf['R_full']/L0:.3f}]")
        assert rf["K_lo"] < rf["K_hi"] and gap < 2.6

    # -------------------------------------------------------------------------
    # CHECK 4: Zero sound, F_1^s -> -1^+, and metallic L log L coefficient
    # -------------------------------------------------------------------------
    print("\n[CHECK 4] Exact 2D Landau FL F_1^s -> -1^+, finite zero-sound c_zs -> c, and alpha_FL(xi) ~ xi^{-1}")
    kF, c_vel = 1.0, 1.0
    kappa_f = kF / math.pi
    D_f = kF / 2.0
    for xi in [50.0, 500.0, 5000.0]:
        vF = 1.0 / math.log(xi)
        rho0 = kF / (math.pi * vF)
        rho_s = 1.0 / xi
        kappa_b = rho_s / (c_vel ** 2)
        D_b = math.pi * rho_s
        kappa = 1.0 / (1.0 / kappa_b + 1.0 / kappa_f)
        D = 1.0 / (1.0 / D_b + 1.0 / D_f)
        F0 = rho0 / kappa - 1.0
        one_plus_F1 = 2.0 * D / (kF * vF)
        F1 = one_plus_F1 - 1.0
        # Solve exact 2D Landau zero-sound equation: Omega(s) * [F0 + 2 F1 s^2 / (1 + F1)] = 1
        def zs_eq(s):
            Om = s / math.sqrt(s * s - 1.0) - 1.0
            return Om * (F0 + 2.0 * F1 * s * s / one_plus_F1) - 1.0
        s_zs = brentq(zs_eq, 1.0001, 1e4)
        c_zs = s_zs * vF
        c_zs_IL = math.sqrt(D / (math.pi * kappa))
        Pi_FL_over_k = (rho0 * vF / math.pi) * Pi_FL_ssf_ratio(F0, F1)
        Pi_pred = 0.5 * math.sqrt(kappa * D / math.pi)
        print(f"  xi={xi:6.0f}: F0={F0:8.2f}, 1+F1={one_plus_F1:.6f}, c_zs(FL)={c_zs:.6f} (sqrt(D/pi*kappa)={c_zs_IL:.6f}), Pi_FL/k={Pi_FL_over_k:.8f} (pred={Pi_pred:.8f})")
        if xi >= 500.0:
            assert abs(c_zs - c_zs_IL) < 5e-4
            assert abs(Pi_FL_over_k / Pi_pred - 1.0) < 1e-3

    # -------------------------------------------------------------------------
    # CHECK 5: Critical UV scale Lambda_IL, insulating G(Delta), Ward Robustness
    #          Theorem, and diffusive disorder suppression of C_rho
    # -------------------------------------------------------------------------
    print("\n[CHECK 5] Bipartite fluctuations: exact Lambda_IL, insulating G(Delta), Robustness Theorem & disorder crossover")
    DF, vF0, c = 2.0, 0.5, 1.0
    w_star_CB = (0.5 * DF * vF0 * vF0) / SIGMA_INF_CB
    slope_CB = SIGMA_INF_CB / math.pi
    v_k6 = Pi_crit_general(1e-6, mode="free", DF=DF, vF0=vF0, c=c, sig=SIGMA_INF_CB) / (1e-6 ** 2)
    res_const_k6 = v_k6 / slope_CB - math.log(2.0 * w_star_CB / (c * 1e-6))
    print(f"  Critical UV scale Lambda_IL = 2 w_*/c: residual constant at k=1e-6 = {res_const_k6:+.3e} (exact 0)")
    assert abs(res_const_k6) < 1e-6

    # Exact insulating G(Delta) constant C_ins = -ln(2) - 1/2
    C_ins_exact = -math.log(2.0) - 0.5
    Df_over_pi = 1.0
    w_star_Ninf = Df_over_pi / SIGMA_INF_LARGE_N
    Delta_test = 1e-5
    G_num, _ = integrate.quad(
        lambda w: (Pi_b_j_T0_ins(w, Delta_test) / (w * w)) / (1.0 + Pi_b_j_T0_ins(w, Delta_test) / Df_over_pi) / math.pi,
        0.0, np.inf, epsabs=1e-13, epsrel=1e-11, limit=200
    )
    C_ins_num = G_num / (SIGMA_INF_LARGE_N / math.pi) - math.log(w_star_Ninf / Delta_test)
    print(f"  Insulating G(Delta) constant C_ins (Delta=1e-5): num={C_ins_num:.8f}, exact -ln2-1/2={C_ins_exact:.8f}")
    assert abs(C_ins_num - C_ins_exact) < 1e-4

    # Ward-Identity Robustness Theorem & Diffusive-Disorder Crossover
    k1, k2 = 1e-7, 1e-8
    tests = [
        ("Free spinon (Wu 2025)", dict(mode="free"), 1.0, 1e-6),
        ("MFL spinon (a=2.0, unprotected)", dict(mode="mfl_ward", a_mfl=2.0), 1.0, 1e-4),
        ("Ward NFL sigma_f ~ w^{-0.7}", dict(mode="ward_sigma_power", gamma=0.7), 1.0, 1e-4),
        ("Diffusive spinon rho_f=5", dict(mode="diffusive_disorder", rho_f=5.0), 1.0 / (1.0 + 5.0 * SIGMA_INF_CB), 1e-6),
        ("Diffusive spinon rho_f=20", dict(mode="diffusive_disorder", rho_f=20.0), 1.0 / (1.0 + 20.0 * SIGMA_INF_CB), 1e-6),
    ]
    for label, kw, expected, tol in tests:
        v1 = Pi_crit_general(k1, **kw) / (k1 * k1)
        v2 = Pi_crit_general(k2, **kw) / (k2 * k2)
        ratio = ((v2 - v1) / math.log(k1 / k2)) / slope_CB
        print(f"  {label:36s}: C_rho/C_J = {ratio:.8f} (expected {expected:.8f}, err={abs(ratio-expected):.2e})")
        assert abs(ratio - expected) < tol

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL PC-000480 VERIFICATION CHECKS PASSED (elapsed: {elapsed:.2f} s)")
    print("=" * 78)


if __name__ == "__main__":
    main()
