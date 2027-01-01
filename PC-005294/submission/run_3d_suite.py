#!/usr/bin/env python3
"""
Controlled 3D Frictionless Hard-Sphere Simulation Suite for Physics Commons PC-005294.

Implements Lubachevsky-Stillinger-like Monte Carlo particle-growth compression (Hoy,
Phys. Rev. E 112, 045417, 2025, arXiv:2506.16521) with:
  - Ordinary uniform particle growth (preserving exact initial distribution shape)
  - Standard SWAP Monte Carlo diameter exchanges (full, partial p_swap, or restricted 4/5 <= si/sj <= 5/4)
  - Late Transient Degrees of Freedom (TDOF) Stage-2 individual growth (min(0.495 * G_i, 0.005))
  - Early TDOF individual growth during Stage-1 compression
  - Four initial diameter distributions (exact stratified quantiles):
      * s3   : P(sigma) ~ sigma^-3 (truncated power-law, Hoy 2025)
      * s35  : P(sigma) ~ sigma^-3.5 (truncated power-law)
      * unif : Uniform[1 - sqrt(3)*Delta, 1 + sqrt(3)*Delta]
      * bin  : 50:50 binary {1 - Delta, 1 + Delta}

Guarantees strictly overlap-free hard-sphere configurations verified via full O(N^2) check
(min_{i<j} r_ij / sigma_ij >= 1.0) at both Stage-1 and Stage-2 termination.

Usage:
  python3 run_3d_suite.py --workers 56 --output sim_data/sim_3d_runs.json
  python3 run_3d_suite.py --smoke --workers 9   # quick diagnostic test (9 runs)

Dependencies: Python 3 stdlib, numpy, scipy, numba.
"""

import argparse
import json
import math
import multiprocessing as mp
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
from numba import njit
from scipy.optimize import brentq


# ==============================================================================
# INITIAL DIAMETER DISTRIBUTIONS (STRATIFIED EXACT-QUANTILE SAMPLING)
# ==============================================================================
def make_diameters_3d(dist_type: str, Delta: float, N: int) -> np.ndarray:
    """Return N stratified-quantile diameters normalized to unit mean."""
    if Delta < 1e-12:
        return np.ones(N, dtype=np.float64)
    u = (np.arange(N, dtype=np.float64) + 0.5) / N
    if dist_type == "s3":
        R = brentq(
            lambda r: (r + 1.0) / (2.0 * (r - 1.0)) * math.log(r) - 1.0 - Delta * Delta,
            1.0 + 1e-10,
            1e6,
        )
        s = (1.0 - u * (1.0 - R ** (-2))) ** (-0.5)
    elif dist_type == "unif":
        s = (1.0 - math.sqrt(3.0) * Delta) + u * (2.0 * math.sqrt(3.0) * Delta)
    elif dist_type == "bin":
        s = np.where(u < 0.5, 1.0 - Delta, 1.0 + Delta)
    elif dist_type == "s35":
        def fR(r):
            d0 = 1.0 - r ** (-2.5)
            m1 = (2.5 / 1.5) * (1.0 - r ** (-1.5)) / d0
            m2 = (2.5 / 0.5) * (1.0 - r ** (-0.5)) / d0
            return m2 / (m1 * m1) - 1.0 - Delta * Delta

        R = brentq(fR, 1.0 + 1e-9, 1e6)
        s = (1.0 - u * (1.0 - R ** (-2.5))) ** (-1.0 / 2.5)
    else:
        raise ValueError(f"Unknown dist_type: {dist_type}")
    return s / np.mean(s)


def moment_invariants_3d(sig: np.ndarray):
    m1 = float(np.mean(sig))
    m2 = float(np.mean(sig * sig))
    m3 = float(np.mean(sig * sig * sig))
    delta = math.sqrt(max(m2 / (m1 * m1) - 1.0, 0.0))
    o1 = (m1 * m2) / m3
    o2 = (m2 ** 3) / (m3 * m3)
    return delta, o1, o2


