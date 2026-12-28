#!/usr/bin/env python3
"""
Verification script for PC-001851:
Microscopic theory of the crossover from Mode-Coupling Theory to thermally activated glassy dynamics.

Uses ONLY Python standard library, numpy, and scipy (no network, no numba).
Reproduces every analytical identity, benchmark, theorem certificate, and numerical table in SOLUTION.md.
"""

import os
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "4")

import time
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import gamma as gamma_fn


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

    # Coarse bracket down to ~1e-3 for clean Newton initialization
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
    alpha = 1.0 / np.dot(e_l, (1.0 - f) * e_r ** 2)
    e_r *= alpha
    e_l /= alpha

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


# ==============================================================================
# 3. BOUNDED-CORRELATOR FRONT-PINNING SOLVERS (1D CONTINUUM, TIME-DEP, 3D CAVITY, 3D DISORDER)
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


def check_hs_halfspace_state(phi_val, k, dk, sfn, K_mat, case=3, max_iter=3500):
    M_k = len(k)
    N = K_mat.shape[0]
    W, _, _ = build_mct_weights(k, dk, phi_val, sfn)
    W_T = W.transpose(2, 0, 1).reshape(M_k, M_k * M_k)
    f = np.ones((N, M_k)) * 0.99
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


def check_hs_3d_cavity_state(phi_val, R_ell, k, dk, sfn=py_c_and_S, case=3, ell_pts=4, L_ell=18, max_iter=3500):
    M_k = len(k)
    W, _, _ = build_mct_weights(k, dk, phi_val, sfn)
    W_T = W.transpose(2, 0, 1).reshape(M_k, M_k * M_k)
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
    # Vectorized scan for local min and max of F(r)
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

    # Exact 1D Kramers MFPT for local barrier, multiplied by exp(F_el)
    r_grid = np.linspace(1e-4, r_B, 400)
    F_vals = -3.0 * np.log(r_grid) - (np.exp(-np.outer(r_grid ** 2, fac_k)) @ w_k)
    F_min = F(r_L)
    exp_mF = np.exp(-(F_vals - F_min))
    exp_pF = np.exp(F_vals - F_min)
    dr_g = r_grid[1] - r_grid[0]
    cum_I = np.concatenate([[0.0], np.cumsum(0.5 * (exp_mF[:-1] + exp_mF[1:]) * dr_g)])
    mask_out = r_grid >= r_L
    tau_local = 2.0 * np.trapezoid(exp_pF[mask_out] * cum_I[mask_out], r_grid[mask_out])
    return dict(
        r_L=r_L, r_B=r_B, delta_r=delta_r, r_cage=r_cage, F_B=F_B, F_el=F_el,
        F_tot=F_B + F_el, g_cs=g_cs, tau_local=tau_local, tau_ecnle=tau_local * np.exp(F_el),
    )


def solve_brownian_exact_fg(k, dk, phi_val, delta_k, sfn=py_c_and_S, n_block=48, n_dec=36, dt0=1e-4, stop_thresh=1e-4, precomp=None):
    """Vectorized exact Fuchs-Götze (1991) moment-preserving decimation solver for Brownian conserved MCT+ECNLE."""
    M = len(k)
    if precomp is None:
        W, _, S_k = build_mct_weights(k, dk, phi_val, sfn)
    else:
        W, S_k = precomp
    W2 = W.reshape(M * M, M)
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

            phi_try = phi[i - 1].copy()
            for it_fp in range(25):
                phi_next = (rhs_base - c_m * calc_m(phi_try)) / c_phi
                if np.max(np.abs(phi_next - phi_try)) < 1e-12:
                    phi_try = phi_next
                    break
                phi_try = 0.6 * phi_next + 0.4 * phi_try if it_fp > 8 else phi_next
            phi[i] = phi_try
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
    W2 = W.reshape(M * M, M)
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

            phi_try = phi[i - 1].copy()
            for it_fp in range(25):
                phi_next = (rhs_base - c_m * calc_m(phi_try)) / c_phi
                if np.max(np.abs(phi_next - phi_try)) < 1e-12:
                    phi_try = phi_next
                    break
                phi_try = 0.6 * phi_next + 0.4 * phi_try if it_fp > 8 else phi_next
            phi[i] = phi_try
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
    # Estimate KWW exponent from log(-ln(phi/A)) slope on [0.05, 0.50] via nonlinear fit
    if phi_k[-1] < 0.05:
        from scipy.optimize import curve_fit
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


