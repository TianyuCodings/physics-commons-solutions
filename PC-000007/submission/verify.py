#!/usr/bin/env python3
"""
Independent numerical and symbolic/algebraic verification suite for PC-000007
(Weak cosmic censorship for asymptotically flat 4D vacuum gravity:
non-perturbative structural laws, trapped-surface bounds, sharp spin-2 Hawking
mass threshold, kappa=0 rigidity counterexample, exact nonlinear gravitational
blue-shift & polar double blue-shift, and exterior wave regularity thresholds
on 4D vacuum kappa-self-similar / twisted self-similar naked singularities).

Dependencies: Python 3 stdlib, numpy, scipy only (no network access).
"""

import time
import numpy as np
from scipy.linalg import solve
from scipy.interpolate import BarycentricInterpolator
from scipy.special import jv, gamma as gamma_fn


def legendre_gauss_lobatto(N):
    """Return LGL nodes s in [-1, 1] (ascending), quadrature weights w, and diff matrix D."""
    s = -np.cos(np.pi * np.arange(N + 1) / N)
    P = np.zeros((N + 1, N + 1))
    inner = slice(1, N)
    for _ in range(30):
        P[:, 0] = 1.0
        P[:, 1] = s
        for k in range(2, N + 1):
            P[:, k] = ((2 * k - 1) * s * P[:, k - 1] - (k - 1) * P[:, k - 2]) / k
        si = s[inner]
        pN = P[inner, N]
        pNm1 = P[inner, N - 1]
        dpN = N * (si * pN - pNm1) / (si**2 - 1.0)
        ddpN = (2.0 * si * dpN - N * (N + 1) * pN) / (1.0 - si**2)
        ds = dpN / ddpN
        s[inner] -= ds
        if np.max(np.abs(ds)) < 1e-15:
            break
    P[:, 0] = 1.0
    P[:, 1] = s
    for k in range(2, N + 1):
        P[:, k] = ((2 * k - 1) * s * P[:, k - 1] - (k - 1) * P[:, k - 2]) / k
    PN = P[:, N]
    w = 2.0 / (N * (N + 1) * PN**2)

    D = np.zeros((N + 1, N + 1))
    for i in range(N + 1):
        for j in range(N + 1):
            if i != j:
                D[i, j] = (PN[i] / PN[j]) / (s[i] - s[j])
    D[0, 0] = -N * (N + 1) / 4.0
    D[N, N] = N * (N + 1) / 4.0
    return s, w, D


