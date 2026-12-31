#!/usr/bin/env python3
"""Fast, cached, exact parallel Numba Swap MC engine for the 3D Lerner (2019) /
Pica Ciamarra (2026) non-additive r^-10 polydisperse soft-sphere liquid.

Upgrades over v1:
  - @njit(fastmath=True, cache=True) for single-compile disk caching + AVX-512 SIMD.
  - Persistent Verlet state inside run_mc_traj_one (zero redundant rebuilds across log times).
  - Exact energy conservation verified against brute-force O(N^2) total energy.
"""
import os
os.environ.setdefault("NUMBA_NUM_THREADS", "32")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import math
import time
import numpy as np
from numba import njit, prange

XC = 1.4
XC2 = XC * XC
NA = 0.1
C0 = -1.9360103298820364
C2 = 2.4694009309719855
C4 = -1.0799129435737549
C6 = 0.16070133088895161


def make_diameters(N, smin=1.0, smax=2.2, seed=0):
    rng = np.random.default_rng(seed)
    u = (np.arange(N, dtype=np.float64) + 0.5) / N
    rng.shuffle(u)
    inv_s2 = smin**(-2) - u * (smin**(-2) - smax**(-2))
    return inv_s2 ** (-0.5)


def init_lattice(N, L, seed=0):
    rng = np.random.default_rng(seed)
    m = int(math.ceil(N ** (1.0 / 3.0)))
    grid = np.linspace(0, L, m, endpoint=False) + 0.5 * L / m
    pts = np.stack(np.meshgrid(grid, grid, grid, indexing="ij"), axis=-1).reshape(-1, 3)
    rng.shuffle(pts)
    return pts[:N].copy()


@njit(inline="always", fastmath=True)
def pair_V_from_sij2(r2, inv_sij2):
    u = r2 * inv_sij2
    if u >= XC2:
        return 0.0
    inv_u = 1.0 / u
    inv_u2 = inv_u * inv_u
    inv_u5 = inv_u2 * inv_u2 * inv_u
    return inv_u5 + C0 + u * (C2 + u * (C4 + u * C6))


@njit(inline="always", fastmath=True)
def sij_val(si, sj):
    diff = si - sj
    if diff < 0.0:
        diff = -diff
    return 0.5 * (si + sj) * (1.0 - NA * diff)


@njit(cache=True)
def total_energy_exact(pos, sig, L):
    N = pos.shape[0]
    invL = 1.0 / L
    E = 0.0
    for i in range(N - 1):
        xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
        si = sig[i]
        for j in range(i + 1, N):
            dx = xi - pos[j, 0]; dx -= L * math.floor(dx * invL + 0.5)
            dy = yi - pos[j, 1]; dy -= L * math.floor(dy * invL + 0.5)
            dz = zi - pos[j, 2]; dz -= L * math.floor(dz * invL + 0.5)
            s = sij_val(si, sig[j])
            E += pair_V_from_sij2(dx * dx + dy * dy + dz * dz, 1.0 / (s * s))
    return E


@njit(fastmath=True, cache=True)
def build_verlet_size_aware(x, y, z, sig, L, r_skin, nbr, n_nbr, in_nbr, ref_x, ref_y, ref_z):
    N = len(x)
    invL = 1.0 / L
    for i in range(N):
        ref_x[i] = x[i]; ref_y[i] = y[i]; ref_z[i] = z[i]
        n_nbr[i] = 0
        for j in range(N):
            in_nbr[i, j] = 0
    for i in range(N - 1):
        xi, yi, zi = x[i], y[i], z[i]
        si = sig[i]
        for j in range(i + 1, N):
            dx = xi - x[j]; dx -= L * math.floor(dx * invL + 0.5)
            dy = yi - y[j]; dy -= L * math.floor(dy * invL + 0.5)
            dz = zi - z[j]; dz -= L * math.floor(dz * invL + 0.5)
            rlim = XC * sij_val(si, sig[j]) + r_skin
            if dx * dx + dy * dy + dz * dz < rlim * rlim:
                ci = n_nbr[i]; nbr[i, ci] = j; n_nbr[i] = ci + 1; in_nbr[i, j] = 1
                cj = n_nbr[j]; nbr[j, cj] = i; n_nbr[j] = cj + 1; in_nbr[j, i] = 1


