#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-008438:
"Robustness of edge-state harmonic signatures in two-dimensional insulators"

Dependencies: Python stdlib + numpy + scipy only. No network or external file I/O.
Runtime target: ~2-3 minutes (strictly < 5 minutes).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.linalg import eigh
from scipy.signal import find_peaks
from scipy.spatial import ConvexHull

# ============================================================================
# PHYSICAL CONSTANTS & PUBLISHED MODEL PARAMETERS
# ============================================================================
# Bismuthene on SiC(0001): Li et al., PRB 98, 165146 (2018), Table I & App. D;
# Dominguez et al., PRB 98, 161407(R) (2018); Reis et al., Science 357, 287 (2017).
HBAR_EV_FS = 0.6582119514   # eV * fs
A_BI = 5.35                 # Angstrom (lattice constant)
D_BI = A_BI / np.sqrt(3.0)  # 3.0888239... Angstrom (Bi-Bi NN bond length)
V_SIG = 2.0                 # eV (V_{pp\sigma}^1)
V_PI = -0.21                # eV (V_{pp\pi}^1)
LAM_SO = 0.435              # eV (atomic Bi SOC)
LAM_R = 0.032               # eV (substrate Rashba SOC)
MS_MATCH = 0.76209          # eV (staggered sublattice mass matching E_g(K)=0.6780 eV in trivial phase)

# Haldane model benchmark: Juerss & Bauer, PRB 106, 054303 (2022) [atomic units]
A_HAL = 2.68
T1_HAL = -0.1
T2_HAL = 0.03
M_HAL = 0.01
M_HAL_TRIV = 0.1459         # Gap-matched trivial mass (M = 3*sqrt(3)*t2 - M_topo -> same K-gap, t2=0)
W0_HAL = 0.0075
A0_HAL = 0.05

DELTAS_AB_BI = [
    D_BI * np.array([0.0, -1.0]),
    D_BI * np.array([0.5 * np.sqrt(3.0), 0.5]),
    D_BI * np.array([-0.5 * np.sqrt(3.0), 0.5]),
]


# ============================================================================
# BISMUTHENE/SiC(0001) REAL-SPACE & K-SPACE HAMILTONIAN BUILDERS
# ============================================================================
def sk_hopping(d_hat):
    dx, dy = d_hat
    return np.array([
        [V_SIG * dx * dx + V_PI * dy * dy, (V_SIG - V_PI) * dx * dy],
        [(V_SIG - V_PI) * dx * dy, V_SIG * dy * dy + V_PI * dx * dx],
    ], dtype=complex)


def bond_4x4(d_hat, lR=LAM_R):
    T = sk_hopping(d_hat)
    dx, dy = d_hat
    Mud = -lR * np.array([
        [2.0 * dx, dy - 1j * dx],
        [dy - 1j * dx, -2.0j * dy],
    ], dtype=complex)
    return np.block([[T, Mud], [-Mud.conj().T, T]])


def onsite_4x4(lso=LAM_SO, M_sub=0.0, U_site=0.0, Bz=0.0):
    soc = np.array([[0.0, -1j * lso], [1j * lso, 0.0]], dtype=complex)
    H = np.zeros((4, 4), dtype=complex)
    H[0:2, 0:2] = soc + (M_sub + U_site + Bz) * np.eye(2)
    H[2:4, 2:4] = -soc + (M_sub + U_site - Bz) * np.eye(2)
    return H


def bi_bulk_Hk(kx, ky, lso=LAM_SO, lR=LAM_R, Ms=0.0):
    H = np.zeros((8, 8), dtype=complex)
    H[0:4, 0:4] = onsite_4x4(lso, +Ms)
    H[4:8, 4:8] = onsite_4x4(lso, -Ms)
    for d in DELTAS_AB_BI:
        ph = np.exp(1j * (kx * d[0] + ky * d[1]))
        T = bond_4x4(d / D_BI, lR)
        H[0:4, 4:8] += ph * T
        H[4:8, 0:4] += np.conj(ph) * T.conj().T
    return H


def bi_bulk_Hk_dominguez(kx, ky, lso=LAM_SO, lR=LAM_R):
    """Explicit analytic k-space Hamiltonian from Dominguez et al., PRB 98, 161407(R) (2018)."""
    x = 0.5 * kx * A_BI
    y = 0.5 * np.sqrt(3.0) * ky * A_BI
    e_plus = np.exp(1j * (x + y / 3.0))
    e_minus = np.exp(1j * (-x + y / 3.0))
    e_vert = np.exp(-1j * (2.0 * y / 3.0))
    # Slater-Koster elements
    t_xx = V_PI * e_vert + (0.75 * V_SIG + 0.25 * V_PI) * (e_plus + e_minus)
    t_yy = V_SIG * e_vert + (0.25 * V_SIG + 0.75 * V_PI) * (e_plus + e_minus)
    t_xy = (np.sqrt(3.0) / 4.0) * (V_SIG - V_PI) * (e_plus - e_minus)
    T = np.array([[t_xx, t_xy], [t_xy, t_yy]], dtype=complex)
    # Rashba spin-flip A->B block
    m11 = -lR * np.sqrt(3.0) * (e_plus - e_minus)
    m12 = -lR * (-e_vert + (0.5 - 1j * np.sqrt(3.0) / 2.0) * e_plus + (0.5 + 1j * np.sqrt(3.0) / 2.0) * e_minus)
    m22 = -lR * (-2.0j) * (-e_vert + 0.5 * (e_plus + e_minus))
    Mud = np.array([[m11, m12], [m12, m22]], dtype=complex)
    # Wait: M_du(k) = sum_j exp(i k.d_j) (-M_ud(d_j)^dag), matching real-space bond_4x4!
    m11_d = lR * np.sqrt(3.0) * (e_plus - e_minus)
    m12_d = lR * (-e_vert + (0.5 + 1j * np.sqrt(3.0) / 2.0) * e_plus + (0.5 - 1j * np.sqrt(3.0) / 2.0) * e_minus)
    m22_d = lR * (2.0j) * (-e_vert + 0.5 * (e_plus + e_minus))
    Mdu = np.array([[m11_d, m12_d], [m12_d, m22_d]], dtype=complex)
    H = np.zeros((8, 8), dtype=complex)
    H[0:4, 0:4] = onsite_4x4(lso, 0.0)
    H[4:8, 4:8] = onsite_4x4(lso, 0.0)
    B_ab = np.block([[T, Mud], [Mdu, T]])
    H[0:4, 4:8] = B_ab
    H[4:8, 0:4] = B_ab.conj().T
    return H


def build_zz_blocks(Ny, lso=LAM_SO, lR=LAM_R, Ms=0.0, U_edge=0.0):
    nsites = 2 * Ny
    dim = 4 * nsites
    H_0 = np.zeros((dim, dim), dtype=complex)
    H_p = np.zeros((dim, dim), dtype=complex)
    H_m = np.zeros((dim, dim), dtype=complex)
    T1 = bond_4x4(DELTAS_AB_BI[0] / D_BI, lR)
    T2 = bond_4x4(DELTAS_AB_BI[1] / D_BI, lR)
    T3 = bond_4x4(DELTAS_AB_BI[2] / D_BI, lR)
    for s in range(Ny):
        iA, iB = 2 * s, 2 * s + 1
        H_0[4 * iA:4 * iA + 4, 4 * iA:4 * iA + 4] = onsite_4x4(lso, +Ms, U_edge if s == 0 else 0.0)
        H_0[4 * iB:4 * iB + 4, 4 * iB:4 * iB + 4] = onsite_4x4(lso, -Ms, U_edge if s == Ny - 1 else 0.0)
        H_p[4 * iA:4 * iA + 4, 4 * iB:4 * iB + 4] += T2
        H_m[4 * iB:4 * iB + 4, 4 * iA:4 * iA + 4] += T2.conj().T
        H_m[4 * iA:4 * iA + 4, 4 * iB:4 * iB + 4] += T3
        H_p[4 * iB:4 * iB + 4, 4 * iA:4 * iA + 4] += T3.conj().T
        if s > 0:
            iBp = 2 * (s - 1) + 1
            H_0[4 * iA:4 * iA + 4, 4 * iBp:4 * iBp + 4] += T1
            H_0[4 * iBp:4 * iBp + 4, 4 * iA:4 * iA + 4] += T1.conj().T
    return {0.0: H_0, 0.5 * A_BI: H_p, -0.5 * A_BI: H_m}


def build_ac_blocks(Nx, lso=LAM_SO, lR=LAM_R, Ms=0.0, U_edge=0.0):
    Ly = 3.0 * D_BI
    coords, sublat, is_edge = [], [], []
    for c in range(Nx):
        x = c * 0.5 * A_BI
        ed = (c == 0 or c == Nx - 1)
        if c % 2 == 0:
            coords.append(np.array([x, 0.0]));        sublat.append(+1); is_edge.append(ed)
            coords.append(np.array([x, 2.0 * D_BI])); sublat.append(-1); is_edge.append(ed)
        else:
            coords.append(np.array([x, 1.5 * D_BI])); sublat.append(+1); is_edge.append(ed)
            coords.append(np.array([x, 0.5 * D_BI])); sublat.append(-1); is_edge.append(ed)
    nsites = len(coords)
    dim = 4 * nsites
    blocks = {0.0: np.zeros((dim, dim), dtype=complex)}
    for i in range(nsites):
        blocks[0.0][4 * i:4 * i + 4, 4 * i:4 * i + 4] = onsite_4x4(lso, sublat[i] * Ms, U_edge if is_edge[i] else 0.0)
    for i in range(nsites):
        for j in range(nsites):
            if i == j:
                continue
            for m in (-1, 0, 1):
                dr = coords[j] - coords[i] + np.array([0.0, m * Ly])
                dist = np.linalg.norm(dr)
                if abs(dist - D_BI) < 1e-4:
                    dy_key = round(float(dr[1]), 6)
                    if dy_key not in blocks:
                        blocks[dy_key] = np.zeros((dim, dim), dtype=complex)
                    blocks[dy_key][4 * i:4 * i + 4, 4 * j:4 * j + 4] += bond_4x4(dr / dist, lR)
    return blocks


def eval_blocks_H(blocks, k):
    H = blocks[0.0].copy()
    for d, M in blocks.items():
        if d != 0.0:
            H += np.exp(1j * k * d) * M
    return H


# ============================================================================
# HEXAGONAL FLAKE GEOMETRIES (ZZ & PURE BENZENOID AC)
# ============================================================================
def dedup_points(pts_list, subs_list, tol):
    coords, subs = [], []
    for p, sb in zip(pts_list, subs_list):
        if len(coords) == 0:
            coords.append(p); subs.append(sb)
        else:
            if np.min(np.linalg.norm(np.array(coords) - p, axis=1)) > tol:
                coords.append(p); subs.append(sb)
    coords = np.array(coords)
    subs = np.array(subs, dtype=int)
    coords -= np.mean(coords, axis=0)
    return coords, subs


def make_zz_hex_flake(N, a_nn):
    """C6 hexagonal ZIGZAG flake of side N hexagons: Ns = 6*N^2."""
    d = np.sqrt(3.0) * a_nn
    u1 = np.array([d, 0.0])
    u2 = np.array([-0.5 * d, 0.5 * np.sqrt(3.0) * d])
    verts = [a_nn * np.array([np.cos(ang), np.sin(ang)])
             for ang in np.deg2rad([30, 90, 150, 210, 270, 330])]
    v_sub = [+1, -1, +1, -1, +1, -1]
    pts, subs = [], []
    for q in range(-(N - 1), N):
        for r in range(-(N - 1), N):
            if max(abs(q), abs(r), abs(q - r)) <= N - 1:
                c = q * u1 + r * u2
                for v, sb in zip(verts, v_sub):
                    pts.append(c + v); subs.append(sb)
    return dedup_points(pts, subs, tol=0.1 * a_nn)


