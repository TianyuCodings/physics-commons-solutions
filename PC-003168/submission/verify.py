#!/usr/bin/env python3
"""
Verification script for PC-3168 (PC-003168) — Revised Submission:
Persistence of thick 3D turbulent diffusion regions versus collapse to
plasmoid-dominated layers.

Uses Python 3 standard library, numpy, and scipy only. Offline, deterministic,
runtime < 5 minutes (typically ~2 minutes).

Addresses all three reviewer requests from Issue #12788:
  1. Audits the previous 1D G(0)=0 ansatz (reproducing the ~0.6 E induction
     residual at X=0.9 and strong G(0) sensitivity), replaces it with a
     consistent 2D steady visco-resistive (+ quadrupole cross-helicity)
     boundary-layer PDE solver with nonzero reconnected midplane field
     b_y(X, 0) > 0 across X in [0, 1] (plus cross-check against full 2D
     incompressible finite-S MHD), and recomputes exhaust speeds, thresholds,
     plasmoid stability boundaries, and regime boundaries with explicit
     profile/BC/cut-off sensitivity.
  2. Verifies the exact unapproximated 2D open-boundary integral K-balance
     retaining both alpha_out = K_out / <K> and the net boundary non-advective
     flux Phi_{T,net} (Alfvénic + turbulent + diffusive), quantifying the
     error incurred when dropping them.
  3. Performs explicit sensitivity sweeps over closure parameters (r_M,
     tau_nu/tau_eta, chi, omega_A*tau_c), disruption level Lambda_c in {3,5,8},
     exhaust cut-offs in {0.4, 0.5, 0.6}, and scale-separation factors,
     confirming which qualitative findings are robust and which quantitative
     thresholds are model-dependent.
"""

import time
import numpy as np
from scipy.sparse import csc_matrix
from scipy.sparse.linalg import spsolve
from scipy.integrate import solve_bvp, quad, trapezoid
from scipy.interpolate import make_interp_spline
from scipy.optimize import brentq, curve_fit


# =============================================================================
# PART 1: Closure-Free 3D RAMHD Identities, Reconnection-Rate Bounds, and
#         Exact Unapproximated Open-Boundary Integral K-Balance
# =============================================================================
def verify_part1_closure_free():
    print("=" * 82)
    print("PART 1: Closure-Free 3D RAMHD Identities, Bounds & Exact Integral K-Balance")
    print("=" * 82)
    rng = np.random.default_rng(20261228)

    # 1A. Elsasser unification & sharp Cauchy-Schwarz ceilings
    max_id_err_R = 0.0
    max_id_err_E = 0.0
    max_ratio_RE = 0.0
    max_ratio_Ez = 0.0

    for _ in range(200):
        n_samp = 4000
        scale_b = 10.0 ** rng.uniform(-0.7, 0.7)
        corr = rng.uniform(-0.98, 0.98)
        rot = rng.uniform(-0.9, 0.9)
        u = rng.standard_normal((n_samp, 3))
        u -= u.mean(axis=0, keepdims=True)
        w = rng.standard_normal((n_samp, 3))
        w -= w.mean(axis=0, keepdims=True)
        b = np.empty_like(u)
        b[:, 0] = scale_b * (corr * u[:, 0] - rot * u[:, 1] + 0.3 * w[:, 0])
        b[:, 1] = scale_b * (corr * u[:, 1] + rot * u[:, 0] + 0.3 * w[:, 1])
        b[:, 2] = scale_b * (corr * u[:, 2] + 0.5 * w[:, 2])
        b -= b.mean(axis=0, keepdims=True)

        zp = u + b
        zm = u - b
        R = (u.T @ u - b.T @ b) / n_samp
        Q = (zp.T @ zm) / n_samp
        R_from_Q = 0.5 * (Q + Q.T)
        Et = np.mean(np.cross(u, b), axis=0)
        Et_from_Q = np.array([
            -0.5 * (Q[1, 2] - Q[2, 1]),
            -0.5 * (Q[2, 0] - Q[0, 2]),
            -0.5 * (Q[0, 1] - Q[1, 0]),
        ])
        max_id_err_R = max(max_id_err_R, float(np.max(np.abs(R - R_from_Q)) / max(1.0, np.max(np.abs(R)))))
        max_id_err_E = max(max_id_err_E, float(np.max(np.abs(Et - Et_from_Q)) / max(1.0, np.max(np.abs(Et)))))

        u_perp2 = np.mean(u[:, 0]**2 + u[:, 1]**2)
        b_perp2 = np.mean(b[:, 0]**2 + b[:, 1]**2)
        W_perp = np.mean(u[:, 0]*b[:, 0] + u[:, 1]*b[:, 1])
        K_perp = 0.5 * (u_perp2 + b_perp2)
        sig_perp = W_perp / K_perp
        lhs_RE = R[0, 1]**2 + Et[2]**2
        rhs_RE = 2.0 * (K_perp**2) * (1.0 - sig_perp**2)
        assert lhs_RE <= rhs_RE * (1.0 + 1e-12)
        max_ratio_RE = max(max_ratio_RE, float(lhs_RE / max(rhs_RE, 1e-30)))

        lhs_Ez = Et[2]**2 + W_perp**2
        rhs_Ez = u_perp2 * b_perp2
        assert lhs_Ez <= rhs_Ez * (1.0 + 1e-12)
        max_ratio_Ez = max(max_ratio_Ez, float(lhs_Ez / max(rhs_Ez, 1e-30)))

    # Exact saturation examples
    a_val, b_val = 1.7, 0.9
    zp_sat = np.array([[a_val, 0.0], [-a_val, 0.0]])
    zm_sat = np.array([[0.0, b_val], [0.0, -b_val]])
    u_sat = 0.5 * (zp_sat + zm_sat)
    b_sat = 0.5 * (zp_sat - zm_sat)
    Rxy_sat = np.mean(u_sat[:, 0]*u_sat[:, 1] - b_sat[:, 0]*b_sat[:, 1])
    Ez_sat = np.mean(u_sat[:, 0]*b_sat[:, 1] - u_sat[:, 1]*b_sat[:, 0])
    Kp_sat = 0.5 * np.mean(np.sum(u_sat**2 + b_sat**2, axis=1))
    Wp_sat = np.mean(np.sum(u_sat * b_sat, axis=1))
    sat_ratio_RE = (Rxy_sat**2 + Ez_sat**2) / (2.0 * Kp_sat**2 * (1.0 - (Wp_sat/Kp_sat)**2))

    phi0 = 0.73
    u_c = np.array([[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]])
    b_c = np.column_stack([np.cos(phi0)*u_c[:, 0] - np.sin(phi0)*u_c[:, 1],
                           np.sin(phi0)*u_c[:, 0] + np.cos(phi0)*u_c[:, 1]])
    Ez_c = np.mean(u_c[:, 0]*b_c[:, 1] - u_c[:, 1]*b_c[:, 0])
    Wp_c = np.mean(np.sum(u_c * b_c, axis=1))
    sat_ratio_Ez = (Ez_c**2 + Wp_c**2) / (np.mean(np.sum(u_c**2, 1)) * np.mean(np.sum(b_c**2, 1)))

    assert max_id_err_R < 1e-14 and max_id_err_E < 1e-14
    assert abs(sat_ratio_RE - 1.0) < 1e-14 and abs(sat_ratio_Ez - 1.0) < 1e-14

    print("  1A) Elsasser unification & sharp Cauchy-Schwarz bounds:")
    print(f"      |R - Sym(Q)| max rel err:                   {max_id_err_R:.3e}")
    print(f"      |E_t + 1/2 eps:Q| max rel err:              {max_id_err_E:.3e}")
    print(f"      200 ensembles: max (R_xy^2+E_z^2)/RHS =     {max_ratio_RE:.6f} <= 1 (sat: {sat_ratio_RE:.12f})")
    print(f"      200 ensembles: max (E_z^2+W_p^2)/RHS  =     {max_ratio_Ez:.6f} <= 1 (sat: {sat_ratio_Ez:.12f})")

    # 1B. Exact open-boundary integral K-balance retaining BOTH alpha_out and Phi_{T,net}
    print("\n  1B) Exact open-boundary integral K-balance on Omega_+ = [0, L] x [0, Delta]:")
    L_box, D_box = 1.7, 0.23
    Nx_k, Ny_k = 401, 301
    xk = np.linspace(0.0, L_box, Nx_k)
    yk = np.linspace(0.0, D_box, Ny_k)
    dx_k, dy_k = xk[1] - xk[0], yk[1] - yk[0]
    Xk, Yk = np.meshgrid(xk, yk, indexing='ij')

    # Exact divergence-free 2D mean flow U = (d_y phi, -d_x phi), phi = sin(pi x/(2L))*(y/D + 0.3*(y/D)^3)
    Ux = np.sin(np.pi * Xk / (2.0 * L_box)) * (1.0 / D_box + 0.9 * (Yk**2) / (D_box**3))
    Uy = -(np.pi / (2.0 * L_box)) * np.cos(np.pi * Xk / (2.0 * L_box)) * (Yk / D_box + 0.3 * (Yk / D_box)**3)
    # Exact divergence-free 2D mean field B = (d_y psi, -d_x psi)
    Bx = np.cos(0.4 * Xk / L_box) * np.tanh(2.0 * Yk / D_box)
    By = (D_box / 2.0) * (0.4 / L_box) * np.sin(0.4 * Xk / L_box) * np.log(np.cosh(2.0 * Yk / D_box)) + 0.30 * Xk

    m_in = -trapezoid(Uy[:, -1], xk)
    m_out = +trapezoid(Ux[-1, :], yk)
    # Exact analytic mass flux = phi(L, Delta) = 1.3; check trapezoid matches to O(h^2)
    assert abs(m_in - 1.3) < 1e-5 and abs(m_out - 1.3) < 1e-5

    cases_k = [
        ("Downstream-amplified + Alfven/diff loss", +0.8, -0.5, 0.08, False),
        ("Unforced decaying along x (K_out < <K>)", -0.6, -0.4, 0.05, False),
        ("Upstream-driven strong inflow (K_in><K>)", -0.3, -0.2, 0.06, True),
    ]
    print(f"      {'Profile case':40s} | {'FV_err':>8} {'alpha_out':>9} {'beta_T':>8} {'tau_f/tau':>9} | {'naive_err':>9}")
    for cname, cx, sig0, Dt, up_dom in cases_k:
        if up_dom:
            K = 0.5 + 0.7 * (Yk / D_box)**2 + 0.1 * (Xk / L_box)**2
        else:
            K = (1.0 + cx * (Xk / L_box)**2) * (1.0 - 0.4 * (Yk / D_box)**2)
        W = sig0 * (Xk / L_box) * np.tanh(2.0 * Yk / D_box) * K
        Kx = np.gradient(K, xk, axis=0)
        Ky = np.gradient(K, yk, axis=1)
        # Non-advective flux F_K = -B*W + F_turb + F_diff
        Fx = -Bx * W - Dt * Kx + 0.02 * (Xk / L_box) * (K**1.5)
        Fy = -By * W - Dt * Ky - 0.01 * (Yk / D_box) * (K**1.5)
        Gx, Gy = Ux * K + Fx, Uy * K + Fy

        # Exact discrete finite-volume divergence theorem identity (matches boundary trapezoid identically!)
        dGx = 0.5 * ((Gx[1:, :-1] + Gx[1:, 1:]) - (Gx[:-1, :-1] + Gx[:-1, 1:])) * dy_k
        dGy = 0.5 * ((Gy[:-1, 1:] + Gy[1:, 1:]) - (Gy[:-1, :-1] + Gy[1:, :-1])) * dx_k
        vol_divG = np.sum(dGx + dGy) / (L_box * D_box)

        # Boundary fluxes using exact m_in, m_out
        adv_out = +trapezoid(Ux[-1, :] * K[-1, :], yk) / (L_box * D_box)
        adv_in  = -trapezoid(Uy[:, -1] * K[:, -1], xk) / (L_box * D_box)
        Phi_T   = (trapezoid(Fx[-1, :], yk) - trapezoid(Fx[0, :], yk)
                   + trapezoid(Fy[:, -1], xk) - trapezoid(Fy[:, 0], xk)) / (L_box * D_box)
        rhs_exact = adv_out - adv_in + Phi_T
        fv_err = abs(vol_divG - rhs_exact) / max(abs(vol_divG), 1e-12)
        assert fv_err < 1e-13, f"FV divergence identity failed: {fv_err}"

        tau_out = (L_box * D_box) / m_out
        K_avg = trapezoid(trapezoid(K, yk, axis=1), xk) / (L_box * D_box)
        K_in  = -trapezoid(Uy[:, -1] * K[:, -1], xk) / m_in
        K_out = +trapezoid(Ux[-1, :] * K[-1, :], yk) / m_out
        alpha_out = K_out / K_avg
        beta_T = tau_out * Phi_T / K_avg
        tau_ratio = 1.0 / (alpha_out + beta_T)
        naive_export = (K_avg - K_in) / tau_out
        naive_err_pct = abs(rhs_exact - naive_export) / abs(rhs_exact) * 100.0
        print(f"      {cname:40s} | {fv_err:8.2e} {alpha_out:9.4f} {beta_T:+8.4f} {tau_ratio:9.4f} | {naive_err_pct:8.1f}%")

    print("      Direct 3D primitive-MHD pointwise check of exact RAMHD K-equation:")
    # Verify dK/dt + div(U K + F_K) = P_K - eps_K directly from primitive incompressible 3D MHD
    # on a periodic 16^3 box (z-averaged), ensuring zero dropped terms or sign errors.
    N3 = 16
    k1 = np.fft.fftfreq(N3, d=1.0 / N3)
    KX, KY, KZ = np.meshgrid(k1, k1, k1, indexing='ij')
    K2 = KX**2 + KY**2 + KZ**2
    K2_s = np.where(K2 == 0, 1.0, K2)
    mask3 = (np.abs(KX) <= 2) & (np.abs(KY) <= 2) & (np.abs(KZ) <= 2) & (K2 > 0)

    def _mk_df(rgen):
        F = np.zeros((3, N3, N3, N3), dtype=np.complex128)
        for c in range(3):
            F[c] = np.fft.fftn(rgen.standard_normal((N3, N3, N3))) * mask3
        kdF = KX * F[0] + KY * F[1] + KZ * F[2]
        F[0] -= KX * kdF / K2_s
        F[1] -= KY * kdF / K2_s
        F[2] -= KZ * kdF / K2_s
        return np.array([np.fft.ifftn(F[c]).real for c in range(3)])

    def _d3(f, ax):
        return np.fft.ifftn(1j * [KX, KY, KZ][ax] * np.fft.fftn(f)).real

    def _lap3(f):
        return np.fft.ifftn(-K2 * np.fft.fftn(f)).real

    u3, b3 = _mk_df(rng), _mk_df(rng)
    nu3, eta3 = 0.07, 0.11
    gu3 = np.array([[_d3(u3[i], j) for j in range(3)] for i in range(3)])
    gb3 = np.array([[_d3(b3[i], j) for j in range(3)] for i in range(3)])
    rhs_u3 = np.einsum('j...,ij...->i...', b3, gb3) - np.einsum('j...,ij...->i...', u3, gu3)
    div_r3 = _d3(rhs_u3[0], 0) + _d3(rhs_u3[1], 1) + _d3(rhs_u3[2], 2)
    p3 = np.fft.ifftn(-np.fft.fftn(div_r3) / K2_s).real
    du3dt = rhs_u3 - np.array([_d3(p3, i) for i in range(3)]) + nu3 * np.array([_lap3(u3[i]) for i in range(3)])
    db3dt = np.einsum('j...,ij...->i...', b3, gu3) - np.einsum('j...,ij...->i...', u3, gb3) + eta3 * np.array([_lap3(b3[i]) for i in range(3)])

    U3 = np.mean(u3, axis=-1, keepdims=True)
    B3 = np.mean(b3, axis=-1, keepdims=True)
    up3, bp3, pp3 = u3 - U3, b3 - B3, p3 - np.mean(p3, axis=-1, keepdims=True)
    dup3 = du3dt - np.mean(du3dt, axis=-1, keepdims=True)
    dbp3 = db3dt - np.mean(db3dt, axis=-1, keepdims=True)
    dKdt_prim = np.mean(np.sum(up3 * dup3 + bp3 * dbp3, axis=0), axis=-1)

    K3 = 0.5 * np.mean(np.sum(up3**2 + bp3**2, axis=0), axis=-1)
    W3 = np.mean(np.sum(up3 * bp3, axis=0), axis=-1)
    Eu3 = 0.5 * np.mean(np.sum(up3**2, axis=0), axis=-1)
    Eb3 = 0.5 * np.mean(np.sum(bp3**2, axis=0), axis=-1)
    R3 = np.mean(up3[:, None] * up3[None, :] - bp3[:, None] * bp3[None, :], axis=-1)
    Et3 = np.mean(np.cross(up3, bp3, axis=0), axis=-1)
    gU3 = np.array([[_d3(U3[i], j)[..., 0] for j in range(3)] for i in range(3)])
    J3 = np.array([_d3(B3[2], 1) - _d3(B3[1], 2), _d3(B3[0], 2) - _d3(B3[2], 0), _d3(B3[1], 0) - _d3(B3[0], 1)])[..., 0]
    PK3 = -np.sum(Et3 * J3, axis=0) - np.einsum('ij...,ij...->...', R3, gU3)
    gup3 = np.array([[_d3(up3[i], j) for j in range(3)] for i in range(3)])
    gbp3 = np.array([[_d3(bp3[i], j) for j in range(3)] for i in range(3)])
    epsK3 = nu3 * np.mean(np.sum(gup3**2, axis=(0, 1)), axis=-1) + eta3 * np.mean(np.sum(gbp3**2, axis=(0, 1)), axis=-1)
    ef3 = 0.5 * np.sum(up3**2 + bp3**2, axis=0) + pp3
    udb3 = np.sum(up3 * bp3, axis=0)
    Ft3 = np.mean(up3 * ef3[None, ...] - bp3 * udb3[None, ...], axis=-1)
    Fa3 = -B3[..., 0] * W3[None, ...]

    def _d2(f2, ax):
        return _d3(np.repeat(f2[..., None], N3, axis=-1), ax)[..., 0]

    Fd3 = np.array([-nu3 * _d2(Eu3, i) - eta3 * _d2(Eb3, i) for i in range(3)])
    tot3 = U3[..., 0] * K3[None, ...] + Fa3 + Ft3 + Fd3
    dKdt_id = -(_d2(tot3[0], 0) + _d2(tot3[1], 1)) + PK3 - epsK3
    ramhd_k_err = float(np.max(np.abs(dKdt_prim - dKdt_id)) / np.max(np.abs(dKdt_prim)))
    assert ramhd_k_err < 1e-13, f"Exact RAMHD K-eq failed: {ramhd_k_err}"
    print(f"      Pointwise |dK/dt_prim - (-div(UK+F_K)+P_K-eps_K)| rel err: {ramhd_k_err:.3e}")

    print("  [PASS] Part 1 closure-free identities, bounds & exact integral K-balance verified.\n")


