#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-007225 (PC-7225):
  "Microscopic spin-orbit anisotropy coefficients near the pressure-tuned
   Shastry-Sutherland boundary"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Runtime: ~2 minutes (using multiprocessing spawn pool, capped BLAS/OMP threads).

Reproduces from scratch every analytical theorem, benchmark, finite-size ED (N=8, 16, 20),
thermodynamic-limit NLCE (up to 6 dimers = 12 spins), infinite-lattice HTSE, 4-sublattice LSWT,
2D/3D dipolar lattice sums, pi-flux comparison, and SrCu2(BO3)2 material budget in SOLUTION.md.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import sys
import time
import math
import multiprocessing as mp
from fractions import Fraction
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
from scipy.linalg import eigh
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.linalg import eigsh, LinearOperator, cg

S2 = 1.0 / math.sqrt(2.0)

# ==============================================================================
# 1. EXACT SHASTRY-SUTHERLAND LATTICE & I-42m SPIN-ORBIT GEOMETRY (arXiv:2610.25082 Table I)
# ==============================================================================

_CELL_SQ_BONDS = [
    # (p1, p2, D_perp, D_par_s, D_par_ns) for base 2x2 cell [0,2)x[0,2)
    ((0, 0), (1, 0), (0.0, 0.0, +1.0), (-S2, +S2, 0.0), (-S2, -S2, 0.0)),
    ((0, 0), (0, 1), (0.0, 0.0, -1.0), (-S2, +S2, 0.0), (+S2, +S2, 0.0)),
    ((0, 1), (1, 1), (0.0, 0.0, -1.0), (-S2, +S2, 0.0), (-S2, -S2, 0.0)),
    ((1, 1), (1, 0), (0.0, 0.0, -1.0), (+S2, -S2, 0.0), (-S2, -S2, 0.0)),
    ((1, 0), (2, 0), (0.0, 0.0, -1.0), (-S2, -S2, 0.0), (-S2, +S2, 0.0)),
    ((0, 1), (0, 2), (0.0, 0.0, +1.0), (+S2, +S2, 0.0), (-S2, +S2, 0.0)),
    ((1, 2), (1, 1), (0.0, 0.0, +1.0), (-S2, -S2, 0.0), (+S2, -S2, 0.0)),
    ((1, 1), (2, 1), (0.0, 0.0, +1.0), (-S2, -S2, 0.0), (-S2, +S2, 0.0)),
]


def _plaq_weights(p1, p2):
    if p1[1] == p2[1]:
        col_x = 1 if (min(p1[0], p2[0]) % 2 == 0) else -1
        return (-col_x, +col_x)
    else:
        col_y = 1 if (min(p1[1], p2[1]) % 2 == 0) else -1
        return (+col_y, +col_y)


def get_sq_bond_info(p1, p2):
    for (q1, q2, dp, ds, dns) in _CELL_SQ_BONDS:
        dx1, dy1 = p1[0] - q1[0], p1[1] - q1[1]
        if dx1 == p2[0] - q2[0] and dy1 == p2[1] - q2[1] and (dx1 % 2 == 0) and (dy1 % 2 == 0):
            wpe, wpf = _plaq_weights(q1, q2)
            return np.array(dp), np.array(ds), np.array(dns), wpe, wpf
        dx2, dy2 = p2[0] - q1[0], p2[1] - q1[1]
        if dx2 == p1[0] - q2[0] and dy2 == p1[1] - q2[1] and (dx2 % 2 == 0) and (dy2 % 2 == 0):
            wpe, wpf = _plaq_weights(q1, q2)
            return -np.array(dp), -np.array(ds), -np.array(dns), wpe, wpf
    raise ValueError(f"Invalid SS square bond: {p1} -> {p2}")