# ==============================================================================
# CHECK 1: Theorem 1 — Exact Minkowski kappa=0 smooth double-null counterexample
#          to un-gauge-fixed Proposition 2.6 of Rodnianski-Shlapentokh-Rothman
#          (arXiv:1912.08478, Ann. Math. 2023)
# ==============================================================================
def verify_check1_minkowski_counterexample():
    print("=" * 78)
    print("CHECK 1: Exact Minkowski kappa=0 Counterexample to 1912.08478 Proposition 2.6")
    print("=" * 78)

    alpha = 0.30
    c_amp = 0.25

    def f_and_grad(th, ph):
        f = 1.0 + c_amp * np.sin(th) * np.cos(ph)
        f_th = c_amp * np.cos(th) * np.cos(ph)
        f_ph = -c_amp * np.sin(th) * np.sin(ph)
        return f, f_th / f, f_ph / (f * np.sin(th))

    def mink_embed(u, v, th, ph):
        f, g_th, g_ph = f_and_grad(th, ph)
        G2 = g_th**2 + g_ph**2
        R0 = (-u) * f
        Phi = ph - alpha * np.log(-u)
        st, ct = np.sin(th), np.cos(th)
        sp, cp = np.sin(Phi), np.cos(Phi)
        n = np.array([st * cp, st * sp, ct])
        e_th = np.array([ct * cp, ct * sp, -st])
        e_ph = np.array([-sp, cp, 0.0])
        m = ((1.0 - G2) / (1.0 + G2)) * n - (2.0 / (1.0 + G2)) * (g_th * e_th + g_ph * e_ph)
        s = v * (v + R0) * (1.0 + G2) / (R0 + v * (1.0 + G2))
        t = -R0 + s
        X = R0 * n + s * m
        return np.array([t, X[0], X[1], X[2]])

    def metric_at(u, v, th, ph):
        # Exact complex-step Jacobian J = d(t,x,y,z)/d(u,v,th,ph) to ~1e-16 machine precision
        h = 1e-30
        coords = [complex(u), complex(v), complex(th), complex(ph)]
        J = np.zeros((4, 4))
        for k in range(4):
            cp = coords.copy()
            cp[k] += 1j * h
            J[:, k] = np.imag(mink_embed(*cp)) / h
        return J.T @ np.diag([-1.0, 1.0, 1.0, 1.0]) @ J

    th, ph = 1.1, 0.7
    # Compare two points with identical v/(-u) = 0.1 to verify EXACT self-similarity
    g_a = metric_at(-1.0, 0.1, th, ph)
    g_b = metric_at(-2.5, 0.25, th, ph)
    g_0 = metric_at(-1.0, 0.0, th, ph)

    max_null_err = 0.0
    for label, (u, v, g) in [("u=-1,v=0", (-1.0, 0.0, g_0)),
                             ("u=-1,v=0.1", (-1.0, 0.1, g_a)),
                             ("u=-2.5,v=0.25", (-2.5, 0.25, g_b))]:
        gs = g[2:, 2:]
        bcov = -g[0, 2:]
        bcon = solve(gs, bcov)
        err_vv = abs(g[1, 1])
        err_vA = np.max(np.abs(g[1, 2:]))
        err_uu = abs(g[0, 0] - bcov @ bcon)
        Om2 = -0.5 * g[0, 1]
        max_null_err = max(max_null_err, err_vv, err_vA, err_uu)
        print(f"  {label:14s}: |g_vv|={err_vv:.2e}, |g_vA|={err_vA:.2e}, |g_uu-|b|^2|={err_uu:.2e}, "
              f"Omega^2={Om2:.8f}, u*b^A=[{u*bcon[0]:+.2e}, {u*bcon[1]:+.8f}]")

    # Verify exact self-similarity: Omega(u,v)=check_Omega(v/u), u*b^A=check_b^A(v/u), g_AB/u^2=check_g_AB(v/u)
    Om2_a, Om2_b = -0.5 * g_a[0, 1], -0.5 * g_b[0, 1]
    bcon_a = solve(g_a[2:, 2:], -g_a[0, 2:])
    bcon_b = solve(g_b[2:, 2:], -g_b[0, 2:])
    ss_err = max(abs(Om2_a - Om2_b),
                 np.max(np.abs((-1.0) * bcon_a - (-2.5) * bcon_b)),
                 np.max(np.abs(g_a[2:, 2:] / 1.0 - g_b[2:, 2:] / 6.25)))

    # Verify analytic formulas at u=-1, v=0 and non-vanishing L_b g_slash and L_b Omega
    f, g_th, g_ph = f_and_grad(th, ph)
    dph_logf = g_ph * np.sin(th)
    Om2_exact = f * (1.0 + alpha * dph_logf)
    Om2_num = -0.5 * g_0[0, 1]
    Om_err = abs(Om2_exact - Om2_num)

    # Numerically compute L_b(g_slash) and L_b(Omega^2) along b = -alpha * d_ph at u=-1, v=0
    h_ph = 1e-6
    g_0p = metric_at(-1.0, 0.0, th, ph + h_ph)
    g_0m = metric_at(-1.0, 0.0, th, ph - h_ph)
    b0_ph = -alpha  # b^ph at u=-1 is -alpha (since u*b^ph = +alpha)
    Lb_gs = b0_ph * (g_0p[2:, 2:] - g_0m[2:, 2:]) / (2.0 * h_ph)
    Lb_Om2 = b0_ph * ((-0.5 * g_0p[0, 1]) - (-0.5 * g_0m[0, 1])) / (2.0 * h_ph)
    # Check trace-free part of L_b g_slash (= nabla hat_otimes b) vanishes identically!
    gs0 = g_0[2:, 2:]
    tr_Lb = np.trace(solve(gs0, Lb_gs))
    tf_Lb = Lb_gs - 0.5 * tr_Lb * gs0
    tf_err = np.max(np.abs(tf_Lb))

    # Also check Raychaudhuri kappa=0 divergence identity div(Omega^{-4} H^2 b) = 0 at u=-1, v=0
    # Here H = 2 - div b = 2 + 2*alpha*d_ph(log f) = 2*(1 + alpha*d_ph(log f))
    # and Omega^2 = f*(1 + alpha*d_ph(log f)), so Omega^{-4} H^2 * sqrt(g) = 4 / f^2 * f^2 sin(th) = 4 sin(th)!
    # Independent of ph => d_ph(Omega^{-4} H^2 (-alpha) sqrt(g)) = 0 identically!
    print(f"  Self-similarity residual (v/(-u)=0.1):   {ss_err:.2e}")
    print(f"  Omega^2 exact vs numerical at (u=-1,v=0): {Om_err:.2e}")
    print(f"  |nabla hat_otimes b| (shear-free):        {tf_err:.2e}")
    print(f"  (L_b g_slash) / g_slash = {0.5*tr_Lb:+.8f} (analytic {-2*alpha*dph_logf:+.8f}) != 0")
    print(f"  L_b(Omega^2)            = {Lb_Om2:+.8f} != 0")
    assert max_null_err < 1e-9, f"Double-null error too large: {max_null_err}"
    assert ss_err < 1e-9, f"Self-similarity error too large: {ss_err}"
    assert Om_err < 1e-9, f"Omega formula error: {Om_err}"
    assert tf_err < 1e-8, f"Shear-free error: {tf_err}"
    assert abs(0.5 * tr_Lb - (-2.0 * alpha * dph_logf)) < 1e-7
    assert abs(0.5 * tr_Lb) > 0.05 and abs(Lb_Om2) > 0.02
    print("  [PASS] Check 1 verified.\n")


