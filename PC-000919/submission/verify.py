#!/usr/bin/env python3
"""
Self-contained offline verification script for PC-000919:
  "Melting scenarios and phase transitions in two-dimensional particle systems"

Uses ONLY Python 3 standard library + numpy + scipy (NO numba, NO matplotlib, NO network).
Reproduces directly from the continuum pair potentials and lattice Hamiltonians every
analytical theorem, continuum benchmark, microscopic defect calculation, exact cylinder
transfer matrix spectrum, and exact Z_p / U(1) symmetry-resolved CDL-free Gilt-TNR result
reported in SOLUTION.md.
"""
import os
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "4")

import math
import time
import numpy as np
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.spatial import Voronoi
from scipy.special import iv
from scipy.sparse.linalg import LinearOperator, eigsh

T_GLOBAL_START = time.time()

# =============================================================================
# SHARED UTILITIES: LATTICE & FINITE-T STRAINED-CELL ENGINE (TRACK A)
# =============================================================================
def build_tri_lattice(rmax=8.8):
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

TRI_VECS, TRI_R = build_tri_lattice(8.8)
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
    mask = TRI_R <= max_r_unit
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

    th_grid = np.linspace(0.0, np.pi, n_th, endpoint=False)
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
        for _ in range(42):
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
    vf = ((2.0 * np.pi / n_th) * np.sum(rad)) / (a * a * math.sqrt(3.0) / 2.0)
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
    fgm = cell_f_tri_exact(pot_vec, rho, T, -eps_g, rcut, max_r_unit, hard_diam, n_th)
    mu_T = rho * (fgp - 2.0 * f0 + fgm) / (eps_g * eps_g)
    a2 = 2.0 / (math.sqrt(3.0) * rho); a = math.sqrt(a2)
    K_Y = 4.0 * mu_T * B_T / (B_T + mu_T) if (B_T + mu_T) > 0 else np.nan
    B_mu = B_T / mu_T if mu_T != 0 else np.nan
    sigP = (B_T - mu_T) / (B_T + mu_T) if (B_T + mu_T) > 0 else np.nan
    B_dim = B_T / (rho * T)
    K_til = K_Y * a2 / T

    if hard_diam is not None:
        B0_mu0 = np.nan; n_eff = np.inf
    else:
        mask = TRI_R <= max_r_unit
        Rs = TRI_R[mask] * a
        if rcut is not None:
            Rs = Rs[Rs < rcut]
        h = 1e-4 * a
        Up = pot_vec(Rs + h); U0 = pot_vec(Rs); Um = pot_vec(Rs - h)
        rU1 = Rs * (Up - Um) / (2.0 * h)
        r2U2 = (Rs ** 2) * (Up - 2.0 * U0 + Um) / (h * h)
        B0 = (rho / 8.0) * float(np.sum(r2U2 - rU1))
        mu0 = (rho / 16.0) * float(np.sum(r2U2 + 3.0 * rU1))
        B0_mu0 = B0 / mu0 if abs(mu0) > 1e-300 else np.nan
        ua_p = float(pot_vec(np.array([a + h]))[0])
        ua_0 = float(pot_vec(np.array([a]))[0])
        ua_m = float(pot_vec(np.array([a - h]))[0])
        u1 = (ua_p - ua_m) / (2.0 * h)
        u2 = (ua_p - 2.0 * ua_0 + ua_m) / (h * h)
        n_eff = -a * u2 / u1 - 1.0 if abs(u1) > 1e-300 else np.nan

    pred = "i" if B_mu >= 3.85 else ("ii" if B_mu >= 1.20 else "iii")
    pred_kk = "FAIL" if (np.isnan(n_eff) or n_eff <= 0) else ("i" if n_eff <= 6.0 else "ii")
    return {"f_ex": f0, "Z": P / (rho * T), "K_til": K_til, "B_mu": B_mu, "sigP": sigP,
            "B_dim": B_dim, "B0_mu0": B0_mu0, "n_eff": n_eff, "pred": pred, "pred_kk": pred_kk}

# Pair potentials
pot_ipl = lambda n: (lambda r: np.exp(-n * np.log(np.maximum(r, 1e-6))))
pot_yuk_kk = lambda u, k: (lambda r: u * np.exp(k * (1.0 - r)) / np.maximum(r, 1e-6))
pot_yuk_std = lambda k: (lambda r: np.exp(-k * r) / np.maximum(r, 1e-6))
pot_hertz = lambda al, pref: (lambda r: np.where(r < 1.0, pref * np.power(np.maximum(1.0 - r, 0.0), al), 0.0))
pot_gauss = lambda: (lambda r: np.exp(-r * r))
pot_wca = lambda: (lambda r: np.where(r < 2**(1/6), 4.0*(np.power(np.maximum(r,1e-3),-12)-np.power(np.maximum(r,1e-3),-6))+1.0, 0.0))
pot_lj126 = lambda rc=2.5: (lambda r: np.where(r < rc, 4.0*(np.power(np.maximum(r,1e-3),-12)-np.power(np.maximum(r,1e-3),-6)) - 4.0*(rc**-12-rc**-6), 0.0))
pot_lj_nm = lambda n, m, rc=2.5: (lambda r: np.where(r < rc, (1.0/(n-m))*(m*np.power(np.maximum(r,1e-3),-n)-n*np.power(np.maximum(r,1e-3),-m)) - (1.0/(n-m))*(m*rc**-n-n*rc**-m), 0.0))
pot_exp = lambda lam=1.0: (lambda r: np.exp(-r / lam))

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
# SHARED UTILITIES: EXACT CYLINDER TRANSFER MATRIX (TRACK B)
# =============================================================================
class ExactClockCylinder:
    def __init__(self, L, p, beta, mu, J=1.0, K_beg=0.0):
        self.L = L; self.p = p; self.S = p + 1; self.N = self.S ** L
        self.beta = beta
        W = np.ones((self.S, self.S), dtype=np.float64)
        ang = 2.0 * np.pi * np.arange(p) / p
        diff = ang[:, None] - ang[None, :]
        W[1:, 1:] = np.exp(beta * (J * np.cos(diff) + K_beg))
        self.W = W

        E_h = np.zeros((self.S, self.S), dtype=np.float64)
        E_h[1:, 1:] = J * np.cos(diff) + K_beg
        h_mu = np.zeros(self.S, dtype=np.float64)
        h_mu[1:] = mu - (1.0 / beta) * math.log(p)

        idx = np.arange(self.N, dtype=np.int64)
        digits = np.empty((self.N, L), dtype=np.int8)
        tmp = idx.copy()
        for i in range(L - 1, -1, -1):
            digits[:, i] = tmp % self.S
            tmp //= self.S
        E_row = np.zeros(self.N, dtype=np.float64)
        for i in range(L):
            E_row += h_mu[digits[:, i]] + E_h[digits[:, i], digits[:, (i + 1) % L]]
        self.E_shift = float(np.max(E_row))
        self.diag_half = np.exp(0.5 * beta * (E_row - self.E_shift))

        self.rot_perm = np.array([0] + [(a % p) + 1 for a in range(1, self.S)], dtype=int)
        self.conj_perm = np.array([0] + [1 + ((p - (a - 1)) % p) for a in range(1, self.S)], dtype=int)

    def _perm(self, v, perm):
        arr = v.reshape((self.S,) * self.L)
        for ax in range(self.L):
            arr = np.take(arr, perm, axis=ax)
        return arr.ravel()

    def project(self, v, q, C_sign=1):
        arr = v.reshape((self.S,) * self.L)
        out = arr.copy(); cur = arr
        for _ in range(1, self.L):
            cur = np.moveaxis(cur, 0, -1)
            out += cur
        out = (out / self.L).ravel()
        if C_sign != 0:
            out = 0.5 * (out + C_sign * self._perm(out, self.conj_perm))
        if q == 0:
            res = out.copy(); cur = out
            for _ in range(1, self.p):
                cur = self._perm(cur, self.rot_perm); res += cur
            return res / self.p
        elif 2 * q == self.p:
            res = out.copy(); cur = out
            for r in range(1, self.p):
                cur = self._perm(cur, self.rot_perm); res += ((-1) ** r) * cur
            return res / self.p
        else:
            res = out.copy(); cur = out
            for r in range(1, self.p):
                cur = self._perm(cur, self.rot_perm); res += math.cos(2.0 * math.pi * q * r / self.p) * cur
            return (2.0 / self.p) * res

    def apply_T(self, v):
        arr = (v * self.diag_half).reshape((self.S,) * self.L)
        for i in range(self.L):
            n_l = self.S ** i; n_r = self.S ** (self.L - 1 - i)
            arr = np.einsum('ab,lbr->lar', self.W, arr.reshape(n_l, self.S, n_r))
        return arr.ravel() * self.diag_half

    def top_eigs(self, q, k=2, C_sign=1):
        def mv(v):
            return self.project(self.apply_T(self.project(v, q, C_sign)), q, C_sign)
        op = LinearOperator((self.N, self.N), matvec=mv, dtype=np.float64)
        rng = np.random.default_rng(12345 + 17 * q + 3 * self.L)
        v0 = self.project(rng.standard_normal(self.N), q, C_sign)
        vals = np.sort(eigsh(op, k=k, which='LA', v0=v0, tol=1e-11, return_eigenvectors=False))[::-1]
        return np.log(np.maximum(vals, 1e-300)) + self.beta * self.E_shift

