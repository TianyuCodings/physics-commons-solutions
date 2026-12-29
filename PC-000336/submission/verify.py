#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-000336:
  Three-dimensional Anderson localization of light in dielectric disorder.

Dependencies: Python 3 standard library + numpy + scipy ONLY (no numba, no network,
no external file reads). Deterministic fixed seeds. Target runtime: ~60-120 s.

Verifies and reproduces every quantitative result reported in SOLUTION.md:
  Part 1: Exact unitary Helmholtz decomposition, CEMD optical theorem, and
          multi-sphere VSWF T-matrix (l_max = 1, 2, 3) quadrupole/octupole audit.
  Part 2: Critical longitudinal coupling eta_L^c phase diagram & the Short-Range
          Correlation Dilemma (Poisson vs dense hard-sphere vs 3D stealthy hyperuniform).
  Part 3: Realizable dielectric spheres (TiO2, Si, Ge, Hollow Si, Ceramics n=6,10)
          via exact 6N x 6N CEMD 3D cluster eigenmode scaling, 4-level Si ablation,
          and wide-aspect-ratio (R_cyl / L >= 2) slab conductance scaling.
  Part 4: Exact Four-Way Experimental Slab Discriminants (Fluorescence-Mimicry Theorem
          for equal-wavelength & Stokes-shifted emission, inverse-thickness overshoot
          decay law, exact 3D slab SCT with absorption invariance, and Fresnel TIR /
          periodic-box waveguide channel audit of Grynko & Forstner arXiv:2605.25098).
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import time
import numpy as np
from scipy.special import spherical_jn, spherical_yn, sph_harm_y
from scipy.optimize import minimize
from scipy.integrate import quad
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict

# ==============================================================================
# PART 1: EXACT MIE THEORY, CEMD SOLVER, AND MULTI-SPHERE VSWF T-MATRIX (l<=3)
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
    """Exact 3N x 3N vector Maxwell Green's matrix with unitary Helmholtz ablation eta_L."""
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
        # Subtract (1 - eta_L) * G_L, where G_L = -(3/2)(I - 3 rr) / x^3 is strictly real!
        c_I = c_I + (1.0 - eta_L) * 1.5 * inv_x3
        c_rr = c_rr - (1.0 - eta_L) * 4.5 * inv_x3
    np.fill_diagonal(c_I, 0.0)
    np.fill_diagonal(c_rr, 0.0)

    rr = rhat[:, :, :, None] * rhat[:, :, None, :]
    eye3 = np.eye(3)[None, None, :, :]
    G = (c_I[:, :, None, None] * eye3 + c_rr[:, :, None, None] * rr).transpose(0, 2, 1, 3).reshape(3 * N, 3 * N)
    G[np.diag_indices(3 * N)] = 1j
    return G

def build_cemd_M(pos, a1, b1, eta_L=1.0, use_E=True, use_M=True):
    """Exact CEMD inverse-resolvent operator M(x) (3N x 3N or 6N x 6N)."""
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
    M[:3 * N, 3 * N:] =  C_off
    M[3 * N:, :3 * N] = -C_off
    idx = np.arange(3 * N)
    M[idx, idx] = inv_aE
    M[3 * N + idx, 3 * N + idx] = inv_aM
    return M, 2

def solve_cemd_slab(pos, a1, b1, eta_L=1.0, use_E=True, use_M=True):
    N = pos.shape[0]
    M, n_ch = build_cemd_M(pos, a1, b1, eta_L=eta_L, use_E=use_E, use_M=use_M)
    phase = np.exp(1j * pos[:, 2])
    E0 = np.zeros((N, 3), dtype=np.complex128); E0[:, 0] = phase
    H0 = np.zeros((N, 3), dtype=np.complex128); H0[:, 1] = phase
    if n_ch == 1:
        if use_E:
            p_t = np.linalg.solve(M, E0.ravel()).reshape(N, 3)
            return p_t, np.zeros_like(p_t)
        else:
            m_t = np.linalg.solve(M, H0.ravel()).reshape(N, 3)
            return np.zeros_like(m_t), m_t
    sol = np.linalg.solve(M, np.concatenate([E0.ravel(), H0.ravel()]))
    return sol[:3 * N].reshape(N, 3), sol[3 * N:].reshape(N, 3)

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

# --- Exact Multi-Sphere VSWF T-Matrix (l_max = 1, 2, 3) ---
def vsh_X(l, m, theta, phi):
    norm = 1.0 / np.sqrt(l * (l + 1.0))
    Y0 = sph_harm_y(l, m, theta, phi)
    Yp = sph_harm_y(l, m + 1, theta, phi) if m + 1 <= l else np.zeros_like(Y0)
    Ym = sph_harm_y(l, m - 1, theta, phi) if m - 1 >= -l else np.zeros_like(Y0)
    cp = np.sqrt((l - m) * (l + m + 1.0)) if m + 1 <= l else 0.0
    cm = np.sqrt((l + m) * (l - m + 1.0)) if m - 1 >= -l else 0.0
    Lp, Lm = cp * Yp, cm * Ym
    return norm * np.stack([0.5 * (Lp + Lm), -0.5j * (Lp - Lm), m * Y0], axis=-1)

def vswf_MN(l, m, pts, kind=1):
    pts = np.asarray(pts, dtype=np.float64)
    r = np.linalg.norm(pts, axis=-1)
    rhat = pts / np.maximum(r[..., None], 1e-30)
    theta = np.arccos(np.clip(rhat[..., 2], -1.0, 1.0))
    phi = np.arctan2(rhat[..., 1], rhat[..., 0])
    if kind == 1:
        zl = spherical_jn(l, r)
        zl_p = spherical_jn(l, r, derivative=True)
    else:
        zl = spherical_jn(l, r) + 1j * spherical_yn(l, r)
        zl_p = spherical_jn(l, r, derivative=True) + 1j * spherical_yn(l, r, derivative=True)
    X = vsh_X(l, m, theta, phi)
    Y = sph_harm_y(l, m, theta, phi)
    M = zl[..., None] * X
    psi_p_r = zl_p + zl / np.maximum(r, 1e-30)
    N = (1j * np.sqrt(l * (l + 1.0)) * (zl / np.maximum(r, 1e-30)) * Y)[..., None] * rhat + psi_p_r[..., None] * np.cross(rhat, X)
    return M, N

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

    # Exact plane-wave coefficients via unit-sphere Gauss-Legendre projection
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

