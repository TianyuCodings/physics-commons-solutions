#!/usr/bin/env python3
"""Pillar D: Direct 3D Static Four-Point Matrix (S^(4))^-1 Inversion, q_c-Convergence,
c^(3) Isolation, Exact q_c=inf Parseval Benchmark & Pihlajamaa (2023) Reconciliation (PC-3247).

Generates raw data (`data/pillar_d_s4.json`) for:
  1. 3D WCA-6 (rho=0.95, T=1.0, N=256, k=7.0818, Pihlajamaa et al. 2023 benchmark;
     40 independent seeds 7100..7139, 15 snapshots/seed x 12 k-directions = 7,200 samples):
     - Exact unclipped reciprocal-space 1D radial-shell (S^(4))^-1 inversion (collective
       pair-force additive subspace) across q_c in {10, 14, 18, 24, 32, 42, 52, 64} at
       BOTH dq = 0.5 and dq = 1.0 (with 2-fold out-of-sample CV, correlation-matrix
       conditioning, RY noise-free c(q) and simulated c_sim(q), MCT, and K_exStat_diagDyn
       resolution test).
     - Direct 2D (q_min, q_max)-binned (S^(4))^-1 inversion & c^(3) isolation across
       q_c in {10, 14, 18, 24, 32} (plus fine-bin test at q_c=18, 32), documenting
       bin-width sensitivity of 2D coarse bins and low-q c^(3) magnitude.
     - Exact q_c = inf real-space Parseval K_Om(t), K_offdiag^orth(t), full real-space
       K_offdiag^unorth(t), and exact q != 0, k (Pihlajamaa-convention) K_offdiag^unorth,noz(t)
       using high-resolution (dr = 0.001) Rogers-Young c'(r).
  2. 3D WCA-18 (phi_eff=0.4754, N=256; 20 seeds 7200..7219, 12 snaps x 12 k = 2,880 samples):
     - Unclipped 1D radial-shell convergence pushed to q_c = 10..96 + exact q_c = inf Parseval.

Requirements: Python 3 + numpy + scipy (automatically accelerates with numba if installed).
Usage:
  python3 pillar_d_s4_inversion_c3.py --out data/pillar_d_s4.json --workers 10
  python3 pillar_d_s4_inversion_c3.py --quick-verify
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import argparse
import json
import multiprocessing as mp
import time
import numpy as np
from scipy import integrate, optimize
from scipy.fft import dst as scipy_dst

try:
    from numba import njit
    HAS_NUMBA = True
except ImportError:
    HAS_NUMBA = False
    def njit(*args, **kwargs):
        def wrap(f): return f
        return wrap


@njit(fastmath=True)
def build_nlist_3d(pos, L, rlist):
    N = pos.shape[0]; rlist2 = rlist * rlist; halfL = 0.5 * L
    nb = np.empty((N, 80), dtype=np.int32); cnt = np.zeros(N, dtype=np.int32)
    for i in range(N - 1):
        xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
        for j in range(i + 1, N):
            dx = xi - pos[j, 0]; dy = yi - pos[j, 1]; dz = zi - pos[j, 2]
            if dx > halfL: dx -= L
            elif dx < -halfL: dx += L
            if dy > halfL: dy -= L
            elif dy < -halfL: dy += L
            if dz > halfL: dz -= L
            elif dz < -halfL: dz += L
            if dx * dx + dy * dy + dz * dz < rlist2:
                c = cnt[i]
                if c < 80:
                    nb[i, c] = j; cnt[i] = c + 1
    return nb, cnt


@njit(fastmath=True)
def wca_forces_3d_nl(pos, L, n_exp, nb, cnt):
    N = pos.shape[0]; forces = np.zeros_like(pos)
    rcut = 2.0 ** (1.0 / n_exp); rcut2 = rcut * rcut; halfL = 0.5 * L
    u_sum = 0.0; vir = 0.0
    m_pow = n_exp // 2
    for i in range(N - 1):
        xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]; ci = cnt[i]
        for k in range(ci):
            j = nb[i, k]
            dx = xi - pos[j, 0]; dy = yi - pos[j, 1]; dz = zi - pos[j, 2]
            if dx > halfL: dx -= L
            elif dx < -halfL: dx += L
            if dy > halfL: dy -= L
            elif dy < -halfL: dy += L
            if dz > halfL: dz -= L
            elif dz < -halfL: dz += L
            r2 = dx * dx + dy * dy + dz * dz
            if r2 < rcut2:
                inv_r2 = 1.0 / r2
                inv_rn = 1.0; base = inv_r2; e = m_pow
                while e > 0:
                    if (e & 1) == 1:
                        inv_rn *= base
                    base *= base; e >>= 1
                f_over_r = 4.0 * n_exp * (2.0 * inv_rn * inv_rn - inv_rn) * inv_r2
                fx = f_over_r * dx; fy = f_over_r * dy; fz = f_over_r * dz
                forces[i, 0] += fx; forces[i, 1] += fy; forces[i, 2] += fz
                forces[j, 0] -= fx; forces[j, 1] -= fy; forces[j, 2] -= fz
                u_sum += 4.0 * (inv_rn * inv_rn - inv_rn) + 1.0
                vir += f_over_r * r2
    return forces, u_sum / N, 1.0 + vir / (3.0 * N)


@njit(fastmath=True)
def eff_forces_3d_tab(pos, L, cpr_tab, dr, r_max):
    N = pos.shape[0]; forces = np.zeros_like(pos)
    n_tab = len(cpr_tab); rmax2 = r_max * r_max; halfL = 0.5 * L
    for i in range(N - 1):
        xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
        for j in range(i + 1, N):
            dx = xi - pos[j, 0]; dy = yi - pos[j, 1]; dz = zi - pos[j, 2]
            if dx > halfL: dx -= L
            elif dx < -halfL: dx += L
            if dy > halfL: dy -= L
            elif dy < -halfL: dy += L
            if dz > halfL: dz -= L
            elif dz < -halfL: dz += L
            r2 = dx * dx + dy * dy + dz * dz
            if r2 < rmax2 and r2 > 1e-12:
                r = np.sqrt(r2); idx = r / dr; i0 = int(idx)
                if i0 < n_tab - 1:
                    fr = idx - i0
                    val = (1.0 - fr) * cpr_tab[i0] + fr * cpr_tab[i0 + 1]
                    fx = val * dx; fy = val * dy; fz = val * dz
                    forces[i, 0] += fx; forces[i, 1] += fy; forces[i, 2] += fz
                    forces[j, 0] -= fx; forces[j, 1] -= fy; forces[j, 2] -= fz
    return forces


@njit(fastmath=True)
def bd_wca_3d(pos, L, n_exp, dt, n_steps, rng_buf):
    N = pos.shape[0]; sq2dt = np.sqrt(2.0 * dt)
    rlist = (2.0 ** (1.0 / n_exp)) + 0.35
    nb, cnt = build_nlist_3d(pos, L, rlist)
    for s in range(n_steps):
        if s > 0 and (s % 25 == 0):
            nb, cnt = build_nlist_3d(pos, L, rlist)
        forces, _, _ = wca_forces_3d_nl(pos, L, n_exp, nb, cnt)
        for i in range(N):
            for c in range(3):
                step_c = forces[i, c] * dt + sq2dt * rng_buf[s, i, c]
                if step_c > 0.08: step_c = 0.08
                elif step_c < -0.08: step_c = -0.08
                x = pos[i, c] + step_c
                x -= L * np.floor(x / L)
                pos[i, c] = x


@njit(fastmath=True)
def trig_tables_halfz(pos, L, nmax, xy_nx, xy_ny):
    N = pos.shape[0]; M = 2 * nmax + 1; Mz = nmax + 1; k0 = 2.0 * np.pi / L
    ex = np.empty((N, M), dtype=np.complex128)
    ey = np.empty((N, M), dtype=np.complex128)
    ez = np.empty((N, Mz), dtype=np.complex128)
    for j in range(N):
        kx = k0 * pos[j, 0]; ky = k0 * pos[j, 1]; kz = k0 * pos[j, 2]
        wx = complex(np.cos(kx), np.sin(kx))
        wy = complex(np.cos(ky), np.sin(ky))
        wz = complex(np.cos(kz), np.sin(kz))
        ex[j, nmax] = 1.0; ey[j, nmax] = 1.0; ez[j, 0] = 1.0
        vx = 1.0 + 0.0j; vy = 1.0 + 0.0j; vz = 1.0 + 0.0j
        for m in range(1, nmax + 1):
            vx *= wx; ex[j, nmax + m] = vx; ex[j, nmax - m] = vx.conjugate()
            vy *= wy; ey[j, nmax + m] = vy; ey[j, nmax - m] = vy.conjugate()
            vz *= wz; ez[j, m] = vz
    n_xy = len(xy_nx)
    exy = np.empty((N, n_xy), dtype=np.complex128)
    for j in range(N):
        for c in range(n_xy):
            exy[j, c] = ex[j, xy_nx[c] + nmax] * ey[j, xy_ny[c] + nmax]
    return exy, ez


@njit(fastmath=True)
def unpack_hermitian(half_mat, xy_nx, xy_ny, nmax):
    M = 2 * nmax + 1
    rho = np.zeros((M, M, M), dtype=np.complex128)
    n_xy = len(xy_nx)
    for c in range(n_xy):
        ix = xy_nx[c]; iy = xy_ny[c]
        ixp = ix + nmax; iyp = iy + nmax
        ixm = -ix + nmax; iym = -iy + nmax
        rho[ixp, iyp, nmax] = half_mat[c, 0]
        for iz in range(1, nmax + 1):
            v = half_mat[c, iz]
            rho[ixp, iyp, nmax + iz] = v
            rho[ixm, iym, nmax - iz] = v.conjugate()
    return rho


def rho_grid_fast(pos, L, nmax, xy_nx, xy_ny):
    exy, ez = trig_tables_halfz(pos, L, nmax, xy_nx, xy_ny)
    return unpack_hermitian(exy.T @ ez, xy_nx, xy_ny, nmax)


@njit(fastmath=True)
def accum_1d_shells(rho, k_vec, q_idx, p_idx, q_sh, p_sh, q_par, p_par, n_sh, nmax):
    out = np.zeros(n_sh, dtype=np.complex128)
    n_pairs = len(q_sh)
    for i in range(n_pairs):
        qx, qy, qz = q_idx[i, 0] + nmax, q_idx[i, 1] + nmax, q_idx[i, 2] + nmax
        px, py, pz = p_idx[i, 0] + nmax, p_idx[i, 1] + nmax, p_idx[i, 2] + nmax
        prod = rho[qx, qy, qz] * rho[px, py, pz]
        out[q_sh[i]] += q_par[i] * prod
        ps = p_sh[i]
        if ps >= 0:
            out[ps] += p_par[i] * prod
    rho_k = rho[k_vec[0] + nmax, k_vec[1] + nmax, k_vec[2] + nmax]
    return out, rho_k


@njit(fastmath=True)
def accum_2d_bins(rho, k_vec, q_idx, p_idx, bin_id, n_bins, nmax):
    out = np.zeros(n_bins, dtype=np.complex128)
    n_pairs = len(bin_id)
    for i in range(n_pairs):
        qx, qy, qz = q_idx[i, 0] + nmax, q_idx[i, 1] + nmax, q_idx[i, 2] + nmax
        px, py, pz = p_idx[i, 0] + nmax, p_idx[i, 1] + nmax, p_idx[i, 2] + nmax
        out[bin_id[i]] += rho[qx, qy, qz] * rho[px, py, pz]
    rho_k = rho[k_vec[0] + nmax, k_vec[1] + nmax, k_vec[2] + nmax]
    return out, rho_k


def solve_ry_wca3d(rho, n_exp):
    """Thermodynamically self-consistent Rogers-Young OZ closure for 3D WCA-n (fine dr=0.001)."""
    Nfft = 16384; dr = 0.001
    r = np.arange(1, Nfft + 1) * dr
    dk = np.pi / (Nfft * dr); k = np.arange(1, Nfft + 1) * dk
    rcut = 2.0 ** (1.0 / n_exp)
    beta_v = np.where(r < rcut, 4.0 * (r ** (-2 * n_exp) - r ** (-n_exp)) + 1.0, 0.0)
    beta_v = np.clip(beta_v, 0.0, 500.0)
    vp = np.where(r < rcut, -4.0 * n_exp * (2.0 * r ** (-2 * n_exp - 1) - r ** (-n_exp - 1)), 0.0)

    def dst(f):
        s = scipy_dst(r[:-1] * f[:-1], type=1) * 0.5
        out = np.zeros(Nfft); out[:-1] = (4.0 * np.pi * dr / k[:-1]) * s; return out

    def idst(F):
        s = scipy_dst(k[:-1] * F[:-1], type=1) * 0.5
        out = np.zeros(Nfft); out[:-1] = (dk / (2.0 * np.pi * np.pi * r[:-1])) * s; return out

    def solve_alpha(alpha, rho_v=rho):
        gam = np.zeros(Nfft)
        f_ry = 1.0 - np.exp(-alpha * r)
        for _ in range(1500):
            g = np.exp(-beta_v) * (1.0 + (np.exp(np.clip(gam * f_ry, -50.0, 20.0)) - 1.0) / np.maximum(f_ry, 1e-12))
            c_r = g - 1.0 - gam
            ck = dst(c_r)
            gk = rho_v * ck * ck / np.maximum(1.0 - rho_v * ck, 1e-5)
            gam_new = idst(gk)
            if np.max(np.abs(gam_new - gam)) < 1e-10:
                gam = gam_new; break
            gam = 0.72 * gam + 0.28 * gam_new
        Sk = 1.0 / (1.0 - rho_v * ck)
        Z_vir = 1.0 - (2.0 * np.pi * rho_v / 3.0) * float(np.trapezoid(r**3 * g * vp, r))
        return r, k, g, c_r, ck, Sk, Z_vir

    def diff_comp(alpha):
        _, _, _, _, ck, _, _ = solve_alpha(alpha, rho)
        _, _, _, _, _, _, Zp = solve_alpha(alpha, rho + 0.004)
        _, _, _, _, _, _, Zm = solve_alpha(alpha, rho - 0.004)
        dP = ((rho + 0.004) * Zp - (rho - 0.004) * Zm) / 0.008
        return dP - (1.0 - rho * ck[0])

    alpha_opt = optimize.brentq(diff_comp, 0.08, 2.0, xtol=1e-4)
    r, k, g, c_r, ck, Sk, Z_vir = solve_alpha(alpha_opt, rho)
    cp_r = np.gradient(c_r, dr)
    return {"alpha": float(alpha_opt), "r": r, "dr": dr, "k": k, "g": g, "c_r": c_r,
            "cp_r": cp_r, "ck": ck, "Sk": Sk, "Z_vir": float(Z_vir)}


def build_2d_configs(k_vecs, k0, qc_2d_list):
    qc_max = max(qc_2d_list)
    nmax = int(np.ceil(qc_max / k0)) + 1
    k_mag = np.linalg.norm(k_vecs[0]) * k0
    g = np.arange(-nmax, nmax + 1, dtype=np.int32)
    gx, gy, gz = np.meshgrid(g, g, g, indexing="ij")
    all_n = np.column_stack([gx.ravel(), gy.ravel(), gz.ravel()])
    all_q = np.linalg.norm(all_n, axis=1) * k0
    m0 = (all_q > 1e-9) & (all_q <= qc_max + 1e-9)
    cand_n = all_n[m0]; cand_q = all_q[m0]

    per_k_base = []
    for kv in k_vecs:
        kv_arr = np.array(kv, dtype=np.int32)
        p_n = kv_arr[None, :] - cand_n
        p_q = np.linalg.norm(p_n, axis=1) * k0
        valid = (p_q > 1e-9) & (p_q <= qc_max + 1e-9)
        c1 = cand_n[:, 0] < p_n[:, 0]
        c2 = (cand_n[:, 0] == p_n[:, 0]) & (cand_n[:, 1] < p_n[:, 1])
        c3 = (cand_n[:, 0] == p_n[:, 0]) & (cand_n[:, 1] == p_n[:, 1]) & (cand_n[:, 2] <= p_n[:, 2])
        valid &= (c1 | c2 | c3)
        qn = cand_n[valid].astype(np.int32); pn = p_n[valid].astype(np.int32)
        qm = cand_q[valid]; pm = p_q[valid]
        sf = np.all(qn == pn, axis=1)
        qmin = np.minimum(qm, pm); qmax = np.maximum(qm, pm)
        khat = (kv_arr * k0) / k_mag
        per_k_base.append((qn, pn, qm, pm, qmin, qmax, (qn @ khat) * k0, (pn @ khat) * k0, sf))

    def make_edges(qc, dq_scale=1.0):
        edges = [0.0]; cur = 0.0
        while cur < qc - 1e-9:
            step = (1.75 if cur < 14.0 else (2.5 if cur < 28.0 else 4.0)) * dq_scale
            nxt = min(qc, cur + step)
            if qc - nxt < 0.4 * step:
                nxt = qc
            edges.append(nxt); cur = nxt
        return np.array(edges)

    cfgs = {}
    for qc in qc_2d_list:
        for tag, dqs in [("std", 1.0)] + ([("fine", 0.7)] if qc in (18.0, 32.0) else []):
            edges = make_edges(qc, dqs); ne = len(edges) - 1
            qn0, pn0, qm0, pm0, qmin0, qmax0, qp0, pp0, sf0 = per_k_base[0]
            m0q = qmax0 <= qc + 1e-9
            im0 = np.clip(np.searchsorted(edges, qmin0[m0q], side="right") - 1, 0, ne - 1)
            ix0 = np.clip(np.searchsorted(edges, qmax0[m0q], side="right") - 1, 0, ne - 1)
            uniq = np.unique(im0 * ne + ix0)
            k2b = {int(k): i for i, k in enumerate(uniq)}
            per_k_cfg = []
            for qn, pn, qm, pm, qmin, qmax, qp, pp, sf in per_k_base:
                m = qmax <= qc + 1e-9
                im = np.clip(np.searchsorted(edges, qmin[m], side="right") - 1, 0, ne - 1)
                ix = np.clip(np.searchsorted(edges, qmax[m], side="right") - 1, 0, ne - 1)
                bids = np.array([k2b[int(rk)] for rk in (im * ne + ix)], dtype=np.int32)
                per_k_cfg.append((qn[m], pn[m], qm[m], pm[m], qp[m], pp[m], sf[m], bids))
            cfgs[f"{qc:.1f}_{tag}"] = {"qc": qc, "tag": tag, "Mb": len(uniq), "n_pairs": int(np.sum(m0q)), "per_k": per_k_cfg}
    return cfgs


_G = {}


def _worker_seed(seed):
    L = _G["L"]; N = _G["N"]; n_exp = _G["n_exp"]; dt = _G["dt"]; t_lags = _G["t_lags"]
    eq_steps = _G["eq_steps"]; n_snaps = _G["n_snaps"]; sep_steps = _G["sep_steps"]
    k_vecs = _G["k_vecs"]; nmax = _G["nmax"]; xy_nx = _G["xy_nx"]; xy_ny = _G["xy_ny"]
    per_k_1d = _G["per_k_1d"]; n_sh = _G["n_sh"]
    cfgs_2d = _G["cfgs_2d"]; cpr_ry = _G["cpr_ry"]; dr_oz = _G["dr_oz"]
    q_flat_idx = _G["q_flat_idx"]; q_flat_sh = _G["q_flat_sh"]; sh_counts = _G["sh_counts"]
    k0 = 2.0 * np.pi / L; k_mag = np.linalg.norm(k_vecs[0]) * k0
    kv_arr = np.array(k_vecs, dtype=np.int32); kv_phys = kv_arr * k0; khat = kv_phys / k_mag
    lag_steps = [int(round(tl / dt)) for tl in t_lags]
    n_lags = len(lag_steps); n_k = len(k_vecs)
    rlist = (2.0 ** (1.0 / n_exp)) + 0.35

    rng = np.random.default_rng(seed)
    # 4x4x4 FCC lattice (256 sites, nearest-neighbor dist = L / (4*sqrt(2)) = 1.14*sigma > r_cut -> ZERO initial overlap!)
    basis = [(0.0, 0.0, 0.0), (0.5, 0.5, 0.0), (0.5, 0.0, 0.5), (0.0, 0.5, 0.5)]
    pts = []
    for ix in range(4):
        for iy in range(4):
            for iz in range(4):
                for bx, by, bz in basis:
                    if len(pts) < N:
                        pts.append([(ix + bx) * L / 4.0, (iy + by) * L / 4.0, (iz + bz) * L / 4.0])
    pos = (np.array(pts, dtype=np.float64) + (rng.random((N, 3)) - 0.5) * 0.04) % L
    # Melt FCC lattice completely at high temperature (WCA-6, T_melt=4.0, t_melt=0.4) -> liquid!
    for _ in range(8):
        bd_wca_3d(pos, L, 6, 2e-5, 2500, rng.standard_normal((2500, N, 3)) * 2.0)
    # Equilibrate at target potential and T=1.0
    rem = eq_steps
    while rem > 0:
        s = min(2500, rem)
        bd_wca_3d(pos, L, n_exp, dt, s, rng.standard_normal((s, N, 3)))
        rem -= s

    C1_raw = np.zeros((n_lags, n_sh, n_sh))
    r_Psi1 = np.zeros((n_lags, n_sh))
    Psi1_r = np.zeros((n_lags, n_sh))
    b1_raw = np.zeros(n_sh)
    acc2 = {}
    for ck, meta in cfgs_2d.items():
        Mb = meta["Mb"]
        acc2[ck] = {"C_raw": np.zeros((n_lags, Mb, Mb)), "r_Phi": np.zeros((n_lags, Mb)),
                    "Phi_r": np.zeros((n_lags, Mb)), "b_raw": np.zeros(Mb)}

    F_k = np.zeros(n_lags)
    K_Om_raw = np.zeros(n_lags); rk_Ab = np.zeros(n_lags); Ab_rk = np.zeros(n_lags)
    K_ry_raw = np.zeros(n_lags); rk_Ary = np.zeros(n_lags); Ary_rk = np.zeros(n_lags)
    n_qF = len(sh_counts)
    Fq_sum = np.zeros((n_lags, n_qF)); Fq_cnt = np.zeros(n_qF)
    u_acc = 0.0; z_acc = 0.0; s_bragg_acc = 0.0

    for _ in range(n_snaps):
        ps = pos.copy()
        nb0, cnt0 = build_nlist_3d(ps, L, rlist)
        _, u0, z0 = wca_forces_3d_nl(ps, L, n_exp, nb0, cnt0)
        u_acc += u0; z_acc += z0
        s_bragg_acc += float(np.abs(np.sum(np.exp(1j * k0 * (4.0 * ps[:, 0] + 4.0 * ps[:, 1] + 4.0 * ps[:, 2])))) ** 2) / N

        psi0_list = [None] * n_k
        rk0_list = [0j] * n_k
        phi0_map = {ck: [None] * n_k for ck in cfgs_2d}
        A0_list = None; Ae0_list = None; rho0_f = None
        cur = 0
        for il, tgt in enumerate(lag_steps):
            if tgt > cur:
                ds = tgt - cur
                bd_wca_3d(ps, L, n_exp, dt, ds, rng.standard_normal((ds, N, 3)))
                cur = tgt
            nb_t, cnt_t = build_nlist_3d(ps, L, rlist)
            fb_t, _, _ = wca_forces_3d_nl(ps, L, n_exp, nb_t, cnt_t)
            fe_t = eff_forces_3d_tab(ps, L, cpr_ry, dr_oz, 0.49 * L)
            rho_t = rho_grid_fast(ps, L, nmax, xy_nx, xy_ny)
            ph = np.exp(1j * (ps @ kv_phys.T))
            Ab_t = 1j * np.sum((fb_t @ khat.T) * ph, axis=0)
            Ary_t = 1j * np.sum((fe_t @ khat.T) * ph, axis=0)

            rt_f = rho_t.ravel()[q_flat_idx]
            if il == 0:
                rho0_f = rt_f.copy()
                A0_list = Ab_t; Ae0_list = Ary_t
            prod_f = (rho0_f.real * rt_f.real + rho0_f.imag * rt_f.imag) / N
            Fq_sum[il] += np.bincount(q_flat_sh, weights=prod_f, minlength=n_qF)

            for ik in range(n_k):
                qn, pn, qsh, psh, qpar, ppar = per_k_1d[ik]
                psit, rkt = accum_1d_shells(rho_t, kv_arr[ik], qn, pn, qsh, psh, qpar, ppar, n_sh, nmax)
                if il == 0:
                    psi0_list[ik] = psit
                    rk0_list[ik] = rkt
                    b1_raw += np.real(np.conj(psit) * A0_list[ik]) / N
                psi0 = psi0_list[ik]; rk0 = rk0_list[ik]
                A0 = A0_list[ik]; Ae0 = Ae0_list[ik]
                At = Ab_t[ik]; Aet = Ary_t[ik]
                F_k[il] += np.real(np.conj(rk0) * rkt) / N
                K_Om_raw[il] += np.real(np.conj(A0) * At) / N
                rk_Ab[il] += np.real(np.conj(rk0) * At) / N
                Ab_rk[il] += np.real(np.conj(A0) * rkt) / N
                K_ry_raw[il] += np.real(np.conj(Ae0) * Aet) / N
                rk_Ary[il] += np.real(np.conj(rk0) * Aet) / N
                Ary_rk[il] += np.real(np.conj(Ae0) * rkt) / N
                C1_raw[il] += np.real(np.outer(np.conj(psi0), psit)) / N
                r_Psi1[il] += np.real(np.conj(rk0) * psit) / N
                Psi1_r[il] += np.real(np.conj(psi0) * rkt) / N

                for ck, meta in cfgs_2d.items():
                    qn2, pn2, _, _, _, _, _, bids = meta["per_k"][ik]
                    Mb = meta["Mb"]
                    phit, _ = accum_2d_bins(rho_t, kv_arr[ik], qn2, pn2, bids, Mb, nmax)
                    if il == 0:
                        phi0_map[ck][ik] = phit
                        acc2[ck]["b_raw"] += np.real(np.conj(phit) * A0) / N
                    phi0 = phi0_map[ck][ik]
                    acc2[ck]["C_raw"][il] += np.real(np.outer(np.conj(phi0), phit)) / N
                    acc2[ck]["r_Phi"][il] += np.real(np.conj(rk0) * phit) / N
                    acc2[ck]["Phi_r"][il] += np.real(np.conj(phi0) * rkt) / N
            del rho_t
        Fq_cnt += sh_counts

        rem_s = sep_steps
        while rem_s > 0:
            s = min(2000, rem_s)
            bd_wca_3d(pos, L, n_exp, dt, s, rng.standard_normal((s, N, 3)))
            rem_s -= s

    return {
        "seed": seed, "ns": n_snaps * n_k, "u": u_acc / n_snaps, "z": z_acc / n_snaps,
        "s_bragg": s_bragg_acc / n_snaps,
        "F_k": F_k, "K_Om_raw": K_Om_raw, "rk_Ab": rk_Ab, "Ab_rk": Ab_rk,
        "K_ry_raw": K_ry_raw, "rk_Ary": rk_Ary, "Ary_rk": Ary_rk,
        "C1_raw": C1_raw, "r_Psi1": r_Psi1, "Psi1_r": Psi1_r, "b1_raw": b1_raw,
        "acc2": acc2, "Fq_sum": Fq_sum, "Fq_cnt": Fq_cnt,
    }


def run_system(label, n_exp, rho, N, seeds, dt, eq_steps, n_snaps, sep_steps, t_lags,
               qc_max, qc_1d_list, qc_2d_list, workers):
    t0 = time.time()
    L = (N / rho) ** (1.0 / 3.0); k0 = 2.0 * np.pi / L
    # Pick shell closest to k ~ 7.08 (|n|^2 = 53 for N=256 rho=0.95)
    k_vecs = [
        (7, 2, 0), (7, -2, 0), (2, 7, 0), (-2, 7, 0),
        (7, 0, 2), (7, 0, -2), (2, 0, 7), (-2, 0, 7),
        (0, 7, 2), (0, 7, -2), (0, 2, 7), (0, -2, 7),
    ]
    k_mag = float(np.linalg.norm(k_vecs[0]) * k0)

    ry = solve_ry_wca3d(rho, n_exp)
    i_cut = int((0.5 * L) / ry["dr"]) + 2
    # Prepend 0.0 at r=0 since ry["r"] = np.arange(1, Nfft+1) * dr (1-indexed -> 0-indexed table!)
    cpr_ry = np.ascontiguousarray(np.concatenate([[0.0], (ry["cp_r"] / ry["r"])[:i_cut]]))
    ck_ry_k1 = float(np.interp(k_mag, ry["k"], ry["ck"]))

    dq = 0.5; n_sh = int(round(qc_max / dq))
    nmax = int(np.ceil((qc_max + k_mag) / k0)) + 1
    g = np.arange(-nmax, nmax + 1, dtype=np.int32)
    gx2, gy2 = np.meshgrid(g, g, indexing="ij")
    m_xy = (gx2 * gx2 + gy2 * gy2) <= (nmax * nmax)
    xy_nx = gx2[m_xy].astype(np.int32); xy_ny = gy2[m_xy].astype(np.int32)

    gx, gy, gz = np.meshgrid(g, g, g, indexing="ij")
    all_n = np.column_stack([gx.ravel(), gy.ravel(), gz.ravel()])
    all_q = np.linalg.norm(all_n, axis=1) * k0
    m0 = (all_q > 1e-9) & (all_q <= qc_max)
    cand_n = all_n[m0]; cand_q = all_q[m0]

    per_k_1d = []
    pair_meta0 = None
    for ik, kv in enumerate(k_vecs):
        kv_arr = np.array(kv, dtype=np.int32)
        p_n = kv_arr[None, :] - cand_n
        p_q = np.linalg.norm(p_n, axis=1) * k0
        # Unclipped complete spherical shells: include ALL partners p = k - q != 0!
        # Interior unordered pairs (q <= qc_max and p <= qc_max): keep q <=_lex p once (adds to BOTH q_sh and p_sh);
        # Boundary pairs (q <= qc_max < p): keep once with p_sh = -1 (adds ONLY to q_sh)!
        in_p = (p_q > 1e-9) & (p_q <= qc_max)
        c1 = cand_n[:, 0] < p_n[:, 0]
        c2 = (cand_n[:, 0] == p_n[:, 0]) & (cand_n[:, 1] < p_n[:, 1])
        c3 = (cand_n[:, 0] == p_n[:, 0]) & (cand_n[:, 1] == p_n[:, 1]) & (cand_n[:, 2] <= p_n[:, 2])
        keep_int = in_p & (c1 | c2 | c3)
        keep_bnd = (p_q > qc_max)
        valid = keep_int | keep_bnd
        qn = cand_n[valid].astype(np.int32); pn = p_n[valid].astype(np.int32)
        assert np.all(pn[:, 0] * pn[:, 0] + pn[:, 1] * pn[:, 1] <= nmax * nmax) and np.all(np.abs(pn[:, 2]) <= nmax)
        qm = cand_q[valid]; pm = p_q[valid]
        sf = np.all(qn == pn, axis=1)
        khat = (kv_arr * k0) / k_mag
        wt = np.where(sf, 0.5, 1.0)
        qpar = ((qn @ khat) * k0) * wt; ppar = ((pn @ khat) * k0) * wt
        qsh = np.clip(np.floor(qm / dq).astype(np.int32), 0, n_sh - 1)
        psh = np.where(pm <= qc_max, np.clip(np.floor(pm / dq).astype(np.int32), 0, n_sh - 1), -1).astype(np.int32)
        per_k_1d.append((qn, pn, qsh, psh, qpar, ppar))
        if ik == 0:
            pair_meta0 = (qm, pm, qsh, psh, qpar, ppar, sf)

    cfgs_2d = build_2d_configs(k_vecs, k0, qc_2d_list) if qc_2d_list else {}

    dq_F = 0.25
    n_qF = int(np.ceil((qc_max + k_mag + 2.0) / dq_F)) + 1
    q_grid = np.sqrt(gx * gx + gy * gy + gz * gz) * k0
    q_shell = np.floor(q_grid / dq_F).astype(np.int32)
    q_valid = (q_grid > 1e-9) & (q_shell < n_qF)
    q_flat_idx = np.where(q_valid.ravel())[0]
    q_flat_sh = q_shell.ravel()[q_flat_idx]
    sh_counts = np.bincount(q_flat_sh, minlength=n_qF).astype(np.float64)

    _G.clear()
    _G.update({
        "L": L, "N": N, "n_exp": n_exp, "dt": dt, "t_lags": t_lags,
        "eq_steps": eq_steps, "n_snaps": n_snaps, "sep_steps": sep_steps,
        "k_vecs": k_vecs, "nmax": nmax, "xy_nx": xy_nx, "xy_ny": xy_ny,
        "per_k_1d": per_k_1d, "n_sh": n_sh, "cfgs_2d": cfgs_2d,
        "cpr_ry": cpr_ry, "dr_oz": ry["dr"],
        "q_flat_idx": q_flat_idx, "q_flat_sh": q_flat_sh, "sh_counts": sh_counts,
    })

    print(f"[{label}] Running {len(seeds)} seeds ({len(seeds)*n_snaps*len(k_vecs)} samples) on {workers} workers...")
    with mp.Pool(workers) as pool:
        results = pool.map(_worker_seed, seeds)
    print(f"[{label}] Finished in {time.time()-t0:.1f}s!")

    def agg(rlist):
        ns = sum(r["ns"] for r in rlist)
        F_k = sum(r["F_k"] for r in rlist) / ns
        K_Om_raw = sum(r["K_Om_raw"] for r in rlist) / ns
        rk_Ab = sum(r["rk_Ab"] for r in rlist) / ns
        Ab_rk = sum(r["Ab_rk"] for r in rlist) / ns
        al_R = rk_Ab[0] / F_k[0]
        K_Om = K_Om_raw - al_R * rk_Ab - al_R * Ab_rk + (al_R ** 2) * F_k

        K_ry_raw = sum(r["K_ry_raw"] for r in rlist) / ns
        rk_Ary = sum(r["rk_Ary"] for r in rlist) / ns
        Ary_rk = sum(r["Ary_rk"] for r in rlist) / ns
        al_ry = rk_Ary[0] / F_k[0]
        K_ry_orth = K_ry_raw - al_ry * rk_Ary - al_ry * Ary_rk + (al_ry ** 2) * F_k
        K_ry_singlet = (al_ry ** 2) * F_k
        # Exact q != 0, k (Pihlajamaa 2023 convention) unorthogonalized operator:
        # B_k^{q!=0,k} = A_k^eff - (k * rho * c_RY(k)) * rho_k  =>  Q_1 B_k === Q_1 A_k^eff!
        q0_amp = k_mag * rho * ck_ry_k1
        al_noz = al_ry - q0_amp
        K_ry_unorth_noz = K_ry_raw - q0_amp * rk_Ary - q0_amp * Ary_rk + (q0_amp ** 2) * F_k
        K_ry_singlet_noz = (al_noz ** 2) * F_k
        K_ry_cross_noz = K_ry_unorth_noz - K_ry_orth - K_ry_singlet_noz

        C1_raw = sum(r["C1_raw"] for r in rlist) / ns
        r_P1 = sum(r["r_Psi1"] for r in rlist) / ns
        P1_r = sum(r["Psi1_r"] for r in rlist) / ns
        b1_raw = sum(r["b1_raw"] for r in rlist) / ns
        beta1 = r_P1[0] / F_k[0]
        C1_orth = np.array([
            C1_raw[il] - np.outer(beta1, r_P1[il]) - np.outer(P1_r[il], beta1) + np.outer(beta1, beta1) * F_k[il]
            for il in range(len(t_lags))
        ])
        G1 = 0.5 * (C1_orth[0] + C1_orth[0].T)
        b1 = b1_raw - beta1 * rk_Ab[0]

        c2_out = {}
        for ck in cfgs_2d:
            Cr = sum(r["acc2"][ck]["C_raw"] for r in rlist) / ns
            rP = sum(r["acc2"][ck]["r_Phi"] for r in rlist) / ns
            Pr = sum(r["acc2"][ck]["Phi_r"] for r in rlist) / ns
            br = sum(r["acc2"][ck]["b_raw"] for r in rlist) / ns
            bt = rP[0] / F_k[0]
            Co = np.array([Cr[il] - np.outer(bt, rP[il]) - np.outer(Pr[il], bt) + np.outer(bt, bt) * F_k[il]
                           for il in range(len(t_lags))])
            c2_out[ck] = {"G": 0.5 * (Co[0] + Co[0].T), "C": Co, "b": br - bt * rk_Ab[0]}

        Fq_sum = sum(r["Fq_sum"] for r in rlist); Fq_cnt = sum(r["Fq_cnt"] for r in rlist)
        Fq = np.where(Fq_cnt[None, :] > 0, Fq_sum / np.maximum(Fq_cnt[None, :], 1.0), 1.0)
        return {
            "ns": ns, "u": float(np.mean([r["u"] for r in rlist])), "z": float(np.mean([r["z"] for r in rlist])),
            "s_bragg": float(np.mean([r["s_bragg"] for r in rlist])),
            "F_k": F_k, "K_Om": K_Om, "K_ry_unorth_inf": K_ry_raw, "K_ry_orth_inf": K_ry_orth,
            "K_ry_singlet_inf": K_ry_singlet, "K_ry_unorth_noz_inf": K_ry_unorth_noz,
            "K_ry_singlet_noz_inf": K_ry_singlet_noz, "K_ry_cross_noz_inf": K_ry_cross_noz,
            "alpha_ry_inf": float(al_ry), "alpha_noz_inf": float(al_noz), "q0_amp_ry": float(q0_amp),
            "G1": G1, "C1": C1_orth, "C1_raw": C1_raw, "beta1": beta1,
            "b1": b1, "c2": c2_out, "Fq": Fq, "Sq": Fq[0],
        }

    full = agg(results); h1 = agg(results[::2]); h2 = agg(results[1::2])
    Sq = full["Sq"]; Fq = full["Fq"]

    def interp_F(q_arr, il):
        idx = np.clip(np.floor(q_arr / dq_F).astype(np.int32), 0, len(Sq) - 1)
        return Fq[il, idx]

    qm, pm, qsh, psh, qpar, ppar, sf = pair_meta0

    # Analyze 1D radial-shell convergence for BOTH dq=0.5 and dq=1.0
    radial_results = {}
    for tag_dq, step_m in [("dq0.5", 1), ("dq1.0", 2)]:
        dq_e = dq * step_m; n_e = n_sh // step_m
        P = np.zeros((n_e, n_sh))
        for j in range(n_e):
            P[j, j * step_m:(j + 1) * step_m] = 1.0
        Gf = P @ full["G1"] @ P.T; bf = P @ full["b1"]
        Cf = np.array([P @ full["C1"][il] @ P.T for il in range(len(t_lags))])
        Cf_raw = np.array([P @ full["C1_raw"][il] @ P.T for il in range(len(t_lags))])
        beta_e = P @ full["beta1"]
        G1h = P @ h1["G1"] @ P.T; b1h = P @ h1["b1"]; C1h = np.array([P @ h1["C1"][il] @ P.T for il in range(len(t_lags))])
        G2h = P @ h2["G1"] @ P.T; b2h = P @ h2["b1"]; C2h = np.array([P @ h2["C1"][il] @ P.T for il in range(len(t_lags))])

        q_c_arr = (np.arange(n_e) + 0.5) * dq_e
        w_ry_all = (rho / N) * np.interp(q_c_arr, ry["k"], ry["ck"])
        w_sim_all = (rho / N) * (1.0 - 1.0 / interp_F(q_c_arr, 0)) / rho

        by_qc = {}
        for qc in qc_1d_list:
            M = int(round(qc / dq_e))
            act = np.diag(Gf[:M, :M]) > 1e-6
            Ga = Gf[:M, :M][np.ix_(act, act)]; ba = bf[:M][act]; Ca = Cf[:, :M, :M][:, act, :][:, :, act]
            Ca_raw = Cf_raw[:, :M, :M][:, act, :][:, :, act]
            ba_beta = beta_e[:M][act]
            G1a = G1h[:M, :M][np.ix_(act, act)]; b1a = b1h[:M][act]; C1a = C1h[:, :M, :M][:, act, :][:, :, act]
            G2a = G2h[:M, :M][np.ix_(act, act)]; b2a = b2h[:M][act]; C2a = C2h[:, :M, :M][:, act, :][:, :, act]

            d_inv = 1.0 / np.sqrt(np.diag(Ga))
            R_corr = (d_inv[:, None] * Ga) * d_inv[None, :]
            ev_c = np.linalg.eigvalsh(R_corr)
            cond_corr = float(ev_c[-1] / max(ev_c[0], 1e-15))
            w_ex = d_inv * np.linalg.solve(R_corr, d_inv * ba)

            d1 = 1.0 / np.sqrt(np.diag(G1a)); w1 = d1 * np.linalg.solve((d1[:, None] * G1a) * d1[None, :], d1 * b1a)
            d2 = 1.0 / np.sqrt(np.diag(G2a)); w2 = d2 * np.linalg.solve((d2[:, None] * G2a) * d2[None, :], d2 * b2a)
            cv0 = float(0.5 * ((2 * w1 @ b2a - w1 @ G2a @ w1) + (2 * w2 @ b1a - w2 @ G1a @ w2)))
            cv_t = [float(0.5 * (w1 @ C2a[il] @ w1 + w2 @ C1a[il] @ w2)) for il in range(len(t_lags))]

            w_ry = w_ry_all[:M][act]; w_sim = w_sim_all[:M][act]
            K_exP = [float(w_ex @ Ca[il] @ w_ex) for il in range(len(t_lags))]
            K_ry = [float(w_ry @ Ca[il] @ w_ry) for il in range(len(t_lags))]
            K_ry_unorth = [float(w_ry @ Ca_raw[il] @ w_ry) for il in range(len(t_lags))]
            K_ry_sing = [float(((w_ry @ ba_beta) ** 2) * full["F_k"][il]) for il in range(len(t_lags))]
            K_sim = [float(w_sim @ Ca[il] @ w_sim) for il in range(len(t_lags))]

            w_ex_full = np.zeros(n_e + 1); w_ex_full[:M][act] = w_ex
            w_ry_full = np.zeros(n_e + 1); w_ry_full[:M] = w_ry_all[:M]
            m_p = (qm <= qc) | (pm <= qc)
            qs_e = qsh[m_p] // step_m
            ps_raw = psh[m_p]
            ps_e = np.where(ps_raw >= 0, ps_raw // step_m, n_e)
            V_ex = qpar[m_p] * w_ex_full[qs_e] + ppar[m_p] * w_ex_full[ps_e]
            V_ry = qpar[m_p] * w_ry_full[qs_e] + ppar[m_p] * w_ry_full[ps_e]
            mult = np.where(sf[m_p], 2.0, 1.0)
            K_exS_dD = [float(np.sum((V_ex ** 2) * N * mult * interp_F(qm[m_p], il) * interp_F(pm[m_p], il))) for il in range(len(t_lags))]
            K_mct = [float(np.sum((V_ry ** 2) * N * mult * interp_F(qm[m_p], il) * interp_F(pm[m_p], il))) for il in range(len(t_lags))]

            by_qc[str(int(qc))] = {
                "qc": float(qc), "M_active": int(np.sum(act)), "cond_corr": cond_corr,
                "K_exact_proj": K_exP, "K_exact_proj_cv0": cv0, "K_exact_proj_cv": cv_t,
                "K_diag_conv_ry": K_ry, "K_diag_conv_sim": K_sim,
                "K_unorth_ry": K_ry_unorth, "K_singlet_ry": K_ry_sing,
                "K_exStat_diagDyn": K_exS_dD, "K_mct_ry": K_mct,
            }
        radial_results[tag_dq] = by_qc

    # Analyze 2D (q_min, q_max)-binned inversion & c^(3) isolation
    bins2d_results = {}
    for ck, meta in cfgs_2d.items():
        G = full["c2"][ck]["G"]; C = full["c2"][ck]["C"]; b = full["c2"][ck]["b"]
        G1h = h1["c2"][ck]["G"]; b1h = h1["c2"][ck]["b"]; C1h = h1["c2"][ck]["C"]
        G2h = h2["c2"][ck]["G"]; b2h = h2["c2"][ck]["b"]; C2h = h2["c2"][ck]["C"]
        Mb = meta["Mb"]
        ev = np.linalg.eigvalsh(G)
        cond_G = float(ev[-1] / max(ev[0], 1e-15))
        w_ex = np.linalg.solve(G, b)
        w1 = np.linalg.solve(G1h, b1h); w2 = np.linalg.solve(G2h, b2h)
        cv0 = float(0.5 * ((2 * w1 @ b2h - w1 @ G2h @ w1) + (2 * w2 @ b1h - w2 @ G1h @ w2)))

        qn, pn, qm2, pm2, qp2, pp2, sf2, bids = meta["per_k"][0]
        mult = np.where(sf2, 2.0, 1.0)
        G_df = np.zeros(Mb); C_df = np.zeros((len(t_lags), Mb)); b_conv = np.zeros(Mb)
        Sq_m = interp_F(qm2, 0); Sp_m = interp_F(pm2, 0)
        cq_m = (1.0 - 1.0 / Sq_m) / rho; cp_m = (1.0 - 1.0 / Sp_m) / rho
        b_conv_pair = rho * (qp2 * cq_m + pp2 * cp_m) * Sq_m * Sp_m
        np.add.at(G_df, bids, N * mult * Sq_m * Sp_m)
        np.add.at(b_conv, bids, b_conv_pair)
        for il in range(len(t_lags)):
            np.add.at(C_df[il], bids, N * mult * interp_F(qm2, il) * interp_F(pm2, il))
        if np.corrcoef(b, b_conv)[0, 1] < 0:
            b_conv = -b_conv
        w_dc3 = b / G_df; w_dcv = b_conv / G_df
        corr_c3 = float(np.corrcoef(w_dc3, w_dcv)[0, 1])

        bins2d_results[ck] = {
            "qc": float(meta["qc"]), "tag": meta["tag"], "Mb": Mb, "n_pairs_per_k": meta["n_pairs"],
            "cond_G": cond_G, "corr_w_c3_conv": corr_c3, "K_exact_proj_cv0": cv0,
            "K_exact_proj": [float(w_ex @ C[il] @ w_ex) for il in range(len(t_lags))],
            "K_diag_c3": [float(w_dc3 @ C[il] @ w_dc3) for il in range(len(t_lags))],
            "K_diag_conv": [float(w_dcv @ C[il] @ w_dcv) for il in range(len(t_lags))],
            "K_exStat_diagDyn": [float(np.sum((w_ex ** 2) * C_df[il])) for il in range(len(t_lags))],
        }

    return {
        "label": label, "n_exp": n_exp, "rho": rho, "N": N, "L": float(L),
        "k_mag": k_mag, "dt": dt, "eq_steps": eq_steps, "n_snaps": n_snaps,
        "sep_steps": sep_steps, "seeds": list(seeds), "n_samples": full["ns"],
        "t_lags": t_lags, "U_per_N": full["u"], "Z": full["z"], "S_Bragg_444": full["s_bragg"],
        "S_k1": float(full["F_k"][0]), "F_k": [float(x) for x in full["F_k"]],
        "ry_alpha": ry["alpha"], "ry_Z": ry["Z_vir"], "ry_S_k1": float(np.interp(k_mag, ry["k"], ry["Sk"])),
        "K_Om_inf": [float(x) for x in full["K_Om"]],
        "K_off_orth_ry_inf": [float(x) for x in full["K_ry_orth_inf"]],
        "K_off_unorth_ry_inf": [float(x) for x in full["K_ry_unorth_inf"]],
        "K_off_singlet_ry_inf": [float(x) for x in full["K_ry_singlet_inf"]],
        "K_off_unorth_noz_ry_inf": [float(x) for x in full["K_ry_unorth_noz_inf"]],
        "K_off_singlet_noz_ry_inf": [float(x) for x in full["K_ry_singlet_noz_inf"]],
        "K_off_cross_noz_ry_inf": [float(x) for x in full["K_ry_cross_noz_inf"]],
        "alpha_ry_inf": full["alpha_ry_inf"],
        "alpha_noz_inf": full["alpha_noz_inf"],
        "q0_amp_ry": full["q0_amp_ry"],
        "radial_1d": radial_results,
        "bins_2d": bins2d_results,
    }


def quick_verify_pure_numpy():
    """Fast pure-NumPy/SciPy live deterministic check (< 5s, no numba needed) for verify.py."""
    N = 64; rho = 0.95; L = (N / rho) ** (1.0 / 3.0); k0 = 2.0 * np.pi / L
    dt = 2e-5; rng = np.random.default_rng(7999)
    # 4x4x4 cubic lattice
    g4 = (np.arange(4) + 0.5) * (L / 4.0)
    gx, gy, gz = np.meshgrid(g4, g4, g4, indexing="ij")
    pos = (np.column_stack([gx.ravel(), gy.ravel(), gz.ravel()]) + (rng.random((N, 3)) - 0.5) * 0.04) % L
    rcut2 = 2.0 ** (1.0 / 3.0); halfL = 0.5 * L
    def forces_np(p):
        dr = p[:, None, :] - p[None, :, :]
        dr -= L * np.round(dr / L)
        r2 = np.sum(dr * dr, axis=2)
        np.fill_diagonal(r2, 10.0)
        m = r2 < rcut2
        inv2 = np.where(m, 1.0 / np.maximum(r2, 1e-6), 0.0)
        inv6 = inv2 ** 3
        f_r = np.where(m, 24.0 * (2.0 * inv6 * inv6 - inv6) * inv2, 0.0)
        return np.sum(f_r[:, :, None] * dr, axis=1)
    sq2 = np.sqrt(2.0 * dt)
    for _ in range(400):
        pos = (pos + forces_np(pos) * dt + sq2 * rng.standard_normal((N, 3))) % L
    # Sample 40 frames x 6 k-directions (|n|^2 = 20 -> k ~ 7.0)
    k_vecs = np.array([(4, 2, 0), (4, -2, 0), (2, 4, 0), (4, 0, 2), (0, 4, 2), (0, 2, 4)], dtype=np.int32)
    kv_phys = k_vecs * k0; k_mag = float(np.linalg.norm(kv_phys[0])); khat = kv_phys / k_mag
    qc = 14.0; dq = 2.0; n_sh = 7; nmax = int(np.ceil((qc + k_mag) / k0)) + 1
    gg = np.arange(-nmax, nmax + 1)
    gx, gy, gz = np.meshgrid(gg, gg, gg, indexing="ij")
    qn_all = np.column_stack([gx.ravel(), gy.ravel(), gz.ravel()])
    qm_all = np.linalg.norm(qn_all, axis=1) * k0
    m0 = (qm_all > 1e-9) & (qm_all <= qc)
    qn0 = qn_all[m0]; qm0 = qm_all[m0]
    G_acc = np.zeros((n_sh, n_sh)); b_acc = np.zeros(n_sh); rP = np.zeros(n_sh)
    Fk = 0.0; KOm = 0.0; rkAb = 0.0; ns = 0
    for _ in range(40):
        for _ in range(25):
            pos = (pos + forces_np(pos) * dt + sq2 * rng.standard_normal((N, 3))) % L
        fb = forces_np(pos)
        for ik in range(len(k_vecs)):
            kv = k_vecs[ik]; kh = khat[ik]
            pn = kv[None, :] - qn0; pm = np.linalg.norm(pn, axis=1) * k0
            in_p = (pm > 1e-9) & (pm <= qc)
            c1 = qn0[:, 0] < pn[:, 0]
            c2 = (qn0[:, 0] == pn[:, 0]) & (qn0[:, 1] < pn[:, 1])
            c3 = (qn0[:, 0] == pn[:, 0]) & (qn0[:, 1] == pn[:, 1]) & (qn0[:, 2] <= pn[:, 2])
            ok = (in_p & (c1 | c2 | c3)) | (pm > qc)
            q_u = qn0[ok]; p_u = pn[ok]
            sf = np.all(q_u == p_u, axis=1)
            wt = np.where(sf, 0.5, 1.0)
            rho_q = np.sum(np.exp(1j * ((q_u * k0) @ pos.T)), axis=1)
            rho_p = np.sum(np.exp(1j * ((p_u * k0) @ pos.T)), axis=1)
            prod = rho_q * rho_p
            qsh = np.clip(np.floor(qm0[ok] / dq).astype(int), 0, n_sh - 1)
            pm_ok = pm[ok]
            in_ok = pm_ok <= qc
            psh = np.clip(np.floor(pm_ok[in_ok] / dq).astype(int), 0, n_sh - 1)
            psi = np.zeros(n_sh, dtype=np.complex128)
            np.add.at(psi, qsh, ((q_u @ kh) * k0 * wt) * prod)
            np.add.at(psi, psh, ((p_u[in_ok] @ kh) * k0 * wt[in_ok]) * prod[in_ok])
            ph_k = np.exp(1j * (pos @ kv_phys[ik]))
            rk = np.sum(ph_k)
            Ab = 1j * np.sum((fb @ kh) * ph_k)
            Fk += float(np.real(np.conj(rk) * rk)) / N
            KOm += float(np.real(np.conj(Ab) * Ab)) / N
            rkAb += float(np.real(np.conj(rk) * Ab)) / N
            G_acc += np.real(np.outer(np.conj(psi), psi)) / N
            rP += np.real(np.conj(rk) * psi) / N
            b_acc += np.real(np.conj(psi) * Ab) / N
            ns += 1
    Fk /= ns; KOm /= ns; rkAb /= ns; G_acc /= ns; rP /= ns; b_acc /= ns
    al = rkAb / Fk; K_Om_0 = KOm - al * al * Fk
    bt = rP / Fk; G_o = G_acc - np.outer(bt, bt) * Fk; b_o = b_acc - bt * rkAb
    act = np.diag(G_o) > 1e-6
    Ga = G_o[np.ix_(act, act)]; ba = b_o[act]
    w_ex = np.linalg.solve(Ga, ba)
    K_proj_0 = float(w_ex @ Ga @ w_ex)
    return {"K_Om_0": float(K_Om_0), "K_proj_0": K_proj_0, "frac": K_proj_0 / K_Om_0}


def main():
    ap = argparse.ArgumentParser(description="Pillar D direct 3D (S^(4))^-1 inversion & q_c-convergence.")
    ap.add_argument("--out", default="data/pillar_d_s4.json")
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--only", choices=["all", "wca6", "wca18"], default="all")
    ap.add_argument("--quick-verify", action="store_true")
    args = ap.parse_args()

    if args.quick_verify:
        t0 = time.time()
        res = quick_verify_pure_numpy()
        print(f"Quick pure-NumPy S^(4) check ({time.time()-t0:.2f}s): K_Om(0)={res['K_Om_0']:.2f}, "
              f"K_proj(0, qc=14)={res['K_proj_0']:.2f} ({100*res['frac']:.1f}% <= 100%)")
        assert 0.0 < res["K_proj_0"] <= res["K_Om_0"] + 1e-8
        return

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    # Warmup JIT before fork
    if HAS_NUMBA:
        _p = np.random.default_rng(0).random((32, 3)) * 4.0
        bd_wca_3d(_p, 4.0, 6, 2e-5, 2, np.zeros((2, 32, 3)))
        eff_forces_3d_tab(_p, 4.0, np.ones(10), 0.1, 0.9)
        rho_grid_fast(_p, 4.0, 3, np.array([0], np.int32), np.array([0], np.int32))
        accum_1d_shells(np.zeros((7, 7, 7), np.complex128), np.array([1, 0, 0], np.int32),
                        np.array([[0, 0, 0]], np.int32), np.array([[1, 0, 0]], np.int32),
                        np.array([0], np.int32), np.array([0], np.int32), np.array([1.0]), np.array([1.0]), 2, 3)
        accum_2d_bins(np.zeros((7, 7, 7), np.complex128), np.array([1, 0, 0], np.int32),
                      np.array([[0, 0, 0]], np.int32), np.array([[1, 0, 0]], np.int32), np.array([0], np.int32), 1, 3)

    t_lags = [0.0, 0.001, 0.003, 0.010, 0.025]
    qc_1d_wca6 = [10, 14, 18, 24, 32, 42, 52, 64]
    qc_1d_wca18 = [10, 14, 18, 24, 32, 42, 52, 64, 80, 96]
    qc_2d = [10.0, 14.0, 18.0, 24.0, 32.0]

    payload = {"meta": {"generator": "pillar_d_s4_inversion_c3.py", "has_numba": HAS_NUMBA}}
    if args.only != "all" and os.path.exists(args.out):
        with open(args.out) as f:
            payload = json.load(f)

    # 1. 3D WCA-6 (Pihlajamaa 2023 benchmark: rho=0.95, T=1.0, N=256)
    if args.only in ("all", "wca6"):
        payload["wca6"] = run_system(
            label="3D WCA-6 (rho=0.95, T=1.0, Pihlajamaa 2023 benchmark)",
            n_exp=6, rho=0.95, N=256, seeds=range(7100, 7140),
            dt=2e-5, eq_steps=25000, n_snaps=15, sep_steps=3000, t_lags=t_lags,
            qc_max=64.0, qc_1d_list=qc_1d_wca6, qc_2d_list=qc_2d, workers=args.workers,
        )

    # 2. 3D WCA-18 (phi_eff=0.4754, N=256, Barker-Henderson diameter; pushed to q_c = 96!)
    if args.only in ("all", "wca18"):
        rcut18 = 2.0 ** (1.0 / 18.0)
        sig_bh18, _ = integrate.quad(lambda r: 1.0 - np.exp(-min(4.0 * (r ** (-36) - r ** (-18)) + 1.0, 500.0)), 0.0, rcut18)
        rho18 = 0.4754 / ((np.pi / 6.0) * (sig_bh18 ** 3))
        payload["wca18"] = run_system(
            label="3D WCA-18 (phi_eff=0.4754, T=1.0, steep core)",
            n_exp=18, rho=float(rho18), N=256, seeds=range(7200, 7220),
            dt=5e-6, eq_steps=100000, n_snaps=12, sep_steps=6000, t_lags=t_lags,
            qc_max=96.0, qc_1d_list=qc_1d_wca18, qc_2d_list=[14.0, 18.0], workers=args.workers,
        )

    with open(args.out, "w") as f:
        json.dump(payload, f, indent=2)
    print(f"\nSaved complete Pillar D raw dataset to {args.out}!")


if __name__ == "__main__":
    main()
