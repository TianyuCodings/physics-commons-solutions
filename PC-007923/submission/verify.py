#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-007923 (PC-7923):
"Isostatic contact criteria in broadly polydisperse shear-thickening suspensions"

Dependencies: Python 3 standard library, numpy, and scipy ONLY (no numba, no network).
Runtime: ~40-75 seconds.

Verifies four independent pillars LIVE:
  Suite 1: Exact algebraic Maxwell-Calladine identities, rigid-body null-space invariance,
           2D-vs-3D z_i=2 contact dichotomy, 3D hinge-bridged rigid-cluster theorem
           (Z_bb < 4 and Z_S < 4 with N_ss = 0!), 2-sphere hinge chain, 2D (3,3) pebble
           game <-> SVD equivalence, and unequal-sphere Lorentz hydrodynamic reciprocity.
  Suite 2: Live pure-NumPy/SciPy Backward-Euler 2D LF-DEM simulations (bidi_1.4 vs
           bidi_4_fs15 vs pl_lam6_a0.5 at mu=0.5): verifies tangential stability, universal
           spanning rigid cluster Z_corr,rig, near-jamming C_ind/2 -> 3 and Z_corr,bb,
           and live 2D Sauter surface-area law prediction of f_bb & phi_bb/phi.
  Suite 3: Live pure-NumPy/SciPy Backward-Euler 3D LF-DEM simulations (bidi_1.4 vs
           bidi_3_fs25 at mu=100 and mu=0.5): verifies rank(Q_eq) == rank(R_cc), massive
           3D z_i=2 hinge proliferation in broad polydispersity, breakdown of size-
           independence in 3D (Z_bb < 4 even at mu=100!), hinge-corrected collapse
           C_ind/3 + (2/3)*f_hinge -> 4, external bridging hinges N_h^bridge > 0, and
           live 3D Sauter surface-area law prediction.
  Suite 4: Exact zero-polydisperse-fit analytical verification of the unified d-dimensional
           Sauter surface-area law, exact 2D Lu-Torquato Scaled Particle Theory, Chebyshev
           solid-share bound, and 3D C_ind vs f_hinge scaling across all 22 benchmark
           size distributions from the 242-run production LF-DEM dataset.
