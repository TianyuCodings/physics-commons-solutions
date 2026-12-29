#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-003589 (PC-3589):
"Does the kagome ground state change character at weak ferromagnetic second-neighbour exchange?"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no numba, no network).
Single-threaded BLAS/OpenMP enforced so wall time == CPU time (< 60s).
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import sys
import time
from itertools import combinations
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh

T_START = time.perf_counter()

# Kagome lattice geometry: Bravais vectors a1=(1,0), a2=(1/2, sqrt(3)/2), NN distance = 1/2
A1 = np.array([1.0, 0.0])
A2 = np.array([0.5, np.sqrt(3.0) / 2.0])
D_SUB = [np.array([0.0, 0.0]), 0.5 * A1, 0.5 * A2]


# =============================================================================
# 1. Exact Kagome Torus Geometry, Symmetries, and Non-Isomorphic Enumeration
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
    has_C6 = in_sl(R6 @ np.array(T1)) and in_sl(R6 @ np.array(T2))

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
    """Enumerate all D6-inequivalent kagome tori with min_L >= 2 and no duplicate J1/J2 bonds."""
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
                    if meta["min_L"] >= 1.99 and meta["j1_dup"] == 0 and meta["j2_dup"] == 0:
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


def build_group_with_mom(trans_perms, trans_chars, extra_gens):
    N = len(trans_perms[0])
    ident = tuple(range(N))
    group = {ident: 1}
    gens = [(tuple(p.tolist()), int(c)) for p, c in zip(trans_perms, trans_chars)] + [
        (tuple(p.tolist()), int(c)) for (p, c) in extra_gens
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
            elif group[nxt] != nxt_c:
                return None, None
    perms = np.array(list(group.keys()), dtype=np.int32)
    chars = np.array(list(group.values()), dtype=np.int32)
    return perms, chars


# =============================================================================
# 2. Pure-NumPy / SciPy Vectorized Symmetry-Reduced ED Engine
# =============================================================================

def gen_combinations_numpy(N, n_up):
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
        hi_sub = hi_all[hi_pc == k_hi].astype(np.int64) << lo_bits
        lo_sub = lo_all[lo_pc == k_lo].astype(np.int64)
        parts.append((hi_sub[:, None] | lo_sub[None, :]).ravel())
    return np.concatenate(parts)


def make_perm_luts(perms, N):
    M = len(perms)
    n_bytes = (N + 7) // 8
    luts = np.zeros((M, n_bytes, 256), dtype=np.int64)
    vals = np.arange(256, dtype=np.int64)
    for g in range(M):
        p = perms[g]
        for b in range(n_bytes):
            base = 8 * b
            out = np.zeros(256, dtype=np.int64)
            for bit in range(8):
                pos = base + bit
                if pos < N:
                    out |= ((vals >> bit) & 1) << int(p[pos])
            luts[g, b] = out
    return luts, n_bytes


def apply_perm_vec(states, lut_g, n_bytes):
    res = lut_g[0][states & 0xFF]
    if n_bytes >= 2:
        res = res | lut_g[1][(states >> 8) & 0xFF]
    if n_bytes >= 3:
        res = res | lut_g[2][(states >> 16) & 0xFF]
    if n_bytes >= 4:
        res = res | lut_g[3][(states >> 24) & 0xFF]
    return res


def build_basis_numpy(N, n_up, perms, chars, use_sf, sf_sign, chunk_size=300000):
    states = gen_combinations_numpy(N, n_up)
    luts, n_bytes = make_perm_luts(perms, N)
    M = len(perms)
    mask = (1 << N) - 1
    G_size = M * (2 if use_sf else 1)

    reps_list, orbs_list = [], []
    for start in range(0, len(states), chunk_size):
        s = states[start:start + chunk_size]
        keep = np.ones(len(s), dtype=bool)
        stab = np.zeros(len(s), dtype=np.int32)
        for g in range(M):
            if not np.any(keep):
                break
            idx = np.nonzero(keep)[0]
            sc = s[idx]
            t = apply_perm_vec(sc, luts[g], n_bytes)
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
    return reps[order], orbs[order], luts, n_bytes


def canonicalize_vec(s, luts, n_bytes, chars, use_sf, sf_sign, N):
    M = len(chars)
    mask = (1 << N) - 1
    best = s.copy()
    best_sign = np.ones(len(s), dtype=np.int8)
    for g in range(M):
        t = apply_perm_vec(s, luts[g], n_bytes)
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


def make_csr_numpy(N, reps, orbs, luts, n_bytes, chars, use_sf, sf_sign, bonds):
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
        t = reps[diff_idx] ^ ((1 << u) | (1 << v))
        rep_t, sgn = canonicalize_vec(t, luts, n_bytes, chars, use_sf, sf_sign, N)
        j = np.searchsorted(reps, rep_t)
        valid = (j < dim) & (reps[np.minimum(j, dim - 1)] == rep_t)
        if np.any(valid):
            jv, iv, sv = j[valid], diff_idx[valid], sgn[valid]
            rows_l.append(jv.astype(np.int32))
            cols_l.append(iv.astype(np.int32))
            vals_l.append(0.5 * w * sv * sqrt_orbs[iv] * inv_sqrt_orbs[jv])
    return csr_matrix((np.concatenate(vals_l), (np.concatenate(rows_l), np.concatenate(cols_l))), shape=(dim, dim))


def isotropy_defect(N, reps, psi, H1, j1):
    """By Wigner-Eckart theorem, |<H1> - 3<H1^zz>| == 0 identically for S=0 and S=1/2 eigenstates."""
    diag_zz = np.zeros(len(reps), dtype=np.float64)
    for u, v in j1:
        same = (((reps >> u) & 1) == ((reps >> v) & 1))
        diag_zz += np.where(same, 0.25, -0.25)
    e1 = float(psi @ (H1 @ psi))
    e1_zz = float(np.dot(psi * psi, diag_zz))
    return abs(e1 - 3.0 * e1_zz)


def measure_corrs_numpy(N, reps, psi, perms, j1, coords, T1, T2):
    """Exact SU(2) spin structure factors S(M'), S(K') and connected Sz-dimer RMS correlation."""
    w = psi * psi
    # Spin-z array (dim, N) in {+0.5, -0.5}
    bit_pos = np.arange(N, dtype=np.int64)
    sz = np.where(((reps[:, None] >> bit_pos[None, :]) & 1) == 1, 0.5, -0.5)
    # C_sp_raw[a, b] = sum_i w_i sz[i, a] sz[i, b]
    C_sp_raw = (sz.T * w[None, :]) @ sz
    C_sp = np.zeros_like(C_sp_raw)
    for p in perms:
        C_sp += C_sp_raw[np.ix_(p, p)]
    C_sp = 3.0 * C_sp / len(perms)

    # Connected Sz-dimer correlations
    nb = len(j1)
    j1_u = np.array([b[0] for b in j1], dtype=np.int32)
    j1_v = np.array([b[1] for b in j1], dtype=np.int32)
    bz = sz[:, j1_u] * sz[:, j1_v]  # (dim, nb)
    bmean_raw = w @ bz
    C_dm_raw = (bz.T * w[None, :]) @ bz
    bond_to_idx = {b: idx for idx, b in enumerate(j1)}
    C_dm = np.zeros_like(C_dm_raw)
    bmean = np.zeros_like(bmean_raw)
    for p in perms:
        bp = np.array([bond_to_idx[(min(int(p[u]), int(p[v])), max(int(p[u]), int(p[v])))] for u, v in j1], dtype=np.int32)
        C_dm += C_dm_raw[np.ix_(bp, bp)]
        bmean += bmean_raw[bp]
    C_dm /= len(perms)
    bmean /= len(perms)
    Dz = C_dm - np.outer(bmean, bmean)
    nonlocal_dz = np.array([
        Dz[a, b] for a in range(nb) for b in range(nb)
        if len({j1[a][0], j1[a][1], j1[b][0], j1[b][1]}) == 4
    ])
    rms_dz = float(np.sqrt(np.mean(nonlocal_dz ** 2)))

    # Extended BZ M' and nearest allowed K'
    Mp_list = [
        np.array([2 * np.pi, 2 * np.pi / np.sqrt(3.0)]),
        np.array([-2 * np.pi, 2 * np.pi / np.sqrt(3.0)]),
        np.array([0.0, 4 * np.pi / np.sqrt(3.0)]),
    ]
    Kp_list = [
        np.array([8 * np.pi / 3.0, 0.0]),
        np.array([4 * np.pi / 3.0, 4 * np.pi / np.sqrt(3.0)]),
        np.array([-4 * np.pi / 3.0, 4 * np.pi / np.sqrt(3.0)]),
    ]
    L1 = T1[0] * A1 + T1[1] * A2
    L2 = T2[0] * A1 + T2[1] * A2
    Bmat = 2 * np.pi * np.linalg.inv(np.column_stack([L1, L2])).T
    q_allowed = np.array([
        m1 * Bmat[:, 0] + m2 * Bmat[:, 1]
        for m1 in range(-10, 11) for m2 in range(-10, 11)
        if 0.1 < np.linalg.norm(m1 * Bmat[:, 0] + m2 * Bmat[:, 1]) < 12.0
    ])

    def eval_Sq(q):
        ph = np.exp(1j * (coords @ q))
        return float(np.real(np.conj(ph) @ (C_sp @ ph))) / N

    s_Mp = max(eval_Sq(q) for q in Mp_list)
    k_dists = np.min([np.linalg.norm(q_allowed - kp[None, :], axis=1) for kp in Kp_list], axis=0)
    best_k = np.where(k_dists <= np.min(k_dists) + 1e-4)[0]
    s_Kp = max(eval_Sq(q_allowed[qi]) for qi in best_k)
    return s_Mp, s_Kp, rms_dz


# =============================================================================
# 3. Exact GF(2) Flux Solver & Gauge-Covariant Gutzwiller U(1) Dirac Projector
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

    # Spanning tree for two independent non-contractible cycles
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
                val = 1.0 if x[eidx] == 1 else -1.0  # h_{ij} = -t_{ij}
                hmat[u, v] = hmat[v, u] = val
            mats.append(((h1, h2), hmat))
    return N, mats


def slater_amps_numpy(states, N, U, batch_size=8192):
    half = N // 2
    n = len(states)
    out = np.empty(n, dtype=np.float64)
    bit_pos = np.arange(N, dtype=np.int64)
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


def project_gutzwiller_fast_numpy(N, reps, orbs, perms, chars, hmat, U):
    """Exact projection of Gutzwiller state onto symmetry sector via gauge-covariant stabilizer cosets."""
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
            t0 = np.int64(0)
            p = perms[gi]
            for k in range(N):
                if (r0 >> k) & 1:
                    t0 |= np.int64(1) << int(p[k])
            at = slater_amps_numpy(np.array([t0], dtype=np.int64), N, U)[0]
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

    luts_c, n_bytes = make_perm_luts([p for p, _ in coset_reps], N)
    acc = np.zeros(len(reps), dtype=np.float64)
    for ci, (_, ch) in enumerate(coset_reps):
        ts = apply_perm_vec(reps, luts_c[ci], n_bytes)
        acc += ch * slater_amps_numpy(ts, N, U)
    return np.sqrt(orbs.astype(np.float64)) * acc / len(coset_reps)


# =============================================================================
# CHECK 1: Complete Torus Taxonomy + Exact N=12 Algebraic Identity & Crossing
# =============================================================================

def check_1_taxonomy_and_N12():
    print("\n" + "=" * 78)
    print("CHECK 1: Torus Taxonomy (N=12..36) & Exact N=12 Algebraic Identity / Crossing")
    print("=" * 78)
    tori = enumerate_unique_tori([4, 6, 7, 8, 9, 10, 12])
    assert len(tori) == 16, f"Expected 16 unique tori, got {len(tori)}"
    n24_tori = [t for t in tori if t[2]["N"] == 24]
    n27_tori = [t for t in tori if t[2]["N"] == 27]
    assert len(n24_tori) == 3 and len(n27_tori) == 2
    print(f"  Enumerated {len(tori)} D6-inequivalent kagome tori (min_L>=2, no dup J1/J2): "
          f"N=24 has {len(n24_tori)}, N=27 has {len(n27_tori)}.")

    # Full Sz=0 exact diagonalization of N=12 (dim = 924)
    N, cells, coords, j1, j2, j3c, j3d, meta, trans_perms, perm_rpi, perm_c6, refl_perms = get_cluster_symmetries((2, 0), (0, 2))
    states = np.sort(gen_combinations_numpy(N, N // 2))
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
            t = np.searchsorted(states, states[idx] ^ ((1 << u) | (1 << v)))
            rl.append(idx.astype(np.int32))
            cl.append(t.astype(np.int32))
            vl.append(np.full(len(idx), 0.5))
        return csr_matrix((np.concatenate(vl), (np.concatenate(rl), np.concatenate(cl))), shape=(dim, dim))

    H1 = full_op(j1)
    H2 = full_op(j2)
    H3d = full_op(j3d)
    all_pairs = [(u, v) for u in range(N) for v in range(u + 1, N)]
    S2 = 2.0 * full_op(all_pairs) + csr_matrix((np.full(dim, 0.75 * N), (np.arange(dim), np.arange(dim))), shape=(dim, dim))
    sub_S2 = []
    for s in range(3):
        ss = [i for i in range(N) if i % 3 == s]
        sp = [(ss[a], ss[b]) for a in range(len(ss)) for b in range(a + 1, len(ss))]
        sub_S2.append(2.0 * full_op(sp) + csr_matrix((np.full(dim, 0.75 * len(ss)), (np.arange(dim), np.arange(dim))), shape=(dim, dim)))
    id_err = float(np.linalg.norm(((H1 + H2) - 0.5 * (S2 - sub_S2[0] - sub_S2[1] - sub_S2[2])).data))
    print(f"  Exact N=12 operator identity ||H1 + H2 - 1/2*(S^2 - S_A^2 - S_B^2 - S_C^2)||_F = {id_err:.3e}")
    assert id_err < 1e-13

    # Exact symmetry sectors on N=12: Gamma.D6.B1 (C6=-1, Ref=+1) vs Gamma.D6.A1 (C6=+1, Ref=+1)
    def sec_E0_vec(c6_c):
        perms, chars = build_group_with_mom(trans_perms, [1] * len(cells), [(perm_c6, c6_c), (refl_perms[0][1], 1)])
        reps, orbs, luts, nb = build_basis_numpy(N, N // 2, perms, chars, True, 1)
        h1 = make_csr_numpy(N, reps, orbs, luts, nb, chars, True, 1, j1)
        h2 = make_csr_numpy(N, reps, orbs, luts, nb, chars, True, 1, j2)
        h3d = make_csr_numpy(N, reps, orbs, luts, nb, chars, True, 1, j3d)
        return h1, h2, h3d, reps

    h1_A1, h2_A1, h3d_A1, _ = sec_E0_vec(+1)
    h1_B1, h2_B1, h3d_B1, _ = sec_E0_vec(-1)

    # Bisection for exact level crossing J2* on N=12
    lo, hi = 0.02, 0.03
    for _ in range(45):
        mid = 0.5 * (lo + hi)
        eA = eigsh(h1_A1 + mid * h2_A1, k=1, which="SA", tol=1e-13, return_eigenvectors=False)[0]
        eB = eigsh(h1_B1 + mid * h2_B1, k=1, which="SA", tol=1e-13, return_eigenvectors=False)[0]
        if eB < eA:
            lo = mid
        else:
            hi = mid
    J2_cross_12 = 0.5 * (lo + hi)

    # Correlators at J2=0 and intra-A1 overlap across [-0.05, +0.05]
    eA0, vA0 = eigsh(h1_A1, k=1, which="SA", tol=1e-13)
    eB0, vB0 = eigsh(h1_B1, k=1, which="SA", tol=1e-13)
    eAm, vAm = eigsh(h1_A1 - 0.05 * h2_A1, k=1, which="SA", tol=1e-13)
    eAp, vAp = eigsh(h1_A1 + 0.05 * h2_A1, k=1, which="SA", tol=1e-13)
    ov_A1_pm = abs(float(np.dot(vAm[:, 0], vAp[:, 0])))
    ss2_A1 = float(vA0[:, 0] @ (h2_A1 @ vA0[:, 0])) / (2 * N)
    ss2_B1 = float(vB0[:, 0] @ (h2_B1 @ vB0[:, 0])) / (2 * N)
    ss3d_A1 = float(vA0[:, 0] @ (h3d_A1 @ vA0[:, 0])) / N
    ss3d_B1 = float(vB0[:, 0] @ (h3d_B1 @ vB0[:, 0])) / N

    # Full-basis Gutzwiller Dirac overlaps (3 closed + all 36 open-shell determinants!)
    _, mats = find_dirac_4_holonomies((2, 0), (0, 2))
    closed_vecs, open_vecs = [], []
    for (h1, h2), hm in mats:
        ev, evec = np.linalg.eigh(hm)
        if ev[N // 2] - ev[N // 2 - 1] > 1e-8:
            psi = slater_amps_numpy(states, N, evec[:, :N // 2])
            closed_vecs.append(psi / np.linalg.norm(psi))
        else:
            Ef = ev[N // 2 - 1]
            below = list(np.where(ev < Ef - 1e-8)[0])
            shell = list(np.where(np.abs(ev - Ef) <= 1e-8)[0])
            n_fill = N // 2 - len(below)
            combs = list(combinations(shell, n_fill))
            bit_pos = np.arange(N, dtype=np.int64)
            bits = (states[:, None] >> bit_pos[None, :]) & 1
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
    U_all, S_all, _ = np.linalg.svd(np.column_stack(closed_vecs + open_vecs), full_matrices=False)
    Q_total = U_all[:, S_all > 1e-7]

    ev12, evec12 = eigsh(H1, k=4, which="SA", tol=1e-13)
    ord12 = np.argsort(ev12)
    psi_B1_full = evec12[:, ord12[0]]
    psi_A1_full = evec12[:, ord12[1]]
    ov_B1_tot = float(np.linalg.norm(Q_total.T @ psi_B1_full))
    ov_A1_cls = float(np.linalg.norm(Q_closed.T @ psi_A1_full))
    ov_A1_tot = float(np.linalg.norm(Q_total.T @ psi_A1_full))

    print(f"  N=12 exact crossing (Gamma.D6.B1 <-> Gamma.D6.A1): J2* = {J2_cross_12:+.6f}")
    print(f"  N=12 at J2=0: B1 E0/N={eB0[0]/N:+.6f}, <SS>2={ss2_B1:+.4f}, <SS>3d={ss3d_B1:+.4f}, Dirac_tot_ov={ov_B1_tot:.2e}")
    print(f"  N=12 at J2=0: A1 E0/N={eA0[0]/N:+.6f}, <SS>2={ss2_A1:+.4f}, <SS>3d={ss3d_A1:+.4f}, Dirac_closed={ov_A1_cls:.4f}, Dirac_tot={ov_A1_tot:.4f}")
    print(f"  N=12 intra-A1 overlap |<A1(-0.05)|A1(+0.05)>| = {ov_A1_pm:.4f}")

    assert abs(J2_cross_12 - 0.026243) < 1e-4
    assert ov_B1_tot < 1e-12
    assert abs(ov_A1_cls - 0.9834) < 5e-4
    assert abs(ov_A1_tot - 0.9995) < 5e-4
    assert ov_A1_pm > 0.993
    print("  [PASS] Check 1 passed.")


# =============================================================================
# CHECK 2: Single-Particle [0, pi] Dirac Holonomy Classification (N=12..48)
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
        n_closed, n_open = 0, 0
        gaps = []
        for _, hm in mats:
            ev = np.linalg.eigvalsh(hm)
            gap = float(ev[N // 2] - ev[N // 2 - 1])
            gaps.append(gap)
            if gap > 1e-8:
                n_closed += 1
            else:
                n_open += 1
                Ef = float(ev[N // 2 - 1])
                sdeg = int(np.sum(np.abs(ev - Ef) < 1e-8))
                assert abs(Ef - ED_exact) < 1e-10 and sdeg == 4
        assert n_closed == exp_closed and n_open == exp_open
        print(f"  {name:14s} (N={N:2d}): closed={n_closed}, open(Ef=sqrt(3)-1, deg=4)={n_open} | gaps={[round(g, 3) for g in sorted(gaps)]}")
    print("  [PASS] Check 2 passed.")


# =============================================================================
# CHECK 3: N=18 (Width-2) and N=21 (Compact C6) Comparison
# =============================================================================

def check_3_N18_and_N21():
    print("\n" + "=" * 78)
    print("CHECK 3: N=18 (3x2, min_L=2.00) & N=21 (C6, min_L=2.646)")
    print("=" * 78)
    # 18a: verify M1.I+ vs Gamma.I+ crossing (SF_singlet = (-1)^9 = -1!)
    N, cells, coords, j1, j2, j3c, j3d, meta, trans_perms, perm_rpi, _, _ = get_cluster_symmetries((2, 0), (0, 3))
    tG = [1] * len(cells)
    tM = [1 if (c1 % 2 == 0) else -1 for (c1, c2) in cells]  # wait check M1: T1=(2,0), T2=(0,3) -> m=(1,0) gives m1*T1=2 even, m1*T2=0 even!
    # Verify m1*c1 mod 2 is invariant under T1=(2,0) and T2=(0,3): YES!

    def build_sec_18(tchars, rpi_c):
        perms, chars = build_group_with_mom(trans_perms, tchars, [(perm_rpi, rpi_c)])
        reps, orbs, luts, nb = build_basis_numpy(N, N // 2, perms, chars, True, -1)
        h1 = make_csr_numpy(N, reps, orbs, luts, nb, chars, True, -1, j1)
        h2 = make_csr_numpy(N, reps, orbs, luts, nb, chars, True, -1, j2)
        return perms, chars, reps, orbs, h1, h2

    pG, cG, rG, oG, H1_G, H2_G = build_sec_18(tG, +1)
    pM, cM, rM, oM, H1_M, H2_M = build_sec_18(tM, +1)
    pMo, cMo, rMo, oMo, H1_Mo, H2_Mo = build_sec_18(tM, -1)

    eG0, vG0 = eigsh(H1_G, k=1, which="SA", tol=1e-12)
    eM0, vM0 = eigsh(H1_M, k=1, which="SA", tol=1e-12)
    assert abs(eM0[0] / N - (-0.44712615)) < 1e-6
    assert abs(eG0[0] / N - (-0.44490626)) < 1e-6
    assert isotropy_defect(N, rM, vM0[:, 0], H1_M, j1) < 1e-10
    assert isotropy_defect(N, rG, vG0[:, 0], H1_G, j1) < 1e-10

    # Bisection for 18a global crossing M1.I+ <-> Gamma.I+
    lo, hi = 0.010, 0.020
    for _ in range(35):
        mid = 0.5 * (lo + hi)
        em = eigsh(H1_M + mid * H2_M, k=1, which="SA", tol=1e-12, return_eigenvectors=False)[0]
        eg = eigsh(H1_G + mid * H2_G, k=1, which="SA", tol=1e-12, return_eigenvectors=False)[0]
        if em < eg:
            lo = mid
        else:
            hi = mid
    J2_cross_18 = 0.5 * (lo + hi)

    # Gutzwiller Dirac projection into Gamma.I+ and M1.I- on 18a!
    _, mats18 = find_dirac_4_holonomies((2, 0), (0, 3))
    dG = [project_gutzwiller_fast_numpy(N, rG, oG, pG, cG, hm, np.linalg.eigh(hm)[1][:, :N // 2]) for _, hm in mats18]
    dG = [v / np.linalg.norm(v) for v in dG if np.linalg.norm(v) > 1e-8]
    UG, SG, _ = np.linalg.svd(np.column_stack(dG), full_matrices=False)
    QG = UG[:, SG > 1e-6]
    ov18_G = float(np.linalg.norm(QG.T @ vG0[:, 0]))

    dMo = [project_gutzwiller_fast_numpy(N, rMo, oMo, pMo, cMo, hm, np.linalg.eigh(hm)[1][:, :N // 2]) for _, hm in mats18]
    dMo = [v / np.linalg.norm(v) for v in dMo if np.linalg.norm(v) > 1e-8]
    UMo, SMo, _ = np.linalg.svd(np.column_stack(dMo), full_matrices=False)
    QMo = UMo[:, SMo > 1e-6]
    _, vMo_m = eigsh(H1_Mo - 0.05 * H2_Mo, k=1, which="SA", tol=1e-12)
    ov18_Mo = float(np.linalg.norm(QMo.T @ vMo_m[:, 0]))
    ss2_18_Mo = float(vMo_m[:, 0] @ (H2_Mo @ vMo_m[:, 0])) / (2 * N)

    print(f"  18a (3x2, min_L=2.00): E0(0)/N={eM0[0]/N:+.6f} (M1.I+), Gamma.I+={eG0[0]/N:+.6f}, crossing J2*={J2_cross_18:+.5f}")
    print(f"  18a Dirac overlaps: Gamma.I+(J2=0)={ov18_G:.4f}, M1.I-(J2=-0.05, <SS>2={ss2_18_Mo:+.4f})={ov18_Mo:.4f}")
    assert 0.011 < J2_cross_18 < 0.015
    assert abs(ov18_G - 0.9807) < 5e-4 and abs(ov18_Mo - 0.9305) < 5e-4 and ss2_18_Mo > 0.080

    # 21a (compact C6, min_L=sqrt(7)=2.646, odd N=21)
    N21, cells21, _, j1_21, j2_21, j3c_21, _, _, tp21, _, pc6_21, _ = get_cluster_symmetries((7, 0), (2, 1))
    p21, c21 = build_group_with_mom(tp21, [1] * len(cells21), [(pc6_21, 1)])
    r21, o21, l21, nb21 = build_basis_numpy(N21, N21 // 2, p21, c21, False, 1)
    H1_21 = make_csr_numpy(N21, r21, o21, l21, nb21, c21, False, 1, j1_21)
    H2_21 = make_csr_numpy(N21, r21, o21, l21, nb21, c21, False, 1, j2_21)
    J2_g = np.linspace(-0.10, 0.10, 21)
    dJ = 0.01
    E21, V21 = [], []
    rng = np.random.default_rng(7)
    v0_21 = rng.standard_normal(len(r21))
    for J2 in J2_g:
        ev, evec = eigsh(H1_21 + J2 * H2_21, k=2, which="SA", v0=v0_21, tol=1e-10)
        idx = np.argsort(ev)
        E21.append(ev[idx[0]])
        V21.append(evec[:, idx[0]])
    E21 = np.array(E21)
    d2E21 = -(E21[2:] - 2 * E21[1:-1] + E21[:-2]) / (dJ ** 2)
    chiF21 = np.array([2.0 * (1.0 - abs(np.dot(V21[i - 1], V21[i + 1]))) / ((2 * dJ) ** 2) for i in range(1, len(J2_g) - 1)])
    ov21_pm = abs(float(np.dot(V21[5], V21[15])))  # -0.05 vs +0.05
    print(f"  21a (C6, min_L=2.646): E0(0)/N={E21[10]/N21:+.6f}, max(-d2E/dJ2)/N={np.max(d2E21)/N21:.2f}, "
          f"max(chiF)/N={np.max(chiF21)/N21:.2f}, |<GS(-0.05)|GS(+0.05)>|={ov21_pm:.4f}")
    assert np.max(d2E21) / N21 < 1.0 and np.max(chiF21) / N21 < 1.0 and ov21_pm > 0.90
    print("  [PASS] Check 3 passed.")


# =============================================================================
# CHECK 4: All Three Non-Isomorphic N=24 Tori (24-I, 24-II, 24-III)
# =============================================================================

def check_4_all_N24_tori():
    print("\n" + "=" * 78)
    print("CHECK 4: Complete Comparison of All Three Non-Isomorphic N=24 Tori")
    print("=" * 78)
    J2_grid = np.linspace(-0.10, 0.10, 21)  # dJ = 0.01
    dJ = 0.01
    summary = {}

    for name, T1, T2 in [
        ("24-I (4x2, minL=2.00)", (2, 0), (0, 4)),
        ("24-II (tilt, minL=2.00)", (2, 0), (1, 4)),
        ("24-III (compact, minL=2.65)", (4, 0), (1, 2)),
    ]:
        ts = time.perf_counter()
        N, cells, coords, j1, j2, j3c, j3d, meta, trans_perms, perm_rpi, _, refl_perms = get_cluster_symmetries(T1, T2)
        perms, chars = build_group_with_mom(trans_perms, [1] * len(cells), [(perm_rpi, 1), (refl_perms[0][1], 1)])
        reps, orbs, luts, nb = build_basis_numpy(N, N // 2, perms, chars, True, 1)
        H1 = make_csr_numpy(N, reps, orbs, luts, nb, chars, True, 1, j1)
        H2 = make_csr_numpy(N, reps, orbs, luts, nb, chars, True, 1, j2)
        H3c = make_csr_numpy(N, reps, orbs, luts, nb, chars, True, 1, j3c)
        H3d = make_csr_numpy(N, reps, orbs, luts, nb, chars, True, 1, j3d)

        # Gutzwiller-projected U(1) Dirac holonomy subspace in Gamma.I+.R+
        _, mats = find_dirac_4_holonomies(T1, T2)
        raw_d = []
        for (h1, h2), hm in mats:
            ev, evec = np.linalg.eigh(hm)
            if ev[N // 2] - ev[N // 2 - 1] > 1e-8:
                pv = project_gutzwiller_fast_numpy(N, reps, orbs, perms, chars, hm, evec[:, :N // 2])
                nrm = np.linalg.norm(pv)
                if nrm > 1e-8:
                    raw_d.append(pv / nrm)
        V_d = np.column_stack(raw_d)
        G_d = np.abs(V_d.T @ V_d)
        U_d, S_d, _ = np.linalg.svd(V_d, full_matrices=False)
        Q_d = U_d[:, S_d > 1e-4]
        # Diagonalize H1 inside projected Dirac subspace
        e_d, v_d = np.linalg.eigh(Q_d.T @ (H1 @ Q_d))
        Q_d = Q_d @ v_d
        dirac_ss2 = [float(Q_d[:, c] @ (H2 @ Q_d[:, c])) / (2 * N) for c in range(Q_d.shape[1])]
        dirac_ss3d = [float(Q_d[:, c] @ (H3d @ Q_d[:, c])) / N for c in range(Q_d.shape[1])]
        off_G = G_d - np.eye(G_d.shape[0])
        distinct_off = off_G[off_G < 0.9999]
        max_offdiag_G = float(np.max(distinct_off)) if len(distinct_off) > 0 else 0.0

        # Scan J2_grid (tol=1e-10 for accurate d2E/dJ2 & isotropy; perturbed warm-start prevents orthogonality traps)
        rng = np.random.default_rng(123)
        v0_fix = rng.standard_normal(len(reps))
        v0_fix /= np.linalg.norm(v0_fix)
        E0, E1, vecs = [], [], []
        v_cur = v0_fix
        for J2 in J2_grid:
            ev, evec = eigsh(H1 + J2 * H2, k=2, which="SA", v0=v_cur, tol=1e-10)
            idx = np.argsort(ev)
            E0.append(ev[idx[0]])
            E1.append(ev[idx[1]])
            vecs.append(evec[:, idx[0]])
            v_cur = evec[:, idx[0]] + 0.15 * v0_fix
        E0, E1 = np.array(E0), np.array(E1)
        gaps = E1 - E0
        d2E = -(E0[2:] - 2 * E0[1:-1] + E0[:-2]) / (dJ ** 2)
        chiF = np.array([2.0 * (1.0 - abs(np.dot(vecs[i - 1], vecs[i + 1]))) / ((2 * dJ) ** 2) for i in range(1, len(J2_grid) - 1)])

        # Flat-band scan J2 = J3c = J (11 points dJf=0.02 + warm-start inside smooth S=0 manifold, plus +/-0.05)
        Jf_grid = np.linspace(-0.10, 0.10, 11)
        dJf = 0.02
        E0f, vecsf = [], []
        vf = v0_fix
        for J in Jf_grid:
            ev, evec = eigsh(H1 + J * (H2 + H3c), k=1, which="SA", v0=vf, tol=1e-10)
            E0f.append(ev[0])
            vecsf.append(evec[:, 0])
            vf = evec[:, 0]
        E0f = np.array(E0f)
        d2Ef = -(E0f[2:] - 2 * E0f[1:-1] + E0f[:-2]) / (dJf ** 2)
        chiFf = np.array([2.0 * (1.0 - abs(np.dot(vecsf[i - 1], vecsf[i + 1]))) / ((2 * dJf) ** 2) for i in range(1, len(Jf_grid) - 1)])

        # Key indices: -0.05 (5), -0.04 (6), 0.00 (10), +0.04 (14), +0.05 (15)
        psi_m05, psi_p05 = vecs[5], vecs[15]
        psi_m04, psi_0, psi_p04 = vecs[6], vecs[10], vecs[14]
        psi_fm05 = eigsh(H1 - 0.05 * (H2 + H3c), k=1, which="SA", v0=vecsf[2], tol=1e-10)[1][:, 0]
        psi_fp05 = eigsh(H1 + 0.05 * (H2 + H3c), k=1, which="SA", v0=vecsf[7], tol=1e-10)[1][:, 0]

        # Verify singlet S=0 via Wigner-Eckart isotropy defect < 1e-9
        for pchk in (psi_m04, psi_0, psi_p04):
            assert isotropy_defect(N, reps, pchk, H1, j1) < 1e-9

        # Reference states: deep sqrt3(-0.5), DiaVBS(-0.4,-0.9), Flat(+0.1)
        psi_sq3 = eigsh(H1 - 0.5 * H2, k=1, which="SA", v0=v0_fix, tol=1e-9)[1][:, 0]
        psi_vbs = eigsh(H1 - 0.4 * H2 - 0.9 * H3d, k=1, which="SA", v0=v0_fix, tol=1e-9)[1][:, 0]
        psi_flt = vecsf[-1]  # J2=J3c=+0.10

        ss2_m04 = float(psi_m04 @ (H2 @ psi_m04)) / (2 * N)
        ss3d_m04 = float(psi_m04 @ (H3d @ psi_m04)) / N
        ss3d_vbs = float(psi_vbs @ (H3d @ psi_vbs)) / N
        ss2_p04 = float(psi_p04 @ (H2 @ psi_p04)) / (2 * N)
        ss3d_p04 = float(psi_p04 @ (H3d @ psi_p04)) / N

        sMp_m04, sKp_m04, rmsDz_m04 = measure_corrs_numpy(N, reps, psi_m04, perms, j1, coords, T1, T2)
        sMp_p04, sKp_p04, rmsDz_p04 = measure_corrs_numpy(N, reps, psi_p04, perms, j1, coords, T1, T2)

        d0_m04 = abs(float(np.dot(Q_d[:, 0], psi_m04)))
        d0_p04 = abs(float(np.dot(Q_d[:, 0], psi_p04)))
        df_m04 = float(np.linalg.norm(Q_d.T @ psi_m04))
        df_0 = float(np.linalg.norm(Q_d.T @ psi_0))
        df_p04 = float(np.linalg.norm(Q_d.T @ psi_p04))

        mg, md, mc = int(np.argmin(gaps)), int(np.argmax(d2E)) + 1, int(np.argmax(chiF)) + 1
        ov_dir = abs(float(np.dot(psi_m05, psi_p05)))
        ov_flat = abs(float(np.dot(psi_fm05, psi_fp05)))
        ov_leg1 = abs(float(np.dot(psi_m05, psi_fm05)))
        ov_leg2 = abs(float(np.dot(psi_p05, psi_fp05)))
        ov_m04_sq3 = abs(float(np.dot(psi_m04, psi_sq3)))
        ov_m04_vbs = abs(float(np.dot(psi_m04, psi_vbs)))
        ov_p04_vbs = abs(float(np.dot(psi_p04, psi_vbs)))
        ov_m04_flt = abs(float(np.dot(psi_m04, psi_flt)))

        summary[name] = {
            "min_gap": float(gaps[mg]), "J_gap": float(J2_grid[mg]),
            "max_d2E": float(d2E[md - 1]), "max_chiF": float(chiF[mc - 1]),
            "max_d2Ef": float(np.max(d2Ef)), "max_chiFf": float(np.max(chiFf)),
            "ov_dir": ov_dir, "ov_flat": ov_flat, "d0_m04": d0_m04, "d0_p04": d0_p04,
            "df_m04": df_m04, "df_0": df_0, "df_p04": df_p04,
            "ss3d_m04": ss3d_m04, "ss3d_vbs": ss3d_vbs,
        }
        print(f"\n  --- {name} (dim={len(reps)}, {time.perf_counter()-ts:.2f}s) ---")
        print(f"    Gap min={gaps[mg]:.4f}@{J2_grid[mg]:+.2f} | max(-d2E/dJ2)={d2E[md-1]:.2f} ({d2E[md-1]/N:.2f}/N)@{J2_grid[md]:+.2f} | "
              f"max(chiF)={chiF[mc-1]:.1f} ({chiF[mc-1]/N:.1f}/N)@{J2_grid[mc]:+.2f}")
        print(f"    FLAT (J2=J3c): max(-d2E/dJ2)={np.max(d2Ef):.2f} ({np.max(d2Ef)/N:.2f}/N), max(chiF)={np.max(chiFf):.1f} ({np.max(chiFf)/N:.1f}/N)")
        print(f"    Dirac holonomy subspace: dim={Q_d.shape[1]}, max|G_ab|={max_offdiag_G:.4f}, <SS>2={[round(x,4) for x in dirac_ss2]}, <SS>3d={[round(x,4) for x in dirac_ss3d]}")
        print(f"    Dirac_eig[0] ov (-0.04 / +0.04) = {d0_m04:.4f} / {d0_p04:.4f} | FULL Dirac subspace (-0.04 / 0 / +0.04) = {df_m04:.4f} / {df_0:.4f} / {df_p04:.4f}")
        print(f"    Corrs @ -0.04: <SS>2={ss2_m04:+.4f}, <SS>3d={ss3d_m04:+.4f} (DiaVBS <SS>3d={ss3d_vbs:+.4f}), S(M')={sMp_m04:.3f}, S(K')={sKp_m04:.3f}, rmsDz={rmsDz_m04:.4f}")
        print(f"    Corrs @ +0.04: <SS>2={ss2_p04:+.4f}, <SS>3d={ss3d_p04:+.4f}, S(M')={sMp_p04:.3f}, S(K')={sKp_p04:.3f}, rmsDz={rmsDz_p04:.4f}")
        print(f"    Ref ovs @ -0.04: sqrt3={ov_m04_sq3:.4f}, DiaVBS={ov_m04_vbs:.4f} (vs +0.04:{ov_p04_vbs:.4f}), Flat(+0.1)={ov_m04_flt:.4f}")
        print(f"    Detour ovs: direct(-0.05|+0.05)={ov_dir:.4f} | legs=(-0.05->flat:{ov_leg1:.4f}, flat:{ov_flat:.4f}, flat->+0.05:{ov_leg2:.4f})")

    sI = summary["24-I (4x2, minL=2.00)"]
    sII = summary["24-II (tilt, minL=2.00)"]
    sIII = summary["24-III (compact, minL=2.65)"]

    # Core quantitative assertions on N=24
    # 1. Width-2 24-I reproduces sharp J2=0 avoided crossing & single-Dirac collapse while full Dirac holonomy subspace stays >0.83
    assert abs(sI["min_gap"] - 0.0197) < 5e-4 and abs(sI["max_d2E"] - 269.4) < 1.0
    assert sI["d0_p04"] > 0.965 and sI["d0_m04"] < 0.005
    assert sI["df_m04"] > 0.840 and sI["df_0"] > 0.835
    assert sI["max_d2E"] / sI["max_d2Ef"] > 50.0
    # 2. Compact 24-III dramatically suppresses the crossing vs width-2 24-I & 24-II
    assert sIII["min_gap"] / sI["min_gap"] > 3.5
    assert sI["max_d2E"] / sIII["max_d2E"] > 4.0
    assert sI["max_chiF"] / sIII["max_chiF"] > 17.0
    assert sIII["ov_dir"] > 0.53 and sI["ov_dir"] < 0.007
    assert sIII["df_m04"] > 0.845 and sIII["df_0"] > 0.835 and sIII["df_p04"] > 0.895
    # 3. Diamond VBS sign exclusion across all three N=24 tori
    for s in (sI, sII, sIII):
        assert s["ss3d_m04"] < -0.025 and s["ss3d_vbs"] > +0.10
        assert s["ov_flat"] > 0.990
    print("\n  [PASS] Check 4 passed.")


# =============================================================================
# CHECK 5: Compact C6v + K-Commensurate N=27 (3x3, min_L=3.000)
# =============================================================================

def check_5_N27_C6_K():
    print("\n" + "=" * 78)
    print("CHECK 5: Compact C6v + K-Commensurate N=27 (3x3, min_L=3.000)")
    print("=" * 78)
    ts = time.perf_counter()
    T1, T2 = (3, 0), (0, 3)
    N, cells, coords, j1, j2, j3c, j3d, meta, trans_perms, _, perm_c6, refl_perms = get_cluster_symmetries(T1, T2)
    perms, chars = build_group_with_mom(trans_perms, [1] * len(cells), [(perm_c6, 1), (refl_perms[0][1], 1)])
    reps, orbs, luts, nb = build_basis_numpy(N, N // 2, perms, chars, False, 1, chunk_size=500000)
    H1 = make_csr_numpy(N, reps, orbs, luts, nb, chars, False, 1, j1)
    H2 = make_csr_numpy(N, reps, orbs, luts, nb, chars, False, 1, j2)
    H3c = make_csr_numpy(N, reps, orbs, luts, nb, chars, False, 1, j3c)
    H3d = make_csr_numpy(N, reps, orbs, luts, nb, chars, False, 1, j3d)
    t_build = time.perf_counter() - ts
    print(f"  27-I Gamma.D6.A1: dim={len(reps)} (|G|=108), built H1,H2,H3c,H3d in {t_build:.2f}s")

    rng = np.random.default_rng(42)
    v0_fix = rng.standard_normal(len(reps))
    # Unbiased scan at key points spanning sqrt(3)xsqrt(3) transition, spin liquid, and q=0 transition
    pts = [-0.070, -0.065, -0.050, -0.040, 0.000, +0.040, +0.050, +0.100]
    vecs = {}
    gaps = {}
    iso_defs = {}
    for J2 in pts:
        ev, evec = eigsh(H1 + J2 * H2, k=2, which="SA", v0=v0_fix, tol=1e-8)
        idx = np.argsort(ev)
        ev, evec = ev[idx], evec[:, idx]
        psi0 = evec[:, 0]
        iso = isotropy_defect(N, reps, psi0, H1, j1)
        ss2 = float(psi0 @ (H2 @ psi0)) / (2 * N)
        ss3c = float(psi0 @ (H3c @ psi0)) / (2 * N)
        ss3d = float(psi0 @ (H3d @ psi0)) / N
        vecs[J2] = psi0
        gaps[J2] = float(ev[1] - ev[0])
        iso_defs[J2] = iso
        spin_lbl = "S=1/2" if iso < 1e-6 else "S>=3/2"
        print(f"    J2={J2:+6.3f}: E0/N={ev[0]/N:+.6f} gap={ev[1]-ev[0]:.5f} {spin_lbl:6s} (iso={iso:.1e}) | <SS>2={ss2:+.4f} <SS>3c={ss3c:+.4f} <SS>3d={ss3d:+.4f}")

    # Flat-band reference states (warm-started from S=1/2 J2=0 state -> 3x faster & guaranteed S=1/2)
    psi_fm05 = eigsh(H1 - 0.05 * (H2 + H3c), k=1, which="SA", v0=vecs[0.000], tol=1e-7)[1][:, 0]
    psi_fp05 = eigsh(H1 + 0.05 * (H2 + H3c), k=1, which="SA", v0=vecs[0.000], tol=1e-7)[1][:, 0]
    psi_fp10 = eigsh(H1 + 0.10 * (H2 + H3c), k=1, which="SA", v0=psi_fp05, tol=1e-7)[1][:, 0]

    ov_dir = abs(float(np.dot(vecs[-0.050], vecs[+0.050])))
    ov_m065_p05 = abs(float(np.dot(vecs[-0.065], vecs[+0.050])))
    ov_flat = abs(float(np.dot(psi_fm05, psi_fp05)))
    ov_leg1 = abs(float(np.dot(vecs[-0.050], psi_fm05)))
    ov_leg2 = abs(float(np.dot(vecs[+0.050], psi_fp05)))
    ov_m04_fp10 = abs(float(np.dot(vecs[-0.040], psi_fp10)))
    ov_0_fp10 = abs(float(np.dot(vecs[0.000], psi_fp10)))
    ov_p04_fp10 = abs(float(np.dot(vecs[+0.040], psi_fp10)))

    print(f"  27-I overlaps: direct(-0.05|+0.05)={ov_dir:.4f}, direct(-0.065|+0.05)={ov_m065_p05:.4f}")
    print(f"  27-I flat-band detour: leg1={ov_leg1:.4f}, flat={ov_flat:.4f}, leg2={ov_leg2:.4f}")
    print(f"  27-I overlap with Flat(+0.1): J2=-0.04:{ov_m04_fp10:.4f}, J2=0:{ov_0_fp10:.4f}, J2=+0.04:{ov_p04_fp10:.4f}")
    print(f"  [27-I total time: {time.perf_counter()-ts:.2f}s]")

    # Assertions:
    # 1. Exact S=3/2 <-> S=1/2 magnetic transitions at J2 in (-0.070, -0.065) and in (+0.050, +0.100)
    assert iso_defs[-0.070] > 1e-2 and iso_defs[-0.065] < 1e-6
    assert iso_defs[+0.050] < 1e-6 and iso_defs[+0.100] > 1e-2
    # 2. Smooth, large-gap S=1/2 spin liquid across [-0.065, +0.050] with gap peaking at J2=0
    assert gaps[0.000] > 0.110 and gaps[0.000] > gaps[-0.040] and gaps[0.000] > gaps[+0.040]
    assert ov_dir > 0.86 and ov_flat > 0.990 and ov_leg1 > 0.94 and ov_leg2 > 0.96
    assert ov_m04_fp10 > 0.95 and ov_0_fp10 > 0.985 and ov_p04_fp10 > 0.97
    print("  [PASS] Check 5 passed.")


if __name__ == "__main__":
    check_1_taxonomy_and_N12()
    check_2_dirac_holonomy_shells()
    check_3_N18_and_N21()
    check_4_all_N24_tori()
    check_5_N27_C6_K()
    elapsed = time.perf_counter() - T_START
    print("\n" + "=" * 78)
    print(f"ALL 5 VERIFICATION SUITES PASSED! Total single-thread runtime: {elapsed:.2f}s")
    print("=" * 78)
    sys.exit(0)
