#!/usr/bin/env python3
"""
Production 3D Hybrid Lubrication / Granular Dynamics (HLGD) + Screened
Electrostatic Repulsion (ERM) + Cundall-Strack Coulomb Friction Simulator
for Physics Commons Problem PC-007919.

Matches the 3D bidisperse non-Brownian suspension model of:
  - Bhowmik, Phys. Rev. E 113, L053402 (2026) [arXiv:2506.13316]
  - Bhowmik & Ness, Soft Matter 22, 7533-7540 (2026) [arXiv:2603.09620]
  - Mari, Seto, Morris & Denn, J. Rheol. 58, 1693 (2014) [arXiv:1403.6793]
  - Li, Royer & Ness (2023) [arXiv:2307.13802]

Activity modes (act_mode):
  0: Passive (no activity)
  1: Discrete 8-corner fixed-interval RTP (Bhowmik & Ness 2026)
  2: Continuous-S^2 Poisson RTP (rate 1/tau_p)
  3: Continuous-S^2 Active Brownian Particles (ABP, D_r = 1/(2*tau_p))
  4: Continuous 3D Gaussian AOUP (corr time tau_p, rms |f^a| = f^a)
  5: Isotropic discrete 8-corner fixed-interval tumbling active torques
  6: Continuous-S^2 Active Brownian Torques (D_r = 1/(2*tau_p))
  7: Uniform chiral spinners T^a = tau_a * z_hat (tau_a<0 co-rotating, >0 counter-rotating)
  8: Racemic 50:50 +-tau_a * z_hat spinners
  9: Continuous-S^2 fixed-interval RTP

Usage:
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 simulate_hlgd.py --campaign <1|2|3|4|all> [--workers 8]
"""
import argparse
import csv
import math
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
from numba import njit


# =============================================================================
# INITIALIZATION & LUBRICATION LOOKUP TABLE
# =============================================================================
def init_bidisperse(N, phi, seed=42, a_small=1.0, ratio=1.4):
    """Create overlap-free 50:50 bidisperse sphere packing in cubic box L^3."""
    rng = np.random.default_rng(seed)
    n1 = N // 2
    rad = np.empty(N, dtype=np.float64)
    rad[:n1] = a_small
    rad[n1:] = a_small * ratio
    ptype = np.zeros(N, dtype=np.int32)
    ptype[n1:] = 1
    perm = rng.permutation(N)
    rad = rad[perm]
    ptype = ptype[perm]

    vol_p = float(np.sum((4.0 / 3.0) * math.pi * rad ** 3))
    L = (vol_p / phi) ** (1.0 / 3.0)

    m = int(math.ceil(N ** (1.0 / 3.0)))
    grid = np.linspace(0.5 * L / m, L * (1.0 - 0.5 / m), m)
    gx, gy, gz = np.meshgrid(grid, grid, grid, indexing='ij')
    pts = np.column_stack([gx.ravel(), gy.ravel(), gz.ravel()])[:N]
    pos = (pts + rng.uniform(-0.18 * L / m, 0.18 * L / m, size=(N, 3))) % L
    pos = np.ascontiguousarray(pos, dtype=np.float64)
    _relax_overlaps(pos, rad, L, max_iter=1500)
    return pos, rad, ptype, L


@njit(cache=True)
def _relax_overlaps(pos, rad, L, max_iter=1500):
    N = pos.shape[0]
    inv_L = 1.0 / L
    rc = 2.85
    nc = int(L / rc)
    if nc < 3:
        nc = 3
    cell_size = L / nc
    inv_cs = 1.0 / cell_size
    n_cells = nc * nc * nc
    head = np.empty(n_cells, dtype=np.int32)
    nxt = np.empty(N, dtype=np.int32)
    disp = np.empty((N, 3), dtype=np.float64)

    for _ in range(max_iter):
        for c in range(n_cells):
            head[c] = -1
        for i in range(N):
            cx = int(pos[i, 0] * inv_cs) % nc
            cy = int(pos[i, 1] * inv_cs) % nc
            cz = int(pos[i, 2] * inv_cs) % nc
            c = (cx * nc + cy) * nc + cz
            nxt[i] = head[c]
            head[c] = i
            disp[i, 0] = 0.0
            disp[i, 1] = 0.0
            disp[i, 2] = 0.0

        max_ov = 0.0
        for cx in range(nc):
            for cy in range(nc):
                for cz in range(nc):
                    c1 = (cx * nc + cy) * nc + cz
                    i = head[c1]
                    while i != -1:
                        xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
                        ri = rad[i]
                        for dx_c in range(-1, 2):
                            nx_c = (cx + dx_c) % nc
                            for dy_c in range(-1, 2):
                                ny_c = (cy + dy_c) % nc
                                for dz_c in range(-1, 2):
                                    nz_c = (cz + dz_c) % nc
                                    c2 = (nx_c * nc + ny_c) * nc + nz_c
                                    j = head[c2]
                                    while j != -1:
                                        if j > i:
                                            dx = pos[j, 0] - xi
                                            dx -= L * math.floor(dx * inv_L + 0.5)
                                            dy = pos[j, 1] - yi
                                            dy -= L * math.floor(dy * inv_L + 0.5)
                                            dz = pos[j, 2] - zi
                                            dz -= L * math.floor(dz * inv_L + 0.5)
                                            r2 = dx * dx + dy * dy + dz * dz
                                            asum = ri + rad[j]
                                            if r2 < asum * asum:
                                                r = math.sqrt(r2) if r2 > 1e-18 else 1e-9
                                                ov = asum - r
                                                if ov > max_ov:
                                                    max_ov = ov
                                                fac = 0.35 * ov / r
                                                disp[i, 0] -= fac * dx
                                                disp[i, 1] -= fac * dy
                                                disp[i, 2] -= fac * dz
                                                disp[j, 0] += fac * dx
                                                disp[j, 1] += fac * dy
                                                disp[j, 2] += fac * dz
                                        j = nxt[j]
                        i = nxt[i]
        for i in range(N):
            pos[i, 0] = (pos[i, 0] + disp[i, 0]) % L
            pos[i, 1] = (pos[i, 1] + disp[i, 1]) % L
            pos[i, 2] = (pos[i, 2] + disp[i, 2]) % L
        if max_ov < 5e-4:
            break


def build_lub_lut(a_s, a_l, eta_f):
    """Kim-Karrila / Li-Royer-Ness (2023) pairwise lubrication prefactors."""
    rads = (a_s, a_l)
    XA_inv = np.zeros(4); XA_log = np.zeros(4)
    YA_log = np.zeros(4); YB1_log = np.zeros(4); YB2_log = np.zeros(4)
    YC1_log = np.zeros(4); YC12_log = np.zeros(4); YC2_log = np.zeros(4)
    for t1 in range(2):
        for t2 in range(2):
            a1 = rads[t1]; a2 = rads[t2]
            b = a2 / a1; opb = 1.0 + b
            cA = 6.0 * math.pi * eta_f * a1
            cB = 4.0 * math.pi * eta_f * a1 * a1
            cC = 8.0 * math.pi * eta_f * a1 ** 3
            idx = t1 * 2 + t2
            XA_inv[idx] = cA * 2.0 * (b * b) / (opb ** 3)
            XA_log[idx] = cA * (b * (1.0 + 7.0 * b + b * b)) / (5.0 * opb ** 3)
            YA_log[idx] = cA * (4.0 * b * (2.0 + b + 2.0 * b * b)) / (15.0 * opb ** 3)
            YB1_log[idx] = -cB * (b * (4.0 + b)) / (5.0 * opb * opb)
            YB2_log[idx] = -cB * (b * b * (4.0 * b + 1.0)) / (5.0 * opb * opb)
            YC1_log[idx] = cC * (2.0 * b) / (5.0 * opb)
            YC12_log[idx] = cC * (b * b) / (10.0 * opb)
            YC2_log[idx] = cC * (2.0 * b ** 4) / (5.0 * opb)
    return XA_inv, XA_log, YA_log, YB1_log, YB2_log, YC1_log, YC12_log, YC2_log


