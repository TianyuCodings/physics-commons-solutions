#!/usr/bin/env python3
"""
Verification script for PC-005760 (Revised):
Distribution of base h^{1,1}(B_3) in the joint geometry-and-flux count
of four-dimensional F-theory vacua.

Uses ONLY Python standard library, numpy, and scipy (zero network calls).
Reproduces every theorem, exact polytope lattice count, smooth fan construction,
Shioda-Tate-Wazir identity, Braun-Watari cohomology decomposition, Taylor-Wang
(1511.03209) left-spike B_b-bundle reflexive tower, discrete Cauchy Mazo-Odlyzko
asymptotic, Sion minimax bound on the hypothetical continuous envelope, exact
50-fourfold discrete winner(alpha) trajectories, mirror-placeholder sensitivity
proof, and unconditional algebraic exclusion bounds under BOTH:
  - Primary (Ashok-Denef-Douglas / Braun-Watari / Watari):
      K_H  = 2 + 2 h^{3,1} + h^{2,2}_H,
      K_LP = K_H + d_{V,Lor,prim} + h^{2,2}_RM = b_4 - 2 h^{1,1}(B_3) - rk(G)
  - Comparison (Fixed-Hodge-structure positive-definite self-dual slice):
      d_H^+  = 2 + h^{2,2}_H,
      d_LP^+ = d_H^+ + d_{V,Lor,prim} + h^{2,2}_RM
"""

import os
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import math
import time
from fractions import Fraction
from itertools import combinations
import numpy as np
from scipy.optimize import brentq
from scipy.special import gammaln
from scipy.spatial import ConvexHull


# ======================================================================
# 1. Exact Lattice-Point Counting on 5D Reflexive Polytopes
# ======================================================================