# ==============================================================================
# PART 2 & 3 HELPERS: GEOMETRY SAMPLERS (POISSON, HARD-SPHERE MC, 3D SHU)
# ==============================================================================
def sample_sphere_poisson(N, R, rng):
    u = rng.uniform(0.0, 1.0, size=N)
    cos_t = rng.uniform(-1.0, 1.0, size=N)
    phi = rng.uniform(0.0, 2.0 * np.pi, size=N)
    sin_t = np.sqrt(np.maximum(0.0, 1.0 - cos_t**2))
    rad = R * np.cbrt(u)
    return np.column_stack([rad * sin_t * np.cos(phi), rad * sin_t * np.sin(phi), rad * cos_t])

def sample_sphere_hard_mc(N, R, r_min, rng, n_sweeps=30):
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
    coords = [base + b for ix in range(-ng, ng + 1) for iy in range(-ng, ng + 1) for iz in range(-ng, ng + 1)
              for base in (np.array([ix*a_fcc, iy*a_fcc, iz*a_fcc]) + shift,) for b in basis
              if np.dot(base + b, base + b) <= R2]
    coords = np.array(coords)
    pts = coords[rng.choice(len(coords), size=N, replace=False)].copy()
    step = 0.25 * r_min
    r2_min = r_min * r_min
    for _ in range(n_sweeps):
        for i in rng.permutation(N):
            tr = pts[i] + rng.uniform(-step, step, size=3)
            if np.dot(tr, tr) > R2:
                continue
            d2 = np.sum((pts - tr)**2, axis=1); d2[i] = r2_min + 1.0
            if np.all(d2 >= r2_min):
                pts[i] = tr
    return pts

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
    coords = []
    for ix in range(-nx, nx + 1):
        for iy in range(-nx, nx + 1):
            for iz in range(-1, nz + 1):
                base = np.array([ix * a_fcc, iy * a_fcc, iz * a_fcc]) + shift
                for b in basis:
                    p = base + b
                    if p[0]**2 + p[1]**2 <= R2 and 0.0 <= p[2] <= L:
                        coords.append(p)
    coords = np.array(coords)
    N_use = min(N, len(coords))
    pts = coords[rng.choice(len(coords), size=N_use, replace=False)].copy()
    step = 0.25 * r_min
    r2_min = r_min * r_min
    for _ in range(n_sweeps):
        for i in rng.permutation(N_use):
            tr = pts[i] + rng.uniform(-step, step, size=3)
            if tr[0]**2 + tr[1]**2 > R2 or tr[2] < 0.0 or tr[2] > L:
                continue
            d2 = np.sum((pts - tr)**2, axis=1); d2[i] = r2_min + 1.0
            if np.all(d2 >= r2_min):
                pts[i] = tr
    return pts

def generate_3d_shu_cube(N, chi, rng, maxiter=250):
    M_k = max(1, int(round(chi * 3 * N)))
    n_rad = int(np.ceil((1.5 * M_k / np.pi) ** (1.0 / 3.0))) + 2
    vecs = [(nx*nx + ny*ny + nz*nz, nx, ny, nz)
            for nx in range(-n_rad, n_rad + 1)
            for ny in range(-n_rad, n_rad + 1)
            for nz in range(-n_rad, n_rad + 1)
            if nx > 0 or (nx == 0 and ny > 0) or (nx == 0 and ny == 0 and nz > 0)]
    vecs.sort()
    K = 2.0 * np.pi * np.array([[v[1], v[2], v[3]] for v in vecs[:M_k]], dtype=np.float64)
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

def analyze_G_bins(G, bin_edges):
    N = G.shape[0] // 3
    w, V = np.linalg.eig(G)
    order = np.argsort(w.real)
    w, V = w[order], V[:, order]
    I_site = np.sum(np.abs(V.reshape(N, 3, 3 * N))**2, axis=1)
    iprs = np.sum(I_site**2, axis=0) / (np.sum(I_site, axis=0)**2 + 1e-30)
    re_w = w.real
    im_w = np.maximum(w.imag, 1e-15)
    ds = np.diff(re_w)
    r_re = np.full(len(w), np.nan)
    if len(ds) >= 2:
        r_re[1:-1] = np.minimum(ds[:-1], ds[1:]) / (np.maximum(ds[:-1], ds[1:]) + 1e-30)
    M = len(w)
    r_c = np.full(M, np.nan)
    for i in range(M):
        lo, hi = max(0, i - 35), min(M, i + 36)
        d = np.abs(w[lo:hi] - w[i]); d[i - lo] = np.inf
        if len(d) >= 3:
            p = np.partition(d, 2)
            r_c[i] = p[0] / (p[1] + 1e-30)
    out = []
    for b in range(len(bin_edges) - 1):
        idx = np.where((re_w >= bin_edges[b]) & (re_w < bin_edges[b + 1]))[0]
        if len(idx) < 4:
            out.append(None); continue
        gam = im_w[idx]
        mds = (re_w[idx[-1]] - re_w[idx[0]]) / max(len(idx) - 1, 1)
        g_typ = np.exp(np.mean(np.log(gam))) / (mds + 1e-30)
        g_harm = 1.0 / (np.mean(1.0 / gam) * (mds + 1e-30))
        ipr_typ = np.exp(np.mean(np.log(iprs[idx])))
        rv = r_re[idx]; rv = rv[~np.isnan(rv)]
        cv = r_c[idx]; cv = cv[~np.isnan(cv)]
        out.append((len(idx), g_typ, g_harm, ipr_typ, float(np.mean(rv)) if len(rv) else np.nan, float(np.mean(cv)) if len(cv) else np.nan))
    return out