# =============================================================================
# LEES-EDWARDS CELL NEIGHBOR LIST & VELOCITY-VERLET INTEGRATOR
# =============================================================================
@njit(cache=True)
def _build_nblist_le(pos, rad, ptype, L, x_sh, h_skin, h_int_max, h_max_fac, h_min_fac, max_pairs,
                     nb_i, nb_j, nb_asum, nb_hmax, nb_hmin, nb_rc2, nb_id, head, nxt, nc):
    N = pos.shape[0]
    inv_L = 1.0 / L
    cell_size = L / nc
    inv_cs = 1.0 / cell_size
    n_cells = nc * nc * nc
    for c in range(n_cells):
        head[c] = -1
    for i in range(N):
        cx = int(pos[i, 0] * inv_cs)
        if cx >= nc: cx = nc - 1
        elif cx < 0: cx = 0
        cy = int(pos[i, 1] * inv_cs)
        if cy >= nc: cy = nc - 1
        elif cy < 0: cy = 0
        cz = int(pos[i, 2] * inv_cs)
        if cz >= nc: cz = nc - 1
        elif cz < 0: cz = 0
        c = (cx * nc + cy) * nc + cz
        nxt[i] = head[c]
        head[c] = i

    sh_floor = int(math.floor(x_sh * inv_cs))
    n_pairs = 0
    for cx in range(nc):
        for cy in range(nc):
            for cz in range(nc):
                c1 = (cx * nc + cy) * nc + cz
                i = head[c1]
                while i != -1:
                    xi = pos[i, 0]; yi = pos[i, 1]; zi = pos[i, 2]; ri = rad[i]; ti = ptype[i]
                    for dy_c in range(-1, 2):
                        ny_raw = cy + dy_c
                        if ny_raw < 0:
                            ny_c = ny_raw + nc
                            x_shift_lo = sh_floor - 1
                            x_shift_hi = sh_floor + 2
                        elif ny_raw >= nc:
                            ny_c = ny_raw - nc
                            x_shift_lo = -sh_floor - 2
                            x_shift_hi = -sh_floor + 1
                        else:
                            ny_c = ny_raw
                            x_shift_lo = -1
                            x_shift_hi = 1

                        if x_shift_hi - x_shift_lo + 1 >= nc:
                            x_shift_lo = 0
                            x_shift_hi = nc - 1

                        for dx_c in range(x_shift_lo, x_shift_hi + 1):
                            nx_c = (cx + dx_c) % nc
                            for dz_c in range(-1, 2):
                                nz_c = (cz + dz_c) % nc
                                c2 = (nx_c * nc + ny_c) * nc + nz_c
                                j = head[c2]
                                while j != -1:
                                    if j > i:
                                        dy = pos[j, 1] - yi
                                        ky = math.floor(dy * inv_L + 0.5)
                                        dy -= L * ky
                                        dx = pos[j, 0] - xi - ky * x_sh
                                        dx -= L * math.floor(dx * inv_L + 0.5)
                                        dz = pos[j, 2] - zi
                                        dz -= L * math.floor(dz * inv_L + 0.5)
                                        rj = rad[j]
                                        asum = ri + rj
                                        rc_p = asum + h_skin
                                        if dx * dx + dy * dy + dz * dz < rc_p * rc_p:
                                            if n_pairs < max_pairs:
                                                amin = ri if ri < rj else rj
                                                nb_i[n_pairs] = i
                                                nb_j[n_pairs] = j
                                                nb_asum[n_pairs] = asum
                                                nb_hmax[n_pairs] = h_max_fac * amin
                                                nb_hmin[n_pairs] = h_min_fac * amin
                                                rc_int = asum + h_int_max
                                                nb_rc2[n_pairs] = rc_int * rc_int
                                                nb_id[n_pairs] = ti * 2 + ptype[j]
                                                n_pairs += 1
                                    j = nxt[j]
                    i = nxt[i]
    return n_pairs