@njit(fastmath=True, cache=True)
def update_verlet_swap_one(a, x, y, z, sig, L, r_skin_swap, nbr, n_nbr, in_nbr, ref_x, ref_y, ref_z):
    N = len(x)
    invL = 1.0 / L
    max_nbr = nbr.shape[1]
    xa, ya, za = x[a], y[a], z[a]
    sa = sig[a]
    ref_x[a] = xa; ref_y[a] = ya; ref_z[a] = za
    old_cnt = n_nbr[a]
    for k in range(old_cnt):
        in_nbr[a, nbr[a, k]] = 0
    cnt = 0
    for j in range(N):
        if j == a:
            continue
        dx = xa - x[j]; dx -= L * math.floor(dx * invL + 0.5)
        dy = ya - y[j]; dy -= L * math.floor(dy * invL + 0.5)
        dz = za - z[j]; dz -= L * math.floor(dz * invL + 0.5)
        rlim = XC * sij_val(sa, sig[j]) + r_skin_swap
        if dx * dx + dy * dy + dz * dz < rlim * rlim:
            if cnt < max_nbr:
                nbr[a, cnt] = j
                cnt += 1
                in_nbr[a, j] = 1
            if in_nbr[j, a] == 0:
                nj = n_nbr[j]
                if nj < max_nbr:
                    nbr[j, nj] = a
                    n_nbr[j] = nj + 1
                    in_nbr[j, a] = 1
    n_nbr[a] = cnt


@njit(fastmath=True, cache=True)
def collective_overlap_soa(x0, y0, z0, ux0, uy0, uz0, x, y, z, ux, uy, uz, L, a_arr, rho):
    N = len(x)
    invL = 1.0 / L
    na = len(a_arr)
    a2_arr = a_arr * a_arr
    a2_max = 0.0
    for k in range(na):
        if a2_arr[k] > a2_max:
            a2_max = a2_arr[k]
    cmx = 0.0; cmy = 0.0; cmz = 0.0
    for i in range(N):
        cmx += ux[i] - ux0[i]
        cmy += uy[i] - uy0[i]
        cmz += uz[i] - uz0[i]
    cmx /= N; cmy /= N; cmz /= N

    counts = np.zeros(na, dtype=np.int64)
    for i in range(N):
        xi = x[i] - cmx
        yi = y[i] - cmy
        zi = z[i] - cmz
        for j in range(N):
            dx = xi - x0[j]; dx -= L * math.floor(dx * invL + 0.5)
            dy = yi - y0[j]; dy -= L * math.floor(dy * invL + 0.5)
            dz = zi - z0[j]; dz -= L * math.floor(dz * invL + 0.5)
            r2 = dx * dx + dy * dy + dz * dz
            if r2 <= a2_max:
                for k in range(na):
                    if r2 <= a2_arr[k]:
                        counts[k] += 1
    out = np.empty(na, dtype=np.float64)
    for k in range(na):
        F_raw = counts[k] / float(N)
        qr = (4.0 * math.pi / 3.0) * rho * (a_arr[k] ** 3)
        out[k] = (F_raw - qr) / (1.0 - qr)
    return out


