#!/usr/bin/env python3
"""
Verification suite for PC-001851 (Revision 2):
Microscopic theory of the crossover from Mode-Coupling Theory to thermally activated glassy dynamics.

Uses ONLY Python 3 standard library, numpy, and scipy (no network, no numba).
Reproduces every analytical identity, bounded-model theorem certificate, counterexample,
published hard-sphere benchmark comparison, Chong (2008, arXiv:0807.4274) 1/f_k^s comparison,
and delta_k sensitivity sweep reported in SOLUTION.md.
"""

import os
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import quad
from scipy.optimize import brentq, curve_fit
from scipy.special import gamma as gamma_fn


# ==============================================================================
# EMBEDDED PUBLISHED HARD-SPHERE BENCHMARK DATASETS
# Extracted directly from arXiv vector EPS figures and verified against published fits:
# 1. Brambilla et al., PRL 102, 085703 (2009) [arXiv:0809.3401], Fig. 2(a) main & inset
#    - Experimental colloidal PMMA hard spheres (~10% polydispersity, q*sigma=6.5, tau in s;
#      bare dilute Brownian scale tau_0 = sigma^2/D_0 = 0.0655 s from phi->0 limit)
#    - Binary hard-sphere MC simulations (50:50 ratio 1.4, q*sigma=6.1, Fig.2a unit = 7e4 MC steps;
#      bare MC scale tau_0 = 2400 MC steps => tau/tau_0 = 29.1667 * Fig.2a value)
# 2. Weysser, Puertas, Fuchs, & Voigtmann, PRE 82, 011504 (2010) [arXiv:1003.3786]
#    - Collective tau_alpha(phi) (powerlaw.eps), collective F(k_p, t/tau_{1/e}) at kd=7.3, phi=0.585
#      (fitatpeak-coherent.eps), and collective tau_q/tau_{q_p} & beta_q (tau_q.eps, beta_all.eps)
# ==============================================================================

BRAMBILLA_EXP = np.array([
    (0.49600, 2.26836e-02), (0.51573, 2.83529e-02), (0.51787, 3.89947e-02),
    (0.53653, 6.70346e-02), (0.53867, 5.71604e-02), (0.54613, 1.53518e-01),
    (0.54720, 1.08121e-01), (0.55467, 1.58490e-01), (0.55957, 5.75440e-01),
    (0.56066, 4.78630e-01), (0.56240, 3.56451e-01), (0.56456, 6.66807e-01),
    (0.56839, 6.19441e-01), (0.57213, 1.49968e+00), (0.57255, 9.28966e-01),
    (0.57271, 1.61436e+00), (0.57504, 1.55597e+00), (0.57604, 2.42103e+00),
    (0.57712, 2.60615e+00), (0.57862, 4.36516e+00), (0.57878, 4.87528e+00),
    (0.58020, 6.30957e+00), (0.58169, 7.31139e+00), (0.58477, 2.12814e+01),
    (0.58510, 4.13048e+01), (0.58743, 5.97035e+01), (0.58793, 8.31764e+01),
    (0.59109, 2.80543e+02), (0.59151, 4.87528e+02), (0.59483, 3.69828e+03),
    (0.59517, 3.19154e+03), (0.59558, 2.37684e+03), (0.59666, 9.28966e+03),
    (0.59799, 8.62979e+03),
], dtype=np.float64)

BRAMBILLA_MC = np.array([
    (0.49600, 1.61464e-02), (0.50187, 1.83417e-02), (0.53547, 6.35669e-02),
    (0.53973, 7.45479e-02), (0.56440, 5.21595e-01), (0.56723, 7.26663e-01),
    (0.57296, 1.51822e+00), (0.57438, 1.89380e+00), (0.58078, 7.13400e+00),
    (0.58161, 8.89884e+00), (0.58544, 2.59020e+01), (0.58610, 3.23097e+01),
    (0.58876, 8.73642e+01), (0.58901, 9.75738e+01), (0.59051, 1.89380e+02),
    (0.59184, 2.94668e+02), (0.59201, 3.67564e+02), (0.59350, 6.62725e+02),
    (0.59500, 1.54644e+03), (0.59658, 5.41170e+03),
], dtype=np.float64)

WEYSSER_TAU = np.array([
    (0.500, 6.702), (0.530, 16.773), (0.550, 37.688),
    (0.570, 182.824), (0.580, 972.675), (0.585, 3019.580),
], dtype=np.float64)

WEYSSER_FKT_585 = np.array([
    (0.01, 0.8255), (0.03, 0.7803), (0.10, 0.7082), (0.30, 0.5736), (0.50, 0.4975),
    (1.00, 0.3679), (1.50, 0.2849), (2.00, 0.2354), (3.00, 0.1601), (5.00, 0.0820),
], dtype=np.float64)

WEYSSER_DISP_585 = np.array([
    (1.4, 6.2888, 0.751), (2.6, 1.6848, 0.723), (3.8, 0.4797, 0.500),
    (5.0, 0.1075, 0.422), (6.2, 0.2532, 0.483), (7.4, 1.0000, 0.627),
    (9.0, 0.2499, 0.506), (12.6, 0.2798, 0.522), (15.4, 0.0839, 0.404),
    (18.2, 0.1257, 0.467),
], dtype=np.float64)


# ==============================================================================
# 1. EXACT MICROSCOPIC 3D HARD-SPHERE STRUCTURE FACTORS (PERCUS-YEVICK & VERLET-WEIS)
# ==============================================================================

def py_c_and_S(k, phi):
    """Exact 3D Wertheim-Thiele Percus-Yevick direct correlation function c(k) and S(k) (sigma = 1)."""
    k = np.asarray(k, dtype=np.float64)
    rho = 6.0 * phi / np.pi
    l1 = (1.0 + 2.0 * phi) ** 2 / (1.0 - phi) ** 4
    l2 = -(1.0 + 0.5 * phi) ** 2 / (1.0 - phi) ** 4

    small = k < 2e-2
    ks = np.where(small, 1.0, k)
    sin_k = np.sin(ks)
    cos_k = np.cos(ks)

    j1 = (sin_k - ks * cos_k) / ks ** 3
    j2 = (2.0 * ks * sin_k - (ks ** 2 - 2.0) * cos_k - 2.0) / ks ** 4
    j4 = ((4.0 * ks ** 3 - 24.0 * ks) * sin_k - (ks ** 4 - 12.0 * ks ** 2 + 24.0) * cos_k + 24.0) / ks ** 6

    if np.any(small):
        k2 = k[small] ** 2
        j1 = np.where(small, 1.0 / 3.0 - k2 / 30.0 + k2 ** 2 / 840.0 - k2 ** 3 / 45360.0, j1)
        j2 = np.where(small, 1.0 / 4.0 - k2 / 36.0 + k2 ** 2 / 960.0 - k2 ** 3 / 50400.0, j2)
        j4 = np.where(small, 1.0 / 6.0 - k2 / 48.0 + k2 ** 2 / 1200.0 - k2 ** 3 / 60480.0, j4)

    rho_c = -24.0 * phi * (l1 * j1 + 6.0 * phi * l2 * j2 + 0.5 * phi * l1 * j4)
    c_k = rho_c / rho
    S_k = 1.0 / (1.0 - rho_c)
    return c_k, S_k


def vw_c_and_S(k, phi):
    """Verlet-Weis (1972) corrected 3D hard-sphere structure factor S(k) and c(k) (sigma = 1)."""
    k = np.asarray(k, dtype=np.float64)
    phi_w = phi - phi ** 2 / 16.0
    dw = (phi_w / phi) ** (1.0 / 3.0)
    rho = 6.0 * phi / np.pi

    g_py_w = (1.0 + 0.5 * phi_w) / (1.0 - phi_w) ** 2
    gp_py_w = -4.5 * phi_w * (1.0 + phi_w) / (1.0 - phi_w) ** 3
    g_cs = (1.0 - 0.5 * phi) / (1.0 - phi) ** 3
    g_py_at_1 = g_py_w + gp_py_w * (1.0 / dw - 1.0)
    A = g_cs - g_py_at_1

    gl_x, gl_w = leggauss(6)
    r_sh = 0.5 * (1.0 - dw) * gl_x + 0.5 * (1.0 + dw)
    w_sh = 0.5 * (1.0 - dw) * gl_w
    g_sh = g_py_w + gp_py_w * (r_sh / dw - 1.0)
    I_shell_0 = np.sum(w_sh * (r_sh ** 2) * g_sh)
    mu = A / (2.0 * I_shell_0)

    kr = np.outer(k, r_sh)
    small_kr = np.abs(kr) < 1e-6
    sinc_kr = np.where(small_kr, 1.0 - kr ** 2 / 6.0, np.sin(kr) / np.where(small_kr, 1.0, kr))
    delta_h_shell = -4.0 * np.pi * (sinc_kr @ (w_sh * (r_sh ** 2) * g_sh))

    d1 = mu ** 2 + (k - mu) ** 2
    d2 = mu ** 2 + (k + mu) ** 2
    Ic = 0.5 * mu * (1.0 / d1 + 1.0 / d2)
    Is = 0.5 * ((k - mu) / d1 + (k + mu) / d2)
    small = k < 1e-4
    ks = np.where(small, 1.0, k)
    delta_h_tail = np.where(
        small,
        4.0 * np.pi * A / (2.0 * mu),
        (4.0 * np.pi * A / ks) * (np.sin(ks) * Ic + np.cos(ks) * Is),
    )

    _, S_py_w = py_c_and_S(k * dw, phi_w)
    S_k = S_py_w + rho * (delta_h_shell + delta_h_tail)
    c_k = (1.0 - 1.0 / S_k) / rho
    return c_k, S_k


# ==============================================================================
# 2. EXACT 3D MICROSCOPIC MCT KERNEL & FOLD-NEWTON CRITICAL POINT SOLVER
# ==============================================================================

def build_mct_grid(M=100, dk=0.4):
    return (np.arange(M) + 0.5) * dk, dk


def build_mct_weights(k, dk, phi, structure_fn=py_c_and_S):
    M = len(k)
    rho = 6.0 * phi / np.pi
    c_k, S_k = structure_fn(k, phi)

    idx = np.arange(M)
    I, J, L = np.meshgrid(idx, idx, idx, indexing="ij")
    mask = (L >= np.abs(I - J)) & (L <= I + J)

    ki = k[:, None, None]
    kj = k[None, :, None]
    kl = k[None, None, :]

    V = (ki ** 2 + kj ** 2 - kl ** 2) * c_k[None, :, None] + (ki ** 2 + kl ** 2 - kj ** 2) * c_k[None, None, :]
    pref = (rho * S_k[:, None, None] / (32.0 * np.pi ** 2 * ki ** 5)) * (dk ** 2)
    W = np.where(mask, pref * kj * kl * (V ** 2) * S_k[None, :, None] * S_k[None, None, :], 0.0)
    return W, c_k, S_k


def eval_M(W, f):
    M = len(f)
    return (W.reshape(M * M, M) @ f).reshape(M, M) @ f


def dM_df(W, f):
    M = len(f)
    return 2.0 * (W.reshape(M * M, M) @ f).reshape(M, M)


def stability_matrix(W, f):
    return dM_df(W, f) * ((1.0 - f)[None, :] ** 2)


def solve_glass_fixed_point(W, f0=None, tol=1e-13, max_iter=3000):
    M = W.shape[0]
    W2 = W.reshape(M * M, M)
    f = np.ones(M) * 0.99 if f0 is None else f0.copy()
    for it in range(max_iter):
        m = (W2 @ f).reshape(M, M) @ f
        f_new = m / (1.0 + m)
        err = np.max(np.abs(f_new - f))
        f = f_new
        if err < tol:
            return f, (np.max(f) > 0.05)
        if np.max(f) < 0.05:
            return np.zeros(M), False
        if it >= 15 and it % 15 == 0:
            fn = f.copy()
            ok = True
            for _ in range(12):
                mn = (W2 @ fn).reshape(M, M) @ fn
                R = fn / (1.0 - fn) - mn
                if np.max(np.abs(R)) < 1e-13:
                    break
                J = np.diag(1.0 / (1.0 - fn) ** 2) - 2.0 * (W2 @ fn).reshape(M, M)
                try:
                    step = np.linalg.solve(J, R)
                except np.linalg.LinAlgError:
                    ok = False
                    break
                fn_try = fn - step
                if np.any(fn_try <= 0.0) or np.any(fn_try >= 1.0):
                    ok = False
                    break
                fn = fn_try
            if ok:
                mn = (W2 @ fn).reshape(M, M) @ fn
                if np.max(np.abs(fn / (1.0 - fn) - mn)) < 1e-12 and np.max(fn) > 0.05:
                    E0 = np.max(np.linalg.eigvals(stability_matrix(W, fn)).real)
                    if E0 <= 1.0 + 1e-8:
                        return fn, True
    return np.zeros(M), False


