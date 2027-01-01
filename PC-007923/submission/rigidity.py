#!/usr/bin/env python3
"""
Exact rigidity, pruning, pebble-game, SVD null-space, hinge-bridge, and
structural-order analysis for 2D and 3D polydisperse frictional suspensions.

Dependencies: Python 3 standard library, numpy, and scipy ONLY.
"""
import math
from collections import deque

import numpy as np
from scipy import sparse


# =============================================================================
# 1. Lees-Edwards Minimum-Image Geometry & Periodic Spanning
# =============================================================================

def le_disp(pi, pj, L, gamma_shift, dim):
    """Minimum-image displacement vector r_j - r_i under Lees-Edwards PBC."""
    dr = pj - pi
    if dr[1] > 0.5 * L[1]:
        dr[1] -= L[1]
        dr[0] -= gamma_shift * L[1]
    elif dr[1] < -0.5 * L[1]:
        dr[1] += L[1]
        dr[0] += gamma_shift * L[1]
    dr[0] -= L[0] * np.round(dr[0] / L[0])
    if dim == 3:
        dr[2] -= L[2] * np.round(dr[2] / L[2])
    return dr


def check_spanning_le(cl, edges, pos, L, gamma_shift, dim):
    """Exact Lees-Edwards periodic-torus winding-rank test.

    Returns (spans_all_dims, spans_at_least_one_dim).
    """
    if len(cl) < dim + 1:
        return False, False
    L = np.asarray(L, dtype=np.float64)
    cl_set = set(int(u) for u in cl)
    adj = {u: [] for u in cl_set}
    for u, v in edges:
        u, v = int(u), int(v)
        if u in cl_set and v in cl_set:
            adj[u].append(v)
            adj[v].append(u)
    start = next(iter(cl_set))
    unwrapped = {start: pos[start].copy()}
    q = deque([start])
    wraps = []
    while q:
        u = q.popleft()
        for v in adj[u]:
            dr = le_disp(pos[u], pos[v], L, gamma_shift, dim)
            cand = unwrapped[u] + dr
            if v not in unwrapped:
                unwrapped[v] = cand
                q.append(v)
            else:
                diff = cand - unwrapped[v]
                if np.linalg.norm(diff) > 0.25 * np.min(L):
                    wraps.append(diff / L)
    if not wraps:
        return False, False
    W = np.asarray(wraps, dtype=np.float64)
    svals = np.linalg.svd(W, compute_uv=False)
    rk = int(np.sum(svals > 0.2))
    return (rk >= dim), (rk >= 1)


# =============================================================================
# 2. Iterative k-Core / Non-Rattler Pruning & Hinge-Chain Topology
# =============================================================================

def iterative_prune_z(N, edges, z_min=2):
    """Iteratively remove all vertices with degree < z_min until convergence."""
    edges = np.asarray(edges, dtype=np.int64).reshape(-1, 2)
    E = len(edges)
    if E == 0:
        return np.zeros(N, dtype=bool), np.zeros(0, dtype=bool)
    adj = [[] for _ in range(N)]
    deg = np.zeros(N, dtype=np.int64)
    for eid, (u, v) in enumerate(edges):
        u, v = int(u), int(v)
        adj[u].append((v, eid))
        adj[v].append((u, eid))
        deg[u] += 1
        deg[v] += 1
    alive = np.ones(N, dtype=bool)
    q = deque(i for i in range(N) if deg[i] < z_min)
    for i in q:
        alive[i] = False
    while q:
        u = q.popleft()
        for v, _ in adj[u]:
            if alive[v]:
                deg[v] -= 1
                if deg[v] < z_min:
                    alive[v] = False
                    q.append(v)
    e_alive = alive[edges[:, 0]] & alive[edges[:, 1]]
    return alive, e_alive


def analyze_hinge_topology(N, edges, slid, alive_mask, edge_mask):
    """Classify z_i=2 backbone vertices into isolated sticking hinges,
    sliding hinges, and multi-sphere z_i=2 serial chains.
    """
    edges = np.asarray(edges, dtype=np.int64).reshape(-1, 2)
    slid = np.asarray(slid, dtype=bool).reshape(-1)
    N_bb = int(np.sum(alive_mask))
    if N_bb == 0:
        return {
            'f_hinge': 0.0, 'f_hinge_stick': 0.0, 'f_hinge_slid': 0.0,
            'f_hinge_chain': 0.0, 'expected_hinge_modes_per_bb': 0.0,
        }
    deg = np.zeros(N, dtype=np.int64)
    sl_deg = np.zeros(N, dtype=np.int64)
    adj = [[] for _ in range(N)]
    for u, v, sfl in zip(edges[edge_mask, 0], edges[edge_mask, 1], slid[edge_mask]):
        u, v = int(u), int(v)
        deg[u] += 1
        deg[v] += 1
        adj[u].append(v)
        adj[v].append(u)
        if sfl:
            sl_deg[u] += 1
            sl_deg[v] += 1

    z2_nodes = [u for u in range(N) if alive_mask[u] and deg[u] == 2]
    z2_set = set(z2_nodes)
    n_z2 = len(z2_nodes)
    n_slid_z2 = sum(1 for u in z2_nodes if sl_deg[u] > 0)
    n_stick_z2 = n_z2 - n_slid_z2

    # Find connected components of z_i=2 nodes (serial chains or pure z=2 cycles)
    vis = set()
    n_in_chains = 0
    expected_modes = 0.0
    for u in z2_nodes:
        if u in vis:
            continue
        comp = []
        q = deque([u])
        vis.add(u)
        while q:
            cur = q.popleft()
            comp.append(cur)
            for nb in adj[cur]:
                if nb in z2_set and nb not in vis:
                    vis.add(nb)
                    q.append(nb)
        m = len(comp)
        if m == 1:
            # Isolated z=2 sphere: 1 + sl_deg internal zero modes (3D sticking=1, 1-slid=2, 2-slid=3)
            expected_modes += 1.0 + sl_deg[comp[0]]
        else:
            n_in_chains += m
            # Connected chain of m spheres (each with 2 edges): 6m DOFs vs 3(m+1) - n_slid_edges constraints
            # Internal modes ~ max(3m - 3, 1) + sliding adjustments
            expected_modes += (3.0 * m - 3.0) + 0.5 * sum(sl_deg[x] for x in comp)

    return {
        'f_hinge': n_z2 / N_bb,
        'f_hinge_stick': n_stick_z2 / N_bb,
        'f_hinge_slid': n_slid_z2 / N_bb,
        'f_hinge_chain': n_in_chains / N_bb,
        'expected_hinge_modes_per_bb': expected_modes / N_bb,
    }


