#!/usr/bin/env python3
"""
Independent Verification Script for Physics Commons Problem PC-001509 (Revision Round 2):
  "Ultraviolet protection of the QCD axion's Peccei-Quinn symmetry"

Self-contained Python 3 verification using ONLY stdlib, numpy, and scipy.
Recomputes and verifies:
  - Section 1: General-(F(phi), V(phi)) quadratic perturbation identities (n=1, n>=3,
               6-variable 4D diffeomorphism invariance, and exact regular-gauge throat
               boundary-term identity without complex-contour excursions).
  - Section 2: Literature validation against pure GS (2203.01956), Hertog et al.
               (2405.02072), Marolf & Missoni (2505.21118, all 12 Appendix B Table 1
               entries at r_min=1e-3 + exact continuum r_min=0 refinement & direct ODE
               shooting), and massive axion-dilaton (2312.08971) with selected-point
               inhomogeneous n=3,4 checks.
  - Section 3: Canonical & non-minimally coupled PQ wormholes (Metric & Palatini, exact
               vacuum normalization M^2 = M_P^2 - xi f_a^2) -- selected-point fixed-topology
               linear stability checks (n=1, n=3,4 even/odd) and quantitative refinement of
               the critical-coupling bounds of 2108.13245 (Metric) and 2210.11330 (Palatini).
  - Section 4: 5D Wilson-line axion / critical radion (beta_c = 2*sqrt(2/3), 2607.08814,
               2611.12765) -- global two-branch parameterization z = V_0 a_0^2 in (0, 2],
               exact fold & upper-branch extrema (including m_r^2 N = 3.6), branch-resolved
               a_0 m_r and universal action bounds, selected-point n=1 & n=3,4 stability
               checks across both branches, and anharmonic potential scan.
"""
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar, root
from scipy.linalg import eigh

# Physical constants (CODATA / PDG / lattice QCD)
M_P_GeV = 2.43536e18              # Reduced Planck mass M_P = (8 pi G)^{-1/2} [GeV]
CHI_QCD_GeV4 = (0.0755) ** 4      # Lattice QCD topological susceptibility (75.5 MeV)^4 [GeV^4]
BETA_C = 2.0 * np.sqrt(2.0 / 3.0) # Exact critical axion-dilaton / 5D-radion coupling
Q_UNIT = np.sqrt(2.0)             # Rescaled 3-form flux (Q_0 = N = 1); S_half/n = S_resc/(2*sqrt(2)*pi^2)
S_GS_RESC = np.sqrt(3.0) * np.pi**3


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


def solve_bg_conformal(F, Fp, V, Vp, Q, phi0, r_max=9.0, rtol=1e-12, atol=1e-13, a0_override=None):
    """Integrate conformal-time wormhole EOMs from throat r=0."""
    if a0_override is not None:
        a0 = float(a0_override)
    else:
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
        return [a * H, -2.0 * H * H + 2.0 - a * a * V(p), dp,
                -2.0 * H * dp + a * a * Vp(p) - 0.5 * b * Q * Q / (Fv * a**4)]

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
    """Vectorized P1 variational FEM for homogeneous n=1 mode (exact weight w = dp_phys^2/Q_phys)."""
    N_el = len(r_nodes) - 1
    n_free = N_el
    xi_gl, wt_gl = np.polynomial.legendre.leggauss(6)
    rL = r_nodes[:-1, None]
    rR = r_nodes[1:, None]
    h = rR - rL
    rq_2d = 0.5 * (rL + rR) + 0.5 * h * xi_gl[None, :]
    wq_2d = 0.5 * h * wt_gl[None, :]
    rq_flat = rq_2d.ravel()
    aq, Hq, pq, dpq = a_fn(rq_flat), H_fn(rq_flat), p_fn(rq_flat), dp_fn(rq_flat)
    Qc, Up, _ = compute_n1_QU(rq_flat, aq, Hq, pq, dpq, F_fn, Fp_fn, V_fn, Vp_fn, Q)
    kin_c = dpq * dpq / Qc
    P_c = (aq * aq * kin_c).reshape(N_el, -1)
    W_c = ((aq**4) * kin_c).reshape(N_el, -1)
    Q_pot = ((aq**4) * Up).reshape(N_el, -1)

    K_mat = np.zeros((n_free, n_free))
    M_mat = np.zeros((n_free, n_free))
    Ns_ref = [0.5 * (1.0 - xi_gl), 0.5 * (1.0 + xi_gl)]
    dNs_ref = [-0.5 * np.ones_like(xi_gl), 0.5 * np.ones_like(xi_gl)]
    for el in range(N_el):
        hl = float(h[el, 0])
        wq = wq_2d[el]
        Pc, Wc, Qp = P_c[el], W_c[el], Q_pot[el]
        for i in range(2):
            ni = el + i
            if ni >= n_free:
                continue
            for j in range(2):
                nj = el + j
                if nj >= n_free:
                    continue
                K_mat[ni, nj] += np.sum(wq * (Pc * (dNs_ref[i] / (0.5 * hl)) * (dNs_ref[j] / (0.5 * hl))
                                              + Qp * Ns_ref[i] * Ns_ref[j]))
                M_mat[ni, nj] += np.sum(wq * Wc * Ns_ref[i] * Ns_ref[j])
    K_mat = 0.5 * (K_mat + K_mat.T)
    M_mat = 0.5 * (M_mat + M_mat.T)
    return eigh(K_mat, M_mat, eigvals_only=True)


def solve_2field_P2_reg(r_nodes, a_fn, H_fn, p_fn, dp_fn,
                        F_fn, Fp_fn, Fpp_fn, V_fn, Vp_fn, Vpp_fn,
                        Q_val, n_harm, mode="regular_even", weight_mode="kin",
                        scale_R_fn=None, dscale_R_fn=None, r_fit_lo=0.02):
    """
    Vectorized P2 quadratic variational FEM for the explicitly regularized 2-field
    inhomogeneous (n >= 3) Lagrangian L_reg = L_GI - 0.5 d/dr(y^T G_sym y),
    integrated cleanly all the way to r = r_nodes[0] (including r_nodes[0] = 0!)
    with zero 1/r^2 singularity cancellation error.
    Modes:
      - 'regular_even': Smooth even parity (C^1 at r=0; natural Neumann BC at r_nodes[0]).
      - 'odd'         : Odd parity (Dirichlet R(r_0)=Phi(r_0)=0).
    """
    N_el = len(r_nodes) - 1
    N_g = 2 * N_el + 1
    D_val = -(n_harm * n_harm - 1.0)
    xi_gl, wt_gl = np.polynomial.legendre.leggauss(8)
    N_ref = [0.5 * xi_gl * (xi_gl - 1.0), 1.0 - xi_gl * xi_gl, 0.5 * xi_gl * (xi_gl + 1.0)]
    dN_ref = [xi_gl - 0.5, -2.0 * xi_gl, xi_gl + 0.5]

    rL = r_nodes[:-1, None]
    rR = r_nodes[1:, None]
    jac_arr = 0.5 * (rR - rL)
    rq_2d = 0.5 * (rL + rR) + jac_arr * xi_gl[None, :]
    wq_2d = jac_arr * wt_gl[None, :]
    rq_flat = rq_2d.ravel()

    def get_coeffs(rq):
        rq = np.asarray(rq, dtype=float)
        aq, Hq, pq, dpq = a_fn(rq), H_fn(rq), p_fn(rq), dp_fn(rq)
        Hcs = compute_H_gi_coeffs(aq, Hq, pq, dpq, F_fn(pq), Fp_fn(pq), Fpp_fn(pq),
                                  V_fn(pq), Vp_fn(pq), Vpp_fn(pq), Q_val, D_val)
        _, cA, cB, cC, cD, cE, cF, cG, cI, cJ, cK = hamiltonian_to_lagrangian(*Hcs)
        if scale_R_fn is not None:
            sq, dsq = scale_R_fn(rq), dscale_R_fn(rq)
            return (cA * sq * sq, 2.0 * cA * sq * dsq + cB * sq * sq,
                    cA * dsq * dsq + cB * sq * dsq + cC * sq * sq,
                    cD, cE, cF, cG * sq + cI * dsq, cI * sq, cJ * sq + cK * dsq, cK * sq)
        return cA, cB, cC, cD, cE, cF, cG, cI, cJ, cK

    def eval_reg_raw(rq):
        cA, cB, cC, cD, cE, cF, cG, cI, cJ, cK = get_coeffs(rq)
        h = 1e-4 * rq
        _, cBp1, _, _, cEp1, _, _, cIp1, cJp1, _ = get_coeffs(rq + h)
        _, cBm1, _, _, cEm1, _, _, cIm1, cJm1, _ = get_coeffs(rq - h)
        _, cBp2, _, _, cEp2, _, _, cIp2, cJp2, _ = get_coeffs(rq + 2.0 * h)
        _, cBm2, _, _, cEm2, _, _, cIm2, cJm2, _ = get_coeffs(rq - 2.0 * h)
        dcB = (-cBp2 + 8.0 * cBp1 - 8.0 * cBm1 + cBm2) / (12.0 * h)
        dcE = (-cEp2 + 8.0 * cEp1 - 8.0 * cEm1 + cEm2) / (12.0 * h)
        dcIJ = (-(cIp2 + cJp2) + 8.0 * (cIp1 + cJp1) - 8.0 * (cIm1 + cJm1) + (cIm2 + cJm2)) / (12.0 * h)
        return cA, cC - 0.5 * dcB, cD, cF - 0.5 * dcE, cG - 0.5 * dcIJ, 0.5 * (cI - cJ), cK

    # Smooth even/odd Taylor fit across [0, r_fit_lo] to avoid float cancellation in (1/r^2 - 1/r^2)
    rf = np.array([r_fit_lo, 1.5 * r_fit_lo, 2.0 * r_fit_lo])
    fA, fCr, fD, fFr, fGr, fAn, fK = eval_reg_raw(rf)
    pA = np.polyfit(rf**2, fA, 2)
    pCr = np.polyfit(rf**2, fCr, 2)
    pD = np.polyfit(rf**2, fD, 2)
    pFr = np.polyfit(rf**2, fFr, 2)
    pGr = np.polyfit(rf**2, fGr, 2)
    pK = np.polyfit(rf**2, fK, 2)
    pAn = np.polyfit(rf**2, fAn / rf, 2)

    m = rq_flat >= r_fit_lo
    arrs = [np.empty_like(rq_flat) for _ in range(7)]
    if np.any(m):
        vals = eval_reg_raw(rq_flat[m])
        for idx in range(7):
            arrs[idx][m] = vals[idx]
    if np.any(~m):
        rs = rq_flat[~m]
        r2 = rs * rs
        arrs[0][~m] = np.polyval(pA, r2)
        arrs[1][~m] = np.polyval(pCr, r2)
        arrs[2][~m] = np.polyval(pD, r2)
        arrs[3][~m] = np.polyval(pFr, r2)
        arrs[4][~m] = np.polyval(pGr, r2)
        arrs[5][~m] = rs * np.polyval(pAn, r2)
        arrs[6][~m] = np.polyval(pK, r2)

    cA_2d, cCr_2d, cD_2d, cFr_2d, cGr_2d, cAnti_2d, cK_2d = [a.reshape(N_el, -1) for a in arrs]
    trK = cA_2d + cD_2d
    discK = np.sqrt(np.maximum((cA_2d - cD_2d) ** 2 + cK_2d * cK_2d, 0.0))
    min_kin = float(np.min(0.5 * (trK - discK)))

    K_full = np.zeros((2 * N_g, 2 * N_g))
    M_full = np.zeros((2 * N_g, 2 * N_g))
    for el in range(N_el):
        jac = float(jac_arr[el, 0])
        wq = wq_2d[el]
        cA, cCr, cD, cFr, cGr, cAnti, cK = (cA_2d[el], cCr_2d[el], cD_2d[el],
                                             cFr_2d[el], cGr_2d[el], cAnti_2d[el], cK_2d[el])
        dN = [d / jac for d in dN_ref]
        g_idx = [2 * el, 2 * el + 1, 2 * el + 2]
        for i in range(3):
            gi = g_idx[i]
            for j in range(3):
                gj = g_idx[j]
                K_full[gi, gj] += np.sum(wq * (cA * dN[i] * dN[j] + cCr * N_ref[i] * N_ref[j]))
                K_full[N_g + gi, N_g + gj] += np.sum(wq * (cD * dN[i] * dN[j] + cFr * N_ref[i] * N_ref[j]))
                val_uF = 0.5 * np.sum(wq * (cGr * N_ref[i] * N_ref[j]
                                            + cAnti * (dN[i] * N_ref[j] - N_ref[i] * dN[j])
                                            + cK * dN[i] * dN[j]))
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
        keep = list(range(0, N_g - 1)) + list(range(N_g, 2 * N_g - 1))
    elif mode == "odd":
        keep = list(range(1, N_g - 1)) + list(range(N_g + 1, 2 * N_g - 1))
    else:
        raise ValueError(f"Unknown mode: {mode}")

    K_full = 0.5 * (K_full + K_full.T)
    M_full = 0.5 * (M_full + M_full.T)
    ev, ec = eigh(K_full[np.ix_(keep, keep)], M_full[np.ix_(keep, keep)])
    return ev, ec, min_kin, N_g


