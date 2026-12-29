#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons Problem PC-000822 (PC-822):
"Extent of open ocean during Cryogenian Snowball Earth glaciations"

Verifies all analytical theorems, benchmark reproductions, convergence tests,
and numerical bounds across three published Cryogenian climate model families:
  PART 1: Infinite-dimensional (N -> infinity) analytical & spectral stability
          theory of the diffusive Budyko-Jormungand PDE — extending North (1975,
          J. Atmos. Sci. 32, 1301) and Cahalan & North (1979, J. Atmos. Sci. 36,
          1178) to the two-step Jormungand albedo and dynamic ice-line PDE of
          Walsh (2016, arXiv:1607.07769, Eqs. 14, 27-28, 40; Abbot et al. 2011;
          Horner & Voigt 2024).
  PART 2: Continuum (N -> infinity) vertical sea-ice & snow diurnal melt-ratchet
          theory at verified periodic steady state (Winton 2000 Table 1;
          Horner et al. 2022 Sect. 3.3; Horner & Voigt 2024).
  PART 3: Coupled sea-glacier flow + Jormungand test in the 1D spherical atmosphere-
          ocean-salinity-sea-glacier model of Sengupta et al. (2026, arXiv:2611.00357).

Requirements: Python 3 with stdlib, numpy, scipy only. No network calls.
Runtime: ~125 seconds (< 5 minutes). Exit code 0 confirms all assertions pass.
"""
import math
import time
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.linalg import solve_banded, eigvals
from scipy.optimize import brentq
from scipy.special import gamma as cgamma, erfcx, eval_legendre


# =============================================================================
# PART 1: DIFFUSIVE BUDYKO-JORMUNGAND PDE THEORY
# (Extending North 1975, JAS 32, 1301; Cahalan & North 1979, JAS 36, 1178;
#  North, Cahalan & Coakley 1981; Walsh 2016)
# =============================================================================

def conical_u_plus(mu, y):
    """Pole-regular conical (Legendre) function u_+(y) = P_nu(y) = 2F1(a, 1-a; 1; (1-y)/2)."""
    y = np.asarray(y, dtype=float)
    scalar = (y.ndim == 0)
    y_1d = np.atleast_1d(y)
    z = 0.5 * (1.0 - y_1d)
    n_terms = 90
    d = np.zeros(n_terms)
    d[0] = 1.0
    for k in range(n_terms - 1):
        d[k + 1] = d[k] * (k * (k + 1) + mu) / ((k + 1) ** 2)
    u_p = np.zeros_like(y_1d)
    du_p = np.zeros_like(y_1d)
    for k in range(n_terms - 1, -1, -1):
        u_p = u_p * z + d[k]
    for k in range(n_terms - 1, 0, -1):
        du_p = du_p * z + k * d[k]
    du_p *= -0.5
    du_p0 = 0.0
    for k in range(n_terms - 1, 0, -1):
        du_p0 = du_p0 * 0.5 + k * d[k]
    W0 = 0.5 * du_p0
    if scalar:
        return float(u_p[0]), float(du_p[0]), float(W0)
    return u_p, du_p, float(W0)


def conical_u_even(mu, y):
    """Even conical (hypergeometric) function u_e(y) = f_{1,nu}(y) = 2F1(a/2, (1-a)/2; 1/2; y^2)."""
    y = np.asarray(y, dtype=float)
    scalar = (y.ndim == 0)
    y_1d = np.atleast_1d(y)
    n_s = 120
    c = np.zeros(n_s)
    c[0] = 1.0
    for k in range(n_s - 1):
        c[k + 1] = c[k] * (2 * k * (2 * k + 1) + mu) / ((2 * k + 1) * (2 * k + 2))

    def eval_s(yv):
        y2 = yv * yv
        ue = np.zeros_like(yv)
        due = np.zeros_like(yv)
        for k in range(n_s - 1, -1, -1):
            ue = ue * y2 + c[k]
        for k in range(n_s - 1, 0, -1):
            due = due * y2 + (2 * k) * c[k]
        return ue, due * yv

    u_e = np.empty_like(y_1d)
    du_e = np.empty_like(y_1d)
    lo = y_1d <= 0.65
    if np.any(lo):
        u_e[lo], du_e[lo] = eval_s(y_1d[lo])
    hi = ~lo
    if np.any(hi):
        y_hi = y_1d[hi]
        y_max = float(np.max(y_hi))
        y0 = 0.6
        u0, du0 = eval_s(np.array([y0]))
        w0 = (1.0 - y0 * y0) * du0[0]
        sol = solve_ivp(lambda t, st: [st[1] / (1.0 - t * t), mu * st[0]],
                        (y0, min(y_max + 1e-6, 0.99999)), [u0[0], w0],
                        method='DOP853', rtol=1e-13, atol=1e-15, dense_output=True)
        vals = sol.sol(y_hi)
        u_e[hi] = vals[0]
        du_e[hi] = vals[1] / (1.0 - y_hi * y_hi)
    if scalar:
        return float(u_e[0]), float(du_e[0])
    return u_e, du_e


def phi0_and_d(y, B, D, s2):
    P2 = 0.5 * (3.0 * y * y - 1.0)
    return 1.0 / B + (s2 / (B + 6.0 * D)) * P2, (3.0 * s2 / (B + 6.0 * D)) * y


def eval_T0_exact(eta, Q, B, D, s2, a1, ai, a2, rho):
    """Exact N -> infinity two-step Jormungand equilibrium curves T_0^-, dT_0^-, T_0^+, dT_0^+, and G_0(eta, eta)."""
    mu = B / D
    u_p, du_p, W0 = conical_u_plus(mu, eta)
    u_e, du_e = conical_u_even(mu, eta)
    phi0, dphi0 = phi0_and_d(eta, B, D, s2)
    s_e = 1.0 + s2 * 0.5 * (3.0 * eta ** 2 - 1.0)
    up_r, dup_r, _ = conical_u_plus(mu, rho)
    p0_r, dp0_r = phi0_and_d(rho, B, D, s2)
    c1_r = ((1.0 - rho ** 2) / W0) * (dp0_r * up_r - p0_r * dup_r)
    c2 = ((1.0 - eta ** 2) / W0) * (phi0 * du_e - dphi0 * u_e)
    dc2 = (s_e * u_e) / (D * W0)
    psi = c2 * u_p
    dpsi = dc2 * u_p + c2 * du_p
    T0_m = Q * ((1.0 - ai) * phi0 - (a2 - ai) * c1_r * u_e + (ai - a1) * psi)
    dT0_m = Q * ((1.0 - ai) * dphi0 - (a2 - ai) * c1_r * du_e + (ai - a1) * dpsi)
    T0_p = Q * ((1.0 - a2) * phi0 + (a2 - a1) * psi)
    dT0_p = Q * ((1.0 - a2) * dphi0 + (a2 - a1) * dpsi)
    return T0_m, dT0_m, T0_p, dT0_p, (u_e * u_p) / (D * W0)


def fv_bvp_solve(M, Q, B, D, s2, a1, ai, a2, rho, eta, edge_flux_q=0.0, edge_flux_dy=0.0):
    """Independent cell-centered 2nd-order finite-volume solver of -D((1-y^2)T')' + B T = Q s(y)(1-alpha)."""
    dy = 1.0 / M
    yc = (np.arange(M) + 0.5) * dy
    ye = np.arange(M + 1) * dy

    def prim_s(y):
        return (1.0 - 0.5 * s2) * y + 0.5 * s2 * y ** 3

    rhs = np.zeros(M)
    for j in range(M):
        yl, yr = ye[j], ye[j + 1]
        pts = sorted(set([yl, yr] + [x for x in (eta, rho) if yl < x < yr]))
        tot = 0.0
        for p0, p1 in zip(pts[:-1], pts[1:]):
            ym = 0.5 * (p0 + p1)
            if eta <= rho:
                alb = a1 if ym < eta else (ai if ym < rho else a2)
            else:
                alb = a1 if ym < eta else a2
            tot += Q * (1.0 - alb) * (prim_s(p1) - prim_s(p0))
        rhs[j] = tot / dy
        if edge_flux_dy > 0.0:
            ov_l = max(yl, eta - 0.5 * edge_flux_dy)
            ov_r = min(yr, eta + 0.5 * edge_flux_dy)
            if ov_r > ov_l:
                rhs[j] += edge_flux_q * (ov_r - ov_l) / dy

    ab = np.zeros((3, M))
    kl = D * (1.0 - ye[:-1] ** 2) / (dy ** 2)
    kr = D * (1.0 - ye[1:] ** 2) / (dy ** 2)
    kl[0] = 0.0
    kr[-1] = 0.0
    ab[1, :] = B + kl + kr
    ab[0, 1:] = -kr[:-1]
    ab[2, :-1] = -kl[1:]
    T = solve_banded((1, 1), ab, rhs, overwrite_ab=True, overwrite_b=True, check_finite=False)
    return yc, T


def galerkin_eval(N_trunc, etas, Q, B, D, s2, a1, ai, a2, rho):
    """N-mode even Legendre Galerkin solution of Walsh (2016) Eqs. (27)-(28)."""
    from numpy.polynomial.legendre import legval, leggauss
    n_q = max(4 * N_trunc + 30, 80)
    xq, wq = leggauss(n_q)
    modes = np.arange(N_trunc + 1)
    lam = B + 2.0 * modes * (2.0 * modes + 1.0) * D
    norm = 4.0 * modes + 1.0
    T0m = np.empty_like(etas)
    T0p = np.empty_like(etas)

    def proj_interval(lo, hi):
        if hi <= lo:
            return np.zeros(N_trunc + 1)
        y = 0.5 * (hi - lo) * xq + 0.5 * (hi + lo)
        w = 0.5 * (hi - lo) * wq
        s_y = 1.0 + 0.5 * s2 * (3.0 * y ** 2 - 1.0)
        res = np.zeros(N_trunc + 1)
        for k in range(N_trunc + 1):
            c = np.zeros(2 * k + 1)
            c[2 * k] = 1.0
            res[k] = np.sum(w * s_y * legval(y, c))
        return res

    I_full = proj_interval(0.0, 1.0)
    I_rho1 = proj_interval(rho, 1.0)
    for idx, eta in enumerate(etas):
        I_0e = proj_interval(0.0, eta)
        P_eta = np.array([legval(eta, [0.0] * (2 * k) + [1.0]) for k in range(N_trunc + 1)])
        c_m = Q * ((1.0 - ai) * I_full + (ai - a1) * I_0e - (a2 - ai) * I_rho1) * norm / lam
        c_p = Q * ((1.0 - a2) * I_full + (a2 - a1) * I_0e) * norm / lam
        T0m[idx] = np.dot(c_m, P_eta)
        T0p[idx] = np.dot(c_p, P_eta)
    return T0m, T0p


def run_part1():
    print("=" * 78)
    print("PART 1: DIFFUSIVE BUDYKO-JORMUNGAND PDE THEORY")
    print("  (Extension of North 1975, JAS 32, 1301 & Cahalan-North 1979, JAS 36, 1178)")
    print("=" * 78)
    t0 = time.time()

    # Walsh (2016) Eq. (40) baseline parameters
    Q_w, B_w, D_w, s2_w = 321.0, 1.9, 0.25, -0.477
    a1_w, ai_w, a2_w, rho_w = 0.32, 0.36, 0.80, 0.35
    mu_w = B_w / D_w

    # 1.1 Hypergeometric / Conical-Function identities (extending North 1975a to two-step albedo)
    tau = math.sqrt(mu_w - 0.25)
    W0_gamma = 2.0 * math.sqrt(math.pi) / (abs(cgamma(0.25 + 0.5j * tau)) ** 2)
    y_chk = np.linspace(0.0, 0.995, 200)
    u_p, du_p, W0_series = conical_u_plus(mu_w, y_chk)
    u_e, du_e = conical_u_even(mu_w, y_chk)
    W_y = (1.0 - y_chk ** 2) * (du_e * u_p - u_e * du_p)
    w_gamma_err = abs(W0_series - W0_gamma) / W0_gamma
    w_inv_err = float(np.max(np.abs(W_y - W0_series)) / W0_series)
    print(f"\n[1.1] Hypergeometric/conical-function identities (North 1975a basis, mu = B/D = {mu_w:.2f}):")
    print(f"  W0 (series) = {W0_series:.15f}, W0 (Gamma) = {W0_gamma:.15f}, rel_err = {w_gamma_err:.2e}")
    print(f"  Max Wronskian invariance error on [0, 0.995] = {w_inv_err:.2e}")
    assert w_gamma_err < 1e-13
    assert w_inv_err < 1e-12

    # Independent 4000-cell FV BVP cross-check of the two-step Jormungand extension
    for eta_t, branch in [(0.15, 'minus'), (0.50, 'plus')]:
        yc, T_fv = fv_bvp_solve(4000, Q_w, B_w, D_w, s2_w, a1_w, ai_w, a2_w, rho_w, eta_t)
        T_fv_eta = float(np.interp(eta_t, yc, T_fv))
        T0m, _, T0p, _, _ = eval_T0_exact(eta_t, Q_w, B_w, D_w, s2_w, a1_w, ai_w, a2_w, rho_w)
        T_ex = T0m if branch == 'minus' else T0p
        err = abs(T_fv_eta - T_ex)
        print(f"  4000-cell FV vs Closed-Form at eta={eta_t:.2f} ({branch}): FV={T_fv_eta:.6f} K, Exact={T_ex:.6f} K, |diff|={err:.2e} K")
        assert err < 5e-6

    # Two-step snow-line derivative jump & Theorem 2 equatorial slope
    _, dT0m_r, _, dT0p_r, G_rr = eval_T0_exact(rho_w, Q_w, B_w, D_w, s2_w, a1_w, ai_w, a2_w, rho_w)
    s_rho = 1.0 + 0.5 * s2_w * (3.0 * rho_w ** 2 - 1.0)
    jump_lhs = dT0m_r - dT0p_r
    jump_rhs = -Q_w * (a2_w - ai_w) * s_rho * G_rr
    jump_err = abs(jump_lhs - jump_rhs)
    _, dT0m_0, _, _, G_00 = eval_T0_exact(0.0, Q_w, B_w, D_w, s2_w, a1_w, ai_w, a2_w, rho_w)
    s_0 = 1.0 - 0.5 * s2_w
    eq_rhs = Q_w * (ai_w - a1_w) * s_0 * G_00
    eq_err = abs(dT0m_0 - eq_rhs)
    print(f"  Two-step snow-line kink jump: LHS={jump_lhs:.6f}, RHS={jump_rhs:.6f} K, |diff|={jump_err:.2e}")
    print(f"  Theorem 2 equatorial slope dT0^-/deta(0+): LHS={dT0m_0:.6f}, RHS={eq_rhs:.6f} K (> 0!), |diff|={eq_err:.2e}")
    assert jump_err < 1e-11
    assert eq_err < 1e-11
    assert dT0m_0 > 0.0

    # 1.2 Theorem 1: Extension of Cahalan & North (1979) to non-self-adjoint dynamic ice-line PDE
    print("\n[1.2] Theorem 1: Non-self-adjoint coupled (T, eta) spectrum & Walsh (eps->0) / Cahalan-North (eps->inf) limits:")
    # (a) Exact resolvent dispersion relation bridging eps -> 0+ and eps -> inf
    R_val = 1.0
    cn_limits = {}
    for eta_eq, lbl in [(0.20, "stable WB"), (0.03, "unstable WB"), (0.60, "stable temp")]:
        _, dT0m, _, dT0p, _ = eval_T0_exact(eta_eq, Q_w, B_w, D_w, s2_w, a1_w, ai_w, a2_w, rho_w)
        T0p_val = dT0m if eta_eq < rho_w else dT0p
        da_e = (ai_w - a1_w) if eta_eq < rho_w else (a2_w - a1_w)
        s_e = 1.0 + 0.5 * s2_w * (3.0 * eta_eq ** 2 - 1.0)
        pref = Q_w * s_e * da_e
        n_modes = np.arange(500)
        mu_n = B_w + 2.0 * n_modes * (2.0 * n_modes + 1.0) * D_w
        w_n = (4.0 * n_modes + 1.0) * (eval_legendre(2 * n_modes, eta_eq) ** 2)

        def char_fn(lam, eps_val):
            s_diff = np.sum(w_n / (mu_n * (mu_n + R_val * lam)))
            inv_eps = 0.0 if np.isinf(eps_val) else (1.0 / eps_val)
            return lam * inv_eps - T0p_val + R_val * lam * pref * s_diff

        lo = -B_w / R_val + 1e-6
        hi = 50.0
        lam_CN = brentq(lambda l: char_fn(l, np.inf), lo, hi)
        lam_slow = brentq(lambda l: char_fn(l, 1e-3), lo, hi)
        lam_med = brentq(lambda l: char_fn(l, 1.0), lo, hi)
        lam_fast = brentq(lambda l: char_fn(l, 1e6), lo, hi)
        cn_limits[eta_eq] = lam_CN
        fen_ratio = lam_slow / (1e-3 * T0p_val)
        cn_err = abs(lam_fast - lam_CN)
        print(f"  eta*={eta_eq:.2f} ({lbl:11s}, T0'={T0p_val:+8.3f} K): "
              f"eps=1e-3 -> lam/(eps*T0')={fen_ratio:.4f}; eps=1 -> lam={lam_med:+.6f}; "
              f"eps=1e6 -> lam={lam_fast:+.6f} vs CN79={lam_CN:+.6f} (|diff|={cn_err:.2e})")
        assert abs(fen_ratio - 1.0) < 0.05
        assert cn_err < 1e-5
        assert (lam_CN < 0.0) == (T0p_val < 0.0)
        assert (lam_med < 0.0) == (T0p_val < 0.0)

    # (b) Direct 200-cell coupled (T, eta) FV Jacobian check across R, eps (including large eps -> CN79)
    M_sp = 200
    dy = 1.0 / M_sp
    ye = np.arange(M_sp + 1) * dy
    kl = D_w * (1.0 - ye[:-1] ** 2) / (dy ** 2)
    kr = D_w * (1.0 - ye[1:] ** 2) / (dy ** 2)
    kl[0] = 0.0
    kr[-1] = 0.0
    L_mat = np.diag(-(B_w + kl + kr)) + np.diag(kr[:-1], 1) + np.diag(kl[1:], -1)
    for eta_eq, expect_stable in [(0.20, True), (0.03, False)]:
        _, T_eq = fv_bvp_solve(M_sp, Q_w, B_w, D_w, s2_w, a1_w, ai_w, a2_w, rho_w, eta_eq)
        j_e = int(round(eta_eq / dy))
        dT_dy = (T_eq[j_e] - T_eq[j_e - 1]) / dy
        s_e = 1.0 + 0.5 * s2_w * (3.0 * eta_eq ** 2 - 1.0)
        d_alpha = ai_w - a1_w
        b_vec = np.zeros(M_sp)
        b_vec[j_e - 1] = 0.5 * Q_w * s_e * d_alpha / dy
        b_vec[j_e] = 0.5 * Q_w * s_e * d_alpha / dy
        c_vec = np.zeros(M_sp)
        c_vec[j_e - 1] = 0.5
        c_vec[j_e] = 0.5
        max_im_all = 0.0
        for R_c, eps_c in [(0.1, 1.0), (1.0, 1.0), (10.0, 0.05), (1.0, 1e4)]:
            J = np.zeros((M_sp + 1, M_sp + 1))
            J[:M_sp, :M_sp] = L_mat / R_c
            J[:M_sp, M_sp] = b_vec / R_c
            J[M_sp, :M_sp] = eps_c * c_vec
            J[M_sp, M_sp] = eps_c * dT_dy
            evs = eigvals(J)
            max_im = float(np.max(np.abs(np.imag(evs))))
            max_re = float(np.max(np.real(evs)))
            max_im_all = max(max_im_all, max_im)
            assert max_im < 1e-10, f"Found nonzero Im(lambda)={max_im}"
            if expect_stable:
                assert max_re < 0.0, f"Expected stable at eta={eta_eq}, got max_re={max_re}"
            else:
                assert max_re > 0.0, f"Expected unstable at eta={eta_eq}, got max_re={max_re}"
            if R_c == 10.0 and eps_c == 0.05:
                re_slow = max_re
            if R_c == 1.0 and eps_c == 1e4:
                re_cn_fv = max_re
        rel_fv_cn = abs(re_cn_fv - cn_limits[eta_eq]) / abs(cn_limits[eta_eq])
        print(f"  200-cell FV Jacobian at eta={eta_eq:.2f} ({'stable WB' if expect_stable else 'unstable '}): "
              f"max|Im|={max_im_all:.2e}, (R=10,eps=0.05) maxRe={re_slow:+.5f}, "
              f"(R=1,eps=1e4) FV={re_cn_fv:+.6f} vs CN79={cn_limits[eta_eq]:+.6f} (rel={rel_fv_cn:.2e})")
        assert rel_fv_cn < 0.025

    # 1.3 Audit of Walsh (2016) Eq. (40) Galerkin truncations (N = 1, 2, 5, 20 vs N -> inf)
    print("\n[1.3] Audit of Walsh (2016) Eq. (40) Galerkin truncations vs N -> inf:")
    etas_m = np.linspace(1e-4, rho_w, 400)
    etas_p = np.linspace(rho_w, 0.995, 400)
    T0m_ex, dT0m_ex, _, _, _ = eval_T0_exact(etas_m, Q_w, B_w, D_w, s2_w, a1_w, ai_w, a2_w, rho_w)
    _, _, T0p_ex, dT0p_ex, _ = eval_T0_exact(etas_p, Q_w, B_w, D_w, s2_w, a1_w, ai_w, a2_w, rho_w)
    sc = np.where((dT0m_ex[:-1] >= 0) & (dT0m_ex[1:] < 0))[0][0]
    eta_sn_ex = brentq(lambda e: eval_T0_exact(e, Q_w, B_w, D_w, s2_w, a1_w, ai_w, a2_w, rho_w)[1], etas_m[sc], etas_m[sc + 1])
    A_sn_ex = B_w * eval_T0_exact(eta_sn_ex, Q_w, B_w, D_w, s2_w, a1_w, ai_w, a2_w, rho_w)[0]
    A_0_ex = B_w * eval_T0_exact(0.0, Q_w, B_w, D_w, s2_w, a1_w, ai_w, a2_w, rho_w)[0]
    A_rho_ex = B_w * eval_T0_exact(rho_w, Q_w, B_w, D_w, s2_w, a1_w, ai_w, a2_w, rho_w)[0]
    sp = np.where((dT0p_ex[:-1] >= 0) & (dT0p_ex[1:] < 0))[0][0]
    eta_tp_ex = brentq(lambda e: eval_T0_exact(e, Q_w, B_w, D_w, s2_w, a1_w, ai_w, a2_w, rho_w)[3], etas_p[sp], etas_p[sp + 1])
    A_tp_ex = B_w * eval_T0_exact(eta_tp_ex, Q_w, B_w, D_w, s2_w, a1_w, ai_w, a2_w, rho_w)[2]
    dA_wb_ex = A_sn_ex - A_rho_ex
    dA_acc_ex = A_sn_ex - A_tp_ex

    gal_res = {}
    for N_t in [1, 2, 5, 20]:
        Tm_g, _ = galerkin_eval(N_t, etas_m, Q_w, B_w, D_w, s2_w, a1_w, ai_w, a2_w, rho_w)
        _, Tp_g = galerkin_eval(N_t, etas_p, Q_w, B_w, D_w, s2_w, a1_w, ai_w, a2_w, rho_w)
        im = int(np.argmax(Tm_g))
        ip = int(np.argmax(Tp_g))
        A_sn_g = B_w * Tm_g[im]
        phi_sn_g = math.degrees(math.asin(etas_m[im]))
        A_rho_g = B_w * Tm_g[-1]
        A_tp_g = B_w * Tp_g[ip]
        dA_wb_g = A_sn_g - A_rho_g
        rel_err_pct = 100.0 * (dA_wb_g - dA_wb_ex) / dA_wb_ex
        gal_res[N_t] = (A_sn_g, phi_sn_g, A_rho_g, A_tp_g, dA_wb_g, rel_err_pct)
        print(f"  N={N_t:3d}: A_SN,WB={A_sn_g:7.3f} (phi_SN={phi_sn_g:4.2f}d), A(rho)={A_rho_g:7.3f}, "
              f"A_SN,temp={A_tp_g:7.3f}, dA_WB={dA_wb_g:6.3f} W/m2 (err={rel_err_pct:+6.2f}%)")
    print(f"  EXACT: A_SN,WB={A_sn_ex:7.3f} (phi_SN={math.degrees(math.asin(eta_sn_ex)):4.2f}d), A(rho)={A_rho_ex:7.3f}, "
          f"A_SN,temp={A_tp_ex:7.3f}, dA_WB={dA_wb_ex:6.3f} W/m2, dA_acc={dA_acc_ex:+6.3f} W/m2, A(0)={A_0_ex:7.3f}")
    assert gal_res[1][5] < -60.0
    assert -25.0 < gal_res[2][5] < -15.0
    assert gal_res[5][4] > dA_wb_ex + 0.5
    assert abs(gal_res[20][5]) < 1.0

    # 1.4 Theorem 3: SICI-aware Cryogenian Existence vs. Accessibility Phase Diagram
    print("\n[1.4] Theorem 3: Cryogenian Existence vs. Accessibility Phase Diagram (SICI-exact):")
    print("  Abbot (2011)/ESD (2024): a2=0.79, ai=0.45 (Delta_a_sb=0.34), Q=321.25 (S0=1285), B=1.9, s2=-0.482")
    Q_c, B_c, s2_c, ai_c, a2_c = 1285.0 / 4.0, 1.9, -0.482, 0.45, 0.79

    def exact_A_warm_global(Q, B, D, s2, a1, a2):
        etas = np.linspace(0.02, 0.998, 120)
        _, _, T0p, dT0p, _ = eval_T0_exact(etas, Q, B, D, s2, a1, a1, a2, 0.5)
        phi0_1 = 1.0 / B + s2 / (B + 6.0 * D)
        T0_pole = Q * (1.0 - a1) * phi0_1
        sc = np.where((dT0p[:-1] >= 0) & (dT0p[1:] <= 0))[0]
        if len(sc) > 0:
            i0 = int(sc[-1])
            eta_int = brentq(lambda e: eval_T0_exact(e, Q, B, D, s2, a1, a1, a2, 0.5)[3], etas[i0], etas[i0 + 1])
            T0_int = eval_T0_exact(eta_int, Q, B, D, s2, a1, a1, a2, 0.5)[2]
        else:
            eta_int, T0_int = 1.0, T0_pole

        def A_warm_for_rho(rho):
            if eta_int >= rho and T0_int >= T0_pole:
                return B * T0_int, eta_int, False
            if T0_pole >= eval_T0_exact(rho, Q, B, D, s2, a1, a1, a2, rho)[2]:
                return B * T0_pole, 1.0, True
            return B * eval_T0_exact(rho, Q, B, D, s2, a1, a1, a2, rho)[2], rho, False
        return A_warm_for_rho

    def fast_wb_metrics(Q, B, D, s2, a1, ai, a2, rho, A_warm_fn):
        A_warm, eta_warm, is_sici = A_warm_fn(rho)
        etas = np.linspace(1e-4, rho, 240)
        T0m, dT0m, _, _, _ = eval_T0_exact(etas, Q, B, D, s2, a1, ai, a2, rho)
        if np.min(dT0m) >= 0.0:
            return dict(exists=False, accessible=False, is_sici=is_sici, dA_wb=0.0, dA_acc=np.nan, basir_deg=0.0)
        i0 = int(np.where((dT0m[:-1] >= 0) & (dT0m[1:] < 0))[0][0])
        eta_sn = brentq(lambda e: eval_T0_exact(e, Q, B, D, s2, a1, ai, a2, rho)[1], etas[i0], etas[i0 + 1])
        A_sn = B * eval_T0_exact(eta_sn, Q, B, D, s2, a1, ai, a2, rho)[0]
        pc = np.where((dT0m[:-1] <= 0) & (dT0m[1:] > 0))[0]
        if len(pc) > 0:
            j0 = int(pc[0])
            eta_lo = brentq(lambda e: eval_T0_exact(e, Q, B, D, s2, a1, ai, a2, rho)[1], etas[j0], etas[j0 + 1])
            A_lo = B * eval_T0_exact(eta_lo, Q, B, D, s2, a1, ai, a2, rho)[0]
        else:
            eta_lo = rho
            A_lo = B * eval_T0_exact(rho, Q, B, D, s2, a1, ai, a2, rho)[0]
        return dict(exists=True, accessible=(A_sn > A_warm), is_sici=is_sici,
                    dA_wb=A_sn - A_lo, dA_acc=A_sn - A_warm,
                    basir_deg=math.degrees(math.asin(eta_lo) - math.asin(eta_sn)))

    def fast_da_min(B, D, s2, a1, ai, rho):
        mu = B / D
        etas = np.linspace(1e-4, rho, 240)
        u_p, du_p, W0 = conical_u_plus(mu, etas)
        u_e, du_e = conical_u_even(mu, etas)
        phi0, dphi0 = phi0_and_d(etas, B, D, s2)
        s_e = 1.0 + 0.5 * s2 * (3.0 * etas ** 2 - 1.0)
        up_r, dup_r, _ = conical_u_plus(mu, rho)
        p0_r, dp0_r = phi0_and_d(rho, B, D, s2)
        c1_r = ((1.0 - rho ** 2) / W0) * (dp0_r * up_r - p0_r * dup_r)
        c2 = ((1.0 - etas ** 2) / W0) * (phi0 * du_e - dphi0 * u_e)
        dpsi = (s_e * u_e / (D * W0)) * u_p + c2 * du_p
        ratio = ((1.0 - ai) * dphi0 + (ai - a1) * dpsi) / (c1_r * du_e)
        return float(np.min(ratio))

    # Critical accessibility diffusivity curve D_acc(alpha_1) at phi_rho = 20 deg
    rho_20 = math.sin(math.radians(20.0))
    D_acc_curve = {}
    print("\n  Exact accessibility diffusivity boundary D < D_acc(alpha_1) at phi_rho = 20 deg:")
    for a1_v in [0.07, 0.10, 0.20, 0.32]:
        def dA_acc_D(Dv):
            Aw = exact_A_warm_global(Q_c, B_c, Dv, s2_c, a1_v, a2_c)
            return fast_wb_metrics(Q_c, B_c, Dv, s2_c, a1_v, ai_c, a2_c, rho_20, Aw)['dA_acc']
        D_acc = brentq(dA_acc_D, 0.10, 0.45, xtol=1e-6)
        D_acc_curve[a1_v] = D_acc
        print(f"    alpha_1 = {a1_v:.2f}: accessible at phi_rho=20 deg iff D < D_acc = {D_acc:.4f} W m^-2 K^-1")
    assert D_acc_curve[0.07] < D_acc_curve[0.10] < D_acc_curve[0.20] < D_acc_curve[0.32]
    assert 0.20 < D_acc_curve[0.07] < 0.25
    assert 0.25 < D_acc_curve[0.20] < 0.30
    assert 0.30 < D_acc_curve[0.32] < 0.35

    phase_table = {}
    cases = [
        (0.32, [0.20, 0.25, 0.30, 0.35, 0.38]),
        (0.20, [0.20, 0.25, 0.30, 0.35, 0.38]),
        (0.07, [0.20, 0.25, 0.30, 0.35, 0.38]),
        (0.10, [0.3355]),  # Sengupta et al. (2026) Table A.2 dry D_eff & alpha_o
    ]
    for a1_c, D_list in cases:
        lbl = "Sengupta Table A.2 (a1=0.10)" if a1_c == 0.10 else f"Ocean albedo a1 = {a1_c:.2f}"
        print(f"\n  [{lbl}]:")
        for D_c in D_list:
            Aw_fn = exact_A_warm_global(Q_c, B_c, D_c, s2_c, a1_c, a2_c)
            rho_ex = brentq(lambda rv: fast_da_min(B_c, D_c, s2_c, a1_c, ai_c, rv) - (a2_c - ai_c), 0.02, 0.85)
            phi_ex = math.degrees(math.asin(rho_ex))
            rhos = np.linspace(rho_ex + 1e-4, 0.85, 60)
            vals = [fast_wb_metrics(Q_c, B_c, D_c, s2_c, a1_c, ai_c, a2_c, rv, Aw_fn)['dA_acc'] for rv in rhos]
            phi_acc, basir_min, is_sici = np.nan, np.nan, False
            for k in range(len(rhos) - 1):
                if vals[k] <= 0.0 and vals[k + 1] > 0.0:
                    rho_acc = brentq(lambda rv: fast_wb_metrics(Q_c, B_c, D_c, s2_c, a1_c, ai_c, a2_c, rv, Aw_fn)['dA_acc'],
                                     rhos[k], rhos[k + 1])
                    phi_acc = math.degrees(math.asin(rho_acc))
                    ra = fast_wb_metrics(Q_c, B_c, D_c, s2_c, a1_c, ai_c, a2_c, rho_acc, Aw_fn)
                    basir_min = ra['basir_deg']
                    is_sici = ra['is_sici']
                    break
            r20 = fast_wb_metrics(Q_c, B_c, D_c, s2_c, a1_c, ai_c, a2_c, rho_20, Aw_fn)
            st20 = "ACC" if r20['accessible'] else ("HID" if r20['exists'] else "NON")
            phase_table[(a1_c, D_c)] = (phi_ex, phi_acc, basir_min, is_sici, st20, r20['dA_wb'], r20['dA_acc'])
            print(f"    D={D_c:.4f} (SICI={str(is_sici):5s}): phi_ex={phi_ex:5.2f}d, phi_acc={phi_acc:5.2f}d "
                  f"(BASIR_min={basir_min:5.2f}d) | at 20d: {st20} (dA_WB={r20['dA_wb']:5.2f}, dA_acc={r20['dA_acc']:+6.2f} W/m2)")

    # Key Pillar I assertions (including low-albedo ACC cases at sufficiently weak D!)
    assert phase_table[(0.32, 0.25)][4] == "ACC"
    assert phase_table[(0.32, 0.30)][4] == "ACC"
    assert phase_table[(0.32, 0.35)][4] == "HID"
    assert phase_table[(0.20, 0.25)][4] == "ACC"
    assert phase_table[(0.20, 0.30)][4] == "HID"
    assert phase_table[(0.07, 0.20)][4] == "ACC"
    assert phase_table[(0.07, 0.25)][4] == "HID"
    assert 30.0 < phase_table[(0.10, 0.3355)][1] < 35.0
    assert phase_table[(0.10, 0.3355)][4] == "HID"

    # Exact Q-scaling invariance (Sturtian S0=1285 vs Marinoan S0=1299 W/m^2)
    Aw_st = exact_A_warm_global(1285.0 / 4.0, B_c, 0.25, s2_c, 0.32, a2_c)
    Aw_ma = exact_A_warm_global(1299.0 / 4.0, B_c, 0.25, s2_c, 0.32, a2_c)
    r_st = fast_wb_metrics(1285.0 / 4.0, B_c, 0.25, s2_c, 0.32, ai_c, a2_c, rho_20, Aw_st)
    r_ma = fast_wb_metrics(1299.0 / 4.0, B_c, 0.25, s2_c, 0.32, ai_c, a2_c, rho_20, Aw_ma)
    ratio_q = r_ma['dA_wb'] / r_st['dA_wb']
    assert abs(ratio_q - 1299.0 / 1285.0) < 1e-10
    print(f"\n  Sturtian vs Marinoan exact Q-scaling (a1=0.32, D=0.25, phi_rho=20d):")
    print(f"    Sturtian dA_WB={r_st['dA_wb']:.3f} (dA_acc={r_st['dA_acc']:.3f}, CO2_acc={math.exp(r_st['dA_acc']/5.35):.2f}x), "
          f"Marinoan dA_WB={r_ma['dA_wb']:.3f} W/m2 (ratio={ratio_q:.6f} == 1299/1285)")

    # 1.5 Theorem 4: Application of North (1975a) / North et al. (1981 Sect. 7) Green's-function edge-flux perturbation
    print("\n[1.5] Theorem 4: Green's-function edge-flux amplification at lat = 15 deg (applying North et al. 1981 Sect. 7):")
    eta_15 = math.sin(math.radians(15.0))
    for D_c in [0.25, 0.30, 0.3355, 0.38]:
        G_15 = eval_T0_exact(eta_15, Q_c, B_c, D_c, s2_c, 0.32, ai_c, a2_c, rho_20)[4]
        BG = B_c * G_15
        dA_1pw = BG * 3.92
        dA_va12 = BG * (-52.5) * 0.067
        dA_s26 = BG * (-8.6) * 0.032
        print(f"  D={D_c:.4f}: G_0={G_15:.4f} K/(W/m2), B*G_0={BG:.3f} | 1 PW={dA_1pw:+.2f}, VA12(-52.5,4d)={dA_va12:+.2f}, S26(-8.6,1.86d)={dA_s26:+.2f} W/m2")
    yc0, T_base = fv_bvp_solve(2000, Q_c, B_c, 0.25, s2_c, 0.32, ai_c, a2_c, rho_20, eta_15)
    _, T_pert = fv_bvp_solve(2000, Q_c, B_c, 0.25, s2_c, 0.32, ai_c, a2_c, rho_20, eta_15,
                             edge_flux_q=-52.5, edge_flux_dy=0.002)
    dA_fv = B_c * (float(np.interp(eta_15, yc0, T_pert)) - float(np.interp(eta_15, yc0, T_base)))
    G_15_025 = eval_T0_exact(eta_15, Q_c, B_c, 0.25, s2_c, 0.32, ai_c, a2_c, rho_20)[4]
    dA_th = B_c * G_15_025 * (-52.5) * 0.002
    rel_p = abs(dA_fv - dA_th) / abs(dA_th)
    print(f"  Direct 2000-cell FV cross-check (dy=0.002): FV={dA_fv:+.5f}, Green={dA_th:+.5f} W/m2 (rel_err={rel_p:.2e})")
    assert rel_p < 2e-3
    print(f"[PART 1 PASSED in {time.time() - t0:.2f} s]\n")


# =============================================================================
# PART 2: CONTINUUM (N -> INFINITY) SEA-ICE & SNOW DIURNAL MELT-RATCHET THEORY
# =============================================================================

SIGMA = 5.670374419e-8
DAY = 86400.0
OMEGA = 2.0 * math.pi / DAY

WINTON = dict(rho_i=905.0, rho_s=330.0, C0=2100.0, L=334.0e3,
              k_i=2.03, k_s=0.31, mu=0.054, S_ice=1.0, T_b=-1.8, eps=1.0)
ICONA = dict(rho_i=917.0, rho_s=300.0, C0=2106.0, L=333.7e3,
             k_i=2.1656, k_s=0.31, mu=0.054, S_ice=5.0, T_b=-1.8, eps=0.996)


def exact_two_layer_admittance(h_s, h_i, const=WINTON):
    C0 = const['C0']
    k_i, rho_i = const['k_i'], const['rho_i']
    k_s, rho_s = const['k_s'], const['rho_s']
    delta_i = math.sqrt(2.0 * k_i / (OMEGA * rho_i * C0))
    delta_s = math.sqrt(2.0 * k_s / (OMEGA * rho_s * C0))
    Y_i_inf = math.sqrt(OMEGA * rho_i * C0 * k_i) * np.exp(1j * math.pi / 4.0)
    Y_s_inf = math.sqrt(OMEGA * rho_s * C0 * k_s) * np.exp(1j * math.pi / 4.0)
    z_i = (1.0 + 1j) * h_i / delta_i
    Y_ice = Y_i_inf / np.tanh(z_i) if np.real(z_i) < 20.0 else Y_i_inf
    if h_s <= 0.0:
        return Y_ice, delta_i, delta_s
    z_s = (1.0 + 1j) * h_s / delta_s
    th_s = np.tanh(z_s)
    Y_tot = Y_s_inf * (Y_ice + Y_s_inf * th_s) / (Y_s_inf + Y_ice * th_s)
    return Y_tot, delta_i, delta_s


def carslaw_jaeger_night(F_night, lam, effusivity, tau_n=43200.0):
    beta = lam * math.sqrt(tau_n) / effusivity
    e_erfc = float(erfcx(beta))
    theta_min = -(F_night / lam) * (1.0 - e_erfc)
    mean_frac = 1.0 - (e_erfc - 1.0 + 2.0 * beta / math.sqrt(math.pi)) / (beta ** 2)
    theta_avg = -(F_night / lam) * mean_frac
    return theta_min, theta_avg, beta


def solve_column_diurnal(N_ice=64, N_snow=0, h_i=4.0, h_s=0.0,
                         F_const=250.0, F_sw_amp=600.0, alpha=0.45,
                         I_frac=0.0, beer_lambert=False, kappa_opt=1.5,
                         brine_mode='all', h_surf=0.0, const=WINTON,
                         uniform_grid=True, dt=600.0, n_days=14, spinup_days=7,
                         T_init='horner', Ts_init=-2.0,
                         accelerate_pss=False, pss_tol=1e-4, record_days=None):
    """
    Implicit backward-Euler FV solver for 1D vertical snow-ice diurnal thermodynamics.
    When accelerate_pss=True (with I_eff == 0), uses the exact periodic-steady-state
    identity that daily-mean T(z) obeys steady piecewise-linear conduction between Ts_mean
    and T_b to eliminate slow multi-hundred-day deep-ice relaxation, followed by unperturbed
    daily integration until both |dE_drift| < pss_tol and day-to-day |dQtop| < pss_tol.
    """
    rho_i = const['rho_i']; rho_s = const['rho_s']; C0 = const['C0']; L = const['L']
    k_i = const['k_i']; k_s = const['k_s']; mu = const['mu']; S_ice = const['S_ice']
    T_b = const['T_b']; eps = const['eps']; T0K = 273.15
    C_surf = rho_i * C0 * h_surf
    T_m = 0.0 if (h_s > 0.0 or S_ice == 0.0 or N_ice == 0) else -mu * S_ice
    spd = int(round(DAY / dt))

    t_frac = (np.arange(spd) * dt) / DAY
    F_sw_day = (1.0 - alpha) * np.maximum(F_sw_amp * np.cos(2.0 * math.pi * (t_frac - 0.5)), 0.0)
    F_in_disc = F_const + float(np.mean(F_sw_day))

    if N_ice == 0:
        T_s = -5.0 if T_init == 'horner' else Ts_init
        K_eff = 1.0 / (h_s / k_s + h_i / k_i)
        n_steps = n_days * spd
        sp_steps = spinup_days * spd
        Qt, Qb, LW, Ts_l = [], [], [], []
        E_start = C_surf * T_s
        for st in range(n_steps):
            if st == sp_steps:
                E_start = C_surf * T_s
            F_sw_abs = F_sw_day[st % spd]
            Tn = T_s
            for _ in range(10):
                Tk = Tn + T0K
                res = C_surf * (Tn - T_s) / dt - (F_const + F_sw_abs - eps * SIGMA * Tk ** 4 + K_eff * (T_b - Tn))
                jac = C_surf / dt + 4.0 * eps * SIGMA * Tk ** 3 + K_eff
                dT = -res / jac; Tn += dT
                if abs(dT) < 1e-12:
                    break
            if Tn > T_m:
                Tn = T_m; FS = K_eff * (T_b - Tn)
                Q_top = max(F_const + F_sw_abs - eps * SIGMA * (Tn + T0K) ** 4 + FS - C_surf * (Tn - T_s) / dt, 0.0)
            else:
                FS = K_eff * (T_b - Tn); Q_top = 0.0
            T_s = Tn
            if st >= sp_steps:
                Qt.append(Q_top); Qb.append(-FS); LW.append(eps * SIGMA * (T_s + T0K) ** 4); Ts_l.append(T_s)
        E_end = C_surf * T_s
        dE_drift = (E_end - E_start) / ((n_days - spinup_days) * DAY)
        return dict(Qtop=float(np.mean(Qt)), Qbot=float(np.mean(Qb)), LW=float(np.mean(LW)),
                    Ts_mean=float(np.mean(Ts_l)), Ts_min=float(np.min(Ts_l)),
                    dE_drift=dE_drift, day_diff=0.0, dz1_mm=np.inf, F_in_disc=F_in_disc)

    dz_list, is_snow = [], []
    if h_s > 0.0 and N_snow > 0:
        if uniform_grid:
            dz_s = np.full(N_snow, h_s / N_snow)
        else:
            r_s = 1.06; ws = r_s ** np.arange(N_snow); dz_s = h_s * ws / np.sum(ws)
        dz_list.extend(dz_s); is_snow.extend([True] * N_snow)
    if uniform_grid:
        dz_i = np.full(N_ice, h_i / N_ice)
    else:
        r_i = 1.08 if N_ice == 64 else (1.06 if N_ice == 128 else 1.04)
        wi = r_i ** np.arange(N_ice); dz_i = h_i * wi / np.sum(wi)
    dz_list.extend(dz_i); is_snow.extend([False] * N_ice)
    dz = np.array(dz_list); is_snow = np.array(is_snow, dtype=bool); M = len(dz)

    k_lay = np.where(is_snow, k_s, k_i)
    rho_lay = np.where(is_snow, rho_s, rho_i)
    if brine_mode == 'top_only':
        has_brine = np.zeros(M, dtype=bool)
        has_brine[int(np.argmax(~is_snow))] = (S_ice > 0.0)
    elif brine_mode == 'all':
        has_brine = (~is_snow) & (S_ice > 0.0)
    else:
        has_brine = np.zeros(M, dtype=bool)

    R_snow_ml = (h_s / k_s) if (h_s > 0.0 and N_snow == 0) else 0.0
    K_top = 1.0 / (R_snow_ml + 0.5 * dz[0] / k_lay[0])
    K_int = 1.0 / (0.5 * dz[:-1] / k_lay[:-1] + 0.5 * dz[1:] / k_lay[1:])
    K_bot = k_lay[-1] / (0.5 * dz[-1])

    sw_w = np.zeros(M)
    I_eff = I_frac if h_s == 0.0 else 0.0
    if I_eff > 0.0:
        if beer_lambert:
            ze = np.concatenate([[0.0], np.cumsum(dz)])
            sw_w = np.exp(-kappa_opt * ze[:-1]) - np.exp(-kappa_opt * ze[1:])
        else:
            if N_ice == 2 and N_snow == 0:
                sw_w[0] = 1.0
            else:
                zm = np.cumsum(dz) - 0.5 * dz
                mu_m = (~is_snow) & (zm < 0.5 * h_i)
                sw_w[mu_m] = dz[mu_m] / np.sum(dz[mu_m])

    # Precompute steady conductive profile basis: T_lin(Ts_bar) = alpha_lin * Ts_bar + beta_lin * T_b
    ab_lin = np.zeros((3, M)); diag_l = np.zeros(M)
    diag_l[0] += K_top; diag_l[1:] += K_int; diag_l[:-1] += K_int; diag_l[-1] += K_bot
    ab_lin[1, :] = diag_l; ab_lin[2, :-1] = -K_int; ab_lin[0, 1:] = -K_int
    rhs_a = np.zeros(M); rhs_a[0] = K_top
    alpha_lin = solve_banded((1, 1), ab_lin, rhs_a)
    beta_lin = 1.0 - alpha_lin

    z_mid = np.cumsum(dz) - 0.5 * dz
    if T_init == 'horner':
        if N_ice == 2 and N_snow == 0:
            T = np.array([-8.0, -4.0])
        else:
            T = np.interp(z_mid, [0.0, 0.25 * h_i, 0.75 * h_i, h_i], [-8.0, -8.0, -4.0, T_b])
        T_s = -8.0
    else:
        Ts0 = Ts_init
        if accelerate_pss and Ts_init is None:
            Ts0 = min((F_in_disc / (eps * SIGMA)) ** 0.25 - T0K, -2.0)
        prof = alpha_lin * Ts0 + beta_lin * T_b
        T = np.minimum(prof, min(T_m - 0.02, -0.05))
        T_s = Ts0

    cap0 = rho_lay * dz * C0
    brine_c = np.where(has_brine, rho_lay * dz * L * mu * S_ice, 0.0)
    any_brine = bool(np.any(has_brine))
    inv_dt = 1.0 / dt
    diag_K = np.zeros(M)
    diag_K[0] += K_top; diag_K[1:] += K_int; diag_K[:-1] += K_int; diag_K[-1] += K_bot

    def energy(T_arr, Ts_v):
        return float(np.sum(cap0 * T_arr - brine_c / T_arr) + C_surf * Ts_v)

    def step_impl(T_old, Ts_old, F_sw_abs, clamped):
        if not clamped:
            x = np.empty(M + 1); x[0] = Ts_old; x[1:] = T_old
            F = np.empty(M + 1)
            ab = np.zeros((3, M + 1))
            ft = np.empty(M); fb = np.empty(M)
            for _ in range(12):
                Ts_n = x[0]; Tn = np.minimum(x[1:], -1e-4); x[1:] = Tn
                Tk = Ts_n + T0K
                F[0] = (C_surf * inv_dt) * (Ts_n - Ts_old) - (F_const + (1.0 - I_eff) * F_sw_abs - eps * SIGMA * Tk ** 4) - K_top * (Tn[0] - Ts_n)
                ab[0, 0] = 0.0; ab[1, 0] = C_surf * inv_dt + 4.0 * eps * SIGMA * Tk ** 3 + K_top; ab[0, 1] = -K_top
                dE_dt = (cap0 * (Tn - T_old) - brine_c * (1.0 / Tn - 1.0 / T_old)) * inv_dt
                dE_dT = (cap0 + brine_c / (Tn * Tn)) * inv_dt
                ft[0] = K_top * (Ts_n - Tn[0]); ft[1:] = K_int * (Tn[:-1] - Tn[1:])
                fb[:-1] = K_int * (Tn[1:] - Tn[:-1]); fb[-1] = K_bot * (T_b - Tn[-1])
                F[1:] = dE_dt - ft - fb - I_eff * F_sw_abs * sw_w
                ab[1, 1:] = dE_dT + diag_K
                ab[2, 0] = -K_top; ab[2, 1:-1] = -K_int; ab[2, -1] = 0.0; ab[0, 2:] = -K_int
                dx = solve_banded((1, 1), ab, -F, overwrite_ab=False, overwrite_b=True, check_finite=False)
                a_s = 1.0
                if any_brine:
                    Tc = Tn + dx[1:]; bad = has_brine & (Tc >= -1e-4)
                    if np.any(bad):
                        a_s = min(a_s, 0.5 * np.min((-1e-4 - Tn[bad]) / dx[1:][bad]))
                x += a_s * dx
                if np.max(np.abs(dx)) < 1e-11:
                    break
            return x[0], x[1:]
        else:
            Ts_n = T_m; Tn = T_old.copy()
            F = np.empty(M)
            ab = np.zeros((3, M))
            ft = np.empty(M); fb = np.empty(M)
            for _ in range(12):
                Tn = np.minimum(Tn, -1e-4)
                dE_dt = (cap0 * (Tn - T_old) - brine_c * (1.0 / Tn - 1.0 / T_old)) * inv_dt
                dE_dT = (cap0 + brine_c / (Tn * Tn)) * inv_dt
                ft[0] = K_top * (Ts_n - Tn[0]); ft[1:] = K_int * (Tn[:-1] - Tn[1:])
                fb[:-1] = K_int * (Tn[1:] - Tn[:-1]); fb[-1] = K_bot * (T_b - Tn[-1])
                F[:] = dE_dt - ft - fb - I_eff * F_sw_abs * sw_w
                ab[0, 0] = 0.0; ab[1, :] = dE_dT + diag_K
                ab[2, :-1] = -K_int; ab[2, -1] = 0.0; ab[0, 1:] = -K_int
                dx = solve_banded((1, 1), ab, -F, overwrite_ab=False, overwrite_b=True, check_finite=False)
                a_s = 1.0
                if any_brine:
                    Tc = Tn + dx; bad = has_brine & (Tc >= -1e-4)
                    if np.any(bad):
                        a_s = min(a_s, 0.5 * np.min((-1e-4 - Tn[bad]) / dx[bad]))
                Tn += a_s * dx
                if np.max(np.abs(dx)) < 1e-11:
                    break
            return Ts_n, Tn

    def run_one_day(T_in, Ts_in):
        T_c, Ts_c = T_in.copy(), float(Ts_in)
        E0 = energy(T_c, Ts_c)
        Qt_d = 0.0; Qb_d = 0.0; LW_d = 0.0; Ts_sum = 0.0; Ts_min = 1e9
        T_sum = np.zeros(M)
        for s_idx in range(spd):
            F_sw_abs = F_sw_day[s_idx]
            Ts_n, Tn = step_impl(T_c, Ts_c, F_sw_abs, False)
            if Ts_n > T_m:
                Ts_n, Tn = step_impl(T_c, Ts_c, F_sw_abs, True)
                FS = K_top * (Tn[0] - Ts_n)
                Q_top = max(F_const + (1.0 - I_eff) * F_sw_abs - eps * SIGMA * (Ts_n + T0K) ** 4 + FS - C_surf * (Ts_n - Ts_c) * inv_dt, 0.0)
            else:
                Q_top = 0.0
            Ts_c, T_c = Ts_n, Tn
            Qt_d += Q_top
            Qb_d += K_bot * (Tn[-1] - T_b)
            LW_d += eps * SIGMA * (Ts_c + T0K) ** 4
            Ts_sum += Ts_c
            if Ts_c < Ts_min:
                Ts_min = Ts_c
            T_sum += T_c
        E1 = energy(T_c, Ts_c)
        return (T_c, Ts_c, Qt_d / spd, Qb_d / spd, LW_d / spd, Ts_sum / spd, Ts_min,
                (E1 - E0) / DAY, T_sum / spd)

    if accelerate_pss:
        assert I_eff == 0.0, "Mean-profile PSS accelerator requires I_eff == 0"
        q_top = 0.0
        for outer in range(30):
            for _ in range(2):
                T, T_s, q_top, q_bot, lw, ts_m, ts_min, dE, T_mean = run_one_day(T, T_s)
            if abs(dE) < pss_tol:
                break
            T_target_mean = alpha_lin * ts_m + beta_lin * T_b
            T = np.minimum(T + (T_target_mean - T_mean), -1e-4)
        prev_q = q_top
        day_diff = np.inf
        for _ in range(80):
            T, T_s, q_top, q_bot, lw, ts_m, ts_min, dE, T_mean = run_one_day(T, T_s)
            day_diff = abs(q_top - prev_q)
            prev_q = q_top
            if abs(dE) < pss_tol and day_diff < pss_tol:
                break
        return dict(Qtop=q_top, Qbot=q_bot, LW=lw, Ts_mean=ts_m, Ts_min=ts_min,
                    dE_drift=dE, day_diff=day_diff, dz1_mm=float(dz_i[0] * 1000.0), F_in_disc=F_in_disc)
    else:
        Qt, Qb, LW, Ts_l, Ts_mins = [], [], [], [], []
        rec = {}
        prev_q = np.nan
        day_diff = np.nan
        E_start = energy(T, T_s)
        for d in range(n_days):
            if d == spinup_days:
                E_start = energy(T, T_s)
            T, T_s, q_top, q_bot, lw, ts_m, ts_min, dE_1d, _ = run_one_day(T, T_s)
            if record_days is not None and (d + 1) in record_days:
                rec[d + 1] = dict(Qtop=q_top, dE_drift=dE_1d, Ts_mean=ts_m)
            if d >= spinup_days:
                Qt.append(q_top); Qb.append(q_bot); LW.append(lw); Ts_l.append(ts_m); Ts_mins.append(ts_min)
            if d == n_days - 1:
                day_diff = abs(q_top - prev_q)
            prev_q = q_top
        E_end = energy(T, T_s)
        dE_drift = (E_end - E_start) / ((n_days - spinup_days) * DAY)
        out = dict(Qtop=float(np.mean(Qt)), Qbot=float(np.mean(Qb)), LW=float(np.mean(LW)),
                   Ts_mean=float(np.mean(Ts_l)), Ts_min=float(np.min(Ts_mins)),
                   dE_drift=dE_drift, day_diff=day_diff, dz1_mm=float(dz_i[0] * 1000.0), F_in_disc=F_in_disc)
        if record_days is not None:
            out['recorded'] = rec
        return out


def run_part2():
    print("=" * 78)
    print("PART 2: CONTINUUM (N -> INF) SEA-ICE & SNOW DIURNAL MELT-RATCHET THEORY")
    print("=" * 78)
    t0 = time.time()

    # 2.1 Benchmark reproduction: Horner et al. (2022, JAMES 14, Sect. 3.3 & Fig. 8a)
    print("\n[2.1] Benchmark reproduction: Horner et al. (2022) Sect. 3.3 (7-day offline test):")
    r_ic0 = solve_column_diurnal(N_ice=0, h_surf=0.10, const=ICONA, dt=600.0, n_days=7, spinup_days=0, T_init='horner')
    r_ic3 = solve_column_diurnal(N_ice=2, I_frac=0.17, brine_mode='top_only', h_surf=0.10, const=ICONA, dt=600.0, n_days=7, spinup_days=0, T_init='horner')
    r_w0 = solve_column_diurnal(N_ice=0, h_surf=0.10, const=WINTON, dt=600.0, n_days=7, spinup_days=0, T_init='horner')
    r_w3 = solve_column_diurnal(N_ice=2, I_frac=0.17, brine_mode='top_only', h_surf=0.10, const=WINTON, dt=600.0, n_days=7, spinup_days=0, T_init='horner')
    dh_ic0 = -(r_ic0['Qtop'] + r_ic0['Qbot']) * 7.0 * DAY / (ICONA['rho_i'] * ICONA['L'])
    dh_ic3 = -(r_ic3['Qtop'] + r_ic3['Qbot']) * 7.0 * DAY / (ICONA['rho_i'] * ICONA['L'])
    print(f"  ICON-A 0L (h_surf=0.10m): Qtop={r_ic0['Qtop']:.2f} (pub 58.2), Qbot={r_ic0['Qbot']:+.2f} (pub -1), 7d dh={dh_ic0:+.3f} m (pub -0.114 m)")
    print(f"  ICON-A 3L (I=0.17, 0.10m): Qtop={r_ic3['Qtop']:.2f} (pub 37.3), Qbot={r_ic3['Qbot']:+.2f} (pub -4), 7d dh={dh_ic3:+.3f} m")
    print(f"  Winton 0L (h_surf=0.10m): Qtop={r_w0['Qtop']:.2f}, Qbot={r_w0['Qbot']:+.2f} | 3L (I=0.17): Qtop={r_w3['Qtop']:.2f}, Qbot={r_w3['Qbot']:+.2f} W/m2")
    assert abs(r_ic0['Qtop'] - 58.2) < 0.2
    assert abs(r_ic3['Qtop'] - 37.3) < 1.2
    assert abs(dh_ic0 - (-0.114)) < 0.003

    # 2.2 Analytical skin depths, two-layer admittance, brine boundary layer & Carslaw-Jaeger
    print("\n[2.2] Analytical skin depths, two-layer admittance & Carslaw-Jaeger identity:")
    Y_i, d_i, d_s = exact_two_layer_admittance(0.0, 4.0, WINTON)
    Y_s005, _, _ = exact_two_layer_admittance(0.005, 4.0, WINTON)
    Y_s01, _, _ = exact_two_layer_admittance(0.01, 4.0, WINTON)
    Y_s02, _, _ = exact_two_layer_admittance(0.02, 4.0, WINTON)
    Y_s15, _, _ = exact_two_layer_admittance(0.15, 4.0, WINTON)
    Y_s25, _, _ = exact_two_layer_admittance(0.25, 4.0, WINTON)
    e_i = math.sqrt(WINTON['rho_i'] * WINTON['C0'] * WINTON['k_i'])
    e_s = math.sqrt(WINTON['rho_s'] * WINTON['C0'] * WINTON['k_s'])
    Y_s_inf = math.sqrt(OMEGA) * e_s
    wCs_icon = OMEGA * ICONA['rho_i'] * ICONA['C0'] * 0.10
    wCs_wint = OMEGA * WINTON['rho_i'] * WINTON['C0'] * 0.10
    hs_cross_w = brentq(lambda h: abs(exact_two_layer_admittance(h, 4.0, WINTON)[0]) - wCs_wint, 0.0, 0.10)
    hs_grid = np.linspace(0.05, 0.30, 500)
    Y_grid = [abs(exact_two_layer_admittance(h, 4.0, WINTON)[0]) for h in hs_grid]
    i_min = int(np.argmin(Y_grid))
    lam_LW = 4.0 * SIGMA * 273.15 ** 3
    E_m0 = SIGMA * 273.15 ** 4
    C_ratio_s1 = 1.0 + WINTON['L'] / (WINTON['mu'] * 1.0 * WINTON['C0'])
    C_ratio_s5 = 1.0 + WINTON['L'] / (WINTON['mu'] * 5.0 * WINTON['C0'])
    d_brine_s1 = d_i / math.sqrt(C_ratio_s1)
    d_brine_s5 = d_i / math.sqrt(C_ratio_s5)
    print(f"  Skin depths: delta_I = {d_i:.4f} m, delta_S = {d_s:.4f} m; brine boundary layers: S=1 -> {d_brine_s1*1e3:.2f} mm (C_max/C0={C_ratio_s1:.0f}), S=5 -> {d_brine_s5*1e3:.2f} mm ({C_ratio_s5:.0f})")
    print(f"  Effusivities: e_I = {e_i:.1f}, e_S = {e_s:.1f} J m^-2 K^-1 s^-1/2 (e_I/e_S = {e_i/e_s:.2f})")
    print(f"  Admittances |Y(omega)|: bare={abs(Y_i):.2f}, 0.5cm={abs(Y_s005):.2f}, 1cm={abs(Y_s01):.2f}, 2cm={abs(Y_s02):.2f}, 15cm={abs(Y_s15):.2f}, 25cm={abs(Y_s25):.2f}, inf={Y_s_inf:.2f} W m^-2 K^-1")
    print(f"  Wave-interference min |Y_cont| = {Y_grid[i_min]:.2f} W m^-2 K^-1 at h_s = {hs_grid[i_min]*100:.2f} cm")
    print(f"  Artificial 10cm ice slab: omega*C_surf = {wCs_wint:.2f} (Winton const, {wCs_wint/Y_s_inf:.2f}x Y_S,inf) / {wCs_icon:.2f} W m^-2 K^-1 (ICON-A const, {wCs_icon/Y_s_inf:.2f}x Y_S,inf); fresh-ice crossover h_s* = {hs_cross_w*100:.2f} cm")
    print(f"  Physical coarse conductances: K_0L = {WINTON['k_i']/4.0:.3f}, K_1/2(3L) = {4.0*WINTON['k_i']/4.0:.3f} W m^-2 K^-1")

    th_min_i, th_avg_i, beta_i = carslaw_jaeger_night(65.66, lam_LW, e_i)
    th_min_s, th_avg_s, beta_s = carslaw_jaeger_night(75.66, lam_LW, e_s)
    quad_i, _ = quad(lambda t: -(65.66 / lam_LW) * (1.0 - erfcx(lam_LW * math.sqrt(t) / e_i)), 0.0, 43200.0)
    cj_err = abs(th_avg_i - quad_i / 43200.0)
    print(f"  Carslaw-Jaeger night cooling: fresh ice beta={beta_i:.3f} (Ts_min={th_min_i:.2f} C, |theta_n|={-th_avg_i:.2f} K, quad_err={cj_err:.2e}); snow beta={beta_s:.3f} (Ts_min={th_min_s:.2f} C, |theta_n|={-th_avg_s:.2f} K)")
    assert cj_err < 1e-12
    assert wCs_icon / Y_s_inf > 3.5

    # 2.3 True periodic-steady-state (PSS) convergence on bare ice (h_surf = 0, I = 0)
    print("\n[2.3] True Periodic-Steady-State (PSS) bare-ice convergence (h_i=4m, h_surf=0, I=0, Winton Table 1, |dE|<1e-3):")
    F_in_bar = 250.0 + (1.0 - 0.45) * 600.0 / math.pi
    pss_res = {}
    for S_val in [0.0, 1.0, 5.0]:
        c_s = dict(WINTON, S_ice=S_val)
        Tm = -WINTON['mu'] * S_val
        Q_min = F_in_bar - SIGMA * (273.15 + Tm) ** 4 - (WINTON['k_i'] / 4.0) * (Tm - WINTON['T_b'])
        print(f"  [S = {S_val:.1f} psu, T_m = {Tm:.3f} C, exact zero-swing floor Qtop_min = {Q_min:.2f} W/m2]:")
        prev_q = np.inf
        for lbl, N_i, unif, bm in [
            ("0L", 0, True, 'none'),
            ("3L(N=2)", 2, True, 'top_only'),
            ("5L(N=4)", 4, True, 'all'),
            ("N=16 unif", 16, True, 'all'),
            ("N=64 str", 64, False, 'all'),
            ("N=128 str", 128, False, 'all'),
        ]:
            if N_i == 0:
                r = solve_column_diurnal(N_ice=0, h_i=4.0, h_s=0.0, I_frac=0.0, h_surf=0.0,
                                         const=c_s, dt=600.0, n_days=4, spinup_days=2, T_init='linear', Ts_init=-5.0)
            else:
                r = solve_column_diurnal(N_ice=N_i, h_i=4.0, h_s=0.0, I_frac=0.0, h_surf=0.0,
                                         brine_mode=bm, const=c_s, uniform_grid=unif,
                                         dt=600.0, T_init='linear', Ts_init=-3.0,
                                         accelerate_pss=True, pss_tol=1e-4)
            bal_disc = r['Qtop'] + r['Qbot'] + r['LW'] + r['dE_drift'] - r['F_in_disc']
            bal_cont = r['Qtop'] + r['Qbot'] + r['LW'] + r['dE_drift'] - F_in_bar
            pss_res[(S_val, lbl)] = r
            print(f"    {lbl:10s} (dz1={r['dz1_mm']:7.2f} mm): Qtop={r['Qtop']:6.2f}, LW={r['LW']:6.2f}, "
                  f"Qbot={r['Qbot']:+5.2f}, Ts_m={r['Ts_mean']:+5.2f}, Ts_min={r['Ts_min']:+6.2f}, "
                  f"dE={r['dE_drift']:+8.5f}, bal_disc={bal_disc:+.1e}")
            assert abs(r['dE_drift']) < 1e-3, f"Non-PSS drift {r['dE_drift']}"
            assert r['day_diff'] < 1e-4
            assert abs(bal_disc) < 1e-8
            assert abs(bal_cont) < 0.05
            assert r['Qtop'] > Q_min - 0.1
            assert r['Qtop'] <= prev_q + 0.05
            prev_q = r['Qtop']

    q0_s1 = pss_res[(1.0, "0L")]['Qtop']
    q3_s1 = pss_res[(1.0, "3L(N=2)")]['Qtop']
    qc_s1 = pss_res[(1.0, "N=128 str")]['Qtop']
    frac_3l_captured = (q0_s1 - q3_s1) / (q0_s1 - qc_s1)
    print(f"  => At S=1 psu (I=0 PSS): 0L={q0_s1:.2f} -> 3L={q3_s1:.2f} -> Continuum={qc_s1:.2f} W/m2 "
          f"(3L captures only {100.0*frac_3l_captured:.1f}% of continuum suppression!)")
    assert frac_3l_captured < 0.16
    assert abs(pss_res[(0.0, "N=64 str")]['Qtop'] - pss_res[(0.0, "N=128 str")]['Qtop']) < 0.05
    assert abs(pss_res[(1.0, "N=64 str")]['Qtop'] - pss_res[(1.0, "N=128 str")]['Qtop']) < 0.15

    # 7-day transient Horner comparison WITH I=0.17 Beer-Lambert (h_surf=0)
    r_3l_bl = solve_column_diurnal(N_ice=2, I_frac=0.17, beer_lambert=False, brine_mode='top_only', h_surf=0.0, const=WINTON, dt=600.0, n_days=7, spinup_days=0, T_init='horner')
    r_ct_bl = solve_column_diurnal(N_ice=64, I_frac=0.17, beer_lambert=True, brine_mode='all', h_surf=0.0, const=WINTON, uniform_grid=False, dt=600.0, n_days=7, spinup_days=0, T_init='horner')
    print(f"  7-day transient with I=0.17 (h_surf=0, Winton): 3L={r_3l_bl['Qtop']:.2f} vs Continuum Beer-Lambert(k=1.5)={r_ct_bl['Qtop']:.2f} W/m2")
    assert r_ct_bl['Qtop'] < r_3l_bl['Qtop'] - 25.0

    # 2.4 Sub-freezing daily-mean BASIR snow survival at TRUE PERIODIC STEADY STATE (|dE_drift| < 1e-3 W/m^2)
    print("\n[2.4] Sub-freezing daily-mean BASIR snow survival at TRUE PERIODIC STEADY STATE (F_sw_amp=950, a_s=0.79, Winton const):")
    snow_res = {}
    for h_sv in [0.02, 0.15]:
        Yc, _, _ = exact_two_layer_admittance(h_sv, 4.0, WINTON)
        print(f"  Snow depth h_s = {h_sv:.2f} m (|Y_cont| = {abs(Yc):.2f} W/m2/K):")
        for Fc in [180.0, 200.0, 220.0, 240.0, 252.0]:
            vals = {}; max_dE = 0.0
            for tag, ni, ns, hs in [("0L", 0, 0, 0.0), ("3L", 2, 0, 0.0), ("5L", 4, 1, 0.0),
                                    ("Cont", 48, 16, 0.0), ("3L-ICON", 2, 0, 0.10)]:
                bm = 'top_only' if ni == 2 else 'all'
                if ni == 0:
                    r = solve_column_diurnal(N_ice=0, N_snow=0, h_i=4.0, h_s=h_sv,
                                             F_const=Fc, F_sw_amp=950.0, alpha=0.79, I_frac=0.0,
                                             h_surf=0.0, const=WINTON, dt=600.0, n_days=4, spinup_days=2,
                                             T_init='linear', Ts_init=-10.0)
                else:
                    r = solve_column_diurnal(N_ice=ni, N_snow=ns, h_i=4.0, h_s=h_sv,
                                             F_const=Fc, F_sw_amp=950.0, alpha=0.79, I_frac=0.0,
                                             h_surf=hs, brine_mode=bm, const=WINTON, uniform_grid=False,
                                             dt=600.0, T_init='linear', Ts_init=None,
                                             accelerate_pss=True, pss_tol=1e-4)
                assert abs(r['dE_drift']) < 1e-3, f"Non-PSS drift {r['dE_drift']} at h_s={h_sv}, Fc={Fc}, {tag}"
                assert r['day_diff'] < 1e-4
                bal_disc = r['Qtop'] + r['Qbot'] + r['LW'] + r['dE_drift'] - r['F_in_disc']
                assert abs(bal_disc) < 1e-8
                vals[tag] = r['Qtop']
                max_dE = max(max_dE, abs(r['dE_drift']))
            snow_res[(h_sv, Fc)] = vals
            F_net_bar = Fc + 950.0 * 0.21 / math.pi - E_m0
            supp_str = f"{100.0*(1.0 - vals['3L-ICON']/vals['Cont']):5.1f}%" if vals['Cont'] > 1e-6 else "  n/a "
            print(f"    F_const={Fc:5.1f} (F_net_bar={F_net_bar:+6.1f}): 0L={vals['0L']:5.2f} | 3L={vals['3L']:5.2f} | "
                  f"5L={vals['5L']:5.2f} | Cont={vals['Cont']:5.2f} | 3L-ICON={vals['3L-ICON']:5.2f} W/m2 "
                  f"(supp={supp_str}, max|dE|={max_dE:.1e})")

    # Assert non-monotonic snow-depth melt paradox at true PSS (thick 15cm melts strictly MORE than thin 2cm)
    for Fc in [180.0, 200.0, 220.0, 240.0, 252.0]:
        assert snow_res[(0.15, Fc)]['Cont'] > snow_res[(0.02, Fc)]['Cont'] + 1.0
        assert snow_res[(0.15, Fc)]['3L-ICON'] < 0.70 * snow_res[(0.15, Fc)]['Cont']
    # Thin snow (2cm) at F_const=180 & 200 survives completely in Continuum (0.00) while 0L & 3L melt strongly
    assert snow_res[(0.02, 180.0)]['Cont'] < 0.01
    assert snow_res[(0.02, 200.0)]['Cont'] < 0.01
    assert snow_res[(0.02, 180.0)]['3L'] > 5.0
    assert snow_res[(0.02, 200.0)]['3L'] > 10.0
    # Thin snow (2cm) at F_const=220 is ALSO strongly suppressed by 3L-ICON (>50% suppression!)
    thin_supp_220 = 1.0 - snow_res[(0.02, 220.0)]['3L-ICON'] / snow_res[(0.02, 220.0)]['Cont']
    assert thin_supp_220 > 0.50

    # 2.5 Full snow-depth profile across h_s = 0.005..0.25 m (demonstrating depth-blindness & bias sign reversal!)
    print("\n[2.5] Snow-depth profile at true PSS (h_s = 0.005..0.25 m; F_const = 220 & 240 W/m^2):")
    for Fc in [220.0, 240.0]:
        print(f"  F_const = {Fc:.1f} W/m^2:")
        icon_vals = []
        cont_vals = {}
        for h_sv in [0.005, 0.01, 0.02, 0.05, 0.10, 0.15, 0.25]:
            r_3 = solve_column_diurnal(N_ice=2, N_snow=0, h_i=4.0, h_s=h_sv, F_const=Fc, F_sw_amp=950.0,
                                       alpha=0.79, h_surf=0.0, brine_mode='top_only', const=WINTON,
                                       uniform_grid=False, dt=600.0, T_init='linear', Ts_init=None,
                                       accelerate_pss=True, pss_tol=1e-4)
            r_c = solve_column_diurnal(N_ice=48, N_snow=16, h_i=4.0, h_s=h_sv, F_const=Fc, F_sw_amp=950.0,
                                       alpha=0.79, h_surf=0.0, brine_mode='all', const=WINTON,
                                       uniform_grid=False, dt=600.0, T_init='linear', Ts_init=None,
                                       accelerate_pss=True, pss_tol=1e-4)
            r_i = solve_column_diurnal(N_ice=2, N_snow=0, h_i=4.0, h_s=h_sv, F_const=Fc, F_sw_amp=950.0,
                                       alpha=0.79, h_surf=0.10, brine_mode='top_only', const=WINTON,
                                       uniform_grid=False, dt=600.0, T_init='linear', Ts_init=None,
                                       accelerate_pss=True, pss_tol=1e-4)
            assert abs(r_c['dE_drift']) < 1e-3 and abs(r_i['dE_drift']) < 1e-3
            icon_vals.append(r_i['Qtop'])
            cont_vals[h_sv] = r_c['Qtop']
            diff_ic = r_i['Qtop'] - r_c['Qtop']
            pct_str = f"{100.0*diff_ic/r_c['Qtop']:+6.1f}%" if r_c['Qtop'] > 1e-6 else "   n/a "
            print(f"    h_s={h_sv:5.3f}m: 3L={r_3['Qtop']:5.2f} | Cont={r_c['Qtop']:5.2f} | 3L-ICON={r_i['Qtop']:5.2f} W/m2 (ICON-Cont={diff_ic:+6.2f}, {pct_str})")
        # Assert 3L-ICON is nearly depth-blind (total spread < 0.30 W/m^2 across 50x depth range!)
        assert (max(icon_vals) - min(icon_vals)) < 0.30
        # Assert Continuum peaks near h_s=0.15 m (above both 0.005 m and 0.25 m!)
        assert cont_vals[0.15] > cont_vals[0.25] > cont_vals[0.02] > cont_vals[0.005]
        # Assert sign reversal at ultra-thin snow h_s=0.005 m (3L-ICON OVER-predicts melt!)
        assert icon_vals[0] > cont_vals[0.005] + 1.5

    # 2.6 Direct brute-force 600-day cross-check & grid/dt convergence on benchmark (h_s=0.15, Fc=200, Cont)
    print("\n[2.6] Unperturbed 600-day brute-force cross-check & grid/dt convergence (h_s=0.15 m, F_const=200, Cont):")
    r_bf = solve_column_diurnal(N_ice=48, N_snow=16, h_i=4.0, h_s=0.15,
                                F_const=200.0, F_sw_amp=950.0, alpha=0.79, I_frac=0.0,
                                h_surf=0.0, brine_mode='all', const=WINTON, uniform_grid=False,
                                dt=600.0, n_days=600, spinup_days=598, T_init='linear', Ts_init=-2.0,
                                accelerate_pss=False, record_days={8, 9, 10, 200, 600})
    r_fine_z = solve_column_diurnal(N_ice=96, N_snow=32, h_i=4.0, h_s=0.15,
                                    F_const=200.0, F_sw_amp=950.0, alpha=0.79, I_frac=0.0,
                                    h_surf=0.0, brine_mode='all', const=WINTON, uniform_grid=False,
                                    dt=600.0, T_init='linear', Ts_init=None,
                                    accelerate_pss=True, pss_tol=1e-4)
    r_fine_t = solve_column_diurnal(N_ice=48, N_snow=16, h_i=4.0, h_s=0.15,
                                    F_const=200.0, F_sw_amp=950.0, alpha=0.79, I_frac=0.0,
                                    h_surf=0.0, brine_mode='all', const=WINTON, uniform_grid=False,
                                    dt=300.0, T_init='linear', Ts_init=None,
                                    accelerate_pss=True, pss_tol=1e-4)
    rec = r_bf['recorded']
    q_d8_10 = (rec[8]['Qtop'] + rec[9]['Qtop'] + rec[10]['Qtop']) / 3.0
    dE_d8_10 = (rec[8]['dE_drift'] + rec[9]['dE_drift'] + rec[10]['dE_drift']) / 3.0
    q_acc = snow_res[(0.15, 200.0)]['Cont']
    print(f"  Brute-force trajectory from Ts_init=-2C: days 8-10 avg={q_d8_10:.2f} (dE={dE_d8_10:+.2f}), "
          f"day 200={rec[200]['Qtop']:.3f} (dE={rec[200]['dE_drift']:+.4f}), "
          f"day 600={rec[600]['Qtop']:.3f} (dE={rec[600]['dE_drift']:+.5f}) W/m2")
    print(f"  Accelerated PSS = {q_acc:.3f} vs 600d brute-force = {r_bf['Qtop']:.3f} (|diff|={abs(q_acc - r_bf['Qtop']):.2e} W/m2)")
    print(f"  Grid/dt refinement: (48,16,dt=600)={q_acc:.3f}, (96,32,dt=600)={r_fine_z['Qtop']:.3f}, (48,16,dt=300)={r_fine_t['Qtop']:.3f} W/m2")
    assert abs(q_acc - r_bf['Qtop']) < 5e-3
    assert abs(r_fine_z['Qtop'] - q_acc) < 0.02
    assert abs(r_fine_t['Qtop'] - q_acc) < 0.06
    print(f"[PART 2 PASSED in {time.time() - t0:.2f} s]\n")


# =============================================================================
# PART 3: COUPLED SENGUPTA ET AL. (2026) SEA-GLACIER + JORMUNGAND TEST
# =============================================================================

YEAR = 365.0 * 86400.0


def make_sengupta_par(Qo=1285.0, alpha_i=0.6, S_init=35.0, G=0.06, df_CO2=5.0, A_a=0.70, flow=True):
    p = {}
    p['nj'] = 89; p['EQ'] = 44; p['theta_north'] = 10.0
    p['dtheta'] = (90.0 - p['theta_north']) * 2.0 / (p['nj'] - 3)
    p['dtheta_rad'] = math.radians(p['dtheta'])
    p['theta'] = p['theta_north'] + (np.arange(p['nj']) - 1.0) * p['dtheta']
    p['lat'] = 90.0 - p['theta']
    p['s'] = np.sin(np.radians(p['theta']))
    p['c'] = np.cos(np.radians(p['theta']))
    p['dc'] = np.diff(p['c'])
    p['dc_sum'] = float(np.sum(p['dc']))

    p['R_earth'] = 6300e3; p['g'] = 9.8
    p['rho_a_const'] = 1e5 / (287.04 * 287.0)
    p['rho_o'] = 1000.0; p['rho_i'] = 900.0; p['mu'] = 0.9
    p['c_a'] = 1004.64; p['c_o'] = 4218.0; p['c_i'] = 2106.0
    p['L_f'] = 0.334e6; p['L_v'] = 2.5104e6; p['k_i'] = 2.1
    p['sigma'] = 5.66961e-8; p['R_d'] = 287.058; p['R_v'] = 461.5
    p['eps_q'] = p['R_d'] / p['R_v']; p['p_a'] = 1.0e5; p['T_f0'] = 273.16
    p['alpha_o'] = 0.1; p['Aa_sw'] = 0.13; p['Tau'] = 0.63; p['A_a'] = A_a
    p['alpha_i'] = np.full(p['nj'], float(alpha_i)) if np.isscalar(alpha_i) else np.asarray(alpha_i, dtype=float)

    p['Beta'] = 400.0; p['D_a'] = 1.3e6; p['D_q'] = 1.69e6; p['D_o_max'] = 2.5e2
    p['G'] = G; p['h_a'] = 8400.0; p['h_q'] = 6000.0; p['h_o_init'] = 4000.0
    p['tau_p'] = 12.0 * 86400.0; p['nn'] = 3.0; p['kappa'] = 1.0; p['Hcr'] = 1.0
    CD_o = (0.4 / math.log(40.0 / 0.0001)) ** 2
    p['CD_evap'] = CD_o * 1.65; p['CD_sens'] = CD_o / 4.5
    p['s2'] = -0.482
    p['S_ins'] = 1.0 - 0.5 * p['s2'] + 1.5 * p['s2'] * p['c'] ** 2
    p['Qo'] = Qo
    p['Q'] = Qo / s_globmean(p['S_ins'], p)
    p['df_CO2'] = df_CO2; p['S_init'] = S_init; p['flow'] = flow

    idx = np.arange(1, 45); s = p['s']
    inv_R2_dt2 = 1.0 / (p['R_earth'] ** 2 * p['dtheta_rad'] ** 2)
    kl = inv_R2_dt2 * (0.5 * (s[idx] + s[idx - 1])) / s[idx]
    kr = inv_R2_dt2 * (0.5 * (s[idx] + s[idx + 1])) / s[idx]
    kl[0] = 0.0; kl[-1] += kr[-1]; kr[-1] = 0.0
    p['kl'] = kl; p['kr'] = kr; p['Horz_D'] = np.linspace(p['D_o_max'], 0.0, 90)
    return p


def s_globmean(f, p):
    return float(np.sum(0.5 * (f[1:] + f[:-1]) * p['dc']) / p['dc_sum'])


def s_ew(T, p):
    TT = T - p['T_f0']
    return 611.2 * np.exp((17.67 * TT) / (TT + 243.5))


def s_qsat(T, p):
    ew = s_ew(T, p)
    rw = p['eps_q'] * ew / np.maximum(p['p_a'] - ew, 1.0)
    return rw / (1.0 + rw)


def s_ep(qa, p):
    x = (1.0 / p['eps_q']) * qa / np.maximum(1.0 - qa, 1e-6)
    return p['p_a'] * x / (1.0 + x)


def s_Tf(Sal, h, p):
    return (0.0901 - 0.0575 * Sal) - 7.61e-4 * (p['g'] * h * p['rho_i'] / 1e4) + 273.16


def s_Do(R, p):
    nh_ice = np.where(R[:45] > 0)[0]
    return p['D_o_max'] if len(nh_ice) == 0 else float(p['Horz_D'][int(np.max(nh_ice))])


def solve_sengupta_ebm(h, R, h_o, Sal_mean, p, state=None, max_iter=2500, tol=1e-7):
    M = 44; idx = np.arange(1, 45)
    h_h = h[idx]; R_h = R[idx]; ai_h = p['alpha_i'][idx]; S_h = p['S_ins'][idx]
    D_o_val = s_Do(R, p); df = p['df_CO2']
    SW_down = p['Tau'] * S_h * p['Q'] / 4.0
    Qa = p['Aa_sw'] * (p['Q'] / 4.0) * S_h
    Qo = np.where(R_h < 1.0, SW_down * (1.0 - p['alpha_o']), 0.0)
    Qs = np.where(R_h > 0.0, SW_down * (1.0 - ai_h), 0.0)
    ice_mask = R_h > 0.0
    h_cond = np.where(R_h == 1.0, np.maximum(h_h, 1e-3), p['Hcr'])
    Tf_h = s_Tf(np.full(M, Sal_mean), h_h, p)
    kl, kr = p['kl'], p['kr']

    def tri(diff_c, diag_ex, rhs):
        ab = np.empty((3, M))
        ab[0, 0] = 0.0; ab[0, 1:] = -diff_c[:-1] * kr[:-1]
        ab[1, :] = diff_c * (kl + kr) + diag_ex
        ab[2, :-1] = -diff_c[1:] * kl[1:]; ab[2, -1] = 0.0
        return solve_banded((1, 1), ab, rhs, overwrite_ab=True, overwrite_b=True, check_finite=False)

    if state is None:
        Ta = np.full(M, 235.0 if np.mean(R_h) > 0.8 else 260.0)
        To = np.where(R_h == 1.0, Tf_h, 276.0)
        qa = 0.7 * s_qsat(Ta, p)
        Ts = np.where(ice_mask, Ta - 5.0, Ta)
    else:
        Ta = state['Ta'][idx].copy(); To = state['To'][idx].copy(); qa = state['qa'][idx].copy()
        Ts = np.where(np.isnan(state['Ts'][idx]), Ta - 5.0, state['Ts'][idx]).copy()

    eps = p['A_a']; sig = p['sigma']
    Ca = p['rho_a_const'] * p['c_a'] * p['h_a']; Co = p['rho_o'] * p['c_o'] * h_o; Cq = p['rho_a_const'] * p['h_q']
    diff_Ta_c = np.full(M, Ca * p['D_a']); diff_qa_c = np.full(M, Cq * p['D_q'])
    diff_To_c = Co * (D_o_val * (1.0 - R_h))
    dt_a = 50.0 * 86400.0; dt_o = 2000.0 * 86400.0; dt_q = 5.0 * 86400.0
    Co_dt = np.where(R_h == 1.0, 1e-6, Co / dt_o)

    for it in range(max_iter):
        rhoa = p['p_a'] / (p['R_d'] * Ta)
        qs_To = s_qsat(To, p)
        if np.any(ice_mask):
            Ts_n = Ts[ice_mask]; Ta_m = Ta[ice_mask]; qa_m = qa[ice_mask]; rhoa_m = rhoa[ice_mask]
            Qs_m = Qs[ice_mask]; Tf_m = Tf_h[ice_mask]; hc_m = h_cond[ice_mask]; R_m = R_h[ice_mask]; qs_To_m = qs_To[ice_mask]
            for _ in range(3):
                qs_Ts = s_qsat(Ts_n, p)
                dqs_dT = qs_Ts * (17.67 * 243.5 / (Ts_n - p['T_f0'] + 243.5) ** 2)
                E_raw = -p['CD_evap'] * rhoa_m * ((1.0 - R_m) * (qa_m - qs_To_m) + R_m * (qa_m - qs_Ts))
                E_m = np.maximum(E_raw, 0.0)
                dE_dT = np.where(E_raw > 0.0, p['CD_evap'] * rhoa_m * R_m * dqs_dT, 0.0)
                F_s = Qs_m + eps * sig * Ta_m ** 4 - sig * Ts_n ** 4 - rhoa_m * p['c_a'] * p['CD_sens'] * (Ts_n - Ta_m) - p['L_v'] * E_m + p['k_i'] * (Tf_m - Ts_n) / hc_m + df
                dFs_dT = -4.0 * sig * Ts_n ** 3 - rhoa_m * p['c_a'] * p['CD_sens'] - p['L_v'] * dE_dT - p['k_i'] / hc_m
                Ts_n = np.clip(Ts_n - F_s / dFs_dT, 150.0, 320.0)
            Ts[ice_mask] = Ts_n

        ra = s_ep(qa, p) / s_ew(Ta, p)
        P = np.where(ra > 0.8, (rhoa * p['h_q'] * qa / p['tau_p']) * (ra ** 3 - 0.8 ** 3), 0.0)
        qs_Ts = np.where(ice_mask, s_qsat(Ts, p), 0.0)
        E_raw = -p['CD_evap'] * rhoa * ((1.0 - R_h) * (qa - qs_To) + R_h * (qa - qs_Ts))
        E = np.maximum(E_raw, 0.0)
        dP_dqa = np.where(ra > 0.8, (rhoa * p['h_q'] / p['tau_p']) * (4.0 * ra ** 3 - 0.8 ** 3), 0.0)
        dE_dqa = np.where(E_raw > 0.0, -p['CD_evap'] * rhoa, 0.0)
        lin_q = dP_dqa - dE_dqa
        qa_new = np.clip(tri(diff_qa_c, Cq / dt_q + lin_q, (Cq / dt_q + lin_q) * qa + (E - P)), 1e-9, 0.15)

        dlnew_dTa = 17.67 * 243.5 / (Ta - p['T_f0'] + 243.5) ** 2
        dP_dTa_neg = np.where(ra > 0.8, (rhoa * p['h_q'] * qa / p['tau_p']) * 3.0 * ra ** 3 * dlnew_dTa, 0.0)
        Ts_eff = np.where(ice_mask, Ts, 0.0)
        Ia = (1.0 - R_h) * eps * sig * To ** 4 + R_h * eps * sig * Ts_eff ** 4 - 2.0 * eps * sig * Ta ** 4
        Ho = np.where(R_h < 1.0, -rhoa * p['c_a'] * p['CD_sens'] * (To - Ta), 0.0)
        Hs = np.where(ice_mask, -rhoa * p['c_a'] * p['CD_sens'] * (Ts - Ta), 0.0)
        Ha = -((1.0 - R_h) * Ho + R_h * Hs)
        lin_a = 8.0 * eps * sig * Ta ** 3 + rhoa * p['c_a'] * p['CD_sens'] + p['L_v'] * dP_dTa_neg
        Ta_new = np.clip(tri(diff_Ta_c, Ca / dt_a + lin_a, (Ca / dt_a + lin_a) * Ta + (Qa + Ia + Ha + p['L_v'] * P + 2.0 * df)), 150.0, 360.0)

        Io = np.where(R_h < 1.0, eps * sig * Ta_new ** 4 - sig * To ** 4, 0.0)
        Ho2 = np.where(R_h < 1.0, -rhoa * p['c_a'] * p['CD_sens'] * (To - Ta_new), 0.0)
        dqs_To = qs_To * (17.67 * 243.5 / (To - p['T_f0'] + 243.5) ** 2)
        dE_dTo = np.where(E_raw > 0.0, p['CD_evap'] * rhoa * (1.0 - R_h) * dqs_To, 0.0)
        lin_o = (1.0 - R_h) * (4.0 * sig * To ** 3 + rhoa * p['c_a'] * p['CD_sens'] + p['L_v'] * dE_dTo) + R_h * p['Beta']
        To_new = np.clip(tri(diff_To_c, Co_dt + lin_o, (Co_dt + lin_o) * To + (1.0 - R_h) * (Qo + Io + Ho2 - p['L_v'] * E + df) + p['G'] - R_h * p['Beta'] * (To - Tf_h)), 240.0, 360.0)

        if it % 10 == 9 and max(np.max(np.abs(Ta_new - Ta)), np.max(np.abs(To_new - To))) < tol:
            Ta, To, qa = Ta_new, To_new, qa_new
            break
        Ta, To, qa = Ta_new, To_new, qa_new

    def expd(a, is_Ts=False):
        f = np.empty(p['nj']); f[1:45] = a; f[0] = a[0]; f[45:88] = a[-2::-1]; f[88] = f[87]
        if is_Ts:
            f[R == 0] = np.nan
        return f

    return dict(Ta=expd(Ta), To=expd(To), qa=expd(qa), Ts=expd(Ts, True),
                Tf=s_Tf(np.full(p['nj'], Sal_mean), h, p), P=expd(P), E=expd(E))


def get_Nedge(h, p):
    EQ = p['EQ']
    if h[1] == 0.0:
        return -1
    if np.all(h[1:EQ + 1] > 0.0):
        return 0
    return int(np.where(h[1:EQ + 1] == 0.0)[0][0])


def solve_v_nh(h, Ts, Nedge, p, v_guess=None):
    nj = p['nj']; EQ = p['EQ']
    if not p['flow'] or Nedge == -1:
        return np.zeros(nj)
    s = p['s']; cc = p['c']; dth = p['dtheta_rad']; R_e = p['R_earth']; nn = p['nn']
    dot_eps0 = 1e-14
    visc_T = np.exp(-0.03183 * np.where(np.isfinite(Ts), Ts, 240.0) + 26.62)
    v = np.zeros(nj) if v_guess is None else v_guess.copy()
    if Nedge == 0:
        j_end = EQ - 1; v[EQ] = 0.0; active = np.arange(1, EQ + 1)
    else:
        j_end = Nedge
        if j_end < 2:
            return np.zeros(nj)
        active = np.arange(1, Nedge + 1)

    B = np.ones(nj)
    for it in range(120):
        B_old = B.copy()
        if Nedge == 0:
            inter = np.arange(1, EQ)
            eps_yy_e = -v[EQ - 1] / (R_e * dth)
            de_e = abs(eps_yy_e)
            B[EQ] = (h[EQ] / R_e) * visc_T[EQ] * (de_e + dot_eps0) ** (1.0 / nn - 1.0)
        else:
            inter = np.arange(1, Nedge)
        if len(inter) > 0:
            eps_xx = (v[inter] * cc[inter]) / (R_e * s[inter])
            eps_yy = (v[inter + 1] - v[inter - 1]) / (2.0 * R_e * dth)
            eps_zz = -(eps_xx + eps_yy)
            de = np.sqrt(0.5 * (eps_xx ** 2 + eps_yy ** 2 + eps_zz ** 2))
            B[inter] = (h[inter] / R_e) * visc_T[inter] * (de + dot_eps0) ** (1.0 / nn - 1.0)
        B_tN = np.nan
        if Nedge > 0:
            j = Nedge
            eps_xx = (v[j] * cc[j]) / (R_e * s[j])
            eps_yy = (v[j] - v[j - 1]) / (R_e * dth)
            eps_zz = -(eps_xx + eps_yy)
            de = np.sqrt(0.5 * (eps_xx ** 2 + eps_yy ** 2 + eps_zz ** 2))
            B_tN = (h[j] / R_e) * visc_T[j] * (de + dot_eps0) ** (1.0 / nn - 1.0)
            d_ft_v = 0.25 * p['g'] * p['rho_i'] * h[j] ** 2 * (1.0 - p['mu']) / B_tN - 0.5 * v[j] * cc[j] / s[j]
            eps_yy2 = d_ft_v / R_e
            eps_zz2 = -(eps_xx + eps_yy2)
            de2 = np.sqrt(0.5 * (eps_xx ** 2 + eps_yy2 ** 2 + eps_zz2 ** 2))
            B[j] = (h[j] / R_e) * visc_T[j] * (de2 + dot_eps0) ** (1.0 / nn - 1.0)

        sl = np.arange(2, j_end + 1); n_s = len(sl)
        a = np.zeros(n_s); b = np.zeros(n_s); c = np.zeros(n_s); d = np.zeros(n_s)
        n_int = n_s if Nedge == 0 else n_s - 1
        if n_int > 0:
            iw = sl[:n_int]
            Bjph = 0.5 * (B[iw] + B[iw + 1]); Bjmh = 0.5 * (B[iw] + B[iw - 1])
            sjph = 0.5 * (s[iw] + s[iw + 1]); sjmh = 0.5 * (s[iw] + s[iw - 1])
            a[:n_int] = Bjmh * (sjmh / s[iw] + s[iw - 1] / sjmh) / dth ** 2
            b[:n_int] = (-Bjph * (sjph / s[iw] + s[iw] / sjph) / dth ** 2
                         - Bjmh * (sjmh / s[iw] + s[iw] / sjmh) / dth ** 2
                         - (cc[iw] / s[iw]) ** 2 * B[iw])
            c[:n_int] = Bjph * (sjph / s[iw] + s[iw + 1] / sjph) / dth ** 2
            d[:n_int] = p['g'] * p['rho_i'] * (1.0 - p['mu']) * h[iw] * (h[iw + 1] - h[iw - 1]) / (2.0 * dth)
        if Nedge > 0:
            j = Nedge
            Bjmh = 0.5 * (B[j] + B[j - 1]); sjmh = 0.5 * (s[j] + s[j - 1])
            a[-1] = (Bjmh * sjmh / s[j] + Bjmh * s[j - 1] / sjmh) / dth ** 2
            b[-1] = (B[j] * s[j + 1] / (s[j] * dth ** 2)
                     - cc[j] * B[j] / (2.0 * s[j] * dth)
                     - cc[j] * B[j] * s[j + 1] / (2.0 * s[j] ** 2 * dth)
                     - B[j] / dth ** 2 - Bjmh * s[j] / (sjmh * dth ** 2)
                     - Bjmh * sjmh / (s[j] * dth ** 2) - (cc[j] / s[j]) ** 2 * B[j])
            d[-1] = (p['g'] * p['rho_i'] * (1.0 - p['mu']) * h[j] * (h[j] - h[j - 1]) / dth
                     - p['g'] * p['rho_i'] * (1.0 - p['mu']) * h[j] ** 2 * (B[j] / B_tN) * (1.0 + s[j + 1] / s[j]) / (4.0 * dth))
        ab = np.zeros((3, n_s)); ab[1, :] = b
        if n_s > 1:
            ab[0, 1:] = c[:-1]; ab[2, :-1] = a[1:]
        v_sol = solve_banded((1, 1), ab, d, overwrite_ab=True, overwrite_b=True, check_finite=False)
        v[:] = 0.0; v[sl] = v_sol; v[45:88] = -v[43:0:-1]
        maxB = np.max(np.abs(B[active]))
        if it > 0 and maxB > 0 and np.max(np.abs(B[active] - B_old[active])) / maxB < 1e-4:
            break
    return v


def step_fis(h_in, R_in, ebm, p, v_prev=None, n_years=1500):
    nj = p['nj']; EQ = p['EQ']; s = p['s']; dth = p['dtheta_rad']; R_e = p['R_earth']; Hcr = p['Hcr']
    h = h_in.copy(); R = R_in.copy()
    Ts = ebm['Ts'].copy(); To = ebm['To'].copy(); Tf = ebm['Tf'].copy()
    dhdt_odiff = np.zeros(nj)
    dhdt_odiff[1:-1] = -p['Beta'] * (To[1:-1] - Tf[1:-1]) / (p['rho_i'] * p['L_f'])
    Nedge0 = get_Nedge(h, p); h_mean0 = s_globmean(h, p)
    v = np.zeros(nj) if v_prev is None else v_prev.copy()
    h_at_v = None

    def extrap_Ts(Ts_cur, R_cur):
        Ts_out = Ts_cur.copy(); Ts_out[R_cur == 0.0] = np.nan
        valid = np.where((R_cur[:EQ + 1] > 0.0) & np.isfinite(Ts_out[:EQ + 1]))[0]
        need = np.where((R_cur[:EQ + 1] > 0.0) & (~np.isfinite(Ts_out[:EQ + 1])))[0]
        for j in need:
            cand = valid[valid < j]
            Ts_out[j] = Ts_out[cand[-1]] if len(cand) > 0 else ebm['Ta'][j] - 5.0
        Ts_out[45:88] = Ts_out[43:0:-1]; Ts_out[0] = Ts_out[1]; Ts_out[-1] = Ts_out[-2]
        return Ts_out

    elapsed_yr = 0.0
    for _ in range(n_years):
        if elapsed_yr >= n_years:
            break
        sg = (h > 0.0) & (h < Hcr)
        if np.any(sg):
            R[sg] = h[sg] / Hcr; h[sg] = 0.0
        Nedge = get_Nedge(h, p)
        if Nedge == -1:
            if np.max(dhdt_odiff[1:EQ + 1]) <= 0.0:
                break
            dh = YEAR * dhdt_odiff
            h = np.where(dh >= Hcr, dh, 0.0)
            R = np.where(dh >= Hcr, 1.0, np.where(dh > 0.0, dh / Hcr, 0.0))
            h[0] = h[1]; h[-1] = h[-2]; R[0] = R[1]; R[-1] = R[-2]
            elapsed_yr += 1.0
            continue
        Ts = extrap_Ts(Ts, R)
        C_f = np.zeros(EQ + 1)
        fi = R[:EQ + 1] == 1.0; pi = (R[:EQ + 1] > 0.0) & (R[:EQ + 1] < 1.0)
        C_f[fi] = p['k_i'] * (Tf[:EQ + 1][fi] - Ts[:EQ + 1][fi]) / np.maximum(h[:EQ + 1][fi], 1e-3)
        C_f[pi] = p['k_i'] * (Tf[:EQ + 1][pi] - Ts[:EQ + 1][pi]) / Hcr
        S_nh = C_f / (p['rho_i'] * p['L_f']) + dhdt_odiff[:EQ + 1]; S_nh[0] = 0.0

        if p['flow']:
            need_v = (h_at_v is None) or (Nedge != get_Nedge(h_at_v, p)) or (np.max(np.abs(h[:EQ + 1] - h_at_v[:EQ + 1])) > 0.015 * max(np.max(h[:EQ + 1]), 1.0))
            if need_v:
                v = solve_v_nh(h, Ts, Nedge, p, v_guess=v); h_at_v = h.copy()
        else:
            v[:] = 0.0

        dom = np.arange(1, EQ + 1) if Nedge == 0 else np.arange(1, Nedge + 1)
        inter = np.arange(1, EQ) if Nedge == 0 else np.arange(1, Nedge)
        rhs = np.zeros(EQ + 1)
        if len(inter) > 0:
            sjm = 0.5 * (s[inter] + s[inter - 1]); sjp = 0.5 * (s[inter] + s[inter + 1])
            ml = (inter >= 2).astype(float)
            diff_h = p['kappa'] * (sjp * (h[inter + 1] - h[inter]) - sjm * (h[inter] - h[inter - 1]) * ml) / (R_e ** 2 * dth ** 2 * s[inter])
            div_hv = (s[inter + 1] * h[inter + 1] * v[inter + 1] - s[inter - 1] * h[inter - 1] * v[inter - 1]) / (2.0 * R_e * dth * s[inter])
            rhs[inter] = -div_hv + diff_h + S_nh[inter]
        if Nedge == 0:
            sjm = 0.5 * (s[EQ] + s[EQ - 1])
            diff_h = p['kappa'] * 2.0 * sjm * (h[EQ - 1] - h[EQ]) / (R_e ** 2 * dth ** 2 * s[EQ])
            div_hv = (-2.0 * s[EQ - 1] * h[EQ - 1] * v[EQ - 1]) / (2.0 * R_e * dth * s[EQ])
            rhs[EQ] = -div_hv + diff_h + S_nh[EQ]
        else:
            j = Nedge; sjm = 0.5 * (s[j] + s[j - 1]); ml = 1.0 if j >= 2 else 0.0
            diff_h = p['kappa'] * (-sjm * (h[j] - h[j - 1]) * ml) / (R_e ** 2 * dth ** 2 * s[j])
            div_hv = (s[j] * h[j] * v[j] - s[j - 1] * h[j - 1] * v[j - 1]) / (R_e * dth * s[j])
            rhs[j] = -div_hv + diff_h + S_nh[j]

        vmax = float(np.max(np.abs(v[dom]))) if len(dom) > 0 else 0.0
        dt_yr_use = min(5.0 if not p['flow'] else 2.0, 0.25 * R_e * dth / (max(vmax, 1e-12) * YEAR))
        dt_use = dt_yr_use * YEAR
        h_nh = h[:EQ + 1].copy(); R_nh = R[:EQ + 1].copy()
        h_nh[dom] = h[dom] + dt_use * rhs[dom]
        m0 = h_nh[dom] <= 0.0; msg = (h_nh[dom] > 0.0) & (h_nh[dom] < Hcr); mf = h_nh[dom] >= Hcr
        R_nh[dom[m0]] = 0.0; h_nh[dom[m0]] = 0.0
        R_nh[dom[msg]] = h_nh[dom[msg]] / Hcr; h_nh[dom[msg]] = 0.0
        R_nh[dom[mf]] = 1.0
        if Nedge > 0:
            for j in range(Nedge + 1, EQ + 1):
                adv = 0.0
                if j == Nedge + 1:
                    adv += max(dt_use * h[Nedge] * v[Nedge] / (R_e * dth), 0.0)
                    if j == EQ:
                        adv *= 2.0
                h_new_j = R[j] * Hcr + dt_use * S_nh[j] + adv
                if h_new_j <= 0.0:
                    h_nh[j] = 0.0; R_nh[j] = 0.0
                elif h_new_j < Hcr:
                    h_nh[j] = 0.0; R_nh[j] = h_new_j / Hcr
                else:
                    h_nh[j] = h_new_j; R_nh[j] = 1.0

        h[1:EQ + 1] = h_nh[1:EQ + 1]; h[0] = h[1]; h[EQ + 1:nj - 1] = h_nh[EQ - 1:0:-1]; h[-1] = h[-2]
        R[1:EQ + 1] = R_nh[1:EQ + 1]; R[0] = R[1]; R[EQ + 1:nj - 1] = R_nh[EQ - 1:0:-1]; R[-1] = R[-2]
        elapsed_yr += dt_yr_use
        if get_Nedge(h, p) != Nedge0 or abs(s_globmean(h, p) - h_mean0) > max(25.0, 0.05 * max(h_mean0, 1.0)):
            break

    h_eff = np.where(R == 1.0, h, R * Hcr)
    h_o_new = p['h_o_init'] - p['mu'] * s_globmean(h_eff, p)
    Sal_new = p['S_init'] * p['h_o_init'] / h_o_new
    return h, R, h_o_new, Sal_new, v


def run_sengupta_eq(p, init_mode='warm', init_edge_lat=13.0, h0_wb=100.0, max_cycles=70):
    nj = p['nj']
    if init_mode == 'snowball':
        h = np.full(nj, 1400.0); R = np.ones(nj)
    elif init_mode == 'warm':
        R = np.where(np.abs(p['lat']) >= 74.0, 1.0, 0.0)
        h = np.where(R == 1.0, 20.0, 0.0)
    else:
        R = np.where(np.abs(p['lat']) >= init_edge_lat, 1.0, 0.0)
        h = np.where(R == 1.0, h0_wb, 0.0)
    h_eff = np.where(R == 1.0, h, R * p['Hcr'])
    h_o = p['h_o_init'] - p['mu'] * s_globmean(h_eff, p)
    Sal = p['S_init'] * p['h_o_init'] / h_o
    ebm = None; v = None; edge_hist = []
    init_diag = None
    for cyc in range(max_cycles):
        ebm = solve_sengupta_ebm(h, R, h_o, Sal, p, state=ebm)
        if cyc == 0 and init_mode == 'waterbelt':
            Ne0 = get_Nedge(h, p)
            v0 = solve_v_nh(h, ebm['Ts'], Ne0, p) if (p['flow'] and Ne0 > 0) else np.zeros(nj)
            q0 = float(p['rho_i'] * p['L_f'] * h[Ne0] * v0[Ne0] / (p['R_earth'] * p['dtheta_rad'])) if Ne0 > 0 else 0.0
            init_diag = dict(dT_eq=float(ebm['To'][44] - ebm['Tf'][44]), v0_yr=float(v0[Ne0] * YEAR), q0=q0)
            v = v0
        h_n, R_n, ho_n, S_n, v = step_fis(h, R, ebm, p, v_prev=v, n_years=1500)
        dh = float(np.max(np.abs(h_n - h))); dR = float(np.max(np.abs(R_n - R)))
        h, R, h_o, Sal = h_n, R_n, ho_n, S_n
        Ne = get_Nedge(h, p)
        edge = 0.0 if Ne == 0 else (90.0 if Ne == -1 else float(p['lat'][Ne] - R[Ne + 1] * p['dtheta']))
        edge_hist.append(edge)
        if cyc >= 12:
            if dh < 0.5 and dR < 1e-3:
                break
            if Ne == -1 and cyc >= 15:
                break
            if Ne == 0 and dh < 3.0 and abs(s_globmean(h, p) - s_globmean(p['k_i'] * (ebm['Tf'] - ebm['Ts']) / p['G'], p)) < 3.0:
                break
            if cyc >= 30 and abs(edge_hist[-1] - edge_hist[-3]) < 0.05 and abs(edge_hist[-2] - edge_hist[-4]) < 0.05:
                break

    ebm = solve_sengupta_ebm(h, R, h_o, Sal, p, state=ebm)
    Ne = get_Nedge(h, p)
    v = solve_v_nh(h, ebm['Ts'], Ne, p, v_guess=v) if (p['flow'] and Ne >= 0) else np.zeros(nj)
    edge = 0.0 if Ne == 0 else (90.0 if Ne == -1 else float(p['lat'][Ne] - R[Ne + 1] * p['dtheta']))
    q_adv = float(p['rho_i'] * p['L_f'] * h[Ne] * v[Ne] / (p['R_earth'] * p['dtheta_rad'])) if (Ne > 0 and p['flow']) else 0.0
    return dict(edge=edge, h_mean=s_globmean(h, p), h_edge=float(h[Ne] if Ne > 0 else h[44]),
                v_yr=float(v[Ne] * YEAR) if Ne > 0 else 0.0, q_adv=q_adv,
                Sal=Sal, To_eq=float(ebm['To'][44] - 273.16), init_diag=init_diag)


def run_part3():
    print("=" * 78)
    print("PART 3: COUPLED SENGUPTA ET AL. (2026) SEA-GLACIER + JORMUNGAND TEST")
    print("=" * 78)
    t0 = time.time()

    p0 = make_sengupta_par()
    D_eff = p0['rho_a_const'] * p0['c_a'] * p0['h_a'] * p0['D_a'] / (p0['R_earth'] ** 2)
    print(f"\n[3.1] Sengupta et al. (2026) Table A.2 dry D_eff = {D_eff:.4f} W m^-2 K^-1, alpha_o = {p0['alpha_o']:.2f}")
    assert abs(D_eff - 0.3355) < 1e-3

    # Benchmark 1: Full snowball geothermal + sea-glacier equilibrium
    p_sb = make_sengupta_par(Qo=1285.0, alpha_i=0.6, S_init=35.0, df_CO2=0.5, flow=True)
    h_sb = np.full(p_sb['nj'], 1450.0); R_sb = np.ones(p_sb['nj']); ebm_sb = None
    for _ in range(15):
        ho_sb = p_sb['h_o_init'] - p_sb['mu'] * s_globmean(h_sb, p_sb)
        Sal_sb = p_sb['S_init'] * p_sb['h_o_init'] / ho_sb
        ebm_sb = solve_sengupta_ebm(h_sb, R_sb, ho_sb, Sal_sb, p_sb, state=ebm_sb)
        h_eq_sb = p_sb['k_i'] * (ebm_sb['Tf'] - ebm_sb['Ts']) / p_sb['G']
        h_sb = 0.5 * h_sb + 0.5 * h_eq_sb
    h_sb, R_sb, ho_sb, Sal_sb, _ = step_fis(h_sb, R_sb, ebm_sb, p_sb, n_years=3000)
    h_sb_mean = s_globmean(h_sb, p_sb)
    # Benchmark 2: Fig. 2 open ocean
    r_f5 = run_sengupta_eq(make_sengupta_par(Qo=1285.0, alpha_i=0.6, S_init=35.0, df_CO2=5.0, flow=True), init_mode='warm')
    # Benchmark 3: Initiation salinity shift
    r_s35_open = run_sengupta_eq(make_sengupta_par(Qo=1285.0, alpha_i=0.6, S_init=35.0, df_CO2=0.0, flow=True), init_mode='warm')
    r_s35_sb = run_sengupta_eq(make_sengupta_par(Qo=1285.0, alpha_i=0.6, S_init=35.0, df_CO2=-0.5, flow=True), init_mode='warm')
    r_s15_open = run_sengupta_eq(make_sengupta_par(Qo=1285.0, alpha_i=0.6, S_init=15.0, df_CO2=2.0, flow=True), init_mode='warm')
    r_s15_sb = run_sengupta_eq(make_sengupta_par(Qo=1285.0, alpha_i=0.6, S_init=15.0, df_CO2=1.0, flow=True), init_mode='warm')
    print(f"  Snowball benchmark (F=+0.5, a=0.6, S=35): h_mean={h_sb_mean:.1f} m (pub 1457.8 m, err={abs(h_sb_mean-1457.8)/1457.8*100:.2f}%), Sal={Sal_sb:.2f} PPT")
    print(f"  Fig. 2 open benchmark (F=+5.0, a=0.6, S=35): edge={r_f5['edge']:.1f}d, h_e={r_f5['h_edge']:.1f} m, To_eq={r_f5['To_eq']:+.2f} C (pub +5.7 C)")
    print(f"  Salinity initiation shift: S=35 open@0.0 ({r_s35_open['edge']:.1f}d) -> SB@-0.5 ({r_s35_sb['edge']:.1f}d); "
          f"S=15 open@+2.0 ({r_s15_open['edge']:.1f}d) -> SB@+1.0 ({r_s15_sb['edge']:.1f}d) (~1.8-2.0 W/m2 shift, pub +1.8 W/m2)")
    assert abs(h_sb_mean - 1457.8) < 5.0
    assert abs(r_f5['To_eq'] - 5.7) < 0.35
    assert r_s35_open['edge'] > 15.0 and r_s35_sb['edge'] == 0.0
    assert r_s15_open['edge'] > 15.0 and r_s15_sb['edge'] == 0.0

    # 3.2 Jormungand warm cooling: phi_rho=20 deg (HIDDEN) vs 35 deg (ACCESSIBLE)
    print("\n[3.2] Jormungand warm cooling (a_bare=0.45, a_snow=0.79) — Flow vs No-Flow:")
    for phi_rho, F_list in [(20.0, [6.0, 4.0, 2.0, 0.0]), (35.0, [10.0, 4.0, 2.0, 0.0, -2.0])]:
        ai = np.where(np.abs(p0['lat']) < phi_rho, 0.45, 0.79)
        print(f"  [phi_rho = {phi_rho:.0f} deg — Pillar I predicts {'HIDDEN' if phi_rho < 32 else 'ACCESSIBLE'} at D_eff=0.3355, a_o=0.10]:")
        for Fv in F_list:
            rn = run_sengupta_eq(make_sengupta_par(Qo=1285.0, alpha_i=ai, S_init=35.0, df_CO2=Fv, flow=False), init_mode='warm')
            rf = run_sengupta_eq(make_sengupta_par(Qo=1285.0, alpha_i=ai, S_init=35.0, df_CO2=Fv, flow=True), init_mode='warm')
            print(f"    F={Fv:+5.1f}: NOFL edge={rn['edge']:5.1f}d (h_e={rn['h_edge']:5.0f}m) | "
                  f"FLOW edge={rf['edge']:5.1f}d (h_e={rf['h_edge']:5.0f}m, v={rf['v_yr']:5.0f}m/yr, q_adv={rf['q_adv']:4.1f}W/m2)")
            if phi_rho == 20.0 and Fv == 0.0:
                assert rn['edge'] == 0.0 and rf['edge'] == 0.0
            if phi_rho == 35.0 and Fv in (4.0, 2.0, 0.0):
                assert rf['edge'] > 15.0 and rn['edge'] > 15.0
                assert rn['h_edge'] / rf['h_edge'] > 3.5
                assert rf['q_adv'] < 10.0
            if phi_rho == 35.0 and Fv == -2.0:
                assert rn['edge'] == 0.0 and rf['edge'] == 0.0

    # 3.3 Glen's-law A(T)^{\pm 1/5} self-regulation check & Quartic h^4 Transient Surge Bistability
    print("\n[3.3] Glen's-law analytical scaling & Quartic h^4 Transient Surge Bistability (phi_rho=20d, F=+4.0, init_edge=13d):")
    A_ratio_20K = math.exp(3.0 * 0.03183 * 20.0)
    print(f"  Analytical Glen's-law +20 K BASIR scaling: A_ratio={A_ratio_20K:.2f}x -> "
          f"h_eq~A^(-1/5)={A_ratio_20K**(-0.2):.2f}x, v_eq~A^(+2/5)={A_ratio_20K**0.4:.2f}x, q_eq~A^(+1/5)={A_ratio_20K**0.2:.2f}x")
    ai20 = np.where(np.abs(p0['lat']) < 20.0, 0.45, 0.79)
    surge = {}
    for h0 in [100.0, 200.0, 350.0]:
        r = run_sengupta_eq(make_sengupta_par(Qo=1285.0, alpha_i=ai20, S_init=35.0, df_CO2=4.0, flow=True),
                            init_mode='waterbelt', init_edge_lat=13.0, h0_wb=h0)
        d = r['init_diag']
        surge[h0] = (d['dT_eq'], d['v0_yr'], d['q0'], r['edge'], r['To_eq'])
        print(f"  h0={h0:5.1f} m: init(To-Tf={d['dT_eq']:+5.2f} K, v0={d['v0_yr']:7.1f} m/yr, q0={d['q0']:6.1f} W/m2) "
              f"-> final edge={r['edge']:5.1f}d (To_eq={r['To_eq']:+5.2f} C)")
    q_ratio_2 = surge[200.0][2] / surge[100.0][2]
    q_ratio_35 = surge[350.0][2] / surge[100.0][2]
    print(f"  Quartic scaling ratios: q0(200)/q0(100)={q_ratio_2:.2f} (exact 2^4=16.0), q0(350)/q0(100)={q_ratio_35:.1f} (exact 3.5^4=150.1)")
    assert 14.0 < q_ratio_2 < 18.0
    assert 130.0 < q_ratio_35 < 170.0
    assert surge[100.0][3] > 10.0 and surge[200.0][3] > 10.0
    assert surge[350.0][3] == 0.0
    print(f"[PART 3 PASSED in {time.time() - t0:.2f} s]\n")


if __name__ == '__main__':
    t_start = time.time()
    run_part1()
    run_part2()
    run_part3()
    print("=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED (total runtime: {time.time() - t_start:.2f} s)")
    print("=" * 78)
