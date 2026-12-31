#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-000336 (Revised):
  Three-dimensional Anderson localization of light in dielectric disorder.

Dependencies: Python 3 standard library + numpy + scipy ONLY (no network,
no external file reads). Deterministic fixed seeds.

Verifies and reproduces every quantitative result reported in SOLUTION.md and CHANGES.md:
  Part 1: Unitary Helmholtz decomposition, analytic close-pair dispersion bounds,
          CEMD optical theorem, and multi-sphere VSWF T-matrix (l_max = 1, 2, 3) audit.
  Part 2: Window-resolved, close-pair/cluster-separated 3N x 3N vector Maxwell scaling
          up to N = 800 vs scalar benchmark, same-window Poisson vs hard-sphere comparison,
          global eta_L spectrum scan (Re Lambda in [-8, 0]), and 3D SHU packing bounds & FSS.
  Part 3: Realizable non-overlapping dielectric spheres (TiO2, Si, Ge, Hollow Si,
          Ceramics n=6, 10) via 6N x 6N CEMD spherical-cluster scaling (N = 100..320)
          with dimer/band-center diagnostics and wide-aspect-ratio slab conductance
          (total and coherent-subtracted diffusive channels).
  Part 4: Four-Way Experimental Slab Discriminants (Fluorescence-Mimicry Theorem,
          inverse-thickness overshoot decay law, bulk-D(s) 3D slab SCT with absorption
          invariance, and Fresnel TIR / periodic-box channel audit of arXiv:2605.25098).
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import time
import numpy as np
import scipy.linalg as sla
from scipy.special import spherical_jn, spherical_yn, sph_harm_y
from scipy.optimize import minimize
from scipy.integrate import quad
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict

# ==============================================================================
# PORTABLE SCIPY EIGENSOLVER & MIXED-PRECISION COMPLEX-SYMMETRIC SOLVER
# ==============================================================================
def selective_eig(A, select_fn=None, mode="full"):
    """Portable SciPy eigensolver returning (w_all, V_sel, idx_sel).
      - mode='c64' : complex64 scipy.linalg.eig (used only for well-conditioned bulk/delocalized ensembles)
      - mode='full': complex128 scipy.linalg.eig (used for all subradiant/high-Q benchmarks)
    """
    if mode == "c64" and A.shape[0] >= 400:
        w, V = sla.eig(A.astype(np.complex64), check_finite=False, overwrite_a=True)
        w = w.astype(np.complex128)
    else:
        w, V = sla.eig(A, check_finite=False, overwrite_a=True)
    if select_fn is None:
        return w, V, np.arange(A.shape[0])
    sel = select_fn(w)
    idx = np.flatnonzero(sel)
    return w, V[:, idx], idx

def solve_complex_sym_refined(Ms, bs):
    """Solve complex-symmetric Ms @ y = bs to <1e-14 precision via float32 csytrf + complex128 refinement."""
    n = Ms.shape[0]
    if n < 600:
        return sla.solve(Ms, bs, assume_a="sym", check_finite=False, overwrite_a=True)
    lw_c, _ = sla.lapack.csysv_lwork(n)
    Ms32 = np.asfortranarray(Ms, dtype=np.complex64)
    lu32, ipiv, info = sla.lapack.csytrf(Ms32, lwork=int(lw_c.real), lower=0, overwrite_a=1)
    if info == 0:
        y = sla.lapack.csytrs(lu32, ipiv, bs.astype(np.complex64), lower=0)[0].astype(np.complex128)
        b_norm = float(np.linalg.norm(bs)) + 1e-30
        for _ in range(4):
            r = bs - Ms @ y
            if float(np.linalg.norm(r)) < 1e-13 * b_norm:
                return y
            y += sla.lapack.csytrs(lu32, ipiv, r.astype(np.complex64), lower=0)[0].astype(np.complex128)
        if float(np.linalg.norm(bs - Ms @ y)) < 1e-11 * b_norm:
            return y
    return sla.solve(Ms, bs, assume_a="sym", check_finite=False, overwrite_a=True)

# ==============================================================================
# PART 1: EXACT MIE THEORY, VECTOR/SCALAR GREEN MATRICES, CEMD & VSWF (l<=3)
# ==============================================================================
def riccati_bessel(l, z):
    jl = spherical_jn(l, z)
    jl_p = spherical_jn(l, z, derivative=True)
    yl = spherical_yn(l, z)
    yl_p = spherical_yn(l, z, derivative=True)
    hl = jl + 1j * yl
    hl_p = jl_p + 1j * yl_p
    return z * jl, jl + z * jl_p, z * hl, hl + z * hl_p

def mie_ab(l, x, n):
    psi_x, psi_xp, xi_x, xi_xp = riccati_bessel(l, x)
    psi_nx, psi_nxp, _, _ = riccati_bessel(l, n * x)
    a_l = (n * psi_nx * psi_xp - psi_x * psi_nxp) / (n * psi_nx * xi_xp - xi_x * psi_nxp)
    b_l = (psi_nx * psi_xp - n * psi_x * psi_nxp) / (psi_nx * xi_xp - n * xi_x * psi_nxp)
    return a_l, b_l

def mie_ab_coated(l, x_out, y_in, n_core, n_shell):
    def chi_f(ll, z):
        yl = spherical_yn(ll, z)
        yl_p = spherical_yn(ll, z, derivative=True)
        return -z * yl, -(yl + z * yl_p)
    psi_m2y, psi_m2yp, _, _ = riccati_bessel(l, n_shell * y_in)
    psi_m1y, psi_m1yp, _, _ = riccati_bessel(l, n_core * y_in)
    chi_m2y, chi_m2yp = chi_f(l, n_shell * y_in)
    A_l = (n_shell * psi_m2y * psi_m1yp - n_core * psi_m2yp * psi_m1y) / (
           n_shell * chi_m2y * psi_m1yp - n_core * chi_m2yp * psi_m1y)
    B_l = (n_shell * psi_m1y * psi_m2yp - n_core * psi_m1yp * psi_m2y) / (
           n_shell * chi_m2yp * psi_m1y - n_core * psi_m1yp * chi_m2y)
    psi_x, psi_xp, xi_x, xi_xp = riccati_bessel(l, x_out)
    psi_m2x, psi_m2xp, _, _ = riccati_bessel(l, n_shell * x_out)
    chi_m2x, chi_m2xp = chi_f(l, n_shell * x_out)
    a_l = (psi_x * (psi_m2xp - A_l * chi_m2xp) - n_shell * psi_xp * (psi_m2x - A_l * chi_m2x)) / (
           xi_x * (psi_m2xp - A_l * chi_m2xp) - n_shell * xi_xp * (psi_m2x - A_l * chi_m2x))
    b_l = (n_shell * psi_x * (psi_m2xp - B_l * chi_m2xp) - psi_xp * (psi_m2x - B_l * chi_m2x)) / (
           n_shell * xi_x * (psi_m2xp - B_l * chi_m2xp) - xi_xp * (psi_m2x - B_l * chi_m2x))
    return a_l, b_l

def build_vector_G(pos, eta_L=1.0):
    """3N x 3N vector Maxwell Green's matrix with unitary Helmholtz ablation eta_L."""
    N = pos.shape[0]
    diff = pos[:, None, :] - pos[None, :, :]
    dist = np.linalg.norm(diff, axis=-1)
    np.fill_diagonal(dist, 1.0)
    rhat = diff / dist[:, :, None]

    inv_x = 1.0 / dist
    inv_x2 = inv_x * inv_x
    inv_x3 = inv_x2 * inv_x
    exp_ix = np.exp(1j * dist)

    c_I = 1.5 * exp_ix * inv_x * (1.0 + 1j * inv_x - inv_x2)
    c_rr = 1.5 * exp_ix * inv_x * (-1.0 - 3j * inv_x + 3.0 * inv_x2)
    if eta_L != 1.0:
        # Subtract (1 - eta_L) * G_L, where G_L = -(3/2)(I - 3 rr) / x^3 is strictly real.
        c_I = c_I + (1.0 - eta_L) * 1.5 * inv_x3
        c_rr = c_rr - (1.0 - eta_L) * 4.5 * inv_x3
    np.fill_diagonal(c_I, 0.0)
    np.fill_diagonal(c_rr, 0.0)

    rr = rhat[:, :, :, None] * rhat[:, :, None, :]
    eye3 = np.eye(3)[None, None, :, :]
    G = (c_I[:, :, None, None] * eye3 + c_rr[:, :, None, None] * rr).transpose(0, 2, 1, 3).reshape(3 * N, 3 * N)
    G[np.diag_indices(3 * N)] = 1j
    return G

def build_scalar_G(pos):
    """N x N scalar Green's matrix G_ij = i delta_ij + (1-delta_ij) exp(i r_ij)/r_ij."""
    N = pos.shape[0]
    diff = pos[:, None, :] - pos[None, :, :]
    dist = np.linalg.norm(diff, axis=-1)
    np.fill_diagonal(dist, 1.0)
    G = np.exp(1j * dist) / dist
    G[np.diag_indices(N)] = 1j
    return G

def build_cemd_M(pos, a1, b1, eta_L=1.0, use_E=True, use_M=True, symmetrize=False):
    """CEMD inverse-resolvent operator M(x) (3N x 3N or 6N x 6N).
    If symmetrize=True and 6N x 6N, returns S M S^-1 with S=diag(I, iI), which is
    strictly complex symmetric (M_s^T = M_s) because G_off^T = G_off and C_off^T = C_off.
    """
    N = pos.shape[0]
    diff = pos[:, None, :] - pos[None, :, :]
    dist = np.linalg.norm(diff, axis=-1)
    np.fill_diagonal(dist, 1.0)
    rhat = diff / dist[:, :, None]

    inv_x = 1.0 / dist
    inv_x2 = inv_x * inv_x
    inv_x3 = inv_x2 * inv_x
    exp_ix = np.exp(1j * dist)

    c_I = 1.5 * exp_ix * inv_x * (1.0 + 1j * inv_x - inv_x2)
    c_rr = 1.5 * exp_ix * inv_x * (-1.0 - 3j * inv_x + 3.0 * inv_x2)
    if eta_L != 1.0:
        c_I = c_I + (1.0 - eta_L) * 1.5 * inv_x3
        c_rr = c_rr - (1.0 - eta_L) * 4.5 * inv_x3
    np.fill_diagonal(c_I, 0.0)
    np.fill_diagonal(c_rr, 0.0)

    rr = rhat[:, :, :, None] * rhat[:, :, None, :]
    eye3 = np.eye(3)[None, None, :, :]
    G_off = (c_I[:, :, None, None] * eye3 + c_rr[:, :, None, None] * rr).transpose(0, 2, 1, 3).reshape(3 * N, 3 * N)

    inv_aE = 1.0 / (1j * a1)
    inv_aM = 1.0 / (1j * b1)

    if use_M and not use_E:
        M = -G_off
        M[np.diag_indices(3 * N)] = inv_aM
        return M, 1
    if use_E and not use_M:
        M = -G_off
        M[np.diag_indices(3 * N)] = inv_aE
        return M, 1

    fac = 1.5 * exp_ix * inv_x * (1.0 + 1j * inv_x)
    np.fill_diagonal(fac, 0.0)
    Cblk = np.zeros((N, N, 3, 3), dtype=np.complex128)
    rx, ry, rz = rhat[:, :, 0], rhat[:, :, 1], rhat[:, :, 2]
    Cblk[:, :, 0, 1] = -fac * rz
    Cblk[:, :, 0, 2] =  fac * ry
    Cblk[:, :, 1, 0] =  fac * rz
    Cblk[:, :, 1, 2] = -fac * rx
    Cblk[:, :, 2, 0] = -fac * ry
    Cblk[:, :, 2, 1] =  fac * rx
    C_off = Cblk.transpose(0, 2, 1, 3).reshape(3 * N, 3 * N)

    M = np.empty((6 * N, 6 * N), dtype=np.complex128)
    M[:3 * N, :3 * N] = -G_off
    M[3 * N:, 3 * N:] = -G_off
    if symmetrize:
        m_iC = -1j * C_off
        M[:3 * N, 3 * N:] = m_iC
        M[3 * N:, :3 * N] = m_iC
    else:
        M[:3 * N, 3 * N:] =  C_off
        M[3 * N:, :3 * N] = -C_off
    idx = np.arange(3 * N)
    M[idx, idx] = inv_aE
    M[3 * N + idx, 3 * N + idx] = inv_aM
    return M, 2

def solve_cemd_slab(pos, a1, b1, eta_L=1.0, use_E=True, use_M=True):
    N = pos.shape[0]
    sym = use_E and use_M
    M, n_ch = build_cemd_M(pos, a1, b1, eta_L=eta_L, use_E=use_E, use_M=use_M, symmetrize=sym)
    phase = np.exp(1j * pos[:, 2])
    E0 = np.zeros((N, 3), dtype=np.complex128); E0[:, 0] = phase
    H0 = np.zeros((N, 3), dtype=np.complex128); H0[:, 1] = phase
    if n_ch == 1:
        if use_E:
            p_t = solve_complex_sym_refined(M, E0.ravel()).reshape(N, 3)
            return p_t, np.zeros_like(p_t)
        else:
            m_t = solve_complex_sym_refined(M, H0.ravel()).reshape(N, 3)
            return np.zeros_like(m_t), m_t
    # S = diag(I, iI): (S M S^-1)(S u) = S rhs -> M_s y = [E0, i H0], u = [y_E, -i y_M]
    bs = np.concatenate([E0.ravel(), 1j * H0.ravel()])
    y = solve_complex_sym_refined(M, bs)
    return y[:3 * N].reshape(N, 3), (-1j * y[3 * N:]).reshape(N, 3)

