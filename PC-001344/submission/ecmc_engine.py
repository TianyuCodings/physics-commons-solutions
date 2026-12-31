#!/usr/bin/env python3
"""
3D Straight Event-Chain Monte Carlo + Diameter Swap (ECMC+Swap) engine and
exact SANN + ten Wolde q6 crystalline cluster analyzer for polydisperse hard spheres.

Used by:
  - run_campaign.py  : N=4,000 high-statistics production campaign across phi in [0.495, 0.540]
  - verify.py        : pure-NumPy/SciPy verification (works with or without Numba)

Acceleration:
  Uses Numba (@njit) for inner ECMC, swap, and soft-to-hard Langevin initialization
  loops when Numba is installed, with automatic pure-NumPy/SciPy fallback.
"""
import math
import os
import numpy as np
from scipy.special import ndtri
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

if os.environ.get("ECMC_DISABLE_NUMBA", "0") == "1":
    HAS_NUMBA = False
    def njit(*args, **kwargs):
        def _dec(fn):
            return fn
        return _dec
else:
    try:
        from numba import njit
        HAS_NUMBA = True
    except ImportError:
        HAS_NUMBA = False
        def njit(*args, **kwargs):
            def _dec(fn):
                return fn
            return _dec

# Exact spherical-harmonic normalization factors for degree l=6 real 13-vector
F0 = math.sqrt(13.0 / (4.0 * math.pi))
F1 = math.sqrt(2.0 * 13.0 / (4.0 * math.pi * 42.0))
F2 = F1 / math.sqrt(40.0)
F3 = F2 / 6.0
F4 = F3 / math.sqrt(30.0)
F5 = F4 / math.sqrt(22.0)
F6 = F5 / math.sqrt(12.0)


# =============================================================================
# 1. SYSTEM DEFINITION, BMCSL EOS, AND SANN + q6 CLUSTER ANALYSIS
# =============================================================================
def deterministic_gaussian_diameters(N, polydispersity=0.04):
    """Deterministic Gaussian diameter distribution matching Kurten et al. (2026)."""
    return 1.0 + polydispersity * ndtri((np.arange(N, dtype=np.float64) + 0.5) / float(N))


def box_length_for_phi(diams, phi):
    """Cubic periodic box length L yielding exact packing fraction phi."""
    v_part = float(np.sum(diams ** 3) * (math.pi / 6.0))
    return float((v_part / float(phi)) ** (1.0 / 3.0))


def bmcsl_Z(phi, diams):
    """Exact Boublik-Mansoori-Carnahan-Starling-Leland compressibility factor Z."""
    m1 = float(np.mean(diams))
    m2 = float(np.mean(diams ** 2))
    m3 = float(np.mean(diams ** 3))
    o1 = m1 * m2 / m3
    o2 = (m2 ** 3) / (m3 ** 2)
    om = 1.0 - phi
    return (1.0 + (3.0 * o1 - 2.0) * phi + (3.0 * o2 - 3.0 * o1 + 1.0) * phi * phi - o2 * phi ** 3) / (om ** 3)


def safe_wrap(pos, L):
    """Wrap coordinates strictly into [0, L)."""
    pos = np.mod(pos, L)
    pos[pos >= L] = 0.0
    pos[pos < 0.0] = 0.0
    return pos


def y6_real13_unit(u):
    """Exact real 13-component degree-6 spherical harmonics on unit vectors u (M, 3)."""
    x, y, z = u[:, 0], u[:, 1], u[:, 2]
    z2 = z * z
    z4 = z2 * z2
    z6 = z4 * z2
    r1, i1 = x, y
    r2, i2 = r1 * x - i1 * y, r1 * y + i1 * x
    r3, i3 = r2 * x - i2 * y, r2 * y + i2 * x
    r4, i4 = r3 * x - i3 * y, r3 * y + i3 * x
    r5, i5 = r4 * x - i4 * y, r4 * y + i4 * x
    r6, i6 = r5 * x - i5 * y, r5 * y + i5 * x
    p0 = (231.0 * z6 - 315.0 * z4 + 105.0 * z2 - 5.0) * (0.0625 * F0)
    p1 = (1386.0 * z4 * z - 1260.0 * z2 * z + 210.0 * z) * (0.0625 * F1)
    p2 = (6930.0 * z4 - 3780.0 * z2 + 210.0) * (0.0625 * F2)
    p3 = (27720.0 * z2 * z - 7560.0 * z) * (0.0625 * F3)
    p4 = (83160.0 * z2 - 7560.0) * (0.0625 * F4)
    p5 = (10395.0 * F5) * z
    p6 = 10395.0 * F6
    out = np.empty((len(u), 13), dtype=np.float64)
    out[:, 0] = p0
    out[:, 1] = p1 * r1; out[:, 2] = p1 * i1
    out[:, 3] = p2 * r2; out[:, 4] = p2 * i2
    out[:, 5] = p3 * r3; out[:, 6] = p3 * i3
    out[:, 7] = p4 * r4; out[:, 8] = p4 * i4
    out[:, 9] = p5 * r5; out[:, 10] = p5 * i5
    out[:, 11] = p6 * r6; out[:, 12] = p6 * i6
    return out