def find_critical_point_newton(M=100, dk=0.4, phi_init=0.520, structure_fn=py_c_and_S):
    k, _ = build_mct_grid(M, dk)
    W, _, _ = build_mct_weights(k, dk, phi_init, structure_fn)
    f, is_glass = solve_glass_fixed_point(W)
    assert is_glass, f"phi_init={phi_init} is not in glass phase"
    phi = phi_init

    phi_hi = phi
    phi_lo = phi - 0.015
    for _ in range(5):
        mid = 0.5 * (phi_lo + phi_hi)
        Wm, _, _ = build_mct_weights(k, dk, mid, structure_fn)
        fm, ok = solve_glass_fixed_point(Wm, f0=f)
        if ok:
            phi_hi, f = mid, fm
        else:
            phi_lo = mid

    phi = phi_hi
    W, _, _ = build_mct_weights(k, dk, phi, structure_fn)
    C = stability_matrix(W, f)
    evals, evecs = np.linalg.eig(C)
    e = evecs[:, np.argmax(evals.real)].real
    if np.sum(e) < 0:
        e = -e
    v = (1.0 - f) ** 2 * e
    v /= np.sum(v)

    eps_phi = 1e-6
    err = 1.0
    for _ in range(20):
        W, c_k, S_k = build_mct_weights(k, dk, phi, structure_fn)
        Wp, _, _ = build_mct_weights(k, dk, phi + eps_phi, structure_fn)
        Wm, _, _ = build_mct_weights(k, dk, phi - eps_phi, structure_fn)
        dW_dphi = (Wp - Wm) / (2.0 * eps_phi)

        M_f = eval_M(W, f)
        J_f = np.diag(1.0 / (1.0 - f) ** 2) - dM_df(W, f)
        res = np.concatenate([f / (1.0 - f) - M_f, J_f @ v, [np.sum(v) - 1.0]])
        err = np.max(np.abs(res))
        if err < 1e-13:
            break

        J_big = np.zeros((2 * M + 1, 2 * M + 1))
        J_big[:M, :M] = J_f
        J_big[:M, 2 * M] = -eval_M(dW_dphi, f)
        J_big[M:2 * M, :M] = np.diag(2.0 * v / (1.0 - f) ** 3) - dM_df(W, v)
        J_big[M:2 * M, M:2 * M] = J_f
        J_big[M:2 * M, 2 * M] = -(dM_df(dW_dphi, f) @ v)
        J_big[2 * M, M:2 * M] = 1.0

        delta = np.linalg.solve(J_big, res)
        f -= delta[:M]
        v -= delta[M:2 * M]
        phi -= delta[2 * M]

    W, c_k, S_k = build_mct_weights(k, dk, phi, structure_fn)
    C = stability_matrix(W, f)
    evals, evecs_r = np.linalg.eig(C)
    idx_max = np.argmax(evals.real)
    E0 = evals[idx_max].real
    e_r = evecs_r[:, idx_max].real
    if np.sum(e_r) < 0:
        e_r = -e_r
    evals_l, evecs_l = np.linalg.eig(C.T)
    e_l = evecs_l[:, np.argmax(evals_l.real)].real
    if np.dot(e_l, e_r) < 0:
        e_l = -e_l

    e_l = e_l / np.dot(e_l, e_r)
    alpha_n = 1.0 / np.dot(e_l, (1.0 - f) * e_r ** 2)
    e_r *= alpha_n
    e_l /= alpha_n

    h_k = (1.0 - f) ** 2 * e_r
    lam = np.dot(e_l, eval_M(W, h_k))
    a_exp = brentq(lambda a: gamma_fn(1.0 - a) ** 2 / gamma_fn(1.0 - 2.0 * a) - lam, 0.001, 0.495)
    b_exp = brentq(lambda b: gamma_fn(1.0 + b) ** 2 / gamma_fn(1.0 + 2.0 * b) - lam, 0.001, 0.999)
    gamma_exp = 1.0 / (2.0 * a_exp) + 1.0 / (2.0 * b_exp)

    Wp, _, _ = build_mct_weights(k, dk, phi + 1e-6, structure_fn)
    Wm, _, _ = build_mct_weights(k, dk, phi - 1e-6, structure_fn)
    C_sep = np.dot(e_l, (eval_M(Wp, f) - eval_M(Wm, f)) / 2e-6) * phi

    return dict(
        k=k, dk=dk, phi_c=phi, f_c=f, E0=E0, e_r=e_r, e_l=e_l, h_k=h_k,
        lam=lam, a=a_exp, b=b_exp, gamma=gamma_exp, C_sep=C_sep, fold_res=err,
    )


def solve_self_mct_rs(k, dk, phi, f_coll, sfn=py_c_and_S):
    M = len(k)
    rho = 6.0 * phi / np.pi
    c_k, S_k = sfn(k, phi)
    idx = np.arange(M)
    I, J, L = np.meshgrid(idx, idx, idx, indexing="ij")
    mask = (L >= np.abs(I - J)) & (L <= I + J)
    ki, kj, kl = k[:, None, None], k[None, :, None], k[None, None, :]
    pref = (rho / (16.0 * np.pi ** 2 * ki ** 5)) * (dk ** 2)
    V2 = (ki ** 2 + kj ** 2 - kl ** 2) ** 2
    K_s = np.where(mask, pref * kj * kl * V2 * (c_k[None, :, None] ** 2) * S_k[None, :, None] * f_coll[None, :, None], 0.0)
    M_mat = np.sum(K_s, axis=1)
    fs = np.exp(-k ** 2 * 0.075 ** 2 / 6.0)
    for _ in range(4000):
        ms = M_mat @ fs
        fs_new = ms / (1.0 + ms)
        if np.max(np.abs(fs_new - fs)) < 1e-13:
            fs = fs_new
            break
        fs = fs_new
    I4 = dk * np.sum((k ** 4) * (c_k ** 2) * S_k * f_coll * fs)
    r_rms_sq = 36.0 * np.pi ** 2 / (rho * I4)
    return np.sqrt(r_rms_sq / 6.0)


def solve_self_mct_fs_exact(k, dk, phi, f_coll, sfn=py_c_and_S):
    """Exact sub-cell q-integrated incoherent nonergodicity parameter (Lamb-Mossbauer factor) f_k^s(phi).

    Uses the analytic antiderivative of q*(k_i^2 + k_j^2 - q^2)^2 on each grid bin intersected
    with [|k_i - k_j|, k_i + k_j], preserving exact small-k behavior f_k^s = 1 - k^2 r_s^2 + O(k^4).
    """
    M = len(k)
    rho = 6.0 * phi / np.pi
    c_k, S_k = sfn(k, phi)
    ki = k[:, None, None]
    kj = k[None, :, None]
    l_edges_lo = (np.arange(M) * dk)[None, None, :]
    l_edges_hi = ((np.arange(M) + 1) * dk)[None, None, :]
    q_lo = np.abs(ki - kj)
    q_hi = ki + kj
    a = np.maximum(q_lo, l_edges_lo)
    b = np.minimum(q_hi, l_edges_hi)
    A = ki ** 2 + kj ** 2
    integ = np.where(b > a, ((A - a ** 2) ** 3 - (A - b ** 2) ** 3) / 6.0, 0.0)
    w_ij = (rho / (16.0 * np.pi ** 2 * ki ** 5)) * dk * kj * (c_k[None, :, None] ** 2) * S_k[None, :, None] * f_coll[None, :, None]
    M_mat = np.sum(w_ij * integ, axis=1)
    fs = np.exp(-k ** 2 * 0.075 ** 2 / 6.0)
    for _ in range(4000):
        ms = M_mat @ fs
        fs_new = ms / (1.0 + ms)
        if np.max(np.abs(fs_new - fs)) < 1e-13:
            fs = fs_new
            break
        fs = fs_new
    return fs


# ==============================================================================
# 3. BOUNDED-CORRELATOR FRONT-PINNING & MELTING SOLVERS (FULL alpha in [-1, 1])
# ==============================================================================

def build_halfspace_gaussian_matrix(ell_pts=4, L_ell=18):
    N = int(L_ell * ell_pts)
    dx = 1.0 / ell_pts
    rad = 5 * ell_pts
    r = np.arange(-rad, rad + 1) * dx
    K = np.exp(-0.5 * r ** 2)
    K /= np.sum(K)
    K_mat = np.zeros((N, N))
    for i in range(N):
        for off, w in zip(range(-rad, rad + 1), K):
            j = i + off
            if j < 0:
                continue
            elif j >= N:
                K_mat[i, N - 1] += w
            else:
                K_mat[i, j] += w
    return K_mat


def build_bivariate_ops(alpha, ell_pts=4, L_ell=14):
    """Exact factorization K_alpha = K_a o g_b for bivariate Gaussian K_alpha(u, v) on half-space x > 0."""
    dx = 1.0 / ell_pts
    N = int(L_ell * ell_pts)
    a = np.sqrt(max(0.0, 0.5 * (1.0 + alpha)))
    b = np.sqrt(max(0.0, 0.5 * (1.0 - alpha)))
    if a > 1e-12:
        rad_a = int(np.ceil(5.0 * a * ell_pts)) + 1
        r_a = np.arange(-rad_a, rad_a + 1) * dx
        k_a = np.exp(-0.5 * (r_a / a) ** 2)
        k_a /= np.sum(k_a)
        Ka = np.zeros((N, N))
        for i in range(N):
            for off, wk in zip(range(-rad_a, rad_a + 1), k_a):
                j = i + off
                if j < 0:
                    continue
                elif j >= N:
                    Ka[i, N - 1] += wk
                else:
                    Ka[i, j] += wk
    else:
        Ka = None

    if b > 1e-12:
        rad_b = int(np.ceil(5.0 * b * ell_pts)) + 1
        r_b = np.arange(-rad_b, rad_b + 1) * dx
        k_b = np.exp(-0.5 * (r_b / b) ** 2)
        k_b /= np.sum(k_b)
    else:
        rad_b = 0
        k_b = None
    return N, Ka, rad_b, k_b


def check_f2_bivariate(v, alpha, ell_pts=8, L_ell=18, max_iter=15000):
    """Half-space fixed-point check for F2 with bivariate Gaussian kernel K_alpha(u, v)."""
    N, Ka, rad_b, k_b = build_bivariate_ops(alpha, ell_pts, L_ell)
    f = np.ones(N) * (0.5 * (1.0 + np.sqrt(1.0 - 4.0 / v)))
    for it in range(max_iter):
        if k_b is not None:
            f_ext = np.empty(N + 2 * rad_b)
            f_ext[:rad_b] = 0.0
            f_ext[rad_b:rad_b + N] = f
            f_ext[rad_b + N:] = f[-1]
            gb = k_b[rad_b] * (f * f)
            for off in range(1, min(rad_b + 1, N)):
                gb[off:] += (2.0 * k_b[rad_b + off]) * f[:N - off] * f_ext[rad_b + 2 * off : rad_b + off + N]
        else:
            gb = f * f
        m = v * (Ka @ gb) if Ka is not None else v * gb
        f_new = m / (1.0 + m)
        err = np.max(np.abs(f_new - f))
        f = f_new
        if err < 1e-10:
            return f[-1] > 0.1, float(f[-1]), it + 1
        if f[-1] < 1e-3:
            return False, float(f[-1]), it + 1
    return f[-1] > 0.1, float(f[-1]), max_iter


def check_hs_halfspace_state(phi_val, k, dk, sfn, K_mat, case=3, max_iter=3500):
    M_k = len(k)
    N = K_mat.shape[0]
    W, _, _ = build_mct_weights(k, dk, phi_val, sfn)
    W_T = np.ascontiguousarray(W.transpose(2, 0, 1).reshape(M_k, M_k * M_k))
    f = np.ones((N, M_k)) * 0.99
    err = 1.0
    for it in range(max_iter):
        if case == 3:
            g = K_mat @ f
            A = (g @ W_T).reshape(N, M_k, M_k)
            m = np.sum(A * g[:, None, :], axis=2)
        elif case == 2:
            A = (f @ W_T).reshape(N, M_k, M_k)
            m = K_mat @ np.sum(A * f[:, None, :], axis=2)
        elif case == 1:
            A1 = (f @ W_T).reshape(N, M_k, M_k)
            m1 = K_mat @ np.sum(A1 * f[:, None, :], axis=2)
            g = K_mat @ f
            A2 = (g @ W_T).reshape(N, M_k, M_k)
            m2 = np.sum(A2 * g[:, None, :], axis=2)
            m = 0.5 * m1 + 0.5 * m2
        f_new = m / (1.0 + m)
        err = np.max(np.abs(f_new - f))
        f = f_new
        if err < 1e-10:
            return float(np.max(f[-1])), err, it + 1
        if np.max(f[-1]) < 0.05:
            return 0.0, err, it + 1
    return float(np.max(f[-1])), err, max_iter


def check_hs_bivariate_state(phi_val, alpha, k, dk, sfn=py_c_and_S, ell_pts=4, L_ell=14, max_iter=3000):
    """Full M-mode 3D hard-sphere half-space check with bivariate Gaussian kernel K_alpha(u, v)."""
    M_k = len(k)
    N, Ka, rad_b, k_b = build_bivariate_ops(alpha, ell_pts, L_ell)
    W, _, _ = build_mct_weights(k, dk, phi_val, sfn)
    W_T = np.ascontiguousarray(W.transpose(2, 0, 1).reshape(M_k, M_k * M_k))
    f = np.ones((N, M_k)) * 0.99
    err = 1.0
    if k_b is None:
        for it in range(max_iter):
            A = (f @ W_T).reshape(N, M_k, M_k)
            m = Ka @ np.sum(A * f[:, None, :], axis=2)
            f_new = m / (1.0 + m)
            err = np.max(np.abs(f_new - f))
            f = f_new
            if err < 1e-9:
                return float(np.max(f[-1])), err, it + 1
            if np.max(f[-1]) < 0.05:
                return 0.0, err, it + 1
        return float(np.max(f[-1])), err, max_iter

    f_ext = np.zeros((N + 2 * rad_b, M_k))
    for it in range(max_iter):
        f_ext[rad_b:rad_b + N] = f
        f_ext[rad_b + N:] = f[-1]
        A_core = (f @ W_T).reshape(N, M_k, M_k)
        gb = k_b[rad_b] * (A_core @ f[:, :, None])[..., 0]
        for off in range(1, min(rad_b + 1, N)):
            w2 = 2.0 * k_b[rad_b + off]
            gb[off:] += w2 * (A_core[:N - off] @ f_ext[rad_b + 2 * off : rad_b + off + N, :, None])[..., 0]
        m = (Ka @ gb) if Ka is not None else gb
        f_new = m / (1.0 + m)
        err = np.max(np.abs(f_new - f))
        f = f_new
        if err < 1e-8:
            return float(np.max(f[-1])), err, it + 1
        if np.max(f[-1]) < 0.05:
            return 0.0, err, it + 1
    return float(np.max(f[-1])), err, max_iter


