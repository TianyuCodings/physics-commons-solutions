#!/usr/bin/env python3
"""
Production Benchmark Script 1 for PC-004478 (PC-4478):
Bulk 3D SSV3D Collective-Swap Scaling & Speed-Up Benchmarks (N=256, 512, 1024)
and 3D HS3D bSwap Secondary-Collision Test.

Produces auditable raw output:
  data/scaling_benchmark.json

Algorithmic methods benchmarked head-to-head on identical freshly equilibrated states:
  - Swap          : Standard uniform 2-particle reversible swap MC
  - cSwap-Gallop  : Exact fixed-clock forward event-driven cSwap (Phi = 0, Nishikawa et al. 2025)
  - gcSwap-Gallop : Exact fixed-clock Lewis-Shedler thinned + convex-galloping gauged cSwap (alpha * Phi*)
  - kSwap         : Nishikawa et al. (2025) lifted full-Metropolis stride swap (k_max = N // 10)
  - iso-kSwap     : Exact global-balance stress-isometric lifted collective swap (z in [0.8, 3.2])

Uses Numba JIT when available (fast production mode) with automatic exact pure-NumPy fallback.
Cap workers <= 32, OMP_NUM_THREADS=1. Deterministic seeds throughout.
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import argparse
import json
import math
import multiprocessing as mp
import platform
import time
import numpy as np

try:
    import numba
    from numba import njit
    HAS_NUMBA = True
except ImportError:
    HAS_NUMBA = False
    def njit(*args, **kwargs):
        def dec(fn):
            return fn
        return dec

# =============================================================================
# Canonical 3D SSV3D Parameters (Ninarello, Berthier & Coslovich, PRX 7, 021039 (2017))
# =============================================================================
XC = 1.25
XC2 = XC * XC
C0 = -28.0 * XC**(-12)
C2 = 48.0 * XC**(-14)
C4 = -21.0 * XC**(-16)
EPS_NA = 0.2


def make_diameters(N, r_ratio=0.4492):
    smin = (1.0 + r_ratio) / 2.0
    smax = smin / r_ratio
    u = (np.arange(N) + 0.5) / N
    sig = 1.0 / np.sqrt(smin**(-2) - u * (smin**(-2) - smax**(-2)))
    return sig / np.mean(sig)


def make_inv_sij2(sig_sorted):
    sij = 0.5 * (sig_sorted[:, None] + sig_sorted[None, :]) * (
        1.0 - EPS_NA * np.abs(sig_sorted[:, None] - sig_sorted[None, :])
    )
    return 1.0 / (sij * sij)


def build_isometric_chain(psi_sorted, dpsi, offset):
    N = len(psi_sorted)
    targets = np.arange(psi_sorted[0] + offset, psi_sorted[-1] + 1e-12, dpsi)
    idx = np.clip(np.searchsorted(psi_sorted, targets), 0, N - 1)
    prev = np.maximum(0, idx - 1)
    closer_prev = np.abs(psi_sorted[prev] - targets) < np.abs(psi_sorted[idx] - targets)
    return np.unique(np.where(closer_prev, prev, idx))


def self_overlap_com(pos0, pos1, L, a=0.20):
    invL = 1.0 / L
    d = pos1 - pos0
    d -= L * np.rint(d * invL)
    d -= np.mean(d, axis=0, keepdims=True)
    d -= L * np.rint(d * invL)
    return float(np.mean(np.sum(d * d, axis=1) < a * a))


# =============================================================================
# Fast Neighbor-List Kernels (Numba-accelerated, pure-Python compatible)
# =============================================================================
@njit(cache=False)
def build_nl_nb(pos, L, r_list):
    N = pos.shape[0]
    invL = 1.0 / L
    rl2 = r_list * r_list
    max_nb = 128
    nb_idx = np.empty((N, max_nb), dtype=np.int64)
    nb_r2 = np.empty((N, max_nb), dtype=np.float64)
    nb_cnt = np.zeros(N, dtype=np.int64)
    for i in range(N):
        xi = pos[i, 0]; yi = pos[i, 1]; zi = pos[i, 2]
        c = 0
        for j in range(N):
            if j == i:
                continue
            dx = pos[j, 0] - xi; dx -= L * np.rint(dx * invL)
            dy = pos[j, 1] - yi; dy -= L * np.rint(dy * invL)
            dz = pos[j, 2] - zi; dz -= L * np.rint(dz * invL)
            r2 = dx * dx + dy * dy + dz * dz
            if r2 < rl2:
                if c < max_nb:
                    nb_idx[i, c] = j
                    nb_r2[i, c] = r2
                    c += 1
        nb_cnt[i] = c
    return nb_idx, nb_r2, nb_cnt, pos.copy()


@njit(cache=False)
def eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, r_cand, skip):
    c = nb_cnt[u]
    e = 0.0
    for k in range(c):
        j = nb_idx[u, k]
        if j == skip:
            continue
        x2 = nb_r2[u, k] * inv_sij2[r_cand, rk[j]]
        if x2 < XC2:
            inv2 = 1.0 / x2
            inv6 = inv2 * inv2 * inv2
            e += inv6 * inv6 + C0 + C2 * x2 + C4 * x2 * x2
    return e


@njit(cache=False)
def dE_trans_nl(pos, nb_idx, nb_cnt, rk, inv_sij2, L, invL, i, ri, nx, ny, nz):
    ox = pos[i, 0]; oy = pos[i, 1]; oz = pos[i, 2]
    c = nb_cnt[i]
    dE = 0.0
    for k in range(c):
        j = nb_idx[i, k]
        inv_s2 = inv_sij2[ri, rk[j]]
        xj = pos[j, 0]; yj = pos[j, 1]; zj = pos[j, 2]
        dx0 = xj - ox; dx0 -= L * np.rint(dx0 * invL)
        dy0 = yj - oy; dy0 -= L * np.rint(dy0 * invL)
        dz0 = zj - oz; dz0 -= L * np.rint(dz0 * invL)
        x2_0 = (dx0 * dx0 + dy0 * dy0 + dz0 * dz0) * inv_s2
        if x2_0 < XC2:
            inv2 = 1.0 / x2_0; inv6 = inv2 * inv2 * inv2
            dE -= (inv6 * inv6 + C0 + C2 * x2_0 + C4 * x2_0 * x2_0)
        dx1 = xj - nx; dx1 -= L * np.rint(dx1 * invL)
        dy1 = yj - ny; dy1 -= L * np.rint(dy1 * invL)
        dz1 = zj - nz; dz1 -= L * np.rint(dz1 * invL)
        x2_1 = (dx1 * dx1 + dy1 * dy1 + dz1 * dz1) * inv_s2
        if x2_1 < XC2:
            inv2 = 1.0 / x2_1; inv6 = inv2 * inv2 * inv2
            dE += (inv6 * inv6 + C0 + C2 * x2_1 + C4 * x2_1 * x2_1)
    return dE


@njit(cache=False)
def refresh_nb_r2(pos, nb_idx, nb_r2, nb_cnt, L):
    N = pos.shape[0]; invL = 1.0 / L
    for i in range(N):
        xi = pos[i, 0]; yi = pos[i, 1]; zi = pos[i, 2]
        c = nb_cnt[i]
        for k in range(c):
            j = nb_idx[i, k]
            dx = pos[j, 0] - xi; dx -= L * np.rint(dx * invL)
            dy = pos[j, 1] - yi; dy -= L * np.rint(dy * invL)
            dz = pos[j, 2] - zi; dz -= L * np.rint(dz * invL)
            nb_r2[i, k] = dx * dx + dy * dy + dz * dz


@njit(cache=False)
def check_rebuild_nl(pos, ref_pos, L, half_skin2):
    N = pos.shape[0]; invL = 1.0 / L
    for i in range(N):
        dx = pos[i, 0] - ref_pos[i, 0]; dx -= L * np.rint(dx * invL)
        dy = pos[i, 1] - ref_pos[i, 1]; dy -= L * np.rint(dy * invL)
        dz = pos[i, 2] - ref_pos[i, 2]; dz -= L * np.rint(dz * invL)
        if dx * dx + dy * dy + dz * dz > half_skin2:
            return True
    return False


@njit(cache=False)
def gcswap_gallop_nb(s_arr, rk, nb_idx, nb_r2, nb_cnt, inv_sij2, phi_sorted, beta, n_steps):
    """
    Exact fixed-clock forward gcSwap-Gallop (works identically for Phi=0 cSwap and concave Phi gcSwap).
    Returns (evals_used, n_clusters, sum_cl_len).
    """
    N = s_arr.shape[0]
    r = np.random.randint(0, N)
    rem = n_steps
    evals = 0
    n_cl = 0
    sum_cl = 0
    cur_cl = 0

    while rem > 0:
        if r == N - 1:
            n_cl += 1; sum_cl += cur_cl; cur_cl = 0
            r = 0; rem -= 1
            continue

        u = s_arr[r]
        # Nearest spatial neighbor of u with rank > r (exact breakpoint!)
        c_u = nb_cnt[u]
        r_nb = N
        for k in range(c_u):
            rj = rk[nb_idx[u, k]]
            if rj > r and rj < r_nb:
                r_nb = rj

        r_max = N - 1
        if r + rem < r_max:
            r_max = r + rem
        if r_nb - 1 < r_max:
            r_max = r_nb - 1

        if r_max <= r:
            # Exact elementary breakpoint step
            w = s_arr[r + 1]
            dPhi = phi_sorted[r + 1] - phi_sorted[r]
            dE_uw = eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, r + 1, w) - \
                    eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, r, w)
            evals += 2
            xg = beta * (dE_uw - dPhi)
            acc_g = (xg <= 0.0) or (xg < 50.0 and np.random.random() < np.exp(-xg))
            acc_d = False
            if acc_g:
                if dPhi <= 0.0:
                    acc_d = True
                else:
                    bdp = beta * dPhi
                    p_ub = np.exp(-bdp) if bdp < 50.0 else 0.0
                    if np.random.random() < p_ub:
                        acc_d = True
                    else:
                        dE_wu = eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, w, r, u) - \
                                eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, w, r + 1, u)
                        evals += 2
                        xd = beta * (dE_wu + dPhi)
                        p_ex = 1.0 if xd <= 0.0 else (np.exp(-xd) if xd < 50.0 else 0.0)
                        denom = 1.0 - p_ub
                        if denom < 1e-15:
                            denom = 1e-15
                        acc_d = (np.random.random() < (p_ex - p_ub) / denom)
            if acc_d:
                s_arr[r] = w; s_arr[r + 1] = u
                rk[w] = r; rk[u] = r + 1
                cur_cl += 1
            else:
                n_cl += 1; sum_cl += cur_cl; cur_cl = 0
            r += 1; rem -= 1
            continue

        # 1. Sample thinning rank r_thin in [r, r_max - 1] (r_max if none) via binary search on phi_sorted
        if phi_sorted[r_max] > phi_sorted[r]:
            u_rnd = np.random.random()
            if u_rnd < 1e-300: u_rnd = 1e-300
            phi_target = phi_sorted[r] - np.log(u_rnd) / beta
            if phi_sorted[r_max] < phi_target:
                r_thin = r_max
            else:
                lo_t = r + 1; hi_t = r_max
                while lo_t < hi_t:
                    mid = (lo_t + hi_t) // 2
                    if phi_sorted[mid] >= phi_target:
                        hi_t = mid
                    else:
                        lo_t = mid + 1
                r_thin = lo_t - 1
        else:
            r_thin = r_max

        r_cap = r_max
        if r_thin + 1 < r_cap:
            r_cap = r_thin + 1

        # 2. Sample growing-particle rejection rank r_grow in [r, r_cap - 1] via convex galloping
        u_rnd2 = np.random.random()
        if u_rnd2 < 1e-300: u_rnd2 = 1e-300
        thr = -np.log(u_rnd2) / beta

        g0 = eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, r, -1) - phi_sorted[r]
        evals += 1
        g1 = eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, r + 1, -1) - phi_sorted[r + 1]
        evals += 1

        if r_cap == r + 1:
            r_grow = r if (g1 - g0 >= thr) else r_cap
        else:
            if g1 >= g0:
                r_star = r
                g_min = g0
            else:
                lo = r; hi = r + 1; g_hi = g1; step_g = 1
                while hi < r_cap:
                    nxt = hi + step_g
                    if nxt > r_cap: nxt = r_cap
                    g_nxt = eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, nxt, -1) - phi_sorted[nxt]
                    evals += 1
                    if g_nxt < g_hi:
                        lo = hi; hi = nxt; g_hi = g_nxt; step_g *= 2
                    else:
                        break
                b_lo = lo
                b_hi = hi + step_g
                if b_hi > r_cap: b_hi = r_cap
                while b_lo < b_hi:
                    mid = (b_lo + b_hi) // 2
                    gm = eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, mid, -1) - phi_sorted[mid]
                    gm1 = eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, mid + 1, -1) - phi_sorted[mid + 1]
                    evals += 2
                    if gm1 >= gm:
                        b_hi = mid
                    else:
                        b_lo = mid + 1
                r_star = b_lo
                g_min = eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, r_star, -1) - phi_sorted[r_star]
                evals += 1

            if r_star >= r_cap:
                r_grow = r_cap
            else:
                lo = r_star
                hi = r_star + 1
                if hi > r_cap: hi = r_cap
                g_hi = g1 if (hi == r + 1) else (eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, hi, -1) - phi_sorted[hi])
                if hi != r + 1:
                    evals += 1
                step_g = 1
                while hi < r_cap and (g_hi - g_min) < thr:
                    lo = hi
                    step_g *= 2
                    hi = r_star + step_g
                    if hi > r_cap: hi = r_cap
                    g_hi = eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, hi, -1) - phi_sorted[hi]
                    evals += 1
                if g_hi - g_min < thr:
                    r_grow = r_cap
                else:
                    b_lo = lo + 1; b_hi = hi
                    while b_lo < b_hi:
                        mid = (b_lo + b_hi) // 2
                        gm = eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, mid, -1) - phi_sorted[mid]
                        evals += 1
                        if gm - g_min >= thr:
                            b_hi = mid
                        else:
                            b_lo = mid + 1
                    r_grow = b_lo - 1

        r_ev = r_max
        if r_thin < r_ev: r_ev = r_thin
        if r_grow < r_ev: r_ev = r_grow

        n_acc = r_ev - r
        if n_acc > 0:
            for q in range(r, r_ev):
                p_sh = s_arr[q + 1]
                s_arr[q] = p_sh
                rk[p_sh] = q
            s_arr[r_ev] = u
            rk[u] = r_ev
            cur_cl += n_acc
            rem -= n_acc
            r = r_ev

        if r_ev == r_max:
            continue
        elif r_grow <= r_thin:
            n_cl += 1; sum_cl += cur_cl; cur_cl = 0
            r += 1; rem -= 1
        else:
            # Thinning check on deflating particle w = s_arr[r + 1]
            w = s_arr[r + 1]
            dPhi = phi_sorted[r + 1] - phi_sorted[r]
            dE_wu = eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, w, r, u) - \
                    eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, w, r + 1, u)
            evals += 2
            bdp = beta * dPhi
            p_ub = np.exp(-bdp) if bdp < 50.0 else 0.0
            xd = beta * (dE_wu + dPhi)
            p_ex = 1.0 if xd <= 0.0 else (np.exp(-xd) if xd < 50.0 else 0.0)
            denom = 1.0 - p_ub
            if denom < 1e-15: denom = 1e-15
            if np.random.random() < (p_ex - p_ub) / denom:
                s_arr[r] = w; s_arr[r + 1] = u
                rk[w] = r; rk[u] = r + 1
                cur_cl += 1
            else:
                n_cl += 1; sum_cl += cur_cl; cur_cl = 0
            r += 1; rem -= 1

    if cur_cl > 0:
        n_cl += 1; sum_cl += cur_cl
    return evals, n_cl, sum_cl


@njit(cache=False)
def run_dynamics_nb(method_id, pos_init, rk_init, s_init, sig_sorted, inv_sij2,
                    ch_arr, ch_len, phi_sorted, L, beta, delta,
                    eval_checkpoints, seed):
    """
    method_id:
      0 = Swap (uniform 2-particle)
      1 = cSwap-Gallop (Phi = 0)
      2 = gcSwap-Gallop (phi_sorted)
      3 = kSwap (k_max = N // 10)
      4 = iso-kSwap (precomputed static isometric chains)
    """
    np.random.seed(seed)
    N = pos_init.shape[0]; invL = 1.0 / L
    pos = pos_init.copy(); rk = rk_init.copy(); s_arr = s_init.copy()
    r_list = 2.45
    half_skin = 0.5 * (r_list - 1.25 * sig_sorted[N - 1])
    half_skin2 = half_skin * half_skin
    nb_idx, nb_r2, nb_cnt, ref_pos = build_nl_nb(pos, L, r_list)
    K_blk = ch_arr.shape[0]
    k_max = max(2, N // 10)

    n_cp = len(eval_checkpoints)
    out_pos = np.empty((n_cp, N, 3))
    out_rk = np.empty((n_cp, N), dtype=np.int64)
    out_evals = np.empty(n_cp, dtype=np.int64)
    out_wall = np.empty(n_cp, dtype=np.float64)
    cp_i = 0

    evals = 0
    tot_cl = 0; tot_cl_len = 0; tot_swap_evals = 0
    max_ev = eval_checkpoints[n_cp - 1]
    need_r2_refresh = True

    while evals < max_ev:
        if np.random.random() < 0.25:
            if need_r2_refresh:
                refresh_nb_r2(pos, nb_idx, nb_r2, nb_cnt, L)
                need_r2_refresh = False
            if method_id == 0:
                for _ in range(N // 2):
                    u = np.random.randint(0, N)
                    w = np.random.randint(0, N - 1)
                    if w >= u: w += 1
                    ru = rk[u]; rw = rk[w]
                    dE = (eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, rw, w) +
                          eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, w, ru, u) -
                          eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, ru, w) -
                          eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, w, rw, u))
                    evals += 4
                    if dE <= 0.0 or (beta * dE < 50.0 and np.random.random() < np.exp(-beta * dE)):
                        rk[u] = rw; rk[w] = ru
                        s_arr[ru] = w; s_arr[rw] = u
            elif method_id == 1 or method_id == 2:
                ev_b, ncl, scl = gcswap_gallop_nb(s_arr, rk, nb_idx, nb_r2, nb_cnt, inv_sij2,
                                                  phi_sorted, beta, N)
                evals += ev_b
                tot_swap_evals += ev_b; tot_cl += ncl; tot_cl_len += scl
            elif method_id == 3:
                k = np.random.randint(1, k_max + 1)
                r = np.random.randint(0, N)
                for _ in range(N // 2):
                    if r + k >= N:
                        r = (r + k) - N
                        continue
                    u = s_arr[r]; w = s_arr[r + k]
                    ru = r; rw = r + k
                    dE = (eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, rw, w) +
                          eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, w, ru, u) -
                          eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, ru, w) -
                          eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, w, rw, u))
                    evals += 4
                    if dE <= 0.0 or (beta * dE < 50.0 and np.random.random() < np.exp(-beta * dE)):
                        rk[u] = rw; rk[w] = ru
                        s_arr[ru] = w; s_arr[rw] = u
                    r += k
            elif method_id == 4:
                steps = 0
                budget = N // 2
                while steps < budget:
                    ck = np.random.randint(0, K_blk)
                    mc = ch_len[ck]
                    if mc < 2:
                        break
                    d = 1 if np.random.random() < 0.5 else -1
                    a = np.random.randint(0, mc)
                    n_do = mc if mc < (budget - steps) else (budget - steps)
                    for _ in range(n_do):
                        steps += 1
                        an = a + d
                        if an < 0: a = mc - 1; continue
                        if an >= mc: a = 0; continue
                        r1 = ch_arr[ck, a]; r2 = ch_arr[ck, an]
                        u = s_arr[r1]; w = s_arr[r2]
                        dE = (eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, r2, w) +
                              eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, w, r1, u) -
                              eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, r1, w) -
                              eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, w, r2, u))
                        evals += 4
                        if dE <= 0.0 or (beta * dE < 50.0 and np.random.random() < np.exp(-beta * dE)):
                            rk[u] = r2; rk[w] = r1
                            s_arr[r1] = w; s_arr[r2] = u
                        a = an
        else:
            for _ in range(N):
                i = np.random.randint(0, N)
                ri = rk[i]
                nx = (pos[i, 0] + (2.0 * np.random.random() - 1.0) * delta) % L
                ny = (pos[i, 1] + (2.0 * np.random.random() - 1.0) * delta) % L
                nz = (pos[i, 2] + (2.0 * np.random.random() - 1.0) * delta) % L
                dE = dE_trans_nl(pos, nb_idx, nb_cnt, rk, inv_sij2, L, invL, i, ri, nx, ny, nz)
                evals += 2
                if dE <= 0.0 or (beta * dE < 50.0 and np.random.random() < np.exp(-beta * dE)):
                    pos[i, 0] = nx; pos[i, 1] = ny; pos[i, 2] = nz
            need_r2_refresh = True
            if check_rebuild_nl(pos, ref_pos, L, half_skin2):
                nb_idx, nb_r2, nb_cnt, ref_pos = build_nl_nb(pos, L, r_list)
                need_r2_refresh = False

        while cp_i < n_cp and evals >= eval_checkpoints[cp_i]:
            out_pos[cp_i] = pos
            out_rk[cp_i] = rk
            out_evals[cp_i] = evals
            cp_i += 1

    return out_pos, out_rk, out_evals, tot_cl, tot_cl_len, tot_swap_evals


@njit(cache=False)
def equilibrate_bulk_nb(N, L, sig_sorted, inv_sij2, ch_arr, ch_len, T_target, n_eq_sw, seed):
    np.random.seed(seed)
    n_side = int(math.ceil(N**(1.0 / 3.0)))
    pos = np.empty((N, 3))
    # Uniformly spaced grid indices
    tot_g = n_side * n_side * n_side
    perm_g = np.random.permutation(tot_g)
    step_g = L / n_side
    for i in range(N):
        g = perm_g[i]
        ix = g // (n_side * n_side)
        iy = (g // n_side) % n_side
        iz = g % n_side
        pos[i, 0] = (ix * step_g + 0.05 * np.random.randn()) % L
        pos[i, 1] = (iy * step_g + 0.05 * np.random.randn()) % L
        pos[i, 2] = (iz * step_g + 0.05 * np.random.randn()) % L
    s_arr = np.random.permutation(N)
    rk = np.empty(N, dtype=np.int64)
    for r in range(N):
        rk[s_arr[r]] = r

    r_list = 2.45
    half_skin = 0.5 * (r_list - 1.25 * sig_sorted[N - 1])
    half_skin2 = half_skin * half_skin
    nb_idx, nb_r2, nb_cnt, ref_pos = build_nl_nb(pos, L, r_list)
    K_blk = ch_arr.shape[0]
    invL = 1.0 / L

    # Stage 1: melt at T=0.40 (400 sw), Stage 2: anneal to T_target, Stage 3: equilibrate n_eq_sw at T_target
    stages_T = np.array([0.40, 0.22, 0.13, T_target])
    stages_sw = np.array([400, 500, 1000, n_eq_sw])
    for st in range(4):
        Tc = stages_T[st]
        beta = 1.0 / Tc
        delta = 0.11 * (Tc / 0.10)**0.45
        if delta > 0.22: delta = 0.22
        if delta < 0.04: delta = 0.04
        need_r2 = True
        for sw in range(stages_sw[st]):
            if sw % 4 == 0:
                if need_r2:
                    refresh_nb_r2(pos, nb_idx, nb_r2, nb_cnt, L)
                    need_r2 = False
                steps = 0; budget = N // 2
                while steps < budget:
                    ck = np.random.randint(0, K_blk)
                    mc = ch_len[ck]
                    if mc < 2: break
                    d = 1 if np.random.random() < 0.5 else -1
                    a = np.random.randint(0, mc)
                    n_do = mc if mc < (budget - steps) else (budget - steps)
                    for _ in range(n_do):
                        steps += 1; an = a + d
                        if an < 0: a = mc - 1; continue
                        if an >= mc: a = 0; continue
                        r1 = ch_arr[ck, a]; r2 = ch_arr[ck, an]
                        u = s_arr[r1]; w = s_arr[r2]
                        dE = (eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, r2, w) +
                              eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, w, r1, u) -
                              eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, u, r1, w) -
                              eval_nl_r2(nb_idx, nb_r2, nb_cnt, rk, inv_sij2, w, r2, u))
                        if dE <= 0.0 or (beta * dE < 50.0 and np.random.random() < np.exp(-beta * dE)):
                            rk[u] = r2; rk[w] = r1
                            s_arr[r1] = w; s_arr[r2] = u
                        a = an
            else:
                for _ in range(N):
                    i = np.random.randint(0, N); ri = rk[i]
                    nx = (pos[i, 0] + (2.0 * np.random.random() - 1.0) * delta) % L
                    ny = (pos[i, 1] + (2.0 * np.random.random() - 1.0) * delta) % L
                    nz = (pos[i, 2] + (2.0 * np.random.random() - 1.0) * delta) % L
                    dE = dE_trans_nl(pos, nb_idx, nb_cnt, rk, inv_sij2, L, invL, i, ri, nx, ny, nz)
                    if dE <= 0.0 or (beta * dE < 50.0 and np.random.random() < np.exp(-beta * dE)):
                        pos[i, 0] = nx; pos[i, 1] = ny; pos[i, 2] = nz
                need_r2 = True
                if check_rebuild_nl(pos, ref_pos, L, half_skin2):
                    nb_idx, nb_r2, nb_cnt, ref_pos = build_nl_nb(pos, L, r_list)
                    need_r2 = False
    return pos, rk, s_arr


def make_chain_table(psi_sorted, T, K_blk=512, seed=99):
    rng = np.random.default_rng(seed)
    chs = [build_isometric_chain(psi_sorted, (0.8 + 2.4 * rng.random()) * T, rng.random() * 3.2 * T)
           for _ in range(K_blk)]
    max_mc = max(len(c) for c in chs)
    ch_arr = np.zeros((K_blk, max_mc), dtype=np.int64)
    ch_len = np.zeros(K_blk, dtype=np.int64)
    for k, c in enumerate(chs):
        ch_len[k] = len(c); ch_arr[k, :len(c)] = c
    return ch_arr, ch_len


def _eq_worker(args):
    N, T, n_eq_sw, seed = args
    L = N**(1.0 / 3.0)
    sig_sorted = make_diameters(N)
    inv_sij2 = make_inv_sij2(sig_sorted)
    psi_sorted = (2.15 / 0.42) * (sig_sorted**0.42 - sig_sorted[0]**0.42)
    ch_arr, ch_len = make_chain_table(psi_sorted, T, 512, seed + 17)
    pos, rk, s_arr = equilibrate_bulk_nb(N, L, sig_sorted, inv_sij2, ch_arr, ch_len, T, n_eq_sw, seed)
    return pos, rk, s_arr


def _dyn_worker(args):
    (label, method_id, pos0, rk0, s0, sig_sorted, inv_sij2, ch_arr, ch_len,
     phi_sorted, L, T, eval_checkpoints, seed) = args
    beta = 1.0 / T
    delta = float(np.clip(0.11 * (T / 0.10)**0.45, 0.04, 0.22))
    # Warm-up compile before timing wall clock
    if HAS_NUMBA:
        _ = run_dynamics_nb(method_id, pos0, rk0, s0, sig_sorted, inv_sij2,
                            ch_arr, ch_len, phi_sorted, L, beta, delta,
                            np.array([100], dtype=np.int64), seed + 99999)
    t0 = time.perf_counter()
    out_pos, out_rk, out_evals, tot_cl, tot_cl_len, tot_sw_ev = run_dynamics_nb(
        method_id, pos0, rk0, s0, sig_sorted, inv_sij2,
        ch_arr, ch_len, phi_sorted, L, beta, delta, eval_checkpoints, seed
    )
    wall_s = time.perf_counter() - t0

    sig0 = sig_sorted[rk0]
    s_mean = float(np.mean(sig0)); s_var = float(np.var(sig0))
    lg_m = sig0 > 1.25
    n_cp = len(eval_checkpoints)
    Q_curve = np.empty(n_cp)
    Cs_curve = np.empty(n_cp)
    Csl_curve = np.empty(n_cp)
    for k in range(n_cp):
        Q_curve[k] = self_overlap_com(pos0, out_pos[k], L, 0.20)
        sk = sig_sorted[out_rk[k]]
        Cs_curve[k] = float(np.mean((sk - s_mean) * (sig0 - s_mean)) / s_var)
        Csl_curve[k] = float(np.mean((sk[lg_m] - s_mean) * (sig0[lg_m] - s_mean)) / s_var)

    # Interpolate tau_Q (Q = 1/e) in log-evals
    target = math.exp(-1.0)
    tau_Q_ev = float("nan")
    for k in range(n_cp):
        if Q_curve[k] <= target:
            if k == 0:
                tau_Q_ev = float(out_evals[0])
            else:
                q0, q1 = Q_curve[k - 1], Q_curve[k]
                e0, e1 = float(out_evals[k - 1]), float(out_evals[k])
                frac = (q0 - target) / max(1e-12, q0 - q1)
                tau_Q_ev = math.exp(math.log(e0) + frac * (math.log(e1) - math.log(e0)))
            break
    tau_Q_wall = tau_Q_ev * (wall_s / float(out_evals[-1])) if math.isfinite(tau_Q_ev) else float("nan")
    mean_cl = float(tot_cl_len / tot_cl) if tot_cl > 0 else 0.0
    ev_per_cl = float(tot_sw_ev / tot_cl) if tot_cl > 0 else 0.0

    return {
        "label": label, "evals": out_evals.tolist(),
        "Q": Q_curve.tolist(), "C_sig": Cs_curve.tolist(), "C_sig_large": Csl_curve.tolist(),
        "tau_Q_ev": tau_Q_ev, "tau_Q_wall": tau_Q_wall, "wall_s": wall_s,
        "mean_cl": mean_cl, "ev_per_cl": ev_per_cl,
    }


def measure_gauge_n256(pool):
    """Measure E[p|sigma]/MAD(p|sigma), optimal median gauge Phi*, random-pair acc, and gamma on N=256, T=0.065."""
    N = 256; L = N**(1.0 / 3.0); T = 0.065; beta = 1.0 / T
    sig_sorted = make_diameters(N)
    configs = pool.map(_eq_worker, [(N, T, 8000, 5000 + r) for r in range(8)])

    def p_ene_np(pos, sig, i, si_new, skip=-1):
        d = pos - pos[i]; d -= L * np.rint(d / L)
        r2 = np.sum(d * d, axis=1); r2[i] = 100.0
        if skip >= 0: r2[skip] = 100.0
        sij = 0.5 * (si_new + sig) * (1.0 - EPS_NA * np.abs(si_new - sig))
        x2 = np.minimum(r2 / (sij * sij), XC2)
        i2 = 1.0 / x2; i6 = i2 * i2 * i2
        return float(np.sum(i6 * i6 + C0 + C2 * x2 + C4 * x2 * x2))

    all_s = []; all_p = []
    eps = 1e-5
    for pos, rk, _ in configs:
        sig = sig_sorted[rk]
        p_loc = np.array([(p_ene_np(pos, sig, i, sig[i] + eps) - p_ene_np(pos, sig, i, sig[i] - eps)) / (2.0 * eps)
                          for i in range(N)])
        all_s.append(sig); all_p.append(p_loc)
    all_s = np.concatenate(all_s); all_p = np.concatenate(all_p)
    edges = np.quantile(all_s, np.linspace(0, 1, 7))
    ratios = []; s_mids = []; med_bins = []; sp_bins = []
    for b in range(6):
        msk = (all_s >= edges[b]) & (all_s <= edges[b + 1])
        pb = all_p[msk]
        med = float(np.median(pb))
        mad = float(np.mean(np.abs(pb - med)))
        ratios.append(float(np.mean(pb)) / mad)
        s_mids.append(float(np.mean(all_s[msk])))
        med_bins.append(med)
        sp_bins.append(float(np.std(pb)))

    # Fit concave power-law / linear median gauge: Phi'(s) = c0 * s^eta (monotone positive, concave Phi if eta <= 0)
    eta, log_c0 = np.polyfit(np.log(s_mids), np.log(med_bins), 1)
    c0_fit = float(np.exp(log_c0))
    eta = float(min(0.0, eta))  # enforce concavity Phi''(s) <= 0 for exact convex galloping!
    # Re-fit c0 at clipped eta
    c0_fit = float(np.mean(np.array(med_bins) / (np.array(s_mids)**eta)))

    def Phi_opt(s):
        if abs(eta + 1.0) < 1e-6:
            return c0_fit * np.log(s / sig_sorted[0])
        return (c0_fit / (eta + 1.0)) * (s**(eta + 1.0) - sig_sorted[0]**(eta + 1.0))

    # Random-pair acceptance test across 8000 pairs
    rng = np.random.default_rng(777)
    af = []; am = []; ag = []
    for pos, rk, _ in configs:
        sig = sig_sorted[rk]
        for _ in range(1000):
            i = int(rng.integers(0, N)); j = int(rng.integers(0, N - 1))
            if j >= i: j += 1
            si, sj = sig[i], sig[j]
            dE_ij = p_ene_np(pos, sig, i, sj, j) - p_ene_np(pos, sig, i, si, j)
            dE_ji = p_ene_np(pos, sig, j, si, i) - p_ene_np(pos, sig, j, sj, i)
            dPhi = float(Phi_opt(sj) - Phi_opt(si))
            af.append(min(1.0, math.exp(-beta * (dE_ij + dE_ji))) if beta * (dE_ij + dE_ji) < 50 else 0.0)
            am.append(math.exp(-beta * (max(0.0, dE_ij) + max(0.0, dE_ji))) if beta * (max(0.0, dE_ij) + max(0.0, dE_ji)) < 50 else 0.0)
            x_g = beta * (max(0.0, dE_ij - dPhi) + max(0.0, dE_ji + dPhi))
            ag.append(math.exp(-x_g) if x_g < 50 else 0.0)

    gamma, log_sp0 = np.polyfit(np.log(s_mids), np.log(sp_bins), 1)
    aniso = float((sig_sorted[-1] / sig_sorted[0])**(3.0 + gamma))
    return {
        "N": N, "T": T, "n_configs": 8,
        "ratio_bins": ratios, "ratio_min": float(min(ratios)), "ratio_max": float(max(ratios)),
        "s_mids": s_mids, "med_bins": med_bins, "sp_bins": sp_bins,
        "phi_c0": c0_fit, "phi_eta": eta,
        "acc_full": float(np.mean(af)), "acc_fmet": float(np.mean(am)), "acc_gfmet": float(np.mean(ag)),
        "gfmet_over_fmet": float(np.mean(ag) / np.mean(am)),
        "gfmet_frac_full": float(np.mean(ag) / np.mean(af)),
        "gamma": float(gamma), "sp0": float(np.exp(log_sp0)), "anisotropy": aniso,
    }


def measure_hs3d_bswap():
    """Verify isotropic bSwap vs rigid Swap acceptance on dense 3D additive hard spheres (HS3D, N=128)."""
    N = 128; phi_target = 0.58
    sig = make_diameters(N)
    v_tot = float(np.sum((math.pi / 6.0) * sig**3))
    L = (v_tot / phi_target)**(1.0 / 3.0)
    rng = np.random.default_rng(2026)

    # Generate an overlap-free dense 3D HS3D config cleanly via harmonic soft-core relaxation + swap equilibration
    from scipy.optimize import minimize as _minimize
    n_side = 6
    grid = np.mgrid[0:n_side, 0:n_side, 0:n_side].reshape(3, -1).T * (L / n_side)
    pos = (grid[rng.choice(len(grid), N, replace=False)] + 0.05 * rng.standard_normal((N, 3))) % L
    sij_mat = 0.5 * (sig[:, None] + sig[None, :])

    def soft_overlap_fg(xf):
        p = xf.reshape(N, 3) % L
        diff = p[None, :, :] - p[:, None, :]
        diff -= L * np.rint(diff / L)
        r2 = np.sum(diff * diff, axis=2)
        np.fill_diagonal(r2, 100.0)
        r = np.sqrt(r2)
        gap = (1.005 * sij_mat) - r
        msk = gap > 0.0
        e = 0.25 * float(np.sum(np.where(msk, gap * gap, 0.0)))
        # Force on i from j: -dE/dr_i = -(gap/r) * (r_j - r_i)
        coef = np.where(msk, gap / np.maximum(r, 1e-12), 0.0)
        f = -np.einsum("ij,ijd->id", coef, diff)
        return e, (-f).ravel()

    res_opt = _minimize(soft_overlap_fg, pos.ravel(), method="L-BFGS-B", jac=True, options={"maxiter": 500, "gtol": 1e-10})
    pos = res_opt.x.reshape(N, 3) % L

    def has_overlap_i(p, s, Lc, i, si_new, skip=-1):
        d = p - p[i]; d -= Lc * np.rint(d / Lc)
        r2 = np.sum(d * d, axis=1); r2[i] = 100.0
        if skip >= 0: r2[skip] = 100.0
        sij = 0.5 * (si_new + s)
        return bool(np.any(r2 < sij * sij))

    def any_overlap(p, s, Lc):
        d = p[:, None, :] - p[None, :, :]; d -= Lc * np.rint(d / Lc)
        r2 = np.sum(d * d, axis=2); np.fill_diagonal(r2, 100.0)
        sij = 0.5 * (s[:, None] + s[None, :])
        return bool(np.any(r2 < sij * sij))

    assert not any_overlap(pos, sig, L), "Failed to obtain overlap-free HS3D state!"
    # Equilibrate 400 sweeps at phi_target using hard-sphere translation + swap MC
    for _ in range(400):
        for _ in range(N):
            i = int(rng.integers(0, N)); op = pos[i].copy()
            pos[i] = (op + rng.uniform(-0.07, 0.07, 3)) % L
            if has_overlap_i(pos, sig, L, i, sig[i]):
                pos[i] = op
        for _ in range(N // 2):
            i = int(rng.integers(0, N)); j = int(rng.integers(0, N - 1))
            if j >= i: j += 1
            if not has_overlap_i(pos, sig, L, i, sig[j], j) and not has_overlap_i(pos, sig, L, j, sig[i], i):
                sig[i], sig[j] = sig[j], sig[i]

    assert not any_overlap(pos, sig, L)
    # Compare rigid Swap vs bSwap acceptance on 4,000 disjoint pairs (r_ij > 2*Rb)
    Rb = 1.65; c_b = 0.25; eps_b = 0.15; Vb = Rb**3
    def F_map(v): return v + eps_b * math.log(v / (Vb - v))
    def F_prime(v): return 1.0 + eps_b * Vb / (v * (Vb - v))
    def F_inv(y):
        v_lo = 1e-12 * Vb; v_hi = Vb * (1.0 - 1e-12)
        v = 0.5 * (v_lo + v_hi)
        for _ in range(50):
            fv = F_map(v) - y
            if abs(fv) < 1e-13 * max(1.0, abs(y)): break
            if fv < 0: v_lo = v
            else: v_hi = v
            vn = v - fv / F_prime(v)
            v = vn if (v_lo < vn < v_hi) else 0.5 * (v_lo + v_hi)
        return v

    acc_rigid = 0; acc_bswap = 0; n_pairs = 4000
    tried = 0
    while tried < n_pairs:
        i = int(rng.integers(0, N)); j = int(rng.integers(0, N - 1))
        if j >= i: j += 1
        d = pos[j] - pos[i]; d -= L * np.rint(d / L)
        if float(np.dot(d, d)) <= (2.0 * Rb)**2:
            continue
        tried += 1
        if (not has_overlap_i(pos, sig, L, i, sig[j], j)) and (not has_overlap_i(pos, sig, L, j, sig[i], i)):
            acc_rigid += 1
        s_shift = c_b * (sig[j]**3 - sig[i]**3)
        p_new = pos.copy(); s_new = sig.copy(); s_new[i], s_new[j] = sig[j], sig[i]
        logJ = 0.0
        for c_id, sgn in ((i, +s_shift), (j, -s_shift)):
            df = pos - pos[c_id]; df -= L * np.rint(df / L)
            rn = np.linalg.norm(df, axis=1)
            for k in np.where((rn > 1e-12) & (rn < Rb))[0]:
                vk = float(rn[k]**3)
                vkn = F_inv(F_map(vk) + sgn)
                p_new[k] = (pos[c_id] + (vkn / vk)**(1.0 / 3.0) * df[k]) % L
                logJ += math.log(F_prime(vk) / F_prime(vkn))
        if not any_overlap(p_new, s_new, L):
            if logJ >= 0.0 or rng.random() < math.exp(logJ):
                acc_bswap += 1

    return {
        "N": N, "phi": phi_target, "Rb": Rb, "c_b": c_b, "eps_b": eps_b,
        "n_disjoint_pairs": n_pairs,
        "acc_rigid_swap": acc_rigid / n_pairs,
        "acc_bswap": acc_bswap / n_pairs,
        "ratio_bswap_to_rigid": (acc_bswap / max(1, acc_rigid)),
    }


def summarize_group(runs):
    evals = runs[0]["evals"]
    Q_mat = np.array([r["Q"] for r in runs])
    Cs_mat = np.array([r["C_sig"] for r in runs])
    Csl_mat = np.array([r["C_sig_large"] for r in runs])
    taus_ev = np.array([r["tau_Q_ev"] for r in runs])
    taus_w = np.array([r["tau_Q_wall"] for r in runs])
    n = len(runs)
    # Also compute tau_Q on ensemble-averaged Q(t)
    Qm = Q_mat.mean(axis=0); target = math.exp(-1.0)
    tau_mean_curve = float("nan")
    for k in range(len(evals)):
        if Qm[k] <= target:
            if k == 0: tau_mean_curve = float(evals[0])
            else:
                q0, q1 = Qm[k - 1], Qm[k]
                frac = (q0 - target) / max(1e-12, q0 - q1)
                tau_mean_curve = math.exp(math.log(evals[k - 1]) + frac * (math.log(evals[k]) - math.log(evals[k - 1])))
            break
    valid_ev = taus_ev[np.isfinite(taus_ev)]
    valid_w = taus_w[np.isfinite(taus_w)]
    return {
        "n_runs": n,
        "evals": evals,
        "Q_mean": Qm.tolist(),
        "Q_sem": (Q_mat.std(axis=0, ddof=1) / math.sqrt(n)).tolist(),
        "C_sig_mean": Cs_mat.mean(axis=0).tolist(),
        "C_sig_large_mean": Csl_mat.mean(axis=0).tolist(),
        "tau_Q_ev_runs": [float(x) if math.isfinite(x) else None for x in taus_ev],
        "tau_Q_ev_mean": float(valid_ev.mean()) if len(valid_ev) else None,
        "tau_Q_ev_sem": float(valid_ev.std(ddof=1) / math.sqrt(len(valid_ev))) if len(valid_ev) > 1 else None,
        "tau_Q_ev_from_mean_Q": tau_mean_curve if math.isfinite(tau_mean_curve) else None,
        "tau_Q_wall_mean": float(valid_w.mean()) if len(valid_w) else None,
        "tau_Q_wall_sem": float(valid_w.std(ddof=1) / math.sqrt(len(valid_w))) if len(valid_w) > 1 else None,
        "wall_s_mean": float(np.mean([r["wall_s"] for r in runs])),
        "mean_cl": float(np.mean([r["mean_cl"] for r in runs])),
        "ev_per_cl": float(np.mean([r["ev_per_cl"] for r in runs])),
    }


def run_bulk_suite(pool, N, T, n_runs, n_eq_sw, max_evals, phi_c0, phi_eta, method_specs, seed_base):
    L = N**(1.0 / 3.0)
    sig_sorted = make_diameters(N)
    inv_sij2 = make_inv_sij2(sig_sorted)
    psi_sorted = (2.15 / 0.42) * (sig_sorted**0.42 - sig_sorted[0]**0.42)
    ch_arr, ch_len = make_chain_table(psi_sorted, T, 512, seed_base + 5)

    print(f"  Equilibrating {n_runs} independent N={N}, T={T} configs ({n_eq_sw} iso-kSwap sweeps)...")
    t_eq = time.time()
    eq_cfgs = pool.map(_eq_worker, [(N, T, n_eq_sw, seed_base + 100 + r) for r in range(n_runs)])
    print(f"    Equilibrated in {time.time() - t_eq:.1f}s.")

    eval_cps = np.unique(np.geomspace(max_evals / 200.0, max_evals, 36).astype(np.int64))
    phi_base = (phi_c0 / (phi_eta + 1.0)) * (sig_sorted**(phi_eta + 1.0) - sig_sorted[0]**(phi_eta + 1.0))

    tasks = []
    for mi, (label, mid, alpha) in enumerate(method_specs):
        phi_arr = np.zeros(N) if mid != 2 else (alpha * phi_base)
        for r in range(n_runs):
            tasks.append((label, mid, eq_cfgs[r][0], eq_cfgs[r][1], eq_cfgs[r][2],
                          sig_sorted, inv_sij2, ch_arr, ch_len, phi_arr, L, T,
                          eval_cps, seed_base + 1000 + 50 * mi + r))
    t_run = time.time()
    raw_outs = pool.map(_dyn_worker, tasks)
    print(f"    Completed {len(tasks)} trajectories in {time.time() - t_run:.1f}s.")

    summary = {"N": N, "T": T, "n_runs": n_runs, "n_eq_sw": n_eq_sw, "max_evals": int(max_evals), "methods": {}}
    for mi, (label, _, _) in enumerate(method_specs):
        chunk = raw_outs[mi * n_runs:(mi + 1) * n_runs]
        s = summarize_group(chunk)
        summary["methods"][label] = s
        tq = (f"{s['tau_Q_ev_mean']:.3e} +/- {s['tau_Q_ev_sem']:.2e}"
              if (s["tau_Q_ev_mean"] is not None and s["tau_Q_ev_sem"] is not None)
              else (f"{s['tau_Q_ev_mean']:.3e}" if s["tau_Q_ev_mean"] is not None else "not reached"))
        tw = f"{s['tau_Q_wall_mean']:.3f}s" if s["tau_Q_wall_mean"] is not None else "---"
        cl = f"<n_c>={s['mean_cl']:.2f}, ev/cl={s['ev_per_cl']:.1f}" if s["mean_cl"] > 0 else "---"
        print(f"    {label:18s} | tau_Q={tq:24s} | wall={tw:8s} | Q_end={s['Q_mean'][-1]:.3f} | C_sig_lg={s['C_sig_large_mean'][-1]:.3f} | {cl}")
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=24)
    ap.add_argument("--out", type=str,
                    default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "scaling_benchmark.json"))
    args = ap.parse_args()
    n_workers = min(32, max(1, args.workers), os.cpu_count() or 1)
    t_all = time.time()
    print(f"PC-004478 Bulk Scaling Benchmark (backend={'numba ' + numba.__version__ if HAS_NUMBA else 'pure-numpy'}, workers={n_workers})")

    with mp.Pool(processes=n_workers) as pool:
        print("\n[1/5] Measuring N=256, T=0.065 optimal median gauge & stress anisotropy...")
        gauge_256 = measure_gauge_n256(pool)
        print(f"  <p>/MAD(p) in [{gauge_256['ratio_min']:.2f}x, {gauge_256['ratio_max']:.2f}x], "
              f"gfMet={gauge_256['acc_gfmet']:.4f} ({gauge_256['gfmet_over_fmet']:.2f}x over fMet {gauge_256['acc_fmet']:.4f}, "
              f"{100*gauge_256['gfmet_frac_full']:.1f}% of Full-Met {gauge_256['acc_full']:.4f}), "
              f"gamma={gauge_256['gamma']:.3f}, aniso={gauge_256['anisotropy']:.2f}x")

        print("\n[2/5] Measuring 3D HS3D (N=128, phi=0.58) rigid Swap vs isotropic bSwap acceptance...")
        hs3d_res = measure_hs3d_bswap()
        print(f"  HS3D rigid Swap acc={hs3d_res['acc_rigid_swap']:.4f} vs bSwap acc={hs3d_res['acc_bswap']:.4f} "
              f"(ratio={hs3d_res['ratio_bswap_to_rigid']:.2f}x)")

        print("\n[3/5] Running N=512, T=0.072 bulk dynamics (8 runs x 5 methods)...")
        specs_512_72 = [
            ("Swap", 0, 0.0),
            ("cSwap-Gallop", 1, 0.0),
            ("gcSwap-0.75", 2, 0.75),
            ("kSwap", 3, 0.0),
            ("iso-kSwap", 4, 0.0),
        ]
        bulk_512_72 = run_bulk_suite(pool, 512, 0.072, 8, 12000, 22_000_000,
                                     gauge_256["phi_c0"], gauge_256["phi_eta"], specs_512_72, 10000)

        print("\n[4/5] Running N=512, T=0.062 deep-supercooled bulk dynamics (8 runs x 3 top methods)...")
        specs_512_62 = [
            ("Swap", 0, 0.0),
            ("kSwap", 3, 0.0),
            ("iso-kSwap", 4, 0.0),
        ]
        bulk_512_62 = run_bulk_suite(pool, 512, 0.062, 8, 25000, 32_000_000,
                                     gauge_256["phi_c0"], gauge_256["phi_eta"], specs_512_62, 20000)

        print("\n[5/5] Running N=1024, T=0.072 thinning-floor & scaling benchmark (6 runs x 8 methods)...")
        specs_1024_72 = [
            ("Swap", 0, 0.0),
            ("cSwap-Gallop", 1, 0.0),
            ("gcSwap-0.50", 2, 0.50),
            ("gcSwap-0.75", 2, 0.75),
            ("gcSwap-0.95", 2, 0.95),
            ("gcSwap-1.05", 2, 1.05),
            ("kSwap", 3, 0.0),
            ("iso-kSwap", 4, 0.0),
        ]
        bulk_1024_72 = run_bulk_suite(pool, 1024, 0.072, 6, 10000, 48_000_000,
                                      gauge_256["phi_c0"], gauge_256["phi_eta"], specs_1024_72, 30000)

    out_data = {
        "metadata": {
            "script": "run_scaling_benchmark.py",
            "backend": f"numba {numba.__version__}" if HAS_NUMBA else "pure-numpy",
            "python": platform.python_version(),
            "numpy": np.__version__,
            "workers": n_workers,
            "wall_s": time.time() - t_all,
        },
        "gauge_n256": gauge_256,
        "hs3d_bswap": hs3d_res,
        "bulk_n512_T0072": bulk_512_72,
        "bulk_n512_T0062": bulk_512_62,
        "bulk_n1024_T0072": bulk_1024_72,
    }
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w") as f:
        json.dump(out_data, f, indent=2)
    print(f"\nSaved {args.out} cleanly in {time.time() - t_all:.1f}s!")


if __name__ == "__main__":
    main()