@njit(cache=True, fastmath=True)
def _integrate_hlgd(
    pos, rad, ptype, L,
    mu_p, k_n, k_t, eta_f, rho, gdot,
    f_r, r_star, h_min_fac, h_max_fac,
    act_mode, act_amp, tau_p,
    dt, n_steps, sample_start, sample_every,
    XA_inv, XA_log, YA_log, YB1_log, YB2_log, YC1_log, YC12_log, YC2_log,
    seed, init_vel, init_omg, init_xsh
):
    np.random.seed(seed)
    N = pos.shape[0]
    inv_L = 1.0 / L
    half_L = 0.5 * L
    V = L * L * L
    inv_V_etadot = 1.0 / (V * eta_f * gdot)
    phi = 0.0
    for i in range(N):
        phi += (4.0 / 3.0) * math.pi * rad[i] ** 3
    phi /= V
    eta_einstein = 1.0 + 2.5 * phi

    h_rep_cut = 9.5 * r_star if f_r > 0.0 else 0.0
    h_int_max = max(h_max_fac * 1.4, h_rep_cut)
    skin = 0.22
    h_skin = h_int_max + skin
    rc_cell = 2.8 + h_skin
    nc = int(L / rc_cell)
    if nc < 3:
        nc = 3

    max_pairs = N * 48
    nb_i = np.empty(max_pairs, dtype=np.int32)
    nb_j = np.empty(max_pairs, dtype=np.int32)
    nb_asum = np.empty(max_pairs, dtype=np.float64)
    nb_hmax = np.empty(max_pairs, dtype=np.float64)
    nb_hmin = np.empty(max_pairs, dtype=np.float64)
    nb_rc2 = np.empty(max_pairs, dtype=np.float64)
    nb_id = np.empty(max_pairs, dtype=np.int32)
    nb_tx = np.zeros(max_pairs, dtype=np.float64)
    nb_ty = np.zeros(max_pairs, dtype=np.float64)
    nb_tz = np.zeros(max_pairs, dtype=np.float64)
    nb_act = np.zeros(max_pairs, dtype=np.int8)

    old_j = np.empty(max_pairs, dtype=np.int32)
    old_tx = np.empty(max_pairs, dtype=np.float64)
    old_ty = np.empty(max_pairs, dtype=np.float64)
    old_tz = np.empty(max_pairs, dtype=np.float64)
    row_start = np.empty(N + 1, dtype=np.int32)
    row_cur = np.empty(N, dtype=np.int32)
    head = np.empty(nc * nc * nc, dtype=np.int32)
    nxt = np.empty(N, dtype=np.int32)

    inv_m = np.empty(N, dtype=np.float64)
    inv_I = np.empty(N, dtype=np.float64)
    d1 = np.empty(N, dtype=np.float64)
    d3 = np.empty(N, dtype=np.float64)
    for i in range(N):
        r1 = rad[i]
        mi = (4.0 / 3.0) * math.pi * rho * r1 * r1 * r1
        inv_m[i] = 1.0 / mi
        inv_I[i] = 1.0 / (0.4 * mi * r1 * r1)
        d1[i] = 6.0 * math.pi * eta_f * r1
        d3[i] = 8.0 * math.pi * eta_f * r1 * r1 * r1

    om_inf_z = -0.5 * gdot
    half_dt = 0.5 * dt

    vel = init_vel.copy()
    omg = init_omg.copy()
    acc = np.zeros((N, 3), dtype=np.float64)
    ang_acc = np.zeros((N, 3), dtype=np.float64)
    vh = np.zeros((N, 3), dtype=np.float64)
    wh = np.zeros((N, 3), dtype=np.float64)
    F_tot = np.zeros((N, 3), dtype=np.float64)
    T_tot = np.zeros((N, 3), dtype=np.float64)
    F_act = np.zeros((N, 3), dtype=np.float64)
    T_act = np.zeros((N, 3), dtype=np.float64)
    disp_acc = np.zeros((N, 3), dtype=np.float64)

    inv_s3 = 1.0 / math.sqrt(3.0)
    act_dir = np.zeros((N, 3), dtype=np.float64)
    act_timer = np.zeros(N, dtype=np.float64)
    has_act = (act_mode != 0) and (abs(act_amp) > 0.0)
    if has_act:
        if act_mode == 1 or act_mode == 5:
            for i in range(N):
                act_dir[i, 0] = inv_s3 if np.random.random() < 0.5 else -inv_s3
                act_dir[i, 1] = inv_s3 if np.random.random() < 0.5 else -inv_s3
                act_dir[i, 2] = inv_s3 if np.random.random() < 0.5 else -inv_s3
                act_timer[i] = np.random.random() * tau_p
        elif act_mode == 2 or act_mode == 3 or act_mode == 6 or act_mode == 9:
            for i in range(N):
                z = 2.0 * np.random.random() - 1.0
                ph = 2.0 * math.pi * np.random.random()
                rxy = math.sqrt(max(0.0, 1.0 - z * z))
                act_dir[i, 0] = rxy * math.cos(ph)
                act_dir[i, 1] = rxy * math.sin(ph)
                act_dir[i, 2] = z
                if act_mode == 9:
                    act_timer[i] = np.random.random() * tau_p
        elif act_mode == 4:
            for i in range(N):
                act_dir[i, 0] = np.random.normal(0.0, inv_s3)
                act_dir[i, 1] = np.random.normal(0.0, inv_s3)
                act_dir[i, 2] = np.random.normal(0.0, inv_s3)
        elif act_mode == 7:
            for i in range(N):
                act_dir[i, 2] = 1.0
        elif act_mode == 8:
            for i in range(N):
                act_dir[i, 2] = 1.0 if (i % 2 == 0) else -1.0

        if act_mode in (1, 2, 3, 4, 9):
            mx = 0.0; my = 0.0; mz = 0.0
            for i in range(N):
                mx += act_dir[i, 0]; my += act_dir[i, 1]; mz += act_dir[i, 2]
            mx /= N; my /= N; mz /= N
            for i in range(N):
                F_act[i, 0] = act_amp * (act_dir[i, 0] - mx)
                F_act[i, 1] = act_amp * (act_dir[i, 1] - my)
                F_act[i, 2] = act_amp * (act_dir[i, 2] - mz)
        elif act_mode in (5, 6):
            mx = 0.0; my = 0.0; mz = 0.0
            for i in range(N):
                mx += act_dir[i, 0]; my += act_dir[i, 1]; mz += act_dir[i, 2]
            mx /= N; my /= N; mz /= N
            for i in range(N):
                T_act[i, 0] = act_amp * (act_dir[i, 0] - mx)
                T_act[i, 1] = act_amp * (act_dir[i, 1] - my)
                T_act[i, 2] = act_amp * (act_dir[i, 2] - mz)
        elif act_mode in (7, 8):
            for i in range(N):
                T_act[i, 2] = act_amp * act_dir[i, 2]

    x_sh = init_xsh
    n_pairs = _build_nblist_le(pos, rad, ptype, L, x_sh, h_skin, h_int_max, h_max_fac, h_min_fac, max_pairs,
                               nb_i, nb_j, nb_asum, nb_hmax, nb_hmin, nb_rc2, nb_id, head, nxt, nc)
    x_sh_build = x_sh
    aff_fac = 2.8 + h_skin
    skin_lim = 0.45 * skin

    p_poiss = 1.0 - math.exp(-dt / tau_p) if (act_mode == 2 and tau_p > 0.0) else 0.0
    sqrt_2Dr_dt = math.sqrt(dt / tau_p) if (act_mode in (3, 6) and tau_p > 0.0) else 0.0
    aoup_dec = math.exp(-dt / tau_p) if (act_mode == 4 and tau_p > 0.0) else 0.0
    aoup_sig = inv_s3 * math.sqrt(max(0.0, 1.0 - aoup_dec * aoup_dec))

    max_samps = (n_steps - sample_start) // sample_every + 5
    if max_samps < 1:
        max_samps = 1
    out_eta = np.empty(max_samps, dtype=np.float64)
    out_sym = np.empty(max_samps, dtype=np.float64)
    out_anti = np.empty(max_samps, dtype=np.float64)
    out_eta_c = np.empty(max_samps, dtype=np.float64)
    out_eta_l = np.empty(max_samps, dtype=np.float64)
    out_eta_r = np.empty(max_samps, dtype=np.float64)
    out_P = np.empty(max_samps, dtype=np.float64)
    out_nfc = np.empty(max_samps, dtype=np.float64)
    out_fsl = np.empty(max_samps, dtype=np.float64)
    out_aniso = np.empty(max_samps, dtype=np.float64)
    out_du_rms = np.empty(max_samps, dtype=np.float64)
    n_samp = 0
    max_ov_all = 0.0

    inv_rstar = 1.0 / r_star if r_star > 0.0 else 0.0
    has_rep = f_r > 0.0
    has_fric = mu_p > 0.0

    for step in range(n_steps):
        x_sh_new = x_sh + gdot * L * dt
        if x_sh_new >= L:
            x_sh_new -= L
        max_d2 = 0.0
        for i in range(N):
            vh0 = vel[i, 0] + half_dt * acc[i, 0]
            vh1 = vel[i, 1] + half_dt * acc[i, 1]
            vh2 = vel[i, 2] + half_dt * acc[i, 2]
            vh[i, 0] = vh0; vh[i, 1] = vh1; vh[i, 2] = vh2
            wh[i, 0] = omg[i, 0] + half_dt * ang_acc[i, 0]
            wh[i, 1] = omg[i, 1] + half_dt * ang_acc[i, 1]
            wh[i, 2] = omg[i, 2] + half_dt * ang_acc[i, 2]

            p0 = pos[i, 0] + (vh0 + gdot * pos[i, 1]) * dt
            p1 = pos[i, 1] + vh1 * dt
            p2 = pos[i, 2] + vh2 * dt
            if p1 >= L:
                p1 -= L; p0 -= x_sh_new
            elif p1 < 0.0:
                p1 += L; p0 += x_sh_new
            if p0 >= L: p0 -= L
            elif p0 < 0.0: p0 += L
            if p0 >= L or p0 < 0.0: p0 = p0 % L
            if p2 >= L: p2 -= L
            elif p2 < 0.0: p2 += L
            pos[i, 0] = p0; pos[i, 1] = p1; pos[i, 2] = p2

            da0 = disp_acc[i, 0] + vh0 * dt
            da1 = disp_acc[i, 1] + vh1 * dt
            da2 = disp_acc[i, 2] + vh2 * dt
            disp_acc[i, 0] = da0; disp_acc[i, 1] = da1; disp_acc[i, 2] = da2
            d2 = da0 * da0 + da1 * da1 + da2 * da2
            if d2 > max_d2:
                max_d2 = d2
        x_sh = x_sh_new

        dg = abs(x_sh - x_sh_build) * inv_L
        if dg > 0.5:
            dg = 1.0 - dg
        if math.sqrt(max_d2) + dg * aff_fac > skin_lim:
            n_old = 0
            if has_fric:
                for i in range(N + 1):
                    row_start[i] = 0
                for p in range(n_pairs):
                    if nb_act[p] != 0:
                        row_start[nb_i[p] + 1] += 1
                        n_old += 1
                for i in range(N):
                    row_start[i + 1] += row_start[i]
                    row_cur[i] = row_start[i]
                for p in range(n_pairs):
                    if nb_act[p] != 0:
                        ii = nb_i[p]
                        pos_k = row_cur[ii]
                        row_cur[ii] = pos_k + 1
                        old_j[pos_k] = nb_j[p]
                        old_tx[pos_k] = nb_tx[p]
                        old_ty[pos_k] = nb_ty[p]
                        old_tz[pos_k] = nb_tz[p]

            n_pairs = _build_nblist_le(pos, rad, ptype, L, x_sh, h_skin, h_int_max, h_max_fac, h_min_fac, max_pairs,
                                       nb_i, nb_j, nb_asum, nb_hmax, nb_hmin, nb_rc2, nb_id, head, nxt, nc)
            for p in range(n_pairs):
                nb_act[p] = 0
                nb_tx[p] = 0.0; nb_ty[p] = 0.0; nb_tz[p] = 0.0
                if has_fric and n_old > 0:
                    ii = nb_i[p]; jj = nb_j[p]
                    rs = row_start[ii]; re = row_start[ii + 1]
                    for k in range(rs, re):
                        if old_j[k] == jj:
                            nb_act[p] = 1
                            nb_tx[p] = old_tx[k]; nb_ty[p] = old_ty[k]; nb_tz[p] = old_tz[k]
                            break

            for i in range(N):
                disp_acc[i, 0] = 0.0; disp_acc[i, 1] = 0.0; disp_acc[i, 2] = 0.0
            x_sh_build = x_sh

        if has_act:
            changed = False
            if act_mode == 1 or act_mode == 5:
                for i in range(N):
                    act_timer[i] -= dt
                    if act_timer[i] <= 0.0:
                        act_dir[i, 0] = inv_s3 if np.random.random() < 0.5 else -inv_s3
                        act_dir[i, 1] = inv_s3 if np.random.random() < 0.5 else -inv_s3
                        act_dir[i, 2] = inv_s3 if np.random.random() < 0.5 else -inv_s3
                        act_timer[i] += tau_p
                        while act_timer[i] <= 0.0:
                            act_timer[i] += tau_p
                        changed = True
            elif act_mode == 9:
                for i in range(N):
                    act_timer[i] -= dt
                    if act_timer[i] <= 0.0:
                        z = 2.0 * np.random.random() - 1.0
                        ph = 2.0 * math.pi * np.random.random()
                        rxy = math.sqrt(max(0.0, 1.0 - z * z))
                        act_dir[i, 0] = rxy * math.cos(ph)
                        act_dir[i, 1] = rxy * math.sin(ph)
                        act_dir[i, 2] = z
                        act_timer[i] += tau_p
                        while act_timer[i] <= 0.0:
                            act_timer[i] += tau_p
                        changed = True
            elif act_mode == 2:
                for i in range(N):
                    if np.random.random() < p_poiss:
                        z = 2.0 * np.random.random() - 1.0
                        ph = 2.0 * math.pi * np.random.random()
                        rxy = math.sqrt(max(0.0, 1.0 - z * z))
                        act_dir[i, 0] = rxy * math.cos(ph)
                        act_dir[i, 1] = rxy * math.sin(ph)
                        act_dir[i, 2] = z
                        changed = True
            elif act_mode == 3 or act_mode == 6:
                for i in range(N):
                    gx = np.random.normal(0.0, sqrt_2Dr_dt)
                    gy = np.random.normal(0.0, sqrt_2Dr_dt)
                    gz = np.random.normal(0.0, sqrt_2Dr_dt)
                    ex = act_dir[i, 0]; ey = act_dir[i, 1]; ez = act_dir[i, 2]
                    ex2 = ex + (gy * ez - gz * ey)
                    ey2 = ey + (gz * ex - gx * ez)
                    ez2 = ez + (gx * ey - gy * ex)
                    inv_n = 1.0 / math.sqrt(ex2 * ex2 + ey2 * ey2 + ez2 * ez2)
                    act_dir[i, 0] = ex2 * inv_n
                    act_dir[i, 1] = ey2 * inv_n
                    act_dir[i, 2] = ez2 * inv_n
                changed = True
            elif act_mode == 4:
                for i in range(N):
                    act_dir[i, 0] = aoup_dec * act_dir[i, 0] + np.random.normal(0.0, aoup_sig)
                    act_dir[i, 1] = aoup_dec * act_dir[i, 1] + np.random.normal(0.0, aoup_sig)
                    act_dir[i, 2] = aoup_dec * act_dir[i, 2] + np.random.normal(0.0, aoup_sig)
                changed = True

            if changed:
                mx = 0.0; my = 0.0; mz = 0.0
                for i in range(N):
                    mx += act_dir[i, 0]; my += act_dir[i, 1]; mz += act_dir[i, 2]
                mx /= N; my /= N; mz /= N
                if act_mode in (1, 2, 3, 4, 9):
                    for i in range(N):
                        F_act[i, 0] = act_amp * (act_dir[i, 0] - mx)
                        F_act[i, 1] = act_amp * (act_dir[i, 1] - my)
                        F_act[i, 2] = act_amp * (act_dir[i, 2] - mz)
                elif act_mode in (5, 6):
                    for i in range(N):
                        T_act[i, 0] = act_amp * (act_dir[i, 0] - mx)
                        T_act[i, 1] = act_amp * (act_dir[i, 1] - my)
                        T_act[i, 2] = act_amp * (act_dir[i, 2] - mz)

        for i in range(N):
            F_tot[i, 0] = 0.0; F_tot[i, 1] = 0.0; F_tot[i, 2] = 0.0
            T_tot[i, 0] = 0.0; T_tot[i, 1] = 0.0; T_tot[i, 2] = 0.0

        do_samp = (step >= sample_start) and ((step - sample_start) % sample_every == 0)
        s_xy_c = 0.0; s_yx_c = 0.0
        s_xy_l = 0.0; s_yx_l = 0.0
        s_xy_r = 0.0
        tr_stress = 0.0
        n_c = 0; n_sl = 0
        q_xx = 0.0; q_yy = 0.0; q_zz = 0.0
        q_xy = 0.0; q_xz = 0.0; q_yz = 0.0
        q_sum = 0.0

        for p in range(n_pairs):
            i = nb_i[p]; j = nb_j[p]
            dy = pos[j, 1] - pos[i, 1]
            dx = pos[j, 0] - pos[i, 0]
            if dy > half_L:
                dy -= L; dx -= x_sh
            elif dy < -half_L:
                dy += L; dx += x_sh
            if dx > half_L:
                dx -= L
                if dx > half_L: dx -= L
            elif dx < -half_L:
                dx += L
                if dx < -half_L: dx += L
            dz = pos[j, 2] - pos[i, 2]
            if dz > half_L: dz -= L
            elif dz < -half_L: dz += L

            r2 = dx * dx + dy * dy + dz * dz
            if r2 >= nb_rc2[p]:
                if nb_act[p] != 0:
                    nb_act[p] = 0
                    nb_tx[p] = 0.0; nb_ty[p] = 0.0; nb_tz[p] = 0.0
                continue

            r = math.sqrt(r2)
            asum = nb_asum[p]
            h = r - asum
            inv_r = 1.0 / r
            nx = dx * inv_r; ny = dy * inv_r; nz = dz * inv_r

            if h < nb_hmax[p]:
                hmin = nb_hmin[p]
                heff = h if h > hmin else hmin
                inv_xi = 0.5 * asum / heff
                ln_ix = math.log(inv_xi)
                if ln_ix < 0.0:
                    ln_ix = 0.0
                id_m = nb_id[p]
                XA = XA_inv[id_m] * inv_xi + XA_log[id_m] * ln_ix
                YA = YA_log[id_m] * ln_ix
                YB1 = YB1_log[id_m] * ln_ix
                YB2 = YB2_log[id_m] * ln_ix
                YC1 = YC1_log[id_m] * ln_ix
                YC12 = YC12_log[id_m] * ln_ix
                YC2 = YC2_log[id_m] * ln_ix

                dux = (vh[j, 0] - vh[i, 0]) + gdot * dy
                duy = vh[j, 1] - vh[i, 1]
                duz = vh[j, 2] - vh[i, 2]
                dun = dux * nx + duy * ny + duz * nz
                dutx = dux - dun * nx
                duty = duy - dun * ny
                dutz = duz - dun * nz

                wix = wh[i, 0]; wiy = wh[i, 1]; wiz = wh[i, 2]
                wjx = wh[j, 0]; wjy = wh[j, 1]; wjz = wh[j, 2]

                flx = XA * dun * nx + YA * dutx + YB1 * (wiy * nz - wiz * ny) + YB2 * (wjy * nz - wjz * ny)
                fly = XA * dun * ny + YA * duty + YB1 * (wiz * nx - wix * nz) + YB2 * (wjz * nx - wjx * nz)
                flz = XA * dun * nz + YA * dutz + YB1 * (wix * ny - wiy * nx) + YB2 * (wjx * ny - wjy * nx)

                F_tot[i, 0] += flx; F_tot[i, 1] += fly; F_tot[i, 2] += flz
                F_tot[j, 0] -= flx; F_tot[j, 1] -= fly; F_tot[j, 2] -= flz

                duxn_x = duy * nz - duz * ny
                duxn_y = duz * nx - dux * nz
                duxn_z = dux * ny - duy * nx

                s1x = YC1 * wix + YC12 * wjx; s1y = YC1 * wiy + YC12 * wjy; s1z = YC1 * wiz + YC12 * wjz
                s1n = s1x * nx + s1y * ny + s1z * nz
                s2x = YC12 * wix + YC2 * wjx; s2y = YC12 * wiy + YC2 * wjy; s2z = YC12 * wiz + YC2 * wjz
                s2n = s2x * nx + s2y * ny + s2z * nz

                T_tot[i, 0] += YB1 * duxn_x - (s1x - s1n * nx)
                T_tot[i, 1] += YB1 * duxn_y - (s1y - s1n * ny)
                T_tot[i, 2] += YB1 * duxn_z - (s1z - s1n * nz)
                T_tot[j, 0] += YB2 * duxn_x - (s2x - s2n * nx)
                T_tot[j, 1] += YB2 * duxn_y - (s2y - s2n * ny)
                T_tot[j, 2] += YB2 * duxn_z - (s2z - s2n * nz)

                if do_samp:
                    s_xy_l += flx * dy
                    s_yx_l += fly * dx
                    tr_stress += flx * dx + fly * dy + flz * dz

            if has_rep and h < h_rep_cut:
                frep = f_r if h <= 0.0 else f_r * math.exp(-h * inv_rstar)
                frx = -frep * nx; fry = -frep * ny; frz = -frep * nz
                F_tot[i, 0] += frx; F_tot[i, 1] += fry; F_tot[i, 2] += frz
                F_tot[j, 0] -= frx; F_tot[j, 1] -= fry; F_tot[j, 2] -= frz
                if do_samp:
                    s_xy_r += frx * dy
                    tr_stress += frx * dx + fry * dy + frz * dz

            if h < 0.0:
                n_c += 1
                delta = -h
                if delta > max_ov_all:
                    max_ov_all = delta
                fn = k_n * delta
                fx_c = -fn * nx; fy_c = -fn * ny; fz_c = -fn * nz

                if has_fric:
                    nb_act[p] = 1
                    tx = nb_tx[p]; ty = nb_ty[p]; tz = nb_tz[p]
                    tn = tx * nx + ty * ny + tz * nz
                    tx -= tn * nx; ty -= tn * ny; tz -= tn * nz

                    ai = rad[i]; aj = rad[j]
                    dux_c = (vh[i, 0] - vh[j, 0]) - gdot * dy
                    duy_c = vh[i, 1] - vh[j, 1]
                    duz_c = vh[i, 2] - vh[j, 2]
                    wx = ai * wh[i, 0] + aj * wh[j, 0]
                    wy = ai * wh[i, 1] + aj * wh[j, 1]
                    wz = ai * wh[i, 2] + aj * wh[j, 2]
                    vx = dux_c + (wy * nz - wz * ny)
                    vy = duy_c + (wz * nx - wx * nz)
                    vz = duz_c + (wx * ny - wy * nx)
                    vn = vx * nx + vy * ny + vz * nz
                    tx += (vx - vn * nx) * dt
                    ty += (vy - vn * ny) * dt
                    tz += (vz - vn * nz) * dt

                    tnorm = math.sqrt(tx * tx + ty * ty + tz * tz)
                    ft_trial = k_t * tnorm
                    ft_max = mu_p * fn
                    if ft_trial > ft_max and tnorm > 1e-18:
                        sc = ft_max / ft_trial
                        tx *= sc; ty *= sc; tz *= sc
                        n_sl += 1

                    nb_tx[p] = tx; nb_ty[p] = ty; nb_tz[p] = tz
                    ftx = -k_t * tx; fty = -k_t * ty; ftz = -k_t * tz
                    fx_c += ftx; fy_c += fty; fz_c += ftz

                    nxft_x = ny * ftz - nz * fty
                    nxft_y = nz * ftx - nx * ftz
                    nxft_z = nx * fty - ny * ftx
                    T_tot[i, 0] += ai * nxft_x; T_tot[i, 1] += ai * nxft_y; T_tot[i, 2] += ai * nxft_z
                    T_tot[j, 0] += aj * nxft_x; T_tot[j, 1] += aj * nxft_y; T_tot[j, 2] += aj * nxft_z

                F_tot[i, 0] += fx_c; F_tot[i, 1] += fy_c; F_tot[i, 2] += fz_c
                F_tot[j, 0] -= fx_c; F_tot[j, 1] -= fy_c; F_tot[j, 2] -= fz_c

                if do_samp:
                    s_xy_c += fx_c * dy
                    s_yx_c += fy_c * dx
                    tr_stress += fx_c * dx + fy_c * dy + fz_c * dz
                    q_sum += fn
                    q_xx += fn * nx * nx; q_yy += fn * ny * ny; q_zz += fn * nz * nz
                    q_xy += fn * nx * ny; q_xz += fn * nx * nz; q_yz += fn * ny * nz
            else:
                if nb_act[p] != 0:
                    nb_act[p] = 0
                    nb_tx[p] = 0.0; nb_ty[p] = 0.0; nb_tz[p] = 0.0

        du2_sum = 0.0
        for i in range(N):
            im = inv_m[i]; iI = inv_I[i]; di1 = d1[i]; di3 = d3[i]
            a0 = (F_tot[i, 0] + F_act[i, 0] - di1 * vh[i, 0]) * im - gdot * vh[i, 1]
            a1 = (F_tot[i, 1] + F_act[i, 1] - di1 * vh[i, 1]) * im
            a2 = (F_tot[i, 2] + F_act[i, 2] - di1 * vh[i, 2]) * im
            acc[i, 0] = a0; acc[i, 1] = a1; acc[i, 2] = a2

            aa0 = (T_tot[i, 0] + T_act[i, 0] - di3 * wh[i, 0]) * iI
            aa1 = (T_tot[i, 1] + T_act[i, 1] - di3 * wh[i, 1]) * iI
            aa2 = (T_tot[i, 2] + T_act[i, 2] - di3 * (wh[i, 2] - om_inf_z)) * iI
            ang_acc[i, 0] = aa0; ang_acc[i, 1] = aa1; ang_acc[i, 2] = aa2

            v0 = vh[i, 0] + half_dt * a0
            v1 = vh[i, 1] + half_dt * a1
            v2 = vh[i, 2] + half_dt * a2
            vel[i, 0] = v0; vel[i, 1] = v1; vel[i, 2] = v2
            omg[i, 0] = wh[i, 0] + half_dt * aa0
            omg[i, 1] = wh[i, 1] + half_dt * aa1
            omg[i, 2] = wh[i, 2] + half_dt * aa2
            if do_samp:
                du2_sum += v0 * v0 + v1 * v1 + v2 * v2

        if do_samp and n_samp < max_samps:
            eta_c_xy = s_xy_c * inv_V_etadot
            eta_c_yx = s_yx_c * inv_V_etadot
            eta_l_sym = 0.5 * (s_xy_l + s_yx_l) * inv_V_etadot
            eta_r_xy = s_xy_r * inv_V_etadot
            exy = eta_einstein + eta_c_xy + eta_l_sym + eta_r_xy
            eyx = eta_einstein + eta_c_yx + eta_l_sym + eta_r_xy
            out_eta[n_samp] = exy
            out_sym[n_samp] = 0.5 * (exy + eyx)
            out_anti[n_samp] = 0.5 * (exy - eyx)
            out_eta_c[n_samp] = eta_c_xy
            out_eta_l[n_samp] = eta_l_sym
            out_eta_r[n_samp] = eta_r_xy
            out_P[n_samp] = -(tr_stress / 3.0) * inv_V_etadot
            out_nfc[n_samp] = 2.0 * n_c / N
            out_fsl[n_samp] = (n_sl / n_c) if n_c > 0 else 0.0
            if q_sum > 1e-15:
                inv_q = 1.0 / q_sum
                dxx = q_xx * inv_q - 1.0 / 3.0
                dyy = q_yy * inv_q - 1.0 / 3.0
                dzz = q_zz * inv_q - 1.0 / 3.0
                dxy = q_xy * inv_q; dxz = q_xz * inv_q; dyz = q_yz * inv_q
                out_aniso[n_samp] = math.sqrt(1.5 * (dxx * dxx + dyy * dyy + dzz * dzz + 2.0 * (dxy * dxy + dxz * dxz + dyz * dyz)))
            else:
                out_aniso[n_samp] = 0.0
            out_du_rms[n_samp] = math.sqrt(du2_sum / N) / gdot
            n_samp += 1

    return (
        out_eta[:n_samp], out_sym[:n_samp], out_anti[:n_samp],
        out_eta_c[:n_samp], out_eta_l[:n_samp], out_eta_r[:n_samp],
        out_P[:n_samp], out_nfc[:n_samp], out_fsl[:n_samp],
        out_aniso[:n_samp], out_du_rms[:n_samp],
        max_ov_all
    )