def check_hs_3d_cavity_state(phi_val, R_ell, k, dk, sfn=py_c_and_S, ell_pts=4, L_ell=18, max_iter=3500):
    M_k = len(k)
    W, _, _ = build_mct_weights(k, dk, phi_val, sfn)
    W_T = np.ascontiguousarray(W.transpose(2, 0, 1).reshape(M_k, M_k * M_k))
    dx = 1.0 / ell_pts
    N = int(L_ell * ell_pts)
    r = R_ell + (np.arange(N) + 0.5) * dx
    ri, rj = r[:, None], r[None, :]
    K_mat = (dx / (np.sqrt(2.0 * np.pi) * ri)) * rj * (np.exp(-0.5 * (ri - rj) ** 2) - np.exp(-0.5 * (ri + rj) ** 2))
    r_max = R_ell + L_ell
    r_tail = r_max + (np.arange(28) + 0.5) * 0.25
    K_tail = (0.25 / (np.sqrt(2.0 * np.pi) * ri)) * r_tail[None, :] * (
        np.exp(-0.5 * (ri - r_tail[None, :]) ** 2) - np.exp(-0.5 * (ri + r_tail[None, :]) ** 2)
    )
    K_mat[:, -1] += np.sum(K_tail, axis=1)

    f = np.ones((N, M_k)) * 0.99
    err = 1.0
    for it in range(max_iter):
        g = K_mat @ f
        A = (g @ W_T).reshape(N, M_k, M_k)
        m = np.sum(A * g[:, None, :], axis=2)
        f_new = m / (1.0 + m)
        err = np.max(np.abs(f_new - f))
        f = f_new
        if err < 1e-10:
            return float(np.max(f[-1])), err, it + 1
        if np.max(f[-1]) < 0.05:
            return 0.0, err, it + 1
    return float(np.max(f[-1])), err, max_iter


def solve_td_spatial_F2(v, N=40, D_lat=0.25, n_block=48, n_dec=30, dt0=0.01):
    """Exact Fuchs-Götze decimation solver for time-dependent spatial F2 half-space front propagation."""
    def calc_m(phi_vec):
        Kf = phi_vec.copy()
        Kf[1:-1] = (1.0 - 2.0 * D_lat) * phi_vec[1:-1] + D_lat * (phi_vec[:-2] + phi_vec[2:])
        Kf[-1] = (1.0 - D_lat) * phi_vec[-1] + D_lat * phi_vec[-2]
        m = v * Kf ** 2
        m[0] = 0.0
        return m

    H = n_block
    phi = np.zeros((2 * H + 1, N))
    m = np.zeros((2 * H + 1, N))
    dt = dt0
    phi[0] = 1.0
    m[0] = calc_m(phi[0])
    for i in range(1, 2 * H + 1):
        hist = np.zeros(N)
        for j in range(1, i):
            hist += 0.5 * (m[i - j] + m[i - j + 1]) * (phi[j] - phi[j - 1])
        phi_try = phi[i - 1].copy()
        for _ in range(10):
            m_i = calc_m(phi_try)
            m_half = 0.5 * (m[0] + (m_i if i == 1 else m[1]))
            phi_try = ((1.0 / dt + m_half) * phi[i - 1] - hist) / (1.0 / dt + 1.0 + m_half)
        phi[i] = phi_try
        m[i] = calc_m(phi[i])

    dPhi = 0.5 * (phi[:-1] + phi[1:])
    dM = 0.5 * (m[:-1] + m[1:])

    for _ in range(n_dec):
        pn = np.zeros((2 * H + 1, N))
        mn = np.zeros((2 * H + 1, N))
        dPn = np.zeros((2 * H, N))
        dMn = np.zeros((2 * H, N))
        pn[:H + 1] = phi[::2]
        mn[:H + 1] = m[::2]
        dPn[:H] = 0.5 * (dPhi[::2] + dPhi[1::2])
        dMn[:H] = 0.5 * (dM[::2] + dM[1::2])
        phi, m, dPhi, dM = pn, mn, dPn, dMn
        dt *= 2.0

        for i in range(H + 1, 2 * H + 1):
            mk = i // 2
            hist = m[i - mk] * phi[mk] - m[i - 1] * dPhi[0] - phi[i - 1] * dM[0]
            if mk >= 2:
                hist += np.sum((m[i - 1:i - mk:-1] - m[i - 2:i - mk - 1:-1]) * dPhi[1:mk], axis=0)
            if i - mk >= 2:
                hist += np.sum((phi[i - 1:mk:-1] - phi[i - 2:mk - 1:-1]) * dM[1:i - mk], axis=0)
            bdf = (-4.0 * phi[i - 1] + phi[i - 2]) / (2.0 * dt)
            c_phi = 1.5 / dt + 1.0 + dM[0]
            c_m = -(phi[0] - dPhi[0])
            rhs = -(bdf + hist)
            phi_try = phi[i - 1].copy()
            for _ in range(15):
                phi_next = (rhs - c_m * calc_m(phi_try)) / c_phi
                if np.max(np.abs(phi_next - phi_try)) < 1e-13:
                    phi_try = phi_next
                    break
                phi_try = phi_next
            phi[i] = phi_try
            m[i] = calc_m(phi[i])
            dPhi[i - 1] = 0.5 * (phi[i - 1] + phi[i])
            dM[i - 1] = 0.5 * (m[i - 1] + m[i])
    return 2 * H * dt, phi[-1]


# ==============================================================================
# 4. MICROSCOPIC ECNLE BARRIERS & VECTORIZED EXACT FUCHS-GÖTZE CONSERVED MCT+ECNLE SOLVER
# ==============================================================================

K_FINE = (np.arange(1200) + 0.5) * 0.05
DK_FINE = 0.05


def ecnle_params(phi, sfn=py_c_and_S):
    """Exact Mirigian & Schweizer (2014) JCP 140, 194506 ECNLE microscopic barriers from S(k) alone."""
    rho = 6.0 * phi / np.pi
    c_k, S_k = sfn(K_FINE, phi)
    invS = 1.0 / S_k
    w_k = DK_FINE * (rho / (2.0 * np.pi ** 2)) * (K_FINE ** 2) * (c_k ** 2) * S_k / (1.0 + invS)
    fac_k = (K_FINE ** 2) * (1.0 + invS) / 6.0

    def F(r):
        return -3.0 * np.log(r) - np.sum(w_k * np.exp(-fac_k * r ** 2))

    def dF(r):
        return -3.0 / r + 2.0 * r * np.sum(w_k * fac_k * np.exp(-fac_k * r ** 2))

    rs = np.linspace(0.005, 0.9, 1200)
    exp_mat = np.exp(-np.outer(rs ** 2, fac_k))
    dFs = -3.0 / rs + 2.0 * rs * (exp_mat @ (w_k * fac_k))
    mins = np.where((dFs[:-1] < 0) & (dFs[1:] > 0))[0]
    maxs = np.where((dFs[:-1] > 0) & (dFs[1:] < 0))[0]
    if len(mins) == 0 or len(maxs) == 0:
        return None
    r_L = brentq(dF, rs[mins[0]], rs[mins[0] + 1])
    r_B = brentq(dF, rs[maxs[0]], rs[maxs[0] + 1])
    F_B = F(r_B) - F(r_L)

    r_g = np.linspace(1.15, 1.75, 250)
    g_vals = 1.0 + (DK_FINE / (2.0 * np.pi ** 2 * rho * r_g)) * (np.sin(np.outer(r_g, K_FINE)) @ (K_FINE * (S_k - 1.0)))
    r_cage = r_g[np.argmin(g_vals)]

    delta_r = r_B - r_L
    delta_r_eff = (3.0 / (32.0 * r_cage)) * (delta_r ** 2)
    F_el = 12.0 * phi * (r_cage ** 3) * (3.0 / r_L ** 2) * (delta_r_eff ** 2)
    g_cs = (1.0 - 0.5 * phi) / (1.0 - phi) ** 3

    r_grid = np.linspace(1e-4, r_B, 400)
    F_vals = -3.0 * np.log(r_grid) - (np.exp(-np.outer(r_grid ** 2, fac_k)) @ w_k)
    F_min = F(r_L)
    exp_mF = np.exp(-(F_vals - F_min))
    exp_pF = np.exp(F_vals - F_min)
    dr_g = r_grid[1] - r_grid[0]
    cum_I = np.concatenate([[0.0], np.cumsum(0.5 * (exp_mF[:-1] + exp_mF[1:]) * dr_g)])
    mask_out = r_grid >= r_L
    tau_local = 2.0 * np.trapezoid(exp_pF[mask_out] * cum_I[mask_out], r_grid[mask_out])

    # Also compute Mirigian-Schweizer (2014) BCMF short time tau_s & pure ECNLE Eq. (34)-(35)
    x = K_FINE
    j0 = np.sin(x) / x
    j2 = (3.0 / x ** 3 - 1.0 / x) * np.sin(x) - 3.0 / x ** 2 * np.cos(x)
    b_k = 1.0 / (1.0 - j0 + 2.0 * j2)
    integ_bcmf = DK_FINE * np.sum((x ** 2) * ((S_k - 1.0) ** 2) / (S_k + b_k))
    g_py = (1.0 + 0.5 * phi) / (1.0 - phi) ** 2
    tau_s_bcmf = g_py * (1.0 + integ_bcmf / (36.0 * np.pi * phi))
    tau_ms_ecnle = tau_s_bcmf * (1.0 + tau_local * np.exp(F_el))

    return dict(
        r_L=r_L, r_B=r_B, delta_r=delta_r, r_cage=r_cage, F_B=F_B, F_el=F_el,
        F_tot=F_B + F_el, g_cs=g_cs, tau_local=tau_local,
        tau_ecnle=tau_local * np.exp(F_el), tau_s_bcmf=tau_s_bcmf, tau_ms_ecnle=tau_ms_ecnle,
    )


def solve_brownian_exact_fg(k, dk, phi_val, delta_k, sfn=py_c_and_S, n_block=48, n_dec=36, dt0=1e-4, stop_thresh=1e-4, precomp=None):
    """Vectorized exact Fuchs-Götze (1991) moment-preserving decimation solver for Brownian conserved MCT+ECNLE.

    Uses linear extrapolation predictor + Anderson(1) acceleration on the per-step fixed point (< 1e-12).
    """
    M = len(k)
    if precomp is None:
        W, _, S_k = build_mct_weights(k, dk, phi_val, sfn)
    else:
        W, S_k = precomp
    W2 = np.ascontiguousarray(W.reshape(M * M, M))
    tau_k = S_k / (k ** 2)
    a1 = 1.0 + delta_k * tau_k
    a2 = delta_k

    def calc_m(phi_vec):
        return (W2 @ phi_vec).reshape(M, M) @ phi_vec

    H = n_block
    phi = np.zeros((2 * H + 1, M))
    m = np.zeros((2 * H + 1, M))
    dt = dt0
    phi[0] = 1.0
    m[0] = calc_m(phi[0])

    t_store = [0.0]
    phi_store = [phi[0].copy()]

    for i in range(1, 2 * H + 1):
        if i > 1:
            m_mid = 0.5 * (m[i - 1:0:-1] + m[i:1:-1])
            hist1 = np.sum(m_mid * (phi[1:i] - phi[0:i - 1]), axis=0)
            hist2 = dt * np.sum(m_mid * 0.5 * (phi[0:i - 1] + phi[1:i]), axis=0)
        else:
            hist1 = np.zeros(M)
            hist2 = np.zeros(M)
        phi_try = phi[i - 1].copy()
        for _ in range(14):
            m_i = calc_m(phi_try)
            m_half = 0.5 * (m[0] + (m_i if i == 1 else m[1]))
            c_lin = tau_k / dt + 1.0 + a1 * m_half + 0.5 * dt * a2 * m_half
            rhs = (tau_k / dt + a1 * m_half - 0.5 * dt * a2 * m_half) * phi[i - 1] - a1 * hist1 - a2 * hist2
            phi_next = rhs / c_lin
            if np.max(np.abs(phi_next - phi_try)) < 1e-13:
                phi_try = phi_next
                break
            phi_try = phi_next
        phi[i] = phi_try
        m[i] = calc_m(phi[i])
        t_store.append(i * dt)
        phi_store.append(phi[i].copy())

    dPhi = 0.5 * (phi[:-1] + phi[1:])
    dM = 0.5 * (m[:-1] + m[1:])

    for _ in range(n_dec):
        pn = np.zeros((2 * H + 1, M))
        mn = np.zeros((2 * H + 1, M))
        dPn = np.zeros((2 * H, M))
        dMn = np.zeros((2 * H, M))
        pn[:H + 1] = phi[::2]
        mn[:H + 1] = m[::2]
        dPn[:H] = 0.5 * (dPhi[::2] + dPhi[1::2])
        dMn[:H] = 0.5 * (dM[::2] + dM[1::2])
        phi, m, dPhi, dM = pn, mn, dPn, dMn
        dt *= 2.0

        for i in range(H + 1, 2 * H + 1):
            mk = i // 2
            hist1 = m[i - mk] * phi[mk] - m[i - 1] * dPhi[0] - phi[i - 1] * dM[0]
            hist2 = 0.5 * dt * (m[i - 1] * dPhi[0] + phi[i - 1] * dM[0])
            if mk >= 2:
                m_hi = m[i - 1:i - mk:-1]
                m_lo = m[i - 2:i - mk - 1:-1]
                hist1 += np.sum((m_hi - m_lo) * dPhi[1:mk], axis=0)
                hist2 += 0.5 * dt * np.sum((m_hi + m_lo) * dPhi[1:mk], axis=0)
            if i - mk >= 2:
                p_hi = phi[i - 1:mk:-1]
                p_lo = phi[i - 2:mk - 1:-1]
                hist1 += np.sum((p_hi - p_lo) * dM[1:i - mk], axis=0)
                hist2 += 0.5 * dt * np.sum((p_hi + p_lo) * dM[1:i - mk], axis=0)

            bdf_prev = tau_k * (-4.0 * phi[i - 1] + phi[i - 2]) / (2.0 * dt)
            c_phi = 1.5 * tau_k / dt + 1.0 + a1 * dM[0] + 0.5 * dt * a2 * dM[0]
            c_m = -a1 * (phi[0] - dPhi[0]) + 0.5 * dt * a2 * dPhi[0]
            rhs_base = -(bdf_prev + a1 * hist1 + a2 * hist2)

            x_cur = np.clip(2.0 * phi[i - 1] - phi[i - 2], 0.0, 1.0)
            g_prev = None
            r_prev = None
            for _ in range(25):
                g_cur = (rhs_base - c_m * calc_m(x_cur)) / c_phi
                r_cur = g_cur - x_cur
                if np.max(np.abs(r_cur)) < 1e-12:
                    x_cur = g_cur
                    break
                if r_prev is not None:
                    dr = r_cur - r_prev
                    denom = float(np.dot(dr, dr))
                    if denom > 1e-30:
                        beta = float(np.dot(r_cur, dr)) / denom
                        beta = max(-2.0, min(2.0, beta))
                        x_next = (1.0 - beta) * g_cur + beta * g_prev
                    else:
                        x_next = g_cur
                else:
                    x_next = g_cur
                g_prev, r_prev = g_cur, r_cur
                x_cur = x_next
            phi[i] = x_cur
            m[i] = calc_m(phi[i])
            dPhi[i - 1] = 0.5 * (phi[i - 1] + phi[i])
            dM[i - 1] = 0.5 * (m[i - 1] + m[i])
            t_store.append(i * dt)
            phi_store.append(phi[i].copy())
        if np.max(np.abs(phi[2 * H])) < stop_thresh:
            break
    return np.array(t_store), np.array(phi_store), S_k