# ==============================================================================
# MODULAR CACHED NUMBA KERNELS (PURE HARD-SPHERE MC-GROWTH + SWAP + TDOF)
# ==============================================================================
@njit(cache=True)
def _pbc(dx):
    if dx > 0.5:
        dx -= 1.0
    elif dx < -0.5:
        dx += 1.0
    return dx


@njit(cache=True)
def _wrap(x):
    return x - math.floor(x)


@njit(cache=True)
def compute_phi_3d(sig):
    s3 = 0.0
    for i in range(sig.shape[0]):
        s3 += sig[i] * sig[i] * sig[i]
    return (math.pi / 6.0) * s3


@njit(cache=True)
def build_nlist_3d(pos, sig, skin, use_swap):
    N = pos.shape[0]
    smax = 0.0
    for i in range(N):
        if sig[i] > smax:
            smax = sig[i]
    cap = N * 64
    if use_swap and smax > 0.22:
        cap = N * 256
    ii = np.empty(cap, dtype=np.int32)
    jj = np.empty(cap, dtype=np.int32)
    counts = np.zeros(N, dtype=np.int32)
    m = 0
    for i in range(N):
        xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
        si = sig[i]
        for j in range(i + 1, N):
            dx = _pbc(xi - pos[j, 0])
            dy = _pbc(yi - pos[j, 1])
            dz = _pbc(zi - pos[j, 2])
            r2 = dx * dx + dy * dy + dz * dz
            if use_swap:
                sj = sig[j]
                rc = 0.5 * (smax + (si if si > sj else sj)) + skin
            else:
                rc = 0.5 * (si + sig[j]) + skin
            if r2 < rc * rc:
                if m >= cap:
                    new_cap = cap * 2
                    ii2 = np.empty(new_cap, dtype=np.int32)
                    jj2 = np.empty(new_cap, dtype=np.int32)
                    ii2[:cap] = ii
                    jj2[:cap] = jj
                    ii = ii2
                    jj = jj2
                    cap = new_cap
                ii[m] = i
                jj[m] = j
                m += 1
                counts[i] += 1
                counts[j] += 1
    ptr = np.zeros(N + 1, dtype=np.int32)
    for i in range(N):
        ptr[i + 1] = ptr[i] + counts[i]
    nbrs = np.empty(ptr[N], dtype=np.int32)
    fill = np.zeros(N, dtype=np.int32)
    for k in range(m):
        a = ii[k]
        b = jj[k]
        nbrs[ptr[a] + fill[a]] = b
        fill[a] += 1
        nbrs[ptr[b] + fill[b]] = a
        fill[b] += 1
    return ptr, nbrs, smax


@njit(cache=True)
def needs_rebuild_3d(pos, pos_build, sig, sig_build, smax_build, skin):
    N = pos.shape[0]
    max_d2 = 0.0
    smax_cur = 0.0
    max_ds = 0.0
    for i in range(N):
        dx = _pbc(pos[i, 0] - pos_build[i, 0])
        dy = _pbc(pos[i, 1] - pos_build[i, 1])
        dz = _pbc(pos[i, 2] - pos_build[i, 2])
        d2 = dx * dx + dy * dy + dz * dz
        if d2 > max_d2:
            max_d2 = d2
        if sig[i] > smax_cur:
            smax_cur = sig[i]
        ds = sig[i] - sig_build[i]
        if ds > max_ds:
            max_ds = ds
    return (2.0 * math.sqrt(max_d2) + 0.5 * ((smax_cur - smax_build) + max_ds)) >= 0.85 * skin


@njit(cache=True)
def place_ordered_3d(sig, order, seed):
    np.random.seed(seed)
    N = sig.shape[0]
    pos = np.zeros((N, 3), dtype=np.float64)
    for idx in range(N):
        i = order[idx]
        si = sig[i]
        for _ in range(200000):
            x = np.random.random()
            y = np.random.random()
            z = np.random.random()
            ok = True
            for k in range(idx):
                j = order[k]
                dx = _pbc(x - pos[j, 0])
                dy = _pbc(y - pos[j, 1])
                dz = _pbc(z - pos[j, 2])
                sij = 0.5 * (si + sig[j])
                if dx * dx + dy * dy + dz * dz < sij * sij * 1.0001:
                    ok = False
                    break
            if ok:
                pos[i, 0] = x
                pos[i, 1] = y
                pos[i, 2] = z
                break
    return pos