def make_ac_hex_flake_m(m, a_nn):
    """C6 pure benzenoid hexagonal ARMCHAIR flake of order m: Ns = 6*(3*m^2 - 3*m + 1)."""
    d = np.sqrt(3.0) * a_nn
    R_cut = (3 * m - 2) * 0.5 * d + 0.05 * d
    u1 = np.array([d, 0.0])
    u2 = np.array([-0.5 * d, 0.5 * np.sqrt(3.0) * d])
    verts = [a_nn * np.array([np.cos(ang), np.sin(ang)])
             for ang in np.deg2rad([30, 90, 150, 210, 270, 330])]
    v_sub = [+1, -1, +1, -1, +1, -1]
    N_grid = int(R_cut / d) + 3
    normals = [np.array([np.cos(ang), np.sin(ang)]) for ang in np.deg2rad([0, 60, 120])]
    pts, subs = [], []
    for q in range(-N_grid, N_grid + 1):
        for r in range(-N_grid, N_grid + 1):
            c = q * u1 + r * u2
            if np.linalg.norm(c) > 1.5 * R_cut + 2 * a_nn:
                continue
            for v, sb in zip(verts, v_sub):
                p = c + v
                if all(abs(np.dot(p, n)) <= R_cut + 1e-4 for n in normals):
                    pts.append(p); subs.append(sb)
    coords, sub = dedup_points(pts, subs, tol=0.1 * a_nn)
    while True:
        diff = coords[:, None, :] - coords[None, :, :]
        dist = np.linalg.norm(diff, axis=2)
        deg = np.sum((dist > 0.5 * a_nn) & (dist < 1.2 * a_nn), axis=1)
        if np.all(deg >= 2):
            break
        keep = deg >= 2
        coords, sub = coords[keep], sub[keep]
    coords -= np.mean(coords, axis=0)
    return coords, sub


def remove_edge_vacancies(coords, sub, a_nn, n_vac=2, seed=0):
    rng = np.random.default_rng(seed)
    c, s = coords.copy(), sub.copy()
    for _ in range(n_vac):
        diff = c[:, None, :] - c[None, :, :]
        dist = np.linalg.norm(diff, axis=2)
        deg = np.sum((dist > 0.5 * a_nn) & (dist < 1.2 * a_nn), axis=1)
        edge_idx = np.where(deg == 2)[0]
        drop = rng.choice(edge_idx)
        keep = np.ones(len(c), dtype=bool)
        keep[drop] = False
        c, s = c[keep], s[keep]
    c -= np.mean(c, axis=0)
    return c, s


def build_bi_flake(coords, sub, lso=LAM_SO, lR=LAM_R, Ms=0.0, U_edge=0.0, W=0.0, W_mag=0.0, seed=0):
    rng = np.random.default_rng(seed)
    Ns = len(coords)
    diff = coords[:, None, :] - coords[None, :, :]
    dist = np.linalg.norm(diff, axis=2)
    nn_adj = (dist > 0.5 * D_BI) & (dist < 1.2 * D_BI)
    deg = np.sum(nn_adj, axis=1)
    H = np.zeros((4 * Ns, 4 * Ns), dtype=complex)
    for i in range(Ns):
        u_ed = U_edge if deg[i] < 3 else 0.0
        w_r = rng.uniform(-0.5 * W, 0.5 * W) if W > 0 else 0.0
        bz = rng.uniform(-0.5 * W_mag, 0.5 * W_mag) if W_mag > 0 else 0.0
        H[4 * i:4 * i + 4, 4 * i:4 * i + 4] = onsite_4x4(lso, sub[i] * Ms, u_ed + w_r, bz)
    for i in range(Ns):
        for j in np.where(nn_adj[i])[0]:
            dr = coords[j] - coords[i]
            H[4 * i:4 * i + 4, 4 * j:4 * j + 4] = bond_4x4(dr / np.linalg.norm(dr), lR)
    rx = np.repeat(coords[:, 0], 4)
    ry = np.repeat(coords[:, 1], 4)
    sz = np.tile(np.array([1.0, 1.0, -1.0, -1.0]), Ns)
    return H, rx, ry, sz


def build_haldane_flake(coords, sub, a_nn=A_HAL, t1=T1_HAL, t2=T2_HAL, M=M_HAL, W=0.0, seed=0):
    rng = np.random.default_rng(seed)
    Ns = len(coords)
    diff = coords[:, None, :] - coords[None, :, :]
    dist = np.linalg.norm(diff, axis=2)
    nn_adj = (dist > 0.5 * a_nn) & (dist < 1.2 * a_nn)
    nn_list = [np.where(nn_adj[i])[0] for i in range(Ns)]
    w_r = rng.uniform(-0.5 * W, 0.5 * W, size=Ns) if W > 0 else np.zeros(Ns)
    H = np.diag(M * sub.astype(float) + w_r).astype(complex)
    for i in range(Ns):
        for j in nn_list[i]:
            H[i, j] += t1
    nnn_done = set()
    for k in range(Ns):
        nbrs = nn_list[k]
        for a_i in range(len(nbrs)):
            for b_i in range(len(nbrs)):
                if a_i == b_i:
                    continue
                i, j = nbrs[a_i], nbrs[b_i]
                if (i, j) in nnn_done:
                    continue
                nnn_done.add((i, j))
                d_jk = coords[k] - coords[j]
                d_ki = coords[i] - coords[k]
                cz = d_jk[0] * d_ki[1] - d_jk[1] * d_ki[0]
                H[i, j] += 1j * t2 * (1.0 if cz > 0 else -1.0)
    return H, coords[:, 0], coords[:, 1]


# ============================================================================
# REAL-SPACE BOTT & SPIN-BOTT INVARIANTS ON DISORDERED TORI
# ============================================================================
def bott_index_from_P(P, u1, u2):
    """Loring-Hastings real-space Bott index from projector P and torus coords (u1, u2 in [0,1))."""
    U = np.diag(np.exp(2j * np.pi * u1))
    V = np.diag(np.exp(2j * np.pi * u2))
    # Work in the occupied subspace to avoid Q=I-P padding issues
    ev, ec = eigh(P)
    occ = ec[:, ev > 0.5]
    Up = occ.conj().T @ (U @ occ)
    Vp = occ.conj().T @ (V @ occ)
    # Polar-project Up, Vp to nearby unitaries via SVD (improves numerical stability)
    u_u, _, vh_u = np.linalg.svd(Up)
    Up = u_u @ vh_u
    u_v, _, vh_v = np.linalg.svd(Vp)
    Vp = u_v @ vh_v
    Wmat = Up @ Vp @ Up.conj().T @ Vp.conj().T
    eigs = np.linalg.eigvals(Wmat)
    return float(np.sum(np.imag(np.log(eigs))) / (2.0 * np.pi))


def haldane_torus_bott(L=14, t1=T1_HAL, t2=T2_HAL, M=M_HAL, W=0.0, seed=0):
    rng = np.random.default_rng(seed)
    N = 2 * L * L
    H = np.zeros((N, N), dtype=complex)
    u1 = np.zeros(N)
    u2 = np.zeros(N)
    def idx(x, y, s):
        return 2 * ((x % L) * L + (y % L)) + s
    w_rand = rng.uniform(-0.5 * W, 0.5 * W, size=N) if W > 0 else np.zeros(N)
    for x in range(L):
        for y in range(L):
            iA, iB = idx(x, y, 0), idx(x, y, 1)
            u1[iA], u2[iA] = x / L, y / L
            u1[iB], u2[iB] = (x + 1.0 / 3.0) / L, (y + 1.0 / 3.0) / L
            H[iA, iA] = +M + w_rand[iA]
            H[iB, iB] = -M + w_rand[iB]
            for dx, dy in [(0, 0), (-1, 0), (0, -1)]:
                jB = idx(x + dx, y + dy, 1)
                H[iA, jB] += t1
                H[jB, iA] += t1
            # Haldane NNN matching flake orientation (B = -1 for t2 > 0)
            for dx, dy in [(1, 0), (-1, 1), (0, -1)]:
                jA = idx(x + dx, y + dy, 0)
                H[iA, jA] -= 1j * t2
                H[jA, iA] += 1j * t2
                jB = idx(x + dx, y + dy, 1)
                H[iB, jB] += 1j * t2
                H[jB, iB] -= 1j * t2
    ev, ec = eigh(H)
    nocc = N // 2
    gap = float(ev[nocc] - ev[nocc - 1])
    P = ec[:, :nocc] @ ec[:, :nocc].conj().T
    B = bott_index_from_P(P, u1, u2)
    return gap, B


def bi_torus_spin_bott(L=9, lso=LAM_SO, lR=LAM_R, Ms=0.0, W=0.0, seed=0):
    """Spin-Bott index B_s = (B+ - B-)/2 on LxL torus (L multiple of 3 includes exact K/K')."""
    rng = np.random.default_rng(seed)
    a1 = np.array([A_BI, 0.0])
    a2 = np.array([0.5 * A_BI, 0.5 * np.sqrt(3.0) * A_BI])
    Ns = 2 * L * L
    dim = 4 * Ns
    H = np.zeros((dim, dim), dtype=complex)
    u1 = np.zeros(dim)
    u2 = np.zeros(dim)
    sz_vec = np.tile(np.array([1.0, 1.0, -1.0, -1.0]), Ns)
    T_bonds = [bond_4x4(d / D_BI, lR) for d in DELTAS_AB_BI]
    # Note: with A at (0,0) and B at d1=(0,-d):
    # A(x,y) connects to B(x,y) via d1=(0,-d), B(x,y+1) via d3=(-a/2,d/2)?
    # Check: a2 - (0,d) = (a/2, 1.5d - d) = (a/2, d/2) = d2!
    # a2 - a1 - (0,d) = (-a/2, d/2) = d3!
    nn_shifts = [(0, 0), (0, 1), (-1, 1)]
    def sidx(x, y, s):
        return 2 * ((x % L) * L + (y % L)) + s
    w_rand = rng.uniform(-0.5 * W, 0.5 * W, size=Ns) if W > 0 else np.zeros(Ns)
    for x in range(L):
        for y in range(L):
            iA, iB = sidx(x, y, 0), sidx(x, y, 1)
            u1[4 * iA:4 * iA + 4] = x / L
            u2[4 * iA:4 * iA + 4] = y / L
            u1[4 * iB:4 * iB + 4] = (x + 1.0 / 3.0) / L
            u2[4 * iB:4 * iB + 4] = (y - 2.0 / 3.0) % L / L
            H[4 * iA:4 * iA + 4, 4 * iA:4 * iA + 4] = onsite_4x4(lso, +Ms, w_rand[iA])
            H[4 * iB:4 * iB + 4, 4 * iB:4 * iB + 4] = onsite_4x4(lso, -Ms, w_rand[iB])
            for (dx, dy), T in zip(nn_shifts, T_bonds):
                jB = sidx(x + dx, y + dy, 1)
                H[4 * iA:4 * iA + 4, 4 * jB:4 * jB + 4] += T
                H[4 * jB:4 * jB + 4, 4 * iA:4 * iA + 4] += T.conj().T
    ev, ec = eigh(H)
    nocc = dim // 2
    gap = float(ev[nocc] - ev[nocc - 1])
    occ = ec[:, :nocc]
    # Projected spin operator P s_z P in occupied basis
    PszP = occ.conj().T @ (sz_vec[:, None] * occ)
    sev, sec = eigh(PszP)
    n_half = nocc // 2
    spin_gap = float(sev[n_half] - sev[n_half - 1])
    occ_m = occ @ sec[:, :n_half]
    occ_p = occ @ sec[:, n_half:]
    U_diag = np.exp(2j * np.pi * u1)
    V_diag = np.exp(2j * np.pi * u2)
    def bott_from_basis(B_occ):
        Up = B_occ.conj().T @ (U_diag[:, None] * B_occ)
        Vp = B_occ.conj().T @ (V_diag[:, None] * B_occ)
        uu, _, vhu = np.linalg.svd(Up); Up = uu @ vhu
        uv, _, vhv = np.linalg.svd(Vp); Vp = uv @ vhv
        eigs = np.linalg.eigvals(Vp @ Up @ Vp.conj().T @ Up.conj().T)
        return float(np.sum(np.imag(np.log(eigs))) / (2.0 * np.pi))
    Bp = bott_from_basis(occ_p)
    Bm = bott_from_basis(occ_m)
    Bs = 0.5 * (Bp - Bm)
    return gap, spin_gap, Bp, Bm, Bs