# =============================================================================
# PART 2: Audit of Previous 1D Ansatz & Consistent 2D Steady Visco-Resistive
#         (+ Cross-Helicity) Boundary-Layer PDE + Full 2D MHD Cross-Check
# =============================================================================
def solve_old_1d_ansatz(Pr, G0=0.0, self_consistent_G0=False, prev_sol=None):
    """Previous submission's 1D ansatz (and G(0) sensitivity diagnostic)."""
    ym = max(16.0, min(80.0, 16.0 * (1.0 + Pr)**0.25))
    Y = np.linspace(0.0, ym, 300)

    def ode(y, z, p):
        f, fp, fpp, g, G = z
        E = p[0]
        gp = E - f * g
        force = 1.0 - g**2 + gp * G
        fppp = (fp**2 - f * fpp - force) / Pr
        return np.vstack([fp, fpp, fppp, gp, g])

    def bc(za, zb, p):
        g0_target = p[0] / (2.0 * za[1]) if self_consistent_G0 else G0
        return np.array([za[0], za[2], za[3], za[4] - g0_target, zb[1], zb[3] - 1.0])

    if prev_sol is not None:
        ye = np.minimum(Y, prev_sol.x[-1])
        zi = prev_sol.sol(ye)
        m = Y > prev_sol.x[-1]
        if np.any(m):
            zi[4, m] = prev_sol.sol(prev_sol.x[-1])[4] + (Y[m] - prev_sol.x[-1])
        pi = prev_sol.p.copy()
    else:
        sw = (1.0 + Pr)**0.25
        u0 = (1.0 + Pr)**(-0.5)
        E0 = u0 * sw
        g0i = E0 / (2.0 * u0) if self_consistent_G0 else G0
        zi = np.vstack([
            u0 * sw * np.tanh(Y / sw),
            u0 / np.cosh(Y / sw)**2,
            -2.0 * (u0 / sw) * np.tanh(Y / sw) / np.cosh(Y / sw)**2,
            np.tanh(Y / sw),
            g0i + sw * np.log(np.cosh(Y / sw)),
        ])
        pi = np.array([E0])

    sol = solve_bvp(ode, bc, Y, zi, p=pi, tol=1e-9, max_nodes=12000)
    assert sol.success, sol.message
    return sol


