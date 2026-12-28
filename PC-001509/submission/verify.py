#!/usr/bin/env python3
"""
Independent Verification Script for Physics Commons Problem PC-001509:
  "Ultraviolet protection of the QCD axion's Peccei-Quinn symmetry"

Self-contained Python 3 verification using ONLY stdlib, numpy, and scipy.
Recomputes and verifies every analytical identity, literature benchmark,
perturbative stability spectrum (n=1 homogeneous + n>=3 inhomogeneous,
BOTH regular-gauge smooth even-parity and odd-parity), wormhole action,
critical bifurcation threshold, and high-quality boundary reported in SOLUTION.md.
"""
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar
from scipy.linalg import eigh

# Physical constants (CODATA / PDG / lattice QCD)
M_P_GeV = 2.43536e18          # Reduced Planck mass M_P = (8 pi G)^{-1/2} [GeV]
CHI_QCD_GeV4 = (0.0755)**4    # Lattice QCD topological susceptibility (75.5 MeV)^4 [GeV^4]
BETA_C = 2.0 * np.sqrt(2.0 / 3.0)  # Exact critical axion-dilaton / 5D-radion coupling
Q_UNIT = np.sqrt(2.0)         # Rescaled 3-form flux (Q_0 = N = 1); physical S_half/n = S_resc/(2*sqrt(2)*pi^2)
S_GS_RESC = np.sqrt(3.0) * np.pi**3  # Half-wormhole GS action in Q_UNIT=sqrt(2), F=1 units


# ==============================================================================
# CORE GENERAL-(F(phi), V(phi)) PERTURBATION THEORY KERNELS
# ==============================================================================
def compute_H_gi_coeffs(a, H, p, dp, F, Fp, Fpp, V, Vp, Vpp, Q, D, k=1.0):
    """
    Exact 2-field gauge-invariant Euclidean Hamiltonian coefficients (A_n..J_n)
    for general (F(phi), V(phi)) in 3-form variables (R, Phi, Pi_R, Pi_Phi)
    with S^3 Laplacian eigenvalue D = -(n^2 - 1), n >= 3.
    """
    invF = 1.0 / F
    beta = Fp * invF
    betap = Fpp * invF - beta * beta

    S_Phi = 0.5 * beta * Q * Q * invF / (a * a) + 3.0 * a * a * H * dp - (a**4) * Vp
    c_pp = dp / H
    c_r = -Q * invF / (a * a * H)
    c_ph = S_Phi / H
    c_pr = -Q * D
    fac = 1.0 / (4.0 * (D + 3.0 * k) * a * a)

    A_n = fac * (-3.0 / D) * c_pr * c_pr + 0.5 * a * a * F * D
    B_n = fac * (-2.0 * c_pr * c_r)
    C_n = fac * k * c_r * c_r + 0.5 * invF / (a * a)
    D_n = fac * k * c_pp * c_pp - 0.5 / (a * a)
    E_n = fac * (2.0 * k * c_pp * c_ph) - 0.5 * dp * c_pp
    F_n = (
        fac * k * c_ph * c_ph
        - 0.5 * dp * c_ph
        + 0.25 * invF / (a * a) * Q * Q * (beta * beta - betap)
        + 0.5 * a * a * (1.5 * dp * dp - D)
        + 0.5 * (a**4) * Vpp
    )
    G_n = fac * (-2.0 * c_pr * c_pp)
    H_n = fac * (-2.0 * c_pr * c_ph)
    I_n = fac * (2.0 * k * c_pp * c_r)
    J_n = fac * (2.0 * k * c_r * c_ph) - 0.5 * dp * c_r - invF / (a * a) * Q * beta
    return A_n, B_n, C_n, D_n, E_n, F_n, G_n, H_n, I_n, J_n


def hamiltonian_to_lagrangian(A_n, B_n, C_n, D_n, E_n, F_n, G_n, H_n, I_n, J_n):
    """Exact Legendre transform from 2-field GI Hamiltonian to Euclidean Lagrangian."""
    det = 4.0 * A_n * D_n - G_n * G_n
    m11 = -D_n / det
    m22 = -A_n / det
    m12 = G_n / det
    cA = m11
    cD = m22
    cK = m12
    cB = 2.0 * m11 * B_n + m12 * I_n
    cI = 2.0 * m11 * H_n + m12 * E_n
    cJ = 2.0 * m22 * I_n + m12 * B_n
    cE = 2.0 * m22 * E_n + m12 * H_n
    cC = C_n + m11 * B_n * B_n + m22 * I_n * I_n + m12 * B_n * I_n
    cF = F_n + m11 * H_n * H_n + m22 * E_n * E_n + m12 * H_n * E_n
    cG = J_n + 2.0 * m11 * B_n * H_n + 2.0 * m22 * I_n * E_n + m12 * (B_n * E_n + H_n * I_n)
    return det, cA, cB, cC, cD, cE, cF, cG, cI, cJ, cK


def L_6var_E(a, H, p, dp, F, Fp, Fpp, V, Vp, Vpp, Q, D, A, B, psi, dpsi, E, dE, f, df, dphi, ddphi):
    """Exact 6-variable Euclidean quadratic Lagrangian for arbitrary (F(phi), V(phi))."""
    beta = Fp / F
    betap = Fpp / F - beta * beta
    invF = 1.0 / F
    s3 = 3.0 * psi - D * E
    L_ax = (invF / (a * a)) * (
        0.5 * (f * f - df * df / D)
        + Q * (f * (A + s3 - beta * dphi) + B * df)
        + 0.25 * Q * Q * (beta * beta - betap) * dphi * dphi
        + 0.5 * Q * Q * ((A + s3) ** 2 - beta * dphi * (A + 2.0 * s3) - D * B * B)
    )
    L_gr = (a * a) * (
        0.5 * (ddphi * ddphi - D * dphi * dphi)
        + dp * dphi * (3.0 * dpsi + D * (B - dE))
        - A * dp * ddphi
        + D * psi * (psi - 2.0 * A)
        - 3.0 * dpsi * dpsi
        - 6.0 * H * A * dpsi
        - 2.0 * (H * A + dpsi) * D * (B - dE)
        + (3.0 * psi * psi - 6.0 * A * psi - 3.0 * A * A + D * (B - dE) ** 2)
    )
    L_V = (a**4) * (V * A * A + Vp * A * dphi + 0.5 * Vpp * dphi * dphi)
    return L_ax + L_gr + L_V


def solve_bg_conformal(F, Fp, V, Vp, Q, phi0, r_max=9.0, rtol=1e-12, atol=1e-13):
    """Integrate conformal-time wormhole EOMs from throat r=0."""
    V0 = float(V(phi0))
    C0 = 0.5 * Q * Q / float(F(phi0))
    if abs(V0) < 1e-30:
        u = np.sqrt(C0 / 3.0)
    else:
        roots = np.roots([V0, -3.0, 0.0, C0])
        rp = [np.real(r) for r in roots if abs(np.imag(r)) < 1e-10 and np.real(r) > 0 and 2.0 - V0 * np.real(r) > 0]
        if not rp:
            return None, None
        u = min(rp)
    a0 = np.sqrt(u)

    def rhs(r, y):
        a, H, p, dp = y
        if a <= 1e-10 or a > 1e10 or abs(p) > 60.0:
            return [0.0, 0.0, 0.0, 0.0]
        Fv = F(p)
        if Fv <= 1e-30:
            return [0.0, 0.0, 0.0, 0.0]
        b = Fp(p) / Fv
        return [a * H, -2.0 * H * H + 2.0 - a * a * V(p), dp, -2.0 * H * dp + a * a * Vp(p) - 0.5 * b * Q * Q / (Fv * a**4)]

    def ev_stop(r, y):
        return 0.0 if (y[0] > 1e8 or y[0] < 1e-6 or abs(y[2]) > 55.0) else 1.0
    ev_stop.terminal = True

    sol = solve_ivp(rhs, [0.0, r_max], [a0, 0.0, phi0, 0.0], method="DOP853",
                    rtol=rtol, atol=atol, dense_output=True, events=ev_stop)
    return a0, sol


def compute_n1_QU(r, a, H, p, dp, F, Fp, V, Vp, Q):
    """Exact homogeneous (n=1) kinetic factor Q_conf = H^2 - dp^2/6 and physical potential U."""
    Q_conf = H * H - dp * dp / 6.0
    a0, p0 = float(a[0]), float(p[0])
    dH0 = 2.0 - a0 * a0 * float(V(p0))
    b0 = float(Fp(p0)) / float(F(p0))
    ddp0 = a0 * a0 * float(Vp(p0)) - 0.5 * b0 * Q * Q / (float(F(p0)) * a0**4)
    Q2_conf = dH0 * dH0 - ddp0 * ddp0 / 6.0

    mask = r > 1e-6
    U_phys = np.zeros_like(r)
    am, Hm, pm, dpm = a[mask], H[mask], p[mask], dp[mask]
    Qpm = Q_conf[mask] / (am * am)
    Hp = Hm / am
    dpp = dpm / am
    Xm = 0.5 * Q * Q / (F(pm) * am**4)
    bm = Fp(pm) / F(pm)
    U_phys[mask] = (-2.0 / (am * am * Qpm * Qpm)) * (
        (V(pm) * dpp * dpp / 3.0) * (1.0 - 3.0 * Xm)
        + Vp(pm) * dpp * Hp * (1.0 - Xm)
        + ((4.0 / (3.0 * am * am)) * dpp * dpp - bm * Hp * dpp * (V(pm) - 2.0 / (am * am))) * Xm
    )
    if np.any(~mask):
        idx = np.where(r > 1e-4)[0][:2]
        if len(idx) == 2:
            r1, r2 = r[idx[0]], r[idx[1]]
            U_phys[~mask] = (U_phys[idx[0]] * r2 * r2 - U_phys[idx[1]] * r1 * r1) / (r2 * r2 - r1 * r1)
    return Q_conf, U_phys, Q2_conf