# ============================================================================
# TIME-DEPENDENT PROPAGATORS (UNITARY STRANG, VELOCITY-RK4, PADE(2,2), TDDM)
# ============================================================================
def run_flake_strang(H0, rx, ry, pol_vec, w0, A0, ncyc, dt, hbar=1.0, sz=None):
    """2nd-order unitary length-gauge Strang split-operator (V/2 - K - V/2)."""
    ev, vec = eigh(H0)
    dim = len(ev)
    nocc = dim // 2
    Psi = vec[:, :nocc].copy()

    T_end = ncyc * 2.0 * np.pi / w0
    nsteps = int(np.ceil(T_end / dt))
    dt = T_end / nsteps
    ts = np.arange(nsteps) * dt
    t_mid = ts + 0.5 * dt

    s_env = np.sin(np.pi * t_mid / T_end)
    c_env = np.cos(np.pi * t_mid / T_end)
    dAdt_mid = A0 * (2.0 * s_env * c_env * (np.pi / T_end) * np.sin(w0 * t_mid)
                     + (s_env ** 2) * w0 * np.cos(w0 * t_mid))
    E_mid = -hbar * dAdt_mid

    r_proj = pol_vec[0] * rx + pol_vec[1] * ry
    K_full = (vec * np.exp((-1j * dt / hbar) * ev)) @ vec.conj().T

    Dx = np.zeros(nsteps); Dy = np.zeros(nsteps)
    Dsx = np.zeros(nsteps) if sz is not None else None
    Dsy = np.zeros(nsteps) if sz is not None else None

    for step in range(nsteps):
        dens = np.sum(np.abs(Psi) ** 2, axis=1)
        Dx[step] = np.dot(rx, dens)
        Dy[step] = np.dot(ry, dens)
        if sz is not None:
            Dsx[step] = np.dot(rx * sz, dens)
            Dsy[step] = np.dot(ry * sz, dens)
        ph = np.exp((-0.5j * dt / hbar) * E_mid[step] * r_proj)
        Psi = ph[:, None] * (K_full @ (ph[:, None] * Psi))

    nerr = float(np.max(np.abs(np.sum(np.abs(Psi) ** 2, axis=0) - 1.0)))
    ax = np.gradient(np.gradient(Dx, dt), dt)
    ay = np.gradient(np.gradient(Dy, dt), dt)
    win = np.hanning(nsteps)
    nfft = 4 * nsteps
    freqs = 2.0 * np.pi * np.fft.rfftfreq(nfft, d=dt)
    ho = freqs / w0
    Px = np.fft.rfft(ax * win, n=nfft) * dt
    Py = np.fft.rfft(ay * win, n=nfft) * dt
    out = {
        "ho": ho, "Ix": np.abs(Px) ** 2, "Iy": np.abs(Py) ** 2,
        "Px": Px, "Py": Py,
        "dphi": np.angle(Py * np.conj(Px)),
        "S3_S0": 2.0 * np.imag(np.conj(Px) * Py) / (np.abs(Px) ** 2 + np.abs(Py) ** 2 + 1e-300),
        "ev": ev, "nerr": nerr, "Dx": Dx, "Dy": Dy, "ts": ts, "dt": dt,
    }
    if sz is not None:
        asx = np.gradient(np.gradient(Dsx, dt), dt)
        asy = np.gradient(np.gradient(Dsy, dt), dt)
        Psx = np.fft.rfft(asx * win, n=nfft) * dt
        Psy = np.fft.rfft(asy * win, n=nfft) * dt
        Pxu, Pyu = 0.5 * (Px + Psx), 0.5 * (Py + Psy)
        Pxd, Pyd = 0.5 * (Px - Psx), 0.5 * (Py - Psy)
        out["Isx"] = np.abs(Psx) ** 2
        out["Isy"] = np.abs(Psy) ** 2
        out["Ixu"] = np.abs(Pxu) ** 2; out["Iyu"] = np.abs(Pyu) ** 2
        out["Ixd"] = np.abs(Pxd) ** 2; out["Iyd"] = np.abs(Pyd) ** 2
        out["S3_u"] = 2.0 * np.imag(np.conj(Pxu) * Pyu) / (out["Ixu"] + out["Iyu"] + 1e-300)
        out["S3_d"] = 2.0 * np.imag(np.conj(Pxd) * Pyd) / (out["Ixd"] + out["Iyd"] + 1e-300)
    return out


def run_flake_velocity_rk4(H0, rx, ry, pol_vec, w0, A0, ncyc, dt):
    """Peierls velocity-gauge RK4 propagator (hbar=1) for direct gauge-equivalence verification."""
    ev, vec = eigh(H0)
    dim = len(ev)
    nocc = dim // 2
    Psi = vec[:, :nocc].copy()
    T_end = ncyc * 2.0 * np.pi / w0
    nsteps = int(np.ceil(T_end / dt))
    dt = T_end / nsteps
    ts = np.arange(nsteps) * dt
    dr_proj = pol_vec[0] * (rx[:, None] - rx[None, :]) + pol_vec[1] * (ry[:, None] - ry[None, :])
    dx_mat = rx[:, None] - rx[None, :]
    dy_mat = ry[:, None] - ry[None, :]
    def A_of_t(t):
        if t <= 0.0 or t >= T_end:
            return 0.0
        return A0 * (np.sin(np.pi * t / T_end) ** 2) * np.sin(w0 * t)
    def H_vel(At):
        return H0 * np.exp(-1j * At * dr_proj)
    Jx = np.zeros(nsteps); Jy = np.zeros(nsteps)
    for step in range(nsteps):
        t = ts[step]
        At = A_of_t(t)
        Ht = H_vel(At)
        # Velocity operator v_a = i [H(t), r_a] -> (v_a)_{ij} = -i (r_{a,i} - r_{a,j}) H_{ij}(t)
        Vx = -1j * dx_mat * Ht
        Vy = -1j * dy_mat * Ht
        Jx[step] = np.real(np.sum(np.conj(Psi) * (Vx @ Psi)))
        Jy[step] = np.real(np.sum(np.conj(Psi) * (Vy @ Psi)))
        H_mid = H_vel(A_of_t(t + 0.5 * dt))
        H_end = H_vel(A_of_t(t + dt))
        k1 = -1j * (Ht @ Psi)
        k2 = -1j * (H_mid @ (Psi + 0.5 * dt * k1))
        k3 = -1j * (H_mid @ (Psi + 0.5 * dt * k2))
        k4 = -1j * (H_end @ (Psi + dt * k3))
        Psi = Psi + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    return ts, Jx, Jy


def run_2d_bulk_pade(pol_axis='x', lso=LAM_SO, lR=LAM_R, Ms=0.0, hw0=0.10, E0=0.012,
                     ncyc=8, nk1=36, nk2=36, dt_fs=0.22, T2_fs=None):
    """Unitary 4th-order Pade(2,2) (or instantaneous-eigenbasis TDDM with T2) for 2D Bi/SiC bulk."""
    w0 = hw0 / HBAR_EV_FS
    T_end = ncyc * 2.0 * np.pi / w0
    nsteps = int(np.ceil(T_end / dt_fs))
    dt = T_end / nsteps
    ts = np.arange(nsteps) * dt
    A0 = E0 / hw0
    A_arr = A0 * (np.sin(np.pi * ts / T_end) ** 2) * np.sin(w0 * ts)
    t_mid = ts + 0.5 * dt
    A_mid = A0 * (np.sin(np.pi * np.minimum(t_mid, T_end) / T_end) ** 2) * np.sin(w0 * t_mid)

    b1 = np.array([2 * np.pi / A_BI, 2 * np.pi / (np.sqrt(3.0) * A_BI)])
    b2 = np.array([0.0, 4 * np.pi / (np.sqrt(3.0) * A_BI)])
    u1 = np.linspace(0, 1, nk1, endpoint=False)
    u2 = np.linspace(0, 1, nk2, endpoint=False)
    U1, U2 = np.meshgrid(u1, u2, indexing='ij')
    kx0 = (U1 * b1[0] + U2 * b2[0]).ravel()
    ky0 = (U1 * b1[1] + U2 * b2[1]).ravel()
    nk = len(kx0)
    A_uc = 0.5 * np.sqrt(3.0) * A_BI ** 2
    weight = 1.0 / (nk * A_uc)

    H_on = np.zeros((8, 8), dtype=complex)
    H_on[0:4, 0:4] = onsite_4x4(lso, +Ms)
    H_on[4:8, 4:8] = onsite_4x4(lso, -Ms)
    Ts = [bond_4x4(d / D_BI, lR) for d in DELTAS_AB_BI]
    T_dags = [T.conj().T for T in Ts]
    comp = 0 if pol_axis == 'x' else 1
    d_proj = [d[comp] for d in DELTAS_AB_BI]
    ek0 = [np.exp(1j * (kx0 * d[0] + ky0 * d[1])) for d in DELTAS_AB_BI]

    def build_H(At):
        H = np.broadcast_to(H_on, (nk, 8, 8)).copy()
        for dp, ek, T, Td in zip(d_proj, ek0, Ts, T_dags):
            ph = (np.exp(1j * At * dp) * ek)[:, None, None]
            H[:, 0:4, 4:8] += ph * T[None, :, :]
            H[:, 4:8, 0:4] += np.conj(ph) * Td[None, :, :]
        return H

    def build_V(At):
        V = np.zeros((nk, 8, 8), dtype=complex)
        for dp, ek, T, Td in zip(d_proj, ek0, Ts, T_dags):
            if abs(dp) < 1e-12:
                continue
            ph = (1j * dp * np.exp(1j * At * dp) * ek)[:, None, None]
            V[:, 0:4, 4:8] += ph * T[None, :, :]
            V[:, 4:8, 0:4] += np.conj(ph) * Td[None, :, :]
        return V

    _, evecs = np.linalg.eigh(build_H(0.0))
    I8 = np.eye(8)[None, :, :]
    scale = dt / HBAR_EV_FS
    j_area = np.zeros(nsteps)

    if T2_fs is None:
        Psi = evecs[:, :, :4].copy()
        for step in range(nsteps):
            V = build_V(A_arr[step])
            j_area[step] = weight * np.real(np.sum(np.conj(Psi) * (V @ Psi)))
            X = scale * build_H(A_mid[step])
            X2 = X @ X
            M_l = I8 + 0.5j * X - (1.0 / 12.0) * X2
            M_r = I8 - 0.5j * X - (1.0 / 12.0) * X2
            Psi = np.linalg.solve(M_l, M_r @ Psi)
        nerr = float(np.max(np.abs(np.sum(np.abs(Psi) ** 2, axis=1) - 1.0)))
    else:
        rho = np.einsum('kij,klj->kil', evecs[:, :, :4], np.conj(evecs[:, :, :4]))
        damp = np.exp(-dt / T2_fs)
        damp_mat = damp + (1.0 - damp) * I8
        for step in range(nsteps):
            V = build_V(A_arr[step])
            j_area[step] = weight * np.real(np.einsum('kij,kji->', V, rho))
            ev_m, U_e = np.linalg.eigh(build_H(A_mid[step]))
            U_ed = np.conj(np.swapaxes(U_e, -1, -2))
            reig = U_ed @ rho @ U_e
            ph = np.exp(-1j * scale * ev_m)
            reig = (ph[:, :, None] * reig * np.conj(ph[:, None, :])) * damp_mat
            rho = U_e @ reig @ U_ed
        nerr = float(np.max(np.abs(np.trace(rho, axis1=1, axis2=2) - 4.0)))

    dJ = np.gradient(j_area, dt)
    win = np.hanning(nsteps)
    nfft = 4 * nsteps
    freqs = 2.0 * np.pi * np.fft.rfftfreq(nfft, d=dt)
    ho = freqs / w0
    spec_A = np.abs(np.fft.rfft(dJ * win, n=nfft) * dt) ** 2
    return ho, spec_A, nerr