# =============================================================================
# 3. Exact 2D (3,3) Multigraph Pebble Game (Henkes et al. 2016)
# =============================================================================

class PebbleGame33:
    """Exact Jacobs-Hendrickson / Lee-Streinu (3,3) multigraph pebble game."""

    def __init__(self, N):
        self.N = N
        self.peb = [3] * N
        self.out = [[] for _ in range(N)]
        self.redundant = []

    def _find_pebble(self, start, blocked):
        vis = bytearray(self.N)
        parent = [-1] * self.N
        vis[start] = 1
        for b in blocked:
            vis[b] = 1
        q = deque([start])
        while q:
            u = q.popleft()
            if u != start and self.peb[u] > 0:
                cur = u
                while cur != start:
                    p = parent[cur]
                    self.out[p].remove(cur)
                    self.out[cur].append(p)
                    cur = p
                self.peb[u] -= 1
                self.peb[start] += 1
                return True
            for v in self.out[u]:
                if not vis[v]:
                    vis[v] = 1
                    parent[v] = u
                    q.append(v)
        return False

    def _gather(self, u, v, need):
        while self.peb[u] + self.peb[v] < need:
            if not self._find_pebble(u, (v,)) and not self._find_pebble(v, (u,)):
                return False
        return True

    def add_edge(self, u, v, mult=2):
        u, v = int(u), int(v)
        for _ in range(mult):
            if self._gather(u, v, 4):
                if self.peb[u] > 0:
                    self.peb[u] -= 1
                    self.out[u].append(v)
                else:
                    self.peb[v] -= 1
                    self.out[v].append(u)
            else:
                self.redundant.append((u, v))

    def rigid_clusters(self, edges):
        edges = np.asarray(edges, dtype=np.int64).reshape(-1, 2)
        E = len(edges)
        if E == 0:
            return []
        edge_vis = bytearray(E)
        adj = [[] for _ in range(self.N)]
        for eid, (u, v) in enumerate(edges):
            u, v = int(u), int(v)
            adj[u].append((v, eid))
            adj[v].append((u, eid))
        clusters = []
        for eid in range(E):
            if edge_vis[eid]:
                continue
            u0, v0 = int(edges[eid, 0]), int(edges[eid, 1])
            self._gather(u0, v0, 3)
            if self.peb[u0] + self.peb[v0] < 3:
                edge_vis[eid] = 1
                continue
            rev = [[] for _ in range(self.N)]
            for a in range(self.N):
                for b in self.out[a]:
                    rev[b].append(a)
            free_reach = bytearray(self.N)
            q = deque()
            for x in range(self.N):
                if x != u0 and x != v0 and self.peb[x] > 0:
                    free_reach[x] = 1
                    q.append(x)
            while q:
                cur = q.popleft()
                for prev in rev[cur]:
                    if prev != u0 and prev != v0 and not free_reach[prev]:
                        free_reach[prev] = 1
                        q.append(prev)
            comp = {u0, v0}
            bq = deque([u0, v0])
            while bq:
                x = bq.popleft()
                for nb, neid in adj[x]:
                    if not free_reach[nb]:
                        edge_vis[neid] = 1
                        if nb not in comp:
                            comp.add(nb)
                            bq.append(nb)
            if len(comp) >= 3:
                clusters.append(comp)
            edge_vis[eid] = 1
        return clusters


# =============================================================================
# 4. Exact Kinematic Constraint & Static Equilibrium Matrices (2D & 3D)
# =============================================================================