# ==============================================================================
# NON-MINIMAL PQ HELPERS (METRIC alpha=6 AND PALATINI alpha=0)
# Exact vacuum normalization M^2 = M_P^2 - xi f_a^2 > 0 (2108.13245, 2210.11330):
#   Omega^2(f) = 1 + xi*(f^2 - f_a^2) = c0 + xi*f^2,   c0 = 1 - xi*f_a^2
# ==============================================================================
def nm_funcs_of_f(f, xi, lam_eff, fa, alpha, exact_vac=True):
    c0 = (1.0 - xi * fa * fa) if exact_vac else 1.0
    a_xi = xi * (1.0 + alpha * xi)
    f2 = f * f
    om2 = c0 + xi * f2
    A = c0 + a_xi * f2
    sqA = np.sqrt(A)
    G = A / (om2 * om2)
    F = f2 / om2
    Fp_phi = 2.0 * c0 * f / (om2 * sqA)
    Fpp_phi = 2.0 * c0 * (c0 * c0 - c0 * xi * f2 - 2.0 * xi * a_xi * f2 * f2) / (om2 * A * A)
    diff = f2 - fa * fa
    c_fa = c0 + xi * fa * fa
    V = 0.25 * lam_eff * diff * diff / (om2 * om2)
    Vp_phi = lam_eff * c_fa * f * diff / (om2 * om2 * sqA)
    g_num = f * diff
    dg_num = 3.0 * f2 - fa * fa
    dVp_df = lam_eff * c_fa * (dg_num * om2 * A - g_num * (4.0 * xi * f * A + a_xi * f * om2)) / (om2**3 * A * sqA)
    Vpp_phi = dVp_df * (om2 / sqA)
    return G, F, Fp_phi, Fpp_phi, V, Vp_phi, Vpp_phi


def exact_f0_V0(xi, fa, alpha, exact_vac=True):
    """Exact throat field f0 for V=0 via smooth 64-pt Gauss-Legendre theta-quadrature."""
    if xi == 0.0:
        return np.sqrt(fa * fa + 3.0 * np.pi**2 / 8.0)
    c0 = (1.0 - xi * fa * fa) if exact_vac else 1.0
    if c0 <= 1e-15:
        return fa
    a_xi = xi * (1.0 + alpha * xi)
    target = np.pi * np.sqrt(6.0) / 4.0
    gl_x, gl_w = np.polynomial.legendre.leggauss(64)

    def eq(f0):
        th0 = np.arcsin(min(fa / f0, 1.0))
        th = 0.5 * (np.pi / 2.0 + th0) + 0.5 * (np.pi / 2.0 - th0) * gl_x
        w = 0.5 * (np.pi / 2.0 - th0) * gl_w
        f = f0 * np.sin(th)
        f2 = f * f
        return float(np.sum(w * (f * np.sqrt((c0 + xi * f0 * f0) / c0)
                                 * np.sqrt(c0 + a_xi * f2) / (c0 + xi * f2)))) - target

    lo = max(fa * 1.00001, 1e-8)
    hi = max(5.0, fa * 2.0)
    while eq(hi) < 0:
        hi *= 2.0
    return brentq(eq, lo, hi, xtol=1e-14)


def exact_S_V0(xi, fa, alpha, f0, exact_vac=True):
    """Exact 15-digit half-wormhole action per charge S_half/n at V=0."""
    c0 = (1.0 - xi * fa * fa) if exact_vac else 1.0
    if c0 <= 1e-15:
        return np.sqrt(6.0) * np.pi / (4.0 * fa)
    Delta = xi * (1.0 + alpha * xi) * f0 * f0 / c0
    th0 = np.arcsin(min(fa / f0, 1.0))
    log_part = np.log((f0 + np.sqrt(max(f0 * f0 - fa * fa, 0.0))) / fa)
    if Delta == 0.0:
        return log_part
    gl_x, gl_w = np.polynomial.legendre.leggauss(96)
    th = 0.5 * (np.pi / 2.0 + th0) + 0.5 * (np.pi / 2.0 - th0) * gl_x
    w = 0.5 * (np.pi / 2.0 - th0) * gl_w
    s = np.sin(th)
    return log_part + float(np.sum(w * (Delta * s / (np.sqrt(1.0 + Delta * s * s) + 1.0))))


def solve_nm_bg_in_f(xi, lam_eff, fa, alpha, f0, r_max=20.0, stop_events=False, exact_vac=True):
    c0 = (1.0 - xi * fa * fa) if exact_vac else 1.0
    a_xi = xi * (1.0 + alpha * xi)
    om2_0 = c0 + xi * f0 * f0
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
    c_fa = c0 + xi * fa * fa

    def rhs(r, y):
        a, H, f, df = y
        if a > 1e12 or a < 1e-8 or f <= 1e-15 or f > 1e6:
            return [0.0, 0.0, 0.0, 0.0]
        f2 = f * f
        om2 = c0 + xi * f2
        A = c0 + a_xi * f2
        g_rat = f * (a_xi * om2 - 2.0 * xi * A) / (om2 * A)
        V = 0.25 * lam_eff * (f2 - fa * fa) ** 2 / (om2 * om2)
        Vf_G = lam_eff * c_fa * f * (f2 - fa * fa) / (om2 * A)
        ax_t = (c0 * om2 * om2 / (A * f2 * f)) * (Q_UNIT * Q_UNIT / (a**4))
        return [a * H, -2.0 * H * H + 2.0 - a * a * V, df,
                -g_rat * df * df - 2.0 * H * df + a * a * Vf_G - ax_t]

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