# =============================================================================
# SINGLE-RUN DRIVER (ENSEMBLE A & ENSEMBLE B)
# =============================================================================
CSV_FIELDS = [
    'run_id', 'campaign', 'group', 'ensemble',
    'phi', 'N', 'mu_p', 'act_mode', 'amp_star', 'tau_p_gdot',
    'A_f', 'T_p', 'gdot_star', 'f_r', 'r_star',
    'gdot', 'eta_f', 'rho', 'k_n', 'St_gdot', 'k_hat',
    'h_min_fac', 'h_max_fac', 'strain_total', 'strain_equil', 'seed', 'dt', 'n_steps',
    'sigma_star', 'eta_r', 'eta_r_se', 'eta_sym', 'eta_sym_se', 'eta_anti', 'eta_anti_se',
    'eta_c', 'eta_l', 'eta_rep', 'P_star', 'P_star_se',
    'n_fc', 'n_fc_se', 'f_slide', 'aniso', 'du_rms', 'max_ov', 'wall_s'
]


def run_hlgd(
    run_id='', campaign='', group='', ensemble='A',
    phi=0.54, N=350, mu_p=1.0,
    act_mode=0, amp_star=0.0, tau_p_gdot=1e-3,
    A_f=0.0, T_p=0.0, gdot_star=0.0,
    f_r=0.0, r_star=0.02,
    gdot=2e-3, eta_f=0.1, rho=1.0, k_n=5000.0,
    h_min_fac=1e-3, h_max_fac=0.05,
    strain_total=2.8, strain_equil=1.0, sample_dgamma=0.02,
    seed=42
):
    """Run one 3D HLGD+ERM simulation (Ensemble A or Ensemble B) and return full dict."""
    t0 = time.time()
    c6 = 6.0 * math.pi * eta_f

    if ensemble == 'B':
        # Physical fixed-swimmer rheometer: fixed A_f = f^a/f^r, T_p = tau_p*f^r/(6*pi*eta_f*a^2),
        # sweeping gdot_star = 6*pi*eta_f*a^2*gdot/f^r.
        # Cap f_r <= 0.6 so f^r/k_n <= 1.2e-4 and f^a/k_n stays small, keeping St_gdot <= 0.02.
        f_r_raw = c6 * gdot / gdot_star
        if f_r_raw > 0.6:
            f_r = 0.6
            gdot = gdot_star * f_r / c6
        else:
            f_r = f_r_raw
        amp_star = A_f / gdot_star if act_mode != 0 else 0.0
        tau_p_gdot = T_p * gdot_star if act_mode != 0 else 0.0
        act_amp = A_f * f_r if act_mode != 0 else 0.0
        tau_p = (T_p * c6 / f_r) if (act_mode != 0 and T_p > 0.0) else 1e9
    else:
        if act_mode in (1, 2, 3, 4, 9):
            act_amp = amp_star * (c6 * gdot)
        elif act_mode in (5, 6, 7, 8):
            act_amp = amp_star * (8.0 * math.pi * eta_f * gdot)
        else:
            act_amp = 0.0
        tau_p = (tau_p_gdot / gdot) if tau_p_gdot > 0.0 else 1e9
        gdot_star = (c6 * gdot / f_r) if f_r > 0.0 else float('inf')
        A_f = (act_amp / f_r) if (f_r > 0.0 and act_mode in (1, 2, 3, 4, 9)) else 0.0
        T_p = (tau_p * f_r / c6) if (f_r > 0.0 and act_mode != 0 and tau_p < 1e8) else 0.0

    pos, rad, ptype, L = init_bidisperse(N, phi, seed=seed)
    XA_inv, XA_log, YA_log, YB1_log, YB2_log, YC1_log, YC12_log, YC2_log = build_lub_lut(1.0, 1.4, eta_f)

    m_s = (4.0 / 3.0) * math.pi * rho
    dt_el = 0.0985 * math.sqrt(m_s / k_n)
    dt_lub = 0.35 * m_s / (c6 * 0.25 / h_min_fac)
    dt = min(dt_el, dt_lub)
    # Displacement safety caps for strong activity or repulsion
    if act_mode in (1, 2, 3, 4, 9) and abs(act_amp) > 0.0:
        u_a = abs(act_amp) / c6
        dt = min(dt, 0.012 / max(u_a, 1e-12))
    elif act_mode in (5, 6, 7, 8) and abs(act_amp) > 0.0:
        w_a = abs(act_amp) / (8.0 * math.pi * eta_f)
        dt = min(dt, 0.015 / max(w_a, 1e-12))
    if f_r > 0.0:
        u_r = f_r / c6
        dt = min(dt, 0.010 / max(u_r, 1e-12))
    if act_mode in (1, 2, 3, 4, 5, 6, 9) and abs(act_amp) > 0.0 and tau_p > 0.0:
        dt = min(dt, max(1e-4, 0.25 * tau_p))

    n_steps = int(math.ceil((strain_total / gdot) / dt))
    sample_start = int(math.floor((strain_equil / gdot) / dt))
    sample_every = max(1, int(round((sample_dgamma / gdot) / dt)))

    init_vel = np.zeros((N, 3), dtype=np.float64)
    init_omg = np.zeros((N, 3), dtype=np.float64)
    init_omg[:, 2] = -0.5 * gdot

    res = _integrate_hlgd(
        pos, rad, ptype, L,
        mu_p, k_n, k_n, eta_f, rho, gdot,
        f_r, r_star, h_min_fac, h_max_fac,
        act_mode, act_amp, tau_p,
        dt, n_steps, sample_start, sample_every,
        XA_inv, XA_log, YA_log, YB1_log, YB2_log, YC1_log, YC12_log, YC2_log,
        seed + 101, init_vel, init_omg, 0.0
    )
    (out_eta, out_sym, out_anti, out_eta_c, out_eta_l, out_eta_r,
     out_P, out_nfc, out_fsl, out_aniso, out_du_rms, max_ov) = res

    def mean_se(arr):
        m_val = float(np.mean(arr))
        n = len(arr)
        if n >= 8:
            bs = n // 4
            bmeans = [np.mean(arr[k * bs:(k + 1) * bs]) for k in range(4)]
            se = float(np.std(bmeans, ddof=1) / math.sqrt(4))
        elif n > 1:
            se = float(np.std(arr, ddof=1) / math.sqrt(n))
        else:
            se = 0.0
        return m_val, se

    eta_m, eta_se = mean_se(out_eta)
    sym_m, sym_se = mean_se(out_sym)
    anti_m, anti_se = mean_se(out_anti)
    P_m, P_se = mean_se(out_P)
    nfc_m, nfc_se = mean_se(out_nfc)
    fsl_m, _ = mean_se(out_fsl)
    aniso_m, _ = mean_se(out_aniso)
    du_m, _ = mean_se(out_du_rms)

    sigma_xy = eta_m * eta_f * gdot
    sigma_star = (sigma_xy / f_r) if f_r > 0.0 else float('inf')

    return dict(
        run_id=run_id, campaign=campaign, group=group, ensemble=ensemble,
        phi=phi, N=N, mu_p=mu_p, act_mode=act_mode, amp_star=amp_star,
        tau_p_gdot=tau_p_gdot, A_f=A_f, T_p=T_p, gdot_star=gdot_star,
        f_r=f_r, r_star=r_star, gdot=gdot, eta_f=eta_f, rho=rho, k_n=k_n,
        St_gdot=rho * gdot / eta_f, k_hat=k_n / (eta_f * gdot),
        h_min_fac=h_min_fac, h_max_fac=h_max_fac,
        strain_total=strain_total, strain_equil=strain_equil,
        seed=seed, dt=dt, n_steps=n_steps,
        sigma_star=sigma_star, eta_r=eta_m, eta_r_se=eta_se,
        eta_sym=sym_m, eta_sym_se=sym_se, eta_anti=anti_m, eta_anti_se=anti_se,
        eta_c=float(np.mean(out_eta_c)), eta_l=float(np.mean(out_eta_l)),
        eta_rep=float(np.mean(out_eta_r)), P_star=P_m, P_star_se=P_se,
        n_fc=nfc_m, n_fc_se=nfc_se, f_slide=fsl_m, aniso=aniso_m,
        du_rms=du_m, max_ov=float(max_ov), wall_s=round(time.time() - t0, 2)
    )


