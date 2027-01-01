#!/usr/bin/env python3
"""
Exact 2D and 3D Swap-MC POLY Structural Glass & Cubic-Mode Simulation Engine
for PC-3906 (PC-003906).

Implements the exact published Swap-MC polydisperse inverse-power-law (POLY)
model (Lerner, J. Non-Cryst. Solids 522, 119570 (2019); Richard, Kapteijns,
and Lerner, Phys. Rev. E 108, 044124 (2023)):
  - Pairwise C^3-smooth inverse-power-law potential (n=10, q=3, x_c=1.4)
  - Stratified polydisperse diameters p(lam) ~ lam^-3 on [1.0, 2.22]
  - Non-additive pair length lam_ij = 0.5*(lam_i+lam_j)*(1 - 0.1*|lam_i-lam_j|)
  - Number density rho = 0.65 (2D) and rho = 0.58 (3D)
  - Lees-Edwards simple shear periodic boundary conditions (x -> x + gamma*y)
  - Exact analytical energy, forces, shear stress, Born modulus, Hessian M,
    third-order U^(3) and fourth-order U^(4) contractions, and g_gamma
  - Deterministic SplitMix64 Swap Monte Carlo (80% displacement, 20% swap)
  - Fast FIRE + L-BFGS-B + exact-Hessian Newton energy minimization
  - Athermal quasistatic shear (AQS) with certified backward-reversibility
    plastic-instability bisection
  - Two-stage halo-free cubic-mode catalog search using pinned sparse-LU (splu)
    and exact Woodbury rank-m biasing-spring updates (Richard et al. 2023)
  - Backward adiabatic cubic-mode tracking across real plastic instabilities

Dependencies:
  - Pure Python 3 stdlib + numpy + scipy ONLY by default.
  - Optional numba JIT acceleration is used ONLY if numba is installed AND
    use_numba=True is requested; set use_numba=False for strict stdlib + numpy
    + scipy execution (used by verify.py). Both paths implement the exact same
    SplitMix64 PRNG and physics equations.
"""

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu, eigsh
from scipy.optimize import minimize

try:
    from numba import njit
    HAS_NUMBA = True
except ImportError:
    HAS_NUMBA = False
    def njit(*args, **kwargs):
        if len(args) == 1 and callable(args[0]):
            return args[0]
        return lambda f: f

# =============================================================================
# EXACT POLY MODEL CONSTANTS (n=10, q=3, x_c=1.4, n_a=0.1, lam_max=2.22)
# =============================================================================
XC = 1.4
XC2 = XC * XC
C0 = -56.0 * (XC ** -10)
C2 = 140.0 * (XC ** -12)
C4 = -120.0 * (XC ** -14)
C6 = 35.0 * (XC ** -16)
N_ADD = 0.1
LAM_MAX = 2.22
RC_MAX = XC * LAM_MAX

RHO_2D = 0.65
RHO_3D = 0.58

STRAINS_2D = np.array([0.00, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12, 0.16, 0.22], dtype=np.float64)
STRAINS_3D = np.array([0.00, 0.04, 0.08, 0.10, 0.14, 0.22], dtype=np.float64)
DELTAS_TRACK = np.array(
    [1e-5, 3e-5, 1e-4, 3e-4, 1e-3, 3e-3, 6e-3, 1e-2, 2e-2, 3.5e-2, 5e-2],
    dtype=np.float64,
)


def g_quartic(eta):
    """Exact quartic saddle-node prefactor g(eta) for eta >= 2 (1.0 for eta < 2)."""
    if eta < 2.0:
        return 1.0
    t = 1.0 - 2.0 / eta
    return float((2.0 * eta * eta / 3.0) * (3.0 / eta - 1.0 + t * np.sqrt(t)))


def box_length(N, dim):
    rho = RHO_2D if dim == 2 else RHO_3D
    return float((N / rho) ** (1.0 / dim))


def generate_diameters(N, rng=None, stratified=True):
    """Generate stratified polydisperse diameters from p(lam) ~ lam^-3 on [1, 2.22]."""
    if stratified:
        u = (np.arange(N, dtype=np.float64) + 0.5) / N
        if rng is not None:
            rng.shuffle(u)
    else:
        u = rng.random(N)
    return (1.0 - u * (1.0 - LAM_MAX ** -2)) ** (-0.5)


