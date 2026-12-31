#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-008697 (PC-8697):
  "Exchange statistics of mobile liquid droplets in a gated Wigner crystal"

Uses Python 3 stdlib, numpy, and scipy ONLY (no external packages, no network access,
threads/workers capped <= 16). Reproduces all benchmarks, tables, exact diagonalizations,
theorems, and phase boundaries reported in SOLUTION.md from scratch and asserts all
quantitative claims.
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import time
from itertools import combinations
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.special import erfc, erfcx, roots_legendre, jn_zeros
from scipy.integrate import quad
from scipy.optimize import minimize, brentq, linear_sum_assignment
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial import Voronoi
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh


# =============================================================================
# CORE 1: Exact 2D Single-Gate Ewald Engine V_d(r) = 1/r - 1/sqrt(r^2 + 4 d^2)
# =============================================================================

def erfc_exp_pair(G, eta, rd):
    if np.isinf(rd):
        return np.zeros_like(G, dtype=float)
    a = G / (2.0 * eta)
    b = 2.0 * eta * rd
    ab2 = 2.0 * G * rd
    a2b2 = a * a + b * b
    term1 = np.exp(-a2b2) * erfcx(a + b)
    diff = a - b
    term2 = np.where(
        diff >= 0.0,
        np.exp(-a2b2) * erfcx(np.maximum(diff, 0.0)),
        2.0 * np.exp(-ab2) - np.exp(-a2b2) * erfcx(np.maximum(-diff, 0.0)),
    )
    return term1 + term2


def vtilde_lr(G, eta, rd):
    val = (2.0 * np.pi / G) * erfc(G / (2.0 * eta))
    if not np.isinf(rd):
        val = val - (np.pi / G) * erfc_exp_pair(G, eta, rd)
    return val


def v_sr_and_derivs(r2, eta, rd):
    c_pi = 2.0 * eta / np.sqrt(np.pi)
    eta2 = eta * eta

    def _f_w1_w2(s2):
        s = np.sqrt(s2)
        inv_s = 1.0 / s
        inv_s2 = inv_s * inv_s
        inv_s3 = inv_s2 * inv_s
        erfc_es = erfc(eta * s)
        exp_es = np.exp(-eta2 * s2)
        f = erfc_es * inv_s
        w1 = -(erfc_es * inv_s3 + c_pi * exp_es * inv_s2)
        w2 = 3.0 * erfc_es * inv_s3 * inv_s2 + c_pi * exp_es * inv_s2 * (3.0 * inv_s2 + 2.0 * eta2)
        return f, w1, w2

    f, w1, w2 = _f_w1_w2(r2)
    if not np.isinf(rd):
        fs, w1s, w2s = _f_w1_w2(r2 + 4.0 * rd * rd)
        f, w1, w2 = f - fs, w1 - w1s, w2 - w2s
    return f, w1, w2


class SingleGateEwald2D:
    def __init__(self, L, rd=np.inf, eta=None, r_cut_factor=5.8, g_cut_factor=5.8):
        self.L = np.array(L, dtype=float)
        self.area = abs(np.linalg.det(self.L))
        self.L_inv = np.linalg.inv(self.L)
        self.B = 2.0 * np.pi * self.L_inv.T
        self.rd = float(rd)
        self.eta = float(np.sqrt(np.pi / self.area) * 2.5) if eta is None else float(eta)

        r_cut = r_cut_factor / self.eta
        b_norms = np.linalg.norm(self.B, axis=1) / (2.0 * np.pi)
        l_norms = np.linalg.norm(self.L, axis=1)
        box_half = 0.5 * (l_norms[0] + l_norms[1])
        nmax_r = np.ceil((r_cut + box_half) * b_norms).astype(int) + 1
        nn1, nn2 = np.meshgrid(np.arange(-nmax_r[0], nmax_r[0] + 1),
                               np.arange(-nmax_r[1], nmax_r[1] + 1), indexing="ij")
        R_all = nn1.ravel()[:, None] * self.L[0] + nn2.ravel()[:, None] * self.L[1]
        R_norms = np.linalg.norm(R_all, axis=1)
        self.R_vecs = R_all[R_norms <= (r_cut + box_half)]
        self.R_nonzero = self.R_vecs[np.linalg.norm(self.R_vecs, axis=1) > 1e-12]
        self.r_cut2 = r_cut * r_cut

        g_cut = 2.0 * self.eta * g_cut_factor
        mmax_g = np.ceil(g_cut * l_norms / (2.0 * np.pi)).astype(int) + 1
        mm1, mm2 = np.meshgrid(np.arange(-mmax_g[0], mmax_g[0] + 1),
                               np.arange(-mmax_g[1], mmax_g[1] + 1), indexing="ij")
        m1f, m2f = mm1.ravel(), mm2.ravel()
        half = (m1f > 0) | ((m1f == 0) & (m2f > 0))
        G_all = m1f[half, None] * self.B[0] + m2f[half, None] * self.B[1]
        G_norms = np.linalg.norm(G_all, axis=1)
        mask_g = G_norms <= g_cut
        self.G_vecs = G_all[mask_g]
        self.G_norms = G_norms[mask_g]
        self.VG_half = (1.0 / self.area) * vtilde_lr(self.G_norms, self.eta, self.rd)

        R_nz2 = np.sum(self.R_nonzero ** 2, axis=1)
        m_self = R_nz2 <= self.r_cut2
        self.u_self_sr = 0.5 * float(np.sum(v_sr_and_derivs(R_nz2[m_self], self.eta, self.rd)[0])) if np.any(m_self) else 0.0

        if np.isinf(self.rd):
            self.g0_coeff = -np.sqrt(np.pi) / (self.eta * self.area)
            self.self_const = -self.eta / np.sqrt(np.pi)
        else:
            x = 2.0 * self.eta * self.rd
            v_lr0_minus_cap = -4.0 * np.pi * self.rd * erfc(x) - (2.0 * np.sqrt(np.pi) / self.eta) * (1.0 - np.exp(-x * x))
            self.g0_coeff = 0.5 * v_lr0_minus_cap / self.area
            self.self_const = -self.eta / np.sqrt(np.pi) - erfc(x) / (4.0 * self.rd)

    def energy_and_grad(self, pos, compute_grad=True):
        N = pos.shape[0]
        frac = pos @ self.L_inv
        df = frac[:, None, :] - frac[None, :, :]
        df -= np.rint(df)
        iu, ju = np.triu_indices(N, k=1)
        dr0 = df[iu, ju] @ self.L

        u_sr = 0.0
        grad = np.zeros((N, 2), dtype=float) if compute_grad else None
        for R in self.R_vecs:
            d = dr0 + R
            r2 = d[:, 0] ** 2 + d[:, 1] ** 2
            mask = r2 < self.r_cut2
            if not np.any(mask):
                continue
            f, w1, _ = v_sr_and_derivs(r2[mask], self.eta, self.rd)
            u_sr += float(np.sum(f))
            if compute_grad:
                force = w1[:, None] * d[mask]
                np.add.at(grad, iu[mask], force)
                np.add.at(grad, ju[mask], -force)

        phase = pos @ self.G_vecs.T
        cos_p, sin_p = np.cos(phase), np.sin(phase)
        C, S = np.sum(cos_p, axis=0), np.sum(sin_p, axis=0)
        u_lr = float(np.sum(self.VG_half * (C * C + S * S)))
        if compute_grad:
            wC, wS = (2.0 * self.VG_half) * C, (2.0 * self.VG_half) * S
            grad += (-sin_p * wC[None, :] + cos_p * wS[None, :]) @ self.G_vecs

        u_tot = u_sr + u_lr + N * (self.u_self_sr + self.self_const) + (N * N) * self.g0_coeff
        return (u_tot, grad) if compute_grad else u_tot

    def hessian(self, pos):
        N = pos.shape[0]
        H = np.zeros((2 * N, 2 * N), dtype=float)
        frac = pos @ self.L_inv
        df = frac[:, None, :] - frac[None, :, :]
        df -= np.rint(df)
        iu, ju = np.triu_indices(N, k=1)
        dr0 = df[iu, ju] @ self.L

        Kxx = np.zeros(len(iu)); Kxy = np.zeros(len(iu)); Kyy = np.zeros(len(iu))
        for R in self.R_vecs:
            d = dr0 + R
            r2 = d[:, 0] ** 2 + d[:, 1] ** 2
            mask = r2 < self.r_cut2
            if not np.any(mask):
                continue
            _, w1, w2 = v_sr_and_derivs(r2[mask], self.eta, self.rd)
            dx, dy = d[mask, 0], d[mask, 1]
            Kxx[mask] += w1 + w2 * dx * dx
            Kxy[mask] += w2 * dx * dy
            Kyy[mask] += w1 + w2 * dy * dy

        ix, iy, jx, jy = 2 * iu, 2 * iu + 1, 2 * ju, 2 * ju + 1
        np.add.at(H, (ix, ix), Kxx); np.add.at(H, (ix, iy), Kxy)
        np.add.at(H, (iy, ix), Kxy); np.add.at(H, (iy, iy), Kyy)
        np.add.at(H, (jx, jx), Kxx); np.add.at(H, (jx, jy), Kxy)
        np.add.at(H, (jy, jx), Kxy); np.add.at(H, (jy, jy), Kyy)
        H[ix, jx] -= Kxx; H[ix, jy] -= Kxy; H[iy, jx] -= Kxy; H[iy, jy] -= Kyy
        H[jx, ix] -= Kxx; H[jx, iy] -= Kxy; H[jy, ix] -= Kxy; H[jy, iy] -= Kyy

        phase = pos @ self.G_vecs.T
        cos_p, sin_p = np.cos(phase), np.sin(phase)
        C, S = np.sum(cos_p, axis=0), np.sum(sin_p, axis=0)
        Gx, Gy = self.G_vecs[:, 0], self.G_vecs[:, 1]
        w = 2.0 * self.VG_half
        wGx2, wGxy, wGy2 = w * Gx * Gx, w * Gx * Gy, w * Gy * Gy
        Hxx_lr = (cos_p * wGx2[None, :]) @ cos_p.T + (sin_p * wGx2[None, :]) @ sin_p.T
        Hxy_lr = (cos_p * wGxy[None, :]) @ cos_p.T + (sin_p * wGxy[None, :]) @ sin_p.T
        Hyy_lr = (cos_p * wGy2[None, :]) @ cos_p.T + (sin_p * wGy2[None, :]) @ sin_p.T
        idx = np.arange(N)
        Hxx_lr[idx, idx] -= cos_p @ (wGx2 * C) + sin_p @ (wGx2 * S)
        Hxy_lr[idx, idx] -= cos_p @ (wGxy * C) + sin_p @ (wGxy * S)
        Hyy_lr[idx, idx] -= cos_p @ (wGy2 * C) + sin_p @ (wGy2 * S)
        H[0::2, 0::2] += Hxx_lr; H[0::2, 1::2] += Hxy_lr
        H[1::2, 0::2] += Hxy_lr; H[1::2, 1::2] += Hyy_lr
        return 0.5 * (H + H.T)


def make_triangular_supercell(nx, ny, q=0):
    N_sites = nx * ny
    N_e = N_sites + q
    a = np.sqrt((2.0 * np.pi / np.sqrt(3.0)) * (N_e / N_sites))
    a1 = np.array([a, 0.0])
    a2 = np.array([0.5 * a, 0.5 * np.sqrt(3.0) * a])
    L = np.vstack([nx * a1, ny * a2])
    ii, jj = np.meshgrid(np.arange(nx), np.arange(ny), indexing="ij")
    sites = ii.ravel()[:, None] * a1 + jj.ravel()[:, None] * a2
    return L, sites, a, a1, a2


def min_image_diff(p1, p2, L, L_inv):
    """Exact 2D Wigner-Seitz minimum-image displacement (handles oblique 60-deg cells)."""
    df = (p1 - p2) @ L_inv
    df -= np.rint(df)
    best = df @ L
    best_r2 = np.sum(best * best, axis=-1)
    for wi in (-1, 0, 1):
        for wj in (-1, 0, 1):
            if wi == 0 and wj == 0:
                continue
            cand = (df + np.array([wi, wj], dtype=float)) @ L
            r2 = np.sum(cand * cand, axis=-1)
            better = r2 < best_r2
            if np.any(better):
                best = np.where(better[..., None], cand, best)
                best_r2 = np.where(better, r2, best_r2)
    return best


# =============================================================================
# MODULE 1: Ewald Benchmarks, Shear Modulus, Einstein Anharmonicity & Lindemann
# =============================================================================

def compute_shear_modulus(rd, n=6):
    L0, s0, _, _, _ = make_triangular_supercell(n, n, q=0)
    N = n * n

    def e_per(eps):
        F = np.array([[np.exp(eps), 0.0], [0.0, np.exp(-eps)]])
        ew = SingleGateEwald2D(L0 @ F.T, rd=rd, r_cut_factor=6.0, g_cut_factor=6.0)
        return ew.energy_and_grad(s0 @ F.T, compute_grad=False) / N

    h = 1e-4
    d2e = (e_per(h) + e_per(-h) - 2.0 * e_per(0.0)) / (h * h)
    mu_norm = 0.25 * np.sqrt(np.pi) * d2e
    ksh_rs = 2.0 * mu_norm / np.sqrt(np.pi)
    return float(rd), float(mu_norm), float(ksh_rs)


def compute_einstein_anharm(rd, n=8):
    """Exact local-mode O(r_s^-2) quartic anharmonic coefficient c2_Ein = V^(4)/(12 V^(2))."""
    L, sites, _, _, _ = make_triangular_supercell(n, n, q=0)
    ew = SingleGateEwald2D(L, rd=rd, r_cut_factor=5.8, g_cut_factor=5.8)
    h = 5e-3
    H0 = ew.hessian(sites)[0, 0]
    p_p = sites.copy(); p_p[0, 0] += h
    p_m = sites.copy(); p_m[0, 0] -= h
    v4 = (ew.hessian(p_p)[0, 0] + ew.hessian(p_m)[0, 0] - 2.0 * H0) / (h * h)
    return float(H0), float(v4), float(v4 / (12.0 * H0))


def bz_phonons_and_lindemann(rd, nk=36):
    a = np.sqrt(2.0 * np.pi / np.sqrt(3.0))
    a1 = np.array([a, 0.0]); a2 = np.array([0.5 * a, 0.5 * np.sqrt(3.0) * a])
    L1 = np.vstack([a1, a2]); area1 = np.pi
    B1 = 2.0 * np.pi * np.linalg.inv(L1).T
    eta = 0.8; r_cut = 6.5 / eta; g_cut = 2.0 * eta * 6.5
    m = int(np.ceil(r_cut / (a * np.sqrt(3.0) / 2.0))) + 2
    i1, i2 = np.meshgrid(np.arange(-m, m + 1), np.arange(-m, m + 1), indexing="ij")
    R = i1.ravel()[:, None] * a1 + i2.ravel()[:, None] * a2
    R2 = np.sum(R ** 2, axis=1)
    mask = (R2 > 1e-12) & (R2 < r_cut ** 2)
    R, R2 = R[mask], R2[mask]
    f_sr, w1_sr, w2_sr = v_sr_and_derivs(R2, eta, rd)
    Ksr_xx = w1_sr + w2_sr * R[:, 0] ** 2
    Ksr_xy = w2_sr * R[:, 0] * R[:, 1]
    Ksr_yy = w1_sr + w2_sr * R[:, 1] ** 2

    mg = int(np.ceil(g_cut / np.linalg.norm(B1[0]))) + 2
    j1, j2 = np.meshgrid(np.arange(-mg, mg + 1), np.arange(-mg, mg + 1), indexing="ij")
    G = j1.ravel()[:, None] * B1[0] + j2.ravel()[:, None] * B1[1]
    G = G[np.linalg.norm(G, axis=1) < g_cut + 2.0 * np.linalg.norm(B1[0])]
    G_nz = G[np.linalg.norm(G, axis=1) > 1e-12]
    v_lr_G = vtilde_lr(np.linalg.norm(G_nz, axis=1), eta, rd) / area1

    if np.isinf(rd):
        g0_t = -np.sqrt(np.pi) / (eta * area1); self_t = -eta / np.sqrt(np.pi)
    else:
        x = 2.0 * eta * rd
        g0_t = 0.5 * (-4.0 * np.pi * rd * erfc(x) - (2.0 * np.sqrt(np.pi) / eta) * (1.0 - np.exp(-x * x))) / area1
        self_t = -eta / np.sqrt(np.pi) - erfc(x) / (4.0 * rd)
    e_cl = float(0.5 * np.sum(f_sr) + 0.5 * np.sum(v_lr_G) + self_t + g0_t)

    Klr0_xx = np.sum(v_lr_G * G_nz[:, 0] ** 2)
    Klr0_xy = np.sum(v_lr_G * G_nz[:, 0] * G_nz[:, 1])
    Klr0_yy = np.sum(v_lr_G * G_nz[:, 1] ** 2)

    ff1, ff2 = np.meshgrid(np.arange(nk) / nk, np.arange(nk) / nk, indexing="ij")
    q_vecs = (ff1.ravel()[:, None] * B1[0] + ff2.ravel()[:, None] * B1[1])[1:]
    omc = 1.0 - np.cos(q_vecs @ R.T)
    Dxx = omc @ Ksr_xx; Dxy = omc @ Ksr_xy; Dyy = omc @ Ksr_yy
    for gv in G:
        qg = q_vecs + gv[None, :]
        qgn = np.linalg.norm(qg, axis=1)
        mq = qgn < g_cut
        if not np.any(mq):
            continue
        vlr = vtilde_lr(qgn[mq], eta, rd) / area1
        Dxx[mq] += vlr * qg[mq, 0] ** 2
        Dxy[mq] += vlr * qg[mq, 0] * qg[mq, 1]
        Dyy[mq] += vlr * qg[mq, 1] ** 2
    Dxx -= Klr0_xx; Dxy -= Klr0_xy; Dyy -= Klr0_yy
    tr = Dxx + Dyy; df = np.sqrt((Dxx - Dyy) ** 2 + 4.0 * Dxy ** 2)
    w1 = np.sqrt(np.maximum(0.5 * (tr - df), 1e-18))
    w2 = np.sqrt(np.maximum(0.5 * (tr + df), 1e-18))
    ezp = float(0.5 * np.sum(w1 + w2) / (nk * nk))
    ups = float((1.0 / (2.0 * a * a)) * np.sum(1.0 / w1 + 1.0 / w2) / (nk * nk))
    return e_cl, ezp, ups