def solve_newtonian_exact_fg(k, dk, phi_val, delta_k, sfn=py_c_and_S, n_block=48, n_dec=34, dt0=5e-4, stop_thresh=1e-4, precomp=None):
    """Vectorized exact Fuchs-Götze solver for Newtonian conserved MCT+ECNLE."""
    M = len(k)
    if precomp is None:
        W, _, S_k = build_mct_weights(k, dk, phi_val, sfn)
    else:
        W, S_k = precomp
    W2 = np.ascontiguousarray(W.reshape(M * M, M))
    inv_Om2 = S_k / (k ** 2)

    def calc_m(phi_vec):
        return (W2 @ phi_vec).reshape(M, M) @ phi_vec

    H = n_block
    phi = np.zeros((2 * H + 1, M))
    m = np.zeros((2 * H + 1, M))
    I1_arr = np.zeros((2 * H + 1, M))
    dt = dt0
    phi[0] = 1.0
    m[0] = calc_m(phi[0])
    phi[1] = 1.0 - 0.5 * (dt ** 2) / inv_Om2
    m[1] = calc_m(phi[1])
    I1_arr[1] = 0.5 * (m[0] + m[1]) * (phi[1] - phi[0])

    t_store = [0.0, dt]
    phi_store = [phi[0].copy(), phi[1].copy()]

    for i in range(2, 2 * H + 1):
        m_mid = 0.5 * (m[i - 1:0:-1] + m[i:1:-1])
        hist1 = np.sum(m_mid * (phi[1:i] - phi[0:i - 1]), axis=0)
        hist2 = dt * np.sum(m_mid * 0.5 * (phi[0:i - 1] + phi[1:i]), axis=0)
        m_half = 0.5 * (m[0] + m[1])
        a1 = 1.0 + inv_Om2 * delta_k / dt
        c_lin = inv_Om2 / dt ** 2 + 1.0 + a1 * m_half + 0.5 * dt * delta_k * m_half
        rhs = (
            inv_Om2 * (2.0 * phi[i - 1] - phi[i - 2]) / dt ** 2
            + inv_Om2 * delta_k * I1_arr[i - 1] / dt
            + (a1 * m_half - 0.5 * dt * delta_k * m_half) * phi[i - 1]
            - a1 * hist1
            - delta_k * hist2
        )
        phi[i] = rhs / c_lin
        m[i] = calc_m(phi[i])
        I1_arr[i] = hist1 + m_half * (phi[i] - phi[i - 1])
        t_store.append(i * dt)
        phi_store.append(phi[i].copy())

    dPhi = 0.5 * (phi[:-1] + phi[1:])
    dM = 0.5 * (m[:-1] + m[1:])

    for _ in range(n_dec):
        pn = np.zeros((2 * H + 1, M))
        mn = np.zeros((2 * H + 1, M))
        I1n = np.zeros((2 * H + 1, M))
        dPn = np.zeros((2 * H, M))
        dMn = np.zeros((2 * H, M))
        pn[:H + 1] = phi[::2]
        mn[:H + 1] = m[::2]
        I1n[:H + 1] = I1_arr[::2]
        dPn[:H] = 0.5 * (dPhi[::2] + dPhi[1::2])
        dMn[:H] = 0.5 * (dM[::2] + dM[1::2])
        phi, m, I1_arr, dPhi, dM = pn, mn, I1n, dPn, dMn
        dt *= 2.0

        for i in range(H + 1, 2 * H + 1):
            mk = i // 2
            hist1 = m[i - mk] * phi[mk] - m[i - 1] * dPhi[0] - phi[i - 1] * dM[0]
            hist2 = 0.5 * dt * (m[i - 1] * dPhi[0] + phi[i - 1] * dM[0])
            if mk >= 2:
                m_hi = m[i - 1:i - mk:-1]
                m_lo = m[i - 2:i - mk - 1:-1]
                hist1 += np.sum((m_hi - m_lo) * dPhi[1:mk], axis=0)
                hist2 += 0.5 * dt * np.sum((m_hi + m_lo) * dPhi[1:mk], axis=0)
            if i - mk >= 2:
                p_hi = phi[i - 1:mk:-1]
                p_lo = phi[i - 2:mk - 1:-1]
                hist1 += np.sum((p_hi - p_lo) * dM[1:i - mk], axis=0)
                hist2 += 0.5 * dt * np.sum((p_hi + p_lo) * dM[1:i - mk], axis=0)

            d2_prev = inv_Om2 * (-5.0 * phi[i - 1] + 4.0 * phi[i - 2] - phi[i - 3]) / (dt ** 2)
            dI1_prev = inv_Om2 * delta_k * (-4.0 * I1_arr[i - 1] + I1_arr[i - 2]) / (2.0 * dt)
            a1 = 1.0 + 1.5 * inv_Om2 * delta_k / dt
            c_phi = 2.0 * inv_Om2 / (dt ** 2) + 1.0 + a1 * dM[0] + 0.5 * dt * delta_k * dM[0]
            c_m = -a1 * (phi[0] - dPhi[0]) + 0.5 * dt * delta_k * dPhi[0]
            rhs_base = -(d2_prev + dI1_prev + a1 * hist1 + delta_k * hist2)

            x_cur = np.clip(2.0 * phi[i - 1] - phi[i - 2], 0.0, 1.0)
            g_prev = None
            r_prev = None
            for _ in range(25):
                g_cur = (rhs_base - c_m * calc_m(x_cur)) / c_phi
                r_cur = g_cur - x_cur
                if np.max(np.abs(r_cur)) < 1e-12:
                    x_cur = g_cur
                    break
                if r_prev is not None:
                    dr = r_cur - r_prev
                    denom = float(np.dot(dr, dr))
                    if denom > 1e-30:
                        beta = float(np.dot(r_cur, dr)) / denom
                        beta = max(-2.0, min(2.0, beta))
                        x_next = (1.0 - beta) * g_cur + beta * g_prev
                    else:
                        x_next = g_cur
                else:
                    x_next = g_cur
                g_prev, r_prev = g_cur, r_cur
                x_cur = x_next
            phi[i] = x_cur
            m[i] = calc_m(phi[i])
            I1_arr[i] = hist1 + dM[0] * phi[i] - (phi[0] - dPhi[0]) * m[i]
            dPhi[i - 1] = 0.5 * (phi[i - 1] + phi[i])
            dM[i - 1] = 0.5 * (m[i - 1] + m[i])
            t_store.append(i * dt)
            phi_store.append(phi[i].copy())
        if np.max(np.abs(phi[2 * H])) < stop_thresh:
            break
    return np.array(t_store), np.array(phi_store), S_k


def extract_tau_and_beta(t, phi_k):
    target = np.exp(-1.0)
    if phi_k[-1] > target:
        return np.inf, np.nan
    idx = np.where(phi_k <= target)[0][0]
    t1, t2 = t[idx - 1], t[idx]
    p1, p2 = phi_k[idx - 1], phi_k[idx]
    tau_e = np.exp(np.log(t1) + (np.log(t2) - np.log(t1)) * (p1 - target) / (p1 - p2))
    if phi_k[-1] < 0.05:
        mask = (phi_k <= 0.65) & (phi_k >= 0.02) & (t > 0.05 * tau_e)
        if np.sum(mask) >= 5:
            try:
                popt, _ = curve_fit(
                    lambda x, A, tau, beta: A * np.exp(-((x / tau) ** beta)),
                    t[mask], phi_k[mask], p0=[0.85, tau_e, 0.9],
                    bounds=([0.1, 1e-3 * tau_e, 0.2], [1.0, 10.0 * tau_e, 1.5]),
                    maxfev=2000,
                )
                return float(tau_e), float(popt[2])
            except Exception:
                return float(tau_e), np.nan
    return float(tau_e), np.nan


def interp_log(pts, phi_q):
    return 10.0 ** np.interp(phi_q, pts[:, 0], np.log10(pts[:, 1]))


def run_parallel(fn, items, max_workers=10):
    nw = min(max_workers, os.cpu_count() or 1, len(items))
    if nw <= 1:
        return [fn(x) for x in items]
    try:
        ex = ProcessPoolExecutor(max_workers=nw)
    except (OSError, PermissionError):
        return [fn(x) for x in items]
    with ex:
        return list(ex.map(fn, items))


# ==============================================================================
# PARALLEL WORKER DISPATCHERS (UNPACKED FOR 10-vCPU LOAD BALANCING)
# ==============================================================================

def _worker_pos_pin_single(task):
    idx, side, sfn_id, phi_val, k, dk, case, K_half = task
    sfn = py_c_and_S if sfn_id == "PY" else vw_c_and_S
    f_end, err, _ = check_hs_halfspace_state(phi_val, k, dk, sfn, K_half, case=case, max_iter=4000)
    return idx, side, f_end, err


def _worker_neg_pin_single(task):
    idx, side, alpha, phi_val, k, dk, L_ell, max_it = task
    f_end, err, _ = check_hs_bivariate_state(phi_val, alpha, k, dk, py_c_and_S, ell_pts=4, L_ell=L_ell, max_iter=max_it)
    return idx, side, f_end, err


def _worker_cav_pin_single(task):
    idx, side, R_ell, phi_val, k, dk = task
    f_end, err, _ = check_hs_3d_cavity_state(phi_val, R_ell, k, dk, py_c_and_S, max_iter=5000)
    return idx, side, f_end, err


def _worker_3d_disordered(task):
    phi_val, seed, k3, dk3, pc3, C3, ik_p3 = task
    L_lat, a_lat, Gamma_ljs, Dsig2_ljs = 8, 1.0, 0.0708, 0.0045
    w_lat = Gamma_ljs / (a_lat ** 2)
    N_sites = L_lat ** 3
    rng = np.random.default_rng(seed)
    s_field = rng.normal(0.0, np.sqrt(Dsig2_ljs / (a_lat ** 3)), size=(L_lat, L_lat, L_lat))
    dphi_flat = ((pc3 / C3) * s_field).reshape(N_sites, 1)
    W0, _, _ = build_mct_weights(k3, dk3, phi_val, py_c_and_S)
    Wp, _, _ = build_mct_weights(k3, dk3, phi_val + 0.002, py_c_and_S)
    Wm, _, _ = build_mct_weights(k3, dk3, phi_val - 0.002, py_c_and_S)
    dW = (Wp - Wm) / 0.004
    W0_T = np.ascontiguousarray(W0.transpose(2, 0, 1).reshape(60, 3600))
    dW_T = np.ascontiguousarray(dW.transpose(2, 0, 1).reshape(60, 3600))
    f = np.ones((L_lat, L_lat, L_lat, 60)) * 0.99
    for _ in range(1000):
        g = ((1.0 - 6.0 * w_lat) * f + w_lat * (
            np.roll(f, 1, 0) + np.roll(f, -1, 0)
            + np.roll(f, 1, 1) + np.roll(f, -1, 1)
            + np.roll(f, 1, 2) + np.roll(f, -1, 2)
        )).reshape(N_sites, 60)
        m0 = np.sum((g @ W0_T).reshape(N_sites, 60, 60) * g[:, None, :], axis=2)
        md = np.sum((g @ dW_T).reshape(N_sites, 60, 60) * g[:, None, :], axis=2)
        m = np.maximum(0.0, m0 + dphi_flat * md).reshape(L_lat, L_lat, L_lat, 60)
        f_new = m / (1.0 + m)
        if np.max(np.abs(f_new - f)) < 1e-8:
            f = f_new
            break
        f = f_new
    f_pk = f[:, :, :, ik_p3]
    p_liq = float(np.mean(phi_val + dphi_flat.ravel() < pc3))
    return phi_val, seed, float(np.mean(f_pk)), float(np.mean(f_pk > 0.1)), p_liq


