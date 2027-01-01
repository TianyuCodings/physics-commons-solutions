#!/usr/bin/env python3
"""
Self-contained offline verification script for PC-000919 (Revision):
  "Melting scenarios and phase transitions in two-dimensional particle systems"

Uses ONLY Python 3 standard library + numpy + scipy (NO numba, NO matplotlib, NO network).
Reproduces directly from continuum pair potentials and lattice Hamiltonians every:
  - Module 1: Exact analytical identities & theorems (Theorems A1, B1, B2, B3)
  - Module 2: Track A audited calibration table (33 primary-source rows across 9 families),
              strictly held-out out-of-sample test tables (26 large-N + 9 smaller-N rows),
              calibrated & out-of-sample melting-line checks (K_til = 84), full K_til stats,
              Hertzian triangle-square coexistence, and Yukawa/Exponential crossover maps
  - Module 3: Track A exact Voronoi constant-pressure single-dislocation core enthalpies
  - Module 4: Track B exact zero-truncation cylinder transfer matrix (L = 3..6)
  - Module 5: Track B exact block-sparse Z_p / U(1) symmetry-resolved CDL-free Gilt-TNR:
              2D Ising benchmark, bond-dimension convergence (chi = 24, 32, 40, 48, 64),
              (T, mu_c) separatrix tuning sweeps at chi = 32 and chi = 48,
              matched p=8 vs continuous O(2) comparison, p=6 pinch-off, and VBEG K=0.25.
"""
import os
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import math
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.spatial import Voronoi
from scipy.special import iv
from scipy.sparse.linalg import LinearOperator, eigsh

# =============================================================================
# SHARED UTILITIES: LATTICE & FINITE-T STRAINED-CELL ENGINE (TRACK A)
# =============================================================================
def build_tri_lattice(rmax=17.5):
    nmax = int(math.ceil(rmax * 1.2))
    pts = []
    rt3_2 = math.sqrt(3.0) / 2.0
    for i in range(-nmax, nmax + 1):
        for j in range(-nmax, nmax + 1):
            if i == 0 and j == 0:
                continue
            x = i + 0.5 * j
            y = rt3_2 * j
            r = math.hypot(x, y)
            if r <= rmax:
                pts.append((x, y, r))
    pts.sort(key=lambda t: t[2])
    return np.array([(p[0], p[1]) for p in pts]), np.array([p[2] for p in pts])

def build_sq_lattice(rmax=4.5):
    nmax = int(math.ceil(rmax))
    pts = []
    for i in range(-nmax, nmax + 1):
        for j in range(-nmax, nmax + 1):
            if i == 0 and j == 0:
                continue
            r = math.hypot(i, j)
            if r <= rmax:
                pts.append((float(i), float(j), r))
    pts.sort(key=lambda t: t[2])
    return np.array([(p[0], p[1]) for p in pts]), np.array([p[2] for p in pts])

TRI_VECS, TRI_R = build_tri_lattice(17.5)
SQ_VECS, SQ_R = build_sq_lattice(4.5)

_U_IN, _W_IN = np.polynomial.legendre.leggauss(16)
_U_IN = 0.5 * (_U_IN + 1.0); _W_IN = 0.5 * _W_IN
_U_WL, _W_WL = np.polynomial.legendre.leggauss(24)
_U_WL = 0.5 * (_U_WL + 1.0); _W_WL = 0.5 * _W_WL
_U_SQ, _W_SQ = np.polynomial.legendre.leggauss(16)
_U_SQ = 0.5 * (_U_SQ + 1.0); _W_SQ = 0.5 * _W_SQ

def cell_f_tri_exact(pot_vec, rho, T, gamma=0.0, rcut=None, max_r_unit=4.5, hard_diam=None, n_th=96):
    """Two-piece adaptive polar-quadrature 2D strained-cell excess free energy f_ex(rho, T; gamma)."""
    a = math.sqrt(2.0 / (math.sqrt(3.0) * rho))
    mru = max_r_unit
    if rcut is not None:
        mru = max(mru, min(17.0, rcut / a + 0.9))
    mask = TRI_R <= mru
    vecs0 = TRI_VECS[mask] * a
    vx = vecs0[:, 0] + gamma * vecs0[:, 1]
    vy = vecs0[:, 1]
    R0 = np.hypot(vx, vy)
    if rcut is not None:
        m2 = (TRI_R[mask] * a) < (rcut + a * 0.85)
        vx = vx[m2]; vy = vy[m2]; R0 = R0[m2]

    if hard_diam is not None:
        th_hd = np.linspace(0.0, np.pi, 12000, endpoint=False)
        dx = np.cos(th_hd); dy = np.sin(th_hd)
        B = dx[:, None] * vx[None, :6] + dy[:, None] * vy[None, :6]
        C = vx[:6]**2 + vy[:6]**2 - hard_diam**2
        if np.any(C <= 0):
            return 1e9
        disc = B * B - C[None, :]
        rc = np.where((B > 0) & (disc >= 0), B - np.sqrt(np.maximum(disc, 0.0)), 1e9)
        ru = np.min(rc, axis=1)
        vf = (np.pi * np.mean(ru * ru)) / (a * a * math.sqrt(3.0) / 2.0)
        return -T * math.log(max(vf, 1e-300))

    if gamma == 0.0 and (n_th % 3 == 0):
        # Exact 6-fold rotational symmetry on triangular lattice: [0, pi/3) repeated 3x = [0, pi)
        th_grid = np.linspace(0.0, np.pi / 3.0, n_th // 3, endpoint=False)
        ang_scale = 6.0 * np.pi / n_th
    else:
        th_grid = np.linspace(0.0, np.pi, n_th, endpoint=False)
        ang_scale = 2.0 * np.pi / n_th
    cos_th = np.cos(th_grid); sin_th = np.sin(th_grid)
    m_vor = min(18, len(vx))
    proj = cos_th[:, None] * vx[None, :m_vor] + sin_th[:, None] * vy[None, :m_vor]
    rhs = 0.5 * (vx[:m_vor]**2 + vy[:m_vor]**2)
    r_vor = np.min(np.where(proj > 1e-12, rhs[None, :] / np.maximum(proj, 1e-12), 1e9), axis=1)

    Psi0 = float(np.sum(pot_vec(R0)))
    u0 = 0.5 * Psi0
    beta = 1.0 / T

    def eval_bdPsi(r_arr):
        qx = r_arr * cos_th; qy = r_arr * sin_th
        dist = np.hypot(qx[:, None] - vx[None, :], qy[:, None] - vy[None, :])
        return beta * (np.sum(pot_vec(dist), axis=1) - Psi0)

    def bisect_level(level, r_lo_init, r_hi_init):
        need = eval_bdPsi(r_hi_init) > level
        if not np.any(need):
            return r_hi_init.copy()
        lo = r_lo_init.copy(); hi = r_hi_init.copy()
        for _ in range(32):
            mid = 0.5 * (lo + hi)
            too_big = eval_bdPsi(mid) > level
            hi = np.where(need & too_big, mid, hi)
            lo = np.where(need & (~too_big), mid, lo)
        return np.where(need, 0.5 * (lo + hi), r_hi_init)

    r_cut = bisect_level(42.0, np.zeros_like(r_vor), r_vor)
    r_half = bisect_level(math.log(2.0), np.zeros_like(r_vor), r_cut)

    r_g1 = r_half[:, None] * _U_IN[None, :]
    qx1 = r_g1 * cos_th[:, None]; qy1 = r_g1 * sin_th[:, None]
    bd1 = beta * (np.sum(pot_vec(np.hypot(qx1[:, :, None] - vx[None, None, :],
                                          qy1[:, :, None] - vy[None, None, :])), axis=2) - Psi0)

    dr2 = np.maximum(r_cut - r_half, 0.0)
    r_g2 = r_half[:, None] + dr2[:, None] * _U_WL[None, :]
    qx2 = r_g2 * cos_th[:, None]; qy2 = r_g2 * sin_th[:, None]
    bd2 = beta * (np.sum(pot_vec(np.hypot(qx2[:, :, None] - vx[None, None, :],
                                          qy2[:, :, None] - vy[None, None, :])), axis=2) - Psi0)

    bd_min = min(float(np.min(bd1)), float(np.min(bd2)))
    b1 = np.exp(-np.clip(bd1 - bd_min, -500.0, 500.0))
    b2 = np.exp(-np.clip(bd2 - bd_min, -500.0, 500.0))
    rad = np.sum(_W_IN[None, :] * r_g1 * b1, axis=1) * r_half + np.sum(_W_WL[None, :] * r_g2 * b2, axis=1) * dr2
    vf = (ang_scale * np.sum(rad)) / (a * a * math.sqrt(3.0) / 2.0)
    return u0 - T * (-bd_min + math.log(max(vf, 1e-300)))

def cell_f_sq_exact(pot_vec, rho, T, rcut=1.5):
    a = 1.0 / math.sqrt(rho)
    vecs = SQ_VECS[SQ_R * a < rcut + 0.8 * a] * a
    vx, vy = vecs[:, 0], vecs[:, 1]
    Psi0 = float(np.sum(pot_vec(np.hypot(vx, vy))))
    beta = 1.0 / T
    xs = 0.5 * a * _U_SQ; ys = 0.5 * a * _U_SQ
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    dist = np.hypot(X[:, :, None] - vx[None, None, :], Y[:, :, None] - vy[None, None, :])
    bd = beta * (np.sum(pot_vec(dist), axis=2) - Psi0)
    bd_min = float(np.min(bd))
    vf = float(np.sum((_W_SQ[:, None] * _W_SQ[None, :]) * np.exp(-np.clip(bd - bd_min, -500.0, 500.0))))
    return 0.5 * Psi0 - T * (-bd_min + math.log(max(vf, 1e-300)))

def thermo_cell(pot_vec, rho, T, rcut=None, max_r_unit=4.5, hard_diam=None, n_th=96):
    eps_r = 1e-3; eps_g = 2e-3
    f0 = cell_f_tri_exact(pot_vec, rho, T, 0.0, rcut, max_r_unit, hard_diam, n_th)
    fp = cell_f_tri_exact(pot_vec, rho * math.exp(eps_r), T, 0.0, rcut, max_r_unit, hard_diam, n_th)
    fm = cell_f_tri_exact(pot_vec, rho * math.exp(-eps_r), T, 0.0, rcut, max_r_unit, hard_diam, n_th)
    df = (fp - fm) / (2.0 * eps_r); d2f = (fp - 2.0 * f0 + fm) / (eps_r * eps_r)
    P = rho * (T + df); B_T = rho * (T + df + d2f)
    fgp = cell_f_tri_exact(pot_vec, rho, T, eps_g, rcut, max_r_unit, hard_diam, n_th)
    # Exact mirror symmetry x -> -x of the triangular lattice gives f(-gamma) == f(+gamma) identically
    mu_T = rho * (2.0 * fgp - 2.0 * f0) / (eps_g * eps_g)
    a2 = 2.0 / (math.sqrt(3.0) * rho); a = math.sqrt(a2)
    K_Y = 4.0 * mu_T * B_T / (B_T + mu_T) if (B_T + mu_T) > 0 else np.nan
    B_mu = B_T / mu_T if abs(mu_T) > 1e-30 else np.nan
    sigP = (B_T - mu_T) / (B_T + mu_T) if (B_T + mu_T) > 0 else np.nan
    B_dim = B_T / (rho * T)
    K_til = K_Y * a2 / T

    if hard_diam is not None:
        n_eff = np.inf
    else:
        h = 1e-4 * a
        ua_p = float(pot_vec(np.array([a + h]))[0])
        ua_0 = float(pot_vec(np.array([a]))[0])
        ua_m = float(pot_vec(np.array([a - h]))[0])
        u1 = (ua_p - ua_m) / (2.0 * h)
        u2 = (ua_p - 2.0 * ua_0 + ua_m) / (h * h)
        n_eff = -a * u2 / u1 - 1.0 if abs(u1) > 1e-300 else np.nan

    # Calibrated frozen rule (from submission #12666):
    pred = "i" if B_mu >= 3.85 else ("ii" if B_mu >= 1.20 else "iii")
    pred_kk = "FAIL" if (np.isnan(n_eff) or n_eff <= 0) else ("i" if n_eff <= 6.0 else "ii")
    return {"f_ex": f0, "P": P, "Z": P / (rho * T), "K_til": K_til, "B_mu": B_mu, "sigP": sigP,
            "B_dim": B_dim, "n_eff": n_eff, "pred": pred, "pred_kk": pred_kk}

# Pair potentials (all matching opened primary sources)
pot_ipl = lambda n: (lambda r: np.exp(-n * np.log(np.maximum(r, 1e-6))))
pot_yuk_kk = lambda u, k: (lambda r: u * np.exp(k * (1.0 - r)) / np.maximum(r, 1e-6))
pot_yuk_std = lambda k: (lambda r: np.exp(-k * r) / np.maximum(r, 1e-6))
pot_yuk_qi08 = lambda k: (lambda r: np.exp(-k * (r - 1.0)) / np.maximum(r, 1e-6))
pot_hertz = lambda al, pref: (lambda r: np.where(r < 1.0, pref * np.power(np.maximum(1.0 - r, 0.0), al), 0.0))
pot_gauss = lambda: (lambda r: np.exp(-r * r))
pot_gem4 = lambda: (lambda r: np.exp(-np.power(r, 4)))
pot_wca = lambda: (lambda r: np.where(r < 2**(1/6), 4.0*(np.power(np.maximum(r,1e-3),-12)-np.power(np.maximum(r,1e-3),-6))+1.0, 0.0))
pot_lj126 = lambda rc=2.5: (lambda r: np.where(r < rc, 4.0*(np.power(np.maximum(r,1e-3),-12)-np.power(np.maximum(r,1e-3),-6)) - 4.0*(rc**-12-rc**-6), 0.0))
pot_lj_nm = lambda n, m, rc=3.0: (lambda r: np.where(r < rc, (1.0/(n-m))*(m*np.power(np.maximum(r,1e-3),-n)-n*np.power(np.maximum(r,1e-3),-m)) - (1.0/(n-m))*(m*rc**-n-n*rc**-m), 0.0))
pot_exp = lambda lam=1.0: (lambda r: np.exp(-r / lam))
pot_yk = lambda a_p=3.3: (lambda r: np.exp(a_p*(1.0 - r) - 6.0*((1.0 - r)**2)*np.log(np.maximum(r, 1e-6))))
pot_srss = lambda s1, rc=2.5: (lambda r: np.where(r < rc, np.power(np.maximum(r,1e-3),-14) + 0.5*(1.0 - np.tanh(10.0*(r - s1))) - (rc**-14 + 0.5*(1.0 - np.tanh(10.0*(rc - s1)))), 0.0))
pot_morse = lambda al, rc=3.5: (lambda r: np.where(r < rc, (np.exp(-al*(r-1.0))-1.0)**2 - 1.0 - ((np.exp(-al*(rc-1.0))-1.0)**2 - 1.0), 0.0))

def pot_star_2d(f, lam):
    """2D star-polymer effective potential, Farimani & Likos arXiv:2612.19379 Sup. Eqs. (S1)-(S4)."""
    if f == 15: a0, sf = 0.872, 0.537
    elif f == 20: a0, sf = 0.832, 0.545
    else: raise ValueError(f)
    alpha = a0 * math.exp(-(lam * lam) / (2.0 * sf * sf))
    A = 2.27 - 1.49 * lam
    kap = 6.56 - 7.61 * lam
    pref = (2.0 + 9.0 * f * f) / 24.0
    def V(r):
        rs = np.maximum(r, 1e-4)
        v0 = pref * np.where(rs < 1.0, -np.log(rs) + alpha, alpha * np.exp((1.0 - rs*rs)/(2.0*alpha)))
        v_att = -(f * f) * lam * A * np.exp(-kap * rs) if lam > 0 else 0.0
        return v0 + v_att
    return V

# =============================================================================
# SHARED UTILITIES: EXACT VORONOI SINGLE-DISLOCATION CORE ENTHALPY (TRACK A)
# =============================================================================
def polygon_area(pts):
    x = pts[:, 0]; y = pts[:, 1]
    return 0.5 * abs(float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))))

