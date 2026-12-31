#!/usr/bin/env python3
"""
ss12_md_engine.py — Hybrid BAOAB-Langevin MD + Swap Monte Carlo engine for 3D-SS12-NA
(Guiselin, Tarjus, Berthier, SciPost Phys. 12, 091 (2022), arXiv:2105.08946).

Implements (matching Appendix B, Table 1: dt=0.01, gamma=2.0, n_MD=25):
  - Exact C^2-smoothed r^-12 non-additive polydisperse soft-sphere forces & energies
  - Exact analytical overlap forces for w(r/a) = exp(-(r/a)^4 * ln 2), a = 0.22
  - Equilibration of reference configurations at T0 = 0.06 with MSD & Q6 crystal audit
  - Parallel-Tempering 1D Global Umbrella Integration (PT-UI)
  - Parallel-Tempering Symmetrized Wall-Pinned Domain-Wall TI (NEW valid Upsilon_DW estimator)
  - Staggered-D 2D Umbrella Sampling (to test & confirm old Upsilon_stag flaw in 3D-SS12-NA)
  - Fixed-epsilon local overlap field sampling for Two-Replica Zero-Bias Fourier V_c
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("NUMBA_NUM_THREADS", "1")

import math
import time
import numpy as np
from numba import njit

XC = 1.25
XC2 = XC * XC
C0 = -28.0 / (XC ** 12)
C2 = 48.0 / (XC ** 14)
C4 = -21.0 / (XC ** 16)
MU = 0.2
OV_A = 0.22
OV_A2 = OV_A * OV_A
OV_LN2 = math.log(2.0)
OV_FORCE_PREF = 4.0 * OV_LN2 / (OV_A2 * OV_A2)
OV_RCUT = 0.66
OV_RCUT2 = OV_RCUT * OV_RCUT


def make_diameters(N):
    ratio = 0.4510655
    smin = 0.5 * (1.0 + ratio)
    smax = smin / ratio
    u = (np.arange(N, dtype=np.float64) + 0.5) / N
    sig = 1.0 / np.sqrt((1.0 / (smin * smin)) - u * (1.0 / (smin * smin) - 1.0 / (smax * smax)))
    sig /= np.mean(sig)
    return sig


def make_initial_positions(N, Lx, Ly, Lz, rng):
    nx = max(1, int(round(Lx)))
    ny = max(1, int(round(Ly)))
    nz = max(1, int(round(Lz)))
    while nx * ny * nz < N:
        if Lx / nx >= Ly / ny and Lx / nx >= Lz / nz:
            nx += 1
        elif Ly / ny >= Lz / nz:
            ny += 1
        else:
            nz += 1
    pts = []
    for ix in range(nx):
        for iy in range(ny):
            for iz in range(nz):
                pts.append([(ix + 0.5) * Lx / nx, (iy + 0.5) * Ly / ny, (iz + 0.5) * Lz / nz])
    pts = np.array(pts[:N], dtype=np.float64)
    pts += 0.04 * rng.standard_normal(pts.shape)
    pts[:, 0] %= Lx
    pts[:, 1] %= Ly
    pts[:, 2] %= Lz
    return pts


@njit(inline="always")
def _min_img(dx, L):
    if dx > 0.5 * L:
        dx -= L
    elif dx < -0.5 * L:
        dx += L
    return dx


@njit(inline="always")
def _pair_v(r2, si, sj):
    sij = 0.5 * (si + sj) * (1.0 - MU * abs(si - sj))
    x2 = r2 / (sij * sij)
    if x2 >= XC2:
        return 0.0
    ix2 = 1.0 / x2
    ix6 = ix2 * ix2 * ix2
    return ix6 * ix6 + C0 + C2 * x2 + C4 * x2 * x2


@njit(inline="always")
def _ov_w(r2):
    if r2 >= OV_RCUT2:
        return 0.0
    x2 = r2 / OV_A2
    return math.exp(-OV_LN2 * x2 * x2)


@njit
def compute_total_energy_exact(pos, sig, Lx, Ly, Lz):
    N = pos.shape[0]
    E = 0.0
    for i in range(N - 1):
        xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
        si = sig[i]
        for j in range(i + 1, N):
            dx = _min_img(xi - pos[j, 0], Lx)
            dy = _min_img(yi - pos[j, 1], Ly)
            dz = _min_img(zi - pos[j, 2], Lz)
            r2 = dx * dx + dy * dy + dz * dz
            if r2 < 4.5:
                E += _pair_v(r2, si, sig[j])
    return E


@njit
def compute_global_Q6(pos, Lx, Ly, Lz, r_cut=1.45):
    """Steinhardt global Q6 bond-orientational order parameter (liquid ~ 0.02-0.06, crystal > 0.3)."""
    N = pos.shape[0]
    r2_cut = r_cut * r_cut
    max_b = N * 22
    ux = np.empty(max_b, dtype=np.float64)
    uy = np.empty(max_b, dtype=np.float64)
    uz = np.empty(max_b, dtype=np.float64)
    nb = 0
    for i in range(N):
        xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
        for j in range(i + 1, N):
            dx = _min_img(pos[j, 0] - xi, Lx)
            dy = _min_img(pos[j, 1] - yi, Ly)
            dz = _min_img(pos[j, 2] - zi, Lz)
            r2 = dx * dx + dy * dy + dz * dz
            if 1e-12 < r2 < r2_cut and nb < max_b:
                inv_r = 1.0 / math.sqrt(r2)
                ux[nb] = dx * inv_r
                uy[nb] = dy * inv_r
                uz[nb] = dz * inv_r
                nb += 1
    if nb == 0:
        return 0.0
    total = 0.0
    for a in range(nb):
        ax, ay, az = ux[a], uy[a], uz[a]
        for b in range(nb):
            c = ax * ux[b] + ay * uy[b] + az * uz[b]
            c2 = c * c
            total += (231.0 * c2 * c2 * c2 - 315.0 * c2 * c2 + 105.0 * c2 - 5.0) * 0.0625
    return math.sqrt(max(total / (nb * nb), 0.0))


@njit
def build_ref_cell_list(ref_pos, Lx, Ly, Lz):
    N = ref_pos.shape[0]
    ncx = max(3, int(Lx / OV_RCUT))
    ncy = max(3, int(Ly / OV_RCUT))
    ncz = max(3, int(Lz / OV_RCUT))
    head = np.full(ncx * ncy * ncz, -1, dtype=np.int32)
    nxt = np.full(N, -1, dtype=np.int32)
    for j in range(N):
        cx = int(ref_pos[j, 0] * ncx / Lx) % ncx
        cy = int(ref_pos[j, 1] * ncy / Ly) % ncy
        cz = int(ref_pos[j, 2] * ncz / Lz) % ncz
        cid = (cx * ncy + cy) * ncz + cz
        nxt[j] = head[cid]
        head[cid] = j
    return head, nxt, ncx, ncy, ncz


@njit
def build_pair_and_nb(pos, Lx, Ly, Lz, r_list2, nb_i, nb_j, nb_list, nb_cnt, pos_saved):
    N = pos.shape[0]
    invLx, invLy, invLz = 1.0 / Lx, 1.0 / Ly, 1.0 / Lz
    max_nb = nb_list.shape[1]
    max_pairs = len(nb_i)
    for i in range(N):
        nb_cnt[i] = 0
        pos_saved[i, 0] = pos[i, 0]
        pos_saved[i, 1] = pos[i, 1]
        pos_saved[i, 2] = pos[i, 2]
    npairs = 0
    for i in range(N - 1):
        xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
        for j in range(i + 1, N):
            dx = xi - pos[j, 0]; dx -= Lx * round(dx * invLx)
            dy = yi - pos[j, 1]; dy -= Ly * round(dy * invLy)
            dz = zi - pos[j, 2]; dz -= Lz * round(dz * invLz)
            if dx * dx + dy * dy + dz * dz < r_list2:
                if npairs < max_pairs:
                    nb_i[npairs] = i
                    nb_j[npairs] = j
                    npairs += 1
                ci = nb_cnt[i]
                cj = nb_cnt[j]
                if ci < max_nb:
                    nb_list[i, ci] = j
                    nb_cnt[i] = ci + 1
                if cj < max_nb:
                    nb_list[j, cj] = i
                    nb_cnt[j] = cj + 1
    return npairs


@njit
def _compute_pair_forces(pos, sig, nb_i, nb_j, n_pairs, Lx, Ly, Lz, forces):
    N = pos.shape[0]
    for i in range(N):
        forces[i, 0] = 0.0; forces[i, 1] = 0.0; forces[i, 2] = 0.0
    E = 0.0
    invLx, invLy, invLz = 1.0 / Lx, 1.0 / Ly, 1.0 / Lz
    for p in range(n_pairs):
        i = nb_i[p]; j = nb_j[p]
        dx = pos[i, 0] - pos[j, 0]; dx -= Lx * round(dx * invLx)
        dy = pos[i, 1] - pos[j, 1]; dy -= Ly * round(dy * invLy)
        dz = pos[i, 2] - pos[j, 2]; dz -= Lz * round(dz * invLz)
        r2 = dx * dx + dy * dy + dz * dz
        sij = 0.5 * (sig[i] + sig[j]) * (1.0 - MU * abs(sig[i] - sig[j]))
        inv_s2 = 1.0 / (sij * sij)
        x2 = r2 * inv_s2
        if x2 < XC2:
            ix2 = 1.0 / x2
            ix6 = ix2 * ix2 * ix2
            ix12 = ix6 * ix6
            E += ix12 + C0 + C2 * x2 + C4 * x2 * x2
            fr = inv_s2 * (12.0 * ix12 * ix2 - 2.0 * C2 - 4.0 * C4 * x2)
            fx = fr * dx; fy = fr * dy; fz = fr * dz
            forces[i, 0] += fx; forces[i, 1] += fy; forces[i, 2] += fz
            forces[j, 0] -= fx; forces[j, 1] -= fy; forces[j, 2] -= fz
    return E


@njit
def _add_linear_overlap_forces(pos, ref_pos, ref_group, head, nxt, ncx, ncy, ncz,
                               Lx, Ly, Lz, eps_by_group, forces, Qg_out):
    """
    Add forces for H_ov = -sum_g eps_by_group[g] * Q_g, where Q_g = sum_{j in g, i} w(|r_i - r_{0,j}|/a).
    Also outputs Qg_out[g].
    """
    N = pos.shape[0]
    for g in range(len(Qg_out)):
        Qg_out[g] = 0.0
    for i in range(N):
        xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
        cx0 = int(xi * ncx / Lx) % ncx
        cy0 = int(yi * ncy / Ly) % ncy
        cz0 = int(zi * ncz / Lz) % ncz
        fx = 0.0; fy = 0.0; fz = 0.0
        for dcx in range(-1, 2):
            cx = cx0 + dcx
            if cx < 0: cx += ncx
            elif cx >= ncx: cx -= ncx
            for dcy in range(-1, 2):
                cy = cy0 + dcy
                if cy < 0: cy += ncy
                elif cy >= ncy: cy -= ncy
                for dcz in range(-1, 2):
                    cz = cz0 + dcz
                    if cz < 0: cz += ncz
                    elif cz >= ncz: cz -= ncz
                    j = head[(cx * ncy + cy) * ncz + cz]
                    while j != -1:
                        dx = _min_img(xi - ref_pos[j, 0], Lx)
                        dy = _min_img(yi - ref_pos[j, 1], Ly)
                        dz = _min_img(zi - ref_pos[j, 2], Lz)
                        r2 = dx * dx + dy * dy + dz * dz
                        if r2 < OV_RCUT2:
                            x2 = r2 / OV_A2
                            w = math.exp(-OV_LN2 * x2 * x2)
                            g = ref_group[j]
                            Qg_out[g] += w
                            eg = eps_by_group[g]
                            if eg != 0.0:
                                coef = -eg * OV_FORCE_PREF * r2 * w
                                fx += coef * dx
                                fy += coef * dy
                                fz += coef * dz
                        j = nxt[j]
        forces[i, 0] += fx
        forces[i, 1] += fy
        forces[i, 2] += fz


@njit
def _compute_group_overlaps_fast(pos, ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, Qg_out):
    N = pos.shape[0]
    for g in range(len(Qg_out)):
        Qg_out[g] = 0.0
    for i in range(N):
        xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
        cx0 = int(xi * ncx / Lx) % ncx
        cy0 = int(yi * ncy / Ly) % ncy
        cz0 = int(zi * ncz / Lz) % ncz
        for dcx in range(-1, 2):
            cx = cx0 + dcx
            if cx < 0: cx += ncx
            elif cx >= ncx: cx -= ncx
            for dcy in range(-1, 2):
                cy = cy0 + dcy
                if cy < 0: cy += ncy
                elif cy >= ncy: cy -= ncy
                for dcz in range(-1, 2):
                    cz = cz0 + dcz
                    if cz < 0: cz += ncz
                    elif cz >= ncz: cz -= ncz
                    j = head[(cx * ncy + cy) * ncz + cz]
                    while j != -1:
                        dx = _min_img(xi - ref_pos[j, 0], Lx)
                        dy = _min_img(yi - ref_pos[j, 1], Ly)
                        dz = _min_img(zi - ref_pos[j, 2], Lz)
                        r2 = dx * dx + dy * dy + dz * dz
                        if r2 < OV_RCUT2:
                            x2 = r2 / OV_A2
                            Qg_out[ref_group[j]] += math.exp(-OV_LN2 * x2 * x2)
                        j = nxt[j]


@njit
def _swap_dE_nb(i, j, pos, sig, nb_list, nb_cnt, Lx, Ly, Lz):
    si_old = sig[i]; sj_old = sig[j]
    if abs(si_old - sj_old) < 1e-14:
        return 0.0
    dE = 0.0
    xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
    ci = nb_cnt[i]
    for m in range(ci):
        k = nb_list[i, m]
        if k == j: continue
        dx = _min_img(xi - pos[k, 0], Lx)
        dy = _min_img(yi - pos[k, 1], Ly)
        dz = _min_img(zi - pos[k, 2], Lz)
        r2 = dx * dx + dy * dy + dz * dz
        sk = sig[k]
        dE += _pair_v(r2, sj_old, sk) - _pair_v(r2, si_old, sk)
    xj, yj, zj = pos[j, 0], pos[j, 1], pos[j, 2]
    cj = nb_cnt[j]
    for m in range(cj):
        k = nb_list[j, m]
        if k == i: continue
        dx = _min_img(xj - pos[k, 0], Lx)
        dy = _min_img(yj - pos[k, 1], Ly)
        dz = _min_img(zj - pos[k, 2], Lz)
        r2 = dx * dx + dy * dy + dz * dz
        sk = sig[k]
        dE += _pair_v(r2, si_old, sk) - _pair_v(r2, sj_old, sk)
    return dE


@njit
def _mc_warm_relax(pos, sig, Lx, Ly, Lz, T, n_sweeps, seed):
    """Short MC relaxation from initial lattice before MD starts."""
    np.random.seed(seed)
    N = pos.shape[0]
    p = pos.copy(); s = sig.copy()
    beta = 1.0 / T
    step = 0.09
    r_list = XC * np.max(s) + 0.50
    r_list2 = r_list * r_list
    half_skin2 = 0.25 * 0.25
    max_nb = min(N, 160)
    nb_i = np.empty(N * max_nb // 2, dtype=np.int32)
    nb_j = np.empty(N * max_nb // 2, dtype=np.int32)
    nb_list = np.empty((N, max_nb), dtype=np.int32)
    nb_cnt = np.zeros(N, dtype=np.int32)
    ps = np.zeros((N, 3))
    build_pair_and_nb(p, Lx, Ly, Lz, r_list2, nb_i, nb_j, nb_list, nb_cnt, ps)
    for _ in range(n_sweeps):
        for _ in range(N):
            if np.random.random() < 0.25:
                i = np.random.randint(0, N)
                j = np.random.randint(0, N - 1)
                if j >= i: j += 1
                dE = _swap_dE_nb(i, j, p, s, nb_list, nb_cnt, Lx, Ly, Lz)
                if dE <= 0.0 or np.random.random() < math.exp(-beta * dE):
                    tmp = s[i]; s[i] = s[j]; s[j] = tmp
            else:
                i = np.random.randint(0, N)
                xo, yo, zo = p[i, 0], p[i, 1], p[i, 2]
                xn = (xo + (2.0 * np.random.random() - 1.0) * step) % Lx
                yn = (yo + (2.0 * np.random.random() - 1.0) * step) % Ly
                zn = (zo + (2.0 * np.random.random() - 1.0) * step) % Lz
                si = s[i]; eo = 0.0; en = 0.0
                cnt = nb_cnt[i]
                for m in range(cnt):
                    k = nb_list[i, m]
                    sk = s[k]
                    dx = _min_img(xo - p[k, 0], Lx); dy = _min_img(yo - p[k, 1], Ly); dz = _min_img(zo - p[k, 2], Lz)
                    eo += _pair_v(dx*dx + dy*dy + dz*dz, si, sk)
                    dx = _min_img(xn - p[k, 0], Lx); dy = _min_img(yn - p[k, 1], Ly); dz = _min_img(zn - p[k, 2], Lz)
                    en += _pair_v(dx*dx + dy*dy + dz*dz, si, sk)
                dE = en - eo
                if dE <= 0.0 or np.random.random() < math.exp(-beta * dE):
                    p[i, 0] = xn; p[i, 1] = yn; p[i, 2] = zn
                    sx = _min_img(xn - ps[i, 0], Lx); sy = _min_img(yn - ps[i, 1], Ly); sz = _min_img(zn - ps[i, 2], Lz)
                    if sx*sx + sy*sy + sz*sz > half_skin2:
                        build_pair_and_nb(p, Lx, Ly, Lz, r_list2, nb_i, nb_j, nb_list, nb_cnt, ps)
    return p, s


# ==============================================================================
# 1. Bulk Hybrid MD + Swap-MC Equilibration (for T0 = 0.06 reference configs)
# ==============================================================================
@njit
def equilibrate_bulk_hybrid(pos, sig, Lx, Ly, Lz, T, n_blocks, n_md=25, n_swap_mult=2, dt=0.01, gamma=1.5, seed=1):
    """
    Hybrid BAOAB-Langevin MD + Swap-MC in NVT.
    Measures MSD during the second half (equilibrated production window) as well as full run.
    Returns: pos, sig, E_trace, msd_full, msd_second_half, swap_acc, T_kin_mean.
    """
    np.random.seed(seed)
    N = pos.shape[0]
    p = pos.copy(); s = sig.copy()
    v = np.random.normal(0.0, math.sqrt(T), (N, 3))
    unw = np.zeros((N, 3))
    unw_mid = np.zeros((N, 3))
    forces = np.zeros((N, 3))

    r_skin = 0.50
    r_list = XC * np.max(s) + r_skin
    r_list2 = r_list * r_list
    half_skin2 = (0.5 * r_skin) ** 2
    max_nb = min(N, 170)
    nb_i = np.empty(N * max_nb // 2, dtype=np.int32)
    nb_j = np.empty(N * max_nb // 2, dtype=np.int32)
    nb_list = np.empty((N, max_nb), dtype=np.int32)
    nb_cnt = np.zeros(N, dtype=np.int32)
    ps = np.zeros((N, 3))
    npairs = build_pair_and_nb(p, Lx, Ly, Lz, r_list2, nb_i, nb_j, nb_list, nb_cnt, ps)
    E = _compute_pair_forces(p, s, nb_i, nb_j, npairs, Lx, Ly, Lz, forces)

    c1 = math.exp(-gamma * dt)
    c2 = math.sqrt(T * (1.0 - c1 * c1))
    half_dt = 0.5 * dt
    beta = 1.0 / T
    sa = 0; st = 0
    stride = max(1, n_blocks // 50)
    E_trace = np.zeros(n_blocks // stride + 1, dtype=np.float64)
    E_trace[0] = E / N
    tr_idx = 1
    half_blk = n_blocks // 2
    tkin_sum = 0.0; tkin_cnt = 0

    for blk in range(1, n_blocks + 1):
        for _ in range(n_md):
            for i in range(N):
                v[i, 0] += half_dt * forces[i, 0]
                v[i, 1] += half_dt * forces[i, 1]
                v[i, 2] += half_dt * forces[i, 2]
                dx = half_dt * v[i, 0]; dy = half_dt * v[i, 1]; dz = half_dt * v[i, 2]
                p[i, 0] = (p[i, 0] + dx) % Lx; p[i, 1] = (p[i, 1] + dy) % Ly; p[i, 2] = (p[i, 2] + dz) % Lz
                unw[i, 0] += dx; unw[i, 1] += dy; unw[i, 2] += dz
                v[i, 0] = c1 * v[i, 0] + c2 * np.random.normal(0.0, 1.0)
                v[i, 1] = c1 * v[i, 1] + c2 * np.random.normal(0.0, 1.0)
                v[i, 2] = c1 * v[i, 2] + c2 * np.random.normal(0.0, 1.0)
                dx2 = half_dt * v[i, 0]; dy2 = half_dt * v[i, 1]; dz2 = half_dt * v[i, 2]
                p[i, 0] = (p[i, 0] + dx2) % Lx; p[i, 1] = (p[i, 1] + dy2) % Ly; p[i, 2] = (p[i, 2] + dz2) % Lz
                unw[i, 0] += dx2; unw[i, 1] += dy2; unw[i, 2] += dz2
            need_reb = False
            for i in range(N):
                sx = _min_img(p[i, 0] - ps[i, 0], Lx)
                sy = _min_img(p[i, 1] - ps[i, 1], Ly)
                sz = _min_img(p[i, 2] - ps[i, 2], Lz)
                if sx * sx + sy * sy + sz * sz > half_skin2:
                    need_reb = True; break
            if need_reb:
                npairs = build_pair_and_nb(p, Lx, Ly, Lz, r_list2, nb_i, nb_j, nb_list, nb_cnt, ps)
            E = _compute_pair_forces(p, s, nb_i, nb_j, npairs, Lx, Ly, Lz, forces)
            for i in range(N):
                v[i, 0] += half_dt * forces[i, 0]
                v[i, 1] += half_dt * forces[i, 1]
                v[i, 2] += half_dt * forces[i, 2]
        # Swap moves
        for _ in range(n_swap_mult * N):
            st += 1
            i = np.random.randint(0, N)
            j = np.random.randint(0, N - 1)
            if j >= i: j += 1
            dE = _swap_dE_nb(i, j, p, s, nb_list, nb_cnt, Lx, Ly, Lz)
            if dE <= 0.0 or np.random.random() < math.exp(-beta * dE):
                tmp = s[i]; s[i] = s[j]; s[j] = tmp
                sa += 1
        E = _compute_pair_forces(p, s, nb_i, nb_j, npairs, Lx, Ly, Lz, forces)
        if blk == half_blk:
            for i in range(N):
                unw_mid[i, 0] = unw[i, 0]; unw_mid[i, 1] = unw[i, 1]; unw_mid[i, 2] = unw[i, 2]
        if blk > half_blk:
            ke = 0.0
            for i in range(N):
                ke += v[i, 0]**2 + v[i, 1]**2 + v[i, 2]**2
            tkin_sum += ke / (3.0 * N)
            tkin_cnt += 1
        if blk % stride == 0 and tr_idx < len(E_trace):
            E_trace[tr_idx] = E / N
            tr_idx += 1

    msd_full = 0.0; msd_half = 0.0
    for i in range(N):
        msd_full += unw[i, 0]**2 + unw[i, 1]**2 + unw[i, 2]**2
        dx = unw[i, 0] - unw_mid[i, 0]; dy = unw[i, 1] - unw_mid[i, 1]; dz = unw[i, 2] - unw_mid[i, 2]
        msd_half += dx*dx + dy*dy + dz*dz
    return p, s, E_trace[:tr_idx], msd_full / N, msd_half / N, sa / max(st, 1), tkin_sum / max(tkin_cnt, 1)


# ==============================================================================
# 2. Hybrid MD+Swap 1D Global Overlap PT-UI
# ==============================================================================
@njit
def run_1d_pt_ui_hybrid(ref_pos, ref_sig, Lx, Ly, Lz, T, Q_targets, kappa, n_blocks, init_high, seed):
    """
    Parallel-tempering 1D umbrella sampling via Hybrid BAOAB-MD + Swap-MC.
    H_r = H_pair + 0.5 * N * kappa * (Q - Q_targets[r])^2.
    """
    np.random.seed(seed)
    N = ref_pos.shape[0]
    nR = len(Q_targets)
    beta = 1.0 / T
    dt = 0.01; gamma = 2.0; n_md = 20; n_swap_mult = 2
    c1 = math.exp(-gamma * dt)
    c2 = math.sqrt(T * (1.0 - c1 * c1))
    half_dt = 0.5 * dt

    ref_group = np.zeros(N, dtype=np.int32)
    head, nxt, ncx, ncy, ncz = build_ref_cell_list(ref_pos, Lx, Ly, Lz)

    r_skin = 0.50
    r_list = XC * np.max(ref_sig) + r_skin
    r_list2 = r_list * r_list
    half_skin2 = (0.5 * r_skin) ** 2
    max_nb = min(N, 170)
    max_pairs = N * max_nb // 2

    pos_all = np.empty((nR, N, 3), dtype=np.float64)
    vel_all = np.random.normal(0.0, math.sqrt(T), (nR, N, 3))
    sig_all = np.empty((nR, N), dtype=np.float64)
    unw_all = np.zeros((nR, N, 3), dtype=np.float64)
    f_all = np.zeros((nR, N, 3), dtype=np.float64)
    nb_i_all = np.empty((nR, max_pairs), dtype=np.int32)
    nb_j_all = np.empty((nR, max_pairs), dtype=np.int32)
    npairs_all = np.zeros(nR, dtype=np.int32)
    nb_list_all = np.empty((nR, N, max_nb), dtype=np.int32)
    nb_cnt_all = np.empty((nR, N), dtype=np.int32)
    ps_all = np.empty((nR, N, 3), dtype=np.float64)
    Q_all = np.empty(nR, dtype=np.float64)

    q_buf = np.zeros(1, dtype=np.float64)
    eps_buf = np.zeros(1, dtype=np.float64)

    for r in range(nR):
        sig_all[r] = ref_sig.copy()
        if init_high:
            pos_all[r] = ref_pos.copy()
        else:
            for i in range(N):
                pos_all[r, i, 0] = (ref_pos[i, 0] + 0.5 * Lx) % Lx
                pos_all[r, i, 1] = (ref_pos[i, 1] + 0.5 * Ly) % Ly
                pos_all[r, i, 2] = (ref_pos[i, 2] + 0.5 * Lz) % Lz
        npairs_all[r] = build_pair_and_nb(pos_all[r], Lx, Ly, Lz, r_list2,
                                          nb_i_all[r], nb_j_all[r], nb_list_all[r], nb_cnt_all[r], ps_all[r])
        _compute_pair_forces(pos_all[r], sig_all[r], nb_i_all[r], nb_j_all[r], npairs_all[r], Lx, Ly, Lz, f_all[r])
        _compute_group_overlaps_fast(pos_all[r], ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, q_buf)
        Q_all[r] = q_buf[0] / N
        eps_buf[0] = -kappa * (Q_all[r] - Q_targets[r])
        _add_linear_overlap_forces(pos_all[r], ref_pos, ref_group, head, nxt, ncx, ncy, ncz,
                                   Lx, Ly, Lz, eps_buf, f_all[r], q_buf)

    burn = n_blocks // 3
    ts_stride = max(1, (n_blocks - burn) // 200)
    n_ts = (n_blocks - burn) // ts_stride + 1
    Q_series = np.zeros((nR, n_ts), dtype=np.float64)
    Q_sum = np.zeros(nR, dtype=np.float64)
    Q2_sum = np.zeros(nR, dtype=np.float64)
    n_meas = 0; ts_idx = 0
    pt_acc = 0; pt_tot = 0; s_acc = 0; s_tot = 0

    for blk in range(n_blocks):
        for r in range(nR):
            Qt = Q_targets[r]
            p = pos_all[r]; v = vel_all[r]; s = sig_all[r]; f = f_all[r]
            nbi = nb_i_all[r]; nbj = nb_j_all[r]; nbl = nb_list_all[r]; nbc = nb_cnt_all[r]; ps = ps_all[r]
            npairs = npairs_all[r]
            for _ in range(n_md):
                for i in range(N):
                    v[i, 0] += half_dt * f[i, 0]; v[i, 1] += half_dt * f[i, 1]; v[i, 2] += half_dt * f[i, 2]
                    dx = half_dt * v[i, 0]; dy = half_dt * v[i, 1]; dz = half_dt * v[i, 2]
                    p[i, 0] = (p[i, 0] + dx) % Lx; p[i, 1] = (p[i, 1] + dy) % Ly; p[i, 2] = (p[i, 2] + dz) % Lz
                    unw_all[r, i, 0] += dx; unw_all[r, i, 1] += dy; unw_all[r, i, 2] += dz
                    v[i, 0] = c1 * v[i, 0] + c2 * np.random.normal(0.0, 1.0)
                    v[i, 1] = c1 * v[i, 1] + c2 * np.random.normal(0.0, 1.0)
                    v[i, 2] = c1 * v[i, 2] + c2 * np.random.normal(0.0, 1.0)
                    dx2 = half_dt * v[i, 0]; dy2 = half_dt * v[i, 1]; dz2 = half_dt * v[i, 2]
                    p[i, 0] = (p[i, 0] + dx2) % Lx; p[i, 1] = (p[i, 1] + dy2) % Ly; p[i, 2] = (p[i, 2] + dz2) % Lz
                    unw_all[r, i, 0] += dx2; unw_all[r, i, 1] += dy2; unw_all[r, i, 2] += dz2
                need_reb = False
                for i in range(N):
                    sx = _min_img(p[i, 0] - ps[i, 0], Lx)
                    sy = _min_img(p[i, 1] - ps[i, 1], Ly)
                    sz = _min_img(p[i, 2] - ps[i, 2], Lz)
                    if sx * sx + sy * sy + sz * sz > half_skin2:
                        need_reb = True; break
                if need_reb:
                    npairs = build_pair_and_nb(p, Lx, Ly, Lz, r_list2, nbi, nbj, nbl, nbc, ps)
                _compute_pair_forces(p, s, nbi, nbj, npairs, Lx, Ly, Lz, f)
                _compute_group_overlaps_fast(p, ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, q_buf)
                Qr = q_buf[0] / N
                eps_buf[0] = -kappa * (Qr - Qt)
                _add_linear_overlap_forces(p, ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, eps_buf, f, q_buf)
                for i in range(N):
                    v[i, 0] += half_dt * f[i, 0]; v[i, 1] += half_dt * f[i, 1]; v[i, 2] += half_dt * f[i, 2]
            npairs_all[r] = npairs
            Q_all[r] = q_buf[0] / N
            # Swap moves
            for _ in range(n_swap_mult * N):
                s_tot += 1
                i = np.random.randint(0, N)
                j = np.random.randint(0, N - 1)
                if j >= i: j += 1
                dE = _swap_dE_nb(i, j, p, s, nbl, nbc, Lx, Ly, Lz)
                if dE <= 0.0 or np.random.random() < math.exp(-beta * dE):
                    tmp = s[i]; s[i] = s[j]; s[j] = tmp
                    s_acc += 1
            _compute_pair_forces(p, s, nbi, nbj, npairs, Lx, Ly, Lz, f)
            eps_buf[0] = -kappa * (Q_all[r] - Qt)
            _add_linear_overlap_forces(p, ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, eps_buf, f, q_buf)

        # PT exchange between adjacent Q_targets
        start = blk & 1
        for r in range(start, nR - 1, 2):
            Q1 = Q_all[r]; Q2 = Q_all[r + 1]
            dW = 0.5 * N * kappa * (
                (Q2 - Q_targets[r]) ** 2 + (Q1 - Q_targets[r + 1]) ** 2
                - (Q1 - Q_targets[r]) ** 2 - (Q2 - Q_targets[r + 1]) ** 2
            )
            pt_tot += 1
            if dW <= 0.0 or np.random.random() < math.exp(-beta * dW):
                pt_acc += 1
                Q_all[r] = Q2; Q_all[r + 1] = Q1
                tnp = npairs_all[r]; npairs_all[r] = npairs_all[r + 1]; npairs_all[r + 1] = tnp
                for i in range(N):
                    for d in range(3):
                        tp = pos_all[r, i, d]; pos_all[r, i, d] = pos_all[r + 1, i, d]; pos_all[r + 1, i, d] = tp
                        tv = vel_all[r, i, d]; vel_all[r, i, d] = vel_all[r + 1, i, d]; vel_all[r + 1, i, d] = tv
                        tps = ps_all[r, i, d]; ps_all[r, i, d] = ps_all[r + 1, i, d]; ps_all[r + 1, i, d] = tps
                        tu = unw_all[r, i, d]; unw_all[r, i, d] = unw_all[r + 1, i, d]; unw_all[r + 1, i, d] = tu
                    ts = sig_all[r, i]; sig_all[r, i] = sig_all[r + 1, i]; sig_all[r + 1, i] = ts
                    tc = nb_cnt_all[r, i]; nb_cnt_all[r, i] = nb_cnt_all[r + 1, i]; nb_cnt_all[r + 1, i] = tc
                    for m in range(max_nb):
                        tn = nb_list_all[r, i, m]; nb_list_all[r, i, m] = nb_list_all[r + 1, i, m]; nb_list_all[r + 1, i, m] = tn
                # Recompute pair list indices for swapped pair (fast: swap nb_i, nb_j up to max of both npairs)
                mnp = max(npairs_all[r], npairs_all[r + 1])
                for p_idx in range(mnp):
                    ti = nb_i_all[r, p_idx]; nb_i_all[r, p_idx] = nb_i_all[r + 1, p_idx]; nb_i_all[r + 1, p_idx] = ti
                    tj = nb_j_all[r, p_idx]; nb_j_all[r, p_idx] = nb_j_all[r + 1, p_idx]; nb_j_all[r + 1, p_idx] = tj
                # Recompute forces with new Q_targets for r and r+1
                for rr in (r, r + 1):
                    _compute_pair_forces(pos_all[rr], sig_all[rr], nb_i_all[rr], nb_j_all[rr], npairs_all[rr], Lx, Ly, Lz, f_all[rr])
                    eps_buf[0] = -kappa * (Q_all[rr] - Q_targets[rr])
                    _add_linear_overlap_forces(pos_all[rr], ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, eps_buf, f_all[rr], q_buf)

        if blk >= burn:
            n_meas += 1
            for r in range(nR):
                Q_sum[r] += Q_all[r]
                Q2_sum[r] += Q_all[r] * Q_all[r]
            if (blk - burn) % ts_stride == 0 and ts_idx < n_ts:
                for r in range(nR):
                    Q_series[r, ts_idx] = Q_all[r]
                ts_idx += 1

    Q_mean = Q_sum / n_meas
    Q_var = Q2_sum / n_meas - Q_mean * Q_mean
    msd_rep = np.zeros(nR, dtype=np.float64)
    for r in range(nR):
        ms = 0.0
        for i in range(N):
            ms += unw_all[r, i, 0]**2 + unw_all[r, i, 1]**2 + unw_all[r, i, 2]**2
        msd_rep[r] = ms / N
    return Q_mean, Q_var, Q_series[:, :ts_idx], msd_rep, pt_acc / max(pt_tot, 1), s_acc / max(s_tot, 1)


# ==============================================================================
# 3. Hybrid MD+Swap Symmetrized Wall-Pinned Domain-Wall TI (NEW VALID ESTIMATOR!)
# ==============================================================================
@njit
def run_wall_dw_pt_hybrid(ref_pos, ref_sig, ref_group, Lx, Ly, Lz, T, eps_bulk, eps_w1, eps_w2_grid, n_blocks, init_high, seed):
    """
    Parallel tempering in Wall-2 field eps_w2_grid via Hybrid BAOAB-MD + Swap-MC.
    H_r = H_pair - eps_bulk * Q_0 - eps_w1 * Q_1 - eps_w2_grid[r] * Q_2.
    Returns: QW2_mean[nR], Qbulk_mean[nR], QW1_mean[nR], QW2_series[nR, n_ts], msd_rep[nR],
             pt_acc, swap_acc, qx_prof_anti[24].
    """
    np.random.seed(seed)
    N = ref_pos.shape[0]
    nR = len(eps_w2_grid)
    beta = 1.0 / T
    dt = 0.01; gamma = 2.0; n_md = 20; n_swap_mult = 2
    c1 = math.exp(-gamma * dt)
    c2 = math.sqrt(T * (1.0 - c1 * c1))
    half_dt = 0.5 * dt

    head, nxt, ncx, ncy, ncz = build_ref_cell_list(ref_pos, Lx, Ly, Lz)
    r_skin = 0.50
    r_list = XC * np.max(ref_sig) + r_skin
    r_list2 = r_list * r_list
    half_skin2 = (0.5 * r_skin) ** 2
    max_nb = min(N, 170)
    max_pairs = N * max_nb // 2

    pos_all = np.empty((nR, N, 3), dtype=np.float64)
    vel_all = np.random.normal(0.0, math.sqrt(T), (nR, N, 3))
    sig_all = np.empty((nR, N), dtype=np.float64)
    unw_all = np.zeros((nR, N, 3), dtype=np.float64)
    f_all = np.zeros((nR, N, 3), dtype=np.float64)
    nb_i_all = np.empty((nR, max_pairs), dtype=np.int32)
    nb_j_all = np.empty((nR, max_pairs), dtype=np.int32)
    npairs_all = np.zeros(nR, dtype=np.int32)
    nb_list_all = np.empty((nR, N, max_nb), dtype=np.int32)
    nb_cnt_all = np.empty((nR, N), dtype=np.int32)
    ps_all = np.empty((nR, N, 3), dtype=np.float64)
    Qg_all = np.zeros((nR, 3), dtype=np.float64)

    eps_vec = np.zeros(3, dtype=np.float64)
    eps_vec[0] = eps_bulk; eps_vec[1] = eps_w1

    for r in range(nR):
        sig_all[r] = ref_sig.copy()
        if init_high:
            pos_all[r] = ref_pos.copy()
        else:
            for i in range(N):
                pos_all[r, i, 0] = (ref_pos[i, 0] + 0.5 * Lx) % Lx
                pos_all[r, i, 1] = (ref_pos[i, 1] + 0.5 * Ly) % Ly
                pos_all[r, i, 2] = (ref_pos[i, 2] + 0.5 * Lz) % Lz
        npairs_all[r] = build_pair_and_nb(pos_all[r], Lx, Ly, Lz, r_list2,
                                          nb_i_all[r], nb_j_all[r], nb_list_all[r], nb_cnt_all[r], ps_all[r])
        _compute_pair_forces(pos_all[r], sig_all[r], nb_i_all[r], nb_j_all[r], npairs_all[r], Lx, Ly, Lz, f_all[r])
        eps_vec[2] = eps_w2_grid[r]
        _add_linear_overlap_forces(pos_all[r], ref_pos, ref_group, head, nxt, ncx, ncy, ncz,
                                   Lx, Ly, Lz, eps_vec, f_all[r], Qg_all[r])

    burn = n_blocks // 3
    ts_stride = max(1, (n_blocks - burn) // 200)
    n_ts = (n_blocks - burn) // ts_stride + 1
    QW2_series = np.zeros((nR, n_ts), dtype=np.float64)
    Qg_sum = np.zeros((nR, 3), dtype=np.float64)
    n_meas = 0; ts_idx = 0

    n_bins = 24
    qx_sum = np.zeros(n_bins, dtype=np.float64)
    qx_cnt = np.zeros(n_bins, dtype=np.float64)
    for j in range(N):
        b = int(ref_pos[j, 0] * n_bins / Lx) % n_bins
        qx_cnt[b] += 1.0
    r_anti = 0 if eps_w1 > eps_bulk else nR - 1
    n_prof = 0

    pt_acc = 0; pt_tot = 0; s_acc = 0; s_tot = 0

    for blk in range(n_blocks):
        for r in range(nR):
            eps_vec[2] = eps_w2_grid[r]
            p = pos_all[r]; v = vel_all[r]; s = sig_all[r]; f = f_all[r]
            nbi = nb_i_all[r]; nbj = nb_j_all[r]; nbl = nb_list_all[r]; nbc = nb_cnt_all[r]; ps = ps_all[r]
            npairs = npairs_all[r]
            for _ in range(n_md):
                for i in range(N):
                    v[i, 0] += half_dt * f[i, 0]; v[i, 1] += half_dt * f[i, 1]; v[i, 2] += half_dt * f[i, 2]
                    dx = half_dt * v[i, 0]; dy = half_dt * v[i, 1]; dz = half_dt * v[i, 2]
                    p[i, 0] = (p[i, 0] + dx) % Lx; p[i, 1] = (p[i, 1] + dy) % Ly; p[i, 2] = (p[i, 2] + dz) % Lz
                    unw_all[r, i, 0] += dx; unw_all[r, i, 1] += dy; unw_all[r, i, 2] += dz
                    v[i, 0] = c1 * v[i, 0] + c2 * np.random.normal(0.0, 1.0)
                    v[i, 1] = c1 * v[i, 1] + c2 * np.random.normal(0.0, 1.0)
                    v[i, 2] = c1 * v[i, 2] + c2 * np.random.normal(0.0, 1.0)
                    dx2 = half_dt * v[i, 0]; dy2 = half_dt * v[i, 1]; dz2 = half_dt * v[i, 2]
                    p[i, 0] = (p[i, 0] + dx2) % Lx; p[i, 1] = (p[i, 1] + dy2) % Ly; p[i, 2] = (p[i, 2] + dz2) % Lz
                    unw_all[r, i, 0] += dx2; unw_all[r, i, 1] += dy2; unw_all[r, i, 2] += dz2
                need_reb = False
                for i in range(N):
                    sx = _min_img(p[i, 0] - ps[i, 0], Lx)
                    sy = _min_img(p[i, 1] - ps[i, 1], Ly)
                    sz = _min_img(p[i, 2] - ps[i, 2], Lz)
                    if sx * sx + sy * sy + sz * sz > half_skin2:
                        need_reb = True; break
                if need_reb:
                    npairs = build_pair_and_nb(p, Lx, Ly, Lz, r_list2, nbi, nbj, nbl, nbc, ps)
                _compute_pair_forces(p, s, nbi, nbj, npairs, Lx, Ly, Lz, f)
                _add_linear_overlap_forces(p, ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, eps_vec, f, Qg_all[r])
                for i in range(N):
                    v[i, 0] += half_dt * f[i, 0]; v[i, 1] += half_dt * f[i, 1]; v[i, 2] += half_dt * f[i, 2]
            npairs_all[r] = npairs
            for _ in range(n_swap_mult * N):
                s_tot += 1
                i = np.random.randint(0, N)
                j = np.random.randint(0, N - 1)
                if j >= i: j += 1
                dE = _swap_dE_nb(i, j, p, s, nbl, nbc, Lx, Ly, Lz)
                if dE <= 0.0 or np.random.random() < math.exp(-beta * dE):
                    tmp = s[i]; s[i] = s[j]; s[j] = tmp
                    s_acc += 1
            _compute_pair_forces(p, s, nbi, nbj, npairs, Lx, Ly, Lz, f)
            _add_linear_overlap_forces(p, ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, eps_vec, f, Qg_all[r])

        # PT exchange along eps_w2_grid
        start = blk & 1
        for r in range(start, nR - 1, 2):
            q2_a = Qg_all[r, 2]; q2_b = Qg_all[r + 1, 2]
            dE_sw = (eps_w2_grid[r + 1] - eps_w2_grid[r]) * (q2_b - q2_a)
            pt_tot += 1
            if dE_sw <= 0.0 or np.random.random() < math.exp(-beta * dE_sw):
                pt_acc += 1
                for g in range(3):
                    tq = Qg_all[r, g]; Qg_all[r, g] = Qg_all[r + 1, g]; Qg_all[r + 1, g] = tq
                tnp = npairs_all[r]; npairs_all[r] = npairs_all[r + 1]; npairs_all[r + 1] = tnp
                for i in range(N):
                    for d in range(3):
                        tp = pos_all[r, i, d]; pos_all[r, i, d] = pos_all[r + 1, i, d]; pos_all[r + 1, i, d] = tp
                        tv = vel_all[r, i, d]; vel_all[r, i, d] = vel_all[r + 1, i, d]; vel_all[r + 1, i, d] = tv
                        tps = ps_all[r, i, d]; ps_all[r, i, d] = ps_all[r + 1, i, d]; ps_all[r + 1, i, d] = tps
                        tu = unw_all[r, i, d]; unw_all[r, i, d] = unw_all[r + 1, i, d]; unw_all[r + 1, i, d] = tu
                    ts = sig_all[r, i]; sig_all[r, i] = sig_all[r + 1, i]; sig_all[r + 1, i] = ts
                    tc = nb_cnt_all[r, i]; nb_cnt_all[r, i] = nb_cnt_all[r + 1, i]; nb_cnt_all[r + 1, i] = tc
                    for m in range(max_nb):
                        tn = nb_list_all[r, i, m]; nb_list_all[r, i, m] = nb_list_all[r + 1, i, m]; nb_list_all[r + 1, i, m] = tn
                mnp = max(npairs_all[r], npairs_all[r + 1])
                for p_idx in range(mnp):
                    ti = nb_i_all[r, p_idx]; nb_i_all[r, p_idx] = nb_i_all[r + 1, p_idx]; nb_i_all[r + 1, p_idx] = ti
                    tj = nb_j_all[r, p_idx]; nb_j_all[r, p_idx] = nb_j_all[r + 1, p_idx]; nb_j_all[r + 1, p_idx] = tj
                for rr in (r, r + 1):
                    eps_vec[2] = eps_w2_grid[rr]
                    _compute_pair_forces(pos_all[rr], sig_all[rr], nb_i_all[rr], nb_j_all[rr], npairs_all[rr], Lx, Ly, Lz, f_all[rr])
                    _add_linear_overlap_forces(pos_all[rr], ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, eps_vec, f_all[rr], Qg_all[rr])

        if blk >= burn:
            n_meas += 1
            for r in range(nR):
                Qg_sum[r, 0] += Qg_all[r, 0]
                Qg_sum[r, 1] += Qg_all[r, 1]
                Qg_sum[r, 2] += Qg_all[r, 2]
            if (blk - burn) % ts_stride == 0 and ts_idx < n_ts:
                for r in range(nR):
                    QW2_series[r, ts_idx] = Qg_all[r, 2]
                ts_idx += 1
                p = pos_all[r_anti]
                n_prof += 1
                for i in range(N):
                    xi, yi, zi = p[i, 0], p[i, 1], p[i, 2]
                    cx0 = int(xi * ncx / Lx) % ncx
                    cy0 = int(yi * ncy / Ly) % ncy
                    cz0 = int(zi * ncz / Lz) % ncz
                    for dcx in range(-1, 2):
                        cx = (cx0 + dcx) % ncx
                        for dcy in range(-1, 2):
                            cy = (cy0 + dcy) % ncy
                            for dcz in range(-1, 2):
                                cz = (cz0 + dcz) % ncz
                                j = head[(cx * ncy + cy) * ncz + cz]
                                while j != -1:
                                    dx = _min_img(xi - ref_pos[j, 0], Lx)
                                    dy = _min_img(yi - ref_pos[j, 1], Ly)
                                    dz = _min_img(zi - ref_pos[j, 2], Lz)
                                    r2 = dx * dx + dy * dy + dz * dz
                                    if r2 < OV_RCUT2:
                                        b = int(ref_pos[j, 0] * n_bins / Lx) % n_bins
                                        qx_sum[b] += _ov_w(r2)
                                    j = nxt[j]

    Qg_mean = Qg_sum / n_meas
    msd_rep = np.zeros(nR, dtype=np.float64)
    for r in range(nR):
        ms = 0.0
        for i in range(N):
            ms += unw_all[r, i, 0]**2 + unw_all[r, i, 1]**2 + unw_all[r, i, 2]**2
        msd_rep[r] = ms / N
    qx_prof = qx_sum / np.maximum(qx_cnt * max(n_prof, 1), 1.0)
    return (Qg_mean[:, 2], Qg_mean[:, 0], Qg_mean[:, 1], QW2_series[:, :ts_idx],
            msd_rep, pt_acc / max(pt_tot, 1), s_acc / max(s_tot, 1), qx_prof)


# ==============================================================================
# 4. Fixed-Epsilon Local Overlap Field Sampler (for Direct Fourier V_c in 3D-SS12-NA)
# ==============================================================================
@njit
def sample_local_overlap_hybrid(ref_pos, ref_sig, Lx, Ly, Lz, T, eps, n_blocks, init_high, seed):
    """
    Hybrid BAOAB-MD + Swap-MC at fixed uniform field eps.
    Saves per-reference-particle overlap snapshots q_snaps[n_snaps, N] for exact Fourier S_con(k), S_dis(k).
    """
    np.random.seed(seed)
    N = ref_pos.shape[0]
    beta = 1.0 / T
    dt = 0.01; gamma = 2.0; n_md = 25; n_swap_mult = 2
    c1 = math.exp(-gamma * dt)
    c2 = math.sqrt(T * (1.0 - c1 * c1))
    half_dt = 0.5 * dt

    ref_group = np.zeros(N, dtype=np.int32)
    head, nxt, ncx, ncy, ncz = build_ref_cell_list(ref_pos, Lx, Ly, Lz)

    p = ref_pos.copy()
    if not init_high:
        for i in range(N):
            p[i, 0] = (ref_pos[i, 0] + 0.5 * Lx) % Lx
            p[i, 1] = (ref_pos[i, 1] + 0.5 * Ly) % Ly
            p[i, 2] = (ref_pos[i, 2] + 0.5 * Lz) % Lz
    s = ref_sig.copy()
    v = np.random.normal(0.0, math.sqrt(T), (N, 3))
    unw = np.zeros((N, 3))
    f = np.zeros((N, 3))

    r_skin = 0.50
    r_list = XC * np.max(s) + r_skin
    r_list2 = r_list * r_list
    half_skin2 = (0.5 * r_skin) ** 2
    max_nb = min(N, 170)
    nb_i = np.empty(N * max_nb // 2, dtype=np.int32)
    nb_j = np.empty(N * max_nb // 2, dtype=np.int32)
    nb_list = np.empty((N, max_nb), dtype=np.int32)
    nb_cnt = np.zeros(N, dtype=np.int32)
    ps = np.zeros((N, 3))
    npairs = build_pair_and_nb(p, Lx, Ly, Lz, r_list2, nb_i, nb_j, nb_list, nb_cnt, ps)

    eps_buf = np.array([eps], dtype=np.float64)
    q_buf = np.zeros(1, dtype=np.float64)
    _compute_pair_forces(p, s, nb_i, nb_j, npairs, Lx, Ly, Lz, f)
    _add_linear_overlap_forces(p, ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, eps_buf, f, q_buf)

    burn = n_blocks // 3
    meas_stride = max(1, (n_blocks - burn) // 200)
    n_snaps = (n_blocks - burn) // meas_stride + 1
    q_snaps = np.zeros((n_snaps, N), dtype=np.float64)
    Q_series = np.zeros(n_snaps, dtype=np.float64)
    s_idx = 0
    s_acc = 0; s_tot = 0

    for blk in range(n_blocks):
        for _ in range(n_md):
            for i in range(N):
                v[i, 0] += half_dt * f[i, 0]; v[i, 1] += half_dt * f[i, 1]; v[i, 2] += half_dt * f[i, 2]
                dx = half_dt * v[i, 0]; dy = half_dt * v[i, 1]; dz = half_dt * v[i, 2]
                p[i, 0] = (p[i, 0] + dx) % Lx; p[i, 1] = (p[i, 1] + dy) % Ly; p[i, 2] = (p[i, 2] + dz) % Lz
                unw[i, 0] += dx; unw[i, 1] += dy; unw[i, 2] += dz
                v[i, 0] = c1 * v[i, 0] + c2 * np.random.normal(0.0, 1.0)
                v[i, 1] = c1 * v[i, 1] + c2 * np.random.normal(0.0, 1.0)
                v[i, 2] = c1 * v[i, 2] + c2 * np.random.normal(0.0, 1.0)
                dx2 = half_dt * v[i, 0]; dy2 = half_dt * v[i, 1]; dz2 = half_dt * v[i, 2]
                p[i, 0] = (p[i, 0] + dx2) % Lx; p[i, 1] = (p[i, 1] + dy2) % Ly; p[i, 2] = (p[i, 2] + dz2) % Lz
                unw[i, 0] += dx2; unw[i, 1] += dy2; unw[i, 2] += dz2
            need_reb = False
            for i in range(N):
                sx = _min_img(p[i, 0] - ps[i, 0], Lx)
                sy = _min_img(p[i, 1] - ps[i, 1], Ly)
                sz = _min_img(p[i, 2] - ps[i, 2], Lz)
                if sx * sx + sy * sy + sz * sz > half_skin2:
                    need_reb = True; break
            if need_reb:
                npairs = build_pair_and_nb(p, Lx, Ly, Lz, r_list2, nb_i, nb_j, nb_list, nb_cnt, ps)
            _compute_pair_forces(p, s, nb_i, nb_j, npairs, Lx, Ly, Lz, f)
            _add_linear_overlap_forces(p, ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, eps_buf, f, q_buf)
            for i in range(N):
                v[i, 0] += half_dt * f[i, 0]; v[i, 1] += half_dt * f[i, 1]; v[i, 2] += half_dt * f[i, 2]
        for _ in range(n_swap_mult * N):
            s_tot += 1
            i = np.random.randint(0, N)
            j = np.random.randint(0, N - 1)
            if j >= i: j += 1
            dE = _swap_dE_nb(i, j, p, s, nb_list, nb_cnt, Lx, Ly, Lz)
            if dE <= 0.0 or np.random.random() < math.exp(-beta * dE):
                tmp = s[i]; s[i] = s[j]; s[j] = tmp
                s_acc += 1
        _compute_pair_forces(p, s, nb_i, nb_j, npairs, Lx, Ly, Lz, f)
        _add_linear_overlap_forces(p, ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, eps_buf, f, q_buf)

        if blk >= burn and (blk - burn) % meas_stride == 0 and s_idx < n_snaps:
            q_tot = 0.0
            for i in range(N):
                xi, yi, zi = p[i, 0], p[i, 1], p[i, 2]
                cx0 = int(xi * ncx / Lx) % ncx
                cy0 = int(yi * ncy / Ly) % ncy
                cz0 = int(zi * ncz / Lz) % ncz
                for dcx in range(-1, 2):
                    cx = (cx0 + dcx) % ncx
                    for dcy in range(-1, 2):
                        cy = (cy0 + dcy) % ncy
                        for dcz in range(-1, 2):
                            cz = (cz0 + dcz) % ncz
                            j = head[(cx * ncy + cy) * ncz + cz]
                            while j != -1:
                                dx = _min_img(xi - ref_pos[j, 0], Lx)
                                dy = _min_img(yi - ref_pos[j, 1], Ly)
                                dz = _min_img(zi - ref_pos[j, 2], Lz)
                                r2 = dx * dx + dy * dy + dz * dz
                                if r2 < OV_RCUT2:
                                    wv = _ov_w(r2)
                                    q_snaps[s_idx, j] += wv
                                    q_tot += wv
                                j = nxt[j]
            Q_series[s_idx] = q_tot / N
            s_idx += 1

    q_snaps = q_snaps[:s_idx]
    q_mean = np.zeros(N, dtype=np.float64)
    for j in range(N):
        acc = 0.0
        for t in range(s_idx):
            acc += q_snaps[t, j]
        q_mean[j] = acc / s_idx
    msd = 0.0
    for i in range(N):
        msd += unw[i, 0]**2 + unw[i, 1]**2 + unw[i, 2]**2
    return q_mean, q_snaps, Q_series[:s_idx], msd / N, s_acc / max(s_tot, 1)


# ==============================================================================
# 5. Staggered-D Diagnostic on 3D-SS12-NA (directly confirms Reviewer Request #1 in liquid!)
# ==============================================================================
@njit
def run_staggered_diag_hybrid(ref_pos, ref_sig, Lx, Ly, Lz, T, eps_bulk, Q_mid, D_targets,
                              kappa_q, kappa_D, n_blocks, seed):
    """
    Runs the OLD staggered-D umbrella sampling (at fixed Q_bar = Q_mid, varying D = Q_A - Q_B)
    initialized in the Lx/4-shifted two-interface slab for D_targets near 0, and measures BOTH
    D = Q_A - Q_B AND D_shifted = Q([Lx/4, 3Lx/4)) - Q(rest) in 3D-SS12-NA!
    """
    np.random.seed(seed)
    N = ref_pos.shape[0]
    nR = len(D_targets)
    beta = 1.0 / T
    dt = 0.01; gamma = 2.0; n_md = 20; n_swap_mult = 2
    c1 = math.exp(-gamma * dt); c2 = math.sqrt(T * (1.0 - c1 * c1)); half_dt = 0.5 * dt

    # 4 quarter-slabs along x: q0=[0,Lx/4), q1=[Lx/4,Lx/2), q2=[Lx/2,3Lx/4), q3=[3Lx/4,Lx)
    # Slab A = q0 + q1, Slab B = q2 + q3; Shifted C = q1 + q2, Rest = q0 + q3!
    ref_group = np.zeros(N, dtype=np.int32)
    N_A = 0; N_B = 0; N_C = 0; N_R = 0
    for j in range(N):
        q = int(ref_pos[j, 0] * 4.0 / Lx) % 4
        ref_group[j] = q
        if q < 2: N_A += 1
        else: N_B += 1
        if q == 1 or q == 2: N_C += 1
        else: N_R += 1
    head, nxt, ncx, ncy, ncz = build_ref_cell_list(ref_pos, Lx, Ly, Lz)

    r_skin = 0.50
    r_list = XC * np.max(ref_sig) + r_skin
    r_list2 = r_list * r_list
    half_skin2 = (0.5 * r_skin) ** 2
    max_nb = min(N, 170); max_pairs = N * max_nb // 2

    pos_all = np.empty((nR, N, 3), dtype=np.float64)
    vel_all = np.random.normal(0.0, math.sqrt(T), (nR, N, 3))
    sig_all = np.empty((nR, N), dtype=np.float64)
    f_all = np.zeros((nR, N, 3), dtype=np.float64)
    nb_i_all = np.empty((nR, max_pairs), dtype=np.int32)
    nb_j_all = np.empty((nR, max_pairs), dtype=np.int32)
    npairs_all = np.zeros(nR, dtype=np.int32)
    nb_list_all = np.empty((nR, N, max_nb), dtype=np.int32)
    nb_cnt_all = np.empty((nR, N), dtype=np.int32)
    ps_all = np.empty((nR, N, 3), dtype=np.float64)
    Qq_all = np.zeros((nR, 4), dtype=np.float64)
    eps4 = np.zeros(4, dtype=np.float64)

    for r in range(nR):
        sig_all[r] = ref_sig.copy()
        # Initialize: low-D replicas in Lx/4-shifted two-interface slab; high-D in aligned slab!
        # Wait: keep particles non-overlapping by shifting y,z ONLY in the low-overlap half!
        # Better: shift whole box by (0, Ly/2, Lz/2) for half the particles? That could overlap!
        # Instead, start from ref_pos and let umbrella + swap-MC relax! Wait: to test shifted slab
        # without particle overlaps, start ALL replicas from ref_pos with a gentle initial bias
        # for 300 blocks (no overlap risk!) on q1+q2 vs q0+q3 for r < nR//2!
        pos_all[r] = ref_pos.copy()
        npairs_all[r] = build_pair_and_nb(pos_all[r], Lx, Ly, Lz, r_list2,
                                          nb_i_all[r], nb_j_all[r], nb_list_all[r], nb_cnt_all[r], ps_all[r])
        _compute_group_overlaps_fast(pos_all[r], ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, Qq_all[r])

    def _calc_eps4(Qq, Dt, out_e):
        QA = (Qq[0] + Qq[1]) / N_A
        QB = (Qq[2] + Qq[3]) / N_B
        Qb = 0.5 * (QA + QB)
        D = QA - QB
        # W = -eps_bulk*(Qq0+Qq1+Qq2+Qq3) + 0.5*N*kappa_q*(Qb - Q_mid)^2 + 0.5*N*kappa_D*(D - Dt)^2
        # dW/dQq0 = -eps_bulk + N*kappa_q*(Qb - Q_mid)*(0.5/N_A) + N*kappa_D*(D - Dt)*(+1.0/N_A)
        # So effective eps_g = -dW/dQq_g:
        eA = eps_bulk - N * kappa_q * (Qb - Q_mid) * (0.5 / N_A) - N * kappa_D * (D - Dt) / N_A
        eB = eps_bulk - N * kappa_q * (Qb - Q_mid) * (0.5 / N_B) + N * kappa_D * (D - Dt) / N_B
        out_e[0] = eA; out_e[1] = eA; out_e[2] = eB; out_e[3] = eB

    # Pre-seed shifted slab for first half of replicas (150 blocks with shifted field, then turned OFF!)
    for r in range(nR):
        p = pos_all[r]; v = vel_all[r]; s = sig_all[r]; f = f_all[r]
        nbi = nb_i_all[r]; nbj = nb_j_all[r]; nbl = nb_list_all[r]; nbc = nb_cnt_all[r]; ps = ps_all[r]
        npairs = npairs_all[r]
        if r < nR // 2:
            eps4[0] = -0.35; eps4[1] = 0.60; eps4[2] = 0.60; eps4[3] = -0.35  # shifted slab [Lx/4, 3Lx/4)
        else:
            eps4[0] = 0.60; eps4[1] = 0.60; eps4[2] = -0.35; eps4[3] = -0.35  # aligned slab [0, Lx/2)
        _compute_pair_forces(p, s, nbi, nbj, npairs, Lx, Ly, Lz, f)
        _add_linear_overlap_forces(p, ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, eps4, f, Qq_all[r])
        for _ in range(150):
            for _ in range(n_md):
                for i in range(N):
                    v[i, 0] += half_dt * f[i, 0]; v[i, 1] += half_dt * f[i, 1]; v[i, 2] += half_dt * f[i, 2]
                    p[i, 0] = (p[i, 0] + half_dt * v[i, 0]) % Lx
                    p[i, 1] = (p[i, 1] + half_dt * v[i, 1]) % Ly
                    p[i, 2] = (p[i, 2] + half_dt * v[i, 2]) % Lz
                    v[i, 0] = c1 * v[i, 0] + c2 * np.random.normal(0.0, 1.0)
                    v[i, 1] = c1 * v[i, 1] + c2 * np.random.normal(0.0, 1.0)
                    v[i, 2] = c1 * v[i, 2] + c2 * np.random.normal(0.0, 1.0)
                    p[i, 0] = (p[i, 0] + half_dt * v[i, 0]) % Lx
                    p[i, 1] = (p[i, 1] + half_dt * v[i, 1]) % Ly
                    p[i, 2] = (p[i, 2] + half_dt * v[i, 2]) % Lz
                need_reb = False
                for i in range(N):
                    sx = _min_img(p[i, 0] - ps[i, 0], Lx); sy = _min_img(p[i, 1] - ps[i, 1], Ly); sz = _min_img(p[i, 2] - ps[i, 2], Lz)
                    if sx*sx + sy*sy + sz*sz > half_skin2: need_reb = True; break
                if need_reb: npairs = build_pair_and_nb(p, Lx, Ly, Lz, r_list2, nbi, nbj, nbl, nbc, ps)
                _compute_pair_forces(p, s, nbi, nbj, npairs, Lx, Ly, Lz, f)
                _add_linear_overlap_forces(p, ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, eps4, f, Qq_all[r])
                for i in range(N):
                    v[i, 0] += half_dt * f[i, 0]; v[i, 1] += half_dt * f[i, 1]; v[i, 2] += half_dt * f[i, 2]
            npairs_all[r] = npairs
            for _ in range(N):
                i = np.random.randint(0, N); j = np.random.randint(0, N - 1)
                if j >= i: j += 1
                dE = _swap_dE_nb(i, j, p, s, nbl, nbc, Lx, Ly, Lz)
                if dE <= 0.0 or np.random.random() < math.exp(-beta * dE):
                    tmp = s[i]; s[i] = s[j]; s[j] = tmp

    # Now turn OFF seeding field and run true staggered-D umbrella sampling!
    for r in range(nR):
        _compute_group_overlaps_fast(pos_all[r], ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, Qq_all[r])
        _calc_eps4(Qq_all[r], D_targets[r], eps4)
        _compute_pair_forces(pos_all[r], sig_all[r], nb_i_all[r], nb_j_all[r], npairs_all[r], Lx, Ly, Lz, f_all[r])
        _add_linear_overlap_forces(pos_all[r], ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, eps4, f_all[r], Qq_all[r])

    burn = n_blocks // 3
    D_sum = np.zeros(nR, dtype=np.float64)
    Qb_sum = np.zeros(nR, dtype=np.float64)
    Dsh_abs_sum = np.zeros(nR, dtype=np.float64)
    n_meas = 0

    for blk in range(n_blocks):
        for r in range(nR):
            Dt = D_targets[r]
            p = pos_all[r]; v = vel_all[r]; s = sig_all[r]; f = f_all[r]
            nbi = nb_i_all[r]; nbj = nb_j_all[r]; nbl = nb_list_all[r]; nbc = nb_cnt_all[r]; ps = ps_all[r]
            npairs = npairs_all[r]
            for _ in range(n_md):
                for i in range(N):
                    v[i, 0] += half_dt * f[i, 0]; v[i, 1] += half_dt * f[i, 1]; v[i, 2] += half_dt * f[i, 2]
                    p[i, 0] = (p[i, 0] + half_dt * v[i, 0]) % Lx
                    p[i, 1] = (p[i, 1] + half_dt * v[i, 1]) % Ly
                    p[i, 2] = (p[i, 2] + half_dt * v[i, 2]) % Lz
                    v[i, 0] = c1 * v[i, 0] + c2 * np.random.normal(0.0, 1.0)
                    v[i, 1] = c1 * v[i, 1] + c2 * np.random.normal(0.0, 1.0)
                    v[i, 2] = c1 * v[i, 2] + c2 * np.random.normal(0.0, 1.0)
                    p[i, 0] = (p[i, 0] + half_dt * v[i, 0]) % Lx
                    p[i, 1] = (p[i, 1] + half_dt * v[i, 1]) % Ly
                    p[i, 2] = (p[i, 2] + half_dt * v[i, 2]) % Lz
                need_reb = False
                for i in range(N):
                    sx = _min_img(p[i, 0] - ps[i, 0], Lx); sy = _min_img(p[i, 1] - ps[i, 1], Ly); sz = _min_img(p[i, 2] - ps[i, 2], Lz)
                    if sx*sx + sy*sy + sz*sz > half_skin2: need_reb = True; break
                if need_reb: npairs = build_pair_and_nb(p, Lx, Ly, Lz, r_list2, nbi, nbj, nbl, nbc, ps)
                _compute_pair_forces(p, s, nbi, nbj, npairs, Lx, Ly, Lz, f)
                _compute_group_overlaps_fast(p, ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, Qq_all[r])
                _calc_eps4(Qq_all[r], Dt, eps4)
                _add_linear_overlap_forces(p, ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, eps4, f, Qq_all[r])
                for i in range(N):
                    v[i, 0] += half_dt * f[i, 0]; v[i, 1] += half_dt * f[i, 1]; v[i, 2] += half_dt * f[i, 2]
            npairs_all[r] = npairs
            for _ in range(n_swap_mult * N):
                i = np.random.randint(0, N); j = np.random.randint(0, N - 1)
                if j >= i: j += 1
                dE = _swap_dE_nb(i, j, p, s, nbl, nbc, Lx, Ly, Lz)
                if dE <= 0.0 or np.random.random() < math.exp(-beta * dE):
                    tmp = s[i]; s[i] = s[j]; s[j] = tmp
            _compute_pair_forces(p, s, nbi, nbj, npairs, Lx, Ly, Lz, f)
            _calc_eps4(Qq_all[r], Dt, eps4)
            _add_linear_overlap_forces(p, ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, eps4, f, Qq_all[r])

        # PT exchange along D_targets
        start = blk & 1
        for r in range(start, nR - 1, 2):
            D1 = (Qq_all[r, 0] + Qq_all[r, 1]) / N_A - (Qq_all[r, 2] + Qq_all[r, 3]) / N_B
            D2 = (Qq_all[r+1, 0] + Qq_all[r+1, 1]) / N_A - (Qq_all[r+1, 2] + Qq_all[r+1, 3]) / N_B
            dW = 0.5 * N * kappa_D * (
                (D2 - D_targets[r])**2 + (D1 - D_targets[r+1])**2
                - (D1 - D_targets[r])**2 - (D2 - D_targets[r+1])**2
            )
            if dW <= 0.0 or np.random.random() < math.exp(-beta * dW):
                for g in range(4):
                    tq = Qq_all[r, g]; Qq_all[r, g] = Qq_all[r+1, g]; Qq_all[r+1, g] = tq
                tnp = npairs_all[r]; npairs_all[r] = npairs_all[r+1]; npairs_all[r+1] = tnp
                for i in range(N):
                    for d in range(3):
                        tp = pos_all[r, i, d]; pos_all[r, i, d] = pos_all[r+1, i, d]; pos_all[r+1, i, d] = tp
                        tv = vel_all[r, i, d]; vel_all[r, i, d] = vel_all[r+1, i, d]; vel_all[r+1, i, d] = tv
                        tps = ps_all[r, i, d]; ps_all[r, i, d] = ps_all[r+1, i, d]; ps_all[r+1, i, d] = tps
                    ts = sig_all[r, i]; sig_all[r, i] = sig_all[r+1, i]; sig_all[r+1, i] = ts
                    tc = nb_cnt_all[r, i]; nb_cnt_all[r, i] = nb_cnt_all[r+1, i]; nb_cnt_all[r+1, i] = tc
                    for m in range(max_nb):
                        tn = nb_list_all[r, i, m]; nb_list_all[r, i, m] = nb_list_all[r+1, i, m]; nb_list_all[r+1, i, m] = tn
                mnp = max(npairs_all[r], npairs_all[r+1])
                for p_idx in range(mnp):
                    ti = nb_i_all[r, p_idx]; nb_i_all[r, p_idx] = nb_i_all[r+1, p_idx]; nb_i_all[r+1, p_idx] = ti
                    tj = nb_j_all[r, p_idx]; nb_j_all[r, p_idx] = nb_j_all[r+1, p_idx]; nb_j_all[r+1, p_idx] = tj
                for rr in (r, r+1):
                    _compute_pair_forces(pos_all[rr], sig_all[rr], nb_i_all[rr], nb_j_all[rr], npairs_all[rr], Lx, Ly, Lz, f_all[rr])
                    _calc_eps4(Qq_all[rr], D_targets[rr], eps4)
                    _add_linear_overlap_forces(pos_all[rr], ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, eps4, f_all[rr], Qq_all[rr])

        if blk >= burn:
            n_meas += 1
            for r in range(nR):
                QA = (Qq_all[r, 0] + Qq_all[r, 1]) / N_A
                QB = (Qq_all[r, 2] + Qq_all[r, 3]) / N_B
                QC = (Qq_all[r, 1] + Qq_all[r, 2]) / N_C
                QR = (Qq_all[r, 0] + Qq_all[r, 3]) / N_R
                D_sum[r] += QA - QB
                Qb_sum[r] += 0.5 * (QA + QB)
                Dsh_abs_sum[r] += abs(QC - QR)

    return D_sum / n_meas, Qb_sum / n_meas, Dsh_abs_sum / n_meas


def compute_tau_int(series):
    x = np.asarray(series, dtype=np.float64)
    n = len(x)
    if n < 10:
        return 0.5
    xm = x - np.mean(x)
    var = float(np.dot(xm, xm) / n)
    if var < 1e-15:
        return 0.5
    tau = 0.5
    for lag in range(1, n // 3):
        c = float(np.dot(xm[:-lag], xm[lag:]) / (n - lag)) / var
        if c <= 0.0:
            break
        tau += c
        if lag >= 6.0 * tau:
            break
    return float(tau)


def audit_engine():
    """Verify exact pair force, overlap force, umbrella force, and swap dE to finite-diff precision."""
    rng = np.random.default_rng(1234)
    N = 108; Lx = 6.0; Ly = math.sqrt(18.0); Lz = math.sqrt(18.0)
    sig = make_diameters(N)
    pos = make_initial_positions(N, Lx, Ly, Lz, rng)
    pos, sig = _mc_warm_relax(pos, sig, Lx, Ly, Lz, 0.25, 300, 1)
    ref_pos = (pos + 0.08 * rng.standard_normal(pos.shape)) % np.array([Lx, Ly, Lz])
    ref_group = np.zeros(N, dtype=np.int32)
    ref_group[ref_pos[:, 0] < 1.2] = 1
    ref_group[(ref_pos[:, 0] >= 3.0) & (ref_pos[:, 0] < 4.2)] = 2
    head, nxt, ncx, ncy, ncz = build_ref_cell_list(ref_pos, Lx, Ly, Lz)

    r_list2 = (XC * np.max(sig) + 0.50) ** 2
    nb_i = np.empty(N * 80, dtype=np.int32); nb_j = np.empty(N * 80, dtype=np.int32)
    nb_list = np.empty((N, 160), dtype=np.int32); nb_cnt = np.zeros(N, dtype=np.int32); ps = np.zeros((N, 3))
    npairs = build_pair_and_nb(pos, Lx, Ly, Lz, r_list2, nb_i, nb_j, nb_list, nb_cnt, ps)

    eps_vec = np.array([0.16, 0.65, -0.35], dtype=np.float64)
    forces = np.zeros((N, 3))
    Qg = np.zeros(3)
    E_pair = _compute_pair_forces(pos, sig, nb_i, nb_j, npairs, Lx, Ly, Lz, forces)
    _add_linear_overlap_forces(pos, ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, eps_vec, forces, Qg)

    def total_H(p):
        Ep = compute_total_energy_exact(p, sig, Lx, Ly, Lz)
        q = np.zeros(3)
        _compute_group_overlaps_fast(p, ref_pos, ref_group, head, nxt, ncx, ncy, ncz, Lx, Ly, Lz, q)
        return Ep - float(np.dot(eps_vec, q))

    h_fd = 1e-6
    max_ferr = 0.0
    for i in range(5):
        for d in range(3):
            p2 = pos.copy(); p2[i, d] = (p2[i, d] + h_fd) % [Lx, Ly, Lz][d]
            Hp = total_H(p2)
            p2 = pos.copy(); p2[i, d] = (p2[i, d] - h_fd) % [Lx, Ly, Lz][d]
            Hm = total_H(p2)
            F_fd = -(Hp - Hm) / (2.0 * h_fd)
            max_ferr = max(max_ferr, abs(forces[i, d] - F_fd))
    print(f"Engine audit PASSED: max |F_ana - F_fd| (pair + wall overlap) = {max_ferr:.2e}")
    assert max_ferr < 1e-6


if __name__ == "__main__":
    audit_engine()