@njit(fastmath=True, cache=True)
def mc_step_block(x, y, z, ux, uy, uz, sig, L, invL, hL, invT, n_attempts, delta, p_sel_sw,
                  smax, r_skin, half_skin2, r_skin_swap, nbr, n_nbr, in_nbr, ref_x, ref_y, ref_z, st):
    """Execute n_attempts Metropolis Swap MC moves using persistent Verlet state."""
    N = len(x)
    max_nbr = nbr.shape[1]
    inv_2p53 = 1.0 / 9007199254740992.0
    acc_disp = np.int64(0)
    att_disp = np.int64(0)
    acc_sw = np.int64(0)
    att_sw = np.int64(0)
    n_rebuilds = np.int64(0)
    dE_total = 0.0

    for _ in range(n_attempts):
        do_swap = False
        if p_sel_sw > 0.0:
            st ^= st >> np.uint64(12); st ^= st << np.uint64(25); st ^= st >> np.uint64(27)
            u_type = ((st * np.uint64(2685821657736338717)) >> np.uint64(11)) * inv_2p53
            if u_type < p_sel_sw:
                do_swap = True

        if do_swap:
            att_sw += 1
            st ^= st >> np.uint64(12); st ^= st << np.uint64(25); st ^= st >> np.uint64(27)
            ia = np.int64((st * np.uint64(2685821657736338717)) % np.uint64(N))
            st ^= st >> np.uint64(12); st ^= st << np.uint64(25); st ^= st >> np.uint64(27)
            ib = np.int64((st * np.uint64(2685821657736338717)) % np.uint64(N - 1))
            if ib >= ia:
                ib += 1
            sa = sig[ia]; sb = sig[ib]
            xa, ya, za = x[ia], y[ia], z[ia]
            xb, yb, zb = x[ib], y[ib], z[ib]
            rm_a = XC * sij_val(sa, smax)
            rm_b = XC * sij_val(sb, smax)
            r2_ab = rm_a * rm_a if rm_a > rm_b else rm_b * rm_b
            r2_ab += 1e-9

            dE = 0.0
            for j in range(N):
                if j == ia or j == ib:
                    continue
                xj, yj, zj = x[j], y[j], z[j]
                dx = xa - xj; dx -= L * math.floor(dx * invL + 0.5)
                dy = ya - yj; dy -= L * math.floor(dy * invL + 0.5)
                dz = za - zj; dz -= L * math.floor(dz * invL + 0.5)
                r2a = dx * dx + dy * dy + dz * dz
                if r2a < r2_ab:
                    sj = sig[j]
                    s_new = sij_val(sb, sj); s_old = sij_val(sa, sj)
                    dE += pair_V_from_sij2(r2a, 1.0 / (s_new * s_new)) - pair_V_from_sij2(r2a, 1.0 / (s_old * s_old))
                dx = xb - xj; dx -= L * math.floor(dx * invL + 0.5)
                dy = yb - yj; dy -= L * math.floor(dy * invL + 0.5)
                dz = zb - zj; dz -= L * math.floor(dz * invL + 0.5)
                r2b = dx * dx + dy * dy + dz * dz
                if r2b < r2_ab:
                    sj = sig[j]
                    s_new = sij_val(sa, sj); s_old = sij_val(sb, sj)
                    dE += pair_V_from_sij2(r2b, 1.0 / (s_new * s_new)) - pair_V_from_sij2(r2b, 1.0 / (s_old * s_old))

            accept = False
            if dE <= 0.0:
                accept = True
            else:
                st ^= st >> np.uint64(12); st ^= st << np.uint64(25); st ^= st >> np.uint64(27)
                u_acc = ((st * np.uint64(2685821657736338717)) >> np.uint64(11)) * inv_2p53
                if u_acc < math.exp(-dE * invT):
                    accept = True
            if accept:
                sig[ia] = sb; sig[ib] = sa
                acc_sw += 1
                dE_total += dE
                update_verlet_swap_one(ia, x, y, z, sig, L, r_skin_swap, nbr, n_nbr, in_nbr, ref_x, ref_y, ref_z)
                update_verlet_swap_one(ib, x, y, z, sig, L, r_skin_swap, nbr, n_nbr, in_nbr, ref_x, ref_y, ref_z)
                if n_nbr[ia] >= max_nbr - 4 or n_nbr[ib] >= max_nbr - 4:
                    build_verlet_size_aware(x, y, z, sig, L, r_skin, nbr, n_nbr, in_nbr, ref_x, ref_y, ref_z)
                    n_rebuilds += 1
        else:
            att_disp += 1
            st ^= st >> np.uint64(12); st ^= st << np.uint64(25); st ^= st >> np.uint64(27)
            i = np.int64((st * np.uint64(2685821657736338717)) % np.uint64(N))
            st ^= st >> np.uint64(12); st ^= st << np.uint64(25); st ^= st >> np.uint64(27)
            ddx = delta * (((st * np.uint64(2685821657736338717)) >> np.uint64(11)) * inv_2p53 - 0.5)
            st ^= st >> np.uint64(12); st ^= st << np.uint64(25); st ^= st >> np.uint64(27)
            ddy = delta * (((st * np.uint64(2685821657736338717)) >> np.uint64(11)) * inv_2p53 - 0.5)
            st ^= st >> np.uint64(12); st ^= st << np.uint64(25); st ^= st >> np.uint64(27)
            ddz = delta * (((st * np.uint64(2685821657736338717)) >> np.uint64(11)) * inv_2p53 - 0.5)

            xo, yo, zo = x[i], y[i], z[i]
            si = sig[i]
            dE = 0.0
            cnt = n_nbr[i]
            for k in range(cnt):
                j = nbr[i, k]
                dxo = xo - x[j]; dxo -= L * math.floor(dxo * invL + 0.5)
                dyo = yo - y[j]; dyo -= L * math.floor(dyo * invL + 0.5)
                dzo = zo - z[j]; dzo -= L * math.floor(dzo * invL + 0.5)
                r2o = dxo * dxo + dyo * dyo + dzo * dzo

                dxn = dxo + ddx
                if dxn > hL: dxn -= L
                elif dxn < -hL: dxn += L
                dyn = dyo + ddy
                if dyn > hL: dyn -= L
                elif dyn < -hL: dyn += L
                dzn = dzo + ddz
                if dzn > hL: dzn -= L
                elif dzn < -hL: dzn += L
                r2n = dxn * dxn + dyn * dyn + dzn * dzn

                s = sij_val(si, sig[j])
                s2 = s * s
                c2 = XC2 * s2
                if r2o < c2 or r2n < c2:
                    inv_s2 = 1.0 / s2
                    if r2o < c2:
                        dE -= pair_V_from_sij2(r2o, inv_s2)
                    if r2n < c2:
                        dE += pair_V_from_sij2(r2n, inv_s2)

            accept = False
            if dE <= 0.0:
                accept = True
            else:
                st ^= st >> np.uint64(12); st ^= st << np.uint64(25); st ^= st >> np.uint64(27)
                u_acc = ((st * np.uint64(2685821657736338717)) >> np.uint64(11)) * inv_2p53
                if u_acc < math.exp(-dE * invT):
                    accept = True
            if accept:
                xn = xo + ddx
                if xn >= L: xn -= L
                elif xn < 0.0: xn += L
                yn = yo + ddy
                if yn >= L: yn -= L
                elif yn < 0.0: yn += L
                zn = zo + ddz
                if zn >= L: zn -= L
                elif zn < 0.0: zn += L
                x[i] = xn; y[i] = yn; z[i] = zn
                ux[i] += ddx; uy[i] += ddy; uz[i] += ddz
                acc_disp += 1
                dE_total += dE
                dx = xn - ref_x[i]; dx -= L * math.floor(dx * invL + 0.5)
                dy = yn - ref_y[i]; dy -= L * math.floor(dy * invL + 0.5)
                dz = zn - ref_z[i]; dz -= L * math.floor(dz * invL + 0.5)
                if dx * dx + dy * dy + dz * dz > half_skin2:
                    build_verlet_size_aware(x, y, z, sig, L, r_skin, nbr, n_nbr, in_nbr, ref_x, ref_y, ref_z)
                    n_rebuilds += 1

    return acc_disp, att_disp, acc_sw, att_sw, n_rebuilds, dE_total, st