def build_constraint_matrices_2d(pos, rad, edges, is_sliding, ft_sign_on_i, mu, box_L, gamma_shift):
    """Build exact contact-scaled 2D kinematic matrix R (M x 3N) and
    static equilibrium matrix Q_eq (3N x M).

    Variables are scaled as (u_ix, u_iy, a_i * omega_i).
    Contact lever arms r_{c,i} = dist * a_i / (a_i + a_j) guarantee exact
    rigid-body invariance even at finite overlap.
    ft_sign_on_i: +1 if tangential force on i is along +t = (-ny, nx), else -1.
    """
    N = len(pos)
    edges = np.asarray(edges, dtype=np.int64).reshape(-1, 2)
    is_sliding = np.asarray(is_sliding, dtype=bool).reshape(-1)
    L = np.full(2, float(box_L)) if np.ndim(box_L) == 0 else np.asarray(box_L, dtype=np.float64)
    Rr, Rc, Rv, Qr, Qc, Qv = [], [], [], [], [], []
    ri = qc = 0
    inrm_n = 1.0 / math.sqrt(2.0)
    for e, (i, j) in enumerate(edges):
        i, j = int(i), int(j)
        dr = le_disp(pos[i], pos[j], L, gamma_shift, 2)
        dist = float(np.linalg.norm(dr))
        if dist < 1e-14:
            continue
        n = dr / dist
        t = np.array([-n[1], n[0]])
        sr = dist / (rad[i] + rad[j])
        Rr.extend([ri] * 4)
        Rc.extend([3 * i, 3 * i + 1, 3 * j, 3 * j + 1])
        Rv.extend([-n[0] * inrm_n, -n[1] * inrm_n, n[0] * inrm_n, n[1] * inrm_n])
        ri += 1
        if not is_sliding[e]:
            inrm_t = 1.0 / math.sqrt(2.0 + 2.0 * sr * sr)
            cols = [3 * i, 3 * i + 1, 3 * i + 2, 3 * j, 3 * j + 1, 3 * j + 2]
            vals = [-t[0] * inrm_t, -t[1] * inrm_t, -sr * inrm_t,
                    t[0] * inrm_t, t[1] * inrm_t, -sr * inrm_t]
            Rr.extend([ri] * 6); Rc.extend(cols); Rv.extend(vals); ri += 1
            Qr.extend([3 * i, 3 * i + 1, 3 * j, 3 * j + 1]); Qc.extend([qc] * 4)
            Qv.extend([-n[0] * inrm_n, -n[1] * inrm_n, n[0] * inrm_n, n[1] * inrm_n]); qc += 1
            Qr.extend(cols); Qc.extend([qc] * 6); Qv.extend(vals); qc += 1
        else:
            # Force on i: -f_n n + (mu * st * f_n) t; scaled torque on i: +st * mu * sr * f_n
            st = float(ft_sign_on_i[e]) if ft_sign_on_i is not None else 1.0
            fv = -n + mu * st * t
            ts = mu * st * sr
            inrm_q = 1.0 / math.sqrt(2.0 * (fv[0]**2 + fv[1]**2) + 2.0 * ts**2)
            cols = [3 * i, 3 * i + 1, 3 * i + 2, 3 * j, 3 * j + 1, 3 * j + 2]
            Qr.extend(cols); Qc.extend([qc] * 6)
            Qv.extend([fv[0] * inrm_q, fv[1] * inrm_q, ts * inrm_q,
                       -fv[0] * inrm_q, -fv[1] * inrm_q, ts * inrm_q])
            qc += 1
    return (sparse.csr_matrix((Rv, (Rr, Rc)), shape=(ri, 3 * N)),
            sparse.csr_matrix((Qv, (Qr, Qc)), shape=(3 * N, qc)))


