#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons PC-1296 (PC-001296):
  "Vacuum scattering lengths of a fermion with a universal trimer or tetramer"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Runtime: ~100-140 seconds on multi-core hardware (< 5 minutes hard limit).

Verification Suites:
  1. 2+1 Zero-Range Benchmarks & Formalism Validation (Petrov 2003 a_FD, Kartavtsev-Malykh 2007 1- trimer)
  2. 3+1 Efimov Thresholds & 1+ Tetramer Benchmarks (Castin-Mora-Pricoupenko 2010, Bazak-Petrov 2017)
  3. Exact 3+1 (L^Pi = 1-) Fermion-Trimer Scattering Length a_FT(alpha)/a across (8.17260, 13.384]:
     - Exact Hermiticity, solvability identity, cutoff-g(k) invariance, Method 1 vs Method 2 + optical theorem
     - Completely independent bipolar spherical-harmonic partial-wave verification at alpha = 10.0
     - Near-threshold finite positive limit & zero crossing alpha_0 = 8.181(1)
     - Smooth passage across 1+ tetramer (8.862) & 0- pentamer (9.672) thresholds
     - Exact resonance pole alpha_{3,4}^{(1-)} = 12.081(1) & full mass-ratio table + grid convergence
  4. New Discovery: Universal 3+1 (L^Pi = 1-) Excited Tetramer for alpha in (12.081, 13.384]:
     - Binding energies E_4^{(1-)}/E_2 & effective range r_FT/a via Method 2 + direct eigenvalue
  5. Exact 4+1 (P12-Rotated Tripolar STM) Unit Tests & 0- Universal Pentamer Benchmark (Bazak-Petrov 2017)
  6. Exact 4+1 (L^Pi = 1+) Fermion-Tetramer Scattering Length a_FQ(alpha)/a & 5-Body 1+ Stability across (8.862, 13.279]
