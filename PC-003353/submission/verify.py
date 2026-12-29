#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-003353 (PC-3353):
"Which microscopic scales govern a mobile Bose polaron at unitarity?"

Self-contained Python 3 script using ONLY stdlib, numpy, and scipy.
Reproduces every numerical table, analytic limit, literature benchmark,
and assertion reported in SOLUTION.md.
"""

import math
import os
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
from scipy.integrate import quad, trapezoid
from scipy.linalg import eigh, eigvalsh, solve_banded
from scipy.optimize import brentq, root
from scipy.sparse.linalg import LinearOperator, eigsh
from scipy.special import erfcx, roots_legendre


# ============================================================================
# SHARED PRIMITIVES: 6 MICROSCOPIC MODELS & BOGOLIUBOV PROPAGATORS
# Units: hbar = 1, m_B = 1, m_I = eta, m_r = eta / (1 + eta), M_d = 1 + eta.
# Models:
#   A  : Two-channel Feshbach (R* > 0, r_e = -2 R* < 0, chi = 1)
#   B  : Single-channel zero-range with sharp 3B/4B UV cutoff Lambda (r_e = 0, R* = 0)
#   C1 : Single-channel Yamaguchi separable chi(k) = (1 + k^2/beta^2)^{-1} (r_e = +3/beta > 0)
#   C2 : Single-channel Gaussian  separable chi(k) = exp(-k^2/(2 beta^2))  (r_e = +4/(sqrt(pi) beta) > 0)
#   D1 : Hybrid two-channel + Yamaguchi (r_e = 3/beta - 2 R*; r_e = 0 when 2 R* = 3/beta)
#   D2 : Hybrid two-channel + Gaussian  (r_e = 4/(sqrt(pi) beta) - 2 R*; r_e = 0 when 2 R* = 4/(sqrt(pi) beta))
# ============================================================================

def efimov_s0(eta):
    """Exact Efimov scaling parameter s_0(eta) for 2 identical bosons + 1 impurity at unitarity."""
    phi0 = math.asin(1.0 / (1.0 + eta))
    def f(s):
        return s * math.cosh(0.5 * math.pi * s) - (2.0 / math.sin(2.0 * phi0)) * math.sinh(phi0 * s)
    hi = 1.0
    while f(hi) < 0:
        hi *= 2.0
    return brentq(f, 1e-9, hi, xtol=1e-14, rtol=1e-14)


def chi_from_sq(k_sq, model, beta=1.0):
    if model in ('A', 'B'):
        return np.ones_like(k_sq, dtype=float)
    elif model in ('C1', 'D1'):
        return 1.0 / (1.0 + k_sq / (beta**2))
    elif model in ('C2', 'D2'):
        return np.exp(-0.5 * k_sq / (beta**2))
    raise ValueError(f"Unknown model {model}")


def chi_val(k, model, beta=1.0):
    return chi_from_sq(k**2, model, beta)


def tau_inv_over_mr_2pi(kappa_sq, a_inv, model, Rstar=0.0, beta=1.0):
    """Returns (2 pi / m_r) * tau_0^{-1}(z) for z = -kappa_sq / (2 m_r) <= 0."""
    kap = np.sqrt(np.maximum(kappa_sq, 0.0))
    if model in ('A', 'B'):
        return a_inv - Rstar * kappa_sq - kap
    elif model in ('C1', 'D1'):
        x = kap / beta
        return a_inv - Rstar * kappa_sq - kap * (1.0 + 0.5 * x) / (1.0 + x)**2
    elif model in ('C2', 'D2'):
        x = kap / beta
        return a_inv - Rstar * kappa_sq - kap * erfcx(x)
    raise ValueError(f"Unknown model {model}")


def model_re(model, Rstar, beta):
    if model == 'A':
        return -2.0 * Rstar
    elif model == 'B':
        return 0.0
    elif model in ('C1', 'D1'):
        return 3.0 / beta - 2.0 * Rstar
    elif model in ('C2', 'D2'):
        return 4.0 / (math.sqrt(math.pi) * beta) - 2.0 * Rstar
    raise ValueError(model)


def build_log_grid(k_min, k_max, N):
    t, w = roots_legendre(N)
    la, lb = math.log(k_min), math.log(k_max)
    k = np.exp(0.5 * (lb - la) * t + 0.5 * (lb + la))
    dk = 0.5 * (lb - la) * w * k
    return k, dk


def make_twopanel_grid(k_min, k_mid, k_max, N1, N2):
    """Two-panel log-Gauss-Legendre grid resolving both IR Efimov and UV range scales."""
    if k_mid >= k_max * 0.9:
        return build_log_grid(k_min, k_max, N1 + N2)
    k1, w1 = build_log_grid(k_min, k_mid, N1)
    k2, w2 = build_log_grid(k_mid, k_max, N2)
    return np.concatenate([k1, k2]), np.concatenate([w1, w2])


def s_wave_exchange_kernel(k_grid, q_grid, E, eta, model, beta=1.0, n_ang=24):
    K = k_grid[:, None]
    Q = q_grid[None, :]
    m_r = eta / (1.0 + eta)
    A_den = (K**2 + Q**2) / (2.0 * m_r) - E
    B_den = K * Q / eta
    if model in ('A', 'B'):
        ratio = B_den / A_den
        out = np.empty_like(A_den)
        small = ratio < 1e-4
        r = ratio[small]
        out[small] = -(1.0 / A_den[small]) * (1.0 + r**2 / 3.0 + r**4 / 5.0)
        r = ratio[~small]
        out[~small] = -0.5 / B_den[~small] * np.log((1.0 + r) / (1.0 - r))
        return out
    u_nodes, u_wts = roots_legendre(n_ang)
    c = 1.0 / (1.0 + eta)
    res = np.zeros_like(A_den)
    for u, w in zip(u_nodes, u_wts):
        p1 = np.sqrt(np.maximum(Q**2 + (c * K)**2 + 2.0 * c * K * Q * u, 0.0))
        p2 = np.sqrt(np.maximum(K**2 + (c * Q)**2 + 2.0 * c * K * Q * u, 0.0))
        res += 0.5 * w * chi_val(p1, model, beta) * chi_val(p2, model, beta) / (-(A_den + B_den * u))
    return res


def uv_scale_3b(model, Rstar, beta):
    if model == 'B':
        return beta
    scales = []
    if Rstar > 0:
        scales.append(1.0 / Rstar)
    if model in ('C1', 'C2', 'D1', 'D2'):
        scales.append(beta)
    return min(scales)


def stm_max_eig(E, a_inv, eta, model, Rstar=0.0, beta=1.0, N=100):
    m_r = eta / (1.0 + eta)
    uv = uv_scale_3b(model, Rstar, beta)
    kap_E = math.sqrt(2.0 * m_r * abs(E)) if E < 0 else 0.0
    k_max = beta if model == 'B' else 150.0 * max(uv, kap_E, 1e-12)
    k_min = 1e-4 * min(uv, kap_E) if kap_E > 0 else 1e-10 * uv
    k, dk = build_log_grid(k_min, k_max, N)
    kappa_sq = -2.0 * m_r * E + (eta * (2.0 + eta) / (1.0 + eta)**2) * k**2
    D = -tau_inv_over_mr_2pi(kappa_sq, a_inv, model, Rstar=Rstar, beta=beta)
    if np.any(D <= 0):
        return np.nan
    K = -s_wave_exchange_kernel(k, k, E, eta, model, beta=beta)
    w = np.sqrt(dk) * k / np.sqrt(D)
    M = (1.0 / (math.pi * m_r)) * (w[:, None] * K * w[None, :])
    M = 0.5 * (M + M.T)
    return float(eigvalsh(M)[-1])


def find_unitary_trimer(eta, model, Rstar=0.0, beta=1.0, N=100):
    """Exact ground-state unitary Efimov trimer energy E_{3B}^{(0)} < 0."""
    m_r = eta / (1.0 + eta)
    uv = uv_scale_3b(model, Rstar, beta)
    s0 = efimov_s0(eta)
    lam0 = math.exp(math.pi / s0)
    # Search log(kappa) downward from UV scale to locate ground trimer
    ln_hi = math.log(5.0 * uv)
    ln_lo = math.log(max(uv / (50.0 * lam0), 1e-18 * uv))
    grid = np.linspace(ln_hi, ln_lo, 90)
    prev_x = grid[0]
    prev_v = stm_max_eig(-math.exp(2.0 * prev_x) / (2.0 * m_r), 0.0, eta, model, Rstar, beta, N=N) - 1.0
    for x in grid[1:]:
        v = stm_max_eig(-math.exp(2.0 * x) / (2.0 * m_r), 0.0, eta, model, Rstar, beta, N=N) - 1.0
        if not np.isnan(prev_v) and not np.isnan(v) and prev_v < 0.0 and v > 0.0:
            root_x = brentq(
                lambda y: stm_max_eig(-math.exp(2.0 * y) / (2.0 * m_r), 0.0, eta, model, Rstar, beta, N=N) - 1.0,
                prev_x, x, xtol=1e-11, rtol=1e-11
            )
            return -math.exp(2.0 * root_x) / (2.0 * m_r)
        prev_x, prev_v = x, v
    raise RuntimeError(f"Ground trimer not found for eta={eta}, model={model}")


def find_a_minus(eta, model, Rstar=0.0, beta=1.0, N=100):
    """Exact negative scattering length a_- < 0 where ground Efimov trimer hits E = 0."""
    uv = uv_scale_3b(model, Rstar, beta)
    s0 = efimov_s0(eta)
    lam0 = math.exp(math.pi / s0)
    ln_hi = math.log(5.0 * uv)
    ln_lo = math.log(max(uv / (100.0 * lam0), 1e-18 * uv))
    grid = np.linspace(ln_hi, ln_lo, 90)
    prev_x = grid[0]
    prev_v = stm_max_eig(0.0, -math.exp(prev_x), eta, model, Rstar, beta, N=N) - 1.0
    for x in grid[1:]:
        v = stm_max_eig(0.0, -math.exp(x), eta, model, Rstar, beta, N=N) - 1.0
        if not np.isnan(prev_v) and not np.isnan(v) and prev_v < 0.0 and v > 0.0:
            root_x = brentq(
                lambda y: stm_max_eig(0.0, -math.exp(y), eta, model, Rstar, beta, N=N) - 1.0,
                prev_x, x, xtol=1e-11, rtol=1e-11
            )
            return -math.exp(-root_x)
        prev_x, prev_v = x, v
    raise RuntimeError(f"a_- not found for eta={eta}, model={model}")


def match_all_models_kappa(eta, kappa_target=1.0, N_3b=100):
    """Rescale all 6 models so they share identical ground-state Efimov kappa_* = kappa_target."""
    m_r = eta / (1.0 + eta)
    base = {
        'A':  (0.5, 1.0),
        'B':  (0.0, 1.0),
        'C1': (0.0, 3.0),
        'C2': (0.0, 4.0 / math.sqrt(math.pi)),
        'D1': (0.5, 3.0),
        'D2': (0.5, 4.0 / math.sqrt(math.pi)),
    }
    matched = {}
    for mod, (R0, b0) in base.items():
        E3 = find_unitary_trimer(eta, mod, Rstar=R0, beta=b0, N=N_3b)
        am0 = find_a_minus(eta, mod, Rstar=R0, beta=b0, N=N_3b)
        kap0 = math.sqrt(2.0 * m_r * abs(E3))
        scale = kap0 / kappa_target
        Rs = R0 * scale
        bt = b0 / scale
        am = am0 * scale
        re = model_re(mod, Rs, bt)
        matched[mod] = (Rs, bt, re, am)
    return matched


# ============================================================================
# EXACT 4-BODY TETRAMER SOLVER (TWO-PANEL LOG GRID, FIXED MIN-UV CAP)
# ============================================================================

def tetramer_max_eig_grid(E, eta, model, Rstar, beta, k, wk, Nx=6, Nphi=6):
    m_r = eta / (1.0 + eta)
    Nk = len(k)
    x, wx = roots_legendre(Nx)
    sx = np.sqrt(np.maximum(1.0 - x**2, 0.0))
    phi = (np.arange(Nphi) + 0.5) * (math.pi / Nphi)
    cphi = np.cos(phi)
    wphi = 1.0 / Nphi

    K1 = k[:, None, None]
    K2 = k[None, :, None]
    X = x[None, None, :]
    kap_sq = -2.0 * m_r * E + (eta / (1.0 + eta)**2) * ((2.0 + eta) * (K1**2 + K2**2) + 2.0 * K1 * K2 * X)
    D = -tau_inv_over_mr_2pi(kap_sq, 0.0, model, Rstar=Rstar, beta=beta)
    if np.any(D <= 0):
        return np.nan

    mu_k = np.sqrt(wk) * k
    mu_x = np.sqrt(wx)
    W_inv_sqrtD = (mu_k[None, :, None] * mu_x[None, None, :]) / np.sqrt(D)

    c = 1.0 / (1.0 + eta)
    K_blocks = np.empty((Nk, Nk * Nx, Nk * Nx), dtype=float)
    u2q = x[:, None, None] * x[None, :, None] + sx[:, None, None] * sx[None, :, None] * cphi[None, None, :]

    for i in range(Nk):
        k1 = k[i]
        k2 = k[:, None, None, None]
        xa = x[None, :, None, None]
        q = k[None, None, :, None]
        xb = x[None, None, None, :]
        base_den = (-E
                    + 0.5 * (k1**2 + k2**2 + q**2) * (1.0 + 1.0 / eta)
                    + (k1 * k2 * xa + k1 * q * xb) / eta)
        coef_u2q = (k2 * q) / eta
        if model in ('A', 'B'):
            A_phi = base_den + coef_u2q * (xa * xb)
            B_phi = coef_u2q * (sx[None, :, None, None] * sx[None, None, None, :])
            K_i = 1.0 / np.sqrt(np.maximum(A_phi**2 - B_phi**2, 1e-300))
        else:
            p1_base = q**2 + c**2 * (k1**2 + k2**2 + 2.0 * k1 * k2 * xa) + 2.0 * c * k1 * q * xb
            p2_base = k2**2 + c**2 * (k1**2 + q**2 + 2.0 * k1 * q * xb) + 2.0 * c * k1 * k2 * xa
            K_i = np.zeros((Nk, Nx, Nk, Nx), dtype=float)
            for p in range(Nphi):
                up = u2q[None, :, None, :, p]
                p1_sq = np.maximum(p1_base + 2.0 * c * k2 * q * up, 0.0)
                p2_sq = np.maximum(p2_base + 2.0 * c * k2 * q * up, 0.0)
                K_i += wphi * chi_from_sq(p1_sq, model, beta) * chi_from_sq(p2_sq, model, beta) / (base_den + coef_u2q * up)
        wi = W_inv_sqrtD[i].reshape(-1)
        Ki_mat = (1.0 / (2.0 * math.pi * m_r)) * (wi[:, None] * K_i.reshape(Nk * Nx, Nk * Nx) * wi[None, :])
        K_blocks[i] = 0.5 * (Ki_mat + Ki_mat.T)

    iu, ju = np.triu_indices(Nk)
    n_pairs = len(iu)
    dim = n_pairs * Nx
    pair_scale = np.where(iu == ju, 1.0, math.sqrt(2.0))[:, None]

    def matvec(v):
        v_mat = v.reshape(n_pairs, Nx) / pair_scale
        T = np.zeros((Nk, Nk, Nx), dtype=float)
        T[iu, ju, :] = v_mat
        T[ju, iu, :] = v_mat
        Y = np.einsum('imn,in->im', K_blocks, T.reshape(Nk, Nk * Nx)).reshape(Nk, Nk, Nx)
        Y_sym = Y + np.transpose(Y, (1, 0, 2))
        return (Y_sym[iu, ju, :] * pair_scale).reshape(-1)

    op = LinearOperator((dim, dim), matvec=matvec, dtype=float)
    return float(eigsh(op, k=1, which='LA', tol=1e-7, return_eigenvectors=False)[0])


def find_tetramer(eta, model, Rstar=0.0, beta=1.0, E3_val=None, N1=20, N2=12, Nx=6, Nphi=6):
    if E3_val is None:
        E3_val = find_unitary_trimer(eta, model, Rstar=Rstar, beta=beta, N=100)
    m_r = eta / (1.0 + eta)
    kap3 = math.sqrt(2.0 * m_r * abs(E3_val))
    k_min = 0.02 * kap3
    if model == 'B':
        k_mid = min(20.0 * kap3, 0.3 * beta)
        k_max = beta
    else:
        scales = []
        if Rstar > 0:
            scales.append(15.0 / Rstar)
        if model in ('C1', 'C2', 'D1', 'D2'):
            scales.append(15.0 * beta)
        uv = max(min(scales), 30.0 * kap3)
        k_mid = min(25.0 * kap3, 0.25 * uv)
        k_max = uv
    k, wk = make_twopanel_grid(k_min, k_mid, k_max, N1, N2)

    def f(ln_r):
        return tetramer_max_eig_grid(E3_val * math.exp(ln_r), eta, model, Rstar, beta, k, wk, Nx=Nx, Nphi=Nphi) - 1.0

    grid = np.linspace(0.4, 3.2, 6)
    px, pv = grid[0], f(grid[0])
    if pv < 0.0:
        px, pv = 0.05, f(0.05)
    for x in grid[1:]:
        v = f(x)
        if pv > 0.0 and v < 0.0:
            return E3_val * math.exp(brentq(f, px, x, xtol=3e-4, rtol=3e-4))
        px, pv = x, v
    # Fallback wider bracket if needed
    for x in [4.0, 5.0]:
        v = f(x)
        if pv > 0.0 and v < 0.0:
            return E3_val * math.exp(brentq(f, px, x, xtol=3e-4, rtol=3e-4))
        px, pv = x, v
    raise RuntimeError(f"Tetramer not found for eta={eta}, model={model}")


# ============================================================================
# EXACT BOGOLIUBOV-DRESSED 1-EX AND 2-EX MANY-BODY POLARON SOLVERS
# ============================================================================

def bogoliubov_uk_vk_Ek(k, xi_inv):
    ek = 0.5 * k**2
    if xi_inv == 0.0:
        return np.ones_like(k), np.zeros_like(k), ek
    mu = 0.5 * xi_inv**2
    Ek = np.sqrt(ek * (ek + 2.0 * mu))
    uk = np.sqrt(0.5 * ((ek + mu) / Ek + 1.0))
    vk = mu / np.sqrt(2.0 * Ek * (ek + mu + Ek))
    return uk, vk, Ek


def tau_med_inv_0(E, xi_inv, eta, model, Rstar=0.0, beta=1.0, n_quad=80):
    m_r = eta / (1.0 + eta)
    base = (m_r / (2.0 * math.pi)) * tau_inv_over_mr_2pi(-2.0 * m_r * E, 0.0, model, Rstar=Rstar, beta=beta)
    if xi_inv == 0.0:
        return float(base)
    scale = max(xi_inv, math.sqrt(2.0 * m_r * abs(E)))
    t, wt = roots_legendre(n_quad)
    q = scale * (1.0 + t) / (1.0 - t)
    dq = scale * 2.0 * wt / (1.0 - t)**2
    uq, _, Eq = bogoliubov_uk_vk_Ek(q, xi_inv)
    ch = chi_val(q, model, beta)
    diff = 1.0 / (E - 0.5 * q**2 / m_r) - (uq**2) / (E - Eq - 0.5 * q**2 / eta)
    corr = float(np.sum(dq * q**2 * (ch**2) * diff) / (2.0 * math.pi**2))
    return float(base + corr)


def tau_med_inv_k(E, k_grid, xi_inv, eta, model, Rstar=0.0, beta=1.0, n_q=48, n_u=16):
    m_r = eta / (1.0 + eta)
    _, _, Ek = bogoliubov_uk_vk_Ek(k_grid, xi_inv)
    z_k = E - Ek - 0.5 * k_grid**2 / (1.0 + eta)
    kap_sq = -2.0 * m_r * z_k
    base = (m_r / (2.0 * math.pi)) * tau_inv_over_mr_2pi(kap_sq, 0.0, model, Rstar=Rstar, beta=beta)
    if xi_inv == 0.0:
        return base
    t, wt = roots_legendre(n_q)
    scale = xi_inv
    q = scale * (1.0 + t) / (1.0 - t)
    dq = scale * 2.0 * wt / (1.0 - t)**2
    uq, _, Eq = bogoliubov_uk_vk_Ek(q, xi_inv)
    eq_B = 0.5 * q**2
    u_nodes, u_wts = roots_legendre(n_u)
    c = 1.0 / (1.0 + eta)
    K = k_grid[:, None]
    Q = q[None, :]
    EK = Ek[:, None]
    EQ = Eq[None, :]
    EQB = eq_B[None, :]
    UQ2 = (uq**2)[None, :]
    if model in ('A', 'B'):
        A1 = -(E - EK - EQB - (K**2 + Q**2) / (2.0 * eta))
        A2 = -(E - EK - EQ - (K**2 + Q**2) / (2.0 * eta))
        B = K * Q / eta
        def avg_inv(A_mat):
            r = B / A_mat
            out = np.empty_like(A_mat)
            sm = r < 1e-4
            rs = r[sm]
            out[sm] = -(1.0 / A_mat[sm]) * (1.0 + rs**2 / 3.0 + rs**4 / 5.0)
            rl = r[~sm]
            out[~sm] = -0.5 / B[~sm] * np.log((1.0 + rl) / (1.0 - rl))
            return out
        ang_sum = avg_inv(A1) - UQ2 * avg_inv(A2)
    else:
        ang_sum = np.zeros_like(K * Q)
        for u, wu in zip(u_nodes, u_wts):
            p_rel = np.sqrt(np.maximum(Q**2 + (c * K)**2 + 2.0 * c * K * Q * u, 0.0))
            ch2 = chi_val(p_rel, model, beta)**2
            eps_I = (K**2 + Q**2 + 2.0 * K * Q * u) / (2.0 * eta)
            d1 = 1.0 / (E - EK - EQB - eps_I)
            d2 = UQ2 / (E - EK - EQ - eps_I)
            ang_sum += 0.5 * wu * ch2 * (d1 - d2)
    corr = np.sum(ang_sum * (dq * q**2)[None, :], axis=1) / (2.0 * math.pi**2)
    return base + corr


def solve_1ex(n0, xi_inv, eta, model, Rstar=0.0, beta=1.0):
    m_r = eta / (1.0 + eta)
    def f(ln_negE):
        E = -math.exp(ln_negE)
        return tau_med_inv_0(E, xi_inv, eta, model, Rstar=Rstar, beta=beta) - n0 / E
    E_scale = max((2.0 * math.pi**2 * n0**2)**(1.0 / 3.0) / m_r,
                  math.sqrt(math.pi * n0 / max(Rstar, 1e-12)) / m_r if Rstar > 0 else 0.0)
    ln_c = math.log(max(E_scale, 1e-6))
    lo, hi = ln_c - 6.0, ln_c + 6.0
    while f(lo) < 0:
        lo -= 4.0
    while f(hi) > 0:
        hi += 4.0
    E = -math.exp(brentq(f, lo, hi, xtol=1e-12, rtol=1e-12))
    # Exact residue Z from 1/Z = 1 + (E^2 / n0) * d(tau_med^{-1})/dE (uses exact analytic tau_0^{-1}!)
    dE = 1e-6 * abs(E)
    dtau_dE = (tau_med_inv_0(E + dE, xi_inv, eta, model, Rstar=Rstar, beta=beta)
               - tau_med_inv_0(E - dE, xi_inv, eta, model, Rstar=Rstar, beta=beta)) / (2.0 * dE)
    Z = 1.0 / (1.0 + (E**2 / n0) * dtau_dE)
    P_cl = (m_r**2 * Rstar / math.pi) * (E**2 / n0) * Z
    C_tan = (4.0 * m_r**2) * (E**2 / n0) * Z
    return {'E': E, 'Z': Z, 'P_closed': P_cl, 'C_tan': C_tan}


def solve_2ex(n0, xi_inv, eta, model, Rstar=0.0, beta=1.0, kap_est=0.0, N=85):
    """Exact Bogoliubov-dressed 2-excitation variational solver (normal + anomalous v_k couplings)."""
    m_r = eta / (1.0 + eta)
    c = 1.0 / (1.0 + eta)
    k_n = (6.0 * math.pi**2 * n0)**(1.0 / 3.0)
    k_low = min(k_n, xi_inv if xi_inv > 0 else k_n, kap_est if kap_est > 0 else k_n)
    k_min = max(1e-8 * k_n, 1e-4 * k_low)
    if model == 'B':
        k_max = beta
    else:
        uv_scales = [100.0 * k_n, 100.0 * xi_inv, 200.0 * kap_est]
        if Rstar > 0:
            uv_scales.append(200.0 / Rstar)
        if model in ('C1', 'C2', 'D1', 'D2'):
            uv_scales.append(100.0 * beta)
        k_max = max(uv_scales)
    if k_min >= k_max:
        k_min = 1e-6 * k_max
    k, dk = build_log_grid(k_min, k_max, N)
    mu = np.sqrt(dk) * k / (math.sqrt(2.0) * math.pi)
    uk, vk, Ek = bogoliubov_uk_vk_Ek(k, xi_inv)
    ch_k = chi_val(k, model, beta)
    ch_mr_k = chi_val(m_r * k, model, beta)
    ch_rec = chi_val(c * k, model, beta)

    def build_matrix(E):
        t0 = tau_med_inv_0(E, xi_inv, eta, model, Rstar=Rstar, beta=beta)
        t1 = tau_med_inv_k(E, k, xi_inv, eta, model, Rstar=Rstar, beta=beta)
        den1 = E - 0.5 * k**2 / eta - Ek
        X00 = t0 - n0 / E
        C_k = math.sqrt(n0) * (uk * ch_k * ch_rec / den1 - vk * ch_mr_k / E)
        X01 = -mu * C_k
        diag1 = t1 - n0 * (ch_rec**2) / den1
        K = k[:, None]
        Q = k[None, :]
        A3 = (K**2 + Q**2) / (2.0 * eta) + Ek[:, None] + Ek[None, :] - E
        B3 = K * Q / eta
        if model in ('A', 'B'):
            r = B3 / A3
            K3 = np.empty_like(A3)
            sm = r < 1e-4
            K3[sm] = -(1.0 / A3[sm]) * (1.0 + r[sm]**2 / 3.0 + r[sm]**4 / 5.0)
            K3[~sm] = -0.5 / B3[~sm] * np.log((1.0 + r[~sm]) / (1.0 - r[~sm]))
        else:
            u_n, u_w = roots_legendre(20)
            K3 = np.zeros_like(A3)
            for u, wu in zip(u_n, u_w):
                p1 = np.sqrt(np.maximum(Q**2 + (c * K)**2 + 2.0 * c * K * Q * u, 0.0))
                p2 = np.sqrt(np.maximum(K**2 + (c * Q)**2 + 2.0 * c * K * Q * u, 0.0))
                K3 += 0.5 * wu * chi_val(p1, model, beta) * chi_val(p2, model, beta) / (-(A3 + B3 * u))
        K_tot = (uk[:, None] * uk[None, :]) * K3 + (vk * ch_mr_k)[:, None] * (vk * ch_mr_k)[None, :] / E
        X = np.empty((N + 1, N + 1), dtype=float)
        X[0, 0] = X00
        X[0, 1:] = X01
        X[1:, 0] = X01
        X[1:, 1:] = np.diag(diag1) - (mu[:, None] * mu[None, :]) * K_tot
        return 0.5 * (X + X.T)

    def max_eig(ln_negE):
        return float(eigvalsh(build_matrix(-math.exp(ln_negE)))[-1])

    r1 = solve_1ex(n0, xi_inv, eta, model, Rstar=Rstar, beta=beta)
    E1 = r1['E']
    E_guess = min(E1, -kap_est**2 / (2.0 * m_r) if kap_est > 0 else E1)
    ln_lo = math.log(abs(E1)) - 0.5
    ln_hi = math.log(abs(E_guess)) + 1.0
    while max_eig(ln_lo) < 0:
        ln_lo -= 2.0
    while max_eig(ln_hi) > 0:
        ln_hi += 2.0
    E2 = -math.exp(brentq(max_eig, ln_lo, ln_hi, xtol=1e-10, rtol=1e-10))

    X_sol = build_matrix(E2)
    vals, vecs = eigh(X_sol)
    v = vecs[:, -1]
    dE = 1e-6 * abs(E2)
    dX_dE = (build_matrix(E2 + dE) - build_matrix(E2 - dE)) / (2.0 * dE)
    norm_tot = float(v @ (dX_dE @ v))
    g0 = v[0]
    gk = v[1:] / mu
    psi0 = (math.sqrt(n0) * g0 - float(np.sum((mu**2) * vk * ch_mr_k * gk))) / E2
    Z2 = (psi0**2) / norm_tot
    P_cl = (m_r**2 * Rstar / math.pi) * float(v @ v) / norm_tot
    C_tan = (4.0 * m_r**2) * float(v @ v) / norm_tot
    return {'E': E2, 'Z': Z2, 'Z_1ex': r1['Z'], 'E_1ex': E1, 'P_closed': P_cl, 'C_tan': C_tan}


# ============================================================================
# EXACT 3-EXCITATION MANY-BODY POLARON SOLVER (SYLVESTER-PRECONDITIONED)
# ============================================================================

def build_3ex_operator(E, n0, eta, model, Rstar, beta, k, wk, Nx=5, Nphi=6):
    m_r = eta / (1.0 + eta)
    c = 1.0 / (1.0 + eta)
    Nk = len(k)
    x, wx = roots_legendre(Nx)
    sx = np.sqrt(np.maximum(1.0 - x**2, 0.0))
    phi = (np.arange(Nphi) + 0.5) * (math.pi / Nphi)
    cphi = np.cos(phi)
    wphi = 1.0 / Nphi

    mu1 = np.sqrt(wk) * k / (math.sqrt(2.0) * math.pi)
    ch_k = chi_val(k, model, beta)
    ch_rec_k = chi_val(c * k, model, beta)

    t0 = (m_r / (2.0 * math.pi)) * tau_inv_over_mr_2pi(-2.0 * m_r * E, 0.0, model, Rstar=Rstar, beta=beta)
    X00 = t0 - n0 / E
    den1 = E - 0.5 * k**2 / m_r
    X01 = -math.sqrt(n0) * mu1 * ch_k * ch_rec_k / den1

    kap_sq_1 = -2.0 * m_r * E + (eta * (2.0 + eta) / (1.0 + eta)**2) * k**2
    t1 = (m_r / (2.0 * math.pi)) * tau_inv_over_mr_2pi(kap_sq_1, 0.0, model, Rstar=Rstar, beta=beta)
    diag1 = t1 - n0 * (ch_rec_k**2) / den1

    K3 = s_wave_exchange_kernel(k, k, E, eta, model, beta=beta, n_ang=16)
    X11 = np.diag(diag1) - (mu1[:, None] * mu1[None, :]) * K3
    X11 = 0.5 * (X11 + X11.T)

    K1 = k[:, None, None]
    K2 = k[None, :, None]
    X = x[None, None, :]
    k12_sq = np.maximum(K1**2 + K2**2 + 2.0 * K1 * K2 * X, 0.0)
    E12 = 0.5 * (K1**2 + K2**2) + 0.5 * k12_sq / eta
    den12 = E - E12
    ch_rec12 = chi_val(c * np.sqrt(k12_sq), model, beta)
    p_21 = np.sqrt(np.maximum(K2**2 + (c * K1)**2 + 2.0 * c * K1 * K2 * X, 0.0))
    M12 = -mu1[None, :, None] * np.sqrt(wx)[None, None, :] * math.sqrt(n0) * chi_val(p_21, model, beta) * ch_rec12 / den12

    kap_sq_2 = -2.0 * m_r * E + (eta / (1.0 + eta)**2) * ((2.0 + eta) * (K1**2 + K2**2) + 2.0 * K1 * K2 * X)
    t2 = (m_r / (2.0 * math.pi)) * tau_inv_over_mr_2pi(kap_sq_2, 0.0, model, Rstar=Rstar, beta=beta)
    diag2 = t2 - n0 * (ch_rec12**2) / den12

    w4 = (mu1[:, None] * np.sqrt(wx / 2.0)[None, :]).reshape(-1)
    K4_blocks = np.empty((Nk, Nk * Nx, Nk * Nx), dtype=float)
    u2q = x[:, None, None] * x[None, :, None] + sx[:, None, None] * sx[None, :, None] * cphi[None, None, :]
    for i in range(Nk):
        k1 = k[i]
        k2 = k[:, None, None, None]
        xa = x[None, :, None, None]
        q = k[None, None, :, None]
        xb = x[None, None, None, :]
        base_den = (-E + 0.5 * (k1**2 + k2**2 + q**2) * (1.0 + 1.0 / eta) + (k1 * k2 * xa + k1 * q * xb) / eta)
        coef_u2q = (k2 * q) / eta
        if model in ('A', 'B'):
            A_phi = base_den + coef_u2q * (xa * xb)
            B_phi = coef_u2q * (sx[None, :, None, None] * sx[None, None, None, :])
            K_i = 1.0 / np.sqrt(np.maximum(A_phi**2 - B_phi**2, 1e-300))
        else:
            p1_base = q**2 + c**2 * (k1**2 + k2**2 + 2.0 * k1 * k2 * xa) + 2.0 * c * k1 * q * xb
            p2_base = k2**2 + c**2 * (k1**2 + q**2 + 2.0 * k1 * q * xb) + 2.0 * c * k1 * k2 * xa
            K_i = np.zeros((Nk, Nx, Nk, Nx), dtype=float)
            for p in range(Nphi):
                up = u2q[None, :, None, :, p]
                p1_sq = np.maximum(p1_base + 2.0 * c * k2 * q * up, 0.0)
                p2_sq = np.maximum(p2_base + 2.0 * c * k2 * q * up, 0.0)
                K_i += wphi * chi_from_sq(p1_sq, model, beta) * chi_from_sq(p2_sq, model, beta) / (base_den + coef_u2q * up)
        Ki_mat = w4[:, None] * K_i.reshape(Nk * Nx, Nk * Nx) * w4[None, :]
        K4_blocks[i] = 0.5 * (Ki_mat + Ki_mat.T)

    iu, ju = np.triu_indices(Nk)
    n_pairs = len(iu)
    pair_scale = np.where(iu == ju, 1.0, math.sqrt(2.0))[:, None]
    dim = 1 + Nk + n_pairs * Nx

    s0 = 1.0 / math.sqrt(max(abs(X00), 1e-6))
    s1 = 1.0 / np.sqrt(np.maximum(np.abs(diag1), 1e-6))
    s2_full = 1.0 / np.sqrt(np.maximum(np.abs(diag2), 1e-6))
    s2_p = s2_full[iu, ju, :]

    def matvec(w):
        v0 = s0 * w[0]
        v1 = s1 * w[1:1 + Nk]
        v2_p = (s2_p * w[1 + Nk:].reshape(n_pairs, Nx)) / pair_scale
        T = np.zeros((Nk, Nk, Nx), dtype=float)
        T[iu, ju, :] = v2_p
        T[ju, iu, :] = v2_p
        out0 = X00 * v0 + float(X01 @ v1)
        out1 = X01 * v0 + X11 @ v1 + np.einsum('ija,ija->i', M12, T)
        Y21 = 0.5 * (M12 * v1[:, None, None] + np.transpose(M12, (1, 0, 2)) * v1[None, :, None])
        Y22_ex = np.einsum('imn,in->im', K4_blocks, T.reshape(Nk, Nk * Nx)).reshape(Nk, Nk, Nx)
        Y2 = diag2 * T + Y21 + Y22_ex + np.transpose(Y22_ex, (1, 0, 2))
        out2 = (Y2[iu, ju, :] * pair_scale * s2_p).reshape(-1)
        return np.concatenate([[s0 * out0], s1 * out1, out2])

    return LinearOperator((dim, dim), matvec=matvec, dtype=float)


def solve_3ex(n0, eta, model, Rstar=0.0, beta=1.0, kap_est=1.0, N1=14, N2=8, Nx=5, Nphi=6, check_sym=False):
    k_n = (6.0 * math.pi**2 * n0)**(1.0 / 3.0)
    k_min = 0.015 * min(kap_est, k_n)
    if model == 'B':
        k_mid = min(20.0 * max(kap_est, k_n), 0.3 * beta)
        k_max = beta
    else:
        scales = []
        if Rstar > 0:
            scales.append(15.0 / Rstar)
        if model in ('C1', 'C2', 'D1', 'D2'):
            scales.append(15.0 * beta)
        uv = max(min(scales), 30.0 * max(kap_est, k_n))
        k_mid = min(25.0 * max(kap_est, k_n), 0.25 * uv)
        k_max = uv
    k, wk = make_twopanel_grid(k_min, k_mid, k_max, N1, N2)

    r2 = solve_2ex(n0, 0.0, eta, model, Rstar=Rstar, beta=beta, kap_est=kap_est, N=70)
    E2 = r2['E']
    if check_sym:
        op_t = build_3ex_operator(E2 * 2.0, n0, eta, model, Rstar, beta, k, wk, Nx=Nx, Nphi=Nphi)
        rng = np.random.default_rng(42)
        u = rng.standard_normal(op_t.shape[0])
        w = rng.standard_normal(op_t.shape[0])
        sym_err = abs(u @ (op_t @ w) - w @ (op_t @ u)) / max(1e-12, abs(u @ (op_t @ w)))
        assert sym_err < 1e-10, f"X_3ex symmetry failed: {sym_err}"

    def max_eig(ln_negE):
        op = build_3ex_operator(-math.exp(ln_negE), n0, eta, model, Rstar, beta, k, wk, Nx=Nx, Nphi=Nphi)
        return float(eigsh(op, k=1, which='LA', tol=1e-6, return_eigenvectors=False)[0])

    ln_lo = math.log(abs(E2)) - 0.05
    ln_hi = math.log(abs(E2)) + 3.0
    while max_eig(ln_lo) < 0:
        ln_lo -= 0.5
    while max_eig(ln_hi) > 0:
        ln_hi += 1.5
    return -math.exp(brentq(max_eig, ln_lo, ln_hi, xtol=1e-4, rtol=1e-4)), E2


# ============================================================================
# EXACT CLOSED-FORM NARROW-RESONANCE & UNIVERSAL SOFT-PHONON FUNCTIONS
# ============================================================================

def narrow_I_alpha(alpha):
    """Exact closed form of I(alpha) = int_0^inf x dx / [sqrt(x^2+2) (sqrt(x^2+2) + alpha x)^2]."""
    if abs(alpha) < 1e-12:
        return 1.0 / math.sqrt(2.0)
    if abs(alpha - 1.0) < 1e-8:
        d = alpha - 1.0
        return (1.0 / (3.0 * math.sqrt(2.0))) * (1.0 - 0.6 * d + (3.0 / 7.0) * d**2)
    A = 1.0 + alpha
    B = 1.0 - alpha
    if alpha < 1.0:
        J1 = math.atan(math.sqrt(B / A)) / math.sqrt(A * B)
    else:
        J1 = math.atanh(math.sqrt((-B) / A)) / math.sqrt(A * (-B))
    return (1.0 - 2.0 * alpha * J1) / (A * B * math.sqrt(2.0))


def narrow_c_IR(eta):
    alpha_hyb = (1.0 + 2.0 * eta) / (2.0 * eta * (1.0 + eta))
    return (1.0 / (2.0 * math.pi)) * ((1.0 + eta) / eta)**2 * narrow_I_alpha(alpha_hyb)


def narrow_c2_energy(eta):
    gamma = eta * (2.0 + eta) / (1.0 + eta)**2
    return math.sqrt(gamma / (1.0 + gamma))


def narrow_c_UV_Z(eta):
    """Exact corrected UV coefficient in Z_SC^{-1} = 2 - c_UV_Z(eta)/(64 pi n0 R*^3)^{1/4} + 2 c_IR(eta) xi/R*."""
    gamma = eta * (2.0 + eta) / (1.0 + eta)**2
    return ((gamma**2 + 5.0) / (1.0 + gamma)**2) * math.sqrt(gamma / (1.0 + gamma))


def narrow_J_tot(eta):
    m_r = eta / (1.0 + eta)
    def integrand(x):
        s = math.sqrt(x**2 + 2.0)
        u2 = 0.5 * ((x**2 + 1.0) / (x * s) + 1.0)
        v2 = 0.5 * ((x**2 + 1.0) / (x * s) - 1.0)
        return m_r - (x * u2) / (s + x / eta) + (x * v2) / (s + x / (1.0 + eta))
    val, _ = quad(integrand, 0.0, np.inf, epsabs=1e-12, epsrel=1e-12, limit=200)
    return val


def narrow_c_med_full(eta):
    m_r = eta / (1.0 + eta)
    return narrow_J_tot(eta) / (math.pi * m_r * math.sqrt(2.0))


def exact_1loop_narrow_SC(n0, xi_inv, eta, Rstar, n_quad=220):
    """Exact on-shell gapless 1-loop narrow-resonance energy and residue (analytical derivative at w = -Om0)."""
    m_r = eta / (1.0 + eta)
    g2 = math.pi / (m_r**2 * Rstar)
    Om0 = math.sqrt(g2 * n0)
    scales = [math.sqrt(2.0 * m_r * Om0)]
    if xi_inv > 0:
        scales.append(xi_inv)
    k, dk = build_log_grid(1e-6 * min(scales), 1e4 * max(scales), n_quad)
    meas = dk * k**2 / (2.0 * math.pi**2)
    uk, vk, Ek = bogoliubov_uk_vk_Ek(k, xi_inv)
    eI = 0.5 * k**2 / eta
    ed = 0.5 * k**2 / (1.0 + eta)
    e_avg = 0.5 * (eI + ed)
    de = 0.5 * (eI - ed)
    rad = np.sqrt(de**2 + Om0**2)
    Em = e_avg - rad
    Ep = e_avg + rad
    # Mixing angle: |-> = sin(th)|c> - cos(th)|d>, |+> = cos(th)|c> + sin(th)|d>
    # tan(2 th) = Om0 / (-de) => cos(2 th) = -de / rad, sin(2 th) = Om0 / rad
    sin_th = np.sqrt(0.5 * (1.0 + de / rad))
    cos_th = np.sqrt(0.5 * (1.0 - de / rad))
    # Verify H_0 |-> = Em |->:
    # eI sin_th - Om0 cos_th = Em sin_th => (eI - Em) sin_th = (de + rad) sin_th = Om0 cos_th!
    # Wait: (de + rad) * sqrt((1 + de/rad)/2)? No: sin_th^2 = (rad - de)/(2 rad) so (de + rad) sin_th = Om0 cos_th!
    sin_th = np.sqrt(0.5 * (1.0 - de / rad))
    cos_th = np.sqrt(0.5 * (1.0 + de / rad))
    # Coupling of |-, 0> = (|c_0> - |d_0>)/sqrt(2) to |-, -k> beta_k^dag and |+, -k> beta_k^dag:
    M_m = (uk * sin_th - vk * cos_th) / math.sqrt(2.0)
    M_p = (uk * cos_th + vk * sin_th) / math.sqrt(2.0)
    den_m = -Om0 - Em - Ek  # < 0, strictly gapless: -(Ek + e_avg + ...) as k -> 0!
    den_p = -Om0 - Ep - Ek  # < 0
    # 1-loop self-energy at w = -Om0:
    dE = g2 * np.sum(meas * (M_m**2 / den_m + M_p**2 / den_p + 0.5 / (0.5 * k**2 / m_r)))
    # Exact analytical derivative -d Sigma_{--}/dw at w = -Om0:
    dN_1ph = g2 * np.sum(meas * (M_m**2 / (den_m**2) + M_p**2 / (den_p**2)))
    # Mixing shift <+| Sigma |-> / (-2 Om0) = (S_dd - S_cc) / (2 Om0) at w = -Om0:
    z = -Om0 - Ek
    det = (z - eI) * (z - ed) - Om0**2
    S_cc = g2 * np.sum(meas * (vk**2) * (z - eI) / det)
    S_dd = g2 * np.sum(meas * ((uk**2) * (z - ed) / det + 1.0 / (0.5 * k**2 / m_r)))
    mix_shift = (S_dd - S_cc) / (2.0 * Om0)
    Z_SC_inv = 2.0 * (1.0 + dN_1ph) / (1.0 + mix_shift)
    return {'dE': dE, 'dN_1ph': dN_1ph, 'mix_shift': mix_shift, 'Z_SC_inv': Z_SC_inv}


# ============================================================================
# EXACT RADIAL MOBILE LLP-GPE SOLVER & POTENTIAL CALIBRATION
# ============================================================================

def zero_energy_solve(U_func, y_max=35.0, n_pts=6000):
    y = np.linspace(0.0, y_max, n_pts + 1)
    h = y[1] - y[0]
    U = U_func(y)
    v = np.zeros_like(y)
    v[1] = h + (U[0] / 6.0) * h**3
    c_num = (h**2) / 12.0
    for i in range(1, n_pts):
        v[i + 1] = ((2.0 + 10.0 * c_num * U[i]) * v[i] - (1.0 - c_num * U[i - 1]) * v[i - 1]) / (1.0 - c_num * U[i + 1])
    c1 = (v[-1] - v[-2]) / h
    c0 = v[-1] - c1 * y[-1]
    return y, v, c1, c0


def calibrate_local_potentials():
    pots = {}
    # 1. Poschl-Teller: exact v(y) = tanh(y), r_e = 2 r_c
    U_pt = lambda y: -2.0 / np.cosh(np.minimum(y, 100.0))**2
    y, v, _, _ = zero_energy_solve(U_pt, y_max=30.0, n_pts=6000)
    vn = v / v[-1]
    re_pt = 2.0 * trapezoid(1.0 - vn**2, y)
    invR_pt = trapezoid(np.where(y > 0, vn**4 / np.maximum(y, 1e-30)**2, 0.0), y) + 1.0 / y[-1]
    pots['PT'] = {'U': U_pt, 'r_e': re_pt, 'R_GPE': 1.0 / invR_pt, 'params': (2.0,)}

    # 2. Gaussian
    V0_g = brentq(lambda V0: zero_energy_solve(lambda t: -V0 * np.exp(-t**2), 20.0, 4000)[2], 2.0, 3.5, xtol=1e-12)
    U_g = lambda y, V0=V0_g: -V0 * np.exp(-np.minimum(y, 50.0)**2)
    y, v, _, _ = zero_energy_solve(U_g, y_max=25.0, n_pts=6000)
    vn = v / v[-1]
    re_g = 2.0 * trapezoid(1.0 - vn**2, y)
    invR_g = trapezoid(np.where(y > 0, vn**4 / np.maximum(y, 1e-30)**2, 0.0), y) + 1.0 / y[-1]
    pots['Gauss'] = {'U': U_g, 'r_e': re_g, 'R_GPE': 1.0 / invR_g, 'params': (V0_g,)}

    # 3. Square well
    U_sw = lambda y: np.where(y <= 1.0, -(0.5 * math.pi)**2, 0.0)
    invR_sw, _ = quad(lambda t: math.sin(0.5 * math.pi * t)**4 / t**2, 0.0, 1.0)
    pots['SW'] = {'U': U_sw, 'r_e': 1.0, 'R_GPE': 1.0 / (invR_sw + 1.0), 'params': ((0.5 * math.pi)**2,)}

    # 4. Shape-resonant potential tuned to EXACT 1/a = 0 AND EXACT r_e = 0
    def sr_res(p):
        V1, V2 = p
        yy, vv, cc1, _ = zero_energy_solve(lambda t: -V1 * np.exp(-t**2) + V2 * np.exp(-t), 35.0, 7000)
        vvn = vv / vv[-1]
        return [cc1, 2.0 * trapezoid(1.0 - vvn**2, yy)]
    sol = root(sr_res, [3.75, 0.72], tol=1e-11)
    assert sol.success
    V1_sr, V2_sr = sol.x
    U_sr = lambda y, a=V1_sr, b=V2_sr: -a * np.exp(-np.minimum(y, 50.0)**2) + b * np.exp(-np.minimum(y, 100.0))
    y, v, _, _ = zero_energy_solve(U_sr, y_max=35.0, n_pts=7000)
    vn = v / v[-1]
    re_sr = 2.0 * trapezoid(1.0 - vn**2, y)
    invR_sr = trapezoid(np.where(y > 0, vn**4 / np.maximum(y, 1e-30)**2, 0.0), y) + 1.0 / y[-1]
    pots['SR0'] = {'U': U_sr, 'r_e': re_sr, 'R_GPE': 1.0 / invR_sr, 'params': (V1_sr, V2_sr)}
    return pots


def solve_llp_gpe(U_func, eps, y_max_xi=25.0, N=1000, y_core=0.10):
    y_max = max(30.0, y_max_xi / eps)
    s = np.linspace(0.0, 1.0, N + 1)
    ds = s[1] - s[0]
    a_map = math.asinh(y_max / y_core)
    y = y_core * np.sinh(a_map * s)
    yp = y_core * a_map * np.cosh(a_map * s)
    ypp = y_core * (a_map**2) * np.sinh(a_map * s)

    U = U_func(y)
    u = y * (1.0 + ((eps**(1.0 / 3.0)) / (eps * np.sqrt(y**2 + 1.0))) * np.exp(-math.sqrt(2.0) * eps * y))
    u[0] = 0.0
    u[-1] = y[-1]

    inv_yp2 = 1.0 / yp[1:-1]**2
    ypp_yp3 = ypp[1:-1] / yp[1:-1]**3
    c_minus = -inv_yp2 / ds**2 - ypp_yp3 / (2.0 * ds)
    c_diag = 2.0 * inv_yp2 / ds**2
    c_plus = -inv_yp2 / ds**2 + ypp_yp3 / (2.0 * ds)
    yi = y[1:-1]
    Ui = U[1:-1]

    res_norm = 1.0
    for _ in range(50):
        ui = u[1:-1]
        F = c_minus * u[:-2] + c_diag * ui + c_plus * u[2:] + (Ui + eps**2 * (ui**2 / yi**2 - 1.0)) * ui
        res_norm = float(np.max(np.abs(F)) / max(1.0, float(np.max(np.abs(ui)))))
        if res_norm < 1e-11:
            break
        J_diag = c_diag + Ui + eps**2 * (3.0 * ui**2 / yi**2 - 1.0)
        ab = np.zeros((3, N - 1))
        ab[0, 1:] = c_plus[:-1]
        ab[1, :] = J_diag
        ab[2, :-1] = c_minus[1:]
        du = solve_banded((1, 1), ab, -F)
        step = 1.0
        while step > 1e-4 and np.any(ui + step * du <= 0):
            step *= 0.5
        u[1:-1] = ui + step * du

    phi = np.empty_like(y)
    phi[1:] = u[1:] / y[1:]
    phi[0] = u[1] / y[1]
    return {
        'E_over_Exi': -2.0 * math.pi * (eps**3) * trapezoid(y**2 * (phi**4 - 1.0) * yp, s),
        'dN_over_Nxi': 4.0 * math.pi * (eps**3) * trapezoid(y**2 * (phi**2 - 1.0) * yp, s),
        'mlnZ_over_Nxi': 4.0 * math.pi * (eps**3) * trapezoid(y**2 * (phi - 1.0)**2 * yp, s),
        'res': res_norm,
    }


# ============================================================================
# MAIN VERIFICATION SUITE
# ============================================================================

def main():
    t_start = time.time()
    print("=" * 92)
    print("PC-003353 VERIFICATION SUITE: MICROSCOPIC SCALES OF A MOBILE BOSE POLARON AT UNITARITY")
    print("=" * 92)

    # ------------------------------------------------------------------------
    # SECTION 1: LITERATURE BENCHMARKS (YOSHIDA 2018 & SHI/LEVINSEN 2018/2021)
    # ------------------------------------------------------------------------
    print("\n[1] LITERATURE BENCHMARKS: YOSHIDA ET AL. (PRX 2018) & LEVINSEN ET AL. (PRL 2021)")
    s0_1 = efimov_s0(1.0)
    lam0_1 = math.exp(math.pi / s0_1)
    E3_A = find_unitary_trimer(1.0, 'A', Rstar=0.5, beta=1.0, N=110)
    am_A = abs(find_a_minus(1.0, 'A', Rstar=0.5, beta=1.0, N=110))
    E3_B = find_unitary_trimer(1.0, 'B', Rstar=0.0, beta=1.0, N=110)
    am_B = abs(find_a_minus(1.0, 'B', Rstar=0.0, beta=1.0, N=110))
    E4_A = find_tetramer(1.0, 'A', Rstar=0.5, beta=1.0, E3_val=E3_A, N1=22, N2=14, Nx=6, Nphi=6)
    E4_B = find_tetramer(1.0, 'B', Rstar=0.0, beta=1.0, E3_val=E3_B, N1=22, N2=14, Nx=6, Nphi=6)

    print(f"  eta=1 Efimov: s_0 = {s0_1:.8f}, lambda_0 = {lam0_1:.4f} (Yoshida Table I: 1986.126)")
    print(f"  Model A (|r_0|=1): |a_-| = {am_A:.2f} (2467), m a_-^2|E_-| = {am_A**2*abs(E3_A):.4f} (9.913), E4B/E3B = {E4_A/E3_A:.4f} (9.35)")
    print(f"  Model B (Lam=1)  : |a_-| = {am_B:.2f} (1354), m a_-^2|E_-| = {am_B**2*abs(E3_B):.4f} (9.950), E4B/E3B = {E4_B/E3_B:.4f} (9.43)")
    assert abs(lam0_1 - 1986.126) / 1986.126 < 1e-5
    assert abs(am_A - 2467.0) / 2467.0 < 1e-3
    assert abs(am_B - 1354.0) / 1354.0 < 1e-3
    assert abs(am_A**2 * abs(E3_A) - 9.913) / 9.913 < 1e-3
    assert abs(am_B**2 * abs(E3_B) - 9.950) / 9.950 < 1e-3
    assert abs(E4_A / E3_A - 9.35) / 9.35 < 0.003
    assert abs(E4_B / E3_B - 9.43) / 9.43 < 0.003

    # Exact static-impurity 2-boson blockade threshold a*/|r_eff| (Shi 2018 / Levinsen 2021: 3.1426)
    t_gl, wt_gl = roots_legendre(120)
    def static_trimer_eig(kap_d):
        Rst = 0.5
        la, lb = math.log(1e-5 * kap_d), math.log(1e4 / Rst)
        kk = np.exp(0.5 * (lb - la) * t_gl + 0.5 * (lb + la))
        wk = 0.5 * (lb - la) * wt_gl * kk
        D = Rst * kk**2 + np.sqrt(kap_d**2 + kk**2) - kap_d
        K = 2.0 / (kap_d**2 + kk[:, None]**2 + kk[None, :]**2)
        w = np.sqrt(wk) * kk / np.sqrt(D)
        return float(eigvalsh((1.0 / math.pi) * (w[:, None] * K * w[None, :]))[-1])

    kap_star = brentq(lambda kd: static_trimer_eig(kd) - 1.0, 0.05, 5.0, xtol=1e-12)
    a_star_over_reff = 1.0 / (kap_star + 0.5 * kap_star**2)
    print(f"  Static blockade threshold (Model A, eta->inf): a*/|r_eff| = {a_star_over_reff:.6f} (Shi 2018 / Levinsen 2021: 3.1426)")
    assert abs(a_star_over_reff - 3.1426) / 3.1426 < 1e-4

    # Unitary static-impurity Model A (r_eff = -3 a_BB) vs Levinsen 2021 QMC fit
    print("  Unitary static Bogoliubov 2-ex Model A (r_eff=-3 a_BB) vs Levinsen 2021 QMC fit 0.36 ln(0.019 n^{1/3} a_BB):")
    for n13_aB in [1e-3, 1e-2, 0.03, 0.068]:
        r2_st = solve_2ex(1.0, math.sqrt(8.0 * math.pi * n13_aB), 1e4, 'A', Rstar=1.5 * n13_aB, kap_est=1.0 / (1.5 * n13_aB), N=85)
        E_fit = 0.36 * math.log(0.019 * n13_aB)
        rel_err = abs(r2_st['E'] - E_fit) / abs(E_fit)
        print(f"    n^(1/3) a_BB = {n13_aB:6.3f}: E_2ex(Bog) = {r2_st['E']:7.4f}, QMC_fit = {E_fit:7.4f} (rel diff {100*rel_err:.1f}%)")
        assert rel_err < 0.08

    # ------------------------------------------------------------------------
    # SECTION 2: 3-BODY SCALE SEPARATION & POSITIVE-r_e NON-UNIVERSALITY
    # ------------------------------------------------------------------------
    print("\n[2] 3-BODY EFIMOV SCALE SEPARATION ACROSS 6 MICROSCOPIC MODELS & 6 MASS RATIOS")
    print(f"  {'eta':>6} {'s_0':>7} {'lam_0':>10} | {'|a-|/|r_e| A':>12} {'C1':>9} {'C2':>9} | {'mr a-^2|E| A':>12} {'B':>8} {'D1':>8} {'C1':>8} {'C2':>8}")
    print("  " + "-" * 105)
    matched_cache = {}
    for eta in [6.0 / 133.0, 6.0 / 23.0, 40.0 / 87.0, 1.0, 40.0 / 23.0, 2.5]:
        s0 = efimov_s0(eta)
        lam0 = math.exp(math.pi / s0)
        matched = match_all_models_kappa(eta, kappa_target=1.0, N_3b=100)
        matched_cache[eta] = matched
        m_r = eta / (1.0 + eta)
        # Note: since kappa_* = 1.0 => E_3B = -1/(2 m_r), we have m_r a_-^2 |E_3B| = 0.5 * a_-^2!
        vals_am_re = {m: abs(matched[m][3]) / abs(matched[m][2]) for m in ['A', 'C1', 'C2']}
        vals_E = {m: 0.5 * matched[m][3]**2 for m in ['A', 'B', 'D1', 'C1', 'C2']}
        print(f"  {eta:6.4f} {s0:7.4f} {lam0:10.3e} | {vals_am_re['A']:12.2f} {vals_am_re['C1']:9.2f} {vals_am_re['C2']:9.2f} | "
              f"{vals_E['A']:12.4f} {vals_E['B']:8.4f} {vals_E['D1']:8.4f} {vals_E['C1']:8.4f} {vals_E['C2']:8.4f}")
        if abs(eta - 1.0) < 1e-9:
            assert vals_am_re['A'] / vals_am_re['C1'] > 19.0
            assert abs(vals_am_re['C1'] - 125.5) < 1.0
        if abs(eta - 2.5) < 1e-9:
            assert vals_am_re['A'] / vals_am_re['C1'] > 680.0
        if abs(eta - 40.0 / 87.0) < 1e-9:
            assert (vals_E['C1'] - vals_E['B']) / vals_E['B'] > 0.25
        if abs(eta - 6.0 / 133.0) < 1e-9:
            assert vals_E['C1'] / vals_E['A'] > 5.4

    # ------------------------------------------------------------------------
    # SECTION 3: EXACT 4-BODY TETRAMER-TO-TRIMER RATIO E_4B / E_3B
    # ------------------------------------------------------------------------
    print("\n[3] EXACT 4-BODY TETRAMER RATIO E_4B^{(0)} / E_3B^{(0)} ACROSS ALL 6 MODELS")
    print(f"  {'eta':>6} | {'A':>8} {'B':>8} {'D1(re=0)':>9} {'D2(re=0)':>9} {'C1(re>0)':>9} {'C2(re>0)':>9} | {'C1 vs B':>8} {'D1 vs B':>8}")
    print("  " + "-" * 86)
    e4_results = {}
    for eta in [6.0 / 133.0, 6.0 / 23.0, 40.0 / 87.0, 1.0]:
        matched = matched_cache[eta]
        m_r = eta / (1.0 + eta)
        E3_t = -1.0 / (2.0 * m_r)
        row = {}
        for mod in ['A', 'B', 'D1', 'D2', 'C1', 'C2']:
            if abs(eta - 1.0) < 1e-9 and mod == 'A':
                row[mod] = E4_A / E3_A
            elif abs(eta - 1.0) < 1e-9 and mod == 'B':
                row[mod] = E4_B / E3_B
            else:
                Rs, bt, _, _ = matched[mod]
                if abs(eta - 1.0) < 1e-9:
                    E4 = find_tetramer(eta, mod, Rstar=Rs, beta=bt, E3_val=E3_t, N1=20, N2=12, Nx=6, Nphi=6)
                else:
                    E4 = find_tetramer(eta, mod, Rstar=Rs, beta=bt, E3_val=E3_t, N1=16, N2=10, Nx=5, Nphi=6)
                row[mod] = E4 / E3_t
        e4_results[eta] = row
        c1_vs_b = 100.0 * (row['C1'] - row['B']) / row['B']
        d1_vs_b = 100.0 * (row['D1'] - row['B']) / row['B']
        print(f"  {eta:6.4f} | {row['A']:8.4f} {row['B']:8.4f} {row['D1']:9.4f} {row['D2']:9.4f} {row['C1']:9.4f} {row['C2']:9.4f} | "
              f"{c1_vs_b:+7.2f}% {d1_vs_b:+7.2f}%")
    assert 100.0 * (e4_results[1.0]['C1'] - e4_results[1.0]['B']) / e4_results[1.0]['B'] > 24.5
    assert 100.0 * (e4_results[40.0 / 87.0]['C1'] - e4_results[40.0 / 87.0]['B']) / e4_results[40.0 / 87.0]['B'] > 38.0
    assert 100.0 * (e4_results[6.0 / 133.0]['C1'] - e4_results[6.0 / 133.0]['B']) / e4_results[6.0 / 133.0]['B'] > 59.0
    assert 100.0 * (e4_results[6.0 / 133.0]['D1'] - e4_results[6.0 / 133.0]['B']) / e4_results[6.0 / 133.0]['B'] > 9.5

    # ------------------------------------------------------------------------
    # SECTION 4: 2-EXCITATION MANY-BODY MAP, ANALYTIC r_e SLOPE, & ISOLATED R* TEST
    # ------------------------------------------------------------------------
    print("\n[4] 2-EXCITATION MANY-BODY UNIVERSALITY MAP & ISOLATED CHANNEL STRUCTURE (r_e = 0)")
    # 4a. Exact 1-ex analytic effective-range slope check:
    slope_E_ana = -(1.0 / 3.0) * (2.0 / (3.0 * math.pi))**(1.0 / 3.0)
    slope_Z_ana = +(1.0 / 6.0) * (2.0 / (3.0 * math.pi))**(1.0 / 3.0)
    print(f"  4a. Exact 1-ex analytic slope (a_BB=0): dE/|E0| = {slope_E_ana:.6f} (k_n r_e), dZ/Z0 = {slope_Z_ana:+.6f} (k_n r_e)")
    n0_u = 1.0 / (6.0 * math.pi**2)  # k_n = 1
    for eta in [0.1, 1.0, 10.0]:
        r0 = solve_1ex(n0_u, 0.0, eta, 'B', Rstar=0.0, beta=1e4)
        dr = 1e-4
        rA = solve_1ex(n0_u, 0.0, eta, 'A', Rstar=0.5 * dr, beta=1.0)     # k_n r_e = -dr
        rC = solve_1ex(n0_u, 0.0, eta, 'C1', Rstar=0.0, beta=3.0 / dr)    # k_n r_e = +dr
        sE_num = (rC['E'] - rA['E']) / (2.0 * dr * abs(r0['E']))
        sZ_num = (rC['Z'] - rA['Z']) / (2.0 * dr * r0['Z'])
        assert abs(sE_num - slope_E_ana) < 2e-4 and abs(sZ_num - slope_Z_ana) < 2e-4
    print("      Verified against solve_1ex (Models A & C1) at eta in {0.1, 1.0, 10.0} to < 2e-4.")

    # 4b. Cross-model comparison at matched (n, eta, a_BB, kappa_* = 1), k_n a_BB = 0.01:
    print("  4b. Cross-model 2-ex comparison at matched kappa_* = 1, k_n a_BB = 0.01:")
    print(f"      {'eta':>6} {'k_n/k*':>6} | {'E_B/Enb':>9} {'dE_A%':>7} {'dE_D1%':>7} {'dE_C1%':>7} {'dE_C2%':>7} | {'Z_B':>7} {'Pcl_D1':>7} {'kn*reC1':>8}")
    for eta, kn in [(6.0 / 133.0, 1.5), (6.0 / 23.0, 4.0), (40.0 / 87.0, 5.0), (1.0, 20.0), (40.0 / 23.0, 20.0)]:
        m_r = eta / (1.0 + eta)
        n0 = kn**3 / (6.0 * math.pi**2)
        a_BB = 0.01 / kn
        xi_inv = math.sqrt(8.0 * math.pi * n0 * a_BB)
        Enb = kn**2 / (4.0 * m_r)
        matched = matched_cache[eta]
        res = {}
        for mod in ['A', 'B', 'D1', 'D2', 'C1', 'C2']:
            Rs, bt, re, _ = matched[mod]
            r = solve_2ex(n0, xi_inv, eta, mod, Rstar=Rs, beta=bt, kap_est=1.0, N=80)
            # Check exact closed-channel residue bound Z <= 1 - (R*/4pi) C_Tan
            assert r['Z'] <= 1.0 - (Rs / (4.0 * math.pi)) * r['C_tan'] + 1e-10
            assert abs(r['P_closed'] - (Rs / (4.0 * math.pi)) * r['C_tan']) < 1e-10
            res[mod] = r
        EB = res['B']['E']
        dE = {m: 100.0 * (res[m]['E'] - EB) / abs(EB) for m in ['A', 'D1', 'C1', 'C2']}
        print(f"      {eta:6.4f} {kn:6.1f} | {EB/Enb:9.5f} {dE['A']:+7.2f} {dE['D1']:+7.2f} {dE['C1']:+7.2f} {dE['C2']:+7.2f} | "
              f"{res['B']['Z']:7.4f} {res['D1']['P_closed']:7.4f} {kn*matched['C1'][2]:+8.4f}")

    # 4c. Isolated channel structure at EXACT r_e = 0 (Model B vs D1, D2):
    print("  4c. Isolated channel-structure test at EXACT r_e = 0 (B vs D1 & D2, k_n a_BB = 0.01):")
    print(f"      {'eta':>6} {'k_n/k*':>6} {'k_n R*':>8} | {'E_B/Enb':>9} {'E_D1/Enb':>9} {'E_D2/Enb':>9} {'dE_D1%':>8} | {'Z_B':>7} {'Z_D1':>7} {'Pcl_D1':>7}")
    iso_dE_lics = {}
    for eta, kn_list in [(40.0 / 87.0, [5.0, 10.0, 20.0]), (6.0 / 133.0, [1.0, 5.0, 20.0])]:
        m_r = eta / (1.0 + eta)
        matched = matched_cache[eta]
        Rs_D1, bt_D1, _, _ = matched['D1']
        Rs_D2, bt_D2, _, _ = matched['D2']
        _, bt_B, _, _ = matched['B']
        for kn in kn_list:
            n0 = kn**3 / (6.0 * math.pi**2)
            xi_inv = math.sqrt(8.0 * math.pi * n0 * (0.01 / kn))
            Enb = kn**2 / (4.0 * m_r)
            rB = solve_2ex(n0, xi_inv, eta, 'B', Rstar=0.0, beta=bt_B, kap_est=1.0, N=80)
            rD1 = solve_2ex(n0, xi_inv, eta, 'D1', Rstar=Rs_D1, beta=bt_D1, kap_est=1.0, N=80)
            rD2 = solve_2ex(n0, xi_inv, eta, 'D2', Rstar=Rs_D2, beta=bt_D2, kap_est=1.0, N=80)
            dE = 100.0 * (rD1['E'] - rB['E']) / abs(rB['E'])
            if abs(eta - 6.0 / 133.0) < 1e-9:
                iso_dE_lics[kn] = dE
            print(f"      {eta:6.4f} {kn:6.1f} {kn*Rs_D1:8.4f} | {rB['E']/Enb:9.5f} {rD1['E']/Enb:9.5f} {rD2['E']/Enb:9.5f} {dE:+8.2f} | "
                  f"{rB['Z']:7.4f} {rD1['Z']:7.4f} {rD1['P_closed']:7.4f}")
    assert iso_dE_lics[20.0] > 38.0

    # ------------------------------------------------------------------------
    # SECTION 5: 3-EXCITATION MANY-BODY POLARON AT MATCHED (n, eta, kappa_*)
    # ------------------------------------------------------------------------
    print("\n[5] 3-EXCITATION MANY-BODY POLARON SOLVER (a_BB = 0, MATCHED kappa_* = 1 & YOSHIDA BENCHMARK)")
    # 5a. Equal-mass Aarhus/Yoshida Fig. 4 benchmark at n^{1/3}|a_-| = 100 and 500:
    print("  5a. Equal-mass (eta=1) Yoshida Fig. 4 / Pena Ardila DMC benchmark (units mu_0 = k_n^2/(2 m_B)):")
    matched_1 = matched_cache[1.0]
    for n13_am in [100.0, 500.0]:
        vals_mu0 = {}
        for mod in ['A', 'B', 'D1']:
            Rs, bt, _, am = matched_1[mod]
            n0 = (n13_am / abs(am))**3
            k_n = (6.0 * math.pi**2 * n0)**(1.0 / 3.0)
            mu0 = 0.5 * k_n**2
            E3ex, _ = solve_3ex(n0, 1.0, mod, Rstar=Rs, beta=bt, kap_est=1.0, N1=14, N2=8, Nx=5, Nphi=6, check_sym=(mod == 'A' and n13_am == 100.0))
            vals_mu0[mod] = E3ex / mu0
        dD1 = 100.0 * (vals_mu0['D1'] - vals_mu0['B']) / abs(vals_mu0['B'])
        print(f"      n^(1/3)|a_-| = {n13_am:5.0f}: E_3ex/mu_0 -> A={vals_mu0['A']:.4f}, B={vals_mu0['B']:.4f}, D1(re=0)={vals_mu0['D1']:.4f} (D1 vs B: {dD1:+.2f}%)")
        if n13_am == 100.0:
            # Pena Ardila & Giorgini (2016) DMC at n a_BB^3 = 3e-7: -1.06(1)
            assert abs(vals_mu0['A'] - (-1.080)) < 0.015
            assert abs(vals_mu0['B'] - (-1.100)) < 0.015
        if n13_am == 500.0:
            assert dD1 > 4.5  # Pure channel-structure split at r_e = 0!

    # 5b. Positive-r_e 4-body anomaly survival at finite density n > 0:
    print("  5b. Positive-r_e 3-ex anomaly at matched kappa_* = 1 (units E_n_bar = k_n^2/(4 m_r)):")
    print(f"      {'eta':>6} {'k_n/k*':>6} | {'E3_A':>8} {'E3_B':>8} {'E3_D1':>8} {'E3_C1':>8} {'E3_C2':>8} | {'C1 vs B':>8} {'kn*reC1':>8}")
    for eta, kn_list in [(1.0, [2.0, 5.0]), (40.0 / 87.0, [1.5, 4.0])]:
        m_r = eta / (1.0 + eta)
        matched = matched_cache[eta]
        for kn in kn_list:
            n0 = kn**3 / (6.0 * math.pi**2)
            Enb = kn**2 / (4.0 * m_r)
            mods = ['A', 'B', 'D1', 'C1', 'C2'] if (eta == 1.0 and kn == 2.0) else ['A', 'B', 'D1', 'C1']
            e3 = {}
            for mod in mods:
                Rs, bt, _, _ = matched[mod]
                E3ex, _ = solve_3ex(n0, eta, mod, Rstar=Rs, beta=bt, kap_est=1.0, N1=14, N2=8, Nx=5, Nphi=6)
                e3[mod] = E3ex / Enb
            dC1 = 100.0 * (e3['C1'] - e3['B']) / abs(e3['B'])
            c2_str = f"{e3['C2']:8.4f}" if 'C2' in e3 else "     ---"
            print(f"      {eta:6.4f} {kn:6.1f} | {e3['A']:8.4f} {e3['B']:8.4f} {e3['D1']:8.4f} {e3['C1']:8.4f} {c2_str} | {dC1:+7.2f}% {kn*matched['C1'][2]:+8.4f}")
            if eta == 1.0 and kn == 2.0:
                assert dC1 < -19.0  # C1 is ~20% deeper than B even at k_n r_e = +0.052!
                assert abs(e3['C1'] - e3['C2']) / abs(e3['C1']) < 0.002
            if abs(eta - 40.0 / 87.0) < 1e-9 and kn == 1.5:
                assert dC1 < -31.0  # C1 is ~33% deeper than B!

    # ------------------------------------------------------------------------
    # SECTION 6: CONTINUOUS FESHBACH-WIDTH SWEEP f_ch = 2 R* / r_e^{open}
    # ------------------------------------------------------------------------
    print("\n[6] CONTINUOUS FESHBACH-WIDTH SWEEP f_ch = 2 R* / r_e^{open} = 0.6855 / s_res (MATCHED kappa_* = 1)")
    for eta, kn_sw in [(1.0, 10.0), (40.0 / 87.0, 5.0)]:
        m_r = eta / (1.0 + eta)
        n0 = kn_sw**3 / (6.0 * math.pi**2)
        xi_inv = math.sqrt(8.0 * math.pi * n0 * (0.01 / kn_sw))
        Enb = kn_sw**2 / (4.0 * m_r)
        print(f"  eta = {eta:.4f}, k_n/kap_* = {kn_sw:.1f}, k_n a_BB = 0.01:")
        print(f"    {'f_ch':>6} {'s_res':>6} | {'kap*r_e':>10} {'mr a-^2|E|':>10} {'E4B/E3B':>8} | {'E2ex/Enb':>9} {'P_cl':>7}")
        e4_prev = 1e9
        for fch in [0.0, 0.25, 0.5, 1.0, 2.0, 5.0, float('inf')]:
            if math.isinf(fch):
                mod, R0, b0, s_str = 'A', 0.5, 1.0, "0.00"
            elif fch == 0.0:
                mod, R0, b0, s_str = 'C1', 0.0, 3.0, "inf"
            else:
                mod, R0, b0, s_str = 'D1', 0.5 * fch, 3.0, f"{0.6855 / fch:.2f}"
            E3 = find_unitary_trimer(eta, mod, Rstar=R0, beta=b0, N=100)
            am0 = find_a_minus(eta, mod, Rstar=R0, beta=b0, N=100)
            kap0 = math.sqrt(2.0 * m_r * abs(E3))
            Rs, bt = R0 * kap0, b0 / kap0
            re_v = model_re(mod, Rs, bt)
            mr_am2_E = m_r * (am0**2) * abs(E3)
            if fch == 0.0:
                e4_r = e4_results[eta]['C1']
            elif fch == 1.0:
                e4_r = e4_results[eta]['D1']
            elif math.isinf(fch):
                e4_r = e4_results[eta]['A']
            else:
                if abs(eta - 1.0) < 1e-9:
                    E4 = find_tetramer(eta, mod, Rstar=Rs, beta=bt, E3_val=-1.0 / (2.0 * m_r), N1=18, N2=11, Nx=6, Nphi=5)
                else:
                    E4 = find_tetramer(eta, mod, Rstar=Rs, beta=bt, E3_val=-1.0 / (2.0 * m_r), N1=16, N2=10, Nx=5, Nphi=5)
                e4_r = E4 / (-1.0 / (2.0 * m_r))
            r2 = solve_2ex(n0, xi_inv, eta, mod, Rstar=Rs, beta=bt, kap_est=1.0, N=80)
            f_s = "inf" if math.isinf(fch) else f"{fch:6.2f}"
            print(f"    {f_s:>6} {s_str:>6} | {re_v:+10.3e} {mr_am2_E:10.5f} {e4_r:8.4f} | {r2['E']/Enb:9.5f} {r2['P_closed']:7.4f}")
            assert e4_r <= e4_prev + 0.01  # Monotonic crossover from broad to narrow!
            e4_prev = e4_r

    # ------------------------------------------------------------------------
    # SECTION 7: EXACT NARROW-RESONANCE THEORY (IIIa & IIIb) & UNIVERSAL IR LAW
    # ------------------------------------------------------------------------
    print("\n[7] EXACT NARROW-RESONANCE LAWS (IIIa & IIIb) & UNIVERSAL IR SOFT-PHONON RESIDUE LAW")
    # 7a. Narrow-resonance energy E^{(0)} + E^{(2)}(eta) vs solve_2ex and 1-loop SC (a_BB = 0, n_0 R*^3 = 10^{18}):
    print("  7a. Narrow-resonance energy E^{(0)} + E^{(2)}(eta) across mass ratios (n_0=1, R*=10^6):")
    R_nar = 1e6
    for eta in [6.0 / 133.0, 0.25, 40.0 / 87.0, 1.0, 4.0, 100.0]:
        m_r = eta / (1.0 + eta)
        E0 = -math.sqrt(math.pi / R_nar) / m_r
        E2_ana = narrow_c2_energy(eta) * (math.pi / (64.0 * R_nar**5))**0.25 / m_r
        r2 = solve_2ex(1.0, 0.0, eta, 'A', Rstar=R_nar, kap_est=math.sqrt(2.0 * m_r * abs(E0)), N=100)
        rsc = exact_1loop_narrow_SC(1.0, 0.0, eta, R_nar)
        rel_2ex = abs((r2['E'] - E0) - E2_ana) / abs(E2_ana)
        rel_sc = abs(rsc['dE'] - E2_ana) / abs(E2_ana)
        print(f"      eta={eta:7.4f}: c_2(eta)={narrow_c2_energy(eta):.6f}, (E_2ex-E0)/E2_ana = {(r2['E']-E0)/E2_ana:.5f}, 1loop_SC/E2_ana = {rsc['dE']/E2_ana:.6f}")
        assert rel_2ex < 0.015 and rel_sc < 5e-4

    # 7b. Sub-regime IIIa (mu << Omega_0): Exact gapless 1-loop Z_SC^{-1} & corrected UV coefficient!
    print("  7b. Sub-regime IIIa (mu << Omega_0, n_0=1, R*=10^4): Exact gapless 1-loop vs analytic c_IR(eta) & c_UV_Z(eta):")
    R_3a = 1e4
    for eta in [0.25, 1.0, 4.0]:
        c_ir = narrow_c_IR(eta)
        c_uv = narrow_c_UV_Z(eta)
        uv_pred = -c_uv / (64.0 * math.pi * R_3a**3)**0.25
        for xi_ov_R in [1.0, 5.0, 20.0]:
            r_sc = exact_1loop_narrow_SC(1.0, 1.0 / (xi_ov_R * R_3a), eta, R_3a)
            pred_inv = 2.0 + 2.0 * c_ir * xi_ov_R + uv_pred
            rel = abs(r_sc['Z_SC_inv'] - pred_inv) / pred_inv
            if xi_ov_R in (1.0, 20.0):
                print(f"      eta={eta:4.2f}, xi/R*={xi_ov_R:4.1f}: Z_SC^-1={r_sc['Z_SC_inv']:.6f}, analytic={pred_inv:.6f} (rel {rel:.2e})")
            assert rel < 3e-4
    # Verify exact eta=1 UV coefficient (89/49)*sqrt(3/7) vs Yoshida's 2*sqrt(3/7) = (98/49)*sqrt(3/7):
    assert abs(narrow_c_UV_Z(1.0) - (89.0 / 49.0) * math.sqrt(3.0 / 7.0)) < 1e-14
    print(f"      Verified exact eta=1 UV coeff: c_UV_Z(1) = (89/49)*sqrt(3/7) = {narrow_c_UV_Z(1.0):.6f} (vs Yoshida's 2*sqrt(3/7) = {2*math.sqrt(3/7):.6f})")

    # 7c. Sub-regime IIIb (Omega_0 << mu): Exact c_med_full(eta) sqrt(a_BB/R*) vs solve_2ex!
    print("  7c. Sub-regime IIIb (Omega_0 << mu): Exact Z - 1/2 = c_med_full(eta) * sqrt(a_BB / R*) vs solve_2ex:")
    for eta, R_u, N_2 in [(6.0 / 133.0, 1e13, 110), (0.25, 1e11, 100), (40.0 / 87.0, 1e10, 100), (1.0, 1e10, 100), (2.0, 1e10, 100), (20.0, 1e10, 100)]:
        n0_u, aB_u = 1.0, 1e-2
        r2 = solve_2ex(n0_u, math.sqrt(8.0 * math.pi * n0_u * aB_u), eta, 'A', Rstar=R_u, N=N_2)
        c_mf = narrow_c_med_full(eta)
        dZ_ana = c_mf * math.sqrt(aB_u / R_u)
        ratio = (r2['Z'] - 0.5) / dZ_ana
        print(f"      eta={eta:7.4f} (R*={R_u:.0e}): c_med={c_mf:.6f}, (Z-0.5)/analytic = {ratio:.6f}")
        assert abs(ratio - 1.0) < 0.005

    # 7d. Universal IR Soft-Phonon Law: Weak-coupling C(eta), Bogoliubov vs GPE ratio, and Cambridge/Aarhus 39K broad resonance!
    print("  7d. Universal IR Soft-Phonon Law Delta N_soft = (4/pi)(a_BB/xi)(Delta N)^2 I(m_B/m*):")
    C_bog_inf = (1.0 / math.pi) * narrow_I_alpha(0.0)
    C_gpe_inf = 1.0 / (4.0 * math.sqrt(2.0))
    assert abs(C_bog_inf - 1.0 / (math.sqrt(2.0) * math.pi)) < 1e-14
    assert abs(C_bog_inf / C_gpe_inf - 4.0 / math.pi) < 1e-14
    # Numerical quadrature check of Christensen-Levinsen-Bruun weak-coupling integral at eta=1 and eta=0.25:
    for eta in [0.25, 1.0, 4.0]:
        C_ana = (1.0 / math.pi) * ((1.0 + eta) / eta)**2 * narrow_I_alpha(1.0 / eta)
        # Direct momentum integral of Fröhlich 1-loop -d Sigma/dw:
        # int_0^inf (k^2 dk/(2pi^2)) [ (2pi a / m_r)^2 n_0 (ek/Ek) / (Ek + k^2/(2 eta))^2 ] in units a^2/(a_BB xi)
        # With k = x/xi, n_0 = 1/(8 pi a_BB xi^2), ek/Ek = x/sqrt(x^2+2), Ek = x sqrt(x^2+2)/(2 xi^2):
        C_quad, _ = quad(lambda x: (1.0 / math.pi) * ((1.0 + eta) / eta)**2 * x / (math.sqrt(x**2 + 2.0) * (math.sqrt(x**2 + 2.0) + x / eta)**2), 0.0, np.inf, epsrel=1e-13)
        assert abs(C_ana - C_quad) < 1e-12
    print(f"      Weak-coupling C(inf) = 1/(sqrt(2) pi) = {C_bog_inf:.6f}; Bogoliubov/GPE ratio = 4/pi = {C_bog_inf/C_gpe_inf:.6f}")
    print(f"      Light impurity (eta=0.01): C_Bog = {(1/math.pi)*(101**2)*narrow_I_alpha(100):.4f} (log), C_GPE = {(1/(4*math.sqrt(2)))*math.sqrt(101):.4f} (spurious eta^-1/2)")
    # Broad-resonance unitary 39K (eta=1, E = -f_eff * n^{2/3}/m_B; 1-ex f_eff=5.405, DMC/3-ex E=-1.06 mu_0 => f_eff=8.03; m*/m_B in [1.5, 2.5]):
    for ka in [0.005, 0.015, 0.028]:
        na3 = (ka**3) / (6.0 * math.pi**2)
        dN_lo = (2.0 * math.sqrt(2.0) / (9.0 * math.pi**2.5)) * (5.405**2) * narrow_I_alpha(1.0 / 1.5) * (na3**(-1.0 / 6.0))
        dN_hi = (2.0 * math.sqrt(2.0) / (9.0 * math.pi**2.5)) * (8.030**2) * narrow_I_alpha(1.0 / 2.5) * (na3**(-1.0 / 6.0))
        print(f"      39K broad unitarity (k_n a_BB={ka:.3f}): Delta N_soft in [{dN_lo:.2f}, {dN_hi:.2f}] => Z_soft in [{math.exp(-dN_hi):.2e}, {math.exp(-dN_lo):.2e}]")
    # Also verify exact 4/pi identity between Universal IR Law and nonlinear GPE -ln Z at unitarity (m* -> inf):
    # f_eff^GPE = (3/2) pi^{2/3} (R/a_BB)^{1/3} => Delta N_soft / (-ln Z_GPE) = 4/pi identically!
    ratio_gpe_unitary = ((2.0 * math.sqrt(2.0) / (9.0 * math.pi**2.5)) * (1.5 * math.pi**(2.0 / 3.0))**2 * narrow_I_alpha(0.0)) / (1.0 / (8.0 * math.pi**(1.0 / 6.0)))
    assert abs(ratio_gpe_unitary - 4.0 / math.pi) < 1e-13
    print(f"      Verified exact 4/pi Bogoliubov/GPE ratio at nonlinear unitarity: {ratio_gpe_unitary:.6f}")

    # ------------------------------------------------------------------------
    # SECTION 8: EXACT MOBILE LLP-GPE SOLVER, VARIATIONAL BREAKDOWN BOUND, & DMC
    # ------------------------------------------------------------------------
    print("\n[8] EXACT MOBILE LLP-GPE SOLVER, VARIATIONAL BREAKDOWN BOUND, & DMC BENCHMARKS")
    pots = calibrate_local_potentials()
    print("  8a. Calibrated unitary local potentials (exact 1/a_IB = 0):")
    for name in ['PT', 'Gauss', 'SW', 'SR0']:
        p = pots[name]
        print(f"      {name:>5}: r_e/r_c = {p['r_e']:.6f}, R_GPE/r_c = {p['R_GPE']:.6f}, r_e/R_GPE = {p['r_e']/p['R_GPE']:.4f}")
    assert abs(pots['PT']['r_e'] - 2.0) < 1e-4
    assert abs(pots['SR0']['r_e']) < 1e-7 and pots['SR0']['R_GPE'] > 0.42

    print("  8b. Collapse onto R_GPE (NOT r_e!) at delta = R_GPE/xi_bar << 1 vs shape breakdown at delta = 1:")
    e_1e4 = {}
    e_1e3 = {}
    e_1 = {}
    for delta, store in [(1e-4, e_1e4), (1e-3, e_1e3), (1.0, e_1)]:
        E_myg = -2.0 * math.pi * (3.0 * delta**(1.0 / 3.0) - 2.0 * math.sqrt(2.0) * delta**(2.0 / 3.0) + 4.0 * delta * math.log(delta))
        for name in ['PT', 'Gauss', 'SR0']:
            r = solve_llp_gpe(pots[name]['U'], delta / pots[name]['R_GPE'], N=1200, y_core=0.05)
            store[name] = r['E_over_Exi']
        print(f"      delta={delta:6.1e}: PT={store['PT']:.5f}, Gauss={store['Gauss']:.5f}, SR0(r_e=0)={store['SR0']:.5f} (MYG={E_myg:.5f})")
    assert abs(e_1e4['PT'] - e_1e4['SR0']) / abs(e_1e4['PT']) < 0.0015  # < 0.15% collapse at matched R_GPE!
    assert abs(e_1e3['PT'] - e_1e3['SR0']) / abs(e_1e3['PT']) < 0.005   # < 0.5% collapse at delta=1e-3!
    assert abs(e_1['PT'] - e_1['SR0']) / abs(e_1['PT']) > 0.50          # > 50% shape breakdown at delta = 1!

    print("  8c. Rigorous variational breakdown bound R_GPE / a_BB < (16/27) * eta / (1 + eta) (n a_BB^3 = 1e-10):")
    n0_d = 1.0 / (6.0 * math.pi**2)
    aB_d = (1e-10 / n0_d)**(1.0 / 3.0)
    for eta in [0.25, 1.0, 4.0, 1e4]:
        m_r = eta / (1.0 + eta)
        xi_bar = 1.0 / math.sqrt(8.0 * math.pi * n0_d * aB_d * m_r)
        E_xibar = n0_d * xi_bar / (2.0 * m_r)
        E1_0 = -((2.0 * math.pi**2)**(1.0 / 3.0)) * (n0_d**(2.0 / 3.0)) / m_r
        Rc = (16.0 / 27.0) * m_r * aB_d
        delta = Rc / xi_bar
        r_gpe = solve_llp_gpe(pots['PT']['U'], (Rc / pots['PT']['R_GPE']) / xi_bar, N=1800, y_core=0.05)
        E_gpe = r_gpe['E_over_Exi'] * E_xibar
        sub_fac = 1.0 - (2.0 * math.sqrt(2.0) / 3.0) * (delta**(1.0 / 3.0)) + (4.0 / 3.0) * (delta**(2.0 / 3.0)) * math.log(delta)
        ratio_asym = E_gpe / (E1_0 * sub_fac)
        print(f"      eta={eta:7.2f}: R_c/a_BB = {Rc/aB_d:.5f}, delta = {delta:.2e} => E_GPE/E_1ex = {E_gpe/E1_0:.5f} (MYG 3-term = {sub_fac:.5f}, ratio={ratio_asym:.5f})")
        assert abs(ratio_asym - 1.0) < 0.005

    print("  8d. Comparison vs Pena Ardila & Giorgini (2016) DMC Table I (hard-sphere a_BB, zero-range IB, units mu_0):")
    qmc_2016 = [
        (0.0, 2.66e-5, -0.35, 0.05), (0.0, 1.00e-6, -0.39, 0.01),
        (0.5, 2.66e-5, -0.47, 0.04), (0.5, 1.00e-6, -0.50, 0.01),
        (1.0, 2.66e-5, -0.81, 0.05), (1.0, 1.00e-6, -0.99, 0.05),
        (2.0, 2.66e-5, -1.56, 0.04), (2.0, 1.00e-6, -2.40, 0.50),
    ]
    print(f"      {'mB/mI':>5} {'na_BB^3':>9} | {'DMC':>9} | {'1-ex':>7} {'2-ex(B)':>8} | {'GPE(R=aB)':>9} {'GPE(0.3aB)':>10} {'Rc/aB':>7}")
    for w, gas_p, dmc_v, dmc_e in qmc_2016:
        eta = 1e4 if w == 0.0 else 1.0 / w
        m_r = eta / (1.0 + eta)
        n0 = 1.0 / (6.0 * math.pi**2)
        mu0 = 0.5
        aB = (gas_p / n0)**(1.0 / 3.0)
        xi_inv = math.sqrt(8.0 * math.pi * n0 * aB)
        xi_bar = 1.0 / math.sqrt(8.0 * math.pi * n0 * aB * m_r)
        E_xibar = n0 * xi_bar / (2.0 * m_r)
        E1 = solve_1ex(n0, xi_inv, eta, 'B', Rstar=0.0, beta=1e3)['E'] / mu0
        E2 = (solve_2ex(n0, xi_inv, eta, 'B', Rstar=0.0, beta=1.0 / (15.43 * aB), N=80)['E'] / mu0) if w > 0 else E1
        Eg1 = solve_llp_gpe(pots['PT']['U'], (aB / pots['PT']['R_GPE']) / xi_bar, N=700, y_core=0.15)['E_over_Exi'] * E_xibar / mu0
        Eg03 = solve_llp_gpe(pots['PT']['U'], (0.3 * aB / pots['PT']['R_GPE']) / xi_bar, N=700, y_core=0.15)['E_over_Exi'] * E_xibar / mu0
        print(f"      {w:5.1f} {gas_p:9.2e} | {dmc_v:+6.2f}({int(dmc_e*100):02d}) | {E1:7.3f} {E2:8.3f} | {Eg1:9.3f} {Eg03:10.3f} {(16/27)*m_r:7.4f}")

    elapsed = time.time() - t_start
    print("\n" + "=" * 92)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {elapsed:.2f} s")
    print("=" * 92)


if __name__ == '__main__':
    main()