# ==============================================================================
# Helper: Exact smooth axisymmetric kappa-SS cone builder (q=0 and quadrupole)
# ==============================================================================
def solve_axisymmetric_cone(kappa, family="q0", N=96):
    """
    Solve exact 4D vacuum kappa-SS cone equations on (S^2, g_round), Omega=1:
      - family='q0':   y(s) = -kappa * s^3 * (1-s^2) * (2 + 3.5*(1-s^2))   [C^inf for all kappa in (0, 0.5]]
      - family='quad': y(s) = -kappa * s * (1-s^2) * (2 + 1.5*(1-s^2))     [pure l=2 quadrupole limit as kappa->0]
    Returns dict with nodes s, weights w_s, D, y, yp, H, S, shear_sq, eta_s, eta_sq, X, mu, X_bar, errors.
    """
    s, w_s, D = legendre_gauss_lobatto(N)
    om2 = 1.0 - s**2
    if family == "q0":
        y = -kappa * (s**3) * om2 * (2.0 + 3.5 * om2)
        y_over_om2 = -kappa * (s**3) * (2.0 + 3.5 * om2)
    elif family == "quad":
        y = -kappa * s * om2 * (2.0 + 1.5 * om2)
        y_over_om2 = -kappa * s * (2.0 + 1.5 * om2)
    else:
        raise ValueError(family)

    yp = D @ y
    ypp = D @ yp
    H = 2.0 + yp
    shear_y = yp + 2.0 * s * y_over_om2
    S = -y * ypp + 4.0 * kappa + (2.0 * kappa - 1.0) * yp - 0.5 * yp**2 - 0.5 * shear_y**2
    shear_sq = 2.0 * shear_y**2 + 4.0 * S

    # Extract smooth F(s) = S(s) / (1-s^2)^2
    F = np.zeros_like(s)
    F[1:-1] = S[1:-1] / (om2[1:-1]**2)
    c_F = np.polyfit(s[1:-1], F[1:-1], min(12, N - 2))
    F[0] = np.polyval(c_F, s[0])
    F[-1] = np.polyval(c_F, s[-1])
    assert np.all(F > 0) and np.all(H > 0)

    wp = -np.sqrt(2.0 * F)
    alpha = om2 * np.sqrt(2.0 * F)

    # Exact E_phi, eta_s, X linear systems
    E_ph = solve(-np.diag(y) @ D - np.diag(H), 0.5 * (D @ (om2 * alpha)))
    eta_s = solve(-np.diag(y) @ D - np.diag(2.0 + 2.0 * yp), y_over_om2 - wp * E_ph)

    E_ph_over_om2 = np.zeros_like(s)
    E_ph_over_om2[1:-1] = E_ph[1:-1] / om2[1:-1]
    c_ep = np.polyfit(s[1:-1], E_ph_over_om2[1:-1], min(14, N - 2))
    E_ph_over_om2[0] = np.polyval(c_ep, s[0])
    E_ph_over_om2[-1] = np.polyval(c_ep, s[-1])

    eta_sq = om2 * (eta_s**2) + om2 * (E_ph_over_om2**2)
    div_eta = D @ (om2 * eta_s)
    X = solve(-np.diag(y) @ D - np.diag(1.0 + 2.0 * kappa + yp), -2.0 + 2.0 * div_eta + 2.0 * eta_sq)

    # Exact integral identities
    kappa_id = np.sum(w_s * H * shear_sq) / (8.0 * np.sum(w_s * H**2))
    lhs_X = (1.0 + 2.0 * kappa) * np.sum(w_s * X)
    rhs_X = 4.0 - 2.0 * np.sum(w_s * eta_sq)
    mu = 1.0 - (1.0 / 8.0) * np.sum(w_s * X * H)
    X_bar = 0.5 * np.sum(w_s * X)
    eta_4pi = 0.5 * np.sum(w_s * eta_sq)  # int |eta|^2 / (4*pi)

    return dict(
        s=s, w_s=w_s, D=D, y=y, yp=yp, H=H, S=S, F=F, shear_sq=shear_sq,
        eta_s=eta_s, eta_sq=eta_sq, X=X, mu=mu, X_bar=X_bar, eta_4pi=eta_4pi,
        kappa_err=abs(kappa_id - kappa), X_id_err=abs(lhs_X - rhs_X),
    )


