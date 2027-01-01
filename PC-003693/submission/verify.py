#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-003693:
"Bootstrap determination of isotensor (I = 2) and spin-3 pion partial waves
and the D2 scattering length from UV QCD inputs"

Dependencies: Python 3 standard library, numpy, and scipy ONLY (no network,
no external conic solvers).

Verifies:
  Suite 1: Perturbative QCD spectral densities (analytic + RAMBO 4-body MC),
           4x4 Dirac-matrix Fierz exchange check for D2, Cauchy-Schwarz optimality
           of O_D2^{AA} over O_D2^{LL+RR}, F1 BL prefactor (C_2(Nc)=Nc*C_F) &
           rho_3(1690) FESR saturation, and S2 Omnes repulsion logarithm.
  Suite 2: Froissart-Gribov threshold cancellation identity & exact dispersion
           relation check on single/double-spectral basis vectors, 1-loop ChPT
           lbar_1,2,3 inversion, Weinberg tree-level check, and 3-loop S0/P1 FESRs.
  Suite 3: Pre-Watsonian convex feasible bounds (BASE vs FULL at echi=2e-3),
           confirming 0% raw polytope narrowing prior to Watsonian saturation.
  Suite 4: 18-run 6-channel (FULL) vs 3-channel (BASE_sat) GTB comparison with
           unitarity saturation kept on non-form-factor partial waves (include_rest_pw=True,
           per Eq. 2.29 of arXiv:2403.10772) across w_el in {0, 40, 80},
           echi in {2, 4, 8}e-3, single-channel ablations (+S2, +F1), operator/matching
           controls (S2 env-only, D2 LLRR), 3-seed spreads, and low-spin FG breakdown.
"""

import os
# Pin 1 BLAS thread per worker process to prevent OpenBLAS spin-wait thrashing
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import time
import math
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from numpy.polynomial.legendre import leggauss, legval
from scipy.linalg import cho_factor, cho_solve, lu_factor, lu_solve
from scipy.integrate import quad
from scipy.special import zeta
from math import factorial, comb


# =============================================================================
# PART A: PURE NUMPY/SCIPY SYMMETRIC-CONE IPM SOLVER
# =============================================================================
"""
Pure numpy/scipy Primal-Dual Mehrotra Predictor-Corrector Interior-Point Solver
for mixed symmetric cones:
    min  c^T x
    s.t. E x = e
         A x + s = b,   s in K = R_+^{m_L} x prod_i Q^{d_i} x (H_+^3)^{m_S}

where:
  - R_+^{m_L} is the nonnegative orthant,
  - Q^{d_i} = {(t, u) : t >= ||u||_2} are second-order cones,
  - H_+^3 are 3x3 complex Hermitian positive semidefinite matrices, represented
    isometrically in R^9 via svec(H) = [H00, H11, H22, sqrt2*Re(H01), sqrt2*Im(H01),
    sqrt2*Re(H02), sqrt2*Im(H02), sqrt2*Re(H12), sqrt2*Im(H12)].

