#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-003589 (PC-3589, revised):
"Does the kagome ground state change character at weak ferromagnetic second-neighbour exchange?"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no numba, no external packages, no network).
Single-threaded BLAS/OpenMP enforced so wall time == CPU time (< 5 minutes).
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import gc
import sys
import time
from itertools import combinations
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh

T_START = time.perf_counter()
C_START = time.process_time()

# Kagome lattice geometry: Bravais vectors a1=(1,0), a2=(1/2, sqrt(3)/2), NN distance = 1/2
A1 = np.array([1.0, 0.0])
A2 = np.array([0.5, np.sqrt(3.0) / 2.0])
D_SUB = [np.array([0.0, 0.0]), 0.5 * A1, 0.5 * A2]


# =============================================================================
# 1. Exact Kagome Torus Geometry, Symmetries, Enumeration & J1-Automorphisms
# =============================================================================

def _bond_templates():
    """Generate canonical bond templates per unit cell: 6 J1, 6 J2, 6 J3c (chain), 3 J3d (across hexagon)."""
    j1_tpl, j2_tpl, j3c_tpl, j3d_tpl = [], [], [], []
    for s1 in range(3):
        for s2 in range(3):
            for dn1 in range(-2, 3):
                for dn2 in range(-2, 3):
                    if s1 > s2:
                        continue
                    if s1 == s2 and not (dn1 > 0 or (dn1 == 0 and dn2 > 0)):
                        continue
                    r = dn1 * A1 + dn2 * A2 + D_SUB[s2] - D_SUB[s1]
                    d = float(np.linalg.norm(r))
                    if abs(d - 0.5) < 1e-6:
                        j1_tpl.append((dn1, dn2, s1, s2))
                    elif abs(d - np.sqrt(3.0) / 2.0) < 1e-6:
                        j2_tpl.append((dn1, dn2, s1, s2))
                    elif abs(d - 1.0) < 1e-6:
                        mid = 0.5 * (D_SUB[s1] + dn1 * A1 + dn2 * A2 + D_SUB[s2])
                        is_site = False
                        for mn1 in range(-2, 3):
                            for mn2 in range(-2, 3):
                                for ms in range(3):
                                    if np.linalg.norm(mid - (mn1 * A1 + mn2 * A2 + D_SUB[ms])) < 1e-6:
                                        is_site = True
                        if is_site:
                            j3c_tpl.append((dn1, dn2, s1, s2))
                        else:
                            j3d_tpl.append((dn1, dn2, s1, s2))
    assert (len(j1_tpl), len(j2_tpl), len(j3c_tpl), len(j3d_tpl)) == (6, 6, 6, 3)
    return j1_tpl, j2_tpl, j3c_tpl, j3d_tpl

J1_TPL, J2_TPL, J3C_TPL, J3D_TPL = _bond_templates()


def build_kagome_torus(T1, T2):
    """Construct kagome torus spanned by superlattice vectors T1, T2 in (a1, a2) basis."""
    M = np.array([[T1[0], T2[0]], [T1[1], T2[1]]], dtype=int)
    sdet = int(M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0])
    adj = np.array([[M[1, 1], -M[0, 1]], [-M[1, 0], M[0, 0]]], dtype=int)
    if sdet < 0:
        adj = -adj
        sdet = -sdet
    Ncell = sdet
    N = 3 * Ncell

    def canon_cell(n1, n2):
        v0 = (adj[0, 0] * n1 + adj[0, 1] * n2) % sdet
        v1 = (adj[1, 0] * n1 + adj[1, 1] * n2) % sdet
        return (int(v0), int(v1))

    xs = [0, T1[0], T2[0], T1[0] + T2[0]]
    ys = [0, T1[1], T2[1], T1[1] + T2[1]]
    seen = {}
    for n1 in range(min(xs) - 2, max(xs) + 3):
        for n2 in range(min(ys) - 2, max(ys) + 3):
            key = canon_cell(n1, n2)
            if key not in seen:
                seen[key] = (n1, n2)
    keys = sorted(seen.keys())
    assert len(keys) == Ncell
    key_to_idx = {k: idx for idx, k in enumerate(keys)}
    cells = [seen[k] for k in keys]

    def site_idx(n1, n2, s):
        return 3 * key_to_idx[canon_cell(n1, n2)] + s

    coords = np.zeros((N, 2), dtype=np.float64)
    for idx, (n1, n2) in enumerate(cells):
        base = n1 * A1 + n2 * A2
        for s in range(3):
            coords[3 * idx + s] = base + D_SUB[s]

    def instantiate(tpl):
        bonds = []
        for n1, n2 in cells:
            for dn1, dn2, s1, s2 in tpl:
                u = site_idx(n1, n2, s1)
                v = site_idx(n1 + dn1, n2 + dn2, s2)
                bonds.append((min(u, v), max(u, v)))
        return bonds

    j1 = instantiate(J1_TPL)
    j2 = instantiate(J2_TPL)
    j3c = instantiate(J3C_TPL)
    j3d = instantiate(J3D_TPL)

    has_K = ((T1[0] - T1[1]) % 3 == 0) and ((T2[0] - T2[1]) % 3 == 0)
    M_count = sum(
        1 for (m1, m2) in [(1, 0), (0, 1), (1, 1)]
        if (m1 * T1[0] + m2 * T1[1]) % 2 == 0 and (m1 * T2[0] + m2 * T2[1]) % 2 == 0
    )
    R6 = np.array([[0, -1], [1, 1]], dtype=int)
    def in_sl(v):
        w = adj @ v
        return (w[0] % sdet == 0) and (w[1] % sdet == 0)
    has_C6 = bool(in_sl(R6 @ np.array(T1)) and in_sl(R6 @ np.array(T2)))

    L1 = T1[0] * A1 + T1[1] * A2
    L2 = T2[0] * A1 + T2[1] * A2
    min_L = min(
        float(np.linalg.norm(m1 * L1 + m2 * L2))
        for m1 in range(-5, 6) for m2 in range(-5, 6) if (m1 != 0 or m2 != 0)
    )
    meta = {
        "N": N, "Ncell": Ncell, "T1": T1, "T2": T2, "min_L": min_L,
        "has_C6": has_C6, "has_K": has_K, "M_count": M_count,
        "j1_dup": len(j1) - len(set(j1)), "j2_dup": len(j2) - len(set(j2)),
    }
    return N, cells, coords, j1, j2, j3c, j3d, meta


def enumerate_unique_tori(Ncell_list):
    """Enumerate all D6-inequivalent kagome tori with no duplicate J1/J2 bonds."""
    R6 = np.array([[0, -1], [1, 1]], dtype=int)
    Ref = np.array([[1, 1], [0, -1]], dtype=int)
    D6 = []
    cur = np.eye(2, dtype=int)
    for _ in range(6):
        D6.append(cur.copy())
        D6.append((cur @ Ref).copy())
        cur = cur @ R6

    def hnf(T1, T2):
        c0 = np.array(T1, dtype=int)
        c1 = np.array(T2, dtype=int)
        r0, r1 = int(c0[1]), int(c1[1])
        while r1 != 0:
            q = r0 // r1
            r0, r1 = r1, r0 - q * r1
            c0, c1 = c1, c0 - q * c1
        col_a, col_d = c1, c0
        if col_a[0] < 0:
            col_a = -col_a
        if col_d[1] < 0:
            col_d = -col_d
        a, d = int(col_a[0]), int(col_d[1])
        b = int(col_d[0] % a)
        return (a, b, d)

    def canon_lat(T1, T2):
        return min(hnf(G @ np.array(T1), G @ np.array(T2)) for G in D6)

    out = []
    for Ncell in Ncell_list:
        seen = {}
        for a in range(1, Ncell + 1):
            if Ncell % a != 0:
                continue
            d = Ncell // a
            for b in range(a):
                T1, T2 = (a, 0), (b, d)
                key = canon_lat(T1, T2)
                if key not in seen:
                    _, _, _, _, _, _, _, meta = build_kagome_torus(T1, T2)
                    if meta["j1_dup"] == 0 and meta["j2_dup"] == 0:
                        seen[key] = (T1, T2, meta)
        for key in sorted(seen.keys()):
            out.append(seen[key])
    return out


def get_cluster_symmetries(T1, T2):
    """Return cluster geometry and strictly validated bond-preserving site permutations."""
    N, cells, coords, j1, j2, j3c, j3d, meta = build_kagome_torus(T1, T2)
    L1 = T1[0] * A1 + T1[1] * A2
    L2 = T2[0] * A1 + T2[1] * A2
    Linv = np.linalg.inv(np.column_stack([L1, L2]))

    def find_site(r):
        dr = coords - r[None, :]
        f = (Linv @ dr.T).T
        matches = np.where(np.all(np.abs(f - np.round(f)) < 1e-6, axis=1))[0]
        return int(matches[0]) if len(matches) == 1 else -1

    j1_sorted = sorted(j1)
    j2_sorted = sorted(j2)

    def is_valid_sym(p):
        if len(set(p)) != N or min(p) < 0:
            return False
        if sorted((min(p[u], p[v]), max(p[u], p[v])) for u, v in j1) != j1_sorted:
            return False
        if sorted((min(p[u], p[v]), max(p[u], p[v])) for u, v in j2) != j2_sorted:
            return False
        return True

    trans_perms = []
    for (n1, n2) in cells:
        shift = n1 * A1 + n2 * A2
        p = [find_site(coords[i] + shift) for i in range(N)]
        assert is_valid_sym(p)
        trans_perms.append(np.array(p, dtype=np.int32))

    Hc = 0.5 * (A1 + A2)
    p_rpi = [find_site(Hc - (coords[i] - Hc)) for i in range(N)]
    perm_rpi = np.array(p_rpi, dtype=np.int32) if is_valid_sym(p_rpi) else None

    c6_mat = np.array([[0.5, -np.sqrt(3.0) / 2.0], [np.sqrt(3.0) / 2.0, 0.5]])
    p_c6 = [find_site(Hc + c6_mat @ (coords[i] - Hc)) for i in range(N)]
    perm_c6 = np.array(p_c6, dtype=np.int32) if is_valid_sym(p_c6) else None

    refl_perms = []
    for k in range(6):
        th = k * np.pi / 6.0
        rmat = np.array([[np.cos(2 * th), np.sin(2 * th)], [np.sin(2 * th), -np.cos(2 * th)]])
        p_ref = [find_site(Hc + rmat @ (coords[i] - Hc)) for i in range(N)]
        if is_valid_sym(p_ref):
            refl_perms.append((k, np.array(p_ref, dtype=np.int32)))

    meta["has_rpi"] = perm_rpi is not None
    meta["num_refl"] = len(refl_perms)
    return N, cells, coords, j1, j2, j3c, j3d, meta, trans_perms, perm_rpi, perm_c6, refl_perms


def build_group_with_mom(trans_perms, trans_chars, extra_gens, is_complex=False):
    """Generate symmetry group and 1D character table (real +/-1 or complex phases)."""
    N = len(trans_perms[0])
    ident = tuple(range(N))
    group = {ident: (1.0 + 0.0j if is_complex else 1)}
    gens = [(tuple(p.tolist()), (complex(c) if is_complex else int(c))) for p, c in zip(trans_perms, trans_chars)] + [
        (tuple(p.tolist()), (complex(c) if is_complex else int(c))) for (p, c) in extra_gens
    ]
    queue = [ident]
    while queue:
        cur = queue.pop()
        cur_c = group[cur]
        for gp, gc in gens:
            nxt = tuple(gp[cur[i]] for i in range(N))
            nxt_c = cur_c * gc
            if nxt not in group:
                group[nxt] = nxt_c
                queue.append(nxt)
            elif (abs(group[nxt] - nxt_c) > 1e-8 if is_complex else group[nxt] != nxt_c):
                return None, None
    perms = np.array(list(group.keys()), dtype=np.int32)
    chars = np.array(list(group.values()), dtype=(np.complex128 if is_complex else np.int32))
    return perms, chars