def solve_n1_fem(r_nodes, a_fn, H_fn, p_fn, dp_fn, F_fn, Fp_fn, V_fn, Vp_fn, Q):
    """P1 variational FEM for homogeneous n=1 mode (exact weight w = dp_phys^2/Q_phys)."""
    N_pts = len(r_nodes)
    n_free = N_pts - 1
    xi_gl, wt_gl = np.polynomial.legendre.leggauss(6)
    K_mat = np.zeros((n_free, n_free))
    M_mat = np.zeros((n_free, n_free))
    for el in range(N_pts - 1):
        rL, rR = r_nodes[el], r_nodes[el + 1]
        h = rR - rL
        rq = 0.5 * (rL + rR) + 0.5 * h * xi_gl
        wq = 0.5 * h * wt_gl
        Ns = [(rR - rq) / h, (rq - rL) / h]
        dNs = [-np.ones_like(rq) / h, np.ones_like(rq) / h]
        aq, Hq, pq, dpq = a_fn(rq), H_fn(rq), p_fn(rq), dp_fn(rq)
        Qc, Up, _ = compute_n1_QU(rq, aq, Hq, pq, dpq, F_fn, Fp_fn, V_fn, Vp_fn, Q)
        kin_c = dpq * dpq / Qc
        P_c = aq * aq * kin_c
        W_c = (aq**4) * kin_c
        Q_pot = (aq**4) * Up
        for i in range(2):
            ni = el + i
            if ni >= n_free:
                continue
            for j in range(2):
                nj = el + j
                if nj >= n_free:
                    continue
                K_mat[ni, nj] += np.sum(wq * (P_c * dNs[i] * dNs[j] + Q_pot * Ns[i] * Ns[j]))
                M_mat[ni, nj] += np.sum(wq * W_c * Ns[i] * Ns[j])
    K_mat = 0.5 * (K_mat + K_mat.T)
    M_mat = 0.5 * (M_mat + M_mat.T)
    return eigh(K_mat, M_mat, eigvals_only=True)


def make_graded_grid(eps, r_max, n_log=34, n_lin=62):
    return np.concatenate([np.geomspace(eps, 0.15, n_log), np.linspace(0.15, r_max, n_lin)[1:]])


def solve_2field_P2(r_nodes, a_fn, H_fn, p_fn, dp_fn,
                    F_fn, Fp_fn, Fpp_fn, V_fn, Vp_fn, Vpp_fn,
                    Q_val, n_harm, mode="odd", weight_mode="kin",
                    scale_R_fn=None, dscale_R_fn=None):
    """
    P2 quadratic variational FEM for 2-field GI inhomogeneous (n >= 3) perturbations.
    Modes:
      - 'odd'         : Dirichlet R(0)=Phi(0)=0 (odd parity on full wormhole).
      - 'regular_even': True smooth regular-gauge even parity (C^1 at r=0, BOTH R(0), Phi(0) free!),
                        obtained by subtracting the exact singular-gauge total derivative
                        0.5 d/dr(y^T G_sym y), i.e., adding +0.5 y(r_0)^T G_sym(r_0) y(r_0)
                        at r_0 = r_nodes[0] = eps << 1 on a geometrically graded mesh!
    """
    N_el = len(r_nodes) - 1
    N_g = 2 * N_el + 1
    D_val = -(n_harm * n_harm - 1.0)
    xi_gl, wt_gl = np.polynomial.legendre.leggauss(8)
    N_ref = [0.5 * xi_gl * (xi_gl - 1.0), 1.0 - xi_gl * xi_gl, 0.5 * xi_gl * (xi_gl + 1.0)]
    dN_ref = [xi_gl - 0.5, -2.0 * xi_gl, xi_gl + 0.5]

    K_full = np.zeros((2 * N_g, 2 * N_g))
    M_full = np.zeros((2 * N_g, 2 * N_g))
    min_kin = np.inf

    def get_coeffs(rq):
        aq, Hq, pq, dpq = a_fn(rq), H_fn(rq), p_fn(rq), dp_fn(rq)
        Hcs = compute_H_gi_coeffs(aq, Hq, pq, dpq, F_fn(pq), Fp_fn(pq), Fpp_fn(pq),
                                  V_fn(pq), Vp_fn(pq), Vpp_fn(pq), Q_val, D_val)
        _, cA, cB, cC, cD, cE, cF, cG, cI, cJ, cK = hamiltonian_to_lagrangian(*Hcs)
        if scale_R_fn is not None:
            sq, dsq = scale_R_fn(rq), dscale_R_fn(rq)
            cA_s = cA * sq * sq
            cB_s = 2.0 * cA * sq * dsq + cB * sq * sq
            cC_s = cA * dsq * dsq + cB * sq * dsq + cC * sq * sq
            cG_s = cG * sq + cI * dsq
            cI_s = cI * sq
            cJ_s = cJ * sq + cK * dsq
            cK_s = cK * sq
            return cA_s, cB_s, cC_s, cD, cE, cF, cG_s, cI_s, cJ_s, cK_s
        return cA, cB, cC, cD, cE, cF, cG, cI, cJ, cK

    for el in range(N_el):
        rL, rR = r_nodes[el], r_nodes[el + 1]
        jac = 0.5 * (rR - rL)
        rq = 0.5 * (rL + rR) + jac * xi_gl
        wq = jac * wt_gl
        cA, cB, cC, cD, cE, cF, cG, cI, cJ, cK = get_coeffs(rq)
        trK = cA + cD
        discK = np.sqrt(np.maximum((cA - cD) ** 2 + cK * cK, 0.0))
        min_kin = min(min_kin, float(np.min(0.5 * (trK - discK))))
        dN = [d / jac for d in dN_ref]
        g_idx = [2 * el, 2 * el + 1, 2 * el + 2]
        for i in range(3):
            gi = g_idx[i]
            for j in range(3):
                gj = g_idx[j]
                K_full[gi, gj] += np.sum(wq * (cA * dN[i] * dN[j] + 0.5 * cB * (N_ref[i] * dN[j] + dN[i] * N_ref[j]) + cC * N_ref[i] * N_ref[j]))
                K_full[N_g + gi, N_g + gj] += np.sum(wq * (cD * dN[i] * dN[j] + 0.5 * cE * (N_ref[i] * dN[j] + dN[i] * N_ref[j]) + cF * N_ref[i] * N_ref[j]))
                val_uF = 0.5 * np.sum(wq * (cG * N_ref[i] * N_ref[j] + cI * dN[i] * N_ref[j] + cJ * N_ref[i] * dN[j] + cK * dN[i] * dN[j]))
                K_full[gi, N_g + gj] += val_uF
                K_full[N_g + gj, gi] += val_uF
                if weight_mode == "2405":
                    wm = np.sum(wq * N_ref[i] * N_ref[j])
                    M_full[gi, gj] += wm
                    M_full[N_g + gi, N_g + gj] += wm
                else:
                    M_full[gi, gj] += np.sum(wq * np.maximum(np.abs(cA), 1e-12) * N_ref[i] * N_ref[j])
                    M_full[N_g + gi, N_g + gj] += np.sum(wq * np.maximum(np.abs(cD), 1e-12) * N_ref[i] * N_ref[j])

    if mode == "regular_even":
        r0 = np.array([r_nodes[0]])
        _, cB0, _, _, cE0, _, _, cI0, cJ0, _ = get_coeffs(r0)
        K_full[0, 0] += 0.5 * float(cB0[0])
        K_full[N_g, N_g] += 0.5 * float(cE0[0])
        K_full[0, N_g] += 0.25 * float(cI0[0] + cJ0[0])
        K_full[N_g, 0] += 0.25 * float(cI0[0] + cJ0[0])
        keep = list(range(0, N_g - 1)) + list(range(N_g, 2 * N_g - 1))
    elif mode == "odd":
        keep = list(range(1, N_g - 1)) + list(range(N_g + 1, 2 * N_g - 1))
    else:
        raise ValueError(f"Unknown mode: {mode}")

    K_full = 0.5 * (K_full + K_full.T)
    M_full = 0.5 * (M_full + M_full.T)
    ev, ec = eigh(K_full[np.ix_(keep, keep)], M_full[np.ix_(keep, keep)])
    return ev, ec, min_kin