All cone operations (Nesterov-Todd scaling, Jordan products, step-to-boundary)
are fully vectorized in numpy and LAPACK via scipy.linalg.
"""

import scipy.linalg as la

SQRT2 = np.sqrt(2.0)
INV_SQRT2 = 1.0 / SQRT2


# =============================================================================
# Isometric svec <-> 3x3 Hermitian matrix conversions (vectorized over batch K)
# =============================================================================

def svec_to_herm3(v):
    """v: (..., 9) real -> H: (..., 3, 3) complex Hermitian."""
    H = np.zeros(v.shape[:-1] + (3, 3), dtype=np.complex128)
    H[..., 0, 0] = v[..., 0]
    H[..., 1, 1] = v[..., 1]
    H[..., 2, 2] = v[..., 2]
    h01 = (v[..., 3] + 1j * v[..., 4]) * INV_SQRT2
    h02 = (v[..., 5] + 1j * v[..., 6]) * INV_SQRT2
    h12 = (v[..., 7] + 1j * v[..., 8]) * INV_SQRT2
    H[..., 0, 1] = h01
    H[..., 1, 0] = np.conj(h01)
    H[..., 0, 2] = h02
    H[..., 2, 0] = np.conj(h02)
    H[..., 1, 2] = h12
    H[..., 2, 1] = np.conj(h12)
    return H


def herm3_to_svec(H):
    """H: (..., 3, 3) complex Hermitian -> v: (..., 9) real."""
    v = np.empty(H.shape[:-2] + (9,), dtype=np.float64)
    v[..., 0] = H[..., 0, 0].real
    v[..., 1] = H[..., 1, 1].real
    v[..., 2] = H[..., 2, 2].real
    v[..., 3] = SQRT2 * H[..., 0, 1].real
    v[..., 4] = SQRT2 * H[..., 0, 1].imag
    v[..., 5] = SQRT2 * H[..., 0, 2].real
    v[..., 6] = SQRT2 * H[..., 0, 2].imag
    v[..., 7] = SQRT2 * H[..., 1, 2].real
    v[..., 8] = SQRT2 * H[..., 1, 2].imag
    return v


# Precompute 9 orthonormal Hermitian basis matrices E_p (Tr(E_p E_q) = delta_{pq})
_E_BASIS = svec_to_herm3(np.eye(9))  # shape (9, 3, 3)


def herm3_congruence_matrices(M):
    """
    Given batch of 3x3 Hermitian matrices M of shape (K, 3, 3),
    return batch of 9x9 real symmetric matrices T of shape (K, 9, 9) representing
    the linear map X -> M X M in svec coordinates:
        T[k, p, q] = Re Tr(E_p M_k E_q M_k).
    """
    M_E = np.einsum('kij,qjl->kqil', M, _E_BASIS)
    MEM = np.einsum('kqil,klj->kqij', M_E, M)
    T = np.einsum('pij,kqij->kpq', np.conj(_E_BASIS), MEM).real
    return 0.5 * (T + np.swapaxes(T, -1, -2))


def herm3_sqrt_congruence(G):
    """
    Given batch of 3x3 complex matrices G of shape (K, 3, 3) with G @ G^dag = Winv,
    return batch of 9x9 real matrices R of shape (K, 9, 9) representing X -> G^dag X G
    in svec coordinates, so that R^T @ R = T (congruence of Winv) EXACTLY without Cholesky!
    """
    Gd = np.swapaxes(np.conj(G), -1, -2)
    Gd_E = np.einsum('kij,qjl->kqil', Gd, _E_BASIS)
    GdEG = np.einsum('kqil,klj->kqij', Gd_E, G)
    # R[k, p, q] = Re Tr(E_p @ GdEG_q)
    return np.einsum('pij,kqij->kpq', np.conj(_E_BASIS), GdEG).real


def herm3_nt_scaling(S, Z):
    """
    Vectorized Nesterov-Todd scaling for batch of 3x3 Hermitian PSD matrices S, Z (K, 3, 3).
    Returns:
      Winv: (K, 3, 3) Hermitian PSD such that Winv @ S @ Winv = Z
      W:    (K, 3, 3) Hermitian PSD inverse of Winv
      G:    (K, 3, 3) scaling factor: G @ G^dag = Winv, G^dag @ S @ G = diag(lam)
      Ginv: (K, 3, 3) inverse of G:   Ginv @ Z @ Ginv^dag = diag(lam)
      lam:  (K, 3) positive eigenvalues of (S^{1/2} Z S^{1/2})^{1/2}
    """
    ds, Us = np.linalg.eigh(S)
    ds = np.maximum(ds, 1e-30)
    sq_ds = np.sqrt(ds)
    inv_sq_ds = 1.0 / sq_ds
    S_half = np.einsum('kij,kj,klj->kil', Us, sq_ds, np.conj(Us))
    S_mhalf = np.einsum('kij,kj,klj->kil', Us, inv_sq_ds, np.conj(Us))

    M = S_half @ Z @ S_half
    M = 0.5 * (M + np.swapaxes(np.conj(M), -1, -2))
    dm, Um = np.linalg.eigh(M)
    dm = np.maximum(dm, 1e-30)
    lam = np.sqrt(dm)
    dm_q = np.power(dm, 0.25)
    dm_mq = 1.0 / dm_q

    G = np.einsum('kij,kjl,kl->kil', S_mhalf, Um, dm_q)
    Ginv = np.einsum('ki,kji,kjl->kil', dm_mq, np.conj(Um), S_half)
    Winv = G @ np.swapaxes(np.conj(G), -1, -2)
    Winv = 0.5 * (Winv + np.swapaxes(np.conj(Winv), -1, -2))
    W = np.swapaxes(np.conj(Ginv), -1, -2) @ Ginv
    W = 0.5 * (W + np.swapaxes(np.conj(W), -1, -2))
    return Winv, W, G, Ginv, lam


def herm3_step_to_boundary(S, dS):
    """Maximum alpha > 0 such that S + alpha * dS >= 0 for batch of 3x3 Hermitian matrices."""
    if S.shape[0] == 0:
        return np.inf
    ds, Us = np.linalg.eigh(S)
    ds = np.maximum(ds, 1e-30)
    inv_sq = 1.0 / np.sqrt(ds)
    S_mhalf = np.einsum('kij,kj,klj->kil', Us, inv_sq, np.conj(Us))
    M = S_mhalf @ dS @ S_mhalf
    M = 0.5 * (M + np.swapaxes(np.conj(M), -1, -2))
    eigs = np.linalg.eigvalsh(M)
    min_eig = np.min(eigs)
    if min_eig >= 0.0:
        return np.inf
    return -1.0 / min_eig


# =============================================================================
# Vectorized batch SOC operations for uniform-dimension SOC groups
# =============================================================================

def batch_soc_nt_scaling(S, Z):
    """
    S, Z: (K, d) arrays of SOC variables in int(Q^d).
    Returns beta (K,), Jwb (K, d), vb (K, d), Jvb (K, d), lam (K, d).
    """
    gs = np.sqrt(np.maximum(S[:, 0]**2 - np.sum(S[:, 1:]**2, axis=1), 1e-30))
    gz = np.sqrt(np.maximum(Z[:, 0]**2 - np.sum(Z[:, 1:]**2, axis=1), 1e-30))
    sb = S / gs[:, None]
    zb = Z / gz[:, None]
    Jzb = zb.copy()
    Jzb[:, 1:] *= -1.0
    denom = np.sqrt(np.maximum(2.0 * (np.sum(sb * zb, axis=1) + 1.0), 1e-30))
    wb = (sb + Jzb) / denom[:, None]
    Jwb = wb.copy()
    Jwb[:, 1:] *= -1.0
    vb = wb.copy()
    vb[:, 0] += 1.0
    vb /= np.sqrt(np.maximum(2.0 * (wb[:, 0] + 1.0), 1e-30))[:, None]
    Jvb = vb.copy()
    Jvb[:, 1:] *= -1.0
    beta = np.sqrt(gz / gs)
    JS = S.copy()
    JS[:, 1:] *= -1.0
    dot_Jvb_S = np.sum(Jvb * S, axis=1)
    lam = beta[:, None] * (2.0 * dot_Jvb_S[:, None] * Jvb - JS)
    return beta, Jwb, vb, Jvb, lam


def batch_soc_step_to_boundary(S, dS):
    """S, dS: (K, d) -> scalar min alpha > 0 (overflow-safe via row rescaling)."""
    if S.shape[0] == 0:
        return np.inf
    if not (np.all(np.isfinite(S)) and np.all(np.isfinite(dS))):
        return 0.0
    # Normalize each row of dS by its max abs so A, B, C stay O(1) and never overflow
    s_scale = np.maximum(np.max(np.abs(S), axis=1), 1e-30)
    ds_scale = np.maximum(np.max(np.abs(dS), axis=1), 1e-30)
    Sn = S / s_scale[:, None]
    dSn = dS / ds_scale[:, None]
    ratio = s_scale / ds_scale  # true alpha = alpha_n * ratio

    a_lin_n = np.where(dSn[:, 0] < 0, -Sn[:, 0] / np.where(dSn[:, 0] < 0, dSn[:, 0], -1.0), np.inf)
    C = Sn[:, 0]**2 - np.sum(Sn[:, 1:]**2, axis=1)
    B = Sn[:, 0] * dSn[:, 0] - np.sum(Sn[:, 1:] * dSn[:, 1:], axis=1)
    A = dSn[:, 0]**2 - np.sum(dSn[:, 1:]**2, axis=1)
    disc_raw = B * B - A * C
    disc = np.maximum(disc_raw, 0.0)
    sq_disc = np.sqrt(disc)
    has_root = (A < 0.0) | ((B < 0.0) & (disc_raw > 0.0))
    denom = np.where(has_root, -B + sq_disc, 1.0)
    a_quad_n = np.where(has_root, np.maximum(C, 0.0) / np.maximum(denom, 1e-30), np.inf)
    alpha = np.minimum(a_lin_n, a_quad_n) * ratio
    return float(np.min(alpha))


# =============================================================================
# Main Solver Class
# =============================================================================

class ConicProblem:
    """
    Holds the conic program structure:
        min  c^T x
        s.t. E x = e
             A_L x + s_L = b_L,       s_L >= 0                  (m_L,)
             A_Q[g] x + s_Q[g] = b_Q[g],  s_Q[g] in (Q^{d_g})^{K_g}
             A_S x + s_S = b_S,       s_S in (H_+^3)^{m_S}      (m_S * 9,)
    """
    def __init__(self, n_vars):
        self.n = n_vars
        self.E_list = []
        self.e_list = []
        self.AL_list = []
        self.bL_list = []
        self.soc_groups = {}
        self.AS_list = []
        self.bS_list = []

    def add_eq(self, E, e):
        E = np.atleast_2d(np.asarray(E, dtype=np.float64))
        e = np.atleast_1d(np.asarray(e, dtype=np.float64))
        self.E_list.append(E)
        self.e_list.append(e)

    def add_lin_ineq(self, A, b):
        """A x <= b  <=>  A x + s = b, s >= 0."""
        A = np.atleast_2d(np.asarray(A, dtype=np.float64))
        b = np.atleast_1d(np.asarray(b, dtype=np.float64))
        self.AL_list.append(A)
        self.bL_list.append(b)

    def add_range(self, A, lo, hi):
        """lo <= A x <= hi."""
        A = np.atleast_2d(np.asarray(A, dtype=np.float64))
        lo = np.broadcast_to(np.asarray(lo, dtype=np.float64), (A.shape[0],))
        hi = np.broadcast_to(np.asarray(hi, dtype=np.float64), (A.shape[0],))
        self.add_lin_ineq(A, hi)
        self.add_lin_ineq(-A, -lo)

    def add_soc_batch(self, A_batch, b_batch):
        """Adds K SOC constraints of dimension d: s_k = b_k - A_k x in Q^d."""
        A_batch = np.asarray(A_batch, dtype=np.float64)
        b_batch = np.asarray(b_batch, dtype=np.float64)
        if A_batch.ndim == 2:
            A_batch = A_batch[None, :, :]
            b_batch = b_batch[None, :]
        K, d, n = A_batch.shape
        assert n == self.n and b_batch.shape == (K, d)
        if d not in self.soc_groups:
            self.soc_groups[d] = ([], [])
        self.soc_groups[d][0].append(A_batch)
        self.soc_groups[d][1].append(b_batch)

    def add_norm_bound(self, M, r, rhs=None):
        """||M x - rhs||_2 <= r  (scaled to ||(M/r) x - rhs/r||_2 <= 1 for conditioning)."""
        M = np.atleast_2d(np.asarray(M, dtype=np.float64))
        m, n = M.shape
        assert n == self.n
        r = float(r)
        inv_r = 1.0 / r
        A = np.zeros((1, m + 1, n), dtype=np.float64)
        b = np.zeros((1, m + 1), dtype=np.float64)
        b[0, 0] = 1.0
        A[0, 1:, :] = M * inv_r
        if rhs is not None:
            b[0, 1:] = np.asarray(rhs, dtype=np.float64) * inv_r
        self.add_soc_batch(A, b)

    def add_unitarity_batch(self, A_re, A_im, A_imhh):
        """Adds K unitarity constraints: (A_re x)^2 + (A_im x)^2 <= 2 (A_imhh x)."""
        K, n = A_re.shape
        A = np.empty((K, 4, n), dtype=np.float64)
        b = np.zeros((K, 4), dtype=np.float64)
        b[:, 0] = 1.0
        b[:, 1] = -1.0
        A[:, 0, :] = -A_imhh
        A[:, 1, :] = -A_imhh
        A[:, 2, :] = -SQRT2 * A_re
        A[:, 3, :] = -SQRT2 * A_im
        self.add_soc_batch(A, b)

    def add_disk_bound_batch(self, A_re, A_im, R, b_re=None, b_im=None):
        """Adds K 3D SOCs: (A_re x + b_re)^2 + (A_im x + b_im)^2 <= R^2."""
        K, n = A_re.shape
        R = np.broadcast_to(np.asarray(R, dtype=np.float64), (K,))
        A = np.zeros((K, 3, n), dtype=np.float64)
        b = np.zeros((K, 3), dtype=np.float64)
        b[:, 0] = R
        A[:, 1, :] = -A_re
        A[:, 2, :] = -A_im
        if b_re is not None:
            b[:, 1] = np.asarray(b_re, dtype=np.float64)
        if b_im is not None:
            b[:, 2] = np.asarray(b_im, dtype=np.float64)
        self.add_soc_batch(A, b)

    def add_herm3_sdp_batch(self, A_svec, b_svec):
        """Adds K 3x3 Hermitian PSD constraints: svec_to_herm3(b - A x) >= 0."""
        A_svec = np.asarray(A_svec, dtype=np.float64)
        b_svec = np.asarray(b_svec, dtype=np.float64)
        assert A_svec.ndim == 3 and A_svec.shape[1] == 9 and A_svec.shape[2] == self.n
        self.AS_list.append(A_svec)
        self.bS_list.append(b_svec)

    def add_gtb_sdp3(self, A_reht, A_imht, A_imhh, A_ref, A_imf, A_imfh, A_rho,
                     b_ref=None, b_imf=None, b_rho=None):
        """
        GTB 3x3 Hermitian PSD matrix:
            H = [[ 1,        ht,       F       ],
                 [ ht^*,     2*Imhh,   2*ImFh  ],
                 [ F^*,      2*ImFh,   rho     ]] >= 0
        """
        K, n = A_reht.shape
        A_s = np.zeros((K, 9, n), dtype=np.float64)
        b_s = np.zeros((K, 9), dtype=np.float64)
        b_s[:, 0] = 1.0
        A_s[:, 1, :] = -2.0 * A_imhh
        A_s[:, 2, :] = -A_rho
        A_s[:, 3, :] = -SQRT2 * A_reht
        A_s[:, 4, :] = -SQRT2 * A_imht
        A_s[:, 5, :] = -SQRT2 * A_ref
        A_s[:, 6, :] = -SQRT2 * A_imf
        A_s[:, 7, :] = -2.0 * SQRT2 * A_imfh
        if b_ref is not None:
            b_s[:, 5] = SQRT2 * np.asarray(b_ref, dtype=np.float64)
        if b_imf is not None:
            b_s[:, 6] = SQRT2 * np.asarray(b_imf, dtype=np.float64)
        if b_rho is not None:
            b_s[:, 2] = np.asarray(b_rho, dtype=np.float64)
        self.add_herm3_sdp_batch(A_s, b_s)

    def compile(self):
        """Concatenate blocks into dense arrays ready for repeated fast solves."""
        self.E = np.vstack(self.E_list) if self.E_list else np.zeros((0, self.n))
        self.e = np.concatenate(self.e_list) if self.e_list else np.zeros(0)
        self.p = self.E.shape[0]

        self.AL = np.vstack(self.AL_list) if self.AL_list else np.zeros((0, self.n))
        self.bL = np.concatenate(self.bL_list) if self.bL_list else np.zeros(0)
        self.mL = self.AL.shape[0]

        self.Q_dims = sorted(self.soc_groups.keys())
        self.AQ = {}
        self.bQ = {}
        self.KQ = {}
        for d in self.Q_dims:
            self.AQ[d] = np.concatenate(self.soc_groups[d][0], axis=0)
            self.bQ[d] = np.concatenate(self.soc_groups[d][1], axis=0)
            self.KQ[d] = self.AQ[d].shape[0]

        if self.AS_list:
            self.AS = np.concatenate(self.AS_list, axis=0)
            self.bS = np.concatenate(self.bS_list, axis=0)
        else:
            self.AS = np.zeros((0, 9, self.n))
            self.bS = np.zeros((0, 9))
        self.mS = self.AS.shape[0]

        self.nu = self.mL + sum(self.KQ.values()) + 3 * self.mS
        self._compiled = True
        return self

    def solve(self, c, tol=1e-7, max_iter=60, verbose=False):
        """
        Minimize c^T x subject to compiled constraints using Mehrotra Predictor-Corrector IPM.
        Returns dict with keys: x, obj, status, iters, pinf, dinf, relgap.
        """
        if not getattr(self, '_compiled', False):
            self.compile()

        n, p, mL, mS = self.n, self.p, self.mL, self.mS
        c = np.asarray(c, dtype=np.float64)
        assert c.shape == (n,)

        x = np.zeros(n, dtype=np.float64)
        y = np.zeros(p, dtype=np.float64)

        s0_init = 2.0
        z0_init = 2.0

        sL = np.full(mL, s0_init)
        zL = np.full(mL, z0_init)

        sQ = {}
        zQ = {}
        for d in self.Q_dims:
            K = self.KQ[d]
            sQ[d] = np.zeros((K, d))
            sQ[d][:, 0] = s0_init
            zQ[d] = np.zeros((K, d))
            zQ[d][:, 0] = z0_init

        sS = np.zeros((mS, 9))
        sS[:, 0:3] = s0_init
        zS = np.zeros((mS, 9))
        zS[:, 0:3] = z0_init

        def apply_A(xv):
            rL = self.AL @ xv if mL else np.zeros(0)
            rQ = {d: (self.AQ[d].reshape(-1, n) @ xv).reshape(self.KQ[d], d) for d in self.Q_dims}
            rS = (self.AS.reshape(-1, n) @ xv).reshape(mS, 9) if mS else np.zeros((0, 9))
            return rL, rQ, rS

        def apply_AT(uL, uQ, uS):
            res = self.AL.T @ uL if mL else np.zeros(n)
            for d in self.Q_dims:
                res += self.AQ[d].reshape(-1, n).T @ uQ[d].reshape(-1)
            if mS:
                res += self.AS.reshape(-1, n).T @ uS.reshape(-1)
            return res

        def b_dot(uL, uQ, uS):
            val = float(np.dot(self.bL, uL)) if mL else 0.0
            for d in self.Q_dims:
                val += float(np.sum(self.bQ[d] * uQ[d]))
            if mS:
                val += float(np.sum(self.bS * uS))
            return val

        def s_dot_z(sL_, sQ_, sS_, zL_, zQ_, zS_):
            val = float(np.dot(sL_, zL_)) if mL else 0.0
            for d in self.Q_dims:
                val += float(np.sum(sQ_[d] * zQ_[d]))
            if mS:
                val += float(np.sum(sS_ * zS_))
            return val

        b_norm = max(1.0, np.sqrt(
            (np.sum(self.e**2) if p else 0.0) +
            (np.sum(self.bL**2) if mL else 0.0) +
            sum(np.sum(self.bQ[d]**2) for d in self.Q_dims) +
            (np.sum(self.bS**2) if mS else 0.0)
        ))
        c_norm = max(1.0, np.linalg.norm(c))

        status = "max_iter"
        pinf = dinf = relgap = np.inf
        best_score = np.inf
        best_state = None

        for it in range(max_iter):
            AxL, AxQ, AxS = apply_A(x)
            rp_eq = self.e - (self.E @ x) if p else np.zeros(0)
            rpL = self.bL - AxL - sL
            rpQ = {d: self.bQ[d] - AxQ[d] - sQ[d] for d in self.Q_dims}
            rpS = self.bS - AxS - sS

            ATz = apply_AT(zL, zQ, zS)
            ETy = (self.E.T @ y) if p else np.zeros(n)
            rd = -(c + ATz + ETy)

            p_res = np.sqrt(
                (np.sum(rp_eq**2) if p else 0.0) +
                (np.sum(rpL**2) if mL else 0.0) +
                sum(np.sum(rpQ[d]**2) for d in self.Q_dims) +
                (np.sum(rpS**2) if mS else 0.0)
            )
            d_res = np.linalg.norm(rd)
            pinf = p_res / b_norm
            dinf = d_res / c_norm

            mu = s_dot_z(sL, sQ, sS, zL, zQ, zS) / self.nu
            pobj = float(np.dot(c, x))
            dobj = -(b_dot(zL, zQ, zS) + (float(np.dot(self.e, y)) if p else 0.0))
            gap = abs(pobj - dobj)
            relgap = gap / max(1.0, abs(pobj), abs(dobj))

            if np.isfinite(pinf) and np.isfinite(dinf) and np.isfinite(relgap):
                score = max(pinf, dinf, relgap)
                if score < best_score:
                    best_score = score
                    best_state = (x.copy(), pobj, pinf, dinf, relgap, it + 1)

            if verbose and (it % 5 == 0 or it < 3):
                print(f"  it={it:2d} pobj={pobj:+.6e} dobj={dobj:+.6e} mu={mu:.2e} pinf={pinf:.2e} dinf={dinf:.2e} gap={relgap:.2e}")

            if pinf < tol and dinf < tol and relgap < tol and mu < tol * 10:
                status = "optimal"
                break

            H = np.zeros((n, n), dtype=np.float64)

            if mL:
                wL_inv2 = np.clip(zL / np.maximum(sL, 1e-18), 1e-18, 1e18)
                scaled_AL = self.AL * np.sqrt(wL_inv2)[:, None]
                H += scaled_AL.T @ scaled_AL

            soc_nt = {}
            overflow_flag = False
            for d in self.Q_dims:
                beta, Jwb, vb, Jvb, lam = batch_soc_nt_scaling(sQ[d], zQ[d])
                if not (np.all(np.isfinite(beta)) and np.all(np.isfinite(Jvb)) and np.max(beta) < 1e11):
                    overflow_flag = True
                    break
                soc_nt[d] = (beta, Jwb, vb, Jvb, lam)
                AQd = self.AQ[d]
                Jvb_dot_A = np.einsum('kd,kdn->kn', Jvb, AQd)
                U = 2.0 * Jvb[:, :, None] * Jvb_dot_A[:, None, :] - AQd
                U[:, 1:, :] += 2.0 * AQd[:, 1:, :]
                U *= beta[:, None, None]
                U_flat = U.reshape(-1, n)
                if not np.all(np.isfinite(U_flat)) or np.max(np.abs(U_flat)) > 1e120:
                    overflow_flag = True
                    break
                H += U_flat.T @ U_flat

            if overflow_flag or not np.all(np.isfinite(H)):
                status = "stalled"
                break

            if mS:
                S_mat = svec_to_herm3(sS)
                Z_mat = svec_to_herm3(zS)
                try:
                    Winv, W, G, Ginv, lamS = herm3_nt_scaling(S_mat, Z_mat)
                except la.LinAlgError:
                    status = "stalled"
                    break
                TS = herm3_congruence_matrices(Winv)
                RS = herm3_sqrt_congruence(G)
                U_S = np.einsum('kpq,kqn->kpn', RS, self.AS).reshape(-1, n)
                if not np.all(np.isfinite(U_S)) or np.max(np.abs(U_S)) > 1e120:
                    status = "stalled"
                    break
                H += U_S.T @ U_S

            H_sym = 0.5 * (H + H.T)
            diag_H = np.maximum(np.diag(H_sym), 1.0)
            H_reg = H_sym + np.diag(1e-13 * diag_H)
            try:
                cho_H = la.cho_factor(H_reg, lower=True, check_finite=False)
            except la.LinAlgError:
                for exp in (-11, -9, -7, -5):
                    try:
                        cho_H = la.cho_factor(H_sym + np.diag((10.0**exp) * diag_H), lower=True, check_finite=False)
                        break
                    except la.LinAlgError:
                        continue
                else:
                    status = "linalg_error"
                    break

            def solve_H(rhs):
                sol = la.cho_solve(cho_H, rhs, check_finite=False)
                # 1 step of iterative refinement against unregularized H_sym
                res_r = rhs - H_sym @ sol
                sol += la.cho_solve(cho_H, res_r, check_finite=False)
                return sol

            if p > 0:
                Hinv_ET = solve_H(self.E.T)
                S_eq = 0.5 * (self.E @ Hinv_ET + (self.E @ Hinv_ET).T) + 1e-14 * np.eye(p)
                cho_eq = la.cho_factor(S_eq, lower=True, check_finite=False)

            def solve_kkt(rhs_d, rhs_p_eq, rhs_pL, rhs_pQ, rhs_pS, rhs_cL, rhs_cQ, rhs_cS):
                uL = (np.sqrt(wL_inv2) * rhs_cL - wL_inv2 * rhs_pL) if mL else np.zeros(0)

                uQ = {}
                for d in self.Q_dims:
                    beta, Jwb, vb, Jvb, lam = soc_nt[d]
                    rc = rhs_cQ[d]
                    Jrc = rc.copy(); Jrc[:, 1:] *= -1.0
                    Winv_rc = beta[:, None] * (2.0 * np.sum(Jvb * rc, axis=1)[:, None] * Jvb - Jrc)
                    rp = rhs_pQ[d]
                    Jrp = rp.copy(); Jrp[:, 1:] *= -1.0
                    Winv2_rp = (beta * beta)[:, None] * (2.0 * np.sum(Jwb * rp, axis=1)[:, None] * Jwb - Jrp)
                    uQ[d] = Winv_rc - Winv2_rp

                if mS:
                    rc_mat = svec_to_herm3(rhs_cS)
                    G_rc_Gd = G @ rc_mat @ np.swapaxes(np.conj(G), -1, -2)
                    Winv_rp = np.einsum('kpq,kq->kp', TS, rhs_pS)
                    uS = herm3_to_svec(G_rc_Gd) - Winv_rp
                else:
                    uS = np.zeros((0, 9))

                rhs_x = rhs_d - apply_AT(uL, uQ, uS)

                if p > 0:
                    dx0 = solve_H(rhs_x)
                    dy = la.cho_solve(cho_eq, self.E @ dx0 - rhs_p_eq, check_finite=False)
                    dx = dx0 - Hinv_ET @ dy
                else:
                    dy = np.zeros(0)
                    dx = solve_H(rhs_x)

                AdxL, AdxQ, AdxS = apply_A(dx)
                dsL = rhs_pL - AdxL
                dsQ = {d: rhs_pQ[d] - AdxQ[d] for d in self.Q_dims}
                dsS = rhs_pS - AdxS

                dzL = uL + (wL_inv2 * AdxL if mL else np.zeros(0))
                dzQ = {}
                for d in self.Q_dims:
                    beta, Jwb, vb, Jvb, lam = soc_nt[d]
                    adx = AdxQ[d]
                    Jadx = adx.copy(); Jadx[:, 1:] *= -1.0
                    dzQ[d] = uQ[d] + (beta * beta)[:, None] * (2.0 * np.sum(Jwb * adx, axis=1)[:, None] * Jwb - Jadx)
                if mS:
                    dzS = uS + np.einsum('kpq,kq->kp', TS, AdxS)
                else:
                    dzS = np.zeros((0, 9))

                return dx, dy, dsL, dsQ, dsS, dzL, dzQ, dzS

            rcL_aff = -np.sqrt(sL * zL) if mL else np.zeros(0)
            rcQ_aff = {d: -soc_nt[d][4] for d in self.Q_dims}
            if mS:
                rcS_aff = np.zeros((mS, 9))
                rcS_aff[:, 0:3] = -lamS
            else:
                rcS_aff = np.zeros((0, 9))

            dx_a, dy_a, dsL_a, dsQ_a, dsS_a, dzL_a, dzQ_a, dzS_a = solve_kkt(
                rd, rp_eq, rpL, rpQ, rpS, rcL_aff, rcQ_aff, rcS_aff
            )

            def step_length(dsL_, dsQ_, dsS_, dzL_, dzQ_, dzS_):
                ap = 1.0
                ad = 1.0
                if mL:
                    neg_s = dsL_ < 0
                    if np.any(neg_s):
                        ap = min(ap, float(np.min(-sL[neg_s] / dsL_[neg_s])))
                    neg_z = dzL_ < 0
                    if np.any(neg_z):
                        ad = min(ad, float(np.min(-zL[neg_z] / dzL_[neg_z])))
                for d in self.Q_dims:
                    ap = min(ap, batch_soc_step_to_boundary(sQ[d], dsQ_[d]))
                    ad = min(ad, batch_soc_step_to_boundary(zQ[d], dzQ_[d]))
                if mS:
                    ap = min(ap, herm3_step_to_boundary(S_mat, svec_to_herm3(dsS_)))
                    ad = min(ad, herm3_step_to_boundary(Z_mat, svec_to_herm3(dzS_)))
                return ap, ad

            ap_a, ad_a = step_length(dsL_a, dsQ_a, dsS_a, dzL_a, dzQ_a, dzS_a)
            mu_aff = s_dot_z(
                sL + ap_a * dsL_a,
                {d: sQ[d] + ap_a * dsQ_a[d] for d in self.Q_dims},
                sS + ap_a * dsS_a,
                zL + ad_a * dzL_a,
                {d: zQ[d] + ad_a * dzQ_a[d] for d in self.Q_dims},
                zS + ad_a * dzS_a,
            ) / self.nu
            ratio_mu = float(np.clip(mu_aff / max(mu, 1e-30), 0.0, 1.0))
            sigma = ratio_mu ** 3

            if mL:
                lamL = np.sqrt(sL * zL)
                dsL_hat_a = np.sqrt(wL_inv2) * dsL_a
                dzL_hat_a = dzL_a / np.sqrt(wL_inv2)
                rcL_c = -lamL + (sigma * mu - dsL_hat_a * dzL_hat_a) / lamL
            else:
                rcL_c = np.zeros(0)

            rcQ_c = {}
            for d in self.Q_dims:
                beta, Jwb, vb, Jvb, lam = soc_nt[d]
                ds_a = dsQ_a[d]
                Jds = ds_a.copy(); Jds[:, 1:] *= -1.0
                ds_hat_a = beta[:, None] * (2.0 * np.sum(Jvb * ds_a, axis=1)[:, None] * Jvb - Jds)
                dz_a = dzQ_a[d]
                Jdz = dz_a.copy(); Jdz[:, 1:] *= -1.0
                dz_hat_a = (1.0 / beta)[:, None] * (2.0 * np.sum(vb * dz_a, axis=1)[:, None] * vb - Jdz)
                prod = np.empty_like(ds_hat_a)
                prod[:, 0] = np.sum(ds_hat_a * dz_hat_a, axis=1)
                prod[:, 1:] = ds_hat_a[:, 0:1] * dz_hat_a[:, 1:] + dz_hat_a[:, 0:1] * ds_hat_a[:, 1:]
                r = -prod
                r[:, 0] += sigma * mu
                det = np.maximum(lam[:, 0]**2 - np.sum(lam[:, 1:]**2, axis=1), 1e-30)
                l1r1 = np.sum(lam[:, 1:] * r[:, 1:], axis=1)
                v = np.empty_like(r)
                v[:, 0] = (lam[:, 0] * r[:, 0] - l1r1) / det
                v[:, 1:] = (r[:, 1:] - v[:, 0:1] * lam[:, 1:]) / lam[:, 0:1]
                rcQ_c[d] = -lam + v

            if mS:
                dS_ha = np.swapaxes(np.conj(G), -1, -2) @ svec_to_herm3(dsS_a) @ G
                dZ_ha = Ginv @ svec_to_herm3(dzS_a) @ np.swapaxes(np.conj(Ginv), -1, -2)
                prod_S = 0.5 * (dS_ha @ dZ_ha + dZ_ha @ dS_ha)
                R_S = -prod_S
                R_S[:, 0, 0] += sigma * mu
                R_S[:, 1, 1] += sigma * mu
                R_S[:, 2, 2] += sigma * mu
                denom_lam = 0.5 * (lamS[:, :, None] + lamS[:, None, :])
                V_S = R_S / np.maximum(denom_lam, 1e-30)
                V_S[:, 0, 0] -= lamS[:, 0]
                V_S[:, 1, 1] -= lamS[:, 1]
                V_S[:, 2, 2] -= lamS[:, 2]
                V_S = 0.5 * (V_S + np.swapaxes(np.conj(V_S), -1, -2))
                rcS_c = herm3_to_svec(V_S)
            else:
                rcS_c = np.zeros((0, 9))

            dx, dy, dsL, dsQ, dsS, dzL, dzQ, dzS = solve_kkt(
                rd, rp_eq, rpL, rpQ, rpS, rcL_c, rcQ_c, rcS_c
            )

            ap, ad = step_length(dsL, dsQ, dsS, dzL, dzQ, dzS)
            eta_step = 0.99
            ap = min(1.0, eta_step * ap)
            ad = min(1.0, eta_step * ad)

            x += ap * dx
            if p:
                y += ad * dy
            sL = np.maximum(sL + ap * dsL, 1e-15) if mL else sL
            zL = np.maximum(zL + ad * dzL, 1e-15) if mL else zL
            for d in self.Q_dims:
                sQ[d] += ap * dsQ[d]
                zQ[d] += ad * dzQ[d]
            if mS:
                sS += ap * dsS
                zS += ad * dzS

            if not np.all(np.isfinite(x)):
                status = "nan_error"
                break

            if ap < 1e-12 and ad < 1e-12:
                status = "optimal" if (pinf < 10 * tol and dinf < 10 * tol and relgap < 50 * tol) else "stalled"
                break

        if best_state is not None and status != "optimal":
            bx, bobj, bpinf, bdinf, bgap, bit = best_state
            if bpinf < pinf or not np.isfinite(pinf):
                x, pinf, dinf, relgap = bx, bpinf, bdinf, bgap
        if status != "optimal" and pinf < 10 * tol and dinf < 10 * tol and relgap < 50 * tol:
            status = "optimal"

        return {
            'x': x,
            'obj': float(np.dot(c, x)),
            'status': status,
            'iters': it + 1,
            'pinf': pinf,
            'dinf': dinf,
            'relgap': relgap,
        }

# =============================================================================
# PART B: DISCRETE CONFORMAL-DISK AMPLITUDE BASIS & CHPT LEC EXTRACTOR
# =============================================================================
"""
Pure numpy/scipy Discrete-Basis Matrix Generator for the Gauge Theory Bootstrap.
Implements exact conformal-disk amplitude parameterization (arXiv:2511.11513,
arXiv:2611.16824 App. C), partial-wave projections, rescaled unitarity matrices,
exact analytic threshold scattering-length functionals (a0^0, a0^2, a1^1, a2^0,
a2^2, a3^1), symmetric-point Taylor expansion (c00, c10, c20, c02 -> lambda,
lbar_1, lbar_2, lbar_3), and form-factor / spectral-density bases.
"""



def z_map(nu, nu0=-20.0):
    r"""
    Conformal map from cut plane C \ [4, inf) to unit disk |z| <= 1 centered at nu0.
    For real nu > 4 (upper edge nu + i*0^+), sqrt(4 - (nu+i0)) = -i*sqrt(nu - 4),
    so z(nu + i0) = exp(i * phi) with phi in (0, pi).
    """
    nu = np.asarray(nu, dtype=np.complex128)
    a = np.sqrt(4.0 - nu0)
    # Branch cut on [4, inf): for real nu > 4, 4 - (nu + i0) = -(nu-4) - i0 => sqrt = -i*sqrt(nu-4)
    w = 4.0 - nu
    # Handle real points > 4 explicitly to ensure exact upper-edge branch (-i * sqrt)
    sq = np.sqrt(w)
    on_cut = (np.abs(nu.imag) == 0.0) & (nu.real > 4.0)
    sq = np.where(on_cut, -1j * np.sqrt(np.maximum(nu.real - 4.0, 0.0)), sq)
    return (a - sq) / (a + sq)


def s_from_phi(phi, nu0=-20.0):
    """Inverse map on physical cut: s(phi) = nu0 + (8 - 2*nu0)/(1 + cos(phi))."""
    return nu0 + (8.0 - 2.0 * nu0) / (1.0 + np.cos(phi))


def ds_dphi(phi, nu0=-20.0):
    """Jacobian ds/dphi = (8 - 2*nu0) * sin(phi) / (1 + cos(phi))^2."""
    return (8.0 - 2.0 * nu0) * np.sin(phi) / (1.0 + np.cos(phi))**2


def phi_from_s(s, nu0=-20.0):
    """Angle phi in (0, pi) for physical s > 4."""
    c = (8.0 - 2.0 * nu0) / (s - nu0) - 1.0
    return np.arccos(np.clip(c, -1.0, 1.0))


def Lambda_l(s, ell):
    """Rescaling factor Lambda_ell(s) = ((sqrt(s) - 2) / (sqrt(s) + 2))^(ell/2)."""
    sq = np.sqrt(s)
    return ((sq - 2.0) / (sq + 2.0)) ** (0.5 * ell)


class GTBAmplitudeBasis:
    """
    Precomputes all linear maps from the discrete-basis amplitude vector x to:
      - physical partial waves Reht, Imht, Imhh for I=0,1,2 and ell <= lmax
      - unphysical partial waves at s_unphys in (0, 4)
      - exact analytic scattering lengths a_0^0, a_0^2, a_1^1, a_2^0, a_2^2, a_3^1
      - symmetric-point Taylor coefficients c00, c10, c20, c02, c30, c12
      - arbitrary complex-sheet / real-line evaluation of A(s,t,u) and f_ell^I(s)
    """
    def __init__(self, M=50, nmax=18, l_per_I=6, nu0=-20.0, n_quad=64):
        """
        l_per_I: number of partial waves per isospin sector:
          I=0: ell = 0, 2, ..., 2*(l_per_I-1)
          I=1: ell = 1, 3, ..., 2*(l_per_I-1)+1
          I=2: ell = 0, 2, ..., 2*(l_per_I-1)
        """
        self.M = M
        self.nmax = nmax
        self.l_per_I = l_per_I
        self.nu0 = nu0
        self.n_quad = n_quad

        self.x_dim = 1 + 2 * nmax + nmax * nmax + (nmax * (nmax + 1)) // 2

        # Physical grid on upper half circle
        k = np.arange(1, M + 1, dtype=np.float64)
        self.phi = (k - 0.5) * np.pi / M
        self.dphi = np.pi / M
        self.s_grid = s_from_phi(self.phi, nu0)
        self.ds_dphi_grid = ds_dphi(self.phi, nu0)

        # Quadrature nodes on mu in [-1, 1] and Legendre polynomials P_ell(mu)
        self.mu_q, self.w_q = leggauss(n_quad)
        self.max_ell = 2 * (l_per_I - 1) + 1
        self.P_ell = np.zeros((self.max_ell + 1, n_quad), dtype=np.float64)
        for ell in range(self.max_ell + 1):
            c_leg = np.zeros(ell + 1); c_leg[ell] = 1.0
            self.P_ell[ell] = legval(self.mu_q, c_leg)

        # Precompute index map for upper-triangular rho2 (n <= m, 0-based)
        self.triu_i, self.triu_j = np.triu_indices(nmax)
        self.triu_mult = np.where(self.triu_i == self.triu_j, 1.0, 2.0)

        # Channel list matching gtb_Nc.ipynb sector ordering:
        # sector 0: I=0, ell=0,2,4,...
        # sector 1: I=1, ell=1,3,5,...
        # sector 2: I=2, ell=0,2,4,...
        self.channels = []
        self.ch_index = {}
        idx = 0
        for I in (0, 1, 2):
            for w in range(l_per_I):
                ell = 2 * w + (1 if I == 1 else 0)
                self.channels.append((I, ell))
                self.ch_index[(I, ell)] = idx
                idx += 1

        # Build physical-line partial wave matrices
        self._build_physical_matrices()
        # Build unphysical chiral-matching matrices
        self.s_unphys = np.array([0.5, 1.0, 1.5, 2.0])
        self._build_unphys_matrices()
        # Build exact analytic scattering lengths and symmetric-point Taylor functionals
        self._build_low_energy_functionals()

    def eval_f_matrix(self, s_arr, I_ell_list):
        """
        Compute complex matrix F of shape (len(I_ell_list), len(s_arr), x_dim)
        such that f_ell^I(s) = F[ch, j, :] @ x.
        Works for any s_arr (physical s > 4 on upper cut OR unphysical s in (0, 4)).
        """
        s_arr = np.asarray(s_arr, dtype=np.float64)
        ns = len(s_arr)
        nmax = self.nmax
        ns_q = self.n_quad

        # Phi_n(s): shape (ns, nmax), complex for s > 4, real for s < 4
        zs = z_map(s_arr, self.nu0)
        exps = np.arange(1, nmax + 1)
        Phi_s = zs[:, None] ** exps[None, :]  # (ns, nmax)

        # t(s, mu) = -(s - 4)/2 * (1 - mu), u(s, mu) = -(s - 4)/2 * (1 + mu)
        t_mat = -0.5 * (s_arr[:, None] - 4.0) * (1.0 - self.mu_q[None, :])  # (ns, nq)
        u_mat = -0.5 * (s_arr[:, None] - 4.0) * (1.0 + self.mu_q[None, :])  # (ns, nq)
        zt = z_map(t_mat, self.nu0).real  # strictly real for all s > 0!
        zu = z_map(u_mat, self.nu0).real

        # Powers: Zt[j, q, n] = zt[j, q]^{n+1}, shape (ns, nq, nmax)
        Zt = zt[:, :, None] ** exps[None, None, :]
        Zu = zu[:, :, None] ** exps[None, None, :]

        # Needed unique ells
        ells = sorted(set(ell for _, ell in I_ell_list))
        Phi_hat = {}    # ell -> (ns, nmax) real
        Phi_tilde = {}  # ell -> (ns, nmax, nmax) real
        for ell in ells:
            wP = self.w_q * self.P_ell[ell]  # (nq,)
            # Phi_hat[j, n] = sum_q wP[q] * Zt[j, q, n]
            Phi_hat[ell] = np.einsum('q,jqn->jn', wP, Zt)
            # Phi_tilde[j, n, m] = sum_q wP[q] * Zt[j, q, n] * Zu[j, q, m]
            wP_Zt = wP[None, :, None] * Zt  # (ns, nq, nmax)
            Phi_tilde[ell] = np.einsum('jqn,jqm->jnm', wP_Zt, Zu)

        # Assemble matrices for each (I, ell)
        out = np.zeros((len(I_ell_list), ns, self.x_dim), dtype=np.complex128)
        ti, tj = self.triu_i, self.triu_j
        tm = self.triu_mult

        off_f0 = 0
        off_s1 = 1
        off_s2 = 1 + nmax
        off_r1 = 1 + 2 * nmax
        off_r2 = 1 + 2 * nmax + nmax * nmax

        for idx, (I, ell) in enumerate(I_ell_list):
            ph = Phi_hat[ell]    # (ns, nmax)
            pt = Phi_tilde[ell]  # (ns, nmax, nmax)
            d0 = 1.0 if ell == 0 else 0.0

            if I == 0:
                A0 = 10.0 * d0
                As1 = 6.0 * d0 * Phi_s + 2.0 * ph
                As2 = 4.0 * d0 * Phi_s + 8.0 * ph
                Ar1 = (6.0 * Phi_s[:, :, None] * ph[:, None, :]
                       + 2.0 * Phi_s[:, None, :] * ph[:, :, None]
                       + 2.0 * pt)
                Br2_full = (Phi_s[:, :, None] * ph[:, None, :]
                            + Phi_s[:, None, :] * ph[:, :, None]
                            + 3.0 * pt)
            elif I == 1:
                A0 = 0.0
                As1 = 2.0 * ph
                As2 = -2.0 * ph
                Ar1 = 2.0 * Phi_s[:, None, :] * ph[:, :, None] + 2.0 * pt
                Br2_full = -(Phi_s[:, :, None] * ph[:, None, :]
                             + Phi_s[:, None, :] * ph[:, :, None])
            elif I == 2:
                A0 = 4.0 * d0
                As1 = 2.0 * ph
                As2 = 4.0 * d0 * Phi_s + 2.0 * ph
                Ar1 = 2.0 * Phi_s[:, None, :] * ph[:, :, None] + 2.0 * pt
                Br2_full = (Phi_s[:, :, None] * ph[:, None, :]
                            + Phi_s[:, None, :] * ph[:, :, None])
            else:
                raise ValueError(f"Invalid I={I}")

            # Factor 1/4 from f_ell^I = (1/4) \int dmu P_ell T^I
            out[idx, :, off_f0] = 0.25 * A0
            out[idx, :, off_s1:off_s2] = 0.25 * As1
            out[idx, :, off_s2:off_r1] = 0.25 * As2
            out[idx, :, off_r1:off_r2] = 0.25 * Ar1.reshape(ns, nmax * nmax)
            # Symmetric rho2: multiply off-diagonal (n < m) by 2
            # Ensure symmetry in n <-> m (note Br2_full is already symmetric for all I, ell!)
            Br2_sym = 0.5 * (Br2_full + np.swapaxes(Br2_full, 1, 2))
            out[idx, :, off_r2:] = 0.25 * Br2_sym[:, ti, tj] * tm[None, :]

        return out

    def _build_physical_matrices(self):
        M = self.M
        s = self.s_grid
        kin = np.pi * np.sqrt((s - 4.0) / s)  # h = kin * f

        F_phys = self.eval_f_matrix(s, self.channels)  # (n_ch, M, x_dim)
        n_ch = len(self.channels)

        self.Mrht = np.zeros((n_ch * M, self.x_dim), dtype=np.float64)
        self.Miht = np.zeros((n_ch * M, self.x_dim), dtype=np.float64)
        self.Mihh = np.zeros((n_ch * M, self.x_dim), dtype=np.float64)
        self.Lambda_ch = {}

        for idx, (I, ell) in enumerate(self.channels):
            lam = Lambda_l(s, ell)
            if ell >= 4:
                lam = np.maximum(lam, 1e-3)  # prevent float64 cancellation blowup in high-ell near threshold
            self.Lambda_ch[(I, ell)] = lam
            h = kin[:, None] * F_phys[idx]  # (M, x_dim)
            sl = slice(idx * M, (idx + 1) * M)
            self.Mrht[sl] = h.real / lam[:, None]
            self.Miht[sl] = h.imag / lam[:, None]
            self.Mihh[sl] = h.imag / (lam[:, None] ** 2)

    def ch_slice(self, I, ell, n_pts=None):
        idx = self.ch_index[(I, ell)]
        start = idx * self.M
        return slice(start, start + (self.M if n_pts is None else n_pts))

    def _build_unphys_matrices(self):
        """Build chiSB matching matrices at s_unphys = {0.5, 1.0, 1.5, 2.0}."""
        s_u = self.s_unphys
        F_u = self.eval_f_matrix(s_u, [(0, 0), (1, 1), (2, 0), (0, 2), (2, 2), (1, 3)]).real
        self.f_unphys = {
            'S0': F_u[0], 'P1': F_u[1], 'S2': F_u[2],
            'D0': F_u[3], 'D2': F_u[4], 'F1': F_u[5],
        }
        R01 = 3.0 * (2.0 * s_u - 1.0) / (s_u - 4.0)
        R21 = 3.0 * (2.0 - s_u) / (s_u - 4.0)
        self.Mchi = np.vstack([
            self.f_unphys['S0'] - R01[:, None] * self.f_unphys['P1'],
            self.f_unphys['S2'] - R21[:, None] * self.f_unphys['P1'],
        ])
        self.Mchi_high = np.vstack([
            self.f_unphys['D0'], self.f_unphys['D2'], self.f_unphys['F1'],
        ])

    def eval_A_vec(self, s, t, u):
        """Linear functional vector v such that A(s, t, u) = v @ x (for s,t,u < 4)."""
        nmax = self.nmax
        exps = np.arange(1, nmax + 1)
        ps = (z_map(s, self.nu0).real) ** exps
        pt = (z_map(t, self.nu0).real) ** exps
        pu = (z_map(u, self.nu0).real) ** exps
        v = np.zeros(self.x_dim, dtype=np.float64)
        off_s1 = 1
        off_s2 = 1 + nmax
        off_r1 = 1 + 2 * nmax
        off_r2 = 1 + 2 * nmax + nmax * nmax
        v[0] = 1.0
        v[off_s1:off_s2] = ps
        v[off_s2:off_r1] = pt + pu
        v[off_r1:off_r2] = (ps[:, None] * (pt + pu)[None, :]).reshape(-1)
        M2 = pt[:, None] * pu[None, :]
        M2s = 0.5 * (M2 + M2.T)
        v[off_r2:] = M2s[self.triu_i, self.triu_j] * self.triu_mult
        return v

    def _build_low_energy_functionals(self):
        """
        Exact analytic linear functionals for:
          1) Scattering lengths a_0^0, a_0^2, a_1^1, a_2^0, a_2^2, a_3^1
             using exact derivatives of Phi_n(t) at t=0!
          2) Symmetric-point Taylor coefficients c00, c10, c20, c02 -> lambda, lbar_1,2,3.
        """
        nmax = self.nmax
        exps = np.arange(1, nmax + 1, dtype=np.float64)

        # Derivatives of Phi_n(t) = z(t)^n at t = 0 using exact Cauchy-integral / complex-step
        # OR exact Taylor expansion of z(t) around t = 0!
        # Let's compute exact Taylor series of z(t) around t = 0 up to order 4:
        # w(t) = sqrt(4 - t) = 2 * sqrt(1 - t/4) = 2 * (1 - t/8 - t^2/128 - t^3/1024 - 5 t^4/32768 ...)
        # Even cleaner: exact complex-circle Cauchy derivatives of z(t)^n around t = 0 (r = 0.5, 64 pts => 1e-16 accuracy!)
        N_c = 64
        r_c = 0.5
        th = 2.0 * np.pi * np.arange(N_c) / N_c
        t_c = r_c * np.exp(1j * th)
        zt_c = z_map(t_c, self.nu0)
        # Phi_n^(k)(0) = k! / r^k * mean(z(t_c)^n * exp(-i k th))
        Phi0 = np.zeros((5, nmax), dtype=np.float64)  # k = 0,1,2,3,4
        fact = [1.0, 1.0, 2.0, 6.0, 24.0]
        for k in range(5):
            # shape (N_c, nmax)
            vals = (zt_c[:, None] ** exps[None, :]) * np.exp(-1j * k * th)[:, None]
            Phi0[k] = (fact[k] / (r_c ** k)) * np.mean(vals, axis=0).real

        # At threshold s = 4^+: Re Phi_n(4) = 1.0 for all n!
        # And as k -> 0 (s = 4 + 4 k^2, t = -2k^2(1-mu), u = -2k^2(1+mu)):
        #   lim_{k->0} Phi_hat_{n, ell} / k^{2*ell} = C_ell * Phi0[ell, n]
        # where C_ell = (2^ell / ell!) * \int_{-1}^1 P_ell(mu) mu^ell dmu!
        # Check integral: \int_{-1}^1 P_ell(mu) mu^ell dmu = 2^{ell+1} (ell!)^2 / (2*ell+1)!
        # So C_ell = (2^{2*ell+1} * ell!) / (2*ell+1)!!
        # Let's verify:
        #   ell=0: C_0 = 2 / 1 = 2. (Check: \int_{-1}^1 1 * Phi_n(0) = 2 Phi_n(0)!)
        #   ell=1: C_1 = 8 / 6 = 4/3. (Check: \int P_1(mu) (2 mu) Phi'_n(0) = 2 * (2/3) Phi'_n(0) = 4/3 Phi'_n(0)!)
        #   ell=2: C_2 = 32*2 / 120 = 8/15. (Check: \int P_2(mu) (2 mu)^2 / 2 * Phi''_n(0) = 2*(4/15) = 8/15!)
        #   ell=3: C_3 = 128*6 / 5040 = 16/105. (Check: (2^3/6)*\int P_3(mu) mu^3 = (4/3)*(8/35)*... wait:
        #          \int_{-1}^1 P_3(mu) mu^3 dmu = 16*36/5040 = 4/35; times 8/6 = 4/3 => 16/105! Exact!)
        #
        # And for Phi_tilde_{nm, ell} / k^{2*ell}:
        #   Phi_n(t) Phi_m(u) has mu^ell coefficient from (2 k^2 mu)^ell / ell! * sum_{r=0}^ell C(ell, r) (-1)^{ell-r} Phi_n^{(r)}(0) Phi_m^{(ell-r)}(0)
        #   (because t = -2k^2 + 2k^2 mu has +2k^2 mu, while u = -2k^2 - 2k^2 mu has -2k^2 mu!)
        #   Check ell=0: Phi_n(0) Phi_m(0)
        #   Check ell=1: Phi'_n(0) Phi_m(0) - Phi_n(0) Phi'_m(0)
        #   Check ell=2: Phi''_n(0) Phi_m(0) - 2 Phi'_n(0) Phi'_m(0) + Phi_n(0) Phi''_m(0)
        #   Check ell=3: Phi'''_n(0) Phi_m(0) - 3 Phi''_n(0) Phi'_m(0) + 3 Phi'_n(0) Phi''_m(0) - Phi_n(0) Phi'''_m(0)
        #   Multiplied by the SAME C_ell!!
        from math import factorial, comb
        C_ell = {ell: (2**(2*ell + 1) * factorial(ell)) / factorial(2*ell + 1) for ell in range(4)}

        # Build exact a_ell^{(I)} functional vector: a_ell^I = (pi/2) * lim_{k->0} Re f_ell^I(4+4k^2) / k^{2*ell}
        # Note: factor (pi/2) * (1/4) = pi / 8 multiplying the bracket in Eq. (C.9)!
        self.a_vec = {}
        ti, tj, tm = self.triu_i, self.triu_j, self.triu_mult
        off_s1 = 1
        off_s2 = 1 + nmax
        off_r1 = 1 + 2 * nmax
        off_r2 = 1 + 2 * nmax + nmax * nmax
        ones_n = np.ones(nmax)

        for I, ell in [(0, 0), (2, 0), (1, 1), (0, 2), (2, 2), (1, 3)]:
            ph = C_ell[ell] * Phi0[ell]  # (nmax,)
            pt = np.zeros((nmax, nmax), dtype=np.float64)
            for r in range(ell + 1):
                sign = (-1.0) ** (ell - r)
                pt += comb(ell, r) * sign * np.outer(Phi0[r], Phi0[ell - r])
            pt *= C_ell[ell]

            d0 = 1.0 if ell == 0 else 0.0
            v = np.zeros(self.x_dim, dtype=np.float64)
            if I == 0:
                v[0] = 10.0 * d0
                v[off_s1:off_s2] = 6.0 * d0 * ones_n + 2.0 * ph
                v[off_s2:off_r1] = 4.0 * d0 * ones_n + 8.0 * ph
                Ar1 = 6.0 * np.outer(ones_n, ph) + 2.0 * np.outer(ph, ones_n) + 2.0 * pt
                Br2 = np.outer(ones_n, ph) + np.outer(ph, ones_n) + 3.0 * pt
            elif I == 1:
                v[0] = 0.0
                v[off_s1:off_s2] = 2.0 * ph
                v[off_s2:off_r1] = -2.0 * ph
                Ar1 = 2.0 * np.outer(ph, ones_n) + 2.0 * pt
                Br2 = -(np.outer(ones_n, ph) + np.outer(ph, ones_n))
            elif I == 2:
                v[0] = 4.0 * d0
                v[off_s1:off_s2] = 2.0 * ph
                v[off_s2:off_r1] = 4.0 * d0 * ones_n + 2.0 * ph
                Ar1 = 2.0 * np.outer(ph, ones_n) + 2.0 * pt
                Br2 = np.outer(ones_n, ph) + np.outer(ph, ones_n)

            v[off_r1:off_r2] = Ar1.reshape(-1)
            Br2_s = 0.5 * (Br2 + Br2.T)
            v[off_r2:] = Br2_s[ti, tj] * tm
            self.a_vec[(I, ell)] = (np.pi / 8.0) * v

        # Symmetric point expansion: A(s,t,u) = c00 + c10*sbar + c20*sbar^2 + c02*nu^2 + ...
        # where sbar = s - 4/3, nu = (t - u)/2, so t = 4/3 - sbar/2 + nu, u = 4/3 - sbar/2 - nu.
        # Compute exact derivatives via high-order finite difference / Cauchy circle around 4/3!
        # Since A is analytic at (4/3, 4/3, 4/3) with radius of convergence 8/3 = 2.667,
        # use 16-pt Cauchy circle of radius r = 0.4 in sbar and nu!
        s0_sym = 4.0 / 3.0
        self.c00_vec = self.eval_A_vec(s0_sym, s0_sym, s0_sym)
        self.lam_vec = (3.0 * np.pi / 4.0) * self.c00_vec

        # Exact derivatives of Phi_n(v) at v = 4/3
        r_s = 0.5
        v_c = s0_sym + r_s * np.exp(1j * th)
        zv_c = z_map(v_c, self.nu0)
        Phisym = np.zeros((4, nmax), dtype=np.float64)
        for k in range(4):
            vals = (zv_c[:, None] ** exps[None, :]) * np.exp(-1j * k * th)[:, None]
            Phisym[k] = (fact[k] / (r_s ** k)) * np.mean(vals, axis=0).real

        # Express A(4/3 + sb, 4/3 - sb/2 + nu, 4/3 - sb/2 - nu) analytically in sb, nu:
        #   Phi_n(s) = p0 + p1*sb + (1/2)p2*sb^2 + ...
        #   Phi_n(t) + Phi_n(u) = 2*p0 - p1*sb + (1/4)p2*sb^2 + p2*nu^2 + ...
        #   Phi_n(t)*Phi_m(u) = p0_n*p0_m - (1/2)(p1_n*p0_m + p0_n*p1_m)*sb
        #                     + [ (1/8)(p2_n*p0_m + p0_n*p2_m) + (1/4)p1_n*p1_m ]*sb^2
        #                     + [ (1/2)(p2_n*p0_m + p0_n*p2_m) - p1_n*p1_m ]*nu^2 + ...
        p0, p1, p2 = Phisym[0], Phisym[1], Phisym[2]

        def pack_sym_vec(f0_c, s1_c, s2_c, r1_c, r2_c):
            v = np.zeros(self.x_dim, dtype=np.float64)
            v[0] = f0_c
            v[off_s1:off_s2] = s1_c
            v[off_s2:off_r1] = s2_c
            v[off_r1:off_r2] = r1_c.reshape(-1)
            r2_s = 0.5 * (r2_c + r2_c.T)
            v[off_r2:] = r2_s[ti, tj] * tm
            return v

        self.c10_vec = pack_sym_vec(
            0.0,
            p1,
            -p1,
            2.0 * np.outer(p1, p0) - np.outer(p0, p1),
            -0.5 * (np.outer(p1, p0) + np.outer(p0, p1)),
        )
        self.c20_vec = pack_sym_vec(
            0.0,
            0.5 * p2,
            0.25 * p2,
            np.outer(p2, p0) - np.outer(p1, p1) + 0.25 * np.outer(p0, p2),
            0.125 * (np.outer(p2, p0) + np.outer(p0, p2)) + 0.25 * np.outer(p1, p1),
        )
        self.c02_vec = pack_sym_vec(
            0.0,
            np.zeros(nmax),
            p2,
            np.outer(p0, p2),
            0.5 * (np.outer(p2, p0) + np.outer(p0, p2)) - np.outer(p1, p1),
        )


def extract_lecs(basis, x):
    """Extract lambda, c00, c10, c20, c02, lbar_1, lbar_2, lbar_3, direct a_ell^I, and 1-loop ChPT a_2^2."""
    c00 = float(basis.c00_vec @ x)
    c10 = float(basis.c10_vec @ x)
    c20 = float(basis.c20_vec @ x)
    c02 = float(basis.c02_vec @ x)
    lam = float(basis.lam_vec @ x)

    at = np.sqrt(2.0) * np.arctan(2.0 * np.sqrt(2.0))
    ll1 = -1733.0 / 1024.0 * at + 2119.0 / 768.0
    ll2 = 1037.0 / 512.0 * at - 991.0 / 384.0
    ll3 = -17.0 / 16.0 * at + 25.0 / 12.0

    lbar1 = (3.0 * np.pi**2 / (32.0 * lam**2)) * (-c02 + 4.0 * c20) + ll1
    lbar2 = (3.0 * np.pi**2 / (16.0 * lam**2)) * c02 + ll2
    lbar3 = (np.pi**2 / (36.0 * lam**2)) * (3.0 * c10 + 8.0 * c20) - (np.pi / (3.0 * lam)) + ll3

    a_direct = {k: float(v @ x) for k, v in basis.a_vec.items()}
    a20_chpt = (32.0 * lam**2 / (45.0 * np.pi)) * (lbar1 + 4.0 * lbar2 - 53.0 / 8.0)
    a22_chpt = (32.0 * lam**2 / (45.0 * np.pi)) * (lbar1 + lbar2 - 103.0 / 40.0)
    return {
        'lambda': lam, 'c00': c00, 'c10': c10, 'c20': c20, 'c02': c02,
        'lbar1': lbar1, 'lbar2': lbar2, 'lbar3': lbar3,
        'a_direct': a_direct,
        'a20_chpt': a20_chpt, 'a22_chpt': a22_chpt,
    }

# =============================================================================
# PART C: 6-CHANNEL GAUGE THEORY BOOTSTRAP MODEL (S0, P1, D0, F1, S2, D2)
# =============================================================================
"""
Full 6-channel Gauge Theory Bootstrap (GTB) implementation in pure numpy/scipy:
  - Baseline UV channels: S0 (scalar), P1 (vector), D0 (energy-momentum tensor T^{++})
  - New UV channels:
      * F1 (I=1, ell=3): twist-2 spin-3 isovector quark bilinear j_3^3
      * S2 (I=2, ell=0): chiral (5_L,1_R)+(1_L,5_R) parity-even 4-quark scalar O_S2
      * D2 (I=2, ell=2): optimal parity-even spin-2 4-quark operator O_D2^{AA}
                         (also supports O_D2^{LL+RR} via d2_op='LLRR')

