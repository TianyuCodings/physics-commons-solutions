#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-000455 (Revision Round 2):
Ultrasound-scale intrinsic phonon Hall viscosity does not account for the
low-temperature half-quantized regime in alpha-RuCl3: closed-form 3D
Berry-curvature result and constraints.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network access).
Verifies all analytical theorems, exact rank-4 tensor classification of all
five S_6 (B || c) Hall viscosity invariants (plus linear-in-B S_6 / D_3d counts),
direct 3D Brillouin-zone integrals (exact C^infty partition of unity across a
full C14 scan and all tabulated temperatures, plus Lefrancois O2/O3/T1 20 K
comparisons), planar-field (B || a) 2D & 3D tables across T = 2.0-10.0 K
(Full ED vs Shragai scales), BEM bulk+edge separation, and 2D P1 FEM Knudsen
boundary-scattering audits. Exits with code 0 iff all assertions pass.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import time
import numpy as np
from scipy.linalg import eig
from scipy.integrate import quad
from scipy.optimize import brentq, minimize
from scipy.special import spence
from scipy.ndimage import distance_transform_edt
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

# =============================================================================
# PHYSICAL CONSTANTS & ALPHA-RuCl3 MEASURED PARAMETERS
# =============================================================================
kB = 1.380649e-23            # J/K
hbar = 1.054571817e-34       # J*s
h_planck = 2.0 * np.pi * hbar
d_layer = 5.72e-10           # m (interlayer spacing, Kasahara 2018 / Bruin 2022)
a_lat = 5.98e-10             # m (in-plane lattice constant)
rho = 3888.7                 # kg/m^3 (2 RuCl3 f.u. per cell, M = 207.43 g/mol)

kappa_Q_2D = np.pi**2 * kB**2 / (3.0 * h_planck)      # 9.464312e-13 W/K^2
kappa_HQ_2D = 0.5 * kappa_Q_2D                         # 4.732156e-13 W/K^2
kappa_HQ_3D_over_T = kappa_HQ_2D / d_layer             # 0.827300e-3 W/(K^2 m)

# Measured alpha-RuCl3 elastic moduli (Lebert et al. PRB 2022; Hauspurg et al. PRB 2024)
C11_RU = rho * 4200.0**2     # 68.597 GPa (LA_ab = 4.1-4.9 km/s)
C66_RU = rho * 2450.0**2     # 23.342 GPa (TA_ab = 2.4-2.6 km/s)
C33_RU = rho * 2600.0**2     # 26.288 GPa (LA_c = 2.3-2.9 km/s)
C44_RU = rho * 1350.0**2     #  7.087 GPa (TA_c = 1.35 km/s)
C13_RU = 10.0e9              # 10.000 GPa
C12_RU = C11_RU - 2.0 * C66_RU
v44_RU = np.sqrt(C44_RU / rho)
qz_max_RU = np.pi / d_layer
qp_max_RU = np.sqrt(8.0 * np.pi / (np.sqrt(3.0) * a_lat**2))
th_corner_RU = np.arctan2(qp_max_RU, qz_max_RU)

# Shragai et al. (Nature 652, 1166, 2026) official supporting data (Pa*s):
# Source: CHiLL-Ramshaw/manuscripts-supporting_data (2026_RuCl3_Viscosity)
SHRAGAI_PEAK_55DEG_2K = 1.247e-5  # fig4d-rucl3-eta-Bfield-55deg.dat (theta=55 deg, B~9.16 T)

# Lefrancois et al. (PRX 12, 021025, 2022) exact vector-extracted T = 20 K, H || c = 15 T
# values (Fig. 1b & Fig. 2b; O2 also measured at H_perp = 7 T in Fig. 3b: 1.253 mW/(K m)),
# proportional 12/15 = 0.80 scalings, and O2 linear 7 T -> 15 T interpolation, in mW/(K m):
LEFRANCOIS_O2_15T_20K = 2.043     # kxy/T = 0.1022 mW/(K^2 m) at 15 T (exact Fig. 1b & 2b)
LEFRANCOIS_O2_7T_20K = 1.253      # kxy/T = 0.0626 mW/(K^2 m) at 7 T (exact Fig. 3b, H_par=0)
LEFRANCOIS_O2_12T_LIN_20K = 0.8 * LEFRANCOIS_O2_15T_20K  # 1.635 (proportional 12/15 scaling)
LEFRANCOIS_O2_12T_INT_20K = LEFRANCOIS_O2_7T_20K + (12.0 - 7.0) / (15.0 - 7.0) * (LEFRANCOIS_O2_15T_20K - LEFRANCOIS_O2_7T_20K)  # 1.747 (7T-15T linear interp)
LEFRANCOIS_O3_15T_20K = 1.027     # smallest-kxy ORNL crystal at 15 T (Fig. 1b: 0.0513)
LEFRANCOIS_O3_12T_LIN_20K = 0.8 * LEFRANCOIS_O3_15T_20K  # 0.821 (proportional 12/15 scaling)
LEFRANCOIS_T1_15T_20K = 7.134     # cleanest UofT crystal T1 at 15 T (Fig. 1b: 0.3567)
LEFRANCOIS_T1_12T_LIN_20K = 0.8 * LEFRANCOIS_T1_15T_20K  # 5.707 (proportional 12/15 scaling)

S3 = np.block([[np.zeros((3, 3)), 1j * np.eye(3)],
               [-1j * np.eye(3), np.zeros((3, 3))]])


def c2_fast(x):
    """Exact bosonic thermal Hall weight c_2(x) = int_x^inf t^2 e^t/(e^t-1)^2 dt."""
    x = np.asarray(x, dtype=float)
    emx = np.exp(-x)
    return np.where(
        x > 50.0,
        (x * x + 2.0 * x + 2.0) * emx,
        x * x * emx / np.maximum(1.0 - emx, 1e-300)
        - 2.0 * x * np.log1p(-emx)
        + 2.0 * spence(1.0 - emx),
    )


def M_iso_batch(q, vT, vL):
    q = np.asarray(q, dtype=float)
    q2 = np.sum(q * q, axis=-1)
    return (rho * vT**2 * q2)[..., None, None] * np.eye(3) + rho * (vL**2 - vT**2) * np.einsum("...i,...j->...ij", q, q)


def M_trig_batch(q, C14=0.0, C13=C13_RU):
    """3D trigonal R-3 (S_6, principal frame C15=0) acoustic dynamical matrix M(q)."""
    q = np.asarray(q, dtype=float)
    qx, qy, qz = q[..., 0], q[..., 1], q[..., 2]
    M = np.empty(q.shape[:-1] + (3, 3), dtype=float)
    M[..., 0, 0] = C11_RU * qx * qx + C66_RU * qy * qy + C44_RU * qz * qz + 2.0 * C14 * qy * qz
    M[..., 1, 1] = C66_RU * qx * qx + C11_RU * qy * qy + C44_RU * qz * qz - 2.0 * C14 * qy * qz
    M[..., 2, 2] = C44_RU * (qx * qx + qy * qy) + C33_RU * qz * qz
    m01 = (C12_RU + C66_RU) * qx * qy + 2.0 * C14 * qx * qz
    m02 = (C13 + C44_RU) * qx * qz + 2.0 * C14 * qx * qy
    m12 = (C13 + C44_RU) * qy * qz + C14 * (qx * qx - qy * qy)
    M[..., 0, 1] = M[..., 1, 0] = m01
    M[..., 0, 2] = M[..., 2, 0] = m02
    M[..., 1, 2] = M[..., 2, 1] = m12
    return M


def A_S6_batch(q, eta_E2E2=0.0, eta_E1E1=0.0, eta_A1A2=0.0, eta_E1E2a=0.0, eta_E1E2b=0.0):
    """All five symmetry-allowed S_6 (C_3i, B || c) antisymmetric viscosity matrices A(q)."""
    q = np.asarray(q, dtype=float)
    qx, qy, qz = q[..., 0], q[..., 1], q[..., 2]
    A = np.zeros(q.shape[:-1] + (3, 3), dtype=float)
    a01 = 0.5 * eta_E2E2 * (qz * qz) + 0.5 * eta_E1E1 * (qx * qx + qy * qy)
    a02 = (0.5 * eta_E2E2 * (qy * qz) + 0.5 * eta_A1A2 * (qx * qz)
           + 0.5 * eta_E1E2a * (2.0 * qx * qy) + 0.5 * eta_E1E2b * (qx * qx - qy * qy))
    a12 = (0.5 * eta_E2E2 * (-qx * qz) + 0.5 * eta_A1A2 * (qy * qz)
           + 0.5 * eta_E1E2a * (qx * qx - qy * qy) + 0.5 * eta_E1E2b * (-2.0 * qx * qy))
    A[..., 0, 1] = a01; A[..., 1, 0] = -a01
    A[..., 0, 2] = a02; A[..., 2, 0] = -a02
    A[..., 1, 2] = a12; A[..., 2, 1] = -a12
    return A


def build_H_batch(q, M_fn, A_fn):
    M = M_fn(q)
    A = A_fn(q)
    H = np.zeros(q.shape[:-1] + (6, 6), dtype=complex)
    iA = -(1j / rho) * A
    H[..., :3, :3] = iA
    H[..., 3:, 3:] = iA
    H[..., :3, 3:] = (1j / rho) * np.eye(3)
    ATA = np.einsum("...ji,...jk->...ik", A, A)
    H[..., 3:, :3] = -1j * (M + (1.0 / rho) * ATA)
    return H


def berry_kubo_3d_batch(q_arr, M_fn, A_fn, Gammas=(0.0,), rho_val=rho):
    """
    Vectorized exact gauge-invariant symplectic Kubo Berry curvature Omega^z.
    Exploits exact analytical block Cholesky factorization of S * H_eff = L L^T
    with L = [[L_M, A/sqrt(rho)], [0, I/sqrt(rho)]] to reduce the 6x6 symplectic
    eigenproblem to the Hermitian matrix L^T S L (solved via np.linalg.eigh) and
    evaluates the Hermitian velocity matrix elements via 3x3 block multiplications.
    For Gam > 0, weights each interband (n, m) pair by the exact Kubo-Bastin
    Lorentzian damping factor (w_n - w_m)^2 / ((w_n - w_m)^2 + 4*Gam^2).
    """
    q_arr = np.atleast_2d(np.asarray(q_arr, dtype=float))
    N = q_arr.shape[0]
    M = M_fn(q_arr)
    A = A_fn(q_arr)
    inv_r = 1.0 / rho_val
    inv_sr = np.sqrt(inv_r)

    LM = np.linalg.cholesky(M)  # (N, 3, 3) lower triangular, LM @ LM^T = M
    H_herm = np.zeros((N, 6, 6), dtype=complex)
    iLM = (1j * inv_sr) * LM
    H_herm[:, :3, 3:] = iLM.transpose(0, 2, 1)
    H_herm[:, 3:, :3] = -iLM
    H_herm[:, 3:, 3:] = (-2j * inv_r) * A
    w, U = np.linalg.eigh(H_herm)

    U_top = U[:, :3, :]
    U_bot = U[:, 3:, :]
    LU_top = np.matmul(LM, U_top) + np.matmul(A, U_bot) * inv_sr
    LU_bot = U_bot * inv_sr

    eps = 1e-6 * np.linalg.norm(q_arr, axis=-1)
    inv_2e = 0.5 / eps
    dx = np.zeros_like(q_arr); dx[:, 0] = eps
    dy = np.zeros_like(q_arr); dy[:, 1] = eps

    dAx = (A_fn(q_arr + dx) - A_fn(q_arr - dx)) * (inv_2e * inv_r)[:, None, None]
    dMx = (M_fn(q_arr + dx) - M_fn(q_arr - dx)) * inv_2e[:, None, None]
    dKx = dMx - (np.matmul(dAx, A) + np.matmul(A, dAx))

    dAy = (A_fn(q_arr + dy) - A_fn(q_arr - dy)) * (inv_2e * inv_r)[:, None, None]
    dMy = (M_fn(q_arr + dy) - M_fn(q_arr - dy)) * inv_2e[:, None, None]
    dKy = dMy - (np.matmul(dAy, A) + np.matmul(A, dAy))

    Lt_p = LU_top[:, :, 3:].conj().transpose(0, 2, 1)
    Lb_p = LU_bot[:, :, 3:].conj().transpose(0, 2, 1)

    Qx = (np.matmul(np.matmul(Lt_p, dAx), LU_bot)
          - np.matmul(np.matmul(Lb_p, dAx), LU_top)
          + np.matmul(np.matmul(Lb_p, dKx), LU_bot))
    Qy = (np.matmul(np.matmul(Lt_p, dAy), LU_bot)
          - np.matmul(np.matmul(Lb_p, dAy), LU_top)
          + np.matmul(np.matmul(Lb_p, dKy), LU_bot))

    w_pos = w[:, 3:]
    sgns_all = np.array([-1.0, -1.0, -1.0, 1.0, 1.0, 1.0])
    pref = (1.0 / w_pos)[:, :, None] * (sgns_all / np.abs(w))[:, None, :]
    im_prod = np.imag(Qx * Qy.conj()) * pref

    dw = w_pos[:, :, None] - w[:, None, :]
    scale = np.maximum(w_pos[:, :, None], 1.0)
    mask = np.abs(dw) > 1e-12 * scale
    for k in range(3):
        mask[:, k, 3 + k] = False
    dw2 = dw * dw

    out = {}
    for Gam in Gammas:
        denom = np.where(mask, dw2 + 4.0 * Gam * Gam, 1.0)
        inv_d = np.where(mask, 1.0 / denom, 0.0)
        out[Gam] = -2.0 * np.sum(im_prod * inv_d, axis=-1)
    return w_pos, out


def berry_kubo_3d(q, M_fn, A_fn, rho_val=rho):
    wp, od = berry_kubo_3d_batch(np.asarray(q, dtype=float)[None, :], M_fn, A_fn, Gammas=(0.0,), rho_val=rho_val)
    return wp[0], od[0.0][0]


def berry_wilson_3d(q, M_fn, A_fn, dq_rel=1e-4):
    """Independent gauge-invariant Wilson-loop plaquette Berry curvature Omega^z."""
    def solve_at(qv):
        H = build_H_batch(qv, M_fn, A_fn)
        w, V = eig(H)
        order = np.argsort(w.real)
        V = V[:, order]
        Rs = np.empty((6, 6), dtype=complex)
        Ls = np.empty((6, 6), dtype=complex)
        for i in range(6):
            r = V[:, i]
            norm = np.real(np.vdot(r, S3 @ r))
            sgn = 1.0 if norm > 0.0 else -1.0
            r = r / np.sqrt(abs(norm))
            Rs[i] = r
            Ls[i] = sgn * (S3 @ r).conj()
        return Rs, Ls

    dq = dq_rel * np.linalg.norm(q)
    R00, L00 = solve_at(q + np.array([-0.5 * dq, -0.5 * dq, 0.0]))
    R10, L10 = solve_at(q + np.array([+0.5 * dq, -0.5 * dq, 0.0]))
    R11, L11 = solve_at(q + np.array([+0.5 * dq, +0.5 * dq, 0.0]))
    R01, L01 = solve_at(q + np.array([-0.5 * dq, +0.5 * dq, 0.0]))
    Omz = np.zeros(3)
    for idx_pos in range(3):
        n = 3 + idx_pos
        P = (np.dot(L00[n], R10[n]) * np.dot(L10[n], R11[n])
             * np.dot(L11[n], R01[n]) * np.dot(L01[n], R00[n]))
        Omz[idx_pos] = -np.angle(P) / (dq * dq)
    return Omz