def run_module_1():
    print("\n" + "=" * 78)
    print("MODULE 1: Single-Gate Ewald, Shear Modulus, Anharmonic Scaling & Lindemann Dome")
    print("=" * 78)
    # 1a. Ewald eta-invariance & finite-difference gradient/Hessian test
    L, sites, a, _, _ = make_triangular_supercell(6, 6, q=0)
    rng = np.random.default_rng(7)
    pos = sites + 0.05 * a * rng.standard_normal(sites.shape)
    ew_a = SingleGateEwald2D(L, rd=0.6, eta=0.35, r_cut_factor=6.0, g_cut_factor=6.0)
    ew_b = SingleGateEwald2D(L, rd=0.6, eta=0.55, r_cut_factor=6.0, g_cut_factor=6.0)
    ea, ga = ew_a.energy_and_grad(pos); eb, gb = ew_b.energy_and_grad(pos)
    Ha, Hb = ew_a.hessian(pos), ew_b.hessian(pos)
    err_e = abs(ea - eb); err_g = np.max(np.abs(ga - gb)); err_h = np.max(np.abs(Ha - Hb))
    eps = 1e-6
    p_p = pos.copy(); p_p[0, 0] += eps
    p_m = pos.copy(); p_m[0, 0] -= eps
    ep, gp = ew_a.energy_and_grad(p_p); em, gm = ew_a.energy_and_grad(p_m)
    err_fd_g = abs((ep - em) / (2 * eps) - ga[0, 0])
    err_fd_h = np.max(np.abs((gp - gm).ravel() / (2 * eps) - Ha[0, :]))
    print(f"Ewald eta-invariance (rd=0.6): dE={err_e:.2e}, dG={err_g:.2e}, dH={err_h:.2e}; FD: dG={err_fd_g:.2e}, dH={err_fd_h:.2e}")
    assert err_e < 1e-13 and err_g < 1e-13 and err_h < 1e-13
    assert err_fd_g < 1e-9 and err_fd_h < 1e-9

    # 1b. Bonsall-Maradudin & Valenti et al. (2025) Lindemann dome
    c0, c32, ups_inf = bz_phonons_and_lindemann(np.inf, nk=48)
    gamma_c = np.sqrt(ups_inf / np.sqrt(30.1))
    print(f"Bonsall-Maradudin (d=inf): C0={c0:.9f} (ref -1.106102587), C3/2={c32:.6f} (ref 0.8137), gamma_c(30.1)={gamma_c:.5f}")
    assert abs(c0 - (-1.106102587)) < 1e-8
    assert abs(c32 - 0.813643) < 2e-4

    rds_dome = np.concatenate([np.geomspace(0.08, 0.35, 16), np.linspace(0.38, 1.5, 24), np.geomspace(1.7, 15.0, 12)])
    dome = []
    for rd in rds_dome:
        _, _, ups = bz_phonons_and_lindemann(rd, nk=48)
        rs_m = (ups / (gamma_c ** 2)) ** 2
        dome.append((float(rd), float(rs_m), float(rd * rs_m)))
    assert all(x[1] >= 30.1 - 1e-9 for x in dome), "Screening must monotonically soften phonons (r_hi >= 30.1)"
    d_vals = [x[2] for x in dome]
    i_tip = int(np.argmin(d_vals))
    rd_tip, rs_tip, d_tip = dome[i_tip]
    print(f"Single-gate harmonic Lindemann dome tip (nk=48): d_c = {d_tip:.2f} a_B at r_s = {rs_tip:.2f}, r_d = {rd_tip:.3f} (Valenti 2025 ref: 27.4 a_B)")
    assert 26.8 < d_tip < 28.0 and 45.0 < rs_tip < 50.0

    # 1c. Exact single-gate shear modulus, Lame-Love ratio & Einstein O(r_s^-2) anharmonic scaling
    rds_mu = [np.inf, 2.0, 1.0, 0.6, 0.4, 0.25, 0.15]
    mu_table = {}
    c2_ein_ref = None
    print(f"{'r_d':>5} | {'mu/n^(3/2)':>10} | {'K_sh*R^2/rs':>11} | {'K_eff*R^2/rs':>12} | {'R_quant(40)':>11} | {'c2_Ein/inf':>10}")
    for rd in rds_mu:
        _, mu_n, ksh = compute_shear_modulus(rd, n=6)
        _, _, c2e = compute_einstein_anharm(rd, n=8)
        if c2_ein_ref is None:
            c2_ein_ref = c2e
        kel = 4.0 * rd if np.isfinite(rd) else np.inf
        keff = (ksh * kel) / (ksh + kel) if np.isfinite(kel) else ksh
        rk = "inf" if np.isinf(rd) else f"{rd}"
        mu_table[rk] = {"mu_norm": mu_n, "Ksh_R2_rs": ksh, "Keff_R2_rs": keff,
                        "R_quant_40": keff * 40.0, "c2_ein_ratio": c2e / c2_ein_ref}
        print(f"{rk:>5} | {mu_n:10.6f} | {ksh:11.5f} | {keff:12.5f} | {keff * 40.0:11.2f} | {c2e / c2_ein_ref:10.3f}")
    assert abs(mu_table["inf"]["mu_norm"] - 0.245064) < 5e-5
    assert mu_table["inf"]["mu_norm"] / mu_table["0.15"]["mu_norm"] > 10.5
    assert mu_table["0.15"]["R_quant_40"] < 1.05
    assert mu_table["0.15"]["c2_ein_ratio"] > 3.5, "Dipolar O(rs^-2) anharmonicity must grow relative to Coulomb"
    return {"dome": dome, "d_tip": d_tip, "rs_tip": rs_tip, "mu_table": mu_table}


# =============================================================================
# MODULE 2: Exact Single-Gate Microscopic Defects (q = -1, +1, +2, +3, +4)
# =============================================================================

def _eg_flat(ew):
    def fn(x):
        e, g = ew.energy_and_grad(x.reshape(-1, 2))
        return e, g.ravel()
    return fn


def _relax_and_hess(ew, pos0, a):
    eg = _eg_flat(ew)
    res = minimize(eg, pos0.ravel(), jac=True, method="L-BFGS-B",
                   options={"ftol": 1e-15, "gtol": 1e-10, "maxiter": 3000})
    pos = res.x.reshape(-1, 2)
    for it in range(3):
        H = ew.hessian(pos)
        ev, vec = np.linalg.eigh(H)
        ti = np.argsort(np.abs(ev))[:2]
        vib = np.delete(ev, ti)
        if np.min(vib) < -1e-6:
            mask = np.ones(len(ev), dtype=bool); mask[ti] = False
            idx_min = np.where(mask)[0][np.argmin(ev[mask])]
            pos = pos + 0.08 * a * vec[:, idx_min].reshape(-1, 2)
            res = minimize(eg, pos.ravel(), jac=True, method="L-BFGS-B",
                           options={"ftol": 1e-15, "gtol": 1e-10, "maxiter": 3000})
            pos = res.x.reshape(-1, 2)
            if it == 2:
                ev = np.linalg.eigvalsh(ew.hessian(pos))
                vib = np.delete(ev, np.argsort(np.abs(ev))[:2])
        else:
            break
    return pos, float(res.fun), vib


def _dipole_voronoi_geom(pos2, L2, L2_inv, a):
    N2 = len(pos2)
    tiles = [pos2 + ti * L2[0] + tj * L2[1] for ti in (-1, 0, 1) for tj in (-1, 0, 1)]
    vor = Voronoi(np.vstack(tiles))
    idx5 = [k - 4 * N2 for k in range(4 * N2, 5 * N2) if len(vor.regions[vor.point_region[k]]) == 5]
    idx7 = [k - 4 * N2 for k in range(4 * N2, 5 * N2) if len(vor.regions[vor.point_region[k]]) == 7]
    if len(idx5) != 2 or len(idx7) != 2:
        return len(idx5), len(idx7), np.nan, np.nan, np.nan
    d55 = float(np.linalg.norm(min_image_diff(pos2[idx5[1]:idx5[1]+1], pos2[idx5[0]:idx5[0]+1], L2, L2_inv)[0]) / a)
    d77 = float(np.linalg.norm(min_image_diff(pos2[idx7[1]:idx7[1]+1], pos2[idx7[0]:idx7[0]+1], L2, L2_inv)[0]) / a)
    d00 = np.linalg.norm(min_image_diff(pos2[idx7[0]:idx7[0]+1], pos2[idx5[0]:idx5[0]+1], L2, L2_inv)[0])
    d01 = np.linalg.norm(min_image_diff(pos2[idx7[1]:idx7[1]+1], pos2[idx5[0]:idx5[0]+1], L2, L2_inv)[0])
    pA = (idx5[0], idx7[0]) if d00 < d01 else (idx5[0], idx7[1])
    pB = (idx5[1], idx7[1]) if d00 < d01 else (idx5[1], idx7[0])
    vA = min_image_diff(pos2[pA[1]:pA[1]+1], pos2[pA[0]:pA[0]+1], L2, L2_inv)[0]
    vB = min_image_diff(pos2[pB[1]:pB[1]+1], pos2[pB[0]:pB[0]+1], L2, L2_inv)[0]
    cA = pos2[pA[0]] + 0.5 * vA; cB = pos2[pB[0]] + 0.5 * vB
    sep = min_image_diff(cB[None, :], cA[None, :], L2, L2_inv)[0]
    b_glide = np.array([-vA[1], vA[0]])
    # Shear angle theta from the climb axis (0 deg = symmetric stacked dipole; 45 deg = ideal continuum shear)
    cos_gl = abs(np.dot(sep, b_glide)) / (np.linalg.norm(sep) * np.linalg.norm(b_glide))
    theta_shear = float(90.0 - np.degrees(np.arccos(np.clip(cos_gl, 0.0, 1.0))))
    return 2, 2, d55, d77, theta_shear


def _fss_defect_worker(args):
    rd, n = args
    N0 = n * n
    L0, s0, _, _, _ = make_triangular_supercell(n, n, q=0)
    ew0 = SingleGateEwald2D(L0, rd=rd, r_cut_factor=5.5, g_cut_factor=5.5)
    e0_cl = ew0.energy_and_grad(s0, compute_grad=False) / N0
    e0_zp = 0.5 * float(np.sum(np.sqrt(np.linalg.eigvalsh(ew0.hessian(s0))[2:]))) / N0
    ci, cj = n // 2, n // 2

    # q = +1
    L1, s1, a1_l, a1, a2 = make_triangular_supercell(n, n, q=1)
    ew1 = SingleGateEwald2D(L1, rd=rd, r_cut_factor=5.5, g_cut_factor=5.5)
    p1_0 = np.vstack([s1, (ci * a1 + cj * a2 + (a1 + a2) / 3.0)[None, :]])
    _, f1, v1 = _relax_and_hess(ew1, p1_0, a1_l)
    N1 = N0 + 1
    c1_1 = (f1 / N1 - e0_cl) * N1
    c32_1 = (0.5 * float(np.sum(np.sqrt(np.maximum(v1, 0.0)))) / N1 - e0_zp) * N1

    # q = +2
    L2, s2, a2_l, b1, b2 = make_triangular_supercell(n, n, q=2)
    ew2 = SingleGateEwald2D(L2, rd=rd, r_cut_factor=5.5, g_cut_factor=5.5)
    u0 = ci * b1 + cj * b2 + (b1 + b2) / 3.0
    d0 = (ci - 1) * b1 + (cj - 1) * b2 + 2.0 * (b1 + b2) / 3.0
    p2_0 = np.vstack([s2, u0[None, :], d0[None, :]])
    p2_0 += 0.002 * a2_l * np.random.default_rng(123).standard_normal(p2_0.shape)
    pos2, f2, v2 = _relax_and_hess(ew2, p2_0, a2_l)
    N2 = N0 + 2
    c1_2 = (f2 / N2 - e0_cl) * N2
    c32_2 = (0.5 * float(np.sum(np.sqrt(np.maximum(v2, 0.0)))) / N2 - e0_zp) * N2
    n5, n7, d55, d77, th_sh = _dipole_voronoi_geom(pos2, L2, ew2.L_inv, a2_l)

    c1_vac = np.nan
    if n == 10:
        Lm, sm, am, _, _ = make_triangular_supercell(n, n, q=-1)
        ewm = SingleGateEwald2D(Lm, rd=rd, r_cut_factor=5.5, g_cut_factor=5.5)
        pm0 = np.delete(sm, ci * n + cj, axis=0)
        pm0 += 0.005 * am * np.random.default_rng(9).standard_normal(pm0.shape)
        resm = minimize(_eg_flat(ewm), pm0.ravel(), jac=True, method="L-BFGS-B",
                        options={"ftol": 1e-14, "gtol": 1e-9, "maxiter": 2000})
        Nm = N0 - 1
        c1_vac = (float(resm.fun) / Nm - e0_cl) * Nm

    return {"rd": float(rd), "n": n, "N": N0, "C1_q1": c1_1, "C32_q1": c32_1,
            "C1_q2": c1_2, "C32_q2": c32_2, "C1_vac": c1_vac,
            "d55": d55, "d77": d77, "theta_shear": th_sh, "n5": n5, "n7": n7}


def _bifurc_n16_worker(rd):
    """Verify q=+2 shear pitchfork bifurcation on n=16 (classical relaxation + Hessian minimum check)."""
    n = 16; ci, cj = n // 2, n // 2
    L2, s2, a2_l, b1, b2 = make_triangular_supercell(n, n, q=2)
    ew2 = SingleGateEwald2D(L2, rd=rd, eta=0.32, r_cut_factor=5.0, g_cut_factor=5.0)
    u0 = ci * b1 + cj * b2 + (b1 + b2) / 3.0
    d0 = (ci - 1) * b1 + (cj - 1) * b2 + 2.0 * (b1 + b2) / 3.0
    p2_0 = np.vstack([s2, u0[None, :], d0[None, :]])
    p2_0 += 0.002 * a2_l * np.random.default_rng(123).standard_normal(p2_0.shape)
    eg = _eg_flat(ew2)
    res = minimize(eg, p2_0.ravel(), jac=True, method="L-BFGS-B",
                   options={"ftol": 1e-13, "gtol": 1e-7, "maxiter": 500})
    pos2 = res.x.reshape(-1, 2)
    ev, vec = np.linalg.eigh(ew2.hessian(pos2))
    ti = np.argsort(np.abs(ev))[:2]
    vib = np.delete(ev, ti)
    if np.min(vib) < -1e-6:
        mask = np.ones(len(ev), dtype=bool); mask[ti] = False
        idx_min = np.where(mask)[0][np.argmin(ev[mask])]
        pos2 = pos2 + 0.08 * a2_l * vec[:, idx_min].reshape(-1, 2)
        res = minimize(eg, pos2.ravel(), jac=True, method="L-BFGS-B",
                       options={"ftol": 1e-13, "gtol": 1e-7, "maxiter": 500})
        pos2 = res.x.reshape(-1, 2)
    n5, n7, d55, d77, th_sh = _dipole_voronoi_geom(pos2, L2, ew2.L_inv, a2_l)
    return float(rd), n5, n7, d55, d77, th_sh


def _pair_shell_worker(rd):
    n = 12; N0 = n * n; ci, cj = n // 2, n // 2
    L0, s0, _, _, _ = make_triangular_supercell(n, n, q=0)
    ew0 = SingleGateEwald2D(L0, rd=rd, r_cut_factor=5.5, g_cut_factor=5.5)
    e0_cl = ew0.energy_and_grad(s0, compute_grad=False) / N0

    L1, s1, _, a1, a2 = make_triangular_supercell(n, n, q=1)
    ew1 = SingleGateEwald2D(L1, rd=rd, r_cut_factor=5.5, g_cut_factor=5.5)
    p1_0 = np.vstack([s1, (ci * a1 + cj * a2 + (a1 + a2) / 3.0)[None, :]])
    r1 = minimize(_eg_flat(ew1), p1_0.ravel(), jac=True, method="L-BFGS-B",
                  options={"ftol": 1e-15, "gtol": 1e-10, "maxiter": 2000})
    N1 = N0 + 1
    c1_s = (float(r1.fun) / N1 - e0_cl) * N1

    L2, s2, a, b1, b2 = make_triangular_supercell(n, n, q=2)
    ew2 = SingleGateEwald2D(L2, rd=rd, r_cut_factor=5.5, g_cut_factor=5.5)
    N2 = N0 + 2
    def U(di, dj): return (ci + di) * b1 + (cj + dj) * b2 + (b1 + b2) / 3.0
    def D(di, dj): return (ci + di) * b1 + (cj + dj) * b2 + 2.0 * (b1 + b2) / 3.0

    configs = [
        ("UD_nn",  U(0, 0), D(0, 0)),
        ("UU_1a",  U(0, 0), U(1, 0)),
        ("UD_opp", U(0, 0), D(-1, -1)),
        ("UU_s3",  U(0, 0), U(1, 1)),
        ("UU_2a",  U(0, 0), U(2, 0)),
        ("UU_s7",  U(0, 0), U(2, 1)),
        ("UU_3a",  U(0, 0), U(3, 0)),
        ("UU_4a",  U(0, 0), U(4, 0)),
    ]
    rows = []
    for lbl, rA, rB in configs:
        da = float(np.linalg.norm(min_image_diff(rB[None, :], rA[None, :], L2, ew2.L_inv)) / a)
        p_init = np.vstack([s2, rA[None, :], rB[None, :]])
        fixed = p_init[N0:].copy()
        def obj(x_wc):
            p_full = np.vstack([x_wc.reshape(N0, 2), fixed])
            e, g = ew2.energy_and_grad(p_full)
            return e, g[:N0].ravel()
        res = minimize(obj, s2.ravel(), jac=True, method="L-BFGS-B", options={"ftol": 1e-15, "gtol": 1e-10, "maxiter": 2000})
        c1_2 = (float(res.fun) / N2 - e0_cl) * N2
        rows.append({"label": lbl, "dist_init": da, "V_fix": float(c1_2 - 2.0 * c1_s)})
    return float(rd), {"C1_single": float(c1_s), "rows": rows}