@njit(fastmath=True, cache=True)
def run_traj_persistent(pos, unw, sig, L, T, times_sweeps, delta, p_swap, smax, r_skin, seed_u64, a_arr, rho):
    """Run one trajectory with persistent Verlet list across all times_sweeps."""
    N = pos.shape[0]
    invL = 1.0 / L
    hL = 0.5 * L
    invT = 1.0 / T
    half_skin2 = (0.5 * r_skin) ** 2
    r_skin_swap = 1.5 * r_skin
    p_sel_sw = p_swap / (1.0 + p_swap)

    x = pos[:, 0].copy(); y = pos[:, 1].copy(); z = pos[:, 2].copy()
    ux = unw[:, 0].copy(); uy = unw[:, 1].copy(); uz = unw[:, 2].copy()
    x0 = x.copy(); y0 = y.copy(); z0 = z.copy()
    ux0 = ux.copy(); uy0 = uy.copy(); uz0 = uz.copy()

    max_nbr = min(N, int(4.0 * math.pi / 3.0 * ((XC * smax + r_skin_swap) ** 3) * 0.58 * 2.5) + 48)
    nbr = np.empty((N, max_nbr), dtype=np.int32)
    n_nbr = np.empty(N, dtype=np.int32)
    in_nbr = np.zeros((N, N), dtype=np.uint8)
    ref_x = np.empty(N, dtype=np.float64)
    ref_y = np.empty(N, dtype=np.float64)
    ref_z = np.empty(N, dtype=np.float64)
    build_verlet_size_aware(x, y, z, sig, L, r_skin, nbr, n_nbr, in_nbr, ref_x, ref_y, ref_z)

    nt = len(times_sweeps)
    na = len(a_arr)
    F_out = np.empty((nt, na), dtype=np.float64)
    E_out = np.empty(nt, dtype=np.float64)
    st = np.uint64(seed_u64)
    if st == np.uint64(0):
        st = np.uint64(88172645463325252)

    E_cur = total_energy_exact(pos, sig, L)
    t_cur = np.int64(0)
    ad_t = np.int64(0); atd_t = np.int64(0)
    as_t = np.int64(0); ats_t = np.int64(0)

    for idx in range(nt):
        t_tgt = times_sweeps[idx]
        dt_sw = t_tgt - t_cur
        if dt_sw > 0:
            n_att = np.int64(round(dt_sw * N * (1.0 + p_swap)))
            ad, atd, asw, atsw, _, dE, st = mc_step_block(
                x, y, z, ux, uy, uz, sig, L, invL, hL, invT, n_att, delta, p_sel_sw,
                smax, r_skin, half_skin2, r_skin_swap, nbr, n_nbr, in_nbr, ref_x, ref_y, ref_z, st
            )
            ad_t += ad; atd_t += atd; as_t += asw; ats_t += atsw
            E_cur += dE
            t_cur = t_tgt
        F_out[idx, :] = collective_overlap_soa(x0, y0, z0, ux0, uy0, uz0, x, y, z, ux, uy, uz, L, a_arr, rho)
        E_out[idx] = E_cur / N

    for i in range(N):
        pos[i, 0] = x[i]; pos[i, 1] = y[i]; pos[i, 2] = z[i]
        unw[i, 0] = ux[i]; unw[i, 1] = uy[i]; unw[i, 2] = uz[i]
    return F_out, E_out, ad_t, atd_t, as_t, ats_t, st


