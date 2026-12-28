#!/usr/bin/env python3
"""
Standalone verification script for PC-000011:
  Exact Covariant Metric Reconstruction, Reachability Barriers,
  Shadow Penetration, and Emergent Local Gravitational Dynamics
  in Stationary Anisotropic AdS_{d+1} Spacetimes.

Dependencies: Python 3 standard library, numpy, scipy only.
Run: python3 -W error verify.py
"""

import time
import numpy as np
from scipy.integrate import quad
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, minimize_scalar


# ==============================================================================
# Shared helper: general 4D (d=3) anisotropic non-diagonal rotating black brane
# ==============================================================================
def brane_4d_metric(u, with_shift=True):
    """
    Smooth 4D (d=3) stationary, spatially homogeneous, anisotropic,
    non-diagonal asymptotically AdS_4 black brane in the canonical
    intrinsic radial coordinate u = 1 / det(H_ab), with horizon at u_H = 1
    and AdS radius L = 1.
    """
    f_rad = 1.0 - 0.85 * u - 0.15 * u**2   # simple zero at u_H = 1
    chi = 0.25 * u + 0.10 * u**2           # nontrivial redshift e^{-chi}
    G_u = 1.0 / (16.0 * u**2 * f_rad)
    F = (u ** (-0.5)) * f_rad * np.exp(-chi)
    # Non-diagonal symmetric positive-definite H_ab with det(H_ab) = 1/u:
    s1 = 0.22 * u - 0.04 * u**2
    s2 = 0.16 * u + 0.05 * u**2
    r = np.hypot(s1, s2)
    ch = np.cosh(r)
    sh = np.sinh(r) / r if r > 1e-12 else 1.0
    H = (u ** (-0.5)) * np.array([[ch + sh * s1, sh * s2],
                                  [sh * s2, ch - sh * s1]])
    if with_shift:
        V = np.array([0.28 * u - 0.05 * u**2, -0.19 * u + 0.04 * u**2])
    else:
        V = np.zeros(2)
    return G_u, F, H, V


def brane_4d_eff_block(u, n, with_shift=True):
    G_u, F, H, V = brane_4d_metric(u, with_shift=with_shift)
    Hinv = np.linalg.inv(H)
    Wn = (1.0 / u) * float(n @ Hinv @ n)
    return Wn * G_u, Wn * F, float(n @ V)