def shoot_nm_f0(xi, lam_eff, fa, alpha, exact_vac=True):
    if lam_eff == 0.0:
        return exact_f0_V0(xi, fa, alpha, exact_vac=exact_vac)
    f0_v0 = exact_f0_V0(xi, fa, alpha, exact_vac=exact_vac)

    def sh(f0):
        a0, s = solve_nm_bg_in_f(xi, lam_eff, fa, alpha, f0, r_max=20.0, stop_events=True, exact_vac=exact_vac)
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
    print("=" * 96)
    print("SECTION 1: EXACT GENERAL-(F(phi), V(phi)) QUADRATIC ACTION & REGULAR-GAUGE IDENTITIES")
    print("=" * 96)
    F_g   = lambda p: 1.0 + 0.5 * p**2 + 0.3 * np.exp(0.6 * p)
    Fp_g  = lambda p: p + 0.18 * np.exp(0.6 * p)
    Fpp_g = lambda p: 1.0 + 0.108 * np.exp(0.6 * p)
    V_g   = lambda p: 0.12 * (p**2 - 0.3) ** 2 + 0.05 * p**3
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
    r_arr = np.linspace(0.15, 0.85, 801)
    a, H, p, dp = af(r_arr), Hf(r_arr), pf(r_arr), dpf(r_arr)
    s_u = np.sin(np.pi * (r_arr - 0.15) / 0.70) ** 3
    Psi = 0.25 * s_u * (1.0 + 0.4 * np.cos(3.0 * r_arr))
    dPsi = np.gradient(Psi, r_arr, edge_order=2)
    Phi = -0.30 * s_u * (1.0 - 0.3 * np.sin(2.0 * r_arr))
    dPhi = np.gradient(Phi, r_arr, edge_order=2)
    Qc, Up, _ = compute_n1_QU(r_arr, a, H, p, dp, F_g, Fp_g, V_g, Vp_g, Q_g)
    R_n1 = Psi + (H / dp) * Phi
    dR_n1 = np.gradient(R_n1, r_arr, edge_order=2)
    S2_n1_formula = 0.5 * np.trapezoid(a * a * (dp * dp / Qc) * dR_n1**2 + (a**4) * Up * R_n1**2, r_arr)

    beta_g = Fp_g(p) / F_g(p)
    X_bg = 0.5 * Q_g**2 / (F_g(p) * a**4)
    A_lapse = -(6.0 * H * dPsi + 6.0 * Psi + dp * dPhi - a * a * Vp_g(p) * Phi
                + X_bg * (beta_g * Phi - 6.0 * Psi)) / (6.0 * Qc)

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

    # 1b. Inhomogeneous n=4 (D=-15): exact 4D diffeomorphism gauge invariance (spatial & radial)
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
    xi_s = 0.27 * s3; dxi_s = 0.27 * ds3
    S_sp = np.trapezoid(L_6var_E(a, H, p, dp, F, Fp, Fpp, V, Vp, Vpp, Q_g, D_t,
                                 A0, B0 + dxi_s, psi0_f, dpsi0_f, E0 + xi_s, dE0 + dxi_s,
                                 f0_f + Q_g * D_t * xi_s, df0_f + Q_g * D_t * dxi_s, dp0_f, ddp0_f), r_g)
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

    # 1c. Exact regular-gauge throat identity I_GI + 0.5 y(eps)^T G_sym(eps) y(eps) == I_6var(psi_reg)
    #     for general (F(phi), V(phi)) without complex-contour excursions.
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
            I_GI += float(np.sum(wq * (cA * dRt**2 + cB * Rt * dRt + cC * Rt**2
                                       + cD * dPt**2 + cE * Pt * dPt + cF * Pt**2
                                       + cG * Rt * Pt + cI * dRt * Pt + cJ * Rt * dPt + cK * dRt * dPt)))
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
            cAl = ((1.0 / (Fq * aq**2)) * (Q_g * Rt + Q_g**2 * (3.0 * psiq - 0.5 * (Fpq / Fq) * dphiq))
                   + aq**2 * (-dpq * ddphiq - 2.0 * D_c * psiq - 6.0 * Hq * dpsiq - 6.0 * psiq)
                   + aq**4 * Vpq * dphiq)
            cBl = (Q_g / (Fq * aq**2)) * dRt + aq**2 * (D_c * dpq * dphiq - 2.0 * D_c * dpsiq)
            det = cAA * cBB - cAB * cAB
            As = -(cBB * cAl - cAB * cBl) / det
            Bs = -(-cAB * cAl + cAA * cBl) / det
            L6 = L_6var_E(aq, Hq, pq, dpq, Fq, Fpq, Fppq, Vq, Vpq, Vppq, Q_g, D_c,
                          As, Bs, psiq, dpsiq, 0.0, 0.0, Rt, dRt, dphiq, ddphiq)
            I_6 += float(np.sum(wq * L6))
        r0 = rn_t[0]
        env0 = (1.0 - (r0 / r_end) ** 2) ** 3
        R0, P0 = (1.0 + 0.3 * r0**2) * env0, (0.3 - 0.2 * r0**2) * env0
        Hcs0 = compute_H_gi_coeffs(af(r0), Hf(r0), pf(r0), dpf(r0), F_g(pf(r0)), Fp_g(pf(r0)), Fpp_g(pf(r0)),
                                   V_g(pf(r0)), Vp_g(pf(r0)), Vpp_g(pf(r0)), Q_g, D_c)
        _, _, cB0, _, _, cE0, _, _, cI0, cJ0, _ = hamiltonian_to_lagrangian(*Hcs0)
        bdy0 = 0.5 * (cB0 * R0 * R0 + (cI0 + cJ0) * R0 * P0 + cE0 * P0 * P0)
        I_reg = I_GI + bdy0
        rel = abs(I_reg - I_6) / abs(I_6)
        diffs.append(rel)
        print(f"  [1c] Regular-gauge throat identity (eps={eps:.0e}): I_GI={I_GI:+10.3f}, bdy0={bdy0:+10.3f} -> "
              f"I_reg={I_reg:+.8f}, I_6var={I_6:+.8f}, rel={rel:.2e}")
    assert diffs[-1] < 2e-6 and diffs[0] / diffs[-1] > 80.0

    # 1d. Derivative consistency check of exact-vacuum non-minimal PQ Einstein-frame functions
    for alpha_t in [6, 0]:
        xi_t, lam_t, fa_t, f_t = 2500.0, 0.3, 1e-4, 0.03
        h_f = 1e-7
        G0, F0, Fp0, Fpp0, V0, Vp0, Vpp0 = nm_funcs_of_f(f_t, xi_t, lam_t, fa_t, alpha_t, exact_vac=True)
        Gp, Fp, Fp_p, _, Vp, Vp_p, _ = nm_funcs_of_f(f_t + h_f, xi_t, lam_t, fa_t, alpha_t, exact_vac=True)
        Gm, Fm, Fp_m, _, Vm, Vp_m, _ = nm_funcs_of_f(f_t - h_f, xi_t, lam_t, fa_t, alpha_t, exact_vac=True)
        sqG = np.sqrt(G0)
        assert abs((Fp - Fm) / (2.0 * h_f * sqG) - Fp0) / abs(Fp0) < 1e-8
        assert abs((Fp_p - Fp_m) / (2.0 * h_f * sqG) - Fpp0) / abs(Fpp0) < 1e-7
        assert abs((Vp - Vm) / (2.0 * h_f * sqG) - Vp0) / abs(Vp0) < 1e-8
        assert abs((Vp_p - Vp_m) / (2.0 * h_f * sqG) - Vpp0) / abs(Vpp0) < 1e-7
    print("  [1d] Exact-vacuum non-minimal PQ (Omega^2 = 1 + xi(f^2-fa^2)) Einstein-frame derivatives verified (<1e-7).")
    print("  >>> SECTION 1 PASSED!\n")