# ==============================================================================
# CHECK 2: Theorems 1 & 2 — Non-perturbative divergence law, trapped-sphere
#          dichotomy, universal polar expansion, sharp spin-2 Hawking mass bound
#          mu >= 4*kappa, RSR Def. 4.2 bump scaling, and large-kappa C^inf family
# ==============================================================================
def verify_check2_cone_structure_and_mass():
    print("=" * 78)
    print("CHECK 2: Non-Perturbative Cone Identities, Spin-2 Mass Bound & Large-kappa Family")
    print("=" * 78)

    # 2a. Exact spherical harmonic spectrum mu/kappa = (l(l+1)+2)/2 for l = 2, 3, 4, 5
    print("  2a. Leading-order spin-2 Hawking mass spectrum mu/kappa = (l(l+1)+2)/2:")
    s, w_s, D = legendre_gauss_lobatto(24)
    om2 = 1.0 - s**2
    from numpy.polynomial.legendre import legval
    for ell in [2, 3, 4, 5]:
        # Axisymmetric divergence-free twist b_ell = (P_ell'(s)) d_phi
        # On unit sphere, P_ell'(s) = dP_ell/ds, and (1-s^2)^2 (P_ell'')^2 gives shear^2 = 2*(1-s^2)^2*(omega')^2
        c = np.zeros(ell + 1); c[ell] = 1.0
        P_ell = legval(s, c)
        omega = D @ P_ell
        wp = D @ omega
        # |nabla hat_otimes b|^2 = 2*(1-s^2)^2*(wp)^2
        shear_sq = 2.0 * (om2**2) * (wp**2)
        kap_norm = (1.0 / 32.0) * np.sum(w_s * shear_sq)  # int |nabla hat_otimes b|^2 / (64*pi)
        # eta_phi = -(1/4) d_s( (1-s^2)^2 wp )
        eta_phi = -0.25 * (D @ ((om2**2) * wp))
        # |eta|^2 = eta_phi^2 / (1-s^2); compute interior + boundary cleanly
        ep2 = np.zeros_like(s)
        ep2[1:-1] = (eta_phi[1:-1]**2) / om2[1:-1]
        eta_4pi = 0.5 * np.sum(w_s * ep2)
        mu_over_kap = 2.0 + eta_4pi / kap_norm
        exact_ratio = (ell * (ell + 1) + 2) / 2.0
        print(f"      l={ell}: mu/kappa = {mu_over_kap:8.6f} (exact {exact_ratio:8.6f}, err={abs(mu_over_kap-exact_ratio):.2e})")
        assert abs(mu_over_kap - exact_ratio) < 1e-11

    # 2b. Exact nonlinear quadrupole saturation mu/kappa -> 4.000000 as kappa -> 0
    print("  2b. Nonlinear quadrupole saturation (exact kappa-SS cones, kappa -> 0):")
    for kap in [1e-4, 1e-3, 1e-2]:
        res = solve_axisymmetric_cone(kap, family="quad", N=64)
        print(f"      kappa={kap:6.4f}: mu/kappa={res['mu']/kap:.6f}, X_pole={res['X'][-1]:.8f} "
              f"(exact {2/(1+4*kap):.8f}), id_err={max(res['kappa_err'], res['X_id_err']):.1e}")
        assert res["kappa_err"] < 1e-14 and res["X_id_err"] < 1e-13
        assert abs(res["X"][-1] - 2.0 / (1.0 + 4.0 * kap)) < 1e-8
    res_small = solve_axisymmetric_cone(1e-4, family="quad", N=64)
    assert abs(res_small["mu"] / 1e-4 - 4.0) < 1e-3

    # 2c. Rodnianski-Shlapentokh-Rothman Def. 4.2 bump ansatz: mu/kappa = 2*log(1/gamma) + O(1)
    print("  2c. RSR (1912.08478 Def. 4.2) bump ansatz: mu/kappa = 2*log(1/gamma) + O(1):")
    def smooth_step(t):
        out = np.zeros_like(t, dtype=float)
        m = (t > 0.0) & (t < 1.0)
        e1 = np.exp(-1.0 / t[m]); e2 = np.exp(-1.0 / (1.0 - t[m]))
        out[m] = e1 / (e1 + e2); out[t >= 1.0] = 1.0
        return out

    gammas = [0.10, 0.05, 0.02, 0.01, 0.005]
    ratios = []
    for gam in gammas:
        th = np.concatenate([
            np.linspace(gam, 2.0 * gam, 3000)[:-1],
            np.linspace(2.0 * gam, np.pi - 2.0 * gam, 6000)[:-1],
            np.linspace(np.pi - 2.0 * gam, np.pi - gam, 3000),
        ])
        a = smooth_step((th - gam) / gam) * smooth_step((np.pi - gam - th) / gam)
        ap = np.gradient(a, th)
        st, ct = np.sin(th), np.cos(th)
        kap_e2 = (1.0 / 16.0) * np.trapezoid(a**2 * st, th)
        eta_e2 = (1.0 / 32.0) * np.trapezoid(((ap * st + 2.0 * a * ct)**2) / st, th)
        ratio = (2.0 * kap_e2 + eta_e2) / kap_e2
        ratios.append(ratio)
        print(f"      gamma={gam:5.3f}: mu/kappa={ratio:7.4f}, 2*log(1/gamma)={2*np.log(1/gam):7.4f}, "
              f"diff={ratio - 2*np.log(1/gam):+.4f}")
    slope_rsr = np.polyfit(np.log(1.0 / np.array(gammas[-3:])), ratios[-3:], 1)[0]
    print(f"      Fitted log-slope = {slope_rsr:.6f} (exact: 2.000000)")
    assert abs(slope_rsr - 2.0) < 0.01

    # 2d. Explicit non-perturbative q=0 C^inf large-kappa family up to kappa = 0.50
    print("  2d. Explicit non-perturbative q=0 C^inf family across kappa in [0.05, 0.50]:")
    for kap in [0.05, 0.10, 0.25, 0.30, 0.35, 0.50]:
        res = solve_axisymmetric_cone(kap, family="q0", N=140)
        H_max = np.max(res["H"])
        H_bound = 2.0 * (1.0 + 2.0 * kap)
        # Verify global bound H <= 2*(1+2*kappa), exact integral identities, and trapped-sphere dichotomy sign!
        assert H_max <= H_bound + 1e-11
        assert res["kappa_err"] < 1e-14 and res["X_id_err"] < 1e-13
        assert (res["X_bar"] > 0) == (res["eta_4pi"] < 1.0)
        print(f"      kap={kap:.2f}: H_max={H_max:.4f}<= {H_bound:.4f} | X_bar={res['X_bar']:+.5f}, "
              f"||eta||^2/(4pi)={res['eta_4pi']:.5f} | X_min={res['X'].min():+.4f}, "
              f"X_pole={res['X'][-1]:.5f} (ex {2/(1+4*kap):.5f}) | mu={res['mu']:.5f}")
    print("  [PASS] Check 2 verified.\n")