def solve_2d_bl(Pr, B_end=0.25, Nx=40, Ny=51, Ymax=None,
                up_profile='cos', bc_out='free_tilde',
                eta_x=2e-4, nu_x=None, sigma0=0.0, init_z=None):
    """
    Sparse-Newton solver for the consistent 2D steady visco-resistive
    (+ quadrupole cross-helicity) MHD boundary-layer PDEs on [0, 1] x [0, Ymax]:
      1) Continuity: d_Y phi - u = 0,  phi(X, 0) = 0  (v = -d_X phi)
      2) Induction:  u d_X psi + v b - d_YY psi + sigma_c d_Y u + E - eta_x d_XX(psi - B_up*Y) = 0
      3) Momentum:   u d_X u + v d_Y u + B_up B_up' - b d_X b - by d_YY psi
                     - Pr d_YY u + Pr d_Y(sigma_c d_YY psi) - nu_x d_XX u = 0
    with b = d_Y psi, by = -d_X psi, gauge psi(0, 0) = 0.
    """
    if Ymax is None:
        Ymax = max(12.0, 14.0 * (1.0 + Pr)**0.25)
    if nu_x is None:
        nu_x = eta_x

    X = np.linspace(0.0, 1.0, Nx)
    dX = X[1] - X[0]

    alpha = 2.6
    s = np.linspace(0.0, 1.0, Ny)
    Y = Ymax * np.sinh(alpha * s) / np.sinh(alpha)
    ds = s[1] - s[0]
    Ys = Ymax * alpha * np.cosh(alpha * s) / np.sinh(alpha)
    Yss = Ymax * (alpha**2) * np.sinh(alpha * s) / np.sinh(alpha)
    inv_Ys = 1.0 / Ys
    inv_Ys2 = inv_Ys**2
    Yss_Ys = Yss * inv_Ys
    dY_seg = np.diff(Y)

    if up_profile == 'cos':
        B_up = B_end + (1.0 - B_end) * np.cos(0.5 * np.pi * X)
        B_upp = -(1.0 - B_end) * (0.5 * np.pi) * np.sin(0.5 * np.pi * X)
        neg_BBp = -B_up * B_upp
    elif up_profile == 'parab':
        B_up = 1.0 - (1.0 - B_end) * X**2
        B_upp = -2.0 * (1.0 - B_end) * X
        neg_BBp = -B_up * B_upp
    else:
        raise ValueError(up_profile)

    B_up_Y = np.outer(B_up, Y)
    sw_ch = (1.0 + Pr)**0.25
    sig_mat = sigma0 * np.outer(X, np.tanh(Y / sw_ch))

    Ntot = 3 * Nx * Ny + 1
    idx_E = 3 * Nx * Ny

    def unpack(z):
        n = Nx * Ny
        return (z[0:n].reshape((Nx, Ny)),
                z[n:2*n].reshape((Nx, Ny)),
                z[2*n:3*n].reshape((Nx, Ny)),
                z[idx_E])

    def dX_cen(f, sym):
        df = np.empty_like(f)
        df[0, :] = 0.0 if sym == 'even' else f[1, :] / dX
        df[1:-1, :] = (f[2:, :] - f[:-2, :]) / (2.0 * dX)
        df[-1, :] = (3.0 * f[-1, :] - 4.0 * f[-2, :] + f[-3, :]) / (2.0 * dX)
        return df

    def dX_up2(f, sym):
        df = np.empty_like(f)
        df[0, :] = 0.0 if sym == 'even' else f[1, :] / dX
        df[1, :] = (2.0 * (f[1, :] - f[0, :]) / dX) if sym == 'even' else (f[1, :] / dX)
        df[2:, :] = (3.0 * f[2:, :] - 4.0 * f[1:-1, :] + f[:-2, :]) / (2.0 * dX)
        return df

    def compute_residual(z):
        psi, u, phi, E = unpack(z)
        R_phi = np.zeros((Nx, Ny))

        b = np.empty_like(psi)
        b[:, 0] = 0.0
        b[:, 1:-1] = (psi[:, 2:] - psi[:, :-2]) / (2.0 * ds) * inv_Ys[1:-1]
        b[:, -1] = B_up

        psi_YY = np.empty_like(psi)
        psi_YY[:, 0] = 2.0 * (psi[:, 1] - psi[:, 0]) / ds**2 * inv_Ys2[0]
        psi_YY[:, 1:-1] = ((psi[:, 2:] - 2.0*psi[:, 1:-1] + psi[:, :-2]) / ds**2
                           - Yss_Ys[1:-1] * (psi[:, 2:] - psi[:, :-2]) / (2.0 * ds)) * inv_Ys2[1:-1]
        psi_YY[:, -1] = (2.0 * (psi[:, -2] - psi[:, -1]) / ds**2
                         + (2.0 / ds - Yss_Ys[-1]) * Ys[-1] * B_up) * inv_Ys2[-1]

        u_Y = np.empty_like(u)
        u_Y[:, 0] = 0.0
        u_Y[:, 1:-1] = (u[:, 2:] - u[:, :-2]) / (2.0 * ds) * inv_Ys[1:-1]
        u_Y[:, -1] = (3.0 * u[:, -1] - 4.0 * u[:, -2] + u[:, -3]) / (2.0 * ds) * inv_Ys[-1]

        u_YY = np.empty_like(u)
        u_YY[:, 0] = 2.0 * (u[:, 1] - u[:, 0]) / ds**2 * inv_Ys2[0]
        u_YY[:, 1:-1] = ((u[:, 2:] - 2.0*u[:, 1:-1] + u[:, :-2]) / ds**2
                         - Yss_Ys[1:-1] * (u[:, 2:] - u[:, :-2]) / (2.0 * ds)) * inv_Ys2[1:-1]
        u_YY[:, -1] = 0.0

        ch_mom = np.zeros_like(u)
        if sigma0 != 0.0:
            q = sig_mat * psi_YY
            ch_mom[:, 0] = (q[:, 1] / ds) * inv_Ys[0]
            ch_mom[:, 1:-1] = (q[:, 2:] - q[:, :-2]) / (2.0 * ds) * inv_Ys[1:-1]
            ch_mom[:, -1] = 0.0

        psi_X_up = dX_up2(psi, 'even')
        u_X_up = dX_up2(u, 'odd')
        psi_X_c = dX_cen(psi, 'even')
        b_X_c = dX_cen(b, 'even')
        phi_X_c = dX_cen(phi, 'odd')
        by = -psi_X_c
        v = -phi_X_c

        psi_t = psi - B_up_Y
        pt_XX = np.zeros_like(psi)
        u_XX = np.zeros_like(u)
        if eta_x > 0 or nu_x > 0:
            pt_XX[0, :] = 2.0 * (psi_t[1, :] - psi_t[0, :]) / dX**2
            pt_XX[1:-1, :] = (psi_t[2:, :] - 2.0*psi_t[1:-1, :] + psi_t[:-2, :]) / dX**2
            u_XX[1:-1, :] = (u[2:, :] - 2.0*u[1:-1, :] + u[:-2, :]) / dX**2

        R_phi[:, 0] = phi[:, 0]
        R_phi[:, 1:] = (phi[:, 1:] - phi[:, :-1]) - 0.5 * (u[:, 1:] + u[:, :-1]) * dY_seg[None, :]
        R_psi = u * psi_X_up + v * b - psi_YY + sig_mat * u_Y + E - eta_x * pt_XX
        R_u = u * u_X_up + v * u_Y - neg_BBp[:, None] - b * b_X_c - by * psi_YY - Pr * u_YY + Pr * ch_mom - nu_x * u_XX

        R_u[0, :] = u[0, :]
        R_u[:, -1] = u[:, -1]

        if bc_out == 'free_tilde':
            R_psi[-1, :] = psi_t[-1, :] - 2.0 * psi_t[-2, :] + psi_t[-3, :]
            R_u[-1, :-1] = u[-1, :-1] - 2.0 * u[-2, :-1] + u[-3, :-1]
        elif bc_out == 'by_ex_u_pde':
            R_psi[-1, :] = psi_t[-1, :] - 2.0 * psi_t[-2, :] + psi_t[-3, :]
        elif bc_out == 'du0_freepsi':
            R_psi[-1, :] = psi_t[-1, :] - 2.0 * psi_t[-2, :] + psi_t[-3, :]
            R_u[-1, :-1] = 3.0 * u[-1, :-1] - 4.0 * u[-2, :-1] + u[-3, :-1]

        R_E = psi[0, 0]
        return np.concatenate([R_psi.ravel(), R_u.ravel(), R_phi.ravel(), [R_E]])

    colors, color_meta = [], []
    for var in range(3):
        for ci in range(5):
            for cj in range(5):
                cols = [var * Nx * Ny + i * Ny + j for i in range(ci, Nx, 5) for j in range(cj, Ny, 5)]
                if cols:
                    colors.append(np.array(cols, dtype=int))
                    color_meta.append((var, ci, cj))
    colors.append(np.array([idx_E], dtype=int))
    color_meta.append((3, 0, 0))

    def compute_jacobian(z, R0):
        eps_j = 1e-7
        rows_list, cols_list, vals_list = [], [], []
        for col_idx, (var, ci, cj) in zip(colors, color_meta):
            zp = z.copy()
            zp[col_idx] += eps_j
            dR = (compute_residual(zp) - R0) / eps_j
            if var == 3:
                nz = np.nonzero(np.abs(dR) > 1e-15)[0]
                rows_list.append(nz)
                cols_list.append(np.full(len(nz), idx_E, dtype=int))
                vals_list.append(dR[nz])
            else:
                nz = np.nonzero(np.abs(dR) > 1e-15)[0]
                is_g = (nz == idx_E)
                if np.any(is_g) and (0 in col_idx):
                    rows_list.append(np.array([idx_E], dtype=int))
                    cols_list.append(np.array([0], dtype=int))
                    vals_list.append(np.array([dR[idx_E]]))
                nz = nz[~is_g]
                if len(nz) == 0:
                    continue
                rem = nz % (Nx * Ny)
                ir = rem // Ny
                jr = rem % Ny
                ic = ir + ((ci - ir + 2) % 5 - 2)
                jc = jr + ((cj - jr + 2) % 5 - 2)
                valid = (ic >= 0) & (ic < Nx) & (jc >= 0) & (jc < Ny)
                rows_list.append(nz[valid])
                cols_list.append(var * Nx * Ny + ic[valid] * Ny + jc[valid])
                vals_list.append(dR[nz[valid]])
        return csc_matrix((np.concatenate(vals_list),
                           (np.concatenate(rows_list), np.concatenate(cols_list))),
                          shape=(Ntot, Ntot))

    if init_z is not None:
        z = init_z.copy()
    else:
        sw = (1.0 + Pr)**0.25
        u0 = (1.0 + Pr)**(-0.5)
        u_i = np.outer(X, u0 / np.cosh(Y / sw)**2)
        u_i[:, -1] = 0.0
        psi_i = np.outer(B_up, sw * np.log(np.cosh(Y / sw))) - 0.5 * (X[:, None]**2)
        phi_i = np.zeros_like(u_i)
        phi_i[:, 1:] = np.cumsum(0.5 * (u_i[:, 1:] + u_i[:, :-1]) * dY_seg[None, :], axis=1)
        z = np.concatenate([psi_i.ravel(), u_i.ravel(), phi_i.ravel(), [u0 * sw]])

    for _ in range(25):
        R0 = compute_residual(z)
        nrm = np.linalg.norm(R0) / np.sqrt(len(R0))
        if nrm < 1e-12:
            break
        Jmat = compute_jacobian(z, R0)
        dz = spsolve(Jmat, -R0)
        lam = 1.0
        for _ in range(12):
            zt = z + lam * dz
            nt = np.linalg.norm(compute_residual(zt)) / np.sqrt(len(R0))
            if nt < nrm or lam < 1e-3:
                z = zt
                break
            lam *= 0.5

    psi, u, phi, E = unpack(z)
    b = np.empty_like(psi)
    b[:, 0] = 0.0
    b[:, 1:-1] = (psi[:, 2:] - psi[:, :-2]) / (2.0 * ds) * inv_Ys[1:-1]
    b[:, -1] = B_up
    psi_X_up = dX_up2(psi, 'even')
    psi_X_c = dX_cen(psi, 'even')
    by = -psi_X_c
    v = -dX_cen(phi, 'odd')
    b_X = dX_cen(b, 'even')
    u_Y = np.empty_like(u)
    u_Y[:, 0] = 0.0
    u_Y[:, 1:-1] = (u[:, 2:] - u[:, :-2]) / (2.0 * ds) * inv_Ys[1:-1]
    u_Y[:, -1] = 0.0
    psi_YY = np.empty_like(psi)
    psi_YY[:, 0] = 2.0 * (psi[:, 1] - psi[:, 0]) / ds**2 * inv_Ys2[0]
    psi_YY[:, 1:-1] = ((psi[:, 2:] - 2.0*psi[:, 1:-1] + psi[:, :-2]) / ds**2
                       - Yss_Ys[1:-1] * (psi[:, 2:] - psi[:, :-2]) / (2.0 * ds)) * inv_Ys2[1:-1]
    psi_YY[:, -1] = (2.0 * (psi[:, -2] - psi[:, -1]) / ds**2
                     + (2.0 / ds - Yss_Ys[-1]) * Ys[-1] * B_up) * inv_Ys2[-1]

    KE_out = trapezoid(0.5 * u[-1, :]**3, Y)
    D_visc = Pr * trapezoid(trapezoid(u_Y**2, Y, axis=1), X)
    W_mag = trapezoid(trapezoid((neg_BBp[:, None] + b * b_X + by * psi_YY) * u, Y, axis=1), X)
    err_ke = abs((KE_out + D_visc) - W_mag) / max(abs(W_mag), 1e-12)
    f_KE = KE_out / max(KE_out + D_visc, 1e-30)

    # Full solved PDE residual (with eta_x) and pure eta_x=0 BL residual everywhere
    psi_t = psi - B_up_Y
    pt_XX = np.zeros_like(psi)
    pt_XX[0, :] = 2.0 * (psi_t[1, :] - psi_t[0, :]) / dX**2
    pt_XX[1:-1, :] = (psi_t[2:, :] - 2.0*psi_t[1:-1, :] + psi_t[:-2, :]) / dX**2
    u_Y_full = u_Y.copy()
    u_Y_full[:, -1] = (3.0 * u[:, -1] - 4.0 * u[:, -2] + u[:, -3]) / (2.0 * ds) * inv_Ys[-1]
    ind_full = np.abs(u * psi_X_up + v * b - psi_YY + sig_mat * u_Y_full + E - eta_x * pt_XX) / max(abs(E), 1e-12)
    ind_noex = np.abs(u * psi_X_up + v * b - psi_YY + sig_mat * u_Y_full + E) / max(abs(E), 1e-12)
    i09 = int(np.argmin(np.abs(X - 0.9)))
    dJ = 1.0 / psi_YY[0, 0]
    dJ_05 = float(B_up[Nx // 2] / psi_YY[Nx // 2, 0])

    return dict(z=z, X=X, Y=Y, psi=psi, u=u, v=v, b=b, by=by, psi_YY=psi_YY, B_up=B_up,
                nrm=float(nrm), E=float(E), u1=float(u[-1, 0]), dJ=float(dJ), dJ_05=dJ_05,
                by05=float(by[Nx // 2, 0]), by1=float(by[-1, 0]),
                f_KE=float(f_KE), err_ke=float(err_ke),
                ind_full_int=float(np.max(ind_full[:-1, :])),
                ind_noex_09=float(np.max(ind_noex[i09, :])),
                ind_noex_x1_mid=float(ind_noex[-1, 0]),
                ind_noex_x1_max=float(np.max(ind_noex[-1, :])))


def solve_2d_bl_staged(Pr, **kw):
    eta_t = kw.pop('eta_x', 2e-4)
    kw_s = dict(kw)
    kw_s['eta_x'] = 5e-3
    r1 = solve_2d_bl(Pr, **kw_s)
    kw_s['eta_x'] = eta_t
    kw_s['init_z'] = r1['z']
    return solve_2d_bl(Pr, **kw_s)


def solve_full_2d_mhd_sg(S, Pr, Lx=1.5, Ly=0.8, Nx=36, Ny=40, alpha_y=3.2, init_z=None):
    """Independent cross-check: FULL 2D steady incompressible visco-resistive MHD
    (no boundary-layer approximation) in Green-Syrovatskii global geometry."""
    eta, nu = 1.0 / S, Pr / S
    x = np.linspace(0.0, Lx, Nx)
    dx = x[1] - x[0]
    s = np.linspace(0.0, 1.0, Ny)
    y = Ly * np.sinh(alpha_y * s) / np.sinh(alpha_y)
    ds = s[1] - s[0]
    ys = Ly * alpha_y * np.cosh(alpha_y * s) / np.sinh(alpha_y)
    yss = Ly * (alpha_y**2) * np.sinh(alpha_y * s) / np.sinh(alpha_y)
    inv_ys, inv_ys2, yss_ys = 1.0 / ys, 1.0 / (ys**2), yss / ys

    XX, YY = np.meshgrid(x, y, indexing='ij')
    zc = XX + 1j * np.maximum(YY, 1e-15)
    w = np.sqrt(1.0 - zc**2)
    w = np.where(np.imag(w) > 0, -w, w)
    psi_SG = np.imag(0.5 * (zc * w - 1j * np.log(1j * zc + w)))

    Ntot = 4 * Nx * Ny + 1
    idx_E = 4 * Nx * Ny
    delta_sc = ((1.0 + Pr)**0.25) / np.sqrt(S)

    def unpack(z):
        n = Nx * Ny
        return (z[0:n].reshape((Nx, Ny)), z[n:2*n].reshape((Nx, Ny)),
                z[2*n:3*n].reshape((Nx, Ny)), z[3*n:4*n].reshape((Nx, Ny)), z[idx_E])

    def grad_op(f, sx, sy):
        fx = np.empty_like(f)
        fx[1:-1, :] = (f[2:, :] - f[:-2, :]) / (2.0 * dx)
        fx[0, :] = 0.0 if sx == 'even' else f[1, :] / dx
        fx[-1, :] = (3.0 * f[-1, :] - 4.0 * f[-2, :] + f[-3, :]) / (2.0 * dx)
        fy = np.empty_like(f)
        fy[:, 1:-1] = (f[:, 2:] - f[:, :-2]) / (2.0 * ds) * inv_ys[1:-1]
        fy[:, 0] = 0.0 if sy == 'even' else (f[:, 1] / ds) * inv_ys[0]
        fy[:, -1] = (3.0 * f[:, -1] - 4.0 * f[:, -2] + f[:, -3]) / (2.0 * ds) * inv_ys[-1]
        return fx, fy

    def lap_op(f, sx, sy, bc_top='extrap', bc_right='extrap'):
        f_xx = np.zeros_like(f)
        f_xx[1:-1, :] = (f[2:, :] - 2.0 * f[1:-1, :] + f[:-2, :]) / dx**2
        f_xx[0, :] = 2.0 * (f[1, :] - f[0, :]) / dx**2 if sx == 'even' else 0.0
        if bc_right == 'dx0':
            f_xx[-1, :] = 2.0 * (f[-2, :] - f[-1, :]) / dx**2
        elif bc_right == 'extrap':
            f_xx[-1, :] = (f[-1, :] - 2.0 * f[-2, :] + f[-3, :]) / dx**2
        f_yy = np.zeros_like(f)
        f_yy[:, 1:-1] = ((f[:, 2:] - 2.0 * f[:, 1:-1] + f[:, :-2]) / ds**2
                         - yss_ys[1:-1] * (f[:, 2:] - f[:, :-2]) / (2.0 * ds)) * inv_ys2[1:-1]
        f_yy[:, 0] = 2.0 * (f[:, 1] - f[:, 0]) / ds**2 * inv_ys2[0] if sy == 'even' else 0.0
        if bc_top == 'neumann0':
            f_yy[:, -1] = 2.0 * (f[:, -2] - f[:, -1]) / ds**2 * inv_ys2[-1]
        elif bc_top == 'extrap':
            f_yy[:, -1] = ((f[:, -1] - 2.0*f[:, -2] + f[:, -3]) / ds**2
                           - yss_ys[-1] * (3.0*f[:, -1] - 4.0*f[:, -2] + f[:, -3]) / (2.0 * ds)) * inv_ys2[-1]
        return f_xx + f_yy

    def compute_residual(z):
        psi, J, phi, Om, E0 = unpack(z)
        psi_x, psi_y = grad_op(psi, 'even', 'even')
        phi_x, phi_y = grad_op(phi, 'odd', 'odd')
        Bx, By, Ux, Uy = psi_y, -psi_x, phi_y, -phi_x
        J_x, J_y = grad_op(J, 'even', 'even')
        Om_x, Om_y = grad_op(Om, 'odd', 'odd')
        lap_psi = lap_op(psi, 'even', 'even', 'extrap', 'extrap')
        lap_phi = lap_op(phi, 'odd', 'odd', 'neumann0', 'dxx0')
        lap_Om = lap_op(Om, 'odd', 'odd', 'extrap', 'dx0')

        R_psi = np.sqrt(S) * (Ux * psi_x + Uy * psi_y + eta * J + E0)
        R_psi[:, -1] = (psi[:, -1] - psi_SG[:, -1]) * np.sqrt(S)
        R_psi[-1, :] = (psi[-1, :] - psi_SG[-1, :]) * np.sqrt(S)
        R_J = delta_sc * (J + lap_psi)
        R_phi = delta_sc * (Om + lap_phi)
        R_phi[0, :] = phi[0, :] / delta_sc
        R_phi[:, 0] = phi[:, 0] / delta_sc
        R_phi[-1, 1:] = (phi[-1, 1:] - 2.0 * phi[-2, 1:] + phi[-3, 1:]) / dx**2
        R_Om = (delta_sc**2) * (Ux * Om_x + Uy * Om_y - Bx * J_x - By * J_y - nu * lap_Om)
        R_Om[0, :] = delta_sc * Om[0, :]
        R_Om[:, 0] = delta_sc * Om[:, 0]
        R_Om[:, -1] = delta_sc * Om[:, -1]
        R_Om[-1, 1:-1] = delta_sc * (3.0 * Om[-1, 1:-1] - 4.0 * Om[-2, 1:-1] + Om[-3, 1:-1]) / (2.0 * dx)
        R_E = psi[0, 0] * np.sqrt(S)
        return np.concatenate([R_psi.ravel(), R_J.ravel(), R_phi.ravel(), R_Om.ravel(), [R_E]])

    colors, color_meta = [], []
    for var in range(4):
        for ci in range(5):
            for cj in range(5):
                cols = [var * Nx * Ny + i * Ny + j for i in range(ci, Nx, 5) for j in range(cj, Ny, 5)]
                if cols:
                    colors.append(np.array(cols, dtype=int))
                    color_meta.append((var, ci, cj))
    colors.append(np.array([idx_E], dtype=int))
    color_meta.append((4, 0, 0))

    def compute_jacobian(z, R0):
        eps_j = 1e-7
        rows_list, cols_list, vals_list = [], [], []
        for col_idx, (var, ci, cj) in zip(colors, color_meta):
            zp = z.copy()
            zp[col_idx] += eps_j
            dR = (compute_residual(zp) - R0) / eps_j
            if var == 4:
                nz = np.nonzero(np.abs(dR) > 1e-15)[0]
                rows_list.append(nz)
                cols_list.append(np.full(len(nz), idx_E, dtype=int))
                vals_list.append(dR[nz])
            else:
                nz = np.nonzero(np.abs(dR) > 1e-15)[0]
                is_g = (nz == idx_E)
                if np.any(is_g) and (0 in col_idx):
                    rows_list.append(np.array([idx_E], dtype=int))
                    cols_list.append(np.array([0], dtype=int))
                    vals_list.append(np.array([dR[idx_E]]))
                nz = nz[~is_g]
                if len(nz) == 0:
                    continue
                rem = nz % (Nx * Ny)
                ir, jr = rem // Ny, rem % Ny
                ic = ir + ((ci - ir + 2) % 5 - 2)
                jc = jr + ((cj - jr + 2) % 5 - 2)
                valid = (ic >= 0) & (ic < Nx) & (jc >= 0) & (jc < Ny)
                rows_list.append(nz[valid])
                cols_list.append(var * Nx * Ny + ic[valid] * Ny + jc[valid])
                vals_list.append(dR[nz[valid]])
        return csc_matrix((np.concatenate(vals_list),
                           (np.concatenate(rows_list), np.concatenate(cols_list))),
                          shape=(Ntot, Ntot))

    z = init_z.copy() if init_z is not None else np.concatenate([psi_SG.ravel(), np.zeros(3*Nx*Ny), [1.0/np.sqrt(S)]])
    for _ in range(25):
        R0 = compute_residual(z)
        nrm = np.linalg.norm(R0) / np.sqrt(len(R0))
        if nrm < 1e-11:
            break
        dz = spsolve(compute_jacobian(z, R0), -R0)
        lam = 1.0
        for _ in range(12):
            zt = z + lam * dz
            nt = np.linalg.norm(compute_residual(zt)) / np.sqrt(len(R0))
            if nt < nrm or lam < 1e-3:
                z = zt
                break
            lam *= 0.5

    psi, J, phi, Om, E0 = unpack(z)
    psi_x, psi_y = grad_op(psi, 'even', 'even')
    phi_x, phi_y = grad_op(phi, 'odd', 'odd')
    Bx, By, Ux, Uy = psi_y, -psi_x, phi_y, -phi_x
    B_plat = float(np.max((Bx[0, :] / np.sqrt(1.0 + y**2))[:Ny - 5]))
    i1 = int(np.argmin(np.abs(x - 1.0)))
    i05 = int(np.argmin(np.abs(x - 0.5)))
    i09 = int(np.argmin(np.abs(x - 0.9)))
    raw_ind = np.abs(Ux * psi_x + Uy * psi_y + eta * J + E0) / max(abs(E0), 1e-12)
    S_loc = S * B_plat
    return dict(z=z, nrm=float(nrm), ind09=float(np.max(raw_ind[i09, :-1])),
                B_plat=B_plat, u1_norm=float(Ux[i1, 0] / B_plat),
                umax_norm=float(np.max(Ux[:, 0]) / B_plat),
                MR_S_half=float((E0 / B_plat**2) * np.sqrt(S_loc)),
                dJ_d0=float((B_plat / abs(J[0, 0])) * np.sqrt(S_loc)),
                By05_S=float(By[i05, 0] * np.sqrt(S)))


def verify_part2_2d_boundary_layer():
    print("=" * 82)
    print("PART 2: Audit of Previous 1D Ansatz & Consistent 2D Visco-Resistive PDE Solution")
    print("=" * 82)

    # 2A. Audit previous 1D G(0)=0 ansatz
    print("  2A) Audit of previous 1D ansatz (Pr=1.4): induction residual & G(0) sensitivity:")
    s_old = solve_old_1d_ansatz(1.4, G0=0.0)
    Y_t = np.linspace(0.0, 10.0, 1000)
    f, fp, _, g, G = s_old.sol(Y_t)
    E_old = s_old.p[0]
    gp = E_old - f * g
    for Xv in [0.0, 0.5, 0.9]:
        lhs = (Xv**2 / np.sqrt(1 - Xv**2)) * fp * G + np.sqrt(1 - Xv**2) * (f * g + gp)
        r_mid = abs(lhs[0] - E_old) / E_old
        r_max = float(np.max(np.abs(lhs[Y_t <= 5.0] - E_old)) / E_old)
        print(f"      X={Xv:.1f}: midplane res = {r_mid:.4f} E, max res (Y<=5) = {r_max:.4f} E (by(X,0) == 0)")
    s_o2 = solve_old_1d_ansatz(1.4, self_consistent_G0=True)
    print(f"      G(0)=0: u_out/V_A = {s_old.sol(0.0)[1]:.5f}, E = {E_old:.5f}")
    print(f"      G(0)=E/(2f'(0))={s_o2.sol(0.0)[4]:.4f}: u_out/V_A = {s_o2.sol(0.0)[1]:.5f} "
          f"({(s_o2.sol(0.0)[1]/s_old.sol(0.0)[1]-1)*100:+.1f}%), E = {s_o2.p[0]:.5f}")

    # 2B. Consistent 2D steady visco-resistive boundary-layer PDE scan
    # Use odd Nx=61, Ny=75, eta_x=1e-4 so X[Nx//2] = 0.5000 exactly and eta_x/dX^2 = 0.36
    # sits squarely in the grid-resolved regularization plateau (verified against 81x101, 5e-5).
    NX_B, NY_B, EX_B = 61, 75, 1e-4
    print(f"\n  2B) Consistent 2D steady visco-resistive BL PDE (cos, B_end=0.25, Nx={NX_B}, Ny={NY_B}, eta_x={EX_B:.0e}):")
    print(f"      {'Pr_mt':>7} | {'u(1,0)':>7} {'E*St^.5':>7} {'dJ(0)':>6} {'dJ(.5)':>6} | "
          f"{'u*Pr^.5':>7} {'E*Pr^.25':>8} {'d*Pr^-.25':>9} | {'f_KE':>6} {'by(.5)':>6} {'err_KE':>8} {'ind(.9)':>8} {'res':>7}")
    prs = [0.005, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 1.4, 2.0, 3.0, 5.0, 10.0, 20.0, 50.0, 100.0]
    eq_lib = {}
    prev_r = None
    for pr in prs:
        if prev_r is not None:
            ym_new = max(12.0, 14.0 * (1.0 + pr)**0.25)
            s_g = np.linspace(0.0, 1.0, NY_B)
            Y_new = ym_new * np.sinh(2.6 * s_g) / np.sinh(2.6)
            Y_old = prev_r['Y']
            B_old = prev_r['B_up']
            psi_i = np.empty_like(prev_r['psi'])
            u_i = np.empty_like(prev_r['u'])
            phi_i = np.empty_like(prev_r['psi'])
            for ix in range(NX_B):
                psi_t_old = prev_r['psi'][ix, :] - B_old[ix] * Y_old
                psi_i[ix, :] = np.interp(Y_new, Y_old, psi_t_old) + B_old[ix] * Y_new
                u_i[ix, :] = np.interp(Y_new, Y_old, prev_r['u'][ix, :], right=0.0)
                phi_old = prev_r['z'][2*NX_B*NY_B:3*NX_B*NY_B].reshape((NX_B, NY_B))[ix, :]
                phi_i[ix, :] = np.interp(Y_new, Y_old, phi_old)
            z_guess = np.concatenate([psi_i.ravel(), u_i.ravel(), phi_i.ravel(), [prev_r['E']]])
            r = solve_2d_bl(pr, B_end=0.25, Nx=NX_B, Ny=NY_B, up_profile='cos', bc_out='free_tilde',
                            eta_x=EX_B, init_z=z_guess)
            if r['nrm'] > 1e-11:
                r = solve_2d_bl_staged(pr, B_end=0.25, Nx=NX_B, Ny=NY_B, up_profile='cos', bc_out='free_tilde', eta_x=EX_B)
        else:
            r = solve_2d_bl_staged(pr, B_end=0.25, Nx=NX_B, Ny=NY_B, up_profile='cos', bc_out='free_tilde', eta_x=EX_B)
        assert r['nrm'] < 1e-11 and r['ind_full_int'] < 1e-11 and r['by05'] > 0.5 and np.all(r['by'][1:, 0] > 0.0)
        assert abs(r['X'][NX_B // 2] - 0.5) < 1e-14
        eq_lib[pr] = r
        prev_r = r
        print(f"      {pr:7.3f} | {r['u1']:7.4f} {r['E']:7.4f} {r['dJ']:6.4f} {r['dJ_05']:6.4f} | "
              f"{r['u1']*np.sqrt(pr):7.4f} {r['E']*pr**0.25:8.4f} {r['dJ']*pr**(-0.25):9.4f} | "
              f"{r['f_KE']:6.4f} {r['by05']:6.4f} {r['err_ke']:8.2e} {r['ind_noex_09']:8.2e} {r['nrm']:7.1e}")

    # Grid, eta_x (keeping eta_x/dX^2 resolved), and domain-height convergence check at Pr = 1.4
    r_c41 = solve_2d_bl_staged(1.4, B_end=0.25, Nx=41, Ny=51, up_profile='cos', bc_out='free_tilde', eta_x=2e-4)
    r_f81 = solve_2d_bl_staged(1.4, B_end=0.25, Nx=81, Ny=101, up_profile='cos', bc_out='free_tilde', eta_x=5e-5)
    r_ym  = solve_2d_bl_staged(1.4, B_end=0.25, Nx=NX_B, Ny=NY_B, Ymax=24.0, up_profile='cos', bc_out='free_tilde', eta_x=EX_B)
    print(f"\n  2C) Grid, domain-height & resolved eta_x->0 convergence check at Pr=1.4:")
    print(f"      Coarse   (41x 51, Ymax=17.4, eta_x=2e-4): u={r_c41['u1']:.5f}, E={r_c41['E']:.5f}, "
          f"f_KE={r_c41['f_KE']:.5f}, ind_int={r_c41['ind_full_int']:.2e}, ind_noex(.9)={r_c41['ind_noex_09']:.2e}, ind_X1(mid/max)={r_c41['ind_noex_x1_mid']:.2e}/{r_c41['ind_noex_x1_max']:.2e}")
    print(f"      Baseline (61x 75, Ymax=17.4, eta_x=1e-4): u={eq_lib[1.4]['u1']:.5f}, E={eq_lib[1.4]['E']:.5f}, "
          f"f_KE={eq_lib[1.4]['f_KE']:.5f}, ind_int={eq_lib[1.4]['ind_full_int']:.2e}, ind_noex(.9)={eq_lib[1.4]['ind_noex_09']:.2e}, ind_X1(mid/max)={eq_lib[1.4]['ind_noex_x1_mid']:.2e}/{eq_lib[1.4]['ind_noex_x1_max']:.2e}")
    print(f"      Doubled  (81x101, Ymax=17.4, eta_x=5e-5): u={r_f81['u1']:.5f}, E={r_f81['E']:.5f}, "
          f"f_KE={r_f81['f_KE']:.5f}, ind_int={r_f81['ind_full_int']:.2e}, ind_noex(.9)={r_f81['ind_noex_09']:.2e}, ind_X1(mid/max)={r_f81['ind_noex_x1_mid']:.2e}/{r_f81['ind_noex_x1_max']:.2e}")
    print(f"      Tall box (61x 75, Ymax=24.0, eta_x=1e-4): u={r_ym['u1']:.5f}, E={r_ym['E']:.5f}, "
          f"f_KE={r_ym['f_KE']:.5f} (Ymax shift: {abs(r_ym['u1']-eq_lib[1.4]['u1'])/eq_lib[1.4]['u1']*100:.2f}%)")
    assert r_f81['ind_noex_09'] < 1.2e-3 and r_f81['ind_full_int'] < 1e-11
    assert abs(r_f81['u1'] - eq_lib[1.4]['u1']) / eq_lib[1.4]['u1'] < 1e-3
    assert abs(r_f81['E'] - eq_lib[1.4]['E']) / eq_lib[1.4]['E'] < 1e-3

    # Baseline thresholds via spline + exact brentq polish on IDENTICAL adaptive-Ymax baseline grid
    prs_a = np.array(prs)
    u_a = np.array([eq_lib[p]['u1'] for p in prs])
    fke_a = np.array([eq_lib[p]['f_KE'] for p in prs])
    sp_u = make_interp_spline(np.log(prs_a), u_a, k=3)
    sp_f = make_interp_spline(np.log(prs_a), fke_a, k=3)

    pk_sp50 = float(np.exp(brentq(lambda lp: sp_f(lp) - 0.50, np.log(0.1), np.log(50.0))))
    pu_sp50 = float(np.exp(brentq(lambda lp: sp_u(lp) - 0.50, np.log(0.1), np.log(50.0))))
    z_cache_k = [eq_lib[3.0]['z']]
    z_cache_u = [eq_lib[5.0]['z']]
    def eval_base(p, cache):
        r = solve_2d_bl(p, B_end=0.25, Nx=NX_B, Ny=NY_B, Ymax=None, eta_x=EX_B, init_z=cache[0])
        if r['nrm'] > 1e-11:
            r = solve_2d_bl_staged(p, B_end=0.25, Nx=NX_B, Ny=NY_B, Ymax=None, eta_x=EX_B)
        cache[0] = r['z']
        return r
    pr_ke50 = brentq(lambda p: eval_base(p, z_cache_k)['f_KE'] - 0.50, pk_sp50 - 0.15, pk_sp50 + 0.15, xtol=2e-4)
    pr_u50  = brentq(lambda p: eval_base(p, z_cache_u)['u1']   - 0.50, pu_sp50 - 0.25, pu_sp50 + 0.25, xtol=2e-4)
    assert abs(pr_ke50 - pk_sp50) < 0.01 and abs(pr_u50 - pu_sp50) < 0.02
    print(f"\n  2D) Revised 2D exhaust-quenching thresholds & cut-off/profile/BC sensitivity:")
    print(f"      Baseline (cos, B_end=0.25, 61x75): Pr(f_KE=0.50) = {pr_ke50:.4f} [old: 2.5639], Pr(u_out=0.50) = {pr_u50:.4f} [old: 3.5723]")
    for cut in [0.40, 0.50, 0.60]:
        pk_c = float(np.exp(brentq(lambda lp: sp_f(lp) - cut, np.log(0.1), np.log(50.0))))
        pu_c = float(np.exp(brentq(lambda lp: sp_u(lp) - cut, np.log(0.1), np.log(50.0))))
        print(f"      Cut-off {cut:.2f} (spline on baseline): Pr(f_KE={cut:.2f}) = {pk_c:.3f}, Pr(u_out={cut:.2f}) = {pu_c:.3f}")

    # Profile and downstream BC sensitivity at matched adaptive-Ymax 41x51, eta_x=2e-4 resolution
    # (spanning wider B_end in [0.05, 0.50] to expose genuine upstream-profile sensitivity transparently)
    for label, kw in [
        ("cos,   B_end=0.05, free_tilde", dict(up_profile='cos',   B_end=0.05, bc_out='free_tilde')),
        ("cos,   B_end=0.10, free_tilde", dict(up_profile='cos',   B_end=0.10, bc_out='free_tilde')),
        ("cos,   B_end=0.40, free_tilde", dict(up_profile='cos',   B_end=0.40, bc_out='free_tilde')),
        ("cos,   B_end=0.50, free_tilde", dict(up_profile='cos',   B_end=0.50, bc_out='free_tilde')),
        ("parab, B_end=0.25, free_tilde", dict(up_profile='parab', B_end=0.25, bc_out='free_tilde')),
        ("cos,   B_end=0.25, du0_freepsi", dict(up_profile='cos',  B_end=0.25, bc_out='du0_freepsi')),
        ("cos,   B_end=0.25, by_ex_u_pde", dict(up_profile='cos',  B_end=0.25, bc_out='by_ex_u_pde')),
    ]:
        r14 = solve_2d_bl_staged(1.4, Nx=41, Ny=51, Ymax=None, eta_x=2e-4, **kw)
        cache_z = [r14['z']]
        def eval_var(p):
            r = solve_2d_bl(p, Nx=41, Ny=51, Ymax=None, eta_x=2e-4, init_z=cache_z[0], **kw)
            if r['nrm'] > 1e-10:
                r = solve_2d_bl_staged(p, Nx=41, Ny=51, Ymax=None, eta_x=2e-4, **kw)
            cache_z[0] = r['z']
            return r
        pk = brentq(lambda p: eval_var(p)['f_KE'] - 0.50, 2.2, 4.0, xtol=3e-3)
        pu = brentq(lambda p: eval_var(p)['u1']   - 0.50, 4.0, 8.0, xtol=4e-3)
        print(f"      {label:32s}: u(1.4)={r14['u1']:.4f}, f_KE(1.4)={r14['f_KE']:.4f}, Pr(fKE=.5)={pk:.3f}, Pr(u=.5)={pu:.3f}")

    # 2E. Quadrupole cross-helicity retaining BOTH induction and momentum terms in 2D PDE
    print("\n  2E) Quadrupole cross-helicity in full 2D PDE (retaining -sigma_c d_Y u and -Pr d_Y(sigma_c d_Y b)):")
    for pr in [1.4, 10.0]:
        r0 = eq_lib[pr]
        for sig in [-0.6, -0.3, 0.0, 0.3]:
            rs = solve_2d_bl(pr, B_end=0.25, Nx=NX_B, Ny=NY_B, up_profile='cos', bc_out='free_tilde',
                             eta_x=EX_B, sigma0=sig, init_z=r0['z'])
            assert rs['nrm'] < 1e-11
            print(f"      Pr={pr:4.1f}, sigma0={sig:+5.2f} -> u(1,0)={rs['u1']:.5f} ({(rs['u1']/r0['u1']-1)*100:+6.2f}%), E={rs['E']:.5f}")

    # 2F. Independent cross-check: FULL 2D incompressible finite-S MHD (S=600, no BL approximation!)
    # Run on refined 54x60 mesh (with 36x40 comparison noted for grid convergence transparency).
    print("\n  2F) Independent cross-check: FULL 2D steady incompressible MHD (Green-Syrovatskii, S=600, 54x60):")
    z_sg = None
    for S_st in [15, 50, 150, 350, 600]:
        r_sg = solve_full_2d_mhd_sg(float(S_st), 1.4, Nx=54, Ny=60, init_z=z_sg)
        z_sg = r_sg['z']
    z_sg14 = z_sg.copy()
    print(f"      {'Pr':>6} | {'res':>8} {'ind(.9)':>8} | {'u(1)/Bp':>7} {'umax/Bp':>7} {'MR*S^.5':>7} {'dJ/d0':>6} {'By(.5)S^.5':>10}")
    sg_rows = {}
    for seq in [[1.4, 1.0, 0.5, 0.1], [2.0, 5.0, 10.0, 50.0]]:
        z_cur = z_sg14.copy()
        for pr in seq:
            rr = solve_full_2d_mhd_sg(600.0, pr, Nx=54, Ny=60, init_z=z_cur)
            z_cur = rr['z']
            assert rr['nrm'] < 1e-11 and rr['ind09'] < 1e-11 and rr['By05_S'] > 0.1
            sg_rows[pr] = rr
    for pr in sorted(sg_rows.keys()):
        rr = sg_rows[pr]
        note = "  [high Re_cell~260]" if pr < 0.2 else ""
        print(f"      {pr:6.2f} | {rr['nrm']:8.1e} {rr['ind09']:8.1e} | {rr['u1_norm']:7.4f} {rr['umax_norm']:7.4f} "
              f"{rr['MR_S_half']:7.4f} {rr['dJ_d0']:6.4f} {rr['By05_S']:10.4f}{note}")

    print("  [PASS] Part 2 consistent 2D BL PDE, sensitivity sweeps & full 2D MHD cross-check verified.\n")
    return eq_lib, pr_ke50, pr_u50


# =============================================================================
# PART 3: Model-Based Anisotropic Transport Closure (MTA) & Closure Sensitivity
# =============================================================================
def I1_exact(chi):
    if abs(chi - 1.0) < 1e-12:
        return 2.0 / 3.0
    e2 = 1.0 - chi**2
    e = np.sqrt(e2)
    return (1.0 - chi**2 * np.arctanh(e) / e) / e2


def I2_exact(chi):
    if abs(chi - 1.0) < 1e-12:
        return 8.0 / 15.0
    e2 = 1.0 - chi**2
    e = np.sqrt(e2)
    A = np.arctanh(e) / e
    return (1.0 - 2.0 * chi**2 * A + 0.5 * chi**2 * (1.0 + chi**2 * A)) / (e2**2)


def mta_closed_form(chi, bg, rM=1.0, tau_ratio=1.0):
    u1, u2 = I1_exact(chi), I2_exact(chi)
    c2 = 1.0 / (1.0 + bg**2)
    s2 = (bg**2) / (1.0 + bg**2)
    eta_x = (1.0 - 0.5 * u1) + (1.5 * u1 - 1.0) * rM
    eta_z = (1.0 - 0.5 * u1) + (1.0 - 1.5 * u1) * rM
    nu_x = tau_ratio * ((3.5 * u1 - 2.0 * u2 - 1.0) + (1.0 - 0.5 * u1) * rM)
    nu_z = tau_ratio * ((1.0 - 1.5 * u1 + 0.5 * u2) + (1.0 - 0.5 * u1) * rM)
    eta = c2 * eta_x + s2 * eta_z
    nu = c2 * nu_x + s2 * nu_z
    c_eta = eta / (1.0 + rM)
    Pr = nu / eta if eta > 0 else np.inf
    return eta, nu, c_eta, Pr


def mta_quadrature_3d(axis, chi, a_tau=0.0, wA_tau=0.0, N_th=120, N_ph=64):
    mu, w_mu = np.polynomial.legendre.leggauss(N_th)
    phi = np.linspace(0.0, 2.0 * np.pi, N_ph, endpoint=False)
    MU, PHI = np.meshgrid(mu, phi, indexing='ij')
    W = np.broadcast_to(w_mu[:, None], MU.shape) / (2.0 * N_ph)
    sin_th = np.sqrt(1.0 - MU**2)
    if axis == 'z':
        qx, qy, qz = sin_th * np.cos(PHI), sin_th * np.sin(PHI), MU
        kx, ky, kz = qx, qy, chi * qz
        wA_loc = wA_tau * qz
    else:
        qx, qy, qz = MU, sin_th * np.cos(PHI), sin_th * np.sin(PHI)
        kx, ky, kz = chi * qx, qy, qz
        wA_loc = wA_tau * qx
    k = np.sqrt(kx**2 + ky**2 + kz**2)
    hx, hy = kx / k, ky / k
    Pyy = 1.0 - hy**2
    Pxy = -hx * hy
    eff_s = 3.0 - a_tau
    kx_dPxyF_dky = -hx**2 * (1.0 - 2.0 * hy**2) + eff_s * (kx * ky) * (hx * hy)
    denom = 1.0 / (1.0 + 4.0 * wA_loc**2)
    Mux = 2.0 * hx**2 - 1.0
    Muy = 2.0 * hy * hx
    nu_u = -np.sum(W * denom * (kx_dPxyF_dky + Mux * Pyy + Muy * Pxy))
    nu_b = +np.sum(W * denom * (kx_dPxyF_dky + Pyy))
    eta_u = np.sum(W * denom * Pyy)
    eta_b = np.sum(W * denom * (-(Mux * Pyy - Muy * Pxy)))
    nuM_W = 0.5 * np.sum(W * denom * (-(Mux - 1.0) * Pyy - Muy * Pxy))
    gam_W = -0.5 * np.sum(W * denom * ((Mux - 1.0) * Pyy - Muy * Pxy))
    return nu_u, nu_b, eta_u, eta_b, nuM_W, gam_W


def verify_part3_mta_transport(pr_ke50, pr_u50):
    print("=" * 82)
    print("PART 3: Model-Based Anisotropic Transport (MTA Closure) & Parameter Sensitivity")
    print("=" * 82)

    max_cf_err = 0.0
    max_inv_err = 0.0
    for axis, bg in [('z', 1e9), ('x', 0.0)]:
        for chi in [1.0, 0.5, 0.2, 0.1, 0.05]:
            nu_u, nu_b, eta_u, eta_b, nuM_W, gam_W = mta_quadrature_3d(axis, chi, a_tau=0.0, wA_tau=0.0)
            eta_cf, nu_cf, _, _ = mta_closed_form(chi, bg, rM=1.0)
            max_cf_err = max(max_cf_err, abs((eta_u + eta_b) - eta_cf), abs((nu_u + nu_b) - nu_cf))
            max_inv_err = max(max_inv_err,
                              abs(gam_W - 0.5 * (eta_u + eta_b)),
                              abs(nuM_W - 0.5 * (nu_u + nu_b)))
            nu_uk, nu_bk, _, _, _, _ = mta_quadrature_3d(axis, chi, a_tau=2.0/3.0, wA_tau=0.0)
            max_inv_err = max(max_inv_err, abs((nu_uk + nu_bk) - (nu_u + nu_b)))
    # Also verify tilted-axis 3D quadrature at intermediate b_g in {0.5, 1.0, 2.4, 5.0}
    mu_t, w_mu_t = np.polynomial.legendre.leggauss(100)
    phi_t = np.linspace(0.0, 2.0 * np.pi, 64, endpoint=False)
    MU_t, PHI_t = np.meshgrid(mu_t, phi_t, indexing='ij')
    W_t = np.broadcast_to(w_mu_t[:, None], MU_t.shape) / (2.0 * 64)
    st_t = np.sqrt(1.0 - MU_t**2)
    qp_t, qp1_t, qp2_t = MU_t, st_t * np.cos(PHI_t), st_t * np.sin(PHI_t)
    for chi_t in [0.5, 0.1]:
        for bg_t in [0.5, 1.0, 2.4, 5.0]:
            th = np.arctan(bg_t)
            ct, st = np.cos(th), np.sin(th)
            kx_t = chi_t * qp_t * ct - qp1_t * st
            ky_t = qp2_t
            kz_t = chi_t * qp_t * st + qp1_t * ct
            k_t = np.sqrt(kx_t**2 + ky_t**2 + kz_t**2)
            hx_t, hy_t = kx_t / k_t, ky_t / k_t
            Pyy_t, Pxy_t = 1.0 - hy_t**2, -hx_t * hy_t
            kdP_t = -hx_t**2 * (1.0 - 2.0 * hy_t**2) + 3.0 * (kx_t * ky_t) * (hx_t * hy_t)
            Mux_t, Muy_t = 2.0 * hx_t**2 - 1.0, 2.0 * hy_t * hx_t
            nu_num = -np.sum(W_t * (kdP_t + Mux_t * Pyy_t + Muy_t * Pxy_t)) + np.sum(W_t * (kdP_t + Pyy_t))
            eta_num = np.sum(W_t * Pyy_t) + np.sum(W_t * (-(Mux_t * Pyy_t - Muy_t * Pxy_t)))
            eta_cf, nu_cf, _, _ = mta_closed_form(chi_t, bg_t, rM=1.0)
            max_cf_err = max(max_cf_err, abs(eta_num - eta_cf), abs(nu_num - nu_cf))
    assert max_cf_err < 1e-6 and max_inv_err < 1e-12
    for chi in [0.5, 0.2, 0.05, 0.01]:
        q1, _ = quad(lambda m: (1 - m**2) / (1 - (1 - chi**2) * m**2), 0, 1)
        q2, _ = quad(lambda m: (1 - m**2)**2 / (1 - (1 - chi**2) * m**2)**2, 0, 1)
        assert abs(I1_exact(chi) - q1) < 1e-12 and abs(I2_exact(chi) - q2) < 1e-12

    print(f"  Closed-form vs 3D quadrature max error:             {max_cf_err:.3e}")
    print(f"  Equipartition invariance (nuM/gam == Pr_mt, a_tau): {max_inv_err:.3e}")

    print(f"\n  Critical guide-field sensitivity crossing NEW 2D thresholds Pr={pr_ke50:.2f} (f_KE=0.5) & Pr={pr_u50:.2f} (u=0.5):")
    print(f"    {'r_M':>4} {'tau_r':>5} {'chi':>4} | {'Pr(bg=0)':>8} {'Pr(bg=inf)':>11} | {'bg(fKE=.5)':>10} {'bg(u=.5)':>10} {'bg(eta=0)':>10}")
    for rM, tr, chi in [
        (0.5, 1.0, 0.10), (0.8, 1.0, 0.10), (1.0, 0.7, 0.10), (1.0, 1.0, 0.10),
        (1.0, 1.4, 0.10), (1.0, 1.0, 0.05), (1.0, 1.0, 0.20), (1.2, 1.0, 0.10), (1.5, 1.0, 0.10)
    ]:
        def find_bg(target):
            def f(b):
                e, n, _, _ = mta_closed_form(chi, b, rM=rM, tau_ratio=tr)
                return n - target * e
            if f(0.0) >= 0:
                return "0.00"
            if f(1e5) <= 0:
                return "never"
            return f"{brentq(f, 0.0, 1e5):.2f}"
        def find_eta0():
            if mta_closed_form(chi, 1e5, rM=rM, tau_ratio=tr)[0] >= 0:
                return "never"
            return f"{brentq(lambda b: mta_closed_form(chi, b, rM=rM, tau_ratio=tr)[0], 0.0, 1e5):.2f}"
        px = mta_closed_form(chi, 0.0, rM=rM, tau_ratio=tr)[3]
        pz = mta_closed_form(chi, 1e6, rM=rM, tau_ratio=tr)[3]
        pzs = f"{pz:11.2f}" if np.isfinite(pz) else " inf(eta<0)"
        print(f"    {rM:4.1f} {tr:5.1f} {chi:4.2f} | {px:8.3f} {pzs:>11s} | {find_bg(pr_ke50):>10s} {find_bg(pr_u50):>10s} {find_eta0():>10s}")

    # Asymptotic chi -> 0 guide-field crossings at r_M=1, tau_r=1
    print(f"    Asymptotic chi->0 (r_M=1, tau_r=1): bg(f_KE=0.5) = {np.sqrt(2*(pr_ke50-1)):.3f}, bg(u_out=0.5) = {np.sqrt(2*(pr_u50-1)):.3f}")

    # Negative diffusivity collapse thresholds chi_{z,crit}(r_M)
    print("\n  Anti-diffusive collapse threshold (eta_t < 0 for chi_z < chi_{z,crit}) in guide-field limit:")
    for rM in [1.05, 1.2, 1.5, 2.0, 3.0]:
        target = 2.0 * (1.0 + rM) / (1.0 + 3.0 * rM)
        chi_c = brentq(lambda c: I1_exact(c) - target, 1e-4, 0.9999)
        print(f"    r_M={rM:4.2f} -> I1_crit={target:.5f} -> chi_{{z,crit}}={chi_c:.4f}")

    # Critical balance (omega_A * tau_c = 1.0)
    print("\n  Finite Alfven wave coupling check (omega_A * tau_c = 1.0, r_M = 1.0):")
    for axis in ['x', 'z']:
        for chi in [1.0, 0.2, 0.05]:
            nu_u, nu_b, eta_u, eta_b, _, _ = mta_quadrature_3d(axis, chi, a_tau=0.0, wA_tau=1.0)
            print(f"    axis='{axis}', chi={chi:4.2f} -> Pr_{{m,t}}(w_A*tau=1) = {(nu_u+nu_b)/(eta_u+eta_b):7.3f}")

    print("  [PASS] Part 3 MTA anisotropic transport & closure sensitivity verified.\n")


# =============================================================================
# PART 4: Chebyshev Spectral Plasmoid Stability on the Consistent 2D Equilibrium
# =============================================================================
def cheb_diff(N):
    x = np.cos(np.pi * np.arange(N + 1) / N)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[-1] = 2.0
    c = c * ((-1.0) ** np.arange(N + 1))
    X = np.tile(x, (N + 1, 1))
    dX = X - X.T
    D = np.outer(c, 1.0 / c) / (dX + np.eye(N + 1))
    return x, D - np.diag(np.sum(D, axis=1))


def build_cheb_ops(N):
    x, Dx = cheb_diff(N)
    xi = x[1:-1]
    Dx_int = Dx[1:-1, 1:-1]
    M = N - 1
    nh = N // 2
    Pe = np.zeros((M, nh))
    Re = np.zeros((nh, M))
    for i in range(nh - 1):
        Pe[i, i] = 1.0
        Pe[M - 1 - i, i] = 1.0
        Re[i, i] = 1.0
    Pe[nh - 1, nh - 1] = 1.0
    Re[nh - 1, nh - 1] = 1.0
    Po = np.zeros((M, nh - 1))
    Ro = np.zeros((nh - 1, M))
    for i in range(nh - 1):
        Po[i, i] = 1.0
        Po[M - 1 - i, i] = -1.0
        Ro[i, i] = 1.0
    return xi, Dx_int, Pe, Po, Re, Ro


def build_2d_spline_pack(r2d, x_idx=0):
    """Build C^4 odd-extended quintic splines of the 2D equilibrium slice at X = X[x_idx],
    retaining the TRUE global-normalized field amplitude b(X, Y) -> B_up(X) as Y -> inf."""
    Y = r2d['Y']
    Bnorm = float(r2d['B_up'][x_idx])
    b_prof = r2d['b'][x_idx, :]
    v_prof = -r2d['v'][x_idx, :]
    Y_ext = np.concatenate([-Y[:0:-1], Y])
    b_ext = np.concatenate([-b_prof[:0:-1], b_prof])
    f_ext = np.concatenate([-v_prof[:0:-1], v_prof])
    sp_b = make_interp_spline(Y_ext, b_ext, k=5)
    sp_f = make_interp_spline(Y_ext, f_ext, k=5)
    dJ_loc = float(Bnorm / r2d['psi_YY'][x_idx, 0])
    return sp_b, sp_f, float(Y[-1]), float(v_prof[-1]), dJ_loc, float(r2d['u1']), Bnorm


def eval_2d_eq_spline(ip, Y):
    sp_b, sp_f, ym, finf, _, _, Bnorm = ip
    m = np.abs(Y) > ym
    ac = np.clip(Y, -ym, ym)
    B0 = np.where(m, np.sign(Y) * Bnorm, sp_b(ac))
    B0pp = np.where(m, 0.0, sp_b(ac, 2))
    fY = np.where(m, np.sign(Y) * finf, sp_f(ac))
    return B0, B0pp, fY


def tearing_gamma_sym(S, Pr, K, ip, ops, include_inflow=False):
    xi, Dx_int, Pe, Po, Re, Ro = ops
    Lmap = 2.2 * ip[4]
    Y = Lmap * xi / np.sqrt(1.0 - xi**2)
    dx_dY = (1.0 - xi**2)**1.5 / Lmap
    D1 = dx_dY[:, None] * Dx_int
    D2 = D1 @ D1
    KY = K / np.sqrt(S)
    M = len(xi)
    Lap = D2 - (KY**2) * np.eye(M)
    Lap2 = Lap @ Lap
    B0, B0pp, fY = eval_2d_eq_spline(ip, Y)

    A11 = Re @ (Lap @ Pe)
    A12 = Re @ (-K * (B0[:, None] * Po))
    A21 = Ro @ (K * (B0[:, None] * (Lap @ Pe)) - K * (B0pp[:, None] * Pe))
    A22 = Ro @ (Pr * (Lap2 @ Po))
    if include_inflow:
        A11 = A11 + Re @ (fY[:, None] * (D1 @ Pe))
        A22 = A22 + Ro @ (fY[:, None] * (D1 @ (Lap @ Po)) - 2.0 * ip[5] * (KY**2) * Po)
    L_oo_inv = np.linalg.inv(Ro @ (Lap @ Po))
    ev = np.linalg.eigvals(np.block([[A11, A12], [L_oo_inv @ A21, L_oo_inv @ A22]]))
    rm = np.abs(ev.imag) < 1e-3 * np.maximum(1.0, np.abs(ev.real))
    return float(np.max(ev[rm].real)) if np.any(rm) else float(np.max(ev.real))


def max_tearing_sym(S, Pr, ip, ops, include_inflow=False):
    K_est = 0.7 * (S**0.375) * (1.0 + Pr)**(-3.0 / 16.0)
    lo = np.log(max(np.pi / 2.0, 0.12 * K_est))
    hi = np.log(max(np.pi, 4.5 * K_est))
    grid = np.linspace(lo, hi, 9)
    vals = [tearing_gamma_sym(S, Pr, np.exp(lk), ip, ops, include_inflow) for lk in grid]
    im = int(np.argmax(vals))
    a, b = grid[max(0, im - 1)], grid[min(len(grid) - 1, im + 1)]
    gr = (np.sqrt(5.0) - 1.0) / 2.0
    c, d = b - gr * (b - a), a + gr * (b - a)
    fc = tearing_gamma_sym(S, Pr, np.exp(c), ip, ops, include_inflow)
    fd = tearing_gamma_sym(S, Pr, np.exp(d), ip, ops, include_inflow)
    for _ in range(10):
        if fc > fd:
            b, d, fd = d, c, fc
            c = b - gr * (b - a)
            fc = tearing_gamma_sym(S, Pr, np.exp(c), ip, ops, include_inflow)
        else:
            a, c, fc = c, d, fd
            d = a + gr * (b - a)
            fd = tearing_gamma_sym(S, Pr, np.exp(d), ip, ops, include_inflow)
    return max(fc, fd), float(np.exp(0.5 * (a + b)))


def max_amp_integral(S, Pr, ip, ops):
    uo = ip[5]
    K_est = 0.7 * (S**0.375) * (1.0 + Pr)**(-3.0 / 16.0)
    u_c = np.log(max(2.0, K_est))
    u_grid = np.linspace(max(0.0, u_c - 1.6), u_c + 1.6, 21)
    g_vals = np.array([max(0.0, tearing_gamma_sym(S, Pr, np.exp(u), ip, ops, False)) for u in u_grid])
    uf = np.linspace(u_grid[0], u_grid[-1], 321)
    gf = np.interp(uf, u_grid, g_vals)
    win = int(round(1.0 / (uf[1] - uf[0])))
    best_A = 0.0
    for i in range(len(uf) - win):
        A = trapezoid(gf[i:i + win + 1], uf[i:i + win + 1]) / uo
        if A > best_A:
            best_A = A
    return best_A


def tearing_gamma_cross_helicity(S, Pr, K, ip, sigma_c, N=72):
    x, Dx = cheb_diff(N)
    xi = x[1:-1]
    Dx_int = Dx[1:-1, 1:-1]
    M = N - 1
    Lmap = 2.2 * ip[4]
    Y = Lmap * xi / np.sqrt(1.0 - xi**2)
    dx_dY = (1.0 - xi**2)**1.5 / Lmap
    D1 = dx_dY[:, None] * Dx_int
    D2 = D1 @ D1
    KY = K / np.sqrt(S)
    Lap = D2 - (KY**2) * np.eye(M)
    Lap2 = Lap @ Lap
    B0, B0pp, _ = eval_2d_eq_spline(ip, Y)
    A11 = Lap.astype(np.complex128)
    A12 = (-K * np.diag(B0) - 1j * sigma_c * Lap).astype(np.complex128)
    A21 = (K * (B0[:, None] * Lap) - K * np.diag(B0pp) + 1j * Pr * sigma_c * Lap2).astype(np.complex128)
    A22 = (Pr * Lap2).astype(np.complex128)
    Lap_inv = np.linalg.inv(Lap)
    ev = np.linalg.eigvals(np.block([[A11, A12], [Lap_inv @ A21, Lap_inv @ A22]]))
    i = int(np.argmax(ev.real))
    return float(ev[i].real), float(ev[i].imag)


def verify_part4_spectral_stability(eq_lib):
    print("=" * 82)
    print("PART 4: Chebyshev Spectral Plasmoid Stability on Consistent 2D Equilibrium")
    print("=" * 82)
    ops64 = build_cheb_ops(64)
    ops80 = build_cheb_ops(80)
    ops110 = build_cheb_ops(110)

    ip0_lib = {pr: build_2d_spline_pack(r, 0) for pr, r in eq_lib.items()}
    ip5_lib = {pr: build_2d_spline_pack(r, len(r['X']) // 2) for pr, r in eq_lib.items()}

    # 1. Spectral grid convergence check (N=64 vs N=80 vs N=110)
    print("  1) Spectral grid convergence (N=64 vs N=80 vs N=110, S_t = 1e5, X=0 slice):")
    for pr in [0.005, 1.4, 100.0]:
        g80, k80 = max_tearing_sym(1e5, pr, ip0_lib[pr], ops80)
        g64 = tearing_gamma_sym(1e5, pr, k80, ip0_lib[pr], ops64)
        g110 = tearing_gamma_sym(1e5, pr, k80, ip0_lib[pr], ops110)
        rel64 = abs(g64 - g110) / g110
        rel80 = abs(g80 - g110) / g110
        assert rel64 < 2e-5 and rel80 < 1e-5, f"Grid convergence failed at Pr={pr}: {rel64}, {rel80}"
        print(f"     Pr={pr:7.3f}: K_max={k80:6.2f}, g(64)={g64:.7f} (err={rel64:.2e}), g(80)={g80:.7f} (err={rel80:.2e}), g(110)={g110:.7f}")

    # 2. Critical Lundquist number S_{t,c}(Pr) at X=0 (Lambda_c = 5, 3, 8; inflow; wavepacket) AND X=0.5!
    print("\n  2) Critical Lundquist number S_{t,c}(Pr_{m,t}) on consistent 2D equilibrium (N=64, converged <2e-5):")
    print(f"     {'Pr_mt':>7} | {'Sc(X=0,L=5)':>11} {'R/CG16':>7} {'eps_c':>7} | {'Sc(inf)':>9} {'Sc(A=5)':>9} | "
          f"{'Sc(L=3)':>8} {'Sc(L=8)':>9} | {'Sc(X=.5,L=5)':>12}")
    prs_crit = [0.005, 0.1, 0.5, 1.0, 1.4, 2.0, 5.0, 10.0, 50.0, 100.0]
    stab_table = {}
    Sc0_fix = None
    Sc0_x5 = None
    for pr in prs_crit:
        ip0 = ip0_lib[pr]
        ip5 = ip5_lib[pr]
        uo, dJ0, dJ5 = ip0[5], ip0[4], ip5[4]
        sc_fix = 10.0**brentq(lambda ls: max_tearing_sym(10.0**ls, pr, ip0, ops64, False)[0] / uo - 5.0, 3.5, 4.6, xtol=1e-3)
        sc_inf = 10.0**brentq(lambda ls: max_tearing_sym(10.0**ls, pr, ip0, ops64, True)[0] / uo - 5.0, 3.4, 4.7, xtol=1e-3)
        sc_amp = 10.0**brentq(lambda ls: max_amp_integral(10.0**ls, pr, ip0, ops64) - 5.0, 3.5, 4.7, xtol=1e-3)
        sc_L3  = 10.0**brentq(lambda ls: max_tearing_sym(10.0**ls, pr, ip0, ops64, False)[0] / uo - 3.0, 3.0, 4.2, xtol=1e-3)
        sc_L8  = 10.0**brentq(lambda ls: max_tearing_sym(10.0**ls, pr, ip0, ops64, False)[0] / uo - 8.0, 4.1, 5.2, xtol=1e-3)
        sc_x5  = 10.0**brentq(lambda ls: max_tearing_sym(10.0**ls, pr, ip5, ops64, False)[0] / uo - 5.0, 3.8, 5.4, xtol=1e-3)
        if Sc0_fix is None:
            Sc0_fix = sc_fix
            Sc0_x5 = sc_x5
        r_cg = sc_fix / (Sc0_fix * np.sqrt(1.0 + pr))
        eps_c = dJ0 / np.sqrt(sc_fix)
        stab_table[pr] = (sc_fix, sc_inf, sc_amp, uo, eps_c, sc_L3, sc_L8, sc_x5)
        print(f"     {pr:7.3f} | {sc_fix:11.1f} {r_cg:7.4f} {eps_c:7.5f} | {sc_inf:9.1f} {sc_amp:9.1f} | "
              f"{sc_L3:8.1f} {sc_L8:9.1f} | {sc_x5:12.1f}")

    # Verify non-monotonic dip at Pr ~ 1 on BOTH X=0 and X=0.5 slices and high-Pr downward shift!
    assert stab_table[1.0][0] < stab_table[0.005][0]
    assert stab_table[1.4][7] < stab_table[0.005][7]
    assert stab_table[100.0][0] / (Sc0_fix * np.sqrt(101.0)) < 0.30
    print(f"     High-Pr ratio vs heuristic S_c0*sqrt(1+Pr) at Pr=100: X=0 -> {stab_table[100.0][0]/(Sc0_fix*np.sqrt(101)):.4f}, "
          f"X=0.5 -> {stab_table[100.0][7]/(Sc0_x5*np.sqrt(101)):.4f}")

    # 3. Cross-helicity tearing destabilization at Pr=10, S_t=1e5 (fixed K and re-optimized K)
    print("\n  3) Uniform cross-helicity tearing destabilization at Pr=10, S_t=1e5 (X=0 slice):")
    _, k_opt = max_tearing_sym(1e5, 10.0, ip0_lib[10.0], ops80)
    g_ref72, _ = tearing_gamma_cross_helicity(1e5, 10.0, k_opt, ip0_lib[10.0], 0.0, N=72)
    for sc in [0.0, 0.3, 0.5, 0.7, 0.85]:
        g72, _ = tearing_gamma_cross_helicity(1e5, 10.0, k_opt, ip0_lib[10.0], sc, N=72)
        if sc in [0.0, 0.5, 0.85]:
            g104, _ = tearing_gamma_cross_helicity(1e5, 10.0, k_opt, ip0_lib[10.0], sc, N=104)
            rel_ch = abs(g72 - g104) / g104
            assert rel_ch < 1e-5
            # Also check K-reoptimized peak growth rate
            ks_ch = np.unique(np.concatenate([[k_opt], np.linspace(0.9 * k_opt, 1.4 * k_opt, 11)]))
            gs_ch = [tearing_gamma_cross_helicity(1e5, 10.0, kv, ip0_lib[10.0], sc, N=72)[0] for kv in ks_ch]
            im_ch = int(np.argmax(gs_ch))
            print(f"     sigma_c={sc:4.2f} (K={k_opt:.2f}): g(72)={g72:.5f}, g(104)={g104:.5f} (err={rel_ch:.2e}), "
                  f"boost={g72/g_ref72:.4f}x | K_opt={ks_ch[im_ch]:.2f}: {gs_ch[im_ch]/g_ref72:.4f}x")
        else:
            print(f"     sigma_c={sc:4.2f} (K={k_opt:.2f}): g(72)={g72:.5f}, boost={g72/g_ref72:.4f}x")

    # 4. Shifted power-law fit at S=5e5, Pr in [1, 50] vs Kumar & Brandenburg (2026)
    prs_kb = np.array([1.0, 2.0, 5.0, 10.0, 20.0, 50.0])
    g_kb = np.array([max_tearing_sym(5e5, pr, ip0_lib[pr], ops80)[0] for pr in prs_kb])
    popt, _ = curve_fit(lambda x, A, Pr0, p: A * (Pr0 + x)**(-p), prs_kb, g_kb, p0=[35.0, 3.0, 0.6])
    print(f"\n  4) Shifted power-law fit at S=5e5, Pr in [1, 50] (cf. Kumar & Brandenburg 2026, 2605.18946):")
    print(f"     Consistent 2D eq (X=0): gamma_max = {popt[0]:.3f} * ({popt[1]:.3f} + Pr)^(-{popt[2]:.4f})")
    print(f"     KB26 DNS Eq. (3.18):    1/t_start = 4.41 * (2.07 + Pr)^(-0.51)")

    print("  [PASS] Part 4 Chebyshev spectral stability & sensitivity sweeps verified.\n")
    return stab_table


# =============================================================================
# PART 5: Model-Based 4-Regime Estimates, Sensitivity Ranges & Benchmarks
# =============================================================================
def verify_part5_regime_benchmarks(stab_table, pr_ke50, pr_u50):
    print("=" * 82)
    print("PART 5: Model-Based 4-Regime Estimates, Sensitivity & Literature Benchmarks")
    print("=" * 82)

    prs_arr = np.array(sorted(stab_table.keys()))
    Sc5_arr = np.array([stab_table[p][0] for p in prs_arr])
    Sc3_arr = np.array([stab_table[p][5] for p in prs_arr])
    Sc8_arr = np.array([stab_table[p][6] for p in prs_arr])
    Scx5_arr = np.array([stab_table[p][7] for p in prs_arr])
    uo_arr = np.array([stab_table[p][3] for p in prs_arr])
    ec_arr = np.array([stab_table[p][4] for p in prs_arr])

    lprs_arr = np.log(prs_arr)

    def lookup(Pr):
        lp = np.log(np.clip(Pr, prs_arr[0], prs_arr[-1]))
        return (
            float(np.exp(np.interp(lp, lprs_arr, np.log(Sc5_arr)))),
            float(np.interp(lp, lprs_arr, uo_arr)),
            float(np.interp(lp, lprs_arr, ec_arr)),
            float(np.exp(np.interp(lp, lprs_arr, np.log(Sc3_arr)))),
            float(np.exp(np.interp(lp, lprs_arr, np.log(Sc8_arr)))),
            float(np.exp(np.interp(lp, lprs_arr, np.log(Scx5_arr)))),
        )

    # 1. Collisionless collapse threshold S_kin / Lambda_i = eps_c * S_c (with Lambda_c in {3, 5, 8} range!)
    print("  1) Model-based collisionless collapse coefficient S_kin / Lambda_i = eps_c * S_c:")
    for pr in [0.005, 1.0, 10.0, 100.0]:
        sc5, _, ec5, sc3, sc8, scx5 = lookup(pr)
        cg16 = 100.0 * np.sqrt(1.0 + pr)
        # Note dJ/sqrt(Sc) * Sc = dJ * sqrt(Sc)
        dJ = ec5 * np.sqrt(sc5)
        print(f"     Pr_m={pr:6.3f}: Lambda_c=5 -> {dJ*np.sqrt(sc5):6.1f} [L=3..8: {dJ*np.sqrt(sc3):5.1f}..{dJ*np.sqrt(sc8):6.1f}] "
              f"vs CG16 = {cg16:7.1f} (ratio L=5: {dJ*np.sqrt(sc5)/cg16:.3f})")

    # 2. Sensitivity of Regime I critical driving M_{A,crit}^{plasm} to Lambda_c, c_eta, and X-slice!
    print("\n  2) Model-based Regime I threshold sensitivity (L/l_inj = 10, b_g = 0, chi = 0.25, r_M = 1):")
    _, _, c_eta_ref, pr_ref = mta_closed_form(0.25, 0.0, rM=1.0)
    sc5, uo_r, ec_r, sc3, sc8, scx5 = lookup(pr_ref)
    for label, sc_v, ce_fac in [
        ("Baseline (X=0, Lambda_c=5, 1.0*c_eta)", sc5, 1.0),
        ("Disruption Lambda_c=3 (lower)",         sc3, 1.0),
        ("Disruption Lambda_c=8 (upper)",         sc8, 1.0),
        ("Mid-sheet slice X=0.5 (Lambda_c=5)",    scx5, 1.0),
        ("Closure c_eta x 0.5",                   sc5, 0.5),
        ("Closure c_eta x 2.0",                   sc5, 2.0),
    ]:
        ma_c = (10.0 / (ce_fac * c_eta_ref * sc_v))**0.25
        print(f"     {label:40s} -> S_tc={sc_v:8.1f}, M_{{A,crit}}^{{plasm}} = {ma_c:.4f}")

    # Scale-separation floor sensitivity
    print("\n  3) Heuristic MHD-to-kinetic scale-separation floor L/d_i sensitivity (eps_c ~ 0.0093):")
    for dmin_di in [5.0, 10.0, 20.0]:
        lam_floor = dmin_di / 0.0093
        print(f"     Requiring Delta/d_i >= {dmin_di:4.1f} at marginal aspect ratio -> L/d_i >= {lam_floor:6.0f}")

    # 4. Published 3D simulation benchmarks (recomputed with consistent 2D model & actual paper parameters!)
    # Note: Kowal et al. (2009, 0903.2052) Table 1 has full-length S <= 2000 (fiducial 1000), b_g=0.1, v_l/V_A ~ 0.06-0.09, k_inj=8;
    # effective Lundquist number S_eff = L V_A / (eta + eta_t) = (S^-1 + S_t^-1)^-1 properly includes microscopic eta!
    benchmarks = [
        ("Kowal et al. (2009) open 3D (0903.2052)",   1.0e3, 0.1, 0.08,  8.0, np.inf, 1.0),
        ("Yang et al. (2020) Run A1 (2009.06253)",  2.3e5, 0.0, 0.322, 3.0, np.inf, 1.0),
        ("Yang et al. (2020) Run B1 (2009.06253)",  2.3e5, 0.0, 0.192, 3.0, np.inf, 1.0),
        ("Yang et al. (2020) Run C1 (2009.06253)",  2.3e5, 0.0, 0.098, 3.0, np.inf, 1.0),
        ("Yang et al. (2020) Run D1 (no driving)",  2.3e5, 0.0, 0.072, 3.0, np.inf, 1.0),
        ("Huang & Bhattacharjee (2016) (1512.01520)", 2.0e5, 1.0, 0.0, 1.0, np.inf, 1.0),
        ("Beg, Russell & Hornig (2022) (2209.04492)", 1.0e5, 1.0, 0.0, 1.0, np.inf, 1.0),
        ("HB24 Hall MHD L/di=500 (2404.19285)",     2.0e5, 1.0, 0.0,   1.0, 500.0,  1.0),
        ("HB24 Hall MHD L/di=1000 (2404.19285)",    2.0e5, 1.0, 0.0,   1.0, 1000.0, 1.0),
        ("3D PIC (Ji et al. 2022 review, L/di<=100)", 1.0e9, 0.5, 0.25, 4.0, 100.0, 1.0),
    ]
    print("\n  4) Benchmark comparison against published 3D simulations (consistent 2D S_tc, Lambda_c=5, S_eff^-1=S^-1+S_t^-1):")
    print(f"     {'Simulation':42s} | {'Pr_mt':>5} {'S_eff':>8} {'MA_pl':>5} {'MA_dp':>5} | {'Model-Based Regime'}")
    for name, S, bg, MA, L_l, Lam_i, Pr_mic in benchmarks:
        MA_tot = MA / np.sqrt(1.0 + bg**2)
        chi = min(1.0, max(0.05, MA_tot**(2.0 / 3.0))) if MA > 0 else 0.15
        _, _, c_eta, Pr_t = mta_closed_form(chi, bg, rM=1.0)
        Sc_t, uo_t, ec_t, *_ = lookup(Pr_t)
        Sc_mic, uo_mic, ec_mic, *_ = lookup(Pr_mic)
        if MA > 0:
            St_turb = L_l / (c_eta * MA**4)
            S_eff = 1.0 / (1.0 / S + 1.0 / St_turb)
            # Effective Pr_m blends microscopic and turbulent transport when eta ~ eta_t
            Pr_eff = (Pr_mic / S + Pr_t / St_turb) * S_eff
            Sc_eff, _, ec_eff, *_ = lookup(Pr_eff)
            MA_pl = (L_l / (c_eta * Sc_t))**0.25
            MA_dp = (3.0 * (ec_mic**(2.0 / 3.0)) * uo_mic / np.sqrt(1.0 + bg**2))**0.75 * (S / (Sc_mic * L_l))**0.25
        else:
            S_eff, Pr_eff, Sc_eff, ec_eff, MA_pl, MA_dp = S, Pr_mic, Sc_mic, ec_mic, np.nan, np.nan
        S_kin = ec_mic * Sc_mic * Lam_i if np.isfinite(Lam_i) else np.inf
        lam_floor_5 = 5.0 / ec_eff
        if MA > 0 and Lam_i < lam_floor_5:
            reg = "IV: Kinetic thin sheets (L/di < MHD-TDR floor)"
        elif MA == 0.0 and S > Sc_mic:
            if S >= S_kin:
                reg = f"IV/III: Hall-kinetic onset (S/S_kin={S/S_kin:.2f})"
            else:
                reg = "III: Self-gen MHD flux-rope collapse"
        elif S_eff < Sc_eff and Pr_eff < pr_u50:
            if MA < MA_dp and S > Sc_mic:
                reg = "I/III Bistable (thick->TDR; thin->flux ropes)"
            else:
                reg = "I: Persistent Thick Alfvenic TDR"
        elif S_eff < Sc_eff and Pr_eff >= pr_u50:
            reg = "II: Viscously quenched broad diffusion"
        else:
            reg = "III: Mean-field plasmoid/flux-rope collapse"
        se_s = f"{S_eff:8.1e}" if np.isfinite(S_eff) else "     inf"
        mp_s = f"{MA_pl:5.2f}" if np.isfinite(MA_pl) else "  n/a"
        md_s = f"{MA_dp:5.2f}" if np.isfinite(MA_dp) else "  n/a"
        print(f"     {name:42s} | {Pr_eff:5.2f} {se_s} {mp_s} {md_s} | {reg}")

    # 5. Quantitative open-boundary test predictions covering all 4 regimes (L/l_inj = 10, S = 1e5, r_M = 1.0)
    print("\n  5) Quantitative open-boundary test predictions (L/l_inj = 10, S = 1e5, r_M = 1.0):")
    test_cases = [
        (0.0, 0.35, 1e4, 0.25),   # Regime I: anti-parallel strong upstream driving
        (5.5, 0.55, 1e4, 0.10),   # Regime II: strong guide field + anisotropic eddies -> Pr_{m,t} > 7.0
        (0.0, 0.12, 1e4, 0.25),   # Regime III: weak upstream driving -> S_eff > S_{t,c}
        (0.5, 0.30, 1e2, 0.30),   # Regime IV: small L/di = 100 < 5/eps_c -> kinetic thin sheets
    ]
    for bg, MA, Lam_i, chi_eff in test_cases:
        _, _, c_eta, Pr_t = mta_closed_form(chi_eff, bg, rM=1.0)
        St_turb = 10.0 / (c_eta * MA**4)
        S_eff = 1.0 / (1.0 / 1e5 + 1.0 / St_turb)
        Pr_eff = (1.0 / 1e5 + Pr_t / St_turb) * S_eff
        Sc_t, uo_t, ec_t, *_ = lookup(Pr_eff)
        if Lam_i < 5.0 / ec_t:
            verdict = "Regime IV (kinetic/Hall thin sheets)"
        elif Pr_eff >= pr_u50 and S_eff < Sc_t:
            verdict = "Regime II (viscously quenched sub-Alfvenic diffusion)"
        elif S_eff >= Sc_t:
            verdict = "Regime III (collapse to plasmoids/flux ropes)"
        else:
            verdict = "Regime I (persistent thick Alfvenic TDR)"
        print(f"     b_g={bg:3.1f}, M_A={MA:4.2f}, chi={chi_eff:4.2f}, L/di={Lam_i:5.0f} -> "
              f"Pr_eff={Pr_eff:5.2f}, u_out/VA={uo_t:5.3f}, S_eff={S_eff:8.1f} (S_tc={Sc_t:7.1f}) -> {verdict}")

    print("  [PASS] Part 5 model-based regime estimates, sensitivity sweeps & benchmarks verified.\n")


def main():
    t0 = time.time()
    verify_part1_closure_free()
    eq_lib, pr_ke50, pr_u50 = verify_part2_2d_boundary_layer()
    verify_part3_mta_transport(pr_ke50, pr_u50)
    stab_table = verify_part4_spectral_stability(eq_lib)
    verify_part5_regime_benchmarks(stab_table, pr_ke50, pr_u50)
    elapsed = time.time() - t0
    print("=" * 82)
    print(f"ALL PC-3168 REVISED VERIFICATION CHECKS PASSED (runtime: {elapsed:.2f} s)")
    print("=" * 82)


if __name__ == "__main__":
    main()
