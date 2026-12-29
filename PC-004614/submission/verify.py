#!/usr/bin/env python3
"""
Verification suite for PC-004614 (PC-4614), revised for issue #11785:
Physical dissipative Euler limits and the origin of singularities in wall-bounded turbulence.

Dependencies: Python 3 standard library, numpy, scipy ONLY (strictly offline).
Verifies:
  1. Theorem 2(B) smooth-channel wall-dissipation lower-bound constants, exact comparison
     with Ramos, Rosa & Temam (arXiv:math-ph/0612043), exact DtN half-line identity,
     global (k, theta) dominance of streamwise rolls, spectral convergence, explicit 3D
     solenoidal attainment of inequality (2.9) for p = 1_{[0,1]} on [0, 1], and laminar /
     Reichardt benchmarks.
  2. Theorem 1 & Theorem 2(A): sinusoidal small-roughness asymptotics, Kumar-Eyink Dirichlet
     seam jump on asymmetric zero-end-slope ratchets, Stokes (Re=0) and steady 2D NS
     (Re = 1, 20, 100, 250) on BOTH an asymmetric ratchet channel (plus mirrored Stokes sign
     reversal) AND a fore-aft symmetric sinusoidal channel, including tangential wall shear
     min(tau_w) on both walls and the COMPLETE three-term nonlinear transfer decomposition
     T_nl = T_xx + T_yy + T_xy (demonstrating T_nl > 0 in unseparated attached flow and
     substantial T_yy, T_xy contributions), plus the delta-independent Leray-Hopf wall-transfer
     identity (2.1).
  3. Theorem 4(4) & Lemma 2.1: isotropic/traceless stress cancellation, fore-aft symmetry
     cancellation retaining all components, opposing signs of T_xx vs T_yy on a leeward
     flank, and the smooth divergence-free flux-preserving rough-wall corrector V_delta.
"""

import time
import numpy as np
from scipy.linalg import eigh, solve
from scipy.integrate import quad
from scipy.optimize import minimize_scalar, brentq


# =============================================================================
# 0. Spectral Differentiation & Quadrature Utilities
# =============================================================================

