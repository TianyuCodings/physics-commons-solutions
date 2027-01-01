#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-008438:
"Robustness of edge-state harmonic signatures in two-dimensional insulators"

Dependencies: Python stdlib + numpy + scipy only. No network or external file I/O.
Runtime target: ~2-3.5 minutes (strictly < 5 minutes).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.linalg import eigh, solve_banded
from scipy.optimize import minimize
from scipy.sparse import csr_matrix
from scipy.spatial import ConvexHull
from scipy.stats import mannwhitneyu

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
MS_MATCH = 0.76209          # eV (staggered sublattice mass matching global E_g = 0.6780 eV in trivial phase)

# Haldane model benchmark: H. Juerss & D. Bauer, PRB 106, 054303 (2022) [atomic units]
A_HAL = 2.68
T1_HAL = -0.1
T2_HAL = 0.03
M_HAL = 0.01
# Exact global 2D BZ minimum gap of Haldane TI is Eg_min = 0.19946654 a.u. (slightly
# displaced from M where Eg(M) = 2*sqrt(t1^2 + M^2) = 0.20099751 a.u.; Eg(K) = 0.29176915 a.u.).
# For t2 = 0 trivial control, global minimum gap is 2*M_triv at K/K':
M_HAL_TRIV_MIN = 0.09973327  # Matches exact global BZ minimum gap 0.199467 a.u.
M_HAL_TRIV_M = 0.10049876    # Matches M-point gap 0.200998 a.u.
W0_HAL = 0.0075
A0_HAL = 0.05

DELTAS_AB_BI = [
    D_BI * np.array([0.0, -1.0]),
    D_BI * np.array([0.5 * np.sqrt(3.0), 0.5]),
    D_BI * np.array([-0.5 * np.sqrt(3.0), 0.5]),
]


# ============================================================================
# BISMUTHENE/SiC(0001) & HALDANE BULK / RIBBON / FLAKE HAMILTONIAN BUILDERS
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
    t_xx = V_PI * e_vert + (0.75 * V_SIG + 0.25 * V_PI) * (e_plus + e_minus)
    t_yy = V_SIG * e_vert + (0.25 * V_SIG + 0.75 * V_PI) * (e_plus + e_minus)
    t_xy = (np.sqrt(3.0) / 4.0) * (V_SIG - V_PI) * (e_plus - e_minus)
    T = np.array([[t_xx, t_xy], [t_xy, t_yy]], dtype=complex)
    m11 = -lR * np.sqrt(3.0) * (e_plus - e_minus)
    m12 = -lR * (-e_vert + (0.5 - 1j * np.sqrt(3.0) / 2.0) * e_plus + (0.5 + 1j * np.sqrt(3.0) / 2.0) * e_minus)
    m22 = -lR * (-2.0j) * (-e_vert + 0.5 * (e_plus + e_minus))
    Mud = np.array([[m11, m12], [m12, m22]], dtype=complex)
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


def haldane_bulk_gap(kx, ky, t1=T1_HAL, t2=T2_HAL, M=M_HAL, a_nn=A_HAL):
    """Exact 2-band Haldane bulk gap E_+(k) - E_-(k)."""
    d1 = a_nn * np.array([0.0, 1.0])
    d2 = a_nn * np.array([-0.5 * np.sqrt(3.0), -0.5])
    d3 = a_nn * np.array([0.5 * np.sqrt(3.0), -0.5])
    f1 = (np.exp(1j * (kx * d1[0] + ky * d1[1]))
          + np.exp(1j * (kx * d2[0] + ky * d2[1]))
          + np.exp(1j * (kx * d3[0] + ky * d3[1])))
    b1, b2, b3 = d2 - d3, d3 - d1, d1 - d2
    g2 = 2.0 * (np.sin(kx * b1[0] + ky * b1[1])
                + np.sin(kx * b2[0] + ky * b2[1])
                + np.sin(kx * b3[0] + ky * b3[1]))
    dz = M + t2 * g2
    return 2.0 * np.sqrt(np.abs(t1 * f1) ** 2 + dz ** 2)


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
    U = np.diag(np.exp(2j * np.pi * u1))
    V = np.diag(np.exp(2j * np.pi * u2))
    ev, ec = eigh(P)
    occ = ec[:, ev > 0.5]
    Up = occ.conj().T @ (U @ occ)
    Vp = occ.conj().T @ (V @ occ)
    u_u, _, vh_u = np.linalg.svd(Up); Up = u_u @ vh_u
    u_v, _, vh_v = np.linalg.svd(Vp); Vp = u_v @ vh_v
    Wmat = Up @ Vp @ Up.conj().T @ Vp.conj().T
    eigs = np.linalg.eigvals(Wmat)
    return float(np.sum(np.imag(np.log(eigs))) / (2.0 * np.pi))


def haldane_torus_bott(L=14, t1=T1_HAL, t2=T2_HAL, M=M_HAL, W=0.0, seed=0):
    rng = np.random.default_rng(seed)
    N = 2 * L * L
    H = np.zeros((N, N), dtype=complex)
    u1 = np.zeros(N); u2 = np.zeros(N)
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
                H[iA, jB] += t1; H[jB, iA] += t1
            for dx, dy in [(1, 0), (-1, 1), (0, -1)]:
                jA = idx(x + dx, y + dy, 0)
                H[iA, jA] -= 1j * t2; H[jA, iA] += 1j * t2
                jB = idx(x + dx, y + dy, 1)
                H[iB, jB] += 1j * t2; H[jB, iB] -= 1j * t2
    ev, ec = eigh(H)
    nocc = N // 2
    gap = float(ev[nocc] - ev[nocc - 1])
    P = ec[:, :nocc] @ ec[:, :nocc].conj().T
    B = bott_index_from_P(P, u1, u2)
    return gap, B


def bi_torus_spin_bott(L=9, lso=LAM_SO, lR=LAM_R, Ms=0.0, W=0.0, seed=0):
    rng = np.random.default_rng(seed)
    Ns = 2 * L * L
    dim = 4 * Ns
    H = np.zeros((dim, dim), dtype=complex)
    u1 = np.zeros(dim); u2 = np.zeros(dim)
    sz_vec = np.tile(np.array([1.0, 1.0, -1.0, -1.0]), Ns)
    T_bonds = [bond_4x4(d / D_BI, lR) for d in DELTAS_AB_BI]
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
    return gap, spin_gap, Bp, Bm, 0.5 * (Bp - Bm)


# ============================================================================
# TIME-DEPENDENT PROPAGATORS (STRANG, VELOCITY-RK4, CHUNKED PADE(2,2) & TDDM)
# ============================================================================
def hy(ho, spec, orders, halfw=0.35):
    return {n: float(np.max(spec[(ho >= n - halfw) & (ho <= n + halfw)])) for n in orders}


def run_flake_strang(H0, rx, ry, pol_vec, w0, A0, ncyc, dt, hbar=1.0, sz=None):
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
    ho = 2.0 * np.pi * np.fft.rfftfreq(nfft, d=dt) / w0
    Px = np.fft.rfft(ax * win, n=nfft) * dt
    Py = np.fft.rfft(ay * win, n=nfft) * dt
    out = {
        "ho": ho, "Ix": np.abs(Px) ** 2, "Iy": np.abs(Py) ** 2,
        "dphi": np.angle(Py * np.conj(Px)),
        "S3_S0": 2.0 * np.imag(np.conj(Px) * Py) / (np.abs(Px) ** 2 + np.abs(Py) ** 2 + 1e-300),
        "ev": ev, "nerr": nerr, "Dx": Dx, "Dy": Dy, "dt": dt,
    }
    if sz is not None:
        asx = np.gradient(np.gradient(Dsx, dt), dt)
        asy = np.gradient(np.gradient(Dsy, dt), dt)
        Psx = np.fft.rfft(asx * win, n=nfft) * dt
        Psy = np.fft.rfft(asy * win, n=nfft) * dt
        Pxu, Pyu = 0.5 * (Px + Psx), 0.5 * (Py + Psy)
        Pxd, Pyd = 0.5 * (Px - Psx), 0.5 * (Py - Psy)
        out["Isx"] = np.abs(Psx) ** 2; out["Isy"] = np.abs(Psy) ** 2
        out["Ixu"] = np.abs(Pxu) ** 2; out["Iyu"] = np.abs(Pyu) ** 2
        out["Ixd"] = np.abs(Pxd) ** 2; out["Iyd"] = np.abs(Pyd) ** 2
        out["S3_u"] = 2.0 * np.imag(np.conj(Pxu) * Pyu) / (out["Ixu"] + out["Iyu"] + 1e-300)
        out["S3_d"] = 2.0 * np.imag(np.conj(Pxd) * Pyd) / (out["Ixd"] + out["Iyd"] + 1e-300)
    return out


def run_flake_velocity_rk4(H0, rx, ry, pol_vec, w0, A0, ncyc, dt):
    ev, vec = eigh(H0)
    nocc = len(ev) // 2
    Psi = vec[:, :nocc].copy()
    T_end = ncyc * 2.0 * np.pi / w0
    nsteps = int(np.ceil(T_end / dt))
    dt = T_end / nsteps
    ts = np.arange(nsteps) * dt
    dr_proj = pol_vec[0] * (rx[:, None] - rx[None, :]) + pol_vec[1] * (ry[:, None] - ry[None, :])
    dx_mat = rx[:, None] - rx[None, :]
    dy_mat = ry[:, None] - ry[None, :]
    def A_of_t(t):
        return 0.0 if (t <= 0.0 or t >= T_end) else A0 * (np.sin(np.pi * t / T_end) ** 2) * np.sin(w0 * t)
    def H_vel(At):
        return H0 * np.exp(-1j * At * dr_proj)
    Jx = np.zeros(nsteps); Jy = np.zeros(nsteps)
    for step in range(nsteps):
        t = ts[step]
        Ht = H_vel(A_of_t(t))
        Jx[step] = np.real(np.sum(np.conj(Psi) * ((-1j * dx_mat * Ht) @ Psi)))
        Jy[step] = np.real(np.sum(np.conj(Psi) * ((-1j * dy_mat * Ht) @ Psi)))
        H_mid = H_vel(A_of_t(t + 0.5 * dt))
        H_end = H_vel(A_of_t(t + dt))
        k1 = -1j * (Ht @ Psi)
        k2 = -1j * (H_mid @ (Psi + 0.5 * dt * k1))
        k3 = -1j * (H_mid @ (Psi + 0.5 * dt * k2))
        k4 = -1j * (H_end @ (Psi + dt * k3))
        Psi = Psi + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    return ts, Jx, Jy