@njit(cache=True)
def mc_translate_3d(pos, sig, ptr, nbrs, step):
    N = pos.shape[0]
    acc = 0
    for i in range(N):
        nx = _wrap(pos[i, 0] + (2.0 * np.random.random() - 1.0) * step)
        ny = _wrap(pos[i, 1] + (2.0 * np.random.random() - 1.0) * step)
        nz = _wrap(pos[i, 2] + (2.0 * np.random.random() - 1.0) * step)
        si = sig[i]
        ok = True
        for k in range(ptr[i], ptr[i + 1]):
            j = nbrs[k]
            dx = _pbc(nx - pos[j, 0])
            dy = _pbc(ny - pos[j, 1])
            dz = _pbc(nz - pos[j, 2])
            sij = 0.5 * (si + sig[j])
            if dx * dx + dy * dy + dz * dz < sij * sij:
                ok = False
                break
        if ok:
            pos[i, 0] = nx
            pos[i, 1] = ny
            pos[i, 2] = nz
            acc += 1
    return acc


@njit(cache=True)
def mc_grow_uniform_3d(pos, sig, ptr, nbrs, gmax_cur):
    N = pos.shape[0]
    g_min = 1e9
    for i in range(N):
        xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
        si = sig[i]
        for k in range(ptr[i], ptr[i + 1]):
            j = nbrs[k]
            if j > i:
                dx = _pbc(xi - pos[j, 0])
                dy = _pbc(yi - pos[j, 1])
                dz = _pbc(zi - pos[j, 2])
                sij = 0.5 * (si + sig[j])
                r = math.sqrt(dx * dx + dy * dy + dz * dz)
                g = r / sij - 1.0
                if g < g_min:
                    g_min = g
    if g_min < 0.0:
        g_min = 0.0
    g_step = min(0.995 * g_min, gmax_cur)
    if g_step > 0.0:
        fac = 1.0 + g_step
        for i in range(N):
            sig[i] *= fac
    return g_step


@njit(cache=True)
def mc_grow_tdof_3d(pos, sig, ptr, nbrs, gmax_cap):
    """Overlap-free simultaneous individual TDOF growth by min(0.495 * G_i, gmax_cap)."""
    N = pos.shape[0]
    g_arr = np.empty(N, dtype=np.float64)
    g_sum = 0.0
    for i in range(N):
        xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
        si = sig[i]
        gi = 1e9
        for k in range(ptr[i], ptr[i + 1]):
            j = nbrs[k]
            dx = _pbc(xi - pos[j, 0])
            dy = _pbc(yi - pos[j, 1])
            dz = _pbc(zi - pos[j, 2])
            sij = 0.5 * (si + sig[j])
            r = math.sqrt(dx * dx + dy * dy + dz * dz)
            g = r / sij - 1.0
            if g < gi:
                gi = g
        if gi < 0.0:
            gi = 0.0
        gs = min(0.495 * gi, gmax_cap)
        g_arr[i] = gs
        g_sum += gs
    for i in range(N):
        sig[i] *= (1.0 + g_arr[i])
    return g_sum / N