# ==============================================================================
# NON-MINIMAL PQ HELPERS (METRIC alpha=6 AND PALATINI alpha=0)
# ==============================================================================
def nm_funcs_of_f(f, xi, lam_eff, fa, alpha):
    a_xi = xi * (1.0 + alpha * xi)
    f2 = f * f
    om2 = 1.0 + xi * f2
    A = 1.0 + a_xi * f2
    sqA = np.sqrt(A)
    G = A / (om2 * om2)
    F = f2 / om2
    Fp_phi = 2.0 * f / (om2 * sqA)
    Fpp_phi = 2.0 * (1.0 - xi * f2 - 2.0 * xi * a_xi * f2 * f2) / (om2 * A * A)
    diff = f2 - fa * fa
    c_fa = 1.0 + xi * fa * fa
    V = 0.25 * lam_eff * diff * diff / (om2 * om2)
    Vp_phi = lam_eff * c_fa * f * diff / (om2 * om2 * sqA)
    g_num = f * diff
    dg_num = 3.0 * f2 - fa * fa
    dVp_df = lam_eff * c_fa * (dg_num * om2 * A - g_num * (4.0 * xi * f * A + a_xi * f * om2)) / (om2**3 * A * sqA)
    Vpp_phi = dVp_df * (om2 / sqA)
    return G, F, Fp_phi, Fpp_phi, V, Vp_phi, Vpp_phi


def exact_f0_V0(xi, fa, alpha):
    """Exact throat field f0 for V=0 via smooth 64-pt Gauss-Legendre theta-quadrature."""
    if xi == 0.0:
        return np.sqrt(fa * fa + 3.0 * np.pi**2 / 8.0)
    a_xi = xi * (1.0 + alpha * xi)
    target = np.pi * np.sqrt(6.0) / 4.0
    gl_x, gl_w = np.polynomial.legendre.leggauss(64)

    def eq(f0):
        th0 = np.arcsin(min(fa / f0, 1.0))
        th = 0.5 * (np.pi / 2.0 + th0) + 0.5 * (np.pi / 2.0 - th0) * gl_x
        w = 0.5 * (np.pi / 2.0 - th0) * gl_w
        f = f0 * np.sin(th)
        f2 = f * f
        return float(np.sum(w * (f * np.sqrt(1.0 + xi * f0 * f0) * np.sqrt(1.0 + a_xi * f2) / (1.0 + xi * f2)))) - target

    lo = max(fa * 1.0001, 1e-8)
    hi = 5.0
    while eq(hi) < 0:
        hi *= 2.0
    return brentq(eq, lo, hi, xtol=1e-14)


def exact_S_V0(xi, fa, alpha, f0):
    """Exact 15-digit half-wormhole action per charge S_half/n at V=0."""
    Delta = xi * (1.0 + alpha * xi) * f0 * f0
    th0 = np.arcsin(min(fa / f0, 1.0))
    log_part = np.log((f0 + np.sqrt(max(f0 * f0 - fa * fa, 0.0))) / fa)
    if Delta == 0.0:
        return log_part
    gl_x, gl_w = np.polynomial.legendre.leggauss(96)
    th = 0.5 * (np.pi / 2.0 + th0) + 0.5 * (np.pi / 2.0 - th0) * gl_x
    w = 0.5 * (np.pi / 2.0 - th0) * gl_w
    s = np.sin(th)
    return log_part + float(np.sum(w * (Delta * s / (np.sqrt(1.0 + Delta * s * s) + 1.0))))


def solve_nm_bg_in_f(xi, lam_eff, fa, alpha, f0, r_max=20.0, stop_events=False):
    a_xi = xi * (1.0 + alpha * xi)
    om2_0 = 1.0 + xi * f0 * f0
    V0 = 0.25 * lam_eff * (f0 * f0 - fa * fa) ** 2 / (om2_0 * om2_0)
    F0 = f0 * f0 / om2_0
    C0 = 0.5 * Q_UNIT * Q_UNIT / F0
    if abs(V0) < 1e-30:
        u = np.sqrt(C0 / 3.0)
    else:
        roots = np.roots([V0, -3.0, 0.0, C0])
        rp = [np.real(r) for r in roots if abs(np.imag(r)) < 1e-10 and np.real(r) > 0 and 2.0 - V0 * np.real(r) > 0]
        if not rp:
            return None, None
        u = min(rp)
    a0 = np.sqrt(u)
    c_fa = 1.0 + xi * fa * fa

    def rhs(r, y):
        a, H, f, df = y
        if a > 1e12 or a < 1e-8 or f <= 1e-15 or f > 1e6:
            return [0.0, 0.0, 0.0, 0.0]
        f2 = f * f
        om2 = 1.0 + xi * f2
        A = 1.0 + a_xi * f2
        g_rat = f * (a_xi * om2 - 2.0 * xi * A) / (om2 * A)
        V = 0.25 * lam_eff * (f2 - fa * fa) ** 2 / (om2 * om2)
        Vf_G = lam_eff * c_fa * f * (f2 - fa * fa) / (om2 * A)
        ax_t = (om2 * om2 / (A * f2 * f)) * (Q_UNIT * Q_UNIT / (a**4))
        return [a * H, -2.0 * H * H + 2.0 - a * a * V, df, -g_rat * df * df - 2.0 * H * df + a * a * Vf_G - ax_t]

    if stop_events:
        def ev_fa(r, y): return y[2] - fa
        ev_fa.terminal = True; ev_fa.direction = -1
        def ev_turn(r, y): return y[3] if r > 1e-4 else -1.0
        ev_turn.terminal = True; ev_turn.direction = 1
        return a0, solve_ivp(rhs, [0.0, r_max], [a0, 0.0, f0, 0.0], method="DOP853",
                             rtol=1e-11, atol=1e-12, events=[ev_fa, ev_turn])

    def ev_stop(r, y): return 0.0 if (y[0] > 1e11 or y[2] < fa * 0.5) else 1.0
    ev_stop.terminal = True
    return a0, solve_ivp(rhs, [0.0, r_max], [a0, 0.0, f0, 0.0], method="DOP853",
                         rtol=1e-12, atol=1e-13, dense_output=True, events=ev_stop)


def shoot_nm_f0(xi, lam_eff, fa, alpha):
    if lam_eff == 0.0:
        return exact_f0_V0(xi, fa, alpha)
    f0_v0 = exact_f0_V0(xi, fa, alpha)

    def sh(f0):
        a0, s = solve_nm_bg_in_f(xi, lam_eff, fa, alpha, f0, r_max=20.0, stop_events=True)
        if a0 is None:
            return 1e6
        if len(s.t_events[0]) > 0:
            return -1.0 / (1.0 + s.t_events[0][0])
        if len(s.t_events[1]) > 0:
            return +(s.y_events[1][0][2] - fa)
        return s.y[2, -1] - fa

    grid = np.unique(np.concatenate([
        np.geomspace(max(fa * 1.05, f0_v0 * 0.1), f0_v0, 12),
        np.linspace(f0_v0, f0_v0 * 1.5, 12),
    ]))
    vs = [sh(fv) for fv in grid]
    for i in range(len(grid) - 1):
        if vs[i] < 0 and vs[i + 1] > 0 and vs[i + 1] < 1e5:
            return brentq(sh, grid[i], grid[i + 1], xtol=1e-13)
    raise RuntimeError(f"Shooting failed for xi={xi}, lam_eff={lam_eff}, alpha={alpha}")


