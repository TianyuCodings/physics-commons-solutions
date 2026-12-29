#!/usr/bin/env python3
"""
Standalone verification script for PC-000011 (Revised):
  Exact Covariant Metric Reconstruction, Necessary & Sufficient Holographic
  Conditions, Reachability Barriers, Shadow Penetration, Full Null Energy
  Decomposition, and Equal-Time vs. Covariant Observable Separation in
  Stationary Anisotropic AdS_{d+1} Spacetimes.

Dependencies: Python 3 standard library, numpy, scipy only.
Run: python3 -W error verify.py
"""

import time
import numpy as np
from scipy.integrate import quad
from scipy.interpolate import CubicSpline, make_interp_spline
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
# SUITE 1: Theorem 1 — Exterior-Algebra Decoupling, 4D Multi-Orientation
#          Covariant HRT Reconstruction & Exact Necessary/Sufficient Conditions
# ==============================================================================
def suite_1_anisotropic_reconstruction():
    print("=" * 72)
    print("SUITE 1: Theorem 1 — Decoupling, 4D Reconstruction & Iff Conditions")
    print("=" * 72)

    # 1a. Independent verification of exact Schur-complement decoupling for
    #     arbitrary symmetric positive-definite H_ab, shift V^a, and strip
    #     normal n in d=3 (4D) and d=4 (5D).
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
            Q, _ = np.linalg.qr(np.column_stack([n, rng.normal(size=(m, m - 1))]))
            if float(Q[:, 0] @ n) < 0:
                Q[:, 0] *= -1.0
            E_perp = Q[:, 1:]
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
    sin32 = sin_phi * sqrt_sin_phi

    def build_abel_inverses(k, n, w_max=0.48, n_pts=65):
        res = minimize_scalar(lambda u: -phi_kn(u, k, n), bounds=(1e-4, 0.9999), method="bounded")
        u_bar = res.x
        u_max = brentq(lambda u: phi_kn(u, k, n) - w_max, 1e-8, u_bar)
        s_max = w_max**0.25
        s_nodes = 0.5 * s_max * (1.0 - np.cos(np.pi * np.arange(1, n_pts + 1) / n_pts))
        w_nodes = s_nodes**4
        xmk_vals = np.empty(n_pts)
        dt_vals = np.empty(n_pts)
        for i, wv in enumerate(w_nodes):
            us = brentq(lambda u: phi_kn(u, k, n) - wv, 0.1 * wv, u_max + 1e-9)
            xmk_vals[i], dt_vals[i] = forward_exact_xmk_dt(us, k, n)
        s_full = np.concatenate([[0.0], s_nodes])
        H1_nodes = xmk_vals / (2.0 * s_nodes)
        H2_nodes = dt_vals / (2.0 * s_nodes)
        H1_0 = float(np.polyval(np.polyfit(s_nodes[:6], H1_nodes[:6], 4), 0.0))
        H2_0 = float(np.polyval(np.polyfit(s_nodes[:6], H2_nodes[:6], 4), 0.0))
        sp1 = CubicSpline(s_full, np.concatenate([[H1_0], H1_nodes]))
        sp2 = CubicSpline(s_full, np.concatenate([[H2_0], H2_nodes]))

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

        M11, M22 = Ft_rec[0], Ft_rec[1]
        M12 = Ft_rec[2] - 0.5 * (M11 + M22)
        M = np.array([[M11, M12], [M12, M22]])
        eig_M = np.linalg.eigvalsh(M)
        assert eig_M[0] > 0.0  # Condition (C3): M(u) strictly positive definite
        F_rec = np.sqrt(u_target * np.linalg.det(M))
        H_rec = (F_rec / u_target) * np.linalg.inv(M)
        assert abs(np.linalg.det(H_rec) - 1.0 / u_target) < 1e-12  # exact det(H) = 1/u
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

    # 1d. Verify BOTH characteristic PDEs of Condition (C2):
    #     D_k^2 B = 0 AND D_k(rho / du_dw) = 0 on the exact (rho, B) field!
    n_test = orientations[2]

    def exact_u_rho_B(k, w):
        res = minimize_scalar(lambda u: -phi_kn(u, k, n_test), bounds=(1e-4, 0.9999), method="bounded")
        u_sol = brentq(lambda u: phi_kn(u, k, n_test) - w, 1e-9, res.x, xtol=1e-14, rtol=1e-14)
        Gt, Ft, Vn = brane_4d_eff_block(u_sol, n_test, with_shift=True)
        du = 1e-6 * u_sol
        dphi_du = (-phi_kn(u_sol + 2 * du, k, n_test) + 8 * phi_kn(u_sol + du, k, n_test)
                   - 8 * phi_kn(u_sol - du, k, n_test) + phi_kn(u_sol - 2 * du, k, n_test)) / (12 * du)
        rho = np.sqrt(Gt) / dphi_du
        B = (k + Vn) / Ft
        return u_sol, rho, B

    def Dk_op(fn, k, w, B0, eps=5e-4):
        dfk = (-fn(k + 2 * eps, w) + 8 * fn(k + eps, w)
               - 8 * fn(k - eps, w) + fn(k - 2 * eps, w)) / (12 * eps)
        dfw = (-fn(k, w + 2 * eps) + 8 * fn(k, w + eps)
               - 8 * fn(k, w - eps) + fn(k, w - 2 * eps)) / (12 * eps)
        return dfk - 2.0 * B0 * dfw

    def B_only(k, w):
        return exact_u_rho_B(k, w)[2]

    def Dk_B(k, w, eps=5e-4):
        B0 = B_only(k, w)
        return Dk_op(B_only, k, w, B0, eps=eps)

    def sigma_of(k, w, rho_perturb=0.0, eps=5e-4):
        u_sol, rho, B0 = exact_u_rho_B(k, w)
        rho_eff = rho * (1.0 + rho_perturb * k * w)
        # Recompute du/dw purely from (k, w) via u = w + (D_k B)^{-1} B^2
        def u_from_B(kk, ww):
            bb = B_only(kk, ww)
            Ft_inv = Dk_B(kk, ww, eps=eps)
            return ww + (bb**2) / Ft_inv

        du_dw = (-u_from_B(k, w + 2 * eps) + 8 * u_from_B(k, w + eps)
                 - 8 * u_from_B(k, w - eps) + u_from_B(k, w - 2 * eps)) / (12 * eps)
        return rho_eff / du_dw

    k_t, w_t, eps = 0.08, 0.25, 1e-3
    _, _, B0 = exact_u_rho_B(k_t, w_t)
    F0_inv = Dk_B(k_t, w_t, eps)
    D2B = Dk_op(lambda kk, ww: Dk_B(kk, ww, eps), k_t, w_t, B0, eps=eps)
    sig0 = sigma_of(k_t, w_t, rho_perturb=0.0, eps=eps)
    Dsig = Dk_op(lambda kk, ww: sigma_of(kk, ww, rho_perturb=0.0, eps=eps), k_t, w_t, B0, eps=eps)
    print(f"[1d] Characteristic PDEs: |D_k^2 B|/|D_k B| = {abs(D2B)/abs(F0_inv):.3e} | "
          f"|D_k(rho/du_dw)|/(rho/du_dw) = {abs(Dsig)/abs(sig0):.3e}")
    assert abs(D2B) / abs(F0_inv) < 1e-8
    assert abs(Dsig) / abs(sig0) < 1e-7

    # 1e. Explicit necessity checks for the converse hypotheses in Theorem 1 (Point 3):
    #     (i) Perturbing rho -> (1 + 0.5*k*w)*rho keeps D_k^2 B = 0 identically,
    #         yet violates D_k(rho/du_dw) = 0 so G_tilde depends on k at fixed u!
    sig_bad = sigma_of(k_t, w_t, rho_perturb=0.5, eps=eps)
    Dsig_bad = Dk_op(lambda kk, ww: sigma_of(kk, ww, rho_perturb=0.5, eps=eps), k_t, w_t, B0, eps=eps)
    # Check directly that at the same bulk u, two different kappas give different G_tilde!
    u_fixed = 0.25
    w_k1 = phi_kn(u_fixed, 0.0, n_test)
    w_k2 = phi_kn(u_fixed, 0.2, n_test)
    Gt_k1 = sigma_of(0.0, w_k1, rho_perturb=0.5, eps=eps) ** 2
    Gt_k2 = sigma_of(0.2, w_k2, rho_perturb=0.5, eps=eps) ** 2
    rel_Gt_mismatch = abs(Gt_k2 - Gt_k1) / Gt_k1
    assert abs(Dsig_bad) / abs(sig_bad) > 5e-2 and rel_Gt_mismatch > 4e-2

    #     (ii) Multi-orientation positivity: three basis orientations each with Ft_n > 0
    #          can still fail M(u) > 0 when Ft_{(e1+e2)/sqrt(2)} forces M12^2 > M11*M22.
    Ft_e1, Ft_e2, Ft_diag_bad = 2.0, 2.0, 4.5  # all positive, but M12 = 4.5 - 2.0 = 2.5 > sqrt(4)
    M_bad = np.array([[Ft_e1, Ft_diag_bad - 0.5 * (Ft_e1 + Ft_e2)],
                      [Ft_diag_bad - 0.5 * (Ft_e1 + Ft_e2), Ft_e2]])
    eig_bad = np.linalg.eigvalsh(M_bad)
    assert eig_bad[0] < 0.0 and np.linalg.det(M_bad) < 0.0
    print(f"[1e] Converse necessity checks: (i) perturbed rho keeps D_k^2 B=0 but "
          f"|D_k(rho/du_dw)|/sig = {abs(Dsig_bad)/abs(sig_bad):.3e}, Gt(k=0.2) vs Gt(k=0) mismatch = {rel_Gt_mismatch:.3e};")
    print(f"     (ii) positive basis Ft=(2,2,4.5) yields non-positive M with lambda_min(M) = {eig_bad[0]:+.3f} < 0")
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

    rs = np.linspace(rp + 1e-6, 10.0, 500)
    phi_corot_direct = 1.0 / rs**2 - (Omega_H - rp * rm / rs**2)**2 / ((rs**2 - rp**2) * (rs**2 - rm**2) / rs**2)
    phi_corot_exact = (1.0 - Omega_H**2) / (rs**2 - rm**2)
    corot_err = float(np.max(np.abs(phi_corot_direct - phi_corot_exact)))
    assert corot_err < 1e-12
    assert np.all(np.diff(phi_corot_exact) < 0)
    print(f"[2b] Rotating BTZ 2-branch barrier max rel err: {max_btz_bar_err:.3e} | "
          f"co-rotating channel identity err: {corot_err:.3e}")
    assert max_btz_bar_err < 1e-6

    # 2c. Zero-barrier infinitesimal-boost susceptibility Abel inversion on a 4D (d=3)
    #     static anisotropic non-diagonal black brane all the way to u = 0.90 u_H!
    def forward_static_dx_chit(u_star, n):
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
    u_max_grid = 0.94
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

    # 3a. Conical defect AdS_3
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

    # 3b. Rotating BTZ exact closed-form r_*(x, y) vs geodesic shooting
    rp, rm = 2.0, 1.4
    Tp, Tm = rp + rm, rp - rm
    max_btz_geo_err = 0.0
    for rstar in (2.3, 3.0):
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

    # 3c. Tangent-derivative identity & global minimizer r_*^cov < r_*^stat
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

        def dr2_on_boundary(x):
            y = brentq(lambda yy: Fhom_xy(x, yy), 1e-12, 2.0 * np.pi - 1e-12)
            return dr2_xy(x, y)

        opt = minimize_scalar(dr2_on_boundary, bounds=(0.15, 2.0 * np.pi - 0.05), method="bounded",
                              options={"xatol": 1e-12})
        x_opt = opt.x
        y_opt = brentq(lambda yy: Fhom_xy(x_opt, yy), 1e-12, 2.0 * np.pi - 1e-12)
        r_cov = np.sqrt(rp**2 + opt.fun)
        dt_opt = 0.5 * (y_opt - x_opt)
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

    # 3d. Perturbation-invisibility obstruction inside the covariant shadow
    rp_obs, rm_obs = 1.5, 0.75 * 1.5
    r_mid, hw = 1.504, 0.003

    def bump(r):
        s = (r - r_mid) / hw
        return 0.25 * np.exp(-1.0 / (1.0 - s**2)) if abs(s) < 1.0 else 0.0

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
    assert bump(r_mid) > 0.09 and bump(rp_obs) == 0.0 and abs(L1 - L0) == 0.0
    print("[3d] Perturbation-invisibility inside shadow (r_+, r_cov): "
          f"bump(r_mid)={bump(r_mid):.4f} > 0, bump(r_+)=0, |L_pert - L_0| = {abs(L1 - L0):.1e} (exact)")
    print("SUITE 3 PASSED.\n")


