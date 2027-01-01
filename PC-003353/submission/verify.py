#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-003353 (PC-3353):
"Which microscopic scales govern a mobile Bose polaron at unitarity?"

Self-contained Python 3 script using ONLY stdlib, numpy, and scipy (no network).
Reproduces every numerical table, analytic limit, literature benchmark,
quantitative deviation contour, mobile Regime IV direct-V_BB calculation,
3-excitation residue Z_3ex, and assertion reported in SOLUTION.md.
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
# SHARED PRIMITIVES: 6 MICROSCOPIC IB MODELS, REPULSIVE V_BB, & BOGOLIUBOV
# Units: hbar = 1, m_B = 1, m_I = eta, m_r = eta / (1 + eta), M_d = 1 + eta.
# IB Models:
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


def tau_BB_inv(p_sq, a_BB, bb_model='yam', beta_B=2.0):
    """
    Vacuum inverse BB T-matrix tau_BB^{-1}(-p^2) for two identical bosons (m_B = 1, m_r,BB = 1/2).
    Purely repulsive separable potentials:
      yam   (beta_B * a_BB <= 2)       : r_BB = 3/beta_B >= 1.5 a_BB, strictly > 0 for all p >= 0.
      gauss (beta_B * a_BB <= sqrt(pi)): r_BB = 4/(sqrt(pi) beta_B) >= (4/pi) a_BB, strictly > 0.
    """
    p = np.sqrt(np.maximum(p_sq, 0.0))
    if bb_model == 'yam':
        x = p / beta_B
        return (1.0 / (4.0 * math.pi)) * (1.0 / a_BB - p * (1.0 + 0.5 * x) / (1.0 + x)**2)
    elif bb_model == 'gauss':
        x = p / beta_B
        return (1.0 / (4.0 * math.pi)) * (1.0 / a_BB - p * erfcx(x))
    raise ValueError(bb_model)


def chi_B_from_sq(q_sq, bb_model='yam', beta_B=2.0):
    if bb_model == 'yam':
        return 1.0 / (1.0 + q_sq / (beta_B**2))
    elif bb_model == 'gauss':
        return np.exp(-0.5 * q_sq / (beta_B**2))
    raise ValueError(bb_model)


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
    k_max = beta if model == 'B' else max(600.0 * uv / math.sqrt(m_r), 150.0 * kap_E, 1e-12)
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
    ln_hi = math.log(5.0 * uv)
    ln_lo = math.log(max(uv / (50.0 * lam0), 1e-18 * uv))
    # Locate the ground-trimer bracket quickly on a coarse grid, then refine at full N.
    N_br = min(N, 55)
    grid = np.linspace(ln_hi, ln_lo, 90)
    prev_x = grid[0]
    prev_v = stm_max_eig(-math.exp(2.0 * prev_x) / (2.0 * m_r), 0.0, eta, model, Rstar, beta, N=N_br) - 1.0
    for x in grid[1:]:
        v = stm_max_eig(-math.exp(2.0 * x) / (2.0 * m_r), 0.0, eta, model, Rstar, beta, N=N_br) - 1.0
        if not np.isnan(prev_v) and not np.isnan(v) and prev_v < 0.0 and v > 0.0:
            lo_f = min(prev_x, x) - 0.15
            hi_f = max(prev_x, x) + 0.15
            while stm_max_eig(-math.exp(2.0 * hi_f) / (2.0 * m_r), 0.0, eta, model, Rstar, beta, N=N) - 1.0 >= 0.0:
                hi_f += 0.25
            while stm_max_eig(-math.exp(2.0 * lo_f) / (2.0 * m_r), 0.0, eta, model, Rstar, beta, N=N) - 1.0 <= 0.0:
                lo_f -= 0.25
            root_x = brentq(
                lambda y: stm_max_eig(-math.exp(2.0 * y) / (2.0 * m_r), 0.0, eta, model, Rstar, beta, N=N) - 1.0,
                lo_f, hi_f, xtol=1e-11, rtol=1e-11
            )
            return -math.exp(2.0 * root_x) / (2.0 * m_r)
        prev_x, prev_v = x, v
    raise RuntimeError(f"Ground trimer not found for eta={eta}, model={model}")


def find_a_minus(eta, model, Rstar=0.0, beta=1.0, N=100):
    """Exact negative scattering length a_- < 0 where ground Efimov trimer hits E = 0."""
    m_r = eta / (1.0 + eta)
    uv = uv_scale_3b(model, Rstar, beta)
    s0 = efimov_s0(eta)
    lam0 = math.exp(math.pi / s0)
    # At E = 0, the grid and exchange kernel K are independent of a_inv: precompute once.
    k_max = beta if model == 'B' else max(600.0 * uv / math.sqrt(m_r), 1e-12)
    k_min = 1e-10 * uv
    k, dk = build_log_grid(k_min, k_max, N)
    kappa_sq = (eta * (2.0 + eta) / (1.0 + eta)**2) * k**2
    K_0 = -s_wave_exchange_kernel(k, k, 0.0, eta, model, beta=beta)
    base_w = np.sqrt(dk) * k

    def eig_at(ln_neg_ainv):
        D = -tau_inv_over_mr_2pi(kappa_sq, -math.exp(ln_neg_ainv), model, Rstar=Rstar, beta=beta)
        if np.any(D <= 0):
            return np.nan
        w = base_w / np.sqrt(D)
        M = (1.0 / (math.pi * m_r)) * (w[:, None] * K_0 * w[None, :])
        return float(eigvalsh(0.5 * (M + M.T))[-1]) - 1.0

    ln_hi = math.log(5.0 * uv)
    ln_lo = math.log(max(uv / (100.0 * lam0), 1e-18 * uv))
    grid = np.linspace(ln_hi, ln_lo, 90)
    prev_x = grid[0]
    prev_v = eig_at(prev_x)
    for x in grid[1:]:
        v = eig_at(x)
        if not np.isnan(prev_v) and not np.isnan(v) and prev_v < 0.0 and v > 0.0:
            root_x = brentq(eig_at, prev_x, x, xtol=1e-11, rtol=1e-11)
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
# EXACT 4-BODY TETRAMER SOLVER (TWO-PANEL LOG GRID)
# ============================================================================

def tetramer_max_eig_grid(E, eta, model, Rstar, beta, k, wk, Nx=6, Nphi=6, v0_cache=None):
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
            K_i = np.zeros((Nk, Nx, Nk, Nx), dtype=float)
            for p in range(Nphi):
                up = u2q[None, :, None, :, p]
                p1_sq = np.maximum(p1_base + 2.0 * c * k2 * q * up, 0.0)
                ch1 = chi_from_sq(p1_sq, model, beta)
                K_i += wphi * (ch1 * np.transpose(ch1, (2, 3, 0, 1))) / (base_den + coef_u2q * up)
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
        Y = (K_blocks @ T.reshape(Nk, Nk * Nx, 1))[..., 0].reshape(Nk, Nk, Nx)
        Y_sym = Y + np.transpose(Y, (1, 0, 2))
        return (Y_sym[iu, ju, :] * pair_scale).reshape(-1)

    op = LinearOperator((dim, dim), matvec=matvec, dtype=float)
    if v0_cache is not None:
        vals, vecs = eigsh(op, k=1, which='LA', tol=1e-7, v0=v0_cache[0], return_eigenvectors=True)
        v0_cache[0] = vecs[:, 0]
        return float(vals[0])
    return float(eigsh(op, k=1, which='LA', tol=1e-7, return_eigenvectors=False)[0])


def find_tetramer(eta, model, Rstar=0.0, beta=1.0, E3_val=None, N1=20, N2=16, Nx=6, Nphi=8, ln_r_bracket=None):
    if E3_val is None:
        E3_val = find_unitary_trimer(eta, model, Rstar=Rstar, beta=beta, N=140)
    m_r = eta / (1.0 + eta)
    kap3 = math.sqrt(2.0 * m_r * abs(E3_val))
    k_min = 0.015 * kap3
    if model == 'B':
        k_mid = min(20.0 * kap3, 0.3 * beta)
        k_max = beta
    elif model == 'A':
        # Model A has chi = 1 and antiparallel kap^2 = m_r (k1^2 + k2^2), so k_max must scale as 1/(R* sqrt(m_r)).
        uv = max(120.0 / (Rstar * math.sqrt(m_r)), 30.0 * kap3)
        k_mid = min(20.0 * kap3 / math.sqrt(m_r), 0.25 * uv)
        k_max = uv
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
    v0_cache = [None]

    def f(ln_r):
        return tetramer_max_eig_grid(E3_val * math.exp(ln_r), eta, model, Rstar, beta, k, wk, Nx=Nx, Nphi=Nphi, v0_cache=v0_cache) - 1.0

    if ln_r_bracket is not None:
        lo_b, hi_b = ln_r_bracket
        while f(lo_b) <= 0.0:
            lo_b -= 0.05
        while f(hi_b) >= 0.0:
            hi_b += 0.05
        return E3_val * math.exp(brentq(f, lo_b, hi_b, xtol=1e-4, rtol=1e-4))

    grid = np.linspace(0.4, 3.2, 6)
    px, pv = grid[0], f(grid[0])
    if pv < 0.0:
        px, pv = 0.05, f(0.05)
    for x in grid[1:]:
        v = f(x)
        if pv > 0.0 and v < 0.0:
            return E3_val * math.exp(brentq(f, px, x, xtol=1e-4, rtol=1e-4))
        px, pv = x, v
    for x in [4.0, 5.0]:
        v = f(x)
        if pv > 0.0 and v < 0.0:
            return E3_val * math.exp(brentq(f, px, x, xtol=1e-4, rtol=1e-4))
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
            uv_scales.append(200.0 / (Rstar * math.sqrt(m_r)))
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
    _, vecs = eigh(X_sol)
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
# EXACT 3-EXCITATION SOLVER (RETURNS E, Z, P_closed, C_tan AT a_BB = 0)
# ============================================================================