@njit(cache=True)
def mc_swap_3d(pos, sig, ptr, nbrs, n_attempts, restricted_swap):
    """Attempt n_attempts random-pair swaps. Returns (distinct_attempts, distinct_accepts)."""
    N = pos.shape[0]
    att = 0
    acc = 0
    for _ in range(n_attempts):
        i = np.random.randint(0, N)
        j = np.random.randint(0, N - 1)
        if j >= i:
            j += 1
        si = sig[i]
        sj = sig[j]
        if restricted_swap:
            ratio = si / sj
            if ratio < 0.8 or ratio > 1.25:
                continue
        if abs(si - sj) < 1e-12:
            continue
        att += 1
        if sj > si:
            grow_idx = i
            other_idx = j
            new_s = sj
        else:
            grow_idx = j
            other_idx = i
            new_s = si
        xg, yg, zg = pos[grow_idx, 0], pos[grow_idx, 1], pos[grow_idx, 2]
        ok = True
        for k in range(ptr[grow_idx], ptr[grow_idx + 1]):
            nb = nbrs[k]
            if nb == other_idx:
                continue
            dx = _pbc(xg - pos[nb, 0])
            dy = _pbc(yg - pos[nb, 1])
            dz = _pbc(zg - pos[nb, 2])
            sij = 0.5 * (new_s + sig[nb])
            if dx * dx + dy * dy + dz * dz < sij * sij:
                ok = False
                break
        if ok:
            sig[i] = sj
            sig[j] = si
            acc += 1
    return att, acc


@njit(cache=True)
def verify_and_stats_3d(pos, sig, C_tol=1e-3):
    N = pos.shape[0]
    min_ratio = 1e9
    contacts = np.zeros(N, dtype=np.int32)
    c_fac = (1.0 + C_tol) ** 2
    for i in range(N):
        xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
        si = sig[i]
        for j in range(i + 1, N):
            dx = _pbc(xi - pos[j, 0])
            dy = _pbc(yi - pos[j, 1])
            dz = _pbc(zi - pos[j, 2])
            sij = 0.5 * (si + sig[j])
            r2_over = (dx * dx + dy * dy + dz * dz) / (sij * sij)
            if r2_over < min_ratio:
                min_ratio = r2_over
            if r2_over < c_fac:
                contacts[i] += 1
                contacts[j] += 1
    z_sum = 0.0
    ratt = 0
    for i in range(N):
        z_sum += contacts[i]
        if contacts[i] < 4:
            ratt += 1
    return math.sqrt(min_ratio), z_sum / N, ratt / N