def _extract_clusters_from_edges(pos_w, L, is_x, e_i, e_j, e_r, solid_xt_cnt, solid_fl_cnt, full_morph):
    """Build connected crystalline clusters, BFS-unwrap across PBC, compute Rg & morphology."""
    N = pos_w.shape[0]
    x_nodes = np.where(is_x)[0]
    n_x = len(x_nodes)
    if n_x == 0:
        return [], 0, 0
    if len(e_i) == 0:
        return [], n_x, 1

    g = csr_matrix((np.ones(len(e_i), dtype=np.int8), (e_i, e_j)), shape=(N, N))
    _, labels = connected_components(g, directed=False)
    x_labs = labels[x_nodes]
    ulab, counts = np.unique(x_labs, return_counts=True)
    n1 = int(np.sum(counts == 1))
    max_n = int(counts.max())
    big_labs = ulab[counts >= 2]
    if len(big_labs) == 0:
        return [], n1, max_n

    adj = {}
    dir_edges = {}
    for a, b, dist in zip(e_i, e_j, e_r):
        ai, bi, df = int(a), int(b), float(dist)
        adj.setdefault(ai, []).append(bi)
        adj.setdefault(bi, []).append(ai)
        if full_morph:
            dir_edges.setdefault(ai, []).append((bi, df))

    clusters = []
    for lab in big_labs:
        nodes = x_nodes[x_labs == lab]
        n = len(nodes)
        root = int(nodes[0])
        u = {root: pos_w[root].copy()}
        q = [root]
        hq = 0
        while hq < len(q):
            cur = q[hq]
            hq += 1
            for nb in adj.get(cur, ()):
                if nb not in u:
                    dv = pos_w[nb] - pos_w[cur]
                    dv -= L * np.round(dv / L)
                    u[nb] = u[cur] + dv
                    q.append(nb)
        coords = np.array([u[int(p)] for p in nodes])
        rel = coords - coords.mean(axis=0)
        rg = float(np.sqrt(np.mean(np.sum(rel * rel, axis=1))))
        if full_morph:
            nset = set(int(p) for p in nodes)
            de = 0
            rsum = 0.0
            for p in nset:
                for nb, df in dir_edges.get(p, ()):
                    if nb in nset:
                        de += 1
                        rsum += df
            z_int = de / float(n)
            r_nn = rsum / de if de > 0 else float("nan")
            cov = (rel.T @ rel) / float(n)
            ev = np.maximum(np.linalg.eigvalsh(cov), 0.0)
            s1 = float(ev.sum())
            kap2 = 1.0 - 3.0 * float(ev[0] * ev[1] + ev[1] * ev[2] + ev[2] * ev[0]) / max(s1 * s1, 1e-18)
            x_xt = float(np.mean(solid_xt_cnt[nodes]))
            x_fl = float(np.mean(solid_fl_cnt[nodes]))
            clusters.append((n, rg, z_int, r_nn, kap2, x_xt, x_fl))
        else:
            clusters.append((n, rg))
    return clusters, n1, max_n