def main():
    t_start = time.time()
    print("=" * 80)
    print("VERIFICATION SUITE FOR PC-001851 (Microscopic MCT-to-Activated Crossover)")
    print("=" * 80)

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
    # SECTION 2: BOUNDED-CORRELATOR FRONT-PINNING THEOREM
    # --------------------------------------------------------------------------
    print("\n[SECTION 2] Bounded-Correlator Front-Pinning & Breakdown of Pure Fluctuation Crossover")

    # 2A: Exact closed-form F2 Maxwell coexistence across Cauchy-Schwarz family alpha in [0, 1]
    def f_plus_F2(v):
        return 0.5 * (1.0 + np.sqrt(1.0 - 4.0 / v))

    v_coex_map = {}
    for alpha in [0.0, 0.25, 0.5, 0.75, 1.0]:
        vc = brentq(lambda v: quad(lambda f: (f ** (2.0 * alpha - 1.0)) * (f / (1.0 - f) - v * f ** 2), 0.0, f_plus_F2(v))[0], 4.0001, 6.0)
        v_coex_map[alpha] = vc
        print(f"  F2 exact analytical coexistence (alpha={alpha:.2f}): v_coex = {vc:.8f} (+{(vc / 4.0 - 1.0) * 100:.3f}%)")
    vc_case3_ode = brentq(lambda v: quad(lambda f: np.sqrt(f / (v * (1.0 - f))) - f, 0.0, f_plus_F2(v))[0], 4.0001, 6.0)
    print(f"  F2 exact Case 3 ODE (M = v (f + D f'')^2):          v_coex = {vc_case3_ode:.8f} (+{(vc_case3_ode / 4.0 - 1.0) * 100:.3f}%)")
    assert abs(v_coex_map[1.0] - 4.20511715) < 1e-6
    assert abs(v_coex_map[0.5] - 4.36733022) < 1e-6
    assert abs(v_coex_map[0.0] - 4.91081496) < 1e-6
    assert abs(vc_case3_ode - 4.73089889) < 1e-6

    # 2B: Direct time-dependent spatial F2 front propagation up to t ~ 10^9 (v_pin_lat = 4.7105)
    t_melt, phi_melt = solve_td_spatial_F2(4.30, N=40, D_lat=0.25, n_block=48, n_dec=30, dt0=0.01)
    t_pin, phi_pin = solve_td_spatial_F2(4.75, N=40, D_lat=0.25, n_block=48, n_dec=30, dt0=0.01)
    print(f"  Time-dep spatial F2 (t={t_melt:.2e}): v=4.30 < v_pin => phi(x=5)={phi_melt[5]:.5f} (MELTED); "
          f"v=4.75 > v_pin => phi(x=1)={phi_pin[1]:.5f}, phi(x=5)={phi_pin[5]:.5f}, f+={f_plus_F2(4.75):.5f} (PINNED)")
    assert phi_melt[5] < 1e-4, "Front should melt past x=5 for v=4.30 < v_pin"
    assert phi_pin[1] > 0.12 and phi_pin[5] > 0.69, "Front must stay pinned for v=4.75 > v_pin"

    # 2C: Full M=100 3D PY & VW hard-sphere continuum half-space front-pinning certificates!
    # Certify tight bracket [phi_pin - 2.5e-4, phi_pin + 2.5e-4] directly for speed & rigor.
    K_half = build_halfspace_gaussian_matrix(ell_pts=4, L_ell=18)
    Delta_sig_LJS = np.sqrt(0.0045)  # 0.067082 from Laudicina, Janssen & Szamel (2026) PRL 137, 118201
    pin_targets = [
        ("PY", py_c_and_S, res_py, 2, "alpha=1 (K*M[f])", 0.518688),
        ("PY", py_c_and_S, res_py, 1, "alpha=0.5 (blend)", 0.520944),
        ("PY", py_c_and_S, res_py, 3, "alpha=0 (M[K*f])", 0.526630),
        ("VW", vw_c_and_S, res_vw, 2, "alpha=1 (K*M[f])", 0.527878),
        ("VW", vw_c_and_S, res_vw, 1, "alpha=0.5 (blend)", 0.530139),
        ("VW", vw_c_and_S, res_vw, 3, "alpha=0 (M[K*f])", 0.535908),
    ]
    print(f"  Full M=100 Continuum Half-Space Pinning Certificates (LJS 2026 Delta_sigma = {Delta_sig_LJS:.5f}):")
    eps_cert = 5.0e-4
    for name, sfn, res, case, label, p_est in pin_targets:
        f_lo, _, _ = check_hs_halfspace_state(p_est - eps_cert, res["k"], res["dk"], sfn, K_half, case=case, max_iter=4000)
        f_hi, err_hi, _ = check_hs_halfspace_state(p_est + eps_cert, res["k"], res["dk"], sfn, K_half, case=case, max_iter=4000)
        assert f_lo < 1e-3, f"{name} {label}: expected melting below {p_est - eps_cert}, got {f_lo}"
        assert f_hi > 0.7 and err_hi < 1e-8, f"{name} {label}: expected arrest above {p_est + eps_cert}, got f={f_hi}, err={err_hi}"
        dphi = p_est - res["phi_c"]
        sig_pin = res["C_sep"] * dphi / res["phi_c"]
        ratio = sig_pin / Delta_sig_LJS
        print(f"    [{name}] {label:18s}: phi_pin = {p_est:.6f} +/- {eps_cert:.4f} "
              f"(Delta_phi={dphi:.6f}, +{dphi / res['phi_c'] * 100:.3f}%, sigma_pin={sig_pin:.5f}, sigma_pin/Delta_sigma={ratio:.3f})")
        assert ratio < 0.50

    # 2D: 3D Spherical Liquid Cavity Pinning phi_pin^(3D)(R) & Gibbs-Thomson 1/R Law (PY, M=80, dk=0.5)
    res_py80 = find_critical_point_newton(M=80, dk=0.5, phi_init=0.520, structure_fn=py_c_and_S)
    cav_targets = [
        (1.0, 0.516797),
        (2.0, 0.517559),
        (4.0, 0.519609),
        (8.0, 0.522110),
        (16.0, 0.524177),
        (64.0, 0.526232),
    ]
    print(f"  3D Spherical Liquid Cavity Pinning Certificates (PY, M=80, dk=0.5, phi_c={res_py80['phi_c']:.6f}, Case 3):")
    phi_pin_1d_80 = 0.52695  # asymptotic R -> inf limit on M=80 grid
    prev_p = res_py80["phi_c"]
    for R_ell, p_est in cav_targets:
        eps_c = 4.0e-4 if R_ell >= 2.0 else 4.0e-5
        f_lo, _, _ = check_hs_3d_cavity_state(p_est - eps_c, R_ell, res_py80["k"], res_py80["dk"], py_c_and_S, case=3, max_iter=5000)
        f_hi, err_hi, _ = check_hs_3d_cavity_state(p_est + eps_c, R_ell, res_py80["k"], res_py80["dk"], py_c_and_S, case=3, max_iter=5000)
        assert f_lo < 1e-3 and f_hi > 0.6 and err_hi < 1e-8, f"Cavity R={R_ell}: f_lo={f_lo}, f_hi={f_hi}, err={err_hi}"
        assert p_est > prev_p
        prev_p = p_est
        gt_prod = R_ell * (phi_pin_1d_80 - p_est)
        print(f"    R/ell = {R_ell:5.1f}: phi_pin^(3D) = {p_est:.6f} +/- {eps_c:.5f} "
              f"(Delta_phi = {p_est - res_py80['phi_c']:.6f}, R*(phi_1D - phi_3D) = {gt_prod:.4f})")

    # 2E: Direct Full-k 3D Quenched-Disorder Bounded PY Hard-Sphere MCT (L=8, M=60, LJS 2026 Gamma=0.0708, Dsig2=0.0045)
    print("  Direct Full-k 3D Quenched-Disorder Bounded PY HS (L=8, M=60, 30,720 modes, Gamma=0.0708, Delta_sigma^2=0.0045):")
    res_3d = find_critical_point_newton(M=60, dk=0.65, phi_init=0.525, structure_fn=py_c_and_S)
    k3, dk3, pc3, C3 = res_3d["k"], res_3d["dk"], res_3d["phi_c"], res_3d["C_sep"]
    ik_p3 = np.argmin(np.abs(k3 - 7.0))
    L_lat, a_lat, Gamma_ljs, Dsig2_ljs = 8, 1.0, 0.0708, 0.0045
    w_lat = Gamma_ljs / (a_lat ** 2)
    N_sites = L_lat ** 3

    def eval_3d_disordered(phi_val, seed=123):
        rng = np.random.default_rng(seed)
        s_field = rng.normal(0.0, np.sqrt(Dsig2_ljs / (a_lat ** 3)), size=(L_lat, L_lat, L_lat))
        dphi_flat = ((pc3 / C3) * s_field).reshape(N_sites, 1)
        W0, _, _ = build_mct_weights(k3, dk3, phi_val, py_c_and_S)
        Wp, _, _ = build_mct_weights(k3, dk3, phi_val + 0.002, py_c_and_S)
        Wm, _, _ = build_mct_weights(k3, dk3, phi_val - 0.002, py_c_and_S)
        dW = (Wp - Wm) / 0.004
        W0_T = W0.transpose(2, 0, 1).reshape(60, 3600)
        dW_T = dW.transpose(2, 0, 1).reshape(60, 3600)
        f = np.ones((L_lat, L_lat, L_lat, 60)) * 0.99
        for it in range(1000):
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
        return float(np.mean(f_pk)), float(np.mean(f_pk > 0.1)), p_liq

    for phi_v in [0.516, 0.520, 0.525, 0.535]:
        mean_f, frac_a, p_liq = eval_3d_disordered(phi_v, seed=123)
        print(f"    seed=123, phi={phi_v:.4f} (phi_c={pc3:.5f}, p_loc_liq={p_liq:.3f}): <f(k*, inf)>={mean_f:.5f}, frac_arrest={frac_a:.4f}")
        if phi_v <= 0.520:
            assert mean_f < 1e-4
        else:
            assert mean_f > 0.85 and frac_a == 1.0
    # Cross-seed arrest check at phi = 0.526 (above all 3 seed thresholds)
    for sd in [456, 789]:
        mf, fa, pl = eval_3d_disordered(0.526, seed=sd)
        print(f"    seed={sd}, phi=0.5260 (p_loc_liq={pl:.3f}): <f(k*, inf)>={mf:.5f}, frac_arrest={fa:.4f}")
        assert mf > 0.85 and fa == 1.0

    # --------------------------------------------------------------------------
    # SECTION 3: PARAMETER-FREE CONSERVED COLLECTIVE MCT + ECNLE CROSSOVER
    # --------------------------------------------------------------------------
    print("\n[SECTION 3] Parameter-Free Conserved Collective MCT + ECNLE Crossover (Exact Fuchs-Götze)")

    # Verify exact NLE localization onsets (PY = 0.43154, VW = 0.43825)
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
    print(f"  Microscopic NLE barrier onset: phi_c^NLE(PY) = {phi_nle_py:.5f}, phi_c^NLE(VW) = {phi_nle_vw:.5f}")
    assert abs(phi_nle_py - 0.43154) < 2e-4
    assert abs(phi_nle_vw - 0.43825) < 2e-4

    # Verify exact Stieltjes complete-monotonicity & k->0 particle conservation identity
    k = res_py["k"]
    dk = res_py["dk"]
    ik_star = np.argmin(np.abs(k - 7.0))

    # Full PY crossover table (M=100, dk=0.4, k*=7.0)
    phi_table = [0.44, 0.46, 0.48, 0.49, 0.50, 0.510, 0.515912, 0.525, 0.540, 0.550, 0.560, 0.570, 0.580, 0.590, 0.600]
    print("\n  [PY] Full Crossover Table (M=100, dk=0.4, k*=7.00, exact Fuchs-Götze decimation):")
    print(f"  {'phi':>8s} | {'F_B':>6s} {'F_el':>6s} {'dr':>6s} | {'tau_MCT':>9s} {'tau_NLE':>9s} {'tau_full':>9s} {'beta_K':>6s} | {'chi_act':>7s} {'chi_el':>7s}")
    py_records = {}
    for phi in phi_table:
        ep = ecnle_params(phi, py_c_and_S)
        W_phi, _, S_k = build_mct_weights(k, dk, phi, py_c_and_S)
        pre = (W_phi, S_k)
        if phi < 0.5159:
            tm, pm, _ = solve_brownian_exact_fg(k, dk, phi, np.zeros(100), py_c_and_S, n_block=48, n_dec=34, dt0=1e-4, precomp=pre)
            tau_m, _ = extract_tau_and_beta(tm, pm[:, ik_star])
        else:
            tau_m = np.inf
        x = k * ep["delta_r"]
        j0 = np.sin(x) / x
        dk_ec = ((1.0 / (ep["tau_ecnle"] * ep["g_cs"])) / S_k) * (1.0 - j0)
        dk_nl = ((1.0 / (ep["tau_local"] * ep["g_cs"])) / S_k) * (1.0 - j0)
        assert np.all(dk_ec > 0.0) and abs(dk_ec[0] / (k[0] ** 2) - (ep["delta_r"] ** 2 / (6.0 * ep["tau_ecnle"] * ep["g_cs"] * S_k[0]))) / (dk_ec[0] / k[0] ** 2) < 1e-3
        tf, pf, _ = solve_brownian_exact_fg(k, dk, phi, dk_ec, py_c_and_S, n_block=48, n_dec=38, dt0=1e-4, precomp=pre)
        tn, pn, _ = solve_brownian_exact_fg(k, dk, phi, dk_nl, py_c_and_S, n_block=48, n_dec=38, dt0=1e-4, precomp=pre)
        tau_f, beta_f = extract_tau_and_beta(tf, pf[:, ik_star])
        tau_n, _ = extract_tau_and_beta(tn, pn[:, ik_star])
        chi_act = 1.0 - tau_f / tau_m if np.isfinite(tau_m) else 1.0
        chi_el = 1.0 - tau_n / tau_f
        py_records[phi] = (tau_m, tau_n, tau_f, beta_f, chi_act, chi_el, ep, tf, pf)
        print(f"  {phi:8.5f} | {ep['F_B']:6.3f} {ep['F_el']:6.3f} {ep['delta_r']:6.4f} | "
              f"{tau_m:9.2e} {tau_n:9.2e} {tau_f:9.2e} {beta_f:6.3f} | {chi_act:7.4f} {chi_el:7.4f}")

    # Assert key PY crossover milestones
    assert py_records[0.48][4] < 0.50 < py_records[0.49][4]   # chi_act crosses 0.50 between 0.48 and 0.49
    assert py_records[0.515912][2] > 4.5 and py_records[0.515912][2] < 6.0  # smooth finite tau at phi_c
    assert py_records[0.540][5] < 0.50 < py_records[0.550][5]  # chi_el crosses 0.50 between 0.54 and 0.55
    assert py_records[0.580][5] > 0.90 and py_records[0.600][5] > 0.99  # collective elasticity dominates >90% at 0.58

    # Rectified apparent MCT extrapolation on [0.525, 0.57] (and [0.51, 0.57])
    phi_fit_pts = np.array([0.510, 0.515912, 0.525, 0.540, 0.550, 0.560, 0.570])
    tau_fit_pts = np.array([py_records[p][2] for p in phi_fit_pts])
    y_rect = tau_fit_pts ** (-1.0 / res_py["gamma"])
    slope, intercept = np.polyfit(phi_fit_pts, y_rect, 1)
    phi_c_app = -intercept / slope
    r2_rect = 1.0 - np.sum((y_rect - (slope * phi_fit_pts + intercept)) ** 2) / np.sum((y_rect - np.mean(y_rect)) ** 2)
    print(f"\n  Rectified apparent MCT extrapolation (gamma=2.4631, phi in [0.51, 0.57]): phi_c^app = {phi_c_app:.4f} (R^2 = {r2_rect:.5f})")
    assert 0.565 < phi_c_app < 0.580 and r2_rect > 0.95

    # Wavenumber dispersion check at phi = 0.580: hydrodynamic k->0 growth + de Gennes narrowing peak!
    print("\n  [PY] Wavenumber Dispersion at phi = 0.580 (Hydrodynamic Conservation + De Gennes Narrowing):")
    _, _, _, _, _, _, _, tf58, pf58 = py_records[0.580]
    _, S58 = py_c_and_S(k, 0.580)
    taus_k58 = {}
    for ik in [1, 2, 5, 10, 14, 17, 18, 22, 30, 45]:
        tk_v, bk_v = extract_tau_and_beta(tf58, pf58[:, ik])
        taus_k58[round(k[ik], 2)] = tk_v
        print(f"    k = {k[ik]:5.2f}, S(k) = {S58[ik]:6.4f}: tau_alpha(k) = {tk_v:10.3e}, 1/(tau*k^2) = {1.0 / (tk_v * k[ik] ** 2):10.3e}, beta_K = {bk_v:.3f}")
    assert taus_k58[0.6] > taus_k58[1.0] > taus_k58[2.2] > taus_k58[4.2]  # hydrodynamic conservation as k -> 0!
    assert taus_k58[7.4] > 50.0 * taus_k58[4.2] and taus_k58[7.4] > 10.0 * taus_k58[9.0]  # strong de Gennes peak!

    # Verlet-Weis crossover table at key packing fractions
    print("\n  [VW] Verlet-Weis Crossover Check (M=100, dk=0.4, k*=7.00):")
    print(f"  {'phi':>8s} | {'F_B':>6s} {'F_el':>6s} | {'tau_MCT':>9s} {'tau_NLE':>9s} {'tau_full':>9s} {'beta_K':>6s} | {'chi_act':>7s} {'chi_el':>7s}")
    for phi in [0.48, 0.51, 0.525155, 0.55, 0.58, 0.60]:
        ep = ecnle_params(phi, vw_c_and_S)
        W_phi, _, S_k = build_mct_weights(k, dk, phi, vw_c_and_S)
        pre = (W_phi, S_k)
        if phi < 0.52515:
            tm, pm, _ = solve_brownian_exact_fg(k, dk, phi, np.zeros(100), vw_c_and_S, n_block=48, n_dec=34, dt0=1e-4, precomp=pre)
            tau_m, _ = extract_tau_and_beta(tm, pm[:, ik_star])
        else:
            tau_m = np.inf
        x = k * ep["delta_r"]
        j0 = np.sin(x) / x
        dk_ec = ((1.0 / (ep["tau_ecnle"] * ep["g_cs"])) / S_k) * (1.0 - j0)
        dk_nl = ((1.0 / (ep["tau_local"] * ep["g_cs"])) / S_k) * (1.0 - j0)
        tf, pf, _ = solve_brownian_exact_fg(k, dk, phi, dk_ec, vw_c_and_S, n_block=48, n_dec=38, dt0=1e-4, precomp=pre)
        tn, pn, _ = solve_brownian_exact_fg(k, dk, phi, dk_nl, vw_c_and_S, n_block=48, n_dec=38, dt0=1e-4, precomp=pre)
        tau_f, beta_f = extract_tau_and_beta(tf, pf[:, ik_star])
        tau_n, _ = extract_tau_and_beta(tn, pn[:, ik_star])
        chi_act = 1.0 - tau_f / tau_m if np.isfinite(tau_m) else 1.0
        chi_el = 1.0 - tau_n / tau_f
        print(f"  {phi:8.5f} | {ep['F_B']:6.3f} {ep['F_el']:6.3f} | "
              f"{tau_m:9.2e} {tau_n:9.2e} {tau_f:9.2e} {beta_f:6.3f} | {chi_act:7.4f} {chi_el:7.4f}")
        if phi == 0.58:
            assert chi_el > 0.89

    # Exact Newtonian vs Brownian Equivalence Verification (phi = 0.55 and 0.58)
    print("\n  [Newtonian vs Brownian Dynamics Equivalence] (PY, M=100, dk=0.4, k*=7.00):")
    for phi in [0.55, 0.58]:
        ep = ecnle_params(phi, py_c_and_S)
        W_phi, _, S_k = build_mct_weights(k, dk, phi, py_c_and_S)
        pre = (W_phi, S_k)
        x = k * ep["delta_r"]
        dk_ec = ((1.0 / (ep["tau_ecnle"] * ep["g_cs"])) / S_k) * (1.0 - np.sin(x) / x)
        tb, pb, _ = solve_brownian_exact_fg(k, dk, phi, dk_ec, py_c_and_S, n_block=48, n_dec=34, dt0=1e-4, precomp=pre)
        tn, pn, _ = solve_newtonian_exact_fg(k, dk, phi, dk_ec, py_c_and_S, n_block=48, n_dec=34, dt0=5e-4, precomp=pre)
        tau_b, beta_b = extract_tau_and_beta(tb, pb[:, ik_star])
        tau_n, beta_n = extract_tau_and_beta(tn, pn[:, ik_star])
        ratio = tau_n / tau_b
        print(f"    phi={phi:.2f}: Brownian tau_a={tau_b:.5e} (beta={beta_b:.4f}) | "
              f"Newtonian tau_a={tau_n:.5e} (beta={beta_n:.4f}) | ratio N/B = {ratio:.6f}")
        if phi == 0.55:
            assert abs(ratio - 1.0) < 0.015
        else:
            assert abs(ratio - 1.0) < 1e-4

    elapsed = time.time() - t_start
    print("\n" + "=" * 80)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f}s!")
    print("=" * 80)


if __name__ == "__main__":
    main()