@njit(cache=True)
def run_3d_sim(sig_init, order, seed, gamma_max, p_swap, restricted_swap, do_late_tdof, early_tdof):
    """
    Pure hard-sphere LS-like MC particle growth (zero overlaps at every single step):
      - Stage 1a: Thermalized compression (up to max_comp cycles proportional to 1/gamma_max)
                  with adaptive step size f keeping acceptance near arrest, uniform growth
                  min(0.995 * g_min, gmax), and optional SWAP / early-TDOF.
      - Stage 1b: Geometric step-size cooling (f *= 0.72 every 100 cycles down to f < 1e-7)
                  driving the jammed backbone smoothly to full mechanical contact.
      - Stage 2 (if do_late_tdof): Late TDOF individual particle growth (min(0.495 * G_i, 0.005))
                  with MC translations and optional SWAP, shrinking rattler gaps to zero.
    """
    N = sig_init.shape[0]
    sig = sig_init.copy()
    phi0 = compute_phi_3d(sig)
    sig *= (0.05 / phi0) ** (1.0 / 3.0)
    pos = place_ordered_3d(sig, order, seed)
    np.random.seed(seed + 1000003)

    use_swap = p_swap > 0.0
    s_mean = np.mean(sig)
    f = 1.0
    skin = max(0.35 * s_mean, 0.70 * f * s_mean)
    ptr, nbrs, smax_build = build_nlist_3d(pos, sig, skin, use_swap)
    pos_build = pos.copy()
    sig_build = sig.copy()

    n_sw = int(round(p_swap * N)) if use_swap else 0
    dense_att = 0
    dense_acc = 0
    acc_win = 0
    att_win = 0
    phi_prev = 0.05
    stall_phi = 0

    # Scale Stage-1a cycle budget inversely with gamma_max (so slow_swap gets 4x more cycles!)
    rate_scale = max(1, int(round(4e-4 / gamma_max)))
    max_comp = 24000 * rate_scale
    cyc_used = 0

    # Stage 1a: Thermalized compression to dense arrest
    for cyc in range(max_comp):
        cyc_used = cyc + 1
        if needs_rebuild_3d(pos, pos_build, sig, sig_build, smax_build, skin):
            s_mean = np.mean(sig)
            skin = max(0.20 * s_mean, 0.75 * f * s_mean)
            ptr, nbrs, smax_build = build_nlist_3d(pos, sig, skin, use_swap)
            pos_build = pos.copy()
            sig_build = sig.copy()

        s_mean = np.mean(sig)
        step = 0.05 * f * s_mean
        phi_cur = compute_phi_3d(sig)
        gmax_cur = 3e-3 if phi_cur < 0.35 else gamma_max

        acc_win += mc_translate_3d(pos, sig, ptr, nbrs, step)
        att_win += N

        if early_tdof:
            mc_grow_tdof_3d(pos, sig, ptr, nbrs, gmax_cur)
        else:
            mc_grow_uniform_3d(pos, sig, ptr, nbrs, gmax_cur)

        if n_sw > 0:
            da, dc = mc_swap_3d(pos, sig, ptr, nbrs, n_sw, restricted_swap)
            # Measure dense fluid swap acceptance in the pre-arrest dense window [0.58, 0.62]
            if 0.58 <= phi_cur <= 0.62:
                dense_att += da
                dense_acc += dc

        if (cyc + 1) % 30 == 0:
            phi_now = compute_phi_3d(sig)
            acc_rate = acc_win / att_win if att_win > 0 else 0.0
            acc_win = 0
            att_win = 0
            if acc_rate < 0.14 or (phi_now - phi_prev < 1e-5 * f and phi_now > 0.55):
                f *= 0.75
            if phi_now - phi_prev < 2e-7 and phi_now > 0.55:
                stall_phi += 1
            else:
                stall_phi = 0
            phi_prev = phi_now
            if f < 1e-5 or stall_phi >= 12:
                break

    # Stage 1b: Geometric step-size quench to tight mechanical contact (f -> 1e-7)
    f_cool = min(f, 0.02)
    for cyc in range(6000):
        cyc_used += 1
        if needs_rebuild_3d(pos, pos_build, sig, sig_build, smax_build, skin):
            s_mean = np.mean(sig)
            skin = max(0.18 * s_mean, 0.75 * f_cool * s_mean)
            ptr, nbrs, smax_build = build_nlist_3d(pos, sig, skin, use_swap)
            pos_build = pos.copy()
            sig_build = sig.copy()

        s_mean = np.mean(sig)
        mc_translate_3d(pos, sig, ptr, nbrs, 0.05 * f_cool * s_mean)
        if early_tdof:
            mc_grow_tdof_3d(pos, sig, ptr, nbrs, gamma_max)
        else:
            mc_grow_uniform_3d(pos, sig, ptr, nbrs, gamma_max)
        if n_sw > 0 and f_cool > 1e-4:
            mc_swap_3d(pos, sig, ptr, nbrs, n_sw, restricted_swap)
        if (cyc + 1) % 100 == 0:
            f_cool *= 0.72
            if f_cool < 1e-7:
                break

    phi1 = compute_phi_3d(sig)
    sig1 = sig.copy()
    min_r1, z1, r1 = verify_and_stats_3d(pos, sig)
    pacc = (dense_acc / dense_att) if dense_att > 0 else 0.0

    # Stage 2: Late TDOF (individual rattler growth + MC + optional SWAP)
    if do_late_tdof:
        f2 = 0.02
        phi_prev = phi1
        stall_phi = 0
        for cyc in range(6000):
            if needs_rebuild_3d(pos, pos_build, sig, sig_build, smax_build, skin):
                s_mean = np.mean(sig)
                skin = max(0.18 * s_mean, 0.04 * s_mean)
                ptr, nbrs, smax_build = build_nlist_3d(pos, sig, skin, use_swap)
                pos_build = pos.copy()
                sig_build = sig.copy()

            s_mean = np.mean(sig)
            mc_translate_3d(pos, sig, ptr, nbrs, 0.05 * f2 * s_mean)
            mc_grow_tdof_3d(pos, sig, ptr, nbrs, 0.005)
            if n_sw > 0:
                mc_swap_3d(pos, sig, ptr, nbrs, n_sw, restricted_swap)

            if (cyc + 1) % 40 == 0:
                phi_now = compute_phi_3d(sig)
                if phi_now - phi_prev < 2e-6:
                    stall_phi += 1
                    f2 *= 0.70
                else:
                    stall_phi = 0
                phi_prev = phi_now
                if f2 < 1e-5 or stall_phi >= 10:
                    break

    phif = compute_phi_3d(sig)
    min_rf, zf, rf = verify_and_stats_3d(pos, sig)
    return phi1, phif, sig1, sig, min_r1, min_rf, z1, zf, r1, rf, pacc, cyc_used