def verify_section_2():
    print("=" * 96)
    print("SECTION 2: LITERATURE BENCHMARKS (2203.01956, 2405.02072, 2505.21118, 2312.08971) & EXTENSIONS")
    print("=" * 96)
    # 2a. Pure Giddings-Strominger (2203.01956 odd Table 1 + even bound states per 2505.21118 Sec. 3)
    N_g = 500
    rs = np.linspace(-7.0, 7.0, 2 * N_g + 1)
    dr = rs[1] - rs[0]
    ri = rs[1:-1]
    M = len(ri)
    ref_2203_odd = {2: 7.4665, 3: 14.7127, 4: 23.8183, 5: 34.8744}
    print("  [2a] Pure Giddings-Strominger (2203.01956 odd + 2505.21118 Sec. 3 even bound states):")
    for j in [2, 3, 4, 5]:
        L = j * (j + 2)
        h = np.tanh(2.0 * ri)
        om = 1.0 - h * h
        U = -om * (4.0 * (L + 6.0) * (9.0 * om + 4.0 * (L - 3.0)) / (9.0 * om + (L - 3.0)) ** 2 - 1.0)
        Hmat = (np.diag(2.0 / dr**2 + U)
                + np.diag(-np.ones(M - 1) / dr**2, 1)
                + np.diag(-np.ones(M - 1) / dr**2, -1))
        ev, ec = eigh(Hmat, subset_by_index=[0, 1])
        lam_e = ev[0] + L + 1.0
        lam_o = ev[1] + L + 1.0
        assert abs(lam_o - ref_2203_odd[j]) < 5e-4 and lam_e > 0.0
        print(f"       j={j} (n={j+1}, L={L:2d}): REG-EVEN={lam_e:8.5f} | ODD={lam_o:8.5f} (2203.01956={ref_2203_odd[j]:.4f})")
        if j == 2:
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
                    + 3 * omi * ((3 * psi_reg[idx] + Sv[idx]) ** 2 + 2 * Av * (3 * psi_reg[idx] + Sv[idx])
                                 + (Spv[idx] + L * Bv) ** 2 / L)
                    + (L - 3) * (2 * Av - psi_reg[idx]) * psi_reg[idx]
                )
            L_orig[N_g] = (4.0 * L_orig[N_g + 1] - L_orig[N_g + 2]) / 3.0
            I_orig = float(np.trapezoid(L_orig, rs))
            rel_gs = abs(I_orig - 0.5 * lam_e) / (0.5 * lam_e)
            print(f"       j=2 EVEN direct 5-var regular-gauge action: {I_orig:.6f} vs 0.5*lam_e={0.5*lam_e:.6f} (rel={rel_gs:.2e})")
            assert rel_gs < 1e-4

    # 2b. Full 12-entry benchmark vs Marolf & Missoni (2505.21118 Appendix B Table 1, Q=0.5, c=-1)
    mm_table = {
        (0.5, 3): (0.83399,  1.85909), (0.5, 4): (1.75748,  2.08380),
        (0.5, 5): (2.53844,  2.65972), (0.5, 6): (3.12698,  3.53721),
        (1.0, 3): (0.577774, 1.11246), (1.0, 4): (1.34563,  1.29989),
        (1.0, 5): (2.11149,  1.59748), (1.0, 6): (2.7747,   2.01777),
        (1.5, 3): (0.367605, 0.849919),(1.5, 4): (0.973307, 1.04194),
        (1.5, 5): (1.66659,  1.27199), (1.5, 6): (2.34006,  1.56070),
    }
    c_abs = 1.0; Q_mm = 0.5
    a_fn = lambda r: (c_abs / 6.0) ** 0.25 * np.sqrt(np.cosh(2.0 * r))
    H_fn = lambda r: np.tanh(2.0 * r)
    z_fn = lambda p: np.zeros_like(p) if isinstance(p, np.ndarray) else 0.0
    sr_fn = lambda r: np.sqrt(np.cosh(2.0 * r))
    dsr_fn = lambda r: np.sinh(2.0 * r) / np.sqrt(np.cosh(2.0 * r))
    su_mm = np.linspace(0.0, 1.0, 101)
    rn_r0 = 8.5 * (0.2 * su_mm + 0.8 * su_mm**2)
    rn_r1e3 = 1e-3 + (8.5 - 1e-3) * (0.2 * su_mm + 0.8 * su_mm**2)
    print("  [2b] Marolf & Missoni (2505.21118 App. B Table 1, Q=0.5, c=-1): r_min=1e-3 match & exact r_min=0:")
    for bv in [0.5, 1.0, 1.5]:
        wb = np.sqrt(1.5) * bv
        Fb = lambda p, bb=bv: np.exp(bb * p)
        Fpb = lambda p, bb=bv: bb * np.exp(bb * p)
        Fppb = lambda p, bb=bv: bb * bb * np.exp(bb * p)
        pb = lambda r, bb=bv, w_=wb: (1.0 / bb) * np.log((Q_mm**2 / c_abs) * np.cos(w_ * np.arctan(np.tanh(r))) ** 2)
        dpb = lambda r, bb=bv, w_=wb: -(2.0 * w_ / bb) * np.tan(w_ * np.arctan(np.tanh(r))) / np.cosh(2.0 * r)
        for nh in [3, 4, 5, 6]:
            ev0, ec0, mk0, Ng0 = solve_2field_P2_reg(rn_r0, a_fn, H_fn, pb, dpb, Fb, Fpb, Fppb,
                                                     z_fn, z_fn, z_fn, Q_mm, nh, "regular_even", "2405", sr_fn, dsr_fn)
            ev1, ec1, _, Ng1 = solve_2field_P2_reg(rn_r1e3, a_fn, H_fn, pb, dpb, Fb, Fpb, Fppb,
                                                   z_fn, z_fn, z_fn, Q_mm, nh, "regular_even", "2405", sr_fn, dsr_fn)
            lam_mm, rat_mm = mm_table[(bv, nh)]
            rat0 = ec0[0, 0] / ec0[Ng0 - 1, 0]
            rel_1e3 = (ev1[0] - lam_mm) / lam_mm
            rel_r0 = (ev0[0] - lam_mm) / lam_mm
            assert abs(rel_1e3) < 2e-4 and ev0[0] > 0.0 and mk0 > 0.0
            print(f"       b={bv:3.1f}, n={nh}: 2505={lam_mm:.6f} (P0/Phi0={rat_mm:.5f}) | "
                  f"r_min=1e-3: {ev1[0]:.6f} (rel={rel_1e3:+.1e}) | "
                  f"exact r=0: {ev0[0]:.6f} ({rel_r0*100:+.2f}%, P0/Phi0={rat0:.5f})")

    # Independent direct ODE shooting check of 2505.21118 Eq. (B.5) at b=1, Q=0.5, n=3
    bv = 1.0; wb = np.sqrt(1.5) * bv; D3 = -8.0
    Fb1 = lambda p: np.exp(bv * p); Fpb1 = lambda p: bv * np.exp(bv * p); Fppb1 = lambda p: bv * bv * np.exp(bv * p)
    pb1 = lambda r: (1.0 / bv) * np.log((Q_mm**2 / c_abs) * np.cos(wb * np.arctan(np.tanh(r))) ** 2)
    dpb1 = lambda r: -(2.0 * wb / bv) * np.tan(wb * np.arctan(np.tanh(r))) / np.cosh(2.0 * r)

    def get_c_sc(rq):
        aq, Hq, pq, dpq = a_fn(rq), H_fn(rq), pb1(rq), dpb1(rq)
        Hcs = compute_H_gi_coeffs(aq, Hq, pq, dpq, Fb1(pq), Fpb1(pq), Fppb1(pq), 0.0, 0.0, 0.0, Q_mm, D3)
        _, cA, cB, cC, cD, cE, cF, cG, cI, cJ, cK = hamiltonian_to_lagrangian(*Hcs)
        sq, dsq = sr_fn(rq), dsr_fn(rq)
        return (cA * sq * sq, 2 * cA * sq * dsq + cB * sq * sq, cA * dsq * dsq + cB * sq * dsq + cC * sq * sq,
                cD, cE, cF, cG * sq + cI * dsq, cI * sq, cJ * sq + cK * dsq, cK * sq)

    def eval_ode_c(r):
        h = 1e-4 * r
        cA, cB, cC, cD, cE, cF, cG, cI, cJ, cK = get_c_sc(r)
        cAp1, cBp1, _, cDp1, cEp1, _, _, cIp1, cJp1, cKp1 = get_c_sc(r + h)
        cAm1, cBm1, _, cDm1, cEm1, _, _, cIm1, cJm1, cKm1 = get_c_sc(r - h)
        cAp2, cBp2, _, cDp2, cEp2, _, _, cIp2, cJp2, cKp2 = get_c_sc(r + 2 * h)
        cAm2, cBm2, _, cDm2, cEm2, _, _, cIm2, cJm2, cKm2 = get_c_sc(r - 2 * h)
        dcA = (-cAp2 + 8 * cAp1 - 8 * cAm1 + cAm2) / (12 * h)
        dcB = (-cBp2 + 8 * cBp1 - 8 * cBm1 + cBm2) / (12 * h)
        dcD = (-cDp2 + 8 * cDp1 - 8 * cDm1 + cDm2) / (12 * h)
        dcE = (-cEp2 + 8 * cEp1 - 8 * cEm1 + cEm2) / (12 * h)
        dcI = (-cIp2 + 8 * cIp1 - 8 * cIm1 + cIm2) / (12 * h)
        dcJ = (-cJp2 + 8 * cJp1 - 8 * cJm1 + cJm2) / (12 * h)
        dcK = (-cKp2 + 8 * cKp1 - 8 * cKm1 + cKm2) / (12 * h)
        return cA, dcA, cC - 0.5 * dcB, cD, dcD, cF - 0.5 * dcE, cK, dcK, cI - cJ, 0.5 * (cG - dcI), 0.5 * (cG - dcJ)

    rf_s = np.array([0.02, 0.03, 0.04])
    vals_s = np.array([eval_ode_c(x) for x in rf_s])
    is_odd_s = [False, True, False, False, True, False, False, True, True, False, False]
    polys_s = [np.polyfit(rf_s**2, vals_s[:, k] / rf_s if is_odd_s[k] else vals_s[:, k], 2) for k in range(11)]

    def ode_c(r):
        if r >= 0.02:
            return eval_ode_c(r)
        r2 = r * r
        return tuple((r * np.polyval(polys_s[k], r2) if is_odd_s[k] else np.polyval(polys_s[k], r2)) for k in range(11))

    def shoot_b5(params, r_min_s):
        lam, ratio = params
        def rhs_s(r, y):
            P, dP, Ph, dPh = y
            cA, dcA, cCr, cD, dcD, cFr, cK, dcK, cIJ, m12_0, m21_0 = ode_c(r)
            r1 = (lam - cCr) * P + dcA * dP - 0.5 * (-cIJ - dcK) * dPh - m12_0 * Ph
            r2 = (lam - cFr) * Ph + dcD * dPh - 0.5 * (cIJ - dcK) * dP - m21_0 * P
            det = cA * cD - 0.25 * cK * cK
            return [dP, (-cD * r1 + 0.5 * cK * r2) / det, dPh, (0.5 * cK * r1 - cA * r2) / det]
        s_ivp = solve_ivp(rhs_s, [r_min_s, 7.5], [ratio, 0.0, 1.0, 0.0], method="DOP853", rtol=1e-10, atol=1e-11)
        return [s_ivp.y[0, -1], s_ivp.y[2, -1]]

    s_sh0 = root(shoot_b5, [0.576, 1.113], args=(0.0,), tol=1e-9)
    s_sh1 = root(shoot_b5, [0.578, 1.112], args=(1e-3,), tol=1e-9)
    assert abs(s_sh0.x[0] - 0.575939) < 5e-6 and abs(s_sh1.x[0] - 0.577774) < 1e-5
    print(f"       Direct ODE shooting Eq.(B.5) [b=1,n=3]: r_min=0 -> {s_sh0.x[0]:.6f} (P0/Phi0={s_sh0.x[1]:.5f}) | "
          f"r_min=1e-3 -> {s_sh1.x[0]:.6f} (P0/Phi0={s_sh1.x[1]:.5f}, 2505=0.577774)")

    # 2c. Hertog et al. (2405.02072 Table 1, b=1, c=-1, Q=0.5, 1.0, 2.5) odd + exact r=0 even
    ref_2405 = {(0.5, 3): 1.98270, (0.5, 4): 3.18903, (0.5, 5): 4.06330,
                (1.0, 3): 0.736703, (1.0, 4): 1.04043, (1.0, 5): 1.19782,
                (2.5, 3): 0.130886, (2.5, 4): 0.176521, (2.5, 5): 0.198302}
    print("  [2c] Massless axion-dilaton (2405.02072 Table 1, b=1, c=-1): ODD + exact r=0 REG-EVEN:")
    rn_24 = 7.5 * (0.2 * su_mm + 0.8 * su_mm**2)
    for Q_v in [0.5, 1.0, 2.5]:
        p_fn = lambda r, Qv=Q_v: (1.0 / bv) * np.log((Qv**2 / c_abs) * np.cos(wb * np.arctan(np.tanh(r))) ** 2)
        dp_fn = lambda r: -(2.0 * wb / bv) * np.tan(wb * np.arctan(np.tanh(r))) / np.cosh(2.0 * r)
        for nh in [3, 4, 5]:
            evo, _, mko, _ = solve_2field_P2_reg(rn_24, a_fn, H_fn, p_fn, dp_fn, Fb1, Fpb1, Fppb1,
                                                 z_fn, z_fn, z_fn, Q_v, nh, "odd", "2405", sr_fn, dsr_fn)
            eve, _, _, _ = solve_2field_P2_reg(rn_24, a_fn, H_fn, p_fn, dp_fn, Fb1, Fpb1, Fppb1,
                                               z_fn, z_fn, z_fn, Q_v, nh, "regular_even", "2405", sr_fn, dsr_fn)
            assert abs(evo[0] - ref_2405[(Q_v, nh)]) / ref_2405[(Q_v, nh)] < 2e-4
            assert eve[0] > 0.0 and eve[0] < evo[0] and mko > 0.0
            print(f"       Q={Q_v:3.1f}, n={nh}: ODD={evo[0]:.6f} (2405={ref_2405[(Q_v,nh)]:.6f}) | "
                  f"exact r=0 REG-EVEN={eve[0]:.6f} ({(1-eve[0]/evo[0])*100:4.1f}% lower)")

    print("  [2d] Selected-point massless dilaton REG-EVEN scan 0 < b < beta_c (kinetic weight, exact r=0):")
    for bv_s in [1e-4, 0.5, 1.0, 1.4, 1.60, 1.63]:
        wb_s = np.sqrt(1.5) * bv_s
        Fbs = lambda p, bb=bv_s: np.exp(bb * p)
        Fpbs = lambda p, bb=bv_s: bb * np.exp(bb * p)
        Fppbs = lambda p, bb=bv_s: bb * bb * np.exp(bb * p)
        pbs = lambda r, bb=bv_s, w_=wb_s: (1.0 / bb) * np.log(np.cos(w_ * np.arctan(np.tanh(r))) ** 2)
        dpbs = lambda r, bb=bv_s, w_=wb_s: -(2.0 * w_ / bb) * np.tan(w_ * np.arctan(np.tanh(r))) / np.cosh(2.0 * r)
        ev3, _, _, _ = solve_2field_P2_reg(rn_24, a_fn, H_fn, pbs, dpbs, Fbs, Fpbs, Fppbs,
                                           z_fn, z_fn, z_fn, 1.0, 3, "regular_even", "kin", sr_fn, dsr_fn)
        assert ev3[0] > 0.0
        print(f"       b={bv_s:6.4f} (b/beta_c={bv_s/BETA_C:.4f}): REG-EVEN n=3 = ({ev3[0]:+.5f}, {ev3[1]:+.5f})")

    # 2e. Massive dilaton (2312.08971, beta=1.579, m^2 N = 2.2): n=1 + selected-point n=3,4 checks
    print("  [2e] Massive dilaton (2312.08971, beta=1.579, m^2 N = 2.2): n=1 + n=3,4 checks (exact r=0):")
    bv_m = 1.579; m2n = 2.2
    Fbm = lambda p: np.exp(bv_m * p); Fpbm = lambda p: bv_m * np.exp(bv_m * p); Fppbm = lambda p: bv_m * bv_m * np.exp(bv_m * p)
    Vbm = lambda p: 0.5 * m2n * p * p; Vpbm = lambda p: m2n * p
    Vppbm = lambda p: m2n * np.ones_like(p) if isinstance(p, np.ndarray) else m2n
    for lbl, p0_ref, expect_neg in [("STABLE  ", 2.1705146359, False), ("UNSTABLE", 3.4770669337, True)]:
        a0, sol = solve_bg_conformal(Fbm, Fpbm, Vbm, Vpbm, Q_UNIT, p0_ref, r_max=7.0)
        rs_c = np.linspace(0.0, min(sol.t[-1], 6.0), 2001); ys_c = sol.sol(rs_c)
        bad = np.where((ys_c[3, 1:] > 0) | (ys_c[2, 1:] < 0))[0]
        rm = min(rs_c[bad[0]] if len(bad) > 0 else rs_c[-1], 5.5)
        su1 = np.linspace(0.0, 1.0, 261); rn1 = rm * (0.15 * su1 + 0.85 * su1**2)
        af = lambda r, s=sol: s.sol(r)[0]; Hf = lambda r, s=sol: s.sol(r)[1]
        pf = lambda r, s=sol: s.sol(r)[2]; dpf = lambda r, s=sol: s.sol(r)[3]
        srf = lambda r, s=sol, a0_=a0: s.sol(r)[0] / a0_; dsrf = lambda r, s=sol, a0_=a0: s.sol(r)[0] * s.sol(r)[1] / a0_
        lam1 = solve_n1_fem(rn1, af, Hf, pf, dpf, Fbm, Fpbm, Vbm, Vpbm, Q_UNIT)[0]
        su_m = np.linspace(0.0, 1.0, 81); rn_m = rm * (0.2 * su_m + 0.8 * su_m**2)
        ev3e, _, _, _ = solve_2field_P2_reg(rn_m, af, Hf, pf, dpf, Fbm, Fpbm, Fppbm, Vbm, Vpbm, Vppbm, Q_UNIT, 3, "regular_even", "kin", srf, dsrf)
        ev3o, _, _, _ = solve_2field_P2_reg(rn_m, af, Hf, pf, dpf, Fbm, Fpbm, Fppbm, Vbm, Vpbm, Vppbm, Q_UNIT, 3, "odd", "kin", srf, dsrf)
        ev4e, _, _, _ = solve_2field_P2_reg(rn_m, af, Hf, pf, dpf, Fbm, Fpbm, Fppbm, Vbm, Vpbm, Vppbm, Q_UNIT, 4, "regular_even", "kin", srf, dsrf)
        if expect_neg:
            assert lam1 < -1000.0 and abs(lam1 / 100.0 + 10.3919) < 2e-3
            r_off = 2e-3 / (10.0 * a0)
            rn1_off = r_off + (rm - r_off) * (0.15 * su1 + 0.85 * su1**2)
            lam1_off = solve_n1_fem(rn1_off, af, Hf, pf, dpf, Fbm, Fpbm, Vbm, Vpbm, Q_UNIT)[0]
            assert abs(lam1_off / 100.0 + 10.36025) < 5e-3
            off_s = f" (t_min=2e-3: {lam1_off/100:+.5f}, 2312=-10.36025)"
        else:
            assert lam1 > 0.0
            off_s = ""
        assert ev3e[0] > 0.0 and ev3o[0] > 0.0 and ev4e[0] > 0.0
        print(f"       {lbl} (p0={p0_ref:.6f}, a0(N=100)={10*a0:.6f}): lam_n1/100={lam1/100:+.5f}{off_s} | "
              f"n=3(REG-E={ev3e[0]:+.4f}, ODD={ev3o[0]:+.4f}) | n=4(REG-E={ev4e[0]:+.4f})")
    print("  >>> SECTION 2 PASSED!\n")