def analyze_j1_automorphisms(T1, T2):
    """Compute exact |Aut(G_J1)| vs crystallographic |Cryst|, and detect J2<->J3c swap involutions."""
    N, cells, coords, j1, j2, j3c, _, meta, tp, rpi, c6, refls = get_cluster_symmetries(T1, T2)
    Ncell = len(cells)
    extra = []
    if c6 is not None:
        extra.append((c6, 1))
    elif rpi is not None:
        extra.append((rpi, 1))
    if refls:
        extra.append((refls[0][1], 1))
    cryst_p, _ = build_group_with_mom(tp, [1] * Ncell, extra)
    cryst_sz = len(cryst_p)

    # Triangle-bipartite (honeycomb dual) graph: Ncell up-tris U, Ncell down-tris D, edges = N sites
    adj1 = [set() for _ in range(N)]
    for u, v in j1:
        adj1[u].add(v); adj1[v].add(u)
    tris = sorted({(u, v, w) for u in range(N) for v in adj1[u] if v > u for w in adj1[u] & adj1[v] if w > v})
    assert len(tris) == 2 * Ncell
    site_to_tris = [[] for _ in range(N)]
    for ti, tr in enumerate(tris):
        for s in tr:
            site_to_tris[s].append(ti)
    color = [-1] * len(tris)
    color[0] = 0
    q = [0]
    while q:
        t = q.pop()
        for s in tris[t]:
            for t2 in site_to_tris[s]:
                if t2 != t and color[t2] == -1:
                    color[t2] = 1 - color[t]
                    q.append(t2)
    Us = [i for i, c in enumerate(color) if c == 0]
    Ds = [i for i, c in enumerate(color) if c == 1]
    u_id = {t: i for i, t in enumerate(Us)}
    d_id = {t: i for i, t in enumerate(Ds)}
    U_adj = [[] for _ in range(Ncell)]
    D_adj = [[] for _ in range(Ncell)]
    edge_to_site = {}
    for s in range(N):
        t0, t1 = site_to_tris[s]
        if color[t0] == 1:
            t0, t1 = t1, t0
        U_adj[u_id[t0]].append(d_id[t1])
        D_adj[d_id[t1]].append(u_id[t0])
        edge_to_site[(u_id[t0], d_id[t1])] = s

    pU, pD = [-1] * Ncell, [-1] * Ncell
    u_used, d_used = [False] * Ncell, [False] * Ncell
    pU[0] = 0
    u_used[0] = True
    j2_set, j3c_set = set(j2), set(j3c)
    n_stab, n_swap = 0, 0
    swap_perm = None

    def bt():
        nonlocal n_stab, n_swap, swap_perm
        best_type, best_v, best_cands = None, -1, None
        for u in range(Ncell):
            if pU[u] != -1:
                continue
            md = [pD[d] for d in U_adj[u] if pD[d] != -1]
            if not md:
                continue
            cands = [cu for cu in range(Ncell) if not u_used[cu] and all(x in U_adj[cu] for x in md)]
            if best_cands is None or len(cands) < len(best_cands):
                best_type, best_v, best_cands = "U", u, cands
        for d in range(Ncell):
            if pD[d] != -1:
                continue
            mu = [pU[u] for u in D_adj[d] if pU[u] != -1]
            if not mu:
                continue
            cands = [cd for cd in range(Ncell) if not d_used[cd] and all(x in D_adj[cd] for x in mu)]
            if best_cands is None or len(cands) < len(best_cands):
                best_type, best_v, best_cands = "D", d, cands
        if best_v == -1:
            n_stab += 1
            perm = [-1] * N
            for u in range(Ncell):
                for d in U_adj[u]:
                    perm[edge_to_site[(u, d)]] = edge_to_site[(pU[u], pD[d])]
            m2 = set((min(perm[u], perm[v]), max(perm[u], perm[v])) for u, v in j2)
            m3c = set((min(perm[u], perm[v]), max(perm[u], perm[v])) for u, v in j3c)
            if m2 == j3c_set and m3c == j2_set:
                n_swap += 1
                if swap_perm is None:
                    swap_perm = tuple(perm)
            return
        for c in best_cands:
            if best_type == "U":
                pU[best_v] = c; u_used[c] = True; bt(); pU[best_v] = -1; u_used[c] = False
            else:
                pD[best_v] = c; d_used[c] = True; bt(); pD[best_v] = -1; d_used[c] = False

    bt()
    aut_sz = Ncell * 2 * n_stab  # R_pi swaps U <-> D on every torus
    return cryst_sz, aut_sz, n_swap, swap_perm


# =============================================================================
# 2. Fast Pure-NumPy / SciPy Symmetry-Reduced ED Engine (int32 + 2x14-bit LUTs)
# =============================================================================

def gen_combinations_int32(N, n_up):
    lo_bits = N // 2
    hi_bits = N - lo_bits
    lo_all = np.arange(1 << lo_bits, dtype=np.int32)
    hi_all = np.arange(1 << hi_bits, dtype=np.int32)

    def pc(x, nb):
        cnt = np.zeros_like(x)
        for b in range(nb):
            cnt += (x >> b) & 1
        return cnt

    lo_pc, hi_pc = pc(lo_all, lo_bits), pc(hi_all, hi_bits)
    parts = []
    for k_hi in range(max(0, n_up - lo_bits), min(hi_bits, n_up) + 1):
        k_lo = n_up - k_hi
        hi_sub = hi_all[hi_pc == k_hi] << lo_bits
        lo_sub = lo_all[lo_pc == k_lo]
        parts.append((hi_sub[:, None] | lo_sub[None, :]).ravel())
    return np.concatenate(parts)


def make_perm_luts_2x14(perms, N):
    """Build 2-chunk int32 lookup tables (lo: bits 0..split-1, hi: bits split..N-1)."""
    M = len(perms)
    split = min(14, N)
    n_lo = 1 << split
    n_hi = 1 << (N - split)
    mask_lo = np.int32(n_lo - 1)
    lut_lo = np.zeros((M, n_lo), dtype=np.int32)
    lut_hi = np.zeros((M, n_hi), dtype=np.int32)
    v_lo = np.arange(n_lo, dtype=np.int32)
    v_hi = np.arange(n_hi, dtype=np.int32)
    for g in range(M):
        p = perms[g]
        out_lo = np.zeros(n_lo, dtype=np.int32)
        for bit in range(split):
            out_lo |= ((v_lo >> bit) & 1) << int(p[bit])
        lut_lo[g] = out_lo
        out_hi = np.zeros(n_hi, dtype=np.int32)
        for bit in range(N - split):
            out_hi |= ((v_hi >> bit) & 1) << int(p[split + bit])
        lut_hi[g] = out_hi
    ident = np.arange(N, dtype=np.int32)
    id_idx = next((g for g in range(M) if np.array_equal(perms[g], ident)), -1)
    return lut_lo, lut_hi, split, mask_lo, id_idx