def _worker(kw):
    return run_hlgd(**kw)


def run_batch(tasks, out_csv, workers=8):
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    # Warm up Numba JIT in parent before forking
    _ = run_hlgd(run_id='warmup', phi=0.54, N=64, strain_total=0.04, strain_equil=0.01)

    t0 = time.time()
    print(f"\n=== Running {len(tasks)} simulations -> {out_csv} ({workers} workers) ===", flush=True)
    rows = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(_worker, kw) for kw in tasks]
        for fut in as_completed(futs):
            r = fut.result()
            rows.append(r)
            ss = f"{r['sigma_star']:8.4f}" if math.isfinite(r['sigma_star']) else "     inf"
            print(f"  [{len(rows):3d}/{len(tasks):3d}] {r['run_id']:32s} | N={r['N']:4d} phi={r['phi']:.3f} "
                  f"eta={r['eta_r']:8.1f}+-{r['eta_r_se']:6.1f} s*={ss} "
                  f"nfc={r['n_fc']:.3f} fsl={r['f_slide']:.3f} ov={r['max_ov']:.4f} ({r['wall_s']:5.1f}s)",
                  flush=True)

    rows.sort(key=lambda x: x['run_id'])
    with open(out_csv, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"=== Saved {len(rows)} rows to {out_csv} in {time.time()-t0:.1f}s ===", flush=True)
    return rows