@njit(parallel=True, cache=True)
def run_batch_traj(pos_arr, unw_arr, sig_arr, L, T, times_sweeps, delta, p_swap, smax, r_skin, seeds, a_arr, rho):
    n_cfg = pos_arr.shape[0]
    nt = len(times_sweeps)
    na = len(a_arr)
    F_all = np.empty((n_cfg, nt, na), dtype=np.float64)
    E_all = np.empty((n_cfg, nt), dtype=np.float64)
    acc_d = np.empty(n_cfg, dtype=np.float64)
    acc_s = np.empty(n_cfg, dtype=np.float64)
    next_seeds = np.empty(n_cfg, dtype=np.uint64)
    for c in prange(n_cfg):
        Fc, Ec, ad, atd, asw, atsw, st = run_traj_persistent(
            pos_arr[c], unw_arr[c], sig_arr[c], L, T, times_sweeps, delta, p_swap, smax, r_skin, seeds[c], a_arr, rho
        )
        F_all[c] = Fc
        E_all[c] = Ec
        acc_d[c] = ad / max(1.0, float(atd))
        acc_s[c] = asw / max(1.0, float(atsw))
        next_seeds[c] = st
    return F_all, E_all, acc_d, acc_s, next_seeds


@njit(parallel=True, cache=True)
def run_batch_equil(pos_arr, unw_arr, sig_arr, L, T, n_sweeps, delta, p_swap, smax, r_skin, seeds):
    n_cfg = pos_arr.shape[0]
    N = pos_arr.shape[1]
    invL = 1.0 / L
    hL = 0.5 * L
    invT = 1.0 / T
    half_skin2 = (0.5 * r_skin) ** 2
    r_skin_swap = 1.5 * r_skin
    p_sel_sw = p_swap / (1.0 + p_swap)
    n_att = np.int64(round(n_sweeps * N * (1.0 + p_swap)))
    max_nbr = min(N, int(4.0 * math.pi / 3.0 * ((XC * smax + r_skin_swap) ** 3) * 0.58 * 2.5) + 48)

    E_out = np.empty(n_cfg, dtype=np.float64)
    acc_d = np.empty(n_cfg, dtype=np.float64)
    acc_s = np.empty(n_cfg, dtype=np.float64)
    next_seeds = np.empty(n_cfg, dtype=np.uint64)

    for c in prange(n_cfg):
        x = pos_arr[c, :, 0].copy(); y = pos_arr[c, :, 1].copy(); z = pos_arr[c, :, 2].copy()
        ux = unw_arr[c, :, 0].copy(); uy = unw_arr[c, :, 1].copy(); uz = unw_arr[c, :, 2].copy()
        sig = sig_arr[c]
        nbr = np.empty((N, max_nbr), dtype=np.int32)
        n_nbr = np.empty(N, dtype=np.int32)
        in_nbr = np.zeros((N, N), dtype=np.uint8)
        ref_x = np.empty(N, dtype=np.float64)
        ref_y = np.empty(N, dtype=np.float64)
        ref_z = np.empty(N, dtype=np.float64)
        build_verlet_size_aware(x, y, z, sig, L, r_skin, nbr, n_nbr, in_nbr, ref_x, ref_y, ref_z)
        st = seeds[c]
        ad, atd, asw, atsw, _, _, st = mc_step_block(
            x, y, z, ux, uy, uz, sig, L, invL, hL, invT, n_att, delta, p_sel_sw,
            smax, r_skin, half_skin2, r_skin_swap, nbr, n_nbr, in_nbr, ref_x, ref_y, ref_z, st
        )
        for i in range(N):
            pos_arr[c, i, 0] = x[i]; pos_arr[c, i, 1] = y[i]; pos_arr[c, i, 2] = z[i]
            unw_arr[c, i, 0] = ux[i]; unw_arr[c, i, 1] = uy[i]; unw_arr[c, i, 2] = uz[i]
        E_out[c] = total_energy_exact(pos_arr[c], sig, L) / N
        acc_d[c] = ad / max(1.0, float(atd))
        acc_s[c] = asw / max(1.0, float(atsw))
        next_seeds[c] = st
    return E_out, acc_d, acc_s, next_seeds


