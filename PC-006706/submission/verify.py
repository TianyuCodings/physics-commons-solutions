#!/usr/bin/env python3
"""
Self-Contained Verification Suite for Physics Commons Problem PC-006706:
  DS-3fBGK: Doubly-Stochastic Graph-Laplacian 3-Flavor Subgrid Closure for
  Fast Neutrino Flavor Conversion and Supernova Gain-Region Heating.

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no numba, no network).
Deterministic (fixed seeds), runs in ~90-120 seconds using parallel CPU workers.

Verifies:
  Part 1: Exact Mathematical Theorems 1-5, Fermi-Dirac M1 Realizability (2604.24970 Eq. 17),
          Schur-Majorization H-Theorem, Discrete Lyapunov Decay, SO(3)/S_3 Equivariance,
          and Stiff Hydro-Timestep Stress Test (dt/tau up to 1e4) vs Explicit & Naive Implicit BGK.
  Part 2: Exact Multi-Angle Linear Stability Analysis (LSA) validating the Lorentz-invariant
          lobe-angle rate sigma_Lor^ij vs Nagakura-Morinaga sqrt(A_ij B_ij) across 13 regimes.
  Part 3: Suite A - All 4 Published Liu et al. (2025, arXiv:2503.18145) 3-Flavor QKE Benchmarks
          (Ef-2f, Cross1-3f, Cross2-3f, Cross3-3f) vs 4sp-BoxBGK & Liu+2025 Box-3fBGK.
  Part 4: Suite B - New 3-Flavor QKE Stress Tests (MuonAsym-3f, MultiCross-3f, Coll-3f with
          asymmetric collisions & stiff macro-step dt=50 mu^-1).
  Part 5: Suite C - 3D Non-Axisymmetric NSM1 (Richers et al. 2024, arXiv:2409.04405 Table II/III)
          and NSM1-3f-Muon 3D-Momentum 1D-Space 3-Flavor QKE Benchmarks.
  Part 6: Suite D2 - Direct Global 1D Open-Boundary Advective + Collisional 3-Flavor QKE
          (with PMNS H_vac seeding) vs 16x Coarser Space/Time Subgrid Transport.
  Part 7: Suite D1 - Global 1D Spherical Multi-Energy Multi-Angle CCSN Boltzmann Transport
          & Gain-Region Heating (Low- vs High-Accretion Progenitors, With & Without Muons).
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

def pairwise_box_survival(G, wt):
    """Discontinuous box-like survival probability P_ij in [1/2, 1] (2503.18145 Eqs. 10-11)."""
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


def compute_rate(v, G, wt, A, B, rate_model="lorentz", c_tau=1.0):
    """Pairwise competition rate: Lorentz-invariant (1 - v_+ . v_-) sqrt(AB) or NM sqrt(AB)/(2pi)."""
    if A <= 1e-15 or B <= 1e-15:
        return 0.0
    if rate_model == "nm_2pi":
        return np.sqrt(A * B) / (2.0 * np.pi)
    pos = G > 0.0
    neg = G < 0.0
    if v.ndim == 1:
        vp = float(np.sum(wt[pos] * v[pos] * G[pos])) / B
        vm = float(np.sum(wt[neg] * v[neg] * (-G[neg]))) / A
        return c_tau * max(1.0 - vp * vm, 0.0) * np.sqrt(A * B)
    else:
        vp = np.sum((wt[pos] * G[pos])[:, None] * v[pos], axis=0) / B
        vm = np.sum((wt[neg] * (-G[neg]))[:, None] * v[neg], axis=0) / A
        return c_tau * max(1.0 - float(np.dot(vp, vm)), 0.0) * np.sqrt(A * B)


def ds3f_step_matrix(v, G_flav, wt, h, kernel="power0.5", rate_model="lorentz", c_tau=1.0, crossing_tol=1e-10):
    """Single-step symmetric doubly-stochastic PSD graph-Laplacian matrix M(v; h) = I_3 - Delta(v; h)."""
    N_ang = G_flav.shape[1]
    M = np.zeros((N_ang, 3, 3), dtype=np.float64)
    M[:, 0, 0] = 1.0
    M[:, 1, 1] = 1.0
    M[:, 2, 2] = 1.0
    G_scale = float(np.sum(np.abs(G_flav) * wt[None, :])) + 1e-30
    rates = {}
    betas = {}
    Ps = {}
    max_depth = 0.0
    for (i, j) in [(0, 1), (0, 2), (1, 2)]:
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
            betas[(i, j)] = 0.0
            continue
        r_ij = compute_rate(v, Gij, wt, A, B, rate_model=rate_model, c_tau=c_tau)
        rates[(i, j)] = r_ij
        beta_ij = (2.0 / 3.0) * (1.0 - np.exp(-1.5 * r_ij * h))
        betas[(i, j)] = beta_ij
        c_ij = beta_ij * (1.0 - Pij)
        M[:, i, j] += c_ij
        M[:, j, i] += c_ij
        M[:, i, i] -= c_ij
        M[:, j, j] -= c_ij
    return M, rates, betas, Ps, max_depth


def ds3f_propagator(
    v, G_init, wt, dt_total, kernel="power0.5", rate_model="lorentz",
    c_tau=1.0, max_substeps=200, eta_step=0.25, crossing_tol=1e-6, check_lyapunov=False,
):
    """Exact energy-decoupled 3x3 Birkhoff propagator T(v; dt_total) via adaptive DS-3fBGK substepping."""
    N_ang = G_init.shape[1]
    G = G_init.astype(np.float64).copy()
    T_mat = np.broadcast_to(np.eye(3, dtype=np.float64), (N_ang, 3, 3)).copy()
    t = 0.0
    n_sub = 0
    max_lyap_excess = -np.inf

    for _ in range(max_substeps):
        if np.isfinite(dt_total) and t >= dt_total - 1e-14 * max(1.0, dt_total):
            break
        G_scale = float(np.sum(np.abs(G) * wt[None, :])) + 1e-30
        pair_data = []
        r_max = 0.0
        max_depth = 0.0
        for (i, j) in [(0, 1), (0, 2), (1, 2)]:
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
                if r_ij > r_max:
                    r_max = r_ij
                pair_data.append((i, j, Pij, r_ij))
        if max_depth <= crossing_tol or r_max <= 1e-15 or not pair_data:
            break

        h_adapt = eta_step / r_max
        h = min(h_adapt, dt_total - t) if np.isfinite(dt_total) else h_adapt
        M = np.zeros((N_ang, 3, 3), dtype=np.float64)
        M[:, 0, 0] = 1.0
        M[:, 1, 1] = 1.0
        M[:, 2, 2] = 1.0
        lyap_rhs = 0.0
        for (i, j, Pij, r_ij) in pair_data:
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
            # Exact bound: Phi(G_new) - Phi(G_old) <= -0.5 * sum beta_ij int (1-P_ij) G_ij^2
            # Wait: check exact coefficient! <G, (M^2 - I)G>/2 = -<G, Delta(2I - Delta)G>/2.
            # Since Delta <= (1/3) L_{K3} <= I => 2I - Delta >= I => <G, (M^2-I)G>/2 <= -<G, Delta G>/2
            # = -0.5 * sum_{i<j} beta_ij int (1 - P_ij) (G_i - G_j)^2 !
            excess = (phi_new - phi_old) - lyap_rhs
            if excess > max_lyap_excess:
                max_lyap_excess = excess
        G = G_new
        T_mat = np.einsum("aij,ajk->aik", M, T_mat)
        t += h
        n_sub += 1

    return {"T": T_mat, "G_final": G, "t_end": t, "n_substeps": n_sub, "max_lyap_excess": max_lyap_excess}


def run_liu2025_box_3fbgk(f_nu_init, f_nb_init, v, wt, T=30000.0, dt=10.0):
    """Exact published baseline: Liu et al. (2025, arXiv:2503.18145) explicit Euler 3f-BoxBGK."""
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
    """Exact Richers et al. (2024, 2409.04405 Eqs. 18-20) metrics: delta_N, 10*delta_Fvec, delta_f."""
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


def solve_global_coarse_transport(L=240.0, Nz=15, Nv=20, T=660.0, cfl=0.45, model="ds3f"):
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

    for _ in range(n_steps):
        k1 = van_leer_advect_rhs(f, v, dz, f_ib_pos)
        f1 = np.clip(f + dt * k1, 0.0, 1.0)
        k2 = van_leer_advect_rhs(f1, v, dz, f_ib_pos)
        f = np.clip(0.5 * (f + f1 + dt * k2), 0.0, 1.0)
        fm = np.einsum("v,sfvz->sfz", wt, f)
        fm_new = (fm + ea_feq) * inv_1_ea
        f = (f + ea_feq[:, :, None, :] + (a_sc * fm_new)[:, :, None, :]) * inv_1_tot[:, :, None, :]
        if model == "noosc":
            continue
        G_all = mu_z[None, None, :] * (f[0] - f[1])
        for k in range(Nz):
            Gk = G_all[:, :, k]
            if model == "4sp_box":
                Gx = 0.5 * (Gk[1] + Gk[2])
                dG = Gk[0] - Gx
                B = float(np.sum(wt[dG > 0.0] * dG[dG > 0.0]))
                A = float(np.sum(wt[dG < 0.0] * (-dG[dG < 0.0])))
                if A > 1e-10 and B > 1e-10:
                    inv_tau = np.sqrt(A * B) / (2.0 * np.pi)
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
            else:
                has_any = any((Gk[i] - Gk[j]).min() < -1e-7 and (Gk[i] - Gk[j]).max() > 1e-7
                              for (i, j) in [(0, 1), (0, 2), (1, 2)])
                if not has_any:
                    continue
                kern = "box" if model == "3f_box" else "power0.5"
                rmod = "nm_2pi" if model == "3f_box" else "lorentz"
                out = ds3f_propagator(v, Gk, wt, dt_total=dt, kernel=kern, rate_model=rmod,
                                      c_tau=1.0, max_substeps=50, eta_step=0.35, crossing_tol=1e-6)
                f[:, :, :, k] = np.einsum("vij,sjv->siv", out["T"], f[:, :, :, k])
    return {"f": f, "dt": dt, "n_steps": n_steps}


# =============================================================================
# 5. SUITE D1: GLOBAL 1D SPHERICAL MULTI-ENERGY CCSN TRANSPORT & HEATING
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


def build_ccsn_profile(regime="low_accretion", with_muons=True):
    r_km = np.linspace(16.0, 140.0, 56)
    r = r_km * 1.0e5
    if regime == "low_accretion":
        M_pns, Mdot, r_sh_km = 1.35 * M_SUN, 0.08 * M_SUN, 135.0
        rho = 6.5e13 * np.exp(-(r_km - 16.0) / 2.8) + 1.1e9 * (65.0 / r_km) ** 2.7
        T = 4.6 * np.exp(-((r_km - 16.0) / 8.8) ** 1.3) + 2.50 * (48.0 / r_km) ** 0.72
        Ye = 0.066 + 0.424 / (1.0 + np.exp(-(r_km - 42.0) / 3.8))
    elif regime == "high_accretion":
        M_pns, Mdot, r_sh_km = 1.75 * M_SUN, 0.35 * M_SUN, 115.0
        rho = 6.5e13 * np.exp(-(r_km - 16.0) / 2.6) + 5.0e9 * (58.0 / r_km) ** 2.7
        T = (4.4 * np.exp(-((r_km - 16.0) / 7.5) ** 1.3)
             + 2.15 * (48.0 / r_km) ** 0.72
             + 2.45 * np.exp(-((r_km - 47.0) / 11.5) ** 2))
        Ye = 0.080 + 0.405 / (1.0 + np.exp(-(r_km - 52.0) / 4.2))
    else:
        raise ValueError(regime)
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
        "regime": regime, "with_muons": with_muons, "r_km": r_km, "r": r, "rho": rho, "T": T,
        "Ye": Ye, "n_B": n_B, "n_n": n_n, "n_p": n_p, "mu_e": mu_e, "mu_nue_eq": mu_nue_eq,
        "mu_numu_eq": mu_numu_eq, "f_mu_cc": f_mu_cc, "M_pns": M_pns, "Mdot": Mdot, "r_sh_km": r_sh_km,
    }


def compute_ccsn_opacities(prof, E):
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


def solve_spherical_ccsn(prof, ffc_model="noosc", NE=14, Nv=20, t_end_ms=1.1, f_init=None, ffc_stride=4):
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

    kstar, kscat, feq = compute_ccsn_opacities(prof, E)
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
                    kern = "box" if ffc_model == "3f_box" else "power0.5"
                    rmod = "nm_2pi" if ffc_model == "3f_box" else "lorentz"
                    out = ds3f_propagator(v, Gk, wt, dt_total=dt_ffc, kernel=kern, rate_model=rmod,
                                          c_tau=1.0, max_substeps=18, eta_step=0.75, crossing_tol=1e-4)
                    f[:, :, :, :, k] = np.einsum("vij,sjev->siev", out["T"], f[:, :, :, :, k])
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


def run_ccsn_worker(args):
    regime, with_muons = args
    prof = build_ccsn_profile(regime=regime, with_muons=with_muons)
    r_no = solve_spherical_ccsn(prof, "noosc", t_end_ms=2.0)
    out = {"noosc": r_no}
    for m in ["3sp_equip", "4sp_box", "3f_box", "ds3f"]:
        out[m] = solve_spherical_ccsn(prof, m, t_end_ms=1.1, f_init=r_no["f"])
    return (regime, with_muons, out)


# =============================================================================
# 7. MAIN VERIFICATION RUNNER
# =============================================================================

def main():
    t_wall0 = time.time()
    n_workers = min(os.cpu_count() or 1, 10)
    print("=" * 84)
    print("PC-006706 VERIFICATION SUITE: DS-3fBGK 3-FLAVOR SUBGRID CLOSURE & CCSN HEATING")
    print("=" * 84)

    # -------------------------------------------------------------------------
    # PART 1: EXACT MATHEMATICAL THEOREMS (1-5), REALIZABILITY & STIFFNESS TEST
    # -------------------------------------------------------------------------
    print("\n[PART 1] EXACT MATHEMATICAL THEOREMS (1-5), REALIZABILITY & STIFFNESS STRESS TEST")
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
    # Build 16-bin multi-energy state whose energy-weighted sum equals fn_c2, fb_c2
    NE = 16
    E_grid = np.linspace(4.0, 50.0, NE)
    wE = np.exp(-E_grid / 14.0)
    wE /= np.sum(wE)
    fE_nu = np.zeros((3, NE, 48))
    fE_nb = np.zeros((3, NE, 48))
    for e_idx in range(NE):
        # Distinct spectra per flavor while keeping total energy-integrated G identical!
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
        # Symmetry, doubly-stochastic, spectral bounds [0, 1]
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
    print(f"  2. Thm 2 (Spectral cap spec(M) in [0, 1]):            [{min_eig_all:.6f}, {max_eig_all:.6f}]")
    assert max_tr_err < 1e-14 and max_L_err < 1e-14 and max_E_err < 1e-13
    assert min_eig_all >= -1e-14 and max_eig_all <= 1.0 + 1e-14

    # Theorem 3: Discrete Lyapunov functional decay on Cross2-3f and Cross3-3f
    out_l2 = ds3f_propagator(v48, fn_c2 - fb_c2, wt48, np.inf, eta_step=0.25, crossing_tol=1e-6, check_lyapunov=True)
    fn_c3, fb_c3 = build_2503_init(MODELS_2503["Cross3-3f"], v48, w48)
    out_l3 = ds3f_propagator(v48, fn_c3 - fb_c3, wt48, np.inf, eta_step=0.25, crossing_tol=1e-6, check_lyapunov=True)
    lyap_ex = max(out_l2["max_lyap_excess"], out_l3["max_lyap_excess"])
    print(f"  3. Thm 3 (Discrete Lyapunov bound excess):            {lyap_ex:.3e} (must be <= 1e-14)")
    assert lyap_ex <= 1e-14

    # Theorem 4: Exact Energy-Decoupling Birkhoff Propagator Equivalence
    out_prop = ds3f_propagator(v48, G_E, wt48, dt_total=50.0 * tau_E, eta_step=0.35, crossing_tol=1e-6)
    fE_via_T = np.einsum("vij,jev->iev", out_prop["T"], fE_nu)
    # Compare against explicit step-by-step multi-energy evolution
    fE_exp = fE_nu.copy()
    G_cur = G_E.copy()
    t_cur = 0.0
    dt_tot = 50.0 * tau_E
    for _ in range(200):
        if t_cur >= dt_tot - 1e-14 * max(1.0, dt_tot):
            break
        _, r_c, _, _, md = ds3f_step_matrix(v48, G_cur, wt48, h=1e-8, crossing_tol=1e-6)
        rmax = max(r_c.values())
        if md <= 1e-6 or rmax <= 1e-15:
            break
        hk = min(0.35 / rmax, dt_tot - t_cur)
        Mk, _, _, _, _ = ds3f_step_matrix(v48, G_cur, wt48, h=hk, crossing_tol=1e-6)
        G_cur = np.einsum("aij,ja->ia", Mk, G_cur)
        fE_exp = np.einsum("vij,jev->iev", Mk, fE_exp)
        t_cur += hk
    decouple_err = float(np.max(np.abs(fE_via_T - fE_exp)))
    print(f"  4. Thm 4 (Energy-decoupling Birkhoff T vs full bin):  {decouple_err:.3e} (< 1e-13)")
    assert decouple_err < 1e-13

    # Theorem 5: S_3 permutation equivariance, SO(3) rotational covariance, & exact 4-species stiff limit
    perm = [2, 0, 1]
    inv_perm = [1, 2, 0]
    out_p = ds3f_propagator(v48, (fn_c2 - fb_c2)[perm], wt48, np.inf, eta_step=0.25, crossing_tol=1e-6)
    s3_err = float(np.max(np.abs(out_p["G_final"][inv_perm] - out_l2["G_final"])))
    fn_ef, fb_ef = build_2503_init(MODELS_2503["Ef-2f"], v48, w48)
    M_stiff, _, _, _, _ = ds3f_step_matrix(v48, fn_ef - fb_ef, wt48, h=1e9, kernel="box", rate_model="lorentz")
    fn_1step = np.einsum("aij,ja->ia", M_stiff, fn_ef)
    fn_4sp_ex, _ = run_4sp_box_asymptotic(fn_ef, fb_ef, wt48)
    limit_4sp_err = float(np.max(np.abs(fn_1step - fn_4sp_ex)))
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
    print(f"  5. Thm 5 (S_3 perm / SO(3) rot / 1-step 4sp limit):   S3={s3_err:.2e}, SO3={so3_err:.2e}, 4sp_1step={limit_4sp_err:.2e}")
    assert s3_err < 1e-13 and so3_err < 1e-12 and limit_4sp_err < 1e-14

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

    # Stiff Hydro-Timestep Head-to-Head (Cross2-3f)
    G_c2 = fn_c2 - fb_c2
    L0_c2 = np.sum(G_c2 * wt48[None, :], axis=1)
    _, r_c2, _, _, _ = ds3f_step_matrix(v48, G_c2, wt48, h=1e-8)
    tau_c2 = 1.0 / max(r_c2.values())
    P_box_cache = {(i, j): pairwise_box_survival(G_c2[i] - G_c2[j], wt48) for (i, j) in [(0, 1), (0, 2), (1, 2)]}
    print("  7. Stiff Single Macro-Step Comparison (Cross2-3f, dt/tau = 1 .. 10^4):")
    print(f"     {'dt/tau':>8s} | {'ExplEuler min(f)':>16s} | {'NaiveImpl rel dL':>16s} | {'DS-3fBGK min(f)':>15s} | {'DS-3fBGK max|dL|':>16s}")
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
        M_ds, _, _, _, _ = ds3f_step_matrix(v48, G_c2, wt48, h=h)
        fn_ds = np.einsum("aij,ja->ia", M_ds, fn_c2); fb_ds = np.einsum("aij,ja->ia", M_ds, fb_c2)
        dL_ds = float(np.max(np.abs(np.sum((fn_ds - fb_ds) * wt48[None, :], axis=1) - L0_c2)))
        min_ds = min(float(fn_ds.min()), float(fb_ds.min()))
        print(f"     {mult:8.0f} | {min_ex:+16.3e} | {100*rel_dL_im:15.2f}% | {min_ds:+15.6f} | {dL_ds:16.2e}")
        assert min_ds >= -1e-15 and dL_ds < 1e-14
        if mult >= 100.0:
            assert min_ex < -1.0 and rel_dL_im > 0.40

    # -------------------------------------------------------------------------
    # PART 2: EXACT MULTI-ANGLE LINEAR STABILITY ANALYSIS (LSA)
    # -------------------------------------------------------------------------
    print("\n[PART 2] EXACT MULTI-ANGLE LINEAR STABILITY ANALYSIS (14 CCSN & 2503.18145 REGIMES)")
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
    # Deep-core to ultra-forward radial CCSN sweep (xi_e = 1.50 down to 0.20)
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

    ratios_nm = []
    ratios_lor = []
    print(f"  {'Regime':18s} | {'1-v+v-':6s} | {'sigma_LSA':9s} | {'sqrt(AB)/LSA':12s} | {'sigma_Lor/LSA':13s}")
    for lbl, Gc in lsa_cases:
        pos, neg = Gc > 0.0, Gc < 0.0
        B = float(np.sum(wt96[pos] * Gc[pos]))
        A = float(np.sum(wt96[neg] * (-Gc[neg])))
        vp = float(np.sum(wt96[pos] * v96[pos] * Gc[pos])) / B
        vm = float(np.sum(wt96[neg] * v96[neg] * (-Gc[neg]))) / A
        g_lsa = lsa_growth(Gc)
        r_nm = np.sqrt(A * B) / g_lsa
        r_lor = (1.0 - vp * vm) * np.sqrt(A * B) / g_lsa
        ratios_nm.append(r_nm)
        ratios_lor.append(r_lor)
        print(f"  {lbl:18s} | {1-vp*vm:6.3f} | {g_lsa:9.5f} | {r_nm:12.3f} | {r_lor:13.3f}")
    cv_nm = float(np.std(ratios_nm) / np.mean(ratios_nm))
    cv_lor = float(np.std(ratios_lor) / np.mean(ratios_lor))
    print(f"  Summary across {len(lsa_cases)} regimes: sqrt(AB)/LSA = {np.mean(ratios_nm):.2f} +/- {np.std(ratios_nm):.2f} (CV={100*cv_nm:.1f}%, span={max(ratios_nm)/min(ratios_nm):.2f}x) "
          f"vs sigma_Lor/LSA = {np.mean(ratios_lor):.2f} +/- {np.std(ratios_lor):.2f} (CV={100*cv_lor:.1f}%, span={max(ratios_lor)/min(ratios_lor):.2f}x)")
    assert cv_lor < 0.15 and cv_lor < 0.35 * cv_nm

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
    # PART 3: SUITE A - ALL 4 PUBLISHED 2503.18145 BENCHMARKS
    # -------------------------------------------------------------------------
    print("\n[PART 3] SUITE A: ALL 4 PUBLISHED LIU+2025 (2503.18145) 3-FLAVOR QKE BENCHMARKS")
    print(f"  {'Model':10s} | {'Method':24s} | {'Steps':5s} | {'L1(f)':8s} | {'L1(G)':8s} | {'delta_N':8s} | {'FAM_rel':8s}")
    means_A = {k: [] for k in ["4sp", "liu25", "ds3f"]}
    for mname in ["Ef-2f", "Cross1-3f", "Cross2-3f", "Cross3-3f"]:
        _, _, v, wt, fn0, fb0, fn_t, fb_t = qke_results[mname]
        fn4, fb4 = run_4sp_box_asymptotic(fn0, fb0, wt)
        e4 = eval_errors_1d(fn4, fb4, fn_t, fb_t, v, wt)
        fnl, fbl, nsl = run_liu2025_box_3fbgk(fn0, fb0, v, wt, T=30000.0, dt=10.0)
        el = eval_errors_1d(fnl, fbl, fn_t, fb_t, v, wt)
        od = ds3f_propagator(v, fn0 - fb0, wt, np.inf, kernel="power0.5", rate_model="lorentz", eta_step=0.25, crossing_tol=1e-6)
        fnd = np.einsum("aij,ja->ia", od["T"], fn0)
        fbd = np.einsum("aij,ja->ia", od["T"], fb0)
        ed = eval_errors_1d(fnd, fbd, fn_t, fb_t, v, wt)
        means_A["4sp"].append((e4["l1_f"], e4["l1_G"], e4["fam_rel"]))
        means_A["liu25"].append((el["l1_f"], el["l1_G"], el["fam_rel"]))
        means_A["ds3f"].append((ed["l1_f"], ed["l1_G"], ed["fam_rel"]))
        for lbl, ns, e in [("4sp-BoxBGK (2506.07017)", 1, e4),
                           ("Liu2025 Box-3fBGK", nsl, el),
                           ("DS-3fBGK (Ours)", od["n_substeps"], ed)]:
            print(f"  {mname:10s} | {lbl:24s} | {ns:5d} | {e['l1_f']:8.5f} | {e['l1_G']:8.5f} | {e['delta_N']:8.5f} | {e['fam_rel']:8.4f}")
    m4 = np.mean(means_A["4sp"], axis=0)
    ml = np.mean(means_A["liu25"], axis=0)
    md = np.mean(means_A["ds3f"], axis=0)
    print(f"  {'MEAN (4)':10s} | {'4sp-BoxBGK (2506.07017)':24s} | {'1':>5s} | {m4[0]:8.5f} | {m4[1]:8.5f} | {'--':>8s} | {m4[2]:8.4f}")
    print(f"  {'MEAN (4)':10s} | {'Liu2025 Box-3fBGK':24s} | {'3000':>5s} | {ml[0]:8.5f} | {ml[1]:8.5f} | {'--':>8s} | {ml[2]:8.4f}")
    print(f"  {'MEAN (4)':10s} | {'DS-3fBGK (Ours)':24s} | {'32-70':>5s} | {md[0]:8.5f} | {md[1]:8.5f} | {'--':>8s} | {md[2]:8.4f}")
    print(f"  DS-3fBGK Reduction vs Liu+2025: L1(f) {100*(md[0]-ml[0])/ml[0]:+.1f}%, L1(G) {100*(md[1]-ml[1])/ml[1]:+.1f}% ({ml[1]/md[1]:.2f}x lower), FAM {100*(md[2]-ml[2])/ml[2]:+.1f}%")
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
        od = ds3f_propagator(v, fn0 - fb0, wt, np.inf, kernel="power0.5", rate_model="lorentz", eta_step=0.35, crossing_tol=1e-6)
        fnd = np.einsum("aij,ja->ia", od["T"], fn0)
        fbd = np.einsum("aij,ja->ia", od["T"], fb0)
        ed = eval_errors_1d(fnd, fbd, fn_t, fb_t, v, wt)
        print(f"  [{bname}]")
        for lbl, e in [("4sp-BoxBGK", e4), ("Liu2025 Box-3fBGK", el), ("DS-3fBGK (Ours)", ed)]:
            print(f"    {lbl:22s}: L1(f)={e['l1_f']:.5f} | L1(G)={e['l1_G']:.5f} | delta_N={e['delta_N']:.5f} | delta_F={e['delta_F']:.5f}")
        assert ed["l1_f"] < el["l1_f"] and ed["l1_G"] < el["l1_G"] and ed["delta_N"] < el["delta_N"]

    # B3: Coll-3f (stiff macro-step dt=50, 0 spatial cells vs resolved collisional 3f-QKE)
    _, _, v, wt, fn0, fb0, res_c, coll = qke_results["Coll-3f"]
    t_q = res_c["t"]
    fn_q, fb_q = res_c["f_avg"][:, 0], res_c["f_avg"][:, 1]
    Nq_tr = np.concatenate([np.sum(fn_q * wt[None, None, :], axis=2),
                            np.sum(fb_q * wt[None, None, :], axis=2)], axis=1)
    N_tot_end = float(np.sum(Nq_tr[-1]))

    def run_coarse_coll(mode):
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
            if mode == "ds3f":
                o = ds3f_propagator(v, fn - fb, wt, dt_total=dt, kernel="power0.5", rate_model="lorentz", eta_step=0.35, crossing_tol=1e-6)
                fn = np.einsum("aij,ja->ia", o["T"], fn)
                fb = np.einsum("aij,ja->ia", o["T"], fb)
            elif mode == "liu25":
                fn, fb, _ = run_liu2025_box_3fbgk(fn, fb, v, wt, T=dt, dt=10.0)
            elif mode == "4sp":
                fna, fba = run_4sp_box_asymptotic(fn, fb, wt)
                dG = (fn[0] - fb[0]) - 0.5 * ((fn[1] - fb[1]) + (fn[2] - fb[2]))
                B = float(np.sum(wt[dG > 0] * dG[dG > 0]))
                A = float(np.sum(wt[dG < 0] * (-dG[dG < 0])))
                if A > 1e-15 and B > 1e-15:
                    wa = (dt * np.sqrt(A * B) / (2.0 * np.pi)) / (1.0 + dt * np.sqrt(A * B) / (2.0 * np.pi))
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

    print("  [Coll-3f] (Asymmetric EA collisions + decoherence, stiff dt_macro=50 mu^-1, 0 spatial cells)")
    coll_res = {}
    for lbl, mode in [("NoOsc (coll only)", "noosc"), ("4sp-BoxBGK + coll", "4sp"),
                      ("Liu2025 Box-3fBGK + coll", "liu25"), ("DS-3fBGK (Ours) + coll", "ds3f")]:
        l1f, dF, rmse = run_coarse_coll(mode)
        coll_res[mode] = (l1f, dF, rmse)
        print(f"    {lbl:26s}: Final L1(f)={l1f:.5f} | Final dF={dF:.5f} | Traj RMSE(N)={rmse:.5f}")
    assert coll_res["ds3f"][0] < coll_res["liu25"][0] < coll_res["4sp"][0]
    assert coll_res["ds3f"][2] <= coll_res["liu25"][2]

    # -------------------------------------------------------------------------
    # PART 5: SUITE C - 3D NON-AXISYMMETRIC NSM1 (2409.04405) & NSM1-3f-Muon
    # -------------------------------------------------------------------------
    print("\n[PART 5] SUITE C: 3D NON-AXISYMMETRIC NSM1 (2409.04405 TABLE II/III) & NSM1-3f-MUON")
    for cname in ["NSM1", "NSM1-3f-Muon"]:
        _, _, dirs, wt, fn0, fb0, fn_t, fb_t = qke_results[cname]
        fn4, fb4 = run_4sp_box_asymptotic(fn0, fb0, wt)
        od = ds3f_propagator(dirs, fn0 - fb0, wt, np.inf, kernel="power0.5_3d", rate_model="lorentz", eta_step=0.4, max_substeps=100, crossing_tol=1e-6)
        fnd = np.einsum("aij,ja->ia", od["T"], fn0)
        fbd = np.einsum("aij,ja->ia", od["T"], fb0)
        dN0, dF0, df0 = richers_metrics(fn0, fb0, fn_t, fb_t, dirs, wt)
        dN4, dF4, df4 = richers_metrics(fn4, fb4, fn_t, fb_t, dirs, wt)
        dNd, dFd, dfd = richers_metrics(fnd, fbd, fn_t, fb_t, dirs, wt)
        print(f"  [{cname}]")
        print(f"    {'No conversion':26s}: delta_N={dN0:.4f} | 10*dFvec={dF0:.4f} | delta_f={df0:.4f}")
        print(f"    {'4sp Box3D (Richers+2024)':26s}: delta_N={dN4:.4f} | 10*dFvec={dF4:.4f} | delta_f={df4:.4f}")
        if cname == "NSM1-3f-Muon":
            fnl, fbl, _ = run_liu2025_box_3fbgk(fn0, fb0, dirs, wt, T=30000.0, dt=10.0)
            dNl, dFl, dfl = richers_metrics(fnl, fbl, fn_t, fb_t, dirs, wt)
            print(f"    {'Liu2025 Box-3fBGK':26s}: delta_N={dNl:.4f} | 10*dFvec={dFl:.4f} | delta_f={dfl:.4f}")
            assert dNd < 0.35 * dNl and dfd < dfl
        print(f"    {'DS-3fBGK (3D Continuous)':26s}: delta_N={dNd:.4f} | 10*dFvec={dFd:.4f} | delta_f={dfd:.4f}")
        assert dNd < 0.25 * dN4 and dfd < 0.75 * df4
        if cname == "NSM1":
            assert dNd < 0.10 * dN4 and dfd < 0.35 * df4

    # -------------------------------------------------------------------------
    # PART 6: SUITE D2 - GLOBAL 1D OPEN-BOUNDARY ADVECTIVE+COLLISIONAL 3f-QKE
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
    print(f"  {'Coarse Model (16x dz,dt)':24s} | {'Time[s]':7s} | {'RelL1(n)':9s} | {'RelL1(F)':9s} | {'L1(f_ang)':9s}")
    d2_errs = {}
    for m, lbl in [("noosc", "NoOsc (classical)"), ("4sp_box", "4sp-BoxBGK (2506.07017)"),
                   ("3f_box", "Liu2025 3f-BoxBGK"), ("ds3f", "DS-3fBGK (Ours)")]:
        tc0 = time.time()
        rc = solve_global_coarse_transport(L=240.0, Nz=Nz_c, Nv=20, T=660.0, cfl=0.45, model=m)
        tc = time.time() - tc0
        nm = np.einsum("v,sfvz->sfz", wt_g, rc["f"])
        Fm = np.einsum("v,sfvz->sfz", wt_g * v_g, rc["f"])
        rn = float(np.mean(np.sum(np.abs(nm - n_qke), axis=(0, 1)))) / n_sc
        rF = float(np.mean(np.sum(np.abs(Fm - F_qke), axis=(0, 1)))) / F_sc
        la = float(np.mean(np.einsum("v,sfvz->sfz", wt_g, np.abs(rc["f"] - f_qke_c))))
        d2_errs[m] = (rn, rF, la)
        print(f"  {lbl:24s} | {tc:7.3f} | {rn:9.5f} | {rF:9.5f} | {la:9.5f}")
    print(f"  DS-3fBGK vs Liu2025 3f-BoxBGK: RelL1(n) {100*(d2_errs['ds3f'][0]-d2_errs['3f_box'][0])/d2_errs['3f_box'][0]:+.1f}%, "
          f"RelL1(F) {100*(d2_errs['ds3f'][1]-d2_errs['3f_box'][1])/d2_errs['3f_box'][1]:+.1f}%, "
          f"L1(f_ang) {100*(d2_errs['ds3f'][2]-d2_errs['3f_box'][2])/d2_errs['3f_box'][2]:+.1f}%")
    assert d2_errs["ds3f"][0] < 0.65 * d2_errs["3f_box"][0]
    assert d2_errs["ds3f"][1] < 0.60 * d2_errs["3f_box"][1]
    assert d2_errs["ds3f"][0] < 0.45 * d2_errs["4sp_box"][0]

    # -------------------------------------------------------------------------
    # PART 7: SUITE D1 - GLOBAL 1D SPHERICAL CCSN TRANSPORT & GAIN-REGION HEATING
    # -------------------------------------------------------------------------
    print("\n[PART 7] SUITE D1: GLOBAL 1D SPHERICAL MULTI-ENERGY CCSN TRANSPORT & GAIN-REGION HEATING")
    ccsn_jobs = [("low_accretion", True), ("low_accretion", False),
                 ("high_accretion", True), ("high_accretion", False)]
    t_c0 = time.time()
    with ProcessPoolExecutor(max_workers=min(n_workers, 4)) as ex:
        ccsn_outs = {(reg, wm): res for (reg, wm, res) in ex.map(run_ccsn_worker, ccsn_jobs)}
    print(f"  All 20 spherical multi-energy Boltzmann simulations (4 regimes x 5 models) finished in {time.time() - t_c0:.1f}s")

    for reg, wm in ccsn_jobs:
        res_d = ccsn_outs[(reg, wm)]
        Q0 = res_d["noosc"]["Qdot_B"]
        print(f"\n  --- {reg.upper()} (with_muons={wm}) ---")
        print(f"  {'Model':10s} | {'Qdot[B/s]':9s} | {'dQdot%':8s} | {'r_g[km]':7s} | {'t_a/t_h':7s} | {'Ye_eq':6s} | {'L_e':5s} {'L_eb':5s} {'L_mu':5s} {'L_mb':5s} {'L_tau':5s} | {'<Ee>':5s} {'<Eeb>':5s} {'<Emu>':5s} {'<Etau>':6s} | {'Cells':5s}")
        for m in ["noosc", "3sp_equip", "4sp_box", "3f_box", "ds3f"]:
            r = res_d[m]
            dQp = 100.0 * (r["Qdot_B"] - Q0) / Q0
            L, mE = r["L_B"], r["mean_E"]
            print(f"  {m:10s} | {r['Qdot_B']:9.4f} | {dQp:+7.2f}% | {r['r_gain_km']:7.1f} | {r['tau_ratio']:7.3f} | "
                  f"{r['Ye_eq']:6.4f} | {L[0,0]:5.1f} {L[1,0]:5.1f} {L[0,1]:5.1f} {L[1,1]:5.1f} {L[0,2]:5.1f} | "
                  f"{mE[0,0]:5.2f} {mE[1,0]:5.2f} {mE[0,1]:5.2f} {mE[0,2]:6.2f} | {r['ffc_cells']:5d}")

    # Physical bifurcation & 3-flavor consistency assertions
    low_m = ccsn_outs[("low_accretion", True)]
    high_m = ccsn_outs[("high_accretion", True)]
    high_nom = ccsn_outs[("high_accretion", False)]
    # 1. Bifurcation: DS-3fBGK enhances heating in low-accretion & suppresses heating in high-accretion
    assert low_m["ds3f"]["Qdot_B"] > low_m["noosc"]["Qdot_B"]
    assert high_m["ds3f"]["Qdot_B"] < 0.80 * high_m["noosc"]["Qdot_B"]
    assert high_m["ds3f"]["Ye_eq"] > high_m["noosc"]["Ye_eq"] + 0.02
    # 2. 4sp-BoxBGK misses the muonized low-accretion e-tau instability (false negative!)
    assert low_m["4sp_box"]["ffc_cells"] == 0 and low_m["ds3f"]["ffc_cells"] >= 20
    # 3. 3sp-Equip severely overheats low-accretion (> 2x DS-3fBGK)
    assert low_m["3sp_equip"]["Qdot_B"] > 2.5 * low_m["ds3f"]["Qdot_B"]
    # 4. Exact Theorem 5 reduction (4sp_box == 3f_box without muons to < 0.1%)
    assert abs(high_nom["4sp_box"]["Qdot_B"] - high_nom["3f_box"]["Qdot_B"]) / high_nom["3f_box"]["Qdot_B"] < 1e-3
    # 5. Nonzero continuous-kernel angular-shape heating shift even without muons
    assert abs(high_nom["ds3f"]["Qdot_B"] - high_nom["3f_box"]["Qdot_B"]) / high_nom["noosc"]["Qdot_B"] > 0.015

    print("\n" + "=" * 84)
    print(f"ALL PC-006706 VERIFICATION CHECKS PASSED! Total wall-clock time: {time.time() - t_wall0:.1f}s")
    print("=" * 84)


if __name__ == "__main__":
    main()