# =============================================================================
# CAMPAIGN DEFINITIONS
# =============================================================================
def build_campaign1_tasks():
    """Campaign 1: Passive calibration, finite-size reconciliation (N=350,1000,2000), and passive ERM flow curves."""
    base = dict(campaign='C1', ensemble='A', mu_p=1.0, act_mode=0, amp_star=0.0, tau_p_gdot=0.0,
                gdot=2e-3, eta_f=0.1, rho=1.0, k_n=5000.0, h_min_fac=1e-3, h_max_fac=0.05,
                strain_total=2.8, strain_equil=1.0, seed=42)
    tasks = []
    # 1a. Frictionless (mu_p=0) phi-sweeps at N=350 and N=1000
    for N, phis in [(350, [0.50, 0.54, 0.58, 0.61, 0.625, 0.635]),
                    (1000, [0.54, 0.58, 0.61, 0.625, 0.635])]:
        for phi in phis:
            tasks.append({**base, 'run_id': f"C1_fl_N{N}_p{phi:.3f}", 'group': f'fl_N{N}',
                          'N': N, 'phi': phi, 'mu_p': 0.0, 'strain_total': 2.6, 'strain_equil': 0.9})
    # 1b. Passive frictional (mu_p=1, sigma*=inf) phi-sweeps at N=350 and N=1000
    for N, phis in [(350, [0.50, 0.52, 0.54, 0.55, 0.555, 0.560, 0.565, 0.570, 0.575, 0.580]),
                    (1000, [0.50, 0.52, 0.54, 0.55, 0.560, 0.565, 0.570, 0.575, 0.580])]:
        for phi in phis:
            tasks.append({**base, 'run_id': f"C1_pass_N{N}_p{phi:.3f}", 'group': f'pass_N{N}',
                          'N': N, 'phi': phi})
    # 1c. Finite-size N=2000 & stiffness/Stokes reconciliation anchors
    tasks.append({**base, 'run_id': 'C1_fs_N2000_p0.560', 'group': 'fs_anchor', 'N': 2000, 'phi': 0.560, 'strain_total': 2.4, 'strain_equil': 0.9})
    tasks.append({**base, 'run_id': 'C1_fs_N1000_St005_kn2500_p0.560', 'group': 'st_anchor', 'N': 1000, 'phi': 0.560, 'gdot': 5e-3, 'k_n': 2500.0})
    tasks.append({**base, 'run_id': 'C1_fs_N350_St005_kn2500_p0.560', 'group': 'st_anchor', 'N': 350, 'phi': 0.560, 'gdot': 5e-3, 'k_n': 2500.0})
    tasks.append({**base, 'run_id': 'C1_fs_N350_St005_kn2500_p0.565', 'group': 'st_anchor', 'N': 350, 'phi': 0.565, 'gdot': 5e-3, 'k_n': 2500.0})
    tasks.append({**base, 'run_id': 'C1_fs_N1000_h050_p0.560', 'group': 'hmax_anchor', 'N': 1000, 'phi': 0.560, 'h_max_fac': 0.50})
    tasks.append({**base, 'run_id': 'C1_fs_N350_St001_kn10000_p0.560', 'group': 'st_anchor', 'N': 350, 'phi': 0.560, 'gdot': 1e-3, 'k_n': 10000.0, 'strain_total': 2.4, 'strain_equil': 0.9})
    tasks.append({**base, 'run_id': 'C1_fs_N350_St001_kn10000_p0.570', 'group': 'st_anchor', 'N': 350, 'phi': 0.570, 'gdot': 1e-3, 'k_n': 10000.0, 'strain_total': 2.4, 'strain_equil': 0.9})

    # 1d. Passive ERM flow curves (r_star=0.02) bracketing phi_DST at N=350 and N=1000
    # At gdot=2e-3, eta_f=0.1, sigma_xy = 2e-4 * eta_r.
    # For lubricated eta_r ~ 30: sigma_xy ~ 0.006 -> f_r = 0.6 gives sigma* ~ 0.01, f_r = 0.003 gives sigma* ~ 10-500.
    fr_grid = [0.6, 0.25, 0.12, 0.06, 0.03, 0.012, 0.003]
    for phi in [0.550, 0.560, 0.566]:
        for k, fr in enumerate(fr_grid):
            tasks.append({**base, 'run_id': f"C1_erm_N350_p{phi:.3f}_k{k}", 'group': f'erm_pass_N350_p{phi:.3f}',
                          'N': 350, 'phi': phi, 'f_r': fr, 'r_star': 0.02, 'strain_total': 2.8, 'strain_equil': 1.0})
    for phi in [0.555, 0.565, 0.571]:
        for k, fr in enumerate(fr_grid):
            tasks.append({**base, 'run_id': f"C1_erm_N1000_p{phi:.3f}_k{k}", 'group': f'erm_pass_N1000_p{phi:.3f}',
                          'N': 1000, 'phi': phi, 'f_r': fr, 'r_star': 0.02, 'strain_total': 2.6, 'strain_equil': 0.9})
    return tasks