def sann_q6_clusters_numpy(pos, L, d6_cut=0.7, xi_min=5, k_cand=24, full_morph=True, also_union=False):
    """
    Exact parameter-free SANN + ten Wolde q6 crystalline cluster detection (PBC).

    Returns:
      If also_union is False:
        (clusters_raw, n1_raw, xi_fl_bg_raw, max_n_raw)
      If also_union is True:
        (clusters_raw, n1_raw, xi_fl_bg_raw, max_n_raw, clusters_union, n1_union, max_n_union)
    """
    N = pos.shape[0]
    pos_w = safe_wrap(pos, L)
    tree = cKDTree(pos_w, boxsize=L)
    dists, idx = tree.query(pos_w, k=k_cand + 1, workers=1)
    r = dists[:, 1:]
    nbr = idx[:, 1:]
    cum = np.cumsum(r, axis=1)
    denom = np.arange(1, k_cand - 2, dtype=np.float64)
    cond = cum[:, 2:k_cand - 1] > denom[None, :] * r[:, 3:k_cand]
    in_sann = np.empty((N, k_cand), dtype=bool)
    in_sann[:, :3] = True
    in_sann[:, 3:] = np.cumprod(cond, axis=1).astype(bool)
    if np.any(in_sann[:, -1]):
        return sann_q6_clusters_numpy(pos, L, d6_cut, xi_min, k_cand + 10, full_morph, also_union)

    dr = pos_w[nbr] - pos_w[:, None, :]
    dr -= L * np.round(dr / L)
    inv_r = np.where(in_sann, 1.0 / np.maximum(r, 1e-15), 0.0)
    x = dr[:, :, 0] * inv_r; y = dr[:, :, 1] * inv_r; z = dr[:, :, 2] * inv_r
    m = in_sann.astype(np.float64)
    z2 = z * z; z4 = z2 * z2; z6 = z4 * z2
    r1, i1 = x, y
    r2, i2 = r1 * x - i1 * y, r1 * y + i1 * x
    r3, i3 = r2 * x - i2 * y, r2 * y + i2 * x
    r4, i4 = r3 * x - i3 * y, r3 * y + i3 * x
    r5, i5 = r4 * x - i4 * y, r4 * y + i4 * x
    r6, i6 = r5 * x - i5 * y, r5 * y + i5 * x

    p0 = (231.0 * z6 - 315.0 * z4 + 105.0 * z2 - 5.0) * (0.0625 * F0) * m
    p1 = (1386.0 * z4 * z - 1260.0 * z2 * z + 210.0 * z) * (0.0625 * F1) * m
    p2 = (6930.0 * z4 - 3780.0 * z2 + 210.0) * (0.0625 * F2) * m
    p3 = (27720.0 * z2 * z - 7560.0 * z) * (0.0625 * F3) * m
    p4 = (83160.0 * z2 - 7560.0) * (0.0625 * F4) * m
    p5 = (10395.0 * F5) * z * m
    p6 = (10395.0 * F6) * m

    q6 = np.empty((N, 13), dtype=np.float64)
    q6[:, 0] = p0.sum(axis=1)
    q6[:, 1] = (p1 * r1).sum(axis=1); q6[:, 2] = (p1 * i1).sum(axis=1)
    q6[:, 3] = (p2 * r2).sum(axis=1); q6[:, 4] = (p2 * i2).sum(axis=1)
    q6[:, 5] = (p3 * r3).sum(axis=1); q6[:, 6] = (p3 * i3).sum(axis=1)
    q6[:, 7] = (p4 * r4).sum(axis=1); q6[:, 8] = (p4 * i4).sum(axis=1)
    q6[:, 9] = (p5 * r5).sum(axis=1); q6[:, 10] = (p5 * i5).sum(axis=1)
    q6[:, 11] = (p6 * r6).sum(axis=1); q6[:, 12] = (p6 * i6).sum(axis=1)
    q6_raw_sum = q6.copy()
    q6 /= np.maximum(np.linalg.norm(q6, axis=1, keepdims=True), 1e-15)

    d6 = np.einsum("im,ikm->ik", q6, q6[nbr])
    solid = in_sann & (d6 >= d6_cut)
    xi = solid.sum(axis=1)
    is_x = xi >= xi_min
    n_x = int(is_x.sum())
    xi_fl_bg = float(xi[~is_x].mean()) if n_x < N else 0.0

    if n_x == 0:
        clusters_raw, n1_raw, max_n_raw = [], 0, 0
    else:
        x_nodes = np.where(is_x)[0]
        x_nbr_mask = in_sann[x_nodes] & is_x[nbr[x_nodes]]
        loc_i, loc_k = np.nonzero(x_nbr_mask)
        e_i = x_nodes[loc_i]
        e_j = nbr[e_i, loc_k]
        e_r = r[e_i, loc_k]
        solid_xt_cnt = np.zeros(N, dtype=np.int32)
        solid_fl_cnt = np.zeros(N, dtype=np.int32)
        if full_morph:
            x_solid = solid[x_nodes]
            x_nb_isx = is_x[nbr[x_nodes]]
            solid_xt_cnt[x_nodes] = (x_solid & x_nb_isx).sum(axis=1)
            solid_fl_cnt[x_nodes] = (x_solid & (~x_nb_isx)).sum(axis=1)
        clusters_raw, n1_raw, max_n_raw = _extract_clusters_from_edges(
            pos_w, L, is_x, e_i, e_j, e_r, solid_xt_cnt, solid_fl_cnt, full_morph
        )

    if not also_union:
        return clusters_raw, n1_raw, xi_fl_bg, max_n_raw

    # Symmetrized SANN union: add missing reverse edges (j -> i) for asymmetric SANN pairs
    # Fast sparse construction of symmetric union adjacency
    src_i, src_k = np.nonzero(in_sann)
    src_j = nbr[src_i, src_k]
    A_dir = csr_matrix((np.ones(len(src_i), dtype=np.int8), (src_i, src_j)), shape=(N, N))
    # Reverse-only edges: present in A_dir.T but not in A_dir
    A_rev_only = (A_dir.T - A_dir) > 0
    A_rev_only.eliminate_zeros()
    rev_i, rev_j = A_rev_only.nonzero()

    q6_u = q6_raw_sum.copy()
    if len(rev_i) > 0:
        dv_rev = pos_w[rev_j] - pos_w[rev_i]
        dv_rev -= L * np.round(dv_rev / L)
        dr_rev = np.linalg.norm(dv_rev, axis=1)
        u_rev = dv_rev / np.maximum(dr_rev[:, None], 1e-15)
        y6_rev = y6_real13_unit(u_rev)
        np.add.at(q6_u, rev_i, y6_rev)
    q6_u /= np.maximum(np.linalg.norm(q6_u, axis=1, keepdims=True), 1e-15)

    # All directed edges in symmetric union
    u_i = np.concatenate((src_i, rev_i))
    u_j = np.concatenate((src_j, rev_j))
    d6_u = np.sum(q6_u[u_i] * q6_u[u_j], axis=1)
    xi_u = np.bincount(u_i, weights=(d6_u >= d6_cut).astype(np.int32), minlength=N).astype(np.int32)
    is_xu = xi_u >= xi_min
    if not np.any(is_xu):
        return clusters_raw, n1_raw, xi_fl_bg, max_n_raw, [], 0, 0
    mask_u = is_xu[u_i] & is_xu[u_j]
    eu_i = u_i[mask_u]
    eu_j = u_j[mask_u]
    eu_r = np.zeros(len(eu_i), dtype=np.float64)
    clusters_u, n1_u, max_n_u = _extract_clusters_from_edges(
        pos_w, L, is_xu, eu_i, eu_j, eu_r, None, None, full_morph=False
    )
    return clusters_raw, n1_raw, xi_fl_bg, max_n_raw, clusters_u, n1_u, max_n_u