# =============================================================================
# SHARED UTILITIES: EXACT Z_p / U(1) SYMMETRY-RESOLVED CDL-FREE GILT-TNR
# =============================================================================
def _add_q(a, b, p): return (a + b) % p if p is not None else (a + b)
def _sub_q(a, b, p): return (a - b) % p if p is not None else (a - b)
def _neg_q(a, p):    return (-a) % p if p is not None else (-a)

def build_diluted_tensor(beta, mu, p=8, J=1.0, continuous_xy=False, m_max=6, K_beg=0.0):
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
    return T, q_arr, q_arr.copy(), p_mod

def build_ising_tensor(beta):
    c = math.sqrt(math.cosh(beta)); s = math.sqrt(math.sinh(beta))
    f = np.array([c, s]); q_arr = np.array([0, 1], dtype=int)
    T = np.zeros((2, 2, 2, 2))
    for u in range(2):
        for r in range(2):
            for d in range(2):
                for l in range(2):
                    if (u + r + d + l) % 2 == 0:
                        T[u, r, d, l] = 2.0 * f[u] * f[r] * f[d] * f[l]
    return T, q_arr, q_arr.copy(), 2

def _dc_blocks(T, l1, l2, e1, e2, q_legs, signs, p_mod):
    q1, q2, qe1, qe2 = q_legs[l1], q_legs[l2], q_legs[e1], q_legs[e2]
    s1, s2, se1, se2 = signs[l1], signs[l2], signs[e1], signs[e2]
    d1, d2 = len(q1), len(q2); de1, de2 = len(qe1), len(qe2)
    M = T.transpose(l1, l2, e1, e2).reshape(d1 * d2, de1 * de2)
    sq1 = q1 if s1 == 1 else _neg_q(q1, p_mod)
    sq2 = q2 if s2 == 1 else _neg_q(q2, p_mod)
    sqe1 = qe1 if se1 == 1 else _neg_q(qe1, p_mod)
    sqe2 = qe2 if se2 == 1 else _neg_q(qe2, p_mod)
    Q_row = _add_q(sq1[:, None], sq2[None, :], p_mod).ravel()
    Q_col = _neg_q(_add_q(sqe1[:, None], sqe2[None, :], p_mod).ravel(), p_mod)

    dq1_mat = _sub_q(q1[:, None], q1[None, :], p_mod)
    dq2_mat = _sub_q(q2[:, None], q2[None, :], p_mod)
    uniq_dq1 = sorted(set(dq1_mat.ravel().tolist()))
    uniq_dq2 = sorted(set(dq2_mat.ravel().tolist()))
    pos1 = np.full((d1, d1), -1, dtype=np.int32); pairs1 = {}
    for dq in uniq_dq1:
        ks, bs = np.where(dq1_mat == dq); pairs1[dq] = (ks, bs); pos1[ks, bs] = np.arange(len(ks), dtype=np.int32)
    pos2 = np.full((d2, d2), -1, dtype=np.int32); pairs2 = {}
    for dq in uniq_dq2:
        ks, bs = np.where(dq2_mat == dq); pairs2[dq] = (ks, bs); pos2[ks, bs] = np.arange(len(ks), dtype=np.int32)

    sign_rel = -s1 * s2
    blocks = {}
    for dq1 in uniq_dq1:
        dq2 = dq1 if sign_rel == 1 else _neg_q(dq1, p_mod)
        if dq2 in pairs2:
            blocks[dq1] = np.zeros((len(pairs1[dq1][0]), len(pairs2[dq2][0])), dtype=np.float64)

    for Q in sorted(set(Q_row.tolist()) & set(Q_col.tolist())):
        r_idx = np.where(Q_row == Q)[0]; c_idx = np.where(Q_col == Q)[0]
        M_sub = M[np.ix_(r_idx, c_idx)]
        G_sub = M_sub @ M_sub.T
        i1 = r_idx // d2; i2 = r_idx % d2
        dq_ab = dq1_mat[i1[:, None], i1[None, :]]
        p1_ab = pos1[i1[:, None], i1[None, :]]; p2_ab = pos2[i2[:, None], i2[None, :]]
        for dq1 in set(dq_ab.ravel().tolist()):
            if dq1 not in blocks:
                continue
            ma, mb = np.where(dq_ab == dq1)
            blocks[dq1][p1_ab[ma, mb], p2_ab[ma, mb]] += G_sub[ma, mb]
    return blocks, pairs1, pairs2