def verify_section_3():
    print("=" * 96)
    print("SECTION 3: CANONICAL & NON-MINIMAL PQ WORMHOLES (METRIC & PALATINI) — CHECKS & REFINED BOUNDS")
    print("=" * 96)
    fa = 1e-6  # fa ~ 2.435e12 GeV

    # 3a. Actions & selected-point fixed-topology linear stability checks (exact vacuum normalization)
    print(f"  [3a] Selected-point actions & fixed-topology linear stability checks at fa/M_P = {fa:.1e} ({fa*M_P_GeV:.3e} GeV):")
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
        f0 = shoot_nm_f0(xi, lam_eff, fa, alpha, exact_vac=True)
        a0, sol = solve_nm_bg_in_f(xi, lam_eff, fa, alpha, f0, r_max=22.0, stop_events=False, exact_vac=True)
        rs = np.linspace(0.0, sol.t[-1], 6001)
        ys = sol.sol(rs)
        bad = np.where((ys[3, 1:] > 0) | (ys[2, 1:] < fa))[0]
        r_val = rs[bad[0]] if len(bad) > 0 else rs[-1]
        r_act = min(r_val, 8.0) if lam_phys == 0.0 else r_val
        re = np.linspace(0.0, r_act, 8001)
        av, Hv, fv, dfv = sol.sol(re)
        Gv, Fv, _, _, Vv, _, _ = nm_funcs_of_f(fv, xi, lam_eff, fa, alpha, exact_vac=True)
        S_bulk = 2.0 * np.pi**2 * np.trapezoid(Q_UNIT**2 / (Fv * av**2) - (av**4) * Vv, re)
        if lam_phys == 0.0:
            S_tail = np.pi**2 * Q_UNIT * np.log(1.0 + Q_UNIT / (fa * fa * av[-1] ** 2))
            S_ex = exact_S_V0(xi, fa, alpha, f0, exact_vac=True)
            assert abs((S_bulk + S_tail) / (2.0 * np.sqrt(2.0) * np.pi**2) - S_ex) / S_ex < 1e-3
        else:
            S_tail = 2.0 * np.pi**2 * Q_UNIT**2 / (2.0 * Fv[-1] * av[-1] ** 2)
            S_ex = np.nan
        S_n = (S_bulk + S_tail) / (2.0 * np.sqrt(2.0) * np.pi**2)

        r_st = min(r_val, 6.5)
        rs_s = np.linspace(0.0, r_st, 2001)
        as_, Hs_, fs_, dfs_ = sol.sol(rs_s)
        Gs_ = nm_funcs_of_f(fs_, xi, lam_eff, fa, alpha, exact_vac=True)[0]
        dps_ = np.sqrt(Gs_) * dfs_
        Ff   = lambda f_, x_=xi, l_=lam_eff, a_=alpha: nm_funcs_of_f(f_, x_, l_, fa, a_, exact_vac=True)[1]
        Fpf  = lambda f_, x_=xi, l_=lam_eff, a_=alpha: nm_funcs_of_f(f_, x_, l_, fa, a_, exact_vac=True)[2]
        Fppf = lambda f_, x_=xi, l_=lam_eff, a_=alpha: nm_funcs_of_f(f_, x_, l_, fa, a_, exact_vac=True)[3]
        Vf   = lambda f_, x_=xi, l_=lam_eff, a_=alpha: nm_funcs_of_f(f_, x_, l_, fa, a_, exact_vac=True)[4]
        Vpf  = lambda f_, x_=xi, l_=lam_eff, a_=alpha: nm_funcs_of_f(f_, x_, l_, fa, a_, exact_vac=True)[5]
        Vppf = lambda f_, x_=xi, l_=lam_eff, a_=alpha: nm_funcs_of_f(f_, x_, l_, fa, a_, exact_vac=True)[6]
        Qc, Up, Q2c = compute_n1_QU(rs_s, as_, Hs_, fs_, dps_, Ff, Fpf, Vf, Vpf, Q_UNIT)
        assert np.all(Qc[1:] > 0) and np.min(Up) > 0.0

        af = lambda r, s=sol: s.sol(r)[0]; Hf = lambda r, s=sol: s.sol(r)[1]; ff = lambda r, s=sol: s.sol(r)[2]
        dpf = lambda r, s=sol, x_=xi, l_=lam_eff, a_=alpha: np.sqrt(nm_funcs_of_f(s.sol(r)[2], x_, l_, fa, a_, exact_vac=True)[0]) * s.sol(r)[3]
        srf = lambda r, s=sol, a0_=a0: s.sol(r)[0] / a0_; dsrf = lambda r, s=sol, a0_=a0: s.sol(r)[0] * s.sol(r)[1] / a0_
        su1 = np.linspace(0.0, 1.0, 121); rn1 = r_st * (0.2 * su1 + 0.8 * su1**2)
        lam1 = solve_n1_fem(rn1, af, Hf, ff, dpf, Ff, Fpf, Vf, Vpf, Q_UNIT)[0]
        su_r = np.linspace(0.0, 1.0, 76); rn_r = r_st * (0.2 * su_r + 0.8 * su_r**2)
        ev3e, _, mke, _ = solve_2field_P2_reg(rn_r, af, Hf, ff, dpf, Ff, Fpf, Fppf, Vf, Vpf, Vppf, Q_UNIT, 3, "regular_even", "kin", srf, dsrf)
        ev3o, _, _, _ = solve_2field_P2_reg(rn_r, af, Hf, ff, dpf, Ff, Fpf, Fppf, Vf, Vpf, Vppf, Q_UNIT, 3, "odd", "kin", srf, dsrf)
        ev4e, _, _, _ = solve_2field_P2_reg(rn_r, af, Hf, ff, dpf, Ff, Fpf, Fppf, Vf, Vpf, Vppf, Q_UNIT, 4, "regular_even", "kin", srf, dsrf)
        assert lam1 > 0.0 and mke > 0.0 and ev3e[0] > 0.0 and ev3o[0] > 0.0 and ev4e[0] > 0.0
        ex_s = f"(ex={S_ex:7.3f})" if lam_phys == 0.0 else "            "
        print(f"       {label:28s}: S/n={S_n:7.3f} {ex_s}, Q2={Q2c:+5.2f}, n1={lam1:.2e} | "
              f"n3(REG-E={ev3e[0]:+.4f}, ODD={ev3o[0]:+.4f}) | n4(E={ev4e[0]:+.4f})")

    # Direct finite-lambda=0.1 benchmark matching 2108.13245 / 2210.11330 at fa=1e15 GeV
    print("  [3b] Finite-lambda=0.1 vs V=0 action check at fa = 1e15 GeV (matching 2108.13245 & 2210.11330):")
    fa15 = 1e15 / M_P_GeV
    for name, alpha, xi_b in [("Metric", 6, 2000.0), ("Palatini", 0, 10000.0)]:
        S_v0 = exact_S_V0(xi_b, fa15, alpha, exact_f0_V0(xi_b, fa15, alpha, exact_vac=True), exact_vac=True)
        lam_eff = 0.1 / (2.0 * np.sqrt(2.0) * np.pi**2)
        f0_1 = shoot_nm_f0(xi_b, lam_eff, fa15, alpha, exact_vac=True)
        _, s1 = solve_nm_bg_in_f(xi_b, lam_eff, fa15, alpha, f0_1, r_max=22.0, stop_events=False, exact_vac=True)
        rs = np.linspace(0.0, s1.t[-1], 6001); ys = s1.sol(rs)
        bad = np.where((ys[3, 1:] > 0) | (ys[2, 1:] < fa15))[0]
        r_v = rs[bad[0]] if len(bad) > 0 else rs[-1]
        re = np.linspace(0.0, r_v, 8001)
        av, Hv, fv, _ = s1.sol(re)
        _, Fv, _, _, Vv, _, _ = nm_funcs_of_f(fv, xi_b, lam_eff, fa15, alpha, exact_vac=True)
        S_l01 = (2.0 * np.pi**2 * np.trapezoid(Q_UNIT**2 / (Fv * av**2) - (av**4) * Vv, re)
                 + 2.0 * np.pi**2 * Q_UNIT**2 / (2.0 * Fv[-1] * av[-1] ** 2)) / (2.0 * np.sqrt(2.0) * np.pi**2)
        rel_l = abs(S_l01 - S_v0) / S_v0
        assert rel_l < 1e-3
        print(f"       {name:8s} (xi={xi_b:5.0f}, fa=1e15 GeV): S(V=0)={S_v0:.4f}, S(lam=0.1)={S_l01:.4f} (rel_diff={rel_l:.2e})")

    # 3c. Quantitative refinement of critical-coupling bounds xi_crit(fa) vs 2108.13245 & 2210.11330
    print("\n  [3c] Refined critical-coupling boundary xi_crit(fa) (exact vacuum Omega^2=1+xi(f^2-fa^2)/M_P^2):")
    print("       Compares S=190 benchmark (2108.13245 / 2210.11330) vs |Delta theta_bar|<1e-10 for M_UV = M_P, L0^-1, Lam_eff:")
    S_crit_MP = np.log(2.0e10 * (M_P_GeV**4) / CHI_QCD_GeV4)
    fa_max_190 = (np.sqrt(6.0) * np.pi / (4.0 * 190.0)) * M_P_GeV
    fa_max_MP  = (np.sqrt(6.0) * np.pi / (4.0 * S_crit_MP)) * M_P_GeV
    print(f"       Induced-gravity ceiling (xi = M_P^2/fa^2): fa_max(S=190) = {fa_max_190:.3e} GeV | fa_max(M_P, S={S_crit_MP:.2f}) = {fa_max_MP:.3e} GeV")
    for name, alpha in [("METRIC", 6), ("PALATINI", 0)]:
        print(f"       --- {name} (alpha={alpha}) ---")
        for fa_GeV in [1e9, 1e10, 1e11, 1e12, 1e13, 1e14, 1e15, 1e16]:
            fa_v = fa_GeV / M_P_GeV
            xi_hi = min(5e4, 0.9999 / (fa_v * fa_v))
            out = []
            for pmode in ["S190", "MP", "L0", "Lam"]:
                def res_fn(xi_v):
                    f0_v = exact_f0_V0(xi_v, fa_v, alpha, exact_vac=True)
                    S_v = exact_S_V0(xi_v, fa_v, alpha, f0_v, exact_vac=True)
                    if pmode == "S190":
                        return S_v - 190.0
                    elif pmode == "MP":
                        M_uv = M_P_GeV
                    elif pmode == "L0":
                        c0_v = 1.0 - xi_v * fa_v * fa_v
                        F0_v = f0_v * f0_v / (c0_v + xi_v * f0_v * f0_v)
                        M_uv = M_P_GeV * np.sqrt(2.0 * np.pi**2 * np.sqrt(6.0) * np.sqrt(F0_v))
                    else:
                        M_uv = M_P_GeV / (xi_v if alpha == 6 else np.sqrt(xi_v))
                    return S_v - np.log(2.0e10 * (M_uv**4) / CHI_QCD_GeV4)
                x_c = brentq(res_fn, 10.0, xi_hi, xtol=1e-6)
                S_c = exact_S_V0(x_c, fa_v, alpha, exact_f0_V0(x_c, fa_v, alpha, exact_vac=True), exact_vac=True)
                out.append((x_c, S_c))
            x_ap = brentq(lambda xv: exact_S_V0(xv, fa_v, alpha, exact_f0_V0(xv, fa_v, alpha, exact_vac=False), exact_vac=False) - S_crit_MP, 10.0, 5e4, xtol=1e-6)
            d_vac_pct = (out[1][0] - x_ap) / x_ap * 100.0
            print(f"       fa={fa_GeV:7.1e}: S=190:{out[0][0]:8.2f} | M_P:{out[1][0]:8.2f} (S={out[1][1]:6.2f}, dvac={d_vac_pct:+.3f}%) | "
                  f"L0^-1:{out[2][0]:8.2f} (S={out[2][1]:6.2f}) | Lam:{out[3][0]:8.2f} (S={out[3][1]:6.2f})")
    print("  >>> SECTION 3 PASSED!\n")