def eval_cemd_fields(obs, pos, p_t, m_t, eta_L=1.0):
    M_obs = obs.shape[0]
    diff = obs[:, None, :] - pos[None, :, :]
    dist = np.linalg.norm(diff, axis=-1)
    rhat = diff / dist[:, :, None]
    inv_x = 1.0 / dist
    inv_x2 = inv_x * inv_x
    inv_x3 = inv_x2 * inv_x
    exp_ix = np.exp(1j * dist)

    c_I = 1.5 * exp_ix * inv_x * (1.0 + 1j * inv_x - inv_x2)
    c_rr = 1.5 * exp_ix * inv_x * (-1.0 - 3j * inv_x + 3.0 * inv_x2)
    if eta_L != 1.0:
        c_I = c_I + (1.0 - eta_L) * 1.5 * inv_x3
        c_rr = c_rr - (1.0 - eta_L) * 4.5 * inv_x3
    fac = 1.5 * exp_ix * inv_x * (1.0 + 1j * inv_x)

    E = np.zeros((M_obs, 3), dtype=np.complex128); E[:, 0] = np.exp(1j * obs[:, 2])
    H = np.zeros((M_obs, 3), dtype=np.complex128); H[:, 1] = np.exp(1j * obs[:, 2])

    rdp = np.sum(rhat * p_t[None, :, :], axis=-1)
    rdm = np.sum(rhat * m_t[None, :, :], axis=-1)
    E += np.sum(c_I[:, :, None] * p_t[None, :, :] + (c_rr * rdp)[:, :, None] * rhat, axis=1)
    H += np.sum(c_I[:, :, None] * m_t[None, :, :] + (c_rr * rdm)[:, :, None] * rhat, axis=1)
    rxm = np.cross(rhat, m_t[None, :, :])
    rxp = np.cross(rhat, p_t[None, :, :])
    E -= np.sum(fac[:, :, None] * rxm, axis=1)
    H += np.sum(fac[:, :, None] * rxp, axis=1)
    return E, H

def measure_slab_transmission(pos, R_cyl, L, a1, b1, eta_L=1.0, use_E=True, use_M=True, n_det=37):
    p_t, m_t = solve_cemd_slab(pos, a1, b1, eta_L=eta_L, use_E=use_E, use_M=use_M)
    R1 = 0.5 * R_cyl
    idx = np.arange(n_det) + 0.5
    rad = R1 * np.sqrt(idx / n_det)
    ang = idx * (np.pi * (3.0 - np.sqrt(5.0)))
    obs = np.column_stack([rad * np.cos(ang), rad * np.sin(ang), np.full(n_det, L + 6.0)])
    E, H = eval_cemd_fields(obs, pos, p_t, m_t, eta_L=eta_L)
    Sz = np.real(E[:, 0] * H[:, 1].conj() - E[:, 1] * H[:, 0].conj())
    return float(np.mean(Sz)), complex(np.mean(E[:, 0]) * np.exp(-1j * (L + 6.0)))

# --- Multi-Sphere VSWF T-Matrix (l_max = 1, 2, 3) ---
def vsh_X(l, m, theta, phi):
    norm = 1.0 / np.sqrt(l * (l + 1.0))
    Y0 = sph_harm_y(l, m, theta, phi)
    Yp = sph_harm_y(l, m + 1, theta, phi) if m + 1 <= l else np.zeros_like(Y0)
    Ym = sph_harm_y(l, m - 1, theta, phi) if m - 1 >= -l else np.zeros_like(Y0)
    cp = np.sqrt((l - m) * (l + m + 1.0)) if m + 1 <= l else 0.0
    cm = np.sqrt((l + m) * (l - m + 1.0)) if m - 1 >= -l else 0.0
    Lp, Lm = cp * Yp, cm * Ym
    return norm * np.stack([0.5 * (Lp + Lm), -0.5j * (Lp - Lm), m * Y0], axis=-1)

def build_gaunt_table(l_max):
    n_th = 4 * l_max + 6
    mu, w = np.polynomial.legendre.leggauss(n_th)
    th = np.arccos(mu)
    phi0 = np.zeros_like(th)
    P_max = 2 * l_max + 2
    Y_tab = {(l, m): sph_harm_y(l, m, th, phi0) for l in range(P_max + 1) for m in range(-l, l + 1)}
    G = {}
    for l1 in range(P_max + 1):
        for m1 in range(-l1, l1 + 1):
            for l2 in range(P_max + 1):
                for m2 in range(-l2, l2 + 1):
                    q = m1 - m2
                    for p in range(max(abs(l1 - l2), abs(q)), min(l1 + l2, P_max) + 1):
                        if (l1 + l2 + p) % 2 == 0:
                            val = 2.0 * np.pi * np.sum(w * Y_tab[(l1, m1)] * np.conj(Y_tab[(l2, m2)]) * np.conj(Y_tab[(p, q)]))
                            G[(l1, m1, l2, m2, p, q)] = float(np.real(val))
    return G

def vswf_translation_AB(d_vec, l_max, G_tab):
    d = np.linalg.norm(d_vec)
    dhat = d_vec / d
    th = np.arccos(np.clip(dhat[2], -1.0, 1.0))
    ph = np.arctan2(dhat[1], dhat[0])
    L_sc = l_max + 1
    P_max = 2 * L_sc + 2
    hp = np.array([spherical_jn(p, d) + 1j * spherical_yn(p, d) for p in range(P_max + 1)])
    Yd = {(p, q): sph_harm_y(p, q, th, ph) for p in range(P_max + 1) for q in range(-p, p + 1)}
    alpha = {}
    for l in range(L_sc + 1):
        for m in range(-l, l + 1):
            for lp in range(L_sc + 1):
                for mp in range(-lp, lp + 1):
                    q = m - mp
                    val = 0.0j
                    for p in range(max(abs(l - lp), abs(q)), l + lp + 1):
                        if (l + lp + p) % 2 == 0:
                            val += (1j ** (lp - l + p)) * hp[p] * Yd[(p, q)] * G_tab[(l, m, lp, mp, p, q)]
                    alpha[(lp, mp, l, m)] = 4.0 * np.pi * val

    def ga(lp, mp, l, m):
        return 0.0j if (abs(mp) > lp or abs(m) > l or lp < 0 or l < 0) else alpha[(lp, mp, l, m)]

    modes = [(l, m) for l in range(1, l_max + 1) for m in range(-l, l + 1)]
    nm = len(modes)
    A = np.zeros((nm, nm), dtype=np.complex128)
    B = np.zeros((nm, nm), dtype=np.complex128)
    for i, (lp, mp) in enumerate(modes):
        cp_lp = np.sqrt((lp - mp) * (lp + mp + 1.0)) if mp + 1 <= lp else 0.0
        cm_lp = np.sqrt((lp + mp) * (lp - mp + 1.0)) if mp - 1 >= -lp else 0.0
        cg_p1 = np.sqrt(max(0.0, (lp + mp - 1.0) * (lp + mp) / (2.0 * lp * (2.0 * lp - 1.0))))
        cg_0  = np.sqrt(max(0.0, (lp - mp) * (lp + mp) / (lp * (2.0 * lp - 1.0))))
        cg_m1 = np.sqrt(max(0.0, (lp - mp - 1.0) * (lp - mp) / (2.0 * lp * (2.0 * lp - 1.0))))
        c_N = 1j * np.sqrt((lp + 1.0) / (2.0 * lp + 1.0))
        for j, (l, m) in enumerate(modes):
            cp_l = np.sqrt((l - m) * (l + m + 1.0)) if m + 1 <= l else 0.0
            cm_l = np.sqrt((l + m) * (l - m + 1.0)) if m - 1 >= -l else 0.0
            A[i, j] = (m * mp * ga(lp, mp, l, m) + 0.5 * cp_l * cp_lp * ga(lp, mp + 1, l, m + 1)
                       + 0.5 * cm_l * cm_lp * ga(lp, mp - 1, l, m - 1)) / np.sqrt(l * (l + 1.0) * lp * (lp + 1.0))
            proj = (cg_p1 * (-cm_l / np.sqrt(2.0)) * ga(lp - 1, mp - 1, l, m - 1)
                    + cg_0 * m * ga(lp - 1, mp, l, m)
                    + cg_m1 * (cp_l / np.sqrt(2.0)) * ga(lp - 1, mp + 1, l, m + 1)) / np.sqrt(l * (l + 1.0))
            B[i, j] = proj / c_N
    return A, B

def solve_multisphere_vswf(pos, l_max, mie_fn, G_tab):
    N = pos.shape[0]
    modes = [(l, m) for l in range(1, l_max + 1) for m in range(-l, l + 1)]
    nm = len(modes)
    dim = 2 * nm
    a_vec = np.array([mie_fn(l)[0] for (l, m) in modes], dtype=np.complex128)
    b_vec = np.array([mie_fn(l)[1] for (l, m) in modes], dtype=np.complex128)

    n_th, n_ph = 2 * l_max + 6, 2 * l_max + 6
    mu, w_th = np.polynomial.legendre.leggauss(n_th)
    th, ph = np.arccos(mu), np.linspace(0.0, 2.0 * np.pi, n_ph, endpoint=False)
    TH, PH = np.meshgrid(th, ph, indexing='ij')
    W = (w_th[:, None] * np.ones((1, n_ph))) * (2.0 * np.pi / n_ph)
    R0 = 0.7
    pts_s = np.stack([R0 * np.sin(TH) * np.cos(PH), R0 * np.sin(TH) * np.sin(PH), R0 * np.cos(TH)], axis=-1)
    E0 = np.zeros_like(pts_s, dtype=np.complex128); E0[..., 0] = np.exp(1j * pts_s[..., 2])
    rhat_s = pts_s / R0
    p0 = np.zeros(nm, dtype=np.complex128)
    q0 = np.zeros(nm, dtype=np.complex128)
    for idx, (l, m) in enumerate(modes):
        X = vsh_X(l, m, TH, PH)
        jl = spherical_jn(l, R0)
        psi_p = spherical_jn(l, R0, derivative=True) + jl / R0
        p0[idx] = np.sum(W * np.sum(np.conj(X) * E0, axis=-1)) / jl
        q0[idx] = np.sum(W * np.sum(np.conj(np.cross(rhat_s, X)) * E0, axis=-1)) / psi_p

    phases = np.exp(1j * pos[:, 2])
    T_diag = np.concatenate([-b_vec, -a_vec])
    M_sys = np.eye(N * dim, dtype=np.complex128)
    rhs = np.zeros(N * dim, dtype=np.complex128)
    for i in range(N):
        rhs[i*dim:(i+1)*dim] = T_diag * np.concatenate([phases[i] * p0, phases[i] * q0])
        for j in range(N):
            if i != j:
                A_ij, B_ij = vswf_translation_AB(pos[i] - pos[j], l_max, G_tab)
                M_sys[i*dim:(i+1)*dim, j*dim:(j+1)*dim] = -(T_diag[:, None] * np.block([[A_ij, B_ij], [B_ij, A_ij]]))

    c_sol = np.linalg.solve(M_sys, rhs).reshape(N, 2, nm)
    cM, cN = c_sol[:, 0, :], c_sol[:, 1, :]

    def eval_ff(th_a, ph_a):
        rh = np.stack([np.sin(th_a)*np.cos(ph_a), np.sin(th_a)*np.sin(ph_a), np.cos(th_a)], axis=-1)
        f = np.zeros(rh.shape, dtype=np.complex128)
        ph_j = np.exp(-1j * np.tensordot(rh, pos, axes=([-1], [-1])))
        for idx, (l, m) in enumerate(modes):
            X = vsh_X(l, m, th_a, ph_a)
            f += (((-1j)**(l + 1)) * np.tensordot(ph_j, cM[:, idx], axes=([-1], [0])))[..., None] * X
            f += (((-1j)**l) * np.tensordot(ph_j, cN[:, idx], axes=([-1], [0])))[..., None] * np.cross(rh, X)
        return f

    sigma_ext = float(4.0 * np.pi * np.imag(eval_ff(np.array([0.0]), np.array([0.0]))[0, 0]))
    mu_q, w_q = np.polynomial.legendre.leggauss(18)
    TH_q, PH_q = np.meshgrid(np.arccos(mu_q), np.linspace(0.0, 2.0 * np.pi, 36, endpoint=False), indexing='ij')
    W_q = (w_q[:, None] * np.ones((1, 36))) * (2.0 * np.pi / 36)
    f_all = eval_ff(TH_q, PH_q)
    sigma_sca = float(np.sum(W_q * np.sum(np.abs(f_all)**2, axis=-1)))
    l_en = {l: float(np.sum(np.abs(cM[:, [k for k, (ll, _) in enumerate(modes) if ll == l]])**2
                            + np.abs(cN[:, [k for k, (ll, _) in enumerate(modes) if ll == l]])**2))
            for l in range(1, l_max + 1)}
    return sigma_ext, sigma_sca, f_all, W_q, l_en

def worker_part1c(args):
    idx_case, label, kind, params, x, sc, base8, G_tab = args
    if kind == "homo":
        mfn = lambda l, n=params["n"], xx=x: mie_ab(l, xx, n)
    else:
        mfn = lambda l, ba=params["ba"], nc=params["nc"], ns=params["ns"], xx=x: mie_ab_coated(l, xx, ba * xx, nc, ns)
    a1, b1 = mfn(1); a2, b2 = mfn(2)
    pos8 = base8 * (x * sc)
    se1, _, f1, Wq, _ = solve_multisphere_vswf(pos8, 1, mfn, G_tab)
    se2, _, f2, _, le2 = solve_multisphere_vswf(pos8, 2, mfn, G_tab)
    se3, _, _, _, _ = solve_multisphere_vswf(pos8, 3, mfn, G_tab)
    err12 = abs(se1 - se2) / se2
    err23 = abs(se2 - se3) / se3
    f_L2 = float(np.sqrt(np.sum(Wq*np.sum(np.abs(f1 - f2)**2, axis=-1)) / np.sum(Wq*np.sum(np.abs(f2)**2, axis=-1))))
    w2f = le2[2] / (le2[1] + le2[2])
    return (idx_case, label, x, abs(a1), abs(b1), abs(a2), abs(b2), err12, f_L2, err23, w2f)

# ==============================================================================
# PART 2 & 3 HELPERS: GEOMETRY SAMPLERS & PARALLEL EIGENMODE/SLAB WORKERS
# ==============================================================================
def sample_sphere_poisson(N, R, rng):
    u = rng.uniform(0.0, 1.0, size=N)
    cos_t = rng.uniform(-1.0, 1.0, size=N)
    phi = rng.uniform(0.0, 2.0 * np.pi, size=N)
    sin_t = np.sqrt(np.maximum(0.0, 1.0 - cos_t**2))
    rad = R * np.cbrt(u)
    return np.column_stack([rad * sin_t * np.cos(phi), rad * sin_t * np.sin(phi), rad * cos_t])