def build_campaign2_tasks():
    """Campaign 2: Fine passive DST resolution, 2D (sigma_a*, tau_p*) persistence map, active jamming brackets, and Ensemble A ERM flow curves."""
    base = dict(campaign='C2', ensemble='A', mu_p=1.0, act_mode=1, amp_star=0.0, tau_p_gdot=1e-3,
                gdot=2e-3, eta_f=0.1, rho=1.0, k_n=5000.0, h_min_fac=1e-3, h_max_fac=0.05,
                strain_total=2.6, strain_equil=0.9, seed=42)
    tasks = []

    # 2a. Fine-rate passive ERM resolution right across the DST jump at N=350 (phi=0.566) and N=1000 (phi=0.571)
    for N, phi in [(350, 0.566), (1000, 0.571)]:
        for k, fr in enumerate([0.20, 0.165, 0.14, 0.10]):
            tasks.append({**base, 'run_id': f"C2_erm_pass_fine_N{N}_p{phi:.3f}_f{k}",
                          'group': f'erm_pass_N{N}_p{phi:.3f}',
                          'N': N, 'phi': phi, 'act_mode': 0, 'amp_star': 0.0, 'tau_p_gdot': 0.0,
                          'f_r': fr, 'r_star': 0.02})

    # 2b. 2D (sigma_a*, tau_p*) high-stress viscosity & microstructure matrix at phi=0.560 (N=350, Mode 1)
    tps = [3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 0.1, 0.3, 1.0]
    for sa in [150.0, 400.0, 1000.0, 2000.0]:
        for tp in tps:
            tasks.append({**base, 'run_id': f"C2_map56_sa{int(sa)}_tp{tp:g}",
                          'group': 'map_phi056', 'N': 350, 'phi': 0.560,
                          'amp_star': sa, 'tau_p_gdot': tp})
    # Persistence sweep at phi=0.540
    for sa in [150.0, 400.0]:
        for tp in [3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 0.1, 1.0]:
            tasks.append({**base, 'run_id': f"C2_map54_sa{int(sa)}_tp{tp:g}",
                          'group': 'map_phi054', 'N': 350, 'phi': 0.540,
                          'amp_star': sa, 'tau_p_gdot': tp})
    # Active isotropic pressure scaling at phi=0.46, tau_p* = 1.0
    for sa in [150.0, 400.0, 1000.0, 1500.0]:
        tasks.append({**base, 'run_id': f"C2_pact46_sa{int(sa)}_tp1",
                      'group': 'pact_phi046', 'N': 350, 'phi': 0.460,
                      'amp_star': sa, 'tau_p_gdot': 1.0, 'strain_total': 2.2, 'strain_equil': 0.8})

    # 2c. Direct active jamming phi-brackets (sigma*=inf, N=350, Mode 1)
    jam_sweeps = [
        ('jam_rtp_sa200_tp1e-3',  200.0,  1e-3, [0.575, 0.583, 0.590, 0.598]),
        ('jam_rtp_sa400_tp1e-3',  400.0,  1e-3, [0.580, 0.588, 0.596, 0.604]),
        ('jam_rtp_sa1500_tp1e-3', 1500.0, 1e-3, [0.592, 0.602, 0.610, 0.618]),
        ('jam_rtp_sa4000_tp1e-3', 4000.0, 1e-3, [0.605, 0.615, 0.623, 0.630]),
        ('jam_rtp_sa400_tp3e-2',  400.0,  3e-2, [0.562, 0.572, 0.582]),
        ('jam_rtp_sa400_tp1.0',   400.0,  1.0,  [0.548, 0.556, 0.564, 0.572]),
        ('jam_rtp_sa1500_tp1.0',  1500.0, 1.0,  [0.538, 0.546, 0.554, 0.562]),
        ('jam_rtp_sa400_tp3.0',   400.0,  3.0,  [0.548, 0.556, 0.564]),
    ]
    for grp, sa, tp, phis in jam_sweeps:
        for phi in phis:
            tasks.append({**base, 'run_id': f"C2_{grp}_p{phi:.3f}", 'group': grp,
                          'N': 350, 'phi': phi, 'amp_star': sa, 'tau_p_gdot': tp})

    # 2d. Direct Ensemble A ERM flow curves (sweeping f_r at fixed sigma_a*, tau_p*)
    fr_opt = [0.6, 0.25, 0.12, 0.06, 0.03, 0.012, 0.003]
    for grp, phi, sa, tp, frs in [
        ('ermA_sa400_tp1e-3_p0.566',  0.566, 400.0,  1e-3, fr_opt),
        ('ermA_sa400_tp1e-3_p0.585',  0.585, 400.0,  1e-3, fr_opt),
        ('ermA_sa1500_tp1e-3_p0.602', 0.602, 1500.0, 1e-3, fr_opt),
        ('ermA_sa400_tp1.0_p0.545',   0.545, 400.0,  1.0,  [4.0, 1.5, 0.6, 0.25, 0.10, 0.04, 0.01]),
        ('ermA_sa400_tp1.0_p0.555',   0.555, 400.0,  1.0,  [4.0, 1.5, 0.6, 0.25, 0.10, 0.04, 0.01]),
    ]:
        for k, fr in enumerate(frs):
            tasks.append({**base, 'run_id': f"C2_{grp}_k{k}", 'group': grp,
                          'N': 350, 'phi': phi, 'amp_star': sa, 'tau_p_gdot': tp,
                          'f_r': fr, 'r_star': 0.02})

    # 2e. N=1000 finite-size anchors for Ensemble A optimal vs long persistence
    tasks.append({**base, 'run_id': 'C2_N1000_p0.560_sa400_tp1e-3', 'group': 'N1000_anchor',
                  'N': 1000, 'phi': 0.560, 'amp_star': 400.0, 'tau_p_gdot': 1e-3})
    tasks.append({**base, 'run_id': 'C2_N1000_p0.560_sa400_tp1.0', 'group': 'N1000_anchor',
                  'N': 1000, 'phi': 0.560, 'amp_star': 400.0, 'tau_p_gdot': 1.0})
    tasks.append({**base, 'run_id': 'C2_N1000_p0.585_sa400_tp1e-3', 'group': 'N1000_anchor',
                  'N': 1000, 'phi': 0.585, 'amp_star': 400.0, 'tau_p_gdot': 1e-3})
    return tasks


def build_campaign3_tasks():
    """Campaign 3: Continuous vs sudden reorientation (matched tau_corr) & active torques (isotropic, AB, chiral, racemic) + ERM flow curves."""
    base = dict(campaign='C3', ensemble='A', mu_p=1.0, act_mode=1, amp_star=0.0, tau_p_gdot=1e-3,
                gdot=2e-3, eta_f=0.1, rho=1.0, k_n=5000.0, h_min_fac=1e-3, h_max_fac=0.05,
                strain_total=2.0, strain_equil=0.7, seed=42)
    tasks = []

    # 3a. Matched-tau_corr reorientation comparison across all 5 translational modes (sigma_a*=400)
    # Fixed-interval RTP (Modes 1, 9) have tau_corr = 0.5*tau_p => tau_p = 2*tau_corr
    # Poisson RTP (2), ABP (3), AOUP (4) have tau_corr = tau_p => tau_p = tau_corr
    trans_modes = [(1, 'rtp8', 2.0), (9, 'rtps2', 2.0), (2, 'poiss', 1.0), (3, 'abp', 1.0), (4, 'aoup', 1.0)]
    for tc in [1e-3, 1e-2, 0.1]:
        for mode, mname, mult in trans_modes:
            tasks.append({**base, 'run_id': f"C3_reor_p0.56_{mname}_tc{tc:g}",
                          'group': f'reor_p0.56_tc{tc:g}', 'N': 350, 'phi': 0.560,
                          'act_mode': mode, 'amp_star': 400.0, 'tau_p_gdot': mult * tc})
    for mode, mname, mult in trans_modes:
        tasks.append({**base, 'run_id': f"C3_reor_p0.54_{mname}_tc0.1",
                      'group': 'reor_p0.54_tc0.1', 'N': 350, 'phi': 0.540,
                      'act_mode': mode, 'amp_star': 400.0, 'tau_p_gdot': mult * 0.1})

    # Direct ERM flow curve comparison: Mode 1 (fixed RTP, tp=0.02) vs Mode 3 (ABP, tp=0.01) at matched tau_corr=0.01, phi=0.566
    for mode, mname, tp in [(1, 'rtp8', 0.02), (3, 'abp', 0.01)]:
        for k, fr in enumerate([0.6, 0.15, 0.05, 0.015, 0.004]):
            tasks.append({**base, 'run_id': f"C3_erm_{mname}_p0.566_k{k}",
                          'group': f'erm_reor_{mname}', 'N': 350, 'phi': 0.566,
                          'act_mode': mode, 'amp_star': 400.0, 'tau_p_gdot': tp,
                          'f_r': fr, 'r_star': 0.02})

    # 3b. Active torques: Mode 5 (isotropic tumbling) vs Mode 6 (AB torque) at phi=0.560
    for mode, mname, mult in [(5, 'torq5', 2.0), (6, 'torq6', 1.0)]:
        for ta in [100.0, 300.0, 1000.0, 3000.0]:
            tasks.append({**base, 'run_id': f"C3_{mname}_p0.560_ta{int(ta)}",
                          'group': f'{mname}_amp_p0.560', 'N': 350, 'phi': 0.560,
                          'act_mode': mode, 'amp_star': ta, 'tau_p_gdot': mult * 1e-3})

    # Torque persistence sweep at phi=0.585, ta*=1000 (Mode 5, gear-meshing re-thickening)
    for tp in [3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 0.1, 1.0]:
        tasks.append({**base, 'run_id': f"C3_torq5_pers_p0.585_tp{tp:g}",
                      'group': 'torq5_pers_p0.585', 'N': 350, 'phi': 0.585,
                      'act_mode': 5, 'amp_star': 1000.0, 'tau_p_gdot': tp})

    # Active torque jamming phi-brackets (Mode 5, tp=1e-3)
    for grp, ta, phis in [
        ('jam_torq5_ta300',  300.0,  [0.576, 0.584, 0.592, 0.600]),
        ('jam_torq5_ta1000', 1000.0, [0.595, 0.604, 0.612, 0.620]),
        ('jam_torq5_ta3000', 3000.0, [0.614, 0.622, 0.629, 0.635]),
    ]:
        for phi in phis:
            tasks.append({**base, 'run_id': f"C3_{grp}_p{phi:.3f}", 'group': grp,
                          'N': 350, 'phi': phi, 'act_mode': 5, 'amp_star': ta, 'tau_p_gdot': 1e-3})

    # Uniform chiral spinners (Mode 7, +-300 and +-1000) and racemic spinners (Mode 8, 1000)
    for ta, sgn in [(-300.0, 'm300'), (300.0, 'p300')]:
        for phi in [0.560, 0.578, 0.588, 0.598]:
            tasks.append({**base, 'run_id': f"C3_chiral_{sgn}_p{phi:.3f}",
                          'group': f'chiral_{sgn}', 'N': 350, 'phi': phi,
                          'act_mode': 7, 'amp_star': ta, 'tau_p_gdot': 1.0})
    for mode, grp, ta in [(7, 'chiral_m1000', -1000.0), (7, 'chiral_p1000', 1000.0), (8, 'racemic_1000', 1000.0)]:
        for phi in [0.585, 0.598, 0.608, 0.618]:
            tasks.append({**base, 'run_id': f"C3_{grp}_p{phi:.3f}",
                          'group': grp, 'N': 350, 'phi': phi,
                          'act_mode': mode, 'amp_star': ta, 'tau_p_gdot': 1.0})

    # Direct Active-Torque ERM flow curves (5 f_r values each)
    for grp, mode, phi, ta, tp in [
        ('ermT_iso1000_p0.585',    5, 0.585,  1000.0, 1e-3),
        ('ermT_iso1000_p0.608',    5, 0.608,  1000.0, 1e-3),
        ('ermT_chiralm300_p0.560', 7, 0.560, -300.0,  1.0),
        ('ermT_chiralm300_p0.595', 7, 0.595, -300.0,  1.0),
    ]:
        for k, fr in enumerate([0.6, 0.15, 0.05, 0.015, 0.004]):
            tasks.append({**base, 'run_id': f"C3_{grp}_k{k}", 'group': grp,
                          'N': 350, 'phi': phi, 'act_mode': mode, 'amp_star': ta,
                          'tau_p_gdot': tp, 'f_r': fr, 'r_star': 0.02})

    # N=1000 active-torque anchors
    tasks.append({**base, 'run_id': 'C3_N1000_torq5_p0.560_ta1000', 'group': 'N1000_anchor',
                  'N': 1000, 'phi': 0.560, 'act_mode': 5, 'amp_star': 1000.0, 'tau_p_gdot': 1e-3})
    tasks.append({**base, 'run_id': 'C3_N1000_chiral_p0.560_m300', 'group': 'N1000_anchor',
                  'N': 1000, 'phi': 0.560, 'act_mode': 7, 'amp_star': -300.0, 'tau_p_gdot': 1.0})
    return tasks


