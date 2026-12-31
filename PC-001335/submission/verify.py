#!/usr/bin/env python3
"""Standalone verification script for PC-001335 (Revision 1 — Issue #14842):
Intrinsic cell-size stealthiness limit of undistorted disordered trivalent two-phase networks.

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no numba, no network).
Loads compact coordinate archive `witnesses.npz` from the same directory as this script.

Verifies:
  1. Analytical results & exact two-phase FT / gradient checks:
     - [1A] Geometry constants (d_eq, K_cell, chi_2 = pi^2/32, honeycomb lattice, exact cap offset A_ov)
     - [1B] Theorem 1 (exact Gauss-Bonnet topological angle floor b^2 >= (720/7) p_{!=6} deg^2)
     - [1C] Proposition 2 (exact b = 0 fixed-angle manifold rank E-1 and exact analytical
            120-deg hexagon centroid-tilt identity proving disorder exclusion for l_max/l_min < 1+sqrt(3))
     - [1D] Proposition 1 (exact disjoint indicator FT, Q=6 GL convergence, finite-difference gradients
            for ALL FOUR objectives including exact arXiv:2607.13199 Phi_2^src = sum chi_V^2/k,
            and independent 2048^2 rasterized pixel-FFT cross-check)
     - [1E] Proposition 3 (linearized C_2v Bloch-Jacobian analysis around the perfect honeycomb crystal
            at chi_2* = 3*pi/(16*sqrt(3)) = 0.340087; explicitly scoped as a linearized honeycomb result,
            NOT a bound on general disordered networks)
  2. Independent exact Q = 6 verification of saved large-N witnesses (N = 400..2400) directly from
     raw float64 vertex coordinates & int64 edge lists in `witnesses.npz`, including:
     - Full 6-seed N = 800 purely amorphous ensemble under exact arXiv:2607.13199 Stage-2 objective
       Phi_2^src = sum_{0<|k|<=K_2} chi_V(k)^2/|k| vs plain sum vs ALM-bal / ALM-ang / ALM-len
     - Exact source system size N = 2000 (seed 201) head-to-head comparison of Unreg[src],
       Unreg[src_raw], Unreg[plain], ALM-bal, and ALM-ang
     - N = 400 frontier witnesses (Maxwell a -> 0 at chi_2=0.04, low-a Pareto at pi^2/32, and
       beyond-honeycomb disordered construction at chi_2=0.4535 > chi_2^hc)
     - N = 2400 (G = 9) frozen-interior multi-grain isotropic witnesses strictly beating the
       chi_2 = 0.24 baseline on BOTH a and b simultaneously (with c = 0, g_6 -> 0, zero Bragg peaks)
  3. Live from-scratch pure-NumPy/SciPy optimization at N = 200 (zero precomputed data):
     - Exact Stage-1 (sum S(k)/|k|, chi_1=0.37)
     - Live Maxwell a -> 0 check at chi_2 = 0.04
     - Live EXACT arXiv:2607.13199 Stage-2 objective Phi_2^src = sum chi_V(k)^2/|k|
       (both monotone log-scaled and raw sequentially-rescaled) vs plain sum at chi_2 = 0.24 and pi^2/32
     - Live ALM-bal at chi_2 = pi^2/32 and chi_2 = 0.3600 > chi_2*
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import math
import time
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.optimize import minimize
from scipy.spatial import Delaunay, cKDTree
from scipy.special import j1 as bessel_j1

R_DISK = 0.24
W_WALL = 0.08
CHI2_CELL = math.pi**2 / 32.0                     # 0.30842513753404244
CHI2_MPOINT = 3.0 * math.pi / (16.0 * math.sqrt(3.0))  # 0.3400873807939158
CHI2_HC = math.pi / (4.0 * math.sqrt(3.0))        # 0.4534498410585544


# ---------------------------------------------------------------------------
# Exact geometry, two-phase FT, non-overlap, faces, and disorder diagnostics
# ---------------------------------------------------------------------------

def gl_wall_nodes(Q=6, r=R_DISK, w=W_WALL):
    t, wt = leggauss(Q)
    y_q = 0.25 * w * (t + 1.0)
    om_q = 0.25 * w * wt
    h_q = np.sqrt(r * r - y_q * y_q)
    return y_q, om_q, h_q


def exact_wall_area_offset(r=R_DISK, w=W_WALL):
    hw = 0.5 * w
    return 2.0 * (hw * math.sqrt(r * r - hw * hw) + r * r * math.asin(hw / r))


def K_from_chi(chi, rho=1.0):
    return math.sqrt(16.0 * math.pi * rho * chi)


def min_image(d, L):
    return d - L * np.round(d / L)


def get_kvecs_half(L, K, inclusive=True):
    nmax = int(math.floor(K * L / (2.0 * math.pi))) + 1
    fac = 2.0 * math.pi / L
    ns = np.arange(-nmax, nmax + 1)
    nx, ny = np.meshgrid(ns, ns, indexing="ij")
    nx = nx.ravel()
    ny = ny.ravel()
    mask = (nx > 0) | ((nx == 0) & (ny > 0))
    kx = fac * nx[mask]
    ky = fac * ny[mask]
    k2 = kx * kx + ky * ky
    keep = (k2 <= K * K + 1e-12) if inclusive else (k2 < K * K)
    return np.stack([kx[keep], ky[keep]], axis=1)


def two_phase_chiV_only_np(pos, edges, kvecs, D_hat, L, y_q, om_q, h_q):
    M = kvecs.shape[0]
    V = L * L
    ri = pos[edges[:, 0]]
    d = min_image(pos[edges[:, 1]] - ri, L)
    ell = np.hypot(d[:, 0], d[:, 1])
    u = d / ell[:, None]
    n_vec = np.stack([-u[:, 1], u[:, 0]], axis=1)
    mid = ri + 0.5 * d
    half_ell = 0.5 * ell

    chunk = 256
    chi_V = np.empty(M, dtype=np.float64)
    I_re = np.empty(M, dtype=np.float64)
    I_im = np.empty(M, dtype=np.float64)

    for s in range(0, M, chunk):
        e_idx = min(M, s + chunk)
        kv = kvecs[s:e_idx]
        dh = D_hat[s:e_idx]
        kr_v = kv @ pos.T
        ir = dh * np.sum(np.cos(kr_v), axis=1)
        ii = -dh * np.sum(np.sin(kr_v), axis=1)

        k_par = kv @ u.T
        k_perp = kv @ n_vec.T
        F = np.zeros_like(k_par)
        for q in range(len(y_q)):
            aq = half_ell - h_q[q]
            z = k_par * aq[None, :]
            az = np.abs(z)
            z_safe = np.where(az < 1e-5, 1.0, z)
            sinc_z = np.where(az < 1e-5, 1.0 - (z * z) / 6.0, np.sin(z_safe) / z_safe)
            F += (4.0 * om_q[q]) * np.cos(k_perp * y_q[q]) * (aq[None, :] * sinc_z)

        kr_m = kv @ mid.T
        ir += np.sum(np.cos(kr_m) * F, axis=1)
        ii -= np.sum(np.sin(kr_m) * F, axis=1)
        I_re[s:e_idx] = ir
        I_im[s:e_idx] = ii
        chi_V[s:e_idx] = (ir * ir + ii * ii) / V
    return chi_V, I_re, I_im


def two_phase_loss_grad_np(pos, edges, kvecs, D_hat, km, L, y_q, om_q, h_q,
                           mode="src", nu_re=None, nu_im=None, rho_A=1.0, scale=1.0, eps_log=1e-36):
    """Exact pure-NumPy forward+adjoint loss & gradient for all Stage-2 objectives:
      - 'src':    Phi_2^src   = sum_{0<|k|<=K} chi_V(k)^2 / |k| = 2 * sum_{K+} chi_V^2 / k (arXiv:2607.13199)
      - 'logsrc': log(Phi_2^src + eps_log) (exact monotone transform of Phi_2^src)
      - 'plain':  Phi_2^plain = sum_{0<|k|<=K} chi_V(k) = 2 * sum_{K+} chi_V
      - 'alm':    sum_{K+} [ nu_re*(I_re/L) + nu_im*(I_im/L) + 0.5*rho_A*chi_V ]
    """
    M = kvecs.shape[0]
    E = edges.shape[0]
    V = L * L
    invL = 1.0 / L

    i_idx = edges[:, 0]
    j_idx = edges[:, 1]
    ri = pos[i_idx]
    d = min_image(pos[j_idx] - ri, L)
    ell = np.hypot(d[:, 0], d[:, 1])
    inv_ell = 1.0 / ell
    u = d * inv_ell[:, None]
    n_vec = np.stack([-u[:, 1], u[:, 0]], axis=1)
    mid = ri + 0.5 * d
    half_ell = 0.5 * ell

    kr_v = kvecs @ pos.T
    cos_v = np.cos(kr_v)
    sin_v = np.sin(kr_v)
    ir = D_hat * np.sum(cos_v, axis=1)
    ii = -D_hat * np.sum(sin_v, axis=1)

    k_par = kvecs @ u.T
    k_perp = kvecs @ n_vec.T
    F = np.zeros((M, E), dtype=np.float64)
    dF_dl = np.zeros((M, E), dtype=np.float64)
    dF_dth = np.zeros((M, E), dtype=np.float64)

    for q in range(len(y_q)):
        aq = half_ell - h_q[q]
        z = k_par * aq[None, :]
        az = np.abs(z)
        cz = np.cos(z)
        sz = np.sin(z)
        small = az < 1e-4
        z_safe = np.where(small, 1.0, z)
        z2 = z * z
        sinc_z = np.where(small, 1.0 - z2 / 6.0 + (z2 * z2) / 120.0, sz / z_safe)
        h_ser = np.where(
            small,
            -z / 3.0 + (z * z2) / 30.0 - (z * z2 * z2) / 840.0,
            (z * cz - sz) / (z_safe * z_safe),
        )
        g_val = aq[None, :] * sinc_z
        dg = (aq[None, :] ** 2) * h_ser
        kyq = k_perp * y_q[q]
        cky = np.cos(kyq)
        sky = np.sin(kyq)
        oq = om_q[q]
        F += (4.0 * oq) * cky * g_val
        dF_dl += (2.0 * oq) * cky * cz
        dF_dth += (4.0 * oq) * (k_par * y_q[q] * sky * g_val + k_perp * cky * dg)

    dF_dth *= inv_ell[None, :]
    kr_m = kvecs @ mid.T
    cos_m = np.cos(kr_m)
    sin_m = np.sin(kr_m)
    ir += np.sum(cos_m * F, axis=1)
    ii -= np.sum(sin_m * F, axis=1)

    chi_V = (ir * ir + ii * ii) / V
    if mode == "src":
        loss = float(scale * 2.0 * np.sum((chi_V * chi_V) / km))
        fac = (scale * 8.0 / V) * (chi_V / km)
        a_re = fac * ir
        a_im = fac * ii
    elif mode == "logsrc":
        val = float(2.0 * np.sum((chi_V * chi_V) / km))
        denom = val + eps_log
        loss = math.log(denom)
        fac = (8.0 / (V * denom)) * (chi_V / km)
        a_re = fac * ir
        a_im = fac * ii
    elif mode == "plain":
        loss = float(scale * 2.0 * np.sum(chi_V))
        fac = scale * 4.0 / V
        a_re = fac * ir
        a_im = fac * ii
    elif mode == "alm":
        irn = ir * invL
        iin = ii * invL
        loss = float(np.sum(nu_re * irn + nu_im * iin + 0.5 * rho_A * chi_V))
        a_re = (nu_re + rho_A * irn) * invL
        a_im = (nu_im + rho_A * iin) * invL
    else:
        raise ValueError(f"Unknown mode {mode}")

    im_v = -(a_re * D_hat)[:, None] * sin_v - (a_im * D_hat)[:, None] * cos_v
    grad = im_v.T @ kvecs

    P_re = a_re[:, None] * cos_m - a_im[:, None] * sin_m
    P_im = -a_re[:, None] * sin_m - a_im[:, None] * cos_m
    g_mid = (0.5 * P_im * F).T @ kvecs
    cu = np.sum(P_re * dF_dl, axis=0)
    cn = np.sum(P_re * dF_dth, axis=0)
    g_diff = cu[:, None] * u + cn[:, None] * n_vec

    np.add.at(grad, j_idx, g_mid + g_diff)
    np.add.at(grad, i_idx, g_mid - g_diff)
    return loss, grad, chi_V, ir, ii


def _seg_seg_dist(p0, p1, q0, q1):
    def cross(a, b):
        return a[0] * b[1] - a[1] * b[0]

    u = p1 - p0
    v = q1 - q0
    w0 = p0 - q0
    denom = cross(u, v)
    if abs(denom) > 1e-14:
        s = cross(v, w0) / denom
        t = cross(u, w0) / denom
        if 0.0 <= s <= 1.0 and 0.0 <= t <= 1.0:
            return 0.0

    def pt_seg(pt, a, b):
        ab = b - a
        l2 = ab[0] * ab[0] + ab[1] * ab[1]
        if l2 == 0.0:
            return math.hypot(pt[0] - a[0], pt[1] - a[1])
        tp = max(0.0, min(1.0, ((pt[0] - a[0]) * ab[0] + (pt[1] - a[1]) * ab[1]) / l2))
        return math.hypot(pt[0] - (a[0] + tp * ab[0]), pt[1] - (a[1] + tp * ab[1]))

    return min(pt_seg(p0, q0, q1), pt_seg(p1, q0, q1), pt_seg(q0, p0, p1), pt_seg(q1, p0, p1))


def check_non_overlap_fast(pos, edges, L, r=R_DISK, w=W_WALL):
    """Exact verification of all 4 non-overlap conditions accelerated via periodic cKDTree."""
    pos_mod = np.mod(pos, L)
    N = pos_mod.shape[0]
    E = edges.shape[0]

    tree_v = cKDTree(pos_mod, boxsize=L)
    dists, _ = tree_v.query(pos_mod, k=2)
    min_vv = float(np.min(dists[:, 1]))

    adj = [[] for _ in range(N)]
    for u, v in edges:
        adj[int(u)].append(int(v))
        adj[int(v)].append(int(u))
    min_angle_rad = math.pi
    for i in range(N):
        angs = []
        for j in adj[i]:
            dv = min_image(pos_mod[j] - pos_mod[i], L)
            angs.append(math.atan2(dv[1], dv[0]))
        angs.sort()
        for k in range(len(angs)):
            da = angs[(k + 1) % len(angs)] - angs[k]
            if da <= 0.0:
                da += 2.0 * math.pi
            if da < min_angle_rad:
                min_angle_rad = da
    angle_thresh = 2.0 * math.asin(w / (2.0 * r))

    ri = pos_mod[edges[:, 0]]
    de = min_image(pos_mod[edges[:, 1]] - ri, L)
    ell = np.hypot(de[:, 0], de[:, 1])
    ell2 = ell * ell
    mid = np.mod(ri + 0.5 * de, L)
    max_ell = float(np.max(ell))

    min_ve = float("inf")
    rad_ve = 0.5 * max_ell + r + 0.5 * w + 0.25
    near_v = tree_v.query_ball_point(mid, r=rad_ve)
    for e_idx in range(E):
        u_i, u_j = int(edges[e_idx, 0]), int(edges[e_idx, 1])
        cands = [v for v in near_v[e_idx] if v != u_i and v != u_j]
        if not cands:
            continue
        p_rel = min_image(pos_mod[cands] - ri[e_idx], L)
        t = np.clip((p_rel @ de[e_idx]) / ell2[e_idx], 0.0, 1.0)
        d2 = np.sum((p_rel - t[:, None] * de[e_idx][None, :]) ** 2, axis=1)
        mv = float(np.sqrt(np.min(d2)))
        if mv < min_ve:
            min_ve = mv

    tree_e = cKDTree(mid, boxsize=L)
    rad_ee = max_ell + w + 0.25
    pairs = tree_e.query_pairs(r=rad_ee)
    min_ee = float("inf")
    for e1, e2 in pairs:
        a1, b1 = int(edges[e1, 0]), int(edges[e1, 1])
        a2, b2 = int(edges[e2, 0]), int(edges[e2, 1])
        if a1 == a2 or a1 == b2 or b1 == a2 or b1 == b2:
            continue
        q0 = min_image(ri[e2] - ri[e1], L)
        d_seg = _seg_seg_dist(np.zeros(2), de[e1], q0, q0 + de[e2])
        if d_seg < min_ee:
            min_ee = d_seg

    valid = (
        min_vv >= 2.0 * r
        and min_angle_rad >= angle_thresh
        and min_ve >= r + 0.5 * w
        and min_ee >= w
    )
    return {
        "valid": valid,
        "min_vv": min_vv,
        "min_angle_deg": math.degrees(min_angle_rad),
        "min_ve": min_ve,
        "min_ee": min_ee,
    }


def extract_faces_and_geometry(pos, edges, L):
    N = pos.shape[0]
    E = edges.shape[0]
    adj = [[] for _ in range(N)]
    for e_idx in range(E):
        u, v = int(edges[e_idx, 0]), int(edges[e_idx, 1])
        adj[u].append(v)
        adj[v].append(u)

    adj_sorted = []
    bond_angles_deg = np.empty(3 * N, dtype=np.float64)
    for u in range(N):
        assert len(adj[u]) == 3, f"Non-trivalent vertex {u}: deg={len(adj[u])}"
        angs = []
        for v in adj[u]:
            dv = min_image(pos[v] - pos[u], L)
            angs.append((math.atan2(dv[1], dv[0]), v))
        angs.sort(key=lambda x: x[0])
        adj_sorted.append([x[1] for x in angs])
        for k in range(3):
            da = angs[(k + 1) % 3][0] - angs[k][0]
            if da <= 0.0:
                da += 2.0 * math.pi
            bond_angles_deg[3 * u + k] = math.degrees(da)

    next_he = {}
    for v in range(N):
        nbrs = adj_sorted[v]
        for idx, u in enumerate(nbrs):
            next_he[(u, v)] = (v, nbrs[(idx - 1) % 3])

    visited = set()
    faces = []
    he_to_face = {}
    for u in range(N):
        for v in adj_sorted[u]:
            he = (u, v)
            if he in visited:
                continue
            face = []
            cur = he
            fid = len(faces)
            while cur not in visited:
                visited.add(cur)
                he_to_face[cur] = fid
                face.append(cur[0])
                cur = next_he[cur]
                assert len(face) <= 100, "Face did not close"
            faces.append(face)

    F = len(faces)
    assert F == N // 2, f"Euler check failed: F={F}, N/2={N//2}"
    areas = np.empty(F, dtype=np.float64)
    face_centers = np.empty((F, 2), dtype=np.float64)
    face_sides = np.empty(F, dtype=np.int64)

    for fid, face in enumerate(faces):
        k = len(face)
        face_sides[fid] = k
        pts = np.empty((k, 2), dtype=np.float64)
        pts[0] = pos[face[0]]
        for idx in range(1, k):
            pts[idx] = pts[idx - 1] + min_image(pos[face[idx]] - pts[idx - 1], L)
        x, y = pts[:, 0], pts[:, 1]
        xn, yn = np.roll(x, -1), np.roll(y, -1)
        cross = x * yn - xn * y
        area2 = float(np.sum(cross))
        areas[fid] = 0.5 * area2
        cx = float(np.sum((x + xn) * cross)) / (3.0 * area2)
        cy = float(np.sum((y + yn) * cross)) / (3.0 * area2)
        face_centers[fid, 0] = cx % L
        face_centers[fid, 1] = cy % L

    dual_edges = np.empty((E, 2), dtype=np.int64)
    for e_idx in range(E):
        u, v = int(edges[e_idx, 0]), int(edges[e_idx, 1])
        dual_edges[e_idx, 0] = he_to_face[(u, v)]
        dual_edges[e_idx, 1] = he_to_face[(v, u)]

    d = min_image(pos[edges[:, 1]] - pos[edges[:, 0]], L)
    bond_lengths = np.hypot(d[:, 0], d[:, 1])
    mean_ell = float(np.mean(bond_lengths))
    a_cv = float(np.std(bond_lengths) / mean_ell)
    b_rms = float(np.sqrt(np.mean((bond_angles_deg - 120.0) ** 2)))
    c_small = float(np.mean(areas < 0.5 * (L * L / F)))
    return {
        "faces": faces,
        "adj_triples": np.array(adj_sorted, dtype=np.int64),
        "areas": areas,
        "face_centers": face_centers,
        "face_sides": face_sides,
        "dual_edges": dual_edges,
        "a": a_cv,
        "b": b_rms,
        "c": c_small,
        "mean_ell": mean_ell,
        "min_ell": float(np.min(bond_lengths)),
        "min_area": float(np.min(areas)),
        "min_angle_deg": float(np.min(bond_angles_deg)),
        "area_sum_err": abs(float(np.sum(areas)) - L * L),
    }


def compute_g6_cell_centers(face_centers, dual_edges, L, dr=0.25):
    F = face_centers.shape[0]
    adj = [[] for _ in range(F)]
    for f1, f2 in dual_edges:
        if f1 != f2:
            adj[int(f1)].append(int(f2))
            adj[int(f2)].append(int(f1))
    psi6 = np.zeros(F, dtype=np.complex128)
    for f in range(F):
        nbrs = adj[f]
        s = 0.0 + 0.0j
        for nb in nbrs:
            dv = min_image(face_centers[nb] - face_centers[f], L)
            ang = math.atan2(dv[1], dv[0])
            s += complex(math.cos(6.0 * ang), math.sin(6.0 * ang))
        psi6[f] = s / len(nbrs)
    global_Psi6 = float(abs(np.mean(psi6)))

    diff = min_image(face_centers[:, None, :] - face_centers[None, :, :], L)
    dist = np.hypot(diff[:, :, 0], diff[:, :, 1])
    corr = (psi6[:, None] * np.conj(psi6[None, :])).real
    iu, ju = np.triu_indices(F, k=1)
    d_pair = dist[iu, ju]
    c_pair = corr[iu, ju]

    rmax = 0.5 * L
    nbins = max(1, int(math.floor(rmax / dr)))
    edges_r = np.linspace(0.0, nbins * dr, nbins + 1)
    counts, _ = np.histogram(d_pair, bins=edges_r)
    sums, _ = np.histogram(d_pair, bins=edges_r, weights=c_pair)
    g6 = np.zeros(nbins, dtype=np.float64)
    nz = counts > 0
    g6[nz] = sums[nz] / counts[nz]
    r_mid = 0.5 * (edges_r[:-1] + edges_r[1:])
    I6 = float(np.sum(g6) * dr)
    tail_mask = (r_mid >= 0.25 * L) & nz
    g6_tail = float(np.mean(g6[tail_mask])) if np.any(tail_mask) else 0.0
    return {"global_Psi6": global_Psi6, "I6": I6, "g6_tail": g6_tail, "r_mid": r_mid, "g6": g6}


# ---------------------------------------------------------------------------
# PART 1: Exact Analytical Results & Linearized Honeycomb Analysis
# ---------------------------------------------------------------------------

def verify_part1_analytical():
    print("=" * 84)
    print("PART 1: ANALYTICAL THEOREMS, PROPOSITIONS & EXACT TWO-PHASE FT/GRADIENT VALIDATION")
    print("=" * 84)

    d_eq = 2.0 * math.sqrt(2.0 / math.pi)
    K_cell = 2.0 * math.pi / d_eq
    chi2_cell = K_cell**2 / (16.0 * math.pi)
    assert abs(chi2_cell - math.pi**2 / 32.0) < 1e-15
    a_hc = math.sqrt(4.0 / math.sqrt(3.0))
    b_hc = a_hc / math.sqrt(3.0)
    G1_hc = 4.0 * math.pi / (math.sqrt(3.0) * a_hc)
    chi2_hc = G1_hc**2 / (16.0 * math.pi)
    assert abs(chi2_hc - math.pi / (4.0 * math.sqrt(3.0))) < 1e-15
    A_ov = exact_wall_area_offset()
    phi2_hc = math.pi * R_DISK**2 + 1.5 * (W_WALL * b_hc - A_ov)
    print(f"[1A] Constants: d_eq={d_eq:.8f}, K_cell={K_cell:.8f}, chi2_cell=pi^2/32={chi2_cell:.8f}")
    print(f"     Honeycomb: a={a_hc:.8f}, b={b_hc:.8f}, |G1|={G1_hc:.8f}, chi2_hc={chi2_hc:.8f}")
    print(f"     Exact wall cap offset A_ov={A_ov:.8f}, honeycomb phi_2={phi2_hc:.8f}")

    # 1B. Theorem 1: Gauss-Bonnet algebraic identity
    for n in range(3, 51):
        if n == 6:
            continue
        lhs = (n - 6) ** 2 / n + (n - 6) / 35.0 - 6.0 / 35.0
        rhs = 36.0 * (n - 5) * (n - 7) / (35.0 * n)
        assert abs(lhs - rhs) < 1e-13 and rhs >= -1e-15
    gb_const = 720.0 / 7.0
    print(f"[1B] Theorem 1 (Gauss-Bonnet): identity verified n=3..50; b^2 >= (720/7)*p_non6 = {gb_const:.6f}*p_non6 deg^2")

    # 1C. Proposition 2: b = 0 fixed-angle manifold rank & EXACT analytical centroid-tilt identity
    nvecs = [(1.0, 0.0), (-0.5, math.sqrt(3.0) / 2.0), (-0.5, -math.sqrt(3.0) / 2.0)]
    ranks_ok = []
    for nx in (4, 6, 8, 10):
        N = 2 * nx * nx
        E = 3 * nx * nx
        M_mat = np.zeros((E, 2 * N), dtype=np.float64)
        row = 0
        for i in range(nx):
            for j in range(nx):
                a_id = 2 * (i * nx + j)
                b_ids = [
                    2 * (i * nx + j) + 1,
                    2 * (i * nx + ((j - 1) % nx)) + 1,
                    2 * (((i + 1) % nx) * nx + ((j - 1) % nx)) + 1,
                ]
                for k in range(3):
                    nx_v, ny_v = nvecs[k]
                    M_mat[row, 2 * b_ids[k]] = nx_v
                    M_mat[row, 2 * b_ids[k] + 1] = ny_v
                    M_mat[row, 2 * a_id] = -nx_v
                    M_mat[row, 2 * a_id + 1] = -ny_v
                    row += 1
        rk = int(np.linalg.matrix_rank(M_mat))
        null_dim = 2 * N - rk - 2
        assert rk == E - 1 and null_dim == N // 2 - 1
        ranks_ok.append(f"{nx}x{nx}:dim={null_dim}")

    # Verify exact closed-form identity: 6*D_tot*d - 6*N_tot*(2u+d) == d*(t-u)^2*(s0 + 2*s3) >= 0
    # and sharp bound |X|/Y <= (1/sqrt(3))*(R-1)/(R+1) < tan(15 deg) iff R < 1 + sqrt(3)
    rng = np.random.default_rng(0)
    s3_rt = math.sqrt(3.0)
    e_hex = [np.array([math.cos(k * math.pi / 3.0), math.sin(k * math.pi / 3.0)]) for k in range(6)]
    max_id_err = 0.0
    max_geo_err = 0.0
    for _ in range(5000):
        u, v, t, s3_side = rng.uniform(0.2, 4.0, size=4)
        if v < u:
            u, v = v, u
        d_vu = v - u
        s0 = s3_side + t - u
        if s0 <= 0.05:
            continue
        N_tot = 0.5 * d_vu * ((d_vu + 2.0 * t) * s0 + u * d_vu + 2.0 * u * t - t * t)
        D_tot = 0.5 * (u + d_vu + t) ** 2 * s0 + u**3 / 3.0 + u * (v * v - u * u) / 2.0 + u * (2.0 * v * t + t * t) / 2.0 - (t**3 / 3.0 + v * t * t / 2.0)
        lhs = 6.0 * D_tot * d_vu - 6.0 * N_tot * (2.0 * u + d_vu)
        rhs = d_vu * (t - u) ** 2 * (s0 + 2.0 * s3_side)
        max_id_err = max(max_id_err, abs(lhs - rhs))
        assert N_tot / D_tot <= d_vu / (2.0 * u + d_vu) + 1e-13
        # Direct Shoelace centroid cross-check on first 200 samples
        if _ < 200:
            sides = [s0, v, t, s3_side, v + s0 - s3_side, u]
            pts = np.zeros((6, 2))
            pts[0] = [-0.5 * s0, 0.0]
            for k in range(5):
                pts[k + 1] = pts[k] + sides[k] * e_hex[k]
            x, y = pts[:, 0], pts[:, 1]
            xn, yn = np.roll(x, -1), np.roll(y, -1)
            cr = x * yn - xn * y
            A2 = float(np.sum(cr))
            X_c = float(np.sum((x + xn) * cr)) / (3.0 * A2)
            Y_c = float(np.sum((y + yn) * cr)) / (3.0 * A2)
            max_geo_err = max(max_geo_err, abs(X_c / Y_c - (N_tot / (s3_rt * D_tot))))
    R_crit = 1.0 + s3_rt
    tilt_crit = math.degrees(math.atan((1.0 / s3_rt) * (R_crit - 1.0) / (R_crit + 1.0)))
    tilt_R3 = math.degrees(math.atan((1.0 / s3_rt) * (3.0 - 1.0) / (3.0 + 1.0)))
    assert abs(tilt_crit - 15.0) < 1e-13 and max_id_err < 1e-10 and max_geo_err < 1e-13
    print(f"[1C] Proposition 2 (b=0): exact rank=E-1 -> dim=N/2-1 ({', '.join(ranks_ok)});")
    print(f"     Exact 120-deg hex tilt identity verified (err={max_id_err:.2e}, Shoelace err={max_geo_err:.2e}):")
    print(f"     Sharp disorder exclusion threshold R < 1+sqrt(3)={R_crit:.5f} (tilt={tilt_crit:.2f}deg; at R=3 sym hex hits {tilt_R3:.2f}deg)")

    # 1D. Proposition 1: Exact two-phase FT quadrature, FD gradients for ALL objectives (incl. Phi_2^src), 2048^2 pixel FFT
    L_t = 4.0
    pos_t = np.array([[0.8, 0.8], [2.0, 0.9], [3.1, 1.2], [0.9, 2.2], [2.1, 2.4], [3.3, 2.6]])
    edges_t = np.array([[0, 1], [1, 2], [2, 0], [3, 4], [4, 5], [5, 3], [0, 3], [1, 4], [2, 5]])
    kv_t = get_kvecs_half(L_t, 6.0, inclusive=True)
    km_t = np.linalg.norm(kv_t, axis=1)
    dh_t = (2.0 * math.pi * R_DISK / km_t) * bessel_j1(km_t * R_DISK)
    _, ir16, ii16 = two_phase_chiV_only_np(pos_t, edges_t, kv_t, dh_t, L_t, *gl_wall_nodes(16))
    I16 = ir16 + 1j * ii16
    q_errs = {}
    for Q in (2, 3, 4, 6):
        _, irq, iiq = two_phase_chiV_only_np(pos_t, edges_t, kv_t, dh_t, L_t, *gl_wall_nodes(Q))
        q_errs[Q] = float(np.max(np.abs((irq + 1j * iiq) - I16)))
    assert q_errs[6] < 1e-15 and q_errs[4] < 1e-12
    ell_sum = sum(float(np.linalg.norm(min_image(pos_t[j] - pos_t[i], L_t))) for i, j in edges_t)
    area_exact = len(pos_t) * math.pi * R_DISK**2 + W_WALL * ell_sum - len(edges_t) * A_ov
    _, ir0, _ = two_phase_chiV_only_np(pos_t, edges_t, np.array([[0.0, 0.0]]), np.array([math.pi * R_DISK**2]), L_t, *gl_wall_nodes(6))
    assert abs(ir0[0] - area_exact) < 1e-14

    y6, om6, h6 = gl_wall_nodes(6)
    nu_r = rng.normal(size=len(kv_t))
    nu_i = rng.normal(size=len(kv_t))
    eps = 1e-7
    fd_errs = {}
    for mode in ("src", "logsrc", "plain", "alm"):
        _, g0, _, _, _ = two_phase_loss_grad_np(pos_t, edges_t, kv_t, dh_t, km_t, L_t, y6, om6, h6,
                                                mode=mode, nu_re=nu_r, nu_im=nu_i, rho_A=2.0)
        g_fd = np.zeros_like(g0)
        for iv in range(len(pos_t)):
            for c in range(2):
                p1 = pos_t.copy(); p1[iv, c] += eps
                p2 = pos_t.copy(); p2[iv, c] -= eps
                lp, _, _, _, _ = two_phase_loss_grad_np(p1, edges_t, kv_t, dh_t, km_t, L_t, y6, om6, h6,
                                                        mode=mode, nu_re=nu_r, nu_im=nu_i, rho_A=2.0)
                lm, _, _, _, _ = two_phase_loss_grad_np(p2, edges_t, kv_t, dh_t, km_t, L_t, y6, om6, h6,
                                                        mode=mode, nu_re=nu_r, nu_im=nu_i, rho_A=2.0)
                g_fd[iv, c] = (lp - lm) / (2.0 * eps)
        fd_errs[mode] = float(np.max(np.abs(g0 - g_fd)) / max(float(np.max(np.abs(g0))), 1e-30))
        assert fd_errs[mode] < 1e-7

    G = 2048
    xs = (np.arange(G) + 0.5) * (L_t / G)
    XX, YY = np.meshgrid(xs, xs, indexing="ij")
    ind = np.zeros((G, G), dtype=np.float64)
    for p in pos_t:
        dx = min_image(XX - p[0], L_t)
        dy = min_image(YY - p[1], L_t)
        ind[(dx * dx + dy * dy) <= R_DISK * R_DISK] = 1.0
    for i, j in edges_t:
        d = min_image(pos_t[j] - pos_t[i], L_t)
        ell = math.hypot(d[0], d[1])
        ux, uy = d[0] / ell, d[1] / ell
        mx, my = pos_t[i, 0] + 0.5 * d[0], pos_t[i, 1] + 0.5 * d[1]
        rx = min_image(XX - mx, L_t)
        ry = min_image(YY - my, L_t)
        ind[(np.abs(rx * ux + ry * uy) <= 0.5 * ell) & (np.abs(-rx * uy + ry * ux) <= 0.5 * W_WALL)] = 1.0
    fft_ind = np.fft.fft2(ind) * (L_t / G) ** 2
    pix_errs = []
    for m in range(min(15, len(kv_t))):
        kx, ky = kv_t[m]
        nx = int(round(kx * L_t / (2.0 * math.pi)))
        ny = int(round(ky * L_t / (2.0 * math.pi)))
        val = fft_ind[nx % G, ny % G] * np.exp(-1j * (kx + ky) * 0.5 * L_t / G)
        pix_errs.append(abs(val - I16[m]))
    assert max(pix_errs) < 2e-3
    print(f"[1D] Proposition 1 (Exact FT): |I_Q - I_16| Q=2:{q_errs[2]:.2e}, Q=3:{q_errs[3]:.2e}, Q=4:{q_errs[4]:.2e}, Q=6:{q_errs[6]:.2e}")
    print(f"     Area err={abs(ir0[0]-area_exact):.1e}, 2048^2 pixel-FFT max err={max(pix_errs):.2e}")
    print(f"     FD grad rel errs: src(chi_V^2/k)={fd_errs['src']:.2e}, logsrc={fd_errs['logsrc']:.2e}, plain={fd_errs['plain']:.2e}, alm={fd_errs['alm']:.2e}")

    # 1E. Proposition 3: Linearized C_2v Bloch-Jacobian Analysis Around the Perfect Honeycomb Crystal
    # (Strictly a linearized perfect-honeycomb result; NOT a bound on general disordered networks!)
    a1 = np.array([a_hc, 0.0])
    a2 = np.array([0.5 * a_hc, 0.5 * math.sqrt(3.0) * a_hc])
    rA = np.array([0.0, 0.0])
    rB = np.array([0.0, b_hc])
    b1 = math.pi * np.array([a2[1], -a2[0]])
    b2 = math.pi * np.array([-a1[1], a1[0]])
    R_bonds = [np.array([0.0, 0.0]), -a2, a1 - a2]
    Gs = np.array([i * b1 + j * b2 for i in range(-3, 4) for j in range(-3, 4)])

    def bloch_row(q, G):
        k = q + G
        km = math.hypot(k[0], k[1])
        dh = (2.0 * math.pi * R_DISK / km) * bessel_j1(km * R_DISK) if km > 0 else math.pi * R_DISK**2
        row = np.zeros(4, dtype=np.complex128)
        row[0:2] += -1j * k * dh * np.exp(-1j * np.dot(k, rA))
        row[2:4] += -1j * k * dh * np.exp(-1j * np.dot(k, rB))
        for R in R_bonds:
            rj = rB + R
            d = rj - rA
            ell = math.hypot(d[0], d[1])
            u = d / ell
            n = np.array([-u[1], u[0]])
            mid = 0.5 * (rA + rj)
            kp = float(np.dot(k, u))
            kn = float(np.dot(k, n))
            F_val = 0.0
            dF_dl = 0.0
            dF_dth = 0.0
            for qi in range(len(y6)):
                aq = 0.5 * ell - h6[qi]
                z = kp * aq
                cz = math.cos(z)
                if abs(z) < 1e-4:
                    z2 = z * z
                    sinc_z = 1.0 - z2 / 6.0 + (z2 * z2) / 120.0
                    h_ser = -z / 3.0 + (z * z2) / 30.0 - (z * z2 * z2) / 840.0
                else:
                    sz = math.sin(z)
                    sinc_z = sz / z
                    h_ser = (z * cz - sz) / (z * z)
                g_val = aq * sinc_z
                dg = aq * aq * h_ser
                cky = math.cos(kn * y6[qi])
                sky = math.sin(kn * y6[qi])
                oq = om6[qi]
                F_val += 4.0 * oq * cky * g_val
                dF_dl += 2.0 * oq * cky * cz
                dF_dth += 4.0 * oq * (kp * y6[qi] * sky * g_val + kn * cky * dg)
            dF_dth /= ell
            ph_m = np.exp(-1j * np.dot(k, mid))
            g_mid = ph_m * (-0.5j * k * F_val)
            g_diff = ph_m * (dF_dl * u + dF_dth * n)
            row[0:2] += g_mid - g_diff
            row[2:4] += np.exp(1j * np.dot(q, R)) * (g_mid + g_diff)
        return row

    qs = []
    for f1 in np.linspace(-0.48, 0.48, 13):
        for f2 in np.linspace(-0.48, 0.48, 13):
            q = f1 * b1 + f2 * b2
            d0 = float(np.linalg.norm(q))
            if d0 < 0.05:
                continue
            if d0 <= float(np.min(np.linalg.norm(q - Gs[np.linalg.norm(Gs, axis=1) > 1e-6], axis=1))) + 1e-9:
                qs.append(q)
    print(f"[1E] Proposition 3 (Linearized Honeycomb Bloch Jacobian; crystal-perturbation result only):")
    print(f"     chi_2* = 3*pi/(16*sqrt(3)) = {CHI2_MPOINT:.8f} (K_4 = {K_from_chi(CHI2_MPOINT):.6f})")
    for c2 in (0.24, CHI2_CELL, 0.33):
        K = K_from_chi(c2)
        min_norm_sv = float("inf")
        max_m = 0
        for q in qs:
            ks = q[None, :] + Gs
            km = np.linalg.norm(ks, axis=1)
            idx = np.where((km > 1e-9) & (km < K))[0]
            max_m = max(max_m, len(idx))
            J = np.array([bloch_row(q, Gs[g]) for g in idx])
            sv = np.linalg.svd(J, compute_uv=False)
            min_norm_sv = min(min_norm_sv, float(sv[-1]) / min(float(np.linalg.norm(q)), 1.0))
        assert max_m == 3 and min_norm_sv > 0.15
        print(f"     Below chi_2*: chi2={c2:.4f} -> max_m={max_m}, min(sigma_min/min(|q|,1))={min_norm_sv:.4f} > 0")

    qM = 0.5 * b1
    e_par = b1 / np.linalg.norm(b1)
    e_perp = np.array([-e_par[1], e_par[0]])
    K40 = K_from_chi(0.40)
    svs_sym = {}
    for name, dq in [("M exact", np.zeros(2)), ("Gamma-M +0.1", 0.1 * e_par), ("M-K +0.1", 0.1 * e_perp),
                     ("off (0.1,0.1)", 0.1 * e_par + 0.1 * e_perp), ("off (0.2,0.2)", 0.2 * e_par + 0.2 * e_perp)]:
        q = qM + dq
        ks = q[None, :] + Gs
        idx = np.where((np.linalg.norm(ks, axis=1) > 1e-9) & (np.linalg.norm(ks, axis=1) < K40))[0]
        assert len(idx) == 4
        J = np.array([bloch_row(q, Gs[g]) for g in idx])
        sv = np.linalg.svd(J, compute_uv=False)
        svs_sym[name] = float(sv[-1])
        print(f"     Above chi_2* (0.40) {name:14s}: m=4, sigma_4 = {sv[-1]:.4e}")
    assert svs_sym["M exact"] < 1e-14 and svs_sym["Gamma-M +0.1"] < 1e-14 and svs_sym["M-K +0.1"] < 1e-14
    ratio_quad = svs_sym["off (0.2,0.2)"] / svs_sym["off (0.1,0.1)"]
    assert 3.8 < ratio_quad < 4.1
    print(f"     Off-axis quadratic scaling: sigma_4(0.2,0.2)/sigma_4(0.1,0.1) = {ratio_quad:.4f} (~4.0)")


# ---------------------------------------------------------------------------
# PART 2: Independent Exact Q=6 Verification of Saved Archive `witnesses.npz`
# ---------------------------------------------------------------------------

def _verify_one_witness(pos, edges, c2, y6, om6, h6, y2, om2, h2, k_bragg=6.0):
    N = pos.shape[0]
    L = math.sqrt(float(N))
    inf = extract_faces_and_geometry(pos, edges, L)
    ov = check_non_overlap_fast(pos, edges, L)
    g6 = compute_g6_cell_centers(inf["face_centers"], inf["dual_edges"], L)

    K = K_from_chi(c2)
    kv_all = get_kvecs_half(L, max(K, k_bragg), inclusive=True)
    km_all = np.linalg.norm(kv_all, axis=1)
    dh_all = (2.0 * math.pi * R_DISK / km_all) * bessel_j1(km_all * R_DISK)
    m_st = km_all <= K + 1e-12
    cv_st, _, _ = two_phase_chiV_only_np(pos, edges, kv_all[m_st], dh_all[m_st], L, y6, om6, h6)
    cv_hi, _, _ = two_phase_chiV_only_np(pos, edges, kv_all[~m_st], dh_all[~m_st], L, y2, om2, h2)
    maxX = float(np.max(cv_st))
    phi2_src = float(2.0 * np.sum((cv_st * cv_st) / km_all[m_st]))
    bragg = float(np.max(cv_hi))

    p_non6 = 1.0 - float(np.mean(inf["face_sides"] == 6))
    gb_floor = math.sqrt((720.0 / 7.0) * p_non6)
    assert inf["area_sum_err"] < 1e-11
    assert inf["b"] >= gb_floor - 1e-9, "Gauss-Bonnet violated!"
    assert inf["c"] == 0.0
    assert bragg / N < 0.002, f"Bragg peak suspected ({bragg/N:.4f})"
    return inf, ov, g6, maxX, phi2_src, bragg, gb_floor


def verify_part2_witnesses():
    print("\n" + "=" * 84)
    print("PART 2: INDEPENDENT EXACT Q=6 VERIFICATION OF SAVED WITNESSES (`witnesses.npz`)")
    print("=" * 84)
    npz_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "witnesses.npz")
    data = np.load(npz_path)
    y6, om6, h6 = gl_wall_nodes(6)
    y2, om2, h2 = gl_wall_nodes(2)

    # 2A. 6-seed N = 800 Purely Amorphous Ensemble (recomputed directly from raw coords!)
    print("\n[2A] 6-Seed N=800 Purely Amorphous Ensemble (recomputed directly from float64 coords):")
    seeds800 = [101, 102, 103, 104, 105, 106]
    ens_specs = [
        ("unreg_src_024",  0.24,      1e-15),
        ("unreg_src_cell", CHI2_CELL, 1e-15),
        ("alm_bal_024",    0.24,      1e-15),
        ("alm_bal_cell",   CHI2_CELL, 1e-15),
        ("alm_ang_cell",   CHI2_CELL, 1e-15),
    ]
    ens_stats = {}
    for proto, c2, tol in ens_specs:
        a_l, b_l, ml_l, ov_l, mx_l, p2_l, p6_l, i6_l, br_l = [], [], [], [], [], [], [], [], []
        for s in seeds800:
            pos = data[f"N800_s{s}_{proto}"]
            edges = data[f"N800_s{s}_edges"]
            inf, ov, g6, maxX, phi2_src, bragg, _ = _verify_one_witness(pos, edges, c2, y6, om6, h6, y2, om2, h2)
            assert maxX < tol, f"N800_s{s}_{proto}: maxX={maxX:.2e} >= {tol:.2e}"
            a_l.append(inf["a"]); b_l.append(inf["b"]); ml_l.append(inf["min_ell"])
            ov_l.append(ov["valid"]); mx_l.append(maxX); p2_l.append(phi2_src)
            p6_l.append(g6["global_Psi6"]); i6_l.append(g6["I6"]); br_l.append(bragg)
        ens_stats[proto] = {
            "a_mean": float(np.mean(a_l)), "a_std": float(np.std(a_l, ddof=1)),
            "b_mean": float(np.mean(b_l)), "b_std": float(np.std(b_l, ddof=1)),
            "ov_rate": float(np.mean(ov_l)), "minL_min": float(np.min(ml_l)),
        }
        print(
            f"  {proto:16s} (6 seeds) | a={np.mean(a_l):.4f}+/-{np.std(a_l,ddof=1):.4f} "
            f"b={np.mean(b_l):5.2f}+/-{np.std(b_l,ddof=1):.2f}deg c=0 | "
            f"minL={np.min(ml_l):.3f}(mean {np.mean(ml_l):.3f}) ov={100*np.mean(ov_l):5.1f}% | "
            f"medMaxX={np.median(mx_l):.2e} Phi2_src={np.median(p2_l):.2e} | Psi6={np.mean(p6_l):.3f} I6={np.mean(i6_l):.3f}"
        )
    assert ens_stats["unreg_src_024"]["ov_rate"] == 1.0
    assert ens_stats["unreg_src_cell"]["ov_rate"] < 0.5   # 2/6 = 33.3% valid (66.7% overlap failure!)
    assert ens_stats["alm_bal_cell"]["ov_rate"] == 1.0
    assert ens_stats["alm_ang_cell"]["ov_rate"] == 1.0
    assert ens_stats["alm_bal_cell"]["b_mean"] < ens_stats["unreg_src_024"]["b_mean"]
    assert ens_stats["alm_bal_cell"]["a_mean"] < 1.05 * ens_stats["unreg_src_024"]["a_mean"]

    # 2B. Key Individual Large-N Witnesses (N=400, 800 objective comparison, N=2000 exact source size, N=2400 multi-grain)
    print("\n[2B] Key Individual Witnesses (N=400..2400, exact Q=6 verification):")
    indiv_specs = [
        ("N400_s401_maxwell_004",   "N400_s401_edges",  0.04,      True,  1e-14, 6.0),
        ("N400_s401_maxwell_cell",  "N400_s401_edges",  CHI2_CELL, True,  1e-14, 6.0),
        ("N400_s401_highchi_04535", "N400_s401_edges",  0.4535,    True,  1e-12, 7.0),
        ("N800_s101_unreg_src_024", "N800_s101_edges",  0.24,      True,  1e-15, 6.0),
        ("N800_s101_unreg_srcraw_024", "N800_s101_edges", 0.24,    True,  1e-15, 6.0),
        ("N800_s101_unreg_plain_024", "N800_s101_edges", 0.24,     True,  1e-15, 6.0),
        ("N800_s101_unreg_src_cell", "N800_s101_edges", CHI2_CELL, True,  1e-15, 6.0),
        ("N800_s101_unreg_srcraw_cell", "N800_s101_edges", CHI2_CELL, True, 1e-15, 6.0),
        ("N800_s101_unreg_plain_cell", "N800_s101_edges", CHI2_CELL, True, 1e-15, 6.0),
        ("N800_s101_alm_len_cell",  "N800_s101_edges",  CHI2_CELL, True,  1e-15, 6.0),
        ("N800_s101_alm_bal_0335",  "N800_s101_edges",  0.3350,    True,  1e-15, 6.0),
        ("N800_s101_alm_bal_036",   "N800_s101_edges",  0.3600,    True,  1e-14, 6.0),
        ("N800_s101_alm_bal_040",   "N800_s101_edges",  0.4000,    True,  1e-12, 6.0),
        ("N2000_s201_unreg_src_024",    "N2000_s201_edges", 0.24,      True,  1e-14, 6.0),
        ("N2000_s201_unreg_srcraw_024", "N2000_s201_edges", 0.24,      True,  1e-14, 6.0),
        ("N2000_s201_unreg_plain_024",  "N2000_s201_edges", 0.24,      True,  1e-14, 6.0),
        ("N2000_s201_unreg_src_cell",   "N2000_s201_edges", CHI2_CELL, False, 1e-14, 6.0),
        ("N2000_s201_unreg_srcraw_cell","N2000_s201_edges", CHI2_CELL, False, 1e-14, 6.0),
        ("N2000_s201_unreg_plain_cell", "N2000_s201_edges", CHI2_CELL, False, 1e-14, 6.0),
        ("N2000_s201_alm_bal_cell",     "N2000_s201_edges", CHI2_CELL, True,  1e-14, 6.0),
        ("N2000_s201_alm_ang_cell",     "N2000_s201_edges", CHI2_CELL, True,  1e-14, 6.0),
        ("N2400_mg_lowA_cell",          "N2400_mg_edges",   CHI2_CELL, True,  1e-13, 6.0),
        ("N2400_mg_lowB_cell",          "N2400_mg_edges",   CHI2_CELL, True,  1e-13, 6.0),
        ("N2400_mg_aboveMpt_036",       "N2400_mg_edges",   0.3600,    True,  1e-12, 6.0),
    ]
    res = {}
    for pname, ename, c2, exp_ov, tol, kb in indiv_specs:
        pos = data[pname]
        edges = data[ename]
        N = pos.shape[0]
        inf, ov, g6, maxX, phi2_src, bragg, gb_fl = _verify_one_witness(pos, edges, c2, y6, om6, h6, y2, om2, h2, k_bragg=kb)
        assert ov["valid"] == exp_ov, f"{pname}: expected ov={exp_ov}, got {ov['valid']}"
        assert maxX < tol, f"{pname}: maxX={maxX:.2e} >= {tol:.2e}"
        res[pname] = (inf, ov, g6, maxX, phi2_src, bragg)
        print(
            f"  {pname:29s} | N={N:4d} chi2={c2:.4f} | maxX={maxX:.2e} | "
            f"a={inf['a']:.4f} b={inf['b']:5.2f}d (fl={gb_fl:4.2f}) minL={inf['min_ell']:.3f} ov={str(ov['valid']):5s} | "
            f"Psi6={g6['global_Psi6']:.3f} I6={g6['I6']:5.3f} g6t={g6['g6_tail']:+.4f} | bragg={bragg:.2f}(/N={bragg/N:.4f})"
        )

    # Assertions on key claims
    assert res["N400_s401_maxwell_004"][0]["a"] < 1e-4
    assert res["N400_s401_maxwell_cell"][0]["a"] < 0.05
    # Exact equivalence of Unreg[src] vs Unreg[src_raw] and close match to Unreg[plain] at N=2000
    assert abs(res["N2000_s201_unreg_src_024"][0]["a"] - res["N2000_s201_unreg_srcraw_024"][0]["a"]) < 5e-4
    assert abs(res["N2000_s201_unreg_src_cell"][0]["a"] - res["N2000_s201_unreg_srcraw_cell"][0]["a"]) < 5e-4
    assert abs(res["N2000_s201_unreg_src_cell"][0]["a"] - res["N2000_s201_unreg_plain_cell"][0]["a"]) < 1e-3
    # Multi-grain strictly beats N=2000 Unreg[src] chi2=0.24 baseline on BOTH a AND b simultaneously!
    a0_2000 = res["N2000_s201_unreg_src_024"][0]["a"]
    b0_2000 = res["N2000_s201_unreg_src_024"][0]["b"]
    assert res["N2400_mg_lowA_cell"][0]["a"] < 0.75 * a0_2000 and res["N2400_mg_lowA_cell"][0]["b"] < 0.85 * b0_2000
    assert res["N2400_mg_lowB_cell"][0]["a"] < 0.90 * a0_2000 and res["N2400_mg_lowB_cell"][0]["b"] < 0.70 * b0_2000
    assert res["N2400_mg_aboveMpt_036"][0]["b"] > 1.9 * res["N2400_mg_lowA_cell"][0]["b"]
    print("  [OK] All saved ensemble & large-N witness assertions PASSED!")


# ---------------------------------------------------------------------------
# PART 3: LIVE From-Scratch Pure-NumPy/SciPy Optimization (N=200, Zero Precomputed Data)
# ---------------------------------------------------------------------------

def periodic_delaunay_centroids_np(pts, L):
    Np = pts.shape[0]
    pts = np.mod(pts, L)
    shifts = np.array([(ix * L, iy * L) for ix in (-1, 0, 1) for iy in (-1, 0, 1)], dtype=np.float64)
    tiled = (pts[None, :, :] + shifts[:, None, :]).reshape(-1, 2)
    tri = Delaunay(tiled)
    simplices = tri.simplices
    neighbors = tri.neighbors
    c_all = (tiled[simplices[:, 0]] + tiled[simplices[:, 1]] + tiled[simplices[:, 2]]) / 3.0
    cell_xy = np.array([(ix, iy) for ix in (-1, 0, 1) for iy in (-1, 0, 1)], dtype=np.int64)

    def tri_key(t):
        s = simplices[t]
        bi = s % Np
        ci = cell_xy[s // Np]
        order = np.argsort(bi)
        b0, b1, b2 = int(bi[order[0]]), int(bi[order[1]]), int(bi[order[2]])
        c0 = ci[order[0]]
        c1 = ci[order[1]] - c0
        c2 = ci[order[2]] - c0
        return (b0, b1, b2, int(c1[0]), int(c1[1]), int(c2[0]), int(c2[1]))

    key_to_id = {}
    selected_t = []
    strict = np.where((c_all[:, 0] >= 0.0) & (c_all[:, 0] < L) & (c_all[:, 1] >= 0.0) & (c_all[:, 1] < L))[0]
    for t in strict:
        k = tri_key(t)
        if k not in key_to_id:
            key_to_id[k] = len(selected_t)
            selected_t.append(t)
    if len(selected_t) != 2 * Np:
        cand = np.where((c_all[:, 0] >= -1e-9) & (c_all[:, 0] < L + 1e-9) & (c_all[:, 1] >= -1e-9) & (c_all[:, 1] < L + 1e-9))[0]
        for t in cand:
            k = tri_key(t)
            if k not in key_to_id:
                key_to_id[k] = len(selected_t)
                selected_t.append(t)
    assert len(selected_t) == 2 * Np
    centroids = np.mod(c_all[selected_t], L)
    tri_v = np.empty((2 * Np, 3), dtype=np.int64)
    edge_set = set()
    for cid, t in enumerate(selected_t):
        tri_v[cid] = simplices[t] % Np
        for nb_t in neighbors[t]:
            nb_id = key_to_id[tri_key(nb_t)]
            edge_set.add((cid, nb_id) if cid < nb_id else (nb_id, cid))
    return centroids, np.array(sorted(edge_set), dtype=np.int64), tri_v


def geom_reg_cv_np(pos, edges, adj_triples, face_groups, F_total, L,
                   w_cv, w_angle, w_area=0.05, A0=2.0,
                   w_bar_ell=50.0, ell_min_bar=0.52, w_bar_area=10.0, area_min_bar=1.10):
    N = pos.shape[0]
    E = edges.shape[0]
    grad = np.zeros((N, 2), dtype=np.float64)
    loss = 0.0

    if w_cv > 0.0 or w_bar_ell > 0.0:
        i_idx, j_idx = edges[:, 0], edges[:, 1]
        d = min_image(pos[j_idx] - pos[i_idx], L)
        ell = np.hypot(d[:, 0], d[:, 1])
        u = d / ell[:, None]
        mean_l = float(np.mean(ell))
        r_e = ell / mean_l
        cv2 = float(np.mean(r_e * r_e)) - 1.0
        loss += w_cv * cv2
        dE_dl = (w_cv * 2.0 / (E * mean_l * mean_l)) * (ell - mean_l * (1.0 + cv2)) if w_cv > 0.0 else np.zeros(E)
        if w_bar_ell > 0.0:
            viol = np.maximum(0.0, ell_min_bar - ell)
            loss += float(w_bar_ell * np.sum(viol * viol))
            dE_dl -= 2.0 * w_bar_ell * viol
        ge = dE_dl[:, None] * u
        np.add.at(grad, j_idx, ge)
        np.add.at(grad, i_idx, -ge)

    if w_angle > 0.0:
        fac_a = w_angle / (3.0 * N)
        target = 2.0 * math.pi / 3.0
        dv = min_image(pos[adj_triples] - pos[:, None, :], L)
        r2 = dv[:, :, 0] ** 2 + dv[:, :, 1] ** 2
        ang = np.arctan2(dv[:, :, 1], dv[:, :, 0])
        th = np.roll(ang, -1, axis=1) - ang
        th = np.where(th <= 0.0, th + 2.0 * math.pi, th)
        diff = th - target
        loss += float(fac_a * np.sum(diff * diff))
        coeff = 2.0 * fac_a * diff
        w_ang_m = np.roll(coeff, 1, axis=1) - coeff
        g_nbr = np.stack([w_ang_m * (-dv[:, :, 1] / r2), w_ang_m * (dv[:, :, 0] / r2)], axis=-1)
        grad -= np.sum(g_nbr, axis=1)
        np.add.at(grad, adj_triples.ravel(), g_nbr.reshape(-1, 2))

    if w_area > 0.0 or w_bar_area > 0.0:
        fac_f = w_area / F_total
        for k, f_arr in face_groups.items():
            p0 = pos[f_arr[:, 0]]
            p_raw = pos[f_arr]
            steps = min_image(p_raw[:, 1:, :] - p_raw[:, :-1, :], L)
            pts = np.empty_like(p_raw)
            pts[:, 0, :] = p0
            pts[:, 1:, :] = p0[:, None, :] + np.cumsum(steps, axis=1)
            x, y = pts[:, :, 0], pts[:, :, 1]
            xn, yn = np.roll(x, -1, axis=1), np.roll(y, -1, axis=1)
            xp, yp = np.roll(x, 1, axis=1), np.roll(y, 1, axis=1)
            areas = 0.5 * np.sum(x * yn - xn * y, axis=1)
            dE_dA = np.zeros_like(areas)
            if w_area > 0.0:
                da = areas - A0
                loss += float(fac_f * np.sum(da * da))
                dE_dA += 2.0 * fac_f * da
            if w_bar_area > 0.0:
                viol = np.maximum(0.0, area_min_bar - areas)
                loss += float(w_bar_area * np.sum(viol * viol))
                dE_dA -= 2.0 * w_bar_area * viol
            gf = np.stack([0.5 * dE_dA[:, None] * (yn - yp), 0.5 * dE_dA[:, None] * (xp - xn)], axis=-1)
            np.add.at(grad, f_arr.ravel(), gf.reshape(-1, 2))
    return loss, grad


class _StopConv(Exception):
    pass


def live_unreg_np(pos_init, edges, L, chi2, objective="src", maxiter=250, stop_X=1e-16):
    N = pos_init.shape[0]
    K = K_from_chi(chi2)
    kvecs = get_kvecs_half(L, K, inclusive=True)
    km = np.linalg.norm(kvecs, axis=1)
    D_hat = (2.0 * math.pi * R_DISK / km) * bessel_j1(km * R_DISK)
    y2, om2, h2 = gl_wall_nodes(2)
    y6, om6, h6 = gl_wall_nodes(6)
    x = pos_init.ravel().copy()

    def _run(x0, y_u, om_u, h_u, mode, iters, scale=1.0, st=None):
        st_box = {"x": x0.copy()}
        def fg(xv):
            l, g, cv, _, _ = two_phase_loss_grad_np(xv.reshape(N, 2), edges, kvecs, D_hat, km, L, y_u, om_u, h_u, mode=mode, scale=scale)
            if st is not None and float(np.max(cv)) <= st:
                st_box["x"] = xv.copy()
                raise _StopConv()
            return l, g.ravel()
        try:
            res = minimize(fg, x0, method="L-BFGS-B", jac=True,
                           options={"maxiter": iters, "ftol": 1e-14 if mode == "logsrc" else 1e-18, "gtol": 1e-12})
            return res.x
        except _StopConv:
            return st_box["x"]

    if objective == "src":
        x = _run(x, y2, om2, h2, "logsrc", maxiter, st=1e-13)
        x = _run(x, y6, om6, h6, "logsrc", 150, st=stop_X)
    elif objective == "src_raw":
        for y_u, om_u, h_u, iters, st in [(y2, om2, h2, maxiter, 1e-12), (y6, om6, h6, 200, stop_X)]:
            cv0, _, _ = two_phase_chiV_only_np(x.reshape(N, 2), edges, kvecs, D_hat, L, y_u, om_u, h_u)
            l0 = float(2.0 * np.sum((cv0 * cv0) / km))
            x = _run(x, y_u, om_u, h_u, "src", iters, scale=1.0 / max(l0, 1e-35), st=st)
    elif objective == "plain":
        x = _run(x, y2, om2, h2, "plain", maxiter, st=1e-13)
        x = _run(x, y6, om6, h6, "plain", 150, st=stop_X)
    else:
        raise ValueError(objective)
    p_opt = np.mod(x.reshape(N, 2), L)
    cv_fin, _, _ = two_phase_chiV_only_np(p_opt, edges, kvecs, D_hat, L, y6, om6, h6)
    return p_opt, cv_fin


def live_alm_np(pos_init, edges, adj_triples, face_groups, F_total, L, chi2,
                w_cv=4.5, w_angle=2.0, w_area=0.05, n_outer=6, rho_init=200.0, rho_mult=4.0,
                inner_iters=(50, 90), ell_min_bar=0.52, area_min_bar=1.10):
    K = K_from_chi(chi2)
    kvecs = get_kvecs_half(L, K, inclusive=True)
    km = np.linalg.norm(kvecs, axis=1)
    D_hat = (2.0 * math.pi * R_DISK / km) * bessel_j1(km * R_DISK)
    q_nodes = {Q: gl_wall_nodes(Q) for Q in (2, 3, 6)}
    N = pos_init.shape[0]
    M = kvecs.shape[0]
    nu_re = np.zeros(M, dtype=np.float64)
    nu_im = np.zeros(M, dtype=np.float64)
    rho_A = rho_init
    x = pos_init.ravel().copy()
    for outer in range(n_outer):
        Q_u = 2 if outer < n_outer - 2 else (3 if outer < n_outer - 1 else 6)
        it_lim = inner_iters[0] if outer < n_outer // 2 else inner_iters[1]
        y_u, om_u, h_u = q_nodes[Q_u]
        def fg(xv):
            p = xv.reshape(N, 2)
            ls, gs, _, _, _ = two_phase_loss_grad_np(p, edges, kvecs, D_hat, km, L, y_u, om_u, h_u,
                                                     mode="alm", nu_re=nu_re, nu_im=nu_im, rho_A=rho_A)
            lg, gg = geom_reg_cv_np(p, edges, adj_triples, face_groups, F_total, L, w_cv, w_angle, w_area,
                                    2.0, 50.0, ell_min_bar, 10.0, area_min_bar)
            return ls + lg, (gs + gg).ravel()
        res = minimize(fg, x, method="L-BFGS-B", jac=True, options={"maxiter": it_lim, "ftol": 1e-15, "gtol": 1e-9})
        x = res.x
        chi_V, ir, ii = two_phase_chiV_only_np(x.reshape(N, 2), edges, kvecs, D_hat, L, y_u, om_u, h_u)
        nu_re += rho_A * (ir / L)
        nu_im += rho_A * (ii / L)
        if float(np.max(chi_V)) < 1e-13 and outer >= n_outer - 1:
            break
        rho_A = min(2e6, rho_A * rho_mult)
    p_opt = np.mod(x.reshape(N, 2), L)
    y6, om6, h6 = q_nodes[6]
    cv_fin, _, _ = two_phase_chiV_only_np(p_opt, edges, kvecs, D_hat, L, y6, om6, h6)
    if float(np.max(cv_fin)) > 1e-13:
        def fg_pol(xv):
            ls, gs, _, _, _ = two_phase_loss_grad_np(xv.reshape(N, 2), edges, kvecs, D_hat, km, L, y6, om6, h6, mode="plain")
            return ls, gs.ravel()
        res_p = minimize(fg_pol, p_opt.ravel(), method="L-BFGS-B", jac=True, options={"maxiter": 60, "ftol": 1e-18, "gtol": 1e-12})
        p_opt = np.mod(res_p.x.reshape(N, 2), L)
        cv_fin, _, _ = two_phase_chiV_only_np(p_opt, edges, kvecs, D_hat, L, y6, om6, h6)
    return p_opt, cv_fin


def verify_part3_live_from_scratch():
    print("\n" + "=" * 84)
    print("PART 3: LIVE FROM-SCRATCH PURE-NUMPY/SCIPY OPTIMIZATION (N=200, ZERO PRECOMPUTED DATA)")
    print("=" * 84)
    N = 200
    Np = N // 2
    L = math.sqrt(float(N))
    rng = np.random.default_rng(7)
    pts = rng.uniform(0.0, L, size=(Np, 2))
    for _ in range(15):
        diff = min_image(pts[:, None, :] - pts[None, :, :], L)
        d2 = np.sum(diff * diff, axis=-1)
        np.fill_diagonal(d2, 1e9)
        mask = d2 < 0.64
        if not np.any(mask):
            break
        d = np.sqrt(np.where(mask, d2, 1.0))
        pts = np.mod(pts + 0.15 * np.sum(np.where(mask[:, :, None], (0.8 - d[:, :, None]) * diff / d[:, :, None], 0.0), axis=1), L)

    kv1 = get_kvecs_half(L, K_from_chi(0.37), inclusive=True)
    w1 = 1.0 / np.linalg.norm(kv1, axis=1)
    m_ad = np.zeros_like(pts); v_ad = np.zeros_like(pts)
    best_l = float("inf"); best_c = None; best_e = None
    for it in range(1, 181):
        c, e, tri_v = periodic_delaunay_centroids_np(pts, L)
        kr = kv1 @ c.T
        cos_kr = np.cos(kr); sin_kr = np.sin(kr)
        sr = np.sum(cos_kr, axis=1); si = -np.sum(sin_kr, axis=1)
        S_k = (sr * sr + si * si) / N
        loss = float(np.sum(w1 * S_k))
        if loss < best_l:
            best_l = loss; best_c = c.copy(); best_e = e.copy()
        fac = (2.0 / N) * w1
        c_re = fac * sr; c_im = -fac * si
        im_v = c_im[:, None] * cos_kr - c_re[:, None] * sin_kr
        g_c = im_v.T @ kv1
        g_p = np.zeros_like(pts)
        np.add.at(g_p, tri_v[:, 0], g_c / 3.0)
        np.add.at(g_p, tri_v[:, 1], g_c / 3.0)
        np.add.at(g_p, tri_v[:, 2], g_c / 3.0)
        gn = np.linalg.norm(g_p, axis=1, keepdims=True)
        g_p = np.where(gn > 10.0, g_p * (10.0 / np.maximum(gn, 1e-12)), g_p)
        m_ad = 0.85 * m_ad + 0.15 * g_p
        v_ad = 0.99 * v_ad + 0.01 * (g_p * g_p)
        lr = 0.05 * (0.05 + 0.95 * 0.5 * (1.0 + math.cos(math.pi * it / 180)))
        pts = np.mod(pts - lr * (m_ad / (1.0 - 0.85**it)) / (np.sqrt(v_ad / (1.0 - 0.99**it)) + 1e-8), L)

    pos1, edges = best_c, best_e
    inf1 = extract_faces_and_geometry(pos1, edges, L)
    fg = {}
    for f in inf1["faces"]:
        fg.setdefault(len(f), []).append(f)
    face_groups = {k: np.array(v, dtype=np.int64) for k, v in fg.items()}
    F_tot = len(inf1["faces"])
    adj_t = inf1["adj_triples"]
    print(f"  Live Stage-1 (N=200, chi1=0.37): a={inf1['a']:.4f}, b={inf1['b']:.2f}deg, c={inf1['c']:.4f}")

    # 3A. Live Maxwell a -> 0 check at chi_2 = 0.04 < 1/8
    p_m, cv_m = live_alm_np(pos1, edges, adj_t, face_groups, F_tot, L, 0.04,
                            w_cv=100.0, w_angle=0.0, w_area=0.0, n_outer=6,
                            rho_init=80.0, rho_mult=4.0, inner_iters=(60, 100),
                            ell_min_bar=0.50, area_min_bar=0.50)
    inf_m = extract_faces_and_geometry(p_m, edges, L)
    ov_m = check_non_overlap_fast(p_m, edges, L)
    assert inf_m["a"] < 5e-4 and float(np.max(cv_m)) < 1e-12 and ov_m["valid"]
    print(f"  Live Maxwell (chi2=0.04 < 1/8):  maxX={np.max(cv_m):.2e}, a={inf_m['a']:.6f} (<5e-4), b={inf_m['b']:.2f}deg, ov={ov_m['valid']}")

    # 3B. Live EXACT arXiv:2607.13199 Stage-2 objective (Phi_2^src = sum chi_V^2/k) vs plain sum at 0.24 & pi^2/32
    live_u = {}
    for ctag, c2 in [("024", 0.24), ("cell", CHI2_CELL)]:
        for obj in ("src", "src_raw", "plain"):
            p_u, cv_u = live_unreg_np(pos1, edges, L, c2, objective=obj, maxiter=250, stop_X=1e-16)
            inf_u = extract_faces_and_geometry(p_u, edges, L)
            ov_u = check_non_overlap_fast(p_u, edges, L)
            assert float(np.max(cv_u)) < 1e-12
            live_u[(ctag, obj)] = (inf_u, ov_u, float(np.max(cv_u)))
            print(f"  Live Unreg[{obj:7s}] (chi2={c2:.4f}): maxX={np.max(cv_u):.2e}, a={inf_u['a']:.4f}, b={inf_u['b']:5.2f}deg, minL={inf_u['min_ell']:.3f}, ov={ov_u['valid']}")
    assert abs(live_u[("024", "src")][0]["a"] - live_u[("024", "src_raw")][0]["a"]) < 5e-4
    assert abs(live_u[("cell", "src")][0]["a"] - live_u[("cell", "src_raw")][0]["a"]) < 5e-4

    # 3C. Live ALM-bal at chi_2 = pi^2/32 and chi_2 = 0.3600 > chi_2*
    p_cell, cv_cell = live_alm_np(pos1, edges, adj_t, face_groups, F_tot, L, CHI2_CELL, w_cv=4.5, w_angle=2.0)
    inf_cell = extract_faces_and_geometry(p_cell, edges, L)
    ov_cell = check_non_overlap_fast(p_cell, edges, L)
    g6_cell = compute_g6_cell_centers(inf_cell["face_centers"], inf_cell["dual_edges"], L)
    assert float(np.max(cv_cell)) < 1e-12 and ov_cell["valid"] and inf_cell["c"] == 0.0
    print(f"  Live ALM-bal (chi2=pi^2/32):     maxX={np.max(cv_cell):.2e}, a={inf_cell['a']:.4f}, b={inf_cell['b']:5.2f}deg, minL={inf_cell['min_ell']:.3f}, ov={ov_cell['valid']}, |Psi6|={g6_cell['global_Psi6']:.3f}")

    p_36, cv_36 = live_alm_np(pos1, edges, adj_t, face_groups, F_tot, L, 0.3600, w_cv=4.5, w_angle=2.0)
    inf_36 = extract_faces_and_geometry(p_36, edges, L)
    ov_36 = check_non_overlap_fast(p_36, edges, L)
    assert float(np.max(cv_36)) < 1e-12 and ov_36["valid"] and inf_36["b"] > inf_cell["b"] + 2.0
    print(f"  Live ALM-bal (chi2=0.3600>chi*): maxX={np.max(cv_36):.2e}, a={inf_36['a']:.4f}, b={inf_36['b']:5.2f}deg, minL={inf_36['min_ell']:.3f}, ov={ov_36['valid']}")
    print("  [OK] All live from-scratch N=200 optimizations & assertions PASSED!")


def main():
    t0 = time.time()
    verify_part1_analytical()
    verify_part2_witnesses()
    verify_part3_live_from_scratch()
    print("\n" + "=" * 84)
    print(f"ALL PC-001335 VERIFICATION CHECKS PASSED (exit 0) in {time.time() - t0:.2f}s!")
    print("=" * 84)


if __name__ == "__main__":
    main()