def _worker_py_phi(task):
    phi, k, dk, ik_star, phi_c_py, f_c_py, fs_crit = task
    ep = ecnle_params(phi, py_c_and_S)
    W_phi, _, S_k = build_mct_weights(k, dk, phi, py_c_and_S)
    pre = (W_phi, S_k)
    if phi < 0.5159:
        tm, pm, _ = solve_brownian_exact_fg(k, dk, phi, np.zeros(len(k)), py_c_and_S, n_block=48, n_dec=34, dt0=1e-4, precomp=pre)
        tau_m, _ = extract_tau_and_beta(tm, pm[:, ik_star])
    else:
        tau_m = np.inf
    if phi <= phi_c_py + 1e-9:
        fs_phi = fs_crit
    else:
        f_coll, ok = solve_glass_fixed_point(W_phi, f0=f_c_py)
        assert ok, f"Glass fixed point failed at phi={phi}"
        fs_phi = solve_self_mct_fs_exact(k, dk, phi, f_coll, py_c_and_S)

    x = k * ep["delta_r"]
    j0 = np.sin(x) / x
    dk_ec = ((1.0 / (ep["tau_ecnle"] * ep["g_cs"])) / S_k) * (1.0 - j0)
    dk_nl = ((1.0 / (ep["tau_local"] * ep["g_cs"])) / S_k) * (1.0 - j0)
    dk_ch = dk_ec / fs_phi
    assert np.all(dk_ec > 0.0) and abs(dk_ec[0] / (k[0] ** 2) - (ep["delta_r"] ** 2 / (6.0 * ep["tau_ecnle"] * ep["g_cs"] * S_k[0]))) / (dk_ec[0] / k[0] ** 2) < 1e-3
    assert np.all(dk_ch > 0.0) and abs(dk_ch[0] / dk_ec[0] - 1.0 / fs_phi[0]) < 1e-12

    tf, pf, _ = solve_brownian_exact_fg(k, dk, phi, dk_ec, py_c_and_S, n_block=48, n_dec=38, dt0=1e-4, precomp=pre)
    tn, pn, _ = solve_brownian_exact_fg(k, dk, phi, dk_nl, py_c_and_S, n_block=48, n_dec=38, dt0=1e-4, precomp=pre)
    tc, pc, _ = solve_brownian_exact_fg(k, dk, phi, dk_ch, py_c_and_S, n_block=48, n_dec=38, dt0=1e-4, precomp=pre)

    tau_f, beta_f = extract_tau_and_beta(tf, pf[:, ik_star])
    tau_n, _ = extract_tau_and_beta(tn, pn[:, ik_star])
    tau_c, beta_c = extract_tau_and_beta(tc, pc[:, ik_star])
    tau_cn = np.nan
    if phi in (0.540, 0.550):
        tcn, pcn, _ = solve_brownian_exact_fg(k, dk, phi, dk_nl / fs_phi, py_c_and_S, n_block=48, n_dec=38, dt0=1e-4, precomp=pre)
        tau_cn, _ = extract_tau_and_beta(tcn, pcn[:, ik_star])

    chi_act = 1.0 - tau_f / tau_m if np.isfinite(tau_m) else 1.0
    chi_el = 1.0 - tau_n / tau_f
    keep_curve = phi in (0.515912, 0.580, 0.585)
    keep_chong_curve = phi in (0.580, 0.585)
    return (
        phi, tau_m, tau_n, tau_f, beta_f, chi_act, chi_el, ep,
        (tf if keep_curve else None), (pf if keep_curve else None),
        tau_c, beta_c, tau_cn, float(fs_phi[ik_star]),
        (tc if keep_chong_curve else None), (pc if keep_chong_curve else None),
    )


def _worker_vw_phi(task):
    phi, k, dk, ik_star = task
    ep = ecnle_params(phi, vw_c_and_S)
    W_phi, _, S_k = build_mct_weights(k, dk, phi, vw_c_and_S)
    pre = (W_phi, S_k)
    if phi in (0.48, 0.51):
        tm, pm, _ = solve_brownian_exact_fg(k, dk, phi, np.zeros(len(k)), vw_c_and_S, n_block=48, n_dec=34, dt0=1e-4, precomp=pre)
        tau_m, _ = extract_tau_and_beta(tm, pm[:, ik_star])
    else:
        tau_m = np.inf if phi >= 0.52515 else np.nan
    x = k * ep["delta_r"]
    j0 = np.sin(x) / x
    dk_ec = ((1.0 / (ep["tau_ecnle"] * ep["g_cs"])) / S_k) * (1.0 - j0)
    tf, pf, _ = solve_brownian_exact_fg(k, dk, phi, dk_ec, vw_c_and_S, n_block=48, n_dec=38, dt0=1e-4, precomp=pre)
    tau_f, beta_f = extract_tau_and_beta(tf, pf[:, ik_star])
    tau_n = np.nan
    if phi in (0.48, 0.51, 0.525155, 0.55, 0.58, 0.60):
        dk_nl = ((1.0 / (ep["tau_local"] * ep["g_cs"])) / S_k) * (1.0 - j0)
        tn, pn, _ = solve_brownian_exact_fg(k, dk, phi, dk_nl, vw_c_and_S, n_block=48, n_dec=38, dt0=1e-4, precomp=pre)
        tau_n, _ = extract_tau_and_beta(tn, pn[:, ik_star])
    return phi, ep, tau_m, tau_n, tau_f, beta_f


def _worker_sens_single(task):
    nm, kind, A, p, k, dk, ik_star = task
    ep = ecnle_params(p, py_c_and_S)
    W_p, _, S_p = build_mct_weights(k, dk, p, py_c_and_S)
    x = k * ep["delta_r"]

    def mk_dk(use_el):
        tau = ep["tau_ecnle"] if use_el else ep["tau_local"]
        if kind == "ce":
            return (A / (tau * ep["g_cs"] * S_p)) * (1.0 - np.sin(x) / x)
        elif kind == "fick":
            return (A / (tau * ep["g_cs"] * S_p)) * ((x ** 2) / 6.0)
        elif kind == "nodg":
            return (A / (tau * ep["g_cs"])) * (1.0 - np.sin(x) / x)
        else:
            return np.full_like(k, A / (tau * ep["g_cs"]))

    tf, pf, _ = solve_brownian_exact_fg(k, dk, p, mk_dk(True), py_c_and_S, n_block=48, n_dec=38, dt0=1e-4, precomp=(W_p, S_p))
    tau_f, beta_f = extract_tau_and_beta(tf, pf[:, ik_star])
    tau_n = np.nan
    if p in (0.540, 0.550):
        tn, pn, _ = solve_brownian_exact_fg(k, dk, p, mk_dk(False), py_c_and_S, n_block=48, n_dec=38, dt0=1e-4, precomp=(W_p, S_p))
        tau_n, _ = extract_tau_and_beta(tn, pn[:, ik_star])
    t06 = t42 = t74 = np.nan
    if p == 0.580:
        t06, _ = extract_tau_and_beta(tf, pf[:, 1])
        t42, _ = extract_tau_and_beta(tf, pf[:, 10])
        t74, _ = extract_tau_and_beta(tf, pf[:, 18])
    return nm, p, tau_f, tau_n, t06, t42, t74, beta_f