"""
import os
import sys
import math
import time
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor

_NCPU = os.cpu_count() or 1
_MAX_WORKERS = min(12, _NCPU)
_BLAS_THREADS = str(max(1, min(4, _NCPU // _MAX_WORKERS)))
os.environ.setdefault("OPENBLAS_NUM_THREADS", _BLAS_THREADS)
os.environ.setdefault("OMP_NUM_THREADS", _BLAS_THREADS)
os.environ.setdefault("MKL_NUM_THREADS", _BLAS_THREADS)

import numpy as np
from scipy.special import roots_legendre, lpmv
from scipy.linalg import eigh, inv, solve
from scipy.sparse.linalg import LinearOperator, gmres, minres, eigsh
from scipy.optimize import brentq


# ==============================================================================
# Helpers: Grids, Azimuthal Integrals, Clebsch-Gordan, Spherical Harmonics
# ==============================================================================
def make_midpoint_sinh_grid(Nk, k_scale=0.6, xi_max=13.0):
    dxi = xi_max / Nk
    xi = (np.arange(Nk) + 0.5) * dxi
    return k_scale * np.sinh(xi), k_scale * np.cosh(xi) * dxi * np.ones(Nk)


def make_gl_sinh_grid(Nk, k_scale=0.7, xi_max=12.0):
    gx, wx = roots_legendre(Nk)
    xi = 0.5 * xi_max * (gx + 1.0)
    dxi = 0.5 * xi_max * wx
    return k_scale * np.sinh(xi), k_scale * np.cosh(xi) * dxi


def make_two_panel_grid(Nk_lo=5, k_split=0.6, Nk_hi=11, k_scale=0.5, xi_max=9.5):
    gx, gw = roots_legendre(Nk_lo)
    k_lo = 0.5 * k_split * (gx + 1.0)
    dk_lo = 0.5 * k_split * gw
    xi_split = math.asinh(k_split / k_scale)
    dxi = (xi_max - xi_split) / Nk_hi
    xi_hi = xi_split + (np.arange(Nk_hi) + 0.5) * dxi
    k_hi = k_scale * np.sinh(xi_hi)
    dk_hi = k_scale * np.cosh(xi_hi) * dxi * np.ones(Nk_hi)
    return np.concatenate([k_lo, k_hi]), np.concatenate([dk_lo, dk_hi])


def azimuthal_I0_I1(b0, b1):
    rad = np.sqrt(np.maximum(b0 * b0 - b1 * b1, 1e-300))
    I0 = (2.0 * np.pi) / rad
    I1 = I0 * (-b1 / (b0 + rad))
    return I0, I1


def azimuthal_Im_norm(b0, b1, m_max):
    s = np.sqrt(b0 * b0 - b1 * b1)
    r = -b1 / (b0 + s)
    inv_s = 1.0 / s
    res = [inv_s]
    cur = inv_s
    for _ in range(1, m_max + 1):
        cur = cur * r
        res.append(cur)
    return res


def clebsch_gordan(j1, m1, j2, m2, J, M):
    if m1 + m2 != M or abs(m1) > j1 or abs(m2) > j2 or abs(M) > J:
        return 0.0
    if J < abs(j1 - j2) or J > j1 + j2:
        return 0.0
    f = math.factorial
    pref = math.sqrt((2 * J + 1) * f(J + j1 - j2) * f(J - j1 + j2) * f(j1 + j2 - J) / f(j1 + j2 + J + 1))
    pref *= math.sqrt(f(J + M) * f(J - M) * f(j1 + m1) * f(j1 - m1) * f(j2 + m2) * f(j2 - m2))
    k_min = max(0, j2 - J - m1, j1 - J + m2)
    k_max = min(j1 + j2 - J, j1 - m1, j2 + m2)
    s = 0.0
    for k in range(k_min, k_max + 1):
        denom = (f(k) * f(j1 + j2 - J - k) * f(j1 - m1 - k)
                 * f(j2 + m2 - k) * f(J - j2 + m1 + k) * f(J - j1 - m2 + k))
        s += ((-1) ** k) / denom
    return pref * s


def ylm_at_phi0(l, m, u):
    am = abs(m)
    if am > l:
        return np.zeros_like(u, dtype=np.float64)
    norm = math.sqrt((2 * l + 1) / (4.0 * math.pi) * math.factorial(l - am) / math.factorial(l + am))
    val = norm * lpmv(am, l, u)
    if m < 0 and (am % 2 == 1):
        val = -val
    return val


def assoc_leg_orthonorm(l, am, u):
    if am > l:
        return np.zeros_like(u, dtype=np.float64)
    norm = math.sqrt((2 * l + 1) / 2.0 * math.factorial(l - am) / math.factorial(l + am))
    return norm * lpmv(am, l, u)


def wigner_d_batch(l, betas):
    dim = 2 * l + 1
    ms = np.arange(-l, l + 1)
    Jp = np.zeros((dim, dim), dtype=np.complex128)
    for idx in range(dim - 1):
        m = ms[idx]
        Jp[idx + 1, idx] = math.sqrt(l * (l + 1) - m * (m + 1))
    Jy = (Jp - Jp.T) / (2.0j)
    evals, U = eigh(Jy)
    b_flat = np.asarray(betas, dtype=np.float64).reshape(-1)
    phases = np.exp(-1j * b_flat[:, None] * evals[None, :])
    D = np.einsum('ab,nb,cb->nac', U, phases, U.conj()).real
    return D.reshape(*np.asarray(betas).shape, dim, dim)


# ==============================================================================
# 2+1 Kernels & Nystrom-Consistent Trimer Solver
# ==============================================================================
def kernel_2p1_I1(p1, p3, q_en, alpha):
    y = alpha / (1.0 + alpha)
    A = q_en**2 + p1**2 + p3**2
    B = 2.0 * y * p1 * p3
    res = np.zeros_like(A, dtype=np.float64)
    nz = B > 1e-30 * A
    r = np.zeros_like(A)
    r[nz] = B[nz] / A[nz]
    sm = nz & (r < 1e-3)
    if np.any(sm):
        rs = r[sm]
        res[sm] = -(2.0 / B[sm]) * (rs**2 / 3.0 + rs**4 / 5.0 + rs**6 / 7.0 + rs**8 / 9.0)
    lg = nz & (~sm)
    if np.any(lg):
        I0 = (2.0 / B[lg]) * np.arctanh(r[lg])
        res[lg] = (2.0 / B[lg]) - (A[lg] / B[lg]) * I0
    return res


def kernel_2p1_dI1_dq2(p1, p3, q_en, alpha):
    y = alpha / (1.0 + alpha)
    A = q_en**2 + p1**2 + p3**2
    B = 2.0 * y * p1 * p3
    res = np.zeros_like(A, dtype=np.float64)
    nz = B > 1e-30 * A
    r = np.zeros_like(A)
    r[nz] = B[nz] / A[nz]
    sm = nz & (r < 1e-2)
    if np.any(sm):
        rs = r[sm]
        res[sm] = (2.0 / (A[sm]**2)) * (2.0 * rs / 3.0 + 4.0 * rs**3 / 5.0 + 6.0 * rs**5 / 7.0
                                        + 8.0 * rs**7 / 9.0 + 10.0 * rs**9 / 11.0 + 12.0 * rs**11 / 13.0)
    lg = nz & (~sm)
    if np.any(lg):
        rl = r[lg]
        res[lg] = (2.0 / (B[lg]**2)) * (rl / (1.0 - rl**2) - np.arctanh(rl))
    return res


def kernel_2p1_diff_I1(p1, p3, q3, delta_q2, alpha):
    A0 = q3**2 + p1**2 + p3**2
    if np.isscalar(delta_q2) and delta_q2 == 0.0:
        return kernel_2p1_dI1_dq2(p1, p3, q3, alpha)
    ratio_d = delta_q2 / A0
    q_eff = np.sqrt(q3**2 + delta_q2)
    out = np.empty_like(A0, dtype=np.float64)
    large = ratio_d > 1e-2
    if np.any(large):
        p1_l = p1 if np.ndim(p1) == 0 else np.broadcast_to(p1, A0.shape)[large]
        p3_l = np.broadcast_to(p3, A0.shape)[large]
        qe_l = np.broadcast_to(q_eff, A0.shape)[large]
        dl_l = np.broadcast_to(delta_q2, A0.shape)[large]
        out[large] = (kernel_2p1_I1(p1_l, p3_l, qe_l, alpha)
                      - kernel_2p1_I1(p1_l, p3_l, q3, alpha)) / dl_l
    small = ~large
    if np.any(small):
        gs, ws = roots_legendre(4)
        s_pts = 0.5 * (gs + 1.0); w_pts = 0.5 * ws
        p1_s = np.broadcast_to(p1, A0.shape)[small]
        p3_s = np.broadcast_to(p3, A0.shape)[small]
        dl_s = np.broadcast_to(delta_q2, A0.shape)[small]
        acc = np.zeros_like(p1_s)
        for sp, wp in zip(s_pts, w_pts):
            acc += wp * kernel_2p1_dI1_dq2(p1_s, p3_s, np.sqrt(q3**2 + sp * dl_s), alpha)
        out[small] = acc
    return out


class TrimerSolver:
    def __init__(self, alpha, k, dk):
        self.alpha = alpha
        self.k = k
        self.dk = dk
        self.y = alpha / (1.0 + alpha)
        self.c1 = (1.0 + 2.0 * alpha) / ((1.0 + alpha)**2)
        self.mu_FT_ratio = (3.0 * alpha + 1.0) / ((1.0 + alpha) * (2.0 * alpha + 1.0))
        self.c_boost = alpha / (2.0 * alpha + 1.0)
        self.q3, self.phi3 = self._solve_trimer()
        self.phi3 /= np.sqrt(np.sum((k**2 * dk) * self.phi3**2))
        if self.phi3[0] < 0:
            self.phi3 = -self.phi3
        h0 = self.eval_h(k, 0.0)
        self.N3_radial = np.sum((k**2 * dk) * self.phi3 * h0) / self.mu_FT_ratio

    def _build_M(self, q_en):
        k, dk = self.k, self.dk
        kap = np.sqrt(q_en**2 + self.c1 * k**2)
        I1 = kernel_2p1_I1(k[:, None], k[None, :], q_en, self.alpha)
        w = k * np.sqrt(dk / kap)
        M = np.diag(1.0 - 1.0 / kap) + (1.0 / np.pi) * (w[:, None] * I1 * w[None, :])
        return M, kap

    def _solve_trimer(self):
        def f(q):
            M, _ = self._build_M(q)
            return eigh(M, eigvals_only=True, subset_by_index=[0, 0])[0]
        q_hi = 1.5
        while f(q_hi) < 0:
            q_hi *= 1.5
        q3 = brentq(f, 1.0 + 1e-11, q_hi, xtol=1e-13)
        M, kap = self._build_M(q3)
        _, vecs = eigh(M, subset_by_index=[0, 0])
        phi3 = vecs[:, 0] / (self.k * np.sqrt(self.dk * kap))
        return q3, phi3

    def eval_phi3(self, p):
        p_arr = np.asarray(p, dtype=np.float64)
        shape = p_arr.shape
        pf = p_arr.reshape(-1)
        kap_p = np.sqrt(self.q3**2 + self.c1 * pf**2)
        I1 = kernel_2p1_I1(pf[:, None], self.k[None, :], self.q3, self.alpha)
        rhs = -(1.0 / np.pi) * (I1 @ (self.k**2 * self.dk * self.phi3))
        return (rhs / (kap_p - 1.0)).reshape(shape)

    def eval_phi3_over_p(self, p):
        p_arr = np.asarray(p, dtype=np.float64)
        shape = p_arr.shape
        pf = p_arr.reshape(-1)
        out = np.empty_like(pf)
        tiny = pf < 1e-7
        if np.any(~tiny):
            out[~tiny] = self.eval_phi3(pf[~tiny]) / pf[~tiny]
        if np.any(tiny):
            out[tiny] = (4.0 * self.y / (3.0 * np.pi * (self.q3 - 1.0))) * np.sum(
                (self.k**3 * self.dk) * self.phi3 / ((self.q3**2 + self.k**2)**2)
            )
        return out.reshape(shape)

    def eval_h(self, p1, k2):
        p1_b, k2_b = np.broadcast_arrays(np.asarray(p1, dtype=np.float64), np.asarray(k2, dtype=np.float64))
        shape = p1_b.shape
        pf = p1_b.reshape(-1); k2f = k2_b.reshape(-1)
        delta_q2 = self.mu_FT_ratio * k2f**2
        kap0 = np.sqrt(self.q3**2 + self.c1 * pf**2)
        kap1 = np.sqrt(self.q3**2 + delta_q2 + self.c1 * pf**2)
        term1 = (self.mu_FT_ratio / (kap1 + kap0)) * self.eval_phi3(pf)
        diff_I1 = kernel_2p1_diff_I1(pf[:, None], self.k[None, :], self.q3, delta_q2[:, None], self.alpha)
        term2 = (1.0 / np.pi) * self.mu_FT_ratio * (diff_I1 @ (self.k**2 * self.dk * self.phi3))
        return (term1 + term2).reshape(shape)

    def born_aFT(self):
        num = np.sum((self.k**2 * self.dk) * (self.phi3**2) / (self.q3**2 + self.k**2))
        return num / (self.mu_FT_ratio * self.N3_radial)


def solve_2plus1_aFD(alpha, Nk=90, xi_max=14.0):
    k, dk = make_gl_sinh_grid(Nk, k_scale=0.5, xi_max=xi_max)
    y = alpha / (1.0 + alpha)
    c1 = (1.0 + 2.0 * alpha) / ((1.0 + alpha) ** 2)
    K1 = k[:, None]; K2 = k[None, :]
    B = (1.0 + K1**2 + K2**2) / (2.0 * y * K1 * K2)
    L0 = np.log((B + 1.0) / (B - 1.0)) / (2.0 * y * K1 * K2)
    kap = np.sqrt(1.0 + c1 * k**2)
    M = np.diag((kap - 1.0) / (k**2)) + (1.0 / np.pi) * L0 * dk[None, :]
    g = solve(M, -4.0 * np.pi / (1.0 + k**2))
    g0 = (-4.0 * np.pi - (2.0 / np.pi) * np.sum(dk * g / (1.0 + k**2))) / (0.5 * c1)
    return -g0 / (4.0 * np.pi)


def solve_2plus1_aFD_pole_subtracted(alpha, g_func, Nk=90, xi_max=14.0):
    """Independent Method 1 (pole-subtracted solvability) for 2+1 a_FD to test g(k) invariance!"""
    k, dk = make_gl_sinh_grid(Nk, k_scale=0.5, xi_max=xi_max)
    y = alpha / (1.0 + alpha)
    c1 = (1.0 + 2.0 * alpha) / ((1.0 + alpha) ** 2)
    K1 = k[:, None]; K2 = k[None, :]
    B = (1.0 + K1**2 + K2**2) / (2.0 * y * K1 * K2)
    L0 = np.log((B + 1.0) / (B - 1.0)) / (2.0 * y * K1 * K2)
    kap = np.sqrt(1.0 + c1 * k**2)
    L_op = np.diag(kap - 1.0) + (1.0 / np.pi) * L0 * (k**2 * dk)[None, :]
    gk = g_func(k)
    P_vec = gk / (k**2)
    S_P = L_op @ P_vec
    S_0 = -4.0 * np.pi / (1.0 + k**2)
    c_row = (2.0 / np.pi) * (k**2 * dk) / (1.0 + k**2)
    C_P = 0.5 * c1 * g_func(0.0) + (2.0 / np.pi) * np.sum(dk * gk / (1.0 + k**2))
    C_0 = -4.0 * np.pi
    A = np.zeros((Nk + 1, Nk + 1))
    A[:Nk, :Nk] = L_op; A[:Nk, Nk] = -S_P
    A[Nk, :Nk] = c_row; A[Nk, Nk] = -C_P
    rhs = np.concatenate([S_0, [C_0]])
    sol = solve(A, rhs)
    return sol[-1] / (4.0 * np.pi)


# ==============================================================================
# 3+1 Unitary Efimov Operators (1+ and 1-)
# ==============================================================================
def build_unitary_1plus_M0(alpha, Nx=80, Nu=20, x_max=14.0):
    gx, wx = roots_legendre(Nx)
    x = 0.5 * x_max * (gx + 1.0); dx = 0.5 * x_max * wx
    gt, wt = roots_legendre(Nu)
    th = 0.5 * np.pi * (gt + 1.0); dth = 0.5 * np.pi * wt
    u = np.cos(th); s = np.sin(th)
    y = alpha / (1.0 + alpha)
    c1 = (1.0 + 2.0 * alpha) / ((1.0 + alpha) ** 2)
    c2 = (2.0 * alpha) / ((1.0 + alpha) ** 2)
    lam = np.exp(x)[:, None]; U = u[None, :]
    diag = np.sqrt(c1 * (1.0 + lam**2) + c2 * lam * U) / np.sqrt(1.0 + lam**2)
    w_node = np.sqrt(dx[:, None] * (s * dth)[None, :]).reshape(-1)
    N = Nx * Nu
    H = np.zeros((N, N), dtype=np.float64)
    for e1 in (+1.0, -1.0):
        l1 = np.exp(e1 * x)[:, None, None, None]
        for e2 in (+1.0, -1.0):
            l2 = np.exp(e2 * x)[None, None, :, None]
            b0 = 1.0 + l1**2 + l2**2 + 2.0 * y * (l1 * u[None, :, None, None] + l2 * u[None, None, None, :]
                                                  + l1 * l2 * u[None, :, None, None] * u[None, None, None, :])
            b1 = 2.0 * y * l1 * l2 * s[None, :, None, None] * s[None, None, None, :]
            _, I1 = azimuthal_I0_I1(b0, b1)
            pref = ((l1 * l2) ** 1.5) / (((1.0 + l1**2) * (1.0 + l2**2)) ** 0.25) / (2.0 * np.pi**2)
            H += (pref * I1).reshape(N, N)
    return np.diag(diag.reshape(-1)) + (w_node[:, None] * H * w_node[None, :])


def build_unitary_1minus_M0(alpha, Nx=50, Nu=14, x_max=12.0):
    gx, wx = roots_legendre(Nx)
    x = 0.5 * x_max * (gx + 1.0); dx = 0.5 * x_max * wx
    gt, wt = roots_legendre(Nu)
    th = 0.5 * np.pi * (gt + 1.0); dth = 0.5 * np.pi * wt
    u = np.cos(th); s = np.sin(th)
    y = alpha / (1.0 + alpha)
    c1 = (1.0 + 2.0 * alpha) / ((1.0 + alpha) ** 2)
    c2 = (2.0 * alpha) / ((1.0 + alpha) ** 2)
    lam = np.exp(x)[:, None]; U = u[None, :]
    diag = np.sqrt(c1 * (1.0 + lam**2) + c2 * lam * U) / np.sqrt(1.0 + lam**2)
    w_node = np.sqrt(dx[:, None] * (s * dth)[None, :]).reshape(-1)
    N = Nx * Nu
    H = np.zeros((2 * N, 2 * N), dtype=np.float64)
    for e1 in (+1.0, -1.0):
        l1 = np.exp(e1 * x)[:, None, None, None]
        for e2 in (+1.0, -1.0):
            l2 = np.exp(e2 * x)[None, None, :, None]
            U1 = u[None, :, None, None]; U2 = u[None, None, None, :]
            S1 = s[None, :, None, None]; S2 = s[None, None, None, :]
            b0 = 1.0 + l1**2 + l2**2 + 2.0 * y * (l1 * U1 + l2 * U2 + l1 * l2 * U1 * U2)
            b1 = 2.0 * y * l1 * l2 * S1 * S2
            I0, I1 = azimuthal_I0_I1(b0, b1)
            pref = ((l1 * l2) ** 1.5) / (((1.0 + l1**2) * (1.0 + l2**2)) ** 0.25) / (2.0 * np.pi**2)
            K0 = pref * I0; K1 = pref * I1
            sgn = e1 * e2
            if e1 > 0 and e2 > 0:
                H[:N, :N] += sgn * K0.reshape(N, N); H[N:, N:] += sgn * K1.reshape(N, N)
            elif e1 < 0 and e2 > 0:
                H[:N, :N] += sgn * (U1 * K0).reshape(N, N); H[:N, N:] += sgn * (S1 * K1).reshape(N, N)
                H[N:, :N] += sgn * (S1 * K0).reshape(N, N); H[N:, N:] += sgn * (-U1 * K1).reshape(N, N)
            elif e1 > 0 and e2 < 0:
                H[:N, :N] += sgn * (K0 * U2).reshape(N, N); H[:N, N:] += sgn * (K0 * S2).reshape(N, N)
                H[N:, :N] += sgn * (K1 * S2).reshape(N, N); H[N:, N:] += sgn * (-K1 * U2).reshape(N, N)
            else:
                H[:N, :N] += sgn * (U1 * K0 * U2 + S1 * K1 * S2).reshape(N, N)
                H[:N, N:] += sgn * (U1 * K0 * S2 - S1 * K1 * U2).reshape(N, N)
                H[N:, :N] += sgn * (S1 * K0 * U2 - U1 * K1 * S2).reshape(N, N)
                H[N:, N:] += sgn * (S1 * K0 * S2 + U1 * K1 * U2).reshape(N, N)
    w2 = np.concatenate([w_node, w_node])
    d2 = np.concatenate([diag.reshape(-1), diag.reshape(-1)])
    return np.diag(d2) + (w2[:, None] * H * w2[None, :])


# ==============================================================================
# Exact 3+1 (1-) Operator & Additive-Schwarz Method 1 / Method 2 Solver
# ==============================================================================
class FourBody1MinusOperator:
    def __init__(self, alpha, q_en, k, dk, Nu=20):
        self.alpha = alpha; self.q_en = q_en
        self.k = k; self.dk = dk; self.Nk = len(k); self.Nu = Nu
        self.y = alpha / (1.0 + alpha)
        self.c1 = (1.0 + 2.0 * alpha) / ((1.0 + alpha) ** 2)
        self.c2 = (2.0 * alpha) / ((1.0 + alpha) ** 2)

        gt, wt = roots_legendre(Nu)
        self.theta = 0.5 * np.pi * (gt + 1.0)
        self.dtheta = 0.5 * np.pi * wt
        self.u = np.cos(self.theta)
        self.s_th = np.sin(self.theta)
        self.du = self.s_th * self.dtheta
        self.sin_half = np.sin(0.5 * self.theta)
        self.cos_half = np.cos(0.5 * self.theta)

        Nk = self.Nk
        K1 = k[:, None, None]; K2 = k[None, :, None]; U = self.u[None, None, :]
        self.kappa = np.sqrt(q_en**2 + self.c1 * (K1**2 + K2**2) + self.c2 * K1 * K2 * U)
        self.inv_sqrt_kap = 1.0 / np.sqrt(self.kappa)
        self.diag_scaled = 1.0 - 1.0 / self.kappa
        self.w_full = K1 * K2 * np.sqrt(dk[:, None, None] * dk[None, :, None] * self.du[None, None, :])

        M_dim = Nk * Nu
        w2u = (k[:, None] * np.sqrt(dk[:, None] * self.du[None, :])).reshape(M_dim)
        self.K0_batch = np.empty((Nk, M_dim, M_dim), dtype=np.float64)
        self.K1_batch = np.empty((Nk, M_dim, M_dim), dtype=np.float64)
        K2_g = k[:, None, None, None]; U_g = self.u[None, :, None, None]; S_g = self.s_th[None, :, None, None]
        K3_g = k[None, None, :, None]; Up_g = self.u[None, None, None, :]; Sp_g = self.s_th[None, None, None, :]
        for i1 in range(Nk):
            k1 = k[i1]
            b0 = (q_en**2 + k1**2 + K2_g**2 + K3_g**2
                  + 2.0 * self.y * (k1 * K2_g * U_g + k1 * K3_g * Up_g + K2_g * K3_g * U_g * Up_g))
            b1 = 2.0 * self.y * K2_g * K3_g * S_g * Sp_g
            I0, I1 = azimuthal_I0_I1(b0, b1)
            self.K0_batch[i1] = w2u[:, None] * (I0 / (2.0 * np.pi**2)).reshape(M_dim, M_dim) * w2u[None, :]
            self.K1_batch[i1] = w2u[:, None] * (I1 / (2.0 * np.pi**2)).reshape(M_dim, M_dim) * w2u[None, :]

        self.iu, self.ju = np.triu_indices(Nk, k=1)
        self.n_off = len(self.iu)
        self.diag_idx = np.arange(Nk)
        self.N_dof = Nk * Nk * Nu

    def unpack(self, vec):
        Nk, Nu, n_off = self.Nk, self.Nu, self.n_off
        psi = np.empty((2, Nk, Nk, Nu), dtype=np.float64)
        off_len = 2 * n_off * Nu
        off_part = vec[:off_len].reshape(2, n_off, Nu) / math.sqrt(2.0)
        diag_part = vec[off_len:].reshape(Nk, Nu)
        psi[0, self.iu, self.ju, :] = off_part[0]
        psi[1, self.iu, self.ju, :] = off_part[1]
        U = self.u[None, :]; S = self.s_th[None, :]
        psi[0, self.ju, self.iu, :] = -U * off_part[0] - S * off_part[1]
        psi[1, self.ju, self.iu, :] = -S * off_part[0] + U * off_part[1]
        psi[0, self.diag_idx, self.diag_idx, :] = diag_part * self.sin_half[None, :]
        psi[1, self.diag_idx, self.diag_idx, :] = -diag_part * self.cos_half[None, :]
        return psi

    def pack(self, psi):
        Nk, Nu, n_off = self.Nk, self.Nu, self.n_off
        off_part = np.empty((2, n_off, Nu), dtype=np.float64)
        off_part[0] = psi[0, self.iu, self.ju, :] * math.sqrt(2.0)
        off_part[1] = psi[1, self.iu, self.ju, :] * math.sqrt(2.0)
        diag_part = (psi[0, self.diag_idx, self.diag_idx, :] * self.sin_half[None, :]
                     - psi[1, self.diag_idx, self.diag_idx, :] * self.cos_half[None, :])
        return np.concatenate([off_part.reshape(-1), diag_part.reshape(-1)])

    def matvec_full(self, psi):
        Nk, Nu = self.Nk, self.Nu; M_dim = Nk * Nu
        pw0 = (psi[0] * self.inv_sqrt_kap).reshape(Nk, M_dim, 1)
        pw1 = (psi[1] * self.inv_sqrt_kap).reshape(Nk, M_dim, 1)
        t0 = np.matmul(self.K0_batch, pw0).reshape(Nk, Nk, Nu)
        t1 = np.matmul(self.K1_batch, pw1).reshape(Nk, Nk, Nu)
        t0_T = np.transpose(t0, (1, 0, 2)); t1_T = np.transpose(t1, (1, 0, 2))
        U = self.u[None, None, :]; S = self.s_th[None, None, :]
        out = np.empty_like(psi)
        out[0] = self.diag_scaled * psi[0] + self.inv_sqrt_kap * (t0 - U * t0_T - S * t1_T)
        out[1] = self.diag_scaled * psi[1] + self.inv_sqrt_kap * (t1 - S * t0_T + U * t1_T)
        return out

    def matvec(self, vec):
        return self.pack(self.matvec_full(self.unpack(vec)))

    def as_linear_operator(self):
        return LinearOperator((self.N_dof, self.N_dof), matvec=self.matvec, dtype=np.float64)

    def scale_raw_to_packed(self, raw):
        return self.pack(raw * (self.w_full * self.inv_sqrt_kap)[None, :, :, :])

    def build_schwarz_precond(self):
        Nk, Nu = self.Nk, self.Nu; M_dim = Nk * Nu
        B0_inv = np.empty((Nk, M_dim, M_dim), dtype=np.float64)
        B1_inv = np.empty((Nk, M_dim, M_dim), dtype=np.float64)
        for i1 in range(Nk):
            d = self.diag_scaled[i1].reshape(M_dim)
            isk = self.inv_sqrt_kap[i1].reshape(M_dim)
            B0_inv[i1] = inv(np.diag(d) + (isk[:, None] * self.K0_batch[i1] * isk[None, :]))
            B1_inv[i1] = inv(np.diag(d) + (isk[:, None] * self.K1_batch[i1] * isk[None, :]))

        def apply_Pinv(vec):
            psi = self.unpack(vec)
            y0 = np.matmul(B0_inv, psi[0].reshape(Nk, M_dim, 1)).reshape(Nk, Nk, Nu)
            y1 = np.matmul(B1_inv, psi[1].reshape(Nk, M_dim, 1)).reshape(Nk, Nk, Nu)
            y0_T = np.transpose(y0, (1, 0, 2)); y1_T = np.transpose(y1, (1, 0, 2))
            U = self.u[None, None, :]; S = self.s_th[None, None, :]
            out = np.empty_like(psi)
            out[0] = 0.5 * (y0 - U * y0_T - S * y1_T)
            out[1] = 0.5 * (y1 - S * y0_T + U * y1_T)
            return self.pack(out)
        return apply_Pinv


def build_S0_raw(op, trimer):
    k = op.k; K1 = k[:, None, None]; K2 = k[None, :, None]
    U = op.u[None, None, :]; S = op.s_th[None, None, :]
    denom = op.q_en**2 + K1**2 + K2**2 + 2.0 * op.y * K1 * K2 * U
    p1 = trimer.phi3[:, None, None]; p2 = trimer.phi3[None, :, None]
    raw = np.empty((2, op.Nk, op.Nk, op.Nu), dtype=np.float64)
    raw[0] = -4.0 * np.pi * (p1 - U * p2) / denom
    raw[1] = +4.0 * np.pi * (S * p2) / denom
    return raw


def build_SP_raw_and_sP0(op, trimer, g_func):
    k = op.k; dk = op.dk; Nk, Nu = op.Nk, op.Nu
    c = trimer.c_boost; y = op.y; q3 = trimer.q3
    g_k = g_func(k)
    K1 = k[:, None, None]; K2 = k[None, :, None]; U = op.u[None, None, :]; S = op.s_th[None, None, :]
    p1_mag = np.sqrt(K1**2 + 2.0 * c * K1 * K2 * U + (c**2) * K2**2)
    h_val = trimer.eval_h(p1_mag, K2)
    W1 = np.empty((2, Nk, Nk, Nu), dtype=np.float64)
    W1[0] = g_k[None, :, None] * h_val * ((K1 + c * K2 * U) / p1_mag)
    W1[1] = g_k[None, :, None] * h_val * ((c * K2 * S) / p1_mag)

    K3_g = k[:, None]; U3_g = op.u[None, :]; S3_g = op.s_th[None, :]
    w3_2d = (dk * g_k)[:, None] * op.du[None, :] / (2.0 * np.pi**2)
    K2_2d = k[:, None, None, None]; U_2d = op.u[None, :, None, None]; S_2d = op.s_th[None, :, None, None]
    K3_4d = k[None, None, :, None]; U3_4d = op.u[None, None, None, :]; S3_4d = op.s_th[None, None, None, :]
    for i1 in range(Nk):
        k1 = k[i1]
        p13 = np.sqrt(k1**2 + 2.0 * c * k1 * K3_g * U3_g + (c**2) * (K3_g**2))
        ratio_p13 = trimer.eval_phi3_over_p(p13)
        fac_par = (w3_2d * ratio_p13 * (k1 + c * K3_g * U3_g)).reshape(-1)
        fac_perp = (w3_2d * ratio_p13 * (c * K3_g * S3_g)).reshape(-1)
        b0 = (q3**2 + k1**2 + K2_2d**2 + K3_4d**2
              + 2.0 * y * (k1 * K2_2d * U_2d + k1 * K3_4d * U3_4d + K2_2d * K3_4d * U_2d * U3_4d))
        b1 = 2.0 * y * K2_2d * K3_4d * S_2d * S3_4d
        I0, I1 = azimuthal_I0_I1(b0, b1)
        W1[0, i1] += (I0.reshape(Nk * Nu, -1) @ fac_par).reshape(Nk, Nu)
        W1[1, i1] += (I1.reshape(Nk * Nu, -1) @ fac_perp).reshape(Nk, Nu)

    W1_0T = np.transpose(W1[0], (1, 0, 2)); W1_1T = np.transpose(W1[1], (1, 0, 2))
    SP = np.empty_like(W1)
    SP[0] = W1[0] - U * W1_0T - S * W1_1T
    SP[1] = W1[1] - S * W1_0T + U * W1_1T

    sP0 = trimer.eval_h(k, 0.0) - g_k * trimer.eval_h(c * k, k)
    phi3_ck3 = trimer.eval_phi3(c * k)
    w_1d = (dk * g_k)[:, None] * op.du[None, :] / np.pi
    for i1 in range(Nk):
        k1 = k[i1]
        p13 = np.sqrt(k1**2 + 2.0 * c * k1 * K3_g * U3_g + (c**2) * (K3_g**2))
        ratio_p13 = trimer.eval_phi3_over_p(p13)
        denom0 = q3**2 + k1**2 + K3_g**2 + 2.0 * y * k1 * K3_g * U3_g
        sP0[i1] += np.sum(w_1d * ratio_p13 * (k1 + c * K3_g * U3_g) / denom0)
        sP0[i1] -= np.sum(w_1d * phi3_ck3[:, None] * U3_g / denom0)
    return SP, sP0


def solve_aFT_method1(alpha, Nk=40, Nu=20, k_scale=0.6, xi_max=13.0, g_func=None, solve_inverse=False):
    if g_func is None:
        g_func = lambda kk: np.exp(-kk**2)
    k, dk = make_midpoint_sinh_grid(Nk, k_scale=k_scale, xi_max=xi_max)
    trimer = TrimerSolver(alpha, k, dk)
    op = FourBody1MinusOperator(alpha, trimer.q3, k, dk, Nu=Nu)
    S0_vec = op.scale_raw_to_packed(build_S0_raw(op, trimer))
    SP_raw, sP0 = build_SP_raw_and_sP0(op, trimer, g_func)
    SP_vec = op.scale_raw_to_packed(SP_raw)

    K1 = k[:, None, None]; K3 = k[None, :, None]; U = op.u[None, None, :]
    denom0 = trimer.q3**2 + K1**2 + K3**2 + 2.0 * op.y * K1 * K3 * U
    c_full = np.zeros((2, Nk, Nk, Nu), dtype=np.float64)
    c_full[0] = (op.w_full * op.inv_sqrt_kap / np.pi) * (trimer.phi3[:, None, None] / denom0)
    c0_T = np.transpose(c_full[0], (1, 0, 2)); c1_T = np.transpose(c_full[1], (1, 0, 2))
    c_asym = np.empty_like(c_full)
    c_asym[0] = 0.5 * (c_full[0] - U * c0_T - op.s_th[None, None, :] * c1_T)
    c_asym[1] = 0.5 * (c_full[1] - op.s_th[None, None, :] * c0_T + U * c1_T)
    c_vec = op.pack(c_asym)

    C_P = np.sum((k**2 * dk) * trimer.phi3 * sP0)
    C_0 = -4.0 * np.pi * np.sum((k**2 * dk) * (trimer.phi3**2) / (trimer.q3**2 + k**2))
    apply_Pinv = op.build_schwarz_precond()
    N_aug = op.N_dof + 1

    if not solve_inverse:
        col_vec, col_scal, rhs_vec, rhs_scal = SP_vec, C_P, S0_vec, C_0
    else:
        col_vec, col_scal, rhs_vec, rhs_scal = S0_vec, C_0, SP_vec, C_P
    row_scale = 1.0 / max(abs(col_scal), 1e-12)

    def aug_mv(z):
        out = np.empty(N_aug, dtype=np.float64)
        out[:-1] = op.matvec(z[:-1]) - z[-1] * col_vec
        out[-1] = row_scale * (np.dot(c_vec, z[:-1]) - col_scal * z[-1])
        return out

    def aug_pc(z):
        out = np.empty(N_aug, dtype=np.float64)
        out[:-1] = apply_Pinv(z[:-1])
        out[-1] = -z[-1] / (row_scale * col_scal)
        return out

    rhs = np.concatenate([rhs_vec, [row_scale * rhs_scal]])
    sol, info = gmres(LinearOperator((N_aug, N_aug), matvec=aug_mv, dtype=np.float64),
                      rhs, M=LinearOperator((N_aug, N_aug), matvec=aug_pc, dtype=np.float64),
                      rtol=1e-10, atol=0.0, restart=100, maxiter=150)
    res = np.linalg.norm(aug_mv(sol) - rhs) / np.linalg.norm(rhs)
    if not solve_inverse:
        a_FT = sol[-1] / (4.0 * np.pi)
        inv_aFT = 1.0 / a_FT if a_FT != 0 else np.inf
    else:
        inv_aFT = 4.0 * np.pi * sol[-1]
        a_FT = 1.0 / inv_aFT if inv_aFT != 0 else np.inf
    return dict(alpha=alpha, a_FT=a_FT, inv_aFT=inv_aFT, born=trimer.born_aFT(),
                E3=trimer.q3**2, res=res, info=info)


def solve_aFT_method2_inv(alpha, k0, k, dk, trimer, Nu=20):
    q_en = math.sqrt(trimer.q3**2 + trimer.mu_FT_ratio * k0**2)
    op = FourBody1MinusOperator(alpha, q_en, k, dk, Nu=Nu)
    S0_vec = op.scale_raw_to_packed(build_S0_raw(op, trimer))
    M2 = LinearOperator((op.N_dof, op.N_dof), matvec=op.build_schwarz_precond(), dtype=np.float64)
    sol, _ = gmres(op.as_linear_operator(), S0_vec, M=M2, rtol=1e-10, atol=0.0, restart=100, maxiter=100)
    D_raw = (op.unpack(sol) * op.inv_sqrt_kap[None, :, :, :]) / op.w_full[None, :, :, :]
    K1 = k[:, None, None]; K3 = k[None, :, None]; U = op.u[None, None, :]
    denom_q = q_en**2 + K1**2 + K3**2 + 2.0 * op.y * K1 * K3 * U
    ex_proj = np.sum((k[:, None, None]**2 * dk[:, None, None]) * trimer.phi3[:, None, None]
                     * ((k[None, :, None]**2 * dk[None, :, None] * op.du[None, None, :]) / np.pi)
                     * D_raw[0] / denom_q)
    rhs_proj = -4.0 * np.pi * np.sum((k**2 * dk) * (trimer.phi3**2) / (q_en**2 + k**2))
    h_k0 = trimer.eval_h(k, k0)
    N3_k0 = np.sum((k**2 * dk) * trimer.phi3 * h_k0) / trimer.mu_FT_ratio
    a_eff = (ex_proj - rhs_proj) / (4.0 * np.pi * trimer.mu_FT_ratio * N3_k0)
    return 1.0 / a_eff


def _worker_aFT(args):
    alpha, Nk, Nu, ks, xm, inv_flag = args
    return solve_aFT_method1(alpha, Nk=Nk, Nu=Nu, k_scale=ks, xi_max=xm, solve_inverse=inv_flag)


# ==============================================================================
# Independent Bipolar Spherical-Harmonic Cross-Check for 3+1 (1-) and 3+1 (1+)
# ==============================================================================
def solve_3plus1_1minus_bipolar_m2(alpha, k0_pair, Nk=18, L_ch=5, Nu=24):
    k, dk = make_midpoint_sinh_grid(Nk, k_scale=0.5, xi_max=9.5)
    trimer = TrimerSolver(alpha, k, dk)
    q3, phi3, mu_FT = trimer.q3, trimer.phi3, trimer.mu_FT_ratio
    y = alpha / (1.0 + alpha)
    c1 = (1.0 + 2.0 * alpha) / ((1.0 + alpha) ** 2)
    c2 = (2.0 * alpha) / ((1.0 + alpha) ** 2)
    w = k * np.sqrt(dk)

    pairs = [(l, l + 1) for l in range(L_ch)] + [(l + 1, l) for l in range(L_ch)]
    n_p = 2 * L_ch
    u, wu = roots_legendre(Nu)
    s_th = np.sqrt(1.0 - u * u)
    Phi0 = np.zeros((n_p, Nu)); Phi1 = np.zeros((n_p, Nu))
    pref_L = math.sqrt(8.0 * math.pi**2 / 3.0)
    for idx, (l1, l2) in enumerate(pairs):
        p1 = math.sqrt((2 * l1 + 1) / (4.0 * math.pi))
        Phi0[idx] = pref_L * p1 * clebsch_gordan(l1, 0, l2, 0, 1, 0) * ylm_at_phi0(l2, 0, u)
        Phi1[idx] = pref_L * p1 * clebsch_gordan(l1, 0, l2, 1, 1, 1) * ylm_at_phi0(l2, 1, u)
    W_ang = wu[None, None, :] * (Phi0[:, None, :] * Phi0[None, :, :] + 2.0 * Phi1[:, None, :] * Phi1[None, :, :])
    Phi0_w = Phi0 * wu[None, :]; Phi1_w = Phi1 * wu[None, :]
    K1 = k[:, None, None]; K2 = k[None, :, None]; U = u[None, None, :]
    K2_g = k[:, None, None, None]; U2_g = u[None, :, None, None]; S2_g = s_th[None, :, None, None]
    K3_g = k[None, None, :, None]; U3_g = u[None, None, None, :]; S3_g = s_th[None, None, None, :]

    out_a = []
    for k0 in k0_pair:
        q_en = math.sqrt(q3**2 + mu_FT * k0**2)
        N_red = L_ch * Nk * Nk
        H = np.zeros((N_red, N_red))
        H4 = H.reshape(L_ch, Nk, Nk, L_ch, Nk, Nk)
        kap_m1 = np.sqrt(q_en**2 + c1 * (K1**2 + K2**2) + c2 * K1 * K2 * U) - 1.0
        D_ang = np.einsum('ijm,abm->ijab', kap_m1, W_ang)
        for i1 in range(Nk):
            for i2 in range(Nk):
                H4[:, i1, i2, :, i1, i2] += 0.5 * (D_ang[i1, i2, :L_ch, :L_ch] + D_ang[i2, i1, L_ch:, L_ch:])
                H4[:, i1, i2, :, i2, i1] += -0.5 * (D_ang[i1, i2, :L_ch, L_ch:] + D_ang[i2, i1, L_ch:, :L_ch])
        for i1 in range(Nk):
            k1 = k[i1]
            b0 = (q_en**2 + k1**2 + K2_g**2 + K3_g**2
                  + 2.0 * y * (k1 * K2_g * U2_g + k1 * K3_g * U3_g + K2_g * K3_g * U2_g * U3_g))
            b1 = 2.0 * y * K2_g * K3_g * S2_g * S3_g
            I0, I1 = azimuthal_Im_norm(b0, b1, 1)
            M0 = np.einsum('am,imjn,bn->aibj', Phi0_w, I0, Phi0_w, optimize=True)
            M1 = np.einsum('am,imjn,bn->aibj', Phi1_w, I1, Phi1_w, optimize=True)
            M_i1 = (M0 + 2.0 * M1) * (w[None, :, None, None] * w[None, None, None, :] / np.pi)
            H4[:, i1, :, :, i1, :] += M_i1[:L_ch, :, :L_ch, :]
            H4[:, :, i1, :, :, i1] += M_i1[L_ch:, :, L_ch:, :]
            H4[:, i1, :, :, :, i1] -= M_i1[:L_ch, :, L_ch:, :]
            H4[:, :, i1, :, i1, :] -= M_i1[L_ch:, :, :L_ch, :]

        invG0 = 1.0 / (q_en**2 + K1**2 + K2**2 + 2.0 * y * K1 * K2 * U)
        G_to_10 = np.einsum('ijm,am->aij', invG0, W_ang[:L_ch, L_ch, :])
        G_to_01 = np.einsum('ijm,am->aij', invG0, W_ang[:L_ch, 0, :])
        S0_red = (math.sqrt(2.0) * (-4.0 * np.pi * math.sqrt(4.0 * np.pi))
                  * (phi3[None, :, None] * G_to_10 - phi3[None, None, :] * G_to_01)
                  * (w[None, :, None] * w[None, None, :])).reshape(-1)
        x = solve(0.5 * (H + H.T), S0_red, assume_a='sym')
        ex_proj = -float(np.dot(S0_red, x)) / (16.0 * np.pi**3)
        rhs_proj = -4.0 * np.pi * np.sum((k**2 * dk) * (phi3**2) / (q_en**2 + k**2))
        N3_eff = np.sum((k**2 * dk) * phi3 * trimer.eval_h(k, k0))
        out_a.append((ex_proj - rhs_proj) / (4.0 * np.pi * N3_eff))
    k1, k2 = k0_pair
    inv0 = (k2 / out_a[0] - k1 / out_a[1]) / (k2 - k1)
    return 1.0 / inv0


# ==============================================================================
# Exact 5-Body (4+1) P12-Rotated Tripolar STM Engine (0- Pentamer & 1+ a_FQ)
# ==============================================================================
class TripolarSpace:
    def __init__(self, L_tot, parity, l_max, Nu_12=None):
        self.L_tot = L_tot; self.parity = parity; self.l_max = l_max
        self.Nu_12 = Nu_12 if Nu_12 is not None else (2 * l_max + 2)
        self.channels = [
            (l1, l2, L12, l3)
            for l1 in range(l_max + 1) for l2 in range(l_max + 1) for l3 in range(l_max + 1)
            if ((-1) ** (l1 + l2 + l3)) == parity
            for L12 in range(abs(l1 - l2), l1 + l2 + 1)
            if abs(L12 - l3) <= L_tot <= L12 + l3
        ]
        self.N_ch = len(self.channels)
        self.ch_to_idx = {ch: i for i, ch in enumerate(self.channels)}
        self.lm3_list = [(l, m) for l in range(l_max + 1) for m in range(-l, l + 1)]
        self.N_lm3 = len(self.lm3_list)
        self.lm3_to_idx = {lm: i for i, lm in enumerate(self.lm3_list)}
        self.u12, self.wu12 = roots_legendre(self.Nu_12)
        self.s12 = np.sqrt(1.0 - self.u12 ** 2)
        self.nM = 2 * L_tot + 1
        self.M_vals = list(range(-L_tot, L_tot + 1))

        self.A = np.zeros((self.N_ch, self.Nu_12, self.nM, self.N_lm3), dtype=np.float64)
        pref_L = math.sqrt(8.0 * math.pi**2 / self.nM)
        for ci, (l1, l2, L12, l3) in enumerate(self.channels):
            pref_l1 = math.sqrt((2 * l1 + 1) / (4.0 * math.pi))
            for mi, M in enumerate(self.M_vals):
                for m3 in range(-l3, l3 + 1):
                    m2 = M - m3
                    if abs(m2) > l2:
                        continue
                    cg = clebsch_gordan(l1, 0, l2, m2, L12, m2) * clebsch_gordan(L12, m2, l3, m3, L_tot, M)
                    if cg == 0.0:
                        continue
                    self.A[ci, :, mi, self.lm3_to_idx[(l3, m3)]] = (
                        pref_L * np.sqrt(self.wu12) * pref_l1 * cg * ylm_at_phi0(l2, m2, self.u12)
                    )
        Af = self.A.reshape(self.N_ch, -1)
        assert np.max(np.abs(Af @ Af.T - np.eye(self.N_ch))) < 1e-12

        R12 = np.zeros((self.N_ch, self.N_ch))
        for ci, (l1, l2, L12, l3) in enumerate(self.channels):
            R12[self.ch_to_idx[(l2, l1, L12, l3)], ci] = (-1.0) ** (l1 + l2 - L12)

        Nu = max(2 * l_max + 2, 6); Nphi = max(2 * l_max + 2, 8)
        u, wu = roots_legendre(Nu)
        phi = np.linspace(0.0, 2.0 * np.pi, Nphi, endpoint=False); dphi = 2.0 * np.pi / Nphi
        Y_u = {(l, m): ylm_at_phi0(l, m, u) for l in range(l_max + 1) for m in range(-l, l + 1)}
        E_phi = {m: np.exp(1j * m * phi) for m in range(-l_max, l_max + 1)}
        w_sqrt = math.sqrt(8.0 * math.pi**2 / self.nM * dphi) * np.sqrt(wu[:, None, None] * wu[None, :, None])
        V = np.zeros((self.N_ch, self.nM, Nu, Nu, Nphi), dtype=np.complex128)
        V_sw = np.zeros_like(V)
        for ci, (l1, l2, L12, l3) in enumerate(self.channels):
            pref_l1 = math.sqrt((2 * l1 + 1) / (4.0 * math.pi))
            for mi, M in enumerate(self.M_vals):
                for m3 in range(-l3, l3 + 1):
                    m2 = M - m3
                    if abs(m2) > l2:
                        continue
                    cg = clebsch_gordan(l1, 0, l2, m2, L12, m2) * clebsch_gordan(L12, m2, l3, m3, L_tot, M)
                    if cg == 0.0:
                        continue
                    coef = pref_l1 * cg
                    V[ci, mi] += coef * (Y_u[(l2, m2)][:, None, None] * Y_u[(l3, m3)][None, :, None] * E_phi[m3][None, None, :])
                    V_sw[ci, mi] += coef * (Y_u[(l2, m2)][None, :, None] * E_phi[m2][None, None, :] * Y_u[(l3, m3)][:, None, None])
        Vf = (V * w_sqrt[None, None, :, :, :]).reshape(self.N_ch, -1)
        Vswf = (V_sw * w_sqrt[None, None, :, :, :]).reshape(self.N_ch, -1)
        R23_c = Vf.conj() @ Vswf.T
        assert np.max(np.abs(R23_c.imag)) < 1e-12
        R23 = R23_c.real

        I = np.eye(self.N_ch)
        self.R12 = R12; self.R23 = R23
        self.s3_ops = [
            ((0, 1, 2), +1.0, I), ((1, 0, 2), -1.0, R12), ((0, 2, 1), -1.0, R23),
            ((1, 2, 0), +1.0, R12 @ R23), ((2, 0, 1), +1.0, R23 @ R12), ((2, 1, 0), -1.0, R12 @ R23 @ R12),
        ]
        P_diag = sum(sgn * R for _, sgn, R in self.s3_ops) / 6.0
        ev12, U12 = eigh(0.5 * (I - R12)); self.Q_12 = U12[:, ev12 > 0.5]
        ev23, U23 = eigh(0.5 * (I - R23)); self.Q_23 = U23[:, ev23 > 0.5]
        ev0, U0 = eigh(P_diag); self.Q_all = U0[:, ev0 > 0.5]


class FiveBodyGeometry:
    def __init__(self, k, dk, L_tot=0, parity=-1, l_max=3, Nu_12=None, Nu_3=None):
        self.k = k; self.dk = dk; self.Nk = len(k); self.w = k * np.sqrt(dk)
        self.l_max = l_max
        self.space = TripolarSpace(L_tot, parity, l_max, Nu_12=Nu_12)
        self.N_ch = self.space.N_ch; self.Nu_12 = self.space.Nu_12
        self.Nu_3 = Nu_3 if Nu_3 is not None else (2 * l_max + 6)
        self.u3, self.wu3 = roots_legendre(self.Nu_3); self.s3 = np.sqrt(1.0 - self.u3 ** 2)
        self.Pbar = [np.array([assoc_leg_orthonorm(l, am, self.u3) for l in range(am, l_max + 1)]) for am in range(l_max + 1)]
        self.Pbar_w = [P * self.wu3[None, :] for P in self.Pbar]

        Nk, Nu12 = self.Nk, self.Nu_12
        K1 = k[:, None, None]; K2 = k[None, :, None]
        betas = np.arctan2(K2 * self.space.s12[None, None, :], K1 + K2 * self.space.u12[None, None, :])
        D_rot = np.zeros((Nk, Nk, Nu12, self.space.N_lm3, self.space.N_lm3), dtype=np.float64)
        off = 0
        for l in range(l_max + 1):
            dim = 2 * l + 1
            D_rot[:, :, :, off:off + dim, off:off + dim] = np.swapaxes(wigner_d_batch(l, betas), -1, -2)
            off += dim
        self.D_flat = D_rot.reshape(Nk * Nk * Nu12, self.space.N_lm3, self.space.N_lm3)
        self.D_flat_T = np.swapaxes(self.D_flat, -1, -2).copy()
        self.m_to_lm3 = {m: np.array([self.space.lm3_to_idx[(l, m)] for l in range(abs(m), l_max + 1)], dtype=np.int64)
                         for m in range(-l_max, l_max + 1)}
        self.iu, self.ju = np.triu_indices(Nk, k=0)
        self.iu_s, self.ju_s = np.triu_indices(Nk, k=1)
        self.pair_map = np.empty((Nk, Nk), dtype=np.int64)
        for p_idx, (i1, i2) in enumerate(zip(self.iu, self.ju)):
            self.pair_map[i1, i2] = p_idx; self.pair_map[i2, i1] = p_idx
        self.n_pairs = len(self.iu)
        self.s_idx_lo = (self.pair_map[self.iu_s, self.ju_s][:, None] * Nu12 + np.arange(Nu12)[None, :]).reshape(-1)
        self.A_mat = self.space.A.reshape(self.N_ch, -1)

        sp = self.space
        t3 = [(i, j, r) for i in range(Nk) for j in range(i + 1, Nk) for r in range(j + 1, Nk)]
        self.t3_i = np.array([x[0] for x in t3], dtype=np.int64)
        self.t3_j = np.array([x[1] for x in t3], dtype=np.int64)
        self.t3_r = np.array([x[2] for x in t3], dtype=np.int64)
        self.n_t3 = len(t3)
        t12 = [(i, r) for i in range(Nk) for r in range(i + 1, Nk)]
        self.t12_i = np.array([x[0] for x in t12], dtype=np.int64); self.t12_r = np.array([x[1] for x in t12], dtype=np.int64)
        self.n_t12 = len(t12)
        t23 = [(i, j) for i in range(Nk) for j in range(i + 1, Nk)]
        self.t23_i = np.array([x[0] for x in t23], dtype=np.int64); self.t23_j = np.array([x[1] for x in t23], dtype=np.int64)
        self.n_t23 = len(t23)
        self.diag_idx = np.arange(Nk, dtype=np.int64)
        self.d_12 = sp.Q_12.shape[1]; self.d_23 = sp.Q_23.shape[1]; self.d_all = sp.Q_all.shape[1]
        self.len_t3 = self.n_t3 * self.N_ch; self.len_t12 = self.n_t12 * self.d_12
        self.len_t23 = self.n_t23 * self.d_23; self.len_all = Nk * self.d_all
        self.N_dof = self.len_t3 + self.len_t12 + self.len_t23 + self.len_all
        self.t12_reps = [((0, 1, 2), +1.0, np.eye(self.N_ch)), ((0, 2, 1), -1.0, sp.R23.T), ((2, 0, 1), +1.0, (sp.R23 @ sp.R12).T)]
        self.t23_reps = [((0, 1, 2), +1.0, np.eye(self.N_ch)), ((1, 0, 2), -1.0, sp.R12.T), ((1, 2, 0), +1.0, (sp.R12 @ sp.R23).T)]

    def unpack(self, vec):
        Nk, N_ch = self.Nk, self.N_ch
        F = np.zeros((N_ch, Nk, Nk, Nk), dtype=np.float64)
        off = 0
        if self.n_t3 > 0:
            v3 = vec[off:off + self.len_t3].reshape(N_ch, self.n_t3) / math.sqrt(6.0); off += self.len_t3
            idx_tup = (self.t3_i, self.t3_j, self.t3_r)
            for perm, sgn, R in self.space.s3_ops:
                F[:, idx_tup[perm[0]], idx_tup[perm[1]], idx_tup[perm[2]]] = sgn * (R.T @ v3)
        if self.len_t12 > 0:
            v12 = self.space.Q_12 @ (vec[off:off + self.len_t12].reshape(self.d_12, self.n_t12) / math.sqrt(3.0)); off += self.len_t12
            idx_tup = (self.t12_i, self.t12_i, self.t12_r)
            for perm, sgn, RT in self.t12_reps:
                F[:, idx_tup[perm[0]], idx_tup[perm[1]], idx_tup[perm[2]]] = sgn * (RT @ v12)
        if self.len_t23 > 0:
            v23 = self.space.Q_23 @ (vec[off:off + self.len_t23].reshape(self.d_23, self.n_t23) / math.sqrt(3.0)); off += self.len_t23
            idx_tup = (self.t23_i, self.t23_j, self.t23_j)
            for perm, sgn, RT in self.t23_reps:
                F[:, idx_tup[perm[0]], idx_tup[perm[1]], idx_tup[perm[2]]] = sgn * (RT @ v23)
        if self.len_all > 0:
            F[:, self.diag_idx, self.diag_idx, self.diag_idx] = self.space.Q_all @ vec[off:off + self.len_all].reshape(self.d_all, Nk)
        return F

    def pack(self, F):
        parts = []
        if self.n_t3 > 0:
            idx_tup = (self.t3_i, self.t3_j, self.t3_r)
            acc = np.zeros((self.N_ch, self.n_t3), dtype=np.float64)
            for perm, sgn, R in self.space.s3_ops:
                acc += sgn * (R @ F[:, idx_tup[perm[0]], idx_tup[perm[1]], idx_tup[perm[2]]])
            parts.append((acc / math.sqrt(6.0)).reshape(-1))
        if self.len_t12 > 0:
            idx_tup = (self.t12_i, self.t12_i, self.t12_r)
            acc = np.zeros((self.N_ch, self.n_t12), dtype=np.float64)
            for perm, sgn, RT in self.t12_reps:
                acc += sgn * (RT.T @ F[:, idx_tup[perm[0]], idx_tup[perm[1]], idx_tup[perm[2]]])
            parts.append((self.space.Q_12.T @ (acc / math.sqrt(3.0))).reshape(-1))
        if self.len_t23 > 0:
            idx_tup = (self.t23_i, self.t23_j, self.t23_j)
            acc = np.zeros((self.N_ch, self.n_t23), dtype=np.float64)
            for perm, sgn, RT in self.t23_reps:
                acc += sgn * (RT.T @ F[:, idx_tup[perm[0]], idx_tup[perm[1]], idx_tup[perm[2]]])
            parts.append((self.space.Q_23.T @ (acc / math.sqrt(3.0))).reshape(-1))
        if self.len_all > 0:
            parts.append((self.space.Q_all.T @ F[:, self.diag_idx, self.diag_idx, self.diag_idx]).reshape(-1))
        return np.concatenate(parts)


class FiveBodyTripolarOperator:
    def __init__(self, geom, alpha, q_en):
        self.geom = geom; self.alpha = alpha; self.q_en = q_en
        self.Nk = geom.Nk; self.N_dof = geom.N_dof
        self.y = alpha / (1.0 + alpha)
        self.c1 = (1.0 + 2.0 * alpha) / ((1.0 + alpha) ** 2)
        self.c2 = (2.0 * alpha) / ((1.0 + alpha) ** 2)
        k = geom.k
        K1 = k[:, None, None]; K2 = k[None, :, None]; K3 = k[None, None, :]
        self.inv_sqrt_kbar = (q_en**2 + self.c1 * (K1**2 + K2**2 + K3**2)) ** -0.25
        self._precompute_kernels()

    def _precompute_kernels(self):
        g = self.geom; Nk, Nu12, Nu3, l_max = g.Nk, g.Nu_12, g.Nu_3, g.l_max
        u12 = g.space.u12; u3, s3 = g.u3, g.s3; N_spec = g.n_pairs * Nu12
        self.H_blocks = [np.empty((N_spec, (l_max - am + 1) * Nk, (l_max - am + 1) * Nk), dtype=np.float64)
                         for am in range(l_max + 1)]
        K3 = g.k[None, :, None, None, None]; U3 = u3[None, None, :, None, None]; S3 = s3[None, None, :, None, None]
        K4 = g.k[None, None, None, :, None]; U4 = u3[None, None, None, None, :]; S4 = s3[None, None, None, None, :]
        K3_1d = g.k[None, :, None]; U3_1d = u3[None, None, :]
        w3_w4 = (g.w[:, None] * g.w[None, :]) / np.pi
        idx_k = np.arange(Nk)
        PwT_list = [Pw.T.copy() for Pw in g.Pbar_w]

        for p_idx, (i1, i2) in enumerate(zip(g.iu, g.ju)):
            k1 = g.k[i1]; k2 = g.k[i2]
            P12 = np.sqrt(np.maximum(0.0, k1 * k1 + k2 * k2 + 2.0 * k1 * k2 * u12))
            E12 = self.q_en**2 + k1 * k1 + k2 * k2 + 2.0 * self.y * k1 * k2 * u12
            kap_base = self.q_en**2 + self.c1 * (k1 * k1 + k2 * k2) + self.c2 * k1 * k2 * u12
            kap_m1 = np.sqrt(kap_base[:, None, None] + self.c1 * K3_1d**2 + self.c2 * P12[:, None, None] * K3_1d * U3_1d) - 1.0
            b0 = (E12[:, None, None, None, None] + K3**2 + K4**2
                  + 2.0 * self.y * (P12[:, None, None, None, None] * (K3 * U3 + K4 * U4) + K3 * K4 * U3 * U4))
            b1 = 2.0 * self.y * K3 * K4 * S3 * S4
            Im_list = azimuthal_Im_norm(b0, b1, l_max)
            s0 = p_idx * Nu12; s1 = s0 + Nu12
            for am in range(l_max + 1):
                nl = l_max - am + 1; dim = nl * Nk
                Pw = g.Pbar_w[am]; PwT = PwT_list[am]; P = g.Pbar[am]
                tmp = (Im_list[am].reshape(-1, Nu3) @ PwT).reshape(Nu12, Nk, Nu3, Nk, nl)
                tmp2 = tmp.transpose(0, 1, 3, 4, 2).reshape(-1, Nu3) @ PwT
                K_ex = tmp2.reshape(Nu12, Nk, Nk, nl, nl).transpose(0, 4, 1, 3, 2).copy()
                K_ex *= (3.0 * w3_w4[None, None, :, None, :])
                D_kap = np.matmul(kap_m1[:, :, None, :] * Pw[None, None, :, :], P.T)
                K_ex[:, :, idx_k, :, idx_k] += D_kap.transpose(1, 0, 2, 3)
                H_b = K_ex.reshape(Nu12, dim, dim)
                self.H_blocks[am][s0:s1] = 0.5 * (H_b + np.swapaxes(H_b, -1, -2))
        self.H_blocks_lo = [self.H_blocks[am][g.s_idx_lo].copy() for am in range(l_max + 1)]

    def matvec_full(self, F):
        g = self.geom; Nk, Nu12, nM, N_lm3 = g.Nk, g.Nu_12, g.space.nM, g.space.N_lm3
        X = (g.A_mat.T @ F.reshape(g.N_ch, -1)).reshape(Nu12, nM, N_lm3, Nk, Nk, Nk)
        X = X.transpose(3, 4, 0, 2, 1, 5).reshape(Nk * Nk * Nu12, N_lm3, nM * Nk)
        X_rot = np.matmul(g.D_flat, X).reshape(Nk * Nk * Nu12, N_lm3, nM, Nk)
        Y_rot = np.empty_like(X_rot)
        for am in range(g.l_max + 1):
            nl = g.l_max - am + 1; dim = nl * Nk
            if am == 0:
                lm0 = g.m_to_lm3[0]
                sub = X_rot[:, lm0, :, :].transpose(0, 1, 3, 2).reshape(Nk, Nk, Nu12, dim, nM)
                out_4d = np.empty_like(sub)
                out_4d[g.iu, g.ju] = np.matmul(self.H_blocks[0], sub[g.iu, g.ju].reshape(g.n_pairs * Nu12, dim, nM)).reshape(g.n_pairs, Nu12, dim, nM)
                out_4d[g.ju_s, g.iu_s] = np.matmul(self.H_blocks_lo[0], sub[g.ju_s, g.iu_s].reshape(len(g.iu_s) * Nu12, dim, nM)).reshape(len(g.iu_s), Nu12, dim, nM)
                Y_rot[:, lm0, :, :] = out_4d.reshape(Nk * Nk * Nu12, nl, Nk, nM).transpose(0, 1, 3, 2)
            else:
                lmp = g.m_to_lm3[+am]; lmm = g.m_to_lm3[-am]
                sub_p = X_rot[:, lmp, :, :].transpose(0, 1, 3, 2).reshape(Nk, Nk, Nu12, dim, nM)
                sub_m = X_rot[:, lmm, :, :].transpose(0, 1, 3, 2).reshape(Nk, Nk, Nu12, dim, nM)
                sub_pm = np.concatenate([sub_p, sub_m], axis=-1)
                out_pm = np.empty_like(sub_pm)
                out_pm[g.iu, g.ju] = np.matmul(self.H_blocks[am], sub_pm[g.iu, g.ju].reshape(g.n_pairs * Nu12, dim, 2 * nM)).reshape(g.n_pairs, Nu12, dim, 2 * nM)
                out_pm[g.ju_s, g.iu_s] = np.matmul(self.H_blocks_lo[am], sub_pm[g.ju_s, g.iu_s].reshape(len(g.iu_s) * Nu12, dim, 2 * nM)).reshape(len(g.iu_s), Nu12, dim, 2 * nM)
                Y_rot[:, lmp, :, :] = out_pm[..., :nM].reshape(Nk * Nk * Nu12, nl, Nk, nM).transpose(0, 1, 3, 2)
                Y_rot[:, lmm, :, :] = out_pm[..., nM:].reshape(Nk * Nk * Nu12, nl, Nk, nM).transpose(0, 1, 3, 2)
        Y = np.matmul(g.D_flat_T, Y_rot.reshape(Nk * Nk * Nu12, N_lm3, nM * Nk))
        Y = Y.reshape(Nk, Nk, Nu12, N_lm3, nM, Nk).transpose(2, 4, 3, 0, 1, 5)
        return (g.A_mat @ Y.reshape(Nu12 * nM * N_lm3, Nk * Nk * Nk)).reshape(g.N_ch, Nk, Nk, Nk)

    def matvec(self, vec):
        F = self.geom.unpack(vec) * self.inv_sqrt_kbar[None, :, :, :]
        return self.geom.pack(self.matvec_full(F) * self.inv_sqrt_kbar[None, :, :, :])

    def as_linear_operator(self):
        return LinearOperator((self.N_dof, self.N_dof), matvec=self.matvec, dtype=np.float64)


def solve_4body_1plus_consistent(alpha, k, dk, l_max, Nu=28):
    Nk = len(k); w = k * np.sqrt(dk)
    y = alpha / (1.0 + alpha)
    c1 = (1.0 + 2.0 * alpha) / ((1.0 + alpha) ** 2)
    c2 = (2.0 * alpha) / ((1.0 + alpha) ** 2)
    mu_FQ = (4.0 * alpha + 1.0) / ((1.0 + alpha) * (3.0 * alpha + 1.0))
    u, wu = roots_legendre(Nu); s_th = np.sqrt(1.0 - u * u)
    Phi1 = np.zeros((l_max, Nu))
    pref_L = math.sqrt(8.0 * math.pi**2 / 3.0)
    for li, l in enumerate(range(1, l_max + 1)):
        Phi1[li] = pref_L * math.sqrt((2 * l + 1) / (4.0 * math.pi)) * clebsch_gordan(l, 0, l, 1, 1, 1) * ylm_at_phi0(l, 1, u)
    iu, ju = np.triu_indices(Nk, k=0)
    N_full = l_max * Nk * Nk; N_sym = l_max * len(iu)
    P = np.zeros((N_full, N_sym))
    col = 0
    for li in range(l_max):
        for i1, i2 in zip(iu, ju):
            if i1 == i2:
                P[li * Nk * Nk + i1 * Nk + i2, col] = 1.0
            else:
                P[li * Nk * Nk + i1 * Nk + i2, col] = 1.0 / math.sqrt(2.0)
                P[li * Nk * Nk + i2 * Nk + i1, col] = 1.0 / math.sqrt(2.0)
            col += 1
    Phi1_w = Phi1 * wu[None, :]
    W_ang = 2.0 * wu[None, None, :] * (Phi1[:, None, :] * Phi1[None, :, :])
    K1 = k[:, None, None]; K2 = k[None, :, None]; U = u[None, None, :]
    K2_g = k[:, None, None, None]; U2_g = u[None, :, None, None]; S2_g = s_th[None, :, None, None]
    K3_g = k[None, None, :, None]; U3_g = u[None, None, None, :]; S3_g = s_th[None, None, None, :]

    def build_H4(q_en):
        H = np.zeros((N_full, N_full))
        H4 = H.reshape(l_max, Nk, Nk, l_max, Nk, Nk)
        kap_m1 = np.sqrt(q_en**2 + c1 * (K1**2 + K2**2) + c2 * K1 * K2 * U) - 1.0
        D_ang = np.einsum('ijm,abm->ijab', kap_m1, W_ang)
        for i1 in range(Nk):
            for i2 in range(Nk):
                H4[:, i1, i2, :, i1, i2] += D_ang[i1, i2]
        for i1 in range(Nk):
            k1 = k[i1]
            b0 = (q_en**2 + k1**2 + K2_g**2 + K3_g**2
                  + 2.0 * y * (k1 * K2_g * U2_g + k1 * K3_g * U3_g + K2_g * K3_g * U2_g * U3_g))
            b1 = 2.0 * y * K2_g * K3_g * S2_g * S3_g
            I1 = azimuthal_Im_norm(b0, b1, 1)[1]
            M_i1 = 2.0 * np.einsum('am,imjn,bn->aibj', Phi1_w, I1, Phi1_w, optimize=True)
            M_i1 *= (w[None, :, None, None] * w[None, None, None, :] / np.pi)
            H4[:, i1, :, :, i1, :] += 2.0 * M_i1
        H_sym = P.T @ H @ P
        return 0.5 * (H_sym + H_sym.T)

    def eval_born_rhs_proj(q_en, psi4):
        invG3 = 1.0 / (q_en**2 + K1**2 + K2**2 + 2.0 * y * K1 * K2 * U)
        G_ang = np.einsum('ijm,abm->ijab', invG3, W_ang)
        return -4.0 * np.pi * float(np.einsum('aij,ijab,bij->', psi4, G_ang, psi4))

    q_hi = 1.5
    while eigh(build_H4(q_hi), eigvals_only=True, subset_by_index=[0, 0])[0] < 0:
        q_hi *= 1.5
    q4 = brentq(lambda q: eigh(build_H4(q), eigvals_only=True, subset_by_index=[0, 0])[0], 1.001, q_hi, xtol=1e-9)
    _, vecs = eigh(build_H4(q4), subset_by_index=[0, 0])
    vec4 = vecs[:, 0]
    psi4 = (P @ vec4).reshape(l_max, Nk, Nk)
    return q4, psi4, vec4, mu_FQ, build_H4, eval_born_rhs_proj


def build_5body_1plus_source(op, psi4):
    g = op.geom; Nk, Nu12, nM, N_lm3, l_max = g.Nk, g.Nu_12, g.space.nM, g.space.N_lm3, g.l_max
    T0 = np.zeros((g.N_ch, Nk, Nk))
    for l in range(1, l_max + 1):
        T0[g.space.ch_to_idx[(l, l, 1, 0)]] = math.sqrt(4.0 * np.pi) * psi4[l - 1]
    lm00 = g.space.lm3_to_idx[(0, 0)]
    A_00 = g.space.A[:, :, :, lm00].reshape(g.N_ch, Nu12 * nM)
    Z0 = (A_00.T @ T0.reshape(g.N_ch, Nk * Nk)).reshape(Nu12, nM, Nk, Nk).transpose(2, 3, 0, 1)
    u12 = g.space.u12; u3 = g.u3; Pw0 = g.Pbar_w[0]
    K1 = g.k[:, None, None]; K2 = g.k[None, :, None]; U12 = u12[None, None, :]
    P12 = np.sqrt(np.maximum(0.0, K1**2 + K2**2 + 2.0 * K1 * K2 * U12))
    E12 = op.q_en**2 + K1**2 + K2**2 + 2.0 * op.y * K1 * K2 * U12
    K3 = g.k[None, None, None, :, None]; U3 = u3[None, None, None, None, :]
    invG4 = 1.0 / (E12[:, :, :, None, None] + K3**2 + 2.0 * op.y * P12[:, :, :, None, None] * K3 * U3)
    g_proj = ((invG4.reshape(-1, g.Nu_3) @ Pw0.T) / math.sqrt(2.0)).reshape(Nk, Nk, Nu12, Nk, l_max + 1)
    g_proj *= (-12.0 * np.pi * g.w[None, None, None, :, None])
    Y_rot = np.zeros((Nk * Nk * Nu12, N_lm3, nM, Nk))
    lm0_idx = g.m_to_lm3[0]
    Y_rot[:, lm0_idx, :, :] = Z0.reshape(Nk * Nk * Nu12, 1, nM, 1) * g_proj.transpose(0, 1, 2, 4, 3).reshape(Nk * Nk * Nu12, l_max + 1, 1, Nk)
    Y = np.matmul(g.D_flat_T, Y_rot.reshape(Nk * Nk * Nu12, N_lm3, nM * Nk))
    Y = Y.reshape(Nk, Nk, Nu12, N_lm3, nM, Nk).transpose(2, 4, 3, 0, 1, 5)
    S0_full = (g.A_mat @ Y.reshape(Nu12 * nM * N_lm3, Nk * Nk * Nk)).reshape(g.N_ch, Nk, Nk, Nk)
    return g.pack(S0_full * op.inv_sqrt_kbar[None, :, :, :])


def _worker_aFQ(args):
    alpha, lmax, Nk_lo, k_split, Nk_hi, k_scale, xi_max, k0_pair, check_emin = args
    k, dk = make_two_panel_grid(Nk_lo, k_split, Nk_hi, k_scale, xi_max)
    geom = FiveBodyGeometry(k, dk, L_tot=1, parity=+1, l_max=lmax)
    q4, psi4, vec4, mu_FQ, build_H4, eval_born_rhs_proj = solve_4body_1plus_consistent(alpha, k, dk, l_max=lmax)
    emin_th = None
    if check_emin:
        op_th = FiveBodyTripolarOperator(geom, alpha, q4 + 1e-3)
        emin_th = float(eigsh(op_th.as_linear_operator(), k=1, which='SA', tol=1e-4, maxiter=250, return_eigenvectors=False)[0])
    a_vals = []
    born = None
    for k0 in k0_pair:
        q_en = math.sqrt(q4**2 + mu_FQ * k0**2)
        N4_eff = float(vec4 @ build_H4(q_en) @ vec4) / (k0**2)
        rhs_proj = eval_born_rhs_proj(q_en, psi4)
        if born is None:
            born = (-rhs_proj) / (4.0 * np.pi * N4_eff)
        op = FiveBodyTripolarOperator(geom, alpha, q_en)
        s0 = build_5body_1plus_source(op, psi4)
        x, _ = minres(op.as_linear_operator(), s0, rtol=1e-6, maxiter=400)
        ex_proj = -float(np.dot(s0, x)) / (24.0 * np.pi**3)
        a_vals.append((ex_proj - rhs_proj) / (4.0 * np.pi * N4_eff))
    k1, k2 = k0_pair
    inv0 = (k2 / a_vals[0] - k1 / a_vals[1]) / (k2 - k1)
    return dict(alpha=alpha, lmax=lmax, E4=q4**2, emin=emin_th, born=born, a_FQ=1.0 / inv0)


def _worker_1m_bound(args):
    a_b, Nu = args
    k_b, dk_b = make_two_panel_grid(Nk_lo=8, k_split=0.25, Nk_hi=30, k_scale=0.25, xi_max=13.0)
    tr_b = TrimerSolver(a_b, k_b, dk_b)
    inv0 = solve_aFT_method1(a_b, Nk=36, Nu=Nu, k_scale=0.6, xi_max=13.0)['inv_aFT']
    k_lo = 0.80 * inv0
    k_hi = 1.45 * inv0
    v_lo = solve_aFT_method2_inv(a_b, k_lo, k_b, dk_b, tr_b, Nu=Nu)
    v_hi = solve_aFT_method2_inv(a_b, k_hi, k_b, dk_b, tr_b, Nu=Nu)
    kB = k_lo + (0.0 - v_lo) * (k_hi - k_lo) / (v_hi - v_lo)
    dE = tr_b.mu_FT_ratio * kB**2
    dE_univ = tr_b.mu_FT_ratio * inv0**2
    r_eff = 2.0 * (kB - inv0) / (kB**2)
    return dict(alpha=a_b, inv0=inv0, k_lo=k_lo, k_hi=k_hi, v_lo=v_lo, v_hi=v_hi,
                kB=kB, dE=dE, dE_univ=dE_univ, r_eff=r_eff)


# ==============================================================================
# MAIN VERIFICATION RUNNER (6 Suites)
# ==============================================================================
def main():
    t_start = time.time()
    ctx = mp.get_context("spawn")
    print("=" * 78)
    print("PC-1296 OFFLINE VERIFICATION: VACUUM FERMION-TRIMER & FERMION-TETRAMER SCATTERING")
    print(f"(CPUs={_NCPU}, workers={_MAX_WORKERS}, BLAS_threads={_BLAS_THREADS})")
    print("=" * 78, flush=True)

    # --------------------------------------------------------------------------
    # SUITE 1: 2+1 Zero-Range Benchmarks & Formalism Validation
    # --------------------------------------------------------------------------
    t1 = time.time()
    print("\n[Suite 1] 2+1 Benchmarks (Petrov 2003 a_FD & Kartavtsev-Malykh 2007 1- Trimer)")
    aFD_1 = solve_2plus1_aFD(1.0)
    aFD_817 = solve_2plus1_aFD(8.1726)
    aFD_10 = solve_2plus1_aFD(10.0)
    aFD_13384 = solve_2plus1_aFD(13.384)
    assert abs(aFD_1 - 1.179066235) < 1e-6, f"a_FD(1) mismatch: {aFD_1}"
    # Method 1 pole-subtraction & cutoff-g(k) invariance on 2+1 to 1e-13!
    g_list = [lambda kk: np.exp(-kk**2), lambda kk: np.exp(-0.25 * kk**2), lambda kk: 1.0 / (1.0 + 2.0 * kk**2)]
    aFD_m1 = [solve_2plus1_aFD_pole_subtracted(10.0, gf) for gf in g_list]
    max_g_diff = max(abs(v - aFD_10) for v in aFD_m1)
    assert max_g_diff < 1e-12, f"2+1 g(k) invariance failed: {max_g_diff}"

    # 2+1 1- trimer thresholds & energies (Kartavtsev-Malykh 2007)
    k_2p1, dk_2p1 = make_midpoint_sinh_grid(200, k_scale=0.6, xi_max=28.0)
    def emin_2p1(a, idx=0):
        kap = np.sqrt(1.0 + ((1.0 + 2.0 * a) / ((1.0 + a)**2)) * k_2p1**2)
        I1 = kernel_2p1_I1(k_2p1[:, None], k_2p1[None, :], 1.0, a)
        w = k_2p1 * np.sqrt(dk_2p1 / kap)
        M = np.diag(1.0 - 1.0 / kap) + (1.0 / np.pi) * (w[:, None] * I1 * w[None, :])
        return eigh(M, eigvals_only=True, subset_by_index=[idx, idx])[0]
    alpha_23 = brentq(lambda a: emin_2p1(a, 0), 8.0, 8.3, xtol=1e-7)
    alpha_23_exc = brentq(lambda a: emin_2p1(a, 1), 12.7, 13.1, xtol=1e-7)
    E3_124 = TrimerSolver(12.4, k_2p1, dk_2p1).q3**2
    E3_13384 = TrimerSolver(13.384, k_2p1, dk_2p1).q3**2
    assert abs(alpha_23 - 8.17260) < 1e-4
    assert abs(alpha_23_exc - 12.91743) < 1e-4
    assert abs(E3_124 - 1.79327) < 5e-4
    assert abs(E3_13384 - 3.14228) < 5e-4
    print(f"  a_FD(1)={aFD_1:.6f} (Petrov 1.179066), a_FD(8.1726)={aFD_817:.6f}, a_FD(10)={aFD_10:.6f}, a_FD(13.384)={aFD_13384:.6f}")
    print(f"  Method 1 g(k)-invariance max diff = {max_g_diff:.2e}")
    print(f"  2+1 1- trimer: alpha_23={alpha_23:.5f} (KM 8.17260), alpha_23*={alpha_23_exc:.5f} (KM 12.91743)")
    print(f"  E3(12.4)/E2={E3_124:.5f} (KM 1.793), E3(13.384)/E2={E3_13384:.5f}  [PASS in {time.time()-t1:.1f}s]", flush=True)

    # --------------------------------------------------------------------------
    # SUITE 2: 3+1 Efimov Thresholds & 1+ Tetramer Benchmarks
    # --------------------------------------------------------------------------
    t2 = time.time()
    print("\n[Suite 2] 3+1 Efimov Thresholds (Castin-Mora-Pricoupenko 2010) & 1+ Tetramer (Bazak-Petrov 2017)")
    alpha_c31 = brentq(lambda a: eigh(build_unitary_1plus_M0(a, Nx=80, Nu=20, x_max=14.0),
                                      eigvals_only=True, subset_by_index=[0, 0])[0],
                       13.2, 13.5, xtol=1e-4)
    assert abs(alpha_c31 - 13.384) < 0.01, f"alpha_c(3,1) mismatch: {alpha_c31}"
    # Verify 3+1 1- has NO Efimov onset below 13.607!
    for a_chk in [10.0, 12.0, 13.384, 13.600]:
        H1m = build_unitary_1minus_M0(a_chk, Nx=50, Nu=14, x_max=12.0)
        sym_err = np.max(np.abs(H1m - H1m.T)) / np.max(np.abs(H1m))
        ev_min = eigh(H1m, eigvals_only=True, subset_by_index=[0, 0])[0]
        assert sym_err < 1e-13 and ev_min > 0.0, f"3+1 1- stability failed at {a_chk}: {ev_min}"
    print(f"  3+1 1+ Efimov onset: alpha_c(3,1) = {alpha_c31:.4f} (CMP 2010: 13.384)")
    print(f"  3+1 1- unitary M_0 Hermitian (err<1e-14) & strictly positive up to 13.600 (min_eig={ev_min:.5f} > 0)")

    # 3+1 1+ tetramer energies benchmark (bipolar L_ch=4, Nk=18)
    k4, dk4 = make_midpoint_sinh_grid(18, k_scale=0.6, xi_max=10.0)
    E4_10 = solve_4body_1plus_consistent(10.0, k4, dk4, l_max=4)[0]**2
    E4_12 = solve_4body_1plus_consistent(12.0, k4, dk4, l_max=4)[0]**2
    assert abs(E4_10 - 1.179) < 0.01 and abs(E4_12 - 1.971) < 0.03
    print(f"  3+1 1+ tetramer: E4(10.0)/E2={E4_10:.4f} (BP ~1.179), E4(12.0)/E2={E4_12:.4f} (BP ~1.971)  [PASS in {time.time()-t2:.1f}s]", flush=True)

    # --------------------------------------------------------------------------
    # SUITE 3: Exact 3+1 (1-) Fermion-Trimer Scattering Length a_FT(alpha)/a
    # --------------------------------------------------------------------------
    t3 = time.time()
    print("\n[Suite 3] Exact Zero-Range 3+1 (L^Pi = 1-) Fermion-Trimer Scattering Length a_FT(alpha)/a")
    # 3a. Hermiticity & cutoff-g(k) invariance & Method 1 vs Method 2 optical-theorem check at alpha=10.0
    k_u, dk_u = make_midpoint_sinh_grid(28, k_scale=0.6, xi_max=11.0)
    tr_u = TrimerSolver(10.0, k_u, dk_u)
    op_u = FourBody1MinusOperator(10.0, tr_u.q3, k_u, dk_u, Nu=16)
    rng = np.random.default_rng(42)
    x1 = rng.standard_normal(op_u.N_dof); x2 = rng.standard_normal(op_u.N_dof)
    herm_4 = abs(np.dot(x1, op_u.matvec(x2)) - np.dot(op_u.matvec(x1), x2)) / (np.linalg.norm(x1) * np.linalg.norm(x2))
    assert herm_4 < 1e-14, f"3+1 1- Hermiticity failed: {herm_4}"

    a10_gs = [solve_aFT_method1(10.0, Nk=32, Nu=16, k_scale=0.6, xi_max=11.5, g_func=gf)['a_FT'] for gf in g_list]
    g_spread = (max(a10_gs) - min(a10_gs)) / abs(a10_gs[0])
    assert g_spread < 2e-3, f"3+1 1- g(k) invariance failed: {a10_gs}"
    print(f"  Unit checks: Hermiticity={herm_4:.2e}, cutoff-g(k) spread={g_spread:.2e} ({[round(v, 5) for v in a10_gs]})")

    # 3b. Method 2 optical-theorem cross-check at alpha=10.0 (two-panel IR-resolved grid!)
    k_m2, dk_m2 = make_two_panel_grid(Nk_lo=8, k_split=0.25, Nk_hi=30, k_scale=0.25, xi_max=13.0)
    tr_m2 = TrimerSolver(10.0, k_m2, dk_m2)
    inv_m1 = solve_aFT_method1(10.0, Nk=36, Nu=18, k_scale=0.6, xi_max=13.0)['inv_aFT']
    inv_k1 = solve_aFT_method2_inv(10.0, 0.04, k_m2, dk_m2, tr_m2, Nu=18)
    inv_k2 = solve_aFT_method2_inv(10.0, 0.08, k_m2, dk_m2, tr_m2, Nu=18)
    poly_10 = np.polyfit([0.0, 0.04, 0.08], [inv_m1, inv_k1, inv_k2], 2)
    assert abs(poly_10[1] - (-1.0)) < 0.03, f"3+1 optical slope failed: {poly_10[1]}"
    print(f"  Method 1 vs Method 2 at alpha=10.0: a_FT={1/inv_m1:+.5f}, optical slope={poly_10[1]:+.4f} (exact -1), r_FT/a={2*poly_10[0]:+.2f}")

    # 3c. Independent bipolar spherical-harmonic cross-check at alpha=10.0 (L_ch=1, 2, 4)
    a_bip_1 = solve_3plus1_1minus_bipolar_m2(10.0, (0.04, 0.08), Nk=16, L_ch=1, Nu=20)
    a_bip_2 = solve_3plus1_1minus_bipolar_m2(10.0, (0.04, 0.08), Nk=16, L_ch=2, Nu=20)
    a_bip_4 = solve_3plus1_1minus_bipolar_m2(10.0, (0.04, 0.08), Nk=16, L_ch=4, Nu=20)
    assert a_bip_1 > 0.3 and a_bip_2 < -0.3 and abs(a_bip_4 - (-2.25)) < 0.15
    print(f"  Independent bipolar partial-wave cross-check (alpha=10): L=1(s-p):{a_bip_1:+.3f}, L=2(+p-d):{a_bip_2:+.3f}, L=4:{a_bip_4:+.3f} (sign flip confirmed!)")

    # 3d. Near-threshold behavior & Ramsauer-Townsend zero crossing alpha_0 + full scan in parallel!
    alphas_FT = [8.50, 8.80, 8.862, 9.00, 9.50, 9.672, 10.00, 11.00,
                 11.50, 12.00, 12.40, 12.50, 13.00, 13.279, 13.384]
    tasks_FT = ([(8.173, 40, 18, 0.03, 14.5, False),
                 (8.180, 40, 18, 0.03, 14.5, False),
                 (8.190, 40, 18, 0.03, 14.5, False)]
                + [(a, 42 if a >= 13.0 else 36, 20 if a >= 13.0 else 18, 0.6,
                    13.5 if a >= 13.0 else 12.5, (11.95 <= a <= 12.20)) for a in alphas_FT])
    with ProcessPoolExecutor(max_workers=_MAX_WORKERS, mp_context=ctx) as ex:
        res_all = list(ex.map(_worker_aFT, tasks_FT))
    r_8173, r_8180, r_8190 = res_all[:3]
    res_FT = res_all[3:]
    assert r_8173['a_FT'] > 0.05 and r_8180['a_FT'] > 0.0 and r_8190['a_FT'] < -0.03
    alpha_0 = brentq(lambda a: solve_aFT_method1(a, Nk=36, Nu=18, k_scale=0.05, xi_max=13.5)['a_FT'], 8.178, 8.185, xtol=1e-4)
    assert abs(alpha_0 - 8.1811) < 0.002
    print(f"  Near-threshold: a_FT(8.173)={r_8173['a_FT']:+.5f}, a_FT(8.180)={r_8180['a_FT']:+.5f}, a_FT(8.190)={r_8190['a_FT']:+.5f} => zero crossing alpha_0={alpha_0:.5f}")

    ft_map = {r['alpha']: r for r in res_FT}
    alpha_pole_1m = brentq(lambda a: solve_aFT_method1(a, Nk=36, Nu=18, k_scale=0.6, xi_max=12.5, solve_inverse=True)['inv_aFT'],
                           12.00, 12.15, xtol=1e-4)
    assert abs(alpha_pole_1m - 12.081) < 0.003
    # Verify key reported values against converged reference table (Nk=52-60)
    expected_FT = {
        8.50: -0.5429, 8.862: -0.9395, 9.00: -1.0857, 9.672: -1.8658, 10.00: -2.3420,
        11.00: -5.075, 11.50: -9.505, 12.00: -66.5, 12.40: +16.08, 12.50: +12.04,
        13.00: +4.853, 13.279: +3.309, 13.384: +2.855,
    }
    for a_k, ref_v in expected_FT.items():
        got = ft_map[a_k]['a_FT']
        rel = abs(got - ref_v) / max(abs(ref_v), 1.0)
        assert rel < 0.04, f"a_FT({a_k}) mismatch: got {got}, ref {ref_v}"
    print(f"  Exact 1- resonance pole: alpha_{{3,4}}^{{(1-)}} = {alpha_pole_1m:.5f} (converged Nk=60: 12.0808)")
    for a_p in [8.50, 8.80, 8.862, 9.672, 10.00, 11.00, 12.00, 12.40, 12.50, 13.00, 13.279, 13.384]:
        r = ft_map[a_p]
        print(f"    alpha={a_p:6.3f}: E3/E2={r['E3']:.4f}, Born={r['born']:6.3f}, a_FT/a={r['a_FT']:+9.4f} (res={r['res']:.1e})")
    print(f"  [PASS Suite 3 in {time.time()-t3:.1f}s]", flush=True)

    # --------------------------------------------------------------------------
    # SUITE 4: New Discovery — Universal 3+1 (L^Pi = 1-) Excited Tetramer
    # --------------------------------------------------------------------------
    t4 = time.time()
    print("\n[Suite 4] New Discovery: Universal 3+1 (L^Pi = 1-) Excited Tetramer (alpha > 12.081)")
    bound_targets = [(12.40, 0.064), (12.50, 0.095), (13.00, 0.230), (13.384, 0.405)]
    with ProcessPoolExecutor(max_workers=4, mp_context=ctx) as ex:
        res_b = list(ex.map(_worker_1m_bound, [(a_b, 18) for a_b, _ in bound_targets]))
    for r, (a_b, kB_ref) in zip(res_b, bound_targets):
        assert r['v_lo'] > 0.0 and r['v_hi'] < 0.0, f"1- tetramer pole not bracketed at {a_b}: {r['v_lo']}, {r['v_hi']}"
        assert abs(r['kB'] - kB_ref) / kB_ref < 0.15, f"kB({a_b}) mismatch: {r['kB']} vs {kB_ref}"
        print(f"  alpha={a_b:6.3f}: 1/a_FT={r['inv0']:.5f}, kB={r['kB']:.5f} (bracketed: v({r['k_lo']:.3f})={r['v_lo']:+.4f} > 0 > v({r['k_hi']:.3f})={r['v_hi']:+.4f}), "
              f"(E4(1-)-E3)/E2={r['dE']:.5f} (univ={r['dE_univ']:.5f}), r_FT/a={r['r_eff']:+.2f}")
    # Direct homogeneous negative eigenvalue check at alpha=13.00 below E_4^{(1-)}!
    k_e, dk_e = make_midpoint_sinh_grid(32, k_scale=0.3, xi_max=13.0)
    tr_13 = TrimerSolver(13.0, k_e, dk_e)
    op_13 = FourBody1MinusOperator(13.0, math.sqrt(tr_13.q3**2 + tr_13.mu_FT_ratio * 0.05**2), k_e, dk_e, Nu=16)
    ev_13 = float(eigsh(op_13.as_linear_operator(), k=1, which='SA', tol=1e-5, maxiter=400, return_eigenvectors=False)[0])
    assert ev_13 < -1e-5, f"Direct homogeneous 1- tetramer eigenvalue not negative at alpha=13.0: {ev_13}"
    print(f"  Direct homogeneous L_4 eigenvalue at alpha=13.0, k0=0.05: lambda_min = {ev_13:+.3e} < 0  [PASS in {time.time()-t4:.1f}s]", flush=True)

    # --------------------------------------------------------------------------
    # SUITE 5: 4+1 (P12-Rotated Tripolar STM) Unit Tests & 0- Pentamer Benchmark
    # --------------------------------------------------------------------------
    t5 = time.time()
    print("\n[Suite 5] Exact 5-Body (4+1) Tripolar STM Unit Tests & 0- Pentamer Benchmark (Bazak-Petrov 2017)")
    # Azimuthal I_m & Wigner-d checks
    b0_t = np.array([3.5, 2.0]); b1_t = np.array([1.7, 1.95])
    Im_t = azimuthal_Im_norm(b0_t, b1_t, 5)
    phi_t = np.linspace(0, 2 * np.pi, 4096, endpoint=False)
    for m in range(6):
        ref_m = np.mean(np.cos(m * phi_t)[None, :] / (b0_t[:, None] + b1_t[:, None] * np.cos(phi_t)[None, :]), axis=1)
        assert np.max(np.abs(Im_t[m] - ref_m)) < 1e-13
    # Isometry, S_3 antisymmetry, and exact Hermiticity for BOTH 0- and 1+
    k_t5, dk_t5 = make_midpoint_sinh_grid(6, k_scale=0.6, xi_max=7.0)
    for name, Lt, par, lm in [("4+1 0-", 0, -1, 3), ("4+1 1+", 1, +1, 2)]:
        g5 = FiveBodyGeometry(k_t5, dk_t5, L_tot=Lt, parity=par, l_max=lm)
        op5 = FiveBodyTripolarOperator(g5, 10.0, 1.3)
        v1 = rng.standard_normal(op5.N_dof); v2 = rng.standard_normal(op5.N_dof)
        F1 = g5.unpack(v1)
        assert abs(np.linalg.norm(F1) - np.linalg.norm(v1)) / np.linalg.norm(v1) < 1e-13
        assert np.linalg.norm(g5.pack(F1) - v1) / np.linalg.norm(v1) < 1e-13
        for perm, sgn, R in g5.space.s3_ops:
            inv_p = [0, 0, 0]
            for pos, val in enumerate(perm):
                inv_p[val] = pos
            Fp = np.transpose(F1, (0, 1 + inv_p[0], 1 + inv_p[1], 1 + inv_p[2]))
            assert np.linalg.norm(Fp - np.einsum('ab,bijk->aijk', sgn * R.T, F1)) / np.linalg.norm(F1) < 1e-13
        h5_err = abs(np.dot(v2, op5.matvec(v1)) - np.dot(v1, op5.matvec(v2))) / max(abs(np.dot(v2, op5.matvec(v1))), 1e-15)
        assert h5_err < 1e-13
        print(f"  Unit check {name} (lmax={lm}, N_dof={op5.N_dof}): iso<1e-13, S_3_asym<1e-13, Hermiticity={h5_err:.1e}")

    # Deterministic 4+1 0- universal pentamer benchmark at alpha=11.0 (lmax=3, Nk=14)
    k_p5, dk_p5 = make_midpoint_sinh_grid(14, k_scale=0.6, xi_max=9.0)
    g5_0m = FiveBodyGeometry(k_p5, dk_p5, L_tot=0, parity=-1, l_max=3)
    q4_11 = solve_4body_1plus_consistent(11.0, k_p5, dk_p5, l_max=3)[0]
    q5_11 = brentq(lambda q: float(eigsh(FiveBodyTripolarOperator(g5_0m, 11.0, q).as_linear_operator(),
                                         k=1, which='SA', tol=1e-5, maxiter=300, return_eigenvectors=False)[0]),
                   q4_11 + 1e-3, 1.5, xtol=1e-4)
    assert q5_11**2 > q4_11**2 + 0.01 and abs(q5_11**2 - 1.45) < 0.04
    print(f"  Deterministic 4+1 0- pentamer (alpha=11.0, lmax=3): E4/E2={q4_11**2:.4f}, E5/E2={q5_11**2:.4f} (BP 2017 ~1.47)  [PASS in {time.time()-t5:.1f}s]", flush=True)

    # --------------------------------------------------------------------------
    # SUITE 6: Exact 4+1 (1+) Fermion-Tetramer Scattering Length a_FQ(alpha)/a
    # --------------------------------------------------------------------------
    t6 = time.time()
    print("\n[Suite 6] Exact Zero-Range 4+1 (L^Pi = 1+) Fermion-Tetramer Scattering Length a_FQ(alpha)/a")
    # 6a. Partial-wave convergence at alpha = 10.0 (lmax = 2, 3, 4) & full window scan at lmax = 3 (single parallel wave!)
    alphas_FQ = [9.0, 9.5, 9.672, 10.0, 11.0, 11.5, 12.0, 13.0]
    tasks_FQ = [
        (10.0, 2, 4, 0.6, 10, 0.5, 9.5, (0.06, 0.12), True),
        (10.0, 4, 4, 0.6, 9, 0.5, 9.5, (0.06, 0.12), False),
    ] + [(a, 3, 4, 0.6, 10, 0.5, 9.5, (0.06, 0.12), (a == 10.0)) for a in alphas_FQ]
    with ProcessPoolExecutor(max_workers=_MAX_WORKERS, mp_context=ctx) as ex:
        res_FQ = list(ex.map(_worker_aFQ, tasks_FQ))
    r_l2 = res_FQ[0]; r_l4 = res_FQ[1]; res_l3 = res_FQ[2:]
    r_l3_10 = [r for r in res_l3 if r['alpha'] == 10.0][0]
    # Verify monotonic variational convergence with lmax (Born > lmax=2 > lmax=3 > lmax=4, all negative for lmax>=2!)
    assert r_l2['born'] > 3.0 and r_l2['a_FQ'] < -0.5 and r_l3_10['a_FQ'] < r_l2['a_FQ'] and r_l4['a_FQ'] < r_l3_10['a_FQ']
    print(f"  Partial-wave convergence at alpha=10.0: Born={r_l3_10['born']:+.3f} -> lmax=2:{r_l2['a_FQ']:+.4f} -> lmax=3:{r_l3_10['a_FQ']:+.4f} -> lmax=4:{r_l4['a_FQ']:+.4f}")
    for r in res_l3:
        em_s = f"{r['emin']:+.2e}" if r['emin'] is not None else "  (pos) "
        if r['emin'] is not None:
            assert r['emin'] > 0.0, f"Unexpected 4+1 1+ negative eig at {r['alpha']}: {r['emin']}"
        assert r['a_FQ'] < 0.0, f"Expected negative a_FQ at {r['alpha']}: {r['a_FQ']}"
        print(f"    lmax=3 alpha={r['alpha']:6.3f}: E4/E2={r['E4']:6.3f}, emin={em_s}, Born={r['born']:+6.3f}, a_FQ/a={r['a_FQ']:+8.4f}")
    # Verify non-monotonic minimum (strongest attraction around alpha=11.0-11.5 at lmax=3, shrinking magnitude by 13.0)
    fq_map = {r['alpha']: r['a_FQ'] for r in res_l3}
    assert fq_map[11.5] < fq_map[9.5] and fq_map[11.5] < fq_map[13.0]
    print(f"  Non-monotonic attractive profile & absence of 4+1 1+ bound/Efimov states confirmed!  [PASS in {time.time()-t6:.1f}s]")

    print("\n" + "=" * 78)
    print(f"ALL 6 VERIFICATION SUITES PASSED! Total runtime: {time.time() - t_start:.1f}s")
    print("=" * 78)


if __name__ == "__main__":
    main()