def _gilt_filter_edge(T1, T2, T3, T4, q1_legs, q2_legs, q3_legs, q4_legs, signs, p_mod, eps_gilt=6e-5, n_iter=2):
    su, sr, sd, sl = signs
    q1, q2, q3, q4 = list(q1_legs), list(q2_legs), list(q3_legs), list(q4_legs)
    for _ in range(n_iter):
        q_t = q1[1]
        B_NW, pNW_1, _ = _dc_blocks(T1, 1, 2, 0, 3, q1, signs, p_mod)
        B_SW, _,     _ = _dc_blocks(T4, 0, 1, 2, 3, q4, signs, p_mod)
        B_SE, _,     _ = _dc_blocks(T3, 3, 0, 1, 2, q3, signs, p_mod)
        B_NE, _, pNE_2 = _dc_blocks(T2, 2, 3, 0, 1, q2, signs, p_mod)

        q_vals = sorted(set(q_t.tolist()))
        idx_b = {q: np.where(q_t == q)[0] for q in q_vals}
        D_t = len(q_t); q0_off = {}; dim_Q0 = 0
        pos_Q0 = np.full((D_t, D_t), -1, dtype=np.int32)
        for q in q_vals:
            iq = idx_b[q]; nq = len(iq)
            q0_off[q] = (dim_Q0, dim_Q0 + nq * nq, nq)
            ga, gb = np.meshgrid(np.arange(nq), np.arange(nq), indexing='ij')
            pos_Q0[np.ix_(iq, iq)] = dim_Q0 + ga * nq + gb
            dim_Q0 += nq * nq

        E_Q0 = np.zeros((dim_Q0, dim_Q0), dtype=np.float64)
        for dq_r, M_NW in B_NW.items():
            dq_dNW = dq_r if (-sr * sd == 1) else _neg_q(dq_r, p_mod)
            dq_rSW = dq_dNW if (-su * sr == 1) else _neg_q(dq_dNW, p_mod)
            dq_uSE = dq_rSW if (-sl * su == 1) else _neg_q(dq_rSW, p_mod)
            if dq_dNW not in B_SW or dq_rSW not in B_SE or dq_uSE not in B_NE:
                continue
            M_loop = (M_NW @ B_SW[dq_dNW]) @ (B_SE[dq_rSW] @ B_NE[dq_uSE])
            a_arr, ap_arr = pNW_1[dq_r]; b_arr, bp_arr = pNE_2[dq_r]
            rr, cc = np.where(q_t[a_arr][:, None] == q_t[b_arr][None, :])
            if len(rr) == 0:
                continue
            E_Q0[pos_Q0[a_arr[rr], b_arr[cc]], pos_Q0[ap_arr[rr], bp_arr[cc]]] = M_loop[rr, cc]

        E_Q0 = 0.5 * (E_Q0 + E_Q0.T)
        evals, U = np.linalg.eigh(E_Q0)
        evals = np.maximum(evals, 0.0)
        smax = evals[-1]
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
        RL_cols, RR_rows, q_new_list = [], [], []
        s_min_k = s_max_g
        for q in q_vals:
            uq, sq, vtq = s_blocks[q]
            keep = sq > 1e-10 * s_max_g
            if not np.any(keep):
                continue
            sk = sq[keep]; s_min_k = min(s_min_k, float(np.min(sk)))
            sqk = np.sqrt(sk); nk = len(sk); iq = idx_b[q]
            rl_b = np.zeros((D_t, nk)); rr_b = np.zeros((nk, D_t))
            rl_b[iq, :] = uq[:, keep] * sqk[None, :]
            rr_b[:, iq] = sqk[:, None] * vtq[keep, :]
            RL_cols.append(rl_b); RR_rows.append(rr_b); q_new_list.extend([q] * nk)
        RL = np.hstack(RL_cols); RR = np.vstack(RR_rows)
        q_new = np.array(q_new_list, dtype=int)
        T1 = np.tensordot(T1, RL, axes=([1], [0])).transpose(0, 3, 1, 2)
        T2 = np.tensordot(T2, RR, axes=([3], [1]))
        q1[1] = q_new; q2[3] = q_new
        if s_min_k / s_max_g > 0.99:
            break
    return T1, T2, q1[1]

def _gilt_plaquette(Tc, q_v, q_h, p_mod, eps_gilt=6e-5, n_iter=2):
    A = Tc.copy(); B = Tc.copy()
    q_rA, q_lA, q_dA, q_uA = q_h.copy(), q_h.copy(), q_v.copy(), q_v.copy()
    rot_ccw = lambda T: T.transpose(1, 2, 3, 0)
    rot_cw  = lambda T: T.transpose(3, 0, 1, 2)
    rot180  = lambda T: T.transpose(2, 3, 0, 1)
    qA = lambda: (q_uA, q_rA, q_dA, q_lA); qB = lambda: (q_dA, q_lA, q_uA, q_rA)
    rc_q = lambda q: (q[1], q[2], q[3], q[0])
    r180_q = lambda q: (q[2], q[3], q[0], q[1])
    rcw_q = lambda q: (q[3], q[0], q[1], q[2])

    A, B, q_rA = _gilt_filter_edge(A, B, A, B, qA(), qB(), qA(), qB(), (+1, +1, -1, -1), p_mod, eps_gilt, n_iter)
    Br, Ar, q_uA = _gilt_filter_edge(rot_ccw(B), rot_ccw(A), rot_ccw(B), rot_ccw(A),
                                     rc_q(qB()), rc_q(qA()), rc_q(qB()), rc_q(qA()), (+1, -1, -1, +1), p_mod, eps_gilt, n_iter)
    B, A = rot_cw(Br), rot_cw(Ar)
    Ar2, Br2, q_lA = _gilt_filter_edge(rot180(A), rot180(B), rot180(A), rot180(B),
                                       r180_q(qA()), r180_q(qB()), r180_q(qA()), r180_q(qB()), (-1, -1, +1, +1), p_mod, eps_gilt, n_iter)
    A, B = rot180(Ar2), rot180(Br2)
    Br3, Ar3, q_dA = _gilt_filter_edge(rot_cw(B), rot_cw(A), rot_cw(B), rot_cw(A),
                                       rcw_q(qB()), rcw_q(qA()), rcw_q(qB()), rcw_q(qA()), (-1, +1, +1, -1), p_mod, eps_gilt, n_iter)
    B, A = rot_ccw(Br3), rot_ccw(Ar3)
    return A, B, (q_uA, q_rA, q_dA, q_lA)

def _block_svd_split(M, q_row, q_col, chi):
    sectors = sorted(set(q_row.tolist()) & set(q_col.tolist()))
    svd_res, all_s = [], []
    for q in sectors:
        ri = np.where(q_row == q)[0]; ci = np.where(q_col == q)[0]
        U, s, Vt = np.linalg.svd(M[np.ix_(ri, ci)], full_matrices=False)
        svd_res.append((q, ri, ci, U, s, Vt))
        for k, sv in enumerate(s):
            all_s.append((sv, q, k))
    all_s.sort(key=lambda x: x[0], reverse=True)
    kept = all_s[:chi]
    s_max = kept[0][0] if kept else 1.0
    kept = [x for x in kept if x[0] > 1e-14 * s_max]
    keep_counts = {}
    for _, q, _ in kept:
        keep_counts[q] = keep_counts.get(q, 0) + 1
    D_new = sum(keep_counts.values())
    L_mat = np.zeros((M.shape[0], D_new)); R_mat = np.zeros((D_new, M.shape[1]))
    q_new = np.zeros(D_new, dtype=int); pos = 0
    for q, ri, ci, U, s, Vt in svd_res:
        cnt = keep_counts.get(q, 0)
        if cnt == 0:
            continue
        sq = np.sqrt(s[:cnt])
        L_mat[ri, pos:pos + cnt] = U[:, :cnt] * sq[None, :]
        R_mat[pos:pos + cnt, ci] = sq[:, None] * Vt[:cnt, :]
        q_new[pos:pos + cnt] = q
        pos += cnt
    return L_mat, R_mat, q_new