def build_3ex_operators(E, n0, eta, model, Rstar, beta, k, wk, a_inv=0.0, Nx=5, Nphi=6):
    """Returns (X_raw, S X_raw S, S_vec) for exact 3-excitation variational Schur complement."""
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

    t0 = (m_r / (2.0 * math.pi)) * tau_inv_over_mr_2pi(-2.0 * m_r * E, a_inv, model, Rstar=Rstar, beta=beta)
    X00 = t0 - n0 / E
    den1 = E - 0.5 * k**2 / m_r
    X01 = -math.sqrt(n0) * mu1 * ch_k * ch_rec_k / den1

    kap_sq_1 = -2.0 * m_r * E + (eta * (2.0 + eta) / (1.0 + eta)**2) * k**2
    t1 = (m_r / (2.0 * math.pi)) * tau_inv_over_mr_2pi(kap_sq_1, a_inv, model, Rstar=Rstar, beta=beta)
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
    t2 = (m_r / (2.0 * math.pi)) * tau_inv_over_mr_2pi(kap_sq_2, a_inv, model, Rstar=Rstar, beta=beta)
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
            K_i = np.zeros((Nk, Nx, Nk, Nx), dtype=float)
            for p in range(Nphi):
                up = u2q[None, :, None, :, p]
                p1_sq = np.maximum(p1_base + 2.0 * c * k2 * q * up, 0.0)
                ch1 = chi_from_sq(p1_sq, model, beta)
                K_i += wphi * (ch1 * np.transpose(ch1, (2, 3, 0, 1))) / (base_den + coef_u2q * up)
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
    S_vec = np.concatenate([[s0], s1, s2_p.reshape(-1)])

    def raw_matvec(v):
        v0 = v[0]
        v1 = v[1:1 + Nk]
        v2_p = v[1 + Nk:].reshape(n_pairs, Nx) / pair_scale
        T = np.zeros((Nk, Nk, Nx), dtype=float)
        T[iu, ju, :] = v2_p
        T[ju, iu, :] = v2_p
        out0 = X00 * v0 + float(X01 @ v1)
        out1 = X01 * v0 + X11 @ v1 + np.einsum('ija,ija->i', M12, T)
        Y21 = 0.5 * (M12 * v1[:, None, None] + np.transpose(M12, (1, 0, 2)) * v1[None, :, None])
        Y22_ex = (K4_blocks @ T.reshape(Nk, Nk * Nx, 1))[..., 0].reshape(Nk, Nk, Nx)
        Y2 = diag2 * T + Y21 + Y22_ex + np.transpose(Y22_ex, (1, 0, 2))
        out2 = (Y2[iu, ju, :] * pair_scale).reshape(-1)
        return np.concatenate([[out0], out1, out2])

    def precond_matvec(w):
        return S_vec * raw_matvec(S_vec * w)

    return (LinearOperator((dim, dim), matvec=raw_matvec, dtype=float),
            LinearOperator((dim, dim), matvec=precond_matvec, dtype=float),
            S_vec)


def solve_3ex(n0, eta, model, Rstar=0.0, beta=1.0, kap_est=1.0, a_inv=0.0,
              N1=16, N2=14, Nx=5, Nphi=6, check_sym=False, root_tol=1e-6):
    """Exact 3-excitation solver at a_BB = 0 returning E, Z, P_closed, C_tan, E_2ex, Z_2ex."""
    m_r = eta / (1.0 + eta)
    k_n = (6.0 * math.pi**2 * n0)**(1.0 / 3.0)
    r2 = solve_2ex(n0, 0.0, eta, model, Rstar=Rstar, beta=beta, kap_est=kap_est, N=80)
    E2 = r2['E']
    kap_E = math.sqrt(2.0 * m_r * abs(E2))
    k_min = 0.015 * min(kap_E, k_n)
    if model == 'B':
        k_mid = min(20.0 * max(kap_E, k_n), 0.3 * beta)
        k_max = beta
    elif model == 'A':
        uv = max(60.0 / (Rstar * math.sqrt(m_r)), 30.0 * max(kap_E, k_n))
        k_mid = min(25.0 * max(kap_E, k_n) / math.sqrt(m_r), 0.25 * uv)
        k_max = uv
    else:
        scales = []
        if Rstar > 0:
            scales.append(15.0 / Rstar)
        if model in ('C1', 'C2', 'D1', 'D2'):
            scales.append(15.0 * beta)
        uv = max(min(scales), 30.0 * max(kap_E, k_n))
        k_mid = min(25.0 * max(kap_E, k_n), 0.25 * uv)
        k_max = uv
    k, wk = make_twopanel_grid(k_min, k_mid, k_max, N1, N2)

    if check_sym:
        op_raw_t, op_p_t, _ = build_3ex_operators(E2 * 2.0, n0, eta, model, Rstar, beta, k, wk, a_inv=a_inv, Nx=Nx, Nphi=Nphi)
        rng = np.random.default_rng(42)
        u = rng.standard_normal(op_p_t.shape[0])
        w = rng.standard_normal(op_p_t.shape[0])
        sym_err = abs(u @ (op_p_t @ w) - w @ (op_p_t @ u)) / max(1e-12, abs(u @ (op_p_t @ w)))
        sym_raw = abs(u @ (op_raw_t @ w) - w @ (op_raw_t @ u)) / max(1e-12, abs(u @ (op_raw_t @ w)))
        assert sym_err < 1e-10 and sym_raw < 1e-10, f"X_3ex symmetry failed: {sym_err}, {sym_raw}"

    v0_3ex = [None]
    def max_eig(ln_negE):
        _, op_p, _ = build_3ex_operators(-math.exp(ln_negE), n0, eta, model, Rstar, beta, k, wk, a_inv=a_inv, Nx=Nx, Nphi=Nphi)
        vals, vecs = eigsh(op_p, k=1, which='LA', tol=min(1e-6, 0.1 * root_tol), v0=v0_3ex[0], return_eigenvectors=True)
        v0_3ex[0] = vecs[:, 0]
        return float(vals[0])

    ln_lo = math.log(abs(E2)) - 0.05
    ln_hi = math.log(abs(E2)) + 3.0
    while max_eig(ln_lo) < 0:
        ln_lo -= 0.5
    while max_eig(ln_hi) > 0:
        ln_hi += 1.5
    E3 = -math.exp(brentq(max_eig, ln_lo, ln_hi, xtol=root_tol, rtol=root_tol))

    op_raw, op_p, S_vec = build_3ex_operators(E3, n0, eta, model, Rstar, beta, k, wk, a_inv=a_inv, Nx=Nx, Nphi=Nphi)
    _, vecs = eigsh(op_p, k=1, which='LA', tol=1e-9, v0=v0_3ex[0], return_eigenvectors=True)
    v = S_vec * vecs[:, 0]
    dE = 1e-5 * abs(E3)
    op_pE, _, _ = build_3ex_operators(E3 + dE, n0, eta, model, Rstar, beta, k, wk, a_inv=a_inv, Nx=Nx, Nphi=Nphi)
    op_mE, _, _ = build_3ex_operators(E3 - dE, n0, eta, model, Rstar, beta, k, wk, a_inv=a_inv, Nx=Nx, Nphi=Nphi)
    norm_tot = float(v @ ((op_pE @ v - op_mE @ v) / (2.0 * dE)))
    v_sq = float(v @ v)
    Z3 = (n0 * (v[0]**2) / (E3**2)) / norm_tot
    P_cl = (m_r**2 * Rstar / math.pi) * v_sq / norm_tot
    C_tan = (4.0 * m_r**2) * v_sq / norm_tot
    return {'E': E3, 'Z': Z3, 'P_closed': P_cl, 'C_tan': C_tan, 'E_2ex': E2, 'Z_2ex': r2['Z']}


# ============================================================================
# MOBILE REGIME IV: DIRECT REPULSIVE V_BB 3-BODY BLOCKADE & 2-EX POLARON
# ============================================================================

def find_mobile_blockade_a_star(eta, a_BB=1.0, bb_model='yam', beta_B=2.0,
                                ib_model='C1', Rstar=0.0, beta_I=300.0, N=75, return_min_eig=False):
    """Exact mobile critical scattering length a*(eta) where 2-boson trimer hits atom-dimer threshold (E = E_d)."""
    m_r = eta / (1.0 + eta)
    u_n, u_w = roots_legendre(20)
    def eig_minus_1(kap_d):
        x_d = kap_d / beta_I
        a_inv = kap_d * (1.0 + 0.5 * x_d) / (1.0 + x_d)**2
        E_d = -(kap_d**2) / (2.0 * m_r)
        k_min = 1e-4 * kap_d
        k_max = max(500.0 / a_BB, 10.0 * beta_I)
        k, dk = build_log_grid(k_min, k_max, N)
        P, dP = build_log_grid(k_min, k_max, N)
        mu_k = np.sqrt(dk) * k / (math.sqrt(2.0) * math.pi)
        mu_P = np.sqrt(dP) * P / (math.sqrt(2.0) * math.pi)

        dkap2 = (eta * (2.0 + eta) / (1.0 + eta)**2) * k**2
        kap_sq = kap_d**2 + dkap2
        D_raw = -(m_r / (2.0 * math.pi)) * tau_inv_over_mr_2pi(kap_sq, a_inv, ib_model, Rstar=Rstar, beta=beta_I)
        if np.any(D_raw <= 0):
            return np.nan
        K_ex = -s_wave_exchange_kernel(k, k, E_d, eta, ib_model, beta=beta_I, n_ang=20)

        p_sq_BB = -E_d + ((2.0 + eta) / (4.0 * eta)) * P**2
        t_BB_inv = tau_BB_inv(p_sq_BB, a_BB, bb_model=bb_model, beta_B=beta_B)
        K = k[:, None]
        Pm = P[None, :]
        K_mix = np.zeros((N, N), dtype=float)
        den_base = E_d - (0.5 * Pm**2 / m_r + K**2)
        for u, wu in zip(u_n, u_w):
            q_rel_B_sq = np.maximum(0.25 * Pm**2 + K**2 - Pm * K * u, 0.0)
            chB = chi_B_from_sq(q_rel_B_sq, bb_model=bb_model, beta_B=beta_B)
            q_rel_I_sq = np.maximum(Pm**2 + (m_r * K)**2 - 2.0 * m_r * Pm * K * u, 0.0)
            chI = chi_from_sq(q_rel_I_sq, ib_model, beta_I)
            K_mix += 0.5 * wu * chI * chB / (den_base + Pm * K * u)
        M_mix = mu_k[:, None] * K_mix * mu_P[None, :]
        V_rep = 2.0 * (M_mix * (1.0 / t_BB_inv)[None, :]) @ M_mix.T

        inv_sqrtD = 1.0 / np.sqrt(D_raw)
        M_op = inv_sqrtD[:, None] * ((mu_k[:, None] * mu_k[None, :]) * K_ex - V_rep) * inv_sqrtD[None, :]
        return float(eigvalsh(0.5 * (M_op + M_op.T))[-1]) - 1.0

    grid = np.geomspace(0.03 / a_BB, 0.30 / a_BB, 10)
    prev_x = grid[0]
    prev_v = eig_minus_1(prev_x)
    min_v = prev_v
    for x in grid[1:]:
        v = eig_minus_1(x)
        if not np.isnan(v):
            min_v = min(min_v, v)
        if not np.isnan(prev_v) and not np.isnan(v) and prev_v > 0 and v < 0:
            kd_root = brentq(eig_minus_1, prev_x, x, xtol=1e-7, rtol=1e-7)
            xd = kd_root / beta_I
            a_inv = kd_root * (1.0 + 0.5 * xd) / (1.0 + xd)**2
            return (1.0 / a_inv, 0.0) if return_min_eig else 1.0 / a_inv
        prev_x, prev_v = x, v
    if return_min_eig:
        for x in [0.14 / a_BB, 0.16 / a_BB, 0.18 / a_BB, 0.5 / a_BB, 2.0 / a_BB, 5.0 / a_BB]:
            v = eig_minus_1(x)
            if not np.isnan(v):
                min_v = min(min_v, v)
        return np.nan, min_v
    return np.nan


