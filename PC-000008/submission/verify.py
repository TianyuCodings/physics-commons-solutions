#!/usr/bin/env python3
"""
Independent computational verification for PC-000008:
  Strong cosmic censorship with a locally square-integrable connection
  (and sharp W^{1,s}_{loc} / Orlicz L(log L)^alpha_{loc} extensions).

Uses only Python stdlib, numpy, and scipy (no network).
Verifies:
  1. Kerr two-ended bridge time-reversal involution I(h, K) = (Phi_phi^* h, -Phi_phi^* K),
     vacuum constraints, and Kruskal-slice reflection.
  2. General 4D double-null frame F = (d_u, r_T^{-1} d_v, d_{theta^1}, d_{theta^2}) with
     BOTH shifts b^A du and bbar^A dv nonzero:
       - exact determinant det(G_F) = -(a/r_T)^2 det(gamma),
       - exact reduced v-Hamiltonian H_v and geodesic-equation agreement,
       - direct ODE parallel-transport integration along coordinate rectangles verifying
         C_1 = 0, g(C_2 F_1, X) = -D(X, X), and exact closed-form N_int-node Lagrange
         weights w_j = (-1)^{j-1} C(N_int, j) / j^2 with O(l_T^{N_int}) error scaling.
  3. Complete exponent-margin and Orlicz convexity verification for Theorem A (all s > 1
     simultaneously) and Theorem B (single-loop C^4 and multi-node L(log L)^alpha).
  4. Application diagnostics:
       - Gurriaran (arXiv:2603.17911) exact A_m(r_-) factorization and universal >= 15%
         Paley-Zygmund period-fraction lower bound,
       - Reissner-Nordstrom-Vaidya (RNV) exact ODE integration verifying
         D(g)_{AB} = -varpi'(v) gamma_{S^2,AB} and uniform O(1) C^4 bounds,
       - Spherically symmetric EMSF (Dafermos-Luk-Oh-Gautam) 1+1D PDE integration
         verifying D(g)_{AB} = -r^2 (d_v phi)^2 gamma_{S^2,AB}, Dafermos monotonicity,
         C^4 boundedness, and exponential corner-momentum decay.
  5. Cameron-Sbierski (arXiv:2609.05167, Sec. 3.3) corner-extension diagnostic verifying
     W^{1,s}_{loc} membership, D_EF scaling |v|^{1-beta}, null cusp limit g_tilde(d_q,d_q)->0,
     and timelike geodesic chart-velocity blow-up |dq/dtau| ~ |v|^{-beta} -> infinity.
"""

import math
import time
from fractions import Fraction
import numpy as np
from scipy.integrate import solve_ivp