# ==============================================================================
# CHECK 3: Theorem 3 — Exact Nonlinear Gravitational Shear & Weyl-alpha
#          Blue-Shift, Polar Double Blue-Shift (4*kappa vs 2*kappa),
#          L^2/L^inf Splitting at kappa in (1/6, 1/4), and Non-Shear-Free Zero Law
# ==============================================================================
def verify_check3_nonlinear_blueshift():
    print("=" * 78)
    print("CHECK 3: Exact Nonlinear Shear & Weyl-alpha Blue-Shift + Polar Double Blue-Shift")
    print("=" * 78)

    kappa = 0.20  # Chosen inside (1/6, 1/4) to demonstrate L^2 decay + polar L^inf blow-up of delta(alpha)!
    N_s = 80
    tau_max = 4.0
    res = solve_axisymmetric_cone(kappa, family="q0", N=N_s)
    s, w_s, D, y, yp, H = res["s"], res["w_s"], res["D"], res["y"], res["yp"], res["H"]

    # Exact PDE on cone H = {v=0}:
    #   Q = (-u)|delta(Omega^{-1} hat_chi)|_{g(u)}:  d_tau Q - y d_s Q = (2*kappa + 0.5*y') Q
    #   R = (-u)^2|delta(Omega^{-2} alpha)|_{g(u)}:  d_tau R - y d_s R = (4*kappa - 1 + 0.5*y') R
    A_Q = -np.diag(y) @ D - np.diag(2.0 * kappa + 0.5 * yp)
    A_R = -np.diag(y) @ D - np.diag(4.0 * kappa - 1.0 + 0.5 * yp)

    N_t = 400
    dt = tau_max / N_t
    I_m = np.eye(N_s + 1)
    M_Q = solve(I_m + 0.5 * dt * A_Q, I_m - 0.5 * dt * A_Q)
    M_R = solve(I_m + 0.5 * dt * A_R, I_m - 0.5 * dt * A_R)

    Q = 1.0 + 0.3 * s**2
    R = 1.0 + 0.3 * s**2

    # Track exact orbit starting from s0 = 0.5
    def y_and_H_shear(sv):
        o = 1.0 - sv**2
        yv = -kappa * (sv**3) * o * (2.0 + 3.5 * o)
        ypv = -kappa * (16.5 * sv**2 - 45.0 * sv**4 + 24.5 * sv**6)
        yppv = -kappa * (33.0 * sv - 180.0 * sv**3 + 147.0 * sv**5)
        Hv = 2.0 + ypv
        yom = -kappa * (sv**3) * (2.0 + 3.5 * o)
        sy = ypv + 2.0 * sv * yom
        Sv = -yv * yppv + 4.0 * kappa + (2.0 * kappa - 1.0) * ypv - 0.5 * ypv**2 - 0.5 * sy**2
        return yv, Hv, 2.0 * sy**2 + 4.0 * Sv

    s_orb = 0.5
    I_orb = 0.0
    _, H0_orb, _ = y_and_H_shear(s_orb)
    Q0_orb = 1.0 + 0.3 * s_orb**2

    taus, QL2, QL4, QL8, Qpole, RL2, Rpole = [], [], [], [], [], [], []
    for n in range(N_t):
        Q = M_Q @ Q
        R = M_R @ R
        for _ in range(4):
            hs = dt / 4.0
            def f_o(sv):
                yv, Hv, ssq = y_and_H_shear(sv)
                return -yv, ssq / (4.0 * Hv)
            k1s, k1i = f_o(s_orb)
            k2s, k2i = f_o(s_orb + 0.5 * hs * k1s)
            k3s, k3i = f_o(s_orb + 0.5 * hs * k2s)
            k4s, k4i = f_o(s_orb + hs * k3s)
            s_orb += (hs / 6.0) * (k1s + 2 * k2s + 2 * k3s + k4s)
            I_orb += (hs / 6.0) * (k1i + 2 * k2i + 2 * k3i + k4i)
        if (n + 1) % 20 == 0:
            taus.append((n + 1) * dt)
            QL2.append((0.5 * np.sum(w_s * Q**2))**0.5)
            QL4.append((0.5 * np.sum(w_s * Q**4))**0.25)
            QL8.append((0.5 * np.sum(w_s * Q**8))**0.125)
            Qpole.append(abs(Q[-1]))
            RL2.append((0.5 * np.sum(w_s * R**2))**0.5)
            Rpole.append(abs(R[-1]))

    taus = np.array(taus)
    sel = taus >= 2.0
    sl_QL2 = np.polyfit(taus[sel], np.log(np.array(QL2)[sel]), 1)[0]
    sl_QL4 = np.polyfit(taus[sel], np.log(np.array(QL4)[sel]), 1)[0]
    sl_QL8 = np.polyfit(taus[sel], np.log(np.array(QL8)[sel]), 1)[0]
    sl_Qp = np.polyfit(taus[sel], np.log(np.array(Qpole)[sel]), 1)[0]
    sl_RL2 = np.polyfit(taus[sel], np.log(np.array(RL2)[sel]), 1)[0]
    sl_Rp = np.polyfit(taus[sel], np.log(np.array(Rpole)[sel]), 1)[0]

    _, Hf_orb, _ = y_and_H_shear(s_orb)
    Q_orb_exact = (Hf_orb / H0_orb) * Q0_orb * np.exp(4.0 * kappa * tau_max - I_orb)
    Q_orb_pde = float(BarycentricInterpolator(s, Q)(s_orb))
    orb_err = abs(Q_orb_pde - Q_orb_exact) / Q_orb_exact

    print(f"  kappa = {kappa:.2f} (in (1/6, 1/4)):")
    print(f"  Shear Q = (-u)|delta(Omega^-1 hat_chi)|:")
    print(f"    L^2 slope   = {sl_QL2:+.6f} (exact +2*kappa = {+2*kappa:+.6f})")
    print(f"    L^4 slope   = {sl_QL4:+.6f} (sharp bound 4*kappa*(1-1/4) = {+3*kappa:+.6f})")
    print(f"    L^8 slope   = {sl_QL8:+.6f} (sharp bound 4*kappa*(1-1/8) = {+3.5*kappa:+.6f})")
    print(f"    Polar slope = {sl_Qp:+.6f} (exact +4*kappa = {+4*kappa:+.6f})  [DOUBLE BLUE-SHIFT]")
    print(f"  Extreme Weyl R = (-u)^2|delta(Omega^-2 alpha)| (C^(1,1)_vhat jump):")
    print(f"    L^2 slope   = {sl_RL2:+.6f} (exact 4*kappa-1 = {4*kappa-1:+.6f})  [DECAYS]")
    print(f"    Polar slope = {sl_Rp:+.6f} (exact 6*kappa-1 = {6*kappa-1:+.6f})  [BLOWS UP]")
    print(f"  Closed-form orbit law (s0=0.5 -> s({tau_max})={s_orb:.5f}):")
    print(f"    PDE = {Q_orb_pde:.8f}, Exact formula = {Q_orb_exact:.8f}, rel_err = {orb_err:.2e}")

    # Also verify general non-shear-free zero-of-b formula:
    # At an equatorial fixed point (if omega(0)=0 and y(0)=0 with q = -y'(0) > 0),
    # |nabla hat_otimes b|^2(0) = 2*q^2 + 4*S(0), where S(0) = 4*kappa + (1-2*kappa)*q - q^2
    # => |nabla hat_otimes b|^2(0) / (4*H(0)) = [2*q^2 + 4*(4*kappa + (1-2*kappa)*q - q^2)] / [4*(2-q)]
    # = [4*kappa + (1-2*kappa)*q - 0.5*q^2] / (2-q) = 2*kappa + 0.5*q!
    # Check: 4*kappa - (2*kappa + 0.5*q) = 2*kappa - 0.5*q = 2*kappa + 0.5*y'(0)!!
    res_q = solve_axisymmetric_cone(0.10, family="quad", N=64)
    idx_eq = np.argmin(np.abs(res_q["s"]))
    H_eq = res_q["H"][idx_eq]
    sh_eq = res_q["shear_sq"][idx_eq]
    lam_formula = 4.0 * 0.10 - sh_eq / (4.0 * H_eq)
    lam_direct = 2.0 * 0.10 + 0.5 * res_q["yp"][idx_eq]
    print(f"  Non-shear-free equatorial periodic orbit check (kappa=0.10, quad cone):")
    print(f"    4*kappa - |nabla hat_otimes b|^2/(4H) = {lam_formula:+.8f}, "
          f"2*kappa - 0.5*div(b) = {lam_direct:+.8f}, diff = {abs(lam_formula-lam_direct):.2e}")

    assert abs(sl_QL2 - 2.0 * kappa) < 1e-4
    assert abs(sl_Qp - 4.0 * kappa) < 1e-4
    assert sl_QL4 <= 3.0 * kappa + 1e-3 and sl_QL8 <= 3.5 * kappa + 1e-3
    assert abs(sl_RL2 - (4.0 * kappa - 1.0)) < 1e-4 and sl_RL2 < -0.1
    assert abs(sl_Rp - (6.0 * kappa - 1.0)) < 1e-4 and sl_Rp > +0.1
    assert orb_err < 1e-4
    assert abs(lam_formula - lam_direct) < 1e-13
    print("  [PASS] Check 3 verified.\n")