def run_1d_ribbon_pade(blocks_dict, L_period, width_A, hw0=0.10, E0=0.012, ncyc=8,
                       nk=40, dt_fs=0.22, T2_fs=None):
    """Unitary 4th-order Pade(2,2) (or instantaneous-eigenbasis TDDM with T2) for 1D Bi/SiC ribbons."""
    w0 = hw0 / HBAR_EV_FS
    T_end = ncyc * 2.0 * np.pi / w0
    nsteps = int(np.ceil(T_end / dt_fs))
    dt = T_end / nsteps
    ts = np.arange(nsteps) * dt
    A0 = E0 / hw0
    A_arr = A0 * (np.sin(np.pi * ts / T_end) ** 2) * np.sin(w0 * ts)
    t_mid = ts + 0.5 * dt
    A_mid = A0 * (np.sin(np.pi * np.minimum(t_mid, T_end) / T_end) ** 2) * np.sin(w0 * t_mid)

    ks = np.linspace(-np.pi / L_period, np.pi / L_period, nk, endpoint=False)
    dk = 2.0 * np.pi / (L_period * nk)
    dim = next(iter(blocks_dict.values())).shape[0]
    nocc = dim // 2
    M0 = blocks_dict[0.0]
    nz_pairs = [(d, M) for d, M in blocks_dict.items() if d != 0.0]
    ek0 = [np.exp(1j * ks * d) for d, _ in nz_pairs]

    def build_H(At):
        H = np.broadcast_to(M0, (nk, dim, dim)).copy()
        for (d, M), ek in zip(nz_pairs, ek0):
            H += (np.exp(1j * At * d) * ek)[:, None, None] * M[None, :, :]
        return H

    def build_V(At):
        V = np.zeros((nk, dim, dim), dtype=complex)
        for (d, M), ek in zip(nz_pairs, ek0):
            V += (1j * d * np.exp(1j * At * d) * ek)[:, None, None] * M[None, :, :]
        return V

    _, evecs = np.linalg.eigh(build_H(0.0))
    Id = np.eye(dim)[None, :, :]
    scale = dt / HBAR_EV_FS
    J_L = np.zeros(nsteps)

    if T2_fs is None:
        Psi = evecs[:, :, :nocc].copy()
        for step in range(nsteps):
            V = build_V(A_arr[step])
            J_L[step] = (dk / (2.0 * np.pi)) * np.real(np.sum(np.conj(Psi) * (V @ Psi)))
            X = scale * build_H(A_mid[step])
            X2 = X @ X
            M_l = Id + 0.5j * X - (1.0 / 12.0) * X2
            M_r = Id - 0.5j * X - (1.0 / 12.0) * X2
            Psi = np.linalg.solve(M_l, M_r @ Psi)
        nerr = float(np.max(np.abs(np.sum(np.abs(Psi) ** 2, axis=1) - 1.0)))
    else:
        rho = np.einsum('kij,klj->kil', evecs[:, :, :nocc], np.conj(evecs[:, :, :nocc]))
        deph_stride = 10
        damp_s = np.exp(-deph_stride * dt / T2_fs)
        damp_mat = damp_s + (1.0 - damp_s) * Id
        for step in range(nsteps):
            V = build_V(A_arr[step])
            J_L[step] = (dk / (2.0 * np.pi)) * np.real(np.einsum('kij,kji->', V, rho))
            Hm = build_H(A_mid[step])
            X = scale * Hm
            M_l = Id + 0.5j * X
            M_r = Id - 0.5j * X
            U_step = np.linalg.solve(M_l, M_r)
            rho = U_step @ rho @ np.conj(np.swapaxes(U_step, -1, -2))
            if (step + 1) % deph_stride == 0:
                _, U_e = np.linalg.eigh(Hm)
                U_ed = np.conj(np.swapaxes(U_e, -1, -2))
                reig = (U_ed @ rho @ U_e) * damp_mat
                rho = U_e @ reig @ U_ed
        nerr = float(np.max(np.abs(np.trace(rho, axis1=1, axis2=2) - nocc)))

    dJ = np.gradient(J_L, dt)
    win = np.hanning(nsteps)
    nfft = 4 * nsteps
    freqs = 2.0 * np.pi * np.fft.rfftfreq(nfft, d=dt)
    ho = freqs / w0
    spec_L = np.abs(np.fft.rfft(dJ * win, n=nfft) * dt) ** 2
    spec_A = spec_L / (width_A ** 2)
    return ho, spec_L, spec_A, nerr


def hy(ho, spec, orders, halfw=0.35):
    return {n: float(np.max(spec[(ho >= n - halfw) & (ho <= n + halfw)])) for n in orders}


# ============================================================================
# DISORDERED ZZ RIBBON SUPERCELL (PERIODIC ALONG X, OPEN ALONG Y)
# ============================================================================
def run_disordered_zz_supercell(Nx=10, Ny=4, Ms=0.0, U_edge=0.0, W=0.0, W_mag=0.0,
                                seed=0, E0=0.018, hw0=0.10, ncyc=6, dt_fs=0.22):
    rng = np.random.default_rng(seed)
    L_sc = Nx * A_BI
    W_sc = Ny * 1.5 * D_BI
    ns = 2 * Nx * Ny
    dim = 4 * ns
    # Build supercell with Peierls links dx in {-a/2, 0, +a/2}
    H0 = np.zeros((dim, dim), dtype=complex)
    Hp = np.zeros((dim, dim), dtype=complex)  # dx = +a/2
    Hm = np.zeros((dim, dim), dtype=complex)  # dx = -a/2
    T1 = bond_4x4(DELTAS_AB_BI[0] / D_BI, LAM_R)
    T2 = bond_4x4(DELTAS_AB_BI[1] / D_BI, LAM_R)
    T3 = bond_4x4(DELTAS_AB_BI[2] / D_BI, LAM_R)

    def idx(ix, iy, ab):
        return 2 * ((ix % Nx) * Ny + iy) + ab

    for ix in range(Nx):
        for iy in range(Ny):
            for ab, sub in [(0, +1), (1, -1)]:
                ii = idx(ix, iy, ab)
                ed = (iy == 0 and ab == 0) or (iy == Ny - 1 and ab == 1)
                ue = U_edge if ed else 0.0
                wr = rng.uniform(-0.5 * W, 0.5 * W) if W > 0 else 0.0
                bz = rng.uniform(-0.5 * W_mag, 0.5 * W_mag) if W_mag > 0 else 0.0
                H0[4 * ii:4 * ii + 4, 4 * ii:4 * ii + 4] = onsite_4x4(LAM_SO, sub * Ms, ue + wr, bz)
            iA = idx(ix, iy, 0)
            iB = idx(ix, iy, 1)
            # T2 connects A(ix,iy) -> B(ix,iy) with dx = +a/2
            Hp[4 * iA:4 * iA + 4, 4 * iB:4 * iB + 4] += T2
            Hm[4 * iB:4 * iB + 4, 4 * iA:4 * iA + 4] += T2.conj().T
            # T3 connects A(ix,iy) -> B(ix-1,iy) with dx = -a/2
            iB_m = idx(ix - 1, iy, 1)
            Hm[4 * iA:4 * iA + 4, 4 * iB_m:4 * iB_m + 4] += T3
            Hp[4 * iB_m:4 * iB_m + 4, 4 * iA:4 * iA + 4] += T3.conj().T
            if iy > 0:
                iBp = idx(ix, iy - 1, 1)
                H0[4 * iA:4 * iA + 4, 4 * iBp:4 * iBp + 4] += T1
                H0[4 * iBp:4 * iBp + 4, 4 * iA:4 * iA + 4] += T1.conj().T

    ev0, ec0 = eigh(H0 + Hp + Hm)
    nocc = dim // 2
    dE = float(ev0[nocc] - ev0[nocc - 1])

    w0 = hw0 / HBAR_EV_FS
    T_end = ncyc * 2.0 * np.pi / w0
    nsteps = int(np.ceil(T_end / dt_fs))
    dt = T_end / nsteps
    ts = np.arange(nsteps) * dt
    A0 = E0 / hw0
    A_arr = A0 * (np.sin(np.pi * ts / T_end) ** 2) * np.sin(w0 * ts)
    t_mid = ts + 0.5 * dt
    A_mid = A0 * (np.sin(np.pi * np.minimum(t_mid, T_end) / T_end) ** 2) * np.sin(w0 * t_mid)

    Psi = ec0[:, :nocc].copy()
    Id = np.eye(dim)
    scale = dt / HBAR_EV_FS
    dx_b = 0.5 * A_BI
    J_area = np.zeros(nsteps)

    for step in range(nsteps):
        ep = np.exp(1j * A_arr[step] * dx_b)
        V = (1j * dx_b) * (ep * Hp - np.conj(ep) * Hm)
        J_area[step] = np.real(np.sum(np.conj(Psi) * (V @ Psi))) / (L_sc * W_sc)
        epm = np.exp(1j * A_mid[step] * dx_b)
        X = scale * (H0 + epm * Hp + np.conj(epm) * Hm)
        X2 = X @ X
        M_l = Id + 0.5j * X - (1.0 / 12.0) * X2
        M_r = Id - 0.5j * X - (1.0 / 12.0) * X2
        Psi = np.linalg.solve(M_l, M_r @ Psi)

    dJ = np.gradient(J_area, dt)
    win = np.hanning(nsteps)
    nfft = 4 * nsteps
    freqs = 2.0 * np.pi * np.fft.rfftfreq(nfft, d=dt)
    ho = freqs / w0
    spec = np.abs(np.fft.rfft(dJ * win, n=nfft) * dt) ** 2
    sub_mask = (ho >= 1.8) & (ho <= 6.2)
    I_sub = float(np.trapezoid(spec[sub_mask], ho[sub_mask]))
    h35 = hy(ho, spec, [3, 5])
    return dE, I_sub, h35[3], h35[5]


# ============================================================================
# TOP-LEVEL WORKER FUNCTIONS FOR PROCESS-POOL PARALLELISM (ZERO NUMERICAL CHANGE)
# ============================================================================
def _work_haldane_bott(args):
    L, t2, M, W, seed = args
    return haldane_torus_bott(L=L, t2=t2, M=M, W=W, seed=seed)


def _work_bi_bott(args):
    L, Ms, W, seed = args
    return bi_torus_spin_bott(L=L, Ms=Ms, W=W, seed=seed)


def _work_haldane_flake(args):
    coords, sub, t2, M, W, seed, dt_hal = args
    H, rx, ry = build_haldane_flake(coords, sub, t2=t2, M=M, W=W, seed=seed)
    return run_flake_strang(H, rx, ry, (0.0, 1.0), W0_HAL, A0_HAL, ncyc=10, dt=dt_hal)


def _work_bulk_pade(args):
    pol_axis, E0, ncyc, nk1, nk2, dt_fs, T2_fs = args
    return run_2d_bulk_pade(pol_axis, E0=E0, ncyc=ncyc, nk1=nk1, nk2=nk2, dt_fs=dt_fs, T2_fs=T2_fs)


def _work_ribbon_pade(args):
    kind, Nsize, Ms, U_edge, E0, ncyc, nk, dt_fs, T2_fs = args
    if kind == "ZZ":
        blk = build_zz_blocks(Nsize, Ms=Ms, U_edge=U_edge)
        return run_1d_ribbon_pade(blk, A_BI, Nsize * 1.5 * D_BI, E0=E0, ncyc=ncyc, nk=nk, dt_fs=dt_fs, T2_fs=T2_fs)
    else:
        blk = build_ac_blocks(Nsize, Ms=Ms, U_edge=U_edge)
        return run_1d_ribbon_pade(blk, 3.0 * D_BI, Nsize * 0.5 * A_BI, E0=E0, ncyc=ncyc, nk=nk, dt_fs=dt_fs, T2_fs=T2_fs)


def _work_bi_flake(args):
    coords, sub, Ms, U_edge, W, W_mag, seed, w0_bi, A0_bi, ncyc_bi, dt_bi = args
    H, rx, ry, sz = build_bi_flake(coords, sub, Ms=Ms, U_edge=U_edge, W=W, W_mag=W_mag, seed=seed)
    res = run_flake_strang(H, rx, ry, (0.0, 1.0), w0_bi, A0_bi, ncyc_bi, dt_bi, HBAR_EV_FS, sz)
    return res