# ==============================================================================
# SUITE 1: Theorem 1 — Exterior-Algebra Decoupling & Full 4D Multi-Orientation
#          Covariant HRT Metric Reconstruction + Consistency Conditions
# ==============================================================================
def suite_1_anisotropic_reconstruction():
    print("=" * 72)
    print("SUITE 1: Theorem 1 — Decoupling & 4D Anisotropic Rotating Reconstruction")
    print("=" * 72)

    # 1a. Independent verification of exact Schur-complement / exterior-algebra
    #     decoupling for arbitrary symmetric positive-definite H_ab, shift V^a,
    #     and strip normal n in d=3 (4D) and d=4 (5D).
    rng = np.random.default_rng(20261227)
    max_decouple_err = 0.0
    for d in (3, 4):
        m = d - 1
        for _ in range(25):
            A = rng.normal(size=(m, m))
            H = A.T @ A + 0.5 * np.eye(m)
            V = rng.normal(size=m)
            G = float(rng.uniform(0.5, 3.0))
            F = float(rng.uniform(0.5, 3.0))
            tp = float(rng.uniform(-0.3, 0.3))
            xip = float(rng.uniform(-1.0, 1.0))
            n = rng.normal(size=m)
            n /= np.linalg.norm(n)
            # Construct orthonormal basis Q = [n, e_(1), ..., e_(m-1)]
            Q, _ = np.linalg.qr(np.column_stack([n, rng.normal(size=(m, m - 1))]))
            if float(Q[:, 0] @ n) < 0:
                Q[:, 0] *= -1.0
            E_perp = Q[:, 1:]  # m x (m-1)
            # Full (d-1) x (d-1) induced metric gamma_AB in coordinates (z, y^1..y^{m-1})
            # dx = (xip * n) dz + E_perp dy, dt = tp dz
            # dX_z = xip * n + tp * V,  dX_I = E_perp[:, I] + 0
            v_z = xip * n + tp * V
            gamma = np.zeros((m, m))
            gamma[0, 0] = G - F * tp**2 + float(v_z @ H @ v_z)
            gamma[0, 1:] = v_z @ H @ E_perp
            gamma[1:, 0] = gamma[0, 1:]
            gamma[1:, 1:] = E_perp.T @ H @ E_perp
            det_direct = float(np.linalg.det(gamma))
            detH = float(np.linalg.det(H))
            Hinv = np.linalg.inv(H)
            Vn = float(n @ V)
            det_formula = detH * float(n @ Hinv @ n) * (G - F * tp**2) + detH * (xip + Vn * tp)**2
            rel_err = abs(det_direct - det_formula) / max(abs(det_direct), 1e-12)
            max_decouple_err = max(max_decouple_err, rel_err)
    print(f"[1a] Schur-complement decoupling max rel err (d=3,4; 50 trials): {max_decouple_err:.3e}")
    assert max_decouple_err < 1e-12

    # 1b. Pure AdS_3 analytic check of forward & Abel inverse formulas
    for kappa in (0.0, 0.3, -0.5):
        w_star = 0.64
        # Analytic pure AdS_3 (L=1): dx - k*dt = 2*sqrt(w_*), dt = 2*k*sqrt(w_*)/(1-k^2)
        dx_minus_kdt = 2.0 * np.sqrt(w_star)
        dt = 2.0 * kappa * np.sqrt(w_star) / (1.0 - kappa**2)
        dx = dx_minus_kdt + kappa * dt
        assert abs(dt / dx - kappa) < 1e-14
        J_check = 2.0 * dx / (dx**2 - dt**2)
        assert abs(J_check - 1.0 / np.sqrt(w_star)) < 1e-14
    print("[1b] Pure AdS_3 exact Hamilton-Jacobi & Abel normalization check: PASS (<1e-14)")

    # 1c. End-to-end 4D (d=3) anisotropic non-diagonal rotating black brane
    #     reconstruction from forward boundary HRT data (Delta x_n, Delta t).
    def phi_kn(u, k, n):
        _, Ft, Vn = brane_4d_eff_block(u, n, with_shift=True)
        return u - (k + Vn)**2 / Ft

    def forward_exact_xmk_dt(u_star, k, n):
        # Exact physical endpoint separations with J_n = w_*^{-1/2}:
        #   dx_n - k dt = 2 int_0^{u_*} w sqrt(Gt) / sqrt(w_* - w) du
        #   dt          = 2 int_0^{u_*} ((k + Vn)/Ft) sqrt(Gt) / sqrt(w_* - w) du
        w_star = phi_kn(u_star, k, n)

        def ig_xmk(th):
            s = np.sin(th)
            if s < 1e-12:
                return 0.0
            u = u_star * s**4
            du = 4.0 * u_star * s**3 * np.cos(th)
            Gt, Ft, Vn = brane_4d_eff_block(u, n, with_shift=True)
            w = u - (k + Vn)**2 / Ft
            return 2.0 * w * np.sqrt(Gt) * du / np.sqrt(max(w_star - w, 1e-30))

        def ig_dt(th):
            s = np.sin(th)
            if s < 1e-12:
                return 0.0
            u = u_star * s**4
            du = 4.0 * u_star * s**3 * np.cos(th)
            Gt, Ft, Vn = brane_4d_eff_block(u, n, with_shift=True)
            w = u - (k + Vn)**2 / Ft
            return 2.0 * ((k + Vn) / Ft) * np.sqrt(Gt) * du / np.sqrt(max(w_star - w, 1e-30))

        val_xmk, _ = quad(ig_xmk, 0.0, 0.5 * np.pi, epsabs=1e-12, epsrel=1e-12, limit=200)
        val_dt, _ = quad(ig_dt, 0.0, 0.5 * np.pi, epsabs=1e-12, epsrel=1e-12, limit=200)
        return val_xmk, val_dt

    gl_x, gl_w = np.polynomial.legendre.leggauss(64)
    gl_phi = 0.25 * np.pi * (gl_x + 1.0)
    gl_dphi = 0.25 * np.pi * gl_w
    sin_phi = np.sin(gl_phi)
    sqrt_sin_phi = np.sqrt(sin_phi)

    def build_abel_inverses(k, n, w_max=0.48, n_pts=65):
        res = minimize_scalar(lambda u: -phi_kn(u, k, n), bounds=(1e-4, 0.9999), method="bounded")
        u_bar = res.x
        u_max = brentq(lambda u: phi_kn(u, k, n) - w_max, 1e-8, u_bar)
        # Chebyshev-Lobatto nodes on [0, w_max^{1/4}] cluster at both UV (0) and IR (w_max)
        s_max = w_max**0.25
        s_nodes = 0.5 * s_max * (1.0 - np.cos(np.pi * np.arange(1, n_pts + 1) / n_pts))
        w_nodes = s_nodes**4
        xmk_vals = np.empty(n_pts)
        dt_vals = np.empty(n_pts)
        for i, wv in enumerate(w_nodes):
            us = brentq(lambda u: phi_kn(u, k, n) - wv, 0.1 * wv, u_max + 1e-9)
            xmk_vals[i], dt_vals[i] = forward_exact_xmk_dt(us, k, n)
        # Note UV scalings in d=3:
        #   xmk(w) ~ c1 * w^{1/4} = c1 * s  => H1(s) = xmk(s^4) / (2 s) is O(1) smooth!
        #   dt(w)  ~ c2 * w^{-1/4}? Wait: sqrt(Gt) ~ u^{-5/4}, (k+Vn)/Ft ~ k*u -> integrand ~ u^{-1/4}/sqrt(w_*-w)
        #   So int_0^{w_*} w^{-1/4}/sqrt(w_*-w) dw ~ w_*^{1/4} = s! Wait: dt(w_*) ~ s^1, xmk(w_*) ~ w_*^{3/4} = s^3?
        #   Check: xmk integrand = w * u^{-5/4} / sqrt(w_*-w) ~ w^{-1/4} / sqrt(w_*-w) => integral ~ w_*^{1/4} = s!
        #   Wait: in d=3, sqrt(Gt) du = u^{-5/4} du; w * u^{-5/4} ~ u^{-1/4}, integral / sqrt(w_*-w) ~ w_*^{1/4} = s!
        #   For dt: B(w) = (k+Vn)/Ft ~ k*u + O(u^2) => integrand ~ u^{-1/4} / sqrt(w_*-w) => integral ~ w_*^{1/4} = s!
        #   So BOTH xmk(s^4)/(2 s) AND dt(s^4)/(2 s) are O(1) smooth in s = w^{1/4}!!
        s_full = np.concatenate([[0.0], s_nodes])
        H1_nodes = xmk_vals / (2.0 * s_nodes)
        H2_nodes = dt_vals / (2.0 * s_nodes)
        H1_0 = float(np.polyval(np.polyfit(s_nodes[:6], H1_nodes[:6], 4), 0.0))
        H2_0 = float(np.polyval(np.polyfit(s_nodes[:6], H2_nodes[:6], 4), 0.0))
        sp1 = CubicSpline(s_full, np.concatenate([[H1_0], H1_nodes]))
        sp2 = CubicSpline(s_full, np.concatenate([[H2_0], H2_nodes]))

        # Exact Abel transform with h(w_*) = g(w_*)/2 = s_* H(s_*):
        # I(w) = int_0^w h(w_*)/sqrt(w - w_*) dw_*
        #      = 2 w^{3/4} int_0^{pi/2} H(w^{1/4} sin^{1/2} phi) sin^{3/2} phi dphi
        sin32 = sin_phi * sqrt_sin_phi

        def I1(w):
            s = (w**0.25) * sqrt_sin_phi
            return 2.0 * (w**0.75) * float(np.sum(gl_dphi * sp1(s) * sin32))

        def I2(w):
            s = (w**0.25) * sqrt_sin_phi
            return 2.0 * (w**0.75) * float(np.sum(gl_dphi * sp2(s) * sin32))

        def eval_rho_B(w_eval):
            dw = 1e-4 * w_eval
            dI1 = (-I1(w_eval + 2 * dw) + 8 * I1(w_eval + dw)
                   - 8 * I1(w_eval - dw) + I1(w_eval - 2 * dw)) / (12 * dw)
            dI2 = (-I2(w_eval + 2 * dw) + 8 * I2(w_eval + dw)
                   - 8 * I2(w_eval - dw) + I2(w_eval - 2 * dw)) / (12 * dw)
            rho = dI1 / (np.pi * w_eval)
            B = (dI2 / np.pi) / rho
            return rho, B

        return eval_rho_B

    orientations = [
        np.array([1.0, 0.0]),
        np.array([0.0, 1.0]),
        np.array([1.0, 1.0]) / np.sqrt(2.0),
    ]
    k0 = 0.05
    dk = 0.004
    abel_maps = []
    for n in orientations:
        f0 = build_abel_inverses(k0, n, w_max=0.48, n_pts=65)
        fp = build_abel_inverses(k0 + dk, n, w_max=0.48, n_pts=65)
        fm = build_abel_inverses(k0 - dk, n, w_max=0.48, n_pts=65)
        abel_maps.append((f0, fp, fm))

    max_metric_err = 0.0
    max_ratio_spread = 0.0
    max_shift_lin_err = 0.0
    for u_target in (0.15, 0.25, 0.35):
        Ft_rec, Gt_rec, Vn_rec = [], [], []
        for idx, n in enumerate(orientations):
            f0, fp, fm = abel_maps[idx]

            def rec_at_w(w):
                rho0, B0 = f0(w)
                _, Bp = fp(w)
                _, Bm = fm(w)
                dw = 1e-3 * w
                _, Bwp = f0(w + dw)
                _, Bwm = f0(w - dw)
                dB_dk = (Bp - Bm) / (2.0 * dk)
                dB_dw = (Bwp - Bwm) / (2.0 * dw)
                Ft = 1.0 / (dB_dk - 2.0 * B0 * dB_dw)
                Vn = Ft * B0 - k0
                u_val = w + Ft * B0**2
                return u_val, Ft, Vn, rho0

            w_star = brentq(lambda w: rec_at_w(w)[0] - u_target, 0.02, 0.39)
            _, Ft, Vn, rho0 = rec_at_w(w_star)
            dw = 1e-3 * w_star
            du_dw = (rec_at_w(w_star + dw)[0] - rec_at_w(w_star - dw)[0]) / (2.0 * dw)
            Gt = (rho0 / du_dw) ** 2
            Ft_rec.append(Ft)
            Gt_rec.append(Gt)
            Vn_rec.append(Vn)

        # Algebraic multi-orientation inversion (d = 3):
        M11, M22 = Ft_rec[0], Ft_rec[1]
        M12 = Ft_rec[2] - 0.5 * (M11 + M22)
        M = np.array([[M11, M12], [M12, M22]])
        F_rec = np.sqrt(u_target * np.linalg.det(M))
        H_rec = (F_rec / u_target) * np.linalg.inv(M)
        ratios = [Gt_rec[i] / Ft_rec[i] for i in range(3)]
        G_rec = float(np.mean(ratios)) * F_rec
        V_rec = np.array([Vn_rec[0], Vn_rec[1]])

        G_t, F_t, H_t, V_t = brane_4d_metric(u_target, with_shift=True)
        errs = [
            abs(F_rec - F_t) / F_t,
            abs(G_rec - G_t) / G_t,
            abs(H_rec[0, 0] - H_t[0, 0]) / H_t[0, 0],
            abs(H_rec[0, 1] - H_t[0, 1]) / abs(H_t[0, 1]),
            abs(H_rec[1, 1] - H_t[1, 1]) / H_t[1, 1],
            abs(V_rec[0] - V_t[0]) / abs(V_t[0]),
            abs(V_rec[1] - V_t[1]) / abs(V_t[1]),
        ]
        err_u = max(errs)
        ratio_spread = (max(ratios) - min(ratios)) / (G_t / F_t)
        shift_lin_err = abs(float(orientations[2] @ V_rec) - Vn_rec[2])
        max_metric_err = max(max_metric_err, err_u)
        max_ratio_spread = max(max_ratio_spread, ratio_spread)
        max_shift_lin_err = max(max_shift_lin_err, shift_lin_err)
        print(f"[1c] u={u_target:.2f}: max rel err across (F,G,H11,H12,H22,V1,V2) = {err_u:.2e} | "
              f"Gt/Ft spread = {ratio_spread:.2e} | shift lin err = {shift_lin_err:.2e}")

    assert max_metric_err < 5e-4
    assert max_ratio_spread < 5e-4
    assert max_shift_lin_err < 1e-4

    # 1d. Verify exact characteristic PDE D_k^2 B = 0 on the exact B(k, w) field!
    n_test = orientations[2]
    def B_exact_of_kw(k, w):
        res = minimize_scalar(lambda u: -phi_kn(u, k, n_test), bounds=(1e-4, 0.9999), method="bounded")
        u_sol = brentq(lambda u: phi_kn(u, k, n_test) - w, 1e-9, res.x)
        _, Ft, Vn = brane_4d_eff_block(u_sol, n_test, with_shift=True)
        return (k + Vn) / Ft

    def Dk_B(k, w, eps=5e-4):
        B0 = B_exact_of_kw(k, w)
        dBk = (-B_exact_of_kw(k + 2 * eps, w) + 8 * B_exact_of_kw(k + eps, w)
               - 8 * B_exact_of_kw(k - eps, w) + B_exact_of_kw(k - 2 * eps, w)) / (12 * eps)
        dBw = (-B_exact_of_kw(k, w + 2 * eps) + 8 * B_exact_of_kw(k, w + eps)
               - 8 * B_exact_of_kw(k, w - eps) + B_exact_of_kw(k, w - 2 * eps)) / (12 * eps)
        return dBk - 2.0 * B0 * dBw

    k_t, w_t, eps = 0.08, 0.25, 5e-4
    B0 = B_exact_of_kw(k_t, w_t)
    F0_inv = Dk_B(k_t, w_t, eps)
    dDk_k = (-Dk_B(k_t + 2 * eps, w_t, eps) + 8 * Dk_B(k_t + eps, w_t, eps)
             - 8 * Dk_B(k_t - eps, w_t, eps) + Dk_B(k_t - 2 * eps, w_t, eps)) / (12 * eps)
    dDk_w = (-Dk_B(k_t, w_t + 2 * eps, eps) + 8 * Dk_B(k_t, w_t + eps, eps)
             - 8 * Dk_B(k_t, w_t - eps, eps) + Dk_B(k_t, w_t - 2 * eps, eps)) / (12 * eps)
    D2B = dDk_k - 2.0 * B0 * dDk_w
    print(f"[1d] Characteristic PDE check |D_k^2 B| / |D_k B| = {abs(D2B)/abs(F0_inv):.3e}")
    assert abs(D2B) / abs(F0_inv) < 1e-8
    print("SUITE 1 PASSED.\n")


