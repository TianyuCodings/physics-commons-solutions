#!/usr/bin/env python3
"""
Production Monte Carlo simulation script for Physics Commons PC-5701 (PC-005701):
Finite-size corrections to the backbone three-point ratio in the critical hexagonal
O(2) loop model at x_+ = x_- = 1/sqrt(2).

Model & Algorithm:
  - Dual periodic L x L triangular-lattice generalized Ising representation of the
    hexagonal O(2) loop model at x_+ = x_- = 1/sqrt(2) (domain fugacity n = 2,
    bond-occupation probability p = 1 - 1/sqrt(2)), using the exact cluster update
    of Fang, Ke, Zhong, and Deng (Phys. Rev. E 105, 044122, 2022; arXiv:2112.10162).
  - Exact iterative Tarjan 2-edge-connected components (backbone blobs) and bridge-tree
    forest construction, with Heavy-Light Decomposition (HLD) for exact bridge-tree
    distances d_T(v_i, v_j) and exact equilateral-triangle median branch counts
    (p0, p1, p2, p3) separated individually.
  - Full-lattice averaging over all V = L^2 equilateral triangles
    (x, y), (x+r, y), (x, y+r) mod L (single-spin-species normalization via 1/(2V),
    averaging both spin species as in Li et al., Phys. Rev. E 113, 034115, 2026).

Reproducibility:
  - Deterministic 64-bit PRNG (xorshift64* seeded via splitmix64 from BASE_SEED, L,
    and chain index c = 0 .. n_chains - 1).
  - Each chain records half-1 and half-2 averages separately for exact leave-one-out
    jackknife error estimation across independent chains and half-1 vs half-2
    thermalization drift checks.

Dependencies:
  - Python 3, numpy, numba.

Usage:
  - Fast verification (brute-force BFS bridge-tree check on L=8,16,32 + bit-exact determinism + L=32 smoke test):
      python3 run_fast.py --selftest
  - Run a single lattice size L (power of 2, L >= 32):
      python3 run_fast.py --L 256 --workers 16 --outdir prod_data
  - Reproduce the full production dataset (L = 32 .. 8192):
      python3 run_fast.py --all --workers 10 --outdir prod_data
"""
import argparse
import math
import os
import time
from multiprocessing import Pool

import numpy as np
from numba import njit

P_BOND = 1.0 - 1.0 / math.sqrt(2.0)
BASE_SEED = 0x57012026ABCDEF01  # Fixed documented production base seed

# Exact production run table:
#   L: (n_chains, n_therm, n_meas_per_chain, sweeps_per_meas, max_workers)
# Total measurements:
#   L=32:    480,000   L=64:   240,000   L=128:  120,000   L=256:  57,600
#   L=512:    24,000   L=1024:   9,600   L=2048:   2,400   L=4096:    960
#   L=8192:      480
PRODUCTION_CONFIG = {
    32:    (48, 200, 10000, 2, 10),
    64:    (48, 200,  5000, 2, 10),
    128:   (48, 150,  2500, 2, 10),
    256:   (48, 120,  1200, 2, 10),
    512:   (48, 100,   500, 2, 10),
    1024:  (48,  80,   200, 3, 10),
    2048:  (24,  50,   100, 2, 10),
    4096:  (24,  40,    40, 2, 10),
    8192:  (24, 100,    20, 2, 10),
}