def init_lattice_positions(N, L, dim, rng=None, jitter=0.0):
    """Initialize N particles on a regular cubic/square grid inside [0, L)^dim."""
    ns = int(np.ceil(N ** (1.0 / dim)))
    pos = np.zeros((N, dim), dtype=np.float64)
    spacing = L / ns
    for i in range(N):
        if dim == 2:
            pos[i, 0] = ((i % ns) + 0.5) * spacing
            pos[i, 1] = ((i // ns) + 0.5) * spacing
        else:
            pos[i, 0] = ((i % ns) + 0.5) * spacing
            pos[i, 1] = (((i // ns) % ns) + 0.5) * spacing
            pos[i, 2] = ((i // (ns * ns)) + 0.5) * spacing
    if jitter > 0.0 and rng is not None:
        pos += rng.uniform(-jitter, jitter, size=(N, dim))
    return wrap_le(pos, L, 0.0)


def wrap_le(pos, L, gamma):
    """Wrap coordinates into [0, L)^dim under Lees-Edwards shear (x -> x + gamma*y)."""
    p = pos.copy()
    cy = np.floor(p[:, 1] / L)
    p[:, 1] -= cy * L
    p[:, 0] -= cy * gamma * L
    p[:, 0] -= np.floor(p[:, 0] / L) * L
    if p.shape[1] == 3:
        p[:, 2] -= np.floor(p[:, 2] / L) * L
    return p


def min_image_vec(dr, L, gamma):
    """Apply Lees-Edwards minimum image convention in-place or to copy of dr (..., dim)."""
    out = dr.copy()
    cy = np.round(out[..., 1] / L)
    out[..., 1] -= cy * L
    out[..., 0] -= cy * gamma * L
    out[..., 0] -= np.round(out[..., 0] / L) * L
    if out.shape[-1] == 3:
        out[..., 2] -= np.round(out[..., 2] / L) * L
    return out


# =============================================================================
# DETERMINISTIC SPLITMIX64 PRNG (IDENTICAL IN PURE PYTHON AND NUMBA)
# =============================================================================

_U64_MASK = 0xFFFFFFFFFFFFFFFF
_INV_2_53 = 1.0 / 9007199254740992.0


def _sm64_next_py(st):
    st = (st + 0x9E3779B97F4A7C15) & _U64_MASK
    z = st
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _U64_MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _U64_MASK
    z = (z ^ (z >> 31)) & _U64_MASK
    return st, z


def _pair_energy_py(r2, li, lj):
    lij = 0.5 * (li + lj) * (1.0 - N_ADD * abs(li - lj))
    v = r2 / (lij * lij)
    if v >= XC2:
        return 0.0
    iv = 1.0 / v
    iv2 = iv * iv
    return iv2 * iv2 * iv + C0 + v * (C2 + v * (C4 + v * C6))


def _swap_mc_pure(pos, lam, L, T, n_sweeps, dr_max, p_swap, seed_u64):
    """Exact pure-Python/NumPy Swap-MC using identical SplitMix64 stream as Numba."""
    N, dim = pos.shape
    invT = 1.0 / T
    halfL = 0.5 * L
    st = int(seed_u64) & _U64_MASK
    skin = 0.85
    rc_list = RC_MAX + skin
    rc_list2 = rc_list * rc_list
    rc_max2 = RC_MAX * RC_MAX
    disp_thresh2 = (0.48 * skin) ** 2

    pos[:] = wrap_le(pos, L, 0.0)
    ref = pos.copy()

    def build_nlist():
        d = pos[None, :, :] - pos[:, None, :]
        d -= np.round(d / L) * L
        r2 = np.sum(d * d, axis=2)
        np.fill_diagonal(r2, 1e30)
        return [np.flatnonzero(r2[i] < rc_list2).tolist() for i in range(N)]

    nlist = build_nlist()
    acc_d = 0; try_d = 0; acc_s = 0; try_s = 0

    for _ in range(n_sweeps * N):
        st, z = _sm64_next_py(st)
        u = (z >> 11) * _INV_2_53
        if u < p_swap:
            try_s += 1
            st, z = _sm64_next_py(st); i = z % N
            st, z = _sm64_next_py(st); j = z % (N - 1)
            if j >= i: j += 1
            li = float(lam[i]); lj = float(lam[j])
            if li == lj:
                acc_s += 1
                continue
            dE = 0.0
            pi = pos[i]
            for k in nlist[i]:
                if k == j: continue
                dx = pos[k, 0] - pi[0]
                if dx > halfL: dx -= L
                elif dx < -halfL: dx += L
                dy = pos[k, 1] - pi[1]
                if dy > halfL: dy -= L
                elif dy < -halfL: dy += L
                r2 = dx * dx + dy * dy
                if dim == 3:
                    dz = pos[k, 2] - pi[2]
                    if dz > halfL: dz -= L
                    elif dz < -halfL: dz += L
                    r2 += dz * dz
                if r2 < rc_max2:
                    lk = float(lam[k])
                    dE += _pair_energy_py(r2, lj, lk) - _pair_energy_py(r2, li, lk)
            pj = pos[j]
            for k in nlist[j]:
                if k == i: continue
                dx = pos[k, 0] - pj[0]
                if dx > halfL: dx -= L
                elif dx < -halfL: dx += L
                dy = pos[k, 1] - pj[1]
                if dy > halfL: dy -= L
                elif dy < -halfL: dy += L
                r2 = dx * dx + dy * dy
                if dim == 3:
                    dz = pos[k, 2] - pj[2]
                    if dz > halfL: dz -= L
                    elif dz < -halfL: dz += L
                    r2 += dz * dz
                if r2 < rc_max2:
                    lk = float(lam[k])
                    dE += _pair_energy_py(r2, li, lk) - _pair_energy_py(r2, lj, lk)
            accept = False
            if dE <= 0.0:
                accept = True
            else:
                st, z = _sm64_next_py(st)
                if (z >> 11) * _INV_2_53 < np.exp(-dE * invT):
                    accept = True
            if accept:
                lam[i] = lj; lam[j] = li; acc_s += 1
        else:
            try_d += 1
            st, z = _sm64_next_py(st); i = z % N
            ox = float(pos[i, 0]); oy = float(pos[i, 1])
            st, z = _sm64_next_py(st); nxp = ox + (2.0 * ((z >> 11) * _INV_2_53) - 1.0) * dr_max
            st, z = _sm64_next_py(st); nyp = oy + (2.0 * ((z >> 11) * _INV_2_53) - 1.0) * dr_max
            if nxp < 0.0: nxp += L
            elif nxp >= L: nxp -= L
            if nyp < 0.0: nyp += L
            elif nyp >= L: nyp -= L
            oz = 0.0; nzp = 0.0
            if dim == 3:
                oz = float(pos[i, 2])
                st, z = _sm64_next_py(st); nzp = oz + (2.0 * ((z >> 11) * _INV_2_53) - 1.0) * dr_max
                if nzp < 0.0: nzp += L
                elif nzp >= L: nzp -= L
            li = float(lam[i])
            dE = 0.0
            for k in nlist[i]:
                xk = float(pos[k, 0]); yk = float(pos[k, 1])
                dx0 = xk - ox
                if dx0 > halfL: dx0 -= L
                elif dx0 < -halfL: dx0 += L
                dy0 = yk - oy
                if dy0 > halfL: dy0 -= L
                elif dy0 < -halfL: dy0 += L
                r2_old = dx0 * dx0 + dy0 * dy0
                dx1 = xk - nxp
                if dx1 > halfL: dx1 -= L
                elif dx1 < -halfL: dx1 += L
                dy1 = yk - nyp
                if dy1 > halfL: dy1 -= L
                elif dy1 < -halfL: dy1 += L
                r2_new = dx1 * dx1 + dy1 * dy1
                if dim == 3:
                    zk = float(pos[k, 2])
                    dz0 = zk - oz
                    if dz0 > halfL: dz0 -= L
                    elif dz0 < -halfL: dz0 += L
                    r2_old += dz0 * dz0
                    dz1 = zk - nzp
                    if dz1 > halfL: dz1 -= L
                    elif dz1 < -halfL: dz1 += L
                    r2_new += dz1 * dz1
                lk = float(lam[k])
                if r2_new < rc_max2:
                    dE += _pair_energy_py(r2_new, li, lk)
                if r2_old < rc_max2:
                    dE -= _pair_energy_py(r2_old, li, lk)
            accept = False
            if dE <= 0.0:
                accept = True
            else:
                st, z = _sm64_next_py(st)
                if (z >> 11) * _INV_2_53 < np.exp(-dE * invT):
                    accept = True
            if accept:
                acc_d += 1
                pos[i, 0] = nxp; pos[i, 1] = nyp
                if dim == 3:
                    pos[i, 2] = nzp
                ddx = nxp - ref[i, 0]
                if ddx > halfL: ddx -= L
                elif ddx < -halfL: ddx += L
                ddy = nyp - ref[i, 1]
                if ddy > halfL: ddy -= L
                elif ddy < -halfL: ddy += L
                dr2 = ddx * ddx + ddy * ddy
                if dim == 3:
                    ddz = nzp - ref[i, 2]
                    if ddz > halfL: ddz -= L
                    elif ddz < -halfL: ddz += L
                    dr2 += ddz * ddz
                if dr2 > disp_thresh2:
                    ref[:] = pos
                    nlist = build_nlist()
    return st, acc_d / max(1, try_d), acc_s / max(1, try_s)


# =============================================================================
# OPTIONAL NUMBA ACCELERATED KERNELS (EXACT SAME MATH & PRNG AS PURE PATH)
# =============================================================================

if HAS_NUMBA:
    @njit
    def _sm64_next_nb(st):
        s = st + np.uint64(0x9E3779B97F4A7C15)
        z = s
        z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
        z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
        z = z ^ (z >> np.uint64(31))
        return s, z

    @njit
    def _pair_energy_nb(r2, li, lj):
        lij = 0.5 * (li + lj) * (1.0 - N_ADD * abs(li - lj))
        v = r2 / (lij * lij)
        if v >= XC2:
            return 0.0
        iv = 1.0 / v
        iv2 = iv * iv
        return iv2 * iv2 * iv + C0 + v * (C2 + v * (C4 + v * C6))

    @njit
    def _build_verlet_nb(pos, L, rc_list2, dim):
        N = pos.shape[0]
        halfL = 0.5 * L
        rc_list = np.sqrt(rc_list2)
        ncell = int(L / rc_list)
        if ncell < 3:
            # Small box (e.g. 3D N=512): direct loop
            counts = np.zeros(N, dtype=np.int32)
            for i in range(N):
                xi = pos[i, 0]; yi = pos[i, 1]
                zi = pos[i, 2] if dim == 3 else 0.0
                for j in range(i + 1, N):
                    dx = pos[j, 0] - xi
                    if dx > halfL: dx -= L
                    elif dx < -halfL: dx += L
                    dy = pos[j, 1] - yi
                    if dy > halfL: dy -= L
                    elif dy < -halfL: dy += L
                    r2 = dx * dx + dy * dy
                    if dim == 3:
                        dz = pos[j, 2] - zi
                        if dz > halfL: dz -= L
                        elif dz < -halfL: dz += L
                        r2 += dz * dz
                    if r2 < rc_list2:
                        counts[i] += 1
                        counts[j] += 1
            offsets = np.empty(N + 1, dtype=np.int32)
            offsets[0] = 0
            for i in range(N):
                offsets[i + 1] = offsets[i] + counts[i]
            nbrs = np.empty(offsets[N], dtype=np.int32)
            cursor = offsets[:-1].copy()
            for i in range(N):
                xi = pos[i, 0]; yi = pos[i, 1]
                zi = pos[i, 2] if dim == 3 else 0.0
                for j in range(i + 1, N):
                    dx = pos[j, 0] - xi
                    if dx > halfL: dx -= L
                    elif dx < -halfL: dx += L
                    dy = pos[j, 1] - yi
                    if dy > halfL: dy -= L
                    elif dy < -halfL: dy += L
                    r2 = dx * dx + dy * dy
                    if dim == 3:
                        dz = pos[j, 2] - zi
                        if dz > halfL: dz -= L
                        elif dz < -halfL: dz += L
                        r2 += dz * dz
                    if r2 < rc_list2:
                        nbrs[cursor[i]] = j; cursor[i] += 1
                        nbrs[cursor[j]] = i; cursor[j] += 1
            return offsets, nbrs

        # O(N) cell-list build (sorted per-particle neighbor lists for bit-for-bit reproducibility)
        cell_size = L / ncell
        ncells = ncell * ncell if dim == 2 else ncell * ncell * ncell
        head = np.full(ncells, -1, dtype=np.int32)
        nxt = np.full(N, -1, dtype=np.int32)
        cids = np.empty(N, dtype=np.int32)
        for i in range(N):
            cx = int(pos[i, 0] / cell_size)
            if cx >= ncell: cx = ncell - 1
            elif cx < 0: cx = 0
            cy = int(pos[i, 1] / cell_size)
            if cy >= ncell: cy = ncell - 1
            elif cy < 0: cy = 0
            if dim == 2:
                c = cy * ncell + cx
            else:
                cz = int(pos[i, 2] / cell_size)
                if cz >= ncell: cz = ncell - 1
                elif cz < 0: cz = 0
                c = (cz * ncell + cy) * ncell + cx
            cids[i] = c
            nxt[i] = head[c]
            head[c] = i

        counts = np.zeros(N, dtype=np.int32)
        if dim == 2:
            for i in range(N):
                xi = pos[i, 0]; yi = pos[i, 1]
                c = cids[i]; cxi = c % ncell; cyi = c // ncell
                cnt_i = 0
                for dyc in range(-1, 2):
                    ny = (cyi + dyc) % ncell
                    for dxc in range(-1, 2):
                        nx = (cxi + dxc) % ncell
                        k = head[ny * ncell + nx]
                        while k != -1:
                            if k != i:
                                dx = pos[k, 0] - xi
                                if dx > halfL: dx -= L
                                elif dx < -halfL: dx += L
                                dy = pos[k, 1] - yi
                                if dy > halfL: dy -= L
                                elif dy < -halfL: dy += L
                                if dx * dx + dy * dy < rc_list2:
                                    cnt_i += 1
                            k = nxt[k]
                counts[i] = cnt_i
        else:
            for i in range(N):
                xi = pos[i, 0]; yi = pos[i, 1]; zi = pos[i, 2]
                c = cids[i]; cxi = c % ncell; cyi = (c // ncell) % ncell; czi = c // (ncell * ncell)
                cnt_i = 0
                for dzc in range(-1, 2):
                    nz = (czi + dzc) % ncell
                    for dyc in range(-1, 2):
                        ny = (cyi + dyc) % ncell
                        for dxc in range(-1, 2):
                            nx = (cxi + dxc) % ncell
                            k = head[(nz * ncell + ny) * ncell + nx]
                            while k != -1:
                                if k != i:
                                    dx = pos[k, 0] - xi
                                    if dx > halfL: dx -= L
                                    elif dx < -halfL: dx += L
                                    dy = pos[k, 1] - yi
                                    if dy > halfL: dy -= L
                                    elif dy < -halfL: dy += L
                                    dz = pos[k, 2] - zi
                                    if dz > halfL: dz -= L
                                    elif dz < -halfL: dz += L
                                    if dx * dx + dy * dy + dz * dz < rc_list2:
                                        cnt_i += 1
                                k = nxt[k]
                counts[i] = cnt_i

        offsets = np.empty(N + 1, dtype=np.int32)
        offsets[0] = 0
        for i in range(N):
            offsets[i + 1] = offsets[i] + counts[i]
        nbrs = np.empty(offsets[N], dtype=np.int32)

        if dim == 2:
            for i in range(N):
                xi = pos[i, 0]; yi = pos[i, 1]
                c = cids[i]; cxi = c % ncell; cyi = c // ncell
                pos_w = offsets[i]
                for dyc in range(-1, 2):
                    ny = (cyi + dyc) % ncell
                    for dxc in range(-1, 2):
                        nx = (cxi + dxc) % ncell
                        k = head[ny * ncell + nx]
                        while k != -1:
                            if k != i:
                                dx = pos[k, 0] - xi
                                if dx > halfL: dx -= L
                                elif dx < -halfL: dx += L
                                dy = pos[k, 1] - yi
                                if dy > halfL: dy -= L
                                elif dy < -halfL: dy += L
                                if dx * dx + dy * dy < rc_list2:
                                    nbrs[pos_w] = k; pos_w += 1
                            k = nxt[k]
                # Sort tiny neighbor slice for bit-for-bit identical summation order as pure Python
                nbrs[offsets[i]:offsets[i + 1]].sort()
        else:
            for i in range(N):
                xi = pos[i, 0]; yi = pos[i, 1]; zi = pos[i, 2]
                c = cids[i]; cxi = c % ncell; cyi = (c // ncell) % ncell; czi = c // (ncell * ncell)
                pos_w = offsets[i]
                for dzc in range(-1, 2):
                    nz = (czi + dzc) % ncell
                    for dyc in range(-1, 2):
                        ny = (cyi + dyc) % ncell
                        for dxc in range(-1, 2):
                            nx = (cxi + dxc) % ncell
                            k = head[(nz * ncell + ny) * ncell + nx]
                            while k != -1:
                                if k != i:
                                    dx = pos[k, 0] - xi
                                    if dx > halfL: dx -= L
                                    elif dx < -halfL: dx += L
                                    dy = pos[k, 1] - yi
                                    if dy > halfL: dy -= L
                                    elif dy < -halfL: dy += L
                                    dz = pos[k, 2] - zi
                                    if dz > halfL: dz -= L
                                    elif dz < -halfL: dz += L
                                    if dx * dx + dy * dy + dz * dz < rc_list2:
                                        nbrs[pos_w] = k; pos_w += 1
                                k = nxt[k]
                nbrs[offsets[i]:offsets[i + 1]].sort()
        return offsets, nbrs

    @njit
    def _contractions_nb(z, pi, pj, dr, p1, p2, p3, p4):
        N, dim = z.shape
        kappa = 0.0
        tau = 0.0
        chi = 0.0
        Hz = np.zeros((N, dim), dtype=np.float64)
        Tzz = np.zeros((N, dim), dtype=np.float64)
        for m in range(len(pi)):
            i = pi[m]; j = pj[m]
            rx = dr[m, 0]; ry = dr[m, 1]
            zx = z[j, 0] - z[i, 0]; zy = z[j, 1] - z[i, 1]
            a = rx * zx + ry * zy
            b = zx * zx + zy * zy
            rz = 0.0; zz = 0.0
            if dim == 3:
                rz = dr[m, 2]; zz = z[j, 2] - z[i, 2]
                a += rz * zz
                b += zz * zz
            q1 = p1[m]; q2 = p2[m]; q3 = p3[m]; q4 = p4[m]
            a2 = a * a
            kappa += q2 * a2 + q1 * b
            tau += q3 * a2 * a + 3.0 * q2 * a * b
            chi += q4 * a2 * a2 + 6.0 * q3 * a2 * b + 3.0 * q2 * b * b
            q2a = q2 * a
            hx = q2a * rx + q1 * zx
            hy = q2a * ry + q1 * zy
            Hz[j, 0] += hx; Hz[j, 1] += hy
            Hz[i, 0] -= hx; Hz[i, 1] -= hy
            cr = q3 * a2 + q2 * b
            cz = 2.0 * q2a
            tx = cr * rx + cz * zx
            ty = cr * ry + cz * zy
            Tzz[j, 0] += tx; Tzz[j, 1] += ty
            Tzz[i, 0] -= tx; Tzz[i, 1] -= ty
            if dim == 3:
                hz = q2a * rz + q1 * zz
                Hz[j, 2] += hz; Hz[i, 2] -= hz
                tz = cr * rz + cz * zz
                Tzz[j, 2] += tz; Tzz[i, 2] -= tz
        return kappa, tau, chi, Hz, Tzz

    @njit
    def _swap_mc_nb(pos, lam, L, T, n_sweeps, dr_max, p_swap, st_arr):
        N, dim = pos.shape
        invT = 1.0 / T
        halfL = 0.5 * L
        st = st_arr[0]
        skin = 0.85
        rc_list = RC_MAX + skin
        rc_list2 = rc_list * rc_list
        rc_max2 = RC_MAX * RC_MAX
        disp_thresh2 = (0.48 * skin) ** 2

        for i in range(N):
            for a in range(dim):
                pos[i, a] -= np.floor(pos[i, a] / L) * L
        ref = pos.copy()
        offsets, nbrs = _build_verlet_nb(pos, L, rc_list2, dim)

        acc_d = 0; try_d = 0; acc_s = 0; try_s = 0
        for _ in range(n_sweeps * N):
            st, z = _sm64_next_nb(st)
            u = float(z >> np.uint64(11)) * _INV_2_53
            if u < p_swap:
                try_s += 1
                st, z = _sm64_next_nb(st); i = np.int64(z % np.uint64(N))
                st, z = _sm64_next_nb(st); j = np.int64(z % np.uint64(N - 1))
                if j >= i: j += 1
                li = lam[i]; lj = lam[j]
                if li == lj:
                    acc_s += 1
                    continue
                dE = 0.0
                xi = pos[i, 0]; yi = pos[i, 1]
                zi = pos[i, 2] if dim == 3 else 0.0
                for idx in range(offsets[i], offsets[i + 1]):
                    k = nbrs[idx]
                    if k == j: continue
                    dx = pos[k, 0] - xi
                    if dx > halfL: dx -= L
                    elif dx < -halfL: dx += L
                    dy = pos[k, 1] - yi
                    if dy > halfL: dy -= L
                    elif dy < -halfL: dy += L
                    r2 = dx * dx + dy * dy
                    if dim == 3:
                        dz = pos[k, 2] - zi
                        if dz > halfL: dz -= L
                        elif dz < -halfL: dz += L
                        r2 += dz * dz
                    if r2 < rc_max2:
                        lk = lam[k]
                        dE += _pair_energy_nb(r2, lj, lk) - _pair_energy_nb(r2, li, lk)
                xj = pos[j, 0]; yj = pos[j, 1]
                zj = pos[j, 2] if dim == 3 else 0.0
                for idx in range(offsets[j], offsets[j + 1]):
                    k = nbrs[idx]
                    if k == i: continue
                    dx = pos[k, 0] - xj
                    if dx > halfL: dx -= L
                    elif dx < -halfL: dx += L
                    dy = pos[k, 1] - yj
                    if dy > halfL: dy -= L
                    elif dy < -halfL: dy += L
                    r2 = dx * dx + dy * dy
                    if dim == 3:
                        dz = pos[k, 2] - zj
                        if dz > halfL: dz -= L
                        elif dz < -halfL: dz += L
                        r2 += dz * dz
                    if r2 < rc_max2:
                        lk = lam[k]
                        dE += _pair_energy_nb(r2, li, lk) - _pair_energy_nb(r2, lj, lk)
                accept = False
                if dE <= 0.0:
                    accept = True
                else:
                    st, z = _sm64_next_nb(st)
                    if float(z >> np.uint64(11)) * _INV_2_53 < np.exp(-dE * invT):
                        accept = True
                if accept:
                    lam[i] = lj; lam[j] = li; acc_s += 1
            else:
                try_d += 1
                st, z = _sm64_next_nb(st); i = np.int64(z % np.uint64(N))
                ox = pos[i, 0]; oy = pos[i, 1]
                st, z = _sm64_next_nb(st); nxp = ox + (2.0 * float(z >> np.uint64(11)) * _INV_2_53 - 1.0) * dr_max
                st, z = _sm64_next_nb(st); nyp = oy + (2.0 * float(z >> np.uint64(11)) * _INV_2_53 - 1.0) * dr_max
                if nxp < 0.0: nxp += L
                elif nxp >= L: nxp -= L
                if nyp < 0.0: nyp += L
                elif nyp >= L: nyp -= L
                oz = 0.0; nzp = 0.0
                if dim == 3:
                    oz = pos[i, 2]
                    st, z = _sm64_next_nb(st); nzp = oz + (2.0 * float(z >> np.uint64(11)) * _INV_2_53 - 1.0) * dr_max
                    if nzp < 0.0: nzp += L
                    elif nzp >= L: nzp -= L
                li = lam[i]
                dE = 0.0
                for idx in range(offsets[i], offsets[i + 1]):
                    k = nbrs[idx]
                    xk = pos[k, 0]; yk = pos[k, 1]
                    dx0 = xk - ox
                    if dx0 > halfL: dx0 -= L
                    elif dx0 < -halfL: dx0 += L
                    dy0 = yk - oy
                    if dy0 > halfL: dy0 -= L
                    elif dy0 < -halfL: dy0 += L
                    r2_old = dx0 * dx0 + dy0 * dy0
                    dx1 = xk - nxp
                    if dx1 > halfL: dx1 -= L
                    elif dx1 < -halfL: dx1 += L
                    dy1 = yk - nyp
                    if dy1 > halfL: dy1 -= L
                    elif dy1 < -halfL: dy1 += L
                    r2_new = dx1 * dx1 + dy1 * dy1
                    if dim == 3:
                        zk = pos[k, 2]
                        dz0 = zk - oz
                        if dz0 > halfL: dz0 -= L
                        elif dz0 < -halfL: dz0 += L
                        r2_old += dz0 * dz0
                        dz1 = zk - nzp
                        if dz1 > halfL: dz1 -= L
                        elif dz1 < -halfL: dz1 += L
                        r2_new += dz1 * dz1
                    lk = lam[k]
                    if r2_new < rc_max2:
                        dE += _pair_energy_nb(r2_new, li, lk)
                    if r2_old < rc_max2:
                        dE -= _pair_energy_nb(r2_old, li, lk)
                accept = False
                if dE <= 0.0:
                    accept = True
                else:
                    st, z = _sm64_next_nb(st)
                    if float(z >> np.uint64(11)) * _INV_2_53 < np.exp(-dE * invT):
                        accept = True
                if accept:
                    acc_d += 1
                    pos[i, 0] = nxp; pos[i, 1] = nyp
                    if dim == 3:
                        pos[i, 2] = nzp
                    ddx = nxp - ref[i, 0]
                    if ddx > halfL: ddx -= L
                    elif ddx < -halfL: ddx += L
                    ddy = nyp - ref[i, 1]
                    if ddy > halfL: ddy -= L
                    elif ddy < -halfL: ddy += L
                    dr2 = ddx * ddx + ddy * ddy
                    if dim == 3:
                        ddz = nzp - ref[i, 2]
                        if ddz > halfL: ddz -= L
                        elif ddz < -halfL: ddz += L
                        dr2 += ddz * ddz
                    if dr2 > disp_thresh2:
                        ref[:] = pos
                        offsets, nbrs = _build_verlet_nb(pos, L, rc_list2, dim)
        st_arr[0] = st
        return acc_d / max(1, try_d), acc_s / max(1, try_s)

    @njit
    def _build_pairs_le_nb(pos, lam, L, gamma, skin):
        N, dim = pos.shape
        invL = 1.0 / L
        xc_s = XC + skin
        rc_max_s = xc_s * LAM_MAX
        ncell = int(L / rc_max_s)

        max_p = N * (24 if dim == 2 else 60)
        pi = np.empty(max_p, dtype=np.int32)
        pj = np.empty(max_p, dtype=np.int32)
        lij_out = np.empty(max_p, dtype=np.float64)
        cnt = 0

        if dim == 2 and ncell >= 4:
            # O(N) cell list in 2D under Lees-Edwards PBC
            cell_size = L / ncell
            ncells = ncell * ncell
            head = np.full(ncells, -1, dtype=np.int32)
            nxt = np.full(N, -1, dtype=np.int32)
            cxs = np.empty(N, dtype=np.int32)
            cys = np.empty(N, dtype=np.int32)
            for i in range(N):
                cy_w = np.floor(pos[i, 1] * invL)
                yi = pos[i, 1] - cy_w * L
                xi = pos[i, 0] - cy_w * gamma * L
                xi -= np.floor(xi * invL) * L
                cx = int(xi / cell_size)
                if cx >= ncell: cx = ncell - 1
                elif cx < 0: cx = 0
                cy = int(yi / cell_size)
                if cy >= ncell: cy = ncell - 1
                elif cy < 0: cy = 0
                cxs[i] = cx; cys[i] = cy
                c = cy * ncell + cx
                nxt[i] = head[c]
                head[c] = i
            # Shear shift in cell units across y-boundary
            g_wrap = gamma - np.floor(gamma)
            sh_cells = int(np.floor(g_wrap * ncell))
            for i in range(N):
                xi = pos[i, 0]; yi = pos[i, 1]; li = lam[i]
                cxi = cxs[i]; cyi = cys[i]
                for dyc in range(-1, 2):
                    ry = cyi + dyc
                    if ry < 0:
                        ny = ncell - 1
                        # j near y=L, i near y=0 => cy=+1 => x_j ~ x_i + gamma*L
                        x_lo = sh_cells - 1; x_hi = sh_cells + 2
                    elif ry >= ncell:
                        ny = 0
                        # j near y=0, i near y=L => cy=-1 => x_j ~ x_i - gamma*L
                        x_lo = -sh_cells - 2; x_hi = -sh_cells + 1
                    else:
                        ny = ry
                        x_lo = -1; x_hi = 1
                    for dxc in range(x_lo, x_hi + 1):
                        nx = (cxi + dxc) % ncell
                        j = head[ny * ncell + nx]
                        while j != -1:
                            if j > i:
                                dy = pos[j, 1] - yi
                                cy = np.round(dy * invL)
                                dy -= cy * L
                                dx = pos[j, 0] - xi - cy * gamma * L
                                dx -= np.round(dx * invL) * L
                                r2 = dx * dx + dy * dy
                                lj = lam[j]
                                lij = 0.5 * (li + lj) * (1.0 - N_ADD * abs(li - lj))
                                rc = xc_s * lij
                                if r2 < rc * rc:
                                    if cnt >= max_p:
                                        new_max = max_p * 2
                                        pi2 = np.empty(new_max, dtype=np.int32)
                                        pj2 = np.empty(new_max, dtype=np.int32)
                                        l2 = np.empty(new_max, dtype=np.float64)
                                        pi2[:cnt] = pi[:cnt]; pj2[:cnt] = pj[:cnt]; l2[:cnt] = lij_out[:cnt]
                                        pi = pi2; pj = pj2; lij_out = l2; max_p = new_max
                                    pi[cnt] = i; pj[cnt] = j; lij_out[cnt] = lij
                                    cnt += 1
                            j = nxt[j]
            return pi[:cnt], pj[:cnt], lij_out[:cnt]

        for i in range(N):
            xi = pos[i, 0]; yi = pos[i, 1]
            zi = pos[i, 2] if dim == 3 else 0.0
            li = lam[i]
            for j in range(i + 1, N):
                dy = pos[j, 1] - yi
                cy = np.round(dy * invL)
                dy -= cy * L
                dx = pos[j, 0] - xi - cy * gamma * L
                dx -= np.round(dx * invL) * L
                r2 = dx * dx + dy * dy
                if dim == 3:
                    dz = pos[j, 2] - zi
                    dz -= np.round(dz * invL) * L
                    r2 += dz * dz
                lj = lam[j]
                lij = 0.5 * (li + lj) * (1.0 - N_ADD * abs(li - lj))
                rc = xc_s * lij
                if r2 < rc * rc:
                    if cnt >= max_p:
                        new_max = max_p * 2
                        pi2 = np.empty(new_max, dtype=np.int32)
                        pj2 = np.empty(new_max, dtype=np.int32)
                        l2 = np.empty(new_max, dtype=np.float64)
                        pi2[:cnt] = pi[:cnt]; pj2[:cnt] = pj[:cnt]; l2[:cnt] = lij_out[:cnt]
                        pi = pi2; pj = pj2; lij_out = l2; max_p = new_max
                    pi[cnt] = i; pj[cnt] = j; lij_out[cnt] = lij
                    cnt += 1
        return pi[:cnt], pj[:cnt], lij_out[:cnt]

    @njit
    def _kt_only_nb(z, pi, pj, dr, p1, p2, p3):
        dim = z.shape[1]
        kappa = 0.0
        tau = 0.0
        for m in range(len(pi)):
            i = pi[m]; j = pj[m]
            zx = z[j, 0] - z[i, 0]; zy = z[j, 1] - z[i, 1]
            a = dr[m, 0] * zx + dr[m, 1] * zy
            b = zx * zx + zy * zy
            if dim == 3:
                zz = z[j, 2] - z[i, 2]
                a += dr[m, 2] * zz
                b += zz * zz
            q1 = p1[m]; q2 = p2[m]; q3 = p3[m]
            a2 = a * a
            kappa += q2 * a2 + q1 * b
            tau += q3 * a2 * a + 3.0 * q2 * a * b
        return kappa, tau

    @njit
    def _efs_pairs_nb(pos, L, gamma, pi, pj, lij):
        N, dim = pos.shape
        invL = 1.0 / L
        F = np.zeros((N, dim), dtype=np.float64)
        U = 0.0
        sig_sum = 0.0
        for m in range(len(pi)):
            i = pi[m]; j = pj[m]
            dy = pos[j, 1] - pos[i, 1]
            cy = np.round(dy * invL)
            dy -= cy * L
            dx = pos[j, 0] - pos[i, 0] - cy * gamma * L
            dx -= np.round(dx * invL) * L
            r2 = dx * dx + dy * dy
            dz = 0.0
            if dim == 3:
                dz = pos[j, 2] - pos[i, 2]
                dz -= np.round(dz * invL) * L
                r2 += dz * dz
            il2 = 1.0 / (lij[m] * lij[m])
            v = r2 * il2
            if v < XC2:
                iv = 1.0 / v
                iv2 = iv * iv
                iv5 = iv2 * iv2 * iv
                U += iv5 + C0 + v * (C2 + v * (C4 + v * C6))
                p1 = (2.0 * il2) * (-5.0 * iv5 * iv + C2 + v * (2.0 * C4 + 3.0 * C6 * v))
                fx = p1 * dx; fy = p1 * dy
                F[i, 0] += fx; F[i, 1] += fy
                F[j, 0] -= fx; F[j, 1] -= fy
                if dim == 3:
                    fz = p1 * dz
                    F[i, 2] += fz; F[j, 2] -= fz
                sig_sum += p1 * dx * dy
        vol = L * L if dim == 2 else L * L * L
        return U, F, sig_sum / vol

    @njit
    def _fire_minimize_nb(pos, lam, L, gamma, gtol, maxiter, skin):
        N, dim = pos.shape
        p = pos.copy()
        # Wrap LE
        for i in range(N):
            cy = np.floor(p[i, 1] / L)
            p[i, 1] -= cy * L
            p[i, 0] -= cy * gamma * L
            p[i, 0] -= np.floor(p[i, 0] / L) * L
            if dim == 3:
                p[i, 2] -= np.floor(p[i, 2] / L) * L
        ref = p.copy()
        pi, pj, lij = _build_pairs_le_nb(p, lam, L, gamma, skin)
        thresh2 = (0.45 * skin) ** 2
        vel = np.zeros((N, dim), dtype=np.float64)

        dt = 0.005
        dt_max = 0.05
        dt_min = 1e-5
        alpha = 0.25
        alpha0 = 0.25
        f_inc = 1.1
        f_dec = 0.5
        f_alpha = 0.99
        n_min = 5
        n_pos = 0

        U, F, sig = _efs_pairs_nb(p, L, gamma, pi, pj, lij)
        fm = 0.0
        for i in range(N):
            for a in range(dim):
                v_a = abs(F[i, a])
                if v_a > fm: fm = v_a
        if fm <= gtol:
            return p, U, F, sig, fm

        for _ in range(maxiter):
            # Velocity Verlet half-step + FIRE2 mixing
            P = 0.0
            v2 = 0.0
            f2 = 0.0
            for i in range(N):
                for a in range(dim):
                    P += vel[i, a] * F[i, a]
                    v2 += vel[i, a] * vel[i, a]
                    f2 += F[i, a] * F[i, a]
            if P > 0.0:
                n_pos += 1
                if n_pos > n_min:
                    dt = min(dt * f_inc, dt_max)
                    alpha *= f_alpha
                scale = alpha * np.sqrt(v2 / max(f2, 1e-30))
                om_a = 1.0 - alpha
                for i in range(N):
                    for a in range(dim):
                        vel[i, a] = om_a * vel[i, a] + scale * F[i, a]
            else:
                n_pos = 0
                dt = max(dt * f_dec, dt_min)
                alpha = alpha0
                for i in range(N):
                    for a in range(dim):
                        vel[i, a] = 0.0

            # Euler-semi-implicit step (clamped max displacement per step <= 0.05)
            max_step2 = 0.0
            for i in range(N):
                s2 = 0.0
                for a in range(dim):
                    vel[i, a] += dt * F[i, a]
                    d_a = dt * vel[i, a]
                    s2 += d_a * d_a
                if s2 > max_step2: max_step2 = s2
            clamp = 1.0
            if max_step2 > 0.0025:
                clamp = 0.05 / np.sqrt(max_step2)
            need_rebuild = False
            for i in range(N):
                dr2 = 0.0
                for a in range(dim):
                    p[i, a] += clamp * dt * vel[i, a]
                    da = p[i, a] - ref[i, a]
                    dr2 += da * da
                if dr2 > thresh2:
                    need_rebuild = True
            if need_rebuild:
                for i in range(N):
                    cy = np.floor(p[i, 1] / L)
                    p[i, 1] -= cy * L
                    p[i, 0] -= cy * gamma * L
                    p[i, 0] -= np.floor(p[i, 0] / L) * L
                    if dim == 3:
                        p[i, 2] -= np.floor(p[i, 2] / L) * L
                ref[:] = p
                pi, pj, lij = _build_pairs_le_nb(p, lam, L, gamma, skin)
            U, F, sig = _efs_pairs_nb(p, L, gamma, pi, pj, lij)
            fm = 0.0
            for i in range(N):
                for a in range(dim):
                    v_a = abs(F[i, a])
                    if v_a > fm: fm = v_a
            if fm <= gtol:
                break
        # Final wrap
        for i in range(N):
            cy = np.floor(p[i, 1] / L)
            p[i, 1] -= cy * L
            p[i, 0] -= cy * gamma * L
            p[i, 0] -= np.floor(p[i, 0] / L) * L
            if dim == 3:
                p[i, 2] -= np.floor(p[i, 2] / L) * L
        return p, U, F, sig, fm


def swap_mc(pos, lam, L, T, n_sweeps, dr_max, p_swap, seed_u64, use_numba=True):
    """Run Swap-MC in 2D or 3D. Modifies pos and lam in-place; returns (next_st, acc_d, acc_s)."""
    if use_numba and HAS_NUMBA:
        st_arr = np.array([np.uint64(int(seed_u64) & _U64_MASK)], dtype=np.uint64)
        ad, asw = _swap_mc_nb(pos, lam, float(L), float(T), int(n_sweeps), float(dr_max), float(p_swap), st_arr)
        return int(st_arr[0]), float(ad), float(asw)
    return _swap_mc_pure(pos, lam, float(L), float(T), int(n_sweeps), float(dr_max), float(p_swap), int(seed_u64))


# =============================================================================
# PAIR LISTS, ENERGY, FORCES, AND EXACT ANALYTICAL TENSORS (2D & 3D)
# =============================================================================

def build_pair_list(pos, lam, L, gamma, skin=0.0, use_numba=False):
    if use_numba and HAS_NUMBA:
        return _build_pairs_le_nb(pos, lam, float(L), float(gamma), float(skin))
    N, dim = pos.shape
    dr = pos[None, :, :] - pos[:, None, :]
    cy = np.round(dr[:, :, 1] / L)
    dr[:, :, 1] -= cy * L
    dr[:, :, 0] -= cy * gamma * L
    dr[:, :, 0] -= np.round(dr[:, :, 0] / L) * L
    if dim == 3:
        dr[:, :, 2] -= np.round(dr[:, :, 2] / L) * L
    r2 = np.sum(dr * dr, axis=2)
    lij = 0.5 * (lam[:, None] + lam[None, :]) * (1.0 - N_ADD * np.abs(lam[:, None] - lam[None, :]))
    rc2 = ((XC + skin) * lij) ** 2
    iu, ju = np.triu_indices(N, k=1)
    mask = r2[iu, ju] < rc2[iu, ju]
    pi = iu[mask].astype(np.int32)
    pj = ju[mask].astype(np.int32)
    return pi, pj, lij[pi, pj]


def energy_forces_stress_from_pairs(pos, L, gamma, pi, pj, lij, use_numba=False):
    if use_numba and HAS_NUMBA:
        return _efs_pairs_nb(pos, float(L), float(gamma), pi, pj, lij)
    N, dim = pos.shape
    dr = pos[pj] - pos[pi]
    cy = np.round(dr[:, 1] / L)
    dr[:, 1] -= cy * L
    dr[:, 0] -= cy * gamma * L
    dr[:, 0] -= np.round(dr[:, 0] / L) * L
    if dim == 3:
        dr[:, 2] -= np.round(dr[:, 2] / L) * L
    inv_l2 = 1.0 / (lij * lij)
    v = np.sum(dr * dr, axis=1) * inv_l2
    act = v < XC2
    if not np.any(act):
        return 0.0, np.zeros((N, dim), dtype=np.float64), 0.0
    pa = pi[act]; pb = pj[act]
    dra = dr[act]; va = v[act]; il2a = inv_l2[act]
    iv = 1.0 / va
    U = float(np.sum(iv ** 5 + C0 + va * (C2 + va * (C4 + va * C6))))
    p1 = (2.0 * il2a) * (-5.0 * (iv ** 6) + C2 + va * (2.0 * C4 + 3.0 * C6 * va))
    f_pair = p1[:, None] * dra
    F = np.zeros((N, dim), dtype=np.float64)
    for a in range(dim):
        np.add.at(F[:, a], pa, f_pair[:, a])
        np.add.at(F[:, a], pb, -f_pair[:, a])
    vol = L ** dim
    sigma = float(np.sum(p1 * dra[:, 0] * dra[:, 1])) / vol
    return U, F, sigma


def energy_forces_stress(pos, lam, L, gamma, use_numba=False):
    pi, pj, lij = build_pair_list(pos, lam, L, gamma, skin=0.0, use_numba=use_numba)
    return energy_forces_stress_from_pairs(pos, L, gamma, pi, pj, lij, use_numba=use_numba)


def precompute_tensors(pos, lam, L, gamma, use_numba=False):
    """Exact pair derivatives p1..p4 (in w = r^2/2), affine force g_gamma, and G_Born (2D & 3D)."""
    N, dim = pos.shape
    pi, pj, lij = build_pair_list(pos, lam, L, gamma, skin=0.0, use_numba=use_numba)
    dr = pos[pj] - pos[pi]
    cy = np.round(dr[:, 1] / L)
    dr[:, 1] -= cy * L
    dr[:, 0] -= cy * gamma * L
    dr[:, 0] -= np.round(dr[:, 0] / L) * L
    if dim == 3:
        dr[:, 2] -= np.round(dr[:, 2] / L) * L
    inv_l2 = 1.0 / (lij * lij)
    v = np.sum(dr * dr, axis=1) * inv_l2
    iv = 1.0 / v
    s1 = 2.0 * inv_l2
    s2 = s1 * s1
    s3 = s2 * s1
    s4 = s2 * s2
    p1 = s1 * (-5.0 * (iv ** 6) + C2 + v * (2.0 * C4 + 3.0 * C6 * v))
    p2 = s2 * (30.0 * (iv ** 7) + 2.0 * C4 + 6.0 * C6 * v)
    p3 = s3 * (-210.0 * (iv ** 8) + 6.0 * C6)
    p4 = s4 * (1680.0 * (iv ** 9))
    xy = dr[:, 0] * dr[:, 1]
    g_gamma = np.zeros((N, dim), dtype=np.float64)
    g_pair = (p2 * xy)[:, None] * dr
    g_pair[:, 0] += p1 * dr[:, 1]
    g_pair[:, 1] += p1 * dr[:, 0]
    for a in range(dim):
        np.add.at(g_gamma[:, a], pj, g_pair[:, a])
        np.add.at(g_gamma[:, a], pi, -g_pair[:, a])
    vol = L ** dim
    born_G = float(np.sum(p2 * xy * xy + p1 * dr[:, 1] * dr[:, 1])) / vol
    return pi, pj, dr, p1, p2, p3, p4, g_gamma, born_G


def contractions(z, pi, pj, dr, p1, p2, p3, p4, use_numba=False):
    """Exact kappa, tau, chi, H*z, and U^(3):z*z for unit vector z (N, dim)."""
    if use_numba and HAS_NUMBA:
        return _contractions_nb(z, pi, pj, dr, p1, p2, p3, p4)
    N, dim = z.shape
    dz = z[pj] - z[pi]
    a = np.sum(dr * dz, axis=1)
    b = np.sum(dz * dz, axis=1)
    kappa = float(np.sum(p2 * a * a + p1 * b))
    tau = float(np.sum(p3 * (a ** 3) + 3.0 * p2 * a * b))
    chi = float(np.sum(p4 * (a ** 4) + 6.0 * p3 * (a ** 2) * b + 3.0 * p2 * (b ** 2)))
    Hz = np.zeros((N, dim), dtype=np.float64)
    h_pair = (p2 * a)[:, None] * dr + p1[:, None] * dz
    Tzz = np.zeros((N, dim), dtype=np.float64)
    cr = p3 * a * a + p2 * b
    cz = 2.0 * p2 * a
    t_pair = cr[:, None] * dr + cz[:, None] * dz
    for ax in range(dim):
        np.add.at(Hz[:, ax], pj, h_pair[:, ax])
        np.add.at(Hz[:, ax], pi, -h_pair[:, ax])
        np.add.at(Tzz[:, ax], pj, t_pair[:, ax])
        np.add.at(Tzz[:, ax], pi, -t_pair[:, ax])
    return kappa, tau, chi, Hz, Tzz


def build_hessian(N, dim, pi, pj, dr, p1, p2):
    """Build exact sparse CSR Hessian matrix of shape (dim*N, dim*N)."""
    n_p = len(pi)
    # Pair d x d block: h_{ab} = p2 * r_a * r_b + p1 * delta_{ab}
    blocks = p2[:, None, None] * (dr[:, :, None] * dr[:, None, :])
    for a in range(dim):
        blocks[:, a, a] += p1
    diag = np.zeros((N, dim, dim), dtype=np.float64)
    for a in range(dim):
        for b in range(dim):
            np.add.at(diag[:, a, b], pi, blocks[:, a, b])
            np.add.at(diag[:, a, b], pj, blocks[:, a, b])

    idx = np.arange(N, dtype=np.int32)
    rows_list, cols_list, vals_list = [], [], []
    for a in range(dim):
        for b in range(dim):
            rows_list.append(dim * idx + a)
            cols_list.append(dim * idx + b)
            vals_list.append(diag[:, a, b])
            rows_list.append(dim * pi + a)
            cols_list.append(dim * pj + b)
            vals_list.append(-blocks[:, a, b])
            rows_list.append(dim * pj + a)
            cols_list.append(dim * pi + b)
            vals_list.append(-blocks[:, a, b])
    rows = np.concatenate(rows_list)
    cols = np.concatenate(cols_list)
    vals = np.concatenate(vals_list)
    return sparse.coo_matrix((vals, (rows, cols)), shape=(dim * N, dim * N)).tocsr()


def compute_psi6(pos, lam, L, gamma=0.0):
    """Compute global hexatic bond-orientational order parameter |psi_6| in 2D."""
    N = pos.shape[0]
    pi, pj, _ = build_pair_list(pos, lam, L, gamma, skin=0.0, use_numba=False)
    dr = min_image_vec(pos[pj] - pos[pi], L, gamma)
    ang = np.arctan2(dr[:, 1], dr[:, 0])
    e6 = np.exp(6j * ang)
    s_re = np.zeros(N, dtype=np.float64)
    s_im = np.zeros(N, dtype=np.float64)
    cnt = np.zeros(N, dtype=np.int32)
    np.add.at(s_re, pi, e6.real); np.add.at(s_im, pi, e6.imag); np.add.at(cnt, pi, 1)
    # Reverse angle adds pi -> exp(6i*(theta+pi)) = exp(6i*theta)
    np.add.at(s_re, pj, e6.real); np.add.at(s_im, pj, e6.imag); np.add.at(cnt, pj, 1)
    valid = cnt > 0
    psi_i = np.zeros(N, dtype=np.complex128)
    psi_i[valid] = (s_re[valid] + 1j * s_im[valid]) / cnt[valid]
    return float(np.abs(np.mean(psi_i)))


# =============================================================================
# ENERGY MINIMIZATION (FIRE + L-BFGS-B + EXACT-HESSIAN NEWTON POLISH)
# =============================================================================

def _fire_minimize_pure(pos, lam, L, gamma, gtol, maxiter, skin):
    """Exact pure-NumPy FIRE2.0 minimizer matching _fire_minimize_nb."""
    N, dim = pos.shape
    p = wrap_le(pos, L, gamma)
    ref = p.copy()
    pi, pj, lij = build_pair_list(p, lam, L, gamma, skin=skin, use_numba=False)
    thresh2 = (0.45 * skin) ** 2
    vel = np.zeros((N, dim), dtype=np.float64)

    dt = 0.005
    dt_max = 0.05
    dt_min = 1e-5
    alpha = 0.25
    alpha0 = 0.25
    f_inc = 1.1
    f_dec = 0.5
    f_alpha = 0.99
    n_min = 5
    n_pos = 0

    U, F, sig = energy_forces_stress_from_pairs(p, L, gamma, pi, pj, lij, use_numba=False)
    fm = float(np.max(np.abs(F)))
    if fm <= gtol:
        return p, U, F, sig, fm

    for _ in range(maxiter):
        P = float(np.sum(vel * F))
        if P > 0.0:
            n_pos += 1
            if n_pos > n_min:
                dt = min(dt * f_inc, dt_max)
                alpha *= f_alpha
            v2 = float(np.sum(vel * vel))
            f2 = float(np.sum(F * F))
            scale = alpha * np.sqrt(v2 / max(f2, 1e-30))
            vel = (1.0 - alpha) * vel + scale * F
        else:
            n_pos = 0
            dt = max(dt * f_dec, dt_min)
            alpha = alpha0
            vel[:] = 0.0

        vel += dt * F
        step = dt * vel
        max_step2 = float(np.max(np.sum(step * step, axis=1)))
        clamp = 0.05 / np.sqrt(max_step2) if max_step2 > 0.0025 else 1.0
        p += clamp * step
        dp = p - ref
        if float(np.max(np.sum(dp * dp, axis=1))) > thresh2:
            p = wrap_le(p, L, gamma)
            ref = p.copy()
            pi, pj, lij = build_pair_list(p, lam, L, gamma, skin=skin, use_numba=False)
        U, F, sig = energy_forces_stress_from_pairs(p, L, gamma, pi, pj, lij, use_numba=False)
        fm = float(np.max(np.abs(F)))
        if fm <= gtol:
            break
    p = wrap_le(p, L, gamma)
    return p, U, F, sig, fm


def minimize_energy(pos, lam, L, gamma, gtol=1e-11, maxiter=4000, skin=0.35, use_numba=False):
    """Minimize potential energy to |F|_inf <= gtol under Lees-Edwards shear gamma."""
    N, dim = pos.shape
    p_cur = wrap_le(pos, L, gamma)

    if use_numba and HAS_NUMBA:
        p_cur, U, F, sig, fm = _fire_minimize_nb(
            p_cur, lam, float(L), float(gamma), float(max(gtol, 1e-8)), int(maxiter), float(skin)
        )
    else:
        p_cur, U, F, sig, fm = _fire_minimize_pure(
            p_cur, lam, float(L), float(gamma), float(max(gtol, 1e-8)), int(maxiter), float(skin)
        )

    if fm <= gtol:
        return p_cur, float(U), float(sig), float(fm)

    # Exact-Hessian Newton polish to reach machine-precision equilibrium
    for _ in range(6):
        if fm <= gtol:
            break
        pi, pj, dr, p1, p2, _, _, _, _ = precompute_tensors(p_cur, lam, L, gamma, use_numba=use_numba)
        H = build_hessian(N, dim, pi, pj, dr, p1, p2)
        try:
            lu = splu(H[dim:, dim:].tocsc())
            dx = np.zeros(dim * N, dtype=np.float64)
            dx[dim:] = lu.solve(F.ravel()[dim:])
            dx = dx.reshape(N, dim)
            dx -= dx.mean(axis=0, keepdims=True)
            if float(np.sum(F * dx)) <= 0.0 or np.max(np.abs(dx)) > 0.05:
                break
            p_try = wrap_le(p_cur + dx, L, gamma)
            Ut, Ft, sigt = energy_forces_stress(p_try, lam, L, gamma, use_numba=use_numba)
            fmt = float(np.max(np.abs(Ft)))
            if fmt < fm:
                p_cur, U, F, sig, fm = p_try, Ut, Ft, sigt, fmt
            else:
                break
        except Exception:
            break
    if fm <= max(gtol, 1e-10):
        return p_cur, float(U), float(sig), float(fm)

    # L-BFGS-B fallback (used only if FIRE+Newton stalls near a near-singular saddle)
    thresh2 = (0.45 * skin) ** 2
    state = {"ref": p_cur.copy(), "pairs": build_pair_list(p_cur, lam, L, gamma, skin=skin, use_numba=use_numba)}

    def fun_grad(x_flat):
        p = x_flat.reshape(N, dim)
        dp = p - state["ref"]
        if np.max(np.sum(dp * dp, axis=1)) > thresh2:
            state["ref"] = p.copy()
            state["pairs"] = build_pair_list(p, lam, L, gamma, skin=skin, use_numba=use_numba)
        pi_, pj_, lij_ = state["pairs"]
        U_, F_, _ = energy_forces_stress_from_pairs(p, L, gamma, pi_, pj_, lij_, use_numba=use_numba)
        return U_, -F_.ravel()

    for _ in range(3):
        state["ref"] = p_cur.copy()
        state["pairs"] = build_pair_list(p_cur, lam, L, gamma, skin=skin, use_numba=use_numba)
        res = minimize(
            fun_grad, p_cur.ravel(), jac=True, method="L-BFGS-B",
            options={"gtol": gtol, "ftol": 0.0, "maxiter": maxiter, "maxcor": 20},
        )
        p_cur = wrap_le(res.x.reshape(N, dim), L, gamma)
        U, F, sig = energy_forces_stress(p_cur, lam, L, gamma, use_numba=use_numba)
        fm = float(np.max(np.abs(F)))
        if fm <= max(gtol, 1e-10):
            return p_cur, float(U), float(sig), float(fm)

    # Final Newton polish
    for _ in range(5):
        if fm <= gtol:
            break
        pi, pj, dr, p1, p2, _, _, _, _ = precompute_tensors(p_cur, lam, L, gamma, use_numba=use_numba)
        H = build_hessian(N, dim, pi, pj, dr, p1, p2)
        try:
            lu = splu(H[dim:, dim:].tocsc())
            dx = np.zeros(dim * N, dtype=np.float64)
            dx[dim:] = lu.solve(F.ravel()[dim:])
            dx = dx.reshape(N, dim)
            dx -= dx.mean(axis=0, keepdims=True)
            if float(np.sum(F * dx)) <= 0.0 or np.max(np.abs(dx)) > 0.05:
                break
            p_try = wrap_le(p_cur + dx, L, gamma)
            Ut, Ft, sigt = energy_forces_stress(p_try, lam, L, gamma, use_numba=use_numba)
            fmt = float(np.max(np.abs(Ft)))
            if fmt < fm:
                p_cur, U, F, sig, fm = p_try, Ut, Ft, sigt, fmt
            else:
                break
        except Exception:
            break
    return p_cur, float(U), float(sig), float(fm)


# =============================================================================
# PINNED SPARSE-LU + WOODBURY LINEAR SOLVER & CUBIC-MODE SOLVER
# =============================================================================

class PinnedHessianSolver:
    """Particle-0 pinned sparse-LU solver for M_bare + k_b * U U^T via Woodbury identity."""

    def __init__(self, H_csr, N, dim):
        self.N = N
        self.dim = dim
        self.lu = splu(H_csr[dim:, dim:].tocsc())
        self.k_b = 0.0
        self.U_cols = []   # list of (dim*N,) spring vectors
        self.V_cols = []   # list of M_bare^{-1} u_r vectors
        self.U_mat = None  # (dim*N, m)
        self.V_mat = None  # (dim*N, m)
        self.C_mat = None  # (m, m) = k_b^{-1} I + U^T V

    def solve_bare(self, b):
        b_flat = b.ravel()
        y = np.zeros(self.dim * self.N, dtype=np.float64)
        y[self.dim:] = self.lu.solve(b_flat[self.dim:])
        y = y.reshape(self.N, self.dim)
        y -= y.mean(axis=0, keepdims=True)
        return y

    def clear_springs(self):
        self.k_b = 0.0
        self.U_cols = []
        self.V_cols = []
        self.U_mat = None
        self.V_mat = None
        self.C_mat = None

    def add_spring(self, u_vec, k_b):
        """Add rank-1 Hookean spring k_b * u_vec u_vec^T (u_vec zero-sum, shape (N, dim) or (dim*N,))."""
        u_flat = u_vec.ravel().astype(np.float64)
        v_flat = self.solve_bare(u_flat).ravel()
        self.k_b = float(k_b)
        self.U_cols.append(u_flat)
        self.V_cols.append(v_flat)
        self.U_mat = np.column_stack(self.U_cols)
        self.V_mat = np.column_stack(self.V_cols)
        m = len(self.U_cols)
        self.C_mat = (1.0 / self.k_b) * np.eye(m, dtype=np.float64) + (self.U_mat.T @ self.V_mat)

    def solve_bias(self, b):
        y0 = self.solve_bare(b)
        if self.U_mat is None:
            return y0
        rhs = self.U_mat.T @ y0.ravel()
        w = np.linalg.solve(self.C_mat, rhs)
        y = y0.ravel() - self.V_mat @ w
        y = y.reshape(self.N, self.dim)
        y -= y.mean(axis=0, keepdims=True)
        return y

    def apply_bias_delta(self, z):
        """Return (delta_kappa, delta_Hz) contributed by biasing springs on z (N, dim)."""
        if self.U_mat is None:
            return 0.0, None
        proj = self.U_mat.T @ z.ravel()
        dk = float(self.k_b * np.dot(proj, proj))
        dHz = (self.k_b * (self.U_mat @ proj)).reshape(self.N, self.dim)
        return dk, dHz


def _kt_only(z, pi, pj, dr, p1, p2, p3, use_numba=False):
    if use_numba and HAS_NUMBA:
        return _kt_only_nb(z, pi, pj, dr, p1, p2, p3)
    dz = z[pj] - z[pi]
    a = np.sum(dr * dz, axis=1)
    b = np.sum(dz * dz, axis=1)
    kappa = float(np.sum(p2 * a * a + p1 * b))
    tau = float(np.sum(p3 * (a ** 3) + 3.0 * p2 * a * b))
    return kappa, tau


def solve_cubic_mode(z0, solver, pi, pj, dr, p1, p2, p3, p4,
                     biased=False, tol=1e-8, max_iter=80, use_numba=False):
    """M_bias^{-1}-preconditioned Armijo descent on L(z) = 0.5*ln(kappa) - (1/3)*ln(|tau|)."""
    z = z0.copy()
    z -= z.mean(axis=0, keepdims=True)
    nrm = float(np.linalg.norm(z))
    if nrm < 1e-30:
        return z, 0.0, 0.0, 0.0, 1e9, False
    z /= nrm

    kappa, tau, chi, Hz, Tzz = contractions(z, pi, pj, dr, p1, p2, p3, p4, use_numba=use_numba)
    has_bias = bool(biased and solver.U_mat is not None)
    if has_bias:
        dk, dHz = solver.apply_bias_delta(z)
        kappa_b = kappa + dk
        Hz_b = Hz + dHz
    else:
        kappa_b = kappa
        Hz_b = Hz
    if kappa_b <= 1e-14 or abs(tau) <= 1e-20:
        return z, kappa, tau, chi, 1e9, False

    L_val = 0.5 * np.log(kappa_b) - (1.0 / 3.0) * np.log(abs(tau))
    res = 1e9
    for _ in range(max_iter):
        ratio = kappa_b / tau
        res = float(np.linalg.norm(Hz_b - ratio * Tzz) / max(float(np.linalg.norm(Hz_b)), 1e-30))
        if res < tol:
            return z, kappa, tau, chi, res, True
        y = solver.solve_bias(Tzz) if has_bias else solver.solve_bare(Tzz)
        gp = -max((kappa_b * float(np.sum(Tzz * y))) / (tau * tau) - 1.0, 0.0)
        p = ratio * y - z
        alpha = 1.0
        accepted = False
        for _ in range(18):
            zt = z + alpha * p
            zt -= zt.mean(axis=0, keepdims=True)
            zt /= np.linalg.norm(zt)
            kt, tt = _kt_only(zt, pi, pj, dr, p1, p2, p3, use_numba=use_numba)
            if has_bias:
                proj = solver.U_mat.T @ zt.ravel()
                kbt = kt + float(solver.k_b * np.dot(proj, proj))
            else:
                kbt = kt
            if kbt > 1e-14 and abs(tt) > 1e-20:
                Lt = 0.5 * np.log(kbt) - (1.0 / 3.0) * np.log(abs(tt))
                if Lt <= L_val + 1e-4 * alpha * gp:
                    kt, tt, ct, Hzt, Tzzt = contractions(zt, pi, pj, dr, p1, p2, p3, p4, use_numba=use_numba)
                    if has_bias:
                        dkt, dHzt = solver.apply_bias_delta(zt)
                        kbt = kt + dkt; Hzbt = Hzt + dHzt
                    else:
                        kbt = kt; Hzbt = Hzt
                    z, kappa, tau, chi, Hz, Tzz = zt, kt, tt, ct, Hzt, Tzzt
                    kappa_b, Hz_b, L_val = kbt, Hzbt, Lt
                    accepted = True
                    break
            alpha *= 0.5
        if not accepted:
            break
    return z, kappa, tau, chi, res, (res < 1e-6)


# =============================================================================
# TWO-STAGE HALO-FREE CUBIC-MODE CATALOG EXTRACTION (RICHARD ET AL. 2023)
# =============================================================================

def _mode_core_particle(z):
    amp2 = np.sum(z * z, axis=1)
    return int(np.argmax(amp2))


def _mode_participation_number(z):
    amp2 = np.sum(z * z, axis=1)
    s4 = float(np.sum(amp2 * amp2))
    return 1.0 / max(s4, 1e-30)


def _strongest_longitudinal_pair(z, pi, pj, dr):
    """Find interacting pair (i, j) with largest relative longitudinal displacement."""
    dz = z[pj] - z[pi]
    r_norm = np.sqrt(np.sum(dr * dr, axis=1))
    long_disp = np.abs(np.sum(dz * dr, axis=1)) / np.maximum(r_norm, 1e-15)
    m = int(np.argmax(long_disp))
    ehat = dr[m] / max(float(r_norm[m]), 1e-15)
    return int(pi[m]), int(pj[m]), ehat


def extract_cubic_catalog(pos, lam, L, gamma, xi=5.5, max_bias_springs=6,
                          n_eig_seeds=8, overlap_dup=0.90, tol=1e-8,
                          w_cut=None, use_numba=False):
    """
    Two-stage halo-free cubic-mode extraction (Richard, Kapteijns, Lerner PRE 2023):
      - Stage 1: Partition [0, L)^d into blocks of target linear size xi; for each
        block, pinch the pair closest to block center with a force dipole f, solve
        z0 = M^{-1} f, and descend on E_3(z) = kappa^3 / tau^2. Also seed from
        lowest harmonic eigenmodes and the non-affine velocity M^{-1} g_gamma.
      - Stage 2: If a block's dipole maps to a mode whose core lies outside the
        block (halo effect), iteratively stiffen the mapped mode's core pair with
        a Hookean spring of stiffness k_b = median pair longitudinal stiffness via
        Woodbury rank-1 updates (up to max_bias_springs) until a mode resides inside
        the block. Remove springs to attempt unbiased polish; if it slides back to
        an existing halo mode, keep bare (omega_3, tau_3, chi_3, nu_3) with bias=1.
      - Every mode is oriented strictly with shear-aligned convention nu_3 > 0.
    Returns dict with G_ath, w2_min, catalog arrays, and winning-mode summaries.
    """
    N, dim = pos.shape
    vol = L ** dim
    pi, pj, dr, p1, p2, p3, p4, g_gamma, born_G = precompute_tensors(
        pos, lam, L, gamma, use_numba=use_numba
    )
    H = build_hessian(N, dim, pi, pj, dr, p1, p2)
    solver = PinnedHessianSolver(H, N, dim)

    # Exact athermal shear modulus G_ath = G_Born - (1/V) g_gamma . M^{-1} g_gamma
    z_na = solver.solve_bare(g_gamma)
    G_ath = float(born_G - float(np.sum(g_gamma * z_na)) / vol)

    # Lowest non-trivial harmonic eigenmodes
    k_req = min(n_eig_seeds + dim + 2, dim * N - 2)
    try:
        evals, evecs = eigsh(H, k=k_req, sigma=-1e-4, which="LM", tol=1e-7)
        order = np.argsort(evals)
        evals, evecs = evals[order], evecs[:, order]
    except Exception:
        evals, evecs = np.array([]), np.zeros((dim * N, 0))

    eig_seeds = []
    w2_min = np.nan
    for idx in range(len(evals)):
        v = evecs[:, idx].reshape(N, dim)
        com_frac = float(np.sum(v.mean(axis=0) ** 2) * N)
        if com_frac < 0.5 and evals[idx] > 1e-10:
            if np.isnan(w2_min):
                w2_min = float(np.sqrt(evals[idx]))
            if len(eig_seeds) < n_eig_seeds:
                eig_seeds.append(v)

    # Median positive longitudinal pair stiffness k_b (Richard et al. 2023)
    r2 = np.sum(dr * dr, axis=1)
    k_pair = p2 * r2 + p1
    pos_k = k_pair[k_pair > 0.0]
    k_b = float(np.median(pos_k)) if len(pos_k) > 0 else 10.0

    # Catalog storage (unique modes)
    cat_vecs = []      # list of (dim*N,) unit vectors (nu_3 > 0)
    cat_records = []   # list of tuples: (w3, t3, c3, nu3, Ne3, bias_flag, E3)

    def try_add_mode(z_in, bias_flag):
        k3, t3, c3, _, _ = contractions(z_in, pi, pj, dr, p1, p2, p3, p4, use_numba=use_numba)
        if k3 <= 1e-12 or abs(t3) <= 1e-18 or not np.isfinite(c3):
            return -1
        nu3 = float(np.sum(g_gamma * z_in))
        z_ori = z_in
        if nu3 < 0.0:
            z_ori = -z_in
            nu3 = -nu3
            t3 = -t3
        if nu3 <= 1e-14:
            return -1
        w3 = float(np.sqrt(k3))
        Ne3 = _mode_participation_number(z_ori)
        E3 = (k3 ** 3) / (t3 * t3)
        zf = z_ori.ravel()
        # Deduplicate
        for idx_c, vc in enumerate(cat_vecs):
            if abs(float(np.dot(zf, vc))) > overlap_dup:
                # Prefer unbiased over biased, or lower E3 if same bias class
                old_bias = cat_records[idx_c][5]
                old_E3 = cat_records[idx_c][6]
                if (bias_flag < old_bias) or (bias_flag == old_bias and E3 < old_E3):
                    cat_vecs[idx_c] = zf
                    cat_records[idx_c] = (w3, float(t3), float(c3), float(nu3), float(Ne3), int(bias_flag), float(E3))
                return idx_c
        cat_vecs.append(zf)
        cat_records.append((w3, float(t3), float(c3), float(nu3), float(Ne3), int(bias_flag), float(E3)))
        return len(cat_vecs) - 1

    # Global seeds: non-affine velocity + lowest harmonic eigenmodes
    global_seeds = [z_na] + eig_seeds
    for z0 in global_seeds:
        zm, _, _, _, _, ok = solve_cubic_mode(
            z0, solver, pi, pj, dr, p1, p2, p3, p4, biased=False, tol=tol, use_numba=use_numba
        )
        if ok:
            try_add_mode(zm, bias_flag=0)

    # Block partitioning for two-stage dipole seeding
    if dim == 2:
        nb = max(2, int(round(L / xi)))
    else:
        nb = max(2, int(round(L / xi)))
    blk_len = L / nb

    # Pair midpoints in [0, L)^dim
    mids = wrap_le(pos[pi] + 0.5 * dr, L, gamma)
    r_len = np.sqrt(np.sum(dr * dr, axis=1))
    ehats = dr / np.maximum(r_len[:, None], 1e-15)

    def block_centers():
        if dim == 2:
            for bx in range(nb):
                for by in range(nb):
                    yield np.array([(bx + 0.5) * blk_len, (by + 0.5) * blk_len])
        else:
            for bx in range(nb):
                for by in range(nb):
                    for bz in range(nb):
                        yield np.array([(bx + 0.5) * blk_len, (by + 0.5) * blk_len, (bz + 0.5) * blk_len])

    def in_block(p_coord, center):
        d = min_image_vec(p_coord - center, L, gamma)
        return bool(np.all(np.abs(d) <= 0.65 * blk_len))

    for center in block_centers():
        if len(pi) == 0:
            break
        d_mid = min_image_vec(mids - center[None, :], L, gamma)
        m_idx = int(np.argmin(np.sum(d_mid * d_mid, axis=1)))
        f_dip = np.zeros((N, dim), dtype=np.float64)
        f_dip[pj[m_idx]] = ehats[m_idx]
        f_dip[pi[m_idx]] = -ehats[m_idx]

        solver.clear_springs()
        # Stage 1: unbiased descent from M^{-1} f_dip
        z0 = solver.solve_bare(f_dip)
        zm, _, _, _, _, ok = solve_cubic_mode(
            z0, solver, pi, pj, dr, p1, p2, p3, p4, biased=False, tol=tol, use_numba=use_numba
        )
        if ok:
            try_add_mode(zm, bias_flag=0)
            core = _mode_core_particle(zm)
            if in_block(pos[core], center):
                continue
        else:
            continue

        # Stage 2: halo detected (core outside block) -> iteratively add Woodbury springs
        cur_mode = zm
        for _ in range(max_bias_springs):
            ia, ib, e_s = _strongest_longitudinal_pair(cur_mode, pi, pj, dr)
            u_s = np.zeros((N, dim), dtype=np.float64)
            u_s[ib] = e_s
            u_s[ia] = -e_s
            solver.add_spring(u_s, k_b)
            z0_b = solver.solve_bias(f_dip)
            zb, _, _, _, _, ok_b = solve_cubic_mode(
                z0_b, solver, pi, pj, dr, p1, p2, p3, p4, biased=True, tol=1e-7, max_iter=100, use_numba=use_numba
            )
            if not ok_b:
                break
            cur_mode = zb
            core_b = _mode_core_particle(zb)
            if in_block(pos[core_b], center):
                # Try unbiased polish after removing springs
                zu, _, _, _, _, ok_u = solve_cubic_mode(
                    zb, solver, pi, pj, dr, p1, p2, p3, p4, biased=False, tol=tol, max_iter=100, use_numba=use_numba
                )
                if ok_u and in_block(pos[_mode_core_particle(zu)], center):
                    try_add_mode(zu, bias_flag=0)
                else:
                    if ok_u:
                        try_add_mode(zu, bias_flag=0)
                    # Record halo-shielded mode evaluated on bare potential (Richard et al. 2023)
                    try_add_mode(zb, bias_flag=1)
                break
        solver.clear_springs()

    # Pack catalog arrays
    n_raw = len(cat_records)
    if n_raw > 0:
        arr = np.array(cat_records, dtype=np.float64)
        w3 = arr[:, 0]
        t3 = arr[:, 1]
        c3 = arr[:, 2]
        nu3 = arr[:, 3]
        Ne3 = arr[:, 4]
        bflg = arr[:, 5].astype(np.uint8)
    else:
        w3 = np.empty(0, dtype=np.float64)
        t3 = np.empty(0, dtype=np.float64)
        c3 = np.empty(0, dtype=np.float64)
        nu3 = np.empty(0, dtype=np.float64)
        Ne3 = np.empty(0, dtype=np.float64)
        bflg = np.empty(0, dtype=np.uint8)

    return {
        "G_ath": G_ath,
        "w2_min": float(w2_min),
        "n_raw": n_raw,
        "omega3": w3,
        "tau3": t3,
        "chi3": c3,
        "nu3": nu3,
        "Ne3": Ne3,
        "bias": bflg,
    }


# =============================================================================
# CERTIFIED AQS IRREVERSIBLE INSTABILITY DETECTOR & BISECTION
# =============================================================================

def is_irreversible_step(p_lo, lam, L, g_lo, U_lo, s_lo, dg, gtol=1e-7, use_numba=False):
    """Test if shearing from g_lo by +dg crosses an irreversible plastic instability."""
    p_tr = p_lo.copy()
    p_tr[:, 0] += dg * p_tr[:, 1]
    p_hi, U_hi, s_hi, _ = minimize_energy(p_tr, lam, L, g_lo + dg, gtol=gtol, use_numba=use_numba)
    vol = L ** p_lo.shape[1]
    dE = (U_lo + 0.5 * vol * (s_lo + s_hi) * dg) - U_hi
    dr_na = min_image_vec(p_hi - p_tr, L, g_lo + dg)
    dr_na -= dr_na.mean(axis=0, keepdims=True)
    max_na = float(np.max(np.sqrt(np.sum(dr_na * dr_na, axis=1))))
    if dE > 1e-5 or (s_hi < s_lo - 2e-3) or max_na > 0.05:
        p_bk = p_hi.copy()
        p_bk[:, 0] -= dg * p_bk[:, 1]
        p_bk, U_bk, _, _ = minimize_energy(p_bk, lam, L, g_lo, gtol=gtol, use_numba=use_numba)
        db = min_image_vec(p_bk - p_lo, L, g_lo)
        db -= db.mean(axis=0, keepdims=True)
        rev_err = float(np.max(np.sqrt(np.sum(db * db, axis=1))))
        if rev_err > 1e-3 or abs(U_bk - U_lo) > 1e-4:
            return p_hi, U_hi, s_hi, True
    return p_hi, U_hi, s_hi, False


def measure_next_instability(p_start, lam, L, g_start, U_start, s_start,
                             dg_init=5e-4, dg_max=2e-3, dg_tol=2e-6,
                             max_strain=0.25, use_numba=False):
    """
    Shear forward from g_start and bisect the exact strain interval dg_min = gc - g_start
    to the first certified irreversible plastic instability.
    Returns (dg_min, gc, p_before, g_before, U_before, s_before).
    """
    g = float(g_start)
    p_cur = p_start.copy()
    U_cur = float(U_start)
    s_cur = float(s_start)
    dg = float(dg_init)
    g_end = g_start + max_strain

    while g < g_end:
        step = min(dg, g_end - g)
        p_hi, U_hi, s_hi, drop = is_irreversible_step(
            p_cur, lam, L, g, U_cur, s_cur, step, use_numba=use_numba
        )
        if drop:
            g_lo, p_lo, U_lo, s_lo = g, p_cur.copy(), U_cur, s_cur
            g_hi = g + step
            while g_hi - g_lo > dg_tol:
                g_m = 0.5 * (g_lo + g_hi)
                p_m, U_m, s_m, drop_m = is_irreversible_step(
                    p_lo, lam, L, g_lo, U_lo, s_lo, g_m - g_lo, use_numba=use_numba
                )
                if drop_m:
                    g_hi = g_m
                else:
                    g_lo, p_lo, U_lo, s_lo = g_m, p_m, U_m, s_m
            gc = 0.5 * (g_lo + g_hi)
            return float(gc - g_start), float(gc), p_lo, float(g_lo), float(U_lo), float(s_lo)
        g += step
        p_cur, U_cur, s_cur = p_hi, U_hi, s_hi
        dg = min(dg * 1.5, dg_max)
    return np.nan, np.nan, p_cur, g, U_cur, s_cur


def track_instability_backward(p_before, lam, L, g_before, gc, deltas=DELTAS_TRACK,
                               g_floor=0.0, use_numba=False):
    """
    Track the destabilizing cubic mode backward from gc across Delta_gamma in deltas.
    Stops if g_req < g_floor, a prior instability is crossed on unloading, or
    step-to-step mode overlap drops below 0.70.
    Returns rows of shape (K, 13) excluding sample_id:
      [gc, dg, w3, t3, c3, nu3, eta3, Phi3, Ne3, x3, x3q, ov_first, ov_prev].
    """
    N, dim = p_before.shape
    p_walk = p_before.copy()
    g_walk = float(g_before)
    z_first = None
    z_prev = None
    rows = []

    for d in deltas:
        g_req = gc - float(d)
        if g_req < g_floor - 1e-12:
            break
        # Step smoothly backward to g_req
        rev_broken = False
        while g_walk > g_req + 1e-12:
            sb = min(1e-3, g_walk - g_req)
            p_old = p_walk.copy()
            g_old = g_walk
            p_walk[:, 0] -= sb * p_walk[:, 1]
            g_walk -= sb
            p_walk, _, _, fm = minimize_energy(p_walk, lam, L, g_walk, gtol=1e-11, use_numba=use_numba)
            # Check for backward jump (large non-affine displacement)
            p_aff = p_old.copy(); p_aff[:, 0] -= sb * p_aff[:, 1]
            dna = min_image_vec(p_walk - p_aff, L, g_walk)
            dna -= dna.mean(axis=0, keepdims=True)
            if float(np.max(np.sqrt(np.sum(dna * dna, axis=1)))) > 0.08:
                rev_broken = True
                break
        if rev_broken:
            break

        pi, pj, dr, p1, p2, p3, p4, g_gamma, _ = precompute_tensors(
            p_walk, lam, L, g_walk, use_numba=use_numba
        )
        H = build_hessian(N, dim, pi, pj, dr, p1, p2)
        solver = PinnedHessianSolver(H, N, dim)
        if z_prev is None:
            try:
                ev, evec = eigsh(H, k=dim + 4, sigma=-1e-4, which="LM", tol=1e-8)
                for idx in np.argsort(ev):
                    v = evec[:, idx].reshape(N, dim)
                    if float(np.sum(v.mean(axis=0) ** 2) * N) < 0.5 and ev[idx] > 1e-10:
                        z_prev = v
                        break
            except Exception:
                break
            if z_prev is None:
                break

        zm, k3, t3, c3, rm, ok = solve_cubic_mode(
            z_prev, solver, pi, pj, dr, p1, p2, p3, p4, biased=False, tol=1e-10, max_iter=150, use_numba=use_numba
        )
        if (not ok) or k3 <= 1e-12 or abs(t3) <= 1e-18 or c3 <= 0.0:
            break
        nu3 = float(np.sum(g_gamma * zm))
        if nu3 < 0.0:
            zm = -zm; nu3 = -nu3; t3 = -t3
        if nu3 <= 1e-12 or t3 <= 0.0:
            break

        if z_first is None:
            z_first = zm.copy()
            ov_first = 1.0
            ov_prev = 1.0
        else:
            ov_first = abs(float(np.sum(zm * z_first)))
            ov_prev = abs(float(np.sum(zm * z_prev)))
            if ov_prev < 0.70:
                break
        z_prev = zm.copy()

        w3 = float(np.sqrt(k3))
        eta3 = float((t3 * t3) / (k3 * c3))
        phi3 = float(t3 * t3 - 2.0 * k3 * c3)
        Ne3 = _mode_participation_number(zm)
        x3 = float((w3 ** 4) / (2.0 * t3 * nu3))
        x3q = float(x3 * g_quartic(eta3))
        rows.append([gc, float(d), w3, float(t3), float(c3), float(nu3),
                     eta3, phi3, Ne3, x3, x3q, ov_first, ov_prev])
    return np.array(rows, dtype=np.float64) if rows else np.empty((0, 13), dtype=np.float64)