def build_basis_real(N, n_up, perms, chars, use_sf, sf_sign, chunk_size=1000000):
    states = gen_combinations_int32(N, n_up)
    lut_pack = make_perm_luts_2x14(perms, N)
    lut_lo, lut_hi, split, mask_lo, id_idx = lut_pack
    M = len(perms)
    mask = np.int32((1 << N) - 1)
    G_size = M * (2 if use_sf else 1)

    reps_list, orbs_list = [], []
    for start in range(0, len(states), chunk_size):
        s = states[start:start + chunk_size]
        keep = np.ones(len(s), dtype=bool)
        stab = np.zeros(len(s), dtype=np.int32)
        if id_idx >= 0:
            stab += 1
            if use_sf:
                ts = s ^ mask
                bad = ts < s
                eqs = (ts == s)
                if chars[id_idx] * sf_sign < 0:
                    bad |= eqs
                else:
                    stab[eqs] += 1
                keep[bad] = False
        for g in range(M):
            if g == id_idx:
                continue
            if not np.any(keep):
                break
            idx = np.nonzero(keep)[0]
            sc = s[idx]
            t = lut_lo[g][sc & mask_lo] | lut_hi[g][sc >> split]
            bad = t < sc
            eq = (t == sc)
            if chars[g] < 0:
                bad |= eq
            else:
                stab[idx[eq]] += 1
            if use_sf:
                ts = t ^ mask
                bad |= (ts < sc)
                eqs = (ts == sc)
                if chars[g] * sf_sign < 0:
                    bad |= eqs
                else:
                    stab[idx[eqs]] += 1
            keep[idx[bad]] = False
        idx = np.nonzero(keep)[0]
        if len(idx) > 0:
            reps_list.append(s[idx])
            orbs_list.append((G_size // stab[idx]).astype(np.int32))
    reps = np.concatenate(reps_list)
    orbs = np.concatenate(orbs_list)
    order = np.argsort(reps)
    return reps[order], orbs[order], lut_pack


def canonicalize_real(s, lut_pack, chars, use_sf, sf_sign, N):
    lut_lo, lut_hi, split, mask_lo, id_idx = lut_pack
    M = len(chars)
    mask = np.int32((1 << N) - 1)
    lo = s & mask_lo
    hi = s >> split
    best = s.copy()
    best_sign = np.ones(len(s), dtype=np.int8)
    if use_sf and id_idx >= 0:
        ts = s ^ mask
        better = ts < best
        if np.any(better):
            best[better] = ts[better]
            best_sign[better] = chars[id_idx] * sf_sign
    for g in range(M):
        if g == id_idx:
            continue
        t = lut_lo[g][lo] | lut_hi[g][hi]
        better = t < best
        if np.any(better):
            best[better] = t[better]
            best_sign[better] = chars[g]
        if use_sf:
            ts = t ^ mask
            better = ts < best
            if np.any(better):
                best[better] = ts[better]
                best_sign[better] = chars[g] * sf_sign
    return best, best_sign


def make_csr_real(N, reps, orbs, lut_pack, chars, use_sf, sf_sign, bonds):
    dim = len(reps)
    bw = {}
    for u, v in bonds:
        key = (min(u, v), max(u, v))
        bw[key] = bw.get(key, 0.0) + 1.0
    diag = np.zeros(dim, dtype=np.float64)
    rows_l = [np.arange(dim, dtype=np.int32)]
    cols_l = [np.arange(dim, dtype=np.int32)]
    vals_l = [diag]
    sqrt_orbs = np.sqrt(orbs.astype(np.float64))
    inv_sqrt_orbs = 1.0 / sqrt_orbs

    for (u, v), w in bw.items():
        bu = (reps >> u) & 1
        bv = (reps >> v) & 1
        same = (bu == bv)
        diag += np.where(same, 0.25 * w, -0.25 * w)
        diff_idx = np.nonzero(~same)[0]
        if len(diff_idx) == 0:
            continue
        t = reps[diff_idx] ^ np.int32((1 << u) | (1 << v))
        rep_t, sgn = canonicalize_real(t, lut_pack, chars, use_sf, sf_sign, N)
        j = np.searchsorted(reps, rep_t)
        valid = (j < dim) & (reps[np.minimum(j, dim - 1)] == rep_t)
        if np.any(valid):
            jv, iv, sv = j[valid], diff_idx[valid], sgn[valid]
            rows_l.append(jv.astype(np.int32))
            cols_l.append(iv.astype(np.int32))
            vals_l.append(0.5 * w * sv * sqrt_orbs[iv] * inv_sqrt_orbs[jv])
    return csr_matrix((np.concatenate(vals_l), (np.concatenate(rows_l), np.concatenate(cols_l))), shape=(dim, dim))


def build_basis_complex(N, n_up, perms, chars, chunk_size=1000000):
    states = gen_combinations_int32(N, n_up)
    lut_pack = make_perm_luts_2x14(perms, N)
    lut_lo, lut_hi, split, mask_lo, id_idx = lut_pack
    M = len(perms)
    reps_list, orbs_list = [], []
    for start in range(0, len(states), chunk_size):
        s = states[start:start + chunk_size]
        keep = np.ones(len(s), dtype=bool)
        stab_sum = np.ones(len(s), dtype=np.complex128) if id_idx >= 0 else np.zeros(len(s), dtype=np.complex128)
        for g in range(M):
            if g == id_idx:
                continue
            if not np.any(keep):
                break
            idx = np.nonzero(keep)[0]
            sc = s[idx]
            t = lut_lo[g][sc & mask_lo] | lut_hi[g][sc >> split]
            bad = t < sc
            eq = (t == sc)
            if np.any(eq):
                stab_sum[idx[eq]] += np.conj(chars[g])
            keep[idx[bad]] = False
        idx = np.nonzero(keep)[0]
        if len(idx) > 0:
            nsq = np.real(stab_sum[idx])
            good = nsq > 1e-7
            if np.any(good):
                reps_list.append(s[idx[good]])
                orbs_list.append((M / nsq[good]).astype(np.float64))
    reps = np.concatenate(reps_list)
    orbs = np.concatenate(orbs_list)
    order = np.argsort(reps)
    return reps[order], orbs[order], lut_pack


def make_csr_complex(N, reps, orbs, lut_pack, chars, bonds):
    lut_lo, lut_hi, split, mask_lo, id_idx = lut_pack
    dim = len(reps)
    M = len(chars)
    diag = np.zeros(dim, dtype=np.complex128)
    rows_l = [np.arange(dim, dtype=np.int32)]
    cols_l = [np.arange(dim, dtype=np.int32)]
    vals_l = [diag]
    sqrt_orbs = np.sqrt(orbs)
    inv_sqrt_orbs = 1.0 / sqrt_orbs
    for u, v in bonds:
        bu = (reps >> u) & 1
        bv = (reps >> v) & 1
        same = (bu == bv)
        diag += np.where(same, 0.25, -0.25)
        diff_idx = np.nonzero(~same)[0]
        if len(diff_idx) == 0:
            continue
        t = reps[diff_idx] ^ np.int32((1 << u) | (1 << v))
        lo = t & mask_lo
        hi = t >> split
        best = t.copy()
        best_g = np.full(len(t), id_idx, dtype=np.int32)
        for g in range(M):
            if g == id_idx:
                continue
            tg = lut_lo[g][lo] | lut_hi[g][hi]
            better = tg < best
            if np.any(better):
                best[better] = tg[better]
                best_g[better] = g
        j = np.searchsorted(reps, best)
        valid = (j < dim) & (reps[np.minimum(j, dim - 1)] == best)
        if np.any(valid):
            jv, iv, cv = j[valid], diff_idx[valid], chars[best_g[valid]]
            rows_l.append(jv.astype(np.int32))
            cols_l.append(iv.astype(np.int32))
            vals_l.append(0.5 * cv * sqrt_orbs[iv] * inv_sqrt_orbs[jv])
    return csr_matrix((np.concatenate(vals_l), (np.concatenate(rows_l), np.concatenate(cols_l))), shape=(dim, dim))


def precompute_diag_zz(reps, j1):
    diag_zz = np.zeros(len(reps), dtype=np.float64)
    for u, v in j1:
        same = (((reps >> u) & 1) == ((reps >> v) & 1))
        diag_zz += np.where(same, 0.25, -0.25)
    return diag_zz


def isotropy_defect(psi, H1, diag_zz):
    """By Wigner-Eckart theorem, |<H1> - 3<H1^zz>| == 0 identically for S=0 and S=1/2 eigenstates."""
    e1 = float(np.real(np.vdot(psi, H1 @ psi)))
    e1_zz = float(np.dot(np.abs(psi) ** 2, diag_zz))
    return abs(e1 - 3.0 * e1_zz)


# =============================================================================
# 3. Exact Full-SU(2) Connected Dimer-Dimer Correlations & Diamond VBS Model
# =============================================================================

def compute_full_su2_dimer_corrs(N, reps, orbs, lut_pack, perms, chars, use_sf, sf_sign, psi, j1):
    """
    Exact SU(2)-invariant connected dimer-dimer correlation matrix
        D[a, b] = <(S_{u_a}.S_{v_a})(S_{u_b}.S_{v_b})> - <S_{u_a}.S_{v_a}><S_{u_b}.S_{v_b}>
    and diagonal D^z[a, b] for any S=0 (SU(2)-singlet) eigenstate in a real 1D symmetry sector.
    Uses exact SU(2) singlet identity <(S_a.S_{a'})(S_b.S_{b'})> = 3 <(S_a^z S_{a'}^z)(S_b.S_{b'})>.
    """
    dim = len(reps)
    nb = len(j1)
    bit_pos = np.arange(N, dtype=np.int32)
    sz = np.where(((reps[:, None] >> bit_pos[None, :]) & 1) == 1, 0.5, -0.5)
    j1_u = np.array([b[0] for b in j1], dtype=np.int32)
    j1_v = np.array([b[1] for b in j1], dtype=np.int32)
    bz = sz[:, j1_u] * sz[:, j1_v]  # (dim, nb)

    w = psi * psi
    bmean_z_raw = w @ bz
    C_zz_raw = (bz.T * w[None, :]) @ bz

    sqrt_orbs = np.sqrt(orbs.astype(np.float64))
    inv_sqrt_orbs = 1.0 / sqrt_orbs
    M_xy_raw = np.zeros((nb, nb), dtype=np.float64)
    for b_idx, (u, v) in enumerate(j1):
        same = (((reps >> u) & 1) == ((reps >> v) & 1))
        diff_idx = np.nonzero(~same)[0]
        if len(diff_idx) == 0:
            continue
        t = reps[diff_idx] ^ np.int32((1 << u) | (1 << v))
        rep_t, sgn = canonicalize_real(t, lut_pack, chars, use_sf, sf_sign, N)
        j = np.searchsorted(reps, rep_t)
        valid = (j < dim) & (reps[np.minimum(j, dim - 1)] == rep_t)
        if np.any(valid):
            iv, jv, sv = diff_idx[valid], j[valid], sgn[valid]
            wt = 0.5 * psi[iv] * psi[jv] * sv * sqrt_orbs[iv] * inv_sqrt_orbs[jv]
            M_xy_raw[:, b_idx] = wt @ bz[iv]

    bond_to_idx = {b: idx for idx, b in enumerate(j1)}
    C_zz = np.zeros((nb, nb), dtype=np.float64)
    M_xy = np.zeros((nb, nb), dtype=np.float64)
    bmean_z = np.zeros(nb, dtype=np.float64)
    for p in perms:
        bp = np.array([bond_to_idx[(min(int(p[u]), int(p[v])), max(int(p[u]), int(p[v])))] for u, v in j1], dtype=np.int32)
        C_zz += C_zz_raw[np.ix_(bp, bp)]
        M_xy += M_xy_raw[np.ix_(bp, bp)]
        bmean_z += bmean_z_raw[bp]
    C_zz /= len(perms)
    M_xy /= len(perms)
    bmean_z /= len(perms)

    bmean_full = 3.0 * bmean_z
    C_full = 3.0 * (C_zz + M_xy)
    assert float(np.max(np.abs(C_full - C_full.T))) < 1e-10
    D_full = C_full - np.outer(bmean_full, bmean_full)
    D_z = C_zz - np.outer(bmean_z, bmean_z)
    return D_full, D_z


def build_diamond_vbs_model():
    """Enumerate all 12 diamond-VBS model states on the 2x2 cell, prove exact 2Z^2 translation invariance,
    and return the exact 12-state symmetric periodic correlation template C_sym and orientation templates."""
    N, cells, coords, j1, _, _, _, _ = build_kagome_torus((2, 0), (0, 2))
    adj = {i: [] for i in range(N)}
    for u, v in j1:
        adj[u].append(v); adj[v].append(u)
    matchings = []
    def fm(used, cur):
        u = next((i for i in range(N) if not (used & (1 << i))), -1)
        if u == -1:
            matchings.append(frozenset(cur)); return
        for v in adj[u]:
            if not (used & (1 << v)):
                fm(used | (1 << u) | (1 << v), cur + [(min(u, v), max(u, v))])
    fm(0, [])

    bond_ori, bond_r = {}, {}
    for u, v in j1:
        best_r = min(
            (coords[v] - coords[u] + m1 * 2 * A1 + m2 * 2 * A2 for m1 in (-1, 0, 1) for m2 in (-1, 0, 1)),
            key=lambda r: np.linalg.norm(r),
        )
        ang = np.degrees(np.arctan2(best_r[1], best_r[0])) % 180.0
        ori = 0 if (abs(ang) < 5 or abs(ang - 180) < 5) else (1 if abs(ang - 60) < 5 else 2)
        bond_ori[(u, v)] = ori
        bond_r[(u, v)] = best_r

    def bkey(cl, u, v):
        cu, su = divmod(u, 3); cv, sv = divmod(v, 3)
        return frozenset([(cl[cu][0] % 2, cl[cu][1] % 2, su), (cl[cv][0] % 2, cl[cv][1] % 2, sv)])

    diamond_states = []
    for i in range(len(matchings)):
        for j in range(i + 1, len(matchings)):
            sd = matchings[i] ^ matchings[j]
            cm = matchings[i] & matchings[j]
            if len(sd) == 8 and len(cm) == 2:
                c_oris = [bond_ori[e] for e in cm]
                d_oris = set(bond_ori[e] for e in sd)
                if c_oris[0] == c_oris[1] and len(d_oris) == 2 and c_oris[0] not in d_oris:
                    verts = {}
                    for u, v in sd:
                        verts[u] = verts.get(u, 0) + 1; verts[v] = verts.get(v, 0) + 1
                    if len(verts) == 8 and all(d == 2 for d in verts.values()):
                        start = next(iter(verts))
                        order = [start]
                        pv, cv = -1, start
                        for _ in range(8):
                            for u, v in sd:
                                nxt = v if u == cv else (u if v == cv else -1)
                                if nxt != -1 and nxt != pv:
                                    pv, cv = cv, nxt; order.append(cv); break
                        if len(order) == 9 and order[-1] == start:
                            disp = sum(
                                (bond_r[(min(order[k], order[k + 1]), max(order[k], order[k + 1]))]
                                 if order[k] < order[k + 1]
                                 else -bond_r[(min(order[k], order[k + 1]), max(order[k], order[k + 1]))])
                                for k in range(8)
                            )
                            if np.linalg.norm(disp) < 1e-6:
                                diamond_states.append((c_oris[0], cm, matchings[i] - cm, matchings[j] - cm))
    assert len(diamond_states) == 12

    # Prove every single diamond state has exact translation group 2Z^2 (no (1,0), (0,1), or (1,1) invariance)
    for ori, cm, _, _ in diamond_states:
        cm_keys = set(bkey(cells, *e) for e in cm)
        for s1, s2 in [(1, 0), (0, 1), (1, 1)]:
            shifted = set(frozenset([((a[0] + s1) % 2, (a[1] + s2) % 2, a[2]) for a in k]) for k in cm_keys)
            assert shifted != cm_keys

    key_list = sorted([bkey(cells, u, v) for u, v in j1], key=lambda fs: sorted(fs))
    key_to_i = {k: idx for idx, k in enumerate(key_list)}
    p_table = []
    for ori, cm, c1, c2 in diamond_states:
        p = np.zeros(24)
        for e in cm:
            p[key_to_i[bkey(cells, *e)]] = 1.0
        for e in c1 | c2:
            p[key_to_i[bkey(cells, *e)]] = 0.5
        p_table.append(p)
    p_table = np.array(p_table)
    C_sym = (p_table.T @ p_table) / 12.0 - 0.25 * 0.25
    C_by_ori = {}
    for ori in (0, 1, 2):
        po = p_table[[idx for idx, st in enumerate(diamond_states) if st[0] == ori]]
        C_by_ori[ori] = (po.T @ po) / 4.0 - np.outer(po.mean(axis=0), po.mean(axis=0))
    return bkey, key_to_i, C_sym, C_by_ori


def dimer_sf_at_M(cells, j1, D_full):
    """Largest eigenvalue of the 6x6 bond-type dimer structure factor matrix at Gamma, M1, M2, M3."""
    Ncell = len(cells)
    D_rs = D_full.reshape(Ncell, 6, Ncell, 6)
    res = {}
    for m_name, (q1, q2) in [("G", (0, 0)), ("M1", (0.5, 0)), ("M2", (0, 0.5)), ("M3", (0.5, 0.5))]:
        M6 = np.zeros((6, 6), dtype=np.float64)
        for c0, (n1_0, n2_0) in enumerate(cells):
            for c1, (n1_1, n2_1) in enumerate(cells):
                ph = np.cos(2.0 * np.pi * (q1 * (n1_1 - n1_0) + q2 * (n2_1 - n2_0)))
                M6 += ph * D_rs[c0, :, c1, :]
        M6 /= Ncell
        res[m_name] = float(np.linalg.eigvalsh(M6)[-1])
    return res


# =============================================================================
# 4. Exact GF(2) Flux Solver & Gauge-Covariant Gutzwiller U(1) Dirac Projector
# =============================================================================

def find_dirac_4_holonomies(T1, T2):
    """Solve over GF(2) for the 4 torus holonomy sectors of the [0, pi] U(1) Dirac ansatz."""
    N, cells, coords, j1, _, _, _, _, _, _, _, _ = get_cluster_symmetries(T1, T2)
    L1 = T1[0] * A1 + T1[1] * A2
    L2 = T2[0] * A1 + T2[1] * A2
    Lmat = np.column_stack([L1, L2])
    Linv = np.linalg.inv(Lmat)

    def find_site(r):
        f = (Linv @ (coords - r[None, :]).T).T
        matches = np.where(np.all(np.abs(f - np.round(f)) < 1e-6, axis=1))[0]
        assert len(matches) == 1
        return int(matches[0])

    edges = sorted(set((min(u, v), max(u, v)) for u, v in j1))
    edge_idx = {e: idx for idx, e in enumerate(edges)}
    nE = len(edges)

    def loop_edges(slist):
        return [edge_idx[(min(slist[k], slist[(k + 1) % len(slist)]),
                          max(slist[k], slist[(k + 1) % len(slist)]))] for k in range(len(slist))]

    up_tris, down_tris, hexes = [], [], []
    for (n1, n2) in cells:
        base = n1 * A1 + n2 * A2
        up_tris.append(loop_edges([find_site(base + D_SUB[s]) for s in (0, 1, 2)]))
        down_tris.append(loop_edges([
            find_site(base + D_SUB[1]),
            find_site(base + A1 + D_SUB[0]),
            find_site(base + A1 - A2 + D_SUB[2]),
        ]))
        hexes.append(loop_edges([
            find_site(base + D_SUB[1]), find_site(base + A1 + D_SUB[0]),
            find_site(base + A1 + D_SUB[2]), find_site(base + A2 + D_SUB[1]),
            find_site(base + A2 + D_SUB[0]), find_site(base + D_SUB[2]),
        ]))

    adj = [[] for _ in range(N)]
    for idx, (u, v) in enumerate(edges):
        f = Linv @ (coords[v] - coords[u])
        f -= np.round(f)
        dr = Lmat @ f
        adj[u].append((v, idx, dr))
        adj[v].append((u, idx, -dr))
    parent, parent_edge, pos_t = [-1] * N, [-1] * N, [None] * N
    parent[0] = 0
    pos_t[0] = np.zeros(2)
    queue, tree_edges = [0], set()
    while queue:
        u = queue.pop(0)
        for v, eidx, dr in adj[u]:
            if parent[v] == -1:
                parent[v], parent_edge[v], pos_t[v] = u, eidx, pos_t[u] + dr
                tree_edges.add(eidx)
                queue.append(v)

    def path_root(u):
        es = []
        while u != 0:
            es.append(parent_edge[u])
            u = parent[u]
        return es

    wcycles = []
    for idx, (u, v) in enumerate(edges):
        if idx in tree_edges:
            continue
        dr_uv = [dr for vv, eidx, dr in adj[u] if vv == v and eidx == idx][0]
        wv = Linv @ (pos_t[u] + dr_uv - pos_t[v])
        wi = (int(round(wv[0])), int(round(wv[1])))
        if (wi[0] % 2 != 0) or (wi[1] % 2 != 0):
            wcycles.append((wi, sorted(set(path_root(u)) ^ set(path_root(v)) ^ {idx})))
    cyc1 = cyc2 = None
    for i in range(len(wcycles)):
        for j in range(i + 1, len(wcycles)):
            wa, ca = wcycles[i]
            wb, cb = wcycles[j]
            if (wa[0] * wb[1] - wa[1] * wb[0]) % 2 != 0:
                cyc1, cyc2 = ca, cb
                break
        if cyc1 is not None:
            break
    assert cyc1 is not None

    def solve_gf2(A, b):
        A, b = A.copy() % 2, b.copy() % 2
        m, n = A.shape
        pivots, r = [], 0
        for c in range(n):
            piv = next((i for i in range(r, m) if A[i, c] == 1), -1)
            if piv == -1:
                continue
            A[[r, piv]] = A[[piv, r]]
            b[[r, piv]] = b[[piv, r]]
            for i in range(m):
                if i != r and A[i, c] == 1:
                    A[i] ^= A[r]
                    b[i] ^= b[r]
            pivots.append((r, c))
            r += 1
        if np.any(b[r:] != 0):
            return None
        x = np.zeros(n, dtype=np.int8)
        for pr, pc in pivots:
            x[pc] = b[pr]
        return x

    loops = up_tris + down_tris + hexes + [cyc1, cyc2]
    A = np.zeros((len(loops), nE), dtype=np.int8)
    for row, lp in enumerate(loops):
        for e in lp:
            A[row, e] ^= 1
    base_b = np.array([0] * len(up_tris) + [0] * len(down_tris) + [1] * len(hexes) + [0, 0], dtype=np.int8)
    mats = []
    for h1 in (0, 1):
        for h2 in (0, 1):
            b = base_b.copy()
            b[-2], b[-1] = h1, h2
            x = solve_gf2(A, b)
            assert x is not None and np.all((A @ x) % 2 == b)
            hmat = np.zeros((N, N), dtype=np.float64)
            for eidx, (u, v) in enumerate(edges):
                val = 1.0 if x[eidx] == 1 else -1.0
                hmat[u, v] = hmat[v, u] = val
            mats.append(((h1, h2), hmat))
    return N, mats


def slater_amps_numpy(states, N, U, batch_size=8192):
    half = N // 2
    n = len(states)
    out = np.empty(n, dtype=np.float64)
    bit_pos = np.arange(N, dtype=np.int32)
    tri_offset = half * (half - 1) // 2
    for start in range(0, n, batch_size):
        s = states[start:start + batch_size]
        m = len(s)
        bits = (s[:, None] >> bit_pos[None, :]) & 1
        _, cu = np.nonzero(bits)
        up = cu.reshape(m, half)
        _, cd = np.nonzero(1 - bits)
        dn = cd.reshape(m, half)
        par = (np.sum(up, axis=1) - tri_offset) & 1
        sgn = np.where(par == 0, 1.0, -1.0)
        out[start:start + m] = sgn * np.linalg.det(U[up]) * np.linalg.det(U[dn])
    return out


def project_gutzwiller_fast(N, reps, orbs, perms, chars, hmat, U):
    """Exact projection of Gutzwiller state onto real symmetry sector via stabilizer cosets."""
    M = len(perms)
    adj = [[(j, hmat[i, j]) for j in range(N) if abs(hmat[i, j]) > 1e-8] for i in range(N)]

    def is_gauge_equiv(p):
        invp = np.argsort(p)
        eta = np.zeros(N, dtype=np.int8)
        eta[0] = 1
        q = [0]
        while q:
            a = q.pop()
            for b, hab in adj[a]:
                hp = hmat[invp[a], invp[b]]
                if abs(abs(hp) - abs(hab)) > 1e-6:
                    return False
                req = eta[a] * (1 if hp * hab > 0 else -1)
                if eta[b] == 0:
                    eta[b] = req
                    q.append(b)
                elif eta[b] != req:
                    return False
        return True

    probe = slater_amps_numpy(reps[:min(500, len(reps))], N, U)
    nz = np.nonzero(np.abs(probe) > 1e-10)[0]
    if len(nz) == 0:
        return np.zeros(len(reps))
    r0, a0 = reps[nz[0]], probe[nz[0]]

    stab_indices = []
    for gi in range(M):
        if is_gauge_equiv(perms[gi]):
            t0 = np.int32(0)
            p = perms[gi]
            for k in range(N):
                if (r0 >> k) & 1:
                    t0 |= np.int32(1) << int(p[k])
            at = slater_amps_numpy(np.array([t0], dtype=np.int32), N, U)[0]
            lam = 1 if (at / a0 > 0) else -1
            assert abs(abs(at / a0) - 1.0) < 1e-6
            if lam * chars[gi] < 0:
                return np.zeros(len(reps))
            stab_indices.append(gi)

    covered = set()
    coset_reps = []
    for gi in range(M):
        pg = tuple(perms[gi].tolist())
        if pg in covered:
            continue
        coset_reps.append((perms[gi], chars[gi]))
        for hi in stab_indices:
            ph = perms[hi]
            covered.add(tuple(int(ph[perms[gi][k]]) for k in range(N)))
    assert len(coset_reps) * len(stab_indices) == M

    lut_lo, lut_hi, split, mask_lo, _ = make_perm_luts_2x14([p for p, _ in coset_reps], N)
    lo = reps & mask_lo
    hi = reps >> split
    acc = np.zeros(len(reps), dtype=np.float64)
    for ci, (_, ch) in enumerate(coset_reps):
        ts = lut_lo[ci][lo] | lut_hi[ci][hi]
        acc += ch * slater_amps_numpy(ts, N, U)
    return np.sqrt(orbs.astype(np.float64)) * acc / len(coset_reps)


# =============================================================================
# CHECK 1: Torus Taxonomy, Hidden J1-Automorphisms (N=12..48) & Exact N=12 Proof
# =============================================================================

def check_1_taxonomy_automorphisms_N12():
    print("\n" + "=" * 78)
    print("CHECK 1: Torus Taxonomy, Hidden J1-Graph Automorphisms & Exact N=12 Crossing")
    print("=" * 78)
    tori = enumerate_unique_tori(list(range(1, 13)))
    tori_le27 = [t for t in tori if t[2]["N"] <= 27]
    assert len(tori) == 17 and len(tori_le27) == 8
    print(f"  Enumerated {len(tori)} D6-inequivalent tori (N<=36, no dup J1/J2), including ALL {len(tori_le27)} tori with N<=27.")

    # Exact |Aut(G_J1)| vs |Cryst| across all 8 tori up to N=27 plus 36d and 48
    expected_aut = [
        ("12a",    (2, 0), (0, 2),  48,  48, 0),
        ("18a",    (2, 0), (0, 3),  12,  48, 0),
        ("21a",    (7, 0), (2, 1),  42, 336, 0),
        ("24-I",   (2, 0), (0, 4),  32, 128, 0),
        ("24-II",  (2, 0), (1, 4),  32, 128, 0),
        ("24-III", (4, 0), (1, 2),  32,  96, 0),
        ("27-I",   (3, 0), (0, 3), 108, 216, 6),
        ("27-II",  (3, 0), (1, 3),  18,  18, 0),
        ("36d",    (6, 0), (2, 2), 144, 144, 0),
        ("48",     (4, 0), (0, 4), 192, 192, 0),
    ]
    swap_27I = None
    for name, T1, T2, exp_c, exp_a, exp_sw in expected_aut:
        c_sz, a_sz, n_sw, sw_p = analyze_j1_automorphisms(T1, T2)
        assert (c_sz, a_sz, n_sw) == (exp_c, exp_a, exp_sw), f"{name}: got {(c_sz, a_sz, n_sw)}"
        if name == "27-I":
            swap_27I = sw_p
        print(f"    {name:7s} {str(T1):6s},{str(T2):6s}: |Cryst|={c_sz:3d}, |Aut(J1)|={a_sz:3d} ({a_sz//c_sz}x), J2<->J3c swaps={n_sw}")
    assert swap_27I is not None

    # Explicit J1-graph isomorphism between 24-I and 24-II (40/48 common J2 edges)
    _, _, _, j1_I, j2_I, _, _, _ = build_kagome_torus((2, 0), (0, 4))
    _, _, _, j1_II, j2_II, _, _, _ = build_kagome_torus((2, 0), (1, 4))
    adjI = [set() for _ in range(24)]
    adjII = [set() for _ in range(24)]
    for u, v in j1_I:
        adjI[u].add(v); adjI[v].add(u)
    for u, v in j1_II:
        adjII[u].add(v); adjII[v].add(u)
    bfs = [0]; vis = {0}
    for u in bfs:
        for v in sorted(adjI[u]):
            if v not in vis:
                vis.add(v); bfs.append(v)
    mp = [-1] * 24; used = [False] * 24
    def dfs_iso(idx):
        if idx == 24:
            return True
        u = bfs[idx]
        cands = range(24) if idx == 0 else set.intersection(*(adjII[mp[p]] for p in adjI[u] if mp[p] != -1))
        for v in cands:
            if used[v]:
                continue
            if any((p in adjI[u]) != (mp[p] in adjII[v]) for p in range(24) if mp[p] != -1):
                continue
            mp[u] = v; used[v] = True
            if dfs_iso(idx + 1):
                return True
            mp[u] = -1; used[v] = False
        return False
    assert dfs_iso(0)
    assert sorted((min(mp[u], mp[v]), max(mp[u], mp[v])) for u, v in j1_I) == sorted(j1_II)
    j2_common = len({(min(mp[u], mp[v]), max(mp[u], mp[v])) for u, v in j2_I} & set(j2_II))
    assert j2_common == 40
    print(f"  Verified explicit 24-I <-> 24-II J1-graph isomorphism (preserves J1 exactly; common J2 = {j2_common}/48).")

    # Exact N=12 K_{4,4,4} operator identity & Gamma.D6.B1 <-> Gamma.D6.A1 crossing
    N, cells, coords, j1, j2, j3c, j3d, _, tp, _, c6, refls = get_cluster_symmetries((2, 0), (0, 2))
    states = np.sort(gen_combinations_int32(N, N // 2))
    dim = len(states)
    assert dim == 924

    def full_op(bonds):
        rl, cl = [np.arange(dim, dtype=np.int32)], [np.arange(dim, dtype=np.int32)]
        diag = np.zeros(dim)
        vl = [diag]
        for u, v in bonds:
            same = (((states >> u) & 1) == ((states >> v) & 1))
            diag += np.where(same, 0.25, -0.25)
            idx = np.nonzero(~same)[0]
            t = np.searchsorted(states, states[idx] ^ np.int32((1 << u) | (1 << v)))
            rl.append(idx.astype(np.int32)); cl.append(t.astype(np.int32)); vl.append(np.full(len(idx), 0.5))
        return csr_matrix((np.concatenate(vl), (np.concatenate(rl), np.concatenate(cl))), shape=(dim, dim))

    H1 = full_op(j1); H2 = full_op(j2)
    all_pairs = [(u, v) for u in range(N) for v in range(u + 1, N)]
    S2 = 2.0 * full_op(all_pairs) + csr_matrix((np.full(dim, 0.75 * N), (np.arange(dim), np.arange(dim))), shape=(dim, dim))
    sub_S2 = []
    for s in range(3):
        ss = [i for i in range(N) if i % 3 == s]
        sp = [(ss[a], ss[b]) for a in range(len(ss)) for b in range(a + 1, len(ss))]
        sub_S2.append(2.0 * full_op(sp) + csr_matrix((np.full(dim, 0.75 * len(ss)), (np.arange(dim), np.arange(dim))), shape=(dim, dim)))
    id_err = float(np.linalg.norm(((H1 + H2) - 0.5 * (S2 - sub_S2[0] - sub_S2[1] - sub_S2[2])).data))
    assert id_err < 1e-13

    def sec12(c6_c):
        perms, chars = build_group_with_mom(tp, [1] * len(cells), [(c6, c6_c), (refls[0][1], 1)])
        reps, orbs, lp = build_basis_real(N, N // 2, perms, chars, True, 1)
        return (make_csr_real(N, reps, orbs, lp, chars, True, 1, j1),
                make_csr_real(N, reps, orbs, lp, chars, True, 1, j2))

    h1A, h2A = sec12(+1)
    h1B, h2B = sec12(-1)
    lo, hi = 0.02, 0.03
    for _ in range(45):
        mid = 0.5 * (lo + hi)
        if eigsh(h1B + mid * h2B, k=1, which="SA", tol=1e-13, return_eigenvectors=False)[0] < \
           eigsh(h1A + mid * h2A, k=1, which="SA", tol=1e-13, return_eigenvectors=False)[0]:
            lo = mid
        else:
            hi = mid
    J2_cross_12 = 0.5 * (lo + hi)
    eA0, vA0 = eigsh(h1A, k=1, which="SA", tol=1e-13)
    eB0, vB0 = eigsh(h1B, k=1, which="SA", tol=1e-13)
    ss2_A = float(vA0[:, 0] @ (h2A @ vA0[:, 0])) / (2 * N)
    ss2_B = float(vB0[:, 0] @ (h2B @ vB0[:, 0])) / (2 * N)
    _, vAm = eigsh(h1A - 0.05 * h2A, k=1, which="SA", tol=1e-13)
    _, vAp = eigsh(h1A + 0.05 * h2A, k=1, which="SA", tol=1e-13)
    ov_A1_pm = abs(float(np.dot(vAm[:, 0], vAp[:, 0])))

    # Full 4-holonomy Dirac overlap (3 closed + 36 open-shell determinants)
    _, mats = find_dirac_4_holonomies((2, 0), (0, 2))
    closed_vecs, open_vecs = [], []
    for _, hm in mats:
        ev, evec = np.linalg.eigh(hm)
        if ev[N // 2] - ev[N // 2 - 1] > 1e-8:
            p = slater_amps_numpy(states, N, evec[:, :N // 2])
            closed_vecs.append(p / np.linalg.norm(p))
        else:
            Ef = ev[N // 2 - 1]
            below = list(np.where(ev < Ef - 1e-8)[0])
            shell = list(np.where(np.abs(ev - Ef) <= 1e-8)[0])
            combs = list(combinations(shell, N // 2 - len(below)))
            bp = np.arange(N, dtype=np.int32)
            bits = (states[:, None] >> bp[None, :]) & 1
            up = np.nonzero(bits)[1].reshape(dim, N // 2)
            dn = np.nonzero(1 - bits)[1].reshape(dim, N // 2)
            sgn = np.where(((np.sum(up, axis=1) - (N // 2) * (N // 2 - 1) // 2) & 1) == 0, 1.0, -1.0)
            du = [np.linalg.det(evec[:, below + list(c)][up]) for c in combs]
            dd = [np.linalg.det(evec[:, below + list(c)][dn]) for c in combs]
            for a in range(len(combs)):
                for b in range(len(combs)):
                    p = sgn * du[a] * dd[b]
                    if np.linalg.norm(p) > 1e-10:
                        open_vecs.append(p / np.linalg.norm(p))
    Q_closed = np.linalg.qr(np.column_stack(closed_vecs))[0]
    Ua, Sa, _ = np.linalg.svd(np.column_stack(closed_vecs + open_vecs), full_matrices=False)
    Q_tot = Ua[:, Sa > 1e-7]
    ev12, evec12 = eigsh(H1, k=4, which="SA", tol=1e-13)
    ord12 = np.argsort(ev12)
    ov_B1_tot = float(np.linalg.norm(Q_tot.T @ evec12[:, ord12[0]]))
    ov_A1_cls = float(np.linalg.norm(Q_closed.T @ evec12[:, ord12[1]]))
    ov_A1_tot = float(np.linalg.norm(Q_tot.T @ evec12[:, ord12[1]]))

    print(f"  N=12 K_{{4,4,4}} identity err={id_err:.2e}, exact B1<->A1 crossing J2*={J2_cross_12:+.6f}")
    print(f"  N=12 E0(0)/N: B1={eB0[0]/N:+.6f} (<SS>2={ss2_B:+.4f}), A1={eA0[0]/N:+.6f} (<SS>2={ss2_A:+.4f})")
    print(f"  N=12 Dirac ovs: B1={ov_B1_tot:.2e}, A1(closed)={ov_A1_cls:.4f}, A1(4-hol)={ov_A1_tot:.4f}, intra-A1 |<-0.05|+0.05>|={ov_A1_pm:.4f}")
    assert abs(J2_cross_12 - 0.026206) < 2e-5 and ov_B1_tot < 1e-12
    assert abs(ov_A1_cls - 0.9834) < 5e-4 and abs(ov_A1_tot - 0.9995) < 5e-4 and abs(ov_A1_pm - 0.9933) < 5e-4
    print("  [PASS] Check 1 passed.")


# =============================================================================
# CHECK 2: Single-Particle [0, pi] U(1) Dirac Holonomy Shell Structure (N=12..48)
# =============================================================================

def check_2_dirac_holonomy_shells():
    print("\n" + "=" * 78)
    print("CHECK 2: Single-Particle [0, pi] U(1) Dirac Holonomy Shells (N=12..48)")
    print("=" * 78)
    clusters = [
        ("12a (C6)", (2, 0), (0, 2), 3, 1),
        ("18a", (2, 0), (0, 3), 4, 0),
        ("24-I (4x2)", (2, 0), (0, 4), 3, 1),
        ("24-II (tilt)", (2, 0), (1, 4), 4, 0),
        ("24-III (comp)", (4, 0), (1, 2), 4, 0),
        ("30-I (5x2)", (2, 0), (0, 5), 4, 0),
        ("30-II (comp)", (5, 0), (1, 2), 4, 0),
        ("36d (C6+K+M)", (6, 0), (2, 2), 3, 1),
        ("48 (4x4 C6)", (4, 0), (0, 4), 3, 1),
    ]
    ED_exact = np.sqrt(3.0) - 1.0
    for name, T1, T2, exp_closed, exp_open in clusters:
        N, mats = find_dirac_4_holonomies(T1, T2)
        n_closed, n_open, gaps = 0, 0, []
        for _, hm in mats:
            ev = np.linalg.eigvalsh(hm)
            gap = float(ev[N // 2] - ev[N // 2 - 1])
            gaps.append(gap)
            if gap > 1e-8:
                n_closed += 1
            else:
                n_open += 1
                Ef = float(ev[N // 2 - 1])
                assert abs(Ef - ED_exact) < 1e-10 and int(np.sum(np.abs(ev - Ef) < 1e-8)) == 4
        assert n_closed == exp_closed and n_open == exp_open
        print(f"  {name:14s} (N={N:2d}): closed={n_closed}, open(Ef=sqrt(3)-1, deg=4)={n_open} | gaps={[round(g, 3) for g in sorted(gaps)]}")
    print("  [PASS] Check 2 passed.")


# =============================================================================
# CHECK 3: N=18 (18a) and N=21 (21a) True Global Ground States
# =============================================================================

def check_3_N18_and_N21():
    print("\n" + "=" * 78)
    print("CHECK 3: N=18 (18a, minL=2.00) & N=21 (21a, minL=2.65, Heawood 8x Aut)")
    print("=" * 78)
    # 18a: M1.I+ <-> Gamma.I+ global crossing (SF singlet = (-1)^9 = -1)
    N, cells, _, j1, j2, _, _, _, tp, rpi, _, _ = get_cluster_symmetries((2, 0), (0, 3))
    tG = [1] * len(cells)
    tM = [1 if (c[0] % 2 == 0) else -1 for c in cells]

    def b18(tc, rc):
        perms, chars = build_group_with_mom(tp, tc, [(rpi, rc)])
        reps, orbs, lp = build_basis_real(N, N // 2, perms, chars, True, -1)
        return perms, chars, reps, orbs, make_csr_real(N, reps, orbs, lp, chars, True, -1, j1), make_csr_real(N, reps, orbs, lp, chars, True, -1, j2)

    pG, cG, rG, oG, H1G, H2G = b18(tG, +1)
    pM, cM, rM, oM, H1M, H2M = b18(tM, +1)
    pMo, cMo, rMo, oMo, H1Mo, H2Mo = b18(tM, -1)
    eG0, vG0 = eigsh(H1G, k=1, which="SA", tol=1e-12)
    eM0, vM0 = eigsh(H1M, k=1, which="SA", tol=1e-12)
    lo, hi = 0.010, 0.020
    for _ in range(35):
        mid = 0.5 * (lo + hi)
        if eigsh(H1M + mid * H2M, k=1, which="SA", tol=1e-12, return_eigenvectors=False)[0] < \
           eigsh(H1G + mid * H2G, k=1, which="SA", tol=1e-12, return_eigenvectors=False)[0]:
            lo = mid
        else:
            hi = mid
    J2_cross_18 = 0.5 * (lo + hi)

    _, mats18 = find_dirac_4_holonomies((2, 0), (0, 3))
    def dirac_ov_18(reps, orbs, perms, chars, psi):
        ds = [project_gutzwiller_fast(N, reps, orbs, perms, chars, hm, np.linalg.eigh(hm)[1][:, :N // 2]) for _, hm in mats18]
        ds = [v / np.linalg.norm(v) for v in ds if np.linalg.norm(v) > 1e-8]
        U, S, _ = np.linalg.svd(np.column_stack(ds), full_matrices=False)
        return float(np.linalg.norm(U[:, S > 1e-6].T @ psi))

    ov18_G = dirac_ov_18(rG, oG, pG, cG, vG0[:, 0])
    _, vMo_m = eigsh(H1Mo - 0.05 * H2Mo, k=1, which="SA", tol=1e-12)
    ov18_Mo = dirac_ov_18(rMo, oMo, pMo, cMo, vMo_m[:, 0])
    print(f"  18a (minL=2.00): E0(0)/N={eM0[0]/N:+.6f} (M1.I+), Gamma.I+={eG0[0]/N:+.6f}, global crossing J2*={J2_cross_18:+.5f}")
    print(f"  18a Dirac ovs: Gamma.I+(0)={ov18_G:.4f}, M1.I-(-0.05)={ov18_Mo:.4f}")
    assert abs(J2_cross_18 - 0.01201) < 2e-4 and abs(ov18_G - 0.9807) < 5e-4 and abs(ov18_Mo - 0.9305) < 5e-4

    # 21a: TRUE Gamma GS = Gamma.C6.E2 (E(0)=-9.172280) vs finite-k=(2/7,3/7) (Heawood exact deg at J2=0)
    # vs excited Gamma.C6.A (E(0)=-9.112473, used in #12813)
    N21, c21, _, j1_21, j2_21, _, _, _, tp21, _, pc6_21, _ = get_cluster_symmetries((7, 0), (2, 1))
    omega = np.exp(2j * np.pi / 3.0)
    pE2, cE2 = build_group_with_mom(tp21, [1] * len(c21), [(pc6_21, omega)], is_complex=True)
    rE2, oE2, lpE2 = build_basis_complex(N21, N21 // 2, pE2, cE2)
    H1E2 = make_csr_complex(N21, rE2, oE2, lpE2, cE2, j1_21)
    H2E2 = make_csr_complex(N21, rE2, oE2, lpE2, cE2, j2_21)

    J2_g = np.round(np.linspace(-0.08, +0.08, 17), 4)
    E21, E21_1, V21 = [], [], []
    for J2 in J2_g:
        ev, evec = eigsh(H1E2 + J2 * H2E2, k=2, which="SA", tol=1e-11)
        ii = np.argsort(ev)
        E21.append(float(ev[ii[0]])); E21_1.append(float(ev[ii[1]])); V21.append(evec[:, ii[0]])
    E21, E21_1 = np.array(E21), np.array(E21_1)
    d2E21 = -(E21[2:] - 2 * E21[1:-1] + E21[:-2]) / 0.01 ** 2
    chiF21 = np.array([2.0 * (1.0 - abs(np.vdot(V21[i - 1], V21[i + 1]))) / 0.02 ** 2 for i in range(1, len(J2_g) - 1)])
    ov21_E2 = float(abs(np.vdot(V21[3], V21[13])))  # -0.05 vs +0.05

    # Compare with k=(2/7,3/7) and excited Gamma.C6.A
    phK = np.array([np.exp(-2j * np.pi * (2.0 * c[0] / 7.0 + 3.0 * c[1] / 7.0)) for c in c21], dtype=np.complex128)
    rK, oK, lpK = build_basis_complex(N21, N21 // 2, tp21, phK)
    H1K = make_csr_complex(N21, rK, oK, lpK, phK, j1_21)
    H2K = make_csr_complex(N21, rK, oK, lpK, phK, j2_21)
    eK_m02 = float(eigsh(H1K - 0.02 * H2K, k=1, which="SA", tol=1e-10, return_eigenvectors=False)[0])
    eK_0 = float(eigsh(H1K, k=1, which="SA", tol=1e-10, return_eigenvectors=False)[0])
    eK_m05 = float(eigsh(H1K - 0.05 * H2K, k=1, which="SA", tol=1e-10, return_eigenvectors=False)[0])

    pA, cA = build_group_with_mom(tp21, [1] * len(c21), [(pc6_21, +1)])
    rA, oA, lpA = build_basis_real(N21, N21 // 2, pA, cA, False, 1)
    H1A = make_csr_real(N21, rA, oA, lpA, cA, False, 1, j1_21)
    H2A = make_csr_real(N21, rA, oA, lpA, cA, False, 1, j2_21)
    eA_0 = float(eigsh(H1A, k=1, which="SA", tol=1e-11, return_eigenvectors=False)[0])
    _, vA_m = eigsh(H1A - 0.05 * H2A, k=1, which="SA", tol=1e-11)
    _, vA_p = eigsh(H1A + 0.05 * H2A, k=1, which="SA", tol=1e-11)
    ov21_A = abs(float(np.dot(vA_m[:, 0], vA_p[:, 0])))

    print(f"  21a TRUE Gamma GS (Gamma.C6.E2): E0(0)={E21[8]:+.6f} ({E21[8]/N21:+.6f}/N), min_gap={np.min(E21_1-E21):.5f}, "
          f"max(-d2E)/N={np.max(d2E21)/N21:.2f}, max(chiF)/N={np.max(chiF21)/N21:.1f}, |<-0.05|+0.05>|={ov21_E2:.4f}")
    print(f"  21a finite-k=(2/7,3/7): E(0)={eK_0:+.6f} (EXACT deg with G.E2!), E(-0.02)-E(G.E2)={eK_m02-E21[6]:+.6f}, E(-0.05)-E(G.E2)={eK_m05-E21[3]:+.6f}")
    print(f"  21a excited Gamma.C6.A (old #12813): E(0)={eA_0:+.6f} (+{eA_0-E21[8]:.5f} above GS), |<-0.05|+0.05>|={ov21_A:.4f}")
    assert abs(E21[8] - eK_0) < 1e-8 and eK_m02 < E21[6] - 2e-3 and eK_m05 > E21[3] + 5e-4
    assert abs(ov21_E2 - 0.6445) < 5e-4 and abs(ov21_A - 0.9544) < 5e-4
    print("  [PASS] Check 3 passed.")


# =============================================================================
# CHECK 4: All Three N=24 Tori (True Global Ground States + Excited Gamma)
# =============================================================================

def check_4_all_N24_tori():
    print("\n" + "=" * 78)
    print("CHECK 4: Complete N=24 Analysis (24-I, 24-II, 24-III) — True GS & Excited Gamma")
    print("=" * 78)
    J2_grid = np.round(np.linspace(-0.10, 0.10, 21), 4)
    dJ = 0.01

    def build24(T1, T2, tchars, extra_gens):
        N, cells, coords, j1, j2, j3c, j3d, _, tp, rpi, _, refls = get_cluster_symmetries(T1, T2)
        perms, chars = build_group_with_mom(tp, tchars, extra_gens)
        reps, orbs, lp = build_basis_real(N, N // 2, perms, chars, True, 1)
        H1 = make_csr_real(N, reps, orbs, lp, chars, True, 1, j1)
        H2 = make_csr_real(N, reps, orbs, lp, chars, True, 1, j2)
        H3c = make_csr_real(N, reps, orbs, lp, chars, True, 1, j3c)
        H3d = make_csr_real(N, reps, orbs, lp, chars, True, 1, j3d)
        dz = precompute_diag_zz(reps, j1)
        return N, cells, j1, perms, chars, reps, orbs, lp, H1, H2, H3c, H3d, dz

    def dirac_proj(T1, T2, N, reps, orbs, perms, chars, H1, H2):
        _, mats = find_dirac_4_holonomies(T1, T2)
        raw = []
        for _, hm in mats:
            ev, evec = np.linalg.eigh(hm)
            if ev[N // 2] - ev[N // 2 - 1] > 1e-8:
                pv = project_gutzwiller_fast(N, reps, orbs, perms, chars, hm, evec[:, :N // 2])
                nrm = np.linalg.norm(pv)
                if nrm > 1e-8:
                    raw.append(pv / nrm)
        if not raw:
            return None, 0.0, []
        V = np.column_stack(raw)
        G = np.abs(V.T @ V)
        off = G - np.eye(G.shape[0])
        doff = off[off < 0.9999]
        max_off = float(np.max(doff)) if len(doff) > 0 else 0.0
        U, S, _ = np.linalg.svd(V, full_matrices=False)
        Q = U[:, S > 1e-4]
        _, vd = np.linalg.eigh(Q.T @ (H1 @ Q))
        Q = Q @ vd
        ss2 = [float(Q[:, c] @ (H2 @ Q[:, c])) / (2 * N) for c in range(Q.shape[1])]
        return Q, max_off, ss2

    def find_crossing_secant(H1a, H2a, H1b, H2b, x0=0.015, x1=0.018):
        va = [None]; vb = [None]
        def diff(x):
            ea, evec_a = eigsh(H1a + x * H2a, k=1, which="SA", v0=va[0], tol=1e-11)
            eb, evec_b = eigsh(H1b + x * H2b, k=1, which="SA", v0=vb[0], tol=1e-11)
            va[0] = evec_a[:, 0]; vb[0] = evec_b[:, 0]
            return float(ea[0] - eb[0])
        f0, f1 = diff(x0), diff(x1)
        for _ in range(8):
            if abs(f1) < 1e-9 or abs(x1 - x0) < 1e-9:
                break
            x2 = x1 - f1 * (x1 - x0) / (f1 - f0)
            x0, f0, x1 = x1, f1, x2
            f1 = diff(x1)
        return x1

    # --- 24-I: True GS crosses M2.D2.A1 <-> Gamma.D2.A1 at J2* = +0.016853 ---
    _, cI, _, _, _, _, _, _, tpI, rpiI, _, reflI = get_cluster_symmetries((2, 0), (0, 4))
    sI_G = build24((2, 0), (0, 4), [1] * len(cI), [(rpiI, +1), (reflI[0][1], +1)])
    sI_M2 = build24((2, 0), (0, 4), [1 if c[1] % 2 == 0 else -1 for c in cI], [(rpiI, +1), (reflI[0][1], +1)])
    J2c_24I = find_crossing_secant(sI_M2[8], sI_M2[9], sI_G[8], sI_G[9])
    eI_M2_0, vI_M2_0 = eigsh(sI_M2[8], k=1, which="SA", tol=1e-11)
    eI_M2_m05, vI_M2_m05 = eigsh(sI_M2[8] - 0.05 * sI_M2[9], k=1, which="SA", v0=vI_M2_0[:, 0], tol=1e-11)
    _, vI_M2_p05 = eigsh(sI_M2[8] + 0.05 * sI_M2[9], k=1, which="SA", v0=vI_M2_0[:, 0], tol=1e-11)
    ovI_M2_pm = abs(float(np.dot(vI_M2_m05[:, 0], vI_M2_p05[:, 0])))
    QI_M2, _, _ = dirac_proj((2, 0), (0, 4), sI_M2[0], sI_M2[5], sI_M2[6], sI_M2[3], sI_M2[4], sI_M2[8], sI_M2[9])
    assert QI_M2 is None and isotropy_defect(vI_M2_m05[:, 0], sI_M2[8], sI_M2[12]) < 1e-9
    eI_M2_fm05 = float(eigsh(sI_M2[8] - 0.05 * (sI_M2[9] + sI_M2[10]), k=1, which="SA", v0=vI_M2_0[:, 0], tol=1e-10, return_eigenvectors=False)[0])

    # --- 24-II: True GS crosses Gamma.D2.B2 (I=-, R=-) <-> Gamma.D2.A1 at J2* = +0.016736 ---
    _, cII, _, _, _, _, _, _, tpII, rpiII, _, reflII = get_cluster_symmetries((2, 0), (1, 4))
    sII_G = build24((2, 0), (1, 4), [1] * len(cII), [(rpiII, +1), (reflII[0][1], +1)])
    sII_B2 = build24((2, 0), (1, 4), [1] * len(cII), [(rpiII, -1), (reflII[0][1], -1)])
    J2c_24II = find_crossing_secant(sII_B2[8], sII_B2[9], sII_G[8], sII_G[9])
    eII_B2_0, vII_B2_0 = eigsh(sII_B2[8], k=1, which="SA", tol=1e-11)
    eII_B2_m05, vII_B2_m05 = eigsh(sII_B2[8] - 0.05 * sII_B2[9], k=1, which="SA", v0=vII_B2_0[:, 0], tol=1e-11)
    _, vII_B2_p05 = eigsh(sII_B2[8] + 0.05 * sII_B2[9], k=1, which="SA", v0=vII_B2_0[:, 0], tol=1e-11)
    ovII_B2_pm = abs(float(np.dot(vII_B2_m05[:, 0], vII_B2_p05[:, 0])))
    QII_B2, _, _ = dirac_proj((2, 0), (1, 4), sII_B2[0], sII_B2[5], sII_B2[6], sII_B2[3], sII_B2[4], sII_B2[8], sII_B2[9])
    assert QII_B2 is None and abs(eI_M2_0[0] - eII_B2_0[0]) < 1e-10
    eII_B2_fm05 = float(eigsh(sII_B2[8] - 0.05 * (sII_B2[9] + sII_B2[10]), k=1, which="SA", tol=1e-10, return_eigenvectors=False)[0])
    assert abs(eI_M2_fm05 - eII_B2_fm05) < 1e-9  # J1 isomorphism preserves H2+H3c identically!

    print(f"  24-I  TRUE GS crossing (M2.D2.A1 <-> Gamma.D2.A1): J2*={J2c_24I:+.6f}, E(M2,-0.05)={eI_M2_m05[0]:+.6f}, "
          f"E(M2,0)={eI_M2_0[0]:+.6f}, intra-M2 |<-0.05|+0.05>|={ovI_M2_pm:.4f}, closed-shell Dirac dim=0")
    print(f"  24-II TRUE GS crossing (Gamma.D2.B2 <-> Gamma.D2.A1): J2*={J2c_24II:+.6f}, E(B2,-0.05)={eII_B2_m05[0]:+.6f}, "
          f"E(B2,0)={eII_B2_0[0]:+.6f} (==24-I M2!), flat(-0.05)={eII_B2_fm05:+.6f} (==24-I M2!), intra-B2={ovII_B2_pm:.4f}, Dirac dim=0")
    assert abs(J2c_24I - 0.016853) < 2e-5 and abs(J2c_24II - 0.016736) < 2e-5

    # --- 24-III (compact, true GS = Gamma.D2.A1) + Gamma.D2.A1 scans on 24-I, 24-II, 24-III ---
    _, cIII, _, _, _, _, _, _, tpIII, rpiIII, _, reflIII = get_cluster_symmetries((4, 0), (1, 2))
    sIII_G = build24((4, 0), (1, 2), [1] * len(cIII), [(rpiIII, +1), (reflIII[0][1], +1)])

    stats = {}
    for label, T1, T2, sec in [
        ("24-I  [Gamma.D2.A1: EXCITED for J2<+0.0169]", (2, 0), (0, 4), sI_G),
        ("24-II [Gamma.D2.A1: EXCITED for J2<+0.0167]", (2, 0), (1, 4), sII_G),
        ("24-III [Gamma.D2.A1: TRUE GLOBAL GS]",        (4, 0), (1, 2), sIII_G),
    ]:
        N, _, _, perms, chars, reps, orbs, _, H1, H2, H3c, _, dz = sec
        Qd, maxG, d_ss2 = dirac_proj(T1, T2, N, reps, orbs, perms, chars, H1, H2)
        rng = np.random.default_rng(123)
        v0 = rng.standard_normal(len(reps)); v0 /= np.linalg.norm(v0)
        E0, gaps, vecs = [], [], []
        vc = v0
        for J2 in J2_grid:
            k_req = 2 if (-0.03 <= J2 <= 0.04) else 1
            v_in = (vc + 0.25 * v0) if k_req == 2 else vc
            ev, evec = eigsh(H1 + J2 * H2, k=k_req, which="SA", v0=v_in, tol=1e-9)
            ii = np.argsort(ev)
            E0.append(float(ev[ii[0]]))
            gaps.append(float(ev[ii[1]] - ev[ii[0]]) if k_req == 2 else 1e9)
            vecs.append(evec[:, ii[0]])
            vc = evec[:, ii[0]]
        E0, gaps = np.array(E0), np.array(gaps)
        d2E = -(E0[2:] - 2 * E0[1:-1] + E0[:-2]) / (dJ ** 2)
        chiF = np.array([2.0 * (1.0 - abs(np.dot(vecs[i - 1], vecs[i + 1]))) / ((2 * dJ) ** 2) for i in range(1, len(J2_grid) - 1)])

        # Flat-band scan J2 = J3c = J
        Jf_g = np.round(np.linspace(-0.10, 0.10, 11), 4)
        E0f, vf = [], v0
        for J in Jf_g:
            if abs(J) < 1e-12:
                E0f.append(float(E0[10])); vf = vecs[10]
            else:
                ev, evec = eigsh(H1 + J * (H2 + H3c), k=1, which="SA", v0=vf, tol=1e-9)
                E0f.append(float(ev[0])); vf = evec[:, 0]
        E0f = np.array(E0f)
        d2Ef = -(E0f[2:] - 2 * E0f[1:-1] + E0f[:-2]) / (0.02 ** 2)
        psi_fm05 = eigsh(H1 - 0.05 * (H2 + H3c), k=1, which="SA", v0=vecs[10], tol=1e-9)[1][:, 0]
        psi_fp05 = eigsh(H1 + 0.05 * (H2 + H3c), k=1, which="SA", v0=vecs[10], tol=1e-9)[1][:, 0]

        psi_m05, psi_p05 = vecs[5], vecs[15]
        psi_m04, psi_0, psi_p04 = vecs[6], vecs[10], vecs[14]
        for pchk in (psi_m04, psi_0, psi_p04):
            assert isotropy_defect(pchk, H1, dz) < 1e-9

        d0_m, d0_p = abs(float(Qd[:, 0] @ psi_m04)), abs(float(Qd[:, 0] @ psi_p04))
        df_m, df_0, df_p = float(np.linalg.norm(Qd.T @ psi_m04)), float(np.linalg.norm(Qd.T @ psi_0)), float(np.linalg.norm(Qd.T @ psi_p04))
        ov_dir = abs(float(psi_m05 @ psi_p05))
        ov_flt = abs(float(psi_fm05 @ psi_fp05))
        ov_l1 = abs(float(psi_m05 @ psi_fm05))
        ov_l2 = abs(float(psi_p05 @ psi_fp05))
        mg, md, mc = int(np.argmin(gaps)), int(np.argmax(d2E)) + 1, int(np.argmax(chiF)) + 1
        stats[label[:6].strip()] = (float(gaps[mg]), float(d2E[md - 1]), float(chiF[mc - 1]), ov_dir, d0_m, d0_p, df_m, df_0, df_p)
        print(f"  {label}:")
        print(f"    E(-0.05)={E0[5]:+.6f}, E(0)={E0[10]:+.6f}, E(+0.05)={E0[15]:+.6f} | gap_min={gaps[mg]:.4f}@{J2_grid[mg]:+.2f}")
        print(f"    max(-d2E)={d2E[md-1]:.2f} ({d2E[md-1]/N:.2f}/N) | max(chiF)={chiF[mc-1]:.1f} ({chiF[mc-1]/N:.1f}/N) | |<-0.05|+0.05>|={ov_dir:.4f}")
        print(f"    Flat max(-d2E)={np.max(d2Ef):.2f} | detour=({ov_l1:.4f}, {ov_flt:.4f}, {ov_l2:.4f})")
        print(f"    Dirac (dim={Qd.shape[1]}, max|G|={maxG:.4f}, <SS>2={[round(x,4) for x in d_ss2]}): eig0(-0.04/+0.04)={d0_m:.4f}/{d0_p:.4f} | full(-0.04/0/+0.04)={df_m:.4f}/{df_0:.4f}/{df_p:.4f}")

    assert abs(stats["24-I"][0] - 0.0197) < 5e-4 and abs(stats["24-I"][3] - 0.0057) < 5e-4
    assert stats["24-I"][4] < 0.005 and stats["24-I"][5] > 0.965 and stats["24-I"][6] > 0.840
    assert abs(stats["24-II"][0] - 0.0152) < 5e-4 and abs(stats["24-II"][3] - 0.0292) < 5e-4
    assert abs(stats["24-III"][0] - 0.0709) < 5e-4 and abs(stats["24-III"][3] - 0.5363) < 5e-4
    assert stats["24-III"][6] > 0.845 and stats["24-III"][7] > 0.835 and stats["24-III"][8] > 0.895
    print("  [PASS] Check 4 passed.")
    return sI_G, sI_M2


# =============================================================================
# CHECK 5: Direct Diamond-VBS Dimer Correlations, O_VBS & S_dim(M) on 12a & 24-I
# =============================================================================

def check_5_diamond_vbs_commensurate(sI_G, sI_M2):
    print("\n" + "=" * 78)
    print("CHECK 5: Exact SU(2) Dimer Correlations, O_VBS & S_dim(M) on 12a & 24-I")
    print("=" * 78)
    bkey, key_to_i, C_sym, C_by_ori = build_diamond_vbs_model()
    print("  PROVED: All 12 diamond-VBS states have exact translation group 2Z^2 (M_count==3).")
    print("  Among all 8 tori with N<=27, ONLY 12a and 24-I fit the 12-site diamond-VBS cell.")

    def eval_vbs(N, cells, j1, D_full, D_z, D_ref):
        nb = len(j1)
        bki = [key_to_i[bkey(cells, u, v)] for u, v in j1]
        theta = np.array([[1.0 if C_sym[bki[a], bki[b]] > 1e-8 else (-1.0 if C_sym[bki[a], bki[b]] < -1e-8 else 0.0)
                           for b in range(nb)] for a in range(nb)])
        C_ana = np.array([[C_sym[bki[a], bki[b]] for b in range(nb)] for a in range(nb)])
        disj = np.array([[len({j1[a][0], j1[a][1], j1[b][0], j1[b][1]}) == 4 for b in range(nb)] for a in range(nb)], dtype=bool)
        o_bond = np.array([np.sum(theta[a, disj[a]] * D_full[a, disj[a]]) / N for a in range(nb)])
        o_ori = []
        for ori in (0, 1, 2):
            th_o = np.sign(np.where(np.abs([[C_by_ori[ori][bki[a], bki[b]] for b in range(nb)] for a in range(nb)]) > 1e-8,
                                    [[C_by_ori[ori][bki[a], bki[b]] for b in range(nb)] for a in range(nb)], 0.0))
            o_ori.append(float(np.mean([np.sum(th_o[a, disj[a]] * D_full[a, disj[a]]) / N for a in range(nb)])))
        vD, vA, vR = D_full[disj], C_ana[disj], D_ref[disj]
        cos_ana = float(np.dot(vD, vA) / (np.linalg.norm(vD) * np.linalg.norm(vA) + 1e-30))
        cos_ref = float(np.dot(vD, vR) / (np.linalg.norm(vD) * np.linalg.norm(vR) + 1e-30))
        cos_bond = sorted(set(round(
            float(np.dot(D_full[a, disj[a]], D_ref[a, disj[a]]) /
                  (np.linalg.norm(D_full[a, disj[a]]) * np.linalg.norm(D_ref[a, disj[a]]) + 1e-30)), 4
        ) for a in range(nb)))
        o_bond_u = sorted(set(round(float(x), 5) for x in o_bond))
        return float(np.mean(o_bond)), o_bond_u, [round(x, 5) for x in o_ori], cos_ana, cos_ref, cos_bond

    # Unit-test fast SU(2) dimer engine against brute-force 924-dim ED on 12a
    N12, c12, _, j1_12, j2_12, _, j3d_12, _, tp12, _, c6_12, refl12 = get_cluster_symmetries((2, 0), (0, 2))
    st12 = np.sort(gen_combinations_int32(N12, N12 // 2))
    def fop12(u, v):
        d = len(st12)
        same = (((st12 >> u) & 1) == ((st12 >> v) & 1))
        diag = np.where(same, 0.25, -0.25)
        idx = np.nonzero(~same)[0]
        t = np.searchsorted(st12, st12[idx] ^ np.int32((1 << u) | (1 << v)))
        return csr_matrix((np.concatenate([diag, np.full(len(idx), 0.5)]),
                           (np.concatenate([np.arange(d), idx]), np.concatenate([np.arange(d), t]))), shape=(d, d))
    B12 = [fop12(u, v) for u, v in j1_12]
    H1_12f = sum(B12)
    _, vf12 = eigsh(H1_12f, k=1, which="SA", tol=1e-13)
    Bv12 = np.column_stack([B @ vf12[:, 0] for B in B12])
    bm12 = np.array([float(vf12[:, 0] @ Bv12[:, a]) for a in range(24)])
    D12_brute = Bv12.T @ Bv12 - np.outer(bm12, bm12)

    secs12 = {}
    for sn, c6c in [("A1", +1), ("B1", -1)]:
        p, ch = build_group_with_mom(tp12, [1] * len(c12), [(c6_12, c6c), (refl12[0][1], 1)])
        r, o, lp = build_basis_real(N12, N12 // 2, p, ch, True, 1)
        secs12[sn] = (p, ch, r, o, lp,
                      make_csr_real(N12, r, o, lp, ch, True, 1, j1_12),
                      make_csr_real(N12, r, o, lp, ch, True, 1, j2_12),
                      make_csr_real(N12, r, o, lp, ch, True, 1, j3d_12))
    p, ch, r, o, lp, h1, h2, h3d = secs12["B1"]
    _, vs12 = eigsh(h1, k=1, which="SA", tol=1e-13)
    D12_fast, _ = compute_full_su2_dimer_corrs(N12, r, o, lp, p, ch, True, 1, vs12[:, 0], j1_12)
    assert float(np.max(np.abs(D12_fast - D12_brute))) < 1e-11
    print(f"  Unit test SU(2) dimer engine on 12a: max|D_fast - D_brute| = {np.max(np.abs(D12_fast - D12_brute)):.2e} [PASS]")

    # 12a O_VBS results
    p, ch, r, o, lp, h1, h2, h3d = secs12["A1"]
    _, v12_vbs = eigsh(h1 - 0.4 * h2 - 0.9 * h3d, k=1, which="SA", tol=1e-13)
    D12_vbs, _ = compute_full_su2_dimer_corrs(N12, r, o, lp, p, ch, True, 1, v12_vbs[:, 0], j1_12)
    print("  --- 12a (fits 1x 12-site VBS cell) ---")
    for lbl, sn, J2, J3d, exp_o in [
        ("VBS(-0.4,-0.9) [GS=A1]", "A1", -0.4, -0.9, +0.08309),
        ("J2=-0.05       [GS=B1]", "B1", -0.05, 0.0, -0.01822),
        ("J2=+0.05       [GS=A1]", "A1", +0.05, 0.0, +0.07236),
    ]:
        p, ch, r, o, lp, h1, h2, h3d = secs12[sn]
        _, v = eigsh(h1 + J2 * h2 + J3d * h3d, k=1, which="SA", tol=1e-13)
        D, Dz = compute_full_su2_dimer_corrs(N12, r, o, lp, p, ch, True, 1, v[:, 0], j1_12)
        ovbs, _, _, cana, cref, _ = eval_vbs(N12, c12, j1_12, D, Dz, D12_vbs)
        print(f"    {lbl}: O_VBS(disj)={ovbs:+.5f}, cos_ana={cana:+.4f}, cos_ref={cref:+.4f}")
        assert abs(ovbs - exp_o) < 2e-4

    # 24-I O_VBS, per-bond orbits, orientation-resolved O_VBS, and S_dim(M)
    N, cI, j1, pG, chG, rG, oG, lpG, H1G, H2G, _, H3dG, _ = sI_G
    _, _, _, pM, chM, rM, oM, lpM, H1M, H2M, _, H3dM, _ = sI_M2
    _, v24_vbs9 = eigsh(H1G - 0.4 * H2G - 0.9 * H3dG, k=1, which="SA", tol=1e-11)
    D24_vbs9, _ = compute_full_su2_dimer_corrs(N, rG, oG, lpG, pG, chG, True, 1, v24_vbs9[:, 0], j1)
    _, v24_vbs8 = eigsh(H1G - 0.4 * H2G - 0.8 * H3dG, k=1, which="SA", tol=1e-11)
    D24_vbs8, _ = compute_full_su2_dimer_corrs(N, rG, oG, lpG, pG, chG, True, 1, v24_vbs8[:, 0], j1)

    print("  --- 24-I (fits 2x 12-site VBS cells; ALL 6 translation-inequiv bonds & 3 orientations) ---")
    res24 = {}
    for lbl, sec, J2, J3d in [
        ("VBS(-0.4,-0.9) [GS=G]",  sI_G,  -0.4,  -0.9),
        ("VBS(-0.16,-0.4)[GS=G]",  sI_G,  -0.16, -0.4),
        ("J2=-0.05       [GS=M2]", sI_M2, -0.05,  0.0),
        ("J2=-0.04       [GS=M2]", sI_M2, -0.04,  0.0),
        ("J2= 0.00       [GS=M2]", sI_M2,  0.00,  0.0),
        ("J2=-0.05       [exc=G]", sI_G,  -0.05,  0.0),
        ("J2=+0.05       [GS=G]",  sI_G,  +0.05,  0.0),
    ]:
        _, _, _, p, ch, r, o, lp, h1, h2, _, h3d, _ = sec
        _, v = eigsh(h1 + J2 * h2 + J3d * h3d, k=1, which="SA", tol=1e-11)
        D, Dz = compute_full_su2_dimer_corrs(N, r, o, lp, p, ch, True, 1, v[:, 0], j1)
        ovbs, obond, oori, cana, cref9, cb9 = eval_vbs(N, cI, j1, D, Dz, D24_vbs9)
        _, _, _, _, cref8, cb8 = eval_vbs(N, cI, j1, D, Dz, D24_vbs8)
        sdim = dimer_sf_at_M(cI, j1, D)
        res24[lbl] = (ovbs, cana, cref9, cb8, sdim)
        print(f"    {lbl}: O_VBS={ovbs:+.5f} (bonds={obond}, ori={oori}) | cos_ana={cana:+.4f}, "
              f"cos(-0.4,-0.9)={cref9:+.4f}, cos_bond(-0.4,-0.8)={cb8}")
        print(f"      S_dim: G={sdim['G']:.4f}, M1={sdim['M1']:.4f}, M2={sdim['M2']:.4f}, M3={sdim['M3']:.4f}")

    # Check M2 vs Gamma crossing along (-0.04,0) -> (-0.4,-0.8) & M2.D2.A2 VBS tower gap
    e_m_0 = float(eigsh(H1M - 0.04 * H2M, k=1, which="SA", tol=1e-10, return_eigenvectors=False)[0])
    e_g_0 = float(eigsh(H1G - 0.04 * H2G, k=1, which="SA", tol=1e-10, return_eigenvectors=False)[0])
    e_m_mid = float(eigsh(H1M - 0.184 * H2M - 0.32 * H3dM, k=1, which="SA", tol=1e-10, return_eigenvectors=False)[0])
    e_g_mid = float(eigsh(H1G - 0.184 * H2G - 0.32 * H3dG, k=1, which="SA", tol=1e-10, return_eigenvectors=False)[0])
    _, _, _, _, _, _, _, _, tpI, rpiI, _, reflI = get_cluster_symmetries((2, 0), (0, 4))
    pMA2, chMA2 = build_group_with_mom(tpI, [1 if c[1] % 2 == 0 else -1 for c in cI], [(rpiI, +1), (reflI[0][1], -1)])
    rMA2, oMA2, lpMA2 = build_basis_real(N, N // 2, pMA2, chMA2, True, 1)
    H1_MA2 = make_csr_real(N, rMA2, oMA2, lpMA2, chMA2, True, 1, j1)
    H2_MA2 = make_csr_real(N, rMA2, oMA2, lpMA2, chMA2, True, 1, get_cluster_symmetries((2, 0), (0, 4))[4])
    H3d_MA2 = make_csr_real(N, rMA2, oMA2, lpMA2, chMA2, True, 1, get_cluster_symmetries((2, 0), (0, 4))[6])
    d_tower_16 = float(eigsh(H1_MA2 - 0.16 * H2_MA2 - 0.4 * H3d_MA2, k=1, which="SA", tol=1e-10, return_eigenvectors=False)[0] -
                       eigsh(H1G - 0.16 * H2G - 0.4 * H3dG, k=1, which="SA", tol=1e-10, return_eigenvectors=False)[0])
    d_tower_49 = float(eigsh(H1_MA2 - 0.4 * H2_MA2 - 0.9 * H3d_MA2, k=1, which="SA", tol=1e-10, return_eigenvectors=False)[0] -
                       eigsh(H1G - 0.4 * H2G - 0.9 * H3dG, k=1, which="SA", tol=1e-10, return_eigenvectors=False)[0])
    print(f"  24-I path (-0.04,0)->(-0.4,-0.8): E(M2)-E(G) = {e_m_0-e_g_0:+.5f} @ (-0.04,0) -> {e_m_mid-e_g_mid:+.5f} @ (-0.184,-0.32)")
    print(f"  24-I VBS tower gap Delta(M2.D2.A2): {d_tower_16:.5f} @ (-0.16,-0.4), {d_tower_49:.5f} @ (-0.4,-0.9)")

    assert abs(res24["VBS(-0.4,-0.9) [GS=G]"][0] - 0.04889) < 3e-4 and res24["VBS(-0.4,-0.9) [GS=G]"][1] > 0.945
    assert abs(res24["J2=-0.05       [GS=M2]"][0] - 0.00188) < 3e-4 and abs(res24["J2=-0.05       [GS=M2]"][1] - 0.0265) < 5e-4
    assert res24["VBS(-0.4,-0.9) [GS=G]"][0] / res24["J2=-0.05       [GS=M2]"][0] > 25.0
    assert res24["J2=+0.05       [GS=G]"][0] / res24["J2=-0.05       [GS=M2]"][0] > 15.0
    assert res24["VBS(-0.4,-0.9) [GS=G]"][4]["M2"] > 1.20 and res24["J2=-0.05       [GS=M2]"][4]["M2"] < 0.55
    assert (e_m_0 - e_g_0) < -0.047 and (e_m_mid - e_g_mid) > 0.001 and d_tower_16 > 0.18 and d_tower_49 > 0.23
    print("  [PASS] Check 5 passed.")


# =============================================================================
# CHECK 6: Complete N=27 Analysis — BOTH 27-I (3x3, Pappus) AND 27-II ((3,0),(1,3))
# =============================================================================

def check_6_both_N27_tori():
    print("\n" + "=" * 78)
    print("CHECK 6: Complete N=27 Analysis — 27-I (3x3, Pappus 2x) & 27-II ((3,0),(1,3), 1x)")
    print("=" * 78)

    # --- 6A. 27-I (3x3, minL=3.000): True GS crossing K.D3.A1 <-> Gamma.D6.E2 at J2*=0 vs excited Gamma.D6.A1 ---
    ts = time.perf_counter()
    T1, T2 = (3, 0), (0, 3)
    N, cells, _, j1, j2, j3c, _, _, tp, rpi, c6, refls = get_cluster_symmetries(T1, T2)
    omega = np.exp(2j * np.pi / 3.0)

    # 1) Gamma.D6.E2 (dim = 372,044)
    pE2, cE2 = build_group_with_mom(tp, [1] * len(cells), [(c6, omega)], is_complex=True)
    rE2, oE2, lpE2 = build_basis_complex(N, N // 2, pE2, cE2)
    H1E2 = make_csr_complex(N, rE2, oE2, lpE2, cE2, j1)
    H2E2 = make_csr_complex(N, rE2, oE2, lpE2, cE2, j2)
    H3cE2 = make_csr_complex(N, rE2, oE2, lpE2, cE2, j3c)
    dzE2 = precompute_diag_zz(rE2, j1)

    rng = np.random.default_rng(42)
    v0E2 = rng.standard_normal(len(rE2)) + 1j * rng.standard_normal(len(rE2))
    v0E2 /= np.linalg.norm(v0E2)
    pts_E2 = [-0.05, -0.01, 0.00, +0.01, +0.05]
    eE2, gE2, vE2 = {}, {}, {}
    vc = v0E2
    for J2 in pts_E2:
        k_req = 2 if J2 in (-0.01, 0.00) else 1
        v_in = v0E2 if k_req == 2 else vc
        ev, evec = eigsh(H1E2 + J2 * H2E2, k=k_req, which="SA", v0=v_in, ncv=(28 if k_req == 2 else 20), tol=1e-6)
        ii = np.argsort(ev)
        eE2[J2] = float(ev[ii[0]])
        gE2[J2] = float(ev[ii[1]] - ev[ii[0]]) if k_req == 2 else np.nan
        vE2[J2] = evec[:, ii[0]]
        assert isotropy_defect(vE2[J2], H1E2, dzE2) < 1e-5
        vc = vE2[J2]
    d2E_E2_0 = -(eE2[+0.01] - 2 * eE2[0.00] + eE2[-0.01]) / 0.01 ** 2
    chiF_E2_0 = 2.0 * (1.0 - abs(np.vdot(vE2[-0.01], vE2[+0.01]))) / 0.02 ** 2
    ov_E2_pm = float(abs(np.vdot(vE2[-0.05], vE2[+0.05])))
    ss2_E2_0 = float(np.real(np.vdot(vE2[0.00], H2E2 @ vE2[0.00]))) / (2 * N)
    ss3c_E2_0 = float(np.real(np.vdot(vE2[0.00], H3cE2 @ vE2[0.00]))) / (2 * N)
    H23_E2 = H2E2 + H3cE2
    ev_fm, vv_fm = eigsh(H1E2 - 0.05 * H23_E2, k=1, which="SA", v0=vE2[0.00], ncv=20, tol=1e-6)
    ev_fp, vv_fp = eigsh(H1E2 + 0.05 * H23_E2, k=1, which="SA", v0=vE2[0.00], ncv=20, tol=1e-6)
    eE2_fm05, eE2_fp05 = float(ev_fm[0]), float(ev_fp[0])
    ov_E2_l1 = float(abs(np.vdot(vE2[-0.05], vv_fm[:, 0])))
    ov_E2_fl = float(abs(np.vdot(vv_fm[:, 0], vv_fp[:, 0])))
    ov_E2_l2 = float(abs(np.vdot(vE2[+0.05], vv_fp[:, 0])))
    del H1E2, H2E2, H3cE2, H23_E2, rE2, oE2, vE2; gc.collect()

    # 2) K.D3.A1 (k=(1/3,2/3), C3=+1, Ref(k=0)=+1, dim = 372,044)
    c3 = c6[c6]
    phK = np.array([np.exp(-2j * np.pi * (c[0] / 3.0 + 2.0 * c[1] / 3.0)) for c in cells], dtype=np.complex128)
    pK, cK = build_group_with_mom(tp, phK, [(c3, 1.0), (refls[0][1], 1.0)], is_complex=True)
    rK, oK, lpK = build_basis_complex(N, N // 2, pK, cK)
    H1K = make_csr_complex(N, rK, oK, lpK, cK, j1)
    H2K = make_csr_complex(N, rK, oK, lpK, cK, j2)
    H3cK = make_csr_complex(N, rK, oK, lpK, cK, j3c)
    dzK = precompute_diag_zz(rK, j1)

    v0K = rng.standard_normal(len(rK)) + 1j * rng.standard_normal(len(rK))
    v0K /= np.linalg.norm(v0K)
    eK_m05, vK_m05 = eigsh(H1K - 0.05 * H2K, k=1, which="SA", v0=v0K, ncv=20, tol=1e-6)
    eK_0, vK_0 = eigsh(H1K, k=2, which="SA", v0=v0K, ncv=28, tol=1e-6)
    iiK = np.argsort(eK_0)
    eK_0_val, gK_0 = float(eK_0[iiK[0]]), float(eK_0[iiK[1]] - eK_0[iiK[0]])
    psiK0 = vK_0[:, iiK[0]]
    eK_p05 = float(eigsh(H1K + 0.05 * H2K, k=1, which="SA", v0=psiK0, ncv=20, tol=1e-6, return_eigenvectors=False)[0])
    assert isotropy_defect(vK_m05[:, 0], H1K, dzK) < 1e-5 and isotropy_defect(psiK0, H1K, dzK) < 1e-5
    ss2_K_0 = float(np.real(np.vdot(psiK0, H2K @ psiK0))) / (2 * N)
    ss3c_K_0 = float(np.real(np.vdot(psiK0, H3cK @ psiK0))) / (2 * N)
    eK_fm05 = float(eigsh(H1K - 0.05 * (H2K + H3cK), k=1, which="SA", v0=psiK0, ncv=20, tol=1e-6, return_eigenvectors=False)[0])
    del H1K, H2K, H3cK, rK, oK, vK_0; gc.collect()

    # 3) Excited Gamma.D6.A1 (dim = 186,616 — reported as GS in #12813)
    pA1, cA1 = build_group_with_mom(tp, [1] * len(cells), [(c6, +1), (refls[0][1], +1)])
    rA1, oA1, lpA1 = build_basis_real(N, N // 2, pA1, cA1, False, 1)
    H1A1 = make_csr_real(N, rA1, oA1, lpA1, cA1, False, 1, j1)
    H2A1 = make_csr_real(N, rA1, oA1, lpA1, cA1, False, 1, j2)
    eA1_0 = float(eigsh(H1A1, k=1, which="SA", tol=1e-8, return_eigenvectors=False)[0])
    eA1_m, vA1_m = eigsh(H1A1 - 0.05 * H2A1, k=1, which="SA", tol=1e-8)
    eA1_p, vA1_p = eigsh(H1A1 + 0.05 * H2A1, k=1, which="SA", tol=1e-8)
    ov_A1_pm = abs(float(np.dot(vA1_m[:, 0], vA1_p[:, 0])))
    del H1A1, H2A1, rA1, oA1; gc.collect()

    print(f"  27-I (3x3, minL=3.000, {time.perf_counter()-ts:.1f}s):")
    print(f"    Pappus exact deg @ J2=0: E(G.E2)={eE2[0.00]:+.6f} == E(K.A1)={eK_0_val:+.6f}, gap={gE2[0.00]:.5f} == {gK_0:.5f}")
    print(f"    Pappus exact flat-band deg: Jf=-0.05 ({eE2_fm05:+.6f}=={eK_fm05:+.6f}), G.E2 Jf=+0.05 ({eE2_fp05:+.6f})")
    print(f"    Pappus exact J2<->J3c swap @ 0: G.E2 (<SS>2={ss2_E2_0:+.4f}, <SS>3c={ss3c_E2_0:+.4f}) vs K.A1 (<SS>2={ss2_K_0:+.4f}, <SS>3c={ss3c_K_0:+.4f})")
    print(f"    Exact global crossing @ J2*=0: J2=-0.05 K.A1={eK_m05[0]:+.6f} < G.E2={eE2[-0.05]:+.6f}; J2=+0.05 G.E2={eE2[+0.05]:+.6f} < K.A1={eK_p05:+.6f}")
    print(f"    Intra-G.E2 crossover: gap(-0.01)={gE2[-0.01]:.5f}, -d2E(0)={d2E_E2_0:.2f} ({d2E_E2_0/N:.2f}/N), chiF(0)={chiF_E2_0:.1f} ({chiF_E2_0/N:.1f}/N), |<-0.05|+0.05>|={ov_E2_pm:.4f}, detour=({ov_E2_l1:.4f}, {ov_E2_fl:.4f}, {ov_E2_l2:.4f})")
    print(f"    Excited G.A1 (old #12813): E(-0.05)={eA1_m[0]:+.6f}, E(0)={eA1_0:+.6f} (+{eA1_0-eE2[0.00]:.5f} above GS), E(+0.05)={eA1_p[0]:+.6f}, |<-0.05|+0.05>|={ov_A1_pm:.4f}")
    assert abs(eE2[0.00] - eK_0_val) < 1e-7 and abs(gE2[0.00] - gK_0) < 1e-5
    assert abs(eE2_fm05 - eK_fm05) < 1e-7
    assert abs(ss2_E2_0 - ss3c_K_0) < 1e-5 and abs(ss3c_E2_0 - ss2_K_0) < 1e-5
    assert eK_m05[0] < eE2[-0.05] - 0.14 and eE2[+0.05] < eK_p05 - 0.14
    assert abs(ov_E2_pm - 0.5078) < 5e-4 and abs(ov_A1_pm - 0.8633) < 5e-4

    # --- 6B. 27-II ((3,0),(1,3), minL=2.646, |Aut(J1)|=|Cryst|=18): Sharp Intra-Sector Avoided Crossing ---
    ts2 = time.perf_counter()
    T1b, T2b = (3, 0), (1, 3)
    Nb, cells_b, _, j1_b, j2_b, j3c_b, _, _, tp_b, rpi_b, _, _ = get_cluster_symmetries(T1b, T2b)
    p2b, c2b = build_group_with_mom(tp_b, [1] * len(cells_b), [(rpi_b, +1)])
    r2b, o2b, lp2b = build_basis_real(Nb, Nb // 2, p2b, c2b, False, 1)
    H1_b = make_csr_real(Nb, r2b, o2b, lp2b, c2b, False, 1, j1_b)
    H2_b = make_csr_real(Nb, r2b, o2b, lp2b, c2b, False, 1, j2_b)
    H3c_b = make_csr_real(Nb, r2b, o2b, lp2b, c2b, False, 1, j3c_b)
    dz_b = precompute_diag_zz(r2b, j1_b)
    t_bld = time.perf_counter() - ts2
    print(f"\n  27-II ((3,0),(1,3), minL=2.646, Gamma.C2.A dim={len(r2b)}, built H1,H2,H3c in {t_bld:.1f}s):")

    v0b = rng.standard_normal(len(r2b)); v0b /= np.linalg.norm(v0b)
    pts_b = [-0.05, -0.02, -0.01, 0.00, +0.05]
    eb, gb, vb = {}, {}, {}
    vc = v0b
    for J2 in pts_b:
        k_req = 2 if J2 == -0.01 else 1
        v_in = v0b if k_req == 2 else vc
        ev, evec = eigsh(H1_b + J2 * H2_b, k=k_req, which="SA", v0=v_in, ncv=(35 if k_req == 2 else 20), tol=1e-6)
        ii = np.argsort(ev)
        eb[J2] = float(ev[ii[0]])
        gb[J2] = float(ev[ii[1]] - ev[ii[0]]) if k_req == 2 else np.nan
        vb[J2] = evec[:, ii[0]]
        iso0 = isotropy_defect(vb[J2], H1_b, dz_b)
        assert iso0 < 1e-5
        ss2 = float(vb[J2] @ (H2_b @ vb[J2])) / (2 * Nb)
        ss3c = float(vb[J2] @ (H3c_b @ vb[J2])) / (2 * Nb)
        g_str = f" gap={gb[J2]:.5f}" if k_req == 2 else ""
        print(f"    J2={J2:+5.2f}: E0={eb[J2]:+.6f} ({eb[J2]/Nb:+.6f}/N){g_str} [S=1/2, iso={iso0:.1e}] <SS>2={ss2:+.4f} <SS>3c={ss3c:+.4f} (sum={ss2+ss3c:+.4f})")
        vc = vb[J2]

    d2E_b = -(eb[0.00] - 2 * eb[-0.01] + eb[-0.02]) / 0.01 ** 2
    chiF_b = 2.0 * (1.0 - abs(float(vb[-0.02] @ vb[0.00]))) / 0.02 ** 2
    ov_b_pm = abs(float(vb[-0.05] @ vb[+0.05]))
    ov_b_m0 = abs(float(vb[-0.05] @ vb[0.00]))
    ov_b_0p = abs(float(vb[0.00] @ vb[+0.05]))

    # Flat-band line J2 = J3c = J on 27-II (k=1 warm-started from J2=0)
    H23_b = H2_b + H3c_b
    del H2_b, H3c_b; gc.collect()
    ef_b, vf_b = {}, {}
    for Jf in (-0.05, +0.05):
        ev, evec = eigsh(H1_b + Jf * H23_b, k=1, which="SA", v0=vb[0.00], ncv=20, tol=1e-6)
        ef_b[Jf] = float(ev[0]); vf_b[Jf] = evec[:, 0]
        assert isotropy_defect(vf_b[Jf], H1_b, dz_b) < 1e-5
    d2Ef_b = -(ef_b[+0.05] - 2 * eb[0.00] + ef_b[-0.05]) / 0.05 ** 2
    ov_b_flat = abs(float(vf_b[-0.05] @ vf_b[+0.05]))
    ov_b_leg1 = abs(float(vb[-0.05] @ vf_b[-0.05]))
    ov_b_leg2 = abs(float(vb[+0.05] @ vf_b[+0.05]))

    print(f"    27-II avoided crossing @ J2=-0.01: gap_min={gb[-0.01]:.5f}, -d2E/dJ2={d2E_b:.2f} ({d2E_b/Nb:.2f}/N), chiF={chiF_b:.1f} ({chiF_b/Nb:.1f}/N)")
    print(f"    27-II overlaps: |<-0.05|+0.05>|={ov_b_pm:.4f}, |<-0.05|0>|={ov_b_m0:.4f}, |<0|+0.05>|={ov_b_0p:.4f}")
    print(f"    27-II flat-band: -d2E/dJ2(0)={d2Ef_b:.2f} ({d2E_b/d2Ef_b:.1f}x drop), detour=({ov_b_leg1:.4f}, {ov_b_flat:.4f}, {ov_b_leg2:.4f}) [{time.perf_counter()-ts2:.1f}s]")

    assert abs(gb[-0.01] - 0.00830) < 2e-4 and abs(d2E_b - 162.41) < 1.0 and abs(chiF_b - 3018.8) < 20.0
    assert abs(ov_b_pm - 0.0784) < 5e-4
    assert abs(d2Ef_b - 5.50) < 0.2 and ov_b_flat > 0.980 and ov_b_leg1 < 0.21 and ov_b_leg2 > 0.89
    print("  [PASS] Check 6 passed.")


if __name__ == "__main__":
    check_1_taxonomy_automorphisms_N12()
    check_2_dirac_holonomy_shells()
    check_3_N18_and_N21()
    sI_G, sI_M2 = check_4_all_N24_tori()
    check_5_diamond_vbs_commensurate(sI_G, sI_M2)
    check_6_both_N27_tori()
    wall_t = time.perf_counter() - T_START
    cpu_t = time.process_time() - C_START
    print("\n" + "=" * 78)
    print(f"ALL 6 VERIFICATION SUITES PASSED! Wall: {wall_t:.2f}s | Single-thread CPU: {cpu_t:.2f}s")
    print("=" * 78)
    sys.exit(0)