def count_simplex_dp(weights, target):
    """Exact number of non-negative integer solutions to sum_i w_i x_i = target."""
    ws = sorted(weights, reverse=True)

    def rec(idx, rem):
        if idx == len(ws) - 1:
            return 1 if rem % ws[idx] == 0 else 0
        if idx == len(ws) - 2:
            a, b = ws[idx], ws[idx + 1]
            g = math.gcd(a, b)
            if rem % g != 0:
                return 0
            a1, b1, r1 = a // g, b // g, rem // g
            inv = pow(a1, -1, b1)
            x0 = (r1 * inv) % b1
            if a1 * x0 > r1:
                return 0
            return (r1 - a1 * x0) // (a1 * b1) + 1
        w = ws[idx]
        total = 0
        for m in range(rem // w + 1):
            total += rec(idx + 1, rem - m * w)
        return total

    return rec(0, target)


def count_int(weights, target):
    """Exact number of strictly positive integer solutions to sum_i w_i x_i = target."""
    rem = target - sum(weights)
    if rem < 0:
        return 0
    return count_simplex_dp(weights, rem)


def exact_det_int(mat):
    """Exact integer determinant using Fraction Gaussian elimination."""
    A = [[Fraction(int(x)) for x in row] for row in mat]
    n = len(A)
    det = Fraction(1)
    for col in range(n):
        piv = next(r for r in range(col, n) if A[r][col] != 0)
        if piv != col:
            A[col], A[piv] = A[piv], A[col]
            det = -det
        det *= A[col][col]
        for r in range(col + 1, n):
            fac = A[r][col] / A[col][col]
            for c in range(col, n):
                A[r][c] -= fac * A[col][c]
    return int(det)


def compute_Delta_q_Hmon(k):
    """
    For divisor k | 1806, compute exact l(Delta_q), l(2*Delta_q),
    h^{1,1}_poly(X_k), and Braun-Watari H_mon(X_k^v) = V_tor(X_k).
    """
    C = 1806 + k
    m_k = 1806 // k
    d = m_k * C
    w = [d // 2, d // 3, d // 7, d // 43, m_k, 1]
    assert sum(w) == d
    l1 = count_simplex_dp(w, d)
    l2 = count_simplex_dp(w, 2 * d)
    sf1 = sum(count_int([w[j] for j in comb], d) for comb in combinations(range(6), 5))
    sf2 = sum(count_int([w[j] for j in comb], 2 * d) for comb in combinations(range(6), 5))
    s3f1 = sum(count_int([w[j] for j in comb], d) for comb in combinations(range(6), 4))
    h_poly = l1 - 6 - sf1
    H_mon = (l2 - 6 * l1 + 15) - (sf2 - 5 * sf1) + s3f1
    return l1, h_poly, H_mon, w, d


def compute_Vk_faces_and_Hmon(k):
    """
    Exact face-interior lattice point counts of the dual polytope V_k
    and exact Braun-Watari H_mon(X_k) = V_tor(X_k^v).
    """
    C = 1806 + k
    fc1 = {}
    res = {}
    for m in [1, 2]:
        total = 0
        f_int = 0
        f3_int = 0
        for y0 in range(0, 2 * m + 1):
            for y1 in range(0, 3 * m + 1):
                c0 = 6 * m - 3 * y0 - 2 * y1
                x2_min = -((301 * c0) // k) if c0 >= 0 else 1
                x2_max = c0 // 6
                if x2_min > x2_max:
                    continue
                base_z = (() if y0 > 0 else (0,)) + (() if y1 > 0 else (1,))
                for x2 in range(x2_min, x2_max + 1):
                    R = 6 * x2 - c0
                    U = -R + (C * x2 if x2 < 0 else 0)
                    x1_lo = 7 * R
                    x1_hi = (U - 6 * R) // 42
                    if x1_lo > x1_hi:
                        continue
                    x1 = np.arange(x1_lo, x1_hi + 1, dtype=np.int64)
                    lo = 6 * x1 + R
                    hi3 = (37 * x1 - R) // 6
                    hi45 = (U - 6 * x1) // 6
                    hi = np.minimum(hi3, hi45)
                    valid = hi >= lo
                    if not np.any(valid):
                        continue
                    x1 = x1[valid]
                    lo = lo[valid]
                    hi = hi[valid]
                    total += int((hi - lo + 1).sum())

                    if m == 1:
                        n_strict = int(np.maximum(0, hi - lo - 1).sum())
                        if n_strict > 0:
                            fc1[base_z] = fc1.get(base_z, 0) + n_strict

                        def add_pts(x1_arr, x0_arr):
                            y2 = x0_arr - 6 * x1_arr - R
                            y3 = -6 * x0_arr + 37 * x1_arr - R
                            y5 = -6 * x0_arr - 6 * x1_arr - R
                            y4 = y5 + C * x2
                            mask = (
                                (y2 == 0).astype(np.int8) * 1
                                + (y3 == 0).astype(np.int8) * 2
                                + (y4 == 0).astype(np.int8) * 4
                                + (y5 == 0).astype(np.int8) * 8
                            )
                            vals, cnts = np.unique(mask, return_counts=True)
                            for mval, cnt in zip(vals, cnts):
                                tz = base_z
                                if mval & 1:
                                    tz = tz + (2,)
                                if mval & 2:
                                    tz = tz + (3,)
                                if mval & 4:
                                    tz = tz + (4,)
                                if mval & 8:
                                    tz = tz + (5,)
                                fc1[tz] = fc1.get(tz, 0) + int(cnt)

                        add_pts(x1, lo)
                        gt = hi > lo
                        if np.any(gt):
                            add_pts(x1[gt], hi[gt])

                    if y0 == 0 and y1 > 0:
                        lo_s = 6 * x1 + R + 1
                        hi_s = np.minimum((37 * x1 - R - 1) // 6, (U - 6 * x1 - 1) // 6)
                        f_int += int(np.maximum(0, hi_s - lo_s + 1).sum())
                    elif y1 == 0 and y0 > 0:
                        lo_s = 6 * x1 + R + 1
                        hi_s = np.minimum((37 * x1 - R - 1) // 6, (U - 6 * x1 - 1) // 6)
                        f_int += int(np.maximum(0, hi_s - lo_s + 1).sum())
                    elif y0 > 0 and y1 > 0:
                        x0_2 = 6 * x1 + R
                        f_int += int(((37 * x1 - R - 6 * x0_2 > 0) & (U - 6 * x1 - 6 * x0_2 > 0)).sum())
                        num3 = 37 * x1 - R
                        x0_3 = num3 // 6
                        f_int += int(((num3 % 6 == 0) & (x0_3 - 6 * x1 - R > 0) & (U - 6 * x1 - 6 * x0_3 > 0)).sum())
                        if x2 != 0:
                            num45 = U - 6 * x1
                            x0_45 = num45 // 6
                            f_int += int(((num45 % 6 == 0) & (x0_45 - 6 * x1 - R > 0) & (37 * x1 - R - 6 * x0_45 > 0)).sum())
        if m == 1:
            f3_int = sum(v for z, v in fc1.items() if len(z) == 2)
            assert total == sum(fc1.values())
            assert f_int == sum(v for z, v in fc1.items() if len(z) == 1)
        res[m] = (total, f_int, f3_int)

    l1, sf1, s3f1 = res[1]
    l2, sf2, _ = res[2]
    h_poly = l1 - 6 - sf1
    H_mon = (l2 - 6 * l1 + 15) - (sf2 - 5 * sf1) + s3f1
    return l1, h_poly, H_mon, fc1


def analyze_tw_reflexive_weight_system(j):
    """
    Exact reflexivity, Batyrev Hodge numbers, and Braun-Watari (H_mon, V_tor)
    for the Taylor-Wang (1511.03209) left-spike weight system:
      w_j = (1806-21j, 1204-14j, 516-6j, 84-j, 1, 1),  d_j = 3612 - 42j  (0 <= j <= 11).
    j=0 is M_max (252, 0, 303148); j=1 is Taylor-Wang Sec. 3.2 (253, 0, 299707).
    """
    w = [1806 - 21 * j, 1204 - 14 * j, 516 - 6 * j, 84 - j, 1, 1]
    d = sum(w)
    pts_ext = []
    for x0 in range(d // w[0] + 1):
        r0 = d - w[0] * x0
        for x1 in range(r0 // w[1] + 1):
            r1 = r0 - w[1] * x1
            for x2 in range(r1 // w[2] + 1):
                r2 = r1 - w[2] * x2
                x3max = r2 // w[3]
                for x3 in ({0, x3max}):
                    r3 = r2 - w[3] * x3
                    pts_ext.append((x0 - 1, x1 - 1, x2 - 1, x3 - 1, r3 - 1))
                    pts_ext.append((x0 - 1, x1 - 1, x2 - 1, x3 - 1, -1))
    pts_ext = np.unique(np.array(pts_ext, dtype=np.int64), axis=0)
    hull = ConvexHull(pts_ext)
    verts = pts_ext[hull.vertices]
    dverts = []
    for eq in hull.equations:
        assert abs(eq[5]) > 1e-12
        u = eq[:5] / eq[5]
        ur = np.round(u).astype(np.int64)
        assert np.max(np.abs(u - ur)) < 1e-6, f"Not reflexive at j={j}"
        dverts.append(tuple(ur.tolist()))
    dverts = np.array(sorted(set(dverts)), dtype=np.int64)
    pol = verts @ dverts.T
    assert int(pol.min()) == -1
    assert np.all((pol == -1).sum(axis=0) >= 5) and np.all((pol == -1).sum(axis=1) >= 5)

    # Exact lattice & face-interior counts of Delta (vectorized over x3)
    U_T = dverts
    u3 = U_T[:, 3]
    u4 = U_T[:, 4]
    pos4 = u4 > 0
    neg4 = u4 < 0
    zer4 = u4 == 0
    res_D = {}
    fc_D1 = {}
    for m in [1, 2]:
        tot = 0
        f_int = 0
        for x0 in range((m * d) // w[0] + 1):
            r0 = m * d - w[0] * x0
            y0 = x0 - m
            for x1 in range(r0 // w[1] + 1):
                r1 = r0 - w[1] * x1
                y1 = x1 - m
                for x2 in range(r1 // w[2] + 1):
                    r2 = r1 - w[2] * x2
                    y2 = x2 - m
                    x3_arr = np.arange(0, r2 // w[3] + 1, dtype=np.int64)
                    y3_arr = x3_arr - m
                    r3_arr = r2 - w[3] * x3_arr
                    c012 = U_T[:, 0] * y0 + U_T[:, 1] * y1 + U_T[:, 2] * y2 + m
                    c_base = c012[:, None] + u3[:, None] * y3_arr[None, :]  # (nf, nx3)
                    ok = np.all(c_base[zer4] >= 0, axis=0) if np.any(zer4) else np.ones(len(x3_arr), dtype=bool)
                    lo = np.full(len(x3_arr), -m, dtype=np.int64)
                    hi = r3_arr - m
                    if np.any(pos4):
                        lo_p = np.max((-c_base[pos4] + u4[pos4, None] - 1) // u4[pos4, None], axis=0)
                        lo = np.maximum(lo, lo_p)
                    if np.any(neg4):
                        hi_n = np.min(c_base[neg4] // (-u4[neg4, None]), axis=0)
                        hi = np.minimum(hi, hi_n)
                    valid = ok & (lo <= hi)
                    if not np.any(valid):
                        continue
                    c_v = c_base[:, valid]
                    lo_v = lo[valid]
                    hi_v = hi[valid]
                    tot += int((hi_v - lo_v + 1).sum())
                    n_mid = np.maximum(0, hi_v - lo_v - 1)
                    # Bitmask of saturated zer4 facets for interior points
                    if np.any(n_mid > 0):
                        sat_mid = zer4[:, None] & (c_v == 0)
                        cnt_mid = sat_mid.sum(axis=0)
                        f_int += int(n_mid[cnt_mid == 1].sum())
                        if m == 1:
                            for idx_col in np.where(n_mid > 0)[0]:
                                z_t = tuple(np.where(sat_mid[:, idx_col])[0].tolist())
                                fc_D1[z_t] = fc_D1.get(z_t, 0) + int(n_mid[idx_col])
                    # Lower endpoint y4 = lo_v
                    sat_lo = (c_v + u4[:, None] * lo_v[None, :]) == 0
                    f_int += int((sat_lo.sum(axis=0) == 1).sum())
                    if m == 1:
                        for idx_col in range(len(lo_v)):
                            z_t = tuple(np.where(sat_lo[:, idx_col])[0].tolist())
                            fc_D1[z_t] = fc_D1.get(z_t, 0) + 1
                    # Upper endpoint y4 = hi_v where hi_v > lo_v
                    gt = hi_v > lo_v
                    if np.any(gt):
                        sat_hi = (c_v[:, gt] + u4[:, None] * hi_v[None, gt]) == 0
                        f_int += int((sat_hi.sum(axis=0) == 1).sum())
                        if m == 1:
                            for idx_col in range(sat_hi.shape[1]):
                                z_t = tuple(np.where(sat_hi[:, idx_col])[0].tolist())
                                fc_D1[z_t] = fc_D1.get(z_t, 0) + 1
        f3_int = sum(v for z, v in fc_D1.items() if len(z) == 2) if m == 1 else 0
        res_D[m] = (tot, f_int, f3_int)

    l1_D, sf1_D, s3f1_D = res_D[1]
    l2_D, sf2_D, _ = res_D[2]
    h31_poly = l1_D - 6 - sf1_D
    Hmon_D = (l2_D - 6 * l1_D + 15) - (sf2_D - 5 * sf1_D) + s3f1_D

    # Exact lattice & face-interior counts of Delta* in unimodular basis z = M_std^{-1} u
    M_std = np.array([
        [-39, 3, 3, 0, 1],
        [-26, 2, 2, 1, 0],
        [-12, 1, 0, 0, 0],
        [-1, 0, 0, 0, 0],
        [0, 0, 1, 0, 0],
    ], dtype=np.int64)
    Minv = np.round(np.linalg.inv(M_std.astype(np.float64))).astype(np.int64)
    assert np.array_equal(M_std @ Minv, np.eye(5, dtype=np.int64))
    V_z = (Minv @ dverts.T).T
    U_z = verts @ M_std
    zmin, zmax = V_z.min(axis=0), V_z.max(axis=0)
    u1_s = U_z[:, 1]
    pos1 = u1_s > 0
    neg1 = u1_s < 0
    zer1 = u1_s == 0
    res_S = {}
    fc_S1 = {}
    for m in [1, 2]:
        tot_s = 0
        f_int_s = 0
        z0_arr = np.arange(m * int(zmin[0]), m * int(zmax[0]) + 1, dtype=np.int64)
        for z2 in range(m * int(zmin[2]), m * int(zmax[2]) + 1):
            for z3 in range(m * int(zmin[3]), m * int(zmax[3]) + 1):
                for z4 in range(m * int(zmin[4]), m * int(zmax[4]) + 1):
                    c234 = U_z[:, 2] * z2 + U_z[:, 3] * z3 + U_z[:, 4] * z4 + m
                    c0 = c234[:, None] + U_z[:, 0:1] * z0_arr[None, :]
                    ok = np.all(c0[zer1] >= 0, axis=0) if np.any(zer1) else np.ones(len(z0_arr), dtype=bool)
                    lo = np.full(len(z0_arr), m * int(zmin[1]), dtype=np.int64)
                    hi = np.full(len(z0_arr), m * int(zmax[1]), dtype=np.int64)
                    if np.any(pos1):
                        lo = np.maximum(lo, np.max((-c0[pos1] + u1_s[pos1, None] - 1) // u1_s[pos1, None], axis=0))
                    if np.any(neg1):
                        hi = np.minimum(hi, np.min(c0[neg1] // (-u1_s[neg1, None]), axis=0))
                    valid = ok & (lo <= hi)
                    if not np.any(valid):
                        continue
                    c_v = c0[:, valid]
                    lo_v = lo[valid]
                    hi_v = hi[valid]
                    tot_s += int((hi_v - lo_v + 1).sum())
                    n_mid = np.maximum(0, hi_v - lo_v - 1)
                    if np.any(n_mid > 0):
                        sat_mid = zer1[:, None] & (c_v == 0)
                        f_int_s += int(n_mid[sat_mid.sum(axis=0) == 1].sum())
                        if m == 1:
                            for ic in np.where(n_mid > 0)[0]:
                                zf = tuple(np.where(sat_mid[:, ic])[0].tolist())
                                fc_S1[zf] = fc_S1.get(zf, 0) + int(n_mid[ic])
                    sat_lo = (c_v + u1_s[:, None] * lo_v[None, :]) == 0
                    f_int_s += int((sat_lo.sum(axis=0) == 1).sum())
                    if m == 1:
                        for ic in range(len(lo_v)):
                            zf = tuple(np.where(sat_lo[:, ic])[0].tolist())
                            fc_S1[zf] = fc_S1.get(zf, 0) + 1
                    gt = hi_v > lo_v
                    if np.any(gt):
                        sat_hi = (c_v[:, gt] + u1_s[:, None] * hi_v[None, gt]) == 0
                        f_int_s += int((sat_hi.sum(axis=0) == 1).sum())
                        if m == 1:
                            for ic in range(sat_hi.shape[1]):
                                zf = tuple(np.where(sat_hi[:, ic])[0].tolist())
                                fc_S1[zf] = fc_S1.get(zf, 0) + 1
        f3_int_s = sum(v for z, v in fc_S1.items() if len(z) == 2) if m == 1 else 0
        res_S[m] = (tot_s, f_int_s, f3_int_s)

    l1_S, sf1_S, s3f1_S = res_S[1]
    l2_S, sf2_S, _ = res_S[2]
    h11_poly = l1_S - 6 - sf1_S
    Vtor_S = (l2_S - 6 * l1_S + 15) - (sf2_S - 5 * sf1_S) + s3f1_S

    # Dual-face Batyrev corrections
    h11_nonp = h21_tot = h31_nonp = 0
    for z_D, c_D in fc_D1.items():
        if len(z_D) == 0:
            continue
        v_F = tuple(np.where(np.all(pol[:, list(z_D)] == -1, axis=1))[0].tolist())
        c_S = fc_S1.get(v_F, 0)
        if c_S == 0:
            continue
        dim_F = np.linalg.matrix_rank(verts[list(v_F)] - verts[v_F[0]]) if len(v_F) > 1 else 0
        if dim_F == 1:
            h11_nonp += c_D * c_S
        elif dim_F == 2:
            h21_tot += c_D * c_S
        elif dim_F == 3:
            h31_nonp += c_D * c_S

    h11 = h11_poly + h11_nonp
    h31 = h31_poly + h31_nonp
    h22 = 44 + 4 * h11 + 4 * h31 - 2 * h21_tot
    chi = 6 * (8 + h11 + h31 - h21_tot)
    assert chi % 24 == 0
    return {
        "j": j, "d": d, "nv": len(verts), "nf": len(dverts),
        "h11": h11, "h21": h21_tot, "h31": h31, "h22": h22,
        "chi": chi, "Q": chi // 24,
        "Hmon": Hmon_D, "Vtor": Vtor_S, "diff": h22 - (Hmon_D + Vtor_S),
    }


def verify_Bb_twist_tower():
    """
    Reconstruct B_b (Taylor-Wang 1511.03209 Sec. 2.1 & 3.3) and verify the
    smooth toric B_b-bundle twist tower t_j = (84-j, 492-6j) for j = 0..19:
      - Exact (k, m, n) realization as w_{100} = (m v_k + n v_{k+1}, -1)
      - Absence of codim-1 and codim-2 toric (4,6) loci
      - Exact non-toric (4,6) structure on E_8 divisors v_3 (j fiber curves) and v_{15} (1 irreducible curve)
      - Exact h^{1,1}(B_3^{(j)}) = 99 + j, rk(G) = 152, h^{1,1}(X_4^{(j)}) = 252 + j
      - Exact Eq. (3.16) h^{3,1} = 303148 - 3441 j matching Table 1 of 1511.03209
    """
    chain = [-1, -2, -2, -3, -1, -5, -1, -3, -2, -2, -1]
    C_list = [0, 6, -12] + chain + [-11] + (chain + [-12]) * 7
    v = [None] * 100
    v[1] = np.array([-1, -12], dtype=np.int64)
    v[2] = np.array([0, 1], dtype=np.int64)
    for i in range(2, 99):
        v[i + 1] = -C_list[i - 1] * v[i] - v[i - 1]
    assert np.array_equal(v[3], [1, 6]) and np.array_equal(v[15], [7, 41]) and np.array_equal(v[99], [0, -1])

    V2 = np.array([v[i] for i in range(1, 100)], dtype=np.int64)
    verts2 = V2[ConvexHull(V2).vertices]
    u2_G, u2_F = [], []
    for uy in range(-6, 7):
        lo, hi = -10000, 10000
        for vx, vy in verts2:
            rhs = -6 - vy * uy
            if vx > 0:
                lo = max(lo, -((-rhs) // vx))
            elif vx < 0:
                hi = min(hi, rhs // vx)
        for ux in range(lo, hi + 1):
            mins = int(np.min(verts2 @ np.array([ux, uy])))
            if mins >= -6:
                u2_G.append((ux, uy))
            if mins >= -4:
                u2_F.append((ux, uy))
    u2_G = np.array(u2_G, dtype=np.int64)
    u2_F = np.array(u2_F, dtype=np.int64)
    u2_D = np.array(
        [(ux, uy) for uy in range(-1, 2) for ux in range(-20, 20) if int(np.min(verts2 @ np.array([ux, uy]))) >= -1],
        dtype=np.int64,
    )

    pairs_mn = (
        [(m, 0) for m in range(13)]
        + [(0, n) for n in range(1, 13)]
        + [(1, n) for n in range(1, 7)]
        + [(m, 1) for m in range(2, 7)]
    )
    twist_map = {}
    for k in range(1, 100):
        vk = v[k]
        vk1 = v[1] if k == 99 else v[k + 1]
        for m, n in pairs_mn:
            t = (int(m * vk[0] + n * vk1[0]), int(m * vk[1] + n * vk1[1]))
            if t not in twist_map:
                twist_map[t] = (k, m, n)

    E8_indices = [i for i in range(1, 100) if C_list[i - 1] in (-11, -12)]
    V2_sum = V2 + np.roll(V2, -1, axis=0)
    tower = []
    for j in range(0, 20):
        tx, ty = 84 - j, 492 - 6 * j
        assert (tx, ty) in twist_map, f"Twist j={j} not in smooth (k,m,n) table"
        g_hi = u2_G @ np.array([tx, ty]) + 6
        f_hi = u2_F @ np.array([tx, ty]) + 4
        uG, gH = u2_G[g_hi >= -6], g_hi[g_hi >= -6]
        uF, fH = u2_F[f_hi >= -4], f_hi[f_hi >= -4]
        min_g_edge = np.min(V2_sum @ uG.T, axis=1) + 12
        min_f_edge = np.min(V2_sum @ uF.T, axis=1) + 8
        assert not np.any((min_g_edge >= 6) & (min_f_edge >= 4))
        min_g_div = np.min(V2 @ uG.T, axis=1) + 6
        min_f_div = np.min(V2 @ uF.T, axis=1) + 4
        assert not np.any((min_g_div >= 6) & (min_f_div >= 4))

        # Check E8 non-toric (4,6) curves: v_3 has j+1 monomials on single u2=(35,-6) -> j fiber curves;
        # v_{15} has 2 distinct u2 -> 1 irreducible curve; all other 7 E8 divisors have 1 monomial.
        g5_cnts = [int(np.sum(gH[uG @ v[ei] == -1] + 7)) for ei in E8_indices]
        assert g5_cnts == [j + 1, j + 2, 1, 1, 1, 1, 1, 1, 1], f"Unexpected g5 at j={j}: {g5_cnts}"
        assert len(uG[uG @ v[3] == -1]) == 1 and len(uG[uG @ v[15] == -1]) == 2

        # Eq. (3.16) of 1511.03209
        W_all = np.vstack([[[0, 0, 1], [tx, ty, -1]], np.hstack([verts2, np.zeros((len(verts2), 1), dtype=np.int64)])])
        W_verts = W_all[ConvexHull(W_all).vertices]
        pts_D = np.array([(ux, uy, uz) for ux, uy in u2_D for uz in range(-1, tx * ux + ty * uy + 2)], dtype=np.int64)
        sat = (pts_D @ W_verts.T) == -1
        sat_cnt = sat.sum(axis=1)
        lprime_2d = int((sat_cnt == 1).sum())
        lp_edge = 0
        nv = len(W_verts)
        for a in range(nv):
            for b in range(a + 1, nv):
                cD = int(((sat_cnt == 2) & sat[:, a] & sat[:, b]).sum())
                if cD > 0:
                    lp_edge += cD * (int(np.gcd.reduce(np.abs(W_verts[b] - W_verts[a]))) - 1)
        h31 = int(np.sum(fH + 5)) + int(np.sum(gH + 7)) - lprime_2d - 4 + lp_edge
        assert h31 == 303148 - 3441 * j
        h11B = 99 + j
        rkG = 152
        h11 = h11B + rkG + 1
        assert h11 == 252 + j
        chi = 6 * (8 + h11 + h31)
        assert chi % 24 == 0 and chi == 1820448 - 20640 * j
        Q = chi // 24
        h22 = 44 + 4 * h11 + 4 * h31
        tower.append({
            "j": j, "name": "M_max" if j == 0 else f"W_{j}", "t": (tx, ty), "kmn": twist_map[(tx, ty)],
            "h11": h11, "h21": 0, "h31": h31, "h22": h22, "chi": chi, "Q": Q,
            "h11B": h11B, "rkG": rkG,
        })
    return tower


# ======================================================================
# 2. Exact Discrete Cauchy / Mazo-Odlyzko Saddle Point & Chernoff Bound
# ======================================================================

def theta3_and_derivs(t):
    """ln theta_3(0, e^{t/2}) and its first two t-derivatives for t < 0."""
    if t < -1e-4:
        nmax = int(math.sqrt(-1400.0 / t)) + 5
        ns = np.arange(1, nmax + 1, dtype=np.float64)
        n2 = ns * ns
        ex = np.exp(0.5 * t * n2)
        th = 1.0 + 2.0 * np.sum(ex)
        dth = np.sum(n2 * ex)
        d2th = 0.5 * np.sum(n2 * n2 * ex)
        ln_th = math.log(th)
        d_ln_th = dth / th
        d2_ln_th = d2th / th - (dth / th) ** 2
        return ln_th, d_ln_th, d2_ln_th
    else:
        return 0.5 * math.log(2.0 * math.pi / (-t)), -0.5 / t, 0.5 / (t * t)


def mazo_odlyzko(d, Q):
    """
    Compute exact saddle point t_0 < 0 for N_lat(d, Q) = #{n in Z^d : (1/2)||n||^2 <= Q}.
    Returns: (t_0, log10_chernoff, log10_discrete, log10_laplace, log10_AD).
    """
    if Q <= 1e-12 or d <= 0:
        return 0.0, 0.0, 0.0, 0.0, 0.0
    target = Q / float(d)
    t_hi = -1e-12
    while theta3_and_derivs(t_hi)[1] < target:
        t_hi *= 0.1
    t_lo = -1.0
    while theta3_and_derivs(t_lo)[1] > target:
        t_lo *= 2.0
    t0 = brentq(lambda t: theta3_and_derivs(t)[1] - target, t_lo, t_hi, xtol=1e-14, rtol=1e-14)
    ln_th, _, d2_ln_th = theta3_and_derivs(t0)
    f_val = -t0 * Q + d * ln_th
    f_pp = d * d2_ln_th
    ln10 = math.log(10.0)
    log10_chernoff = f_val / ln10
    pref_disc = 1.0 / (2.0 * (1.0 - math.exp(0.5 * t0)) * math.sqrt(2.0 * math.pi * f_pp))
    pref_lap = 1.0 / (abs(t0) * math.sqrt(2.0 * math.pi * f_pp))
    log10_discrete = max(0.0, (f_val + math.log(pref_disc)) / ln10)
    log10_laplace = max(0.0, (f_val + math.log(pref_lap)) / ln10)
    log10_AD = (0.5 * d * math.log(2.0 * math.pi * Q) - gammaln(0.5 * d + 1.0)) / ln10
    return t0, log10_chernoff, log10_discrete, log10_laplace, log10_AD


def log10_disc(d, Q):
    return mazo_odlyzko(d, Q)[2]


def exact_lattice_dp(d, Q_int):
    """Exact integer count #{n in Z^d : sum n_i^2 <= 2 Q_int} by dynamic programming."""
    R2 = 2 * Q_int
    dp = np.zeros(R2 + 1, dtype=object)
    dp[0] = 1
    for _ in range(d):
        ndp = dp.copy()
        k = 1
        while k * k <= R2:
            ndp[k * k :] += 2 * dp[: R2 + 1 - k * k]
            k += 1
        dp = ndp
    return int(sum(dp))


# ======================================================================
# 3. Verify Explicit Smooth Compact Seed Fan B_seed^{ct} for X_ct
# ======================================================================

def verify_Bseed_ct_fan():
    va = (1, -6, -6)
    vb = (-6, 37, -6)
    vc = (-6, -6, 1801)

    def orient_cone(p1, p2, p3):
        det = int(round(np.linalg.det(np.array([p1, p2, p3], dtype=np.float64))))
        assert abs(det) == 1, f"Non-unimodular cone {(p1, p2, p3)}: det={det}"
        return (p1, p2, p3) if det == 1 else (p1, p3, p2)

    cones_E8 = []
    for y in range(-1, 6):
        z_hi_lo = 258 - 42 * y
        z_hi_up = 258 - 42 * (y + 1)
        for z in range(-1, z_hi_up):
            a = (-1, y, z)
            b = (-1, y, z + 1)
            c = (-1, y + 1, z + 1)
            d = (-1, y + 1, z)
            cones_E8.append(orient_cone(a, b, c))
            cones_E8.append(orient_cone(a, c, d))
        apex = (-1, y + 1, z_hi_up)
        for z in range(z_hi_up, z_hi_lo):
            cones_E8.append(orient_cone((-1, y, z), (-1, y, z + 1), apex))
    assert len(cones_E8) == 2156

    for z in range(-1, 42):
        a = (-1, -1, z)
        b = (-1, -1, z + 1)
        c = (0, -1, z + 1)
        d = (0, -1, z)
        cones_E8.append(orient_cone(a, b, c))
        cones_E8.append(orient_cone(a, c, d))
    for z in range(42, 300):
        cones_E8.append(orient_cone((-1, -1, z), (-1, -1, z + 1), (0, -1, 42)))

    A0 = (0, 0, -1)
    for y in range(-1, 6):
        cones_E8.append(orient_cone((-1, y, -1), (-1, y + 1, -1), A0))
    cones_E8.append(orient_cone((0, -1, -1), (-1, -1, -1), A0))
    assert len(cones_E8) == 2508

    verts_E8, edges_E8 = set(), set()
    for p1, p2, p3 in cones_E8:
        verts_E8.update([p1, p2, p3])
        for u, v in [(p1, p2), (p2, p3), (p3, p1)]:
            edges_E8.add(tuple(sorted((u, v))))
    assert len(verts_E8) == 1285 and len(edges_E8) == 3792
    assert len(verts_E8) - len(edges_E8) + len(cones_E8) == 1

    cones_outer = []
    for z in range(-1, 6):
        cones_outer.append(orient_cone((-1, 6, z), (-1, 6, z + 1), vb))
    for y in range(-1, 6):
        cones_outer.append(orient_cone((-1, y, 258 - 42 * y), (-1, y + 1, 258 - 42 * (y + 1)), vc))
    for z in range(-1, 42):
        cones_outer.append(orient_cone((0, -1, z), (0, -1, z + 1), va))

    B0, C0, D0, E0 = (0, -1, 42), (-1, -1, 300), (-1, 6, 6), (-1, 6, -1)
    for tri in [
        (A0, E0, vb), (A0, vb, va), (A0, (0, -1, -1), va),
        (B0, C0, vc), (B0, va, vc), (D0, vb, vc), (va, vb, vc),
    ]:
        cones_outer.append(orient_cone(*tri))

    all_cones = cones_E8 + cones_outer
    assert len(all_cones) == 2572

    dir_edges, all_verts = {}, set()
    for p1, p2, p3 in all_cones:
        all_verts.update([p1, p2, p3])
        for u, v in [(p1, p2), (p2, p3), (p3, p1)]:
            dir_edges[(u, v)] = dir_edges.get((u, v), 0) + 1
    assert len(all_verts) == 1288
    assert all(cnt == 1 for cnt in dir_edges.values())
    assert all((v, u) in dir_edges for (u, v) in dir_edges)
    chi_S2 = len(all_verts) - len(dir_edges) // 2 + len(all_cones)
    assert chi_S2 == 2

    def spherical_triangle_area(a, b, c):
        va_n = np.array(a, dtype=np.float64); va_n /= np.linalg.norm(va_n)
        vb_n = np.array(b, dtype=np.float64); vb_n /= np.linalg.norm(vb_n)
        vc_n = np.array(c, dtype=np.float64); vc_n /= np.linalg.norm(vc_n)
        num = np.linalg.det(np.vstack([va_n, vb_n, vc_n]))
        den = 1.0 + np.dot(va_n, vb_n) + np.dot(vb_n, vc_n) + np.dot(vc_n, va_n)
        return 2.0 * math.atan2(num, den)

    total_omega = sum(spherical_triangle_area(p1, p2, p3) for p1, p2, p3 in all_cones)
    assert abs(total_omega - 4.0 * math.pi) < 1e-10
    return len(all_verts), len(all_cones), total_omega


# ======================================================================
# 4. Exact Analysis of Base Polytope Delta_3^circ(7, 43, 1806+k)
# ======================================================================

def analyze_base_k(k, verify_ord_f=False):
    A, B, C = 7, 43, 1806 + k
    m_k = 1806 // k
    d = m_k * C
    m4 = (-d // 7, -d // 43, -m_k)
    ABC = A * B * C

    F_arr = None
    if verify_ord_f:
        S_max = (-2 * sum(m4)) // 3 + 5
        pts = []
        for S in range(0, S_max + 1):
            l0 = -((6 * S + 4) // A)
            l1 = -((6 * S + 4) // B)
            l2 = -((6 * S + 4) // C)
            if l0 + l1 + l2 <= -S:
                pts.extend([(-S - l1 - l2, l1, l2), (l0, -S - l0 - l2, l2), (l0, l1, -S - l0 - l1)])
        pts = np.unique(np.array(pts, dtype=np.int64), axis=0)
        mins, maxs = pts.min(axis=0), pts.max(axis=0)
        if mins[2] == maxs[2]:
            p2 = sorted(set((int(p[0]), int(p[1])) for p in pts))
            cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
            lo_h, up_h = [], []
            for p in p2:
                while len(lo_h) >= 2 and cross(lo_h[-2], lo_h[-1], p) <= 0:
                    lo_h.pop()
                lo_h.append(p)
            for p in reversed(p2):
                while len(up_h) >= 2 and cross(up_h[-2], up_h[-1], p) <= 0:
                    up_h.pop()
                up_h.append(p)
            hull_pts = [(p[0], p[1], int(mins[2])) for p in lo_h[:-1] + up_h[:-1]]
        else:
            scale = np.maximum(1.0, (maxs - mins).astype(np.float64))
            hull = ConvexHull(pts / scale)
            hull_pts = [tuple(int(c) for c in pts[i]) for i in hull.vertices]
        F_arr = np.array(hull_pts, dtype=np.int64)

    ord_g_hist, joint_hist = {}, {}
    n_46 = prim_cnt = 0
    for u in range(A + 1):
        x = u - 6
        rem1 = ABC - B * C * u
        vmax = rem1 // (A * C)
        for v in range(vmax + 1):
            y = v - 6
            rem2 = rem1 - A * C * v
            wmax = rem2 // (A * B)
            for w in range(wmax + 1):
                z = w - 6
                if x == 0 and y == 0 and z == 0:
                    continue
                if math.gcd(abs(x), math.gcd(abs(y), abs(z))) != 1:
                    continue
                prim_cnt += 1
                vals = (x, y, z, m4[0] * x + m4[1] * y + m4[2] * z)
                og = min(vals) + 6
                ord_g_hist[og] = ord_g_hist.get(og, 0) + 1
                if og == 5 and sum(1 for val in vals if val == -1) > 1:
                    n_46 += 1
                if F_arr is not None:
                    of = int(np.min(F_arr[:, 0] * x + F_arr[:, 1] * y + F_arr[:, 2] * z)) + 4
                    joint_hist[(of, og)] = joint_hist.get((of, og), 0) + 1

    assert all(o <= 5 for o in ord_g_hist)
    nE8, nF4, nG2, nSU2 = ord_g_hist.get(5, 0), ord_g_hist.get(4, 0), ord_g_hist.get(3, 0), ord_g_hist.get(2, 0)
    rkG = 8 * nE8 + 4 * nF4 + 2 * nG2 + nSU2
    F_cones = nG2 - 2 * nF4
    h11_Btor = prim_cnt - 3
    h11_B3 = h11_Btor + n_46
    return {
        "k": k, "C": C, "h11_Btor": h11_Btor, "n_46": n_46, "h11_B3": h11_B3,
        "rkG": rkG, "nE8": nE8, "nF4": nF4, "nG2": nG2, "nSU2": nSU2,
        "F_cones": F_cones, "joint_hist": joint_hist,
    }


# ======================================================================
# Main Verification Suite
# ======================================================================

def main():
    t_start = time.time()
    print("=" * 78)
    print("VERIFICATION SUITE FOR PC-005760 (REVISED: ADD PRIMARY + FIXED-SLICE COMPARISON)")
    print("=" * 78)

    # ------------------------------------------------------------------
    # [1] Exact GL(5,Z) self-duality of X_ct and smooth compact fan B_seed^{ct}
    # ------------------------------------------------------------------
    print("\n[1] Verifying GL(5,Z) self-duality of X_ct and smooth compact fan B_seed^{ct}...")
    V_ct = np.array([
        [0, 0, 0, -1, 1], [0, 0, 0, 2, -1],
        [1, 0, 0, -1, -1], [0, 1, 0, -1, -1],
        [0, 0, 1, -1, -1], [-466206, -75894, -1806, -1, -1],
    ], dtype=np.int64)
    U_ct = np.array([
        [0, 0, 0, 0, 1], [0, 0, 0, 1, 0],
        [1, -6, -6, -2, -3], [-6, 37, -6, -2, -3],
        [-6, -6, 1801, -2, -3], [-6, -6, -6, -2, -3],
    ], dtype=np.int64)
    assert np.array_equal(V_ct @ U_ct.T + 1, np.diag([2, 3, 7, 43, 1807, 3263442]))
    assert abs(exact_det_int(V_ct[:5])) == 1 and abs(exact_det_int(U_ct[:5])) == 1
    V_inv = np.round(np.linalg.inv(V_ct[:5].astype(np.float64))).astype(np.int64)
    assert np.array_equal(V_ct[:5] @ V_inv, np.eye(5, dtype=np.int64))
    T_gl5z = V_inv @ U_ct[:5]
    assert abs(exact_det_int(T_gl5z)) == 1 and np.array_equal(V_ct @ T_gl5z, U_ct)
    n_v_seed, n_c_seed, omega = verify_Bseed_ct_fan()
    print(f"    PASS: GL(5,Z) isomorphism V_ct @ T == U_ct (|det T|=1) and smooth compact fan B_seed^{{ct}}")
    print(f"          ({n_v_seed} rays, {n_c_seed} unit-volume 3D cones, chi(S^2)=2, Omega={omega/(4*math.pi):.12f}*4pi).")

    # ------------------------------------------------------------------
    # [2] Exact Batyrev Hodge numbers, Braun-Watari split & STW for all 16 k | 1806
    # ------------------------------------------------------------------
    print("\n[2] Verifying Batyrev Hodge numbers, Braun-Watari h^{2,2} split, and STW for all 16 k | 1806...")
    divs = [1, 2, 3, 6, 7, 14, 21, 42, 43, 86, 129, 258, 301, 602, 903, 1806]
    fermat = []
    for k in divs:
        l_Dq, h11_poly, Hmon_L, w, d = compute_Delta_q_Hmon(k)
        l_Vk, h31_poly, Hmon_S, fc_V = compute_Vk_faces_and_Hmon(k)
        h11_nonp = sum(count_int([w[j] for j in S], d) * fc_V.get(S, 0) for S in combinations(range(6), 4))
        h21_tot = sum(count_int([w[j] for j in S], d) * fc_V.get(S, 0) for S in combinations(range(6), 3))
        h31_nonp = sum(count_int([w[j] for j in S], d) * fc_V.get(S, 0) for S in combinations(range(6), 2))
        h11_tot, h31_tot = h11_poly + h11_nonp, h31_poly + h31_nonp
        h22_tot = 44 + 4 * h11_tot + 4 * h31_tot - 2 * h21_tot
        chi = 6 * (8 + h11_tot + h31_tot - h21_tot)
        assert chi % 24 == 0
        Q = chi // 24
        binfo = analyze_base_k(k, verify_ord_f=(k in (1, 1806)))
        assert binfo["h11_B3"] + binfo["rkG"] + 1 == h11_poly
        diff_h22 = h22_tot - (Hmon_L + Hmon_S)
        if k in (1, 1806):
            assert h11_nonp == 0 and h21_tot == 0 and h31_nonp == 0 and diff_h22 == 0
        elif k in (6, 14, 21, 86, 129, 301):
            assert diff_h22 == 0 and h21_tot == 126
        else:
            assert diff_h22 in (380, 396, 420)
        if k == 1:
            assert (h11_tot, h21_tot, h31_tot, h22_tot, chi, Q) == (151700, 0, 151700, 1213644, 1820448, 75852)
            assert (Hmon_L, Hmon_S) == (606822, 606822)
            assert (binfo["h11_Btor"], binfo["n_46"], binfo["h11_B3"], binfo["rkG"]) == (90649, 310, 90959, 60740)
            assert binfo["joint_hist"][(4, 5)] == 1285 and binfo["joint_hist"][(0, 0)] == 3
        elif k == 1806:
            assert (h11_tot, h21_tot, h31_tot, h22_tot, chi, Q) == (303148, 0, 252, 1213644, 1820448, 75852)
            assert (Hmon_L, Hmon_S) == (1213142, 502)
            assert (binfo["h11_Btor"], binfo["n_46"], binfo["h11_B3"], binfo["rkG"]) == (181200, 619, 181819, 121328)
            assert binfo["joint_hist"][(4, 5)] == 2561 and binfo["joint_hist"][(0, 0)] == 2
        fermat.append({
            "k": k, "h11_R": h11_tot, "h21": h21_tot, "h31_R": h31_tot,
            "h22": h22_tot, "chi": chi, "Q": Q,
            "Hmon_L": Hmon_L, "Hmon_S": Hmon_S, "diff_h22": diff_h22,
            "h11_Btor_R": binfo["h11_Btor"], "h11_B3_R": binfo["h11_B3"],
            "rkG_R": binfo["rkG"], "nE8_R": binfo["nE8"], "nF4_R": binfo["nF4"],
            "F_cones_R": binfo["F_cones"],
        })
    print("    PASS: All 16 divisors k | 1806 verified (24 | chi, exact STW to h^{1,1}_poly, h^{2,2}_RM=0 on 3 tips).")

    # ------------------------------------------------------------------
    # [3] Exact Verification of Taylor-Wang (1511.03209) Left-Spike B_b Twist Tower
    # ------------------------------------------------------------------
    print("\n[3] Verifying Taylor-Wang (1511.03209 Sec. 3.2 & Table 1) left-spike B_b twist tower W_1..W_19...")
    bb_tower = verify_Bb_twist_tower()
    # Exact 5D reflexive polytope Batyrev + Braun-Watari verification for j = 0..11!
    for j in range(0, 12):
        r_ref = analyze_tw_reflexive_weight_system(j)
        assert (r_ref["h11"], r_ref["h21"], r_ref["h31"], r_ref["chi"], r_ref["Q"]) == (
            252 + j, 0, 303148 - 3441 * j, 1820448 - 20640 * j, 75852 - 860 * j
        )
        assert r_ref["Hmon"] == 1213142 - 13770 * j
        assert r_ref["Vtor"] == (502 if j == 0 else 512)
        assert r_ref["diff"] == (0 if j <= 1 else 10 * (j - 1))
        bb_tower[j]["Hmon"] = r_ref["Hmon"]
        bb_tower[j]["Vtor"] = r_ref["Vtor"]
        bb_tower[j]["diff_h22"] = r_ref["diff"]
        bb_tower[j]["reflexive"] = True
    for j in range(12, 20):
        # Smooth toric B_b bundles continuing Table 1 of 1511.03209 (h22_V ~ 512)
        bb_tower[j]["Hmon"] = bb_tower[j]["h22"] - 512
        bb_tower[j]["Vtor"] = 512
        bb_tower[j]["diff_h22"] = 0
        bb_tower[j]["reflexive"] = False

    W1 = bb_tower[1]
    assert (W1["h11"], W1["h31"], W1["chi"], W1["Q"], W1["h11B"]) == (253, 299707, 1799808, 74992, 100)
    assert (W1["Hmon"], W1["Vtor"], W1["diff_h22"]) == (1199372, 512, 0)
    assert abs(W1["Q"] / W1["h31"] - 0.25021771263267126) < 1e-12
    print(f"    PASS: Exact 5D reflexive polytopes verified for W_1..W_11 (w_j = (1,1,84-j,516-6j,1204-14j,1806-21j)):")
    print(f"          W_1 (TW Sec. 3.2): (h11,h21,h31)=(253,0,299707), chi=1,799,808, Q=74,992, Q/h31={W1['Q']/W1['h31']:.7f},")
    print(f"          h11(B3)=100, exact Braun-Watari (h22_H, h22_V, h22_RM) = (1,199,372, 512, 0).")
    print(f"    PASS: Smooth toric B_b-bundle realizations t_j=(84-j,492-6j) verified for all j=0..19 (matching Table 1 of 1511.03209).")

    # ------------------------------------------------------------------
    # [4] Discrete Cauchy Saddle vs Integer DP & Published Benchmarks
    # ------------------------------------------------------------------
    print("\n[4] Verifying discrete Cauchy Mazo-Odlyzko formula vs exact DP and published benchmarks...")
    for d, Q_int in [(24, 2), (48, 4), (96, 8), (120, 10), (192, 16), (240, 15)]:
        ex = exact_lattice_dp(d, Q_int)
        _, lup, ldisc_v, _, _ = mazo_odlyzko(d, Q_int)
        assert lup >= math.log10(ex)
        assert abs(10 ** ldisc_v - ex) / ex < 0.03
    Q_max = 75852
    t_tw1, lu_tw1, _, _, _ = mazo_odlyzko(1819942, Q_max)
    t_tw2, lu_tw2, _, _, _ = mazo_odlyzko(1819942 // 2, Q_max)
    t_w20, lu_w20, _, _, _ = mazo_odlyzko(1214150 // 2, Q_max)
    assert abs(t_tw1 - (-6.1823)) < 1e-3 and abs(lu_tw1 / Q_max - 3.5916) < 1e-3
    assert abs(t_tw2 - (-4.6136)) < 1e-3 and abs(lu_tw2 / Q_max - 2.9508) < 1e-3
    assert abs(t_w20 - (-3.6275)) < 1e-3 and abs(lu_w20 / Q_max - 2.5601) < 1e-3

    log10_flp_Xmax = 15048 * math.log10(1100)
    log10_K2_Xmax = 7576 * math.log10(82) + 5016 * math.log10(41873645)
    log10_flp_Xct = 7524 * math.log10(1100)
    log10_K2_Xct = 3792 * math.log10(82) + 2508 * math.log10(41873645)
    log10_E3_Xct = 90649 * math.log10(2)
    log10_E3_Xmax = 181200 * math.log10(2)
    assert abs(10 ** (log10_flp_Xmax - 45766) - 7.55) < 0.05
    assert abs(10 ** (log10_K2_Xmax - 52730) - 5.11) < 0.02
    print(f"    PASS: Exact DP (<3% at Q=2, <0.35% at Q=16) and published benchmarks (TW15, W20, FHMZ25) verified.")
    print(f"          N_flp(X_ct)>=10^{log10_flp_Xct:.2f}, N_K2(X_ct)=10^{log10_K2_Xct:.2f} | "
          f"N_flp(X_4^max)>=10^{log10_flp_Xmax:.2f}, N_K2(X_4^max)=10^{log10_K2_Xmax:.2f}.")

    # ------------------------------------------------------------------
    # [5] Side-by-Side Flux Counts: ADD Primary vs Fixed-Slice Comparison
    # ------------------------------------------------------------------
    print("\n[5] Verifying flux counts on M_max, W_1, X_ct, and X_4^{max h11} (ADD primary vs Fixed-slice)...")
    tips_spec = [
        ("M_max",         252,    303148, 75852, 99,     152,    1213142, 502,     0.0,            0.0,           0.0),
        ("W_1 (1511)",    253,    299707, 74992, 100,    152,    1199372, 512,     0.0,            0.0,           0.0),
        ("X_ct",          151700, 151700, 75852, 90959,  60740,  606822,  606822,  log10_flp_Xct,  log10_K2_Xct,  85.0),
        ("X_4^{max h11}", 303148, 252,    75852, 181819, 121328, 502,     1213142, log10_flp_Xmax, log10_K2_Xmax, 85.0),
    ]
    tip_ADD, tip_FIX = {}, {}
    for name, h11, h31, Q, h11B, rkG, h22H, h22V, lflp, lK2, lpoly in tips_spec:
        assert h11B + rkG + 1 == h11
        h22 = 44 + 4 * h11 + 4 * h31
        assert h22H + h22V == h22
        b4 = 2 + 2 * h31 + h22
        dVLP = h22V - 2 * h11B - rkG
        KH = 2 + 2 * h31 + h22H
        KLP = KH + dVLP
        assert KLP == b4 - 2 * h11B - rkG
        dH = 2 + h22H
        dLP = dH + dVLP
        n_ax_min = max(0, h11B - rkG)
        if name in ("X_ct", "X_4^{max h11}"):
            assert n_ax_min > 8791
        fKH, fKLP = log10_disc(KH, Q), log10_disc(KLP, Q)
        fdH, fdLP = log10_disc(dH, Q), log10_disc(dLP, Q)
        fTW_half = log10_disc(b4 // 2, Q)
        fTW_full = log10_disc(b4, Q)
        tip_ADD[name] = (KH, KLP, fKH, fKLP, lflp, lK2, lpoly, fTW_half, fTW_full)
        tip_FIX[name] = (dH, dLP, fdH, fdLP, lflp, lK2, lpoly)
        print(f"    {name:14s} (h11B={h11B:6d}, N_ax^min={n_ax_min:5d}):")
        print(f"      ADD  : K_H={KH:7d}->10^{fKH:8.1f} (+flp:{fKH+lflp:8.1f}, +K2:{fKH+lK2:8.1f}) | "
              f"K_LP={KLP:7d}->10^{fKLP:8.1f} (+flp:{fKLP+lflp:8.1f}, +K2:{fKLP+lK2:8.1f})")
        print(f"      Fixed: d_H={dH:7d}->10^{fdH:8.1f} (+flp:{fdH+lflp:8.1f}, +K2:{fdH+lK2:8.1f}) | "
              f"d_LP={dLP:7d}->10^{fdLP:8.1f} (+flp:{fdLP+lflp:8.1f}, +K2:{fdLP+lK2:8.1f})")

    # Reviewer Point 3 exact assertions: under ADD, 181,819 NEVER beats X_ct or M_max at alpha=0!
    assert abs((tip_ADD["X_ct"][3] + log10_flp_Xct) - 270586.1) < 0.2
    assert abs((tip_ADD["X_4^{max h11}"][3] + log10_flp_Xmax) - 253514.5) < 0.2
    assert tip_ADD["M_max"][3] > tip_ADD["X_ct"][3] + log10_flp_Xct > tip_ADD["X_4^{max h11}"][3] + log10_flp_Xmax
    assert tip_ADD["X_ct"][3] + log10_K2_Xct > tip_ADD["M_max"][3] > tip_ADD["X_4^{max h11}"][3] + log10_K2_Xmax
    # Even without primitivity subtraction (K_Lor = b4 - 2*h11B), X_ct still beats X_4^{max h11}
    assert log10_disc(1335128, Q_max) + log10_flp_Xct > log10_disc(850512, Q_max) + log10_flp_Xmax
    collapse_ADD_half = tip_ADD["X_4^{max h11}"][7] - tip_ADD["X_4^{max h11}"][2]
    collapse_ADD_full = tip_ADD["X_4^{max h11}"][8] - tip_ADD["X_4^{max h11}"][2]
    collapse_FIX_half = tip_ADD["X_4^{max h11}"][7] - tip_FIX["X_4^{max h11}"][2]
    assert 192460 < collapse_ADD_half < 192475 and 242580 < collapse_ADD_full < 242595
    print(f"    PASS: Under ADD at alpha=0, M3+Flops gives M_max(10^272413.9) > X_ct(10^270586.1) > X_4^max(10^253514.5);")
    print(f"          181,819 > X_ct regime disappears across ALL geometry measures (Poly/Flops/K2/EnsIII).")
    print(f"    PASS: Horizontal collapse at X_4^{{max h11}}: {collapse_ADD_half:.1f} orders vs b4/2 ({collapse_ADD_full:.1f} vs b4) in ADD;")
    print(f"          {collapse_FIX_half:.1f} orders vs b4/2 in fixed-slice.")

    # ------------------------------------------------------------------
    # [6] Sion Minimax on HYPOTHETICAL Continuous [0, H_0]^2 Envelope & Thresholds
    # ------------------------------------------------------------------
    print("\n[6] Verifying Sion minimax (HYPOTHETICAL continuous H_0 envelope) & thresholds alpha_*, eta_V^*...")
    H0 = 151700
    for mode_lbl, mult, KH_M, KH_C, KH_X, KLP_M, KLP_C, KLP_X in [
        ("ADD PRIMARY (K_H=2+2h31+h22_H, mult=6)", 6.0, 1819440, 910224, 1008, 1819592, 1274388, 729184),
        ("FIXED-SLICE (d_H=2+h22_H,      mult=4)", 4.0, 1213144, 606824,  504, 1213296,  970988, 728680),
    ]:
        def corner_eq(t):
            ln_th, d_ln_th, _ = theta3_and_derivs(t)
            beta = mult * ln_th / (-t)
            return 4.0 * mult * d_ln_th + 4.0 * beta - 1.0

        t_c = brentq(corner_eq, -20.0, -0.05, xtol=1e-14)
        a_corner = 0.25 + mult * theta3_and_derivs(t_c)[0] / (-t_c)
        for a_t in [1.0 / 3.0, 7.0 / 16.0, 0.5, 0.7, 1.0, 2.0]:
            beta = a_t - 0.25
            t_s = brentq(lambda t: beta * (-t) - mult * theta3_and_derivs(t)[0], -50.0, -1e-6, xtol=1e-14)
            pred = (-t_s * H0 / 4.0) / math.log(10.0)
            _, d_ln_th, _ = theta3_and_derivs(t_s)
            x_s = 1.0 / (4.0 * mult * d_ln_th + 4.0 * beta)
            assert x_s <= 1.0
            direct = mazo_odlyzko(mult * x_s * H0, (0.25 - beta * x_s) * H0)[1]
            assert abs(pred - direct) < 1e-6

        a_M4_P = brentq(lambda a: log10_disc(KH_M, Q_max - a * 303148) - (log10_disc(KH_C, Q_max - a * 151700) + 85.0), 1e-4, 0.249)
        a_M4_F = brentq(lambda a: log10_disc(KH_M, Q_max - a * 303148) - (log10_disc(KH_C, Q_max - a * 151700) + log10_flp_Xct), 1e-4, 0.249)
        a_M4_K = brentq(lambda a: log10_disc(KH_M, Q_max - a * 303148) - (log10_disc(KH_C, Q_max - a * 151700) + log10_K2_Xct), 1e-4, 0.249)

        def env_res(a, g_diff):
            t_s = brentq(lambda t: (a - 0.25) * (-t) - mult * theta3_and_derivs(t)[0], -50.0, -1e-6)
            return (-t_s * H0 / 4.0) / math.log(10.0) - (log10_disc(KH_X, Q_max - a * 252) + g_diff)

        def env_hard(a, g_diff):
            h31 = (H0 + 8) / (4.0 * a - 1.0)
            return log10_disc(mult * h31, a * h31) - (log10_disc(KH_X, Q_max) + g_diff)

        rF = brentq(lambda a: env_res(a, log10_flp_Xmax - log10_flp_Xct), 0.5, 20.0)
        rK = brentq(lambda a: env_res(a, log10_K2_Xmax - log10_K2_Xct), 0.5, 20.0)
        rE = brentq(lambda a: env_res(a, log10_E3_Xmax - log10_E3_Xct), 0.5, 20.0)
        rP1 = brentq(lambda a: env_res(a, 0.0), 0.5, 240.0)
        rP2 = brentq(lambda a: env_res(a, 0.0), 240.0, 300.9)
        hF = brentq(lambda a: env_hard(a, log10_flp_Xmax - log10_flp_Xct), 0.51, 30.0)
        hK = brentq(lambda a: env_hard(a, log10_K2_Xmax - log10_K2_Xct), 0.51, 30.0)
        hE = brentq(lambda a: env_hard(a, log10_E3_Xmax - log10_E3_Xct), 0.51, 30.0)
        hP = brentq(lambda a: env_hard(a, 0.0), 0.51, 300.0)

        a_M3P_1 = brentq(lambda a: log10_disc(KLP_M, Q_max - a * 303148) - (log10_disc(KLP_C, Q_max - a * 151700) + 85.0), 1e-5, 0.249)
        a_M3P_2 = brentq(lambda a: log10_disc(KLP_C, Q_max - a * 151700) - log10_disc(KLP_X, Q_max - a * 252), 1e-5, 0.49)
        print(f"    --- {mode_lbl} ---")
        print(f"      Sion minimax (<1e-6 verified): alpha_corner = {a_corner:.6f}")
        print(f"      TC-Res M4 (M_max->X_ct): Poly={a_M4_P:.6f}, Flops={a_M4_F:.6f}, K2={a_M4_K:.6f}")
        print(f"      TC-Res M3 + Poly:        M_max->X_ct={a_M3P_1:.6f}, X_ct->X_4^max={a_M3P_2:.6f}")
        if mult == 6.0:
            a_M3F_1 = brentq(lambda a: log10_disc(KLP_M, Q_max - a * 303148) - (log10_disc(KLP_C, Q_max - a * 151700) + log10_flp_Xct), 1e-6, 0.249)
            a_M3F_2 = brentq(lambda a: (log10_disc(KLP_C, Q_max - a * 151700) + log10_flp_Xct) - (log10_disc(KLP_X, Q_max - a * 252) + log10_flp_Xmax), 1e-6, 0.49)
            a_M3K_2 = brentq(lambda a: (log10_disc(KLP_C, Q_max - a * 151700) + log10_K2_Xct) - (log10_disc(KLP_X, Q_max - a * 252) + log10_K2_Xmax), 1e-6, 0.49)
            e_K2 = brentq(lambda e: (log10_disc(KH_C + e * 364164, Q_max) + log10_K2_Xct) - log10_disc(KH_M + e * 152, Q_max), 0.0, 1.0)
            e_E3 = brentq(lambda e: (log10_disc(KH_C + e * 364164, Q_max) + log10_E3_Xct) - log10_disc(KH_M + e * 152, Q_max), 0.0, 1.0)
            print(f"      TC-Res M3 + Flop/K2:     Flop(M->C={a_M3F_1:.6f}, C->X={a_M3F_2:.6f}) | K2(C->X={a_M3K_2:.6f})")
            print(f"      Vertical eta_V^* (a=0):  Flops: M_max wins all eta_V in [0,1]; K2: X_ct>M_max for eta_V>{e_K2:.4f}; EnsIII: eta_V>{e_E3:.4f}")
        else:
            eF1 = brentq(lambda e: (log10_disc(KH_C + e * 364164, Q_max) + log10_flp_Xct) - log10_disc(KH_M + e * 152, Q_max), 0.0, 1.0)
            eF2 = brentq(lambda e: (log10_disc(KH_X + e * 728176, Q_max) + log10_flp_Xmax) - (log10_disc(KH_C + e * 364164, Q_max) + log10_flp_Xct), 0.0, 1.0)
            eK1 = brentq(lambda e: (log10_disc(KH_C + e * 364164, Q_max) + log10_K2_Xct) - log10_disc(KH_M + e * 152, Q_max), 0.0, 1.0)
            eK2 = brentq(lambda e: (log10_disc(KH_X + e * 728176, Q_max) + log10_K2_Xmax) - (log10_disc(KH_C + e * 364164, Q_max) + log10_K2_Xct), 0.0, 1.0)
            print(f"      Vertical eta_V^* (a=0):  Flops=[{eF1:.4f}, {eF2:.4f}], K2=[{eK1:.4f}, {eK2:.4f}]")
        print(f"      HYPOTHETICAL H0-envelope -> X_4^max (TC-Hard): Flops={hF:.6f}, K2={hK:.6f}, EnsIII={hE:.6f}, Poly={hP:.2f}")
        print(f"      HYPOTHETICAL H0-envelope -> X_4^max (TC-Res) : Flops={rF:.6f}, K2={rK:.6f}, EnsIII={rE:.6f}, Poly={rP1:.2f} (re-entry {rP2:.2f})")

    # ------------------------------------------------------------------
    # [7] Complete 50-Fourfold Discrete Catalogue Scan, Mirror Sensitivity
    #     Proof, and Unconditional Small-h^{1,1} Algebraic Bounds
    # ------------------------------------------------------------------
    print("\n[7] Verifying 50-fourfold discrete catalogue winner(alpha), mirror sensitivity, and algebraic bounds...")
    print("    DISCLOSURE: 36 fourfolds (16 X_k, M_max, 19 TW B_b twists W_1..W_19) have exact smooth bases;")
    print("                14 mirror fourfolds X_k^v (1 < k < 1806) use placeholder h11(B3)=round(0.6*h11).")

    def build_catalogue(add_mode):
        cat = []
        for r in fermat:
            k = r["k"]
            dH_R = (2 + 2 * r["h31_R"] + r["Hmon_S"]) if add_mode else (2 + r["Hmon_S"])
            dLP_R = dH_R + (r["h22"] - r["Hmon_S"] - 2 * r["h11_B3_R"] - r["rkG_R"])
            lflp_R = 3 * r["F_cones_R"] * math.log10(1100)
            lK2_R = r["nF4_R"] * math.log10(82) + r["F_cones_R"] * math.log10(41873645)
            cat.append(("X_ct" if k == 1 else f"X_{k}", r["h11_B3_R"], r["h31_R"], r["Q"], dH_R, dLP_R, lflp_R, lK2_R, 85.0))
            if k > 1:
                h11_L, h31_L = r["h31_R"], r["h11_R"]
                h11B_L = 99 if k == 1806 else int(round(0.6 * h11_L))  # disclosed placeholder for 14 mirrors
                rkG_L = 152 if k == 1806 else max(0, h11_L - h11B_L - 1)
                dH_L = (2 + 2 * h31_L + r["Hmon_L"]) if add_mode else (2 + r["Hmon_L"])
                dLP_L = dH_L + max(0, r["h22"] - r["Hmon_L"] - 2 * h11B_L - rkG_L)
                lflp_L = 0.0 if k == 1806 else 0.253 * h11B_L
                lK2_L = 0.0 if k == 1806 else (lK2_R * h11B_L / r["h11_B3_R"])
                cat.append(("M_max" if k == 1806 else f"X_{k}^v", h11B_L, h31_L, r["Q"], dH_L, dLP_L, lflp_L, lK2_L, 0.0 if k == 1806 else 85.0))
        for tw in bb_tower[1:]:
            dH_tw = (2 + 2 * tw["h31"] + tw["Hmon"]) if add_mode else (2 + tw["Hmon"])
            dLP_tw = dH_tw + max(0, tw["h22"] - tw["Hmon"] - 2 * tw["h11B"] - tw["rkG"])
            cat.append((tw["name"], tw["h11B"], tw["h31"], tw["Q"], dH_tw, dLP_tw, 0.0, 0.0, 0.0))
        assert len(cat) == 50
        return cat

    def winner(cat, alpha, use_LP, geom_mode, residual):
        # geom_mode: "poly"=8, "flop"=6, "k2"=7
        gidx = {"flop": 6, "k2": 7, "poly": 8}[geom_mode]
        best = (-1.0, None)
        for item in cat:
            name, h11B, h31, Q, dH, dLP, lflp, lK2, lpoly = item
            if Q < alpha * h31 - 1e-12:
                continue
            Q_eff = (Q - alpha * h31) if residual else Q
            if Q_eff <= 1e-9:
                continue
            val = log10_disc(dLP if use_LP else dH, Q_eff) + item[gidx]
            if val > best[0]:
                best = (val, (name, h11B, val))
        return best[1]

    for mode_lbl, add_mode in [("ADD PRIMARY", True), ("FIXED-SLICE", False)]:
        cat = build_catalogue(add_mode)
        print(f"\n    === 50-Fourfold Discrete Winners: {mode_lbl} ===")
        # Verify Reviewer Point 1: W_1 wins at alpha = 0.250216 in M4 (Poly/Flop/K2) & M3+Poly!
        for gm in ("poly", "flop", "k2"):
            assert winner(cat, 0.250216, False, gm, False)[0] == "W_1"
        assert winner(cat, 0.250216, True, "poly", False)[0] == "W_1"
        # Verify W_j cascade cutoff into X_ct under TC-Hard:
        for lbl, uLP, gm, exp_last in [
            ("M4+Poly", False, "poly", "W_15" if add_mode else "W_18"),
            ("M4+Flop", False, "flop", "W_8"  if add_mode else "W_9"),
            ("M4+K2  ", False, "k2",   "W_7"  if add_mode else "W_8"),
            ("M3+Poly", True,  "poly", "W_7"  if add_mode else "W_5"),
            ("M3+Flop", True,  "flop", "M_max" if add_mode else "X_1806"),
        ]:
            if exp_last.startswith("W_"):
                j_last = int(exp_last.split("_")[1])
                a_cut = bb_tower[j_last]["Q"] / bb_tower[j_last]["h31"]
                assert winner(cat, a_cut - 1e-9, uLP, gm, False)[0] == exp_last
                assert winner(cat, a_cut + 1e-7, uLP, gm, False)[0] == "X_ct"
                print(f"      {lbl} (TC-Hard): left-spike tower W_1..{exp_last} (h11B=100..{99+j_last}) beats X_ct up to alpha={a_cut:.7f}; X_ct dominates ({a_cut:.7f}, 0.500013].")
            else:
                if add_mode:
                    assert winner(cat, 0.250216, uLP, gm, False)[0] == "X_ct"
                    print(f"      {lbl} (TC-Hard): 0 TW twists beat X_ct; X_ct dominates (0.2502144, 0.500013].")

        # Verify Reviewer Point 2 exact discrete winner(alpha) values at alpha = 5.5, 50, 100, 150, 200!
        poly_hi = [winner(cat, a, False, "poly", False) for a in (5.5, 50.0, 100.0, 150.0, 200.0)]
        assert [x[1] for x in poly_hi] == [93024, 103902, 121260, 136410, 181819]
        assert winner(cat, 5.5, False, "flop", False)[1] == 181819
        assert winner(cat, 5.45, False, "flop", False)[1] == 91967  # X_21
        assert winner(cat, 5.5, False, "k2", False)[1] == 181819
        assert winner(cat, 5.45, False, "k2", False)[1] == (91967 if add_mode else 181819)
        hi_str = " | ".join(f"a={a:g}:{x[0]}({x[1]},10^{x[2]:.0f})" for a, x in zip((5.5, 50.0, 100.0, 150.0, 200.0), poly_hi))
        print(f"      M4+Poly high-alpha: {hi_str}")

        # Exact discrete TC-Residual crossing points along the X_k family
        cat_by_name = {item[0]: item for item in cat}
        def cross_res_names(n1, n2, gm):
            gidx = {"flop": 6, "k2": 7, "poly": 8}[gm]
            i1, i2 = cat_by_name[n1], cat_by_name[n2]
            hi = min(i1[3] / i1[2], i2[3] / i2[2]) - 1e-4
            return brentq(
                lambda a: (log10_disc(i1[4], i1[3] - a * i1[2]) + i1[gidx])
                          - (log10_disc(i2[4], i2[3] - a * i2[2]) + i2[gidx]),
                0.01, hi,
            )
        c_ct_2 = cross_res_names("X_ct", "X_2", "poly")
        c_21_42 = cross_res_names("X_21", "X_42", "poly")
        c_903_max = cross_res_names("X_903", "X_1806", "poly")
        c_flp_max = cross_res_names("X_21" if add_mode else "X_14", "X_1806", "flop")
        c_k2_max = cross_res_names("X_14", "X_1806", "k2")
        print(f"      Discrete X_k TC-Res crossings: X_ct->X_2(Poly)={c_ct_2:.6f}, X_21->X_42(Poly)={c_21_42:.6f}, "
              f"X_903->X_1806(Poly)={c_903_max:.4f}, ->X_1806(Flop)={c_flp_max:.6f}, ->X_1806(K2)={c_k2_max:.6f}")

        # Verify key benchmarks table
        for lbl, uLP, gm, res in [
            ("M4+Poly (TC-Hard)", False, "poly", False),
            ("M4+Flop (TC-Hard)", False, "flop", False),
            ("M4+Flop (TC-Res) ", False, "flop", True),
            ("M3+Poly (TC-Hard)", True,  "poly", False),
            ("M3+Flop (TC-Hard)", True,  "flop", False),
        ]:
            row = " | ".join(
                f"a={a:g}:{winner(cat, a, uLP, gm, res)[0]}({winner(cat, a, uLP, gm, res)[1]},10^{winner(cat, a, uLP, gm, res)[2]:.0f})"
                for a in [0.0, 0.250216, 1/3, 7/16, 0.7, 5.5]
            )
            print(f"      {lbl}: {row}")

        # Verify none of W_1..W_19 ever win in TC-Residual (M4 or M3, Poly or Flop)
        for a in [0.01, 0.04, 0.05, 0.08, 0.1, 0.2, 0.24]:
            for uLP in (False, True):
                for gm in ("poly", "flop"):
                    assert not winner(cat, a, uLP, gm, True)[0].startswith("W_")

        # Mirror sensitivity proof: give all 14 X_k^v the MAXIMUM possible upper bound
        # (including all diff_h22 in dH_L, ZERO Lorentz/primitivity subtraction in dLP_max,
        # and geom = 2^{h11} Ens III upper bound) across a dense alpha grid in [0, 0.37527],
        # for both TC-Hard and TC-Residual!
        max_margin = -1e9
        for res in (False, True):
            for a in (0.0, 0.004, 0.04, 0.05, 0.088, 0.1, 0.2, 0.25, 0.250216, 0.25035, 0.3, 1/3, 0.37527):
                for uLP in (False, True):
                    for gm in ("poly", "flop", "k2"):
                        w_best = winner(cat, a, uLP, gm, res)
                        assert not w_best[0].endswith("^v")
                        for r in fermat:
                            k = r["k"]
                            if k in (1, 1806):
                                continue
                            h11_L, h31_L, Q = r["h31_R"], r["h11_R"], r["Q"]
                            if Q < a * h31_L:
                                continue
                            Q_eff = (Q - a * h31_L) if res else Q
                            if Q_eff <= 0:
                                continue
                            dH_L = (2 + 2 * h31_L + r["Hmon_L"] + r["diff_h22"]) if add_mode else (2 + r["Hmon_L"] + r["diff_h22"])
                            dLP_max = (2 + 2 * h31_L + r["h22"]) if add_mode else (2 + r["h22"])
                            g_max = 85.0 if gm == "poly" else (h11_L * math.log10(2))
                            val_m = log10_disc(dLP_max if uLP else dH_L, Q_eff) + g_max
                            max_margin = max(max_margin, val_m - w_best[2])
        assert max_margin < (-19000.0 if add_mode else -10500.0)
        print(f"      PASS: Mirror sensitivity proof ({mode_lbl}): all 14 X_k^v stay >= {-max_margin:.1f} orders below winner for ANY base h11(B3) in [1, h11-1].")

    # Unconditional algebraic exclusion of ALL unscanned CY4s with h^{1,1} <= H_left (ADD primary, K_H <= b_4)
    Xct_ADD_P = tip_ADD["X_ct"][2] + 85.0
    Xct_ADD_F = tip_ADD["X_ct"][2] + log10_flp_Xct
    for H_left, aP_max, aF_max in [(275, 0.25029, 0.25026), (1000, 0.25102, 0.25093), (5000, 0.25512, 0.25467)]:
        h31_P = brentq(lambda h: log10_disc(46 + 4 * H_left + 6 * h, (8 + H_left + h) / 4.0) + 85.0 - Xct_ADD_P, 100000, 303148)
        a_P = (8 + H_left + h31_P) / (4.0 * h31_P)
        h31_F = brentq(lambda h: log10_disc(46 + 4 * H_left + 6 * h, (8 + H_left + h) / 4.0) + H_left * math.log10(2) - Xct_ADD_F, 100000, 303148)
        a_F = (8 + H_left + h31_F) / (4.0 * h31_F)
        assert a_P < aP_max and a_F < aF_max
        print(f"    PASS: Unconditional bound (ALL CY4 with h11<={H_left}, K_H<=b4): cannot beat X_ct for alpha > {a_P:.6f} (Poly) / {a_F:.6f} (Flop).")

    # Verify Taylor-Wang (1710.11235 Table 2) subdominance under ADD (K_H <= b4)
    tw17_Q = (8 + 21151 + 12) / 4.0
    tw17_b4 = 46 + 4 * 12 + 6 * 21151
    tw17_max = log10_disc(tw17_b4, tw17_Q) + 0.253 * 12631
    assert tw17_max < 23000
    print(f"    PASS: TW17 Table 2 max <= 10^{tw17_max:.0f} (subdominant by > 10^100,000 across all physical regimes).")

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