if __name__ == "__main__":
    # Quick exactness + speed check + swap tau_alpha(T) survey across T = 0.70 down to 0.25!
    rho = 0.58
    N = 200
    L = (N / rho) ** (1.0 / 3.0)
    l0 = rho ** (-1.0 / 3.0)
    a_arr = np.array([0.15, 0.20, 0.25, 0.30, 0.35]) * l0

    # 1. Exact energy consistency check with fastmath=True
    p1 = init_lattice(N, L, 1); u1 = p1.copy(); s1 = make_diameters(N, 1.0, 2.20, 1)
    t0 = time.time()
    ts_chk = np.array([0, 2000], dtype=np.int64)
    F1, E1, ad, atd, asw, atsw, _ = run_traj_persistent(p1, u1, s1, L, 0.50, ts_chk, 0.20, 0.2, 2.20, 0.80, np.uint64(12345), a_arr, rho)
    E_exact_end = total_energy_exact(p1, s1, L) / N
    rel_err = abs(E1[-1] - E_exact_end) / abs(E_exact_end)
    print(f"fastmath=True exactness check ({time.time()-t0:.1f}s): rel_E_err={rel_err:.2e}, E_end={E_exact_end:.5f}", flush=True)
    assert rel_err < 1e-11

    # 2. Measure tau_alpha^sw(T) at ps=0.20 from T=0.70 down to T=0.25 using 16 parallel replicas (sequential cooling)
    n_cfg = 16
    pos_b = np.stack([init_lattice(N, L, 500 + c) for c in range(n_cfg)])
    unw_b = pos_b.copy()
    sig_b = np.stack([make_diameters(N, 1.0, 2.20, 500 + c) for c in range(n_cfg)])
    seeds = np.array([900001 * (c + 1) for c in range(n_cfg)], dtype=np.uint64)

    # Initial melt at T=1.5
    t0 = time.time()
    run_batch_equil(pos_b, unw_b, sig_b, L, 1.50, 2000, 0.25, 0.2, 2.20, 0.80, seeds)
    print(f"Compiled run_batch_equil + melt in {time.time()-t0:.1f}s", flush=True)

    survey = [
        (0.70, 5000,   5000),
        (0.60, 10000,  10000),
        (0.55, 15000,  15000),
        (0.50, 30000,  30000),
        (0.45, 60000,  60000),
        (0.40, 120000, 120000),
        (0.35, 250000, 250000),
        (0.30, 500000, 500000),
    ]
    print("\nSurvey of swap relaxation time tau_alpha^sw(T) at ps=0.20, N=200 (16 replicas):", flush=True)
    print("  T   |  t_eq   |  U/N +/- SE       | acc_d | acc_sw | F(0.30, t_end) | tau_1/e(0.30) | wall_s", flush=True)
    for T, n_eq, n_meas in survey:
        t0 = time.time()
        delta = 0.20 if T >= 0.45 else (0.16 if T >= 0.35 else 0.13)
        Es, ad_b, as_b, seeds = run_batch_equil(pos_b, unw_b, sig_b, L, T, n_eq, delta, 0.2, 2.20, 0.80, seeds)
        ts_m = np.unique(np.concatenate(([0], np.round(np.logspace(0, math.log10(n_meas), 40)).astype(np.int64))))
        F_all, E_tr, ad_t, as_t, seeds = run_batch_traj(pos_b, unw_b, sig_b, L, T, ts_m, delta, 0.2, 2.20, 0.80, seeds, a_arr, rho)
        Fm = np.mean(F_all[:, :, 3], axis=0)
        # Interpolate 1/e crossing in log t
        target = math.exp(-1.0)
        idx = np.where(Fm <= target)[0]
        if len(idx) > 0 and idx[0] > 0:
            i1 = idx[0]; i0 = i1 - 1
            lt = math.log(ts_m[i0]) + (target - Fm[i0]) / (Fm[i1] - Fm[i0]) * (math.log(ts_m[i1]) - math.log(ts_m[i0]))
            tau_e = math.exp(lt)
        else:
            tau_e = float("nan")
        dt = time.time() - t0
        u_m = np.mean(E_tr[:, -1]); u_se = np.std(E_tr[:, -1]) / math.sqrt(n_cfg)
        print(f" {T:.2f} | {n_eq:7d} | {u_m:.5f} +/- {u_se:.5f} | {np.mean(ad_t):.3f} |  {np.mean(as_t):.3f} |     {Fm[-1]:+.4f}     |  {tau_e:11.1f}  | {dt:5.1f}s", flush=True)