# ==============================================================================
# SIMULATION SUITE DEFINITION (16 SERIES, 584 RUNS, EXPLICIT DETERMINISTIC SEEDS)
# ==============================================================================
SUITE_3D_SPECS = [
    # (series_name, dist_type, Delta_list, N, gamma_max, p_swap, restricted_swap, do_late_tdof, early_tdof, n_reps, seed_base)
    ("s3_ord",        "s3",   [0.0, 0.02, 0.04, 0.06, 0.08, 0.12, 0.16, 0.23, 0.30, 0.40, 0.50], 500, 4e-4, 0.00, False, False, False, 6, 10000),
    ("s3_swap_only",  "s3",   [0.0, 0.02, 0.04, 0.06, 0.08, 0.12, 0.16, 0.23, 0.30, 0.40, 0.50], 500, 4e-4, 1.00, False, False, False, 6, 20000),
    ("s3_swap_tdof",  "s3",   [0.0, 0.02, 0.04, 0.06, 0.08, 0.12, 0.16, 0.23, 0.30, 0.40, 0.50], 500, 4e-4, 1.00, False, True,  False, 6, 30000),
    ("s3_pswap025",   "s3",   [0.04, 0.12, 0.23, 0.30, 0.40],                                     500, 4e-4, 0.25, False, False, False, 6, 40000),
    ("s3_pswap005",   "s3",   [0.04, 0.12, 0.23, 0.30, 0.40],                                     500, 4e-4, 0.05, False, False, False, 6, 50000),
    ("unif_ord",      "unif", [0.04, 0.10, 0.16, 0.23, 0.30],                                     500, 4e-4, 0.00, False, False, False, 6, 60000),
    ("unif_swap",     "unif", [0.04, 0.10, 0.16, 0.23, 0.30],                                     500, 4e-4, 1.00, False, False, False, 6, 70000),
    ("s35_ord",       "s35",  [0.06, 0.15, 0.23, 0.35],                                           500, 4e-4, 0.00, False, False, False, 6, 80000),
    ("s35_swap",      "s35",  [0.06, 0.15, 0.23, 0.35],                                           500, 4e-4, 1.00, False, False, False, 6, 90000),
    ("bin_ord",       "bin",  [0.04, 0.08, 0.12, 0.1667, 0.23, 0.3333],                           500, 4e-4, 0.00, False, False, False, 6, 100000),
    ("bin_swap",      "bin",  [0.04, 0.08, 0.12, 0.1667, 0.23, 0.3333],                           500, 4e-4, 1.00, False, False, False, 6, 110000),
    ("s3_rest_swap",  "s3",   [0.08, 0.12, 0.16, 0.23, 0.30, 0.40, 0.50],                         500, 4e-4, 1.00, True,  False, False, 6, 120000),
    ("s3_tdof_only",  "s3",   [0.0, 0.08, 0.16, 0.23, 0.35, 0.50],                                500, 4e-4, 0.00, False, True,  False, 6, 130000),
    ("s3_early_tdof", "s3",   [0.0, 0.08, 0.16, 0.23, 0.35, 0.50],                                500, 4e-4, 1.00, False, False, True,  6, 140000),
    ("s3_slow_ord",   "s3",   [0.04, 0.12, 0.23, 0.40],                                           500, 1e-4, 0.00, False, False, False, 4, 150000),
    ("s3_slow_swap",  "s3",   [0.04, 0.12, 0.23, 0.40],                                           500, 1e-4, 1.00, False, False, False, 4, 160000),
]


