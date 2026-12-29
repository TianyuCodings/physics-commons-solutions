#!/usr/bin/env python3
"""Deterministic, traceable atomistic data generator for PC-001905.

Generates ALL atomistic glass configurations, quantitative Swap Monte Carlo
equilibration proofs, static local cavity probes (exact unprojected SCHM linear
response, PSD-SCHM, and Frozen Matrix), and strictly held-out athermal
quasistatic shear (AQS) stress-strain benchmarks for both N=1024 (L=32) and
N=400 (L=20) across four parent temperatures Tp in {0.500, 0.160, 0.100, 0.065}.

Outputs written to <script_dir>/data/:
  - configs_n1024.npz         : All 96 minimized N=1024 inherent structures, seeds,
                                chain IDs, elastic moduli (mu, K), fmax, and lambda_min(H_free).
  - configs_n400.npz          : All 80 N=400 glasses (BOTH pre-quench equilibrated
                                thermal liquid configs and minimized inherent structures).
  - equilibration_evidence.json: Quantitative equilibration traces at every (N, Tp):
                                e_th(t), e_IS(t), equilibration vs production Fs(k*, t),
                                tau_alpha, diameter autocorrelation C_sigma(t), tau_sigma,
                                MSD, bond-orientational order <|Psi_6|>, low-k partial
                                structure factor S_small(k), snapshot-to-snapshot
                                decorrelation on test chains, plus Swap MC vs Standard MC
                                canonical detailed-balance cross-checks.
  - benchmark_n1024.json.gz   : Full static cavity probe records (32 glasses x 36 cavities)
                                and 64 held-out AQS curves at N=1024.
  - benchmark_n400.json.gz    : Full static cavity probe records (16 glasses x 16 cavities)
                                and 64 held-out AQS curves at N=400.

Usage:
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 generate_data.py --workers 8
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 generate_data.py --smoke --workers 8
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import argparse
import gzip
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from numba import njit

# =============================================================================
# 1. Canonical 2D Continuously Polydisperse Soft-Sphere Glass Former
#    (Ninarello-Berthier-Coslovich PRX 2017; Ozawa et al. PRR 2020; Richard et al. PRM 2020)
# =============================================================================
RC = 1.25
RC2 = RC * RC
C0 = -28.0 / (RC ** 12)
C2 = 48.0 / (RC ** 14)
C4 = -21.0 / (RC ** 16)
EPS_NONADD = 0.2
SIGMA_RATIO = 0.45
SIGMA_MIN = 0.5 * (1.0 + SIGMA_RATIO)
SIGMA_MAX = SIGMA_MIN / SIGMA_RATIO

TPS = [0.500, 0.160, 0.100, 0.065]

# Exact rank-window Swap MC schedule per Tp: (dr_max, n_equil_sweeps, n_sep_sweeps)
# - Train chains (1 snapshot each): run n_equil + n_sep sweeps; diagnostics record both
#   equilibration window [0, n_equil] and stationary production window [n_equil, n_equil + n_sep].
# - Test chains (2 decorrelated snapshots each): snapshot 0 at n_equil, snapshot 1 at n_equil + n_sep,
#   with n_sep >= 8-30 tau_alpha_swap (verified Fs(n_sep) ~ 0, C_sigma(n_sep) << 1).
EQUIL_SCHEDULE = {
    0.500: (0.160,  15000,  5000),
    0.160: (0.090,  35000, 15000),
    0.100: (0.070,  75000, 35000),
    0.065: (0.060, 160000, 80000),
}
P_SWAP = 0.25
RANK_WINDOW_FRAC = 0.25  # rank_K = round(0.25 * N) -> exact detailed balance over diameter ranks
MELT_T = 1.00
MELT_SWEEPS = 5000


def generate_diameters(N, rng):
    u = rng.random(N)
    inv2 = (1.0 / SIGMA_MIN**2) - u * (1.0 / SIGMA_MIN**2 - 1.0 / SIGMA_MAX**2)
    sig = 1.0 / np.sqrt(inv2)
    sig *= 1.0 / np.mean(sig)
    return sig.astype(np.float64)


def initial_positions(N, L, rng):
    ns = int(round(math.sqrt(N)))
    assert ns * ns == N
    gx, gy = np.meshgrid(np.linspace(0.5, L - 0.5, ns), np.linspace(0.5, L - 0.5, ns))
    pos = np.column_stack([gx.ravel(), gy.ravel()]) + 0.05 * rng.standard_normal((N, 2))
    return np.mod(pos, L).astype(np.float64)


# =============================================================================
# 2. Exact Verlet-List Rank-Window Metropolis Swap MC & FIRE 2.0 Minimization
# =============================================================================
@njit
def total_potential_energy(pos, sig, L):
    """Exact total potential energy per particle U/N (periodic box, gamma=0)."""
    N = pos.shape[0]
    halfL = 0.5 * L
    E = 0.0
    for i in range(N):
        xi = pos[i, 0]; yi = pos[i, 1]; si = sig[i]
        for j in range(i + 1, N):
            dx = pos[j, 0] - xi
            if dx > halfL: dx -= L
            elif dx < -halfL: dx += L
            dy = pos[j, 1] - yi
            if dy > halfL: dy -= L
            elif dy < -halfL: dy += L
            sj = sig[j]
            sij = 0.5 * (si + sj) * (1.0 - EPS_NONADD * abs(si - sj))
            x2 = (dx * dx + dy * dy) / (sij * sij)
            if x2 < RC2:
                ix2 = 1.0 / x2
                ix6 = ix2 * ix2 * ix2
                E += ix6 * ix6 + C0 + C2 * x2 + C4 * x2 * x2
    return E / N


@njit
def rank_swap_mc(pos, unw, sig, L, T, n_sweeps, p_swap, dr_max, rank_K, seed):
    """Exact Metropolis Swap Monte Carlo with Verlet neighbor list and symmetric
    rank-window diameter exchanges.

    Detailed balance proof:
      Let rank_to_pid[r] be the bijection mapping sorted diameter rank r in {0..N-1}
      to the particle currently holding diameter sigma_(r). A swap move draws
      (r1, dr) uniformly from {0..N-1} x ({-K..-1} U {+1..+K}) and sets r2 = r1 + dr.
      Out-of-bounds proposals (r2 < 0 or r2 >= N) leave the state unchanged.
      Otherwise diameters of i = rank_to_pid[r1] and j = rank_to_pid[r2] are
      proposed for exchange. Since exchanging sigma_i <-> sigma_j simply exchanges
      rank_to_pid[r1] <-> rank_to_pid[r2], the forward and reverse proposal
      probabilities for any valid pair {r1, r2} are identically 2 / (2 * K * N).
      Direct interaction (i, j) is symmetric under diameter swap and excluded from
      dE. Combined with Metropolis acceptance min(1, exp(-beta * dE)), exact
      detailed balance and ergodicity (for K >= 1) hold identically.
      1 sweep = N attempted MC moves.
    """
    np.random.seed(seed)
    N = pos.shape[0]
    halfL = 0.5 * L
    skin = 0.55
    sig_max = np.max(sig)
    rmax = RC * sig_max + skin
    rmax2 = rmax * rmax
    rc2_max = (RC * sig_max + 1e-6) ** 2
    half_skin2 = (0.48 * skin) ** 2
    max_nb = 64
    nbs = np.empty((N, max_nb), dtype=np.int32)
    nnb = np.empty(N, dtype=np.int32)
    ref = pos.copy()
    ncell = max(3, int(math.floor(L / rmax)))
    inv_cell = ncell / L
    use_cells = (L / ncell >= rmax)
    head = np.empty(ncell * ncell, dtype=np.int32)
    nxt = np.empty(N, dtype=np.int32)
    rank_to_pid = np.argsort(sig).astype(np.int32)
    need_rebuild = True
    beta = 1.0 / T
    acc_tr = 0; att_tr = 0; acc_sw = 0; att_sw = 0

    for _ in range(n_sweeps):
        for _2 in range(N):
            if need_rebuild:
                for i in range(N):
                    ref[i, 0] = pos[i, 0]; ref[i, 1] = pos[i, 1]
                if use_cells:
                    for c in range(ncell * ncell):
                        head[c] = -1
                    for i in range(N):
                        c = (int(math.floor(pos[i, 0] * inv_cell)) % ncell) * ncell + (
                            int(math.floor(pos[i, 1] * inv_cell)) % ncell
                        )
                        nxt[i] = head[c]; head[c] = i
                    for i in range(N):
                        xi = pos[i, 0]; yi = pos[i, 1]
                        cx = int(math.floor(xi * inv_cell)) % ncell
                        cy = int(math.floor(yi * inv_cell)) % ncell
                        cnt = 0
                        for dcx in range(-1, 2):
                            nx = cx + dcx
                            if nx < 0: nx += ncell
                            elif nx >= ncell: nx -= ncell
                            base = nx * ncell
                            for dcy in range(-1, 2):
                                ny = cy + dcy
                                if ny < 0: ny += ncell
                                elif ny >= ncell: ny -= ncell
                                k = head[base + ny]
                                while k != -1:
                                    if k != i:
                                        dx = pos[k, 0] - xi
                                        if dx > halfL: dx -= L
                                        elif dx < -halfL: dx += L
                                        dy = pos[k, 1] - yi
                                        if dy > halfL: dy -= L
                                        elif dy < -halfL: dy += L
                                        if dx * dx + dy * dy < rmax2:
                                            if cnt < max_nb:
                                                nbs[i, cnt] = k
                                                cnt += 1
                                    k = nxt[k]
                        nnb[i] = cnt
                else:
                    for i in range(N):
                        xi = pos[i, 0]; yi = pos[i, 1]
                        cnt = 0
                        for k in range(N):
                            if k != i:
                                dx = pos[k, 0] - xi
                                if dx > halfL: dx -= L
                                elif dx < -halfL: dx += L
                                dy = pos[k, 1] - yi
                                if dy > halfL: dy -= L
                                elif dy < -halfL: dy += L
                                if dx * dx + dy * dy < rmax2:
                                    if cnt < max_nb:
                                        nbs[i, cnt] = k
                                        cnt += 1
                        nnb[i] = cnt
                need_rebuild = False

            if p_swap > 0.0 and np.random.random() < p_swap:
                att_sw += 1
                r1 = np.random.randint(0, N)
                off = np.random.randint(0, 2 * rank_K)
                dr = off - rank_K if off < rank_K else off - rank_K + 1
                r2 = r1 + dr
                if r2 < 0 or r2 >= N:
                    continue
                i = rank_to_pid[r1]; j = rank_to_pid[r2]
                si = sig[i]; sj = sig[j]
                xi = pos[i, 0]; yi = pos[i, 1]
                xj = pos[j, 0]; yj = pos[j, 1]
                dE = 0.0
                ci = nnb[i]
                for m in range(ci):
                    k = nbs[i, m]
                    if k == j:
                        continue
                    dx = pos[k, 0] - xi
                    if dx > halfL: dx -= L
                    elif dx < -halfL: dx += L
                    dy = pos[k, 1] - yi
                    if dy > halfL: dy -= L
                    elif dy < -halfL: dy += L
                    r2d = dx * dx + dy * dy
                    if r2d < rc2_max:
                        sk = sig[k]
                        so = 0.5 * (si + sk) * (1.0 - EPS_NONADD * abs(si - sk))
                        x2 = r2d / (so * so)
                        if x2 < RC2:
                            ix2 = 1.0 / x2; ix6 = ix2 * ix2 * ix2
                            dE -= ix6 * ix6 + C0 + C2 * x2 + C4 * x2 * x2
                        sn = 0.5 * (sj + sk) * (1.0 - EPS_NONADD * abs(sj - sk))
                        x2 = r2d / (sn * sn)
                        if x2 < RC2:
                            ix2 = 1.0 / x2; ix6 = ix2 * ix2 * ix2
                            dE += ix6 * ix6 + C0 + C2 * x2 + C4 * x2 * x2
                cj = nnb[j]
                for m in range(cj):
                    k = nbs[j, m]
                    if k == i:
                        continue
                    dx = pos[k, 0] - xj
                    if dx > halfL: dx -= L
                    elif dx < -halfL: dx += L
                    dy = pos[k, 1] - yj
                    if dy > halfL: dy -= L
                    elif dy < -halfL: dy += L
                    r2d = dx * dx + dy * dy
                    if r2d < rc2_max:
                        sk = sig[k]
                        so = 0.5 * (sj + sk) * (1.0 - EPS_NONADD * abs(sj - sk))
                        x2 = r2d / (so * so)
                        if x2 < RC2:
                            ix2 = 1.0 / x2; ix6 = ix2 * ix2 * ix2
                            dE -= ix6 * ix6 + C0 + C2 * x2 + C4 * x2 * x2
                        sn = 0.5 * (si + sk) * (1.0 - EPS_NONADD * abs(si - sk))
                        x2 = r2d / (sn * sn)
                        if x2 < RC2:
                            ix2 = 1.0 / x2; ix6 = ix2 * ix2 * ix2
                            dE += ix6 * ix6 + C0 + C2 * x2 + C4 * x2 * x2
                if dE <= 0.0 or np.random.random() < math.exp(-beta * dE):
                    sig[i] = sj; sig[j] = si
                    rank_to_pid[r1] = j; rank_to_pid[r2] = i
                    acc_sw += 1
            else:
                att_tr += 1
                i = np.random.randint(0, N)
                xi = pos[i, 0]; yi = pos[i, 1]; si = sig[i]
                ddx = (2.0 * np.random.random() - 1.0) * dr_max
                ddy = (2.0 * np.random.random() - 1.0) * dr_max
                dE = 0.0
                ci = nnb[i]
                for m in range(ci):
                    k = nbs[i, m]
                    dx = pos[k, 0] - xi
                    if dx > halfL: dx -= L
                    elif dx < -halfL: dx += L
                    dy = pos[k, 1] - yi
                    if dy > halfL: dy -= L
                    elif dy < -halfL: dy += L
                    r2o = dx * dx + dy * dy
                    dxn = dx - ddx; dyn = dy - ddy
                    r2n = dxn * dxn + dyn * dyn
                    if r2o < rc2_max or r2n < rc2_max:
                        sk = sig[k]
                        s = 0.5 * (si + sk) * (1.0 - EPS_NONADD * abs(si - sk))
                        inv_s2 = 1.0 / (s * s)
                        x2 = r2o * inv_s2
                        if x2 < RC2:
                            ix2 = 1.0 / x2; ix6 = ix2 * ix2 * ix2
                            dE -= ix6 * ix6 + C0 + C2 * x2 + C4 * x2 * x2
                        x2 = r2n * inv_s2
                        if x2 < RC2:
                            ix2 = 1.0 / x2; ix6 = ix2 * ix2 * ix2
                            dE += ix6 * ix6 + C0 + C2 * x2 + C4 * x2 * x2
                if dE <= 0.0 or np.random.random() < math.exp(-beta * dE):
                    xn = xi + ddx
                    if xn >= L: xn -= L
                    elif xn < 0.0: xn += L
                    yn = yi + ddy
                    if yn >= L: yn -= L
                    elif yn < 0.0: yn += L
                    pos[i, 0] = xn; pos[i, 1] = yn
                    unw[i, 0] += ddx; unw[i, 1] += ddy
                    acc_tr += 1
                    rx = xn - ref[i, 0]
                    if rx > halfL: rx -= L
                    elif rx < -halfL: rx += L
                    ry = yn - ref[i, 1]
                    if ry > halfL: ry -= L
                    elif ry < -halfL: ry += L
                    if rx * rx + ry * ry > half_skin2:
                        need_rebuild = True
    return acc_tr / max(1, att_tr), acc_sw / max(1, att_sw)


@njit
def fire_minimize_numba(pos_in, sig, L, gw, fmax_tol, max_steps):
    """Exact FIRE 2.0 energy minimization under Lees-Edwards simple shear gw
    with sheared O(N) cell-list Verlet rebuild and Nyquist-safe dt_max=0.055."""
    N = pos_in.shape[0]
    pos = pos_in.copy()
    skin = 0.45
    rmax = RC * np.max(sig) + skin
    rmax2 = rmax * rmax
    half_skin2 = (0.45 * skin) ** 2
    r_cell = math.sqrt(1.0 + gw * gw) * rmax + 1e-6
    ncell = max(3, int(math.floor(L / r_cell)))
    use_cells = (L / ncell >= r_cell)
    inv_cell = ncell / L
    head = np.empty(ncell * ncell, dtype=np.int32)
    nxt = np.empty(N, dtype=np.int32)

    ref = pos.copy()
    F = np.zeros((N, 2), dtype=np.float64)
    v = np.zeros((N, 2), dtype=np.float64)
    dt = 0.02; dt_max = 0.055; dt_min = 0.0005; alpha = 0.25; alpha0 = 0.25; n_pos = 0

    max_pairs = N * 48
    pi = np.empty(max_pairs, dtype=np.int32)
    pj = np.empty(max_pairs, dtype=np.int32)
    inv_s2_arr = np.empty(max_pairs, dtype=np.float64)

    need_reb = True
    npairs = 0
    U = 0.0; sxy = 0.0; P = 0.0; fmax = 1e9
    invA = 1.0 / (L * L)
    for _ in range(max_steps):
        if need_reb:
            for i in range(N):
                ref[i, 0] = pos[i, 0]; ref[i, 1] = pos[i, 1]
            npairs = 0
            if use_cells:
                for c in range(ncell * ncell):
                    head[c] = -1
                for i in range(N):
                    xs = pos[i, 0] - gw * pos[i, 1]
                    xs -= math.floor(xs / L) * L
                    cx = int(math.floor(xs * inv_cell)) % ncell
                    cy = int(math.floor(pos[i, 1] * inv_cell)) % ncell
                    c = cx * ncell + cy
                    nxt[i] = head[c]; head[c] = i
                for i in range(N):
                    xi = pos[i, 0]; yi = pos[i, 1]; si = sig[i]
                    xs = xi - gw * yi
                    xs -= math.floor(xs / L) * L
                    cx = int(math.floor(xs * inv_cell)) % ncell
                    cy = int(math.floor(yi * inv_cell)) % ncell
                    for dcx in range(-1, 2):
                        nx = cx + dcx
                        if nx < 0: nx += ncell
                        elif nx >= ncell: nx -= ncell
                        base = nx * ncell
                        for dcy in range(-1, 2):
                            ny_c = cy + dcy
                            if ny_c < 0: ny_c += ncell
                            elif ny_c >= ncell: ny_c -= ncell
                            j = head[base + ny_c]
                            while j != -1:
                                if j > i:
                                    dy = pos[j, 1] - yi
                                    nyw = math.floor(dy / L + 0.5)
                                    dy -= nyw * L
                                    dx = pos[j, 0] - xi - nyw * gw * L
                                    dx -= math.floor(dx / L + 0.5) * L
                                    if dx * dx + dy * dy < rmax2:
                                        sij = 0.5 * (si + sig[j]) * (1.0 - EPS_NONADD * abs(si - sig[j]))
                                        pi[npairs] = i; pj[npairs] = j
                                        inv_s2_arr[npairs] = 1.0 / (sij * sij)
                                        npairs += 1
                                j = nxt[j]
            else:
                for i in range(N):
                    xi = pos[i, 0]; yi = pos[i, 1]; si = sig[i]
                    for j in range(i + 1, N):
                        dy = pos[j, 1] - yi
                        nyw = math.floor(dy / L + 0.5)
                        dy -= nyw * L
                        dx = pos[j, 0] - xi - nyw * gw * L
                        dx -= math.floor(dx / L + 0.5) * L
                        if dx * dx + dy * dy < rmax2:
                            sij = 0.5 * (si + sig[j]) * (1.0 - EPS_NONADD * abs(si - sig[j]))
                            pi[npairs] = i; pj[npairs] = j
                            inv_s2_arr[npairs] = 1.0 / (sij * sij)
                            npairs += 1
            need_reb = False

        for i in range(N):
            F[i, 0] = 0.0; F[i, 1] = 0.0
        U = 0.0; sxy = 0.0; P = 0.0
        for p in range(npairs):
            i = pi[p]; j = pj[p]
            dy = pos[j, 1] - pos[i, 1]
            nyw = math.floor(dy / L + 0.5)
            dy -= nyw * L
            dx = pos[j, 0] - pos[i, 0] - nyw * gw * L
            dx -= math.floor(dx / L + 0.5) * L
            inv_s2 = inv_s2_arr[p]
            r2 = dx * dx + dy * dy
            x2 = r2 * inv_s2
            if x2 < RC2:
                ix2 = 1.0 / x2; ix6 = ix2 * ix2 * ix2; ix12 = ix6 * ix6
                U += ix12 + C0 + C2 * x2 + C4 * x2 * x2
                vp_r = inv_s2 * (-12.0 * ix12 * ix2 + 2.0 * C2 + 4.0 * C4 * x2)
                fx = vp_r * dx; fy = vp_r * dy
                F[i, 0] += fx; F[i, 1] += fy
                F[j, 0] -= fx; F[j, 1] -= fy
                sxy += vp_r * dx * dy
                P -= 0.5 * vp_r * r2
        sxy *= invA; P *= invA
        fmax = 0.0
        for i in range(N):
            fm = math.hypot(F[i, 0], F[i, 1])
            if fm > fmax:
                fmax = fm
        if fmax < fmax_tol:
            return pos, U, sxy, P, fmax

        P_dot = 0.0; v2 = 0.0; f2 = 0.0
        for i in range(N):
            P_dot += v[i, 0] * F[i, 0] + v[i, 1] * F[i, 1]
            v2 += v[i, 0] * v[i, 0] + v[i, 1] * v[i, 1]
            f2 += F[i, 0] * F[i, 0] + F[i, 1] * F[i, 1]
        if P_dot > 0.0:
            n_pos += 1
            if n_pos > 5:
                dt = min(dt * 1.1, dt_max); alpha *= 0.99
            fac = alpha * math.sqrt(v2 / (f2 + 1e-30))
            oma = 1.0 - alpha
            for i in range(N):
                v[i, 0] = oma * v[i, 0] + fac * F[i, 0]
                v[i, 1] = oma * v[i, 1] + fac * F[i, 1]
        else:
            for i in range(N):
                pos[i, 0] -= 0.5 * dt * v[i, 0]
                pos[i, 1] -= 0.5 * dt * v[i, 1]
                v[i, 0] = 0.0; v[i, 1] = 0.0
            n_pos = 0; dt = max(dt * 0.5, dt_min); alpha = alpha0
        ms = 0.0
        for i in range(N):
            v[i, 0] += dt * F[i, 0]; v[i, 1] += dt * F[i, 1]
            ds2 = (dt * v[i, 0]) ** 2 + (dt * v[i, 1]) ** 2
            if ds2 > ms:
                ms = ds2
        if ms > 0.0049:
            sc = 0.07 / math.sqrt(ms)
            for i in range(N):
                v[i, 0] *= sc; v[i, 1] *= sc
        max_dr2 = 0.0
        for i in range(N):
            pos[i, 0] += dt * v[i, 0]; pos[i, 1] += dt * v[i, 1]
            nyw = math.floor(pos[i, 1] / L)
            pos[i, 1] -= nyw * L; pos[i, 0] -= nyw * gw * L
            pos[i, 0] -= math.floor(pos[i, 0] / L) * L
            ddy = pos[i, 1] - ref[i, 1]
            ny2 = math.floor(ddy / L + 0.5); ddy -= ny2 * L
            ddx = pos[i, 0] - ref[i, 0] - ny2 * gw * L
            ddx -= math.floor(ddx / L + 0.5) * L
            dr2 = ddx * ddx + ddy * ddy
            if dr2 > max_dr2:
                max_dr2 = dr2
        if max_dr2 > half_skin2:
            need_reb = True
    return pos, U, sxy, P, fmax


# =============================================================================
# 3. Exact Static Elasticity, Strict Stability Certification & Structural Checks
# =============================================================================
def precompute_glass_bonds(pos, sig, L, gw=0.0):
    """Precompute all interacting pairs and bond derivatives once per glass."""
    dx = pos[None, :, 0] - pos[:, None, 0]
    dy = pos[None, :, 1] - pos[:, None, 1]
    ny = np.round(dy / L)
    dy -= ny * L
    dx -= ny * gw * L
    dx -= np.round(dx / L) * L
    r2 = dx * dx + dy * dy
    sij = 0.5 * (sig[:, None] + sig[None, :]) * (1.0 - EPS_NONADD * np.abs(sig[:, None] - sig[None, :]))
    mask = np.triu(r2 < (RC * sij) ** 2, k=1)
    pi, pj = np.where(mask)
    pi = pi.astype(np.int32); pj = pj.astype(np.int32)
    dxa = dx[pi, pj]; dya = dy[pi, pj]; r2a = r2[pi, pj]
    sija = sij[pi, pj]; inv_s2a = 1.0 / (sija * sija); x2a = r2a * inv_s2a
    ix2 = 1.0 / x2a; ix6 = ix2 ** 3; ix12 = ix6 ** 2
    u_b = ix12 + C0 + C2 * x2a + C4 * x2a * x2a
    vp_r = inv_s2a * (-12.0 * ix12 * ix2 + 2.0 * C2 + 4.0 * C4 * x2a)
    vpp = inv_s2a * (156.0 * ix12 * ix2 + 2.0 * C2 + 12.0 * C4 * x2a)
    c = (vpp - vp_r) / r2a
    hxx = c * dxa * dxa + vp_r
    hxy = c * dxa * dya
    hyy = c * dya * dya + vp_r
    return {
        "pi": pi, "pj": pj, "dxa": dxa, "dya": dya, "r2a": r2a,
        "u_b": u_b, "vp_r": vp_r, "vpp": vpp, "c": c, "hxx": hxx, "hxy": hxy, "hyy": hyy,
    }


def build_hessian_and_elastic(pos, sig, L, gw=0.0):
    N = pos.shape[0]
    b = precompute_glass_bonds(pos, sig, L, gw)
    pia, pja = b["pi"], b["pj"]
    dxa, dya, r2a = b["dxa"], b["dya"], b["r2a"]
    vp_r, vpp, c = b["vp_r"], b["vpp"], b["c"]
    hxx, hxy, hyy = b["hxx"], b["hxy"], b["hyy"]

    ix = 2 * pia; iy = ix + 1; jx = 2 * pja; jy = jx + 1
    rows = np.concatenate([ix, ix, iy, iy, jx, jx, jy, jy, ix, ix, iy, iy, jx, jx, jy, jy])
    cols = np.concatenate([ix, iy, ix, iy, jx, jy, jx, jy, jx, jy, jx, jy, ix, iy, ix, iy])
    vals = np.concatenate([hxx, hxy, hxy, hyy, hxx, hxy, hxy, hyy,
                           -hxx, -hxy, -hxy, -hyy, -hxx, -hxy, -hxy, -hyy])
    H = sp.coo_matrix((vals, (rows, cols)), shape=(2 * N, 2 * N)).tocsc()

    Xi_s = np.zeros(2 * N); Xi_b = np.zeros(2 * N)
    dfx = hxx * dya; dfy = hxy * dya
    np.add.at(Xi_s, ix, dfx); np.add.at(Xi_s, iy, dfy)
    np.add.at(Xi_s, jx, -dfx); np.add.at(Xi_s, jy, -dfy)
    bx = hxx * dxa + hxy * dya; by = hxy * dxa + hyy * dya
    np.add.at(Xi_b, ix, bx); np.add.at(Xi_b, iy, by)
    np.add.at(Xi_b, jx, -bx); np.add.at(Xi_b, jy, -by)

    invA = 1.0 / (L * L)
    mu_born = float(np.sum(c * dxa**2 * dya**2 + vp_r * dya**2)) * invA
    K_born = 0.25 * float(np.sum(r2a * vpp - r2a * vp_r)) * invA
    P = -0.5 * float(np.sum(r2a * vp_r)) * invA

    free = np.arange(2, 2 * N)
    H_free = H[free, :][:, free]
    lu = spla.splu(H_free)
    u_s = lu.solve(Xi_s[free])
    u_b = lu.solve(Xi_b[free])
    mu = mu_born - float(np.dot(Xi_s[free], u_s)) * invA
    K = K_born - 0.25 * float(np.dot(Xi_b[free], u_b)) * invA
    nu2d = (K - mu) / (K + mu)
    return {"mu": mu, "K": K, "P": P, "nu_2d": nu2d, "eshelby_self": K / (2.0 * (K + mu)),
            "H": H, "H_free": H_free}


def minimize_to_certified_is(pos, sig, L, fmax_tol=1e-11):
    """Minimize until BOTH max|F| < fmax_tol AND H_free is strictly positive definite
    (certified via Cholesky factorization + shift-invert smallest eigenvalue)."""
    N = pos.shape[0]
    p = pos.copy()
    for _ in range(8):
        p, U, sxy, P, fmax = fire_minimize_numba(p, sig, L, 0.0, fmax_tol, 40000)
        el = build_hessian_and_elastic(p, sig, L, 0.0)
        H_free = el["H_free"]
        is_pd = False
        try:
            np.linalg.cholesky(H_free.toarray())
            is_pd = True
        except np.linalg.LinAlgError:
            is_pd = False
        if is_pd:
            ev = spla.eigsh(H_free, k=1, sigma=0.0, which="LM", return_eigenvectors=False)
            lam_min = float(ev[0])
            if fmax < fmax_tol and lam_min > 1e-6:
                return p, U / N, sxy, P, fmax, lam_min, el
            ev, evec = spla.eigsh(H_free, k=1, sigma=0.0, which="LM")
        else:
            ev, evec = spla.eigsh(H_free, k=1, which="SA")
            lam_min = float(ev[0])
        mode = np.zeros(2 * N, dtype=np.float64)
        mode[2:] = evec[:, 0]
        mode /= (np.max(np.abs(mode)) + 1e-15)
        step = 2e-3 if lam_min <= 0.0 else 5e-4
        p = np.mod(p + step * mode.reshape((N, 2)), L)
    raise RuntimeError(f"Failed to certify local minimum: fmax={fmax:.2e}, lam_min={lam_min:.3e}")


def compute_structural_order(pos, sig, L):
    """Check absence of crystallization (<|Psi_6|>) and demixing (low-k S_small(k))."""
    d = pos[None, :, :] - pos[:, None, :]
    d -= np.round(d / L) * L
    r = np.hypot(d[:, :, 0], d[:, :, 1])
    sij = 0.5 * (sig[:, None] + sig[None, :]) * (1.0 - EPS_NONADD * np.abs(sig[:, None] - sig[None, :]))
    mask = (r > 1e-9) & (r < 1.33 * sij)
    ang = np.arctan2(d[:, :, 1], d[:, :, 0])
    ex = np.where(mask, np.exp(6j * ang), 0.0)
    nb = np.maximum(1, np.sum(mask, axis=1))
    psi6 = float(np.mean(np.abs(np.sum(ex, axis=1) / nb)))

    q_cut = np.quantile(sig, 1.0 / 3.0)
    p_sm = pos[sig <= q_cut]
    Ns = len(p_sm)
    dk = 2.0 * math.pi / L
    s_lowk = []
    for nx, ny in [(1, 0), (0, 1), (1, 1), (1, -1), (2, 0), (0, 2)]:
        kx = nx * dk; ky = ny * dk
        ph = kx * p_sm[:, 0] + ky * p_sm[:, 1]
        rho_k = np.sum(np.cos(ph)) + 1j * np.sum(np.sin(ph))
        s_lowk.append(float((rho_k.real**2 + rho_k.imag**2) / Ns))
    return psi6, float(np.mean(s_lowk))


# =============================================================================
# 4. Numba-Accelerated Cavity Probing (FIRE 2.0, Exact Match to Pure-NumPy verify.py)
# =============================================================================
@njit
def cavity_minimize_numba(w_init, gamma, is_fm, nI, nA, L, area_I, d0, pa, pb, inv_s2, dy0, vir_w,
                          S_BB, Xi_eff_B, g_OO_B0, U_OO0, sxy_OO0_A, mu_OO_eff_A,
                          fmax_tol, max_steps):
    """Exact FIRE 2.0 cavity minimizer with preallocated work buffers (dt_max=0.055)."""
    nI2 = 2 * nI; nA2 = 2 * nA; nB2 = nA2 - nI2
    n_free = nI2 if is_fm else nA2
    w = w_init.copy()
    if is_fm:
        for i in range(nI2, nA2):
            w[i] = 0.0
    x = np.empty(nA, dtype=np.float64)
    y = np.empty(nA, dtype=np.float64)
    F = np.empty(nA2, dtype=np.float64)
    v = np.zeros(n_free, dtype=np.float64)
    dt = 0.02; dt_max = 0.055; dt_min = 0.0005; alpha = 0.25; alpha0 = 0.25; n_pos = 0
    invL2 = 1.0 / (L * L); invAI = 1.0 / area_I
    npairs = pa.shape[0]
    U = 0.0; dU_dg = 0.0; vir_I = 0.0; fmax = 1e9

    for _ in range(max_steps):
        for a in range(nA):
            if is_fm and a >= nI:
                x[a] = d0[a, 0] + gamma * d0[a, 1]
                y[a] = d0[a, 1]
            else:
                x[a] = d0[a, 0] + gamma * d0[a, 1] + w[2 * a]
                y[a] = d0[a, 1] + w[2 * a + 1]
        for i in range(nA2):
            F[i] = 0.0
        U = 0.0; dU_dg = 0.0; vir_I = 0.0
        for p in range(npairs):
            a = pa[p]; b = pb[p]
            dx = x[b] - x[a]; dy = y[b] - y[a]
            is2 = inv_s2[p]
            x2 = (dx * dx + dy * dy) * is2
            if x2 < RC2:
                ix2 = 1.0 / x2; ix6 = ix2 * ix2 * ix2; ix12 = ix6 * ix6
                U += ix12 + C0 + C2 * x2 + C4 * x2 * x2
                vp_r = is2 * (-12.0 * ix12 * ix2 + 2.0 * C2 + 4.0 * C4 * x2)
                fx = vp_r * dx; fy = vp_r * dy
                F[2 * a] += fx; F[2 * a + 1] += fy
                F[2 * b] -= fx; F[2 * b + 1] -= fy
                dU_dg += vp_r * dx * dy0[p]
                vir_I += vir_w[p] * vp_r * dx * dy
        if not is_fm:
            for i in range(nB2):
                sw = 0.0
                for j in range(nB2):
                    sw += S_BB[i, j] * w[nI2 + j]
                lin_i = g_OO_B0[i] - gamma * Xi_eff_B[i]
                wb_i = w[nI2 + i]
                U += lin_i * wb_i + 0.5 * wb_i * sw
                F[nI2 + i] -= lin_i + sw
                dU_dg -= Xi_eff_B[i] * wb_i
            U += U_OO0 + gamma * sxy_OO0_A + 0.5 * gamma * gamma * mu_OO_eff_A
            dU_dg += sxy_OO0_A + gamma * mu_OO_eff_A

        fmax = 0.0
        for i in range(n_free):
            af = abs(F[i])
            if af > fmax:
                fmax = af
        if fmax < fmax_tol:
            return w, U, dU_dg * invL2, vir_I * invAI, fmax

        P_dot = 0.0; v2 = 0.0; f2 = 0.0
        for i in range(n_free):
            P_dot += v[i] * F[i]; v2 += v[i] * v[i]; f2 += F[i] * F[i]
        if P_dot > 0.0:
            n_pos += 1
            if n_pos > 5:
                dt = min(dt * 1.1, dt_max); alpha *= 0.99
            fac = alpha * math.sqrt(v2 / (f2 + 1e-30))
            oma = 1.0 - alpha
            for i in range(n_free):
                v[i] = oma * v[i] + fac * F[i]
        else:
            for i in range(n_free):
                w[i] -= 0.5 * dt * v[i]
                v[i] = 0.0
            n_pos = 0; dt = max(dt * 0.5, dt_min); alpha = alpha0
        ms = 0.0
        for i in range(n_free):
            v[i] += dt * F[i]
            ds = abs(dt * v[i])
            if ds > ms:
                ms = ds
        if ms > 0.05:
            sc = 0.05 / ms
            for i in range(n_free):
                v[i] *= sc
        for i in range(n_free):
            w[i] += dt * v[i]
    return w, U, dU_dg * invL2, vir_I * invAI, fmax


class CavityProbeFast:
    """Builds exact Schur complement + PSD projection and runs analytical & finite-strain probes."""

    def __init__(self, pos, sig, L, center, R=3.0, R_margin=2.15, bonds=None):
        self.L = float(L); self.R = float(R)
        N = pos.shape[0]; self.rho = N / (L * L)
        d_all = pos - center[None, :]; d_all -= np.round(d_all / L) * L
        dist = np.hypot(d_all[:, 0], d_all[:, 1])
        idx_I = np.where(dist < R)[0]
        idx_B = np.where((dist >= R) & (dist < R + R_margin))[0]
        idx_E_all = np.where(dist >= R + R_margin)[0]
        idx_E = np.delete(idx_E_all, int(np.argmax(dist[idx_E_all])))

        self.nI = len(idx_I); self.nB = len(idx_B); self.nA = self.nI + self.nB
        self.area_I = float(self.nI) / self.rho
        idx_A = np.concatenate([idx_I, idx_B])
        self.d0 = np.ascontiguousarray(d_all[idx_A], dtype=np.float64)
        self.sig_A = np.ascontiguousarray(sig[idx_A], dtype=np.float64)

        pa_list, pb_list = [], []
        for a in range(self.nI):
            for b in range(a + 1, self.nA):
                pa_list.append(a); pb_list.append(b)
        self.pa = np.array(pa_list, dtype=np.int32)
        self.pb = np.array(pb_list, dtype=np.int32)
        sa, sb = self.sig_A[self.pa], self.sig_A[self.pb]
        sab = 0.5 * (sa + sb) * (1.0 - EPS_NONADD * np.abs(sa - sb))
        self.inv_s2 = np.ascontiguousarray(1.0 / (sab * sab), dtype=np.float64)
        self.dy0 = np.ascontiguousarray(self.d0[self.pb, 1] - self.d0[self.pa, 1], dtype=np.float64)
        self.vir_w = np.ascontiguousarray(np.where(self.pb < self.nI, 1.0, 0.5), dtype=np.float64)

        if bonds is None:
            bonds = precompute_glass_bonds(pos, sig, L, 0.0)
        is_I = np.zeros(N, dtype=bool); is_I[idx_I] = True
        oo = (~is_I[bonds["pi"]]) & (~is_I[bonds["pj"]])
        pia = bonds["pi"][oo]; pja = bonds["pj"][oo]
        dxa = bonds["dxa"][oo]; dya = bonds["dya"][oo]
        vp_r = bonds["vp_r"][oo]; c = bonds["c"][oo]
        hxx = bonds["hxx"][oo]; hxy = bonds["hxy"][oo]; hyy = bonds["hyy"][oo]
        self.U_OO0 = float(np.sum(bonds["u_b"][oo]))

        ix = 2 * pia; iy = ix + 1; jx = 2 * pja; jy = jx + 1
        rows = np.concatenate([ix, ix, iy, iy, jx, jx, jy, jy, ix, ix, iy, iy, jx, jx, jy, jy])
        cols = np.concatenate([ix, iy, ix, iy, jx, jy, jx, jy, jx, jy, jx, jy, ix, iy, ix, iy])
        vals = np.concatenate([hxx, hxy, hxy, hyy, hxx, hxy, hxy, hyy,
                               -hxx, -hxy, -hxy, -hyy, -hxx, -hxy, -hxy, -hyy])
        H_OO = sp.coo_matrix((vals, (rows, cols)), shape=(2 * N, 2 * N)).tocsc()
        g_OO = np.zeros(2 * N); Xi_OO = np.zeros(2 * N)
        gx = vp_r * dxa; gy = vp_r * dya
        np.add.at(g_OO, ix, -gx); np.add.at(g_OO, iy, -gy)
        np.add.at(g_OO, jx, gx); np.add.at(g_OO, jy, gy)
        dfx = hxx * dya; dfy = hxy * dya
        np.add.at(Xi_OO, ix, dfx); np.add.at(Xi_OO, iy, dfy)
        np.add.at(Xi_OO, jx, -dfx); np.add.at(Xi_OO, jy, -dfy)
        self.sxy_OO0_A = float(np.sum(vp_r * dxa * dya))
        mu_OO_A = float(np.sum(c * dxa**2 * dya**2 + vp_r * dya**2))

        dof_B = np.empty(2 * self.nB, dtype=np.int32)
        dof_B[0::2] = 2 * idx_B; dof_B[1::2] = 2 * idx_B + 1
        dof_E = np.empty(2 * len(idx_E), dtype=np.int32)
        dof_E[0::2] = 2 * idx_E; dof_E[1::2] = 2 * idx_E + 1

        H_BB = H_OO[dof_B, :][:, dof_B].toarray()
        H_BE = H_OO[dof_B, :][:, dof_E]
        H_EB = H_OO[dof_E, :][:, dof_B].toarray()
        H_EE = H_OO[dof_E, :][:, dof_E].tocsc()
        lu_EE = spla.splu(H_EE)
        W_EB = lu_EE.solve(H_EB)
        w_xi = lu_EE.solve(Xi_OO[dof_E])
        S_BB_raw = H_BB - H_BE.dot(W_EB)
        S_BB_raw = 0.5 * (S_BB_raw + S_BB_raw.T)
        ev, evec = np.linalg.eigh(S_BB_raw)
        self.n_neg_SBB = int(np.sum(ev < -1e-9))
        self.min_ev_SBB = float(ev[0])
        if self.n_neg_SBB > 0:
            S_BB_psd = (evec * np.maximum(ev, 0.0)) @ evec.T
            S_BB_psd = 0.5 * (S_BB_psd + S_BB_psd.T)
        else:
            S_BB_psd = S_BB_raw.copy()

        self.S_BB_raw = np.ascontiguousarray(S_BB_raw, dtype=np.float64)
        self.S_BB = np.ascontiguousarray(S_BB_psd, dtype=np.float64)
        self.Xi_eff_B = np.ascontiguousarray(Xi_OO[dof_B] - H_BE.dot(w_xi), dtype=np.float64)
        self.g_OO_B0 = np.ascontiguousarray(g_OO[dof_B], dtype=np.float64)
        self.mu_OO_eff_A = float(mu_OO_A - np.dot(Xi_OO[dof_E], w_xi))

    def analytical_linear_response(self):
        """Exact analytical linear-response (mu_loc, mu_glob, w_dot) for unprojected SCHM,
        PSD-SCHM, and FM — zero finite-difference error and immune to soft-spot micro-jumps."""
        nI = self.nI; nA = self.nA; nI2 = 2 * nI; nA2 = 2 * nA
        dx = self.d0[self.pb, 0] - self.d0[self.pa, 0]
        dy = self.d0[self.pb, 1] - self.d0[self.pa, 1]
        r2 = dx * dx + dy * dy
        x2 = r2 * self.inv_s2
        act = x2 < RC2
        pa = self.pa[act]; pb = self.pb[act]
        dxa = dx[act]; dya = dy[act]; r2a = r2[act]; is2 = self.inv_s2[act]; x2a = x2[act]
        vw = self.vir_w[act]
        ix2 = 1.0 / x2a; ix6 = ix2 ** 3; ix12 = ix6 ** 2
        vp_r = is2 * (-12.0 * ix12 * ix2 + 2.0 * C2 + 4.0 * C4 * x2a)
        vpp = is2 * (156.0 * ix12 * ix2 + 2.0 * C2 + 12.0 * C4 * x2a)
        c = (vpp - vp_r) / r2a
        hxx = c * dxa * dxa + vp_r
        hxy = c * dxa * dya
        hyy = c * dya * dya + vp_r

        H_nl = np.zeros((nA2, nA2), dtype=np.float64)
        ax = 2 * pa; ay = ax + 1; bx = 2 * pb; by = bx + 1
        np.add.at(H_nl, (ax, ax), hxx); np.add.at(H_nl, (ax, ay), hxy)
        np.add.at(H_nl, (ay, ax), hxy); np.add.at(H_nl, (ay, ay), hyy)
        np.add.at(H_nl, (bx, bx), hxx); np.add.at(H_nl, (bx, by), hxy)
        np.add.at(H_nl, (by, bx), hxy); np.add.at(H_nl, (by, by), hyy)
        np.add.at(H_nl, (ax, bx), -hxx); np.add.at(H_nl, (ax, by), -hxy)
        np.add.at(H_nl, (ay, bx), -hxy); np.add.at(H_nl, (ay, by), -hyy)
        np.add.at(H_nl, (bx, ax), -hxx); np.add.at(H_nl, (bx, ay), -hxy)
        np.add.at(H_nl, (by, ax), -hxy); np.add.at(H_nl, (by, ay), -hyy)

        Xi_nl = np.zeros(nA2, dtype=np.float64)
        dfx = hxx * dya; dfy = hxy * dya
        np.add.at(Xi_nl, ax, dfx); np.add.at(Xi_nl, ay, dfy)
        np.add.at(Xi_nl, bx, -dfx); np.add.at(Xi_nl, by, -dfy)

        vir_born = float(np.sum(vw * hxx * dya * dya))
        dvir_dw = np.zeros(nA2, dtype=np.float64)
        gx_v = vw * hxx * dya; gy_v = vw * hyy * dxa
        np.add.at(dvir_dw, bx, gx_v); np.add.at(dvir_dw, ax, -gx_v)
        np.add.at(dvir_dw, by, gy_v); np.add.at(dvir_dw, ay, -gy_v)
        mu_nl_born_A = float(np.sum(hxx * dya * dya))
        L2 = self.L * self.L

        # 1. Exact unprojected SCHM
        H_raw = H_nl.copy(); H_raw[nI2:, nI2:] += self.S_BB_raw
        Xi_eff = Xi_nl.copy(); Xi_eff[nI2:] += self.Xi_eff_B
        wdot_raw = np.linalg.solve(H_raw, Xi_eff)
        mu_loc_raw = (vir_born + float(np.dot(dvir_dw, wdot_raw))) / self.area_I
        mu_glob_raw = (mu_nl_born_A + self.mu_OO_eff_A - float(np.dot(Xi_eff, wdot_raw))) / L2

        # 2. PSD-SCHM
        H_psd = H_nl.copy(); H_psd[nI2:, nI2:] += self.S_BB
        wdot_psd = np.linalg.solve(H_psd, Xi_eff)
        mu_loc_psd = (vir_born + float(np.dot(dvir_dw, wdot_psd))) / self.area_I
        mu_glob_psd = (mu_nl_born_A + self.mu_OO_eff_A - float(np.dot(Xi_eff, wdot_psd))) / L2

        # 3. Frozen Matrix
        wdot_fm_I = np.linalg.solve(H_nl[:nI2, :nI2], Xi_nl[:nI2])
        wdot_fm = np.zeros(nA2, dtype=np.float64); wdot_fm[:nI2] = wdot_fm_I
        mu_loc_fm = (vir_born + float(np.dot(dvir_dw[:nI2], wdot_fm_I))) / self.area_I
        mu_glob_fm = (mu_nl_born_A - float(np.dot(Xi_nl[:nI2], wdot_fm_I))) / L2

        return {
            "mu_loc_raw": float(mu_loc_raw), "mu_glob_raw": float(mu_glob_raw),
            "mu_loc_psd": float(mu_loc_psd), "mu_glob_psd": float(mu_glob_psd), "wdot_psd": wdot_psd,
            "mu_loc_fm":  float(mu_loc_fm),  "mu_glob_fm":  float(mu_glob_fm),  "wdot_fm": wdot_fm,
        }

    def probe_events(self, mode="SCHM", max_events=2, gamma_max=0.35, dgamma=4.0e-3, lin=None):
        is_fm = (mode == "FM")
        if lin is None:
            lin = self.analytical_linear_response()
        mu_loc = lin["mu_loc_fm"] if is_fm else lin["mu_loc_psd"]
        slope_s = lin["mu_glob_fm"] if is_fm else lin["mu_glob_psd"]
        wdot = lin["wdot_fm"] if is_fm else lin["wdot_psd"]

        w = np.zeros(2 * self.nA, dtype=np.float64)
        w, U_prev, s_prev, tau_prev, _ = cavity_minimize_numba(
            w, 0.0, is_fm, self.nI, self.nA, self.L, self.area_I,
            self.d0, self.pa, self.pb, self.inv_s2, self.dy0, self.vir_w,
            self.S_BB, self.Xi_eff_B, self.g_OO_B0, self.U_OO0, self.sxy_OO0_A, self.mu_OO_eff_A,
            1e-8, 2000
        )
        tau0 = tau_prev; L2 = self.L * self.L; gamma = 0.0
        dw_pred = wdot * dgamma
        events = []
        n_steps = int(round(gamma_max / dgamma))
        for step in range(1, n_steps + 1):
            g_new = step * dgamma
            w_guess = w + (dw_pred if float(np.max(np.abs(dw_pred))) < 0.05 else 0.0)
            w_new, U_new, s_new, tau_new, _ = cavity_minimize_numba(
                w_guess, g_new, is_fm, self.nI, self.nA, self.L, self.area_I,
                self.d0, self.pa, self.pb, self.inv_s2, self.dy0, self.vir_w,
                self.S_BB, self.Xi_eff_B, self.g_OO_B0, self.U_OO0, self.sxy_OO0_A, self.mu_OO_eff_A,
                5e-5, 2500
            )
            dtau_step = tau_new - tau_prev
            E_diss = (U_prev + L2 * 0.5 * (s_prev + s_new) * (g_new - gamma)) - U_new
            dw_I = (w_new[:2 * self.nI] - w[:2 * self.nI]).reshape((self.nI, 2))
            max_dr_I = float(np.sqrt(np.max(np.sum(dw_I ** 2, axis=1))))
            dtau_drop_est = max(0.0, max(mu_loc, 0.0) * dgamma - dtau_step)
            if (dtau_step < -0.005) or (E_diss > 5e-3 and dtau_drop_est > 0.015 and max_dr_I > 0.08):
                ga, wa, sa, ta = gamma, w.copy(), s_prev, tau_prev
                gb, wb, sb, tb = g_new, w_new.copy(), s_new, tau_new
                jnorm = float(np.linalg.norm(wb[:2 * self.nI] - wa[:2 * self.nI]))
                for _ in range(3):
                    gm = 0.5 * (ga + gb)
                    wm, _, sm, tm, _ = cavity_minimize_numba(
                        wa, gm, is_fm, self.nI, self.nA, self.L, self.area_I,
                        self.d0, self.pa, self.pb, self.inv_s2, self.dy0, self.vir_w,
                        self.S_BB, self.Xi_eff_B, self.g_OO_B0, self.U_OO0, self.sxy_OO0_A, self.mu_OO_eff_A,
                        5e-5, 2500
                    )
                    if float(np.linalg.norm(wm[:2 * self.nI] - wa[:2 * self.nI])) < 0.4 * jnorm:
                        ga, wa, sa, ta = gm, wm, sm, tm
                    else:
                        gb, wb, sb, tb = gm, wm, sm, tm
                dtau_I = float(ta - tb)
                Mp = float(L2 * ((sa - sb) + slope_s * (gb - ga)))
                d2_I = np.sum((wb[:2 * self.nI] - wa[:2 * self.nI]).reshape((self.nI, 2)) ** 2, axis=1)
                d2_A = np.sum((wb - wa).reshape((self.nA, 2)) ** 2, axis=1)
                A_part = float((np.sum(d2_A) ** 2) / (self.rho * np.sum(d2_A ** 2) + 1e-30))
                frac_I = float(np.sum(d2_I) / (np.sum(d2_A) + 1e-30))
                if dtau_I > 0.015 and Mp > 0.2:
                    events.append([
                        round(float(gb), 6),
                        round(float(ta), 6),
                        round(float(Mp), 5),
                        round(float(dtau_I), 6),
                        round(float(A_part), 4),
                        round(float(frac_I), 4),
                    ])
                    if len(events) >= max_events:
                        break
                dw_pred = np.zeros_like(w)
            else:
                dw_pred = w_new - w
            w, U_prev, s_prev, tau_prev, gamma = w_new, U_new, s_new, tau_new, g_new
        return events, float(mu_loc), float(tau0)


# =============================================================================
# 5. Parallel Worker Routines (Equilibration Chains + Probing + Held-Out AQS)
# =============================================================================
def _equil_chain_worker(args):
    """Run one independent Swap MC Markov chain and harvest 1 (train) or 2 (test)
    decorrelated equilibrium configurations + certified local minima."""
    N, Tp, role, chain_idx, base_seed, n_snaps, record_diag, smoke_scale = args
    L = math.sqrt(N)
    dr_max, n_eq, n_sep = EQUIL_SCHEDULE[Tp]
    if smoke_scale < 1.0:
        n_eq = max(2000, int(n_eq * smoke_scale))
        n_sep = max(1000, int(n_sep * smoke_scale))
    rank_K = max(1, int(round(RANK_WINDOW_FRAC * N)))

    rng = np.random.default_rng(base_seed)
    sig = generate_diameters(N, rng)
    pos = initial_positions(N, L, rng)
    unw = pos.copy()

    # Step 1: High-T melt to erase initial lattice completely
    rank_swap_mc(pos, unw, sig, L, MELT_T, MELT_SWEEPS if smoke_scale >= 1.0 else 1000,
                 P_SWAP, 0.22, rank_K, base_seed * 17 + 1)

    k_val = 2.0 * math.pi  # first diffraction peak wavenumber k* ~ 2*pi/<sigma>
    diag = None
    snaps_out = []

    if role == "train":
        assert n_snaps == 1
        if record_diag:
            # Measure equilibration window [0, n_eq] and stationary production window [n_eq, n_eq + n_sep]
            windows = [(n_eq, "equil"), (n_sep, "prod")]
            win_data = []
            e_th_series = []; e_is_series = []
            sw_cum = 0
            for w_idx, (n_w, _) in enumerate(windows):
                raw_t = np.unique(np.round(np.geomspace(10, n_w, 13)).astype(int))
                raw_t[-1] = n_w
                deltas = np.diff(np.concatenate([[0], raw_t]))
                u0 = unw.copy(); s0 = sig.copy()
                ds0 = s0 - np.mean(s0); ds0_var = float(np.dot(ds0, ds0))
                lags = []; fs_v = []; cs_v = []; msd_v = []
                t_in_w = 0
                for j_d, dsw in enumerate(deltas):
                    at, asw = rank_swap_mc(pos, unw, sig, L, Tp, int(dsw), P_SWAP, dr_max, rank_K,
                                           base_seed * 1009 + w_idx * 100 + j_d)
                    t_in_w += int(dsw); sw_cum += int(dsw)
                    disp = unw - u0
                    msd = float(np.mean(disp[:, 0]**2 + disp[:, 1]**2))
                    fs = float(np.mean(0.5 * (np.cos(k_val * disp[:, 0]) + np.cos(k_val * disp[:, 1]))))
                    dst = sig - np.mean(sig)
                    cs = float(np.dot(ds0, dst) / ds0_var)
                    lags.append(int(t_in_w)); fs_v.append(round(fs, 5))
                    cs_v.append(round(cs, 5)); msd_v.append(round(msd, 5))
                    if j_d in (len(deltas) // 3, 2 * len(deltas) // 3, len(deltas) - 1):
                        e_th = float(total_potential_energy(pos, sig, L))
                        _, U_is, _, _, _ = fire_minimize_numba(pos, sig, L, 0.0, 1e-11, 25000)
                        e_th_series.append([int(sw_cum), round(e_th, 6)])
                        e_is_series.append([int(sw_cum), round(float(U_is / N), 6)])
                win_data.append({
                    "lags": lags, "Fs": fs_v, "Csig": cs_v, "MSD": msd_v,
                    "acc_tr": round(float(at), 4), "acc_sw": round(float(asw), 4),
                })
            psi6, s_lowk = compute_structural_order(pos, sig, L)
            diag = {
                "seed": int(base_seed), "N": int(N), "Tp": float(Tp),
                "n_eq": int(n_eq), "n_sep": int(n_sep), "total_sweeps": int(n_eq + n_sep),
                "dr_max": float(dr_max), "e_th_series": e_th_series, "e_is_series": e_is_series,
                "equil_win": win_data[0], "prod_win": win_data[1],
                "psi6": round(psi6, 4), "S_small_lowk": round(s_lowk, 4),
            }
        else:
            rank_swap_mc(pos, unw, sig, L, Tp, n_eq + n_sep, P_SWAP, dr_max, rank_K, base_seed * 1009 + 7)
        pos_th = pos.copy(); sig_th = sig.copy()
        pos_is, e_is, s0, P0, fmax, lam_min, el = minimize_to_certified_is(pos_th, sig_th, L, fmax_tol=1e-11)
        snaps_out.append({
            "N": int(N), "Tp": float(Tp), "role": "train", "idx": int(chain_idx),
            "chain_seed": int(base_seed), "snap": 0, "seed": int(base_seed),
            "pos_th": pos_th, "sig_th": sig_th, "pos": pos_is, "sig": sig_th,
            "e_IS": float(e_is), "s0": float(s0), "P0": float(P0),
            "mu": float(el["mu"]), "K": float(el["K"]), "nu2d": float(el["nu_2d"]),
            "es": float(el["eshelby_self"]), "fmax": float(fmax), "lam_min_H": float(lam_min),
            "diag": diag, "sep_check": None,
        })
    else:
        # Test chain: equilibrate n_eq sweeps -> snap 0, then advance n_sep sweeps -> snap 1
        rank_swap_mc(pos, unw, sig, L, Tp, n_eq, P_SWAP, dr_max, rank_K, base_seed * 1009 + 11)
        u_s0 = unw.copy(); s_s0 = sig.copy()
        ds0 = s_s0 - np.mean(s_s0); ds0_var = float(np.dot(ds0, ds0))
        p_th0 = pos.copy(); sig_th0 = sig.copy()
        p_is0, e_is0, s0_0, P0_0, fm0, lm0, el0 = minimize_to_certified_is(p_th0, sig_th0, L, fmax_tol=1e-11)
        snaps_out.append({
            "N": int(N), "Tp": float(Tp), "role": "test", "idx": int(chain_idx * n_snaps),
            "chain_seed": int(base_seed), "snap": 0, "seed": int(base_seed * 10 + 0),
            "pos_th": p_th0, "sig_th": sig_th0, "pos": p_is0, "sig": sig_th0,
            "e_IS": float(e_is0), "s0": float(s0_0), "P0": float(P0_0),
            "mu": float(el0["mu"]), "K": float(el0["K"]), "nu2d": float(el0["nu_2d"]),
            "es": float(el0["eshelby_self"]), "fmax": float(fm0), "lam_min_H": float(lm0),
            "diag": None, "sep_check": None,
        })
        if n_snaps >= 2:
            rank_swap_mc(pos, unw, sig, L, Tp, n_sep, P_SWAP, dr_max, rank_K, base_seed * 1009 + 29)
            disp = unw - u_s0
            fs_sep = float(np.mean(0.5 * (np.cos(k_val * disp[:, 0]) + np.cos(k_val * disp[:, 1]))))
            msd_sep = float(np.mean(disp[:, 0]**2 + disp[:, 1]**2))
            dst = sig - np.mean(sig)
            cs_sep = float(np.dot(ds0, dst) / ds0_var)
            p_th1 = pos.copy(); sig_th1 = sig.copy()
            p_is1, e_is1, s0_1, P0_1, fm1, lm1, el1 = minimize_to_certified_is(p_th1, sig_th1, L, fmax_tol=1e-11)
            snaps_out.append({
                "N": int(N), "Tp": float(Tp), "role": "test", "idx": int(chain_idx * n_snaps + 1),
                "chain_seed": int(base_seed), "snap": 1, "seed": int(base_seed * 10 + 1),
                "pos_th": p_th1, "sig_th": sig_th1, "pos": p_is1, "sig": sig_th1,
                "e_IS": float(e_is1), "s0": float(s0_1), "P0": float(P0_1),
                "mu": float(el1["mu"]), "K": float(el1["K"]), "nu2d": float(el1["nu_2d"]),
                "es": float(el1["eshelby_self"]), "fmax": float(fm1), "lam_min_H": float(lm1),
                "diag": None,
                "sep_check": {"Fs": round(fs_sep, 4), "Csig": round(cs_sep, 4), "MSD": round(msd_sep, 4)},
            })
    return snaps_out


def _probe_glass_worker(args):
    rec, M = args
    pos = rec["pos"]; sig = rec["sig"]; L = math.sqrt(rec["N"])
    bonds = precompute_glass_bonds(pos, sig, L, 0.0)
    step = L / M
    schm_list = []; fm_list = []
    mu_raw_list = []; mu_glob_raw_list = []; mu_glob_psd_list = []
    n_neg_list = []; min_ev_list = []
    for iy in range(M):
        for ix in range(M):
            c = np.array([(ix + 0.5) * step, (iy + 0.5) * step], dtype=np.float64)
            cv = CavityProbeFast(pos, sig, L, c, R=3.0, R_margin=2.15, bonds=bonds)
            lin = cv.analytical_linear_response()
            evs_s, mu_ls, t0_s = cv.probe_events("SCHM", max_events=2, gamma_max=0.35, dgamma=4.0e-3, lin=lin)
            evs_f, mu_lf, t0_f = cv.probe_events("FM",   max_events=2, gamma_max=0.40, dgamma=4.0e-3, lin=lin)
            # Store full 6-tuple [gamma_c, tau_I_before, Mp, dtau_I, A_part, frac_I] so verify.py applies filters transparently
            schm_list.append([round(t0_s, 6), round(mu_ls, 5), evs_s])
            fm_list.append([round(t0_f, 6), round(mu_lf, 5), evs_f])
            mu_raw_list.append(round(lin["mu_loc_raw"], 5))
            mu_glob_raw_list.append(round(lin["mu_glob_raw"], 7))
            mu_glob_psd_list.append(round(lin["mu_glob_psd"], 5))
            n_neg_list.append(int(cv.n_neg_SBB))
            min_ev_list.append(round(float(cv.min_ev_SBB), 5))
    return (rec["N"], rec["Tp"], rec["idx"], {
        "seed": int(rec["seed"]), "e_IS": round(rec["e_IS"], 6),
        "mu": round(rec["mu"], 6), "K": round(rec["K"], 5),
        "nu2d": round(rec["nu2d"], 6), "es": round(rec["es"], 6),
        "lam_min_H": round(rec["lam_min_H"], 7),
        "mu_loc_raw": mu_raw_list,
        "mu_glob_raw": mu_glob_raw_list,
        "mu_glob_psd": mu_glob_psd_list,
        "n_neg_SBB": n_neg_list,
        "min_ev_SBB": min_ev_list,
        "schm": schm_list,
        "fm": fm_list,
    })


def _aqs_glass_worker(args):
    rec, gamma_max, dg = args
    pos = rec["pos"].copy(); sig = rec["sig"]; L = math.sqrt(rec["N"])
    n_steps = int(round(gamma_max / dg))
    sxy_all = np.zeros(n_steps + 1, dtype=np.float64)
    sxy_all[0] = rec["s0"]
    max_fmax = 0.0
    for s in range(1, n_steps + 1):
        pos[:, 0] += dg * pos[:, 1]
        g = s * dg
        gw = g - round(g)
        ny = np.floor(pos[:, 1] / L)
        pos[:, 1] -= ny * L; pos[:, 0] -= ny * gw * L; pos[:, 0] %= L
        pos, _, st_xy, _, fm = fire_minimize_numba(pos, sig, L, gw, 1e-8, 25000)
        sxy_all[s] = st_xy
        if fm > max_fmax:
            max_fmax = fm
    stride = max(1, int(round(0.002 / dg)))
    sxy_grid = sxy_all[::stride]
    gam_all = np.linspace(0.0, gamma_max, n_steps + 1)
    drops = []
    for s in range(1, n_steps + 1):
        if gam_all[s] >= 0.16:
            d = sxy_all[s - 1] - sxy_all[s]
            if d > 1e-4:
                drops.append(float(d))
    ss_val = float(np.mean(sxy_all[gam_all >= 0.20]))
    return (rec["N"], rec["Tp"], rec["idx"], int(rec["seed"]),
            rec["e_IS"], rec["mu"], sxy_grid, ss_val, drops, max_fmax)


def _canonical_crosscheck_worker(args):
    """Independent canonical detailed-balance check: Rank-Window Swap MC (p=0.25) vs
    pure translational Standard MC (p=0.0) at ergodic high Tp."""
    Tp, dr_max, n_sw, seed = args
    N = 400; L = 20.0; rank_K = int(round(RANK_WINDOW_FRAC * N))
    rng = np.random.default_rng(seed)
    sig0 = generate_diameters(N, rng)
    pos0 = initial_positions(N, L, rng)
    out = {}
    for label, psw in [("swap_mc", P_SWAP), ("std_mc", 0.0)]:
        p = pos0.copy(); u = pos0.copy(); s = sig0.copy()
        rank_swap_mc(p, u, s, L, 1.0, 2000, P_SWAP, 0.22, rank_K, seed + 1)
        rank_swap_mc(p, u, s, L, Tp, n_sw // 2, psw, dr_max, rank_K, seed + 2)
        eths = []; eiss = []
        for k in range(20):
            rank_swap_mc(p, u, s, L, Tp, n_sw // 40, psw, dr_max, rank_K, seed + 10 + k)
            eths.append(float(total_potential_energy(p, s, L)))
            _, U_is, _, _, _ = fire_minimize_numba(p, s, L, 0.0, 1e-11, 25000)
            eiss.append(float(U_is / N))
        out[label] = {
            "e_th_mean": round(float(np.mean(eths)), 6),
            "e_th_sem":  round(float(np.std(eths, ddof=1) / math.sqrt(len(eths))), 6),
            "e_IS_mean": round(float(np.mean(eiss)), 6),
            "e_IS_sem":  round(float(np.std(eiss, ddof=1) / math.sqrt(len(eiss))), 6),
        }
    return Tp, out


def estimate_tau(lags, vals, target=math.exp(-1.0)):
    lags = np.asarray(lags, dtype=float)
    vals = np.asarray(vals, dtype=float)
    for i in range(len(vals)):
        if vals[i] <= target:
            if i == 0:
                return float(lags[0])
            v0, v1 = vals[i - 1], vals[i]
            t0, t1 = lags[i - 1], lags[i]
            frac = (v0 - target) / max(v0 - v1, 1e-12)
            return float(math.exp(math.log(t0) + frac * (math.log(t1) - math.log(t0))))
    return float(lags[-1])


def warmup_jit():
    p = np.array([[0.5, 0.5], [2.5, 0.5], [0.5, 2.5], [2.5, 2.5]], dtype=np.float64)
    u = p.copy(); s = np.array([0.85, 0.95, 1.05, 1.15], dtype=np.float64)
    total_potential_energy(p, s, 4.0)
    rank_swap_mc(p, u, s, 4.0, 0.5, 5, 0.25, 0.1, 1, 1)
    fire_minimize_numba(p, s, 4.0, 0.0, 1e-6, 10)
    w0 = np.zeros(8, dtype=np.float64)
    d0 = np.array([[0.0, 0.0], [1.0, 0.0], [2.0, 0.0], [0.0, 2.0]], dtype=np.float64)
    pa = np.array([0], dtype=np.int32); pb = np.array([1], dtype=np.int32)
    is2 = np.array([1.0], dtype=np.float64); dy0 = np.array([0.0], dtype=np.float64)
    vw = np.array([1.0], dtype=np.float64)
    SBB = np.eye(4, dtype=np.float64); xiB = np.zeros(4); gB = np.zeros(4)
    cavity_minimize_numba(w0, 0.0, False, 2, 4, 10.0, 4.0, d0, pa, pb, is2, dy0, vw,
                          SBB, xiB, gB, 0.0, 0.0, 1.0, 1e-5, 5)
    cavity_minimize_numba(w0, 0.0, True, 2, 4, 10.0, 4.0, d0, pa, pb, is2, dy0, vw,
                          SBB, xiB, gB, 0.0, 0.0, 1.0, 1e-5, 5)


def main():
    parser = argparse.ArgumentParser(description="Generate traceable atomistic dataset for PC-001905")
    parser.add_argument("--workers", type=int, default=8, help="Parallel worker processes (max 48)")
    parser.add_argument("--smoke", action="store_true", help="Fast smoke test with reduced sweeps/counts")
    parser.add_argument("--out-dir", type=str, default=None, help="Output data directory")
    args = parser.parse_args()

    n_workers = min(48, max(1, args.workers))
    out_dir = Path(args.out_dir) if args.out_dir else (Path(__file__).resolve().parent / "data")
    out_dir.mkdir(parents=True, exist_ok=True)

    t_start = time.time()
    print(f"=== PC-001905 Traceable Atomistic Data Generation (workers={n_workers}, smoke={args.smoke}) ===",
          flush=True)
    warmup_jit()
    print(f"[JIT warmed up in {time.time() - t_start:.2f}s]", flush=True)

    if args.smoke:
        n_tr_1024, n_te_chains_1024 = 2, 1   # 2 train + 2 test per Tp
        n_tr_400,  n_te_chains_400  = 2, 1   # 2 train + 2 test per Tp
        n_diag = 1
        smoke_scale = 0.05
        aqs_dg = 2.0e-3
    else:
        n_tr_1024, n_te_chains_1024 = 8, 8   # 8 independent train + 8 independent test chains x 2 = 16 test per Tp
        n_tr_400,  n_te_chains_400  = 4, 8   # 4 independent train + 8 independent test chains x 2 = 16 test per Tp
        n_diag = 4
        smoke_scale = 1.0
        aqs_dg = 1.0e-3

    # Deterministic seed schedule (ZERO shared chains between train and test):
    #   N=1024 train chains: 100000 + it*1000 + c  (1 snapshot each)
    #   N=1024 test  chains: 110000 + it*1000 + c  (2 decorrelated snapshots each -> seed = chain*10 + snap)
    #   N=400  train chains: 200000 + it*1000 + c  (1 snapshot each)
    #   N=400  test  chains: 210000 + it*1000 + c  (2 decorrelated snapshots each -> seed = chain*10 + snap)
    chain_tasks = []
    for it, Tp in enumerate(TPS):
        for c in range(n_tr_1024):
            chain_tasks.append((1024, Tp, "train", c, 100000 + it * 1000 + c, 1, c < n_diag, smoke_scale))
        for c in range(n_te_chains_1024):
            chain_tasks.append((1024, Tp, "test",  c, 110000 + it * 1000 + c, 2, False,      smoke_scale))
        for c in range(n_tr_400):
            chain_tasks.append((400,  Tp, "train", c, 200000 + it * 1000 + c, 1, c < n_diag, smoke_scale))
        for c in range(n_te_chains_400):
            chain_tasks.append((400,  Tp, "test",  c, 210000 + it * 1000 + c, 2, False,      smoke_scale))

    # Longest chains first for clean load balancing
    chain_tasks.sort(key=lambda x: (-(EQUIL_SCHEDULE[x[1]][1] + EQUIL_SCHEDULE[x[1]][2]) * x[0], x[4]))
    print(f"[Stage 1] Running {len(chain_tasks)} independent Swap MC chains + certified FIRE minimization...",
          flush=True)
    t1 = time.time()
    glasses = []
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for batch in ex.map(_equil_chain_worker, chain_tasks):
            glasses.extend(batch)
        canon_tasks = [
            (0.500, 0.16,  80000 if not args.smoke else 4000, 99001),
            (0.400, 0.14, 100000 if not args.smoke else 4000, 99002),
        ]
        canon_res = dict(ex.map(_canonical_crosscheck_worker, canon_tasks))
    print(f"[Stage 1 DONE in {time.time() - t1:.1f}s] All {len(glasses)} glasses certified strictly PD!", flush=True)

    tp_order = {Tp: i for i, Tp in enumerate(TPS)}
    glasses.sort(key=lambda r: (r["N"], tp_order[r["Tp"]], 0 if r["role"] == "train" else 1, r["idx"]))

    # Save configurations (.npz)
    for N_sz in [1024, 400]:
        sub = [g for g in glasses if g["N"] == N_sz]
        save_dict = {
            "N": np.int32(N_sz),
            "L": np.float64(math.sqrt(N_sz)),
            "Tps": np.array([g["Tp"] for g in sub], dtype=np.float64),
            "roles": np.array([g["role"] for g in sub]),
            "indices": np.array([g["idx"] for g in sub], dtype=np.int32),
            "seeds": np.array([g["seed"] for g in sub], dtype=np.int64),
            "chain_seeds": np.array([g["chain_seed"] for g in sub], dtype=np.int64),
            "pos": np.stack([g["pos"] for g in sub], axis=0),
            "sig": np.stack([g["sig"] for g in sub], axis=0),
            "e_IS": np.array([g["e_IS"] for g in sub], dtype=np.float64),
            "s0": np.array([g["s0"] for g in sub], dtype=np.float64),
            "P0": np.array([g["P0"] for g in sub], dtype=np.float64),
            "mu": np.array([g["mu"] for g in sub], dtype=np.float64),
            "K": np.array([g["K"] for g in sub], dtype=np.float64),
            "fmax": np.array([g["fmax"] for g in sub], dtype=np.float64),
            "lam_min_H": np.array([g["lam_min_H"] for g in sub], dtype=np.float64),
        }
        if N_sz == 400:
            save_dict["pos_th"] = np.stack([g["pos_th"] for g in sub], axis=0)
            save_dict["sig_th"] = np.stack([g["sig_th"] for g in sub], axis=0)
        npz_path = out_dir / f"configs_n{N_sz}.npz"
        np.savez_compressed(npz_path, **save_dict)
        print(f"  Saved {npz_path} ({npz_path.stat().st_size / 1e6:.2f} MB, {len(sub)} glasses)", flush=True)

    # Assemble & save quantitative equilibration evidence
    eq_summary = {
        "protocol": {
            "method": "exact_rank_window_swap_mc",
            "p_swap": P_SWAP,
            "rank_window_frac": RANK_WINDOW_FRAC,
            "melt_T": MELT_T,
            "melt_sweeps": MELT_SWEEPS,
            "schedule_dr_neq_nsep": {str(k): list(v) for k, v in EQUIL_SCHEDULE.items()},
        },
        "canonical_crosscheck": {str(k): v for k, v in canon_res.items()},
        "by_size": {},
    }
    print("  Canonical detailed-balance cross-check (Rank-Window Swap MC vs Standard MC):")
    for tp_c, cv_c in canon_res.items():
        print(f"    Tp={tp_c:5.3f}: Swap e_IS={cv_c['swap_mc']['e_IS_mean']:.5f}+/-{cv_c['swap_mc']['e_IS_sem']:.5f} "
              f"vs Std e_IS={cv_c['std_mc']['e_IS_mean']:.5f}+/-{cv_c['std_mc']['e_IS_sem']:.5f} | "
              f"e_th={cv_c['swap_mc']['e_th_mean']:.5f} vs {cv_c['std_mc']['e_th_mean']:.5f}", flush=True)

    for N_sz in [1024, 400]:
        eq_summary["by_size"][str(N_sz)] = {}
        for Tp in TPS:
            all_g = [g for g in glasses if g["N"] == N_sz and g["Tp"] == Tp]
            diags = [g["diag"] for g in all_g if g["diag"] is not None]
            seps = [g["sep_check"] for g in all_g if g["sep_check"] is not None]
            e_is_all = [g["e_IS"] for g in all_g]
            mu_all = [g["mu"] for g in all_g]
            K_all = [g["K"] for g in all_g]
            lam_all = [g["lam_min_H"] for g in all_g]
            fmax_all = [g["fmax"] for g in all_g]

            lags_eq = diags[0]["equil_win"]["lags"]
            lags_pr = diags[0]["prod_win"]["lags"]
            fs_eq = np.mean([d["equil_win"]["Fs"] for d in diags], axis=0)
            fs_pr = np.mean([d["prod_win"]["Fs"] for d in diags], axis=0)
            cs_pr = np.mean([d["prod_win"]["Csig"] for d in diags], axis=0)
            msd_eq = np.mean([d["equil_win"]["MSD"] for d in diags], axis=0)
            msd_pr = np.mean([d["prod_win"]["MSD"] for d in diags], axis=0)
            tau_a_eq = estimate_tau(lags_eq, fs_eq)
            tau_a_pr = estimate_tau(lags_pr, fs_pr)
            tau_s_pr = estimate_tau(lags_pr, cs_pr)
            e_is_pts = np.mean([[pt[1] for pt in d["e_is_series"]] for d in diags], axis=0)
            e_th_pts = np.mean([[pt[1] for pt in d["e_th_series"]] for d in diags], axis=0)
            sw_pts = [pt[0] for pt in diags[0]["e_is_series"]]
            n_tot_sw = diags[0]["total_sweeps"]
            n_eq_sw = diags[0]["n_eq"]; n_sep_sw = diags[0]["n_sep"]

            te_s0 = [g["e_IS"] for g in all_g if g["role"] == "test" and g["snap"] == 0]
            te_s1 = [g["e_IS"] for g in all_g if g["role"] == "test" and g["snap"] == 1]
            rec_s = {
                "n_glasses": len(all_g),
                "n_eq_sweeps": int(n_eq_sw),
                "n_sep_sweeps": int(n_sep_sw),
                "total_sweeps": int(n_tot_sw),
                "e_IS_mean": round(float(np.mean(e_is_all)), 6),
                "e_IS_sem":  round(float(np.std(e_is_all, ddof=1) / math.sqrt(len(e_is_all))), 6),
                "e_IS_test_snap0": round(float(np.mean(te_s0)), 6) if te_s0 else None,
                "e_IS_test_snap1": round(float(np.mean(te_s1)), 6) if te_s1 else None,
                "mu_mean":   round(float(np.mean(mu_all)), 5),
                "mu_sem":    round(float(np.std(mu_all, ddof=1) / math.sqrt(len(mu_all))), 5),
                "K_mean":    round(float(np.mean(K_all)), 4),
                "max_fmax":  float(np.max(fmax_all)),
                "min_lam_H": float(np.min(lam_all)),
                "acc_tr":    round(float(np.mean([d["prod_win"]["acc_tr"] for d in diags])), 4),
                "acc_sw":    round(float(np.mean([d["prod_win"]["acc_sw"] for d in diags])), 4),
                "tau_alpha_equil": round(tau_a_eq, 1),
                "tau_alpha_prod":  round(tau_a_pr, 1),
                "n_eq_over_tau_alpha": round(n_eq_sw / max(tau_a_pr, 1.0), 1),
                "total_over_tau_alpha": round(n_tot_sw / max(tau_a_pr, 1.0), 1),
                "tau_sigma_prod": round(tau_s_pr, 1),
                "Fs_prod_end": round(float(fs_pr[-1]), 4),
                "Csig_prod_end": round(float(cs_pr[-1]), 4),
                "MSD_equil": round(float(msd_eq[-1]), 4),
                "MSD_prod": round(float(msd_pr[-1]), 4),
                "test_snap_sep_Fs_mean": round(float(np.mean([x["Fs"] for x in seps])), 4) if seps else None,
                "test_snap_sep_Csig_mean": round(float(np.mean([x["Csig"] for x in seps])), 4) if seps else None,
                "test_snap_sep_MSD_mean": round(float(np.mean([x["MSD"] for x in seps])), 4) if seps else None,
                "psi6_mean": round(float(np.mean([d["psi6"] for d in diags])), 4),
                "S_small_lowk_mean": round(float(np.mean([d["S_small_lowk"] for d in diags])), 4),
                "checkpoints_sweeps": sw_pts,
                "e_th_trace": [round(float(x), 6) for x in e_th_pts],
                "e_is_trace": [round(float(x), 6) for x in e_is_pts],
                "lags_prod": lags_pr,
                "Fs_prod": [round(float(x), 4) for x in fs_pr],
                "Csig_prod": [round(float(x), 4) for x in cs_pr],
                "MSD_prod_trace": [round(float(x), 4) for x in msd_pr],
            }
            eq_summary["by_size"][str(N_sz)][str(Tp)] = rec_s
            print(f"  Equil N={N_sz:4d} Tp={Tp:5.3f}: e_IS={rec_s['e_IS_mean']:.5f}+/-{rec_s['e_IS_sem']:.5f}, "
                  f"mu={rec_s['mu_mean']:.3f}, tau_a={tau_a_pr:.0f} (T/tau_a={rec_s['total_over_tau_alpha']:.1f}x), "
                  f"Fs_end={rec_s['Fs_prod_end']:+.3f}, Cs_end={rec_s['Csig_prod_end']:+.3f}, "
                  f"sepFs={rec_s['test_snap_sep_Fs_mean']:+.3f}, Psi6={rec_s['psi6_mean']:.3f}, S_lowk={rec_s['S_small_lowk_mean']:.2f}",
                  flush=True)

    eq_path = out_dir / "equilibration_evidence.json"
    with open(eq_path, "w") as f:
        json.dump(eq_summary, f, indent=2)
    print(f"  Saved {eq_path} ({eq_path.stat().st_size / 1e3:.1f} KB)", flush=True)

    # Stage 2: Static Cavity Probing (PSD-SCHM + exact unprojected linear + FM) on all train glasses
    t2 = time.time()
    probe_tasks = [(g, 6 if g["N"] == 1024 else 4) for g in glasses if g["role"] == "train"]
    probe_tasks.sort(key=lambda x: -x[0]["N"])
    print(f"[Stage 2] Probing {len(probe_tasks)} static extraction glasses (PSD-SCHM + unproj linear + FM)...",
          flush=True)
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        probe_res = list(ex.map(_probe_glass_worker, probe_tasks))
    print(f"[Stage 2 DONE in {time.time() - t2:.1f}s]", flush=True)

    # Stage 3: Held-Out AQS Shear on all test glasses
    t3 = time.time()
    aqs_tasks = [(g, 0.32, aqs_dg) for g in glasses if g["role"] == "test"]
    aqs_tasks.sort(key=lambda x: -x[0]["N"])
    print(f"[Stage 3] Running high-precision held-out AQS (dg={aqs_dg:.1e}, gmax=0.32) on {len(aqs_tasks)} test glasses...",
          flush=True)
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        aqs_res = list(ex.map(_aqs_glass_worker, aqs_tasks))
    print(f"[Stage 3 DONE in {time.time() - t3:.1f}s]", flush=True)

    # Assemble & save benchmark_n1024.json.gz and benchmark_n400.json.gz
    gam_grid = np.linspace(0.0, 0.32, 161)
    for N_sz, M_val in [(1024, 6), (400, 4)]:
        bench = {
            "N": int(N_sz), "L": float(math.sqrt(N_sz)), "M": int(M_val),
            "Tps": TPS, "aqs_dg": float(aqs_dg),
            "gam": [round(float(x), 6) for x in gam_grid],
            "train": {}, "test": {},
        }
        for Tp in TPS:
            key = str(Tp)
            tr_sub = sorted([r for r in probe_res if r[0] == N_sz and r[1] == Tp], key=lambda x: x[2])
            bench["train"][key] = [r[3] for r in tr_sub]

            te_sub = sorted([r for r in aqs_res if r[0] == N_sz and r[1] == Tp], key=lambda x: x[2])
            curves = np.stack([r[6] for r in te_sub], axis=0)
            s_mean = np.mean(curves, axis=0)
            s_sem = np.std(curves, axis=0, ddof=1) / math.sqrt(len(te_sub)) if len(te_sub) > 1 else np.zeros_like(s_mean)
            ss_vals = [r[7] for r in te_sub]
            all_drops = [d for r in te_sub for d in r[8]]
            bench["test"][key] = {
                "n": len(te_sub),
                "seeds": [int(r[3]) for r in te_sub],
                "e_IS": round(float(np.mean([r[4] for r in te_sub])), 6),
                "mu": round(float(np.mean([r[5] for r in te_sub])), 6),
                "s_mean": [round(float(x), 6) for x in s_mean],
                "s_sem":  [round(float(x), 6) for x in s_sem],
                "s_samples": [[round(float(x), 5) for x in c] for c in curves],
                "ss_mean": round(float(np.mean(ss_vals)), 6),
                "ss_sem":  round(float(np.std(ss_vals, ddof=1) / math.sqrt(len(ss_vals))) if len(ss_vals) > 1 else 0.0, 6),
                "drop_mean": round(float(np.mean(all_drops)) if all_drops else 0.0, 6),
                "max_aqs_fmax": float(max(r[9] for r in te_sub)),
            }
            print(f"  Bench N={N_sz:4d} Tp={Tp:5.3f}: test n={len(te_sub)}, peak={s_mean.max():.4f}@{gam_grid[np.argmax(s_mean)]:.3f}, "
                  f"ss={bench['test'][key]['ss_mean']:.4f}+/-{bench['test'][key]['ss_sem']:.4f}, "
                  f"max_aqs_fmax={bench['test'][key]['max_aqs_fmax']:.2e}", flush=True)

        gz_path = out_dir / f"benchmark_n{N_sz}.json.gz"
        with gzip.open(gz_path, "wt", encoding="utf-8") as f:
            json.dump(bench, f)
        print(f"  Saved {gz_path} ({gz_path.stat().st_size / 1e3:.1f} KB)", flush=True)

    print(f"=== ALL DATA GENERATED SUCCESSFULLY IN {time.time() - t_start:.1f}s ===", flush=True)


if __name__ == "__main__":
    main()