# ==============================================================================
# SUITE 4: Theorem 4 — Full Null Curvature Decomposition (R_kk, R_perp, G_0a),
#          Complete Bulk NEC Criterion (incl. Point 2 Counterexamples),
#          Equal-Time vs. Covariant Separation (incl. Point 1 Counterexample),
#          and End-to-End Boundary-to-Dynamics Reconstruction
# ==============================================================================
def suite_4_gravitational_dynamics():
    print("=" * 72)
    print("SUITE 4: Theorem 4 — Full Null Curvature, NEC & Observable Separation")
    print("=" * 72)

    def make_general_metric(d, scale_V=1.0, nec_violating=False):
        D = d + 1
        m = d - 1

        def metric_fn(uu):
            f = 1.0 - 0.7 * uu - 0.1 * uu**2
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

    # 4a. Test ALL FOUR exact curvature identities across d=2,3,4:
    #     R_kk(u) (+ exact V-independence), G_0a(u), R_{nu alpha} = 0,
    #     transverse null tensor (R^perp)_{ab}(u), and full oblique null
    #     contraction R(n,n) = cos^2(th) R_kk + sin^2(th) R_perp(m) + 2 sin(th) G_0a m^a.
    u_test = 0.35
    eps = 2.5e-4
    rng = np.random.default_rng(20261229)
    for d in (2, 3, 4):
        D, m = d + 1, d - 1
        m_rot = make_general_metric(d, scale_V=1.0, nec_violating=False)
        m_stat = make_general_metric(d, scale_V=0.0, nec_violating=False)
        R, G_ein, g0, G, F, H, V = direct_ricci_einstein(m_rot, d, u_test, eps=eps)
        R_st, _, _, _, _, _, _ = direct_ricci_einstein(m_stat, d, u_test, eps=eps)

        e0 = np.zeros(D); e0[0] = 1.0 / np.sqrt(F); e0[2:] = -V / np.sqrt(F)
        nu = np.zeros(D); nu[1] = 1.0 / np.sqrt(G)
        k_rot = e0 + nu
        k_st = np.zeros(D); k_st[0] = 1.0 / np.sqrt(F); k_st[1] = 1.0 / np.sqrt(G)
        Rkk_rot = float(k_rot @ R @ k_rot)
        Rkk_st = float(k_st @ R_st @ k_st)

        # Check R_{nu alpha} = 0
        Rnu_err = max(abs(float(nu @ R @ e0)),
                      float(np.max(np.abs([float(nu @ R[:, 2 + i]) for i in range(m)]))))

        def deriv4(fn, uu):
            return (-fn(uu + 2 * eps) + 8 * fn(uu + eps)
                    - 8 * fn(uu - eps) + fn(uu - 2 * eps)) / (12 * eps)

        dG = deriv4(lambda s: m_rot(s)[1], u_test)
        dF = deriv4(lambda s: m_rot(s)[2], u_test)
        dH = deriv4(lambda s: m_rot(s)[3], u_test)
        dV = deriv4(lambda s: m_rot(s)[4], u_test)
        Sigma = u_test * (np.linalg.inv(H) @ dH) + (1.0 / m) * np.eye(m)
        Rkk_ana = (-(1.0 / (4.0 * u_test * G)) * ((2 * d - 1) / (m * u_test) + dG / G + dF / F)
                   - (1.0 / (4.0 * u_test**2 * G)) * float(np.trace(Sigma @ Sigma)))

        G0a_num = np.array([float(e0 @ G_ein[:, 2 + i]) for i in range(m)])

        def Pi_fn(uu):
            _, Gu, Fu, Hu, _ = m_rot(uu)
            dVu = deriv4(lambda s: m_rot(s)[4], uu)
            return (Hu @ dVu) / np.sqrt(uu * Gu * Fu)

        G0a_ana = -0.5 * np.sqrt(u_test / G) * deriv4(Pi_fn, u_test)

        def bracket_fn(uu):
            _, Gu, Fu, Hu, _ = m_rot(uu)
            dFu = deriv4(lambda s: m_rot(s)[2], uu)
            dHu = deriv4(lambda s: m_rot(s)[3], uu)
            ftil = (uu ** (1.0 / m)) * Fu
            dftil = (uu ** (1.0 / m)) * (dFu + Fu / (m * uu))
            Sig = uu * (np.linalg.inv(Hu) @ dHu) + (1.0 / m) * np.eye(m)
            return (np.sqrt(Fu) / (2.0 * np.sqrt(uu * Gu))) * ((dftil / ftil) * np.eye(m) - (1.0 / uu) * Sig)

        V_norm2 = float(dV @ H @ dV)
        Rperp_up_ana = (np.sqrt(u_test / (G * F)) * deriv4(bracket_fn, u_test)
                        - (V_norm2 * np.eye(m) + np.outer(dV, H @ dV)) / (2.0 * G * F))
        Rperp_cov_ana = H @ Rperp_up_ana
        R00_num = float(e0 @ R @ e0)
        Rperp_cov_num = R00_num * H + R[2:, 2:]

        # Random oblique null vectors n = e0 + cos(th) nu + sin(th) mhat
        max_oblique_err = 0.0
        for _ in range(15):
            th = float(rng.uniform(0.0, 2.0 * np.pi))
            mv = rng.normal(size=m)
            mv /= np.sqrt(float(mv @ H @ mv))
            nvec = e0 + np.cos(th) * nu
            nvec[2:] += np.sin(th) * mv
            assert abs(float(nvec @ g0 @ nvec)) < 1e-14
            Rnn_num = float(nvec @ R @ nvec)
            Rnn_ana = ((np.cos(th)**2) * Rkk_ana
                       + (np.sin(th)**2) * float(mv @ Rperp_cov_ana @ mv)
                       + 2.0 * np.sin(th) * float(G0a_ana @ mv))
            max_oblique_err = max(max_oblique_err, abs(Rnn_num - Rnn_ana))

        err_Rkk = abs(Rkk_rot - Rkk_ana)
        err_Vind = abs(Rkk_rot - Rkk_st)
        err_G0a = float(np.max(np.abs(G0a_num - G0a_ana)))
        err_Rperp = float(np.max(np.abs(Rperp_cov_num - Rperp_cov_ana)))
        print(f"[4a] d={d} (D={D}): R_kk err={err_Rkk:.2e} (V-indep={err_Vind:.2e}) | "
              f"G_0a err={err_G0a:.2e} | R_perp err={err_Rperp:.2e} | oblique err={max_oblique_err:.2e}")
        assert Rnu_err < 1e-12
        assert err_Rkk < 1e-6 and err_Vind < 1e-6 and err_G0a < 1e-6
        assert err_Rperp < 1e-6 and max_oblique_err < 1e-6

    # 4b. Rotating BTZ exact vacuum check: R_kk == 0, R_perp == 0, G_0phi == 0, Pi_phi == -2 rp rm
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
        R_btz, _, _, Gb, Fb, Hb, Vb = direct_ricci_einstein(btz_metric, 2, uu, eps=1e-4)
        e0b = np.array([1.0 / np.sqrt(Fb), 0.0, -Vb[0] / np.sqrt(Fb)])
        nub = np.array([0.0, 1.0 / np.sqrt(Gb), 0.0])
        mhb = np.array([0.0, 0.0, 1.0 / np.sqrt(Hb[0, 0])])
        Rkk_b = float((e0b + nub) @ R_btz @ (e0b + nub))
        Rperp_b = float((e0b + mhb) @ R_btz @ (e0b + mhb))
        Pi_b = float(Hb[0, 0] * (-rp * rm) / np.sqrt(uu * Gb * Fb))
        assert abs(Rkk_b) < 1e-7 and abs(Rperp_b) < 1e-7
        assert abs(Pi_b - (-2.0 * rp * rm)) < 1e-13
    print(f"[4b] Rotating BTZ exact vacuum check: R_kk=0, R_perp=0 (<1e-7), Pi_phi={-2*rp*rm:.6f} (exact to 1e-13)")

    # 4c. Reviewer Point 2 Counterexamples:
    #     (i) Static compact-bump counterexample: ds^2 = dr^2 + e^{2A(r)}(-f(r)dt^2 + dx^2)
    #         with A(r) = r - 0.25*exp(-2r) (A'' < 0 everywhere) and f(r) = 1 + 0.05*bump(r).
    #         Radial T_kk > 0 everywhere, yet transverse null R_perp becomes strictly negative!
    alpha_c, r0_c, hw_c, eps_c = 0.25, 1.0, 0.4, 0.05

    def bump_c(r):
        s = (r - r0_c) / hw_c
        return float(np.exp(-1.0 / (1.0 - s**2))) if abs(s) < 1.0 else 0.0

    def rev2_metric(r):
        A = r - alpha_c * np.exp(-2.0 * r)
        f = 1.0 + eps_c * bump_c(r)
        e2A = np.exp(2.0 * A)
        g = np.diag([-e2A * f, 1.0, e2A])
        return g, 1.0, e2A * f, np.array([[e2A]]), np.zeros(1)

    rs_grid = np.linspace(r0_c - hw_c - 0.2, r0_c + hw_c + 0.2, 41)
    min_Rkk_c, min_Rperp_c, max_Rperp_c = 1e9, 1e9, -1e9
    for rv in rs_grid:
        R_c, _, _, _, F_c, H_c, _ = direct_ricci_einstein(rev2_metric, 2, float(rv), eps=1e-4)
        kc = np.array([1.0 / np.sqrt(F_c), 1.0, 0.0])
        lc = np.array([1.0 / np.sqrt(F_c), 0.0, 1.0 / np.sqrt(H_c[0, 0])])
        min_Rkk_c = min(min_Rkk_c, float(kc @ R_c @ kc))
        val_rp = float(lc @ R_c @ lc)
        min_Rperp_c = min(min_Rperp_c, val_rp)
        max_Rperp_c = max(max_Rperp_c, val_rp)

    R_ctr, _, _, _, F_ctr, H_ctr, _ = direct_ricci_einstein(rev2_metric, 2, r0_c, eps=1e-4)
    k_ctr = np.array([1.0 / np.sqrt(F_ctr), 1.0, 0.0])
    l_ctr = np.array([1.0 / np.sqrt(F_ctr), 0.0, 1.0 / np.sqrt(H_ctr[0, 0])])
    Rkk_ctr = float(k_ctr @ R_ctr @ k_ctr)
    Rperp_ctr = float(l_ctr @ R_ctr @ l_ctr)
    f0_ctr = 1.0 + eps_c * np.exp(-1.0)
    Rperp_ctr_ana = (-2.0 * eps_c * np.exp(-1.0) / hw_c**2) / (2.0 * f0_ctr)
    # Verify exact boundary-integral sign-change identity: int_{r0-hw}^{r0+hw} e^{2A} sqrt(f) R_perp dr == 0!
    def ig_rev2_int(r):
        R_v, _, _, _, F_v, H_v, _ = direct_ricci_einstein(rev2_metric, 2, float(r), eps=1e-4)
        lv = np.array([1.0 / np.sqrt(F_v), 0.0, 1.0 / np.sqrt(H_v[0, 0])])
        return np.sqrt(F_v * H_v[0, 0]) * float(lv @ R_v @ lv)

    gl_xi, gl_wi = np.polynomial.legendre.leggauss(128)
    r_int_pts = r0_c + hw_c * gl_xi
    int_Rperp = float(np.sum(hw_c * gl_wi * np.array([ig_rev2_int(rv) for rv in r_int_pts])))
    assert abs(int_Rperp) < 1e-7
    assert min_Rkk_c > 0.0 and min_Rperp_c < -0.1 and max_Rperp_c > 0.1
    assert abs(Rperp_ctr - Rperp_ctr_ana) < 1e-7
    print(f"[4c-i] Point 2 static bump counterexample (A''<0, f=1+eps*bump): "
          f"min R_kk={min_Rkk_c:+.6f} (>0 everywhere), min R_perp={min_Rperp_c:+.6f} (<0!), "
          f"R_perp(r0)={Rperp_ctr:+.6f} (ana={Rperp_ctr_ana:+.6f}), int(e^{{2A}}sqrt(f)R_perp)={int_Rperp:.2e}")

    #     (ii) Oblique null NEC counterexample when G_0a != 0:
    #          R_kk > 0 AND R(l_+) > 0 AND R(l_-) > 0 all hold, yet oblique R(n_*, n_*) < 0!
    u0_ob, cv_ob = 0.30, 1.2

    def oblique_metric(uu):
        H = np.array([[1.0 / uu]])
        Q = np.exp(-0.08 * uu)
        ftil = 1.0 - 0.8 * uu + 2.5 * (uu - u0_ob)**2
        F = ftil / uu
        G = Q / (4.0 * uu**2 * ftil)
        V = np.array([0.5 * cv_ob * (uu - u0_ob)**2])
        g = np.zeros((3, 3))
        g[0, 0] = -F + float(V @ H @ V)
        g[0, 2] = g[2, 0] = float(H[0, 0] * V[0])
        g[1, 1] = G
        g[2, 2] = H[0, 0]
        return g, G, F, H, V

    R_ob, _, g_ob, G_ob, F_ob, H_ob, V_ob = direct_ricci_einstein(oblique_metric, 2, u0_ob, eps=1e-4)
    e0_ob = np.array([1.0 / np.sqrt(F_ob), 0.0, -V_ob[0] / np.sqrt(F_ob)])
    nu_ob = np.array([0.0, 1.0 / np.sqrt(G_ob), 0.0])
    mh_ob = np.array([0.0, 0.0, 1.0 / np.sqrt(H_ob[0, 0])])
    Rkk_ob = float((e0_ob + nu_ob) @ R_ob @ (e0_ob + nu_ob))
    Rlp_ob = float((e0_ob + mh_ob) @ R_ob @ (e0_ob + mh_ob))
    Rlm_ob = float((e0_ob - mh_ob) @ R_ob @ (e0_ob - mh_ob))
    Rperp_ob = 0.5 * (Rlp_ob + Rlm_ob)
    G0m_ob = 0.25 * (Rlp_ob - Rlm_ob)
    sin_opt = -G0m_ob / (Rperp_ob - Rkk_ob)
    n_opt = e0_ob + np.sqrt(1.0 - sin_opt**2) * nu_ob + sin_opt * mh_ob
    assert abs(float(n_opt @ g_ob @ n_opt)) < 1e-14
    R_opt = float(n_opt @ R_ob @ n_opt)
    R_opt_ana = Rkk_ob - (G0m_ob**2) / (Rperp_ob - Rkk_ob)
    assert Rkk_ob > 0.0 and Rlp_ob > 0.0 and Rlm_ob > 0.0 and R_opt < -0.01
    assert abs(R_opt - R_opt_ana) < 1e-12
    print(f"[4c-ii] Oblique NEC test (G_0x!=0): R_kk={Rkk_ob:+.6f}>0, R(l+)={Rlp_ob:+.6f}>0, "
          f"R(l-)={Rlm_ob:+.6f}>0, yet oblique R(n_*,n_*)={R_opt:+.6f}<0 (err={abs(R_opt-R_opt_ana):.2e})")

    #     (iii) Radial NEC diagnostic on 4D anisotropic branes
    for label, viol in (("Radial-NEC-ok", False), ("Radial-NEC-viol", True)):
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
        margin = -d_lnQ - float(np.trace(Sig @ Sig)) / u_test
        print(f"[4c-iii] {label:15s}: R_kk={Rkk_m:+.6f}, (-d ln Q/du - Tr(Sigma^2)/u)={margin:+.6f}")
        assert (Rkk_m < 0.0 and margin < 0.0) if viol else (Rkk_m > 0.0 and margin > 0.0)

    # 4d. Reviewer Point 1 Counterexample & Corrected Equal-Time Non-Identifiability:
    #     d = 2, H = 1/u, G_u = 1/(4 u^2 (1-u)), F = (1-u)/u, V = u/2 vs V = 0.
    gl_x, gl_w = np.polynomial.legendre.leggauss(64)
    th_gl = 0.25 * np.pi * (gl_x + 1.0)
    dth_gl = 0.25 * np.pi * gl_w
    sin_gl = np.sin(th_gl)
    cos_gl = np.cos(th_gl)
    sin2_gl = sin_gl**2
    cos2_gl = cos_gl**2

    def rev1_model(u, v_amp, f_mod=0.0):
        G_u = 1.0 / (4.0 * u**2 * (1.0 - u))
        F = ((1.0 - u) / u) * np.exp(-f_mod * u)
        V = v_amp * u
        return G_u, F, V

    def rev1_phi(u, k, v_amp, f_mod=0.0):
        _, F, V = rev1_model(u, v_amp, f_mod)
        return u - (k + V)**2 / F

    def rev1_dt_dx_L(J, k, v_amp, f_mod=0.0):
        w_star = 1.0 / (J**2)
        res = minimize_scalar(lambda u: -rev1_phi(u, k, v_amp, f_mod), bounds=(1e-6, 0.9999), method="bounded")
        u_star = brentq(lambda u: rev1_phi(u, k, v_amp, f_mod) - w_star, 1e-12, res.x, xtol=1e-15, rtol=1e-14)
        u = u_star * sin2_gl
        G_u, F, V = rev1_model(u, v_amp, f_mod)
        w = u - (k + V)**2 / F
        slope = (w_star - w) / (u_star * cos2_gl)
        fac2 = 4.0 * np.sqrt(u_star) * sin_gl / np.sqrt(slope)
        dt = float(np.sum(dth_gl * ((k + V) / F) * np.sqrt(G_u) * fac2))
        dx = float(np.sum(dth_gl * (u - V * (k + V) / F) * np.sqrt(G_u) * fac2))
        A = w_star / (u_star * (1.0 - u) * slope)
        L_diff = float(np.sum(dth_gl * 2.0 * (A - cos2_gl) / (sin_gl * (np.sqrt(A) + cos_gl))))
        return u_star, dt, dx, np.log(u_star) + L_diff

    J_ref = 1.5
    _, _, dx_v0, L_v0 = rev1_dt_dx_L(J_ref, 0.0, 0.0, 0.0)
    _, _, dx_v0_fmod, L_v0_fmod = rev1_dt_dx_L(J_ref, 0.0, 0.0, 0.3)
    assert abs(dx_v0 - np.log(5.0)) < 1e-12  # exact planar BTZ width ln(5) at J=1.5
    assert abs(dx_v0_fmod - dx_v0) == 0.0 and abs(L_v0_fmod - L_v0) == 0.0  # V=0 strictly blind to F!

    k_eq_p = brentq(lambda k: rev1_dt_dx_L(J_ref, k, 0.5, 0.0)[1], -0.25, -0.05, xtol=1e-14)
    us_vp, dt_vp, dx_vp, L_vp = rev1_dt_dx_L(J_ref, k_eq_p, 0.5, 0.0)
    k_eq_m = brentq(lambda k: rev1_dt_dx_L(J_ref, k, -0.5, 0.0)[1], 0.05, 0.25, xtol=1e-14)
    _, _, dx_vm, L_vm = rev1_dt_dx_L(J_ref, k_eq_m, -0.5, 0.0)
    k_eq_fm = brentq(lambda k: rev1_dt_dx_L(J_ref, k, 0.5, 0.3)[1], -0.25, -0.05, xtol=1e-14)
    _, _, dx_vp_fm, L_vp_fm = rev1_dt_dx_L(J_ref, k_eq_fm, 0.5, 0.3)

    # Also compare L_ren at the SAME equal-time width dx = dx_vp!
    J_same = brentq(lambda j: rev1_dt_dx_L(j, 0.0, 0.0, 0.0)[2] - dx_vp, 1.05, 5.0, xtol=1e-14)
    _, _, _, L_v0_same_dx = rev1_dt_dx_L(J_same, 0.0, 0.0, 0.0)

    assert abs(dt_vp) < 1e-13 and abs(k_eq_p) > 0.1
    assert abs(dx_vp - dx_v0) > 2e-2  # genuinely different width at same J!
    assert abs(L_vp - L_v0_same_dx) > 5e-3  # genuinely different S(0, dx) at same dx!
    assert abs(dx_vp_fm - dx_vp) > 1e-3  # depends on F when V != 0!
    assert abs(dx_vm - dx_vp) < 1e-13 and abs(L_vm - L_vp) < 1e-13  # exact V -> -V invariance!

    # Construct explicit static (V_eff = 0, arbitrary F_eff) Abel mimic reproducing V = u/2 equal-time data!
    w_max_m, n_pts_m = 0.48, 50
    w_nodes_m = 0.5 * w_max_m * (1.0 - np.cos(np.pi * np.arange(1, n_pts_m + 1) / n_pts_m))
    dx_rot_m = np.empty(n_pts_m)
    for i, wv in enumerate(w_nodes_m):
        Jv = 1.0 / np.sqrt(wv)
        kv = brentq(lambda k: rev1_dt_dx_L(Jv, k, 0.5, 0.0)[1], -0.45 * wv, -0.15 * wv, xtol=1e-14)
        _, _, dx_rot_m[i], _ = rev1_dt_dx_L(Jv, kv, 0.5, 0.0)
    spH_m = CubicSpline(np.concatenate([[0.0], w_nodes_m]),
                        np.concatenate([[1.0], dx_rot_m / (2.0 * np.sqrt(w_nodes_m))]))
    wt_m = dth_gl * sin2_gl

    def sqrt_Geff_m(u):
        def Im(x):
            return 2.0 * x * float(np.sum(wt_m * spH_m(x * sin2_gl)))
        du = 1e-4 * u
        return (-Im(u + 2 * du) + 8 * Im(u + du) - 8 * Im(u - du) + Im(u - 2 * du)) / (12 * du * np.pi * u)

    w_ref = 1.0 / (J_ref**2)
    u_gl = w_ref * sin2_gl
    sG_gl = np.array([sqrt_Geff_m(float(uv)) for uv in u_gl])
    dx_mim = float(np.sum(dth_gl * 4.0 * np.sqrt(w_ref) * sin_gl * u_gl * sG_gl))
    L_mim = np.log(w_ref) + float(np.sum(dth_gl * 2.0 * (2.0 * u_gl * sG_gl - cos_gl) / sin_gl))
    assert abs(dx_mim - dx_vp) < 1e-7 and abs(L_mim - L_vp) < 1e-7
    print(f"[4d] Point 1 counterexample (J={J_ref}): V=0 gives dx={dx_v0:.8f} (blind to F: err=0.0);")
    print(f"     V=+u/2 forces E_eq={k_eq_p*J_ref:+.6f}!=0, dx={dx_vp:.8f} (delta={dx_vp-dx_v0:+.6f}), "
          f"F-shift delta_dx={dx_vp_fm-dx_vp:+.6f}, same-dx delta_L={L_vp-L_v0_same_dx:+.6f};")
    print(f"     V=-u/2 identical (err={abs(L_vm-L_vp):.1e}); static mimic (V=0, any F_eff) matches dx/L to "
          f"{max(abs(dx_mim-dx_vp), abs(L_mim-L_vp)):.2e}")

    # 4e. End-to-end boundary->bulk recovery of BOTH 8*pi*G_N T_kk(u) = R_kk(u) AND
    #     transverse null tensor 8*pi*G_N T^perp_{ab}(u) = R^perp_{ab}(u) from boundary HRT data!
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

    orients = [np.array([1.0, 0.0]), np.array([0.0, 1.0]), np.array([1.0, 1.0]) / np.sqrt(2.0)]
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
        Hx0 = float(np.polyval(np.polyfit(u_nodes[:6], Hx[:6], 4), 0.0))
        Ht0 = float(np.polyval(np.polyfit(u_nodes[:6], Ht[:6], 4), 0.0))
        u_full = np.concatenate([[0.0], u_nodes])
        spx = make_interp_spline(u_full, np.concatenate([[Hx0], Hx]), k=5)
        spt = make_interp_spline(u_full, np.concatenate([[Ht0], Ht]), k=5)

        def make_f(sx, st):
            dsx = sx.derivative()
            dst = st.derivative()
            gl_x96, gl_w96 = np.polynomial.legendre.leggauss(96)
            y_gl = 0.5 * (gl_x96 + 1.0)
            phi_y = 0.5 * np.pi * (y_gl ** 2)
            sin_p = np.sin(phi_y)
            sin2 = sin_p ** 2
            wt_y = 0.5 * np.pi * y_gl * gl_w96 * (sin_p ** 1.5)
            wt_y2 = wt_y * sin2

            def ev(u):
                us = u * sin2
                dIx = (1.5 * (u**-0.25) * float(np.sum(wt_y * sx(us)))
                       + 2.0 * (u**0.75) * float(np.sum(wt_y2 * dsx(us))))
                dIt = (1.5 * (u**-0.25) * float(np.sum(wt_y * st(us)))
                       + 2.0 * (u**0.75) * float(np.sum(wt_y2 * dst(us))))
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

    def d4_rec(fn, u):
        return (-fn(u + 2 * du_d) + 8 * fn(u + du_d) - 8 * fn(u - du_d) + fn(u - 2 * du_d)) / (12 * du_d)

    def rec_bracket_4d(u):
        Gu, Fu, Hu = rec_metric_4d(u)
        dFu = d4_rec(lambda s: rec_metric_4d(s)[1], u)
        dHu = d4_rec(lambda s: rec_metric_4d(s)[2], u)
        ftil = np.sqrt(u) * Fu
        dftil = np.sqrt(u) * (dFu + 0.5 * Fu / u)
        Sig = u * (np.linalg.inv(Hu) @ dHu) + 0.5 * np.eye(2)
        return (np.sqrt(Fu) / (2.0 * np.sqrt(u * Gu))) * ((dftil / ftil) * np.eye(2) - (1.0 / u) * Sig)

    G0, F0, H0 = rec_metric_4d(u_dyn)
    dG_r = d4_rec(lambda s: rec_metric_4d(s)[0], u_dyn)
    dF_r = d4_rec(lambda s: rec_metric_4d(s)[1], u_dyn)
    dH_r = d4_rec(lambda s: rec_metric_4d(s)[2], u_dyn)
    Sig_r = u_dyn * (np.linalg.inv(H0) @ dH_r) + 0.5 * np.eye(2)
    Rkk_rec = (-(1.0 / (4.0 * u_dyn * G0)) * (2.5 / u_dyn + dG_r / G0 + dF_r / F0)
               - float(np.trace(Sig_r @ Sig_r)) / (4.0 * u_dyn**2 * G0))
    dBr_r = d4_rec(rec_bracket_4d, u_dyn)
    Rperp_rec = H0 @ (np.sqrt(u_dyn / (G0 * F0)) * dBr_r)

    def brane_4d_full(uu):
        Gu, Fu, Hu, Vu = brane_4d_metric(uu, with_shift=False)
        g = np.zeros((4, 4)); g[0, 0] = -Fu; g[1, 1] = Gu; g[2:, 2:] = Hu
        return g, Gu, Fu, Hu, Vu

    R_tr, _, _, Gt_tr, Ft_tr, Ht_tr, _ = direct_ricci_einstein(brane_4d_full, 3, u_dyn, eps=2.5e-4)
    k_tr = np.array([1.0 / np.sqrt(Ft_tr), 1.0 / np.sqrt(Gt_tr), 0.0, 0.0])
    e0_tr = np.array([1.0 / np.sqrt(Ft_tr), 0.0, 0.0, 0.0])
    Rkk_true = float(k_tr @ R_tr @ k_tr)
    Rperp_true = float(e0_tr @ R_tr @ e0_tr) * Ht_tr + R_tr[2:, 2:]
    rel_dyn = abs(Rkk_rec - Rkk_true) / abs(Rkk_true)
    rel_perp = float(np.linalg.norm(Rperp_rec - Rperp_true) / np.linalg.norm(Rperp_true))
    print(f"[4e] End-to-end boundary->bulk at u={u_dyn:.2f}: "
          f"T_kk rec={Rkk_rec:.6f} vs true={Rkk_true:.6f} (rel_err={rel_dyn:.2e}) | "
          f"T^perp_ab Frobenius rel_err={rel_perp:.2e}")
    assert rel_dyn < 1e-6
    assert rel_perp < 1e-5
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