# =============================================================================
# TEST 1: RIBBON BULK-BOUNDARY SIGN CALIBRATION & KUBO vs WILSON CHECK
# =============================================================================
def test_1_sign_calibration():
    print("=" * 78)
    print("TEST 1: RIBBON BULK-BOUNDARY SIGN CALIBRATION & KUBO vs WILSON CHECK")
    print("=" * 78)

    assert abs(kappa_Q_2D - 9.464312e-13) / 9.464312e-13 < 1e-6
    assert abs(kappa_HQ_3D_over_T * 1e3 - 0.827300) < 1e-5
    print(f"  kappa_0^2D / T = {kappa_Q_2D:.6e} W/K^2")
    print(f"  kappa_HQ^3D/ T = {kappa_HQ_3D_over_T * 1e3:.6f} mW/(K^2 m) (d = 5.72 A)")

    for xt in [0.05, 1.0, 5.0, 15.0]:
        vq, _ = quad(lambda t: t * t * np.exp(-t) / (1.0 - np.exp(-t)) ** 2, xt, np.inf, epsrel=1e-13)
        assert abs(float(c2_fast(xt)) - vq) / vq < 1e-12

    # 2D honeycomb lattice with positive Lorentz force g = +0.25
    d1 = np.array([0.0, 1.0 / np.sqrt(3.0)])
    d2 = np.array([-0.5, -0.5 / np.sqrt(3.0)])
    d3 = np.array([0.5, -0.5 / np.sqrt(3.0)])
    deltas = [d1, d2, d3]
    kL, kT, g_hc = 1.0, 0.25, 0.25

    def K_bond(dv):
        n = dv / np.linalg.norm(dv)
        return kL * np.outer(n, n) + kT * (np.eye(2) - np.outer(n, n))

    S4 = np.block([[np.zeros((4, 4)), 1j * np.eye(4)], [-1j * np.eye(4), np.zeros((4, 4))]])
    b1 = np.array([2.0 * np.pi, -2.0 * np.pi / np.sqrt(3.0)])
    b2 = np.array([0.0, 4.0 * np.pi / np.sqrt(3.0)])
    A1 = np.array([[0.0, -g_hc], [g_hc, 0.0]])
    A_mat = np.block([[A1, np.zeros((2, 2))], [np.zeros((2, 2)), A1]])
    K_AA = sum(K_bond(d) for d in deltas)

    N_bz = 24
    Rs_g = np.zeros((N_bz, N_bz, 4, 8), dtype=complex)
    Ls_g = np.zeros((N_bz, N_bz, 4, 8), dtype=complex)
    ws_g = np.zeros((N_bz, N_bz, 4))
    for i in range(N_bz):
        for j in range(N_bz):
            kv = ((i + 0.13) / N_bz) * b1 + ((j + 0.27) / N_bz) * b2
            K_AB = -sum(K_bond(d) * np.exp(1j * np.dot(kv, d)) for d in deltas)
            K = np.block([[K_AA, K_AB], [K_AB.conj().T, K_AA]])
            H = 1j * np.block([[-A_mat, np.eye(4)], [-(K + A_mat.T @ A_mat), -A_mat]])
            w, V = eig(H)
            idx = np.where(w.real > 1e-9)[0]
            idx = idx[np.argsort(w[idx].real)]
            ws_g[i, j] = w[idx].real
            for b_idx, ii in enumerate(idx):
                r = V[:, ii]
                r = r / np.sqrt(np.real(np.vdot(r, S4 @ r)))
                Rs_g[i, j, b_idx] = r
                Ls_g[i, j, b_idx] = (S4 @ r).conj()

    def na_chern(sl):
        tot = 0.0
        for i in range(N_bz):
            for j in range(N_bz):
                ip, jp = (i + 1) % N_bz, (j + 1) % N_bz
                M1 = Ls_g[i, j, sl] @ Rs_g[ip, j, sl].T
                M2 = Ls_g[ip, j, sl] @ Rs_g[ip, jp, sl].T
                M3 = Ls_g[ip, jp, sl] @ Rs_g[i, jp, sl].T
                M4 = Ls_g[i, jp, sl] @ Rs_g[i, j, sl].T
                tot += -np.angle(np.linalg.det(M1 @ M2 @ M3 @ M4))
        return tot / (2.0 * np.pi)

    C_low = na_chern(slice(0, 2))
    C_high = na_chern(slice(2, 4))
    assert abs(C_low - (-1.0)) < 1e-6 and abs(C_high - (+1.0)) < 1e-6

    Ny = 16
    w_gap_lo, w_gap_hi = np.max(ws_g[:, :, 1]), np.min(ws_g[:, :, 2])
    K1, K2, K3 = K_bond(d1), K_bond(d2), K_bond(d3)

    def top_edge_freq(kx):
        dim = 4 * Ny
        K = np.zeros((dim, dim), dtype=complex)
        for iy in range(Ny):
            sA, sB = slice(4 * iy, 4 * iy + 2), slice(4 * iy + 2, 4 * iy + 4)
            K[sA, sA] += K1; K[sB, sB] += K1; K[sA, sB] -= K1; K[sB, sA] -= K1
            if iy > 0:
                sBm = slice(4 * (iy - 1) + 2, 4 * (iy - 1) + 4)
                p2, p3 = np.exp(1j * kx * d2[0]), np.exp(1j * kx * d3[0])
                K[sA, sA] += K2 + K3; K[sBm, sBm] += K2 + K3
                K[sA, sBm] -= K2 * p2 + K3 * p3
                K[sBm, sA] -= K2 * p2.conj() + K3 * p3.conj()
        Ar = np.zeros((dim, dim))
        for s in range(2 * Ny):
            Ar[2 * s, 2 * s + 1] = -g_hc
            Ar[2 * s + 1, 2 * s] = +g_hc
        H = 1j * np.block([[-Ar, np.eye(dim)], [-(K + Ar.T @ Ar), -Ar]])
        w, V = eig(H)
        m = w.real > 1e-6
        w, V = w[m].real, V[:, m]
        for wi, vi in zip(w, V.T):
            if w_gap_lo + 0.04 < wi < w_gap_hi - 0.04:
                u = vi[:dim]
                wts = np.array([np.sum(np.abs(u[4 * iy:4 * iy + 4]) ** 2) for iy in range(Ny)])
                if np.sum(np.arange(Ny) * wts) / np.sum(wts) > Ny - 3:
                    return wi
        raise RuntimeError("Top edge mode not found")

    v_top = (top_edge_freq(2.0) - top_edge_freq(1.5)) / 0.5
    assert v_top < -0.05
    print(f"  Honeycomb g=+0.25: C_low = {C_low:+.6f}, C_high = {C_high:+.6f}")
    print(f"  Ribbon top-edge velocity dw/dkx = {v_top:+.4f} < 0 (CCW => kappa_xy > 0, confirms QZS '-' sign)")

    q_chk = np.array([0.4e9, 0.3e9, 0.85e9])
    _, om_k = berry_kubo_3d(q_chk, lambda q: M_trig_batch(q, 3.0e9), lambda q: A_S6_batch(q, eta_E2E2=3.0e-5))
    om_w = berry_wilson_3d(q_chk, lambda q: M_trig_batch(q, 3.0e9), lambda q: A_S6_batch(q, eta_E2E2=3.0e-5))
    rel_kw = np.max(np.abs(om_k - om_w) / np.abs(om_w))
    assert rel_kw < 1e-6
    print(f"  3D Kubo vs Wilson-loop max rel diff = {rel_kw:.2e}  [PASS]\n")


# =============================================================================
# TEST 2: EXACT 3D ISOTROPIC THEOREM & ALL FIVE S_6 (B || c) INVARIANTS
# =============================================================================
def test_2_isotropic_and_s6_symmetry():
    print("=" * 78)
    print("TEST 2: MAGNETIZATION CANCELLATION, 3D ISOTROPIC THEOREM & S_6 (B||c) TENSORS")
    print("=" * 78)

    # 2a. Single-u_z divergence cancellation & Shragai c-axis Faraday EOM match
    for qv in [np.array([1.2e9, -0.7e9, 0.5e9]), np.array([3.1e9, 2.4e9, 0.0])]:
        assert A_S6_batch(qv, eta_E2E2=3.0e-5)[2, 2] == 0.0
    qz_f, eta_f = 1.0e9, 3.0e-5
    w_f, _ = berry_kubo_3d(np.array([0.0, 0.0, qz_f]), lambda q: M_trig_batch(q, 0.0),
                           lambda q: A_S6_batch(q, eta_E2E2=eta_f))
    dw_shragai = eta_f * qz_f**2 / rho
    err_far = abs((w_f[1] - w_f[0]) - dw_shragai) / dw_shragai
    assert err_far < 1e-10
    print(f"  Verified (A_q^{{E2E2}})_zz == 0 & Shragai c-axis Faraday dw = eta*qz^2/rho (err={err_far:.1e})")

    # 2b. Exact 3D isotropic theorem (E2E2, E1E1) with helicity-monopole splitting
    T = 10.0
    eta_lin = 1.0e-6

    def kxy_iso_gl(vT, vL, A_fn, nq=20, nth=28):
        xs, wxs = np.polynomial.legendre.leggauss(nq)
        x_nodes, x_wts = 11.0 * (xs + 1.0), 11.0 * wxs
        ts, wts = np.polynomial.legendre.leggauss(nth)
        th1 = 0.5 * (np.pi / 4.0 - 2e-4) * (ts + 1.0) + 1e-4
        th2 = 0.5 * (np.pi / 4.0 - 2e-4) * (ts + 1.0) + (np.pi / 4.0 + 1e-4)
        tw = 0.5 * (np.pi / 4.0 - 2e-4) * wts
        ths = np.concatenate([th1, th2]); tws = np.concatenate([tw, tw])
        q_scale = kB * T / (hbar * vT)
        Q, TH = np.meshgrid(x_nodes * q_scale, ths, indexing="ij")
        q_pts = np.stack([Q * np.sin(TH), np.zeros_like(Q), Q * np.cos(TH)], axis=-1).reshape(-1, 3)
        wp, od = berry_kubo_3d_batch(q_pts, lambda q: M_iso_batch(q, vT, vL), A_fn)
        vals = np.sum(c2_fast(hbar * wp / (kB * T)) * od[0.0], axis=-1).reshape(nq, len(ths))
        tot = float(np.sum((x_wts * (x_nodes * q_scale)**2 * q_scale)[:, None] * (tws * np.sin(ths))[None, :] * vals))
        return -(kB**2 * T / (2.0 * np.pi**2 * hbar)) * tot

    for vT, vL in [(1350.0, 4200.0), (1500.0, 3500.0), (2000.0, 3000.0)]:
        r = vT / vL
        C_deb = (2.0 * np.pi**2 / 15.0) * kB * (kB * T / hbar)**3 * (2.0 / vT**3 + 1.0 / vL**3)
        k_shr = (eta_lin / rho) * C_deb
        R_E2_an = (1.0 / 15.0) * (1.0 + 7.0 * r**2 - 6.0 * r**3 - 2.0 * r**5) / ((1.0 - r**2) * (2.0 + r**3))
        R_E2_TL = (2.0 / 15.0) * ((1.0 + 3.0 * r**2) - r**3 * (3.0 + r**2)) / ((1.0 - r**2) * (2.0 + r**3))
        R_E1_an = 2.0 * R_E2_an
        R_E2_num = kxy_iso_gl(vT, vL, lambda q: A_S6_batch(q, eta_E2E2=eta_lin)) / k_shr
        R_E1_num = kxy_iso_gl(vT, vL, lambda q: A_S6_batch(q, eta_E1E1=eta_lin)) / k_shr
        err2 = abs(R_E2_num - R_E2_an) / R_E2_an
        err1 = abs(R_E1_num - R_E1_an) / R_E1_an
        assert err2 < 5e-3 and err1 < 5e-4
        mono_frac = (R_E2_TL - R_E2_an) / R_E2_TL * 100.0
        print(f"  vT={vT:4.0f}, vL={vL:4.0f} (r={r:.4f}): "
              f"E2E2 num={R_E2_num:.6f} an={R_E2_an:.6f} (err={err2:.1e}, monopole -{mono_frac:.1f}%) | "
              f"E1E1 num={R_E1_num:.6f} an={R_E1_an:.6f}")

    # Universal bounds over nu >= 0 (0 < r <= 1/sqrt(2)) and K > 0 (r < sqrt(3)/2)
    rs_pos_nu = np.linspace(1e-6, 1.0 / np.sqrt(2.0), 1000)
    Rs_pos_nu = (1.0 / 15.0) * (1.0 + rs_pos_nu + 8.0 * rs_pos_nu**2 + 2.0 * rs_pos_nu**3 + 2.0 * rs_pos_nu**4) / (
        (1.0 + rs_pos_nu) * (2.0 + rs_pos_nu**3))
    Rs_orig = (1.0 / 15.0) * (1.0 + 7.0 * rs_pos_nu**2 - 6.0 * rs_pos_nu**3 - 2.0 * rs_pos_nu**5) / (
        (1.0 - rs_pos_nu**2) * (2.0 + rs_pos_nu**3))
    assert np.max(np.abs(Rs_pos_nu - Rs_orig)) < 1e-14 and np.all(np.diff(Rs_pos_nu) > 0.0)
    r_max_stab = np.sqrt(3.0) / 2.0
    R_max_stab = (1.0 / 15.0) * (1.0 + r_max_stab + 8.0 * r_max_stab**2 + 2.0 * r_max_stab**3 + 2.0 * r_max_stab**4) / (
        (1.0 + r_max_stab) * (2.0 + r_max_stab**3))
    R_nu0_exact = (158.0 - 74.0 * np.sqrt(2.0)) / 465.0
    assert abs(Rs_pos_nu[0] - 1.0 / 30.0) < 1e-6 and abs(Rs_pos_nu[-1] - R_nu0_exact) < 1e-12
    print(f"  Universal isotropic bound (nu >= 0): R_iso in [{Rs_pos_nu[0]:.6f}, {Rs_pos_nu[-1]:.6f}] "
          f"(8.72x-30.00x below Shragai); K>0 max = {R_max_stab:.6f}")

    # 2c. Complete group-theory classification of ALL 5 S_6 (C_3i) invariants for B || c
    # (and exact linear-in-(Bx,By) counts in S_6 and D_3d)
    voigt_pairs = [(0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1)]
    def voigt_tensor(I, J):
        T4 = np.zeros((3, 3, 3, 3))
        i, j = voigt_pairs[I]; k, l = voigt_pairs[J]
        for a, b in set([(i, j), (j, i)]):
            for c, d in set([(k, l), (l, k)]):
                T4[a, b, c, d] = 1.0; T4[c, d, a, b] = -1.0
        return T4
    basis = [voigt_tensor(I, J) for I in range(6) for J in range(I + 1, 6)]
    ang3 = 2.0 * np.pi / 3.0
    C3z = np.array([[np.cos(ang3), -np.sin(ang3), 0.0], [np.sin(ang3), np.cos(ang3), 0.0], [0.0, 0.0, 1.0]])
    C2x = np.diag([1.0, -1.0, -1.0])
    Inv = -np.eye(3)

    def count_inv(ops):
        rows = []
        for R, tro in ops:
            A_c = np.zeros((81, len(basis)))
            for idx, T4 in enumerate(basis):
                T2 = np.einsum("ai,bj,ck,dl,ijkl->abcd", R, R, R, R, T4)
                A_c[:, idx] = ((-T2 if tro else T2) - T4).ravel()
            rows.append(A_c)
        _, sv, _ = np.linalg.svd(np.vstack(rows))
        return int(np.sum(sv < 1e-10)) + max(0, len(basis) - len(sv))

    n_S6 = count_inv([(C3z, False), (Inv, False)])
    n_D3d = count_inv([(C3z, False), (Inv, False), (C2x, True)])
    assert n_S6 == 5 and n_D3d == 3

    # Also verify exact linear-in-(Bx, By) invariant counts for S_6 (10; total 15) and D_3d (5; total 8)
    def count_inplane_linB(rot_list):
        blocks = []
        for R in rot_list:
            Mc = np.zeros((81 * 2, len(basis) * 2))
            for a, T4 in enumerate(basis):
                T4_r = np.einsum("ai,bj,ck,dl,ijkl->abcd", R, R, R, R, T4)
                for m in range(2):
                    diff = np.zeros((81, 2))
                    for mp in range(2):
                        diff[:, mp] = T4_r.ravel() * R[mp, m] - (T4.ravel() if mp == m else 0.0)
                    Mc[:, 2 * a + m] = diff.ravel()
            blocks.append(Mc)
        _, sv_b, _ = np.linalg.svd(np.vstack(blocks))
        return int(np.sum(sv_b < 1e-10)) + max(0, len(basis) * 2 - len(sv_b))

    n_inplane_S6 = count_inplane_linB([C3z])
    n_inplane_D3d = count_inplane_linB([C3z, C2x])
    assert n_inplane_S6 == 10 and n_inplane_D3d == 5
    print(f"  Exact rank-4 antisymmetric viscosity invariants for B||c: S_6 (R-3) = {n_S6}, D_3d (-3m') = {n_D3d}")
    print(f"  Linear-in-(Bx,By) invariants: S_6 = {n_inplane_S6} (total linear-in-B = {n_S6 + n_inplane_S6}), "
          f"D_3d = {n_inplane_D3d} (total = {n_D3d + n_inplane_D3d})")

    # Verify explicit 4-index basis tensors span the 5D S_6 space and reproduce A_S6_batch identically
    def build_T4(entries):
        T4 = np.zeros((3, 3, 3, 3))
        for i, j, k, l, val in entries:
            for a, b in set([(i, j), (j, i)]):
                for c, d in set([(k, l), (l, k)]):
                    T4[a, b, c, d] += val; T4[c, d, a, b] -= val
        return T4

    explicit_T4 = [
        ("E2E2",  build_T4([(0, 2, 1, 2, 1.0)]),                                          dict(eta_E2E2=1.0)),
        ("E1E1",  build_T4([(0, 0, 0, 1, 1.0), (1, 1, 0, 1, -1.0)]),                      dict(eta_E1E1=1.0)),
        ("A1A2",  build_T4([(0, 0, 2, 2, 1.0), (1, 1, 2, 2, 1.0)]),                       dict(eta_A1A2=1.0)),
        ("E1E2a", build_T4([(0, 0, 1, 2, 1.0), (1, 1, 1, 2, -1.0), (0, 2, 0, 1, -1.0)]),  dict(eta_E1E2a=1.0)),
        ("E1E2b", build_T4([(0, 0, 0, 2, 1.0), (1, 1, 0, 2, -1.0), (1, 2, 0, 1, 1.0)]),   dict(eta_E1E2b=1.0)),
    ]
    q_t = np.array([0.37, -0.53, 0.71])
    T4_cols = []
    for cname, T4, kw in explicit_T4:
        T4_rot = np.einsum("ai,bj,ck,dl,ijkl->abcd", C3z, C3z, C3z, C3z, T4)
        assert np.max(np.abs(T4_rot - T4)) < 1e-14
        A_chk = 0.5 * np.einsum("ijkl,j,l->ik", T4, q_t, q_t)
        assert np.max(np.abs(A_chk - A_S6_batch(q_t, **kw))) < 1e-15
        T4_cols.append(T4.ravel())
    assert np.linalg.matrix_rank(np.column_stack(T4_cols)) == 5
    print("  Verified explicit 4-index Voigt tensors for all 5 S_6 invariants (C_3z < 1e-14, rank = 5, A_S6 exact < 1e-15)")

    # Verify exact symmetry selection rules pointwise in hexagonal (C14=0) and trigonal (C14=5 GPa)!
    q1 = np.array([0.41e9, 0.63e9, 0.72e9])
    q1_mx = np.array([-0.41e9, 0.63e9, 0.72e9])
    q1_c2z = np.array([-0.41e9, -0.63e9, 0.72e9])
    # (i) In trigonal C14=5 GPa (principal frame C15=0), M_x forces exact oddness of A1A2 and E1E2a => kappa_xy == 0!
    for cname, kw in [("A1A2", dict(eta_A1A2=3e-5)), ("E1E2a", dict(eta_E1E2a=3e-5))]:
        _, o1 = berry_kubo_3d(q1, lambda q: M_trig_batch(q, 5.0e9), lambda q: A_S6_batch(q, **kw))
        _, o2 = berry_kubo_3d(q1_mx, lambda q: M_trig_batch(q, 5.0e9), lambda q: A_S6_batch(q, **kw))
        rel_odd = np.max(np.abs(o1 + o2)) / np.max(np.abs(o1))
        assert rel_odd < 1e-11
        print(f"  Trigonal (C14=5 GPa) {cname:5s}: |Om(q)+Om(M_x q)|/|Om(q)| = {rel_odd:.2e} (exact kappa_xy == 0)")
    # (ii) In hexagonal (C14=0) and isotropic, C_2z forces exact oddness of E1E2b (and E1E2a) => kappa_xy == 0!
    for mname, M_f in [("Isotropic", lambda q: M_iso_batch(q, 1500.0, 3500.0)),
                       ("Hexagonal", lambda q: M_trig_batch(q, 0.0))]:
        _, o1 = berry_kubo_3d(q1, M_f, lambda q: A_S6_batch(q, eta_E1E2b=3e-5))
        _, o2 = berry_kubo_3d(q1_c2z, M_f, lambda q: A_S6_batch(q, eta_E1E2b=3e-5))
        rel_c2 = np.max(np.abs(o1 + o2)) / np.max(np.abs(o1))
        assert rel_c2 < 1e-11
        print(f"  {mname:9s} E1E2b: |Om(q)+Om(C_2z q)|/|Om(q)| = {rel_c2:.2e} (exact kappa_xy == 0 for C14=0)")
    print("  Verified all 5 S_6 (B || c) invariants and symmetry selection rules  [PASS]\n")