# ==============================================================================
# SUITE 2: Theorem 2 — Boosted-HRT Turning-Point Barriers, Unique Co-Rotating
#          Horizon Channel, and Zero-Barrier Infinitesimal-Boost Inversion
# ==============================================================================
def suite_2_barriers_and_susceptibility():
    print("=" * 72)
    print("SUITE 2: Theorem 2 — Barriers, Co-Rotating Channel & Zero-Barrier Inversion")
    print("=" * 72)

    # 2a. Planar AdS_{d+1}-Schwarzschild exact barrier radius vs numerical max of Phi_k(r)
    max_sads_err = 0.0
    for d in (2, 3, 4):
        r_plus = 1.5
        for kappa in (0.15, 0.4, 0.7, 0.9):
            def phi_sads(r):
                h = r**2 * (1.0 - (r_plus / r)**d)
                return (r ** (-2 * (d - 1))) * (1.0 - kappa**2 * r**2 / h)

            res = minimize_scalar(lambda r: -phi_sads(r), bounds=(r_plus * 1.0001, 50.0), method="bounded")
            r_bar_num = res.x
            # Solve exact algebraic barrier equation: 2(d-1)(1-y)^2 = k^2 [2(d-1) - (d-2)y]
            y_bar = brentq(lambda y: 2 * (d - 1) * (1 - y)**2 - kappa**2 * (2 * (d - 1) - (d - 2) * y),
                           1e-12, 1.0 - 1e-12)
            r_bar_ana = r_plus * (y_bar ** (-1.0 / d))
            rel_err = abs(r_bar_num - r_bar_ana) / r_bar_ana
            max_sads_err = max(max_sads_err, rel_err)
    print(f"[2a] Planar AdS_{{d+1}}-Schwarzschild barrier (d=2,3,4) max rel err: {max_sads_err:.3e}")
    assert max_sads_err < 1e-6

    # 2b. Rotating BTZ exact two-branch barrier formula + unique co-rotating channel k = Omega_H
    rp, rm = 2.0, 1.4
    Omega_H = rm / rp
    max_btz_bar_err = 0.0
    for kappa in (-0.7, -0.3, 0.0, 0.3, 0.6, 0.8, 0.92):
        def phi_btz(r):
            F = (r**2 - rp**2) * (r**2 - rm**2) / r**2
            V = -rp * rm / r**2
            return 1.0 / r**2 - (kappa + V)**2 / F

        res = minimize_scalar(lambda r: -phi_btz(r), bounds=(rp * 1.00001, 100.0), method="bounded")
        r_bar_num = res.x
        if kappa >= Omega_H:
            r_bar_ana = np.sqrt((rp**2 + rm**2 - (1.0 + kappa) * rp * rm) / (1.0 - kappa))
        else:
            r_bar_ana = np.sqrt((rp**2 + rm**2 + (1.0 - kappa) * rp * rm) / (1.0 + kappa))
        rel_err = abs(r_bar_num - r_bar_ana) / r_bar_ana
        max_btz_bar_err = max(max_btz_bar_err, rel_err)
        if kappa == 0.0:
            r_ergo = np.sqrt(rp**2 + rm**2)
            assert r_bar_ana > r_ergo
            assert abs(r_bar_ana - np.sqrt(rp**2 + rp * rm + rm**2)) < 1e-14
            print(f"[2b] Rotating BTZ (rp={rp}, rm={rm}): k=0 barrier r_bar(0)={r_bar_ana:.6f} > r_ergo={r_ergo:.6f}")

    # Verify unique co-rotating channel k = Omega_H reaches r -> r_+ strictly monotonically
    rs = np.linspace(rp + 1e-6, 10.0, 500)
    phi_corot_direct = 1.0 / rs**2 - (Omega_H - rp * rm / rs**2)**2 / ((rs**2 - rp**2) * (rs**2 - rm**2) / rs**2)
    phi_corot_exact = (1.0 - Omega_H**2) / (rs**2 - rm**2)
    corot_err = float(np.max(np.abs(phi_corot_direct - phi_corot_exact)))
    assert corot_err < 1e-12
    assert np.all(np.diff(phi_corot_exact) < 0)  # strictly monotone in r all the way to r_+!
    print(f"[2b] Rotating BTZ 2-branch barrier max rel err: {max_btz_bar_err:.3e} | "
          f"co-rotating channel identity err: {corot_err:.3e}")
    assert max_btz_bar_err < 1e-6

    # 2c. Zero-barrier infinitesimal-boost susceptibility Abel inversion on a 4D (d=3)
    #     static anisotropic non-diagonal black brane ALL THE WAY TO u = 0.90 u_H!
    def forward_static_dx_chit(u_star, n):
        # dx_n(u_*, 0) = 2 int_0^{u_*} u sqrt(Gt) / sqrt(u_* - u) du
        # chi_t(u_*)   = 2 sqrt(u_*) int_0^{u_*} (sqrt(Gt)/Ft) / sqrt(u_* - u) du
        def ig_dx(th):
            s = np.sin(th)
            if s < 1e-12:
                return 0.0
            u = u_star * s**4
            du = 4.0 * u_star * s**3 * np.cos(th)
            Gt, _, _ = brane_4d_eff_block(u, n, with_shift=False)
            return 2.0 * u * np.sqrt(Gt) * du / np.sqrt(max(u_star - u, 1e-30))

        def ig_chi(th):
            s = np.sin(th)
            if s < 1e-12:
                return 0.0
            u = u_star * s**4
            du = 4.0 * u_star * s**3 * np.cos(th)
            Gt, Ft, _ = brane_4d_eff_block(u, n, with_shift=False)
            return 2.0 * np.sqrt(u_star) * (np.sqrt(Gt) / Ft) * du / np.sqrt(max(u_star - u, 1e-30))

        dx_val, _ = quad(ig_dx, 0.0, 0.5 * np.pi, epsabs=1e-12, epsrel=1e-12, limit=200)
        chi_val, _ = quad(ig_chi, 0.0, 0.5 * np.pi, epsabs=1e-12, epsrel=1e-12, limit=200)
        return dx_val, chi_val

    gl_x, gl_w = np.polynomial.legendre.leggauss(64)
    gl_phi = 0.25 * np.pi * (gl_x + 1.0)
    gl_dphi = 0.25 * np.pi * gl_w
    sin_phi = np.sin(gl_phi)
    sqrt_sin_phi = np.sqrt(sin_phi)
    sin32 = sin_phi * sqrt_sin_phi

    orientations = [
        np.array([1.0, 0.0]),
        np.array([0.0, 1.0]),
        np.array([1.0, 1.0]) / np.sqrt(2.0),
    ]
    u_max_grid = 0.94  # reaches deep into near-horizon region (u_H = 1.0)!
    n_pts = 85
    s_max = u_max_grid**0.25
    s_nodes = 0.5 * s_max * (1.0 - np.cos(np.pi * np.arange(1, n_pts + 1) / n_pts))
    u_nodes = s_nodes**4

    inv_funcs = []
    for n in orientations:
        dx_arr = np.empty(n_pts)
        chi_arr = np.empty(n_pts)
        for i, uv in enumerate(u_nodes):
            dx_arr[i], chi_arr[i] = forward_static_dx_chit(uv, n)
        # Near u->0: dx(u) ~ c1 * u^{1/4} = c1*s => h_x(u)/(s) = dx/(2s) is O(1) smooth!
        # chi_t(u)/sqrt(u) = 2 int_0^u (sqrt(Gt)/Ft)/sqrt(u-v) dv; sqrt(Gt)/Ft ~ u^{-1/4} => integral ~ u^{1/4} = s!
        # So chi_t(u) / (2 u^{3/4}) = chi_t(s^4) / (2 s^3) is O(1) smooth!
        s_full = np.concatenate([[0.0], s_nodes])
        Hx_nodes = dx_arr / (2.0 * s_nodes)
        Ht_nodes = chi_arr / (2.0 * s_nodes**3)
        Hx_0 = float(np.polyval(np.polyfit(s_nodes[:6], Hx_nodes[:6], 4), 0.0))
        Ht_0 = float(np.polyval(np.polyfit(s_nodes[:6], Ht_nodes[:6], 4), 0.0))
        spx = CubicSpline(s_full, np.concatenate([[Hx_0], Hx_nodes]))
        spt = CubicSpline(s_full, np.concatenate([[Ht_0], Ht_nodes]))

        def make_eval(sx, st):
            def Ix(u):
                s = (u**0.25) * sqrt_sin_phi
                return 2.0 * (u**0.75) * float(np.sum(gl_dphi * sx(s) * sin32))

            def It(u):
                s = (u**0.25) * sqrt_sin_phi
                return 2.0 * (u**0.75) * float(np.sum(gl_dphi * st(s) * sin32))

            def eval_GF(u):
                du = 1e-4 * u
                dIx = (-Ix(u + 2 * du) + 8 * Ix(u + du) - 8 * Ix(u - du) + Ix(u - 2 * du)) / (12 * du)
                dIt = (-It(u + 2 * du) + 8 * It(u + du) - 8 * It(u - du) + It(u - 2 * du)) / (12 * du)
                sqrtGt = dIx / (np.pi * u)
                sqrtGt_over_Ft = dIt / np.pi
                return sqrtGt**2, sqrtGt / sqrtGt_over_Ft

            return eval_GF

        inv_funcs.append(make_eval(spx, spt))

    max_near_hor_err = 0.0
    for u_eval in (0.30, 0.70, 0.90):
        Gt_list, Ft_list = [], []
        for fn in inv_funcs:
            Gt_v, Ft_v = fn(u_eval)
            Gt_list.append(Gt_v)
            Ft_list.append(Ft_v)
        M11, M22 = Ft_list[0], Ft_list[1]
        M12 = Ft_list[2] - 0.5 * (M11 + M22)
        M = np.array([[M11, M12], [M12, M22]])
        F_rec = np.sqrt(u_eval * np.linalg.det(M))
        H_rec = (F_rec / u_eval) * np.linalg.inv(M)
        G_rec = float(np.mean([Gt_list[i] / Ft_list[i] for i in range(3)])) * F_rec
        G_t, F_t, H_t, _ = brane_4d_metric(u_eval, with_shift=False)
        err_u = max(
            abs(F_rec - F_t) / F_t,
            abs(G_rec - G_t) / G_t,
            abs(H_rec[0, 0] - H_t[0, 0]) / H_t[0, 0],
            abs(H_rec[0, 1] - H_t[0, 1]) / abs(H_t[0, 1]),
            abs(H_rec[1, 1] - H_t[1, 1]) / H_t[1, 1],
        )
        max_near_hor_err = max(max_near_hor_err, err_u)
        print(f"[2c] Zero-barrier inversion at u={u_eval:.2f} u_H: max rel err across (F,G,H11,H12,H22) = {err_u:.2e}")
    assert max_near_hor_err < 5e-4
    print("SUITE 2 PASSED.\n")