def build_ss_torus(L1, L2, a_lat=8.99, c_lat=6.648, x_cu=0.114, z_cu=0.288):
    """Build periodic Shastry-Sutherland torus with basis vectors L1, L2 (even integers)."""
    M = np.array([[L1[0], L2[0]], [L1[1], L2[1]]], dtype=np.int64)
    det = int(round(abs(np.linalg.det(M))))
    N = det
    Minv = np.linalg.inv(M)

    def wrap(x, y):
        u = Minv @ np.array([x, y], dtype=np.float64)
        u_mod = u - np.floor(u + 1e-12)
        p = np.round(M @ u_mod).astype(np.int64)
        return (int(p[0]), int(p[1]))

    sites = []
    seen = {}
    rad = max(abs(L1[0]) + abs(L2[0]), abs(L1[1]) + abs(L2[1])) + 2
    for x in range(-rad, rad + 1):
        for y in range(-rad, rad + 1):
            w = wrap(x, y)
            if w not in seen:
                seen[w] = len(sites)
                sites.append(w)
    sites.sort()
    site_idx = {p: i for i, p in enumerate(sites)}
    assert len(sites) == N

    # Unique 2x2 unit cells
    cells = []
    seen_c = set()
    for (x, y) in sites:
        cx, cy = (x // 2) * 2, (y // 2) * 2
        wc = wrap(cx, cy)
        if wc not in seen_c:
            seen_c.add(wc)
            cells.append(wc)
    cells.sort()
    assert len(cells) == N // 4

    # Physical 3D coordinates inside single CuBO3 layer (z ~ 0.25)
    # In cell (cx, cy): A1=(0,0), A2=(1,1) at +dz/2; B1=(1,0), B2=(0,1) at -dz/2
    # Wait: Cu Wyckoff 8i positions: A1=(x,x,z), A2=(-x,-x,z) around cell origin;
    # B-dimers centered at (0.5, 0.5, 0.5-z) -> dz_AB = (4*z_cu - 1)*c_lat/2 = 0.505248 A
    dz_layer = (4.0 * z_cu - 1.0) * c_lat / 2.0
    pos_phys = np.zeros((N, 3), dtype=np.float64)
    for i, (x, y) in enumerate(sites):
        cx, cy = (x // 2), (y // 2)
        rx, ry = x % 2, y % 2
        # Map A-dimer (0,0)-(1,1) to cell center (0.25, 0.25) with displacement +-(-x_cu, -x_cu)
        # Check distances: r_d = 2*sqrt(2)*x_cu*a_lat = 2.89874 A;
        # interdimer r' = sqrt((0.5 - 2*x_cu)^2 + (0.5)^2 + ...):
        # Exact crystal fractional coords (shifted by (+0.25,+0.25) so A-dimer is at (0.25+-x, 0.25+-x)):
        if (rx, ry) == (0, 0):
            fx, fy, z = cx + 0.25 - x_cu, cy + 0.25 - x_cu, +0.5 * dz_layer
        elif (rx, ry) == (1, 1):
            fx, fy, z = cx + 0.25 + x_cu, cy + 0.25 + x_cu, +0.5 * dz_layer
        elif (rx, ry) == (1, 0):
            fx, fy, z = cx + 0.75 - x_cu, cy + 0.25 + x_cu - 0.5, -0.5 * dz_layer
            # Wait: check exact neighbor distance between (0,0)-(1,0), (1,1)-(1,0), (0,0)-(0,1), (1,1)-(0,1)!
            # In standard I-42m cell:
            #   A1 = (0.25 - x, 0.25 - x, +dz/2)
            #   A2 = (0.25 + x, 0.25 + x, +dz/2)
            #   B2 = (0.25 - x, 0.75 + x, -dz/2) ? Let's check B-dimer center at (0.75, 0.75) in cell!
            #   Center of A-dimer (0,0)-(1,1) is (0.25, 0.25); center of B-dimer (2,1)-(1,2) is (0.75, 0.75)!
            #   B-dimer along (-1, +1): B2'=(2,1) at (0.75+x, 0.75-x), B1'=(1,2) at (0.75-x, 0.75+x)!
            #   Therefore in cell (cx, cy):
            #     (1, 0) = B1 is (0.75 - x, -0.25 + x) = (cx + 0.75 - x, cy - 0.25 + x)!
            #     (0, 1) = B2 is (-0.25 + x, 0.75 - x) = (cx - 0.25 + x, cy + 0.75 - x)!
        elif (rx, ry) == (0, 1):
            fx, fy, z = cx - 0.25 + x_cu, cy + 0.75 - x_cu, -0.5 * dz_layer
        pos_phys[i] = [fx * a_lat, fy * a_lat, z]

    dimer_bonds = []
    sq_bonds = []
    for (cx, cy) in cells:
        # A-dimer: (0,0) -> (1,1), D/D = (+S2, -S2, 0)
        iA1 = site_idx[wrap(cx, cy)]
        iA2 = site_idx[wrap(cx + 1, cy + 1)]
        dimer_bonds.append((iA1, iA2, "A", np.array([+S2, -S2, 0.0])))
        # B-dimer: (2,1) -> (1,2), D/D = (-S2, -S2, 0)
        iB2p = site_idx[wrap(cx + 2, cy + 1)]
        iB1p = site_idx[wrap(cx + 1, cy + 2)]
        dimer_bonds.append((iB2p, iB1p, "B", np.array([-S2, -S2, 0.0])))
        # 8 square bonds in base cell
        for (q1, q2, dp, ds, dns) in _CELL_SQ_BONDS:
            u = site_idx[wrap(cx + q1[0], cy + q1[1])]
            v = site_idx[wrap(cx + q2[0], cy + q2[1])]
            wpe, wpf = _plaq_weights(q1, q2)
            sq_bonds.append((u, v, np.array(dp), np.array(ds), np.array(dns), wpe, wpf))

    neel_signs = np.array([1.0 if ((x + y) % 2 == 0) else -1.0 for (x, y) in sites])
    return {
        "N": N, "L1": tuple(L1), "L2": tuple(L2), "sites": sites, "site_idx": site_idx,
        "cells": cells, "wrap": wrap, "pos_phys": pos_phys, "a_lat": a_lat,
        "dimer_bonds": dimer_bonds, "sq_bonds": sq_bonds, "neel_signs": neel_signs,
    }


def build_open_dimer_cluster(dimer_coords):
    """Build open cluster of 2*len(dimer_coords) spins with all induced dimer & square bonds."""
    sites = []
    site_idx = {}
    dimer_bonds = []
    for (u, v) in sorted(dimer_coords):
        if (u + v) % 2 == 0:
            p1, p2 = (u + v, u - v), (u + v + 1, u - v + 1)
            dtype, dvec = "A", np.array([+S2, -S2, 0.0])
        else:
            p1, p2 = (u + v + 1, u - v), (u + v, u - v + 1)
            dtype, dvec = "B", np.array([-S2, -S2, 0.0])
        for p in (p1, p2):
            if p not in site_idx:
                site_idx[p] = len(sites)
                sites.append(p)
        dimer_bonds.append((site_idx[p1], site_idx[p2], dtype, dvec))

    sq_bonds = []
    for i1, (x1, y1) in enumerate(sites):
        for (dx, dy) in [(1, 0), (0, 1)]:
            p2 = (x1 + dx, y1 + dy)
            if p2 in site_idx:
                dp, ds, dns, wpe, wpf = get_sq_bond_info((x1, y1), p2)
                sq_bonds.append((i1, site_idx[p2], dp, ds, dns, wpe, wpf))

    neel = np.array([1.0 if ((x + y) % 2 == 0) else -1.0 for (x, y) in sites])
    return {"N": len(sites), "sites": sites, "dimer_bonds": dimer_bonds, "sq_bonds": sq_bonds, "neel": neel}


# ==============================================================================
# 2. SYMMETRY-BLOCKED (S^z, k) BASES, BOND OPERATORS & EXACT/SPD-CG SOLVERS
# ==============================================================================

def build_translation_perms(lat):
    """Build all cell-translation permutations and momentum characters."""
    N = lat["N"]
    L1, L2 = np.array(lat["L1"]) // 2, np.array(lat["L2"]) // 2
    M = np.array([[L1[0], L2[0]], [L1[1], L2[1]]], dtype=np.int64)
    n_cells = len(lat["cells"])
    Minv = np.linalg.inv(M)

    cell_vecs = []
    seen = set()
    rad = n_cells + 2
    for a in range(-rad, rad + 1):
        for b in range(-rad, rad + 1):
            u = Minv @ np.array([a, b], dtype=np.float64)
            u_mod = u - np.floor(u + 1e-12)
            p = tuple(np.round(M @ u_mod).astype(np.int64))
            if p not in seen:
                seen.add(p)
                cell_vecs.append(p)
    cell_vecs.sort()
    assert len(cell_vecs) == n_cells

    perms = []
    for (tx, ty) in cell_vecs:
        perm = np.zeros(N, dtype=np.int32)
        for i, (x, y) in enumerate(lat["sites"]):
            perm[i] = lat["site_idx"][lat["wrap"](x + 2 * tx, y + 2 * ty)]
        perms.append(perm)
    perms = np.array(perms, dtype=np.int32)

    # Reciprocal vectors k in 2*pi * M^{-T} Z^2 (guarantee k=(0,0) is index 0!)
    MTinv = np.linalg.inv(M.T)
    k_vecs = [np.array([0.0, 0.0])]
    seen_k = {tuple(np.ones(n_cells, dtype=np.complex128).round(8))}
    for a in range(0, n_cells + 2):
        for b in range(0, n_cells + 2):
            kv = 2.0 * np.pi * (MTinv @ np.array([a, b], dtype=np.float64))
            ch = tuple(np.round(np.exp(1j * (kv[0] * np.array([c[0] for c in cell_vecs])
                                             + kv[1] * np.array([c[1] for c in cell_vecs]))), 8))
            if ch not in seen_k:
                seen_k.add(ch)
                k_vecs.append(kv)
    assert len(k_vecs) == n_cells

    chars = np.zeros((n_cells, n_cells), dtype=np.complex128)
    for ki, kv in enumerate(k_vecs):
        for gi, (tx, ty) in enumerate(cell_vecs):
            chars[ki, gi] = np.exp(-1j * (kv[0] * tx + kv[1] * ty))
    assert np.allclose(chars[0], 1.0)
    return perms, chars


def build_sz_momentum_bases(N, perms, chars, sz_max=None):
    """Build momentum-resolved representative bases for S^z >= 0 (n_down <= N//2)."""
    n_g = len(perms)
    n_k = len(chars)
    half_N = N // 2
    nd_min = 0 if sz_max is None else max(0, half_N - sz_max)

    all_st = np.arange(1 << N, dtype=np.uint32)
    pc = np.zeros(1 << N, dtype=np.uint8)
    tmp = all_st.copy()
    for _ in range(N):
        pc += (tmp & 1).astype(np.uint8)
        tmp >>= 1

    sectors = {}
    for nd in range(nd_min, half_N + 1):
        st = all_st[pc == nd]
        n_st = len(st)
        # Apply all translations in vectorized fashion
        trans = np.zeros((n_g, n_st), dtype=np.uint32)
        for g in range(n_g):
            perm = perms[g]
            res = np.zeros(n_st, dtype=np.uint32)
            for i in range(N):
                res |= ((st >> i) & 1) << int(perm[i])
            trans[g] = res
        min_st = np.min(trans, axis=0)
        g_from_rep = np.zeros(n_st, dtype=np.int16)
        # Find g such that T_g(rep) = st -> i.e. T_{g^{-1}}(st) = rep!
        # Let's compute g_inv directly:
        reps_mask = (st == min_st)
        reps = st[reps_mask]
        n_rep = len(reps)
        rep_of_st = np.searchsorted(reps, min_st).astype(np.int32)

        # Build g_from_rep cleanly from reps forward!
        rep_trans = trans[:, reps_mask]  # (n_g, n_rep)
        orbit_size = np.zeros(n_rep, dtype=np.int32)
        for g in range(n_g):
            pos = np.searchsorted(st, rep_trans[g])
            g_from_rep[pos] = g
        # Stabilizer check for each rep and momentum k
        stab_mask = (rep_trans == reps[None, :])  # (n_g, n_rep)
        stab_count = np.sum(stab_mask, axis=0)
        orbit_size = (n_g // stab_count).astype(np.int32)

        k_data = []
        for k in range(n_k):
            # Rep survives at momentum k iff sum_{g in stab} chi_k(g) != 0
            chi_k = chars[k]
            proj = np.abs(np.sum(stab_mask * chi_k[:, None], axis=0)) > 1e-8
            k_reps = reps[proj]
            k_orb = orbit_size[proj]
            rep_to_k = np.full(n_rep, -1, dtype=np.int32)
            rep_to_k[proj] = np.arange(len(k_reps), dtype=np.int32)
            k_data.append({
                "dim": len(k_reps), "reps": k_reps, "orbit_size": k_orb, "rep_to_k_pos": rep_to_k
            })

        sectors[nd] = {
            "st": st, "rep_of_st": rep_of_st, "g_from_rep": g_from_rep, "k_data": k_data
        }
    return sectors


def make_bond_terms(lat):
    """Build all S^z-conserving Hamiltonian & observable bond term lists."""
    def add_heis(d, o, i, j, c):
        d.append((i, j, c)); o.append((i, j, 0.5 * c)); o.append((j, i, 0.5 * c))
    def add_q20(d, o, i, j, c):
        d.append((i, j, (2.0 / 3.0) * c)); o.append((i, j, -(1.0 / 6.0) * c)); o.append((j, i, -(1.0 / 6.0) * c))
    def add_dmz(o, i, j, c):
        if abs(c) > 1e-15:
            o.append((i, j, 0.5j * c)); o.append((j, i, -0.5j * c))

    keys = ["H_J", "H_Jp", "Pe", "Pf", "O_dim", "Nz",
            "V_perp", "tVx_D", "tVy_D", "tVx_s", "tVy_s", "tVx_ns", "tVy_ns",
            "Q_dim", "Q_sq", "Q_dip", "Q_dip_nn", "V_dip_iso"]
    terms = {k: ([], []) for k in keys}

    for (i, j, dtype, dvec) in lat["dimer_bonds"]:
        add_heis(*terms["H_J"], i, j, 1.0)
        add_heis(*terms["O_dim"], i, j, +1.0 if dtype == "A" else -1.0)
        add_q20(*terms["Q_dim"], i, j, 1.0)
        add_dmz(terms["tVx_D"][1], i, j, dvec[0])
        add_dmz(terms["tVy_D"][1], i, j, dvec[1])

    for (i, j, dp, ds, dns, wpe, wpf) in lat["sq_bonds"]:
        add_heis(*terms["H_Jp"], i, j, 1.0)
        add_heis(*terms["Pe"], i, j, float(wpe))
        add_heis(*terms["Pf"], i, j, float(wpf))
        add_q20(*terms["Q_sq"], i, j, 1.0)
        add_dmz(terms["V_perp"][1], i, j, dp[2])
        add_dmz(terms["tVx_s"][1], i, j, ds[0])
        add_dmz(terms["tVy_s"][1], i, j, ds[1])
        add_dmz(terms["tVx_ns"][1], i, j, dns[0])
        add_dmz(terms["tVy_ns"][1], i, j, dns[1])

    for i, sgn in enumerate(lat["neel_signs"]):
        terms["Nz"][0].append((i, i, float(sgn)))

    # Exact 2D periodic lattice-summed intralayer dipolar tensor (in meV; divide by J_meV in caller)
    pref = 0.05368186  # mu0 * muB^2 / (4 pi) in meV * A^3
    ga, gc = 2.05, 2.28
    a_lat = lat["a_lat"]
    A1 = np.array([lat["L1"][0] * 0.5 * a_lat, lat["L1"][1] * 0.5 * a_lat, 0.0])
    A2 = np.array([lat["L2"][0] * 0.5 * a_lat, lat["L2"][1] * 0.5 * a_lat, 0.0])
    pos = lat["pos_phys"]
    N = lat["N"]
    R_cut = 120.0
    n_max = int(math.ceil(R_cut / min(np.linalg.norm(A1), np.linalg.norm(A2)))) + 2
    img_R = []
    for n1 in range(-n_max, n_max + 1):
        for n2 in range(-n_max, n_max + 1):
            R = n1 * A1 + n2 * A2
            if np.linalg.norm(R) <= R_cut + 20.0:
                img_R.append(R)
    img_R = np.array(img_R)

    for i in range(N):
        for j in range(i + 1, N):
            vecs = (pos[j] - pos[i])[None, :] + img_R
            r = np.sqrt(np.sum(vecs**2, axis=1))
            mask = (r > 1e-6) & (r <= R_cut)
            vecs, r = vecs[mask], r[mask]
            r3 = r**3
            rz2 = (vecs[:, 2] / r)**2
            M_zz = float(np.sum(pref * (gc**2) * (1.0 - 3.0 * rz2) / r3))
            M_xy = float(np.sum(pref * (ga**2) * (-0.5 + 1.5 * rz2) / r3))
            add_q20(*terms["Q_dip"], i, j, M_zz - M_xy)
            add_heis(*terms["V_dip_iso"], i, j, (M_zz + 2.0 * M_xy) / 3.0)

    r_d = 2.0 * math.sqrt(2.0) * 0.114 * a_lat
    ax_d = pref * ((gc**2) - (-0.5) * (ga**2)) / (r_d**3)
    for (i, j, _, _) in lat["dimer_bonds"]:
        add_q20(*terms["Q_dip_nn"], i, j, ax_d)
    return terms


def combine_terms(*pairs):
    diag, off = [], []
    for c, (d, o) in pairs:
        if abs(c) < 1e-16:
            continue
        for (i, j, v) in d:
            diag.append((i, j, c * v))
        for (i, j, v) in o:
            off.append((i, j, c * v))
    return (diag, off)


def build_k_csr(sec, k, chars, diag_terms, offdiag_terms):
    kd = sec["k_data"][k]
    dim = kd["dim"]
    chi_k = chars[k]
    use_c = (np.max(np.abs(np.imag(chi_k))) > 1e-12) or any(abs(np.imag(c)) > 1e-15 for (_, _, c) in offdiag_terms)
    dtype = np.complex128 if use_c else np.float64
    if dim == 0:
        return csr_matrix((0, 0), dtype=dtype)
    reps = kd["reps"]
    sqrt_orb = np.sqrt(kd["orbit_size"].astype(np.float64))
    st, rep_of_st, g_from_rep, rep_to_k = sec["st"], sec["rep_of_st"], sec["g_from_rep"], kd["rep_to_k_pos"]

    rows, cols, data = [], [], []
    if diag_terms:
        dv = np.zeros(dim, dtype=dtype)
        for (i, j, coeff) in diag_terms:
            if i == j:
                dv += coeff * np.where(((reps >> i) & 1) == 0, 0.5, -0.5)
            else:
                dv += coeff * np.where((((reps >> i) ^ (reps >> j)) & 1) == 0, 0.25, -0.25)
        idx = np.arange(dim, dtype=np.int32)
        rows.append(idx); cols.append(idx); data.append(dv)
    for (i, j, coeff) in offdiag_terms:
        src = np.nonzero((((reps >> i) & 1) == 1) & (((reps >> j) & 1) == 0))[0].astype(np.int32)
        if len(src) == 0:
            continue
        st_pos = np.searchsorted(st, reps[src] ^ ((1 << i) | (1 << j)))
        dst_k = rep_to_k[rep_of_st[st_pos]]
        valid = dst_k >= 0
        if not np.any(valid):
            continue
        sv, dv_i, gv = src[valid], dst_k[valid], g_from_rep[st_pos[valid]]
        ph = chi_k[gv] if use_c else np.real(chi_k[gv])
        rows.append(dv_i); cols.append(sv); data.append((coeff * (sqrt_orb[sv] / sqrt_orb[dv_i]) * ph).astype(dtype))
    if not rows:
        return csr_matrix((dim, dim), dtype=dtype)
    return coo_matrix((np.concatenate(data), (np.concatenate(rows), np.concatenate(cols))),
                      shape=(dim, dim), dtype=dtype).tocsr()


def build_k_csr_Nplus(sec_s, sec_d, k, chars, neel):
    kd_s, kd_d = sec_s["k_data"][k], sec_d["k_data"][k]
    dim_s, dim_d = kd_s["dim"], kd_d["dim"]
    chi_k = chars[k]
    use_c = np.max(np.abs(np.imag(chi_k))) > 1e-12
    dtype = np.complex128 if use_c else np.float64
    if dim_s == 0 or dim_d == 0:
        return csr_matrix((dim_d, dim_s), dtype=dtype)
    reps_s = kd_s["reps"]
    so_s = np.sqrt(kd_s["orbit_size"].astype(np.float64))
    so_d = np.sqrt(kd_d["orbit_size"].astype(np.float64))
    st_d, rep_d, g_d, r2k_d = sec_d["st"], sec_d["rep_of_st"], sec_d["g_from_rep"], kd_d["rep_to_k_pos"]
    rows, cols, data = [], [], []
    for i in range(len(neel)):
        src = np.nonzero(((reps_s >> i) & 1) == 1)[0].astype(np.int32)
        if len(src) == 0:
            continue
        st_pos = np.searchsorted(st_d, reps_s[src] ^ (1 << i))
        dst_k = r2k_d[rep_d[st_pos]]
        valid = dst_k >= 0
        if not np.any(valid):
            continue
        sv, dv_i, gv = src[valid], dst_k[valid], g_d[st_pos[valid]]
        ph = chi_k[gv] if use_c else np.real(chi_k[gv])
        rows.append(dv_i); cols.append(sv); data.append((neel[i] * (so_s[sv] / so_d[dv_i]) * ph).astype(dtype))
    if not rows:
        return csr_matrix((dim_d, dim_s), dtype=dtype)
    return coo_matrix((np.concatenate(data), (np.concatenate(rows), np.concatenate(cols))),
                      shape=(dim_d, dim_s), dtype=dtype).tocsr()


def spd_resolvent(H_csr, E_shift, U_low, rhs, tol=1e-13, maxiter=600):
    r = rhs - U_low @ (U_low.conj().T @ rhs)
    if np.linalg.norm(r) < 1e-15:
        return 0.0
    dim = H_csr.shape[0]
    dtype = np.result_type(H_csr.dtype, r.dtype)
    r, U_c = r.astype(dtype), U_low.astype(dtype)
    def mv(v):
        pv = U_c @ (U_c.conj().T @ v)
        qv = v - pv
        hqv = H_csr @ qv - E_shift * qv
        return (hqv - U_c @ (U_c.conj().T @ hqv)) + 10.0 * pv
    A = LinearOperator((dim, dim), matvec=mv, dtype=dtype)
    x, info = cg(A, r, rtol=tol, atol=0.0, maxiter=maxiter)
    if info != 0:
        x, info = cg(A, r, x0=x, rtol=tol, atol=0.0, maxiter=2500)
        assert info == 0, f"CG failed: info={info}"
    return float(np.real(np.vdot(r, x)))


def compute_T0_exact_chi(sectors, chars, neel, H_terms, O_dict, N):
    """Exact T -> 0 Kubo susceptibilities via (Sz=0, k=0) & (Sz=1, k=0) ground state + SPD-CG."""
    half_N = N // 2
    sec0, sec1 = sectors[half_N], sectors[half_N - 1]
    H0_csr = build_k_csr(sec0, 0, chars, H_terms[0], H_terms[1])
    H1_csr = build_k_csr(sec1, 0, chars, H_terms[0], H_terms[1])
    ev0, U0 = eigsh(H0_csr, k=3, which="SA", tol=1e-13)
    o0 = np.argsort(ev0); ev0, U0 = ev0[o0], U0[:, o0]
    E0, gap0, psi0 = float(ev0[0]), float(ev0[1] - ev0[0]), U0[:, 0]
    U_gs = psi0[:, None]
    ev1 = eigsh(H1_csr, k=2, which="SA", return_eigenvectors=False, tol=1e-13)
    gap1 = float(np.min(ev1) - E0)
    assert gap0 > 1e-3 and gap1 > 1e-3

    chi = {}
    for oname, oterms in O_dict.items():
        O_csr = build_k_csr(sec0, 0, chars, oterms[0], oterms[1])
        chi[oname] = 2.0 * spd_resolvent(H0_csr, E0, U_gs, O_csr @ psi0)
    Np_csr = build_k_csr_Nplus(sec0, sec1, 0, chars, neel)
    U_empty = np.zeros((H1_csr.shape[0], 0), dtype=H1_csr.dtype)
    chi["Nx"] = spd_resolvent(H1_csr, E0, U_empty, Np_csr @ psi0)
    return chi, E0, gap0, gap1


def compute_full_ed_chi(sectors, chars, neel, H_terms, O_dict, T_list, N):
    """Full-spectrum S^z & momentum blocked ED (for N=8)."""
    n_k, half_N = len(chars), N // 2
    betas = 1.0 / np.array(T_list, dtype=np.float64)
    blocks = {}
    e_min = np.inf
    for k in range(n_k):
        for nd in range(half_N + 1):
            dim = sectors[nd]["k_data"][k]["dim"]
            if dim == 0:
                blocks[(nd, k)] = (np.zeros(0), np.zeros((0, 0)))
                continue
            ev, U = eigh(build_k_csr(sectors[nd], k, chars, H_terms[0], H_terms[1]).toarray())
            e_min = min(e_min, float(ev[0]))
            blocks[(nd, k)] = (ev, U)

    Z = np.zeros(len(T_list))
    S_O = {k: np.zeros(len(T_list)) for k in list(O_dict.keys()) + ["Nx"]}
    mean_O = {k: np.zeros(len(T_list)) for k in O_dict}
    for k in range(n_k):
        for nd in range(half_N + 1):
            ev, U = blocks[(nd, k)]
            if len(ev) == 0:
                continue
            E = ev - e_min
            wt = 1.0 if nd == half_N else 2.0
            for ti, b in enumerate(betas):
                Z[ti] += wt * np.sum(np.exp(-b * E))
            for oname, ot in O_dict.items():
                Om = build_k_csr(sectors[nd], k, chars, ot[0], ot[1])
                Oe = U.conj().T @ (Om @ U)
                Osq = np.abs(Oe)**2
                dre = np.real(np.diag(Oe))
                dE = E[None, :] - E[:, None]
                for ti, b in enumerate(betas):
                    w = np.exp(-b * E)
                    mean_O[oname][ti] += wt * np.sum(w * dre)
                    x = b * dE
                    sm = np.abs(x) < 1e-6
                    K = np.where(sm, b * w[:, None] * (1.0 - 0.5 * x + x**2 / 6.0 - x**3 / 24.0),
                                 (w[:, None] - w[None, :]) / np.where(sm, 1.0, dE))
                    S_O[oname][ti] += wt * np.sum(K * Osq)
        for nd in range(1, half_N + 1):
            ev_s, U_s = blocks[(nd, k)]
            ev_d, U_d = blocks[(nd - 1, k)]
            if len(ev_s) == 0 or len(ev_d) == 0:
                continue
            Es, Ed = ev_s - e_min, ev_d - e_min
            Np = build_k_csr_Nplus(sectors[nd], sectors[nd - 1], k, chars, neel)
            Npsq = np.abs(U_d.conj().T @ (Np @ U_s))**2
            dE = Es[None, :] - Ed[:, None]
            for ti, b in enumerate(betas):
                ws, wd = np.exp(-b * Es), np.exp(-b * Ed)
                x = b * dE
                sm = np.abs(x) < 1e-6
                K = np.where(sm, b * wd[:, None] * (1.0 - 0.5 * x + x**2 / 6.0 - x**3 / 24.0),
                             (wd[:, None] - ws[None, :]) / np.where(sm, 1.0, dE))
                S_O["Nx"][ti] += np.sum(K * Npsq)
    chi = {k: S_O[k] / Z for k in S_O}
    for k in O_dict:
        chi[k] -= betas * (mean_O[k] / Z)**2
    return chi, Z, e_min


# Parallel worker for T=0 SPD-CG cluster suites
_W_T0 = {}

def _init_t0(L1, L2):
    lat = build_ss_torus(L1, L2)
    N = lat["N"]
    perms, chars = build_translation_perms(lat)
    sectors = build_sz_momentum_bases(N, perms, chars, sz_max=1)
    terms = make_bond_terms(lat)
    O_dict = {"Pe": terms["Pe"], "Pf": terms["Pf"], "Nz": terms["Nz"], "O_dim": terms["O_dim"]}
    _W_T0.clear()
    _W_T0.update({"sectors": sectors, "chars": chars, "neel": lat["neel_signs"], "O_dict": O_dict, "N": N})

def _run_t0(job):
    label, H_terms = job
    chi, E0, g0, g1 = compute_T0_exact_chi(_W_T0["sectors"], _W_T0["chars"], _W_T0["neel"], H_terms, _W_T0["O_dict"], _W_T0["N"])
    return label, chi, E0, g0, g1


def run_T0_batch(L1, L2, Jp_list, max_workers=16, extra_check_jp=0.79):
    """Run T->0 SPD-CG suite for multiple J'/J values reusing ONE worker pool (avoids rebuilding bases!)."""
    lat = build_ss_torus(L1, L2)
    N = lat["N"]
    terms = make_bond_terms(lat)
    eps1, eps2 = 2e-4, 2e-3
    lin_names = ["Q_dim", "Q_sq", "Q_dip", "Q_dip_nn", "V_dip_iso", "H_J", "H_Jp"]
    dm_singles = ["V_perp", "tVx_D", "tVx_s", "tVx_ns"]
    dm_pairs = [("tVx_D", "tVx_s"), ("tVx_D", "tVx_ns"), ("tVx_s", "tVx_ns")]

    all_jobs = []
    for Jp in Jp_list:
        H0 = combine_terms((1.0, terms["H_J"]), (Jp, terms["H_Jp"]))
        all_jobs.append(((Jp, "H0"), H0))
        for vn in lin_names:
            all_jobs.append(((Jp, f"lin+_{vn}"), combine_terms((1.0, H0), (+eps1, terms[vn]))))
            all_jobs.append(((Jp, f"lin-_{vn}"), combine_terms((1.0, H0), (-eps1, terms[vn]))))
        for dn in dm_singles:
            all_jobs.append(((Jp, f"dm_{dn}"), combine_terms((1.0, H0), (eps2, terms[dn]))))
        for a, b in dm_pairs:
            all_jobs.append(((Jp, f"dm_{a}+{b}"), combine_terms((1.0, H0), (eps2, terms[a]), (eps2, terms[b]))))
        if extra_check_jp is not None and abs(Jp - extra_check_jp) < 1e-9:
            all_jobs.append(((Jp, "dm_tVy_D"), combine_terms((1.0, H0), (eps2, terms["tVy_D"]))))
            all_jobs.append(((Jp, "dm_tVy_s"), combine_terms((1.0, H0), (eps2, terms["tVy_s"]))))
            all_jobs.append(((Jp, "dm_V_perp_half"), combine_terms((1.0, H0), (0.5 * eps2, terms["V_perp"]))))

    raw = {jp: {} for jp in Jp_list}
    ctx = mp.get_context("spawn")
    with ProcessPoolExecutor(max_workers=max_workers, mp_context=ctx,
                             initializer=_init_t0, initargs=(L1, L2)) as ex:
        for fut in as_completed([ex.submit(_run_t0, j) for j in all_jobs]):
            (jp, lbl), chi, E0, g0, g1 = fut.result()
            raw[jp][lbl] = (chi, E0, g0, g1)

    results = {}
    for Jp in Jp_list:
        out = raw[Jp]
        chi0, E0, g0, g1 = out["H0"]
        su2_err = abs(chi0["Nz"] - chi0["Nx"]) / chi0["Nz"]
        assert su2_err < 1e-11, f"SU(2) error too large: {su2_err}"

        lin_res = {}
        for vn in lin_names:
            cp, cm = out[f"lin+_{vn}"][0], out[f"lin-_{vn}"][0]
            lin_res[vn] = {k: (cp[k] - cm[k]) / (2.0 * eps1 * chi0[k]) for k in chi0}

        dm_hess = {}
        c_p = {k: (out["dm_V_perp"][0][k] - chi0[k]) / (eps2**2 * chi0[k]) for k in chi0}
        dm_hess[("perp", "perp")] = {"Pe": c_p["Pe"], "Pf": c_p["Pf"], "Nxy": c_p["Nx"], "Nz": c_p["Nz"]}
        nmap = {"tVx_D": "D", "tVx_s": "s", "tVx_ns": "ns"}
        for tn, pn in nmap.items():
            ca = {k: (out[f"dm_{tn}"][0][k] - chi0[k]) / (eps2**2 * chi0[k]) for k in chi0}
            dm_hess[(pn, pn)] = {"Pe": 2.0 * ca["Pe"], "Pf": 2.0 * ca["Pf"], "Nxy": ca["Nz"] + ca["Nx"], "Nz": 2.0 * ca["Nx"]}
        for ta, tb in dm_pairs:
            pa, pb = nmap[ta], nmap[tb]
            ca = {k: (out[f"dm_{ta}+{tb}"][0][k] - out[f"dm_{ta}"][0][k] - out[f"dm_{tb}"][0][k] + chi0[k]) / (eps2**2 * chi0[k]) for k in chi0}
            dm_hess[(pa, pb)] = {"Pe": 2.0 * ca["Pe"], "Pf": 2.0 * ca["Pf"], "Nxy": ca["Nz"] + ca["Nx"], "Nz": 2.0 * ca["Nx"]}

        checks = {"su2_err": su2_err}
        if extra_check_jp is not None and abs(Jp - extra_check_jp) < 1e-9:
            c1 = (out["dm_V_perp"][0]["Nz"] - chi0["Nz"]) / (eps2**2 * chi0["Nz"])
            c2 = (out["dm_V_perp_half"][0]["Nz"] - chi0["Nz"]) / ((0.5 * eps2)**2 * chi0["Nz"])
            checks["step_rel"] = abs(c1 - c2) / abs(c1)
            checks["s4_D"] = abs((out["dm_tVx_D"][0]["Nx"] - out["dm_tVy_D"][0]["Nx"]) / (eps2**2 * chi0["Nx"]))
            checks["s4_s"] = abs((out["dm_tVx_s"][0]["Pe"] - out["dm_tVy_s"][0]["Pe"]) / (eps2**2 * chi0["Pe"]))
            assert checks["step_rel"] < 1e-4 and checks["s4_D"] < 1e-6 and checks["s4_s"] < 1e-6
        results[Jp] = {"N": N, "Jp": Jp, "E0": E0, "gap0": g0, "gap1": g1, "chi0": chi0, "lin": lin_res, "dm": dm_hess, "checks": checks}
    return results


# ==============================================================================
# 3. ANALYTICAL THEOREMS (THEOREMS 1-6), HTSE, LSWT, DIPOLAR, PI-FLUX
# ==============================================================================

def build_spin_ops(n):
    sx = np.array([[0, 1], [1, 0]], dtype=np.complex128) / 2.0
    sy = np.array([[0, -1j], [1j, 0]], dtype=np.complex128) / 2.0
    sz = np.array([[1, 0], [0, -1]], dtype=np.complex128) / 2.0
    I = np.eye(2, dtype=np.complex128)
    ops = []
    for i in range(n):
        site_s = []
        for s in (sx, sy, sz):
            M = np.array([[1.0]], dtype=np.complex128)
            for j in range(n):
                M = np.kron(M, s if j == i else I)
            site_s.append(M)
        ops.append(site_s)
    return ops


def verify_theorems_1_to_6():
    print("==============================================================================")
    print("SECTION A: SYMMETRY, SELECTION RULES, & EXACT ANALYTICAL THEOREMS (1-6)")
    print("==============================================================================")

    # --- Theorem 1: Locked I-42m invariance of all 4 DM textures & Pe/Pf irrep characters ---
    lat16 = build_ss_torus([4, 0], [0, 4])
    sq_lookup = {}
    for (i, j, dp, ds, dns, wpe, wpf) in lat16["sq_bonds"]:
        p1, p2 = lat16["sites"][i], lat16["sites"][j]
        sq_lookup[(p1, p2)] = (dp, ds, dns, wpe, wpf)
        sq_lookup[(p2, p1)] = (-dp, -ds, -dns, wpe, wpf)
    dim_lookup = {}
    for (i, j, dt, dv) in lat16["dimer_bonds"]:
        p1, p2 = lat16["sites"][i], lat16["sites"][j]
        dim_lookup[(p1, p2)] = dv
        dim_lookup[(p2, p1)] = -dv

    # Locked generators: (spatial map, axial-vector spin rotation matrix R_pseudovec)
    # Under improper space op g with det=-1, pseudovector D -> det(g)*R_spatial*D (locked spin rotation)
    # Using exact locked generators of arXiv:2610.25082 Eq. (5):
    gens = {
        "sigma_xy":  (lambda x, y: lat16["wrap"](y, x),           np.array([[0, -1, 0], [-1, 0, 0], [0, 0, -1]], float)),
        "sigma_xby": (lambda x, y: lat16["wrap"](1 - y, 1 - x),   np.array([[0, 1, 0], [1, 0, 0], [0, 0, -1]], float)),
        "S4":        (lambda x, y: lat16["wrap"](2 - y, x - 1),   np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]], float)),
        "Gx":        (lambda x, y: lat16["wrap"](x + 1, 2 - y),   np.array([[1, 0, 0], [0, -1, 0], [0, 0, -1]], float)),
    }
    pe_chars, pf_chars = {}, {}
    for gname, (fmap, R) in gens.items():
        max_dm_err = 0.0
        for (p1, p2), dv in dim_lookup.items():
            q1, q2 = fmap(*p1), fmap(*p2)
            max_dm_err = max(max_dm_err, float(np.max(np.abs(R @ dv - dim_lookup[(q1, q2)]))))
        wpe_r, wpf_r = set(), set()
        for (p1, p2), (dp, ds, dns, wpe, wpf) in sq_lookup.items():
            q1, q2 = fmap(*p1), fmap(*p2)
            dp2, ds2, dns2, wpe2, wpf2 = sq_lookup[(q1, q2)]
            for v1, v2 in [(dp, dp2), (ds, ds2), (dns, dns2)]:
                max_dm_err = max(max_dm_err, float(np.max(np.abs(R @ v1 - v2))))
            wpe_r.add(wpe2 // wpe)
            wpf_r.add(wpf2 // wpf)
        assert max_dm_err < 1e-13 and len(wpe_r) == 1 and len(wpf_r) == 1
        pe_chars[gname] = next(iter(wpe_r))
        pf_chars[gname] = next(iter(wpf_r))
    print(f"  [Theorem 1] I-42m invariance of all 4 DM textures verified (err < 1e-13).")
    print(f"              Plaquette 1D irreps (sigma_xy, sigma_xby, S4, Gx): "
          f"Pe={tuple(pe_chars[k] for k in gens)}, Pf={tuple(pf_chars[k] for k in gens)} (distinct -> Delta_3 allowed!)")
    assert pe_chars["S4"] == +1 and pf_chars["S4"] == -1

    # --- Theorem 2 & 3 + Iqbal App. M benchmark on brute-force dense N=8 ---
    lat8 = build_ss_torus([2, 2], [-2, 2])
    N8 = 8
    dim8 = 1 << N8
    st8 = np.arange(dim8, dtype=np.uint32)
    S8 = []
    for i in range(N8):
        sz = np.diag(np.where(((st8 >> i) & 1) == 0, 0.5, -0.5)).astype(np.complex128)
        sp = np.zeros((dim8, dim8), dtype=np.complex128)
        m = ((st8 >> i) & 1) == 1
        sp[st8[m] ^ (1 << i), st8[m]] = 1.0
        S8.append((0.5 * (sp + sp.T), -0.5j * (sp - sp.T), sz))
    dot8 = lambda i, j: S8[i][0] @ S8[j][0] + S8[i][1] @ S8[j][1] + S8[i][2] @ S8[j][2]
    dm8 = lambda i, j, v: (v[0] * (S8[i][1] @ S8[j][2] - S8[i][2] @ S8[j][1])
                           + v[1] * (S8[i][2] @ S8[j][0] - S8[i][0] @ S8[j][2])
                           + v[2] * (S8[i][0] @ S8[j][1] - S8[i][1] @ S8[j][0]))

    H_J8 = sum(dot8(i, j) for (i, j, _, _) in lat8["dimer_bonds"])
    H_Jp8 = sum(dot8(i, j) for (i, j, *_) in lat8["sq_bonds"])
    Pe8 = sum(wpe * dot8(i, j) for (i, j, _, _, _, wpe, _) in lat8["sq_bonds"])
    Pf8 = sum(wpf * dot8(i, j) for (i, j, _, _, _, _, wpf) in lat8["sq_bonds"])
    Nz8 = sum(lat8["neel_signs"][i] * S8[i][2] for i in range(N8))
    Nx8 = sum(lat8["neel_signs"][i] * S8[i][0] for i in range(N8))
    Ny8 = sum(lat8["neel_signs"][i] * S8[i][1] for i in range(N8))
    Jxy8 = sum((+1.0 if dt == "A" else -1.0) * (S8[i][0] @ S8[j][1] + S8[i][1] @ S8[j][0])
               for (i, j, dt, _) in lat8["dimer_bonds"])
    Qdim8 = sum((S8[i][2] @ S8[j][2] - (1.0 / 3.0) * dot8(i, j)) for (i, j, _, _) in lat8["dimer_bonds"])
    VD8 = sum(dm8(i, j, dv) for (i, j, _, dv) in lat8["dimer_bonds"])
    Vp8 = sum(dm8(i, j, dp) for (i, j, dp, *_) in lat8["sq_bonds"])
    Vs8 = sum(dm8(i, j, ds) for (i, j, _, ds, *_) in lat8["sq_bonds"])
    Vns8 = sum(dm8(i, j, dns) for (i, j, _, _, dns, *_) in lat8["sq_bonds"])

    def dense_chi(H, O_map, T):
        ev, U = eigh(H)
        E = ev - ev[0]
        if T == 0.0:
            # Unique ground state
            psi = U[:, 0]
            out = {}
            for k, O in O_map.items():
                v = U[:, 1:].conj().T @ (O @ psi)
                out[k] = float(2.0 * np.sum(np.abs(v)**2 / E[1:]))
            return out
        b = 1.0 / T
        w = np.exp(-b * E); Z = np.sum(w)
        dE = E[None, :] - E[:, None]; x = b * dE
        sm = np.abs(x) < 1e-6
        K = np.where(sm, b * w[:, None] * (1.0 - 0.5 * x + x**2 / 6.0 - x**3 / 24.0),
                     (w[:, None] - w[None, :]) / np.where(sm, 1.0, dE))
        return {k: float(np.real(np.sum(K * np.abs(U.conj().T @ O @ U)**2)) / Z) for k, O in O_map.items()}

    # Iqbal App. M benchmark: N=8, J'/J=0.63, (D, D'_perp, D'_s, D'_ns) = (+0.1, -0.05, +0.05, -0.05) J,
    # cross-susceptibility chi^{xy} = d<N^x>/dB_y!
    My8 = sum(S8[i][1] for i in range(N8))
    H_iq = H_J8 + 0.63 * H_Jp8 + 0.1 * VD8 - 0.05 * Vp8 + 0.05 * Vs8 - 0.05 * Vns8
    dB = 1e-4
    ev_p, U_p = eigh(H_iq + dB * My8)
    ev_m, U_m = eigh(H_iq - dB * My8)
    iq_vals = {}
    iq_vals[0.0] = float((np.real(U_p[:, 0].conj() @ Nx8 @ U_p[:, 0])
                          - np.real(U_m[:, 0].conj() @ Nx8 @ U_m[:, 0])) / (2.0 * dB))
    diag_p = np.real(np.einsum("ji,jk,ki->i", U_p.conj(), Nx8, U_p))
    diag_m = np.real(np.einsum("ji,jk,ki->i", U_m.conj(), Nx8, U_m))
    for T in [0.1, 0.3, 1.0]:
        wp = np.exp(-(ev_p - ev_p[0]) / T)
        wm = np.exp(-(ev_m - ev_m[0]) / T)
        iq_vals[T] = float((np.sum(wp * diag_p) / np.sum(wp) - np.sum(wm * diag_m) / np.sum(wm)) / (2.0 * dB))
    print(f"  [Iqbal App. M benchmark, N=8, J'/J=0.63] chi^{{xy}} = d<N^x>/dB_y:")
    print(f"              T=0: {iq_vals[0.0]:+.6f} (pub -0.0077), T=0.1: {iq_vals[0.1]:+.6f} (+0.034), "
          f"T=0.3: {iq_vals[0.3]:+.6f} (+0.032), T=1.0: {iq_vals[1.0]:+.6f} (+0.0019)")
    assert abs(iq_vals[0.0] - (-0.0077)) < 2e-4 and abs(iq_vals[0.1] - 0.0342) < 2e-4
    assert abs(iq_vals[0.3] - 0.0324) < 2e-4 and abs(iq_vals[1.0] - 0.00185) < 2e-4

    # Verify Theorem 2 (J_xy gives 0 at 1st order; Q_dim gives Pe=Pf=0 and Nz=-2*Nxy) on N=8 at J'/J=0.79, T=0.20
    H0_8 = H_J8 + 0.79 * H_Jp8
    O8 = {"Pe": Pe8, "Pf": Pf8, "Nz": Nz8, "Nx": Nx8, "Ny": Ny8}
    c0_8 = dense_chi(H0_8, O8, 0.20)
    e1 = 1e-4
    cp_xy, cm_xy = dense_chi(H0_8 + e1 * Jxy8, O8, 0.20), dense_chi(H0_8 - e1 * Jxy8, O8, 0.20)
    max_jxy = max(abs(cp_xy[k] - cm_xy[k]) / (2 * e1 * c0_8[k]) for k in O8)
    cp_qd, cm_qd = dense_chi(H0_8 + e1 * Qdim8, O8, 0.20), dense_chi(H0_8 - e1 * Qdim8, O8, 0.20)
    dqd = {k: (cp_qd[k] - cm_qd[k]) / (2 * e1 * c0_8[k]) for k in O8}
    print(f"  [Theorem 2] 1st-order J_xy shift = {max_jxy:.2e} (=0); "
          f"Q_dim: Pe={dqd['Pe']:.2e}, Pf={dqd['Pf']:.2e}, Nz+2*Nxy={dqd['Nz']+2*dqd['Nx']:.2e} (=0).")
    assert max_jxy < 1e-7 and abs(dqd["Pe"]) < 1e-7 and abs(dqd["Pf"]) < 1e-7 and abs(dqd["Nz"] + 2.0 * dqd["Nx"]) < 1e-6

    # Verify Theorem 3 (Cartesian decoupling) on N=8 against full 3D DM for D*ns and s*ns
    p8, ch8 = build_translation_perms(lat8)
    sec8 = build_sz_momentum_bases(8, p8, ch8)
    t8 = make_bond_terms(lat8)
    H0_8t = combine_terms((1.0, t8["H_J"]), (0.79, t8["H_Jp"]))
    O8t = {"Pe": t8["Pe"], "Pf": t8["Pf"], "Nz": t8["Nz"]}
    c0_8t, _, _ = compute_full_ed_chi(sec8, ch8, lat8["neel_signs"], H0_8t, O8t, [0.20], 8)
    e2 = 2e-3
    # Compare brute-force full 3D D*ns vs Theorem 3
    ca_bf = dense_chi(H0_8 + e2 * VD8, O8, 0.20)
    cb_bf = dense_chi(H0_8 + e2 * Vns8, O8, 0.20)
    cab_bf = dense_chi(H0_8 + e2 * (VD8 + Vns8), O8, 0.20)
    bf_dns = {k: (cab_bf[k] - ca_bf[k] - cb_bf[k] + c0_8[k]) / (e2**2 * c0_8[k]) for k in O8}
    ca_t, _, _ = compute_full_ed_chi(sec8, ch8, lat8["neel_signs"], combine_terms((1.0, H0_8t), (e2, t8["tVx_D"])), O8t, [0.20], 8)
    cb_t, _, _ = compute_full_ed_chi(sec8, ch8, lat8["neel_signs"], combine_terms((1.0, H0_8t), (e2, t8["tVx_ns"])), O8t, [0.20], 8)
    cab_t, _, _ = compute_full_ed_chi(sec8, ch8, lat8["neel_signs"], combine_terms((1.0, H0_8t), (e2, t8["tVx_D"]), (e2, t8["tVx_ns"])), O8t, [0.20], 8)
    dt = {k: (cab_t[k][0] - ca_t[k][0] - cb_t[k][0] + c0_8t[k][0]) / (e2**2 * c0_8t[k][0]) for k in c0_8t}
    th3_err = max(abs(bf_dns["Pe"] - 2 * dt["Pe"]), abs(bf_dns["Pf"] - 2 * dt["Pf"]),
                  abs(bf_dns["Nz"] - 2 * dt["Nx"]), abs(bf_dns["Nx"] - (dt["Nz"] + dt["Nx"])))
    assert th3_err < 1e-4
    print(f"  [Theorem 3] Cartesian decoupling verified vs full 3D dense ED on N=8 (D*ns max diff = {th3_err:.2e}).")

    # --- Theorem 4: Exact Single-Bond Quantum Spin-1/2 Cancellation ---
    S2_ops = build_spin_ops(2)
    dot2 = sum(S2_ops[0][a] @ S2_ops[1][a] for a in range(3))
    dmz2 = S2_ops[0][0] @ S2_ops[1][1] - S2_ops[0][1] @ S2_ops[1][0]
    Nz2, Nx2 = S2_ops[0][2] - S2_ops[1][2], S2_ops[0][0] - S2_ops[1][0]
    H_1b = 1.0 * dot2 + 0.30 * dmz2  # finite non-perturbative D'_perp/J' = 0.30!
    max_1b = 0.0
    for T in [0.0, 0.05, 0.2, 1.0, 5.0]:
        c1b = dense_chi(H_1b, {"Nz": Nz2, "Nx": Nx2}, T)
        max_1b = max(max_1b, abs(c1b["Nz"] - c1b["Nx"]))
    assert max_1b < 1e-14
    print(f"  [Theorem 4] Exact single-bond spin-1/2 cancellation (D'/J'=0.30, T in [0,5]): max|chi_Nz-chi_Nx| = {max_1b:.2e}.")

    # --- Theorem 5A: Exact 4-sublattice LSWT quantum order-by-disorder for D'_perp (N -> inf) ---
    # Analytic J=0 formula: omega_k(c) = 2S sqrt(4 - (cos kx + cos ky)^2 - (d/J')^2 (cos kx - cos ky)^2)
    nk = 400
    ks = np.linspace(0, 2 * np.pi, nk, endpoint=False)
    KX, KY = np.meshgrid(ks, ks, indexing="ij")
    c_plus = np.cos(KX) + np.cos(KY)
    c_minus = np.cos(KX) - np.cos(KY)
    denom = np.sqrt(np.maximum(4.0 - c_plus**2, 1e-15))
    # Coeff of S * (D'_perp)^2 / J' in [E_ZP(c) - E_ZP(ab)] / N:
    # delta omega_k = - S * (c_minus^2 / denom) * (D'_perp)^2 / J'
    # E_ZP/N = (1/2) * <omega_k> -> coeff = -(1/2) * <c_minus^2 / denom>
    mask_bz = (4.0 - c_plus**2) > 1e-12
    c_lswt_j0 = -0.5 * float(np.mean(c_minus[mask_bz]**2 / denom[mask_bz]))  # per S!
    # At S=1/2: 0.5 * c_lswt_j0 = -0.130125!
    # Also 4-sublattice LSWT on 2D SS lattice at J'/J = 1.0, 1.2, 1.5, 2.0:
    def lswt_ss_ezp(Jp, Dp, axis="c", nk_s=80):
        # Exact 4-sublattice collinear Neel BdG matrix in physical site gauge (2x2 BZ: [0, pi)^2)
        S = 0.5
        dp_eff = Dp if axis == "c" else 0.0
        ks_s = np.linspace(0, np.pi, nk_s, endpoint=False)
        K1, K2 = np.meshgrid(ks_s, ks_s, indexing="ij")
        kxf, kyf = K1.ravel(), K2.ravel()
        n_pts = len(kxf)
        A = np.zeros((n_pts, 4, 4), dtype=np.complex128)
        B = np.zeros((n_pts, 4, 4), dtype=np.complex128)
        diag = (4.0 * Jp - 1.0) * S
        for m in range(4):
            A[:, m, m] = diag
        tA = 1.0 * S * np.exp(1j * (kxf + kyf))
        tB = 1.0 * S * np.exp(1j * (-kxf + kyf))
        A[:, 0, 1] = tA; A[:, 1, 0] = np.conj(tA)
        A[:, 3, 2] = tB; A[:, 2, 3] = np.conj(tB)
        cx = 2.0 * S * (Jp - 1j * dp_eff) * np.cos(kxf)
        cy = 2.0 * S * (Jp + 1j * dp_eff) * np.cos(kyf)
        B[:, 0, 2] = cx; B[:, 2, 0] = cx
        B[:, 0, 3] = cy; B[:, 3, 0] = cy
        B[:, 1, 3] = cx; B[:, 3, 1] = cx
        B[:, 1, 2] = cy; B[:, 2, 1] = cy
        M = np.zeros((n_pts, 8, 8), dtype=np.complex128)
        M[:, :4, :4] = A
        M[:, :4, 4:] = B
        M[:, 4:, :4] = np.conj(np.swapaxes(B, 1, 2))
        M[:, 4:, 4:] = A  # exact: A(-k)^T == A(k)!
        g = np.diag([1, 1, 1, 1, -1, -1, -1, -1]).astype(np.complex128)
        eigs = np.linalg.eigvals(g[None, :, :] @ M)
        pos_w = np.sort(np.real(eigs), axis=1)[:, 4:]
        return float(np.mean(np.sum(pos_w, axis=1)) / 8.0)

    d_t = 0.02
    lswt_10 = (lswt_ss_ezp(1.0, d_t, "c") - lswt_ss_ezp(1.0, d_t, "ab")) / (d_t**2)
    lswt_15 = (lswt_ss_ezp(1.5, d_t, "c") - lswt_ss_ezp(1.5, d_t, "ab")) / (d_t**2)
    lswt_20 = (lswt_ss_ezp(2.0, d_t, "c") - lswt_ss_ezp(2.0, d_t, "ab")) / (d_t**2)
    print(f"  [Theorem 5A, LSWT N->inf] e_ZP(c)-e_ZP(ab) per (D'_perp)^2/J (S=1/2):")
    print(f"              J=0 (pure sq): {0.5*c_lswt_j0:+.6f}/J' (analytic); J'/J=1.0: {lswt_10:+.6f}, 1.5: {lswt_15:+.6f}, 2.0: {lswt_20:+.6f} (ALL < 0 => EASY-AXIS!)")
    assert 0.5 * c_lswt_j0 < -0.130 and lswt_10 < -0.26

    # --- Theorem 5B: Complete Exact Infinite-Lattice O(beta^2) HTSE on N=36 (girth=6 > 4) ---
    def tr0(A):
        return float(np.real(np.trace(A)) / A.shape[0])
    def b3_tr(V1, V2, O):
        O2 = O @ O; v12 = V1 @ V2 + V2 @ V1
        return (1.0 / 3.0) * tr0(v12 @ O2) + (1.0 / 6.0) * tr0(V1 @ O @ V2 @ O + V2 @ O @ V1 @ O) - 0.5 * tr0(v12) * tr0(O2)

    S3 = build_spin_ops(3); S4 = build_spin_ops(4)
    mdot = lambda S, a, b: sum(S[a][c] @ S[b][c] for c in range(3))
    mdm = lambda S, a, b, v: (v[0] * (S[a][1] @ S[b][2] - S[a][2] @ S[b][1])
                              + v[1] * (S[a][2] @ S[b][0] - S[a][0] @ S[b][2])
                              + v[2] * (S[a][0] @ S[b][1] - S[a][1] @ S[b][0]))
    k_P1 = 0.5 * b3_tr(dmz2, dmz2, dot2)
    k_Nafz = 0.5 * b3_tr(dmz2, dmz2, Nz2)
    k_Nfmz = 0.5 * b3_tr(dmz2, dmz2, S2_ops[0][2] + S2_ops[1][2])
    k_Nfmx = 0.5 * b3_tr(dmz2, dmz2, S2_ops[0][0] + S2_ops[1][0])
    dot01_3, dot02_3 = mdot(S3, 0, 1), mdot(S3, 0, 2)
    dm01_3, dm02_3, dm12_3 = mdm(S3, 0, 1, [0, 0, 1]), mdm(S3, 0, 2, [0, 0, 1]), mdm(S3, 1, 2, [0, 0, 1])
    k_P_self2 = 0.5 * b3_tr(dm01_3, dm01_3, dot02_3)
    k_N_cx = b3_tr(dm01_3, dm02_3, S3[0][0] - S3[1][0] - S3[2][0])
    c_T1 = 0.25 * (b3_tr(dm12_3, dm12_3, dot01_3 + dot02_3) - b3_tr(dm12_3, dm12_3, dot01_3 - dot02_3))
    c_T3 = 0.5 * (b3_tr(dm12_3, dm01_3, dot01_3 + dot02_3) - b3_tr(dm12_3, dm01_3, dot01_3 - dot02_3))
    c_T4 = b3_tr(dm12_3, dm01_3, dot02_3)
    dot12_4, dot23_4, dot30_4 = mdot(S4, 1, 2), mdot(S4, 2, 3), mdot(S4, 3, 0)
    dm01_4, dm12_4, dm23_4 = mdm(S4, 0, 1, [0, 0, 1]), mdm(S4, 1, 2, [0, 0, 1]), mdm(S4, 2, 3, [0, 0, 1])
    c_Sadj = 0.5 * (b3_tr(dm01_4, dm12_4, dot23_4 + dot30_4) - b3_tr(dm01_4, dm12_4, dot23_4 - dot30_4))
    c_Sopp = 0.5 * (b3_tr(dm01_4, dm23_4, dot12_4 + dot30_4) - b3_tr(dm01_4, dm23_4, dot12_4 - dot30_4))

    lat36 = build_ss_torus([6, 0], [0, 6])
    N36 = lat36["N"]
    neel36 = lat36["neel_signs"]
    bonds, emap = [], {}
    for (i, j, _, dv) in lat36["dimer_bonds"]:
        idx = len(bonds)
        bonds.append({"u": i, "v": j, "type": "dim",
                      "D": {"D": dv, "perp": np.zeros(3), "s": np.zeros(3), "ns": np.zeros(3)}, "wpe": 0.0, "wpf": 0.0})
        emap[(i, j)] = (idx, +1.0); emap[(j, i)] = (idx, -1.0)
    for (i, j, dp, ds, dns, wpe, wpf) in lat36["sq_bonds"]:
        idx = len(bonds)
        bonds.append({"u": i, "v": j, "type": "sq",
                      "D": {"D": np.zeros(3), "perp": dp, "s": ds, "ns": dns}, "wpe": float(wpe), "wpf": float(wpf)})
        emap[(i, j)] = (idx, +1.0); emap[(j, i)] = (idx, -1.0)
    adj = {i: [] for i in range(N36)}
    for idx, b in enumerate(bonds):
        adj[b["u"]].append((b["v"], idx, +1.0)); adj[b["v"]].append((b["u"], idx, -1.0))
    tris = sorted({tuple(sorted((b["u"], b["v"], w))) for b in bonds
                   for w in ({x for (x, _, _) in adj[b["u"]]} & {x for (x, _, _) in adj[b["v"]]})})
    sqs = set()
    for a in range(N36):
        for (b, _, _) in adj[a]:
            for (c, _, _) in adj[b]:
                if c == a: continue
                for (d, _, _) in adj[c]:
                    if d in (a, b) or (d, a) not in emap: continue
                    cyc = [a, b, c, d]
                    forms = [tuple(cyc[s:] + cyc[:s]) for s in range(4)] + [
                        (cyc[s], cyc[(s - 1) % 4], cyc[(s - 2) % 4], cyc[(s - 3) % 4]) for s in range(4)]
                    sqs.add(min(forms))
    sqs = sorted(sqs)
    assert len(tris) == 36 and len(sqs) == 36
    gD = lambda u, v, m: emap[(u, v)][1] * bonds[emap[(u, v)][0]]["D"][m]
    gW = lambda u, v: (bonds[emap[(u, v)][0]]["wpe"], bonds[emap[(u, v)][0]]["wpf"])

    modes = ["D", "perp", "s", "ns"]
    htse = {}
    print("  [Theorem 5B, Exact infinite-lattice O(beta^2) HTSE]:")
    for ia in range(4):
        for ib in range(ia, 4):
            ma, mb = modes[ia], modes[ib]
            fac = 1.0 if ma == mb else 2.0
            dNz = dNxy = dPe = dPf = 0.0
            for b in bonds:
                va, vb = b["D"][ma], b["D"][mb]
                dxy = fac * (va[0] * vb[0] + va[1] * vb[1]); dz = fac * (va[2] * vb[2]); dall = dxy + dz
                if b["type"] == "sq":
                    dNz += k_Nafz * dall; dNxy += k_Nafz * dall; dPe += k_P1 * dall; dPf += k_P1 * dall
                else:
                    dNz += k_Nfmz * dz + k_Nfmx * dxy; dNxy += k_Nfmz * (0.5 * dxy) + k_Nfmx * (dz + 0.5 * dxy)
            for i in range(N36):
                nb = adj[i]
                for p1 in range(len(nb)):
                    j, idx1, s1 = nb[p1]
                    for p2 in range(p1 + 1, len(nb)):
                        k, idx2, s2 = nb[p2]
                        v1a, v2b = s1 * bonds[idx1]["D"][ma], s2 * bonds[idx2]["D"][mb]
                        v1b, v2a = s1 * bonds[idx1]["D"][mb], s2 * bonds[idx2]["D"][ma]
                        if ma == mb:
                            dxy, dz = v1a[0] * v2b[0] + v1a[1] * v2b[1], v1a[2] * v2b[2]
                        else:
                            dxy = (v1a[0] * v2b[0] + v1a[1] * v2b[1]) + (v1b[0] * v2a[0] + v1b[1] * v2a[1])
                            dz = v1a[2] * v2b[2] + v1b[2] * v2a[2]
                        ejk = neel36[j] * neel36[k]
                        dNz += k_N_cx * ejk * dxy; dNxy += k_N_cx * ejk * (dz + 0.5 * dxy)
                        d1q = fac * float(np.dot(bonds[idx1]["D"][ma], bonds[idx1]["D"][mb]))
                        d2q = fac * float(np.dot(bonds[idx2]["D"][ma], bonds[idx2]["D"][mb]))
                        dPe += k_P_self2 * (d1q * bonds[idx2]["wpe"]**2 + d2q * bonds[idx1]["wpe"]**2)
                        dPf += k_P_self2 * (d1q * bonds[idx2]["wpf"]**2 + d2q * bonds[idx1]["wpf"]**2)
            for (a, b, c) in tris:
                for (v0, v1, v2) in [(a, b, c), (b, c, a), (c, a, b)]:
                    d12q = fac * float(np.dot(gD(v1, v2, ma), gD(v1, v2, mb)))
                    w01e, w01f = gW(v0, v1); w02e, w02f = gW(v0, v2); w12e, w12f = gW(v1, v2)
                    dPe += c_T1 * d12q * (w01e * w02e); dPf += c_T1 * d12q * (w01f * w02f)
                    vAa, vBb = gD(v0, v1, ma), gD(v1, v2, mb); vAb, vBa = gD(v0, v1, mb), gD(v1, v2, ma)
                    dAB = float(np.dot(vAa, vBb)) if ma == mb else float(np.dot(vAa, vBb) + np.dot(vAb, vBa))
                    dPe += c_T4 * dAB * (w02e**2) + c_T3 * dAB * (w01e * w02e + w12e * w02e)
                    dPf += c_T4 * dAB * (w02f**2) + c_T3 * dAB * (w01f * w02f + w12f * w02f)
            for (a, b, c, d) in sqs:
                cyc = [a, b, c, d]
                for s in range(4):
                    p0, p1, p2, p3 = cyc[s], cyc[(s + 1) % 4], cyc[(s + 2) % 4], cyc[(s + 3) % 4]
                    v1a, v2b = gD(p0, p1, ma), gD(p1, p2, mb); v1b, v2a = gD(p0, p1, mb), gD(p1, p2, ma)
                    dA = float(np.dot(v1a, v2b)) if ma == mb else float(np.dot(v1a, v2b) + np.dot(v1b, v2a))
                    w23e, w23f = gW(p2, p3); w30e, w30f = gW(p3, p0)
                    dPe += c_Sadj * dA * (w23e * w30e); dPf += c_Sadj * dA * (w23f * w30f)
                for s in range(2):
                    p0, p1, p2, p3 = cyc[s], cyc[(s + 1) % 4], cyc[(s + 2) % 4], cyc[(s + 3) % 4]
                    v1a, v2b = gD(p0, p1, ma), gD(p2, p3, mb); v1b, v2a = gD(p0, p1, mb), gD(p2, p3, ma)
                    dO = float(np.dot(v1a, v2b)) if ma == mb else float(np.dot(v1a, v2b) + np.dot(v1b, v2a))
                    w12e, w12f = gW(p1, p2); w30e, w30f = gW(p3, p0)
                    dPe += c_Sopp * dO * (w12e * w30e); dPf += c_Sopp * dO * (w12f * w30f)
            fNz, fNxy, fPe, fPf = dNz / (N36 * 0.25), dNxy / (N36 * 0.25), dPe / (N36 * 0.375), dPf / (N36 * 0.375)
            D1, D2, D3 = (fNz + 2 * fNxy) / 3 - 0.5 * (fPe + fPf), fNz - fNxy, fPe - fPf
            htse[(ma, mb)] = (D1, D2, D3)
            if any(abs(x) > 1e-12 for x in (D1, D2, D3)):
                fr = lambda x: str(Fraction(x).limit_denominator(1000))
                print(f"              {ma:4s}*{mb:4s}: D1={fr(D1):>6s}, D2={fr(D2):>6s}, D3={fr(D3):>6s}")
    assert abs(htse[("perp", "perp")][1] - 0.25) < 1e-12
    assert abs(htse[("D", "D")][2] - 1.0 / 72.0) < 1e-12 and abs(htse[("D", "s")][2] + 1.0 / 18.0) < 1e-12

    # --- Theorem 6: Exact Gauge Potential & Winding Decomposition of D'_s and D'_ns ---
    def th_ns(x, y):
        cx, cy, rx, ry = x // 2, y // 2, x % 2, y % 2
        b = {(0, 0): [0, 0, 0], (1, 0): [S2, S2, 0], (1, 1): [0, 0, 0], (0, 1): [-S2, -S2, 0]}[(rx, ry)]
        return np.array(b, float) + np.array([2 * S2 * cx, -2 * S2 * cy, 0.0])
    def th_s(x, y):
        cx, cy, rx, ry = x // 2, y // 2, x % 2, y % 2
        b = {(0, 0): [0, 0, 0], (1, 0): [S2, -S2, 0], (0, 1): [S2, -S2, 0], (1, 1): [2 * S2, -2 * S2, 0]}[(rx, ry)]
        return np.array(b, float) + np.array([2 * S2 * cx, -2 * S2 * cy, 0.0])
    err_g = 0.0
    for x in range(-3, 3):
        for y in range(-3, 3):
            for dx, dy in [(1, 0), (0, 1)]:
                _, ds, dns, _, _ = get_sq_bond_info((x, y), (x + dx, y + dy))
                err_g = max(err_g, float(np.max(np.abs((th_ns(x, y) - th_ns(x + dx, y + dy)) - dns))))
                err_g = max(err_g, float(np.max(np.abs((th_s(x, y) - th_s(x + dx, y + dy)) - ds))))
    err_g = max(err_g, float(np.max(np.abs(th_ns(0, 0) - th_ns(1, 1)))))
    err_g = max(err_g, float(np.max(np.abs(th_ns(2, 1) - th_ns(1, 2)))))
    err_g = max(err_g, float(np.max(np.abs((th_s(0, 0) - th_s(1, 1)) - (-2.0 * np.array([S2, -S2, 0]))))))
    err_g = max(err_g, float(np.max(np.abs((th_s(2, 1) - th_s(1, 2)) - (-2.0 * np.array([-S2, -S2, 0]))))))
    assert err_g < 1e-14
    print(f"  [Theorem 6] Exact gauge potentials theta_ns & theta_s verified on Z^2 (err = {err_g:.2e}).")


def verify_dipolar_mcclarty_and_piflux():
    print("\n==============================================================================")
    print("SECTION B: EXACT 2D/3D DIPOLAR SUMS, MCCLARTY J_zz SIGN, & PI-FLUX BENCHMARK")
    print("==============================================================================")
    # 1. Converged 2D & 3D dipolar lattice sums for SrCu2(BO3)2 (I-42m)
    a, c, x_cu, z_cu = 8.99, 6.648, 0.114, 0.288
    pref = 0.05368186
    ga, gc = 2.05, 2.28
    # 8 Cu sites in conventional I-42m unit cell (layer 0: z ~ 0.25, layer 1: z ~ 0.75)
    # Wait: use exact Wyckoff 8i basis:
    # Layer 0 (z = z_cu, 0.5-z_cu):
    #   A1=(x,x,z), A2=(-x,-x,z) [Neel +1], B1=(0.5+x,0.5-x,0.5-z), B2=(0.5-x,0.5+x,0.5-z) [Neel -1]
    # Layer 1 (body-centered +(0.5,0.5,0.5)):
    #   A1'=(0.5+x,0.5+x,0.5+z), A2'=(0.5-x,0.5-x,0.5+z), B1'=(x,-x,1-z), B2'=(-x,x,1-z)
    #   For AF c-stacking: layer 1 has opposite Neel sign on vertically nearest Cu (B1' above A1 -> Neel -1, so A' has +1, B' has -1? Wait:
    #   Check distance from A1=(0.114,0.114,0.288) to layer 1:
    #     B1'=(0.114,-0.114,0.712): dx=0, dy=-0.228a, dz=0.424c -> r=3.485 A (NEAREST INTERLAYER BOND!)
    #     B2'=(-0.114,0.114,0.712): dx=-0.228a, dy=0, dz=0.424c -> r=3.485 A!
    #   In AF c-stacking (Fogh2024PRL J_c > 0), nearest interlayer pair A1-B1' is ANTIPARALLEL (eps = -1)!
    #   Since A1 has +1, B1' & B2' have -1, and A1' & A2' have +1!
    r0 = np.array([x_cu * a, x_cu * a, z_cu * c])
    layer0 = [
        (np.array([+x_cu, +x_cu, z_cu]), +1),
        (np.array([-x_cu, -x_cu, z_cu]), +1),
        (np.array([0.5 + x_cu, 0.5 - x_cu, 0.5 - z_cu]), -1),
        (np.array([0.5 - x_cu, 0.5 + x_cu, 0.5 - z_cu]), -1),
    ]
    layer1_af = [
        (np.array([0.5 + x_cu, 0.5 + x_cu, 0.5 + z_cu]), +1),
        (np.array([0.5 - x_cu, 0.5 - x_cu, 0.5 + z_cu]), +1),
        (np.array([+x_cu, -x_cu, 1.0 - z_cu]), -1),
        (np.array([-x_cu, +x_cu, 1.0 - z_cu]), -1),
    ]
    R_cut = 150.0
    nxy = int(math.ceil(R_cut / a)) + 1
    jzz_2d = jxy_2d = 0.0
    j_dim = j_sq = 0.0
    for nx in range(-nxy, nxy + 1):
        for ny in range(-nxy, nxy + 1):
            for (fb, eps) in layer0:
                dr = np.array([(nx + fb[0]) * a, (ny + fb[1]) * a, fb[2] * c]) - r0
                r = float(np.linalg.norm(dr))
                if r < 1e-6 or r > R_cut:
                    continue
                rz2 = (dr[2] / r)**2
                mzz = pref * (gc**2) * (1.0 - 3.0 * rz2) / (r**3)
                mxy = pref * (ga**2) * (-0.5 + 1.5 * rz2) / (r**3)
                jzz_2d += eps * mzz
                jxy_2d += eps * mxy
                if r < 3.0:
                    j_dim += eps * (mzz - mxy)
                elif r < 5.2:
                    j_sq += eps * (mzz - mxy)
    ax_2d = jzz_2d - jxy_2d
    ax_tail = ax_2d - j_dim - j_sq

    # 3D interlayer (adjacent + distant layers within spherical cutoff R_cut_3d = 100 A)
    R3 = 100.0
    nx3, nz3 = int(math.ceil(R3 / a)) + 1, int(math.ceil(R3 / c)) + 1
    ax_inter = 0.0
    for nz in range(-nz3, nz3 + 1):
        for nx in range(-nx3, nx3 + 1):
            for ny in range(-nx3, nx3 + 1):
                for lay, l_idx in [(layer0, 0), (layer1_af, 1)]:
                    if nz == 0 and l_idx == 0:
                        continue
                    for (fb, eps) in lay:
                        dr = np.array([(nx + fb[0]) * a, (ny + fb[1]) * a, (nz + fb[2]) * c]) - r0
                        r = float(np.linalg.norm(dr))
                        if r < 1e-6 or r > R3:
                            continue
                        rz2 = (dr[2] / r)**2
                        mzz = pref * (gc**2) * (1.0 - 3.0 * rz2) / (r**3)
                        mxy = pref * (ga**2) * (-0.5 + 1.5 * rz2) / (r**3)
                        ax_inter += eps * (mzz - mxy)
    print(f"  [2D Dipolar Sum, R=150 A]: J_zz-J_xy = {ax_2d:+.6f} meV (EASY-PLANE!)")
    print(f"    Breakdown: intradimer={j_dim:+.6f} meV (z=1, r=2.899 A), interdimer={j_sq:+.6f} meV (z=4, r=5.142 A), tail={ax_tail:+.6f} meV")
    print(f"  [3D Interlayer AF c-stacking]: {ax_inter:+.6f} meV -> Total 3D = {ax_2d + ax_inter:+.6f} meV (0 at 1st order in pure 2D H_0!)")
    assert abs(ax_2d - 0.006447) < 2e-5 and abs(j_dim - 0.016088) < 2e-5 and abs(j_sq - (-0.011195)) < 2e-5

    # 2. McClarty (2017) single-dimer J_zz sign verification
    S2_ops = build_spin_ops(2)
    dot2 = sum(S2_ops[0][k] @ S2_ops[1][k] for k in range(3))
    szz2 = S2_ops[0][2] @ S2_ops[1][2]
    H_mc = 3.08 * dot2 + 0.024 * szz2
    tx = np.array([-1, 0, 0, 1], complex) / math.sqrt(2)
    tz = np.array([0, 1, 1, 0], complex) / math.sqrt(2)
    dE_mc = float(np.real(np.vdot(tz, H_mc @ tz) - np.vdot(tx, H_mc @ tx)))
    assert abs(dE_mc - (-0.012)) < 1e-12
    print(f"  [McClarty J_zz check]: +0.024*S1^z S2^z gives E(tz)-E(tx,y) = {dE_mc:+.6f} meV (opposite to A_k=diag(J,J,J+Jzz/2)!).")

    # 3. Iqbal pi-flux free-spinon Kubo check (arXiv:2610.25082 Sec. VIII)
    nk_p = 60
    ks_p = (np.arange(nk_p) + 0.5) * (2.0 * np.pi / nk_p)
    KX, KY = np.meshgrid(ks_p, ks_p, indexing="ij")
    kxf, kyf = KX.ravel(), KY.ravel()
    # Exact 4-site 2x2 unit-cell pi-flux Landau gauge: u_x=+1, u_y=(-1)^x
    # Sites: 0=A1(0,0), 1=B1(1,0), 2=B2(0,1), 3=A2(1,1)
    pf_bonds = [
        (0, 1, 0,  0, +1.0, +1.0,  0.0, +1.0),
        (0, 2, 0,  0, -1.0,  0.0, +1.0, +1.0),
        (2, 3, 0,  0, -1.0, +1.0,  0.0, +1.0),
        (3, 1, 0,  0, -1.0,  0.0, +1.0, -1.0),
        (1, 0, 1,  0, -1.0, -1.0,  0.0, +1.0),
        (2, 0, 0,  1, +1.0,  0.0, -1.0, +1.0),
        (1, 3, 0, -1, +1.0,  0.0, -1.0, -1.0),
        (3, 2, 1,  0, +1.0, -1.0,  0.0, +1.0),
    ]
    chi0_pi = 0.23952  # exact pi-flux nearest-neighbor bond amplitude

    def piflux_kubo(dperp_t, T=0.05):
        n_k = len(kxf)
        H_up = np.zeros((n_k, 4, 4), dtype=np.complex128)
        H_dn = np.zeros((n_k, 4, 4), dtype=np.complex128)
        O_cx = np.zeros((n_k, 4, 4), dtype=np.complex128)
        O_cy = np.zeros((n_k, 4, 4), dtype=np.complex128)
        for (i, j, sx_c, sy_c, dp, wcx, wcy, upi) in pf_bonds:
            ph = np.exp(1j * (kxf * sx_c + kyf * sy_c))
            t_ij = -1.0 * upi * ph
            dm_ij = -0.5j * dperp_t * dp * chi0_pi * upi * ph
            H_up[:, i, j] += t_ij + dm_ij; H_up[:, j, i] += np.conj(t_ij + dm_ij)
            H_dn[:, i, j] += t_ij - dm_ij; H_dn[:, j, i] += np.conj(t_ij - dm_ij)
            if wcx != 0.0:
                v = -wcx * upi * ph
                O_cx[:, i, j] += v; O_cx[:, j, i] += np.conj(v)
            if wcy != 0.0:
                v = -wcy * upi * ph
                O_cy[:, i, j] += v; O_cy[:, j, i] += np.conj(v)
        O_pe = -O_cx + O_cy
        O_pf = +O_cx + O_cy
        O_n_arr = np.broadcast_to(np.diag([1.0, -1.0, -1.0, 1.0]).astype(np.complex128), (n_k, 4, 4))
        eu, Uu = np.linalg.eigh(H_up)
        ed, Ud = np.linalg.eigh(H_dn)
        b = 1.0 / T
        fu = 1.0 / (np.exp(np.clip(b * eu, -500, 500)) + 1.0)
        fd = 1.0 / (np.exp(np.clip(b * ed, -500, 500)) + 1.0)

        def bubble(eL, UL, fL, eR, UR, fR, M_op):
            Me = np.einsum("kji,kjl,klm->kim", np.conj(UL), M_op, UR)
            dE = eR[:, None, :] - eL[:, :, None]
            df = fL[:, :, None] - fR[:, None, :]
            sm = np.abs(dE) < 1e-8
            K = np.where(sm, b * fL[:, :, None] * (1.0 - fL[:, :, None]), df / np.where(sm, 1.0, dE))
            return float(np.mean(np.sum(K * np.abs(Me)**2, axis=(1, 2))))

        pe = bubble(eu, Uu, fu, eu, Uu, fu, O_pe) + bubble(ed, Ud, fd, ed, Ud, fd, O_pe)
        pf = bubble(eu, Uu, fu, eu, Uu, fu, O_pf) + bubble(ed, Ud, fd, ed, Ud, fd, O_pf)
        nz = bubble(eu, Uu, fu, eu, Uu, fu, O_n_arr) + bubble(ed, Ud, fd, ed, Ud, fd, O_n_arr)
        nx = bubble(eu, Uu, fu, ed, Ud, fd, O_n_arr) + bubble(ed, Ud, fd, eu, Uu, fu, O_n_arr)
        return {"Pe": pe, "Pf": pf, "Nz": nz, "Nx": nx}

    p0 = piflux_kubo(0.0)
    dp_t = 0.05
    p1 = piflux_kubo(dp_t)
    dp_f = {k: (p1[k] - p0[k]) / (dp_t**2 * p0[k]) for k in p0}
    d1_pf = (dp_f["Nz"] + 2 * dp_f["Nx"]) / 3.0 - 0.5 * (dp_f["Pe"] + dp_f["Pf"])
    d2_pf = dp_f["Nz"] - dp_f["Nx"]
    d3_pf = dp_f["Pe"] - dp_f["Pf"]
    print(f"  [Pi-flux free-spinon Kubo, T/t=0.05] per (D'_perp/t)^2: Delta_1={d1_pf:+.6f}, Delta_2={d2_pf:+.6f} (Iqbal ~+0.014), Delta_3={d3_pf:+.2e}")
    assert abs(d2_pf - 0.01409) < 2e-4 and abs(d3_pf) < 1e-10


# ==============================================================================
# 4. FLATTENED PARALLEL THERMODYNAMIC-LIMIT (N -> inf) DIMER NLCE (UP TO 12 SPINS)
# ==============================================================================

def _eval_open_cluster_single(args):
    cl, Jp, T_list, pert_list = args
    N = cl["N"]
    half_N = N // 2
    betas = 1.0 / np.array(T_list, dtype=np.float64)
    n_T = len(T_list)

    all_st = np.arange(1 << N, dtype=np.uint32)
    pc = np.zeros(1 << N, dtype=np.uint8)
    tmp = all_st.copy()
    for _ in range(N):
        pc += (tmp & 1).astype(np.uint8)
        tmp >>= 1
    st_by_nd = [all_st[pc == nd] for nd in range(half_N + 1)]

    def add_heis(d, o, i, j, c):
        d.append((i, j, c)); o.append((i, j, 0.5 * c)); o.append((j, i, 0.5 * c))
    def add_q20(d, o, i, j, c):
        d.append((i, j, (2.0 / 3.0) * c)); o.append((i, j, -(1.0 / 6.0) * c)); o.append((j, i, -(1.0 / 6.0) * c))
    def add_dmz(o, i, j, c):
        if abs(c) > 1e-15:
            o.append((i, j, 0.5j * c)); o.append((j, i, -0.5j * c))

    H_d, H_o, Pe_d, Pe_o, Pf_d, Pf_o = [], [], [], [], [], []
    Nz_d = [(i, i, float(cl["neel"][i])) for i in range(N)]
    for (i, j, _, dv) in cl["dimer_bonds"]:
        add_heis(H_d, H_o, i, j, 1.0)
        for (pt, eps) in pert_list:
            if pt == "Q_dim": add_q20(H_d, H_o, i, j, eps)
            elif pt == "tVx_D": add_dmz(H_o, i, j, eps * dv[0])
            elif pt == "tVy_D": add_dmz(H_o, i, j, eps * dv[1])
    for (i, j, dp, ds, dns, wpe, wpf) in cl["sq_bonds"]:
        add_heis(H_d, H_o, i, j, Jp)
        add_heis(Pe_d, Pe_o, i, j, float(wpe))
        add_heis(Pf_d, Pf_o, i, j, float(wpf))
        for (pt, eps) in pert_list:
            if pt == "Q_sq": add_q20(H_d, H_o, i, j, eps)
            elif pt == "V_perp": add_dmz(H_o, i, j, eps * dp[2])
            elif pt == "tVx_s": add_dmz(H_o, i, j, eps * ds[0])
            elif pt == "tVy_s": add_dmz(H_o, i, j, eps * ds[1])
            elif pt == "tVx_ns": add_dmz(H_o, i, j, eps * dns[0])
            elif pt == "tVy_ns": add_dmz(H_o, i, j, eps * dns[1])

    def build_m(st, dt, ot):
        dim = len(st)
        use_c = any(abs(np.imag(c)) > 1e-15 for (_, _, c) in ot)
        M = np.zeros((dim, dim), dtype=np.complex128 if use_c else np.float64)
        dv = np.zeros(dim, dtype=M.dtype)
        for (i, j, c) in dt:
            dv += c * (np.where(((st >> i) & 1) == 0, 0.5, -0.5) if i == j
                       else np.where((((st >> i) ^ (st >> j)) & 1) == 0, 0.25, -0.25))
        M[np.arange(dim), np.arange(dim)] = dv
        for (i, j, c) in ot:
            src = np.nonzero((((st >> i) & 1) == 1) & (((st >> j) & 1) == 0))[0]
            if len(src) == 0: continue
            M[np.searchsorted(st, st[src] ^ ((1 << i) | (1 << j))), src] += c
        return M

    blocks, e_min = [], np.inf
    for nd in range(half_N + 1):
        ev, U = eigh(build_m(st_by_nd[nd], H_d, H_o))
        e_min = min(e_min, float(ev[0]))
        blocks.append((ev, U))

    Z = np.zeros(n_T)
    S_O = {k: np.zeros(n_T) for k in ["Pe", "Pf", "Nz", "Nx"]}
    mean_O = {k: np.zeros(n_T) for k in ["Pe", "Pf"]}
    for nd in range(half_N + 1):
        ev, U = blocks[nd]
        E = ev - e_min; wt = 1.0 if nd == half_N else 2.0
        for ti, b in enumerate(betas): Z[ti] += wt * np.sum(np.exp(-b * E))
        for oname, (od, oo) in [("Pe", (Pe_d, Pe_o)), ("Pf", (Pf_d, Pf_o)), ("Nz", (Nz_d, []))]:
            Oe = U.conj().T @ (csr_matrix(build_m(st_by_nd[nd], od, oo)) @ U)
            Osq, dre, dE = np.abs(Oe)**2, np.real(np.diag(Oe)), E[None, :] - E[:, None]
            for ti, b in enumerate(betas):
                w = np.exp(-b * E)
                if oname in mean_O: mean_O[oname][ti] += wt * np.sum(w * dre)
                x = b * dE; sm = np.abs(x) < 1e-6
                K = np.where(sm, b * w[:, None] * (1.0 - 0.5 * x + x**2 / 6.0 - x**3 / 24.0),
                             (w[:, None] - w[None, :]) / np.where(sm, 1.0, dE))
                S_O[oname][ti] += wt * np.sum(K * Osq)
    for nd in range(1, half_N + 1):
        ev_s, U_s = blocks[nd]; ev_d, U_d = blocks[nd - 1]
        Es, Ed = ev_s - e_min, ev_d - e_min
        st_s, st_d = st_by_nd[nd], st_by_nd[nd - 1]
        Np = np.zeros((len(st_d), len(st_s)), dtype=np.float64)
        for i in range(N):
            src = np.nonzero(((st_s >> i) & 1) == 1)[0]
            if len(src) == 0: continue
            Np[np.searchsorted(st_d, st_s[src] ^ (1 << i)), src] += cl["neel"][i]
        Npsq = np.abs(U_d.conj().T @ (csr_matrix(Np) @ U_s))**2
        dE = Es[None, :] - Ed[:, None]
        for ti, b in enumerate(betas):
            ws, wd = np.exp(-b * Es), np.exp(-b * Ed)
            x = b * dE; sm = np.abs(x) < 1e-6
            K = np.where(sm, b * wd[:, None] * (1.0 - 0.5 * x + x**2 / 6.0 - x**3 / 24.0),
                         (wd[:, None] - ws[None, :]) / np.where(sm, 1.0, dE))
            S_O["Nx"][ti] += np.sum(K * Npsq)
    chi = {k: S_O[k] / Z for k in S_O}
    for k in ["Pe", "Pf"]:
        chi[k] -= betas * (mean_O[k] / Z)**2
    return chi


def _nlce_worker(job):
    tag, args = job
    return tag, _eval_open_cluster_single(args)


def run_parallel_nlce(Jp=0.79, T_list=(0.15, 0.30, 0.50), max_workers=16):
    """Flattened-parallel rectangle dimer NLCE up to 6 dimers (12 spins), exploiting S4: (m,n;B) == (n,m;A)."""
    rects = [(m, n) for m in range(1, 7) for n in range(1, 7) if m * n <= 6]
    eps1, eps2 = 2e-4, 2e-3
    pert_specs = [
        ("H0", []),
        ("Q_dim+", [("Q_dim", +eps1)]), ("Q_dim-", [("Q_dim", -eps1)]),
        ("Q_sq+", [("Q_sq", +eps1)]), ("Q_sq-", [("Q_sq", -eps1)]),
        ("V_perp", [("V_perp", eps2)]),
        ("Dx", [("tVx_D", eps2)]), ("Dy", [("tVy_D", eps2)]),
        ("sx", [("tVx_s", eps2)]), ("sy", [("tVy_s", eps2)]),
        ("nsx", [("tVx_ns", eps2)]), ("nsy", [("tVy_ns", eps2)]),
        ("Dsx", [("tVx_D", eps2), ("tVx_s", eps2)]), ("Dsy", [("tVy_D", eps2), ("tVy_s", eps2)]),
        ("Dnsx", [("tVx_D", eps2), ("tVx_ns", eps2)]), ("Dnsy", [("tVy_D", eps2), ("tVy_ns", eps2)]),
        ("snsx", [("tVx_s", eps2), ("tVx_ns", eps2)]), ("snsy", [("tVy_s", eps2), ("tVy_ns", eps2)]),
    ]
    # Verify S4 equivalence (1,3;B) == (3,1;A) explicitly!
    c_13B = _eval_open_cluster_single((build_open_dimer_cluster([(1, v) for v in range(3)]), Jp, T_list, [("V_perp", eps2)]))
    c_31A = _eval_open_cluster_single((build_open_dimer_cluster([(u, 0) for u in range(3)]), Jp, T_list, [("V_perp", eps2)]))
    assert max(float(np.max(np.abs(c_13B[k] - c_31A[k]))) for k in c_13B) < 1e-10

    jobs = []
    for (m, n) in rects:
        clA = build_open_dimer_cluster([(u, v) for u in range(m) for v in range(n)])
        for pname, plist in pert_specs:
            jobs.append(((m, n, pname), (clA, Jp, T_list, plist)))

    res = {}
    ctx = mp.get_context("spawn")
    with ProcessPoolExecutor(max_workers=max_workers, mp_context=ctx) as ex:
        for fut in as_completed([ex.submit(_nlce_worker, j) for j in jobs]):
            tag, val = fut.result()
            res[tag] = val

    # Assemble A-corner raw entries, then symmetrize f(m,n) = 0.5*(A(m,n) + A(n,m)) = 0.5*(A(m,n) + B(m,n))!
    keys = ["chi0", "Q_dim", "Q_sq", "perp_perp", "D_D", "s_s", "ns_ns", "D_s", "D_ns", "s_ns"]
    dataA = {}
    for (m, n) in rects:
        ent = {k: {o: np.zeros(len(T_list)) for o in ["Pe", "Pf", "Nz", "Nxy"]} for k in keys}
        g = lambda p: res[(m, n, p)]
        c0 = g("H0")
        for o, k0 in [("Pe", "Pe"), ("Pf", "Pf"), ("Nz", "Nz"), ("Nxy", "Nx")]:
            ent["chi0"][o] = c0[k0]
            ent["Q_dim"][o] = (g("Q_dim+")[k0] - g("Q_dim-")[k0]) / (2.0 * eps1)
            ent["Q_sq"][o] = (g("Q_sq+")[k0] - g("Q_sq-")[k0]) / (2.0 * eps1)
            ent["perp_perp"][o] = (g("V_perp")[k0] - c0[k0]) / (eps2**2)
        for mode in ["D", "s", "ns"]:
            cx, cy = g(f"{mode}x"), g(f"{mode}y")
            k = f"{mode}_{mode}"
            for o in ["Pe", "Pf"]:
                ent[k][o] = ((cx[o] - c0[o]) + (cy[o] - c0[o])) / (eps2**2)
            ent[k]["Nz"] = ((cx["Nx"] - c0["Nx"]) + (cy["Nx"] - c0["Nx"])) / (eps2**2)
            ent[k]["Nxy"] = 0.5 * ((cx["Nz"] - c0["Nz"]) + (cx["Nx"] - c0["Nx"])
                                   + (cy["Nz"] - c0["Nz"]) + (cy["Nx"] - c0["Nx"])) / (eps2**2)
        for (a, b) in [("D", "s"), ("D", "ns"), ("s", "ns")]:
            cx, cy = g(f"{a}{b}x"), g(f"{a}{b}y")
            dx = {o: (cx[o] - g(f"{a}x")[o] - g(f"{b}x")[o] + c0[o]) / (eps2**2) for o in c0}
            dy = {o: (cy[o] - g(f"{a}y")[o] - g(f"{b}y")[o] + c0[o]) / (eps2**2) for o in c0}
            k = f"{a}_{b}"
            for o in ["Pe", "Pf"]:
                ent[k][o] = dx[o] + dy[o]
            ent[k]["Nz"] = dx["Nx"] + dy["Nx"]
            ent[k]["Nxy"] = 0.5 * (dx["Nz"] + dx["Nx"] + dy["Nz"] + dy["Nx"])
        dataA[(m, n)] = ent

    data = {(m, n): {k: {o: 0.5 * (dataA[(m, n)][k][o] + dataA[(n, m)][k][o])
                         for o in ["Pe", "Pf", "Nz", "Nxy"]} for k in keys} for (m, n) in rects}

    def nsum(max_d, key, obs):
        tot = np.zeros(len(T_list))
        for (m, n) in rects:
            if m * n > max_d: continue
            w = np.zeros(len(T_list))
            for a, ca in [(0, 1), (1, -2), (2, 1)]:
                for b, cb in [(0, 1), (1, -2), (2, 1)]:
                    if m - a >= 1 and n - b >= 1:
                        w += (ca * cb) * data[(m - a, n - b)][key][obs]
            tot += w
        return tot

    out = {"T_list": np.array(T_list), "ord6": {}}
    c0_6 = {o: nsum(6, "chi0", o) for o in ["Pe", "Pf", "Nz", "Nxy"]}
    out["chi0_6"] = c0_6
    for k in keys[1:]:
        out["ord6"][k] = {o: nsum(6, k, o) / c0_6[o] for o in ["Pe", "Pf", "Nz", "Nxy"]}
    return out


# ==============================================================================
# 5. MATERIAL BUDGET & GAUGE-BASIS HELPERS
# ==============================================================================

def D123(dct, is_lin=False):
    nx = dct["Nx"] if is_lin else dct["Nxy"]
    nz, pe, pf = dct["Nz"], dct["Pe"], dct["Pf"]
    return (nz + 2.0 * nx) / 3.0 - 0.5 * (pe + pf), nz - nx, pe - pf


def to_gauge_basis(dm):
    out = {("perp", "perp"): dm[("perp", "perp")], ("D", "D"): dm[("D", "D")]}
    for p in [("Del", "Del"), ("Sig", "Sig"), ("Del", "Sig"), ("D", "Del"), ("D", "Sig")]:
        out[p] = {}
    for o in ["Pe", "Pf", "Nxy", "Nz"]:
        css, cnn, csn = dm[("s", "s")][o], dm[("ns", "ns")][o], dm[("s", "ns")][o]
        cds, cdn = dm[("D", "s")][o], dm[("D", "ns")][o]
        out[("Del", "Del")][o] = css + cnn - csn
        out[("Sig", "Sig")][o] = css + cnn + csn
        out[("Del", "Sig")][o] = 2.0 * (css - cnn)
        out[("D", "Del")][o] = cds - cdn
        out[("D", "Sig")][o] = cds + cdn
    return out


def eval_budget(ds, J_meV, D_meV, Dp_perp, Dp_s, Dp_ns, sym_mode="KSEA"):
    Jp_meV = ds["Jp"] * J_meV
    dv = {"D": D_meV / J_meV, "perp": Dp_perp / J_meV, "s": Dp_s / J_meV, "ns": Dp_ns / J_meV}
    parts = {}
    for (a, b) in [("perp", "perp"), ("D", "D"), ("s", "s"), ("ns", "ns"), ("D", "s"), ("D", "ns"), ("s", "ns")]:
        parts[f"DM_{a}*{b}"] = np.array(D123(ds["dm"][(a, b)], False)) * (dv[a] * dv[b])

    G_dim_ksea = -(D_meV**2) / (4.0 * J_meV)
    G_sq_ksea = (Dp_perp**2 - 0.5 * (Dp_s**2 + Dp_ns**2)) / (2.0 * Jp_meV)
    qdim = np.array(D123(ds["lin"]["Q_dim"], True))
    qsq = np.array(D123(ds["lin"]["Q_sq"], True))
    qdip = np.array(D123(ds["lin"]["Q_dip"], True))
    qdip_nn = np.array(D123(ds["lin"]["Q_dip_nn"], True))
    vdip_iso = np.array(D123(ds["lin"]["V_dip_iso"], True))

    if sym_mode == "KSEA":
        parts["SYM_KSEA_dim"] = qdim * (G_dim_ksea / J_meV)
        parts["SYM_KSEA_sq"] = qsq * (G_sq_ksea / J_meV)
        parts["DIP_2D_ax"] = qdip / J_meV
        parts["DIP_2D_iso"] = vdip_iso / J_meV
    elif sym_mode == "McC_plus":
        parts["SYM_McC_dim(+0.024)"] = qdim * (+0.024 / J_meV)
        parts["SYM_KSEA_sq"] = qsq * (G_sq_ksea / J_meV)
        parts["DIP_2D_ax(excl_dim)"] = (qdip - qdip_nn) / J_meV
        parts["DIP_2D_iso"] = vdip_iso / J_meV
    elif sym_mode == "McC_minus":
        parts["SYM_McC_dim(-0.024)"] = qdim * (-0.024 / J_meV)
        parts["SYM_KSEA_sq"] = qsq * (G_sq_ksea / J_meV)
        parts["DIP_2D_ax(excl_dim)"] = (qdip - qdip_nn) / J_meV
        parts["DIP_2D_iso"] = vdip_iso / J_meV

    dm_tot = sum(v for k, v in parts.items() if k.startswith("DM_"))
    sym_tot = sum(v for k, v in parts.items() if not k.startswith("DM_"))
    return parts, dm_tot, sym_tot, dm_tot + sym_tot


# ==============================================================================
# 6. MAIN DRIVER
# ==============================================================================

def main():
    t_all = time.time()
    verify_theorems_1_to_6()
    verify_dipolar_mcclarty_and_piflux()

    # --- SECTION C: EXACT MANY-BODY ED (N=8, N=16, N=20) ---
    print("\n==============================================================================")
    print("SECTION C: EXACT MANY-BODY SUSCEPTIBILITIES ON N=8, N=16, AND N=20 TORI")
    print("==============================================================================")
    # N=8 exact full ED at J'/J=0.79, T/J=0.03
    lat8 = build_ss_torus([2, 2], [-2, 2])
    p8, ch8 = build_translation_perms(lat8)
    sec8 = build_sz_momentum_bases(8, p8, ch8)
    t8 = make_bond_terms(lat8)
    H0_8 = combine_terms((1.0, t8["H_J"]), (0.79, t8["H_Jp"]))
    O8 = {"Pe": t8["Pe"], "Pf": t8["Pf"], "Nz": t8["Nz"]}
    c0_8, _, _ = compute_full_ed_chi(sec8, ch8, lat8["neel_signs"], H0_8, O8, [0.03], 8)
    e1, e2 = 2e-4, 2e-3
    lin8 = {}
    for vn in ["Q_dim", "Q_sq", "Q_dip", "Q_dip_nn", "V_dip_iso"]:
        cp, _, _ = compute_full_ed_chi(sec8, ch8, lat8["neel_signs"], combine_terms((1.0, H0_8), (+e1, t8[vn])), O8, [0.03], 8)
        cm, _, _ = compute_full_ed_chi(sec8, ch8, lat8["neel_signs"], combine_terms((1.0, H0_8), (-e1, t8[vn])), O8, [0.03], 8)
        lin8[vn] = {k: float((cp[k][0] - cm[k][0]) / (2 * e1 * c0_8[k][0])) for k in c0_8}
    dm8 = {}
    cp, _, _ = compute_full_ed_chi(sec8, ch8, lat8["neel_signs"], combine_terms((1.0, H0_8), (e2, t8["V_perp"])), O8, [0.03], 8)
    cp_d = {k: float((cp[k][0] - c0_8[k][0]) / (e2**2 * c0_8[k][0])) for k in c0_8}
    dm8[("perp", "perp")] = {"Pe": cp_d["Pe"], "Pf": cp_d["Pf"], "Nxy": cp_d["Nx"], "Nz": cp_d["Nz"]}
    s8_cache = {}
    for tn, pn in [("tVx_D", "D"), ("tVx_s", "s"), ("tVx_ns", "ns")]:
        cs, _, _ = compute_full_ed_chi(sec8, ch8, lat8["neel_signs"], combine_terms((1.0, H0_8), (e2, t8[tn])), O8, [0.03], 8)
        s8_cache[tn] = cs
        ca = {k: float((cs[k][0] - c0_8[k][0]) / (e2**2 * c0_8[k][0])) for k in c0_8}
        dm8[(pn, pn)] = {"Pe": 2 * ca["Pe"], "Pf": 2 * ca["Pf"], "Nxy": ca["Nz"] + ca["Nx"], "Nz": 2 * ca["Nx"]}
    for ta, tb, pa, pb in [("tVx_D", "tVx_s", "D", "s"), ("tVx_D", "tVx_ns", "D", "ns"), ("tVx_s", "tVx_ns", "s", "ns")]:
        cab, _, _ = compute_full_ed_chi(sec8, ch8, lat8["neel_signs"], combine_terms((1.0, H0_8), (e2, t8[ta]), (e2, t8[tb])), O8, [0.03], 8)
        ca = {k: float((cab[k][0] - s8_cache[ta][k][0] - s8_cache[tb][k][0] + c0_8[k][0]) / (e2**2 * c0_8[k][0])) for k in c0_8}
        dm8[(pa, pb)] = {"Pe": 2 * ca["Pe"], "Pf": 2 * ca["Pf"], "Nxy": ca["Nz"] + ca["Nx"], "Nz": 2 * ca["Nx"]}
    ds8 = {"N": 8, "Jp": 0.79, "chi0": {k: float(c0_8[k][0]) for k in c0_8}, "lin": lin8, "dm": dm8}

    # N=16 exact T -> 0 SPD-CG across J'/J in {0.75, 0.77, 0.79, 0.80, 0.82, 0.85} (ONE shared pool!)
    t0 = time.time()
    ds16_map = run_T0_batch((4, 0), (0, 4), [0.75, 0.77, 0.79, 0.80, 0.82, 0.85], max_workers=16, extra_check_jp=0.79)
    print(f"  N=16 T->0 SPD-CG (6 J'/J values) done in {time.time()-t0:.1f}s "
          f"(J'/J=0.79: E0={ds16_map[0.79]['E0']:.6f}, gap1={ds16_map[0.79]['gap1']:.4f}, "
          f"SU2={ds16_map[0.79]['checks']['su2_err']:.1e}, step={ds16_map[0.79]['checks']['step_rel']:.1e}).")

    # N=20 exact T -> 0 SPD-CG across J'/J in {0.77, 0.79, 0.80, 0.82} (ONE shared pool!)
    t0 = time.time()
    ds20_map = run_T0_batch((4, 2), (-2, 4), [0.77, 0.79, 0.80, 0.82], max_workers=16, extra_check_jp=0.79)
    print(f"  N=20 T->0 SPD-CG (4 J'/J values, dim=1,048,576) done in {time.time()-t0:.1f}s "
          f"(J'/J=0.79: E0={ds20_map[0.79]['E0']:.6f}, gap1={ds20_map[0.79]['gap1']:.4f}, "
          f"SU2={ds20_map[0.79]['checks']['su2_err']:.1e}, S4={ds20_map[0.79]['checks']['s4_s']:.1e}).")

    # Verify N=20 chiral-torus <0|Pe|0> vs N=16 <0|Pe|0>=0 and Pe perp Pf!
    lat20 = build_ss_torus([4, 2], [-2, 4])
    p20, ch20 = build_translation_perms(lat20)
    sec20_0 = build_sz_momentum_bases(20, p20, ch20, sz_max=0)
    t20 = make_bond_terms(lat20)
    H20_0 = build_k_csr(sec20_0[10], 0, ch20, *combine_terms((1.0, t20["H_J"]), (0.79, t20["H_Jp"])))
    ev20, U20 = eigsh(H20_0, k=2, which="SA", tol=1e-13)
    psi20 = U20[:, np.argmin(ev20)]
    pe_bias20 = float(np.real(np.vdot(psi20, build_k_csr(sec20_0[10], 0, ch20, *t20["Pe"]) @ psi20)))
    pf_bias20 = float(np.real(np.vdot(psi20, build_k_csr(sec20_0[10], 0, ch20, *t20["Pf"]) @ psi20)))
    print(f"  N=20 chiral-torus check: <0|Pe|0>={pe_bias20:+.6f} (broken sigma_xy), <0|Pf|0>={pf_bias20:+.2e} (exact 0 by S4).")
    assert abs(abs(pe_bias20) - 0.458391) < 1e-4 and abs(pf_bias20) < 1e-12

    ds16, ds20 = ds16_map[0.79], ds20_map[0.79]
    print("\n  Finite-size scaling at J'/J=0.79 (N=8, 16, 20):")
    qsq16 = ds16["lin"]["Q_sq"]["Nz"] - ds16["lin"]["Q_sq"]["Nx"]
    qsq20 = ds20["lin"]["Q_sq"]["Nz"] - ds20["lin"]["Q_sq"]["Nx"]
    for lab, fn in [
        ("chi0_Pe/N",   lambda s: s["chi0"]["Pe"] / s["N"]),
        ("chi0_Pf/N",   lambda s: s["chi0"]["Pf"] / s["N"]),
        ("chi0_N/N",    lambda s: s["chi0"]["Nz"] / s["N"]),
        ("Q_dim D2",    lambda s: s["lin"]["Q_dim"]["Nz"] - s["lin"]["Q_dim"]["Nx"]),
        ("Q_sq  D2",    lambda s: s["lin"]["Q_sq"]["Nz"] - s["lin"]["Q_sq"]["Nx"]),
        ("Q_dip D2",    lambda s: s["lin"]["Q_dip"]["Nz"] - s["lin"]["Q_dip"]["Nx"]),
        ("Vdip_iso D1", lambda s: D123(s["lin"]["V_dip_iso"], True)[0]),
        ("Vdip_iso D3", lambda s: D123(s["lin"]["V_dip_iso"], True)[2]),
        ("perp^2 D1",   lambda s: D123(s["dm"][("perp", "perp")])[0]),
        ("perp^2 D2",   lambda s: D123(s["dm"][("perp", "perp")])[1]),
        ("perp^2 D3",   lambda s: D123(s["dm"][("perp", "perp")])[2]),
        ("D^2    D2",   lambda s: D123(s["dm"][("D", "D")])[1]),
        ("D*ns   D2",   lambda s: D123(s["dm"][("D", "ns")])[1]),
        ("s*ns   D2",   lambda s: D123(s["dm"][("s", "ns")])[1]),
    ]:
        v8, v16, v20 = fn(ds8), fn(ds16), fn(ds20)
        print(f"    {lab:13s}: N=8 {v8:+10.5f} | N=16 {v16:+10.5f} | N=20 {v20:+10.5f}")
    assert ds8["dm"][("perp", "perp")]["Nz"] - ds8["dm"][("perp", "perp")]["Nxy"] > 5.7
    assert abs((ds16["dm"][("perp", "perp")]["Nz"] - ds16["dm"][("perp", "perp")]["Nxy"]) - 11.11656) < 1e-3
    assert abs((ds20["dm"][("perp", "perp")]["Nz"] - ds20["dm"][("perp", "perp")]["Nxy"]) - 11.34469) < 1e-3

    # --- SECTION D: THERMODYNAMIC-LIMIT (N -> inf) RECTANGLE DIMER NLCE (UP TO 12 SPINS) ---
    print("\n==============================================================================")
    print("SECTION D: THERMODYNAMIC-LIMIT (N->inf) DIMER NLCE (UP TO 6 DIMERS = 12 SPINS)")
    print("==============================================================================")
    t0 = time.time()
    nlce = run_parallel_nlce(0.79, (0.15, 0.30, 0.50), max_workers=16)
    print(f"  Full 6-dimer (12-spin) parallel NLCE done in {time.time()-t0:.1f}s.")
    for ti, T in enumerate(nlce["T_list"]):
        o6 = nlce["ord6"]
        pp_d1, pp_d2, pp_d3 = D123({o: o6["perp_perp"][o][ti] for o in ["Pe", "Pf", "Nxy", "Nz"]})
        dd_d2 = o6["D_D"]["Nz"][ti] - o6["D_D"]["Nxy"][ti]
        dns_pe = o6["D_ns"]["Pe"][ti]
        sns_pe = o6["s_ns"]["Pe"][ti]
        qsq_d2 = o6["Q_sq"]["Nz"][ti] - o6["Q_sq"]["Nxy"][ti]
        qdm_d2 = o6["Q_dim"]["Nz"][ti] - o6["Q_dim"]["Nxy"][ti]
        print(f"  NLCE(ord=6) T/J={T:.2f}: Q_dim D2={qdm_d2:+.4f}, Q_sq D2={qsq_d2:+.4f} | "
              f"perp^2: D1={pp_d1:+.4f}, D2={pp_d2:+.4f}, D3={pp_d3:+.4f} | D^2 D2={dd_d2:+.4f} | "
              f"D*ns Pe={dns_pe:+.2e}, s*ns Pe={sns_pe:+.2e} (=0 by Theorem 6!)")
        assert pp_d2 > 1.0 and abs(dns_pe) < 1e-3 and abs(sns_pe) < 1e-3

    # Gauge-basis decomposition (Zero-winding vs Winding)
    g16, g20 = to_gauge_basis(ds16["dm"]), to_gauge_basis(ds20["dm"])
    print("\n  Gauge-basis comparison (Zero-winding vs Winding D'_Sigma) at J'/J=0.79, T->0:")
    for p in [("perp", "perp"), ("D", "D"), ("Del", "Del"), ("D", "Del"), ("Sig", "Sig"), ("Del", "Sig"), ("D", "Sig")]:
        a1, a2, a3 = D123(g16[p]); b1, b2, b3 = D123(g20[p])
        print(f"    {p[0]+'*'+p[1]:9s}: N=16 (D1={a1:+7.3f}, D2={a2:+7.3f}, D3={a3:+7.3f}) | "
              f"N=20 (D1={b1:+7.3f}, D2={b2:+7.3f}, D3={b3:+7.3f})")

    # --- SECTION E: COMPLETE MATERIAL BUDGET FOR PRESSURIZED SrCu2(BO3)2 ---
    print("\n==============================================================================")
    print("SECTION E: QUANTITATIVE MATERIAL BUDGET FOR PRESSURIZED SrCu2(BO3)2 (J'/J=0.79)")
    print("==============================================================================")
    s_Jp16 = ds16["lin"]["H_Jp"]["Nz"] - 0.5 * (ds16["lin"]["H_Jp"]["Pe"] + ds16["lin"]["H_Jp"]["Pf"])
    s_Jp20 = ds20["lin"]["H_Jp"]["Nz"] - 0.5 * (ds20["lin"]["H_Jp"]["Pe"] + ds20["lin"]["H_Jp"]["Pf"])
    print(f"  Critical-tuning sensitivity d(Delta_1)/d(J'/J): N=16 = {s_Jp16:+.5f}, N=20 = {s_Jp20:+.5f}")

    sets = [
        ("DM-1 (INS/DFT) + KSEA+2Ddip",          4.74, -0.25, -0.0973, +0.042, -0.057, "KSEA"),
        ("DM-2 (ESR D'p=-0.18) + KSEA+2Ddip",    4.74, -0.25, -0.1800, +0.042, -0.057, "KSEA"),
        ("DM-3 (DFT D=-0.35) + KSEA+2Ddip",      4.74, -0.35, -0.1000, +0.042, -0.057, "KSEA"),
        ("DM-4 (Half-buckling) + KSEA+2Ddip",    4.74, -0.125, -0.0973, +0.021, -0.0285, "KSEA"),
        ("DM-5 (I4/mcm zero-buckling) + KSEA",   4.74,  0.00, -0.0973,  0.000,  0.000, "KSEA"),
        ("DM-1alt (swapped DFT s/ns) + KSEA",    4.74, -0.25, -0.0973, -0.057, +0.042, "KSEA"),
        ("DM-1 + McClarty Jzz=+0.024 (spin)",    4.74, -0.25, -0.0973, +0.042, -0.057, "McC_plus"),
        ("DM-1 + McClarty Jzz=-0.024 (triplon)", 4.74, -0.25, -0.0973, +0.042, -0.057, "McC_minus"),
        ("DM-2 + McClarty Jzz=+0.024 (spin)",    4.74, -0.25, -0.1800, +0.042, -0.057, "McC_plus"),
        ("DM-2 + McClarty Jzz=-0.024 (triplon)", 4.74, -0.25, -0.1800, +0.042, -0.057, "McC_minus"),
        ("Ambient J=7.3 meV: DM-1 + KSEA+2Ddip", 7.30, -0.25, -0.0973, +0.042, -0.057, "KSEA"),
        ("Ambient J=7.3 meV: DM-2 + KSEA+2Ddip", 7.30, -0.25, -0.1800, +0.042, -0.057, "KSEA"),
    ]
    print(f"  {'Parameter Set':40s} | {'N=16 (D1,D2,D3) x1e3':>23s} | {'N=20 (D1,D2,D3) x1e3':>23s} | {'Geff_16,20 [ueV]':>17s}")
    for name, Jm, D, Dp, Ds, Dns, sm in sets:
        _, _, _, t16 = eval_budget(ds16, Jm, D, Dp, Ds, Dns, sm)
        _, _, _, t20 = eval_budget(ds20, Jm, D, Dp, Ds, Dns, sm)
        g16_u = (t16[1] / qsq16) * Jm * 1e3
        g20_u = (t20[1] / qsq20) * Jm * 1e3
        print(f"  {name:40s} | ({t16[0]*1e3:+6.2f},{t16[1]*1e3:+6.2f},{t16[2]*1e3:+6.2f}) | "
              f"({t20[0]*1e3:+6.2f},{t20[1]*1e3:+6.2f},{t20[2]*1e3:+6.2f}) | {g16_u:+7.2f}, {g20_u:+7.2f}")

    # Detailed term-by-term printout for DM-1 & DM-2
    for lab, args in [("DM-1", (4.74, -0.25, -0.0973, +0.042, -0.057, "KSEA")),
                      ("DM-2", (4.74, -0.25, -0.1800, +0.042, -0.057, "KSEA"))]:
        p16, dm16, sy16, tot16 = eval_budget(ds16, *args)
        p20, dm20, sy20, tot20 = eval_budget(ds20, *args)
        print(f"\n  Term-by-term breakdown [x10^-3] for {lab} (J=4.74 meV, KSEA+2Ddip):")
        for k in p16:
            v16, v20 = p16[k] * 1e3, p20[k] * 1e3
            print(f"    {k:16s}: N16=({v16[0]:+7.3f},{v16[1]:+7.3f},{v16[2]:+7.3f}) | N20=({v20[0]:+7.3f},{v20[1]:+7.3f},{v20[2]:+7.3f})")
        print(f"    {'SUBTOTAL DM':16s}: N16=({dm16[0]*1e3:+7.3f},{dm16[1]*1e3:+7.3f},{dm16[2]*1e3:+7.3f}) | N20=({dm20[0]*1e3:+7.3f},{dm20[1]*1e3:+7.3f},{dm20[2]*1e3:+7.3f})")
        print(f"    {'SUBTOTAL SYM+DIP':16s}: N16=({sy16[0]*1e3:+7.3f},{sy16[1]*1e3:+7.3f},{sy16[2]*1e3:+7.3f}) | N20=({sy20[0]*1e3:+7.3f},{sy20[1]*1e3:+7.3f},{sy20[2]*1e3:+7.3f})")
        print(f"    {'TOTAL':16s}: N16=({tot16[0]*1e3:+7.3f},{tot16[1]*1e3:+7.3f},{tot16[2]*1e3:+7.3f}) | N20=({tot20[0]*1e3:+7.3f},{tot20[1]*1e3:+7.3f},{tot20[2]*1e3:+7.3f})")

    # J'/J scan across critical window
    print("\n  Sensitivity across critical window J'/J in [0.75, 0.85] [x10^-3, DM-1 & DM-2]:")
    for N, mp_d in [(16, ds16_map), (20, ds20_map)]:
        for jp, ds in mp_d.items():
            _, _, _, t1 = eval_budget(ds, 4.74, -0.25, -0.0973, +0.042, -0.057, "KSEA")
            _, _, _, t2 = eval_budget(ds, 4.74, -0.25, -0.1800, +0.042, -0.057, "KSEA")
            print(f"    N={N:2d} J'/J={jp:.2f}: DM-1=({t1[0]*1e3:+6.2f},{t1[1]*1e3:+6.2f},{t1[2]*1e3:+6.2f}) | "
                  f"DM-2=({t2[0]*1e3:+6.2f},{t2[1]*1e3:+6.2f},{t2[2]*1e3:+6.2f})")

    print(f"\nALL CHECKS PASSED in {time.time() - t_all:.1f}s!")


if __name__ == "__main__":
    main()