def default_r_vals(L):
    """Powers of 2 up to L/2 plus integer brackets around sqrt(L/2) and sqrt(L)."""
    rs = [1 << k for k in range(int(round(math.log2(L))))]
    for rt in (math.sqrt(L / 2.0), math.sqrt(float(L))):
        rs.append(int(math.floor(rt)))
        rs.append(int(math.ceil(rt)))
    return sorted(set(r for r in rs if 1 <= r <= L // 2))


def chain_seed(L, chain_idx, base_seed=BASE_SEED):
    """Deterministic splitmix64 seed for lattice size L and chain index chain_idx."""
    x = (base_seed ^ ((L & 0xFFFFFFFF) << 20) ^ ((chain_idx + 1) * 0x9E3779B97F4A7C15)) & 0xFFFFFFFFFFFFFFFF
    x = (x + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
    x = ((x ^ (x >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
    x = ((x ^ (x >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
    x = (x ^ (x >> 31)) & 0xFFFFFFFFFFFFFFFF
    return int(x | 1)


# =============================================================================
# NUMBA-ACCELERATED KERNELS
# =============================================================================
@njit(cache=False)
def xorshift64star(state):
    x = state[0]
    x ^= (x >> np.uint64(12))
    x ^= (x << np.uint64(25))
    x ^= (x >> np.uint64(27))
    state[0] = x
    return x * np.uint64(2685821657736338717)


@njit(cache=False)
def rand_float(state):
    return float(xorshift64star(state) >> np.uint64(11)) * (1.0 / 9007199254740992.0)


@njit(cache=False)
def rand_bit(state):
    return np.int8((xorshift64star(state) >> np.uint64(63)) & np.uint64(1))


@njit(cache=False)
def init_random_spins(V, rng_state):
    spins = np.empty(V, dtype=np.int8)
    for i in range(V):
        spins[i] = np.int8(1) if rand_bit(rng_state) == 1 else np.int8(-1)
    return spins


@njit(cache=False)
def one_sweep_pow2(shift, spins, rng_state, visited, act, stack, par):
    """Exact Fang et al. (2022) cluster update on periodic L x L triangular lattice (L = 2^shift)."""
    L = 1 << shift
    mask = L - 1
    V = L * L
    visited[:] = 0
    for s in range(V):
        if visited[s] != 0:
            continue
        a = rand_bit(rng_state)
        s0 = spins[s]
        visited[s] = 1
        act[s] = a
        top = 0
        stack[0] = s
        while top >= 0:
            u = stack[top]
            top -= 1
            y = u >> shift
            x = u & mask
            xp = (x + 1) & mask
            xm = (x - 1) & mask
            yp = ((y + 1) & mask) << shift
            ym = ((y - 1) & mask) << shift
            yL = y << shift

            v = yL | xp
            if visited[v] == 0 and spins[v] == s0:
                visited[v] = 1; act[v] = a; top += 1; stack[top] = v
            v = yL | xm
            if visited[v] == 0 and spins[v] == s0:
                visited[v] = 1; act[v] = a; top += 1; stack[top] = v
            v = yp | x
            if visited[v] == 0 and spins[v] == s0:
                visited[v] = 1; act[v] = a; top += 1; stack[top] = v
            v = ym | x
            if visited[v] == 0 and spins[v] == s0:
                visited[v] = 1; act[v] = a; top += 1; stack[top] = v
            v = ym | xp
            if visited[v] == 0 and spins[v] == s0:
                visited[v] = 1; act[v] = a; top += 1; stack[top] = v
            v = yp | xm
            if visited[v] == 0 and spins[v] == s0:
                visited[v] = 1; act[v] = a; top += 1; stack[top] = v

    for i in range(V):
        par[i] = i

    p_bond = P_BOND
    for y in range(L):
        yL = y << shift
        ypL = ((y + 1) & mask) << shift
        ymL = ((y - 1) & mask) << shift
        for x in range(L):
            u = yL | x
            xp = (x + 1) & mask
            au = act[u]
            su = spins[u]

            # Edge 0: (x+1, y)
            v = yL | xp
            if au == 0 or act[v] == 0 or (su == spins[v] and rand_float(rng_state) < p_bond):
                ru = u
                while par[ru] != ru:
                    par[ru] = par[par[ru]]
                    ru = par[ru]
                rv = v
                while par[rv] != rv:
                    par[rv] = par[par[rv]]
                    rv = par[rv]
                if ru != rv:
                    if ru < rv: par[rv] = ru
                    else: par[ru] = rv

            # Edge 1: (x, y+1)
            v = ypL | x
            if au == 0 or act[v] == 0 or (su == spins[v] and rand_float(rng_state) < p_bond):
                ru = u
                while par[ru] != ru:
                    par[ru] = par[par[ru]]
                    ru = par[ru]
                rv = v
                while par[rv] != rv:
                    par[rv] = par[par[rv]]
                    rv = par[rv]
                if ru != rv:
                    if ru < rv: par[rv] = ru
                    else: par[ru] = rv

            # Edge 2: (x+1, y-1)
            v = ymL | xp
            if au == 0 or act[v] == 0 or (su == spins[v] and rand_float(rng_state) < p_bond):
                ru = u
                while par[ru] != ru:
                    par[ru] = par[par[ru]]
                    ru = par[ru]
                rv = v
                while par[rv] != rv:
                    par[rv] = par[par[rv]]
                    rv = par[rv]
                if ru != rv:
                    if ru < rv: par[rv] = ru
                    else: par[ru] = rv

    for i in range(V):
        r = par[i]
        if r == i:
            visited[i] = rand_bit(rng_state)
        else:
            while par[r] != r:
                r = par[r]
            par[i] = r
    for i in range(V):
        if visited[par[i]] == 1:
            spins[i] = -spins[i]


@njit(cache=False)
def tarjan_and_hld_pow2(shift, spins, fk, bb, dlp, nxt, dfs_st, comp_st, bp_vert):
    """
    Iterative Tarjan 2-edge-connected components + FK cluster labels + exact bridge-tree
    Heavy-Light Decomposition (reusing dlp[:,0..2] as t_par/t_depth/t_sz, dfs_st as
    t_heavy, comp_st as t_head after DFS finishes, saving ~40% RAM).
    Returns (n_fk, n_bb, n_bridges).
    """
    L = 1 << shift
    mask = L - 1
    V = L * L
    for i in range(V):
        dlp[i, 0] = -1
        nxt[i] = 0
    n_fk = 0
    n_bb = 0
    n_bridges = 0
    timer = 0

    for s in range(V):
        if dlp[s, 0] != -1:
            continue
        s0 = spins[s]
        fk[s] = n_fk
        dlp[s, 0] = timer
        dlp[s, 1] = timer
        dlp[s, 2] = -1
        timer += 1
        dtop = 0
        dfs_st[0] = s
        ctop = 0
        comp_st[0] = s

        while dtop >= 0:
            u = dfs_st[dtop]
            k = nxt[u]
            if k < 6:
                nxt[u] = k + 1
                y = u >> shift
                x = u & mask
                if k == 0:
                    v = (y << shift) | ((x + 1) & mask)
                elif k == 1:
                    v = (y << shift) | ((x - 1) & mask)
                elif k == 2:
                    v = (((y + 1) & mask) << shift) | x
                elif k == 3:
                    v = (((y - 1) & mask) << shift) | x
                elif k == 4:
                    v = (((y - 1) & mask) << shift) | ((x + 1) & mask)
                else:
                    v = (((y + 1) & mask) << shift) | ((x - 1) & mask)

                if spins[v] != s0 or v == dlp[u, 2]:
                    continue
                dv = dlp[v, 0]
                if dv == -1:
                    fk[v] = n_fk
                    dlp[v, 0] = timer
                    dlp[v, 1] = timer
                    dlp[v, 2] = u
                    timer += 1
                    dtop += 1
                    dfs_st[dtop] = v
                    ctop += 1
                    comp_st[ctop] = v
                else:
                    if dv < dlp[u, 1]:
                        dlp[u, 1] = dv
            else:
                dtop -= 1
                p = dlp[u, 2]
                if p != -1:
                    lu = dlp[u, 1]
                    if lu < dlp[p, 1]:
                        dlp[p, 1] = lu
                    if lu > dlp[p, 0]:
                        while True:
                            w = comp_st[ctop]
                            ctop -= 1
                            bb[w] = n_bb
                            if w == u:
                                break
                        bp_vert[n_bb] = p
                        n_bb += 1
                        n_bridges += 1

        while ctop >= 0:
            w = comp_st[ctop]
            ctop -= 1
            bb[w] = n_bb
        bp_vert[n_bb] = -1
        n_bb += 1
        n_fk += 1

    # Reuse dlp[:,0] = t_par, dlp[:,1] = t_depth, dlp[:,2] = t_sz,
    # dfs_st = t_heavy, comp_st = t_head (safe because n_bb <= V and Tarjan finished).
    for c in range(n_bb):
        pv = bp_vert[c]
        dlp[c, 0] = -1 if pv == -1 else bb[pv]
        dlp[c, 2] = 1
        dfs_st[c] = -1

    # Bottom-up (t_par[c] > c or -1 by Tarjan post-order)
    for c in range(n_bb):
        p = dlp[c, 0]
        if p != -1:
            dlp[p, 2] += dlp[c, 2]
            hc = dfs_st[p]
            if hc == -1 or dlp[c, 2] > dlp[hc, 2]:
                dfs_st[p] = c

    # Top-down
    for c in range(n_bb - 1, -1, -1):
        p = dlp[c, 0]
        if p == -1:
            dlp[c, 1] = 0
            comp_st[c] = c
        else:
            dlp[c, 1] = dlp[p, 1] + 1
            comp_st[c] = comp_st[p] if dfs_st[p] == c else c

    return n_fk, n_bb, n_bridges


@njit(cache=False)
def tree_dist_packed(a, b, dlp, t_head):
    if a == b:
        return 0
    da = dlp[a, 1]
    db = dlp[b, 1]
    u = a
    v = b
    while t_head[u] != t_head[v]:
        if dlp[t_head[u], 1] >= dlp[t_head[v], 1]:
            u = dlp[t_head[u], 0]
        else:
            v = dlp[t_head[v], 0]
    lca = u if dlp[u, 1] < dlp[v, 1] else v
    return da + db - 2 * dlp[lca, 1]


@njit(cache=False)
def measure_full_pow2(shift, fk, bb, n_fk, n_bb, dlp, t_head, r_vals,
                      fsz, bsz, scalars_out, arrays_out):
    """
    Exact full-lattice measurement of global moments and equilateral triangle observables.
    scalars_out (len 5): [D2, B2, D1, B1, n_bridges/V]
    arrays_out (12, nr):
      0: p2f    1: p3f    2: p2b    3: p3b    4: p2b3f
      5: ed2    6: p2d1   7: ed2_3f
      8: p0     9: p1    10: p2    11: p3
    All pair/triplet averages normalized by 2*V (single-spin-species convention).
    """
    L = 1 << shift
    mask = L - 1
    V = L * L
    for i in range(n_fk):
        fsz[i] = 0
    for i in range(n_bb):
        bsz[i] = 0
    for i in range(V):
        fsz[fk[i]] += 1
        bsz[bb[i]] += 1

    d2 = 0.0
    d1 = 0
    for i in range(n_fk):
        s = fsz[i]
        d2 += float(s) * float(s)
        if s > d1:
            d1 = s
    b2 = 0.0
    b1 = 0
    for i in range(n_bb):
        s = bsz[i]
        b2 += float(s) * float(s)
        if s > b1:
            b1 = s
    scalars_out[0] += d2 / float(V)
    scalars_out[1] += b2 / float(V)
    scalars_out[2] += float(d1)
    scalars_out[3] += float(b1)

    inv2V = 1.0 / (2.0 * float(V))
    inv6V = 1.0 / (6.0 * float(V))
    nr = len(r_vals)

    for ri in range(nr):
        r = r_vals[ri]
        c_p2f = 0; c_p3f = 0; c_p2b = 0; c_p3b = 0; c_p2b3f = 0
        c_ed2 = 0; c_p2d1 = 0; c_ed2_3f = 0
        c_p0 = 0; c_p1 = 0; c_p2 = 0; c_p3 = 0

        for y in range(L):
            y0 = y << shift
            yr = ((y + r) & mask) << shift
            for x in range(L):
                xr = (x + r) & mask
                u1 = y0 | x
                u2 = y0 | xr
                u3 = yr | x
                f1 = fk[u1]; f2 = fk[u2]; f3 = fk[u3]
                f12 = (f1 == f2); f13 = (f1 == f3); f23 = (f2 == f3)
                if f12 or f13 or f23:
                    b1v = bb[u1]; b2v = bb[u2]; b3v = bb[u3]
                    if f12 and f13:
                        c_p2f += 3; c_p3f += 1
                        b12 = (b1v == b2v); b13 = (b1v == b3v); b23 = (b2v == b3v)
                        if b12 and b13:
                            c_p2b += 3; c_p3b += 1; c_p2b3f += 3; c_p0 += 1
                        elif b12 or b13 or b23:
                            c_p2b += 1; c_p2b3f += 1; c_p1 += 1
                            d = tree_dist_packed(b1v, b3v, dlp, t_head) if b12 else tree_dist_packed(b1v, b2v, dlp, t_head)
                            c_ed2 += 2 * d; c_ed2_3f += 2 * d
                            if d == 1:
                                c_p2d1 += 2
                        else:
                            d12 = tree_dist_packed(b1v, b2v, dlp, t_head)
                            d13 = tree_dist_packed(b1v, b3v, dlp, t_head)
                            d23 = tree_dist_packed(b2v, b3v, dlp, t_head)
                            c_ed2 += d12 + d13 + d23
                            c_ed2_3f += d12 + d13 + d23
                            if d12 == 1: c_p2d1 += 1
                            if d13 == 1: c_p2d1 += 1
                            if d23 == 1: c_p2d1 += 1
                            # Strict triangle inequality <=> median m not in {b1v, b2v, b3v} <=> all 3 branches > 0
                            if (d12 + d13 > d23) and (d12 + d23 > d13) and (d13 + d23 > d12):
                                c_p3 += 1
                            else:
                                c_p2 += 1
                    else:
                        c_p2f += 1
                        if f12:
                            if b1v == b2v:
                                c_p2b += 1
                            else:
                                d = tree_dist_packed(b1v, b2v, dlp, t_head)
                                c_ed2 += d
                                if d == 1: c_p2d1 += 1
                        elif f13:
                            if b1v == b3v:
                                c_p2b += 1
                            else:
                                d = tree_dist_packed(b1v, b3v, dlp, t_head)
                                c_ed2 += d
                                if d == 1: c_p2d1 += 1
                        else:
                            if b2v == b3v:
                                c_p2b += 1
                            else:
                                d = tree_dist_packed(b2v, b3v, dlp, t_head)
                                c_ed2 += d
                                if d == 1: c_p2d1 += 1

        arrays_out[0, ri] += c_p2f * inv6V
        arrays_out[1, ri] += c_p3f * inv2V
        arrays_out[2, ri] += c_p2b * inv6V
        arrays_out[3, ri] += c_p3b * inv2V
        arrays_out[4, ri] += c_p2b3f * inv6V
        arrays_out[5, ri] += c_ed2 * inv6V
        arrays_out[6, ri] += c_p2d1 * inv6V
        arrays_out[7, ri] += c_ed2_3f * inv6V
        arrays_out[8, ri] += c_p0 * inv2V
        arrays_out[9, ri] += c_p1 * inv2V
        arrays_out[10, ri] += c_p2 * inv2V
        arrays_out[11, ri] += c_p3 * inv2V


def run_single_chain(args):
    L, r_vals, n_therm, n_meas, sweeps_per_meas, seed = args
    shift = int(round(math.log2(L)))
    assert (1 << shift) == L, f"L must be power of 2, got {L}"
    V = L * L
    rng_state = np.array([np.uint64(seed) | np.uint64(1)], dtype=np.uint64)
    for _ in range(16):
        xorshift64star(rng_state)
    spins = init_random_spins(V, rng_state)

    # Compact reusable workspace: ~35 bytes/site (2.35 GB at L=8192, 9.4 GB at L=16384)
    visited = np.empty(V, dtype=np.int8)
    act = np.empty(V, dtype=np.int8)
    fk = np.empty(V, dtype=np.int32)
    bb = np.empty(V, dtype=np.int32)
    dlp = np.empty((V, 3), dtype=np.int32)
    dfs_st = np.empty(V, dtype=np.int32)
    comp_st = np.empty(V, dtype=np.int32)
    bp_vert = np.empty(V, dtype=np.int32)

    r_arr = np.array(r_vals, dtype=np.int32)
    scalars_h = np.zeros((2, 5), dtype=np.float64)
    arrays_h = np.zeros((2, 12, len(r_vals)), dtype=np.float64)

    for _ in range(n_therm):
        one_sweep_pow2(shift, spins, rng_state, visited, act, dfs_st, comp_st)

    half = n_meas // 2
    for m in range(n_meas):
        for _ in range(sweeps_per_meas):
            one_sweep_pow2(shift, spins, rng_state, visited, act, dfs_st, comp_st)
        n_fk, n_bb, n_br = tarjan_and_hld_pow2(
            shift, spins, fk, bb, dlp, visited, dfs_st, comp_st, bp_vert
        )
        h = 0 if m < half else 1
        scalars_h[h, 4] += float(n_br) / float(V)
        # Note: dfs_st and bp_vert are no longer needed by tree_dist_packed (which uses dlp & comp_st)
        measure_full_pow2(
            shift, fk, bb, n_fk, n_bb, dlp, comp_st, r_arr,
            bp_vert, dfs_st, scalars_h[h], arrays_h[h]
        )

    scalars_h[0] /= half
    scalars_h[1] /= (n_meas - half)
    arrays_h[0] /= half
    arrays_h[1] /= (n_meas - half)
    return scalars_h, arrays_h


def run_size(L, n_chains, n_therm, n_meas, spm, workers, outdir, base_seed=BASE_SEED):
    os.makedirs(outdir, exist_ok=True)
    r_vals = default_r_vals(L)
    seeds = [chain_seed(L, c, base_seed) for c in range(n_chains)]
    jobs = [(L, r_vals, n_therm, n_meas, spm, s) for s in seeds]
    n_w = min(workers, n_chains)

    t0 = time.time()
    # Warm up JIT once in parent before forking/spawning so workers inherit compiled kernels quickly
    if n_w > 1:
        with Pool(processes=n_w) as pool:
            results = pool.map(run_single_chain, jobs)
    else:
        results = [run_single_chain(j) for j in jobs]
    dt = time.time() - t0

    sc_all = np.stack([r[0] for r in results], axis=0)  # (n_chains, 2, 5)
    ar_all = np.stack([r[1] for r in results], axis=0)  # (n_chains, 2, 12, nr)

    outpath = os.path.join(outdir, f"L_{L}.npz")
    np.savez_compressed(
        outpath,
        L=np.int32(L),
        meta=np.array([n_chains, n_meas, spm, n_therm], dtype=np.int64),
        base_seed=np.uint64(base_seed),
        seeds=np.array(seeds, dtype=np.uint64),
        r_vals=np.array(r_vals, dtype=np.int32),
        scalars_h=sc_all,
        arrays_h=ar_all,
    )

    # Print quick summary
    sc = sc_all.mean(axis=1)
    diff = sc_all[:, 1, 0] - sc_all[:, 0, 0]
    zd = diff.mean() / (diff.std(ddof=1) / math.sqrt(len(diff))) if len(diff) > 1 else 0.0
    d2 = sc[:, 0].mean() / (L ** 1.75)
    b2d2 = sc[:, 1].mean() / sc[:, 0].mean()
    ar = ar_all.mean(axis=(0, 1))
    i8 = r_vals.index(L // 8)
    p2f, p3f, p2b, p3b = ar[0, i8], ar[1, i8], ar[2, i8], ar[3, i8]
    rfk = p3f / (p2f ** 1.5); rbb = p3b / (p2b ** 1.5)
    p0, p1, p2, p3 = ar[8, i8] / p3f, ar[9, i8] / p3f, ar[10, i8] / p3f, ar[11, i8] / p3f
    print(f"[L={L:5d}] {n_chains}x{n_meas}={n_chains*n_meas:7d} meas (spm={spm}, therm={n_therm}) in {dt:7.1f}s | "
          f"D2/L^7/4={d2:.5f} B2/D2={b2d2:.5f} drift_z={zd:+.2f} | "
          f"r={L//8}: Q_R={rbb/rfk:.5f} S2={p2b/p2f:.5f} p2={p2:.5f} p3={p3:.5f}", flush=True)
    return outpath


def pack_combined(outdir, Ls, out_file):
    payload = {"Ls": np.array(sorted(Ls), dtype=np.int32), "base_seed": np.uint64(BASE_SEED)}
    for L in sorted(Ls):
        d = np.load(os.path.join(outdir, f"L_{L}.npz"))
        payload[f"meta_{L}"] = d["meta"]
        payload[f"seeds_{L}"] = d["seeds"]
        payload[f"rvals_{L}"] = d["r_vals"]
        payload[f"sc_{L}"] = d["scalars_h"]
        payload[f"ar_{L}"] = d["arrays_h"]
    np.savez_compressed(out_file, **payload)
    print(f"Combined dataset written to {out_file} ({os.path.getsize(out_file)/1024:.1f} KB)", flush=True)


def _verify_hld_bfs(L, seed):
    """Independently verify Tarjan bridge-tree + HLD tree_dist_packed against brute-force BFS."""
    from collections import deque
    shift = int(round(math.log2(L)))
    mask = L - 1
    V = L * L
    rng_state = np.array([np.uint64(seed) | np.uint64(1)], dtype=np.uint64)
    for _ in range(16):
        xorshift64star(rng_state)
    spins = init_random_spins(V, rng_state)
    visited = np.empty(V, dtype=np.int8)
    act = np.empty(V, dtype=np.int8)
    fk = np.empty(V, dtype=np.int32)
    bb = np.empty(V, dtype=np.int32)
    dlp = np.empty((V, 3), dtype=np.int32)
    dfs_st = np.empty(V, dtype=np.int32)
    comp_st = np.empty(V, dtype=np.int32)
    bp_vert = np.empty(V, dtype=np.int32)
    for _ in range(25):
        one_sweep_pow2(shift, spins, rng_state, visited, act, dfs_st, comp_st)
    n_fk, n_bb, n_br = tarjan_and_hld_pow2(shift, spins, fk, bb, dlp, visited, dfs_st, comp_st, bp_vert)
    adj = [set() for _ in range(n_bb)]
    n_cross = 0
    for y in range(L):
        yL = y << shift
        ypL = ((y + 1) & mask) << shift
        ymL = ((y - 1) & mask) << shift
        for x in range(L):
            u = yL | x
            su = spins[u]
            xp = (x + 1) & mask
            for v in (yL | xp, ypL | x, ymL | xp):
                if spins[v] == su:
                    assert fk[u] == fk[v]
                    bu, bv = int(bb[u]), int(bb[v])
                    if bu != bv:
                        assert bv not in adj[bu], f"Multi-edge between blobs {bu},{bv} (not a bridge-tree)!"
                        adj[bu].add(bv)
                        adj[bv].add(bu)
                        n_cross += 1
    assert n_cross == n_br, f"Bridge count mismatch at L={L}: {n_cross} vs {n_br}"
    # Check BFS distances from up to 16 bridge-tree nodes against HLD tree_dist_packed
    nodes_with_edges = [c for c in range(n_bb) if adj[c]]
    checked = 0
    for src in nodes_with_edges[:16]:
        dist = {src: 0}
        q = deque([src])
        while q:
            c = q.popleft()
            for nb in adj[c]:
                if nb not in dist:
                    dist[nb] = dist[c] + 1
                    q.append(nb)
        for dst, d_bfs in dist.items():
            d_hld = int(tree_dist_packed(src, dst, dlp, comp_st))
            assert d_hld == d_bfs, f"HLD/BFS distance mismatch at L={L}: {d_hld} vs {d_bfs}"
            checked += 1
    return n_br, checked


def run_selftest():
    print("Running self-test (BFS bridge-tree check on L=8,16,32; determinism; combinatorial invariants; L=32 smoke)...")
    bfs_summary = []
    for L_chk in (8, 16, 32):
        n_br, n_pairs = _verify_hld_bfs(L_chk, chain_seed(L_chk, 0))
        bfs_summary.append(f"L={L_chk}(bridges={n_br}, pairs={n_pairs})")
    print("  Brute-force BFS vs HLD tree_dist: EXACT (" + ", ".join(bfs_summary) + ")")
    r32 = default_r_vals(32)
    s0 = chain_seed(32, 0)
    sc_a, ar_a = run_single_chain((32, r32, 100, 2000, 2, s0))
    sc_b, ar_b = run_single_chain((32, r32, 100, 2000, 2, s0))
    assert np.array_equal(sc_a, sc_b) and np.array_equal(ar_a, ar_b), "Non-deterministic output!"
    ar = ar_a.mean(axis=0)
    # Exact invariants at every r: p0 == p3b, p0+p1+p2+p3 == p3f, p2b3f == p0 + p1/3
    max_p0_err = np.max(np.abs(ar[8] - ar[3]))
    max_sum_err = np.max(np.abs(ar[8] + ar[9] + ar[10] + ar[11] - ar[1]))
    max_s23_err = np.max(np.abs(ar[4] - (ar[8] + ar[9] / 3.0)))
    assert max_p0_err < 1e-14 and max_sum_err < 1e-14 and max_s23_err < 1e-14
    i4 = r32.index(4)
    p2f, p3f, p2b, p3b = ar[0, i4], ar[1, i4], ar[2, i4], ar[3, i4]
    print(f"  Determinism: EXACT | Invariants: p0_err={max_p0_err:.1e}, sum_err={max_sum_err:.1e}, s23_err={max_s23_err:.1e}")
    print(f"  L=32 (2k meas): D2/L^7/4={sc_a[:,0].mean()/32**1.75:.5f}, B2/D2={sc_a[:,1].mean()/sc_a[:,0].mean():.5f}, "
          f"Q_R(4)={(p3b/p2b**1.5)/(p3f/p2f**1.5):.5f}, p2(4)={ar[10,i4]/p3f:.5f}, p3(4)={ar[11,i4]/p3f:.5f}")
    print("SELF-TEST PASSED.")


def main():
    ap = argparse.ArgumentParser(description="Production O(2) hexagonal loop model backbone simulator (PC-5701).")
    ap.add_argument("--selftest", action="store_true", help="Run fast determinism & invariant self-test.")
    ap.add_argument("--all", action="store_true", help="Run full production table (L=32..8192).")
    ap.add_argument("--L", type=int, nargs="+", help="Specific lattice size(s) L to run.")
    ap.add_argument("--workers", type=int, default=10, help="Max parallel worker processes.")
    ap.add_argument("--outdir", type=str, default="prod_data", help="Output directory for per-L and combined .npz files.")
    ap.add_argument("--n-chains", type=int, default=None, help="Override n_chains (single-L runs).")
    ap.add_argument("--n-meas", type=int, default=None, help="Override n_meas_per_chain (single-L runs).")
    ap.add_argument("--n-therm", type=int, default=None, help="Override n_therm (single-L runs).")
    ap.add_argument("--spm", type=int, default=None, help="Override sweeps_per_meas (single-L runs).")
    args = ap.parse_args()

    if args.selftest:
        run_selftest()
        return

    Ls = sorted(PRODUCTION_CONFIG.keys()) if args.all else (args.L or [])
    if not Ls:
        ap.print_help()
        return

    # Warm up Numba compilation once on L=32 before spawning pools
    run_single_chain((32, [4], 1, 2, 1, chain_seed(32, 0)))

    for L in Ls:
        nc, nt, nm, spm, maxw = PRODUCTION_CONFIG[L]
        if args.n_chains is not None: nc = args.n_chains
        if args.n_therm is not None: nt = args.n_therm
        if args.n_meas is not None: nm = args.n_meas
        if args.spm is not None: spm = args.spm
        w = min(args.workers, maxw)
        run_size(L, nc, nt, nm, spm, w, args.outdir)

    if len(Ls) > 1:
        pack_combined(args.outdir, Ls, os.path.join(args.outdir, "dataset_prod.npz"))


if __name__ == "__main__":
    main()