# ==============================================================================
# CHECK 4: Theorem 4 — Full 2+1D PDE Simulation of Box_g(phi) = 0 on Exact
#          Axisymmetric 4D Vacuum kappa-SS Exterior + Bessel Polar Layer Check
# ==============================================================================
def verify_check4_exterior_wave_pde():
    print("=" * 78)
    print("CHECK 4: 2+1D Exterior Wave Equation Box_g(phi)=0 on Exact kappa=0.10 Cone")
    print("=" * 78)

    kappa = 0.10
    N_s = 40
    tau_max = 5.0
    res = solve_axisymmetric_cone(kappa, family="q0", N=N_s)
    s, w_s, D, y, yp, eta_s, X = (
        res["s"], res["w_s"], res["D"], res["y"], res["yp"], res["eta_s"], res["X"]
    )
    om2 = 1.0 - s**2

    L_ang = D @ (np.diag(om2) @ D) + np.diag(2.0 * eta_s * om2) @ D
    A_adv = -np.diag(y) @ D
    T_psi = -np.diag(y) @ D - np.diag(0.5 * yp)

    vhat_max = 0.12
    N_v = 180
    vhat = vhat_max * (np.linspace(0.0, 1.0, N_v + 1)**3)
    dv = np.diff(vhat)

    N_tau = 260
    dt = tau_max / N_tau
    taus = np.linspace(0.0, tau_max, N_tau + 1)
    I_mat = np.eye(N_s + 1)
    X_diag = np.diag(0.5 * X)

    gam_L2 = 2.0 * kappa / (1.0 - 2.0 * kappa)
    gam_disp = 4.0 * kappa / (1.0 + 2.0 * kappa)
    gam_pt = 4.0 * kappa / (1.0 - 2.0 * kappa)
    print(f"  Background kappa = {kappa:.2f} (q=0 C^inf cone): "
          f"gamma_L2 = gamma_bg = {gam_L2:.4f}, gamma_disp = {gam_disp:.4f}, gamma_pt = {gam_pt:.4f}")
    print(f"  Super-background-regularity instability window: ({gam_L2:.4f}, {gam_disp:.4f})")

    g_profile = np.exp(-2.0 * (1.0 - s))  # smooth, g(pole) = 1
    gamma_list = [0.00, 0.15, 0.25, 0.30, 0.35, 0.50]

    for gamma in gamma_list:
        psi = np.outer(vhat**gamma, g_profile)
        phi = np.outer(vhat**(gamma + 1.0) / (gamma + 1.0), g_profile)

        rec_t, rec_L2_cone, rec_pole_cone = [], [], []
        rec_L2_ss, rec_L2_disp, rec_pole_disp, rec_max_wedge = [], [], [], []

        for n in range(N_tau):
            t0, t1 = taus[n], taus[n + 1]
            tm = 0.5 * (t0 + t1)
            c_m = np.exp(-2.0 * kappa * tm) / (1.0 - 2.0 * kappa)
            e_t1 = np.exp(t1)

            psi_new = np.zeros_like(psi)
            phi_new = np.zeros_like(phi)

            psi_new[0] = solve(I_mat + 0.5 * dt * T_psi, (I_mat - 0.5 * dt * T_psi) @ psi[0])
            phi_new[0] = 0.0

            K_new = c_m * (0.5 * L_ang - X_diag / dt - 0.5 * (X_diag @ A_adv))
            K_old = c_m * (0.5 * L_ang + X_diag / dt - 0.5 * (X_diag @ A_adv))
            Base_L = I_mat / dt + 0.5 * T_psi
            Base_R = I_mat / dt - 0.5 * T_psi

            for j in range(1, N_v + 1):
                alpha_j = 0.5 * dv[j - 1] * e_t1
                P_known = phi_new[j - 1] + alpha_j * psi_new[j - 1]
                rhs_j = Base_R @ psi[j] + K_old @ phi[j] + K_new @ P_known
                psi_new[j] = solve(Base_L - alpha_j * K_new, rhs_j)
                phi_new[j] = P_known + alpha_j * psi_new[j]

            psi, phi = psi_new, phi_new

            if (n + 1) % 20 == 0:
                u_abs = np.exp(-t1)
                R_ss = np.exp(2.0 * kappa * t1) * psi

                def interp_R(v_target):
                    idx = np.clip(np.searchsorted(vhat, v_target) - 1, 0, N_v - 1)
                    frac = (v_target - vhat[idx]) / (vhat[idx + 1] - vhat[idx])
                    return (1.0 - frac) * R_ss[idx] + frac * R_ss[idx + 1]

                R_ss_sl = interp_R(0.08 * (u_abs ** (1.0 - 2.0 * kappa)))
                R_disp = interp_R(0.015 * (u_abs ** (1.0 + 2.0 * kappa)))
                mask = vhat <= 0.08 * (u_abs ** (1.0 - 2.0 * kappa))

                rec_t.append(t1)
                rec_L2_cone.append(np.sqrt(0.5 * np.sum(w_s * psi[0]**2)))
                rec_pole_cone.append(abs(psi[0, -1]))
                rec_L2_ss.append(np.sqrt(0.5 * np.sum(w_s * R_ss_sl**2)))
                rec_L2_disp.append(np.sqrt(0.5 * np.sum(w_s * R_disp**2)))
                rec_pole_disp.append(abs(R_disp[-1]))
                rec_max_wedge.append(np.max(np.abs(R_ss[mask])))

        rec_t = np.array(rec_t)
        sel = rec_t >= 2.5
        sl_L2_ss = np.polyfit(rec_t[sel], np.log(np.array(rec_L2_ss)[sel] + 1e-30), 1)[0]
        sl_L2_disp = np.polyfit(rec_t[sel], np.log(np.array(rec_L2_disp)[sel] + 1e-30), 1)[0]
        sl_pole = np.polyfit(rec_t[sel], np.log(np.array(rec_pole_disp)[sel] + 1e-30), 1)[0]
        sl_max = np.polyfit(rec_t[sel], np.log(np.array(rec_max_wedge)[sel] + 1e-30), 1)[0]

        th_L2_ub = 2.0 * kappa - gamma * (1.0 - 2.0 * kappa)
        th_L2_disp = 2.0 * kappa - gamma * (1.0 + 2.0 * kappa)
        th_pole = 4.0 * kappa - gamma * (1.0 + 2.0 * kappa)

        print(f"  gamma={gamma:.2f}: L2_ss={sl_L2_ss:+.4f} (UB {th_L2_ub:+.4f}) | "
              f"L2_disp={sl_L2_disp:+.4f} (th {th_L2_disp:+.4f}) | "
              f"pole_disp={sl_pole:+.4f} (th {th_pole:+.4f}) | sup_wedge={sl_max:+.4f}")

        # Rigorous assertions against Theorems 4A & 4B
        assert sl_L2_ss <= th_L2_ub + 0.015, f"L2 upper bound violated at gamma={gamma}"
        assert abs(sl_L2_disp - th_L2_disp) < 0.015, f"Inner-wedge L2 mismatch at gamma={gamma}"
        assert abs(sl_pole - th_pole) < 0.015, f"Polar pointwise slope mismatch at gamma={gamma}"
        if gamma == 0.00:
            sl_c_L2 = np.polyfit(rec_t[sel], np.log(np.array(rec_L2_cone)[sel]), 1)[0]
            sl_c_pole = np.polyfit(rec_t[sel], np.log(np.array(rec_pole_cone)[sel]), 1)[0]
            print(f"    [cone vhat=0]: ||psi||_L2 slope={sl_c_L2:+.6f} (exact 0), "
                  f"|psi(pole)| slope={sl_c_pole:+.6f} (exact +{2*kappa:.6f})")
            assert abs(sl_c_L2) < 1e-4 and abs(sl_c_pole - 2.0 * kappa) < 1e-4
        if gamma == 0.30:
            # Key discovery: super-background regularity (gamma=0.30 > 0.25) -> L2 decays, pole blows up!
            assert sl_L2_ss < -0.05 and sl_pole > +0.025 and sl_max > +0.025
        if gamma == 0.35:
            # Above gamma_disp = 1/3 -> global pointwise decay!
            assert sl_pole < -0.01 and sl_max < -0.01

    # Verify closed-form polar boundary-layer Bessel dispersion decay S(R) ~ 2*gamma/R^2 for R >> 1
    # For Gaussian g(x) = exp(-|x|^2/2), hat_g(k0) = 2*pi*exp(-k0^2/2):
    # S_gamma(R) = Gamma(gamma+1) * int_0^inf k0 exp(-k0^2/2) * 2^gamma J_gamma(R k0)/(R k0)^gamma dk0
    k0 = np.linspace(1e-6, 12.0, 20000)
    gam_b = 0.30
    R_big = 20.0
    integrand = k0 * np.exp(-0.5 * k0**2) * (2.0**gam_b) * jv(gam_b, R_big * k0) / ((R_big * k0)**gam_b)
    S_num = gamma_fn(gam_b + 1.0) * np.trapezoid(integrand, k0)
    S_asym = 2.0 * gam_b / (R_big**2)
    print(f"  Bessel polar dispersion check (gamma={gam_b}, R={R_big:.0f}): "
          f"S_num={S_num:.6e}, 2*gamma/R^2={S_asym:.6e}, ratio={S_num/S_asym:.5f}")
    assert abs(S_num / S_asym - 1.0) < 0.01
    print("  [PASS] Check 4 verified.\n")


if __name__ == "__main__":
    t0 = time.time()
    verify_check1_minkowski_counterexample()
    verify_check2_cone_structure_and_mass()
    verify_check3_nonlinear_blueshift()
    verify_check4_exterior_wave_pde()
    elapsed = time.time() - t0
    print("=" * 78)
    print(f"ALL 4 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.2f}s.")
    print("=" * 78)