# --- Top-level parallel workers ---
def worker_part2(args):
    label, geom, rho, eta_L, N, bins, seed = args
    rng = np.random.default_rng(seed)
    R = (3.0 * N / (4.0 * np.pi * rho)) ** (1.0 / 3.0)
    a0 = rho ** (-1.0 / 3.0)
    if geom == "poisson":
        pos = sample_sphere_poisson(N, R, rng)
    elif geom == "hard85":
        pos = sample_sphere_hard_mc(N, R, 0.85 * a0, rng)
    elif geom == "shu42":
        L_box = 2.0 * R * 1.015
        M_cube = int(round(rho * L_box**3))
        pts_u, _, _ = generate_3d_shu_cube(M_cube, 0.42, rng)
        pts = (pts_u - 0.5) * L_box
        pos = pts[np.argsort(np.sum(pts**2, axis=1))[:N]]
    else:
        raise ValueError(geom)
    return (label, N, analyze_G_bins(build_vector_G(pos, eta_L=eta_L), bins))

def worker_part3_eig(args):
    tag, kind, params, x, f_vol, N, pack, eta_L, use_E, use_M, seed = args
    rng = np.random.default_rng(seed)
    rho = f_vol / ((4.0 / 3.0) * np.pi * (x ** 3))
    R = (3.0 * N / (4.0 * np.pi * rho)) ** (1.0 / 3.0)
    pos = sample_sphere_poisson(N, R, rng) if pack == "poisson" else sample_sphere_hard_mc(N, R, 2.0 * x, rng)
    a1, b1 = mie_ab(1, x, params["n"]) if kind == "homo" else mie_ab_coated(1, x, params["ba"]*x, params["nc"], params["ns"])
    M, n_ch = build_cemd_M(pos, a1, b1, eta_L=eta_L, use_E=use_E, use_M=use_M)
    w, V = np.linalg.eig(M)
    order = np.argsort(w.real); w, V = w[order], V[:, order]
    if n_ch == 2:
        Ve = V[:3*N].reshape(N, 3, 6*N); Vm = V[3*N:].reshape(N, 3, 6*N)
        I_site = np.sum(np.abs(Ve)**2, axis=1) + np.sum(np.abs(Vm)**2, axis=1)
        f_mag_arr = np.sum(np.abs(Vm)**2, axis=(0, 1)) / (np.sum(I_site, axis=0) + 1e-30)
    else:
        I_site = np.sum(np.abs(V.reshape(N, 3, 3*N))**2, axis=1)
        f_mag_arr = np.ones(3*N) if use_M else np.zeros(3*N)
    iprs = np.sum(I_site**2, axis=0) / (np.sum(I_site, axis=0)**2 + 1e-30)
    re_w = w.real; gam = np.maximum(-w.imag, 1e-15)
    idx = np.where(np.abs(re_w) <= 0.75)[0]
    if len(idx) < 8:
        idx = np.where(np.abs(re_w) <= 1.25)[0]
    if len(idx) < 5:
        return ("eig", tag, x, N, None)
    re_b = re_w[idx]
    mds = (re_b[-1] - re_b[0]) / max(len(idx) - 1, 1)
    g_typ = np.exp(np.mean(np.log(gam[idx]))) / (mds + 1e-30)
    g_harm = 1.0 / (np.mean(1.0 / gam[idx]) * (mds + 1e-30))
    ipr_typ = np.exp(np.mean(np.log(iprs[idx])))
    return ("eig", tag, x, N, (g_typ, g_harm, ipr_typ, float(np.mean(f_mag_arr[idx])), rho))

def worker_part3_slab(args):
    tag, n_idx, x, f_vol, L, R_cyl, eta_L, seed = args
    rng = np.random.default_rng(seed)
    rho = f_vol / ((4.0 / 3.0) * np.pi * (x ** 3))
    N_est = int(round(rho * np.pi * R_cyl**2 * L))
    pos = sample_cylinder_hard_mc(N_est, R_cyl, L, 2.0 * x, rng)
    a1, b1 = mie_ab(1, x, n_idx)
    T_a, _ = measure_slab_transmission(pos, R_cyl, L, a1, b1, eta_L=eta_L, n_det=37)
    return ("slab", tag, x, L, T_a)

# ==============================================================================
# PART 4 HELPERS: FLUORESCENCE-MIMICRY THEOREM, EXACT 3D SLAB SCT, FRESNEL TIR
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

# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================
if __name__ == "__main__":
    t_start = time.time()
    n_workers = min(24, max(1, os.cpu_count() or 4))
    print(f"PC-000336 Verification Suite (workers={n_workers})")

    # --------------------------------------------------------------------------
    # PART 1: EXACT UNITARY HELMHOLTZ, CEMD OPTICAL THEOREM & VSWF l<=3 AUDIT
    # --------------------------------------------------------------------------
    print("\n" + "="*106)
    print("PART 1: UNITARY HELMHOLTZ IDENTITY, CEMD OPTICAL THEOREM, AND VSWF (l_max=1,2,3) MULTIPOLE AUDIT")
    print("="*106)
    rng1 = np.random.default_rng(101)
    pos15 = sample_sphere_poisson(15, 3.0, rng1)
    G_full = build_vector_G(pos15, eta_L=1.0)
    G_trans = build_vector_G(pos15, eta_L=0.0)
    im_diff = np.max(np.abs(G_full.imag - G_trans.imag))
    min_eig_im = np.min(np.linalg.eigvalsh(G_full.imag))
    print(f"  [1A] Unitary Helmholtz check: max|Im(G_full) - Im(G_T)| = {im_diff:.2e}, min eig(Im G) = {min_eig_im:+.3e}")
    assert im_diff < 1e-14 and min_eig_im > 0.0

    # Exact VSWF l_max=1,2,3 self-tests & match with 6N x 6N CEMD
    G_tab = build_gaunt_table(l_max=3)
    pos4 = np.array([[0.0, 0.0, 0.0], [1.9, 0.2, 0.3], [0.4, 2.0, -0.5], [-0.3, 0.6, 2.1]])
    a1_t, b1_t = mie_ab(1, 0.90, 3.5)
    p_t, m_t = solve_cemd_slab(pos4, a1_t, b1_t, eta_L=1.0)
    E0_j = np.zeros((4, 3), dtype=np.complex128); E0_j[:, 0] = np.exp(1j * pos4[:, 2])
    H0_j = np.zeros((4, 3), dtype=np.complex128); H0_j[:, 1] = np.exp(1j * pos4[:, 2])
    sig_cemd = float(6.0 * np.pi * np.imag(np.sum(np.conj(E0_j)*p_t + np.conj(H0_j)*m_t)))
    for lmax in [1, 2, 3]:
        se, ss, _, _, _ = solve_multisphere_vswf(pos4, lmax, lambda l: mie_ab(l, 0.90, 3.5), G_tab)
        ot_err = abs(se - ss) / se
        print(f"  [1B] 4-sphere VSWF l_max={lmax}: sigma_ext={se:.10f}, sigma_sca={ss:.10f}, OT rel_err={ot_err:.2e}")
        assert ot_err < 1e-12
        if lmax == 1:
            cemd_err = abs(se - sig_cemd) / sig_cemd
            print(f"       Exact match l_max=1 VSWF vs 6N x 6N CEMD: rel_err={cemd_err:.2e}")
            assert cemd_err < 1e-12

    # 8-sphere dense cluster & physical-density quadrupole/octupole truncation audit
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
    print("\n  [1C] Exact 8-Sphere VSWF Quadrupole/Octupole Truncation Audit (l_max=1 vs 2 vs 3):")
    print(f"  {'Material / Spacing':>28} {'x':>6} | {'|a1|':>5} {'|b1|':>5} {'|a2|':>6} {'|b2|':>6} | {'err12':>7} {'f_L2':>7} {'err23':>7} {'W2/Wtot':>8}")
    audit_cases = [
        ("TiO2 (2.6, d~2.1a, 1st MD)", lambda l, x: mie_ab(l, x, 2.6), 1.135, 1.00),
        ("TiO2 (2.6, d~2.1a, 1st ED)", lambda l, x: mie_ab(l, x, 2.6), 1.500, 1.00),
        ("Si   (3.5, d~2.1a, 1st MD)", lambda l, x: mie_ab(l, x, 3.5), 0.861, 1.00),
        ("Si   (3.5, d~2.1a, 1st ED)", lambda l, x: mie_ab(l, x, 3.5), 1.148, 1.00),
        ("Ge   (4.0, d~2.1a, 1st MD)", lambda l, x: mie_ab(l, x, 4.0), 0.757, 1.00),
        ("Cer  (6.0, d~2.1a, touch )", lambda l, x: mie_ab(l, x, 6.0), 0.512, 1.00),
        ("Cer  (6.0, d~3.0a, f~15% )", lambda l, x: mie_ab(l, x, 6.0), 0.512, 1.43),
        ("Cer (10.0, d~2.1a, touch )", lambda l, x: mie_ab(l, x, 10.0), 0.311, 1.00),
        ("Cer (10.0, d~5.0a, f~3%  )", lambda l, x: mie_ab(l, x, 10.0), 0.311, 2.38),
        ("HolSi(0.7, d~2.1a, 1st MD)", lambda l, x: mie_ab_coated(l, x, 0.7*x, 1.0, 3.5), 0.997, 1.00),
    ]
    audit_res = {}
    for label, mbuilder, x, sc in audit_cases:
        mfn = lambda l, mb=mbuilder, xx=x: mb(l, xx)
        a1, b1 = mfn(1); a2, b2 = mfn(2)
        pos8 = base8 * (x * sc)
        se1, _, f1, Wq, _ = solve_multisphere_vswf(pos8, 1, mfn, G_tab)
        se2, _, f2, _, le2 = solve_multisphere_vswf(pos8, 2, mfn, G_tab)
        se3, _, _, _, _ = solve_multisphere_vswf(pos8, 3, mfn, G_tab)
        err12 = abs(se1 - se2) / se2
        err23 = abs(se2 - se3) / se3
        f_L2 = np.sqrt(np.sum(Wq*np.sum(np.abs(f1 - f2)**2, axis=-1)) / np.sum(Wq*np.sum(np.abs(f2)**2, axis=-1)))
        w2f = le2[2] / (le2[1] + le2[2])
        audit_res[label] = (err12, f_L2, err23, w2f)
        print(f"  {label:>28} {x:6.3f} | {abs(a1):5.3f} {abs(b1):5.3f} {abs(a2):6.4f} {abs(b2):6.4f} | "
              f"{100*err12:6.2f}% {100*f_L2:6.2f}% {100*err23:6.3f}% {100*w2f:7.3f}%")
    # Assert key multipole audit claims:
    assert audit_res["Si   (3.5, d~2.1a, 1st MD)"][0] < 0.05 and audit_res["Si   (3.5, d~2.1a, 1st MD)"][3] < 0.005
    assert audit_res["TiO2 (2.6, d~2.1a, 1st ED)"][3] > 0.08
    assert audit_res["Cer (10.0, d~2.1a, touch )"][0] > 0.30 and audit_res["Cer (10.0, d~5.0a, f~3%  )"][0] < 0.005

    # --------------------------------------------------------------------------
    # PART 2: CRITICAL LONGITUDINAL COUPLING eta_L^c & CORRELATION DILEMMA
    # --------------------------------------------------------------------------
    print("\n" + "="*106)
    print("PART 2: UNITARY HELMHOLTZ PHASE TRANSITION eta_L^c & SHORT-RANGE CORRELATION DILEMMA")
    print("="*106)
    # 2A: 3D SHU exact packing bound table
    print("  [2A] 3D Stealthy Hyperuniform (SHU) Hard-Sphere Packing Bound (N=300 ground states, Phi < 1e-11):")
    rng_shu = np.random.default_rng(3360)
    print(f"  {'chi':>6} | {'Phi':>10} | {'d_min/a0':>9} {'f_max':>8} | {'(rho/k0^3)_max Si(x=0.861)':>26} {'Ge(x=0.757)':>12} {'n_min for rho=0.5':>18}")
    for chi in [0.15, 0.25, 0.35, 0.42, 0.45]:
        _, phi_v, dmin = generate_3d_shu_cube(300, chi, rng_shu)
        fmax = (np.pi / 6.0) * (dmin ** 3)
        rho_si = (dmin / (2.0 * 0.861)) ** 3
        rho_ge = (dmin / (2.0 * 0.757)) ** 3
        # For 1st MD resonance x_m ~ pi / n -> n_min ~ pi / (dmin / (2 * 0.5^(1/3)))
        x_req = dmin / (2.0 * (0.5 ** (1.0 / 3.0)))
        n_min = np.pi / x_req
        print(f"  {chi:6.2f} | {phi_v:10.2e} | {dmin:9.4f} {100*fmax:7.2f}% | {rho_si:26.4f} {rho_ge:12.4f} {n_min:18.2f}")
        assert phi_v < 1e-9
        if chi == 0.45:
            assert fmax < 0.25 and rho_si < 0.10 and rho_ge < 0.15 and n_min > 5.5

    # 2B: Parallel 3N x 3N eigenmode scaling (Poisson eta_L sweep, Hard85, 3D SHU)
    bins_p2 = np.array([-5.0, -4.0, -3.0, -2.0, -1.0, 0.0, 1.0])
    bins_shu = np.array([-9.0, -8.25, -7.5, -6.75, -6.0, -5.25, -4.5, -3.0, -2.0, -1.0, 0.0, 1.0])
    Ns_p2 = [180, 320, 480]
    nr_p2 = {180: 10, 320: 7, 480: 6}
    Ns_shu = [140, 220, 320]
    nr_shu = {140: 5, 220: 4, 320: 3}

    tasks_p2 = []
    seed = 50000
    cfg_p2 = [
        ("Pois_e0.00", "poisson", 0.25, 0.00),
        ("Pois_e0.03", "poisson", 0.25, 0.03),
        ("Pois_e0.06", "poisson", 0.25, 0.06),
        ("Pois_e0.12", "poisson", 0.25, 0.12),
        ("Pois_e0.25", "poisson", 0.25, 0.25),
        ("Pois_e0.50", "poisson", 0.25, 0.50),
        ("Pois_e1.00", "poisson", 0.25, 1.00),
        ("Hard_e0.00", "hard85",  0.25, 0.00),
        ("Hard_e1.00", "hard85",  0.25, 1.00),
    ]
    for label, geom, rho, eta_L in cfg_p2:
        for N in Ns_p2:
            for _ in range(nr_p2[N]):
                seed += 1
                tasks_p2.append((label, geom, rho, eta_L, N, bins_p2, seed))

    cfg_shu = [
        ("SHU42_r050_e1.0", "shu42", 0.50, 1.0),
        ("SHU42_r050_e0.0", "shu42", 0.50, 0.0),
        ("SHU42_r015_e1.0", "shu42", 0.15, 1.0),
    ]
    for label, geom, rho, eta_L in cfg_shu:
        for N in Ns_shu:
            for _ in range(nr_shu[N]):
                seed += 1
                tasks_p2.append((label, geom, rho, eta_L, N, bins_shu, seed))

    t2 = time.time()
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        res_p2 = list(ex.map(worker_part2, tasks_p2))
    print(f"\n  [2B] Exact 3N x 3N Eigenmode Scaling ({len(tasks_p2)} solves in {time.time()-t2:.1f}s):")
    agg2 = defaultdict(list)
    for label, N, r in res_p2:
        agg2[(label, N)].append(r)

    def fit_slope(Ns, vals):
        ll = np.array([np.log(N)/3.0 for N in Ns]); xc = ll - np.mean(ll)
        return float(np.sum(xc * np.log(vals)) / np.sum(xc*xc))

    print(f"  {'Config':>16} {'Bin ReL':>8} | {'g(N_min)':>8} {'g(N_max)':>8} | {'beta_t':>7} {'beta_h':>7} | {'IPR(max)':>8} {'D2':>6} | {'<r_Re>':>6} {'<r_C>':>6}")
    p2_summary = {}
    for label, _, _, _ in cfg_p2:
        # Report fixed band-center bin ReL = -2.5 (or -1.5 for Hard_e0.00 whose spectrum ends at -1.8)
        b_idx = 2 if label != "Hard_e0.00" else 3
        bc = 0.5 * (bins_p2[b_idx] + bins_p2[b_idx + 1])
        gm, ghm, im = [], [], []
        for N in Ns_p2:
            arr = np.array([x[b_idx] for x in agg2[(label, N)] if x[b_idx] is not None])
            gm.append(np.exp(np.mean(np.log(arr[:, 1]))))
            ghm.append(np.exp(np.mean(np.log(arr[:, 2]))))
            im.append(np.exp(np.mean(np.log(arr[:, 3]))))
        ab = np.array([x[b_idx] for x in agg2[(label, Ns_p2[-1])] if x[b_idx] is not None])
        bt, bh, d2 = fit_slope(Ns_p2, gm), fit_slope(Ns_p2, ghm), -fit_slope(Ns_p2, im)
        rre, rc = float(np.nanmean(ab[:, 4])), float(np.nanmean(ab[:, 5]))
        p2_summary[label] = (gm[-1], bt, bh, im[-1], d2, rre, rc)
        print(f"  {label:>16} {bc:8.2f} | {gm[0]:8.3f} {gm[-1]:8.3f} | {bt:+7.3f} {bh:+7.3f} | {im[-1]:8.4f} {d2:6.2f} | {rre:6.3f} {rc:6.3f}")

    # Assert Part 2B physics:
    assert p2_summary["Pois_e0.00"][4] < 0.35 and p2_summary["Pois_e0.00"][3] > 0.15 and p2_summary["Pois_e0.00"][0] < 0.5
    assert p2_summary["Pois_e0.25"][4] > 1.9 and p2_summary["Pois_e1.00"][4] > 2.3 and p2_summary["Pois_e1.00"][6] > 0.67
    assert p2_summary["Hard_e0.00"][4] > 2.5 and p2_summary["Hard_e1.00"][4] > 2.5

    # Report SHU min-g / min-D2 summary across all active bins
    print("\n  [2C] 3D Stealthy Hyperuniform (chi=0.42) Finite-Size Scaling (N = 140 -> 220 -> 320):")
    for label, _, _, _ in cfg_shu:
        active = []
        for b in range(len(bins_shu) - 1):
            bc = 0.5 * (bins_shu[b] + bins_shu[b + 1])
            ok = True; gm, ghm, im = [], [], []
            for N in Ns_shu:
                vs = [x[b] for x in agg2[(label, N)] if x[b] is not None]
                if len(vs) < 3:
                    ok = False; break
                arr = np.array(vs)
                gm.append(np.exp(np.mean(np.log(arr[:, 1]))))
                ghm.append(np.exp(np.mean(np.log(arr[:, 2]))))
                im.append(np.exp(np.mean(np.log(arr[:, 3]))))
            if ok:
                ab = np.array([x[b] for x in agg2[(label, Ns_shu[-1])] if x[b] is not None])
                active.append((bc, gm[0], gm[-1], fit_slope(Ns_shu, gm), fit_slope(Ns_shu, ghm), im[-1], -fit_slope(Ns_shu, im), float(np.nanmean(ab[:, 4]))))
        mg = min(active, key=lambda r: r[2])
        md = min(active, key=lambda r: r[6])
        print(f"  {label:>16}: min g(320)={mg[2]:.3f} at ReL={mg[0]:+.2f} (g140={mg[1]:.3f}, b_h={mg[4]:+.2f}, IPR={mg[5]:.4f}, D2={mg[6]:.2f}, <r_Re>={mg[7]:.3f}) | global min D2={md[6]:.2f}")
        assert md[6] > 1.8 and mg[5] < 0.02

    # --------------------------------------------------------------------------
    # PART 3: REALIZABLE DIELECTRIC SPHERES (EXACT 6N x 6N CEMD EIGEN + WIDE SLAB)
    # --------------------------------------------------------------------------
    print("\n" + "="*106)
    print("PART 3: REALIZABLE DIELECTRIC SPHERES — 6N x 6N CEMD EIGENMODE ABLATION & WIDE-SLAB CONDUCTANCE")
    print("="*106)
    # 3A: Exact Mie resonances & Kerker asymmetry <cos theta>
    print("  [3A] Exact Mie Dipole Resonances & Kerker Asymmetry <cos theta> = Re(a1 b1*)/(|a1|^2+|b1|^2):")
    for name, fn in [("TiO2 (n=2.6)", lambda x: mie_ab(1, x, 2.6)),
                     ("Si (n=3.5)",   lambda x: mie_ab(1, x, 3.5)),
                     ("Ge (n=4.0)",   lambda x: mie_ab(1, x, 4.0)),
                     ("Cer (n=6.0)",  lambda x: mie_ab(1, x, 6.0)),
                     ("Cer (n=10.0)", lambda x: mie_ab(1, x, 10.0)),
                     ("HolSi (0.70)", lambda x: mie_ab_coated(1, x, 0.70*x, 1.0, 3.5))]:
        xs = np.linspace(0.2, 2.2, 4000)
        vals = [fn(x) for x in xs]
        a1 = np.array([v[0] for v in vals]); b1 = np.array([v[1] for v in vals])
        a1p, b1p = np.abs(a1)**2, np.abs(b1)**2
        ib = np.where((b1p[1:-1] > b1p[:-2]) & (b1p[1:-1] > b1p[2:]) & (b1p[1:-1] > 0.3))[0][0] + 1
        ias = np.where((a1p[1:-1] > a1p[:-2]) & (a1p[1:-1] > a1p[2:]) & (a1p[1:-1] > 0.3))[0]
        ia = ias[0] + 1 if len(ias) else np.argmax(a1p)
        g_as = np.real(a1 * np.conj(b1)) / (a1p + b1p + 1e-30)
        win = (xs >= xs[ib]*0.7) & (xs <= xs[ia]*1.1)
        ik_f = np.argmax(np.where(win, g_as, -9.0))
        ik_b = np.argmin(np.where(win, g_as, +9.0))
        print(f"  {name:>13}: x_MD={xs[ib]:.4f}, x_ED={xs[ia]:.4f} | 1st Kerker g={g_as[ik_f]:+.3f} (x={xs[ik_f]:.3f}) | 2nd Kerker g={g_as[ik_b]:+.3f} (x={xs[ik_b]:.3f})")

    # 3B + 3C: Parallel 6N x 6N CEMD eigenmode scaling + Wide-aspect-ratio (R_cyl=16) slab scaling
    Ns_e = [100, 150, 210]
    nr_e = {100: 6, 150: 4, 210: 4}
    eig_suite = [
        ("TiO2_2.6_f45_full",  "homo",   {"n": 2.6}, 1.160, 0.45, "hard",    1.0, True,  True),
        ("Si_3.5_f40_pois",    "homo",   {"n": 3.5}, 0.950, 0.40, "poisson", 1.0, True,  True),
        ("Si_3.5_f40_full",    "homo",   {"n": 3.5}, 0.950, 0.40, "hard",    1.0, True,  True),
        ("Si_3.5_f40_MDonly",  "homo",   {"n": 3.5}, 0.950, 0.40, "hard",    1.0, False, True),
        ("Si_3.5_f40_MDtrans", "homo",   {"n": 3.5}, 0.950, 0.40, "hard",    0.0, False, True),
        ("Ge_4.0_f35_full",    "homo",   {"n": 4.0}, 0.790, 0.35, "hard",    1.0, True,  True),
        ("HolSi_0.7_f40_full", "coated", {"ba": 0.70, "nc": 1.0, "ns": 3.5}, 1.050, 0.40, "hard", 1.0, True, True),
        ("Cer_6.0_f15_full",   "homo",   {"n": 6.0}, 0.525, 0.15, "hard",    1.0, True,  True),
        ("Cer_6.0_f15_trans",  "homo",   {"n": 6.0}, 0.525, 0.15, "hard",    0.0, True,  True),
        ("Cer_10_f03_full",    "homo",   {"n":10.0}, 0.314, 0.03, "hard",    1.0, True,  True),
        ("Cer_10_f03_trans",   "homo",   {"n":10.0}, 0.314, 0.03, "hard",    0.0, True,  True),
    ]
    tasks_e = []
    seed = 75000
    for row in eig_suite:
        tag, kind, params, x, f_vol, pack, eta_L, uE, uM = row
        for N in Ns_e:
            for _ in range(nr_e[N]):
                seed += 1
                tasks_e.append((tag, kind, params, x, f_vol, N, pack, eta_L, uE, uM, seed))

    Ls_sl = [4.0, 5.5, 7.0]
    slab_suite = [
        ("Si3.5_f40_full",   3.5, 0.940, 0.40, 1.0),
        ("Si3.5_f40_full",   3.5, 1.020, 0.40, 1.0),
        ("Cer6.0_f10_full",  6.0, 0.525, 0.10, 1.0),
        ("Cer6.0_f10_trans", 6.0, 0.525, 0.10, 0.0),
    ]
    tasks_s = []
    for tag, n_i, x, fv, eL in slab_suite:
        for L in Ls_sl:
            for _ in range(10):
                seed += 1
                tasks_s.append((tag, n_i, x, fv, L, 14.0, eL, seed))

    t3 = time.time()
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        res_e = list(ex.map(worker_part3_eig, tasks_e))
        res_s = list(ex.map(worker_part3_slab, tasks_s))
    print(f"\n  [3B] Exact 6N x 6N CEMD Spherical-Cluster Eigenmode Scaling (N=100->150->210, {len(tasks_e)+len(tasks_s)} solves in {time.time()-t3:.1f}s):")
    agg_e, agg_s = defaultdict(list), defaultdict(list)
    for _, tag, x, N, val in res_e:
        if val is not None:
            agg_e[(tag, x, N)].append(val)
    for _, tag, x, L, Ta in res_s:
        agg_s[(tag, x, L)].append(Ta)

    print(f"  {'Config':>20} {'x':>6} {'rho':>6} | {'g(100)':>7} {'g(150)':>7} {'g(210)':>7} | {'beta_t':>7} {'beta_h':>7} | {'IPR(210)':>8} {'D2':>6} {'f_Mag':>5}")
    e3_sum = {}
    for tag, _, _, x, _, _, _, _, _ in eig_suite:
        gm, ghm, im = [], [], []
        for N in Ns_e:
            arr = np.array(agg_e[(tag, x, N)])
            gm.append(np.exp(np.mean(np.log(arr[:, 0]))))
            ghm.append(np.exp(np.mean(np.log(arr[:, 1]))))
            im.append(np.exp(np.mean(np.log(arr[:, 2]))))
        ab = np.array(agg_e[(tag, x, Ns_e[-1])])
        bt, bh, d2 = fit_slope(Ns_e, gm), fit_slope(Ns_e, ghm), -fit_slope(Ns_e, im)
        e3_sum[tag] = (gm[-1], bt, bh, im[-1], d2, float(np.mean(ab[:, 3])))
        print(f"  {tag:>20} {x:6.3f} {ab[0,4]:6.3f} | {gm[0]:7.3f} {gm[1]:7.3f} {gm[2]:7.3f} | {bt:+7.3f} {bh:+7.3f} | {im[-1]:8.4f} {d2:6.2f} {e3_sum[tag][5]:5.2f}")

    # Assert Part 3B physical findings:
    for full_tag in ["TiO2_2.6_f45_full", "Si_3.5_f40_full", "Ge_4.0_f35_full", "HolSi_0.7_f40_full", "Cer_6.0_f15_full", "Cer_10_f03_full"]:
        assert e3_sum[full_tag][4] > 2.3 and e3_sum[full_tag][2] > 0.5, f"{full_tag} should be delocalized at eta_L=1"
    # 4-level Si ablation hierarchy: Pois > Hard_full > Hard_MDonly > Hard_MDtrans
    assert e3_sum["Si_3.5_f40_pois"][0] > e3_sum["Si_3.5_f40_full"][0] > e3_sum["Si_3.5_f40_MDonly"][0] > e3_sum["Si_3.5_f40_MDtrans"][0]
    assert e3_sum["Si_3.5_f40_MDtrans"][1] < 0.0 and e3_sum["Si_3.5_f40_MDtrans"][4] < e3_sum["Si_3.5_f40_MDonly"][4]
    # Cer 10 dramatic eta_L=1 -> 0 magnetic longitudinal ablation:
    assert e3_sum["Cer_10_f03_full"][0] > 5.0 * e3_sum["Cer_10_f03_trans"][0] and e3_sum["Cer_10_f03_trans"][4] < 1.9

    print("\n  [3C] Wide-Aspect-Ratio (R_cyl = 14, R/L >= 2.0, n_real = 10) Exact 6N x 6N CEMD Slab Conductance:")
    print(f"  {'Config':>18} {'x':>6} | {'g(L=4.0) +- SE':>15} {'g(L=5.5) +- SE':>15} {'g(L=7.0) +- SE':>15} | {'beta(4->7)':>10}")
    s3_sum = {}
    for tag, _, x, _, _ in slab_suite:
        gs, ses = {}, {}
        for L in Ls_sl:
            gv = 0.4 * (L**2) * np.array(agg_s[(tag, x, L)])
            gs[L], ses[L] = float(np.mean(gv)), float(np.std(gv, ddof=1)/np.sqrt(len(gv)))
        b47 = float(np.log(gs[7.0]/gs[4.0]) / np.log(7.0/4.0))
        s3_sum[(tag, x)] = (gs[7.0], b47)
        print(f"  {tag:>18} {x:6.3f} | {gs[4.0]:6.3f} +- {ses[4.0]:5.3f} {gs[5.5]:6.3f} +- {ses[5.5]:5.3f} {gs[7.0]:6.3f} +- {ses[7.0]:5.3f} | {b47:+10.3f}")
    assert s3_sum[("Si3.5_f40_full", 0.940)][1] > 1.0 and s3_sum[("Si3.5_f40_full", 1.020)][1] > 1.0
    assert s3_sum[("Cer6.0_f10_full", 0.525)][0] > 7.0 * s3_sum[("Cer6.0_f10_trans", 0.525)][0]

    # --------------------------------------------------------------------------
    # PART 4: EXACT FOUR-WAY EXPERIMENTAL SLAB DISCRIMINANTS
    # --------------------------------------------------------------------------
    print("\n" + "="*106)
    print("PART 4: FOUR-WAY EXPERIMENTAL SLAB DISCRIMINANTS (FLUORESCENCE MIMICRY, SCT, FRESNEL TIR AUDIT)")
    print("="*106)
    De, tau_a, tau_f, r_fl, z1 = 11.9e3, 0.92, 3.85, 0.0044, 2.0
    ga_e, gf = 1.0/tau_a, 1.0/tau_f
    L_a, L_eff = np.sqrt(De/ga_e), np.sqrt(De/(ga_e - gf))
    k_e0 = 1.0 / L_eff
    print(f"  [4A] Fluorescence-Mimicry Theorem (Sperling 2016 R700: L_a={L_a:.2f} um, L_eff={L_eff:.2f} um):")
    # Thin-slab exact (14/15) Le^2 check
    r2_thin, _ = fl_widths_exact(10.0, 1e-4, De, k_e0, k_e0)
    assert abs(r2_thin / ((14.0/15.0)*100.0) - 1.0) < 1e-3
    print(f"       Thin-slab quadratic check (Le=10 um, z1->0): <rho^2>={r2_thin:.4f} vs (14/15)Le^2={(14/15)*100:.4f}")
    # Thick-slab linear-in-L equal-wavelength & Stokes-shifted (L_eff_f = 180 um) check
    for name_m, kf0_m, L_exp in [("Equal-wavelength", k_e0, L_eff), ("Stokes-shifted (Leff_f=180)", 1.0/180.0, 180.0)]:
        r2_3000, wp_3000 = fl_widths_exact(3000.0, z1, De, k_e0, kf0_m)
        _, wp_p = fl_widths_exact(3001.0, z1, De, k_e0, kf0_m)
        _, wp_m = fl_widths_exact(2999.0, z1, De, k_e0, kf0_m)
        slope = (wp_p - wp_m) / 4.0
        print(f"       {name_m:>28} at Le=3000 um: w_PR^2={wp_3000:9.1f}, d(w_PR^2)/(2dLe)={slope:7.3f} (exact limit={L_exp:.2f}, PR/r2={wp_3000/r2_3000:.4f})")
        assert abs(slope - L_exp) / L_exp < 0.01

    print("\n  [4B] Time-Resolved Overshoot Decay Law (w_max^2/w_inf^2 - 1) * (Le/L_eff) & Absorption-Consistency R_fl:")
    prod_vals = []
    for Le in [400.0, 800.0, 1200.0, 2000.0, 3000.0]:
        ts_fl = np.linspace(max(0.05, 0.015*Le*Le/De), 60.0, 200)
        T0, _, wpr2_t = eval_fl_exact_time(ts_fl, Le, z1, De, ga_e, r_fl, gf)
        _, wpr2_inf = fl_widths_exact(Le, z1, De, k_e0, k_e0)
        ov = float(np.max(wpr2_t) / wpr2_inf)
        rel_inf = abs(wpr2_t[-1] - wpr2_inf) / wpr2_inf
        gam_late = -(np.log(T0[-1]) - np.log(T0[-2])) / (ts_fl[-1] - ts_fl[-2])
        _, wp_p = fl_widths_exact(Le + 1.0, z1, De, k_e0, k_e0)
        _, wp_m = fl_widths_exact(Le - 1.0, z1, De, k_e0, k_e0)
        R_fl = ((wp_p - wp_m)/4.0) / np.sqrt(De / (ga_e - gam_late))
        prod = (ov - 1.0) * (Le / L_eff)
        if Le >= 800.0:
            prod_vals.append(prod)
        print(f"       Le={Le:6.1f} um ({Le/L_eff:4.1f} Leff): w_max^2/w_inf^2={ov:.4f}, (ov-1)*Le/Leff={prod:.2f} | "
              f"|w(60)-w_inf|/w_inf={rel_inf:.1e} | G_late={gam_late:.4f} < ga={ga_e:.4f} | R_fl={R_fl:.4f}")
        assert rel_inf < 1e-10 and gam_late < ga_e and abs(R_fl - 1.0) < 0.06
    assert max(prod_vals) / min(prod_vals) < 1.08

    print("\n  [4C] Exact 3D Slab SCT (Goicoechea 2606.04897 Eqs. S1-S10, kl=0.85, gamma_a=0.01):")
    kl, ga_sct = 0.85, 0.01
    for L_s in [20.0, 40.0, 60.0]:
        ts_sct = np.geomspace(0.04*L_s*L_s, 4000.0, 14)
        T0_a, wp_a, xi_ex = eval_sct_slab_time(ts_sct, L_s, kl, 1.0, 1.0, gamma_a=ga_sct)
        _, wp_0, _ = eval_sct_slab_time(ts_sct, L_s, kl, 1.0, 1.0, gamma_a=0.0)
        abs_err = float(np.max(np.abs(wp_a - wp_0) / wp_0))
        mono = bool(np.all(np.diff(wp_a) > 0))
        gam_l = -(np.log(T0_a[-1]) - np.log(T0_a[-2])) / (ts_sct[-1] - ts_sct[-2])
        eqS10 = 2.0*(L_s - 1.0)*xi_ex - 0.5*xi_ex**2
        print(f"       L={L_s:4.1f} (xi={xi_ex:.4f}): w_PR^2(4000)={wp_a[-1]:8.2f} (Eq.S10={eqS10:8.2f}), mono={mono}, "
              f"abs_inv={abs_err:.1e}, G_late={gam_l:.6f} > ga={ga_sct:.6f}")
        assert mono and abs_err < 1e-14 and gam_l > ga_sct

    print("\n  [4D] Quantitative Fresnel TIR & Periodic-Box Channel Audit (Grynko & Forstner 2605.25098):")
    for nm, ne in [("TiO2 powder (n_eff=1.50)", 1.50), ("Grynko 2605.25098 (n_eff=1.87)", 1.87), ("Dense Si f=40% (n_eff=2.34)", 2.34)]:
        tc, ftir, C1, Reff, z0l = fresnel_internal_R(ne)
        print(f"       {nm:>30}: theta_c={tc:5.2f} deg, TIR_solid={100*ftir:5.2f}%, R_int={C1:.4f}, R_eff={Reff:.4f}, z0/l*={z0l:.3f}")
    for kr in [0.62, 0.70, 0.78]:
        Lx0 = (kr * 18.0) / (2.0 * np.pi)
        Lxe = 1.87 * Lx0
        n_vac = sum(1 for mx in range(-10, 11) for my in range(-10, 11) if mx*mx + my*my < Lx0*Lx0)
        n_int = sum(1 for mx in range(-10, 11) for my in range(-10, 11) if mx*mx + my*my < Lxe*Lxe)
        print(f"       2605.25098 (kr={kr:.2f}): L_x/lam0={Lx0:.3f}, open vac modes={2*n_vac:2d}, internal modes={2*n_int:3d} -> {100*(n_int-n_vac)/n_int:.1f}% TIR-trapped")
        assert 2*n_vac <= 26 and (n_int - n_vac)/n_int > 0.70

    print(f"\nALL PC-000336 VERIFICATION CHECKS PASSED! Total runtime: {time.time() - t_start:.1f}s")
