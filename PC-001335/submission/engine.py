#!/usr/bin/env python3
"""High-performance Numba + NumPy/SciPy engine for PC-001335 experiments.

Optimized with:
- Halo-clipped periodic Delaunay centroid mapping (~8x faster Stage-1)
- Fused single-trig-pass Numba forward+adjoint two-phase Fourier transform & gradient (~4x faster Stage-2)
- Exact Stage-1 objective (arXiv:2607.13199): Phi_1 = sum_{0<|k|<=K_1} S(k) / |k|
- Exact Stage-2 source objective (arXiv:2607.13199): Phi_2^src = sum_{0<|k|<=K_2} chi_V(k)^2 / |k|
- Alternative Stage-2 objectives: Phi_2^plain = sum chi_V(k), Phi_2^invk = sum chi_V(k) / |k|
- Augmented-Lagrangian geometry-regularized optimization (ALM)
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMBA_NUM_THREADS", "4")

import math
import time
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.optimize import minimize
from scipy.spatial import Delaunay, cKDTree
from scipy.special import j1 as bessel_j1
from numba import njit, prange

R_DISK = 0.24
W_WALL = 0.08
CHI2_CELL = math.pi**2 / 32.0                     # 0.30842513753404244
CHI2_MPOINT = 3.0 * math.pi / (16.0 * math.sqrt(3.0))  # 0.3400873807939158
CHI2_HC = math.pi / (4.0 * math.sqrt(3.0))        # 0.4534498410585544


def gl_wall_nodes(Q=6, r=R_DISK, w=W_WALL):
    t, wt = leggauss(Q)
    y_q = np.ascontiguousarray(0.25 * w * (t + 1.0), dtype=np.float64)
    om_q = np.ascontiguousarray(0.25 * w * wt, dtype=np.float64)
    h_q = np.ascontiguousarray(np.sqrt(r * r - y_q * y_q), dtype=np.float64)
    return y_q, om_q, h_q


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
    return np.ascontiguousarray(np.stack([kx[keep], ky[keep]], axis=1), dtype=np.float64)


def disk_form_factor(kvecs, r=R_DISK):
    km = np.linalg.norm(kvecs, axis=1)
    return np.ascontiguousarray((2.0 * math.pi * r / km) * bessel_j1(km * r), dtype=np.float64), np.ascontiguousarray(km, dtype=np.float64)


# ---------------------------------------------------------------------------
# Fused single-trig-pass Numba kernels
# ---------------------------------------------------------------------------

@njit(parallel=True, fastmath=False)
def _compute_I_numba(pos, edges, kvecs, D_hat, L, y_q, om_q, h_q):
    N = pos.shape[0]
    E = edges.shape[0]
    M = kvecs.shape[0]
    Q = y_q.shape[0]
    invL = 1.0 / L

    mid = np.empty((E, 2), dtype=np.float64)
    u = np.empty((E, 2), dtype=np.float64)
    n_vec = np.empty((E, 2), dtype=np.float64)
    half_ell = np.empty(E, dtype=np.float64)
    for e in range(E):
        i = edges[e, 0]
        j = edges[e, 1]
        dx = pos[j, 0] - pos[i, 0]
        dy = pos[j, 1] - pos[i, 1]
        dx -= L * round(dx * invL)
        dy -= L * round(dy * invL)
        ell = math.hypot(dx, dy)
        inv_ell = 1.0 / ell
        ux = dx * inv_ell
        uy = dy * inv_ell
        u[e, 0] = ux
        u[e, 1] = uy
        n_vec[e, 0] = -uy
        n_vec[e, 1] = ux
        mid[e, 0] = pos[i, 0] + 0.5 * dx
        mid[e, 1] = pos[i, 1] + 0.5 * dy
        half_ell[e] = 0.5 * ell

    I_re = np.empty(M, dtype=np.float64)
    I_im = np.empty(M, dtype=np.float64)
    chi_V = np.empty(M, dtype=np.float64)
    invV = invL * invL

    for m in prange(M):
        kx = kvecs[m, 0]
        ky = kvecs[m, 1]
        dh = D_hat[m]
        sr = 0.0
        si = 0.0
        for i in range(N):
            kr = kx * pos[i, 0] + ky * pos[i, 1]
            sr += math.cos(kr)
            si -= math.sin(kr)
        ir = dh * sr
        ii = dh * si

        for e in range(E):
            kpar = kx * u[e, 0] + ky * u[e, 1]
            kperp = kx * n_vec[e, 0] + ky * n_vec[e, 1]
            hl = half_ell[e]
            F = 0.0
            for q in range(Q):
                aq = hl - h_q[q]
                z = kpar * aq
                az = abs(z)
                if az < 1e-4:
                    z2 = z * z
                    sinc_z = 1.0 - z2 / 6.0 + (z2 * z2) / 120.0
                else:
                    sinc_z = math.sin(z) / z
                F += 4.0 * om_q[q] * math.cos(kperp * y_q[q]) * (aq * sinc_z)
            krm = kx * mid[e, 0] + ky * mid[e, 1]
            ir += math.cos(krm) * F
            ii -= math.sin(krm) * F

        I_re[m] = ir
        I_im[m] = ii
        chi_V[m] = (ir * ir + ii * ii) * invV

    return chi_V, I_re, I_im


@njit(parallel=True, fastmath=False)
def _fused_forward_grad_numba(pos, edges, kvecs, D_hat, km, L, y_q, om_q, h_q,
                              mode_id, nu_re, nu_im, rho_A, scale, eps_log):
    """Single-trig-pass forward + exact gradient evaluation.
    mode_id:
      0 = 'src'    : scale * 2 * sum chi_V^2 / k
      1 = 'logsrc' : log(2 * sum chi_V^2 / k + eps_log)
      2 = 'plain'  : scale * 2 * sum chi_V
      3 = 'invk'   : scale * 2 * sum chi_V / k
      4 = 'alm'    : sum [ nu_re*(I_re/L) + nu_im*(I_im/L) + 0.5*rho_A*chi_V ]
    """
    N = pos.shape[0]
    E = edges.shape[0]
    M = kvecs.shape[0]
    Q = y_q.shape[0]
    invL = 1.0 / L
    invV = invL * invL

    mid = np.empty((E, 2), dtype=np.float64)
    u = np.empty((E, 2), dtype=np.float64)
    n_vec = np.empty((E, 2), dtype=np.float64)
    half_ell = np.empty(E, dtype=np.float64)
    inv_ell_arr = np.empty(E, dtype=np.float64)
    for e in range(E):
        i = edges[e, 0]
        j = edges[e, 1]
        dx = pos[j, 0] - pos[i, 0]
        dy = pos[j, 1] - pos[i, 1]
        dx -= L * round(dx * invL)
        dy -= L * round(dy * invL)
        ell = math.hypot(dx, dy)
        inv_ell = 1.0 / ell
        ux = dx * inv_ell
        uy = dy * inv_ell
        u[e, 0] = ux
        u[e, 1] = uy
        n_vec[e, 0] = -uy
        n_vec[e, 1] = ux
        mid[e, 0] = pos[i, 0] + 0.5 * dx
        mid[e, 1] = pos[i, 1] + 0.5 * dy
        half_ell[e] = 0.5 * ell
        inv_ell_arr[e] = inv_ell

    # Cache per-(m, i) and per-(m, e) values in single forward pass -> ZERO repeated trig calls!
    cos_v = np.empty((M, N), dtype=np.float64)
    sin_v = np.empty((M, N), dtype=np.float64)
    cos_m = np.empty((M, E), dtype=np.float64)
    sin_m = np.empty((M, E), dtype=np.float64)
    F_mat = np.empty((M, E), dtype=np.float64)
    dFdl_mat = np.empty((M, E), dtype=np.float64)
    dFdth_mat = np.empty((M, E), dtype=np.float64)

    I_re = np.empty(M, dtype=np.float64)
    I_im = np.empty(M, dtype=np.float64)
    chi_V = np.empty(M, dtype=np.float64)

    for m in prange(M):
        kx = kvecs[m, 0]
        ky = kvecs[m, 1]
        dh = D_hat[m]
        sr = 0.0
        si = 0.0
        for i in range(N):
            kr = kx * pos[i, 0] + ky * pos[i, 1]
            c = math.cos(kr)
            s = math.sin(kr)
            cos_v[m, i] = c
            sin_v[m, i] = s
            sr += c
            si -= s
        ir = dh * sr
        ii = dh * si

        for e in range(E):
            kpar = kx * u[e, 0] + ky * u[e, 1]
            kperp = kx * n_vec[e, 0] + ky * n_vec[e, 1]
            hl = half_ell[e]
            F = 0.0
            dF_dl = 0.0
            dF_dth = 0.0
            for q in range(Q):
                aq = hl - h_q[q]
                z = kpar * aq
                az = abs(z)
                cz = math.cos(z)
                if az < 1e-4:
                    z2 = z * z
                    sinc_z = 1.0 - z2 / 6.0 + (z2 * z2) / 120.0
                    h_ser = -z / 3.0 + (z * z2) / 30.0 - (z * z2 * z2) / 840.0
                else:
                    sz = math.sin(z)
                    sinc_z = sz / z
                    h_ser = (z * cz - sz) / (z * z)
                g_val = aq * sinc_z
                dg = aq * aq * h_ser
                kyq = kperp * y_q[q]
                cky = math.cos(kyq)
                sky = math.sin(kyq)
                oq = om_q[q]
                F += 4.0 * oq * cky * g_val
                dF_dl += 2.0 * oq * cky * cz
                dF_dth += 4.0 * oq * (kpar * y_q[q] * sky * g_val + kperp * cky * dg)
            dF_dth *= inv_ell_arr[e]
            krm = kx * mid[e, 0] + ky * mid[e, 1]
            cm = math.cos(krm)
            sm = math.sin(krm)
            cos_m[m, e] = cm
            sin_m[m, e] = sm
            F_mat[m, e] = F
            dFdl_mat[m, e] = dF_dl
            dFdth_mat[m, e] = dF_dth
            ir += cm * F
            ii -= sm * F

        I_re[m] = ir
        I_im[m] = ii
        chi_V[m] = (ir * ir + ii * ii) * invV

    # Compute loss and adjoint weights a_re = dL/dI_re, a_im = dL/dI_im
    a_re = np.empty(M, dtype=np.float64)
    a_im = np.empty(M, dtype=np.float64)
    loss = 0.0
    if mode_id == 0:  # src
        for m in range(M):
            cv = chi_V[m]
            invk = 1.0 / km[m]
            loss += scale * 2.0 * cv * cv * invk
            fac = scale * 8.0 * invV * cv * invk
            a_re[m] = fac * I_re[m]
            a_im[m] = fac * I_im[m]
    elif mode_id == 1:  # logsrc
        val = 0.0
        for m in range(M):
            val += 2.0 * chi_V[m] * chi_V[m] / km[m]
        denom = val + eps_log
        loss = math.log(denom)
        c0 = 8.0 * invV / denom
        for m in range(M):
            fac = c0 * chi_V[m] / km[m]
            a_re[m] = fac * I_re[m]
            a_im[m] = fac * I_im[m]
    elif mode_id == 2:  # plain
        fac = scale * 4.0 * invV
        for m in range(M):
            loss += scale * 2.0 * chi_V[m]
            a_re[m] = fac * I_re[m]
            a_im[m] = fac * I_im[m]
    elif mode_id == 3:  # invk
        for m in range(M):
            invk = 1.0 / km[m]
            loss += scale * 2.0 * chi_V[m] * invk
            fac = scale * 4.0 * invV * invk
            a_re[m] = fac * I_re[m]
            a_im[m] = fac * I_im[m]
    else:  # alm
        for m in range(M):
            irn = I_re[m] * invL
            iin = I_im[m] * invL
            loss += nu_re[m] * irn + nu_im[m] * iin + 0.5 * rho_A * chi_V[m]
            a_re[m] = (nu_re[m] + rho_A * irn) * invL
            a_im[m] = (nu_im[m] + rho_A * iin) * invL

    # Backward pass: ZERO trig calls! Pure fused multiply-add!
    grad = np.zeros((N, 2), dtype=np.float64)
    for i in prange(N):
        gx = 0.0
        gy = 0.0
        for m in range(M):
            w = -D_hat[m] * (a_re[m] * sin_v[m, i] + a_im[m] * cos_v[m, i])
            gx += w * kvecs[m, 0]
            gy += w * kvecs[m, 1]
        grad[i, 0] = gx
        grad[i, 1] = gy

    g_ei = np.empty((E, 2), dtype=np.float64)
    g_ej = np.empty((E, 2), dtype=np.float64)
    for e in prange(E):
        gmx = 0.0
        gmy = 0.0
        cu = 0.0
        cn = 0.0
        for m in range(M):
            ar = a_re[m]
            ai = a_im[m]
            cm = cos_m[m, e]
            sm = sin_m[m, e]
            p_re = ar * cm - ai * sm
            p_im = -(ar * sm + ai * cm)
            wmid = 0.5 * p_im * F_mat[m, e]
            gmx += wmid * kvecs[m, 0]
            gmy += wmid * kvecs[m, 1]
            cu += p_re * dFdl_mat[m, e]
            cn += p_re * dFdth_mat[m, e]
        gdx = cu * u[e, 0] + cn * n_vec[e, 0]
        gdy = cu * u[e, 1] + cn * n_vec[e, 1]
        g_ej[e, 0] = gmx + gdx
        g_ej[e, 1] = gmy + gdy
        g_ei[e, 0] = gmx - gdx
        g_ei[e, 1] = gmy - gdy

    for e in range(E):
        i = edges[e, 0]
        j = edges[e, 1]
        grad[i, 0] += g_ei[e, 0]
        grad[i, 1] += g_ei[e, 1]
        grad[j, 0] += g_ej[e, 0]
        grad[j, 1] += g_ej[e, 1]

    return loss, grad, chi_V, I_re, I_im


_MODE_MAP = {"src": 0, "logsrc": 1, "plain": 2, "invk": 3, "alm": 4}
_DUMMY_NU = np.zeros(1, dtype=np.float64)


def two_phase_loss_grad(pos, edges, kvecs, D_hat, km, L, y_q, om_q, h_q,
                        mode="src", nu_re=None, nu_im=None, rho_A=1.0, scale=1.0, eps_log=1e-36):
    mid = _MODE_MAP[mode]
    nr = _DUMMY_NU if nu_re is None else nu_re
    ni = _DUMMY_NU if nu_im is None else nu_im
    return _fused_forward_grad_numba(pos, edges, kvecs, D_hat, km, L, y_q, om_q, h_q,
                                     mid, nr, ni, rho_A, scale, eps_log)


# ---------------------------------------------------------------------------
# Fast halo-clipped periodic Delaunay centroid mapping
# ---------------------------------------------------------------------------

def periodic_delaunay_centroids(pts, L):
    Np = pts.shape[0]
    pts = np.mod(pts, L)
    # Use a generous halo padding (at least 6.0 or L/2) so boundary Delaunay triangles are 100% exact
    pad = min(L, max(6.5, 4.5 * math.sqrt(2.0)))
    if pad >= 0.99 * L:
        shifts = [(ix, iy) for ix in (-1, 0, 1) for iy in (-1, 0, 1)]
        pts_list = []
        base_list = []
        cell_list = []
        idx_base = np.arange(Np, dtype=np.int64)
        for ix, iy in shifts:
            pts_list.append(pts + np.array([ix * L, iy * L]))
            base_list.append(idx_base)
            cell_list.append(np.full((Np, 2), [ix, iy], dtype=np.int64))
        tiled = np.vstack(pts_list)
        base_idx = np.concatenate(base_list)
        cell_xy = np.vstack(cell_list)
    else:
        pts_list = [pts]
        base_list = [np.arange(Np, dtype=np.int64)]
        cell_list = [np.zeros((Np, 2), dtype=np.int64)]
        for ix in (-1, 0, 1):
            for iy in (-1, 0, 1):
                if ix == 0 and iy == 0:
                    continue
                sh = pts + np.array([ix * L, iy * L])
                keep = (sh[:, 0] >= -pad) & (sh[:, 0] <= L + pad) & (sh[:, 1] >= -pad) & (sh[:, 1] <= L + pad)
                if np.any(keep):
                    ids = np.nonzero(keep)[0]
                    pts_list.append(sh[ids])
                    base_list.append(ids.astype(np.int64))
                    cell_list.append(np.full((len(ids), 2), [ix, iy], dtype=np.int64))
        tiled = np.vstack(pts_list)
        base_idx = np.concatenate(base_list)
        cell_xy = np.vstack(cell_list)

    tri = Delaunay(tiled)
    simplices = tri.simplices
    neighbors = tri.neighbors
    c_all = (tiled[simplices[:, 0]] + tiled[simplices[:, 1]] + tiled[simplices[:, 2]]) / 3.0

    def tri_key(t):
        s = simplices[t]
        bi0, bi1, bi2 = int(base_idx[s[0]]), int(base_idx[s[1]]), int(base_idx[s[2]])
        c0x, c0y = int(cell_xy[s[0], 0]), int(cell_xy[s[0], 1])
        c1x, c1y = int(cell_xy[s[1], 0]), int(cell_xy[s[1], 1])
        c2x, c2y = int(cell_xy[s[2], 0]), int(cell_xy[s[2], 1])
        # Sort 3 tuples by base index
        if bi0 > bi1:
            bi0, bi1 = bi1, bi0
            c0x, c1x = c1x, c0x
            c0y, c1y = c1y, c0y
        if bi1 > bi2:
            bi1, bi2 = bi2, bi1
            c1x, c2x = c2x, c1x
            c1y, c2y = c2y, c1y
        if bi0 > bi1:
            bi0, bi1 = bi1, bi0
            c0x, c1x = c1x, c0x
            c0y, c1y = c1y, c0y
        return (bi0, bi1, bi2, c1x - c0x, c1y - c0y, c2x - c0x, c2y - c0y)

    key_to_id = {}
    selected_t = []
    strict = np.nonzero((c_all[:, 0] >= 0.0) & (c_all[:, 0] < L) & (c_all[:, 1] >= 0.0) & (c_all[:, 1] < L))[0]
    for t in strict:
        k = tri_key(t)
        if k not in key_to_id:
            key_to_id[k] = len(selected_t)
            selected_t.append(t)
    if len(selected_t) != 2 * Np:
        cand = np.nonzero((c_all[:, 0] >= -1e-9) & (c_all[:, 0] < L + 1e-9) & (c_all[:, 1] >= -1e-9) & (c_all[:, 1] < L + 1e-9))[0]
        for t in cand:
            k = tri_key(t)
            if k not in key_to_id:
                key_to_id[k] = len(selected_t)
                selected_t.append(t)
    assert len(selected_t) == 2 * Np, f"Halo too small? Got {len(selected_t)} vs {2*Np}"
    selected_arr = np.array(selected_t, dtype=np.int64)
    centroids = np.mod(c_all[selected_arr], L)
    tri_v = base_idx[simplices[selected_arr]]
    edge_set = set()
    for cid, t in enumerate(selected_t):
        for nb_t in neighbors[t]:
            nb_id = key_to_id[tri_key(nb_t)]
            edge_set.add((cid, nb_id) if cid < nb_id else (nb_id, cid))
    return centroids, np.array(sorted(edge_set), dtype=np.int64), tri_v


# ---------------------------------------------------------------------------
# Geometry, non-overlap, faces, g6, Stage-1, Stage-2, ALM
# ---------------------------------------------------------------------------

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


def check_non_overlap(pos, edges, L, r=R_DISK, w=W_WALL):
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
    planar_ok = True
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
                if len(face) > 100:
                    planar_ok = False
                    break
            faces.append(face)

    F = len(faces)
    if F != N // 2:
        planar_ok = False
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
        if abs(area2) > 1e-12:
            cx = float(np.sum((x + xn) * cross)) / (3.0 * area2)
            cy = float(np.sum((y + yn) * cross)) / (3.0 * area2)
        else:
            cx, cy = float(np.mean(x)), float(np.mean(y))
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
    c_small = float(np.mean(areas < 0.5 * (L * L / (N // 2))))
    return {
        "planar_ok": planar_ok and abs(float(np.sum(areas)) - L * L) < 1e-6 and float(np.min(areas)) > 0.0,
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
        "max_ell": float(np.max(bond_lengths)),
        "min_area": float(np.min(areas)),
        "min_angle_deg": float(np.min(bond_angles_deg)),
        "area_sum_err": abs(float(np.sum(areas)) - L * L),
        "p_non6": 1.0 - float(np.mean(face_sides == 6)),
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
        if not nbrs:
            continue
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


@njit(parallel=True, fastmath=False)
def _stage1_Sk_grad_numba(c, kv1, w1):
    N = c.shape[0]
    M = kv1.shape[0]
    sr = np.empty(M, dtype=np.float64)
    si = np.empty(M, dtype=np.float64)
    cos_kr = np.empty((M, N), dtype=np.float64)
    sin_kr = np.empty((M, N), dtype=np.float64)
    loss = 0.0
    for m in prange(M):
        kx = kv1[m, 0]
        ky = kv1[m, 1]
        r_s = 0.0
        i_s = 0.0
        for j in range(N):
            kr = kx * c[j, 0] + ky * c[j, 1]
            ck = math.cos(kr)
            sk = math.sin(kr)
            cos_kr[m, j] = ck
            sin_kr[m, j] = sk
            r_s += ck
            i_s -= sk
        sr[m] = r_s
        si[m] = i_s
        loss += w1[m] * (r_s * r_s + i_s * i_s) / N
    gc = np.empty((N, 2), dtype=np.float64)
    invN = 2.0 / N
    for j in prange(N):
        gx = 0.0
        gy = 0.0
        for m in range(M):
            fac = invN * w1[m]
            w = -fac * (sr[m] * sin_kr[m, j] + si[m] * cos_kr[m, j])
            gx += w * kv1[m, 0]
            gy += w * kv1[m, 1]
        gc[j, 0] = gx
        gc[j, 1] = gy
    return 2.0 * loss, 2.0 * gc


def run_stage1(N, seed, chi1=0.37, n_iters=300, lr0=0.04):
    Np = N // 2
    L = math.sqrt(float(N))
    rng = np.random.default_rng(seed)
    pts = rng.uniform(0.0, L, size=(Np, 2))
    for _ in range(20):
        tree = cKDTree(pts, boxsize=L)
        pairs = tree.query_pairs(r=0.8)
        if not pairs:
            break
        disp = np.zeros_like(pts)
        for i, j in pairs:
            d = min_image(pts[i] - pts[j], L)
            dist = math.hypot(d[0], d[1])
            if dist < 1e-8:
                d = rng.normal(size=2)
                dist = math.hypot(d[0], d[1])
            push = 0.15 * (0.8 - dist) * d / dist
            disp[i] += push
            disp[j] -= push
        pts = np.mod(pts + disp, L)

    kv1 = get_kvecs_half(L, K_from_chi(chi1), inclusive=True)
    w1 = np.ascontiguousarray(1.0 / np.linalg.norm(kv1, axis=1), dtype=np.float64)
    m_ad = np.zeros_like(pts)
    v_ad = np.zeros_like(pts)
    best_l = float("inf")
    best_c = None
    best_e = None
    for it in range(1, n_iters + 1):
        c, e, tri_v = periodic_delaunay_centroids(pts, L)
        loss, g_c = _stage1_Sk_grad_numba(c, kv1, w1)
        if loss < best_l:
            best_l = loss
            best_c = c.copy()
            best_e = e.copy()
        g_p = np.zeros_like(pts)
        np.add.at(g_p, tri_v[:, 0], g_c / 3.0)
        np.add.at(g_p, tri_v[:, 1], g_c / 3.0)
        np.add.at(g_p, tri_v[:, 2], g_c / 3.0)
        gn = np.linalg.norm(g_p, axis=1, keepdims=True)
        g_p = np.where(gn > 10.0, g_p * (10.0 / np.maximum(gn, 1e-12)), g_p)
        m_ad = 0.85 * m_ad + 0.15 * g_p
        v_ad = 0.99 * v_ad + 0.01 * (g_p * g_p)
        lr = lr0 * (0.02 + 0.98 * 0.5 * (1.0 + math.cos(math.pi * it / n_iters)))
        pts = np.mod(pts - lr * (m_ad / (1.0 - 0.85**it)) / (np.sqrt(v_ad / (1.0 - 0.99**it)) + 1e-8), L)
    return best_c, best_e, best_l


class _ConvergedStop(Exception):
    pass


def run_unreg_stage2(pos_init, edges, L, chi2, objective="src", maxiter=400, target_maxX=1e-16, Q_opt=2, Q_fin=6):
    """Run unregularized Stage-2 optimization under:
      - 'src':     log(Phi_2^src + 1e-34), exact monotone transform of Phi_2^src = sum chi_V^2 / k
      - 'src_raw': raw Phi_2^src = sum chi_V^2 / k with constant scalar rescaling per restart
      - 'plain':   Phi_2^plain = sum chi_V
      - 'invk':    Phi_2^invk  = sum chi_V / k
    Stops cleanly as soon as exact Q=6 max(chi_V) <= target_maxX (or maxiter reached).
    """
    N = pos_init.shape[0]
    K = K_from_chi(chi2)
    kvecs = get_kvecs_half(L, K, inclusive=True)
    D_hat, km = disk_form_factor(kvecs)
    y_o, om_o, h_o = gl_wall_nodes(Q_opt)
    y_f, om_f, h_f = gl_wall_nodes(Q_fin)

    x = pos_init.ravel().copy()
    best_x = [x.copy()]

    def _run_lbfgs(x0, y_u, om_u, h_u, mode, iters, scale=1.0, stop_X=None, eps_log=1e-36):
        state = {"x": x0.copy()}
        def fg(xv):
            l, g, cv, _, _ = two_phase_loss_grad(xv.reshape(N, 2), edges, kvecs, D_hat, km, L, y_u, om_u, h_u,
                                                 mode=mode, scale=scale, eps_log=eps_log)
            if stop_X is not None and float(np.max(cv)) <= stop_X:
                state["x"] = xv.copy()
                raise _ConvergedStop()
            return l, g.ravel()
        try:
            res = minimize(fg, x0, method="L-BFGS-B", jac=True,
                           options={"maxiter": iters, "ftol": 1e-18 if mode != "logsrc" else 1e-14, "gtol": 1e-12})
            return res.x
        except _ConvergedStop:
            return state["x"]

    if objective == "src":
        # Phase 1 at Q_opt=2 down to ~1e-13, Phase 2 at Q=6 down to target_maxX
        x = _run_lbfgs(x, y_o, om_o, h_o, "logsrc", maxiter, stop_X=1e-13, eps_log=1e-36)
        x = _run_lbfgs(x, y_f, om_f, h_f, "logsrc", 200, stop_X=target_maxX, eps_log=1e-36)
    elif objective == "src_raw":
        # Pure un-transformed Phi_2^src = sum chi_V^2 / k with constant scalar rescaling per restart
        for Q_u, iters, stX in [(Q_opt, maxiter // 2, 1e-10), (Q_opt, maxiter // 2, 1e-13), (Q_fin, 250, target_maxX)]:
            y_u, om_u, h_u = gl_wall_nodes(Q_u)
            cv0, _, _ = _compute_I_numba(x.reshape(N, 2), edges, kvecs, D_hat, L, y_u, om_u, h_u)
            if float(np.max(cv0)) <= stX:
                continue
            l0 = float(2.0 * np.sum((cv0 * cv0) / km))
            sc = 1.0 / max(l0, 1e-35)
            x = _run_lbfgs(x, y_u, om_u, h_u, "src", iters, scale=sc, stop_X=stX)
    elif objective in ("plain", "invk"):
        x = _run_lbfgs(x, y_o, om_o, h_o, objective, maxiter, stop_X=1e-13)
        x = _run_lbfgs(x, y_f, om_f, h_f, objective, 150, stop_X=target_maxX)
    else:
        raise ValueError(f"Unknown objective {objective}")

    p_opt = np.mod(x.reshape(N, 2), L)
    cv_fin, _, _ = _compute_I_numba(p_opt, edges, kvecs, D_hat, L, y_f, om_f, h_f)
    return p_opt, cv_fin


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


def build_face_groups(inf):
    fg = {}
    for f in inf["faces"]:
        fg.setdefault(len(f), []).append(f)
    return {k: np.array(v, dtype=np.int64) for k, v in fg.items()}, len(inf["faces"]), inf["adj_triples"]


def run_alm(pos_init, edges, L, chi2, w_cv=2.5, w_angle=2.0, w_area=0.05,
            n_outer=7, rho_init=200.0, rho_mult=4.0, inner_iters=(80, 140),
            ell_min_bar=0.52, area_min_bar=1.10, w_bar_ell=50.0, w_bar_area=10.0):
    inf0 = extract_faces_and_geometry(pos_init, edges, L)
    face_groups, F_total, adj_triples = build_face_groups(inf0)
    N = pos_init.shape[0]
    K = K_from_chi(chi2)
    kvecs = get_kvecs_half(L, K, inclusive=True)
    D_hat, km = disk_form_factor(kvecs)
    q_nodes = {Q: gl_wall_nodes(Q) for Q in (2, 3, 6)}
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
            ls, gs, _, _, _ = two_phase_loss_grad(p, edges, kvecs, D_hat, km, L, y_u, om_u, h_u,
                                                  mode="alm", nu_re=nu_re, nu_im=nu_im, rho_A=rho_A)
            lg, gg = geom_reg_cv_np(p, edges, adj_triples, face_groups, F_total, L, w_cv, w_angle, w_area,
                                    2.0, w_bar_ell, ell_min_bar, w_bar_area, area_min_bar)
            return ls + lg, (gs + gg).ravel()
        res = minimize(fg, x, method="L-BFGS-B", jac=True, options={"maxiter": it_lim, "ftol": 1e-15, "gtol": 1e-9})
        x = res.x
        chi_V, ir, ii = _compute_I_numba(x.reshape(N, 2), edges, kvecs, D_hat, L, y_u, om_u, h_u)
        nu_re += rho_A * (ir / L)
        nu_im += rho_A * (ii / L)
        if float(np.max(chi_V)) < 1e-14 and outer >= n_outer - 1:
            break
        rho_A = min(5e6, rho_A * rho_mult)
    p_opt = np.mod(x.reshape(N, 2), L)
    y6, om6, h6 = q_nodes[6]
    cv_fin, _, _ = _compute_I_numba(p_opt, edges, kvecs, D_hat, L, y6, om6, h6)
    if float(np.max(cv_fin)) > 1e-14:
        def fg_pol(xv):
            ls, gs, _, _, _ = two_phase_loss_grad(xv.reshape(N, 2), edges, kvecs, D_hat, km, L, y6, om6, h6, mode="plain")
            return ls, gs.ravel()
        res_p = minimize(fg_pol, p_opt.ravel(), method="L-BFGS-B", jac=True, options={"maxiter": 100, "ftol": 1e-18, "gtol": 1e-12})
        p_opt = np.mod(res_p.x.reshape(N, 2), L)
        cv_fin, _, _ = _compute_I_numba(p_opt, edges, kvecs, D_hat, L, y6, om6, h6)
    return p_opt, cv_fin


if __name__ == "__main__":
    L_t = 4.0
    pos_t = np.array([[0.8, 0.8], [2.0, 0.9], [3.1, 1.2], [0.9, 2.2], [2.1, 2.4], [3.3, 2.6]])
    edges_t = np.array([[0, 1], [1, 2], [2, 0], [3, 4], [4, 5], [5, 3], [0, 3], [1, 4], [2, 5]])
    kv_t = get_kvecs_half(L_t, 5.0)
    dh_t, km_t = disk_form_factor(kv_t)
    y6, om6, h6 = gl_wall_nodes(6)
    rng = np.random.default_rng(1)
    nu_r = rng.normal(size=len(kv_t))
    nu_i = rng.normal(size=len(kv_t))
    eps = 1e-7
    for mode in ("src", "logsrc", "plain", "invk", "alm"):
        l0, g0, _, _, _ = two_phase_loss_grad(pos_t, edges_t, kv_t, dh_t, km_t, L_t, y6, om6, h6,
                                              mode=mode, nu_re=nu_r, nu_im=nu_i, rho_A=2.5)
        g_fd = np.zeros_like(g0)
        for i in range(len(pos_t)):
            for c in range(2):
                p1 = pos_t.copy(); p1[i, c] += eps
                p2 = pos_t.copy(); p2[i, c] -= eps
                lp, _, _, _, _ = two_phase_loss_grad(p1, edges_t, kv_t, dh_t, km_t, L_t, y6, om6, h6,
                                                     mode=mode, nu_re=nu_r, nu_im=nu_i, rho_A=2.5)
                lm, _, _, _, _ = two_phase_loss_grad(p2, edges_t, kv_t, dh_t, km_t, L_t, y6, om6, h6,
                                                     mode=mode, nu_re=nu_r, nu_im=nu_i, rho_A=2.5)
                g_fd[i, c] = (lp - lm) / (2 * eps)
        err = float(np.max(np.abs(g0 - g_fd)) / max(float(np.max(np.abs(g0))), 1e-30))
        print(f"FD check mode={mode:7s}: loss={l0:.6e}, rel_err={err:.3e}")
        assert err < 1e-7
    print("ALL FUSED ENGINE FD CHECKS PASSED!")