# =============================================================================
# TEST 3: EXACT ANTISYMMETRIC KUBO-BASTIN DAMPING IDENTITY
# =============================================================================
def test_3_bastin_damping():
    print("=" * 78)
    print("TEST 3: EXACT ANTISYMMETRIC KUBO-BASTIN DAMPING IDENTITY W(E,G)/W_0 = E^2/(E^2+G^2)")
    print("=" * 78)
    sx = np.array([[0, 1], [1, 0]], dtype=complex)
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = np.array([[1, 0], [0, -1]], dtype=complex)
    I2 = np.eye(2, dtype=complex)
    dx, m, dz = 0.7, 0.3, 0.5
    E = np.sqrt(dx**2 + m**2 + dz**2)
    H0 = dx * sx + m * sy + dz * sz
    vx, vy = sx, sz
    Om_clean = -0.5 * m / E**3

    def bastin_antisym(w, Gam):
        gr = np.linalg.inv((w + 1j * Gam) * I2 - H0)
        ga = gr.conj().T
        dg = gr - ga
        gr2, ga2 = gr @ gr, ga @ ga
        t1 = np.trace(-vx @ gr2 @ vy @ dg + vx @ dg @ vy @ ga2)
        t2 = np.trace(-vy @ gr2 @ vx @ dg + vy @ dg @ vx @ ga2)
        return np.real((t1 - t2) / (8.0 * np.pi))

    for Gam in [0.05, 0.2, 0.5, 1.0, 2.0, 5.0]:
        W_num, _ = quad(lambda w: (-w) * bastin_antisym(w, Gam), -500.0, 500.0,
                        points=[-E, 0.0, E], epsrel=1e-9, limit=300)
        rat = W_num / (E * Om_clean)
        exact = E**2 / (E**2 + Gam**2)
        err = abs(rat - exact) / exact
        assert err < 1e-5
        print(f"  Gam/E = {Gam / E:5.3f}: W_Bastin/W_clean = {rat:.6f}, E^2/(E^2+Gam^2) = {exact:.6f} (err={err:.1e})")
    print("  Exact Kubo-Bastin damping identity verified  [PASS]\n")


# =============================================================================
# TEST 4: DIRECT 3D BZ INTEGRALS ACROSS C14 SCAN, ALL ACTIVE S_6 COMPONENTS & T
# =============================================================================
def bump_chi(r, r_cut):
    """Smooth C^infty bump function: 1 for r <= 0.4*r_cut, 0 for r >= r_cut."""
    r = np.asarray(r, dtype=float)
    r0 = 0.4 * r_cut
    t = (r - r0) / (r_cut - r0)
    out = np.ones_like(r)
    out = np.where(t >= 1.0, 0.0, out)
    mid = (t > 0.0) & (t < 1.0)
    tm = np.where(mid, t, 0.5)
    arg = np.clip(1.0 / (1.0 - tm) - 1.0 / tm, -500.0, 500.0)
    return np.where(mid, 1.0 / (1.0 + np.exp(arg)), out)


def find_dirac_axes(C14_GPa):
    """Locate all acoustic degeneracy axes in fundamental wedge [0, pi/2] x [0, 2pi/3)."""
    C14 = C14_GPa * 1e9
    ths = np.linspace(0.005, np.pi / 2.0 - 0.002, 100)
    phis = np.linspace(0.0, 2.0 * np.pi / 3.0, 75, endpoint=False)
    TH, PH = np.meshgrid(ths, phis, indexing="ij")
    qv = np.stack([np.sin(TH) * np.cos(PH), np.sin(TH) * np.sin(PH), np.cos(TH)], axis=-1)
    ev = np.linalg.eigvalsh(M_trig_batch(qv, C14))
    G = (ev[..., 1] - ev[..., 0]) / 1e9
    seeds = [(0.0, 0.0)]
    for i in range(1, len(ths) - 1):
        for j in range(len(phis)):
            jm, jp = (j - 1) % len(phis), (j + 1) % len(phis)
            nb = [G[i - 1, jm], G[i - 1, j], G[i - 1, jp], G[i, jm], G[i, jp],
                  G[i + 1, jm], G[i + 1, j], G[i + 1, jp]]
            if G[i, j] <= min(nb) and G[i, j] < 0.8:
                seeds.append((ths[i], phis[j]))
    axes = []
    for th0, ph0 in seeds:
        if th0 == 0.0:
            axes.append((0.0, 0.0, 1))
            continue
        res = minimize(
            lambda x: (lambda e: e[1] - e[0])(np.linalg.eigvalsh(
                M_trig_batch(np.array([np.sin(x[0]) * np.cos(x[1]), np.sin(x[0]) * np.sin(x[1]), np.cos(x[0])]), C14))),
            [th0, ph0], method="Nelder-Mead", options={"xatol": 1e-11, "fatol": 1e-2})
        if res.fun < 1e4:
            th_f, ph_f = abs(res.x[0]), res.x[1] % (2.0 * np.pi / 3.0)
            if th_f > np.pi / 2.0:
                th_f = np.pi - th_f
                ph_f = (ph_f + np.pi) % (2.0 * np.pi / 3.0)
            if th_f < 1e-4:
                continue
            if not any(abs(a[0] - th_f) < 2e-3 and min(abs(a[1] - ph_f),
                       abs(a[1] - ph_f + 2 * np.pi / 3), abs(a[1] - ph_f - 2 * np.pi / 3)) < 2e-2 for a in axes):
                axes.append((th_f, ph_f, 3))
    info = []
    W_E2, W_E1, W_E12b = 0.0, 0.0, 0.0
    for th0, ph0, mult in axes:
        q0 = np.array([np.sin(th0) * np.cos(ph0), np.sin(th0) * np.sin(ph0), np.cos(th0)])
        ev, U = np.linalg.eigh(M_trig_batch(q0, C14))
        e1, e2 = U[:, 0], U[:, 1]
        m_E2 = 2.0 * float(e1 @ A_S6_batch(q0, eta_E2E2=1.0) @ e2)
        m_E1 = 2.0 * float(e1 @ A_S6_batch(q0, eta_E1E1=1.0) @ e2)
        m_E12b = 2.0 * float(e1 @ A_S6_batch(q0, eta_E1E2b=1.0) @ e2)
        P = np.column_stack([e1, e2])
        eps = 1e-6
        def dxdz(dqx, dqy):
            H2 = P.T @ M_trig_batch(q0 + np.array([dqx, dqy, 0.0]), C14) @ P
            return np.array([H2[0, 1], 0.5 * (H2[0, 0] - H2[1, 1])])
        Jx = (dxdz(eps, 0.0) - dxdz(-eps, 0.0)) / (2.0 * eps)
        Jy = (dxdz(0.0, eps) - dxdz(0.0, -eps)) / (2.0 * eps)
        sgn = int(np.sign(Jx[0] * Jy[1] - Jx[1] * Jy[0]))
        t1 = np.array([1., 0., 0.]) if th0 < 1e-6 else np.array([np.cos(th0) * np.cos(ph0), np.cos(th0) * np.sin(ph0), -np.sin(th0)])
        t2 = np.array([0., 1., 0.]) if th0 < 1e-6 else np.array([-np.sin(ph0), np.cos(ph0), 0.])
        def dxdz_t(d1, d2):
            H2 = P.T @ M_trig_batch(q0 + d1 * t1 + d2 * t2, C14) @ P
            return np.array([H2[0, 1], 0.5 * (H2[0, 0] - H2[1, 1])])
        sv = np.linalg.svd(np.column_stack([(dxdz_t(eps, 0) - dxdz_t(-eps, 0)) / (2 * eps),
                                            (dxdz_t(0, eps) - dxdz_t(0, -eps)) / (2 * eps)]), compute_uv=False)
        v0 = float(np.sqrt(ev[0] / rho))
        fac = mult * sgn * (v44_RU / v0) ** 3
        W_E2 += fac * m_E2; W_E1 += fac * m_E1; W_E12b += fac * m_E12b
        info.append(dict(th=th0, ph=ph0, mult=mult, v0=v0, sgn=sgn,
                         Lam=float(np.sqrt(sv[0] * sv[1])), m_E2=m_E2, m_E1=m_E1, m_E12b=m_E12b))
    return (W_E2, W_E1, W_E12b), info