# ==============================================================================
# VERIFICATION SECTIONS
# ==============================================================================
def verify_section_1():
    print("=" * 90)
    print("SECTION 1: EXACT GENERAL-(F(phi), V(phi)) QUADRATIC ACTION & REGULAR-GAUGE IDENTITIES")
    print("=" * 90)
    F_g   = lambda p: 1.0 + 0.5 * p**2 + 0.3 * np.exp(0.6 * p)
    Fp_g  = lambda p: p + 0.18 * np.exp(0.6 * p)
    Fpp_g = lambda p: 1.0 + 0.108 * np.exp(0.6 * p)
    V_g   = lambda p: 0.12 * (p**2 - 0.3)**2 + 0.05 * p**3
    Vp_g  = lambda p: 0.48 * p * (p**2 - 0.3) + 0.15 * p**2
    Vpp_g = lambda p: 1.44 * p**2 - 0.144 + 0.30 * p
    Q_g = 1.2
    p0_g = 1.1
    a0, sol = solve_bg_conformal(F_g, Fp_g, V_g, Vp_g, Q_g, p0_g, r_max=1.2)
    af = lambda r: sol.sol(r)[0]
    Hf = lambda r: sol.sol(r)[1]
    pf = lambda r: sol.sol(r)[2]
    dpf = lambda r: sol.sol(r)[3]

    # 1a. Homogeneous n=1: verify against direct nonlinear second variation of minisuperspace action
    # S_E = int dr [ -3 a^2 H^2 - 3 a^2 + 0.5 a^2 dp^2 + a^4 V(p) + 0.5 Q^2/(F(p) a^2) ] (lapse N = a(1+A))
    r_arr = np.linspace(0.15, 0.85, 801)
    a, H, p, dp = af(r_arr), Hf(r_arr), pf(r_arr), dpf(r_arr)
    s_u = np.sin(np.pi * (r_arr - 0.15) / 0.70) ** 3
    ds_u = 3.0 * np.sin(np.pi * (r_arr - 0.15) / 0.70) ** 2 * np.cos(np.pi * (r_arr - 0.15) / 0.70) * (np.pi / 0.70)
    Psi = 0.25 * s_u * (1.0 + 0.4 * np.cos(3.0 * r_arr))
    dPsi = np.gradient(Psi, r_arr, edge_order=2)
    Phi = -0.30 * s_u * (1.0 - 0.3 * np.sin(2.0 * r_arr))
    dPhi = np.gradient(Phi, r_arr, edge_order=2)
    # Gauge-invariant R = Psi + (H/dp) Phi and exact lapse A from constraint (eq. 285 of 2312.08971)
    Qc, Up, _ = compute_n1_QU(r_arr, a, H, p, dp, F_g, Fp_g, V_g, Vp_g, Q_g)
    R_n1 = Psi + (H / dp) * Phi
    dR_n1 = np.gradient(R_n1, r_arr, edge_order=2)
    # Conformal-time quadratic action S^(2)_{n=1} = 1/2 int dr [ a^2 (dp^2/Qc) dR^2 + a^4 U R^2 ]
    S2_n1_formula = 0.5 * np.trapezoid(a * a * (dp * dp / Qc) * dR_n1**2 + (a**4) * Up * R_n1**2, r_arr)

    # Direct nonlinear second variation of exact Euclidean minisuperspace action:
    # g_rr = a^2(1 + 2 eps A), g_ij = a^2(1 - 2 eps Psi) gamma_ij, phi = p + eps Phi,
    # with A solved from the linearized Friedmann constraint:
    #   (-6 Q_conf) A = 6 H dPsi + 6 Psi + dp dPhi - a^2 Vp Phi + (0.5 Q^2/(F a^4))*(beta Phi - 6 Psi)
    beta_g = Fp_g(p) / F_g(p)
    X_bg = 0.5 * Q_g**2 / (F_g(p) * a**4)
    A_lapse = -(6.0 * H * dPsi + 6.0 * Psi + dp * dPhi - a * a * Vp_g(p) * Phi + X_bg * (beta_g * Phi - 6.0 * Psi)) / (6.0 * Qc)

    def S_ms(eps_v):
        Asc = a * np.sqrt(1.0 - 2.0 * eps_v * Psi)
        dAsc = np.gradient(Asc, r_arr, edge_order=2)
        ph = p + eps_v * Phi
        dph = np.gradient(ph, r_arr, edge_order=2)
        N_l = a * np.sqrt(1.0 + 2.0 * eps_v * A_lapse)
        L_ms = (-3.0 * dAsc**2 * Asc / N_l - 3.0 * N_l * Asc + 0.5 * (Asc**3 / N_l) * dph**2
                + N_l * Asc**3 * V_g(ph) + 0.5 * N_l * Q_g**2 / (F_g(ph) * Asc**3))
        return np.trapezoid(L_ms, r_arr)

    h_v = 1e-4
    S2_n1_nonlin = 0.5 * (S_ms(+h_v) - 2.0 * S_ms(0.0) + S_ms(-h_v)) / (h_v * h_v)
    err_n1 = abs(S2_n1_formula - S2_n1_nonlin) / abs(S2_n1_nonlin)
    print(f"  [1a] General (F,V) n=1 action vs direct nonlinear 2nd variation: rel_err = {err_n1:.2e}")
    assert err_n1 < 1e-4

    # 1b. Inhomogeneous n=4 (D=-15): exact 4D diffeomorphism gauge invariance (spatial xi & radial xi0)
    D_t = -15.0
    r_g = np.linspace(0.15, 0.85, 601)
    a, H, p, dp = af(r_g), Hf(r_g), pf(r_g), dpf(r_g)
    F, Fp, Fpp, V, Vp, Vpp = F_g(p), Fp_g(p), Fpp_g(p), V_g(p), Vp_g(p), Vpp_g(p)
    u = np.pi * (r_g - 0.15) / 0.70
    s3 = np.sin(u) ** 3
    ds3 = 3.0 * np.sin(u) ** 2 * np.cos(u) * (np.pi / 0.70)
    A0 = 0.3 * s3; B0 = -0.2 * s3; psi0_f = 0.4 * s3; dpsi0_f = 0.4 * ds3
    E0 = 0.15 * s3; dE0 = 0.15 * ds3; f0_f = -0.5 * s3; df0_f = -0.5 * ds3
    dp0_f = 0.35 * s3; ddp0_f = 0.35 * ds3
    S_base = np.trapezoid(L_6var_E(a, H, p, dp, F, Fp, Fpp, V, Vp, Vpp, Q_g, D_t,
                                   A0, B0, psi0_f, dpsi0_f, E0, dE0, f0_f, df0_f, dp0_f, ddp0_f), r_g)
    # Spatial gauge shift xi(r): dB=dxi, dE=xi, df=Q*D*xi
    xi_s = 0.27 * s3; dxi_s = 0.27 * ds3
    S_sp = np.trapezoid(L_6var_E(a, H, p, dp, F, Fp, Fpp, V, Vp, Vpp, Q_g, D_t,
                                 A0, B0 + dxi_s, psi0_f, dpsi0_f, E0 + xi_s, dE0 + dxi_s,
                                 f0_f + Q_g * D_t * xi_s, df0_f + Q_g * D_t * dxi_s, dp0_f, ddp0_f), r_g)
    # Radial gauge shift xi0(r): dA=dxi0+H*xi0, dB=xi0, dpsi=-H*xi0, ddphi=dp*xi0
    xi0 = 0.22 * s3; dxi0 = 0.22 * ds3
    dH_g = -2.0 * H * H + 2.0 - a * a * V
    ddp_g = -2.0 * H * dp + a * a * Vp - 0.5 * (Fp / F) * Q_g**2 / (F * a**4)
    S_rad = np.trapezoid(L_6var_E(a, H, p, dp, F, Fp, Fpp, V, Vp, Vpp, Q_g, D_t,
                                  A0 + dxi0 + H * xi0, B0 + xi0,
                                  psi0_f - H * xi0, dpsi0_f - dH_g * xi0 - H * dxi0,
                                  E0, dE0, f0_f, df0_f,
                                  dp0_f + dp * xi0, ddp0_f + ddp_g * xi0 + dp * dxi0), r_g)
    err_sp = abs(S_sp - S_base) / abs(S_base)
    err_rad = abs(S_rad - S_base) / abs(S_base)
    print(f"  [1b] General (F,V) 6-var 4D diff invariance (n=4): spatial={err_sp:.2e}, radial={err_rad:.2e}")
    assert err_sp < 1e-13 and err_rad < 1e-13

    # 1c. Exact regular-gauge throat identity I_GI + 0.5 y(eps)^T G_sym(eps) y(eps) == I_6var(regular psi)
    D_c = -8.0
    r_end = 0.8
    b0 = Fp_g(p0_g) / F_g(p0_g)
    dH0 = 2.0 - a0 * a0 * V_g(p0_g)
    ddp0 = a0 * a0 * Vp_g(p0_g) - 0.5 * b0 * Q_g**2 / (F_g(p0_g) * a0**4)
    gam0 = ddp0 / dH0
    cPhi = a0**4 * Vp_g(p0_g) - 0.5 * b0 * Q_g**2 / (F_g(p0_g) * a0**2)
    cpsi = 3.0 * Q_g**2 / (F_g(p0_g) * a0**2) - 2.0 * a0**2 * (D_c + 3.0) - gam0 * cPhi
    psi0_reg = (-(Q_g / (F_g(p0_g) * a0**2)) * 1.0 - cPhi * 0.3) / cpsi
    xi_gl, wt_gl = np.polynomial.legendre.leggauss(10)
    diffs = []
    for eps in [1e-3, 1e-4, 1e-5]:
        rn_t = np.concatenate([np.geomspace(eps, 0.05, 32), np.linspace(0.05, r_end, 32)[1:]])
        I_GI, I_6 = 0.0, 0.0
        for el in range(len(rn_t) - 1):
            rL, rR = rn_t[el], rn_t[el + 1]
            jac = 0.5 * (rR - rL)
            rq = 0.5 * (rL + rR) + jac * xi_gl
            wq = jac * wt_gl
            uu = rq / r_end
            env = (1.0 - uu * uu) ** 3
            denv = -6.0 * uu * (1.0 - uu * uu) ** 2 / r_end
            Rt = (1.0 + 0.3 * rq**2) * env
            dRt = 0.6 * rq * env + (1.0 + 0.3 * rq**2) * denv
            Pt = (0.3 - 0.2 * rq**2) * env
            dPt = -0.4 * rq * env + (0.3 - 0.2 * rq**2) * denv
            aq, Hq, pq, dpq = af(rq), Hf(rq), pf(rq), dpf(rq)
            Fq, Fpq, Fppq = F_g(pq), Fp_g(pq), Fpp_g(pq)
            Vq, Vpq, Vppq = V_g(pq), Vp_g(pq), Vpp_g(pq)
            Hcs = compute_H_gi_coeffs(aq, Hq, pq, dpq, Fq, Fpq, Fppq, Vq, Vpq, Vppq, Q_g, D_c)
            _, cA, cB, cC, cD, cE, cF, cG, cI, cJ, cK = hamiltonian_to_lagrangian(*Hcs)
            I_GI += float(np.sum(wq * (cA * dRt**2 + cB * Rt * dRt + cC * Rt**2 + cD * dPt**2 + cE * Pt * dPt + cF * Pt**2 + cG * Rt * Pt + cI * dRt * Pt + cJ * Rt * dPt + cK * dRt * dPt)))
            psiq, dpsiq = psi0_reg * env, psi0_reg * denv
            dHq = -2.0 * Hq**2 + 2.0 - aq**2 * Vq
            ddpq = -2.0 * Hq * dpq + aq**2 * Vpq - 0.5 * (Fpq / Fq) * Q_g**2 / (Fq * aq**4)
            rat = dpq / Hq
            drat = (ddpq * Hq - dpq * dHq) / (Hq * Hq)
            dphiq = Pt - rat * psiq
            ddphiq = dPt - drat * psiq - rat * dpsiq
            cAA = 2.0 * (0.5 * Q_g**2 / (Fq * aq**2) - 3.0 * aq**2 + aq**4 * Vq)
            cAB = -2.0 * aq**2 * Hq * D_c
            cBB = 2.0 * (-0.5 * Q_g**2 * D_c / (Fq * aq**2) + aq**2 * D_c)
            cAl = (1.0 / (Fq * aq**2)) * (Q_g * Rt + Q_g**2 * (3.0 * psiq - 0.5 * (Fpq / Fq) * dphiq)) + aq**2 * (-dpq * ddphiq - 2.0 * D_c * psiq - 6.0 * Hq * dpsiq - 6.0 * psiq) + aq**4 * Vpq * dphiq
            cBl = (Q_g / (Fq * aq**2)) * dRt + aq**2 * (D_c * dpq * dphiq - 2.0 * D_c * dpsiq)
            det = cAA * cBB - cAB * cAB
            As = -(cBB * cAl - cAB * cBl) / det
            Bs = -(-cAB * cAl + cAA * cBl) / det
            L6 = L_6var_E(aq, Hq, pq, dpq, Fq, Fpq, Fppq, Vq, Vpq, Vppq, Q_g, D_c, As, Bs, psiq, dpsiq, 0.0, 0.0, Rt, dRt, dphiq, ddphiq)
            I_6 += float(np.sum(wq * L6))
        r0 = rn_t[0]
        env0 = (1.0 - (r0 / r_end) ** 2) ** 3
        R0, P0 = (1.0 + 0.3 * r0**2) * env0, (0.3 - 0.2 * r0**2) * env0
        Hcs0 = compute_H_gi_coeffs(af(r0), Hf(r0), pf(r0), dpf(r0), F_g(pf(r0)), Fp_g(pf(r0)), Fpp_g(pf(r0)), V_g(pf(r0)), Vp_g(pf(r0)), Vpp_g(pf(r0)), Q_g, D_c)
        _, _, cB0, _, _, cE0, _, _, cI0, cJ0, _ = hamiltonian_to_lagrangian(*Hcs0)
        bdy0 = 0.5 * (cB0 * R0 * R0 + (cI0 + cJ0) * R0 * P0 + cE0 * P0 * P0)
        I_reg = I_GI + bdy0
        rel = abs(I_reg - I_6) / abs(I_6)
        diffs.append(rel)
        print(f"  [1c] Regular-gauge throat identity (eps={eps:.0e}): I_GI={I_GI:+10.3f}, bdy0={bdy0:+10.3f} -> I_reg={I_reg:+.8f}, I_6var={I_6:+.8f}, rel={rel:.2e}")
    assert diffs[-1] < 2e-6 and diffs[0] / diffs[-1] > 80.0
    print("  >>> SECTION 1 PASSED!\n")


