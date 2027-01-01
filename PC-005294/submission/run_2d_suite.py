#!/usr/bin/env python3
"""
Controlled 2D Frictionless Hard-Ellipse Simulation Suite for Physics Commons PC-005294.

Implements Lubachevsky-Stillinger-like Monte Carlo particle-growth compression with the
exact Perram-Wertheim (1985) hard-ellipse contact function F(A, B, r) across:
  - Ordinary growth (ord)
  - Standard SWAP Monte Carlo + Late TDOF (smc_tdof)
  - Biased SWAP Monte Carlo + Late TDOF (bsmc_tdof; Hoy, JPCB 2025, arXiv:2409.19196)
  - Two power-law minor-axis dispersities P_lambda(sigma) ~ sigma^-2 on [1, lambda]:
      * lambda = 1.4 (11 aspect ratios alpha in [1, 5], 6 reps each -> 198 runs)
      * lambda = 2.5 (9 aspect ratios alpha in [1, 5], 5 reps each -> 135 runs; held-out OOS transfer)
    Total: 333 independent 2D hard-ellipse runs (N = 300, Gamma_max = 5e-4 / alpha).

Guarantees strictly overlap-free hard-ellipse packings verified via brute-force O(N^2)
exact Perram-Wertheim evaluation (min_{i<j} sqrt(F_PW) >= 1.0).

Usage:
  python3 run_2d_suite.py --workers 56 --output sim_data/sim_2d_runs.json
  python3 run_2d_suite.py --smoke --workers 8   # quick diagnostic test (8 runs)

Dependencies: Python 3 stdlib, numpy, numba.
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


# ==============================================================================
# INITIAL MINOR-AXIS DISTRIBUTIONS P_lambda(sigma) ~ sigma^-2
# ==============================================================================
def make_minor_axes_2d(lam: float, N: int) -> np.ndarray:
    """Return N stratified-quantile minor axes normalized to unit mean."""
    if lam <= 1.0 + 1e-12:
        return np.ones(N, dtype=np.float64)
    u = (np.arange(N, dtype=np.float64) + 0.5) / N
    s = 1.0 / (1.0 - u * (1.0 - 1.0 / lam))
    return s / np.mean(s)


def moment_invariants_2d(sig: np.ndarray):
    m1 = float(np.mean(sig))
    m2 = float(np.mean(sig * sig))
    O2d = (m1 * m1) / m2
    Df = math.sqrt(max(1.0 / O2d - 1.0, 0.0))
    return Df, O2d


# ==============================================================================
# EXACT 2D PERRAM-WERTHEIM CONTACT FUNCTION & MODULAR NUMBA KERNELS
# ==============================================================================
@njit(cache=True)
def _pbc(dx):
    if dx > 0.5:
        dx -= 1.0
    elif dx < -0.5:
        dx += 1.0
    return dx


@njit(cache=True)
def pw_eval_S_dS(lam, a00, a01, a11, b00, b01, b11, dx, dy):
    """Evaluate S(lam) and dS/dlam = (1-lam)^2 u^T A u - lam^2 u^T B u."""
    om = 1.0 - lam
    m00 = om * a00 + lam * b00
    m01 = om * a01 + lam * b01
    m11 = om * a11 + lam * b11
    inv_det = 1.0 / (m00 * m11 - m01 * m01)
    ux = (m11 * dx - m01 * dy) * inv_det
    uy = (-m01 * dx + m00 * dy) * inv_det
    uAu = a00 * ux * ux + 2.0 * a01 * ux * uy + a11 * uy * uy
    uBu = b00 * ux * ux + 2.0 * b01 * ux * uy + b11 * uy * uy
    S = lam * om * (om * uAu + lam * uBu)
    dS = om * om * uAu - lam * lam * uBu
    return S, dS, uAu, uBu


@njit(cache=True)
def pw_overlap(a00, a01, a11, b00, b01, b11, dx, dy, amax_sum, bmin_sum):
    """Return True if two ellipses strictly overlap (F < 1), False if separated (F >= 1)."""
    r2 = dx * dx + dy * dy
    if r2 >= amax_sum * amax_sum:
        return False
    if r2 < bmin_sum * bmin_sum:
        return True
    lam = 0.5
    lo = 0.0
    hi = 1.0
    for _ in range(20):
        S, dS, uAu, uBu = pw_eval_S_dS(lam, a00, a01, a11, b00, b01, b11, dx, dy)
        if S >= 1.0:
            return False
        if abs(dS) < 1e-13 * (S + 1.0):
            return S < 1.0
        if dS > 0.0:
            lo = lam
        else:
            hi = lam
        sa = math.sqrt(max(uAu, 0.0))
        sb = math.sqrt(max(uBu, 0.0))
        lam_fp = sa / (sa + sb) if (sa + sb) > 0.0 else 0.5 * (lo + hi)
        if lam_fp <= lo or lam_fp >= hi:
            lam = 0.5 * (lo + hi)
        else:
            lam = lam_fp
        if hi - lo < 1e-13:
            break
    S, _, _, _ = pw_eval_S_dS(lam, a00, a01, a11, b00, b01, b11, dx, dy)
    return S < 1.0


@njit(cache=True)
def pw_F(a00, a01, a11, b00, b01, b11, dx, dy):
    """Exact Perram-Wertheim contact function F(A, B, r)."""
    lam = 0.5
    lo = 0.0
    hi = 1.0
    for _ in range(25):
        S, dS, uAu, uBu = pw_eval_S_dS(lam, a00, a01, a11, b00, b01, b11, dx, dy)
        if abs(dS) < 1e-13 * (S + 1.0):
            return S
        if dS > 0.0:
            lo = lam
        else:
            hi = lam
        sa = math.sqrt(max(uAu, 0.0))
        sb = math.sqrt(max(uBu, 0.0))
        lam_fp = sa / (sa + sb) if (sa + sb) > 0.0 else 0.5 * (lo + hi)
        if lam_fp <= lo or lam_fp >= hi:
            lam = 0.5 * (lo + hi)
        else:
            lam = lam_fp
        if hi - lo < 1e-13:
            break
    S, _, _, _ = pw_eval_S_dS(lam, a00, a01, a11, b00, b01, b11, dx, dy)
    return S


@njit(cache=True)
def update_shape_2d(sig, th, alpha, A00, A01, A11):
    N = sig.shape[0]
    a2f = 0.25 * alpha * alpha
    for i in range(N):
        b2 = 0.25 * sig[i] * sig[i]
        a2 = a2f * sig[i] * sig[i]
        c = math.cos(th[i])
        s = math.sin(th[i])
        A00[i] = c * c * a2 + s * s * b2
        A01[i] = c * s * (a2 - b2)
        A11[i] = s * s * a2 + c * c * b2


@njit(cache=True)
def compute_phi_2d(sig, alpha):
    s2 = 0.0
    for i in range(sig.shape[0]):
        s2 += sig[i] * sig[i]
    return 0.25 * math.pi * alpha * s2


@njit(cache=True)
def build_nlist_2d(pos, sig, alpha, skin, use_swap):
    N = pos.shape[0]
    smax = 0.0
    for i in range(N):
        if sig[i] > smax:
            smax = sig[i]
    amax = 0.5 * alpha * smax
    cap = N * 64
    if alpha > 2.5 or use_swap:
        cap = N * 160
    ii = np.empty(cap, dtype=np.int32)
    jj = np.empty(cap, dtype=np.int32)
    counts = np.zeros(N, dtype=np.int32)
    m = 0
    for i in range(N):
        xi, yi = pos[i, 0], pos[i, 1]
        ai = 0.5 * alpha * sig[i]
        for j in range(i + 1, N):
            dx = _pbc(xi - pos[j, 0])
            dy = _pbc(yi - pos[j, 1])
            aj = 0.5 * alpha * sig[j]
            if use_swap:
                rc = amax + (ai if ai > aj else aj) + skin
            else:
                rc = ai + aj + skin
            if dx * dx + dy * dy < rc * rc:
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
def needs_rebuild_2d(pos, pos_build, sig, sig_build, smax_build, alpha, skin):
    N = pos.shape[0]
    max_d2 = 0.0
    smax_cur = 0.0
    max_ds = 0.0
    for i in range(N):
        dx = _pbc(pos[i, 0] - pos_build[i, 0])
        dy = _pbc(pos[i, 1] - pos_build[i, 1])
        d2 = dx * dx + dy * dy
        if d2 > max_d2:
            max_d2 = d2
        if sig[i] > smax_cur:
            smax_cur = sig[i]
        ds = sig[i] - sig_build[i]
        if ds > max_ds:
            max_ds = ds
    return (2.0 * math.sqrt(max_d2) + 0.5 * alpha * ((smax_cur - smax_build) + max_ds)) >= 0.85 * skin


@njit(cache=True)
def place_random_2d(sig, th, alpha, A00, A01, A11, seed):
    np.random.seed(seed)
    N = sig.shape[0]
    pos = np.zeros((N, 2), dtype=np.float64)
    order = np.argsort(-sig)
    for idx in range(N):
        i = order[idx]
        ai = 0.5 * alpha * sig[i]
        bi = 0.5 * sig[i]
        for _ in range(200000):
            x = np.random.random()
            y = np.random.random()
            ok = True
            for k in range(idx):
                j = order[k]
                dx = _pbc(x - pos[j, 0])
                dy = _pbc(y - pos[j, 1])
                if pw_overlap(A00[i], A01[i], A11[i], A00[j], A01[j], A11[j],
                              dx, dy, ai + 0.5 * alpha * sig[j], bi + 0.5 * sig[j]):
                    ok = False
                    break
            if ok:
                pos[i, 0] = x
                pos[i, 1] = y
                break
    return pos


@njit(cache=True)
def mc_move_2d(pos, th, sig, alpha, A00, A01, A11, ptr, nbrs, step, dth_max):
    N = pos.shape[0]
    a2f = 0.25 * alpha * alpha
    acc = 0
    for i in range(N):
        nx = pos[i, 0] + (2.0 * np.random.random() - 1.0) * step
        ny = pos[i, 1] + (2.0 * np.random.random() - 1.0) * step
        nx -= math.floor(nx)
        ny -= math.floor(ny)
        nth = th[i] + (2.0 * np.random.random() - 1.0) * dth_max
        si = sig[i]
        b2 = 0.25 * si * si
        a2 = a2f * si * si
        c = math.cos(nth)
        s = math.sin(nth)
        na00 = c * c * a2 + s * s * b2
        na01 = c * s * (a2 - b2)
        na11 = s * s * a2 + c * c * b2
        ai = 0.5 * alpha * si
        bi = 0.5 * si
        ok = True
        for k in range(ptr[i], ptr[i + 1]):
            j = nbrs[k]
            dx = _pbc(nx - pos[j, 0])
            dy = _pbc(ny - pos[j, 1])
            if pw_overlap(na00, na01, na11, A00[j], A01[j], A11[j],
                          dx, dy, ai + 0.5 * alpha * sig[j], bi + 0.5 * sig[j]):
                ok = False
                break
        if ok:
            pos[i, 0] = nx
            pos[i, 1] = ny
            th[i] = nth
            A00[i] = na00
            A01[i] = na01
            A11[i] = na11
            acc += 1
    return acc


@njit(cache=True)
def mc_grow_uniform_2d(pos, sig, alpha, A00, A01, A11, ptr, nbrs, gmax_cur):
    N = pos.shape[0]
    g_min = 1e9
    for i in range(N):
        xi, yi = pos[i, 0], pos[i, 1]
        ai = 0.5 * alpha * sig[i]
        for k in range(ptr[i], ptr[i + 1]):
            j = nbrs[k]
            if j > i:
                dx = _pbc(xi - pos[j, 0])
                dy = _pbc(yi - pos[j, 1])
                aj = 0.5 * alpha * sig[j]
                r2 = dx * dx + dy * dy
                if g_min < 10.0 and r2 > ((ai + aj) * (1.0 + g_min)) ** 2:
                    continue
                F = pw_F(A00[i], A01[i], A11[i], A00[j], A01[j], A11[j], dx, dy)
                g = math.sqrt(max(F, 0.0)) - 1.0
                if g < g_min:
                    g_min = g
    if g_min < 0.0:
        g_min = 0.0
    g_step = min(0.99 * g_min, gmax_cur)
    if g_step > 0.0:
        fac = 1.0 + g_step
        fac2 = fac * fac
        for i in range(N):
            sig[i] *= fac
            A00[i] *= fac2
            A01[i] *= fac2
            A11[i] *= fac2
    return g_step


@njit(cache=True)
def mc_grow_tdof_2d(pos, sig, alpha, A00, A01, A11, ptr, nbrs, gcap):
    N = pos.shape[0]
    g_arr = np.empty(N, dtype=np.float64)
    for i in range(N):
        xi, yi = pos[i, 0], pos[i, 1]
        ai = 0.5 * alpha * sig[i]
        gi = 1e9
        for k in range(ptr[i], ptr[i + 1]):
            j = nbrs[k]
            dx = _pbc(xi - pos[j, 0])
            dy = _pbc(yi - pos[j, 1])
            aj = 0.5 * alpha * sig[j]
            r2 = dx * dx + dy * dy
            if gi < 10.0 and r2 > ((ai + aj) * (1.0 + gi)) ** 2:
                continue
            F = pw_F(A00[i], A01[i], A11[i], A00[j], A01[j], A11[j], dx, dy)
            g = math.sqrt(max(F, 0.0)) - 1.0
            if g < gi:
                gi = g
        if gi < 0.0:
            gi = 0.0
        g_arr[i] = min(0.495 * gi, gcap)
    for i in range(N):
        fac = 1.0 + g_arr[i]
        fac2 = fac * fac
        sig[i] *= fac
        A00[i] *= fac2
        A01[i] *= fac2
        A11[i] *= fac2


@njit(cache=True)
def _try_swap_2d(pos, sig, alpha, A00, A01, A11, ptr, nbrs, grow, other):
    """Attempt swapping sig[grow] < sig[other], checking only the growing ellipse."""
    old_s = sig[grow]
    new_s = sig[other]
    scale2 = (new_s / old_s) ** 2
    na00 = A00[grow] * scale2
    na01 = A01[grow] * scale2
    na11 = A11[grow] * scale2
    ag = 0.5 * alpha * new_s
    bg = 0.5 * new_s
    xg, yg = pos[grow, 0], pos[grow, 1]
    sc_o2 = (old_s / new_s) ** 2
    for k in range(ptr[grow], ptr[grow + 1]):
        nb = nbrs[k]
        dx = _pbc(xg - pos[nb, 0])
        dy = _pbc(yg - pos[nb, 1])
        if nb == other:
            if pw_overlap(na00, na01, na11, A00[nb] * sc_o2, A01[nb] * sc_o2, A11[nb] * sc_o2,
                          dx, dy, ag + 0.5 * alpha * old_s, bg + 0.5 * old_s):
                return False
        else:
            if pw_overlap(na00, na01, na11, A00[nb], A01[nb], A11[nb],
                          dx, dy, ag + 0.5 * alpha * sig[nb], bg + 0.5 * sig[nb]):
                return False
    sig[grow] = new_s
    A00[grow] = na00
    A01[grow] = na01
    A11[grow] = na11
    sig[other] = old_s
    A00[other] *= sc_o2
    A01[other] *= sc_o2
    A11[other] *= sc_o2
    return True


@njit(cache=True)
def mc_smc_2d(pos, sig, alpha, A00, A01, A11, ptr, nbrs):
    N = pos.shape[0]
    for _ in range(N):
        i = np.random.randint(0, N)
        j = np.random.randint(0, N - 1)
        if j >= i:
            j += 1
        si = sig[i]
        sj = sig[j]
        if abs(si - sj) < 1e-15:
            continue
        if sj > si:
            _try_swap_2d(pos, sig, alpha, A00, A01, A11, ptr, nbrs, i, j)
        else:
            _try_swap_2d(pos, sig, alpha, A00, A01, A11, ptr, nbrs, j, i)


@njit(cache=True)
def mc_bsmc_2d(pos, sig, alpha, A00, A01, A11, ptr, nbrs):
    """Hoy (arXiv:2409.19196) Biased SWAP: swap smaller-gap larger with larger-gap smaller."""
    N = pos.shape[0]
    gaps = np.full(N, 1e9, dtype=np.float64)
    for i in range(N):
        xi, yi = pos[i, 0], pos[i, 1]
        ai = 0.5 * alpha * sig[i]
        for k in range(ptr[i], ptr[i + 1]):
            j = nbrs[k]
            if j > i:
                dx = _pbc(xi - pos[j, 0])
                dy = _pbc(yi - pos[j, 1])
                aj = 0.5 * alpha * sig[j]
                r2 = dx * dx + dy * dy
                gmax_ij = gaps[i] if gaps[i] > gaps[j] else gaps[j]
                if gmax_ij < 10.0 and r2 > ((ai + aj) * (1.0 + gmax_ij)) ** 2:
                    continue
                F = pw_F(A00[i], A01[i], A11[i], A00[j], A01[j], A11[j], dx, dy)
                g = math.sqrt(max(F, 0.0)) - 1.0
                if g < gaps[i]:
                    gaps[i] = g
                if g < gaps[j]:
                    gaps[j] = g
    ord_g = np.argsort(gaps)
    n_try_k = max(10, N // 15)
    for r_i in range(N - 1):
        i = ord_g[r_i]
        si = sig[i]
        for _ in range(n_try_k):
            r_k = np.random.randint(r_i + 1, N)
            j = ord_g[r_k]
            if sig[j] >= si:
                continue
            if _try_swap_2d(pos, sig, alpha, A00, A01, A11, ptr, nbrs, j, i):
                break


@njit(cache=True)
def verify_and_stats_2d(pos, sig, th, alpha, C_tol=1e-3):
    N = pos.shape[0]
    A00 = np.empty(N, dtype=np.float64)
    A01 = np.empty(N, dtype=np.float64)
    A11 = np.empty(N, dtype=np.float64)
    update_shape_2d(sig, th, alpha, A00, A01, A11)

    min_sqF = 1e9
    contacts = np.zeros(N, dtype=np.int32)
    c_lim = (1.0 + C_tol) ** 2
    dist2 = np.empty((N, N), dtype=np.float64)
    for i in range(N):
        dist2[i, i] = 1e9
        xi, yi = pos[i, 0], pos[i, 1]
        ai = 0.5 * alpha * sig[i]
        for j in range(i + 1, N):
            dx = _pbc(xi - pos[j, 0])
            dy = _pbc(yi - pos[j, 1])
            r2 = dx * dx + dy * dy
            dist2[i, j] = r2
            dist2[j, i] = r2
            aj = 0.5 * alpha * sig[j]
            if r2 < (ai + aj) * (ai + aj) * 1.1:
                F = pw_F(A00[i], A01[i], A11[i], A00[j], A01[j], A11[j], dx, dy)
                sqF = math.sqrt(max(F, 0.0))
                if sqF < min_sqF:
                    min_sqF = sqF
                if F < c_lim:
                    contacts[i] += 1
                    contacts[j] += 1
    Z = np.mean(contacts)
    k_nn = 18 if N > 19 else N - 1
    S_sum = 0.0
    for i in range(N):
        order = np.argsort(dist2[i])
        thi = th[i]
        for m in range(k_nn):
            j = order[m]
            S_sum += math.cos(2.0 * (th[j] - thi))
    S_loc = S_sum / (N * k_nn)
    return min_sqF, Z, S_loc


@njit(cache=True)
def run_2d_sim(sig_init, alpha, seed, gamma_max, mode):
    """mode: 0 = ord, 1 = smc_tdof, 2 = bsmc_tdof."""
    N = sig_init.shape[0]
    sig = sig_init.copy()
    phi0 = compute_phi_2d(sig, alpha)
    sig *= math.sqrt(0.02 / phi0)

    np.random.seed(seed)
    th = np.random.random(N) * math.pi
    A00 = np.empty(N, dtype=np.float64)
    A01 = np.empty(N, dtype=np.float64)
    A11 = np.empty(N, dtype=np.float64)
    update_shape_2d(sig, th, alpha, A00, A01, A11)
    pos = place_random_2d(sig, th, alpha, A00, A01, A11, seed + 17)

    np.random.seed(seed + 2000003)
    use_swap = mode > 0
    s_mean = np.mean(sig)
    f = 1.0
    skin = max(0.35 * alpha * s_mean, 0.70 * f * s_mean)
    ptr, nbrs, smax_build = build_nlist_2d(pos, sig, alpha, skin, use_swap)
    pos_build = pos.copy()
    sig_build = sig.copy()

    rad_base = (16.0 * math.pi / 180.0) / alpha
    acc_win = 0
    att_win = 0
    phi_prev = 0.02
    stall_phi = 0
    cyc_used = 0

    for cyc in range(25000):
        cyc_used = cyc + 1
        if needs_rebuild_2d(pos, pos_build, sig, sig_build, smax_build, alpha, skin):
            s_mean = np.mean(sig)
            skin = max(0.25 * alpha * s_mean, 0.70 * f * s_mean)
            ptr, nbrs, smax_build = build_nlist_2d(pos, sig, alpha, skin, use_swap)
            pos_build = pos.copy()
            sig_build = sig.copy()

        s_mean = np.mean(sig)
        phi_cur = compute_phi_2d(sig, alpha)
        gmax_cur = (3e-3 / alpha) if phi_cur < 0.50 else gamma_max

        acc_win += mc_move_2d(pos, th, sig, alpha, A00, A01, A11, ptr, nbrs, 0.05 * f * s_mean, rad_base * f)
        att_win += N
        mc_grow_uniform_2d(pos, sig, alpha, A00, A01, A11, ptr, nbrs, gmax_cur)

        if mode == 1:
            mc_smc_2d(pos, sig, alpha, A00, A01, A11, ptr, nbrs)
        elif mode == 2:
            if cyc % 3 == 0:
                mc_bsmc_2d(pos, sig, alpha, A00, A01, A11, ptr, nbrs)
            else:
                mc_smc_2d(pos, sig, alpha, A00, A01, A11, ptr, nbrs)

        if (cyc + 1) % 25 == 0:
            phi_now = compute_phi_2d(sig, alpha)
            acc_rate = acc_win / att_win if att_win > 0 else 0.0
            acc_win = 0
            att_win = 0
            if acc_rate < 0.12 or (phi_now - phi_prev < 1e-5 * f and phi_now > 0.70):
                f *= 0.75
            if phi_now - phi_prev < 1e-7 and phi_now > 0.70:
                stall_phi += 1
            else:
                stall_phi = 0
            phi_prev = phi_now
            if f < 2e-7 or stall_phi >= 15:
                break

    phi1 = compute_phi_2d(sig, alpha)

    # Stage 2: Late TDOF (for smc_tdof and bsmc_tdof)
    if mode > 0:
        f = 0.02
        phi_prev = phi1
        stall_phi = 0
        for cyc in range(3000):
            if needs_rebuild_2d(pos, pos_build, sig, sig_build, smax_build, alpha, skin):
                s_mean = np.mean(sig)
                skin = max(0.20 * alpha * s_mean, 0.02 * s_mean)
                ptr, nbrs, smax_build = build_nlist_2d(pos, sig, alpha, skin, use_swap)
                pos_build = pos.copy()
                sig_build = sig.copy()

            s_mean = np.mean(sig)
            mc_move_2d(pos, th, sig, alpha, A00, A01, A11, ptr, nbrs, 0.05 * f * s_mean, rad_base * f)
            mc_grow_tdof_2d(pos, sig, alpha, A00, A01, A11, ptr, nbrs, 1e-3)

            if (cyc + 1) % 40 == 0:
                phi_now = compute_phi_2d(sig, alpha)
                if phi_now - phi_prev < 2e-6:
                    stall_phi += 1
                    f *= 0.70
                else:
                    stall_phi = 0
                phi_prev = phi_now
                if f < 1e-5 or stall_phi >= 8:
                    break

    phif = compute_phi_2d(sig, alpha)
    min_sqF, Zf, Sf = verify_and_stats_2d(pos, sig, th, alpha)
    return phi1, phif, sig, min_sqF, Zf, Sf, cyc_used


# ==============================================================================
# 2D ELLIPSE SUITE SPECIFICATION (6 SERIES, 333 RUNS, EXPLICIT DETERMINISTIC SEEDS)
# ==============================================================================
ALPHAS_14 = [1.0, 1.1, 1.2, 1.3, 1.45, 1.6, 2.0, 2.5, 3.0, 4.0, 5.0]
ALPHAS_25 = [1.0, 1.1, 1.2, 1.35, 1.6, 2.0, 3.0, 4.0, 5.0]

SUITE_2D_SPECS = [
    # (series_name, lam, alpha_list, N, mode_name, mode_int, n_reps, seed_base)
    ("e14_ord",       1.4, ALPHAS_14, 300, "ord",       0, 6, 210000),
    ("e14_smc_tdof",  1.4, ALPHAS_14, 300, "smc_tdof",  1, 6, 220000),
    ("e14_bsmc_tdof", 1.4, ALPHAS_14, 300, "bsmc_tdof", 2, 6, 230000),
    ("e25_ord",       2.5, ALPHAS_25, 300, "ord",       0, 5, 240000),
    ("e25_smc_tdof",  2.5, ALPHAS_25, 300, "smc_tdof",  1, 5, 250000),
    ("e25_bsmc_tdof", 2.5, ALPHAS_25, 300, "bsmc_tdof", 2, 5, 260000),
]


def _run_one_2d(task):
    series, lam, alpha, N, mode_name, mode_int, rep, seed = task
    t0 = time.time()
    sig_init = make_minor_axes_2d(lam, N)
    gamma_max = 5e-4 / alpha
    p1, pf, sigf, min_sqF, Zf, Sf, cyc = run_2d_sim(sig_init, alpha, seed, gamma_max, mode_int)
    Df, Of = moment_invariants_2d(sigf)
    return {
        "series": series,
        "lam": float(lam),
        "a": float(alpha),
        "N": int(N),
        "protocol": mode_name,
        "gamma_max": float(gamma_max),
        "rep": int(rep),
        "seed": int(seed),
        "p1": round(float(p1), 6),
        "pf": round(float(pf), 6),
        "Zf": round(float(Zf), 4),
        "Sf": round(float(Sf), 5),
        "Df": round(float(Df), 6),
        "Of": round(float(Of), 6),
        "min_sqF": round(float(min_sqF), 8),
        "cycles_stage1": int(cyc),
        "elapsed_s": round(time.time() - t0, 2),
    }


def main():
    parser = argparse.ArgumentParser(description="Run 2D hard-ellipse simulation suite for PC-005294.")
    parser.add_argument("--workers", type=int, default=56, help="Parallel worker processes (default: 56)")
    parser.add_argument("--output", type=str, default="sim_data/sim_2d_runs.json", help="Output JSON path")
    parser.add_argument("--smoke", action="store_true", help="Run 6 fast diagnostic cases only")
    args = parser.parse_args()

    t_start = time.time()
    if args.smoke:
        tasks = [
            ("e14_ord",       1.4, 1.0,  300, "ord",       0, 0, 210000),
            ("e14_ord",       1.4, 1.45, 300, "ord",       0, 0, 210400),
            ("e14_smc_tdof",  1.4, 1.3,  300, "smc_tdof",  1, 0, 220300),
            ("e14_bsmc_tdof", 1.4, 1.3,  300, "bsmc_tdof", 2, 0, 230300),
            ("e25_smc_tdof",  2.5, 1.2,  300, "smc_tdof",  1, 0, 250200),
            ("e25_bsmc_tdof", 2.5, 1.2,  300, "bsmc_tdof", 2, 0, 260200),
        ]
    else:
        tasks = []
        for series, lam, a_list, N, mname, mint, n_reps, sbase in SUITE_2D_SPECS:
            for ai, a in enumerate(a_list):
                for rep in range(n_reps):
                    seed = sbase + ai * 100 + rep
                    tasks.append((series, lam, a, N, mname, mint, rep, seed))

    print(f"Starting 2D hard-ellipse suite: {len(tasks)} runs using {args.workers} workers...", flush=True)
    # Warm up JIT cache in a clean subprocess or parent BEFORE spawning (using spawn context avoids fork+LLVM deadlocks!)
    sw = make_minor_axes_2d(1.4, 40)
    run_2d_sim(sw, 1.5, 1, 2e-3, 0)
    run_2d_sim(sw, 1.5, 1, 2e-3, 1)
    run_2d_sim(sw, 1.5, 1, 2e-3, 2)

    results = []
    ctx = mp.get_context("spawn")
    with ProcessPoolExecutor(max_workers=min(args.workers, len(tasks)), mp_context=ctx) as ex:
        futs = [ex.submit(_run_one_2d, t) for t in tasks]
        done_cnt = 0
        for fut in as_completed(futs):
            res = fut.result()
            results.append(res)
            done_cnt += 1
            if args.smoke or done_cnt % 30 == 0 or done_cnt == len(tasks):
                print(
                    f"  [{done_cnt:3d}/{len(tasks)}] {res['series']:14s} a={res['a']:.2f} rep={res['rep']} | "
                    f"p1={res['p1']:.5f} pf={res['pf']:.5f} Zf={res['Zf']:.2f} Sf={res['Sf']:+.4f} "
                    f"Of={res['Of']:.5f} min_sqF={res['min_sqF']:.8f} ({res['elapsed_s']:.1f}s)",
                    flush=True,
                )

    results.sort(key=lambda r: (r["series"], r["a"], r["rep"]))
    min_sqF_global = min(r["min_sqF"] for r in results)
    elapsed = time.time() - t_start
    print(f"Completed {len(results)} 2D runs in {elapsed:.1f}s | global min(sqrt(F_PW)) = {min_sqF_global:.8f}", flush=True)
    assert min_sqF_global >= 1.0 - 1e-9, f"Overlap detected: min_sqF={min_sqF_global}"

    if not args.smoke or args.output != "sim_data/sim_2d_runs.json":
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        payload = {
            "metadata": {
                "script": "run_2d_suite.py",
                "total_runs": len(results),
                "global_min_sqF": min_sqF_global,
                "wall_time_s": round(elapsed, 2),
                "workers": args.workers,
                "algorithm": "LS-like MC growth for 2D hard ellipses using exact Perram-Wertheim contact function F(A,B,r); N=300, Gamma_max=5e-4/alpha (3e-3/alpha for phi<0.50), step=0.05*f*<sigma>, dtheta=(16 deg/alpha)*f, monotonic f*=0.75 when acc<0.12 or dphi<1e-5*f until f<2e-7 or 15 stalled windows; Stage-2 late TDOF with f=0.02 and individual growth min(0.495*G_i, 1e-3); S_loc averaged over 18 nearest neighbors via cos(2*Delta_theta).",
                "specs": [
                    {
                        "series": s[0], "lam": s[1], "alpha_list": s[2], "N": s[3],
                        "protocol": s[4], "n_reps": s[6], "seed_base": s[7],
                    }
                    for s in SUITE_2D_SPECS
                ],
            },
            "runs": results,
        }
        with open(args.output, "w") as fp:
            json.dump(payload, fp, indent=None, separators=(",", ":"))
        print(f"Saved raw per-run 2D data to {args.output}", flush=True)


if __name__ == "__main__":
    main()