def build_constraint_matrices_3d(pos, rad, edges, is_sliding, ft_unit_on_j, mu, box_L, gamma_shift):
    """Build exact contact-scaled 3D kinematic matrices R_iso (c_slid=1),
    R_cc (c_slid=2, Coulomb-circle), and static equilibrium matrix Q_eq (6N x M_cc).

    Variables are scaled as (u_i, a_i * omega_i).
    ft_unit_on_j: unit vector along -F_t^{(on i)} (the force on j along tangent).
    """
    N = len(pos)
    edges = np.asarray(edges, dtype=np.int64).reshape(-1, 2)
    is_sliding = np.asarray(is_sliding, dtype=bool).reshape(-1)
    L = np.full(3, float(box_L)) if np.ndim(box_L) == 0 else np.asarray(box_L, dtype=np.float64)
    R1r, R1c, R1v, R2r, R2c, R2v, Qr, Qc, Qv = [], [], [], [], [], [], [], [], []
    r1 = r2 = qc = 0
    inrm_n = 1.0 / math.sqrt(2.0)
    for e, (i, j) in enumerate(edges):
        i, j = int(i), int(j)
        dr = le_disp(pos[i], pos[j], L, gamma_shift, 3)
        dist = float(np.linalg.norm(dr))
        if dist < 1e-14:
            continue
        n = dr / dist
        sr = dist / (rad[i] + rad[j])
        if is_sliding[e] and ft_unit_on_j is not None:
            tp = ft_unit_on_j[e] - np.dot(ft_unit_on_j[e], n) * n
            ntp = float(np.linalg.norm(tp))
            if ntp > 1e-10:
                t1 = tp / ntp
            else:
                v = np.array([1.0, 0.0, 0.0]) if abs(n[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
                t1 = np.cross(n, v); t1 /= np.linalg.norm(t1)
        else:
            v = np.array([1.0, 0.0, 0.0]) if abs(n[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
            t1 = np.cross(n, v); t1 /= np.linalg.norm(t1)
        t2 = np.cross(n, t1)

        ncols = [6 * i, 6 * i + 1, 6 * i + 2, 6 * j, 6 * j + 1, 6 * j + 2]
        nvals = [-n[0] * inrm_n, -n[1] * inrm_n, -n[2] * inrm_n,
                 n[0] * inrm_n, n[1] * inrm_n, n[2] * inrm_n]
        R1r.extend([r1] * 6); R1c.extend(ncols); R1v.extend(nvals); r1 += 1
        R2r.extend([r2] * 6); R2c.extend(ncols); R2v.extend(nvals); r2 += 1
        inrm_t = 1.0 / math.sqrt(2.0 + 2.0 * sr * sr)
        cols = [6 * i, 6 * i + 1, 6 * i + 2, 6 * i + 3, 6 * i + 4, 6 * i + 5,
                6 * j, 6 * j + 1, 6 * j + 2, 6 * j + 3, 6 * j + 4, 6 * j + 5]
        if not is_sliding[e]:
            for t in (t1, t2):
                nxt = np.cross(n, t)
                vals = [-t[0] * inrm_t, -t[1] * inrm_t, -t[2] * inrm_t,
                        -sr * nxt[0] * inrm_t, -sr * nxt[1] * inrm_t, -sr * nxt[2] * inrm_t,
                        t[0] * inrm_t, t[1] * inrm_t, t[2] * inrm_t,
                        -sr * nxt[0] * inrm_t, -sr * nxt[1] * inrm_t, -sr * nxt[2] * inrm_t]
                R1r.extend([r1] * 12); R1c.extend(cols); R1v.extend(vals); r1 += 1
                R2r.extend([r2] * 12); R2c.extend(cols); R2v.extend(vals); r2 += 1
                Qr.extend(cols); Qc.extend([qc] * 12); Qv.extend(vals); qc += 1
            Qr.extend(ncols); Qc.extend([qc] * 6); Qv.extend(nvals); qc += 1
        else:
            nxt2 = np.cross(n, t2)
            vals2 = [-t2[0] * inrm_t, -t2[1] * inrm_t, -t2[2] * inrm_t,
                     -sr * nxt2[0] * inrm_t, -sr * nxt2[1] * inrm_t, -sr * nxt2[2] * inrm_t,
                     t2[0] * inrm_t, t2[1] * inrm_t, t2[2] * inrm_t,
                     -sr * nxt2[0] * inrm_t, -sr * nxt2[1] * inrm_t, -sr * nxt2[2] * inrm_t]
            R2r.extend([r2] * 12); R2c.extend(cols); R2v.extend(vals2); r2 += 1
            Qr.extend(cols); Qc.extend([qc] * 12); Qv.extend(vals2); qc += 1
            fv = n + mu * t1
            tau1 = mu * sr * np.cross(n, t1)
            inrm_q = 1.0 / math.sqrt(2.0 * float(np.dot(fv, fv)) + 2.0 * float(np.dot(tau1, tau1)))
            vals1 = [-fv[0] * inrm_q, -fv[1] * inrm_q, -fv[2] * inrm_q,
                     -tau1[0] * inrm_q, -tau1[1] * inrm_q, -tau1[2] * inrm_q,
                     fv[0] * inrm_q, fv[1] * inrm_q, fv[2] * inrm_q,
                     -tau1[0] * inrm_q, -tau1[1] * inrm_q, -tau1[2] * inrm_q]
            Qr.extend(cols); Qc.extend([qc] * 12); Qv.extend(vals1); qc += 1
    return (sparse.csr_matrix((R1v, (R1r, R1c)), shape=(r1, 6 * N)),
            sparse.csr_matrix((R2v, (R2r, R2c)), shape=(r2, 6 * N)),
            sparse.csr_matrix((Qv, (Qr, Qc)), shape=(6 * N, qc)))


def analyze_constraint_svd(R, pos, rad, edges, box_L, gamma_shift, dim, find_clusters=True, tol=1e-7):
    """Exact rank, N_ss, N_floppy, and infinitesimal rigid-cluster decomposition.

    For large matrices (D >= 240), uses fast LAPACK subset eigensolver (dsyevr) on
    the normal matrix A = R^T R to extract the exact null space V_0, with automatic
    gap check and fallback to full dense SVD if any borderline singular value occurs.
    """
    from scipy import linalg as sp_linalg
    M, D = R.shape
    df = 3 if dim == 2 else 6
    N = D // df
    if N == 0 or M == 0:
        return {'rank': 0, 'M': M, 'N_ss': 0, 'N_floppy': D, 'C_ind': 0.0, 'clusters': []}

    V0 = None
    rank = None
    if D >= 240:
        A = (R.T @ R).toarray()
        # Because every row of R has unit Euclidean norm, ||R||_2^2 ~ O(10).
        # Query eigenvalues <= 1e-9 (sigma <= 3.16e-5); zero modes have lambda < 1e-11.
        if find_clusters:
            w, v = sp_linalg.eigh(A, driver='evr', subset_by_value=(-1.0, 1e-9), check_finite=False)
        else:
            w = sp_linalg.eigh(A, driver='evr', subset_by_value=(-1.0, 1e-9), eigvals_only=True, check_finite=False)
            v = None
        n_zero = int(np.sum(w < 1e-11))
        n_border = int(np.sum((w >= 1e-11) & (w <= 1e-9)))
        if n_border == 0:
            rank = D - n_zero
            if find_clusters and v is not None:
                V0 = v[:, :n_zero].T

    if rank is None:
        Rd = R.toarray()
        if find_clusters:
            _, svals, Vt = np.linalg.svd(Rd, full_matrices=(M < D))
        else:
            svals = np.linalg.svd(Rd, compute_uv=False)
            Vt = None
        smax = svals[0] if len(svals) else 0.0
        cutoff = max(tol, 1e4 * max(M, D) * np.finfo(np.float64).eps) * smax
        rank = int(np.sum(svals > cutoff))
        if find_clusters and Vt is not None:
            V0 = Vt[rank:]

    N_ss = M - rank
    N_floppy = D - rank
    out = {'rank': rank, 'M': M, 'N_ss': N_ss, 'N_floppy': N_floppy, 'C_ind': 2.0 * rank / N, 'clusters': []}
    if find_clusters and (N_floppy == 0 or V0 is not None):
        L = np.full(dim, float(box_L)) if np.ndim(box_L) == 0 else np.asarray(box_L, dtype=np.float64)
        adj = [[] for _ in range(N)]
        for i, j in edges:
            i, j = int(i), int(j)
            dr = le_disp(pos[i], pos[j], L, gamma_shift, dim)
            if N_floppy == 0:
                locked = True
            elif dim == 2:
                omi = V0[:, 3 * i + 2] / rad[i]
                omj = V0[:, 3 * j + 2] / rad[j]
                dux = V0[:, 3 * j] - V0[:, 3 * i] - omi * (-dr[1])
                duy = V0[:, 3 * j + 1] - V0[:, 3 * i + 1] - omi * dr[0]
                dom = (omj - omi) * 0.5 * (rad[i] + rad[j])
                locked = float(np.max(dux**2 + duy**2 + dom**2)) < 1e-10
            else:
                omi = V0[:, 6 * i + 3:6 * i + 6] / rad[i]
                omj = V0[:, 6 * j + 3:6 * j + 6] / rad[j]
                du = V0[:, 6 * j:6 * j + 3] - V0[:, 6 * i:6 * i + 3] - np.cross(omi, dr)
                dom = (omj - omi) * 0.5 * (rad[i] + rad[j])
                locked = float(np.max(np.sum(du**2, axis=1) + np.sum(dom**2, axis=1))) < 1e-10
            if locked:
                adj[i].append(j)
                adj[j].append(i)
        vis = np.zeros(N, dtype=bool)
        min_sz = 3 if dim == 2 else 4
        for s in range(N):
            if vis[s] or not adj[s]:
                continue
            comp = set()
            q = deque([s]); vis[s] = True
            while q:
                u = q.popleft(); comp.add(u)
                for v in adj[u]:
                    if not vis[v]:
                        vis[v] = True; q.append(v)
            if len(comp) >= min_sz:
                out['clusters'].append(comp)
    return out


# =============================================================================
# 5. Bond-Orientational Order Parameters (Crystallization Check for Mono)
# =============================================================================

def order_psi6_2d(pos, rad, L, gamma_shift):
    """Mean local hexatic order <|psi_6|> using nearest-shell cutoff 1.35*(a_i+a_j)."""
    N = len(pos)
    dx = pos[None, :, 0] - pos[:, None, 0]
    dy = pos[None, :, 1] - pos[:, None, 1]
    sy = np.round(dy / L[1])
    dy -= sy * L[1]
    dx -= sy * (gamma_shift * L[1])
    dx -= L[0] * np.round(dx / L[0])
    d = np.sqrt(dx * dx + dy * dy)
    rc = 1.35 * (rad[:, None] + rad[None, :])
    nb = (d > 1e-10) & (d < rc)
    ang = np.arctan2(dy, dx)
    exp6 = np.exp(6j * ang) * nb
    cnt = np.sum(nb, axis=1)
    psi = np.zeros(N, dtype=np.complex128)
    m = cnt > 0
    psi[m] = np.sum(exp6[m], axis=1) / cnt[m]
    return float(np.mean(np.abs(psi))), float(np.abs(np.mean(psi)))


def order_Q6_3d(pos, rad, L, gamma_shift):
    """Global Steinhardt bond-orientational order Q_6 (FCC=0.575, random~0.01-0.05)."""
    from scipy.special import sph_harm_y
    N = len(pos)
    dx = pos[None, :, 0] - pos[:, None, 0]
    dy = pos[None, :, 1] - pos[:, None, 1]
    dz = pos[None, :, 2] - pos[:, None, 2]
    sy = np.round(dy / L[1])
    dy -= sy * L[1]
    dx -= sy * (gamma_shift * L[1])
    dx -= L[0] * np.round(dx / L[0])
    dz -= L[2] * np.round(dz / L[2])
    d = np.sqrt(dx * dx + dy * dy + dz * dz)
    rc = 1.30 * (rad[:, None] + rad[None, :])
    i_idx, j_idx = np.nonzero((d > 1e-10) & (d < rc))
    if len(i_idx) == 0:
        return 0.0
    dist = d[i_idx, j_idx]
    theta = np.arccos(np.clip(dz[i_idx, j_idx] / dist, -1.0, 1.0))
    phi_a = np.arctan2(dy[i_idx, j_idx], dx[i_idx, j_idx])
    q6m_sq = 0.0
    for m in range(-6, 7):
        y = sph_harm_y(6, m, theta, phi_a)
        q6m_sq += abs(np.mean(y)) ** 2
    return float(math.sqrt(4.0 * math.pi / 13.0 * q6m_sq))


# =============================================================================
# 6. Size Distribution Generators & Moments
# =============================================================================

def make_radii_2d(dist_name, N, seed=0):
    rng = np.random.default_rng(seed)
    if dist_name == 'mono_exact':
        rad = np.ones(N, dtype=np.float64)
    elif dist_name == 'mono':
        rad = rng.uniform(0.95, 1.05, N)
    elif dist_name == 'bidi_1.4':
        r = 1.4
        alpha_n = 1.0 / (r * r)
        NL = int(round(N * alpha_n / (1.0 + alpha_n)))
        rad = np.concatenate([np.ones(N - NL), np.full(NL, r)])
    elif dist_name.startswith('bidi_'):
        parts = dist_name.split('_')
        delta = float(parts[1])
        fs = float(parts[2].replace('fs', '')) / 100.0
        ratio_n = (fs / (1.0 - fs)) * (delta ** 2)
        NL = max(12, int(round(N / (1.0 + ratio_n))))
        rad = np.concatenate([np.ones(N - NL), np.full(NL, delta)])
    elif dist_name.startswith('pl_'):
        parts = dist_name.split('_')
        lam = float(parts[1].replace('lam', ''))
        alpha_cvf = float(parts[2].replace('a', ''))
        beta = 3.0 - alpha_cvf
        u = rng.uniform(0.0, 1.0, N)
        p = 1.0 - beta
        rad = (1.0 + u * (lam ** p - 1.0)) ** (1.0 / p)
    elif dist_name.startswith('lognorm_'):
        pdi = float(dist_name.split('_')[1])
        sig_ln = math.sqrt(math.log(1.0 + pdi * pdi))
        lo, hi = math.exp(-1.5 * sig_ln), math.exp(2.0 * sig_ln)
        hi = min(hi, 8.0 * lo)
        out = []
        while len(out) < N:
            draws = np.exp(rng.normal(0.0, sig_ln, size=2 * N))
            out.extend(draws[(draws >= lo) & (draws <= hi)].tolist())
        rad = np.array(out[:N], dtype=np.float64)
    else:
        raise ValueError(f"Unknown 2D dist: {dist_name}")
    return rad * (1.15 / math.sqrt(float(np.mean(rad ** 2))))


def make_radii_3d(dist_name, N, seed=0):
    rng = np.random.default_rng(seed)
    if dist_name == 'mono_exact':
        rad = np.ones(N, dtype=np.float64)
    elif dist_name == 'mono':
        rad = rng.uniform(0.95, 1.05, N)
    elif dist_name == 'bidi_1.4':
        r = 1.4
        alpha_n = 1.0 / (r ** 3)
        NL = int(round(N * alpha_n / (1.0 + alpha_n)))
        rad = np.concatenate([np.ones(N - NL), np.full(NL, r)])
    elif dist_name.startswith('bidi_'):
        parts = dist_name.split('_')
        delta = float(parts[1])
        fs = float(parts[2].replace('fs', '')) / 100.0
        ratio_n = (fs / (1.0 - fs)) * (delta ** 3)
        NL = max(12, int(round(N / (1.0 + ratio_n))))
        rad = np.concatenate([np.ones(N - NL), np.full(NL, delta)])
    elif dist_name.startswith('pl_'):
        parts = dist_name.split('_')
        lam = float(parts[1].replace('lam', ''))
        alpha_cvf = float(parts[2].replace('a', ''))
        beta = 4.0 - alpha_cvf
        u = rng.uniform(0.0, 1.0, N)
        p = 1.0 - beta
        rad = (1.0 + u * (lam ** p - 1.0)) ** (1.0 / p)
    elif dist_name.startswith('lognorm_'):
        pdi = float(dist_name.split('_')[1])
        sig_ln = math.sqrt(math.log(1.0 + pdi * pdi))
        lo, hi = math.exp(-1.5 * sig_ln), math.exp(1.8 * sig_ln)
        hi = min(hi, 5.0 * lo)
        out = []
        while len(out) < N:
            draws = np.exp(rng.normal(0.0, sig_ln, size=2 * N))
            out.extend(draws[(draws >= lo) & (draws <= hi)].tolist())
        rad = np.array(out[:N], dtype=np.float64)
    else:
        raise ValueError(f"Unknown 3D dist: {dist_name}")
    return rad * (1.15 / (float(np.mean(rad ** 3)) ** (1.0 / 3.0)))


def dist_stats(rad, dim):
    """Return lambda, PDI, skewness, and d-dimensional Sauter mean radius."""
    m1 = float(np.mean(rad))
    sd = float(np.std(rad))
    pdi = sd / m1
    skew = float(np.mean(((rad - m1) / sd) ** 3)) if sd > 1e-12 else 0.0
    a_saut = float(np.mean(rad ** dim) / np.mean(rad ** (dim - 1)))
    lam = float(np.max(rad) / np.min(rad))
    return {'lam': lam, 'pdi': pdi, 'skew': skew, 'a_sauter': a_saut}


# =============================================================================
# 7. Snapshot Analyzers (2D & 3D)
# =============================================================================

def analyze_snapshot_2d(pos, rad, L, gamma_shift, mu, contacts, do_svd=True):
    """Full 2D rigidity & backbone snapshot analysis.

    Returns both iteratively pruned z>=2 backbone metrics AND (3,3) pebble-game
    spanning rigid-cluster metrics, plus exact decomposition of V_bb \\ R.
    """
    ci, cj, csl, cfn, cft = contacts
    N = len(rad)
    edges = np.column_stack((ci, cj)) if len(ci) else np.zeros((0, 2), dtype=np.int64)
    slid = csl.astype(bool)
    areas = np.pi * (rad ** 2)
    tot_area = float(np.sum(areas))
    a_saut = float(np.mean(rad ** 2) / np.mean(rad))

    m_z2, e_z2 = iterative_prune_z(N, edges, z_min=2)
    N_z2 = int(np.sum(m_z2))
    E_z2 = int(np.sum(e_z2))
    Z_z2 = 2.0 * E_z2 / max(N_z2, 1)
    nm_z2 = float(np.sum(slid[e_z2])) / max(N_z2, 1)
    Zc_z2 = Z_z2 - nm_z2
    f_bb = N_z2 / N
    v_bb = float(np.sum(areas[m_z2]) / tot_area)

    # Size-resolved sliding fractions on z>=2 backbone
    a_mid = math.sqrt(float(np.min(rad) * np.max(rad)))
    is_sm = rad <= a_mid * 1.0001
    u_e, v_e, sl_e = edges[e_z2, 0], edges[e_z2, 1], slid[e_z2]
    mSS = is_sm[u_e] & is_sm[v_e]
    mLL = (~is_sm[u_e]) & (~is_sm[v_e])
    mLS = ~(mSS | mLL)
    fmSS = float(np.mean(sl_e[mSS])) if np.any(mSS) else np.nan
    fmLS = float(np.mean(sl_e[mLS])) if np.any(mLS) else np.nan
    fmLL = float(np.mean(sl_e[mLL])) if np.any(mLL) else np.nan

    # Size-resolved backbone membership (sub-Sauter vs super-Sauter)
    large_mask = rad >= a_saut * 0.9999
    sub_mask = rad < 0.65 * a_saut
    p_bb_large = float(np.mean(m_z2[large_mask])) if np.any(large_mask) else np.nan
    p_bb_sub = float(np.mean(m_z2[sub_mask])) if np.any(sub_mask) else np.nan

    # (3,3) Pebble Game on ALL contacts (equivalent to on z>=2 for rigid clusters of size >= 3)
    pg = PebbleGame33(N)
    for (u, v), s_flag in zip(edges, slid):
        pg.add_edge(int(u), int(v), mult=1 if s_flag else 2)
    cls = pg.rigid_clusters(edges)

    # Track ALL rigid particles (for f_rig) AND largest spanning rigid cluster R
    all_rig = set()
    best_sp = None
    sp2 = False
    for cl in cls:
        all_rig |= cl
        s2, _ = check_spanning_le(cl, edges, pos, L, gamma_shift, 2)
        if s2 and (best_sp is None or len(cl) > len(best_sp)):
            sp2 = True
            best_sp = cl

    # Interior rigid fraction (Santra/Singh definition: no contact to non-rigid particle)
    f_rig_all = len(all_rig) / N
    if best_sp is not None:
        cm = np.zeros(N, dtype=bool); cm[list(best_sp)] = True
        ecl = cm[edges[:, 0]] & cm[edges[:, 1]]
        N_rig = len(best_sp)
        E_rig = int(np.sum(ecl))
        nm_rig = float(np.sum(slid[ecl])) / N_rig
        Zc_rig = (2.0 * E_rig) / N_rig - nm_rig
        f_rig_in_bb = float(np.sum(cm & m_z2)) / max(N_z2, 1)
        # Decompose non-rigid complement F = V_bb \ R
        comp_mask = m_z2 & (~cm)
        N_comp = int(np.sum(comp_mask))
        f_nonrig_in_bb = N_comp / max(N_z2, 1)
        # Fraction of non-rigid backbone particles that are sub-Sauter (a < 0.65 * a_saut)
        sub_saut = rad < 0.65 * a_saut
        f_comp_subsaut = float(np.sum(comp_mask & sub_saut)) / max(N_comp, 1) if N_comp > 0 else np.nan
        # Mean coordination of non-rigid complement edges (edges incident to F inside G_bb)
        e_comp_inc = e_z2 & (comp_mask[edges[:, 0]] | comp_mask[edges[:, 1]])
        Zc_nonrig_eff = ((2.0 * int(np.sum(e_comp_inc)) - int(np.sum(slid[e_comp_inc]))) / N_comp
                         if N_comp > 0 else np.nan)
    else:
        N_rig = 0
        Zc_rig = np.nan
        f_rig_in_bb = 0.0
        f_nonrig_in_bb = 1.0 if N_z2 > 0 else np.nan
        f_comp_subsaut = np.nan
        Zc_nonrig_eff = np.nan

    # SVD exact rank, N_floppy, N_ss on z>=2 backbone
    Ci_2 = fl_2 = ss_2 = np.nan
    if do_svd and N_z2 >= 4:
        bb = np.where(m_z2)[0]
        imap = np.full(N, -1, dtype=np.int64); imap[bb] = np.arange(N_z2)
        se = np.column_stack((imap[edges[e_z2, 0]], imap[edges[e_z2, 1]]))
        Rbb, _ = build_constraint_matrices_2d(pos[bb], rad[bb], se, slid[e_z2],
                                              np.sign(cft[e_z2]), mu, L, gamma_shift)
        res = analyze_constraint_svd(Rbb, pos[bb], rad[bb], se, L, gamma_shift, 2, find_clusters=False)
        Ci_2 = res['C_ind'] / 2.0
        fl_2 = res['N_floppy'] / N_z2
        ss_2 = res['N_ss'] / N_z2

    return {
        'N_bb': float(N_z2), 'N_rig': float(N_rig),
        'Z_z2': Z_z2, 'nm_z2': nm_z2, 'Zc_z2': Zc_z2,
        'Ci_2': Ci_2, 'fl_2': fl_2, 'ss_2': ss_2,
        'Zc_rig': Zc_rig, 'sp2': float(sp2),
        'f_rig_all': f_rig_all, 'f_rig_in_bb': f_rig_in_bb,
        'f_nonrig_in_bb': f_nonrig_in_bb, 'f_comp_subsaut': f_comp_subsaut,
        'Zc_nonrig_eff': Zc_nonrig_eff,
        'f_bb': f_bb, 'v_bb': v_bb, 'p_bb_large': p_bb_large, 'p_bb_sub': p_bb_sub,
        'fmSS': fmSS, 'fmLS': fmLS, 'fmLL': fmLL,
    }


def analyze_snapshot_3d(pos, rad, L, gamma_shift, mu, contacts, do_svd=True, check_qeq=False):
    """Full 3D rigidity, hinge-bridge, and backbone snapshot analysis."""
    ci, cj, csl, cfn, cft = contacts
    N = len(rad)
    edges = np.column_stack((ci, cj)) if len(ci) else np.zeros((0, 2), dtype=np.int64)
    slid = csl.astype(bool)
    vols = (4.0 / 3.0) * np.pi * (rad ** 3)
    tot_vol = float(np.sum(vols))
    a_saut = float(np.mean(rad ** 3) / np.mean(rad ** 2))

    m_z2, e_z2 = iterative_prune_z(N, edges, z_min=2)
    N_z2 = int(np.sum(m_z2))
    E_z2 = int(np.sum(e_z2))
    Z_z2 = 2.0 * E_z2 / max(N_z2, 1)
    nm_z2 = float(np.sum(slid[e_z2])) / max(N_z2, 1)
    Zc1 = Z_z2 - (2.0 / 3.0) * nm_z2
    Zc2 = Z_z2 - (4.0 / 3.0) * nm_z2
    f_bb = N_z2 / N
    v_bb = float(np.sum(vols[m_z2]) / tot_vol)

    # Size-resolved sliding fractions on z>=2 backbone
    a_mid = math.sqrt(float(np.min(rad) * np.max(rad)))
    is_sm = rad <= a_mid * 1.0001
    u_e, v_e, sl_e = edges[e_z2, 0], edges[e_z2, 1], slid[e_z2]
    mSS = is_sm[u_e] & is_sm[v_e]
    mLL = (~is_sm[u_e]) & (~is_sm[v_e])
    mLS = ~(mSS | mLL)
    fmSS = float(np.mean(sl_e[mSS])) if np.any(mSS) else np.nan
    fmLS = float(np.mean(sl_e[mLS])) if np.any(mLS) else np.nan
    fmLL = float(np.mean(sl_e[mLL])) if np.any(mLL) else np.nan

    # Hinge topology & sub-Sauter hinge origin
    htop = analyze_hinge_topology(N, edges, slid, m_z2, e_z2)
    deg = np.zeros(N, dtype=np.int64)
    sl_deg = np.zeros(N, dtype=np.int64)
    adj = [[] for _ in range(N)]
    for u, v, sfl in zip(edges[e_z2, 0], edges[e_z2, 1], slid[e_z2]):
        u, v = int(u), int(v)
        deg[u] += 1; deg[v] += 1
        adj[u].append(v); adj[v].append(u)
        if sfl:
            sl_deg[u] += 1; sl_deg[v] += 1
    large_mask = rad >= a_saut * 0.9999
    sub_mask = rad < 0.65 * a_saut
    n_large_bb = int(np.sum(m_z2 & large_mask))
    p_z2_large = float(np.sum(m_z2 & large_mask & (deg == 2))) / max(n_large_bb, 1) if n_large_bb > 0 else np.nan
    p_bb_large = float(np.mean(m_z2[large_mask])) if np.any(large_mask) else np.nan
    p_z3_large = float(np.mean(m_z2[large_mask] & (deg[large_mask] >= 3))) if np.any(large_mask) else np.nan
    p_bb_sub = float(np.mean(m_z2[sub_mask])) if np.any(sub_mask) else np.nan
    p_z3_sub = float(np.mean(m_z2[sub_mask] & (deg[sub_mask] >= 3))) if np.any(sub_mask) else np.nan
    # Fraction of all z=2 hinges that are sub-Sauter (a < a_saut)
    n_z2_tot = int(np.sum(m_z2 & (deg == 2)))
    frac_hinges_below_saut = float(np.sum(m_z2 & (deg == 2) & (~large_mask))) / max(n_z2_tot, 1) if n_z2_tot > 0 else np.nan

    CiCC = CiIso = ssCC = flCC = Z1Rg = br = np.nan
    spC = False
    spIso = False
    N_rig = 0
    if do_svd and N_z2 >= 6:
        bb = np.where(m_z2)[0]
        imap = np.full(N, -1, dtype=np.int64); imap[bb] = np.arange(N_z2)
        se = np.column_stack((imap[edges[e_z2, 0]], imap[edges[e_z2, 1]]))
        ft = cft[e_z2]
        ftu = ft / np.maximum(np.linalg.norm(ft, axis=1, keepdims=True), 1e-15)
        Riso, Rcc, Qeq = build_constraint_matrices_3d(pos[bb], rad[bb], se, slid[e_z2], ftu, mu, L, gamma_shift)
        rcc = analyze_constraint_svd(Rcc, pos[bb], rad[bb], se, L, gamma_shift, 3, find_clusters=True)
        CiCC = rcc['C_ind'] / 3.0
        ssCC = (2.0 / 3.0) * rcc['N_ss'] / N_z2
        flCC = (2.0 / 3.0) * rcc['N_floppy'] / N_z2
        if check_qeq:
            rq = analyze_constraint_svd(Qeq.T, pos[bb], rad[bb], se, L, gamma_shift, 3, find_clusters=False)
            assert rcc['rank'] == rq['rank'], f"3D rank(Q_eq)={rq['rank']} != rank(R_cc)={rcc['rank']}"
        # Also compute isotropic-slip rank & spanning
        riso = analyze_constraint_svd(Riso, pos[bb], rad[bb], se, L, gamma_shift, 3, find_clusters=True)
        CiIso = riso['C_ind'] / 3.0
        for cl in riso['clusters']:
            s3i, _ = check_spanning_le(cl, se, pos[bb], L, gamma_shift, 3)
            if s3i:
                spIso = True
                break
        best = None
        for cl in rcc['clusters']:
            s3, _ = check_spanning_le(cl, se, pos[bb], L, gamma_shift, 3)
            if s3 and (best is None or len(cl) > len(best)):
                best = cl
        if best is not None:
            spC = True
            N_rig = len(best)
            cm = np.zeros(N_z2, dtype=bool); cm[list(best)] = True
            ecl = cm[se[:, 0]] & cm[se[:, 1]]
            Z1Rg = (2.0 * int(np.sum(ecl)) - (2.0 / 3.0) * int(np.sum(slid[e_z2][ecl]))) / len(best)
            rig_full = set(int(bb[u]) for u in best)
            n_br = sum(1 for u in range(N)
                       if m_z2[u] and deg[u] == 2 and sl_deg[u] == 0 and (u not in rig_full)
                       and (adj[u][0] in rig_full) and (adj[u][1] in rig_full))
            br = n_br / len(rig_full)

    return {
        'N_bb': float(N_z2), 'N_rig': float(N_rig),
        'Z_z2': Z_z2, 'nm_z2': nm_z2, 'Zc1': Zc1, 'Zc2': Zc2,
        'CiCC': CiCC, 'CiIso': CiIso, 'ssCC': ssCC, 'flCC': flCC,
        'fh2': htop['f_hinge'], 'fh2_stick': htop['f_hinge_stick'],
        'fh2_slid': htop['f_hinge_slid'], 'fh2_chain': htop['f_hinge_chain'],
        'p_z2_large': p_z2_large, 'p_bb_large': p_bb_large, 'p_z3_large': p_z3_large,
        'p_bb_sub': p_bb_sub, 'p_z3_sub': p_z3_sub, 'frac_hinges_below_saut': frac_hinges_below_saut,
        'Z1Rg': Z1Rg, 'br': br, 'spC': float(spC), 'spIso': float(spIso),
        'f_bb': f_bb, 'v_bb': v_bb,
        'fmSS': fmSS, 'fmLS': fmLS, 'fmLL': fmLL,
    }