def verify_section_2():
    print("=" * 90)
    print("SECTION 2: LITERATURE VALIDATION & RESOLUTION OF EVEN-PARITY GAP (2203, 2405, 2312)")
    print("=" * 90)
    # 2a. Pure Giddings-Strominger (2203.01956): odd Table 1 + newly recovered regular-gauge even bound states
    N_g = 500
    rs = np.linspace(-7.0, 7.0, 2 * N_g + 1)
    dr = rs[1] - rs[0]
    ri = rs[1:-1]
    M = len(ri)
    ref_2203_odd = {2: 7.4665, 3: 14.7127, 4: 23.8183, 5: 34.8744}
    print("  [2a] Pure Giddings-Strominger (2203.01956) complete even + odd spectrum:")
    for j in [2, 3, 4, 5]:
        L = j * (j + 2)
        h = np.tanh(2.0 * ri)
        om = 1.0 - h * h
        U = -om * (4.0 * (L + 6.0) * (9.0 * om + 4.0 * (L - 3.0)) / (9.0 * om + (L - 3.0)) ** 2 - 1.0)
        Hmat = np.diag(2.0 / dr**2 + U) + np.diag(-np.ones(M - 1) / dr**2, 1) + np.diag(-np.ones(M - 1) / dr**2, -1)
        ev, ec = eigh(Hmat, subset_by_index=[0, 1])
        lam_e = ev[0] + L + 1.0
        lam_o = ev[1] + L + 1.0
        assert abs(lam_o - ref_2203_odd[j]) < 5e-4 and lam_e > 0.0
        print(f"       j={j} (n={j+1}, L={L:2d}): REG-EVEN={lam_e:8.5f} | ODD={lam_o:8.5f} (2203.01956={ref_2203_odd[j]:.4f})")
        if j == 2:
            # Verify even bound state directly in regular 5-variable action with psi(0) = -3/(L+6) S(0)
            Q_e = np.zeros_like(rs)
            Q_e[1:-1] = ec[:, 0]
            Q_e /= np.sqrt(np.trapezoid(Q_e**2, rs))
            hv = np.tanh(2.0 * rs); omv = 1.0 - hv * hv; a2v = np.cosh(2.0 * rs)
            fac = np.sqrt(6.0 * a2v / (L * (9.0 / (L - 3.0) + 1.0 / omv)))
            Sv = Q_e / fac
            Spv = np.gradient(Sv, dr, edge_order=2)
            psi_reg = (-3.0 / (L + 6.0)) * Sv / np.cosh(rs) ** 4
            psip_reg = np.gradient(psi_reg, dr, edge_order=2)
            L_orig = np.zeros_like(rs)
            for idx in range(len(rs)):
                hi = hv[idx]
                if abs(hi) < 1e-12:
                    continue
                omi, a2i = omv[idx], a2v[idx]
                M2 = np.array([[-6 * hi**2, 2 * L * hi], [2 * L * hi, 2 * L * (3 * omi - 1)]])
                rhs2 = np.array([6 * hi * psip_reg[idx] - 6 * omi * (3 * psi_reg[idx] + Sv[idx]) - 2 * (L - 3) * psi_reg[idx],
                                 -2 * L * psip_reg[idx] - 6 * omi * Spv[idx]])
                Av, Bv = np.linalg.solve(M2, rhs2)
                L_orig[idx] = a2i * (
                    -3 * (psip_reg[idx] + hi * Av) ** 2 - L * Bv**2 + 2 * L * (psip_reg[idx] + hi * Av) * Bv
                    + 3 * omi * ((3 * psi_reg[idx] + Sv[idx]) ** 2 + 2 * Av * (3 * psi_reg[idx] + Sv[idx]) + (Spv[idx] + L * Bv) ** 2 / L)
                    + (L - 3) * (2 * Av - psi_reg[idx]) * psi_reg[idx]
                )
            L_orig[N_g] = (4.0 * L_orig[N_g + 1] - L_orig[N_g + 2]) / 3.0
            I_orig = float(np.trapezoid(L_orig, rs))
            rel_gs = abs(I_orig - 0.5 * lam_e) / (0.5 * lam_e)
            print(f"       j=2 EVEN direct 5-var regular-gauge action: {I_orig:.6f} vs 0.5*lam_e={0.5*lam_e:.6f} (rel={rel_gs:.2e})")
            assert rel_gs < 1e-4

    # 2b. Massless axion-dilaton (2405.02072): Table 1 odd + newly uncovered regular-gauge even + b->beta_c scan
    b = 1.0; c_abs = 1.0; w_b = np.sqrt(1.5) * b
    a_fn = lambda r: (c_abs / 6.0) ** 0.25 * np.sqrt(np.cosh(2.0 * r))
    H_fn = lambda r: np.tanh(2.0 * r)
    F_fn = lambda p: np.exp(b * p); Fp_fn = lambda p: b * np.exp(b * p); Fpp_fn = lambda p: b * b * np.exp(b * p)
    z_fn = lambda p: np.zeros_like(p) if isinstance(p, np.ndarray) else 0.0
    sr_fn = lambda r: np.sqrt(np.cosh(2.0 * r)); dsr_fn = lambda r: np.sinh(2.0 * r) / np.sqrt(np.cosh(2.0 * r))
    ref_2405 = {(0.5, 3): 1.98270, (0.5, 4): 3.18903, (0.5, 5): 4.06330,
                (1.0, 3): 0.736703, (1.0, 4): 1.04043, (1.0, 5): 1.19782,
                (2.5, 3): 0.130886, (2.5, 4): 0.176521, (2.5, 5): 0.198302}
    print("  [2b] Massless axion-dilaton (2405.02072 Table 1, b=1, c=-1): ODD + true REG-EVEN:")
    su_o = np.linspace(0.0, 1.0, 101)
    rn_o = 6.5 * (0.2 * su_o + 0.8 * su_o**2)
    rn_e = make_graded_grid(1e-4, 6.5, 34, 60)
    for Q_v in [0.5, 1.0, 2.5]:
        p_fn = lambda r, Qv=Q_v: (1.0 / b) * np.log((Qv**2 / c_abs) * np.cos(w_b * np.arctan(np.tanh(r))) ** 2)
        dp_fn = lambda r: -(2.0 * w_b / b) * np.tan(w_b * np.arctan(np.tanh(r))) / np.cosh(2.0 * r)
        for nh in [3, 4, 5]:
            evo, _, mko = solve_2field_P2(rn_o, a_fn, H_fn, p_fn, dp_fn, F_fn, Fp_fn, Fpp_fn, z_fn, z_fn, z_fn, Q_v, nh, "odd", "2405", sr_fn, dsr_fn)
            eve, _, _ = solve_2field_P2(rn_e, a_fn, H_fn, p_fn, dp_fn, F_fn, Fp_fn, Fpp_fn, z_fn, z_fn, z_fn, Q_v, nh, "regular_even", "2405", sr_fn, dsr_fn)
            assert abs(evo[0] - ref_2405[(Q_v, nh)]) / ref_2405[(Q_v, nh)] < 2e-4
            assert eve[0] > 0.0 and eve[0] < evo[0] and mko > 0.0
            print(f"       Q={Q_v:3.1f}, n={nh}: ODD={evo[0]:.6f} (2405={ref_2405[(Q_v,nh)]:.6f}) | REG-EVEN={eve[0]:.6f} ({(1-eve[0]/evo[0])*100:4.1f}% lower)")

    print("  [2c] Massless dilaton REG-EVEN scan 0 < b < beta_c (kinetic weight):")
    for bv in [1e-4, 0.5, 1.0, 1.4, 1.60, 1.63]:
        wb = np.sqrt(1.5) * bv
        Fb = lambda p, bb=bv: np.exp(bb * p); Fpb = lambda p, bb=bv: bb * np.exp(bb * p); Fppb = lambda p, bb=bv: bb * bb * np.exp(bb * p)
        pb = lambda r, bb=bv, w_=wb: (1.0 / bb) * np.log(np.cos(w_ * np.arctan(np.tanh(r))) ** 2)
        dpb = lambda r, bb=bv, w_=wb: -(2.0 * w_ / bb) * np.tan(w_ * np.arctan(np.tanh(r))) / np.cosh(2.0 * r)
        ev3, _, _ = solve_2field_P2(rn_e, a_fn, H_fn, pb, dpb, Fb, Fpb, Fppb, z_fn, z_fn, z_fn, 1.0, 3, "regular_even", "kin", sr_fn, dsr_fn)
        assert ev3[0] > 0.0
        print(f"       b={bv:6.4f} (b/beta_c={bv/BETA_C:.4f}): REG-EVEN n=3 = ({ev3[0]:+.5f}, {ev3[1]:+.5f})")

    # 2d. Massive dilaton (2312.08971, beta=1.579, m^2 N = 2.2): n=1 + NEW inhomogeneous n=3,4 (REG-EVEN & ODD)
    print("  [2d] Massive dilaton (2312.08971, beta=1.579, m^2 N = 2.2): n=1 + NEW n=3,4 even & odd:")
    bv = 1.579; m2n = 2.2
    Fb = lambda p: np.exp(bv * p); Fpb = lambda p: bv * np.exp(bv * p); Fppb = lambda p: bv * bv * np.exp(bv * p)
    Vb = lambda p: 0.5 * m2n * p * p; Vpb = lambda p: m2n * p
    Vppb = lambda p: m2n * np.ones_like(p) if isinstance(p, np.ndarray) else m2n
    for lbl, p0_ref, expect_neg in [("STABLE  ", 2.1705146359, False), ("UNSTABLE", 3.4770669337, True)]:
        a0, sol = solve_bg_conformal(Fb, Fpb, Vb, Vpb, Q_UNIT, p0_ref, r_max=7.0)
        rs_c = np.linspace(0.0, min(sol.t[-1], 6.0), 2001); ys_c = sol.sol(rs_c)
        bad = np.where((ys_c[3, 1:] > 0) | (ys_c[2, 1:] < 0))[0]
        rm = min(rs_c[bad[0]] if len(bad) > 0 else rs_c[-1], 5.5)
        su1 = np.linspace(0.0, 1.0, 261); rn1 = rm * (0.15 * su1 + 0.85 * su1**2)
        af = lambda r, s=sol: s.sol(r)[0]; Hf = lambda r, s=sol: s.sol(r)[1]
        pf = lambda r, s=sol: s.sol(r)[2]; dpf = lambda r, s=sol: s.sol(r)[3]
        srf = lambda r, s=sol, a0_=a0: s.sol(r)[0] / a0_; dsrf = lambda r, s=sol, a0_=a0: s.sol(r)[0] * s.sol(r)[1] / a0_
        lam1 = solve_n1_fem(rn1, af, Hf, pf, dpf, Fb, Fpb, Vb, Vpb, Q_UNIT)[0]
        rn_em = make_graded_grid(1e-4, rm, 32, 55)
        su_om = np.linspace(0.0, 1.0, 81); rn_om = rm * (0.2 * su_om + 0.8 * su_om**2)
        ev3e, _, _ = solve_2field_P2(rn_em, af, Hf, pf, dpf, Fb, Fpb, Fppb, Vb, Vpb, Vppb, Q_UNIT, 3, "regular_even", "kin", srf, dsrf)
        ev3o, _, _ = solve_2field_P2(rn_om, af, Hf, pf, dpf, Fb, Fpb, Fppb, Vb, Vpb, Vppb, Q_UNIT, 3, "odd", "kin", srf, dsrf)
        ev4e, _, _ = solve_2field_P2(rn_em, af, Hf, pf, dpf, Fb, Fpb, Fppb, Vb, Vpb, Vppb, Q_UNIT, 4, "regular_even", "kin", srf, dsrf)
        if expect_neg:
            assert lam1 < -1000.0 and abs(lam1 / 100.0 + 10.3919) < 2e-3
            # Also check 2312.08971 throat-offset shooting benchmark: t_E,min = 2e-3 (r_min ~ 2e-3 / (10*a0))!
            r_off = 2e-3 / (10.0 * a0)
            rn1_off = r_off + (rm - r_off) * (0.15 * su1 + 0.85 * su1**2)
            lam1_off = solve_n1_fem(rn1_off, af, Hf, pf, dpf, Fb, Fpb, Vb, Vpb, Q_UNIT)[0]
            assert abs(lam1_off / 100.0 + 10.36025) < 5e-3
            off_s = f" (t_min=2e-3: {lam1_off/100:+.5f}, 2312=-10.36025)"
        else:
            assert lam1 > 0.0
            off_s = ""
        assert ev3e[0] > 0.0 and ev3o[0] > 0.0 and ev4e[0] > 0.0
        print(f"       {lbl} (p0={p0_ref:.6f}, a0(N=100)={10*a0:.6f}): lam_n1/100={lam1/100:+.5f}{off_s} | n=3(REG-E={ev3e[0]:+.4f}, ODD={ev3o[0]:+.4f}) | n=4(REG-E={ev4e[0]:+.4f})")
    print("  >>> SECTION 2 PASSED!\n")