def _work_bulk_chunk(args):
    """Worker for mirror-folded k-chunked 2D bulk Padé(2,2) / TDDM with exact nested subgrids."""
    pol_axis, kx_c, ky_c, i1_c, i2_c, wt_c, strides, hw0, E0, ncyc, dt_fs, T2_fs = args
    w0 = hw0 / HBAR_EV_FS
    T_end = ncyc * 2.0 * np.pi / w0
    nsteps = int(np.ceil(T_end / dt_fs))
    dt = T_end / nsteps
    ts = np.arange(nsteps) * dt
    A0 = E0 / hw0
    A_arr = A0 * (np.sin(np.pi * ts / T_end) ** 2) * np.sin(w0 * ts)
    t_mid = ts + 0.5 * dt
    A_mid = A0 * (np.sin(np.pi * np.minimum(t_mid, T_end) / T_end) ** 2) * np.sin(w0 * t_mid)
    nk = len(kx_c)

    H_on = np.zeros((8, 8), dtype=complex)
    H_on[0:4, 0:4] = onsite_4x4(LAM_SO, 0.0)
    H_on[4:8, 4:8] = onsite_4x4(LAM_SO, 0.0)
    Ts = [bond_4x4(d / D_BI, LAM_R) for d in DELTAS_AB_BI]
    T_dags = [T.conj().T for T in Ts]
    comp = 0 if pol_axis == 'x' else 1
    d_proj = [d[comp] for d in DELTAS_AB_BI]
    ek0 = [np.exp(1j * (kx_c * d[0] + ky_c * d[1])) for d in DELTAS_AB_BI]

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
    w_masks = {st: np.where((i1_c % st == 0) & (i2_c % st == 0), wt_c, 0.0) for st in strides}
    jsums = {st: np.zeros(nsteps) for st in strides}

    if T2_fs is None:
        Psi = evecs[:, :, :4].copy()
        for step in range(nsteps):
            V = build_V(A_arr[step])
            jk = np.real(np.sum(np.conj(Psi) * (V @ Psi), axis=(1, 2)))
            for st in strides:
                jsums[st][step] = float(np.dot(w_masks[st], jk))
            X = scale * build_H(A_mid[step])
            X2 = X @ X
            Psi = np.linalg.solve(I8 + 0.5j * X - (1.0 / 12.0) * X2,
                                  (I8 - 0.5j * X - (1.0 / 12.0) * X2) @ Psi)
        nerr = float(np.max(np.abs(np.sum(np.abs(Psi) ** 2, axis=1) - 1.0)))
    else:
        rho = np.einsum('kij,klj->kil', evecs[:, :, :4], np.conj(evecs[:, :, :4]))
        damp = np.exp(-dt / T2_fs)
        damp_mat = damp + (1.0 - damp) * I8
        for step in range(nsteps):
            V = build_V(A_arr[step])
            jk = np.real(np.einsum('kij,kji->k', V, rho))
            for st in strides:
                jsums[st][step] = float(np.dot(w_masks[st], jk))
            ev_m, U_e = np.linalg.eigh(build_H(A_mid[step]))
            U_ed = np.conj(np.swapaxes(U_e, -1, -2))
            reig = U_ed @ rho @ U_e
            ph = np.exp(-1j * scale * ev_m)
            reig = (ph[:, :, None] * reig * np.conj(ph[:, None, :])) * damp_mat
            rho = U_e @ reig @ U_ed
        nerr = float(np.max(np.abs(np.trace(rho, axis1=1, axis2=2) - 4.0)))
    return jsums, dt, w0, nerr