def build_campaign4_tasks():
    """Campaign 4: Ensemble B (physical fixed-swimmer rheometer) ERM flow curves at BOTH N=1000 (phi=0.571, 0.580) and N=350 (phi=0.566, 0.578)."""
    base = dict(campaign='C4', ensemble='B', mu_p=1.0, act_mode=1, r_star=0.02,
                gdot=2e-3, eta_f=0.1, rho=1.0, k_n=5000.0, h_min_fac=1e-3, h_max_fac=0.05,
                strain_total=2.0, strain_equil=0.7, seed=42)
    tasks = []

    # 4a. DIRECT N=1000 ENSEMBLE B DST REMOVAL TEST at phi=0.571 (strictly inside N=1000 passive DST window!)
    # and SJ survival at phi=0.580 (above N=1000 passive phi_J!)
    gd_5 = [0.0063, 0.0151, 0.0314, 0.08, 0.40]
    for grp, Af, Tp in [
        ('ensB_N1000_p0.571_Af3_Tp0.1',  3.0,  0.1),
        ('ensB_N1000_p0.571_Af6_Tp2.0',  6.0,  2.0),
        ('ensB_N1000_p0.571_Af12_Tp2.0', 12.0, 2.0),
    ]:
        for k, gd in enumerate(gd_5):
            tasks.append({**base, 'run_id': f"C4_{grp}_k{k}", 'group': grp,
                          'N': 1000, 'phi': 0.571, 'A_f': Af, 'T_p': Tp, 'gdot_star': gd})
    for k, gd in enumerate([0.0063, 0.025, 0.10, 0.40]):
        tasks.append({**base, 'run_id': f"C4_ensB_N1000_p0.580_Af12_Tp1.0_k{k}",
                      'group': 'ensB_N1000_p0.580_Af12_Tp1.0',
                      'N': 1000, 'phi': 0.580, 'A_f': 12.0, 'T_p': 1.0, 'gdot_star': gd})

    # 4b. Dense N=350 Ensemble B flow curves inside passive DST window (phi=0.566)
    ensB_566 = [
        (1.0, 0.1), (3.0, 0.1), (10.0, 0.1), (25.0, 0.1),
        (1.0, 0.5), (3.0, 0.5), (8.0, 0.5),
        (1.0, 2.0), (3.0, 2.0), (6.0, 2.0), (12.0, 2.0),
    ]
    for Af, Tp in ensB_566:
        grp = f"ensB_N350_p0.566_Af{Af:g}_Tp{Tp:g}"
        for k, gd in enumerate(gd_5):
            tasks.append({**base, 'run_id': f"C4_{grp}_k{k}", 'group': grp,
                          'N': 350, 'phi': 0.566, 'A_f': Af, 'T_p': Tp, 'gdot_star': gd})

    # Shear-jamming regime at N=350, phi=0.578 (> phi_J^pass)
    for Af, Tp in [(1.0, 0.1), (3.0, 1.0), (12.0, 1.0)]:
        grp = f"ensB_N350_p0.578_Af{Af:g}_Tp{Tp:g}"
        for k, gd in enumerate([0.0063, 0.025, 0.10, 0.40]):
            tasks.append({**base, 'run_id': f"C4_{grp}_k{k}", 'group': grp,
                          'N': 350, 'phi': 0.578, 'A_f': Af, 'T_p': Tp, 'gdot_star': gd})

    # Extra low-gdot* quiescent contact collapse points across wide (A_f, T_p) range at phi=0.566 (N=350)
    extra_quiesc = [
        (0.5, 1.0), (1.5, 1.0), (2.0, 1.0), (4.0, 1.0), (6.0, 1.0),
        (12.0, 0.2), (2.0, 5.0), (4.0, 5.0), (8.0, 0.05), (18.0, 0.2),
    ]
    for Af, Tp in extra_quiesc:
        tasks.append({**base, 'run_id': f"C4_quiesc_N350_p0.566_Af{Af:g}_Tp{Tp:g}",
                      'group': 'ensB_quiesc_extra', 'N': 350, 'phi': 0.566,
                      'A_f': Af, 'T_p': Tp, 'gdot_star': 0.0063})
    # 4c. Long-persistence (T_p=20) persistence-crossing & complete DST-elimination test at N=1000 (phi=0.571) and N=350 (phi=0.566, 0.560)
    for k, gd in enumerate(gd_5):
        tasks.append({**base, 'run_id': f"C4_ensB_N1000_p0.571_Af12_Tp20.0_k{k}",
                      'group': 'ensB_N1000_p0.571_Af12_Tp20.0',
                      'N': 1000, 'phi': 0.571, 'A_f': 12.0, 'T_p': 20.0, 'gdot_star': gd})
    for k, gd in enumerate([0.0015] + gd_5):
        tasks.append({**base, 'run_id': f"C4_ensB_N350_p0.566_Af12_Tp20.0_k{k}",
                      'group': 'ensB_N350_p0.566_Af12_Tp20.0',
                      'N': 350, 'phi': 0.566, 'A_f': 12.0, 'T_p': 20.0, 'gdot_star': gd})
    for k, gd in enumerate(gd_5):
        tasks.append({**base, 'run_id': f"C4_ensB_N350_p0.560_Af12_Tp2.0_k{k}",
                      'group': 'ensB_N350_p0.560_Af12_Tp2.0',
                      'N': 350, 'phi': 0.560, 'A_f': 12.0, 'T_p': 2.0, 'gdot_star': gd})
    return tasks


def main():
    parser = argparse.ArgumentParser(description='Run PC-007919 3D HLGD+ERM simulation campaigns.')
    parser.add_argument('--campaign', type=str, required=True, choices=['1', '2', '3', '4', 'all'])
    parser.add_argument('--workers', type=int, default=8)
    parser.add_argument('--outdir', type=str, default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data'))
    args = parser.parse_args()

    if args.campaign in ('1', 'all'):
        run_batch(build_campaign1_tasks(), os.path.join(args.outdir, 'campaign1_passive_calibration.csv'), workers=args.workers)
    if args.campaign in ('2', 'all'):
        run_batch(build_campaign2_tasks(), os.path.join(args.outdir, 'campaign2_ensembleA_persistence.csv'), workers=args.workers)
    if args.campaign in ('3', 'all'):
        run_batch(build_campaign3_tasks(), os.path.join(args.outdir, 'campaign3_activity_modes.csv'), workers=args.workers)
    if args.campaign in ('4', 'all'):
        run_batch(build_campaign4_tasks(), os.path.join(args.outdir, 'campaign4_ensembleB_flowcurves.csv'), workers=args.workers)


if __name__ == '__main__':
    main()