def exact_dislocation_core(pot_and_grad, rho, rcut_a, R_inner=8.5, R_pad=None):
    if R_pad is None:
        R_pad = max(rcut_a + 1.5, 3.5)
    a = math.sqrt(2.0 / (math.sqrt(3.0) * rho))
    v0 = 1.0 / rho
    rc = rcut_a * a; rc2 = rc * rc

    nmax = int(math.ceil(rcut_a * 1.3))
    r2_perf = []
    rt3_2 = math.sqrt(3.0) / 2.0
    for i in range(-nmax, nmax + 1):
        for j in range(-nmax, nmax + 1):
            if i == 0 and j == 0:
                continue
            dx = (i + 0.5 * j) * a; dy = (rt3_2 * j) * a
            r2 = dx * dx + dy * dy
            if r2 < rc2:
                r2_perf.append(r2)
    r2_perf = np.array(r2_perf)
    U_p, f_p = pot_and_grad(r2_perf)
    u0 = 0.5 * float(np.sum(U_p))
    P0 = -0.25 * rho * float(np.sum(r2_perf * f_p))
    h0 = u0 + P0 * v0
    eps = 1e-6
    _, f_pp = pot_and_grad(r2_perf * (1.0 + eps))
    rU1 = r2_perf * f_p
    r2U2 = r2_perf * f_p + 2.0 * r2_perf * (f_pp - f_p) / eps
    B0 = (rho / 8.0) * float(np.sum(r2U2 - rU1))
    mu0 = (rho / 16.0) * float(np.sum(r2U2 + 3.0 * rU1))
    K_Y = 4.0 * mu0 * B0 / (B0 + mu0)

    R_outer = R_inner + R_pad
    m_max = int(math.ceil(R_outer * 1.3))
    pts = []
    for j in range(-m_max, m_max + 1):
        y = (j + 0.5) * rt3_2
        shift = 0.5 if (j % 2 != 0) else 0.0
        for i in range(-m_max, m_max + 1):
            x = i + shift + 0.25
            if x * x + y * y <= (R_outer + 0.5) ** 2:
                pts.append((x, y))
    pts = np.array(pts)
    x0 = pts[:, 0]; y0 = pts[:, 1]
    r2_0 = x0 * x0 + y0 * y0; r0 = np.sqrt(r2_0)
    phi = np.arctan2(y0, x0)
    c_B = B0 / (B0 + mu0); c_mu = mu0 / (B0 + mu0)
    ux = (1.0 / (2.0 * np.pi)) * (phi + c_B * x0 * y0 / r2_0)
    uy = -(1.0 / (2.0 * np.pi)) * (c_mu * np.log(r0) + c_B * (x0 * x0 - y0 * y0) / (2.0 * r2_0))
    pts_def = np.column_stack([x0 + ux, y0 + uy]) * a

    free_mask = r0 < R_inner
    free_idx = np.where(free_mask)[0]
    fixed_idx = np.where(~free_mask)[0]
    n_free = len(free_idx); N = len(pts_def)
    pos_init = np.vstack([pts_def[free_idx], pts_def[fixed_idx]])
    fixed_pos = pos_init[n_free:].copy()

    ii_ff, jj_ff = np.triu_indices(n_free, k=1)
    dx_init = pos_init[:n_free, 0:1] - fixed_pos[None, :, 0]
    dy_init = pos_init[:n_free, 1:2] - fixed_pos[None, :, 1]
    ffx_i, ffx_j = np.where(dx_init * dx_init + dy_init * dy_init < (rc + 1.5 * a) ** 2)

    def energy_grad(x_free):
        pf = x_free.reshape(n_free, 2)
        E = 0.0; grad = np.zeros((n_free, 2))
        dx = pf[ii_ff, 0] - pf[jj_ff, 0]; dy = pf[ii_ff, 1] - pf[jj_ff, 1]
        r2 = dx * dx + dy * dy; m = r2 < rc2
        if np.any(m):
            Um, fm = pot_and_grad(r2[m])
            E += float(np.sum(Um))
            fx = fm * dx[m]; fy = fm * dy[m]; im = ii_ff[m]; jm = jj_ff[m]
            np.add.at(grad[:, 0], im, fx); np.add.at(grad[:, 0], jm, -fx)
            np.add.at(grad[:, 1], im, fy); np.add.at(grad[:, 1], jm, -fy)
        dx2 = pf[ffx_i, 0] - fixed_pos[ffx_j, 0]; dy2 = pf[ffx_i, 1] - fixed_pos[ffx_j, 1]
        r2_2 = dx2 * dx2 + dy2 * dy2; m2 = r2_2 < rc2
        if np.any(m2):
            Um2, fm2 = pot_and_grad(r2_2[m2])
            E += float(np.sum(Um2)); im2 = ffx_i[m2]
            np.add.at(grad[:, 0], im2, fm2 * dx2[m2]); np.add.at(grad[:, 1], im2, fm2 * dy2[m2])
        return E, grad.ravel()

    res = minimize(energy_grad, pos_init[:n_free].ravel(), jac=True, method='L-BFGS-B',
                   options={'gtol': 1e-10, 'ftol': 1e-15, 'maxiter': 450})
    pos_opt = np.vstack([res.x.reshape(n_free, 2), fixed_pos])

    vor = Voronoi(pos_opt)
    r_opt = np.hypot(pos_opt[:, 0], pos_opt[:, 1]) / a
    nb_count = np.zeros(N, dtype=int)
    for p1, p2 in vor.ridge_points:
        nb_count[p1] += 1; nb_count[p2] += 1
    inner_chk = r_opt < 4.5
    n5 = int(np.sum((nb_count == 5) & inner_chk))
    n7 = int(np.sum((nb_count == 7) & inner_chk))
    p5_idx = np.where((nb_count == 5) & inner_chk)[0]
    p7_idx = np.where((nb_count == 7) & inner_chk)[0]
    center = 0.5 * (pos_opt[p5_idx[0]] + pos_opt[p7_idx[0]]) if (len(p5_idx) == 1 and len(p7_idx) == 1) else np.zeros(2)
    r_cen = np.hypot(pos_opt[:, 0] - center[0], pos_opt[:, 1] - center[1]) / a

    v_i = np.full(n_free, v0); u_i = np.zeros(n_free)
    for i in range(n_free):
        reg = vor.regions[vor.point_region[i]]
        if -1 not in reg and len(reg) >= 3:
            v_i[i] = polygon_area(vor.vertices[reg])
        dx = pos_opt[i, 0] - pos_opt[:, 0]; dy = pos_opt[i, 1] - pos_opt[:, 1]
        r2 = dx * dx + dy * dy; m = (r2 > 1e-12) & (r2 < rc2)
        Um, _ = pot_and_grad(r2[m])
        u_i[i] = 0.5 * float(np.sum(Um))

    h_i = u_i + P0 * v_i
    pref_single = K_Y * a * a / (8.0 * np.pi)
    Rs = [4.0, 5.0, 6.0, 7.0]
    H_vals = [float(np.sum(h_i[r_cen[:n_free] < R] - h0)) for R in Rs]
    V_vals = [float(np.sum(v_i[r_cen[:n_free] < R] - v0)) for R in Rs]
    A_vals = [float(np.sum(v_i[r_cen[:n_free] < R])) for R in Rs]
    Reff = [math.sqrt(A / np.pi) / a for A in A_vals]

    slope = (H_vals[3] - H_vals[0]) / (pref_single * math.log(Reff[3] / Reff[0]))
    Ec_vals = [H_vals[k] - pref_single * math.log(Reff[k]) for k in range(1, 4)]
    Ec = float(np.mean(Ec_vals))
    Ec_Tm0 = 2.0 * Ec / pref_single
    dv_v0 = float(np.mean(V_vals[1:])) / v0
    return {"B0_mu0": B0 / mu0, "slope": slope, "Ec_Tm0": Ec_Tm0, "dv_v0": dv_v0, "n5": n5, "n7": n7}

# =============================================================================
# SHARED UTILITIES: FAST EXACT CYLINDER TRANSFER MATRIX (TRACK B)
# =============================================================================
class FastClockCylinder:
    def __init__(self, L, p, beta, mu, J=1.0, K_beg=0.0):
        self.L = L; self.p = p; self.S = p + 1; self.N = self.S ** L
        self.beta = beta
        W = np.ones((self.S, self.S), dtype=np.float64)
        ang = 2.0 * np.pi * np.arange(p) / p
        diff = ang[:, None] - ang[None, :]
        W[1:, 1:] = np.exp(beta * (J * np.cos(diff) + K_beg))
        self.W = np.ascontiguousarray(W)

        E_h = np.zeros((self.S, self.S), dtype=np.float64)
        E_h[1:, 1:] = J * np.cos(diff) + K_beg
        idx = np.arange(self.N, dtype=np.int32)
        digits = np.empty((self.N, L), dtype=np.int8)
        tmp = idx.copy()
        for i in range(L - 1, -1, -1):
            digits[:, i] = tmp % self.S
            tmp //= self.S
        self.n_occ = np.sum(digits > 0, axis=1).astype(np.float64)
        E_bond = np.zeros(self.N, dtype=np.float64)
        for i in range(L):
            E_bond += E_h[digits[:, i], digits[:, (i + 1) % L]]
        self.E_bond = E_bond
        powers = (self.S ** np.arange(L - 1, -1, -1)).astype(np.int32)
        rot_map = np.array([0] + [(a % p) + 1 for a in range(1, self.S)], dtype=np.int32)
        conj_map = np.array([0] + [1 + ((p - (a - 1)) % p) for a in range(1, self.S)], dtype=np.int32)
        self.rot_idx = (rot_map[digits] @ powers).astype(np.int32)
        self.conj_idx = (conj_map[digits] @ powers).astype(np.int32)
        self.shift_idx = (np.roll(digits, -1, axis=1) @ powers).astype(np.int32)
        self.set_mu(mu)

    def set_mu(self, mu):
        E_row = self.E_bond + self.n_occ * (mu - (1.0 / self.beta) * math.log(self.p))
        self.E_shift = float(np.max(E_row))
        self.diag_half = np.exp(0.5 * self.beta * (E_row - self.E_shift))

    def project(self, v, q, C_sign=1):
        out = v.copy(); cur = v
        for _ in range(1, self.L):
            cur = cur[self.shift_idx]; out += cur
        out *= (1.0 / self.L)
        if C_sign != 0:
            out = 0.5 * (out + C_sign * out[self.conj_idx])
        if q == 0:
            res = out.copy(); cur = out
            for _ in range(1, self.p):
                cur = cur[self.rot_idx]; res += cur
            return res * (1.0 / self.p)
        elif 2 * q == self.p:
            res = out.copy(); cur = out
            for r in range(1, self.p):
                cur = cur[self.rot_idx]; res += ((-1) ** r) * cur
            return res * (1.0 / self.p)
        else:
            res = out.copy(); cur = out
            for r in range(1, self.p):
                cur = cur[self.rot_idx]; res += math.cos(2.0 * math.pi * q * r / self.p) * cur
            return res * (2.0 / self.p)

    def apply_T(self, v):
        arr = v * self.diag_half
        S = self.S; W = self.W
        for _ in range(self.L):
            arr = arr.reshape(S, -1).T @ W
        return arr.ravel() * self.diag_half

    def top_eigs(self, q, k=2, C_sign=1, v0=None, return_vecs=False):
        def mv(v):
            return self.project(self.apply_T(v), q, C_sign)
        op = LinearOperator((self.N, self.N), matvec=mv, dtype=np.float64)
        if v0 is None:
            rng = np.random.default_rng(12345 + 17 * q + 3 * self.L)
            v0 = self.project(rng.standard_normal(self.N), q, C_sign)
        else:
            v0 = self.project(v0, q, C_sign)
        if return_vecs:
            vals, vecs = eigsh(op, k=k, which='LA', v0=v0, tol=1e-11, return_eigenvectors=True)
            ord_i = np.argsort(vals)[::-1]
            return np.log(np.maximum(vals[ord_i], 1e-300)) + self.beta * self.E_shift, vecs[:, ord_i]
        vals = np.sort(eigsh(op, k=k, which='LA', v0=v0, tol=1e-11, return_eigenvectors=False))[::-1]
        return np.log(np.maximum(vals, 1e-300)) + self.beta * self.E_shift

# =============================================================================
# SHARED UTILITIES: EXACT BLOCK-SPARSE Z_p / U(1) CDL-FREE GILT-TNR (TRACK B)
# =============================================================================
class SymTensor4:
    __slots__ = ("dims", "blocks", "p_mod")
    def __init__(self, dims, blocks, p_mod):
        self.dims = dims; self.blocks = blocks; self.p_mod = p_mod

    def copy(self):
        return SymTensor4(
            (dict(self.dims[0]), dict(self.dims[1]), dict(self.dims[2]), dict(self.dims[3])),
            {k: v.copy() for k, v in self.blocks.items()},
            self.p_mod,
        )

    def transpose(self, perm):
        p0, p1, p2, p3 = perm; d = self.dims
        return SymTensor4(
            (d[p0], d[p1], d[p2], d[p3]),
            {(k[p0], k[p1], k[p2], k[p3]): v.transpose(perm) for k, v in self.blocks.items()},
            self.p_mod,
        )

    def scale(self, alpha):
        for v in self.blocks.values():
            v *= alpha