def sample_sphere_hard_mc(N, R, r_min, rng, n_sweeps=25):
    vol = (4.0 / 3.0) * np.pi * R**3
    a_fcc_min = r_min * np.sqrt(2.0) * 1.003
    a_fcc_target = (4.0 * vol / (N * 1.12)) ** (1.0 / 3.0)
    a_fcc = max(a_fcc_min, min(a_fcc_target, a_fcc_min * 1.15))
    if (4.0 * vol / (N * 1.05)) ** (1.0 / 3.0) < a_fcc_min * 1.25:
        a_fcc = a_fcc_min
    ng = int(np.ceil(R / a_fcc)) + 2
    basis = np.array([[0, 0, 0], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5]]) * a_fcc
    shift = rng.uniform(0.0, a_fcc, size=3)
    R2 = R * R
    g = np.arange(-ng, ng + 1, dtype=np.float64) * a_fcc
    gx, gy, gz = np.meshgrid(g, g, g, indexing="ij")
    bases = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=-1) + shift
    cand = (bases[:, None, :] + basis[None, :, :]).reshape(-1, 3)
    coords = cand[np.sum(cand * cand, axis=1) <= R2]
    pts = coords[rng.choice(len(coords), size=N, replace=False)].copy()
    step = 0.25 * r_min
    r2_min = r_min * r_min
    px = pts[:, 0].copy(); py = pts[:, 1].copy(); pz = pts[:, 2].copy()
    for _ in range(n_sweeps):
        perm = rng.permutation(N)
        shifts = rng.uniform(-step, step, size=(N, 3))
        for k in range(N):
            i = perm[k]
            tx = px[i] + shifts[k, 0]
            ty = py[i] + shifts[k, 1]
            tz = pz[i] + shifts[k, 2]
            if tx * tx + ty * ty + tz * tz > R2:
                continue
            dx = px - tx
            m = np.abs(dx) < r_min
            m[i] = False
            if np.any(m):
                dy = py[m] - ty
                m2 = np.abs(dy) < r_min
                if np.any(m2):
                    idx = np.flatnonzero(m)[m2]
                    d2 = dx[idx] ** 2 + dy[m2] ** 2 + (pz[idx] - tz) ** 2
                    if np.any(d2 < r2_min):
                        continue
            px[i] = tx; py[i] = ty; pz[i] = tz
    return np.column_stack([px, py, pz])

def sample_cylinder_hard_mc(N, R_cyl, L, r_min, rng, n_sweeps=25):
    if r_min <= 0.0:
        u = rng.uniform(0.0, 1.0, size=N)
        th = rng.uniform(0.0, 2.0 * np.pi, size=N)
        return np.column_stack([R_cyl * np.sqrt(u) * np.cos(th), R_cyl * np.sqrt(u) * np.sin(th), rng.uniform(0.0, L, size=N)])
    vol = np.pi * R_cyl**2 * L
    a_fcc_min = r_min * np.sqrt(2.0) * 1.003
    a_fcc_target = (4.0 * vol / (N * 1.10)) ** (1.0 / 3.0)
    a_fcc = max(a_fcc_min, min(a_fcc_target, a_fcc_min * 1.15))
    if (4.0 * vol / (N * 1.05)) ** (1.0 / 3.0) < a_fcc_min * 1.25:
        a_fcc = a_fcc_min
    nx = int(np.ceil(R_cyl / a_fcc)) + 2
    nz = int(np.ceil(L / a_fcc)) + 2
    basis = np.array([[0, 0, 0], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5]]) * a_fcc
    shift = rng.uniform(0.0, a_fcc, size=3)
    R2 = R_cyl * R_cyl
    gx = np.arange(-nx, nx + 1, dtype=np.float64) * a_fcc
    gz = np.arange(-1, nz + 1, dtype=np.float64) * a_fcc
    X, Y, Z = np.meshgrid(gx, gx, gz, indexing="ij")
    bases = np.stack([X.ravel(), Y.ravel(), Z.ravel()], axis=-1) + shift
    cand = (bases[:, None, :] + basis[None, :, :]).reshape(-1, 3)
    mask = (cand[:, 0] ** 2 + cand[:, 1] ** 2 <= R2) & (cand[:, 2] >= 0.0) & (cand[:, 2] <= L)
    coords = cand[mask]
    N_use = min(N, len(coords))
    pts = coords[rng.choice(len(coords), size=N_use, replace=False)].copy()
    step = 0.25 * r_min
    r2_min = r_min * r_min
    px = pts[:, 0].copy(); py = pts[:, 1].copy(); pz = pts[:, 2].copy()
    for _ in range(n_sweeps):
        perm = rng.permutation(N_use)
        shifts = rng.uniform(-step, step, size=(N_use, 3))
        for k in range(N_use):
            i = perm[k]
            tx = px[i] + shifts[k, 0]
            ty = py[i] + shifts[k, 1]
            tz = pz[i] + shifts[k, 2]
            if tx * tx + ty * ty > R2 or tz < 0.0 or tz > L:
                continue
            dx = px - tx
            m = np.abs(dx) < r_min
            m[i] = False
            if np.any(m):
                dy = py[m] - ty
                m2 = np.abs(dy) < r_min
                if np.any(m2):
                    idx = np.flatnonzero(m)[m2]
                    d2 = dx[idx] ** 2 + dy[m2] ** 2 + (pz[idx] - tz) ** 2
                    if np.any(d2 < r2_min):
                        continue
            px[i] = tx; py[i] = ty; pz[i] = tz
    return np.column_stack([px, py, pz])

def generate_3d_shu_cube(N, chi, rng=None, maxiter=250, x0=None):
    M_k = max(1, int(round(chi * 3 * N)))
    n_rad = int(np.ceil((1.5 * M_k / np.pi) ** (1.0 / 3.0))) + 2
    vecs = [(nx*nx + ny*ny + nz*nz, nx, ny, nz)
            for nx in range(-n_rad, n_rad + 1)
            for ny in range(-n_rad, n_rad + 1)
            for nz in range(-n_rad, n_rad + 1)
            if nx > 0 or (nx == 0 and ny > 0) or (nx == 0 and ny == 0 and nz > 0)]
    vecs.sort()
    K = 2.0 * np.pi * np.array([[v[1], v[2], v[3]] for v in vecs[:M_k]], dtype=np.float64)
    if x0 is None:
        x0 = rng.uniform(0.0, 1.0, size=(N, 3)).ravel()
    def obj_grad(xf):
        pts = xf.reshape(N, 3)
        ph = K @ pts.T
        cp, sp = np.cos(ph), np.sin(ph)
        C, S = np.sum(cp, axis=1), np.sum(sp, axis=1)
        phi = np.sum(C*C + S*S) / N
        W = (-C[:, None] * sp + S[:, None] * cp) * (2.0 / N)
        return phi, (W.T @ K).ravel()
    res = minimize(obj_grad, x0, method='L-BFGS-B', jac=True,
                   options={'ftol': 1e-13, 'gtol': 1e-7, 'maxiter': maxiter})
    pts = np.mod(res.x.reshape(N, 3), 1.0)
    diff = pts[:, None, :] - pts[None, :, :]
    diff -= np.round(diff)
    d = np.linalg.norm(diff, axis=-1); np.fill_diagonal(d, 10.0)
    return pts, float(res.fun), float(d.min() * (N ** (1.0 / 3.0)))

def worker_part2a(args):
    chi, x0 = args
    _, phi_v, dmin = generate_3d_shu_cube(300, chi, x0=x0)
    return (chi, phi_v, dmin)

def fit_slope(Ns, vals):
    ll = np.array([np.log(N) / 3.0 for N in Ns])
    xc = ll - np.mean(ll)
    return float(np.sum(xc * np.log(vals)) / np.sum(xc * xc))

def worker_part2(args):
    label, model, geom, rho, eta_L, N, seed = args
    rng = np.random.default_rng(seed)
    R = (3.0 * N / (4.0 * np.pi * rho)) ** (1.0 / 3.0)
    a0 = rho ** (-1.0 / 3.0)
    if geom == "poisson":
        pos = sample_sphere_poisson(N, R, rng)
    elif geom == "hard50":
        pos = sample_sphere_hard_mc(N, R, 0.50 * a0, rng)
    elif geom == "hard85":
        pos = sample_sphere_hard_mc(N, R, 0.85 * a0, rng)
    elif geom == "shu42":
        L_box = 2.0 * R * 1.015
        M_cube = int(round(rho * L_box**3))
        pts_u, _, _ = generate_3d_shu_cube(M_cube, 0.42, rng=rng)
        pts = (pts_u - 0.5) * L_box
        pos = pts[np.argsort(np.sum(pts**2, axis=1))[:N]]
    else:
        raise ValueError(geom)

    eps = 1e-11
    if model == "vector":
        G = build_vector_G(pos, eta_L=eta_L)
        M = 3 * N
        if label in ("Pois_e0.00", "Pois_e0.06"):
            sfn = None
            mode = "full"
        elif geom == "shu42":
            sfn = lambda w: ((w.real >= -9.0 - eps) & (w.real < -4.5 + eps)) | ((w.real >= -3.0 - eps) & (w.real < 0.0 + eps))
            mode = "c64"
        elif label in ("Pois_e0.12", "Pois_e0.25"):
            sfn = lambda w: ((w.real >= -3.0 - eps) & (w.real < -2.0 + eps)) | (
                (w.real >= -8.0 - eps) & (w.real < 0.0 + eps) & (w.imag < 0.5 + eps))
            mode = "c64"
        elif label == "Pois_e1.00":
            sfn = lambda w: ((w.real >= -3.0 - eps) & (w.real < 1.0 + eps)) | (
                (w.real >= -8.0 - eps) & (w.real < 0.0 + eps) & (w.imag < 0.5 + eps))
            mode = "c64"
        elif label == "Hard85_e1.00":
            sfn = lambda w: (w.real >= -3.0 - eps) & (w.real < 1.0 + eps)
            mode = "c64"
        else:
            sfn = None
            mode = "c64"

        w, V_sel, idx_sel = selective_eig(G, select_fn=sfn, mode=mode)
        order = np.argsort(w.real)
        w = w[order]
        inv_order = np.empty(M, dtype=np.intp)
        inv_order[order] = np.arange(M)
        sel_sorted_pos = inv_order[idx_sel]
        pos_to_col = np.full(M, -1, dtype=np.intp)
        pos_to_col[sel_sorted_pos] = np.arange(len(idx_sel))
        I_sel = np.sum(np.abs(V_sel.reshape(N, 3, len(idx_sel)))**2, axis=1)
    else:
        G = build_scalar_G(pos)
        M = N
        w, V_sel = sla.eig(G, check_finite=False, overwrite_a=True)
        order = np.argsort(w.real)
        w = w[order]; V_sel = V_sel[:, order]
        pos_to_col = np.arange(M, dtype=np.intp)
        I_sel = np.abs(V_sel)**2

    I_sel = I_sel / (np.sum(I_sel, axis=0, keepdims=True) + 1e-30)
    ms = I_sel.shape[1]
    iprs_sel = np.sum(I_sel**2, axis=0)
    if ms > 0:
        top2_idx = np.argpartition(I_sel, -2, axis=0)[-2:, :]
        col = np.arange(ms)
        W2_sel = I_sel[top2_idx[0], col] + I_sel[top2_idx[1], col]
        d12_sel = np.linalg.norm(pos[top2_idx[0]] - pos[top2_idx[1]], axis=-1)
        p4 = np.partition(I_sel, N - 4, axis=0)[N - 4:, :]
        W4_sel = np.sum(p4, axis=0)
        r_cm = I_sel.T @ pos
        r2_site = np.sum(pos**2, axis=1)
        rg_sel = np.sqrt(np.maximum(0.0, (I_sel.T @ r2_site) - np.sum(r_cm**2, axis=1))) / R
    else:
        W2_sel = d12_sel = W4_sel = rg_sel = np.empty(0, dtype=np.float64)

    re_w = w.real
    im_w = np.maximum(w.imag, 1e-15)

    if geom == "shu42":
        win_defs = [(f"[{b:.2f},{b+0.75:.2f}]", b, b + 0.75) for b in np.arange(-9.0, -4.5, 0.75)] + \
                   [("[-3,-2]", -3.0, -2.0), ("[-2,-1]", -2.0, -1.0), ("[-1,0]", -1.0, 0.0)]
    elif label in ("Pois_e0.06", "Pois_e0.12", "Pois_e0.25"):
        win_defs = [
            ("[-8,-6]", -8.0, -6.0), ("[-6,-5]", -6.0, -5.0), ("[-5,-4]", -5.0, -4.0),
            ("[-4,-3.5]", -4.0, -3.5), ("[-3.5,-3]", -3.5, -3.0),
            ("[-3,-2.5]", -3.0, -2.5), ("[-2.5,-2]", -2.5, -2.0),
            ("[-2,-1.5]", -2.0, -1.5), ("[-1.5,-1]", -1.5, -1.0),
            ("[-3,-2]", -3.0, -2.0), ("[-1,0]", -1.0, 0.0),
        ]
    elif label in ("Hard50_e0.00", "Hard85_e0.00", "Hard85_e1.00"):
        win_defs = [("[-3,-2]", -3.0, -2.0), ("[-2,-1]", -2.0, -1.0), ("[-1,0]", -1.0, 0.0), ("[0,1]", 0.0, 1.0)]
    else:
        win_defs = [
            ("[-8,-6]", -8.0, -6.0), ("[-6,-5]", -6.0, -5.0), ("[-5,-4]", -5.0, -4.0),
            ("[-4,-3.5]", -4.0, -3.5), ("[-3.5,-3]", -3.5, -3.0),
            ("[-3,-2.5]", -3.0, -2.5), ("[-2.5,-2]", -2.5, -2.0),
            ("[-2,-1.5]", -2.0, -1.5), ("[-1.5,-1]", -1.5, -1.0),
            ("[-2.25,-1.75]", -2.25, -1.75), ("[-1.25,-1.0]", -1.25, -1.0),
            ("[-3,-2]", -3.0, -2.0), ("[-2,-1]", -2.0, -1.0),
            ("[-1,0]", -1.0, 0.0), ("[0,1]", 0.0, 1.0),
        ]

    out = {}
    for wname, lo, hi in win_defs:
        idx = np.where((re_w >= lo) & (re_w < hi))[0]
        if len(idx) < 4:
            out[wname] = None; continue
        mds = (re_w[idx[-1]] - re_w[idx[0]]) / max(len(idx) - 1, 1)

        def pack(sub, cols):
            if len(sub) < 3:
                return None
            gs = im_w[sub] / (mds + 1e-30)
            return (
                len(sub),
                float(np.exp(np.mean(np.log(gs)))),
                float(1.0 / np.mean(1.0 / gs)),
                float(np.quantile(gs, 0.05)),
                float(np.exp(np.mean(np.log(iprs_sel[cols])))),
                float(np.median(rg_sel[cols])),
            )

        cols_all = pos_to_col[idx]
        have_all = bool(np.all(cols_all >= 0))
        sub_sup = idx[im_w[idx] >= 1.0]

        if have_all:
            w2_idx = W2_sel[cols_all]
            m_d50 = w2_idx > 0.5
            m_nd2 = ~m_d50
            sub_nd2 = idx[m_nd2]; cols_nd2 = cols_all[m_nd2]
            m_nd4 = (W4_sel[cols_all] <= 0.7) & (im_w[idx] < 0.5)
            sub_nd4 = idx[m_nd4]; cols_nd4 = cols_all[m_nd4]
            d12_dim = float(np.median(d12_sel[cols_all[m_d50]])) if np.any(m_d50) else np.nan
            out[wname] = {
                "frac": len(idx) / M,
                "f_d50": float(np.mean(m_d50)),
                "f_d80": float(np.mean(w2_idx > 0.8)),
                "d12": d12_dim,
                "n_sup": len(sub_sup),
                "all": pack(idx, cols_all),
                "nd2": pack(sub_nd2, cols_nd2),
                "nd4s": pack(sub_nd4, cols_nd4),
            }
        else:
            # Subradiant-only selection (Pois_e0.06/0.12/0.25 outside [-3,-2]): exact for nd4s
            sub_im = idx[im_w[idx] < 0.5]
            cols_im = pos_to_col[sub_im]
            m_nd4 = W4_sel[cols_im] <= 0.7
            sub_nd4 = sub_im[m_nd4]; cols_nd4 = cols_im[m_nd4]
            out[wname] = {
                "frac": len(idx) / M,
                "f_d50": np.nan,
                "f_d80": np.nan,
                "d12": np.nan,
                "n_sup": len(sub_sup),
                "all": None,
                "nd2": None,
                "nd4s": pack(sub_nd4, cols_nd4),
            }
    return (label, N, out)