def main():
    t_start = time.time()
    print("=" * 84)
    print("VERIFICATION SUITE FOR PC-001851 (Revision 2: Bounded Dichotomy & Chong/ECNLE Audit)")
    print("=" * 84)

    # --------------------------------------------------------------------------
    # SECTION 1: MICROSCOPIC STRUCTURE FACTORS & IDEAL MCT CRITICAL MANIFOLD
    # --------------------------------------------------------------------------
    print("\n[SECTION 1] 3D Hard-Sphere Structure Factors & Ideal MCT Critical Manifold (M=100, dk=0.4)")
    phi_chk = 0.515912
    l1 = (1.0 + 2.0 * phi_chk) ** 2 / (1.0 - phi_chk) ** 4
    l2 = -(1.0 + 0.5 * phi_chk) ** 2 / (1.0 - phi_chk) ** 4
    for kv in [0.001, 1.0, 7.0, 20.0]:
        ca, _ = py_c_and_S(np.array([kv]), phi_chk)
        cn, _ = quad(lambda r: (4.0 * np.pi / kv) * r * np.sin(kv * r) * (-l1 - 6.0 * phi_chk * l2 * r - 0.5 * phi_chk * l1 * r ** 3), 0.0, 1.0)
        assert abs(ca[0] - cn) < 1e-12, f"PY c(k) quadrature error at k={kv}"
    print("  PY c(k) verified to < 1e-12 against direct numerical quadrature.")

    res_py = find_critical_point_newton(M=100, dk=0.4, phi_init=0.520, structure_fn=py_c_and_S)
    res_vw = find_critical_point_newton(M=100, dk=0.4, phi_init=0.530, structure_fn=vw_c_and_S)
    rs_py = solve_self_mct_rs(res_py["k"], res_py["dk"], res_py["phi_c"], res_py["f_c"], py_c_and_S)
    fs_crit_py = solve_self_mct_fs_exact(res_py["k"], res_py["dk"], res_py["phi_c"], res_py["f_c"], py_c_and_S)
    assert abs(fs_crit_py[0] - np.exp(-(res_py["k"][0] ** 2) * (rs_py ** 2))) < 5e-6

    print(f"  [PY] phi_c = {res_py['phi_c']:.8f}, E0 = {res_py['E0']:.10f}, lam = {res_py['lam']:.6f}, "
          f"a = {res_py['a']:.4f}, b = {res_py['b']:.4f}, gamma = {res_py['gamma']:.4f}, C_sep = {res_py['C_sep']:.4f}, r_s = {rs_py:.5f}")
    print(f"  [VW] phi_c = {res_vw['phi_c']:.8f}, E0 = {res_vw['E0']:.10f}, lam = {res_vw['lam']:.6f}, "
          f"a = {res_vw['a']:.4f}, b = {res_vw['b']:.4f}, gamma = {res_vw['gamma']:.4f}, C_sep = {res_vw['C_sep']:.4f}")

    assert abs(res_py["phi_c"] - 0.51591213) < 1e-6
    assert abs(res_py["E0"] - 1.0) < 1e-11
    assert abs(res_py["lam"] - 0.735202) < 1e-4
    assert abs(res_py["C_sep"] - 1.5432) < 1e-3
    assert abs(rs_py - 0.07460) < 2e-4
    assert abs(res_vw["phi_c"] - 0.52515463) < 1e-6
    assert abs(res_vw["E0"] - 1.0) < 1e-11
    assert abs(res_vw["lam"] - 0.761616) < 1e-4

    # --------------------------------------------------------------------------
    # SECTION 2: POSTULATED BOUNDED MONOTONE SPATIALLY COUPLED MCT (FULL alpha in [-1, 1])
    # --------------------------------------------------------------------------
    print("\n[SECTION 2] Postulated Bounded Spatially Coupled Monotone MCT (Quenched Disorder, t -> inf)")

    def f_plus_F2(v):
        return 0.5 * (1.0 + np.sqrt(1.0 - 4.0 / v))

    # 2A: Exact gradient-ODE coexistence I_alpha(v) = 0 on (-0.5, 1] vs exact continuum bivariate Gaussian K_alpha
    print("  2A. F2 Gradient ODE (converges iff alpha > -0.5) vs Nonlocal Bivariate Gaussian K_alpha (pins iff p_++ > 0):")
    v_ode_map = {}
    for alpha in [1.0, 0.5, 0.0, -0.25, -0.45]:
        p_sub = 2.0 * alpha + 1.0
        inv_p = 1.0 / p_sub
        vc = brentq(
            lambda v: quad(
                lambda u: (1.0 / (1.0 - u ** inv_p) - v * (u ** inv_p)) / p_sub,
                0.0, f_plus_F2(v) ** p_sub, limit=200,
            )[0],
            4.0001, 40.0,
        )
        v_ode_map[alpha] = vc
    vc_case3_ode = brentq(lambda v: quad(lambda f: np.sqrt(f / (v * (1.0 - f))) - f, 0.0, f_plus_F2(v))[0], 4.0001, 6.0)
    assert abs(v_ode_map[1.0] - 4.20511715) < 1e-6
    assert abs(v_ode_map[0.5] - 4.36733022) < 1e-6
    assert abs(v_ode_map[0.0] - 4.91081496) < 1e-6
    assert abs(vc_case3_ode - 4.73089889) < 1e-6

    f2_biv_targets = [
        (1.00, 4.20425, 0.005), (0.50, 4.36581, 0.005), (0.00, 4.72787, 0.005),
        (-0.25, 5.09381, 0.010), (-0.50, 5.78390, 0.020), (-0.75, 7.52234, 0.050), (-0.90, 11.24487, 0.100),
    ]
    for alpha, v_est, eps_v in f2_biv_targets:
        p_pp = 0.25 + np.arcsin(alpha) / (2.0 * np.pi)
        ub = 4.0 / p_pp
        ok_lo, f_lo, n_lo = check_f2_bivariate(v_est - eps_v, alpha, ell_pts=8, L_ell=14, max_iter=15000)
        ok_hi, f_hi, n_hi = check_f2_bivariate(v_est + eps_v, alpha, ell_pts=8, L_ell=14, max_iter=15000)
        assert (not ok_lo) and ok_hi and n_lo < 15000 and n_hi < 15000 and v_est < ub, f"F2 biv cert failed at alpha={alpha}"
        ok_ub, _, _ = check_f2_bivariate(ub + 0.05, alpha, ell_pts=8, L_ell=14, max_iter=2000)
        assert ok_ub
        ode_str = f"{v_ode_map[alpha]:8.5f}" if alpha in v_ode_map else "diverges"
        print(f"    alpha={alpha:+5.2f}: p_++={p_pp:.4f}, 4/p_++={ub:6.2f}, v_coex_ODE={ode_str}, v_pin_Gauss={v_est:.5f} +/- {eps_v:.3f} (f_hi={f_hi:.4f})")
    print(f"    alpha=-0.45: exact ODE root v_coex_ODE = {v_ode_map[-0.45]:.5f} (diverges as 1/(2*alpha+1) -> inf at alpha -> -0.5+)")
    print(f"    Case 3 ODE (M = v(f + D f'')^2): v_coex = {vc_case3_ode:.8f} (+{(vc_case3_ode / 4.0 - 1.0) * 100:.3f}%)")

    # 2B: Exact alpha = -1 (v = -u) total-melting counterexample (lattice + continuum Gaussian)
    print("  2B. Exact alpha = -1 (v = -u, p_++ = 0) Total-Melting Counterexample:")
    for v_lat in [5.0, 20.0, 1000.0]:
        fl = np.ones(25)
        fl[0] = 0.0
        for _ in range(30):
            ml = np.zeros(25)
            ml[1:-1] = v_lat * fl[:-2] * fl[2:]
            ml[-1] = v_lat * fl[-2] * fl[-1]
            fl = ml / (1.0 + ml)
        assert np.max(fl) == 0.0
    print("    1D lattice (M_i = v f_{i-1} f_{i+1}, f_0=0): exact total melting (f_i == 0) verified at v = 5, 20, 1000.")

    for v_g in [4.3, 5.0, 10.0, 20.0, 50.0]:
        ok_m, f_end, _ = check_f2_bivariate(v_g, -1.0, ell_pts=8, L_ell=14, max_iter=5000)
        assert (not ok_m) and f_end < 1e-3
    for ep_g in [4, 8, 16]:
        v_th = 4.0 * np.sqrt(2.0 * np.pi) * ep_g
        ok_lo, _, _ = check_f2_bivariate(0.95 * v_th, -1.0, ell_pts=ep_g, L_ell=6, max_iter=6000)
        ok_hi, _, _ = check_f2_bivariate(1.03 * v_th, -1.0, ell_pts=ep_g, L_ell=6, max_iter=1000)
        assert (not ok_lo) and ok_hi, f"Grid threshold check failed at ell/dx={ep_g}"
    print("    Gaussian alpha=-1 (v=-u, ell/dx=8): total melting verified for v = 4.3, 5, 10, 20, 50;")
    print("    exact discrete-grid self-term threshold 4/k_0(dx) = 4*sqrt(2*pi)*ell/dx verified at ell/dx=4 (40.11), 8 (80.21), 16 (160.42) -> inf.")

    # 2C: Direct time-dependent spatial F2 front propagation up to t ~ 10^9
    t_melt, phi_melt = solve_td_spatial_F2(4.30, N=40, D_lat=0.25, n_block=48, n_dec=30, dt0=0.01)
    t_pin, phi_pin = solve_td_spatial_F2(4.75, N=40, D_lat=0.25, n_block=48, n_dec=30, dt0=0.01)
    print(f"  2C. Time-dep spatial F2 (t={t_melt:.2e}): v=4.30 < v_pin => phi(x=5)={phi_melt[5]:.5f} (MELTED); "
          f"v=4.75 > v_pin => phi(x=1)={phi_pin[1]:.5f}, phi(x=5)={phi_pin[5]:.5f}, f+={f_plus_F2(4.75):.5f} (PINNED)")
    assert phi_melt[5] < 1e-4 and phi_pin[1] > 0.12 and phi_pin[5] > 0.69

    # 2D: Non-monotonicity / Bochner violation witness for microscopic inhomogeneous HS MCT (arXiv:2512.13092 Eq. 597)
    def vtilde_hs(k_vec, p_vec, r_vec, phi_v):
        k2 = np.dot(k_vec, k_vec)
        cp, _ = py_c_and_S(np.array([np.linalg.norm(p_vec)]), phi_v)
        cr, _ = py_c_and_S(np.array([np.linalg.norm(r_vec)]), phi_v)
        return float((np.dot(k_vec, p_vec) * cp[0] + np.dot(k_vec, r_vec) * cr[0]) / k2)

    kb1, pb1, q1 = np.array([0.0, 0.0, 5.0]), np.array([0.0, 0.0, 5.5]), np.array([0.0, 0.0, 2.0])
    vp1 = vtilde_hs(kb1 + 0.5 * q1, pb1 + 0.5 * q1, kb1 - pb1, res_py["phi_c"])
    vm1 = vtilde_hs(kb1 - 0.5 * q1, pb1 - 0.5 * q1, kb1 - pb1, res_py["phi_c"])
    kb2, pb2, q2 = np.array([0.0, 0.0, 7.0]), np.array([0.0, 0.0, 6.0]), np.array([0.0, 0.0, 3.0])
    v02 = vtilde_hs(kb2, pb2, kb2 - pb2, res_py["phi_c"])
    vp2 = vtilde_hs(kb2 + 0.5 * q2, pb2 + 0.5 * q2, kb2 - pb2, res_py["phi_c"])
    vm2 = vtilde_hs(kb2 - 0.5 * q2, pb2 - 0.5 * q2, kb2 - pb2, res_py["phi_c"])
    boch_ratio = abs(vp2 * vm2) / (v02 ** 2)
    assert vp1 * vm1 < -30.0 and boch_ratio > 1.50
    print("  2D. Microscopic inhomogeneous HS MCT vertex (arXiv:2512.13092 Eq. 597) non-monotonicity witnesses:")
    print(f"      Sign flip: k=(0,0,5), p=(0,0,5.5), q1=(0,0,2) => v+*v- = {vp1 * vm1:+.4f} < 0")
    print(f"      Bochner violation: k=(0,0,7), p=(0,0,6), q1=(0,0,3) => |W(q1,0)|/W(0,0) = {boch_ratio:.4f} > 1 (K not >= 0)")

    # 2E: Full M=100 3D PY & VW continuum half-space pinning certificates across alpha in [-1, 1]
    K_half = build_halfspace_gaussian_matrix(ell_pts=4, L_ell=18)
    Delta_sig_LJS = np.sqrt(0.0045)
    eps_cert = 5.0e-4
    pos_specs = [
        ("PY", "PY", res_py["k"], res_py["dk"], res_py["phi_c"], res_py["C_sep"], 2, "alpha=1 (K*M[f])", 0.518688, eps_cert),
        ("PY", "PY", res_py["k"], res_py["dk"], res_py["phi_c"], res_py["C_sep"], 1, "alpha=0.5 (blend)", 0.520944, eps_cert),
        ("PY", "PY", res_py["k"], res_py["dk"], res_py["phi_c"], res_py["C_sep"], 3, "alpha=0 (M[K*f])", 0.526630, eps_cert),
        ("VW", "VW", res_vw["k"], res_vw["dk"], res_vw["phi_c"], res_vw["C_sep"], 2, "alpha=1 (K*M[f])", 0.527878, eps_cert),
        ("VW", "VW", res_vw["k"], res_vw["dk"], res_vw["phi_c"], res_vw["C_sep"], 1, "alpha=0.5 (blend)", 0.530139, eps_cert),
        ("VW", "VW", res_vw["k"], res_vw["dk"], res_vw["phi_c"], res_vw["C_sep"], 3, "alpha=0 (M[K*f])", 0.535908, eps_cert),
    ]
    pos_single_tasks = []
    for idx, (_, sfn_id, kv, dkv, _, _, case, _, p_est, ec) in enumerate(pos_specs):
        pos_single_tasks.append((idx, "lo", sfn_id, p_est - ec, kv, dkv, case, K_half))
        pos_single_tasks.append((idx, "hi", sfn_id, p_est + ec, kv, dkv, case, K_half))
    pos_res = {(idx, side): (f_end, err) for idx, side, f_end, err in run_parallel(_worker_pos_pin_single, pos_single_tasks, max_workers=10)}

    print(f"  2E. Full M=100 Continuum Half-Space Pinning Certificates (LJS 2026 Delta_sigma = {Delta_sig_LJS:.5f}):")
    for idx, (name, _, _, _, phi_c_v, C_sep_v, _, label, p_est, ec) in enumerate(pos_specs):
        f_lo, _ = pos_res[(idx, "lo")]
        f_hi, err_hi = pos_res[(idx, "hi")]
        assert f_lo < 1e-3 and f_hi > 0.7 and err_hi < 1e-8
        dphi = p_est - phi_c_v
        sig_pin = C_sep_v * dphi / phi_c_v
        ratio = sig_pin / Delta_sig_LJS
        print(f"    [{name}] {label:18s}: phi_pin = {p_est:.6f} +/- {ec:.4f} "
              f"(Delta_phi={dphi:.6f}, +{dphi / phi_c_v * 100:.3f}%, sigma_pin={sig_pin:.5f}, sigma_pin/Delta_sigma={ratio:.3f})")
        assert ratio < 0.50

    print("    [PY] Bivariate Gaussian K_alpha Negative-alpha Certificates (M=100, dk=0.4, ell/dx=4, L=14):")
    neg_specs = [
        (0.50, 0.521180, 0.001),
        (-0.25, 0.532555, 0.001),
        (-0.50, 0.543320, 0.001),
        (-0.75, 0.565867, 0.002),
        (-0.90, 0.595117, 0.003),
    ]
    neg_single_tasks = []
    for idx, (alpha, p_est, eps_n) in enumerate(neg_specs):
        neg_single_tasks.append((idx, "lo", alpha, p_est - eps_n, res_py["k"], res_py["dk"], 14, 3000))
        neg_single_tasks.append((idx, "hi", alpha, p_est + eps_n, res_py["k"], res_py["dk"], 14, 3000))
    for j_m, pv in enumerate([0.55, 0.60, 0.65]):
        neg_single_tasks.append((100 + j_m, "melt", -1.0, pv, res_py["k"], res_py["dk"], 10, 500))
    neg_res = {(idx, side): (f_end, err) for idx, side, f_end, err in run_parallel(_worker_neg_pin_single, neg_single_tasks, max_workers=10)}

    for idx, (alpha, p_est, eps_n) in enumerate(neg_specs):
        f_lo, _ = neg_res[(idx, "lo")]
        f_hi, err_hi = neg_res[(idx, "hi")]
        assert f_lo < 1e-3 and f_hi > 0.7 and err_hi < 1e-7, f"PY biv alpha={alpha} failed: f_lo={f_lo}, f_hi={f_hi}, err_hi={err_hi}"
        dphi = p_est - res_py["phi_c"]
        sig_pin = res_py["C_sep"] * dphi / res_py["phi_c"]
        p_pp = 0.25 + np.arcsin(alpha) / (2.0 * np.pi)
        print(f"    [PY] biv alpha={alpha:+5.2f} (p_++={p_pp:.4f}): phi_pin = {p_est:.6f} +/- {eps_n:.4f} "
              f"(+{dphi / res_py['phi_c'] * 100:5.2f}%, sigma_pin={sig_pin:.5f}, sigma_pin/Delta_sigma={sig_pin / Delta_sig_LJS:.3f})")
    for j_m in range(3):
        fm, _ = neg_res[(100 + j_m, "melt")]
        assert fm < 1e-3
    print("    [PY] biv alpha=-1.00 (p_++=0.0000): TOTAL MELTING verified at phi = 0.55, 0.60, 0.65 (f_end < 1e-3).")

    # 2F: 3D Spherical Liquid Cavity Pinning & Gibbs-Thomson 1/R Law (PY, M=80, dk=0.5, Case 3)
    res_py80 = find_critical_point_newton(M=80, dk=0.5, phi_init=0.520, structure_fn=py_c_and_S)
    cav_specs = [
        (R_ell, p_est, (4.0e-4 if R_ell >= 2.0 else 4.0e-5))
        for R_ell, p_est in [(1.0, 0.516797), (2.0, 0.517559), (4.0, 0.519609), (8.0, 0.522110), (16.0, 0.524177), (64.0, 0.526232)]
    ]
    cav_single_tasks = []
    for idx, (R_ell, p_est, eps_c) in enumerate(cav_specs):
        cav_single_tasks.append((idx, "lo", R_ell, p_est - eps_c, res_py80["k"], res_py80["dk"]))
        cav_single_tasks.append((idx, "hi", R_ell, p_est + eps_c, res_py80["k"], res_py80["dk"]))
    cav_res = {(idx, side): (f_end, err) for idx, side, f_end, err in run_parallel(_worker_cav_pin_single, cav_single_tasks, max_workers=10)}

    print(f"  2F. 3D Spherical Liquid Cavity Pinning Certificates (PY, M=80, dk=0.5, phi_c={res_py80['phi_c']:.6f}, Case 3):")
    phi_pin_1d_80 = 0.52695
    prev_p = res_py80["phi_c"]
    for idx, (R_ell, p_est, eps_c) in enumerate(cav_specs):
        f_lo, _ = cav_res[(idx, "lo")]
        f_hi, err_hi = cav_res[(idx, "hi")]
        assert f_lo < 1e-3 and f_hi > 0.6 and err_hi < 1e-8 and p_est > prev_p
        prev_p = p_est
        print(f"    R/ell = {R_ell:5.1f}: phi_pin^(3D) = {p_est:.6f} +/- {eps_c:.5f} "
              f"(Delta_phi = {p_est - res_py80['phi_c']:.6f}, R*(phi_1D - phi_3D) = {R_ell * (phi_pin_1d_80 - p_est):.4f})")

    # 2G: Direct Full-k 3D Quenched-Disorder Bounded PY HS (L=8, M=60, 30,720 modes, Case 3)
    print("  2G. Direct Full-k 3D Quenched-Disorder Bounded PY HS (L=8, M=60, Gamma=0.0708, Delta_sigma^2=0.0045, Case 3):")
    res_3d = find_critical_point_newton(M=60, dk=0.65, phi_init=0.525, structure_fn=py_c_and_S)
    k3, dk3, pc3, C3 = res_3d["k"], res_3d["dk"], res_3d["phi_c"], res_3d["C_sep"]
    ik_p3 = int(np.argmin(np.abs(k3 - 7.0)))
    dis_tasks = [
        (0.516, 123, k3, dk3, pc3, C3, ik_p3),
        (0.520, 123, k3, dk3, pc3, C3, ik_p3),
        (0.525, 123, k3, dk3, pc3, C3, ik_p3),
        (0.535, 123, k3, dk3, pc3, C3, ik_p3),
        (0.526, 456, k3, dk3, pc3, C3, ik_p3),
        (0.526, 789, k3, dk3, pc3, C3, ik_p3),
    ]
    for phi_v, sd, mf, fa, pl in run_parallel(_worker_3d_disordered, dis_tasks, max_workers=6):
        if sd == 123:
            print(f"    seed={sd}, phi={phi_v:.4f} (phi_c={pc3:.5f}, p_loc_liq={pl:.3f}): <f(k*, inf)>={mf:.5f}, frac_arrest={fa:.4f}")
            assert (mf < 1e-4) if phi_v <= 0.520 else (mf > 0.85 and fa == 1.0)
        else:
            print(f"    seed={sd}, phi={phi_v:.4f} (p_loc_liq={pl:.3f}): <f(k*, inf)>={mf:.5f}, frac_arrest={fa:.4f}")
            assert mf > 0.85 and fa == 1.0

    # --------------------------------------------------------------------------
    # SECTION 3: PHENOMENOLOGICAL CONSERVED MCT + ECNLE CLOSURE, CHONG 1/f_k^s, BENCHMARK & SENSITIVITY
    # --------------------------------------------------------------------------
    print("\n[SECTION 3] Phenomenological Conserved Collective MCT + ECNLE Closure, Chong 1/f_k^s & Benchmarks")

    def find_nle_onset(sfn):
        def fmax(phi):
            rho = 6.0 * phi / np.pi
            ck, Sk = sfn(K_FINE, phi)
            rs = np.linspace(0.01, 0.8, 400)
            arg = -(K_FINE[None, :] ** 2) * (rs[:, None] ** 2) * (1.0 + 1.0 / Sk[None, :]) / 6.0
            I4 = DK_FINE * np.sum((K_FINE[None, :] ** 4) * (ck[None, :] ** 2) * Sk[None, :] * np.exp(arg), axis=1)
            return np.max((rho / (18.0 * np.pi ** 2)) * (rs ** 2) * I4) - 1.0
        return brentq(fmax, 0.38, 0.50)

    phi_nle_py = find_nle_onset(py_c_and_S)
    phi_nle_vw = find_nle_onset(vw_c_and_S)
    print(f"  3A. Microscopic NLE barrier onset: phi_c^NLE(PY) = {phi_nle_py:.5f}, phi_c^NLE(VW) = {phi_nle_vw:.5f}")
    assert abs(phi_nle_py - 0.43154) < 2e-4 and abs(phi_nle_vw - 0.43825) < 2e-4

    k, dk = res_py["k"], res_py["dk"]
    ik_star = int(np.argmin(np.abs(k - 7.0)))
    ik_74 = int(np.argmin(np.abs(k - 7.4)))

    phi_table = [0.44, 0.46, 0.48, 0.49, 0.50, 0.510, 0.515912, 0.525, 0.540, 0.550, 0.560, 0.570, 0.580, 0.585, 0.590, 0.595, 0.600]
    print("\n  [PY] Baseline MCT+ECNLE (no 1/f_k^s) vs Chong (2008, Eq. 14-15) 1/f_k^s Crossover Table (M=100, dk=0.4, k*=7.00):")
    print(f"  {'phi':>8s} | {'F_B':>6s} {'F_el':>6s} {'dr':>6s} | {'tau_MCT':>9s} {'tau_NLE':>9s} {'tau_full':>9s} {'beta_K':>6s} | {'chi_act':>7s} {'chi_el':>7s} | {'fs(k*)':>6s} {'tau_Chfs':>9s} {'Ch/base':>7s}")
    py_records = {}
    chong_records = {}
    for (
        phi, tau_m, tau_n, tau_f, beta_f, chi_act, chi_el, ep, tf, pf,
        tau_c, beta_c, tau_cn, fs_kstar, tc, pc
    ) in run_parallel(
        _worker_py_phi, [(p, k, dk, ik_star, res_py["phi_c"], res_py["f_c"], fs_crit_py) for p in phi_table], max_workers=10
    ):
        py_records[phi] = (tau_m, tau_n, tau_f, beta_f, chi_act, chi_el, ep, tf, pf)
        chong_records[phi] = (tau_c, beta_c, tau_cn, fs_kstar, tc, pc)
        print(f"  {phi:8.5f} | {ep['F_B']:6.3f} {ep['F_el']:6.3f} {ep['delta_r']:6.4f} | "
              f"{tau_m:9.2e} {tau_n:9.2e} {tau_f:9.2e} {beta_f:6.3f} | {chi_act:7.4f} {chi_el:7.4f} | "
              f"{fs_kstar:6.4f} {tau_c:9.2e} {tau_c/tau_f:7.4f}")

    assert py_records[0.48][4] < 0.50 < py_records[0.49][4]
    assert 4.5 < py_records[0.515912][2] < 6.0
    assert py_records[0.540][5] < 0.50 < py_records[0.550][5]
    assert py_records[0.580][5] > 0.90 and py_records[0.600][5] > 0.99
    assert 0.60 < chong_records[0.515912][0] / py_records[0.515912][2] < 0.70
    assert 0.94 < chong_records[0.580][0] / py_records[0.580][2] < 0.97

    phi_fit_pts = np.array([0.510, 0.515912, 0.525, 0.540, 0.550, 0.560, 0.570])
    tau_fit_pts = np.array([py_records[p][2] for p in phi_fit_pts])
    y_rect = tau_fit_pts ** (-1.0 / res_py["gamma"])
    slope, intercept = np.polyfit(phi_fit_pts, y_rect, 1)
    phi_c_app = -intercept / slope
    r2_rect = 1.0 - np.sum((y_rect - (slope * phi_fit_pts + intercept)) ** 2) / np.sum((y_rect - np.mean(y_rect)) ** 2)
    tau_fit_ch = np.array([chong_records[p][0] for p in phi_fit_pts])
    y_rect_ch = tau_fit_ch ** (-1.0 / res_py["gamma"])
    sl_ch, ic_ch = np.polyfit(phi_fit_pts, y_rect_ch, 1)
    phi_c_app_ch = -ic_ch / sl_ch
    r2_rect_ch = 1.0 - np.sum((y_rect_ch - (sl_ch * phi_fit_pts + ic_ch)) ** 2) / np.sum((y_rect_ch - np.mean(y_rect_ch)) ** 2)
    print(f"\n  Rectified apparent MCT extrapolation (gamma=2.4631, phi in [0.51, 0.57]):")
    print(f"    Base (no 1/f_k^s): phi_c^app = {phi_c_app:.4f} (R^2 = {r2_rect:.5f}) | Chong 1/f_k^s: phi_c^app = {phi_c_app_ch:.4f} (R^2 = {r2_rect_ch:.5f})")
    assert 0.565 < phi_c_app < 0.580 and r2_rect > 0.95
    assert 0.565 < phi_c_app_ch < 0.580 and r2_rect_ch > 0.94

    # Verlet-Weis crossover table
    print("\n  [VW] Verlet-Weis Crossover Check (M=100, dk=0.4, k*=7.00):")
    print(f"  {'phi':>8s} | {'F_B':>6s} {'F_el':>6s} | {'tau_MCT':>9s} {'tau_NLE':>9s} {'tau_full':>9s} {'beta_K':>6s} | {'chi_act':>7s} {'chi_el':>7s}")
    vw_phis = [0.48, 0.50, 0.51, 0.525155, 0.54, 0.55, 0.56, 0.57, 0.58, 0.585, 0.59, 0.595, 0.60]
    vw_records = {}
    for phi, ep, tau_m, tau_n, tau_f, beta_f in run_parallel(
        _worker_vw_phi, [(p, k, dk, ik_star) for p in vw_phis], max_workers=10
    ):
        if phi in (0.48, 0.51, 0.525155, 0.55, 0.58, 0.60):
            chi_act = 1.0 - tau_f / tau_m if np.isfinite(tau_m) else 1.0
            chi_el = 1.0 - tau_n / tau_f
            print(f"  {phi:8.5f} | {ep['F_B']:6.3f} {ep['F_el']:6.3f} | "
                  f"{tau_m:9.2e} {tau_n:9.2e} {tau_f:9.2e} {beta_f:6.3f} | {chi_act:7.4f} {chi_el:7.4f}")
            if phi == 0.58:
                assert chi_el > 0.89
        vw_records[phi] = tau_f

    # 3B: Quantitative Comparison Against Published Hard-Sphere Data (incl. Chong 1/f_k^s variant)
    print("\n  3B. Quantitative Benchmark Against Published Hard-Sphere Data (Brambilla 2009, Weysser 2010, MS-ECNLE 2014):")
    phi_bench = np.array([0.50, 0.51, 0.525, 0.54, 0.55, 0.56, 0.57, 0.58, 0.585, 0.59, 0.595])
    py_t_all = np.array([py_records[p][2] for p in phi_table])
    ch_t_all = np.array([chong_records[p][0] for p in phi_table])
    ms_t_all = np.array([py_records[p][6]["tau_ms_ecnle"] for p in phi_table])
    vw_t_all = np.array([vw_records[p] for p in vw_phis])

    tau_exp_50 = interp_log(BRAMBILLA_EXP, 0.50)
    tau_mc_50 = interp_log(BRAMBILLA_MC, 0.50)
    tau_wey_50 = interp_log(WEYSSER_TAU, 0.50)

    print(f"    {'phi':>6s} | {'PY_base':>9s} {'PY_Chfs':>9s} {'VW_base':>9s} {'MS_ECNLE':>9s} | {'Bramb_Exp':>9s} {'Bramb_MC':>9s} {'Weysser':>9s} | {'PY/Exp':>6s} {'Ch/Exp':>6s}")
    for p in phi_bench:
        g_py = 10.0 ** (np.interp(p, phi_table, np.log10(py_t_all)) - np.log10(py_records[0.50][2]))
        g_ch = 10.0 ** (np.interp(p, phi_table, np.log10(ch_t_all)) - np.log10(chong_records[0.50][0]))
        g_vw = 10.0 ** (np.interp(p, vw_phis, np.log10(vw_t_all)) - np.log10(vw_records[0.50]))
        g_ms = 10.0 ** (np.interp(p, phi_table, np.log10(ms_t_all)) - np.log10(py_records[0.50][6]["tau_ms_ecnle"]))
        g_exp = interp_log(BRAMBILLA_EXP, p) / tau_exp_50
        g_mc = interp_log(BRAMBILLA_MC, p) / tau_mc_50
        g_wey = interp_log(WEYSSER_TAU, p) / tau_wey_50 if p <= 0.5855 else np.nan
        w_str = f"{g_wey:9.2e}" if np.isfinite(g_wey) else f"{'---':>9s}"
        print(f"    {p:6.3f} | {g_py:9.2e} {g_ch:9.2e} {g_vw:9.2e} {g_ms:9.2e} | {g_exp:9.2e} {g_mc:9.2e} {w_str} | {g_py/g_exp:6.2f} {g_ch/g_exp:6.2f}")

    phis_ev = np.linspace(0.50, 0.595, 20)
    log_exp_ev = np.log10(interp_log(BRAMBILLA_EXP, phis_ev) / tau_exp_50)
    log_mc_ev = np.log10(interp_log(BRAMBILLA_MC, phis_ev) / tau_mc_50)
    print("    Log10 RMS errors on phi in [0.50, 0.595] (unshifted vs optimal linear shift phi_model = phi_data - dphi):")
    for lbl, p_arr, t_arr in [("PY MCT+ECNLE (base)", np.array(phi_table), py_t_all),
                              ("PY MCT+ECNLE (1/fs)", np.array(phi_table), ch_t_all),
                              ("VW MCT+ECNLE (base)", np.array(vw_phis), vw_t_all),
                              ("Pure MS-ECNLE (PY)", np.array(phi_table), ms_t_all)]:
        log0 = np.interp(phis_ev, p_arr, np.log10(t_arr)) - np.interp(0.50, p_arr, np.log10(t_arr))
        rms0_e = float(np.sqrt(np.mean((log0 - log_exp_ev) ** 2)))
        rms0_m = float(np.sqrt(np.mean((log0 - log_mc_ev) ** 2)))
        best_e, dp_e, best_m, dp_m = 1e9, 0.0, 1e9, 0.0
        for dp in np.linspace(-0.01, 0.035, 91):
            logs = np.interp(phis_ev - dp, p_arr, np.log10(t_arr)) - np.interp(0.50 - dp, p_arr, np.log10(t_arr))
            re_v = float(np.sqrt(np.mean((logs - log_exp_ev) ** 2)))
            rm_v = float(np.sqrt(np.mean((logs - log_mc_ev) ** 2)))
            if re_v < best_e: best_e, dp_e = re_v, dp
            if rm_v < best_m: best_m, dp_m = rm_v, dp
        print(f"      {lbl:19s}: unshifted RMS vs Exp={rms0_e:.3f} dec, MC={rms0_m:.3f} dec | "
              f"shifted vs Exp: dphi={dp_e:+.4f} (RMS={best_e:.3f}), MC: dphi={dp_m:+.4f} (RMS={best_m:.3f})")
        if lbl == "Pure MS-ECNLE (PY)":
            assert rms0_e < 0.28 and rms0_m < 0.22
        if lbl == "PY MCT+ECNLE (base)":
            assert 0.80 < rms0_e < 0.95 and 0.45 < best_e < 0.60
        if lbl == "PY MCT+ECNLE (1/fs)":
            assert 0.85 < rms0_e < 1.05 and 0.45 < best_e < 0.56

    st_py = py_records[0.595][2] / py_records[0.580][2]
    st_ch = chong_records[0.595][0] / chong_records[0.580][0]
    st_vw = vw_records[0.595] / vw_records[0.580]
    st_ms = py_records[0.595][6]["tau_ms_ecnle"] / py_records[0.580][6]["tau_ms_ecnle"]
    st_exp = interp_log(BRAMBILLA_EXP, 0.595) / interp_log(BRAMBILLA_EXP, 0.580)
    st_mc = interp_log(BRAMBILLA_MC, 0.595) / interp_log(BRAMBILLA_MC, 0.580)
    print(f"    High-phi steepness tau(0.595)/tau(0.580): PY_base={st_py:.1f}x, PY_1/fs={st_ch:.1f}x, VW={st_vw:.1f}x, MS-ECNLE={st_ms:.1f}x vs Brambilla Exp={st_exp:.0f}x, MC={st_mc:.0f}x")
    assert st_py < st_ch < st_mc < st_exp

    # Collective F(k_p, t/tau_{1/e}) shape & wavenumber dispersion comparison vs Weysser et al. (2010) at phi=0.585
    u_w = WEYSSER_FKT_585[:, 0]
    f_w = WEYSSER_FKT_585[:, 1]
    W512, _, S512 = build_mct_weights(k, dk, 0.512, py_c_and_S)
    t512, p512, _ = solve_brownian_exact_fg(k, dk, 0.512, np.zeros(100), py_c_and_S, n_block=48, n_dec=34, dt0=1e-4, precomp=(W512, S512))
    tau_id, b_id = extract_tau_and_beta(t512, p512[:, ik_74])
    f_id_u = np.interp(np.log10(u_w * tau_id), np.log10(t512[1:]), p512[1:, ik_74])

    tf_516, pf_516 = py_records[0.515912][7], py_records[0.515912][8]
    tau_516_74, b_516_74 = extract_tau_and_beta(tf_516, pf_516[:, ik_74])
    f_516_u = np.interp(np.log10(u_w * tau_516_74), np.log10(tf_516[1:]), pf_516[1:, ik_74])

    tf_585, pf_585 = py_records[0.585][7], py_records[0.585][8]
    tau_585_74, b_585_74 = extract_tau_and_beta(tf_585, pf_585[:, ik_74])
    f_585_u = np.interp(np.log10(u_w * tau_585_74), np.log10(tf_585[1:]), pf_585[1:, ik_74])

    tc_585, pc_585 = chong_records[0.585][4], chong_records[0.585][5]
    tau_c585_74, b_c585_74 = extract_tau_and_beta(tc_585, pc_585[:, ik_74])
    f_c585_u = np.interp(np.log10(u_w * tau_c585_74), np.log10(tc_585[1:]), pc_585[1:, ik_74])

    mask_a = (u_w >= 0.1) & (u_w <= 3.0)
    rms_f_id = float(np.sqrt(np.mean((f_id_u[mask_a] - f_w[mask_a]) ** 2)))
    rms_f_516 = float(np.sqrt(np.mean((f_516_u[mask_a] - f_w[mask_a]) ** 2)))
    rms_f_585 = float(np.sqrt(np.mean((f_585_u[mask_a] - f_w[mask_a]) ** 2)))
    rms_f_c585 = float(np.sqrt(np.mean((f_c585_u[mask_a] - f_w[mask_a]) ** 2)))
    print("    Collective F(k_p=7.4, t/tau_1/e) vs Weysser (phi=0.585, beta_K=0.638) RMS on t/tau in [0.1, 3.0]:")
    print(f"      Ideal PY MCT (0.512, beta_K={b_id:.3f}): RMS={rms_f_id:.4f} | "
          f"MCT+ECNLE base (0.516, beta_K={b_516_74:.3f}): RMS={rms_f_516:.4f}")
    print(f"      MCT+ECNLE base (0.585, beta_K={b_585_74:.3f}): RMS={rms_f_585:.4f} | "
          f"MCT+ECNLE 1/f_k^s (0.585, beta_K={b_c585_74:.3f}): RMS={rms_f_c585:.4f}")
    assert rms_f_id < 0.03 and rms_f_585 > 0.10 and rms_f_c585 > 0.10

    print("    Collective Wavenumber Dispersion at phi = 0.585 (Base vs Chong 1/f_k^s vs Weysser et al. 2010):")
    for q_t, r_wey, b_wey in WEYSSER_DISP_585:
        ik_q = int(np.argmin(np.abs(k - q_t)))
        tq_m, bq_m = extract_tau_and_beta(tf_585, pf_585[:, ik_q])
        tq_c, bq_c = extract_tau_and_beta(tc_585, pc_585[:, ik_q])
        print(f"      kd={k[ik_q]:5.2f}: Base={tq_m/tau_585_74:7.4f} (b={bq_m:.3f}) | "
              f"1/fs={tq_c/tau_c585_74:7.4f} (b={bq_c:.3f}) | Weysser={r_wey:6.4f} (b={b_wey:.3f})")

    # 3C: Sensitivity of Crossover Milestones to delta_k Prefactor, Wavenumber Form & Chong 1/f_k^s
    print("\n  3C. Sensitivity Analysis of Phenomenological delta_k Closure (PY, M=100, k*=7.00):")
    phi_sens = np.array([0.44, 0.46, 0.48, 0.49, 0.50, 0.510, 0.515912, 0.525, 0.540, 0.550, 0.560, 0.570, 0.580])
    idx_50 = int(np.where(phi_sens == 0.50)[0][0])
    idx_pc = int(np.where(phi_sens == 0.515912)[0][0])
    idx_54 = int(np.where(phi_sens == 0.540)[0][0])
    idx_55 = int(np.where(phi_sens == 0.550)[0][0])
    idx_58 = int(np.where(phi_sens == 0.580)[0][0])
    ansatze = [
        ("CE/dG  A=0.1", "ce", 0.1),
        ("CE/dG  A=0.3", "ce", 0.3),
        ("CE/dG  A=1.0 (base)", "ce", 1.0),
        ("CE/dG + Chong 1/fs", "chong_fs", 1.0),
        ("CE/dG  A=3.0", "ce", 3.0),
        ("CE/dG  A=10.0", "ce", 10.0),
        ("Fick/dG A=1.0", "fick", 1.0),
        ("CE no-1/S(k) A=1.0", "nodg", 1.0),
        ("Const delta_k A=1.0", "const", 1.0),
    ]
    non_base_tasks = [
        (nm, kind, A, float(p), k, dk, ik_star)
        for nm, kind, A in ansatze if kind not in ("ce", "chong_fs") or A != 1.0
        for p in phi_sens
    ]
    non_base_map = {}
    for nm, p, tau_f, tau_n, t06, t42, t74, bf in run_parallel(_worker_sens_single, non_base_tasks, max_workers=10):
        non_base_map[(nm, p)] = (tau_f, tau_n, t06, t42, t74, bf)

    print(f"    {'Ansatz':20s} | {'phi_act50':>9s} {'tau(pc)':>9s} {'phi_el50':>8s} {'pc_app':>7s} | {'g(0.58)':>8s} | {'t74/t42':>7s} {'t06/t42':>7s} {'beta58':>6s}")
    sens_out = {}
    taus_m = np.array([py_records[p][0] for p in phi_sens])
    for nm, kind, A in ansatze:
        if kind == "ce" and A == 1.0:
            taus_f = np.array([py_records[p][2] for p in phi_sens])
            taus_n = np.array([py_records[p][1] for p in phi_sens])
            tf58, pf58 = py_records[0.580][7], py_records[0.580][8]
            b58 = py_records[0.580][3]
            t06, _ = extract_tau_and_beta(tf58, pf58[:, 1])
            t42, _ = extract_tau_and_beta(tf58, pf58[:, 10])
            t74, _ = extract_tau_and_beta(tf58, pf58[:, 18])
        elif kind == "chong_fs":
            taus_f = np.array([chong_records[p][0] for p in phi_sens])
            taus_n = np.array([chong_records[p][2] for p in phi_sens])
            tc58, pc58 = chong_records[0.580][4], chong_records[0.580][5]
            b58 = chong_records[0.580][1]
            t06, _ = extract_tau_and_beta(tc58, pc58[:, 1])
            t42, _ = extract_tau_and_beta(tc58, pc58[:, 10])
            t74, _ = extract_tau_and_beta(tc58, pc58[:, 18])
        else:
            taus_f = np.array([non_base_map[(nm, float(p))][0] for p in phi_sens])
            taus_n = np.array([non_base_map[(nm, float(p))][1] for p in phi_sens])
            _, _, t06, t42, t74, b58 = non_base_map[(nm, 0.580)]

        chi_act = np.where(np.isfinite(taus_m), 1.0 - taus_f / taus_m, 1.0)
        if chi_act[0] >= 0.50:
            phi_act50 = 0.4400
            act_str = "  <0.4400"
        else:
            phi_act50 = float(np.interp(0.50, chi_act[:idx_pc + 1], phi_sens[:idx_pc + 1]))
            act_str = f"{phi_act50:9.4f}"
        c_el54 = 1.0 - taus_n[idx_54] / taus_f[idx_54]
        c_el55 = 1.0 - taus_n[idx_55] / taus_f[idx_55]
        phi_el50 = 0.540 + 0.010 * (0.50 - c_el54) / (c_el55 - c_el54)
        mask_f = (phi_sens >= 0.509) & (phi_sens <= 0.571)
        sl, ic = np.polyfit(phi_sens[mask_f], taus_f[mask_f] ** (-1.0 / res_py["gamma"]), 1)
        pc_app = float(-ic / sl)
        g58 = taus_f[idx_58] / taus_f[idx_50]
        sens_out[nm] = (phi_act50, taus_f[idx_pc], phi_el50, pc_app, g58, t74 / t42, t06 / t42, b58)
        print(f"    {nm:20s} | {act_str} {taus_f[idx_pc]:9.2e} {phi_el50:8.4f} {pc_app:7.4f} | {g58:8.2e} | {t74/t42:7.1f} {t06/t42:7.2f} {b58:6.3f}")

    assert sens_out["CE/dG  A=0.1"][0] - sens_out["CE/dG  A=10.0"][0] > 0.04
    assert sens_out["CE/dG  A=0.1"][1] / sens_out["CE/dG  A=10.0"][1] > 35.0
    assert abs(sens_out["CE/dG  A=0.1"][2] - sens_out["CE/dG  A=10.0"][2]) < 0.002
    assert abs(sens_out["CE/dG + Chong 1/fs"][2] - sens_out["CE/dG  A=1.0 (base)"][2]) < 0.001
    assert sens_out["CE/dG  A=1.0 (base)"][5] > 50.0 and sens_out["CE no-1/S(k) A=1.0"][5] < 3.0

    # 3D: Exact Newtonian vs Brownian Dynamics Equivalence (phi = 0.55 and 0.58)
    print("\n  3D. Newtonian vs Brownian Dynamics Equivalence (PY, M=100, dk=0.4, k*=7.00):")
    for phi in [0.55, 0.58]:
        ep = py_records[phi][6]
        W_p, _, S_p = build_mct_weights(k, dk, phi, py_c_and_S)
        x = k * ep["delta_r"]
        dk_ec = ((1.0 / (ep["tau_ecnle"] * ep["g_cs"])) / S_p) * (1.0 - np.sin(x) / x)
        tau_b, beta_b = py_records[phi][2], py_records[phi][3]
        tn, pn, _ = solve_newtonian_exact_fg(k, dk, phi, dk_ec, py_c_and_S, n_block=48, n_dec=34, dt0=5e-4, precomp=(W_p, S_p))
        tau_n, beta_n = extract_tau_and_beta(tn, pn[:, ik_star])
        ratio = tau_n / tau_b
        print(f"    phi={phi:.2f}: Brownian tau_a={tau_b:.5e} (beta={beta_b:.4f}) | "
              f"Newtonian tau_a={tau_n:.5e} (beta={beta_n:.4f}) | ratio N/B = {ratio:.6f}")
        assert abs(ratio - 1.0) < (0.015 if phi == 0.55 else 1e-4)

    elapsed = time.time() - t_start
    print("\n" + "=" * 84)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f}s!")
    print("=" * 84)


if __name__ == "__main__":
    main()