def kxy_direct_3d_bz(C14_GPa, info, A_fn, T_Gam_list, eta_scale,
                     r_max=0.14, nq=10, nr_disk=18, npsi_disk=24, nth_seg=7, nph_bg=20, use_mx=True):
    """
    Exact C^infty partition-of-unity direct 3D Brillouin-zone integral (mW/(K m)).
    T_Gam_list: list of (T, Gam) pairs sharing the same viscosity tensor A_fn.
    When use_mx=True (exact for E2E2, E1E1, E1E2b and any linear combination thereof),
    exploits exact M_x mirror symmetry Omega^z(-qx,qy,qz) = +Omega^z(qx,qy,qz) to
    integrate the half-wedge phi in [pi/6, pi/2] (factor 12) and merge M_x-partner cones.
    When use_mx=False (needed when M_x-breaking A1A2 or E1E2a are included simultaneously),
    integrates the full C3z wedge phi in [0, 2pi/3) (factor 6).
    """
    C14 = C14_GPa * 1e9
    M_fn = lambda q: M_trig_batch(q, C14)
    Gammas = tuple(sorted(set(g for _, g in T_Gam_list)))
    T_max = max(t for t, _ in T_Gam_list)
    T_min = min(t for t, _ in T_Gam_list)

    all_vecs = []
    for ax in info:
        th, ph, mult = ax["th"], ax["ph"], ax["mult"]
        if mult == 1:
            all_vecs.extend([np.array([0., 0., 1.]), np.array([0., 0., -1.])])
        else:
            for k in range(3):
                p = ph + k * 2.0 * np.pi / 3.0
                v = np.array([np.sin(th) * np.cos(p), np.sin(th) * np.sin(p), np.cos(th)])
                all_vecs.extend([v, -v])
    radii = []
    for ax in info:
        v0 = np.array([np.sin(ax["th"]) * np.cos(ax["ph"]), np.sin(ax["th"]) * np.sin(ax["ph"]), np.cos(ax["th"])])
        dmin = min(np.arccos(np.clip(np.dot(v0, v), -1.0, 1.0)) for v in all_vecs
                   if np.arccos(np.clip(np.dot(v0, v), -1.0, 1.0)) > 1e-4)
        radii.append(min(r_max, 0.42 * dmin))
    axis_vecs, axis_rads = [], []
    for rc, ax in zip(radii, info):
        th, ph, mult = ax["th"], ax["ph"], ax["mult"]
        if mult == 1:
            axis_vecs.extend([np.array([0., 0., 1.]), np.array([0., 0., -1.])]); axis_rads.extend([rc, rc])
        else:
            for k in range(3):
                p = ph + k * 2.0 * np.pi / 3.0
                v = np.array([np.sin(th) * np.cos(p), np.sin(th) * np.sin(p), np.cos(th)])
                axis_vecs.extend([v, -v]); axis_rads.extend([rc, rc])
    axis_vecs = np.array(axis_vecs); axis_rads = np.array(axis_rads)

    xq, wq_unit = np.polynomial.legendre.leggauss(nq)
    u_q = 0.5 * (xq + 1.0); wu_q = 0.5 * wq_unit
    vmin_est = min(ax["v0"] for ax in info)
    q_th_cut = 16.0 * kB * T_max / (hbar * vmin_est)
    xs_r, ws_r = np.polynomial.legendre.leggauss(nr_disk)
    psis = np.linspace(0.0, 2.0 * np.pi, npsi_disk, endpoint=False)
    dpsi = 2.0 * np.pi / npsi_disk
    tot_int = {tg: 0.0 for tg in T_Gam_list}

    disk_jobs = []
    used = [False] * len(info)
    for i, (rc, ax) in enumerate(zip(radii, info)):
        if used[i]:
            continue
        mult_eff = ax["mult"]
        used[i] = True
        if use_mx and ax["mult"] == 3:
            ph_mx = (np.pi - ax["ph"]) % (2.0 * np.pi / 3.0)
            for j in range(i + 1, len(info)):
                if not used[j] and abs(info[j]["th"] - ax["th"]) < 2e-3:
                    dph = min(abs(info[j]["ph"] - ph_mx), abs(info[j]["ph"] - ph_mx + 2 * np.pi / 3),
                              abs(info[j]["ph"] - ph_mx - 2 * np.pi / 3))
                    if dph < 2e-2:
                        mult_eff += info[j]["mult"]
                        used[j] = True
                        break
        disk_jobs.append((rc, ax, mult_eff))

    # 1. Local sinh-stretched polar disk integrals around every Dirac axis
    for rc, ax, mult_eff in disk_jobs:
        th0, ph0 = ax["th"], ax["ph"]
        qhat0 = np.array([np.sin(th0) * np.cos(ph0), np.sin(th0) * np.sin(ph0), np.cos(th0)])
        t1 = np.array([1., 0., 0.]) if th0 < 1e-6 else np.array([np.cos(th0) * np.cos(ph0), np.cos(th0) * np.sin(ph0), -np.sin(th0)])
        t2 = np.array([0., 1., 0.]) if th0 < 1e-6 else np.array([-np.sin(ph0), np.cos(ph0), 0.])
        q_bz_c = min(qz_max_RU / max(abs(np.cos(th0)), 1e-8), qp_max_RU / max(abs(np.sin(th0)), 1e-8))
        q_typ = min(0.5 * q_bz_c, 3.0 * kB * T_min / (hbar * ax["v0"]))
        dw_est = max(abs(eta_scale) * q_typ**2 / (2.0 * rho), min(Gammas), 1e-9 * ax["v0"] * q_typ)
        r_scale = np.clip(dw_est / max(ax["Lam"] * q_typ / (2.0 * rho * ax["v0"]), 1.0), 1e-7, 0.08 * rc)
        u_max = np.arcsinh(rc / r_scale)
        u_n = 0.5 * u_max * (xs_r + 1.0); u_w = 0.5 * u_max * ws_r
        r_n = r_scale * np.sinh(u_n); dr_du = r_scale * np.cosh(u_n)
        chi_r = bump_chi(r_n, rc)
        R_g, PSI_g = np.meshgrid(r_n, psis, indexing="ij")
        qhat_flat = (np.cos(R_g)[..., None] * qhat0
                     + np.sin(R_g)[..., None] * (np.cos(PSI_g)[..., None] * t1 + np.sin(PSI_g)[..., None] * t2)).reshape(-1, 3)
        cz = np.maximum(np.abs(qhat_flat[:, 2]), 1e-12)
        sp = np.maximum(np.hypot(qhat_flat[:, 0], qhat_flat[:, 1]), 1e-12)
        q_hi_ray = np.minimum(np.minimum(qz_max_RU / cz, qp_max_RU / sp), 16.0 * kB * T_max / (hbar * ax["v0"]))
        q_mags = u_q[:, None] * q_hi_ray[None, :]
        q_wts = wu_q[:, None] * q_hi_ray[None, :]
        q_pts = (q_mags[:, :, None] * qhat_flat[None, :, :]).reshape(-1, 3)
        ang_w_flat = ((u_w * dr_du * np.sin(r_n) * chi_r)[:, None] * np.full((1, npsi_disk), dpsi)).ravel()
        w_p, om_d = berry_kubo_3d_batch(q_pts, M_fn, A_fn, Gammas=Gammas)
        jac = (q_wts * q_mags**2 * ang_w_flat[None, :]).ravel()
        for T_v, g_v in T_Gam_list:
            c2_w = c2_fast(hbar * w_p / (kB * T_v))
            tot_int[(T_v, g_v)] += 2.0 * mult_eff * float(np.dot(jac, np.sum(c2_w * om_d[g_v], axis=-1)))

    # 2. Smooth off-cone complement split cleanly across QBT, annihilation remnant, nodal ring & BZ corner
    th_edges = [0.0, 0.22, 0.44, 0.56, 0.72, th_corner_RU, np.pi / 2.0]
    ts, wts = np.polynomial.legendre.leggauss(nth_seg)
    th_b = np.concatenate([0.5 * (b - a) * ts + 0.5 * (a + b) for a, b in zip(th_edges[:-1], th_edges[1:])])
    wth_b = np.concatenate([0.5 * (b - a) * wts for a, b in zip(th_edges[:-1], th_edges[1:])])
    if use_mx:
        ph_lo, ph_hi, sym_mult = np.pi / 6.0, np.pi / 2.0, 12.0
        nph_use = nph_bg
    else:
        ph_lo, ph_hi, sym_mult = 0.0, 2.0 * np.pi / 3.0, 6.0
        nph_use = 2 * nph_bg
    dph_b = (ph_hi - ph_lo) / nph_use
    ph_b = ph_lo + (np.arange(nph_use) + 0.5) * dph_b
    TH_b, PH_b = np.meshgrid(th_b, ph_b, indexing="ij")
    qhat_b = np.stack([np.sin(TH_b) * np.cos(PH_b), np.sin(TH_b) * np.sin(PH_b), np.cos(TH_b)], axis=-1).reshape(-1, 3)
    ang_w_b = ((wth_b * np.sin(th_b))[:, None] * np.full((1, nph_use), dph_b)).ravel()
    angs = np.arccos(np.clip(qhat_b @ axis_vecs.T, -1.0, 1.0))
    chi_bg = np.maximum(0.0, 1.0 - np.sum(bump_chi(angs, axis_rads[None, :]), axis=-1))
    nz = chi_bg > 1e-14
    qhat_nz = qhat_b[nz]; w_ang_nz = sym_mult * ang_w_b[nz] * chi_bg[nz]
    cz = np.maximum(np.abs(qhat_nz[:, 2]), 1e-12)
    sp = np.maximum(np.hypot(qhat_nz[:, 0], qhat_nz[:, 1]), 1e-12)
    q_hi_ray = np.minimum(np.minimum(qz_max_RU / cz, qp_max_RU / sp), q_th_cut)
    q_mags = u_q[:, None] * q_hi_ray[None, :]
    q_wts = wu_q[:, None] * q_hi_ray[None, :]
    q_pts = (q_mags[:, :, None] * qhat_nz[None, :, :]).reshape(-1, 3)
    w_p, om_d = berry_kubo_3d_batch(q_pts, M_fn, A_fn, Gammas=Gammas)
    jac = (q_wts * q_mags**2 * w_ang_nz[None, :]).ravel()
    for T_v, g_v in T_Gam_list:
        c2_w = c2_fast(hbar * w_p / (kB * T_v))
        tot_int[(T_v, g_v)] += float(np.dot(jac, np.sum(c2_w * om_d[g_v], axis=-1)))

    return {(T_v, g_v): -(kB**2 * T_v / hbar) / (2.0 * np.pi)**3 * 1e3 * tot_int[(T_v, g_v)]
            for T_v, g_v in T_Gam_list}