def compute_part2_profiles(seed):
    rng = np.random.default_rng(seed)
    N_p, rho_p = 800, 0.25
    R_p = (3.0 * N_p / (4.0 * np.pi * rho_p)) ** (1.0 / 3.0)
    pos_p = sample_sphere_poisson(N_p, R_p, rng)
    D_p = np.linalg.norm(pos_p[:, None, :] - pos_p[None, :, :], axis=-1)
    np.fill_diagonal(D_p, np.inf)
    med_nn = float(np.median(np.min(D_p, axis=1)))
    shells_def = [(0.01, 1.5), (1.5, 3.0), (3.0, 4.5), (4.5, 6.0), (6.0, 8.0)]
    prof_rows = []
    eps = 1e-11
    for m_name, lo, hi in [("vector", -2.25, -1.75), ("scalar", -1.25, -0.85)]:
        if m_name == "vector":
            G = build_vector_G(pos_p, eta_L=0.0)
            sfn = lambda w, lo=lo, hi=hi: (w.real >= lo - eps) & (w.real < hi + eps) & (w.imag < 0.5 + eps)
            w_all, V_sel, idx_sel = selective_eig(G, select_fn=sfn, mode="full")
            w_use = w_all[idx_sel]
            order = np.argsort(w_use.real); w_use = w_use[order]; V_sel = V_sel[:, order]
            I_site = np.sum(np.abs(V_sel.reshape(N_p, 3, len(idx_sel)))**2, axis=1)
        else:
            G = build_scalar_G(pos_p)
            w_all, V_all = sla.eig(G, check_finite=False, overwrite_a=True)
            mask = (w_all.real >= lo) & (w_all.real < hi) & (w_all.imag < 0.5)
            w_use = w_all[mask]; V_sel = V_all[:, mask]
            order = np.argsort(w_use.real); w_use = w_use[order]; V_sel = V_sel[:, order]
            I_site = np.abs(V_sel)**2
        I_site = I_site / (np.sum(I_site, axis=0, keepdims=True) + 1e-30)
        iprs = np.sum(I_site**2, axis=0)
        recs = []
        for k in range(len(w_use)):
            if not (lo <= w_use.real[k] < hi) or w_use.imag[k] >= 0.5:
                continue
            Is = I_site[:, k]
            s_idx = np.argsort(Is)[::-1]
            if float(np.sum(Is[s_idx[:4]])) > 0.7:
                continue
            pk = s_idx[0]
            d_pk = np.linalg.norm(pos_p - pos_p[pk], axis=1)
            rcm = Is @ pos_p
            rg = float(np.sqrt(max(0.0, float(np.sum(Is * np.sum((pos_p - rcm)**2, axis=1))))))
            p4 = pos_p[s_idx[:4]]
            d4 = np.linalg.norm(p4[:, None, :] - p4[None, :, :], axis=-1)
            np.fill_diagonal(d4, np.inf)
            d4_min = float(np.min(d4))
            sh = [float(np.median(np.log10(np.maximum(Is[(d_pk >= r0) & (d_pk < r1)], 1e-16))))
                  for r0, r1 in shells_def]
            recs.append((float(w_use.imag[k]), float(1.0 / iprs[k]), rg, d4_min, sh))
        recs.sort(key=lambda r: r[0])
        top = recs[:30]
        sh_med = [float(np.median([r[4][j] for r in top])) for j in range(len(shells_def))]
        prof_rows.append((
            m_name, lo, hi, len(recs),
            float(np.median([r[1] for r in top])),
            float(np.median([r[2] for r in top])),
            float(np.median([r[3] for r in top])),
            sh_med,
        ))
    return med_nn, prof_rows

def worker_part3_eig(args):
    tag, kind, params, x, f_vol, N, pack_type, eta_L, use_E, use_M, seed = args
    rng = np.random.default_rng(seed)
    rho = f_vol / ((4.0 / 3.0) * np.pi * (x ** 3))
    R = (3.0 * N / (4.0 * np.pi * rho)) ** (1.0 / 3.0)
    pos = sample_sphere_poisson(N, R, rng) if pack_type == "poisson" else sample_sphere_hard_mc(N, R, 2.0 * x, rng)
    a1, b1 = mie_ab(1, x, params["n"]) if kind == "homo" else mie_ab_coated(1, x, params["ba"]*x, params["nc"], params["ns"])
    dm = float(np.real(1.0 / (1j * b1)))
    M, n_ch = build_cemd_M(pos, a1, b1, eta_L=eta_L, use_E=use_E, use_M=use_M)
    Mdim = 6 * N if n_ch == 2 else 3 * N
    eps = 1e-11

    if tag in ("Cer_10_f03_trans", "Cer_6.0_f15_trans"):
        sfn = lambda w, dm=dm: ((w.real >= -0.75 - eps) & (w.real <= 0.75 + eps)) | (
            (w.real >= dm - eps) & (w.real <= dm + 1.0 + eps))
        mode = "full"
    elif tag == "Si_3.5_f40_MDtrans":
        sfn = lambda w: ((w.real >= -0.75 - eps) & (w.real <= 0.75 + eps)) | (
            (w.real >= -1.5 - eps) & (w.real <= -0.5 + eps))
        mode = "c64"
    elif tag == "Si_3.5_f40_MDonly":
        sfn = lambda w: (w.real >= -0.75 - eps) & (w.real <= 0.75 + eps)
        mode = "c64"
    else:
        sfn = lambda w: (w.real >= -0.75 - eps) & (w.real <= 0.75 + eps)
        mode = "c64"

    w, V_sel, idx_sel = selective_eig(M, select_fn=sfn, mode=mode)
    order = np.argsort(w.real)
    w = w[order]
    inv_order = np.empty(Mdim, dtype=np.intp)
    inv_order[order] = np.arange(Mdim)
    pos_to_col = np.full(Mdim, -1, dtype=np.intp)
    pos_to_col[inv_order[idx_sel]] = np.arange(len(idx_sel))
    ms = len(idx_sel)

    if n_ch == 2:
        Ve = V_sel[:3*N].reshape(N, 3, ms); Vm = V_sel[3*N:].reshape(N, 3, ms)
        I_sel = np.sum(np.abs(Ve)**2, axis=1) + np.sum(np.abs(Vm)**2, axis=1)
        f_mag_sel = np.sum(np.abs(Vm)**2, axis=(0, 1)) / (np.sum(I_sel, axis=0) + 1e-30)
    else:
        I_sel = np.sum(np.abs(V_sel.reshape(N, 3, ms))**2, axis=1)
        f_mag_sel = np.ones(ms) if use_M else np.zeros(ms)

    I_sel = I_sel / (np.sum(I_sel, axis=0, keepdims=True) + 1e-30)
    iprs_sel = np.sum(I_sel**2, axis=0)
    if ms > 0:
        top2 = np.argpartition(I_sel, -2, axis=0)[-2:, :]
        W2_sel = I_sel[top2[0], np.arange(ms)] + I_sel[top2[1], np.arange(ms)]
    else:
        W2_sel = np.empty(0, dtype=np.float64)
    re_w = w.real
    gam = np.maximum(-w.imag, 1e-15)

    def eval_win(lo, hi):
        idx = np.where((re_w >= lo) & (re_w <= hi))[0]
        if len(idx) < 4:
            return None
        cols = pos_to_col[idx]
        if np.any(cols < 0):
            return None
        mds = (re_w[idx[-1]] - re_w[idx[0]]) / max(len(idx) - 1, 1)
        def st(ix, cs):
            if len(ix) < 3:
                return None
            return (
                float(np.exp(np.mean(np.log(gam[ix]))) / (mds + 1e-30)),
                float(1.0 / (np.mean(1.0 / gam[ix]) * (mds + 1e-30))),
                float(np.exp(np.mean(np.log(iprs_sel[cs])))),
                float(np.mean(f_mag_sel[cs])),
            )
        w2_i = W2_sel[cols]
        m_nd = w2_i <= 0.5
        return (len(idx) / (3.0 * N), float(np.mean(w2_i > 0.5)), st(idx, cols), st(idx[m_nd], cols[m_nd]))

    res = {
        "win_0.75": eval_win(-0.75, 0.75),
        "bc_ReLG": eval_win(dm, dm + 1.0) if tag in ("Cer_10_f03_trans", "Cer_6.0_f15_trans") else None,
        "bulk_m15": eval_win(-1.5, -0.5) if tag == "Si_3.5_f40_MDtrans" else None,
    }
    return ("eig", tag, x, N, rho, dm, res)

def worker_part3_slab(args):
    tag, n_idx, x, f_vol, L, R_cyl, eta_L, seed = args
    rng = np.random.default_rng(seed)
    rho = f_vol / ((4.0 / 3.0) * np.pi * (x ** 3))
    N_est = int(round(rho * np.pi * R_cyl**2 * L))
    pos = sample_cylinder_hard_mc(N_est, R_cyl, L, 2.0 * x, rng)
    a1, b1 = mie_ab(1, x, n_idx)
    T_a, t_coh = measure_slab_transmission(pos, R_cyl, L, a1, b1, eta_L=eta_L, n_det=37)
    return ("slab", tag, x, L, T_a, t_coh)

# ==============================================================================
# PART 4 HELPERS: FLUORESCENCE-MIMICRY THEOREM, 3D SLAB SCT, FRESNEL TIR
# ==============================================================================
def rsinh_stable(k, z, L):
    kz, kL = k * z, k * L
    num = np.where(np.abs(kz) < 1e-4, 2.0*kz*(1.0 - kz + (2.0/3.0)*kz**2), 1.0 - np.exp(-2.0*kz))
    den = np.where(np.abs(kL) < 1e-4, 2.0*kL*(1.0 - kL + (2.0/3.0)*kL**2), 1.0 - np.exp(-2.0*kL))
    return np.exp(-k * (L - z)) * (num / den)

def F_fl_exact(q, Le, z1, De, k_e0, k_f0):
    ke = np.sqrt(q*q + k_e0*k_e0)
    kf = np.sqrt(q*q + k_f0*k_f0)
    if abs(k_f0 - k_e0) < 1e-10 * max(1.0, abs(k_e0)):
        k = ke
        def u_coth(u):
            return np.where(np.abs(u) < 1e-4, 1.0 + u*u/3.0 - u**4/45.0, u / np.tanh(u))
        return (rsinh_stable(k, z1, Le) / (2.0 * De * k * k)) * (u_coth(k * Le) - u_coth(k * z1))
    return (rsinh_stable(kf, z1, Le) - rsinh_stable(ke, z1, Le)) / (De * (ke*ke - kf*kf))

def fl_widths_exact(Le, z1, De, k_e0, k_f0, w0_sq=0.0):
    h = 1e-4 / max(Le, 1.0)
    f0 = float(F_fl_exact(0.0, Le, z1, De, k_e0, k_f0))
    f1 = float(F_fl_exact(h, Le, z1, De, k_e0, k_f0))
    f2 = float(F_fl_exact(2.0*h, Le, z1, De, k_e0, k_f0))
    c1 = (4.0*(np.log(f1) - np.log(f0))/(h*h) - (np.log(f2) - np.log(f0))/(4.0*h*h)) / 3.0
    rho2 = w0_sq - 4.0 * c1
    integ, _ = quad(lambda q: (float(F_fl_exact(q, Le, z1, De, k_e0, k_f0))*np.exp(-0.25*q*q*w0_sq))**2 * q,
                    0.0, 35.0/np.sqrt(max(rho2, 1e-6)), epsabs=0.0, epsrel=1e-12, limit=250)
    return rho2, (f0 * f0) / integ