def _run_one_task(task):
    series, dist_type, Delta, N, gamma_max, p_swap, restricted_swap, do_late_tdof, early_tdof, rep, seed = task
    t0 = time.time()
    sig_init = make_diameters_3d(dist_type, Delta, N)
    order = np.argsort(-sig_init).astype(np.int32)
    p1, pf, sig1, sigf, mr1, mrf, z1, zf, r1, rf, pacc, cyc = run_3d_sim(
        sig_init, order, seed, gamma_max, p_swap, restricted_swap, do_late_tdof, early_tdof
    )
    D1, O1_1, O2_1 = moment_invariants_3d(sig1)
    Df, O1_f, O2_f = moment_invariants_3d(sigf)
    return {
        "series": series,
        "dist": dist_type,
        "D": float(Delta),
        "N": int(N),
        "gamma_max": float(gamma_max),
        "p_swap": float(p_swap),
        "restricted_swap": bool(restricted_swap),
        "do_late_tdof": bool(do_late_tdof),
        "early_tdof": bool(early_tdof),
        "rep": int(rep),
        "seed": int(seed),
        "p1": round(float(p1), 6),
        "pf": round(float(pf), 6),
        "D1": round(float(D1), 6),
        "Df": round(float(Df), 6),
        "O1_1": round(float(O1_1), 6),
        "O2_1": round(float(O2_1), 6),
        "O1_f": round(float(O1_f), 6),
        "O2_f": round(float(O2_f), 6),
        "z1": round(float(z1), 4),
        "zf": round(float(zf), 4),
        "r1": round(float(r1), 4),
        "rf": round(float(rf), 4),
        "pacc": round(float(pacc), 6),
        "min_r1": round(float(mr1), 8),
        "min_rf": round(float(mrf), 8),
        "min_r": round(float(min(mr1, mrf)), 8),
        "cycles_stage1": int(cyc),
        "elapsed_s": round(time.time() - t0, 2),
    }