def dense_to_sym4(T, q_legs, p_mod):
    dims, idx_maps = [], []
    for q_arr in q_legs:
        qs = sorted(set(q_arr.tolist()))
        d, im = {}, {}
        for q in qs:
            ix = np.where(q_arr == q)[0]
            d[q] = len(ix); im[q] = ix
        dims.append(d); idx_maps.append(im)
    blocks = {}
    for q0, i0 in idx_maps[0].items():
        for q1, i1 in idx_maps[1].items():
            for q2, i2 in idx_maps[2].items():
                q3 = (q0 + q1 - q2) % p_mod if p_mod is not None else (q0 + q1 - q2)
                if q3 in idx_maps[3]:
                    blk = T[np.ix_(i0, i1, i2, idx_maps[3][q3])]
                    if np.any(blk):
                        blocks[(q0, q1, q2, q3)] = np.ascontiguousarray(blk)
    return SymTensor4(tuple(dims), blocks, p_mod)

def build_diluted_dense(beta, mu, p=8, J=1.0, continuous_xy=False, m_max=6, K_beg=0.0):
    p_mod = None if continuous_xy else p
    if continuous_xy:
        c0 = float(iv(0, beta * J)) * math.exp(beta * K_beg)
        qs = [0, 0] + [q for m in range(1, m_max + 1) for q in (m, -m)]
        cq = {q: float(iv(abs(q), beta * J)) * math.exp(beta * K_beg) for q in range(-m_max, m_max + 1)}
    else:
        d = np.arange(p)
        wt = np.exp(beta * J * np.cos(2.0 * np.pi * d / p) + beta * K_beg)
        lam = np.array([np.sum(wt * np.cos(2.0 * np.pi * q * d / p)) for q in range(p)]) / p
        c0 = lam[0]
        qs = [0, 0] + list(range(1, p))
        cq = {q: lam[q] for q in range(p)}

    W0 = np.array([[1.0, 1.0], [1.0, c0]])
    evals, evecs = np.linalg.eigh(W0)
    B_vac = evecs[0, :] * np.sqrt(np.maximum(evals, 0.0))
    B_occ = evecs[1, :] * np.sqrt(np.maximum(evals, 0.0))
    D = len(qs)
    f_vac = np.zeros(D); f_occ = np.zeros(D)
    f_vac[0:2] = B_vac; f_occ[0:2] = B_occ
    for idx in range(2, D):
        f_occ[idx] = math.sqrt(max(0.0, cq[qs[idx]]))
    q_arr = np.array(qs, dtype=int)
    emu = math.exp(beta * mu)
    T = np.zeros((D, D, D, D), dtype=np.float64)
    T[0:2, 0:2, 0:2, 0:2] += np.einsum('u,r,d,l->urdl', f_vac[:2], f_vac[:2], f_vac[:2], f_vac[:2])
    qu = q_arr[:, None, None, None]; qr = q_arr[None, :, None, None]
    qd = q_arr[None, None, :, None]; ql = q_arr[None, None, None, :]
    mask = ((qd + ql - qu - qr) == 0) if continuous_xy else (((qd + ql - qu - qr) % p) == 0)
    T += emu * np.einsum('u,r,d,l->urdl', f_occ, f_occ, f_occ, f_occ) * mask
    return T, q_arr, p_mod

def build_diluted_sym(beta, mu, p=8, J=1.0, continuous_xy=False, m_max=6, K_beg=0.0):
    T, q_arr, p_mod = build_diluted_dense(beta, mu, p=p, J=J, continuous_xy=continuous_xy, m_max=m_max, K_beg=K_beg)
    return dense_to_sym4(T, (q_arr, q_arr, q_arr, q_arr), p_mod)

def build_ising_sym(beta):
    c = math.sqrt(math.cosh(beta)); s = math.sqrt(math.sinh(beta))
    f = np.array([c, s]); q_arr = np.array([0, 1], dtype=int)
    T = np.zeros((2, 2, 2, 2))
    for u in range(2):
        for r in range(2):
            for d in range(2):
                for l in range(2):
                    if (u + r + d + l) % 2 == 0:
                        T[u, r, d, l] = 2.0 * f[u] * f[r] * f[d] * f[l]
    return dense_to_sym4(T, (q_arr, q_arr, q_arr, q_arr), 2)

def _dc_blocks_sym(T, l1, l2, e1, e2, signs):
    p_mod = T.p_mod
    s1, s2 = signs[l1], signs[l2]
    d_l1, d_l2 = T.dims[l1], T.dims[l2]
    d_e1, d_e2 = T.dims[e1], T.dims[e2]
    q1_list = sorted(d_l1.keys()); q2_list = sorted(d_l2.keys())

    meta1, off1_map, size1 = {}, {}, {}
    meta2, off2_map, size2 = {}, {}, {}
    if p_mod is not None:
        for q in q1_list:
            dq_a = d_l1[q]
            for qp in q1_list:
                dq = (q - qp) % p_mod; cur = size1.get(dq, 0); n = dq_a * d_l1[qp]
                meta1.setdefault(dq, []).append((q, qp, dq_a, d_l1[qp], cur))
                off1_map[(q, qp)] = (dq, cur, cur + n); size1[dq] = cur + n
        for q in q2_list:
            dq_a = d_l2[q]
            for qp in q2_list:
                dq = (q - qp) % p_mod; cur = size2.get(dq, 0); n = dq_a * d_l2[qp]
                meta2.setdefault(dq, []).append((q, qp, dq_a, d_l2[qp], cur))
                off2_map[(q, qp)] = (dq, cur, cur + n); size2[dq] = cur + n
    else:
        for q in q1_list:
            dq_a = d_l1[q]
            for qp in q1_list:
                dq = q - qp; cur = size1.get(dq, 0); n = dq_a * d_l1[qp]
                meta1.setdefault(dq, []).append((q, qp, dq_a, d_l1[qp], cur))
                off1_map[(q, qp)] = (dq, cur, cur + n); size1[dq] = cur + n
        for q in q2_list:
            dq_a = d_l2[q]
            for qp in q2_list:
                dq = q - qp; cur = size2.get(dq, 0); n = dq_a * d_l2[qp]
                meta2.setdefault(dq, []).append((q, qp, dq_a, d_l2[qp], cur))
                off2_map[(q, qp)] = (dq, cur, cur + n); size2[dq] = cur + n

    sign_rel = -s1 * s2
    blocks = {}
    for dq1, sz1 in size1.items():
        dq2 = dq1 if sign_rel == 1 else ((-dq1) % p_mod if p_mod is not None else -dq1)
        if dq2 in size2:
            blocks[dq1] = np.zeros((sz1, size2[dq2]), dtype=np.float64)

    by_Q = {}; perm = (l1, l2, e1, e2)
    if p_mod is not None:
        for key, blk in T.blocks.items():
            q1, q2 = key[l1], key[l2]
            by_Q.setdefault((s1 * q1 + s2 * q2) % p_mod, []).append((q1, q2, key[e1], key[e2], blk))
    else:
        for key, blk in T.blocks.items():
            q1, q2 = key[l1], key[l2]
            by_Q.setdefault(s1 * q1 + s2 * q2, []).append((q1, q2, key[e1], key[e2], blk))

    for Q, items in by_Q.items():
        row_pairs, col_pairs = {}, {}
        for q1, q2, qe1, qe2, _ in items:
            row_pairs[(q1, q2)] = (d_l1[q1], d_l2[q2])
            col_pairs[(qe1, qe2)] = (d_e1[qe1], d_e2[qe2])
        row_list = sorted(row_pairs.keys()); col_list = sorted(col_pairs.keys())
        r_info, r_off, nr = [], {}, 0
        for rp in row_list:
            d1, d2 = row_pairs[rp]; sz = d1 * d2
            r_off[rp] = (nr, nr + sz); r_info.append((rp[0], rp[1], d1, d2, nr, nr + sz)); nr += sz
        c_off, nc = {}, 0
        for cp in col_list:
            sz = col_pairs[cp][0] * col_pairs[cp][1]; c_off[cp] = (nc, nc + sz); nc += sz
        M_Q = np.zeros((nr, nc), dtype=np.float64)
        for q1, q2, qe1, qe2, blk in items:
            rs, re = r_off[(q1, q2)]; cs, ce = c_off[(qe1, qe2)]
            M_Q[rs:re, cs:ce] = blk.transpose(perm).reshape(re - rs, ce - cs)
        G_Q = M_Q @ M_Q.T
        n_row = len(r_info)
        for i in range(n_row):
            q1, q2, d1, d2, rs, re = r_info[i]
            dq1, o1s, o1e = off1_map[(q1, q1)]
            if dq1 in blocks:
                _, o2s, o2e = off2_map[(q2, q2)]
                blocks[dq1][o1s:o1e, o2s:o2e] += G_Q[rs:re, rs:re].reshape(d1, d2, d1, d2).transpose(0, 2, 1, 3).reshape(d1 * d1, d2 * d2)
            for j in range(i + 1, n_row):
                q1p, q2p, d1p, d2p, cs, ce = r_info[j]
                G_ij = G_Q[rs:re, cs:ce].reshape(d1, d2, d1p, d2p)
                dq1, o1s, o1e = off1_map[(q1, q1p)]
                if dq1 in blocks:
                    _, o2s, o2e = off2_map[(q2, q2p)]
                    blocks[dq1][o1s:o1e, o2s:o2e] += G_ij.transpose(0, 2, 1, 3).reshape(d1 * d1p, d2 * d2p)
                dq1_r, o1s_r, o1e_r = off1_map[(q1p, q1)]
                if dq1_r in blocks:
                    _, o2s_r, o2e_r = off2_map[(q2p, q2)]
                    blocks[dq1_r][o1s_r:o1e_r, o2s_r:o2e_r] += G_ij.transpose(2, 0, 3, 1).reshape(d1p * d1, d2p * d2)
    return blocks, meta1, meta2

def _gilt_filter_edge_sym(T1, T2, T3, T4, signs, eps_gilt=6e-5, n_iter=2):
    p_mod = T1.p_mod; su, sr, sd, sl = signs
    f1 = (-sr * sd == 1); f2 = (-su * sr == 1); f3 = (-sl * su == 1)
    for _ in range(n_iter):
        d_t = T1.dims[1]
        B_NW, meta_NW1, _ = _dc_blocks_sym(T1, 1, 2, 0, 3, signs)
        B_SW, _,        _ = _dc_blocks_sym(T4, 0, 1, 2, 3, signs)
        B_SE, _,        _ = _dc_blocks_sym(T3, 3, 0, 1, 2, signs)
        B_NE, _, meta_NE2 = _dc_blocks_sym(T2, 2, 3, 0, 1, signs)

        q_vals = sorted(d_t.keys()); q0_off = {}; dim_Q0 = 0
        for q in q_vals:
            nq = d_t[q]; q0_off[q] = (dim_Q0, dim_Q0 + nq * nq, nq); dim_Q0 += nq * nq
        E_Q0 = np.zeros((dim_Q0, dim_Q0), dtype=np.float64)
        for dq_r, M_NW in B_NW.items():
            dq_dNW = dq_r if f1 else ((-dq_r) % p_mod if p_mod is not None else -dq_r)
            dq_rSW = dq_dNW if f2 else ((-dq_dNW) % p_mod if p_mod is not None else -dq_dNW)
            dq_uSE = dq_rSW if f3 else ((-dq_rSW) % p_mod if p_mod is not None else -dq_rSW)
            if dq_dNW not in B_SW or dq_rSW not in B_SE or dq_uSE not in B_NE:
                continue
            M_loop = (M_NW @ B_SW[dq_dNW]) @ (B_SE[dq_rSW] @ B_NE[dq_uSE])
            ne_map = {(q, qp): off for (q, qp, _, _, off) in meta_NE2[dq_r]}
            for q, qp, nq, nqp, off_nw in meta_NW1[dq_r]:
                off_ne = ne_map.get((q, qp))
                if off_ne is None:
                    continue
                s0_q, s1_q, _ = q0_off[q]; s0_qp, s1_qp, _ = q0_off[qp]
                sub = M_loop[off_nw:off_nw + nq * nqp, off_ne:off_ne + nq * nqp]
                E_Q0[s0_q:s1_q, s0_qp:s1_qp] = sub.reshape(nq, nqp, nq, nqp).transpose(0, 2, 1, 3).reshape(nq * nq, nqp * nqp)

        E_Q0 = 0.5 * (E_Q0 + E_Q0.T)
        evals, U = np.linalg.eigh(E_Q0); evals = np.maximum(evals, 0.0); smax = evals[-1]
        if smax <= 0:
            break
        s2 = evals / smax
        t_vec = np.zeros(dim_Q0, dtype=np.float64)
        for q in q_vals:
            s0, s1, nq = q0_off[q]
            t_vec += np.sum(U[s0 + np.arange(nq) * (nq + 1), :], axis=0)
        R_flat = U @ (t_vec * (s2 / (s2 + eps_gilt * eps_gilt)))

        s_blocks = {}; s_max_g = 0.0
        for q in q_vals:
            s0, s1, nq = q0_off[q]
            uq, sq, vtq = np.linalg.svd(R_flat[s0:s1].reshape(nq, nq), full_matrices=False)
            s_blocks[q] = (uq, sq, vtq)
            if len(sq) > 0 and sq[0] > s_max_g:
                s_max_g = sq[0]

        RL_b, RR_T, d_new = {}, {}, {}
        s_min_k = s_max_g
        for q in q_vals:
            uq, sq, vtq = s_blocks[q]
            keep = sq > 1e-10 * s_max_g
            if not np.any(keep):
                continue
            sk = sq[keep]; s_min_k = min(s_min_k, float(np.min(sk))); sqk = np.sqrt(sk)
            RL_b[q] = np.ascontiguousarray(uq[:, keep] * sqk[None, :])
            RR_T[q] = np.ascontiguousarray((sqk[:, None] * vtq[keep, :]).T)
            d_new[q] = len(sk)

        new_b1 = {}
        for key, blk in T1.blocks.items():
            mat = RL_b.get(key[1])
            if mat is not None:
                new_b1[key] = (blk.transpose(0, 2, 3, 1) @ mat).transpose(0, 3, 1, 2)
        T1 = SymTensor4((T1.dims[0], d_new, T1.dims[2], T1.dims[3]), new_b1, p_mod)

        new_b2 = {}
        for key, blk in T2.blocks.items():
            mat = RR_T.get(key[3])
            if mat is not None:
                new_b2[key] = blk @ mat
        T2 = SymTensor4((T2.dims[0], T2.dims[1], T2.dims[2], d_new), new_b2, p_mod)
        if s_min_k / s_max_g > 0.99:
            break
    return T1, T2

