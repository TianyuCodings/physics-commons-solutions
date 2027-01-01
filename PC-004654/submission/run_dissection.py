#!/usr/bin/env python3
"""
High-statistics matched-structure Newtonian (NVE MD) vs. Overdamped Brownian (Heun BD)
Mori-Zwanzig & Mode-Coupling Theory memory-kernel dissection for PC-004654.

Models & state points (spanning ultra-fragile -> fragile -> strong glass-formers):
  1. GCM  (rho=1.00, N=216, rc=2.95): T = 1.0e-3, 5.0e-4 (=T_m), 4.4e-4 (0.88 T_m) at k ~ 6.86
  2. WCA  (rho=0.95, N=216):          T = 1.00 at k ~ 7.01 (benchmark of arXiv:2307.03443)
  3. KALJ (rho=1.40, N=216, 2:1):     T = 1.40, 0.80 at k ~ 7.68 (benchmark of arXiv:2408.11579)
  4. NTW  (rho=1.655, N=216, 1:2):    T = 0.80, 0.45 at BOTH FSDP k ~ 5.05 and main peak k ~ 7.97
                                      (Coslovich-Pastore tetrahedral network, arXiv:0906.1684)

Key features & methodological safeguards:
  - Steepest-descent overlap removal + BAOAB NVT equilibration (GCM trajectories screened by
    global Steinhardt Q6 < 0.25 to guarantee strictly non-crystallizing equilibrium liquid states).
  - Converged small BD time steps (dt_BD = 0.02-0.025 in GCM, 5e-5 in WCA/KALJ, 2.5e-5-3e-5 in NTW),
    verifying exact t=0 sum rule M_tilde^N(0) = 2*I + M_tilde^B(0) and matched g(r), S(k) across ALL models.
  - Direct verification of exact analytical density-projection orthogonality (Request #3) for
    both R^B and R^pot on every state point.
  - Exact multi-origin FFT correlations across the full MD trajectory (resolving both inertial
    recoil and Newtonian undamped (1/2)cos(Omega t) resonance cleanly), paired with multi-origin
    short-time + log-linear full-time Heun BD trajectories reaching full alpha-relaxation at EVERY state.
  - Exact 3D q-space off-diagonal kernel M_off,or for ultrasoft GCM (zero inverse-FT Gibbs ringing,
    exact RPA limit verified!) and real-space c2'(r) off-diagonal kernel for steep-core WCA/KALJ/NTW
    (Theorem 3), plus non-orthogonalized rho*rho comparison.
  - Fine 2D-trapezoidal continuum non-self-consistent MCT^(2) kernel using unbiased split-half
    dynamical products 0.5*(F^A F^B + F^B F^A) (no artificial positivity clamp in MD, preserving
    genuine acoustic/phonon negative dips in GCM!), plus exact cubic-shell unbiased split-half c^(3)
    correction dM_c3(k, t) evaluated with actual simulated F(q, t) F(p, t) for BOTH MD and BD.

Outputs:
  data/dissection_summary.json
  data/kernels_<state_key>.npz
"""
import os
import sys
import json
import math
import time
import argparse
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
from numba import njit
from scipy.spatial import cKDTree
from scipy.special import sph_harm_y

EPS_KA = np.array([[1.0, 1.5], [1.5, 0.5]])
SIG_KA = np.array([[1.0, 0.8], [0.8, 0.88]])
EPS_NTW = np.array([[1.0, 6.0], [6.0, 1.0]])
SIG_NTW = np.array([[1.0, 0.49], [0.49, 0.85]])


# =============================================================================
# 1. Numba Fast Force, Equilibration, MD, BD, g(r), and Effective-Force Kernels
# =============================================================================

@njit(fastmath=True, cache=True)
def forces_fast(model_id, pos, sp, L, rc_gcm, eps, sig):
    N = pos.shape[0]
    F = np.zeros((N, 3))
    pe = 0.0
    halfL = 0.5 * L
    if model_id == 0:
        rc2 = rc_gcm * rc_gcm
        ex_c = math.exp(-rc2)
        fc = 2.0 * rc_gcm * ex_c
        for i in range(N - 1):
            xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
            fxi = 0.0; fyi = 0.0; fzi = 0.0
            for j in range(i + 1, N):
                dx = xi - pos[j, 0]; dy = yi - pos[j, 1]; dz = zi - pos[j, 2]
                if dx > halfL: dx -= L
                elif dx < -halfL: dx += L
                if dy > halfL: dy -= L
                elif dy < -halfL: dy += L
                if dz > halfL: dz -= L
                elif dz < -halfL: dz += L
                r2 = dx * dx + dy * dy + dz * dz
                if r2 < rc2:
                    r = math.sqrt(r2) if r2 > 1e-18 else 1e-9
                    ex = math.exp(-r2)
                    for_r = 2.0 * ex - fc / r
                    pe += ex - ex_c + fc * (r - rc_gcm)
                    fx = for_r * dx; fy = for_r * dy; fz = for_r * dz
                    fxi += fx; fyi += fy; fzi += fz
                    F[j, 0] -= fx; F[j, 1] -= fy; F[j, 2] -= fz
            F[i, 0] += fxi; F[i, 1] += fyi; F[i, 2] += fzi
    elif model_id == 1:
        rc2 = 2.0 ** (1.0 / 3.0)
        for i in range(N - 1):
            xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
            fxi = 0.0; fyi = 0.0; fzi = 0.0
            for j in range(i + 1, N):
                dx = xi - pos[j, 0]; dy = yi - pos[j, 1]; dz = zi - pos[j, 2]
                if dx > halfL: dx -= L
                elif dx < -halfL: dx += L
                if dy > halfL: dy -= L
                elif dy < -halfL: dy += L
                if dz > halfL: dz -= L
                elif dz < -halfL: dz += L
                r2 = dx * dx + dy * dy + dz * dz
                if r2 < rc2:
                    if r2 < 1e-12: r2 = 1e-12
                    ir2 = 1.0 / r2; ir6 = ir2 * ir2 * ir2
                    for_r = 24.0 * ir2 * ir6 * (2.0 * ir6 - 1.0)
                    pe += 4.0 * ir6 * (ir6 - 1.0) + 1.0
                    fx = for_r * dx; fy = for_r * dy; fz = for_r * dz
                    fxi += fx; fyi += fy; fzi += fz
                    F[j, 0] -= fx; F[j, 1] -= fy; F[j, 2] -= fz
            F[i, 0] += fxi; F[i, 1] += fyi; F[i, 2] += fzi
    elif model_id == 2:
        src2 = 1.0 / 6.25; src6 = src2 * src2 * src2
        for i in range(N - 1):
            xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
            si = sp[i]
            fxi = 0.0; fyi = 0.0; fzi = 0.0
            for j in range(i + 1, N):
                dx = xi - pos[j, 0]; dy = yi - pos[j, 1]; dz = zi - pos[j, 2]
                if dx > halfL: dx -= L
                elif dx < -halfL: dx += L
                if dy > halfL: dy -= L
                elif dy < -halfL: dy += L
                if dz > halfL: dz -= L
                elif dz < -halfL: dz += L
                r2 = dx * dx + dy * dy + dz * dz
                sj = sp[j]; s = sig[si, sj]; rc = 2.5 * s
                if r2 < rc * rc:
                    if r2 < 1e-12: r2 = 1e-12
                    r = math.sqrt(r2); e = eps[si, sj]
                    sr2 = (s * s) / r2; sr6 = sr2 * sr2 * sr2
                    u_c = 4.0 * e * src6 * (src6 - 1.0)
                    du_c = -24.0 * e / rc * src6 * (2.0 * src6 - 1.0)
                    for_r = 24.0 * e / r2 * sr6 * (2.0 * sr6 - 1.0) + du_c / r
                    pe += 4.0 * e * sr6 * (sr6 - 1.0) - u_c - (r - rc) * du_c
                    fx = for_r * dx; fy = for_r * dy; fz = for_r * dz
                    fxi += fx; fyi += fy; fzi += fz
                    F[j, 0] -= fx; F[j, 1] -= fy; F[j, 2] -= fz
            F[i, 0] += fxi; F[i, 1] += fyi; F[i, 2] += fzi
    else:
        src2 = 1.0 / (2.2 * 2.2); src6 = src2 * src2 * src2; src12 = src6 * src6
        for i in range(N - 1):
            xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
            si = sp[i]
            fxi = 0.0; fyi = 0.0; fzi = 0.0
            for j in range(i + 1, N):
                dx = xi - pos[j, 0]; dy = yi - pos[j, 1]; dz = zi - pos[j, 2]
                if dx > halfL: dx -= L
                elif dx < -halfL: dx += L
                if dy > halfL: dy -= L
                elif dy < -halfL: dy += L
                if dz > halfL: dz -= L
                elif dz < -halfL: dz += L
                r2 = dx * dx + dy * dy + dz * dz
                sj = sp[j]; s = sig[si, sj]; rc = 2.2 * s
                if r2 < rc * rc:
                    if r2 < 1e-12: r2 = 1e-12
                    r = math.sqrt(r2); e = eps[si, sj]
                    sr2 = (s * s) / r2; sr6 = sr2 * sr2 * sr2; sr12 = sr6 * sr6
                    if si == sj:
                        u_c = 4.0 * e * src12; f_c = 48.0 * e * src12 / rc
                        for_r = 48.0 * e * sr12 / r2 - f_c / r
                        pe += 4.0 * e * sr12 - u_c + (r - rc) * f_c
                    else:
                        u_c = 4.0 * e * (src12 - src6); f_c = 24.0 * e * (2.0 * src12 - src6) / rc
                        for_r = 24.0 * e * (2.0 * sr12 - sr6) / r2 - f_c / r
                        pe += 4.0 * e * (sr12 - sr6) - u_c + (r - rc) * f_c
                    fx = for_r * dx; fy = for_r * dy; fz = for_r * dz
                    fxi += fx; fyi += fy; fzi += fz
                    F[j, 0] -= fx; F[j, 1] -= fy; F[j, 2] -= fz
            F[i, 0] += fxi; F[i, 1] += fyi; F[i, 2] += fzi
    return F, pe


@njit(fastmath=True, cache=True)
def compute_gr_numba(snaps, sp, Ns, L, r_max, n_bins):
    """2000x faster Numba pair histogram for g^{ab}(r)."""
    n_sn, N, _ = snaps.shape
    counts = np.zeros((Ns, Ns, n_bins), dtype=np.float64)
    halfL = 0.5 * L
    r_max2 = r_max * r_max
    inv_dr = n_bins / r_max
    for s in range(n_sn):
        for i in range(N - 1):
            xi, yi, zi = snaps[s, i, 0], snaps[s, i, 1], snaps[s, i, 2]
            si = sp[i]
            for j in range(i + 1, N):
                dx = xi - snaps[s, j, 0]; dy = yi - snaps[s, j, 1]; dz = zi - snaps[s, j, 2]
                if dx > halfL: dx -= L
                elif dx < -halfL: dx += L
                if dy > halfL: dy -= L
                elif dy < -halfL: dy += L
                if dz > halfL: dz -= L
                elif dz < -halfL: dz += L
                r2 = dx * dx + dy * dy + dz * dz
                if r2 < r_max2:
                    b = int(math.sqrt(r2) * inv_dr)
                    if b < n_bins:
                        sj = sp[j]
                        if si == sj:
                            counts[si, si, b] += 2.0
                        else:
                            counts[si, sj, b] += 1.0
                            counts[sj, si, b] += 1.0
    return counts