def main():
    parser = argparse.ArgumentParser(description="Run 3D hard-sphere simulation suite for PC-005294.")
    parser.add_argument("--workers", type=int, default=48, help="Parallel worker processes (default: 48)")
    parser.add_argument("--output", type=str, default="sim_data/sim_3d_runs.json", help="Output JSON path")
    parser.add_argument("--smoke", action="store_true", help="Run 10 fast diagnostic cases only")
    args = parser.parse_args()

    t_start = time.time()
    if args.smoke:
        tasks = [
            ("s3_ord",        "s3",  0.00, 500, 4e-4, 0.0, False, False, False, 0, 10000),
            ("s3_ord",        "s3",  0.23, 500, 4e-4, 0.0, False, False, False, 0, 10700),
            ("s3_swap_only",  "s3",  0.04, 500, 4e-4, 1.0, False, False, False, 0, 20200),
            ("s3_swap_only",  "s3",  0.23, 500, 4e-4, 1.0, False, False, False, 0, 20700),
            ("s3_swap_tdof",  "s3",  0.23, 500, 4e-4, 1.0, False, True,  False, 0, 30700),
            ("s3_swap_tdof",  "s3",  0.50, 500, 4e-4, 1.0, False, True,  False, 0, 31000),
            ("s3_tdof_only",  "s3",  0.50, 500, 4e-4, 0.0, False, True,  False, 0, 130500),
            ("s3_early_tdof", "s3",  0.50, 500, 4e-4, 1.0, False, False, True,  0, 140500),
            ("bin_swap",      "bin", 0.04, 500, 4e-4, 1.0, False, False, False, 0, 110000),
            ("bin_swap",      "bin", 0.12, 500, 4e-4, 1.0, False, False, False, 0, 110200),
        ]
    else:
        tasks = []
        for series, dist_type, d_list, N, gm, psw, rest, td, etd, n_reps, sbase in SUITE_3D_SPECS:
            for di, D in enumerate(d_list):
                for rep in range(n_reps):
                    seed = sbase + di * 100 + rep
                    tasks.append((series, dist_type, D, N, gm, psw, rest, td, etd, rep, seed))

    print(f"Starting 3D hard-sphere suite: {len(tasks)} runs using {args.workers} workers...", flush=True)
    # Warm up Numba disk cache before spawning worker pool (spawn avoids fork+LLVM lock issues)
    sw = make_diameters_3d("s3", 0.1, 40)
    run_3d_sim(sw, np.argsort(-sw).astype(np.int32), 1, 1e-3, 1.0, False, True, False)

    results = []
    ctx = mp.get_context("spawn")
    with ProcessPoolExecutor(max_workers=min(args.workers, len(tasks)), mp_context=ctx) as ex:
        futs = [ex.submit(_run_one_task, t) for t in tasks]
        done_cnt = 0
        for fut in as_completed(futs):
            res = fut.result()
            results.append(res)
            done_cnt += 1
            if args.smoke or done_cnt % 50 == 0 or done_cnt == len(tasks):
                print(
                    f"  [{done_cnt:3d}/{len(tasks)}] {res['series']:14s} D={res['D']:.4f} rep={res['rep']} | "
                    f"p1={res['p1']:.5f} pf={res['pf']:.5f} Df={res['Df']:.4f} z1={res['z1']:.2f} zf={res['zf']:.2f} "
                    f"r1={res['r1']:.3f} rf={res['rf']:.3f} pacc={res['pacc']:.5f} min_r={res['min_r']:.8f} ({res['elapsed_s']:.1f}s)",
                    flush=True,
                )

    results.sort(key=lambda r: (r["series"], r["D"], r["rep"]))
    min_r_global = min(r["min_r"] for r in results)
    elapsed = time.time() - t_start
    print(f"Completed {len(results)} 3D runs in {elapsed:.1f}s | global min(r_ij/sigma_ij) = {min_r_global:.8f}", flush=True)
    assert min_r_global >= 1.0 - 1e-9, f"Overlap detected: min_r={min_r_global}"

    if not args.smoke or args.output != "sim_data/sim_3d_runs.json":
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        payload = {
            "metadata": {
                "script": "run_3d_suite.py",
                "total_runs": len(results),
                "global_min_r": min_r_global,
                "wall_time_s": round(elapsed, 2),
                "workers": args.workers,
                "algorithm": "Pure hard-sphere LS-like MC particle growth (zero overlaps at every step): Stage 1a thermalized compression (step=0.05*f*<sigma>, uniform growth min(0.995*g_min, gmax), dilute gmax=3e-3 for phi<0.35, dense gmax=gamma_max, f*=0.75 when acc<0.14 or dphi<1e-5*f per 30 cycles), Stage 1b geometric step cooling (f*=0.72 every 100 cycles down to f<1e-7), optional Stage-2 late TDOF (f=0.02, individual growth min(0.495*G_i, 0.005)); dense pacc recorded on phi in [0.58, 0.62] for distinct diameters.",
                "specs": [
                    {
                        "series": s[0], "dist": s[1], "Delta_list": s[2], "N": s[3],
                        "gamma_max": s[4], "p_swap": s[5], "restricted_swap": s[6],
                        "do_late_tdof": s[7], "early_tdof": s[8], "n_reps": s[9], "seed_base": s[10],
                    }
                    for s in SUITE_3D_SPECS
                ],
            },
            "runs": results,
        }
        with open(args.output, "w") as fp:
            json.dump(payload, fp, indent=None, separators=(",", ":"))
        print(f"Saved raw per-run 3D data to {args.output}", flush=True)


if __name__ == "__main__":
    main()