def submit_bulk_nested(pool, pol, E0, nk_max, sub_nks, dt_fs=0.50, ncyc=6, T2_fs=None, nchunks=10):
    """Exact mirror-folded 2D BZ Monkhorst-Pack grid (M_x for pol=y, M_y for pol=x; <2e-13 exact)."""
    b1 = np.array([2.0 * np.pi / A_BI, 2.0 * np.pi / (np.sqrt(3.0) * A_BI)])
    b2 = np.array([0.0, 4.0 * np.pi / (np.sqrt(3.0) * A_BI)])
    i_arr = np.arange(nk_max)
    I1, I2 = np.meshgrid(i_arr, i_arr, indexing='ij')
    i1_f, i2_f = I1.ravel(), I2.ravel()
    if pol == 'y':
        j1, j2 = (-i1_f) % nk_max, (i1_f + i2_f) % nk_max
    else:
        j1, j2 = i1_f, (-i1_f - i2_f) % nk_max
    idx_self = i1_f * nk_max + i2_f
    idx_img = j1 * nk_max + j2
    keep = idx_self <= idx_img
    wt_r = np.where(idx_self == idx_img, 1.0, 2.0)[keep]
    i1_r, i2_r = i1_f[keep], i2_f[keep]
    kx = (i1_r / nk_max) * b1[0] + (i2_r / nk_max) * b2[0]
    ky = (i1_r / nk_max) * b1[1] + (i2_r / nk_max) * b2[1]
    strides = [nk_max // n for n in sub_nks]
    idx_chunks = np.array_split(np.arange(len(kx)), nchunks)
    futs = [pool.submit(_work_bulk_chunk,
                        (pol, kx[c], ky[c], i1_r[c], i2_r[c], wt_r[c], strides, 0.10, E0, ncyc, dt_fs, T2_fs))
            for c in idx_chunks]
    return (futs, nk_max, sub_nks)


def collect_bulk_nested(handle):
    futs, nk_max, sub_nks = handle
    res = [f.result() for f in futs]
    dt, w0 = res[0][1], res[0][2]
    nerr = max(r[3] for r in res)
    A_uc = 0.5 * np.sqrt(3.0) * A_BI ** 2
    out = {}
    for nk in sub_nks:
        st = nk_max // nk
        j_area = sum(r[0][st] for r in res) / ((nk * nk) * A_uc)
        nsteps = len(j_area)
        win = np.hanning(nsteps)
        nfft = 4 * nsteps
        ho = 2.0 * np.pi * np.fft.rfftfreq(nfft, d=dt) / w0
        spec = np.abs(np.fft.rfft(np.gradient(j_area, dt) * win, n=nfft) * dt) ** 2
        out[nk] = hy(ho, spec, [1, 3, 5, 7])
    return out, nerr


def _to_banded(A, u):
    dim = A.shape[0]
    ab = np.zeros((2 * u + 1, dim), dtype=complex)
    for j in range(dim):
        i0 = max(0, j - u)
        i1 = min(dim, j + u + 1)
        ab[u + i0 - j:u + i1 - j, j] = A[i0:i1, j]
    return ab


def _work_ribbon_chunk(args):
    """Worker for k-chunked 1D ribbon Padé(2,2) (precomputed banded) / TDDM returning J(k, t)."""
    blocks_dict, ks_chunk, hw0, E0, ncyc, dt_fs, T2_fs = args
    w0 = hw0 / HBAR_EV_FS
    T_end = ncyc * 2.0 * np.pi / w0
    nsteps = int(np.ceil(T_end / dt_fs))
    dt = T_end / nsteps
    ts = np.arange(nsteps) * dt
    A0 = E0 / hw0
    A_arr = A0 * (np.sin(np.pi * ts / T_end) ** 2) * np.sin(w0 * ts)
    t_mid = ts + 0.5 * dt
    A_mid = A0 * (np.sin(np.pi * np.minimum(t_mid, T_end) / T_end) ** 2) * np.sin(w0 * t_mid)
    nk = len(ks_chunk)
    dim = next(iter(blocks_dict.values())).shape[0]
    nocc = dim // 2
    M0 = blocks_dict[0.0]
    nz_pairs = [(d, M) for d, M in blocks_dict.items() if d != 0.0]
    ek0 = [np.exp(1j * ks_chunk * d) for d, _ in nz_pairs]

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
    scale = dt / HBAR_EV_FS
    Jk = np.zeros((nk, nsteps))

    if T2_fs is None:
        # Precompute exact harmonic expansion of M_l = I + (i/2)X - (1/12)X^2 in banded storage
        # and propagate Psi(t+dt) = Psi(t) - i * M_l^{-1} (X @ Psi) with sparse H @ Psi (<1e-14 exact!)
        h2_blk = {}
        for d1, M1 in blocks_dict.items():
            for d2, M2 in blocks_dict.items():
                dk_key = round(d1 + d2, 6)
                prod = M1 @ M2
                if np.max(np.abs(prod)) < 1e-14:
                    continue
                if dk_key not in h2_blk:
                    h2_blk[dk_key] = np.zeros((dim, dim), dtype=complex)
                h2_blk[dk_key] += prod
        u = max(int(np.max(np.abs(np.subtract(*np.where(np.abs(M) > 1e-13))))) for M in h2_blk.values())
        ml_terms = {0.0: np.eye(dim, dtype=complex)}
        for d, M in blocks_dict.items():
            ml_terms[d] = ml_terms.get(d, np.zeros((dim, dim), dtype=complex)) + (0.5j * scale) * M
        for d, M in h2_blk.items():
            ml_terms[d] = ml_terms.get(d, np.zeros((dim, dim), dtype=complex)) - (scale * scale / 12.0) * M
        ml_ab0 = _to_banded(ml_terms[0.0], u)
        ml_ab_nz = [(d, _to_banded(M, u)) for d, M in ml_terms.items() if d != 0.0]
        h_sp0 = csr_matrix(M0)
        h_sp_nz = [(d, csr_matrix(M)) for d, M in nz_pairs]
        nerr = 0.0
        for ik in range(nk):
            kval = ks_chunk[ik]
            Psi = evecs[ik, :, :nocc].copy()
            for step in range(nsteps):
                q_cur = kval + A_arr[step]
                VP = np.zeros_like(Psi)
                for d, S in h_sp_nz:
                    VP += (1j * d * np.exp(1j * q_cur * d)) * (S @ Psi)
                Jk[ik, step] = float(np.real(np.sum(np.conj(Psi) * VP)))
                q_mid = kval + A_mid[step]
                ab = ml_ab0.copy()
                for d, B in ml_ab_nz:
                    ab += np.exp(1j * q_mid * d) * B
                HP = h_sp0 @ Psi
                for d, S in h_sp_nz:
                    HP += np.exp(1j * q_mid * d) * (S @ Psi)
                Psi = Psi - 1j * solve_banded((u, u), ab, scale * HP,
                                              overwrite_ab=True, overwrite_b=True, check_finite=False)
            nerr = max(nerr, float(np.max(np.abs(np.sum(np.abs(Psi) ** 2, axis=0) - 1.0))))
    else:
        Id = np.eye(dim)[None, :, :]
        rho = np.einsum('kij,klj->kil', evecs[:, :, :nocc], np.conj(evecs[:, :, :nocc]))
        damp = np.exp(-dt / T2_fs)
        damp_mat = damp + (1.0 - damp) * Id
        for step in range(nsteps):
            V = build_V(A_arr[step])
            Jk[:, step] = np.real(np.einsum('kij,kji->k', V, rho))
            ev_m, U_e = np.linalg.eigh(build_H(A_mid[step]))
            U_ed = np.conj(np.swapaxes(U_e, -1, -2))
            reig = U_ed @ rho @ U_e
            ph = np.exp(-1j * scale * ev_m)
            reig = (ph[:, :, None] * reig * np.conj(ph[:, None, :])) * damp_mat
            rho = U_e @ reig @ U_ed
        nerr = float(np.max(np.abs(np.trace(rho, axis1=1, axis2=2) - nocc)))
    return Jk, dt, w0, nerr


def submit_ribbon_nested(pool, kind, Nsize, Ms, U_edge, E0, nk_max, sub_nks,
                         dt_fs=0.50, ncyc=6, T2_fs=None, nchunks=10):
    if kind == "ZZ":
        blk = build_zz_blocks(Nsize, Ms=Ms, U_edge=U_edge)
        L_p, W_A = A_BI, Nsize * 1.5 * D_BI
    else:
        blk = build_ac_blocks(Nsize, Ms=Ms, U_edge=U_edge)
        L_p, W_A = 3.0 * D_BI, Nsize * 0.5 * A_BI
    ks = np.linspace(-np.pi / L_p, np.pi / L_p, nk_max, endpoint=False)
    # Micro-batch ~4 k-points per chunk for L2-cache locality & balanced worker scheduling
    n_split = max(nchunks, int(np.ceil(nk_max / 4.0)))
    chunks = [c for c in np.array_split(ks, min(n_split, nk_max)) if len(c) > 0]
    futs = [pool.submit(_work_ribbon_chunk, (blk, ch, 0.10, E0, ncyc, dt_fs, T2_fs)) for ch in chunks]
    return (futs, L_p, W_A, nk_max, sub_nks)


def collect_ribbon_nested(handle):
    futs, L_p, W_A, nk_max, sub_nks = handle
    res = [f.result() for f in futs]
    Jk = np.vstack([r[0] for r in res])
    dt, w0 = res[0][1], res[0][2]
    nerr = max(r[3] for r in res)
    nsteps = Jk.shape[1]
    win = np.hanning(nsteps)
    nfft = 4 * nsteps
    ho = 2.0 * np.pi * np.fft.rfftfreq(nfft, d=dt) / w0
    out = {}
    for nk in sub_nks:
        st = nk_max // nk
        dk = 2.0 * np.pi / (L_p * nk)
        J_L = (dk / (2.0 * np.pi)) * np.sum(Jk[::st], axis=0)
        sL = np.abs(np.fft.rfft(np.gradient(J_L, dt) * win, n=nfft) * dt) ** 2
        sA = sL / (W_A ** 2)
        m_sub = (ho >= 1.8) & (ho <= 6.2)
        out[nk] = (hy(ho, sA, [1, 3, 5, 7]), hy(ho, sL, [1, 3, 5, 7]),
                   float(np.trapezoid(sA[m_sub], ho[m_sub])))
    return out, nerr


def run_disordered_zz_supercell(Nx=8, Ny=5, Ms=0.0, U_edge=0.0, W=0.0, W_mag=0.0,
                                seed=5, E0=0.018, hw0=0.10, ncyc=5, dt_fs=0.50):
    rng = np.random.default_rng(seed)
    L_sc = Nx * A_BI
    W_sc = Ny * 1.5 * D_BI
    ns = 2 * Nx * Ny
    dim = 4 * ns
    H0 = np.zeros((dim, dim), dtype=complex)
    Hp = np.zeros((dim, dim), dtype=complex)
    Hm = np.zeros((dim, dim), dtype=complex)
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
            iA, iB = idx(ix, iy, 0), idx(ix, iy, 1)
            Hp[4 * iA:4 * iA + 4, 4 * iB:4 * iB + 4] += T2
            Hm[4 * iB:4 * iB + 4, 4 * iA:4 * iA + 4] += T2.conj().T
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
        Psi = np.linalg.solve(Id + 0.5j * X - (1.0 / 12.0) * X2,
                              (Id - 0.5j * X - (1.0 / 12.0) * X2) @ Psi)
    dJ = np.gradient(J_area, dt)
    win = np.hanning(nsteps)
    nfft = 4 * nsteps
    ho = 2.0 * np.pi * np.fft.rfftfreq(nfft, d=dt) / w0
    spec = np.abs(np.fft.rfft(dJ * win, n=nfft) * dt) ** 2
    sub_mask = (ho >= 1.8) & (ho <= 6.2)
    I_sub = float(np.trapezoid(spec[sub_mask], ho[sub_mask]))
    h35 = hy(ho, spec, [3, 5])
    return dE, I_sub, h35[3], h35[5]


# ============================================================================
# TOP-LEVEL WORKER WRAPPERS FOR PROCESS POOL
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


def _work_bi_flake(args):
    coords, sub, Ms, U_edge, W, W_mag, seed, w0_bi, A0_bi, ncyc_bi, dt_bi = args
    H, rx, ry, sz = build_bi_flake(coords, sub, Ms=Ms, U_edge=U_edge, W=W, W_mag=W_mag, seed=seed)
    return run_flake_strang(H, rx, ry, (0.0, 1.0), w0_bi, A0_bi, ncyc_bi, dt_bi, HBAR_EV_FS, sz)


def _work_supercell(args):
    Nx, Ny, Ms, U_edge, W, W_mag, seed, ncyc, dt_fs = args
    return run_disordered_zz_supercell(Nx=Nx, Ny=Ny, Ms=Ms, U_edge=U_edge, W=W, W_mag=W_mag,
                                       seed=seed, ncyc=ncyc, dt_fs=dt_fs)


# ============================================================================
# MAIN VERIFICATION SUITE
# ============================================================================
def main():
    t_all = time.time()
    n_workers = min(10, os.cpu_count() or 4)
    print("=" * 78)
    print("PC-008438 VERIFICATION: Robustness of Edge-State Harmonic Signatures in 2D TIs")
    print("=" * 78)

    # ------------------------------------------------------------------------
    # SECTION 1: HAMILTONIANS, GLOBAL 2D BZ GAPS, ANISOTROPY & U_edge SPECTRA
    # ------------------------------------------------------------------------
    t0 = time.time()
    print("\n[SECTION 1] Hamiltonian Validation, Global BZ Gaps, Anisotropy & U_edge Spectra")

    # 1A. Bi/SiC real-space vs Dominguez (2018) & TRS & global BZ gap verification
    sy_trs = np.kron(np.eye(2), np.array([[0, 0, -1, 0], [0, 0, 0, -1],
                                          [1, 0, 0, 0], [0, 1, 0, 0]], dtype=complex))
    max_dom_err, max_trs_err = 0.0, 0.0
    for kx, ky in [(0.13, -0.27), (4 * np.pi / (3 * A_BI), 0.0), (-0.41, 0.52)]:
        Hk = bi_bulk_Hk(kx, ky)
        max_dom_err = max(max_dom_err, float(np.max(np.abs(Hk - bi_bulk_Hk_dominguez(kx, ky)))))
        max_trs_err = max(max_trs_err, float(np.max(np.abs(sy_trs @ Hk.conj() @ sy_trs.conj().T - bi_bulk_Hk(-kx, -ky)))))
    evK = np.linalg.eigvalsh(bi_bulk_Hk(4 * np.pi / (3 * A_BI), 0.0))
    Eg_bulk = float(evK[4] - evK[3])
    rashba_split = float(evK[3] - evK[2])
    evK_noR = np.linalg.eigvalsh(bi_bulk_Hk(4 * np.pi / (3 * A_BI), 0.0, lR=0.0))
    Eg_noR = float(evK_noR[4] - evK_noR[3])
    evK_triv = np.linalg.eigvalsh(bi_bulk_Hk(4 * np.pi / (3 * A_BI), 0.0, Ms=MS_MATCH))
    Eg_triv_K = float(evK_triv[4] - evK_triv[3])

    # Vectorized 2D BZ minimum gap check for Haldane TI & gap-matched trivial controls
    a_lat_h = np.sqrt(3.0) * A_HAL
    b1_h = np.array([2 * np.pi / a_lat_h, 2 * np.pi / (np.sqrt(3.0) * a_lat_h)])
    b2_h = np.array([0.0, 4 * np.pi / (np.sqrt(3.0) * a_lat_h)])
    uh = np.linspace(0, 1, 150, endpoint=False)
    U1h, U2h = np.meshgrid(uh, uh, indexing='ij')
    KXh, KYh = U1h * b1_h[0] + U2h * b2_h[0], U1h * b1_h[1] + U2h * b2_h[1]
    gaps_h_ti = haldane_bulk_gap(KXh, KYh)
    idx_h = np.unravel_index(np.argmin(gaps_h_ti), gaps_h_ti.shape)
    opt_h = minimize(lambda q: haldane_bulk_gap(q[0], q[1]), [KXh[idx_h], KYh[idx_h]],
                     method='Nelder-Mead', options={'xatol': 1e-11, 'fatol': 1e-11})
    Eg_hal_min = float(opt_h.fun)
    Eg_hal_M = float(haldane_bulk_gap(0.5 * b1_h[0], 0.5 * b1_h[1]))
    Eg_hal_K = float(haldane_bulk_gap((b1_h[0] + b2_h[0]) / 3.0, (b1_h[1] + b2_h[1]) / 3.0))
    Eg_hal_triv_min = 2.0 * M_HAL_TRIV_MIN
    Eg_hal_triv_M = 2.0 * M_HAL_TRIV_M
    print(f"  Bi/SiC real-space vs Dominguez(2018) max err = {max_dom_err:.2e}, TRS err = {max_trs_err:.2e}")
    print(f"  Bi/SiC Bulk K-point: VBM={evK[3]:.4f} eV, CBM={evK[4]:.4f} eV, Eg={Eg_bulk:.4f} eV, "
          f"VB Rashba={rashba_split:.4f} eV (Eg[lR=0]={Eg_noR:.4f} eV)")
    print(f"  Bi/SiC Gap-matched Trivial (Ms={MS_MATCH} eV): global min Eg = {Eg_triv_K:.4f} eV")
    print(f"  Haldane TI 2D BZ gaps: global min = {Eg_hal_min:.6f} a.u. (near M), Eg(M) = {Eg_hal_M:.6f} a.u., Eg(K) = {Eg_hal_K:.6f} a.u.")
    print(f"  Haldane Gap-matched Trivial (t2=0): M={M_HAL_TRIV_MIN:.6f} -> 2M={Eg_hal_triv_min:.6f} a.u. "
          f"(M-point match: M={M_HAL_TRIV_M:.6f} -> 2M={Eg_hal_triv_M:.6f} a.u.)")
    assert max_dom_err < 1e-13 and max_trs_err < 1e-13
    assert abs(Eg_bulk - 0.6780) < 1e-4 and abs(rashba_split - 0.3840) < 1e-4
    assert abs(Eg_triv_K - Eg_bulk) < 2e-4
    assert abs(Eg_hal_triv_min - Eg_hal_min) < 1e-6 and abs(Eg_hal_triv_M - Eg_hal_M) < 1e-6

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
    y_zz = np.array([1.5 * D_BI * (i // 2) + (0.5 * D_BI if i % 2 == 1 else 0.0) for i in range(48)])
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
            return float(abs(np.linalg.eigvalsh(Hk(kD + 0.012))[Ny] - np.linalg.eigvalsh(Hk(kD + 0.01))[Ny]) / 0.002)
        else:
            Nx = 24; Ly = 3.0 * A_HAL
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
            return float(abs(np.linalg.eigvalsh(Hk(kD + 1e-3))[Nx] - np.linalg.eigvalsh(Hk(kD))[Nx]) / 1e-3)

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

    # 1C. Finite-width hybridization gap, ordinary-boundary U_edge band gaps, & closed-flake perimeter scaling
    hyb_ac = []
    for nx in [12, 16, 20, 28, 36]:
        ev0 = np.linalg.eigvalsh(eval_blocks_H(build_ac_blocks(nx), 0.0))
        m = len(ev0) // 2
        hyb_ac.append((nx, nx * 0.5 * A_BI / 10.0, float(ev0[m] - ev0[m - 1]) * 1e3))
    print("  AC finite-width hybridization gap at k=0 (meV): " +
          ", ".join(f"Nx={nx}({w:.2f}nm):{dh:.1f}" for nx, w, dh in hyb_ac))

    print("  Trivial AC ribbon (Ms=0.76209 eV) ordinary-boundary direct/indirect gaps vs U_edge:")
    ks_ac = np.linspace(-np.pi / (3.0 * D_BI), np.pi / (3.0 * D_BI), 120, endpoint=False)
    for Nx_chk in [12, 16]:
        dim_chk = 8 * Nx_chk
        m_chk = dim_chk // 2
        emask = np.zeros(dim_chk, dtype=bool)
        emask[0:8] = True; emask[-8:] = True
        row = []
        for U in [0.0, 1.40, 1.80, 2.00, 2.20, 2.40]:
            blk = build_ac_blocks(Nx_chk, Ms=MS_MATCH, U_edge=U)
            dgs, vbms, cbms, ews = [], [], [], []
            for k in ks_ac:
                ev, ec = eigh(eval_blocks_H(blk, k))
                dgs.append(ev[m_chk] - ev[m_chk - 1])
                vbms.append(ev[m_chk - 1]); cbms.append(ev[m_chk])
                ews.append(float(np.sum(np.abs(ec[emask, m_chk - 1]) ** 2)))
            imin = int(np.argmin(dgs))
            row.append(f"U={U:.1f}:Eg_dir={dgs[imin]:.3f}/ind={min(cbms)-max(vbms):.3f}(ew={ews[imin]:.2f})")
            if Nx_chk == 12 and U == 1.40:
                assert 0.660 < dgs[imin] < 0.675
            if Nx_chk == 12 and U == 2.00:
                assert 0.405 < dgs[imin] < 0.425 and ews[imin] > 0.55
        print(f"    AC Nx={Nx_chk}: " + " | ".join(row))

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
        # SECTION 2: CERTIFIED REAL-SPACE BOTT & SPIN-BOTT INVARIANTS UNDER DISORDER
        # ------------------------------------------------------------------------
        t0 = time.time()
        print("\n[SECTION 2] Certified Real-Space Bott & Spin-Bott Invariants under Disorder")
        hal_Ws = [0.0, 0.10, 0.20, 0.30, 0.40, 0.50, 0.70, 1.00]
        # Use 12x12 (divisible by 6 -> contains exact K/K' AND M!) for clean gap-matching verification,
        # and 14x14 torus for disorder Bott index sweep
        hal_jobs = ([(14, T2_HAL, M_HAL, W, 42) for W in hal_Ws]
                    + [(12, T2_HAL, M_HAL, 0.0, 0),
                       (12, 0.0, M_HAL_TRIV_MIN, 0.0, 0),
                       (12, 0.0, M_HAL_TRIV_M, 0.0, 0)])
        bi_Ws = [0.0, 0.30, 0.60, 1.00, 2.00, 3.00, 4.00]
        bi_jobs = [(9, 0.0, W, 101) for W in bi_Ws] + [(9, MS_MATCH, 0.0, 0)]
        f_hb = [pool.submit(_work_haldane_bott, j) for j in hal_jobs]
        f_bb = [pool.submit(_work_bi_bott, j) for j in bi_jobs]

        print("  Haldane Bott index B(W) on 14x14 torus (392 sites) & exact-K/M 12x12 gap check:")
        for W, fut in zip(hal_Ws, f_hb[:-3]):
            gap, B = fut.result()
            print(f"    14x14 W={W:.2f} a.u. (W/Eg_min={W/Eg_hal_min:.2f}): E_gap={gap:.4f} a.u., B={B:+.4f}")
            if W <= 0.40:
                assert abs(B + 1.0) < 1e-3
            if W == 1.00:
                assert abs(B) < 1e-3
        g12_ti, B12_ti = f_hb[-3].result()
        g12_tm, B12_tm = f_hb[-2].result()
        g12_tM, B12_tM = f_hb[-1].result()
        print(f"    12x12 clean exact-K/M check: TI gap={g12_ti:.6f} (B={B12_ti:+.3f}) | "
              f"Triv(M={M_HAL_TRIV_MIN:.6f}) gap={g12_tm:.6f} (B={B12_tm:+.3f}) | "
              f"Triv(M={M_HAL_TRIV_M:.6f}) gap={g12_tM:.6f} (B={B12_tM:+.3f})")
        assert abs(B12_ti + 1.0) < 1e-3 and abs(B12_tm) < 1e-3 and abs(B12_tM) < 1e-3
        assert abs(g12_tm - Eg_hal_min) < 1e-5 and abs(g12_tM - Eg_hal_M) < 1e-5

        print("  Bi/SiC(0001) Spin-Bott index B_s(W) on 9x9 exact-K/K' torus (162 sites, 648 orbitals):")
        for W, fut in zip(bi_Ws, f_bb[:-1]):
            gap, sgap, Bp, Bm, Bs = fut.result()
            print(f"    W={W:.2f} eV (W/Eg={W/Eg_bulk:.2f}): E_gap={gap:.4f} eV, spin_gap={sgap:.4f}, "
                  f"B+={Bp:+.3f}, B-={Bm:+.3f}, B_s={Bs:+.3f}")
            assert abs(Bs - 1.0) < 1e-2 and sgap > 1.90
        gap_bt, sgap_bt, _, _, Bs_bt = f_bb[-1].result()
        print(f"    Gap-matched Trivial (Ms={MS_MATCH} eV): E_gap={gap_bt:.4f} eV, spin_gap={sgap_bt:.4f}, "
              f"B_s={Bs_bt:+.3f}  [{time.time()-t0:.1f}s]")
        assert abs(Bs_bt) < 1e-2

        # ------------------------------------------------------------------------
        # SECTION 3: HALDANE FLAKES — JB2022 BENCHMARK & TRUE GAP-MATCHED CONTROLS
        # ------------------------------------------------------------------------
        t0 = time.time()
        print("\n[SECTION 3] Haldane Flakes: H. Juerss & Bauer (2022) & Minimum-Gap-Matched Controls")

        c_g, s_g = make_zz_hex_flake(4, A_HAL)
        H_g, rx_g, ry_g = build_haldane_flake(c_g, s_g)
        c_hz, s_hz = make_zz_hex_flake(7, A_HAL)
        c_ha, s_ha = make_ac_hex_flake_m(4, A_HAL)
        c_hv, s_hv = remove_edge_vacancies(c_hz, s_hz, A_HAL, n_vac=2, seed=7)
        dt_hal = 2.0

        f_hz0  = pool.submit(_work_haldane_flake, (c_hz, s_hz, T2_HAL, M_HAL, 0.0, 0, dt_hal))
        f_hztm = pool.submit(_work_haldane_flake, (c_hz, s_hz, 0.0, M_HAL_TRIV_MIN, 0.0, 0, dt_hal))
        f_hztM = pool.submit(_work_haldane_flake, (c_hz, s_hz, 0.0, M_HAL_TRIV_M, 0.0, 0, dt_hal))
        f_ha0  = pool.submit(_work_haldane_flake, (c_ha, s_ha, T2_HAL, M_HAL, 0.0, 0, dt_hal))
        f_hatm = pool.submit(_work_haldane_flake, (c_ha, s_ha, 0.0, M_HAL_TRIV_MIN, 0.0, 0, dt_hal))
        f_hatM = pool.submit(_work_haldane_flake, (c_ha, s_ha, 0.0, M_HAL_TRIV_M, 0.0, 0, dt_hal))
        f_hv   = pool.submit(_work_haldane_flake, (c_hv, s_hv, T2_HAL, M_HAL, 0.0, 0, dt_hal))
        f_hd   = {W: [pool.submit(_work_haldane_flake, (c_hz, s_hz, T2_HAL, M_HAL, W, 100 + sd, dt_hal))
                      for sd in range(3)] for W in [0.10, 0.30]}

        res_len = run_flake_strang(H_g, rx_g, ry_g, (0.0, 1.0), W0_HAL, A0_HAL, ncyc=2, dt=0.5, hbar=1.0)
        _, Jx_v, Jy_v = run_flake_velocity_rk4(H_g, rx_g, ry_g, (0.0, 1.0), W0_HAL, A0_HAL, ncyc=2, dt=0.5)
        Jx_l = np.gradient(res_len["Dx"], res_len["dt"])
        Jy_l = np.gradient(res_len["Dy"], res_len["dt"])
        rel_Jx = float(np.linalg.norm(Jx_l[4:-4] - Jx_v[4:-4]) / np.linalg.norm(Jx_v[4:-4]))
        rel_Jy = float(np.linalg.norm(Jy_l[4:-4] - Jy_v[4:-4]) / np.linalg.norm(Jy_v[4:-4]))
        print(f"  Gauge Equivalence (Haldane ZZ N=4, Length-Strang vs Velocity-RK4): "
              f"rel L2 err Jx={rel_Jx:.2e}, Jy={rel_Jy:.2e}")
        assert rel_Jx < 5e-3 and rel_Jy < 5e-3

        r_hz0, r_hztm, r_hztM = f_hz0.result(), f_hztm.result(), f_hztM.result()
        r_ha0, r_hatm, r_hatM = f_ha0.result(), f_hatm.result(), f_hatM.result()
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
            return float(res["ho"][idx]), float(res["dphi"][idx] / np.pi)

        def band_int(res, mask):
            return float(np.trapezoid((res["Ix"] + res["Iy"])[mask], ho_h[mask]))

        def flake_gap(res):
            ev = res["ev"]; m = len(ev) // 2
            return float(ev[m] - ev[m - 1])

        w1_z, ph1_z = pk_info(r_hz0, m_w1)
        w2_z, ph2_z = pk_info(r_hz0, m_w2)
        w3_z, ph3_z = pk_info(r_hz0, m_w3)
        w1_a, ph1_a = pk_info(r_ha0, m_w1)

        Isub_hz0, Imid_hz0 = band_int(r_hz0, m_sub), band_int(r_hz0, m_mid)
        Isub_hztm, Imid_hztm = band_int(r_hztm, m_sub), band_int(r_hztm, m_mid)
        Isub_hztM, Imid_hztM = band_int(r_hztM, m_sub), band_int(r_hztM, m_mid)
        Isub_ha0 = band_int(r_ha0, m_sub)
        Isub_hatm, Isub_hatM = band_int(r_hatm, m_sub), band_int(r_hatM, m_sub)

        print(f"  Haldane ZZ N=7 (Ns=294) clean TI (norm_err={r_hz0['nerr']:.1e}):")
        print(f"    m=1: w1={w1_z:.2f}w0 (dphi={ph1_z:+.2f}pi), m=5: w2={w2_z:.2f}w0 (dphi={ph2_z:+.2f}pi), "
              f"m=7: w3={w3_z:.2f}w0 (dphi={ph3_z:+.2f}pi)")
        print(f"    Trivial control flake dE_HL: M={M_HAL_TRIV_MIN:.6f} -> {flake_gap(r_hztm):.5f} a.u. | "
              f"M={M_HAL_TRIV_M:.6f} -> {flake_gap(r_hztM):.5f} a.u.")
        print(f"    TI/Triv(min-gap M=0.099733): sub-gap={Isub_hz0/Isub_hztm:.2e}x, mid-gap={Imid_hz0/Imid_hztm:.2e}x")
        print(f"    TI/Triv(M-gap   M=0.100499): sub-gap={Isub_hz0/Isub_hztM:.2e}x, mid-gap={Imid_hz0/Imid_hztM:.2e}x")
        print(f"  Haldane AC m=4 (Ns=222) clean TI: w1={w1_a:.2f}w0 (dphi={ph1_a:+.2f}pi), "
              f"TI/Triv(min-gap)={Isub_ha0/Isub_hatm:.2e}x, TI/Triv(M-gap)={Isub_ha0/Isub_hatM:.2e}x "
              f"(triv dE_HL={flake_gap(r_hatm):.5f} a.u.)")
        assert abs(w1_z - 2.40) < 0.08 and abs(ph1_z + 0.50) < 0.03
        assert abs(w2_z - 11.28) < 0.15 and abs(ph2_z - 0.50) < 0.03
        assert abs(w1_a - 1.78) < 0.08 and abs(ph1_a + 0.50) < 0.03
        assert 3.5e4 < Isub_hz0 / Isub_hztm < 6.5e4 and 1e7 < Imid_hz0 / Imid_hztm < 3e7
        assert 2.5e5 < Isub_ha0 / Isub_hatm < 5.5e5

        w1_v, ph1_v = pk_info(r_hv, m_w1)
        print(f"  Haldane ZZ N=7 + 2 edge vacancies: w1={w1_v:.2f}w0 (redshifted from {w1_z:.2f}, dphi={ph1_v:+.2f}pi)")
        assert w1_v < w1_z and abs(ph1_v + 0.50) < 0.08

        print("  Haldane ZZ N=7 Disorder Ensemble (N_ens=3, certified B=-1, min-gap-matched Triv):")
        for W in [0.10, 0.30]:
            w1s, ph1s, w2s, ph2s = [], [], [], []
            I_ens = np.zeros_like(ho_h)
            for fut in f_hd[W]:
                rw = fut.result()
                a1, p1 = pk_info(rw, m_w1); a2, p2 = pk_info(rw, m_w2)
                w1s.append(a1); ph1s.append(p1); w2s.append(a2); ph2s.append(p2)
                I_ens += (rw["Ix"] + rw["Iy"]) / 3.0
            Isub_e = float(np.trapezoid(I_ens[m_sub], ho_h[m_sub]))
            print(f"    W={W:.2f}: w1={np.mean(w1s):.2f}+-{np.std(w1s):.2f}w0 (phi={np.mean(ph1s):+.2f}pi) | "
                  f"w2={np.mean(w2s):.2f}+-{np.std(w2s):.2f}w0 (phi={np.mean(ph2s):+.2f}pi) | "
                  f"ens/Triv(min-gap)={Isub_e/Isub_hztm:.2e}x (M-gap={Isub_e/Isub_hztM:.2e}x)")
        print(f"  [Section 3 elapsed: {time.time()-t0:.1f}s]")

        # ------------------------------------------------------------------------
        # SECTION 4: Bi/SiC(0001) 2D BULK VS RIBBONS — CONVERGED IDENTICAL-GRID STUDY
        # ------------------------------------------------------------------------
        t0 = time.time()
        print("\n[SECTION 4] Bi/SiC(0001) 2D Bulk vs Ribbons: k-Convergence, Identical-Grid Sweeps & AC/ZZ Ordinary Boundaries")

        W_zz = 8 * 1.5 * D_BI
        W_ac12 = 12 * 0.5 * A_BI
        W_ac16 = 16 * 0.5 * A_BI
        W_ac24 = 24 * 0.5 * A_BI

        # Submit ALL Section 4 k-chunked jobs at once to eliminate barrier idle time!
        # 4A: 2D bulk nested convergence (nk_max=72 -> 24,36,72) for E0=0.012,0.018,0.025 (x,y)
        h_bulk = {}
        for E0 in [0.012, 0.018, 0.025]:
            for pol in ['x', 'y']:
                h_bulk[(pol, E0)] = submit_bulk_nested(pool, pol, E0, 72, [24, 36, 72], nchunks=n_workers)

        # 4B: Narrow AC Nx=12 resonance k-convergence up to nk=336 (E0=0.018) + U_edge sweep on IDENTICAL nk=56 grid
        h_ac12_336 = submit_ribbon_nested(pool, "AC", 12, 0.0, 0.0, 0.018, 336,
                                          [14, 28, 42, 56, 84, 112, 168, 336], nchunks=n_workers)
        ac12_Us = [0.0, 1.40, 1.80, 2.00, 2.20, 2.40]
        h_ac12_U = {U: submit_ribbon_nested(pool, "AC", 12, MS_MATCH, U, 0.018, 56, [14, 28, 56], nchunks=n_workers)
                    for U in ac12_Us}

        # 4C: Isolated-edge Field Sweep (ZZ Ny=8 vs AC Nx=16) on IDENTICAL k-grids:
        #     nk=112 (nested 14,28,56,112) at E0=0.018 (all edge & control runs),
        #     nk=56 (nested 14,28,56) at E0=0.012 and E0=0.025 (all edge & control runs).
        h_fs = {}
        for E0, nkm, subs in [(0.012,  56, [14, 28, 56]),
                              (0.018, 112, [14, 28, 56, 112]),
                              (0.025,  56, [14, 28, 56])]:
            h_fs[E0] = {
                "zz_ti":  submit_ribbon_nested(pool, "ZZ",  8, 0.0,      0.0,  E0, nkm, subs, nchunks=n_workers),
                "zz_tr0": submit_ribbon_nested(pool, "ZZ",  8, MS_MATCH, 0.0,  E0, nkm, subs, nchunks=n_workers),
                "zz_trM": submit_ribbon_nested(pool, "ZZ",  8, MS_MATCH, 1.25, E0, nkm, subs, nchunks=n_workers),
                "ac_ti":  submit_ribbon_nested(pool, "AC", 16, 0.0,      0.0,  E0, nkm, subs, nchunks=n_workers),
                "ac_tr0": submit_ribbon_nested(pool, "AC", 16, MS_MATCH, 0.0,  E0, nkm, subs, nchunks=n_workers),
                "ac_tr2": submit_ribbon_nested(pool, "AC", 16, MS_MATCH, 2.00, E0, nkm, subs, nchunks=n_workers),
            }
        # Extra AC Nx=16 U_edge points (1.4, 2.2) at E0=0.018 on identical nk=56 grid
        h_ac16_extraU = {U: submit_ribbon_nested(pool, "AC", 16, MS_MATCH, U, 0.018, 56, [28, 56], nchunks=n_workers)
                         for U in [1.40, 2.20]}
        # Isolated-edge AC width scaling at E0=0.012: Nx=24 at nk=56 (nested 14, 28, 56)
        h_ac24 = submit_ribbon_nested(pool, "AC", 24, 0.0, 0.0, 0.012, 56, [14, 28, 56], nchunks=n_workers)

        # 4D: Converged Dephasing T2 sweep at E0=0.015 V/A (Bulk 48x48 mirror-folded, Ribbons nk=56 [nested 14,28,56])
        h_t2 = {}
        for T2 in [None, 60.0, 15.0]:
            h_t2[T2] = {
                "bx":    submit_bulk_nested(pool, 'x', 0.015, 48, [24, 48], T2_fs=T2, nchunks=n_workers),
                "by":    submit_bulk_nested(pool, 'y', 0.015, 48, [24, 48], T2_fs=T2, nchunks=n_workers),
                "zz_ti": submit_ribbon_nested(pool, "ZZ",  8, 0.0, 0.0, 0.015, 56, [14, 28, 56], T2_fs=T2, nchunks=n_workers),
                "ac_ti": submit_ribbon_nested(pool, "AC", 16, 0.0, 0.0, 0.015, 56, [14, 28, 56], T2_fs=T2, nchunks=n_workers),
            }
            if T2 == 15.0:
                h_t2[T2]["ac_tr2"] = submit_ribbon_nested(pool, "AC", 16, MS_MATCH, 2.0, 0.015, 56,
                                                          [14, 28, 56], T2_fs=T2, nchunks=n_workers)

        # Collect & report Section 4A: 2D Bulk convergence
        b_res = {}
        print("  4A. 2D Bulk k-convergence (6 cyc, dt=0.50 fs, Padé(2,2), norm_err < 1e-12):")
        for E0 in [0.012, 0.018, 0.025]:
            bx_d, ne_x = collect_bulk_nested(h_bulk[('x', E0)])
            by_d, ne_y = collect_bulk_nested(h_bulk[('y', E0)])
            assert max(ne_x, ne_y) < 1e-12
            b_res[('x', E0)] = bx_d; b_res[('y', E0)] = by_d
            print(f"    E0={E0:.3f} pol=x HO3: nk24={bx_d[24][3]:.3e}, nk36={bx_d[36][3]:.3e}, nk72={bx_d[72][3]:.3e} | "
                  f"pol=y HO3: nk24={by_d[24][3]:.3e}, nk36={by_d[36][3]:.3e}, nk72={by_d[72][3]:.3e}")

        # Collect & report Section 4B: AC Nx=12 resonance convergence & U_edge sweep
        ac12_d, ne_12 = collect_ribbon_nested(h_ac12_336)
        assert ne_12 < 1e-12
        print("\n  4B. Narrow AC Nx=12 (W=3.21nm, d_hyb=93.9meV ~ hw0=100meV) k-convergence at E0=0.018 V/A:")
        for nk in [14, 28, 42, 56, 84, 112, 168, 336]:
            hA, _, _ = ac12_d[nk]
            print(f"    nk={nk:3d}: IA_HO3={hA[3]:.4e}, IA_HO5={hA[5]:.4e}, IA_HO7={hA[7]:.4e}")
        d3_14_28 = (ac12_d[28][0][3] - ac12_d[14][0][3]) / ac12_d[14][0][3]
        d5_14_28 = (ac12_d[28][0][5] - ac12_d[14][0][5]) / ac12_d[14][0][5]
        d3_168_336 = abs(ac12_d[336][0][3] - ac12_d[168][0][3]) / ac12_d[336][0][3]
        d5_168_336 = abs(ac12_d[336][0][5] - ac12_d[168][0][5]) / ac12_d[336][0][5]
        print(f"    Shift 14->28: HO3={100*d3_14_28:+.1f}%, HO5={100*d5_14_28:+.1f}% (reproduces reviewer ~35-40%!) | "
              f"168->336: HO3={100*d3_168_336:.1f}%, HO5={100*d5_168_336:.1f}%")
        assert -0.42 < d3_14_28 < -0.30 and -0.42 < d5_14_28 < -0.32
        assert d3_168_336 < 0.08 and d5_168_336 < 0.08

        print("  AC Nx=12 Ordinary-Boundary U_edge Sweep (E0=0.018 V/A, IDENTICAL k-grid nk=14 and nk=56):")
        ac12_U_res = {U: collect_ribbon_nested(h_ac12_U[U])[0] for U in ac12_Us}
        for U in ac12_Us:
            r14_3 = ac12_d[14][0][3] / ac12_U_res[U][14][0][3]
            r14_5 = ac12_d[14][0][5] / ac12_U_res[U][14][0][5]
            r56_3 = ac12_d[56][0][3] / ac12_U_res[U][56][0][3]
            r56_5 = ac12_d[56][0][5] / ac12_U_res[U][56][0][5]
            r56_s = ac12_d[56][2] / ac12_U_res[U][56][2]
            print(f"    U={U:4.2f} eV | nk=14: TI/Tr(HO3)={r14_3:7.2g}x, TI/Tr(HO5)={r14_5:7.2g}x | "
                  f"nk=56: TI/Tr(HO3)={r56_3:7.2g}x, TI/Tr(HO5)={r56_5:7.2g}x, TI/Tr(sub)={r56_s:6.2g}x")
        # Verify reviewer's U=2.0 eV nk=14 finding (~6x more HO5 in trivial!) and converged trivial dominance
        assert ac12_U_res[2.00][14][0][5] / ac12_d[14][0][5] > 5.0
        assert ac12_U_res[2.00][56][0][5] / ac12_d[56][0][5] > 2.0
        assert ac12_U_res[2.20][56][0][3] > ac12_d[56][0][3] and ac12_U_res[2.40][56][0][5] > 50.0 * ac12_d[56][0][5]

        # Collect & report Section 4C: Isolated-edge Field Sweep (ZZ Ny=8 vs AC Nx=16) on IDENTICAL k-grids
        print("\n  4C. Converged Isolated-Edge Field Sweep (ZZ Ny=8 [3.71nm] vs AC Nx=16 [4.28nm], IDENTICAL grids):")
        fs_res = {}
        for E0, nkm, subs in [(0.012,  56, [14, 28, 56]),
                              (0.018, 112, [14, 28, 56, 112]),
                              (0.025,  56, [14, 28, 56])]:
            fs_res[E0] = {}
            for k_nm, hdl in h_fs[E0].items():
                d_r, ne_r = collect_ribbon_nested(hdl)
                assert ne_r < 1e-12
                fs_res[E0][k_nm] = d_r
            bx3 = b_res[('x', E0)][72][3]
            by3 = b_res[('y', E0)][72][3]
            print(f"    --- E0 = {E0:.3f} V/A (Bulk 72x72: Bx3={bx3:.3e}, By3={by3:.3e}) ---")
            for nk in subs:
                z3  = fs_res[E0]["zz_ti"][nk][0][3];  zm3 = fs_res[E0]["zz_trM"][nk][0][3]
                a3  = fs_res[E0]["ac_ti"][nk][0][3];  a03 = fs_res[E0]["ac_tr0"][nk][0][3]
                a23 = fs_res[E0]["ac_tr2"][nk][0][3]; a25 = fs_res[E0]["ac_tr2"][nk][0][5]
                a5  = fs_res[E0]["ac_ti"][nk][0][5]
                ILa3 = fs_res[E0]["ac_ti"][nk][1][3]; ILz3 = fs_res[E0]["zz_ti"][nk][1][3]
                wcz = (W_zz / 10.0) * np.sqrt(z3 / bx3)
                wca = (W_ac16 / 10.0) * np.sqrt(a3 / by3)
                print(f"      nk={nk:3d} | ZZ/B={z3/bx3:4.2f}(Wc={wcz:4.1f}nm) ZZ/TrM={z3/zm3:.2f} | "
                      f"AC16/B={a3/by3:6.1f}(Wc={wca:4.1f}nm) AC/Tr0={a3/a03:6.1e} | "
                      f"AC/Tr(U=2):HO3={a3/a23:.2f},HO5={a5/a25:.2f} | IL(AC)/IL(ZZ)={ILa3/ILz3:5.1f}x")
            if nkm == 112:
                # Assert tight k-convergence between nk=56 and nk=112!
                rel_ac3 = abs(fs_res[E0]["ac_ti"][112][0][3] - fs_res[E0]["ac_ti"][56][0][3]) / fs_res[E0]["ac_ti"][112][0][3]
                rel_zz3 = abs(fs_res[E0]["zz_ti"][112][0][3] - fs_res[E0]["zz_ti"][56][0][3]) / fs_res[E0]["zz_ti"][112][0][3]
                assert rel_ac3 < 0.04 and rel_zz3 < 0.05
            # Assert core physics: AC >> bulk (Wc > 40nm at E0<=0.018), ZZ buried (Wc < 4nm),
            # AND ordinary in-gap boundary state (U=2.0 on AC, U=1.25 on ZZ) outshines TI at HO5 (and HO3 on ZZ/low-E AC)!
            a3_f = fs_res[E0]["ac_ti"][nkm][0][3]; a5_f = fs_res[E0]["ac_ti"][nkm][0][5]
            z3_f = fs_res[E0]["zz_ti"][nkm][0][3]; zm3_f = fs_res[E0]["zz_trM"][nkm][0][3]
            a25_f = fs_res[E0]["ac_tr2"][nkm][0][5]
            assert z3_f / zm3_f < 0.35 and a5_f / a25_f < 0.65
            if E0 <= 0.018:
                assert (W_ac16 / 10.0) * np.sqrt(a3_f / by3) > 40.0
                assert (W_zz / 10.0) * np.sqrt(z3_f / bx3) < 5.0

        print("  AC Nx=16 Ordinary-Boundary U_edge Sweep at E0=0.018 V/A (IDENTICAL nk=56 grid):")
        ac16_extra = {U: collect_ribbon_nested(h_ac16_extraU[U])[0][56] for U in [1.40, 2.20]}
        ac16_ti56 = fs_res[0.018]["ac_ti"][56]
        ac16_u_map = {0.0: fs_res[0.018]["ac_tr0"][56], 1.40: ac16_extra[1.40],
                      2.00: fs_res[0.018]["ac_tr2"][56], 2.20: ac16_extra[2.20]}
        for U in [0.0, 1.40, 2.00, 2.20]:
            tr = ac16_u_map[U]
            print(f"    U={U:4.2f} eV | TI/Tr(HO3)={ac16_ti56[0][3]/tr[0][3]:7.2g}x | "
                  f"TI/Tr(HO5)={ac16_ti56[0][5]/tr[0][5]:7.2g}x | TI/Tr(sub)={ac16_ti56[2]/tr[2]:7.2g}x")
        assert ac16_u_map[2.20][0][3] > ac16_ti56[0][3] and ac16_u_map[2.00][0][5] > 5.0 * ac16_ti56[0][5]

        # Isolated-edge AC width scaling (E0=0.012, identical nk=56 grid against 72x72 bulk)
        ac24_d, ne_24 = collect_ribbon_nested(h_ac24)
        assert ne_24 < 1e-12
        by3_72 = b_res[('y', 0.012)][72][3]
        print(f"\n  4D. Isolated-Edge AC Width Scaling at E0=0.012 V/A (IDENTICAL nk=56 grid, Bulk 72x72 By3={by3_72:.3e}):")
        a16_56 = fs_res[0.012]["ac_ti"][56]
        a24_56 = ac24_d[56]
        wc16 = (W_ac16 / 10.0) * np.sqrt(a16_56[0][3] / by3_72)
        wc24 = (W_ac24 / 10.0) * np.sqrt(a24_56[0][3] / by3_72)
        print(f"    AC Nx=16 (W=4.28nm, d_hyb=35.6meV, nk=56): IL_HO3={a16_56[1][3]:.3e}, IL_HO5={a16_56[1][5]:.3e}, Wc(HO3)={wc16:.1f} nm "
              f"(nk28->56: {abs(fs_res[0.012]['ac_ti'][56][0][3]-fs_res[0.012]['ac_ti'][28][0][3])/a16_56[0][3]*100:.1f}%)")
        print(f"    AC Nx=24 (W=6.42nm, d_hyb=10.7meV, nk=56): IL_HO3={a24_56[1][3]:.3e}, IL_HO5={a24_56[1][5]:.3e}, Wc(HO3)={wc24:.1f} nm "
              f"(nk28->56: {abs(ac24_d[56][0][3]-ac24_d[28][0][3])/ac24_d[56][0][3]*100:.1f}%)")
        assert abs(wc16 - wc24) / wc16 < 0.08 and wc24 > 45.0

        # Collect & report Section 4E: Dephasing T2 sweep
        print("\n  4E. Converged Dephasing T2 Sweep at E0=0.015 V/A (Bulk 48x48 mirror-folded, Ribbons nk=56 [nested 14,28,56]):")
        for T2 in [None, 60.0, 15.0]:
            lbl = "inf" if T2 is None else f"{T2:.0f}fs"
            bx_d, _ = collect_bulk_nested(h_t2[T2]["bx"])
            by_d, _ = collect_bulk_nested(h_t2[T2]["by"])
            rz_d, _ = collect_ribbon_nested(h_t2[T2]["zz_ti"])
            ra_d, _ = collect_ribbon_nested(h_t2[T2]["ac_ti"])
            bx3, by3, by5 = bx_d[48][3], by_d[48][3], by_d[48][5]
            wcz = (W_zz / 10.0) * np.sqrt(rz_d[56][0][3] / bx3)
            wca3 = (W_ac16 / 10.0) * np.sqrt(ra_d[56][0][3] / by3)
            wca5 = (W_ac16 / 10.0) * np.sqrt(ra_d[56][0][5] / by5)
            wca3_28 = (W_ac16 / 10.0) * np.sqrt(ra_d[28][0][3] / by3)
            extra = ""
            if T2 == 15.0:
                ru_d, _ = collect_ribbon_nested(h_t2[T2]["ac_tr2"])
                extra = f" | AC16/Tr(U=2): HO3={ra_d[56][0][3]/ru_d[56][0][3]:.2f}x, HO5={ra_d[56][0][5]/ru_d[56][0][5]:.2f}x"
                assert abs(wca3 - wca3_28) / wca3 < 0.03 and wca3 > 15.0 and ra_d[56][0][5] < ru_d[56][0][5]
            print(f"    T2={lbl:5s}: ZZ/Bx={rz_d[56][0][3]/bx3:.2f}(Wc={wcz:.1f}nm) | "
                  f"AC16/By={ra_d[56][0][3]/by3:5.1f}(Wc3={wca3:4.1f}nm [nk28:{wca3_28:4.1f}], Wc5={wca5:4.1f}nm){extra}")
        print(f"  [Section 4 elapsed: {time.time()-t0:.1f}s]")

        # ------------------------------------------------------------------------
        # SECTION 5: Bi/SiC(0001) CLOSED FLAKES (DISORDER vs ORDINARY BOUNDARIES) & ZZ SUPERCELL
        # ------------------------------------------------------------------------
        t0 = time.time()
        print("\n[SECTION 5] Bi/SiC(0001) Closed Flakes (TI vs Deep-in-Gap Ordinary Boundaries under Disorder) & ZZ Supercell")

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
            idx = np.where(m)[0][np.argmax(res["Iy"][m])]
            return {
                "Iy_sub": Iy_sub, "Ix_sub": Ix_sub, "depol": Ix_sub / (Iy_sub + 1e-300),
                "w_pk": float(ho[idx]), "S3_tot": float(res["S3_S0"][idx]),
                "S3_u": float(res["S3_u"][idx]), "S3_d": float(res["S3_d"][idx]),
                "Isx_Iys_pk": float(res["Isx"][idx] / (res["Isy"][idx] + 1e-300)),
                "dE": float(res["ev"][len(res["ev"]) // 2] - res["ev"][len(res["ev"]) // 2 - 1]),
            }

        # Submit supercells first (longest individual jobs) + all closed flakes simultaneously
        f_sc = {
            "tr0": pool.submit(_work_supercell, (8, 5, MS_MATCH, 0.0,  0.0,  0.0,  0, 5, 0.50)),
            "ti0": pool.submit(_work_supercell, (8, 5, 0.0,      0.0,  0.0,  0.0,  5, 5, 0.50)),
            "tm0": pool.submit(_work_supercell, (8, 5, MS_MATCH, 1.25, 0.0,  0.0,  5, 5, 0.50)),
            "ti4": pool.submit(_work_supercell, (8, 5, 0.0,      0.0,  0.40, 0.0,  5, 5, 0.50)),
            "tm4": pool.submit(_work_supercell, (8, 5, MS_MATCH, 1.25, 0.40, 0.0,  5, 5, 0.50)),
            "mg4": pool.submit(_work_supercell, (8, 5, 0.0,      0.0,  0.0,  0.40, 5, 5, 0.50)),
        }
        f_fl = {
            "zz_ti":    pool.submit(_work_bi_flake, (c_bz, s_bz, 0.0,      0.0,  0.0, 0.0, 0, w0_bi, A0_bi, ncyc_bi, dt_bi)),
            "zz_tr0":   pool.submit(_work_bi_flake, (c_bz, s_bz, MS_MATCH, 0.0,  0.0, 0.0, 0, w0_bi, A0_bi, ncyc_bi, dt_bi)),
            "zz_tr14":  pool.submit(_work_bi_flake, (c_bz, s_bz, MS_MATCH, 1.40, 0.0, 0.0, 0, w0_bi, A0_bi, ncyc_bi, dt_bi)),
            "ac_ti":    pool.submit(_work_bi_flake, (c_ba, s_ba, 0.0,      0.0,  0.0, 0.0, 0, w0_bi, A0_bi, ncyc_bi, dt_bi)),
            "ac_tr0":   pool.submit(_work_bi_flake, (c_ba, s_ba, MS_MATCH, 0.0,  0.0, 0.0, 0, w0_bi, A0_bi, ncyc_bi, dt_bi)),
            "ac_tr18":  pool.submit(_work_bi_flake, (c_ba, s_ba, MS_MATCH, 1.80, 0.0, 0.0, 0, w0_bi, A0_bi, ncyc_bi, dt_bi)),
            "ac_tr20":  pool.submit(_work_bi_flake, (c_ba, s_ba, MS_MATCH, 2.00, 0.0, 0.0, 0, w0_bi, A0_bi, ncyc_bi, dt_bi)),
            "zz_vac":   pool.submit(_work_bi_flake, (cv_z, sv_z, 0.0,      0.0,  0.0, 0.0, 0, w0_bi, A0_bi, ncyc_bi, dt_bi)),
            "ac_vac":   pool.submit(_work_bi_flake, (cv_a, sv_a, 0.0,      0.0,  0.0, 0.0, 0, w0_bi, A0_bi, ncyc_bi, dt_bi)),
            "zz_mag":   pool.submit(_work_bi_flake, (c_bz, s_bz, 0.0,      0.0,  0.0, 0.20, 17, w0_bi, A0_bi, ncyc_bi, dt_bi)),
        }
        # Disorder ensembles (uniform N_ens=10 across all 5 closed-flake configurations)
        ens_cfg = [
            ("AC_TI",      c_ba, s_ba, 0.0,      0.0,  10),
            ("AC_Triv1.8", c_ba, s_ba, MS_MATCH, 1.80, 10),
            ("AC_Triv2.0", c_ba, s_ba, MS_MATCH, 2.00, 10),
            ("ZZ_TI",      c_bz, s_bz, 0.0,      0.0,  10),
            ("ZZ_Triv1.4", c_bz, s_bz, MS_MATCH, 1.40, 10),
        ]
        f_ens = {}
        for tag, coords, sub, Ms, U, n_ens in ens_cfg:
            for W in [0.20, 0.50]:
                f_ens[(tag, W)] = [pool.submit(_work_bi_flake, (coords, sub, Ms, U, W, 0.0, 200 + sd,
                                                                w0_bi, A0_bi, ncyc_bi, dt_bi))
                                   for sd in range(n_ens)]

        az0 = analyze_bi_flake(f_fl["zz_ti"].result())
        az0_low = analyze_bi_flake(f_fl["zz_ti"].result(), ho_lo=0.7, ho_hi=1.8)
        azt0 = analyze_bi_flake(f_fl["zz_tr0"].result())
        azt14 = analyze_bi_flake(f_fl["zz_tr14"].result())
        aa0 = analyze_bi_flake(f_fl["ac_ti"].result())
        aat0 = analyze_bi_flake(f_fl["ac_tr0"].result())
        aat18 = analyze_bi_flake(f_fl["ac_tr18"].result())
        aat20 = analyze_bi_flake(f_fl["ac_tr20"].result())

        print(f"  Clean Bi/SiC ZZ N=4 (Ns=96, dE={az0['dE']:.4f}eV): TI/Triv0={az0['Iy_sub']/azt0['Iy_sub']:.2e}x, "
              f"TI/Triv(U=1.4, dE={azt14['dE']:.3f}eV)={az0['Iy_sub']/azt14['Iy_sub']:.2f}x")
        print(f"    Charge Ix/Iy={az0['depol']:.2e}, S3_tot={az0['S3_tot']:+.4f} | Fund @ {az0_low['w_pk']:.2f}w0: "
              f"S3(up/dn)=({az0_low['S3_u']:+.3f}/{az0_low['S3_d']:+.3f}), Spin-J Isx/Isy={az0_low['Isx_Iys_pk']:.1e}")
        print(f"  Clean Bi/SiC AC m=3 (Ns=114, dE={aa0['dE']:.4f}eV): TI/Triv0={aa0['Iy_sub']/aat0['Iy_sub']:.2e}x")
        print(f"    Deep-in-gap ordinary AC controls: Triv(U=1.8, dE={aat18['dE']:.3f}eV) -> TI/Triv={aa0['Iy_sub']/aat18['Iy_sub']:.2f}x (S3u={aat18['S3_u']:+.3f}) | "
              f"Triv(U=2.0, dE={aat20['dE']:.3f}eV) -> TI/Triv={aa0['Iy_sub']/aat20['Iy_sub']:.2f}x (S3u={aat20['S3_u']:+.3f})")
        print(f"    AC_TI Charge Ix/Iy={aa0['depol']:.2e}, S3_tot={aa0['S3_tot']:+.4f} | Dom @ {aa0['w_pk']:.2f}w0: "
              f"S3(up/dn)=({aa0['S3_u']:+.4f}/{aa0['S3_d']:+.4f}), Spin-J Isx/Isy={aa0['Isx_Iys_pk']:.1e}")
        assert az0["depol"] < 1e-18 and aa0["depol"] < 1e-18
        assert abs(aa0["S3_u"]) > 0.98 and abs(aa0["S3_u"] + aa0["S3_d"]) < 1e-6 and aa0["Isx_Iys_pk"] > 1e18
        assert aa0["Iy_sub"] < aat18["Iy_sub"] and aa0["Iy_sub"] < aat20["Iy_sub"]

        print("  Mild Anderson Disorder Ensemble (certified B_s=+1 for TI vs B_s=0 for ordinary boundaries):")
        ens_stats = {}
        ens_deps = {}
        for tag, _, _, _, _, n_ens in ens_cfg:
            base_tr = aat0["Iy_sub"] if tag.startswith("AC") else azt0["Iy_sub"]
            for W in [0.20, 0.50]:
                aws = [analyze_bi_flake(f.result()) for f in f_ens[(tag, W)]]
                dEs = [a["dE"] for a in aws]; pks = [a["w_pk"] for a in aws]
                deps = [a["depol"] for a in aws]; Iys = [a["Iy_sub"] for a in aws]
                ens_stats[(tag, W)] = (np.mean(dEs), np.std(dEs), np.mean(deps), np.std(deps), np.mean(pks), np.std(pks))
                ens_deps[(tag, W)] = deps
                print(f"    {tag:10s} (N={n_ens:2d}) W={W:.2f}eV: dE={np.mean(dEs):.4f}+-{np.std(dEs):.4f}eV, "
                      f"pk={np.mean(pks):.2f}+-{np.std(pks):.2f}w0, depol={np.mean(deps):.4f}+-{np.std(deps):.4f} "
                      f"[{min(deps):.4f}..{max(deps):.4f}], I/Triv0={np.mean(Iys)/base_tr:.2e}x")
        dep_ratio_zz_ac = ens_stats[("ZZ_TI", 0.50)][2] / ens_stats[("AC_TI", 0.50)][2]
        dep_ratio_tr20_w20 = ens_stats[("AC_Triv2.0", 0.20)][2] / ens_stats[("AC_TI", 0.20)][2]
        dep_ratio_tr20_w50 = ens_stats[("AC_Triv2.0", 0.50)][2] / ens_stats[("AC_TI", 0.50)][2]
        scat_ratio_tr20 = ens_stats[("AC_Triv2.0", 0.50)][1] / ens_stats[("AC_TI", 0.50)][1]
        mw_u20, mw_p20 = mannwhitneyu(ens_deps[("AC_TI", 0.20)], ens_deps[("AC_Triv2.0", 0.20)], alternative="less")
        mw_u50, mw_p50 = mannwhitneyu(ens_deps[("AC_TI", 0.50)], ens_deps[("AC_Triv2.0", 0.50)], alternative="less")
        mw_uz5, mw_pz5 = mannwhitneyu(ens_deps[("AC_TI", 0.50)], ens_deps[("ZZ_TI", 0.50)], alternative="less")
        mw_u18_2, mw_p18_2 = mannwhitneyu(ens_deps[("AC_TI", 0.20)], ens_deps[("AC_Triv1.8", 0.20)], alternative="less")
        mw_u18_5, mw_p18_5 = mannwhitneyu(ens_deps[("AC_TI", 0.50)], ens_deps[("AC_Triv1.8", 0.50)], alternative="less")
        mw_uz14_2, mw_pz14_2 = mannwhitneyu(ens_deps[("ZZ_TI", 0.20)], ens_deps[("ZZ_Triv1.4", 0.20)], alternative="less")
        mw_uz14_5, mw_pz14_5 = mannwhitneyu(ens_deps[("ZZ_TI", 0.50)], ens_deps[("ZZ_Triv1.4", 0.50)], alternative="less")
        dep_ratio_tr18_w20 = ens_stats[("AC_Triv1.8", 0.20)][2] / ens_stats[("AC_TI", 0.20)][2]
        dep_ratio_tr18_w50 = ens_stats[("AC_Triv1.8", 0.50)][2] / ens_stats[("AC_TI", 0.50)][2]
        dep_ratio_z14_w20 = ens_stats[("ZZ_Triv1.4", 0.20)][2] / ens_stats[("ZZ_TI", 0.20)][2]
        dep_ratio_z14_w50 = ens_stats[("ZZ_Triv1.4", 0.50)][2] / ens_stats[("ZZ_TI", 0.50)][2]
        print(f"  Disorder discrimination ratios (uniform N=10): depol(ZZ_TI)/depol(AC_TI)[W=0.5]={dep_ratio_zz_ac:.1f}x (MW U={mw_uz5:.0f}, p={mw_pz5:.2e}) | "
              f"depol(AC_Triv2.0)/depol(AC_TI)={dep_ratio_tr20_w20:.1f}x (W=0.2, U={mw_u20:.0f}, p={mw_p20:.2e}), "
              f"{dep_ratio_tr20_w50:.1f}x (W=0.5, U={mw_u50:.0f}, p={mw_p50:.2e}) | std(dE_HL) ratio={scat_ratio_tr20:.1f}x")
        print(f"  Secondary N=10 discrimination: depol(AC_Triv1.8)/depol(AC_TI)={dep_ratio_tr18_w20:.1f}x (W=0.2, U={mw_u18_2:.0f}, p={mw_p18_2:.2e}), "
              f"{dep_ratio_tr18_w50:.1f}x (W=0.5, U={mw_u18_5:.0f}, p={mw_p18_5:.2e}) | "
              f"depol(ZZ_Triv1.4)/depol(ZZ_TI)={dep_ratio_z14_w20:.1f}x (W=0.2, U={mw_uz14_2:.0f}, p={mw_pz14_2:.2e}), "
              f"{dep_ratio_z14_w50:.1f}x (W=0.5, U={mw_uz14_5:.0f}, p={mw_pz14_5:.2e})")
        assert dep_ratio_zz_ac > 3.0 and dep_ratio_tr20_w20 > 30.0 and dep_ratio_tr20_w50 > 10.0 and scat_ratio_tr20 > 15.0
        assert max(ens_deps[("AC_TI", 0.20)]) < min(ens_deps[("AC_Triv2.0", 0.20)]) and mw_u20 == 0 and mw_p20 < 1e-4
        assert max(ens_deps[("AC_TI", 0.50)]) < min(ens_deps[("AC_Triv2.0", 0.50)]) and mw_u50 == 0 and mw_p50 < 1e-4
        assert max(ens_deps[("AC_TI", 0.20)]) < min(ens_deps[("AC_Triv1.8", 0.20)]) and mw_u18_2 == 0 and mw_p18_2 < 1e-4
        assert mw_p18_5 < 1e-3 and mw_pz14_2 < 1e-3 and mw_pz14_5 < 1e-3

        for tag, key, base_tr in [("ZZ N=4", "zz_vac", azt0["Iy_sub"]), ("AC m=3", "ac_vac", aat0["Iy_sub"])]:
            av = analyze_bi_flake(f_fl[key].result())
            print(f"  {tag} + 2 edge vacancies: dE={av['dE']:.4f}eV, dom_pk={av['w_pk']:.2f}w0, "
                  f"depol={av['depol']:.2f}, TI/Triv0={av['Iy_sub']/base_tr:.2e}x")
            assert av["Iy_sub"] / base_tr > 1e4

        am = analyze_bi_flake(f_fl["zz_mag"].result())
        print(f"  ZZ N=4 + magnetic disorder (W_mag=0.20eV): dE={am['dE']:.4f}eV, dom_pk={am['w_pk']:.2f}w0, "
              f"depol={am['depol']:.4f} (vs clean {az0['depol']:.1e})")

        print("  Disordered ZZ ribbon supercell (Nx=8 [4.28nm], Ny=5 [2.32nm], E0=0.018 V/A):")
        _, I_tr0_sc, _, _ = f_sc["tr0"].result()
        _, I_ti0, _, _ = f_sc["ti0"].result()
        _, I_tm0, _, _ = f_sc["tm0"].result()
        _, I_ti4, _, _ = f_sc["ti4"].result()
        _, I_tm4, _, _ = f_sc["tm4"].result()
        _, I_mg4, _, _ = f_sc["mg4"].result()
        print(f"    W=0.00eV: TI logI_sub={np.log10(I_ti0):.2f} (TI/Triv0={I_ti0/I_tr0_sc:.1f}x) | "
              f"TrivMet(U=1.25) logI_sub={np.log10(I_tm0):.2f} (TI/TrivMet={I_ti0/I_tm0:.2f}x)")
        print(f"    W=0.40eV: TI(nonmag)={np.log10(I_ti4):.2f} | TrivMet={np.log10(I_tm4):.2f} (TI/TrivMet={I_ti4/I_tm4:.2f}x) | "
              f"TI(mag)={np.log10(I_mg4):.2f} (nonmag/mag={I_ti4/I_mg4:.2f}x)")
        assert I_ti0 < I_tm0 and I_ti4 < I_tm4 and I_mg4 > 0.5 * I_ti4
        print(f"  [Section 5 elapsed: {time.time()-t0:.1f}s]")

    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED (total runtime: {time.time()-t_all:.1f}s)")
    print("=" * 78)


if __name__ == "__main__":
    main()