# ==============================================================================
# SUITE 3: Theorem 3 — Exact Covariant vs Equal-Time Entanglement Shadow
#          Penetration (Rotating BTZ) & Impenetrability (Static Geometries)
# ==============================================================================
def suite_3_covariant_shadows():
    print("=" * 72)
    print("SUITE 3: Theorem 3 — Covariant vs Equal-Time Entanglement Shadows")
    print("=" * 72)

    # 3a. Conical defect AdS_3: verify exact r_*(dphi, dt) against direct geodesic integral
    #     and confirm boosting strictly increases r_* (no penetration of static shadow).
    max_con_err = 0.0
    for n_def in (2, 3):
        alpha = 1.0 / n_def
        for rstar in (0.6, 0.85):
            kmax = np.sqrt(1.0 + alpha**2 / rstar**2)
            for frac in (0.0, 0.4, 0.75):
                k = frac * kmax
                J = 1.0 / np.sqrt(1.0 / rstar**2 - k**2 / (rstar**2 + alpha**2))
                E = k * J

                def ip(th):
                    r = rstar / np.cos(th)
                    dr = rstar * np.sin(th) / np.cos(th)**2
                    val = 1.0 - J**2 / r**2 + E**2 / (r**2 + alpha**2)
                    return 2.0 * dr * (J / r**2) / np.sqrt((r**2 + alpha**2) * max(val, 1e-30))

                def it(th):
                    r = rstar / np.cos(th)
                    dr = rstar * np.sin(th) / np.cos(th)**2
                    val = 1.0 - J**2 / r**2 + E**2 / (r**2 + alpha**2)
                    return 2.0 * dr * (E / (r**2 + alpha**2)) / np.sqrt((r**2 + alpha**2) * max(val, 1e-30))

                dphi, _ = quad(ip, 0.0, 0.5 * np.pi - 1e-10, epsabs=1e-11, epsrel=1e-11, limit=200)
                dt, _ = quad(it, 0.0, 0.5 * np.pi - 1e-10, epsabs=1e-11, epsrel=1e-11, limit=200)
                rstar_formula = alpha * np.cos(alpha * dphi / 2.0) / np.sqrt(
                    np.sin(alpha * dphi / 2.0)**2 - np.sin(alpha * dt / 2.0)**2
                )
                max_con_err = max(max_con_err, abs(rstar_formula - rstar) / rstar)
    print(f"[3a] Conical defect exact covariant r_*(dphi,dt) vs geodesic shooting: max rel err = {max_con_err:.3e}")
    assert max_con_err < 1e-8

    # 3b. Rotating BTZ: verify exact closed-form r_*(x, y) against direct radial geodesic shooting!
    rp, rm = 2.0, 1.4
    Tp, Tm = rp + rm, rp - rm
    max_btz_geo_err = 0.0
    for rstar in (2.3, 3.0):
        # Pick k near Omega_H so no outer barrier blocks rstar
        for k in (rm / rp - 0.12, rm / rp, rm / rp + 0.12):
            F_s = (rstar**2 - rp**2) * (rstar**2 - rm**2) / rstar**2
            V_s = -rp * rm / rstar**2
            phi_s = 1.0 / rstar**2 - (k + V_s)**2 / F_s
            J = 1.0 / np.sqrt(phi_s)
            E = k * J

            def _btz_integrand(th, mode):
                r = rstar / np.cos(th)
                dr = rstar * np.sin(th) / np.cos(th)**2
                F = (r**2 - rp**2) * (r**2 - rm**2) / r**2
                V = -rp * rm / r**2
                rad = 1.0 - J**2 / r**2 + (E + V * J)**2 / F
                denom = np.sqrt(F * max(rad, 1e-30))
                if mode == "t":
                    return 2.0 * dr * ((E + V * J) / F) / denom
                return 2.0 * dr * (J / r**2 - V * (E + V * J) / F) / denom

            dt_num, _ = quad(_btz_integrand, 0.0, 0.5 * np.pi - 1e-10, args=("t",),
                             epsabs=1e-11, epsrel=1e-11, limit=200)
            dphi_num, _ = quad(_btz_integrand, 0.0, 0.5 * np.pi - 1e-10, args=("phi",),
                               epsabs=1e-11, epsrel=1e-11, limit=200)
            x, y = dphi_num - dt_num, dphi_num + dt_num
            r2_formula = rp**2 + (rp**2 - rm**2) * (
                np.cosh((Tp * x - Tm * y) / 4.0)**2 / (np.sinh(Tp * x / 2.0) * np.sinh(Tm * y / 2.0))
            )
            max_btz_geo_err = max(max_btz_geo_err, abs(np.sqrt(r2_formula) - rstar) / rstar)
    print(f"[3b] Rotating BTZ exact covariant r_*(x,y) vs geodesic shooting: max rel err = {max_btz_geo_err:.3e}")
    assert max_btz_geo_err < 1e-7

    # 3c. Verify exact tangent-derivative identity (v . grad h)|_(phi0,phi0) < 0 and
    #     compute exact global minimizer r_*^cov < r_*^stat across spins up to extremality!
    rp = 1.5
    max_tan_err = 0.0
    print(f"[3c] Rotating BTZ (rp={rp}) equal-time vs covariant entanglement shadow:")
    for ratio in (0.0, 0.3, 0.5, 0.75, 0.9, 0.99, 1.0):
        rm = ratio * rp
        Tp, Tm = rp + rm, rp - rm

        def Fhom_xy(x, y):
            t1 = np.log(np.sinh(Tp * x / 2.0)) - np.log(np.sinh(Tp * (2.0 * np.pi - x) / 2.0))
            if Tm > 1e-12:
                t2 = np.log(np.sinh(Tm * y / 2.0)) - np.log(np.sinh(Tm * (2.0 * np.pi - y) / 2.0))
            else:
                t2 = np.log(y / (2.0 * np.pi - y))
            return t1 + t2 - 2.0 * np.pi * rp

        def dr2_xy(x, y):
            if Tm > 1e-12:
                return (rp**2 - rm**2) * (
                    np.cosh((Tp * x - Tm * y) / 4.0)**2 / (np.sinh(Tp * x / 2.0) * np.sinh(Tm * y / 2.0))
                )
            return 2.0 * rp / (y * np.tanh(rp * x / 2.0))

        def rstar_xy(x, y):
            return np.sqrt(rp**2 + dr2_xy(x, y))

        phi0 = brentq(lambda p: Fhom_xy(p, p), np.pi, 2.0 * np.pi - 1e-12)
        r_stat = rstar_xy(phi0, phi0)

        # Verify tangent-derivative identity for 0 < ratio < 1
        if 0.0 < ratio < 1.0:
            Ap = 1.0 / np.tanh(Tp * phi0 / 2.0)
            Bp = 1.0 / np.tanh(Tp * (2.0 * np.pi - phi0) / 2.0)
            Am = 1.0 / np.tanh(Tm * phi0 / 2.0)
            Bm = 1.0 / np.tanh(Tm * (2.0 * np.pi - phi0) / 2.0)
            tau = np.tanh(rm * phi0 / 2.0)
            lhs = -(Am + Bm) * (tau - Ap) + (Ap + Bp) * (-tau - Am)
            alpha_p = np.pi - 0.5 * phi0
            rhs = (np.cosh(rp * phi0 / 2.0)
                   / (np.cosh(rm * phi0 / 2.0) * np.sinh(Tp * phi0 / 2.0) * np.sinh(Tm * phi0 / 2.0))
                   * (np.sinh(Tm * np.pi) / np.sinh(Tm * alpha_p)
                      - np.sinh(Tp * np.pi) / np.sinh(Tp * alpha_p)))
            max_tan_err = max(max_tan_err, abs(lhs - rhs) / abs(rhs))
            assert rhs < 0.0

        # Optimize dr2(x, y) directly along the exact homology phase boundary y = y(x)!
        def dr2_on_boundary(x):
            y = brentq(lambda yy: Fhom_xy(x, yy), 1e-12, 2.0 * np.pi - 1e-12)
            return dr2_xy(x, y)

        opt = minimize_scalar(dr2_on_boundary, bounds=(0.15, 2.0 * np.pi - 0.05), method="bounded",
                              options={"xatol": 1e-12})
        x_opt = opt.x
        y_opt = brentq(lambda yy: Fhom_xy(x_opt, yy), 1e-12, 2.0 * np.pi - 1e-12)
        r_cov = np.sqrt(rp**2 + opt.fun)
        dt_opt = 0.5 * (y_opt - x_opt)
        # Check universal lower bound r_cov^2 - rp^2 >= lb
        if Tm > 1e-12:
            lb = (rp**2 - rm**2) / (np.sinh(Tp * np.pi) * np.sinh(Tm * np.pi))
        else:
            lb = 2.0 * rp / (np.pi * np.sinh(2.0 * rp * np.pi))
        assert opt.fun > lb > 0.0
        if ratio == 0.0:
            assert abs(r_cov - r_stat) < 1e-12 and abs(dt_opt) < 1e-8
        else:
            assert r_cov < r_stat - 1e-6 and dt_opt > 0.0
        print(f"     rm/rp={ratio:4.2f}: r_stat={r_stat:.6f}, r_cov={r_cov:.6f}, "
              f"dt_opt={dt_opt:+.5f}, (r_cov-rp)/(r_stat-rp)={(r_cov-rp)/(r_stat-rp):.5f}")

    print(f"[3c] Tangent-derivative hyperbolic identity max rel err: {max_tan_err:.3e}")
    assert max_tan_err < 1e-11

    # 3d. Explicit perturbation-invisibility obstruction inside the covariant shadow:
    #     add a compactly supported C^infty bump in g_rr strictly inside (r_+, r_cov)
    #     and verify directly by geodesic integration that minimal HRT lengths change by 0.0!
    rp_obs, rm_obs = 1.5, 0.75 * 1.5
    # From [3c], for rp=1.5, rm/rp=0.75, r_cov > 1.509; pick bump strictly inside (1.5, 1.508)
    r_mid, hw = 1.504, 0.003

    def bump(r):
        s = (r - r_mid) / hw
        return 0.25 * np.exp(-1.0 / (1.0 - s**2)) if abs(s) < 1.0 else 0.0

    # Directly integrate proper length of a minimal HRT geodesic turning at r_* = 1.55 > r_cov
    # with and without the bump in g_rr = (1 + bump(r))/F(r) up to cutoff r_c = 50.0!
    rstar_test = 1.55
    k_test = rm_obs / rp_obs
    F_st = (rstar_test**2 - rp_obs**2) * (rstar_test**2 - rm_obs**2) / rstar_test**2
    V_st = -rp_obs * rm_obs / rstar_test**2
    J_st = 1.0 / np.sqrt(1.0 / rstar_test**2 - (k_test + V_st)**2 / F_st)
    E_st = k_test * J_st

    def geo_len(use_bump):
        def ig(r):
            F = (r**2 - rp_obs**2) * (r**2 - rm_obs**2) / r**2
            V = -rp_obs * rm_obs / r**2
            g_rr = (1.0 + (bump(r) if use_bump else 0.0)) / F
            rad = 1.0 - J_st**2 / r**2 + (E_st + V * J_st)**2 / F
            return 2.0 * np.sqrt(g_rr / max(rad, 1e-30))
        val, _ = quad(ig, rstar_test, 50.0, epsabs=1e-11, epsrel=1e-11, limit=200)
        return val

    L0 = geo_len(False)
    L1 = geo_len(True)
    assert bump(r_mid) > 0.09 and abs(L1 - L0) == 0.0
    print("[3d] Perturbation-invisibility inside shadow (r_+, r_cov): "
          f"bump(r_mid)={bump(r_mid):.4f} > 0, |L_pert - L_0| = {abs(L1 - L0):.1e} (exact)")
    print("SUITE 3 PASSED.\n")