def find_mobile_anderson_a_star(eta, Rstar=0.5, N=110):
    """Exact mobile blockade threshold a*(eta) / |r_eff| for two-channel Model A (|r_eff| = 2 R*) at exact E = E_d."""
    m_r = eta / (1.0 + eta)
    def eig_minus_1(kap_d):
        E_d = -(kap_d**2) / (2.0 * m_r)
        k, dk = build_log_grid(1e-5 * kap_d, 1e4 / Rstar, N)
        dkap2 = (eta * (2.0 + eta) / (1.0 + eta)**2) * k**2
        kap = np.sqrt(kap_d**2 + dkap2)
        D = Rstar * dkap2 + dkap2 / (kap + kap_d)
        K = -s_wave_exchange_kernel(k, k, E_d, eta, 'A', beta=1.0)
        w = np.sqrt(dk) * k / np.sqrt(D)
        M = (1.0 / (math.pi * m_r)) * (w[:, None] * K * w[None, :])
        return float(eigvalsh(0.5 * (M + M.T))[-1]) - 1.0
    kd_root = brentq(eig_minus_1, 0.02, 5.0, xtol=1e-12, rtol=1e-12)
    a_inv = kd_root + Rstar * kd_root**2
    return (1.0 / a_inv) / (2.0 * Rstar)