def test_4_anisotropic_direct_3d():
    print("=" * 78)
    print("TEST 4: DIRECT 3D BZ INTEGRALS (C14 SCAN, ALL S_6 COMPONENTS & T = 2-30 K)")
    print("=" * 78)

    # 4a. C3z symmetry & Voigt mechanical stability across C14 in [0, 10] GPa
    ang = 2.0 * np.pi / 3.0
    R3 = np.array([[np.cos(ang), -np.sin(ang), 0.0], [np.sin(ang), np.cos(ang), 0.0], [0.0, 0.0, 1.0]])
    q_c3 = np.array([0.37, -0.51, 0.77])
    err_c3 = np.max(np.abs(R3 @ M_trig_batch(q_c3, 5.0e9) @ R3.T - M_trig_batch(R3 @ q_c3, 5.0e9))) / C11_RU
    assert err_c3 < 1e-14
    for c14g in [3.25, 5.0, 10.0]:
        V6 = np.array([
            [C11_RU, C12_RU, C13_RU, c14g * 1e9, 0, 0],
            [C12_RU, C11_RU, C13_RU, -c14g * 1e9, 0, 0],
            [C13_RU, C13_RU, C33_RU, 0, 0, 0],
            [c14g * 1e9, -c14g * 1e9, 0, C44_RU, 0, 0],
            [0, 0, 0, 0, C44_RU, c14g * 1e9],
            [0, 0, 0, 0, c14g * 1e9, C66_RU],
        ])
        assert np.min(np.linalg.eigvalsh(V6)) > 0.0
    c14_voigt_max = np.sqrt(C44_RU * C66_RU) / 1e9
    print(f"  M_trig C3z err = {err_c3:.2e}; Voigt stability limit |C14| < {c14_voigt_max:.2f} GPa (stable at 3.25, 5, 10 GPa)")

    # 4b. Full Dirac-axis scan over C14 showing Weyl-pair annihilation near C14* ~ 3.21 GPa
    axes_cache = {}
    weights_cache = {}
    print("  Dirac-axis log-weight scan W(C14) across mechanical stability range:")
    for c14g in [1.0, 2.0, 3.0, 3.18, 3.25, 4.0, 5.0, 6.0, 8.0, 10.0]:
        (w_e2, w_e1, w_12b), inf = find_dirac_axes(c14g)
        axes_cache[c14g] = inf
        weights_cache[c14g] = (w_e2, w_e1, w_12b)
        print(f"    C14={c14g:5.2f} GPa: {len(inf)} fam | W_E2E2={w_e2:+7.4f} | W_E1E1={w_e1:+7.4f} | W_E1E2b={w_12b:+7.4f}")
    assert weights_cache[2.0][0] < 0.0 < weights_cache[3.0][0]
    assert len(axes_cache[3.18]) == 6 and len(axes_cache[3.25]) == 4
    assert weights_cache[3.25][0] > weights_cache[5.0][0] > 0.90

    # 4c. Hexagonal (C14=0) exact 3D BZ integrator (using SO(2)_z symmetry)
    Delta_a = 0.5 * (C11_RU - C66_RU - (C13_RU + C44_RU)**2 / (C33_RU - C44_RU))
    def sh_minus_sv(r):
        sh = C66_RU * r * r + C44_RU
        tr = (C11_RU * r * r + C44_RU) + (C44_RU * r * r + C33_RU)
        det = (C11_RU * r * r + C44_RU) * (C44_RU * r * r + C33_RU) - (C13_RU + C44_RU)**2 * r * r
        return sh - 0.5 * (tr - np.sqrt(tr * tr - 4.0 * det))
    r_ring_hex = brentq(sh_minus_sv, 0.1, 2.0)

    def kxy_hex_3d(A_fn, T_Gam_list, eta_scale, nqz=14, nqp_seg=10):
        Gammas = tuple(sorted(set(g for _, g in T_Gam_list)))
        T_max = max(t for t, _ in T_Gam_list)
        qz_hi = min(qz_max_RU, 16.0 * kB * T_max / (hbar * v44_RU))
        qs, wqs = np.polynomial.legendre.leggauss(nqz)
        qz_n, qz_w = 0.5 * qz_hi * (qs + 1.0), 0.5 * qz_hi * wqs
        xs, wxs = np.polynomial.legendre.leggauss(nqp_seg)
        tot = {tg: 0.0 for tg in T_Gam_list}
        Gam_min = min(Gammas)
        for qz, wqz in zip(qz_n, qz_w):
            dw_q = max(abs(eta_scale) * qz**2 / (2.0 * rho), Gam_min)
            qp_qbt = np.sqrt(max(2.0 * rho * v44_RU * dw_q / abs(Delta_a), 1e-18)) * qz
            qp_ring = r_ring_hex * qz
            dr_ring = np.clip(max(dw_q / (v44_RU * qz), 1e-6) * qz, 1e-6 * qz, 0.03 * qz)
            edges = sorted(set([p for p in [
                1e-7 * qz, 0.25 * qp_qbt, qp_qbt, 4.0 * qp_qbt, 20.0 * qp_qbt, 100.0 * qp_qbt,
                0.2 * qz, qp_ring - 10 * dr_ring, qp_ring - dr_ring, qp_ring, qp_ring + dr_ring, qp_ring + 10 * dr_ring,
                1.5 * qp_ring, qp_max_RU
            ] if 1e-7 * qz <= p <= qp_max_RU]))
            if edges[0] > 1e-7 * qz: edges = [1e-7 * qz] + edges
            if edges[-1] < qp_max_RU: edges = edges + [qp_max_RU]
            clean_e = [edges[0]]
            for e in edges[1:]:
                if e - clean_e[-1] > 1e-10 * qp_max_RU:
                    clean_e.append(e)
            qp_n = np.concatenate([0.5 * (b - a) * xs + 0.5 * (a + b) for a, b in zip(clean_e[:-1], clean_e[1:])])
            qp_w = np.concatenate([0.5 * (b - a) * wxs for a, b in zip(clean_e[:-1], clean_e[1:])])
            q_pts = np.column_stack([qp_n, np.zeros_like(qp_n), np.full_like(qp_n, qz)])
            w_p, om_d = berry_kubo_3d_batch(q_pts, lambda q: M_trig_batch(q, 0.0), A_fn, Gammas=Gammas)
            for T_v, g_v in T_Gam_list:
                c2_w = c2_fast(hbar * w_p / (kB * T_v))
                tot[(T_v, g_v)] += wqz * float(np.dot(qp_w * qp_n, np.sum(c2_w * om_d[g_v], axis=-1)))
        return {(T_v, g_v): -(kB**2 * T_v / (2.0 * np.pi**2 * hbar)) * 1e3 * tot[(T_v, g_v)]
                for T_v, g_v in T_Gam_list}

    kh_10 = kxy_hex_3d(lambda q: A_S6_batch(q, eta_E2E2=2.388e-5), [(20.0, 0.0)], 2.388e-5, nqz=10)[(20.0, 0.0)]
    kh_16 = kxy_hex_3d(lambda q: A_S6_batch(q, eta_E2E2=2.388e-5), [(20.0, 0.0)], 2.388e-5, nqz=16)[(20.0, 0.0)]
    assert abs(kh_16 - kh_10) / abs(kh_16) < 1e-4
    print(f"  Hexagonal 3D BZ convergence (nqz=10 vs 16 at 20 K): {kh_10:+.5f} vs {kh_16:+.5f} mW/(K m)")

    # 4d. Direct 3D BZ partition-of-unity convergence, M_x half-wedge check, r_max invariance & cone-sum residual audit
    info_5 = axes_cache[5.0]
    info_325 = axes_cache[3.25]
    A20_e2 = lambda q: A_S6_batch(q, eta_E2E2=2.388e-5)
    k5_med = kxy_direct_3d_bz(5.0, info_5, A20_e2, [(20.0, 0.0), (20.0, 1.3e10)], 2.388e-5,
                              r_max=0.14, nq=10, nr_disk=18, npsi_disk=24, nth_seg=7, nph_bg=20, use_mx=True)
    k5_nomx = kxy_direct_3d_bz(5.0, info_5, A20_e2, [(20.0, 0.0), (20.0, 1.3e10)], 2.388e-5,
                               r_max=0.14, nq=10, nr_disk=18, npsi_disk=24, nth_seg=7, nph_bg=20, use_mx=False)
    err_mx = abs(k5_med[(20.0, 1.3e10)] - k5_nomx[(20.0, 1.3e10)]) / abs(k5_nomx[(20.0, 1.3e10)])
    assert err_mx < 1e-4, f"M_x half-wedge mismatch: {err_mx}"
    k5_fine = kxy_direct_3d_bz(5.0, info_5, A20_e2, [(20.0, 0.0), (20.0, 1.3e10)], 2.388e-5,
                               r_max=0.14, nq=14, nr_disk=24, npsi_disk=36, nth_seg=9, nph_bg=26, use_mx=True)
    k5_r10 = kxy_direct_3d_bz(5.0, info_5, A20_e2, [(20.0, 0.0), (20.0, 1.3e10)], 2.388e-5,
                              r_max=0.10, nq=10, nr_disk=20, npsi_disk=28, nth_seg=8, nph_bg=22, use_mx=True)
    k5_r18 = kxy_direct_3d_bz(5.0, info_5, A20_e2, [(20.0, 0.0), (20.0, 1.3e10)], 2.388e-5,
                              r_max=0.18, nq=10, nr_disk=20, npsi_disk=28, nth_seg=8, nph_bg=22, use_mx=True)
    err_grid = abs(k5_fine[(20.0, 1.3e10)] - k5_med[(20.0, 1.3e10)]) / abs(k5_fine[(20.0, 1.3e10)])
    err_rmax = abs(k5_r18[(20.0, 1.3e10)] - k5_r10[(20.0, 1.3e10)]) / abs(k5_fine[(20.0, 1.3e10)])
    k325_med = kxy_direct_3d_bz(3.25, info_325, A20_e2, [(20.0, 0.0), (20.0, 1.3e10)], 2.388e-5,
                                r_max=0.14, nq=10, nr_disk=18, npsi_disk=32, nth_seg=7, nph_bg=20, use_mx=True)
    k325_fine = kxy_direct_3d_bz(3.25, info_325, A20_e2, [(20.0, 0.0), (20.0, 1.3e10)], 2.388e-5,
                                 r_max=0.14, nq=14, nr_disk=24, npsi_disk=44, nth_seg=9, nph_bg=26, use_mx=True)
    err_325 = abs(k325_fine[(20.0, 1.3e10)] - k325_med[(20.0, 1.3e10)]) / abs(k325_fine[(20.0, 1.3e10)])
    print(f"  Direct 3D BZ convergence at C14=5 GPa, 20 K (E2E2, M_x check err={err_mx:.1e}):")
    print(f"    clean : med={k5_med[(20.0, 0.0)]:+.5f}, fine={k5_fine[(20.0, 0.0)]:+.5f}, r_max=0.10/0.18={k5_r10[(20.0, 0.0)]:+.5f}/{k5_r18[(20.0, 0.0)]:+.5f}")
    print(f"    damped: med={k5_med[(20.0, 1.3e10)]:+.5f}, fine={k5_fine[(20.0, 1.3e10)]:+.5f} (grid err={err_grid:.2%}, r_max err={err_rmax:.2%})")
    print(f"  Direct 3D BZ convergence at C14=3.25 GPa, 20 K (near Weyl annihilation):")
    print(f"    clean : med={k325_med[(20.0, 0.0)]:+.5f}, fine={k325_fine[(20.0, 0.0)]:+.5f} | damped: med={k325_med[(20.0, 1.3e10)]:+.5f}, fine={k325_fine[(20.0, 1.3e10)]:+.5f} (err={err_325:.2%})")
    assert err_grid < 0.01 and err_rmax < 0.01 and err_325 < 0.015

    # Transparent cone-sum comparison (documenting 41.2% fixed-shell residual & 26.2%-28.8% 3D BZ residual at r_cut=0.15)
    def eval_cone_sum_5(T, eta_v, Gam, r_cut=0.15):
        kc, kd = 0.0, 0.0
        for ax in info_5:
            cth, sth = np.cos(ax["th"]), max(np.sin(ax["th"]), 1e-6)
            q_m = min(qz_max_RU / cth, qp_max_RU / sth)
            x_m = hbar * ax["v0"] * q_m / (kB * T)
            def ix(x, Gv):
                q = x * kB * T / (hbar * ax["v0"])
                dw = abs(ax["m_E2"]) * (eta_v / (2.0 * rho)) * q**2
                Lw = (ax["Lam"] * r_cut / (2.0 * rho * ax["v0"])) * q
                dc = x**2 * np.exp(x) / (np.exp(x) - 1.0)**2 if x < 50.0 else x**2 * np.exp(-x)
                return x**2 * dc * 0.5 * np.log(1.0 + Lw**2 / (dw**2 + Gv**2))
            Ic, _ = quad(lambda x: ix(x, 0.0), 1e-4, min(x_m, 25.0), epsrel=1e-6)
            Id, _ = quad(lambda x: ix(x, Gam), 1e-4, min(x_m, 25.0), epsrel=1e-6)
            pref = (ax["mult"] / 2.0) * ax["sgn"] * ax["m_E2"] * cth * (eta_v / rho) * (kB / (2.0 * np.pi**2)) * (kB * T / (hbar * ax["v0"]))**3
            kc += pref * Ic * 1e3; kd += pref * Id * 1e3
        return kc, kd
    kc20, kd20 = eval_cone_sum_5(20.0, 2.388e-5, 1.3e10, 0.15)
    cap_20_cln = kc20 / k5_fine[(20.0, 0.0)]
    cap_20_dmp = kd20 / k5_fine[(20.0, 1.3e10)]

    qm_fs, T_fs, eta_fs = 1.5e9, 20.0, 3.0e-4
    def dirac_shell(rc):
        s_d = 0.0
        for ax in info_5:
            xs = hbar * ax["v0"] * qm_fs / (kB * T_fs)
            dcs = xs**2 * np.exp(xs) / (np.exp(xs) - 1.0)**2
            dws = abs(ax["m_E2"]) * (eta_fs / (2.0 * rho)) * qm_fs**2
            dEs = (ax["Lam"] * rc / (2.0 * rho * ax["v0"])) * qm_fs
            s_d += -2.0 * ax["mult"] * np.pi * ax["sgn"] * np.sign(ax["m_E2"]) * np.cos(ax["th"]) * (hbar * dws / (kB * T_fs)) * dcs * np.log(1.0 + (dEs / dws)**2) / (qm_fs**2)
        return s_d

    def sphere_pou_fixed(qm, T, eta_v, r_max=0.14):
        M_f = lambda q: M_trig_batch(q, 5.0e9); A_f = lambda q: A_S6_batch(q, eta_E2E2=eta_v)
        all_v = []
        for ax in info_5:
            if ax["mult"] == 1: all_v.extend([np.array([0.,0.,1.]), np.array([0.,0.,-1.])])
            else:
                for k in range(3):
                    p = ax["ph"] + k * 2*np.pi/3
                    v = np.array([np.sin(ax["th"])*np.cos(p), np.sin(ax["th"])*np.sin(p), np.cos(ax["th"])])
                    all_v.extend([v, -v])
        rads = [min(r_max, 0.42 * min(np.arccos(np.clip(np.dot(
                np.array([np.sin(ax["th"])*np.cos(ax["ph"]), np.sin(ax["th"])*np.sin(ax["ph"]), np.cos(ax["th"])]), v), -1, 1))
                for v in all_v if np.arccos(np.clip(np.dot(
                np.array([np.sin(ax["th"])*np.cos(ax["ph"]), np.sin(ax["th"])*np.sin(ax["ph"]), np.cos(ax["th"])]), v), -1, 1)) > 1e-4))
                for ax in info_5]
        av, ar = [], []
        for rc, ax in zip(rads, info_5):
            if ax["mult"] == 1: av.extend([np.array([0.,0.,1.]), np.array([0.,0.,-1.])]); ar.extend([rc, rc])
            else:
                for k in range(3):
                    p = ax["ph"] + k * 2*np.pi/3
                    v = np.array([np.sin(ax["th"])*np.cos(p), np.sin(ax["th"])*np.sin(p), np.cos(ax["th"])])
                    av.extend([v, -v]); ar.extend([rc, rc])
        av = np.array(av); ar = np.array(ar)
        xs_r, ws_r = np.polynomial.legendre.leggauss(26); psis = np.linspace(0, 2*np.pi, 18, endpoint=False)
        dsk = 0.0
        for rc, ax in zip(rads, info_5):
            qh0 = np.array([np.sin(ax["th"])*np.cos(ax["ph"]), np.sin(ax["th"])*np.sin(ax["ph"]), np.cos(ax["th"])])
            t1 = np.array([1.,0.,0.]) if ax["th"]<1e-6 else np.array([np.cos(ax["th"])*np.cos(ax["ph"]), np.cos(ax["th"])*np.sin(ax["ph"]), -np.sin(ax["th"])])
            t2 = np.array([0.,1.,0.]) if ax["th"]<1e-6 else np.array([-np.sin(ax["ph"]), np.cos(ax["ph"]), 0.])
            rs = np.clip((eta_v*qm**2/(2*rho))/(ax["Lam"]*qm/(2*rho*ax["v0"])), 1e-7, 0.08*rc)
            um = np.arcsinh(rc/rs); un = 0.5*um*(xs_r+1); uw = 0.5*um*ws_r; rn = rs*np.sinh(un); dr = rs*np.cosh(un)
            Rg, Pg = np.meshgrid(rn, psis, indexing="ij")
            qp = (qm*(np.cos(Rg)[...,None]*qh0 + np.sin(Rg)[...,None]*(np.cos(Pg)[...,None]*t1 + np.sin(Pg)[...,None]*t2))).reshape(-1, 3)
            wp, od = berry_kubo_3d_batch(qp, M_f, A_f)
            fv = np.sum(c2_fast(hbar*wp/(kB*T))*od[0.0], axis=-1).reshape(26, 18)
            dsk += 2.0*ax["mult"]*np.sum(uw*dr*np.sin(rn)*bump_chi(rn, rc)*(2*np.pi/18)*np.sum(fv, axis=1))
        ts, wts = np.polynomial.legendre.leggauss(32); thb = 0.25*np.pi*(ts+1); wthb = 0.25*np.pi*wts
        phb = np.linspace(0, 2*np.pi/3, 30, endpoint=False) + np.pi/90
        THb, PHb = np.meshgrid(thb, phb, indexing="ij")
        qhb = np.stack([np.sin(THb)*np.cos(PHb), np.sin(THb)*np.sin(PHb), np.cos(THb)], axis=-1).reshape(-1, 3)
        cbg = np.maximum(0.0, 1.0 - np.sum(bump_chi(np.arccos(np.clip(qhb @ av.T, -1, 1)), ar[None, :]), axis=-1))
        nz = cbg > 1e-14
        wp, od = berry_kubo_3d_batch(qm*qhb[nz], M_f, A_f)
        fb = np.zeros(len(qhb)); fb[nz] = cbg[nz]*np.sum(c2_fast(hbar*wp/(kB*T))*od[0.0], axis=-1)
        bg = 6.0*np.sum(wthb*np.sin(thb)*(2*np.pi/90)*np.sum(fb.reshape(32, 30), axis=1))
        return dsk + bg

    surf_fs = sphere_pou_fixed(qm_fs, T_fs, eta_fs)
    cap_fs15 = dirac_shell(0.15) / surf_fs
    cap_fs30 = dirac_shell(0.30) / surf_fs
    assert 0.55 < cap_fs15 < 0.63 and 0.82 < cap_fs30 < 0.89
    print(f"  Cone-sum residual audit (C14=5 GPa, 20 K): fixed-shell r_cut=0.15 captures {cap_fs15:.1%} (residual {1-cap_fs15:.1%}), r_cut=0.30 captures {cap_fs30:.1%}")
    print(f"    Full 3D BZ cone-sum r_cut=0.15 vs direct 3D: clean {kc20:+.5f}/{k5_fine[(20.0,0.0)]:+.5f} ({cap_20_cln:.1%}), damped {kd20:+.5f}/{k5_fine[(20.0,1.3e10)]:+.5f} ({cap_20_dmp:.1%})")

    # 4e. Full C14 scan via DIRECT 3D BZ INTEGRAL for ALL 3 active S_6 components
    scan_c14 = [1.0, 2.0, 3.0, 3.25, 5.0, 8.0, 10.0]
    scan_results = {}

    scan_configs = [
        ("2.0K B||c 12T", 3.450e-5, [(2.0, 0.0), (2.0, 1.8e7)], 2.0, 1.8e7),
        ("4.5K 55deg pk", SHRAGAI_PEAK_55DEG_2K, [(4.5, 0.0), (4.5, 5.8e7), (2.0, 0.0), (2.0, 1.8e7)], 4.5, 5.8e7),
        ("20K B||c 12T",  2.388e-5, [(20.0, 0.0), (20.0, 1.3e10)], 20.0, 1.3e10),
    ]
    print("\n  DIRECT 3D BZ INTEGRAL SCAN OVER C14 (ALL 3 ACTIVE S_6 COMPONENTS AT |eta_i| = eta_exp):")
    for lbl, eta_v, tg_list, T_pr, G_pr in scan_configs:
        k_hq = kappa_HQ_3D_over_T * T_pr * 1e3
        print(f"\n  --- {lbl} (eta={eta_v*1e5:.3f}e-5 Pa*s, Gam={G_pr:.1e} s^-1, k_HQ={k_hq:.4f} mW/(K m)) ---")
        print(f"  {'C14':>5s} | {'E2E2_cln':>9s} {'E2E2_dmp':>9s} {'E2/HQ%':>7s} | {'E1E1_dmp':>9s} {'E1E2b_dmp':>9s} | {'Sum|dmp|':>9s} {'Sum/HQ%':>8s}")
        he2 = kxy_hex_3d(lambda q: A_S6_batch(q, eta_E2E2=eta_v), tg_list, eta_v)
        he1 = kxy_hex_3d(lambda q: A_S6_batch(q, eta_E1E1=eta_v), tg_list, eta_v)
        s0 = abs(he2[(T_pr, G_pr)]) + abs(he1[(T_pr, G_pr)])
        scan_results[(0.0, lbl)] = (he2, he1, {tg: 0.0 for tg in tg_list})
        print(f"  {0.0:5.2f} | {he2[(T_pr, 0.0)]:+9.5f} {he2[(T_pr, G_pr)]:+9.5f} {abs(he2[(T_pr, G_pr)])/k_hq*100:6.3f}% | "
              f"{he1[(T_pr, G_pr)]:+9.5f} {0.0:+9.5f} | {s0:9.5f} {s0/k_hq*100:7.3f}%")
        for c14g in scan_c14:
            inf = axes_cache[c14g]
            if c14g <= 1.5:
                kw_g = dict(nq=10, nr_disk=24, npsi_disk=44, nth_seg=10, nph_bg=28, use_mx=True)
            else:
                npsi_use = 40 if c14g <= 2.0 else (32 if c14g <= 3.5 else 24)
                nr_use = 22 if c14g <= 2.0 else 18
                kw_g = dict(nq=10, nr_disk=nr_use, npsi_disk=npsi_use, nth_seg=7, nph_bg=20, use_mx=True)
            tg_use = tg_list if c14g in (3.25, 5.0) else [(T_pr, 0.0), (T_pr, G_pr)]
            if lbl == "20K B||c 12T" and c14g == 5.0:
                re2 = k5_med
            elif lbl == "20K B||c 12T" and c14g == 3.25:
                re2 = k325_med
            else:
                re2 = kxy_direct_3d_bz(c14g, inf, lambda q: A_S6_batch(q, eta_E2E2=eta_v), tg_use, eta_v, **kw_g)
            re1 = kxy_direct_3d_bz(c14g, inf, lambda q: A_S6_batch(q, eta_E1E1=eta_v), tg_use, eta_v, **kw_g)
            r12 = kxy_direct_3d_bz(c14g, inf, lambda q: A_S6_batch(q, eta_E1E2b=eta_v), tg_use, eta_v, **kw_g)
            scan_results[(c14g, lbl)] = (re2, re1, r12)
            s_all = abs(re2[(T_pr, G_pr)]) + abs(re1[(T_pr, G_pr)]) + abs(r12[(T_pr, G_pr)])
            print(f"  {c14g:5.2f} | {re2[(T_pr, 0.0)]:+9.5f} {re2[(T_pr, G_pr)]:+9.5f} {abs(re2[(T_pr, G_pr)])/k_hq*100:6.3f}% | "
                  f"{re1[(T_pr, G_pr)]:+9.5f} {r12[(T_pr, G_pr)]:+9.5f} | {s_all:9.5f} {s_all/k_hq*100:7.3f}%")
            if T_pr == 2.0:
                assert abs(re2[(T_pr, G_pr)]) / k_hq < 0.0030
                assert s_all / k_hq < 0.0040
            elif T_pr == 4.5:
                assert abs(re2[(T_pr, G_pr)]) / k_hq < 0.0050
                assert s_all / k_hq < 0.0065

    # Explicit 20 K comparison against Lefrancois et al. (PRX 12, 021025, 2022) crystals O2, O3, T1
    # AND explicit E1E1 suppression ratios relative to E2E2
    print("\n  20 K COMPARISON vs LEFRANCOIS ET AL. (2022) & E1E1 SUPPRESSION AUDIT:")
    print(f"    Exact Fig. 1b/2b/3b benchmarks (mW/(K m)): O2(15T)={LEFRANCOIS_O2_15T_20K:.3f}, O2(7T)={LEFRANCOIS_O2_7T_20K:.3f}, "
          f"O2(12T lin/interp)={LEFRANCOIS_O2_12T_LIN_20K:.3f}/{LEFRANCOIS_O2_12T_INT_20K:.3f}, O3(12T)={LEFRANCOIS_O3_12T_LIN_20K:.3f}, T1(12T)={LEFRANCOIS_T1_12T_LIN_20K:.3f}")
    for c14g in [0.0, 3.25, 5.0, 8.0, 10.0]:
        re2, re1, r12 = scan_results[(c14g, "20K B||c 12T")]
        v2, v1, v12 = re2[(20.0, 1.3e10)], re1[(20.0, 1.3e10)], r12[(20.0, 1.3e10)]
        s_all = abs(v2) + abs(v1) + abs(v12)
        e1_sup_20 = abs(v2) / abs(v1)
        r2_2k, r1_2k, _ = scan_results[(c14g, "2.0K B||c 12T")]
        e1_sup_2 = abs(r2_2k[(2.0, 1.8e7)]) / abs(r1_2k[(2.0, 1.8e7)])
        print(f"    C14={c14g:5.2f} GPa: E2={v2:+.5f}, Sum={s_all:.5f} | "
              f"Sum/O2(15T)={s_all/LEFRANCOIS_O2_15T_20K:.1%}, Sum/O2(12T int/lin)={s_all/LEFRANCOIS_O2_12T_INT_20K:.1%}/{s_all/LEFRANCOIS_O2_12T_LIN_20K:.1%}, "
              f"Sum/O3(12T)={s_all/LEFRANCOIS_O3_12T_LIN_20K:.1%}, T1(12T)/Sum={LEFRANCOIS_T1_12T_LIN_20K/s_all:.1f}x | "
              f"|E2/E1|(20K)={e1_sup_20:.1f}x, (2K)={e1_sup_2:.1f}x")
    # Assert exact 20 K percentages across post-annihilation positive-E2E2 range C14 in [3.25, 10.0] GPa
    s325_20 = sum(abs(scan_results[(3.25, "20K B||c 12T")][i][(20.0, 1.3e10)]) for i in range(3))
    s10_20 = sum(abs(scan_results[(10.0, "20K B||c 12T")][i][(20.0, 1.3e10)]) for i in range(3))
    assert 0.23 < s325_20 / LEFRANCOIS_O2_15T_20K < 0.26 and 0.49 < s10_20 / LEFRANCOIS_O2_15T_20K < 0.53
    assert 0.27 < s325_20 / LEFRANCOIS_O2_12T_INT_20K < 0.30 and 0.58 < s10_20 / LEFRANCOIS_O2_12T_INT_20K < 0.62
    assert 0.29 < s325_20 / LEFRANCOIS_O2_12T_LIN_20K < 0.32 and 0.62 < s10_20 / LEFRANCOIS_O2_12T_LIN_20K < 0.66

    # 4f. Simultaneous non-perturbative 3-component & 5-component check (including A1A2 & E1E2a!)
    print("\n  Simultaneous non-perturbative multi-component check (proving Sum|indiv| upper-bounds 3- & 5-comp):")
    for c14g in [3.25, 5.0]:
        inf = axes_cache[c14g]
        for lbl, eta_v, T_pr, G_pr in [("2.0K B||c 12T", 3.450e-5, 2.0, 1.8e7),
                                       ("20K B||c 12T", 2.388e-5, 20.0, 1.3e10)]:
            re2, re1, r12 = scan_results[(c14g, lbl)]
            v2, v1, v12 = re2[(T_pr, G_pr)], re1[(T_pr, G_pr)], r12[(T_pr, G_pr)]
            s1 = 1.0 if v1 >= 0 else -1.0
            s12 = 1.0 if v12 >= 0 else -1.0
            npsi_s = 32 if c14g <= 3.5 else 24
            r3 = kxy_direct_3d_bz(c14g, inf, lambda q: A_S6_batch(q, eta_E2E2=eta_v, eta_E1E1=s1 * eta_v, eta_E1E2b=s12 * eta_v),
                                  [(T_pr, G_pr)], eta_v, nq=10, nr_disk=18, npsi_disk=npsi_s, nth_seg=7, nph_bg=20, use_mx=True)[(T_pr, G_pr)]
            r5 = kxy_direct_3d_bz(c14g, inf, lambda q: A_S6_batch(q, eta_E2E2=eta_v, eta_E1E1=s1 * eta_v, eta_E1E2b=s12 * eta_v,
                                                                  eta_A1A2=eta_v, eta_E1E2a=eta_v),
                                  [(T_pr, G_pr)], eta_v, nq=10, nr_disk=18, npsi_disk=npsi_s, nth_seg=7, nph_bg=20, use_mx=False)[(T_pr, G_pr)]
            lin_sum = abs(v2) + abs(v1) + abs(v12)
            assert abs(r3) <= lin_sum * 1.01 and abs(r5) <= lin_sum * 1.01
            print(f"    C14={c14g:4.2f} GPa, {lbl:13s}: Sum|indiv|={lin_sum:+.5f} | 3-comp sim={r3:+.5f} | 5-comp sim={r5:+.5f} mW/(K m)")

    # 4g. Full 7-temperature direct 3D BZ table for C14 = 0, 3.25, 5.0 GPa
    print("\n  COMPLETE 7-TEMPERATURE DIRECT 3D BZ TABLE (mW/(K m); All = |E2E2|+|E1E1|+|E1E2b| damped):")
    print(f"  {'Label':>13s} {'T':>4s} {'k_Shr':>8s} | {'Hex_E2d':>8s} {'Hex_All':>8s} | {'3.25_E2d':>8s} {'3.25_All':>8s} | {'5.0_E2c':>8s} {'5.0_E2d':>8s} {'5.0_All':>8s} | {'5_E2/HQ':>7s} {'5_All/HQ':>8s}")
    extra_pts = [
        ("B||c 12T (9K)",  9.0,  3.052e-5, 6.0e8),
        ("B||c 12T(15K)", 15.0,  2.707e-5, 4.0e9),
        ("B||c 12T(30K)", 30.0,  1.990e-5, 8.0e10),
    ]
    for lbl, T_e, eta_e, G_e in extra_pts:
        tg = [(T_e, 0.0), (T_e, G_e)]
        scan_results[(0.0, lbl)] = (kxy_hex_3d(lambda q: A_S6_batch(q, eta_E2E2=eta_e), tg, eta_e),
                                    kxy_hex_3d(lambda q: A_S6_batch(q, eta_E1E1=eta_e), tg, eta_e),
                                    {x: 0.0 for x in tg})
        for c14g in (3.25, 5.0):
            inf = axes_cache[c14g]
            kw_g = dict(nq=10, nr_disk=18, npsi_disk=(32 if c14g <= 3.5 else 24), nth_seg=7, nph_bg=20, use_mx=True)
            scan_results[(c14g, lbl)] = (
                kxy_direct_3d_bz(c14g, inf, lambda q: A_S6_batch(q, eta_E2E2=eta_e), tg, eta_e, **kw_g),
                kxy_direct_3d_bz(c14g, inf, lambda q: A_S6_batch(q, eta_E1E1=eta_e), tg, eta_e, **kw_g),
                kxy_direct_3d_bz(c14g, inf, lambda q: A_S6_batch(q, eta_E1E2b=eta_e), tg, eta_e, **kw_g),
            )

    all_7_rows = [
        ("B||c 12T (2K)",  "2.0K B||c 12T",  2.0,  3.450e-5, 1.8e7),
        ("55deg pk (2K)",  "4.5K 55deg pk",  2.0,  SHRAGAI_PEAK_55DEG_2K, 1.8e7),
        ("55deg 2K@4.5K",  "4.5K 55deg pk",  4.5,  SHRAGAI_PEAK_55DEG_2K, 5.8e7),
        ("B||c 12T (9K)",  "B||c 12T (9K)",  9.0,  3.052e-5, 6.0e8),
        ("B||c 12T(15K)",  "B||c 12T(15K)", 15.0,  2.707e-5, 4.0e9),
        ("B||c 12T(20K)",  "20K B||c 12T",  20.0,  2.388e-5, 1.3e10),
        ("B||c 12T(30K)",  "B||c 12T(30K)", 30.0,  1.990e-5, 8.0e10),
    ]
    for disp_lbl, key_lbl, T_v, eta_v, G_v in all_7_rows:
        k_shr = (eta_v / rho) * (22.87 * T_v**3) * 1e3
        k_hq = kappa_HQ_3D_over_T * T_v * 1e3
        h2, h1, _ = scan_results[(0.0, key_lbl)]
        a2, a1, a12 = scan_results[(3.25, key_lbl)]
        b2, b1, b12 = scan_results[(5.0, key_lbl)]
        h_e2d = h2[(T_v, G_v)]; h_all = abs(h_e2d) + abs(h1[(T_v, G_v)])
        a_e2d = a2[(T_v, G_v)]; a_all = abs(a_e2d) + abs(a1[(T_v, G_v)]) + abs(a12[(T_v, G_v)])
        b_e2c = b2[(T_v, 0.0)]; b_e2d = b2[(T_v, G_v)]; b_all = abs(b_e2d) + abs(b1[(T_v, G_v)]) + abs(b12[(T_v, G_v)])
        print(f"  {disp_lbl:>13s} {T_v:4.1f} {k_shr:+8.5f} | {h_e2d:+8.5f} {h_all:8.5f} | "
              f"{a_e2d:+8.5f} {a_all:8.5f} | {b_e2c:+8.5f} {b_e2d:+8.5f} {b_all:8.5f} | "
              f"{abs(b_e2d)/k_hq*100:6.3f}% {b_all/k_hq*100:7.3f}%")
        if disp_lbl == "55deg pk (2K)":
            print(f"    -> 2.0 K 55deg pk % of k_HQ: E2E2 = {abs(a_e2d)/k_hq*100:.3f}% (3.25) / {abs(b_e2d)/k_hq*100:.3f}% (5.0) / {abs(h_e2d)/k_hq*100:.3f}% (Hex); "
                  f"Sum = {a_all/k_hq*100:.3f}% / {b_all/k_hq*100:.3f}% / {h_all/k_hq*100:.3f}%")
        if T_v <= 4.5:
            assert abs(h_e2d) / k_hq < 0.0045 and abs(a_e2d) / k_hq < 0.0030 and abs(b_e2d) / k_hq < 0.0035
            assert h_all / k_hq < 0.0050 and a_all / k_hq < 0.0045 and b_all / k_hq < 0.0055
    print("  Verified direct 3D BZ integrals across C14 scan, all S_6 components & T=2-30 K  [PASS]\n")