def verify_section_3():
    print("=" * 90)
    print("SECTION 3: CANONICAL & NON-MINIMAL PQ WORMHOLES (METRIC & PALATINI) — ACTION, STABILITY & HQ MAP")
    print("=" * 90)
    fa = 1e-6  # fa ~ 2.435e12 GeV
    z_f = lambda f_: np.zeros_like(f_) if isinstance(f_, np.ndarray) else 0.0

    # 3a. Action + full stability (n=1, n=3,4 REG-EVEN & ODD) for Canonical PQ, Metric, Palatini
    print(f"  [3a] Exact actions & complete stability spectra at fa/M_P = {fa:.1e} (fa = {fa*M_P_GeV:.3e} GeV):")
    cases = [
        ("Canonical PQ (xi=0,  lam=0)", 0.0, 0.0, 6),
        ("Canonical PQ (xi=0,  lam=1)", 0.0, 1.0, 6),
        ("Metric (xi=100,      lam=0)", 100.0, 0.0, 6),
        ("Metric HQ (xi=3000,  lam=0)", 3000.0, 0.0, 6),
        ("Metric HQ (xi=3000,  lam=1)", 3000.0, 1.0, 6),
        ("Metric HQ (xi=1e4,   lam=0)", 1e4, 0.0, 6),
        ("Palatini (xi=100,    lam=0)", 100.0, 0.0, 0),
        ("Palatini HQ (xi=1e4, lam=0)", 1e4, 0.0, 0),
        ("Palatini HQ (xi=1e4, lam=1)", 1e4, 1.0, 0),
        ("Palatini HQ (xi=2e4, lam=0)", 2e4, 0.0, 0),
    ]
    for label, xi, lam_phys, alpha in cases:
        lam_eff = lam_phys / (2.0 * np.sqrt(2.0) * np.pi**2)
        f0 = shoot_nm_f0(xi, lam_eff, fa, alpha)
        a0, sol = solve_nm_bg_in_f(xi, lam_eff, fa, alpha, f0, r_max=22.0, stop_events=False)
        rs = np.linspace(0.0, sol.t[-1], 6001)
        ys = sol.sol(rs)
        bad = np.where((ys[3, 1:] > 0) | (ys[2, 1:] < fa))[0]
        r_val = rs[bad[0]] if len(bad) > 0 else rs[-1]
        r_act = min(r_val, 8.0) if lam_phys == 0.0 else r_val
        re = np.linspace(0.0, r_act, 8001)
        av, Hv, fv, dfv = sol.sol(re)
        Gv, Fv, _, _, Vv, _, _ = nm_funcs_of_f(fv, xi, lam_eff, fa, alpha)
        S_bulk = 2.0 * np.pi**2 * np.trapezoid(Q_UNIT**2 / (Fv * av**2) - (av**4) * Vv, re)
        if lam_phys == 0.0:
            S_tail = np.pi**2 * Q_UNIT * np.log(1.0 + Q_UNIT / (fa * fa * av[-1] ** 2))
            S_ex = exact_S_V0(xi, fa, alpha, f0)
            assert abs((S_bulk + S_tail) / (2.0 * np.sqrt(2.0) * np.pi**2) - S_ex) / S_ex < 1e-3
        else:
            S_tail = 2.0 * np.pi**2 * Q_UNIT**2 / (2.0 * Fv[-1] * av[-1] ** 2)
            S_ex = np.nan
        S_n = (S_bulk + S_tail) / (2.0 * np.sqrt(2.0) * np.pi**2)

        r_st = min(r_val, 6.5)
        rs_s = np.linspace(0.0, r_st, 2001)
        as_, Hs_, fs_, dfs_ = sol.sol(rs_s)
        Gs_ = nm_funcs_of_f(fs_, xi, lam_eff, fa, alpha)[0]
        dps_ = np.sqrt(Gs_) * dfs_
        Ff   = lambda f_, x_=xi, l_=lam_eff, a_=alpha: nm_funcs_of_f(f_, x_, l_, fa, a_)[1]
        Fpf  = lambda f_, x_=xi, l_=lam_eff, a_=alpha: nm_funcs_of_f(f_, x_, l_, fa, a_)[2]
        Fppf = lambda f_, x_=xi, l_=lam_eff, a_=alpha: nm_funcs_of_f(f_, x_, l_, fa, a_)[3]
        Vf   = lambda f_, x_=xi, l_=lam_eff, a_=alpha: nm_funcs_of_f(f_, x_, l_, fa, a_)[4]
        Vpf  = lambda f_, x_=xi, l_=lam_eff, a_=alpha: nm_funcs_of_f(f_, x_, l_, fa, a_)[5]
        Vppf = lambda f_, x_=xi, l_=lam_eff, a_=alpha: nm_funcs_of_f(f_, x_, l_, fa, a_)[6]
        Qc, Up, Q2c = compute_n1_QU(rs_s, as_, Hs_, fs_, dps_, Ff, Fpf, Vf, Vpf, Q_UNIT)
        assert np.all(Qc[1:] > 0) and np.min(Up) > 0.0

        af = lambda r, s=sol: s.sol(r)[0]; Hf = lambda r, s=sol: s.sol(r)[1]; ff = lambda r, s=sol: s.sol(r)[2]
        dpf = lambda r, s=sol, x_=xi, l_=lam_eff, a_=alpha: np.sqrt(nm_funcs_of_f(s.sol(r)[2], x_, l_, fa, a_)[0]) * s.sol(r)[3]
        srf = lambda r, s=sol, a0_=a0: s.sol(r)[0] / a0_; dsrf = lambda r, s=sol, a0_=a0: s.sol(r)[0] * s.sol(r)[1] / a0_
        su1 = np.linspace(0.0, 1.0, 121); rn1 = r_st * (0.2 * su1 + 0.8 * su1**2)
        lam1 = solve_n1_fem(rn1, af, Hf, ff, dpf, Ff, Fpf, Vf, Vpf, Q_UNIT)[0]
        rn_em = make_graded_grid(1e-4, r_st, 32, 52)
        su_om = np.linspace(0.0, 1.0, 76); rn_om = r_st * (0.2 * su_om + 0.8 * su_om**2)
        ev3e, _, mke = solve_2field_P2(rn_em, af, Hf, ff, dpf, Ff, Fpf, Fppf, Vf, Vpf, Vppf, Q_UNIT, 3, "regular_even", "kin", srf, dsrf)
        ev3o, _, _ = solve_2field_P2(rn_om, af, Hf, ff, dpf, Ff, Fpf, Fppf, Vf, Vpf, Vppf, Q_UNIT, 3, "odd", "kin", srf, dsrf)
        ev4e, _, _ = solve_2field_P2(rn_em, af, Hf, ff, dpf, Ff, Fpf, Fppf, Vf, Vpf, Vppf, Q_UNIT, 4, "regular_even", "kin", srf, dsrf)
        assert lam1 > 0.0 and mke > 0.0 and ev3e[0] > 0.0 and ev3o[0] > 0.0 and ev4e[0] > 0.0
        ex_s = f"(ex={S_ex:7.3f})" if lam_phys == 0.0 else "            "
        print(f"       {label:28s}: S/n={S_n:7.3f} {ex_s}, Q2={Q2c:+5.2f}, n1={lam1:+.4f} | n3(REG-E={ev3e[0]:+.4f}, ODD={ev3o[0]:+.4f}) | n4(E={ev4e[0]:+.4f})")

    # 3b. Exact high-quality boundary xi_crit(fa) under 3 UV prefactor benchmarks
    print("\n  [3b] Exact perturbatively stable high-quality boundary xi_crit(fa) for |Delta theta_bar| < 1e-10:")
    for name, alpha in [("METRIC", 6), ("PALATINI", 0)]:
        print(f"       --- {name} (alpha={alpha}) ---")
        for fa_GeV in [1e9, 1e10, 1e11, 1e12, 1e13, 1e14, 1e15]:
            fa_v = fa_GeV / M_P_GeV
            out = []
            for pmode in ["MP", "L0", "Lam"]:
                def res_fn(xi_v):
                    f0_v = exact_f0_V0(xi_v, fa_v, alpha)
                    S_v = exact_S_V0(xi_v, fa_v, alpha, f0_v)
                    if pmode == "MP":
                        M_uv = M_P_GeV
                    elif pmode == "L0":
                        F0_v = f0_v * f0_v / (1.0 + xi_v * f0_v * f0_v)
                        M_uv = M_P_GeV * np.sqrt(2.0 * np.pi**2 * np.sqrt(6.0) * np.sqrt(F0_v))
                    else:
                        M_uv = M_P_GeV / (xi_v if alpha == 6 else np.sqrt(xi_v))
                    return S_v - np.log(2.0e10 * (M_uv**4) / CHI_QCD_GeV4)
                x_c = brentq(res_fn, 10.0, 5e4, xtol=1e-6)
                S_c = exact_S_V0(x_c, fa_v, alpha, exact_f0_V0(x_c, fa_v, alpha))
                out.append((x_c, S_c))
            print(f"       fa={fa_GeV:7.1e} GeV: xi(M_P)={out[0][0]:8.2f} (S={out[0][1]:6.2f}) | xi(L0^-1)={out[1][0]:8.2f} (S={out[1][1]:6.2f}) | xi(Lam)={out[2][0]:8.2f} (S={out[2][1]:6.2f})")
    print("  >>> SECTION 3 PASSED!\n")