def cheb_diff_01(N):
    """Chebyshev-Gauss-Lobatto nodes, differentiation matrix, and Clenshaw-Curtis weights on [0, 1]."""
    x_c = np.cos(np.pi * np.arange(N + 1) / N)  # +1 down to -1
    xi = 0.5 * (1.0 - x_c)                      # 0 up to 1
    c = np.ones(N + 1)
    c[0] = 2.0
    c[N] = 2.0
    c *= (-1.0) ** np.arange(N + 1)
    X = np.tile(x_c, (N + 1, 1)).T
    dX = X - X.T
    Dc = np.outer(c, 1.0 / c) / (dX + np.eye(N + 1))
    Dc -= np.diag(np.sum(Dc, axis=1))
    D = -2.0 * Dc
    theta = np.pi * np.arange(N + 1) / N
    w_cc = np.zeros(N + 1)
    v = np.ones(N - 1)
    if N % 2 == 0:
        w_cc[0] = 1.0 / (N**2 - 1)
        w_cc[N] = w_cc[0]
        for k in range(1, N // 2):
            v -= 2.0 * np.cos(2 * k * theta[1:N]) / (4 * k**2 - 1)
        v -= np.cos(N * theta[1:N]) / (N**2 - 1)
    else:
        w_cc[0] = 1.0 / (N**2)
        w_cc[N] = w_cc[0]
        for k in range(1, (N - 1) // 2 + 1):
            v -= 2.0 * np.cos(2 * k * theta[1:N]) / (4 * k**2 - 1)
    w_cc[1:N] = 2.0 * v / N
    w = 0.5 * w_cc
    return xi, D, w


def cheb_diff_m11(Ny):
    """Chebyshev-Gauss-Lobatto nodes (increasing -1 to +1), D_eta, Clenshaw-Curtis weights on [-1, 1]."""
    xi, D01, w01 = cheb_diff_01(Ny)
    return 2.0 * xi - 1.0, 0.5 * D01, 2.0 * w01


def fourier_diff(Nx, Lx):
    """Periodic Fourier differentiation matrix on [0, Lx) (use odd Nx to avoid Nyquist null mode)."""
    assert Nx % 2 == 1, "Use odd Nx to eliminate Nyquist differentiation nullspace."
    x = np.linspace(0.0, Lx, Nx, endpoint=False)
    k = np.fft.fftfreq(Nx, d=Lx / Nx) * 2.0 * np.pi
    eye = np.eye(Nx)
    Dx = np.real(np.fft.ifft(1j * k[:, None] * np.fft.fft(eye, axis=0), axis=0))
    wx = np.full(Nx, Lx / Nx)
    return x, Dx, wx


# =============================================================================
# 1. Theorem 2(B): Smooth-Channel Wall-Dissipation Bounds & RRT Comparison
# =============================================================================

def build_wall_layer_ops(N, M_domain=1.0, use_dtn=False):
    """
    Build spectral operators for 3D solenoidal no-slip boundary-layer Rayleigh quotient:
      mu_3D(k, theta; p) = max |Re int_0^1 p(xi) u_x^* u_y dxi| / int_0^M |grad u|^2 dxi,
    with u_perp(0) = 0, u_y(0) = u_y'(0) = 0.
    If use_dtn=True, integrates energy on [0, inf) via exact Dirichlet-to-Neumann operator at xi = 1.
    If use_dtn=False and M_domain >= 1, integrates energy on [0, M_domain] with p supported on [0, 1].
    """
    xi, D, w = cheb_diff_01(N)
    if not use_dtn and M_domain > 1.0:
        xi_phys = M_domain * xi
        D_phys = D / M_domain
        w_phys = M_domain * w
    else:
        xi_phys, D_phys, w_phys = xi, D, w
    D2 = D_phys @ D_phys
    W = np.diag(w_phys)
    C_bc = np.vstack([np.eye(1, N + 1, 0), D_phys[0:1, :]])
    _, _, Vt = np.linalg.svd(C_bc, full_matrices=True)
    Q_y = Vt[2:, :].T
    Q_p = np.eye(N + 1)[:, 1:]
    A_p1 = Q_p.T @ (D_phys.T @ W @ D_phys) @ Q_p
    A_p0 = Q_p.T @ W @ Q_p
    A_y2 = Q_y.T @ (D2.T @ W @ D2) @ Q_y
    A_y1 = Q_y.T @ (D_phys.T @ W @ D_phys) @ Q_y
    A_y0 = Q_y.T @ W @ Q_y

    if use_dtn:
        eN_p = Q_p[N, :]
        eN_y = Q_y[N, :]
        dN_y = (D_phys @ Q_y)[N, :]
        B_p = np.outer(eN_p, eN_p)
        B_y1 = 2.0 * np.outer(eN_y, eN_y)
        B_y0 = np.outer(eN_y, dN_y) + np.outer(dN_y, eN_y)
        B_ym1 = 2.0 * np.outer(dN_y, dN_y)
    else:
        B_p = np.zeros_like(A_p0)
        B_y1 = np.zeros_like(A_y0)
        B_y0 = np.zeros_like(A_y0)
        B_ym1 = np.zeros_like(A_y0)

    return (xi_phys, D_phys, w_phys, Q_p, Q_y,
            A_p1, A_p0, A_y2, A_y1, A_y0, B_p, B_y1, B_y0, B_ym1)


def mu_roll_eval(k, p_vals, ops, return_modes=False):
    """Exact streamwise-roll (theta = pi/2, k_x = 0) Rayleigh quotient."""
    xi, D, w, Q_p, Q_y, A_p1, A_p0, A_y2, A_y1, A_y0, B_p, B_y1, B_y0, B_ym1 = ops
    M_p = A_p1 + (k**2) * A_p0 + k * B_p
    M_y = (1.0 / k**2) * A_y2 + 2.0 * A_y1 + (k**2) * A_y0 + k * B_y1 + B_y0 + (1.0 / k) * B_ym1
    P_py = Q_p.T @ np.diag(w * p_vals) @ Q_y
    Lp = np.linalg.cholesky(M_p)
    Ly = np.linalg.cholesky(M_y)
    T = np.linalg.solve(Ly, np.linalg.solve(Lp, P_py).T).T
    if not return_modes:
        return 0.5 * np.linalg.svd(T, compute_uv=False)[0]
    U, s, Vt = np.linalg.svd(T, full_matrices=False)
    f_c = np.linalg.solve(Lp.T, U[:, 0])
    g_c = np.linalg.solve(Ly.T, Vt[0, :])
    return 0.5 * s[0], Q_p @ f_c, Q_y @ g_c


def mu_3d_angle_eval(k, theta, p_vals, ops):
    """Exact 3D solenoidal Rayleigh quotient at arbitrary wavevector angle theta in [0, pi/2]."""
    xi, D, w, Q_p, Q_y, A_p1, A_p0, A_y2, A_y1, A_y0, B_p, B_y1, B_y0, B_ym1 = ops
    M_p = A_p1 + (k**2) * A_p0 + k * B_p
    M_y = (1.0 / k**2) * A_y2 + 2.0 * A_y1 + (k**2) * A_y0 + k * B_y1 + B_y0 + (1.0 / k) * B_ym1
    Wp = np.diag(w * p_vals)
    P_py = Q_p.T @ Wp @ Q_y
    S_yy = Q_y.T @ (Wp @ D - D.T @ Wp) @ Q_y
    Lp = np.linalg.cholesky(M_p)
    Ly = np.linalg.cholesky(M_y)
    T1 = np.linalg.solve(Ly, np.linalg.solve(Lp, P_py).T).T
    T2 = np.linalg.solve(Ly, np.linalg.solve(Ly, S_yy).T).T
    n_p, n_y = T1.shape
    H = np.zeros((n_p + n_y, n_p + n_y), dtype=np.complex128)
    H[:n_p, n_p:] = -0.5 * np.sin(theta) * T1
    H[n_p:, :n_p] = -0.5 * np.sin(theta) * T1.T
    H[n_p:, n_p:] = (0.5 * np.cos(theta) / k) * (1j * T2)
    return float(np.max(np.abs(eigh(H, eigvals_only=True))))


def build_inf_rational_ops(N, L=2.5):
    """Rational Chebyshev mapping xi = L t / (1 - t) on [0, inf) for smooth decaying profiles."""
    t, Dt, wt = cheb_diff_01(N)
    fac = (1.0 - t)**2 / L
    Dxi = np.diag(fac) @ Dt
    Dxi2 = Dxi @ Dxi
    idx = np.arange(0, N)
    xi = L * t[idx] / (1.0 - t[idx])
    wxi = wt[idx] * L / (1.0 - t[idx])**2
    Q_p = np.eye(N + 1)[:, 1:N]
    C_bc = np.vstack([np.eye(1, N + 1, 0), Dxi[0:1, :], np.eye(1, N + 1, N)])
    _, _, Vt = np.linalg.svd(C_bc, full_matrices=True)
    Q_y = Vt[3:, :].T
    W = np.diag(wxi)
    Qp_r = Q_p[idx, :]
    Qy_r = Q_y[idx, :]
    Dp_r = (Dxi @ Q_p)[idx, :]
    Dy1_r = (Dxi @ Q_y)[idx, :]
    Dy2_r = (Dxi2 @ Q_y)[idx, :]
    A_p1 = Dp_r.T @ W @ Dp_r
    A_p0 = Qp_r.T @ W @ Qp_r
    A_y2 = Dy2_r.T @ W @ Dy2_r
    A_y1 = Dy1_r.T @ W @ Dy1_r
    A_y0 = Qy_r.T @ W @ Qy_r
    return xi, wxi, Qp_r, Qy_r, Dy1_r, A_p1, A_p0, A_y2, A_y1, A_y0


def mu_roll_inf(k, p_vals, ops):
    xi, wxi, Qp_r, Qy_r, Dy1_r, A_p1, A_p0, A_y2, A_y1, A_y0 = ops
    M_p = A_p1 + (k**2) * A_p0
    M_y = (1.0 / k**2) * A_y2 + 2.0 * A_y1 + (k**2) * A_y0
    P_py = Qp_r.T @ np.diag(wxi * p_vals) @ Qy_r
    Lp = np.linalg.cholesky(M_p)
    Ly = np.linalg.cholesky(M_y)
    T = np.linalg.solve(Ly, np.linalg.solve(Lp, P_py).T).T
    return 0.5 * np.linalg.svd(T, compute_uv=False)[0]


def mu_3d_inf_angle(k, theta, p_vals, ops):
    xi, wxi, Qp_r, Qy_r, Dy1_r, A_p1, A_p0, A_y2, A_y1, A_y0 = ops
    M_p = A_p1 + (k**2) * A_p0
    M_y = (1.0 / k**2) * A_y2 + 2.0 * A_y1 + (k**2) * A_y0
    Wp = np.diag(wxi * p_vals)
    P_py = Qp_r.T @ Wp @ Qy_r
    S_yy = Qy_r.T @ Wp @ Dy1_r - Dy1_r.T @ Wp @ Qy_r
    Lp = np.linalg.cholesky(M_p)
    Ly = np.linalg.cholesky(M_y)
    T1 = np.linalg.solve(Ly, np.linalg.solve(Lp, P_py).T).T
    T2 = np.linalg.solve(Ly, np.linalg.solve(Ly, S_yy).T).T
    n_p, n_y = T1.shape
    H = np.zeros((n_p + n_y, n_p + n_y), dtype=np.complex128)
    H[:n_p, n_p:] = -0.5 * np.sin(theta) * T1
    H[n_p:, :n_p] = -0.5 * np.sin(theta) * T1.T
    H[n_p:, n_p:] = (0.5 * np.cos(theta) / k) * (1j * T2)
    return float(np.max(np.abs(eigh(H, eigvals_only=True))))


def verify_theorem2_wall_bounds():
    print("=" * 78)
    print("VERIFICATION 1: Theorem 2(B) Smooth-Channel Wall-Dissipation Bounds & RRT")
    print("=" * 78)

    # 1a. Closed-form analytical bounds & exact algebraic match to Ramos-Rosa-Temam (math-ph/0612043)
    mu_elem_3d = np.sqrt(2.0) / (np.pi**2)
    C_wall_elem_3d = (2.0 / 3.0)**1.5 / np.sqrt(mu_elem_3d)
    Cf_up_elem_3d = (27.0 / 8.0) * mu_elem_3d
    rrt_mean_vel_const = (2.0**1.25) * np.pi / (3.0**1.5)
    rrt_Cf_const = 27.0 * np.sqrt(2.0) / (8.0 * np.pi**2)
    assert abs(C_wall_elem_3d - rrt_mean_vel_const) < 1e-14
    assert abs(Cf_up_elem_3d - rrt_Cf_const) < 1e-14
    yp_elem_3d = 0.5 * np.sqrt(3.0 / mu_elem_3d)

    beta1 = brentq(lambda b: np.cos(b) * np.cosh(b) + 1.0, 1.5, 2.5, xtol=1e-15)
    assert abs(beta1 - 1.875104068711961) < 1e-12
    a_cant = 1.0 / (np.pi * np.sqrt(2.0 * beta1**2 + 0.5 * np.pi**2))
    b_cant = 1.0 / (2.0 * np.sqrt(2.0) * beta1**2)
    mu_cant = a_cant / np.sqrt(1.0 - (b_cant**2) / (4.0 * a_cant**2))
    C_wall_cant = (2.0 / 3.0)**1.5 / np.sqrt(mu_cant)
    Cf_up_cant = (27.0 / 8.0) * mu_cant
    yp_cant = 0.5 * np.sqrt(3.0 / mu_cant)
    print(f"[Analytical 3D Wirtinger] mu <= {mu_elem_3d:.10f}, C_wall = {C_wall_elem_3d:.8f} (= RRT 2^(5/4)pi/3^(3/2)), "
          f"y+_* = {yp_elem_3d:.4f}, C_f^* <= {Cf_up_elem_3d:.6f} (= RRT 27*sqrt(2)/(8*pi^2))")
    print(f"[Analytical Cantilever  ] beta1 = {beta1:.10f}, mu <= {mu_cant:.10f}, C_wall = {C_wall_cant:.8f}, "
          f"y+_* = {yp_cant:.4f}, C_f^* <= {Cf_up_cant:.6f}")
    assert abs(mu_elem_3d - 0.1432897921) < 1e-9
    assert abs(C_wall_elem_3d - 1.43798874) < 1e-7
    assert abs(mu_cant - 0.1098662679) < 1e-9
    assert abs(C_wall_cant - 1.64221844) < 1e-7

    # 1b. Exact Dirichlet-to-Neumann half-line tail energy identity check
    for k_test in [0.5, 1.2, 3.7]:
        g1, gp1 = 1.35, -0.72
        c0, c1 = g1, gp1 + k_test * g1
        num_int, _ = quad(
            lambda s: (((-2 * k_test * c1 + k_test**2 * c0 + k_test**2 * c1 * s)**2) / k_test**2
                       + 2.0 * ((c1 - k_test * c0 - k_test * c1 * s)**2)
                       + k_test**2 * ((c0 + c1 * s)**2)) * np.exp(-2.0 * k_test * s),
            0.0, np.inf, epsabs=1e-13, epsrel=1e-13
        )
        exact_int = 2.0 * k_test * g1**2 + 2.0 * g1 * gp1 + (2.0 / k_test) * gp1**2
        assert abs(num_int - exact_int) < 1e-12
    print("[DtN Half-Line Identity ] Verified tail energy 2k g1^2 + 2 g1 g1' + (2/k) g1'^2 to <1e-12.")

    # 1c. Spectral 3D solenoidal eigenvalue for linear profile p = 1_{[0,1]} on [0, 1] and [0, inf)
    vals_01 = []
    vals_inf = []
    for N in [16, 20, 24]:
        ops_01 = build_wall_layer_ops(N, use_dtn=False)
        ops_hl = build_wall_layer_ops(N, use_dtn=True)
        p1 = np.ones(N + 1)
        r01 = minimize_scalar(lambda lk: -mu_roll_eval(np.exp(lk), p1, ops_01),
                              bounds=(-2, 2), method='bounded', options={'xatol': 1e-13})
        rhl = minimize_scalar(lambda lk: -mu_roll_eval(np.exp(lk), p1, ops_hl),
                              bounds=(-2, 2), method='bounded', options={'xatol': 1e-13})
        vals_01.append((-r01.fun, np.exp(r01.x)))
        vals_inf.append((-rhl.fun, np.exp(rhl.x)))
    assert abs(vals_01[-1][0] - vals_01[-2][0]) < 1e-9
    assert abs(vals_inf[-1][0] - vals_inf[-2][0]) < 1e-9
    mu_01, k_01 = vals_01[-1]
    mu_hl, k_hl = vals_inf[-1]
    C_wall_01 = (2.0 / 3.0)**1.5 / np.sqrt(mu_01)
    C_wall_hl = (2.0 / 3.0)**1.5 / np.sqrt(mu_hl)
    yp_01 = 0.5 * np.sqrt(3.0 / mu_01)
    yp_hl = 0.5 * np.sqrt(3.0 / mu_hl)
    Cf_up_01 = (27.0 / 8.0) * mu_01
    Cf_up_hl = (27.0 / 8.0) * mu_hl

    # Global k-scan on [1e-3, 30] confirming unimodality & global maximum over all (k, theta)
    ks_scan = np.geomspace(1e-3, 30.0, 80)
    ops_check = build_wall_layer_ops(24, use_dtn=True)
    p1_c = np.ones(25)
    assert max(mu_roll_eval(k, p1_c, ops_check) for k in ks_scan) <= mu_hl + 1e-12
    mu_theta_vals = []
    for th in np.linspace(0.0, 0.5 * np.pi, 10):
        rth = minimize_scalar(lambda lk: -mu_3d_angle_eval(np.exp(lk), th, p1_c, ops_check),
                              bounds=(-2, 2), method='bounded', options={'xatol': 1e-11})
        mu_theta_vals.append(-rth.fun)
    assert all(mu_theta_vals[i] <= mu_theta_vals[i + 1] + 1e-10 for i in range(len(mu_theta_vals) - 1))
    assert abs(mu_theta_vals[-1] - mu_hl) < 1e-10

    print(f"[3D Finite Strip [0,1]  ] mu_3D^[0,1][1] = {mu_01:.10f} (k={k_01:.6f}), C_wall = {C_wall_01:.8f}, y+_* = {yp_01:.4f}, C_f^* <= {Cf_up_01:.6f}")
    print(f"[3D Half-Line   [0,inf) ] mu_3D^inf[1]   = {mu_hl:.10f} (k={k_hl:.6f}), C_wall = {C_wall_hl:.8f}, y+_* = {yp_hl:.4f}, C_f^* <= {Cf_up_hl:.6f}")
    print(f"                          (Verified global k-max & monotonic theta -> 90 deg; 2D mu={mu_theta_vals[0]:.6f})")
    assert abs(mu_01 - 0.0570404066) < 1e-8
    assert abs(C_wall_01 - 2.27914421) < 1e-6
    assert abs(mu_hl - 0.0346704907) < 1e-8
    assert abs(C_wall_hl - 2.92336550) < 1e-6
    assert mu_01 > mu_hl and mu_hl < mu_cant < mu_elem_3d

    # 1d. Attainment certificate specifically for inequality (2.9) with p = 1_{[0,1]} on [0, 1]
    ops_sh = build_wall_layer_ops(24, use_dtn=False)
    xi_s, D_s, w_s = ops_sh[0], ops_sh[1], ops_sh[2]
    p1_s = np.ones_like(xi_s)
    mu_s, f_mode, g_mode = mu_roll_eval(k_01, p1_s, ops_sh, return_modes=True)
    df_s = D_s @ f_mode
    dg_s = D_s @ g_mode
    d2g_s = D_s @ dg_s
    E_mode = np.sum(w_s * (df_s**2 + k_01**2 * f_mode**2 + (d2g_s**2) / k_01**2 + 2.0 * dg_s**2 + k_01**2 * g_mode**2))
    num_mode = np.sum(w_s * f_mode * g_mode)
    if num_mode < 0:
        f_mode = -f_mode
        num_mode = -num_mode
    assert abs(num_mode / E_mode - mu_s) < 1e-8
    Cf_test = 0.01
    X_opt = np.sqrt(C_wall_01 * (Cf_test**1.5))
    c_opt = 1.0 / ((mu_s**2 * X_opt**2)**(1.0 / 3.0))
    ubar_p = np.sqrt(0.25 * c_opt) * X_opt * np.ones_like(xi_s)
    bar_D_num = (2.0 / c_opt) * float(np.sum(w_s * ubar_p**2))
    A_roll = np.sqrt(0.25 * c_opt / E_mode) * X_opt
    Nz_sh = 16
    z_sh = np.linspace(0.0, 2.0 * np.pi / k_01, Nz_sh, endpoint=False)
    cos_kz = np.cos(k_01 * z_sh)
    sin_kz = np.sin(k_01 * z_sh)
    ux_t = A_roll * np.sqrt(2.0) * np.outer(f_mode, cos_kz)
    uy_t = -A_roll * np.sqrt(2.0) * np.outer(g_mode, cos_kz)
    uz_t = (A_roll * np.sqrt(2.0) / k_01) * np.outer(dg_s, sin_kz)
    dux_dy = A_roll * np.sqrt(2.0) * np.outer(df_s, cos_kz)
    dux_dz = -A_roll * np.sqrt(2.0) * k_01 * np.outer(f_mode, sin_kz)
    duy_dy = -A_roll * np.sqrt(2.0) * np.outer(dg_s, cos_kz)
    duy_dz = A_roll * np.sqrt(2.0) * k_01 * np.outer(g_mode, sin_kz)
    duz_dy = (A_roll * np.sqrt(2.0) / k_01) * np.outer(d2g_s, sin_kz)
    duz_dz = A_roll * np.sqrt(2.0) * np.outer(dg_s, cos_kz)
    assert np.max(np.abs(duy_dy + duz_dz)) < 1e-13
    assert np.max(np.abs(ux_t[0, :])) < 1e-15 and np.max(np.abs(uy_t[0, :])) < 1e-15 and np.max(np.abs(uz_t[0, :])) < 1e-15
    grad_t2_zavg = np.mean(dux_dy**2 + dux_dz**2 + duy_dy**2 + duy_dz**2 + duz_dy**2 + duz_dz**2, axis=1)
    tilde_D_num = (2.0 / c_opt) * float(np.sum(w_s * grad_t2_zavg))
    reynolds_term = 2.0 * float(np.sum(w_s * np.mean(-ux_t * uy_t, axis=1)))
    visc_mean_term = (2.0 / c_opt) * float(np.sum(w_s * ubar_p))
    Cf_achieved = reynolds_term + visc_mean_term
    assert abs(bar_D_num + tilde_D_num - X_opt**2) / (X_opt**2) < 1e-10
    assert abs(Cf_achieved / Cf_test - 1.0) < 1e-8
    print(f"[Inequality (2.9) Check ] Attainment for p=1_[0,1] on [0,1] (3D div-free mean+roll): "
          f"D_tot={bar_D_num+tilde_D_num:.6e}, Cf_achieved/Cf = {Cf_achieved/Cf_test:.10f}")

    # 1e. Smooth exponential & globally-verified Laguerre profiles on [0, inf)
    def global_max_mu_inf(p_vals, ops_eval, ks_grid):
        vals = [mu_roll_inf(k, p_vals, ops_eval) for k in ks_grid]
        peak_idxs = [i for i in range(1, len(vals) - 1) if vals[i] >= vals[i - 1] and vals[i] >= vals[i + 1]]
        if not peak_idxs:
            peak_idxs = [int(np.argmax(vals))]
        best_mu, best_k = -1.0, 0.0
        peaks = []
        for idx in peak_idxs:
            lo = np.log(ks_grid[max(0, idx - 1)])
            hi = np.log(ks_grid[min(len(ks_grid) - 1, idx + 1)])
            r = minimize_scalar(lambda lk: -mu_roll_inf(np.exp(lk), p_vals, ops_eval),
                                bounds=(lo, hi), method='bounded', options={'xatol': 1e-12})
            peaks.append((float(np.exp(r.x)), float(-r.fun)))
            if -r.fun > best_mu:
                best_mu, best_k = float(-r.fun), float(np.exp(r.x))
        assert best_mu >= max(vals) - 1e-12
        return best_mu, best_k, peaks

    ops_inf = build_inf_rational_ops(48, L=2.0)
    ops_inf_c = build_inf_rational_ops(36, L=2.5)
    xi_i, wxi_i = ops_inf[0], ops_inf[1]
    p_exp = np.exp(-xi_i)
    assert abs(np.sum(wxi_i * p_exp) - 1.0) < 1e-12
    I2_exp = float(np.sum(wxi_i * p_exp**2))
    assert abs(I2_exp - 0.5) < 1e-12
    mu_exp, k_exp, _ = global_max_mu_inf(p_exp, ops_inf, ks_scan)
    prod_exp = mu_exp * I2_exp
    C_wall_exp = (2.0 / 3.0)**1.5 / np.sqrt(prod_exp)
    Cf_up_exp = (27.0 / 8.0) * prod_exp
    mu_exp_c, _, _ = global_max_mu_inf(np.exp(-ops_inf_c[0]), ops_inf_c, ks_scan)
    assert abs(mu_exp - mu_exp_c) < 1e-10
    for th in [0.0, 0.25 * np.pi]:
        assert max(mu_3d_inf_angle(k, th, p_exp, ops_inf) for k in ks_scan[::2]) < mu_exp
    print(f"[Smooth Exp p=e^(-xi)   ] mu*I2 = {prod_exp:.10f} (k={k_exp:.6f}), C_wall = {C_wall_exp:.8f}, "
          f"C_f^* <= {Cf_up_exp:.6f} (f_D^* <= {4*Cf_up_exp:.6f})")
    assert abs(prod_exp - 0.025762464) < 1e-8
    assert abs(C_wall_exp - 3.39132501) < 1e-6

    c_lag = np.array([0.05432824, -0.31065200, 0.06470367])
    xi_fine = np.linspace(0.0, 30.0, 20000)
    assert np.min((1.0 + c_lag[0] * xi_fine + c_lag[1] * xi_fine**2 + c_lag[2] * xi_fine**3) * np.exp(-xi_fine)) > 0.0
    p_lag_raw = (1.0 + c_lag[0] * xi_i + c_lag[1] * xi_i**2 + c_lag[2] * xi_i**3) * np.exp(-xi_i)
    p_lag = p_lag_raw / np.sum(wxi_i * p_lag_raw)
    I2_lag = float(np.sum(wxi_i * p_lag**2))
    mu_lag, k_lag, peaks_lag = global_max_mu_inf(p_lag, ops_inf, ks_scan)
    p_lag_c = (1.0 + c_lag[0] * ops_inf_c[0] + c_lag[1] * ops_inf_c[0]**2 + c_lag[2] * ops_inf_c[0]**3) * np.exp(-ops_inf_c[0])
    p_lag_c /= np.sum(ops_inf_c[1] * p_lag_c)
    mu_lag_c, _, _ = global_max_mu_inf(p_lag_c, ops_inf_c, ks_scan)
    assert abs(mu_lag - mu_lag_c) < 1e-9
    for th in np.linspace(0.0, 0.5 * np.pi, 7):
        max_th = max(mu_3d_inf_angle(k, th, p_lag, ops_inf) for k in ks_scan[::2])
        assert max_th <= mu_lag + 1e-9
    prod_lag = mu_lag * I2_lag
    C_wall_lag = (2.0 / 3.0)**1.5 / np.sqrt(prod_lag)
    Cf_up_lag = (27.0 / 8.0) * prod_lag
    print(f"[Smooth Laguerre p_opt  ] mu*I2 = {prod_lag:.10f} (I2={I2_lag:.6f}, dual peaks k={[round(pk[0],4) for pk in peaks_lag]}), "
          f"C_wall = {C_wall_lag:.8f}, C_f^* <= {Cf_up_lag:.6f} (f_D^* <= {4*Cf_up_lag:.6f})")
    print(f"[Improvement vs RRT 06  ] C_wall ratio = {C_wall_lag / rrt_mean_vel_const:.4f}x | "
          f"C_f^* ceiling reduction = {rrt_Cf_const / Cf_up_lag:.4f}x (0.483603 -> {Cf_up_lag:.6f})")
    assert abs(prod_lag - 0.022066600) < 1e-7
    assert abs(C_wall_lag - 3.66433696) < 1e-5

    # 1f. Laminar plane Poiseuille & empirical Reichardt turbulent channel checks
    for Re in [100.0, 1000.0, 10000.0, 100000.0]:
        Cf = 12.0 / Re
        c_lam = 5.0
        dH = 2.0 * c_lam / Re
        D_exact = 0.5 * c_lam * Cf**2 * (1.0 - dH + dH**2 / 3.0)
        D_lb = 0.5 * c_lam * ((1.0 - c_lam / Re)**2) * Cf**2
        assert D_exact >= D_lb
        if Re == 100000.0:
            assert abs(D_exact / D_lb - 1.0) < 1e-8
            print(f"[Laminar Poiseuille     ] Re=1e5, c=5: D_exact/D_lb = {D_exact/D_lb:.10f} (2nd-order asymptotic)")

    kap = 0.41
    U_plus = lambda y: (1.0 / kap) * np.log(1.0 + kap * y) + 7.8 * (1.0 - np.exp(-y / 11.0) - (y / 11.0) * np.exp(-0.33 * y))
    dU_plus = lambda y: 1.0 / (1.0 + kap * y) + 7.8 * ((1.0 / 11.0) * np.exp(-y / 11.0) - (1.0 / 11.0) * np.exp(-0.33 * y) + (0.33 / 11.0) * y * np.exp(-0.33 * y))
    for Re_tau in [1000.0, 5200.0, 1e6]:
        Ub_plus, _ = quad(lambda y: U_plus(y) / Re_tau, 0.0, Re_tau, limit=200)
        Cf = 2.0 / (Ub_plus**2)
        int_30, _ = quad(lambda y: (1.0 - y / Re_tau) * dU_plus(y), 0.0, 30.0)
        coeff_30 = int_30 / np.sqrt(2.0)
        assert coeff_30 > C_wall_lag
        if Re_tau in (1000.0, 1e6):
            print(f"[Reichardt Smooth Bench ] Re_tau={Re_tau:7.0f}, Cf={Cf:.5e}: D(y+<=30)/Cf^1.5 = {coeff_30:.3f} > C_wall_opt = {C_wall_lag:.3f}")


# =============================================================================
# 2. Theorem 1 & Theorem 4: Boundary-Conforming Spectral Rough-Channel Solver
# =============================================================================

class RoughChannel2D:
    """Boundary-conforming Fourier-Chebyshev spectral solver on y in (h_-(x), h_+(x)), x in T_{Lx}."""

    def __init__(self, Nx, Ny, Lx, hm_fn, hp_fn):
        self.Nx, self.Ny, self.Lx = Nx, Ny, Lx
        self.x, self.Dx_1d, self.wx = fourier_diff(Nx, Lx)
        self.eta, self.De_1d, self.we = cheb_diff_m11(Ny)
        self.hm = hm_fn(self.x)
        self.hp = hp_fn(self.x)
        self.hmp = self.Dx_1d @ self.hm
        self.hpp = self.Dx_1d @ self.hp
        self.m = 0.5 * (self.hp + self.hm)
        self.d = 0.5 * (self.hp - self.hm)
        self.mp = 0.5 * (self.hpp + self.hmp)
        self.dp = 0.5 * (self.hpp - self.hmp)

        self.X = np.outer(self.x, np.ones(Ny + 1))
        self.ETA = np.outer(np.ones(Nx), self.eta)
        self.Y = self.m[:, None] + self.d[:, None] * self.ETA
        self.S = self.mp[:, None] + self.dp[:, None] * self.ETA
        self.D_grid = self.d[:, None] * np.ones((1, Ny + 1))
        self.W2d = (self.wx * self.d)[:, None] * self.we[None, :]
        self.w_flat = self.W2d.ravel()
        self.vol = float(np.sum(self.w_flat))
        self.M = Nx * (Ny + 1)

        Dx_tilde = np.kron(self.Dx_1d, np.eye(Ny + 1))
        D_eta = np.kron(np.eye(Nx), self.De_1d)
        inv_d = (1.0 / self.D_grid).ravel()
        s_over_d = (self.S / self.D_grid).ravel()
        self.Dy = inv_d[:, None] * D_eta
        self.Dx = Dx_tilde - s_over_d[:, None] * D_eta
        self.Lap = self.Dx @ self.Dx + self.Dy @ self.Dy

        self.bot_idx = np.arange(Nx) * (Ny + 1)
        self.top_idx = np.arange(Nx) * (Ny + 1) + Ny
        self.wall_idx = np.concatenate([self.bot_idx, self.top_idx])
        mask = np.ones(self.M, dtype=bool)
        mask[self.wall_idx] = False
        self.int_idx = np.where(mask)[0]

        self.ds_bot = np.sqrt(1.0 + self.hmp**2) * self.wx
        self.nx_bot = -self.hmp / np.sqrt(1.0 + self.hmp**2)
        self.ny_bot = 1.0 / np.sqrt(1.0 + self.hmp**2)
        self.tx_bot = self.ny_bot
        self.ty_bot = -self.nx_bot
        self.ds_top = np.sqrt(1.0 + self.hpp**2) * self.wx
        self.nx_top = self.hpp / np.sqrt(1.0 + self.hpp**2)
        self.ny_top = -1.0 / np.sqrt(1.0 + self.hpp**2)
        self.tx_top = -self.ny_top
        self.ty_top = self.nx_top

        # P_N - P_{N-2} pressure interpolation matrix (eliminates T_Ny spurious pressure mode)
        n_int = Ny - 1
        eta_int = self.eta[1:Ny]
        V_int = np.cos(np.outer(np.arccos(np.clip(eta_int, -1.0, 1.0)), np.arange(n_int)))
        V_all = np.cos(np.outer(np.arccos(np.clip(self.eta, -1.0, 1.0)), np.arange(n_int)))
        I_p2v = V_all @ np.linalg.inv(V_int)
        self.Mp = Nx * n_int
        self.P2V = np.kron(np.eye(Nx), I_p2v)
        self.Dx_p = self.Dx @ self.P2V
        self.Dy_p = self.Dy @ self.P2V
        self.w_p = self.P2V.T @ self.w_flat

    def solve_harmonic_potential(self, Q):
        """Solve periodic Neumann Delta psi = 0, d_n psi = -n_x on S_w, int psi dV = 0."""
        A = self.Lap.copy()
        rhs = np.zeros(self.M)
        for i, idx in enumerate(self.bot_idx):
            A[idx, :] = -self.hmp[i] * self.Dx[idx, :] + self.Dy[idx, :]
            rhs[idx] = self.hmp[i]
        for i, idx in enumerate(self.top_idx):
            A[idx, :] = self.hpp[i] * self.Dx[idx, :] - self.Dy[idx, :]
            rhs[idx] = -self.hpp[i]
        A_aug = np.zeros((self.M + 1, self.M + 1))
        A_aug[:self.M, :self.M] = A
        A_aug[self.int_idx, self.M] = 1.0
        A_aug[self.M, :self.M] = self.w_flat / self.vol
        rhs_aug = np.zeros(self.M + 1)
        rhs_aug[:self.M] = rhs
        sol = solve(A_aug, rhs_aug)
        psi = sol[:self.M]
        assert abs(sol[self.M]) < 1e-12

        dpsi_x = self.Dx @ psi
        dpsi_y = self.Dy @ psi
        Ub = self.Lx * Q / self.vol
        K_om = 1.0 - np.sum(self.w_flat * (dpsi_x**2 + dpsi_y**2)) / self.vol
        K_om_alt = np.sum(self.w_flat * ((1.0 + dpsi_x)**2 + dpsi_y**2)) / self.vol
        assert abs(K_om - K_om_alt) < 1e-12

        u_phi = (Ub / K_om) * (1.0 + dpsi_x)
        v_phi = (Ub / K_om) * dpsi_y
        p_phi = -0.5 * (u_phi**2 + v_phi**2)
        div_err = float(np.max(np.abs(self.Dx @ u_phi + self.Dy @ v_phi)))
        un_err = float(max(
            np.max(np.abs(u_phi[self.bot_idx] * self.nx_bot + v_phi[self.bot_idx] * self.ny_bot)),
            np.max(np.abs(u_phi[self.top_idx] * self.nx_top + v_phi[self.top_idx] * self.ny_top)),
        ))
        flux_err = abs(float(np.sum(self.w_flat * u_phi)) / self.Lx - Q)
        F_p_phi = -(float(np.sum(self.ds_bot * p_phi[self.bot_idx] * self.nx_bot))
                    + float(np.sum(self.ds_top * p_phi[self.top_idx] * self.nx_top)))

        Sxx = self.Dx @ u_phi
        Sxy = self.Dy @ u_phi
        Syx = self.Dx @ v_phi
        Syy = self.Dy @ v_phi
        lam_max = np.sqrt(0.25 * (Sxx - Syy)**2 + 0.25 * (Sxy + Syx)**2)
        Lambda_phi = float(np.max(lam_max))
        G_om = float(np.sum(self.w_flat * lam_max)) / (self.Lx * Ub)

        return {
            'psi': psi, 'u_phi': u_phi, 'v_phi': v_phi, 'p_phi': p_phi,
            'Ub': Ub, 'K_om': K_om, 'Lambda_phi': Lambda_phi, 'G_om': G_om,
            'Sxx': Sxx, 'Sxy': Sxy, 'Syx': Syx, 'Syy': Syy,
            'div_err': div_err, 'un_err': un_err, 'flux_err': flux_err, 'F_p_phi': F_p_phi
        }

    def solve_stokes(self, Q, nu=1.0):
        """Solve exact linear Stokes flow (Re = 0) at fixed bulk flow rate Q."""
        M, Mp = self.M, self.Mp
        Ntot = 2 * M + Mp + 2
        J = np.zeros((Ntot, Ntot))
        Ju_u = -nu * self.Lap
        Ju_p = self.Dx_p.copy()
        Ju_g = -np.ones(M)
        Jv_v = -nu * self.Lap
        Jv_p = self.Dy_p.copy()
        for idx in self.wall_idx:
            Ju_u[idx, :] = 0.0; Ju_u[idx, idx] = 1.0; Ju_p[idx, :] = 0.0; Ju_g[idx] = 0.0
            Jv_v[idx, :] = 0.0; Jv_v[idx, idx] = 1.0; Jv_p[idx, :] = 0.0
        J[0:M, 0:M] = Ju_u; J[0:M, 2*M:2*M+Mp] = Ju_p; J[0:M, 2*M+Mp] = Ju_g
        J[M:2*M, M:2*M] = Jv_v; J[M:2*M, 2*M:2*M+Mp] = Jv_p
        J[2*M:2*M+Mp, 0:M] = self.Dx[self.int_idx, :]
        J[2*M:2*M+Mp, M:2*M] = self.Dy[self.int_idx, :]
        J[2*M:2*M+Mp, 2*M+Mp+1] = 1.0
        J[2*M+Mp, 0:M] = self.w_flat
        J[2*M+Mp+1, 2*M:2*M+Mp] = self.w_p / self.vol
        rhs = np.zeros(Ntot)
        rhs[2*M+Mp] = self.Lx * Q
        st = solve(J, rhs)
        u = st[0:M]
        v = st[M:2*M]
        p = self.P2V @ st[2*M:2*M+Mp]
        gam = float(st[2*M+Mp])
        return u, v, p, gam

    def solve_steady_NS_continuation(self, Re_list, H, Q):
        """
        Solve steady 2D incompressible NS in primitive variables (P_N - P_{N-2} + pressure-mean
        Lagrange multiplier, zero spurious modes) by Newton continuation over Re_list.
        """
        M, Mp = self.M, self.Mp
        Div_u = self.Dx[self.int_idx, :]
        Div_v = self.Dy[self.int_idx, :]
        Ntot = 2 * M + Mp + 2
        Ub = self.Lx * Q / self.vol
        state = np.zeros(Ntot)
        results = []

        for Re in Re_list:
            nu = 2.0 * H * Ub / Re
            for it in range(16):
                u = state[0:M]
                v = state[M:2*M]
                p_int = state[2*M:2*M+Mp]
                gam = state[2*M+Mp]
                mu_p = state[2*M+Mp+1]

                ux = self.Dx @ u
                uy = self.Dy @ u
                vx = self.Dx @ v
                vy = self.Dy @ v

                Ru = u * ux + v * uy + self.Dx_p @ p_int - nu * (self.Lap @ u) - gam
                Ru[self.wall_idx] = u[self.wall_idx]
                Rv = u * vx + v * vy + self.Dy_p @ p_int - nu * (self.Lap @ v)
                Rv[self.wall_idx] = v[self.wall_idx]
                Rc = Div_u @ u + Div_v @ v + mu_p
                R_flux = np.dot(self.w_flat, u) - self.Lx * Q
                R_pmean = np.dot(self.w_p, p_int) / self.vol
                R = np.concatenate([Ru, Rv, Rc, [R_flux, R_pmean]])
                res_norm = float(np.max(np.abs(R)))
                if it > 0 and res_norm < 1e-12:
                    break

                J = np.zeros((Ntot, Ntot))
                Ju_u = np.diag(ux) + u[:, None] * self.Dx + v[:, None] * self.Dy - nu * self.Lap
                Ju_v = np.diag(uy)
                Ju_p = self.Dx_p.copy()
                Ju_g = -np.ones(M)
                for idx in self.wall_idx:
                    Ju_u[idx, :] = 0.0
                    Ju_u[idx, idx] = 1.0
                    Ju_v[idx, :] = 0.0
                    Ju_p[idx, :] = 0.0
                    Ju_g[idx] = 0.0
                J[0:M, 0:M] = Ju_u
                J[0:M, M:2*M] = Ju_v
                J[0:M, 2*M:2*M+Mp] = Ju_p
                J[0:M, 2*M+Mp] = Ju_g

                Jv_u = np.diag(vx)
                Jv_v = np.diag(vy) + u[:, None] * self.Dx + v[:, None] * self.Dy - nu * self.Lap
                Jv_p = self.Dy_p.copy()
                for idx in self.wall_idx:
                    Jv_u[idx, :] = 0.0
                    Jv_v[idx, :] = 0.0
                    Jv_v[idx, idx] = 1.0
                    Jv_p[idx, :] = 0.0
                J[M:2*M, 0:M] = Jv_u
                J[M:2*M, M:2*M] = Jv_v
                J[M:2*M, 2*M:2*M+Mp] = Jv_p

                J[2*M:2*M+Mp, 0:M] = Div_u
                J[2*M:2*M+Mp, M:2*M] = Div_v
                J[2*M:2*M+Mp, 2*M+Mp+1] = 1.0

                J[2*M+Mp, 0:M] = self.w_flat
                J[2*M+Mp+1, 2*M:2*M+Mp] = self.w_p / self.vol

                state += solve(J, -R)

            u = state[0:M]
            v = state[M:2*M]
            p = self.P2V @ state[2*M:2*M+Mp]
            gam = float(state[2*M+Mp])
            mu_p = float(state[2*M+Mp+1])
            results.append((Re, nu, u.copy(), v.copy(), p.copy(), gam, res_norm, abs(mu_p), it))
        return results

    def evaluate_diagnostics(self, pot, nu, u, v, p, gam):
        """Compute full Theorem 1 force/power identities, T_nl = T_xx + T_yy + T_xy, and wall shear."""
        w_flat = self.w_flat
        Ub = pot['Ub']
        u_phi, v_phi = pot['u_phi'], pot['v_phi']
        ux, uy = self.Dx @ u, self.Dy @ u
        vx, vy = self.Dx @ v, self.Dy @ v
        omega = vx - uy
        Sxx_u, Syy_u, Sxy_u = ux, vy, 0.5 * (uy + vx)
        twx_bot = 2.0 * nu * (Sxx_u[self.bot_idx] * self.nx_bot + Sxy_u[self.bot_idx] * self.ny_bot)
        twy_bot = 2.0 * nu * (Sxy_u[self.bot_idx] * self.nx_bot + Syy_u[self.bot_idx] * self.ny_bot)
        twx_top = 2.0 * nu * (Sxx_u[self.top_idx] * self.nx_top + Sxy_u[self.top_idx] * self.ny_top)
        twy_top = 2.0 * nu * (Sxy_u[self.top_idx] * self.nx_top + Syy_u[self.top_idx] * self.ny_top)
        tau_s_bot = twx_bot * self.tx_bot + twy_bot * self.ty_bot
        tau_s_top = twx_top * self.tx_top + twy_top * self.ty_top
        tau_id_err = float(np.max(np.abs(twx_bot - (-nu * omega[self.bot_idx] * self.ny_bot))))

        F_tot = self.vol * gam
        F_p = -(float(np.sum(self.ds_bot * p[self.bot_idx] * self.nx_bot))
                + float(np.sum(self.ds_top * p[self.top_idx] * self.nx_top)))
        F_tau = float(np.sum(self.ds_bot * twx_bot) + np.sum(self.ds_top * twx_top))

        uw, vw = u - u_phi, v - v_phi
        ortho = float(np.sum(w_flat * (u_phi * uw + v_phi * vw)))
        E_tot = 0.5 * float(np.sum(w_flat * (u**2 + v**2)))
        E_phi = 0.5 * float(np.sum(w_flat * (u_phi**2 + v_phi**2)))
        E_om = 0.5 * float(np.sum(w_flat * (uw**2 + vw**2)))

        W_pow = self.vol * Ub * gam
        eps_grad = nu * float(np.sum(w_flat * (ux**2 + uy**2 + vx**2 + vy**2)))
        eps_vort = nu * float(np.sum(w_flat * omega**2))
        T_vort_nl = -float(np.sum(w_flat * (u_phi * (v * omega) + v_phi * (-u * omega))))
        T_vort_visc = nu * float(np.sum(w_flat * (u_phi * (self.Dy @ omega) - v_phi * (self.Dx @ omega))))
        T_xx = -float(np.sum(w_flat * (pot['Sxx'] * uw**2)))
        T_yy = -float(np.sum(w_flat * (pot['Syy'] * vw**2)))
        T_xy = -float(np.sum(w_flat * ((pot['Sxy'] + pot['Syx']) * uw * vw)))
        T_nl = T_xx + T_yy + T_xy
        T_visc = float(
            np.sum(self.ds_bot * (u_phi[self.bot_idx] * twx_bot + v_phi[self.bot_idx] * twy_bot))
            + np.sum(self.ds_top * (u_phi[self.top_idx] * twx_top + v_phi[self.top_idx] * twy_top))
        )
        extra_tau = float(
            np.sum(self.ds_bot * ((u_phi[self.bot_idx] - Ub) * twx_bot + v_phi[self.bot_idx] * twy_bot))
            + np.sum(self.ds_top * ((u_phi[self.top_idx] - Ub) * twx_top + v_phi[self.top_idx] * twy_top))
        )
        visc_harm_ortho = nu * float(np.sum(w_flat * (ux * pot['Sxx'] + uy * pot['Sxy'] + vx * pot['Syx'] + vy * pot['Syy'])))

        return {
            'F_tot': F_tot, 'F_p': F_p, 'F_tau': F_tau,
            'W_pow': W_pow, 'eps_grad': eps_grad, 'eps_vort': eps_vort,
            'T_nl': T_nl, 'T_xx': T_xx, 'T_yy': T_yy, 'T_xy': T_xy,
            'T_visc': T_visc, 'T_vort_nl': T_vort_nl, 'T_vort_visc': T_vort_visc,
            'extra_tau': extra_tau, 'visc_harm_ortho': visc_harm_ortho,
            'ortho': ortho, 'E_tot': E_tot, 'E_phi': E_phi, 'E_om': E_om,
            'tau_id_err': tau_id_err, 'min_tau_bot': float(np.min(tau_s_bot)),
            'min_tau_top': float(np.min(tau_s_top)), 'min_u': float(np.min(u)),
            'uw': uw, 'vw': vw, 'ux': ux, 'uy': uy, 'vx': vx, 'vy': vy,
        }


def verify_theorem1_and_rough_NS():
    print("\n" + "=" * 78)
    print("VERIFICATION 2: Theorem 1 Potential, Ratchet & Symmetric Rough-Channel NS")
    print("=" * 78)

    # 2a. Symmetric sinusoidal channel small-roughness asymptotics
    H = 1.0
    Lx = 2.0 * np.pi
    kappa = 2.0 * np.pi / Lx
    Q = 2.0 * H * 1.0
    print("[Sinusoidal Asymptotics] Verifying 1 - K_Omega = (k^2 kappa / 2H) coth(kappa H) + O(k^4):")
    for k_amp in [0.005, 0.01, 0.02, 0.05, 0.15]:
        ch = RoughChannel2D(25, 20, Lx,
                            lambda x, a=k_amp: -H + a * np.cos(kappa * x),
                            lambda x, a=k_amp: H - a * np.cos(kappa * x))
        pot = ch.solve_harmonic_potential(Q)
        K_asym = 1.0 - (k_amp**2 * kappa / (2.0 * H)) / np.tanh(kappa * H)
        Lam_asym = pot['Ub'] * k_amp * (kappa**2) / np.tanh(kappa * H)
        rel_K = (1.0 - pot['K_om']) / (1.0 - K_asym) - 1.0
        assert abs(pot['F_p_phi']) < 1e-13
        assert pot['div_err'] < 1e-11 and pot['un_err'] < 1e-12
        if k_amp == 0.005:
            assert abs(rel_K) < 5e-6
        print(f"  k={k_amp:5.3f}: 1-K_Om={1-pot['K_om']:.6e} (asym={1-K_asym:.6e}, rel={rel_K:+.2e}) | "
              f"Lam_phi={pot['Lambda_phi']:.6f} (asym={Lam_asym:.6f}) | G_Om={pot['G_om']:.6f}")

    # 2b. Kumar-Eyink Dirichlet potential jump on asymmetric zero-end-slope ratchet (n_w . n_in = 0 holds)
    hm_zero_slope = lambda x: -H + 0.12 * np.cos(x) + 0.06 * (np.sin(2.0 * x) - 2.0 * np.sin(x))
    eta_x, Dx_c, _ = cheb_diff_m11(26)
    eta_y, De_c, _ = cheb_diff_m11(22)
    x_c = 0.5 * Lx * (eta_x + 1.0)
    Dx_c_phys = (2.0 / Lx) * Dx_c
    hm_c = hm_zero_slope(x_c)
    hmp_c = Dx_c_phys @ hm_c
    assert abs(hmp_c[0]) < 1e-12 and abs(hmp_c[-1]) < 1e-12
    d_c = 0.5 * (H - hm_c)
    mp_c = 0.5 * hmp_c
    dp_c = -0.5 * hmp_c
    Nx_c, Ny_c = len(x_c), len(eta_y)
    Mc = Nx_c * Ny_c
    S_c = mp_c[:, None] + dp_c[:, None] * np.outer(np.ones(Nx_c), eta_y)
    Dc_g = d_c[:, None] * np.ones((1, Ny_c))
    Dy_c = (1.0 / Dc_g).ravel()[:, None] * np.kron(np.eye(Nx_c), De_c)
    Dx_c2 = np.kron(Dx_c_phys, np.eye(Ny_c)) - (S_c / Dc_g).ravel()[:, None] * np.kron(np.eye(Nx_c), De_c)
    Lap_c = Dx_c2 @ Dx_c2 + Dy_c @ Dy_c
    A_ke = Lap_c.copy()
    rhs_ke = np.zeros(Mc)
    for i in range(Nx_c):
        ib = i * Ny_c
        it_ = i * Ny_c + (Ny_c - 1)
        A_ke[ib, :] = -hmp_c[i] * Dx_c2[ib, :] + Dy_c[ib, :]
        rhs_ke[ib] = hmp_c[i]
        A_ke[it_, :] = -Dy_c[it_, :]
        rhs_ke[it_] = 0.0
    for j in range(Ny_c):
        i0 = j
        i1 = (Nx_c - 1) * Ny_c + j
        A_ke[i0, :] = 0.0; A_ke[i0, i0] = 1.0; rhs_ke[i0] = 0.0
        A_ke[i1, :] = 0.0; A_ke[i1, i1] = 1.0; rhs_ke[i1] = 0.0
    phi_d = solve(A_ke, rhs_ke)
    u_ke_0 = 1.0 + (Dx_c2 @ phi_d)[0:Ny_c]
    u_ke_L = 1.0 + (Dx_c2 @ phi_d)[(Nx_c - 1) * Ny_c:Nx_c * Ny_c]
    ke_jump = float(np.max(np.abs(u_ke_L - u_ke_0)))
    assert ke_jump > 0.05
    print(f"[Kumar-Eyink vs Ours    ] Asymmetric zero-end-slope ratchet (n_w.n_in=0, no x-reflection):")
    print(f"  Kumar-Eyink Dirichlet jump max|u_phi(Lx,y)-u_phi(0,y)| = {ke_jump:.6f} (singular at seam!)")

    # 2c. Asymmetric ratchet channel: Stokes (forward & mirrored) + steady 2D NS (Re = 1, 20, 100, 250)
    hm_ratchet = lambda x: -H + 0.18 * np.cos(x) + 0.09 * np.sin(2.0 * x)
    hm_ratchet_rev = lambda x: -H + 0.18 * np.cos(x) - 0.09 * np.sin(2.0 * x)
    hp_flat = lambda x: np.full_like(x, H)

    ch = RoughChannel2D(31, 24, Lx, hm_ratchet, hp_flat)
    pot = ch.solve_harmonic_potential(Q)
    assert pot['div_err'] < 1e-10 and pot['un_err'] < 1e-12 and pot['flux_err'] < 1e-13 and abs(pot['F_p_phi']) < 1e-13
    print(f"[Periodic Harmonic Pot. ] Asymmetric ratchet: K_Om={pot['K_om']:.8f}, Lam_phi={pot['Lambda_phi']:.6f}, "
          f"G_Om={pot['G_om']:.6f}, d'Alembert F_p_phi={pot['F_p_phi']:.2e}")

    # Stokes (Re = 0) on forward and mirrored asymmetric ratchets
    u_st, v_st, p_st, gam_st = ch.solve_stokes(Q, nu=1.0)
    d_st = ch.evaluate_diagnostics(pot, 1.0, u_st, v_st, p_st, gam_st)
    ch_rev = RoughChannel2D(31, 24, Lx, hm_ratchet_rev, hp_flat)
    pot_rev = ch_rev.solve_harmonic_potential(Q)
    u_sr, v_sr, p_sr, gam_sr = ch_rev.solve_stokes(Q, nu=1.0)
    d_sr = ch_rev.evaluate_diagnostics(pot_rev, 1.0, u_sr, v_sr, p_sr, gam_sr)
    assert d_st['T_nl'] > 0.0 and d_sr['T_nl'] < 0.0
    assert abs(d_st['T_nl'] + d_sr['T_nl']) < 1e-12
    assert d_st['T_xx'] < 0.0 and d_st['T_yy'] < 0.0 and d_st['T_xy'] > 0.0
    print(f"[Ratchet Stokes (Re=0)  ] Forward:  T_nl={d_st['T_nl']:+.6e} (T_xx={d_st['T_xx']:+.6e}, "
          f"T_yy={d_st['T_yy']:+.6e}, T_xy={d_st['T_xy']:+.6e})")
    print(f"                          Mirrored: T_nl={d_sr['T_nl']:+.6e} (sign reversal |sum|={abs(d_st['T_nl']+d_sr['T_nl']):.2e})")

    print("[Asymmetric Ratchet NS  ] Steady 2D NS (P_N-P_{N-2}, Re=1, 20, 100, 250) with full T_nl split & wall shear:")
    ns_runs = ch.solve_steady_NS_continuation([1.0, 20.0, 100.0, 250.0], H, Q)
    Ub = pot['Ub']
    u_phi = pot['u_phi']
    w_flat = ch.w_flat

    for Re, nu, u, v, p, gam, res_norm, mu_p_err, n_it in ns_runs:
        d = ch.evaluate_diagnostics(pot, nu, u, v, p, gam)
        W_pow = d['W_pow']
        F_tot = d['F_tot']
        assert res_norm < 1e-11 and mu_p_err < 1e-6
        assert d['tau_id_err'] / F_tot < 1e-3
        assert abs(d['ortho']) < 1e-6
        assert abs(d['E_tot'] - (d['E_phi'] + d['E_om'])) < 1e-6
        assert abs(d['visc_harm_ortho']) / W_pow < 1e-5
        assert abs(F_tot - (d['F_p'] + d['F_tau'])) / F_tot < 1e-4
        assert abs(W_pow - d['eps_grad']) / W_pow < 1e-4
        assert abs(W_pow - d['eps_vort']) / W_pow < 1e-4
        assert abs(W_pow - (d['T_nl'] + d['T_visc'])) / W_pow < 1e-4
        assert abs(d['T_vort_nl'] - d['T_nl']) / W_pow < 1e-4
        assert abs(d['T_vort_visc'] - d['T_visc']) / W_pow < 1e-4
        assert abs(Ub * d['F_p'] - (d['T_nl'] + d['extra_tau'])) / W_pow < 1e-4
        assert d['T_nl'] <= 2.0 * pot['Lambda_phi'] * d['E_om'] + 1e-12
        assert d['T_nl'] <= pot['G_om'] * Lx * Ub * float(np.max(d['uw']**2 + d['vw']**2)) + 1e-12

        max_rel_err = max(abs(F_tot - d['F_p'] - d['F_tau']),
                          abs(W_pow - d['T_nl'] - d['T_visc']),
                          abs(Ub * d['F_p'] - d['T_nl'] - d['extra_tau']),
                          abs(d['visc_harm_ortho'])) / W_pow
        print(f"  Re={Re:5.1f} (it={n_it}, res={res_norm:.1e}): F_p/F={d['F_p']/F_tot:.4f}, T_nl/(Ub*F_p)={d['T_nl']/(Ub*d['F_p']):.4f}, "
              f"T_nl/W={d['T_nl']/W_pow:+.6f} [xx={d['T_xx']/W_pow:+.6f}, yy={d['T_yy']/W_pow:+.6f}, xy={d['T_xy']/W_pow:+.6f}], "
              f"min_tau=(b:{d['min_tau_bot']:+.5f}, t:{d['min_tau_top']:+.5f}), min_u={d['min_u']:+.5f}, err={max_rel_err:.2e}")

        if Re in (1.0, 20.0, 100.0):
            # Confirm NO separation (strictly positive wall shear on BOTH walls) yet T_nl > 0!
            assert d['min_tau_bot'] > 0.0 and d['min_tau_top'] > 0.0 and d['T_nl'] > 0.0
        if Re == 250.0:
            # Confirm leeward separation at Re = 250 AND substantial T_yy (negative) and T_xy (positive)
            assert d['min_tau_bot'] < 0.0 and d['min_u'] < -0.01
            assert d['T_yy'] < -0.1 * d['T_nl'] and d['T_xy'] > 0.4 * d['T_nl']

            # Verify Theorem 2(A) delta-independent Leray-Hopf wall-transfer identity (2.1)
            I_ch_r = np.linalg.inv(ch.De_1d[1:, 1:])
            Psi_r = np.zeros((ch.Nx, ch.Ny + 1))
            u_phi_r2d = u_phi.reshape(ch.Nx, ch.Ny + 1)
            for i in range(ch.Nx):
                Psi_r[i, 1:] = I_ch_r @ (ch.d[i] * u_phi_r2d[i, 1:])
            print("[Thm 2(A) Weak Identity ] Testing T_visc == int grad W_d:(u x u) - nu int grad u:grad W_d on Re=250 ratchet:")
            for d_e in [0.16, 0.12, 0.08]:
                chi_b = 1.0 - ((1.0 - ch.ETA) / 2.0)**2 * np.exp(-(1.0 + ch.ETA) / d_e)
                chi_t = 1.0 - ((1.0 + ch.ETA) / 2.0)**2 * np.exp(-(1.0 - ch.ETA) / d_e)
                B_d = ((1.0 - chi_b) * Psi_r + (1.0 - chi_t) * (Psi_r - Q)).ravel()
                Wx = ch.Dy @ B_d
                Wy = -ch.Dx @ B_d
                Wxx, Wxy = ch.Dx @ Wx, ch.Dy @ Wx
                Wyx, Wyy = ch.Dx @ Wy, ch.Dy @ Wy
                T_visc_weak = (float(np.sum(w_flat * (Wxx * u**2 + (Wxy + Wyx) * u * v + Wyy * v**2)))
                               - nu * float(np.sum(w_flat * (d['ux'] * Wxx + d['uy'] * Wxy + d['vx'] * Wyx + d['vy'] * Wyy))))
                rel_w = abs(T_visc_weak - d['T_visc']) / W_pow
                assert rel_w < 1e-5
                print(f"  delta_eta={d_e:4.2f}: T_visc_wall={d['T_visc']:.8f}, T_visc_weak(W_delta)={T_visc_weak:.8f}, rel_err={rel_w:.2e}")

    # 2d. Fore-aft SYMMETRIC sinusoidal channel (h_pm = +-(1 + 0.18 cos x)):
    #     Stokes (Re=0) has exact T_nl = 0 by reversibility, while attached laminar NS at Re = 1, 20, 100, 250
    #     has strictly positive wall shear (NO separation) yet strictly positive T_nl/W via inertial advection!
    ch_sym = RoughChannel2D(31, 24, Lx,
                            lambda x: -H - 0.18 * np.cos(x),
                            lambda x: H + 0.18 * np.cos(x))
    pot_sym = ch_sym.solve_harmonic_potential(Q)
    u_ss, v_ss, p_ss, gam_ss = ch_sym.solve_stokes(Q, nu=1.0)
    d_ss = ch_sym.evaluate_diagnostics(pot_sym, 1.0, u_ss, v_ss, p_ss, gam_ss)
    assert abs(d_ss['T_nl']) < 1e-12 and abs(d_ss['T_xx']) < 1e-12 and abs(d_ss['T_yy']) < 1e-12 and abs(d_ss['T_xy']) < 1e-12
    print(f"[Symmetric Sinusoidal NS] h_pm = +-(1+0.18 cos x), K_Om={pot_sym['K_om']:.8f}:")
    print(f"  Stokes (Re=0): T_nl={d_ss['T_nl']:+.2e} (T_xx={d_ss['T_xx']:+.2e}, T_yy={d_ss['T_yy']:+.2e}, T_xy={d_ss['T_xy']:+.2e})")
    sym_runs = ch_sym.solve_steady_NS_continuation([1.0, 20.0, 100.0, 250.0], H, Q)
    for Re, nu, u, v, p, gam, res_norm, mu_p_err, n_it in sym_runs:
        d = ch_sym.evaluate_diagnostics(pot_sym, nu, u, v, p, gam)
        W_pow = d['W_pow']
        F_tot = d['F_tot']
        assert res_norm < 1e-11 and mu_p_err < 1e-6
        assert abs(W_pow - (d['T_nl'] + d['T_visc'])) / W_pow < 1e-4
        # Strictly positive wall shear (attached flow, ZERO separation!) yet T_nl > 0!
        assert d['min_tau_bot'] > 0.0 and d['min_tau_top'] > 0.0 and d['T_nl'] > 0.0
        print(f"  Re={Re:5.1f} (attached, NO sep): F_p/F={d['F_p']/F_tot:.4f}, T_nl/(Ub*F_p)={d['T_nl']/(Ub*d['F_p']):.4f}, "
              f"T_nl/W={d['T_nl']/W_pow:+.6f} [xx={d['T_xx']/W_pow:+.6f}, yy={d['T_yy']/W_pow:+.6f}, xy={d['T_xy']/W_pow:+.6f}], "
              f"min_tau={d['min_tau_bot']:+.5f}, min_u={d['min_u']:+.5f}")


# =============================================================================
# 3. Theorem 4(4) Algebraic Structure & Lemma 2.1 Rough-Wall Corrector V_delta
# =============================================================================

def verify_symmetry_tensor_and_corrector():
    print("\n" + "=" * 78)
    print("VERIFICATION 3: Theorem 4(4) Stress Tensor Laws & Lemma 2.1 Corrector V_delta")
    print("=" * 78)

    H, Lx, Q = 1.0, 2.0 * np.pi, 2.0
    ch = RoughChannel2D(35, 32, Lx,
                        lambda x: -H - 0.15 * np.cos(x),
                        lambda x: H + 0.15 * np.cos(x))
    pot = ch.solve_harmonic_potential(Q)
    X, ETA = ch.X, ch.ETA
    w_flat = ch.w_flat
    Sxx, Sxy, Syx, Syy = pot['Sxx'], pot['Sxy'], pot['Syx'], pot['Syy']

    # 3a. Isotropic stress tensor sigma^2(x, y) I -> T_nl == 0 identically (traceless grad u_phi)
    sigma2 = (1.0 + 0.5 * np.sin(X) + 0.3 * np.cos(2.0 * X)) * (1.0 - ETA**2)
    T_iso = -float(np.sum(w_flat * (Sxx * sigma2.ravel() + Syy * sigma2.ravel())))
    assert abs(T_iso) < 1e-11
    print(f"[Traceless / Isotropic  ] T_nl for arbitrary isotropic stress sigma^2(x,y) I = {T_iso:.2e}")

    # 3b. Fore-aft symmetric field about crest x = pi: ALL three terms T_xx, T_yy, T_xy vanish individually!
    uw_sym = (np.cos(X - np.pi) + 0.4 * np.cos(2.0 * (X - np.pi))) * (1.0 - ETA**2)
    vw_sym = (np.sin(X - np.pi) - 0.3 * np.sin(2.0 * (X - np.pi))) * (1.0 - ETA**2)
    T_sym_xx = -float(np.sum(w_flat * Sxx * uw_sym.ravel()**2))
    T_sym_yy = -float(np.sum(w_flat * Syy * vw_sym.ravel()**2))
    T_sym_xy = -float(np.sum(w_flat * (Sxy + Syx) * uw_sym.ravel() * vw_sym.ravel()))
    T_sym = T_sym_xx + T_sym_yy + T_sym_xy
    assert max(abs(T_sym_xx), abs(T_sym_yy), abs(T_sym_xy), abs(T_sym)) < 1e-11
    print(f"[Fore-Aft Symmetry Law  ] T_nl = {T_sym:.2e} (T_xx={T_sym_xx:.2e}, T_yy={T_sym_yy:.2e}, T_xy={T_sym_xy:.2e})")

    # 3c. Opposing normal-stress signs on the SAME leeward flank (demonstrating why u_x^2 alone does not settle sign!)
    dx_lee = np.angle(np.exp(1j * (X - (np.pi + 0.8))))
    amp_lee = np.exp(-(dx_lee / 0.35)**2 - ((ETA + 0.75) / 0.18)**2).ravel()
    T_lee_ux_only = -float(np.sum(w_flat * (Sxx * amp_lee**2)))
    T_lee_uy_only = -float(np.sum(w_flat * (Syy * amp_lee**2)))
    assert T_lee_ux_only > 0.01 and abs(T_lee_ux_only + T_lee_uy_only) < 1e-12
    print(f"[Opposing Normal Terms  ] Same leeward localization (x=pi+0.8): "
          f"T_xx(u_x only)={T_lee_ux_only:+.6f} vs T_yy(u_y only)={T_lee_uy_only:+.6f} (|sum|={abs(T_lee_ux_only+T_lee_uy_only):.2e})")

    # 3d. Smooth divergence-free flux-preserving rough-wall corrector V_delta (Lemma 2.1)
    I_cheb = np.linalg.inv(ch.De_1d[1:, 1:])
    Psi_phi = np.zeros((ch.Nx, ch.Ny + 1))
    u_phi_2d = pot['u_phi'].reshape(ch.Nx, ch.Ny + 1)
    for i in range(ch.Nx):
        Psi_phi[i, 1:] = I_cheb @ (ch.d[i] * u_phi_2d[i, 1:])
    Psi_flat = Psi_phi.ravel()
    assert np.max(np.abs(ch.Dy @ Psi_flat - pot['u_phi'])) < 1e-11
    assert np.max(np.abs(-ch.Dx @ Psi_flat - pot['v_phi'])) < 1e-11
    assert np.max(np.abs(Psi_phi[:, 0])) < 1e-13
    assert np.max(np.abs(Psi_phi[:, -1] - Q)) < 1e-11

    print("[Rough Corrector V_delta] Verifying div V_delta = 0, V_delta|_Sw = 0, flux = Q, ||grad V_delta||_2^2 ~ 1/delta:")
    for d_e in [0.16, 0.12, 0.08]:
        chi_b = 1.0 - ((1.0 - ETA) / 2.0)**2 * np.exp(-(1.0 + ETA) / d_e)
        chi_t = 1.0 - ((1.0 + ETA) / 2.0)**2 * np.exp(-(1.0 - ETA) / d_e)
        Psi_d = (Psi_phi - (1.0 - chi_b) * Psi_phi - (1.0 - chi_t) * (Psi_phi - Q)).ravel()
        Vx = ch.Dy @ Psi_d
        Vy = -ch.Dx @ Psi_d
        div_V = float(np.max(np.abs(ch.Dx @ Vx + ch.Dy @ Vy)))
        wall_V = float(max(np.max(np.abs(Vx[ch.wall_idx])), np.max(np.abs(Vy[ch.wall_idx]))))
        flux_V = float(np.sum(w_flat * Vx)) / Lx
        grad_V2 = float(np.sum(w_flat * ((ch.Dx @ Vx)**2 + (ch.Dy @ Vx)**2 + (ch.Dx @ Vy)**2 + (ch.Dy @ Vy)**2)))
        scaled = d_e * grad_V2
        assert div_V < 1e-9 and wall_V < 1e-9 and abs(flux_V - Q) < 1e-11
        print(f"  delta_eta={d_e:4.2f}: div_V={div_V:.2e}, |V|_Sw={wall_V:.2e}, flux_err={abs(flux_V-Q):.2e}, "
              f"delta*||grad V_delta||_2^2 = {scaled:.4f}")


def main():
    t0 = time.perf_counter()
    verify_theorem2_wall_bounds()
    verify_theorem1_and_rough_NS()
    verify_symmetry_tensor_and_corrector()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATIONS PASSED WITH ZERO WARNINGS in {dt:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