# =============================================================================
# TEST 5: AUDIT OF DHAKAL ET AL. (arXiv:2407.00660v5, DEC 2026) B || a THEORY
# =============================================================================
def test_5_dhakal_audit():
    print("=" * 78)
    print("TEST 5: EXACT AUDIT OF DHAKAL ET AL. (arXiv:2407.00660v5) B || a (T = 2-10 K)")
    print("=" * 78)
    # Exact Dhakal v5 (Dec 18, 2026) relaxed P-31m parameters (a = 6.0577 A, c = 5.7389 A,
    # rho_dh = 3777.0 kg/m^3; hbar*c_{ZA,TA,LA} = 6.6, 11.7, 28.2 meV/rlu) and exact
    # vector-extracted Fig. 8(a) Hall viscosity tensor components at B = 11 T (peak of Fig. 4a):
    eV = 1.602176634e-19
    a_dh, c_dh = 6.0577e-10, 5.7389e-10
    rlu = 4.0 * np.pi / (np.sqrt(3.0) * a_dh)
    cZA = 6.6e-3 * eV / (hbar * rlu)    # 837.21 m/s
    cTA = 11.7e-3 * eV / (hbar * rlu)   # 1484.15 m/s
    cLA = 28.2e-3 * eV / (hbar * rlu)   # 3577.19 m/s
    rho_dh = (2.0 * 207.429e-3 / 6.02214076e23) / (0.5 * np.sqrt(3.0) * a_dh**2 * c_dh)  # 3777.0 kg/m^3
    q_bz_2d = np.sqrt(8.0 * np.pi / (np.sqrt(3.0) * a_dh**2))
    e_yzyy, e_xxyz, e_xzxy, e_xxxy, e_xyyy = 4.675e-4, 2.936e-4, -4.014e-4, 2.141e-4, 2.763e-4
    # Factor-of-2 Lagrangian convention: Dhakal Eq. (B1) has +eta^Dh * eps * eps_dot vs.
    # Shragai Eq. (16) -0.5 * eta^Shr * eps * eps_dot, so eta^Shr_equiv = 2 * eta^Dh!
    # Matching max|eta^Shr_equiv| = 3.450e-5 Pa*s (Shragai 2 K B||c) gives s_shr = 0.03690:
    scale_shr = (0.5 * 3.450e-5) / e_yzyy
    scale_shr_no2 = 3.450e-5 / e_yzyy

    T_dh = np.zeros((3, 3, 3, 3))
    for a, b, d, g, val in [(1, 2, 1, 1, e_yzyy), (0, 0, 1, 2, e_xxyz), (0, 2, 0, 1, e_xzxy),
                            (0, 0, 0, 1, e_xxxy), (0, 1, 1, 1, e_xyyy)]:
        for i, j in set([(a, b), (b, a)]):
            for k, l in set([(d, g), (g, d)]):
                T_dh[i, j, k, l] += val; T_dh[k, l, i, j] -= val

    def A_dh_batch(q, scale=1.0):
        return -np.einsum("abdg,...b,...g->...ad", scale * T_dh, q, q)

    def M_2d_dh_batch(q):
        q = np.asarray(q, dtype=float)
        qx, qy = q[..., 0], q[..., 1]
        q2 = qx * qx + qy * qy
        M = np.zeros(q.shape[:-1] + (3, 3), dtype=float)
        M[..., 0, 0] = rho_dh * (cTA**2 * q2 + (cLA**2 - cTA**2) * qx * qx)
        M[..., 1, 1] = rho_dh * (cTA**2 * q2 + (cLA**2 - cTA**2) * qy * qy)
        m01 = rho_dh * (cLA**2 - cTA**2) * qx * qy
        M[..., 0, 1] = M[..., 1, 0] = m01
        M[..., 2, 2] = rho_dh * cZA**2 * q2
        return M

    # 5a. Verify exact match with Dhakal Eqs. (B21)-(B23) and factor-of-2 Lagrangian convention
    th0, qm0 = 0.73, 1.0e9
    A2 = A_dh_batch(np.array([qm0 * np.cos(th0), qm0 * np.sin(th0), 0.0]), 1.0)
    eZA = np.array([0., 0., 1.], dtype=complex)
    eTA = np.array([-1j * np.sin(th0), 1j * np.cos(th0), 0.], dtype=complex)
    eLA = np.array([1j * np.cos(th0), 1j * np.sin(th0), 0.], dtype=complex)
    c, s = np.cos(th0), np.sin(th0)
    b21 = (1j / (rho_dh * np.sqrt(cZA * cTA))) * qm0 * (e_xzxy * c**3 - (-e_yzyy + e_xzxy - e_xxyz) * c * s**2)
    b22 = (1j / (rho_dh * np.sqrt(cZA * cLA))) * qm0 * ((2 * e_xzxy - e_xxyz) * c**2 * s - (-e_yzyy) * s**3)
    b23 = (1.0 / (rho_dh * np.sqrt(cTA * cLA))) * qm0 * (-e_xxxy * c**2 - e_xyyy * s**2)
    assert abs(-(eZA.conj() @ A2 @ eTA) / (rho_dh * np.sqrt(cZA * cTA) * qm0) / b21 - 1.0) < 1e-12
    assert abs(-(eZA.conj() @ A2 @ eLA) / (rho_dh * np.sqrt(cZA * cLA) * qm0) / b22 - 1.0) < 1e-12
    assert abs(-(eTA.conj() @ A2 @ eLA) / (rho_dh * np.sqrt(cTA * cLA) * qm0) / b23 - 1.0) < 1e-12
    print(f"  Tensor A_dh (Fig. 8a B=11 T, rho_dh={rho_dh:.1f} kg/m^3) reproduces Eqs. (B21)-(B23) to < 1e-12")
    print(f"  Lagrangian convention eta^Shr_equiv = 2*eta^Dh: max|eta^Shr_equiv| = {2*e_yzyy*1e4:.2f}e-4 Pa*s (scale_shr = {scale_shr:.5f})")

    # 5b. Verify moving-basis omission of O(eta) TA-LA Berry curvature
    g3 = np.diag([1., 1., 1., -1., -1., -1.])
    def H_dh_mov(qx, qy, only_tala=False):
        q = np.hypot(qx, qy); cc, ss = qx / q, qy / q
        ez_t = 0.0 if only_tala else (1j / (rho_dh * np.sqrt(cZA * cTA))) * q * (e_xzxy * cc**3 - (-e_yzyy + e_xzxy - e_xxyz) * cc * ss**2)
        ez_l = 0.0 if only_tala else (1j / (rho_dh * np.sqrt(cZA * cLA))) * q * ((2 * e_xzxy - e_xxyz) * cc**2 * ss - (-e_yzyy) * ss**3)
        et_l = (1.0 / (rho_dh * np.sqrt(cTA * cLA))) * q * (-e_xxxy * cc**2 - e_xyyy * ss**2)
        Nb = np.array([[0., ez_t, ez_l], [ez_t, 0., et_l], [ez_l, -et_l, 0.]], dtype=complex)
        Lam = np.diag([cZA * q, cTA * q, cLA * q])
        Hq = np.block([[Lam + 0.5j * (Lam @ Nb + Nb @ Lam), 0.5j * (Lam @ Nb - Nb @ Lam)],
                       [-0.5j * (Lam @ Nb - Nb @ Lam), Lam - 0.5j * (Lam @ Nb + Nb @ Lam)]])
        return Hq, g3 @ Hq

    def berry_mov(qx, qy, only_tala=False):
        _, H = H_dh_mov(qx, qy, only_tala)
        w, V = eig(H)
        o = np.argsort(w.real); w = w[o].real; V = V[:, o]
        Rs, Ls = [], []
        for i in range(6):
            r = V[:, i]; nrm = np.real(np.vdot(r, g3 @ r))
            r = r / np.sqrt(abs(nrm))
            Rs.append(r); Ls.append((1.0 if nrm > 0 else -1.0) * (g3 @ r).conj())
        Rs, Ls = np.array(Rs), np.array(Ls)
        dk = 1e-5 * np.hypot(qx, qy)
        dHx = (H_dh_mov(qx + dk, qy, only_tala)[1] - H_dh_mov(qx - dk, qy, only_tala)[1]) / (2 * dk)
        dHy = (H_dh_mov(qx, qy + dk, only_tala)[1] - H_dh_mov(qx, qy - dk, only_tala)[1]) / (2 * dk)
        Mx, My = Ls @ dHx @ Rs.T, Ls @ dHy @ Rs.T
        return np.array([-2.0 * np.imag(sum(Mx[n, m] * My[m, n] / (w[n] - w[m])**2 for m in range(6) if m != n)) for n in [3, 4, 5]])

    T_tala = np.zeros((3, 3, 3, 3))
    for k, l in [(0, 1), (1, 0)]:
        T_tala[0, 0, k, l] += e_xxxy; T_tala[k, l, 0, 0] -= e_xxxy
        T_tala[k, l, 1, 1] += e_xyyy; T_tala[1, 1, k, l] -= e_xyyy
    om_mov_tala = berry_mov(0.6e9, 0.8e9, only_tala=True)
    _, om_cart_tala = berry_kubo_3d(np.array([0.6e9, 0.8e9, 0.0]), M_2d_dh_batch,
                                    lambda q: -np.einsum("abdg,...b,...g->...ad", T_tala, q, q), rho_val=rho_dh)
    assert np.max(np.abs(om_mov_tala)) < 1e-35 and abs(om_cart_tala[1]) > 1e-20
    print(f"  Moving-basis gauge omission (pure TA-LA): Dhakal Eq.(21) Om_TA={om_mov_tala[1]:+.2e} vs exact Cartesian Om_TA={om_cart_tala[1]:+.4e}")

    # 5c. Exact dynamical instability threshold of Dhakal linearized Eq. (18) & Eq. (27) tail fraction
    def min_hq_eig(q_r):
        return min(np.min(np.linalg.eigvalsh(H_dh_mov(q_r * rlu * np.cos(th), q_r * rlu * np.sin(th))[0])) / (cZA * q_r * rlu)
                   for th in np.linspace(0.0, np.pi, 36))
    q_instab = brentq(min_hq_eig, 0.3, 0.7, xtol=1e-4)
    q_K = 1.0 / np.sqrt(3.0)
    q_bz_rlu = q_bz_2d / rlu
    max_im_qK = max(np.max(np.abs(np.imag(eig(H_dh_mov(q_K * rlu * np.cos(th), q_K * rlu * np.sin(th))[1])[0]))) / (cZA * q_K * rlu)
                    for th in np.linspace(0.0, np.pi, 36))
    I_inf = quad(lambda x: x**2 * float(c2_fast(x)), 0.0, 55.0)[0]
    tail_instab_10K = 1.0 - quad(lambda x: x**2 * float(c2_fast(x)), 0.0, hbar * cZA * (q_instab * rlu) / (kB * 10.0))[0] / I_inf
    tail_bz_10K = 1.0 - quad(lambda x: x**2 * float(c2_fast(x)), 0.0, hbar * cZA * q_bz_2d / (kB * 10.0))[0] / I_inf
    assert q_bz_rlu < q_instab < q_K and max_im_qK > 0.30 and tail_instab_10K > 0.45
    print(f"  Dhakal Eq.(18) Bogoliubov instability: q_instab = {q_instab:.3f} rlu < q_K = {q_K:.3f} rlu (max |Im w|/(cZA q) = {max_im_qK:.3f} at q_K)")
    print(f"    Eq.(27) 10 K ZA tail: {tail_bz_10K:.1%} outside circular 2D BZ ({q_bz_rlu:.3f} rlu), {tail_instab_10K:.1%} in unstable q > {q_instab:.3f} rlu")

    # 5d. Complete T = 2.0, 3.0, 4.0, 4.5, 5.0, 10.0 K comparison (2D & 3D, Full ED & Shragai-matched)
    Ts_eval = [2.0, 3.0, 4.0, 4.5, 5.0, 10.0]
    q_sm = 0.01 * rlu
    ths_m = np.linspace(0.0, 2.0 * np.pi, 36, endpoint=False)
    Om_th_int = sum((2.0 * np.pi / len(ths_m)) * (berry_mov(q_sm * np.cos(th), q_sm * np.sin(th)) / q_sm) * (rlu**3) for th in ths_m)
    pref_27 = (3.0 / (2.0 * np.pi**3)) * I_inf
    assert abs(pref_27 - 2.00655) < 1e-4
    cs = [cZA, cTA, cLA]
    # Verify Eq.(27) reproduces Dhakal Fig. 4(a) (+0.4378 at 10 K, +0.0547 at 5 K) to < 0.5%!
    v10_chk = sum(-pref_27 * (kB * 10.0 / (hbar * cs[b] * rlu))**3 * Om_th_int[b] for b in range(3))
    assert abs(v10_chk - 0.4378) / 0.4378 < 0.005, f"Eq27(10K)={v10_chk} vs Fig4a 0.4378"
    print(f"  Dhakal Eq.(27) reproduction of Fig. 4(a) at 10 K: {v10_chk:+.5f} vs +0.4378 k_Q (diff={abs(v10_chk-0.4378)/0.4378:.2%})")

    def eval_2d_cart(scale, nq=24, nth=24):
        qs, wqs = np.polynomial.legendre.leggauss(nq)
        q_n, q_w = 0.5 * q_bz_2d * (qs + 1.0), 0.5 * q_bz_2d * wqs
        ths = np.linspace(0.0, np.pi, nth, endpoint=False)
        Q, TH = np.meshgrid(q_n, ths, indexing="ij")
        q_pts = np.stack([Q * np.cos(TH), Q * np.sin(TH), np.zeros_like(Q)], axis=-1).reshape(-1, 3)
        wp, od = berry_kubo_3d_batch(q_pts, M_2d_dh_batch, lambda q: A_dh_batch(q, scale), rho_val=rho_dh)
        jac = (q_w[:, None] * q_n[:, None] * np.full((1, nth), 2.0 * np.pi / nth)).ravel()
        return {T: (-(kB**2 / hbar) * float(np.dot(jac, np.sum(c2_fast(hbar * wp / (kB * T)) * od[0.0], axis=-1))) / (2.0 * np.pi)**2) / kappa_Q_2D
                for T in Ts_eval}

    res_2d_full = eval_2d_cart(1.0, nq=24, nth=24)
    res_2d_full_f = eval_2d_cart(1.0, nq=32, nth=32)
    assert max(abs(res_2d_full[T] - res_2d_full_f[T]) / abs(res_2d_full_f[T]) for T in Ts_eval) < 1e-3
    res_2d_shr = eval_2d_cart(scale_shr, nq=24, nth=24)

    def sh_minus_sv_5(r):
        sh = C66_RU * r * r + C44_RU
        tr = (C11_RU * r * r + C44_RU) + (C44_RU * r * r + C33_RU)
        det = (C11_RU * r * r + C44_RU) * (C44_RU * r * r + C33_RU) - (C13_RU + C44_RU)**2 * r * r
        return sh - 0.5 * (tr - np.sqrt(tr * tr - 4.0 * det))
    th_ring = np.arctan(brentq(sh_minus_sv_5, 0.1, 2.0))

    q_chk = np.array([0.4e9, 0.3e9, 0.7e9])
    _, o_p = berry_kubo_3d(q_chk, lambda q: M_trig_batch(q, 0.0), lambda q: A_dh_batch(q, 1.0))
    _, o_inv = berry_kubo_3d(-q_chk, lambda q: M_trig_batch(q, 0.0), lambda q: A_dh_batch(q, 1.0))
    _, o_my = berry_kubo_3d(np.array([0.4e9, -0.3e9, 0.7e9]), lambda q: M_trig_batch(q, 0.0), lambda q: A_dh_batch(q, 1.0))
    assert np.max(np.abs(o_p - o_inv)) / np.max(np.abs(o_p)) < 1e-12
    assert np.max(np.abs(o_p - o_my)) / np.max(np.abs(o_p)) < 1e-12

    q0_r = np.array([np.sin(th_ring), 0.0, np.cos(th_ring)])
    Mxz = np.array([[C11_RU * q0_r[0]**2 + C44_RU * q0_r[2]**2, (C13_RU + C44_RU) * q0_r[0] * q0_r[2]],
                    [(C13_RU + C44_RU) * q0_r[0] * q0_r[2], C44_RU * q0_r[0]**2 + C33_RU * q0_r[2]**2]])
    _, Uxz = np.linalg.eigh(Mxz)
    sv_r, sv_z = Uxz[:, 0]
    def ring_gap(ph):
        cc, ss = np.cos(ph), np.sin(ph)
        qh = np.array([np.sin(th_ring) * cc, np.sin(th_ring) * ss, np.cos(th_ring)])
        return float(np.array([-ss, cc, 0.0]) @ A_dh_batch(qh, 1.0) @ np.array([sv_r * cc, sv_r * ss, sv_z]))
    pg = np.linspace(0.0, np.pi, 360)
    rg = [ring_gap(p) for p in pg]
    phi_zeros = [brentq(ring_gap, pg[i], pg[i + 1]) for i in range(len(pg) - 1) if rg[i] * rg[i + 1] <= 0]

    def eval_3d_cart(scale, nqs=8, nts=6, nps=6):
        th_edges = sorted([1e-6, 1e-3, 0.01, 0.05, 0.25, th_ring - 0.08, th_ring - 0.015, th_ring - 0.002,
                           th_ring, th_ring + 0.002, th_ring + 0.015, th_ring + 0.08, th_corner_RU, np.pi / 2.0 - 1e-4])
        ts, wts = np.polynomial.legendre.leggauss(nts)
        ths = np.concatenate([0.5 * (b - a) * ts + 0.5 * (a + b) for a, b in zip(th_edges[:-1], th_edges[1:])])
        wths = np.concatenate([0.5 * (b - a) * wts for a, b in zip(th_edges[:-1], th_edges[1:])])
        ph_edges = sorted([0.0] + [z - d for z in phi_zeros for d in (0.04, 0.005, 0.0, -0.005, -0.04)] + [np.pi])
        ps, wps = np.polynomial.legendre.leggauss(nps)
        phis = np.concatenate([0.5 * (b - a) * ps + 0.5 * (a + b) for a, b in zip(ph_edges[:-1], ph_edges[1:])])
        wphis = np.concatenate([0.5 * (b - a) * wps for a, b in zip(ph_edges[:-1], ph_edges[1:])])
        qs, wqs = np.polynomial.legendre.leggauss(nqs)
        out = {T: 0.0 for T in Ts_eval}
        for th, wth in zip(ths, wths):
            cth, sth = np.cos(th), np.sin(th)
            qmax = min(qz_max_RU / cth, qp_max_RU / sth)
            qedges = [0.0, 0.08 * qmax, 0.25 * qmax, qmax]
            qn = np.concatenate([0.5 * (b - a) * qs + 0.5 * (a + b) for a, b in zip(qedges[:-1], qedges[1:])])
            qw = np.concatenate([0.5 * (b - a) * wqs for a, b in zip(qedges[:-1], qedges[1:])])
            Q, PH = np.meshgrid(qn, phis, indexing="ij")
            q_pts = np.stack([Q * sth * np.cos(PH), Q * sth * np.sin(PH), Q * cth], axis=-1).reshape(-1, 3)
            wp, od = berry_kubo_3d_batch(q_pts, lambda q: M_trig_batch(q, 0.0), lambda q: A_dh_batch(q, scale))
            jac = (4.0 * (qw * qn**2)[:, None] * wth * sth * wphis[None, :]).ravel()
            for T in Ts_eval:
                out[T] += float(np.dot(jac, np.sum(c2_fast(hbar * wp / (kB * T)) * od[0.0], axis=-1)))
        return {T: (-(kB**2 * T / hbar) * out[T] / (2.0 * np.pi)**3 * d_layer / T) / kappa_Q_2D for T in Ts_eval}

    res_3d_full_c = eval_3d_cart(1.0, nqs=6, nts=5, nps=4)
    res_3d_full = eval_3d_cart(1.0, nqs=8, nts=6, nps=6)
    max_conv_3d = max(abs(res_3d_full[T] - res_3d_full_c[T]) / abs(res_3d_full[T]) for T in Ts_eval)
    assert max_conv_3d < 0.015
    res_3d_shr = eval_3d_cart(scale_shr, nqs=8, nts=6, nps=6)
    res_3d_shr_no2 = eval_3d_cart(scale_shr_no2, nqs=8, nts=6, nps=6)
    print(f"  3D planar convergence (coarse vs fine across 2-10 K): max rel diff = {max_conv_3d:.2%}")
    print(f"  3D Shragai-scale check without 2x factor (scale={scale_shr_no2:.5f}): 2K={abs(res_3d_shr_no2[2.0])/0.5*100:.3f}%, 4.5K={abs(res_3d_shr_no2[4.5])/0.5*100:.3f}%, 10K={abs(res_3d_shr_no2[10.0])/0.5*100:.3f}% of k_HQ")

    print(f"\n  {'T(K)':>4s} | {'Eq27(inf)':>9s} {'Eq27(BZ)':>9s} | {'2D_Full':>9s} {'(%HQ)':>7s} | {'2D_Shr':>9s} {'(%HQ)':>7s} | {'3D_Full':>9s} {'(%HQ)':>7s} | {'3D_Shr':>9s} {'(%HQ)':>7s}")
    for T in Ts_eval:
        v_inf = sum(-pref_27 * (kB * T / (hbar * cs[b] * rlu))**3 * Om_th_int[b] for b in range(3))
        v_bz = sum(-(3.0 / (2.0 * np.pi**3)) * quad(lambda x: x**2 * float(c2_fast(x)), 0.0,
                   min(hbar * cs[b] * q_bz_2d / (kB * T), 50.0))[0] * (kB * T / (hbar * cs[b] * rlu))**3 * Om_th_int[b] for b in range(3))
        print(f"  {T:4.1f} | {v_inf:+9.5f} {v_bz:+9.5f} | "
              f"{res_2d_full[T]:+9.5f} {abs(res_2d_full[T])/0.5*100:6.2f}% | "
              f"{res_2d_shr[T]:+9.5f} {abs(res_2d_shr[T])/0.5*100:6.3f}% | "
              f"{res_3d_full[T]:+9.5f} {abs(res_3d_full[T])/0.5*100:6.3f}% | "
              f"{res_3d_shr[T]:+9.5f} {abs(res_3d_shr[T])/0.5*100:6.3f}%")

    # Explicit multi-temperature regime assertions
    for T in Ts_eval:
        assert abs(res_3d_shr[T]) / 0.5 < 0.005, f"3D Shragai failed <0.5% at T={T}"
        assert abs(res_3d_shr_no2[T]) / 0.5 < 0.005, f"3D Shragai (no 2x) failed <0.5% at T={T}"
    for T in [2.0, 3.0, 4.0, 4.5, 5.0]:
        assert abs(res_2d_shr[T]) / 0.5 < 0.005, f"2D Shragai failed <0.5% at T={T}"
    assert abs(res_2d_shr[10.0]) / 0.5 > 0.005
    assert abs(res_3d_full[2.0]) / 0.5 < 0.005
    assert abs(res_3d_full[3.0]) / 0.5 > 0.005
    assert 0.010 < abs(res_3d_full[4.5]) / 0.5 < 0.013
    assert 0.013 < abs(res_3d_full[5.0]) / 0.5 < 0.016
    assert abs(res_2d_full[2.0]) / 0.5 > 0.035 and abs(res_2d_full[4.5]) / 0.5 > 0.075
    print("  Verified exact temperature/scale/dimensionality boundaries for planar B||a  [PASS]\n")