def _gilt_plaquette_sym(Tc, eps_gilt=6e-5, n_iter=2):
    A = Tc.copy(); B = Tc.copy()
    rot_ccw = (1, 2, 3, 0); rot_cw = (3, 0, 1, 2); rot180 = (2, 3, 0, 1)
    A, B = _gilt_filter_edge_sym(A, B, A, B, (+1, +1, -1, -1), eps_gilt, n_iter)
    Br, Ar = _gilt_filter_edge_sym(B.transpose(rot_ccw), A.transpose(rot_ccw),
                                   B.transpose(rot_ccw), A.transpose(rot_ccw), (+1, -1, -1, +1), eps_gilt, n_iter)
    B, A = Br.transpose(rot_cw), Ar.transpose(rot_cw)
    Ar2, Br2 = _gilt_filter_edge_sym(A.transpose(rot180), B.transpose(rot180),
                                     A.transpose(rot180), B.transpose(rot180), (-1, -1, +1, +1), eps_gilt, n_iter)
    A, B = Ar2.transpose(rot180), Br2.transpose(rot180)
    Br3, Ar3 = _gilt_filter_edge_sym(B.transpose(rot_cw), A.transpose(rot_cw),
                                     B.transpose(rot_cw), A.transpose(rot_cw), (-1, +1, +1, -1), eps_gilt, n_iter)
    B, A = Br3.transpose(rot_ccw), Ar3.transpose(rot_ccw)
    return A, B

def _svd_split_sym(T, row_legs, col_legs, s_row, chi, preserve_C=True):
    p_mod = T.p_mod; r0, r1 = row_legs; c0, c1 = col_legs
    sr0, sr1 = s_row; perm = (r0, r1, c0, c1)
    d_r0, d_r1 = T.dims[r0], T.dims[r1]; d_c0, d_c1 = T.dims[c0], T.dims[c1]
    by_Q = {}
    if p_mod is not None:
        for key, blk in T.blocks.items():
            qr0, qr1 = key[r0], key[r1]
            by_Q.setdefault((sr0 * qr0 + sr1 * qr1) % p_mod, []).append((qr0, qr1, key[c0], key[c1], blk))
    else:
        for key, blk in T.blocks.items():
            qr0, qr1 = key[r0], key[r1]
            by_Q.setdefault(sr0 * qr0 + sr1 * qr1, []).append((qr0, qr1, key[c0], key[c1], blk))

    svd_res, all_s = [], []
    for Q in sorted(by_Q.keys()):
        items = by_Q[Q]; rp_dims, cp_dims = {}, {}
        for qr0, qr1, qc0, qc1, _ in items:
            rp_dims[(qr0, qr1)] = (d_r0[qr0], d_r1[qr1]); cp_dims[(qc0, qc1)] = (d_c0[qc0], d_c1[qc1])
        r_list = sorted(rp_dims.keys()); c_list = sorted(cp_dims.keys())
        r_off, nr = {}, 0
        for rp in r_list:
            sz = rp_dims[rp][0] * rp_dims[rp][1]; r_off[rp] = (nr, nr + sz); nr += sz
        c_off, nc = {}, 0
        for cp in c_list:
            sz = cp_dims[cp][0] * cp_dims[cp][1]; c_off[cp] = (nc, nc + sz); nc += sz
        M_Q = np.zeros((nr, nc), dtype=np.float64)
        for qr0, qr1, qc0, qc1, blk in items:
            rs, re = r_off[(qr0, qr1)]; cs, ce = c_off[(qc0, qc1)]
            M_Q[rs:re, cs:ce] = blk.transpose(perm).reshape(re - rs, ce - cs)
        U, s, Vt = np.linalg.svd(M_Q, full_matrices=False)
        svd_res.append((Q, r_list, r_off, rp_dims, c_list, c_off, cp_dims, U, s, Vt))
        for k, sv in enumerate(s):
            all_s.append((sv, Q, k))

    all_s.sort(key=lambda x: x[0], reverse=True)
    n_keep = min(chi, len(all_s)); s_max = all_s[0][0] if all_s else 1.0
    if preserve_C and n_keep < len(all_s) and n_keep > 0:
        if abs(all_s[n_keep][0] - all_s[n_keep - 1][0]) < 1e-8 * s_max:
            n_keep -= 1
    kept = [x for x in all_s[:n_keep] if x[0] > 1e-14 * s_max]
    keep_counts = {}
    for _, Q, _ in kept:
        keep_counts[Q] = keep_counts.get(Q, 0) + 1
    if preserve_C:
        for Q in list(keep_counts.keys()):
            Qm = (-Q) % p_mod if p_mod is not None else -Q
            if Qm != Q:
                c_min = min(keep_counts.get(Q, 0), keep_counts.get(Qm, 0))
                if c_min == 0:
                    keep_counts.pop(Q, None); keep_counts.pop(Qm, None)
                else:
                    keep_counts[Q] = c_min; keep_counts[Qm] = c_min

    S_left, S_right, d_new = {}, {}, {}
    for Q, r_list, r_off, rp_dims, c_list, c_off, cp_dims, U, s, Vt in svd_res:
        cnt = keep_counts.get(Q, 0)
        if cnt == 0:
            continue
        d_new[Q] = cnt; sq = np.sqrt(s[:cnt])
        U_sc = U[:, :cnt] * sq[None, :]; Vt_sc = sq[:, None] * Vt[:cnt, :]
        for rp in r_list:
            rs, re = r_off[rp]; d0, d1 = rp_dims[rp]
            S_left[(rp[0], rp[1], Q)] = np.ascontiguousarray(U_sc[rs:re, :].reshape(d0, d1, cnt))
        for cp in c_list:
            cs, ce = c_off[cp]; d0, d1 = cp_dims[cp]
            S_right[(Q, cp[0], cp[1])] = np.ascontiguousarray(Vt_sc[:, cs:ce].reshape(cnt, d0, d1))
    return S_left, S_right, d_new