"""
import os
os.environ.setdefault('OMP_NUM_THREADS', '1')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('MKL_NUM_THREADS', '1')

import math
import sys
import time
from collections import deque
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy import linalg, sparse
from scipy.optimize import brentq


# =============================================================================
# 1. Exact Pruning, (3,3) Pebble Game, Lees-Edwards Wrapping, & Rigidity SVD
# =============================================================================

def le_disp(pi, pj, L, gamma_shift, dim):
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


def iterative_prune_z(N, edges, z_min=2):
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


class PebbleGame33:
    """Exact Jacobs-Hendrickson / Lee-Streinu (3,3) multigraph pebble game for 2D disks."""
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


def check_spanning_le(cl, edges, pos, L, gamma_shift, dim):
    """Exact Lees-Edwards periodic-torus wrapping rank test."""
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


def build_constraint_matrices_2d(pos, rad, edges, is_sliding, ft_dir, mu, box_L, gamma_shift):
    N = len(pos)
    edges = np.asarray(edges, dtype=np.int64).reshape(-1, 2)
    is_sliding = np.asarray(is_sliding, dtype=bool).reshape(-1)
    L = np.full(2, float(box_L)) if np.ndim(box_L) == 0 else np.asarray(box_L, dtype=np.float64)
    Rr, Rc, Rv, Qr, Qc, Qv = [], [], [], [], [], []
    ri = qc = 0
    for e, (i, j) in enumerate(edges):
        i, j = int(i), int(j)
        dr = le_disp(pos[i], pos[j], L, gamma_shift, 2)
        dist = float(np.linalg.norm(dr))
        if dist < 1e-14:
            continue
        n = dr / dist
        t = np.array([-n[1], n[0]])
        sr = dist / (rad[i] + rad[j])
        inrm_n = 1.0 / math.sqrt(2.0)
        Rr.extend([ri] * 4)
        Rc.extend([3 * i, 3 * i + 1, 3 * j, 3 * j + 1])
        Rv.extend([-n[0] * inrm_n, -n[1] * inrm_n, n[0] * inrm_n, n[1] * inrm_n])
        ri += 1
        if not is_sliding[e]:
            inrm_t = 1.0 / math.sqrt(2.0 + 2.0 * sr * sr)
            cols = [3 * i, 3 * i + 1, 3 * i + 2, 3 * j, 3 * j + 1, 3 * j + 2]
            vals = [-t[0] * inrm_t, -t[1] * inrm_t, -sr * inrm_t, t[0] * inrm_t, t[1] * inrm_t, -sr * inrm_t]
            Rr.extend([ri] * 6); Rc.extend(cols); Rv.extend(vals); ri += 1
            Qr.extend([3 * i, 3 * i + 1, 3 * j, 3 * j + 1]); Qc.extend([qc] * 4)
            Qv.extend([-n[0] * inrm_n, -n[1] * inrm_n, n[0] * inrm_n, n[1] * inrm_n]); qc += 1
            Qr.extend(cols); Qc.extend([qc] * 6); Qv.extend(vals); qc += 1
        else:
            st = float(ft_dir[e]) if ft_dir is not None else 1.0
            fv = n + mu * st * t
            ts = mu * st * sr
            inrm_q = 1.0 / math.sqrt(2.0 * (fv[0]**2 + fv[1]**2) + 2.0 * ts**2)
            cols = [3 * i, 3 * i + 1, 3 * i + 2, 3 * j, 3 * j + 1, 3 * j + 2]
            Qr.extend(cols); Qc.extend([qc] * 6)
            Qv.extend([-fv[0] * inrm_q, -fv[1] * inrm_q, -ts * inrm_q,
                       fv[0] * inrm_q, fv[1] * inrm_q, -ts * inrm_q])
            qc += 1
    return (sparse.csr_matrix((Rv, (Rr, Rc)), shape=(ri, 3 * N)),
            sparse.csr_matrix((Qv, (Qr, Qc)), shape=(3 * N, qc)))


def build_constraint_matrices_3d(pos, rad, edges, is_sliding, ft_unit, mu, box_L, gamma_shift):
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
        if is_sliding[e] and ft_unit is not None:
            tp = ft_unit[e] - np.dot(ft_unit[e], n) * n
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
    M, D = R.shape
    df = 3 if dim == 2 else 6
    N = D // df
    if N == 0 or M == 0:
        return {'rank': 0, 'M': M, 'N_ss': 0, 'N_floppy': D, 'C_ind': 0.0, 'clusters': []}
    Rd = R.toarray()
    if find_clusters:
        _, svals, Vt = np.linalg.svd(Rd, full_matrices=(M < D))
    else:
        svals = np.linalg.svd(Rd, compute_uv=False)
        Vt = None
    smax = svals[0] if len(svals) else 0.0
    cutoff = max(tol, 1e4 * max(M, D) * np.finfo(np.float64).eps) * smax
    rank = int(np.sum(svals > cutoff))
    N_ss = M - rank
    N_floppy = D - rank
    out = {'rank': rank, 'M': M, 'N_ss': N_ss, 'N_floppy': N_floppy, 'C_ind': 2.0 * rank / N, 'clusters': []}
    if find_clusters and Vt is not None:
        V0 = Vt[rank:]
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
# 2. Size Distribution Generators (Matching Exact Production Sweeps)
# =============================================================================

def make_radii_2d(dist_name, N, seed=0):
    rng = np.random.default_rng(seed)
    if dist_name == 'mono':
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
        raise ValueError(dist_name)
    return rad * (1.15 / math.sqrt(float(np.mean(rad ** 2))))


def make_radii_3d(dist_name, N, seed=0):
    rng = np.random.default_rng(seed)
    if dist_name == 'mono':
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
        raise ValueError(dist_name)
    return rad * (1.15 / (float(np.mean(rad ** 3)) ** (1.0 / 3.0)))


# =============================================================================
# 3. Pure-NumPy/SciPy Vectorized Backward-Euler LF-DEM Simulators (Cholesky)
# =============================================================================

def _find_pairs_le_vec(pos, rad, L, gamma_shift, h_cut, r_rep_cut, dim):
    dx = pos[None, :, 0] - pos[:, None, 0]
    dy = pos[None, :, 1] - pos[:, None, 1]
    sy = np.round(dy / L[1])
    dy -= sy * L[1]
    dx -= sy * (gamma_shift * L[1])
    dx -= L[0] * np.round(dx / L[0])
    d2 = dx * dx + dy * dy
    if dim == 3:
        dz = pos[None, :, 2] - pos[:, None, 2]
        dz -= L[2] * np.round(dz / L[2])
        d2 += dz * dz
    s = rad[:, None] + rad[None, :]
    rc = np.maximum(s * (1.0 + 0.5 * h_cut), s + r_rep_cut)
    mask = np.triu(d2 < rc * rc, k=1)
    pi, pj = np.nonzero(mask)
    if dim == 2:
        dr = np.column_stack((dx[pi, pj], dy[pi, pj]))
    else:
        dr = np.column_stack((dx[pi, pj], dy[pi, pj], dz[pi, pj]))
    return pi.astype(np.int64), pj.astype(np.int64), dr


def _relax_initial(pos, rad, L, dim, steps=450):
    for _ in range(steps):
        pi, pj, dr = _find_pairs_le_vec(pos, rad, L, 0.0, 0.02, 0.0, dim)
        if len(pi) == 0:
            break
        dist = np.linalg.norm(dr, axis=1)
        s = rad[pi] + rad[pj]
        ov = s - dist
        m = ov > 0.0
        if not np.any(m):
            break
        pi, pj, dr, dist, ov = pi[m], pj[m], dr[m], np.maximum(dist[m], 1e-6), ov[m]
        max_rel = float(np.max(ov / np.minimum(rad[pi], rad[pj])))
        fvec = (ov / dist)[:, None] * dr
        F = np.zeros_like(pos)
        for d in range(dim):
            np.add.at(F[:, d], pi, -fvec[:, d])
            np.add.at(F[:, d], pj, fvec[:, d])
        pos = (pos + 0.18 * F) % L[None, :]
        if max_rel < 2e-3:
            break
    return pos


class PureLFDEM2D:
    """Vectorized pure-NumPy/SciPy Backward-Euler 2D monolayer LF-DEM (LAPACK Cholesky)."""
    def __init__(self, rad, phi, mu=0.5, sigma_tilde=25.0, k_n=2000.0, k_t=1400.0,
                 F0=0.25, delta_lub=1e-3, h_lub_cut=0.35, seed=42):
        self.rad = np.asarray(rad, dtype=np.float64)
        self.N = len(rad)
        self.phi = float(phi)
        self.mu = float(mu)
        self.sigma_tilde = float(sigma_tilde)
        self.k_n = float(k_n)
        self.k_t = float(k_t)
        self.F0 = float(F0)
        self.lam_rep = 0.05 * float(np.min(self.rad))
        self.r_rep_cut = 6.0 * self.lam_rep
        self.delta_lub = float(delta_lub)
        self.h_lub_cut = float(h_lub_cut)
        self.Lz_mono = 2.0 * math.sqrt(float(np.mean(self.rad ** 2)))
        L = math.sqrt(float(np.sum(np.pi * self.rad ** 2)) / self.phi)
        self.L = np.array([L, L], dtype=np.float64)
        self.gamma = 0.0
        self.gamma_shift = 0.0
        rng = np.random.default_rng(seed)
        self.pos = _relax_initial(rng.uniform(0.0, L, size=(self.N, 2)), self.rad, self.L, 2)
        self.springs = {}
        self.last_contacts = None

    def step(self, dt):
        N = self.N
        pi, pj, dr = _find_pairs_le_vec(self.pos, self.rad, self.L, self.gamma_shift,
                                        self.h_lub_cut, self.r_rep_cut, 2)
        M = len(pi)
        dist = np.maximum(np.linalg.norm(dr, axis=1), 1e-12)
        nx = dr[:, 0] / dist; ny = dr[:, 1] / dist
        tx = -ny; ty = nx
        ai = self.rad[pi]; aj = self.rad[pj]; s = ai + aj
        gap = dist - s; h = 2.0 * gap / s

        mlub = h < self.h_lub_cut
        XA = np.zeros(M); YA = np.zeros(M); bi = np.zeros(M); bj = np.zeros(M)
        YCii = np.zeros(M); YCjj = np.zeros(M); YCij = np.zeros(M)
        if np.any(mlub):
            he = np.maximum(h[mlub], 0.0)
            invh = np.maximum(1.0 / (he + self.delta_lub) - 1.0 / (self.h_lub_cut + self.delta_lub), 0.0)
            logh = np.maximum(np.log((self.h_lub_cut + self.delta_lub) / (he + self.delta_lub)), 0.0)
            a_i = ai[mlub]; a_j = aj[mlub]; s_l = s[mlub]
            lam = a_j / a_i; ip1 = 1.0 + lam
            XA[mlub] = (2.0 * a_i * lam * lam / (ip1 ** 3)) * invh
            YA[mlub] = ((4.0 * a_i / 15.0) * lam * (2.0 + lam + 2.0 * lam * lam) / (ip1 ** 3)) * logh
            bi[mlub] = ((2.0 * a_i * a_i / 15.0) * lam * (4.0 + lam) / (ip1 ** 2)) * logh
            bj[mlub] = ((2.0 * a_i * a_i / 15.0) * lam * lam * (4.0 * lam + 1.0) / (ip1 ** 2)) * logh
            YCii[mlub] = ((8.0 * a_i ** 3 / 15.0) * lam / ip1) * logh
            YCjj[mlub] = ((8.0 * a_j ** 3 / 15.0) / ip1) * logh
            YCij[mlub] = ((2.0 * s_l ** 3 / 15.0) * lam * lam / (ip1 ** 4)) * logh

        f_cr = np.zeros(3 * N, dtype=np.float64)
        sig_xy = 0.0
        mrep = (self.F0 > 0.0) & (gap < self.r_rep_cut)
        if np.any(mrep):
            ah = 2.0 * ai[mrep] * aj[mrep] / s[mrep]
            fr = self.F0 * ah * np.where(gap[mrep] >= 0.0, np.exp(-gap[mrep] / self.lam_rep), 1.0)
            fxr = -fr * nx[mrep]; fyr = -fr * ny[mrep]
            np.add.at(f_cr, 3 * pi[mrep], fxr); np.add.at(f_cr, 3 * pi[mrep] + 1, fyr)
            np.add.at(f_cr, 3 * pj[mrep], -fxr); np.add.at(f_cr, 3 * pj[mrep] + 1, -fyr)
            sig_xy += float(np.sum(0.5 * (dr[mrep, 0] * fyr + dr[mrep, 1] * fxr)))

        c_idx = np.nonzero(gap < 0.0)[0]
        nc = len(c_idx)
        c_xi = np.zeros(nc); c_fn = np.zeros(nc); c_ft = np.zeros(nc); c_slid = np.zeros(nc, dtype=np.uint8)
        if nc > 0:
            ci = pi[c_idx]; cj = pj[c_idx]
            c_fn = self.k_n * (-h[c_idx])
            kt_eff = 2.0 * self.k_t / s[c_idx]
            for k in range(nc):
                c_xi[k] = self.springs.get((int(ci[k]), int(cj[k])), 0.0)
            c_ft = kt_eff * c_xi
            ft_max = self.mu * c_fn
            sl = np.abs(c_ft) >= ft_max * (1.0 - 1e-10)
            c_slid[sl] = 1
            c_ft[sl] = np.sign(c_ft[sl]) * ft_max[sl]
            c_xi[sl] = c_ft[sl] / kt_eff[sl]
            fxc = -c_fn * nx[c_idx] + c_ft * tx[c_idx]
            fyc = -c_fn * ny[c_idx] + c_ft * ty[c_idx]
            np.add.at(f_cr, 3 * ci, fxc); np.add.at(f_cr, 3 * ci + 1, fyc)
            np.add.at(f_cr, 3 * cj, -fxc); np.add.at(f_cr, 3 * cj + 1, -fyc)
            np.add.at(f_cr, 3 * ci + 2, ai[c_idx] * c_ft)
            np.add.at(f_cr, 3 * cj + 2, aj[c_idx] * c_ft)
            sig_xy += float(np.sum(0.5 * (dr[c_idx, 0] * fyc + dr[c_idx, 1] * fxc)))

            stk = ~sl
            if np.any(stk):
                ps = c_idx[stk]
                dya = dt * kt_eff[stk]
                asi = ai[ps]; asj = aj[ps]
                YA[ps] += dya
                bi[ps] += asi * dya; bj[ps] += asj * dya
                YCii[ps] += asi * asi * dya; YCjj[ps] += asj * asj * dya; YCij[ps] += asi * asj * dya

        # Assemble dense 3N x 3N SPD matrix R directly & solve via LAPACK Cholesky
        R_mat = np.zeros((3 * N, 3 * N), dtype=np.float64)
        idx = np.arange(N)
        R_mat[3 * idx, 3 * idx] = self.rad
        R_mat[3 * idx + 1, 3 * idx + 1] = self.rad
        R_mat[3 * idx + 2, 3 * idx + 2] = (4.0 / 3.0) * (self.rad ** 3)

        act = (XA > 0.0) | (YA > 0.0)
        ia = pi[act]; ja = pj[act]
        nxa, nya = nx[act], ny[act]; txa, tya = tx[act], ty[act]
        xaa, yaa = XA[act], YA[act]; bia, bja = bi[act], bj[act]
        ycii, ycjj, ycij = YCii[act], YCjj[act], YCij[act]

        b_E = np.zeros(3 * N, dtype=np.float64)
        se_sum = 0.0
        if len(ia) > 0:
            axx = xaa * nxa * nxa + yaa * txa * txa
            axy = xaa * nxa * nya + yaa * txa * tya
            ayy = xaa * nya * nya + yaa * tya * tya
            bix, biy = bia * txa, bia * tya
            bjx, bjy = bja * txa, bja * tya
            i0, i1, i2 = 3 * ia, 3 * ia + 1, 3 * ia + 2
            j0, j1, j2 = 3 * ja, 3 * ja + 1, 3 * ja + 2

            np.add.at(R_mat, (i0, i0), axx); np.add.at(R_mat, (i1, i1), ayy); np.add.at(R_mat, (i2, i2), ycii)
            np.add.at(R_mat, (i0, i1), axy); np.add.at(R_mat, (i1, i0), axy)
            np.add.at(R_mat, (i0, i2), bix); np.add.at(R_mat, (i2, i0), bix)
            np.add.at(R_mat, (i1, i2), biy); np.add.at(R_mat, (i2, i1), biy)
            np.add.at(R_mat, (j0, j0), axx); np.add.at(R_mat, (j1, j1), ayy); np.add.at(R_mat, (j2, j2), ycjj)
            np.add.at(R_mat, (j0, j1), axy); np.add.at(R_mat, (j1, j0), axy)
            np.add.at(R_mat, (j0, j2), -bjx); np.add.at(R_mat, (j2, j0), -bjx)
            np.add.at(R_mat, (j1, j2), -bjy); np.add.at(R_mat, (j2, j1), -bjy)
            np.add.at(R_mat, (i0, j0), -axx); np.add.at(R_mat, (j0, i0), -axx)
            np.add.at(R_mat, (i0, j1), -axy); np.add.at(R_mat, (j1, i0), -axy)
            np.add.at(R_mat, (i0, j2), bjx);  np.add.at(R_mat, (j2, i0), bjx)
            np.add.at(R_mat, (i1, j0), -axy); np.add.at(R_mat, (j0, i1), -axy)
            np.add.at(R_mat, (i1, j1), -ayy); np.add.at(R_mat, (j1, i1), -ayy)
            np.add.at(R_mat, (i1, j2), bjy);  np.add.at(R_mat, (j2, i1), bjy)
            np.add.at(R_mat, (i2, j0), -bix); np.add.at(R_mat, (j0, i2), -bix)
            np.add.at(R_mat, (i2, j1), -biy); np.add.at(R_mat, (j1, i2), -biy)
            np.add.at(R_mat, (i2, j2), ycij); np.add.at(R_mat, (j2, i2), ycij)

            sa = s[act]
            un_aff = sa * nxa * nya
            ut_aff = 0.5 * sa * (nxa * nxa - nya * nya)
            fx = xaa * un_aff * nxa + yaa * ut_aff * txa
            fy = xaa * un_aff * nya + yaa * ut_aff * tya
            np.add.at(b_E, i0, fx); np.add.at(b_E, i1, fy)
            np.add.at(b_E, j0, -fx); np.add.at(b_E, j1, -fy)
            np.add.at(b_E, i2, bia * ut_aff); np.add.at(b_E, j2, bja * ut_aff)
            se_sum = float(np.sum(xaa * un_aff * un_aff + yaa * ut_aff * ut_aff))

        cfac = linalg.cho_factor(R_mat, check_finite=False)
        sol = linalg.cho_solve(cfac, np.column_stack((b_E, f_cr)), check_finite=False)
        u_E, u_CR = sol[:, 0], sol[:, 1]

        V_mono = self.L[0] * self.L[1] * self.Lz_mono
        pref = 6.0 * math.pi / V_mono
        eta_H = max(0.0, pref * (se_sum - float(np.dot(b_E, u_E))))
        sigma_cr = pref * sig_xy - pref * float(np.dot(b_E, u_CR))
        dot_gamma = (self.sigma_tilde - sigma_cr) / ((1.0 + 2.5 * self.phi) + eta_H)
        du = dot_gamma * u_E + u_CR

        new_springs = {}
        if nc > 0:
            ci = pi[c_idx]; cj = pj[c_idx]
            dy_le = dr[c_idx, 1]
            dux = (du[3 * cj] - du[3 * ci]) + dot_gamma * dy_le
            duy = du[3 * cj + 1] - du[3 * ci + 1]
            omi = du[3 * ci + 2] - 0.5 * dot_gamma
            omj = du[3 * cj + 2] - 0.5 * dot_gamma
            ut = tx[c_idx] * dux + ty[c_idx] * duy - (ai[c_idx] * omi + aj[c_idx] * omj)
            c_xi = c_xi + ut * dt
            kt_eff = 2.0 * self.k_t / s[c_idx]
            c_ft = kt_eff * c_xi
            ft_max = self.mu * c_fn
            c_slid = (np.abs(c_ft) >= ft_max).astype(np.uint8)
            sl = c_slid.astype(bool)
            c_ft[sl] = np.sign(c_ft[sl]) * ft_max[sl]
            c_xi[sl] = c_ft[sl] / kt_eff[sl]
            for k in range(nc):
                new_springs[(int(ci[k]), int(cj[k]))] = float(c_xi[k])
            self.last_contacts = (ci, cj, c_slid, c_fn, c_ft)
        else:
            self.last_contacts = (np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64),
                                  np.zeros(0, dtype=np.uint8), np.zeros(0), np.zeros(0))
        self.springs = new_springs

        dg = dot_gamma * dt
        self.gamma += dg
        self.gamma_shift = ((self.gamma_shift + dg + 0.5) % 1.0) - 0.5
        self.pos[:, 0] += (du[0::3] + dot_gamma * self.pos[:, 1]) * dt
        self.pos[:, 1] += du[1::3] * dt
        nyw = np.floor(self.pos[:, 1] / self.L[1])
        self.pos[:, 1] -= nyw * self.L[1]
        self.pos[:, 0] = (self.pos[:, 0] - nyw * (self.gamma_shift * self.L[1])) % self.L[0]
        return dot_gamma


class PureLFDEM3D:
    """Vectorized pure-NumPy/SciPy Backward-Euler 3D sphere LF-DEM (LAPACK Cholesky)."""
    def __init__(self, rad, phi, mu=0.5, sigma_tilde=25.0, k_n=2000.0, k_t=1400.0,
                 F0=0.10, delta_lub=1e-3, h_lub_cut=0.35, seed=42):
        self.rad = np.asarray(rad, dtype=np.float64)
        self.N = len(rad)
        self.phi = float(phi)
        self.mu = float(mu)
        self.sigma_tilde = float(sigma_tilde)
        self.k_n = float(k_n)
        self.k_t = float(k_t)
        self.F0 = float(F0)
        self.lam_rep = 0.05 * float(np.min(self.rad))
        self.r_rep_cut = 6.0 * self.lam_rep
        self.delta_lub = float(delta_lub)
        self.h_lub_cut = float(h_lub_cut)
        L = (float(np.sum((4.0 / 3.0) * np.pi * (self.rad ** 3))) / self.phi) ** (1.0 / 3.0)
        self.L = np.array([L, L, L], dtype=np.float64)
        self.gamma = 0.0
        self.gamma_shift = 0.0
        rng = np.random.default_rng(seed)
        self.pos = _relax_initial(rng.uniform(0.0, L, size=(self.N, 3)), self.rad, self.L, 3)
        self.springs = {}
        self.last_contacts = None

    def step(self, dt):
        N = self.N
        pi, pj, dr = _find_pairs_le_vec(self.pos, self.rad, self.L, self.gamma_shift,
                                        self.h_lub_cut, self.r_rep_cut, 3)
        M = len(pi)
        dist = np.maximum(np.linalg.norm(dr, axis=1), 1e-12)
        nvec = dr / dist[:, None]
        ai = self.rad[pi]; aj = self.rad[pj]; s = ai + aj
        gap = dist - s; h = 2.0 * gap / s

        mlub = h < self.h_lub_cut
        XA = np.zeros(M); YA = np.zeros(M); bi = np.zeros(M); bj = np.zeros(M)
        YCii = np.zeros(M); YCjj = np.zeros(M); YCij = np.zeros(M)
        if np.any(mlub):
            he = np.maximum(h[mlub], 0.0)
            invh = np.maximum(1.0 / (he + self.delta_lub) - 1.0 / (self.h_lub_cut + self.delta_lub), 0.0)
            logh = np.maximum(np.log((self.h_lub_cut + self.delta_lub) / (he + self.delta_lub)), 0.0)
            a_i = ai[mlub]; a_j = aj[mlub]; s_l = s[mlub]
            lam = a_j / a_i; ip1 = 1.0 + lam
            XA[mlub] = (2.0 * a_i * lam * lam / (ip1 ** 3)) * invh
            YA[mlub] = ((4.0 * a_i / 15.0) * lam * (2.0 + lam + 2.0 * lam * lam) / (ip1 ** 3)) * logh
            bi[mlub] = ((2.0 * a_i * a_i / 15.0) * lam * (4.0 + lam) / (ip1 ** 2)) * logh
            bj[mlub] = ((2.0 * a_i * a_i / 15.0) * lam * lam * (4.0 * lam + 1.0) / (ip1 ** 2)) * logh
            YCii[mlub] = ((8.0 * a_i ** 3 / 15.0) * lam / ip1) * logh
            YCjj[mlub] = ((8.0 * a_j ** 3 / 15.0) / ip1) * logh
            YCij[mlub] = ((2.0 * s_l ** 3 / 15.0) * lam * lam / (ip1 ** 4)) * logh

        f_cr = np.zeros(6 * N, dtype=np.float64)
        sig_xy = 0.0
        mrep = (self.F0 > 0.0) & (gap < self.r_rep_cut)
        if np.any(mrep):
            ah = 2.0 * ai[mrep] * aj[mrep] / s[mrep]
            fr = self.F0 * ah * np.where(gap[mrep] >= 0.0, np.exp(-gap[mrep] / self.lam_rep), 1.0)
            fvec = -fr[:, None] * nvec[mrep]
            for d in range(3):
                np.add.at(f_cr, 6 * pi[mrep] + d, fvec[:, d])
                np.add.at(f_cr, 6 * pj[mrep] + d, -fvec[:, d])
            sig_xy += float(np.sum(0.5 * (dr[mrep, 0] * fvec[:, 1] + dr[mrep, 1] * fvec[:, 0])))

        c_idx = np.nonzero(gap < 0.0)[0]
        nc = len(c_idx)
        c_xi = np.zeros((nc, 3)); c_fn = np.zeros(nc); c_slid = np.zeros(nc, dtype=np.uint8)
        if nc > 0:
            ci = pi[c_idx]; cj = pj[c_idx]; nc_n = nvec[c_idx]
            c_fn = self.k_n * (-h[c_idx])
            kt_eff = 2.0 * self.k_t / s[c_idx]
            for k in range(nc):
                old = self.springs.get((int(ci[k]), int(cj[k])), None)
                if old is not None:
                    on2 = float(np.dot(old, old))
                    if on2 > 1e-28:
                        v = old - float(np.dot(old, nc_n[k])) * nc_n[k]
                        vn2 = float(np.dot(v, v))
                        if vn2 > 1e-28:
                            c_xi[k] = v * math.sqrt(on2 / vn2)
            ft = kt_eff[:, None] * c_xi
            ft_mag = np.linalg.norm(ft, axis=1)
            ft_max = self.mu * c_fn
            sl = (ft_mag >= ft_max * (1.0 - 1e-10)) & (ft_mag > 1e-20)
            c_slid[sl] = 1
            if np.any(sl):
                sc = ft_max[sl] / ft_mag[sl]
                ft[sl] *= sc[:, None]
                c_xi[sl] = ft[sl] / kt_eff[sl, None]
            fc = -c_fn[:, None] * nc_n + ft
            tc = np.cross(nc_n, ft)
            for d in range(3):
                np.add.at(f_cr, 6 * ci + d, fc[:, d])
                np.add.at(f_cr, 6 * cj + d, -fc[:, d])
                np.add.at(f_cr, 6 * ci + 3 + d, ai[c_idx] * tc[:, d])
                np.add.at(f_cr, 6 * cj + 3 + d, aj[c_idx] * tc[:, d])
            sig_xy += float(np.sum(0.5 * (dr[c_idx, 0] * fc[:, 1] + dr[c_idx, 1] * fc[:, 0])))

            stk = ~sl
            if np.any(stk):
                ps = c_idx[stk]
                dya = dt * kt_eff[stk]
                asi = ai[ps]; asj = aj[ps]
                YA[ps] += dya
                bi[ps] += asi * dya; bj[ps] += asj * dya
                YCii[ps] += asi * asi * dya; YCjj[ps] += asj * asj * dya; YCij[ps] += asi * asj * dya

        R_mat = np.zeros((6 * N, 6 * N), dtype=np.float64)
        idx = np.arange(N)
        for d in range(3):
            R_mat[6 * idx + d, 6 * idx + d] = self.rad
            R_mat[6 * idx + 3 + d, 6 * idx + 3 + d] = (4.0 / 3.0) * (self.rad ** 3)

        act = (XA > 0.0) | (YA > 0.0)
        ia = pi[act]; ja = pj[act]; na = nvec[act]
        xaa, yaa = XA[act], YA[act]; bia, bja = bi[act], bj[act]
        ycii, ycjj, ycij = YCii[act], YCjj[act], YCij[act]
        Ma = len(ia)

        b_E = np.zeros(6 * N, dtype=np.float64)
        se_sum = 0.0
        if Ma > 0:
            I3 = np.eye(3)[None, :, :]
            Pn = na[:, :, None] * na[:, None, :]
            Pt = I3 - Pn
            Nx = np.zeros((Ma, 3, 3))
            Nx[:, 0, 1] = -na[:, 2]; Nx[:, 0, 2] = na[:, 1]
            Nx[:, 1, 0] = na[:, 2];  Nx[:, 1, 2] = -na[:, 0]
            Nx[:, 2, 0] = -na[:, 1]; Nx[:, 2, 1] = na[:, 0]

            A = xaa[:, None, None] * Pn + yaa[:, None, None] * Pt
            B_i = -bia[:, None, None] * Nx
            B_j = -bja[:, None, None] * Nx
            Cii = ycii[:, None, None] * Pt
            Cjj = ycjj[:, None, None] * Pt
            Cij = ycij[:, None, None] * Pt

            blk = np.zeros((Ma, 12, 12))
            blk[:, 0:3, 0:3] = A;      blk[:, 0:3, 3:6] = B_i;    blk[:, 0:3, 6:9] = -A;     blk[:, 0:3, 9:12] = B_j
            blk[:, 3:6, 0:3] = B_i.transpose(0, 2, 1); blk[:, 3:6, 3:6] = Cii
            blk[:, 3:6, 6:9] = -B_i.transpose(0, 2, 1); blk[:, 3:6, 9:12] = Cij
            blk[:, 6:9, 0:3] = -A;     blk[:, 6:9, 3:6] = -B_i;   blk[:, 6:9, 6:9] = A;      blk[:, 6:9, 9:12] = -B_j
            blk[:, 9:12, 0:3] = B_j.transpose(0, 2, 1); blk[:, 9:12, 3:6] = Cij
            blk[:, 9:12, 6:9] = -B_j.transpose(0, 2, 1); blk[:, 9:12, 9:12] = Cjj

            dofs = np.column_stack([6 * ia + d for d in range(6)] + [6 * ja + d for d in range(6)])
            rr = np.repeat(dofs, 12, axis=1).ravel()
            cc = np.tile(dofs, (1, 12)).ravel()
            np.add.at(R_mat, (rr, cc), blk.ravel())

            sa = s[act]
            uaff = np.column_stack((0.5 * sa * na[:, 1], 0.5 * sa * na[:, 0], np.zeros(Ma)))
            un = np.sum(uaff * na, axis=1)
            ut = uaff - un[:, None] * na
            f_e = (xaa * un)[:, None] * na + yaa[:, None] * ut
            nxu = np.cross(na, uaff)
            for d in range(3):
                np.add.at(b_E, 6 * ia + d, f_e[:, d])
                np.add.at(b_E, 6 * ja + d, -f_e[:, d])
                np.add.at(b_E, 6 * ia + 3 + d, bia * nxu[:, d])
                np.add.at(b_E, 6 * ja + 3 + d, bja * nxu[:, d])
            se_sum = float(np.sum(xaa * un * un + yaa * np.sum(ut * ut, axis=1)))

        cfac = linalg.cho_factor(R_mat, check_finite=False)
        sol = linalg.cho_solve(cfac, np.column_stack((b_E, f_cr)), check_finite=False)
        u_E, u_CR = sol[:, 0], sol[:, 1]

        V = float(self.L[0] * self.L[1] * self.L[2])
        pref = 6.0 * math.pi / V
        eta_H = max(0.0, pref * (se_sum - float(np.dot(b_E, u_E))))
        sigma_cr = pref * sig_xy - pref * float(np.dot(b_E, u_CR))
        dot_gamma = (self.sigma_tilde - sigma_cr) / ((1.0 + 2.5 * self.phi) + eta_H)
        du = dot_gamma * u_E + u_CR

        new_springs = {}
        if nc > 0:
            ci = pi[c_idx]; cj = pj[c_idx]; nc_n = nvec[c_idx]
            du_rel = np.column_stack((
                du[6 * cj] - du[6 * ci] + dot_gamma * dr[c_idx, 1],
                du[6 * cj + 1] - du[6 * ci + 1],
                du[6 * cj + 2] - du[6 * ci + 2],
            ))
            aw = np.column_stack((
                ai[c_idx] * du[6 * ci + 3] + aj[c_idx] * du[6 * cj + 3],
                ai[c_idx] * du[6 * ci + 4] + aj[c_idx] * du[6 * cj + 4],
                ai[c_idx] * (du[6 * ci + 5] - 0.5 * dot_gamma) + aj[c_idx] * (du[6 * cj + 5] - 0.5 * dot_gamma),
            ))
            vr = du_rel - np.cross(aw, nc_n)
            ut = vr - np.sum(vr * nc_n, axis=1)[:, None] * nc_n
            c_xi = c_xi + ut * dt
            kt_eff = 2.0 * self.k_t / s[c_idx]
            ft = kt_eff[:, None] * c_xi
            ft_mag = np.linalg.norm(ft, axis=1)
            ft_max = self.mu * c_fn
            c_slid = ((ft_mag >= ft_max) & (ft_mag > 1e-20)).astype(np.uint8)
            sl = c_slid.astype(bool)
            if np.any(sl):
                sc = ft_max[sl] / ft_mag[sl]
                ft[sl] *= sc[:, None]
                c_xi[sl] = ft[sl] / kt_eff[sl, None]
            for k in range(nc):
                new_springs[(int(ci[k]), int(cj[k]))] = c_xi[k].copy()
            self.last_contacts = (ci, cj, c_slid, c_fn, -ft)
        else:
            self.last_contacts = (np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64),
                                  np.zeros(0, dtype=np.uint8), np.zeros(0), np.zeros((0, 3)))
        self.springs = new_springs

        dg = dot_gamma * dt
        self.gamma += dg
        self.gamma_shift = ((self.gamma_shift + dg + 0.5) % 1.0) - 0.5
        self.pos[:, 0] += (du[0::6] + dot_gamma * self.pos[:, 1]) * dt
        self.pos[:, 1] += du[1::6] * dt
        self.pos[:, 2] += du[2::6] * dt
        nyw = np.floor(self.pos[:, 1] / self.L[1])
        self.pos[:, 1] -= nyw * self.L[1]
        self.pos[:, 0] = (self.pos[:, 0] - nyw * (self.gamma_shift * self.L[1])) % self.L[0]
        self.pos[:, 2] = self.pos[:, 2] % self.L[2]
        return dot_gamma


# =============================================================================
# SUITE 1: Exact Algebraic Theorems & Rigidity-Matrix Identities
# =============================================================================

def run_suite_1():
    print("=" * 84)
    print("SUITE 1: EXACT MAXWELL-CALLADINE, 2D-vs-3D HINGE-BRIDGE & RECIPROCITY THEOREMS")
    print("=" * 84)

    rng = np.random.default_rng(123)
    rad2 = np.array([0.4, 1.2, 2.0, 3.2, 0.5, 1.8])
    pos2 = rng.uniform(2.0, 8.0, size=(6, 2))
    edges2 = np.array([[0, 1], [1, 2], [2, 3], [0, 3], [3, 4], [4, 5], [1, 5], [0, 2]])
    slid2 = np.array([False, True, False, False, True, False, False, False])
    R2, _ = build_constraint_matrices_2d(pos2, rad2, edges2, slid2, np.ones(len(edges2)), 0.5, 20.0, 0.0)
    v_tx = np.zeros(18); v_tx[0::3] = 1.0
    v_ty = np.zeros(18); v_ty[1::3] = 1.0
    v_rot = np.zeros(18)
    for i in range(6):
        v_rot[3 * i] = -pos2[i, 1]; v_rot[3 * i + 1] = pos2[i, 0]; v_rot[3 * i + 2] = rad2[i]
    err_2d = max(float(np.linalg.norm(R2 @ v_tx)), float(np.linalg.norm(R2 @ v_ty)), float(np.linalg.norm(R2 @ v_rot)))
    assert err_2d < 1e-14

    rad3 = np.array([0.4, 1.0, 1.8, 3.2, 0.6, 2.2])
    pos3 = rng.uniform(2.0, 8.0, size=(6, 3))
    edges3 = np.array([[0, 1], [1, 2], [2, 3], [0, 3], [3, 4], [4, 5], [1, 5], [0, 2], [2, 4]])
    slid3 = np.array([False, True, False, False, True, False, False, False, True])
    ft_u = rng.normal(size=(len(edges3), 3))
    R3_iso, R3_cc, _ = build_constraint_matrices_3d(pos3, rad3, edges3, slid3, ft_u, 0.5, 20.0, 0.0)
    err_3d = 0.0
    for axis in range(3):
        vt = np.zeros(36); vt[axis::6] = 1.0
        err_3d = max(err_3d, float(np.linalg.norm(R3_cc @ vt)), float(np.linalg.norm(R3_iso @ vt)))
        om = np.zeros(3); om[axis] = 1.0
        vr = np.zeros(36)
        for i in range(6):
            vr[6 * i:6 * i + 3] = np.cross(om, pos3[i])
            vr[6 * i + 3:6 * i + 6] = rad3[i] * om
        err_3d = max(err_3d, float(np.linalg.norm(R3_cc @ vr)), float(np.linalg.norm(R3_iso @ vr)))
    assert err_3d < 1e-14
    print(f"[PASS 1A] Exact contact-scaled rigid-body invariance (lambda=8, finite overlap): "
          f"2D err={err_2d:.2e}, 3D err={err_3d:.2e}")

    pos_tri = np.array([[0.0, 0.0], [2.0, 0.0], [1.0, 1.73], [1.0, 0.55]])
    rad_tri = np.array([1.0, 1.0, 1.0, 1.0 / 6.0])
    edges_tri = np.array([[0, 1], [1, 2], [0, 2], [0, 3], [1, 3]])
    R_tri, _ = build_constraint_matrices_2d(pos_tri, rad_tri, edges_tri, np.zeros(5, dtype=bool), None, 0.5, 20.0, 0.0)
    res_tri = analyze_constraint_svd(R_tri, pos_tri, rad_tri, edges_tri, 20.0, 0.0, dim=2, find_clusters=True)
    pg = PebbleGame33(4)
    for u, v in edges_tri:
        pg.add_edge(int(u), int(v), mult=2)
    pg_cl = pg.rigid_clusters(edges_tri)
    assert res_tri['N_ss'] == 1 and res_tri['N_floppy'] == 3 and res_tri['clusters'] == [{0, 1, 2, 3}] and pg_cl == [{0, 1, 2, 3}]
    print(f"[PASS 1B] 2D z_i=2 sticking small disk (delta=6): N_ss={res_tri['N_ss']} (+1 redundant!), "
          f"N_floppy={res_tri['N_floppy']} (3 global only), locked cluster={res_tri['clusters'][0]} == PG {pg_cl[0]}")

    pos_hb = np.array([
        [0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.5, 0.87, 0.0], [0.5, 0.29, 0.82],
        [0.5, 0.29, 1.82], [1.5, 0.29, 1.82], [1.0, 1.16, 1.82], [1.0, 0.58, 2.64],
        [-0.1, 0.4, 0.9], [1.4, -0.3, 1.1], [0.9, 1.3, 0.7]
    ])
    rad_hb = np.array([0.6] * 8 + [0.1] * 3)
    edges_hb = np.array([
        [0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3],
        [4, 5], [4, 6], [4, 7], [5, 6], [5, 7], [6, 7],
        [3, 4], [0, 8], [5, 8], [1, 9], [6, 9], [2, 10], [4, 10],
    ])
    _, R_hb, Q_hb = build_constraint_matrices_3d(pos_hb, rad_hb, edges_hb, np.zeros(len(edges_hb), dtype=bool), None, 0.5, 20.0, 0.0)
    res_hb = analyze_constraint_svd(R_hb, pos_hb, rad_hb, edges_hb, 20.0, 0.0, dim=3, find_clusters=True)
    res_q = analyze_constraint_svd(Q_hb.T, pos_hb, rad_hb, edges_hb, 20.0, 0.0, dim=3, find_clusters=False)
    N_hb, Nh = 11, 3
    Z_bb_hb = 2.0 * len(edges_hb) / N_hb
    Z_bb_th = 4.0 - (2.0 / 3.0) * (Nh + 6) / N_hb
    cl = res_hb['clusters'][0]
    cm = np.zeros(N_hb, dtype=bool); cm[list(cl)] = True
    Ec = int(np.sum(cm[edges_hb[:, 0]] & cm[edges_hb[:, 1]]))
    Z_S_hb = 2.0 * Ec / len(cl)
    Z_S_th = 4.0 - (2.0 / 3.0) * (Nh + 6) / len(cl)
    assert res_hb['rank'] == res_q['rank'] == 57
    assert res_hb['N_ss'] == 0 and res_hb['N_floppy'] == 6 + Nh and cl == set(range(8))
    assert abs(Z_bb_hb - Z_bb_th) < 1e-12 and abs(Z_S_hb - Z_S_th) < 1e-12
    print(f"[PASS 1C] 3D Hinge-Bridge Theorem (delta=6): N={N_hb}, N_h={Nh}, N_ss={res_hb['N_ss']}, "
          f"N_floppy={res_hb['N_floppy']} (=6+N_h), merged |S|={len(cl)}:")
    print(f"          Full z>=2 backbone Z_bb = {Z_bb_hb:.4f} == 4 - (2/3)*(N_h+6)/N = {Z_bb_th:.4f} (< 4!)")
    print(f"          Locked cluster S   Z_S  = {Z_S_hb:.4f} == 4 - (2/3)*(N_h+6)/|S| = {Z_S_th:.4f} (< 4!)")

    pos_ch = np.array([
        [0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.5, 0.87, 0.0], [0.5, 0.29, 0.82],
        [0.1, 0.2, 1.4], [0.7, 0.6, 1.3]
    ])
    rad_ch = np.array([0.5, 0.5, 0.5, 0.5, 0.2, 0.2])
    edges_ch = np.array([[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3], [0, 4], [4, 5], [5, 3]])
    _, R_ch, _ = build_constraint_matrices_3d(pos_ch, rad_ch, edges_ch, np.zeros(len(edges_ch), dtype=bool), None, 0.5, 20.0, 0.0)
    res_ch = analyze_constraint_svd(R_ch, pos_ch, rad_ch, edges_ch, 20.0, 0.0, dim=3, find_clusters=False)
    assert res_ch['N_ss'] == 0 and res_ch['N_floppy'] == 9
    print(f"[PASS 1D] 3D 2-sphere z_i=2 hinge chain: N_floppy={res_ch['N_floppy']} (= 6 global + 3 internal = 1.5/hinge -> slope steeper than -2/3!)")

    a1, a2 = 0.5, 3.0
    lam = a2 / a1; s = a1 + a2; ip1 = 1.0 + lam
    YA = (4.0 * a1 / 15.0) * lam * (2.0 + lam + 2.0 * lam**2) / (ip1**3)
    bi = (2.0 * a1**2 / 15.0) * lam * (4.0 + lam) / (ip1**2)
    bj = (2.0 * a1**2 / 15.0) * lam**2 * (4.0 * lam + 1.0) / (ip1**2)
    ycii = (8.0 * a1**3 / 15.0) * lam / ip1
    ycjj = (8.0 * a2**3 / 15.0) / ip1
    ycij = (2.0 * s**3 / 15.0) * lam**2 / (ip1**4)
    err_lub = max(abs(-YA * s + bi + bj), abs(-bi * s + ycii + ycij), abs(-bj * s + ycij + ycjj))
    assert err_lub < 1e-14
    print(f"[PASS 1E] Unequal-sphere Jeffrey-Onishi lubrication rigid-rotation & reciprocity (lambda=6): max err={err_lub:.2e}\n")


# =============================================================================
# SUITE 2: Live Pure-NumPy/SciPy 2D LF-DEM Verification
# =============================================================================

def analyze_live_2d(sim):
    ci, cj, csl, cfn, cft = sim.last_contacts
    N = sim.N
    edges = np.column_stack((ci, cj))
    slid = csl.astype(bool)
    areas = np.pi * sim.rad ** 2
    m_z2, e_z2 = iterative_prune_z(N, edges, z_min=2)
    N_z2, E_z2 = int(np.sum(m_z2)), int(np.sum(e_z2))
    Z_z2 = 2.0 * E_z2 / max(N_z2, 1)
    nm_z2 = float(np.sum(slid[e_z2])) / max(N_z2, 1)
    Zc_z2 = Z_z2 - nm_z2
    f_z2 = N_z2 / N
    v_z2 = float(np.sum(areas[m_z2]) / np.sum(areas))

    a_mid = math.sqrt(float(np.min(sim.rad) * np.max(sim.rad)))
    is_sm = sim.rad <= a_mid * 1.0001
    u_e, v_e, sl_e = edges[e_z2, 0], edges[e_z2, 1], slid[e_z2]
    mSS = is_sm[u_e] & is_sm[v_e]; mLL = (~is_sm[u_e]) & (~is_sm[v_e])
    fmSS = float(np.mean(sl_e[mSS])) if np.any(mSS) else np.nan
    fmLL = float(np.mean(sl_e[mLL])) if np.any(mLL) else np.nan

    pg = PebbleGame33(N)
    for (u, v), s_flag in zip(edges, slid):
        pg.add_edge(int(u), int(v), mult=1 if s_flag else 2)
    cls = pg.rigid_clusters(edges)
    sp2 = False; Zc_rig = np.nan
    for cl in cls:
        s2, _ = check_spanning_le(cl, edges, sim.pos, sim.L, sim.gamma_shift, 2)
        if s2:
            sp2 = True
            cm = np.zeros(N, dtype=bool); cm[list(cl)] = True
            ecl = cm[edges[:, 0]] & cm[edges[:, 1]]
            Zc_rig = (2.0 * int(np.sum(ecl)) - int(np.sum(slid[ecl]))) / len(cl)

    Cind = fl = np.nan
    if N_z2 >= 4:
        bb = np.where(m_z2)[0]
        imap = np.full(N, -1, dtype=np.int64); imap[bb] = np.arange(N_z2)
        se = np.column_stack((imap[edges[e_z2, 0]], imap[edges[e_z2, 1]]))
        Rbb, _ = build_constraint_matrices_2d(sim.pos[bb], sim.rad[bb], se, slid[e_z2],
                                              np.sign(cft[e_z2]), sim.mu, sim.L, sim.gamma_shift)
        res = analyze_constraint_svd(Rbb, sim.pos[bb], sim.rad[bb], se, sim.L, sim.gamma_shift, 2, find_clusters=False)
        Cind = res['C_ind'] / 2.0
        fl = res['N_floppy'] / N_z2
    return {'Zc_z2': Zc_z2, 'Ci_2': Cind, 'fl_2': fl, 'Zc_rig': Zc_rig, 'sp2': float(sp2),
            'f_z2': f_z2, 'v_z2': v_z2, 'fmSS': fmSS, 'fmLL': fmLL}


def _worker_2d(args):
    dist, phi, mu, N, seed, max_steps = args
    rad = make_radii_2d(dist, N, seed=seed)
    sim = PureLFDEM2D(rad, phi=phi, mu=mu, sigma_tilde=25.0, k_n=2000.0, k_t=1400.0, seed=seed + 1000)
    dt = 4e-4
    low_cnt = 0; arrested = False
    snaps = []
    for st in range(1, max_steps + 1):
        dg = sim.step(dt)
        dt = min(1.0e-3, max(2e-5, 4e-4 / max(abs(dg), 1e-3)))
        if dg < 5e-4:
            low_cnt += 1
            if low_cnt >= 150:
                arrested = True
                snaps.append(analyze_live_2d(sim))
                break
        else:
            low_cnt = 0
        if st >= max_steps // 2 and st % 300 == 0:
            snaps.append(analyze_live_2d(sim))
        if sim.gamma >= 1.6:
            break
    if not snaps:
        snaps.append(analyze_live_2d(sim))
    agg = {}
    for k in snaps[0]:
        vals = [s[k] for s in snaps if not np.isnan(s[k])]
        agg[k] = float(np.mean(vals)) if vals else np.nan
    agg['arrested'] = arrested
    agg['gamma'] = sim.gamma
    return dist, phi, N, rad, agg


def run_suite_2():
    print("=" * 84)
    print("SUITE 2: LIVE PURE-NUMPY/SCIPY 2D BACKWARD-EULER LF-DEM VERIFICATION (mu = 0.5)")
    print("=" * 84)
    t0 = time.time()
    # Run near-jamming steady-shear states (spanning rigid backbone, genuine shear strain!)
    cases = [
        ('bidi_1.4',     0.806, 0.5, 120, 101, 2000),
        ('bidi_4_fs15',  0.838, 0.5, 130, 101, 2000),
        ('pl_lam6_a0.5', 0.836, 0.5, 130, 101, 2000),
    ]
    res_map = {}
    with ProcessPoolExecutor(max_workers=3) as ex:
        for dist, phi, N, rad, agg in ex.map(_worker_2d, cases):
            res_map[dist] = (rad, agg)
            print(f"  [LIVE 2D] {dist:>12} phi={phi:.3f} N={N} arr={int(agg['arrested'])} gam={agg['gamma']:.2f} | "
                  f"Zc2={agg['Zc_z2']:.3f} Ci2={agg['Ci_2']:.3f} fl2={agg['fl_2']:.3f} Zcr={agg['Zc_rig']:.3f} "
                  f"sp2={agg['sp2']:.2f} | fmSS={agg['fmSS']:.2f} fmLL={agg['fmLL']:.2f} | f2={agg['f_z2']:.3f} v2={agg['v_z2']:.3f}")

    for dist, (_, a) in res_map.items():
        assert a['sp2'] >= 0.5, f"2D {dist} failed to span: sp2={a['sp2']}"
        assert a['Ci_2'] > 2.90, f"2D {dist} C_ind/2 too low: {a['Ci_2']}"
        assert abs(a['Zc_z2'] - a['Zc_rig']) < 0.12, f"2D {dist} Zc2 vs Zcr mismatch"
        if not np.isnan(a['fmSS']):
            assert a['fmSS'] < 0.35, f"2D {dist} small-small sliding instability: {a['fmSS']}"
    zcr_vals = [a['Zc_rig'] for _, a in res_map.values()]
    assert max(zcr_vals) - min(zcr_vals) < 0.25, f"2D Zc_rig spread too large: {zcr_vals}"

    rad_ref, a_ref = res_map['bidi_1.4']
    as_ref = float(np.mean(rad_ref**2) / np.mean(rad_ref))
    c2 = brentq(lambda c: np.mean(1.0 - np.exp(-c * (rad_ref / as_ref))) - a_ref['f_z2'], 0.1, 20.0)
    for dist in ('bidi_4_fs15', 'pl_lam6_a0.5'):
        rad, a = res_map[dist]
        asaut = float(np.mean(rad**2) / np.mean(rad))
        P = 1.0 - np.exp(-c2 * (rad / asaut))
        fp = float(np.mean(P))
        vp = float(np.sum((rad**2) * P) / np.sum(rad**2))
        assert abs(vp - a['v_z2']) < 0.05, f"Live 2D Sauter v_bb mismatch for {dist}: {vp} vs {a['v_z2']}"
        print(f"  [LIVE 2D SAUTER] {dist:>12}: f_obs={a['f_z2']:.3f} vs f_pred={fp:.3f} | v_obs={a['v_z2']:.3f} vs v_pred={vp:.3f}")
    print(f"[PASS SUITE 2] Live 2D LF-DEM + PG + SVD + Sauter checks passed in {time.time() - t0:.1f}s!\n")


# =============================================================================
# SUITE 3: Live Pure-NumPy/SciPy 3D LF-DEM Verification (Hinge-Bridge Breakdown)
# =============================================================================

def analyze_live_3d(sim):
    ci, cj, csl, cfn, cft = sim.last_contacts
    N = sim.N
    edges = np.column_stack((ci, cj))
    slid = csl.astype(bool)
    vols = (4.0 / 3.0) * np.pi * (sim.rad ** 3)
    m_z2, e_z2 = iterative_prune_z(N, edges, z_min=2)
    N_z2, E_z2 = int(np.sum(m_z2)), int(np.sum(e_z2))
    Z_z2 = 2.0 * E_z2 / max(N_z2, 1)
    nm_z2 = float(np.sum(slid[e_z2])) / max(N_z2, 1)
    Zc1 = Z_z2 - (2.0 / 3.0) * nm_z2
    Zc2 = Z_z2 - (4.0 / 3.0) * nm_z2
    f_z2 = N_z2 / N
    v_z2 = float(np.sum(vols[m_z2]) / np.sum(vols))

    deg = np.zeros(N, dtype=np.int64)
    sl_deg = np.zeros(N, dtype=np.int64)
    adj = [[] for _ in range(N)]
    for u, v, sfl in zip(edges[e_z2, 0], edges[e_z2, 1], slid[e_z2]):
        u, v = int(u), int(v)
        deg[u] += 1; deg[v] += 1
        adj[u].append(v); adj[v].append(u)
        if sfl:
            sl_deg[u] += 1; sl_deg[v] += 1
    fh2 = float(np.sum(m_z2 & (deg == 2))) / max(N_z2, 1)

    CiCC = CiQ = Z1Rg = br = np.nan; spC = False
    if N_z2 >= 6:
        bb = np.where(m_z2)[0]
        imap = np.full(N, -1, dtype=np.int64); imap[bb] = np.arange(N_z2)
        se = np.column_stack((imap[edges[e_z2, 0]], imap[edges[e_z2, 1]]))
        ft = cft[e_z2]
        ftu = ft / np.maximum(np.linalg.norm(ft, axis=1, keepdims=True), 1e-15)
        _, Rcc, Qeq = build_constraint_matrices_3d(sim.pos[bb], sim.rad[bb], se, slid[e_z2], ftu, sim.mu, sim.L, sim.gamma_shift)
        rcc = analyze_constraint_svd(Rcc, sim.pos[bb], sim.rad[bb], se, sim.L, sim.gamma_shift, 3, find_clusters=True)
        rq = analyze_constraint_svd(Qeq.T, sim.pos[bb], sim.rad[bb], se, sim.L, sim.gamma_shift, 3, find_clusters=False)
        CiCC = rcc['C_ind'] / 3.0
        CiQ = rq['C_ind'] / 3.0
        assert rcc['rank'] == rq['rank'], f"3D rank(Q_eq)={rq['rank']} != rank(R_cc)={rcc['rank']}"
        best = None
        for cl in rcc['clusters']:
            s3, _ = check_spanning_le(cl, se, sim.pos[bb], sim.L, sim.gamma_shift, 3)
            if s3 and (best is None or len(cl) > len(best)):
                best = cl
        if best is not None:
            spC = True
            cm = np.zeros(N_z2, dtype=bool); cm[list(best)] = True
            ecl = cm[se[:, 0]] & cm[se[:, 1]]
            Z1Rg = (2.0 * int(np.sum(ecl)) - (2.0 / 3.0) * int(np.sum(slid[e_z2][ecl]))) / len(best)
            rig_full = set(int(bb[u]) for u in best)
            n_br = sum(1 for u in range(N)
                       if m_z2[u] and deg[u] == 2 and sl_deg[u] == 0 and (u not in rig_full)
                       and (adj[u][0] in rig_full) and (adj[u][1] in rig_full))
            br = n_br / len(rig_full)
    return {'Zc1': Zc1, 'Zc2': Zc2, 'CiCC': CiCC, 'CiQ': CiQ, 'fh2': fh2, 'Z1Rg': Z1Rg, 'br': br,
            'spC': float(spC), 'f_z2': f_z2, 'v_z2': v_z2}


def _worker_3d(args):
    dist, phi, mu, N, seed, max_steps = args
    rad = make_radii_3d(dist, N, seed=seed)
    sim = PureLFDEM3D(rad, phi=phi, mu=mu, sigma_tilde=25.0, k_n=2000.0, k_t=1400.0, seed=seed + 1000)
    dt = 4e-4
    low_cnt = 0; arrested = False
    snaps = []
    for st in range(1, max_steps + 1):
        dg = sim.step(dt)
        dt = min(1.0e-3, max(2e-5, 4e-4 / max(abs(dg), 1e-3)))
        if dg < 5e-4:
            low_cnt += 1
            if low_cnt >= 120:
                arrested = True
                snaps.append(analyze_live_3d(sim))
                break
        else:
            low_cnt = 0
        if st >= max_steps // 2 and st % 300 == 0:
            snaps.append(analyze_live_3d(sim))
        if sim.gamma >= 1.4:
            break
    if not snaps:
        snaps.append(analyze_live_3d(sim))
    agg = {}
    for k in snaps[0]:
        vals = [s[k] for s in snaps if not np.isnan(s[k])]
        agg[k] = float(np.mean(vals)) if vals else np.nan
    agg['arrested'] = arrested
    agg['gamma'] = sim.gamma
    return mu, dist, phi, N, rad, agg


def run_suite_3():
    print("=" * 84)
    print("SUITE 3: LIVE PURE-NUMPY/SCIPY 3D BACKWARD-EULER LF-DEM VERIFICATION (mu=100 & 0.5)")
    print("=" * 84)
    t0 = time.time()
    cases = [
        ('bidi_1.4',    0.562, 100.0,  90, 303, 1800),
        ('bidi_3_fs25', 0.605, 100.0, 120, 303, 1800),
        ('bidi_1.4',    0.594,   0.5,  90, 101, 1800),
        ('bidi_3_fs25', 0.678,   0.5, 120, 101, 1800),
    ]
    res_map = {}
    with ProcessPoolExecutor(max_workers=4) as ex:
        for mu, dist, phi, N, rad, agg in ex.map(_worker_3d, cases):
            res_map[(mu, dist)] = (rad, agg)
            fh = agg['fh2']; h = (2.0 / 3.0) * fh
            br_s = f"{agg['br']:.3f}" if not np.isnan(agg['br']) else "  nan"
            print(f"  [LIVE 3D] mu={mu:5.1f} {dist:>11} phi={phi:.3f} N={N} arr={int(agg['arrested'])} gam={agg['gamma']:.2f} | "
                  f"Zc1={agg['Zc1']:.3f} Zc1+h={agg['Zc1']+h:.3f} CiC={agg['CiCC']:.3f} Ci+h={agg['CiCC']+h:.3f} "
                  f"fh2={fh:.3f} br={br_s} | f2={agg['f_z2']:.3f} v2={agg['v_z2']:.3f}")

    _, a100_b14 = res_map[(100.0, 'bidi_1.4')]
    _, a100_b3 = res_map[(100.0, 'bidi_3_fs25')]
    assert a100_b3['fh2'] > 2.0 * a100_b14['fh2'], "3D bidi_3_fs25 must show large hinge proliferation"
    assert a100_b3['CiCC'] < a100_b14['CiCC'] - 0.15, "3D bidi_3_fs25 must violate equal-sized C_ind"
    assert a100_b3['Zc1'] < 4.00 and a100_b3['Zc1'] < a100_b14['Zc1'] - 0.20, "3D bidi_3_fs25 must violate Z_bb >= 4 even at mu=100!"
    assert a100_b3['br'] > 0.20, f"3D bidi_3_fs25 must show massive external bridging hinges: br={a100_b3['br']}"
    cih_b3 = a100_b3['CiCC'] + (2.0 / 3.0) * a100_b3['fh2']
    zch_b3 = a100_b3['Zc1'] + (2.0 / 3.0) * a100_b3['fh2']
    assert cih_b3 > 3.80 and zch_b3 > 4.00, f"Hinge-corrected 3D values failed to recover: Ci+h={cih_b3}, Zc1+h={zch_b3}"

    _, a05_b14 = res_map[(0.5, 'bidi_1.4')]
    _, a05_b3 = res_map[(0.5, 'bidi_3_fs25')]
    assert a05_b3['fh2'] > 2.0 * a05_b14['fh2']
    assert a05_b3['CiCC'] < a05_b14['CiCC'] - 0.15
    assert a05_b3['Zc1'] < a05_b14['Zc1'] - 0.08
    zch05_b14 = a05_b14['Zc1'] + (2.0 / 3.0) * a05_b14['fh2']
    zch05_b3 = a05_b3['Zc1'] + (2.0 / 3.0) * a05_b3['fh2']
    assert zch05_b3 > 4.00 and abs(zch05_b3 - zch05_b14) < 0.60 * abs(a05_b3['Zc1'] - a05_b14['Zc1']), (
        f"Hinge-corrected 3D mu=0.5 collapse failed: {zch05_b3} vs {zch05_b14}"
    )
    rad_r, ar = res_map[(0.5, 'bidi_1.4')]
    rad_p, ap = res_map[(0.5, 'bidi_3_fs25')]
    as_r = float(np.mean(rad_r**3) / np.mean(rad_r**2))
    c3 = brentq(lambda c: np.mean(1.0 - np.exp(-c * (rad_r / as_r)**2)) - ar['f_z2'], 0.1, 20.0)
    as_p = float(np.mean(rad_p**3) / np.mean(rad_p**2))
    P3 = 1.0 - np.exp(-c3 * (rad_p / as_p)**2)
    vp3 = float(np.sum((rad_p**3) * P3) / np.sum(rad_p**3))
    assert abs(vp3 - ap['v_z2']) < 0.06, f"Live 3D Sauter v_bb mismatch: {vp3} vs {ap['v_z2']}"
    print(f"  [LIVE 3D SAUTER] bidi_3_fs25 (mu=0.5): f_obs={ap['f_z2']:.3f} vs f_pred={float(np.mean(P3)):.3f} | "
          f"v_obs={ap['v_z2']:.3f} vs v_pred={vp3:.3f}")
    print(f"[PASS SUITE 3] Live 3D LF-DEM + rank(Q_eq)==rank(R_cc) + Hinge-Bridge breakdown passed in {time.time() - t0:.1f}s!\n")


# =============================================================================
# SUITE 4: Zero-Fit Analytical Backbone Theory & Full-Dataset Regression Check
# =============================================================================

def run_suite_4():
    print("=" * 84)
    print("SUITE 4: UNIFIED d-DIMENSIONAL SAUTER LAW, 2D LU-TORQUATO SPT & 3D HINGE SCALING")
    print("=" * 84)

    obs_2d_mu05 = [
        ('mono',         500, 101, 0.815, 0.942, 0.943),
        ('bidi_1.4',     500, 101, 0.815, 0.929, 0.940),
        ('bidi_4_fs08',  600, 101, 0.835, 0.697, 0.948),
        ('bidi_4_fs15',  600, 101, 0.850, 0.673, 0.929),
        ('bidi_4_fs30',  600, 101, 0.860, 0.812, 0.935),
        ('bidi_4_fs55',  600, 101, 0.850, 0.881, 0.931),
        ('bidi_6_fs20',  700, 101, 0.882, 0.676, 0.919),
        ('bidi_8_fs10',  700, 101, 0.870, 0.369, 0.928),
        ('lognorm_0.55', 600, 101, 0.828, 0.844, 0.936),
        ('pl_lam6_a0.5', 600, 101, 0.835, 0.812, 0.932),
        ('pl_lam6_a1.5', 600, 101, 0.835, 0.832, 0.950),
        ('pl_lam8_a0.5', 700, 101, 0.858, 0.819, 0.941),
    ]
    rad_m2 = make_radii_2d('mono', 500, seed=101)
    as_m2 = float(np.mean(rad_m2**2) / np.mean(rad_m2))
    c2 = brentq(lambda c: np.mean(1.0 - np.exp(-c * (rad_m2 / as_m2))) - 0.942, 0.1, 20.0)

    def spt_2d_exp(rad, eta, alpha):
        m1, m2 = float(np.mean(rad)), float(np.mean(rad**2))
        s = eta / (1.0 - eta); r = alpha * rad
        return 2.0 * s * (r * m1 / m2) + (s + s * s * (m1 * m1 / m2)) * (r * r / m2)

    alpha2 = brentq(lambda al: np.mean(1.0 - np.exp(-spt_2d_exp(rad_m2, 0.815, al))) - 0.942, 1e-4, 2.0)

    ef2_s, ev2_s, ef2_t, ev2_t = [], [], [], []
    for dist, N, seed, phi, fo, vo in obs_2d_mu05:
        rad = make_radii_2d(dist, N, seed=seed)
        asaut = float(np.mean(rad**2) / np.mean(rad))
        P_s = 1.0 - np.exp(-c2 * (rad / asaut))
        P_t = 1.0 - np.exp(-spt_2d_exp(rad, phi, alpha2))
        ar2 = rad**2
        fs, vs = float(np.mean(P_s)), float(np.sum(ar2 * P_s) / np.sum(ar2))
        ft, vt = float(np.mean(P_t)), float(np.sum(ar2 * P_t) / np.sum(ar2))
        assert vs >= fs - 1e-12 and vt >= ft - 1e-12
        if dist != 'mono':
            ef2_s.append(abs(fs - fo)); ev2_s.append(abs(vs - vo))
            ef2_t.append(abs(ft - fo)); ev2_t.append(abs(vt - vo))
    mae_f2s, mae_v2s = float(np.mean(ef2_s)), float(np.mean(ev2_s))
    mae_f2t, mae_v2t = float(np.mean(ef2_t)), float(np.mean(ev2_t))
    assert mae_v2s < 0.012 and mae_f2s < 0.045 and mae_v2t < 0.015
    print(f"[PASS 4A] 2D Zero-Fit Out-of-Sample (11 dists, lambda=1.4..8, mu=0.5):")
    print(f"          Sauter Surface Law (c2={c2:.3f}): MAE(f_bb)={mae_f2s:.4f}, MAE(phi_bb/phi)={mae_v2s:.4f}")
    print(f"          Lu-Torquato 2D SPT (alpha={alpha2:.4f}): MAE(f_bb)={mae_f2t:.4f}, MAE(phi_bb/phi)={mae_v2t:.4f}")

    obs_3d_mu05 = [
        ('mono',         350, 101, 0.957, 0.957, 0.024, 3.978, 4.557),
        ('bidi_1.4',     350, 101, 0.938, 0.958, 0.037, 3.961, 4.464),
        ('bidi_3_fs15',  450, 101, 0.416, 0.883, 0.139, 3.886, 4.381),
        ('bidi_3_fs25',  500, 101, 0.610, 0.892, 0.182, 3.794, 4.127),
        ('bidi_3_fs40',  500, 101, 0.787, 0.910, 0.094, 3.920, 4.304),
        ('bidi_4_fs20',  550, 101, 0.400, 0.871, 0.191, 3.773, 4.227),
        ('lognorm_0.45', 450, 101, 0.742, 0.922, 0.075, 3.942, 4.529),
        ('pl_lam4_a0.5', 450, 101, 0.762, 0.926, 0.085, 3.926, 4.408),
        ('pl_lam4_a1.5', 450, 101, 0.695, 0.914, 0.132, 3.858, 4.167),
        ('pl_lam6_a0.5', 550, 101, 0.618, 0.911, 0.100, 3.904, 4.333),
    ]
    rad_m3 = make_radii_3d('mono', 350, seed=101)
    as_m3 = float(np.mean(rad_m3**3) / np.mean(rad_m3**2))
    c3 = brentq(lambda c: np.mean(1.0 - np.exp(-c * (rad_m3 / as_m3)**2)) - 0.957, 0.1, 20.0)
    ef3, ev3 = [], []
    for dist, N, seed, fo, vo, _, _, _ in obs_3d_mu05:
        rad = make_radii_3d(dist, N, seed=seed)
        asaut = float(np.mean(rad**3) / np.mean(rad**2))
        P3 = 1.0 - np.exp(-c3 * (rad / asaut)**2)
        v3 = rad**3
        fp, vp = float(np.mean(P3)), float(np.sum(v3 * P3) / np.sum(v3))
        assert vp >= fp - 1e-12
        if dist != 'mono':
            ef3.append(abs(fp - fo)); ev3.append(abs(vp - vo))
    mae_f3, mae_v3 = float(np.mean(ef3)), float(np.mean(ev3))
    assert mae_v3 < 0.018 and mae_f3 < 0.045
    print(f"[PASS 4B] 3D Zero-Fit Out-of-Sample (9 dists, lambda=1.4..6, mu=0.5):")
    print(f"          Sauter Surface Law (c3={c3:.3f}): MAE(f_bb)={mae_f3:.4f}, MAE(phi_bb/phi)={mae_v3:.4f}")

    all_3d_arr = [(x[5], x[6]) for x in obs_3d_mu05] + [
        (0.003, 3.992), (0.064, 3.926), (0.037, 3.946),
        (0.115, 3.917), (0.377, 3.683), (0.123, 3.903),
    ]
    fhs = np.array([p[0] for p in all_3d_arr])
    cics = np.array([p[1] for p in all_3d_arr])
    slope, intercept = np.polyfit(fhs, cics, 1)
    r2 = float(np.corrcoef(fhs, cics)[0, 1] ** 2)
    assert abs(intercept - 4.0) < 0.02 and slope < -0.66 and r2 > 0.92
    print(f"[PASS 4C] 3D Arrested Hinge Scaling (16 states, mu in {{0.2, 0.5, 100}}): "
          f"C_ind/3 = {intercept:.4f} + ({slope:.4f})*f_hinge, R^2 = {r2:.4f} (exact isolated-hinge slope = -0.6667)\n")


if __name__ == '__main__':
    t_all = time.time()
    run_suite_1()
    run_suite_2()
    run_suite_3()
    run_suite_4()
    print("=" * 84)
    print(f"ALL 4 VERIFICATION SUITES PASSED SUCCESSFULLY in {time.time() - t_all:.1f}s (exit code 0).")
    print("=" * 84)
    sys.exit(0)
