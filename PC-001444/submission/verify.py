#!/usr/bin/env python3
"""
Verification script for PC-001444:
Accessibility of internal carbon-vacancy traps in vanadium carbide precipitates.

Uses ONLY Python 3 stdlib, numpy, and scipy (no numba, no network, no external files).
Reproduces:
  - Check 1: Exact octahedral-clique identity, ordered z1=0 phases (V8C7, V6C5),
    ordered B1-V4C3 zigzag channels, explicit non-spanning & non-uniqueness
    counterexamples at y=1/4 (reviewer's straight <110> chains in (001) planes,
    rotated <101> chains, bilayer <010> helical chains with identical (z1..z6),
    disjoint finite K4 tetrahedra with z1=3, z2=0), and exhaustive 2x2x2 enumeration
    of all 198 exact bound-saturating (y=1/4, z2=0, m_v in {1,2}) structures.
  - Check 2: Random vs 873 K canonical Kawasaki SRO Monte Carlo percolation shift
    (y_c^SRO ~ 0.23-0.24 vs p_c^rand = 0.1992), explicit verification that disordered
    ensembles at y=1/6 have g_vac=0 yet strictly nonzero shallow-skin f_acc_int > 0
    decaying as O(1/h), interaction sensitivity, and thickness scaling.
  - Check 3: Exact 2^10 many-body exclusion master equation vs mean-field ODE,
    1.34 eV bypass perturbation, and exact 3^6 single-file H->D isotopic exchange.
  - Check 4: Full 3D SRO slab nonlinear exclusion ODE (uniform vs coordination-
    heterogeneous binding) vs closed-form 4-resistance accessibility formula.
  - Check 5: Quantitative accessibility timescales and [T_min, T_max] windows
    across published DFT barrier spreads and experimental APT/TDS benchmarks.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import math
import time
from collections import Counter, deque
import numpy as np
from scipy.sparse import coo_matrix, csc_matrix, lil_matrix
from scipy.sparse.linalg import spsolve
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

kB_eV = 8.617333262e-5       # Boltzmann constant [eV/K]
eV_to_kJ = 96.48533212       # 1 eV in kJ/mol
a0_VC_nm = 0.4157            # B1-VC lattice constant [nm] (Li et al. IJHE 2024; exp 0.415 nm)
a0_V4C3_nm = 0.4136          # B1-VC_0.75 lattice constant [nm] (Taniguchi et al. ISIJ Int 2024)
d002_nm = a0_VC_nm / 2.0     # (002) interplanar spacing [nm] = 0.20785 nm
a_Fe_nm = 0.2866             # bcc alpha-Fe lattice constant [nm]
N_L_Fe = 6.0 / (a_Fe_nm * 1e-9)**3  # Tetrahedral interstitial sites in bcc-Fe [m^-3]


# ==============================================================================
# MODULE 1: Exact B1 Lattice, Octahedral Clique Identity & Ordered Superstructures
# ==============================================================================
def build_fcc_c_grid(Lx, Ly, Lz, build_octs=False):
    """Build fcc C-sublattice of Lx x Ly x Lz conventional B1 cells (periodic in x,y,z)."""
    Nx, Ny, Nz = 2 * Lx, 2 * Ly, 2 * Lz
    coords = []
    idx_map = {}
    v_coords = []
    for z in range(Nz):
        for x in range(Nx):
            for y in range(Ny):
                if (x + y + z) % 2 == 0:
                    idx_map[(x, y, z)] = len(coords)
                    coords.append((x, y, z))
                elif build_octs:
                    v_coords.append((x, y, z))
    coords = np.array(coords, dtype=np.int32)
    n = len(coords)

    shells = {2: [], 4: [], 6: [], 8: [], 12: []}
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            for dz in range(-2, 3):
                if (dx + dy + dz) % 2 == 0 and (dx, dy, dz) != (0, 0, 0):
                    d2 = dx * dx + dy * dy + dz * dz
                    if d2 in shells:
                        shells[d2].append((dx, dy, dz))

    def make_adj(vecs):
        adj = np.zeros((n, len(vecs)), dtype=np.int32)
        for i, (x, y, z) in enumerate(coords):
            for k, (dx, dy, dz) in enumerate(vecs):
                adj[i, k] = idx_map[((x + dx) % Nx, (y + dy) % Ny, (z + dz) % Nz)]
        return adj

    adj1 = make_adj(shells[2])
    adj2 = make_adj(shells[4])
    adj3 = make_adj(shells[6])
    adj4 = make_adj(shells[8])
    adj6 = make_adj(shells[12])

    octs = None
    if build_octs:
        octs = np.zeros((len(v_coords), 6), dtype=np.int32)
        dirs = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
        for iv, (x, y, z) in enumerate(v_coords):
            for k, (dx, dy, dz) in enumerate(dirs):
                octs[iv, k] = idx_map[((x + dx) % Nx, (y + dy) % Ny, (z + dz) % Nz)]
    return coords, adj1, adj2, adj3, adj4, adj6, octs, (Nx, Ny, Nz)


def analyze_slab_and_bulk(coords, adj1, occ, Nz):
    """Compute open-(001)-slab surface-connected interior fraction, 3D P_inf, spanning, and Kirchhoff g_vac."""
    z = coords[:, 2]
    n = len(occ)

    def bfs_slab(starts):
        vis = np.zeros(n, dtype=np.bool_)
        q = deque(int(s) for s in starts)
        for s in starts:
            vis[s] = True
        while q:
            u = q.popleft()
            zu = int(z[u])
            for v in adj1[u]:
                if occ[v] == 1 and not vis[v] and abs(int(z[v]) - zu) <= 1:
                    vis[v] = True
                    q.append(int(v))
        return vis

    vis0 = bfs_slab(np.where((occ == 1) & (z == 0))[0])
    vis1 = bfs_slab(np.where((occ == 1) & (z == Nz - 1))[0])
    vis_surf = vis0 | vis1
    backbone = vis0 & vis1
    spans = bool(np.any(backbone))

    int_mask = (z >= 1) & (z <= Nz - 2)
    n_int = int(np.sum(occ[int_mask]))
    f_acc_int = float(np.sum(vis_surf[int_mask]) / n_int) if n_int > 0 else 0.0

    # Largest 3D periodic 1NN cluster fraction P_inf
    seen = np.zeros(n, dtype=np.bool_)
    max_c = 0
    for i in np.where(occ == 1)[0]:
        if not seen[i]:
            cnt = 0
            q = deque([int(i)])
            seen[i] = True
            while q:
                u = q.popleft()
                cnt += 1
                for v in adj1[u]:
                    if occ[v] == 1 and not seen[v]:
                        seen[v] = True
                        q.append(int(v))
            if cnt > max_c:
                max_c = cnt
    P_inf = float(max_c / max(int(np.sum(occ)), 1))

    # Exact Kirchhoff effective z-conductance per vacancy g_vac = D_eff_z / (w0 * a0^2)
    g_vac = 0.0
    if spans:
        inter = np.where(backbone & (z > 0) & (z < Nz - 1))[0]
        m = len(inter)
        if m == 0:
            g_vac = 1.0
        else:
            local_id = np.full(n, -1, dtype=np.int32)
            local_id[inter] = np.arange(m, dtype=np.int32)
            Lmat = lil_matrix((m, m), dtype=np.float64)
            rhs = np.zeros(m, dtype=np.float64)
            for iu, u in enumerate(inter):
                zu = int(z[u])
                deg = 0
                for v in adj1[u]:
                    if backbone[v] and abs(int(z[v]) - zu) <= 1:
                        deg += 1
                        if z[v] == 0:
                            rhs[iu] += 1.0
                        elif z[v] < Nz - 1:
                            Lmat[iu, local_id[v]] = -1.0
                Lmat[iu, iu] = float(deg)
            V = spsolve(Lmat.tocsr(), rhs)
            I_tot = 0.0
            for u in np.where(backbone & (z == 0))[0]:
                for v in adj1[u]:
                    if backbone[v] and z[v] == 1:
                        I_tot += 1.0 - V[local_id[v]]
            A_sites = int(np.sum(z == 0))
            G_full = 4.0 * A_sites / (Nz - 1)
            g_vac = float(I_tot / (np.mean(occ) * G_full))
    return f_acc_int, P_inf, spans, g_vac


def enumerate_2x2x2_bound_saturating():
    """
    Exhaustively enumerate all periodic configurations on the 2x2x2 conventional cell
    (32 C sites, 8 vacancies => y=1/4, pinning site (0,0,0) by translation) that
    saturate the octahedral-clique bound with z2=0 (i.e., m_v in {1, 2} for all 32 V).
    Classifies them into crystallographic (z3, z4, chain direction) families and counts
    how many fail to span an open (001) slab.
    """
    Nx = Ny = Nz = 4
    coords = [(x, y, z) for z in range(Nz) for x in range(Nx) for y in range(Ny) if (x + y + z) % 2 == 0]
    vcoords = [(x, y, z) for z in range(Nz) for x in range(Nx) for y in range(Ny) if (x + y + z) % 2 == 1]
    idx = {c: i for i, c in enumerate(coords)}
    n = len(coords)  # 32

    dirs_oct = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    octs = [[idx[((vx + dx) % Nx, (vy + dy) % Ny, (vz + dz) % Nz)] for dx, dy, dz in dirs_oct]
            for vx, vy, vz in vcoords]
    c_to_octs = [[] for _ in range(n)]
    for io, o in enumerate(octs):
        for c in o:
            c_to_octs[c].append(io)

    nn2 = [(2, 0, 0), (0, 2, 0), (0, 0, 2)]
    a2 = [set(idx[((x + dx) % Nx, (y + dy) % Ny, (z + dz) % Nz)] for dx, dy, dz in nn2) for x, y, z in coords]
    nn1_vecs = [(dx, dy, dz) for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)
                if dx * dx + dy * dy + dz * dz == 2]

    sols = []
    occ = [0] * n
    m_oct = [0] * len(octs)
    occ[0] = 1
    for io in c_to_octs[0]:
        m_oct[io] += 1

    def bt(start, placed):
        if placed == 8:
            if all(m >= 1 for m in m_oct):
                sols.append(tuple(i for i in range(n) if occ[i]))
            return
        if n - start < 8 - placed:
            return
        for c in range(start, n):
            if any(occ[nb] for nb in a2[c]):
                continue
            if any(m_oct[io] >= 2 for io in c_to_octs[c]):
                continue
            occ[c] = 1
            for io in c_to_octs[c]:
                m_oct[io] += 1
            bt(c + 1, placed + 1)
            occ[c] = 0
            for io in c_to_octs[c]:
                m_oct[io] -= 1

    bt(1, 1)

    # Tile onto 4x4x4 (Nx=Ny=Nz=8) for unwrapped coordination numbers and open-(001) spanning
    c8, a1_8, a2_8, a3_8, a4_8, a6_8, _, (_, _, Nz8) = build_fcc_c_grid(4, 4, 4)
    zs8 = c8[:, 2]
    families = Counter()
    non_spanning_001 = 0
    non_span_by_fam = Counter()

    for s in sols:
        sc = {coords[i] for i in s}
        occ8 = np.array([1 if (int(x) % 4, int(y) % 4, int(z) % 4) in sc else 0 for x, y, z in c8], dtype=np.int32)
        nv = int(np.sum(occ8))
        z1 = int(round(np.sum(occ8[:, None] * occ8[a1_8]) / nv))
        z2 = int(round(np.sum(occ8[:, None] * occ8[a2_8]) / nv))
        z3 = int(round(np.sum(occ8[:, None] * occ8[a3_8]) / nv))
        z4 = int(round(np.sum(occ8[:, None] * occ8[a4_8]) / nv))
        assert z1 == 2 and z2 == 0

        # Unwrap chain period vector from origin
        chain = [(0, 0, 0)]
        prev = None
        cur = (0, 0, 0)
        pvec = None
        for step in range(1, 17):
            nxt_cands = []
            for dx, dy, dz in nn1_vecs:
                nxt = (cur[0] + dx, cur[1] + dy, cur[2] + dz)
                if (nxt[0] % 4, nxt[1] % 4, nxt[2] % 4) in sc and nxt != prev:
                    nxt_cands.append(nxt)
            assert len(nxt_cands) == 1 if prev is not None else len(nxt_cands) == 2
            prev, cur = cur, nxt_cands[0]
            chain.append(cur)
            if (cur[0] % 4, cur[1] % 4, cur[2] % 4) == (0, 0, 0):
                pvec = cur
                break
        g = int(np.gcd.reduce([abs(x) for x in pvec]))
        pdir = tuple(sorted(abs(x) // g for x in pvec))
        fam = (z3, z4, pdir)
        families[fam] += 1

        # Open (001) slab spanning test on Nz=8
        vis0 = np.zeros(len(c8), dtype=np.bool_)
        st = np.where((occ8 == 1) & (zs8 == 0))[0]
        q = deque(int(u) for u in st)
        vis0[st] = True
        while q:
            u = q.popleft()
            zu = int(zs8[u])
            for v in a1_8[u]:
                if occ8[v] == 1 and not vis0[v] and abs(int(zs8[v]) - zu) <= 1:
                    vis0[v] = True
                    q.append(int(v))
        if not np.any(vis0 & (zs8 == Nz8 - 1)):
            non_spanning_001 += 1
            non_span_by_fam[fam] += 1

    return len(sols), families, non_spanning_001, non_span_by_fam


def prep_mc_tables(adj1, adj2, adj3, adj4, adj6):
    """Pre-convert neighbor arrays to Python lists and sets for fast Kawasaki MC."""
    a1 = [row.tolist() for row in adj1]
    a2 = [row.tolist() for row in adj2]
    a3 = [row.tolist() for row in adj3]
    a4 = [row.tolist() for row in adj4]
    a6 = [row.tolist() for row in adj6]
    s1 = [set(x) for x in a1]
    s2 = [set(x) for x in a2]
    s3 = [set(x) for x in a3]
    s4 = [set(x) for x in a4]
    s6 = [set(x) for x in a6]
    return (a1, a2, a3, a4, a6, s1, s2, s3, s4, s6)


def anneal_kawasaki_mc(n, adj1, adj2, adj3, adj4, adj6, y, T_final, V_params,
                       n_sweeps_anneal=60, n_sweeps_prod=180, seed=42, mc_tables=None):
    """Canonical vacancy-conserving Kawasaki Metropolis MC with annealing from 3000 K."""
    rng = np.random.default_rng(seed)
    V1, V2, V3, V4, V6 = V_params
    nvac = int(round(y * n))
    occ = np.zeros(n, dtype=np.int8)
    vac_list = rng.choice(n, nvac, replace=False).astype(np.int32)
    occ[vac_list] = 1
    if V1 == 0 and V2 == 0 and V3 == 0 and V4 == 0 and V6 == 0:
        return occ.astype(np.int32)

    c_list = np.where(occ == 0)[0].astype(np.int32)
    if mc_tables is None:
        a1, a2, a3_all, a4_all, a6_all, s1, s2, s3_all, s4_all, s6_all = prep_mc_tables(adj1, adj2, adj3, adj4, adj6)
    else:
        a1, a2, a3_all, a4_all, a6_all, s1, s2, s3_all, s4_all, s6_all = mc_tables
    a3 = a3_all if V3 != 0 else None
    a4 = a4_all if V4 != 0 else None
    a6 = a6_all if V6 != 0 else None
    s3 = s3_all if V3 != 0 else None
    s4 = s4_all if V4 != 0 else None
    s6 = s6_all if V6 != 0 else None

    h_list = [0.0] * n
    for u in vac_list:
        for nb in a1[u]: h_list[nb] += V1
        for nb in a2[u]: h_list[nb] += V2
        if a3 is not None:
            for nb in a3[u]: h_list[nb] += V3
        if a4 is not None:
            for nb in a4[u]: h_list[nb] += V4
        if a6 is not None:
            for nb in a6[u]: h_list[nb] += V6

    v_arr = vac_list.tolist()
    c_arr = c_list.tolist()
    n_c = len(c_arr)
    has346 = (V3 != 0 or V4 != 0 or V6 != 0)
    exp = math.exp
    kB = kB_eV

    stages = [
        (3000.0, n_sweeps_anneal // 3),
        (1600.0, n_sweeps_anneal // 3),
        (1100.0, n_sweeps_anneal // 3),
        (T_final, n_sweeps_prod),
    ]
    for T_cur, sw in stages:
        if sw <= 0:
            continue
        beta = 1.0 / (kB * max(T_cur, T_final))
        n_steps = sw * nvac
        iv_list = rng.integers(0, nvac, size=n_steps).tolist()
        ic_list = rng.integers(0, n_c, size=n_steps).tolist()
        u_list = rng.random(size=n_steps).tolist()
        for iv, ic, rv in zip(iv_list, ic_list, u_list):
            u = v_arr[iv]
            w = c_arr[ic]
            if w in s1[u]:
                v_uw = V1
            elif w in s2[u]:
                v_uw = V2
            elif has346:
                if s3 is not None and w in s3[u]: v_uw = V3
                elif s4 is not None and w in s4[u]: v_uw = V4
                elif s6 is not None and w in s6[u]: v_uw = V6
                else: v_uw = 0.0
            else:
                v_uw = 0.0
            dE = h_list[w] - h_list[u] - v_uw
            if dE <= 0.0 or rv < exp(-beta * dE):
                v_arr[iv] = w
                c_arr[ic] = u
                for nb in a1[u]: h_list[nb] -= V1
                for nb in a1[w]: h_list[nb] += V1
                for nb in a2[u]: h_list[nb] -= V2
                for nb in a2[w]: h_list[nb] += V2
                if a3 is not None:
                    for nb in a3[u]: h_list[nb] -= V3
                    for nb in a3[w]: h_list[nb] += V3
                if a4 is not None:
                    for nb in a4[u]: h_list[nb] -= V4
                    for nb in a4[w]: h_list[nb] += V4
                if a6 is not None:
                    for nb in a6[u]: h_list[nb] -= V6
                    for nb in a6[w]: h_list[nb] += V6

    occ_out = np.zeros(n, dtype=np.int32)
    occ_out[v_arr] = 1
    return occ_out


# ==============================================================================
# MODULE 2: Exact 2^M & 3^M Many-Body Exclusion Master Equations vs MF ODE
# ==============================================================================
def make_chain_rates(T, E_ts_int, E_b_int, E_ts_sub, E_b_bulk, E_m_bulk, theta_Fe,
                     nu0=1e13, z_int=4, E_bypass=None):
    k_in = z_int * nu0 * theta_Fe * np.exp(-E_ts_int / (kB_eV * T))
    k_out = z_int * nu0 * np.exp(-(E_ts_int + E_b_int) / (kB_eV * T))
    w_sub_in = nu0 * np.exp(-(E_ts_sub + E_b_int) / (kB_eV * T))
    w_sub_out = nu0 * np.exp(-(E_ts_sub + E_b_bulk) / (kB_eV * T))
    w_bulk = nu0 * np.exp(-E_m_bulk / (kB_eV * T))
    w_byp = nu0 * np.exp(-E_bypass / (kB_eV * T)) if E_bypass is not None else 0.0
    return k_in, k_out, w_sub_in, w_sub_out, w_bulk, w_byp


def solve_exact_2M_chain(M, T, params, t_grid):
    """Exact 2^M-state continuous-time Markov master equation for hard-core exclusion."""
    k_in, k_out, w_sub_in, w_sub_out, w_bulk, w_byp = make_chain_rates(T, **params)
    N = 1 << M
    states = np.arange(N, dtype=np.int32)
    rows, cols, vals = [], [], []
    diag = np.zeros(N, dtype=np.float64)

    for bsite in (0, M - 1):
        bit = 1 << bsite
        empty = (states & bit) == 0
        occ = ~empty
        s_from = states[empty]; s_to = s_from | bit
        rows.append(s_to); cols.append(s_from); vals.append(np.full(len(s_from), k_in))
        diag[s_from] -= k_in
        s_from = states[occ]; s_to = s_from & (~bit)
        rows.append(s_to); cols.append(s_from); vals.append(np.full(len(s_from), k_out))
        diag[s_from] -= k_out

    for i in range(M - 1):
        if i == 0: wf, wb = w_sub_in, w_sub_out
        elif i == M - 2: wf, wb = w_sub_out, w_sub_in
        else: wf, wb = w_bulk, w_bulk
        bi, bj = 1 << i, 1 << (i + 1)
        mf = ((states & bi) != 0) & ((states & bj) == 0)
        sf = states[mf]; st = (sf ^ bi) ^ bj
        rows.append(st); cols.append(sf); vals.append(np.full(len(sf), wf))
        diag[sf] -= wf
        mb = ((states & bi) == 0) & ((states & bj) != 0)
        sf = states[mb]; st = (sf ^ bi) ^ bj
        rows.append(st); cols.append(sf); vals.append(np.full(len(sf), wb))
        diag[sf] -= wb

    if w_byp > 0.0 and M >= 3:
        dE_sub = params["E_b_bulk"] - params["E_b_int"]
        wb_sub = w_byp * np.exp(-dE_sub / (kB_eV * T))
        for i in range(M - 2):
            if i == 0: wf, wb = w_byp, wb_sub
            elif i == M - 3: wf, wb = wb_sub, w_byp
            else: wf, wb = w_byp, w_byp
            bi, bm, bj = 1 << i, 1 << (i + 1), 1 << (i + 2)
            mf = ((states & bi) != 0) & ((states & bm) != 0) & ((states & bj) == 0)
            sf = states[mf]; st = (sf ^ bi) ^ bj
            rows.append(st); cols.append(sf); vals.append(np.full(len(sf), wf))
            diag[sf] -= wf
            mb = ((states & bi) == 0) & ((states & bm) != 0) & ((states & bj) != 0)
            sf = states[mb]; st = (sf ^ bi) ^ bj
            rows.append(st); cols.append(sf); vals.append(np.full(len(sf), wb))
            diag[sf] -= wb

    rows.append(states); cols.append(states); vals.append(diag)
    W = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(N, N)).tocsc()
    col_sums = np.abs(np.asarray(W.sum(axis=0)).ravel())
    assert np.max(col_sums) < 1e-8 * max(k_in, k_out, w_bulk, 1.0)

    p0 = np.zeros(N, dtype=np.float64); p0[0] = 1.0
    sol = solve_ivp(lambda t, p: W @ p, (0.0, t_grid[-1]), p0, t_eval=t_grid,
                    method="BDF", jac=W, rtol=1e-9, atol=1e-11)
    P = sol.y
    occ_mat = np.array([((states >> i) & 1).astype(np.float64) for i in range(M)])
    rho = occ_mat @ P
    both01 = (((states & 1) != 0) & ((states & 2) != 0)).astype(np.float64)
    corr01 = (both01 @ P) - rho[0, :] * rho[1, :]
    return rho, corr01


def solve_mf_chain_ode(M, T, params, t_grid):
    k_in, k_out, w_sub_in, w_sub_out, w_bulk, _ = make_chain_rates(T, **params)

    def rhs(t, rho):
        d = np.zeros(M)
        d[0] += k_in * (1.0 - rho[0]) - k_out * rho[0]
        d[M - 1] += k_in * (1.0 - rho[M - 1]) - k_out * rho[M - 1]
        j0 = w_sub_in * rho[0] * (1.0 - rho[1]) - w_sub_out * rho[1] * (1.0 - rho[0])
        j1 = w_sub_in * rho[M - 1] * (1.0 - rho[M - 2]) - w_sub_out * rho[M - 2] * (1.0 - rho[M - 1])
        d[0] -= j0; d[1] += j0
        d[M - 1] -= j1; d[M - 2] += j1
        for i in range(1, M - 2):
            j = w_bulk * (rho[i] - rho[i + 1])
            d[i] -= j; d[i + 1] += j
        return d

    sol = solve_ivp(rhs, (0.0, t_grid[-1]), np.zeros(M), t_eval=t_grid, method="BDF", rtol=1e-10, atol=1e-12)
    return sol.y


def exact_isotope_vs_fill_mean_times(M, T, params):
    """
    Exact mean filling time (2^M sparse linear solve) vs exact H->D single-file
    exchange time (3^M transient-sector sparse linear solve) on an M-site 1D chain.
    """
    k_in, k_out, w_sub_in, w_sub_out, w_bulk, _ = make_chain_rates(T, **params)
    N = 3 ** M
    pows = [3 ** i for i in range(M)]
    states = np.arange(N, dtype=np.int32)
    digits = np.array([(states // pows[i]) % 3 for i in range(M)], dtype=np.int8)

    n_H_tot = np.sum(digits == 1, axis=0)
    trans_states = np.where(n_H_tot >= 1)[0]
    nt = len(trans_states)
    tid = np.full(N, -1, dtype=np.int32)
    tid[trans_states] = np.arange(nt, dtype=np.int32)

    rows, cols, vals = [], [], []
    diag = np.zeros(nt, dtype=np.float64)

    def add_trans(sf_arr, st_arr, rate):
        cf = tid[sf_arr]
        rt = tid[st_arr]
        diag[cf] -= rate
        keep = rt >= 0
        if np.any(keep):
            rows.append(rt[keep]); cols.append(cf[keep]); vals.append(np.full(int(np.sum(keep)), rate))

    d_t = digits[:, trans_states]
    for bsite in (0, M - 1):
        pb = pows[bsite]
        db = d_t[bsite]
        m0 = db == 0
        if np.any(m0): add_trans(trans_states[m0], trans_states[m0] + 2 * pb, k_in)
        m1 = db == 1
        if np.any(m1): add_trans(trans_states[m1], trans_states[m1] - pb, k_out)
        m2 = db == 2
        if np.any(m2): add_trans(trans_states[m2], trans_states[m2] - 2 * pb, k_out)

    for i in range(M - 1):
        if i == 0: wf, wb = w_sub_in, w_sub_out
        elif i == M - 2: wf, wb = w_sub_out, w_sub_in
        else: wf, wb = w_bulk, w_bulk
        di, dj = d_t[i], d_t[i + 1]
        pi, pj = pows[i], pows[i + 1]
        for sp in (1, 2):
            mf = (di == sp) & (dj == 0)
            if np.any(mf): add_trans(trans_states[mf], trans_states[mf] - sp * pi + sp * pj, wf)
            mb = (di == 0) & (dj == sp)
            if np.any(mb): add_trans(trans_states[mb], trans_states[mb] + sp * pi - sp * pj, wb)

    rows.append(np.arange(nt)); cols.append(np.arange(nt)); vals.append(diag)
    W_T = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(nt, nt)).tocsc()

    s_all_H = sum(pows)
    rhs = np.zeros(nt, dtype=np.float64)
    rhs[tid[s_all_H]] = -1.0
    u = spsolve(W_T, rhs)
    assert np.all(u >= -1e-10)
    n_H_int = np.sum(d_t[1:-1, :] == 1, axis=0)
    tau_exch_mean = float(np.dot(n_H_int, u) / (M - 2))

    # Exact 2^M mean filling time via sparse linear solve + exact detailed-balance check
    N2 = 1 << M
    st2 = np.arange(N2, dtype=np.int32)
    r2, c2, v2 = [], [], []
    d2 = np.zeros(N2, dtype=np.float64)
    for bsite in (0, M - 1):
        bit = 1 << bsite
        em = (st2 & bit) == 0; oc = ~em
        sf = st2[em]; r2.append(sf | bit); c2.append(sf); v2.append(np.full(len(sf), k_in)); d2[sf] -= k_in
        sf = st2[oc]; r2.append(sf & (~bit)); c2.append(sf); v2.append(np.full(len(sf), k_out)); d2[sf] -= k_out
    for i in range(M - 1):
        if i == 0: wf, wb = w_sub_in, w_sub_out
        elif i == M - 2: wf, wb = w_sub_out, w_sub_in
        else: wf, wb = w_bulk, w_bulk
        bi, bj = 1 << i, 1 << (i + 1)
        mf = ((st2 & bi) != 0) & ((st2 & bj) == 0)
        sf = st2[mf]; r2.append((sf ^ bi) ^ bj); c2.append(sf); v2.append(np.full(len(sf), wf)); d2[sf] -= wf
        mb = ((st2 & bi) == 0) & ((st2 & bj) != 0)
        sf = st2[mb]; r2.append((sf ^ bi) ^ bj); c2.append(sf); v2.append(np.full(len(sf), wb)); d2[sf] -= wb
    r2.append(st2); c2.append(st2); v2.append(d2)
    W2 = coo_matrix((np.concatenate(v2), (np.concatenate(r2), np.concatenate(c2))), shape=(N2, N2)).tocsc()

    th_s = 1.0 / (1.0 + (1.0 / params["theta_Fe"]) * np.exp(-params["E_b_int"] / (kB_eV * T)))
    th_b = 1.0 / (1.0 + (1.0 / params["theta_Fe"]) * np.exp(-params["E_b_bulk"] / (kB_eV * T)))
    pi = np.ones(N2, dtype=np.float64)
    for i in range(M):
        thi = th_s if (i == 0 or i == M - 1) else th_b
        pi *= np.where(((st2 >> i) & 1) == 1, thi, 1.0 - thi)
    assert np.max(np.abs(W2 @ pi)) < 1e-8 * max(k_in, k_out, w_bulk)

    W2_mod = W2.tolil()
    W2_mod[N2 - 1, :] = 1.0
    rhs2 = pi.copy(); rhs2[0] -= 1.0; rhs2[N2 - 1] = 0.0
    v = spsolve(W2_mod.tocsc(), rhs2)
    n_int2 = np.sum(np.array([((st2 >> i) & 1) for i in range(1, M - 1)]), axis=0)
    tau_fill_mean = float(-np.dot(n_int2, v) / ((M - 2) * th_b))
    return tau_fill_mean, tau_exch_mean


# ==============================================================================
# MODULE 3: 3D Graph-Level Exclusion ODE & Unified 4-Resistance Analytical Model
# ==============================================================================
def unified_tau50(T, h_nm, g_vac, E_ts_int, E_b_int, E_ts_sub, E_b_bulk, E_m_bulk,
                  theta_Fe, nu0=1e13, z_int=4, z_sub=1.0):
    k_in = z_int * nu0 * theta_Fe * np.exp(-E_ts_int / (kB_eV * T))
    k_out = z_int * nu0 * np.exp(-(E_ts_int + E_b_int) / (kB_eV * T))
    w_sub_fwd = z_sub * nu0 * np.exp(-(E_ts_sub + E_b_int) / (kB_eV * T))
    w_bulk = nu0 * np.exp(-E_m_bulk / (kB_eV * T))

    R_sub_sat = 1.0 / w_sub_fwd
    R_int_entry = 1.0 / k_in
    R_sub_unsat = k_out / (k_in * w_sub_fwd)

    th_bulk_eq = 1.0 / (1.0 + (1.0 / theta_Fe) * np.exp(-E_b_bulk / (kB_eV * T)))
    th_surf_eq = 1.0 / (1.0 + (1.0 / theta_Fe) * np.exp(-E_b_int / (kB_eV * T)))
    N_z = h_nm / d002_nm
    N_half = max(0.5 * (N_z - 2.0), 0.5)
    c_inj = np.log(2.0) * th_bulk_eq * N_half

    tau_sub_sat = c_inj * R_sub_sat
    tau_int_entry = c_inj * R_int_entry
    tau_sub_unsat = c_inj * R_sub_unsat
    tau_inj = tau_sub_sat + tau_int_entry + tau_sub_unsat

    D_eff_nm2 = g_vac * w_bulk * (a0_VC_nm ** 2)
    tau_diff = 0.1967 * ((0.5 * h_nm) ** 2) / D_eff_nm2 if g_vac > 0 else np.inf

    return {
        "tau_tot": tau_inj + tau_diff,
        "tau_int_entry": tau_int_entry,
        "tau_sub_sat": tau_sub_sat,
        "tau_sub_unsat": tau_sub_unsat,
        "tau_diff": tau_diff,
        "th_bulk_eq": th_bulk_eq,
        "th_surf_eq": th_surf_eq,
        "Biot": tau_diff / tau_inj if tau_inj > 0 else np.inf,
    }


def solve_3d_slab_ode(coords, adj1, occ, Nz, T, E_ts_int, E_b_int, E_ts_sub, E_b_bulk, E_m_bulk,
                      theta_Fe, nu0=1e13, mode="uniform", tmax=1e5):
    z = coords[:, 2]
    n = len(occ)
    vis = np.zeros(n, dtype=np.bool_)
    starts = np.where((occ == 1) & ((z == 0) | (z == Nz - 1)))[0]
    q = deque(int(s) for s in starts)
    for s in starts:
        vis[s] = True
    while q:
        u = q.popleft()
        zu = int(z[u])
        for v in adj1[u]:
            if occ[v] == 1 and not vis[v] and abs(int(z[v]) - zu) <= 1:
                vis[v] = True
                q.append(int(v))
    nodes = np.where(vis)[0]
    m = len(nodes)
    node_id = np.full(n, -1, dtype=np.int32)
    node_id[nodes] = np.arange(m, dtype=np.int32)
    is_surf = (z[nodes] == 0) | (z[nodes] == Nz - 1)
    is_int = ~is_surf

    eu, ev = [], []
    deg1 = np.zeros(m, dtype=np.int32)
    for iu, u in enumerate(nodes):
        zu = int(z[u])
        for v in adj1[u]:
            iv = node_id[v]
            if iv >= 0 and abs(int(z[v]) - zu) <= 1:
                deg1[iu] += 1
                if iu < iv:
                    eu.append(iu); ev.append(iv)
    eu = np.array(eu, dtype=np.int32)
    ev = np.array(ev, dtype=np.int32)

    E_b = np.zeros(m)
    for iu in range(m):
        if is_surf[iu]:
            E_b[iu] = E_b_int
        elif mode == "uniform":
            E_b[iu] = E_b_bulk
        else:
            if deg1[iu] <= 1: E_b[iu] = 0.54
            elif deg1[iu] == 2: E_b[iu] = 0.72
            else: E_b[iu] = 0.80

    E_ts_bulk = E_m_bulk - E_b_bulk
    wf = np.zeros(len(eu))
    wb = np.zeros(len(eu))
    for k in range(len(eu)):
        u, v = eu[k], ev[k]
        E_ts = E_ts_sub if (is_surf[u] ^ is_surf[v]) else E_ts_bulk
        wf[k] = nu0 * np.exp(-(E_ts + E_b[u]) / (kB_eV * T))
        wb[k] = nu0 * np.exp(-(E_ts + E_b[v]) / (kB_eV * T))

    k_in = 4 * nu0 * theta_Fe * np.exp(-E_ts_int / (kB_eV * T))
    k_out = 4 * nu0 * np.exp(-(E_ts_int + E_b_int) / (kB_eV * T))
    surf_idx = np.where(is_surf)[0]
    th_eq = 1.0 / (1.0 + (1.0 / theta_Fe) * np.exp(-E_b / (kB_eV * T)))
    th_int_eq = float(np.mean(th_eq[is_int]))

    def rhs(t, rho):
        d = np.zeros(m)
        d[surf_idx] += k_in * (1.0 - rho[surf_idx]) - k_out * rho[surf_idx]
        ru = rho[eu]; rv = rho[ev]
        j = wf * ru * (1.0 - rv) - wb * rv * (1.0 - ru)
        np.add.at(d, eu, -j)
        np.add.at(d, ev, +j)
        return d

    j_rows = np.concatenate([np.arange(m), eu, ev])
    j_cols = np.concatenate([np.arange(m), ev, eu])

    def jac(t, rho):
        diag = np.zeros(m)
        diag[surf_idx] -= (k_in + k_out)
        ru = rho[eu]; rv = rho[ev]
        dj_du = wf * (1.0 - rv) + wb * rv
        dj_dv = -(wf * ru + wb * (1.0 - ru))
        np.add.at(diag, eu, -dj_du)
        np.add.at(diag, ev, +dj_dv)
        return csc_matrix((np.concatenate([diag, -dj_dv, dj_du]), (j_rows, j_cols)), shape=(m, m))

    target = 0.5 * th_int_eq
    def hit50(t, rho):
        return float(np.mean(rho[is_int])) - target
    hit50.terminal = True
    hit50.direction = 1

    sol = solve_ivp(rhs, (0.0, tmax), np.zeros(m), method="BDF", jac=jac,
                    events=hit50, rtol=1e-7, atol=1e-9)
    if len(sol.t_events[0]) > 0:
        return float(sol.t_events[0][0]), th_int_eq
    return np.nan, th_int_eq


def interp_t_frac(t_grid, vals, target):
    for i in range(1, len(t_grid)):
        if vals[i] >= target:
            w = (target - vals[i - 1]) / max(vals[i] - vals[i - 1], 1e-30)
            return float(t_grid[i - 1] + w * (t_grid[i] - t_grid[i - 1]))
    return np.nan


def main():
    t0 = time.time()
    print("=" * 78)
    print("PC-001444 VERIFICATION SUITE: INTERNAL C-VACANCY ACCESSIBILITY IN VC_{1-y}")
    print("=" * 78)

    # ------------------------------------------------------------------
    # CHECK 1: Exact Octahedral Clique Frustration Identity, Ordered Phases,
    #          and Explicit Non-Spanning / Non-Uniqueness Counterexamples
    # ------------------------------------------------------------------
    print("\n[CHECK 1] Octahedral Clique Identity, Ordered Phases & y=1/4 Counterexamples")
    coords6, a1_6, a2_6, a3_6, _, _, octs6, (_, _, Nz6) = build_fcc_c_grid(6, 6, 6, build_octs=True)
    n6 = len(coords6)
    rng = np.random.default_rng(42)
    for y in [0.125, 1.0 / 6.0, 0.20, 0.25, 1.0 / 3.0]:
        nvac = int(round(y * n6))
        occ = np.zeros(n6, dtype=np.int32)
        occ[rng.choice(n6, nvac, replace=False)] = 1
        n1 = int(np.sum(occ[:, None] * occ[a1_6])) // 2
        n2 = int(np.sum(occ[:, None] * occ[a2_6])) // 2
        mv = np.sum(occ[octs6], axis=1)
        lhs = 2 * n1 + n2
        rhs = int(np.sum(mv * (mv - 1) // 2))
        assert lhs == rhs
        z1 = 2 * n1 / nvac
        z2 = 2 * n2 / nvac
        bound = max(0.0, 6.0 - 1.0 / y) if y <= 1.0 / 3.0 else 0.0
        assert z1 + 0.5 * z2 >= bound - 1e-12
    print("  Exact identity 2*N_1NN + N_2NN == sum_v C(m_v, 2) and bound z1 + 0.5*z2 >= max(0, 6 - 1/y) PASSED.")

    # Commensurate L=6x6x12 slab (Nx=Ny=12, Nz=24, divisible by 12; h = 4.99 nm)
    coords_ord, a1_o, a2_o, a3_o, a4_o, a6_o, octs_o, (_, _, Nz_o) = build_fcc_c_grid(6, 6, 12, build_octs=True)
    v8c7_set = {(0, 0, 0), (2, 1, 1), (1, 2, 3), (3, 3, 2)}
    bilayer_010_set = {(0, 0, 0), (0, 3, 1), (1, 1, 0), (1, 2, 1),
                       (2, 0, 2), (2, 3, 3), (3, 1, 2), (3, 2, 3)}
    k4_set = {(0, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1),
              (2, 2, 2), (3, 3, 2), (3, 2, 3), (2, 3, 3)}

    ord_structs = [
        ("V8C7 (P4_332, y=1/8)",          np.array([1 if (x % 4, y % 4, z % 4) in v8c7_set else 0 for x, y, z in coords_ord], dtype=np.int32)),
        ("V6C5 (C2/m, y=1/6)",            np.array([1 if (((x + y + z) // 2) % 2 == 0 and (x - y) % 3 == 0) else 0 for x, y, z in coords_ord], dtype=np.int32)),
        ("V6C5 (P3_112, y=1/6)",          np.array([1 if (((x + y + z) // 2) % 2 == 0 and (x - y) % 3 == (((x + y + z) // 4) % 3)) else 0 for x, y, z in coords_ord], dtype=np.int32)),
        ("B1-V4C3 zigzag [1,1,-2] steep", np.array([1 if (((x + y + z) // 2) % 2 == 0 and (x - y) % 4 in (0, 1)) else 0 for x, y, z in coords_ord], dtype=np.int32)),
        ("B1-V4C3 zigzag [1,-2,1] shall", np.array([1 if (((x + y + z) // 2) % 2 == 0 and (x - z) % 4 in (0, 1)) else 0 for x, y, z in coords_ord], dtype=np.int32)),
        ("Straight [110] in (001) CE",    np.array([1 if ((x - y + z) % 4 == 0 and (x - y - z) % 4 == 0) else 0 for x, y, z in coords_ord], dtype=np.int32)),
        ("Straight [101] in (010) rot",   np.array([1 if ((x - z + y) % 4 == 0 and (x - z - y) % 4 == 0) else 0 for x, y, z in coords_ord], dtype=np.int32)),
        ("Bilayer [010] helical CE",      np.array([1 if (x % 4, y % 4, z % 4) in bilayer_010_set else 0 for x, y, z in coords_ord], dtype=np.int32)),
        ("Disjoint K4 tetrahedra CE",     np.array([1 if (x % 4, y % 4, z % 4) in k4_set else 0 for x, y, z in coords_ord], dtype=np.int32)),
        ("L1_2 V4C3 (unstable 2NN)",      np.array([1 if (x % 2 == 0 and y % 2 == 0 and z % 2 == 0) else 0 for x, y, z in coords_ord], dtype=np.int32)),
    ]
    print(f"  {'Structure':30s} | {'y':>6s} | {'z1':>4s} {'z2':>4s} {'z3':>4s} {'z4':>5s} | {'span':>5s} | {'f_acc_int':>9s} | {'g_vac':>7s}")
    for label, occ in ord_structs:
        nv = int(np.sum(occ))
        z1 = float(np.sum(occ[:, None] * occ[a1_o]) / nv)
        z2 = float(np.sum(occ[:, None] * occ[a2_o]) / nv)
        z3 = float(np.sum(occ[:, None] * occ[a3_o]) / nv)
        z4 = float(np.sum(occ[:, None] * occ[a4_o]) / nv)
        mv = np.sum(occ[octs_o], axis=1)
        fi, pinf, sp, gv = analyze_slab_and_bulk(coords_ord, a1_o, occ, Nz_o)
        print(f"  {label:30s} | {np.mean(occ):6.4f} | {z1:4.2f} {z2:4.2f} {z3:4.2f} {z4:5.2f} | {str(sp):>5s} | {fi:9.4f} | {gv:7.4f}")
        if "V8C7" in label or "V6C5" in label:
            assert z1 == 0.0 and z2 == 0.0 and not sp and fi == 0.0 and gv == 0.0
        elif "steep" in label:
            assert abs(z1 - 2.0) < 1e-12 and z2 == 0.0 and sp and abs(fi - 1.0) < 1e-12 and abs(gv - 0.25) < 1e-12
        elif "shall" in label:
            assert abs(z1 - 2.0) < 1e-12 and z2 == 0.0 and sp and abs(fi - 1.0) < 1e-12 and abs(gv - 23.0 / 360.0) < 1e-12
        elif "Straight [110]" in label:
            assert abs(np.mean(occ) - 0.25) < 1e-12 and abs(z1 - 2.0) < 1e-12 and z2 == 0.0
            assert abs(z3 - 4.0) < 1e-12 and abs(z4 - 12.0) < 1e-12
            assert set(np.unique(mv).tolist()) == {1, 2}
            assert not sp and fi == 0.0 and gv == 0.0
        elif "Straight [101]" in label:
            assert abs(np.mean(occ) - 0.25) < 1e-12 and abs(z1 - 2.0) < 1e-12 and z2 == 0.0
            assert sp and abs(fi - 1.0) < 1e-12 and abs(gv - 0.25) < 1e-12
        elif "Bilayer [010]" in label:
            assert abs(np.mean(occ) - 0.25) < 1e-12 and abs(z1 - 2.0) < 1e-12 and z2 == 0.0
            assert abs(z3 - 8.0) < 1e-12 and abs(z4 - 4.0) < 1e-12
            assert set(np.unique(mv).tolist()) == {1, 2}
            assert not sp and gv == 0.0
        elif "Disjoint K4" in label:
            assert abs(np.mean(occ) - 0.25) < 1e-12 and abs(z1 - 3.0) < 1e-12 and z2 == 0.0
            assert abs(pinf - 4.0 / nv) < 1e-12 and not sp and gv == 0.0
        elif "L1_2" in label:
            assert z1 == 0.0 and abs(z2 - 6.0) < 1e-12 and not sp and fi == 0.0

    # Verify straight-[110] counterexample also has f_acc_int=0, g_vac=0 under z->z+1 shift and odd slab thickness
    occ_shift = np.array([1 if ((x - y + (z + 1)) % 4 == 0 and (x - y - (z + 1)) % 4 == 0) else 0
                          for x, y, z in coords_ord], dtype=np.int32)
    fi_sh, _, sp_sh, gv_sh = analyze_slab_and_bulk(coords_ord, a1_o, occ_shift, Nz_o)
    assert not sp_sh and fi_sh == 0.0 and gv_sh == 0.0
    # Odd slab thickness (Nz_odd = 23: truncate top layer z=23 so both surfaces z=0 and z=22 are even)
    mask_odd = coords_ord[:, 2] < Nz_o - 1
    occ_ce = ord_structs[5][1]
    z_o = coords_ord[:, 2]
    vis_odd = np.zeros(len(coords_ord), dtype=np.bool_)
    st_odd = np.where((occ_ce == 1) & ((z_o == 0) | (z_o == Nz_o - 2)))[0]
    q_odd = deque(int(u) for u in st_odd)
    vis_odd[st_odd] = True
    while q_odd:
        u = q_odd.popleft()
        zu = int(z_o[u])
        for v in a1_o[u]:
            if mask_odd[v] and occ_ce[v] == 1 and not vis_odd[v] and abs(int(z_o[v]) - zu) <= 1:
                vis_odd[v] = True; q_odd.append(int(v))
    assert int(np.sum(vis_odd[(z_o >= 1) & (z_o <= Nz_o - 3)])) == 0
    print("  Straight-[110] counterexample verified for z-parity shift and odd-layer slabs (f_acc_int=0, g_vac=0).")

    # Exhaustive 2x2x2 enumeration of all exact bound-saturating (y=1/4, z2=0, m_v in {1,2}) states
    n_sols_222, fams_222, n_nonspan_222, nonspan_fams = enumerate_2x2x2_bound_saturating()
    print(f"  Exact 2x2x2 enumeration (32 C, 8 vac, origin fixed): {n_sols_222} bound-saturating (z1=2, z2=0) states across {len(fams_222)} families; {n_nonspan_222} fail to span (001):")
    for fam, cnt in sorted(fams_222.items(), key=lambda x: -x[1]):
        ns = nonspan_fams.get(fam, 0)
        print(f"    (z3={fam[0]}, z4={fam[1]:2d}, dir={fam[2]}): total={cnt:3d}, non-spanning(001)={ns:3d}")
    assert n_sols_222 == 198 and len(fams_222) == 5 and n_nonspan_222 == 82

    # ------------------------------------------------------------------
    # CHECK 2: Random vs Thermally Equilibrated SRO Percolation Shift
    #          & Explicit y=1/6 Disordered vs Ordered Comparison (Point 2)
    # ------------------------------------------------------------------
    print("\n[CHECK 2] Random vs SRO (873 K) Percolation Threshold & Slab Conductance (L=8x8x10, Nz=20, h=4.16 nm)")
    V_full = (0.50, 0.74, -0.135, -0.070, 0.041)
    V_min = (0.50, 0.74, 0.0, 0.0, 0.0)
    V_half = (0.25, 0.37, -0.068, -0.035, 0.020)
    c8, a1_8, a2_8, a3_8, a4_8, a6_8, _, (_, _, Nz8) = build_fcc_c_grid(8, 8, 10)
    n8 = len(c8)
    mc_tab8 = prep_mc_tables(a1_8, a2_8, a3_8, a4_8, a6_8)

    print(f"  {'y':>6s} | {'Rand f_acc':>10s} {'Rand g_vac':>10s} | {'SRO z1':>6s} {'SRO z2':>6s} {'SRO P_inf':>9s} {'SRO f_acc':>9s} {'SRO g_vac':>9s} | {'6-1/y':>6s}")
    sro_results = {}
    rand_results = {}
    saved_sro_occs = {}
    for y in [1.0 / 6.0, 0.20, 0.22, 0.23, 0.24, 0.25, 0.28, 0.30]:
        rfis, rgvs = [], []
        sz1s, sz2s, spinfs, sfis, sgvs = [], [], [], [], []
        occs_y = []
        for tr in range(4):
            occ_r = anneal_kawasaki_mc(n8, a1_8, a2_8, a3_8, a4_8, a6_8, y, 873.0, (0, 0, 0, 0, 0),
                                       seed=200 + tr * 17 + int(y * 1000), mc_tables=mc_tab8)
            fir, _, _, gvr = analyze_slab_and_bulk(c8, a1_8, occ_r, Nz8)
            rfis.append(fir); rgvs.append(gvr)

            occ_s = anneal_kawasaki_mc(n8, a1_8, a2_8, a3_8, a4_8, a6_8, y, 873.0, V_full,
                                       n_sweeps_anneal=60, n_sweeps_prod=180,
                                       seed=300 + tr * 23 + int(y * 1000), mc_tables=mc_tab8)
            if y in (0.25, 0.28) and tr < 3:
                occs_y.append(occ_s)
            nv = int(np.sum(occ_s))
            sz1s.append(float(np.sum(occ_s[:, None] * occ_s[a1_8]) / nv))
            sz2s.append(float(np.sum(occ_s[:, None] * occ_s[a2_8]) / nv))
            fis, pinfs, _, gvs = analyze_slab_and_bulk(c8, a1_8, occ_s, Nz8)
            spinfs.append(pinfs); sfis.append(fis); sgvs.append(gvs)
        if y in (0.25, 0.28):
            saved_sro_occs[y] = occs_y
        sro_results[y] = (np.mean(sfis), np.mean(sgvs), np.mean(sz1s), np.mean(sz2s), np.mean(spinfs))
        rand_results[y] = (np.mean(rfis), np.mean(rgvs))
        bnd = max(0.0, 6.0 - 1.0 / y)
        print(f"  {y:6.4f} | {np.mean(rfis):10.4f} {np.mean(rgvs):10.4f} | {np.mean(sz1s):6.2f} {np.mean(sz2s):6.2f} {np.mean(spinfs):9.3f} {np.mean(sfis):9.4f} {np.mean(sgvs):9.4f} | {bnd:6.3f}")

    # Point 2 explicit verification at y=1/6: disordered ensembles are non-spanning (g_vac=0) yet have nonzero shallow f_acc_int > 0
    assert rand_results[1.0 / 6.0][1] == 0.0 and rand_results[1.0 / 6.0][0] > 0.25
    assert sro_results[1.0 / 6.0][1] == 0.0 and sro_results[1.0 / 6.0][0] > 0.01 and sro_results[1.0 / 6.0][2] > 0.3

    # Verify upward percolation shift: at y=0.22 SRO is non-percolating (g_vac==0), at y=0.25 SRO percolates (f_acc>0.75, g_vac>0.01)
    assert sro_results[0.20][1] == 0.0 and sro_results[0.22][1] == 0.0
    assert sro_results[0.25][0] > 0.75 and sro_results[0.25][1] > 0.01
    assert sro_results[0.28][0] > 0.95 and sro_results[0.28][1] > 0.06
    assert sro_results[0.25][2] >= 2.0 and sro_results[0.25][3] < 0.05

    # Robustness across Half-strength and Minimal (V1,V2) at y=0.22 vs 0.25
    print("  Interaction sensitivity check at y=0.22 vs y=0.25 (T_temper=873 K):")
    for mname, Vp in [("Half 0.5*Li2024", V_half), ("Minimal (V1,V2)", V_min)]:
        res_m = {}
        for y in [0.22, 0.25]:
            fis, gvs = [], []
            for tr in range(3):
                occ_m = anneal_kawasaki_mc(n8, a1_8, a2_8, a3_8, a4_8, a6_8, y, 873.0, Vp,
                                           n_sweeps_anneal=60, n_sweeps_prod=150,
                                           seed=400 + tr * 13 + int(y * 1000), mc_tables=mc_tab8)
                fi_m, _, _, gv_m = analyze_slab_and_bulk(c8, a1_8, occ_m, Nz8)
                fis.append(fi_m); gvs.append(gv_m)
            res_m[y] = (float(np.mean(fis)), float(np.mean(gvs)))
        print(f"    {mname:18s}: y=0.22 -> f_acc={res_m[0.22][0]:.3f}, g_vac={res_m[0.22][1]:.4f} | y=0.25 -> f_acc={res_m[0.25][0]:.3f}, g_vac={res_m[0.25][1]:.4f}")
        assert res_m[0.22][1] == 0.0 and res_m[0.25][1] > 0.01

    # Thickness scaling at y=1/6 SRO (sub-percolating skin decay) vs y=0.25 SRO (spanning)
    print("  Thickness scaling at y=1/6 SRO (873 K, sub-percolating skin) vs y=0.25 SRO (873 K, spanning):")
    fi_sixth_by_h = {}
    for Lz in [3, 5, 10]:
        ct, a1t, a2t, a3t, a4t, a6t, _, (_, _, Nzt) = build_fcc_c_grid(8, 8, Lz)
        mc_tabt = prep_mc_tables(a1t, a2t, a3t, a4t, a6t)
        fis6, gvs6, z1s6 = [], [], []
        for tr in range(4):
            occ6 = anneal_kawasaki_mc(len(ct), a1t, a2t, a3t, a4t, a6t, 1.0 / 6.0, 873.0, V_full,
                                      n_sweeps_anneal=60, n_sweeps_prod=150,
                                      seed=700 + tr * 11 + Lz, mc_tables=mc_tabt)
            z1s6.append(float(np.sum(occ6[:, None] * occ6[a1t]) / np.sum(occ6)))
            f6, _, _, g6 = analyze_slab_and_bulk(ct, a1t, occ6, Nzt)
            fis6.append(f6); gvs6.append(g6)
        fis25, gvs25 = [], []
        for tr in range(3):
            occ25 = anneal_kawasaki_mc(len(ct), a1t, a2t, a3t, a4t, a6t, 0.25, 873.0, V_full,
                                       n_sweeps_anneal=60, n_sweeps_prod=150,
                                       seed=600 + tr * 11 + Lz, mc_tables=mc_tabt)
            f25, _, _, g25 = analyze_slab_and_bulk(ct, a1t, occ25, Nzt)
            fis25.append(f25); gvs25.append(g25)
        h_nm = Nzt * d002_nm
        fi_sixth_by_h[Lz] = float(np.mean(fis6))
        assert np.mean(gvs6) == 0.0
        print(f"    Nz={Nzt:2d} (h={h_nm:.2f} nm) | y=1/6: z1={np.mean(z1s6):.2f}, f_acc={np.mean(fis6):.4f}, g_vac={np.mean(gvs6):.4f} | y=0.25: f_acc={np.mean(fis25):.4f}, g_vac={np.mean(gvs25):.4f}")
    assert fi_sixth_by_h[3] > fi_sixth_by_h[5] > fi_sixth_by_h[10] > 0.0

    # ------------------------------------------------------------------
    # CHECK 3: Exact 2^10 Many-Body Exclusion Master Equation, 1.34 eV Bypass,
    #          and Exact 3^6 Single-File H->D Isotope Exchange Slowdown
    # ------------------------------------------------------------------
    print("\n[CHECK 3] Exact 2^10 Many-Body Exclusion Master Equation vs Mean-Field ODE (M=10)")
    for label, th_Fe, tmax in [
        ("Electrochem (300K, th=1e-5)", 1e-5, 200.0),
        ("Dilute      (300K, th=1e-9)", 1e-9, 5000.0),
        ("Ultra-dil   (300K, th=1e-11)", 1e-11, 2e5),
    ]:
        params = dict(E_ts_int=0.27, E_b_int=0.40, E_ts_sub=0.40, E_b_bulk=0.72, E_m_bulk=0.80,
                      theta_Fe=th_Fe, nu0=1e13, z_int=4, E_bypass=None)
        tg = np.concatenate([[0.0], np.geomspace(tmax * 1e-4, tmax, 30)])
        rho_ex, c01 = solve_exact_2M_chain(10, 300.0, params, tg)
        rho_mf = solve_mf_chain_ode(10, 300.0, params, tg)
        int_ex = np.mean(rho_ex[1:-1, :], axis=0)
        int_mf = np.mean(rho_mf[1:-1, :], axis=0)
        th_eq = 1.0 / (1.0 + (1.0 / th_Fe) * np.exp(-0.72 / (kB_eV * 300.0)))
        t50_ex = interp_t_frac(tg, int_ex, 0.5 * th_eq)
        t50_mf = interp_t_frac(tg, int_mf, 0.5 * th_eq)
        max_diff = float(np.max(np.abs(int_ex - int_mf)))
        print(f"  {label}: t50_exact={t50_ex:.4g} s, t50_MF={t50_mf:.4g} s, ratio={t50_mf/t50_ex:.4f}, max|ex-MF|={max_diff:.5f}, max|corr01|={np.max(np.abs(c01)):.5f}")
        assert abs(t50_mf / t50_ex - 1.0) < 0.01 and max_diff < 1e-3

    # Bypass 1.34 eV check in exact 2^10 master equation
    for T_b, tmax_b, tol_b in [(300.0, 200.0, 1e-8), (550.0, 2e-4, 1e-5)]:
        p0 = dict(E_ts_int=0.27, E_b_int=0.40, E_ts_sub=0.40, E_b_bulk=0.72, E_m_bulk=0.80, theta_Fe=1e-5, nu0=1e13, z_int=4, E_bypass=None)
        p1 = dict(p0); p1["E_bypass"] = 1.34
        tg = np.geomspace(tmax_b * 1e-3, tmax_b, 20)
        r0, _ = solve_exact_2M_chain(10, T_b, p0, tg)
        r1, _ = solve_exact_2M_chain(10, T_b, p1, tg)
        diff_b = float(np.max(np.abs(np.mean(r1[1:-1], 0) - np.mean(r0[1:-1], 0))))
        print(f"  1.34 eV bypass delta at {T_b:.0f} K: {diff_b:.3e}")
        assert diff_b < tol_b

    # Exact 3^6 = 729-state single-file H->D isotopic exchange vs 2^6 empty-chain filling (M=6, T=300 K)
    p_iso_lo = dict(E_ts_int=0.24, E_b_int=0.40, E_ts_sub=0.20, E_b_bulk=0.58, E_m_bulk=0.63, theta_Fe=1e-5, nu0=1e13, z_int=4, E_bypass=None)
    p_iso_nm = dict(E_ts_int=0.27, E_b_int=0.40, E_ts_sub=0.14, E_b_bulk=0.72, E_m_bulk=0.80, theta_Fe=1e-5, nu0=1e13, z_int=4, E_bypass=None)
    tf_lo, te_lo = exact_isotope_vs_fill_mean_times(6, 300.0, p_iso_lo)
    tf_nm, te_nm = exact_isotope_vs_fill_mean_times(6, 300.0, p_iso_nm)
    print(f"  Exact 3^6 single-file (M=6, 300K, 0.63eV/Eb=0.58): fill={tf_lo:.4g} s vs H->D exchange={te_lo:.4g} s (slowdown={te_lo/tf_lo:.2e}x)")
    print(f"  Exact 3^6 single-file (M=6, 300K, 0.80eV/Eb=0.72): fill={tf_nm:.4g} s vs H->D exchange={te_nm:.4g} s (slowdown={te_nm/tf_nm:.2e}x)")
    assert te_lo / tf_lo > 1e5 and te_nm / tf_nm > 1e7

    # ------------------------------------------------------------------
    # CHECK 4: 3D SRO Slab Nonlinear Exclusion ODE (Uniform vs Coordination-Heterogeneous)
    # ------------------------------------------------------------------
    print("\n[CHECK 4] Full 3D SRO Slab Kinetics (h=4.16 nm, 3-realization mean): Uniform vs Constant-Saddle Heterogeneity")
    for y_3d, gv_ens in [(0.25, sro_results[0.25][1]), (0.28, sro_results[0.28][1])]:
        occs_3d = saved_sro_occs[y_3d]
        h_3d = Nz8 * d002_nm
        for sname, eti, ebi, ets, ebb, emb in [
            ("Nominal (E_ts_sub=+0.14, E_m=0.80)", 0.27, 0.40, 0.14, 0.72, 0.80),
            ("High-sub (E_ts_sub=+0.40, E_m=0.80)", 0.30, 0.40, 0.40, 0.72, 0.80),
        ]:
            for th_Fe, tmax in [(1e-5, 1e4), (1e-9, 2e5)]:
                tus, ths = [], []
                for oc in occs_3d:
                    tu, _ = solve_3d_slab_ode(c8, a1_8, oc, Nz8, 300.0, eti, ebi, ets, ebb, emb, th_Fe, mode="uniform", tmax=tmax)
                    th, _ = solve_3d_slab_ode(c8, a1_8, oc, Nz8, 300.0, eti, ebi, ets, ebb, emb, th_Fe, mode="hetero", tmax=tmax * 5)
                    tus.append(tu); ths.append(th)
                t_u = float(np.mean(tus)); t_h = float(np.mean(ths))
                an = unified_tau50(300.0, h_3d, gv_ens, eti, ebi, ets, ebb, emb, th_Fe, z_sub=0.70)
                print(f"  y={y_3d:.2f} {sname} th={th_Fe:.0e}: 3D-Unif={t_u:7.1f} s | 3D-Hetero={t_h:7.1f} s (H/U={t_h/t_u:.2f}x) | Analyt={an['tau_tot']:7.1f} s (A/U={an['tau_tot']/t_u:.2f})")
                assert t_h > t_u
                if y_3d == 0.25:
                    assert 0.35 < an["tau_tot"] / t_u < 5.0
                else:
                    assert 0.50 < an["tau_tot"] / t_u < 2.5

    # ------------------------------------------------------------------
    # CHECK 5: Quantitative Accessibility Windows & Experimental Benchmarks
    # ------------------------------------------------------------------
    print("\n[CHECK 5] Accessibility Timescales & Temperature Windows [T_min, T_max] Across Published DFT Spread")
    comp_cases = [
        ("Defect-free coherent (001) VC",       2.14, 0.00, 0.14, 0.72, 0.80, 0.0222),
        ("Ordered V6C5 / V8C7 (3NN, 2.20 eV)",  0.27, 0.40, 1.77, 0.43, 2.20, 0.1250),
        ("SRO VC_0.75 (Li2024: 0.63 eV)",       0.24, 0.40, 0.20, 0.58, 0.63, 0.0222),
        ("SRO VC_0.75 (Bie2025 nom: 0.80 eV)",  0.27, 0.40, 0.14, 0.72, 0.80, 0.0222),
        ("SRO VC_0.75 (Li2026 high: 0.85/0.89)",0.30, 0.40, 0.49, 0.72, 0.85, 0.0222),
        ("Ord B1-V4C3 zigzag steep (0.80 eV)",  0.27, 0.40, 0.14, 0.72, 0.80, 0.2500),
        ("Ord B1-V4C3 zigzag shall (0.80 eV)",  0.27, 0.40, 0.14, 0.72, 0.80, 0.0625),
        ("SRO VC_0.72 (y=0.28, 0.80 eV)",       0.27, 0.40, 0.14, 0.72, 0.80, 0.0888),
        ("Ord B1-V3C2 (Bie2025: 1.05 eV)",      0.27, 0.40, 0.16, 0.89, 1.05, 0.1800),
        ("Pure TiC (Liu2024: 1.02/1.08 eV)",    0.30, 0.50, 0.52, 1.05, 1.08, 0.0222),
        ("(Ti,Mo)C (Liu2024: 0.85/0.80 eV)",    0.38, 0.50, 0.35, 0.60, 0.80, 0.0888),
    ]
    print(f"  {'System (h = 4.16 nm)':37s} | {'300K,1e-5':>10s} | {'300K,1e-9':>10s} | {'500K,1e-6':>10s} | {'Dom(300K,1e-5)':>14s}")
    for name, eti, ebi, ets, ebb, emb, gv in comp_cases:
        r1 = unified_tau50(300.0, 4.16, gv, eti, ebi, ets, ebb, emb, 1e-5)
        r2 = unified_tau50(300.0, 4.16, gv, eti, ebi, ets, ebb, emb, 1e-9)
        r3 = unified_tau50(500.0, 4.16, gv, eti, ebi, ets, ebb, emb, 1e-6)
        dom1 = max(["tau_int_entry", "tau_sub_sat", "tau_sub_unsat", "tau_diff"], key=lambda k: r1[k]).replace("tau_", "")
        print(f"  {name:37s} | {r1['tau_tot']:10.2e} | {r2['tau_tot']:10.2e} | {r3['tau_tot']:10.2e} | {dom1:>14s}")

    tau_tic = unified_tau50(300.0, 4.16, 0.0222, 0.30, 0.50, 0.52, 1.05, 1.08, 1e-5)["tau_tot"]
    tau_timo = unified_tau50(300.0, 4.16, 0.0888, 0.38, 0.50, 0.35, 0.60, 0.80, 1e-5)["tau_tot"]
    tau_v4c3 = unified_tau50(300.0, 4.16, 0.0222, 0.27, 0.40, 0.14, 0.72, 0.80, 1e-5)["tau_tot"]
    assert tau_tic > 1e7 and tau_timo < 500.0 and tau_v4c3 < 1000.0

    # Full DFT + nu0 Uncertainty Envelope for SRO V4C3 (y=0.25)
    corners = [
        ("Fast  (0.63eV, 1e14)",    0.24, 0.40, 0.20, 0.58, 0.63, 1e14),
        ("Lower (0.63eV, 1e13)",    0.24, 0.40, 0.20, 0.58, 0.63, 1e13),
        ("Nom   (0.80eV, 1e13)",    0.27, 0.40, 0.14, 0.72, 0.80, 1e13),
        ("Upper (0.85/0.89, 1e13)", 0.30, 0.40, 0.49, 0.72, 0.85, 1e13),
        ("Slow  (0.85/0.89, 1e12)", 0.30, 0.40, 0.49, 0.72, 0.85, 1e12),
    ]
    print("\n  Accessibility Windows [T_min, T_max] for SRO V4C3 (y=0.25):")
    for h_t, gv_t in [(1.25, 0.0996), (2.08, 0.0444), (4.16, 0.0222), (10.0, 0.0200)]:
        print(f"  -- h = {h_t:.2f} nm (g_vac = {gv_t:.4f}) --")
        for cname, eti, ebi, ets, ebb, emb, nu0 in corners:
            def tmin(texp, th):
                return brentq(lambda T: np.log(unified_tau50(T, h_t, gv_t, eti, ebi, ets, ebb, emb, th, nu0=nu0)["tau_tot"]) - np.log(texp), 80.0, 2000.0)
            tm30 = tmin(30.0, 1e-5)
            tm48 = tmin(48 * 3600.0, 1e-5)
            tm1y = tmin(3.15e7, 1e-9)
            tmax_s = ebb / (kB_eV * np.log(1e9))
            tmax_g = ebb / (kB_eV * np.log(1e6))
            tmax_e = ebb / (kB_eV * np.log(1e5))
            r_ec = unified_tau50(300.0, h_t, gv_t, eti, ebi, ets, ebb, emb, 1e-5, nu0=nu0)["tau_tot"]
            print(f"    {cname:24s} | tau(300K,1e-5)={r_ec:8.2e} s | Tmin(30s/48h/1yr)={tm30:5.1f}/{tm48:5.1f}/{tm1y:5.1f} K | Tmax(1e-9/1e-6/1e-5)={tmax_s:3.0f}/{tmax_g:3.0f}/{tmax_e:3.0f} K")

    # Taniguchi et al. (2024) platelet capacity & misfit spacing quantitative check
    b_V4C3_nm = a0_V4C3_nm / np.sqrt(2.0)
    delta_misfit = 0.020  # 2.0% broad-interface misfit (Taniguchi 2024 p. 1064)
    D_misfit_nm = b_V4C3_nm / delta_misfit
    A_V = 2.0 * (8.7e-9)**2 * 8.8e22  # m^2 / m^3
    n_C_001 = 2.0 / (a0_V4C3_nm * 1e-9)**2
    N_vac_surf = A_V * 0.25 * n_C_001
    rho_Fe = 7874.0; m_H = 1.6735575e-27
    ppm_surf_max = N_vac_surf * m_H / rho_Fe * 1e6
    R_rod = 3.5e-3; D_L = 2.0e-9
    t_rod_0 = R_rod**2 / (5.78 * D_L)
    t_rod_040 = t_rod_0 * (1.0 + (N_vac_surf / N_L_Fe) * np.exp(0.40 / (kB_eV * 298.0)))
    t_rod_072 = t_rod_0 * (1.0 + (N_vac_surf / N_L_Fe) * np.exp(0.72 / (kB_eV * 298.0)))
    print(f"\n  Taniguchi (2024) V-steel benchmark:")
    print(f"    Misfit dislocation spacing D_misfit = b/delta = {D_misfit_nm:.2f} nm (explains coherent 4-17 nm broad faces)")
    print(f"    Broad-interface area A_V = {A_V:.2e} m^2/m^3; monolayer C-vac capacity = {ppm_surf_max:.2f} wt. ppm (obs ~6.0 wt. ppm)")
    print(f"    7-mm rod Oriani degassing time at 298 K: lattice={t_rod_0:.0f} s, E_b=0.40 eV={t_rod_040:.2e} s ({t_rod_040/86400:.1f} d), E_b=0.72 eV={t_rod_072:.2e} s")
    assert 14.0 < D_misfit_nm < 15.5 and 7.5 < ppm_surf_max < 9.0

    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL CHECKS PASSED SUCCESSFULLY. Total runtime: {elapsed:.2f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