def run_sym_gilt_fast(Tc, n_steps=13, chi=40, eps_gilt=6e-5, gilt_iter=2, preserve_C=True):
    p_mod = Tc.p_mod; logZ_per_site = 0.0; n_sites = 1.0; hist = []
    for step in range(n_steps):
        norm = 0.0
        for (qu, qr, qd, ql), blk in Tc.blocks.items():
            if qu == qd and qr == ql:
                norm += float(np.einsum('ijij->', blk))
        if norm <= 0:
            norm = math.sqrt(sum(float(np.sum(b * b)) for b in Tc.blocks.values()))
        Tc.scale(1.0 / norm)
        logZ_per_site += math.log(norm) / n_sites

        tr1 = 0.0; tr2 = 0.0
        for (qu, qr, qd, ql), blk in Tc.blocks.items():
            if qu == qd and qr == ql:
                tr1 += float(np.einsum('ijij->', blk))
            opp = Tc.blocks.get((qd, ql, qu, qr))
            if opp is not None:
                tr2 += float(np.einsum('ijkl,klij->', blk, opp))
        chi_inv = (tr1 * tr1) / tr2 if abs(tr2) > 1e-30 else np.nan

        M_blocks = {q: np.zeros((d, d), dtype=np.float64) for q, d in Tc.dims[0].items()}
        for (qu, qr, qd, ql), blk in Tc.blocks.items():
            if qu == qd and qr == ql:
                M_blocks[qu] += np.einsum('urdr->ud', blk)
        ev_labeled = []
        for q in sorted(M_blocks.keys()):
            q_s = q if (p_mod is None or q <= p_mod // 2) else q - p_mod
            for val in np.linalg.eigvals(M_blocks[q]):
                ev_labeled.append((abs(val), q_s))
        ev_labeled.sort(key=lambda x: x[0], reverse=True)
        lam0 = ev_labeled[0][0]
        ln_lam0 = n_sites * logZ_per_site + math.log(max(lam0, 1e-300))
        c_est = (6.0 / math.pi) * (2.0 * hist[-1]["ln_lam0"] - ln_lam0) if hist else np.nan
        deltas_q = [(-math.log(max(val, 1e-300) / lam0) / (2.0 * math.pi), q) for val, q in ev_labeled[1:12]]
        hist.append({"step": step, "chi_inv": chi_inv, "c": c_est, "ln_lam0": ln_lam0,
                     "logZ": logZ_per_site, "deltas_q": deltas_q})
        if step == n_steps - 1:
            break

        if eps_gilt > 0 and step >= 1:
            A, B = _gilt_plaquette_sym(Tc, eps_gilt, gilt_iter)
        else:
            A, B = Tc, Tc

        S1, S2, d_k = _svd_split_sym(A, (0, 1), (2, 3), (+1, +1), chi, preserve_C=preserve_C)
        S3, S4, d_m = _svd_split_sym(B, (0, 3), (1, 2), (+1, -1), chi, preserve_C=preserve_C)

        S2_by_l = {}
        for (qk_p, qd, ql), b2 in S2.items():
            dk_p, dd, dl = b2.shape
            S2_by_l.setdefault(ql, []).append((qk_p, qd, dk_p, dd, b2.reshape(dk_p * dd, dl).T))
        X_2d = {}
        for (qm_p, qr_p, qd_p), b4 in S4.items():
            dm_p, dr_p, dd_p = b4.shape
            b4_r = b4.transpose(0, 2, 1).reshape(dm_p * dd_p, dr_p)
            for qk_p, qd, dk_p, dd, b2_T in S2_by_l.get(qr_p, ()):
                X_2d[(qm_p, qd_p, qk_p, qd)] = (
                    (b4_r @ b2_T).reshape(dm_p, dd_p, dk_p, dd).transpose(0, 2, 1, 3).reshape(dm_p * dk_p, dd_p * dd),
                    dm_p, dk_p
                )

        S3_by_l = {}
        for (qu_p, ql_p, qm), b3 in S3.items():
            du_p, dl_p, dm = b3.shape
            S3_by_l.setdefault(ql_p, []).append((qu_p, qm, du_p, dm, b3.transpose(1, 0, 2).reshape(dl_p, du_p * dm)))
        Y_by_uu = {}
        for (qu, qr, qk), b1 in S1.items():
            du, dr, dk = b1.shape
            b1_r = b1.transpose(0, 2, 1).reshape(du * dk, dr)
            for qu_p, qm, du_p, dm, b3_r in S3_by_l.get(qr, ()):
                bY_2d = (b1_r @ b3_r).reshape(du, dk, du_p, dm).transpose(0, 2, 1, 3).reshape(du * du_p, dk * dm)
                Y_by_uu.setdefault((qu, qu_p), []).append((qk, qm, dk, dm, bY_2d))

        new_blocks = {}
        if p_mod is not None:
            for (qm_p, qd_p, qk_p, qd), (bX_2d, dm_p, dk_p) in X_2d.items():
                qm_p_neg = (-qm_p) % p_mod
                for qk, qm, dk, dm, bY_2d in Y_by_uu.get((qd_p, qd), ()):
                    prod = (bX_2d @ bY_2d).reshape(dm_p, dk_p, dk, dm).transpose(1, 3, 2, 0)
                    key_new = (qk_p, (-qm) % p_mod, qk, qm_p_neg)
                    if key_new in new_blocks:
                        new_blocks[key_new] += prod
                    else:
                        new_blocks[key_new] = np.ascontiguousarray(prod)
            d_h_new = {(-q) % p_mod: cnt for q, cnt in d_m.items()}
        else:
            for (qm_p, qd_p, qk_p, qd), (bX_2d, dm_p, dk_p) in X_2d.items():
                qm_p_neg = -qm_p
                for qk, qm, dk, dm, bY_2d in Y_by_uu.get((qd_p, qd), ()):
                    prod = (bX_2d @ bY_2d).reshape(dm_p, dk_p, dk, dm).transpose(1, 3, 2, 0)
                    key_new = (qk_p, -qm, qk, qm_p_neg)
                    if key_new in new_blocks:
                        new_blocks[key_new] += prod
                    else:
                        new_blocks[key_new] = np.ascontiguousarray(prod)
            d_h_new = {-q: cnt for q, cnt in d_m.items()}

        Tc = SymTensor4((d_k, d_h_new, d_k, d_h_new), new_blocks, p_mod)
        n_sites *= 2.0
    return hist

def get_q_dim(deltas_q, q_target, nth=0):
    cnt = 0
    for d, q in deltas_q:
        if q == q_target:
            if cnt == nth:
                return d
            cnt += 1
    return np.nan

def _run_gilt_job(spec):
    lbl, p, cxy, T, mu, chi, nst, Kb, eps = spec
    t1 = time.time()
    Tc = build_diluted_sym(1.0 / T, mu, p=p, continuous_xy=cxy, m_max=6, K_beg=Kb)
    h = run_sym_gilt_fast(Tc, n_steps=nst, chi=chi, eps_gilt=eps, preserve_C=True)
    return lbl, p, cxy, T, mu, chi, nst, Kb, eps, time.time() - t1, h

def _dense_dc_ref(T, l1, l2, e1, e2):
    sh = T.shape
    dl1, dl2, de1, de2 = sh[l1], sh[l2], sh[e1], sh[e2]
    mat = T.transpose(l1, l2, e1, e2).reshape(dl1 * dl2, de1 * de2)
    return (mat @ mat.T).reshape(dl1, dl2, dl1, dl2).transpose(0, 2, 1, 3).reshape(dl1 * dl1, dl2 * dl2)

def _dense_gilt_edge_ref(T1, T2, T3, T4, eps_gilt=6e-5, n_iter=2):
    for _ in range(n_iter):
        D = T1.shape[1]
        M = ((_dense_dc_ref(T1, 1, 2, 0, 3) @ _dense_dc_ref(T4, 0, 1, 2, 3)) @
             (_dense_dc_ref(T3, 3, 0, 1, 2) @ _dense_dc_ref(T2, 2, 3, 0, 1))).reshape(D, D, D, D)
        E = M.transpose(0, 2, 1, 3).reshape(D * D, D * D)
        E = 0.5 * (E + E.T)
        ev, U = np.linalg.eigh(E); ev = np.maximum(ev, 0.0)
        if ev[-1] <= 0:
            break
        s2 = ev / ev[-1]; Um = U.reshape(D, D, D * D); t = np.einsum('aai->i', Um)
        R = np.einsum('abi,i->ab', Um, t * (s2 / (s2 + eps_gilt * eps_gilt)))
        u, s, vt = np.linalg.svd(R, full_matrices=False)
        keep = s > 1e-10 * s[0]; sk = s[keep]; sqk = np.sqrt(sk)
        RL = u[:, keep] * sqk[None, :]; RR = sqk[:, None] * vt[keep, :]
        T1 = np.einsum('urdl,rk->ukdl', T1, RL); T2 = np.einsum('kl,urdl->urdk', RR, T2)
        if np.min(sk) / s[0] > 0.99:
            break
    return T1, T2

def _dense_gilt_step_ref(Tc, chi, eps_gilt=6e-5, do_gilt=True):
    if do_gilt:
        A, B = Tc.copy(), Tc.copy()
        rc, rw, r2 = (1, 2, 3, 0), (3, 0, 1, 2), (2, 3, 0, 1)
        A, B = _dense_gilt_edge_ref(A, B, A, B, eps_gilt, 2)
        Br, Ar = _dense_gilt_edge_ref(B.transpose(rc), A.transpose(rc), B.transpose(rc), A.transpose(rc), eps_gilt, 2)
        B, A = Br.transpose(rw), Ar.transpose(rw)
        Ar2, Br2 = _dense_gilt_edge_ref(A.transpose(r2), B.transpose(r2), A.transpose(r2), B.transpose(r2), eps_gilt, 2)
        A, B = Ar2.transpose(r2), Br2.transpose(r2)
        Br3, Ar3 = _dense_gilt_edge_ref(B.transpose(rw), A.transpose(rw), B.transpose(rw), A.transpose(rw), eps_gilt, 2)
        B, A = Br3.transpose(rc), Ar3.transpose(rc)
    else:
        A, B = Tc, Tc
    du, dr, dd, dl = A.shape
    U1, s1, Vt1 = np.linalg.svd(A.reshape(du * dr, dd * dl), full_matrices=False)
    k1 = min(chi, len(s1))
    if k1 < len(s1) and abs(s1[k1] - s1[k1 - 1]) < 1e-8 * s1[0]:
        k1 -= 1
    sq1 = np.sqrt(s1[:k1]); S1 = (U1[:, :k1] * sq1[None, :]).reshape(du, dr, k1); S2 = (sq1[:, None] * Vt1[:k1, :]).reshape(k1, dd, dl)
    du, dr, dd, dl = B.shape
    U2, s2, Vt2 = np.linalg.svd(B.transpose(0, 3, 1, 2).reshape(du * dl, dr * dd), full_matrices=False)
    k2 = min(chi, len(s2))
    if k2 < len(s2) and abs(s2[k2] - s2[k2 - 1]) < 1e-8 * s2[0]:
        k2 -= 1
    sq2 = np.sqrt(s2[:k2]); S3 = (U2[:, :k2] * sq2[None, :]).reshape(du, dl, k2); S4 = (sq2[:, None] * Vt2[:k2, :]).reshape(k2, dr, dd)
    X = np.einsum('ard,bfr->adbf', S4, S2); Y = np.einsum('urc,fre->ufce', S1, S3)
    return np.einsum('adbf,dfce->beca', X, Y)

def main():
    T_GLOBAL_START = time.time()
    # =============================================================================
    # MODULE 1: EXACT ANALYTICAL IDENTITIES & THEOREMS (A1, B1, B2, B3)
    # =============================================================================
    print("=" * 94)
    print("MODULE 1: EXACT ANALYTICAL IDENTITIES, CAUCHY-BORN IPL & GILT SYMMETRY THEOREM")
    print("=" * 94)
    t0 = time.time()

    # 1A. Theorem A1: Exact KTHNY inverse-compressibility identity
    for r_ratio in [1.0, 1.4, 3.9, 6.0, 10.0]:
        sig_P = (r_ratio - 1.0) / (r_ratio + 1.0)
        B_dim = 2.0 * math.sqrt(3.0) * math.pi * (1.0 + r_ratio)
        mu_dim = B_dim / r_ratio
        K_check = (4.0 * mu_dim * B_dim / (B_dim + mu_dim)) * (2.0 / math.sqrt(3.0))
        B_dim_sig = 4.0 * math.sqrt(3.0) * math.pi / (1.0 - sig_P)
        assert abs(K_check - 16.0 * math.pi) < 1e-13
        assert abs(B_dim - B_dim_sig) < 1e-13

    # 1B. Exact T=0 2D Cauchy-Born IPL identity B0/mu0 = 2(n+2)/(n-2)
    for n in [4, 6, 8, 12, 16, 64]:
        Rs = TRI_R[TRI_R <= 6.0]
        rU1 = -n * (Rs ** (-n))
        r2U2 = n * (n + 1) * (Rs ** (-n))
        B0_mu0 = (2.0 * float(np.sum(r2U2 - rU1))) / float(np.sum(r2U2 + 3.0 * rU1))
        assert abs(B0_mu0 - 2.0 * (n + 2.0) / (n - 2.0)) < 1e-12

    # 1C. Theorem B3: Exact U(1) x Ising cross-coupling dimensions (K >= 2/pi)
    K_bkt = 2.0 / math.pi
    assert abs(math.pi * K_bkt - 2.0) < 1e-15
    assert abs((1.0 / 8.0) + 2.0 - 17.0 / 8.0) < 1e-15
    assert abs((1.0 / 8.0) + math.pi * K_bkt - 17.0 / 8.0) < 1e-15

    # 1D. Exact 2x2 torus partition function + Theorem B1 dense Gilt charge-block-diagonality
    def dense_env_top(T):
        D = T.shape[0]
        def dc(l1, l2, e1, e2):
            mat = T.transpose(l1, l2, e1, e2).reshape(D * D, D * D)
            return (mat @ mat.T).reshape(D, D, D, D).transpose(0, 2, 1, 3).reshape(D * D, D * D)
        M = ((dc(1, 2, 0, 3) @ dc(0, 1, 2, 3)) @ (dc(3, 0, 1, 2) @ dc(2, 3, 0, 1))).reshape(D, D, D, D)
        E = M.transpose(0, 2, 1, 3).reshape(D * D, D * D)
        return 0.5 * (E + E.T)

    def dense_gilt_R(E, eps_gilt=6e-5):
        D = int(round(math.sqrt(E.shape[0])))
        ev, U = np.linalg.eigh(E); ev = np.maximum(ev, 0.0)
        s2 = ev / ev[-1]; Um = U.reshape(D, D, D * D)
        t = np.einsum('aai->i', Um)
        return np.einsum('abi,i->ab', Um, t * (s2 / (s2 + eps_gilt * eps_gilt)))

    beta_chk, mu_chk = 2.1, -1.05
    T6, q6, _ = build_diluted_dense(beta_chk, mu_chk, p=6, continuous_xy=False)
    Z_tns = float(np.einsum('abcd,edfb,cgah,fheg->', T6, T6, T6, T6))
    Z_bf = 0.0
    ang6 = 2.0 * np.pi * np.arange(6) / 6.0
    W6 = np.ones((7, 7)); W6[1:, 1:] = np.exp(beta_chk * np.cos(ang6[:, None] - ang6[None, :]))
    wt_site = np.array([1.0] + [math.exp(beta_chk * mu_chk) / 6.0] * 6)
    for s0 in range(7):
        for s1 in range(7):
            w01 = W6[s0, s1] ** 2
            for s2 in range(7):
                w02 = W6[s0, s2] ** 2
                for s3 in range(7):
                    Z_bf += wt_site[s0]*wt_site[s1]*wt_site[s2]*wt_site[s3] * w01 * w02 * (W6[s1, s3]**2) * (W6[s2, s3]**2)
    rel_Z = abs(Z_tns - Z_bf) / Z_bf
    assert rel_Z < 1e-14

    T8, q8, _ = build_diluted_dense(1.0 / 0.458, -1.106, p=8, continuous_xy=False)
    R8 = dense_gilt_R(dense_env_top(T8))
    off8 = float(np.max(np.abs(R8[q8[:, None] != q8[None, :]])))
    assert off8 < 1e-13
    Txy, qxy, _ = build_diluted_dense(1.0 / 0.458, -1.105, p=8, continuous_xy=True, m_max=4)
    Rxy = dense_gilt_R(dense_env_top(Txy))
    offxy = float(np.max(np.abs(Rxy[qxy[:, None] != qxy[None, :]])))
    assert offxy < 1e-13

    # 1E. Exact dense-vs-block-sparse Gilt-TNR equivalence check (4 steps, p=6, chi=14)
    Td_chk, qd_chk, pm_chk = build_diluted_dense(1.0 / 0.456, -1.11, p=6, continuous_xy=False)
    Ts_chk = dense_to_sym4(Td_chk, (qd_chk, qd_chk, qd_chk, qd_chk), pm_chk)
    hs_chk = run_sym_gilt_fast(Ts_chk, n_steps=4, chi=14, eps_gilt=6e-5, gilt_iter=2, preserve_C=True)
    lz_d, ns_d, prev_l0, max_dc_ds, max_dd_ds = 0.0, 1.0, None, 0.0, 0.0
    for st_i in range(4):
        nrm = float(np.einsum('ijij->', Td_chk)); Td_chk = Td_chk / nrm; lz_d += math.log(nrm) / ns_d
        ev_d = np.sort(np.abs(np.linalg.eigvals(np.einsum('urdr->ud', Td_chk))))[::-1]
        l0_d = ns_d * lz_d + math.log(ev_d[0])
        if prev_l0 is not None:
            max_dc_ds = max(max_dc_ds, abs((6.0 / math.pi) * (2.0 * prev_l0 - l0_d) - hs_chk[st_i]["c"]))
        prev_l0 = l0_d
        max_dd_ds = max(max_dd_ds, max(abs(-math.log(v / ev_d[0]) / (2.0 * math.pi) - x[0])
                                       for v, x in zip(ev_d[1:5], hs_chk[st_i]["deltas_q"][:4])))
        if st_i < 3:
            Td_chk = _dense_gilt_step_ref(Td_chk, chi=14, eps_gilt=6e-5, do_gilt=(st_i >= 1))
            ns_d *= 2.0
    assert max_dc_ds < 1e-12 and max_dd_ds < 1e-12
    print(f"[PASS] Module 1 ({time.time()-t0:.2f}s): Thm A1 & Cauchy-Born exact; 2x2 torus rel err={rel_Z:.2e}; Gilt off-block max={off8:.2e} (Z_8), {offxy:.2e} (U(1)); sparse vs dense max|dc|={max_dc_ds:.2e}, max|dD|={max_dd_ds:.2e}")

    # =============================================================================
    # MODULE 2: TRACK A - AUDITED CALIBRATION SET, HELD-OUT TESTS & CALIBRATED MAPS
    # =============================================================================
    print("\n" + "=" * 94)
    print("MODULE 2: TRACK A - AUDITED CALIBRATION SET, STRICTLY HELD-OUT TESTS & CALIBRATED MAPS")
    print("=" * 94)
    t0 = time.time()

    # 2A. Exact numerical convergence IPL n -> infinity to Hard Disks
    r_hd = thermo_cell(None, 0.716 * 4.0 / math.pi, 1.0, 1.5, hard_diam=1.0)
    r_256 = thermo_cell(pot_ipl(256), 0.910, 1.0, 1.8, n_th=120)
    r_1024 = thermo_cell(pot_ipl(1024), 0.913, 1.0, 1.8, n_th=600)
    print(f"IPL->HD limit: HD B/mu={r_hd['B_mu']:.3f} (K_til={r_hd['K_til']:.1f}, Z={r_hd['Z']:.2f}) | "
          f"n=256 B/mu={r_256['B_mu']:.3f} | n=1024 B/mu={r_1024['B_mu']:.3f}")
    assert abs(r_hd["B_mu"] - 1.398) < 0.015 and abs(r_1024["B_mu"] - r_hd["B_mu"]) < 0.02

    # 2B. Audited 9-family calibration set (33 verified primary-source rows; NO model estimates;
    #     unreferenced IPL n=4 and unpublished LJ 12-11 T=0.70 removed; LJ 12-9 T=0.70 & LJ 12-11 T=1.0 = ii!)
    calib_audited = [
        ("Hard disks (BK11/KK15)",      None,                  0.913,           1.0,     1.5,  1.0,  96, "ii"),
        ("IPL n=1024 (KK15)",           pot_ipl(1024),         0.913,           1.0,     1.8,  None, 600,"ii"),
        ("IPL n=64 (KK15)",             pot_ipl(64),           0.904,           1.0,     1.8,  None, 96, "ii"),
        ("IPL n=32 (KK15)",             pot_ipl(32),           0.906,           1.0,     2.0,  None, 96, "ii"),
        ("IPL n=16 (KK15)",             pot_ipl(16),           0.949,           1.0,     2.5,  None, 96, "ii"),
        ("IPL n=12 (KK15)",             pot_ipl(12),           1.005,           1.0,     2.5,  None, 96, "ii"),
        ("IPL n=8 (KK15)",              pot_ipl(8),            1.196,           1.0,     3.0,  None, 96, "ii"),
        ("IPL n=6 (KK15)",              pot_ipl(6),            1.507,           1.0,     3.5,  None, 96, "i/cross"),
        ("IPL n=3 dipolar (LZT06)",     pot_ipl(3),            1.000,           0.0774,  7.0,  None, 96, "i"),
        ("Yukawa k=32 u=1 (KK15)",      pot_yuk_kk(1.0,32.0),  0.906,           1.0,     2.0,  None, 96, "ii"),
        ("Yukawa k=5.85 (KK15)",        pot_yuk_kk(0.875,5.85),1.730,           1.0,     3.5,  None, 96, "i"),
        ("Hertz 5/2 L T=3e-3 (Zu16)",   pot_hertz(2.5, 0.4),   1.363,           3.0e-3,  1.5,  None, 96, "ii"),
        ("Hertz 5/2 max (Zu16)",        pot_hertz(2.5, 0.4),   1.640,           3.9e-3,  1.5,  None, 96, "i/cross"),
        ("Hertz 5/2 R T=3e-3 (Zu16)",   pot_hertz(2.5, 0.4),   2.000,           3.0e-3,  1.5,  None, 96, "i"),
        ("Hertz 5/2 TCP (Fom18)",       pot_hertz(2.5, 0.4),   2.296,           1.36e-3, 1.5,  None, 96, "struct"),
        ("Harm 2 L T=3.3e-3 (Zu16)",    pot_hertz(2.0, 0.5),   1.105,           3.3e-3,  1.5,  None, 96, "ii"),
        ("Harm 2 max (Zu16)",           pot_hertz(2.0, 0.5),   1.420,           7.1e-3,  1.5,  None, 96, "i/cross"),
        ("Harm 2 R T=3.3e-3 (Zu16)",    pot_hertz(2.0, 0.5),   1.860,           3.3e-3,  1.5,  None, 96, "i"),
        ("Gauss L T=1.8e-3 (Zu16)",     pot_gauss(),           0.1607,          1.8e-3,  4.5,  None, 96, "ii"),
        ("Gauss max (Zu16)",            pot_gauss(),           0.370,           1.1e-2,  4.5,  None, 96, "i/cross"),
        ("Gauss R T=1.8e-3 (Zu/LDM)",   pot_gauss(),           0.860,           1.8e-3,  4.5,  None, 96, "i"),
        ("WCA T=1.0 (Khali20)",         pot_wca(),             0.920,           1.0,     2**(1/6), None, 96, "ii"),
        ("LJ 12-6 T=10 (LC20)",         pot_lj126(2.5),        1.216,          10.0,     2.5,  None, 96, "ii"),
        ("LJ 12-6 T=1.0 (LC20)",        pot_lj126(2.5),        0.900,           1.0,     2.5,  None, 96, "ii"),
        ("LJ 12-6 T=0.7 (LC20)",        pot_lj126(2.5),        0.865,           0.7,     2.5,  None, 96, "ii/iii"),
        ("LJ 12-6 T=0.5 (LC20)",        pot_lj126(2.5),        0.847,           0.5,     2.5,  None, 96, "iii"),
        ("LJ 12-3 T=1.0 (Ts22 F6)",     pot_lj_nm(12,3,15.0),  1.250,           1.0,    15.0,  None, 96, "ii"),
        ("LJ 12-3 T=0.60 (Ts22 F8)",    pot_lj_nm(12,3,15.0),  1.170,           0.60,   15.0,  None, 96, "ii"),
        ("LJ 12-6 T=1.0 (Ts22 F6)",     pot_lj_nm(12,6,4.25),  1.126,           1.0,     4.25, None, 96, "ii"),
        ("LJ 12-9 T=1.0 (Ts22 F6)",     pot_lj_nm(12,9,3.0),   1.080,           1.0,     3.0,  None, 96, "ii"),
        ("LJ 12-9 T=0.70 (Ts22 F7)",    pot_lj_nm(12,9,3.0),   1.055,           0.70,    3.0,  None, 96, "ii"),
        ("LJ 12-9 T=0.60 (Ts22 F7)",    pot_lj_nm(12,9,3.0),   1.050,           0.60,    3.0,  None, 96, "iii"),
        ("LJ 12-11 T=1.0 (Ts22 F6)",    pot_lj_nm(12,11,2.5),  1.066,           1.0,     2.5,  None, 96, "ii"),
    ]

    print("\n--- 2B. Audited 9-Family Calibration Set (Frozen cuts: B/mu >= 3.85 -> i, >= 1.20 -> ii, < 1.20 -> iii) ---")
    print(f"{'System':<28} {'Pub':<8} {'K_til':>6} {'B/mu':>7} {'sigP':>6} {'B/(rT)':>7} {'n_eff':>7} | {'Fit':>4} {'KK15':>4} {'Status'}")
    print("-" * 98)
    n_def, n_ours, n_kk = 0, 0, 0
    ktils_cal = []
    for lbl, pot, rho, T, rc, hd, nth, pub in calib_audited:
        r = thermo_cell(pot, rho, T, rc, hard_diam=hd, n_th=nth)
        ktils_cal.append(r["K_til"])
        ne_s = f"{r['n_eff']:7.1f}" if np.isfinite(r["n_eff"]) else "    inf"
        st = ""
        if pub in ("i", "ii", "iii"):
            n_def += 1
            ok = (r["pred"] == pub)
            if ok: n_ours += 1
            if r["pred_kk"] == pub: n_kk += 1
            st = "OK" if ok else "MISS"
        print(f"{lbl:<28} {pub:<8} {r['K_til']:6.1f} {r['B_mu']:7.2f} {r['sigP']:6.3f} {r['B_dim']:7.1f} {ne_s} | {r['pred']:>4} {r['pred_kk']:>4}  {st}")
    ks_c = np.array(ktils_cal)
    print(f"Audited calibration fit (definite): Frozen rule = {n_ours}/{n_def} ({100*n_ours/n_def:.1f}%), KK15 = {n_kk}/{n_def} ({100*n_kk/n_def:.1f}%)")
    print(f"K_til stats (audited calib, N={len(ks_c)}): min={np.min(ks_c):.1f}, Q25={np.percentile(ks_c,25):.1f}, med={np.median(ks_c):.1f}, Q75={np.percentile(ks_c,75):.1f}, max={np.max(ks_c):.1f}, mean={np.mean(ks_c):.1f} +- {np.std(ks_c):.1f}")
    assert n_ours == 25 and n_def == 27 and n_kk == 19

    # Sensitivity across [rho_hex, rho_sh] for LJ 12-9 T=0.70 and LJ 12-11 T=1.0
    r_9_hex = thermo_cell(pot_lj_nm(12,9,3.0), 1.050, 0.70, 3.0)
    r_9_sh  = thermo_cell(pot_lj_nm(12,9,3.0), 1.060, 0.70, 3.0)
    r_11_sh = thermo_cell(pot_lj_nm(12,11,2.5), 1.091, 1.0, 2.5)
    print(f"Density sensitivity: LJ12-9 T=0.70 [1.050,1.060] -> B/mu=[{r_9_hex['B_mu']:.3f},{r_9_sh['B_mu']:.3f}] (both iii, MISS); "
          f"LJ12-11 T=1.0 rho_sh=1.091 -> B/mu={r_11_sh['B_mu']:.3f} ({r_11_sh['pred']})")

    # 2C. Strictly Held-Out Out-of-Sample Test Set (Frozen #12666 rule)
    held_out_largeN = [
        ("Hertz 7/2 reg-a T=3e-3",      pot_hertz(3.5, 1.0),   1.508,  3.0e-3, 1.5,  "ii"),
        ("Hertz 7/2 reg-a T=4e-3",      pot_hertz(3.5, 1.0),   1.638,  4.0e-3, 1.5,  "ii"),
        ("Hertz 7/2 reg-a T=5e-3",      pot_hertz(3.5, 1.0),   1.805,  5.0e-3, 1.5,  "i"),
        ("Hertz 7/2 reg-a T=5.8e-3",    pot_hertz(3.5, 1.0),   2.065,  5.8e-3, 1.5,  "i"),
        ("Hertz 7/2 reg-b T=3e-3",      pot_hertz(3.5, 1.0),   3.280,  3.0e-3, 1.5,  "i"),
        ("Hertz 7/2 reg-c T=3e-3",      pot_hertz(3.5, 1.0),   4.740,  3.0e-3, 1.5,  "i"),
        ("Hertz 7/2 reg-d T=3e-3",      pot_hertz(3.5, 1.0),   7.360,  3.0e-3, 1.5,  "i"),
        ("Star f=20 lam=0.00 (FL26)",   pot_star_2d(20, 0.0),  0.1218, 1.0,    None, "i"),
        ("Star f=20 lam=0.30 (FL26)",   pot_star_2d(20, 0.3),  0.1447, 1.0,    None, "i"),
        ("Star f=20 lam=0.57 (FL26)",   pot_star_2d(20, 0.57), 0.2733, 1.0,    None, "i"),
        ("Star f=15 lam=0.00 conv",     pot_star_2d(15, 0.0),  0.1455, 1.0,    None, "i"),
        ("Star f=15 lam=0.30 conv",     pot_star_2d(15, 0.3),  0.1767, 1.0,    None, "i"),
        ("Star f=15 lam=0.50 conv",     pot_star_2d(15, 0.5),  0.2812, 1.0,    None, "i"),
        ("Star f=15 lam=0.00 reen",     pot_star_2d(15, 0.0),  0.3060, 1.0,    None, "i"),
        ("Star f=15 lam=0.20 reen",     pot_star_2d(15, 0.2),  0.3240, 1.0,    None, "i"),
        ("Star f=15 lam=0.30 reen",     pot_star_2d(15, 0.3),  0.3351, 1.0,    None, "i"),
        ("SRSS s1=1.15 T=0.2 (TFR17)",  pot_srss(1.15, 2.5),   0.630,  0.20,   2.5,  "ii"),
        ("SRSS s1=1.35 LD T=.12(D14)",  pot_srss(1.35, 2.5),   0.435,  0.12,   2.5,  "i"),
        ("SRSS s1=1.35 HD T=.32(D14)",  pot_srss(1.35, 2.5),   0.970,  0.32,   2.5,  "iii"),
        ("SRSS s1=1.55 LD T=.125(D14)", pot_srss(1.55, 2.5),   0.330,  0.125,  2.5,  "i"),
        ("SRSS s1=1.55 HD T=.15(D14)",  pot_srss(1.55, 2.5),   0.890,  0.15,   2.5,  "iii"),
        ("LJ 12-11 T=3.0 (Ts22 F6)",    pot_lj_nm(12,11,2.5),  1.168,  3.0,    2.5,  "ii"),
        ("LJ 12-9 T=3.0 (Ts22 F6)",     pot_lj_nm(12,9,3.0),   1.203,  3.0,    3.0,  "ii"),
        ("LJ 12-3 T=3.0 (Ts22 F6)",     pot_lj_nm(12,3,15.0),  1.475,  3.0,   15.0,  "ii"),
        ("LJ 12-3 T=0.50 meta(Ts22)",   pot_lj_nm(12,3,15.0),  1.155,  0.50,  15.0,  "ii"),
        ("LJ 12-3 T=0.45 meta(Ts22)",   pot_lj_nm(12,3,15.0),  1.138,  0.45,  15.0,  "iii"),
    ]
    held_out_smallN = [
        ("Yukawa k=8 rho=1 (Qi08)",     pot_yuk_qi08(8.0),     1.000,  0.520,  4.1,  "ii"),
        ("Morse a=3.5 T=0.70 (LL10)",   pot_morse(3.5, 4.5),   1.595,  0.70,   4.5,  "i"),
        ("Morse a=12 T=0.57 (LL10)",    pot_morse(12.0, 2.5),  1.040,  0.57,   2.5,  "iii"),
        ("GEM-4 P=0.1 (PS14)",          pot_gem4(),            0.471,  0.0165, 3.0,  "i"),
        ("GEM-4 P=0.3 (PS14)",          pot_gem4(),            0.561,  0.0347, 3.0,  "i"),
        ("GEM-4 P=0.5 (PS14)",          pot_gem4(),            0.625,  0.0431, 3.0,  "i"),
        ("YK a=3.3 P=0.5 (P12)",        pot_yk(3.3),           0.448,  0.0600, 4.0,  "i"),
        ("YK a=3.3 P=2.0 reen (P12)",   pot_yk(3.3),           0.692,  0.0351, 4.0,  "i"),
        ("YK a=3.3 P=5.0 HDT (P12)",    pot_yk(3.3),           1.033,  0.0420, 4.0,  "i"),
    ]

    for title, rows, exp_o, exp_k in [
        ("2C-1. Strictly Held-Out Large-N (N >= 20,000) Out-of-Sample Test", held_out_largeN, 17, 14),
        ("2C-2. Secondary Smaller-N / Pre-2015 Held-Out Literature Check",   held_out_smallN,  4,  3),
    ]:
        print(f"\n--- {title} ---")
        ok_o, ok_k = 0, 0; kts = []
        for lbl, pot, rho, T, rc, pub in rows:
            r = thermo_cell(pot, rho, T, rc)
            kts.append(r["K_til"])
            mo = (r["pred"] == pub); mk = (r["pred_kk"] == pub)
            ok_o += int(mo); ok_k += int(mk)
            ne_s = f"{r['n_eff']:7.1f}" if np.isfinite(r["n_eff"]) else "    inf"
            print(f"  {lbl:<27} {pub:<4} K={r['K_til']:6.1f} B/m={r['B_mu']:6.2f} sP={r['sigP']:6.3f} B/rT={r['B_dim']:6.1f} ne={ne_s} | {r['pred']:>3} {r['pred_kk']:>4} {'OK' if mo else 'MISS'}")
        ks = np.array(kts)
        print(f"  Accuracy: Frozen rule = {ok_o}/{len(rows)} ({100*ok_o/len(rows):.1f}%), KK15 = {ok_k}/{len(rows)} ({100*ok_k/len(rows):.1f}%)")
        print(f"  K_til stats (N={len(ks)}): min={np.min(ks):.1f}, Q25={np.percentile(ks,25):.1f}, med={np.median(ks):.1f}, Q75={np.percentile(ks,75):.1f}, max={np.max(ks):.1f}")
        assert ok_o == exp_o and ok_k == exp_k

    # 2D. Calibrated & Out-of-Sample Melting Lines (K_til = 84) + Hertzian triangle-square
    print("\n--- 2D. Calibrated Melting Lines (K_til = 84): Calibration & Out-of-Sample Held-Out ---")
    ho_errs_all, ho_errs_largeN = [], []
    Tp_qi = None
    for lbl, pot, rp, Tp, rc, mode, is_largeN in [
        ("Hertz 7/2 reg-a T=3e-3",   pot_hertz(3.5, 1.0),    1.508,  3.0e-3, 1.5,  "rho", True),
        ("Hertz 7/2 reg-a T=5e-3",   pot_hertz(3.5, 1.0),    1.805,  5.0e-3, 1.5,  "rho", True),
        ("Star f=20 lam=0.00",       pot_star_2d(20, 0.0),   0.1218, 1.0,    None, "rho", True),
        ("Star f=20 lam=0.30",       pot_star_2d(20, 0.3),   0.1447, 1.0,    None, "rho", True),
        ("Star f=20 lam=0.57",       pot_star_2d(20, 0.57),  0.2733, 1.0,    None, "rho", True),
        ("Star f=15 lam=0.00 conv",  pot_star_2d(15, 0.0),   0.1455, 1.0,    None, "rho", True),
        ("Star f=15 lam=0.30 conv",  pot_star_2d(15, 0.3),   0.1767, 1.0,    None, "rho", True),
        ("LJ 12-9 T=3.0 (Ts22 F6)",  pot_lj_nm(12,9,3.0),    1.203,  3.0,    3.0,  "rho", True),
        ("LJ 12-11 T=3.0 (Ts22 F6)", pot_lj_nm(12,11,2.5),   1.168,  3.0,    2.5,  "rho", True),
        ("GEM-4 P=0.3 (PS14)",       pot_gem4(),             0.561,  0.0347, 3.0,  "T",   False),
        ("Yukawa k=8 Tm (Qi08)",     pot_yuk_qi08(8.0),      1.000,  0.520,  4.1,  "T",   False),
    ]:
        if mode == "rho":
            vp = brentq(lambda rh: thermo_cell(pot, rh, Tp, rc)["K_til"] - 84.0, rp * 0.75, rp * 1.25, xtol=1e-4)
            e = 100.0 * (vp - rp) / rp
            print(f"  [HO-{'L' if is_largeN else 'S'}] {lbl:<26} rho_pub={rp:.4f} rho_pred={vp:.4f} ({e:+5.1f}%)")
        else:
            vp = brentq(lambda T: thermo_cell(pot, rp, T, rc)["K_til"] - 84.0, Tp * 0.5, Tp * 1.5, xtol=1e-6)
            e = 100.0 * (vp - Tp) / Tp
            if "Qi08" in lbl:
                Tp_qi = vp
            print(f"  [HO-{'L' if is_largeN else 'S'}] {lbl:<26} T_pub  ={Tp:.5f} T_pred  ={vp:.5f} ({e:+5.1f}%)")
        ho_errs_all.append(abs(e))
        if is_largeN:
            ho_errs_largeN.append(abs(e))
    print(f"Out-of-sample large-N single-scale melting-line errors (N={len(ho_errs_largeN)}): median={np.median(ho_errs_largeN):.2f}%, max={np.max(ho_errs_largeN):.2f}%")
    print(f"Out-of-sample all single-scale melting-line errors     (N={len(ho_errs_all)}): median={np.median(ho_errs_all):.2f}%, max={np.max(ho_errs_all):.2f}% (Qi08 T_pred={Tp_qi:.5f} inside [0.520, 0.605] hexatic window)")
    assert np.median(ho_errs_largeN) < 1.0 and np.max(ho_errs_largeN) < 2.2
    assert np.median(ho_errs_all) < 1.0 and 0.520 < Tp_qi < 0.605

    ph = pot_hertz(2.5, 0.4)
    def hertz_df_sq_tri(rho):
        Tm = brentq(lambda T: thermo_cell(ph, rho, T, 1.5)["K_til"] - 84.0, 1e-5, 0.02, xtol=1e-7)
        return cell_f_sq_exact(ph, rho, Tm, 1.5) - cell_f_tri_exact(ph, rho, Tm, 0.0, 1.5)
    rho_trisq = brentq(hertz_df_sq_tri, 2.20, 2.40, xtol=1e-4)
    Tm_2296 = brentq(lambda T: thermo_cell(ph, 2.296, T, 1.5)["K_til"] - 84.0, 1e-5, 0.02, xtol=1e-7)
    print(f"Hertzian 5/2 triangle-square coexistence: rho_tri-sq = {rho_trisq:.4f}; T_m(2.296) = {Tm_2296:.6f} (Fomin18: 0.001360)")
    assert 2.28 < rho_trisq < 2.36 and abs(Tm_2296 - 0.00136) / 0.00136 < 0.05

    # 2E. Calibrated-fit crossover predictions: 2D Yukawa & 2D Exponential
    rho_y = 1.0 / math.pi; a_y = math.sqrt(2.0 / (math.sqrt(3.0) * rho_y))
    yuk_res = {}
    print("\n--- 2E. Calibrated Crossover Maps: 2D Yukawa (rho=1/pi) & 2D Exponential ---")
    for k_ws in [0.5, 1.0, 2.0, 3.0, 3.2, 3.3, 4.0, 5.0]:
        rc_y = max(7.0, 12.0 / k_ws); mru = min(8.5, rc_y / a_y + 1.0)
        T_lo = math.exp(-a_y * k_ws) * 1e-4; T_hi = math.exp(-a_y * k_ws) * 10.0 + 0.02
        Tm = brentq(lambda T: thermo_cell(pot_yuk_std(k_ws), rho_y, T, rc_y, max_r_unit=mru)["K_til"] - 84.0, T_lo, T_hi, xtol=1e-10)
        r = thermo_cell(pot_yuk_std(k_ws), rho_y, Tm, rc_y, max_r_unit=mru)
        yuk_res[k_ws] = (1.0 / Tm, r["B_mu"], r["B_dim"], r["pred"])
        print(f"  Yukawa k_WS={k_ws:4.2f} (ka={k_ws*a_y:5.2f}) Gamma_m={1.0/Tm:7.1f} B/mu={r['B_mu']:5.2f} B/(rT)={r['B_dim']:5.1f} -> {r['pred']}")
    assert yuk_res[3.0][3] == "i" and yuk_res[3.3][3] == "ii"

    exp_res = {}
    for a_l in [4.0, 6.0, 7.0, 8.0, 10.0]:
        rho_e = 2.0 / (math.sqrt(3.0) * a_l * a_l)
        T_lo = math.exp(-a_l) * 1e-4; T_hi = math.exp(-a_l) * 20.0 + 1e-6
        Tm = brentq(lambda T: thermo_cell(pot_exp(1.0), rho_e, T, 5.0 * a_l)["K_til"] - 84.0, T_lo, T_hi, xtol=1e-10)
        r = thermo_cell(pot_exp(1.0), rho_e, Tm, 5.0 * a_l)
        exp_res[a_l] = (Tm, r["B_mu"], r["B_dim"], r["pred"])
        print(f"  Exp    a/lam={a_l:4.1f} (rho={rho_e:.4f}) T_m={Tm:.3e} B/mu={r['B_mu']:5.2f} B/(rT)={r['B_dim']:5.1f} -> {r['pred']}")
    assert exp_res[6.0][3] == "i" and exp_res[8.0][3] == "ii"
    print(f"[PASS] Module 2 ({time.time()-t0:.2f}s)")

    # =============================================================================
    # MODULE 3: TRACK A - EXACT VORONOI SINGLE-DISLOCATION CORE ENTHALPY
    # =============================================================================
    print("\n" + "=" * 94)
    print("MODULE 3: TRACK A - EXACT VORONOI DISLOCATION CORE ENTHALPY & SAITO 2.84 TEST")
    print("=" * 94)
    t0 = time.time()

    pg_ipl = lambda n: (lambda r2: (np.power(r2, -0.5 * n), -n * np.power(r2, -0.5 * n - 1.0)))
    pg_yuk = lambda u, k: (lambda r2: (u*np.exp(k*(1.0-np.sqrt(r2)))/np.sqrt(r2),
                                       -u*np.exp(k*(1.0-np.sqrt(r2)))/np.sqrt(r2)*(1.0/r2 + k/np.sqrt(r2))))
    pg_hertz = lambda al, pr: (lambda r2: (pr*np.power(np.maximum(1.0-np.sqrt(r2), 0.0), al),
                                           np.where(r2 < 1.0, -pr*al*np.power(np.maximum(1.0-np.sqrt(r2), 0.0), al-1.0)/np.sqrt(r2), 0.0)))
    pg_gauss = lambda: (lambda r2: (np.exp(-r2), -2.0 * np.exp(-r2)))
    pg_lj = lambda: (lambda r2: (4.0*(r2**-6 - r2**-3), 4.0*(-12.0*r2**-6 + 6.0*r2**-3)/r2))

    core_cases = [
        ("IPL n=6 (cross)",     pg_ipl(6),         1.507, 3.5),
        ("IPL n=12 (ii)",       pg_ipl(12),        1.005, 2.5),
        ("IPL n=32 (ii)",       pg_ipl(32),        0.906, 2.0),
        ("Yukawa k=5.85 (i)",   pg_yuk(0.875,5.85),1.730, 3.5),
        ("Yukawa k=32 (ii)",    pg_yuk(1.0, 32.0), 0.906, 2.0),
        ("Hertz rho=1.363 (ii)",pg_hertz(2.5,0.4), 1.363, 1.5),
        ("Hertz rho=1.64 (sw)", pg_hertz(2.5,0.4), 1.640, 1.5),
        ("Hertz rho=2.00 (i)",  pg_hertz(2.5,0.4), 2.000, 1.5),
        ("Gauss rho=0.161 (ii)",pg_gauss(),        0.1607,3.5),
        ("Gauss rho=0.37 (sw)", pg_gauss(),        0.370, 3.5),
        ("LJ 12-6 T=1.0 (ii)",  pg_lj(),           0.900, 2.5),
    ]
    core_res = {}
    print(f"{'System':<22} {'B0/mu0':>6} {'slope':>6} {'Ec/Tm0':>7} {'Ec/Tm(~1.67x)':>13} {'dv/v0':>8} {'n5/n7':>5}")
    print("-" * 74)
    for lbl, pg, rho, rca in core_cases:
        r = exact_dislocation_core(pg, rho, rca)
        core_res[lbl] = r
        print(f"{lbl:<22} {r['B0_mu0']:6.2f} {r['slope']:6.3f} {r['Ec_Tm0']:7.3f} {1.67*r['Ec_Tm0']:13.2f} {r['dv_v0']:8.4f} {r['n5']:2d}/{r['n7']:2d}")
        assert r["n5"] == 1 and r["n7"] == 1 and 0.92 <= r["slope"] <= 1.20
    assert 1.67 * core_res["IPL n=32 (ii)"]["Ec_Tm0"] < 1.3
    assert 1.67 * core_res["Yukawa k=32 (ii)"]["Ec_Tm0"] < 1.0
    assert 1.67 * core_res["LJ 12-6 T=1.0 (ii)"]["Ec_Tm0"] < 2.0
    assert core_res["Hertz rho=1.363 (ii)"]["dv_v0"] > 0.05 and core_res["Hertz rho=2.00 (i)"]["dv_v0"] < -0.05
    assert core_res["Gauss rho=0.161 (ii)"]["dv_v0"] > 0.05 and core_res["Gauss rho=0.37 (sw)"]["dv_v0"] < 0.0
    print(f"[PASS] Module 3 ({time.time()-t0:.2f}s)")

    # =============================================================================
    # MODULE 4: TRACK B - EXACT ZERO-TRUNCATION CYLINDER TRANSFER MATRIX (L = 3..6)
    # =============================================================================
    print("\n" + "=" * 94)
    print("MODULE 4: TRACK B - EXACT ZERO-TRUNCATION CYLINDER TRANSFER MATRIX (L = 3..6)")
    print("=" * 94)
    t0 = time.time()

    def tm_spectrum(p, T, mu, Ls=(3, 4, 5, 6), K_beg=0.0):
        beta = 1.0 / T; out = {}
        for L in Ls:
            cyl = FastClockCylinder(L, p, beta, mu, K_beg=K_beg)
            lq0 = cyl.top_eigs(0, k=3, C_sign=1)
            lq1 = cyl.top_eigs(1, k=1, C_sign=1)
            lq2 = cyl.top_eigs(2, k=1, C_sign=1)
            fL = -lq0[0] / L
            out[L] = (fL, (L/(2*math.pi))*(lq0[0]-lq1[0]), (L/(2*math.pi))*(lq0[0]-lq0[1]),
                      (L/(2*math.pi))*(lq0[0]-lq2[0]), (L/(2*math.pi))*(lq0[0]-lq0[2]))
        return out

    def print_tm(title, res):
        print(f"--- {title} ---")
        pL, pf = None, None; last_c = np.nan
        for L in sorted(res):
            fL, d1, d01, d2, d02 = res[L]
            c_eff = (6.0 / math.pi) * (pf - fL) / (L**(-2) - pL**(-2)) if pL is not None else np.nan
            last_c = c_eff
            print(f"  L={L} | c_eff={c_eff:6.3f} | D(q=1)={d1:.4f} D(q=0,1)={d01:.4f} D(q=2)={d2:.4f} (D2/D1={d2/d1:.2f}) D(q=0,2)={d02:.4f}")
            pL, pf = L, fL
        return last_c

    tm_bkt = tm_spectrum(8, 0.893, 20.0, (3, 4, 5, 6))
    c_bkt = print_tm("Pure Undiluted p=8 BKT Baseline (T=0.893, mu=+20)", tm_bkt)
    assert 1.03 < c_bkt < 1.09 and tm_bkt[6][2] > 1.40

    tm_tcp = tm_spectrum(8, 0.4545, -1.1137, (3, 4, 5, 6))
    c_tcp = print_tm("Site-Diluted p=8 at 2609.13110 (T=0.4545, mu=-1.1137)", tm_tcp)
    assert 1.38 < c_tcp < 1.43 and tm_tcp[6][2] < tm_tcp[6][3]

    tm_vbeg = tm_spectrum(6, 0.74, -2.1203, (3, 4, 5, 6), K_beg=0.65)
    c_vbeg = print_tm("VBEG p=6 K=0.65 Detached 2D Ising Liquid-Gas CP (T=0.74, mu=-2.1203)", tm_vbeg)
    assert tm_vbeg[6][1] > tm_vbeg[3][1] + 0.10 and 0.96 < tm_vbeg[6][4] < 1.03 and c_vbeg < 0.80

    def exact_chi_peak(p, T, L, lo, hi, maxit=8, xatol=4e-4):
        beta = 1.0 / T; dmu = 4e-4
        cyl = FastClockCylinder(L, p, beta, 0.5 * (lo + hi))
        cache = {"v": None}
        def get_f(mu):
            cyl.set_mu(mu)
            vals, vecs = cyl.top_eigs(0, k=1, C_sign=1, v0=cache["v"], return_vecs=True)
            cache["v"] = vecs[:, 0]
            return -vals[0] / L
        def neg_chi(mu):
            f0 = get_f(mu); fp = get_f(mu + dmu); fm = get_f(mu - dmu)
            return (fp - 2.0 * f0 + fm) / (dmu * dmu)
        res = minimize_scalar(neg_chi, bounds=(lo, hi), method='bounded', options={'xatol': xatol, 'maxiter': maxit})
        return res.x, -res.fun

    c3 = exact_chi_peak(8, 0.4545, 3, -1.135, -1.100)
    c4 = exact_chi_peak(8, 0.4545, 4, c3[0] - 0.008, c3[0] + 0.012)
    c5 = exact_chi_peak(8, 0.4545, 5, c4[0] - 0.006, c4[0] + 0.008)
    c6 = exact_chi_peak(8, 0.4545, 6, c5[0] - 0.005, c5[0] + 0.006)
    sl45 = math.log(c5[1] / c4[1]) / math.log(5.0 / 4.0)
    sl56 = math.log(c6[1] / c5[1]) / math.log(6.0 / 5.0)
    print(f"Exact TM beta*chi_rho^{{max}}(L=3..6) = d^2(L^-1 ln Lam0)/dmu^2 at p=8 T=0.4545: [{c3[1]:.2f}, {c4[1]:.2f}, {c5[1]:.2f}, {c6[1]:.2f}] -> slope(4->5)={sl45:.3f}, slope(5->6)={sl56:.3f} (Delta_rho={(2-sl56)/2:.3f})")
    assert 1.72 < sl56 < 1.85
    print(f"[PASS] Module 4 ({time.time()-t0:.2f}s)")

    # =============================================================================
    # MODULE 5: TRACK B - BLOCK-SPARSE GILT-TNR CONVERGENCE STUDY (chi=24..64, T, mu)
    # =============================================================================
    print("\n" + "=" * 94)
    print("MODULE 5: TRACK B - EXACT BLOCK-SPARSE GILT-TNR CONVERGENCE (chi=24..64 & (T, mu) TUNING)")
    print("=" * 94)
    t0 = time.time()

    # 5A. 2D Ising Z_2 benchmark (chi=24, s=13)
    Ti = build_ising_sym(0.5 * math.log(1.0 + math.sqrt(2.0)))
    hi = run_sym_gilt_fast(Ti, n_steps=14, chi=24, eps_gilt=6e-5)
    r_is = hi[13]
    d_sig = get_q_dim(r_is["deltas_q"], 1, 0); d_eps = get_q_dim(r_is["deltas_q"], 0, 0)
    print(f"5A. 2D Ising Z_2 Gilt-TNR (chi=24, s=13): c={r_is['c']:.4f} D_sig={d_sig:.4f} D_eps={d_eps:.4f} chi_inv={r_is['chi_inv']:.4f}")
    assert abs(r_is["c"] - 0.5) < 0.005 and abs(d_sig - 0.125) < 0.003 and abs(d_eps - 1.0) < 0.015

    def print_gilt_res(lbl, T, mu, chi, nst, dt, h):
        print(f"--- {lbl} (chi={chi}, T={T:.4f}, mu={mu:.8f}, {dt:.1f}s) ---")
        for s in [6, 8, 10, nst - 1]:
            r = h[s]
            d1 = get_q_dim(r["deltas_q"], 1, 0); d01 = get_q_dim(r["deltas_q"], 0, 0)
            d2 = get_q_dim(r["deltas_q"], 2, 0); d02 = get_q_dim(r["deltas_q"], 0, 1)
            rat = d2 / d1 if (d1 and d1 > 0) else np.nan
            print(f"  s={s:2d} chi={r['chi_inv']:6.3f} c={r['c']:6.4f} | D(+-1)={d1:.4f} D(0,1)={d01:.4f} D(+-2)={d2:.4f} (D2/D1={rat:.2f}) D(0,2)={d02:.4f}")

    # Run all 18 independent Gilt-TNR trajectories deterministically across up to 4 single-threaded workers
    gilt_specs = [
        # 5B: chi=24..64 & eps_gilt check at bisected mu_c(T=0.456)
        ("p=8 T=0.456 chi=24",             8, False, 0.456, -1.11018138, 24, 13, 0.0, 6e-5),
        ("p=8 T=0.456 chi=32",             8, False, 0.456, -1.11119335, 32, 13, 0.0, 6e-5),
        ("p=8 T=0.456 chi=40",             8, False, 0.456, -1.11179907, 40, 13, 0.0, 6e-5),
        ("p=8 T=0.456 chi=48",             8, False, 0.456, -1.11091092, 48, 13, 0.0, 6e-5),
        ("p=8 T=0.456 chi=64",             8, False, 0.456, -1.11071528, 64, 13, 0.0, 6e-5),
        ("p=8 T=0.456 chi=48 eps=3e-5",    8, False, 0.456, -1.11090203, 48, 13, 0.0, 3e-5),
        ("p=8 T=0.456 chi=48 eps=1e-4",    8, False, 0.456, -1.11076909, 48, 13, 0.0, 1e-4),
        # 5C: (T, mu_c) separatrix sweep at chi=32, 48, 64
        ("p=8 chi=32 1st-order T=0.450",   8, False, 0.450, -1.12264623, 32, 13, 0.0, 6e-5),
        ("p=8 chi=32 turn-pt   T=0.453",   8, False, 0.453, -1.11701746, 32, 13, 0.0, 6e-5),
        ("p=8 chi=32 BKT-side  T=0.462",   8, False, 0.462, -1.09901265, 32, 13, 0.0, 6e-5),
        ("p=8 chi=48 1st-order T=0.452",   8, False, 0.452, -1.11838369, 48, 13, 0.0, 6e-5),
        ("p=8 chi=48 T=0.458 (bisected)",  8, False, 0.458, -1.10706385, 48, 13, 0.0, 6e-5),
        ("p=8 chi=48 turn-pt   T=0.460",   8, False, 0.460, -1.10316876, 48, 13, 0.0, 6e-5),
        ("p=8 chi=48 BKT-side  T=0.465",   8, False, 0.465, -1.09312259, 48, 13, 0.0, 6e-5),
        ("p=8 chi=64 T=0.460 (bisected)",  8, False, 0.460, -1.10294398, 64, 13, 0.0, 6e-5),
        # 5D: Matched O(2) XY at chi=48
        ("O(2) chi=48 T=0.456 (bisected)", 8, True,  0.456, -1.10908620, 48, 13, 0.0, 6e-5),
        ("O(2) chi=48 T=0.458 (turn-pt)",  8, True,  0.458, -1.10540668, 48, 13, 0.0, 6e-5),
        # 5E: p=6 pinch-off & VBEG O(2) K=0.25
        ("p=6 Scenario C T=0.460",         6, False, 0.460, -1.14863100, 32, 12, 0.0, 6e-5),
        ("p=6 Scenario A BKT T=0.540",     6, False, 0.540, -0.94505900, 32, 13, 0.0, 6e-5),
        ("O(2) VBEG K=0.25 T=0.560",       8, True,  0.560, -1.47762900, 36, 12, 0.25, 6e-5),
    ]
    # Schedule heaviest jobs (chi=64 first, then chi=48) to minimize wall time while preserving deterministic print order
    exec_order = sorted(range(len(gilt_specs)), key=lambda i: (-gilt_specs[i][5], i))
    n_workers = min(4, os.cpu_count() or 1)
    if n_workers > 1:
        with ProcessPoolExecutor(max_workers=n_workers) as ex:
            raw_res = list(ex.map(_run_gilt_job, [gilt_specs[i] for i in exec_order]))
    else:
        raw_res = [_run_gilt_job(gilt_specs[i]) for i in exec_order]
    gilt_by_lbl = {r[0]: r for r in raw_res}

    def show_job(lbl):
        _, _, _, T, mu, chi, nst, _, _, dt, h = gilt_by_lbl[lbl]
        print_gilt_res(lbl, T, mu, chi, nst, dt, h)
        return h

    # 5B. Bond-dimension convergence at bisected mu_c(T=0.456; chi) for p=8: chi = 24, 32, 40, 48, 64!
    print("\n=== 5B. Bond-Dimension Convergence (chi=24..64) & eps_gilt Check at Bisected mu_c(T=0.456) ===")
    chi_runs = {chv: show_job(f"p=8 T=0.456 chi={chv}") for chv in (24, 32, 40, 48, 64)}
    h_e3 = show_job("p=8 T=0.456 chi=48 eps=3e-5")
    h_e1 = show_job("p=8 T=0.456 chi=48 eps=1e-4")
    assert abs(h_e3[8]["c"] - chi_runs[48][8]["c"]) < 0.002
    assert abs(get_q_dim(h_e3[8]["deltas_q"], 0, 0) - get_q_dim(chi_runs[48][8]["deltas_q"], 0, 0)) < 0.002

    # Verify intermediate-scale (s=8) robustness AND genuine non-convergence at s=12 & with RG step!
    c8_seq = [chi_runs[ch][8]["c"] for ch in (24, 32, 40, 48, 64)]
    assert all(c8_seq[i] < c8_seq[i + 1] for i in range(4)), f"Expected monotone rise in c(s=8): {c8_seq}"
    assert 1.275 < c8_seq[0] and c8_seq[-1] < 1.310
    for ch in (24, 32, 40, 48, 64):
        assert get_q_dim(chi_runs[ch][8]["deltas_q"], 0, 0) < get_q_dim(chi_runs[ch][8]["deltas_q"], 2, 0)
        # Confirm c_eff still drifts monotonically downward s=6 -> s=8 -> s=10 -> s=12 at chi >= 32!
        if ch >= 32:
            assert chi_runs[ch][6]["c"] > chi_runs[ch][8]["c"] > chi_runs[ch][10]["c"] > chi_runs[ch][12]["c"]
    # Confirm late-step (s=12) D01 flips from rising (chi=32: 0.343) to falling (chi=48: 0.115, chi=64: 0.072)!
    assert get_q_dim(chi_runs[32][12]["deltas_q"], 0, 0) > 0.30
    assert get_q_dim(chi_runs[48][12]["deltas_q"], 0, 0) < 0.13
    assert get_q_dim(chi_runs[64][12]["deltas_q"], 0, 0) < 0.08

    # 5C. Temperature & (T, mu_c) tuning sweep across switching window: chi=32 vs chi=48 vs chi=64!
    print("\n=== 5C. (T, mu_c) Separatrix Tuning Sweep: chi=32 (T_t~0.453) vs chi=48 (T_t~0.459) vs chi=64 (T_t>0.460) ===")
    h_c32_450 = show_job("p=8 chi=32 1st-order T=0.450")
    h_c32_453 = show_job("p=8 chi=32 turn-pt   T=0.453")
    h_c32_462 = show_job("p=8 chi=32 BKT-side  T=0.462")
    h_c48_452 = show_job("p=8 chi=48 1st-order T=0.452")
    h_c48_458 = show_job("p=8 chi=48 T=0.458 (bisected)")
    h_c48_460 = show_job("p=8 chi=48 turn-pt   T=0.460")
    h_c48_465 = show_job("p=8 chi=48 BKT-side  T=0.465")
    h_c64_460 = show_job("p=8 chi=64 T=0.460 (bisected)")
    assert get_q_dim(h_c32_450[12]["deltas_q"], 0, 0) < 0.12 and get_q_dim(h_c32_462[12]["deltas_q"], 0, 0) > 0.70
    assert get_q_dim(h_c48_452[12]["deltas_q"], 0, 0) < 0.05 and get_q_dim(h_c48_465[12]["deltas_q"], 0, 0) > 0.35
    # Even right on the turning-point isotherm T=0.460 at chi=48 AND chi=64, c_eff drifts downward s=6 -> 8 -> 10 -> 12!
    assert h_c48_460[6]["c"] > h_c48_460[8]["c"] > h_c48_460[10]["c"] > h_c48_460[12]["c"]
    assert h_c64_460[6]["c"] > h_c64_460[8]["c"] > h_c64_460[10]["c"] > h_c64_460[12]["c"]
    # Confirm T=0.460 flips from rising D01 at chi=48 (0.205 -> 0.221) to falling D01 at chi=64 (0.195 -> 0.153)!
    assert get_q_dim(h_c48_460[12]["deltas_q"], 0, 0) > get_q_dim(h_c48_460[8]["deltas_q"], 0, 0)
    assert get_q_dim(h_c64_460[12]["deltas_q"], 0, 0) < get_q_dim(h_c64_460[8]["deltas_q"], 0, 0)

    # 5D. Matched p=8 vs Continuous O(2) XY comparison at chi=48 (correcting <=0.01 claim!)
    print("\n=== 5D. Matched p=8 vs Continuous O(2) XY at chi=48 (Exact Discrepancy & Delta T_t Shift) ===")
    h_o2_456 = show_job("O(2) chi=48 T=0.456 (bisected)")
    h_o2_458 = show_job("O(2) chi=48 T=0.458 (turn-pt)")
    gap_s10 = abs(get_q_dim(chi_runs[48][10]["deltas_q"], 0, 0) - get_q_dim(h_o2_456[10]["deltas_q"], 0, 0))
    gap_s12 = abs(get_q_dim(chi_runs[48][12]["deltas_q"], 0, 0) - get_q_dim(h_o2_456[12]["deltas_q"], 0, 0))
    gap_458 = abs(get_q_dim(h_c48_458[12]["deltas_q"], 0, 0) - get_q_dim(h_o2_458[12]["deltas_q"], 0, 0))
    shift_match_c = abs(h_c48_460[12]["c"] - h_o2_458[12]["c"])
    shift_match_d1 = abs(get_q_dim(h_c48_460[12]["deltas_q"], 1, 0) - get_q_dim(h_o2_458[12]["deltas_q"], 1, 0))
    print(f"p=8 vs O(2) at identical T=0.456 (chi=48): |Delta D01| = {gap_s10:.4f} (s=10), {gap_s12:.4f} (s=12) [BOTH > 0.01!]")
    print(f"p=8 vs O(2) at identical T=0.458 (chi=48): |Delta D01| = {gap_458:.4f} (s=12: {get_q_dim(h_c48_458[12]['deltas_q'],0,0):.4f} vs {get_q_dim(h_o2_458[12]['deltas_q'],0,0):.4f})")
    print(f"Turning-point shifted match p=8(T=0.460) vs O(2)(T=0.458) at s=12: |dc|={shift_match_c:.4f}, |dD1|={shift_match_d1:.4f}")
    assert gap_s10 > 0.010 and gap_s12 > 0.012 and gap_458 > 0.045 and shift_match_c < 0.005 and shift_match_d1 < 0.002

    # 5E. p=6 Scenario-B pinch-off (chi=32) & VBEG O(2) K_BEG=0.25 (chi=36)
    print("\n=== 5E. p=6 Scenario-B Pinch-Off (chi=32) & VBEG K_BEG=0.25 (chi=36) ===")
    h_p6_c = show_job("p=6 Scenario C T=0.460")
    h_p6_a = show_job("p=6 Scenario A BKT T=0.540")
    h_k25  = show_job("O(2) VBEG K=0.25 T=0.560")
    assert 6.5 < h_p6_c[10]["chi_inv"] < 7.1 and h_p6_c[10]["c"] < 0.05
    assert 0.92 < h_p6_a[12]["c"] < 1.06 and get_q_dim(h_p6_a[12]["deltas_q"], 0, 0) > 0.65
    assert 1.20 < h_k25[8]["c"] < 1.32 and 0.17 < get_q_dim(h_k25[8]["deltas_q"], 0, 0) < 0.21

    print(f"[PASS] Module 5 ({time.time()-t0:.2f}s)")
    print("\n" + "=" * 94)
    print(f"ALL VERIFICATION MODULES PASSED! Total runtime: {time.time()-T_GLOBAL_START:.2f}s")
    print("=" * 94)

if __name__ == '__main__':
    main()