# =============================================================================
# TEST 6: GENERALIZED COEXISTING BULK + CHIRAL EDGE BEM (HALASZ 2025 / PRL 2026)
# =============================================================================
def test_6_coexisting_bem():
    print("=" * 78)
    print("TEST 6: GENERALIZED COEXISTING BULK + CHIRAL EDGE BEM & 2-GEOMETRY SEPARATION")
    print("=" * 78)

    def smooth_clover(rho_cut, n_tot):
        phis = np.linspace(0.0, 2.0 * np.pi, n_tot, endpoint=False)
        rs = 0.5 * (rho_cut + (1.0 - rho_cut) * (np.cos(2.0 * phis)**2)**2)
        return np.column_stack([rs * np.cos(phis), rs * np.sin(phis)])

    def solve_bem(pts, kxx, kxy_bulk, k_edge, ell):
        N = len(pts)
        p_next = np.roll(pts, -1, axis=0)
        mid = 0.5 * (pts + p_next)
        diff = p_next - pts
        d = np.linalg.norm(diff, axis=1)

        # Vectorized BEM Green's matrix assembly (mathematically identical to scalar loop)
        v1 = pts[None, :, :] - mid[:, None, :]
        v2 = p_next[None, :, :] - mid[:, None, :]
        cross = v1[:, :, 0] * v2[:, :, 1] - v1[:, :, 1] * v2[:, :, 0]
        dot = v1[:, :, 0] * v2[:, :, 0] + v1[:, :, 1] * v2[:, :, 1]
        dG = np.arctan2(cross, dot) / (2.0 * np.pi)
        g1 = mid[None, :, :] - (0.5 / np.sqrt(3.0)) * diff[None, :, :] - mid[:, None, :]
        g2 = mid[None, :, :] + (0.5 / np.sqrt(3.0)) * diff[None, :, :] - mid[:, None, :]
        r1 = np.hypot(g1[:, :, 0], g1[:, :, 1])
        r2 = np.hypot(g2[:, :, 0], g2[:, :, 1])
        G = (d[None, :] / (4.0 * np.pi)) * (np.log(np.maximum(r1, 1e-300)) + np.log(np.maximum(r2, 1e-300)))
        idx_diag = np.arange(N)
        G[idx_diag, idx_diag] = (d / (2.0 * np.pi)) * (np.log(d / 2.0) - 1.0)
        dG[idx_diag, idx_diag] = -0.5

        D = np.zeros((N, N))
        dm = np.roll(d, 1); dp = np.roll(d, -1)
        D[idx_diag, idx_diag] = 1.0 / (d + dm) - 1.0 / (d + dp)
        D[idx_diag, (idx_diag + 1) % N] = +1.0 / (d + dp)
        D[idx_diag, (idx_diag - 1) % N] = -1.0 / (d + dm)

        ell_s = ell if k_edge >= 0.0 else -ell
        M_edge = k_edge * (D @ np.linalg.inv(np.eye(N) + ell_s * D)) if abs(k_edge) > 0.0 else np.zeros((N, N))
        phis = np.arctan2(mid[:, 1], mid[:, 0])
        rs = np.linalg.norm(mid, axis=1)
        is_bath = (rs > 0.48) & (np.abs(phis) < 0.08)
        is_heat = (rs > 0.48) & (np.abs(np.abs(phis) - np.pi) < 0.08)
        p_val = 1.0 / np.sum(d[is_heat])
        A_sys = np.zeros((2 * N, 2 * N)); b_sys = np.zeros(2 * N)
        A_sys[:N, :N] = dG; A_sys[:N, N:] = -G
        M_bc = kxy_bulk * D + M_edge
        for j in range(N):
            if is_bath[j]:
                A_sys[N + j, j] = 1.0
            else:
                A_sys[N + j, :N] = M_bc[j, :]
                A_sys[N + j, N + j] = kxx
                b_sys[N + j] = p_val if is_heat[j] else 0.0
        Tb = np.linalg.solve(A_sys, b_sys)[:N]
        jA = np.argmin(np.abs(phis - np.pi / 2.0) + (rs < 0.48) * 10.0)
        jB = np.argmin(np.abs(phis + np.pi / 2.0) + (rs < 0.48) * 10.0)
        return Tb[jA], Tb[jB]

    def antisym_Lam(pts, kb, ke, ell):
        Ap, Bp = solve_bem(pts, 1.0, +kb, +ke, ell)
        Am, Bm = solve_bem(pts, 1.0, -kb, -ke, ell)
        return -0.5 * ((Ap - Bp) - (Am - Bm))

    kb_true, ke_true, ell0 = 0.005, 0.005, 0.30
    thetas, Lams_tot = {}, {}
    for rho_c in [1.0, 0.20, 0.10]:
        pts120 = smooth_clover(rho_c, 120)
        pts200 = smooth_clover(rho_c, 200)
        Lb_200 = antisym_Lam(pts200, kb_true, 0.0, ell0)
        Le_120 = antisym_Lam(pts120, 0.0, ke_true, ell0)
        Le_200 = antisym_Lam(pts200, 0.0, ke_true, ell0)
        Lt_200 = antisym_Lam(pts200, kb_true, ke_true, ell0)
        conv_e = abs(Le_200 - Le_120) / abs(Le_200)
        add_err = abs(Lt_200 - (Lb_200 + Le_200)) / abs(Lt_200)
        assert conv_e < 0.01 and add_err < 5e-3
        thetas[rho_c] = Le_200 / ke_true
        Lams_tot[rho_c] = Lt_200
        print(f"  rho={rho_c:4.2f}: Lam_bulk/kb={Lb_200/kb_true:.5f} | theta(ell=0.3D)={thetas[rho_c]:.4f} (N=120->200 err={conv_e:.2e}) | add_err={add_err:.2e}")

    th1, th2 = thetas[1.0], thetas[0.10]
    L1, L2 = Lams_tot[1.0], Lams_tot[0.10]
    ke_rec = (L2 - L1) / (th2 - th1)
    kb_rec = (th2 * L1 - th1 * L2) / (th2 - th1)
    err_ke = abs(ke_rec - ke_true) / ke_true
    err_kb = abs(kb_rec - kb_true) / kb_true
    assert err_ke < 0.025 and err_kb < 0.025
    print(f"  2-geometry algebraic recovery (rho=1.0 vs 0.10): ke_rec={ke_rec:.5f} (err={err_ke:.2%}), kb_rec={kb_rec:.5f} (err={err_kb:.2%})  [PASS]\n")