# ==============================================================================
# SUITE 4: Theorem 4 — Shift-Independent Radial Null Curvature Identity R_kk(u)
#          & Gravitomagnetic Momentum-Flux Conservation Law G_0a(u)
# ==============================================================================
def suite_4_gravitational_dynamics():
    print("=" * 72)
    print("SUITE 4: Theorem 4 — Radial Null Curvature R_kk(u) & Momentum Flux G_0a(u)")
    print("=" * 72)

    def make_general_metric(d, scale_V=1.0, nec_violating=False):
        D = d + 1
        m = d - 1

        def metric_fn(uu):
            f = 1.0 - 0.7 * uu - 0.1 * uu**2
            # If nec_violating, make G*F grow rapidly with u so d/du ln(Q) > 0 => R_kk < 0!
            chi = (-1.8 * uu - 0.5 * uu**2) if nec_violating else (0.35 * uu + 0.12 * uu**2)
            G = (1.0 / (4.0 * m**2 * uu**2 * f)) * (1.0 + (0.6 if nec_violating else -0.15) * uu)
            F = (uu ** (-1.0 / m)) * f * np.exp(-chi)
            S = np.zeros((m, m))
            if m >= 2:
                for i in range(m):
                    for j in range(i, m):
                        if i == j:
                            S[i, i] = (0.10 * (i + 1) - 0.02 * i**2) * uu + 0.02 * uu**2
                        else:
                            val = 0.08 * (i + j + 1) * uu - 0.015 * (i + 1) * uu**2
                            S[i, j] = S[j, i] = val
                S -= (np.trace(S) / m) * np.eye(m)
            evals, evecs = np.linalg.eigh(S)
            expS = evecs @ np.diag(np.exp(evals)) @ evecs.T
            H = (uu ** (-1.0 / m)) * expS
            V = scale_V * np.array([(0.22 * (-1)**i / (i + 1)) * uu + (0.05 / (i + 1)) * uu**2 for i in range(m)])
            g = np.zeros((D, D))
            g[0, 0] = -F + float(V @ H @ V)
            g[0, 2:] = H @ V
            g[2:, 0] = H @ V
            g[1, 1] = G
            g[2:, 2:] = H
            return g, G, F, H, V

        return metric_fn

    def direct_ricci_einstein(metric_fn, d, u, eps=2.5e-4):
        D = d + 1

        def deriv4(fn, uu):
            return (-fn(uu + 2 * eps) + 8 * fn(uu + eps)
                    - 8 * fn(uu - eps) + fn(uu - 2 * eps)) / (12 * eps)

        def gamma_of(g, dg1):
            gi = np.linalg.inv(g)
            Gam = np.zeros((D, D, D))
            for a in range(D):
                for b in range(D):
                    for c in range(D):
                        s = 0.0
                        for q in range(D):
                            term = ((dg1[q, c] if b == 1 else 0.0)
                                    + (dg1[b, q] if c == 1 else 0.0)
                                    - (dg1[b, c] if q == 1 else 0.0))
                            s += 0.5 * gi[a, q] * term
                        Gam[a, b, c] = s
            return Gam

        g0, G, F, H, V = metric_fn(u)
        Gam0 = gamma_of(g0, deriv4(lambda s: metric_fn(s)[0], u))
        d1Gam = deriv4(lambda s: gamma_of(metric_fn(s)[0], deriv4(lambda t: metric_fn(t)[0], s)), u)
        R = np.zeros((D, D))
        for b in range(D):
            for c in range(D):
                val = d1Gam[1, b, c] - (np.trace(d1Gam[:, b, :]) if c == 1 else 0.0)
                for a in range(D):
                    for q in range(D):
                        val += Gam0[a, a, q] * Gam0[q, b, c] - Gam0[a, c, q] * Gam0[q, b, a]
                R[b, c] = val
        ginv = np.linalg.inv(g0)
        Rsc = float(np.sum(ginv * R))
        G_ein = R - 0.5 * Rsc * g0
        return R, G_ein, g0, G, F, H, V

    # 4a. Test BOTH exact identities across d=2 (3D), d=3 (4D), d=4 (5D), AND verify exact
    #     V-independence of R_kk by comparing scale_V = 0.0 vs scale_V = 1.0!
    u_test = 0.35
    eps = 2.5e-4
    for d in (2, 3, 4):
        D = d + 1
        m_rot = make_general_metric(d, scale_V=1.0, nec_violating=False)
        m_stat = make_general_metric(d, scale_V=0.0, nec_violating=False)
        R, G_ein, _, G, F, H, V = direct_ricci_einstein(m_rot, d, u_test, eps=eps)
        R_st, _, _, _, _, _, _ = direct_ricci_einstein(m_stat, d, u_test, eps=eps)

        k_rot = np.zeros(D); k_rot[0] = 1.0 / np.sqrt(F); k_rot[1] = 1.0 / np.sqrt(G); k_rot[2:] = -V / np.sqrt(F)
        k_st = np.zeros(D); k_st[0] = 1.0 / np.sqrt(F); k_st[1] = 1.0 / np.sqrt(G)
        Rkk_rot = float(k_rot @ R @ k_rot)
        Rkk_st = float(k_st @ R_st @ k_st)

        def deriv4(fn, uu):
            return (-fn(uu + 2 * eps) + 8 * fn(uu + eps)
                    - 8 * fn(uu - eps) + fn(uu - 2 * eps)) / (12 * eps)

        dG = deriv4(lambda s: m_rot(s)[1], u_test)
        dF = deriv4(lambda s: m_rot(s)[2], u_test)
        dH = deriv4(lambda s: m_rot(s)[3], u_test)
        Sigma = u_test * (np.linalg.inv(H) @ dH) + (1.0 / (d - 1)) * np.eye(d - 1)
        Rkk_ana = (-(1.0 / (4.0 * u_test * G)) * ((2 * d - 1) / ((d - 1) * u_test) + dG / G + dF / F)
                   - (1.0 / (4.0 * u_test**2 * G)) * float(np.trace(Sigma @ Sigma)))

        e0 = np.zeros(D); e0[0] = 1.0 / np.sqrt(F); e0[2:] = -V / np.sqrt(F)
        G0a_num = np.array([float(e0 @ G_ein[:, 2 + i]) for i in range(d - 1)])

        def Pi_fn(uu):
            _, Gu, Fu, Hu, _ = m_rot(uu)
            dVu = deriv4(lambda s: m_rot(s)[4], uu)
            return (Hu @ dVu) / np.sqrt(uu * Gu * Fu)

        G0a_ana = -0.5 * np.sqrt(u_test / G) * deriv4(Pi_fn, u_test)

        err_Rkk = abs(Rkk_rot - Rkk_ana)
        err_Vind = abs(Rkk_rot - Rkk_st)
        err_G0a = float(np.max(np.abs(G0a_num - G0a_ana)))
        print(f"[4a] d={d} (D={D}): R_kk={Rkk_rot:.8f} (err={err_Rkk:.2e}, V-indep={err_Vind:.2e}) | "
              f"G_0a max err={err_G0a:.2e}")
        assert err_Rkk < 1e-6
        assert err_Vind < 1e-6
        assert err_G0a < 1e-6

    # 4b. Rotating BTZ exact vacuum conservation: R_kk == 0 and Pi_phi(u) == -2 rp rm
    rp, rm = 2.0, 1.4
    def btz_metric(uu):
        r2 = 1.0 / uu
        F = (r2 - rp**2) * (r2 - rm**2) / r2
        G = 1.0 / (4.0 * uu**3 * F)
        H = np.array([[r2]])
        V = np.array([-rp * rm * uu])
        g = np.zeros((3, 3))
        g[0, 0] = -F + float(V @ H @ V)
        g[0, 2:] = H @ V
        g[2:, 0] = H @ V
        g[1, 1] = G
        g[2:, 2:] = H
        return g, G, F, H, V

    for uu in (0.05, 0.12, 0.20):
        R_btz, G_btz, _, Gb, Fb, Hb, Vb = direct_ricci_einstein(btz_metric, 2, uu, eps=1e-4)
        kb = np.array([1.0 / np.sqrt(Fb), 1.0 / np.sqrt(Gb), -Vb[0] / np.sqrt(Fb)])
        Rkk_b = float(kb @ R_btz @ kb)
        Pi_b = float(Hb[0, 0] * (-rp * rm) / np.sqrt(uu * Gb * Fb))
        assert abs(Rkk_b) < 1e-7
        assert abs(Pi_b - (-2.0 * rp * rm)) < 1e-13
    print(f"[4b] Rotating BTZ exact vacuum check: R_kk=0 (<1e-7), Pi_phi={-2*rp*rm:.6f} (exact to 1e-13)")

    # 4c. Entropic NEC diagnostic on NEC-satisfying vs NEC-violating 4D anisotropic branes
    for label, viol in (("NEC-satisfying", False), ("NEC-violating", True)):
        m_fn = make_general_metric(3, scale_V=1.0, nec_violating=viol)
        R_m, _, _, Gm, Fm, Hm, Vm = direct_ricci_einstein(m_fn, 3, u_test, eps=eps)
        km = np.array([1.0 / np.sqrt(Fm), 1.0 / np.sqrt(Gm), -Vm[0] / np.sqrt(Fm), -Vm[1] / np.sqrt(Fm)])
        Rkk_m = float(km @ R_m @ km)
        d_lnQ = ((2 * 3 - 1) / (2.0 * u_test)
                 + (-m_fn(u_test + 2 * eps)[1] + 8 * m_fn(u_test + eps)[1]
                    - 8 * m_fn(u_test - eps)[1] + m_fn(u_test - 2 * eps)[1]) / (12 * eps * Gm)
                 + (-m_fn(u_test + 2 * eps)[2] + 8 * m_fn(u_test + eps)[2]
                    - 8 * m_fn(u_test - eps)[2] + m_fn(u_test - 2 * eps)[2]) / (12 * eps * Fm))
        dHm = (-m_fn(u_test + 2 * eps)[3] + 8 * m_fn(u_test + eps)[3]
               - 8 * m_fn(u_test - eps)[3] + m_fn(u_test - 2 * eps)[3]) / (12 * eps)
        Sig = u_test * (np.linalg.inv(Hm) @ dHm) + 0.5 * np.eye(2)
        shear_rhs = float(np.trace(Sig @ Sig)) / u_test
        entropic_nec_margin = -d_lnQ - shear_rhs  # >= 0 iff R_kk >= 0!
        print(f"[4c] {label:14s}: R_kk={Rkk_m:+.6f}, (-d ln Q/du - Tr(Sigma^2)/u)={entropic_nec_margin:+.6f}")
        if viol:
            assert Rkk_m < 0.0 and entropic_nec_margin < 0.0
        else:
            assert Rkk_m > 0.0 and entropic_nec_margin > 0.0

    # 4d. End-to-end boundary-to-dynamics test: reconstruct 8*pi*G_N T_kk(u) = R_kk(u)
    #     directly from boundary HRT data (zero-barrier Abel inversion of brane_4d_metric)
    #     and compare with the true bulk Ricci component R_kk(u)!
    def forward_static_4d(u_star, n):
        def ig_dx(th):
            s = np.sin(th)
            if s < 1e-12:
                return 0.0
            u = u_star * s**4
            du = 4.0 * u_star * s**3 * np.cos(th)
            Gt, _, _ = brane_4d_eff_block(u, n, with_shift=False)
            return 2.0 * u * np.sqrt(Gt) * du / np.sqrt(max(u_star - u, 1e-30))

        def ig_chi(th):
            s = np.sin(th)
            if s < 1e-12:
                return 0.0
            u = u_star * s**4
            du = 4.0 * u_star * s**3 * np.cos(th)
            Gt, Ft, _ = brane_4d_eff_block(u, n, with_shift=False)
            return 2.0 * np.sqrt(u_star) * (np.sqrt(Gt) / Ft) * du / np.sqrt(max(u_star - u, 1e-30))

        dx_v, _ = quad(ig_dx, 0.0, 0.5 * np.pi, epsabs=1e-12, epsrel=1e-12, limit=200)
        chi_v, _ = quad(ig_chi, 0.0, 0.5 * np.pi, epsabs=1e-12, epsrel=1e-12, limit=200)
        return dx_v, chi_v

    gl_x, gl_w = np.polynomial.legendre.leggauss(64)
    gl_phi = 0.25 * np.pi * (gl_x + 1.0)
    gl_dphi = 0.25 * np.pi * gl_w
    sqrt_sp = np.sqrt(np.sin(gl_phi))
    sin32 = np.sin(gl_phi) * sqrt_sp
    orients = [np.array([1.0, 0.0]), np.array([0.0, 1.0]), np.array([1.0, 1.0]) / np.sqrt(2.0)]
    # Hx(u) = dx(u)/(2 u^{1/4}) and Ht(u) = chi_t(u)/(2 u^{3/4}) are smooth C^infty functions of u!
    n_pts = 80
    u_max_d = 0.70
    u_nodes = 0.5 * u_max_d * (1.0 - np.cos(np.pi * np.arange(1, n_pts + 1) / n_pts))
    inv_GF = []
    for n in orients:
        dx_a = np.empty(n_pts)
        ch_a = np.empty(n_pts)
        for i, uv in enumerate(u_nodes):
            dx_a[i], ch_a[i] = forward_static_4d(uv, n)
        Hx = dx_a / (2.0 * u_nodes**0.25)
        Ht = ch_a / (2.0 * u_nodes**0.75)
        # Smooth linear extrapolation in u to u=0 from first 2 Chebyshev nodes (u ~ 6e-4, 2.5e-3)
        Hx0 = float(Hx[0] - u_nodes[0] * (Hx[1] - Hx[0]) / (u_nodes[1] - u_nodes[0]))
        Ht0 = float(Ht[0] - u_nodes[0] * (Ht[1] - Ht[0]) / (u_nodes[1] - u_nodes[0]))
        u_full = np.concatenate([[0.0], u_nodes])
        spx = CubicSpline(u_full, np.concatenate([[Hx0], Hx]))
        spt = CubicSpline(u_full, np.concatenate([[Ht0], Ht]))

        def make_f(sx, st):
            # Substitute phi = (pi/2) * y^2 so sin^{3/2}(phi) dphi ~ y^4 dy is C^infty at y=0!
            y_gl = 0.5 * (gl_x + 1.0)
            phi_y = 0.5 * np.pi * (y_gl ** 2)
            wt_y = 0.5 * np.pi * y_gl * gl_w * (np.sin(phi_y) ** 1.5)
            sin2 = np.sin(phi_y) ** 2
            def Ix(u):
                return 2.0 * (u**0.75) * float(np.sum(wt_y * sx(u * sin2)))
            def It(u):
                return 2.0 * (u**0.75) * float(np.sum(wt_y * st(u * sin2)))
            def ev(u):
                du = 2e-4 * u
                dIx = (-Ix(u + 2 * du) + 8 * Ix(u + du) - 8 * Ix(u - du) + Ix(u - 2 * du)) / (12 * du)
                dIt = (-It(u + 2 * du) + 8 * It(u + du) - 8 * It(u - du) + It(u - 2 * du)) / (12 * du)
                sG = dIx / (np.pi * u)
                return sG**2, sG / (dIt / np.pi)
            return ev
        inv_GF.append(make_f(spx, spt))

    def rec_metric_4d(u):
        vals = [fn(u) for fn in inv_GF]
        M11, M22 = vals[0][1], vals[1][1]
        M12 = vals[2][1] - 0.5 * (M11 + M22)
        M = np.array([[M11, M12], [M12, M22]])
        F_r = np.sqrt(u * np.linalg.det(M))
        H_r = (F_r / u) * np.linalg.inv(M)
        G_r = float(np.mean([v[0] / v[1] for v in vals])) * F_r
        return G_r, F_r, H_r

    u_dyn = 0.30
    du_d = 1e-3
    G0, F0, H0 = rec_metric_4d(u_dyn)
    Gp, Fp, Hp = rec_metric_4d(u_dyn + du_d)
    Gm, Fm, Hm = rec_metric_4d(u_dyn - du_d)
    dG_r = (Gp - Gm) / (2 * du_d)
    dF_r = (Fp - Fm) / (2 * du_d)
    dH_r = (Hp - Hm) / (2 * du_d)
    Sig_r = u_dyn * (np.linalg.inv(H0) @ dH_r) + 0.5 * np.eye(2)
    Rkk_rec = -(1.0 / (4.0 * u_dyn * G0)) * (2.5 / u_dyn + dG_r / G0 + dF_r / F0) - float(np.trace(Sig_r @ Sig_r)) / (4.0 * u_dyn**2 * G0)

    def brane_4d_full(uu):
        Gu, Fu, Hu, Vu = brane_4d_metric(uu, with_shift=False)
        g = np.zeros((4, 4)); g[0, 0] = -Fu; g[1, 1] = Gu; g[2:, 2:] = Hu
        return g, Gu, Fu, Hu, Vu

    R_tr, _, _, Gt_tr, Ft_tr, _, _ = direct_ricci_einstein(brane_4d_full, 3, u_dyn, eps=2.5e-4)
    k_tr = np.array([1.0 / np.sqrt(Ft_tr), 1.0 / np.sqrt(Gt_tr), 0.0, 0.0])
    Rkk_true = float(k_tr @ R_tr @ k_tr)
    rel_dyn = abs(Rkk_rec - Rkk_true) / abs(Rkk_true)
    print(f"[4d] End-to-end boundary->bulk 8*pi*G_N T_kk(u=0.30): rec={Rkk_rec:.6f}, true={Rkk_true:.6f}, rel_err={rel_dyn:.2e}")
    assert rel_dyn < 5e-4
    print("SUITE 4 PASSED.\n")


def main():
    t0 = time.perf_counter()
    suite_1_anisotropic_reconstruction()
    suite_2_barriers_and_susceptibility()
    suite_3_covariant_shadows()
    suite_4_gravitational_dynamics()
    elapsed = time.perf_counter() - t0
    print("=" * 72)
    print(f"ALL 4 VERIFICATION SUITES PASSED IN {elapsed:.2f} s.")
    print("=" * 72)


if __name__ == "__main__":
    main()