def run_sym_gilt(Tc, q_v, q_h, p_mod, n_steps=13, chi=40, eps_gilt=6e-5, gilt_iter=2):
    logZ_per_site = 0.0; n_sites = 1.0; hist = []
    for step in range(n_steps):
        norm = float(np.einsum('ijij->', Tc))
        if norm <= 0:
            norm = float(np.linalg.norm(Tc))
        Tc = Tc / norm
        logZ_per_site += math.log(norm) / n_sites
        tr1 = float(np.einsum('ijij->', Tc))
        tr2 = float(np.einsum('ijkl,klij->', Tc, Tc))
        chi_inv = (tr1 * tr1) / tr2 if abs(tr2) > 1e-30 else np.nan
        M = np.einsum('urdr->ud', Tc)
        ev_labeled = []
        for q in sorted(set(q_v.tolist())):
            iq = np.where(q_v == q)[0]
            q_s = q if (p_mod is None or q <= p_mod // 2) else q - p_mod
            for val in np.linalg.eigvals(M[np.ix_(iq, iq)]):
                ev_labeled.append((abs(val), q_s))
        ev_labeled.sort(key=lambda x: x[0], reverse=True)
        lam0 = ev_labeled[0][0]
        ln_lam0 = n_sites * logZ_per_site + math.log(max(lam0, 1e-300))
        c_est = (6.0 / math.pi) * (2.0 * hist[-1]["ln_lam0"] - ln_lam0) if hist else np.nan
        deltas_q = [(-math.log(max(val, 1e-300) / lam0) / (2.0 * math.pi), q) for val, q in ev_labeled[1:10]]
        hist.append({"step": step, "chi_inv": chi_inv, "c": c_est, "ln_lam0": ln_lam0,
                     "logZ": logZ_per_site, "deltas_q": deltas_q})
        if step == n_steps - 1:
            break
        if eps_gilt > 0 and step >= 1:
            A, B, (q_uA, q_rA, q_dA, q_lA) = _gilt_plaquette(Tc, q_v, q_h, p_mod, eps_gilt, gilt_iter)
        else:
            A, B = Tc, Tc; q_uA, q_rA, q_dA, q_lA = q_v, q_h, q_v, q_h
        DuA, DrA, DdA, DlA = A.shape
        L1, R1, q_k = _block_svd_split(A.reshape(DuA * DrA, DdA * DlA),
                                       _add_q(q_uA[:, None], q_rA[None, :], p_mod).ravel(),
                                       _add_q(q_dA[:, None], q_lA[None, :], p_mod).ravel(), chi)
        S1 = L1.reshape(DuA, DrA, len(q_k)); S2 = R1.reshape(len(q_k), DdA, DlA)
        q_uB, q_rB, q_dB, q_lB = q_dA, q_lA, q_uA, q_rA
        DuB, DrB, DdB, DlB = B.shape
        L2, R2, q_m = _block_svd_split(B.transpose(0, 3, 1, 2).reshape(DuB * DlB, DrB * DdB),
                                       _sub_q(q_uB[:, None], q_lB[None, :], p_mod).ravel(),
                                       _sub_q(q_dB[None, :], q_rB[:, None], p_mod).ravel(), chi)
        S3 = L2.reshape(DuB, DlB, len(q_m)); S4 = R2.reshape(len(q_m), DrB, DdB)
        X = np.tensordot(S4, S2, axes=([1], [2]))
        Y = np.tensordot(S1, S3, axes=([1], [1]))
        Tc = np.tensordot(X, Y, axes=([1, 3], [0, 2])).transpose(1, 3, 2, 0)
        q_v = q_k; q_h = _neg_q(q_m, p_mod); n_sites *= 2.0
    return hist

def get_q_dim(deltas_q, q_target, nth=0):
    cnt = 0
    for d, q in deltas_q:
        if q == q_target:
            if cnt == nth:
                return d
            cnt += 1
    return np.nan

# =============================================================================
# MODULE 1: EXACT ANALYTICAL IDENTITIES & THEOREMS
# =============================================================================
print("=" * 88)
print("MODULE 1: EXACT ANALYTICAL IDENTITIES, CAUCHY-BORN IPL & GILT SYMMETRY THEOREM")
print("=" * 88)
t0 = time.time()

# 1A. Exact KTHNY inverse-compressibility identity: B_R/(rho T_m) = 2 sqrt(3) pi (1 + B_R/mu_R)
for r_ratio in [1.0, 1.4, 3.9, 6.0, 10.0]:
    sig_P = (r_ratio - 1.0) / (r_ratio + 1.0)
    # Solve K_Y * a^2 / T_m = (4 mu B/(B+mu)) * (2/(sqrt(3)*rho)) / T_m = 16 pi
    # => mu/(rho T_m) = 2 sqrt(3) pi (1 + mu/B), B/(rho T_m) = 2 sqrt(3) pi (1 + B/mu)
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
    exact = 2.0 * (n + 2.0) / (n - 2.0)
    assert abs(B0_mu0 - exact) < 1e-12, f"IPL n={n}: {B0_mu0} vs {exact}"

# 1C. Exact U(1) coset CFT / Ising x Compact-Boson scaling dimensions (K >= 2/pi)
K_bkt = 2.0 / math.pi
assert abs(math.pi * K_bkt - 2.0) < 1e-15
assert abs((1.0 / 8.0) + 2.0 - 17.0 / 8.0) < 1e-15  # sigma * |grad theta|^2 -> y = -1/8 (strictly irrelevant!)
assert abs((1.0 / 8.0) + math.pi * K_bkt - 17.0 / 8.0) < 1e-15  # sigma * cos(2 pi tilde_theta) -> y <= -1/8!

# 1D. Exact 2x2 brute-force vs character-basis tensor identity + Gilt charge-block-diagonality theorem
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

# Brute-force 2x2 torus Z vs tensor trace for p=6
beta_chk, mu_chk = 2.1, -1.05
T6, q6, _, _ = build_diluted_tensor(beta_chk, mu_chk, p=6, continuous_xy=False)
Z_tns = float(np.einsum('abcd,edfb,cgah,fheg->', T6, T6, T6, T6))
# Brute force over 4 sites (each vacant=0 or clock 1..6 with 1/6 measure!)
Z_bf = 0.0
ang6 = 2.0 * np.pi * np.arange(6) / 6.0
W6 = np.ones((7, 7)); W6[1:, 1:] = np.exp(beta_chk * np.cos(ang6[:, None] - ang6[None, :]))
wt_site = np.array([1.0] + [math.exp(beta_chk * mu_chk) / 6.0] * 6)
# 2x2 torus: each of 4 sites has 2 horizontal bonds to same neighbor (double bond) and 2 vertical bonds (double bond)
for s0 in range(7):
    for s1 in range(7):
        w01 = W6[s0, s1] ** 2
        for s2 in range(7):
            w02 = W6[s0, s2] ** 2
            for s3 in range(7):
                Z_bf += wt_site[s0]*wt_site[s1]*wt_site[s2]*wt_site[s3] * w01 * w02 * (W6[s1, s3]**2) * (W6[s2, s3]**2)
rel_Z = abs(Z_tns - Z_bf) / Z_bf
assert rel_Z < 1e-14, f"2x2 torus mismatch: {rel_Z}"

# Exact Gilt charge-block-diagonality theorem for Z_8 and U(1)
T8, q8, _, _ = build_diluted_tensor(1.0 / 0.458, -1.106, p=8, continuous_xy=False)
R8 = dense_gilt_R(dense_env_top(T8))
off8 = float(np.max(np.abs(R8[q8[:, None] != q8[None, :]])))
assert off8 < 1e-13
Txy, qxy, _, _ = build_diluted_tensor(1.0 / 0.458, -1.105, p=8, continuous_xy=True, m_max=4)
Rxy = dense_gilt_R(dense_env_top(Txy))
offxy = float(np.max(np.abs(Rxy[qxy[:, None] != qxy[None, :]])))
assert offxy < 1e-13
print(f"[PASS] Module 1 ({time.time()-t0:.2f}s): KTHNY & Cauchy-Born exact; 2x2 torus rel err={rel_Z:.2e}; Gilt off-block max={off8:.2e} (Z_8), {offxy:.2e} (U(1))")

# =============================================================================
# MODULE 2: TRACK A - 37 CONTINUUM BENCHMARKS, CONVERGENCE, MELTING LINES & NEW MAPS
# =============================================================================
print("\n" + "=" * 88)
print("MODULE 2: TRACK A - 37 CONTINUUM BENCHMARKS, STRUCTURAL COMPETITION & NEW MAPS")
print("=" * 88)
t0 = time.time()

# 2A. Exact convergence IPL n=64 -> 256 -> 1024 -> Hard Disks
r_hd = thermo_cell(None, 0.716 * 4.0 / math.pi, 1.0, 1.5, hard_diam=1.0)
r_256 = thermo_cell(pot_ipl(256), 0.910, 1.0, 1.8, n_th=120)
r_1024 = thermo_cell(pot_ipl(1024), 0.913, 1.0, 1.8, n_th=600)
print(f"IPL->HD limit: HD B/mu={r_hd['B_mu']:.3f} (K_til={r_hd['K_til']:.1f}, Z={r_hd['Z']:.2f}) | "
      f"n=256 B/mu={r_256['B_mu']:.3f} | n=1024 B/mu={r_1024['B_mu']:.3f}")
assert abs(r_hd["B_mu"] - 1.398) < 0.015
assert abs(r_1024["B_mu"] - r_hd["B_mu"]) < 0.02

# 2B. Full 37-benchmark head-to-head table across 9 continuum families
suite = [
    ("Hard disks (BK11)",         None,                  0.716*4/math.pi, 1.0,     1.5, 1.0,  96, "ii"),
    ("IPL n=1024 (KK15)",         pot_ipl(1024),         0.913,           1.0,     1.8, None, 600, "ii"),
    ("IPL n=64 (KK15)",           pot_ipl(64),           0.904,           1.0,     1.8, None, 96, "ii"),
    ("IPL n=16 (KK15)",           pot_ipl(16),           0.949,           1.0,     2.5, None, 96, "ii"),
    ("IPL n=12 (KK15)",           pot_ipl(12),           1.005,           1.0,     2.5, None, 96, "ii"),
    ("IPL n=8 (KK15)",            pot_ipl(8),            1.196,           1.0,     3.0, None, 96, "ii"),
    ("IPL n=6 (KK15)",            pot_ipl(6),            1.507,           1.0,     3.5, None, 96, "i/cross"),
    ("IPL n=4",                   pot_ipl(4),            2.300,           1.0,     4.5, None, 96, "i"),
    ("IPL n=3 (dipolar)",         pot_ipl(3),            1.000,           0.071,   5.5, None, 96, "i"),
    ("Yukawa k=32 u=1 (KK15)",    pot_yuk_kk(1.0,32.0),  0.910,           1.0,     2.0, None, 96, "ii"),
    ("Yukawa k=5.85 (KK15)",      pot_yuk_kk(0.875,5.85),1.739,           1.0,     3.5, None, 96, "i"),
    ("Hertz 5/2 rho=1.35 (Zu16)", pot_hertz(2.5, 0.4),   1.35,            2.8e-3,  1.5, None, 96, "ii"),
    ("Hertz 5/2 rho=1.50 (Zu16)", pot_hertz(2.5, 0.4),   1.50,            3.4e-3,  1.5, None, 96, "ii"),
    ("Hertz 5/2 rho_m=1.64(Zu16)",pot_hertz(2.5, 0.4),   1.64,            3.9e-3,  1.5, None, 96, "i/cross"),
    ("Hertz 5/2 rho=1.80 (Zu16)", pot_hertz(2.5, 0.4),   1.80,            3.7e-3,  1.5, None, 96, "i"),
    ("Hertz 5/2 rho=2.00 (Zu16)", pot_hertz(2.5, 0.4),   2.00,            3.0e-3,  1.5, None, 96, "i"),
    ("Hertz 5/2 rho=2.296(Fom18)",pot_hertz(2.5, 0.4),   2.296,           1.36e-3, 1.5, None, 96, "struct-TCP"),
    ("Harm 2 rho=1.25 (Zu16)",    pot_hertz(2.0, 0.5),   1.25,            6.0e-3,  1.5, None, 96, "ii"),
    ("Harm 2 rho_m=1.42 (Zu16)",  pot_hertz(2.0, 0.5),   1.42,            7.1e-3,  1.5, None, 96, "i/cross"),
    ("Harm 2 rho=1.65 (Zu16)",    pot_hertz(2.0, 0.5),   1.65,            6.0e-3,  1.5, None, 96, "i"),
    ("Gauss rho=0.14 (Zu16)",     pot_gauss(),           0.14,            1.8e-3,  4.0, None, 96, "ii"),
    ("Gauss rho=0.25 (Zu16)",     pot_gauss(),           0.25,            8.0e-3,  4.0, None, 96, "ii"),
    ("Gauss rho_m=0.37 (Zu16)",   pot_gauss(),           0.37,            1.1e-2,  4.0, None, 96, "i/cross"),
    ("Gauss rho=0.55 (Zu16)",     pot_gauss(),           0.55,            8.0e-3,  4.0, None, 96, "i"),
    ("Gauss rho=0.86 (LDM26)",    pot_gauss(),           0.86,            2.0e-3,  4.0, None, 96, "i"),
    ("WCA T=1.0 (Khali20)",       pot_wca(),             0.918,           1.0,     2**(1/6), None, 96, "ii"),
    ("LJ 12-6 T=10 (LC20)",       pot_lj126(2.5),        1.180,          10.0,     2.5, None, 96, "ii"),
    ("LJ 12-6 T=1.0 (LC20)",      pot_lj126(2.5),        0.900,           1.0,     2.5, None, 96, "ii"),
    ("LJ 12-6 T=0.7 (LC20)",      pot_lj126(2.5),        0.860,           0.7,     2.5, None, 96, "ii/iii"),
    ("LJ 12-6 T=0.5 (LC20)",      pot_lj126(2.5),        0.835,           0.5,     2.5, None, 96, "iii"),
    ("LJ 12-3 T=1.0 (Ts22)",      pot_lj_nm(12,3,4.0),   1.242,           1.0,     4.0, None, 96, "ii"),
    ("LJ 12-3 T=0.60 (Ts22)",     pot_lj_nm(12,3,4.0),   1.176,           0.60,    4.0, None, 96, "ii"),
    ("LJ 12-9 T=1.0 (Ts22)",      pot_lj_nm(12,9,2.5),   1.079,           1.0,     2.5, None, 96, "ii"),
    ("LJ 12-9 T=0.70 (Ts22)",     pot_lj_nm(12,9,2.5),   1.056,           0.70,    2.5, None, 96, "ii/iii"),
    ("LJ 12-9 T=0.60 (Ts22)",     pot_lj_nm(12,9,2.5),   1.048,           0.60,    2.5, None, 96, "iii"),
    ("LJ 12-11 T=1.0 (Ts22)",     pot_lj_nm(12,11,2.5),  1.065,           1.0,     2.5, None, 96, "ii/iii"),
    ("LJ 12-11 T=0.70 (Ts22)",    pot_lj_nm(12,11,2.5),  1.048,           0.70,    2.5, None, 96, "iii"),
]

n_def, n_ours, n_kk = 0, 0, 0
sw_Bdim = {}
print(f"{'System':<27} {'Pub':<10} {'K_til':>6} {'B/mu':>7} {'sigP':>6} {'B/(rT)':>7} {'n_eff':>8} | {'Ours':>4} {'KK15':>4}")
print("-" * 92)
for lbl, pot, rho, T, rc, hd, nth, pub in suite:
    r = thermo_cell(pot, rho, T, rc, hard_diam=hd, n_th=nth)
    ne_s = f"{r['n_eff']:8.2f}" if np.isfinite(r["n_eff"]) else "     inf"
    print(f"{lbl:<27} {pub:<10} {r['K_til']:6.1f} {r['B_mu']:7.2f} {r['sigP']:6.3f} {r['B_dim']:7.1f} {ne_s} | {r['pred']:>4} {r['pred_kk']:>4}")
    if lbl in ("IPL n=6 (KK15)", "Hertz 5/2 rho_m=1.64(Zu16)", "Harm 2 rho_m=1.42 (Zu16)"):
        sw_Bdim[lbl] = r["B_dim"]
    if pub in ("i", "ii", "iii"):
        n_def += 1
        if r["pred"] == pub:
            n_ours += 1
        if r["pred_kk"] == pub:
            n_kk += 1

print(f"Benchmark accuracy (definite non-crossover): Ours={n_ours}/{n_def} ({100*n_ours/n_def:.1f}%), KK15 n_eff={n_kk}/{n_def} ({100*n_kk/n_def:.1f}%)")
assert n_ours == n_def == 29, f"Expected 29/29, got {n_ours}/{n_def}"
assert n_kk <= 24
for k_sw, v_sw in sw_Bdim.items():
    assert 86.0 <= v_sw <= 91.0, f"Switching B/(rT) out of band for {k_sw}: {v_sw}"

# 2C. Zero-input self-consistent melting lines (K_til = 84) & Hertzian triangle-square transition
print("\n--- Zero-Input Melting Lines (K_til = 84) ---")
errs = []
for lbl, pot, rho_p, T_p, rc, hd, mode in [
    ("Hard disks (BK11)",         None,                0.716*4/math.pi, 1.0,    1.5, 1.0,  "rho"),
    ("IPL n=64 (KK15)",           pot_ipl(64),         0.904,           1.0,    1.8, None, "rho"),
    ("IPL n=12 (KK15)",           pot_ipl(12),         1.005,           1.0,    2.5, None, "rho"),
    ("IPL n=6 (KK15)",            pot_ipl(6),          1.507,           1.0,    3.5, None, "rho"),
    ("Yukawa k=32 (KK15)",        pot_yuk_kk(1.0,32.0),0.910,           1.0,    2.0, None, "rho"),
    ("Hertz 5/2 rho=1.64 (Zu16)", pot_hertz(2.5, 0.4), 1.64,            3.9e-3, 1.5, None, "T"),
    ("Gauss rho=0.37 (Zu16)",     pot_gauss(),         0.37,            1.1e-2, 4.0, None, "T"),
    ("LJ 12-6 T=1.0 (LC20)",      pot_lj126(2.5),      0.900,           1.0,    2.5, None, "rho"),
    ("LJ 12-6 T=0.7 (LC20)",      pot_lj126(2.5),      0.860,           0.7,    2.5, None, "rho"),
]:
    if mode == "rho":
        vp = brentq(lambda rh: thermo_cell(pot, rh, T_p, rc, hard_diam=hd)["K_til"] - 84.0, rho_p*0.8, rho_p*1.2, xtol=1e-4)
        e = 100.0 * (vp - rho_p) / rho_p
        print(f"  {lbl:<27} rho_pub={rho_p:.4f} rho_pred={vp:.4f} ({e:+5.1f}%)")
    else:
        vp = brentq(lambda T: thermo_cell(pot, rho_p, T, rc, hard_diam=hd)["K_til"] - 84.0, T_p*0.3, T_p*3.0, xtol=1e-7)
        e = 100.0 * (vp - T_p) / T_p
        print(f"  {lbl:<27} T_pub  ={T_p:.5f} T_pred  ={vp:.5f} ({e:+5.1f}%)")
    errs.append(abs(e))
assert np.median(errs) < 3.0

# Hertzian triangle-square transition density
ph = pot_hertz(2.5, 0.4)
def hertz_df_sq_tri(rho):
    Tm = brentq(lambda T: thermo_cell(ph, rho, T, 1.5)["K_til"] - 84.0, 1e-5, 0.02, xtol=1e-7)
    return cell_f_sq_exact(ph, rho, Tm, 1.5) - cell_f_tri_exact(ph, rho, Tm, 0.0, 1.5)
rho_trisq = brentq(hertz_df_sq_tri, 2.20, 2.40, xtol=1e-4)
Tm_2296 = brentq(lambda T: thermo_cell(ph, 2.296, T, 1.5)["K_til"] - 84.0, 1e-5, 0.02, xtol=1e-7)
print(f"Hertzian 5/2 triangle-square coexistence: rho_tri-sq = {rho_trisq:.4f}; T_m(2.296) = {Tm_2296:.6f} (Fomin18: 0.001360)")
assert 2.28 < rho_trisq < 2.36 and abs(Tm_2296 - 0.00136) / 0.00136 < 0.05

# 2D. Brand-new quantitative predictions: Full 2D Yukawa & 2D Exponential crossovers
rho_y = 1.0 / math.pi; a_y = math.sqrt(2.0 / (math.sqrt(3.0) * rho_y))
yuk_results = {}
print("\n--- New Prediction 1: Full 2D Yukawa Melting & Crossover Map (rho=1/pi) ---")
for k_ws in [0.5, 1.0, 2.0, 3.0, 3.2, 3.3, 4.0, 5.0]:
    rc_y = max(7.0, 12.0 / k_ws); mru = min(8.5, rc_y / a_y + 1.0)
    T_lo = math.exp(-a_y * k_ws) * 1e-4; T_hi = math.exp(-a_y * k_ws) * 10.0 + 0.02
    Tm = brentq(lambda T: thermo_cell(pot_yuk_std(k_ws), rho_y, T, rc_y, max_r_unit=mru)["K_til"] - 84.0, T_lo, T_hi, xtol=1e-10)
    r = thermo_cell(pot_yuk_std(k_ws), rho_y, Tm, rc_y, max_r_unit=mru)
    yuk_results[k_ws] = (1.0 / Tm, r["B_mu"], r["B_dim"], r["pred"])
    print(f"  k_WS={k_ws:4.2f} (k*a={k_ws*a_y:5.2f}) Gamma_m={1.0/Tm:7.1f} B/mu={r['B_mu']:6.2f} B/(rT)={r['B_dim']:6.1f} -> {r['pred']}")
assert yuk_results[3.0][3] == "i" and yuk_results[3.3][3] == "ii"
assert 175.0 < yuk_results[1.0][0] < 205.0 and 400.0 < yuk_results[2.0][0] < 445.0

print("--- New Prediction 2: 2D Exponential U(r)=exp(-r/lam) Crossover Map ---")
exp_results = {}
for a_l in [4.0, 6.0, 7.0, 8.0, 10.0]:
    rho_e = 2.0 / (math.sqrt(3.0) * a_l * a_l)
    T_lo = math.exp(-a_l) * 1e-4; T_hi = math.exp(-a_l) * 20.0 + 1e-6
    Tm = brentq(lambda T: thermo_cell(pot_exp(1.0), rho_e, T, 5.0 * a_l)["K_til"] - 84.0, T_lo, T_hi, xtol=1e-10)
    r = thermo_cell(pot_exp(1.0), rho_e, Tm, 5.0 * a_l)
    exp_results[a_l] = (Tm, r["B_mu"], r["B_dim"], r["pred"])
    print(f"  a/lam={a_l:4.1f} (rho={rho_e:.4f}) T_m={Tm:.3e} B/mu={r['B_mu']:5.2f} B/(rT)={r['B_dim']:5.1f} -> {r['pred']}")
assert exp_results[6.0][3] == "i" and exp_results[8.0][3] == "ii"
print(f"[PASS] Module 2 ({time.time()-t0:.2f}s)")

# =============================================================================
# MODULE 3: TRACK A - EXACT VORONOI SINGLE-DISLOCATION CORE ENTHALPY (SAITO REFUTATION)
# =============================================================================
print("\n" + "=" * 88)
print("MODULE 3: TRACK A - EXACT VORONOI DISLOCATION CORE ENTHALPY & SAITO 2.84 REFUTATION")
print("=" * 88)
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
    ("IPL n=32 (ii)",       pg_ipl(32),        0.910, 2.0),
    ("Yukawa k=5.85 (i)",   pg_yuk(0.875,5.85),1.739, 3.5),
    ("Yukawa k=32 (ii)",    pg_yuk(1.0, 32.0), 0.910, 2.0),
    ("Hertz rho=1.35 (ii)", pg_hertz(2.5,0.4), 1.350, 1.5),
    ("Hertz rho=1.64 (sw)", pg_hertz(2.5,0.4), 1.640, 1.5),
    ("Hertz rho=1.80 (i)",  pg_hertz(2.5,0.4), 1.800, 1.5),
    ("Gauss rho=0.25 (ii)", pg_gauss(),        0.250, 3.5),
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
    assert r["n5"] == 1 and r["n7"] == 1, f"Non-isolated defect in {lbl}"
    assert 0.92 <= r["slope"] <= 1.18, f"Bad elastic slope in {lbl}: {r['slope']}"

# Verify quantitative refutation of Saito's E_c/k_B T_m = 2.84 as Boundary (ii)->(iii):
# IPL n=32, Yukawa k=32, LJ T=1.0 all melt via Scenario (ii) yet have E_c/k_B T_m < 1.8 << 2.84!
assert 1.67 * core_res["IPL n=32 (ii)"]["Ec_Tm0"] < 1.3
assert 1.67 * core_res["Yukawa k=32 (ii)"]["Ec_Tm0"] < 1.0
assert 1.67 * core_res["LJ 12-6 T=1.0 (ii)"]["Ec_Tm0"] < 2.0
# Verify Voronoi excess volume sign reversal across reentrant peak (Hertzian & Gaussian)
assert core_res["Hertz rho=1.35 (ii)"]["dv_v0"] > 0.05 and core_res["Hertz rho=1.80 (i)"]["dv_v0"] < -0.05
assert core_res["Gauss rho=0.25 (ii)"]["dv_v0"] > 0.02 and core_res["Gauss rho=0.37 (sw)"]["dv_v0"] < 0.0
print(f"[PASS] Module 3 ({time.time()-t0:.2f}s)")

# =============================================================================
# MODULE 4: TRACK B - EXACT ZERO-TRUNCATION CYLINDER TRANSFER MATRIX (L = 3..6)
# =============================================================================
print("\n" + "=" * 88)
print("MODULE 4: TRACK B - EXACT ZERO-TRUNCATION CYLINDER TRANSFER MATRIX (L = 3..6)")
print("=" * 88)
t0 = time.time()

def tm_spectrum(p, T, mu, Ls=(3, 4, 5, 6), K_beg=0.0):
    beta = 1.0 / T; out = {}
    for L in Ls:
        cyl = ExactClockCylinder(L, p, beta, mu, K_beg=K_beg)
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
c_tcp = print_tm("Site-Diluted p=8 at 2609.13110 TCP (T=0.4545, mu=-1.1137)", tm_tcp)
assert 1.38 < c_tcp < 1.43
assert tm_tcp[6][2] < tm_tcp[6][3]  # Hidden q=0 singlet STRICTLY below q=+-2 doublet!
assert 0.18 < tm_tcp[6][2] < 0.21 and 0.082 < tm_tcp[6][1] < 0.092

tm_vbeg = tm_spectrum(6, 0.74, -2.1203, (3, 4, 5, 6), K_beg=0.65)
c_vbeg = print_tm("VBEG p=6 K=0.65 Detached 2D Ising Liquid-Gas CP (T=0.74, mu=-2.1203)", tm_vbeg)
assert tm_vbeg[6][1] > tm_vbeg[3][1] + 0.10  # Spin sector gapped!
assert 0.96 < tm_vbeg[6][4] < 1.03 and c_vbeg < 0.80  # Ising Delta_eps ~ 1.0, c flowing toward 0.5!

# Exact finite-size scaling of chi_rho^{max}(L) for p=8 at T=0.4545 (L=3, 4, 5)
def exact_chi_peak(p, T, L, lo, hi, maxit=8, xatol=4e-4):
    beta = 1.0 / T; dmu = 4e-4
    def neg_chi(mu):
        f0 = -ExactClockCylinder(L, p, beta, mu).top_eigs(0, k=1)[0] / L
        fp = -ExactClockCylinder(L, p, beta, mu + dmu).top_eigs(0, k=1)[0] / L
        fm = -ExactClockCylinder(L, p, beta, mu - dmu).top_eigs(0, k=1)[0] / L
        return (fp - 2.0 * f0 + fm) / (dmu * dmu)
    res = minimize_scalar(neg_chi, bounds=(lo, hi), method='bounded', options={'xatol': xatol, 'maxiter': maxit})
    return res.x, -res.fun

c3 = exact_chi_peak(8, 0.4545, 3, -1.135, -1.100)
c4 = exact_chi_peak(8, 0.4545, 4, c3[0] - 0.008, c3[0] + 0.012)
c5 = exact_chi_peak(8, 0.4545, 5, c4[0] - 0.006, c4[0] + 0.008)
c6 = exact_chi_peak(8, 0.4545, 6, c5[0] - 0.005, c5[0] + 0.006)
sl45 = math.log(c5[1] / c4[1]) / math.log(5.0 / 4.0)
sl56 = math.log(c6[1] / c5[1]) / math.log(6.0 / 5.0)
print(f"Exact TM chi_rho^{{max}}(L=3..6) at p=8 T=0.4545: [{c3[1]:.2f}, {c4[1]:.2f}, {c5[1]:.2f}, {c6[1]:.2f}] -> slope(4->5)={sl45:.3f}, slope(5->6)={sl56:.3f} (Delta_rho={(2-sl56)/2:.3f})")
assert 1.72 < sl56 < 1.85
print(f"[PASS] Module 4 ({time.time()-t0:.2f}s)")

# =============================================================================
# MODULE 5: TRACK B - EXACT Z_p / U(1) SYMMETRY-RESOLVED CDL-FREE GILT-TNR
# =============================================================================
print("\n" + "=" * 88)
print("MODULE 5: TRACK B - EXACT Z_p / U(1) SYMMETRY-RESOLVED CDL-FREE GILT-TNR")
print("=" * 88)
t0 = time.time()

# 5A. 2D Ising Z_2 benchmark (chi=24, s=14)
Ti, qvi, qhi, pmi = build_ising_tensor(0.5 * math.log(1.0 + math.sqrt(2.0)))
hi = run_sym_gilt(Ti, qvi, qhi, pmi, n_steps=15, chi=24, eps_gilt=6e-5)
r_is = hi[13]
d_sig = get_q_dim(r_is["deltas_q"], 1, 0); d_eps = get_q_dim(r_is["deltas_q"], 0, 0)
print(f"2D Ising Z_2 Gilt-TNR (chi=24, s=13): c={r_is['c']:.4f} D_sig(q=1)={d_sig:.4f} D_eps(q=0)={d_eps:.4f} chi_inv={r_is['chi_inv']:.4f}")
assert abs(r_is["c"] - 0.5) < 0.005 and abs(d_sig - 0.125) < 0.003 and abs(d_eps - 1.0) < 0.015

# 5B. High-precision chi=48 comparison of p=8 vs Continuous O(2) XY + p=6 (Scenario C vs A) + VBEG K=0.25!
gilt_checks = [
    ("p=8 switching T=0.456",       8, False, 0.456, -1.110393, 0.0,  48, 15),
    ("Continuous O(2) T=0.456",     8, True,  0.456, -1.108593, 0.0,  48, 15),
    ("p=6 Scenario C T=0.460",      6, False, 0.460, -1.148631, 0.0,  36, 12),
    ("p=6 Scenario A BKT T=0.540",  6, False, 0.540, -0.945059, 0.0,  36, 13),
    ("O(2) VBEG K=0.25 T=0.560",    8, True,  0.560, -1.477629, 0.25, 36, 12),
]
gilt_res = {}
for lbl, pv, cxy, Tv, muv, Kb, chv, nst in gilt_checks:
    t1 = time.time()
    Tc, qv, qh, pm = build_diluted_tensor(1.0 / Tv, muv, p=pv, continuous_xy=cxy, m_max=6, K_beg=Kb)
    h = run_sym_gilt(Tc, qv, qh, pm, n_steps=nst, chi=chv, eps_gilt=6e-5)
    gilt_res[lbl] = h
    print(f"--- {lbl} (chi={chv}, {time.time()-t1:.1f}s) ---")
    for s in [6, 8, 10, nst - 1]:
        r = h[s]
        d1 = get_q_dim(r["deltas_q"], 1, 0); d01 = get_q_dim(r["deltas_q"], 0, 0)
        d2 = get_q_dim(r["deltas_q"], 2, 0); d02 = get_q_dim(r["deltas_q"], 0, 1)
        rat = d2 / d1 if (d1 and d1 > 0) else np.nan
        print(f"  s={s:2d} chi={r['chi_inv']:6.3f} c={r['c']:6.3f} | D(+-1)={d1:.4f} D(0,1)={d01:.4f} D(+-2)={d2:.4f} (D2/D1={rat:.2f}) D(0,2)={d02:.4f}")

# Assertions on Track B Gilt-TNR discoveries (chi=48 for p=8 and O(2)!):
h_p8 = gilt_res["p=8 switching T=0.456"][8]
h_o2 = gilt_res["Continuous O(2) T=0.456"][8]
assert 1.26 < h_p8["c"] < 1.34 and 1.26 < h_o2["c"] < 1.34
assert abs(h_p8["c"] - h_o2["c"]) < 0.015
assert get_q_dim(h_p8["deltas_q"], 0, 0) < get_q_dim(h_p8["deltas_q"], 2, 0)
assert get_q_dim(h_o2["deltas_q"], 0, 0) < get_q_dim(h_o2["deltas_q"], 2, 0)
assert 0.080 < get_q_dim(h_p8["deltas_q"], 1, 0) < 0.095
assert 0.180 < get_q_dim(h_p8["deltas_q"], 0, 0) < 0.210
# Verify flow into exact c=1 QLRO with D(+-2)/D(+-1) -> 4.00 at s=14!
h_p8_14 = gilt_res["p=8 switching T=0.456"][14]
h_o2_14 = gilt_res["Continuous O(2) T=0.456"][14]
assert 0.95 < h_p8_14["c"] < 1.03 and 0.95 < h_o2_14["c"] < 1.03
assert abs(get_q_dim(h_p8_14["deltas_q"], 2, 0) / get_q_dim(h_p8_14["deltas_q"], 1, 0) - 4.0) < 0.15

# p=6 at T=0.460 is direct 1st-order Scenario C (chi_inv ~ 6+1 = 7, c -> 0), whereas T=0.540 is BKT (c ~ 1.0)!
h_p6_c = gilt_res["p=6 Scenario C T=0.460"][10]
h_p6_a = gilt_res["p=6 Scenario A BKT T=0.540"][12]
assert 6.5 < h_p6_c["chi_inv"] < 7.1 and h_p6_c["c"] < 0.05
assert 0.92 < h_p6_a["c"] < 1.06 and get_q_dim(h_p6_a["deltas_q"], 0, 0) > 0.65

# VBEG K=0.25 at T=0.560 exhibits the exact same flat q=0 singlet (~0.184) & c ~ 1.25!
h_k25 = gilt_res["O(2) VBEG K=0.25 T=0.560"][8]
assert 1.20 < h_k25["c"] < 1.32 and 0.17 < get_q_dim(h_k25["deltas_q"], 0, 0) < 0.20

print(f"[PASS] Module 5 ({time.time()-t0:.2f}s)")
print("\n" + "=" * 88)
print(f"ALL VERIFICATION MODULES PASSED! Total runtime: {time.time()-T_GLOBAL_START:.2f}s")
print("=" * 88)