@njit(fastmath=True, cache=True)
def equil_baoab_snaps(model_id, pos, vel, sp, masses, L, rc_gcm, eps, sig, T, dt, n_eq, n_stat, n_snaps, gamma, seed):
    np.random.seed(seed)
    N = pos.shape[0]
    if model_id != 0:
        for _ in range(120):
            F, _ = forces_fast(model_id, pos, sp, L, rc_gcm, eps, sig)
            maxf = 0.0
            for i in range(N):
                fm = math.sqrt(F[i, 0]**2 + F[i, 1]**2 + F[i, 2]**2)
                if fm > maxf: maxf = fm
            if maxf < 1e-6:
                break
            sc = min(0.02 / maxf, 1e-3)
            for i in range(N):
                for d in range(3):
                    pos[i, d] = (pos[i, d] + sc * F[i, d]) % L

    c1 = math.exp(-gamma * dt)
    c2 = math.sqrt(max(0.0, 1.0 - c1 * c1))
    F, _ = forces_fast(model_id, pos, sp, L, rc_gcm, eps, sig)
    n_hot = n_eq // 5 if model_id != 0 else n_eq // 7
    T_hot = max(2.2 * T, 2.0) if model_id != 0 else 2.5 * T
    snaps = np.empty((n_snaps, N, 3))
    stride = max(1, n_stat // n_snaps)
    out = 0
    for step in range(n_eq + n_stat):
        T_use = T_hot if step < n_hot else T
        for i in range(N):
            invm = 1.0 / masses[i]
            sv = c2 * math.sqrt(T_use * invm)
            for d in range(3):
                vel[i, d] += 0.5 * dt * F[i, d] * invm
                pos[i, d] += 0.5 * dt * vel[i, d]
                vel[i, d] = c1 * vel[i, d] + sv * np.random.normal()
                pos[i, d] = (pos[i, d] + 0.5 * dt * vel[i, d]) % L
        F, _ = forces_fast(model_id, pos, sp, L, rc_gcm, eps, sig)
        for i in range(N):
            invm = 1.0 / masses[i]
            for d in range(3):
                vel[i, d] += 0.5 * dt * F[i, d] * invm
        if step >= n_eq and (step - n_eq) % stride == 0 and out < n_snaps:
            snaps[out] = pos
            out += 1

    mtot = 0.0; px = 0.0; py = 0.0; pz = 0.0
    for i in range(N):
        m = masses[i]; mtot += m
        px += m * vel[i, 0]; py += m * vel[i, 1]; pz += m * vel[i, 2]
    px /= mtot; py /= mtot; pz /= mtot
    ke = 0.0
    for i in range(N):
        vel[i, 0] -= px; vel[i, 1] -= py; vel[i, 2] -= pz
        ke += 0.5 * masses[i] * (vel[i, 0]**2 + vel[i, 1]**2 + vel[i, 2]**2)
    T_cur = 2.0 * ke / (3.0 * (N - 1))
    sc_v = math.sqrt(T / max(T_cur, 1e-18))
    for i in range(N):
        for d in range(3):
            vel[i, d] *= sc_v
    return pos, vel, snaps


@njit(fastmath=True, cache=True)
def run_nve_saved(model_id, pos, vel, sp, masses, L, rc_gcm, eps, sig, dt, save_steps):
    N = pos.shape[0]
    n_out = len(save_steps)
    nsteps = int(save_steps[-1])
    t_pos = np.empty((n_out, N, 3))
    t_vel = np.empty((n_out, N, 3))
    t_F = np.empty((n_out, N, 3))
    t_E = np.empty(n_out)
    t_PE = np.empty(n_out)
    t_T = np.empty(n_out)
    F, pe = forces_fast(model_id, pos, sp, L, rc_gcm, eps, sig)
    out = 0
    for step in range(nsteps + 1):
        if out < n_out and step == save_steps[out]:
            ke = 0.0
            for i in range(N):
                ke += 0.5 * masses[i] * (vel[i, 0]**2 + vel[i, 1]**2 + vel[i, 2]**2)
            t_pos[out] = pos; t_vel[out] = vel; t_F[out] = F
            t_E[out] = ke + pe; t_PE[out] = pe; t_T[out] = 2.0 * ke / (3.0 * (N - 1))
            out += 1
        if step == nsteps:
            break
        for i in range(N):
            invm = 1.0 / masses[i]
            for d in range(3):
                vel[i, d] += 0.5 * dt * F[i, d] * invm
                pos[i, d] = (pos[i, d] + dt * vel[i, d]) % L
        F, pe = forces_fast(model_id, pos, sp, L, rc_gcm, eps, sig)
        for i in range(N):
            invm = 1.0 / masses[i]
            for d in range(3):
                vel[i, d] += 0.5 * dt * F[i, d] * invm
    return t_pos, t_vel, t_F, t_E, t_PE, t_T


@njit(fastmath=True, cache=True)
def run_bd_heun_saved(model_id, pos, sp, zetas, L, rc_gcm, eps, sig, T, dt, save_steps, seed):
    np.random.seed(seed)
    N = pos.shape[0]
    n_out = len(save_steps)
    nsteps = int(save_steps[-1])
    t_pos = np.empty((n_out, N, 3))
    t_F = np.empty((n_out, N, 3))
    F, _ = forces_fast(model_id, pos, sp, L, rc_gcm, eps, sig)
    xi = np.empty((N, 3))
    pos_p = np.empty((N, 3))
    out = 0
    for step in range(nsteps + 1):
        if out < n_out and step == save_steps[out]:
            t_pos[out] = pos; t_F[out] = F
            out += 1
        if step == nsteps:
            break
        for i in range(N):
            invz = 1.0 / zetas[i]
            s2 = math.sqrt(2.0 * T * invz * dt)
            mdt = dt * invz
            for d in range(3):
                r = s2 * np.random.normal()
                xi[i, d] = r
                pos_p[i, d] = (pos[i, d] + mdt * F[i, d] + r) % L
        Fp, _ = forces_fast(model_id, pos_p, sp, L, rc_gcm, eps, sig)
        for i in range(N):
            hmdt = 0.5 * dt / zetas[i]
            for d in range(3):
                pos[i, d] = (pos[i, d] + hmdt * (F[i, d] + Fp[i, d]) + xi[i, d]) % L
        F, _ = forces_fast(model_id, pos, sp, L, rc_gcm, eps, sig)
    return t_pos, t_F


@njit(fastmath=True, cache=True)
def eval_feff_c2(pos, sp, L, T, r_grid, c2p_table):
    N = pos.shape[0]
    F_eff = np.zeros((N, 3))
    halfL = 0.5 * L
    r0 = r_grid[0]; dr = r_grid[1] - r_grid[0]
    n_r = len(r_grid); r_max2 = r_grid[n_r - 1] ** 2
    for i in range(N - 1):
        xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
        si = sp[i]
        fxi = 0.0; fyi = 0.0; fzi = 0.0
        for j in range(i + 1, N):
            dx = xi - pos[j, 0]; dy = yi - pos[j, 1]; dz = zi - pos[j, 2]
            if dx > halfL: dx -= L
            elif dx < -halfL: dx += L
            if dy > halfL: dy -= L
            elif dy < -halfL: dy += L
            if dz > halfL: dz -= L
            elif dz < -halfL: dz += L
            r2 = dx * dx + dy * dy + dz * dz
            if r2 > 1e-12 and r2 < r_max2:
                r = math.sqrt(r2); sj = sp[j]
                u = (r - r0) / dr
                idx = int(math.floor(u))
                if idx < 0: val = c2p_table[si, sj, 0]
                elif idx >= n_r - 1: val = c2p_table[si, sj, n_r - 1]
                else:
                    frac = u - idx
                    val = (1.0 - frac) * c2p_table[si, sj, idx] + frac * c2p_table[si, sj, idx + 1]
                for_r = T * val / r
                fx = for_r * dx; fy = for_r * dy; fz = for_r * dz
                fxi += fx; fyi += fy; fzi += fz
                F_eff[j, 0] -= fx; F_eff[j, 1] -= fy; F_eff[j, 2] -= fz
        F_eff[i, 0] += fxi; F_eff[i, 1] += fyi; F_eff[i, 2] += fzi
    return F_eff


# =============================================================================
# 2. Volterra & GLE Matrix Solvers (Pure NumPy/SciPy)
# =============================================================================

def cum_trapz_mat(t, A):
    out = np.zeros_like(A, dtype=np.float64)
    dt = (t[1:] - t[:-1])[:, None, None]
    out[1:] = np.cumsum(0.5 * dt * (A[1:] + A[:-1]), axis=0)
    return out


def interp_mat_vec(u_arr, t, A):
    Ns = A.shape[1]
    out = np.empty((len(u_arr), Ns, Ns), dtype=np.float64)
    for a in range(Ns):
        for b in range(Ns):
            out[:, a, b] = np.interp(u_arr, t, A[:, a, b])
    return out


def solve_volterra_matrix(t, F_in, W_in, sign):
    n, Ns, _ = F_in.shape
    IW = cum_trapz_mat(t, W_in)
    IM = np.zeros_like(F_in)
    M = np.zeros_like(F_in); M[0] = F_in[0]
    eye = np.eye(Ns)
    t_mid = 0.5 * (t[:-1] + t[1:])
    for i in range(1, n):
        ti = t[i]
        m = max(0, min(int(np.searchsorted(t[:i], 0.5 * ti, side="right")) - 1, i - 1))
        S = np.zeros((Ns, Ns))
        if m > 0:
            Wm = interp_mat_vec(ti - t_mid[:m], t, W_in)
            S += np.einsum("tab,tbc->ac", IM[1:m + 1] - IM[:m], Wm)
        if i - 1 > m:
            dIW = interp_mat_vec(ti - t[m:i - 1], t, IW) - interp_mat_vec(ti - t[m + 1:i], t, IW)
            S += np.einsum("tab,tbc->ac", 0.5 * (M[m:i - 1] + M[m + 1:i]), dIW)
        dt = ti - t[i - 1]
        dIW_last = interp_mat_vec(np.array([dt]), t, IW)[0]
        S += 0.5 * (M[i - 1] @ dIW_last)
        A = eye - sign * 0.5 * dIW_last
        M[i] = (F_in[i] + sign * S) @ np.linalg.inv(A)
        IM[i] = IM[i - 1] + 0.5 * dt * (M[i - 1] + M[i])
    return M


def solve_gle_brownian_matrix(t, K, S0, H):
    n, Ns, _ = K.shape
    Gamma = H @ np.linalg.inv(S0)
    IK = cum_trapz_mat(t, K)
    IF = np.zeros((n, Ns, Ns))
    F = np.zeros((n, Ns, Ns)); F[0] = S0
    eye = np.eye(Ns)
    t_mid = 0.5 * (t[:-1] + t[1:])
    for i in range(1, n):
        ti = t[i]
        m = max(0, min(int(np.searchsorted(t[:i], 0.5 * ti, side="right")) - 1, i - 1))
        conv = np.zeros((Ns, Ns))
        if m > 0:
            Km = interp_mat_vec(ti - t_mid[:m], t, K)
            conv += np.einsum("tab,tbc->ac", Km, IF[1:m + 1] - IF[:m])
        if i - 1 > m:
            dIK = interp_mat_vec(ti - t[m:i - 1], t, IK) - interp_mat_vec(ti - t[m + 1:i], t, IK)
            conv += np.einsum("tab,tbc->ac", dIK, 0.5 * (F[m:i - 1] + F[m + 1:i]))
        dt = ti - t[i - 1]
        dIK_last = interp_mat_vec(np.array([dt]), t, IK)[0]
        lhs = eye + 0.5 * dt * Gamma + 0.5 * dIK_last
        rhs = (eye + IK[i]) @ S0 - Gamma @ (IF[i - 1] + 0.5 * dt * F[i - 1]) - conv - 0.5 * (dIK_last @ F[i - 1])
        F[i] = np.linalg.solve(lhs, rhs)
        IF[i] = IF[i - 1] + 0.5 * dt * (F[i - 1] + F[i])
    return F


def solve_gle_newtonian_matrix(t, M, S0, Omega2):
    n, Ns, _ = M.shape
    IM = cum_trapz_mat(t, M)
    IF = np.zeros((n, Ns, Ns))
    F = np.zeros((n, Ns, Ns)); Fp = np.zeros((n, Ns, Ns))
    F[0] = S0
    eye = np.eye(Ns)
    t_mid = 0.5 * (t[:-1] + t[1:])
    for i in range(1, n):
        ti = t[i]
        m = max(0, min(int(np.searchsorted(t[:i], 0.5 * ti, side="right")) - 1, i - 1))
        conv = np.zeros((Ns, Ns))
        if m > 0:
            Mm = interp_mat_vec(ti - t_mid[:m], t, M)
            conv += np.einsum("tab,tbc->ac", Mm, IF[1:m + 1] - IF[:m])
        if i - 1 > m:
            dIM = interp_mat_vec(ti - t[m:i - 1], t, IM) - interp_mat_vec(ti - t[m + 1:i], t, IM)
            conv += np.einsum("tab,tbc->ac", dIM, 0.5 * (F[m:i - 1] + F[m + 1:i]))
        dt = ti - t[i - 1]
        dIM_last = interp_mat_vec(np.array([dt]), t, IM)[0]
        C = 0.5 * dt * Omega2 + 0.5 * dIM_last
        lhs = (2.0 / dt) * eye + C
        rhs = ((2.0 / dt) * eye - C) @ F[i - 1] + Fp[i - 1] + IM[i] @ S0 - Omega2 @ IF[i - 1] - conv
        F[i] = np.linalg.solve(lhs, rhs)
        Fp[i] = (2.0 / dt) * (F[i] - F[i - 1]) - Fp[i - 1]
        IF[i] = IF[i - 1] + 0.5 * dt * (F[i - 1] + F[i])
    return F


def solve_gle_newtonian_refined(t_in, M_in, S0, Omega2, t_max=None, preserve_short=True, max_unif=2400):
    ev = np.linalg.eigvals(Omega2)
    om_max = float(np.sqrt(max(float(np.max(np.real(ev))), 1e-12)))
    tmax = float(t_in[-1]) if t_max is None else float(t_max)
    dt_target = min(0.10 / om_max, tmax / 280.0)
    n_pts = int(min(max_unif, max(320, math.ceil(tmax / dt_target) + 1)))
    if tmax / n_pts > 0.18 / om_max:
        t_split = min(tmax, 22.0 / om_max)
        t_fine = np.unique(np.concatenate([
            np.linspace(0.0, t_split, 421),
            np.geomspace(t_split, tmax, 500)
        ]))
    else:
        t_fine = np.linspace(0.0, tmax, n_pts)
    if preserve_short:
        # Preserve native short-time points so sharp initial recoil spikes are never undersampled
        t_short_in = t_in[t_in <= min(tmax, float(t_in[min(len(t_in) - 1, 70)]))]
        t_fine = np.unique(np.concatenate([t_short_in, t_fine]))
    M_fine = interp_mat_vec(t_fine, t_in, M_in)
    if tmax > t_in[-1]:
        M_fine[t_fine > t_in[-1]] = 0.0
    F_fine = solve_gle_newtonian_matrix(t_fine, M_fine, S0, Omega2)
    return t_fine, F_fine


def get_tau_e(t, phi):
    target = math.exp(-1.0)
    for i in range(len(phi) - 1):
        if phi[i] >= target > phi[i + 1]:
            return float(t[i] + (t[i + 1] - t[i]) * (phi[i] - target) / (phi[i] - phi[i + 1]))
    if 0.0 < phi[-1] < 0.55:
        i0 = max(0, len(phi) - max(5, len(phi) // 10))
        if phi[i0] > phi[-1] > 0.0:
            rate = math.log(phi[i0] / phi[-1]) / max(t[-1] - t[i0], 1e-12)
            if rate > 0:
                return float(t[-1] + math.log(phi[-1] / target) / rate)
    return float("nan")


# =============================================================================
# 3. Fast Static Structure & Wavevector Helpers
# =============================================================================

def compute_q6(pos, L, r_cut=1.45):
    pairs = cKDTree(pos % L, boxsize=L).query_pairs(r_cut, output_type="ndarray")
    if len(pairs) == 0:
        return 0.0
    dr = pos[pairs[:, 0]] - pos[pairs[:, 1]]
    dr -= L * np.rint(dr / L)
    dr = np.vstack([dr, -dr])
    r = np.linalg.norm(dr, axis=1)
    th = np.arccos(np.clip(dr[:, 2] / np.maximum(r, 1e-12), -1.0, 1.0))
    ph = np.arctan2(dr[:, 1], dr[:, 0])
    s = sum(abs(np.mean(sph_harm_y(6, m, th, ph))) ** 2 for m in range(-6, 7))
    return math.sqrt(4.0 * math.pi / 13.0 * s)


def get_k_shell(L, k_target, dk=0.40, max_vecs=30):
    n_max = int(math.ceil((k_target + dk) * L / (2.0 * math.pi))) + 1
    vecs = []
    for nx in range(-n_max, n_max + 1):
        for ny in range(-n_max, n_max + 1):
            for nz in range(0, n_max + 1):
                if nz == 0 and (ny < 0 or (ny == 0 and nx <= 0)):
                    continue
                km = (2.0 * math.pi / L) * math.sqrt(nx * nx + ny * ny + nz * nz)
                if abs(km - k_target) <= dk:
                    vecs.append((nx, ny, nz, km))
    vecs.sort(key=lambda v: abs(v[3] - k_target))
    vecs = vecs[:max_vecs]
    arr = np.array([[v[0], v[1], v[2]] for v in vecs], dtype=np.float64) * (2.0 * math.pi / L)
    kmags = np.array([v[3] for v in vecs], dtype=np.float64)
    return arr, kmags


def build_q_shells(L, q_centers, dq=0.35, max_per_shell=20):
    n_max = int(math.ceil((q_centers[-1] + dq) * L / (2.0 * math.pi))) + 1
    n1 = np.arange(-n_max, n_max + 1)
    gx, gy, gz = np.meshgrid(n1, n1, n1, indexing="ij")
    all_v = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=1)
    keep = (all_v[:, 2] > 0) | ((all_v[:, 2] == 0) & ((all_v[:, 1] > 0) | ((all_v[:, 1] == 0) & (all_v[:, 0] > 0))))
    all_v = all_v[keep] * (2.0 * math.pi / L)
    mags = np.linalg.norm(all_v, axis=1)
    shells = []
    for qc in q_centers:
        idx = np.where(np.abs(mags - qc) <= dq)[0]
        if len(idx) == 0:
            idx = np.array([int(np.argmin(np.abs(mags - qc)))])
        elif len(idx) > max_per_shell:
            order = np.argsort(np.abs(mags[idx] - qc))[:max_per_shell]
            idx = idx[order]
        shells.append(all_v[idx])
    return shells


def bare_minus_beta_uprime(model_id, r, a, b, T, rc_gcm, eps, sig):
    out = np.zeros_like(r, dtype=np.float64)
    if model_id == 0:
        m = (r > 1e-8) & (r < rc_gcm)
        rm = r[m]; ex_c = math.exp(-rc_gcm * rc_gcm)
        out[m] = (2.0 * rm * np.exp(-rm * rm) - 2.0 * rc_gcm * ex_c) / T
    elif model_id == 1:
        rc = 2.0 ** (1.0 / 6.0)
        m = (r > 1e-8) & (r < rc)
        rm = r[m]; ir = 1.0 / rm
        out[m] = (24.0 * ir**7 * (2.0 * ir**6 - 1.0)) / T
    elif model_id == 2:
        s = sig[a, b]; e = eps[a, b]; rc = 2.5 * s
        m = (r > 1e-8) & (r < rc)
        rm = r[m]; sr = s / rm; sr6 = sr**6; src6 = (1.0 / 2.5)**6
        du_c = -24.0 * e / rc * src6 * (2.0 * src6 - 1.0)
        out[m] = (24.0 * e / rm * sr6 * (2.0 * sr6 - 1.0) + du_c) / T
    else:
        s = sig[a, b]; e = eps[a, b]; rc = 2.2 * s
        m = (r > 1e-8) & (r < rc)
        rm = r[m]; sr = s / rm; sr6 = sr**6; sr12 = sr6 * sr6
        src6 = (1.0 / 2.2)**6; src12 = src6 * src6
        if a == b:
            f_c = 48.0 * e * src12 / rc
            out[m] = (48.0 * e * sr12 / rm - f_c) / T
        else:
            f_c = 24.0 * e * (2.0 * src12 - src6) / rc
            out[m] = (24.0 * e * (2.0 * sr12 - sr6) / rm - f_c) / T
    return out


def compute_static_structure(snaps_arr, sp, Ns, rho, L, mid=1):
    """Ultra-fast Numba g(r) + separable 1D-exp direct S(k) + FT splice + smooth low-q."""
    n_sn, N, _ = snaps_arr.shape
    n_sp = np.array([int(np.sum(sp == a)) for a in range(Ns)], dtype=np.float64)
    x = n_sp / N
    r_max = 0.49 * L
    n_bins = 280
    edges = np.linspace(0.0, r_max, n_bins + 1)
    r_grid = 0.5 * (edges[:-1] + edges[1:])
    dr_bin = edges[1] - edges[0]
    counts = compute_gr_numba(snaps_arr, sp, Ns, L, r_max, n_bins)
    shell_vol = (4.0 * math.pi / 3.0) * (edges[1:]**3 - edges[:-1]**3)
    g_ab = np.zeros((Ns, Ns, n_bins), dtype=np.float64)
    for a in range(Ns):
        for b in range(Ns):
            ideal = n_sn * n_sp[a] * (rho * x[b]) * shell_vol
            g_ab[a, b] = counts[a, b] / np.maximum(ideal, 1e-12)

    n_k_grid = 800
    k_grid = np.linspace(0.05, 100.0, n_k_grid)
    S_ft = np.zeros((n_k_grid, Ns, Ns), dtype=np.float64)
    win = np.where(r_grid < 0.85 * r_max, 1.0,
                   0.5 * (1.0 + np.cos(math.pi * (r_grid - 0.85 * r_max) / (0.15 * r_max))))
    sinc_kr = np.sin(np.outer(k_grid, r_grid)) / np.outer(k_grid, r_grid)
    for a in range(Ns):
        for b in range(Ns):
            h_ab = (g_ab[a, b] - 1.0) * win
            integ = 4.0 * math.pi * rho * math.sqrt(x[a] * x[b]) * (sinc_kr @ (r_grid * r_grid * h_ab)) * dr_bin
            S_ft[:, a, b] = (x[a] if a == b else 0.0) + math.sqrt(x[a] * x[b]) * integ

    # Fast separable 1D-exp direct k-space S(k) up to k=14.5 on up to 240 snapshots!
    n_max = int(math.ceil(14.5 * L / (2.0 * math.pi)))
    n1 = np.arange(-n_max, n_max + 1)
    gx, gy, gz = np.meshgrid(n1, n1, n1, indexing="ij")
    iv_all = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=1)
    kv_all = iv_all * (2.0 * math.pi / L)
    km_all = np.linalg.norm(kv_all, axis=1)
    keep = (km_all > 0.1) & (km_all <= 14.5) & (iv_all[:, 2] >= 0)
    iv_all = iv_all[keep]; kv_all = kv_all[keep]; km_all = km_all[keep]
    if len(km_all) > 1600:
        idx_sub = np.linspace(0, len(km_all) - 1, 1600, dtype=int)
        iv_all = iv_all[idx_sub]; kv_all = kv_all[idx_sub]; km_all = km_all[idx_sub]

    step_s = max(1, n_sn // 240)
    sn_sub = snaps_arr[::step_s]
    S_dir_k = np.zeros((len(km_all), Ns, Ns), dtype=np.float64)
    m_sp = [np.where(sp == a)[0] for a in range(Ns)]
    nr = np.arange(-n_max, n_max + 1)
    ix, iy, iz = iv_all[:, 0] + n_max, iv_all[:, 1] + n_max, iv_all[:, 2] + n_max
    for pos in sn_sub:
        ang = (2.0 * math.pi / L) * pos
        ex = np.exp(1j * np.outer(nr, ang[:, 0]))
        ey = np.exp(1j * np.outer(nr, ang[:, 1]))
        ez = np.exp(1j * np.outer(nr, ang[:, 2]))
        rh = np.zeros((Ns, len(km_all)), dtype=np.complex128)
        for a in range(Ns):
            ia = m_sp[a]
            rh[a] = np.sum(ex[ix][:, ia] * ey[iy][:, ia] * ez[iz][:, ia], axis=1)
        S_dir_k += np.real(np.einsum("ak,bk->kab", rh, np.conj(rh))) / N
    S_dir_k /= len(sn_sub)

    S_grid = S_ft.copy()
    dk_bin = 0.25
    valid_direct = []
    for ik, kv in enumerate(k_grid):
        if kv <= 13.5:
            m = np.abs(km_all - kv) <= dk_bin
            if np.sum(m) >= 3:
                Sd = np.mean(S_dir_k[m], axis=0)
                valid_direct.append((ik, Sd))
                if kv <= 11.5:
                    S_grid[ik] = Sd
                else:
                    w = (kv - 11.5) / 2.0
                    S_grid[ik] = (1.0 - w) * Sd + w * S_ft[ik]
    if valid_direct:
        first_ik, first_Sd = valid_direct[0]
        for ik in range(first_ik):
            S_grid[ik] = first_Sd
        for idx_v in range(len(valid_direct) - 1):
            i0, s0 = valid_direct[idx_v]; i1, s1 = valid_direct[idx_v + 1]
            if i1 > i0 + 1:
                for ik in range(i0 + 1, i1):
                    w = (ik - i0) / (i1 - i0)
                    S_grid[ik] = (1.0 - w) * s0 + w * s1

    c2_k = np.zeros_like(S_grid)
    X_inv = np.diag(1.0 / x)
    ev_floor = 1.0e-5 * float(np.min(x))
    for ik in range(n_k_grid):
        Sm = 0.5 * (S_grid[ik] + S_grid[ik].T)
        ev, evec = np.linalg.eigh(Sm)
        ev = np.maximum(ev, ev_floor)
        S_grid[ik] = evec @ np.diag(ev) @ evec.T
        S_inv = evec @ np.diag(1.0 / ev) @ evec.T
        c2_k[ik] = (X_inv - S_inv) / rho

    # For ultrasoft GCM, extrapolate c2(k) below k_min_box smoothly via Gaussian RPA form
    # c2(k) = c2(k_ref) * exp(-(k^2 - k_ref^2)/4) -> avoids flat step discontinuity & Gibbs ringing!
    if mid == 0:
        q_ref = max(1.25, 2.0 * math.pi / L + 0.15)
        c2_ref = float(np.interp(q_ref, k_grid, c2_k[:, 0, 0]))
        m_low = k_grid < q_ref
        c2_k[m_low, 0, 0] = c2_ref * np.exp(-0.25 * (k_grid[m_low]**2 - q_ref**2))
        S_grid[m_low, 0, 0] = 1.0 / (1.0 - rho * c2_k[m_low, 0, 0])

    dk_g = k_grid[1] - k_grid[0]
    k_damp = np.where(k_grid > 75.0, 0.5 * (1.0 + np.cos(math.pi * (k_grid - 75.0) / 25.0)), 1.0)
    r_c2 = np.linspace(0.04, r_max, 280)
    kr = np.outer(r_c2, k_grid)
    ker_p = (kr * np.cos(kr) - np.sin(kr)) / np.maximum(r_c2[:, None]**2, 1e-12) * k_grid[None, :] * k_damp[None, :]
    c2p_table = np.zeros((Ns, Ns, len(r_c2)), dtype=np.float64)
    for a in range(Ns):
        for b in range(a, Ns):
            c2p = (1.0 / (2.0 * math.pi * math.pi)) * (ker_p @ c2_k[:, a, b]) * dk_g
            c2p_table[a, b] = c2p; c2p_table[b, a] = c2p
    return r_grid, g_ab, k_grid, S_grid, c2_k, r_c2, c2p_table


# =============================================================================
# 4. Workers: Pass-1 (MD & BD Trajectories) and Pass-2 (Off-Diagonal Modes)
# =============================================================================

def eval_target_modes(pos, vel, F, sp, Ns, masses_sp, T, kvecs, kmags):
    nk = kvecs.shape[0]
    phases = np.exp(1j * (kvecs @ pos.T))
    khat = kvecs / kmags[:, None]
    rho = np.zeros((Ns, nk), dtype=np.complex128)
    hpot = np.zeros((Ns, nk), dtype=np.complex128)
    jL = np.zeros((Ns, nk), dtype=np.complex128) if vel is not None else None
    Rkin = np.zeros((Ns, nk), dtype=np.complex128) if vel is not None else None
    for a in range(Ns):
        am = (sp == a); pa = phases[:, am]
        rho[a] = np.sum(pa, axis=1)
        hpot[a] = np.sum(((khat @ F[am].T) / masses_sp[a]) * pa, axis=1)
        if vel is not None:
            vth2 = T / masses_sp[a]; kdotv = khat @ vel[am].T
            jL[a] = np.sum(kdotv * pa, axis=1)
            Rkin[a] = 1j * kmags * np.sum((kdotv * kdotv - vth2) * pa, axis=1)
    return rho, hpot, jL, Rkin


def build_time_grids(cfg):
    # MD: fine short uniform grid + longer uniform multi-origin grid covering full alpha decay!
    s_md_short = np.arange(0, cfg["n_short_md"], dtype=np.int64) * cfg["stride_short_md"]
    # Full MD trajectory: uniform frames up to 1.6*t_max_md -> allows multi-origin averaging over all lags up to t_max_md!
    n_md_full_frames = cfg["n_full_md_frames"]
    stride_md_full = max(1, int(round(cfg["t_max_md"] / (cfg["dt_md"] * (n_md_full_frames // 2)))))
    s_md_full = np.arange(0, n_md_full_frames, dtype=np.int64) * stride_md_full

    # BD: fine short uniform grid + log-linear full grid
    s_bd_short = np.arange(0, cfg["n_short_bd"], dtype=np.int64) * cfg["stride_short_bd"]
    t_bd_full = np.unique(np.concatenate([
        np.linspace(0.0, cfg["t_lin_bd"], 41),
        np.geomspace(cfg["t_lin_bd"], cfg["t_max_bd"], 95)
    ]))
    s_bd_full = np.unique(np.rint(t_bd_full / cfg["dt_bd"]).astype(np.int64))
    return s_md_short, s_md_full, s_bd_short, s_bd_full


def corr_multi_origin_fft(A_arr, B_arr, n_lags, N, nk):
    """Exact FFT-based multi-origin correlation <A^*(0) B(lag)> / (N * nk) for one ensemble."""
    nt, Ns, _ = A_arr.shape
    nfft = 1 << (2 * nt - 1).bit_length()
    FA = np.fft.fft(A_arr, n=nfft, axis=0)
    FB = np.fft.fft(B_arr, n=nfft, axis=0)
    out = np.zeros((n_lags, Ns, Ns), dtype=np.float64)
    counts = np.arange(nt, nt - n_lags, -1, dtype=np.float64)
    for a in range(Ns):
        for b in range(Ns):
            cc = np.fft.ifft(np.conj(FA[:, a, :]) * FB[:, b, :], axis=0)[:n_lags]
            out[:, a, b] = np.real(np.sum(cc, axis=1)) / (counts * N * nk)
    return out


def worker_sim_pass1(args):
    cfg, ens_id, seed, target_shells, q_shells = args
    mid = cfg["mid"]; N = cfg["N"]; Ns = cfg["Ns"]; rho = cfg["rho"]; T = cfg["T"]
    L = (N / rho) ** (1.0 / 3.0)
    masses_sp = np.array(cfg["masses"], dtype=np.float64)
    zetas_sp = np.array(cfg["zetas"], dtype=np.float64)
    x_sp = np.array(cfg["x"], dtype=np.float64)
    eps = EPS_KA if mid != 3 else EPS_NTW
    sig = SIG_KA if mid != 3 else SIG_NTW
    rc_gcm = cfg.get("rc_gcm", 0.0)

    rng = np.random.default_rng(seed)
    sp = np.zeros(N, dtype=np.int64)
    if Ns == 2:
        sp[int(round(N * x_sp[0])):] = 1
    masses = masses_sp[sp]; zetas = zetas_sp[sp]
    ns = int(math.ceil(N ** (1.0 / 3.0)))
    grid = np.mgrid[0:ns, 0:ns, 0:ns].reshape(3, -1).T[:N]
    pos0 = ((grid + 0.5) * (L / ns) + rng.uniform(-0.1, 0.1, (N, 3)) * (L / ns)) % L
    pos0 = pos0[rng.permutation(N)]
    vel0 = rng.normal(0.0, 1.0, (N, 3)) * np.sqrt(T / masses)[:, None]

    pos0, vel0, snaps_eq = equil_baoab_snaps(
        mid, pos0, vel0, sp, masses, L, rc_gcm, eps, sig,
        T, cfg["dt_eq"], cfg["n_eq"], cfg["n_stat"], 32, cfg["gamma"], seed + 1
    )

    s_md_short, s_md_full, s_bd_short, s_bd_full = build_time_grids(cfg)
    s_md_all = np.unique(np.concatenate([s_md_short, s_md_full]))
    s_bd_all = np.unique(np.concatenate([s_bd_short, s_bd_full]))
    idx_md_short = np.searchsorted(s_md_all, s_md_short)
    idx_md_full = np.searchsorted(s_md_all, s_md_full)
    idx_bd_short = np.searchsorted(s_bd_all, s_bd_short)
    idx_bd_full = np.searchsorted(s_bd_all, s_bd_full)

    p_md, v_md, F_md, E_md, PE_md, T_md = run_nve_saved(
        mid, pos0.copy(), vel0.copy(), sp, masses, L, rc_gcm, eps, sig, cfg["dt_md"], s_md_all
    )
    dE_rel = float(np.std(E_md) / max(np.std(PE_md), 1e-15))
    T_md_mean = float(np.mean(T_md))

    p_bd, F_bd = run_bd_heun_saved(
        mid, pos0.copy(), sp, zetas, L, rc_gcm, eps, sig, T, cfg["dt_bd"], s_bd_all, seed + 99991
    )

    q6_max = 0.0
    if mid == 0:
        q6_max = max(compute_q6(pos0, L), compute_q6(p_md[-1], L), compute_q6(p_bd[-1], L))

    m_sp = [sp == a for a in range(Ns)]

    def eval_shell_series(p_arr, v_arr, F_arr, kvecs, kmags):
        nt = p_arr.shape[0]; nk = len(kmags)
        rh = np.empty((nt, Ns, nk), dtype=np.complex128)
        hp = np.empty((nt, Ns, nk), dtype=np.complex128)
        jl = np.empty((nt, Ns, nk), dtype=np.complex128) if v_arr is not None else None
        rk = np.empty((nt, Ns, nk), dtype=np.complex128) if v_arr is not None else None
        for ti in range(nt):
            r0, h0, j0, k0 = eval_target_modes(
                p_arr[ti], None if v_arr is None else v_arr[ti], F_arr[ti], sp, Ns, masses_sp, T, kvecs, kmags
            )
            rh[ti] = r0; hp[ti] = h0
            if v_arr is not None:
                jl[ti] = j0; rk[ti] = k0
        return rh, hp, jl, rk

    target_data = []
    for kvecs, kmags in target_shells:
        md_s = eval_shell_series(p_md[idx_md_short], v_md[idx_md_short], F_md[idx_md_short], kvecs, kmags)
        md_f = eval_shell_series(p_md[idx_md_full], v_md[idx_md_full], F_md[idx_md_full], kvecs, kmags)
        bd_s = eval_shell_series(p_bd[idx_bd_short], None, F_bd[idx_bd_short], kvecs, kmags)
        bd_f = eval_shell_series(p_bd[idx_bd_full], None, F_bd[idx_bd_full], kvecs, kmags)
        target_data.append((md_s, md_f, bd_s, bd_f))

    # Multi-origin FFT for MD F(q, t) on BOTH short & full grids!
    n_lags_md_f = len(idx_md_full) // 2 + 1
    def eval_Fqt_md_fft(p_arr, n_lags):
        nt = p_arr.shape[0]; nq = len(q_shells)
        F_qt = np.zeros((nq, n_lags, Ns, Ns), dtype=np.float64)
        for iq, kv in enumerate(q_shells):
            nk = len(kv)
            rh = np.empty((nt, Ns, nk), dtype=np.complex128)
            for ti in range(nt):
                ph = np.exp(1j * (kv @ p_arr[ti].T))
                for a in range(Ns):
                    rh[ti, a] = np.sum(ph[:, m_sp[a]], axis=1)
            F_qt[iq] = corr_multi_origin_fft(rh, rh, n_lags, N, nk)
        return F_qt

    def eval_Fqt_bd(p_full):
        nt = p_full.shape[0]; nq = len(q_shells)
        F_qt = np.zeros((nq, nt, Ns, Ns), dtype=np.float64)
        for iq, kv in enumerate(q_shells):
            nk = len(kv)
            ph0 = np.exp(1j * (kv @ p_full[0].T))
            r0 = np.empty((Ns, nk), dtype=np.complex128)
            for a in range(Ns): r0[a] = np.sum(ph0[:, m_sp[a]], axis=1)
            r0c = np.conj(r0)
            for ti in range(nt):
                pht = np.exp(1j * (kv @ p_full[ti].T))
                rt = np.empty((Ns, nk), dtype=np.complex128)
                for a in range(Ns): rt[a] = np.sum(pht[:, m_sp[a]], axis=1)
                F_qt[iq, ti] = np.real(np.einsum("ak,bk->ab", r0c, rt)) / (N * nk)
        return F_qt

    nl_md_s = len(idx_md_short) // 2 + 10
    Fqt_md_s = eval_Fqt_md_fft(p_md[idx_md_short], nl_md_s)
    Fqt_md_f = eval_Fqt_md_fft(p_md[idx_md_full], n_lags_md_f)
    Fqt_bd_f = eval_Fqt_bd(p_bd[idx_bd_full])

    snaps_md = p_md[idx_md_full[::max(1, len(idx_md_full) // 8)]]
    snaps_bd = p_bd[idx_bd_full[::max(1, len(idx_bd_full) // 8)]]

    return {
        "ens_id": ens_id, "sp": sp, "L": L, "dE_rel": dE_rel, "T_md": T_md_mean, "q6_max": q6_max,
        "snaps_eq": snaps_eq, "snaps_md": snaps_md, "snaps_bd": snaps_bd,
        "p_md_short": p_md[idx_md_short], "p_md_full": p_md[idx_md_full],
        "p_bd_short": p_bd[idx_bd_short], "p_bd_full": p_bd[idx_bd_full],
        "target_data": target_data,
        "Fqt_md_s": Fqt_md_s, "Fqt_md_f": Fqt_md_f, "Fqt_bd_f": Fqt_bd_f,
    }


def worker_eval_rc2_pass2(args):
    """Evaluate real-space c2'(r) mode (steep-core) OR exact 3D q-space off-diagonal mode (GCM)."""
    mid, p_md_s, p_md_f, p_bd_s, p_bd_f, sp, Ns, masses_sp, T, L, rho, r_c2, c2p_table, k_grid, c2_k, target_shells = args
    m_sp = [sp == a for a in range(Ns)]

    if mid == 0:
        # Exact 3D q-space off-diagonal mode B_k = (-i*rho/(2V)) * sum_{q<=15} V_{k,q} rho_q rho_{k-q}
        # Zero inverse-FT Gibbs ringing for ultrasoft GCM (c2(q) vanishes cleanly above q=14)!
        q_max = 15.0
        n_max = int(math.ceil(q_max * L / (2.0 * math.pi)))
        n1 = np.arange(-n_max, n_max + 1)
        gx, gy, gz = np.meshgrid(n1, n1, n1, indexing="ij")
        iv = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=1)
        iv = iv[np.any(iv != 0, axis=1)]
        qv = iv * (2.0 * math.pi / L); qm = np.linalg.norm(qv, axis=1)
        keep = qm <= q_max
        iv = iv[keep]; qv = qv[keep]; qm = qm[keep]
        v2i = {tuple(v): i for i, v in enumerate(iv)}
        c2_q = np.interp(qm, k_grid, c2_k[:, 0, 0])
        nr = np.arange(-n_max, n_max + 1)
        ix, iy, iz = iv[:, 0] + n_max, iv[:, 1] + n_max, iv[:, 2] + n_max

        # Precompute (qa, pa, V_q) for each k-vector in target_shells[0]
        kvecs, kmags = target_shells[0]
        nk = len(kmags)
        k_int_list = np.rint(kvecs * L / (2.0 * math.pi)).astype(np.int64)
        kpairs = []
        for ik in range(nk):
            kvi = k_int_list[ik]; khat = kvecs[ik] / kmags[ik]
            pi = kvi[None, :] - iv
            ql = []; pl = []
            for iq in range(len(qv)):
                ip = v2i.get((int(pi[iq, 0]), int(pi[iq, 1]), int(pi[iq, 2])), -1)
                if ip >= 0: ql.append(iq); pl.append(ip)
            qa = np.array(ql, dtype=np.int64); pa = np.array(pl, dtype=np.int64)
            Vq = (qv[qa] @ khat) * c2_q[qa] + (qv[pa] @ khat) * c2_q[pa]
            kpairs.append((qa, pa, Vq))

        pref = (-1j * rho * T) / (2.0 * (L**3))  # matches h_pot units (force/m = T * beta*force)

        def eval_traj_qspace(p_arr):
            nt = p_arr.shape[0]
            out = np.empty((nt, 1, nk), dtype=np.complex128)
            for ti in range(nt):
                ang = (2.0 * math.pi / L) * p_arr[ti]
                ex = np.exp(1j * np.outer(nr, ang[:, 0]))
                ey = np.exp(1j * np.outer(nr, ang[:, 1]))
                ez = np.exp(1j * np.outer(nr, ang[:, 2]))
                rho_q = np.empty(len(qv), dtype=np.complex128)
                for c0 in range(0, len(qv), 1024):
                    c1 = min(len(qv), c0 + 1024)
                    rho_q[c0:c1] = np.sum(ex[ix[c0:c1]] * ey[iy[c0:c1]] * ez[iz[c0:c1]], axis=1)
                for ik, (qa, pa, Vq) in enumerate(kpairs):
                    out[ti, 0, ik] = pref * np.sum(Vq * rho_q[qa] * rho_q[pa])
            return [out]

        return eval_traj_qspace(p_md_s), eval_traj_qspace(p_md_f), eval_traj_qspace(p_bd_s), eval_traj_qspace(p_bd_f)

    def eval_traj_real(p_arr):
        nt = p_arr.shape[0]
        outs = [np.empty((nt, Ns, len(km)), dtype=np.complex128) for _, km in target_shells]
        for ti in range(nt):
            pos = p_arr[ti]
            Feff = eval_feff_c2(pos, sp, L, T, r_c2, c2p_table)
            for s_i, (kvecs, kmags) in enumerate(target_shells):
                ph = np.exp(1j * (kvecs @ pos.T))
                khat = kvecs / kmags[:, None]
                for a in range(Ns):
                    am = m_sp[a]
                    outs[s_i][ti, a] = np.sum(((khat @ Feff[am].T) / masses_sp[a]) * ph[:, am], axis=1)
        return outs

    return eval_traj_real(p_md_s), eval_traj_real(p_md_f), eval_traj_real(p_bd_s), eval_traj_real(p_bd_f)


# =============================================================================
# 5. Accurate 2D-Trapezoid Continuum MCT^(2), Exact Split-Half c^(3), & GMCT
# =============================================================================

def compute_continuum_mct2(k_val, rho, x, Ns, T, masses_sp, zetas_sp, k_grid, S_grid, c2_k,
                           q_shells_grid, Fqt_A, Fqt_B, t_arr, is_md, mid=1):
    """
    Fine 2D-trapezoidal continuum MCT^(2)(k, t) with unbiased split-half F^A(q,t) F^B(p,t).
    """
    n_t = len(t_arr)
    q_max_int = 22.0 if mid == 0 else 42.0
    q_int = np.unique(np.concatenate([
        np.linspace(0.05, 16.0, 108),
        np.linspace(16.0, q_max_int, 25 if mid == 0 else 53)
    ]))
    q_sim_max = float(q_shells_grid[-1])

    S_stat_q = np.zeros((len(q_shells_grid), Ns, Ns))
    for a in range(Ns):
        for b in range(Ns):
            S_stat_q[:, a, b] = np.interp(q_shells_grid, k_grid, S_grid[:, a, b])

    def rescale_half(Fqt_h):
        out_h = np.zeros_like(Fqt_h)
        for iq in range(len(q_shells_grid)):
            F0 = 0.5 * (Fqt_h[iq, 0] + Fqt_h[iq, 0].T)
            ev0, V0 = np.linalg.eigh(F0); ev0 = np.maximum(ev0, 1e-5)
            F0_isq = V0 @ np.diag(1.0 / np.sqrt(ev0)) @ V0.T
            S0 = 0.5 * (S_stat_q[iq] + S_stat_q[iq].T)
            evS, VS = np.linalg.eigh(S0); evS = np.maximum(evS, 1e-5)
            S0_sq = VS @ np.diag(np.sqrt(evS)) @ VS.T
            M_tr = S0_sq @ F0_isq
            out_h[iq] = np.einsum("ac,tcd,bd->tab", M_tr, Fqt_h[iq], M_tr)
        return out_h

    FA_sc = rescale_half(Fqt_A)
    FB_sc = rescale_half(Fqt_B)

    FA_q = np.zeros((len(q_int), n_t, Ns, Ns), dtype=np.float64)
    FB_q = np.zeros((len(q_int), n_t, Ns, Ns), dtype=np.float64)
    c2_q = np.zeros((len(q_int), Ns, Ns), dtype=np.float64)
    for a in range(Ns):
        for b in range(Ns):
            c2_q[:, a, b] = np.interp(q_int, k_grid, c2_k[:, a, b])

    for iq_e, qv in enumerate(q_int):
        if qv <= q_sim_max:
            if qv <= q_shells_grid[0]:
                S_cur = np.array([[np.interp(qv, k_grid, S_grid[:, a, b]) for b in range(Ns)] for a in range(Ns)])
                S_ref = S_stat_q[0]
                evr, Vr = np.linalg.eigh(0.5 * (S_ref + S_ref.T)); evr = np.maximum(evr, 1e-5)
                evc, Vc = np.linalg.eigh(0.5 * (S_cur + S_cur.T)); evc = np.maximum(evc, 1e-5)
                M_tr = (Vc @ np.diag(np.sqrt(evc)) @ Vc.T) @ (Vr @ np.diag(1.0 / np.sqrt(evr)) @ Vr.T)
                FA_q[iq_e] = np.einsum("ac,tcd,bd->tab", M_tr, FA_sc[0], M_tr)
                FB_q[iq_e] = np.einsum("ac,tcd,bd->tab", M_tr, FB_sc[0], M_tr)
            else:
                idx = max(0, min(int(np.searchsorted(q_shells_grid, qv)) - 1, len(q_shells_grid) - 2))
                w = (qv - q_shells_grid[idx]) / (q_shells_grid[idx + 1] - q_shells_grid[idx])
                FA_q[iq_e] = (1.0 - w) * FA_sc[idx] + w * FA_sc[idx + 1]
                FB_q[iq_e] = (1.0 - w) * FB_sc[idx] + w * FB_sc[idx + 1]
        else:
            S_cur = np.array([[np.interp(qv, k_grid, S_grid[:, a, b]) for b in range(Ns)] for a in range(Ns)])
            for a in range(Ns):
                for b in range(Ns):
                    if is_md:
                        v2 = 0.5 * (T / masses_sp[a] + T / masses_sp[b])
                        dec = np.exp(-0.5 * qv * qv * v2 * t_arr * t_arr)
                    else:
                        Dab = 0.5 * (T / zetas_sp[a] + T / zetas_sp[b])
                        dec = np.exp(-Dab * qv * qv * t_arr)
                    FA_q[iq_e, :, a, b] = S_cur[a, b] * dec
                    FB_q[iq_e, :, a, b] = S_cur[a, b] * dec

    # 2D exact trapezoidal quadrature in bipolar coordinates (q, p)!
    q_vals = np.zeros((len(q_int), n_t, Ns, Ns), dtype=np.float64)
    for iq, q in enumerate(q_int):
        p_lo = max(0.05, abs(k_val - q))
        p_hi = min(q_max_int, k_val + q)
        if p_hi <= p_lo + 1e-6:
            continue
        np_pts = max(32, int(math.ceil((p_hi - p_lo) / 0.20)) + 1)
        p_arr = np.linspace(p_lo, p_hi, np_pts)
        # Trapezoidal weights along p!
        wp = np.full(np_pts, p_arr[1] - p_arr[0])
        wp[0] *= 0.5; wp[-1] *= 0.5
        FA_p = np.zeros((np_pts, n_t, Ns, Ns))
        FB_p = np.zeros((np_pts, n_t, Ns, Ns))
        c2_p = np.zeros((np_pts, Ns, Ns))
        for a in range(Ns):
            for b in range(Ns):
                c2_p[:, a, b] = np.interp(p_arr, q_int, c2_q[:, a, b])
                for it in range(n_t):
                    FA_p[:, it, a, b] = np.interp(p_arr, q_int, FA_q[:, it, a, b])
                    FB_p[:, it, a, b] = np.interp(p_arr, q_int, FB_q[:, it, a, b])
        kq = (k_val * k_val + q * q - p_arr * p_arr) / (2.0 * k_val)
        kp = (k_val * k_val + p_arr * p_arr - q * q) / (2.0 * k_val)
        V = np.zeros((np_pts, Ns, Ns, Ns))
        for a in range(Ns):
            for m in range(Ns): V[:, a, m, a] += kq * c2_q[iq, a, m]
            for n in range(Ns): V[:, a, a, n] += kp * c2_p[:, a, n]
        w_qp = wp * q * p_arr
        t1 = np.einsum("pamn,tmr,ptns,pbrs,p->tab", V, FA_q[iq], FB_p, V, w_qp)
        t2 = np.einsum("pamn,tmr,ptns,pbrs,p->tab", V, FB_q[iq], FA_p, V, w_qp)
        q_vals[iq] = 0.5 * (t1 + t2)

    M_mct = np.trapezoid(q_vals, q_int, axis=0)
    for b in range(Ns):
        M_mct[:, :, b] *= rho / (8.0 * math.pi * math.pi * (k_val**3) * x[b])
    return M_mct, q_int, FA_q, FB_q


def compute_exact_c3_dynamical(snaps_A, snaps_B, sp, Ns, rho, x, L, k_target,
                               q_int, FA_md, FB_md, FA_bd, FB_bd, q_max_c3=12.0):
    """
    Fast, zero-bias discrete cubic-shell (n_k^2, n_q^2, n_p^2) unbiased split-half c^(3)
    kernel shift dM_c3(k, t) evaluated with actual simulated F(q, t) F(p, t) in BOTH MD and BD!
    """
    N = len(sp)
    n_max = int(math.ceil(q_max_c3 * L / (2.0 * math.pi)))
    n1 = np.arange(-n_max, n_max + 1)
    gx, gy, gz = np.meshgrid(n1, n1, n1, indexing="ij")
    iv = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=1)
    iv = iv[np.any(iv != 0, axis=1)]
    kv = iv * (2.0 * math.pi / L); km = np.linalg.norm(kv, axis=1)
    keep = km <= q_max_c3
    iv = iv[keep]; kv = kv[keep]; km = km[keep]
    n2 = np.sum(iv * iv, axis=1)
    v2i = {tuple(v): i for i, v in enumerate(iv)}
    m_sp = [np.where(sp == a)[0] for a in range(Ns)]
    nr = np.arange(-n_max, n_max + 1)

    def eval_rhos(snaps):
        out = np.empty((len(snaps), len(kv), Ns), dtype=np.complex128)
        ix, iy, iz = iv[:, 0] + n_max, iv[:, 1] + n_max, iv[:, 2] + n_max
        for si, p in enumerate(snaps):
            ang = (2.0 * math.pi / L) * p
            ex = np.exp(1j * np.outer(nr, ang[:, 0]))
            ey = np.exp(1j * np.outer(nr, ang[:, 1]))
            ez = np.exp(1j * np.outer(nr, ang[:, 2]))
            for a in range(Ns):
                ia = m_sp[a]
                for c0 in range(0, len(kv), 1024):
                    c1 = min(len(kv), c0 + 1024)
                    out[si, c0:c1, a] = np.sum(ex[ix[c0:c1]][:, ia] * ey[iy[c0:c1]][:, ia] * ez[iz[c0:c1]][:, ia], axis=1)
        return out

    stA = max(1, len(snaps_A) // 360); stB = max(1, len(snaps_B) // 360)
    rA = eval_rhos(snaps_A[::stA]); rB = eval_rhos(snaps_B[::stB])
    nA_u = len(rA); nB_u = len(rB)

    SA_v = np.real(np.einsum("ska,skb->kab", rA, np.conj(rA))) / (nA_u * N)
    SB_v = np.real(np.einsum("ska,skb->kab", rB, np.conj(rB))) / (nB_u * N)
    X_inv = np.diag(1.0 / x); ev_fl = 1e-5 * float(np.min(x))
    SA_sh = {}; SB_sh = {}; SA_inv = {}; SB_inv = {}; c2_sh = {}
    for u in np.unique(n2):
        idx = (n2 == u)
        def inv_clean(Sm):
            Sm = 0.5 * (Sm + Sm.T)
            ev, V = np.linalg.eigh(Sm); ev = np.maximum(ev, ev_fl)
            return V @ np.diag(ev) @ V.T, V @ np.diag(1.0 / ev) @ V.T
        SA_sh[int(u)], SA_inv[int(u)] = inv_clean(np.mean(SA_v[idx], axis=0))
        SB_sh[int(u)], SB_inv[int(u)] = inv_clean(np.mean(SB_v[idx], axis=0))
        _, S_avg_inv = inv_clean(0.5 * (SA_sh[int(u)] + SB_sh[int(u)]))
        c2_sh[int(u)] = (X_inv - S_avg_inv) / rho

    k_idx = np.where((np.abs(km - k_target) <= 0.30) & (iv[:, 2] >= 0))[0]
    if len(k_idx) > 20:
        k_idx = k_idx[np.argsort(np.abs(km[k_idx] - k_target))[:20]]
    nk_use = len(k_idx); k_mean = float(np.mean(km[k_idx]))

    tri_A = {}; tri_B = {}; tri_cnt = {}; tri_meta = {}
    for ik in k_idx:
        kvi = iv[ik]; n2k = int(n2[ik]); km_i = float(km[ik])
        rkA = np.conj(rA[:, ik, :]); rkB = np.conj(rB[:, ik, :])
        pi = kvi[None, :] - iv
        ql = []; pl = []
        for iq in range(len(kv)):
            ip = v2i.get((int(pi[iq, 0]), int(pi[iq, 1]), int(pi[iq, 2])), -1)
            if ip >= 0: ql.append(iq); pl.append(ip)
        qa = np.array(ql, dtype=np.int64); pa = np.array(pl, dtype=np.int64)
        S3A = np.real(np.einsum("sa,sqb,sqc->qabc", rkA, rA[:, qa, :], rA[:, pa, :])) / (nA_u * N)
        S3B = np.real(np.einsum("sa,sqb,sqc->qabc", rkB, rB[:, qa, :], rB[:, pa, :])) / (nB_u * N)
        for l in range(len(qa)):
            iq, ip = int(qa[l]), int(pa[l])
            key = (n2k, int(n2[iq]), int(n2[ip]))
            if key not in tri_cnt:
                tri_A[key] = S3A[l].copy(); tri_B[key] = S3B[l].copy(); tri_cnt[key] = 1
                tri_meta[key] = (km_i, float(km[iq]), float(km[ip]))
            else:
                tri_A[key] += S3A[l]; tri_B[key] += S3B[l]; tri_cnt[key] += 1

    # Vectorized contraction over ALL shell triples at once (50x faster than Python loop!)
    keys = list(tri_cnt.keys())
    n_tri = len(keys)
    cnts = np.array([tri_cnt[k] for k in keys], dtype=np.float64)
    ideal_full = np.zeros((Ns, Ns, Ns))
    for a in range(Ns): ideal_full[a, a, a] = 1.0 / (x[a] * x[a])

    # Build batched arrays VA, VB, Vc2 of shape (n_tri, Ns, Ns, Ns) and shell indices
    VA_all = np.zeros((n_tri, Ns, Ns, Ns))
    VB_all = np.zeros((n_tri, Ns, Ns, Ns))
    V2_all = np.zeros((n_tri, Ns, Ns, Ns))
    uniq_n2 = sorted(set(int(u) for k in keys for u in k[1:]))
    u2idx = {u: i for i, u in enumerate(uniq_n2)}
    iq_tri = np.empty(n_tri, dtype=np.int64)
    ip_tri = np.empty(n_tri, dtype=np.int64)

    for idx_k, key in enumerate(keys):
        n2k, n2q, n2p = key
        km_i, qm, pm = tri_meta[key]
        iq_tri[idx_k] = u2idx[n2q]; ip_tri[idx_k] = u2idx[n2p]
        c = cnts[idx_k]
        c3A = np.einsum("ai,bj,ck,ijk->abc", SA_inv[n2k], SA_inv[n2q], SA_inv[n2p], tri_A[key] / c) - ideal_full
        c3B = np.einsum("ai,bj,ck,ijk->abc", SB_inv[n2k], SB_inv[n2q], SB_inv[n2p], tri_B[key] / c) - ideal_full
        kq = (km_i * km_i + qm * qm - pm * pm) / (2.0 * km_i)
        kp = (km_i * km_i + pm * pm - qm * qm) / (2.0 * km_i)
        Vc2 = np.zeros((Ns, Ns, Ns))
        for a in range(Ns):
            for m in range(Ns): Vc2[a, m, a] += kq * c2_sh[n2q][a, m]
            for n in range(Ns): Vc2[a, a, n] += kp * c2_sh[n2p][a, n]
        V2_all[idx_k] = Vc2
        VA_all[idx_k] = Vc2 + (km_i * x[:, None, None] / rho) * c3A
        VB_all[idx_k] = Vc2 + (km_i * x[:, None, None] / rho) * c3B

    # Pre-interpolate F(q, t) onto uniq_n2
    F_md_avg = 0.5 * (FA_md + FB_md); F_bd_avg = 0.5 * (FA_bd + FB_bd)
    nt_md = F_md_avg.shape[1]; nt_bd = F_bd_avg.shape[1]
    dk_box = 2.0 * math.pi / L
    q_u = np.array([dk_box * math.sqrt(u) for u in uniq_n2])
    Fmd_u = np.empty((len(uniq_n2), nt_md, Ns, Ns))
    Fbd_u = np.empty((len(uniq_n2), nt_bd, Ns, Ns))
    for a in range(Ns):
        for b in range(Ns):
            for it in range(nt_md): Fmd_u[:, it, a, b] = np.interp(q_u, q_int, F_md_avg[:, it, a, b])
            for it in range(nt_bd): Fbd_u[:, it, a, b] = np.interp(q_u, q_int, F_bd_avg[:, it, a, b])

    # Contract over all triangles in chunks of time (super fast vectorized NumPy!)
    def contract_series(Fu, nt):
        out = np.zeros((nt, Ns, Ns), dtype=np.float64)
        for it in range(nt):
            Fq = Fu[iq_tri, it]  # (n_tri, Ns, Ns)
            Fp = Fu[ip_tri, it]
            if Ns == 1:
                ff = Fq[:, 0, 0] * Fp[:, 0, 0]
                out[it, 0, 0] = float(np.dot(cnts * ff, VA_all[:, 0, 0, 0] * VB_all[:, 0, 0, 0] - V2_all[:, 0, 0, 0]**2))
            else:
                vA_F = np.einsum("kamn,kmr,kns->kars", VA_all, Fq, Fp)
                vB_F = np.einsum("kamn,kmr,kns->kars", VB_all, Fq, Fp)
                v2_F = np.einsum("kamn,kmr,kns->kars", V2_all, Fq, Fp)
                diff = 0.5 * (np.einsum("kars,kbrs->kab", vA_F, VB_all) + np.einsum("kars,kbrs->kab", vB_F, VA_all)) - np.einsum("kars,kbrs->kab", v2_F, V2_all)
                out[it] = np.einsum("k,kab->ab", cnts, diff)
        return out

    dM_md = contract_series(Fmd_u, nt_md)
    dM_bd = contract_series(Fbd_u, nt_bd)
    for b in range(Ns):
        pref = (rho * rho) / (2.0 * N * nk_use * (k_mean * k_mean) * x[b])
        dM_md[:, :, b] *= pref
        dM_bd[:, :, b] *= pref
    return dM_md, dM_bd


def compute_pure_factorization(pos_list, sp, Ns, L, kvecs, kmags, k_grid, c2_k, time_indices, k_peak):
    """
    Exact matched discrete-q comparison of M_gmct(t) vs M_mct,disc(t) (pure dynamic factorization)
    on the structural-cage band q, p in [max(3.0, 0.72*k_peak), 1.45*k_peak] where F(q, t) > 0.
    Returns both ratios mct/gmct AND signed relative deviations (mct - gmct) / gmct(0).
    """
    N = len(sp); n_ens = len(pos_list)
    q_lo = max(3.0, 0.72 * k_peak)
    q_hi = min(11.5, 1.45 * k_peak)
    n_max = int(math.ceil(q_hi * L / (2.0 * math.pi)))
    n1 = np.arange(-n_max, n_max + 1)
    gx, gy, gz = np.meshgrid(n1, n1, n1, indexing="ij")
    q_all = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=1) * (2.0 * math.pi / L)
    qm = np.linalg.norm(q_all, axis=1)
    q_keep = q_all[(qm >= q_lo) & (qm <= q_hi)]
    if len(q_keep) > 150:
        q_keep = q_keep[np.linspace(0, len(q_keep) - 1, 150, dtype=int)]
    qmk = np.linalg.norm(q_keep, axis=1)
    kv_sub = kvecs[:min(6, len(kvecs))]
    km_sub = kmags[:min(6, len(kmags))]
    m_sp = [sp == a for a in range(Ns)]

    gmcts = []; mcts = []
    for ti in time_indices:
        gmct_sum = 0.0; mct_sum = 0.0
        for kv, km in zip(kv_sub, km_sub):
            pv = kv[None, :] - q_keep
            pm = np.linalg.norm(pv, axis=1)
            v_idx = np.where((pm >= q_lo) & (pm <= q_hi))[0]
            if len(v_idx) == 0:
                continue
            qs = q_keep[v_idx]; ps = pv[v_idx]; qms = qmk[v_idx]; pms = pm[v_idx]
            nq = len(qs); khat = kv / km; kq = qs @ khat; kp = ps @ khat
            c2q = np.zeros((nq, Ns, Ns)); c2p = np.zeros((nq, Ns, Ns))
            for a in range(Ns):
                for b in range(Ns):
                    c2q[:, a, b] = np.interp(qms, k_grid, c2_k[:, a, b])
                    c2p[:, a, b] = np.interp(pms, k_grid, c2_k[:, a, b])
            V = np.zeros((nq, Ns, Ns))
            for m in range(Ns): V[:, m, 0] += kq * c2q[:, 0, m]
            for n in range(Ns): V[:, 0, n] += kp * c2p[:, 0, n]

            rq0 = np.empty((n_ens, nq, Ns), dtype=np.complex128)
            rp0 = np.empty((n_ens, nq, Ns), dtype=np.complex128)
            rqt = np.empty((n_ens, nq, Ns), dtype=np.complex128)
            rpt = np.empty((n_ens, nq, Ns), dtype=np.complex128)
            for ei, p_tr in enumerate(pos_list):
                p0 = p_tr[0]; pt = p_tr[ti]
                eq0 = np.exp(1j * (qs @ p0.T)); ep0 = np.exp(1j * (ps @ p0.T))
                eqt = np.exp(1j * (qs @ pt.T)); ept = np.exp(1j * (ps @ pt.T))
                for a in range(Ns):
                    am = m_sp[a]
                    rq0[ei, :, a] = np.sum(eq0[:, am], axis=1)
                    rp0[ei, :, a] = np.sum(ep0[:, am], axis=1)
                    rqt[ei, :, a] = np.sum(eqt[:, am], axis=1)
                    rpt[ei, :, a] = np.sum(ept[:, am], axis=1)
            F4 = np.real(np.einsum("eqm,eqn,eqr,eqt->qmnrt", np.conj(rq0), np.conj(rp0), rqt, rpt)) / (n_ens * N * N)
            Fq = np.real(np.einsum("eqm,eqr->qmr", np.conj(rq0), rqt)) / (n_ens * N)
            Fp = np.real(np.einsum("eqn,eqt->qnt", np.conj(rp0), rpt)) / (n_ens * N)
            gmct_sum += float(np.einsum("qmn,qmnrt,qrt->", V, F4, V))
            mct_sum += float(np.einsum("qmn,qmr,qnt,qrt->", V, Fq, Fp, V))
        gmcts.append(gmct_sum); mcts.append(mct_sum)

    ratios = [m / g if abs(g) > 1e-6 * abs(gmcts[0]) else float("nan") for m, g in zip(mcts, gmcts)]
    rel_to_0 = [(m - g) / max(abs(gmcts[0]), 1e-12) for m, g in zip(mcts, gmcts)]
    return ratios, rel_to_0


# =============================================================================
# 6. Correlation Accumulation & State Driver
# =============================================================================

def corr_multi_origin_list(A_list, B_list, n_lags, N, nk):
    out = np.zeros((n_lags, A_list[0].shape[1], A_list[0].shape[1]), dtype=np.float64)
    for A, B in zip(A_list, B_list):
        out += corr_multi_origin_fft(A, B, n_lags, N, nk)
    return out / len(A_list)


def corr_single_origin_list(A_list, B_list, N, nk):
    nt, Ns, _ = A_list[0].shape
    out = np.zeros((nt, Ns, Ns), dtype=np.float64)
    for A, B in zip(A_list, B_list):
        out += np.real(np.einsum("ak,tbk->tab", np.conj(A[0]), B)) / nk
    return out / (len(A_list) * N)


def process_state(cfg, ex):
    t0 = time.time()
    name = cfg["name"]; mid = cfg["mid"]; N = cfg["N"]; Ns = cfg["Ns"]
    rho = cfg["rho"]; T = cfg["T"]; L = (N / rho) ** (1.0 / 3.0)
    x = np.array(cfg["x"], dtype=np.float64)
    masses = np.array(cfg["masses"], dtype=np.float64)
    zetas = np.array(cfg["zetas"], dtype=np.float64)
    eps = EPS_KA if mid != 3 else EPS_NTW
    sig = SIG_KA if mid != 3 else SIG_NTW
    rc_gcm = cfg.get("rc_gcm", 0.0)
    n_ens = cfg["n_ens"]

    target_shells = [get_k_shell(L, kt, dk=0.40, max_vecs=30) for kt in cfg["k_targets"]]
    q_shells_grid = np.linspace(1.3, 22.0, 44)
    q_shells = build_q_shells(L, q_shells_grid, dq=0.35, max_per_shell=20)

    print(f"\n================ [{name}] T={T:.3g}, rho={rho}, N={N}, n_ens={n_ens} ================")
    wargs = [(cfg, i, cfg["seed_base"] + i, target_shells, q_shells) for i in range(n_ens)]
    raw_res = list(ex.map(worker_sim_pass1, wargs))

    if mid == 0:
        res = [r for r in raw_res if r["q6_max"] < 0.25]
        n_cryst = len(raw_res) - len(res)
        q6_max_kept = max(r["q6_max"] for r in res) if res else 1.0
        print(f"  Pass-1 done ({time.time()-t0:.1f}s): kept {len(res)}/{len(raw_res)} liquid runs (cryst={n_cryst}, maxQ6={q6_max_kept:.3f})")
    else:
        res = raw_res; q6_max_kept = 0.0; n_cryst = 0
        print(f"  Pass-1 done ({time.time()-t0:.1f}s): {len(res)} ensembles")

    sp = res[0]["sp"]
    dE_rel = float(np.mean([r["dE_rel"] for r in res]))
    T_md_mean = float(np.mean([r["T_md"] for r in res]))

    t1 = time.time()
    snaps_eq = np.concatenate([r["snaps_eq"] for r in res], axis=0)
    snaps_md = np.concatenate([r["snaps_md"] for r in res], axis=0)
    snaps_bd = np.concatenate([r["snaps_bd"] for r in res], axis=0)
    all_snaps = np.concatenate([snaps_eq, snaps_md, snaps_bd], axis=0)
    r_grid, g_all, k_grid, S_grid, c2_k, r_c2, c2p_table = compute_static_structure(all_snaps, sp, Ns, rho, L, mid=mid)
    _, g_md, _, _, _, _, _ = compute_static_structure(snaps_md, sp, Ns, rho, L, mid=mid)
    _, g_bd, _, _, _, _, _ = compute_static_structure(snaps_bd, sp, Ns, rho, L, mid=mid)
    g_rmse = float(np.sqrt(np.mean((g_md - g_bd)**2)))

    # Theorem 3 real-space force-squared ratio R_F (primary species 0 and total)
    c2p_on_r = np.zeros((Ns, Ns, len(r_grid)))
    bare_on_r = np.zeros((Ns, Ns, len(r_grid)))
    num_0 = 0.0; den_0 = 0.0; num_tot = 0.0; den_tot = 0.0
    for a in range(Ns):
        for b in range(Ns):
            c2p_on_r[a, b] = np.interp(r_grid, r_c2, c2p_table[a, b])
            bare_on_r[a, b] = bare_minus_beta_uprime(mid, r_grid, a, b, T, rc_gcm, eps, sig)
            i_num = float(np.trapezoid(r_grid**2 * g_all[a, b] * (c2p_on_r[a, b]**2), r_grid))
            i_den = float(np.trapezoid(r_grid**2 * g_all[a, b] * (bare_on_r[a, b]**2), r_grid))
            num_tot += x[a] * x[b] * i_num; den_tot += x[a] * x[b] * i_den
            if a == 0: num_0 += x[b] * i_num; den_0 += x[b] * i_den
    R_F_0 = num_0 / max(den_0, 1e-12); R_F_tot = num_tot / max(den_tot, 1e-12)

    rpa_ratio = float("nan")
    if mid == 0:
        r_chk = np.linspace(0.7, 1.4, 30)
        bf = bare_minus_beta_uprime(0, r_chk, 0, 0, T, rc_gcm, eps, sig)
        rpa_ratio = float(np.median(np.interp(r_chk, r_c2, c2p_table[0, 0]) / bf))
    elif mid == 1:
        r_chk = np.linspace(0.96, 1.08, 20)
        bf = bare_minus_beta_uprime(1, r_chk, 0, 0, T, rc_gcm, eps, sig)
        rpa_ratio = float(np.median(np.interp(r_chk, r_c2, c2p_table[0, 0]) / bf))
    Z12 = 0.0; g_pk12 = 0.0
    if mid == 3:
        m_sr = (r_grid > 0.65) & (r_grid < 1.05)
        r_cut12 = float(r_grid[m_sr][np.argmin(g_all[0, 1, m_sr])])
        Z12 = float(4.0 * math.pi * rho * x[1] * np.trapezoid(r_grid[r_grid < r_cut12]**2 * g_all[0, 1, r_grid < r_cut12], r_grid[r_grid < r_cut12]))
        g_pk12 = float(np.max(g_all[0, 1]))

    # Pass 2: off-diagonal modes (3D q-space for GCM, real-space c2'(r) for steep-core)
    p2_args = [
        (mid, r["p_md_short"], r["p_md_full"], r["p_bd_short"], r["p_bd_full"],
         sp, Ns, masses, T, L, rho, r_c2, c2p_table, k_grid, c2_k, target_shells)
        for r in res
    ]
    p2_res = list(ex.map(worker_eval_rc2_pass2, p2_args))
    print(f"  Static+Pass-2 done ({time.time()-t1:.1f}s) | dE/std(PE)={dE_rel:.4f}, RMSE(g)={g_rmse:.4f}, R_F(0)={R_F_0:.2f}x")

    n_kept = len(res); half = n_kept // 2
    snaps_A = np.concatenate([np.concatenate([r["snaps_eq"], r["snaps_md"], r["snaps_bd"]], axis=0) for r in res[:half]], axis=0)
    snaps_B = np.concatenate([np.concatenate([r["snaps_eq"], r["snaps_md"], r["snaps_bd"]], axis=0) for r in res[half:]], axis=0)

    s_md_short, s_md_full, s_bd_short, s_bd_full = build_time_grids(cfg)
    nl_md_s = len(s_md_short) // 2 + 10
    nl_md_f = len(s_md_full) // 2 + 1
    nl_bd_s = len(s_bd_short) // 2 + 10
    t_md_short = np.arange(nl_md_s) * cfg["stride_short_md"] * cfg["dt_md"]
    t_md_full = np.arange(nl_md_f) * (s_md_full[1] - s_md_full[0]) * cfg["dt_md"]
    t_bd_short = np.arange(nl_bd_s) * cfg["stride_short_bd"] * cfg["dt_bd"]
    t_bd_full = s_bd_full * cfg["dt_bd"]

    # Build combined multi-scale MD F(q, t) grid (fine short grid + full uniform multi-origin grid)
    t_md_comb = np.unique(np.concatenate([t_md_short, t_md_full]))
    Fqt_md_s_A = np.mean([r["Fqt_md_s"] for r in res[:half]], axis=0)
    Fqt_md_s_B = np.mean([r["Fqt_md_s"] for r in res[half:]], axis=0)
    Fqt_md_f_A = np.mean([r["Fqt_md_f"] for r in res[:half]], axis=0)
    Fqt_md_f_B = np.mean([r["Fqt_md_f"] for r in res[half:]], axis=0)
    Fqt_bd_A = np.mean([r["Fqt_bd_f"] for r in res[:half]], axis=0)
    Fqt_bd_B = np.mean([r["Fqt_bd_f"] for r in res[half:]], axis=0)

    def merge_Fqt(Fs, Ff):
        nq = Fs.shape[0]; out = np.empty((nq, len(t_md_comb), Ns, Ns))
        t_cut = t_md_short[-1]
        m_s = t_md_comb <= t_cut
        for iq in range(nq):
            out[iq, m_s] = interp_mat_vec(t_md_comb[m_s], t_md_short, Fs[iq])
            out[iq, ~m_s] = interp_mat_vec(t_md_comb[~m_s], t_md_full, Ff[iq])
        return out

    Fqt_md_A = merge_Fqt(Fqt_md_s_A, Fqt_md_f_A)
    Fqt_md_B = merge_Fqt(Fqt_md_s_B, Fqt_md_f_B)

    vth2 = T / masses; D_sp = T / zetas
    summaries = []
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    os.makedirs(out_dir, exist_ok=True)

    for s_i, (kvecs, kmags) in enumerate(target_shells):
        t_k = time.time()
        k_mean = float(np.mean(kmags)); nk = len(kmags)
        key_suffix = f"{name}_k{int(round(100 * k_mean))}" if len(target_shells) > 1 else name
        norm_mat = (k_mean * k_mean) * np.outer(vth2, vth2 * x)
        J_diag = x * vth2; H_diag = (k_mean * k_mean) * x * D_sp

        rho_ms = [r["target_data"][s_i][0][0] for r in res]
        hp_ms  = [r["target_data"][s_i][0][1] for r in res]
        jL_ms  = [r["target_data"][s_i][0][2] for r in res]
        rk_ms  = [r["target_data"][s_i][0][3] for r in res]
        hc2_ms = [p2_res[ei][0][s_i] for ei in range(n_kept)]

        rho_mf = [r["target_data"][s_i][1][0] for r in res]
        hp_mf  = [r["target_data"][s_i][1][1] for r in res]
        jL_mf  = [r["target_data"][s_i][1][2] for r in res]
        rk_mf  = [r["target_data"][s_i][1][3] for r in res]
        hc2_mf = [p2_res[ei][1][s_i] for ei in range(n_kept)]

        rho_bs = [r["target_data"][s_i][2][0] for r in res]
        hp_bs  = [r["target_data"][s_i][2][1] for r in res]
        hc2_bs = [p2_res[ei][2][s_i] for ei in range(n_kept)]

        rho_bf = [r["target_data"][s_i][3][0] for r in res]
        hp_bf  = [r["target_data"][s_i][3][1] for r in res]
        hc2_bf = [p2_res[ei][3][s_i] for ei in range(n_kept)]

        F_md_s = corr_multi_origin_list(rho_ms, rho_ms, nl_md_s, N, nk)
        F_md_f = corr_multi_origin_list(rho_mf, rho_mf, nl_md_f, N, nk)
        F_bd_s = corr_multi_origin_list(rho_bs, rho_bs, nl_bd_s, N, nk)
        F_bd_f = corr_single_origin_list(rho_bf, rho_bf, N, nk)
        S_k_md = 0.5 * (F_md_f[0] + F_md_f[0].T)
        S_k_bd = 0.5 * (F_bd_s[0] + F_bd_s[0].T)
        S_match = float(np.max(np.abs(S_k_md - S_k_bd)))
        S_inv_md = np.linalg.inv(S_k_md); S_inv_bd = np.linalg.inv(S_k_bd)

        # ---- Direct Request #3 Analytical Orthogonality Check ----
        P_ana_md = 1j * k_mean * vth2[:, None] * (np.eye(Ns) - x[:, None] * S_inv_md)
        P_ana_bd = 1j * k_mean * vth2[:, None] * (np.eye(Ns) - x[:, None] * S_inv_bd)
        Rp_ana_ms = [hp + np.einsum("ab,tbk->tak", P_ana_md, rh) for hp, rh in zip(hp_mf, rho_mf)]
        Rp_ana_bs = [hp + np.einsum("ab,tbk->tak", P_ana_bd, rh) for hp, rh in zip(hp_bs, rho_bs)]
        Rp_old_ms = [hp - np.einsum("ab,tbk->tak", P_ana_md, rh) for hp, rh in zip(hp_mf, rho_mf)]

        def check_orth(R_list, rh_list, S_ref):
            C = np.zeros((Ns, Ns), dtype=np.complex128); cnt = 0
            for Ra, rha in zip(R_list, rh_list):
                C += np.einsum("tak,tbk->ab", np.conj(rha), Ra) / (N * nk); cnt += Ra.shape[0]
            C /= cnt
            R2 = np.mean([np.mean(np.abs(Ra)**2, axis=(0, 2)) / N for Ra in R_list], axis=0)
            return float(np.max(np.abs(C) / np.sqrt(np.outer(np.diag(S_ref), np.maximum(R2, 1e-18)))))

        orth_ana_md = check_orth(Rp_ana_ms, rho_mf, S_k_md)
        orth_ana_bd = check_orth(Rp_ana_bs, rho_bs, S_k_bd)
        orth_old_md = check_orth(Rp_old_ms, rho_mf, S_k_md)

        def gram_schmidt(H_list, rh_list, S_inv_ref):
            C = np.zeros((Ns, Ns), dtype=np.complex128); cnt = 0
            for Ha, rha in zip(H_list, rh_list):
                C += np.einsum("tak,tbk->ab", Ha, np.conj(rha)) / (N * nk); cnt += Ha.shape[0]
            P = (C / cnt) @ S_inv_ref
            return [Ha - np.einsum("ab,tbk->tak", P, rha) for Ha, rha in zip(H_list, rh_list)], P

        RpQ_mf, P_emp_md = gram_schmidt(hp_mf, rho_mf, S_inv_md)
        RpQ_ms = [hp - np.einsum("ab,tbk->tak", P_emp_md, rh) for hp, rh in zip(hp_ms, rho_ms)]
        Rc2Q_mf, Pc2_md = gram_schmidt(hc2_mf, rho_mf, S_inv_md)
        Rc2Q_ms = [hc - np.einsum("ab,tbk->tak", Pc2_md, rh) for hc, rh in zip(hc2_ms, rho_ms)]

        RpQ_bs, P_emp_bd = gram_schmidt(hp_bs, rho_bs, S_inv_bd)
        RpQ_bf = [hp - np.einsum("ab,tbk->tak", P_emp_bd, rh) for hp, rh in zip(hp_bf, rho_bf)]
        Rc2Q_bs, Pc2_bd = gram_schmidt(hc2_bs, rho_bs, S_inv_bd)
        Rc2Q_bf = [hc - np.einsum("ab,tbk->tak", Pc2_bd, rh) for hc, rh in zip(hc2_bf, rho_bf)]

        RN_ms = [rp + rk for rp, rk in zip(RpQ_ms, rk_ms)]
        RN_mf = [rp + rk for rp, rk in zip(RpQ_mf, rk_mf)]

        # Multi-origin FFT for ALL MD curves (short AND full!)
        Mpp_ms = corr_multi_origin_list(RpQ_ms, RpQ_ms, nl_md_s, N, nk) / norm_mat[None, :, :]
        Mkk_ms = corr_multi_origin_list(rk_ms, rk_ms, nl_md_s, N, nk) / norm_mat[None, :, :]
        Mkp_ms = 0.5 * (corr_multi_origin_list(rk_ms, RpQ_ms, nl_md_s, N, nk) + corr_multi_origin_list(RpQ_ms, rk_ms, nl_md_s, N, nk)) / norm_mat[None, :, :]
        Mun_ms = Mpp_ms + Mkk_ms + 2.0 * Mkp_ms
        Moff_or_ms = corr_multi_origin_list(Rc2Q_ms, Rc2Q_ms, nl_md_s, N, nk) / norm_mat[None, :, :]
        Moff_rr_ms = corr_multi_origin_list(hc2_ms, hc2_ms, nl_md_s, N, nk) / norm_mat[None, :, :]
        W_ms = corr_multi_origin_list(jL_ms, RN_ms, nl_md_s, N, nk) / J_diag[None, None, :]

        Mpp_mf = corr_multi_origin_list(RpQ_mf, RpQ_mf, nl_md_f, N, nk) / norm_mat[None, :, :]
        Mkk_mf = corr_multi_origin_list(rk_mf, rk_mf, nl_md_f, N, nk) / norm_mat[None, :, :]
        Mkp_mf = 0.5 * (corr_multi_origin_list(rk_mf, RpQ_mf, nl_md_f, N, nk) + corr_multi_origin_list(RpQ_mf, rk_mf, nl_md_f, N, nk)) / norm_mat[None, :, :]
        Mun_mf = Mpp_mf + Mkk_mf + 2.0 * Mkp_mf
        Moff_or_mf = corr_multi_origin_list(Rc2Q_mf, Rc2Q_mf, nl_md_f, N, nk) / norm_mat[None, :, :]
        Moff_rr_mf = corr_multi_origin_list(hc2_mf, hc2_mf, nl_md_f, N, nk) / norm_mat[None, :, :]
        W_mf = corr_multi_origin_list(jL_mf, RN_mf, nl_md_f, N, nk) / J_diag[None, None, :]

        def merge_md(As, Af):
            out = np.empty((len(t_md_comb), Ns, Ns))
            m_s = t_md_comb <= t_md_short[-1]
            out[m_s] = interp_mat_vec(t_md_comb[m_s], t_md_short, As)
            out[~m_s] = interp_mat_vec(t_md_comb[~m_s], t_md_full, Af)
            return out

        F_md_use = merge_md(F_md_s, F_md_f)
        Mun_md_use = merge_md(Mun_ms, Mun_mf)
        Mpp_md_use = merge_md(Mpp_ms, Mpp_mf)
        Mkk_md_use = merge_md(Mkk_ms, Mkk_mf)
        Mkp_md_use = merge_md(Mkp_ms, Mkp_mf)
        Moff_or_md_use = merge_md(Moff_or_ms, Moff_or_mf)
        Moff_rr_md_use = merge_md(Moff_rr_ms, Moff_rr_mf)
        W_md_use = merge_md(W_ms, W_mf)

        # Brownian short (multi-origin FFT) + full (log-linear)
        Mun_bs = corr_multi_origin_list(RpQ_bs, RpQ_bs, nl_bd_s, N, nk) / norm_mat[None, :, :]
        Moff_or_bs = corr_multi_origin_list(Rc2Q_bs, Rc2Q_bs, nl_bd_s, N, nk) / norm_mat[None, :, :]
        Moff_rr_bs = corr_multi_origin_list(hc2_bs, hc2_bs, nl_bd_s, N, nk) / norm_mat[None, :, :]

        # Complex multi-origin <rho^*(0) R^pot(t)> / N for exact W^B(t)
        def corr_complex_fft(A_list, B_list, n_lags):
            nt = A_list[0].shape[0]; nfft = 1 << (2 * nt - 1).bit_length()
            counts = np.arange(nt, nt - n_lags, -1, dtype=np.float64)
            out = np.zeros((n_lags, Ns, Ns), dtype=np.complex128)
            for A, B in zip(A_list, B_list):
                FA = np.fft.fft(A, n=nfft, axis=0); FB = np.fft.fft(B, n=nfft, axis=0)
                for a in range(Ns):
                    for b in range(Ns):
                        cc = np.fft.ifft(np.conj(FA[:, a, :]) * FB[:, b, :], axis=0)[:n_lags]
                        out[:, a, b] += np.sum(cc, axis=1) / (counts * N * nk)
            return out / len(A_list)

        C_rh_Rp_bs = corr_complex_fft(rho_bs, RpQ_bs, nl_bd_s)
        M_un_bs_phys = (k_mean * k_mean * D_sp)[None, :, None] * Mun_bs
        corr_rh_RB_bs = np.real((1j * k_mean * D_sp / vth2)[None, None, :] * C_rh_Rp_bs)
        W_bs = M_un_bs_phys - ((k_mean * k_mean * D_sp * x)[None, :, None] / H_diag[None, None, :]) * np.einsum("ag,tgb->tab", S_inv_bd, corr_rh_RB_bs)

        Mun_bf = corr_single_origin_list(RpQ_bf, RpQ_bf, N, nk) / norm_mat[None, :, :]
        Moff_or_bf = corr_single_origin_list(Rc2Q_bf, Rc2Q_bf, N, nk) / norm_mat[None, :, :]
        Moff_rr_bf = corr_single_origin_list(hc2_bf, hc2_bf, N, nk) / norm_mat[None, :, :]

        def splice_bd(A_s, A_f):
            out = A_f.copy(); m = t_bd_full <= 0.75 * t_bd_short[-1]
            if np.any(m): out[m] = interp_mat_vec(t_bd_full[m], t_bd_short, A_s)
            return out

        F_bd_use = splice_bd(F_bd_s, F_bd_f)
        Mun_bd_use = splice_bd(Mun_bs, Mun_bf)
        Moff_or_bd_use = splice_bd(Moff_or_bs, Moff_or_bf)
        Moff_rr_bd_use = splice_bd(Moff_rr_bs, Moff_rr_bf)

        # ---- Exact Volterra Inversion & GLE Recovery Check ----
        scale_md = (k_mean * k_mean * vth2)[None, :, None]
        scale_bd = (k_mean * k_mean * D_sp)[None, :, None]
        Omega2 = (k_mean * k_mean) * np.diag(J_diag) @ S_inv_md
        H_mat = np.diag(H_diag)
        M_ex_ms_phys = solve_volterra_matrix(t_md_short, Mun_ms * scale_md, W_ms, sign=-1.0)
        M_ex_bs_phys = solve_volterra_matrix(t_bd_short, M_un_bs_phys, W_bs, sign=+1.0)
        F_rec_ms = solve_gle_newtonian_matrix(t_md_short, M_ex_ms_phys, S_k_md, Omega2)
        F_rec_bs = solve_gle_brownian_matrix(t_bd_short, M_ex_bs_phys, S_k_bd, H_mat)
        gle_rec_err_md = float(np.max(np.abs(F_rec_ms - F_md_s)) / np.max(np.abs(S_k_md)))
        gle_rec_err_bd = float(np.max(np.abs(F_rec_bs - F_bd_s)) / np.max(np.abs(S_k_bd)))

        # ---- Continuum MCT^(2) + Exact Dynamical Split-Half c^(3) ----
        Mmct2_md, q_int, FA_md_q, FB_md_q = compute_continuum_mct2(
            k_mean, rho, x, Ns, T, masses, zetas, k_grid, S_grid, c2_k,
            q_shells_grid, Fqt_md_A, Fqt_md_B, t_md_comb, is_md=True, mid=mid
        )
        Mmct2_bd, _, FA_bd_q, FB_bd_q = compute_continuum_mct2(
            k_mean, rho, x, Ns, T, masses, zetas, k_grid, S_grid, c2_k,
            q_shells_grid, Fqt_bd_A, Fqt_bd_B, t_bd_full, is_md=False, mid=mid
        )
        dM_c3_md, dM_c3_bd = compute_exact_c3_dynamical(
            snaps_A, snaps_B, sp, Ns, rho, x, L, k_mean,
            q_int, FA_md_q, FB_md_q, FA_bd_q, FB_bd_q, q_max_c3=12.0
        )
        Mmct3_md = Mmct2_md + dM_c3_md
        Mmct3_bd = Mmct2_bd + dM_c3_bd

        # ---- GLE Integration for tau_alpha (NO positivity clamp in MD so negative acoustic dips survive!) ----
        phi_tot_md_sim = np.sum(F_md_use, axis=(1, 2)) / np.sum(S_k_md)
        phi_tot_bd_sim = np.sum(F_bd_use, axis=(1, 2)) / np.sum(S_k_bd)
        phi_00_md_sim = F_md_use[:, 0, 0] / S_k_md[0, 0]
        phi_00_bd_sim = F_bd_use[:, 0, 0] / S_k_bd[0, 0]

        # In BD, exact MCT kernel is PSD at all t (only clean tiny late-time split-half noise)
        def clean_bd_psd(M_k):
            out = np.zeros_like(M_k); sqx = np.sqrt(x)
            for it in range(M_k.shape[0]):
                Ms = M_k[it] * (sqx[None, :] / sqx[:, None]); Ms = 0.5 * (Ms + Ms.T)
                ev, V = np.linalg.eigh(Ms); ev = np.maximum(ev, 0.0)
                out[it] = (V @ np.diag(ev) @ V.T) * (sqx[:, None] / sqx[None, :])
            return out

        def solve_bd_extended(M_k):
            K_use = clean_bd_psd(M_k) * scale_bd
            F_b = solve_gle_brownian_matrix(t_bd_full, K_use, S_k_bd, H_mat)
            phi_b = np.sum(F_b, axis=(1, 2)) / np.sum(S_k_bd)
            if phi_b[-1] > math.exp(-1.0):
                t_ext = np.unique(np.concatenate([
                    t_bd_full,
                    np.geomspace(t_bd_full[-1], 4.0 * t_bd_full[-1], 60)[1:]
                ]))
                K_ext = interp_mat_vec(t_ext, t_bd_full, K_use)
                K_ext[t_ext > t_bd_full[-1]] = 0.0
                F_b = solve_gle_brownian_matrix(t_ext, K_ext, S_k_bd, H_mat)
                return t_ext, F_b
            return t_bd_full, F_b

        t_m2_md, F_m2_md = solve_gle_newtonian_refined(t_md_comb, Mmct2_md * scale_md, S_k_md, Omega2)
        t_m3_md, F_m3_md = solve_gle_newtonian_refined(t_md_comb, Mmct3_md * scale_md, S_k_md, Omega2)
        t_m2_bd, F_m2_bd = solve_bd_extended(Mmct2_bd)
        t_m3_bd, F_m3_bd = solve_bd_extended(Mmct3_bd)

        # Newtonian unprojected resonance test using clean multi-origin Mun_md_use vs Mpp_md_use!
        # Evaluate on Nyquist-resolved trajectories (om_max * dt_full < 1.5) with gentle Hann taper
        # on the final 25% of t_md_comb to suppress finite-sample tail aliasing at omega = Omega.
        om_min = float(np.sqrt(np.min(np.real(np.linalg.eigvals(Omega2)))))
        om_max = float(np.sqrt(np.max(np.real(np.linalg.eigvals(Omega2)))))
        dt_full_md = float(t_md_comb[-1] - t_md_comb[-2])
        if om_max * dt_full_md < 1.5:
            t_win = np.where(
                t_md_comb < 0.75 * t_md_comb[-1], 1.0,
                0.5 * (1.0 + np.cos(math.pi * (t_md_comb - 0.75 * t_md_comb[-1]) / (0.25 * t_md_comb[-1])))
            )
            t_res_end = min(float(t_md_comb[-1]) * 1.5, max(float(t_md_comb[-1]), 40.0 / om_min))
            t_win_end = min(t_res_end, 40.0 / om_min)
            t_res_grid = np.unique(np.concatenate([
                t_md_short[t_md_short <= t_win_end],
                np.linspace(0.0, t_win_end, 1200)
            ]))
            Mun_res = interp_mat_vec(t_res_grid, t_md_comb, (Mun_md_use * t_win[:, None, None]) * scale_md)
            Mpp_res = interp_mat_vec(t_res_grid, t_md_comb, (Mpp_md_use * t_win[:, None, None]) * scale_md)
            Mun_res[t_res_grid > t_md_comb[-1]] = 0.0
            Mpp_res[t_res_grid > t_md_comb[-1]] = 0.0
            F_un_md = solve_gle_newtonian_matrix(t_res_grid, Mun_res, S_k_md, Omega2)
            F_pp_md = solve_gle_newtonian_matrix(t_res_grid, Mpp_res, S_k_md, Omega2)
            mask_tail = t_res_grid >= 0.55 * t_win_end
            res_std_un = float(np.std(F_un_md[mask_tail, 0, 0] / S_k_md[0, 0]))
            res_std_pp = float(np.std(F_pp_md[mask_tail, 0, 0] / S_k_md[0, 0]))
        else:
            res_std_un = None
            res_std_pp = None

        tau_tot_md_sim = get_tau_e(t_md_comb, phi_tot_md_sim)
        tau_tot_md_m2  = get_tau_e(t_m2_md, np.sum(F_m2_md, axis=(1, 2)) / np.sum(S_k_md))
        tau_tot_md_m3  = get_tau_e(t_m3_md, np.sum(F_m3_md, axis=(1, 2)) / np.sum(S_k_md))

        tau_tot_bd_sim = get_tau_e(t_bd_full, phi_tot_bd_sim)
        tau_tot_bd_m2  = get_tau_e(t_m2_bd, np.sum(F_m2_bd, axis=(1, 2)) / np.sum(S_k_bd))
        tau_tot_bd_m3  = get_tau_e(t_m3_bd, np.sum(F_m3_bd, axis=(1, 2)) / np.sum(S_k_bd))

        tau_00_md_sim = get_tau_e(t_md_comb, phi_00_md_sim)
        tau_00_md_m2  = get_tau_e(t_m2_md, F_m2_md[:, 0, 0] / S_k_md[0, 0])
        tau_00_md_m3  = get_tau_e(t_m3_md, F_m3_md[:, 0, 0] / S_k_md[0, 0])

        tau_00_bd_sim = get_tau_e(t_bd_full, phi_00_bd_sim)
        tau_00_bd_m2  = get_tau_e(t_m2_bd, F_m2_bd[:, 0, 0] / S_k_bd[0, 0])
        tau_00_bd_m3  = get_tau_e(t_m3_bd, F_m3_bd[:, 0, 0] / S_k_bd[0, 0])

        # Pure dynamic factorization on structural cage band!
        phi_00_mf = F_md_f[:, 0, 0] / S_k_md[0, 0]
        i_md_70 = int(np.argmin(np.abs(phi_00_mf - 0.70)))
        i_md_50 = int(np.argmin(np.abs(phi_00_mf - 0.50)))
        i_bd_70 = int(np.argmin(np.abs(phi_00_bd_sim - 0.70)))
        i_bd_50 = int(np.argmin(np.abs(phi_00_bd_sim - 0.50)))
        k_pk_band = 7.0 if mid != 3 else 7.9
        fact_md_rat, fact_md_rel0 = compute_pure_factorization([r["p_md_full"] for r in res], sp, Ns, L, kvecs, kmags, k_grid, c2_k, [0, i_md_70, i_md_50], k_pk_band)
        fact_bd_rat, fact_bd_rel0 = compute_pure_factorization([r["p_bd_full"] for r in res], sp, Ns, L, kvecs, kmags, k_grid, c2_k, [0, i_bd_70, i_bd_50], k_pk_band)

        # ---- Table 1 & Table 2 Summary Numbers (Component 00) ----
        mN0 = float(Mun_mf[0, 0, 0]); mp0 = float(Mpp_mf[0, 0, 0]); mk0 = float(Mkk_mf[0, 0, 0])
        mB0 = float(Mun_bs[0, 0, 0])
        moff0 = float(0.5 * (Moff_or_mf[0, 0, 0] + Moff_or_bs[0, 0, 0]))
        moff_rr0 = float(0.5 * (Moff_rr_mf[0, 0, 0] + Moff_rr_bs[0, 0, 0]))
        mmct2_0 = float(Mmct2_md[0, 0, 0]); mmct3_0 = float(Mmct3_md[0, 0, 0])
        f_kin = mk0 / mN0
        R_stat = moff0 / mp0
        e_stat_bd = (moff0 - mB0) / mB0
        e_diag_bd = (mmct2_0 - moff0) / mB0
        e_net_bd  = (mmct2_0 - mB0) / mB0
        C0_bd = (abs(e_stat_bd) + abs(e_diag_bd)) / max(abs(e_net_bd), 1e-12)
        e_stat_md = (moff0 - mN0) / mN0
        e_diag_md = (mmct2_0 - moff0) / mN0
        e_net_md  = (mmct2_0 - mN0) / mN0
        C0_md = (abs(e_stat_md) + abs(e_diag_md)) / max(abs(e_net_md), 1e-12)

        i_rec = int(np.argmin(Mun_ms[:, 0, 0]))
        min_Mun = float(Mun_ms[i_rec, 0, 0])
        min_2Mkp = float(np.min(2.0 * Mkp_ms[:, 0, 0]))
        Moff_rec = float(Moff_or_ms[i_rec, 0, 0])
        I_un_md = float(np.trapezoid(Mun_md_use[:, 0, 0], t_md_comb))
        I_kk_md = float(np.trapezoid(Mkk_md_use[:, 0, 0], t_md_comb))
        I_2kp_md = float(np.trapezoid(2.0 * Mkp_md_use[:, 0, 0], t_md_comb))
        net_cur_frac = (I_kk_md + I_2kp_md) / max(abs(I_un_md), 1e-12)

        # c3 shifts at t=0, phi=0.50, and time-integrated (both MD & BD)
        i_md_c50 = int(np.argmin(np.abs(phi_00_md_sim - 0.50)))
        c3_t0 = float((Mmct2_md[0, 0, 0] - Mmct3_md[0, 0, 0]) / max(abs(Mmct3_md[0, 0, 0]), 1e-12))
        c3_md_50 = float((Mmct2_md[i_md_c50, 0, 0] - Mmct3_md[i_md_c50, 0, 0]) / max(abs(Mmct3_md[i_md_c50, 0, 0]), 1e-12))
        c3_bd_50 = float((Mmct2_bd[i_bd_50, 0, 0] - Mmct3_bd[i_bd_50, 0, 0]) / max(abs(Mmct3_bd[i_bd_50, 0, 0]), 1e-12))
        I_m2_md = float(np.trapezoid(Mmct2_md[:, 0, 0], t_md_comb))
        I_m3_md = float(np.trapezoid(Mmct3_md[:, 0, 0], t_md_comb))
        I_m2_bd = float(np.trapezoid(Mmct2_bd[:, 0, 0], t_bd_full))
        I_m3_bd = float(np.trapezoid(Mmct3_bd[:, 0, 0], t_bd_full))
        c3_int_md = (I_m2_md - I_m3_md) / max(abs(I_m3_md), 1e-12)
        c3_int_bd = (I_m2_bd - I_m3_bd) / max(abs(I_m3_bd), 1e-12)

        npz_path = os.path.join(out_dir, f"kernels_{key_suffix}.npz")
        np.savez_compressed(
            npz_path,
            t_md_short=t_md_short, t_md_full=t_md_comb,
            t_bd_short=t_bd_short, t_bd_full=t_bd_full,
            F_md_short=F_md_s, F_md_full=F_md_use,
            F_bd_short=F_bd_s, F_bd_full=F_bd_use,
            S_k_md=S_k_md, S_k_bd=S_k_bd,
            Mun_md_short=Mun_ms, Mpp_md_short=Mpp_ms, Mkk_md_short=Mkk_ms, Mkp_md_short=Mkp_ms,
            Moff_or_md_short=Moff_or_ms, Moff_rr_md_short=Moff_rr_ms, W_md_short=W_ms,
            Mun_md_full=Mun_md_use, Mpp_md_full=Mpp_md_use, Mkk_md_full=Mkk_md_use, Mkp_md_full=Mkp_md_use,
            Moff_or_md_full=Moff_or_md_use, Moff_rr_md_full=Moff_rr_md_use, W_md_full=W_md_use,
            Mun_bd_short=Mun_bs, Moff_or_bd_short=Moff_or_bs, Moff_rr_bd_short=Moff_rr_bs, W_bd_short=W_bs,
            Mun_bd_full=Mun_bd_use, Moff_or_bd_full=Moff_or_bd_use, Moff_rr_bd_full=Moff_rr_bd_use,
            Mmct2_md=Mmct2_md, Mmct3_md=Mmct3_md, dM_c3_md=dM_c3_md,
            Mmct2_bd=Mmct2_bd, Mmct3_bd=Mmct3_bd, dM_c3_bd=dM_c3_bd,
            r_grid=r_grid, g_all=g_all, g_md=g_md, g_bd=g_bd, c2p_on_r=c2p_on_r, bare_on_r=bare_on_r,
            k_grid=k_grid, S_grid=S_grid, c2_k=c2_k,
            meta=np.array([k_mean, T, rho, float(N), float(Ns), float(mid), rc_gcm]),
            x=x, masses=masses, zetas=zetas,
        )

        rec = {
            "key": key_suffix, "model": name.split("_")[0], "T": T, "rho": rho, "N": N, "Ns": Ns,
            "k_mean": k_mean, "n_ens": n_kept, "n_cryst": n_cryst, "q6_max": q6_max_kept,
            "dE_rel": dE_rel, "T_md": T_md_mean, "g_rmse": g_rmse, "S_match": S_match,
            "Z12": Z12, "g_pk12": g_pk12, "rpa_ratio": None if math.isnan(rpa_ratio) else rpa_ratio,
            "orth_ana_md": orth_ana_md, "orth_ana_bd": orth_ana_bd, "orth_old_md": orth_old_md,
            "gle_rec_err_md": gle_rec_err_md, "gle_rec_err_bd": gle_rec_err_bd,
            "mN0": mN0, "mp0": mp0, "mk0": mk0, "mB0": mB0,
            "sum_rule_rel_err": abs(mN0 - (2.0 + mB0)) / mN0,
            "f_kin": f_kin, "R_F_0": R_F_0, "R_F_tot": R_F_tot,
            "moff0": moff0, "moff_rr0": moff_rr0, "R_stat": R_stat,
            "mmct2_0": mmct2_0, "mmct3_0": mmct3_0,
            "e_stat_bd": e_stat_bd, "e_diag_bd": e_diag_bd, "e_net_bd": e_net_bd, "C0_bd": C0_bd,
            "e_stat_md": e_stat_md, "e_diag_md": e_diag_md, "e_net_md": e_net_md, "C0_md": C0_md,
            "fact_md_t0": fact_md_rat[0], "fact_md_70": fact_md_rat[1], "fact_md_50": fact_md_rat[2],
            "fact_bd_t0": fact_bd_rat[0], "fact_bd_70": fact_bd_rat[1], "fact_bd_50": fact_bd_rat[2],
            "fact_md_rel0_50": fact_md_rel0[2], "fact_bd_rel0_50": fact_bd_rel0[2],
            "min_Mun": min_Mun, "min_2Mkp": min_2Mkp, "Moff_rec": Moff_rec,
            "I_un_md": I_un_md, "I_kk_md": I_kk_md, "I_2kp_md": I_2kp_md, "net_cur_frac": net_cur_frac,
            "res_std_un": res_std_un, "res_std_pp": res_std_pp,
            "c3_t0": c3_t0, "c3_md_50": c3_md_50, "c3_bd_50": c3_bd_50,
            "c3_int_md": c3_int_md, "c3_int_bd": c3_int_bd,
            "phi_end_md": float(phi_tot_md_sim[-1]), "phi_end_bd": float(phi_tot_bd_sim[-1]),
            "tau_tot_md_sim": tau_tot_md_sim, "tau_tot_md_m2": tau_tot_md_m2, "tau_tot_md_m3": tau_tot_md_m3,
            "err_tot_md_m2": tau_tot_md_m2 / tau_tot_md_sim - 1.0,
            "err_tot_md_m3": tau_tot_md_m3 / tau_tot_md_sim - 1.0,
            "tau_tot_bd_sim": tau_tot_bd_sim, "tau_tot_bd_m2": tau_tot_bd_m2, "tau_tot_bd_m3": tau_tot_bd_m3,
            "err_tot_bd_m2": tau_tot_bd_m2 / tau_tot_bd_sim - 1.0,
            "err_tot_bd_m3": tau_tot_bd_m3 / tau_tot_bd_sim - 1.0,
            "tau_00_md_sim": tau_00_md_sim, "tau_00_md_m2": tau_00_md_m2, "tau_00_md_m3": tau_00_md_m3,
            "tau_00_bd_sim": tau_00_bd_sim, "tau_00_bd_m2": tau_00_bd_m2, "tau_00_bd_m3": tau_00_bd_m3,
        }
        summaries.append(rec)

        print(f"  -> [{key_suffix}] ({time.time()-t_k:.1f}s) k={k_mean:.2f} | MD={mN0:.2f} ({mp0:.2f}+{mk0:.2f}, f_kin={100*f_kin:.1f}%) vs BD={mB0:.2f} (err={100*rec['sum_rule_rel_err']:.2f}%)")
        print(f"     orth(Req3): MD={orth_ana_md:.4f}, BD={orth_ana_bd:.4f} (vs old={orth_old_md:.4f}) | GLE rec err: MD={gle_rec_err_md:.2e}, BD={gle_rec_err_bd:.2e}")
        print(f"     Static/Diag: off_or={moff0:.2f}, R_stat={R_stat:.2f}x (R_F0={R_F_0:.2f}x), mct2={mmct2_0:.2f} | e_stat={100*e_stat_bd:+.0f}%, e_diag={100*e_diag_bd:+.0f}%, e_net={100*e_net_bd:+.1f}% | C0_BD={C0_bd:.1f}x")
        print(f"     Fact (mct/gmct): MD[0,70,50]=[{fact_md_rat[0]:.3f},{fact_md_rat[1]:.3f},{fact_md_rat[2]:.3f}] | BD=[{fact_bd_rat[0]:.3f},{fact_bd_rat[1]:.3f},{fact_bd_rat[2]:.3f}]")
        res_str = f"un={res_std_un:.3f} vs pp={res_std_pp:.3f}" if res_std_un is not None else "N/A (coarse full grid)"
        print(f"     Recoil/Res : minMun={min_Mun:.2f}, min2kp={min_2Mkp:.2f}, Moff(rec)={Moff_rec:.2f}, netCur={100*net_cur_frac:+.1f}% | res_std: {res_str}")
        print(f"     c3 (00)    : t0={100*c3_t0:+.1f}%, phi50(MD/BD)={100*c3_md_50:+.1f}%/{100*c3_bd_50:+.1f}%, int(MD/BD)={100*c3_int_md:+.1f}%/{100*c3_int_bd:+.1f}%")
        print(f"     tau_tot MD : sim={tau_tot_md_sim:.3f} -> mct3={tau_tot_md_m3:.3f} ({100*rec['err_tot_md_m3']:+.1f}%) -> mct2={tau_tot_md_m2:.3f} ({100*rec['err_tot_md_m2']:+.1f}%)")
        print(f"     tau_tot BD : sim={tau_tot_bd_sim:.3f} -> mct3={tau_tot_bd_m3:.3f} ({100*rec['err_tot_bd_m3']:+.1f}%) -> mct2={tau_tot_bd_m2:.3f} ({100*rec['err_tot_bd_m2']:+.1f}%)")

    return summaries


def get_all_configs():
    return [
        # 1. GCM (ultra-fragile, rho=1.00, converged dt_bd=0.02!)
        {
            "name": "GCM_T1e3", "mid": 0, "N": 216, "Ns": 1, "rho": 1.00, "T": 1.0e-3,
            "x": [1.0], "masses": [1.0], "zetas": [1.0], "rc_gcm": 2.95, "k_targets": [6.86],
            "n_ens": 20, "seed_base": 11000,
            "dt_eq": 0.15, "n_eq": 3500, "n_stat": 3200, "gamma": 0.30,
            "dt_md": 0.15, "n_short_md": 110, "stride_short_md": 2, "n_full_md_frames": 240, "t_max_md": 150.0,
            "dt_bd": 0.02, "n_short_bd": 110, "stride_short_bd": 12, "t_lin_bd": 20.0, "t_max_bd": 1000.0,
        },
        {
            "name": "GCM_T5e4", "mid": 0, "N": 216, "Ns": 1, "rho": 1.00, "T": 5.0e-4,
            "x": [1.0], "masses": [1.0], "zetas": [1.0], "rc_gcm": 2.95, "k_targets": [6.86],
            "n_ens": 24, "seed_base": 12000,
            "dt_eq": 0.15, "n_eq": 6000, "n_stat": 4800, "gamma": 0.25,
            "dt_md": 0.15, "n_short_md": 110, "stride_short_md": 2, "n_full_md_frames": 240, "t_max_md": 320.0,
            "dt_bd": 0.015, "n_short_bd": 110, "stride_short_bd": 20, "t_lin_bd": 30.0, "t_max_bd": 3200.0,
        },
        {
            "name": "GCM_T44e5", "mid": 0, "N": 216, "Ns": 1, "rho": 1.00, "T": 4.4e-4,
            "x": [1.0], "masses": [1.0], "zetas": [1.0], "rc_gcm": 2.95, "k_targets": [6.86],
            "n_ens": 24, "seed_base": 13000,
            "dt_eq": 0.15, "n_eq": 8000, "n_stat": 5600, "gamma": 0.25,
            "dt_md": 0.15, "n_short_md": 110, "stride_short_md": 2, "n_full_md_frames": 240, "t_max_md": 450.0,
            "dt_bd": 0.015, "n_short_bd": 110, "stride_short_bd": 20, "t_lin_bd": 35.0, "t_max_bd": 5200.0,
        },
        # 2. WCA (dense fluid benchmark of 2307.03443)
        {
            "name": "WCA_T100", "mid": 1, "N": 216, "Ns": 1, "rho": 0.95, "T": 1.00,
            "x": [1.0], "masses": [1.0], "zetas": [1.0], "k_targets": [7.01],
            "n_ens": 24, "seed_base": 21000,
            "dt_eq": 0.004, "n_eq": 3000, "n_stat": 3200, "gamma": 2.0,
            "dt_md": 0.004, "n_short_md": 110, "stride_short_md": 2, "n_full_md_frames": 240, "t_max_md": 5.5,
            "dt_bd": 5.0e-5, "n_short_bd": 110, "stride_short_bd": 4, "t_lin_bd": 0.02, "t_max_bd": 1.4,
        },
        # 3. 2:1 KALJ (fragile benchmark of 2408.11579)
        {
            "name": "KALJ_T140", "mid": 2, "N": 216, "Ns": 2, "rho": 1.40, "T": 1.40,
            "x": [2.0 / 3.0, 1.0 / 3.0], "masses": [1.0, 1.0], "zetas": [1.0, 1.0], "k_targets": [7.68],
            "n_ens": 24, "seed_base": 31000,
            "dt_eq": 0.004, "n_eq": 5000, "n_stat": 3200, "gamma": 2.0,
            "dt_md": 0.004, "n_short_md": 110, "stride_short_md": 2, "n_full_md_frames": 240, "t_max_md": 7.5,
            "dt_bd": 5.0e-5, "n_short_bd": 110, "stride_short_bd": 4, "t_lin_bd": 0.02, "t_max_bd": 1.8,
        },
        {
            "name": "KALJ_T080", "mid": 2, "N": 216, "Ns": 2, "rho": 1.40, "T": 0.80,
            "x": [2.0 / 3.0, 1.0 / 3.0], "masses": [1.0, 1.0], "zetas": [1.0, 1.0], "k_targets": [7.68],
            "n_ens": 24, "seed_base": 32000,
            "dt_eq": 0.004, "n_eq": 20000, "n_stat": 6400, "gamma": 2.0,
            "dt_md": 0.004, "n_short_md": 110, "stride_short_md": 2, "n_full_md_frames": 240, "t_max_md": 70.0,
            "dt_bd": 5.0e-5, "n_short_bd": 110, "stride_short_bd": 4, "t_lin_bd": 0.04, "t_max_bd": 11.0,
        },
        # 4. 1:2 NTW (strong tetrahedral network, 0906.1684; BOTH FSDP k=5.05 and main k=7.97)
        {
            "name": "NTW_T080", "mid": 3, "N": 216, "Ns": 2, "rho": 1.655, "T": 0.80,
            "x": [1.0 / 3.0, 2.0 / 3.0], "masses": [1.0, 0.57], "zetas": [1.0, 0.57], "k_targets": [5.05, 7.97],
            "n_ens": 24, "seed_base": 41000,
            "dt_eq": 0.003, "n_eq": 6000, "n_stat": 4000, "gamma": 2.0,
            "dt_md": 0.0025, "n_short_md": 110, "stride_short_md": 2, "n_full_md_frames": 240, "t_max_md": 9.0,
            "dt_bd": 2.5e-5, "n_short_bd": 110, "stride_short_bd": 4, "t_lin_bd": 0.02, "t_max_bd": 2.0,
        },
        {
            "name": "NTW_T045", "mid": 3, "N": 216, "Ns": 2, "rho": 1.655, "T": 0.45,
            "x": [1.0 / 3.0, 2.0 / 3.0], "masses": [1.0, 0.57], "zetas": [1.0, 0.57], "k_targets": [5.05, 7.97],
            "n_ens": 24, "seed_base": 42000,
            "dt_eq": 0.003, "n_eq": 20000, "n_stat": 6400, "gamma": 2.0,
            "dt_md": 0.0025, "n_short_md": 110, "stride_short_md": 2, "n_full_md_frames": 240, "t_max_md": 65.0,
            "dt_bd": 3.0e-5, "n_short_bd": 110, "stride_short_bd": 4, "t_lin_bd": 0.03, "t_max_bd": 11.0,
        },
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", default=None, help="Run only specific state names")
    parser.add_argument("--workers", type=int, default=min(24, os.cpu_count() or 1), help="Worker processes")
    parser.add_argument("--out-json", type=str, default=None, help="Override summary JSON path")
    args = parser.parse_args()

    t_start = time.time()
    n_workers = max(1, min(args.workers, os.cpu_count() or 1))

    d = np.zeros((4, 3)); dsp = np.zeros(4, dtype=np.int64); dm = np.ones(4)
    rg = np.linspace(0.1, 2.0, 10); ct = np.zeros((2, 2, 10))
    for mid, ep, sg in [(0, EPS_KA, SIG_KA), (1, EPS_KA, SIG_KA), (2, EPS_KA, SIG_KA), (3, EPS_NTW, SIG_NTW)]:
        _ = equil_baoab_snaps(mid, d.copy(), d.copy(), dsp, dm, 5.0, 2.0, ep, sg, 1.0, 0.01, 2, 2, 1, 1.0, 1)
        _ = run_nve_saved(mid, d.copy(), d.copy(), dsp, dm, 5.0, 2.0, ep, sg, 0.01, np.array([0, 2], dtype=np.int64))
        _ = run_bd_heun_saved(mid, d.copy(), dsp, dm, 5.0, 2.0, ep, sg, 1.0, 1e-4, np.array([0, 2], dtype=np.int64), 1)
    _ = eval_feff_c2(d, dsp, 5.0, 1.0, rg, ct)
    _ = compute_gr_numba(np.zeros((2, 4, 3)), dsp, 2, 5.0, 2.0, 10)
    print(f"JIT warmup done in {time.time()-t_start:.1f}s; starting dissection on {n_workers} cores.")

    configs = get_all_configs()
    if args.only:
        configs = [c for c in configs if c["name"] in args.only]

    all_summaries = []
    out_path = args.out_json or os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "dissection_summary.json")
    # If running subset, preserve existing records not in args.only
    existing = {}
    if args.only and os.path.exists(out_path):
        try:
            for r in json.load(open(out_path)).get("states", []):
                existing[r["key"]] = r
        except Exception:
            pass

    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for cfg in configs:
            recs = process_state(cfg, ex)
            all_summaries.extend(recs)
            for r in recs:
                existing[r["key"]] = r
            # Incremental checkpoint after every state!
            ordered_keys = []
            for c in get_all_configs():
                if len(c["k_targets"]) == 1:
                    ordered_keys.append(c["name"])
                else:
                    for k0 in sorted([k for k in existing if k.startswith(c["name"] + "_")]):
                        ordered_keys.append(k0)
            merged = [existing[k] for k in ordered_keys if k in existing]
            for k, v in existing.items():
                if k not in ordered_keys:
                    merged.append(v)
            with open(out_path, "w") as f:
                json.dump({"states": merged, "wall_time_s": time.time() - t_start}, f, indent=2)

    print(f"\nDISSECTION COMPLETE in {time.time() - t_start:.1f}s! Saved {out_path}")


if __name__ == "__main__":
    main()