def eval_fl_exact_time(ts, Le, z1, De, ga_e, r_fl, gf, w0_sq=0.0):
    def S0_exact(tau_arr):
        tau_arr = np.asarray(tau_arr, dtype=np.float64)
        out = np.zeros_like(tau_arr)
        u = De * tau_arr / (Le * Le)
        m_sm = u < 0.08
        if np.any(m_sm):
            t_s = tau_arr[m_sm]; acc = np.zeros_like(t_s)
            for m in range(-4, 5):
                d1, d2 = (2*m + 1)*Le - z1, (2*m + 1)*Le + z1
                acc += (d1*np.exp(-d1*d1/(4.0*De*t_s)) - d2*np.exp(-d2*d2/(4.0*De*t_s))) / np.sqrt(4.0*np.pi*De*t_s**3)
            out[m_sm] = 0.5 * acc
        m_lg = ~m_sm
        if np.any(m_lg):
            t_l = tau_arr[m_lg]
            ns = np.arange(1, 35)[:, None]
            sgn = ((-1.0)**(ns + 1)) * ns * np.sin(ns * np.pi * z1 / Le)
            out[m_lg] = (2.0*np.pi*De/(Le*Le)) * np.sum(sgn * np.exp(-De*((ns*np.pi/Le)**2)*t_l[None, :]), axis=0)
        return out

    xg, wg = np.polynomial.legendre.leggauss(96)
    T0_a, r2_a, wpr2_a = [], [], []
    for t in ts:
        t1 = min(t, 3.0 * max(0.2, 0.25 * Le * Le / De))
        if t > t1:
            taus = np.concatenate([0.5*t1*(xg + 1.0), t1 + 0.5*(t - t1)*(xg + 1.0)])
            w_tau = np.concatenate([0.5*t1*wg, 0.5*(t - t1)*wg])
        else:
            taus = 0.5*t*(xg + 1.0); w_tau = 0.5*t*wg
        Tel_sc = np.exp(-(ga_e - gf)*t) * S0_exact(np.array([t]))[0]
        W_sc = r_fl * gf * taus * np.exp(-(ga_e - gf)*taus) * S0_exact(taus)
        T0_sc = Tel_sc + np.sum(w_tau * W_sc)
        T0_a.append(T0_sc * np.exp(-gf * t))
        r2_a.append(w0_sq + 4.0*De*(t*Tel_sc + np.sum(w_tau * taus * W_sc)) / T0_sc)
        t_all = np.append(taus, t); mu_all = np.append(w_tau * W_sc, Tel_sc)
        I2_sc = float(mu_all @ ((1.0 / (2.0*(De*(t_all[:, None] + t_all[None, :]) + 0.5*w0_sq))) @ mu_all))
        wpr2_a.append((T0_sc * T0_sc) / I2_sc)
    return np.array(T0_a), np.array(r2_a), np.array(wpr2_a)

def solve_sct_D_bulk(s, kl, D0=1.0, l_mfp=1.0):
    q_max = 1.0 / (3.0 * l_mfp)
    pref = 3.0 * l_mfp / (kl * kl)
    xi_ex = 6.0 * l_mfp * (kl**2) / (1.0 - kl**4)
    u = 1.0 / xi_ex + 0.5 * np.sqrt(s / D0)
    for _ in range(35):
        sq = np.sqrt(q_max*q_max + u*u)
        f = s/(D0*u*u) + pref*(sq - u) - 1.0
        df = -2.0*s/(D0*u**3) + pref*(u/sq - 1.0)
        step = f / df; u -= step
        if abs(step) < 1e-14 * max(1.0, abs(u)):
            break
    return D0 * (s / (D0*u*u)), xi_ex

def eval_sct_slab_time(ts, L, kl, D0=1.0, l_mfp=1.0, gamma_a=0.0):
    z0, z_p = (2.0/3.0)*l_mfp, l_mfp
    h = 1e-4 / max(L, 1.0)
    _, xi_ex = solve_sct_D_bulk(1.0 + 0j, kl, D0, l_mfp)
    def T_sct(q_arr, s_val):
        Ds, _ = solve_sct_D_bulk(s_val, kl, D0, l_mfp)
        k = np.sqrt(q_arr*q_arr + s_val/Ds)
        b = k * z0 * (Ds / D0)
        num = (1.0 + b) - (1.0 - b)*np.exp(-2.0*k*z_p)
        den = (1.0 + b)**2 - (1.0 - b)**2 * np.exp(-2.0*k*L)
        return np.exp(-k*(L - z_p)) * (num / den)
    T0_l, wpr2_l = [], []
    M = 28
    xg, wg = np.polynomial.legendre.leggauss(40)
    for t in ts:
        r = 2.0*M/(5.0*t)
        kk = np.arange(1, M); th = kk*np.pi/M; cot_th = 1.0/np.tan(th)
        sn = np.concatenate([[r + 0j], r*th*(cot_th + 1j)])
        wn = np.concatenate([[0.5 + 0j], 1.0 + 1j*(th/(np.sin(th)**2) - cot_th)])
        v012 = (r/M)*np.real(sum(w*np.exp(s*t)*T_sct(np.array([0.0, h, 2*h]), s) for s, w in zip(sn, wn)))
        T0_l.append(v012[0] * np.exp(-gamma_a * t))
        c1 = (4.0*(np.log(v012[1])-np.log(v012[0]))/(h*h) - (np.log(v012[2])-np.log(v012[0]))/(4*h*h))/3.0
        q_max = 12.0 / np.sqrt(max(-4.0*c1, 0.1))
        qs = 0.5*q_max*(xg + 1.0); wqs = 0.5*q_max*wg
        Tq = (r/M)*np.real(sum(w*np.exp(s*t)*T_sct(qs, s) for s, w in zip(sn, wn)))
        wpr2_l.append((v012[0]**2) / np.sum(wqs * Tq*Tq * qs))
    return np.array(T0_l), np.array(wpr2_l), xi_ex

def worker_part4b(args):
    Le, z1, De, ga_e, r_fl, gf, k_e0 = args
    ts_fl = np.linspace(max(0.05, 0.015*Le*Le/De), 60.0, 200)
    T0, _, wpr2_t = eval_fl_exact_time(ts_fl, Le, z1, De, ga_e, r_fl, gf)
    _, wpr2_inf = fl_widths_exact(Le, z1, De, k_e0, k_e0)
    ov = float(np.max(wpr2_t) / wpr2_inf)
    rel_inf = abs(wpr2_t[-1] - wpr2_inf) / wpr2_inf
    gam_late = -(np.log(T0[-1]) - np.log(T0[-2])) / (ts_fl[-1] - ts_fl[-2])
    _, wp_p = fl_widths_exact(Le + 1.0, z1, De, k_e0, k_e0)
    _, wp_m = fl_widths_exact(Le - 1.0, z1, De, k_e0, k_e0)
    R_fl = ((wp_p - wp_m)/4.0) / np.sqrt(De / (ga_e - gam_late))
    return (Le, ov, rel_inf, gam_late, R_fl)

def worker_part4c(args):
    L_s, kl, ga_sct = args
    ts_sct = np.geomspace(0.04*L_s*L_s, 4000.0, 14)
    T0_a, wp_a, xi_ex = eval_sct_slab_time(ts_sct, L_s, kl, 1.0, 1.0, gamma_a=ga_sct)
    _, wp_0, _ = eval_sct_slab_time(ts_sct, L_s, kl, 1.0, 1.0, gamma_a=0.0)
    abs_err = float(np.max(np.abs(wp_a - wp_0) / wp_0))
    mono = bool(np.all(np.diff(wp_a) > 0))
    gam_l = -(np.log(T0_a[-1]) - np.log(T0_a[-2])) / (ts_sct[-1] - ts_sct[-2])
    return (L_s, xi_ex, float(wp_a[-1]), mono, abs_err, float(gam_l))

def fresnel_internal_R(n_rel):
    th_c = np.arcsin(1.0 / n_rel)
    def R_unpol(th):
        if th >= th_c:
            return 1.0
        ct = np.sqrt(max(0.0, 1.0 - (n_rel*np.sin(th))**2))
        ci = np.cos(th)
        rs = (n_rel*ci - ct)/(n_rel*ci + ct)
        rp = (ci - n_rel*ct)/(ci + n_rel*ct)
        return 0.5*(rs*rs + rp*rp)
    C1, _ = quad(lambda th: 2.0*R_unpol(th)*np.sin(th)*np.cos(th), 0.0, 0.5*np.pi, points=[th_c], epsrel=1e-12)
    C2, _ = quad(lambda th: 3.0*R_unpol(th)*np.sin(th)*(np.cos(th)**2), 0.0, 0.5*np.pi, points=[th_c], epsrel=1e-12)
    R_eff = (C1 + C2) / (2.0 - C1 + C2)
    return np.degrees(th_c), np.cos(th_c), C1, R_eff, (2.0/3.0)*(1.0 + R_eff)/(1.0 - R_eff)

def _dispatch_job(job):
    kind, payload = job
    if kind == "p1c":
        return ("p1c", worker_part1c(payload))
    if kind == "p2a":
        return ("p2a", worker_part2a(payload))
    if kind == "p2b":
        return ("p2b", worker_part2(payload))
    if kind == "p2b4":
        return ("p2b4", compute_part2_profiles(payload))
    if kind == "p3e":
        return ("p3e", worker_part3_eig(payload))
    if kind == "p3s":
        return ("p3s", worker_part3_slab(payload))
    if kind == "p4b":
        return ("p4b", worker_part4b(payload))
    if kind == "p4c":
        return ("p4c", worker_part4c(payload))
    raise ValueError(kind)