def verify_section_4():
    print("=" * 96)
    print("SECTION 4: 5D WILSON-LINE AXION (beta_c = 2*sqrt(2/3)) — TWO-BRANCH PHASE DIAGRAM & BOUNDS")
    print("=" * 96)
    Fc = lambda p: np.exp(BETA_C * p)
    Fpc = lambda p: BETA_C * np.exp(BETA_C * p)
    Fppc = lambda p: BETA_C * BETA_C * np.exp(BETA_C * p)

    # Exact global single-throat parameterization z = V_0 a_0^2 = 2 - H'(0) in (0, 2]:
    #   m_r^2 N = 2 z sqrt(3 - z) exp(beta_c phi_0 / 2) / phi_0^2
    #   a_0 m_r = sqrt(2 z) / phi_0
    def shoot_rad_z(z, p0, r_end=13.0, rtol=1e-10, atol=1e-11):
        m2n = 2.0 * z * np.sqrt(3.0 - z) * np.exp(0.5 * BETA_C * p0) / (p0 * p0)
        a0 = np.sqrt(2.0 * z / (m2n * p0 * p0))
        if 2.0 * z / p0 - BETA_C * (3.0 - z) >= 0.0:
            return +1e3

        def rhs(r, y):
            a, H, p, dp = y
            if a > 1e6 or a < 1e-6 or p > 50.0 or p < -5.0:
                return [0.0, 0.0, 0.0, 0.0]
            return [a * H, -2.0 * H * H + 2.0 - 0.5 * m2n * a * a * p * p, dp,
                    -2.0 * H * dp + m2n * a * a * p - 0.5 * BETA_C * Q_UNIT**2 * np.exp(-BETA_C * p) / (a**4)]

        def ev0(r, y): return y[2]
        ev0.terminal = True; ev0.direction = -1
        def ev1(r, y): return y[3] if r > 1e-4 else -1.0
        ev1.terminal = True; ev1.direction = 1
        def ev_a(r, y): return y[0] - 1e4
        ev_a.terminal = True
        s = solve_ivp(rhs, [0.0, r_end], [a0, 0.0, p0, 0.0], method="DOP853",
                      rtol=rtol, atol=atol, events=[ev0, ev1, ev_a])
        if len(s.t_events[0]) > 0:
            return float(s.y_events[0][0][3] / (s.y_events[0][0][0] * np.sqrt(m2n)))
        if len(s.t_events[1]) > 0:
            return float(s.y_events[1][0][2])
        return float(s.y[2, -1])

    def solve_p0_at_z(z, p_guess, high_acc=False, dp_init=None):
        r_end = 18.0 if z > 1.75 else 13.0
        rtol, atol = (1e-12, 1e-13) if high_acc else (1e-10, 1e-11)
        xtol = 1e-13 if high_acc else 1e-10
        p_min = 2.0 * z / (BETA_C * (3.0 - z)) + 1e-7
        dp = dp_init if dp_init is not None else max(0.015, 0.03 * p_guess)
        lo, hi = max(p_min, p_guess - dp), p_guess + dp
        flo = shoot_rad_z(z, lo, r_end, rtol, atol)
        fhi = shoot_rad_z(z, hi, r_end, rtol, atol)
        for _ in range(10):
            if flo * fhi < 0:
                break
            dp *= 2.0
            lo, hi = max(p_min, p_guess - dp), p_guess + dp
            flo = shoot_rad_z(z, lo, r_end, rtol, atol)
            fhi = shoot_rad_z(z, hi, r_end, rtol, atol)
        p0 = brentq(lambda p: shoot_rad_z(z, p, r_end, rtol, atol), lo, hi, xtol=xtol)
        m2n = 2.0 * z * np.sqrt(3.0 - z) * np.exp(0.5 * BETA_C * p0) / (p0 * p0)
        a0_mr = np.sqrt(2.0 * z) / p0
        return m2n, a0_mr, p0

    # Global single-throat continuation across z in [0.10, 2.00] (maps BOTH branches in one sweep!)
    from scipy.interpolate import CubicSpline
    z_grid_lo = np.array([0.815, 0.78, 0.74, 0.68, 0.60, 0.50, 0.35, 0.22, 0.14, 0.08])
    z_grid_hi = np.array([0.815, 0.85, 0.90, 0.95, 1.00, 1.04, 1.10, 1.20, 1.35, 1.55, 1.75, 1.90, 1.96, 2.00])
    z_pts, p_pts, m_pts, a_pts = [], [], [], []
    p_cur = 2.075
    for zv in z_grid_lo:
        mv, av, pv = solve_p0_at_z(float(zv), p_cur)
        z_pts.append(float(zv)); p_pts.append(pv); m_pts.append(mv); a_pts.append(av); p_cur = pv
    # Verify strict lower-branch monotonicity as z decreases (m_r^2 N increases)
    assert all(a_pts[i + 1] > a_pts[i] for i in range(len(a_pts) - 1))
    assert all(m_pts[i + 1] > m_pts[i] for i in range(len(m_pts) - 1))
    p_cur = p_pts[0]
    for zv in z_grid_hi[1:]:
        mv, av, pv = solve_p0_at_z(float(zv), p_cur)
        z_pts.append(float(zv)); p_pts.append(pv); m_pts.append(mv); a_pts.append(av); p_cur = pv
    order = np.argsort(z_pts)
    z_arr = np.array(z_pts)[order]; p_arr = np.array(p_pts)[order]
    m_arr = np.array(m_pts)[order]; a_arr = np.array(a_pts)[order]
    sp_p = CubicSpline(z_arr, p_arr)
    sp_m = CubicSpline(z_arr, m_arr)
    sp_a = CubicSpline(z_arr, a_arr)

    def exact_at_z(z, high_acc=False):
        return solve_p0_at_z(float(z), float(sp_p(z)), high_acc=high_acc, dp_init=0.005)

    # 4a. Refine all exact critical points on tight spline-guided brackets
    z0_f = float(minimize_scalar(lambda z: float(sp_m(z)), bounds=(0.80, 0.83), method="bounded").x)
    z_fold = float(minimize_scalar(lambda z: exact_at_z(z)[0], bounds=(z0_f - 0.004, z0_f + 0.004),
                                   method="bounded", options={"xatol": 2e-6}).x)
    m2n_crit, a0mr_fold, p0_crit = exact_at_z(z_fold, high_acc=True)

    z0_a = float(minimize_scalar(lambda z: float(sp_a(z)), bounds=(0.98, 1.05), method="bounded").x)
    z_amin = float(minimize_scalar(lambda z: exact_at_z(z)[1], bounds=(z0_a - 0.004, z0_a + 0.004),
                                   method="bounded", options={"xatol": 2e-6}).x)
    m2n_amin, a0mr_amin, p0_amin = exact_at_z(z_amin, high_acc=True)

    def root_z(target_fn, sp_fn, zlo, zhi):
        z0 = brentq(sp_fn, zlo, zhi)
        return brentq(target_fn, max(zlo, z0 - 0.005), min(zhi, z0 + 0.005), xtol=1e-7)

    z_36_lo = root_z(lambda z: exact_at_z(z)[0] - 3.6, lambda z: float(sp_m(z)) - 3.6, 0.72, 0.78)
    _, a36_lo, p36_lo = exact_at_z(z_36_lo, high_acc=True)
    z_36_hi = root_z(lambda z: exact_at_z(z)[0] - 3.6, lambda z: float(sp_m(z)) - 3.6, 1.00, 1.06)
    _, a36_hi, p36_hi = exact_at_z(z_36_hi, high_acc=True)

    z_q0 = root_z(lambda z: exact_at_z(z)[2] - np.sqrt(6.0), lambda z: float(sp_p(z)) - np.sqrt(6.0), 0.88, 0.94)
    m2n_q0, a0mr_q0, p0_q0 = exact_at_z(z_q0, high_acc=True)

    z0_p = float(minimize_scalar(lambda z: -float(sp_p(z)), bounds=(1.48, 1.62), method="bounded").x)
    z_pmax = float(minimize_scalar(lambda z: -exact_at_z(z)[2], bounds=(z0_p - 0.006, z0_p + 0.006),
                                   method="bounded", options={"xatol": 2e-6}).x)
    m2n_pmax, a0mr_pmax, p0_pmax = exact_at_z(z_pmax, high_acc=True)

    z0_m = float(minimize_scalar(lambda z: -float(sp_m(z)), bounds=(1.88, 1.96), method="bounded").x)
    z_mmax = float(minimize_scalar(lambda z: -exact_at_z(z)[0], bounds=(z0_m - 0.006, z0_m + 0.006),
                                   method="bounded", options={"xatol": 2e-6}).x)
    m2n_mmax, a0mr_mmax, p0_mmax = exact_at_z(z_mmax, high_acc=True)

    m2n_z2, a0mr_z2, p0_z2 = exact_at_z(2.0, high_acc=True)

    print("  [4a] Exact single-throat critical points at beta_c = 2*sqrt(2/3) (z = V_0 a_0^2 = 2 - H'(0) in (0, 2]):")
    print(f"       Saddle-node fold (exact)   : z={z_fold:.6f}, (m_r^2 N)_min={m2n_crit:.8f}, phi_0={p0_crit:.6f}, a0*m_r={a0mr_fold:.6f}")
    print(f"       Q_2 = 0 exact crossover    : z={z_q0:.6f},  m_r^2 N={m2n_q0:.6f}, phi_0={p0_q0:.6f} (=sqrt(6)), a0*m_r={a0mr_q0:.6f}")
    print(f"       Global min a0*m_r [UPPER]  : z={z_amin:.6f},  m_r^2 N={m2n_amin:.6f}, phi_0={p0_amin:.6f}, a0*m_r={a0mr_amin:.6f}")
    print(f"       m_r^2 N = 3.600 [LOWER/UP] : LOWER a0*m_r={a36_lo:.6f} (phi_0={p36_lo:.6f}) | UPPER a0*m_r={a36_hi:.6f} (phi_0={p36_hi:.6f})")
    print(f"       Upper-branch max phi_0     : z={z_pmax:.6f},  m_r^2 N={m2n_pmax:.6f}, phi_0={p0_pmax:.6f}, a0*m_r={a0mr_pmax:.6f}")
    print(f"       Upper-branch max m_r^2 N   : z={z_mmax:.6f},  m_r^2 N={m2n_mmax:.6f}, phi_0={p0_mmax:.6f}, a0*m_r={a0mr_mmax:.6f}")
    print(f"       Single-throat limit z=2.0  : z=2.000000,  m_r^2 N={m2n_z2:.6f}, phi_0={p0_z2:.6f}, a0*m_r={a0mr_z2:.6f} (H'(0)=0)")
    assert abs(m2n_crit - 3.04512448) < 1e-5
    assert abs(a0mr_fold - 0.615078) < 1e-4
    assert abs(a0mr_amin - 0.537241) < 1e-4
    assert abs(a36_hi - 0.537576) < 1e-4
    assert abs(m2n_mmax - 5.005415) < 1e-4
    assert float(np.min(a_arr)) >= a0mr_amin - 1e-5

    # 4b. Detailed phase diagram, actions, throat EFT ratios, and selected-point stability checks (exact r=0)
    print("  [4b] Two-branch phase diagram, actions, throat EFT ratios, and selected-point stability checks (exact r=0):")
    z_3046_lo = root_z(lambda z: exact_at_z(z)[0] - (m2n_crit + 1e-3), lambda z: float(sp_m(z)) - (m2n_crit + 1e-3), 0.79, z_fold)
    z_3046_hi = root_z(lambda z: exact_at_z(z)[0] - (m2n_crit + 1e-3), lambda z: float(sp_m(z)) - (m2n_crit + 1e-3), z_fold, 0.84)
    z_4_lo = root_z(lambda z: exact_at_z(z)[0] - 4.0, lambda z: float(sp_m(z)) - 4.0, 0.70, 0.76)
    z_4_hi = root_z(lambda z: exact_at_z(z)[0] - 4.0, lambda z: float(sp_m(z)) - 4.0, 1.15, 1.22)
    z_5_lo = root_z(lambda z: exact_at_z(z)[0] - 5.0, lambda z: float(sp_m(z)) - 5.0, 0.65, 0.72)
    z_10_lo = root_z(lambda z: exact_at_z(z)[0] - 10.0, lambda z: float(sp_m(z)) - 10.0, 0.52, 0.58)
    z_30_lo = root_z(lambda z: exact_at_z(z)[0] - 30.0, lambda z: float(sp_m(z)) - 30.0, 0.30, 0.36)
    z_100_lo = root_z(lambda z: exact_at_z(z)[0] - 100.0, lambda z: float(sp_m(z)) - 100.0, 0.12, 0.18)

    table_pts = [
        ("FOLD ", z_fold,    True),
        ("LOWER", z_3046_lo, True),
        ("UPPER", z_3046_hi, True),
        ("UPPER", z_amin,    True),
        ("LOWER", z_36_lo,   True),
        ("UPPER", z_36_hi,   True),
        ("LOWER", z_4_lo,    True),
        ("UPPER", z_4_hi,    True),
        ("UPPER", z_pmax,    True),
        ("LOWER", z_5_lo,    True),
        ("UPPER", z_mmax,    True),
        ("UPPER", 2.0,       False),
        ("LOWER", z_10_lo,   True),
        ("LOWER", z_30_lo,   True),
        ("LOWER", z_100_lo,  True),
    ]

    min_ratio_GS_all = np.inf
    S_ratio_fold = np.nan
    for br, zv, do_stab in table_pts:
        m2n, a0_mr, p0 = exact_at_z(zv, high_acc=True)
        a0 = a0_mr / np.sqrt(m2n)
        Vc = lambda p, m=m2n: 0.5 * m * p * p
        Vpc = lambda p, m=m2n: m * p
        Vppc = lambda p, m=m2n: m * np.ones_like(p) if isinstance(p, np.ndarray) else m
        _, sol = solve_bg_conformal(Fc, Fpc, Vc, Vpc, Q_UNIT, p0, r_max=10.0, a0_override=a0)
        rs = np.linspace(0.0, min(sol.t[-1], 9.0), 4001); ys = sol.sol(rs)
        bad = np.where((ys[3, 1:] > 0) | (ys[2, 1:] < 0))[0]
        rm = min(rs[bad[0]] if len(bad) > 0 else rs[-1], 6.5)
        re = np.linspace(0.0, rm, 4001)
        av, Hv, pv, dpv = sol.sol(re)
        S_resc = 2.0 * np.pi**2 * (np.trapezoid(Q_UNIT**2 / (Fc(pv) * av**2) - (av**4) * Vc(pv), re)
                                   + Q_UNIT**2 / (Fc(pv[-1]) * 2.0 * av[-1] ** 2))
        rat_GS = S_resc / S_GS_RESC
        min_ratio_GS_all = min(min_ratio_GS_all, rat_GS)
        if br == "FOLD ":
            S_ratio_fold = rat_GS
        L_rat = np.exp(-np.sqrt(2.0 / 3.0) * p0)
        Qc, Up, Q2c = compute_n1_QU(re, av, Hv, pv, dpv, Fc, Fpc, Vc, Vpc, Q_UNIT)
        Q_pos = bool(np.all(Qc[1:] > 0))
        if do_stab:
            af = lambda r, s=sol: s.sol(r)[0]; Hf = lambda r, s=sol: s.sol(r)[1]
            pf = lambda r, s=sol: s.sol(r)[2]; dpf = lambda r, s=sol: s.sol(r)[3]
            srf = lambda r, s=sol, a0_=a0: s.sol(r)[0] / a0_; dsrf = lambda r, s=sol, a0_=a0: s.sol(r)[0] * s.sol(r)[1] / a0_
            rm_s = min(rm, 5.5)
            su1 = np.linspace(0.0, 1.0, 141); rn1 = rm_s * (0.15 * su1 + 0.85 * su1**2)
            lam1 = solve_n1_fem(rn1, af, Hf, pf, dpf, Fc, Fpc, Vc, Vpc, Q_UNIT)[0] if Q_pos else np.nan
            su_r = np.linspace(0.0, 1.0, 76); rn_r = rm_s * (0.2 * su_r + 0.8 * su_r**2)
            ev3e, _, _, _ = solve_2field_P2_reg(rn_r, af, Hf, pf, dpf, Fc, Fpc, Fppc, Vc, Vpc, Vppc, Q_UNIT, 3, "regular_even", "kin", srf, dsrf)
            ev3o, _, _, _ = solve_2field_P2_reg(rn_r, af, Hf, pf, dpf, Fc, Fpc, Fppc, Vc, Vpc, Vppc, Q_UNIT, 3, "odd", "kin", srf, dsrf)
            ev4e, _, _, _ = solve_2field_P2_reg(rn_r, af, Hf, pf, dpf, Fc, Fpc, Fppc, Vc, Vpc, Vppc, Q_UNIT, 4, "regular_even", "kin", srf, dsrf)
            if br == "LOWER":
                assert Q_pos and lam1 > 0.0 and ev3e[0] > 0.0 and ev3o[0] > 0.0 and ev4e[0] > 0.0
            elif br == "FOLD ":
                assert Q_pos and abs(lam1) < 5e-3 and ev3e[0] > 0.0 and ev3o[0] > 0.0 and ev4e[0] > 0.0
            else:
                assert ev3e[0] > 0.0 and ev3o[0] > 0.0 and ev4e[0] > 0.0
                if Q_pos:
                    assert lam1 < 0.0
            n1_str = f"{lam1:+9.4f}" if Q_pos else "    (Q<0)"
            st_str = f"n1={n1_str} | n3(REG-E={ev3e[0]:+.4f}, ODD={ev3o[0]:+.4f}) | n4(E={ev4e[0]:+.4f})"
        else:
            st_str = "n1=    (Q<0) | H'(0)=0 quartic-throat single-throat boundary"
        print(f"       m2N={m2n:7.3f} [{br}] (z={zv:5.3f}): p0={p0:.5f}, a0*mr={a0_mr:.4f}, L(0)/L={L_rat:.4f}, "
              f"S/S_GS={rat_GS:.5f}, {st_str}")

    c_univ = S_ratio_fold * S_GS_RESC * m2n_crit
    mr_max_203 = np.sqrt(c_univ / np.log(2.0e10 * (M_P_GeV**4) / CHI_QCD_GeV4))
    assert abs(min_ratio_GS_all - S_ratio_fold) < 1e-6
    assert abs(c_univ - 131.45) < 0.05
    print("  [4c] Branch-resolved quadratic-radion bounds (beta_c = 2*sqrt(2/3), single-throat family z in (0, 2]):")
    print(f"       LOWER branch (stable, lower action, m_r^2 N >= {m2n_crit:.6f}): a0 * m_r >= {a0mr_fold:.4f} (exact minimum at fold)")
    print(f"       UPPER branch (unstable, higher action, {m2n_crit:.4f} < m_r^2 N <= {m2n_mmax:.4f}): "
          f"a0 * m_r >= {a0mr_amin:.4f} (min at m_r^2 N = {m2n_amin:.4f}; {a36_hi:.4f} at m_r^2 N = 3.6)")
    print(f"       ALL single-throat solutions (both branches): a0 * m_r >= {a0mr_amin:.4f} "
          f"(4D EFT throat validity a0 >> L > L_phys(0) holds whenever m_r L << 0.54; upper branch has larger phi_0 <= {p0_pmax:.3f} M_P)")
    print(f"       Universal action bound (BOTH branches, minimized at exact fold): "
          f"S_half >= {S_ratio_fold:.5f} * S_GS >= {c_univ:.2f} * (M_P / m_r)^2  (>= 203.40 for m_r <= {mr_max_203:.4f} M_P)")
    print(f"       Extremal BPS floor for steep potentials: (2/pi)*S_GS = sqrt(3/2)*n*M_P/fa = {np.sqrt(1.5):.5f}*n*M_P/fa")

    # 4d. Non-quadratic potential comparison
    def shoot_rad_gen(m2n, p0, Vfun, Vpfun, r_end=12.0):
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
        return float(s.y[2, -1])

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
            ps = np.linspace(0.5, 5.5, 21)
            vs = [shoot_rad_gen(m2n, p, Vf_p, Vpf_p) for p in ps]
            i0 = int(np.argmax(vs))
            res = minimize_scalar(lambda p: -shoot_rad_gen(m2n, p, Vf_p, Vpf_p),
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
