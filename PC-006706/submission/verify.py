#!/usr/bin/env python3
"""
Self-Contained Verification Suite for Physics Commons Problem PC-006706:
  DS-3fBGK: Doubly-Stochastic Graph-Laplacian 3-Flavor Subgrid Closure for
  Fast Neutrino Flavor Conversion, Validated on QKE Box/Slab Benchmarks
  (Plus Illustrative 1D Spherical Fixed-Background Analytic-Profile Sensitivity Tests;
  No Coupled CCSN Radiation-Hydrodynamics Runs).

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no numba, no network).
Deterministic (fixed seeds), runs in ~80-120 seconds using parallel CPU workers.

Verifies:
  Part 1: Exact Mathematical Theorems 1-5, Exact K_3 Spectral-Norm Step & Single-Step
          Stiff-Limit Diagnostic (1-pair, 4-species, and asymmetric multi-pair regimes vs
          the uniform beta=2/3 cap and adaptive substepping), Fermi-Dirac M1 Realizability
          (2604.24970 Eq. 17), Schur-Majorization H-Theorem, Discrete Lyapunov Decay,
          S_3/SO(3) Equivariance, Stiff & Intermediate-Timestep Head-to-Head Comparison
          (dt/tau in [0.1, 1e4]) vs Direct Eq. (11) Explicit Euler, Naive Pointwise Implicit
          (2506.07017 Sec. III.A.3), and Liu et al. (2025, 2503.18145) Sec. V / Eq. (2)
          Two-Stage Semi-Implicit Relaxation, plus Relativistic Lorentz-Boost & Two-Beam Check.
  Part 2: Exact Multi-Angle Linear Stability Analysis (LSA) across 14 regimes comparing
          published Liu+2025 Eq. (6) rate sqrt(AB)/(2*pi), unscaled sqrt(AB), pure Lorentz
          scalar sqrt(-J_+ . J_-), and comoving two-beam lobe-angle rate sigma_lobe.
  Part 3: Suite A - All 4 Published Liu et al. (2025, arXiv:2503.18145) 3-Flavor QKE Benchmarks
          (Ef-2f, Cross1-3f, Cross2-3f, Cross3-3f) + kernel-vs-rate ablation.
  Part 4: Suite B - New 3-Flavor QKE Stress Tests (MuonAsym-3f, MultiCross-3f, Coll-3f with
          asymmetric collisions & macro-step dt=50 mu^-1) + Coll-3f kernel/rate/propagator ablation.
  Part 5: Suite C - 3D Non-Axisymmetric NSM1 (Richers et al. 2024, arXiv:2409.04405 Tables II-III,
          Eqs. 23-25) and NSM1-3f-Muon 3D-Momentum 1D-Space 3-Flavor QKE Benchmarks.
  Part 6: Suite D2 - Direct Global 1D Open-Boundary Advective + Collisional 3-Flavor QKE
          (with PMNS H_vac seeding) vs 16x Coarser Space/Time Subgrid Transport, including
          full 2x3 kernel x rate ablation matrix and propagator-control comparison (including
          Liu+2025 Sec. V / Eq. (2) two-stage semi-implicit relaxation).
  Part 7: Suite D1 - Illustrative 1D Spherical Fixed-Background Multi-Energy Transport
          Sensitivity Tests on Hand-Written Analytic Profiles (1.1 ms, frozen background,
          no hydrodynamics, no QKE/RHD reference solution).
"""

import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.optimize import brentq
from scipy.spatial.transform import Rotation


# =============================================================================
# 1. EXACT 3x3 HERMITIAN QKE OPERATORS & SOLVERS
# =============================================================================

def pack_hermitian(M):
    """Pack (..., 3, 3) Hermitian matrix array into (9, ...) real array."""
    out = np.empty((9,) + M.shape[:-2], dtype=np.float64)
    out[0] = M[..., 0, 0].real
    out[1] = M[..., 1, 1].real
    out[2] = M[..., 2, 2].real
    out[3] = M[..., 0, 1].real
    out[4] = M[..., 0, 1].imag
    out[5] = M[..., 0, 2].real
    out[6] = M[..., 0, 2].imag
    out[7] = M[..., 1, 2].real
    out[8] = M[..., 1, 2].imag
    return out


def unpack_hermitian(P):
    """Unpack (9, ...) real array into (..., 3, 3) complex Hermitian array."""
    M = np.empty(P.shape[1:] + (3, 3), dtype=np.complex128)
    M[..., 0, 0] = P[0]
    M[..., 1, 1] = P[1]
    M[..., 2, 2] = P[2]
    M[..., 0, 1] = P[3] + 1j * P[4]
    M[..., 1, 0] = P[3] - 1j * P[4]
    M[..., 0, 2] = P[5] + 1j * P[6]
    M[..., 2, 0] = P[5] - 1j * P[6]
    M[..., 1, 2] = P[7] + 1j * P[8]
    M[..., 2, 1] = P[7] - 1j * P[8]
    return M


def minus_i_commutator_packed(H, R, out=None):
    """Exact -i [H, R] in 9-real-component packed Hermitian representation."""
    if out is None:
        out = np.empty_like(R)
    h00, h11, h22 = H[0], H[1], H[2]
    h01r, h01i = H[3], H[4]
    h02r, h02i = H[5], H[6]
    h12r, h12i = H[7], H[8]

    r00, r11, r22 = R[0], R[1], R[2]
    r01r, r01i = R[3], R[4]
    r02r, r02i = R[5], R[6]
    r12r, r12i = R[7], R[8]

    im01 = h01i * r01r - h01r * r01i
    im02 = h02i * r02r - h02r * r02i
    im12 = h12i * r12r - h12r * r12i

    out[0] = 2.0 * (im01 + im02)
    out[1] = 2.0 * (-im01 + im12)
    out[2] = 2.0 * (-im02 - im12)

    dh01 = h00 - h11
    dr01 = r00 - r11
    a01 = dh01 * r01r - dr01 * h01r + (h02r * r12r + h02i * r12i) - (r02r * h12r + r02i * h12i)
    b01 = dh01 * r01i - dr01 * h01i + (h02i * r12r - h02r * r12i) - (r02i * h12r - r02r * h12i)
    out[3] = b01
    out[4] = -a01

    dh02 = h00 - h22
    dr02 = r00 - r22
    a02 = dh02 * r02r - dr02 * h02r + (h01r * r12r - h01i * r12i) - (r01r * h12r - r01i * h12i)
    b02 = dh02 * r02i - dr02 * h02i + (h01r * r12i + h01i * r12r) - (r01r * h12i + r01i * h12r)
    out[5] = b02
    out[6] = -a02

    dh12 = h11 - h22
    dr12 = r11 - r22
    a12 = dh12 * r12r - dr12 * h12r + (h01r * r02r + h01i * r02i) - (r01r * h02r + r01i * h02i)
    b12 = dh12 * r12i - dr12 * h12i + (h01r * r02i - h01i * r02r) - (r01r * h02i - r01i * h02r)
    out[7] = b12
    out[8] = -a12
    return out


def gaussian_dist(v, w, xi, alpha):
    raw = np.exp(-((v - 1.0) ** 2) / (2.0 * xi ** 2))
    norm = float(np.sum(0.5 * w * raw))
    return (alpha / norm) * raw