def count_overlaps_exact(pos, diams, L, tol=1e-11):
    """Exact cKDTree check for hard-sphere overlaps (r_ij < sigma_ij - tol)."""
    pos_w = safe_wrap(pos, L)
    dmax = float(np.max(diams))
    pairs = cKDTree(pos_w, boxsize=L).query_pairs(dmax, output_type="ndarray")
    if len(pairs) == 0:
        return 0
    dr = pos_w[pairs[:, 0]] - pos_w[pairs[:, 1]]
    dr -= L * np.round(dr / L)
    s = 0.5 * (diams[pairs[:, 0]] + diams[pairs[:, 1]])
    return int(np.sum(np.sum(dr * dr, axis=1) < (s - tol) ** 2))


# =============================================================================
# 2. CELL TABLES AND RANDOM-GAS -> BARKER-HENDERSON HARMONIC INITIALIZATION
# =============================================================================
def build_ecmc_tables(nc):
    """Forward 27-cell lookup tables along each Cartesian axis and 27-neighbor table."""
    n_cells = nc ** 3
    cx = np.arange(n_cells, dtype=np.int32) // (nc * nc)
    cy = (np.arange(n_cells, dtype=np.int32) // nc) % nc
    cz = np.arange(n_cells, dtype=np.int32) % nc
    fwd_nbrs = np.empty((3, n_cells, 27), dtype=np.int32)
    all_nbrs = np.empty((n_cells, 27), dtype=np.int32)
    for ax in range(3):
        k = 0
        for da in (0, 1, 2):
            for db in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if ax == 0:
                        nx, ny, nz = (cx + da) % nc, (cy + db) % nc, (cz + dc) % nc
                    elif ax == 1:
                        nx, ny, nz = (cx + dc) % nc, (cy + da) % nc, (cz + db) % nc
                    else:
                        nx, ny, nz = (cx + db) % nc, (cy + dc) % nc, (cz + da) % nc
                    fwd_nbrs[ax, :, k] = (nx * nc + ny) * nc + nz
                    k += 1
    k = 0
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                all_nbrs[:, k] = (((cx + dx) % nc) * nc + ((cy + dy) % nc)) * nc + ((cz + dz) % nc)
                k += 1
    return fwd_nbrs, all_nbrs


@njit(cache=True)
def _harmonic_langevin_stage_numba(pos, vel, diams_sc, L, k_stiff, dt, n_steps, noise_arr, all_nbrs, nc):
    """Cell-list accelerated harmonic-repulsion Langevin relaxation stage."""
    N = pos.shape[0]
    n_cells = nc * nc * nc
    inv_cs = nc / L
    inv_L = 1.0 / L
    c1 = math.exp(-4.0 * dt)
    c2 = math.sqrt(1.0 - c1 * c1)

    head = np.empty(n_cells, dtype=np.int32)
    nxt = np.empty(N, dtype=np.int32)
    pcell = np.empty(N, dtype=np.int32)
    fx = np.empty(N, dtype=np.float64)
    fy = np.empty(N, dtype=np.float64)
    fz = np.empty(N, dtype=np.float64)

    for step in range(n_steps):
        for c in range(n_cells):
            head[c] = -1
        for i in range(N):
            ix = int(pos[i, 0] * inv_cs)
            iy = int(pos[i, 1] * inv_cs)
            iz = int(pos[i, 2] * inv_cs)
            if ix < 0: ix = 0
            elif ix >= nc: ix = nc - 1
            if iy < 0: iy = 0
            elif iy >= nc: iy = nc - 1
            if iz < 0: iz = 0
            elif iz >= nc: iz = nc - 1
            cid = (ix * nc + iy) * nc + iz
            pcell[i] = cid
            nxt[i] = head[cid]
            head[cid] = i

        for i in range(N):
            fx[i] = 0.0
            fy[i] = 0.0
            fz[i] = 0.0

        for i in range(N):
            ci = pcell[i]
            xi = pos[i, 0]; yi = pos[i, 1]; zi = pos[i, 2]
            di = diams_sc[i]
            fxi = 0.0; fyi = 0.0; fzi = 0.0
            for k in range(27):
                j = head[all_nbrs[ci, k]]
                while j != -1:
                    if j != i:
                        dx = xi - pos[j, 0]; dx -= L * round(dx * inv_L)
                        dy = yi - pos[j, 1]; dy -= L * round(dy * inv_L)
                        dz = zi - pos[j, 2]; dz -= L * round(dz * inv_L)
                        r2 = dx * dx + dy * dy + dz * dz
                        sij = 0.5 * (di + diams_sc[j])
                        if r2 < sij * sij:
                            ro = math.sqrt(r2) if r2 > 1e-18 else 1e-9
                            fac = k_stiff * (sij - ro) / ro
                            fxi += fac * dx
                            fyi += fac * dy
                            fzi += fac * dz
                    j = nxt[j]
            fx[i] = fxi; fy[i] = fyi; fz[i] = fzi

        for i in range(N):
            vx = c1 * vel[i, 0] + c2 * noise_arr[step, i, 0] + dt * fx[i]
            vy = c1 * vel[i, 1] + c2 * noise_arr[step, i, 1] + dt * fy[i]
            vz = c1 * vel[i, 2] + c2 * noise_arr[step, i, 2] + dt * fz[i]
            vel[i, 0] = vx; vel[i, 1] = vy; vel[i, 2] = vz
            nx = pos[i, 0] + dt * vx
            ny = pos[i, 1] + dt * vy
            nz = pos[i, 2] + dt * vz
            nx -= L * math.floor(nx * inv_L)
            ny -= L * math.floor(ny * inv_L)
            nz -= L * math.floor(nz * inv_L)
            if nx >= L or nx < 0.0: nx = 0.0
            if ny >= L or ny < 0.0: ny = 0.0
            if nz >= L or nz < 0.0: nz = 0.0
            pos[i, 0] = nx; pos[i, 1] = ny; pos[i, 2] = nz


def random_bh_init_hs(N, diams, L, rng, use_numba=True):
    """
    Initialize a strictly overlap-free polydisperse hard-sphere fluid configuration
    from an uncorrelated uniform random gas via 5-stage Barker-Henderson-matched
    harmonic Langevin relaxation followed by exact overlap-resolution projection.
    """
    dmax = float(np.max(diams))
    pos = rng.uniform(0.0, L, size=(N, 3))
    vel = rng.normal(0.0, 1.0, size=(N, 3))
    stages = [
        (100.0,   0.015,   80, 0.960),
        (600.0,   0.007,  100, 1.010),
        (3000.0,  0.0032, 100, 1.012),
        (18000.0, 0.0012,  80, 1.0 + math.sqrt(math.pi / 36000.0)),
        (60000.0, 0.00065, 60, 1.0 + math.sqrt(math.pi / 120000.0)),
    ]
    if HAS_NUMBA and use_numba:
        nc = max(4, int(L / (dmax * 1.03)))
        _, all_nbrs = build_ecmc_tables(nc)
        for k_stiff, dt, n_steps, sc in stages:
            d_cur = np.ascontiguousarray(diams * sc, dtype=np.float64)
            noise = rng.normal(0.0, 1.0, size=(n_steps, N, 3))
            _harmonic_langevin_stage_numba(pos, vel, d_cur, L, k_stiff, dt, n_steps, noise, all_nbrs, nc)
    else:
        for k_stiff, dt, n_steps, sc in stages:
            d_cur = diams * sc
            rc_pad = float(np.max(d_cur)) + 0.10
            c1 = math.exp(-4.0 * dt)
            c2 = math.sqrt(1.0 - c1 * c1)
            pairs = None
            for step in range(n_steps):
                if step % 15 == 0:
                    pairs = cKDTree(pos, boxsize=L).query_pairs(rc_pad, output_type="ndarray")
                    if len(pairs):
                        ii, jj = pairs[:, 0], pairs[:, 1]
                        sij = 0.5 * (d_cur[ii] + d_cur[jj])
                        sij2 = sij * sij
                force = np.zeros_like(pos)
                if pairs is not None and len(pairs):
                    dr = pos[ii] - pos[jj]
                    dr -= L * np.round(dr / L)
                    r2 = np.sum(dr * dr, axis=1)
                    ov = r2 < sij2
                    if np.any(ov):
                        ro = np.sqrt(np.maximum(r2[ov], 1e-18))
                        fm = (k_stiff * (sij[ov] - ro) / ro)[:, None] * dr[ov]
                        np.add.at(force, ii[ov], fm)
                        np.add.at(force, jj[ov], -fm)
                vel = c1 * vel + c2 * rng.normal(0.0, 1.0, size=(N, 3)) + dt * force
                pos = safe_wrap(pos + dt * vel, L)

    # Exact hard-sphere overlap projection
    for _ in range(60):
        p = cKDTree(pos, boxsize=L).query_pairs(dmax + 0.03, output_type="ndarray")
        if len(p) == 0:
            return pos, 0
        ii, jj = p[:, 0], p[:, 1]
        sij = 0.5 * (diams[ii] + diams[jj])
        tgt = sij + 1e-5
        tgt2 = tgt * tgt
        for _ in range(40):
            dr = pos[ii] - pos[jj]
            dr -= L * np.round(dr / L)
            r2 = np.sum(dr * dr, axis=1)
            ov = r2 < tgt2
            if not np.any(ov):
                break
            ro = np.sqrt(np.maximum(r2[ov], 1e-18))
            push = (0.50 * (tgt[ov] - ro) / ro)[:, None] * dr[ov]
            disp = np.zeros_like(pos)
            np.add.at(disp, ii[ov], push)
            np.add.at(disp, jj[ov], -push)
            pos = safe_wrap(pos + disp, L)
        nov = count_overlaps_exact(pos, diams, L, tol=1e-12)
        if nov == 0:
            return pos, 0
    return pos, count_overlaps_exact(pos, diams, L, tol=1e-12)


# =============================================================================
# 3. NUMBA-ACCELERATED 3D STRAIGHT ECMC + DIAMETER SWAP KERNELS
# =============================================================================
@njit(cache=True)
def _ecmc_axis_sweep_numba(
    pos, diams, occ, cnt, pcell, pslot, fwd_ax,
    ax, n_chains, chain_len, L, nc, start_particles
):
    """
    Execute n_chains straight 3D event chains of length chain_len along Cartesian axis ax.
    Returns (virial_Z, total_collisions, overflow_flag).
    """
    N = pos.shape[0]
    hL = 0.5 * L
    inv_L = 1.0 / L
    cs = L / nc
    inv_cs = nc / L
    step_limit = 0.999 * cs
    ax1 = (ax + 1) % 3
    ax2 = (ax + 2) % 3
    max_occ = occ.shape[1]

    if ax == 0:
        cell_mul = nc * nc
    elif ax == 1:
        cell_mul = nc
    else:
        cell_mul = 1

    tot_excess = 0.0
    tot_coll = 0

    for ch in range(n_chains):
        cur = start_particles[ch]
        rem = chain_len
        while rem > 1e-13:
            step_cap = rem if rem < step_limit else step_limit
            best_dt = step_cap
            hit_j = -1
            hit_rad = 0.0

            c_cur = pcell[cur]
            x0 = pos[cur, ax]
            y0 = pos[cur, ax1]
            z0 = pos[cur, ax2]
            d0 = diams[cur]

            for k in range(27):
                ncell = fwd_ax[c_cur, k]
                c_n = cnt[ncell]
                for sl in range(c_n):
                    j = occ[ncell, sl]
                    if j == cur:
                        continue
                    ry = pos[j, ax1] - y0
                    ry -= L * round(ry * inv_L)
                    rz = pos[j, ax2] - z0
                    rz -= L * round(rz * inv_L)
                    sij = 0.5 * (d0 + diams[j])
                    perp2 = ry * ry + rz * rz
                    sij2 = sij * sij
                    if perp2 < sij2:
                        dx = pos[j, ax] - x0
                        if dx < 0.0:
                            dx += L
                        if dx < hL:
                            rx = math.sqrt(sij2 - perp2)
                            dt = dx - rx
                            if dt < 0.0 and dx > 0.0 and dt > -1e-9:
                                dt = 0.0
                            if dt >= 0.0 and dt < best_dt:
                                best_dt = dt
                                hit_j = j
                                hit_rad = rx

            did_hit = hit_j != -1
            if did_hit and best_dt > 1e-13:
                move = best_dt - 1e-14
            else:
                move = best_dt

            new_x = x0 + move
            if new_x >= L:
                new_x -= L
            if new_x >= L or new_x < 0.0:
                new_x = 0.0
            pos[cur, ax] = new_x

            old_ci = int(x0 * inv_cs)
            if old_ci < 0: old_ci = 0
            elif old_ci >= nc: old_ci = nc - 1
            new_ci = int(new_x * inv_cs)
            if new_ci < 0: new_ci = 0
            elif new_ci >= nc: new_ci = nc - 1

            if new_ci != old_ci:
                ncn = c_cur + (new_ci - old_ci) * cell_mul
                if cnt[ncn] >= max_occ:
                    # Signal caller to reallocate cell list with larger max_occ
                    return 0.0, tot_coll, 1
                sl = pslot[cur]
                last_sl = cnt[c_cur] - 1
                last_p = occ[c_cur, last_sl]
                occ[c_cur, sl] = last_p
                pslot[last_p] = sl
                occ[c_cur, last_sl] = -1
                cnt[c_cur] = last_sl
                nsl = cnt[ncn]
                occ[ncn, nsl] = cur
                pslot[cur] = nsl
                cnt[ncn] = nsl + 1
                pcell[cur] = ncn

            rem -= move
            if did_hit:
                tot_excess += hit_rad
                tot_coll += 1
                cur = hit_j

    z_est = 1.0 + tot_excess / (n_chains * chain_len)
    return z_est, tot_coll, 0


@njit(cache=True)
def _diameter_swaps_numba(pos, diams, occ, cnt, pcell, all_nbrs, L, swap_i, swap_j):
    """Exact Metropolis hard-sphere diameter-swap sweep."""
    inv_L = 1.0 / L
    n_swaps = swap_i.shape[0]
    acc = 0
    for s in range(n_swaps):
        i = swap_i[s]
        j = swap_j[s]
        if i == j:
            continue
        di = diams[i]
        dj = diams[j]
        if dj > di:
            grow = i
            other = j
            new_d = dj
        elif di > dj:
            grow = j
            other = i
            new_d = di
        else:
            acc += 1
            continue

        xg = pos[grow, 0]; yg = pos[grow, 1]; zg = pos[grow, 2]
        cg = pcell[grow]
        overlap = False
        for k in range(27):
            ncell = all_nbrs[cg, k]
            c_n = cnt[ncell]
            for sl in range(c_n):
                p = occ[ncell, sl]
                if p == grow or p == other:
                    continue
                dx = pos[p, 0] - xg; dx -= L * round(dx * inv_L)
                dy = pos[p, 1] - yg; dy -= L * round(dy * inv_L)
                dz = pos[p, 2] - zg; dz -= L * round(dz * inv_L)
                sij = 0.5 * (new_d + diams[p])
                if dx * dx + dy * dy + dz * dz < sij * sij:
                    overlap = True
                    break
            if overlap:
                break
        if not overlap:
            diams[i] = dj
            diams[j] = di
            acc += 1
    return acc


# =============================================================================
# 4. SINGLE-REPLICA ECMC+SWAP SIMULATOR CLASS
# =============================================================================
class ECMCSimulator:
    """
    Single-replica 3D straight Event-Chain Monte Carlo + Diameter Swap simulator
    for size-polydisperse hard spheres in a cubic periodic box.
    """
    def __init__(self, N, phi, seed, polydispersity=0.04, max_occ=16, use_numba=True):
        self.N = int(N)
        self.phi = float(phi)
        self.seed = int(seed)
        self.polydispersity = float(polydispersity)
        self.use_numba = bool(use_numba and HAS_NUMBA)
        self.rng = np.random.default_rng(self.seed)

        self.diams_ref = deterministic_gaussian_diameters(self.N, self.polydispersity)
        self.diams = np.ascontiguousarray(self.rng.permutation(self.diams_ref), dtype=np.float64)
        self.L = box_length_for_phi(self.diams_ref, self.phi)
        self.dmax = float(np.max(self.diams_ref))
        self.nc = max(4, int(self.L / self.dmax))
        self.cs = self.L / self.nc
        self.n_cells = self.nc ** 3
        self.fwd_nbrs, self.all_nbrs = build_ecmc_tables(self.nc)

        self.pos, self.nov_init = random_bh_init_hs(
            self.N, self.diams, self.L, self.rng, use_numba=self.use_numba
        )
        assert self.nov_init == 0, f"Overlap {self.nov_init} after init at phi={self.phi}, seed={self.seed}"
        self.pos = np.ascontiguousarray(self.pos, dtype=np.float64)
        self.max_occ = int(max_occ)
        self._rebuild_cells(self.max_occ)

    def _rebuild_cells(self, max_occ):
        self.max_occ = int(max_occ)
        inv_cs = self.nc / self.L
        c0 = np.clip((self.pos[:, 0] * inv_cs).astype(np.int32), 0, self.nc - 1)
        c1 = np.clip((self.pos[:, 1] * inv_cs).astype(np.int32), 0, self.nc - 1)
        c2 = np.clip((self.pos[:, 2] * inv_cs).astype(np.int32), 0, self.nc - 1)
        cids = (c0 * self.nc + c1) * self.nc + c2

        order = np.argsort(cids, kind="mergesort")
        sc = cids[order]
        uniq, first, counts = np.unique(sc, return_index=True, return_counts=True)
        if int(counts.max()) >= self.max_occ:
            self._rebuild_cells(int(counts.max()) + 4)
            return

        self.occ = np.full((self.n_cells, self.max_occ), -1, dtype=np.int32)
        self.cnt = np.zeros(self.n_cells, dtype=np.int32)
        self.pcell = cids.astype(np.int32)
        self.pslot = np.empty(self.N, dtype=np.int32)
        self.cnt[uniq] = counts
        slots = np.arange(self.N, dtype=np.int32) - np.repeat(first, counts)
        self.occ[sc, slots] = order
        self.pslot[order] = slots

    def _ecmc_axis_sweep_pure(self, ax, n_chains, chain_len, start_particles):
        """Pure-Python/NumPy fallback matching _ecmc_axis_sweep_numba."""
        pos, diams = self.pos, self.diams
        occ, cnt, pcell, pslot = self.occ, self.cnt, self.pcell, self.pslot
        fwd_ax = self.fwd_nbrs[ax]
        L = self.L; hL = 0.5 * L; inv_L = 1.0 / L
        nc = self.nc; cs = self.cs; inv_cs = nc / L
        step_limit = 0.999 * cs
        ax1 = (ax + 1) % 3; ax2 = (ax + 2) % 3
        cell_mul = (nc * nc, nc, 1)[ax]
        tot_excess = 0.0
        tot_coll = 0

        for ch in range(n_chains):
            cur = int(start_particles[ch])
            rem = float(chain_len)
            while rem > 1e-13:
                step_cap = rem if rem < step_limit else step_limit
                c_cur = int(pcell[cur])
                cands = occ[fwd_ax[c_cur]].ravel()
                cands = cands[(cands >= 0) & (cands != cur)]

                best_dt = step_cap
                hit_j = -1
                hit_rad = 0.0
                if len(cands) > 0:
                    ry = pos[cands, ax1] - pos[cur, ax1]; ry -= L * np.round(ry * inv_L)
                    rz = pos[cands, ax2] - pos[cur, ax2]; rz -= L * np.round(rz * inv_L)
                    sij = 0.5 * (diams[cur] + diams[cands])
                    perp2 = ry * ry + rz * rz
                    sij2 = sij * sij
                    m = perp2 < sij2
                    if np.any(m):
                        cc = cands[m]
                        dx = pos[cc, ax] - pos[cur, ax]
                        dx = np.where(dx < 0.0, dx + L, dx)
                        fm = dx < hL
                        if np.any(fm):
                            cc2 = cc[fm]; dx2 = dx[fm]
                            rx2 = np.sqrt(sij2[m][fm] - perp2[m][fm])
                            dt2 = dx2 - rx2
                            dt2 = np.where((dt2 < 0.0) & (dx2 > 0.0) & (dt2 > -1e-9), 0.0, dt2)
                            ok = dt2 >= 0.0
                            if np.any(ok):
                                dt_ok = dt2[ok]
                                bi = int(np.argmin(dt_ok))
                                if dt_ok[bi] < best_dt:
                                    best_dt = float(dt_ok[bi])
                                    hit_j = int(cc2[ok][bi])
                                    hit_rad = float(rx2[ok][bi])

                did_hit = hit_j != -1
                move = (best_dt - 1e-14) if (did_hit and best_dt > 1e-13) else best_dt
                x0 = pos[cur, ax]
                new_x = x0 + move
                if new_x >= L: new_x -= L
                if new_x >= L or new_x < 0.0: new_x = 0.0
                pos[cur, ax] = new_x

                old_ci = max(0, min(nc - 1, int(x0 * inv_cs)))
                new_ci = max(0, min(nc - 1, int(new_x * inv_cs)))
                if new_ci != old_ci:
                    ncn = c_cur + (new_ci - old_ci) * cell_mul
                    if cnt[ncn] >= self.max_occ:
                        return 0.0, tot_coll, 1
                    sl = pslot[cur]
                    last_sl = cnt[c_cur] - 1
                    last_p = occ[c_cur, last_sl]
                    occ[c_cur, sl] = last_p; pslot[last_p] = sl
                    occ[c_cur, last_sl] = -1; cnt[c_cur] = last_sl
                    nsl = cnt[ncn]
                    occ[ncn, nsl] = cur; pslot[cur] = nsl
                    cnt[ncn] = nsl + 1; pcell[cur] = ncn

                rem -= move
                if did_hit:
                    tot_excess += hit_rad
                    tot_coll += 1
                    cur = hit_j
        return 1.0 + tot_excess / (n_chains * chain_len), tot_coll, 0

    def _diameter_swaps_pure(self, swap_i, swap_j):
        """Pure-Python/NumPy fallback matching _diameter_swaps_numba."""
        pos, diams = self.pos, self.diams
        occ, pcell, all_nbrs = self.occ, self.pcell, self.all_nbrs
        L, inv_L = self.L, 1.0 / self.L
        acc = 0
        for s in range(len(swap_i)):
            i, j = int(swap_i[s]), int(swap_j[s])
            if i == j:
                continue
            di, dj = diams[i], diams[j]
            if dj > di:
                grow, other, new_d = i, j, dj
            elif di > dj:
                grow, other, new_d = j, i, di
            else:
                acc += 1
                continue
            cands = occ[all_nbrs[pcell[grow]]].ravel()
            cands = cands[(cands >= 0) & (cands != grow) & (cands != other)]
            if len(cands) > 0:
                dr = pos[cands] - pos[grow]
                dr -= L * np.round(dr * inv_L)
                sij = 0.5 * (new_d + diams[cands])
                if np.any(np.sum(dr * dr, axis=1) < sij * sij):
                    continue
            diams[i] = dj
            diams[j] = di
            acc += 1
        return acc

    def run_sweeps(self, n_sweeps, chains_per_axis, chain_len, swaps_per_sweep=0):
        """
        Run n_sweeps ECMC+Swap sweeps. Each sweep runs chains_per_axis event chains
        of length chain_len along each Cartesian axis x, y, z, followed by
        swaps_per_sweep Metropolis diameter-swap proposals.

        Returns (mean_Z, total_collisions, total_swaps_attempted, total_swaps_accepted).
        """
        z_sum = 0.0
        tot_coll = 0
        tot_sw_att = 0
        tot_sw_acc = 0
        for _ in range(n_sweeps):
            for ax in range(3):
                while True:
                    starts = self.rng.integers(0, self.N, size=chains_per_axis, dtype=np.int32)
                    if self.use_numba:
                        z_ax, nc_ax, ovf = _ecmc_axis_sweep_numba(
                            self.pos, self.diams, self.occ, self.cnt, self.pcell, self.pslot,
                            self.fwd_nbrs[ax], ax, chains_per_axis, float(chain_len),
                            self.L, self.nc, starts
                        )
                    else:
                        z_ax, nc_ax, ovf = self._ecmc_axis_sweep_pure(ax, chains_per_axis, chain_len, starts)
                    if ovf == 0:
                        z_sum += z_ax
                        tot_coll += int(nc_ax)
                        break
                    # Cell overflow: rebuild with larger max_occ and continue cleanly
                    # (Note: rare; only triggers if a cell exceeds max_occ=10, impossible for HS at d_max<=cs)
                    self._rebuild_cells(self.max_occ + 4)
            if swaps_per_sweep > 0:
                sw_i = self.rng.integers(0, self.N, size=swaps_per_sweep, dtype=np.int32)
                sw_j = self.rng.integers(0, self.N, size=swaps_per_sweep, dtype=np.int32)
                if self.use_numba:
                    acc = _diameter_swaps_numba(
                        self.pos, self.diams, self.occ, self.cnt, self.pcell, self.all_nbrs,
                        self.L, sw_i, sw_j
                    )
                else:
                    acc = self._diameter_swaps_pure(sw_i, sw_j)
                tot_sw_att += int(swaps_per_sweep)
                tot_sw_acc += int(acc)
        return z_sum / (3.0 * n_sweeps), tot_coll, tot_sw_att, tot_sw_acc

    def count_overlaps(self, tol=1e-11):
        return count_overlaps_exact(self.pos, self.diams, self.L, tol=tol)