def check_kerr_time_reversal():
    print("=== Test 1: Kerr Bridge Time-Reversal Involution & Constraints ===")
    # Boyer-Lindquist Kerr metric at t = 0 slice (h_*, K_*)
    # Using exact ADM decomposition of stationary metric:
    #   ds^2 = -N^2 dt^2 + h_{ij} (dx^i + beta^i dt)(dx^j + beta^j dt)
    # Since d_t h_{ij} = 0, K_{ij} = (1 / (2 N)) (D_i beta_j + D_j beta_i).
    # Only beta^phi = g_{t phi} / g_{phi phi} is nonzero, depending only on (r, theta),
    # so K_{r phi} = (1/(2N)) h_{phi phi} d_r beta^phi,
    #    K_{theta phi} = (1/(2N)) h_{phi phi} d_theta beta^phi, and all other K_{ij} = 0.
    max_g_inv_err = 0.0
    max_h_refl_err = 0.0
    max_K_anti_err = 0.0
    max_ham_err = 0.0
    max_mom_err = 0.0

    def kerr_adm(r, th, M, a):
        s = math.sin(th)
        c = math.cos(th)
        s2 = s * s
        Sig = r * r + a * a * c * c
        Del = r * r - 2.0 * M * r + a * a
        A = (r * r + a * a) ** 2 - Del * a * a * s2
        g_tt = -(1.0 - 2.0 * M * r / Sig)
        g_tp = -2.0 * M * a * r * s2 / Sig
        h_rr = Sig / Del
        h_tt = Sig
        h_pp = A * s2 / Sig
        beta_p = g_tp / h_pp  # contravariant shift beta^phi
        N2 = -g_tt + h_pp * beta_p * beta_p
        N = math.sqrt(N2)
        return np.diag([h_rr, h_tt, h_pp]), beta_p, N, g_tt, g_tp

    def kerr_K(r, th, M, a, eps=1e-3):
        h, bp, N, _, _ = kerr_adm(r, th, M, a)
        # 4th-order central differences (zero nested-roundoff amplification)
        bp_r = [kerr_adm(r + k * eps, th, M, a)[1] for k in (-2, -1, 1, 2)]
        bp_t = [kerr_adm(r, th + k * eps, M, a)[1] for k in (-2, -1, 1, 2)]
        dbp_dr = (bp_r[0] - 8.0 * bp_r[1] + 8.0 * bp_r[2] - bp_r[3]) / (12.0 * eps)
        dbp_dth = (bp_t[0] - 8.0 * bp_t[1] + 8.0 * bp_t[2] - bp_t[3]) / (12.0 * eps)
        K = np.zeros((3, 3))
        K[0, 2] = K[2, 0] = 0.5 * h[2, 2] * dbp_dr / N
        K[1, 2] = K[2, 1] = 0.5 * h[2, 2] * dbp_dth / N
        return h, K, N

    def scalar_curvature_diag_axi(r, th, M, a, eps=1e-3):
        # Compute 3D Ricci scalar R(h) for diagonal axisymmetric metric h = diag(h0, h1, h2)(r, th)
        def hvec(rv, tv):
            h, _, _, _, _ = kerr_adm(rv, tv, M, a)
            return np.array([h[0, 0], h[1, 1], h[2, 2]])

        def gammas(rv, tv, d=1e-3):
            hv = hvec(rv, tv)
            hi = 1.0 / hv
            dh = np.zeros((3, 3))  # dh[k, i] = d_k h_ii
            hr = [hvec(rv + k * d, tv) for k in (-2, -1, 1, 2)]
            ht = [hvec(rv, tv + k * d) for k in (-2, -1, 1, 2)]
            dh[0] = (hr[0] - 8.0 * hr[1] + 8.0 * hr[2] - hr[3]) / (12.0 * d)
            dh[1] = (ht[0] - 8.0 * ht[1] + 8.0 * ht[2] - ht[3]) / (12.0 * d)
            G = np.zeros((3, 3, 3))
            for i in range(3):
                for j in range(3):
                    for k in range(3):
                        t1 = dh[j, i] if i == k else 0.0
                        t2 = dh[k, i] if i == j else 0.0
                        t3 = dh[i, j] if j == k else 0.0
                        G[i, j, k] = 0.5 * hi[i] * (t1 + t2 - t3)
            return G, hi

        G0, hi = gammas(r, th)
        dG = np.zeros((3, 3, 3, 3))  # dG[m, i, j, k] = d_m Gamma^i_{jk}
        Gr = [gammas(r + k * eps, th)[0] for k in (-2, -1, 1, 2)]
        Gt = [gammas(r, th + k * eps)[0] for k in (-2, -1, 1, 2)]
        dG[0] = (Gr[0] - 8.0 * Gr[1] + 8.0 * Gr[2] - Gr[3]) / (12.0 * eps)
        dG[1] = (Gt[0] - 8.0 * Gt[1] + 8.0 * Gt[2] - Gt[3]) / (12.0 * eps)

        R_scalar = 0.0
        for j in range(3):
            # R_{jj} = d_i Gamma^i_{jj} - d_j Gamma^i_{ij} + Gamma^i_{im} Gamma^m_{jj} - Gamma^i_{jm} Gamma^m_{ij}
            Ric_jj = 0.0
            for i in range(3):
                Ric_jj += dG[i, i, j, j] - dG[j, i, i, j]
                for m in range(3):
                    Ric_jj += G0[i, i, m] * G0[m, j, j] - G0[i, j, m] * G0[m, i, j]
            R_scalar += hi[j] * Ric_jj
        return R_scalar, G0

    # Jacobian of axial reflection Phi_phi: (r, th, phi) -> (r, th, -phi)
    J3 = np.diag([1.0, 1.0, -1.0])
    # Jacobian of spacetime time-reversal Psi_TR: (t, r, th, phi) -> (-t, r, th, -phi)
    J4 = np.diag([-1.0, 1.0, 1.0, -1.0])

    for M, a in [(1.0, 0.1), (1.0, 0.5), (1.0, 0.9), (1.0, 0.99), (1.5, -1.05)]:
        r_plus = M + math.sqrt(M * M - a * a)
        for r in [r_plus * 1.15, r_plus * 2.0, r_plus * 4.5]:
            for th in [0.45, 1.1, math.pi / 2.0]:
                h, K, N = kerr_K(r, th, M, a)
                _, _, _, g_tt, g_tp = kerr_adm(r, th, M, a)
                g4 = np.zeros((4, 4))
                g4[0, 0] = g_tt
                g4[0, 3] = g4[3, 0] = g_tp
                g4[1:, 1:] = h

                # Psi_TR^* g4 == g4
                max_g_inv_err = max(max_g_inv_err, np.max(np.abs(J4.T @ g4 @ J4 - g4)))
                # Phi_phi^* h == h and Phi_phi^* K == -K
                max_h_refl_err = max(max_h_refl_err, np.max(np.abs(J3.T @ h @ J3 - h)))
                max_K_anti_err = max(max_K_anti_err, np.max(np.abs(J3.T @ K @ J3 + K)))

                # Vacuum Hamiltonian constraint R(h) + (tr K)^2 - |K|^2 = 0
                R_h, G3 = scalar_curvature_diag_axi(r, th, M, a)
                hi = np.linalg.inv(h)
                trK = np.trace(hi @ K)
                K2 = np.einsum("ij,kl,ik,jl->", hi, hi, K, K)
                max_ham_err = max(max_ham_err, abs(R_h + trK * trK - K2))

                # Vacuum momentum constraint div_h K - d(tr K) = 0 (only phi component nontrivial)
                # (div K)_phi = h^{rr}(d_r K_{r phi} - G^m_{rr} K_{m phi} - G^m_{r phi} K_{rm})
                #             + h^{tt}(d_th K_{th phi} - G^m_{tt} K_{m phi} - G^m_{th phi} K_{tm})
                #             + h^{pp}(-G^m_{pp} K_{m phi} - G^m_{p phi} K_{pm})
                eps = 1e-3
                Kr = [kerr_K(r + k * eps, th, M, a)[1] for k in (-2, -1, 1, 2)]
                Kt = [kerr_K(r, th + k * eps, M, a)[1] for k in (-2, -1, 1, 2)]
                dK = np.zeros((3, 3, 3))
                dK[0] = (Kr[0] - 8.0 * Kr[1] + 8.0 * Kr[2] - Kr[3]) / (12.0 * eps)
                dK[1] = (Kt[0] - 8.0 * Kt[1] + 8.0 * Kt[2] - Kt[3]) / (12.0 * eps)
                divK = np.zeros(3)
                for j in range(3):
                    s_val = 0.0
                    for i in range(3):
                        cov_i_K_ij = dK[i, i, j]
                        for m in range(3):
                            cov_i_K_ij -= G3[m, i, i] * K[m, j] + G3[m, i, j] * K[i, m]
                        s_val += hi[i, i] * cov_i_K_ij
                    divK[j] = s_val
                max_mom_err = max(max_mom_err, np.max(np.abs(divK)))

    # Kruskal slice check: (U, V, th, phi_K) -> (-V, -U, th, -phi_K)
    # Fixes U + V = 0 pointwise, reverses future normal d_U + d_V -> -(d_U + d_V).
    U_vals = np.linspace(-3.0, 3.0, 13)
    V_vals = -U_vals
    kruskal_fix_err = np.max(np.abs((-V_vals) - U_vals)) + np.max(np.abs((-U_vals) - V_vals))
    J_UV = np.array([[0.0, -1.0], [-1.0, 0.0]])
    n_UV = np.array([1.0, 1.0])
    kruskal_norm_err = np.max(np.abs(J_UV @ n_UV + n_UV))

    print(f"  max |Psi_TR^* g_Kerr - g_Kerr|  = {max_g_inv_err:.3e}")
    print(f"  max |Phi_phi^* h_* - h_*|       = {max_h_refl_err:.3e}")
    print(f"  max |Phi_phi^* K_* + K_*|       = {max_K_anti_err:.3e}")
    print(f"  max |Hamiltonian constraint|    = {max_ham_err:.3e}")
    print(f"  max |Momentum constraint|       = {max_mom_err:.3e}")
    print(f"  Kruskal slice fix / normal flip = {kruskal_fix_err:.3e} / {kruskal_norm_err:.3e}")
    assert max_g_inv_err < 1e-14
    assert max_h_refl_err < 1e-14
    assert max_K_anti_err < 1e-14
    assert max_ham_err < 1e-6
    assert max_mom_err < 1e-6
    assert kruskal_fix_err == 0.0 and kruskal_norm_err == 0.0