def verify_section_4():
    print("=" * 90)
    print("SECTION 4: 5D WILSON-LINE AXION (beta_c = 2*sqrt(2/3)) — BIFURCATION, STABILITY & UV BOUNDS")
    print("=" * 90)
    Fc = lambda p: np.exp(BETA_C * p)
    Fpc = lambda p: BETA_C * np.exp(BETA_C * p)
    Fppc = lambda p: BETA_C * BETA_C * np.exp(BETA_C * p)

    def shoot_rad(m2n, p0, Vfun, Vpfun, r_end=12.0):
        V0 = float(Vfun(p0, m2n))
        C0 = 0.5 * Q_UNIT**2 * np.exp(-BETA_C * p0)
        if V0 > 1e12:
            return -1e6
        roots = np.roots([V0, -3.0, 0.0, C0])
        rp = [np.real(r) for r in roots if abs(np.imag(r)) < 1e-10 and np.real(r) > 0 and 2.0 - V0 * np.real(r) > 0]
        if not rp:
            return -1e6
        a0 = np.sqrt(min(rp))

        def rhs(r, y):
            a, H, p, dp = y
            if a > 1e8 or p > 50.0 or p < -5.0:
                return [0.0, 0.0, 0.0, 0.0]
            return [a * H, -2.0 * H * H + 2.0 - a * a * Vfun(p, m2n), dp,
                    -2.0 * H * dp + a * a * Vpfun(p, m2n) - 0.5 * BETA_C * Q_UNIT**2 * np.exp(-BETA_C * p) / (a**4)]

        def ev0(r, y): return y[2]
        ev0.terminal = True; ev0.direction = -1
        def ev1(r, y): return y[3] if r > 1e-4 else -1.0
        ev1.terminal = True; ev1.direction = 1
        s = solve_ivp(rhs, [0.0, r_end], [a0, 0.0, p0, 0.0], method="DOP853", rtol=1e-11, atol=1e-12, events=[ev0, ev1])
        if len(s.t_events[0]) > 0:
            return -1.0 / (1.0 + s.t_events[0][0])
        if len(s.t_events[1]) > 0:
            return +s.y_events[1][0][2]
        return s.y[2, -1]

    V_q = lambda p, m: 0.5 * m * p * p
    Vp_q = lambda p, m: m * p

    def max_sh_q(m2n):
        ps = np.linspace(1.5, 2.8, 27)
        vs = [shoot_rad(m2n, p, V_q, Vp_q) for p in ps]
        i0 = int(np.argmax(vs))
        res = minimize_scalar(lambda p: -shoot_rad(m2n, p, V_q, Vp_q),
                              bounds=(ps[max(0, i0 - 1)], ps[min(len(ps) - 1, i0 + 1)]),
                              method="bounded", options={"xatol": 1e-10})
        return -res.fun, res.x

    m2n_crit = brentq(lambda x: max_sh_q(x)[0], 2.9, 3.2, xtol=1e-8)
    _, p0_crit = max_sh_q(m2n_crit)
    print(f"  [4a] Exact quadratic-radion bifurcation threshold at beta_c = 2*sqrt(2/3):")
    print(f"       (m_r^2 N)_min = {m2n_crit:.8f},  phi_0,crit = {p0_crit:.6f}")
    assert abs(m2n_crit - 3.04512448) < 1e-5

    print("  [4b] Phase diagram, actions, throat EFT ratios, and full stability (n=1, n=3,4 REG-EVEN & ODD):")
    min_ratio_GS = np.inf
    min_a0_mr = np.inf
    for m2n in [m2n_crit + 1e-3, 4.0, 5.0, 10.0, 30.0, 100.0]:
        Vc = lambda p, m=m2n: 0.5 * m * p * p
        Vpc = lambda p, m=m2n: m * p
        Vppc = lambda p, m=m2n: m * np.ones_like(p) if isinstance(p, np.ndarray) else m
        ps = np.concatenate([np.geomspace(1e-2, 0.5, 18), np.linspace(0.5, 3.5, 61)])
        vs = [shoot_rad(m2n, p, V_q, Vp_q) for p in ps]
        roots = []
        for i in range(len(ps) - 1):
            if vs[i] * vs[i + 1] < 0 and abs(vs[i]) < 1e4 and abs(vs[i + 1]) < 1e4:
                roots.append(brentq(lambda p: shoot_rad(m2n, p, V_q, Vp_q), ps[i], ps[i + 1], xtol=1e-13))
        for k, p0 in enumerate(roots[:2]):
            if k == 1 and m2n > 4.5:
                continue  # upper branch enters Q<0 above m2N ~ 3.2
            a0, sol = solve_bg_conformal(Fc, Fpc, Vc, Vpc, Q_UNIT, p0, r_max=8.0)
            rs = np.linspace(0.0, min(sol.t[-1], 7.0), 4001); ys = sol.sol(rs)
            bad = np.where((ys[3, 1:] > 0) | (ys[2, 1:] < 0))[0]
            rm = min(rs[bad[0]] if len(bad) > 0 else rs[-1], 5.5)
            re = np.linspace(0.0, rm, 4001)
            av, Hv, pv, dpv = sol.sol(re)
            S_resc = 2.0 * np.pi**2 * (np.trapezoid(Q_UNIT**2 / (Fc(pv) * av**2) - (av**4) * Vc(pv), re) + Q_UNIT**2 / (Fc(pv[-1]) * 2.0 * av[-1] ** 2))
            rat_GS = S_resc / S_GS_RESC
            Qc, Up, Q2c = compute_n1_QU(re, av, Hv, pv, dpv, Fc, Fpc, Vc, Vpc, Q_UNIT)
            Q_pos = bool(np.all(Qc[1:] > 0))
            af = lambda r, s=sol: s.sol(r)[0]; Hf = lambda r, s=sol: s.sol(r)[1]
            pf = lambda r, s=sol: s.sol(r)[2]; dpf = lambda r, s=sol: s.sol(r)[3]
            srf = lambda r, s=sol, a0_=a0: s.sol(r)[0] / a0_; dsrf = lambda r, s=sol, a0_=a0: s.sol(r)[0] * s.sol(r)[1] / a0_
            su1 = np.linspace(0.0, 1.0, 141); rn1 = rm * (0.15 * su1 + 0.85 * su1**2)
            lam1 = solve_n1_fem(rn1, af, Hf, pf, dpf, Fc, Fpc, Vc, Vpc, Q_UNIT)[0] if Q_pos else np.nan
            rn_em = make_graded_grid(1e-4, rm, 32, 52)
            su_om = np.linspace(0.0, 1.0, 76); rn_om = rm * (0.2 * su_om + 0.8 * su_om**2)
            ev3e, _, _ = solve_2field_P2(rn_em, af, Hf, pf, dpf, Fc, Fpc, Fppc, Vc, Vpc, Vppc, Q_UNIT, 3, "regular_even", "kin", srf, dsrf)
            ev3o, _, _ = solve_2field_P2(rn_om, af, Hf, pf, dpf, Fc, Fpc, Fppc, Vc, Vpc, Vppc, Q_UNIT, 3, "odd", "kin", srf, dsrf)
            L_rat = np.exp(-np.sqrt(2.0 / 3.0) * p0)
            a0_mr = a0 * np.sqrt(m2n)
            if k == 0:
                min_ratio_GS = min(min_ratio_GS, rat_GS)
                min_a0_mr = min(min_a0_mr, a0_mr)
                assert Q_pos and lam1 > 0.0 and ev3e[0] > 0.0 and ev3o[0] > 0.0
            else:
                assert ev3e[0] > 0.0 and ev3o[0] > 0.0
                if Q_pos:
                    assert lam1 < 0.0
            br = "LOWER" if k == 0 else "UPPER"
            print(f"       m2N={m2n:7.3f} [{br}]: p0={p0:.5f}, a0*mr={a0_mr:.4f}, L(0)/L={L_rat:.4f}, S/S_GS={rat_GS:.5f}, "
                  f"n1={lam1:+.4f} | n3(REG-E={ev3e[0]:+.4f}, ODD={ev3o[0]:+.4f})")

    c_univ = min_ratio_GS * S_GS_RESC * m2n_crit
    print(f"  [4c] Universal quadratic-radion bounds:")
    print(f"       a0 * m_r >= {min_a0_mr:.4f} (automatic 4D EFT validity a0 >> L whenever m_r << L^-1)")
    print(f"       S_half >= {min_ratio_GS:.5f} * S_GS >= {c_univ:.2f} * (M_P / m_r)^2  (independent of fa and n!)")
    print(f"       Extremal BPS floor for steep GW potentials: (2/pi)*S_GS = sqrt(3/2)*n*M_P/fa = {np.sqrt(1.5):.5f}*n*M_P/fa")
    assert c_univ > 130.0 and min_a0_mr > 0.61

    # 4d. Non-quadratic potential comparison (bounded plateau vs quartic-stiffened)
    print("  [4d] Non-quadratic 5D-radion potential sensitivity:")
    for pname, Vf_p, Vpf_p, br_lo, br_hi in [
        ("Bounded plateau (a=0.3): m^2/(2 a^2)(1-e^{-a p})^2",
         lambda p, m: (0.5 * m / 0.09) * (1.0 - np.exp(-0.3 * p)) ** 2,
         lambda p, m: (m / 0.3) * (1.0 - np.exp(-0.3 * p)) * np.exp(-0.3 * p), 4.0, 8.0),
        ("Quartic-stiff: 1/2 m^2 p^2 (1 + 0.5 p^2)",
         lambda p, m: 0.5 * m * p**2 * (1.0 + 0.5 * p**2),
         lambda p, m: m * p * (1.0 + p**2), 0.1, 0.5),
    ]:
        def max_sh_p(m2n):
            ps = np.linspace(0.5, 5.5, 51)
            vs = [shoot_rad(m2n, p, Vf_p, Vpf_p) for p in ps]
            i0 = int(np.argmax(vs))
            res = minimize_scalar(lambda p: -shoot_rad(m2n, p, Vf_p, Vpf_p),
                                  bounds=(ps[max(0, i0 - 1)], ps[min(len(ps) - 1, i0 + 1)]),
                                  method="bounded", options={"xatol": 1e-8})
            return -res.fun, res.x
        mc = brentq(lambda x: max_sh_p(x)[0], br_lo, br_hi, xtol=1e-6)
        _, p0c = max_sh_p(mc)
        print(f"       {pname:52s}: (m_r^2 N)_min = {mc:.5f}, phi_0,crit = {p0c:.4f}")
    print("  >>> SECTION 4 PASSED!\n")


if __name__ == "__main__":
    t0 = time.time()
    verify_section_1()
    verify_section_2()
    verify_section_3()
    verify_section_4()
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {time.time() - t0:.1f}s!")