def _multi_q_worker(args):
    rd, q = args
    n = 12; N0 = n * n; ci, cj = n // 2, n // 2
    L0, s0, _, _, _ = make_triangular_supercell(n, n, q=0)
    ew0 = SingleGateEwald2D(L0, rd=rd, r_cut_factor=5.5, g_cut_factor=5.5)
    e0_cl = ew0.energy_and_grad(s0, compute_grad=False) / N0
    e0_zp = 0.5 * float(np.sum(np.sqrt(np.linalg.eigvalsh(ew0.hessian(s0))[2:]))) / N0

    Lq, sq, a, b1, b2 = make_triangular_supercell(n, n, q=q)
    ewq = SingleGateEwald2D(Lq, rd=rd, r_cut_factor=5.5, g_cut_factor=5.5)
    extras = [(ci + k) * b1 + cj * b2 + (b1 + b2) / 3.0 for k in range(-(q // 2), q - (q // 2))]
    p0 = np.vstack([sq, np.array(extras)]) + 0.01 * a * np.random.default_rng(42 + q).standard_normal((N0 + q, 2))
    pos, fq, vq = _relax_and_hess(ewq, p0, a)
    Nq = N0 + q
    c1 = (fq / Nq - e0_cl) * Nq
    c32 = (0.5 * float(np.sum(np.sqrt(np.maximum(vq, 0.0)))) / Nq - e0_zp) * Nq
    tiles = [pos + ti * Lq[0] + tj * Lq[1] for ti in (-1, 0, 1) for tj in (-1, 0, 1)]
    vor = Voronoi(np.vstack(tiles))
    n5 = sum(1 for k in range(4 * Nq, 5 * Nq) if len(vor.regions[vor.point_region[k]]) == 5)
    n7 = sum(1 for k in range(4 * Nq, 5 * Nq) if len(vor.regions[vor.point_region[k]]) == 7)
    return {"rd": float(rd), "q": q, "C1": float(c1), "C32": float(c32), "n5": n5, "n7": n7}


def run_module_2(ex):
    print("\n" + "=" * 78, flush=True)
    print("MODULE 2: Single-Gate Microscopic Defects (q=-1,+1,+2,+3,+4), Screening & Bifurcation", flush=True)
    print("=" * 78, flush=True)
    rds = [np.inf, 1.0, 0.6, 0.4, 0.25]
    # Launch n=16 bifurcation FIRST so it runs in parallel with all other Module 2 tasks!
    bif_futs = [ex.submit(_bifurc_n16_worker, rd) for rd in (np.inf, 0.6)]
    fss_futs = [ex.submit(_fss_defect_worker, (rd, n)) for rd in rds for n in (10, 12, 14)]
    pair_futs = [ex.submit(_pair_shell_worker, rd) for rd in rds]
    mq_futs = [ex.submit(_multi_q_worker, (rd, q)) for rd in (np.inf, 0.6, 0.25) for q in (2, 3, 4)]

    fss_rows = [f.result() for f in fss_futs]
    pair_res = [f.result() for f in pair_futs]
    mq_res = [f.result() for f in mq_futs]
    bif_res = [f.result() for f in bif_futs]

    fss_out = {}
    print(f"{'r_d':>5} | {'C1(-1)':>8} {'C1(+1)':>8} {'C32(+1)':>9} | {'C1(+2)':>8} {'C32(+2)':>9} | {'dC1_bnd':>8} {'dC32_bnd':>9} | {'rs_h_ub':>7}")
    for rd in rds:
        rk = "inf" if np.isinf(rd) else f"{rd}"
        sub = sorted([r for r in fss_rows if r["rd"] == float(rd)], key=lambda x: x["n"])
        invN = np.array([1.0 / r["N"] for r in sub if r["n"] >= 10])
        def ext(k): return float(np.polyfit(invN, [r[k] for r in sub if r["n"] >= 10], 1)[1])
        c1_1, c32_1, c1_2, c32_2 = ext("C1_q1"), ext("C32_q1"), ext("C1_q2"), ext("C32_q2")
        c1_v = [r["C1_vac"] for r in sub if r["n"] == 10][0]
        dc1 = c1_2 - 2.0 * c1_1; dc32 = c32_2 - 2.0 * c32_1
        r_ub = (dc32 / (-dc1)) ** 2
        fss_out[rk] = {"extrap": {"C1_q1": c1_1, "C32_q1": c32_1, "C1_q2": c1_2, "C32_q2": c32_2,
                                  "dC1_bind": dc1, "dC32_bind": dc32, "rs_harm_unbind": r_ub, "C1_vac_10": c1_v}}
        print(f"{rk:>5} | {c1_v:8.5f} {c1_1:8.5f} {c32_1:+9.5f} | {c1_2:8.5f} {c32_2:+9.5f} | {dc1:+8.5f} {dc32:+9.5f} | {r_ub:7.2f}")
        assert c1_1 < 0.85 * c1_v
        assert dc1 < 0.0 and dc32 > 0.0

    assert abs(fss_out["inf"]["extrap"]["C1_q1"] - 0.07669) < 5e-4
    assert abs(fss_out["inf"]["extrap"]["C32_q1"] - (-0.29625)) < 2e-3
    assert fss_out["0.25"]["extrap"]["rs_harm_unbind"] > 40.0 > fss_out["inf"]["extrap"]["rs_harm_unbind"]

    pair_out = {("inf" if np.isinf(rd) else f"{rd}"): d for rd, d in pair_res}
    a_lat = np.sqrt(2.0 * np.pi / np.sqrt(3.0))
    v_bare_4a = 1.0 / (4.0 * a_lat)
    v_fix_4a = [r["V_fix"] for r in pair_out["inf"]["rows"] if r["label"] == "UU_4a"][0]
    v_nn_inf = [r["V_fix"] for r in pair_out["inf"]["rows"] if r["label"] == "UD_nn"][0]
    v_2a_inf = [r["V_fix"] for r in pair_out["inf"]["rows"] if r["label"] == "UU_2a"][0]
    print(f"Elastic screening (d=inf, 4a): V_fix={v_fix_4a:+.5f} vs V_bare={v_bare_4a:.5f} ({100*(1-abs(v_fix_4a)/v_bare_4a):.2f}% screened!)")
    print(f"Short-range pair shells (d=inf): V_fix(0.58a)={v_nn_inf:+.5f} (repulsive core), V_fix(2a)={v_2a_inf:+.5f} (attractive well)")
    assert abs(v_fix_4a) / v_bare_4a < 0.008 and v_nn_inf > 0.11 and v_2a_inf < -0.038

    print("q=+2 shear pitchfork bifurcation (n=10,12,14,16):")
    for rd in (np.inf, 0.6):
        rk = "inf" if np.isinf(rd) else f"{rd}"
        parts = []
        for n in (10, 12, 14):
            row = [r for r in fss_rows if r["rd"] == float(rd) and r["n"] == n][0]
            parts.append(f"n={n}:d55={row['d55']:.2f}a,d77={row['d77']:.2f}a,th={row['theta_shear']:.1f}deg")
        b16 = [b for b in bif_res if b[0] == float(rd)][0]
        parts.append(f"n=16:d55={b16[3]:.2f}a,d77={b16[4]:.2f}a,th={b16[5]:.1f}deg")
        print(f"  rd={rk:>4}: " + " | ".join(parts))
        assert b16[1] == 2 and b16[2] == 2 and b16[3] > 1.55 and b16[5] > 30.0

    print("Multi-interstitial Voronoi topology & ZPE saturation (12x12):")
    for r in mq_res:
        rk = "inf" if np.isinf(r["rd"]) else f"{r['rd']}"
        print(f"  rd={rk:>4} q={r['q']}: C1={r['C1']:.5f} (C1/q={r['C1']/r['q']:.5f}), C32={r['C32']:+.5f}, vor=(5:{r['n5']}, 7:{r['n7']})")
        assert r["n5"] == 2 and r["n7"] == 2
    return fss_out, pair_out, mq_res


# =============================================================================
# MODULE 3: Single-Gate Maupertuis Instantons (WC, q=+1 incl. J4ip, q=+2 Dipole)
# =============================================================================

def optimize_instanton_path(ew, pos_i, pos_f, move_idx, M=12, init_mid_shift=None, maxiter=300):
    delta_all = min_image_diff(pos_f, pos_i, ew.L, ew.L_inv)
    pos_f_unwrap = pos_i + delta_all
    V0 = ew.energy_and_grad(pos_i, compute_grad=False)
    Vf = ew.energy_and_grad(pos_f_unwrap, compute_grad=False)
    V_ref = min(V0, Vf)

    N = pos_i.shape[0]
    move_idx = np.array(move_idx, dtype=int)
    n_move = len(move_idx)
    dX_move = delta_all[move_idx].ravel()
    L_tot = np.linalg.norm(dX_move)
    u_hat = dX_move / L_tot

    path_base = np.zeros((M + 1, N, 2), dtype=float)
    for k in range(M + 1):
        path_base[k] = pos_i + (k / M) * delta_all
    if init_mid_shift is not None:
        for k in range(1, M):
            s = k / M
            path_base[k] += np.sin(np.pi * s) * init_mid_shift
            dx = (path_base[k, move_idx] - pos_i[move_idx]).ravel()
            dx -= (np.dot(dx, u_hat) - s * L_tot) * u_hat
            path_base[k, move_idx] = pos_i[move_idx] + dx.reshape(-1, 2)

    eps_v = 1e-12
    def unpack(y):
        Y = y.reshape(M - 1, 2 * n_move)
        path = path_base.copy()
        for ik in range(M - 1):
            k = ik + 1; s = k / M
            dx = Y[ik] - pos_i[move_idx].ravel()
            dx -= (np.dot(dx, u_hat) - s * L_tot) * u_hat
            path[k, move_idx] = pos_i[move_idx] + dx.reshape(-1, 2)
        return path

    def act_grad(y):
        path = unpack(y)
        dV = np.zeros(M + 1); gV = np.zeros((M + 1, n_move, 2))
        for k in range(1, M):
            vk, gk = ew.energy_and_grad(path[k], compute_grad=True)
            dV[k] = max(vk - V_ref, 0.0); gV[k] = gk[move_idx]
        diffs = path[1:] - path[:-1]
        ds = np.sqrt(np.sum(diffs ** 2, axis=(1, 2)))
        sq = np.sqrt(2.0 * dV + eps_v); sq[0] = 0.0; sq[M] = 0.0
        S = 0.5 * np.sum(ds * (sq[1:] + sq[:-1]))
        grad_Y = np.zeros((M - 1, 2 * n_move))
        for k in range(1, M):
            glp = 0.5 * (sq[k] + sq[k - 1]) * (diffs[k - 1, move_idx] / max(ds[k - 1], 1e-14))
            gln = -0.5 * (sq[k + 1] + sq[k]) * (diffs[k, move_idx] / max(ds[k], 1e-14))
            gp = 0.5 * (ds[k - 1] + ds[k]) * (gV[k] / sq[k]) if dV[k] > 0.0 else 0.0
            gk_tot = (glp + gln + gp).ravel()
            gk_tot -= np.dot(gk_tot, u_hat) * u_hat
            grad_Y[k - 1] = gk_tot
        return S, grad_Y.ravel()

    res = minimize(act_grad, path_base[1:M, move_idx].reshape(-1), jac=True, method="L-BFGS-B",
                   options={"maxiter": maxiter, "ftol": 1e-11, "gtol": 1e-6})
    p_opt = unpack(res.x)
    dV = np.zeros(M + 1)
    for k in range(1, M):
        dV[k] = max(ew.energy_and_grad(p_opt[k], compute_grad=False) - V_ref, 0.0)
    ds = np.sqrt(np.sum((p_opt[1:] - p_opt[:-1]) ** 2, axis=(1, 2)))
    sq = np.sqrt(2.0 * dV)
    return float(0.5 * np.sum(ds * (sq[1:] + sq[:-1]))), float(np.max(dV)), p_opt


def _instanton_single_task(args):
    rd, group = args
    nx, ny = 10, 10
    M = 12
    if group in ("J2", "J3", "J4"):
        L, sites, a, a1, a2 = make_triangular_supercell(nx, ny, q=0)
        ew = SingleGateEwald2D(L, rd=rd, r_cut_factor=5.0, g_cut_factor=5.0)
        ci, cj = nx // 2, ny // 2
        def idx(di, dj): return ((ci + di) % nx) * ny + ((cj + dj) % ny)
        dists = np.linalg.norm(min_image_diff(sites, sites[idx(0, 0)][None, :], L, ew.L_inv), axis=1)
        mv = np.argsort(dists)[:32]
        if group == "J2":
            p0, p1 = idx(0, 0), idx(1, 0)
            pf = sites.copy(); pf[p0], pf[p1] = sites[p1].copy(), sites[p0].copy()
            sh = np.zeros_like(sites); sh[p0] = [0.0, 0.42 * a]; sh[p1] = [0.0, -0.42 * a]
            val = optimize_instanton_path(ew, sites, pf, mv, M=M, init_mid_shift=sh, maxiter=250)[:2]
        elif group == "J3":
            q0, q1, q2 = idx(0, 0), idx(1, 0), idx(0, 1)
            pf = sites.copy(); pf[q0], pf[q1], pf[q2] = sites[q1].copy(), sites[q2].copy(), sites[q0].copy()
            c3 = (sites[q0] + sites[q1] + sites[q2]) / 3.0; sh = np.zeros_like(sites)
            for qi, qj in [(q0, q1), (q1, q2), (q2, q0)]:
                rad = 0.5 * (sites[qi] + sites[qj]) - c3; sh[qi] = 0.20 * a * rad / np.linalg.norm(rad)
            val = optimize_instanton_path(ew, sites, pf, mv, M=M, init_mid_shift=sh, maxiter=250)[:2]
        else:
            r0, r1, r2, r3 = idx(0, 0), idx(1, 0), idx(0, 1), idx(-1, 1)
            pf = sites.copy()
            pf[r0], pf[r1], pf[r2], pf[r3] = sites[r1].copy(), sites[r2].copy(), sites[r3].copy(), sites[r0].copy()
            c4 = 0.25 * (sites[r0] + sites[r1] + sites[r2] + sites[r3]); sh = np.zeros_like(sites)
            for ri, rj in [(r0, r1), (r1, r2), (r2, r3), (r3, r0)]:
                rad = 0.5 * (sites[ri] + sites[rj]) - c4; sh[ri] = 0.15 * a * rad / np.linalg.norm(rad)
            val = optimize_instanton_path(ew, sites, pf, mv, M=M, init_mid_shift=sh, maxiter=250)[:2]
        return float(rd), "wc", group, val

    elif group in ("t1", "t2", "t2_prime", "t2_dprime", "J2_i", "J4ip"):
        L1, s1, a_1, b1, b2 = make_triangular_supercell(nx, ny, q=1)
        ew1 = SingleGateEwald2D(L1, rd=rd, r_cut_factor=5.0, g_cut_factor=5.0)
        ci, cj = nx // 2, ny // 2
        N0 = nx * ny
        def idx(di, dj): return ((ci + di) % nx) * ny + ((cj + dj) % ny)
        def U(di, dj): return (ci + di) * b1 + (cj + dj) * b2 + (b1 + b2) / 3.0
        def D(di, dj): return (ci + di) * b1 + (cj + dj) * b2 + 2.0 * (b1 + b2) / 3.0
        def rel(p0_):
            return minimize(_eg_flat(ew1), p0_.ravel(), jac=True, method="L-BFGS-B",
                            options={"ftol": 1e-14, "gtol": 1e-9, "maxiter": 1200}).x.reshape(-1, 2)
        pos_U0 = rel(np.vstack([s1, U(0, 0)[None, :]]))
        mv1 = np.argsort(np.linalg.norm(min_image_diff(pos_U0, pos_U0[N0:N0 + 1], L1, ew1.L_inv), axis=1))[:32]
        s00 = idx(0, 0)
        if group == "t1":
            val = optimize_instanton_path(ew1, pos_U0, rel(np.vstack([s1, D(0, 0)[None, :]])), mv1, M=M, maxiter=250)[:2]
        elif group in ("t2", "t2_prime", "t2_dprime"):
            tpos = {"t2": D(-1, -1), "t2_prime": U(-1, 0), "t2_dprime": D(0, -1)}[group]
            pr = rel(np.vstack([s1, tpos[None, :]]))
            pf_ = pr.copy(); pf_[N0], pf_[s00] = pr[s00].copy(), pr[N0].copy()
            val = optimize_instanton_path(ew1, pos_U0, pf_, mv1, M=M, maxiter=250)[:2]
        elif group == "J2_i":
            pfj = pos_U0.copy(); pfj[N0], pfj[s00] = pos_U0[s00].copy(), pos_U0[N0].copy()
            dv = min_image_diff(pos_U0[N0:N0 + 1], pos_U0[s00:s00 + 1], L1, ew1.L_inv)[0]
            perp = np.array([-dv[1], dv[0]]) / np.linalg.norm(dv)
            shj = np.zeros_like(pos_U0); shj[N0] = 0.30 * a_1 * perp; shj[s00] = -0.30 * a_1 * perp
            val = optimize_instanton_path(ew1, pos_U0, pfj, mv1, M=M, init_mid_shift=shj, maxiter=250)[:2]
        else:  # J4ip: 4-cycle (I -> s10 -> s11 -> s01 -> I)
            s10, s11, s01 = idx(1, 0), idx(1, 1), idx(0, 1)
            pf4 = pos_U0.copy()
            pf4[N0], pf4[s10], pf4[s11], pf4[s01] = pos_U0[s10].copy(), pos_U0[s11].copy(), pos_U0[s01].copy(), pos_U0[N0].copy()
            c4 = 0.25 * (pos_U0[N0] + pos_U0[s10] + pos_U0[s11] + pos_U0[s01])
            sh4 = np.zeros_like(pos_U0)
            for qi, qj in [(N0, s10), (s10, s11), (s11, s01), (s01, N0)]:
                rad = 0.5 * (pos_U0[qi] + pos_U0[qj]) - c4
                sh4[qi] = 0.15 * a_1 * rad / max(np.linalg.norm(rad), 1e-9)
            val = optimize_instanton_path(ew1, pos_U0, pf4, mv1, M=M, init_mid_shift=sh4, maxiter=250)[:2]
        return float(rd), "ci", group, val

    else:  # dipole glide & climb on 10x10
        n2 = 10; c2 = n2 // 2
        L2, s2, a_2, c1v, c2v = make_triangular_supercell(n2, n2, q=2)
        ew2 = SingleGateEwald2D(L2, rd=rd, r_cut_factor=5.0, g_cut_factor=5.0)
        u0 = c2 * c1v + c2 * c2v + (c1v + c2v) / 3.0
        d0 = (c2 - 1) * c1v + (c2 - 1) * c2v + 2.0 * (c1v + c2v) / 3.0
        p2_0 = np.vstack([s2, u0[None, :], d0[None, :]]) + 0.005 * a_2 * np.random.default_rng(123).standard_normal((n2 * n2 + 2, 2))
        pos2 = minimize(_eg_flat(ew2), p2_0.ravel(), jac=True, method="L-BFGS-B",
                        options={"ftol": 1e-15, "gtol": 1e-10, "maxiter": 2000}).x.reshape(-1, 2)
        def match_p(src, dst):
            diff = min_image_diff(src[:, None, :], dst[None, :, :], L2, ew2.L_inv)
            _, cind = linear_sum_assignment(np.sum(diff ** 2, axis=-1))
            return dst[cind]
        dip = {}
        for axis_name, sv in [("climb_b1", c1v), ("glide_b2", c2v)]:
            pf_d = match_p(pos2, pos2 + sv[None, :])
            di = np.linalg.norm(min_image_diff(pf_d, pos2, L2, ew2.L_inv), axis=1)
            mvd = np.argsort(-di)[:36]
            Sd, Vbd, path_d = optimize_instanton_path(ew2, pos2, pf_d, mvd, M=10, maxiter=180)
            slen = sum(float(np.linalg.norm(min_image_diff(path_d[k], path_d[k - 1], L2, ew2.L_inv))) for k in range(1, len(path_d)))
            dip[axis_name] = {"S": Sd, "V_bar": Vbd, "M_eff": (slen / a_2) ** 2, "max_dr": float(np.max(di) / a_2)}
        return float(rd), "dipole", "all", dip


def run_module_3(ex, fss_out):
    print("\n" + "=" * 78, flush=True)
    print("MODULE 3: Single-Gate Maupertuis Instantons (WC J_n, q=+1 incl. J4ip, q=+2 Glide/Climb)", flush=True)
    print("=" * 78, flush=True)
    rds = [np.inf, 1.0, 0.6, 0.4, 0.25]
    tasks = [(rd, grp) for rd in rds for grp in ("J2", "J3", "J4", "t1", "t2", "t2_prime", "t2_dprime", "J2_i", "J4ip", "dipole")]
    res = list(ex.map(_instanton_single_task, tasks))
    ins_out = {}
    for rd, cat, key, val in res:
        rk = "inf" if np.isinf(rd) else f"{rd}"
        d = ins_out.setdefault(rk, {"wc": {}, "ci": {}, "dipole": {}})
        if cat in ("wc", "ci"):
            d[cat][key] = val
        else:
            d["dipole"] = val

    print(f"{'r_d':>5} | {'S(J2)':>6} {'S(J3)':>6} {'S(J4)':>6} | {'S(t2)':>6} {'S(t1)':>6} {'S(J4ip)':>7} | {'S_gl':>7} {'V_PN*rs':>8} {'M_gl':>5} | {'S_cl':>6} {'M_cl':>5}")
    for rk in ["inf", "1.0", "0.6", "0.4", "0.25"]:
        d = ins_out[rk]; wc = d["wc"]; ci = d["ci"]; dp = d["dipole"]
        gl, cl = dp["glide_b2"], dp["climb_b1"]
        print(f"{rk:>5} | {wc['J2'][0]:6.3f} {wc['J3'][0]:6.3f} {wc['J4'][0]:6.3f} | "
              f"{ci['t2'][0]:6.4f} {ci['t1'][0]:6.4f} {ci['J4ip'][0]:7.4f} | "
              f"{gl['S']:7.5f} {gl['V_bar']:8.2e} {gl['M_eff']:5.3f} | {cl['S']:6.4f} {cl['M_eff']:5.2f}")
        assert gl["S"] < 0.005 and cl["S"] > 0.25 and gl["V_bar"] < 2.0e-5
        assert 0.14 < gl["M_eff"] < 0.25 and cl["M_eff"] > 3.5

    assert abs(ins_out["inf"]["wc"]["J2"][0] - 1.64) < 0.03
    assert abs(ins_out["inf"]["wc"]["J3"][0] - 1.53) < 0.03
    assert abs(ins_out["inf"]["wc"]["J4"][0] - 1.66) < 0.04
    assert abs(ins_out["inf"]["ci"]["t2"][0] - 0.022) < 0.006
    g_025 = fss_out["0.25"]["extrap"]["C1_q1"] / fss_out["inf"]["extrap"]["C1_q1"]
    s_ratio = ins_out["0.25"]["wc"]["J2"][0] / ins_out["inf"]["wc"]["J2"][0]
    j4_ratio = ins_out["0.25"]["ci"]["J4ip"][0] / ins_out["inf"]["ci"]["J4ip"][0]
    print(f"Instanton screening scaling (r_d=0.25): S(J2)/S_inf={s_ratio:.4f}, S(J4ip)/S_inf={j4_ratio:.4f} vs sqrt(g)={np.sqrt(g_025):.4f}")
    assert abs(s_ratio - np.sqrt(g_025)) < 0.025 and abs(j4_ratio - np.sqrt(g_025)) < 0.04
    return ins_out


# =============================================================================
# MODULE 4: Exact Spin-Coupled ED (q=1,2 w/ J4ip, 3x4 nd<=7, 6x6, 5x5 q=3,4)
#           & 2-Sublattice Thermodynamic Parity Map (All 4 Channels + Candido c2)
# =============================================================================

def get_matrix_elements(rs, rk, ins):
    kim_ci = {
        "t1": (0.098, 0.23, "t1"),
        "t2": (0.022, 0.088, "t2"),
        "t2p": (0.10, 0.22, "t2_prime"),
        "t2pp": (0.23, 0.41, "t2_dprime"),
        "J2i": (0.37, 0.26, "J2_i"),
        "J3i": (0.56, 0.29, "J2_i"),
        "J4ip": (0.54, 0.69, "J4ip"),
    }
    kim_wc = {"J2": (1.64, 1.30, "J2"), "J3": (1.53, 1.10, "J3"), "J4": (1.66, 1.24, "J4")}
    out = {}
    for name, (Sr, Ar, ok) in kim_ci.items():
        rat = ins[rk]["ci"][ok][0] / ins["inf"]["ci"][ok][0]
        S, A = Sr * rat, Ar * rat
        out[name] = float((A / (rs ** 1.25)) * np.sqrt(S / (2.0 * np.pi)) * np.exp(-np.sqrt(rs) * S))
    for name, (Sr, Ar, ok) in kim_wc.items():
        rat = ins[rk]["wc"][ok][0] / ins["inf"]["wc"][ok][0]
        S, A = Sr * rat, Ar * rat
        out[name] = float((A / (rs ** 1.25)) * np.sqrt(S / (2.0 * np.pi)) * np.exp(-np.sqrt(rs) * S))
    return out


def _make_j4ip_loops(widx):
    return {
        0: [(widx(0, 0), widx(1, -1), widx(1, 0)),
            (widx(1, 0), widx(1, 1), widx(0, 1)),
            (widx(0, 1), widx(-1, 1), widx(0, 0))],
        1: [(widx(1, 1), widx(0, 2), widx(0, 1)),
            (widx(0, 1), widx(0, 0), widx(1, 0)),
            (widx(1, 0), widx(2, 0), widx(1, 1))],
    }


def solve_q1_nd1_k(me, nx=8, ny=8, kx=0.0, ky=0.0, include_J4ip=True):
    """Exact single-spin-flip (n_d=1) Bloch Hamiltonian for q=1, including J'_{4,i}."""
    N_wc = nx * ny; stride = N_wc + 1; dim = 2 * stride
    def idx(s, l): return s * stride + l
    def widx(di, dj): return (di % nx) * ny + (dj % ny)
    def bloch(di, dj): return np.exp(-2j * np.pi * (kx * di + ky * dj))

    ring0 = [(0, 0, 0), (1, -1, 0), (0, -1, 0), (1, -1, -1), (0, 0, -1), (1, 0, -1)]
    t2_h = {0: [], 1: []}
    for k in range(6):
        si, oi, oj = ring0[k]; ji, jj = -oi, -oj
        sf, fi, fj = ring0[(k + 3) % 6]; t2_h[si].append((sf, fi - oi, fj - oj, ji, jj, me["t2"]))
        for st in (+2, -2):
            sf, fi, fj = ring0[(k + st) % 6]; t2_h[si].append((sf, fi - oi, fj - oj, ji, jj, me["t2p"]))
        for st in (+1, -1):
            sf, fi, fj = ring0[(k + st) % 6]; t2_h[si].append((sf, fi - oi, fj - oj, ji, jj, me["t2pp"]))
    t1_h = {0: [(1, 0, 0), (1, -1, 0), (1, 0, -1)], 1: [(0, 0, 0), (0, 1, 0), (0, 0, 1)]}
    verts = {0: [(0, 0), (1, 0), (0, 1)], 1: [(1, 1), (0, 1), (1, 0)]}
    j4ip_loops = _make_j4ip_loops(widx)

    H = np.zeros((dim, dim), dtype=complex)
    for si in (0, 1):
        for sf, dri, drj in t1_h[si]:
            ph = bloch(dri, drj)
            H[idx(sf, N_wc), idx(si, N_wc)] += -me["t1"] * ph
            for wi in range(nx):
                for wj in range(ny):
                    H[idx(sf, widx(wi - dri, wj - drj)), idx(si, widx(wi, wj))] += -me["t1"] * ph
        for sf, dri, drj, ji, jj, tv in t2_h[si]:
            ph = bloch(dri, drj); jl = widx(ji, jj); js = widx(ji - dri, jj - drj)
            H[idx(sf, js), idx(si, N_wc)] += +tv * ph
            H[idx(sf, N_wc), idx(si, jl)] += +tv * ph
            for wi in range(nx):
                for wj in range(ny):
                    wl = widx(wi, wj)
                    if wl != jl:
                        H[idx(sf, widx(wi - dri, wj - drj)), idx(si, wl)] += +tv * ph
        for ji, jj in verts[si]:
            jl = widx(ji, jj)
            H[idx(si, jl), idx(si, N_wc)] += +2.0 * me["J2i"]
            H[idx(si, N_wc), idx(si, jl)] += +2.0 * me["J2i"]
            for wl in range(N_wc):
                if wl != jl: H[idx(si, wl), idx(si, wl)] += +2.0 * me["J2i"]
        vs = verts[si]
        for k in range(3):
            v1, v2 = widx(*vs[k]), widx(*vs[(k + 1) % 3]); cyc = [N_wc, v1, v2]
            for ai in range(3):
                H[idx(si, cyc[(ai + 1) % 3]), idx(si, cyc[ai])] += -me["J3i"]
                H[idx(si, cyc[(ai - 1) % 3]), idx(si, cyc[ai])] += -me["J3i"]
            for wl in range(N_wc):
                if wl != v1 and wl != v2: H[idx(si, wl), idx(si, wl)] += -2.0 * me["J3i"]
        if include_J4ip:
            for va, uab, vb in j4ip_loops[si]:
                cyc4 = [N_wc, va, uab, vb]
                for ai in range(4):
                    H[idx(si, cyc4[(ai + 1) % 4]), idx(si, cyc4[ai])] += +me["J4ip"]
                    H[idx(si, cyc4[(ai - 1) % 4]), idx(si, cyc4[ai])] += +me["J4ip"]
                for wl in range(N_wc):
                    if wl != va and wl != uab and wl != vb: H[idx(si, wl), idx(si, wl)] += +2.0 * me["J4ip"]
    return float(np.linalg.eigvalsh(H)[0])


def _q1_3x4_all_nd_worker(args):
    """Exact 3x4 q=1 ED across ALL spin sectors n_d = 0..6 (up to S_z=1/2) with J'_{4,i}."""
    rk, rs, ins = args
    me = get_matrix_elements(rs, rk, ins)
    nx, ny = 3, 4; N_wc = 12; N_e = 13
    def widx(di, dj): return (di % nx) * ny + (dj % ny)
    shift_wc = {}
    for dri in (-2, -1, 0, 1, 2):
        for drj in (-2, -1, 0, 1, 2):
            arr = np.zeros(N_wc, dtype=int)
            for wi in range(nx):
                for wj in range(ny):
                    arr[widx(wi, wj)] = widx(wi - dri, wj - drj)
            shift_wc[(dri, drj)] = arr
    ring0 = [(0, 0, 0), (1, -1, 0), (0, -1, 0), (1, -1, -1), (0, 0, -1), (1, 0, -1)]
    t2_h = {0: [], 1: []}
    for k in range(6):
        si, oi, oj = ring0[k]; ji, jj = -oi, -oj
        sf, fi, fj = ring0[(k + 3) % 6]; t2_h[si].append((sf, fi - oi, fj - oj, widx(ji, jj), me["t2"]))
        for st in (+2, -2):
            sf, fi, fj = ring0[(k + st) % 6]; t2_h[si].append((sf, fi - oi, fj - oj, widx(ji, jj), me["t2p"]))
        for st in (+1, -1):
            sf, fi, fj = ring0[(k + st) % 6]; t2_h[si].append((sf, fi - oi, fj - oj, widx(ji, jj), me["t2pp"]))
    t1_h = {0: [(1, 0, 0), (1, -1, 0), (1, 0, -1)], 1: [(0, 0, 0), (0, 1, 0), (0, 0, 1)]}
    verts = {0: [widx(0, 0), widx(1, 0), widx(0, 1)], 1: [widx(1, 1), widx(0, 1), widx(1, 0)]}
    j4ip_loops = _make_j4ip_loops(widx)
    bI = 1 << N_wc
    def shift_mask(masks, arr):
        out = masks & bI
        for i in range(N_wc):
            out |= (((masks >> i) & 1) << int(arr[i]))
        return out

    def solve_sector(nd, kx, ky):
        def bloch(di, dj): return np.exp(-2j * np.pi * (kx * di + ky * dj))
        smasks = np.array([sum(1 << b for b in cb) for cb in combinations(range(N_e), nd)], dtype=np.int32)
        smasks.sort(); ns = len(smasks); dim = 2 * ns
        rows_l, cols_l, vals_l = [], [], []
        def add_block(si, sf, nm, amp):
            rows_l.append(sf * ns + np.searchsorted(smasks, nm))
            cols_l.append(si * ns + np.arange(ns, dtype=np.int32))
            vals_l.append(np.full(ns, amp, dtype=np.complex128))
        for si in (0, 1):
            for sf, dri, drj in t1_h[si]:
                add_block(si, sf, shift_mask(smasks, shift_wc[(dri, drj)]), -me["t1"] * bloch(dri, drj))
            for sf, dri, drj, jl, tv in t2_h[si]:
                sI = (smasks >> N_wc) & 1; sj = (smasks >> jl) & 1
                sw = np.where(sI == sj, smasks, smasks ^ bI ^ (1 << jl))
                add_block(si, sf, shift_mask(sw, shift_wc[(dri, drj)]), +tv * bloch(dri, drj))
            for v in verts[si]:
                sI = (smasks >> N_wc) & 1; sv = (smasks >> v) & 1
                add_block(si, si, np.where(sI == sv, smasks, smasks ^ bI ^ (1 << v)), +2.0 * me["J2i"])
            vs = verts[si]
            for k in range(3):
                v1, v2 = vs[k], vs[(k + 1) % 3]
                sI = (smasks >> N_wc) & 1; s1 = (smasks >> v1) & 1; s2 = (smasks >> v2) & 1
                base = smasks & ~(bI | (1 << v1) | (1 << v2))
                add_block(si, si, base | (s2 << N_wc) | (sI << v1) | (s1 << v2), -me["J3i"])
                add_block(si, si, base | (s1 << N_wc) | (s2 << v1) | (sI << v2), -me["J3i"])
            for va, uab, vb in j4ip_loops[si]:
                sI = (smasks >> N_wc) & 1; sa = (smasks >> va) & 1; su = (smasks >> uab) & 1; sb = (smasks >> vb) & 1
                base = smasks & ~(bI | (1 << va) | (1 << uab) | (1 << vb))
                add_block(si, si, base | (sb << N_wc) | (sI << va) | (sa << uab) | (su << vb), +me["J4ip"])
                add_block(si, si, base | (sa << N_wc) | (su << va) | (sb << uab) | (sI << vb), +me["J4ip"])
        H = csr_matrix((np.concatenate(vals_l), (np.concatenate(rows_l), np.concatenate(cols_l))), shape=(dim, dim))
        assert abs(H - H.conj().T).max() < 1e-12
        return float(np.linalg.eigvalsh(H.toarray())[0]) if dim <= 200 else float(eigsh(H, k=1, which="SA", tol=1e-10)[0][0])

    # Full BZ min for nd=0 (FM), and k=0 for nd=0..6
    kpts_fm = [(0, 0), (1/3, 0), (0, 0.25), (0, 0.5), (1/3, 0.25), (1/3, 0.5), (1/3, 0.75)]
    e_fm_min = min(solve_sector(0, kx, ky) for kx, ky in kpts_fm)
    e_nd = {nd: solve_sector(nd, 0.0, 0.0) for nd in range(7)}
    return rk, rs, e_fm_min, e_nd


def solve_q2_ed_fast(nx, ny, rs, rk, ins, fss, pair_cl, n_down_list=(0, 1, 2), use_pair_pot=True, include_J4ip=True, K=(0, 0)):
    """Vectorized exact spin-coupled ED for q=2 interstitials at momentum K=(kx,ky) (handles 3x4 up to nd=7 & 6x6 nd=2)."""
    me = get_matrix_elements(rs, rk, ins)
    N_wc = nx * ny; N_plaq = 2 * N_wc; N_e = N_wc + 2
    dtype_m = np.uint64 if N_e > 31 else np.uint32
    a = np.sqrt(2.0 * np.pi / np.sqrt(3.0))
    a1 = np.array([a, 0.0]); a2 = np.array([0.5 * a, 0.5 * np.sqrt(3.0) * a])
    L = np.vstack([nx * a1, ny * a2]); L_inv = np.linalg.inv(L)
    def sw(i, j): return (i % nx) * ny + (j % ny)
    def U(i, j): return 2 * sw(i, j)
    def D(i, j): return 2 * sw(i, j) + 1

    ppos = np.zeros((N_plaq, 2))
    for i in range(nx):
        for j in range(ny):
            ppos[U(i, j)] = i * a1 + j * a2 + (a1 + a2) / 3.0
            ppos[D(i, j)] = i * a1 + j * a2 + 2.0 * (a1 + a2) / 3.0

    alpha_zp = fss[rk]["extrap"]["dC32_bind"] / (-fss[rk]["extrap"]["dC1_bind"])
    svals = [(r["dist_init"], (r["V_fix"] / rs + alpha_zp * (-r["V_fix"]) / rs ** 1.5) if r["V_fix"] < 0 else r["V_fix"] / rs)
             for r in pair_cl[rk]["rows"]]
    vmat = np.zeros((N_plaq, N_plaq))
    if use_pair_pot:
        for p1 in range(N_plaq):
            ds = np.linalg.norm(min_image_diff(ppos, ppos[p1:p1 + 1], L, L_inv), axis=1) / a
            for p2 in range(p1 + 1, N_plaq):
                da = float(ds[p2])
                bv, be = 0.0, 0.08
                for sd, vt in svals:
                    if abs(da - sd) < be: be, bv = abs(da - sd), vt
                vmat[p1, p2] = vmat[p2, p1] = bv

    t1_n = [[] for _ in range(N_plaq)]; t2_n = [[] for _ in range(N_plaq)]
    j2_n = [[] for _ in range(N_plaq)]; j3_n = [[] for _ in range(N_plaq)]
    j4ip_n = [[] for _ in range(N_plaq)]
    for i in range(nx):
        for j in range(ny):
            ring = [U(i, j), D(i - 1, j), U(i - 1, j), D(i - 1, j - 1), U(i, j - 1), D(i, j - 1)]
            jw = sw(i, j)
            for k in range(6):
                ni = ring[k]
                t2_n[ni].append((ring[(k + 3) % 6], jw, me["t2"]))
                t2_n[ni].append((ring[(k + 2) % 6], jw, me["t2p"]))
                t2_n[ni].append((ring[(k - 2) % 6], jw, me["t2p"]))
                t2_n[ni].append((ring[(k + 1) % 6], jw, me["t2pp"]))
                t2_n[ni].append((ring[(k - 1) % 6], jw, me["t2pp"]))
            u = U(i, j)
            for d in (D(i, j), D(i - 1, j), D(i, j - 1)):
                t1_n[u].append(d); t1_n[d].append(u)
            for n_, vs, j4l in [
                (U(i, j), [sw(i, j), sw(i + 1, j), sw(i, j + 1)],
                 [(sw(i, j), sw(i + 1, j - 1), sw(i + 1, j)),
                  (sw(i + 1, j), sw(i + 1, j + 1), sw(i, j + 1)),
                  (sw(i, j + 1), sw(i - 1, j + 1), sw(i, j))]),
                (D(i, j), [sw(i + 1, j + 1), sw(i, j + 1), sw(i + 1, j)],
                 [(sw(i + 1, j + 1), sw(i, j + 2), sw(i, j + 1)),
                  (sw(i, j + 1), sw(i, j), sw(i + 1, j)),
                  (sw(i + 1, j), sw(i + 2, j), sw(i + 1, j + 1))])
            ]:
                j2_n[n_].extend(vs)
                for k in range(3):
                    j3_n[n_].append((vs[k], vs[(k + 1) % 3]))
                if include_J4ip:
                    j4ip_n[n_].extend(j4l)

    trans_wc = np.zeros((N_wc, N_wc), dtype=int); trans_pl = np.zeros((N_wc, N_plaq), dtype=int)
    inv_t = np.zeros(N_wc, dtype=int); t_phase_c = np.zeros(N_wc, dtype=np.complex128)
    for ti in range(nx):
        for tj in range(ny):
            tid = ti * ny + tj; inv_t[tid] = ((-ti) % nx) * ny + ((-tj) % ny)
            t_phase_c[tid] = np.exp(-2j * np.pi * (K[0] * ti / nx + K[1] * tj / ny))
            for i in range(nx):
                for j in range(ny):
                    trans_wc[tid, sw(i, j)] = sw(i + ti, j + tj)
                    trans_pl[tid, U(i, j)] = U(i + ti, j + tj)
                    trans_pl[tid, D(i, j)] = D(i + ti, j + tj)
    use_complex = bool(np.max(np.abs(t_phase_c.imag)) > 1e-12)
    t_phase = t_phase_c if use_complex else t_phase_c.real
    val_dtype = np.complex128 if use_complex else np.float64

    cell_pl = [p // 2 for p in range(N_plaq)]
    pair_info = {}; canon_pairs = []; canon_map = {}
    for q1 in range(N_plaq):
        for q2 in range(q1 + 1, N_plaq):
            ta = int(inv_t[cell_pl[q1]]); tb = int(inv_t[cell_pl[q2]])
            a1_, a2_ = int(trans_pl[ta, q1]), int(trans_pl[ta, q2]); sa = False
            if a1_ > a2_: a1_, a2_, sa = a2_, a1_, True
            b1_, b2_ = int(trans_pl[tb, q1]), int(trans_pl[tb, q2]); sb = False
            if b1_ > b2_: b1_, b2_, sb = b2_, b1_, True
            cp, tc, sc = ((a1_, a2_), ta, sa) if (a1_, a2_) <= (b1_, b2_) else ((b1_, b2_), tb, sb)
            if cp not in canon_map:
                c1, c2 = cp; ht = None
                if (c1 % 2) == (c2 % 2):
                    t_try = cell_pl[c2]
                    if trans_pl[t_try, c1] == c2 and trans_pl[t_try, c2] == c1:
                        ht = t_try
                canon_map[cp] = len(canon_pairs); canon_pairs.append((c1, c2, ht))
            pair_info[(q1, q2)] = (canon_map[cp], tc, sc)

    n_pairs = len(canon_pairs)
    b1_bit = dtype_m(1) << dtype_m(N_wc)
    b2_bit = dtype_m(1) << dtype_m(N_wc + 1)
    both_i = b1_bit | b2_bit

    def permute_masks(masks, t, swap_i):
        if t == 0:
            if not swap_i: return masks.copy()
            s1 = (masks >> dtype_m(N_wc)) & dtype_m(1)
            s2 = (masks >> dtype_m(N_wc + 1)) & dtype_m(1)
            return (masks & ~both_i) | (s2 << dtype_m(N_wc)) | (s1 << dtype_m(N_wc + 1))
        tw = trans_wc[t]
        out = np.zeros_like(masks)
        for i in range(N_wc):
            out |= (((masks >> dtype_m(i)) & dtype_m(1)) << dtype_m(int(tw[i])))
        if swap_i:
            s1 = (masks >> dtype_m(N_wc)) & dtype_m(1)
            s2 = (masks >> dtype_m(N_wc + 1)) & dtype_m(1)
            out |= (s2 << dtype_m(N_wc)) | (s1 << dtype_m(N_wc + 1))
        else:
            out |= (masks & both_i)
        return out

    out = {}
    for nd in n_down_list:
        smasks = np.array([sum(1 << b for b in cb) for cb in combinations(range(N_e), nd)], dtype=dtype_m)
        smasks.sort()
        pair_masks = []; pair_norms = []; pair_offsets = np.zeros(n_pairs + 1, dtype=np.int64)
        for pid, (c1, c2, ht) in enumerate(canon_pairs):
            if ht is None:
                pair_masks.append(smasks)
                pair_norms.append(np.ones(len(smasks), dtype=np.float64))
            else:
                msw = permute_masks(smasks, ht, True)
                ht_fac = -t_phase[ht]
                if abs(ht_fac - 1.0) < 1e-9:
                    sel = smasks <= msw
                    pm = smasks[sel]
                    pn = np.where(pm == msw[sel], np.sqrt(2.0), 1.0)
                else:
                    sel = smasks < msw
                    pm = smasks[sel]
                    pn = np.ones(len(pm), dtype=np.float64)
                pair_masks.append(pm); pair_norms.append(pn)
            pair_offsets[pid + 1] = pair_offsets[pid] + len(pair_masks[-1])

        dim = int(pair_offsets[-1])
        all_norms = np.concatenate(pair_norms)
        rows_l, cols_l, vals_l = [], [], []
        t1v, j2v, j3v = me["t1"], me["J2i"], me["J3i"]
        j4v = me["J4ip"] if include_J4ip else 0.0

        def emit(src_pid, q1, q2, nsm, amp_scalar):
            if q1 > q2:
                q1, q2 = q2, q1
                s1 = (nsm >> dtype_m(N_wc)) & dtype_m(1)
                s2 = (nsm >> dtype_m(N_wc + 1)) & dtype_m(1)
                nsm = (nsm & ~both_i) | (s2 << dtype_m(N_wc)) | (s1 << dtype_m(N_wc + 1))
                amp_scalar = -amp_scalar
            dst_pid, tc, sc = pair_info[(q1, q2)]
            cm = permute_masks(nsm, tc, sc)
            sg = (-1.0 if sc else 1.0) * t_phase[tc]
            _, _, htd = canon_pairs[dst_pid]
            dst_m = pair_masks[dst_pid]
            src_idx = np.arange(pair_offsets[src_pid], pair_offsets[src_pid + 1], dtype=np.int32)
            if htd is None:
                pos = np.searchsorted(dst_m, cm)
                dst_idx = (pair_offsets[dst_pid] + pos).astype(np.int32)
                rows_l.append(dst_idx); cols_l.append(src_idx)
                vals_l.append((amp_scalar * sg * (all_norms[dst_idx] / all_norms[src_idx])).astype(val_dtype))
            else:
                msw = permute_masks(cm, htd, True)
                ht_fac = -t_phase[htd]
                if abs(ht_fac - 1.0) < 1e-9:
                    flip = msw < cm
                    fin_m = np.where(flip, msw, cm)
                    sgn_v = np.where(flip, sg * ht_fac, sg)
                    pos = np.searchsorted(dst_m, fin_m)
                    dst_idx = (pair_offsets[dst_pid] + pos).astype(np.int32)
                    rows_l.append(dst_idx); cols_l.append(src_idx)
                    vals_l.append((amp_scalar * sgn_v * (all_norms[dst_idx] / all_norms[src_idx])).astype(val_dtype))
                else:
                    valid = cm != msw
                    if not np.any(valid): return
                    cm_v, msw_v, src_v = cm[valid], msw[valid], src_idx[valid]
                    flip = msw_v < cm_v
                    fin_m = np.where(flip, msw_v, cm_v)
                    sgn_v = np.where(flip, sg * ht_fac, sg)
                    pos = np.searchsorted(dst_m, fin_m)
                    dst_idx = (pair_offsets[dst_pid] + pos).astype(np.int32)
                    rows_l.append(dst_idx); cols_l.append(src_v)
                    vals_l.append((amp_scalar * sgn_v * (all_norms[dst_idx] / all_norms[src_v])).astype(val_dtype))

        for pid, (p1, p2, ht) in enumerate(canon_pairs):
            ms = pair_masks[pid]
            if len(ms) == 0: continue
            vp = vmat[p1, p2]
            if vp != 0.0:
                idx_s = np.arange(pair_offsets[pid], pair_offsets[pid + 1], dtype=np.int32)
                rows_l.append(idx_s); cols_l.append(idx_s)
                vals_l.append(np.full(len(ms), vp, dtype=val_dtype))
            for wh in (0, 1):
                pa, po = (p1, p2) if wh == 0 else (p2, p1)
                sh_a = dtype_m(N_wc if wh == 0 else N_wc + 1)
                ba = b1_bit if wh == 0 else b2_bit
                sa = (ms >> sh_a) & dtype_m(1)
                for pf in t1_n[pa]:
                    if pf == po: continue
                    emit(pid, pf, po, ms, -t1v) if wh == 0 else emit(pid, po, pf, ms, -t1v)
                for pf, jw, tv in t2_n[pa]:
                    if pf == po: continue
                    bj = dtype_m(1) << dtype_m(jw); sj = (ms >> dtype_m(jw)) & dtype_m(1)
                    swm = np.where(sj == sa, ms, ms ^ ba ^ bj)
                    emit(pid, pf, po, swm, +tv) if wh == 0 else emit(pid, po, pf, swm, +tv)
                for jw in j2_n[pa]:
                    bj = dtype_m(1) << dtype_m(jw); sj = (ms >> dtype_m(jw)) & dtype_m(1)
                    emit(pid, p1, p2, np.where(sj == sa, ms, ms ^ ba ^ bj), +2.0 * j2v)
                for j1_, j2_ in j3_n[pa]:
                    b_1 = dtype_m(1) << dtype_m(j1_); b_2 = dtype_m(1) << dtype_m(j2_)
                    s_1 = (ms >> dtype_m(j1_)) & dtype_m(1); s_2 = (ms >> dtype_m(j2_)) & dtype_m(1)
                    base = ms & ~(ba | b_1 | b_2)
                    emit(pid, p1, p2, base | (s_2 << sh_a) | (sa << dtype_m(j1_)) | (s_1 << dtype_m(j2_)), -j3v)
                    emit(pid, p1, p2, base | (s_1 << sh_a) | (s_2 << dtype_m(j1_)) | (sa << dtype_m(j2_)), -j3v)
                if include_J4ip:
                    for va, uab, vb in j4ip_n[pa]:
                        b_a = dtype_m(1) << dtype_m(va); b_u = dtype_m(1) << dtype_m(uab); b_b = dtype_m(1) << dtype_m(vb)
                        s_va = (ms >> dtype_m(va)) & dtype_m(1); s_u = (ms >> dtype_m(uab)) & dtype_m(1); s_vb = (ms >> dtype_m(vb)) & dtype_m(1)
                        base = ms & ~(ba | b_a | b_u | b_b)
                        emit(pid, p1, p2, base | (s_vb << sh_a) | (sa << dtype_m(va)) | (s_va << dtype_m(uab)) | (s_u << dtype_m(vb)), +j4v)
                        emit(pid, p1, p2, base | (s_va << sh_a) | (s_u << dtype_m(va)) | (s_vb << dtype_m(uab)) | (sa << dtype_m(vb)), +j4v)

        H = csr_matrix((np.concatenate(vals_l), (np.concatenate(rows_l), np.concatenate(cols_l))), shape=(dim, dim))
        assert abs(H - H.conj().T).max() < 1e-11
        e0 = float(np.linalg.eigvalsh(H.toarray())[0]) if dim <= 120 else float(eigsh(H, k=1, which="SA", tol=1e-9)[0][0])
        out[nd] = (e0, dim)
    return out


def _ed_q2_worker(args):
    nx, ny, rs, rk, ins, fss, pair_cl, nds, uv, K = args
    return nx, ny, uv, K, solve_q2_ed_fast(nx, ny, rs, rk, ins, fss, pair_cl, n_down_list=nds, use_pair_pot=uv, include_J4ip=True, K=K)


def _build_single_polaron_2band(me, Ng, nx_sp=8):
    N_wc_sp = nx_sp * nx_sp; stride = N_wc_sp + 1; dim = 2 * stride
    def widx(di, dj): return (di % nx_sp) * nx_sp + (dj % nx_sp)
    def idx(s, loc): return s * stride + loc

    ring0 = [(0, 0, 0), (1, -1, 0), (0, -1, 0), (1, -1, -1), (0, 0, -1), (1, 0, -1)]
    t2_h = {0: [], 1: []}
    for k in range(6):
        si, oi, oj = ring0[k]; ji, jj = -oi, -oj
        sf, fi, fj = ring0[(k + 3) % 6]; t2_h[si].append((sf, fi - oi, fj - oj, ji, jj, me["t2"]))
        for st in (+2, -2):
            sf, fi, fj = ring0[(k + st) % 6]; t2_h[si].append((sf, fi - oi, fj - oj, ji, jj, me["t2p"]))
        for st in (+1, -1):
            sf, fi, fj = ring0[(k + st) % 6]; t2_h[si].append((sf, fi - oi, fj - oj, ji, jj, me["t2pp"]))
    t1_h = {0: [(1, 0, 0), (1, -1, 0), (1, 0, -1)], 1: [(0, 0, 0), (0, 1, 0), (0, 0, 1)]}
    verts = {0: [(0, 0), (1, 0), (0, 1)], 1: [(1, 1), (0, 1), (1, 0)]}
    j4ip_loops = _make_j4ip_loops(widx)

    M_dR = {}
    def getM(di, dj):
        if (di, dj) not in M_dR: M_dR[(di, dj)] = np.zeros((dim, dim))
        return M_dR[(di, dj)]
    for si in (0, 1):
        for sf, dri, drj in t1_h[si]:
            M = getM(dri, drj); M[idx(sf, N_wc_sp), idx(si, N_wc_sp)] += -me["t1"]
            for wi in range(nx_sp):
                for wj in range(nx_sp):
                    M[idx(sf, widx(wi - dri, wj - drj)), idx(si, widx(wi, wj))] += -me["t1"]
        for sf, dri, drj, ji, jj, tv in t2_h[si]:
            M = getM(dri, drj); jl = widx(ji, jj); js = widx(ji - dri, jj - drj)
            M[idx(sf, js), idx(si, N_wc_sp)] += +tv; M[idx(sf, N_wc_sp), idx(si, jl)] += +tv
            for wi in range(nx_sp):
                for wj in range(nx_sp):
                    wl = widx(wi, wj)
                    if wl != jl: M[idx(sf, widx(wi - dri, wj - drj)), idx(si, wl)] += +tv
        M0 = getM(0, 0)
        for ji, jj in verts[si]:
            jl = widx(ji, jj)
            M0[idx(si, jl), idx(si, N_wc_sp)] += +2.0 * me["J2i"]
            M0[idx(si, N_wc_sp), idx(si, jl)] += +2.0 * me["J2i"]
            for wl in range(N_wc_sp):
                if wl != jl: M0[idx(si, wl), idx(si, wl)] += +2.0 * me["J2i"]
        vs = verts[si]
        for k in range(3):
            v1, v2 = widx(*vs[k]), widx(*vs[(k + 1) % 3]); cyc = [N_wc_sp, v1, v2]
            for ai in range(3):
                M0[idx(si, cyc[(ai + 1) % 3]), idx(si, cyc[ai])] += -me["J3i"]
                M0[idx(si, cyc[(ai - 1) % 3]), idx(si, cyc[ai])] += -me["J3i"]
            for wl in range(N_wc_sp):
                if wl != v1 and wl != v2: M0[idx(si, wl), idx(si, wl)] += -2.0 * me["J3i"]
        for va, uab, vb in j4ip_loops[si]:
            cyc4 = [N_wc_sp, va, uab, vb]
            for ai in range(4):
                M0[idx(si, cyc4[(ai + 1) % 4]), idx(si, cyc4[ai])] += +me["J4ip"]
                M0[idx(si, cyc4[(ai - 1) % 4]), idx(si, cyc4[ai])] += +me["J4ip"]
            for wl in range(N_wc_sp):
                if wl != va and wl != uab and wl != vb: M0[idx(si, wl), idx(si, wl)] += +2.0 * me["J4ip"]

    dR_k = list(M_dR.keys()); M_a = [M_dR[k] for k in dR_k]
    Hsub = np.zeros((Ng, Ng, 2, 2), dtype=complex); E0_k = np.zeros((Ng, Ng))
    v0_gamma = None
    for ik in range(Ng):
        for jk in range(Ng):
            Hk = np.zeros((dim, dim), dtype=complex)
            for (dri, drj), M in zip(dR_k, M_a):
                Hk += np.exp(-2j * np.pi * ((ik / Ng) * dri + (jk / Ng) * drj)) * M
            ev, vec = np.linalg.eigh(Hk); E0_k[ik, jk] = ev[0]
            if ik == 0 and jk == 0:
                v0_gamma = vec[:, 0]
            aU, aD = vec[idx(0, N_wc_sp), 0], vec[idx(1, N_wc_sp), 0]
            ph = (aD / aU) / abs(aD / aU) if (abs(aU) > 1e-9 and abs(aD) > 1e-9) else 1.0
            hd, ho = 0.5 * (ev[0] + ev[1]), -0.5 * (ev[1] - ev[0]) * np.conj(ph)
            Hsub[ik, jk] = [[hd, ho], [np.conj(ho), hd]]
    return Hsub, E0_k, v0_gamma, widx, idx


def _solve_5x5_multipol_case(args):
    """Exact 2-sublattice (50-plaquette) 5x5 multi-polaron ED for q = 2, 3, 4 in both g=2 and g=1."""
    rk, rs, mode, tag, zps, v3_coeff, ins, fss, pair_cl = args
    me = get_matrix_elements(rs, rk, ins)
    Ng = 5; N_c = 25; N_pl = 50
    Hsub, E0_k, _, _, _ = _build_single_polaron_2band(me, Ng=Ng)
    e1_min = float(np.min(E0_k))
    ig = np.arange(Ng)
    F1 = np.exp(-2j * np.pi * np.outer(ig, ig) / Ng) / np.sqrt(Ng)
    F2 = np.kron(F1, F1)
    T_1b = np.zeros((N_pl, N_pl), dtype=complex)
    for sf in (0, 1):
        for si in (0, 1):
            T_1b[sf::2, si::2] = (F2.conj().T * Hsub[:, :, sf, si].ravel()) @ F2
    T_1b = 0.5 * (T_1b + T_1b.conj().T).real

    a = np.sqrt(2.0 * np.pi / np.sqrt(3.0))
    a1 = np.array([a, 0.0]); a2 = np.array([0.5 * a, 0.5 * np.sqrt(3.0) * a])
    L = np.vstack([Ng * a1, Ng * a2]); L_inv = np.linalg.inv(L)
    ppos = np.zeros((N_pl, 2))
    for i in range(Ng):
        for j in range(Ng):
            c = i * Ng + j
            ppos[2 * c] = i * a1 + j * a2 + (a1 + a2) / 3.0
            ppos[2 * c + 1] = i * a1 + j * a2 + 2.0 * (a1 + a2) / 3.0

    az = zps * (fss[rk]["extrap"]["dC32_bind"] / (-fss[rk]["extrap"]["dC1_bind"]))
    svals = [(r["dist_init"], (r["V_fix"] / rs + az * (-r["V_fix"]) / rs ** 1.5) if r["V_fix"] < 0 else r["V_fix"] / rs)
             for r in pair_cl[rk]["rows"]]
    V_pair = np.zeros((N_pl, N_pl))
    dist_mat = np.zeros((N_pl, N_pl))
    for p1 in range(N_pl):
        dist_mat[p1] = np.linalg.norm(min_image_diff(ppos, ppos[p1:p1 + 1], L, L_inv), axis=1) / a
        for p2 in range(p1 + 1, N_pl):
            da = dist_mat[p1, p2]
            bv, be = 0.0, 0.08
            for sd, vt in svals:
                if abs(da - sd) < be: be, bv = abs(da - sd), vt
            V_pair[p1, p2] = V_pair[p2, p1] = bv
    close_mat = (dist_mat > 0.8) & (dist_mat <= 2.2)

    trans = np.zeros((N_c, N_pl), dtype=np.int32)
    inv_t = np.zeros(N_c, dtype=np.int32)
    t_ij = np.zeros((N_c, 2), dtype=np.int32)
    for ti in range(Ng):
        for tj in range(Ng):
            tid = ti * Ng + tj; t_ij[tid] = (ti, tj)
            inv_t[tid] = ((-ti) % Ng) * Ng + ((-tj) % Ng)
            for i in range(Ng):
                for j in range(Ng):
                    src_c = i * Ng + j; dst_c = ((i + ti) % Ng) * Ng + ((j + tj) % Ng)
                    trans[tid, 2 * src_c] = 2 * dst_c; trans[tid, 2 * src_c + 1] = 2 * dst_c + 1

    up_pairs = []
    for u0 in (0, 1):
        for u1 in range(u0 + 1, N_pl):
            tb = inv_t[u1 // 2]
            b0, b1 = int(trans[tb, u0]), int(trans[tb, u1])
            if b0 > b1: b0, b1 = b1, b0
            if (u0, u1) <= (b0, b1):
                up_pairs.append((u0, u1))

    hop_table = {}
    for si in (0, 1):
        lst = []
        for pf in range(N_pl):
            amp = T_1b[pf, si]
            if abs(amp) > 2e-6:
                sf = pf % 2; c = pf // 2; di, dj = c // Ng, c % Ng
                dst = np.zeros(N_pl, dtype=np.int32)
                for p in range(N_pl):
                    cc = p // 2; ii, jj = cc // Ng, cc % Ng
                    dst[p] = 2 * (((ii + di) % Ng) * Ng + ((jj + dj) % Ng)) + sf
                lst.append((dst, amp))
        hop_table[si] = lst

    def sort_with_sign(arr):
        a_ = arr.copy(); k = a_.shape[1]; sgn = np.ones(len(a_), dtype=np.float64)
        for i in range(k):
            for j in range(i + 1, k):
                sw = a_[:, i] > a_[:, j]
                if np.any(sw):
                    tmp = a_[sw, i].copy(); a_[sw, i] = a_[sw, j]; a_[sw, j] = tmp
                    sgn[sw] = -sgn[sw]
        return a_, sgn

    def solve_sector(q_up, q_dn, K=(0, 0)):
        q_tot = q_up + q_dn
        t_phase = np.exp(-2j * np.pi * (K[0] * t_ij[:, 0] + K[1] * t_ij[:, 1]) / Ng)
        use_c = (K != (0, 0))
        if (q_up, q_dn) == (1, 1):
            u0 = np.repeat(np.array([0, 1], dtype=np.int32), N_pl - 1)
            d0 = np.concatenate([np.delete(np.arange(N_pl, dtype=np.int32), u) for u in (0, 1)])
            states = np.stack([u0, d0], axis=1)
        elif (q_up, q_dn) == (2, 0):
            states = np.array(up_pairs, dtype=np.int32)
        elif (q_up, q_dn) == (2, 1):
            states = np.array([(u0, u1, d0) for (u0, u1) in up_pairs for d0 in range(N_pl) if d0 != u0 and d0 != u1], dtype=np.int32)
        elif (q_up, q_dn) == (3, 0):
            st = []
            for u0 in (0, 1):
                for u1 in range(u0 + 1, N_pl):
                    for u2 in range(u1 + 1, N_pl):
                        cands = [(u0, u1, u2)]
                        for p in (u1, u2):
                            t = inv_t[p // 2]
                            cands.append(tuple(sorted((int(trans[t, u0]), int(trans[t, u1]), int(trans[t, u2])))))
                        if (u0, u1, u2) == min(cands): st.append((u0, u1, u2))
            states = np.array(st, dtype=np.int32)
        elif (q_up, q_dn) == (2, 2):
            all_d = np.array(list(combinations(range(N_pl), 2)), dtype=np.int32)
            chunks = []
            for u0, u1 in up_pairs:
                ok = (all_d[:, 0] != u0) & (all_d[:, 0] != u1) & (all_d[:, 1] != u0) & (all_d[:, 1] != u1)
                dv = all_d[ok]
                chunks.append(np.hstack([np.broadcast_to(np.array([u0, u1], dtype=np.int32), (len(dv), 2)), dv]))
            states = np.vstack(chunks)
        else:  # (4, 0)
            c3 = np.array(list(combinations(range(1, N_pl), 3)), dtype=np.int32)
            s0 = np.hstack([np.zeros((len(c3), 1), dtype=np.int32), c3])
            c3b = np.array(list(combinations(range(2, N_pl), 3)), dtype=np.int32)
            s1 = np.hstack([np.ones((len(c3b), 1), dtype=np.int32), c3b])
            cand = np.vstack([s0, s1])
            def key4(arr): return ((arr[:, 0] * 50 + arr[:, 1]) * 50 + arr[:, 2]) * 50 + arr[:, 3]
            k0 = key4(cand); keep = np.ones(len(cand), dtype=bool)
            for col in (1, 2, 3):
                t = inv_t[cand[:, col] // 2]
                keep &= (k0 <= key4(np.sort(trans[t[:, None], cand], axis=1)))
            states = cand[keep]

        dim = len(states)
        pows = np.array([50 ** (q_tot - 1 - k) for k in range(q_tot)], dtype=np.int64)
        keys = states @ pows; order = np.argsort(keys)
        states = states[order]; keys = keys[order]

        diag = np.zeros(dim, dtype=np.float64)
        for ai in range(q_tot):
            for bi in range(ai + 1, q_tot):
                diag += V_pair[states[:, ai], states[:, bi]]
        if v3_coeff != 0.0 and q_tot >= 3:
            for ai in range(q_tot):
                for bi in range(ai + 1, q_tot):
                    cab = close_mat[states[:, ai], states[:, bi]]
                    for ci in range(bi + 1, q_tot):
                        diag += v3_coeff * (cab & close_mat[states[:, ai], states[:, ci]] & close_mat[states[:, bi], states[:, ci]])

        up_pows = np.array([50 ** (q_up - 1 - c) for c in range(q_up)], dtype=np.int64)
        dt = np.complex128 if use_c else np.float64
        rows_l = [np.arange(dim, dtype=np.int32)]; cols_l = [np.arange(dim, dtype=np.int32)]; vals_l = [diag.astype(dt)]

        for pcol in range(q_tot):
            src_p = states[:, pcol]
            for si in (0, 1):
                sel_si = np.where((src_p & 1) == si)[0]
                if len(sel_si) == 0: continue
                st_sub = states[sel_si]; sp_sub = src_p[sel_si]
                for dst_map, amp in hop_table[si]:
                    new_p = dst_map[sp_sub]
                    ok = np.ones(len(sel_si), dtype=bool)
                    for ocol in range(q_tot):
                        if ocol != pcol: ok &= (st_sub[:, ocol] != new_p)
                    if not np.any(ok): continue
                    ns = st_sub[ok].copy(); ns[:, pcol] = new_p[ok]
                    up = ns[:, :q_up]
                    best_up = best_key = best_t = best_sg_u = None
                    for c in range(q_up):
                        t = inv_t[up[:, c] // 2]
                        tu_s, sg_u = sort_with_sign(trans[t[:, None], up])
                        ku = tu_s @ up_pows
                        if best_key is None:
                            best_key, best_up, best_t, best_sg_u = ku, tu_s, t, sg_u
                        else:
                            bt = ku < best_key
                            if np.any(bt):
                                best_key = np.where(bt, ku, best_key)
                                best_up = np.where(bt[:, None], tu_s, best_up)
                                best_t = np.where(bt, t, best_t)
                                best_sg_u = np.where(bt, sg_u, best_sg_u)
                    if q_dn > 0:
                        td_s, sg_d = sort_with_sign(trans[best_t[:, None], ns[:, q_up:]])
                        fin = np.hstack([best_up, td_s]); sgn_t = best_sg_u * sg_d
                    else:
                        fin = best_up; sgn_t = best_sg_u
                    dst_i = np.searchsorted(keys, fin @ pows).astype(np.int32)
                    fac = (sgn_t * t_phase[best_t]) if use_c else sgn_t
                    rows_l.append(dst_i); cols_l.append(sel_si[ok].astype(np.int32)); vals_l.append(amp * fac)

        H = csr_matrix((np.concatenate(vals_l), (np.concatenate(rows_l), np.concatenate(cols_l))), shape=(dim, dim))
        assert abs(H - H.conj().T).max() < 1e-11
        return float(np.linalg.eigvalsh(H.toarray())[0]) if dim <= 200 else float(eigsh(H, k=1, which="SA", tol=1e-8)[0][0])

    e2_g2 = solve_sector(1, 1, (0, 0))
    e3_g2 = min(solve_sector(2, 1, (0, 0)), solve_sector(2, 1, (1, 0)))
    e4_g2 = solve_sector(2, 2, (0, 0))
    e2_g1 = min(solve_sector(2, 0, (0, 0)), solve_sector(2, 0, (1, 0)))
    e3_g1 = min(solve_sector(3, 0, (0, 0)), solve_sector(3, 0, (1, 0)))
    e4_g1 = solve_sector(4, 0, (0, 0))
    return (rk, rs, mode, tag,
            ((e2_g2 - 2 * e1_min) / 2.0, (e3_g2 - 3 * e1_min) / 3.0, (e4_g2 - 4 * e1_min) / 4.0),
            ((e2_g1 - 2 * e1_min) / 2.0, (e3_g1 - 3 * e1_min) / 3.0, (e4_g1 - 4 * e1_min) / 4.0))


def _solve_2band_worker(args):
    rk, rs, ins, fss, pair_cl, c2_bind = args
    me = get_matrix_elements(rs, rk, ins)
    Ng = 14; N2 = Ng * Ng; dim2 = 4 * N2; nx_sp = 8
    Hsub, E0_k, v0_gamma, widx, idx = _build_single_polaron_2band(me, Ng=Ng, nx_sp=nx_sp)

    a_lat = np.sqrt(2.0 * np.pi / np.sqrt(3.0))
    a1 = np.array([a_lat, 0.0]); a2 = np.array([0.5 * a_lat, 0.5 * np.sqrt(3.0) * a_lat])
    k1_phys = (2.0 * np.pi / (Ng * a_lat * np.sqrt(3.0) / 2.0)) / rs
    m_star = (k1_phys ** 2) / (2.0 * max(float(E0_k[1, 0] - E0_k[0, 0]), 1e-15))
    r2_sum = 0.0
    for si in (0, 1):
        c_pos = (a1 + a2) / 3.0 if si == 0 else 2.0 * (a1 + a2) / 3.0
        for wi in range(nx_sp):
            for wj in range(nx_sp):
                prob = abs(v0_gamma[idx(si, widx(wi, wj))]) ** 2
                di = wi if wi <= nx_sp // 2 else wi - nx_sp
                dj = wj if wj <= nx_sp // 2 else wj - nx_sp
                dr = di * a1 + dj * a2 - c_pos
                r2_sum += prob * float(np.dot(dr, dr))
    xi_spin = float(np.sqrt(r2_sum) / a_lat)

    ig = np.arange(Ng)
    F1 = np.exp(-2j * np.pi * np.outer(ig, ig) / Ng) / np.sqrt(Ng)
    F2 = np.kron(F1, F1)
    Tk = np.zeros((N2, 4, 4), dtype=complex)
    for ik in range(Ng):
        mik = (-ik) % Ng
        for jk in range(Ng):
            mjk = (-jk) % Ng
            Tk[ik * Ng + jk] = np.kron(Hsub[ik, jk], np.eye(2)) + np.kron(np.eye(2), Hsub[mik, mjk])
    H_kin = np.zeros((dim2, dim2), dtype=complex)
    for a4 in range(4):
        for b4 in range(4):
            H_kin[a4 * N2:(a4 + 1) * N2, b4 * N2:(b4 + 1) * N2] = (F2.conj().T * Tk[:, a4, b4]) @ F2

    P12 = np.zeros((dim2, dim2))
    for s1 in (0, 1):
        for s2 in (0, 1):
            a4, b4 = 2 * s1 + s2, 2 * s2 + s1
            for ri in range(Ng):
                mri = (-ri) % Ng
                for rj in range(Ng):
                    P12[b4 * N2 + mri * Ng + ((-rj) % Ng), a4 * N2 + ri * Ng + rj] = 1.0
    evp, vp = np.linalg.eigh(P12)
    B_odd, B_even = vp[:, evp < 0], vp[:, evp > 0]

    ss = {0: (a1 + a2) / 3.0, 1: 2.0 * (a1 + a2) / 3.0}
    R_dist = np.zeros(dim2)
    for s1 in (0, 1):
        for s2 in (0, 1):
            a4 = 2 * s1 + s2
            for ri in range(Ng):
                for rj in range(Ng):
                    bd = 1e9
                    for wi in (-1, 0, 1):
                        for wj in (-1, 0, 1):
                            dd = np.linalg.norm((ri + wi * Ng) * a1 + (rj + wj * Ng) * a2 + ss[s1] - ss[s2]) / a_lat
                            if dd < bd: bd = dd
                    R_dist[a4 * N2 + ri * Ng + rj] = bd

    dC32_2 = fss[rk]["extrap"]["dC32_bind"]
    dC1_2 = fss[rk]["extrap"]["dC1_bind"]
    g_c1 = fss[rk]["extrap"]["C1_q1"] / fss["inf"]["extrap"]["C1_q1"]
    E1_min = float(np.min(E0_k))

    def eval_with_zps(zps):
        az = zps * (dC32_2 / (-dC1_2))
        svals = [(r["dist_init"], (r["V_fix"] / rs + az * (-r["V_fix"]) / rs ** 1.5) if r["V_fix"] < 0 else r["V_fix"] / rs)
                 for r in pair_cl[rk]["rows"]]
        Vd = np.zeros(dim2)
        for p in range(dim2):
            bd = R_dist[p]
            if bd < 1e-6:
                Vd[p] = 10.0
            else:
                bv, be = 0.0, 0.08
                for sd, vt in svals:
                    if abs(bd - sd) < be: be, bv = abs(bd - sd), vt
                Vd[p] = bv
        Ht = 0.5 * ((H_kin + np.diag(Vd)) + (H_kin + np.diag(Vd)).conj().T)
        eo = float(np.linalg.eigvalsh(B_odd.T @ Ht @ B_odd)[0]) - 2.0 * E1_min
        ee = float(np.linalg.eigvalsh(B_even.T @ Ht @ B_even)[0]) - 2.0 * E1_min
        return eo, ee

    eo_h, ee_h = eval_with_zps(1.0)
    zps_ag = 1.0 + (g_c1 * c2_bind) / (dC32_2 * np.sqrt(rs))
    eo_ag, ee_ag = eval_with_zps(zps_ag)
    zps_a0 = 1.0 + (1.0 * c2_bind) / (dC32_2 * np.sqrt(rs))
    eo_a0, ee_a0 = eval_with_zps(zps_a0)
    return rk, rs, {
        "E1_min": E1_min, "m_star": m_star, "xi_spin": xi_spin,
        "harm_odd": eo_h, "harm_even": ee_h,
        "anhg_odd": eo_ag, "anhg_even": ee_ag,
        "anh0_odd": eo_a0, "anh0_even": ee_a0,
    }


def find_all_roots_brentq(fn_scalar, r_lo, r_hi, n_scan=300):
    """Scan [r_lo, r_hi] and refine every sign change via brentq to 1e-8."""
    rg = np.linspace(r_lo, r_hi, n_scan)
    vals = np.array([fn_scalar(float(r)) for r in rg], dtype=float)
    roots = []
    for i in range(len(rg) - 1):
        v0, v1 = vals[i], vals[i + 1]
        if v0 == 0.0:
            roots.append((float(rg[i]), "F->B" if v1 < 0.0 else "B->F"))
        elif v0 * v1 < 0.0:
            r = float(brentq(fn_scalar, float(rg[i]), float(rg[i + 1]), xtol=1e-8, rtol=1e-10))
            roots.append((r, "F->B" if v0 > 0.0 else "B->F"))
    return roots, vals


def run_module_4(ex, m1, fss_out, pair_out, mq_res, ins_out):
    print("\n" + "=" * 78, flush=True)
    print("MODULE 4: Exact Spin-Coupled ED (q=1..4, J4ip, 3x4 nd<=7, 6x6) & Parity Map", flush=True)
    print("=" * 78, flush=True)

    # 4a. Candido-Phillips-Ceperley (2001) PIMC anharmonicity: single-CI input & pair fit
    c1_inf = fss_out["inf"]["extrap"]["C1_q1"]; c32_inf = fss_out["inf"]["extrap"]["C32_q1"]
    dc1_inf = fss_out["inf"]["extrap"]["dC1_bind"]; dc32_inf = fss_out["inf"]["extrap"]["dC32_bind"]
    c2_single = -0.925   # Ha (= -1.85 Ry from Candido et al. 2001 Eq. 4, 1 Ry = 0.5 Ha)
    c2_bind = 1.03       # Ha (one-parameter fit to Candido et al. 2001 pair PIMC)
    c2_pair_tot = 2.0 * c2_single + c2_bind  # -0.82 Ha (~0.89 * c2_single, anharmonic saturation!)
    e_bp_100_harm_K = (dc1_inf / 100.0 + dc32_inf / (100.0 ** 1.5)) * 315775.0
    e_bp_100_fit_K = (dc1_inf / 100.0 + dc32_inf / (100.0 ** 1.5) + c2_bind / (100.0 ** 2)) * 315775.0
    e_bp_50_fit_Ha = dc1_inf / 50.0 + dc32_inf / (50.0 ** 1.5) + c2_bind / (50.0 ** 2)
    rs_stat_vanish = brentq(lambda r: c1_inf / r + c32_inf / (r ** 1.5) + c2_single / (r ** 2), 20.0, 60.0)
    print(f"Candido et al. (2001) single-CI anharmonic input: c2(+1) = -1.85 Ry = {c2_single:.3f} Ha -> static E_D vanishes at r_s = {rs_stat_vanish:.1f} (Candido ref: 35 +/- 2)")
    print(f"Candido et al. (2001) pair one-parameter FIT (Delta c2 = +{c2_bind:.2f} Ha; c2(+2) = {c2_pair_tot:.2f} Ha):")
    print(f"  E_bp(100): harmonic = {e_bp_100_harm_K:+.1f} K -> fitted = {e_bp_100_fit_K:+.1f} K (Candido target ~ -50 K); E_bp(50) fitted = {e_bp_50_fit_Ha:+.2e} Ha (target >~ 0)")
    assert 33.0 < rs_stat_vanish < 37.0 and -55.0 < e_bp_100_fit_K < -45.0 and 0.0 < e_bp_50_fit_Ha < 5e-5

    # Submit ALL heavy Module 4 ED jobs simultaneously across 16 workers!
    # 4b. q=1 full spin sectors (nd=0..6) on 3x4 with J4ip
    q1_tasks = [("inf", 35.0, ins_out), ("inf", 50.0, ins_out), ("inf", 70.0, ins_out),
                ("0.6", 50.0, ins_out), ("0.25", 100.0, ins_out), ("inf", 250.0, ins_out)]
    q1_futs = [ex.submit(_q1_3x4_all_nd_worker, t) for t in q1_tasks]

    # 4c. q=2 exact spin-coupled ED with J4ip:
    #     3x4 across ALL 7 irreducible momentum sectors K for nd=0..7 (V=0 & V!=0) + 4x4, 5x5, 6x6 (K=(0,0), nd=2)
    k_irred_34 = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (1, 3)]
    q2_tasks = [(3, 4, 50.0, "inf", ins_out, fss_out, pair_out, tuple(range(8)), uv, K)
                for uv in (False, True) for K in k_irred_34]
    q2_tasks.extend([
        (4, 4, 50.0, "inf", ins_out, fss_out, pair_out, (2,), False, (0, 0)),
        (4, 4, 50.0, "inf", ins_out, fss_out, pair_out, (2,), True,  (0, 0)),
        (5, 5, 50.0, "inf", ins_out, fss_out, pair_out, (2,), False, (0, 0)),
        (5, 5, 50.0, "inf", ins_out, fss_out, pair_out, (2,), True,  (0, 0)),
        (6, 6, 50.0, "inf", ins_out, fss_out, pair_out, (2,), False, (0, 0)),
        (6, 6, 50.0, "inf", ins_out, fss_out, pair_out, (2,), True,  (0, 0)),
    ])
    q2_futs = [ex.submit(_ed_q2_worker, t) for t in q2_tasks]

    # 4d. 5x5 2-sublattice (50-plaquette) multi-polaron (q=2,3,4) ED across all key regimes!
    mq_map = {("inf" if np.isinf(r["rd"]) else f"{r['rd']}", r["q"]): (r["C1"], r["C32"]) for r in mq_res}
    mp_tasks = []
    mp_specs = [
        ("inf",  50.0, "Harm", "+3body"),
        ("inf",  50.0, "AnhG", "pair-only"),
        ("inf",  70.0, "AnhG", "pair-only"),
        ("inf", 100.0, "AnhG", "pair-only"),
        ("0.6",  50.0, "Harm", "+3body"),
        ("0.6",  55.0, "AnhG", "pair-only"),
        ("0.6",  75.0, "Harm", "+3body"),
        ("0.6",  75.0, "AnhG", "pair-only"),
        ("0.6", 100.0, "AnhG", "pair-only"),
        ("0.25", 80.0, "Harm", "+3body"),
        ("0.25",120.0, "Harm", "+3body"),
    ]
    for rk, rs, mode, tag in mp_specs:
        c1_1 = fss_out[rk]["extrap"]["C1_q1"]; c32_1 = fss_out[rk]["extrap"]["C32_q1"]
        g_c1 = c1_1 / fss_out["inf"]["extrap"]["C1_q1"]
        c1_2, c32_2 = mq_map[(rk, 2)]; c1_3, c32_3 = mq_map[(rk, 3)]
        d1_ex3 = (c1_3 - 3.0 * c1_1) - 3.0 * (c1_2 - 2.0 * c1_1)
        d32_ex3 = (c32_3 - 3.0 * c32_1) - 3.0 * (c32_2 - 2.0 * c32_1)
        zps = 1.0 if mode == "Harm" else (1.0 + (g_c1 * c2_bind) / (fss_out[rk]["extrap"]["dC32_bind"] * np.sqrt(rs)))
        v3 = (d1_ex3 / rs + d32_ex3 / (rs ** 1.5)) if tag == "+3body" else 0.0
        mp_tasks.append((rk, rs, mode, tag, zps, v3, ins_out, fss_out, pair_out))
    mp_futs = [ex.submit(_solve_5x5_multipol_case, t) for t in mp_tasks]

    # 4e. 2-sublattice 14x14 thermodynamic 2-polaron phase map (17-point rs grid, WITH J4ip!)
    rd_keys = ["inf", "1.0", "0.6", "0.4", "0.25"]
    rs_list = [30.0, 35.0, 40.0, 45.0, 50.0, 55.0, 60.0, 65.0, 70.0, 80.0, 90.0, 100.0, 120.0, 145.0, 175.0, 215.0, 260.0]
    tb_futs = [ex.submit(_solve_2band_worker, (rk, rs, ins_out, fss_out, pair_out, c2_bind))
               for rk in rd_keys for rs in rs_list]

    # Collect & verify 4b
    print("\n4b. Exact 3x4 q=+1 ED across ALL spin sectors n_d = 0..6 (up to S_z=1/2) WITH J'_{4,i}:")
    for f in q1_futs:
        rk, rs, e_fm, e_nd = f.result()
        max_deg = max(abs(e_nd[nd] - e_nd[1]) for nd in range(1, 7))
        drop_nd3 = e_nd[3] - e_nd[1]
        print(f"  rd={rk:>4} rs={rs:5.1f}: FM_min(nd=0)={e_fm:+.6f}, pol(nd=1)={e_nd[1]:+.6f}, E(3)-E(1)={drop_nd3:+.2e}, max|E(1..6)-E(1)|={max_deg:.2e}")
        if rs <= 100.0:
            assert max_deg < 1e-12, f"SU(2) S=Smax-1 degeneracy expected for rs<=100, got {max_deg}"
            assert e_nd[1] < e_fm - 1e-4
        else:
            assert drop_nd3 < -1e-7, "Lower spin sector n_d=3 must compete at very large rs=250"

    # Collect & verify 4c
    q2_res = {(nx, ny, uv, K): r for nx, ny, uv, K, r in (f.result() for f in q2_futs)}
    r34_0, r34_v = q2_res[(3, 4, False, (0, 0))], q2_res[(3, 4, True, (0, 0))]
    gmin_0 = {nd: min((q2_res[(3, 4, False, K)][nd][0], K) for K in k_irred_34) for nd in range(8)}
    gmin_v = {nd: min((q2_res[(3, 4, True,  K)][nd][0], K) for K in k_irred_34) for nd in range(8)}
    print("\n4c. Exact 3x4 q=+2 ED up to n_d = 7 (S_z = 0, dim = 78,936) across ALL 7 irred. K sectors WITH J'_{4,i} (rs=50, d=inf):")
    print("  nd | dim(K=0) |   E_K0(V=0) |  E_min(V=0)   K_min |  E_K0(V!=0) | E_min(V!=0)   K_min")
    for nd in range(8):
        e0_g, k0_g = gmin_0[nd]; ev_g, kv_g = gmin_v[nd]
        print(f"  {nd:2d} | {r34_0[nd][1]:8d} | {r34_0[nd][0]:+.8f} | {e0_g:+.8f} {str(k0_g):>6} | {r34_v[nd][0]:+.8f} | {ev_g:+.8f} {str(kv_g):>6}")
    g0_k0 = r34_0[7][0] - r34_0[2][0]; gv_k0 = r34_v[7][0] - r34_v[2][0]
    g0_all = gmin_0[7][0] - gmin_0[2][0]; gv_all = gmin_v[7][0] - gmin_v[2][0]
    print(f"  Singlet gain (nd=2 -> nd=7, S=0): K=(0,0): V=0 {g0_k0:+.6f}, V!=0 {gv_k0:+.6f} Ha | Full-BZ min: V=0 {g0_all:+.6f}, V!=0 {gv_all:+.6f} Ha")
    assert r34_0[7][0] < r34_0[6][0] and r34_v[7][0] < r34_v[6][0], "S=0 (nd=7) must be unique K=0 ground state"
    assert gmin_0[7][0] < gmin_0[6][0] and gmin_v[7][0] < gmin_v[6][0], "S=0 (nd=7) must be unique full-BZ ground state"
    assert g0_k0 < -4.2e-4 and gv_k0 < -4.5e-4 and g0_all < -1.2e-4 and gv_all < -1.1e-4

    me50 = get_matrix_elements(50.0, "inf", ins_out)
    print("\n  4x4 -> 5x5 -> 6x6 exact spin-coupled FSS (rs=50, d=inf, K=(0,0), nd=2, WITH J'_{4,i}, WS min-image):")
    l2_vals = []
    for L in (4, 5, 6):
        e1_L = solve_q1_nd1_k(me50, L, L, 0.0, 0.0, include_J4ip=True)
        e2_0, dimL = q2_res[(L, L, False, (0, 0))][2]
        e2_v, _ = q2_res[(L, L, True, (0, 0))][2]
        d0, dv = e2_0 - 2.0 * e1_L, e2_v - 2.0 * e1_L
        l2_vals.append(L * L * d0)
        print(f"    {L}x{L} (dim={dimL:5d}): dE(V=0)={d0:+.6f} (L^2*dE={L*L*d0:.5f}), dE(V!=0)={dv:+.6f}, int_shift={dv-d0:+.6f}")
    assert abs(l2_vals[2] - l2_vals[1]) / l2_vals[1] < 0.03 and abs(l2_vals[1] - l2_vals[0]) / l2_vals[0] < 0.05

    # Collect & verify 4d
    print("\n4d. Exact 5x5 2-Sublattice (50-plaquette) Multi-Polaron (q=2,3,4) ED [mu_rel(q) = (E(q)-q*E1)/q in 1e-4 Ha]:")
    mp_out = {}
    for f in mp_futs:
        rk, rs, mode, tag, g2_t, g1_t = f.result()
        m2_2, m3_2, m4_2 = [x * 1e4 for x in g2_t]
        m2_1, m3_1, m4_1 = [x * 1e4 for x in g1_t]
        b2 = min([(0.0, "q1"), (m2_2, "q2"), (m3_2, "q3"), (m4_2, "q4")])[1]
        b1 = min([(0.0, "q1"), (m2_1, "q2"), (m3_1, "q3"), (m4_1, "q4")])[1]
        mp_out[(rk, int(rs), mode)] = (b2, b1, (m2_2, m3_2, m4_2), (m2_1, m3_1, m4_1))
        print(f"  rd={rk:>4} rs={rs:5.1f} {mode:4s} {tag:9s} | g=2: q2={m2_2:+6.3f} q3={m3_2:+6.3f} q4={m4_2:+6.3f} [{b2}] | g=1: q2={m2_1:+6.3f} q3={m3_1:+6.3f} q4={m4_1:+6.3f} [{b1}]")
    assert mp_out[("inf", 70, "AnhG")][0] == "q2" and mp_out[("0.6", 75, "AnhG")][0] == "q2"
    assert mp_out[("0.6", 50, "Harm")][0] == "q2" and mp_out[("0.25", 120, "Harm")][0] == "q2"
    assert mp_out[("inf", 50, "AnhG")][0] == "q1" and mp_out[("0.6", 55, "AnhG")][0] == "q1"
    assert mp_out[("inf", 100, "AnhG")][0] == "q4" and mp_out[("0.6", 100, "AnhG")][0] == "q4"
    assert mp_out[("0.6", 75, "Harm")][1] == "q3" and mp_out[("inf", 50, "Harm")][1] == "q3", "Spin-polarized g=1 2D magic number q=3"

    # Collect & verify 4e
    tb = {}
    for f in tb_futs:
        rk, rs, val = f.result()
        tb.setdefault(rk, {})[int(rs)] = val

    print("\n4e. Single-polaron properties (d=inf, WITH J'_{4,i}):")
    for rs in (35, 50, 70, 100):
        v = tb["inf"][rs]
        print(f"  rs={rs:3d}: E1_kin={v['E1_min']:+.6f} Ha, m*/m_e={v['m_star']:.3f}, xi_spin={v['xi_spin']:.3f} a")

    # Build unified 2D PCHIP(u, log rs) interpolants used identically by BOTH Table A and Table B!
    e1_H, e1_Ag, e1_A0 = {}, {}, {}
    e1_H_map, e1_Ag_map = {}, {}
    for rk in rd_keys:
        c1 = fss_out[rk]["extrap"]["C1_q1"]; c32 = fss_out[rk]["extrap"]["C32_q1"]
        g_c1 = c1 / fss_out["inf"]["extrap"]["C1_q1"]
        e1_H[rk]  = [c1 / rs + c32 / (rs ** 1.5) + tb[rk][int(rs)]["E1_min"] for rs in rs_list]
        e1_Ag[rk] = [c1 / rs + c32 / (rs ** 1.5) + g_c1 * c2_single / (rs ** 2) + tb[rk][int(rs)]["E1_min"] for rs in rs_list]
        e1_A0[rk] = [c1 / rs + c32 / (rs ** 1.5) + c2_single / (rs ** 2) + tb[rk][int(rs)]["E1_min"] for rs in rs_list]
        e1_H_map[rk]  = {int(rs): e1_H[rk][j] for j, rs in enumerate(rs_list)}
        e1_Ag_map[rk] = {int(rs): e1_Ag[rk][j] for j, rs in enumerate(rs_list)}

    u_nodes = np.array([0.0, 1.0 / 2.0, 1.0 / 1.6, 1.0 / 1.4, 1.0 / 1.25])
    log_rs = np.log(np.array(rs_list))
    def make_2d_surface(getter):
        vals = np.array([[getter(rk, j) for j in range(len(rs_list))] for rk in rd_keys])
        u_interps = [PchipInterpolator(u_nodes, vals[:, j]) for j in range(len(rs_list))]
        def ev_scalar(u, rs):
            row = np.array([float(ui(u)) for ui in u_interps])
            return float(PchipInterpolator(log_rs, row)(np.log(rs)))
        def ev_vec(us, rs_a):
            M = np.column_stack([ui(us) for ui in u_interps])
            return np.array([float(PchipInterpolator(log_rs, M[i])(np.log(rs_a[i]))) for i in range(len(us))])
        def ev_fixed_u(u_val):
            row = np.array([float(ui(u_val)) for ui in u_interps])
            sp = PchipInterpolator(log_rs, row)
            return lambda r: float(sp(np.log(r)))
        return ev_scalar, ev_vec, ev_fixed_u

    f_e1H_s,  f_e1H,  f_e1H_u  = make_2d_surface(lambda rk, j: e1_H[rk][j])
    f_e1Ag_s, f_e1Ag, f_e1Ag_u = make_2d_surface(lambda rk, j: e1_Ag[rk][j])
    f_e1A0_s, f_e1A0, f_e1A0_u = make_2d_surface(lambda rk, j: e1_A0[rk][j])
    f_hs_s,   f_hs,   f_hs_u   = make_2d_surface(lambda rk, j: tb[rk][int(rs_list[j])]["harm_even"])
    f_hp_s,   f_hp,   f_hp_u   = make_2d_surface(lambda rk, j: tb[rk][int(rs_list[j])]["harm_odd"])
    f_ags_s,  f_ags,  f_ags_u  = make_2d_surface(lambda rk, j: tb[rk][int(rs_list[j])]["anhg_even"])
    f_agp_s,  f_agp,  f_agp_u  = make_2d_surface(lambda rk, j: tb[rk][int(rs_list[j])]["anhg_odd"])
    f_a0s_s,  f_a0s,  f_a0s_u  = make_2d_surface(lambda rk, j: tb[rk][int(rs_list[j])]["anh0_even"])

    # WC magnetic boundary r_F^{WC}(r_d) calibrated to Bernu et al. (2001) r_F(inf)=175
    me175 = get_matrix_elements(175.0, "inf", ins_out)
    c_cal = (2.0 * me175["J3"] - 2.0 * me175["J4"]) / me175["J2"]
    dome = m1["dome"]
    rd_d = np.array([x[0] for x in dome]); rs_d = np.array([x[1] for x in dome]); d_d = np.array([x[2] for x in dome])
    ord_rd = np.argsort(rd_d)

    def single_crossing_u(fn_u, u_val, is_mit=False):
        fn = fn_u(u_val)
        roots, vals = find_all_roots_brentq(fn, 30.0, 260.0, n_scan=300)
        if not roots:
            if is_mit:
                return np.inf if vals[0] < 0.0 else -1.0
            return -1.0 if vals[0] < 0.0 else np.inf
        return roots[0][0]

    print("\nTABLE A: Phase Boundaries at Fixed r_d = d / r_s (14x14 2-sublattice solver WITH J'_{4,i}, PCHIP+brentq)")
    print("  (H: harmonic c2=0; Ag: Candido c2(+1)=-0.925 Ha & fitted Delta c2=+1.03 Ha scaled by g(r_d); A0: unscreened g^0)")
    print(f"{'r_d':>5} | {'rmelt':>5} | {'rmit(H)':>7} {'rmit(Ag)':>8} {'rmit(A0)':>8} | {'BF(H,s)':>7} {'BF(H,p)':>7} | {'BF(Ag,s)':>8} {'BF(Ag,p)':>8} | {'BF(A0,s)':>8} | {'r_F^WC':>6}")
    tab_a = {}
    for idx_u, rk in enumerate(rd_keys):
        rd_v = np.inf if rk == "inf" else float(rk)
        u_v = float(u_nodes[idx_u])
        rm_h  = single_crossing_u(f_e1H_u,  u_v, is_mit=True)
        rm_ag = single_crossing_u(f_e1Ag_u, u_v, is_mit=True)
        rm_a0 = single_crossing_u(f_e1A0_u, u_v, is_mit=True)
        bf_hs  = single_crossing_u(f_hs_u,  u_v)
        bf_hp  = single_crossing_u(f_hp_u,  u_v)
        bf_ags = single_crossing_u(f_ags_u, u_v)
        bf_agp = single_crossing_u(f_agp_u, u_v)
        bf_a0s = single_crossing_u(f_a0s_u, u_v)
        rmelt = 30.1 if np.isinf(rd_v) else float(np.interp(rd_v, rd_d[ord_rd], rs_d[ord_rd]))
        def rf_fn(r):
            m = get_matrix_elements(r, rk, ins_out)
            return (c_cal * m["J2"] - 2.0 * m["J3"]) / m["J4"] + 2.0
        rF_roots, _ = find_all_roots_brentq(rf_fn, 30.0, 1200.0, n_scan=300)
        rF = rF_roots[0][0]
        tab_a[rk] = (rmelt, rm_h, rm_ag, rm_a0, bf_hs, bf_hp, bf_ags, bf_agp, bf_a0s, rF)
        def fm(v): return "<30.0" if v < 0 else (">260" if np.isinf(v) else f"{v:6.1f}")
        print(f"{rk:>5} | {rmelt:5.1f} | {fm(rm_h):>7} {fm(rm_ag):>8} {fm(rm_a0):>8} | {fm(bf_hs):>7} {fm(bf_hp):>7} | {fm(bf_ags):>8} {fm(bf_agp):>8} | {fm(bf_a0s):>8} | {rF:6.1f}")
        assert bf_hs < rmelt, f"Expected r_BF(H,s) < r_melt at rd={rk}"

    assert 68.0 < tab_a["inf"][1] < 78.0 and 82.0 < tab_a["inf"][2] < 95.0
    assert tab_a["0.25"][1] > tab_a["0.4"][1] > tab_a["0.6"][1] > tab_a["1.0"][1] > tab_a["inf"][1]
    assert tab_a["0.25"][6] > tab_a["0.4"][6] > tab_a["0.6"][6] > tab_a["1.0"][6] > tab_a["inf"][6]
    assert tab_a["0.25"][9] > 450.0

    # Compact 1D-glide q=+2 dipole crossing vs 2*(q=+1) at d=inf (with exact 1D Mathieu glide bound!)
    c1_2 = fss_out["inf"]["extrap"]["C1_q2"]; c32_2 = fss_out["inf"]["extrap"]["C32_q2"]
    gl_inf = ins_out["inf"]["dipole"]["glide_b2"]
    Vpn_rs_inf, Mgl_inf = gl_inf["V_bar"], gl_inf["M_eff"]
    a_lat = np.sqrt(2.0 * np.pi / np.sqrt(3.0))
    def mathieu_glide_gain(rs):
        Vpn = Vpn_rs_inf / rs; a_phys = a_lat * rs
        ms = np.arange(-25, 26)
        Hm = np.diag(((2.0 * np.pi * ms / a_phys) ** 2) / (2.0 * Mgl_inf) + 0.5 * Vpn)
        for jj in range(len(ms) - 1): Hm[jj, jj + 1] = Hm[jj + 1, jj] = -0.25 * Vpn
        e0_m = float(np.linalg.eigvalsh(Hm)[0])
        hw_half = 0.5 * (2.0 * np.pi / a_phys) * np.sqrt(Vpn / (2.0 * Mgl_inf))
        return e0_m, hw_half, hw_half - e0_m

    e0_m50, hw50, gain50 = mathieu_glide_gain(50.0)
    e0_m200, hw200, gain200 = mathieu_glide_gain(200.0)
    f_e1H_inf = f_e1H_u(0.0); f_e1Ag_inf = f_e1Ag_u(0.0)
    rs_dip_H = find_all_roots_brentq(lambda r: (c1_2 / r + c32_2 / (r ** 1.5)) - 2.0 * f_e1H_inf(r), 30.0, 260.0)[0][0][0]
    rs_dip_A = find_all_roots_brentq(lambda r: (c1_2 / r + c32_2 / (r ** 1.5) + c2_pair_tot / (r ** 2)) - 2.0 * f_e1Ag_inf(r), 30.0, 260.0)[0][0][0]
    rs_dip_H_m = find_all_roots_brentq(lambda r: (c1_2 / r + c32_2 / (r ** 1.5) - mathieu_glide_gain(r)[2]) - 2.0 * f_e1H_inf(r), 30.0, 260.0)[0][0][0]
    rs_dip_A_m = find_all_roots_brentq(lambda r: (c1_2 / r + c32_2 / (r ** 1.5) + c2_pair_tot / (r ** 2) - mathieu_glide_gain(r)[2]) - 2.0 * f_e1Ag_inf(r), 30.0, 260.0)[0][0][0]
    print(f"1D Mathieu glide bound (d=inf): rs=50: E0={e0_m50:.2e}, 0.5hw={hw50:.2e}, gain={gain50:.2e} Ha; rs=200: gain={gain200:.2e} Ha")
    print(f"Compact 1D-glide q=+2 dipole beats 2*(q=+1) at d=inf only for r_s > {rs_dip_H:.1f} (H) / {rs_dip_A:.1f} (A) [with full Mathieu gain: > {rs_dip_H_m:.1f} (H) / {rs_dip_A_m:.1f} (A)]")
    assert rs_dip_H > 180.0 and rs_dip_A > 200.0 and rs_dip_H_m > 170.0 and rs_dip_A_m > 195.0

    # Zero-clipping Table B (strictly inside r_d >= 0.25, r_s <= 260) using IDENTICAL PCHIP+brentq root finder!
    rs_tip = m1["rs_tip"]; up_m = rs_d <= rs_tip + 1e-9; lo_m = rs_d >= rs_tip - 1e-9
    ou = np.argsort(d_d[up_m]); ol = np.argsort(d_d[lo_m])

    print("\nTABLE B: Physical (r_s, d/a_B) Parity Map Inside the Single-Gate WC Dome (Zero-Clipping r_d>=0.25, PCHIP+brentq, WITH J'_{4,i})")
    print(f"{'d/a_B':>5} | {'WC Dome [r_hi,r_lo]':>19} | {'Ins(H)':>14} {'Ins(Ag)':>14} | {'(H,s)':>6} | {'(H,p)':>18} | {'(Ag,s)':>12} | {'(Ag,p)':>18} | {'(A0,s)':>18}")
    tab_b_inf = {}
    for dv in [np.inf, 120.0, 80.0, 60.0, 55.0, 50.0, 45.0, 35.0, 30.0, 28.0]:
        r_hi = 30.1 if np.isinf(dv) else float(np.interp(dv, d_d[up_m][ou], rs_d[up_m][ou]))
        r_lo = np.inf if (np.isinf(dv) or dv > np.max(d_d[lo_m])) else float(np.interp(dv, d_d[lo_m][ol], rs_d[lo_m][ol]))
        r_min_scan = max(r_hi, 30.0)
        r_max = min(r_lo, 4.0 * dv if np.isfinite(dv) else 260.0, 260.0)

        def make_slice(fn_s, fn_u):
            if np.isinf(dv):
                return fn_u(0.0)
            return lambda r: fn_s(1.0 / (1.0 + dv / r), r)

        def fmt_ins(fn_s, fn_u):
            sc = make_slice(fn_s, fn_u)
            roots, vals = find_all_roots_brentq(sc, r_min_scan, r_max, n_scan=300)
            if np.all(vals <= 0.0):
                return None, "NONE"
            r_enter = r_min_scan if vals[0] > 0.0 else roots[0][0]
            r_exit = np.inf if vals[-1] > 0.0 else roots[-1][0]
            hi_s = f">{r_max:.0f}" if np.isinf(r_exit) else f"{r_exit:.1f}"
            return (r_enter, r_exit), f"[{r_enter:.1f},{hi_s}]"

        def fmt_bf(fn_s, fn_u):
            sc = make_slice(fn_s, fn_u)
            roots, vals = find_all_roots_brentq(sc, r_min_scan, r_max, n_scan=300)
            if not roots:
                return [], ("ALL B" if vals[0] < 0.0 else "ALL F")
            return roots, ",".join(f"{r:.1f}({d})" for r, d in roots)

        dk = "inf" if np.isinf(dv) else f"{dv:.0f}"
        rlo_s = "inf" if np.isinf(r_lo) else f"{r_lo:.1f}"
        insH_r, s_insH   = fmt_ins(f_e1H_s,  f_e1H_u)
        insAg_r, s_insAg = fmt_ins(f_e1Ag_s, f_e1Ag_u)
        _, s_hs     = fmt_bf(f_hs_s,  f_hs_u)
        hp_r, s_hp  = fmt_bf(f_hp_s,  f_hp_u)
        ags_r, s_ags = fmt_bf(f_ags_s, f_ags_u)
        agp_r, s_agp = fmt_bf(f_agp_s, f_agp_u)
        a0s_r, s_a0s = fmt_bf(f_a0s_s, f_a0s_u)
        print(f"{dk:>5} | [{r_hi:4.1f},{rlo_s:>12}] | {s_insH:>14} {s_insAg:>14} | {s_hs:>6} | {s_hp:>18} | {s_ags:>12} | {s_agp:>18} | {s_a0s:>18}")
        assert s_hs == "ALL B", "Harmonic s-wave (H,s) is bound across the entire single-gate WC dome"
        if np.isinf(dv):
            tab_b_inf = {"rm_h": insH_r[0], "rm_ag": insAg_r[0], "hp": hp_r[0][0],
                         "ags": ags_r[0][0], "agp": agp_r[0][0], "a0s": a0s_r[0][0]}
        if dv in (28.0, 30.0):
            assert s_hp == "ALL F" and s_ags == "ALL F" and s_agp == "ALL F"

    # Strict Table A (rd=inf) == Table B (d=inf) consistency check!
    _, rm_h0, rm_ag0, _, _, bf_hp0, bf_ags0, bf_agp0, bf_a0s0, _ = tab_a["inf"]
    assert abs(tab_b_inf["rm_h"]  - rm_h0)   < 1e-6, "Table A/B mismatch in r_mit(H) at d=inf"
    assert abs(tab_b_inf["rm_ag"] - rm_ag0)  < 1e-6, "Table A/B mismatch in r_mit(Ag) at d=inf"
    assert abs(tab_b_inf["hp"]    - bf_hp0)  < 1e-6, "Table A/B mismatch in (H,p) at d=inf"
    assert abs(tab_b_inf["ags"]   - bf_ags0) < 1e-6, "Table A/B mismatch in (Ag,s) at d=inf"
    assert abs(tab_b_inf["agp"]   - bf_agp0) < 1e-6, "Table A/B mismatch in (Ag,p) at d=inf"
    assert abs(tab_b_inf["a0s"]   - bf_a0s0) < 1e-6, "Table A/B mismatch in (A0,s) at d=inf"

    # Critical gate distance d_c^ins below which the insulating WC island vanishes (brentq refined!)
    dc_ins = {}
    for label, fn_v in [("H", f_e1H), ("Ag", f_e1Ag)]:
        def max_e1_d(dv):
            r_hi = float(np.interp(dv, d_d[up_m][ou], rs_d[up_m][ou]))
            r_lo = float(np.interp(dv, d_d[lo_m][ol], rs_d[lo_m][ol]))
            r_max = min(r_lo, 4.0 * dv, 260.0)
            rg = np.linspace(max(r_hi, 30.0), r_max, 200)
            return float(np.max(fn_v(1.0 / (1.0 + dv / rg), rg)))
        dc_ins[label] = float(brentq(max_e1_d, 48.0, 65.0, xtol=1e-3))
    print(f"Insulating WC island vanishes below: d_c^ins(H) = {dc_ins['H']:.1f} a_B, d_c^ins(Ag) = {dc_ins['Ag']:.1f} a_B")
    assert 50.0 < dc_ins["H"] < 55.0 and 56.0 < dc_ins["Ag"] < 62.0

    # Dome-tip harmonic (H,s) vs PIMC-fitted anharmonic (Ag,s) binding energy comparison
    pts = [(28.0, 47.0), (30.0, 50.0), (np.inf, 35.0), (np.inf, 50.0)]
    us_p = np.array([0.0 if np.isinf(d) else 1.0 / (1.0 + d / r) for d, r in pts])
    rs_p = np.array([r for _, r in pts])
    ehs_p, eags_p = f_hs(us_p, rs_p), f_ags(us_p, rs_p)
    print("Dome-tip & near-melting s-wave binding bracket [E_bind(H,s) vs E_bind(Ag,s)]:")
    for (d, r), a_, b_ in zip(pts, ehs_p, eags_p):
        print(f"  d={d:5.1f}, rs={r:4.1f}: E_bind(H,s) = {a_:+.3e} Ha (bound), E_bind(Ag,s) = {b_:+.3e} Ha (unbound)")
        assert a_ < 0.0 and b_ > 0.0
    return tb, e1_H_map, e1_Ag_map


# =============================================================================
# MODULE 5: Mesoscopic Spivak-Kivelson Love Electrostatics & Energy Dominance
# =============================================================================

def conducting_disk_capacitance(R_over_d):
    if R_over_d == 0.0:
        return 2.0 / np.pi
    h = 2.0 / R_over_d
    n_panels = min(150, max(8, int(np.ceil(1.5 / h))))
    s0, w0 = roots_legendre(8 if n_panels > 40 else 16)
    edges = np.linspace(0.0, 1.0, n_panels + 1)
    x = np.concatenate([0.5 * (b - a) * s0 + 0.5 * (a + b) for a, b in zip(edges[:-1], edges[1:])])
    wx = np.concatenate([0.5 * (b - a) * w0 for a, b in zip(edges[:-1], edges[1:])])
    h2 = h * h
    K = (1.0 / np.pi) * (h / (h2 + (x[:, None] - x[None, :]) ** 2) + h / (h2 + (x[:, None] + x[None, :]) ** 2))
    f = np.linalg.solve(np.eye(len(x)) - K * wx[None, :], np.ones(len(x)))
    return float((2.0 / np.pi) * np.dot(wx, f))


def uniform_disk_es_factor(R_over_d):
    if R_over_d == 0.0:
        return 8.0 / (3.0 * np.pi)
    h = 2.0 / R_over_d
    def ig(th):
        st, ct = np.sin(th), np.cos(th); s = 2.0 * st
        return (4.0 / np.pi) * (0.5 * np.pi - th - st * ct) * (1.0 - s / np.sqrt(s * s + h * h)) * ct
    return float(quad(ig, 0.0, 0.5 * np.pi, epsabs=1e-13, epsrel=1e-13)[0])


def run_module_5(m1, tb, e1_H, e1_Ag):
    print("\n" + "=" * 78)
    print("MODULE 5: Mesoscopic Spivak-Kivelson Electrostatics, Lame-Love & Energy Dominance")
    print("=" * 78)
    # 5a. Exact Love Fredholm conducting disk & uniform disk asymptotics
    c100 = conducting_disk_capacitance(100.0)
    c200 = conducting_disk_capacitance(200.0)
    k100 = 25.0 + (np.log(8.0 * np.pi * 100.0) - 1.0) / (2.0 * np.pi)
    k200 = 50.0 + (np.log(8.0 * np.pi * 200.0) - 1.0) / (2.0 * np.pi)
    rel100 = abs(c100 - k100) / k100
    rel200 = abs(c200 - k200) / k200
    c_fr100 = np.exp(2.0 * np.pi * (c100 - 25.0) - np.log(100.0))
    c_fr200 = np.exp(2.0 * np.pi * (c200 - 50.0) - np.log(200.0))
    eu100 = uniform_disk_es_factor(100.0)
    eu_asy = 0.02 - (4.0 / (np.pi * 1e4)) * (np.log(400.0) - 0.5)
    print(f"Love Fredholm (R/d=100): C/R={c100:.7f} vs Kirchhoff={k100:.7f} (rel={rel100:.2e}); R/d=200: C/R={c200:.7f} vs Kir={k200:.7f} (rel={rel200:.2e})")
    print(f"  Fringing constant convergence -> 8*pi/e={8*np.pi/np.e:.5f}: c_cond(100)={c_fr100:.5f}, c_cond(200)={c_fr200:.5f}")
    print(f"Uniform disk  (R/d=100): F_unif={eu100:.9f} vs asymptote={eu_asy:.9f} (rel err={abs(eu100-eu_asy)/eu100:.2e})")
    assert rel100 < 7e-4 and rel200 < 2.5e-4 and c_fr200 < c_fr100
    assert abs(eu100 - eu_asy) / eu100 < 5e-5

    # 5b. QMC bulk equations of state (Drummond & Needs 2009 Table I; Azadi et al. 2024 Table V)
    def e_wc_af(rs):
        return -1.106103 / rs + 0.814 / rs ** 1.5 + 0.2662977 / rs ** 2 - 2.63286 / rs ** 2.5 + 6.246358 / rs ** 3
    def mu_of(ef, r):
        h = 1e-4 * r
        return ef(r) - 0.5 * r * (ef(r + h) - ef(r - h)) / (2.0 * h)

    rs_dn = np.array([20.0, 25.0, 30.0, 35.0, 40.0])
    cs_dn = CubicSpline(rs_dn, rs_dn * np.array([-4.6305, -3.7774, -3.1926, -2.7665, -2.4416]) * 1e-2)
    e_pm_dn = lambda r: float(cs_dn(r) / r)
    rsc_dn = brentq(lambda r: e_pm_dn(r) - e_wc_af(r), 28.0, 36.0)
    dmu_dn = mu_of(e_wc_af, rsc_dn) - mu_of(e_pm_dn, rsc_dn)

    # Spline Azadi et al. (2024) Table V on the clean [20..40] grid (matching DN09 Table I;
    # avoids the dropped-zero typo -0.06138 at r_s=15 vs. Supplemental Table I N=62..242 -> -0.060138)
    rs_az = np.array([20.0, 25.0, 30.0, 35.0, 40.0])
    cs_az = CubicSpline(rs_az, rs_az * np.array([-0.046388, -0.037807, -0.0319383, -0.0276718, -0.0244226]))
    e_pm_az = lambda r: float(cs_az(r) / r)
    rsc_az = brentq(lambda r: e_pm_az(r) - e_wc_af(r), 30.0, 40.0)
    dmu_az = mu_of(e_wc_af, rsc_az) - mu_of(e_pm_az, rsc_az)
    print(f"QMC FL-WC crossing: DN09 r_s^c={rsc_dn:.2f}, dmu={dmu_dn:.3e} Ha; Azadi24 r_s^c={rsc_az:.2f}, dmu={dmu_az:.3e} Ha")
    assert 30.5 < rsc_dn < 32.0 and 3.0e-5 < dmu_dn < 4.5e-5
    assert 34.0 < rsc_az < 36.0 and 2.8e-5 < dmu_az < 3.8e-5

    # 5c. Macroscopic droplet excess charge at R=d and R(q=1) (using QMC FL inverse compressibility chi_FL^-1)
    nc = 1.0 / (np.pi * rsc_dn ** 2)
    h_r = 1e-3 * rsc_dn
    chi_inv = -0.5 * np.pi * (rsc_dn ** 3) * (mu_of(e_pm_dn, rsc_dn + h_r) - mu_of(e_pm_dn, rsc_dn - h_r)) / (2.0 * h_r)
    for d in (30.0, 50.0, 100.0):
        dn = dmu_dn / (4.0 * np.pi * d + chi_inv)
        q_d = np.pi * d * d * dn
        R1 = np.sqrt(1.0 / (np.pi * dn))
        N1 = np.pi * R1 * R1 * nc
        print(f"SK droplet (d={d:5.1f} a_B): Delta_n/n_c={dn/nc:.2e}, q(R=d)={q_d:.3e}, R(q=1)={R1:.0f} a_B ({R1/d:.1f} d), N_drop(q=1)={N1:.0f}")
        assert q_d < 2e-3 and N1 > 1000.0

    # 5d. Grand-canonical energy dominance for BOTH harmonic (c2=0) AND Candido single-CI anharmonic (c2=-0.925 Ha)!
    print("Grand-canonical energy dominance at d=inf (WITH J'_{4,i}):")
    for lbl, grid in [("Harmonic baseline (c2=0)   ", e1_H), ("Candido anh. (c2=-0.925 Ha)", e1_Ag)]:
        mu35 = grid["inf"][35]; mu50 = grid["inf"][50]
        r35_dn, r50_dn = abs(mu35) / dmu_dn, abs(mu50) / dmu_dn
        r35_az, r50_az = abs(mu35) / dmu_az, abs(mu50) / dmu_az
        print(f"  {lbl}: rs=35: {mu35:+.3e} Ha ({r35_dn:4.1f}x DN, {r35_az:4.1f}x Az); rs=50: {mu50:+.3e} Ha ({r50_dn:4.1f}x DN, {r50_az:4.1f}x Az)")
        assert r35_dn > 35.0 and r50_dn > 11.0

    # 5e. Exact 2D Bessel shell magic numbers (g=1)
    eigs_g1 = sorted(float(z * z) for m in range(10) for z in jn_zeros(m, 4) for _ in range(1 if m == 0 else 2))
    s_g1 = np.cumsum(eigs_g1[:6])
    print("2D disk Bessel magic-number scaling sqrt(Sigma(q))/q (g=1): " +
          ", ".join([f"q={q}:{np.sqrt(s_g1[q-1])/q:.3f}" for q in range(1, 7)]))
    assert np.sqrt(s_g1[2]) / 3.0 < np.sqrt(s_g1[1]) / 2.0 < np.sqrt(s_g1[0])


def main():
    t0 = time.time()
    print("Verifying PC-008697 (PC-8697): Exchange statistics of mobile liquid droplets in a gated WC")
    m1 = run_module_1()
    with ProcessPoolExecutor(max_workers=16) as ex:
        t1 = time.time()
        fss_out, pair_out, mq_res = run_module_2(ex)
        print(f"[Module 2 time: {time.time() - t1:.1f}s]", flush=True)
        t2 = time.time()
        ins_out = run_module_3(ex, fss_out)
        print(f"[Module 3 time: {time.time() - t2:.1f}s]", flush=True)
        t3 = time.time()
        tb, e1_H, e1_Ag = run_module_4(ex, m1, fss_out, pair_out, mq_res, ins_out)
        print(f"[Module 4 time: {time.time() - t3:.1f}s]", flush=True)
    run_module_5(m1, tb, e1_H, e1_Ag)
    print("\n" + "=" * 78)
    print(f"ALL 5 VERIFICATION MODULES PASSED CLEANLY IN {time.time() - t0:.1f}s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