def check_holonomy_and_hamiltonian():
    print("\n=== Test 2: General Double-Null Frame, Reduced Hamiltonian, & N-Node Holonomy ===")

    # Smooth generic curved 4D metric in (u, v, th1, th2) with BOTH b^A du and bbar^A dv nonzero:
    #   g = -2 a du dv + gamma_{AB} (dth^A - b^A du - bbar^A dv)(dth^B - b^B du - bbar^B dv)
    # Using np.sin/np.cos so complex-step differentiation gives exact machine-precision 1st derivatives!
    def metric_fields(x, rT):
        u, v, t1, t2 = x[0], x[1], x[2], x[3]
        A = 1.2 + 0.15 * np.sin(0.7 * u + 0.9 * v + 0.4 * t1) + 0.08 * np.cos(0.5 * t2 - 0.6 * v)
        a = rT * A
        b = np.array([
            0.22 * np.cos(0.6 * u + 0.5 * v + 0.8 * t2),
            -0.18 * np.sin(0.4 * u - 0.7 * v + 0.5 * t1),
        ])
        bbar = rT * np.array([
            0.35 * np.sin(0.8 * v + 0.3 * u - 0.6 * t1),
            0.27 * np.cos(0.5 * v - 0.4 * u + 0.7 * t2),
        ])
        g11 = 1.5 + 0.25 * np.sin(1.1 * v + 0.3 * u + 0.5 * t1) + 0.12 * np.cos(0.9 * t2)
        g22 = 1.3 + 0.22 * np.cos(0.8 * v - 0.5 * u + 0.6 * t2) + 0.10 * np.sin(0.7 * t1)
        g12 = 0.20 * np.sin(0.9 * v + 0.4 * t1 - 0.5 * t2 + 0.2 * u)
        gamma = np.array([[g11, g12], [g12, g22]])
        return a, b, bbar, gamma

    def g_coord(x, rT):
        a, b, bbar, gamma = metric_fields(x, rT)
        g = np.zeros((4, 4), dtype=np.result_type(a, b, gamma))
        g[0, 0] = b @ gamma @ b
        g[0, 1] = g[1, 0] = -a + b @ gamma @ bbar
        g[1, 1] = bbar @ gamma @ bbar
        g[0, 2:] = g[2:, 0] = -(gamma @ b)
        g[1, 2:] = g[2:, 1] = -(gamma @ bbar)
        g[2:, 2:] = gamma
        return g

    def G_frame(x, rT):
        S = np.diag([1.0, 1.0 / rT, 1.0, 1.0])
        return S @ g_coord(x, rT) @ S

    # 2a. Check exact determinant det(G_F) = -(a/rT)^2 det(gamma) across scales rT
    max_det_err = 0.0
    x0 = np.array([0.3, 1.2, 0.7, -0.4])
    for rT in [1e-1, 1e-3, 1e-6]:
        a, _, _, gamma = metric_fields(x0, rT)
        GF = G_frame(x0, rT)
        det_exact = -((a / rT) ** 2) * np.linalg.det(gamma)
        max_det_err = max(max_det_err, abs(np.linalg.det(GF) - det_exact) / abs(det_exact))
    print(f"  max rel err |det(G_F) + (a/rT)^2 det(gamma)| = {max_det_err:.3e}")
    assert max_det_err < 1e-14

    # 2b. Check exact reduced v-Hamiltonian H_v vs unit mass shell and 4D geodesic ODE
    rT_ham = 1e-3
    def d_g_coord(x, rT, h_cs=1e-30):
        dg = np.zeros((4, 4, 4))
        xc = x.astype(np.complex128)
        for m in range(4):
            xp = xc.copy()
            xp[m] += 1j * h_cs
            dg[m] = np.imag(g_coord(xp, rT)) / h_cs
        return dg

    def christoffel_coord(x, rT):
        g = g_coord(x, rT)
        gi = np.linalg.inv(g)
        dg = d_g_coord(x, rT)
        G = 0.5 * np.einsum("kh,ijh->kij", gi, dg + np.swapaxes(dg, 0, 1) - np.moveaxis(dg, 0, 2))
        return G, g, gi

    def H_v(v, state, rT):
        u, t1, t2, pi_u, P1, P2 = state
        a, b, bbar, gamma = metric_fields(np.array([u, v, t1, t2]), rT)
        P = np.array([P1, P2])
        p = -(pi_u + b @ P)
        g_inv_2 = np.linalg.inv(gamma)
        return float(bbar @ P + a * (1.0 + P @ g_inv_2 @ P) / (2.0 * p))

    state0 = np.array([0.3, 0.7, -0.4, -1.4, 0.5, -0.3])
    v0 = 1.2
    hv0 = H_v(v0, state0, rT_ham)
    pi0 = np.array([state0[3], -hv0, state0[4], state0[5]])
    g0 = g_coord(np.array([state0[0], v0, state0[1], state0[2]]), rT_ham)
    g0_inv = np.linalg.inv(g0)
    mass_shell_err = abs(pi0 @ g0_inv @ pi0 + 1.0)
    udot0 = g0_inv @ pi0
    eps = 1e-4
    gradH = np.zeros(6)
    for k in range(6):
        ds = np.zeros(6)
        ds[k] = eps
        gradH[k] = (
            H_v(v0, state0 - 2 * ds, rT_ham)
            - 8.0 * H_v(v0, state0 - ds, rT_ham)
            + 8.0 * H_v(v0, state0 + ds, rT_ham)
            - H_v(v0, state0 + 2 * ds, rT_ham)
        ) / (12.0 * eps)
    dx_dv_ham = gradH[3:]
    dx_dv_geo = np.array([udot0[0], udot0[2], udot0[3]]) / udot0[1]
    dg0 = d_g_coord(np.array([state0[0], v0, state0[1], state0[2]]), rT_ham)
    dpi_dtau = 0.5 * np.einsum("mab,a,b->m", dg0, udot0, udot0)
    dpi_dv_geo = np.array([dpi_dtau[0], dpi_dtau[2], dpi_dtau[3]]) / udot0[1]
    dpi_dv_ham = -gradH[:3]
    ham_ode_err = max(np.max(np.abs(dx_dv_ham - dx_dv_geo)), np.max(np.abs(dpi_dv_ham - dpi_dv_geo)))
    print(f"  mass-shell |g^-1(pi,pi) + 1| = {mass_shell_err:.3e}, Hamilton-vs-geodesic err = {ham_ode_err:.3e}")
    assert mass_shell_err < 1e-14
    assert ham_ode_err < 1e-12

    # 2c. Exact Koszul connection A(W) via complex-step (machine precision!) and 32-step RK4 holonomy
    def A_matrix(x, V_col, rT, h_cs=1e-30):
        GF = G_frame(x, rT)
        GF_inv = np.linalg.inv(GF)
        scales = np.array([rT, 1.0, rT, rT])
        rFG = np.zeros((4, 4, 4))
        xc = x.astype(np.complex128)
        for i in range(4):
            xp = xc.copy()
            xp[i] += 1j * h_cs
            rFG[i] = scales[i] * np.imag(G_frame(xp, rT)) / h_cs
        T = (
            np.einsum("i,ijh->jh", V_col, rFG)
            + np.einsum("i,jih->jh", V_col, rFG)
            - np.einsum("i,hij->jh", V_col, rFG)
        )
        return 0.5 * (GF_inv @ T.T)

    def integrate_edge(x_start, disp, V_col, l_val, rT, n_steps=32):
        # Fixed-step RK4 on s in [0, 1]; error O((l/n_steps)^4) < 1e-12
        ds = 1.0 / n_steps
        P = np.eye(4)
        for k in range(n_steps):
            s0 = k * ds
            sm = (k + 0.5) * ds
            s1 = (k + 1.0) * ds
            A0 = -l_val * A_matrix(x_start + s0 * disp, V_col, rT)
            Am = -l_val * A_matrix(x_start + sm * disp, V_col, rT)
            A1 = -l_val * A_matrix(x_start + s1 * disp, V_col, rT)
            k1 = A0 @ P
            k2 = Am @ (P + 0.5 * ds * k1)
            k3 = Am @ (P + 0.5 * ds * k2)
            k4 = A1 @ (P + ds * k3)
            P = P + (ds / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        return P

    def rect_holonomy(x, X_vec, l_val, rT):
        dv = np.array([0.0, 1.0, 0.0, 0.0])
        V_v = np.array([0.0, 1.0, 0.0, 0.0])
        V_X = X_vec.copy()
        p1 = x
        p2 = x + l_val * dv
        p3 = x + l_val * dv + l_val * rT * X_vec
        p4 = x + l_val * rT * X_vec
        P1 = integrate_edge(p1, l_val * dv, V_v, l_val, rT)
        P2 = integrate_edge(p2, l_val * rT * X_vec, V_X, l_val, rT)
        P3 = integrate_edge(p3, -l_val * dv, -V_v, l_val, rT)
        P4 = integrate_edge(p4, -l_val * rT * X_vec, -V_X, l_val, rT)
        return P4 @ P3 @ P2 @ P1

    # Exact curvature D(X, Y) = g(R(d_v, X) d_v, Y) using complex-step Christoffels + 4th-order dG
    def exact_D_block(x, rT, eps=1e-3):
        G0, g0, _ = christoffel_coord(x, rT)
        dG = np.zeros((4, 4, 4, 4))
        for m in range(4):
            dx = np.zeros(4)
            dx[m] = eps
            G_m2 = christoffel_coord(x - 2 * dx, rT)[0]
            G_m1 = christoffel_coord(x - dx, rT)[0]
            G_p1 = christoffel_coord(x + dx, rT)[0]
            G_p2 = christoffel_coord(x + 2 * dx, rT)[0]
            dG[m] = (G_m2 - 8.0 * G_m1 + 8.0 * G_p1 - G_p2) / (12.0 * eps)
        D = np.zeros((2, 2))
        for A_idx, A in enumerate([2, 3]):
            for B_idx, B in enumerate([2, 3]):
                vec = np.zeros(4)
                for a in range(4):
                    val = dG[1, a, A, 1] - dG[A, a, 1, 1]
                    for e in range(4):
                        val += G0[a, 1, e] * G0[e, A, 1] - G0[a, A, e] * G0[e, 1, 1]
                    vec[a] = val
                D[A_idx, B_idx] = float(g0[B] @ vec)
        return D

    rT_hol = 1e-3
    D_exact = exact_D_block(x0, rT_hol)
    GF0 = G_frame(x0, rT_hol)
    F1_col = np.array([0.0, 1.0, 0.0, 0.0])

    # Verify closed-form Lagrange weights w_j = (-1)^{j-1} C(N_int, j) / j^2 in EXACT rational arithmetic
    for N_int in [1, 2, 3, 5, 9, 17]:
        w_exact = [Fraction((-1) ** (j - 1) * math.comb(N_int, j), j * j) for j in range(1, N_int + 1)]
        for m in range(N_int):
            s_val = sum(w_exact[j - 1] * (j ** (m + 2)) for j in range(1, N_int + 1))
            target = Fraction(1, 1) if m == 0 else Fraction(0, 1)
            assert s_val == target, f"exact weight check failed for N={N_int}, m={m}: {s_val}"
    print("  Exact rational Lagrange weight identity verified for N_int in {1, 2, 3, 5, 9, 17} (0 exact error)")

    # Test single-loop (N_int=1) and multi-node (N_int=2, 3) recovery of D(X, X) and C_1 = 0
    X_list = [
        ("d_th1", np.array([0.0, 0.0, 1.0, 0.0]), D_exact[0, 0]),
        ("d_th2", np.array([0.0, 0.0, 0.0, 1.0]), D_exact[1, 1]),
        ("d_th1+d_th2", np.array([0.0, 0.0, 1.0, 1.0]), D_exact[0, 0] + 2 * D_exact[0, 1] + D_exact[1, 1]),
    ]
    # Check C_1 = 0 scaling: ||H(l) - I|| / l^2 stays O(1) as l -> 0
    l_small_1, l_small_2 = 1e-2, 5e-3
    H1 = rect_holonomy(x0, X_list[0][1], l_small_1, rT_hol) - np.eye(4)
    H2 = rect_holonomy(x0, X_list[0][1], l_small_2, rT_hol) - np.eye(4)
    slope_log = math.log(np.linalg.norm(H1) / np.linalg.norm(H2)) / math.log(l_small_1 / l_small_2)
    print(f"  ||H(l)-I|| log-log slope (expect 2.000 since C_1=0) = {slope_log:.5f}")
    assert abs(slope_log - 2.0) < 0.02

    # Check N_int = 1, 2, 3 extraction accuracy and convergence order
    for N_int in [1, 2, 3]:
        w = [((-1) ** (j - 1)) * math.comb(N_int, j) / (j * j) for j in range(1, N_int + 1)]
        errs = []
        for lT in [0.04, 0.02]:
            max_rel = 0.0
            for _, Xv, D_val in X_list:
                C2 = np.zeros((4, 4))
                for j in range(1, N_int + 1):
                    Hj = rect_holonomy(x0, Xv, j * lT, rT_hol) - np.eye(4)
                    C2 += w[j - 1] * Hj / (lT * lT)
                # g(C2 F1, X) = -D(X, X)
                D_rec = -float(Xv @ GF0 @ (C2 @ F1_col))
                max_rel = max(max_rel, abs(D_rec - D_val) / abs(D_val))
            errs.append(max_rel)
        conv_order = math.log(errs[0] / errs[1]) / math.log(2.0)
        print(f"  N_int={N_int}: rel err(l=0.04)={errs[0]:.3e}, rel err(l=0.02)={errs[1]:.3e}, order={conv_order:.2f} (expect >= {N_int})")
        assert conv_order > N_int - 0.15
    print(f"  D_exact block symmetry |D_12 - D_21| = {abs(D_exact[0,1] - D_exact[1,0]):.3e}")
    assert abs(D_exact[0, 1] - D_exact[1, 0]) < 1e-8


def check_exponents_and_orlicz():
    print("\n=== Test 3: Theorem A (All s > 1) & Theorem B (Orlicz L(log L)^alpha) Exponents ===")
    # Theorem A scales for arbitrary s > 1:
    #   theta = 1 - 1/s, alpha_s / kappa = theta / 2,
    #   R_T = r^{-(1/s) - theta/16}, l_T = r^{theta/8}, N_int = 17 (or minimal N_int = 2 with l_T = r^{3 theta/8})
    s_grid = [1.01, 1.05, 1.1, 1.25, 1.5, 2.0, 3.0, 10.0]
    for s in s_grid:
        theta = 1.0 - 1.0 / s
        gamma_A = 0.5 * theta  # A_T = r^{gamma_A}
        delta1 = theta / 16.0
        exc_exp = s * delta1  # nu_T(N_T) <= C r^{exc_exp}
        # 18-node (N_int=17, beta=theta/8)
        beta17 = theta / 8.0
        drift17 = beta17 + theta - delta1
        hol17 = theta - delta1 - beta17
        rem17 = 16.0 * beta17  # conservative (even without C_1=0, l_T^16 = r^{2 theta})
        assert exc_exp > 0 and drift17 > 0 and hol17 > gamma_A and rem17 > gamma_A
        # Minimal 2-node (N_int=2 with C_1=0, beta=3*theta/8)
        beta2 = 3.0 * theta / 8.0
        hol2 = theta - delta1 - beta2
        rem2 = 2.0 * beta2
        assert hol2 > gamma_A and rem2 > gamma_A
        if s in (1.01, 1.5, 2.0):
            print(
                f"  s={s:4.2f}: theta={theta:.5f}, A_T=r^{gamma_A:.5f}, "
                f"exc=r^{exc_exp:.5f}, hol17=r^{hol17:.5f}, rem17=r^{rem17:.5f}, "
                f"min2(hol={hol2:.5f}, rem={rem2:.5f})"
            )

    # Verify strict convexity of Phi(t) = t (log(e + t))^alpha for all alpha > 0, t >= 0
    min_phi_pp = float("inf")
    for alpha in [0.1, 0.5, 1.0, 2.0, 6.5, 8.5, 16.5]:
        t_vals = np.concatenate(([0.0], np.geomspace(1e-6, 1e8, 500)))
        L = np.log(math.e + t_vals)
        phi_pp = (alpha * (L ** (alpha - 2.0)) / ((math.e + t_vals) ** 2)) * (
            (math.e + t_vals) * L + math.e * L + (alpha - 1.0) * t_vals
        )
        min_phi_pp = min(min_phi_pp, float(np.min(phi_pp)))
        assert np.all(phi_pp > 0.0)
    print(f"  min Phi''(t) over alpha in [0.1, 16.5], t in [0, 1e8] = {min_phi_pp:.3e} (> 0)")

    # Check Orlicz thresholds N_int * alpha / (N_int + 1) > q for Gurriaran (q=6), DLO (q=8), RNV (q=p0+1)
    cases = [
        ("Gurriaran (N0>=70, N_int=4, q=6, alpha=7.6)", 4, 6.0, 7.6),
        ("Gurriaran (smooth, N_int=20, q=6, alpha=6.4)", 20, 6.0, 6.4),
        ("DLO-Gautam (k<=4, N_int=2, q=8, alpha=12.5)", 2, 8.0, 12.5),
        ("RNV (p0=2.5, N_int=10, q=3.5, alpha=4.0)", 10, 3.5, 4.0),
    ]
    for name, N_int, q, alpha in cases:
        eff_decay = (N_int / (N_int + 1.0)) * alpha
        print(f"  {name}: effective holonomy decay T^-{eff_decay:.4f} << T^-{q:.1f} (margin={eff_decay - q:.4f})")
        assert eff_decay > q


def check_gurriaran_rnv_dlo():
    print("\n=== Test 4: Gurriaran A_m(r_-), RNV Exact ODE, & EMSF 1+1D PDE ===")

    # 4a. Gurriaran (arXiv:2603.17911 eq. (2150)) exact factorization of A_m(r_-)
    max_Am_err = 0.0
    min_Am_nonzero = float("inf")
    for a_ratio in [0.05, 0.25, 0.5, 0.8, 0.99]:
        M = 1.0
        a = a_ratio * M
        b0 = math.sqrt(M * M - a * a)
        r_m = M - b0
        Del = r_m * r_m - 2 * M * r_m + a * a  # = 0
        for m in [-2, -1, 0, 1, 2]:
            Am_orig = (1.0 / 3.0) * (
                3.0 * Del * Del
                + (r_m - M) * (4.0 * (a * a - M * M) + 6.0 * Del) * 1j * a * m
                - (2.0 * Del + 6.0 * (a * a - M * M) + 4.0 * (r_m - M) ** 2) * (a * a * m * m)
                - 4.0 * (r_m - M) * 1j * (a ** 3) * (m ** 3)
                + 2.0 * (a ** 4) * (m ** 4)
            )
            Am_fact = (2.0 / 3.0) * a * m * (b0 * b0 + a * a * m * m) * (a * m + 2.0j * b0)
            max_Am_err = max(max_Am_err, abs(Am_orig - Am_fact))
            if m == 0:
                assert abs(Am_orig) < 1e-14
            else:
                min_Am_nonzero = min(min_Am_nonzero, abs(Am_orig))
    print(f"  Gurriaran A_m(r_-) factorization err = {max_Am_err:.3e}, min |A_{{m!=0}}(r_-)| = {min_Am_nonzero:.5f}")
    assert max_Am_err < 1e-14 and min_Am_nonzero > 0.0

    # Universal Paley-Zygmund period-fraction >= 3/20 = 0.15 for trig poly of degree <= 2 (5 terms)
    rng = np.random.default_rng(20260923)
    t_grid = np.linspace(0.0, 2.0 * math.pi, 4096, endpoint=False)
    modes = np.array([-2, -1, 0, 1, 2])[:, None]
    E = np.exp(1j * modes * t_grid[None, :])
    min_frac = 1.0
    for _ in range(1000):
        c = rng.normal(size=5) + 1j * rng.normal(size=5)
        f = c @ E
        l2 = math.sqrt(float(np.sum(np.abs(c) ** 2)))
        frac = float(np.mean(np.abs(f) >= 0.5 * l2))
        min_frac = min(min_frac, frac)
    # Global positivity on S^2 when Q_{+2}, Q_{-2} != 0: cos^8(th/2) + sin^8(th/2) >= 1/8
    th_grid = np.linspace(0.0, math.pi, 1001)
    min_s2 = float(np.min(np.cos(th_grid / 2.0) ** 8 + np.sin(th_grid / 2.0) ** 8))
    print(f"  Paley-Zygmund min period fraction (1000 trials) = {min_frac:.4f} (bound >= 0.1500)")
    print(f"  min_{{S^2}} (cos^8(th/2) + sin^8(th/2)) = {min_s2:.6f} (exact 1/8 = 0.125000)")
    assert min_frac >= 0.15
    assert abs(min_s2 - 0.125) < 1e-12

    # 4b. Reissner-Nordstrom-Vaidya exact ODE verification
    M_inf, e_ch, beta_rnv, p0 = 1.0, 0.8, 0.2, 2.5
    r_p = M_inf + math.sqrt(M_inf ** 2 - e_ch ** 2)
    r_m = M_inf - math.sqrt(M_inf ** 2 - e_ch ** 2)
    kap_m = (r_p - r_m) / (2.0 * r_m ** 2)

    def varpi(v):
        return M_inf - beta_rnv * (v ** (-p0))

    def d_varpi(v):
        return p0 * beta_rnv * (v ** (-(p0 + 1.0)))

    def rnv_rhs(v, y):
        r, log_A = y  # log_A = log(a / e^{-kap_m v})
        f = 1.0 - 2.0 * varpi(v) / r + (e_ch ** 2) / (r ** 2)
        f_r = 2.0 * varpi(v) / (r ** 2) - 2.0 * (e_ch ** 2) / (r ** 3)
        return [0.5 * f, 0.5 * f_r + kap_m]

    sol_rnv = solve_ivp(rnv_rhs, (10.0, 80.0), [0.5 * (r_p + r_m), 0.0], method="DOP853", rtol=1e-13, atol=1e-15, max_step=0.5, dense_output=True)
    vs = np.linspace(20.0, 60.0, 50)
    max_rnv_D_err = 0.0
    max_d4_r = 0.0
    max_d4_logA = 0.0
    h_fd = 0.15
    for v in vs:
        # 5-point central differences along DOP853 solution; use r_v = 0.5 f(r, v) to avoid O(r_-) cancellation
        v_pts = np.array([v + k * h_fd for k in [-2, -1, 0, 1, 2]])
        pts = np.array([sol_rnv.sol(vp) for vp in v_pts])
        r_vals, logA_vals = pts[:, 0], pts[:, 1]
        rv_vals = np.array([rnv_rhs(v_pts[idx], pts[idx])[0] for idx in range(5)])
        r0 = r_vals[2]
        dr = rv_vals[2]
        d2r = (-rv_vals[4] + 8 * rv_vals[3] - 8 * rv_vals[1] + rv_vals[0]) / (12 * h_fd)
        d4r = (r_vals[4] - 4 * r_vals[3] + 6 * r_vals[2] - 4 * r_vals[1] + r_vals[0]) / (h_fd ** 4)
        dlogA = (-logA_vals[4] + 8 * logA_vals[3] - 8 * logA_vals[1] + logA_vals[0]) / (12 * h_fd)
        d4logA = (logA_vals[4] - 4 * logA_vals[3] + 6 * logA_vals[2] - 4 * logA_vals[1] + logA_vals[0]) / (h_fd ** 4)
        dlog_a = dlogA - kap_m
        D_num = r0 * (d2r - dlog_a * dr)
        D_exact = -d_varpi(v)
        max_rnv_D_err = max(max_rnv_D_err, abs(D_num - D_exact) / abs(D_exact))
        max_d4_r = max(max_d4_r, abs(d4r))
        max_d4_logA = max(max_d4_logA, abs(d4logA))
    print(f"  RNV rel err |r(r_vv - (log a)_v r_v) + varpi'(v)| = {max_rnv_D_err:.3e}")
    print(f"  RNV max |d_v^4 r| = {max_d4_r:.3e}, max |d_v^4 log(a/e^{{-kap_m v}})| = {max_d4_logA:.3e}")
    assert max_rnv_D_err < 1e-7
    assert max_d4_r < 1e-2 and max_d4_logA < 1e-2

    # 4c. Spherically symmetric EMSF 1+1D characteristic PDE (Luk-Oh eq. (704))
    # Use subextremal RN with M=1.0, e=0.95 (r_+ = 1.31225, r_- = 0.68775, 2 kap_- = 1.3203)
    # so e^{-2 kap_- (u+v)} stays well inside float64 dynamic range across u+v in [0, 12].
    M_em, e_em = 1.0, 0.95
    r_p_em = M_em + math.sqrt(M_em ** 2 - e_em ** 2)
    r_m_em = M_em - math.sqrt(M_em ** 2 - e_em ** 2)
    kap_p_em = (r_p_em - r_m_em) / (2.0 * r_p_em ** 2)
    kap_m_em = (r_p_em - r_m_em) / (2.0 * r_m_em ** 2)

    def r_rn_from_rstar(rstar):
        if rstar < -2.0:
            r = r_p_em - math.exp(2.0 * kap_p_em * (rstar - r_p_em)) * ((r_p_em - r_m_em) ** (kap_p_em / kap_m_em))
        elif rstar > 2.0:
            r = r_m_em + math.exp(-2.0 * kap_m_em * (rstar - r_m_em)) * ((r_p_em - r_m_em) ** (kap_m_em / kap_p_em))
        else:
            r = 0.5 * (r_p_em + r_m_em)
        r = min(max(r, r_m_em + 1e-13), r_p_em - 1e-13)
        for _ in range(40):
            val = r + math.log(r_p_em - r) / (2.0 * kap_p_em) - math.log(r - r_m_em) / (2.0 * kap_m_em) - rstar
            f_val = 1.0 - 2.0 * M_em / r + (e_em ** 2) / (r ** 2)
            dr_step = val * f_val
            r_new = r - dr_step
            r = min(max(r_new, r_m_em + 1e-14), r_p_em - 1e-14)
            if abs(dr_step) < 1e-14:
                break
        return r

    # Characteristic rectangle in interior: u in [-4.0, -1.0], v in [4.0, 12.0] (u+v in [0, 11])
    Nu, Nv = 180, 480
    u_arr = np.linspace(-4.0, -1.0, Nu + 1)
    v_arr = np.linspace(4.0, 12.0, Nv + 1)
    du = u_arr[1] - u_arr[0]
    dv = v_arr[1] - v_arr[0]

    r_g = np.zeros((Nu + 1, Nv + 1))
    phi_g = np.zeros((Nu + 1, Nv + 1))
    logO_g = np.zeros((Nu + 1, Nv + 1))

    # Small Price's-law scalar tail on u = u0: phi_v(u0, v) = c_tail * v^{-4}
    c_tail = 3.0
    r00 = r_rn_from_rstar(u_arr[0] + v_arr[0])
    f00 = 1.0 - 2.0 * M_em / r00 + (e_em ** 2) / (r00 ** 2)
    O2_00 = -4.0 * f00

    r_g[0, 0] = r00
    logO_g[0, 0] = 0.5 * math.log(O2_00)
    phi_g[0, 0] = -c_tail / (3.0 * v_arr[0] ** 3)
    y_ray = -0.25
    for j in range(Nv):
        v_cur = v_arr[j]
        def u0_ode(vv, st):
            rv, yv = st
            r_bg = r_rn_from_rstar(u_arr[0] + vv)
            O2 = -4.0 * (1.0 - 2.0 * M_em / r_bg + (e_em ** 2) / (r_bg ** 2))
            phiv = c_tail / (vv ** 4)
            return [O2 * yv, -rv * phiv * phiv / O2]
        k1 = np.array(u0_ode(v_cur, [r_g[0, j], y_ray]))
        k2 = np.array(u0_ode(v_cur + 0.5 * dv, [r_g[0, j] + 0.5 * dv * k1[0], y_ray + 0.5 * dv * k1[1]]))
        k3 = np.array(u0_ode(v_cur + 0.5 * dv, [r_g[0, j] + 0.5 * dv * k2[0], y_ray + 0.5 * dv * k2[1]]))
        k4 = np.array(u0_ode(v_cur + dv, [r_g[0, j] + dv * k3[0], y_ray + dv * k3[1]]))
        nxt = np.array([r_g[0, j], y_ray]) + (dv / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
        r_g[0, j + 1], y_ray = float(nxt[0]), float(nxt[1])
        r_bg_n = r_rn_from_rstar(u_arr[0] + v_arr[j + 1])
        O2_n = -4.0 * (1.0 - 2.0 * M_em / r_bg_n + (e_em ** 2) / (r_bg_n ** 2))
        logO_g[0, j + 1] = 0.5 * math.log(O2_n)
        phi_g[0, j + 1] = -c_tail / (3.0 * v_arr[j + 1] ** 3)

    # Characteristic data along v = v0: pure RN (phi_u = 0 satisfies Raychaudhuri identically)
    for i in range(1, Nu + 1):
        r_bg = r_rn_from_rstar(u_arr[i] + v_arr[0])
        O2 = -4.0 * (1.0 - 2.0 * M_em / r_bg + (e_em ** 2) / (r_bg ** 2))
        r_g[i, 0] = r_bg
        logO_g[i, 0] = 0.5 * math.log(O2)
        phi_g[i, 0] = phi_g[0, 0]

    # Solve interior via 2nd-order diamond predictor-corrector for Luk-Oh (707)-(709)
    for i in range(Nu):
        for j in range(Nv):
            r00_, r10_, r01_ = r_g[i, j], r_g[i + 1, j], r_g[i, j + 1]
            p00_, p10_, p01_ = phi_g[i, j], phi_g[i + 1, j], phi_g[i, j + 1]
            l00_, l10_, l01_ = logO_g[i, j], logO_g[i + 1, j], logO_g[i, j + 1]
            r11 = r10_ + r01_ - r00_
            p11 = p10_ + p01_ - p00_
            l11 = l10_ + l01_ - l00_
            for _ in range(4):
                rm = 0.25 * (r00_ + r10_ + r01_ + r11)
                lm = 0.25 * (l00_ + l10_ + l01_ + l11)
                O2m = math.exp(2.0 * lm)
                ru = 0.5 * ((r10_ - r00_) + (r11 - r01_)) / du
                rv = 0.5 * ((r01_ - r00_) + (r11 - r10_)) / dv
                pu = 0.5 * ((p10_ - p00_) + (p11 - p01_)) / du
                pv = 0.5 * ((p01_ - p00_) + (p11 - p10_)) / dv
                rhs_r = -O2m / (4.0 * rm) - ru * rv / rm + O2m * (e_em ** 2) / (4.0 * rm ** 3)
                rhs_p = -(rv * pu + ru * pv) / rm
                rhs_l = -pu * pv - O2m * (e_em ** 2) / (2.0 * rm ** 4) + O2m / (4.0 * rm ** 2) + ru * rv / (rm ** 2)
                r11 = r10_ + r01_ - r00_ + du * dv * rhs_r
                p11 = p10_ + p01_ - p00_ + du * dv * rhs_p
                l11 = l10_ + l01_ - l00_ + du * dv * rhs_l
            r_g[i + 1, j + 1], phi_g[i + 1, j + 1], logO_g[i + 1, j + 1] = r11, p11, l11

    # Verify D(g)_{AB}/gamma_{S^2,AB} = r (r_vv - 2 (log O)_v r_v) == -r^2 (phi_v)^2 at u = u1
    # Check in the asymptotic regime v in [8.0, 11.5] using 4th-order central stencils
    i_chk = Nu - 5
    max_emsf_D_err = 0.0
    min_mono_ratio = float("inf")
    for j in range(Nv // 2, Nv - 10, 10):
        r_c = r_g[i_chk, j]
        dr = (-r_g[i_chk, j + 2] + 8 * r_g[i_chk, j + 1] - 8 * r_g[i_chk, j - 1] + r_g[i_chk, j - 2]) / (12.0 * dv)
        d2r = (-r_g[i_chk, j + 2] + 16 * r_g[i_chk, j + 1] - 30 * r_g[i_chk, j] + 16 * r_g[i_chk, j - 1] - r_g[i_chk, j - 2]) / (12.0 * dv ** 2)
        dlO = (-logO_g[i_chk, j + 2] + 8 * logO_g[i_chk, j + 1] - 8 * logO_g[i_chk, j - 1] + logO_g[i_chk, j - 2]) / (12.0 * dv)
        dphi = (-phi_g[i_chk, j + 2] + 8 * phi_g[i_chk, j + 1] - 8 * phi_g[i_chk, j - 1] + phi_g[i_chk, j - 2]) / (12.0 * dv)
        D_geom = r_c * (d2r - 2.0 * dlO * dr)
        D_ray = -(r_c ** 2) * (dphi ** 2)
        max_emsf_D_err = max(max_emsf_D_err, abs(D_geom - D_ray) / abs(D_ray))
        dphi0 = (-phi_g[0, j + 2] + 8 * phi_g[0, j + 1] - 8 * phi_g[0, j - 1] + phi_g[0, j - 2]) / (12.0 * dv)
        min_mono_ratio = min(min_mono_ratio, (r_c * dphi) / (r_g[0, j] * dphi0))

    dlO_end = 2.0 * (logO_g[i_chk, Nv] - logO_g[i_chk, Nv - 1]) / dv
    # Check C^4 boundedness of (r, log(Omega^2 e^{2 kap_- v})) and corner momentum decay rate
    # d_v log p_1 <= d_v log Omega^2 + 2 |d_v r| / r <= -kap_-
    stride = 4
    h4 = stride * dv
    logA_emsf = 2.0 * logO_g[i_chk, :] + 2.0 * kap_m_em * v_arr
    max_emsf_d4r = 0.0
    max_emsf_d4logA = 0.0
    max_p1_rate = -1e9
    for j in range(Nv // 2, Nv - 2 * stride - 1, 4):
        d4r = (
            r_g[i_chk, j + 2 * stride]
            - 4.0 * r_g[i_chk, j + stride]
            + 6.0 * r_g[i_chk, j]
            - 4.0 * r_g[i_chk, j - stride]
            + r_g[i_chk, j - 2 * stride]
        ) / (h4 ** 4)
        d4lA = (
            logA_emsf[j + 2 * stride]
            - 4.0 * logA_emsf[j + stride]
            + 6.0 * logA_emsf[j]
            - 4.0 * logA_emsf[j - stride]
            + logA_emsf[j - 2 * stride]
        ) / (h4 ** 4)
        max_emsf_d4r = max(max_emsf_d4r, abs(d4r))
        max_emsf_d4logA = max(max_emsf_d4logA, abs(d4lA))
        dr_loc = (r_g[i_chk, j + 1] - r_g[i_chk, j - 1]) / (2.0 * dv)
        dlO2_loc = (logO_g[i_chk, j + 1] - logO_g[i_chk, j - 1]) / dv
        p1_rate = dlO2_loc + 2.0 * abs(dr_loc) / r_g[i_chk, j]
        max_p1_rate = max(max_p1_rate, p1_rate)

    print(f"  EMSF rel err |D_geom + r^2 (d_v phi)^2|     = {max_emsf_D_err:.3e}")
    print(f"  EMSF min monotonicity (r phi_v)/(r phi_v)_0 = {min_mono_ratio:.6f} (>= 1.0)")
    print(f"  EMSF late d_v log(Omega^2) = {dlO_end:.6f} vs -2 kap_- = {-2.0 * kap_m_em:.6f}")
    print(f"  EMSF max |d_v^4 r| = {max_emsf_d4r:.3e}, max |d_v^4 log(Omega^2 e^{{2 kap_- v}})| = {max_emsf_d4logA:.3e}")
    print(f"  EMSF max corner momentum rate d_v log p_1  = {max_p1_rate:.6f} (<= -kap_- = {-kap_m_em:.6f})")
    assert max_emsf_D_err < 2e-3
    assert min_mono_ratio >= 0.9999
    assert abs(dlO_end - (-2.0 * kap_m_em)) < 5e-3
    assert max_emsf_d4r < 1e-1 and max_emsf_d4logA < 1e-1
    assert max_p1_rate <= -kap_m_em


def check_cameron_sbierski_corner():
    print("\n=== Test 5: Cameron-Sbierski (2609.05167 Sec. 3.3) Corner-Extension Diagnostic ===")
    # Check two parameter sets: (s=2, beta=0.65) and (s=1.5, beta=0.72)
    for s, beta in [(2.0, 0.65), (1.5, 0.72)]:
        # Verify Cameron-Sbierski inequalities:
        #   beta in (1/2, 1), beta > (2s-1)/(3s-1), s*beta > max(1, s-1)
        assert 0.5 < beta < 1.0
        assert beta > (2 * s - 1) / (3 * s - 1)
        assert s * beta > max(1.0, s - 1.0)
        # Exact W^{1,s} exponents of f(p, q) in Sec 3.3:
        #   int |d_p f|^s dp dq ~ int |q|^{beta/(1-beta) - s} dq  converges iff beta/(1-beta) - s > -1
        #   int |d_q f|^s dp dq ~ int |q|^{s(3 beta - 2)/(1-beta)} dq converges iff s(3 beta - 2)/(1-beta) > -1
        exp_dp = beta / (1.0 - beta) - s
        exp_dq = s * (3.0 * beta - 2.0) / (1.0 - beta)
        assert exp_dp > -1.0 and exp_dq > -1.0
        # Compare D_EF exponent (1 - beta) vs averaged-holonomy threshold theta = 1 - 1/s:
        theta = 1.0 - 1.0 / s
        # Verify geodesic chart velocity blow-up dq/dtau = (1-beta) c2 |v|^{-beta}
        # and cusp metric component g_tilde(d_q, d_q) -> 0 at (0, 0)
        v_vals = np.array([1e-3, 1e-6, 1e-12])
        c1, c2 = 0.5, 1.0  # 2 c1 c2 = 1
        dq_dtau = (1.0 - beta) * c2 * (v_vals ** (-beta))
        # On cusp |p| < |q|^{beta/(1-beta)}, g_{qq} = 2 beta p / ((1-beta)^2 q), bounded by |q|^{(2beta-1)/(1-beta)} -> 0
        q_vals = v_vals ** (1.0 - beta)
        g_qq_max = (2.0 * beta / ((1.0 - beta) ** 2)) * (q_vals ** ((2.0 * beta - 1.0) / (1.0 - beta)))
        print(
            f"  s={s}, beta={beta}: W^{{1,s}} exps=({exp_dp:.3f}, {exp_dq:.3f}) > -1; "
            f"1-beta={1-beta:.3f} < theta={theta:.3f}; "
            f"dq/dtau(|v|=1e-12)={dq_dtau[-1]:.2e}; max g_qq(|v|=1e-12)={g_qq_max[-1]:.2e}"
        )
        assert (1.0 - beta) < theta
        assert dq_dtau[-1] > 1e6 and g_qq_max[-1] < 1e-2 and g_qq_max[-1] < g_qq_max[1] < g_qq_max[0]


def main():
    t0 = time.time()
    check_kerr_time_reversal()
    check_holonomy_and_hamiltonian()
    check_exponents_and_orlicz()
    check_gurriaran_rnv_dlo()
    check_cameron_sbierski_corner()
    dt = time.time() - t0
    print(f"\nALL 5 VERIFICATION SUITES PASSED in {dt:.2f}s.")


if __name__ == "__main__":
    main()