Supports:
  - Feasibility (analytic center / zero functional)
  - Direct maximization/minimization of any linear observable (lambda, a_2^2, a_0^2, a_3^1, Re/Im h_ell^I(s_i), etc.)
  - Watsonian iterative procedure (functional 1 + functional 2, optionally functional 3)
  - Full diagnostic extraction: phase shifts, elasticities, scattering lengths,
    effective ranges, LECs (lbar_1..4, lbar_6), 1-loop ChPT vs direct a_2^2,
    Froissart-Gribov channel decomposition of a_2^2, and resonance poles/peaks.
"""




# =============================================================================
# Physical Constants & Exact Perturbative QCD Spectral Densities (N_c=3, N_f=2)
# =============================================================================

MPI_MEV = 140.0
FPI_MEV = 92.0
FPI = FPI_MEV / MPI_MEV          # 0.65714...
ALPHAS = 0.315                   # alpha_s(2 GeV), arXiv:2505.19332 & 2611.16824
MQ = 5.25 / MPI_MEV              # m_q(2 GeV) in m_pi units
S0_SCALE = (2000.0 / MPI_MEV)**2 # 204.0816...
NC = 3
NF = 2
INV_2PI4 = 1.0 / ((2.0 * np.pi)**4)


def alpha_s_run(s, s0=S0_SCALE, alphas0=ALPHAS, nf=NF, nc=NC):
    """1-loop QCD running coupling alpha_s(sqrt(s)) for s >= s0."""
    beta0 = (11.0 * nc - 2.0 * nf) / 3.0
    return alphas0 / (1.0 + (beta0 / (4.0 * np.pi)) * alphas0 * np.log(np.maximum(s / s0, 1.0)))


def rho_pqcd_S0(s, s0=S0_SCALE, alphas=ALPHAS, mq=MQ):
    """3-loop S0 spectral density from arXiv:2505.19332 App. C (mu^2 = s0)."""
    # Im[ln(-s/mu^2)] = -pi, Im[ln^2] = -2*pi*ln(s/mu^2), Im[ln^3] = -pi*(3*ln^2 - pi^2)
    # Pi_0^0 = -1/(2pi)^4 * mq^2/(8pi^2) * s * { 6 L + (a/pi)[34 L - 6 L^2] + (a/pi)^2[c1 L - 296/3 L^2 + 53/6 L^3] }
    # rho = 2 Im Pi = +1/(2pi)^4 * mq^2/(4pi) * s * { 6 + (a/pi)[34 - 12 ln] + (a/pi)^2[c1 - (592/3) ln + (53/6)*(3 ln^2 - pi^2)] }
    L = np.log(s / s0)
    ap = alphas / np.pi
    c1 = 10021.0 / 24.0 - 109.0 * zeta(3)
    bracket = (6.0
               + ap * (34.0 - 12.0 * L)
               + ap**2 * (c1 - (592.0 / 3.0) * L + (53.0 / 6.0) * (3.0 * L**2 - np.pi**2)))
    return INV_2PI4 * (mq**2 / (4.0 * np.pi)) * s * bracket


def rho_pqcd_P1(s, s0=S0_SCALE, alphas=ALPHAS):
    """3-loop P1 spectral density from arXiv:2505.19332 App. C (mu^2 = s0)."""
    L = np.log(s / s0)
    ap = alphas / np.pi
    r2 = 107.0 / 8.0 - 29.0 * zeta(3) / 3.0
    bracket = 1.0 + ap + ap**2 * (r2 - (29.0 / 12.0) * L)
    return INV_2PI4 * (1.0 / (4.0 * np.pi)) * s * bracket


def rho_pqcd_D0(s, alphas=ALPHAS):
    """NLO D0 (full energy-momentum tensor T^{++}) spectral density from arXiv:2403.10772 Eq. (7.16)."""
    ap = alphas / np.pi
    return INV_2PI4 * (1.0 / (4.0 * np.pi)) * (11.0 / 10.0 - 17.0 / 18.0 * ap) * s**2


def rho_pqcd_F1(s, nc=NC):
    """LO F1 (spin-3 isovector quark bilinear) spectral density: (Nc/(2pi)^4) * s^3 / (1680 pi)."""
    return INV_2PI4 * (nc / (1680.0 * np.pi)) * s**3


def rho_pqcd_S2(s, nc=NC):
    """LO S2 (chiral parity-even 4-quark scalar O_S2 = L^2 + R^2) spectral density."""
    return INV_2PI4 * (nc * (nc + 1) / (92160.0 * np.pi**5)) * s**4


def rho_pqcd_D2(s, nc=NC, op='AA'):
    """
    LO D2 (parity-even spin-2 4-quark operator) spectral density.
      op='AA'   : O_D2^{AA} = (bar u sD g5 d)^2 (Cauchy-Schwarz optimal)
      op='LLRR' : O_D2^{LL+RR} = (bar u_L sD d_L)^2 + (bar u_R sD d_R)^2
    """
    if op == 'AA':
        # coeff = 16 Nc (2 Nc - 1) * (5/7) / (2^{17} * 3^2 * 5 * pi^5) = Nc (2 Nc - 1) / (516096 * pi^5)
        # Check Nc=3: 3*5 / 516096 = 15 / 516096 = 5 / 172032 = 1 / 34406.4!
        return INV_2PI4 * (nc * (2 * nc - 1) / (516096.0 * np.pi**5)) * s**4
    elif op == 'LLRR':
        return INV_2PI4 * (nc * (nc - 1) / (516096.0 * np.pi**5)) * s**4
    else:
        raise ValueError(f"Unknown D2 operator: {op}")


# =============================================================================
# Two-pion Phase-Space Rescaling Factors kappa_c(s)
# =============================================================================

def kappa_no_beta(ch, s, nc=NC, fpi=FPI, d2_op='AA'):
    """Same as kappa_channel(ch, s) WITHOUT the threshold factor beta^(2*ell+1), for smooth UV rhohat_asym."""
    if ch == 'S0':
        return INV_2PI4 * (3.0 / (16.0 * np.pi)) * np.ones_like(s)
    elif ch == 'P1':
        return INV_2PI4 * (s / (24.0 * np.pi))
    elif ch == 'D0':
        return INV_2PI4 * (s**2 / (160.0 * np.pi))
    elif ch == 'F1':
        return INV_2PI4 * (s**3 / (2240.0 * np.pi))
    elif ch == 'S2':
        return INV_2PI4 * (1.0 / (16.0 * np.pi)) * ((1.0 + 1.0 / nc)**2) * (fpi**4) * (s**2)
    elif ch == 'D2':
        cfac = (2.0 - 1.0 / nc)**2 if d2_op == 'AA' else (1.0 - 1.0 / nc)**2
        return INV_2PI4 * (1.0 / (480.0 * np.pi)) * cfac * (fpi**4) * (s**2)
    else:
        raise ValueError(f"Unknown channel: {ch}")


def kappa_channel(ch, s, nc=NC, fpi=FPI, d2_op='AA'):
    """
    Returns kappa_c(s) such that rho_c(s) = kappa_c(s) * rhohat_c(s)
    and |F_rescaled|^2 = kappa_c(s) * |F_c(s)|^2.
    For S2, F_S2_tilde(s) = G_S2(s)/s = c0/s + H_S2(s), so kappa_S2 includes s^2!
    """
    beta = np.sqrt(np.maximum(1.0 - 4.0 / s, 0.0))
    ell = CHANNEL_I_ELL[ch][1]
    return kappa_no_beta(ch, s, nc=nc, fpi=fpi, d2_op=d2_op) * (beta ** (2 * ell + 1))


def rho_pqcd_channel(ch, s, s0=S0_SCALE, alphas=ALPHAS, mq=MQ, nc=NC, d2_op='AA'):
    if ch == 'S0':
        return rho_pqcd_S0(s, s0=s0, alphas=alphas, mq=mq)
    elif ch == 'P1':
        return rho_pqcd_P1(s, s0=s0, alphas=alphas)
    elif ch == 'D0':
        return rho_pqcd_D0(s, alphas=alphas)
    elif ch == 'F1':
        return rho_pqcd_F1(s, nc=nc)
    elif ch == 'S2':
        return rho_pqcd_S2(s, nc=nc)
    elif ch == 'D2':
        return rho_pqcd_D2(s, nc=nc, op=d2_op)
    else:
        raise ValueError(ch)


CHANNEL_I_ELL = {
    'S0': (0, 0),
    'P1': (1, 1),
    'D0': (0, 2),
    'F1': (1, 3),
    'S2': (2, 0),
    'D2': (2, 2),
}


# =============================================================================
# GTB Model Builder
# =============================================================================

class GTBModel:
    """
    Constructs and solves the discretized GTB conic problem for any subset of
    active UV channels in ('S0', 'P1', 'D0', 'F1', 'S2', 'D2').
    """
    def __init__(
        self,
        basis: GTBAmplitudeBasis,
        uv_channels=('S0', 'P1', 'D0'),
        Na=28,
        Nb=32,
        s0=S0_SCALE,
        echi=2e-3,
        use_high_chi=False,
        x_reg=1e3,
        # Baseline UV multipliers (matching arXiv:2505.19332 Eq. 2.13)
        chi_S0=8.0,
        chi_P1=2.5,
        chi_D0=8.0,
        # New UV channel parameters
        F0_F1=0.1021,        # lattice <x^2>_{uv}^pi(2 GeV) from arXiv:2605.29998
        F0_F1_tol=0.015,     # allow +/- 15% around lattice central value
        chi_F1=6.0,          # BL multiplier for |s * F_3^1(s)|
        B_S2=0.40,           # lattice B_pi(2 GeV) from arXiv:2508.01900 (RG-evolved from 3 GeV)
        B_S2_tol=0.06,       # +/- 15% tolerance on IR B_pi
        s2_adler_tol=0.25,   # tolerance on Adler zero |G_S2(2)| <= s2_adler_tol * 2 * B_S2
        s2_uv_mode='match',  # 'match' (SCET factorization |Ftilde - C(s)| <= delta) or 'env' (|Ftilde| <= chi)
        delta_S2=0.45,       # factorization matching tolerance for S2 at s > s0
        chi_S2=1.5,          # envelope multiplier if s2_uv_mode == 'env'
        d2_op='AA',          # 'AA' (optimal) or 'LLRR'
        B_D2=1.0,            # VSA/factorized IR normalization F_2^2(0)
        B_D2_tol=0.25,       # generous +/- 25% tolerance on F_2^2(0)
        d2_uv_mode='match',  # 'match' (|F_2^2 - C(s)| <= delta_D2) or 'env' (|F_2^2| <= chi_D2)
        delta_D2=0.45,       # factorization matching tolerance for D2 at s > s0
        chi_D2=1.5,          # envelope multiplier if d2_uv_mode == 'env'
        # Sum rule tolerances (relative error)
        sr_tol=None,
        nSR_base=5,
        nSR_new=4,
    ):
        self.basis = basis
        self.uv_channels = tuple(uv_channels)
        self.Na = Na
        self.Nb = Nb
        self.s0 = s0
        self.echi = echi
        self.use_high_chi = use_high_chi
        self.x_reg = x_reg
        self.d2_op = d2_op

        self.chi_S0 = chi_S0
        self.chi_P1 = chi_P1
        self.chi_D0 = chi_D0
        self.F0_F1 = F0_F1
        self.F0_F1_tol = F0_F1_tol
        self.chi_F1 = chi_F1
        self.B_S2 = B_S2
        self.B_S2_tol = B_S2_tol
        self.s2_adler_tol = s2_adler_tol
        self.s2_uv_mode = s2_uv_mode
        self.delta_S2 = delta_S2
        self.chi_S2 = chi_S2
        self.B_D2 = B_D2
        self.B_D2_tol = B_D2_tol
        self.d2_uv_mode = d2_uv_mode
        self.delta_D2 = delta_D2
        self.chi_D2 = chi_D2

        self.sr_tol = {
            'S0': 0.08,
            'P1': 0.05,
            'D0': 0.08,
            'F1': 0.20,
            'S2': 0.20,
            'D2': 0.20,
        }
        if sr_tol is not None:
            self.sr_tol.update(sr_tol)
        self.nSR_base = nSR_base
        self.nSR_new = nSR_new

        # Grid split at s0
        self.s = basis.s_grid
        self.phi = basis.phi
        self.n0 = int(np.sum(self.s <= s0))
        self.s_lo = self.s[:self.n0]
        self.s_hi = self.s[self.n0:]
        self.M = basis.M

        # Variable layout:
        #   x: amplitude variables (x_dim)
        #   for each ch in uv_channels:
        #     a_ch: Na spectral-density coefficients
        #     b_ch: Nb form-factor coefficients (for S2, extra 1 var c0 = G_S2(0)!)
        self.x_dim = basis.x_dim
        offset = self.x_dim
        self.a_slices = {}
        self.b_slices = {}
        self.c0_idx = {}
        for ch in self.uv_channels:
            self.a_slices[ch] = slice(offset, offset + Na)
            offset += Na
            self.b_slices[ch] = slice(offset, offset + Nb)
            offset += Nb
            if ch == 'S2':
                self.c0_idx[ch] = offset
                offset += 1
        self.n_vars = offset

        # Build form-factor & spectral-density evaluation matrices for each UV channel
        self._build_uv_channel_matrices()
        # Assemble conic problem
        self._build_conic_problem()

    def _build_uv_channel_matrices(self):
        M, Na, Nb = self.M, self.Na, self.Nb
        phi = self.phi
        s = self.s
        n_b = np.arange(Nb, dtype=np.float64)
        # Standard unit-disk form factor basis F(z) = sum_{n=0}^{Nb-1} b_n z^n
        self.B_ReF = np.cos(np.outer(phi, n_b))   # (M, Nb)
        self.B_ImF = np.sin(np.outer(phi, n_b))   # (M, Nb)
        z0 = z_map(0.0, self.basis.nu0).real
        self.b_to_F0 = z0 ** n_b                  # (Nb,)
        z2 = z_map(2.0, self.basis.nu0).real
        self.b_to_F2 = z2 ** n_b                  # (Nb,)
        # Derivative F'(0) = z'(0) * sum_{n>=1} n b_n z0^{n-1}
        # z(s) = (a - sqrt(4-s))/(a + sqrt(4-s)) => z'(0) = a / (2*(a+2)^2)
        a_map = np.sqrt(4.0 - self.basis.nu0)
        zp0 = a_map / (2.0 * (a_map + 2.0)**2)
        self.b_to_dF0 = zp0 * n_b * np.where(n_b >= 1, z0 ** np.maximum(n_b - 1, 0), 0.0)

        # Spectral density basis per channel (Chebyshev in cos(phi) with exact UV & smooth free IR):
        #   rhohat_c(s) = a_0 * rhat_pq(s) + ((1 + cos(phi))/2) * scale_c(s) * sum_{k=0}^{Na-2} a_{k+1} cos(k*phi)
        # Properties:
        #   - At s -> inf (phi -> pi): (1+cos(phi))/2 ~ O(1/s) -> 0, so a_0 = 1 enforces exact pQCD UV asymptotics.
        #   - At s -> 4 (phi -> 0): (1+cos(phi))/2 = 1 and cos(k*phi) is analytic in (s-4) with completely free
        #     threshold value rhohat_c(4) (eliminating any artificial threshold pinch when |F_c(4)|^2 > 1).
        ks = np.arange(0, Na - 1, dtype=np.float64)
        cheb_ir = (0.5 * (1.0 + np.cos(phi)))[:, None] * np.cos(np.outer(phi, ks))  # (M, Na-1)

        self.atorho = {}       # ch -> (M, Na)
        self.rhohat_pqcd = {}  # ch -> (M,)
        self.sr_mat = {}       # ch -> (nSR, Na)
        self.sr_qcd = {}       # ch -> (nSR,)
        self.sr_names = {}

        # Compute exact endpoint s_cut = s(n0 * dphi) of the n0 midpoint bins so LHS and RHS
        # integrate over the identical interval [4, s_cut].
        phi_cut = self.n0 * self.basis.dphi
        self.s_cut = float(s_from_phi(phi_cut, self.basis.nu0))
        w_int = self.basis.dphi * self.basis.ds_dphi_grid[:self.n0]

        for ch in self.uv_channels:
            kap = kappa_channel(ch, s, d2_op=self.d2_op)
            kap_nb = kappa_no_beta(ch, s, d2_op=self.d2_op)
            rpq = rho_pqcd_channel(ch, s, s0=self.s0, d2_op=self.d2_op)
            rhat_pq = rpq / kap_nb
            self.rhohat_pqcd[ch] = rhat_pq

            r0_val = float(rhat_pq[self.n0 - 1])
            scale_osc = np.maximum(1.0, rhat_pq / max(r0_val, 1.0))

            A_rho = np.zeros((M, Na), dtype=np.float64)
            A_rho[:, 0] = rhat_pq
            A_rho[:, 1:] = scale_osc[:, None] * cheb_ir
            self.atorho[ch] = A_rho

            # Build pinched FESR moments on [4, s_cut]
            # K_n(x) = (x / s_cut)^n * (1 - x / s_cut) * exp(-x / s_cut)
            if ch == 'S0':
                ns_sr = list(range(0, self.nSR_base))
            elif ch == 'P1':
                ns_sr = list(range(-1, self.nSR_base - 1))
            elif ch == 'D0':
                ns_sr = list(range(-2, self.nSR_base - 2))
            else:
                # Non-conserved channels (F1, S2, D2): strictly n >= 0 (zero subtraction constants!)
                ns_sr = list(range(0, self.nSR_new))

            self.sr_names[ch] = ns_sr
            kap_lo = kap[:self.n0]
            s_lo = self.s_lo
            M_sr = np.zeros((len(ns_sr), Na), dtype=np.float64)
            q_sr = np.zeros(len(ns_sr), dtype=np.float64)
            for idx_n, n_pow in enumerate(ns_sr):
                wt = ((s_lo / self.s_cut) ** n_pow) * (1.0 - s_lo / self.s_cut) * np.exp(-s_lo / self.s_cut)
                # Normalize both LHS and RHS by the exact pQCD integral so constraint is O(1)!
                rhs_val, _ = quad(
                    lambda x: rho_pqcd_channel(ch, x, s0=self.s0, d2_op=self.d2_op)
                              * ((x / self.s_cut) ** n_pow) * (1.0 - x / self.s_cut) * np.exp(-x / self.s_cut),
                    4.0, self.s_cut, limit=100
                )
                # Midpoint sum: sum_j w_int[j] * kap_lo[j] * rhohat[j] * wt[j]
                M_sr[idx_n] = ((w_int * kap_lo * wt) @ A_rho[:self.n0, :]) / rhs_val
                q_sr[idx_n] = 1.0  # normalized!
            self.sr_mat[ch] = M_sr
            self.sr_qcd[ch] = q_sr

    def _embed_x(self, M_x):
        out = np.zeros((M_x.shape[0], self.n_vars), dtype=np.float64)
        out[:, :self.x_dim] = M_x
        return out

    def _embed_a(self, ch, M_a):
        out = np.zeros((M_a.shape[0], self.n_vars), dtype=np.float64)
        out[:, self.a_slices[ch]] = M_a
        return out

    def _embed_b(self, ch, M_b):
        out = np.zeros((M_b.shape[0], self.n_vars), dtype=np.float64)
        out[:, self.b_slices[ch]] = M_b
        return out

    def _ff_mats(self, ch, rows=None):
        """
        Return full-variable linear maps (A_ReF, A_ImF, A_ImFh) on given grid row indices
        for channel ch.
        For S2: Ftilde(s) = c0/s + H(s), Im(Ftilde) = Im(H).
        """
        if rows is None:
            rows = slice(0, self.M)
        s_sub = self.s[rows]
        I, ell = CHANNEL_I_ELL[ch]
        lam = self.basis.Lambda_ch[(I, ell)][rows]

        A_re = self._embed_b(ch, self.B_ReF[rows])
        A_im = self._embed_b(ch, self.B_ImF[rows])
        if ch == 'S2':
            A_re[:, self.c0_idx[ch]] = 1.0 / s_sub
        A_imh = A_im / lam[:, None]
        return A_re, A_im, A_imh

    def _build_conic_problem(self):
        prob = ConicProblem(self.n_vars)
        n0, M = self.n0, self.M
        s_hi = self.s_hi

        # 1. Amplitude regularization ||x||_2 <= x_reg
        prob.add_norm_bound(self._embed_x(np.eye(self.x_dim)), self.x_reg)

        # 2. Partial-wave unitarity for ALL (I, ell) at ALL M grid points
        prob.add_unitarity_batch(
            self._embed_x(self.basis.Mrht),
            self._embed_x(self.basis.Miht),
            self._embed_x(self.basis.Mihh),
        )

        # 3. Low-energy chiral symmetry breaking (chiSB) matching
        prob.add_norm_bound(self._embed_x(self.basis.Mchi), self.echi)
        if self.use_high_chi:
            prob.add_norm_bound(self._embed_x(self.basis.Mchi_high), self.echi)

        # 4. Per-channel UV + IR + 3x3 SDP constraints
        for ch in self.uv_channels:
            I, ell = CHANNEL_I_ELL[ch]
            pw_sl = self.basis.ch_slice(I, ell, n0)

            # 4a. Form-factor IR normalization
            if ch in ('S0', 'P1', 'D0'):
                e_row = np.zeros((1, self.n_vars))
                e_row[0, self.b_slices[ch]] = self.b_to_F0
                prob.add_eq(e_row, np.array([1.0]))
            elif ch == 'F1':
                r_row = np.zeros((1, self.n_vars))
                r_row[0, self.b_slices[ch]] = self.b_to_F0
                prob.add_range(r_row, self.F0_F1 - self.F0_F1_tol, self.F0_F1 + self.F0_F1_tol)
            elif ch == 'S2':
                # G_S2(s) = c0 + s * H_S2(s)
                # IR (1): G_S2(0) = c0 in [-2*(B_S2 + tol), -2*(B_S2 - tol)]
                r_c0 = np.zeros((1, self.n_vars))
                r_c0[0, self.c0_idx[ch]] = 1.0
                prob.add_range(r_c0, -2.0 * (self.B_S2 + self.B_S2_tol), -2.0 * (self.B_S2 - self.B_S2_tol))
                # IR (2): Adler zero at s = 2: |c0 + 2 * H_S2(2)| <= s2_adler_tol * 2 * B_S2
                r_ad = np.zeros((1, self.n_vars))
                r_ad[0, self.c0_idx[ch]] = 1.0
                r_ad[0, self.b_slices[ch]] = 2.0 * self.b_to_F2
                ad_bnd = self.s2_adler_tol * 2.0 * self.B_S2
                prob.add_range(r_ad, -ad_bnd, +ad_bnd)
                # IR (3): Slope H_S2(0) = G'_S2(0) in [B_S2 - tol, B_S2 + tol] (Wait: Adler zero + c0 already fixes H(2) ~ B_S2!)
                r_h0 = np.zeros((1, self.n_vars))
                r_h0[0, self.b_slices[ch]] = self.b_to_F0
                prob.add_range(r_h0, self.B_S2 - 2.0 * self.B_S2_tol, self.B_S2 + 2.0 * self.B_S2_tol)
            elif ch == 'D2':
                r_row = np.zeros((1, self.n_vars))
                r_row[0, self.b_slices[ch]] = self.b_to_F0
                prob.add_range(r_row, self.B_D2 - self.B_D2_tol, self.B_D2 + self.B_D2_tol)

            # 4b. Form-factor UV bounds on s > s0
            A_re_hi, A_im_hi, _ = self._ff_mats(ch, rows=slice(n0, M))
            if ch == 'S0':
                # |F_0^0(s)| <= chi_S0 * ln(s) / s
                bnd = self.chi_S0 * np.log(s_hi) / s_hi
                prob.add_disk_bound_batch(A_re_hi, A_im_hi, bnd)
            elif ch == 'P1':
                bnd = self.chi_P1 * (16.0 * np.pi * ALPHAS * FPI**2) / s_hi
                prob.add_disk_bound_batch(A_re_hi, A_im_hi, bnd)
            elif ch == 'D0':
                bnd = self.chi_D0 * (48.0 * np.pi * ALPHAS * FPI**2) / s_hi
                prob.add_disk_bound_batch(A_re_hi, A_im_hi, bnd)
            elif ch == 'F1':
                bnd = self.chi_F1 * ((56.0 / 3.0) * np.pi * ALPHAS * FPI**2) / s_hi
                prob.add_disk_bound_batch(A_re_hi, A_im_hi, bnd)
            elif ch == 'S2':
                # SCET / collinear color-transparency factorization:
                # Ftilde_S2(s) = G_S2(s)/s -> C_S2(s) = (alpha_s(sqrt(s))/alpha_s(sqrt(s0)))^{2/9}
                C_s2 = (alpha_s_run(s_hi, s0=self.s0) / ALPHAS) ** (2.0 / 9.0)
                if self.s2_uv_mode == 'match':
                    # |Ftilde_S2(s) - C_S2(s)| <= delta_S2 * C_S2(s)
                    prob.add_disk_bound_batch(
                        A_re_hi, A_im_hi,
                        self.delta_S2 * C_s2,
                        b_re=-C_s2,
                    )
                else:
                    prob.add_disk_bound_batch(A_re_hi, A_im_hi, self.chi_S2 * C_s2)
            elif ch == 'D2':
                # Collinear color-transparency factorization: F_2^2(s) -> 1 + O(alpha_s)
                # (mild logarithmic RG running; conservatively C_D2 ~ 1 with O(alpha_s) tolerance)
                C_d2 = np.ones_like(s_hi)
                if self.d2_uv_mode == 'match':
                    prob.add_disk_bound_batch(
                        A_re_hi, A_im_hi,
                        self.delta_D2 * C_d2,
                        b_re=-C_d2,
                    )
                else:
                    prob.add_disk_bound_batch(A_re_hi, A_im_hi, self.chi_D2 * C_d2)

            # 4c. Spectral density UV asymptotic coefficient a_0 = 1 (exact pQCD limit at s -> inf)
            a0_row = np.zeros((1, self.n_vars))
            a0_row[0, self.a_slices[ch].start] = 1.0
            prob.add_eq(a0_row, np.array([1.0]))

            # 4d. Spectral density UV matching above s0: |rhohat(s) - rhohat_pqcd(s)| <= s0/(2s-s0) * rhohat_pqcd(s)
            rhat_pq_hi = self.rhohat_pqcd[ch][n0:]
            rel_env = self.s0 / (2.0 * s_hi - self.s0)
            # Normalize by rhat_pq_hi so rows are O(1)!
            A_rho_hi = self._embed_a(ch, self.atorho[ch][n0:, :] / rhat_pq_hi[:, None])
            prob.add_range(A_rho_hi, 1.0 - rel_env, 1.0 + rel_env)

            # 4e. Pinched FESR sum rules (already normalized so RHS = 1.0)
            A_sr = self._embed_a(ch, self.sr_mat[ch])
            tol_sr = self.sr_tol[ch]
            prob.add_range(A_sr, 1.0 - tol_sr, 1.0 + tol_sr)

            # 4f. 3x3 Hermitian PSD matrix on ALL M grid points (matching gtb_Nc.ipynb!)
            # Exact congruence scaling diag(1, 1, d_j) with d_j = 1/sqrt(max(1, rhohat_pqcd(s_j)))
            # keeps all diagonal entries O(1) even for dim-6 four-quark operators where rhohat ~ s^2!
            pw_sl_all = self.basis.ch_slice(I, ell)
            A_re_all, A_im_all, A_imh_all = self._ff_mats(ch, rows=slice(0, M))
            A_rho_all = self._embed_a(ch, self.atorho[ch])
            d_sc = 1.0 / np.sqrt(np.maximum(1.0, self.rhohat_pqcd[ch]))  # (M,)
            prob.add_gtb_sdp3(
                A_reht=self._embed_x(self.basis.Mrht[pw_sl_all]),
                A_imht=self._embed_x(self.basis.Miht[pw_sl_all]),
                A_imhh=self._embed_x(self.basis.Mihh[pw_sl_all]),
                A_ref=A_re_all * d_sc[:, None],
                A_imf=A_im_all * d_sc[:, None],
                A_imfh=A_imh_all * d_sc[:, None],
                A_rho=A_rho_all * (d_sc ** 2)[:, None],
            )

        self.prob = prob.compile()

    def solve(self, c_full=None, tol=1e-6, max_iter=60, verbose=False):
        """Minimize c_full^T v (pass -obj to maximize!)."""
        if c_full is None:
            c_full = np.zeros(self.n_vars, dtype=np.float64)
        return self.prob.solve(c_full, tol=tol, max_iter=max_iter, verbose=verbose)

    def maximize_x_linear(self, vec_x, tol=1e-6, max_iter=60, verbose=False):
        c = np.zeros(self.n_vars, dtype=np.float64)
        c[:self.x_dim] = -vec_x
        res = self.solve(c, tol=tol, max_iter=max_iter, verbose=verbose)
        res['val'] = float(vec_x @ res['x'][:self.x_dim])
        return res

    def minimize_x_linear(self, vec_x, tol=1e-6, max_iter=60, verbose=False):
        c = np.zeros(self.n_vars, dtype=np.float64)
        c[:self.x_dim] = +vec_x
        res = self.solve(c, tol=tol, max_iter=max_iter, verbose=verbose)
        res['val'] = float(vec_x @ res['x'][:self.x_dim])
        return res

    def watson_objective(self, v_prev, include_rest_pw=True, f2_channels=None):
        """
        Build the linear functional c_max (to MAXIMIZE, so pass -c_max to solve())
        from previous solution v_prev:
          F1: Watson phase-alignment on all active UV channels (s <= s0)
          F2: Spectral-density 2-pion saturation 2 Re(F_old^* F_new) - rhohat_new
              on f2_channels (defaults to all active uv_channels)
          F3 (optional): pure unitarity saturation on non-UV channels among {S0,P1,D0,F1,S2,D2}
        """
        if f2_channels is None:
            f2_channels = self.uv_channels
        c_max = np.zeros(self.n_vars, dtype=np.float64)
        n0 = self.n0
        x_prev = v_prev[:self.x_dim]

        for ch in self.uv_channels:
            I, ell = CHANNEL_I_ELL[ch]
            pw_sl = self.basis.ch_slice(I, ell, n0)
            Mr = self.basis.Mrht[pw_sl]
            Mi = self.basis.Miht[pw_sl]
            Mh = self.basis.Mihh[pw_sl]

            reht_p = Mr @ x_prev
            imht_p = Mi @ x_prev
            ht_abs = np.hypot(reht_p, imht_p)

            A_re, A_im, _ = self._ff_mats(ch, rows=slice(0, n0))
            ref_p = A_re @ v_prev
            imf_p = A_im @ v_prev
            f_abs = np.maximum(np.hypot(ref_p, imf_p), 1e-12)

            # Watson target: |ht_old| * F_old / |F_old|
            wat_re = ht_abs * (ref_p / f_abs)
            wat_im = ht_abs * (imf_p / f_abs)
            c_max[:self.x_dim] += wat_re @ Mr + wat_im @ Mi - np.sum(Mh, axis=0)

            if ch in f2_channels:
                # Spectral density saturation: scale-invariant weight 1 / rhohat_pqcd(s0)
                A_rho = self._embed_a(ch, self.atorho[ch][:n0, :])
                r0_scale = float(self.rhohat_pqcd[ch][n0 - 1])
                w_f2 = np.full(n0, 3.0 / max(r0_scale, 1e-6))
                c_max += 2.0 * ((w_f2 * ref_p) @ A_re + (w_f2 * imf_p) @ A_im) - w_f2 @ A_rho

        if include_rest_pw:
            for ch in ('S0', 'P1', 'D0', 'F1', 'S2', 'D2'):
                if ch in self.uv_channels:
                    continue
                I, ell = CHANNEL_I_ELL[ch]
                pw_sl = self.basis.ch_slice(I, ell, n0)
                Mr = self.basis.Mrht[pw_sl]
                Mi = self.basis.Miht[pw_sl]
                Mh = self.basis.Mihh[pw_sl]
                reht_p = Mr @ x_prev
                imht_p = Mi @ x_prev
                c_max[:self.x_dim] += reht_p @ Mr + imht_p @ Mi - np.sum(Mh, axis=0)

        return c_max

    def run_watson(self, v_init=None, n_iter=15, include_rest_pw=True, f2_channels=None, tol=1e-6, verbose=False):
        """Run Watsonian iteration starting from v_init (or feasibility solve if None)."""
        history = []
        if v_init is None:
            res = self.solve(np.zeros(self.n_vars), tol=tol)
            v = res['x']
            history.append((0, res['status'], extract_lecs(self.basis, v[:self.x_dim])))
        else:
            v = v_init.copy()
            history.append((0, 'init', extract_lecs(self.basis, v[:self.x_dim])))

        for it in range(1, n_iter + 1):
            c_max = self.watson_objective(v, include_rest_pw=include_rest_pw, f2_channels=f2_channels)
            # Normalize c_max for solver conditioning
            cn = np.linalg.norm(c_max)
            if cn > 0:
                c_max = c_max / cn
            res = self.solve(-c_max, tol=tol, max_iter=60)
            if res['status'] not in ('optimal', 'max_iter', 'stalled'):
                if verbose:
                    print(f"  Watson iter {it} failed: {res['status']}")
                break
            v = res['x']
            lecs = extract_lecs(self.basis, v[:self.x_dim])
            history.append((it, res['status'], lecs))
            if verbose:
                a22_d = lecs['a_direct'][(2, 2)] * 1e4
                a22_c = lecs['a22_chpt'] * 1e4
                print(f"  W{it:02d} ({res['status']:7s}, {res['iters']:2d}it): "
                      f"lam={lecs['lambda']:.5f} a00={lecs['a_direct'][(0,0)]:.4f} "
                      f"a02={lecs['a_direct'][(2,0)]:+.4f} a11={lecs['a_direct'][(1,1)]*1e3:.2f}e-3 "
                      f"a20={lecs['a_direct'][(0,2)]*1e4:.2f}e-4 "
                      f"a22_dir={a22_d:+.3f}e-4 a22_chpt={a22_c:+.3f}e-4")
        return v, history

    def extract_observables(self, v):
        """Extract phase shifts, elasticities, form factors, spectral densities, LECs, and radii."""
        x = v[:self.x_dim]
        lecs = extract_lecs(self.basis, x)
        s = self.s
        E_GeV = np.sqrt(s) * MPI_MEV / 1000.0

        pw = {}
        for ch, (I, ell) in CHANNEL_I_ELL.items():
            sl = self.basis.ch_slice(I, ell)
            lam = self.basis.Lambda_ch[(I, ell)]
            h = (self.basis.Mrht[sl] @ x + 1j * (self.basis.Miht[sl] @ x)) * lam
            S_pw = 1.0 + 1j * h
            eta = np.abs(S_pw)
            # Continuous unwrapped phase shift starting at 0 at threshold
            delta = 0.5 * np.unwrap(np.angle(S_pw))
            # Fix branch if delta[0] jumped by pi
            if delta[0] > 0.5 * np.pi:
                delta -= np.pi
            elif delta[0] < -0.5 * np.pi:
                delta += np.pi
            pw[ch] = {'h': h, 'S': S_pw, 'eta': eta, 'delta_deg': np.degrees(delta)}

        ff = {}
        rho = {}
        radii = {}
        hbar_c = 197.3269804  # MeV*fm
        fm2_per_mpi2 = (hbar_c / MPI_MEV) ** 2
        for ch in self.uv_channels:
            A_re, A_im, _ = self._ff_mats(ch)
            F_val = (A_re @ v) + 1j * (A_im @ v)
            ff[ch] = F_val
            rho[ch] = self.atorho[ch] @ v[self.a_slices[ch]]
            if ch in ('S0', 'P1', 'D0'):
                b_ch = v[self.b_slices[ch]]
                F0 = float(self.b_to_F0 @ b_ch)
                dF0 = float(self.b_to_dF0 @ b_ch)
                r2_mpi = 6.0 * dF0 / F0
                radii[ch] = {'r2_mpi2': r2_mpi, 'r2_fm2': r2_mpi * fm2_per_mpi2}

        return {'E_GeV': E_GeV, 's': s, 'lecs': lecs, 'pw': pw, 'ff': ff, 'rho': rho, 'radii': radii}

# =============================================================================
# PART D: VERIFICATION SUITES
# =============================================================================

def _effective_cpu_count():
    """Return container-aware CPU count (respecting Linux cgroup v2/v1 quotas)."""
    n_host = os.cpu_count() or 2
    try:
        with open("/sys/fs/cgroup/cpu.max") as f:
            parts = f.read().strip().split()
            if len(parts) == 2 and parts[0] != "max":
                quota = int(parts[0])
                period = int(parts[1])
                if quota > 0 and period > 0:
                    return max(1, min(n_host, quota // period))
    except OSError:
        pass
    try:
        with open("/sys/fs/cgroup/cpu/cpu.cfs_quota_us") as fq, open("/sys/fs/cgroup/cpu/cpu.cfs_period_us") as fp:
            quota = int(fq.read().strip())
            period = int(fp.read().strip())
            if quota > 0 and period > 0:
                return max(1, min(n_host, quota // period))
    except OSError:
        pass
    return max(1, n_host // 2)


def rambo_4body_massless(n_samples, rng):
    r"""
    Generate n_samples unweighted 4-body massless phase-space configurations
    at total center-of-mass energy sqrt(s) = 1 (s = 1) via the RAMBO algorithm.
    Total 4-body phase-space volume: Phi_4(s=1) = 1 / (24576 * pi^5).
    """
    c = rng.uniform(-1.0, 1.0, size=(n_samples, 4))
    phi = rng.uniform(0.0, 2.0 * np.pi, size=(n_samples, 4))
    s_th = np.sqrt(np.maximum(1.0 - c * c, 0.0))
    u1 = rng.uniform(1e-12, 1.0, size=(n_samples, 4))
    u2 = rng.uniform(1e-12, 1.0, size=(n_samples, 4))
    q0 = -np.log(u1 * u2)
    q = np.empty((n_samples, 4, 4), dtype=np.float64)
    q[:, :, 0] = q0
    q[:, :, 1] = q0 * s_th * np.cos(phi)
    q[:, :, 2] = q0 * s_th * np.sin(phi)
    q[:, :, 3] = q0 * c

    Q = np.sum(q, axis=1)
    M = np.sqrt(np.maximum(Q[:, 0]**2 - np.sum(Q[:, 1:]**2, axis=1), 1e-30))
    b = -Q[:, 1:] / M[:, None]
    gamma = Q[:, 0] / M
    a = 1.0 / (1.0 + gamma)
    bq = np.sum(b[:, None, :] * q[:, :, 1:], axis=2)
    p = np.empty_like(q)
    p[:, :, 0] = (gamma[:, None] * q[:, :, 0] + bq) / M[:, None]
    p[:, :, 1:] = (q[:, :, 1:] + b[:, None, :] * (q[:, :, 0] + a[:, None] * bq)[:, :, None]) / M[:, None, None]
    phi4_vol = 1.0 / (24576.0 * np.pi**5)
    return p, phi4_vol


def suite1_qcd_uv_verification():
    print("\n" + "=" * 92)
    print("SUITE 1: PERTURBATIVE QCD SPECTRAL DENSITIES, FIERZ ALGEBRA, OPTIMALITY & UV ASYMPTOTICS")
    print("=" * 92)

    # 1A. F1 (I=1, ell=3) twist-2 spin-3 current (arXiv:2403.10772 Eqs. 6.7, 6.26, 7.10)
    B44 = factorial(3) * factorial(3) / factorial(7)
    coeff_F1_from_2403 = 0.5 * (4.0 / (8.0 * 3.0)) * B44
    assert abs(coeff_F1_from_2403 - 1.0 / 1680.0) < 1e-15
    # Verify BL coefficient with C_2(Nc) = (Nc^2 - 1)/2 = Nc * C_F (= 4 at Nc=3)
    C2_Nc = (NC**2 - 1) / 2.0
    H3 = 1.0 + 0.5 + 1.0 / 3.0
    bl_F1_coeff = 72.0 * (C2_Nc / (NC**2)) * (1.0 / 4.0 + 2.0 * (H3 - 1.0) / 5.0)
    assert abs(bl_F1_coeff - 56.0 / 3.0) < 1e-12
    s_test = S0_SCALE
    rhat_F1_inf = float(rho_pqcd_F1(s_test) / kappa_no_beta('F1', s_test))
    print(f"  [F1] rho_LO/(Nc*s^3/(2pi)^4*pi) = {coeff_F1_from_2403:.8f} (exact 1/1680 = {1/1680:.8f})")
    print(f"  [F1] BL prefactor (C_2(3)=4)    = {bl_F1_coeff:.6f} (exact 56/3 = {56/3:.6f})")
    print(f"  [F1] Asymptotic rhohat_F1(inf)  = {rhat_F1_inf:.6f} (exact 4*Nc/3 = {4*NC/3:.6f})")
    assert abs(rhat_F1_inf - 4.0 * NC / 3.0) < 1e-12

    # Check rho_3(1690) Breit-Wigner contribution to F1 pinched FESR (n=0)
    M_r3 = 1688.8 / MPI_MEV
    G_r3 = 161.0 / MPI_MEV
    F0_r3 = 0.1021
    bw_sr0, _ = quad(
        lambda x: kappa_channel('F1', x) * (F0_r3**2 * M_r3**4 / ((M_r3**2 - x)**2 + (M_r3 * G_r3)**2))
                  * (1.0 - x / S0_SCALE) * np.exp(-x / S0_SCALE),
        4.0, S0_SCALE
    )
    pqcd_sr0, _ = quad(
        lambda x: rho_pqcd_F1(x) * (1.0 - x / S0_SCALE) * np.exp(-x / S0_SCALE),
        4.0, S0_SCALE
    )
    bw_ratio = bw_sr0 / pqcd_sr0
    print(f"  [F1] rho_3(1690) BW 2pi / pQCD pinched FESR (n=0) = {bw_ratio:.4f}")
    assert 0.04 < bw_ratio < 0.20

    # 1B. Explicit 4x4 Weyl-basis Dirac Fierz check for D2 spin-2 null polarization Delta_perp
    s0_p = np.eye(2, dtype=complex)
    s1_p = np.array([[0, 1], [1, 0]], dtype=complex)
    s2_p = np.array([[0, -1j], [1j, 0]], dtype=complex)
    s3_p = np.array([[1, 0], [0, -1]], dtype=complex)
    sig = [s0_p, s1_p, s2_p, s3_p]
    sigb = [s0_p, -s1_p, -s2_p, -s3_p]
    gam = []
    for mu in range(4):
        M4 = np.zeros((4, 4), dtype=complex)
        M4[:2, 2:] = sig[mu]
        M4[2:, :2] = sigb[mu]
        gam.append(M4)
    g5 = 1j * gam[0] @ gam[1] @ gam[2] @ gam[3]
    PL = 0.5 * (np.eye(4) - g5)
    PR = 0.5 * (np.eye(4) + g5)
    sD = -(gam[1] + 1j * gam[2]) / np.sqrt(2.0)
    p1_t = np.array([1.0, 0.3, 0.5, 0.2])
    p2_t = np.array([1.0, -0.3, -0.5, -0.2])
    ps1 = p1_t[0]*gam[0] - p1_t[1]*gam[1] - p1_t[2]*gam[2] - p1_t[3]*gam[3]
    ps2 = p2_t[0]*gam[0] - p2_t[1]*gam[1] - p2_t[2]*gam[2] - p2_t[3]*gam[3]
    fierz_expected = {"LL": -1.0, "RR": -1.0, "LR": 0.0, "AA": -0.5}
    for name, Aop, Bop in [("LL", sD @ PL, sD @ PL), ("RR", sD @ PR, sD @ PR),
                           ("LR", sD @ PL, sD @ PR), ("AA", sD @ g5, sD @ g5)]:
        M1, M2 = ps1 @ g5, ps2 @ g5
        direct = np.trace(Aop @ M1) * np.trace(Bop @ M2) + np.trace(Aop @ M2) * np.trace(Bop @ M1)
        exch = -np.trace(Aop @ M1 @ Bop @ M2) - np.trace(Aop @ M2 @ Bop @ M1)
        ratio_f = (exch / direct).real
        assert abs(ratio_f - fierz_expected[name]) < 1e-12
        # Verify zero pseudoscalar (spin-0) contamination
        assert abs(np.trace(Aop @ g5)) < 1e-12 and abs(np.trace(Aop @ g5 @ Bop @ g5)) < 1e-12
    print("  [D2 Fierz] 4x4 Dirac check: exch/direct = {-1 (LL), -1 (RR), 0 (LR), -1/2 (AA)}, spin-0 = 0")

    # 1C. RAMBO 4-body massless phase-space Monte Carlo verification of S2 and D2 LO spectral densities
    rng = np.random.default_rng(2025)
    p, phi4 = rambo_4body_massless(500_000, rng)

    def dot4(a, b):
        return a[:, 0]*b[:, 0] - a[:, 1]*b[:, 1] - a[:, 2]*b[:, 2] - a[:, 3]*b[:, 3]

    p1, p2, p3, p4 = p[:, 0], p[:, 1], p[:, 2], p[:, 3]
    p13 = dot4(p1, p3)
    p24 = dot4(p2, p4)

    mc_S2 = phi4 * float(np.mean(64.0 * NC * (NC + 1) * p13 * p24))
    ana_S2 = float(rho_pqcd_S2(1.0) / INV_2PI4)
    rel_S2 = abs(mc_S2 - ana_S2) / ana_S2
    print(f"  [S2] (2pi)^4 rho_LO(s=1): MC = {mc_S2:.6e}, exact = {ana_S2:.6e} (rel diff = {rel_S2:.3%})")
    assert rel_S2 < 0.01

    def TL_spin2(pa, pb, sign_hel=+1.0):
        pab = dot4(pa, pb)
        paD = -(pa[:, 1] + 1j * pa[:, 2]) / np.sqrt(2.0)
        pbD = -(pb[:, 1] + 1j * pb[:, 2]) / np.sqrt(2.0)
        return 2.0 * (2.0 * (paD * np.conj(pbD)).real + pab + sign_hel * (pa[:, 0]*pb[:, 3] - pa[:, 3]*pb[:, 0]))

    t12_L = TL_spin2(p1, p2, +1.0)
    t34_L = TL_spin2(p3, p4, +1.0)
    t34_R = TL_spin2(p3, p4, -1.0)
    assert np.min(t12_L) >= -1e-12 and np.min(t34_R) >= -1e-12
    mc_D2_LLRR = phi4 * float(np.mean(4.0 * NC * (NC - 1) * t12_L * t34_L))
    mc_D2_AA = phi4 * float(np.mean(4.0 * NC * (NC - 1) * t12_L * t34_L + 4.0 * (NC ** 2) * t12_L * t34_R))
    ana_D2_LLRR = float(rho_pqcd_D2(1.0, op='LLRR') / INV_2PI4)
    ana_D2_AA = float(rho_pqcd_D2(1.0, op='AA') / INV_2PI4)
    rel_D2_LLRR = abs(mc_D2_LLRR - ana_D2_LLRR) / ana_D2_LLRR
    rel_D2_AA = abs(mc_D2_AA - ana_D2_AA) / ana_D2_AA
    print(f"  [D2 LLRR] (2pi)^4 rho_LO(s=1): MC = {mc_D2_LLRR:.6e}, exact = {ana_D2_LLRR:.6e} (rel diff = {rel_D2_LLRR:.3%})")
    print(f"  [D2 AA  ] (2pi)^4 rho_LO(s=1): MC = {mc_D2_AA:.6e}, exact = {ana_D2_AA:.6e} (rel diff = {rel_D2_AA:.3%})")
    assert rel_D2_LLRR < 0.01 and rel_D2_AA < 0.01

    ratio_opt = ((kappa_no_beta('D2', s_test, d2_op='AA') / rho_pqcd_D2(s_test, op='AA'))
                 / (kappa_no_beta('D2', s_test, d2_op='LLRR') / rho_pqcd_D2(s_test, op='LLRR')))
    print(f"  [D2] Cauchy-Schwarz tightness ratio (AA / LLRR) = {ratio_opt:.6f} (exact (2Nc-1)/(Nc-1) = {(2*NC-1)/(NC-1):.6f})")
    assert abs(ratio_opt - (2.0 * NC - 1.0) / (NC - 1.0)) < 1e-12

    omnes_log = math.log(1.0 / 0.395)
    rhat_S2_s0 = float(rho_pqcd_S2(s_test) / kappa_no_beta('S2', s_test))
    rhat_D2_s0 = float(rho_pqcd_D2(s_test, op='AA') / kappa_no_beta('D2', s_test, d2_op='AA'))
    print(f"  [S2] rhohat_S2(s0) = {rhat_S2_s0:.3f}, Omnes log ln(1/B_pi) = +{omnes_log:.3f} (>0 => repulsive)")
    print(f"  [D2] rhohat_D2^{{AA}}(s0) = {rhat_D2_s0:.3f}")
    assert 2.0 < rhat_S2_s0 < 3.5 and 10.0 < rhat_D2_s0 < 13.0


def suite2_analytic_identities():
    print("\n" + "=" * 92)
    print("SUITE 2: FROISSART-GRIBOV IDENTITIES, 1-LOOP CHPT INVERSION, BASIS & 3-LOOP FESR")
    print("=" * 92)

    # 2A. Exact Froissart-Gribov threshold cancellation identity
    x_near = 4.0 + 1e-6
    print("  [FG threshold identity] lim_{x->4+} Lambda_l(x)^2 * P_l(1 + 8/(x-4)):")
    for ell in range(6):
        c_leg = np.zeros(ell + 1); c_leg[ell] = 1.0
        num_val = float((Lambda_l(x_near, ell) ** 2) * legval(1.0 + 8.0 / (x_near - 4.0), c_leg))
        ex_val = factorial(2 * ell) / ((4 ** ell) * (factorial(ell) ** 2))
        rel = abs(num_val - ex_val) / ex_val
        print(f"    ell={ell}: numeric(x=4+1e-6) = {num_val:.6f}, exact = {ex_val:.6f} (rel={rel:.2e})")
        assert rel < 1e-3

    # 2B. Exact Froissart-Gribov dispersive integral check on basis vectors (single & double spectral)
    basis = GTBAmplitudeBasis(M=40, nmax=16, l_per_I=5, nu0=-20.0)
    M_hi = 2000
    phi_hi = (np.arange(1, M_hi + 1) - 0.5) * np.pi / M_hi
    s_hi = s_from_phi(phi_hi, basis.nu0)
    ds_hi = ds_dphi(phi_hi, basis.nu0) * (np.pi / M_hi)
    x_s1 = np.zeros(basis.x_dim); x_s1[1] = 1.0
    a22_s1_ex = float(basis.a_vec[(2, 2)] @ x_s1)
    a22_s1_fg = (4.0 / 15.0) * float(np.sum(np.sin(phi_hi) * ds_hi / (s_hi ** 3)))
    x_r1 = np.zeros(basis.x_dim); x_r1[1 + 2 * basis.nmax] = 1.0
    a22_r1_ex = float(basis.a_vec[(2, 2)] @ x_r1)
    z_neg = z_map(-s_hi, basis.nu0).real
    a22_r1_fg = (4.0 / 15.0) * float(np.sum(np.sin(phi_hi) * (1.0 + 2.0 * z_neg) * ds_hi / (s_hi ** 3)))
    print(f"  [FG dispersion check] sigma1_1 ratio = {a22_s1_fg/a22_s1_ex:.8f}, rho1_11 ratio = {a22_r1_fg/a22_r1_ex:.8f}")
    assert abs(a22_s1_fg / a22_s1_ex - 1.0) < 1e-7 and abs(a22_r1_fg / a22_r1_ex - 1.0) < 1e-7

    # 2C. Exact 1-loop ChPT lbar_1, lbar_2, lbar_3 inversion check
    def If_unphys(s):
        r = np.sqrt(4.0 / s - 1.0)
        return 2.0 - 2.0 * r * np.arctan(1.0 / r)

    def A_chpt_1loop(s, t, u, lam, l1, l2, l3):
        def A1(s_, t_, u_):
            return (3.0 * (s_**2 - 1.0) * If_unphys(s_)
                    + (t_ * (t_ - u_) - 2 * t_ + 4 * u_ - 2) * If_unphys(t_)
                    + (u_ * (u_ - t_) - 2 * u_ + 4 * t_ - 2) * If_unphys(u_))
        def A2(s_, t_, u_):
            return 2.0 * (l1 - 4.0 / 3.0) * (s_ - 2.0)**2 + (l2 - 5.0 / 6.0) * (s_**2 + (t_ - u_)**2) - 12.0 * s_ + 15.0
        s0 = 4.0 / 3.0
        return (4.0 / np.pi) * lam * (s - 1.0) + (4.0 * lam**2 / (3.0 * np.pi**2)) * (
            A1(s, t, u) + A2(s, t, u) - 3.0 * (s - 1.0) * (A1(s0, s0, s0) + A2(s0, s0, s0) - 3.0 * l3) - 3.0 * l3
        )

    lam_t, l1_t, l2_t, l3_t = 0.02, -0.4, 4.3, 2.9
    s0 = 4.0 / 3.0
    eps = 1e-4
    c00 = A_chpt_1loop(s0, s0, s0, lam_t, l1_t, l2_t, l3_t)
    Ap = A_chpt_1loop(s0 + eps, s0 - eps / 2, s0 - eps / 2, lam_t, l1_t, l2_t, l3_t)
    Am = A_chpt_1loop(s0 - eps, s0 + eps / 2, s0 + eps / 2, lam_t, l1_t, l2_t, l3_t)
    Anp = A_chpt_1loop(s0, s0 + eps, s0 - eps, lam_t, l1_t, l2_t, l3_t)
    Anm = A_chpt_1loop(s0, s0 - eps, s0 + eps, lam_t, l1_t, l2_t, l3_t)
    c10 = (Ap - Am) / (2 * eps)
    c20 = (Ap - 2 * c00 + Am) / (2 * eps**2)
    c02 = (Anp - 2 * c00 + Anm) / (2 * eps**2)
    at = np.sqrt(2.0) * np.arctan(2.0 * np.sqrt(2.0))
    ll1 = -1733.0 / 1024.0 * at + 2119.0 / 768.0
    ll2 = 1037.0 / 512.0 * at - 991.0 / 384.0
    ll3 = -17.0 / 16.0 * at + 25.0 / 12.0
    l1_r = (3.0 * np.pi**2 / (32.0 * lam_t**2)) * (-c02 + 4.0 * c20) + ll1
    l2_r = (3.0 * np.pi**2 / (16.0 * lam_t**2)) * c02 + ll2
    l3_r = (np.pi**2 / (36.0 * lam_t**2)) * (3.0 * c10 + 8.0 * c20) - (np.pi / (3.0 * lam_t)) + ll3
    print(f"  [1-loop ChPT LECs] recovered (l1,l2,l3)=({l1_r:.5f}, {l2_r:.5f}, {l3_r:.5f}) vs ({l1_t}, {l2_t}, {l3_t})")
    assert abs(l1_r - l1_t) < 1e-4 and abs(l2_r - l2_t) < 1e-4 and abs(l3_r - l3_t) < 1e-4

    # 2D. Discrete basis verification on Weinberg tree-level amplitude
    lam_W = 1.0 / (32.0 * np.pi * FPI**2)
    rng = np.random.default_rng(7)
    pts, vals = [], []
    for _ in range(600):
        s_ = rng.uniform(0.2, 3.5); t_ = rng.uniform(0.2, 3.8 - s_); u_ = 4.0 - s_ - t_
        pts.append(basis.eval_A_vec(s_, t_, u_))
        vals.append((s_ - 1.0) / (8.0 * np.pi**2 * FPI**2))
    x_W, *_ = np.linalg.lstsq(np.array(pts), np.array(vals), rcond=1e-11)
    print(f"  [Weinberg check] lam={basis.lam_vec @ x_W:.5f} (exact {lam_W:.5f}), "
          f"a00={basis.a_vec[(0,0)] @ x_W:.5f} ({7*lam_W:.5f}), "
          f"a02={basis.a_vec[(2,0)] @ x_W:+.5f} ({-2*lam_W:+.5f}), "
          f"||Mchi x_W||={np.linalg.norm(basis.Mchi @ x_W):.2e}")
    assert abs(basis.lam_vec @ x_W - lam_W) < 1e-6
    assert abs(basis.a_vec[(0, 0)] @ x_W - 7.0 * lam_W) < 1e-3
    assert abs(basis.a_vec[(2, 0)] @ x_W + 2.0 * lam_W) < 1e-3
    assert np.linalg.norm(basis.Mchi @ x_W) < 1e-8

    # 2E. 3-loop S0 and P1 pinched FESR verification against arXiv:2505.19332 Tables 5 & 6
    ap = ALPHAS / np.pi
    pub_S0_0 = MQ**2 * (3.1750e-5 + 2.4104e-4 * ap + 2.2490e-3 * ap**2)
    calc_S0_0, _ = quad(lambda x: rho_pqcd_S0(x) * (1.0 - x / S0_SCALE) * np.exp(-x / S0_SCALE), 4.0, S0_SCALE)
    calc_S0_0 /= S0_SCALE**2
    pub_P1_0 = 5.2916e-6 + 5.2916e-6 * ap + 2.1597e-5 * ap**2
    calc_P1_0, _ = quad(lambda x: rho_pqcd_P1(x) * (1.0 - x / S0_SCALE) * np.exp(-x / S0_SCALE), 4.0, S0_SCALE)
    calc_P1_0 /= S0_SCALE**2
    print(f"  [3-loop FESR n=0] S0 ratio calc/pub = {calc_S0_0/pub_S0_0:.5f}, P1 ratio calc/pub = {calc_P1_0/pub_P1_0:.5f}")
    assert abs(calc_S0_0 / pub_S0_0 - 1.0) < 0.01 and abs(calc_P1_0 / pub_P1_0 - 1.0) < 0.01


def _fg_low_spin(basis, x):
    """Low-spin (ell <= 3) Froissart-Gribov channel breakdown of 10^4 * a_2^(2) (total and s < 16)."""
    M_hi = 400
    phi = (np.arange(1, M_hi + 1) - 0.5) * np.pi / M_hi
    s = s_from_phi(phi, basis.nu0)
    ds = ds_dphi(phi, basis.nu0) * (np.pi / M_hi)
    low_chs = [(0, 0), (0, 2), (1, 1), (1, 3), (2, 0), (2, 2)]
    names = ['S0', 'D0', 'P1', 'F1', 'S2', 'D2']
    F_mat = basis.eval_f_matrix(s, low_chs)
    C2 = {0: 1.0 / 3.0, 1: -0.5, 2: 1.0 / 6.0}
    z_arg = 1.0 + 8.0 / (s - 4.0)
    sub16 = s < 16.0
    tot, sub = {}, {}
    for idx, ((I, ell), nm) in enumerate(zip(low_chs, names)):
        im_f = (F_mat[idx] @ x).imag
        c_leg = np.zeros(ell + 1); c_leg[ell] = 1.0
        Pl = legval(z_arg, c_leg)
        integrand = (4.0 / 15.0) * C2[I] * 2.0 * (2 * ell + 1) * (im_f / (s ** 3)) * Pl * ds
        tot[nm] = round(float(np.sum(integrand)) * 1e4, 3)
        sub[nm] = round(float(np.sum(integrand[sub16])) * 1e4, 3)
    return {'tot': tot, 'sub16': sub}


def _run_worker_task(task):
    kind = task[0]
    if kind == 'bounds':
        _, tag, chs, echi, obs_subset = task
        t0 = time.perf_counter()
        basis = GTBAmplitudeBasis(M=40, nmax=16, l_per_I=5, nu0=-20.0)
        E_targets = [0.6, 1.0, 1.4, 1.75]
        E_idx = [int(np.argmin(np.abs(basis.s_grid - (E * 1000.0 / MPI_MEV)**2))) for E in E_targets]
        m = GTBModel(basis, uv_channels=chs, Na=24, Nb=28, echi=echi,
                     s2_uv_mode='match', d2_uv_mode='match')
        all_specs = {
            "lam": (basis.lam_vec, 1.0),
            "a22": (basis.a_vec[(2, 2)], 1e4),
            "Reh_S2_1.78": (basis.Mrht[basis.ch_slice(2, 0)][E_idx[3]] * basis.Lambda_ch[(2, 0)][E_idx[3]], 1.0),
            "Reh_D2_1.78": (basis.Mrht[basis.ch_slice(2, 2)][E_idx[3]] * basis.Lambda_ch[(2, 2)][E_idx[3]], 1.0),
            "Reh_F1_1.78": (basis.Mrht[basis.ch_slice(1, 3)][E_idx[3]] * basis.Lambda_ch[(1, 3)][E_idx[3]], 1.0),
        }
        out = {}
        for name in obs_subset:
            vec, sc = all_specs[name]
            rlo = m.minimize_x_linear(vec, tol=1e-5, max_iter=60)
            rhi = m.maximize_x_linear(vec, tol=1e-5, max_iter=60)
            out[name] = (round(rlo['val'] * sc, 4), round(rhi['val'] * sc, 4), rlo['status'], rhi['status'])
        return {'kind': 'bounds', 'label': tag, 'elapsed': time.perf_counter() - t0, 'bounds': out}

    elif kind == 'gtb':
        (_, label, chs, w_el, echi, n_iter, include_rest_pw, seed_mode, s2_mode, d2_op, do_fg) = task
        t0 = time.perf_counter()
        basis = GTBAmplitudeBasis(M=40, nmax=16, l_per_I=5, nu0=-20.0)
        E_targets = [0.6, 1.0, 1.4, 1.75]
        E_idx = [int(np.argmin(np.abs(basis.s_grid - (E * 1000.0 / MPI_MEV)**2))) for E in E_targets]
        n_inel = int(np.sum(basis.s_grid < 16.0))
        m = GTBModel(basis, uv_channels=chs, Na=24, Nb=28, echi=echi,
                     s2_uv_mode=s2_mode, d2_uv_mode='match', d2_op=d2_op)
        if seed_mode == 'zero':
            v = m.solve(np.zeros(m.n_vars), tol=1e-5)['x']
        elif seed_mode == 'max_lam':
            v = m.maximize_x_linear(basis.lam_vec, tol=1e-5)['x']
        elif seed_mode == 'min_lam':
            v = m.minimize_x_linear(basis.lam_vec, tol=1e-5)['x']
        else:
            raise ValueError(seed_mode)

        last_status = 'init'
        for _ in range(n_iter):
            c_max = m.watson_objective(v, include_rest_pw=include_rest_pw)
            if w_el > 0.0:
                x_p = v[:m.x_dim]
                for I, ell in basis.channels:
                    sl = basis.ch_slice(I, ell, n_inel)
                    Mr = basis.Mrht[sl]; Mi = basis.Miht[sl]; Mh = basis.Mihh[sl]
                    r_p = Mr @ x_p; i_p = Mi @ x_p
                    c_max[:m.x_dim] += w_el * (r_p @ Mr + i_p @ Mi - np.sum(Mh, axis=0))
            cn = np.linalg.norm(c_max)
            if cn > 0.0:
                c_max = c_max / cn
            res = m.solve(-c_max, tol=1e-5, max_iter=60)
            last_status = res['status']
            v = res['x']

        obs = m.extract_observables(v)
        lecs = obs['lecs']
        x = v[:m.x_dim]
        sl_f1 = basis.ch_slice(1, 3)
        im_h3 = float((basis.Miht[sl_f1] @ x)[3] * basis.Lambda_ch[(1, 3)][3])
        fg = _fg_low_spin(basis, x) if do_fg else None
        return {
            'kind': 'gtb',
            'label': label,
            'elapsed': time.perf_counter() - t0,
            'status': last_status,
            'lam': lecs['lambda'],
            'l1': lecs['lbar1'],
            'l2': lecs['lbar2'],
            'l3': lecs['lbar3'],
            'a00': lecs['a_direct'][(0, 0)],
            'a02': lecs['a_direct'][(2, 0)],
            'a11_e3': lecs['a_direct'][(1, 1)] * 1e3,
            'a20_e4': lecs['a_direct'][(0, 2)] * 1e4,
            'a31_e5': lecs['a_direct'][(1, 3)] * 1e5,
            'a22_dir_e4': lecs['a_direct'][(2, 2)] * 1e4,
            'a22_chpt_e4': lecs['a22_chpt'] * 1e4,
            'imh3_446': im_h3,
            'S2_deg': [round(float(obs['pw']['S2']['delta_deg'][j]), 1) for j in E_idx],
            'S2_eta': [round(float(obs['pw']['S2']['eta'][j]), 2) for j in E_idx],
            'D2_deg': [round(float(obs['pw']['D2']['delta_deg'][j]), 1) for j in E_idx],
            'D2_eta': [round(float(obs['pw']['D2']['eta'][j]), 2) for j in E_idx],
            'F1_deg': [round(float(obs['pw']['F1']['delta_deg'][j]), 1) for j in E_idx],
            'F1_eta': [round(float(obs['pw']['F1']['eta'][j]), 2) for j in E_idx],
            'radii': {k: round(val['r2_fm2'], 3) for k, val in obs['radii'].items()},
            'fg': fg,
        }
    else:
        raise ValueError(kind)


def suite3_and_4_gtb_verification():
    print("\n" + "=" * 92)
    print("SUITES 3 & 4: PRE-WATSONIAN BOUNDS AND 6-CHANNEL vs 3-CHANNEL (Eq. 2.29 BASE_sat) GTB")
    print("=" * 92)
    BASE = ('S0', 'P1', 'D0')
    FULL = ('S0', 'P1', 'D0', 'F1', 'S2', 'D2')
    BS2 = ('S0', 'P1', 'D0', 'S2')
    BF1 = ('S0', 'P1', 'D0', 'F1')

    # Canonical presentation order for GTB runs (all baselines use include_rest_pw=True per arXiv:2403.10772 Eq. 2.29)
    gtb_specs = [
        # Core 2x2 ablation + plateau + echi scan (zero seed)
        ("BASE_sat_w0_e2",         BASE,  0.0, 2e-3, 15, True, 'zero',    'match', 'AA',   True),
        ("FULL_w0_e2",             FULL,  0.0, 2e-3, 15, True, 'zero',    'match', 'AA',   True),
        ("BASE_sat_w40_e2",        BASE, 40.0, 2e-3, 15, True, 'zero',    'match', 'AA',   True),
        ("FULL_w40_e2",            FULL, 40.0, 2e-3, 15, True, 'zero',    'match', 'AA',   True),
        ("BASE_sat_w80_e2",        BASE, 80.0, 2e-3, 15, True, 'zero',    'match', 'AA',   False),
        ("FULL_w80_e2",            FULL, 80.0, 2e-3, 15, True, 'zero',    'match', 'AA',   False),
        ("BASE_sat_w40_e4",        BASE, 40.0, 4e-3, 15, True, 'zero',    'match', 'AA',   True),
        ("FULL_w40_e4",            FULL, 40.0, 4e-3, 15, True, 'zero',    'match', 'AA',   True),
        ("BASE_sat_w40_e8",        BASE, 40.0, 8e-3, 15, True, 'zero',    'match', 'AA',   False),
        ("FULL_w40_e8",            FULL, 40.0, 8e-3, 15, True, 'zero',    'match', 'AA',   False),
        # Single-channel ablations at echi=4e-3 & operator/matching controls at echi=2e-3
        ("BS2_sat_w40_e4",         BS2,  40.0, 4e-3, 15, True, 'zero',    'match', 'AA',   False),
        ("BF1_sat_w40_e4",         BF1,  40.0, 4e-3, 15, True, 'zero',    'match', 'AA',   False),
        ("FULL_s2env_w40_e2",      FULL, 40.0, 2e-3, 15, True, 'zero',    'env',   'AA',   False),
        ("FULL_d2LLRR_w40_e2",     FULL, 40.0, 2e-3, 15, True, 'zero',    'match', 'LLRR', False),
        # Multi-seed comparison (zero, max_lam, min_lam) against proper BASE_sat at w_el=40, echi=2e-3
        ("BASE_sat_w40_e2_maxlam", BASE, 40.0, 2e-3, 15, True, 'max_lam', 'match', 'AA',   False),
        ("BASE_sat_w40_e2_minlam", BASE, 40.0, 2e-3, 15, True, 'min_lam', 'match', 'AA',   False),
        ("FULL_w40_e2_maxlam",     FULL, 40.0, 2e-3, 15, True, 'max_lam', 'match', 'AA',   False),
        ("FULL_w40_e2_minlam",     FULL, 40.0, 2e-3, 15, True, 'min_lam', 'match', 'AA',   False),
    ]
    bound_tasks = [
        ('bounds', 'FULL_e2', FULL, 2e-3, ("lam", "a22")),
        ('bounds', 'FULL_e2', FULL, 2e-3, ("Reh_S2_1.78", "Reh_D2_1.78", "Reh_F1_1.78")),
        ('bounds', 'BASE_e2', BASE, 2e-3, ("lam", "a22", "Reh_S2_1.78", "Reh_D2_1.78", "Reh_F1_1.78")),
    ]
    # Schedule longest 6-channel FULL tasks first for optimal parallel load balancing
    all_tasks = [('gtb', *s) for s in gtb_specs if len(s[1]) == 6]
    all_tasks += bound_tasks[:2]
    all_tasks += [('gtb', *s) for s in gtb_specs if len(s[1]) < 6]
    all_tasks += bound_tasks[2:]

    n_workers = min(len(all_tasks), _effective_cpu_count())
    print(f"  Running {len(gtb_specs)} GTB configurations + 3 convex-bound batches on {n_workers} worker(s) "
          f"(M=40, nmax=16, 15 Watsonian iters)...", flush=True)
    t0 = time.perf_counter()
    if n_workers == 1:
        raw_out = [_run_worker_task(tk) for tk in all_tasks]
    else:
        with ProcessPoolExecutor(max_workers=n_workers) as ex:
            raw_out = list(ex.map(_run_worker_task, all_tasks))
    print(f"  Completed all {len(all_tasks)} tasks in {time.perf_counter() - t0:.1f}s wall time.\n")

    b_map = {}
    for r in raw_out:
        if r['kind'] == 'bounds':
            b_map.setdefault(r['label'], {}).update(r['bounds'])
    r_map = {r['label']: r for r in raw_out if r['kind'] == 'gtb'}
    results = [r_map[s[0]] for s in gtb_specs]

    # --- Suite 3 output & assertions: Pre-Watsonian convex feasible bounds ---
    print("  [Suite 3: Pre-Watsonian convex feasible bounds at echi=2e-3 (no Watsonian saturation)]")
    for obs in ("lam", "a22", "Reh_S2_1.78", "Reh_D2_1.78", "Reh_F1_1.78"):
        blo, bhi, _, _ = b_map['BASE_e2'][obs]
        flo, fhi, _, _ = b_map['FULL_e2'][obs]
        bw, fw = bhi - blo, fhi - flo
        red = (1.0 - fw / bw) * 100.0 if bw > 1e-12 else 0.0
        print(f"    {obs:12s}: BASE [{blo:+9.4f}, {bhi:+9.4f}] | FULL [{flo:+9.4f}, {fhi:+9.4f}] | width red = {red:+5.2f}%")
        assert abs(red) < 1.0, f"Unexpected pre-Watsonian narrowing on {obs}: {red}%"

    # --- Suite 4 output: Watsonian GTB runs ---
    print("\n  [Suite 4: Watsonian GTB runs (all baselines include Eq. 2.29 rest-pw saturation)]")
    hdr = (f"{'Config':22s} | {'stat':7s} | {'lam':7s} | {'a00':6s} | {'a20e4':5s} | {'a31e5':6s} | "
           f"{'a22_dir':7s} | {'a22_chpt':8s} | {'gap':6s} | {'imh3':7s}")
    print(hdr)
    print("-" * len(hdr))
    for r in results:
        gap = r['a22_dir_e4'] - r['a22_chpt_e4']
        print(f"{r['label']:22s} | {r['status']:7s} | {r['lam']:.5f} | {r['a00']:.4f} | {r['a20_e4']:5.2f} | "
              f"{r['a31_e5']:+6.1f} | {r['a22_dir_e4']:+7.3f} | {r['a22_chpt_e4']:+8.3f} | {gap:+6.2f} | {r['imh3_446']:.1e}")
        print(f"   LECs: l1={r['l1']:+.2f}, l2={r['l2']:+.2f}, l3={r['l3']:+.2f}, "
              f"a02={r['a02']:+.4f}, a11={r['a11_e3']:.2f}e-3, radii={r['radii']}")
        print(f"   Probe E=[0.59,1.02,1.44,1.78]GeV: S2={r['S2_deg']} eta={r['S2_eta']} | "
              f"D2={r['D2_deg']} eta={r['D2_eta']} | F1={r['F1_deg']} eta={r['F1_eta']}")

    print("\n  [Low-spin (ell <= 3) Froissart-Gribov channel breakdown of 10^4 * a_2^(2)]")
    for lbl in ("BASE_sat_w0_e2", "FULL_w0_e2", "BASE_sat_w40_e2", "FULL_w40_e2", "BASE_sat_w40_e4", "FULL_w40_e4"):
        fg = r_map[lbl]['fg']
        print(f"    {lbl:16s}: tot={fg['tot']} | sub16={fg['sub16']}")

    # Summary of echi-scan and 3-seed spreads
    for tag, lbls in [("echi in {2,4,8}e-3 (BASE_sat)", ["BASE_sat_w40_e2", "BASE_sat_w40_e4", "BASE_sat_w40_e8"]),
                      ("echi in {2,4,8}e-3 (FULL)    ", ["FULL_w40_e2", "FULL_w40_e4", "FULL_w40_e8"]),
                      ("3-seed at e2 (BASE_sat)      ", ["BASE_sat_w40_e2", "BASE_sat_w40_e2_maxlam", "BASE_sat_w40_e2_minlam"]),
                      ("3-seed at e2 (FULL)          ", ["FULL_w40_e2", "FULL_w40_e2_maxlam", "FULL_w40_e2_minlam"])]:
        s2_102 = [r_map[l]['S2_deg'][1] for l in lbls]
        s2_144 = [r_map[l]['S2_deg'][2] for l in lbls]
        s2_178 = [r_map[l]['S2_deg'][3] for l in lbls]
        d2_144 = [r_map[l]['D2_deg'][2] for l in lbls]
        d2_178 = [r_map[l]['D2_deg'][3] for l in lbls]
        a22_v = [r_map[l]['a22_dir_e4'] for l in lbls]
        print(f"  [Spread {tag}] S2(1.02,1.44,1.78)=({max(s2_102)-min(s2_102):4.1f}, {max(s2_144)-min(s2_144):4.1f}, {max(s2_178)-min(s2_178):4.1f})deg | "
              f"D2(1.44,1.78)=({max(d2_144)-min(d2_144):4.1f}, {max(d2_178)-min(d2_178):4.1f})deg | "
              f"10^4 a22 in [{min(a22_v):+.3f}, {max(a22_v):+.3f}]")

    # =========================================================================
    # Quantitative assertions verifying all revised claims
    # =========================================================================
    # 1. All 18 GTB solves converge to optimal
    for r in results:
        assert r['status'] == 'optimal', f"{r['label']} did not converge: {r['status']}"

    b0 = r_map["BASE_sat_w0_e2"]
    f0 = r_map["FULL_w0_e2"]
    b40 = r_map["BASE_sat_w40_e2"]
    f40 = r_map["FULL_w40_e2"]
    b80 = r_map["BASE_sat_w80_e2"]
    f80 = r_map["FULL_w80_e2"]
    be4 = r_map["BASE_sat_w40_e4"]
    fe4 = r_map["FULL_w40_e4"]
    be8 = r_map["BASE_sat_w40_e8"]
    fe8 = r_map["FULL_w40_e8"]
    bs2_e4 = r_map["BS2_sat_w40_e4"]
    bf1_e4 = r_map["BF1_sat_w40_e4"]
    f_env = r_map["FULL_s2env_w40_e2"]
    f_llrr = r_map["FULL_d2LLRR_w40_e2"]

    # 2. w_el=0: sub-threshold inelasticity in F1 injects <-3e-4 into a22 in BOTH BASE_sat and FULL;
    #    new UV inputs alone barely change the direct-ChPT gap (-1.86 vs -1.69) and leave a22_dir negative (-0.238)
    assert (b0['a22_dir_e4'] - b0['a22_chpt_e4']) < -1.5 and b0['a31_e5'] > 200.0
    assert (f0['a22_dir_e4'] - f0['a22_chpt_e4']) < -1.5 and f0['a22_dir_e4'] < 0.0 and f0['a31_e5'] > 200.0
    assert b0['fg']['sub16']['F1'] < -2.5 and f0['fg']['sub16']['F1'] < -2.5
    assert b0['S2_deg'][3] > 20.0 and all(d < 0.0 for d in f0['S2_deg'])

    # 3. w_el=40, echi=2e-3: BOTH BASE_sat and FULL eliminate sub-threshold F1 bias and give a22 ~ +1.71;
    #    D2 is similar (~31 vs ~34 deg), while S2 sign above 1.4 GeV flips from positive (+25.0) to repulsive (-2.4)
    assert abs(b40['a22_dir_e4'] - 1.707) < 0.05 and abs(f40['a22_dir_e4'] - 1.712) < 0.05
    assert abs(b40['a22_dir_e4'] - f40['a22_dir_e4']) < 0.10
    assert b40['imh3_446'] < 1e-9 and f40['imh3_446'] < 1e-9
    assert abs(b40['fg']['sub16']['F1']) < 0.1 and abs(f40['fg']['sub16']['F1']) < 0.1
    assert b40['S2_deg'][3] > 15.0 and all(d < 0.0 for d in f40['S2_deg'])
    assert abs(b40['D2_deg'][3] - f40['D2_deg'][3]) < 5.0

    # 4. w_el=80 plateau: both BASE_sat (+1.704) and FULL (+1.649) stay near w_el=40
    assert abs(b80['a22_dir_e4'] - b40['a22_dir_e4']) < 0.10
    assert abs(f80['a22_dir_e4'] - f40['a22_dir_e4']) < 0.10
    assert all(d < 0.0 for d in f80['S2_deg'])

    # 5. echi=4e-3: direct a22 roughly doubles in BOTH BASE_sat and FULL (so NOT stable across echi),
    #    D2 is nearly unchanged (~41 vs ~40 deg), S2 sign near 1.78 GeV still differs (+17.0 vs -2.7),
    #    F1 develops a rho_3(1690)-like resonance (>120 deg, isolated to +F1), and FULL closes the
    #    direct-vs-1-loop ChPT gap from -0.68 (BASE_sat) to < 0.05 (isolated to +S2)!
    assert be4['a22_dir_e4'] > 3.0 and fe4['a22_dir_e4'] > 3.0
    assert abs(be4['a22_dir_e4'] - be4['a22_chpt_e4']) > 0.5
    assert abs(fe4['a22_dir_e4'] - fe4['a22_chpt_e4']) < 0.05
    assert abs(bs2_e4['a22_dir_e4'] - bs2_e4['a22_chpt_e4']) < 0.10
    assert be4['S2_deg'][3] > 10.0 and all(d < 0.0 for d in fe4['S2_deg']) and all(d < 0.0 for d in bs2_e4['S2_deg'])
    assert abs(be4['D2_deg'][3] - fe4['D2_deg'][3]) < 5.0
    assert be4['F1_deg'][3] < 70.0 and fe4['F1_deg'][3] > 120.0 and bf1_e4['F1_deg'][3] > 120.0

    # 6. echi in {2, 4, 8}e-3 scan: FULL narrows S2(1.78 GeV) spread by >20x vs BASE_sat and keeps S2 < 0
    b_s2_span = max(b40['S2_deg'][3], be4['S2_deg'][3], be8['S2_deg'][3]) - min(b40['S2_deg'][3], be4['S2_deg'][3], be8['S2_deg'][3])
    f_s2_span = max(f40['S2_deg'][3], fe4['S2_deg'][3], fe8['S2_deg'][3]) - min(f40['S2_deg'][3], fe4['S2_deg'][3], fe8['S2_deg'][3])
    assert b_s2_span > 50.0 and f_s2_span < 3.0 and all(d < 0.0 for d in fe8['S2_deg'])

    # 7. Multi-seed spread at echi=2e-3 (zero, max_lam, min_lam): FULL collapses S2(1.78) from 50.2 deg to 1.1 deg
    #    and D2(1.78) from 26.7 deg to 2.4 deg against proper BASE_sat
    b_ms_s2 = [r_map[l]['S2_deg'][3] for l in ("BASE_sat_w40_e2", "BASE_sat_w40_e2_maxlam", "BASE_sat_w40_e2_minlam")]
    f_ms_s2 = [r_map[l]['S2_deg'][3] for l in ("FULL_w40_e2", "FULL_w40_e2_maxlam", "FULL_w40_e2_minlam")]
    b_ms_d2 = [r_map[l]['D2_deg'][3] for l in ("BASE_sat_w40_e2", "BASE_sat_w40_e2_maxlam", "BASE_sat_w40_e2_minlam")]
    f_ms_d2 = [r_map[l]['D2_deg'][3] for l in ("FULL_w40_e2", "FULL_w40_e2_maxlam", "FULL_w40_e2_minlam")]
    assert (max(b_ms_s2) - min(b_ms_s2)) > 40.0 and (max(f_ms_s2) - min(f_ms_s2)) < 3.0
    assert (max(b_ms_d2) - min(b_ms_d2)) > 20.0 and (max(f_ms_d2) - min(f_ms_d2)) < 5.0

    # 8. Controls: S2 envelope-only loses repulsion (>+20 deg at 1.78 GeV); D2 LLRR is looser than optimal AA
    assert f_env['S2_deg'][3] > 20.0
    assert f_llrr['D2_deg'][3] > f40['D2_deg'][3] + 10.0


if __name__ == '__main__':
    t_all = time.perf_counter()
    suite1_qcd_uv_verification()
    suite2_analytic_identities()
    suite3_and_4_gtb_verification()
    print("\n" + "=" * 92)
    print(f"ALL VERIFICATION SUITES PASSED (total elapsed: {time.perf_counter() - t_all:.1f}s)")
    print("=" * 92)