def solve_2ex_mobile_direct_VBB(n0, a_BB, eta, bb_model='yam', beta_B_aB=2.0,
                                ib_model='C1', Rstar=0.0, beta_I=300.0, a_inv=0.0, N=70):
    """
    Variationally exact mobile 2-excitation polaron with Hartree-gapped excited bosons
    (eps_k = k^2/2 + mu_B, mu_B = 4 pi a_BB n_0) and explicit direct repulsive V_BB(a_BB, r_BB)
    between the two excited bosons.
    """
    m_r = eta / (1.0 + eta)
    c = 1.0 / (1.0 + eta)
    mu_B = 4.0 * math.pi * n0 * a_BB
    beta_B = beta_B_aB / a_BB
    k_n = (6.0 * math.pi**2 * n0)**(1.0 / 3.0)
    k_min = 1e-4 * min(k_n, math.sqrt(2.0 * mu_B))
    k_max = max(300.0 / a_BB, 100.0 * k_n) if ib_model == 'B' else max(300.0 / a_BB, 20.0 * beta_I, 100.0 * k_n)
    k, dk = build_log_grid(k_min, k_max, N)
    P, dP = build_log_grid(k_min, k_max, N)
    mu_k = np.sqrt(dk) * k / (math.sqrt(2.0) * math.pi)
    mu_P = np.sqrt(dP) * P / (math.sqrt(2.0) * math.pi)
    ch_k = chi_val(k, ib_model, beta_I)
    ch_rec = chi_val(c * k, ib_model, beta_I)
    u_n, u_w = roots_legendre(18)
    K_mat = k[:, None]
    P_mat = P[None, :]

    def build_X(E):
        t0 = (m_r / (2.0 * math.pi)) * tau_inv_over_mr_2pi(-2.0 * m_r * (E - mu_B), a_inv, ib_model, Rstar=Rstar, beta=beta_I)
        X00 = t0 - n0 / E
        den1 = E - 0.5 * k**2 / m_r - mu_B
        X01 = -mu_k * math.sqrt(n0) * ch_k * ch_rec / den1

        kap_sq_1 = -2.0 * m_r * (E - 2.0 * mu_B) + (eta * (2.0 + eta) / (1.0 + eta)**2) * k**2
        t1 = (m_r / (2.0 * math.pi)) * tau_inv_over_mr_2pi(kap_sq_1, a_inv, ib_model, Rstar=Rstar, beta=beta_I)
        diag1 = t1 - n0 * (ch_rec**2) / den1
        K_ex = s_wave_exchange_kernel(k, k, E - 2.0 * mu_B, eta, ib_model, beta=beta_I, n_ang=18)

        if bb_model != 'none':
            p_sq_BB = -(E - 2.0 * mu_B) + ((2.0 + eta) / (4.0 * eta)) * P**2
            t_BB_inv = tau_BB_inv(p_sq_BB, a_BB, bb_model=bb_model, beta_B=beta_B)
            K_mix = np.zeros((len(k), len(P)), dtype=float)
            den_base = (E - 2.0 * mu_B) - (0.5 * P_mat**2 / m_r + K_mat**2)
            for u, wu in zip(u_n, u_w):
                q_rel_B_sq = np.maximum(0.25 * P_mat**2 + K_mat**2 - P_mat * K_mat * u, 0.0)
                chB = chi_B_from_sq(q_rel_B_sq, bb_model=bb_model, beta_B=beta_B)
                if ib_model in ('A', 'B'):
                    chI = 1.0
                else:
                    q_rel_I_sq = np.maximum(P_mat**2 + (m_r * K_mat)**2 - 2.0 * m_r * P_mat * K_mat * u, 0.0)
                    chI = chi_from_sq(q_rel_I_sq, ib_model, beta_I)
                K_mix += 0.5 * wu * chI * chB / (den_base + P_mat * K_mat * u)
            M_mix = mu_k[:, None] * K_mix * mu_P[None, :]
            V_rep = 2.0 * (M_mix * (1.0 / t_BB_inv)[None, :]) @ M_mix.T
        else:
            V_rep = 0.0

        X = np.empty((N + 1, N + 1), dtype=float)
        X[0, 0] = X00
        X[0, 1:] = X01
        X[1:, 0] = X01
        X[1:, 1:] = np.diag(diag1) - (mu_k[:, None] * mu_k[None, :]) * K_ex - V_rep
        return 0.5 * (X + X.T)

    def max_eig(ln_negE):
        return float(eigvalsh(build_X(-math.exp(ln_negE)))[-1])

    E_scale = (2.0 * math.pi**2 * n0**2)**(1.0 / 3.0) / m_r
    ln_lo = math.log(E_scale) - 3.0
    ln_hi = math.log(E_scale) + 3.0
    while max_eig(ln_lo) < 0:
        ln_lo -= 1.5
    while max_eig(ln_hi) > 0:
        ln_hi += 1.5
    E2 = -math.exp(brentq(max_eig, ln_lo, ln_hi, xtol=1e-10, rtol=1e-10))
    _, vecs = eigh(build_X(E2))
    v = vecs[:, -1]
    dE = 1e-6 * abs(E2)
    dX = (build_X(E2 + dE) - build_X(E2 - dE)) / (2.0 * dE)
    norm_tot = float(v @ (dX @ v))
    Z2 = (n0 * (v[0]**2) / (E2**2)) / norm_tot
    C_tan = (4.0 * m_r**2) * float(v @ v) / norm_tot
    P_cl = (m_r**2 * Rstar / math.pi) * float(v @ v) / norm_tot
    return {'E': E2, 'Z': Z2, 'C_tan': C_tan, 'P_closed': P_cl}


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
    sin_th = np.sqrt(0.5 * (1.0 - de / rad))
    cos_th = np.sqrt(0.5 * (1.0 + de / rad))
    M_m = (uk * sin_th - vk * cos_th) / math.sqrt(2.0)
    M_p = (uk * cos_th + vk * sin_th) / math.sqrt(2.0)
    den_m = -Om0 - Em - Ek
    den_p = -Om0 - Ep - Ek
    dE = g2 * np.sum(meas * (M_m**2 / den_m + M_p**2 / den_p + 0.5 / (0.5 * k**2 / m_r)))
    dN_1ph = g2 * np.sum(meas * (M_m**2 / (den_m**2) + M_p**2 / (den_p**2)))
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
    U_pt = lambda y: -2.0 / np.cosh(np.minimum(y, 100.0))**2
    y, v, _, _ = zero_energy_solve(U_pt, y_max=30.0, n_pts=6000)
    vn = v / v[-1]
    re_pt = 2.0 * trapezoid(1.0 - vn**2, y)
    invR_pt = trapezoid(np.where(y > 0, vn**4 / np.maximum(y, 1e-30)**2, 0.0), y) + 1.0 / y[-1]
    pots['PT'] = {'U': U_pt, 'r_e': re_pt, 'R_GPE': 1.0 / invR_pt, 'params': (2.0,)}

    V0_g = brentq(lambda V0: zero_energy_solve(lambda t: -V0 * np.exp(-t**2), 20.0, 4000)[2], 2.0, 3.5, xtol=1e-12)
    U_g = lambda y, V0=V0_g: -V0 * np.exp(-np.minimum(y, 50.0)**2)
    y, v, _, _ = zero_energy_solve(U_g, y_max=25.0, n_pts=6000)
    vn = v / v[-1]
    re_g = 2.0 * trapezoid(1.0 - vn**2, y)
    invR_g = trapezoid(np.where(y > 0, vn**4 / np.maximum(y, 1e-30)**2, 0.0), y) + 1.0 / y[-1]
    pots['Gauss'] = {'U': U_g, 'r_e': re_g, 'R_GPE': 1.0 / invR_g, 'params': (V0_g,)}

    U_sw = lambda y: np.where(y <= 1.0, -(0.5 * math.pi)**2, 0.0)
    invR_sw, _ = quad(lambda t: math.sin(0.5 * math.pi * t)**4 / t**2, 0.0, 1.0)
    pots['SW'] = {'U': U_sw, 'r_e': 1.0, 'R_GPE': 1.0 / (invR_sw + 1.0), 'params': ((0.5 * math.pi)**2,)}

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
    print("=" * 96)
    print("PC-003353 VERIFICATION SUITE: MICROSCOPIC SCALES OF A MOBILE BOSE POLARON AT UNITARITY")
    print("=" * 96)

    # ------------------------------------------------------------------------
    # SECTION 1: LITERATURE BENCHMARKS (YOSHIDA 2018 & SHI/LEVINSEN 2018/2021)
    # ------------------------------------------------------------------------
    print("\n[1] LITERATURE BENCHMARKS: YOSHIDA ET AL. (PRX 2018) & SHI/LEVINSEN (2018/2021)")
    s0_1 = efimov_s0(1.0)
    lam0_1 = math.exp(math.pi / s0_1)
    E3_A = find_unitary_trimer(1.0, 'A', Rstar=0.5, beta=1.0, N=140)
    am_A = abs(find_a_minus(1.0, 'A', Rstar=0.5, beta=1.0, N=140))
    E3_B = find_unitary_trimer(1.0, 'B', Rstar=0.0, beta=1.0, N=140)
    am_B = abs(find_a_minus(1.0, 'B', Rstar=0.0, beta=1.0, N=140))
    E4_A = find_tetramer(1.0, 'A', Rstar=0.5, beta=1.0, E3_val=E3_A, N1=22, N2=18, Nx=6, Nphi=8)
    E4_B = find_tetramer(1.0, 'B', Rstar=0.0, beta=1.0, E3_val=E3_B, N1=22, N2=18, Nx=6, Nphi=8)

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

    print("  Unitary static Bogoliubov 2-ex Model A (r_eff=-3 a_BB) vs Levinsen 2021 QMC fit 0.36 ln(0.019 n^{1/3} a_BB):")
    for n13_aB in [1e-3, 1e-2, 0.03, 0.068]:
        r2_st = solve_2ex(1.0, math.sqrt(8.0 * math.pi * n13_aB), 1e4, 'A', Rstar=1.5 * n13_aB, kap_est=1.0 / (1.5 * n13_aB), N=85)
        E_fit = 0.36 * math.log(0.019 * n13_aB)
        rel_err = abs(r2_st['E'] - E_fit) / abs(E_fit)
        print(f"    n^(1/3) a_BB = {n13_aB:6.3f}: E_2ex(Bog) = {r2_st['E']:7.4f}, QMC_fit = {E_fit:7.4f} (rel diff {100*rel_err:.1f}%)")
        assert rel_err < 0.08

    # ------------------------------------------------------------------------
    # SECTION 2: 3-BODY SCALE SEPARATION & MASS-RATIO BREAKDOWN CONTOURS
    # ------------------------------------------------------------------------
    print("\n[2] 3-BODY EFIMOV SCALE SEPARATION & MASS-RATIO BREAKDOWN CONTOURS (6 MODELS, 10 MASS RATIOS)")
    print(f"  {'eta':>6} {'lam_0':>9} | {'kap*re(A)':>10} {'kap*re(C1)':>10} | {'|a-|/|re| A':>11} {'C1':>8} {'C2':>8} | {'3B: AvB':>8} {'C1vB':>8} {'C1vC2':>7}")
    print("  " + "-" * 105)
    matched_cache = {}
    eta_3b_list = [6.0 / 133.0, 0.15, 6.0 / 23.0, 0.35, 40.0 / 87.0, 0.70, 1.0, 1.5, 40.0 / 23.0, 2.5]
    for eta in eta_3b_list:
        s0 = efimov_s0(eta)
        lam0 = math.exp(math.pi / s0)
        matched = match_all_models_kappa(eta, kappa_target=1.0, N_3b=200 if eta < 0.25 else 140)
        matched_cache[eta] = matched
        vals_am_re = {m: abs(matched[m][3]) / abs(matched[m][2]) for m in ['A', 'C1', 'C2']}
        vals_E = {m: 0.5 * matched[m][3]**2 for m in ['A', 'B', 'D1', 'C1', 'C2']}
        dAvB = 100.0 * (vals_E['A'] - vals_E['B']) / vals_E['B']
        dC1vB = 100.0 * (vals_E['C1'] - vals_E['B']) / vals_E['B']
        dC1vC2 = 100.0 * (vals_E['C1'] - vals_E['C2']) / vals_E['C2']
        print(f"  {eta:6.4f} {lam0:9.2e} | {matched['A'][2]:+10.4f} {matched['C1'][2]:+10.4f} | "
              f"{vals_am_re['A']:11.2f} {vals_am_re['C1']:8.2f} {vals_am_re['C2']:8.2f} | {dAvB:+7.2f}% {dC1vB:+7.2f}% {dC1vC2:+6.2f}%")
        if abs(eta - 1.0) < 1e-9:
            assert vals_am_re['A'] / vals_am_re['C1'] > 19.0
            assert abs(vals_am_re['C1'] - 125.5) < 1.0
        if abs(eta - 2.5) < 1e-9:
            assert vals_am_re['A'] / vals_am_re['C1'] > 680.0
        if abs(eta - 40.0 / 87.0) < 1e-9:
            assert dC1vB > 25.0 and abs(dAvB) < 5.0
        if abs(eta - 6.0 / 133.0) < 1e-9:
            assert vals_E['C1'] / vals_E['A'] > 5.4

    # ------------------------------------------------------------------------
    # SECTION 3: EXACT 4-BODY TETRAMER RATIO & SHAPE-SPLITTING CONTOURS
    # ------------------------------------------------------------------------
    print("\n[3] EXACT 4-BODY TETRAMER RATIO E_4B^{(0)} / E_3B^{(0)} ACROSS ALL 6 MODELS")
    print(f"  {'eta':>6} | {'A':>8} {'B':>8} {'D1(re=0)':>9} {'D2(re=0)':>9} {'C1(re>0)':>9} {'C2(re>0)':>9} | {'AvB':>7} {'C1vB':>8} {'D1vB':>7} {'C1vC2':>7}")
    print("  " + "-" * 102)
    e4_results = {}
    for eta in [6.0 / 133.0, 0.15, 6.0 / 23.0, 0.35, 40.0 / 87.0, 0.70, 1.0]:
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
                if eta < 0.3:
                    if mod == 'A':
                        E4 = find_tetramer(eta, mod, Rstar=Rs, beta=bt, E3_val=E3_t, N1=22, N2=18, Nx=8, Nphi=6)
                    else:
                        E4 = find_tetramer(eta, mod, Rstar=Rs, beta=bt, E3_val=E3_t, N1=18, N2=12, Nx=8, Nphi=12)
                else:
                    if mod == 'A':
                        E4 = find_tetramer(eta, mod, Rstar=Rs, beta=bt, E3_val=E3_t, N1=22, N2=18, Nx=6, Nphi=6)
                    else:
                        E4 = find_tetramer(eta, mod, Rstar=Rs, beta=bt, E3_val=E3_t, N1=18, N2=16, Nx=6, Nphi=8)
                row[mod] = E4 / E3_t
        e4_results[eta] = row
        avb = 100.0 * (row['A'] - row['B']) / row['B']
        c1vb = 100.0 * (row['C1'] - row['B']) / row['B']
        d1vb = 100.0 * (row['D1'] - row['B']) / row['B']
        c1vc2 = 100.0 * (row['C1'] - row['C2']) / row['C2']
        print(f"  {eta:6.4f} | {row['A']:8.4f} {row['B']:8.4f} {row['D1']:9.4f} {row['D2']:9.4f} {row['C1']:9.4f} {row['C2']:9.4f} | "
              f"{avb:+6.2f}% {c1vb:+7.2f}% {d1vb:+6.2f}% {c1vc2:+6.2f}%")
    assert 100.0 * (e4_results[1.0]['C1'] - e4_results[1.0]['B']) / e4_results[1.0]['B'] > 24.5
    assert 100.0 * (e4_results[40.0 / 87.0]['C1'] - e4_results[40.0 / 87.0]['B']) / e4_results[40.0 / 87.0]['B'] > 38.0
    assert 100.0 * (e4_results[6.0 / 133.0]['C1'] - e4_results[6.0 / 133.0]['B']) / e4_results[6.0 / 133.0]['B'] > 59.0
    assert 100.0 * (e4_results[6.0 / 133.0]['D1'] - e4_results[6.0 / 133.0]['B']) / e4_results[6.0 / 133.0]['B'] > 9.5

    # ------------------------------------------------------------------------
    # SECTION 4: 1-EX ANALYTIC CONTOURS & 2-EX MANY-BODY MAP (ALL 6 MODELS: E & Z!)
    # ------------------------------------------------------------------------
    print("\n[4] 1-EX ANALYTIC CONTOURS & 2-EX MANY-BODY UNIVERSALITY MAP (E & Z FOR ALL 6 MODELS)")
    slope_E_ana = -(1.0 / 3.0) * (2.0 / (3.0 * math.pi))**(1.0 / 3.0)
    slope_Z_ana = +(1.0 / 6.0) * (2.0 / (3.0 * math.pi))**(1.0 / 3.0)
    kap0_kn = (2.0 / (3.0 * math.pi))**(1.0 / 3.0)
    cR2_D1 = (2.0 * (8.0 / 9.0) / 3.0) * (kap0_kn**2)
    cR2_D2 = (2.0 * (math.pi / 4.0) / 3.0) * (kap0_kn**2)
    print(f"  4a. Exact 1-ex analytic contours (a_BB=0):")
    print(f"      Linear r_e : dE/|E0| = {slope_E_ana:.6f} (k_n r_e), dZ/Z0 = {slope_Z_ana:+.6f} (k_n r_e)")
    print(f"                   -> 1% (5%) shift in E_1ex at k_n|r_e| = {0.01/abs(slope_E_ana):.4f} ({0.05/abs(slope_E_ana):.4f}); 5% in Z_1ex at {0.05/slope_Z_ana:.4f}")
    print(f"      Quad R* (r_e=0): D1 dE/|E0| = +{cR2_D1:.6f} (k_n R*)^2 (1% at {math.sqrt(0.01/cR2_D1):.3f}, 5% at {math.sqrt(0.05/cR2_D1):.3f}); dZ/Z0 = -{cR2_D1:.6f} (k_n R*)^2")
    print(f"                       D2 dE/|E0| = +{cR2_D2:.6f} (k_n R*)^2 (1% at {math.sqrt(0.01/cR2_D2):.3f}, 5% at {math.sqrt(0.05/cR2_D2):.3f}); dZ/Z0 = -{cR2_D2:.6f} (k_n R*)^2")
    n0_u = 1.0 / (6.0 * math.pi**2)
    for eta in [0.1, 1.0, 10.0]:
        r0 = solve_1ex(n0_u, 0.0, eta, 'B', Rstar=0.0, beta=1e4)
        dr = 1e-4
        rA = solve_1ex(n0_u, 0.0, eta, 'A', Rstar=0.5 * dr, beta=1.0)
        rC = solve_1ex(n0_u, 0.0, eta, 'C1', Rstar=0.0, beta=3.0 / dr)
        sE_num = (rC['E'] - rA['E']) / (2.0 * dr * abs(r0['E']))
        sZ_num = (rC['Z'] - rA['Z']) / (2.0 * dr * r0['Z'])
        assert abs(sE_num - slope_E_ana) < 2e-4 and abs(sZ_num - slope_Z_ana) < 2e-4
    # Verify exact quadratic R* law at r_e = 0 for D1 and D2:
    r0_1 = solve_1ex(n0_u, 0.0, 1.0, 'B', Rstar=0.0, beta=1e4)
    for mod, coeff_th, bt_fac in [('D1', cR2_D1, 1.5), ('D2', cR2_D2, 2.0 / math.sqrt(math.pi))]:
        Rs_t = 5e-3
        rD_t = solve_1ex(n0_u, 0.0, 1.0, mod, Rstar=Rs_t, beta=bt_fac / Rs_t)
        assert abs((rD_t['E'] - r0_1['E']) / (abs(r0_1['E']) * Rs_t**2) - coeff_th) / coeff_th < 0.01
        assert abs((rD_t['Z'] - r0_1['Z']) / (r0_1['Z'] * Rs_t**2) + coeff_th) / coeff_th < 0.01
    print("      Verified linear r_e & quadratic R*(r_e=0) slopes against solve_1ex to < 1%.")

    print("  4b. Cross-model 2-ex comparison at matched kappa_* = 1, k_n a_BB = 0.01 (E AND Z for ALL 6 models):")
    print(f"      {'eta':>6} {'kn/k*':>5} | {'E_B/Enb':>8} {'dEA%':>6} {'dED1%':>6} {'dEC1%':>6} {'dEC2%':>6} | "
          f"{'Z_A':>6} {'Z_B':>6} {'Z_D1':>6} {'Z_D2':>6} {'Z_C1':>6} {'Z_C2':>6} | {'kn*reC1':>7}")
    for eta, kn in [(6.0 / 133.0, 1.5), (6.0 / 23.0, 4.0), (40.0 / 87.0, 5.0), (1.0, 20.0), (40.0 / 23.0, 20.0)]:
        m_r = eta / (1.0 + eta)
        n0 = kn**3 / (6.0 * math.pi**2)
        a_BB = 0.01 / kn
        xi_inv = math.sqrt(8.0 * math.pi * n0 * a_BB)
        Enb = kn**2 / (4.0 * m_r)
        matched = matched_cache[eta]
        res = {}
        for mod in ['A', 'B', 'D1', 'D2', 'C1', 'C2']:
            Rs, bt, _, _ = matched[mod]
            r = solve_2ex(n0, xi_inv, eta, mod, Rstar=Rs, beta=bt, kap_est=1.0, N=100)
            assert r['Z'] <= 1.0 - (Rs / (4.0 * math.pi)) * r['C_tan'] + 1e-10
            assert abs(r['P_closed'] - (Rs / (4.0 * math.pi)) * r['C_tan']) < 1e-10
            res[mod] = r
        EB = res['B']['E']
        dE = {m: 100.0 * (res[m]['E'] - EB) / abs(EB) for m in ['A', 'D1', 'C1', 'C2']}
        print(f"      {eta:6.4f} {kn:5.1f} | {EB/Enb:8.4f} {dE['A']:+6.2f} {dE['D1']:+6.2f} {dE['C1']:+6.2f} {dE['C2']:+6.2f} | "
              f"{res['A']['Z']:6.4f} {res['B']['Z']:6.4f} {res['D1']['Z']:6.4f} {res['D2']['Z']:6.4f} {res['C1']['Z']:6.4f} {res['C2']['Z']:6.4f} | "
              f"{kn*matched['C1'][2]:+7.4f}")

    print("  4c. Isolated channel-structure test at EXACT r_e = 0 (B vs D1 & D2, k_n a_BB = 0.01):")
    print(f"      {'eta':>6} {'kn/k*':>5} {'kn*R*':>7} | {'E_B/Enb':>8} {'E_D1/Enb':>8} {'E_D2/Enb':>8} {'dED1%':>7} | {'Z_B':>6} {'Z_D1':>6} {'Z_D2':>6} {'Pcl_D1':>6}")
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
            rB = solve_2ex(n0, xi_inv, eta, 'B', Rstar=0.0, beta=bt_B, kap_est=1.0, N=100)
            rD1 = solve_2ex(n0, xi_inv, eta, 'D1', Rstar=Rs_D1, beta=bt_D1, kap_est=1.0, N=100)
            rD2 = solve_2ex(n0, xi_inv, eta, 'D2', Rstar=Rs_D2, beta=bt_D2, kap_est=1.0, N=100)
            dE = 100.0 * (rD1['E'] - rB['E']) / abs(rB['E'])
            if abs(eta - 6.0 / 133.0) < 1e-9:
                iso_dE_lics[kn] = dE
            print(f"      {eta:6.4f} {kn:5.1f} {kn*Rs_D1:7.4f} | {rB['E']/Enb:8.4f} {rD1['E']/Enb:8.4f} {rD2['E']/Enb:8.4f} {dE:+7.2f} | "
                  f"{rB['Z']:6.4f} {rD1['Z']:6.4f} {rD2['Z']:6.4f} {rD1['P_closed']:6.4f}")
    assert iso_dE_lics[20.0] > 38.0

    # ------------------------------------------------------------------------
    # SECTION 5: 3-EXCITATION SOLVER (E, Z, P_closed, C_tan FOR ALL 6 MODELS!)
    # ------------------------------------------------------------------------
    print("\n[5] 3-EXCITATION MANY-BODY SOLVER (a_BB = 0, E AND Z FOR ALL 6 MODELS + HELLMANN-FEYNMAN)")
    matched_1 = matched_cache[1.0]
    # 5a. Hellmann-Feynman contact identity C_tan = -8 pi m_r dE/d(1/a) & exact Yoshida/narrow limits:
    n0_hf = (2.0**3) / (6.0 * math.pi**2)
    Rs_D1_1, bt_D1_1, _, _ = matched_1['D1']
    r_hf0 = solve_3ex(n0_hf, 1.0, 'D1', Rstar=Rs_D1_1, beta=bt_D1_1, kap_est=1.0, check_sym=True, root_tol=1e-7)
    da_hf = 1e-4
    r_hfp = solve_3ex(n0_hf, 1.0, 'D1', Rstar=Rs_D1_1, beta=bt_D1_1, kap_est=1.0, a_inv=+da_hf, root_tol=1e-7)
    r_hfm = solve_3ex(n0_hf, 1.0, 'D1', Rstar=Rs_D1_1, beta=bt_D1_1, kap_est=1.0, a_inv=-da_hf, root_tol=1e-7)
    C_fd_3 = -8.0 * math.pi * 0.5 * (r_hfp['E'] - r_hfm['E']) / (2.0 * da_hf)
    rel_hf = abs(r_hf0['C_tan'] - C_fd_3) / C_fd_3
    r_nar3 = solve_3ex(1.0, 1.0, 'A', Rstar=1e4, beta=1.0, kap_est=math.sqrt(math.sqrt(math.pi / 1e4)))
    print(f"  5a. 3-ex eigenvector verification (Model D1, eta=1, kn/k*=2):")
    print(f"      C_tan(eigvec) = {r_hf0['C_tan']:.6f} vs -8 pi m_r dE/d(1/a) = {C_fd_3:.6f} (rel {rel_hf:.2e})")
    print(f"      Closed-channel identity: P_cl = {r_hf0['P_closed']:.6f}, (R*/4pi) C_tan = {(Rs_D1_1/(4*math.pi))*r_hf0['C_tan']:.6f}")
    print(f"      Narrow-resonance check (Model A, n0=1, R*=10^4): Z_3ex = {r_nar3['Z']:.5f}, P_cl = {r_nar3['P_closed']:.5f}")
    assert rel_hf < 1e-6
    assert abs(r_hf0['P_closed'] - (Rs_D1_1 / (4.0 * math.pi)) * r_hf0['C_tan']) < 1e-10
    assert abs(r_nar3['Z'] - 0.5) < 0.01 and abs(r_nar3['P_closed'] - 0.5) < 0.01

    # 5b. Equal-mass Yoshida Fig. 4/5 benchmark (n^{1/3}|a_-| = 100 and 500) across ALL 6 models:
    print("  5b. Equal-mass (eta=1) Yoshida Fig. 4/5 benchmark (units mu_0 = k_n^2/(2 m_B), a_BB = 0):")
    print(f"      {'n^1/3|a-|':>9} {'Mod':>3} | {'E3/mu0':>8} {'Z_3ex':>8} {'Z_2ex':>8} {'Pcl_3':>7} | {'kn*re':>8} {'kn*R*':>7}")
    yosh_res = {}
    for n13_am in [100.0, 500.0]:
        yosh_res[n13_am] = {}
        for mod in ['A', 'B', 'D1', 'D2', 'C1', 'C2']:
            Rs, bt, re, am = matched_1[mod]
            n0 = (n13_am / abs(am))**3
            kn = (6.0 * math.pi**2 * n0)**(1.0 / 3.0)
            mu0 = 0.5 * kn**2
            r3 = solve_3ex(n0, 1.0, mod, Rstar=Rs, beta=bt, kap_est=1.0)
            yosh_res[n13_am][mod] = (r3['E'] / mu0, r3['Z'], r3['P_closed'])
            assert r3['Z'] <= 1.0 - (Rs / (4.0 * math.pi)) * r3['C_tan'] + 1e-10
            print(f"      {n13_am:9.0f} {mod:>3} | {r3['E']/mu0:8.4f} {r3['Z']:8.5f} {r3['Z_2ex']:8.5f} {r3['P_closed']:7.4f} | {kn*re:+8.4f} {kn*Rs:7.4f}")
    assert abs(yosh_res[100.0]['A'][0] - (-1.080)) < 0.015
    assert abs(yosh_res[100.0]['B'][0] - (-1.100)) < 0.015
    dD1_500_E = 100.0 * (yosh_res[500.0]['D1'][0] - yosh_res[500.0]['B'][0]) / abs(yosh_res[500.0]['B'][0])
    dD1_500_Z = 100.0 * (yosh_res[500.0]['D1'][1] - yosh_res[500.0]['B'][1]) / yosh_res[500.0]['B'][1]
    print(f"      Pure R* split at r_e=0 (n^1/3|a_-|=500, D1 vs B): dE = {dD1_500_E:+.2f}%, dZ_3ex = {dD1_500_Z:+.2f}%")
    assert dD1_500_E > 4.5 and dD1_500_Z > 2.5

    # 5c. Positive-r_e 3-ex anomaly in BOTH E AND Z across ALL 6 MODELS at matched kappa_* = 1:
    print("  5c. Positive-r_e 3-ex anomaly in E AND Z across ALL 6 models at matched kappa_* = 1 (units E_n_bar, a_BB = 0):")
    print(f"      {'eta':>6} {'kn/k*':>5} | {'E3_A':>7} {'E3_B':>7} {'E3_D1':>7} {'E3_D2':>7} {'E3_C1':>7} {'E3_C2':>7} {'dEC1%':>7} | "
          f"{'Z3_A':>8} {'Z3_B':>8} {'Z3_D1':>8} {'Z3_D2':>8} {'Z3_C1':>8} {'Z3_C2':>8} {'dZC1%':>7}")
    for eta, kn in [(1.0, 2.0), (1.0, 5.0), (40.0 / 87.0, 1.5), (40.0 / 87.0, 4.0)]:
        m_r = eta / (1.0 + eta)
        matched = matched_cache[eta]
        n0 = kn**3 / (6.0 * math.pi**2)
        Enb = kn**2 / (4.0 * m_r)
        r3_all = {}
        for mod in ['A', 'B', 'D1', 'D2', 'C1', 'C2']:
            Rs, bt, _, _ = matched[mod]
            if abs(eta - 1.0) < 1e-9 and kn == 2.0 and mod == 'D1':
                r3_all[mod] = r_hf0
            else:
                r3_all[mod] = solve_3ex(n0, eta, mod, Rstar=Rs, beta=bt, kap_est=1.0)
        dEC1 = 100.0 * (r3_all['C1']['E'] - r3_all['B']['E']) / abs(r3_all['B']['E'])
        dZC1 = 100.0 * (r3_all['C1']['Z'] - r3_all['B']['Z']) / r3_all['B']['Z']
        print(f"      {eta:6.4f} {kn:5.1f} | {r3_all['A']['E']/Enb:7.3f} {r3_all['B']['E']/Enb:7.3f} {r3_all['D1']['E']/Enb:7.3f} {r3_all['D2']['E']/Enb:7.3f} "
              f"{r3_all['C1']['E']/Enb:7.3f} {r3_all['C2']['E']/Enb:7.3f} {dEC1:+6.2f}% | "
              f"{r3_all['A']['Z']:8.6f} {r3_all['B']['Z']:8.6f} {r3_all['D1']['Z']:8.6f} {r3_all['D2']['Z']:8.6f} {r3_all['C1']['Z']:8.6f} {r3_all['C2']['Z']:8.6f} {dZC1:+6.2f}%")
        if abs(eta - 1.0) < 1e-9 and kn == 2.0:
            z2_vals = [r3_all[m]['Z_2ex'] for m in ['A', 'B', 'D1', 'D2', 'C1', 'C2']]
            z2_spread = 100.0 * (max(z2_vals) - min(z2_vals)) / min(z2_vals)
            print(f"        (At eta=1, kn/k*=2.0: 2-ex Z across all 6 models is {min(z2_vals):.5f}..{max(z2_vals):.5f}, spread {z2_spread:.2f}%)")
            assert dEC1 < -19.0 and dZC1 < -49.0
            assert abs(r3_all['C1']['E'] - r3_all['C2']['E']) / abs(r3_all['C1']['E']) < 0.002
            assert abs(r3_all['D1']['E'] - r3_all['D2']['E']) / abs(r3_all['D1']['E']) < 0.001
        if abs(eta - 40.0 / 87.0) < 1e-9 and kn == 1.5:
            assert dEC1 < -31.0 and dZC1 < -58.0

    # ------------------------------------------------------------------------
    # SECTION 6: CONTINUOUS FESHBACH-WIDTH SWEEP (INCLUDING Z_2ex & 5%/10% CONTOURS)
    # ------------------------------------------------------------------------
    print("\n[6] CONTINUOUS FESHBACH-WIDTH SWEEP f_ch = 2 R* / r_e^{open} = 0.6855 / s_res (MATCHED kappa_* = 1)")
    for eta, kn_sw, fch_grid in [
        (1.0, 10.0, [0.0, 0.10, 0.25, 0.50, 1.0, 2.0, 5.0, float('inf')]),
        (40.0 / 87.0, 5.0, [0.0, 0.25, 0.50, 1.0, 2.0, 5.0, float('inf')])
    ]:
        m_r = eta / (1.0 + eta)
        n0 = kn_sw**3 / (6.0 * math.pi**2)
        xi_inv = math.sqrt(8.0 * math.pi * n0 * (0.01 / kn_sw))
        Enb = kn_sw**2 / (4.0 * m_r)
        E4_B_ref = e4_results[eta]['B']
        print(f"  eta = {eta:.4f}, k_n/kap_* = {kn_sw:.1f}, k_n a_BB = 0.01 (ref Model B E4B/E3B = {E4_B_ref:.4f}):")
        print(f"    {'f_ch':>5} {'s_res':>6} | {'kap*r_e':>10} {'mr a-^2|E|':>10} {'E4B/E3B':>8} {'d4B%':>7} | {'E2ex/Enb':>9} {'Z_2ex':>7} {'P_cl':>7}")
        e4_prev = 1e9
        for fch in fch_grid:
            if math.isinf(fch):
                mod, R0, b0, s_str = 'A', 0.5, 1.0, "0.00"
            elif fch == 0.0:
                mod, R0, b0, s_str = 'C1', 0.0, 3.0, "inf"
            else:
                mod, R0, b0, s_str = 'D1', 0.5 * fch, 3.0, f"{0.6855 / fch:.2f}"
            E3 = find_unitary_trimer(eta, mod, Rstar=R0, beta=b0, N=140)
            am0 = find_a_minus(eta, mod, Rstar=R0, beta=b0, N=140)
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
                E4 = find_tetramer(eta, mod, Rstar=Rs, beta=bt, E3_val=-1.0 / (2.0 * m_r), N1=18, N2=16, Nx=6, Nphi=8)
                e4_r = E4 / (-1.0 / (2.0 * m_r))
            r2 = solve_2ex(n0, xi_inv, eta, mod, Rstar=Rs, beta=bt, kap_est=1.0, N=100)
            d4b = 100.0 * (e4_r - E4_B_ref) / E4_B_ref
            f_s = "inf" if math.isinf(fch) else f"{fch:5.2f}"
            print(f"    {f_s:>5} {s_str:>6} | {re_v:+10.3e} {mr_am2_E:10.5f} {e4_r:8.4f} {d4b:+6.2f}% | {r2['E']/Enb:9.5f} {r2['Z']:7.4f} {r2['P_closed']:7.4f}")
            assert e4_r <= e4_prev + 0.01
            e4_prev = e4_r

    # ------------------------------------------------------------------------
    # SECTION 7: EXACT NARROW-RESONANCE THEORY (IIIa & IIIb) & IR SOFT-PHONON LAW
    # ------------------------------------------------------------------------
    print("\n[7] EXACT NARROW-RESONANCE LAWS (IIIa & IIIb) & UNIVERSAL IR SOFT-PHONON RESIDUE ESTIMATE")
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

    print("  7b. Sub-regime IIIa (mu << Omega_0, n_0=1, R*=10^4): Exact gapless 1-loop vs analytic c_IR & c_UV_Z:")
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
    assert abs(narrow_c_UV_Z(1.0) - (89.0 / 49.0) * math.sqrt(3.0 / 7.0)) < 1e-14
    print(f"      Exact eta=1 UV coeff: c_UV_Z(1) = (89/49)*sqrt(3/7) = {narrow_c_UV_Z(1.0):.6f} (vs Yoshida Eq.(16): 2*sqrt(3/7) = {2*math.sqrt(3/7):.6f})")

    print("  7c. Sub-regime IIIb (Omega_0 << mu): Exact Z - 1/2 = c_med_full(eta) * sqrt(a_BB / R*) vs solve_2ex:")
    for eta, R_u, N_2 in [(6.0 / 133.0, 1e13, 110), (0.25, 1e11, 100), (40.0 / 87.0, 1e10, 100), (1.0, 1e10, 100), (2.0, 1e10, 100), (20.0, 1e10, 100)]:
        n0_u, aB_u = 1.0, 1e-2
        r2 = solve_2ex(n0_u, math.sqrt(8.0 * math.pi * n0_u * aB_u), eta, 'A', Rstar=R_u, N=N_2)
        c_mf = narrow_c_med_full(eta)
        dZ_ana = c_mf * math.sqrt(aB_u / R_u)
        ratio = (r2['Z'] - 0.5) / dZ_ana
        print(f"      eta={eta:7.4f} (R*={R_u:.0e}): c_med={c_mf:.6f}, (Z-0.5)/analytic = {ratio:.6f}")
        assert abs(ratio - 1.0) < 0.005

    print("  7d. Universal IR Soft-Phonon Law Delta N_soft = (4/pi)(a_BB/xi)(Delta N)^2 I(m_B/m*):")
    C_bog_inf = (1.0 / math.pi) * narrow_I_alpha(0.0)
    C_gpe_inf = 1.0 / (4.0 * math.sqrt(2.0))
    assert abs(C_bog_inf - 1.0 / (math.sqrt(2.0) * math.pi)) < 1e-14
    assert abs(C_bog_inf / C_gpe_inf - 4.0 / math.pi) < 1e-14
    for eta in [0.25, 1.0, 4.0]:
        C_ana = (1.0 / math.pi) * ((1.0 + eta) / eta)**2 * narrow_I_alpha(1.0 / eta)
        C_quad, _ = quad(lambda x: (1.0 / math.pi) * ((1.0 + eta) / eta)**2 * x / (math.sqrt(x**2 + 2.0) * (math.sqrt(x**2 + 2.0) + x / eta)**2), 0.0, np.inf, epsrel=1e-13)
        assert abs(C_ana - C_quad) < 1e-12
    ratio_gpe_unitary = ((2.0 * math.sqrt(2.0) / (9.0 * math.pi**2.5)) * (1.5 * math.pi**(2.0 / 3.0))**2 * narrow_I_alpha(0.0)) / (1.0 / (8.0 * math.pi**(1.0 / 6.0)))
    assert abs(ratio_gpe_unitary - 4.0 / math.pi) < 1e-13
    print(f"      Weak-coupling C(inf) = 1/(sqrt(2) pi) = {C_bog_inf:.6f}; Bogoliubov/GPE ratio = 4/pi = {ratio_gpe_unitary:.6f}")
    print(f"      Light impurity (eta=0.01): C_Bog = {(1/math.pi)*(101**2)*narrow_I_alpha(100):.4f} (log), C_GPE = {(1/(4*math.sqrt(2)))*math.sqrt(101):.4f} (spurious eta^-1/2)")
    print("      Illustrative equilibrium ground-state estimate (NOT a spectral calculation) for eta=1,")
    print("      assuming f_eff in [5.405, 8.030], m*/m_B in [1.5, 2.5], at k_n a_BB = 0.005..0.028 (mu/E_n << 1):")
    for ka in [0.005, 0.015, 0.028]:
        na3 = (ka**3) / (6.0 * math.pi**2)
        mu_over_En = (4.0 / (3.0 * math.pi)) * ka
        dN_lo = (2.0 * math.sqrt(2.0) / (9.0 * math.pi**2.5)) * (5.405**2) * narrow_I_alpha(1.0 / 1.5) * (na3**(-1.0 / 6.0))
        dN_hi = (2.0 * math.sqrt(2.0) / (9.0 * math.pi**2.5)) * (8.030**2) * narrow_I_alpha(1.0 / 2.5) * (na3**(-1.0 / 6.0))
        print(f"        k_n a_BB={ka:.3f} (mu/E_n={mu_over_En:.4f}): Delta N_soft in [{dN_lo:.2f}, {dN_hi:.2f}], exp(-Delta N_soft) in [{math.exp(-dN_hi):.2e}, {math.exp(-dN_lo):.2e}]")

    # ------------------------------------------------------------------------
    # SECTION 8: MOBILE-IMPURITY REGIME IV (DIRECT REPULSIVE V_BB BLOCKADE)
    # ------------------------------------------------------------------------
    print("\n[8] MOBILE-IMPURITY REGIME IV: DIRECT REPULSIVE V_BB(a_BB, r_BB) BLOCKADE (3-BODY & 2-EX)")
    print("  8a. Exact mobile 3-body blockade threshold a*(eta) (r_I = 0.01 a_BB vs mobile Anderson Model A):")
    print(f"      {'eta':>6} | {'And a*/|re|':>11} | {'yam(1.5)':>9} {'yam(2.0)':>9} {'yam(3.0)':>9} | {'gau(1.27)':>9} {'gau(2.26)':>9}")
    a_and_cache = {}
    a_y15_cache = {}
    min_eig_eta2 = {}
    for eta in [1e5, 20.0, 10.0, 5.0, 2.0]:
        a_and = find_mobile_anderson_a_star(eta, Rstar=0.5, N=90)
        y15 = find_mobile_blockade_a_star(eta, 1.0, 'yam', 2.0, 'C1', 0.0, 300.0, N=75)
        y20 = find_mobile_blockade_a_star(eta, 1.0, 'yam', 1.5, 'C1', 0.0, 300.0, N=75)
        y30, mv_y30 = find_mobile_blockade_a_star(eta, 1.0, 'yam', 1.0, 'C1', 0.0, 300.0, N=75, return_min_eig=True)
        g13 = find_mobile_blockade_a_star(eta, 1.0, 'gauss', math.sqrt(math.pi), 'C1', 0.0, 300.0, N=75)
        g23, mv_g23 = find_mobile_blockade_a_star(eta, 1.0, 'gauss', 1.0, 'C1', 0.0, 300.0, N=75, return_min_eig=True)
        a_and_cache[eta] = a_and
        a_y15_cache[eta] = y15
        if eta == 2.0:
            min_eig_eta2['y30'] = mv_y30
            min_eig_eta2['g23'] = mv_g23
        y30_s = f"{y30:9.3f}" if not math.isnan(y30) else " no-cross"
        g23_s = f"{g23:9.3f}" if not math.isnan(g23) else " no-cross"
        print(f"      {eta:6g} | {a_and:11.5f} | {y15:9.3f} {y20:9.3f} {y30_s} | {g13:9.3f} {g23_s}")
    a_and_1 = find_mobile_anderson_a_star(1.0, Rstar=0.5, N=110)
    print(f"      Mobile blockade breakdown at eta=2 (no atom-dimer crossing over kap_d in [0.03, 5]/a_BB):")
    print(f"        min(lam_max - 1): yam(3.0) = {min_eig_eta2['y30']:+.4f} > 0, gau(2.26) = {min_eig_eta2['g23']:+.4f} > 0")
    print(f"      Benchmark check: Anderson a*(eta=1)/|r_eff| = {a_and_1:.5f}, a*(eta=1)/|a_-| = {a_and_1 / am_A:.6e} (Yoshida 2018 footnote 3: 4.86e-4)")
    assert min_eig_eta2['y30'] > 0.0 and min_eig_eta2['g23'] > 0.0
    assert abs(a_and_cache[1e5] - 3.142689) / 3.142689 < 1e-5
    assert abs((a_and_1 / am_A) - 4.86e-4) / 4.86e-4 < 5e-3
    assert 19.0 < a_y15_cache[1e5] < 20.1  # Approaches Levinsen 2021 zero-range V_BB limit 20.0 a_BB
    assert a_y15_cache[2.0] < a_y15_cache[5.0] < a_y15_cache[20.0] < a_y15_cache[1e5]

    # Exact Hellmann-Feynman check of variational mobile direct-V_BB 2-ex solver:
    r_vb0 = solve_2ex_mobile_direct_VBB(1.0, 0.01, 2.0, 'yam', 2.0, 'C1', 0.0, 300.0 / 0.01, a_inv=0.0, N=70)
    da_v = 1e-5
    r_vbp = solve_2ex_mobile_direct_VBB(1.0, 0.01, 2.0, 'yam', 2.0, 'C1', 0.0, 300.0 / 0.01, a_inv=+da_v, N=70)
    r_vbm = solve_2ex_mobile_direct_VBB(1.0, 0.01, 2.0, 'yam', 2.0, 'C1', 0.0, 300.0 / 0.01, a_inv=-da_v, N=70)
    C_fd_v = -8.0 * math.pi * (2.0 / 3.0) * (r_vbp['E'] - r_vbm['E']) / (2.0 * da_v)
    rel_vb = abs(r_vb0['C_tan'] - C_fd_v) / C_fd_v
    print(f"  8b. Variational mobile direct-V_BB 2-ex Hellmann-Feynman check (eta=2, n^1/3 a_BB=0.01):")
    print(f"      C_tan = {r_vb0['C_tan']:.6f}, C_fd = {C_fd_v:.6f} (rel {rel_vb:.2e})")
    assert rel_vb < 1e-7

    print("  8c. Mobile 2-ex unitary polaron (E in n^{2/3}/m_B & Z): Direct V_BB vs matched-a*(eta) Anderson:")
    print(f"      {'eta':>6} {'n^1/3 aB':>8} | {'E(y1.5)':>8} {'E(y3.0)':>8} {'E(g1.3)':>8} {'E(And*)':>8} {'dE_rBB%':>8} {'dE_And%':>8} | {'Z(y1.5)':>7} {'Z(y3.0)':>7} {'Z(And*)':>7} {'Pcl(A*)':>7}")
    a_and_cache[1e4] = find_mobile_anderson_a_star(1e4, Rstar=0.5, N=90)
    a_y15_cache[1e4] = find_mobile_blockade_a_star(1e4, 1.0, 'yam', 2.0, 'C1', 0.0, 300.0, N=75)
    r_vbb_audit = {}
    for eta in [2.0, 5.0, 20.0, 1e4]:
        Rstar_match_over_aB = 0.5 * (a_y15_cache[eta] / a_and_cache[eta])
        for n13_aB in [0.003, 0.010, 0.030]:
            ry15 = solve_2ex_mobile_direct_VBB(1.0, n13_aB, eta, 'yam', 2.0, 'C1', 0.0, 300.0 / n13_aB, N=70)
            ry30 = solve_2ex_mobile_direct_VBB(1.0, n13_aB, eta, 'yam', 1.0, 'C1', 0.0, 300.0 / n13_aB, N=70)
            rg13 = solve_2ex_mobile_direct_VBB(1.0, n13_aB, eta, 'gauss', math.sqrt(math.pi), 'C1', 0.0, 300.0 / n13_aB, N=70)
            rAnd = solve_2ex_mobile_direct_VBB(1.0, n13_aB, eta, 'none', 2.0, 'A', Rstar_match_over_aB * n13_aB, 1.0, N=70)
            if eta == 2.0 and n13_aB == 0.030:
                r_vbb_audit['y15'] = ry15
                r_vbb_audit['y30'] = ry30
            dE_rbb = 100.0 * (ry30['E'] - ry15['E']) / abs(ry15['E'])
            dE_and = 100.0 * (rAnd['E'] - ry15['E']) / abs(ry15['E'])
            print(f"      {eta:6g} {n13_aB:8.3f} | {ry15['E']:8.4f} {ry30['E']:8.4f} {rg13['E']:8.4f} {rAnd['E']:8.4f} {dE_rbb:+7.2f}% {dE_and:+7.2f}% | "
                  f"{ry15['Z']:7.4f} {ry30['Z']:7.4f} {rAnd['Z']:7.4f} {rAnd['P_closed']:7.4f}")
            if n13_aB == 0.003:
                assert abs(ry15['E'] - rg13['E']) / abs(ry15['E']) < 0.002
                assert abs(dE_and) < 2.0
            if n13_aB == 0.030:
                assert dE_and > 12.0  # Spurious negative 2-body r_e of Anderson proxy breaks down!

    # ------------------------------------------------------------------------
    # SECTION 9: EXACT MOBILE LLP-GPE SOLVER, VARIATIONAL BOUND, & DMC
    # ------------------------------------------------------------------------
    print("\n[9] EXACT MOBILE LLP-GPE SOLVER, VARIATIONAL BREAKDOWN BOUND, & DMC BENCHMARKS")
    pots = calibrate_local_potentials()
    print("  9a. Calibrated unitary local potentials (exact 1/a_IB = 0):")
    for name in ['PT', 'Gauss', 'SW', 'SR0']:
        p = pots[name]
        print(f"      {name:>5}: r_e/r_c = {p['r_e']:.6f}, R_GPE/r_c = {p['R_GPE']:.6f}, r_e/R_GPE = {p['r_e']/p['R_GPE']:.4f}")
    assert abs(pots['PT']['r_e'] - 2.0) < 1e-4
    assert abs(pots['SR0']['r_e']) < 1e-7 and pots['SR0']['R_GPE'] > 0.42

    print("  9b. Collapse onto R_GPE (NOT r_e!) at delta = R_GPE/xi_bar << 1 vs shape breakdown at delta = 1:")
    e_1e4, e_1e3, e_1 = {}, {}, {}
    for delta, store in [(1e-4, e_1e4), (1e-3, e_1e3), (1.0, e_1)]:
        E_myg = -2.0 * math.pi * (3.0 * delta**(1.0 / 3.0) - 2.0 * math.sqrt(2.0) * delta**(2.0 / 3.0) + 4.0 * delta * math.log(delta))
        for name in ['PT', 'Gauss', 'SR0']:
            r = solve_llp_gpe(pots[name]['U'], delta / pots[name]['R_GPE'], N=4800, y_core=0.05)
            store[name] = r['E_over_Exi']
        print(f"      delta={delta:6.1e}: PT={store['PT']:.5f}, Gauss={store['Gauss']:.5f}, SR0(r_e=0)={store['SR0']:.5f} (MYG={E_myg:.5f})")
    assert abs(e_1e4['PT'] - e_1e4['SR0']) / abs(e_1e4['PT']) < 0.0015
    assert abs(e_1e3['PT'] - e_1e3['SR0']) / abs(e_1e3['PT']) < 0.006
    assert abs(e_1['PT'] - e_1['SR0']) / abs(e_1['PT']) > 0.50

    print("  9c. Rigorous variational breakdown bound R_GPE / a_BB < (16/27) * eta / (1 + eta) (n a_BB^3 = 1e-10):")
    n0_d = 1.0 / (6.0 * math.pi**2)
    aB_d = (1e-10 / n0_d)**(1.0 / 3.0)
    for eta in [0.25, 1.0, 4.0, 1e4]:
        m_r = eta / (1.0 + eta)
        xi_bar = 1.0 / math.sqrt(8.0 * math.pi * n0_d * aB_d * m_r)
        E_xibar = n0_d * xi_bar / (2.0 * m_r)
        E1_0 = -((2.0 * math.pi**2)**(1.0 / 3.0)) * (n0_d**(2.0 / 3.0)) / m_r
        Rc = (16.0 / 27.0) * m_r * aB_d
        delta = Rc / xi_bar
        r_gpe = solve_llp_gpe(pots['PT']['U'], (Rc / pots['PT']['R_GPE']) / xi_bar, N=4800, y_core=0.05)
        E_gpe = r_gpe['E_over_Exi'] * E_xibar
        sub_fac = 1.0 - (2.0 * math.sqrt(2.0) / 3.0) * (delta**(1.0 / 3.0)) + (4.0 / 3.0) * (delta**(2.0 / 3.0)) * math.log(delta)
        ratio_asym = E_gpe / (E1_0 * sub_fac)
        print(f"      eta={eta:7.2f}: R_c/a_BB = {Rc/aB_d:.5f}, delta = {delta:.2e} => E_GPE/E_1ex = {E_gpe/E1_0:.5f} (MYG 3-term = {sub_fac:.5f}, ratio={ratio_asym:.5f})")
        assert abs(ratio_asym - 1.0) < 0.007

    print("  9d. Comparison vs Pena Ardila & Giorgini (2016) DMC Table I (hard-sphere a_BB, zero-range IB, units mu_0):")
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

    # ------------------------------------------------------------------------
    # SECTION 10: QUANTIFIED GRID & UV-CUTOFF CONVERGENCE AUDIT
    # ------------------------------------------------------------------------
    print("\n[10] QUANTIFIED GRID & UV-CUTOFF CONVERGENCE AUDIT (PRODUCTION VS REFINED GRIDS)")
    # 10a. 4-body E4B/E3B convergence at lightest mass ratio (eta=6/133) and equal mass (eta=1):
    m_li = matched_cache[6.0 / 133.0]
    mr_li = (6.0 / 133.0) / (1.0 + 6.0 / 133.0)
    E3_li = -1.0 / (2.0 * mr_li)
    e4_li_A_ref = find_tetramer(6.0 / 133.0, 'A', Rstar=m_li['A'][0], beta=m_li['A'][1], E3_val=E3_li, N1=26, N2=22, Nx=10, Nphi=6,
                                ln_r_bracket=(math.log(e4_results[6.0 / 133.0]['A']) - 0.03, math.log(e4_results[6.0 / 133.0]['A']) + 0.03)) / E3_li
    e4_li_C1_ref = find_tetramer(6.0 / 133.0, 'C1', Rstar=m_li['C1'][0], beta=m_li['C1'][1], E3_val=E3_li, N1=22, N2=16, Nx=10, Nphi=16,
                                 ln_r_bracket=(math.log(e4_results[6.0 / 133.0]['C1']) - 0.03, math.log(e4_results[6.0 / 133.0]['C1']) + 0.03)) / E3_li
    e4_1_D1_ref = find_tetramer(1.0, 'D1', Rstar=Rs_D1_1, beta=bt_D1_1, E3_val=-1.0, N1=24, N2=20, Nx=8, Nphi=10,
                                ln_r_bracket=(math.log(e4_results[1.0]['D1']) - 0.03, math.log(e4_results[1.0]['D1']) + 0.03)) / (-1.0)
    err_4b_liA = abs(e4_li_A_ref - e4_results[6.0 / 133.0]['A']) / e4_li_A_ref
    err_4b_liC1 = abs(e4_li_C1_ref - e4_results[6.0 / 133.0]['C1']) / e4_li_C1_ref
    err_4b_1D1 = abs(e4_1_D1_ref - e4_results[1.0]['D1']) / e4_1_D1_ref
    print(f"  10a. 4-body E4B/E3B: eta=6/133 A  ({e4_results[6.0/133.0]['A']:.5f} vs ref {e4_li_A_ref:.5f}, rel {100*err_4b_liA:.3f}%)")
    print(f"                       eta=6/133 C1 ({e4_results[6.0/133.0]['C1']:.5f} vs ref {e4_li_C1_ref:.5f}, rel {100*err_4b_liC1:.3f}%)")
    print(f"                       eta=1.0   D1 ({e4_results[1.0]['D1']:.5f} vs ref {e4_1_D1_ref:.5f}, rel {100*err_4b_1D1:.3f}%)")
    assert err_4b_liA < 0.002 and err_4b_liC1 < 0.001 and err_4b_1D1 < 0.001

    # 10b. 3-excitation E_3ex & Z_3ex convergence (Model D1 at kn/k*=2 & n^{1/3}|a_-|=500):
    r3_k2_ref = solve_3ex(n0_hf, 1.0, 'D1', Rstar=Rs_D1_1, beta=bt_D1_1, kap_est=1.0, N1=20, N2=18, Nx=6, Nphi=8, root_tol=1e-7)
    n0_500_D1 = (500.0 / abs(matched_1['D1'][3]))**3
    mu0_500_D1 = 0.5 * ((6.0 * math.pi**2 * n0_500_D1)**(2.0 / 3.0))
    r3_500_ref = solve_3ex(n0_500_D1, 1.0, 'D1', Rstar=Rs_D1_1, beta=bt_D1_1, kap_est=1.0, N1=20, N2=18, Nx=6, Nphi=8, root_tol=1e-7)
    err_3e_k2 = abs(r3_k2_ref['E'] - r_hf0['E']) / abs(r3_k2_ref['E'])
    err_3z_k2 = abs(r3_k2_ref['Z'] - r_hf0['Z']) / r3_k2_ref['Z']
    err_3e_500 = abs(r3_500_ref['E'] / mu0_500_D1 - yosh_res[500.0]['D1'][0]) / abs(r3_500_ref['E'] / mu0_500_D1)
    err_3z_500 = abs(r3_500_ref['Z'] - yosh_res[500.0]['D1'][1]) / r3_500_ref['Z']
    print(f"  10b. 3-ex D1 (kn/k*=2)    : rel dE = {100*err_3e_k2:.4f}%, rel dZ = {100*err_3z_k2:.4f}%")
    print(f"       3-ex D1 (n^1/3|a|=500): rel dE = {100*err_3e_500:.4f}%, rel dZ = {100*err_3z_500:.4f}%")
    assert err_3e_k2 < 5e-4 and err_3z_k2 < 5e-4 and err_3e_500 < 5e-4 and err_3z_500 < 5e-4

    # 10c. Mobile Regime IV direct-V_BB convergence (N=70->110 & r_I=0.01->0.003 a_BB at eta=2):
    a_y15_ref = find_mobile_blockade_a_star(2.0, 1.0, 'yam', 2.0, 'C1', 0.0, 300.0, N=110)
    ry30_ref = solve_2ex_mobile_direct_VBB(1.0, 0.030, 2.0, 'yam', 1.0, 'C1', 0.0, 300.0 / 0.030, N=110)
    ry15_rI = solve_2ex_mobile_direct_VBB(1.0, 0.030, 2.0, 'yam', 2.0, 'C1', 0.0, 1000.0 / 0.030, N=90)
    err_a_st = abs(a_y15_ref - a_y15_cache[2.0]) / a_y15_ref
    err_vbb_E = abs(ry30_ref['E'] - r_vbb_audit['y30']['E']) / abs(ry30_ref['E'])
    err_vbb_Z = abs(ry30_ref['Z'] - r_vbb_audit['y30']['Z']) / ry30_ref['Z']
    shift_rI_E = abs(ry15_rI['E'] - r_vbb_audit['y15']['E']) / abs(ry15_rI['E'])
    print(f"  10c. Mobile Regime IV (eta=2): a*(N75->110) rel {100*err_a_st:.4f}%; 2-ex y3.0 (N70->110) rel dE={100*err_vbb_E:.4f}%, dZ={100*err_vbb_Z:.4f}%")
    print(f"       Short-range IB sensitivity (r_I=0.01->0.003 a_BB, y1.5, n^1/3 a_BB=0.030): rel dE = {100*shift_rI_E:.3f}%")
    assert err_a_st < 1e-4 and err_vbb_E < 5e-4 and err_vbb_Z < 5e-4 and shift_rI_E < 1e-3

    # 10d. Mobile LLP-GPE finite-difference convergence at delta=1e-4 (N=4800 vs N=8000):
    r_gpe_ref = solve_llp_gpe(pots['PT']['U'], 1e-4 / pots['PT']['R_GPE'], N=8000, y_core=0.05)
    err_gpe = abs(r_gpe_ref['E_over_Exi'] - e_1e4['PT']) / abs(r_gpe_ref['E_over_Exi'])
    print(f"  10d. Mobile LLP-GPE (PT, delta=1e-4, N4800->8000): {e_1e4['PT']:.6f} vs {r_gpe_ref['E_over_Exi']:.6f} (rel {100*err_gpe:.4f}%)")
    assert err_gpe < 5e-4

    elapsed = time.time() - t_start
    print("\n" + "=" * 96)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {elapsed:.2f} s")
    print("=" * 96)


if __name__ == '__main__':
    main()