def solve_qke_1d_periodic(
    f_nu_init, f_nubar_init, v, w,
    L=480.0, Nz=384, T=4000.0, dt=1.4, seed=42, eps_seed=1e-4,
    hypervisc=0.4, coll_rates=None, record_every=50.0,
):
    """Strang-split spectral advection + RK4 nonlinear 3-flavor QKE solver in 1D periodic box."""
    Nv = len(v)
    wt = 0.5 * w
    wt_v = wt * v
    dz = L / Nz
    n_steps = int(np.ceil(T / dt))
    dt = T / n_steps

    k = 2.0 * np.pi * np.fft.rfftfreq(Nz, d=dz)
    k_max = np.pi / dz
    hv = (hypervisc / dz) * (k / k_max) ** 8
    lin_op = -1j * v[:, None] * k[None, :] - hv[None, :]
    exp_half = np.exp(0.5 * dt * lin_op)
    exp_full = np.exp(dt * lin_op)

    rng = np.random.default_rng(seed)
    Y = np.zeros((2, 9, Nv, Nz), dtype=np.float64)
    for fi in range(3):
        Y[0, fi] = f_nu_init[fi][:, None]
        Y[1, fi] = f_nubar_init[fi][:, None]

    n_k_seed = max(8, min(Nz // 4, int(L / 4.0)))
    z = np.arange(Nz) * dz
    m_arr = np.arange(1, n_k_seed + 1, dtype=np.float64)
    kz_mat = (2.0 * np.pi / L) * np.outer(m_arr, z)
    for s in range(2):
        scale = np.maximum(Y[s, 0] + Y[s, 1] + Y[s, 2], 1e-3) / 3.0
        for comp in range(3, 9):
            phases = rng.uniform(0.0, 2.0 * np.pi, size=n_k_seed)
            amps = rng.normal(0.0, 1.0, size=n_k_seed) / np.sqrt(n_k_seed)
            prof = amps @ np.cos(kz_mat + phases[:, None])
            prof /= (np.std(prof) + 1e-12)
            Y[s, comp] = eps_seed * scale * prof[None, :]

    has_coll = coll_rates is not None
    if has_coll:
        g_nu = np.asarray(coll_rates["gamma_nu"], dtype=np.float64)
        g_nb = np.asarray(coll_rates["gamma_nubar"], dtype=np.float64)
        feq_nu = np.asarray(coll_rates["f_nu_eq"], dtype=np.float64)
        feq_nb = np.asarray(coll_rates["f_nubar_eq"], dtype=np.float64)
        g_off_nu = np.array([
            0.5 * (g_nu[0] + g_nu[1]), 0.5 * (g_nu[0] + g_nu[1]),
            0.5 * (g_nu[0] + g_nu[2]), 0.5 * (g_nu[0] + g_nu[2]),
            0.5 * (g_nu[1] + g_nu[2]), 0.5 * (g_nu[1] + g_nu[2]),
        ])
        g_off_nb = np.array([
            0.5 * (g_nb[0] + g_nb[1]), 0.5 * (g_nb[0] + g_nb[1]),
            0.5 * (g_nb[0] + g_nb[2]), 0.5 * (g_nb[0] + g_nb[2]),
            0.5 * (g_nb[1] + g_nb[2]), 0.5 * (g_nb[1] + g_nb[2]),
        ])

    def nl_rhs(state):
        D = state[0] - state[1]
        D0 = np.einsum("v,cvz->cz", wt, D)
        D1 = np.einsum("v,cvz->cz", wt_v, D)
        H = D0[:, None, :] - v[None, :, None] * D1[:, None, :]
        dY = np.empty_like(state)
        minus_i_commutator_packed(H, state[0], out=dY[0])
        minus_i_commutator_packed(H, state[1], out=dY[1])
        if has_coll:
            for fi in range(3):
                if g_nu[fi] > 0.0:
                    dY[0, fi] += g_nu[fi] * (feq_nu[fi][:, None] - state[0, fi])
                if g_nb[fi] > 0.0:
                    dY[1, fi] += g_nb[fi] * (feq_nb[fi][:, None] - state[1, fi])
            for ci in range(6):
                if g_off_nu[ci] > 0.0:
                    dY[0, 3 + ci] -= g_off_nu[ci] * state[0, 3 + ci]
                if g_off_nb[ci] > 0.0:
                    dY[1, 3 + ci] -= g_off_nb[ci] * state[1, 3 + ci]
        return dY

    def advect(state, op):
        Fk = np.fft.rfft(state, axis=-1)
        Fk *= op[None, None, :, :]
        return np.fft.irfft(Fk, n=Nz, axis=-1)

    rec_stride = max(1, int(round(record_every / dt)))
    times = [0.0]
    f_avg_hist = [Y[:, :3].mean(axis=-1).copy()]

    Y = advect(Y, exp_half)
    for step in range(1, n_steps + 1):
        k1 = nl_rhs(Y)
        k2 = nl_rhs(Y + 0.5 * dt * k1)
        k3 = nl_rhs(Y + 0.5 * dt * k2)
        k4 = nl_rhs(Y + dt * k3)
        Y += (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        if step % rec_stride == 0 or step == n_steps:
            Y = advect(Y, exp_half)
            times.append(step * dt)
            f_avg_hist.append(Y[:, :3].mean(axis=-1).copy())
            if step < n_steps:
                Y = advect(Y, exp_half)
        else:
            Y = advect(Y, exp_full)

    return {"t": np.array(times), "f_avg": np.array(f_avg_hist)}


def solve_qke_1d_space_3d_angle(
    f_nu_init, f_nb_init, dirs, wt,
    L=80.0, Nz=192, T=200.0, dt=0.35, seed=42, eps_seed=1e-4, hypervisc=0.4,
):
    """Exact 3-flavor QKE in 1D space (z) with full 3D non-axisymmetric momentum space on S^2."""
    N_dir = len(dirs)
    vz = dirs[:, 2]
    wt_nx = wt * dirs[:, 0]
    wt_ny = wt * dirs[:, 1]
    wt_nz = wt * dirs[:, 2]
    dz = L / Nz
    n_steps = int(np.ceil(T / dt))
    dt = T / n_steps

    k = 2.0 * np.pi * np.fft.rfftfreq(Nz, d=dz)
    k_max = np.pi / dz
    hv = (hypervisc / dz) * (k / k_max) ** 8
    lin_op = -1j * vz[:, None] * k[None, :] - hv[None, :]
    exp_half = np.exp(0.5 * dt * lin_op)
    exp_full = np.exp(dt * lin_op)

    rng = np.random.default_rng(seed)
    Y = np.zeros((2, 9, N_dir, Nz), dtype=np.float64)
    for fi in range(3):
        Y[0, fi] = f_nu_init[fi][:, None]
        Y[1, fi] = f_nb_init[fi][:, None]

    n_k_seed = max(8, min(Nz // 4, 32))
    z = np.arange(Nz) * dz
    m_arr = np.arange(1, n_k_seed + 1, dtype=np.float64)
    kz_mat = (2.0 * np.pi / L) * np.outer(m_arr, z)
    for s in range(2):
        scale = np.maximum(Y[s, 0] + Y[s, 1] + Y[s, 2], 1e-3) / 3.0
        for comp in range(3, 9):
            phases = rng.uniform(0.0, 2.0 * np.pi, size=n_k_seed)
            amps = rng.normal(0.0, 1.0, size=n_k_seed) / np.sqrt(n_k_seed)
            prof = amps @ np.cos(kz_mat + phases[:, None])
            prof /= (np.std(prof) + 1e-12)
            Y[s, comp] = eps_seed * scale * prof[None, :]

    def nl_rhs(state):
        D = state[0] - state[1]
        D0 = np.einsum("d,cdz->cz", wt, D)
        Dx = np.einsum("d,cdz->cz", wt_nx, D)
        Dy = np.einsum("d,cdz->cz", wt_ny, D)
        Dz = np.einsum("d,cdz->cz", wt_nz, D)
        H = (D0[:, None, :]
             - dirs[None, :, 0, None] * Dx[:, None, :]
             - dirs[None, :, 1, None] * Dy[:, None, :]
             - dirs[None, :, 2, None] * Dz[:, None, :])
        dY = np.empty_like(state)
        minus_i_commutator_packed(H, state[0], out=dY[0])
        minus_i_commutator_packed(H, state[1], out=dY[1])
        return dY

    def advect(state, op):
        Fk = np.fft.rfft(state, axis=-1)
        Fk *= op[None, None, :, :]
        return np.fft.irfft(Fk, n=Nz, axis=-1)

    rec_stride = max(1, n_steps // 40)
    f_hist = [Y[:, :3].mean(axis=-1).copy()]
    t_hist = [0.0]

    Y = advect(Y, exp_half)
    for step in range(1, n_steps + 1):
        k1 = nl_rhs(Y)
        k2 = nl_rhs(Y + 0.5 * dt * k1)
        k3 = nl_rhs(Y + 0.5 * dt * k2)
        k4 = nl_rhs(Y + dt * k3)
        Y += (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        if step % rec_stride == 0 or step == n_steps:
            Y = advect(Y, exp_half)
            f_hist.append(Y[:, :3].mean(axis=-1).copy())
            t_hist.append(step * dt)
            if step < n_steps:
                Y = advect(Y, exp_half)
        else:
            Y = advect(Y, exp_full)

    return np.array(t_hist), np.array(f_hist)


# =============================================================================
# 2. DS-3fBGK CONSTRUCTION & PUBLISHED BASELINES
# =============================================================================

def lambda_max_k3(r01, r02, r12):
    """
    Exact worst-case K_3 graph-Laplacian spectral norm over P_ij in [1/2, 1]:
      Lambda_max(r) = (1/2) * [ (r01 + r02 + r12)
                                + sqrt( ((r01-r02)^2 + (r02-r12)^2 + (r12-r01)^2) / 2 ) ].
    Reduces to r_ij for 1 active pair, (3/2)*r for 2 symmetric or 3 equal pairs.
    """
    s = r01 + r02 + r12
    q = 0.5 * ((r01 - r02) ** 2 + (r02 - r12) ** 2 + (r12 - r01) ** 2)
    return 0.5 * (s + np.sqrt(max(q, 0.0)))


def pairwise_box_survival(G, wt):
    """Discontinuous box-like survival probability P_ij in [1/2, 1] (2503.18145 Eqs. 8-9)."""
    pos = G > 0.0
    neg = G < 0.0
    B = float(np.sum(wt[pos] * G[pos]))
    A = float(np.sum(wt[neg] * (-G[neg])))
    P = np.ones_like(G)
    if A <= 1e-15 or B <= 1e-15:
        return P, A, B, False
    if B >= A:
        P[neg] = 0.5
        P[~neg] = 1.0 - A / (2.0 * B)
    else:
        P[pos] = 0.5
        P[~pos] = 1.0 - B / (2.0 * A)
    return P, A, B, True


def find_1d_crossings(v, G):
    """Find all linearly-interpolated zero crossings v_{c,m} of G(v) on ordered 1D grid v."""
    crossings = []
    for k in range(len(v) - 1):
        if G[k] == 0.0:
            crossings.append(float(v[k]))
        elif G[k] * G[k + 1] < 0.0:
            frac = -G[k] / (G[k + 1] - G[k])
            crossings.append(float(v[k] + frac * (v[k + 1] - v[k])))
    if G[-1] == 0.0:
        crossings.append(float(v[-1]))
    return np.array(crossings, dtype=np.float64)


def _solve_power_width(d2_L, absG_w_L, I_small, I_large, power=0.5):
    """Solve sum(absG_w_L * (1 + d2_L / w^2)^(-power)) = I_small via safeguarded Newton."""
    lo, hi = -30.0, 30.0

    def eval_rd(log_w):
        u = d2_L * np.exp(-2.0 * log_w)
        base = 1.0 + u
        h = base ** (-power)
        R = float(np.sum(absG_w_L * h)) - I_small
        dR = 2.0 * power * float(np.sum(absG_w_L * h * (u / base)))
        return R, dR, h

    r_lo, _, _ = eval_rd(lo)
    r_hi, _, _ = eval_rd(hi)
    if r_lo >= 0.0 or r_hi <= 0.0:
        return np.full_like(d2_L, I_small / I_large)

    d_med = float(np.sqrt(np.median(d2_L))) if len(d2_L) > 0 else 0.1
    x = float(np.clip(np.log(max(d_med, 1e-6)), lo + 1.0, hi - 1.0))
    a_b, b_b = lo, hi
    h_L = None
    for _ in range(30):
        R, dR, h_cur = eval_rd(x)
        if R < 0.0:
            a_b = x
        else:
            b_b = x
        if abs(R) <= 1e-14 * I_large or (b_b - a_b) <= 1e-13:
            h_L = h_cur
            break
        x_new = x - R / dR if dR > 1e-30 else 0.5 * (a_b + b_b)
        x = 0.5 * (a_b + b_b) if (x_new <= a_b or x_new >= b_b) else x_new
    if h_L is None:
        lw = brentq(lambda z: eval_rd(z)[0], a_b, b_b, xtol=1e-14, rtol=1e-14, maxiter=100)
        _, _, h_L = eval_rd(lw)
    cur = float(np.sum(absG_w_L * h_L))
    if cur > 0.0 and abs(cur - I_small) > 1e-15 * I_large:
        sc = I_small / cur
        if np.max(h_L) * sc <= 1.0:
            h_L = h_L * sc
    return h_L


def pairwise_continuous_survival_1d(v, G, wt, power=0.5):
    """Continuous multi-crossing 1D survival probability P_ij(v) in [1/2, 1]."""
    pos = G > 0.0
    neg = G < 0.0
    B = float(np.sum(wt[pos] * G[pos]))
    A = float(np.sum(wt[neg] * (-G[neg])))
    P = np.ones_like(G)
    if A <= 1e-15 or B <= 1e-15:
        return P, A, B, False
    if B >= A:
        small_mask, large_mask, I_small, I_large = neg, pos, A, B
    else:
        small_mask, large_mask, I_small, I_large = pos, neg, B, A
    P[small_mask] = 0.5
    if I_small >= I_large * (1.0 - 1e-14):
        P[large_mask] = 0.5
        return P, A, B, True
    vc = find_1d_crossings(v, G)
    if len(vc) == 0:
        P[large_mask] = 1.0 - I_small / (2.0 * I_large)
        return P, A, B, True
    d_L = np.min(np.abs(v[large_mask, None] - vc[None, :]), axis=1)
    h_L = _solve_power_width(d_L * d_L, wt[large_mask] * np.abs(G[large_mask]), I_small, I_large, power=power)
    P[large_mask] = 1.0 - 0.5 * h_L
    P[~(pos | neg)] = 0.5
    return P, A, B, True


def pairwise_continuous_survival_3d(dirs, G, wt, power=0.5):
    """SO(3)-covariant continuous 3D survival probability P_ij(n) on S^2."""
    pos = G > 0.0
    neg = G < 0.0
    B = float(np.sum(wt[pos] * G[pos]))
    A = float(np.sum(wt[neg] * (-G[neg])))
    P = np.ones_like(G)
    if A <= 1e-15 or B <= 1e-15:
        return P, A, B, False
    if B >= A:
        small_mask, large_mask, I_small, I_large = neg, pos, A, B
    else:
        small_mask, large_mask, I_small, I_large = pos, neg, B, A
    P[small_mask] = 0.5
    if I_small >= I_large * (1.0 - 1e-14):
        P[large_mask] = 0.5
        return P, A, B, True
    dirs_L = dirs[large_mask]
    dirs_S = dirs[small_mask]
    max_dot = np.max(dirs_L @ dirs_S.T, axis=1)
    D_L = np.maximum(1.0 - max_dot, 0.0)
    h_L = _solve_power_width(D_L * D_L, wt[large_mask] * np.abs(G[large_mask]), I_small, I_large, power=power)
    P[large_mask] = 1.0 - 0.5 * h_L
    P[~(pos | neg)] = 0.5
    return P, A, B, True


def compute_rate(v, G, wt, A, B, rate_model="lobe", c_tau=1.0):
    """
    Pairwise relaxation rate evaluated in the local comoving fluid frame:
      - 'nm_2pi':   sqrt(AB) / (2*pi)                 [Liu+2025 Eq. (6) published rate]
      - 'nm_1':     sqrt(AB)                          [Liu+2025 rate without 1/(2*pi)]
      - 'lobe':     (1 - v_+ . v_-) * sqrt(AB)        [comoving two-beam lobe-angle rate]
      - 'lobe_2pi': (1 - v_+ . v_-) * sqrt(AB)/(2*pi) [lobe-angle rate with 1/(2*pi)]
      - 'inv_sqrt': sqrt((1 - v_+ . v_-) * AB)        [pure-neutrino Lorentz scalar]
    """
    if A <= 1e-15 or B <= 1e-15:
        return 0.0
    if rate_model == "nm_2pi":
        return c_tau * np.sqrt(A * B) / (2.0 * np.pi)
    if rate_model == "nm_1":
        return c_tau * np.sqrt(A * B)
    pos = G > 0.0
    neg = G < 0.0
    if v.ndim == 1:
        vp = float(np.sum(wt[pos] * v[pos] * G[pos])) / B
        vm = float(np.sum(wt[neg] * v[neg] * (-G[neg]))) / A
        om = max(1.0 - vp * vm, 0.0)
    else:
        vp = np.sum((wt[pos] * G[pos])[:, None] * v[pos], axis=0) / B
        vm = np.sum((wt[neg] * (-G[neg]))[:, None] * v[neg], axis=0) / A
        om = max(1.0 - float(np.dot(vp, vm)), 0.0)
    if rate_model == "lobe":
        return c_tau * om * np.sqrt(A * B)
    if rate_model == "lobe_2pi":
        return c_tau * om * np.sqrt(A * B) / (2.0 * np.pi)
    if rate_model == "inv_sqrt":
        return c_tau * np.sqrt(om * A * B)
    raise ValueError(rate_model)


def ds3f_step_matrix(
    v, G_flav, wt, h, kernel="power0.5", rate_model="lobe",
    c_tau=1.0, crossing_tol=1e-10, step_mode="spec_rat",
):
    """
    Single-step symmetric doubly-stochastic PSD graph-Laplacian matrix M(v; h) = I_3 - Delta(v; h).
      - step_mode='spec_rat' (default): exact K_3 spectral-norm rational factor
            beta_ij(h) = r_ij * h / (1 + Lambda_max(r) * h),
        giving spec(M) in [1/(1 + Lambda_max*h), 1], exact 1-pair limit beta -> 1,
        and exact 4-species symmetric limit beta -> 2/3.
      - step_mode='uniform_2_3': previous uniform cap
            beta_ij(h) = (2/3) * (1 - exp(-(3/2) * r_ij * h)),
        kept solely for quantitative comparison of the 1-pair 2/3 conversion deficit.
    """
    N_ang = G_flav.shape[1]
    M = np.zeros((N_ang, 3, 3), dtype=np.float64)
    M[:, 0, 0] = 1.0
    M[:, 1, 1] = 1.0
    M[:, 2, 2] = 1.0
    G_scale = float(np.sum(np.abs(G_flav) * wt[None, :])) + 1e-30
    pairs = [(0, 1), (0, 2), (1, 2)]
    rates = {}
    Ps = {}
    max_depth = 0.0
    for (i, j) in pairs:
        Gij = G_flav[i] - G_flav[j]
        if kernel == "box":
            Pij, A, B, hc = pairwise_box_survival(Gij, wt)
        elif kernel == "power0.5":
            Pij, A, B, hc = pairwise_continuous_survival_1d(v, Gij, wt, power=0.5)
        elif kernel == "power0.5_3d":
            Pij, A, B, hc = pairwise_continuous_survival_3d(v, Gij, wt, power=0.5)
        else:
            raise ValueError(kernel)
        Ps[(i, j)] = Pij
        depth = min(A, B) / max(A, B, 0.1 * G_scale)
        if depth > max_depth:
            max_depth = depth
        if not hc or depth <= crossing_tol:
            rates[(i, j)] = 0.0
        else:
            rates[(i, j)] = compute_rate(v, Gij, wt, A, B, rate_model=rate_model, c_tau=c_tau)

    betas = {}
    if step_mode == "spec_rat":
        lam = lambda_max_k3(rates[(0, 1)], rates[(0, 2)], rates[(1, 2)])
        if lam <= 1e-30:
            for p in pairs:
                betas[p] = 0.0
        elif not np.isfinite(h):
            for p in pairs:
                betas[p] = rates[p] / lam
        else:
            alpha = h / (1.0 + lam * h)
            for p in pairs:
                betas[p] = rates[p] * alpha
    elif step_mode == "uniform_2_3":
        for p in pairs:
            if rates[p] <= 0.0:
                betas[p] = 0.0
            elif not np.isfinite(h):
                betas[p] = 2.0 / 3.0
            else:
                betas[p] = (2.0 / 3.0) * (1.0 - np.exp(-1.5 * rates[p] * h))
    else:
        raise ValueError(step_mode)

    for (i, j) in pairs:
        if betas[(i, j)] <= 0.0:
            continue
        c_ij = betas[(i, j)] * (1.0 - Ps[(i, j)])
        M[:, i, j] += c_ij
        M[:, j, i] += c_ij
        M[:, i, i] -= c_ij
        M[:, j, j] -= c_ij
    return M, rates, betas, Ps, max_depth


def ds3f_propagator(
    v, G_init, wt, dt_total, kernel="power0.5", rate_model="lobe",
    c_tau=1.0, max_substeps=200, eta_step=0.25, crossing_tol=1e-6,
    check_lyapunov=False, step_mode="spec_rat",
):
    """Exact energy-decoupled 3x3 Birkhoff propagator T(v; dt_total) via adaptive DS-3fBGK substepping."""
    N_ang = G_init.shape[1]
    G = G_init.astype(np.float64).copy()
    T_mat = np.broadcast_to(np.eye(3, dtype=np.float64), (N_ang, 3, 3)).copy()
    t = 0.0
    n_sub = 0
    max_lyap_excess = -np.inf
    pairs = [(0, 1), (0, 2), (1, 2)]

    for _ in range(max_substeps):
        if np.isfinite(dt_total) and t >= dt_total - 1e-14 * max(1.0, dt_total):
            break
        G_scale = float(np.sum(np.abs(G) * wt[None, :])) + 1e-30
        pair_data = []
        rs = {(0, 1): 0.0, (0, 2): 0.0, (1, 2): 0.0}
        max_depth = 0.0
        for (i, j) in pairs:
            Gij = G[i] - G[j]
            if kernel == "box":
                Pij, A, B, hc = pairwise_box_survival(Gij, wt)
            elif kernel == "power0.5":
                Pij, A, B, hc = pairwise_continuous_survival_1d(v, Gij, wt, power=0.5)
            elif kernel == "power0.5_3d":
                Pij, A, B, hc = pairwise_continuous_survival_3d(v, Gij, wt, power=0.5)
            else:
                raise ValueError(kernel)
            depth = min(A, B) / max(A, B, 0.1 * G_scale)
            if depth > max_depth:
                max_depth = depth
            if hc and depth > crossing_tol:
                r_ij = compute_rate(v, Gij, wt, A, B, rate_model=rate_model, c_tau=c_tau)
                rs[(i, j)] = r_ij
                pair_data.append((i, j, Pij, r_ij))
        lam = lambda_max_k3(rs[(0, 1)], rs[(0, 2)], rs[(1, 2)])
        r_max = max(rs.values())
        if max_depth <= crossing_tol or r_max <= 1e-15 or not pair_data:
            break

        h_adapt = eta_step / (lam if step_mode == "spec_rat" else r_max)
        h = min(h_adapt, dt_total - t) if np.isfinite(dt_total) else h_adapt
        M = np.zeros((N_ang, 3, 3), dtype=np.float64)
        M[:, 0, 0] = 1.0
        M[:, 1, 1] = 1.0
        M[:, 2, 2] = 1.0
        lyap_rhs = 0.0
        for (i, j, Pij, r_ij) in pair_data:
            if step_mode == "spec_rat":
                beta_ij = (r_ij * h) / (1.0 + lam * h)
            else:
                beta_ij = (2.0 / 3.0) * (1.0 - np.exp(-1.5 * r_ij * h))
            c_ij = beta_ij * (1.0 - Pij)
            M[:, i, j] += c_ij
            M[:, j, i] += c_ij
            M[:, i, i] -= c_ij
            M[:, j, j] -= c_ij
            if check_lyapunov:
                Gij = G[i] - G[j]
                lyap_rhs -= 0.5 * beta_ij * float(np.sum(wt * (1.0 - Pij) * (Gij ** 2)))

        G_new = np.einsum("aij,ja->ia", M, G)
        if check_lyapunov:
            phi_old = 0.5 * float(np.sum(wt[None, :] * (G ** 2)))
            phi_new = 0.5 * float(np.sum(wt[None, :] * (G_new ** 2)))
            excess = (phi_new - phi_old) - lyap_rhs
            if excess > max_lyap_excess:
                max_lyap_excess = excess
        G = G_new
        T_mat = np.einsum("aij,ajk->aik", M, T_mat)
        t += h
        n_sub += 1

    return {"T": T_mat, "G_final": G, "t_end": t, "n_substeps": n_sub, "max_lyap_excess": max_lyap_excess}


def liu25_sec5_two_stage(
    v, G_init, wt, dt_total, kernel="power0.5", rate_model="lobe",
    tau_choice="1_over_rmax", crossing_tol=1e-5, eta_step=0.25, max_substeps=200,
):
    """
    Liu et al. (2025, arXiv:2503.18145) Sec. V / Eq. (2) two-stage subgrid scheme:
      Stage 1: Solve local 3-flavor BGK ODE Eq. (3) to steady state to obtain f^{a,3f} = T_as f.
      Stage 2: Relax f toward f^{a,3f} with a single scalar tau via semi-implicit Eq. (2):
               T_eff = (1 - w_as) I_3 + w_as T_as,  w_as = (dt/tau) / (1 + dt/tau).
    """
    N_ang = G_init.shape[1]
    eye3 = np.broadcast_to(np.eye(3, dtype=np.float64), (N_ang, 3, 3)).copy()
    _, rs0, _, _, md0 = ds3f_step_matrix(
        v, G_init, wt, h=1e-12, kernel=kernel, rate_model=rate_model, crossing_tol=crossing_tol
    )
    r_init_max = max(rs0.values())
    if md0 <= crossing_tol or r_init_max <= 1e-15:
        return {"T": eye3, "n_substeps": 0, "tau_eff": np.inf}
    out_as = ds3f_propagator(
        v, G_init, wt, np.inf, kernel=kernel, rate_model=rate_model,
        max_substeps=max_substeps, eta_step=eta_step, crossing_tol=crossing_tol,
    )
    if tau_choice == "1_over_rmax":
        tau_eff = 1.0 / r_init_max
    elif tau_choice == "t_conv":
        tau_eff = max(out_as["t_end"], 1e-30)
    else:
        raise ValueError(tau_choice)
    x = dt_total / tau_eff
    w_as = x / (1.0 + x) if np.isfinite(x) else 1.0
    return {"T": (1.0 - w_as) * eye3 + w_as * out_as["T"],
            "n_substeps": out_as["n_substeps"], "tau_eff": tau_eff}


def alt_propagator_1d(v, G_init, wt, dt_total, kernel="box", rate_model="nm_2pi",
                      propagator="expl_euler", eta_step=0.35, crossing_tol=1e-6):
    """Alternative propagators for Suite D2 and Coll-3f propagator-control comparisons."""
    N_ang = G_init.shape[1]
    eye3 = np.broadcast_to(np.eye(3, dtype=np.float64), (N_ang, 3, 3)).copy()
    G = G_init.astype(np.float64).copy()

    def get_P(Gij):
        return (pairwise_box_survival(Gij, wt) if kernel == "box"
                else pairwise_continuous_survival_1d(v, Gij, wt, power=0.5))

    if propagator == "expl_euler":
        # Adaptive explicit Euler substepping of Eq. (3) / Eq. (11)
        T_mat = eye3.copy()
        t = 0.0
        for _ in range(50):
            if t >= dt_total - 1e-14 * max(1.0, dt_total):
                break
            G_scale = float(np.sum(np.abs(G) * wt[None, :])) + 1e-30
            pair_data, r_max, max_depth = [], 0.0, 0.0
            for (i, j) in [(0, 1), (0, 2), (1, 2)]:
                Gij = G[i] - G[j]
                Pij, A, B, hc = get_P(Gij)
                depth = min(A, B) / max(A, B, 0.1 * G_scale)
                max_depth = max(max_depth, depth)
                if hc and depth > crossing_tol:
                    r_ij = compute_rate(v, Gij, wt, A, B, rate_model=rate_model)
                    r_max = max(r_max, r_ij)
                    pair_data.append((i, j, Pij, r_ij))
            if max_depth <= crossing_tol or r_max <= 1e-15 or not pair_data:
                break
            h = min(eta_step / r_max, dt_total - t)
            M = eye3.copy()
            for (i, j, Pij, r_ij) in pair_data:
                c_ij = (r_ij * h) * (1.0 - Pij)
                M[:, i, j] += c_ij; M[:, j, i] += c_ij
                M[:, i, i] -= c_ij; M[:, j, j] -= c_ij
            G = np.einsum("aij,ja->ia", M, G)
            T_mat = np.einsum("aij,ajk->aik", M, T_mat)
            t += h
        return {"T": T_mat}

    if propagator == "naive_impl":
        # Single-step pointwise implicit Euler (I + dt * L)^{-1} (2506.07017 Sec. III.A.3)
        L_mat = np.zeros((N_ang, 3, 3), dtype=np.float64)
        for (i, j) in [(0, 1), (0, 2), (1, 2)]:
            Gij = G[i] - G[j]
            Pij, A, B, hc = get_P(Gij)
            if not hc:
                continue
            r_ij = compute_rate(v, Gij, wt, A, B, rate_model=rate_model)
            c_ij = (dt_total * r_ij) * (1.0 - Pij)
            L_mat[:, i, i] += c_ij; L_mat[:, j, j] += c_ij
            L_mat[:, i, j] -= c_ij; L_mat[:, j, i] -= c_ij
        M = np.empty_like(L_mat)
        for a in range(N_ang):
            M[a] = np.linalg.inv(np.eye(3) + L_mat[a])
        return {"T": M}

    if propagator == "liu25_sec5":
        # Liu+2025 Sec. V / Eq. (2) two-stage semi-implicit relaxation toward asymptotic T_as
        return liu25_sec5_two_stage(
            v, G, wt, dt_total, kernel=kernel, rate_model=rate_model,
            tau_choice="1_over_rmax", crossing_tol=1e-5, eta_step=0.35, max_substeps=100,
        )

    raise ValueError(propagator)


def run_liu2025_box_3fbgk(f_nu_init, f_nb_init, v, wt, T=30000.0, dt=10.0):
    """Exact published baseline: Liu et al. (2025, arXiv:2503.18145 Sec. IV) explicit Euler 3f-BoxBGK."""
    f_nu = f_nu_init.astype(np.float64).copy()
    f_nb = f_nb_init.astype(np.float64).copy()
    n_steps = int(round(T / dt))
    pairs = [(0, 1), (0, 2), (1, 2)]
    for _ in range(n_steps):
        G = f_nu - f_nb
        df_nu = np.zeros_like(f_nu)
        df_nb = np.zeros_like(f_nb)
        for (i, j) in pairs:
            Pij, A, B, hc = pairwise_box_survival(G[i] - G[j], wt)
            if not hc:
                continue
            inv_tau = np.sqrt(A * B) / (2.0 * np.pi)
            omp = 1.0 - Pij
            fn_fl = inv_tau * omp * (f_nu[i] - f_nu[j])
            fb_fl = inv_tau * omp * (f_nb[i] - f_nb[j])
            df_nu[i] -= fn_fl; df_nu[j] += fn_fl
            df_nb[i] -= fb_fl; df_nb[j] += fb_fl
        f_nu += dt * df_nu
        f_nb += dt * df_nb
    return f_nu, f_nb, n_steps


def run_4sp_box_asymptotic(f_nu_init, f_nb_init, wt):
    """Exact published 4-species Box asymptotic state (2506.07017 / 2409.04405 Box3D)."""
    fe, fbe = f_nu_init[0], f_nb_init[0]
    fx = 0.5 * (f_nu_init[1] + f_nu_init[2])
    fbx = 0.5 * (f_nb_init[1] + f_nb_init[2])
    dG = (fe - fbe) - (fx - fbx)
    B = float(np.sum(wt[dG > 0.0] * dG[dG > 0.0]))
    A = float(np.sum(wt[dG < 0.0] * (-dG[dG < 0.0])))
    eta = np.ones_like(dG)
    if A > 1e-15 and B > 1e-15:
        if B >= A:
            eta[dG < 0.0] = 1.0 / 3.0
            eta[dG >= 0.0] = 1.0 - 2.0 * A / (3.0 * B)
        else:
            eta[dG > 0.0] = 1.0 / 3.0
            eta[dG <= 0.0] = 1.0 - 2.0 * B / (3.0 * A)
    fe_a = eta * fe + (1.0 - eta) * fx
    fbe_a = eta * fbe + (1.0 - eta) * fbx
    fx_a = 0.5 * (1.0 - eta) * fe + 0.5 * (1.0 + eta) * fx
    fbx_a = 0.5 * (1.0 - eta) * fbe + 0.5 * (1.0 + eta) * fbx
    return np.array([fe_a, fx_a, fx_a]), np.array([fbe_a, fbx_a, fbx_a])


# =============================================================================
# 3. BENCHMARK DEFINITIONS & METRICS
# =============================================================================

MODELS_2503 = {
    "Ef-2f":     {"xi": (0.6, 0.53, 0.50, 0.50, 0.50, 0.50), "alpha": (1.0, 0.92, 0.9, 0.90, 0.9, 0.9), "T": 4000.0},
    "Cross1-3f": {"xi": (0.6, 0.56, 0.52, 0.50, 0.30, 0.30), "alpha": (1.0, 0.92, 0.9, 0.82, 0.9, 0.9), "T": 5600.0},
    "Cross2-3f": {"xi": (0.6, 0.52, 0.45, 0.50, 0.30, 0.30), "alpha": (1.0, 0.92, 0.8, 0.90, 0.9, 0.9), "T": 4000.0},
    "Cross3-3f": {"xi": (0.6, 0.53, 0.48, 0.50, 0.30, 0.30), "alpha": (1.0, 0.92, 0.9, 0.90, 0.9, 0.9), "T": 4800.0},
}


def build_2503_init(cfg, v, w):
    xi, al = cfg["xi"], cfg["alpha"]
    f_nu = np.array([gaussian_dist(v, w, xi[0], al[0]),
                     gaussian_dist(v, w, xi[2], al[2]),
                     gaussian_dist(v, w, xi[4], al[4])])
    f_nb = np.array([gaussian_dist(v, w, xi[1], al[1]),
                     gaussian_dist(v, w, xi[3], al[3]),
                     gaussian_dist(v, w, xi[5], al[5])])
    return f_nu, f_nb


def eval_errors_1d(f_nu_p, f_nb_p, f_nu_t, f_nb_t, v, wt):
    N_tot = float(np.sum((f_nu_t + f_nb_t) * wt[None, :]))
    l1_f = float(np.sum((np.abs(f_nu_p - f_nu_t) + np.abs(f_nb_p - f_nb_t)) * wt[None, :])) / N_tot
    Gp = f_nu_p - f_nb_p
    Gt = f_nu_t - f_nb_t
    l1_G = float(np.sum(np.abs(Gp - Gt) * wt[None, :])) / (float(np.sum(np.abs(Gt) * wt[None, :])) + 1e-15)
    Np = np.concatenate([np.sum(f_nu_p * wt[None, :], axis=1), np.sum(f_nb_p * wt[None, :], axis=1)])
    Nt = np.concatenate([np.sum(f_nu_t * wt[None, :], axis=1), np.sum(f_nb_t * wt[None, :], axis=1)])
    delta_N = float(np.max(np.abs(Np - Nt)) / N_tot)
    Fp = np.concatenate([np.sum(f_nu_p * (wt * v)[None, :], axis=1), np.sum(f_nb_p * (wt * v)[None, :], axis=1)])
    Ft = np.concatenate([np.sum(f_nu_t * (wt * v)[None, :], axis=1), np.sum(f_nb_t * (wt * v)[None, :], axis=1)])
    delta_F = float(np.max(np.abs(Fp - Ft)) / N_tot)
    fam_p = np.sum(Gp * (wt * v)[None, :], axis=1)
    fam_t = np.sum(Gt * (wt * v)[None, :], axis=1)
    fam_rel = float(np.sum(np.abs(fam_p - fam_t)) / (np.sum(np.abs(fam_t)) + 1e-15))
    return {"l1_f": l1_f, "l1_G": l1_G, "delta_N": delta_N, "delta_F": delta_F, "fam_rel": fam_rel}


def solve_minerbo_Z(f_mag):
    if f_mag < 1e-10:
        return 0.0
    hi = max(10.0, 2.0 / max(1.0 - f_mag, 1e-8))
    return brentq(lambda Z: 1.0 / np.tanh(Z) - 1.0 / Z - f_mag, 1e-8, hi, xtol=1e-14, rtol=1e-14)


def build_sphere_grid(n_mu=16, n_phi=16):
    mu, w_mu = leggauss(n_mu)
    phi = (np.arange(n_phi) + 0.5) * (2.0 * np.pi / n_phi)
    MU, PHI = np.meshgrid(mu, phi, indexing="ij")
    SIN = np.sqrt(np.maximum(1.0 - MU ** 2, 0.0))
    dirs = np.stack([SIN * np.cos(PHI), SIN * np.sin(PHI), MU], axis=-1).reshape(-1, 3)
    wt = (0.5 * w_mu[:, None] * np.ones((1, n_phi)) / n_phi).reshape(-1)
    return dirs, wt


def minerbo_dist_3d(dirs, wt, N, F_over_N):
    fvec = np.asarray(F_over_N, dtype=np.float64)
    fmag = float(np.linalg.norm(fvec))
    if fmag < 1e-12:
        return np.full(len(dirs), N, dtype=np.float64)
    Z = solve_minerbo_Z(fmag)
    raw = np.exp(Z * ((dirs @ (fvec / fmag)) - 1.0))
    return N * raw / float(np.sum(wt * raw))


def rotate_to_eln_flux_z(N_nu, N_nb, f_nu, f_nb):
    F_nu = N_nu[:, None] * f_nu
    F_nb = N_nb[:, None] * f_nb
    F_eln_xln = (F_nu[0] - F_nb[0]) - 0.5 * ((F_nu[1] - F_nb[1]) + (F_nu[2] - F_nb[2]))
    zhat = F_eln_xln / np.linalg.norm(F_eln_xln)
    ref = np.array([1.0, 0.0, 0.0]) if abs(zhat[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    xhat = np.cross(ref, zhat)
    xhat /= np.linalg.norm(xhat)
    yhat = np.cross(zhat, xhat)
    return np.stack([xhat, yhat, zhat], axis=0)


def richers_metrics(f_nu_p, f_nb_p, f_nu_t, f_nb_t, dirs, wt):
    """Exact Richers et al. (2024, 2409.04405 Eqs. 23-25) metrics: delta_N, 10*delta_Fvec, delta_f."""
    def mom(fn, fb):
        Ns = np.concatenate([np.sum(fn * wt[None, :], axis=1), np.sum(fb * wt[None, :], axis=1)])
        Fs = np.concatenate([np.einsum("id,dk->ik", fn * wt[None, :], dirs),
                             np.einsum("id,dk->ik", fb * wt[None, :], dirs)], axis=0)
        return Ns, Fs
    Np, Fp = mom(f_nu_p, f_nb_p)
    Nt, Ft = mom(f_nu_t, f_nb_t)
    delta_N = float(np.max(np.abs(Np - Nt)) / np.sum(Nt))
    Fpm = np.linalg.norm(Fp, axis=1)
    Ftm = np.linalg.norm(Ft, axis=1)
    cos_a = np.clip(np.sum(Fp * Ft, axis=1) / np.maximum(Fpm * Ftm, 1e-15), -1.0, 1.0)
    delta_Fvec = float(np.max(0.5 * (1.0 - cos_a) * (Ftm / np.maximum(Nt, 1e-15))))
    delta_f = float(np.max(np.abs(Fpm / np.maximum(Np, 1e-15) - Ftm / np.maximum(Nt, 1e-15))))
    return delta_N, 10.0 * delta_Fvec, delta_f


# =============================================================================
# 4. SUITE D2: GLOBAL 1D OPEN-BOUNDARY ADVECTIVE + COLLISIONAL 3-FLAVOR QKE
# =============================================================================

def build_pmns_hvac(omega=2.5e-3):
    s12, c12 = np.sqrt(0.307), np.sqrt(1.0 - 0.307)
    s13, c13 = np.sqrt(0.022), np.sqrt(1.0 - 0.022)
    s23, c23 = np.sqrt(0.540), np.sqrt(1.0 - 0.540)
    U12 = np.array([[c12, s12, 0.0], [-s12, c12, 0.0], [0.0, 0.0, 1.0]])
    U13 = np.array([[c13, 0.0, s13], [0.0, 1.0, 0.0], [-s13, 0.0, c13]])
    U23 = np.array([[1.0, 0.0, 0.0], [0.0, c23, s23], [0.0, -s23, c23]])
    U = U23 @ U13 @ U12
    H = U @ np.diag([0.0, 0.03 * omega, omega]) @ U.T
    return np.array([H[0, 0], H[1, 1], H[2, 2], H[0, 1], 0.0, H[0, 2], 0.0, H[1, 2], 0.0])


def global_slab_profiles(z):
    Nz = len(z)
    f_eq = np.zeros((2, 3, Nz), dtype=np.float64)
    t_prof = 0.55 + 0.45 * np.exp(-z / 90.0)
    f_eq[0, 0] = 0.72 * t_prof
    f_eq[1, 0] = 0.80 * t_prof
    f_eq[0, 1] = 0.42 * t_prof
    f_eq[1, 1] = 0.54 * t_prof
    f_eq[0, 2] = 0.48 * t_prof
    f_eq[1, 2] = 0.48 * t_prof
    k_ea = np.zeros((2, 3, Nz), dtype=np.float64)
    k_ea[0, 0] = 0.28 * np.exp(-z / 26.0)
    k_ea[1, 0] = 0.22 * np.exp(-z / 20.0)
    k_ea[0, 1] = 0.16 * np.exp(-z / 13.0)
    k_ea[1, 1] = 0.20 * np.exp(-z / 16.0)
    k_ea[0, 2] = 0.14 * np.exp(-z / 11.0)
    k_ea[1, 2] = 0.14 * np.exp(-z / 11.0)
    k_sc = 0.18 * np.exp(-z / 22.0)
    mu_z = 1.0 / (1.0 + z / 180.0) ** 1.5
    return {"f_eq": f_eq, "k_ea": k_ea, "k_sc": k_sc, "mu_z": mu_z, "f_ib": f_eq[:, :, 0].copy()}


def van_leer_advect_rhs(Y, v, dz, Y_ib_pos):
    pos = v > 0.0
    neg = ~pos
    vp = v[pos]
    vn = v[neg]
    rhs = np.zeros_like(Y)

    Yp = Y[..., pos, :]
    pad_L = np.broadcast_to(Y_ib_pos[..., :, None], Yp.shape[:-1] + (1,))
    Yp_ext = np.concatenate([pad_L, Yp, Yp[..., -1:]], axis=-1)
    dL = Yp_ext[..., 1:-1] - Yp_ext[..., :-2]
    dR = Yp_ext[..., 2:] - Yp_ext[..., 1:-1]
    prod = dL * dR
    slope = np.where(prod > 0.0, 2.0 * prod / (dL + dR + 1e-30), 0.0)
    F_R = vp[:, None] * (Yp + 0.5 * slope)
    F_L = np.empty_like(F_R)
    F_L[..., 1:] = F_R[..., :-1]
    F_L[..., 0] = vp * Y_ib_pos
    rhs[..., pos, :] = -(F_R - F_L) / dz

    Yn = Y[..., neg, :]
    Yn_ext = np.concatenate([Yn[..., :1], Yn, np.zeros(Yn.shape[:-1] + (1,), dtype=Y.dtype)], axis=-1)
    dLn = Yn_ext[..., 1:-1] - Yn_ext[..., :-2]
    dRn = Yn_ext[..., 2:] - Yn_ext[..., 1:-1]
    prod_n = dLn * dRn
    slope_n = np.where(prod_n > 0.0, 2.0 * prod_n / (dLn + dRn + 1e-30), 0.0)
    F_Ln = vn[:, None] * (Yn - 0.5 * slope_n)
    F_Rn = np.empty_like(F_Ln)
    F_Rn[..., :-1] = F_Ln[..., 1:]
    F_Rn[..., -1] = 0.0
    rhs[..., neg, :] = -(F_Rn - F_Ln) / dz
    return rhs


def solve_global_qke_1d(L=240.0, Nz=240, Nv=20, T=660.0, cfl=0.45, omega_vac=2.5e-3):
    dz = L / Nz
    z = (np.arange(Nz) + 0.5) * dz
    v, w = leggauss(Nv)
    wt = 0.5 * w
    wt_v = wt * v
    prof = global_slab_profiles(z)
    f_eq, k_ea, k_sc, mu_z, f_ib = prof["f_eq"], prof["k_ea"], prof["k_sc"], prof["mu_z"], prof["f_ib"]
    k_damp = np.zeros((2, 6, Nz), dtype=np.float64)
    for s in range(2):
        g01 = 0.5 * (k_ea[s, 0] + k_ea[s, 1]) + k_sc
        g02 = 0.5 * (k_ea[s, 0] + k_ea[s, 2]) + k_sc
        g12 = 0.5 * (k_ea[s, 1] + k_ea[s, 2]) + k_sc
        k_damp[s, 0] = g01; k_damp[s, 1] = g01
        k_damp[s, 2] = g02; k_damp[s, 3] = g02
        k_damp[s, 4] = g12; k_damp[s, 5] = g12
    Hp_vac = build_pmns_hvac(omega=omega_vac)
    Y = np.zeros((2, 9, Nv, Nz), dtype=np.float64)
    atten = np.exp(-z / 120.0)
    for s in range(2):
        for fi in range(3):
            Y[s, fi] = f_eq[s, fi][None, :] * atten[None, :]
    n_pos = int(np.sum(v > 0.0))
    Y_ib_pos = np.zeros((2, 9, n_pos), dtype=np.float64)
    for s in range(2):
        for fi in range(3):
            Y_ib_pos[s, fi, :] = f_ib[s, fi]

    dt = min(cfl * dz, 0.45)
    n_steps = int(np.ceil(T / dt))
    dt = T / n_steps

    def rhs(state):
        dY = van_leer_advect_rhs(state, v, dz, Y_ib_pos)
        D = state[0] - state[1]
        D0 = np.einsum("v,cvz->cz", wt, D)
        D1 = np.einsum("v,cvz->cz", wt_v, D)
        H_nu = mu_z[None, None, :] * (D0[:, None, :] - v[None, :, None] * D1[:, None, :])
        c0 = np.empty_like(state[0])
        c1 = np.empty_like(state[1])
        minus_i_commutator_packed(H_nu + Hp_vac[:, None, None], state[0], out=c0)
        minus_i_commutator_packed(H_nu - Hp_vac[:, None, None], state[1], out=c1)
        dY[0] += c0
        dY[1] += c1
        diag_m = np.einsum("v,sfvz->sfz", wt, state[:, :3])
        dY[:, :3] += k_ea[:, :, None, :] * (f_eq[:, :, None, :] - state[:, :3])
        dY[:, :3] += k_sc[None, None, None, :] * (diag_m[:, :, None, :] - state[:, :3])
        off_m = np.einsum("v,scvz->scz", wt, state[:, 3:])
        dY[:, 3:] += (-k_damp[:, :, None, :] * state[:, 3:]
                      + k_sc[None, None, None, :] * off_m[:, :, None, :])
        return dY

    t_avg_start = 0.65 * T
    n_avg = 0
    f_sum = np.zeros((2, 3, Nv, Nz), dtype=np.float64)
    for step in range(1, n_steps + 1):
        k1 = rhs(Y)
        Y1 = Y + dt * k1
        k2 = rhs(Y1)
        Y = 0.5 * (Y + Y1 + dt * k2)
        if step * dt >= t_avg_start:
            f_sum += Y[:, :3]
            n_avg += 1
    return {"z": z, "v": v, "wt": wt, "f_avg": f_sum / max(n_avg, 1), "dt": dt, "n_steps": n_steps}


def solve_global_coarse_transport(
    L=240.0, Nz=15, Nv=20, T=660.0, cfl=0.45,
    mode="3f", kernel="power0.5", rate_model="lobe", propagator="ds3f",
):
    """16x coarser 1D slab transport with explicit separation of kernel, rate, and propagator."""
    dz = L / Nz
    z = (np.arange(Nz) + 0.5) * dz
    v, w = leggauss(Nv)
    wt = 0.5 * w
    sub_pts, sub_w = leggauss(8)
    sub_wt = 0.5 * sub_w
    z_sub = z[:, None] + 0.5 * dz * sub_pts[None, :]
    p_sub = global_slab_profiles(z_sub.reshape(-1))
    f_eq = np.einsum("q,sfzq->sfz", sub_wt, p_sub["f_eq"].reshape(2, 3, Nz, 8))
    k_ea = np.einsum("q,sfzq->sfz", sub_wt, p_sub["k_ea"].reshape(2, 3, Nz, 8))
    k_sc = np.einsum("q,zq->z", sub_wt, p_sub["k_sc"].reshape(Nz, 8))
    mu_z = np.einsum("q,zq->z", sub_wt, p_sub["mu_z"].reshape(Nz, 8))
    f_ib = global_slab_profiles(np.array([0.0]))["f_ib"]

    f = np.zeros((2, 3, Nv, Nz), dtype=np.float64)
    atten = np.exp(-z / 120.0)
    for s in range(2):
        for fi in range(3):
            f[s, fi] = f_eq[s, fi][None, :] * atten[None, :]
    f_ib_pos = np.broadcast_to(f_ib[:, :, None], (2, 3, int(np.sum(v > 0.0)))).copy()
    dt = cfl * dz
    n_steps = int(np.ceil(T / dt))
    dt = T / n_steps
    a_ea = dt * k_ea
    a_sc = dt * k_sc[None, None, :]
    inv_1_ea = 1.0 / (1.0 + a_ea)
    inv_1_tot = 1.0 / (1.0 + a_ea + a_sc)
    ea_feq = a_ea * f_eq

    max_dL = 0.0
    max_dt_r = 0.0
    for _ in range(n_steps):
        k1 = van_leer_advect_rhs(f, v, dz, f_ib_pos)
        f1 = np.clip(f + dt * k1, 0.0, 1.0)
        k2 = van_leer_advect_rhs(f1, v, dz, f_ib_pos)
        f = np.clip(0.5 * (f + f1 + dt * k2), 0.0, 1.0)
        fm = np.einsum("v,sfvz->sfz", wt, f)
        fm_new = (fm + ea_feq) * inv_1_ea
        f = (f + ea_feq[:, :, None, :] + (a_sc * fm_new)[:, :, None, :]) * inv_1_tot[:, :, None, :]
        if mode == "noosc":
            continue
        G_all = mu_z[None, None, :] * (f[0] - f[1])
        for k in range(Nz):
            Gk = G_all[:, :, k]
            if mode == "4sp_box":
                Gx = 0.5 * (Gk[1] + Gk[2])
                dG = Gk[0] - Gx
                B = float(np.sum(wt[dG > 0.0] * dG[dG > 0.0]))
                A = float(np.sum(wt[dG < 0.0] * (-dG[dG < 0.0])))
                if A > 1e-10 and B > 1e-10:
                    L_before = np.sum(Gk * wt[None, :], axis=1)
                    inv_tau = np.sqrt(A * B) / (2.0 * np.pi)
                    max_dt_r = max(max_dt_r, dt * inv_tau)
                    w_as = (dt * inv_tau) / (1.0 + dt * inv_tau)
                    eta = np.ones(Nv)
                    if B >= A:
                        eta[dG < 0.0] = 1.0 / 3.0
                        eta[dG >= 0.0] = 1.0 - 2.0 * A / (3.0 * B)
                    else:
                        eta[dG > 0.0] = 1.0 / 3.0
                        eta[dG <= 0.0] = 1.0 - 2.0 * B / (3.0 * A)
                    for s in range(2):
                        fe = f[s, 0, :, k]
                        fx = 0.5 * (f[s, 1, :, k] + f[s, 2, :, k])
                        fe_a = eta * fe + (1.0 - eta) * fx
                        fx_a = 0.5 * (1.0 - eta) * fe + 0.5 * (1.0 + eta) * fx
                        f[s, 0, :, k] = (1.0 - w_as) * fe + w_as * fe_a
                        f[s, 1, :, k] = (1.0 - w_as) * f[s, 1, :, k] + w_as * fx_a
                        f[s, 2, :, k] = (1.0 - w_as) * f[s, 2, :, k] + w_as * fx_a
                    L_after = np.sum(mu_z[k] * (f[0, :, :, k] - f[1, :, :, k]) * wt[None, :], axis=1)
                    max_dL = max(max_dL, float(np.max(np.abs(L_after - L_before))))
            else:
                has_any = any((Gk[i] - Gk[j]).min() < -1e-7 and (Gk[i] - Gk[j]).max() > 1e-7
                              for (i, j) in [(0, 1), (0, 2), (1, 2)])
                if not has_any:
                    continue
                L_before = np.sum(Gk * wt[None, :], axis=1)
                for (i, j) in [(0, 1), (0, 2), (1, 2)]:
                    Gij = Gk[i] - Gk[j]
                    _, A, B, hc = pairwise_box_survival(Gij, wt)
                    if hc:
                        max_dt_r = max(max_dt_r, dt * compute_rate(v, Gij, wt, A, B, rate_model=rate_model))
                if propagator == "ds3f":
                    out = ds3f_propagator(v, Gk, wt, dt_total=dt, kernel=kernel, rate_model=rate_model,
                                          c_tau=1.0, max_substeps=50, eta_step=0.35, crossing_tol=1e-6)
                else:
                    out = alt_propagator_1d(v, Gk, wt, dt_total=dt, kernel=kernel, rate_model=rate_model,
                                            propagator=propagator, eta_step=0.35, crossing_tol=1e-6)
                f[:, :, :, k] = np.einsum("vij,sjv->siv", out["T"], f[:, :, :, k])
                L_after = np.sum(mu_z[k] * (f[0, :, :, k] - f[1, :, :, k]) * wt[None, :], axis=1)
                max_dL = max(max_dL, float(np.max(np.abs(L_after - L_before))))
    return {"f": f, "dt": dt, "n_steps": n_steps, "max_dL": max_dL, "max_dt_r": max_dt_r}


# =============================================================================
# 5. SUITE D1: ILLUSTRATIVE 1D SPHERICAL FIXED-BACKGROUND ANALYTIC PROFILES
#    (Hand-written analytic thermodynamic profiles, 1.1 ms frozen background,
#     no hydrodynamics, no QKE/RHD reference solution -- closure sensitivity only)
# =============================================================================

C_LIGHT = 2.99792458e10
HBAR_C = 1.973269804e-11
MEV_TO_ERG = 1.602176634e-6
M_N = 939.56542
M_P = 938.27209
Q_BETA = M_N - M_P
M_E = 0.51099895
M_MU = 105.658375
M_B = 1.6726219e-24
G_A = 1.2754
SIGMA_0 = 1.761e-44
G_F_MEV = 1.1663787e-11
SQRT2_GF_CM3_S = np.sqrt(2.0) * G_F_MEV * (HBAR_C ** 2) * C_LIGHT
G_NEWTON = 6.67430e-8
M_SUN = 1.98847e33


def build_analytic_spherical_profile(profile="profile_A_cool_mantle", with_muons=True):
    """
    Hand-written analytic 1D spherical profiles (NOT fitted to any published progenitor snapshot).
      - profile_A_cool_mantle: compact cooler envelope giving L_tau > L_e, L_ebar
      - profile_B_hot_mantle:  hotter denser envelope giving L_e, L_ebar > L_tau
    """
    r_km = np.linspace(16.0, 140.0, 56)
    r = r_km * 1.0e5
    if profile == "profile_A_cool_mantle":
        M_pns, Mdot, r_sh_km = 1.35 * M_SUN, 0.08 * M_SUN, 135.0
        rho = 6.5e13 * np.exp(-(r_km - 16.0) / 2.8) + 1.1e9 * (65.0 / r_km) ** 2.7
        T = 4.6 * np.exp(-((r_km - 16.0) / 8.8) ** 1.3) + 2.50 * (48.0 / r_km) ** 0.72
        Ye = 0.066 + 0.424 / (1.0 + np.exp(-(r_km - 42.0) / 3.8))
    elif profile == "profile_B_hot_mantle":
        M_pns, Mdot, r_sh_km = 1.75 * M_SUN, 0.35 * M_SUN, 115.0
        rho = 6.5e13 * np.exp(-(r_km - 16.0) / 2.6) + 5.0e9 * (58.0 / r_km) ** 2.7
        T = (4.4 * np.exp(-((r_km - 16.0) / 7.5) ** 1.3)
             + 2.15 * (48.0 / r_km) ** 0.72
             + 2.45 * np.exp(-((r_km - 47.0) / 11.5) ** 2))
        Ye = 0.080 + 0.405 / (1.0 + np.exp(-(r_km - 52.0) / 4.2))
    else:
        raise ValueError(profile)
    Ye = np.clip(Ye, 0.05, 0.50)
    n_B = rho / M_B
    n_p = Ye * n_B
    n_n = (1.0 - Ye) * n_B
    rhs_e = 3.0 * (np.pi ** 2) * (HBAR_C ** 3) * n_p
    p_c = (np.pi ** 2) * (T ** 2)
    disc = np.sqrt((0.5 * rhs_e) ** 2 + (p_c / 3.0) ** 3)
    mu_e = np.cbrt(0.5 * rhs_e + disc) + np.cbrt(0.5 * rhs_e - disc)
    U_sym = 132.0 * (1.0 - 2.0 * Ye) * (rho / 2.6e14) ** 0.60
    mu_hat = T * np.log(np.maximum(n_n / np.maximum(n_p, 1e-30), 1e-6)) + Q_BETA + U_sym
    mu_nue_eq = np.clip(mu_e - mu_hat, -4.0, 22.0)
    if with_muons:
        mu_pop = np.exp(-np.maximum(M_MU - mu_e, 0.0) / np.maximum(1.8 * T, 0.5))
        f_mu_cc = np.clip(0.8 * mu_pop + 0.25 * np.exp(-((r_km - 24.0) / 5.5) ** 2), 0.0, 0.40)
        mu_numu_eq = -0.18 * T * np.tanh(3.0 * f_mu_cc)
    else:
        f_mu_cc = np.zeros_like(r_km)
        mu_numu_eq = np.zeros_like(r_km)
    return {
        "profile": profile, "with_muons": with_muons, "r_km": r_km, "r": r, "rho": rho, "T": T,
        "Ye": Ye, "n_B": n_B, "n_n": n_n, "n_p": n_p, "mu_e": mu_e, "mu_nue_eq": mu_nue_eq,
        "mu_numu_eq": mu_numu_eq, "f_mu_cc": f_mu_cc, "M_pns": M_pns, "Mdot": Mdot, "r_sh_km": r_sh_km,
    }


def compute_analytic_opacities(prof, E):
    Nr, NE = len(prof["r"]), len(E)
    T = prof["T"][None, :]
    n_n, n_p, n_B = prof["n_n"][None, :], prof["n_p"][None, :], prof["n_B"][None, :]
    mu_e = prof["mu_e"][None, :]
    mu_nue, mu_numu = prof["mu_nue_eq"][None, :], prof["mu_numu_eq"][None, :]
    f_mu_cc = prof["f_mu_cc"][None, :]
    Ev = E[:, None]
    pref = SIGMA_0 * (1.0 + 3.0 * G_A ** 2) / 4.0

    Ee_nue = Ev + Q_BETA
    one_m_fe = 1.0 - 1.0 / (1.0 + np.exp(np.clip((Ee_nue - mu_e) / T, -50.0, 50.0)))
    kappa_nue = n_n * pref * ((Ee_nue / M_E) ** 2) * np.sqrt(np.maximum(1.0 - (M_E / Ee_nue) ** 2, 0.0)) * np.maximum(1.0 - 1.01 * Ev / M_N, 0.2) * one_m_fe

    Ee_nb = Ev - Q_BETA
    above = Ee_nb > M_E
    beta_p = np.where(above, np.sqrt(np.maximum(1.0 - (M_E / np.maximum(Ee_nb, M_E)) ** 2, 0.0)), 0.0)
    sigma_nbe = np.where(above, pref * ((np.maximum(Ee_nb, 0.0) / M_E) ** 2) * beta_p * np.maximum(1.0 - 7.1 * Ev / M_P, 0.15), 0.0)
    fp_blk = 1.0 / (1.0 + np.exp(np.clip((np.maximum(Ee_nb, M_E) + mu_e) / T, -50.0, 50.0)))
    kappa_nbe = n_p * sigma_nbe * (1.0 - fp_blk)

    feq_e = 1.0 / (1.0 + np.exp(np.clip((Ev - mu_nue) / T, -50.0, 50.0)))
    feq_eb = 1.0 / (1.0 + np.exp(np.clip((Ev + mu_nue) / T, -50.0, 50.0)))
    feq_m = 1.0 / (1.0 + np.exp(np.clip((Ev - mu_numu) / T, -50.0, 50.0)))
    feq_mb = 1.0 / (1.0 + np.exp(np.clip((Ev + mu_numu) / T, -50.0, 50.0)))
    feq_t = 1.0 / (1.0 + np.exp(np.clip(Ev / T, -50.0, 50.0)))

    ks_e = kappa_nue / np.maximum(1.0 - feq_e, 1e-4)
    ks_eb = kappa_nbe / np.maximum(1.0 - feq_eb, 1e-4)
    rho12 = prof["rho"][None, :] / 1.0e12
    ks_t = (1.5e-5 * (rho12 ** 2) * ((T / 8.0) ** 3.5) * np.exp(-Ev / (2.5 * T))
            + 3.0e-8 * ((T / 8.0) ** 5.0) * (Ev / 15.0) * np.exp(-Ev / (3.0 * T)))
    ks_m = ks_t + 0.16 * f_mu_cc * ks_e
    ks_mb = ks_t + 0.10 * f_mu_cc * ks_eb

    sigma_nc = (SIGMA_0 / 4.0) * (1.0 + 3.0 * G_A ** 2) / 4.0 * ((Ev / M_E) ** 2)
    kscat = np.zeros((2, 3, NE, Nr))
    kscat[0, :] = (n_B * sigma_nc * np.maximum(1.0 - 1.2 * Ev / M_N, 0.25))[None, :, :]
    kscat[1, :] = (n_B * sigma_nc * np.maximum(1.0 - 4.5 * Ev / M_N, 0.15))[None, :, :]

    kstar = np.zeros((2, 3, NE, Nr))
    kstar[0, 0], kstar[0, 1], kstar[0, 2] = ks_e, ks_m, ks_t
    kstar[1, 0], kstar[1, 1], kstar[1, 2] = ks_eb, ks_mb, ks_t
    feq = np.zeros((2, 3, NE, Nr))
    feq[0, 0], feq[0, 1], feq[0, 2] = feq_e, feq_m, feq_t
    feq[1, 0], feq[1, 1], feq[1, 2] = feq_eb, feq_mb, feq_t
    return kstar, kscat, feq


def solve_spherical_analytic_transport(
    prof, ffc_model="noosc", NE=14, Nv=20, t_end_ms=1.1, f_init=None, ffc_stride=4,
    override_kernel=None, override_rate=None,
):
    """Illustrative fixed-background 1D spherical multi-energy Boltzmann transport test (no hydro)."""
    r = prof["r"]
    Nr = len(r)
    dr = r[1] - r[0]
    r_edges = np.linspace(r[0] - 0.5 * dr, r[-1] + 0.5 * dr, Nr + 1)
    A_edge = r_edges ** 2
    V_cell = (r_edges[1:] ** 3 - r_edges[:-1] ** 3) / 3.0
    dA_over_V = (A_edge[1:] - A_edge[:-1]) / V_cell

    E_edges = np.geomspace(1.5, 90.0, NE + 1)
    E = np.sqrt(E_edges[:-1] * E_edges[1:])
    dE = E_edges[1:] - E_edges[:-1]
    ps_E = (E ** 2) * dE / (2.0 * (np.pi ** 2) * (HBAR_C ** 3))
    v, w = leggauss(Nv)
    wt = 0.5 * w
    alpha = np.zeros(Nv + 1)
    for m in range(Nv):
        alpha[m + 1] = alpha[m] - w[m] * v[m]
    alpha[0] = alpha[-1] = 0.0
    alpha_out, alpha_in = alpha[1:] / w, alpha[:-1] / w

    kstar, kscat, feq = compute_analytic_opacities(prof, E)
    if f_init is None:
        f = np.broadcast_to(feq[:, :, :, None, :], (2, 3, NE, Nv, Nr)).copy()
        f *= np.minimum(1.0, (30.0 / prof["r_km"]) ** 2)[None, None, None, None, :]
    else:
        f = f_init.copy()
    f_ib = feq[:, :, :, 0]

    dt = 0.45 * dr / C_LIGHT
    n_steps = int(np.ceil((t_end_ms * 1e-3) / dt))
    dt = (t_end_ms * 1e-3) / n_steps
    c_dt = C_LIGHT * dt
    a_ea, a_sc = c_dt * kstar, c_dt * kscat
    inv_1_ea = 1.0 / (1.0 + a_ea)
    inv_1_tot = 1.0 / (1.0 + a_ea + a_sc)
    ea_feq = a_ea * feq
    pos_v = v > 0.0
    neg_v = ~pos_v
    v_pos = v[pos_v][None, None, None, :, None]
    v_neg = v[neg_v][None, None, None, :, None]
    G_conv = SQRT2_GF_CM3_S * ps_E

    ffc_cells = 0
    max_rel_dL_ffc = 0.0
    for step in range(n_steps):
        df = np.zeros_like(f)
        f_p = f[:, :, :, pos_v, :]
        F_p_R = A_edge[1:][None, None, None, None, :] * v_pos * f_p
        F_p_L = np.empty_like(F_p_R)
        F_p_L[..., 1:] = F_p_R[..., :-1]
        F_p_L[..., 0] = A_edge[0] * v_pos[..., 0] * f_ib[:, :, :, None]
        df[:, :, :, pos_v, :] -= (F_p_R - F_p_L) / V_cell[None, None, None, None, :]

        f_n = f[:, :, :, neg_v, :]
        F_n_L = A_edge[:-1][None, None, None, None, :] * v_neg * f_n
        F_n_R = np.empty_like(F_n_L)
        F_n_R[..., :-1] = F_n_L[..., 1:]
        F_n_R[..., -1] = 0.0
        df[:, :, :, neg_v, :] -= (F_n_R - F_n_L) / V_cell[None, None, None, None, :]

        ang_in = np.zeros_like(f)
        ang_in[:, :, :, 1:, :] = alpha_in[None, None, None, 1:, None] * f[:, :, :, :-1, :]
        df -= dA_over_V[None, None, None, None, :] * (alpha_out[None, None, None, :, None] * f - ang_in)
        f = np.clip(f + c_dt * df, 0.0, 1.0)

        fm = np.einsum("v,sfevr->sfer", wt, f)
        fm_new = (fm + ea_feq) * inv_1_ea
        f = (f + ea_feq[:, :, :, None, :] + (a_sc * fm_new)[:, :, :, None, :]) * inv_1_tot[:, :, :, None, :]

        if ffc_model == "noosc":
            continue
        if (step % ffc_stride != 0) and (step != n_steps - 1):
            continue
        dt_ffc = dt * ffc_stride
        if ffc_model == "3sp_equip":
            mask = prof["rho"] < 1.0e11
            n_e = np.einsum("e,v,evr->r", ps_E, wt, f[0, 0])
            n_eb = np.einsum("e,v,evr->r", ps_E, wt, f[1, 0])
            fx = 0.25 * (f[0, 1] + f[0, 2] + f[1, 1] + f[1, 2])
            for k in np.where(mask)[0]:
                if n_e[k] >= n_eb[k]:
                    fe_n = np.clip(f[0, 0, :, :, k] + (2.0 / 3.0) * (fx[:, :, k] - f[1, 0, :, :, k]), 0.0, 1.0)
                    fx_n = np.clip((f[1, 0, :, :, k] + 2.0 * fx[:, :, k]) / 3.0, 0.0, 1.0)
                    feb_n = fx_n
                else:
                    fx_n = np.clip((f[0, 0, :, :, k] + 2.0 * fx[:, :, k]) / 3.0, 0.0, 1.0)
                    fe_n = fx_n
                    feb_n = np.clip(f[1, 0, :, :, k] + (2.0 / 3.0) * (fx[:, :, k] - f[0, 0, :, :, k]), 0.0, 1.0)
                f[0, 0, :, :, k], f[1, 0, :, :, k] = fe_n, feb_n
                f[0, 1, :, :, k] = f[0, 2, :, :, k] = f[1, 1, :, :, k] = f[1, 2, :, :, k] = fx_n
        else:
            G_flav = np.einsum("e,fevr->fvr", G_conv, f[0] - f[1])
            active = 0
            for k in range(Nr):
                Gk = G_flav[:, :, k]
                if ffc_model == "4sp_box":
                    dG = Gk[0] - 0.5 * (Gk[1] + Gk[2])
                    B = float(np.sum(wt[dG > 0.0] * dG[dG > 0.0]))
                    A = float(np.sum(wt[dG < 0.0] * (-dG[dG < 0.0])))
                    if A > 1e-12 * max(B, 1.0) and B > 1e-12 * max(A, 1.0):
                        active += 1
                        inv_tau = np.sqrt(A * B) / (2.0 * np.pi)
                        w_as = (dt_ffc * inv_tau) / (1.0 + dt_ffc * inv_tau)
                        eta = np.ones(Nv)
                        if B >= A:
                            eta[dG < 0.0] = 1.0 / 3.0
                            eta[dG >= 0.0] = 1.0 - 2.0 * A / (3.0 * B)
                        else:
                            eta[dG > 0.0] = 1.0 / 3.0
                            eta[dG <= 0.0] = 1.0 - 2.0 * B / (3.0 * A)
                        for s in range(2):
                            fek = f[s, 0, :, :, k].copy()
                            fxk = 0.5 * (f[s, 1, :, :, k] + f[s, 2, :, :, k])
                            fea = fek * eta[None, :] + fxk * (1.0 - eta[None, :])
                            fxa = 0.5 * fek * (1.0 - eta[None, :]) + 0.5 * fxk * (1.0 + eta[None, :])
                            f[s, 0, :, :, k] = (1.0 - w_as) * fek + w_as * fea
                            f[s, 1, :, :, k] = (1.0 - w_as) * f[s, 1, :, :, k] + w_as * fxa
                            f[s, 2, :, :, k] = (1.0 - w_as) * f[s, 2, :, :, k] + w_as * fxa
                else:
                    has_any = any((Gk[i] - Gk[j]).min() < -1e-6 and (Gk[i] - Gk[j]).max() > 1e-6
                                  for (i, j) in [(0, 1), (0, 2), (1, 2)])
                    if not has_any:
                        continue
                    active += 1
                    L_before = np.sum(Gk * wt[None, :], axis=1)
                    L_scale = float(np.sum(np.abs(Gk) * wt[None, :])) + 1e-30
                    kern = override_kernel if override_kernel is not None else ("box" if ffc_model == "3f_box" else "power0.5")
                    rmod = override_rate if override_rate is not None else ("nm_2pi" if ffc_model == "3f_box" else "lobe")
                    out = ds3f_propagator(v, Gk, wt, dt_total=dt_ffc, kernel=kern, rate_model=rmod,
                                          c_tau=1.0, max_substeps=24, eta_step=0.75, crossing_tol=1e-4)
                    f[:, :, :, :, k] = np.einsum("vij,sjev->siev", out["T"], f[:, :, :, :, k])
                    G_after = np.einsum("e,fev->fv", G_conv, f[0, :, :, :, k] - f[1, :, :, :, k])
                    rel_dL = float(np.max(np.abs(np.sum(G_after * wt[None, :], axis=1) - L_before))) / L_scale
                    if rel_dL > max_rel_dL_ffc:
                        max_rel_dL_ffc = rel_dL
            if step == n_steps - 1:
                ffc_cells = active

    fm = np.einsum("v,sfevr->sfer", wt, f)
    qdot = (C_LIGHT * MEV_TO_ERG / prof["rho"]) * (
        np.einsum("e,er->r", ps_E * E, kstar[0, 0] * (fm[0, 0] - feq[0, 0]))
        + np.einsum("e,er->r", ps_E * E, kstar[1, 0] * (fm[1, 0] - feq[1, 0]))
    )
    gain_mask = (r <= prof["r_sh_km"] * 1e5) & (r >= 40.0e5) & (qdot > 0.0)
    dV = 4.0 * np.pi * V_cell
    r_gain_km = float(prof["r_km"][np.where(gain_mask)[0][0]])
    Qdot_net = float(np.sum(dV[gain_mask] * prof["rho"][gain_mask] * qdot[gain_mask]))
    M_gain = float(np.sum(dV[gain_mask] * prof["rho"][gain_mask]))
    E_bind = float(np.sum(dV[gain_mask] * prof["rho"][gain_mask] * 0.35 * G_NEWTON * prof["M_pns"] / r[gain_mask]))
    tau_ratio = (M_gain / prof["Mdot"]) / (E_bind / max(Qdot_net, 1e30))

    kd = int(np.argmin(np.abs(prof["r_km"] - prof["r_sh_km"])))
    F_ang = np.einsum("v,sfevr->sfer", wt * v, f)
    L_num = 4.0 * np.pi * (r[kd] ** 2) * C_LIGHT * np.einsum("e,sfe->sf", ps_E, F_ang[:, :, :, kd])
    L_ene = 4.0 * np.pi * (r[kd] ** 2) * C_LIGHT * MEV_TO_ERG * np.einsum("e,sfe->sf", ps_E * E, F_ang[:, :, :, kd])
    E2_num = 4.0 * np.pi * (r[kd] ** 2) * C_LIGHT * np.einsum("e,sfe->sf", ps_E * (E ** 2), F_ang[:, :, :, kd])
    mean_E = (L_ene / MEV_TO_ERG) / np.maximum(L_num, 1e-30)
    eps_e = E2_num[0, 0] / max(L_ene[0, 0] / MEV_TO_ERG, 1e-30)
    eps_eb = E2_num[1, 0] / max(L_ene[1, 0] / MEV_TO_ERG, 1e-30)
    Ye_eq = float(1.0 / (1.0 + (L_ene[1, 0] / max(L_ene[0, 0], 1e-30))
                         * ((eps_eb - 2.0 * Q_BETA + 1.2 * Q_BETA ** 2 / eps_eb)
                            / (eps_e + 2.0 * Q_BETA + 1.2 * Q_BETA ** 2 / eps_e))))
    return {
        "f": f, "Qdot_B": Qdot_net / 1e51, "r_gain_km": r_gain_km, "tau_ratio": tau_ratio,
        "Ye_eq": Ye_eq, "L_B": L_ene / 1e51, "mean_E": mean_E, "ffc_cells": ffc_cells,
        "f_min": float(f.min()), "f_max": float(f.max()), "max_rel_dL_ffc": max_rel_dL_ffc,
    }


# =============================================================================
# 6. PARALLEL WORKER DISPATCHERS
# =============================================================================

def run_qke_worker(job):
    """Execute one independent resolved 3-flavor QKE simulation."""
    t0 = time.time()
    if job in MODELS_2503:
        v, w = leggauss(48)
        fn0, fb0 = build_2503_init(MODELS_2503[job], v, w)
        res = solve_qke_1d_periodic(fn0, fb0, v, w, L=480.0, Nz=384, T=MODELS_2503[job]["T"], dt=1.4, seed=42)
        nt = max(3, len(res["t"]) // 4)
        return (job, time.time() - t0, v, 0.5 * w, fn0, fb0,
                res["f_avg"][-nt:, 0].mean(axis=0), res["f_avg"][-nt:, 1].mean(axis=0))
    elif job == "MuonAsym-3f":
        v, w = leggauss(48)
        xi = (0.75, 0.55, 0.32, 0.28, 0.20, 0.20)
        al = (1.00, 0.90, 0.72, 0.80, 0.65, 0.65)
        fn0 = np.array([gaussian_dist(v, w, xi[0], al[0]), gaussian_dist(v, w, xi[2], al[2]), gaussian_dist(v, w, xi[4], al[4])])
        fb0 = np.array([gaussian_dist(v, w, xi[1], al[1]), gaussian_dist(v, w, xi[3], al[3]), gaussian_dist(v, w, xi[5], al[5])])
        res = solve_qke_1d_periodic(fn0, fb0, v, w, L=400.0, Nz=384, T=3000.0, dt=1.2, seed=42)
        nt = max(3, len(res["t"]) // 4)
        return (job, time.time() - t0, v, 0.5 * w, fn0, fb0,
                res["f_avg"][-nt:, 0].mean(axis=0), res["f_avg"][-nt:, 1].mean(axis=0))
    elif job == "MultiCross-3f":
        v, w = leggauss(48)
        fn0 = np.array([0.50 * (1.0 + 0.55 * v + 0.45 * np.cos(2.6 * np.pi * v)),
                        0.42 * (1.0 + 0.40 * v - 0.25 * np.sin(2.0 * np.pi * v)),
                        0.40 * (1.0 + 0.65 * v)])
        fb0 = np.array([0.46 * (1.0 + 0.60 * v),
                        0.44 * (1.0 + 0.55 * v),
                        0.40 * (1.0 + 0.65 * v)])
        res = solve_qke_1d_periodic(fn0, fb0, v, w, L=400.0, Nz=384, T=3000.0, dt=1.2, seed=42)
        nt = max(3, len(res["t"]) // 4)
        return (job, time.time() - t0, v, 0.5 * w, fn0, fb0,
                res["f_avg"][-nt:, 0].mean(axis=0), res["f_avg"][-nt:, 1].mean(axis=0))
    elif job == "Coll-3f":
        v, w = leggauss(48)
        xi = (0.70, 0.50, 0.38, 0.34, 0.26, 0.26)
        al = (1.00, 0.92, 0.76, 0.82, 0.70, 0.70)
        fn0 = np.array([gaussian_dist(v, w, xi[0], al[0]), gaussian_dist(v, w, xi[2], al[2]), gaussian_dist(v, w, xi[4], al[4])])
        fb0 = np.array([gaussian_dist(v, w, xi[1], al[1]), gaussian_dist(v, w, xi[3], al[3]), gaussian_dist(v, w, xi[5], al[5])])
        coll = {
            "gamma_nu": np.array([6.0e-4, 1.2e-4, 0.0]),
            "gamma_nubar": np.array([3.0e-4, 0.6e-4, 0.0]),
            "f_nu_eq": np.array([np.full_like(v, 1.05), np.full_like(v, 0.78), np.full_like(v, 0.70)]),
            "f_nubar_eq": np.array([np.full_like(v, 0.90), np.full_like(v, 0.80), np.full_like(v, 0.70)]),
        }
        res = solve_qke_1d_periodic(fn0, fb0, v, w, L=400.0, Nz=384, T=3000.0, dt=1.2, seed=42, coll_rates=coll)
        return (job, time.time() - t0, v, 0.5 * w, fn0, fb0, res, coll)
    elif job == "NSM1":
        dirs, wt = build_sphere_grid(16, 16)
        N_nu = np.array([1.42195, 0.491135, 0.491135])
        N_nb = np.array([1.91462, 0.491135, 0.491135])
        fv = np.array([[0.0975, 0.0422, -0.1343], [-0.0217, 0.0743, -0.5355], [-0.0217, 0.0743, -0.5355]])
        fb = np.array([[0.0724, 0.0313, -0.3447], [-0.0217, 0.0743, -0.5355], [-0.0217, 0.0743, -0.5355]])
        R = rotate_to_eln_flux_z(N_nu, N_nb, fv, fb)
        fn0 = np.array([minerbo_dist_3d(dirs, wt, N_nu[i], R @ fv[i]) for i in range(3)])
        fb0 = np.array([minerbo_dist_3d(dirs, wt, N_nb[i], R @ fb[i]) for i in range(3)])
        th, fh = solve_qke_1d_space_3d_angle(fn0, fb0, dirs, wt, L=80.0, Nz=192, T=200.0, dt=0.35)
        nt = max(2, len(th) // 3)
        return (job, time.time() - t0, dirs, wt, fn0, fb0, fh[-nt:, 0].mean(axis=0), fh[-nt:, 1].mean(axis=0))
    elif job == "NSM1-3f-Muon":
        dirs, wt = build_sphere_grid(16, 16)
        N_nu = np.array([1.42195, 0.56000, 0.44000])
        N_nb = np.array([1.91462, 0.44000, 0.44000])
        fv = np.array([[0.0975, 0.0422, -0.1343], [0.0800, -0.1200, -0.4500], [-0.0217, 0.0743, -0.5355]])
        fb = np.array([[0.0724, 0.0313, -0.3447], [-0.0600, 0.1400, -0.4200], [-0.0217, 0.0743, -0.5355]])
        R = rotate_to_eln_flux_z(N_nu, N_nb, fv, fb)
        fn0 = np.array([minerbo_dist_3d(dirs, wt, N_nu[i], R @ fv[i]) for i in range(3)])
        fb0 = np.array([minerbo_dist_3d(dirs, wt, N_nb[i], R @ fb[i]) for i in range(3)])
        th, fh = solve_qke_1d_space_3d_angle(fn0, fb0, dirs, wt, L=80.0, Nz=192, T=250.0, dt=0.35)
        nt = max(2, len(th) // 3)
        return (job, time.time() - t0, dirs, wt, fn0, fb0, fh[-nt:, 0].mean(axis=0), fh[-nt:, 1].mean(axis=0))
    elif job == "Global-1D-Open":
        qke = solve_global_qke_1d(L=240.0, Nz=240, Nv=20, T=660.0, cfl=0.45, omega_vac=2.5e-3)
        return (job, time.time() - t0, qke)
    raise ValueError(job)


def run_spherical_worker(args):
    profile, with_muons = args
    prof = build_analytic_spherical_profile(profile=profile, with_muons=with_muons)
    r_no = solve_spherical_analytic_transport(prof, "noosc", t_end_ms=2.0)
    out = {"noosc": r_no}
    for m in ["3sp_equip", "4sp_box", "3f_box", "ds3f"]:
        out[m] = solve_spherical_analytic_transport(prof, m, t_end_ms=1.1, f_init=r_no["f"])
    if profile == "profile_B_hot_mantle" and with_muons:
        out["box_lobe"] = solve_spherical_analytic_transport(
            prof, "ds3f", t_end_ms=1.1, f_init=r_no["f"], override_kernel="box", override_rate="lobe"
        )
        out["p05_nm2pi"] = solve_spherical_analytic_transport(
            prof, "ds3f", t_end_ms=1.1, f_init=r_no["f"], override_kernel="power0.5", override_rate="nm_2pi"
        )
    return (profile, with_muons, out)


# =============================================================================
# 7. MAIN VERIFICATION RUNNER
# =============================================================================

def main():
    t_wall0 = time.time()
    n_workers = min(os.cpu_count() or 1, 10)
    print("=" * 94)
    print("PC-006706 VERIFICATION SUITE: DS-3fBGK 3-FLAVOR SUBGRID CLOSURE & QKE BENCHMARKS")
    print("=" * 94)

    # -------------------------------------------------------------------------
    # PART 1: EXACT MATHEMATICAL THEOREMS (1-5), STIFF-STEP LIMITS, LIU+25 SEC. V & LORENTZ CHECK
    # -------------------------------------------------------------------------
    print("\n[PART 1] EXACT MATHEMATICAL THEOREMS (1-5), REALIZABILITY, STIFFNESS & LORENTZ CHECK")
    # 1a. Packed Hermitian commutator check
    rng = np.random.default_rng(0)
    A = rng.normal(size=(4, 5, 3, 3)) + 1j * rng.normal(size=(4, 5, 3, 3))
    H_t = 0.5 * (A + np.swapaxes(A.conj(), -1, -2))
    B = rng.normal(size=(4, 5, 3, 3)) + 1j * rng.normal(size=(4, 5, 3, 3))
    R_t = 0.5 * (B + np.swapaxes(B.conj(), -1, -2))
    comm_err = float(np.max(np.abs(-1j * (H_t @ R_t - R_t @ H_t)
                                   - unpack_hermitian(minus_i_commutator_packed(pack_hermitian(H_t), pack_hermitian(R_t))))))
    print(f"  0. Exact 3x3 Hermitian commutator error:              {comm_err:.3e} (< 1e-14)")
    assert comm_err < 1e-14

    # 1b. Multi-energy 6-species test state (NE=16, Nv=48, 0 <= f <= 1)
    v48, w48 = leggauss(48)
    wt48 = 0.5 * w48
    fn_c2, fb_c2 = build_2503_init(MODELS_2503["Cross2-3f"], v48, w48)
    NE = 16
    E_grid = np.linspace(4.0, 50.0, NE)
    wE = np.exp(-E_grid / 14.0)
    wE /= np.sum(wE)
    fE_nu = np.zeros((3, NE, 48))
    fE_nb = np.zeros((3, NE, 48))
    for e_idx in range(NE):
        s_e = 0.25 * (1.0 + 0.3 * np.sin(e_idx + 1.0))
        fE_nu[:, e_idx, :] = np.clip(s_e * fn_c2 / np.max(fn_c2) * 0.9, 0.0, 1.0)
        fE_nb[:, e_idx, :] = np.clip(s_e * fb_c2 / np.max(fn_c2) * 0.9, 0.0, 1.0)
    G_E = np.einsum("e,fev->fv", wE, fE_nu - fE_nb)

    # Theorems 1 & 2: Check across h/tau in {0.01, 1, 10, 100, 1e4}
    _, r_chk, _, _, _ = ds3f_step_matrix(v48, G_E, wt48, h=1e-8)
    tau_E = 1.0 / max(r_chk.values())
    max_tr_err = 0.0
    max_L_err = 0.0
    max_E_err = 0.0
    min_eig_all = 1.0
    max_eig_all = 0.0
    L_init_E = np.sum(G_E * wt48[None, :], axis=1)
    for mult in [0.01, 1.0, 10.0, 100.0, 1e4]:
        M, _, _, _, _ = ds3f_step_matrix(v48, G_E, wt48, h=mult * tau_E)
        assert np.max(np.abs(M - np.swapaxes(M, 1, 2))) < 1e-15
        assert np.max(np.abs(np.sum(M, axis=2) - 1.0)) < 1e-14
        assert np.min(M) >= -1e-15
        eigs = np.linalg.eigvalsh(M)
        min_eig_all = min(min_eig_all, float(eigs.min()))
        max_eig_all = max(max_eig_all, float(eigs.max()))
        fE_nu_n = np.einsum("vij,jev->iev", M, fE_nu)
        fE_nb_n = np.einsum("vij,jev->iev", M, fE_nb)
        assert fE_nu_n.min() >= -1e-15 and fE_nu_n.max() <= 1.0 + 1e-15
        max_tr_err = max(max_tr_err, float(np.max(np.abs(np.sum(fE_nu_n, axis=0) - np.sum(fE_nu, axis=0)))))
        G_n = np.einsum("e,fev->fv", wE, fE_nu_n - fE_nb_n)
        max_L_err = max(max_L_err, float(np.max(np.abs(np.sum(G_n * wt48[None, :], axis=1) - L_init_E))))
        E_old = float(np.einsum("e,v,fev->", wE * E_grid, wt48, fE_nu + fE_nb))
        E_new = float(np.einsum("e,v,fev->", wE * E_grid, wt48, fE_nu_n + fE_nb_n))
        max_E_err = max(max_E_err, abs(E_new - E_old))
    print(f"  1. Thm 1 (Conservation, h/tau in [1e-2, 1e4]):        dTr={max_tr_err:.2e}, dL={max_L_err:.2e}, dE={max_E_err:.2e}")
    print(f"  2. Thm 2 (Exact K_3 spectral cap spec(M) in (0, 1]):  [{min_eig_all:.6f}, {max_eig_all:.6f}]")
    assert max_tr_err < 1e-14 and max_L_err < 1e-14 and max_E_err < 1e-13
    assert min_eig_all >= -1e-14 and max_eig_all <= 1.0 + 1e-14

    # Theorem 2b: Single-Step Stiff-Limit (h/tau = 1e4) Diagnostic across 1-, 2-, and 3-pair regimes
    # Explicitly compares old uniform beta=2/3 cap vs exact K_3 spectral-norm step vs adaptive substepping!
    fn_1pa = np.array([
        gaussian_dist(v48, w48, 0.60, 1.00),
        gaussian_dist(v48, w48, 0.50, 0.85),
        np.full_like(v48, 0.50),
    ])
    fb_1pa = np.array([
        gaussian_dist(v48, w48, 0.53, 0.92),
        gaussian_dist(v48, w48, 0.50, 0.85),
        np.full_like(v48, 1.50),
    ])
    stiff_diag_cases = [
        ("Cross1-3f (1-pair, A=B)",   *build_2503_init(MODELS_2503["Cross1-3f"], v48, w48), "power0.5"),
        ("1Pair-Asym (1-pair, box)",  fn_1pa, fb_1pa, "box"),
        ("1Pair-Asym (1-pair, p0.5)", fn_1pa, fb_1pa, "power0.5"),
        ("Ef-2f (4sp sym, box)",      *build_2503_init(MODELS_2503["Ef-2f"], v48, w48), "box"),
        ("Ef-2f (4sp sym, p0.5)",     *build_2503_init(MODELS_2503["Ef-2f"], v48, w48), "power0.5"),
        ("Cross2-3f (2-pair asym)",   *build_2503_init(MODELS_2503["Cross2-3f"], v48, w48), "power0.5"),
        ("Cross3-3f (3-pair asym)",   *build_2503_init(MODELS_2503["Cross3-3f"], v48, w48), "power0.5"),
    ]
    print("  2b. Single-Step Stiff Limit (h/tau = 1e4) vs Converged BGK ODE (Old beta=2/3 vs Exact Spectral-Norm vs Substep):")
    print(f"      {'Case':26s} | {'beta_old':8s} | {'1st(old) err':12s} | {'beta_new':8s} | {'1st(new) err':12s} | {'Substep err (N)':15s}")
    diag_errs = {}
    for cname, fni, fbi, kern in stiff_diag_cases:
        Gi = fni - fbi
        _, r0, _, _, _ = ds3f_step_matrix(v48, Gi, wt48, h=1e-12, kernel=kern)
        tau_f = 1.0 / max(r0.values())
        h_stiff = 1e4 * tau_f
        ref = ds3f_propagator(v48, Gi, wt48, h_stiff, kernel=kern, eta_step=0.02, max_substeps=10000, crossing_tol=1e-8)
        G_ref = ref["G_final"]
        norm_dG = float(np.sum(np.abs(G_ref - Gi) * wt48[None, :]))
        M_old, _, b_old, _, _ = ds3f_step_matrix(v48, Gi, wt48, h=h_stiff, kernel=kern, step_mode="uniform_2_3")
        M_new, _, b_new, _, _ = ds3f_step_matrix(v48, Gi, wt48, h=h_stiff, kernel=kern, step_mode="spec_rat")
        sub = ds3f_propagator(v48, Gi, wt48, h_stiff, kernel=kern, eta_step=0.25, max_substeps=500, crossing_tol=1e-6)
        e_old = float(np.sum(np.abs(np.einsum("aij,ja->ia", M_old, Gi) - G_ref) * wt48[None, :])) / norm_dG
        e_new = float(np.sum(np.abs(np.einsum("aij,ja->ia", M_new, Gi) - G_ref) * wt48[None, :])) / norm_dG
        e_sub = float(np.sum(np.abs(sub["G_final"] - G_ref) * wt48[None, :])) / norm_dG
        diag_errs[cname] = (e_old, e_new, e_sub, sub["n_substeps"])
        print(f"      {cname:26s} | {max(b_old.values()):8.4f} | {100*e_old:11.2f}% | "
              f"{max(b_new.values()):8.4f} | {100*e_new:11.2f}% | {100*e_sub:8.2f}% ({sub['n_substeps']:2d})")
    assert abs(diag_errs["Cross1-3f (1-pair, A=B)"][0] - 1.0 / 3.0) < 1e-3
    assert diag_errs["Cross1-3f (1-pair, A=B)"][1] < 1e-4
    assert diag_errs["1Pair-Asym (1-pair, box)"][1] < 2e-4
    assert diag_errs["Ef-2f (4sp sym, box)"][1] < 2e-4
    assert diag_errs["Cross2-3f (2-pair asym)"][2] < 0.01 and diag_errs["Cross3-3f (3-pair asym)"][2] < 0.01
    # Verify exact finite-h 1-step rational ODE property on Cross1-3f (A=B) across h/tau in [0.1, 1e4]
    fn_c1, fb_c1 = build_2503_init(MODELS_2503["Cross1-3f"], v48, w48)
    G_c1 = fn_c1 - fb_c1
    _, r_c1, _, _, _ = ds3f_step_matrix(v48, G_c1, wt48, h=1e-12)
    tau_c1 = 1.0 / max(r_c1.values())
    for mult_c1 in [0.1, 1.0, 5.0, 100.0, 1e4]:
        M_c1, _, _, _, _ = ds3f_step_matrix(v48, G_c1, wt48, h=mult_c1 * tau_c1)
        G_c1_1st = np.einsum("aij,ja->ia", M_c1, G_c1)
        # Exact analytical ODE solution: G_e(h) = 0.5*(G_e+G_mu) + 0.5*(G_e-G_mu)/(1 + r0*h)
        s_ex = 1.0 / (1.0 + mult_c1)
        G_c1_ex = G_c1.copy()
        G_c1_ex[0] = 0.5 * (G_c1[0] + G_c1[1]) + 0.5 * s_ex * (G_c1[0] - G_c1[1])
        G_c1_ex[1] = 0.5 * (G_c1[0] + G_c1[1]) - 0.5 * s_ex * (G_c1[0] - G_c1[1])
        assert float(np.max(np.abs(G_c1_1st - G_c1_ex))) < 1e-14

    # Theorem 3: Discrete Lyapunov functional decay
    out_l2 = ds3f_propagator(v48, fn_c2 - fb_c2, wt48, np.inf, eta_step=0.25, crossing_tol=1e-6, check_lyapunov=True)
    fn_c3, fb_c3 = build_2503_init(MODELS_2503["Cross3-3f"], v48, w48)
    out_l3 = ds3f_propagator(v48, fn_c3 - fb_c3, wt48, np.inf, eta_step=0.25, crossing_tol=1e-6, check_lyapunov=True)
    lyap_ex = max(out_l2["max_lyap_excess"], out_l3["max_lyap_excess"])
    print(f"  3. Thm 3 (Discrete Lyapunov bound excess):            {lyap_ex:.3e} (must be <= 1e-14)")
    assert lyap_ex <= 1e-14

    # Theorem 4: Exact Energy-Decoupling Birkhoff Propagator Equivalence
    out_prop = ds3f_propagator(v48, G_E, wt48, dt_total=50.0 * tau_E, eta_step=0.35, crossing_tol=1e-6)
    fE_via_T = np.einsum("vij,jev->iev", out_prop["T"], fE_nu)
    fE_exp = fE_nu.copy()
    G_cur = G_E.copy()
    t_cur = 0.0
    dt_tot = 50.0 * tau_E
    for _ in range(200):
        if t_cur >= dt_tot - 1e-14 * max(1.0, dt_tot):
            break
        _, r_c, _, _, md = ds3f_step_matrix(v48, G_cur, wt48, h=1e-8, crossing_tol=1e-6)
        lam_c = lambda_max_k3(r_c[(0, 1)], r_c[(0, 2)], r_c[(1, 2)])
        if md <= 1e-6 or lam_c <= 1e-15:
            break
        hk = min(0.35 / lam_c, dt_tot - t_cur)
        Mk, _, _, _, _ = ds3f_step_matrix(v48, G_cur, wt48, h=hk, crossing_tol=1e-6)
        G_cur = np.einsum("aij,ja->ia", Mk, G_cur)
        fE_exp = np.einsum("vij,jev->iev", Mk, fE_exp)
        t_cur += hk
    decouple_err = float(np.max(np.abs(fE_via_T - fE_exp)))
    print(f"  4. Thm 4 (Energy-decoupling Birkhoff T vs full bin):  {decouple_err:.3e} (< 1e-13)")
    assert decouple_err < 1e-13

    # Theorem 5: S_3 permutation equivariance, SO(3) rotational covariance, & exact 1-step 4sp and 1-pair limits
    perm = [2, 0, 1]
    inv_perm = [1, 2, 0]
    out_p = ds3f_propagator(v48, (fn_c2 - fb_c2)[perm], wt48, np.inf, eta_step=0.25, crossing_tol=1e-6)
    s3_err = float(np.max(np.abs(out_p["G_final"][inv_perm] - out_l2["G_final"])))
    fn_ef, fb_ef = build_2503_init(MODELS_2503["Ef-2f"], v48, w48)
    M_stiff_4sp, _, _, _, _ = ds3f_step_matrix(v48, fn_ef - fb_ef, wt48, h=np.inf, kernel="box", rate_model="lobe")
    fn_1step_4sp = np.einsum("aij,ja->ia", M_stiff_4sp, fn_ef)
    fn_4sp_ex, _ = run_4sp_box_asymptotic(fn_ef, fb_ef, wt48)
    limit_4sp_err = float(np.max(np.abs(fn_1step_4sp - fn_4sp_ex)))
    M_stiff_1p, _, _, Ps_1p, _ = ds3f_step_matrix(v48, fn_1pa - fb_1pa, wt48, h=np.inf, kernel="box", rate_model="lobe")
    fn_1step_1p = np.einsum("aij,ja->ia", M_stiff_1p, fn_1pa)
    P01_1p = Ps_1p[(0, 1)]
    fn_1p_ex = fn_1pa.copy()
    fn_1p_ex[0] = P01_1p * fn_1pa[0] + (1.0 - P01_1p) * fn_1pa[1]
    fn_1p_ex[1] = (1.0 - P01_1p) * fn_1pa[0] + P01_1p * fn_1pa[1]
    limit_1p_err = float(np.max(np.abs(fn_1step_1p - fn_1p_ex)))
    dirs16, wt16 = build_sphere_grid(12, 16)
    f_fd_nu = np.array([1.0 / (1.0 + np.exp(-1.5 - 2.5 * dirs16[:, 2])),
                        1.0 / (1.0 + np.exp(0.2 - 3.2 * dirs16[:, 2])),
                        1.0 / (1.0 + np.exp(0.6 - 4.0 * dirs16[:, 2]))])
    f_fd_nb = np.array([1.0 / (1.0 + np.exp(-0.5 - 3.8 * dirs16[:, 2])),
                        1.0 / (1.0 + np.exp(0.4 - 3.0 * dirs16[:, 2])),
                        1.0 / (1.0 + np.exp(0.6 - 4.0 * dirs16[:, 2]))])
    out_3d_0 = ds3f_propagator(dirs16, f_fd_nu - f_fd_nb, wt16, np.inf, kernel="power0.5_3d", eta_step=0.35, crossing_tol=1e-6)
    R_rand = Rotation.random(random_state=123).as_matrix()
    out_3d_r = ds3f_propagator(dirs16 @ R_rand.T, f_fd_nu - f_fd_nb, wt16, np.inf, kernel="power0.5_3d", eta_step=0.35, crossing_tol=1e-6)
    so3_err = float(np.max(np.abs(out_3d_r["T"] - out_3d_0["T"])))
    print(f"  5. Thm 5 (S_3 / SO(3) / 1-step 4sp / 1-step 1-pair):  S3={s3_err:.2e}, SO3={so3_err:.2e}, 4sp={limit_4sp_err:.2e}, 1pair={limit_1p_err:.2e}")
    assert s3_err < 1e-13 and so3_err < 1e-12 and limit_4sp_err < 1e-14 and limit_1p_err < 1e-14

    # Exact Fermi-Dirac M1 Eddington-Factor Realizability (Mezzacappa 2026, 2604.24970 Eq. 17) + H-Theorem
    f_fd_nu_n = np.einsum("aij,ja->ia", out_3d_0["T"], f_fd_nu)
    f_fd_nb_n = np.einsum("aij,ja->ia", out_3d_0["T"], f_fd_nb)
    def fd_ent(x):
        xc = np.clip(x, 1e-15, 1.0 - 1e-15)
        return -(xc * np.log(xc) + (1.0 - xc) * np.log(1.0 - xc))
    min_dS = float(np.min(np.sum(fd_ent(f_fd_nu_n) - fd_ent(f_fd_nu), axis=0)))
    fd_margin = 1.0
    for arr in list(f_fd_nu_n) + list(f_fd_nb_n):
        J = float(np.sum(wt16 * arr))
        Hvec = np.sum((wt16 * arr)[:, None] * dirs16, axis=0)
        H = float(np.linalg.norm(Hvec))
        h = H / J
        chi = float(np.sum(wt16 * arr * (dirs16 @ (Hvec / max(H, 1e-15))) ** 2)) / J
        chi_min = max(1.0 - 2.0 / (3.0 * J), h ** 2)
        chi_max = min(1.0, 1.0 / (3.0 * J) - (J / (1.0 - J)) * (h ** 2))
        assert arr.min() >= -1e-15 and arr.max() <= 1.0 + 1e-15
        assert h <= 1.0 - J + 1e-12
        assert chi >= chi_min - 1e-12 and chi <= chi_max + 1e-12
        fd_margin = min(fd_margin, chi - chi_min, chi_max - chi)
    print(f"  6. Fermi-Dirac M1 Realizability (2604.24970 Eq. 17):  ALL 6 sp PASS (min margin={fd_margin:.4f}), min dS_FD={min_dS:+.3e}")
    assert min_dS >= -1e-14

    # Check 7: Stiff & Finite-Time Macro-Step Head-to-Head Comparison (including Liu+2025 Sec. V / Eq. (2)!)
    G_c2 = fn_c2 - fb_c2
    L0_c2 = np.sum(G_c2 * wt48[None, :], axis=1)
    _, r_c2, _, _, _ = ds3f_step_matrix(v48, G_c2, wt48, h=1e-12)
    tau_c2 = 1.0 / max(r_c2.values())
    P_box_cache = {(i, j): pairwise_box_survival(G_c2[i] - G_c2[j], wt48) for (i, j) in [(0, 1), (0, 2), (1, 2)]}
    print("  7a. Stiff Stability & Conservation Comparison (Cross2-3f, dt/tau = 1 .. 10^4):")
    print(f"      {'dt/tau':>7s} | {'Eq11 Expl min(f)':>16s} | {'NaiveImpl rel dL':>16s} | {'LiuV SecV min(f)/|dL|':>23s} | {'DS-3fBGK min(f)/|dL|':>22s}")
    for mult in [1.0, 10.0, 100.0, 1e4]:
        h = mult * tau_c2
        df_nu = np.zeros_like(fn_c2); df_nb = np.zeros_like(fb_c2)
        for (i, j), (Pij, A, B, hc) in P_box_cache.items():
            if not hc: continue
            r_nm = np.sqrt(A * B) / (2.0 * np.pi)
            df_nu[i] -= r_nm * (1.0 - Pij) * (fn_c2[i] - fn_c2[j]); df_nu[j] += r_nm * (1.0 - Pij) * (fn_c2[i] - fn_c2[j])
            df_nb[i] -= r_nm * (1.0 - Pij) * (fb_c2[i] - fb_c2[j]); df_nb[j] += r_nm * (1.0 - Pij) * (fb_c2[i] - fb_c2[j])
        min_ex = min(float((fn_c2 + h * df_nu).min()), float((fb_c2 + h * df_nb).min()))
        fn_im = np.zeros_like(fn_c2); fb_im = np.zeros_like(fb_c2)
        for a in range(len(v48)):
            Lm = np.zeros((3, 3))
            for (i, j), (Pij, A, B, hc) in P_box_cache.items():
                if not hc: continue
                wij = h * (np.sqrt(A * B) / (2.0 * np.pi)) * (1.0 - Pij[a])
                Lm[i, i] += wij; Lm[j, j] += wij; Lm[i, j] -= wij; Lm[j, i] -= wij
            Aim = np.eye(3) + Lm
            fn_im[:, a] = np.linalg.solve(Aim, fn_c2[:, a])
            fb_im[:, a] = np.linalg.solve(Aim, fb_c2[:, a])
        rel_dL_im = float(np.max(np.abs(np.sum((fn_im - fb_im) * wt48[None, :], axis=1) - L0_c2)) / np.max(np.abs(L0_c2)))
        o_lv = liu25_sec5_two_stage(v48, G_c2, wt48, h, kernel="box", rate_model="nm_2pi", tau_choice="1_over_rmax")
        fn_lv = np.einsum("aij,ja->ia", o_lv["T"], fn_c2); fb_lv = np.einsum("aij,ja->ia", o_lv["T"], fb_c2)
        min_lv = min(float(fn_lv.min()), float(fb_lv.min()))
        dL_lv = float(np.max(np.abs(np.sum((fn_lv - fb_lv) * wt48[None, :], axis=1) - L0_c2)))
        o_ds = ds3f_propagator(v48, G_c2, wt48, h, kernel="power0.5", rate_model="lobe", eta_step=0.25)
        fn_ds = np.einsum("aij,ja->ia", o_ds["T"], fn_c2); fb_ds = np.einsum("aij,ja->ia", o_ds["T"], fb_c2)
        min_ds = min(float(fn_ds.min()), float(fb_ds.min()))
        dL_ds = float(np.max(np.abs(np.sum((fn_ds - fb_ds) * wt48[None, :], axis=1) - L0_c2)))
        print(f"      {mult:7.0f} | {min_ex:+16.3e} | {100*rel_dL_im:15.2f}% | "
              f"{min_lv:+.6f} / {dL_lv:.1e}   | {min_ds:+.6f} / {dL_ds:.1e}")
        assert min_lv >= -1e-15 and dL_lv < 1e-14
        assert min_ds >= -1e-15 and dL_ds < 1e-14
        if mult >= 100.0:
            assert min_ex < -1.0 and rel_dL_im > 0.40

    print("  7b. Matched-Kernel Finite-Time & Stiff ODE Accuracy: DS-3fBGK vs Liu+2025 Sec. V / Eq. (2) (power0.5 + sigma_lobe):")
    eye3_48 = np.broadcast_to(np.eye(3, dtype=np.float64), (len(v48), 3, 3)).copy()
    for mname_s, fn_s, fb_s in [("Cross2-3f", fn_c2, fb_c2), ("Cross3-3f", fn_c3, fb_c3)]:
        Gs = fn_s - fb_s
        _, rs_s, _, _, _ = ds3f_step_matrix(v48, Gs, wt48, h=1e-12)
        tau_s = 1.0 / max(rs_s.values())
        ref_as_s = ds3f_propagator(v48, Gs, wt48, np.inf, eta_step=0.02, max_substeps=10000, crossing_tol=1e-8)
        norm_s = float(np.sum(np.abs(ref_as_s["G_final"] - Gs) * wt48[None, :]))
        o_tol2 = ds3f_propagator(v48, Gs, wt48, np.inf, eta_step=0.25, max_substeps=2000, crossing_tol=1e-2)
        o_tol4 = ds3f_propagator(v48, Gs, wt48, np.inf, eta_step=0.25, max_substeps=2000, crossing_tol=1e-4)
        o_as_lv = ds3f_propagator(v48, Gs, wt48, np.inf, eta_step=0.25, max_substeps=200, crossing_tol=1e-5)
        print(f"      [{mname_s}] algebraic t_conv/tau_fast: {o_tol2['t_end']/tau_s:.1f} (tol=1e-2), {o_tol4['t_end']/tau_s:.1f} (tol=1e-4)")
        print(f"        {'dt/tau':>7s} | {'DS-3f 1-step':>12s} | {'DS-3f Sub (N)':>15s} | {'LiuV(1/rmax) (N)':>18s} | {'LiuV(exp)':>10s} | {'LiuV(t_conv,1e-2)':>17s}")
        for mult in [0.1, 1.0, 5.0, 20.0, 100.0, 1e4]:
            h = mult * tau_s
            ref_h = ds3f_propagator(v48, Gs, wt48, h, eta_step=0.02, max_substeps=10000, crossing_tol=1e-8)
            G_rh = ref_h["G_final"]
            M1, _, _, _, _ = ds3f_step_matrix(v48, Gs, wt48, h=h)
            e1 = float(np.sum(np.abs(np.einsum("aij,ja->ia", M1, Gs) - G_rh) * wt48[None, :])) / norm_s
            osub = ds3f_propagator(v48, Gs, wt48, h, eta_step=0.25, max_substeps=500, crossing_tol=1e-6)
            esub = float(np.sum(np.abs(osub["G_final"] - G_rh) * wt48[None, :])) / norm_s
            olv_r = liu25_sec5_two_stage(v48, Gs, wt48, h, tau_choice="1_over_rmax", crossing_tol=1e-5, eta_step=0.25)
            elv_r = float(np.sum(np.abs(np.einsum("aij,ja->ia", olv_r["T"], Gs) - G_rh) * wt48[None, :])) / norm_s
            w_exp = 1.0 - np.exp(-mult) if mult < 700.0 else 1.0
            T_lv_exp = (1.0 - w_exp) * eye3_48 + w_exp * o_as_lv["T"]
            elv_e = float(np.sum(np.abs(np.einsum("aij,ja->ia", T_lv_exp, Gs) - G_rh) * wt48[None, :])) / norm_s
            olv_t = liu25_sec5_two_stage(v48, Gs, wt48, h, tau_choice="t_conv", crossing_tol=1e-2, eta_step=0.25)
            elv_t = float(np.sum(np.abs(np.einsum("aij,ja->ia", olv_t["T"], Gs) - G_rh) * wt48[None, :])) / norm_s
            print(f"        {mult:7.1f} | {100*e1:11.2f}% | {100*esub:8.2f}% ({osub['n_substeps']:3d}) | "
                  f"{100*elv_r:11.2f}% ({olv_r['n_substeps']:3d}) | {100*elv_e:9.2f}% | {100*elv_t:16.2f}%")
            if mult in (0.1, 1.0, 5.0):
                assert esub < 0.25 * elv_r and esub < 0.30 * elv_e and osub["n_substeps"] < olv_r["n_substeps"]
            if mult == 1e4:
                assert esub < 0.01 and elv_r < 0.01 and elv_e < 0.01

    # Check 8: Relativistic Lorentz-boost transformation & exact two-beam dispersion check
    dirs32, wt32 = build_sphere_grid(32, 32)
    G_b0 = 1.0 * np.exp(1.2 * (dirs32[:, 2] - 1.0)) - 1.25 * np.exp(2.6 * (dirs32[:, 2] - 1.0) + 0.3 * dirs32[:, 0])
    def compute_J_pm(d_f, g_f, w_f):
        pos, neg = g_f > 0.0, g_f < 0.0
        Bv = float(np.sum(w_f[pos] * g_f[pos]))
        Av = float(np.sum(w_f[neg] * (-g_f[neg])))
        Jpv = np.sum((w_f[pos] * g_f[pos])[:, None] * d_f[pos], axis=0)
        Jmv = np.sum((w_f[neg] * (-g_f[neg]))[:, None] * d_f[neg], axis=0)
        return np.array([Bv, Jpv[0], Jpv[1], Jpv[2]]), np.array([Av, Jmv[0], Jmv[1], Jmv[2]])
    def mink_neg_dot(a, b):
        return float(a[0] * b[0] - np.dot(a[1:], b[1:]))

    Jp0, Jm0 = compute_J_pm(dirs32, G_b0, wt32)
    u0 = np.array([1.0, 0.0, 0.0, 0.0])
    V_boost = np.array([0.2, -0.1, 0.5])
    V2 = float(np.dot(V_boost, V_boost))
    gam = 1.0 / np.sqrt(1.0 - V2)
    Lam = np.zeros((4, 4))
    Lam[0, 0] = gam; Lam[0, 1:] = -gam * V_boost; Lam[1:, 0] = -gam * V_boost
    Lam[1:, 1:] = np.eye(3) + (gam - 1.0) * np.outer(V_boost, V_boost) / V2
    v4p = np.column_stack([np.ones(len(dirs32)), dirs32]) @ Lam.T
    D_dop = v4p[:, 0]
    dirs32_p = v4p[:, 1:] / D_dop[:, None]
    Jpp, Jmp = compute_J_pm(dirs32_p, (D_dop ** 3) * G_b0, wt32 / (D_dop ** 2))
    u_p = Lam @ u0

    j4_err = max(float(np.max(np.abs(Jpp - Lam @ Jp0))), float(np.max(np.abs(Jmp - Lam @ Jm0))))
    S0, Sp = mink_neg_dot(Jp0, Jm0), mink_neg_dot(Jpp, Jmp)
    s_rel_err = abs(Sp - S0) / S0
    sig_raw_0 = S0 / np.sqrt(Jp0[0] * Jm0[0])
    sig_raw_p = Sp / np.sqrt(Jpp[0] * Jmp[0])
    vp0, vm0 = Jp0[1:] / Jp0[0], Jm0[1:] / Jm0[0]
    boost_factor_analytic = 1.0 / (gam * np.sqrt((1.0 - np.dot(V_boost, vp0)) * (1.0 - np.dot(V_boost, vm0))))
    boost_factor_err = abs((sig_raw_p / sig_raw_0) - boost_factor_analytic)
    sig_com_0 = S0 / np.sqrt(mink_neg_dot(u0, Jp0) * mink_neg_dot(u0, Jm0))
    sig_com_p = Sp / np.sqrt(mink_neg_dot(u_p, Jpp) * mink_neg_dot(u_p, Jmp))
    sig_com_err = abs(sig_com_p - sig_com_0) / sig_com_0
    sig_inv_err = abs(np.sqrt(Sp) - np.sqrt(S0)) / np.sqrt(S0)

    rng_tb = np.random.default_rng(7)
    max_2b_err = 0.0
    for _ in range(5):
        Atb, Btb = rng_tb.uniform(0.1, 2.0), rng_tb.uniform(0.1, 2.0)
        vpb = rng_tb.normal(size=3); vpb /= np.linalg.norm(vpb)
        vmb = rng_tb.normal(size=3); vmb /= np.linalg.norm(vmb)
        om = 1.0 - float(np.dot(vpb, vmb))
        D0tb = Btb - Atb
        Mtb = np.array([[D0tb, -Btb * om], [Atb * om, D0tb]])
        g_tb = float(np.max(np.abs(np.linalg.eigvals(Mtb).imag)))
        max_2b_err = max(max_2b_err, abs(g_tb - om * np.sqrt(Atb * Btb)))

    print("  8. Relativistic Lorentz-Boost Check (V = (0.2, -0.1, 0.5)c, |V| = 0.548c) & Exact 2-Beam FFI:")
    print(f"     - 4-vector covariance |J'_+- - Lam J_+-|:          {j4_err:.2e} (< 1e-14)")
    print(f"     - Scalar -J_+.J_- / sqrt(-J_+.J_-) rel err:        {s_rel_err:.2e} / {sig_inv_err:.2e} (< 1e-14)")
    print(f"     - Frame-component (-J_+.J_-)/sqrt(J+0 J-0):        NOT Lorentz invariant! Changes by {100*(sig_raw_p/sig_raw_0 - 1.0):+.2f}%")
    print(f"       (exact analytic factor mismatch: {boost_factor_err:.2e} < 1e-14)")
    print(f"     - Fluid-frame scalar (-J_+.J_-)/sqrt((-u.J+)(-u.J-)) rel err: {sig_com_err:.2e} (< 1e-14)")
    print(f"     - Exact 2-beam FFI Im(omega)_max vs (1-v+.v-)sqrt(AB) err:    {max_2b_err:.2e} (< 1e-14)")
    assert j4_err < 1e-14 and s_rel_err < 1e-14 and sig_inv_err < 1e-14
    assert abs(sig_raw_p / sig_raw_0 - 1.0) > 0.10 and boost_factor_err < 1e-14
    assert sig_com_err < 1e-14 and max_2b_err < 1e-14

    # -------------------------------------------------------------------------
    # PART 2: EXACT MULTI-ANGLE LINEAR STABILITY ANALYSIS (LSA)
    # -------------------------------------------------------------------------
    print("\n[PART 2] EXACT MULTI-ANGLE LINEAR STABILITY ANALYSIS (14 REGIMES)")
    v96, w96 = leggauss(96)
    wt96 = 0.5 * w96
    k_grid = np.linspace(-2.0, 2.0, 121)

    def lsa_growth(G):
        D0 = float(np.sum(wt96 * G))
        D1 = float(np.sum(wt96 * v96 * G))
        K = np.outer(G, wt96) - np.outer(G * v96, wt96 * v96)
        gmax = 0.0
        for kv in k_grid:
            eigs = np.linalg.eigvals(np.diag(v96 * kv + D0 - v96 * D1) - K)
            g = float(np.max(np.abs(eigs.imag)))
            if g > gmax:
                gmax = g
        return gmax

    lsa_cases = []
    for mname, cfg in MODELS_2503.items():
        fn_m, fb_m = build_2503_init(cfg, v96, w96)
        Gm = fn_m - fb_m
        for sname, (i, j) in [("e-mu", (0, 1)), ("e-tau", (0, 2)), ("mu-tau", (1, 2))]:
            Gij = Gm[i] - Gm[j]
            if Gij.min() < -1e-10 and Gij.max() > 1e-10:
                lsa_cases.append((f"{mname}:{sname}", Gij))
    for (lbl, xe, xeb, aeb) in [
        ("DeepCore (xi=1.5)", 1.50, 1.10, 0.92),
        ("InnerDec (xi=0.9)", 0.90, 0.72, 0.92),
        ("MidDec   (xi=0.6)", 0.60, 0.50, 0.92),
        ("OuterDec (xi=0.4)", 0.40, 0.34, 0.92),
        ("GainLay  (xi=0.3)", 0.30, 0.26, 0.92),
        ("FreeStrm (xi=0.2)", 0.20, 0.17, 0.92),
    ]:
        G_rad = gaussian_dist(v96, w96, xe, 1.0) - gaussian_dist(v96, w96, xeb, aeb)
        lsa_cases.append((lbl, G_rad))

    ratios_pub, ratios_nm1, ratios_inv, ratios_lobe = [], [], [], []
    print(f"  {'Regime':18s} | {'1-v+v-':6s} | {'sigma_LSA':9s} | {'[AB^.5/2pi]/LSA':15s} | {'sqrt(AB)/LSA':12s} | {'(-J+J-)^.5/LSA':14s} | {'sigma_lobe/LSA':14s}")
    for lbl, Gc in lsa_cases:
        pos, neg = Gc > 0.0, Gc < 0.0
        Bv = float(np.sum(wt96[pos] * Gc[pos]))
        Av = float(np.sum(wt96[neg] * (-Gc[neg])))
        vp = float(np.sum(wt96[pos] * v96[pos] * Gc[pos])) / Bv
        vm = float(np.sum(wt96[neg] * v96[neg] * (-Gc[neg]))) / Av
        g_lsa = lsa_growth(Gc)
        r_pub = (np.sqrt(Av * Bv) / (2.0 * np.pi)) / g_lsa
        r_nm1 = np.sqrt(Av * Bv) / g_lsa
        r_inv = np.sqrt((1.0 - vp * vm) * Av * Bv) / g_lsa
        r_lb = (1.0 - vp * vm) * np.sqrt(Av * Bv) / g_lsa
        ratios_pub.append(r_pub); ratios_nm1.append(r_nm1)
        ratios_inv.append(r_inv); ratios_lobe.append(r_lb)
        print(f"  {lbl:18s} | {1-vp*vm:6.3f} | {g_lsa:9.5f} | {r_pub:15.3f} | {r_nm1:12.3f} | {r_inv:14.3f} | {r_lb:14.3f}")

    def _stat(arr):
        a = np.asarray(arr)
        return a.mean(), a.std(), 100.0 * a.std() / a.mean(), a.max() / a.min()
    m_pub, s_pub, cv_pub, sp_pub = _stat(ratios_pub)
    m_nm1, s_nm1, cv_nm1, sp_nm1 = _stat(ratios_nm1)
    m_inv, s_inv, cv_inv, sp_inv = _stat(ratios_inv)
    m_lb,  s_lb,  cv_lb,  sp_lb  = _stat(ratios_lobe)
    print(f"  Summary across {len(lsa_cases)} regimes:")
    print(f"    Published Liu+25 sqrt(AB)/(2pi) / LSA : {m_pub:.3f} +/- {s_pub:.3f} (CV={cv_pub:.1f}%, span={sp_pub:.2f}x)")
    print(f"    Unscaled sqrt(AB) / LSA               : {m_nm1:.3f} +/- {s_nm1:.3f} (CV={cv_nm1:.1f}%, span={sp_nm1:.2f}x)")
    print(f"    Pure Lorentz scalar sqrt(-J+.J-) / LSA: {m_inv:.3f} +/- {s_inv:.3f} (CV={cv_inv:.1f}%, span={sp_inv:.2f}x)")
    print(f"    Comoving 2-beam sigma_lobe / LSA      : {m_lb:.3f} +/- {s_lb:.3f} (CV={cv_lb:.1f}%, span={sp_lb:.2f}x)")
    assert cv_lb < 15.0 and cv_lb < 0.35 * cv_pub

    # -------------------------------------------------------------------------
    # LAUNCH ALL 10 RESOLVED 3-FLAVOR QKE BENCHMARKS IN PARALLEL
    # -------------------------------------------------------------------------
    qke_jobs = [
        "Ef-2f", "Cross1-3f", "Cross2-3f", "Cross3-3f",
        "MuonAsym-3f", "MultiCross-3f", "Coll-3f",
        "NSM1", "NSM1-3f-Muon", "Global-1D-Open",
    ]
    print(f"\n[RUNNING 10 RESOLVED 3-FLAVOR QKE BENCHMARKS IN PARALLEL ON {n_workers} WORKERS...]", flush=True)
    t_q0 = time.time()
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        qke_results = {res[0]: res for res in ex.map(run_qke_worker, qke_jobs)}
    print(f"  All 10 resolved 3-flavor QKE simulations finished in {time.time() - t_q0:.1f}s wall-clock!", flush=True)

    # -------------------------------------------------------------------------
    # PART 3: SUITE A - ALL 4 PUBLISHED 2503.18145 BENCHMARKS (+ ABLATION)
    # -------------------------------------------------------------------------
    print("\n[PART 3] SUITE A: ALL 4 PUBLISHED LIU+2025 (2503.18145) 3-FLAVOR QKE BENCHMARKS")
    print(f"  {'Model':10s} | {'Method':24s} | {'Steps':5s} | {'L1(f)':8s} | {'L1(G)':8s} | {'delta_N':8s} | {'FAM_rel':8s}")
    means_A = {k: [] for k in ["4sp", "liu25", "ds3f", "box_nm2pi_cap", "p05_nm2pi_cap"]}
    ds3f_steps_A = []
    for mname in ["Ef-2f", "Cross1-3f", "Cross2-3f", "Cross3-3f"]:
        _, _, v, wt, fn0, fb0, fn_t, fb_t = qke_results[mname]
        fn4, fb4 = run_4sp_box_asymptotic(fn0, fb0, wt)
        e4 = eval_errors_1d(fn4, fb4, fn_t, fb_t, v, wt)
        fnl, fbl, nsl = run_liu2025_box_3fbgk(fn0, fb0, v, wt, T=30000.0, dt=10.0)
        el = eval_errors_1d(fnl, fbl, fn_t, fb_t, v, wt)
        od = ds3f_propagator(v, fn0 - fb0, wt, np.inf, kernel="power0.5", rate_model="lobe", eta_step=0.25, crossing_tol=1e-6)
        ds3f_steps_A.append(od["n_substeps"])
        fnd = np.einsum("aij,ja->ia", od["T"], fn0)
        fbd = np.einsum("aij,ja->ia", od["T"], fb0)
        ed = eval_errors_1d(fnd, fbd, fn_t, fb_t, v, wt)
        ob_cap = ds3f_propagator(v, fn0 - fb0, wt, np.inf, kernel="box", rate_model="nm_2pi", eta_step=0.25, crossing_tol=1e-6)
        eb_cap = eval_errors_1d(np.einsum("aij,ja->ia", ob_cap["T"], fn0), np.einsum("aij,ja->ia", ob_cap["T"], fb0), fn_t, fb_t, v, wt)
        op_nm = ds3f_propagator(v, fn0 - fb0, wt, np.inf, kernel="power0.5", rate_model="nm_2pi", eta_step=0.25, crossing_tol=1e-6)
        ep_nm = eval_errors_1d(np.einsum("aij,ja->ia", op_nm["T"], fn0), np.einsum("aij,ja->ia", op_nm["T"], fb0), fn_t, fb_t, v, wt)

        means_A["4sp"].append((e4["l1_f"], e4["l1_G"], e4["fam_rel"]))
        means_A["liu25"].append((el["l1_f"], el["l1_G"], el["fam_rel"]))
        means_A["ds3f"].append((ed["l1_f"], ed["l1_G"], ed["fam_rel"]))
        means_A["box_nm2pi_cap"].append((eb_cap["l1_f"], eb_cap["l1_G"], eb_cap["fam_rel"]))
        means_A["p05_nm2pi_cap"].append((ep_nm["l1_f"], ep_nm["l1_G"], ep_nm["fam_rel"]))
        for lbl, ns, e in [("4sp-BoxBGK (2506.07017)", 1, e4),
                           ("Liu2025 Box-3fBGK", nsl, el),
                           ("DS-3fBGK (Ours)", od["n_substeps"], ed)]:
            print(f"  {mname:10s} | {lbl:24s} | {ns:5d} | {e['l1_f']:8.5f} | {e['l1_G']:8.5f} | {e['delta_N']:8.5f} | {e['fam_rel']:8.4f}")
    m4 = np.mean(means_A["4sp"], axis=0)
    ml = np.mean(means_A["liu25"], axis=0)
    md = np.mean(means_A["ds3f"], axis=0)
    mbc = np.mean(means_A["box_nm2pi_cap"], axis=0)
    mpn = np.mean(means_A["p05_nm2pi_cap"], axis=0)
    step_rng = f"{min(ds3f_steps_A)}-{max(ds3f_steps_A)}"
    print(f"  {'MEAN (4)':10s} | {'4sp-BoxBGK (2506.07017)':24s} | {'1':>5s} | {m4[0]:8.5f} | {m4[1]:8.5f} | {'--':>8s} | {m4[2]:8.4f}")
    print(f"  {'MEAN (4)':10s} | {'Liu2025 Box-3fBGK':24s} | {'3000':>5s} | {ml[0]:8.5f} | {ml[1]:8.5f} | {'--':>8s} | {ml[2]:8.4f}")
    print(f"  {'MEAN (4)':10s} | {'DS-3fBGK (Ours)':24s} | {step_rng:>5s} | {md[0]:8.5f} | {md[1]:8.5f} | {'--':>8s} | {md[2]:8.4f}")
    print(f"  DS-3fBGK Reduction vs Liu+2025: L1(f) {100*(md[0]-ml[0])/ml[0]:+.1f}%, L1(G) {100*(md[1]-ml[1])/ml[1]:+.1f}% ({ml[1]/md[1]:.2f}x lower), FAM {100*(md[2]-ml[2])/ml[2]:+.1f}%")
    print(f"  Suite A Ablation (spectral-norm prop, 4-model mean): box+nm_2pi = {mbc[0]:.5f}/{mbc[1]:.5f}/{mbc[2]:.4f}, "
          f"power0.5+nm_2pi = {mpn[0]:.5f}/{mpn[1]:.5f}/{mpn[2]:.4f} -> continuous kernel accounts for ~100% of asymptotic gain")
    assert md[0] < ml[0] and md[1] < 0.55 * ml[1] and md[0] < 0.25 * m4[0]

    # -------------------------------------------------------------------------
    # PART 4: SUITE B - 3-FLAVOR STRESS TESTS (MuonAsym, MultiCross, Coll-3f)
    # -------------------------------------------------------------------------
    print("\n[PART 4] SUITE B: NEW 3-FLAVOR QKE STRESS TESTS (MUON ASYMMETRY, MULTI-CROSSING, COLLISIONS)")
    for bname in ["MuonAsym-3f", "MultiCross-3f"]:
        _, _, v, wt, fn0, fb0, fn_t, fb_t = qke_results[bname]
        fn4, fb4 = run_4sp_box_asymptotic(fn0, fb0, wt)
        e4 = eval_errors_1d(fn4, fb4, fn_t, fb_t, v, wt)
        fnl, fbl, _ = run_liu2025_box_3fbgk(fn0, fb0, v, wt, T=30000.0, dt=10.0)
        el = eval_errors_1d(fnl, fbl, fn_t, fb_t, v, wt)
        od = ds3f_propagator(v, fn0 - fb0, wt, np.inf, kernel="power0.5", rate_model="lobe", eta_step=0.35, crossing_tol=1e-6)
        fnd = np.einsum("aij,ja->ia", od["T"], fn0)
        fbd = np.einsum("aij,ja->ia", od["T"], fb0)
        ed = eval_errors_1d(fnd, fbd, fn_t, fb_t, v, wt)
        print(f"  [{bname}]")
        for lbl, e in [("4sp-BoxBGK", e4), ("Liu2025 Box-3fBGK", el), ("DS-3fBGK (Ours)", ed)]:
            print(f"    {lbl:22s}: L1(f)={e['l1_f']:.5f} | L1(G)={e['l1_G']:.5f} | delta_N={e['delta_N']:.5f} | delta_F={e['delta_F']:.5f}")
        assert ed["l1_f"] < el["l1_f"] and ed["l1_G"] < el["l1_G"] and ed["delta_N"] < el["delta_N"]

    # B3: Coll-3f (macro-step dt=50, 0 spatial cells vs resolved collisional 3f-QKE)
    _, _, v, wt, fn0, fb0, res_c, coll = qke_results["Coll-3f"]
    t_q = res_c["t"]
    fn_q, fb_q = res_c["f_avg"][:, 0], res_c["f_avg"][:, 1]
    Nq_tr = np.concatenate([np.sum(fn_q * wt[None, None, :], axis=2),
                            np.sum(fb_q * wt[None, None, :], axis=2)], axis=1)
    N_tot_end = float(np.sum(Nq_tr[-1]))

    def run_coarse_coll(mode, kern="power0.5", rmod="lobe"):
        fn, fb = fn0.copy(), fb0.copy()
        gnu, gnb = coll["gamma_nu"][:, None], coll["gamma_nubar"][:, None]
        feqn, feqb = coll["f_nu_eq"], coll["f_nubar_eq"]
        dt = 50.0
        n_st = 60
        en, eb = np.exp(-0.5 * dt * gnu), np.exp(-0.5 * dt * gnb)
        ts, nh = [0.0], [np.concatenate([np.sum(fn * wt[None, :], axis=1), np.sum(fb * wt[None, :], axis=1)])]
        for st in range(1, n_st + 1):
            fn = feqn + (fn - feqn) * en
            fb = feqb + (fb - feqb) * eb
            if mode == "ds3f_ablate":
                o = ds3f_propagator(v, fn - fb, wt, dt_total=dt, kernel=kern, rate_model=rmod, eta_step=0.35, crossing_tol=1e-6)
                fn = np.einsum("aij,ja->ia", o["T"], fn)
                fb = np.einsum("aij,ja->ia", o["T"], fb)
            elif mode == "liu25_sec5":
                o = liu25_sec5_two_stage(v, fn - fb, wt, dt_total=dt, kernel=kern, rate_model=rmod, tau_choice="1_over_rmax", crossing_tol=1e-5, eta_step=0.35)
                fn = np.einsum("aij,ja->ia", o["T"], fn)
                fb = np.einsum("aij,ja->ia", o["T"], fb)
            elif mode == "liu25":
                fn, fb, _ = run_liu2025_box_3fbgk(fn, fb, v, wt, T=dt, dt=10.0)
            elif mode == "4sp":
                fna, fba = run_4sp_box_asymptotic(fn, fb, wt)
                dG = (fn[0] - fb[0]) - 0.5 * ((fn[1] - fb[1]) + (fn[2] - fb[2]))
                Bv = float(np.sum(wt[dG > 0] * dG[dG > 0]))
                Av = float(np.sum(wt[dG < 0] * (-dG[dG < 0])))
                if Av > 1e-15 and Bv > 1e-15:
                    wa = (dt * np.sqrt(Av * Bv) / (2.0 * np.pi)) / (1.0 + dt * np.sqrt(Av * Bv) / (2.0 * np.pi))
                    fn = (1.0 - wa) * fn + wa * fna
                    fb = (1.0 - wa) * fb + wa * fba
            fn = feqn + (fn - feqn) * en
            fb = feqb + (fb - feqb) * eb
            ts.append(st * dt)
            nh.append(np.concatenate([np.sum(fn * wt[None, :], axis=1), np.sum(fb * wt[None, :], axis=1)]))
        ts, nh = np.array(ts), np.array(nh)
        nh_i = np.column_stack([np.interp(t_q, ts, nh[:, c]) for c in range(6)])
        rmse = float(np.sqrt(np.mean((nh_i - Nq_tr) ** 2)) / N_tot_end)
        e_end = eval_errors_1d(fn, fb, fn_q[-1], fb_q[-1], v, wt)
        return e_end["l1_f"], e_end["delta_F"], rmse

    print("  [Coll-3f] (Asymmetric EA collisions + decoherence, macro-step dt_macro=50 mu^-1, 0 spatial cells)")
    coll_res = {}
    for lbl, mode, kw in [
        ("NoOsc (coll only)",               "noosc",       {}),
        ("4sp-BoxBGK + coll",               "4sp",         {}),
        ("Liu2025 Box-3fBGK (expl) + coll", "liu25",       {}),
        ("Liu2025 SecV (box+nm2pi) + coll", "liu25_sec5",  {"kern": "box", "rmod": "nm_2pi"}),
        ("Abl: box + nm_2pi (DS-3f)",       "ds3f_ablate", {"kern": "box", "rmod": "nm_2pi"}),
        ("Abl: box + sqrt(AB) (DS-3f)",     "ds3f_ablate", {"kern": "box", "rmod": "nm_1"}),
        ("Abl: power0.5 + nm_2pi (DS-3f)",  "ds3f_ablate", {"kern": "power0.5", "rmod": "nm_2pi"}),
        ("Abl: p0.5+lobe (LiuV SecV)",      "liu25_sec5",  {"kern": "power0.5", "rmod": "lobe"}),
        ("DS-3fBGK (power0.5+lobe) + coll", "ds3f_ablate", {"kern": "power0.5", "rmod": "lobe"}),
    ]:
        l1f, dF, rmse = run_coarse_coll(mode, **kw)
        coll_res[lbl] = (l1f, dF, rmse)
        print(f"    {lbl:34s}: Final L1(f)={l1f:.5f} | Final dF={dF:.5f} | Traj RMSE(N)={rmse:.5f}")
    assert coll_res["DS-3fBGK (power0.5+lobe) + coll"][0] < coll_res["Liu2025 Box-3fBGK (expl) + coll"][0] < coll_res["4sp-BoxBGK + coll"][0]
    assert coll_res["DS-3fBGK (power0.5+lobe) + coll"][2] <= coll_res["Liu2025 Box-3fBGK (expl) + coll"][2]

    # -------------------------------------------------------------------------
    # PART 5: SUITE C - 3D NON-AXISYMMETRIC NSM1 (2409.04405) & NSM1-3f-Muon
    # -------------------------------------------------------------------------
    print("\n[PART 5] SUITE C: 3D NON-AXISYMMETRIC NSM1 (2409.04405 TABLES II-III) & NSM1-3f-MUON")
    for cname in ["NSM1", "NSM1-3f-Muon"]:
        _, _, dirs, wt, fn0, fb0, fn_t, fb_t = qke_results[cname]
        fn4, fb4 = run_4sp_box_asymptotic(fn0, fb0, wt)
        od = ds3f_propagator(dirs, fn0 - fb0, wt, np.inf, kernel="power0.5_3d", rate_model="lobe", eta_step=0.4, max_substeps=100, crossing_tol=1e-6)
        fnd = np.einsum("aij,ja->ia", od["T"], fn0)
        fbd = np.einsum("aij,ja->ia", od["T"], fb0)
        dN0, dF0, df0 = richers_metrics(fn0, fb0, fn_t, fb_t, dirs, wt)
        dN4, dF4, df4 = richers_metrics(fn4, fb4, fn_t, fb_t, dirs, wt)
        dNd, dFd, dfd = richers_metrics(fnd, fbd, fn_t, fb_t, dirs, wt)
        print(f"  [{cname}]")
        print(f"    {'No conversion':28s}: delta_N={dN0:.4f} | 10*dFvec={dF0:.4f} | delta_f={df0:.4f}")
        print(f"    {'4sp Box3D (Richers+2024)':28s}: delta_N={dN4:.4f} | 10*dFvec={dF4:.4f} | delta_f={df4:.4f}")
        if cname == "NSM1-3f-Muon":
            fnl, fbl, _ = run_liu2025_box_3fbgk(fn0, fb0, dirs, wt, T=30000.0, dt=10.0)
            dNl, dFl, dfl = richers_metrics(fnl, fbl, fn_t, fb_t, dirs, wt)
            print(f"    {'Liu2025 Box-3fBGK':28s}: delta_N={dNl:.4f} | 10*dFvec={dFl:.4f} | delta_f={dfl:.4f}")
            od_nm = ds3f_propagator(dirs, fn0 - fb0, wt, np.inf, kernel="power0.5_3d", rate_model="nm_2pi", eta_step=0.4, max_substeps=100, crossing_tol=1e-6)
            dNn, dFn, dfn = richers_metrics(np.einsum("aij,ja->ia", od_nm["T"], fn0), np.einsum("aij,ja->ia", od_nm["T"], fb0), fn_t, fb_t, dirs, wt)
            print(f"    {'Abl: power0.5_3d + nm_2pi':28s}: delta_N={dNn:.4f} | 10*dFvec={dFn:.4f} | delta_f={dfn:.4f}")
            assert dNd < 0.35 * dNl and dfd < dfl
        print(f"    {'DS-3fBGK (3D Continuous)':28s}: delta_N={dNd:.4f} | 10*dFvec={dFd:.4f} | delta_f={dfd:.4f}")
        assert dNd < 0.25 * dN4 and dfd < 0.75 * df4
        if cname == "NSM1":
            assert dNd < 0.10 * dN4 and dfd < 0.35 * df4

    # -------------------------------------------------------------------------
    # PART 6: SUITE D2 - GLOBAL 1D OPEN-BOUNDARY 3f-QKE + FULL ABLATION MATRIX
    # -------------------------------------------------------------------------
    print("\n[PART 6] SUITE D2: GLOBAL 1D OPEN-BOUNDARY ADVECTIVE+COLLISIONAL 3f-QKE vs 16x COARSER TRANSPORT")
    _, t_gqke, gqke = qke_results["Global-1D-Open"]
    Nz_c = 15
    ratio = 240 // Nz_c
    f_qke_c = gqke["f_avg"].reshape(2, 3, 20, Nz_c, ratio).mean(axis=-1)
    wt_g, v_g = gqke["wt"], gqke["v"]
    n_qke = np.einsum("v,sfvz->sfz", wt_g, f_qke_c)
    F_qke = np.einsum("v,sfvz->sfz", wt_g * v_g, f_qke_c)
    n_sc = float(np.mean(np.sum(n_qke, axis=(0, 1))))
    F_sc = float(np.mean(np.sum(np.abs(F_qke), axis=(0, 1))))
    print(f"  Resolved 3f-QKE (Nz=240, dt={gqke['dt']:.3f}, PMNS H_vac) time: {t_gqke:.1f}s")

    def eval_d2(rc):
        nm = np.einsum("v,sfvz->sfz", wt_g, rc["f"])
        Fm = np.einsum("v,sfvz->sfz", wt_g * v_g, rc["f"])
        rn = float(np.mean(np.sum(np.abs(nm - n_qke), axis=(0, 1)))) / n_sc
        rF = float(np.mean(np.sum(np.abs(Fm - F_qke), axis=(0, 1)))) / F_sc
        la = float(np.mean(np.einsum("v,sfvz->sfz", wt_g, np.abs(rc["f"] - f_qke_c))))
        return rn, rF, la

    print("\n  (a) Full Kernel x Rate Ablation Matrix (all 3-flavor entries run via DS-3fBGK spectral-norm propagator):")
    print(f"  {'Model / Ablation Variant':40s} | {'Time[s]':7s} | {'RelL1(n)':9s} | {'RelL1(F)':9s} | {'L1(f_ang)':9s} | {'max(dt*r)':9s} | {'max|dL|':9s}")
    d2_ablation = {}
    ablation_specs = [
        ("noosc",      "NoOsc (classical)",                     dict(mode="noosc")),
        ("4sp_box",    "4sp-BoxBGK (2506.07017, semi-impl)",    dict(mode="4sp_box")),
        ("box_nm2pi",  "Liu2025 rate: box + sqrt(AB)/(2pi)",    dict(mode="3f", kernel="box",      rate_model="nm_2pi", propagator="ds3f")),
        ("p05_nm2pi",  "Kernel only:  power0.5 + sqrt(AB)/(2pi)", dict(mode="3f", kernel="power0.5", rate_model="nm_2pi", propagator="ds3f")),
        ("box_nm1",    "Rate only:    box + sqrt(AB)",          dict(mode="3f", kernel="box",      rate_model="nm_1",   propagator="ds3f")),
        ("box_lobe",   "Rate+lobe:    box + sigma_lobe",        dict(mode="3f", kernel="box",      rate_model="lobe",   propagator="ds3f")),
        ("p05_nm1",    "Kern+rate:    power0.5 + sqrt(AB)",     dict(mode="3f", kernel="power0.5", rate_model="nm_1",   propagator="ds3f")),
        ("ds3f",       "DS-3fBGK:     power0.5 + sigma_lobe",   dict(mode="3f", kernel="power0.5", rate_model="lobe",   propagator="ds3f")),
    ]
    for key, lbl, kw in ablation_specs:
        tc0 = time.time()
        rc = solve_global_coarse_transport(L=240.0, Nz=Nz_c, Nv=20, T=660.0, cfl=0.45, **kw)
        tc = time.time() - tc0
        rn, rF, la = eval_d2(rc)
        d2_ablation[key] = (rn, rF, la, rc["max_dt_r"], rc["max_dL"])
        if key == "noosc":
            print(f"  {lbl:40s} | {tc:7.3f} | {rn:9.5f} | {rF:9.5f} | {la:9.5f} | {'--':>9s} | {'--':>9s}")
        else:
            print(f"  {lbl:40s} | {tc:7.3f} | {rn:9.5f} | {rF:9.5f} | {la:9.5f} | {rc['max_dt_r']:9.3f} | {rc['max_dL']:9.2e}")

    rn_base, rF_base, la_base = d2_ablation["box_nm2pi"][:3]
    rn_nm1,  rF_nm1,  la_nm1  = d2_ablation["box_nm1"][:3]
    rn_pnm,  rF_pnm,  la_pnm  = d2_ablation["p05_nm2pi"][:3]
    rn_ds,   rF_ds,   la_ds   = d2_ablation["ds3f"][:3]
    frac_n_2pi = 100.0 * (rn_base - rn_nm1) / (rn_base - rn_ds)
    frac_F_2pi = 100.0 * (rF_base - rF_nm1) / (rF_base - rF_ds)
    print(f"  Total reduction (DS-3fBGK vs box+sqrt(AB)/(2pi)): RelL1(n) {100*(rn_ds-rn_base)/rn_base:+.1f}%, "
          f"RelL1(F) {100*(rF_ds-rF_base)/rF_base:+.1f}%, L1(f_ang) {100*(la_ds-la_base)/la_base:+.1f}%")
    print(f"  Attribution:")
    print(f"    - Removing 1/(2pi) alone (box+sqrt(AB)):        RelL1(n) {100*(rn_nm1-rn_base)/rn_base:+.1f}% ({frac_n_2pi:.1f}% of total gain), "
          f"RelL1(F) {100*(rF_nm1-rF_base)/rF_base:+.1f}% ({frac_F_2pi:.1f}% of total gain)")
    print(f"    - Continuous kernel alone (power0.5+pub rate):  RelL1(n) {100*(rn_pnm-rn_base)/rn_base:+.1f}%, "
          f"RelL1(F) {100*(rF_pnm-rF_base)/rF_base:+.1f}%")
    print(f"    - Continuous kernel at sigma_lobe (box->p0.5):  RelL1(n) {100*(rn_ds-d2_ablation['box_lobe'][0])/d2_ablation['box_lobe'][0]:+.1f}%, "
          f"RelL1(F) {100*(rF_ds-d2_ablation['box_lobe'][1])/d2_ablation['box_lobe'][1]:+.1f}%")

    print("\n  (b) Propagator-Control Comparison in Suite D2 (non-stiff regime: max(dt*r) <= 0.141):")
    print(f"  {'Kernel + Rate':22s} | {'Propagator':16s} | {'RelL1(n)':9s} | {'RelL1(F)':9s} | {'L1(f_ang)':9s} | {'max|dL|':9s}")
    prop_check = {}
    for kern, rmod, kr_lbl in [("box", "nm_2pi", "box + sqrt(AB)/(2pi)"),
                               ("box", "nm_1",   "box + sqrt(AB)"),
                               ("power0.5", "lobe", "power0.5 + sigma_lobe")]:
        for prop, p_lbl in [("ds3f", "ds3f_spec_rat"), ("expl_euler", "expl_euler"),
                            ("liu25_sec5", "liu25_sec5_semi"), ("naive_impl", "naive_impl_1st")]:
            rc = solve_global_coarse_transport(L=240.0, Nz=Nz_c, Nv=20, T=660.0, cfl=0.45,
                                               mode="3f", kernel=kern, rate_model=rmod, propagator=prop)
            rn, rF, la = eval_d2(rc)
            prop_check[(kern, rmod, prop)] = (rn, rF, la, rc["max_dL"])
            print(f"  {kr_lbl:22s} | {p_lbl:16s} | {rn:9.5f} | {rF:9.5f} | {la:9.5f} | {rc['max_dL']:9.2e}")
    assert abs(rn_base - 0.0887) < 1e-3 and abs(rF_base - 0.1180) < 1e-3
    assert abs(rn_nm1  - 0.0573) < 2e-3 and abs(rF_nm1  - 0.0672) < 2e-3
    assert abs(rn_pnm  - 0.0847) < 1e-3 and abs(rF_pnm  - 0.1150) < 1e-3
    assert abs(rn_ds   - 0.0509) < 2e-3 and abs(rF_ds   - 0.0636) < 2e-3
    assert prop_check[("power0.5", "lobe", "naive_impl")][3] > 1e-5
    assert prop_check[("power0.5", "lobe", "ds3f")][3] < 1e-14
    assert prop_check[("power0.5", "lobe", "liu25_sec5")][3] < 1e-14

    # -------------------------------------------------------------------------
    # PART 7: SUITE D1 - ILLUSTRATIVE 1D SPHERICAL ANALYTIC-PROFILE SENSITIVITY
    # -------------------------------------------------------------------------
    print("\n[PART 7] SUITE D1: ILLUSTRATIVE 1D SPHERICAL FIXED-BACKGROUND TRANSPORT ON HAND-WRITTEN ANALYTIC PROFILES")
    print("  NOTE: 1.1 ms evolution on frozen hand-written analytic profiles (no coupled hydrodynamics,")
    print("        no progenitor calibration, no resolved QKE reference solution). Closure-sensitivity &")
    print("        stability/conservation diagnostic only; 3f_box is also run via ds3f_propagator.")
    sph_jobs = [("profile_A_cool_mantle", True), ("profile_A_cool_mantle", False),
                ("profile_B_hot_mantle", True),  ("profile_B_hot_mantle", False)]
    t_c0 = time.time()
    with ProcessPoolExecutor(max_workers=min(n_workers, 4)) as ex:
        sph_outs = {(prof_name, wm): res for (prof_name, wm, res) in ex.map(run_spherical_worker, sph_jobs)}
    print(f"  All 22 spherical multi-energy transport runs finished in {time.time() - t_c0:.1f}s")

    max_dL_d1 = 0.0
    for prof_name, wm in sph_jobs:
        res_d = sph_outs[(prof_name, wm)]
        Q0 = res_d["noosc"]["Qdot_B"]
        print(f"\n  --- {prof_name.upper()} (with_muons={wm}) ---")
        print(f"  {'Model':10s} | {'Qdot[B/s]':9s} | {'dQdot%':8s} | {'r_g[km]':7s} | {'t_a/t_h':7s} | {'Ye_eq':6s} | {'L_e':5s} {'L_eb':5s} {'L_mu':5s} {'L_mb':5s} {'L_tau':5s} | {'<Ee>':5s} {'<Eeb>':5s} {'<Emu>':5s} {'<Etau>':6s} | {'Cells':5s}")
        for m in ["noosc", "3sp_equip", "4sp_box", "3f_box", "ds3f"]:
            r = res_d[m]
            dQp = 100.0 * (r["Qdot_B"] - Q0) / Q0
            L, mE = r["L_B"], r["mean_E"]
            assert r["f_min"] >= -1e-15 and r["f_max"] <= 1.0 + 1e-15
            if m in ("3f_box", "ds3f"):
                max_dL_d1 = max(max_dL_d1, r["max_rel_dL_ffc"])
            print(f"  {m:10s} | {r['Qdot_B']:9.4f} | {dQp:+7.2f}% | {r['r_gain_km']:7.1f} | {r['tau_ratio']:7.3f} | "
                  f"{r['Ye_eq']:6.4f} | {L[0,0]:5.1f} {L[1,0]:5.1f} {L[0,1]:5.1f} {L[1,1]:5.1f} {L[0,2]:5.1f} | "
                  f"{mE[0,0]:5.2f} {mE[1,0]:5.2f} {mE[0,1]:5.2f} {mE[0,2]:6.2f} | {r['ffc_cells']:5d}")

    pb_m = sph_outs[("profile_B_hot_mantle", True)]
    Q0_pb = pb_m["noosc"]["Qdot_B"]
    print("\n  Profile B (with_muons=True) kernel-vs-rate sensitivity check (stiff regime dt_ffc >> tau):")
    for m, desc in [("3f_box", "box + sqrt(AB)/(2pi)"), ("box_lobe", "box + sigma_lobe"),
                    ("p05_nm2pi", "power0.5 + sqrt(AB)/(2pi)"), ("ds3f", "power0.5 + sigma_lobe")]:
        r = pb_m[m]
        print(f"    {desc:28s}: Qdot={r['Qdot_B']:.4f} B/s ({100*(r['Qdot_B']-Q0_pb)/Q0_pb:+6.2f}%), Ye_eq={r['Ye_eq']:.4f}")
    print(f"  Suite D1 stability/conservation check (3f_box & ds3f): all f in [0, 1], max rel |dL_i| across FFC steps = {max_dL_d1:.2e}")
    assert max_dL_d1 < 1e-13

    pa_m = sph_outs[("profile_A_cool_mantle", True)]
    pb_nom = sph_outs[("profile_B_hot_mantle", False)]
    assert pa_m["ds3f"]["Qdot_B"] > pa_m["noosc"]["Qdot_B"]
    assert pb_m["ds3f"]["Qdot_B"] < 0.80 * pb_m["noosc"]["Qdot_B"]
    assert pa_m["4sp_box"]["ffc_cells"] == 0 and pa_m["ds3f"]["ffc_cells"] >= 20
    assert pa_m["3sp_equip"]["Qdot_B"] > 2.5 * pa_m["ds3f"]["Qdot_B"]
    assert abs(pb_nom["4sp_box"]["Qdot_B"] - pb_nom["3f_box"]["Qdot_B"]) / pb_nom["3f_box"]["Qdot_B"] < 1e-3
    assert abs(pb_m["box_lobe"]["Qdot_B"] - pb_m["3f_box"]["Qdot_B"]) / Q0_pb < 1e-3
    assert abs(pb_m["p05_nm2pi"]["Qdot_B"] - pb_m["ds3f"]["Qdot_B"]) / Q0_pb < 1e-3
    assert abs(pb_m["ds3f"]["Qdot_B"] - pb_m["3f_box"]["Qdot_B"]) / Q0_pb > 0.015

    print("\n" + "=" * 94)
    print(f"ALL PC-006706 VERIFICATION CHECKS PASSED! Total wall-clock time: {time.time() - t_wall0:.1f}s")
    print("=" * 94)


if __name__ == "__main__":
    main()