# =============================================================================
# TEST 7: 2D P1 FEM KNUDSEN PHONON BOUNDARY-SCATTERING AUDIT (PRL 136, 226301)
# =============================================================================
def test_7_knudsen_fem():
    print("=" * 78)
    print("TEST 7: 2D P1 FEM KNUDSEN BOUNDARY-SCATTERING AUDIT IN FIB CONSTRICTION")
    print("=" * 78)

    J_sk = np.array([[0.0, 1.0], [-1.0, 0.0]])
    splits = [
        (np.array([[-1., -1.], [1., 0.], [0., 1.]]), [0, 1, 2]),
        (np.array([[1., 1.], [-1., 0.], [0., -1.]]), [3, 2, 1]),
        (np.array([[-1., 0.], [1., -1.], [0., 1.]]), [0, 1, 3]),
        (np.array([[0., -1.], [1., 0.], [-1., 1.]]), [0, 3, 2]),
    ]
    A_sym = np.zeros((4, 4)); A_skew = np.zeros((4, 4))
    for g, idx in splits:
        for a in range(3):
            for b in range(3):
                A_sym[idx[a], idx[b]] += 0.25 * np.dot(g[a], g[b])
                A_skew[idx[a], idx[b]] += 0.25 * (g[a] @ J_sk @ g[b])

    def build_mask(N, rho_cut):
        xs = (np.arange(N) + 0.5) / N - 0.5
        X, Y = np.meshgrid(xs, xs, indexing="ij")
        mask = np.ones((N, N), dtype=bool)
        if rho_cut < 0.999:
            r = np.hypot(X, Y)
            d_diag = np.abs(np.abs(X) - np.abs(Y)) / np.sqrt(2.0)
            r_neck = 0.5 * rho_cut
            w_w = np.maximum(1.5 / N, (r - r_neck) * np.tan(np.radians(15.0)))
            mask[(r > r_neck) & (d_diag < w_w)] = False
        return mask

    def solve_fem(mask, kxx_f, kxy_f, N):
        na = np.zeros((N + 1, N + 1), dtype=bool)
        na[:-1, :-1] |= mask; na[1:, :-1] |= mask; na[:-1, 1:] |= mask; na[1:, 1:] |= mask
        nid = -np.ones((N + 1, N + 1), dtype=int)
        coords = np.argwhere(na)
        ndof = len(coords)
        nid[coords[:, 0], coords[:, 1]] = np.arange(ndof)
        ci, cj = np.where(mask)
        nc = np.stack([nid[ci, cj], nid[ci + 1, cj], nid[ci, cj + 1], nid[ci + 1, cj + 1]], axis=1)
        kx_c, ky_c = kxx_f[ci, cj], kxy_f[ci, cj]
        rows, cols, vals = [], [], []
        for a in range(4):
            for b in range(4):
                rows.append(nc[:, a]); cols.append(nc[:, b])
                vals.append(kx_c * A_sym[a, b] + ky_c * A_skew[a, b])
        A_m = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(ndof, ndof)).tolil()
        ys = np.arange(N + 1) / N - 0.5
        rhs = np.zeros(ndof)
        h_nodes = [nid[0, iy] for iy in range(N + 1) if nid[0, iy] >= 0 and abs(ys[iy]) <= 0.12]
        b_nodes = [nid[N, iy] for iy in range(N + 1) if nid[N, iy] >= 0 and abs(ys[iy]) <= 0.12]
        wh = np.ones(len(h_nodes)); wh[0] = 0.5; wh[-1] = 0.5; wh /= np.sum(wh)
        for ii, w in zip(h_nodes, wh):
            rhs[ii] = w
        for ii in b_nodes:
            A_m.rows[ii] = [ii]; A_m.data[ii] = [1.0]; rhs[ii] = 0.0
        T_sol = spsolve(A_m.tocsr(), rhs)
        Tg = np.full((N + 1, N + 1), np.nan)
        Tg[coords[:, 0], coords[:, 1]] = T_sol
        return Tg

    N = 100; l_D = 0.05; kxy0 = 0.01; lam0 = kxy0 / (1.0 + kxy0**2)
    print(f"  Knudsen audit (l_bulk/D = {l_D}, N = {N}):")
    print(f"  {'rho':>5s} {'kxx_eff':>8s} | {'lam(t^0)':>8s} {'kxy(t^0)':>8s} | {'lam(t^1)':>8s} {'kxy(t^1)':>8s} | {'lam(t^2)':>8s} {'kxy(t^2)':>8s}")
    res_tbl = {}
    for rho_c in [1.0, 0.5, 0.2, 0.10, 0.06]:
        mask = build_mask(N, rho_c)
        T0_u = solve_fem(mask, np.ones((N, N)), np.zeros((N, N)), N)
        iL, iR = int(0.15 * N), int(0.85 * N)
        chi = T0_u[iL, N // 2] - T0_u[iR, N // 2]
        dist = distance_transform_edt(np.pad(mask, 1, constant_values=False))[1:-1, 1:-1] / N
        lr = 1.0 / (1.0 + l_D / np.maximum(2.0 * dist, 0.5 / N))
        T0 = solve_fem(mask, lr, np.zeros((N, N)), N)
        kxx_eff = chi / (T0[iL, N // 2] - T0[iR, N // 2])
        row = []
        for pw in [0, 1, 2]:
            Tp = solve_fem(mask, lr, +kxy0 * (lr**pw), N)
            Tm = solve_fem(mask, lr, -kxy0 * (lr**pw), N)
            Lam = 0.5 * ((Tp[N // 2, 0] - Tp[N // 2, N]) - (Tm[N // 2, 0] - Tm[N // 2, N]))
            row.append((Lam / lam0, (kxx_eff**2) * Lam / kxy0))
        res_tbl[rho_c] = (kxx_eff, row)
        print(f"  {rho_c:5.2f} {kxx_eff:8.4f} | {row[0][0]:8.3f} {row[0][1]:8.4f} | {row[1][0]:8.3f} {row[1][1]:8.4f} | {row[2][0]:8.3f} {row[2][1]:8.4f}")

    kxy_t0_mesh = []
    for Nm in [60, 100, 140]:
        mm = build_mask(Nm, 0.10)
        Tu = solve_fem(mm, np.ones((Nm, Nm)), np.zeros((Nm, Nm)), Nm)
        iL, iR = int(0.15 * Nm), int(0.85 * Nm)
        chi_m = Tu[iL, Nm // 2] - Tu[iR, Nm // 2]
        dm = distance_transform_edt(np.pad(mm, 1, constant_values=False))[1:-1, 1:-1] / Nm
        lrm = 1.0 / (1.0 + l_D / np.maximum(2.0 * dm, 0.5 / Nm))
        Tm0 = solve_fem(mm, lrm, np.zeros((Nm, Nm)), Nm)
        kxx_m = chi_m / (Tm0[iL, Nm // 2] - Tm0[iR, Nm // 2])
        Tp = solve_fem(mm, lrm, +kxy0 * np.ones((Nm, Nm)), Nm)
        Tm = solve_fem(mm, lrm, -kxy0 * np.ones((Nm, Nm)), Nm)
        Lm = 0.5 * ((Tp[Nm // 2, 0] - Tp[Nm // 2, Nm]) - (Tm[Nm // 2, 0] - Tm[Nm // 2, Nm]))
        kxy_t0_mesh.append((kxx_m**2) * Lm / kxy0)
    err_mesh = abs(kxy_t0_mesh[2] - kxy_t0_mesh[1]) / kxy_t0_mesh[2]
    assert err_mesh < 0.02
    print(f"  FEM mesh convergence (rho=0.10, tau^0 kxy_eff): N=60:{kxy_t0_mesh[0]:.4f}, N=100:{kxy_t0_mesh[1]:.4f}, N=140:{kxy_t0_mesh[2]:.4f} (100->140 err={err_mesh:.2%})")

    rat_lam_t0 = res_tbl[0.06][1][0][0] / res_tbl[1.0][1][0][0]
    rat_kxy_t0 = res_tbl[0.06][1][0][1] / res_tbl[1.0][1][0][1]
    rat_kxy_t1 = res_tbl[0.06][1][1][1] / res_tbl[1.0][1][1][1]
    rat_kxy_t2 = res_tbl[0.06][1][2][1] / res_tbl[1.0][1][2][1]
    assert rat_lam_t0 > 4.0 and 0.9 < rat_kxy_t0 < 1.25
    assert rat_kxy_t1 < 0.65 and rat_kxy_t2 < 0.35
    print(f"  Ratio (rho=0.06 / rho=1.00): lam(t^0)={rat_lam_t0:.2f}x | kxy_eff(t^0)={rat_kxy_t0:.2f}x, kxy_eff(t^1)={rat_kxy_t1:.2f}x, kxy_eff(t^2)={rat_kxy_t2:.2f}x  [PASS]\n")


if __name__ == "__main__":
    t0 = time.time()
    test_1_sign_calibration()
    test_2_isotropic_and_s6_symmetry()
    test_3_bastin_damping()
    test_4_anisotropic_direct_3d()
    test_5_dhakal_audit()
    test_6_coexisting_bem()
    test_7_knudsen_fem()
    dt = time.time() - t0
    print("=" * 78)
    print(f"ALL 7 VERIFICATION MODULES PASSED CLEANLY IN {dt:.1f} SECONDS!")
    print("=" * 78)