def _work_supercell(args):
    Nx, Ny, Ms, U_edge, W, W_mag, seed, ncyc, dt_fs = args
    return run_disordered_zz_supercell(Nx=Nx, Ny=Ny, Ms=Ms, U_edge=U_edge, W=W, W_mag=W_mag,
                                       seed=seed, ncyc=ncyc, dt_fs=dt_fs)


# ============================================================================
# MAIN VERIFICATION SUITE
# ============================================================================
def main():
    t_all = time.time()
    n_workers = min(8, os.cpu_count() or 4)
    print("=" * 78)
    print("PC-008438 VERIFICATION: Robustness of Edge-State Harmonic Signatures in 2D TIs")
    print("=" * 78)

    # ------------------------------------------------------------------------
    # SECTION 1: HAMILTONIAN VALIDATION & EDGE-TERMINATION ANISOTROPY
    # ------------------------------------------------------------------------
    t0 = time.time()
    print("\n[SECTION 1] Bi/SiC(0001) Hamiltonian Validation & Termination Anisotropy")

    # 1A. Real-space vs Dominguez (2018) k-space & Time-Reversal Symmetry check
    sy_trs = np.kron(np.eye(2), np.array([[0, 0, -1, 0], [0, 0, 0, -1], [1, 0, 0, 0], [0, 1, 0, 0]], dtype=complex))
    max_dom_err = 0.0
    max_trs_err = 0.0
    for kx, ky in [(0.13, -0.27), (4 * np.pi / (3 * A_BI), 0.0), (-0.41, 0.52)]:
        Hk = bi_bulk_Hk(kx, ky)
        Hd = bi_bulk_Hk_dominguez(kx, ky)
        max_dom_err = max(max_dom_err, float(np.max(np.abs(Hk - Hd))))
        Hmk = bi_bulk_Hk(-kx, -ky)
        max_trs_err = max(max_trs_err, float(np.max(np.abs(sy_trs @ Hk.conj() @ sy_trs.conj().T - Hmk))))
    # Bulk gap at K=(4*pi/(3a), 0)
    evK = np.linalg.eigvalsh(bi_bulk_Hk(4 * np.pi / (3 * A_BI), 0.0))
    Eg_bulk = float(evK[4] - evK[3])
    rashba_split = float(evK[3] - evK[2])
    evK_noR = np.linalg.eigvalsh(bi_bulk_Hk(4 * np.pi / (3 * A_BI), 0.0, lR=0.0))
    Eg_noR = float(evK_noR[4] - evK_noR[3])
    evK_triv = np.linalg.eigvalsh(bi_bulk_Hk(4 * np.pi / (3 * A_BI), 0.0, Ms=MS_MATCH))
    Eg_triv_K = float(evK_triv[4] - evK_triv[3])
    print(f"  Real-space vs Dominguez(2018) max err = {max_dom_err:.2e}, TRS err = {max_trs_err:.2e}")
    print(f"  Bulk K-point: VBM={evK[3]:.4f} eV, CBM={evK[4]:.4f} eV, Eg={Eg_bulk:.4f} eV, "
          f"VB Rashba={rashba_split:.4f} eV (Eg[lR=0]={Eg_noR:.4f} eV)")
    print(f"  Gap-matched Trivial (Ms={MS_MATCH} eV): Eg(K)={Eg_triv_K:.4f} eV")
    assert max_dom_err < 1e-13 and max_trs_err < 1e-13
    assert abs(Eg_bulk - 0.6780) < 1e-4 and abs(rashba_split - 0.3840) < 1e-4
    assert abs(Eg_triv_K - Eg_bulk) < 2e-4

    # 1B. Converged wide-ribbon velocities, orbital weights & decay lengths (Bi/SiC vs Haldane)
    blk_zz24 = build_zz_blocks(24)
    blk_ac40 = build_ac_blocks(40)
    k0, dk = 0.005, 0.001
    ev_z1, ec_z1 = eigh(eval_blocks_H(blk_zz24, k0))
    ev_z2 = np.linalg.eigvalsh(eval_blocks_H(blk_zz24, k0 + dk))
    nz = len(ev_z1) // 2
    vg_zz = float(abs(ev_z2[nz] - ev_z1[nz]) / dk)
    vz = ec_z1[:, nz].reshape(-1, 4)
    wz_par = float(np.sum(np.abs(vz[:, 0]) ** 2 + np.abs(vz[:, 2]) ** 2))
    wz_perp = float(np.sum(np.abs(vz[:, 1]) ** 2 + np.abs(vz[:, 3]) ** 2))
    # Single-edge lateral penetration depth <y> (left/bottom half normalized)
    y_zz = np.array([1.5 * D_BI * (i // 2) + (0.5 * D_BI if i % 2 == 1 else 0.0) for i in range(48)])
    w_site_z = np.sum(np.abs(vz) ** 2, axis=1)
    # Sum over the 4 degenerate/near-degenerate mid-gap edge modes to get unbiased edge profile
    w4_z = np.sum(np.abs(ec_z1[:, nz - 2:nz + 2].reshape(48, 4, 4)) ** 2, axis=(1, 2))
    half_z = y_zz < 0.5 * y_zz[-1]
    y_mean_zz = float(np.dot(y_zz[half_z], w4_z[half_z]) / np.sum(w4_z[half_z]))

    ev_a1, ec_a1 = eigh(eval_blocks_H(blk_ac40, k0))
    ev_a2 = np.linalg.eigvalsh(eval_blocks_H(blk_ac40, k0 + dk))
    na = len(ev_a1) // 2
    vg_ac = float(abs(ev_a2[na] - ev_a1[na]) / dk)
    va = ec_a1[:, na].reshape(-1, 4)
    wa_par = float(np.sum(np.abs(va[:, 1]) ** 2 + np.abs(va[:, 3]) ** 2))
    wa_perp = float(np.sum(np.abs(va[:, 0]) ** 2 + np.abs(va[:, 2]) ** 2))
    x_ac = np.repeat(np.arange(40) * 0.5 * A_BI, 2)
    w4_a = np.sum(np.abs(ec_a1[:, na - 2:na + 2].reshape(80, 4, 4)) ** 2, axis=(1, 2))
    half_a = x_ac < 0.5 * x_ac[-1]
    x_mean_ac = float(np.dot(x_ac[half_a], w4_a[half_a]) / np.sum(w4_a[half_a]))

    # Haldane ribbon velocities (exact geometric NN/NNN construction, reversed anisotropy!)
    def haldane_ribbon_vg(kind):
        d_H = np.sqrt(3.0) * A_HAL
        if kind == "ZZ":
            Ny = 20
            coords, subs = [], []
            for s in range(Ny):
                xoff = (s % 2) * (0.5 * d_H)
                coords.append(np.array([xoff, s * 1.5 * A_HAL])); subs.append(+1)
                coords.append(np.array([xoff + 0.5 * d_H, (s * 1.5 + 0.5) * A_HAL])); subs.append(-1)
            ns = len(coords)
            nn_list = [[] for _ in range(ns)]
            for i in range(ns):
                for j in range(ns):
                    for m in (-1, 0, 1):
                        dr = coords[j] - coords[i] + np.array([m * d_H, 0.0])
                        if abs(np.linalg.norm(dr) - A_HAL) < 1e-4:
                            nn_list[i].append((j, dr))
            nnn_list = []
            for i in range(ns):
                for k, d_ik in nn_list[i]:
                    for j, d_kj in nn_list[k]:
                        if j == i and np.linalg.norm(d_ik + d_kj) < 1e-4:
                            continue
                        d_ij = d_ik + d_kj
                        if abs(np.linalg.norm(d_ij) - d_H) < 1e-4:
                            cz = d_ik[0] * d_kj[1] - d_ik[1] * d_kj[0]
                            nnn_list.append((i, j, d_ij[0], 1.0 if cz > 0 else -1.0))
            def Hk(kx):
                H = np.diag(M_HAL * np.array(subs, dtype=float)).astype(complex)
                for i in range(ns):
                    for j, dr in nn_list[i]:
                        H[i, j] += T1_HAL * np.exp(1j * kx * dr[0])
                for i, j, dx, nu in nnn_list:
                    H[i, j] += 1j * T2_HAL * nu * np.exp(1j * kx * dx)
                return H
            kxs = np.linspace(0, 2 * np.pi / d_H, 200, endpoint=False)
            gaps = [np.linalg.eigvalsh(Hk(k))[Ny] - np.linalg.eigvalsh(Hk(k))[Ny - 1] for k in kxs]
            kD = kxs[int(np.argmin(gaps))]
            e0 = np.linalg.eigvalsh(Hk(kD + 0.01))[Ny]
            e1 = np.linalg.eigvalsh(Hk(kD + 0.012))[Ny]
            return float(abs(e1 - e0) / 0.002)
        else:
            Nx = 24
            Ly = 3.0 * A_HAL
            coords, subs = [], []
            for c in range(Nx):
                x = c * 0.5 * d_H
                if c % 2 == 0:
                    coords.append(np.array([x, 0.0])); subs.append(+1)
                    coords.append(np.array([x, 2 * A_HAL])); subs.append(-1)
                else:
                    coords.append(np.array([x, 1.5 * A_HAL])); subs.append(+1)
                    coords.append(np.array([x, 0.5 * A_HAL])); subs.append(-1)
            ns = len(coords)
            nn_list = [[] for _ in range(ns)]
            for i in range(ns):
                for j in range(ns):
                    for m in (-1, 0, 1):
                        dr = coords[j] - coords[i] + np.array([0.0, m * Ly])
                        if abs(np.linalg.norm(dr) - A_HAL) < 1e-4:
                            nn_list[i].append((j, dr))
            nnn_list = []
            for i in range(ns):
                for k, d_ik in nn_list[i]:
                    for j, d_kj in nn_list[k]:
                        d_ij = d_ik + d_kj
                        if abs(np.linalg.norm(d_ij) - d_H) < 1e-4:
                            cz = d_ik[0] * d_kj[1] - d_ik[1] * d_kj[0]
                            nnn_list.append((i, j, d_ij[1], 1.0 if cz > 0 else -1.0))
            def Hk(ky):
                H = np.diag(M_HAL * np.array(subs, dtype=float)).astype(complex)
                for i in range(ns):
                    for j, dr in nn_list[i]:
                        H[i, j] += T1_HAL * np.exp(1j * ky * dr[1])
                for i, j, dy, nu in nnn_list:
                    H[i, j] += 1j * T2_HAL * nu * np.exp(1j * ky * dy)
                return H
            kys = np.linspace(-np.pi / Ly, np.pi / Ly, 120, endpoint=False)
            gaps = [np.linalg.eigvalsh(Hk(k))[Nx] - np.linalg.eigvalsh(Hk(k))[Nx - 1] for k in kys]
            kD = kys[int(np.argmin(gaps))]
            e0 = np.linalg.eigvalsh(Hk(kD))[Nx]
            e1 = np.linalg.eigvalsh(Hk(kD + 1e-3))[Nx]
            return float(abs(e1 - e0) / 1e-3)

    vg_hal_zz = haldane_ribbon_vg("ZZ")
    vg_hal_ac = haldane_ribbon_vg("AC")
    ratio_bi = vg_ac / vg_zz
    ratio_hal = vg_hal_ac / vg_hal_zz
    print(f"  Bi/SiC ZZ (Ny=24): hbar*vg = {vg_zz:.4f} eV*A, <y> = {y_mean_zz:.2f} A, "
          f"w(p_par)={100*wz_par:.1f}%, w(p_perp)={100*wz_perp:.1f}%")
    print(f"  Bi/SiC AC (Nx=40): hbar*vg = {vg_ac:.4f} eV*A, <x> = {x_mean_ac:.2f} A, "
          f"w(p_par)={100*wa_par:.1f}%, w(p_perp)={100*wa_perp:.1f}%")
    print(f"  Haldane ribbons: vg(ZZ)={vg_hal_zz:.4f} a.u. (x 2/sqrt(3)={vg_hal_zz*2/np.sqrt(3):.4f}), vg(AC)={vg_hal_ac:.4f} a.u.")
    print(f"  ANISOTROPY RATIO v_g(AC)/v_g(ZZ): Bi/SiC = {ratio_bi:.3f} vs Haldane = {ratio_hal:.3f} (REVERSED!)")
    assert 2.70 < ratio_bi < 2.80 and 0.72 < ratio_hal < 0.78

    # 1C. Finite-width hybridization gap & closed-flake perimeter scaling
    hyb_ac = []
    for nx in [12, 16, 20, 28, 36]:
        ev0 = np.linalg.eigvalsh(eval_blocks_H(build_ac_blocks(nx), 0.0))
        m = len(ev0) // 2
        hyb_ac.append((nx, nx * 0.5 * A_BI / 10.0, float(ev0[m] - ev0[m - 1]) * 1e3))
    print("  AC finite-width hybridization gap (meV): " +
          ", ".join(f"Nx={nx}({w:.2f}nm):{dh:.1f}" for nx, w, dh in hyb_ac))

    print("  Bi/SiC closed hexagonal flake perimeter quantization:")
    dE_zz4, dE_ac3, dE_zz6, dE_ac4 = 0.0, 0.0, 0.0, 0.0
    for kind, sizes in [("ZZ", [3, 4, 5, 6]), ("AC", [2, 3, 4])]:
        for sz in sizes:
            coords, sub = make_zz_hex_flake(sz, D_BI) if kind == "ZZ" else make_ac_hex_flake_m(sz, D_BI)
            H, _, _, _ = build_bi_flake(coords, sub)
            ev = np.linalg.eigvalsh(H)
            m = len(ev) // 2
            dE_hl = float(ev[m] - ev[m - 1])
            perim = float(ConvexHull(coords).area)
            if kind == "ZZ" and sz == 4: dE_zz4 = dE_hl
            if kind == "AC" and sz == 3: dE_ac3 = dE_hl
            if kind == "ZZ" and sz == 6: dE_zz6 = dE_hl
            if kind == "AC" and sz == 4: dE_ac4 = dE_hl
            print(f"    {kind} size={sz} (Ns={len(coords):3d}, P={perim:6.2f} A): dE_HL={dE_hl:.4f} eV")
    print(f"  Matched-perimeter ratio: dE(AC m=4)/dE(ZZ N=6) = {dE_ac4/dE_zz6:.2f}x; "
          f"dE(AC m=3)/dE(ZZ N=4) = {dE_ac3/dE_zz4:.2f}x  [{time.time()-t0:.1f}s]")
    assert dE_ac3 / dE_zz4 > 3.1 and dE_ac4 / dE_zz6 > 3.1

    with ProcessPoolExecutor(max_workers=n_workers) as pool:
        # ------------------------------------------------------------------------
        # SECTION 2: CERTIFIED REAL-SPACE TOPOLOGICAL INVARIANTS UNDER DISORDER
        # ------------------------------------------------------------------------
        t0 = time.time()
        print("\n[SECTION 2] Certified Real-Space Bott & Spin-Bott Invariants under Disorder")
        print("  Haldane Bott index B(W) on 14x14 torus (392 sites):")
        hal_Ws = [0.0, 0.10, 0.20, 0.30, 0.40, 0.50, 0.70, 1.00]
        hal_jobs = [(14, T2_HAL, M_HAL, W, 42) for W in hal_Ws] + [(14, 0.0, M_HAL_TRIV, 0.0, 0)]
        bi_Ws = [0.0, 0.30, 0.60, 1.00, 2.00, 3.00, 4.00]
        bi_jobs = [(9, 0.0, W, 101) for W in bi_Ws] + [(9, MS_MATCH, 0.0, 0)]
        f_hb = [pool.submit(_work_haldane_bott, j) for j in hal_jobs]
        f_bb = [pool.submit(_work_bi_bott, j) for j in bi_jobs]
        for W, fut in zip(hal_Ws, f_hb[:-1]):
            gap, B = fut.result()
            print(f"    W={W:.2f} a.u. (W/Eg_M={W/0.2010:.2f}): E_gap={gap:.4f} a.u., B={B:+.4f}")
            if W <= 0.40:
                assert abs(B + 1.0) < 1e-3
            if W == 1.00:
                assert abs(B) < 1e-3
        gap_ht, B_ht = f_hb[-1].result()
        print(f"    Gap-matched Trivial (t2=0, M={M_HAL_TRIV}): E_gap={gap_ht:.4f} a.u., B={B_ht:+.4f}")
        assert abs(B_ht) < 1e-3

        print("  Bi/SiC(0001) Spin-Bott index B_s(W) on 9x9 exact-K/K' torus (162 sites, 648 orbitals):")
        for W, fut in zip(bi_Ws, f_bb[:-1]):
            gap, sgap, Bp, Bm, Bs = fut.result()
            print(f"    W={W:.2f} eV (W/Eg={W/Eg_bulk:.2f}): E_gap={gap:.4f} eV, spin_gap={sgap:.4f}, "
                  f"B+={Bp:+.3f}, B-={Bm:+.3f}, B_s={Bs:+.3f}")
            assert abs(Bs - 1.0) < 1e-2 and sgap > 1.90
        gap_bt, sgap_bt, _, _, Bs_bt = f_bb[-1].result()
        print(f"    Gap-matched Trivial (Ms={MS_MATCH} eV): E_gap={gap_bt:.4f} eV, spin_gap={sgap_bt:.4f}, B_s={Bs_bt:+.3f}  [{time.time()-t0:.1f}s]")
        assert abs(Bs_bt) < 1e-2

        # ------------------------------------------------------------------------
        # SECTION 3: HALDANE FLAKES — JB2022 BENCHMARK, GAUGE CHECK, AC & DISORDER
        # ------------------------------------------------------------------------
        t0 = time.time()
        print("\n[SECTION 3] Haldane Flakes: Juerss & Bauer (2022) Reproduction, AC & Disorder Ensemble")

        # 3A. Length-Strang vs Velocity-RK4 Gauge Equivalence Check on Haldane ZZ N=4
        c_g, s_g = make_zz_hex_flake(4, A_HAL)
        H_g, rx_g, ry_g = build_haldane_flake(c_g, s_g)
        c_hz, s_hz = make_zz_hex_flake(7, A_HAL)
        c_ha, s_ha = make_ac_hex_flake_m(4, A_HAL)
        c_hv, s_hv = remove_edge_vacancies(c_hz, s_hz, A_HAL, n_vac=2, seed=7)
        dt_hal = 5.0

        # Submit all 11 independent Haldane flake runs in parallel while running gauge check
        f_hz0 = pool.submit(_work_haldane_flake, (c_hz, s_hz, T2_HAL, M_HAL, 0.0, 0, dt_hal))
        f_hzt = pool.submit(_work_haldane_flake, (c_hz, s_hz, 0.0, M_HAL_TRIV, 0.0, 0, dt_hal))
        f_ha0 = pool.submit(_work_haldane_flake, (c_ha, s_ha, T2_HAL, M_HAL, 0.0, 0, dt_hal))
        f_hat = pool.submit(_work_haldane_flake, (c_ha, s_ha, 0.0, M_HAL_TRIV, 0.0, 0, dt_hal))
        f_hv  = pool.submit(_work_haldane_flake, (c_hv, s_hv, T2_HAL, M_HAL, 0.0, 0, dt_hal))
        f_hd = {W: [pool.submit(_work_haldane_flake, (c_hz, s_hz, T2_HAL, M_HAL, W, 100 + sd, dt_hal))
                    for sd in range(3)] for W in [0.10, 0.30]}

        res_len = run_flake_strang(H_g, rx_g, ry_g, (0.0, 1.0), W0_HAL, A0_HAL, ncyc=2, dt=0.5, hbar=1.0)
        ts_v, Jx_v, Jy_v = run_flake_velocity_rk4(H_g, rx_g, ry_g, (0.0, 1.0), W0_HAL, A0_HAL, ncyc=2, dt=0.5)
        Jx_l = np.gradient(res_len["Dx"], res_len["dt"])
        Jy_l = np.gradient(res_len["Dy"], res_len["dt"])
        rel_Jx = float(np.linalg.norm(Jx_l[4:-4] - Jx_v[4:-4]) / np.linalg.norm(Jx_v[4:-4]))
        rel_Jy = float(np.linalg.norm(Jy_l[4:-4] - Jy_v[4:-4]) / np.linalg.norm(Jy_v[4:-4]))
        print(f"  Gauge Equivalence (Haldane ZZ N=4, Length-Strang vs Velocity-RK4): "
              f"rel L2 err Jx={rel_Jx:.2e}, Jy={rel_Jy:.2e}")
        assert rel_Jx < 5e-3 and rel_Jy < 5e-3

        r_hz0, r_hzt = f_hz0.result(), f_hzt.result()
        r_ha0, r_hat = f_ha0.result(), f_hat.result()
        r_hv = f_hv.result()

        ho_h = r_hz0["ho"]
        m_sub = (ho_h >= 1.5) & (ho_h <= 15.5)
        m_mid = (ho_h >= 5.5) & (ho_h <= 14.0)
        m_w1 = (ho_h >= 1.5) & (ho_h <= 3.5)
        m_w2 = (ho_h >= 7.5) & (ho_h <= 13.5)
        m_w3 = (ho_h >= 14.2) & (ho_h <= 15.0)

        def pk_info(res, mask):
            Itot = res["Ix"] + res["Iy"]
            idx = np.where(mask)[0][np.argmax(Itot[mask])]
            return float(res["ho"][idx]), float(np.log10(Itot[idx] + 1e-300)), float(res["dphi"][idx] / np.pi)

        w1_z, p1_z, ph1_z = pk_info(r_hz0, m_w1)
        w2_z, p2_z, ph2_z = pk_info(r_hz0, m_w2)
        w3_z, p3_z, ph3_z = pk_info(r_hz0, m_w3)
        w1_a, p1_a, ph1_a = pk_info(r_ha0, m_w1)
        Isub_hz0 = float(np.trapezoid((r_hz0["Ix"] + r_hz0["Iy"])[m_sub], ho_h[m_sub]))
        Isub_hzt = float(np.trapezoid((r_hzt["Ix"] + r_hzt["Iy"])[m_sub], ho_h[m_sub]))
        Imid_hz0 = float(np.trapezoid((r_hz0["Ix"] + r_hz0["Iy"])[m_mid], ho_h[m_mid]))
        Imid_hzt = float(np.trapezoid((r_hzt["Ix"] + r_hzt["Iy"])[m_mid], ho_h[m_mid]))
        Isub_ha0 = float(np.trapezoid((r_ha0["Ix"] + r_ha0["Iy"])[m_sub], ho_h[m_sub]))
        Isub_hat = float(np.trapezoid((r_hat["Ix"] + r_hat["Iy"])[m_sub], ho_h[m_sub]))

        print(f"  Haldane ZZ N=7 (Ns=294) clean TI (norm_err={r_hz0['nerr']:.1e}):")
        print(f"    m=1: w1={w1_z:.2f}w0 (dphi={ph1_z:+.2f}pi), m=5: w2={w2_z:.2f}w0 (dphi={ph2_z:+.2f}pi), "
              f"m=7: w3={w3_z:.2f}w0 (dphi={ph3_z:+.2f}pi)")
        print(f"    TI/Triv contrast: sub-gap [1.5,15.5]={Isub_hz0/Isub_hzt:.2e}x, mid-gap [5.5,14]={Imid_hz0/Imid_hzt:.2e}x")
        print(f"  Haldane AC m=4 (Ns=222) clean TI: w1={w1_a:.2f}w0 (dphi={ph1_a:+.2f}pi), TI/Triv={Isub_ha0/Isub_hat:.2e}x")
        assert abs(w1_z - 2.40) < 0.08 and abs(ph1_z + 0.50) < 0.03
        assert abs(w2_z - 11.28) < 0.15 and abs(ph2_z - 0.50) < 0.03
        assert abs(w1_a - 1.78) < 0.08 and abs(ph1_a + 0.50) < 0.03
        assert Isub_hz0 / Isub_hzt > 1e4

        w1_v, _, ph1_v = pk_info(r_hv, m_w1)
        print(f"  Haldane ZZ N=7 + 2 edge vacancies: w1={w1_v:.2f}w0 (redshifted from {w1_z:.2f}, dphi={ph1_v:+.2f}pi)")
        assert w1_v < w1_z and abs(ph1_v + 0.50) < 0.08

        print("  Haldane ZZ N=7 Disorder Ensemble (N_ens=3, certified B=-1):")
        for W in [0.10, 0.30]:
            w1s, ph1s, w2s, ph2s = [], [], [], []
            I_ens = np.zeros_like(ho_h)
            for fut in f_hd[W]:
                rw = fut.result()
                a1, _, p1 = pk_info(rw, m_w1)
                a2, _, p2 = pk_info(rw, m_w2)
                w1s.append(a1); ph1s.append(p1); w2s.append(a2); ph2s.append(p2)
                I_ens += (rw["Ix"] + rw["Iy"]) / 3.0
            Isub_e = float(np.trapezoid(I_ens[m_sub], ho_h[m_sub]))
            print(f"    W={W:.2f}: w1={np.mean(w1s):.2f}+-{np.std(w1s):.2f}w0 (phi={np.mean(ph1s):+.2f}pi) | "
                  f"w2={np.mean(w2s):.2f}+-{np.std(w2s):.2f}w0 (phi={np.mean(ph2s):+.2f}pi) | ens/Triv={Isub_e/Isub_hzt:.2e}x")
        print(f"  [Section 3 elapsed: {time.time()-t0:.1f}s]")

        # ------------------------------------------------------------------------
        # SECTION 4: Bi/SiC(0001) 2D BULK VS RIBBONS — FIELD, WIDTH, CONFOUNDERS & T2
        # ------------------------------------------------------------------------
        t0 = time.time()
        print("\n[SECTION 4] Bi/SiC(0001) 2D Bulk vs ZZ & AC Ribbons (hw0=0.10 eV, Eg=6.78 w0)")

        W_zz = 8 * 1.5 * D_BI
        W_ac12 = 12 * 0.5 * A_BI

        # Submit ALL Section 4 independent bulk & ribbon jobs simultaneously (heaviest first)
        f_t2 = {}
        for T2 in [None, 60.0, 15.0]:
            f_t2[T2] = (
                pool.submit(_work_bulk_pade, ('x', 0.015, 6, 24, 24, 0.60, T2)),
                pool.submit(_work_bulk_pade, ('y', 0.015, 6, 24, 24, 0.60, T2)),
                pool.submit(_work_ribbon_pade, ("ZZ", 8, 0.0, 0.0, 0.015, 6, 12, 0.60, T2)),
                pool.submit(_work_ribbon_pade, ("AC", 12, 0.0, 0.0, 0.015, 6, 12, 0.60, T2)),
            )
        f_w = {
            16: pool.submit(_work_ribbon_pade, ("AC", 16, 0.0, 0.0, 0.012, 6, 12, 0.50, None)),
            24: pool.submit(_work_ribbon_pade, ("AC", 24, 0.0, 0.0, 0.012, 6, 8, 0.50, None)),
        }
        f_fs = {}
        for E0 in [0.012, 0.018, 0.025]:
            f_fs[E0] = (
                pool.submit(_work_bulk_pade, ('x', E0, 6, 36, 36, 0.50, None)),
                pool.submit(_work_bulk_pade, ('y', E0, 6, 36, 36, 0.50, None)),
                pool.submit(_work_ribbon_pade, ("ZZ", 8, 0.0, 0.0, E0, 6, 14, 0.50, None)),
                pool.submit(_work_ribbon_pade, ("ZZ", 8, MS_MATCH, 0.0, E0, 6, 8, 0.50, None)),
                pool.submit(_work_ribbon_pade, ("ZZ", 8, MS_MATCH, 1.25, E0, 6, 14, 0.50, None)),
                pool.submit(_work_ribbon_pade, ("AC", 12, 0.0, 0.0, E0, 6, 14, 0.50, None)),
                pool.submit(_work_ribbon_pade, ("AC", 12, MS_MATCH, 0.0, E0, 6, 8, 0.50, None)),
            )
        f_acU = pool.submit(_work_ribbon_pade, ("AC", 12, MS_MATCH, 1.40, 0.018, 6, 12, 0.50, None))
        f_b30 = pool.submit(_work_bulk_pade, ('y', 0.012, 6, 30, 30, 0.45, None))
        f_b48 = pool.submit(_work_bulk_pade, ('y', 0.012, 6, 48, 48, 0.45, None))

        ho_b30, Ib30, _ = f_b30.result()
        ho_b48, Ib48, _ = f_b48.result()
        y30, y48 = hy(ho_b30, Ib30, [1, 3, 5]), hy(ho_b48, Ib48, [1, 3, 5])
        print(f"  2D Bulk convergence (E0=0.012 V/A, 6 cyc, dt=0.45fs): nk=30 HO(1,3,5)=({np.log10(y30[1]):.2f},{np.log10(y30[3]):.2f},{np.log10(y30[5]):.2f}) "
              f"vs nk=48 ({np.log10(y48[1]):.2f},{np.log10(y48[3]):.2f},{np.log10(y48[5]):.2f})")

        print("  Field sweep (6 cyc, dt=0.50fs Pade(2,2), ZZ Ny=8 [3.71nm] vs AC Nx=12 [3.21nm], norm_err < 1e-13):")
        ac12_ho3_012 = None
        ac12_IL3_012 = None
        IA_a18_cache = None
        for E0 in [0.012, 0.018, 0.025]:
            ho_bx, I_bx, ne1 = f_fs[E0][0].result()
            ho_by, I_by, _   = f_fs[E0][1].result()
            ho_r, IL_z, IA_z, ne2 = f_fs[E0][2].result()
            _, _, IA_zt0, _       = f_fs[E0][3].result()
            _, _, IA_ztM, _       = f_fs[E0][4].result()
            _, IL_a, IA_a, ne3    = f_fs[E0][5].result()
            _, _, IA_at0, _       = f_fs[E0][6].result()
            assert max(ne1, ne2, ne3) < 1e-12
            bx3 = hy(ho_bx, I_bx, [3])[3]; by3 = hy(ho_by, I_by, [3])[3]
            z3 = hy(ho_r, IA_z, [3])[3]; zt0_3 = hy(ho_r, IA_zt0, [3])[3]; ztM_3 = hy(ho_r, IA_ztM, [3])[3]
            a3 = hy(ho_r, IA_a, [3])[3]; at0_3 = hy(ho_r, IA_at0, [3])[3]
            ILz3 = hy(ho_r, IL_z, [3])[3]; ILa3 = hy(ho_r, IL_a, [3])[3]
            if E0 == 0.012:
                ac12_ho3_012 = a3; ac12_IL3_012 = ILa3
            if E0 == 0.018:
                IA_a18_cache = IA_a
            Wc_z3 = (W_zz / 10.0) * np.sqrt(z3 / bx3)
            Wc_a3 = (W_ac12 / 10.0) * np.sqrt(a3 / by3)
            bx5 = hy(ho_bx, I_bx, [5])[5]; by5 = hy(ho_by, I_by, [5])[5]
            z5 = hy(ho_r, IA_z, [5])[5]; a5 = hy(ho_r, IA_a, [5])[5]
            Wc_z5 = (W_zz / 10.0) * np.sqrt(z5 / bx5)
            Wc_a5 = (W_ac12 / 10.0) * np.sqrt(a5 / by5)
            print(f"    E0={E0:.3f} V/A | HO3: ZZ/B={z3/bx3:6.2f}(Wc={Wc_z3:4.1f}nm), ZZ/TrivMet={z3/ztM_3:.2f} | "
                  f"AC/B={a3/by3:8.1f}(Wc={Wc_a3:5.1f}nm), AC/Triv0={a3/at0_3:.1e} | IL(AC)/IL(ZZ)={ILa3/ILz3:6.1f}x "
                  f"| HO5 Wc(ZZ/AC)=({Wc_z5:.1f}/{Wc_a5:.1f}nm)")
            if E0 <= 0.018:
                assert ILa3 / ILz3 > 40.0 and z3 / ztM_3 < 0.5 and Wc_a3 > 35.0 and Wc_z3 < 6.0

        _, _, IA_atU, _ = f_acU.result()
        ac_over_trivU3 = hy(ho_r, IA_a18_cache, [3])[3] / hy(ho_r, IA_atU, [3])[3]
        ac_over_trivU5 = hy(ho_r, IA_a18_cache, [5])[5] / hy(ho_r, IA_atU, [5])[5]
        print(f"  AC ordinary-boundary control (E0=0.018 V/A, U_edge=1.40 eV): "
              f"AC_TI/Triv(U=1.4) = {ac_over_trivU3:.1f}x (HO3), {ac_over_trivU5:.1f}x (HO5)")
        assert ac_over_trivU3 > 50.0

        print("  Isolated-edge AC width scaling at E0=0.012 V/A (separating hybridization vs isolated edge):")
        b3y_48 = y48[3]
        Wc12 = (W_ac12 / 10.0) * np.sqrt(ac12_ho3_012 / b3y_48)
        print(f"    AC Nx=12 (W={W_ac12/10:.2f}nm, d_hyb=93.9meV): "
              f"log10(IL_HO3)={np.log10(ac12_IL3_012):.2f}, IA/Bulk={ac12_ho3_012/b3y_48:7.1f}x, Wc(HO3)={Wc12:5.1f}nm")
        for nx in [16, 24]:
            W_ac = nx * 0.5 * A_BI
            ev0 = np.linalg.eigvalsh(eval_blocks_H(build_ac_blocks(nx), 0.0))
            dh_meV = float(ev0[len(ev0) // 2] - ev0[len(ev0) // 2 - 1]) * 1e3
            ho_w, IL_w, IA_w, _ = f_w[nx].result()
            a3_w = hy(ho_w, IA_w, [3])[3]
            IL3_w = hy(ho_w, IL_w, [3])[3]
            Wc_w = (W_ac / 10.0) * np.sqrt(a3_w / b3y_48)
            print(f"    AC Nx={nx:2d} (W={W_ac/10:.2f}nm, d_hyb={dh_meV:4.1f}meV): "
                  f"log10(IL_HO3)={np.log10(IL3_w):.2f}, IA/Bulk={a3_w/b3y_48:7.1f}x, Wc(HO3)={Wc_w:5.1f}nm")
            if nx == 24:
                assert Wc_w > 40.0

        print("  Dephasing T2 sweep at E0=0.015 V/A (6 cyc, T_cyc=41.4 fs):")
        for T2 in [None, 60.0, 15.0]:
            lbl = "inf" if T2 is None else f"{T2:.0f}fs"
            hbx, ibx, _ = f_t2[T2][0].result()
            hby, iby, _ = f_t2[T2][1].result()
            hr, _, iaz, _ = f_t2[T2][2].result()
            _, _, iaa, _  = f_t2[T2][3].result()
            b3x, b5x = hy(hbx, ibx, [3, 5])[3], hy(hbx, ibx, [3, 5])[5]
            b3y, b5y = hy(hby, iby, [3, 5])[3], hy(hby, iby, [3, 5])[5]
            z3, z5 = hy(hr, iaz, [3, 5])[3], hy(hr, iaz, [3, 5])[5]
            a3, a5 = hy(hr, iaa, [3, 5])[3], hy(hr, iaa, [3, 5])[5]
            wcz3 = (W_zz / 10.0) * np.sqrt(z3 / b3x)
            wca3 = (W_ac12 / 10.0) * np.sqrt(a3 / b3y)
            wca5 = (W_ac12 / 10.0) * np.sqrt(a5 / b5y)
            print(f"    T2={lbl:5s}: HO3 ZZ/B={z3/b3x:5.2f}(Wc={wcz3:4.1f}nm), AC/B={a3/b3y:6.1f}(Wc={wca3:4.1f}nm) | "
                  f"HO5 AC/B={a5/b5y:5.1f}(Wc={wca5:4.1f}nm)")
            if T2 == 15.0:
                assert a3 / b3y > 25.0 and wca3 > 15.0
        print(f"  [Section 4 elapsed: {time.time()-t0:.1f}s]")

        # ------------------------------------------------------------------------
        # SECTION 5: Bi/SiC(0001) CLOSED FLAKES (SPIN HELICITY, DISORDER) & ZZ SUPERCELL
        # ------------------------------------------------------------------------
        t0 = time.time()
        print("\n[SECTION 5] Bi/SiC(0001) Closed Flakes (ZZ N=4 vs AC m=3) & Disordered ZZ Supercell")

        w0_bi = 0.10 / HBAR_EV_FS
        A0_bi = 0.018 / 0.10
        dt_bi = 0.40
        ncyc_bi = 6

        c_bz, s_bz = make_zz_hex_flake(4, D_BI)
        c_ba, s_ba = make_ac_hex_flake_m(3, D_BI)
        cv_z, sv_z = remove_edge_vacancies(c_bz, s_bz, D_BI, n_vac=2, seed=11)
        cv_a, sv_a = remove_edge_vacancies(c_ba, s_ba, D_BI, n_vac=2, seed=11)

        def analyze_bi_flake(res, ho_lo=1.5, ho_hi=6.2):
            ho = res["ho"]
            m = (ho >= ho_lo) & (ho <= ho_hi)
            Iy_sub = float(np.trapezoid(res["Iy"][m], ho[m]))
            Ix_sub = float(np.trapezoid(res["Ix"][m], ho[m]))
            Isx_sub = float(np.trapezoid(res["Isx"][m], ho[m]))
            Isy_sub = float(np.trapezoid(res["Isy"][m], ho[m]))
            idx = np.where(m)[0][np.argmax(res["Iy"][m])]
            return {
                "Iy_sub": Iy_sub, "Ix_sub": Ix_sub, "depol": Ix_sub / (Iy_sub + 1e-300),
                "Isx_sub": Isx_sub, "Isy_sub": Isy_sub,
                "w_pk": float(ho[idx]), "I_pk": float(res["Iy"][idx]),
                "S3_tot": float(res["S3_S0"][idx]),
                "S3_u": float(res["S3_u"][idx]), "S3_d": float(res["S3_d"][idx]),
                "Isx_Iys_pk": float(res["Isx"][idx] / (res["Isy"][idx] + 1e-300)),
                "dE": float(res["ev"][len(res["ev"]) // 2] - res["ev"][len(res["ev"]) // 2 - 1]),
            }

        # Submit all 21 Bi/SiC flake jobs + 6 supercell jobs in parallel!
        f_bz0  = pool.submit(_work_bi_flake, (c_bz, s_bz, 0.0, 0.0, 0.0, 0.0, 0, w0_bi, A0_bi, ncyc_bi, dt_bi))
        f_bzt0 = pool.submit(_work_bi_flake, (c_bz, s_bz, MS_MATCH, 0.0, 0.0, 0.0, 0, w0_bi, A0_bi, ncyc_bi, dt_bi))
        f_bztU = pool.submit(_work_bi_flake, (c_bz, s_bz, MS_MATCH, 1.10, 0.0, 0.0, 0, w0_bi, A0_bi, ncyc_bi, dt_bi))
        f_ba0  = pool.submit(_work_bi_flake, (c_ba, s_ba, 0.0, 0.0, 0.0, 0.0, 0, w0_bi, A0_bi, ncyc_bi, dt_bi))
        f_bat0 = pool.submit(_work_bi_flake, (c_ba, s_ba, MS_MATCH, 0.0, 0.0, 0.0, 0, w0_bi, A0_bi, ncyc_bi, dt_bi))
        f_batU = pool.submit(_work_bi_flake, (c_ba, s_ba, MS_MATCH, 1.40, 0.0, 0.0, 0, w0_bi, A0_bi, ncyc_bi, dt_bi))
        f_bd = {}
        for tag, coords, sub in [("ZZ N=4", c_bz, s_bz), ("AC m=3", c_ba, s_ba)]:
            for W in [0.20, 0.50]:
                f_bd[(tag, W)] = [pool.submit(_work_bi_flake, (coords, sub, 0.0, 0.0, W, 0.0, 200 + sd,
                                                               w0_bi, A0_bi, ncyc_bi, dt_bi)) for sd in range(3)]
        f_vz = pool.submit(_work_bi_flake, (cv_z, sv_z, 0.0, 0.0, 0.0, 0.0, 0, w0_bi, A0_bi, ncyc_bi, dt_bi))
        f_va = pool.submit(_work_bi_flake, (cv_a, sv_a, 0.0, 0.0, 0.0, 0.0, 0, w0_bi, A0_bi, ncyc_bi, dt_bi))
        f_mg = pool.submit(_work_bi_flake, (c_bz, s_bz, 0.0, 0.0, 0.0, 0.20, 17, w0_bi, A0_bi, ncyc_bi, dt_bi))
        f_sc_tr0 = pool.submit(_work_supercell, (8, 5, MS_MATCH, 0.0, 0.0, 0.0, 0, 5, 0.50))
        f_sc_ti0 = pool.submit(_work_supercell, (8, 5, 0.0, 0.0, 0.0, 0.0, 5, 5, 0.50))
        f_sc_tm0 = pool.submit(_work_supercell, (8, 5, MS_MATCH, 1.25, 0.0, 0.0, 5, 5, 0.50))
        f_sc_ti4 = pool.submit(_work_supercell, (8, 5, 0.0, 0.0, 0.40, 0.0, 5, 5, 0.50))
        f_sc_tm4 = pool.submit(_work_supercell, (8, 5, MS_MATCH, 1.25, 0.40, 0.0, 5, 5, 0.50))
        f_sc_mg4 = pool.submit(_work_supercell, (8, 5, 0.0, 0.0, 0.0, 0.40, 5, 5, 0.50))

        r_bz0, r_bzt0, r_bztU = f_bz0.result(), f_bzt0.result(), f_bztU.result()
        r_ba0, r_bat0, r_batU = f_ba0.result(), f_bat0.result(), f_batU.result()
        az0, azt0, aztU = analyze_bi_flake(r_bz0), analyze_bi_flake(r_bzt0), analyze_bi_flake(r_bztU)
        aa0, aat0, aatU = analyze_bi_flake(r_ba0), analyze_bi_flake(r_bat0), analyze_bi_flake(r_batU)

        az0_low = analyze_bi_flake(r_bz0, ho_lo=0.7, ho_hi=1.8)
        print(f"  Clean Bi/SiC ZZ N=4 (Ns=96, dE={az0['dE']:.4f}eV): TI/Triv0={az0['Iy_sub']/azt0['Iy_sub']:.2e}x, "
              f"TI/Triv(U=1.1)={az0['Iy_sub']/aztU['Iy_sub']:.1f}x")
        print(f"    Charge depol Ix/Iy={az0['depol']:.2e}, S3_tot={az0['S3_tot']:+.4f} | "
              f"Fund peak @ {az0_low['w_pk']:.2f}w0: S3(up/dn)=({az0_low['S3_u']:+.3f}/{az0_low['S3_d']:+.3f}), "
              f"Spin-J Isx/Isy={az0_low['Isx_Iys_pk']:.1e}")
        print(f"  Clean Bi/SiC AC m=3 (Ns=114, dE={aa0['dE']:.4f}eV): TI/Triv0={aa0['Iy_sub']/aat0['Iy_sub']:.2e}x, "
              f"TI/Triv(U=1.4)={aa0['Iy_sub']/aatU['Iy_sub']:.1f}x")
        print(f"    Charge depol Ix/Iy={aa0['depol']:.2e}, S3_tot={aa0['S3_tot']:+.4f} | "
              f"Dom peak @ {aa0['w_pk']:.2f}w0: S3(up/dn)=({aa0['S3_u']:+.4f}/{aa0['S3_d']:+.4f}), "
              f"Spin-J Isx/Isy={aa0['Isx_Iys_pk']:.1e}")
        assert az0["depol"] < 1e-18 and aa0["depol"] < 1e-18
        assert abs(aa0["S3_u"]) > 0.98 and abs(aa0["S3_u"] + aa0["S3_d"]) < 1e-6
        assert aa0["Isx_Iys_pk"] > 1e18 and az0["Iy_sub"] / azt0["Iy_sub"] > 1e5 and aa0["Iy_sub"] / aat0["Iy_sub"] > 1e4

        print("  Mild Anderson Disorder Ensemble (N_ens=3, certified B_s=+1.000, E0=0.018 V/A):")
        for tag, base_triv in [("ZZ N=4", azt0["Iy_sub"]), ("AC m=3", aat0["Iy_sub"])]:
            dep_50 = 0.0
            for W in [0.20, 0.50]:
                dEs, pks, deps, Iys = [], [], [], []
                for fut in f_bd[(tag, W)]:
                    aw = analyze_bi_flake(fut.result())
                    dEs.append(aw["dE"]); pks.append(aw["w_pk"]); deps.append(aw["depol"]); Iys.append(aw["Iy_sub"])
                if W == 0.50:
                    dep_50 = float(np.mean(deps))
                print(f"    {tag} W={W:.2f}eV: dE={np.mean(dEs):.4f}+-{np.std(dEs):.4f}eV, "
                      f"dom_pk={np.mean(pks):.2f}+-{np.std(pks):.2f}w0, depol={np.mean(deps):.4f}, "
                      f"TI/Triv0={np.mean(Iys)/base_triv:.2e}x")
            if tag == "ZZ N=4":
                dep_zz50 = dep_50
            else:
                dep_ac50 = dep_50
        print(f"  Disorder depolarization ratio at W=0.50eV: depol(ZZ)/depol(AC) = {dep_zz50/dep_ac50:.1f}x")
        assert dep_zz50 / dep_ac50 > 2.5

        for tag, fut_v, base_triv in [("ZZ N=4", f_vz, azt0["Iy_sub"]), ("AC m=3", f_va, aat0["Iy_sub"])]:
            av = analyze_bi_flake(fut_v.result())
            print(f"  {tag} + 2 edge vacancies: dE={av['dE']:.4f}eV, dom_pk={av['w_pk']:.2f}w0, "
                  f"depol={av['depol']:.2f}, TI/Triv0={av['Iy_sub']/base_triv:.2e}x")
            assert av["Iy_sub"] / base_triv > 1e4

        am = analyze_bi_flake(f_mg.result())
        print(f"  ZZ N=4 + magnetic disorder (W_mag=0.20eV): dE={am['dE']:.4f}eV, dom_pk={am['w_pk']:.2f}w0, "
              f"depol={am['depol']:.4f} (vs clean {az0['depol']:.1e})")

        print("  Disordered ZZ ribbon supercell (Nx=8 [4.28nm], Ny=5 [2.32nm], E0=0.018 V/A):")
        _, I_tr0_sc, _, _ = f_sc_tr0.result()
        _, I_ti0, _, _ = f_sc_ti0.result()
        _, I_tm0, _, _ = f_sc_tm0.result()
        print(f"    W=0.00eV: TI logI_sub={np.log10(I_ti0):.2f} (TI/Triv0={I_ti0/I_tr0_sc:.1f}x) | "
              f"TrivMet(U=1.25) logI_sub={np.log10(I_tm0):.2f} (TI/TrivMet={I_ti0/I_tm0:.2f}x)")
        assert I_ti0 < I_tm0
        _, I_ti4, _, _ = f_sc_ti4.result()
        _, I_tm4, _, _ = f_sc_tm4.result()
        _, I_mg4, _, _ = f_sc_mg4.result()
        print(f"    W=0.40eV: TI(nonmag)={np.log10(I_ti4):.2f} | TrivMet={np.log10(I_tm4):.2f} (TI/TrivMet={I_ti4/I_tm4:.2f}x) | "
              f"TI(mag)={np.log10(I_mg4):.2f} (nonmag/mag={I_ti4/I_mg4:.2f}x)")
        assert I_ti4 < I_tm4 and I_mg4 > 0.5 * I_ti4
        print(f"  [Section 5 elapsed: {time.time()-t0:.1f}s]")

    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED (total runtime: {time.time()-t_all:.1f}s)")
    print("=" * 78)


if __name__ == "__main__":
    main()