# ==============================================================================
# MAIN VERIFICATION SUITE (UNIFIED LPT-SCHEDULED POOL)
# ==============================================================================
if __name__ == "__main__":
    t_start = time.time()
    n_workers = min(10, max(1, os.cpu_count() or 4))
    print(f"PC-000336 Revised Verification Suite (workers={n_workers})")

    # --- Prepare deterministic inputs for all parallel jobs before launching unified pool ---
    G_tab = build_gaunt_table(l_max=3)
    base8 = np.array([[i, j, k] for i in (-1.0, 1.0) for j in (-1.0, 1.0) for k in (-1.0, 1.0)], dtype=np.float64) * 1.04
    rng8 = np.random.default_rng(2026)
    for _ in range(80):
        for i in range(8):
            tr = base8[i] + rng8.uniform(-0.15, 0.15, size=3)
            if np.linalg.norm(tr) > 2.35:
                continue
            d2 = np.sum((base8 - tr)**2, axis=1); d2[i] = 100.0
            if np.all(d2 >= 2.002**2):
                base8[i] = tr
    audit_cases = [
        ("TiO2 (2.6, d~2.1a, 1st MD)", "homo",   {"n": 2.6},  1.135, 1.00),
        ("TiO2 (2.6, d~2.1a, 1st ED)", "homo",   {"n": 2.6},  1.500, 1.00),
        ("Si   (3.5, d~2.1a, 1st MD)", "homo",   {"n": 3.5},  0.861, 1.00),
        ("Si   (3.5, d~2.1a, 1st ED)", "homo",   {"n": 3.5},  1.148, 1.00),
        ("Ge   (4.0, d~2.1a, 1st MD)", "homo",   {"n": 4.0},  0.757, 1.00),
        ("Cer  (6.0, d~2.1a, touch )", "homo",   {"n": 6.0},  0.512, 1.00),
        ("Cer  (6.0, d~3.0a, f~15% )", "homo",   {"n": 6.0},  0.512, 1.43),
        ("Cer (10.0, d~2.1a, touch )", "homo",   {"n": 10.0}, 0.311, 1.00),
        ("Cer (10.0, d~5.0a, f~3%  )", "homo",   {"n": 10.0}, 0.311, 2.38),
        ("HolSi(0.7, d~2.1a, 1st MD)", "coated", {"ba": 0.7, "nc": 1.0, "ns": 3.5}, 0.997, 1.00),
    ]

    # Pre-draw Part 2A x0 arrays in exact original RNG order for bit-for-bit identical SHU ground states
    rng_shu = np.random.default_rng(3360)
    chis_2a = [0.15, 0.25, 0.35, 0.42, 0.45]
    tasks_2a = [(chi, rng_shu.uniform(0.0, 1.0, size=(300, 3)).ravel()) for chi in chis_2a]

    # Full Pass-1 realization counts restored identically (254 Part 2 solves, 342 Part 3 solves)
    Ns_p2 = [180, 320, 480, 800]
    nr_main      = {180: 10, 320: 8, 480: 6, 800: 4}
    nr_sub_orig  = {180: 8,  320: 6, 480: 5, 800: 3}
    nr_sub       = {180: 8,  320: 6, 480: 5, 800: 3}
    nr_scal      = {180: 12, 320: 10, 480: 8, 800: 6}
    Ns_shu       = [140, 220, 320]
    nr_shu       = {140: 5, 220: 4, 320: 3}

    tasks_p2 = []
    seed = 50000
    cfg_p2 = [
        ("Pois_e0.00",   "vector", "poisson", 0.25, 0.00, nr_main, nr_main),
        ("Pois_e0.06",   "vector", "poisson", 0.25, 0.06, nr_sub,  nr_sub_orig),
        ("Pois_e0.12",   "vector", "poisson", 0.25, 0.12, nr_sub,  nr_sub_orig),
        ("Pois_e0.25",   "vector", "poisson", 0.25, 0.25, nr_sub,  nr_sub_orig),
        ("Pois_e1.00",   "vector", "poisson", 0.25, 1.00, nr_sub,  nr_sub_orig),
        ("Hard50_e0.00", "vector", "hard50",  0.25, 0.00, nr_sub,  nr_sub_orig),
        ("Hard85_e0.00", "vector", "hard85",  0.25, 0.00, nr_sub,  nr_sub_orig),
        ("Hard85_e1.00", "vector", "hard85",  0.25, 1.00, nr_sub,  nr_sub_orig),
        ("Scal_r0.25",   "scalar", "poisson", 0.25, 0.00, nr_scal, nr_scal),
    ]
    for label, model, geom, rho, eta_L, nrd, nrd_orig in cfg_p2:
        for N in Ns_p2:
            for r_i in range(nrd_orig[N]):
                seed += 1
                if r_i < nrd[N]:
                    tasks_p2.append((label, model, geom, rho, eta_L, N, seed))

    cfg_shu = [
        ("SHU42_r050_e1.0", "vector", "shu42", 0.50, 1.0),
        ("SHU42_r050_e0.0", "vector", "shu42", 0.50, 0.0),
        ("SHU42_r015_e1.0", "vector", "shu42", 0.15, 1.0),
    ]
    for label, model, geom, rho, eta_L in cfg_shu:
        for N in Ns_shu:
            for _ in range(nr_shu[N]):
                seed += 1
                tasks_p2.append((label, model, geom, rho, eta_L, N, seed))

    # Part 3B + 3C tasks: full Pass-1 realization counts restored identically
    Ns_e = [100, 150, 210, 320]
    nr_e_full = {100: 6, 150: 5, 210: 4, 320: 3}
    nr_e_bulk = {100: 6, 150: 5, 210: 4, 320: 3}
    eig_suite = [
        ("TiO2_2.6_f45_full",   "homo",   {"n": 2.6}, 1.160,  0.45, "hard",    1.0, True,  True),
        ("Si_3.5_f40_pois",     "homo",   {"n": 3.5}, 0.950,  0.40, "poisson", 1.0, True,  True),
        ("Si_3.5_f40_full",     "homo",   {"n": 3.5}, 0.950,  0.40, "hard",    1.0, True,  True),
        ("Si_3.5_f40_MDonly",   "homo",   {"n": 3.5}, 0.950,  0.40, "hard",    1.0, False, True),
        ("Si_3.5_f40_MDtrans",  "homo",   {"n": 3.5}, 0.950,  0.40, "hard",    0.0, False, True),
        ("Ge_4.0_f35_full",     "homo",   {"n": 4.0}, 0.790,  0.35, "hard",    1.0, True,  True),
        ("HolSi_0.7_f40_full",  "coated", {"ba": 0.70, "nc": 1.0, "ns": 3.5}, 1.050, 0.40, "hard", 1.0, True, True),
        ("Cer_6.0_f15_full",    "homo",   {"n": 6.0}, 0.525,  0.15, "hard",    1.0, True,  True),
        ("Cer_6.0_f15_trans",   "homo",   {"n": 6.0}, 0.525,  0.15, "hard",    0.0, True,  True),
        ("Cer_6.0_f15_res_e0",  "homo",   {"n": 6.0}, 0.512,  0.15, "hard",    0.0, True,  True),
        ("Cer_10_f03_full",     "homo",   {"n":10.0}, 0.314,  0.03, "hard",    1.0, True,  True),
        ("Cer_10_f03_trans",    "homo",   {"n":10.0}, 0.314,  0.03, "hard",    0.0, True,  True),
        ("Cer_10_f03_res_e0",   "homo",   {"n":10.0}, 0.3115, 0.03, "hard",    0.0, True,  True),
    ]
    tasks_e = []
    seed = 75000
    for row in eig_suite:
        tag, kind, params, x, f_vol, pk, eta_L, uE, uM = row
        nrd = nr_e_full if tag in ("Cer_6.0_f15_trans", "Cer_10_f03_trans") else nr_e_bulk
        for N in Ns_e:
            for r_i in range(nr_e_full[N]):
                seed += 1
                if r_i < nrd[N]:
                    tasks_e.append((tag, kind, params, x, f_vol, N, pk, eta_L, uE, uM, seed))

    Ls_sl = [4.0, 5.5, 7.0]
    slab_suite = [
        ("Si3.5_f40_full",    3.5, 0.940, 0.40, 1.0),
        ("Si3.5_f40_full",    3.5, 1.020, 0.40, 1.0),
        ("Cer6.0_f10_full",   6.0, 0.525, 0.10, 1.0),
        ("Cer6.0_f10_trans",  6.0, 0.525, 0.10, 0.0),
        ("Cer6.0_f15_trans",  6.0, 0.525, 0.15, 0.0),
        ("Cer6.0_f10_res_e0", 6.0, 0.512, 0.10, 0.0),
    ]
    tasks_s = []
    for tag, n_i, x, fv, eL in slab_suite:
        for L in Ls_sl:
            for _ in range(6):
                seed += 1
                tasks_s.append((tag, n_i, x, fv, L, 14.0, eL, seed))

    # Part 4 parameters for parallel 4B & 4C jobs
    De, tau_a, tau_f, r_fl, z1 = 11.9e3, 0.92, 3.85, 0.0044, 2.0
    ga_e, gf = 1.0/tau_a, 1.0/tau_f
    L_a, L_eff = np.sqrt(De/ga_e), np.sqrt(De/(ga_e - gf))
    k_e0 = 1.0 / L_eff
    kl_sct, ga_sct = 0.85, 0.01

    # Assemble unified LPT-sorted job list (descending estimated cost -> zero tail stragglers)
    all_jobs = []
    for idx_c, (lbl, knd, prm, xv, sc) in enumerate(audit_cases):
        all_jobs.append((0.7, ("p1c", (idx_c, lbl, knd, prm, xv, sc, base8, G_tab))))
    for chi, x0 in tasks_2a:
        all_jobs.append((0.8 + 2.0 * chi, ("p2a", (chi, x0))))
    for t in tasks_p2:
        lbl, mdl, gm, _, _, N, _ = t
        dim = (3 * N) if mdl == "vector" else N
        est = (dim / 1000.0) ** 3 * (1.8 if gm != "shu42" else 3.0)
        all_jobs.append((est, ("p2b", t)))
    all_jobs.append((12.0, ("p2b4", 777)))
    for t in tasks_e:
        tag, _, _, _, _, N, _, _, uE, uM, _ = t
        dim = (6 * N) if (uE and uM) else (3 * N)
        fac_m = 0.7 if tag in ("Cer_10_f03_full", "Cer_6.0_f15_full", "Ge_4.0_f35_full", "Si_3.5_f40_pois") else 1.0
        all_jobs.append((fac_m * (dim / 1000.0) ** 3 * 1.6, ("p3e", t)))
    for t in tasks_s:
        _, _, x, fv, L, Rc, _, _ = t
        rho_s = fv / ((4.0 / 3.0) * np.pi * (x ** 3))
        N_s = rho_s * np.pi * Rc * Rc * L
        all_jobs.append(((6.0 * N_s / 4000.0) ** 3 * 2.5, ("p3s", t)))
    for Le in [400.0, 800.0, 1200.0, 2000.0, 3000.0]:
        all_jobs.append((0.5, ("p4b", (Le, z1, De, ga_e, r_fl, gf, k_e0))))
    for L_s in [20.0, 40.0, 60.0]:
        all_jobs.append((0.6, ("p4c", (L_s, kl_sct, ga_sct))))

    all_jobs.sort(key=lambda item: item[0], reverse=True)
    jobs_payload = [item[1] for item in all_jobs]

    # Launch unified worker pool and run light serial checks on main thread concurrently!
    t_pool = time.time()
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        futs = [ex.submit(_dispatch_job, j) for j in jobs_payload]

        # --- Light serial Part 1A, 1B, 3A, 4A, 4D while workers start heavy N=800 solves ---
        rng1 = np.random.default_rng(101)
        pos15 = sample_sphere_poisson(15, 3.0, rng1)
        G_full = build_vector_G(pos15, eta_L=1.0)
        G_trans = build_vector_G(pos15, eta_L=0.0)
        im_diff = np.max(np.abs(G_full.imag - G_trans.imag))
        min_eig_im = np.min(np.linalg.eigvalsh(G_full.imag))

        x_test = 0.02
        pos2 = np.array([[0.0, 0.0, 0.0], [0.0, 0.0, x_test]])
        G2_0 = build_vector_G(pos2, eta_L=0.0)
        e2_0 = np.sort(np.linalg.eigvals(G2_0).real)
        err_par = abs(e2_0[0] - (-1.5 / x_test)) / (1.5 / x_test)
        err_perp = abs(e2_0[1] - (-0.75 / x_test)) / (0.75 / x_test)
        xs_pair = np.concatenate([np.geomspace(1e-3, 0.15, 500), np.linspace(0.15, 3.0, 2000), np.linspace(3.0, 30.0, 500)])
        cI_006 = 1.5*np.exp(1j*xs_pair)/xs_pair*(1+1j/xs_pair-1/xs_pair**2) + (1-0.06)*1.5/xs_pair**3
        min_perp_num = float(np.min(-cI_006.real))
        min_perp_ana = -1.0 / (2.0 * np.sqrt(6.0 * 0.06))
        # Exact finite-x hard-sphere parallel-dimer lower bound: Re Lambda_{par,-}(x;0) = 3(1-cos x - x sin x)/x^3 >= -3/(2x)
        a0_ref = 0.25 ** (-1.0 / 3.0)
        r50, r85 = 0.50 * a0_ref, 0.85 * a0_ref
        hs_exact = lambda xv: float(3.0 * (1.0 - np.cos(xv) - xv * np.sin(xv)) / (xv ** 3))
        hs50_ex, hs85_ex = hs_exact(r50), hs_exact(r85)
        hs50_env, hs85_env = -1.5 / r50, -1.5 / r85

        pos4 = np.array([[0.0, 0.0, 0.0], [1.9, 0.2, 0.3], [0.4, 2.0, -0.5], [-0.3, 0.6, 2.1]])
        a1_t, b1_t = mie_ab(1, 0.90, 3.5)
        p_t, m_t = solve_cemd_slab(pos4, a1_t, b1_t, eta_L=1.0)
        E0_j = np.zeros((4, 3), dtype=np.complex128); E0_j[:, 0] = np.exp(1j * pos4[:, 2])
        H0_j = np.zeros((4, 3), dtype=np.complex128); H0_j[:, 1] = np.exp(1j * pos4[:, 2])
        sig_cemd = float(6.0 * np.pi * np.imag(np.sum(np.conj(E0_j)*p_t + np.conj(H0_j)*m_t)))
        vswf4_rows = []
        for lmax in [1, 2, 3]:
            se, ss, _, _, _ = solve_multisphere_vswf(pos4, lmax, lambda l: mie_ab(l, 0.90, 3.5), G_tab)
            ot_err = abs(se - ss) / se
            cemd_err = abs(se - sig_cemd) / sig_cemd if lmax == 1 else None
            vswf4_rows.append((lmax, se, ss, ot_err, cemd_err))

        # Part 3A single-sphere Mie resonances & Kerker asymmetry
        p3a_rows = []
        xs_mie = np.linspace(0.2, 2.2, 4000)
        for name, fn in [("TiO2 (n=2.6)", lambda x: mie_ab(1, x, 2.6)),
                         ("Si (n=3.5)",   lambda x: mie_ab(1, x, 3.5)),
                         ("Ge (n=4.0)",   lambda x: mie_ab(1, x, 4.0)),
                         ("Cer (n=6.0)",  lambda x: mie_ab(1, x, 6.0)),
                         ("Cer (n=10.0)", lambda x: mie_ab(1, x, 10.0)),
                         ("HolSi (0.70)", lambda x: mie_ab_coated(1, x, 0.70*x, 1.0, 3.5))]:
            a1, b1 = fn(xs_mie)
            a1p, b1p = np.abs(a1)**2, np.abs(b1)**2
            ib = np.where((b1p[1:-1] > b1p[:-2]) & (b1p[1:-1] > b1p[2:]) & (b1p[1:-1] > 0.3))[0][0] + 1
            ias = np.where((a1p[1:-1] > a1p[:-2]) & (a1p[1:-1] > a1p[2:]) & (a1p[1:-1] > 0.3))[0]
            ia = ias[0] + 1 if len(ias) else np.argmax(a1p)
            g_as = np.real(a1 * np.conj(b1)) / (a1p + b1p + 1e-30)
            win = (xs_mie >= xs_mie[ib]*0.7) & (xs_mie <= xs_mie[ia]*1.1)
            ik_f = np.argmax(np.where(win, g_as, -9.0))
            ik_b = np.argmin(np.where(win, g_as, +9.0))
            p3a_rows.append((name, xs_mie[ib], xs_mie[ia], g_as[ik_f], xs_mie[ik_f], g_as[ik_b], xs_mie[ik_b]))

        # Part 4A analytical fluorescence checks & Part 4D Fresnel TIR
        r2_thin, _ = fl_widths_exact(10.0, 1e-4, De, k_e0, k_e0)
        p4a_rows = []
        for name_m, kf0_m, L_exp in [("Equal-wavelength", k_e0, L_eff), ("Stokes-shifted (Leff_f=180)", 1.0/180.0, 180.0)]:
            r2_3000, wp_3000 = fl_widths_exact(3000.0, z1, De, k_e0, kf0_m)
            _, wp_p = fl_widths_exact(3001.0, z1, De, k_e0, kf0_m)
            _, wp_m = fl_widths_exact(2999.0, z1, De, k_e0, kf0_m)
            slope = (wp_p - wp_m) / 4.0
            p4a_rows.append((name_m, wp_3000, slope, L_exp, wp_3000/r2_3000))
        p4d_fresnel = [(nm, *fresnel_internal_R(ne)) for nm, ne in [
            ("TiO2 powder (n_eff=1.50)", 1.50),
            ("Grynko 2605.25098 (n_eff=1.87)", 1.87),
            ("Dense Si f=40% (n_eff=2.34)", 2.34),
        ]]

        # Collect all parallel pool results
        res_p1c = {}
        res_p2a = {}
        res_p2 = []
        prof_2b4 = None
        res_e = []
        res_s = []
        res_p4b = {}
        res_p4c = {}
        for f in futs:
            kind, val = f.result()
            if kind == "p1c":
                res_p1c[val[0]] = val
            elif kind == "p2a":
                res_p2a[val[0]] = val
            elif kind == "p2b":
                res_p2.append(val)
            elif kind == "p2b4":
                prof_2b4 = val
            elif kind == "p3e":
                res_e.append(val)
            elif kind == "p3s":
                res_s.append(val)
            elif kind == "p4b":
                res_p4b[val[0]] = val
            elif kind == "p4c":
                res_p4c[val[0]] = val
    pool_elapsed = time.time() - t_pool

    # --------------------------------------------------------------------------
    # PART 1: PRINT & ASSERT
    # --------------------------------------------------------------------------
    print("\n" + "="*108)
    print("PART 1: UNITARY HELMHOLTZ IDENTITY, PAIR-DISPERSION BOUNDS, CEMD OPTICAL THEOREM & VSWF (l<=3) AUDIT")
    print("="*108)
    print(f"  [1A] Unitary Helmholtz check: max|Im(G_full) - Im(G_T)| = {im_diff:.2e}, min eig(Im G) = {min_eig_im:+.3e}")
    assert im_diff < 1e-14 and min_eig_im > 0.0
    print(f"       Small-x G_T pair check (x={x_test}): par rel_err={err_par:.2e}, perp rel_err={err_perp:.2e}")
    print(f"       Perp dimer floor at eta_L=0.06: full finite-x min={min_perp_num:.4f} vs leading analytic={min_perp_ana:.4f} (> -2.0)")
    print(f"       Hard-sphere pair cutoff (eta_L=0): Hard50 exact={hs50_ex:.4f} >= env {hs50_env:.4f}; Hard85 exact={hs85_ex:.4f} >= env {hs85_env:.4f}")
    assert err_par < 1e-3 and err_perp < 1e-3 and min_perp_num > -1.0
    assert hs50_ex >= hs50_env and hs85_ex >= hs85_env and hs50_ex > -2.0 and hs85_ex > -1.0

    for lmax, se, ss, ot_err, cemd_err in vswf4_rows:
        print(f"  [1B] 4-sphere VSWF l_max={lmax}: sigma_ext={se:.10f}, sigma_sca={ss:.10f}, OT rel_err={ot_err:.2e}")
        assert ot_err < 1e-12
        if lmax == 1:
            print(f"       Exact match l_max=1 VSWF vs 6N x 6N CEMD: rel_err={cemd_err:.2e}")
            assert cemd_err < 1e-12

    print("\n  [1C] 8-Sphere VSWF Quadrupole/Octupole Truncation Audit (l_max=1 vs 2 vs 3):")
    print(f"  {'Material / Spacing':>28} {'x':>6} | {'|a1|':>5} {'|b1|':>5} {'|a2|':>6} {'|b2|':>6} | {'err12':>7} {'f_L2':>7} {'err23':>7} {'W2/Wtot':>8}")
    audit_res = {}
    for idx_c in range(len(audit_cases)):
        _, label, x, aa1, ab1, aa2, ab2, err12, f_L2, err23, w2f = res_p1c[idx_c]
        audit_res[label] = (err12, f_L2, err23, w2f)
        print(f"  {label:>28} {x:6.3f} | {aa1:5.3f} {ab1:5.3f} {aa2:6.4f} {ab2:6.4f} | "
              f"{100*err12:6.2f}% {100*f_L2:6.2f}% {100*err23:6.3f}% {100*w2f:7.3f}%")
    assert audit_res["Si   (3.5, d~2.1a, 1st MD)"][0] < 0.05 and audit_res["Si   (3.5, d~2.1a, 1st MD)"][3] < 0.005
    assert audit_res["TiO2 (2.6, d~2.1a, 1st ED)"][3] > 0.08
    assert audit_res["Cer (10.0, d~2.1a, touch )"][0] > 0.30 and audit_res["Cer (10.0, d~5.0a, f~3%  )"][0] < 0.005

    # --------------------------------------------------------------------------
    # PART 2: PRINT & ASSERT
    # --------------------------------------------------------------------------
    print("\n" + "="*108)
    print("PART 2: WINDOW-RESOLVED 3N x 3N SCALING (DIMER/CLUSTER SEPARATED), SAME-WINDOW HARD-SPHERE, & 3D SHU")
    print("="*108)
    print("  [2A] 3D Stealthy Hyperuniform (SHU) Hard-Sphere Packing Bound (N=300 ground states, Phi < 1e-9):")
    print(f"  {'chi':>6} | {'Phi':>10} | {'d_min/a0':>9} {'f_max':>8} | {'(rho/k0^3)_max Si(x=0.861)':>26} {'Ge(x=0.757)':>12} {'n_min for rho=0.5':>18}")
    for chi in chis_2a:
        _, phi_v, dmin = res_p2a[chi]
        fmax = (np.pi / 6.0) * (dmin ** 3)
        rho_si = (dmin / (2.0 * 0.861)) ** 3
        rho_ge = (dmin / (2.0 * 0.757)) ** 3
        x_req = dmin / (2.0 * (0.5 ** (1.0 / 3.0)))
        n_min = np.pi / x_req
        print(f"  {chi:6.2f} | {phi_v:10.2e} | {dmin:9.4f} {100*fmax:7.2f}% | {rho_si:26.4f} {rho_ge:12.4f} {n_min:18.2f}")
        assert phi_v < 1e-9
        if chi == 0.45:
            assert fmax < 0.25 and rho_si < 0.10 and rho_ge < 0.15 and n_min > 5.5

    print(f"\n  [2B] Window-Resolved & Dimer-Separated Scaling ({len(tasks_p2)} solves; unified pool total {pool_elapsed:.1f}s):")
    agg2 = defaultdict(list)
    for label, N, out in res_p2:
        agg2[(label, N)].append(out)

    def summarize_window(label, wname, key, Ns_use):
        gt, gh, gq, ip, rg, cnt = [], [], [], [], [], []
        for N in Ns_use:
            vs = [r[wname][key] for r in agg2[(label, N)] if r[wname] is not None and r[wname][key] is not None]
            if len(vs) < 2:
                return None
            a = np.array(vs)
            cnt.append(float(np.mean(a[:, 0])))
            gt.append(float(np.exp(np.mean(np.log(a[:, 1])))))
            gh.append(float(np.exp(np.mean(np.log(a[:, 2])))))
            gq.append(float(np.exp(np.mean(np.log(a[:, 3])))))
            ip.append(float(np.exp(np.mean(np.log(a[:, 4])))))
            rg.append(float(np.mean(a[:, 5])))
        return {
            "cnt": cnt, "gt": gt, "gh": gh, "gq": gq, "ip": ip, "rg": rg,
            "bt": fit_slope(Ns_use, gt), "bh": fit_slope(Ns_use, gh),
            "bq05": fit_slope(Ns_use, gq), "D2": -fit_slope(Ns_use, ip),
        }

    print("\n  [2B-1] Same-Window Comparison (N = 180 -> 320 -> 480 -> 800, rho/k0^3 = 0.25):")
    print(f"  {'Config':>12} {'Window':>8} | {'fr%':>4} {'W2>.5':>5} {'d12':>4} | {'ALL IPR(180->800)':>19} {'D2':>6} {'bt':>6} {'g(800)':>6} | {'ND(W2<=.5) IPR->800':>19} {'D2n':>6} {'btn':>6} {'bq05n':>6} {'Rg/R':>5}")
    p2_tab = {}
    for label in ["Pois_e0.00", "Hard50_e0.00", "Hard85_e0.00", "Pois_e1.00", "Hard85_e1.00", "Scal_r0.25"]:
        for wn in ["[-3,-2]", "[-2,-1]", "[-1,0]", "[0,1]"]:
            vl = [r[wn] for r in agg2[(label, 800)] if r[wn] is not None]
            if not vl:
                continue
            fr = 100.0 * np.mean([v["frac"] for v in vl])
            fd50 = 100.0 * np.mean([v["f_d50"] for v in vl])
            d12s = [v["d12"] for v in vl if not np.isnan(v["d12"])]
            d12_s = f"{np.median(d12s):4.2f}" if d12s else " nan"
            sa = summarize_window(label, wn, "all", Ns_p2)
            sn = summarize_window(label, wn, "nd2", Ns_p2)
            p2_tab[(label, wn)] = (fr, fd50, sa, sn)
            if sa:
                as_ = f"{sa['ip'][0]:.4f}->{sa['ip'][-1]:.4f}({sa['ip'][-1]*800:3.0f})"
                a_m = f"{sa['D2']:+6.2f} {sa['bt']:+6.2f} {sa['gt'][-1]:6.2f}"
            else:
                as_ = "        N/A        "; a_m = "   N/A    N/A    N/A"
            if sn:
                ns_ = f"{sn['ip'][0]:.4f}->{sn['ip'][-1]:.4f}({sn['ip'][-1]*800:3.0f})"
                n_m = f"{sn['D2']:+6.2f} {sn['bt']:+6.2f} {sn['bq05']:+6.2f} {sn['rg'][-1]:5.2f}"
            else:
                ns_ = "        N/A        "; n_m = "   N/A    N/A    N/A   N/A"
            print(f"  {label:>12} {wn:>8} | {fr:4.1f} {fd50:4.1f}% {d12_s} | {as_:>19} {a_m} | {ns_:>19} {n_m}")

    assert p2_tab[("Pois_e0.00", "[-3,-2]")][0] < 7.0 and p2_tab[("Pois_e0.00", "[-3,-2]")][1] > 75.0
    assert p2_tab[("Pois_e0.00", "[-1,0]")][2]["D2"] > 2.7 and p2_tab[("Pois_e0.00", "[-1,0]")][2]["bt"] > 1.3
    assert p2_tab[("Pois_e0.00", "[-2,-1]")][2]["D2"] > 1.7 and p2_tab[("Pois_e0.00", "[-2,-1]")][2]["bt"] > 0.8
    assert p2_tab[("Hard85_e0.00", "[-2,-1]")][2]["D2"] > 2.6 and p2_tab[("Hard85_e0.00", "[-2,-1]")][2]["bt"] > 0.5
    assert p2_tab[("Scal_r0.25", "[-2,-1]")][3]["D2"] < 0.8 and p2_tab[("Scal_r0.25", "[-2,-1]")][3]["bq05"] < -2.0

    print("\n  [2B-2] Origin of Negative D2 in [-3,-2] (Pois_e0.00): O(N) Dimers vs O(1) Superradiant Sphere Modes:")
    for N in Ns_p2:
        vs = [r["[-3,-2]"] for r in agg2[("Pois_e0.00", N)] if r["[-3,-2]"] is not None]
        n_tot = np.mean([v["all"][0] for v in vs])
        f_dim = 100.0 * np.mean([v["f_d50"] for v in vs])
        n_sup = np.mean([v["n_sup"] for v in vs])
        ipr_a = np.exp(np.mean([np.log(v["all"][4]) for v in vs]))
        print(f"    N={N:3d}: total modes={n_tot:5.1f}, dimer frac(W2>.5)={f_dim:5.1f}%, superradiant(Im>=1)={n_sup:4.1f}, IPR_all={ipr_a:.4f}")

    print("\n  [2B-3] Global Spectrum Scan (Re Lambda in [-8, 0]) of Subradiant Non-Cluster Modes (W4<=0.7, Im<0.5):")
    print(f"  {'eta_L':>6} | {'[-3,-2] W2>.5':>13} | {'Min-bq05 Bin':>13} {'cnt(800)':>8} {'IPR(180->800)':>17} {'D2':>6} {'bt':>6} {'bq05':>6} {'Rg/R':>5} | {'Global Status':>26}")
    scan_bins = ["[-8,-6]", "[-6,-5]", "[-5,-4]", "[-4,-3.5]", "[-3.5,-3]", "[-3,-2.5]", "[-2.5,-2]", "[-2,-1.5]", "[-1.5,-1]", "[-1,0]"]
    for label, e_val in [("Pois_e0.00", 0.00), ("Pois_e0.06", 0.06), ("Pois_e0.12", 0.12), ("Pois_e0.25", 0.25), ("Pois_e1.00", 1.00)]:
        d50_m32 = 100.0 * np.mean([r["[-3,-2]"]["f_d50"] for r in agg2[(label, 800)] if r["[-3,-2]"] is not None])
        cands = []
        for wn in scan_bins:
            s = summarize_window(label, wn, "nd4s", Ns_p2)
            if s is not None:
                cands.append((wn, s))
        best_wn, bs = min(cands, key=lambda t: t[1]["bq05"])
        if bs["bt"] < 0.0 and bs["bq05"] < 0.0:
            status = "Narrow tail bt<0, bq05<0"
        elif bs["bq05"] < 0.0:
            status = "Crossover bt>0, bq05<0"
        else:
            status = "Globally extended (all>0)"
        print(f"  {e_val:6.2f} | {d50_m32:12.1f}% | {best_wn:>13} {bs['cnt'][-1]:8.1f} {bs['ip'][0]:.4f}->{bs['ip'][-1]:.4f} {bs['D2']:+6.2f} {bs['bt']:+6.2f} {bs['bq05']:+6.2f} {bs['rg'][-1]:5.2f} | {status:>26}")
        if e_val >= 0.25:
            assert bs["bt"] > 1.0 and bs["D2"] > 1.0 and bs["rg"][-1] > 0.45
        if e_val == 1.00:
            assert bs["bq05"] > 1.0 and bs["bt"] > 1.4 and bs["D2"] > 2.4

    print("\n  [2B-3b] Fine Band-Edge Comparison for Subradiant Non-Cluster Modes (W4<=0.7, Im<0.5):")
    for lbl, wns in [("Pois_e0.00", ["[-2.5,-2]", "[-2.25,-1.75]", "[-2,-1.5]", "[-1.5,-1]", "[-1,0]"]),
                     ("Scal_r0.25", ["[-1.25,-1.0]", "[-2,-1]", "[-1,0]", "[0,1]"])]:
        for wn in wns:
            s = summarize_window(lbl, wn, "nd4s", Ns_p2)
            if s is not None:
                print(f"    {lbl:>10} {wn:>13}: cnt(800)={s['cnt'][-1]:5.1f}, IPR={s['ip'][0]:.4f}->{s['ip'][-1]:.4f}, D2={s['D2']:+5.2f}, bt={s['bt']:+5.2f}, bq05={s['bq05']:+5.2f}, g(800)={s['gt'][-1]:6.2f}, Rg/R={s['rg'][-1]:.2f}")

    print("\n  [2B-4] Individual Multi-Site Mode Spatial Decay Profile at N=800, rho=0.25 (30 lowest-g ND4 modes, shells k0*r in [0-1.5, 1.5-3, 3-4.5, 4.5-6, 6-8]):")
    med_nn, prof_rows = prof_2b4
    for m_name, lo, hi, n_tot, m_eff, rg_m, d4_m, sh_med in prof_rows:
        print(f"    {m_name:>6} [{lo:+.2f},{hi:+.2f}] (n={n_tot:2d}): med M_eff={m_eff:4.1f}, "
              f"k0*Rg={rg_m:4.2f}, d4_min={d4_m:4.2f} (bg nn={med_nn:.2f}) | "
              f"log10(I) shells: " + " ".join(f"{v:5.2f}" for v in sh_med))
        assert sh_med[0] - sh_med[-1] > 3.0

    print("\n  [2C] 3D Stealthy Hyperuniform (chi=0.42) Finite-Size Scaling (N = 140 -> 220 -> 320):")
    shu_wins = [f"[{b:.2f},{b+0.75:.2f}]" for b in np.arange(-9.0, -4.5, 0.75)] + ["[-3,-2]", "[-2,-1]", "[-1,0]"]
    for label, _, _, _, _ in cfg_shu:
        active = []
        for wn in shu_wins:
            s = summarize_window(label, wn, "all", Ns_shu)
            if s is not None:
                active.append((wn, s))
        mg_w, mg = min(active, key=lambda r: r[1]["gt"][-1])
        md_w, md = min(active, key=lambda r: r[1]["D2"])
        print(f"  {label:>16}: min g(320)={mg['gt'][-1]:.3f} at {mg_w} (g140={mg['gt'][0]:.3f}, b_t={mg['bt']:+.2f}, b_h={mg['bh']:+.2f}, "
              f"IPR={mg['ip'][-1]:.4f}, D2={mg['D2']:.2f}, Rg/R={mg['rg'][-1]:.2f}) | global min D2={md['D2']:.2f} ({md_w})")
        assert md["D2"] > 1.8 and mg["ip"][-1] < 0.02 and mg["rg"][-1] > 0.65

    # --------------------------------------------------------------------------
    # PART 3: PRINT & ASSERT
    # --------------------------------------------------------------------------
    print("\n" + "="*108)
    print("PART 3: REALIZABLE DIELECTRIC SPHERES — 6N x 6N CEMD SCALING (N=100..320) & WIDE-SLAB AUDIT")
    print("="*108)
    print("  [3A] Single-Sphere Mie Dipole Resonances & Kerker Asymmetry <cos theta> = Re(a1 b1*)/(|a1|^2+|b1|^2):")
    for name, xmd, xed, gf1, xf1, gb2, xb2 in p3a_rows:
        print(f"  {name:>13}: x_MD={xmd:.4f}, x_ED={xed:.4f} | 1st Kerker g={gf1:+.3f} (x={xf1:.3f}) | 2nd Kerker g={gb2:+.3f} (x={xb2:.3f})")

    print(f"\n  [3B] 6N x 6N CEMD Spherical-Cluster Scaling (N=100->150->210->320, {len(tasks_e)+len(tasks_s)} solves):")
    agg_e, agg_s, meta_e = defaultdict(list), defaultdict(list), {}
    for _, tag, x, N, rho, dm, res in res_e:
        agg_e[(tag, x, N)].append(res)
        meta_e[(tag, x)] = (rho, dm)
    for _, tag, x, L, Ta, tc in res_s:
        agg_s[(tag, x, L)].append((Ta, tc))

    print(f"  {'Config':>20} {'x':>6} {'DelM':>6} {'rho':>5} | {'W2>.5':>5} {'g(100)->g(320)':>16} {'bt':>6} {'bh':>6} {'IPR(320)':>8} {'D2':>5} {'fMag':>4} | {'Band-Ctr/ND bt, D2':>20}")
    e3_sum = {}
    for tag, _, _, x, _, _, _, _, _ in eig_suite:
        rho, dm = meta_e[(tag, x)]
        gt, gh, ip, fm = [], [], [], []
        for N in Ns_e:
            vs = [r["win_0.75"] for r in agg_e[(tag, x, N)] if r["win_0.75"] is not None and r["win_0.75"][2] is not None]
            a = np.array([v[2] for v in vs])
            gt.append(float(np.exp(np.mean(np.log(a[:, 0])))))
            gh.append(float(np.exp(np.mean(np.log(a[:, 1])))))
            ip.append(float(np.exp(np.mean(np.log(a[:, 2])))))
            fm.append(float(np.mean(a[:, 3])))
        d50_320 = 100.0 * np.mean([r["win_0.75"][1] for r in agg_e[(tag, x, 320)] if r["win_0.75"] is not None])
        bt, bh, d2 = fit_slope(Ns_e, gt), fit_slope(Ns_e, gh), -fit_slope(Ns_e, ip)
        e3_sum[tag] = (gt[-1], bt, bh, ip[-1], d2, fm[-1], d50_320)

        extra = ""
        if tag in ("Cer_10_f03_trans", "Cer_6.0_f15_trans"):
            gt_b, ip_b = [], []
            for N in Ns_e:
                vs = [r["bc_ReLG"][2] for r in agg_e[(tag, x, N)] if r["bc_ReLG"] is not None and r["bc_ReLG"][2] is not None]
                a = np.array(vs)
                gt_b.append(float(np.exp(np.mean(np.log(a[:, 0])))))
                ip_b.append(float(np.exp(np.mean(np.log(a[:, 2])))))
            extra = f"BC: bt={fit_slope(Ns_e,gt_b):+.2f} D2={-fit_slope(Ns_e,ip_b):.2f}"
            if tag == "Cer_10_f03_trans":
                gt_n, ip_n = [], []
                for N in Ns_e:
                    vs = [r["win_0.75"][3] for r in agg_e[(tag, x, N)] if r["win_0.75"] is not None and r["win_0.75"][3] is not None]
                    a = np.array(vs)
                    gt_n.append(float(np.exp(np.mean(np.log(a[:, 0])))))
                    ip_n.append(float(np.exp(np.mean(np.log(a[:, 2])))))
                extra = f"ND:{fit_slope(Ns_e,gt_n):+.2f} BC:{fit_slope(Ns_e,gt_b):+.2f}/{ -fit_slope(Ns_e,ip_b):.2f}"
        elif tag == "Si_3.5_f40_MDtrans":
            gt_b, ip_b = [], []
            for N in Ns_e:
                vs = [r["bulk_m15"][2] for r in agg_e[(tag, x, N)] if r["bulk_m15"] is not None and r["bulk_m15"][2] is not None]
                a = np.array(vs)
                gt_b.append(float(np.exp(np.mean(np.log(a[:, 0])))))
                ip_b.append(float(np.exp(np.mean(np.log(a[:, 2])))))
            extra = f"[-1.5,-.5]:{fit_slope(Ns_e,gt_b):+.2f}/{ -fit_slope(Ns_e,ip_b):.2f}"
        print(f"  {tag:>20} {x:6.4f} {dm:+6.2f} {rho:5.3f} | {d50_320:4.1f}% {gt[0]:6.3f}->{gt[-1]:7.3f} {bt:+6.2f} {bh:+6.2f} {ip[-1]:8.4f} {d2:5.2f} {fm[-1]:4.2f} | {extra:>20}")

    for full_tag in ["TiO2_2.6_f45_full", "Si_3.5_f40_full", "Ge_4.0_f35_full", "HolSi_0.7_f40_full", "Cer_6.0_f15_full", "Cer_10_f03_full"]:
        assert e3_sum[full_tag][4] > 2.4 and e3_sum[full_tag][2] > 0.5, f"{full_tag} should be delocalized at eta_L=1"
    assert e3_sum["HolSi_0.7_f40_full"][0] > e3_sum["Si_3.5_f40_full"][0]
    assert e3_sum["Cer_6.0_f15_trans"][1] > 0.0 and e3_sum["Cer_6.0_f15_trans"][4] > 2.3
    assert e3_sum["Cer_6.0_f15_res_e0"][1] > 1.0 and e3_sum["Cer_6.0_f15_res_e0"][4] > 2.7
    assert e3_sum["Cer_10_f03_res_e0"][1] > 0.8 and e3_sum["Cer_10_f03_res_e0"][4] > 2.7
    assert e3_sum["Cer_10_f03_trans"][6] > 30.0 and e3_sum["Cer_10_f03_trans"][2] < 0.0

    print("\n  [3C] Wide-Aspect-Ratio (R_cyl = 14, R/L >= 2.0, n_real = 6) 6N x 6N CEMD Slab Conductance (Total & Diffusive):")
    print(f"  {'Config':>18} {'x':>6} | {'g_tot(4.0 -> 5.5 -> 7.0)':>26} {'b_tot':>6} | {'g_diff(4.0 -> 5.5 -> 7.0)':>26} {'b_diff':>7} {'coh%(7)':>7}")
    s3_sum = {}
    for tag, _, x, _, _ in slab_suite:
        gt_d, gd_d, coh_d = {}, {}, {}
        for L in Ls_sl:
            arr = agg_s[(tag, x, L)]
            Tas = np.array([a[0] for a in arr])
            tcs = np.array([a[1] for a in arr])
            T_tot = float(np.mean(Tas))
            T_coh = float(abs(np.mean(tcs))**2)
            T_diff = max(1e-9, T_tot - T_coh)
            gt_d[L] = 0.4 * (L**2) * T_tot
            gd_d[L] = 0.4 * (L**2) * T_diff
            coh_d[L] = 100.0 * T_coh / max(T_tot, 1e-12)
        bt_s = float(np.log(gt_d[7.0] / gt_d[4.0]) / np.log(7.0 / 4.0))
        bd_s = float(np.log(gd_d[7.0] / gd_d[4.0]) / np.log(7.0 / 4.0))
        s3_sum[(tag, x)] = (gt_d[7.0], bt_s, gd_d[7.0], bd_s)
        print(f"  {tag:>18} {x:6.3f} | {gt_d[4.0]:6.3f} -> {gt_d[5.5]:6.3f} -> {gt_d[7.0]:6.3f} {bt_s:+6.2f} | "
              f"{gd_d[4.0]:6.3f} -> {gd_d[5.5]:6.3f} -> {gd_d[7.0]:6.3f} {bd_s:+7.2f} {coh_d[7.0]:6.1f}%")
    assert s3_sum[("Si3.5_f40_full", 0.940)][3] > 1.0 and s3_sum[("Cer6.0_f10_full", 0.525)][3] > 1.0
    assert s3_sum[("Cer6.0_f10_full", 0.525)][2] > 6.0 * s3_sum[("Cer6.0_f10_trans", 0.525)][2]
    assert s3_sum[("Cer6.0_f10_trans", 0.525)][3] > 0.0 and s3_sum[("Cer6.0_f15_trans", 0.525)][3] > 0.0

    # --------------------------------------------------------------------------
    # PART 4: PRINT & ASSERT
    # --------------------------------------------------------------------------
    print("\n" + "="*108)
    print("PART 4: FOUR-WAY EXPERIMENTAL SLAB DISCRIMINANTS (FLUORESCENCE MIMICRY, SCT, FRESNEL TIR AUDIT)")
    print("="*108)
    print(f"  [4A] Fluorescence-Mimicry Theorem (Sperling 2016 R700: L_a={L_a:.2f} um, L_eff={L_eff:.2f} um):")
    assert abs(r2_thin / ((14.0/15.0)*100.0) - 1.0) < 1e-3
    print(f"       Thin-slab quadratic check (Le=10 um, z1->0): <rho^2>={r2_thin:.4f} vs (14/15)Le^2={(14/15)*100:.4f}")
    for name_m, wp_3000, slope, L_exp, ratio_pr in p4a_rows:
        print(f"       {name_m:>28} at Le=3000 um: w_PR^2={wp_3000:9.1f}, d(w_PR^2)/(2dLe)={slope:7.3f} (asymptotic limit={L_exp:.2f}, PR/r2={ratio_pr:.4f})")
        assert abs(slope - L_exp) / L_exp < 0.01

    print("\n  [4B] Time-Resolved Overshoot Decay Law (w_max^2/w_inf^2 - 1) * (Le/L_eff) & Absorption-Consistency R_fl:")
    prod_vals = []
    for Le in [400.0, 800.0, 1200.0, 2000.0, 3000.0]:
        _, ov, rel_inf, gam_late, R_fl = res_p4b[Le]
        prod = (ov - 1.0) * (Le / L_eff)
        if Le >= 800.0:
            prod_vals.append(prod)
        print(f"       Le={Le:6.1f} um ({Le/L_eff:4.1f} Leff): w_max^2/w_inf^2={ov:.4f}, (ov-1)*Le/Leff={prod:.2f} | "
              f"|w(60)-w_inf|/w_inf={rel_inf:.1e} | G_late={gam_late:.4f} < ga={ga_e:.4f} | R_fl={R_fl:.4f}")
        assert rel_inf < 1e-10 and gam_late < ga_e and abs(R_fl - 1.0) < 0.06
    assert max(prod_vals) / min(prod_vals) < 1.08

    print("\n  [4C] Bulk-D(s) 3D Slab SCT (Goicoechea 2606.04897 Eqs. S1-S10, kl=0.85, gamma_a=0.01):")
    for L_s in [20.0, 40.0, 60.0]:
        _, xi_ex, wp_last, mono, abs_err, gam_l = res_p4c[L_s]
        eqS10 = 2.0*(L_s - 1.0)*xi_ex - 0.5*xi_ex**2
        print(f"       L={L_s:4.1f} (xi={xi_ex:.4f}): w_PR^2(4000)={wp_last:8.2f} (Eq.S10={eqS10:8.2f}), mono={mono}, "
              f"abs_inv={abs_err:.1e}, G_late={gam_l:.6f} > ga={ga_sct:.6f}")
        assert mono and abs_err < 1e-14 and gam_l > ga_sct

    print("\n  [4D] Quantitative Fresnel TIR & Periodic-Box Channel Audit (Grynko & Forstner 2605.25098):")
    for nm, tc, ftir, C1, Reff, z0l in p4d_fresnel:
        print(f"       {nm:>30}: theta_c={tc:5.2f} deg, TIR_solid={100*ftir:5.2f}%, R_int={C1:.4f}, R_eff={Reff:.4f}, z0/l*={z0l:.3f}")
    for kr in [0.62, 0.70, 0.78]:
        Lx0 = (kr * 18.0) / (2.0 * np.pi)
        Lxe = 1.87 * Lx0
        n_vac = sum(1 for mx in range(-10, 11) for my in range(-10, 11) if mx*mx + my*my < Lx0*Lx0)
        n_int = sum(1 for mx in range(-10, 11) for my in range(-10, 11) if mx*mx + my*my < Lxe*Lxe)
        print(f"       2605.25098 (kr={kr:.2f}): L_x/lam0={Lx0:.3f}, open vac modes={2*n_vac:2d}, internal modes={2*n_int:3d} -> {100*(n_int-n_vac)/n_int:.1f}% TIR-trapped")
        assert 2*n_vac <= 26 and (n_int - n_vac)/n_int > 0.70

    print(f"\nALL PC-000336 REVISED VERIFICATION CHECKS PASSED! Total runtime: {time.time() - t_start:.1f}s")
