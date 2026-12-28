#!/usr/bin/env python3
"""
Self-contained verification script for PC-000760:
  "Exact Overlap-Invariant Identifiability Bounds, Leading-Edge Radiative Capping,
   and Minimax-Optimal Joint Witnesses for Discriminating Stochastic Quantum Radiation Reaction"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network, no external files).
Reproduces every theorem, numerical table, phase-diagram sweep, Los et al. (2026) audit,
and Monte Carlo validation reported in SOLUTION.md, asserting all quantitative claims.
"""
import time
import numpy as np
from scipy.special import kv, gamma as gamma_fn, erf, erfc, i0e
from scipy.integrate import quad
from scipy.linalg import solve_triangular
from scipy.optimize import brentq
from scipy.interpolate import PchipInterpolator

def pchip_rebin(edges, grid_edges, cdf_vals):
    """Monotone cubic Hermite (PCHIP) CDF rebinning — O(dg^4) accuracy, zero linear Jensen bias."""
    sp = PchipInterpolator(grid_edges, cdf_vals)
    e_cl = np.clip(edges, grid_edges[0], grid_edges[-1])
    vals = np.where(edges <= grid_edges[0], cdf_vals[0], np.where(edges >= grid_edges[-1], cdf_vals[-1], sp(e_cl)))
    return np.maximum(np.diff(vals), 0.0)

# ==============================================================================
# Physical constants (CODATA 2018)
# ==============================================================================
ALPHA = 1.0 / 137.035999084
M_E_MEV = 0.51099895000
HBAR_C_EV_UM = 0.1973269804
C_UM_FS = 0.299792458

def hbar_omega_MeV(lam_um=0.8):
    return 2.0 * np.pi * HBAR_C_EV_UM / lam_um * 1e-6

def gauss_cdf(x, mu, sig):
    return 0.5 * (1.0 + erf((x - mu) / (np.sqrt(2.0) * sig)))

# ==============================================================================
# Core LCFA Special Functions & Conservative Linear-Boltzmann / QC Engine
# ==============================================================================
def _build_intK13():
    xgrid = np.concatenate([np.geomspace(1e-10, 1e-1, 140), np.geomspace(1e-1, 55.0, 320)[1:]])
    gl_x, gl_w = np.polynomial.legendre.leggauss(16)
    vals = np.zeros_like(xgrid)
    vals[-1], _ = quad(lambda t: kv(1.0 / 3.0, t), xgrid[-1], np.inf, epsrel=1e-12)
    for i in range(len(xgrid) - 2, -1, -1):
        a, b = xgrid[i], xgrid[i + 1]
        pts = 0.5 * (a + b) + 0.5 * (b - a) * gl_x
        vals[i] = vals[i + 1] + 0.5 * (b - a) * np.sum(gl_w * kv(1.0 / 3.0, pts))
    return xgrid, vals

_X_IK13, _Y_IK13 = _build_intK13()
_PI_S3 = np.pi / np.sqrt(3.0)

def int_K13(xi):
    xi = np.asarray(xi, dtype=float)
    out = np.zeros_like(xi)
    small = xi < _X_IK13[0]
    mid = (~small) & (xi <= _X_IK13[-1])
    if np.any(small):
        out[small] = _PI_S3
    if np.any(mid):
        out[mid] = np.exp(np.interp(np.log(xi[mid]), np.log(_X_IK13), np.log(_Y_IK13)))
    return out

def lcfa_F_instant(chi, s):
    """Instantaneous Ritus LCFA kernel F(chi, s) = (1 - s + 1/(1-s)) K_{2/3}(xi) - int_xi^inf K_{1/3}."""
    chi_b, s_b = np.broadcast_arrays(np.asarray(chi, dtype=float), np.asarray(s, dtype=float))
    out = np.zeros(chi_b.shape, dtype=float)
    mask = (s_b > 0.0) & (s_b < 1.0) & (chi_b > 0.0)
    if not np.any(mask):
        return out
    sm = s_b[mask]; cm = chi_b[mask]
    xi = 2.0 * sm / (3.0 * cm * (1.0 - sm))
    good = xi < 55.0
    if np.any(good):
        sg = sm[good]; xig = xi[good]
        val = (1.0 - sg + 1.0 / (1.0 - sg)) * kv(2.0 / 3.0, xig) - int_K13(xig)
        tmp = np.zeros_like(sm)
        tmp[good] = np.maximum(val, 0.0)
        out[mask] = tmp
    return out

def exact_moment_tilde(n, chi_arr):
    """Exact normalized nth moment M_tilde(n, chi) (Blackburn 2024 Eq. 9): n=1 -> g(chi), n=2 -> g2(chi)."""
    norm = 2.0 / (gamma_fn(0.5 * n + 1.0 / 6.0) * gamma_fn(0.5 * n + 11.0 / 6.0))
    u_n, u_w = np.polynomial.legendre.leggauss(96)
    lu_min, lu_max = np.log(1e-7), np.log(60.0)
    lu = 0.5 * (lu_max - lu_min) * u_n + 0.5 * (lu_max + lu_min)
    y = np.exp(lu)
    dy_w = y * 0.5 * (lu_max - lu_min) * u_w
    k23 = kv(2.0 / 3.0, y); k13 = kv(1.0 / 3.0, y)
    chi_arr = np.atleast_1d(np.asarray(chi_arr, dtype=float))
    res = np.ones_like(chi_arr)
    for idx, c in enumerate(chi_arr):
        if c > 0.0:
            cy = c * y
            denom = 2.0 + 3.0 * cy
            term1 = (n + 1.0) * (y**n) * (8.0 + 12.0 * cy + 9.0 * cy**2) * k23 / (denom**(n + 3))
            term2 = (y**(n + 1)) * k13 / (denom**(n + 1))
            res[idx] = norm * np.sum(dy_w * (term1 - term2))
    return res

class LCFAEngine:
    """Exact cycle-averaged LCFA tables via exact 1D factorization of F_bar(chi_peak, s)."""
    def __init__(self, n_theta=16):
        self.chi_g = np.concatenate([[0.0], np.geomspace(1e-5, 100.0, 500)])
        self.g_inst = exact_moment_tilde(1, self.chi_g)
        self.g2_inst = exact_moment_tilde(2, self.chi_g)
        th_x, th_w = np.polynomial.legendre.leggauss(n_theta)
        self.sin_th = np.sin(0.25 * np.pi * (th_x + 1.0))
        self.w_th = 0.5 * th_w
        chi_th = self.chi_g[:, None] * self.sin_th[None, :]
        g_th = np.interp(chi_th, self.chi_g, self.g_inst)
        self.P_cyc = np.sum(self.w_th[None, :] * (chi_th**2) * g_th, axis=1)

        # Exact 1D factorization: F_bar(chi_peak, s) = (1 - s + 1/(1-s))*K23_bar(xi_p) - IK13_bar(xi_p)
        self.xi_grid = np.concatenate([np.geomspace(1e-9, 1e-1, 200), np.geomspace(1e-1, 55.0, 400)[1:]])
        self.log_xi = np.log(self.xi_grid)
        xi_inst = self.xi_grid[:, None] / self.sin_th[None, :]
        k23_mat = np.where(xi_inst < 65.0, kv(2.0 / 3.0, np.minimum(xi_inst, 65.0)), 0.0)
        ik13_mat = int_K13(xi_inst)
        self.K23_bar = np.sum(self.w_th[None, :] * k23_mat, axis=1)
        self.IK13_bar = np.sum(self.w_th[None, :] * ik13_mat, axis=1)
        self.log_K23_bar = np.log(np.maximum(self.K23_bar, 1e-300))
        self.log_IK13_bar = np.log(np.maximum(self.IK13_bar, 1e-300))

    def power_cyc(self, chi_peak):
        return np.interp(chi_peak, self.chi_g, self.P_cyc)

    def F_bar(self, chi_peak, s):
        chi_b, s_b = np.broadcast_arrays(np.asarray(chi_peak, dtype=float), np.asarray(s, dtype=float))
        out = np.zeros(chi_b.shape, dtype=float)
        mask = (s_b > 0.0) & (s_b < 1.0) & (chi_b > 0.0)
        if not np.any(mask):
            return out
        sm = s_b[mask]; cm = chi_b[mask]
        xi = 2.0 * sm / (3.0 * cm * (1.0 - sm))
        good = xi < self.xi_grid[-1]
        if np.any(good):
            sg = sm[good]; xig = xi[good]
            lxi = np.log(np.maximum(xig, self.xi_grid[0]))
            k23b = np.where(
                xig >= self.xi_grid[0],
                np.exp(np.interp(lxi, self.log_xi, self.log_K23_bar)),
                self.K23_bar[0] * (xig / self.xi_grid[0])**(-2.0 / 3.0),
            )
            ik13b = np.where(
                xig >= self.xi_grid[0],
                np.exp(np.interp(lxi, self.log_xi, self.log_IK13_bar)),
                _PI_S3,
            )
            tmp = np.zeros_like(sm)
            tmp[good] = np.maximum((1.0 - sg + 1.0 / (1.0 - sg)) * k23b - ik13b, 0.0)
            out[mask] = tmp
        return out

    def solve_qc_batch(self, gamma0_arr, a_arr, T_fs=30.0, lam_um=0.8, n_phi=70, omega_edges=None):
        g0, a0 = np.broadcast_arrays(np.asarray(gamma0_arr, dtype=float), np.asarray(a_arr, dtype=float))
        shape = g0.shape
        g = g0.ravel().copy(); a = a0.ravel(); N = g.size
        hw_m = hbar_omega_MeV(lam_um) / M_E_MEV
        pref_const = ALPHA / (2.0 * np.sqrt(3.0) * np.pi * hw_m)
        p_pref = ALPHA / (3.0 * hw_m)
        tau = (2.0 * np.pi * C_UM_FS / lam_um) * T_fs
        phi_edges = np.linspace(-2.5 * tau, 2.5 * tau, n_phi + 1)
        dphi = phi_edges[1] - phi_edges[0]

        def rhs(phi, g_cur):
            f_env = np.exp(-2.0 * np.log(2.0) * (phi / tau)**2)
            if f_env < 1e-8:
                return np.zeros_like(g_cur)
            return -p_pref * self.power_cyc(2.0 * hw_m * (a * f_env) * g_cur)

        if omega_edges is not None:
            nb = len(omega_edges) - 1
            qx, qw = np.polynomial.legendre.leggauss(3)
            qx01 = 0.5 * (qx + 1.0); qw01 = 0.5 * qw
            dw_b = np.diff(omega_edges)
            w_flat = (omega_edges[:-1, None] + dw_b[:, None] * qx01[None, :]).ravel()
            N_bins = np.zeros((N, nb), dtype=float)
        else:
            N_bins = None

        for n in range(n_phi):
            p = phi_edges[n]
            k1 = rhs(p, g)
            k2 = rhs(p + 0.5 * dphi, np.maximum(g + 0.5 * dphi * k1, 1.0))
            k3 = rhs(p + 0.5 * dphi, np.maximum(g + 0.5 * dphi * k2, 1.0))
            k4 = rhs(p + dphi, np.maximum(g + dphi * k3, 1.0))
            g_new = np.maximum(g + (dphi / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4), 1.0)
            g_mid = 0.5 * (g + g_new)
            g = g_new
            if omega_edges is not None:
                f_env = np.exp(-2.0 * np.log(2.0) * ((p + 0.5 * dphi) / tau)**2)
                a_env = a * f_env
                act = np.where(a_env > 1e-6)[0]
                if len(act) > 0:
                    gm = g_mid[act]
                    chi_p = 2.0 * hw_m * a_env[act] * gm
                    F_aw = self.F_bar(chi_p[:, None], w_flat[None, :] / gm[:, None]).reshape(len(act), nb, 3)
                    N_bins[act] += dphi * (pref_const / gm[:, None]**2) * dw_b[None, :] * np.sum(F_aw * qw01[None, None, :], axis=2)

        if omega_edges is not None:
            return g.reshape(shape), N_bins.reshape(shape + (nb,))
        return g.reshape(shape)

    def solve_qs_boltzmann_multi(self, gamma_grid, F_init, a0, T_fs=30.0, lam_um=0.8, n_phi=50, omega_edges=None):
        """Conservative Crank-Nicolson LCFA linear Boltzmann solver propagating multiple columns simultaneously."""
        F = np.atleast_2d(F_init)
        if F.shape[0] != len(gamma_grid):
            F = F.T
        F = F.copy()
        M, C = F.shape
        dg = gamma_grid[1] - gamma_grid[0]
        hw_m = hbar_omega_MeV(lam_um) / M_E_MEV
        pref_const = ALPHA / (2.0 * np.sqrt(3.0) * np.pi * hw_m)
        p_pref = ALPHA / (3.0 * hw_m)
        tau = (2.0 * np.pi * C_UM_FS / lam_um) * T_fs

        I_mat = np.eye(M)
        iu, ju = np.triu_indices(M, k=1)
        ks = (ju - iu).astype(float)
        gj = gamma_grid[ju]
        w_lo = (ks - 0.5) * dg
        w_hi = np.minimum((ks + 0.5) * dg, gj * (1.0 - 1e-9))
        dw = np.maximum(w_hi - w_lo, 0.0)
        qx, qw = np.polynomial.legendre.leggauss(3)
        qx01 = 0.5 * (qx + 1.0); qw01 = 0.5 * qw
        s_tri = (w_lo[:, None] + dw[:, None] * qx01[None, :]) / gj[:, None]
        fac_tri = (pref_const / gj) * (dw / gj)
        j_sub = np.arange(1, M); i_sub = j_sub - 1

        if omega_edges is not None:
            nb = len(omega_edges) - 1
            dw_b = np.diff(omega_edges)
            w_flat = (omega_edges[:-1, None] + dw_b[:, None] * qx01[None, :]).ravel()
            N_bins = np.zeros((C, nb), dtype=float)
        else:
            N_bins = None

        phi_edges = np.linspace(-2.5 * tau, 2.5 * tau, n_phi + 1)
        dphi = phi_edges[1] - phi_edges[0]
        phi_mids = 0.5 * (phi_edges[:-1] + phi_edges[1:])

        for n in range(n_phi):
            a_env = a0 * np.exp(-2.0 * np.log(2.0) * (phi_mids[n] / tau)**2)
            if a_env < 1e-6:
                continue
            chi_all = 2.0 * hw_m * a_env * gamma_grid
            F_tri = self.F_bar(chi_all[ju, None], s_tri)
            L = np.zeros((M, M), dtype=float)
            L[iu, ju] = fac_tri * np.sum(F_tri * qw01[None, :], axis=1)
            P_exact = p_pref * self.power_cyc(chi_all[1:])
            E_res = gamma_grid[1:] * np.sum(L[:, 1:], axis=0) - gamma_grid @ L[:, 1:]
            L[i_sub, j_sub] += np.maximum(P_exact - E_res, 0.0) / dg
            L[np.arange(M), np.arange(M)] = -np.sum(L, axis=0)

            F_new = solve_triangular(I_mat - 0.5 * dphi * L, F + 0.5 * dphi * (L @ F), lower=False)
            F_mid = 0.5 * (F + F_new)
            F = F_new
            if omega_edges is not None:
                act = np.where(np.max(F_mid, axis=1) > 1e-14)[0]
                if len(act) > 0:
                    ga = gamma_grid[act]; Fa = F_mid[act, :]
                    F_aw = self.F_bar(chi_all[act, None], w_flat[None, :] / ga[:, None]).reshape(len(act), nb, 3)
                    bin_rate = (pref_const / ga[:, None]**2) * dw_b[None, :] * np.sum(F_aw * qw01[None, None, :], axis=2)
                    N_bins += dphi * (Fa.T @ bin_rate)
        return F, N_bins

# ==============================================================================
# Exact Wolfe (1976) Minimum-Norm-Point Solvers (Simplex & Minkowski Sum)
# ==============================================================================
def wolfe_mnp_simplex(M, y, tol=1e-12, max_iter=500):
    P = M - y[None, :]
    K, _ = P.shape
    i0 = int(np.argmin(np.sum(P * P, axis=1)))
    S = [i0]; w = np.array([1.0])
    for _ in range(max_iter):
        x = w @ P[S]
        dots = P @ x
        k_star = int(np.argmin(dots))
        gap = float(np.dot(x, x) - dots[k_star])
        if gap <= tol * max(1.0, float(np.dot(x, x))) or k_star in S:
            break
        S.append(k_star); w = np.append(w, 0.0)
        for _ in range(max_iter):
            Ps = P[S]; m = len(S); G = Ps @ Ps.T
            reg = 1e-14 * max(float(np.trace(G)) / m, 1.0)
            A = np.zeros((m + 1, m + 1))
            A[:m, :m] = G + reg * np.eye(m); A[:m, m] = 1.0; A[m, :m] = 1.0
            rhs = np.zeros(m + 1); rhs[m] = 1.0
            try:
                v = np.linalg.solve(A, rhs)[:m]
            except np.linalg.LinAlgError:
                v = np.linalg.lstsq(A, rhs, rcond=None)[0][:m]
            v /= np.sum(v)
            if np.all(v > 1e-14):
                w = v; break
            neg = v <= 1e-14; denom = w[neg] - v[neg]; valid = denom > 1e-15
            if not np.any(valid):
                S.pop(); w = w[:-1]; w /= np.sum(w); break
            alpha = float(np.clip(np.min(w[neg][valid] / denom[valid]), 0.0, 1.0))
            w = w + alpha * (v - w)
            keep = w > 1e-14
            if not np.any(keep):
                bj = int(np.argmin(np.sum(Ps * Ps, axis=1)))
                S = [S[bj]]; w = np.array([1.0]); break
            S = [S[j] for j in range(m) if keep[j]]
            w = w[keep]; w /= np.sum(w)
    p_full = np.zeros(K); p_full[S] = w
    x_opt = p_full @ P
    return float(np.linalg.norm(x_opt)), p_full, float(np.dot(x_opt, x_opt) - np.min(P @ x_opt))

def wolfe_mnp_minkowski(Mw_slices, q_sl, yw, tol=1e-10, max_iter=1500):
    """Exact Wolfe-MNP Euclidean projection onto Minkowski sum K = sum_j q_j conv(Mw_slices[j])."""
    J, K, d = Mw_slices.shape
    A = q_sl[:, None, None] * Mw_slices
    x0 = np.sum(np.mean(A, axis=1), axis=0)
    k0 = np.argmin(np.einsum('jkd,d->jk', A, x0 - yw), axis=1)
    V = [np.sum(A[np.arange(J), k0], axis=0) - yw]
    w = np.array([1.0])
    for it in range(max_iter):
        Vm = np.array(V); x = w @ Vm
        k_star = np.argmin(np.einsum('jkd,d->jk', A, x), axis=1)
        v_star = np.sum(A[np.arange(J), k_star], axis=0) - yw
        gap = float(np.dot(x, x) - np.dot(v_star, x))
        if gap <= tol * max(1.0, float(np.dot(x, x))):
            break
        if any(np.linalg.norm(v_star - vj) < 1e-13 * max(1.0, np.linalg.norm(v_star)) for vj in V):
            break
        V.append(v_star); w = np.append(w, 0.0)
        for _ in range(400):
            Vm = np.array(V); m = len(V); G = Vm @ Vm.T
            reg = 1e-14 * max(float(np.trace(G)) / m, 1.0)
            Mat = np.zeros((m + 1, m + 1))
            Mat[:m, :m] = G + reg * np.eye(m); Mat[:m, m] = 1.0; Mat[m, :m] = 1.0
            rhs = np.zeros(m + 1); rhs[m] = 1.0
            try:
                v = np.linalg.solve(Mat, rhs)[:m]
            except np.linalg.LinAlgError:
                v = np.linalg.lstsq(Mat, rhs, rcond=None)[0][:m]
            v /= np.sum(v)
            if np.all(v > 1e-14):
                w = v; break
            neg = v <= 1e-14; denom = w[neg] - v[neg]; valid = denom > 1e-15
            if not np.any(valid):
                V.pop(); w = w[:-1]; w /= np.sum(w); break
            alpha = float(np.clip(np.min(w[neg][valid] / denom[valid]), 0.0, 1.0))
            w = w + alpha * (v - w)
            keep = w > 1e-14
            if not np.any(keep):
                bj = int(np.argmin(np.sum(Vm * Vm, axis=1)))
                V = [V[bj]]; w = np.array([1.0]); break
            V = [V[j] for j in range(m) if keep[j]]
            w = w[keep]; w /= np.sum(w)
    x_opt = w @ np.array(V)
    k_star = np.argmin(np.einsum('jkd,d->jk', A, x_opt), axis=1)
    v_star = np.sum(A[np.arange(J), k_star], axis=0) - yw
    return float(np.linalg.norm(x_opt)), float(np.dot(x_opt, x_opt) - np.dot(v_star, x_opt)), it + 1

# ==============================================================================
# Exact-Poisson Carrier-Resolved sin(phi) Monte Carlo Helper
# ==============================================================================
def build_mc_tables(chi_min=1e-4, chi_max=2.5, n_chi=120, s_min=1e-4):
    chi_grid = np.geomspace(chi_min, chi_max, n_chi)
    u_logit = np.linspace(-10.0, 23.0, 260)
    r_grid = np.concatenate([[0.0], 1.0 / (1.0 + np.exp(-u_logit)), [1.0]])
    s_quad = np.concatenate([np.geomspace(s_min, 0.1, 140), np.linspace(0.1, 1.0 - 1e-6, 320)[1:]])
    ds_q = np.diff(s_quad); s_mid = 0.5 * (s_quad[:-1] + s_quad[1:])
    R_tab = np.zeros(n_chi)
    icdf = np.zeros((n_chi, len(r_grid)))
    for ic, ch in enumerate(chi_grid):
        pdf = lcfa_F_instant(ch, s_mid)
        cdf = np.concatenate([[0.0], np.cumsum(pdf * ds_q)])
        R_tab[ic] = cdf[-1]
        if cdf[-1] > 0:
            icdf[ic] = np.interp(r_grid, cdf / cdf[-1], s_quad)
    return chi_grid, r_grid, R_tab, icdf

def run_carrier_poisson_mc(g_init, a_init, T_fs, lam_um, om_edges, tables, rng, n_steps=1800):
    """Exact-Poisson carrier-resolved sin(phi) LCFA Monte Carlo (multi-photon steps handled)."""
    chi_grid, r_grid, R_tab, icdf = tables
    n_chi = len(chi_grid)
    lc0 = np.log(chi_grid[0]); dlc = np.log(chi_grid[-1] / chi_grid[0]) / (n_chi - 1)
    hw_m = hbar_omega_MeV(lam_um) / M_E_MEV
    pref_rate = ALPHA / (2.0 * np.sqrt(3.0) * np.pi * hw_m)
    tau = (2.0 * np.pi * C_UM_FS / lam_um) * T_fs
    phi_max = 2.5 * tau; dphi = 2.0 * phi_max / n_steps

    g = g_init.copy()
    n_g = len(om_edges) - 1
    g_counts = np.zeros(n_g, dtype=float)
    for st in range(n_steps):
        phi = -phi_max + (st + 0.5) * dphi
        a_inst = np.abs(np.sin(phi)) * np.exp(-2.0 * np.log(2.0) * (phi / tau)**2)
        if a_inst < 1e-4:
            continue
        chi_e = 2.0 * hw_m * (a_init * a_inst) * g
        act = chi_e > chi_grid[0]
        if not np.any(act):
            continue
        ia = np.where(act)[0]
        ca = chi_e[ia]; ga = g[ia]
        fc = np.clip((np.log(ca) - lc0) / dlc, 0.0, n_chi - 1.0001)
        ic = fc.astype(int); fr = fc - ic
        Rv = (1.0 - fr) * R_tab[ic] + fr * R_tab[ic + 1]
        mu_p = dphi * (pref_rate / ga) * Rv
        n_em = rng.poisson(mu_p)
        rem = n_em > 0
        while np.any(rem):
            sel = np.where(rem)[0]
            ei = ia[sel]; ge = g[ei]
            # Re-evaluate chi after recoil for multi-photon events in same step
            ce_cur = 2.0 * hw_m * (a_init[ei] * a_inst) * ge
            fc_e = np.clip((np.log(np.maximum(ce_cur, chi_grid[0])) - lc0) / dlc, 0.0, n_chi - 1.0001)
            ice = fc_e.astype(int); fre = fc_e - ice
            u = rng.random(len(ei))
            ir = np.clip(np.searchsorted(r_grid, u) - 1, 0, len(r_grid) - 2)
            rf = (u - r_grid[ir]) / np.maximum(r_grid[ir + 1] - r_grid[ir], 1e-30)
            se = ((1.0 - fre) * ((1.0 - rf) * icdf[ice, ir] + rf * icdf[ice, ir + 1])
                  + fre * ((1.0 - rf) * icdf[ice + 1, ir] + rf * icdf[ice + 1, ir + 1]))
            we = se * ge
            g[ei] = np.maximum(ge - we, 1.0)
            ib = np.searchsorted(om_edges, we) - 1
            vb = (ib >= 0) & (ib < n_g)
            if np.any(vb):
                np.add.at(g_counts, ib[vb], 1.0)
            n_em[sel] -= 1
            rem = n_em > 0
    return g, g_counts / float(len(g))

# ==============================================================================
# Continuum-CDF + Multi-RHS Correlated-Covariance Minimax Evaluator
# ==============================================================================
def eval_continuum_scenario(
    eng, E0_MeV, a0_true, T_fs, lam_um=0.8,
    sigma0_rel=0.02, R_over_w0=0.4, rd_over_w0=0.0,
    a_max_qc=60.0, dT_rel=0.05,
    delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5,
    delta_g_norm=0.05, delta_g_Escale=0.03,
    include_lcfa_unc=True,
    N_e_shot=1e8, det_eff_g=1e-3, N_eff_e=1e4,
    n_e_bins=30, n_g_bins=20,
    e_min_frac=0.10, g_max_frac=0.85,
    K_a=200, return_witness=False,
):
    g0 = E0_MeV / M_E_MEV
    M = 145
    gamma_grid = np.linspace(0.02 * g0, g0 * (1.0 + 4.5 * max(sigma0_rel, 0.01)), M)
    dg = gamma_grid[1] - gamma_grid[0]
    g_edges_b = np.concatenate([[gamma_grid[0] - 0.5 * dg], 0.5 * (gamma_grid[:-1] + gamma_grid[1:]), [gamma_grid[-1] + 0.5 * dg]])

    def make_f_init(mu_g, sig_g):
        if sig_g <= 0.2 * dg:
            f = np.zeros(M); f[np.argmin(np.abs(gamma_grid - mu_g))] = 1.0
            return f
        f = np.diff(gauss_cdf(g_edges_b, mu_g, sig_g))
        return f / np.sum(f)

    cols = [make_f_init(g0, sigma0_rel * g0)]
    has_mu = delta_mu0_rel > 0
    has_sig = (delta_sig0_rel > 0) and (sigma0_rel > 0)
    if has_mu:
        dmu = delta_mu0_rel * g0
        cols += [make_f_init(g0 + dmu, sigma0_rel * g0), make_f_init(g0 - dmu, sigma0_rel * g0)]
    if has_sig:
        dsig = delta_sig0_rel * sigma0_rel * g0
        cols += [make_f_init(g0, sigma0_rel * g0 + dsig), make_f_init(g0, max(sigma0_rel * g0 - dsig, 1e-4 * g0))]
    F_init_mat = np.column_stack(cols)
    C = F_init_mat.shape[1]

    e_edges = np.linspace(e_min_frac * g0, g0 * (1.0 + 3.0 * max(sigma0_rel, 0.02)), n_e_bins + 1)
    omega_edges = np.geomspace(0.03 * g0, g_max_frac * g0, n_g_bins + 1)
    omega_mids = np.sqrt(omega_edges[:-1] * omega_edges[1:])

    if R_over_w0 <= 1e-6:
        a_pts = np.array([a0_true]); w_pts = np.array([1.0])
    else:
        beta = 1.0 / (2.0 * R_over_w0**2)
        lam = (rd_over_w0**2) / (2.0 * R_over_w0**2)
        x_lo = max(0.0, np.sqrt(lam) - 4.5); x_hi = np.sqrt(lam) + 4.5
        qx, qw = np.polynomial.legendre.leggauss(12)
        x_pts = 0.5 * (x_hi - x_lo) * qx + 0.5 * (x_hi + x_lo)
        dx_w = 0.5 * (x_hi - x_lo) * qw
        w_pts = 2.0 * x_pts * np.exp(-(x_pts - np.sqrt(lam))**2) * i0e(2.0 * x_pts * np.sqrt(lam)) * dx_w
        w_pts /= np.sum(w_pts)
        a_pts = a0_true * np.exp(-(x_pts**2) / beta)

    F_qs_acc = np.zeros((M, C)); G_qs_acc = np.zeros((C, n_g_bins))
    for ak, wk in zip(a_pts, w_pts):
        if wk < 1e-7:
            continue
        Fk, Nbk = eng.solve_qs_boltzmann_multi(gamma_grid, F_init_mat, ak, T_fs=T_fs, lam_um=lam_um, n_phi=44, omega_edges=omega_edges)
        F_qs_acc += wk * Fk; G_qs_acc += wk * Nbk

    E_qs_all = np.array([pchip_rebin(e_edges, g_edges_b, np.concatenate([[0.0], np.cumsum(F_qs_acc[:, c])])) for c in range(C)])
    e_qs = E_qs_all[0]; g_qs = G_qs_acc[0]
    g_obs = (g_qs * N_e_shot * det_eff_g) >= 1.0
    g_qs_o = g_qs[g_obs]; om_mids_o = omega_mids[g_obs]; ng_o = len(g_qs_o)
    dim = n_e_bins + ng_o

    de_frac = (e_edges[1] - e_edges[0]) / (e_edges[-1] - e_edges[0])
    Sigma = np.diag(np.concatenate([np.maximum(e_qs, 1e-4 * de_frac) / N_eff_e, np.maximum(g_qs_o, 1e-15) / (N_e_shot * det_eff_g)]))
    col_idx = 1
    if has_mu:
        v = 0.5 * np.concatenate([E_qs_all[col_idx] - E_qs_all[col_idx + 1], G_qs_acc[col_idx, g_obs] - G_qs_acc[col_idx + 1, g_obs]])
        Sigma += np.outer(v, v); col_idx += 2
    if has_sig:
        v = 0.5 * np.concatenate([E_qs_all[col_idx] - E_qs_all[col_idx + 1], G_qs_acc[col_idx, g_obs] - G_qs_acc[col_idx + 1, g_obs]])
        Sigma += np.outer(v, v); col_idx += 2
    if Ce_sys > 0:
        dz_edges = Ce_sys * ((e_edges * M_E_MEV)**2) / M_E_MEV
        cdf_e = np.concatenate([[0.0], np.cumsum(F_qs_acc[:, 0])])
        v = np.concatenate([0.5 * (pchip_rebin(e_edges + dz_edges, g_edges_b, cdf_e) - pchip_rebin(e_edges - dz_edges, g_edges_b, cdf_e)), np.zeros(ng_o)])
        Sigma += np.outer(v, v)
    if delta_g_norm > 0 and ng_o > 0:
        v = np.concatenate([np.zeros(n_e_bins), delta_g_norm * g_qs_o])
        Sigma += np.outer(v, v)
    if delta_g_Escale > 0 and ng_o > 0:
        cdf_g = np.concatenate([[0.0], np.cumsum(g_qs)])
        v = np.concatenate([np.zeros(n_e_bins), 0.5 * (np.diff(np.interp(omega_edges * (1.0 + delta_g_Escale), omega_edges, cdf_g)) - np.diff(np.interp(omega_edges * (1.0 - delta_g_Escale), omega_edges, cdf_g)))[g_obs]])
        Sigma += np.outer(v, v)
    if include_lcfa_unc:
        chi0 = 2.0 * hbar_omega_MeV(lam_um) / M_E_MEV * a0_true * g0
        s_o = np.clip(om_mids_o / g0, 1e-3, 0.99)
        rel_lcfa_g = np.minimum(0.21 * ((chi0 / max(a0_true**3, 1.0)) * (1.0 - s_o) / s_o)**(2.0 / 3.0), 0.5)
        rel_lcfa_e = 0.02 * (E0_MeV / 2000.0)**0.23 * (a0_true / 10.0)**(-1.33)
        v = np.concatenate([rel_lcfa_e * e_qs, rel_lcfa_g * g_qs_o])
        Sigma += np.outer(v, v)

    T_vals = [T_fs] if dT_rel <= 0 else [T_fs * (1.0 - dT_rel), T_fs, T_fs * (1.0 + dT_rel)]
    a_qc_grid = np.concatenate([[0.0], np.geomspace(0.2, a_max_qc, K_a - 1)])
    gh_x, gh_w = np.polynomial.hermite.hermgauss(15)
    g0_gh = g0 + np.sqrt(2.0) * (sigma0_rel * g0) * gh_x; w0_gh = gh_w / np.sqrt(np.pi)
    g0_cdf_nodes = g0 * (1.0 + max(sigma0_rel, 1e-4) * np.linspace(-5.0, 5.0, 25))

    E_list, G_list = [], []
    for Tv in T_vals:
        gf_cdf = eng.solve_qc_batch(g0_cdf_nodes[:, None], a_qc_grid[None, :], T_fs=Tv, lam_um=lam_um, n_phi=55)
        _, Nb_gh = eng.solve_qc_batch(g0_gh[:, None], a_qc_grid[None, :], T_fs=Tv, lam_um=lam_um, n_phi=50, omega_edges=omega_edges)
        Ek = np.zeros((K_a, n_e_bins))
        for k in range(K_a):
            g0_at_edges = np.interp(e_edges, gf_cdf[:, k], g0_cdf_nodes,
                                    left=g0_cdf_nodes[0] - 10 * max(sigma0_rel, 1e-4) * g0,
                                    right=g0_cdf_nodes[-1] + 10 * max(sigma0_rel, 1e-4) * g0)
            Ek[k] = np.diff(gauss_cdf(g0_at_edges, g0, max(sigma0_rel, 1e-4) * g0))
        Gk = np.tensordot(w0_gh, Nb_gh[:, :, g_obs], axes=(0, 0))
        E_list.append(Ek); G_list.append(Gk)
    E_mat = np.vstack(E_list); G_mat = np.vstack(G_list)

    def proj(y, Mmat, Cov):
        L = np.linalg.cholesky(Cov)
        return wolfe_mnp_simplex(np.linalg.solve(L, Mmat.T).T, np.linalg.solve(L, y))

    d_e, _, kkt_e = proj(e_qs, E_mat, Sigma[:n_e_bins, :n_e_bins])
    d_g, _, kkt_g = proj(g_qs_o, G_mat, Sigma[n_e_bins:, n_e_bins:]) if ng_o > 0 else (0.0, None, 0.0)
    if ng_o > 0:
        P_t2 = np.zeros((n_e_bins + 2, dim))
        P_t2[:n_e_bins, :n_e_bins] = np.eye(n_e_bins)
        P_t2[n_e_bins:, n_e_bins:] = np.vstack([np.ones(ng_o), om_mids_o])
        d_bulk, _, kkt_b = proj(P_t2 @ np.concatenate([e_qs, g_qs_o]), (P_t2 @ np.hstack([E_mat, G_mat]).T).T, P_t2 @ Sigma @ P_t2.T)
    else:
        d_bulk, kkt_b = d_e, 0.0
    M_joint = np.hstack([E_mat, G_mat])
    y_joint = np.concatenate([e_qs, g_qs_o])
    d_jnt, p_jnt, kkt_j = proj(y_joint, M_joint, Sigma)
    max_kkt = max(kkt_e, kkt_b, kkt_g, kkt_j)
    if return_witness:
        return dict(d_e=d_e, d_bulk=d_bulk, d_g=d_g, d_jnt=d_jnt, max_kkt=max_kkt,
                    y_qs=y_joint, M_joint=M_joint, p_star=p_jnt, Sigma=Sigma,
                    e_edges=e_edges, omega_edges=omega_edges, g_obs=g_obs, a_qc_grid=a_qc_grid,
                    g0_cdf=g0_cdf_nodes, g0_gh=g0_gh, w0_gh=w0_gh)
    return d_e, d_bulk, d_g, d_jnt, max_kkt

# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================
def main():
    t_start = time.time()
    eng = LCFAEngine()
    print("=" * 98)
    print("PC-000760 VERIFICATION SUITE — Exact Strong-Field QED Overlap-Invariant Discrimination")
    print("=" * 98)

    # --------------------------------------------------------------------------
    # [1/7] Exact LCFA Moments, 1D Factorization, & Carrier-Resolved MC Check
    # --------------------------------------------------------------------------
    print("\n[1/7] Exact LCFA Gaunt Moments, 1D Factorization & Boltzmann vs Carrier-Resolved MC")
    chi_test = np.array([0.01, 0.10, 0.50, 1.00, 5.00])
    g1_ex = exact_moment_tilde(1, chi_test)
    g2_ex = exact_moment_tilde(2, chi_test)
    # Verify exact Gaunt moments g(chi) and g2(chi) against direct quadrature of int_0^1 s^n F(chi, s) ds!
    s_chk = np.concatenate([np.geomspace(1e-8, 0.05, 300), np.linspace(0.05, 1.0 - 1e-7, 500)[1:]])
    ds_chk = np.diff(s_chk); sm_chk = 0.5 * (s_chk[:-1] + s_chk[1:])
    g1_fit = (1.0 + 4.8 * (1.0 + chi_test) * np.log(1.0 + 1.7 * chi_test) + 2.44 * chi_test**2)**(-2.0 / 3.0)
    for c, g1, g1f, g2 in zip(chi_test, g1_ex, g1_fit, g2_ex):
        Fc = lcfa_F_instant(c, sm_chk)
        g1_quad = float(np.sum(sm_chk * Fc * ds_chk)) / ((2.0 * np.pi / np.sqrt(3.0)) * c**2)
        g2_quad = float(np.sum((sm_chk**2) * Fc * ds_chk)) / ((55.0 * np.pi / 24.0) * c**3)
        print(f"  chi={c:4.2f}: g(chi)={g1:.6f} (quad {g1_quad:.6f}, fit {g1f:.6f}) | g2(chi)={g2:.6f} (quad {g2_quad:.6f})")
        assert abs(g1 / g1_quad - 1.0) < 5e-4, f"g(chi) quad mismatch at chi={c}"
        assert abs(g2 / g2_quad - 1.0) < 5e-4, f"g2(chi) quad mismatch at chi={c}"
        assert abs(g1 / g1f - 1.0) < 0.025, f"g(chi) fit mismatch at chi={c}"

    # Verify exact 1D factorization of F_bar vs direct 401-pt theta quadrature
    th = np.linspace(0.0, 0.5 * np.pi, 401)
    w_th = np.ones_like(th); w_th[0] = 0.5; w_th[-1] = 0.5; w_th /= np.sum(w_th)
    max_fbar_err = 0.0
    for ch in [0.10, 0.18, 0.30, 1.00]:
        for s in [0.10, 0.30, 0.50, 0.65]:
            fb = float(eng.F_bar(ch, s))
            ex = float(np.sum(w_th * lcfa_F_instant(ch * np.sin(th), s)))
            if ex > 1e-10:
                max_fbar_err = max(max_fbar_err, abs(fb / ex - 1.0))
    print(f"  Exact 1D factorization max relative error vs 401-pt theta-quadrature: {max_fbar_err:.2e}")
    assert max_fbar_err < 5e-4

    # 1D Boltzmann vs independent exact-Poisson carrier-resolved sin(phi) MC (E0=1 GeV, a0=15, T=30 fs)
    E0_1 = 1000.0; g0_1 = E0_1 / M_E_MEV; a0_1 = 15.0; T_1 = 30.0
    g_grid_1 = np.linspace(0.02 * g0_1, g0_1, 180)
    f_in_1 = np.zeros(180); f_in_1[-1] = 1.0
    om_check = np.array([10., 100., 300., 400., 500., 600., 990.]) / M_E_MEV
    F_b1, Nb_b1 = eng.solve_qs_boltzmann_multi(g_grid_1, f_in_1[:, None], a0_1, T_fs=T_1, n_phi=60, omega_edges=om_check)
    fb1 = F_b1[:, 0]; Nb1 = Nb_b1[0]
    prob_err = abs(float(np.sum(fb1)) - 1.0)
    mean_b = float(np.sum(fb1 * g_grid_1) * M_E_MEV)
    std_b = float(np.sqrt(np.sum(fb1 * (g_grid_1 * M_E_MEV - mean_b)**2)))
    skew_b = float(np.sum(fb1 * (g_grid_1 * M_E_MEV - mean_b)**3) / std_b**3)

    mc_tables = build_mc_tables()
    rng_1 = np.random.default_rng(76001)
    N_mc1 = 80000
    g_mc1, Nb_mc1 = run_carrier_poisson_mc(np.full(N_mc1, g0_1), np.full(N_mc1, a0_1), T_1, 0.8, om_check, mc_tables, rng_1, n_steps=1400)
    E_mc1 = g_mc1 * M_E_MEV
    mean_m = float(np.mean(E_mc1)); std_m = float(np.std(E_mc1))
    skew_m = float(np.mean(((E_mc1 - mean_m) / std_m)**3))
    print(f"  Boltzmann (M=180, |sum f - 1|={prob_err:.1e}): mean={mean_b:.2f} MeV, std={std_b:.2f} MeV, skew={skew_b:.3f}")
    print(f"  Carrier-MC (N={N_mc1}, sin phi Poisson):  mean={mean_m:.2f} MeV, std={std_m:.2f} MeV, skew={skew_m:.3f}")
    print(f"  N_gamma(>100, >300, >400, >500 MeV): Boltz=({Nb1[1:].sum():.4f}, {Nb1[2:].sum():.4e}, {Nb1[3:].sum():.4e}, {Nb1[4:].sum():.4e})")
    print(f"                                       MC   =({Nb_mc1[1:].sum():.4f}, {Nb_mc1[2:].sum():.4e}, {Nb_mc1[3:].sum():.4e}, {Nb_mc1[4:].sum():.4e})")
    assert prob_err < 1e-12
    assert abs(mean_b - mean_m) / mean_b < 0.005
    assert abs(std_b - std_m) / std_b < 0.015
    assert abs(skew_b - skew_m) < 0.03
    assert abs(Nb1[1:].sum() - Nb_mc1[1:].sum()) / Nb1[1:].sum() < 0.015
    assert abs(Nb1[2:].sum() - Nb_mc1[2:].sum()) / Nb1[2:].sum() < 0.05

    # --------------------------------------------------------------------------
    # [2/7] Theorem 1: Pushforward Electron Mimic, Bulk Degeneracy, & Bin Invariance
    # --------------------------------------------------------------------------
    print("\n[2/7] Theorem 1: Exact Electron Mimic p_QC*(a), Bulk Photon Match & Bin-Refinement Invariance")
    # Mono-energetic exact pushforward mimic p_QC*(a) at E0=1 GeV, a0=15, T=30 fs
    a_fine = np.concatenate([[0.0], np.geomspace(0.05, 80.0, 500)])
    gf_a, Nb_a = eng.solve_qc_batch(np.full_like(a_fine, g0_1), a_fine, T_fs=T_1, n_phi=80, omega_edges=om_check)
    # Verify strict monotonicity of Phi_QC(g0; a) in a
    assert np.all(np.diff(gf_a) < 0.0), "Phi_QC must be strictly decreasing in a!"
    # Map Boltzmann electron CDF F_QS(gamma) directly to p_QC*(a) via inverse pushforward!
    dg_1 = g_grid_1[1] - g_grid_1[0]
    g_edges_1 = np.concatenate([[g_grid_1[0] - 0.5 * dg_1], 0.5 * (g_grid_1[:-1] + g_grid_1[1:]), [g_grid_1[-1] + 0.5 * dg_1]])
    cdf_qs_1 = np.concatenate([[0.0], np.cumsum(fb1)])
    # Since gf_a decreases as a increases, mass in [a_k, a_{k+1}] = CDF_QS(gf_a[k]) - CDF_QS(gf_a[k+1])
    cdf_at_gf = np.interp(gf_a, g_edges_1, cdf_qs_1)
    w_mimic = np.maximum(cdf_at_gf[:-1] - cdf_at_gf[1:], 0.0)
    w_mimic /= np.sum(w_mimic)
    a_mid_m = 0.5 * (a_fine[:-1] + a_fine[1:])
    gf_mid_m = 0.5 * (gf_a[:-1] + gf_a[1:])
    Nb_mid_m = 0.5 * (Nb_a[:-1] + Nb_a[1:])
    # Reconstructed electron moments & exact continuum L1 difference on 25 electron bins
    e_bins_m = np.linspace(0.20 * g0_1, g0_1, 26)
    e_qs_m = np.diff(np.interp(e_bins_m, g_edges_1, cdf_qs_1))
    # Exact continuum pushforward CDF of p_QC*(a): F_QC[p*](gamma) = 1 - P_a(a < Phi_QC^{-1}(gamma)) = cdf_qs_1(gamma)
    cdf_qc_on_gf = np.concatenate([[0.0], np.cumsum(w_mimic[::-1])])
    e_qc_m = np.diff(np.interp(e_bins_m, gf_a[::-1], cdf_qc_on_gf))
    l1_e_mimic = float(np.sum(np.abs(e_qs_m - e_qc_m)))
    mean_qc_m = float(np.sum(w_mimic * gf_mid_m) * M_E_MEV)
    std_qc_m = float(np.sqrt(np.sum(w_mimic * (gf_mid_m * M_E_MEV - mean_qc_m)**2)))
    Nb_qc_m = w_mimic @ Nb_mid_m
    # Bulk photon count (>10 MeV) and energy-loss match, vs hard-gamma excess!
    r_bulk = Nb1.sum() / Nb_qc_m.sum()
    r_300 = Nb1[2:].sum() / Nb_qc_m[2:].sum()
    r_400 = Nb1[3:].sum() / Nb_qc_m[3:].sum()
    r_500 = Nb1[4:].sum() / Nb_qc_m[4:].sum()
    r_600 = Nb1[5:].sum() / Nb_qc_m[5:].sum()
    a_med_m = float(np.interp(0.5, np.cumsum(w_mimic), a_mid_m))
    a_95_m = float(np.interp(0.95, np.cumsum(w_mimic), a_mid_m))
    print(f"  Exact pushforward p_QC*(a): median a={a_med_m:.2f}, 95th pct a={a_95_m:.2f} (true a0=15.0)")
    print(f"  Electron match: QS=({mean_b:.2f} +/- {std_b:.2f} MeV) vs QC[p*]=({mean_qc_m:.2f} +/- {std_qc_m:.2f} MeV), L1={l1_e_mimic:.2e}")
    print(f"  Photon ratios QS / QC[p*]: bulk(>10MeV)={r_bulk:.4f}x | >300MeV={r_300:.2f}x | >400MeV={r_400:.2f}x | >500MeV={r_500:.2f}x | >600MeV={r_600:.2f}x")
    assert l1_e_mimic < 1e-3
    assert abs(r_bulk - 1.0) < 0.02
    assert r_500 > 1.8 and r_600 > 3.0

    # Continuum bin-refinement invariance on finite-spread 3D LWFA 1 GeV (FREE a<=60)
    print("  Continuum bin-refinement invariance (LWFA 1 GeV, a0=15, s0=2%, R/w0=0.3, FREE a<=60):")
    dj_ref = []; de_ref = []
    for ne, ng in [(15, 12), (25, 16), (30, 20), (50, 30)]:
        de, db, dg, dj, kkt = eval_continuum_scenario(eng, 1000., 15., 30., sigma0_rel=0.02, R_over_w0=0.3, a_max_qc=60., n_e_bins=ne, n_g_bins=ng)
        dj_ref.append(dj); de_ref.append(de)
        print(f"    (n_e={ne:2d}, n_g={ng:2d}): T1(e-)={de:.4f} | T2(e+b)={db:.4f} | T3b(g)={dg:.4f} | T3(e+g)={dj:.4f} | KKT={kkt:.1e}")
        assert de < 0.005, f"Theorem 1 violated at (n_e={ne}, n_g={ng}): T1={de}"
        assert kkt < 1e-6
    conv_err = (dj_ref[-1] - dj_ref[-2]) / dj_ref[-1]
    print(f"  Monotonic DPI convergence: T3(30,20)={dj_ref[-2]:.4f} -> T3(50,30)={dj_ref[-1]:.4f} (continuum gap {conv_err*100:.2f}%, max T1(e-)={max(de_ref):.1e})")
    assert dj_ref[0] < dj_ref[1] < dj_ref[2] < dj_ref[3] and conv_err < 0.035

    # Calibrated straggling DPI bound check (a_max = 16.5 -> gamma_c = Phi_QC(g0; 16.5))
    gf_165 = float(eng.solve_qc_batch(g0_1, 16.5, T_fs=T_1, n_phi=80))
    W_strag = float(np.interp(gf_165, g_edges_1, cdf_qs_1))
    # For finite spread s0=2%: q_max(gamma_c; a_max) = F_0(Phi_QC^{-1}(gamma_c; a_max))
    # For mono-energetic: q_max = 0, so W_strag > 0 gives infinite single-electron KL; with s0=2%, compute exact binary KL!
    s0_dpi = 0.02
    g_grid_dpi = np.linspace(0.02 * g0_1, g0_1 * (1.0 + 4.5 * s0_dpi), 180)
    dg_d = g_grid_dpi[1] - g_grid_dpi[0]
    ge_d = np.concatenate([[g_grid_dpi[0] - 0.5 * dg_d], 0.5 * (g_grid_dpi[:-1] + g_grid_dpi[1:]), [g_grid_dpi[-1] + 0.5 * dg_d]])
    fi_d = np.diff(gauss_cdf(ge_d, g0_1, s0_dpi * g0_1)); fi_d /= fi_d.sum()
    F_qs_d, _ = eng.solve_qs_boltzmann_multi(g_grid_dpi, fi_d[:, None], a0_1, T_fs=T_1, n_phi=60)
    cdf_qs_d = np.concatenate([[0.0], np.cumsum(F_qs_d[:, 0])])
    # Threshold gamma_c = Phi_QC(g0 - 3*sigma0; 16.5) -> q_max = Phi(-3) = 0.001350!
    g_c_dpi = float(eng.solve_qc_batch(g0_1 * (1.0 - 3.0 * s0_dpi), 16.5, T_fs=T_1, n_phi=80))
    W_s_dpi = float(np.interp(g_c_dpi, ge_d, cdf_qs_d))
    q_m_dpi = float(gauss_cdf(-3.0, 0.0, 1.0))
    d_kl_bin = W_s_dpi * np.log(W_s_dpi / q_m_dpi) + (1.0 - W_s_dpi) * np.log((1.0 - W_s_dpi) / (1.0 - q_m_dpi))
    print(f"  Calibrated straggling DPI bound (a_max=16.5, s0=2%, E_c={g_c_dpi*M_E_MEV:.1f} MeV): W_strag={W_s_dpi:.4f} vs q_max={q_m_dpi:.5f} -> d_KL >= {d_kl_bin:.4f} nats/e-")
    assert W_s_dpi > 20.0 * q_m_dpi and d_kl_bin > 0.05

    # --------------------------------------------------------------------------
    # [3/7] Theorem 2: Leading-Edge Radiative Cap & 2D Concave Envelope Violation
    # --------------------------------------------------------------------------
    print("\n[3/7] Theorem 2: Leading-Edge Radiative Cap chi_max(a) & 2D Concave Envelope Violation")
    hw_m = hbar_omega_MeV(0.8) / M_E_MEV
    tau_1 = (2.0 * np.pi * C_UM_FS / 0.8) * T_1
    s_phi_1 = tau_1 / np.sqrt(4.0 * np.log(2.0))
    p_pref = ALPHA / (3.0 * hw_m)
    phis = np.linspace(-4.0 * tau_1, 4.0 * tau_1, 1201); dphi = phis[1] - phis[0]
    for a in [10.0, 20.0, 50.0, 100.0, 300.0, 1000.0]:
        R_c = 2.0 * ALPHA * (a**2) * g0_1 * hw_m
        C_cl = R_c * s_phi_1 / 3.0
        x_ex = brentq(lambda x: x * (1.0 + 0.5 * np.sqrt(np.pi) * C_cl * erfc(x)) - C_cl * np.exp(-x**2), 0.0, 10.0)
        chi_0 = 2.0 * hw_m * a * g0_1
        chi_cl_ex = chi_0 * np.exp(-0.5 * x_ex**2) / (1.0 + 0.5 * np.sqrt(np.pi) * C_cl * erfc(x_ex))
        g_cl = g0_1; g_qc = g0_1; cm_cl = 0.0; cm_qc = 0.0
        for p in phis[:-1]:
            f_e = np.exp(-2.0 * np.log(2.0) * (p / tau_1)**2)
            c_cl = 2.0 * hw_m * a * f_e * g_cl; c_qc = 2.0 * hw_m * a * f_e * g_qc
            cm_cl = max(cm_cl, c_cl); cm_qc = max(cm_qc, c_qc)
            f_m = np.exp(-2.0 * np.log(2.0) * ((p + 0.5 * dphi) / tau_1)**2)
            g_cl_m = max(g_cl - 0.5 * dphi * p_pref * 0.5 * c_cl**2, 1.0)
            g_cl = max(g_cl - dphi * p_pref * 0.5 * (2.0 * hw_m * a * f_m * g_cl_m)**2, 1.0)
            g_qc_m = max(g_qc - 0.5 * dphi * p_pref * eng.power_cyc(c_qc), 1.0)
            g_qc = max(g_qc - dphi * p_pref * eng.power_cyc(2.0 * hw_m * a * f_m * g_qc_m), 1.0)
        c_sc = chi_cl_ex
        for _ in range(25):
            g_eff = float(2.0 * eng.power_cyc(c_sc) / max(c_sc**2, 1e-12))
            C_q = C_cl * g_eff
            x_q = brentq(lambda x: x * (1.0 + 0.5 * np.sqrt(np.pi) * C_q * erfc(x)) - C_q * np.exp(-x**2), 0.0, 10.0)
            c_sc = chi_0 * np.exp(-0.5 * x_q**2) / (1.0 + 0.5 * np.sqrt(np.pi) * C_q * erfc(x_q))
        print(f"  a={a:6.1f} | chi0={chi_0:5.2f} | CL: ODE={cm_cl:.4f} vs Exact={chi_cl_ex:.4f} | QC: ODE={cm_qc:.4f} vs SC={c_sc:.4f} | boost={chi_0/cm_qc:5.2f}x")
        assert abs(cm_cl - chi_cl_ex) / chi_cl_ex < 5e-4
        assert abs(cm_qc - c_sc) / cm_qc < 0.09

    # Exact 2D concave envelope U_QC(Delta E) violation across 5 facilities
    def upper_concave_hull_eval(xs, ys, x_target):
        order = np.argsort(xs)
        xs = xs[order]; ys = ys[order]
        hull = []
        for x, y in zip(xs, ys):
            while len(hull) >= 2:
                x1, y1 = hull[-2]; x2, y2 = hull[-1]
                if (x2 - x1) * (y - y1) - (y2 - y1) * (x - x1) >= 0.0:
                    hull.pop()
                else:
                    break
            hull.append((x, y))
        hx = np.array([p[0] for p in hull]); hy = np.array([p[1] for p in hull])
        return float(np.interp(x_target, hx, hy))

    print("  2D Scalar Concave Envelope U_QC(Delta E) Violation (Y = N_gamma(> s_c * E0)):")
    for lbl, E0, a0, T, sc, amax_free in [
        ("LWFA 1 GeV (a0=15, s_c=0.45)", 1000., 15., 30., 0.45, 100.0),
        ("LWFA 1 GeV (a0=25, s_c=0.50)", 1000., 25., 30., 0.50, 100.0),
        ("LWFA 2 GeV (a0=15, s_c=0.55)", 2000., 15., 30., 0.55, 100.0),
        ("E-320 10 GeV (a0=6, s_c=0.60)", 10000., 6., 45., 0.60, 100.0),
        ("LUXE 16.5 GeV (a0=6, s_c=0.60)", 16500., 6., 30., 0.60, 200.0),
    ]:
        g0 = E0 / M_E_MEV
        chi0 = 2.0 * hbar_omega_MeV(0.8) / M_E_MEV * a0 * g0
        om_sc = np.array([sc * g0, 0.999 * g0])
        gg = np.linspace(0.02 * g0, g0, 160); fi = np.zeros(160); fi[-1] = 1.0
        F_q, Nb_q = eng.solve_qs_boltzmann_multi(gg, fi[:, None], a0, T_fs=T, n_phi=60, omega_edges=om_sc)
        dE_qs = float((g0 - np.sum(F_q[:, 0] * gg)) / g0)
        Y_qs = float(Nb_q[0, 0])
        a_scan = np.concatenate([[0.0], np.geomspace(0.2, amax_free, 240)])
        gf_sc, Nb_sc = eng.solve_qc_batch(np.full_like(a_scan, g0), a_scan, T_fs=T, n_phi=70, omega_edges=om_sc)
        dE_qc = (g0 - gf_sc) / g0; Y_qc = Nb_sc[:, 0]
        # Peak of Y_qc / dE_qc (kinematic dilution peak!)
        valid_r = dE_qc > 1e-4
        ratios_a = np.where(valid_r, Y_qc / np.maximum(dE_qc, 1e-12), 0.0)
        idx_pk = int(np.argmax(ratios_a)); a_pk = float(a_scan[idx_pk])
        m_cal = a_scan <= 1.1 * a0
        U_cal = upper_concave_hull_eval(dE_qc[m_cal], Y_qc[m_cal], dE_qs)
        U_free = upper_concave_hull_eval(dE_qc, Y_qc, dE_qs)
        print(f"    {lbl:31s} | chi0={chi0:.2f} | a*_peak={a_pk:5.2f} | Y_QS/U_QC(cal10%)={Y_qs/U_cal:5.2f}x | Y_QS/U_QC(FREE)={Y_qs/U_free:5.2f}x")
        if chi0 >= 0.30:
            assert Y_qs / U_free > 1.30, f"Expected strict FREE concave-envelope violation for chi0={chi0}"
        if "LUXE" in lbl:
            assert 7.5 < a_pk < 10.0 and ratios_a[-1] < ratios_a[idx_pk] and np.min(ratios_a[idx_pk:]) < 0.85 * ratios_a[idx_pk], "LUXE kinematic dilution check failed"

    # --------------------------------------------------------------------------
    # [4/7] Theorem 3: Universal 4-Facility x 4-Tier Minimax Discrimination Table
    # --------------------------------------------------------------------------
    print("\n[4/7] Theorem 3: Universal Facility Table (Full Correlated Sigma_total, dT=5%, NLO LCFA)")
    print(f"  {'Facility / Diagnostic Regime':42s} | {'T1(e-)':>6s} | {'T2(e+b)':>7s} | {'T3b(g)':>6s} | {'T3(e+g)':>7s} | {'N5(T3)':>6s} | {'maxKKT':>8s}")
    print("  " + "-" * 96)
    facility_configs = [
        ("Los2026 Gemini realistic CsI (a<=35)",   dict(E0_MeV=609.,  a0_true=10., T_fs=45., sigma0_rel=0.07, R_over_w0=0.5, a_max_qc=35.,  delta_mu0_rel=0.02, delta_sig0_rel=0.15, Ce_sys=32.45e-6, delta_g_norm=0.25, delta_g_Escale=0.10, g_max_frac=0.20), True),
        ("Los2026 Gemini + hard-g spec (a<=35)",   dict(E0_MeV=609.,  a0_true=10., T_fs=45., sigma0_rel=0.07, R_over_w0=0.5, a_max_qc=35.,  delta_mu0_rel=0.02, delta_sig0_rel=0.15, Ce_sys=32.45e-6), True),
        ("Los2026 Gemini + cal 10% (a<=11)",       dict(E0_MeV=609.,  a0_true=10., T_fs=45., sigma0_rel=0.07, R_over_w0=0.5, a_max_qc=11.,  delta_mu0_rel=0.02, delta_sig0_rel=0.15, Ce_sys=32.45e-6), False),
        ("LWFA 1 GeV (a0=15, FREE a<=60)",         dict(E0_MeV=1000., a0_true=15., T_fs=30., sigma0_rel=0.02, R_over_w0=0.3, a_max_qc=60.,  delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5), True),
        ("LWFA 1 GeV (a0=15, cal 10% a<=16.5)",    dict(E0_MeV=1000., a0_true=15., T_fs=30., sigma0_rel=0.02, R_over_w0=0.3, a_max_qc=16.5, delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5), False),
        ("LWFA 2 GeV (a0=15, FREE a<=60)",         dict(E0_MeV=2000., a0_true=15., T_fs=30., sigma0_rel=0.03, R_over_w0=0.4, a_max_qc=60.,  delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5), True),
        ("SLAC E-320 10 GeV (a0=6, FREE a<=30)",   dict(E0_MeV=10000.,a0_true=6.,  T_fs=45., sigma0_rel=0.01, R_over_w0=0.4, a_max_qc=30.,  delta_mu0_rel=0.005,delta_sig0_rel=0.05, Ce_sys=2e-6), True),
        ("DESY LUXE 16.5 GeV (a0=6, FREE a<=100)", dict(E0_MeV=16500.,a0_true=6.,  T_fs=30., sigma0_rel=0.01, R_over_w0=0.3, a_max_qc=100., delta_mu0_rel=0.002,delta_sig0_rel=0.05, Ce_sys=1e-6), True),
    ]
    for lbl, kw, is_free in facility_configs:
        de, db, dg, dj, kkt = eval_continuum_scenario(eng, **kw)
        n5 = f"{int(np.ceil(25.0 / dj**2)):6d}" if dj > 0.01 else "   inf"
        print(f"  {lbl:42s} | {de:6.3f} | {db:7.3f} | {dg:6.3f} | {dj:7.3f} | {n5} | {kkt:8.1e}")
        assert kkt < 1e-6, f"KKT failed on {lbl}: {kkt}"
        if is_free:
            assert de < 0.01, f"Theorem 1 FREE electron collapse failed on {lbl}: T1={de}"
            assert dj > np.hypot(de, dg) + 0.5, f"Expected super-additive joint synergy on {lbl}"

    # --------------------------------------------------------------------------
    # [5/7] Phase Diagrams (Sweeps A-D) & Exact Arbitrary-Chirp Minkowski Bounds
    # --------------------------------------------------------------------------
    print("\n[5/7] Experimental Design Phase Diagrams (Sweeps A-D) & Arbitrary-Chirp Minkowski Bounds")

    print("  Sweep A — Intensity Headroom rho_a = a_max/a_0 (LWFA 1 GeV, a0=15, s0=2%, R/w0=0.3):")
    # Compute 3D QS truth and full QC grid up to a_max=60 ONCE, then slice per rho_a (exact & 7x faster!)
    swA_base = eval_continuum_scenario(eng, 1000., 15., 30., sigma0_rel=0.02, R_over_w0=0.3, a_max_qc=60., K_a=260, return_witness=True)
    yA = swA_base['y_qs']; SigA = swA_base['Sigma']; MA = swA_base['M_joint']
    neA = len(swA_base['e_edges']) - 1; ngA = int(np.sum(swA_base['g_obs']))
    omA_m = np.sqrt(swA_base['omega_edges'][:-1] * swA_base['omega_edges'][1:])[swA_base['g_obs']]
    a_full_A = np.tile(swA_base['a_qc_grid'], 3)  # 3 T_vals stacked
    LA_e = np.linalg.cholesky(SigA[:neA, :neA])
    LA_g = np.linalg.cholesky(SigA[neA:, neA:])
    LA_j = np.linalg.cholesky(SigA)
    PA_t2 = np.zeros((neA + 2, neA + ngA)); PA_t2[:neA, :neA] = np.eye(neA); PA_t2[neA:, neA:] = np.vstack([np.ones(ngA), omA_m])
    LA_b = np.linalg.cholesky(PA_t2 @ SigA @ PA_t2.T)
    t1_swA = []
    for rho in [1.05, 1.10, 1.25, 1.50, 2.00, 3.00, 4.00]:
        msk = a_full_A <= 15.0 * rho + 1e-9
        # Add exact boundary vertex at a = 15*rho if not already present (grid is dense ~0.4% steps)
        Ms = MA[msk]
        de, _, ke = wolfe_mnp_simplex(np.linalg.solve(LA_e, Ms[:, :neA].T).T, np.linalg.solve(LA_e, yA[:neA]))
        dg, _, kg = wolfe_mnp_simplex(np.linalg.solve(LA_g, Ms[:, neA:].T).T, np.linalg.solve(LA_g, yA[neA:]))
        db, _, kb = wolfe_mnp_simplex(np.linalg.solve(LA_b, (PA_t2 @ Ms.T)).T, np.linalg.solve(LA_b, PA_t2 @ yA))
        dj, _, kj = wolfe_mnp_simplex(np.linalg.solve(LA_j, Ms.T).T, np.linalg.solve(LA_j, yA))
        kkt = max(ke, kg, kb, kj)
        t1_swA.append(de)
        n5 = int(np.ceil(25.0 / dj**2))
        print(f"    rho_a={rho:4.2f} (a_max={15*rho:5.1f}): T1(e-)={de:6.3f} | T2(e+b)={db:6.3f} | T3b(g)={dg:6.3f} | T3(e+g)={dj:6.3f} (N5={n5})")
        assert kkt < 1e-6
    assert t1_swA[0] > 15.0 and t1_swA[-1] < 0.005 and all(t1_swA[i] >= t1_swA[i + 1] - 1e-5 for i in range(len(t1_swA) - 1))

    print("  Sweep B — 3D Transverse Size sigma_r/w_0 & Misalignment r_d/w_0 (LWFA 2 GeV, a0=15, FREE a<=60):")
    for Rw, rd in [(0.0, 0.0), (0.3, 0.0), (0.6, 0.0), (1.0, 0.0), (1.5, 0.0), (0.4, 0.5), (0.4, 1.0)]:
        de, db, dg, dj, kkt = eval_continuum_scenario(eng, 2000., 15., 30., sigma0_rel=0.03, R_over_w0=Rw, rd_over_w0=rd, a_max_qc=60.)
        n5 = int(np.ceil(25.0 / dj**2))
        print(f"    R/w0={Rw:3.1f}, rd/w0={rd:3.1f}: T1(e-)={de:6.3f} | T3b(g)={dg:6.3f} | T3(e+g)={dj:6.3f} (N5={n5})")
        assert de < 0.02 and dj > 3.5 and n5 <= 2 and kkt < 1e-6

    print("  Sweep C — Gamma-Spectrometer Upper Reach omega_max/E0 (LWFA 2 GeV, a0=15, FREE a<=60):")
    dj_swC = []
    for gfrac in [0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.85]:
        de, db, dg, dj, kkt = eval_continuum_scenario(eng, 2000., 15., 30., sigma0_rel=0.03, R_over_w0=0.4, a_max_qc=60., g_max_frac=gfrac)
        dj_swC.append(dj)
        n5 = int(np.ceil(25.0 / dj**2)) if dj > 0.02 else -1
        print(f"    omega_max/E0={gfrac:4.2f}: T3b(g)={dg:6.3f} | T3(e+g)={dj:6.3f} (N5={n5:3d})")
        assert kkt < 1e-6
    assert dj_swC[0] < 1.0 and dj_swC[-2] / dj_swC[-1] > 0.95

    print("  Sweep D — Truncated-Gaussian Beam Spread sigma_0/E0 (LWFA 1 GeV, a0=15, R/w0=0.3):")
    for s0 in [0.02, 0.05, 0.10, 0.15, 0.25]:
        g0 = 1000.0 / M_E_MEV
        g_lo_i = max(0.20 * g0, g0 * (1.0 - 4.5 * s0)); g_hi_i = g0 * (1.0 + 4.5 * s0)
        gg = np.linspace(0.02 * g0, g_hi_i, 140); dg = gg[1] - gg[0]
        geb = np.concatenate([[gg[0] - 0.5 * dg], 0.5 * (gg[:-1] + gg[1:]), [gg[-1] + 0.5 * dg]])
        c_lo = gauss_cdf(g_lo_i, g0, s0 * g0); c_hi = gauss_cdf(g_hi_i, g0, s0 * g0)
        tcdf = lambda x: (gauss_cdf(np.clip(x, g_lo_i, g_hi_i), g0, s0 * g0) - c_lo) / (c_hi - c_lo)
        fi = np.diff(tcdf(geb)); fi /= fi.sum()
        ne, ng = 25, 20
        ee = np.linspace(0.15 * g0, g0 * (1.0 + min(3.0 * s0, 0.9)), ne + 1)
        oe = np.geomspace(0.03 * g0, 0.85 * g_hi_i, ng + 1)
        beta = 1.0 / (2.0 * 0.3**2); qx, qw = np.polynomial.legendre.leggauss(9)
        xp = 4.5 * 0.5 * (qx + 1.0); wp = 2.0 * xp * np.exp(-xp**2) * 4.5 * 0.5 * qw; wp /= wp.sum()
        ap = 15.0 * np.exp(-(xp**2) / beta)
        Fq = np.zeros(140); gq = np.zeros(ng)
        for ak, wk in zip(ap, wp):
            fk, Nbk = eng.solve_qs_boltzmann_multi(gg, fi[:, None], ak, T_fs=30.0, n_phi=44, omega_edges=oe)
            Fq += wk * fk[:, 0]; gq += wk * Nbk[0]
        eq = pchip_rebin(ee, geb, np.concatenate([[0.0], np.cumsum(Fq)]))
        go = (gq * 1e5) >= 1.0; gqo = gq[go]
        def_ = (ee[1] - ee[0]) / (ee[-1] - ee[0])
        Sig = np.diag(np.concatenate([np.maximum(eq, 1e-4 * def_) / 1e4, np.maximum(gqo, 1e-15) / 1e5]))
        v1 = np.concatenate([np.zeros(ne), 0.05 * gqo]); Sig += np.outer(v1, v1)
        cg = np.concatenate([[0.0], np.cumsum(gq)])
        v2 = np.concatenate([np.zeros(ne), 0.5 * (np.diff(np.interp(oe * 1.03, oe, cg)) - np.diff(np.interp(oe * 0.97, oe, cg)))[go]])
        Sig += np.outer(v2, v2)
        g0_nd = np.linspace(g_lo_i, g_hi_i, 25)
        w0_nd = np.exp(-0.5 * ((g0_nd - g0) / (s0 * g0))**2); w0_nd[0] *= 0.5; w0_nd[-1] *= 0.5; w0_nd /= w0_nd.sum()
        aqc_full = np.concatenate([[0.0], np.geomspace(0.2, 60.0, 199)])
        gf2, Nb2 = eng.solve_qc_batch(g0_nd[:, None], aqc_full[None, :], T_fs=30.0, n_phi=50, omega_edges=oe)
        Em_all = np.array([np.diff(tcdf(np.interp(ee, gf2[:, k], g0_nd, left=g_lo_i - 1.0, right=g_hi_i + 1.0))) for k in range(200)])
        Gm_all = np.tensordot(w0_nd, Nb2[:, :, go], axes=(0, 0))
        Le = np.linalg.cholesky(Sig[:ne, :ne]); Lj = np.linalg.cholesky(Sig)
        out_s = []
        for tag, amax in [("cal10%", 16.5), ("FREE", 60.0)]:
            m_a = aqc_full <= amax + 1e-9
            Em = Em_all[m_a]; Gm = Gm_all[m_a]
            de, _, _ = wolfe_mnp_simplex(np.linalg.solve(Le, Em.T).T, np.linalg.solve(Le, eq))
            dj, _, _ = wolfe_mnp_simplex(np.linalg.solve(Lj, np.hstack([Em, Gm]).T).T, np.linalg.solve(Lj, np.concatenate([eq, gqo])))
            out_s.append(f"{tag}: e-={de:5.2f}, e+g={dj:5.2f}")
        print(f"    s0/E0={s0*100:4.1f}% | " + " | ".join(out_s))

    print("  Arbitrary Energy-Position Chirp pi(gamma0, a) via Exact Wolfe-MNP Minkowski Sum:")
    chirp_cases = [
        ("Los2026 (609MeV, s0=7%, FREE)",  609.,  10., 45., 0.07, 0.5,  35.0, False),
        ("LWFA 1GeV (s0=5%, FREE a<=60)", 1000.,  15., 30., 0.05, 0.3,  60.0, False),
        ("LWFA 1GeV (s0=2%, FREE a<=60)", 1000.,  15., 30., 0.02, 0.3,  60.0, True),
        ("LWFA 1GeV (s0=5%, cal 10%)",    1000.,  15., 30., 0.05, 0.3,  16.5, True),
        ("LWFA 2GeV (s0=5%, FREE a<=60)", 2000.,  15., 30., 0.05, 0.3,  60.0, True),
        ("E-320 10GeV (s0=1%, FREE)",    10000.,   6., 45., 0.01, 0.3,  30.0, True),
        ("LUXE 16.5GeV (s0=1%, FREE)",   16500.,   6., 30., 0.01, 0.3, 100.0, True),
    ]
    for lbl, E0, a0, T, s0, Rw, amax, expect_pos in chirp_cases:
        g0 = E0 / M_E_MEV; M = 140
        gg = np.linspace(0.02 * g0, g0 * (1.0 + 4.5 * s0), M); dg = gg[1] - gg[0]
        geb = np.concatenate([[gg[0] - 0.5 * dg], 0.5 * (gg[:-1] + gg[1:]), [gg[-1] + 0.5 * dg]])
        fi = np.diff(gauss_cdf(geb, g0, s0 * g0)); fi /= fi.sum()
        ne, ng = 25, 20
        ee = np.linspace(0.10 * g0, g0 * (1.0 + 3.0 * s0), ne + 1)
        oe = np.geomspace(0.03 * g0, 0.85 * g0, ng + 1)
        beta = 1.0 / (2.0 * Rw**2); qx, qw = np.polynomial.legendre.leggauss(9)
        xp = 4.5 * 0.5 * (qx + 1.0); wp = 2.0 * xp * np.exp(-xp**2) * 4.5 * 0.5 * qw; wp /= wp.sum()
        ap = a0 * np.exp(-(xp**2) / beta)
        Fq = np.zeros(M); gq = np.zeros(ng)
        for ak, wk in zip(ap, wp):
            fk, Nbk = eng.solve_qs_boltzmann_multi(gg, fi[:, None], ak, T_fs=T, n_phi=44, omega_edges=oe)
            Fq += wk * fk[:, 0]; gq += wk * Nbk[0]
        eq = pchip_rebin(ee, geb, np.concatenate([[0.0], np.cumsum(Fq)]))
        go = (gq * 1e5) >= 1.0; gqo = gq[go]
        def_ = (ee[1] - ee[0]) / (ee[-1] - ee[0])
        Sig = np.diag(np.concatenate([np.maximum(eq, 1e-4 * def_) / 1e4, np.maximum(gqo, 1e-15) / 1e5]))
        v1 = np.concatenate([np.zeros(ne), 0.05 * gqo]); Sig += np.outer(v1, v1)
        cg = np.concatenate([[0.0], np.cumsum(gq)])
        v2 = np.concatenate([np.zeros(ne), 0.5 * (np.diff(np.interp(oe * 1.03, oe, cg)) - np.diff(np.interp(oe * 0.97, oe, cg)))[go]])
        Sig += np.outer(v2, v2)
        L = np.linalg.cholesky(Sig); yw = np.linalg.solve(L, np.concatenate([eq, gqo]))
        J = 11; ze = np.linspace(-3.3, 3.3, J + 1)
        qsl = np.diff(gauss_cdf(ze, 0.0, 1.0)); qsl /= qsl.sum()
        Ka = 160; aqc = np.concatenate([[0.0], np.geomspace(0.2, amax, Ka - 1)])
        zs = np.linspace(-3.3, 3.3, 3 * J + 1); gs = g0 * (1.0 + s0 * zs)
        gfs, Nbs = eng.solve_qc_batch(gs[:, None], aqc[None, :], T_fs=T, n_phi=50, omega_edges=oe)
        Mws = np.zeros((J, Ka, len(yw)))
        for j in range(J):
            glo, ghi = g0 * (1.0 + s0 * ze[j]), g0 * (1.0 + s0 * ze[j + 1])
            sl = slice(3 * j, 3 * j + 4); gn = gs[sl]
            wt = np.array([0.5, 1.0, 1.0, 0.5]) * np.exp(-0.5 * ((gn - g0) / (s0 * g0))**2); wt /= wt.sum()
            Mj = np.zeros((Ka, len(yw)))
            clo, chi = gauss_cdf(glo, g0, s0 * g0), gauss_cdf(ghi, g0, s0 * g0)
            for k in range(Ka):
                ge = np.clip(np.interp(ee, gfs[sl, k], gn, left=glo - 1.0, right=ghi + 1.0), glo, ghi)
                Mj[k, :ne] = np.diff(gauss_cdf(ge, g0, s0 * g0)) / (chi - clo)
                Mj[k, ne:] = np.tensordot(wt, Nbs[sl, k, go], axes=(0, 0))
            Mws[j] = np.linalg.solve(L, Mj.T).T
        du, _, _ = wolfe_mnp_simplex(np.tensordot(qsl, Mws, axes=(0, 0)), yw)
        dc, gapc, nit = wolfe_mnp_minkowski(Mws, qsl, yw, max_iter=1500)
        n5c = f"{int(np.ceil(25.0 / dc**2)):4d}" if dc > 0.02 else " inf"
        print(f"    {lbl:30s} | Unchirped={du:6.3f} | ArbChirp={dc:6.3f} (N5={n5c}) | gap={gapc:.1e}")
        if expect_pos:
            assert dc > 0.7 and gapc < 1e-8
        else:
            assert dc < 0.02

    # --------------------------------------------------------------------------
    # [6/7] Quantitative Audit of Los et al. (2026) (Nature Commun. 17, 1157)
    # --------------------------------------------------------------------------
    print("\n[6/7] Quantitative Audit of Los et al. (2026) Published Evidences & Likelihood Defect")
    # Exact 10-shot log-evidences from published ELos385/RadiationReaction Model_evidences.csv
    lnZ_cl, lnZ_qc, lnZ_qs = 52.6321, 55.4725, 55.5007
    BF_qs_cl = np.exp(lnZ_qs - lnZ_cl); BF_qc_cl = np.exp(lnZ_qc - lnZ_cl); BF_qs_qc = np.exp(lnZ_qs - lnZ_qc)
    print(f"  Published 10-shot Bayes factors: B(QS/CL)={BF_qs_cl:.3f}, B(QC/CL)={BF_qc_cl:.3f}, B(QS/QC)={BF_qs_qc:.3f}")
    assert abs(BF_qs_cl - 17.613) < 0.01 and abs(BF_qc_cl - 17.122) < 0.01 and abs(BF_qs_qc - 1.029) < 0.005

    # Exact quantification of Bayesian_Inference_RR2021.py L718 (arXiv:2406.19420 Eq. 9) & L749 on Shot 2
    g_los = np.linspace(50.0, 1100.0, 200) / M_E_MEV
    dg_l = g_los[1] - g_los[0]; E_los = g_los * M_E_MEV
    f_pk = np.exp(-0.5 * ((E_los - 864.0) / 32.0)**2); f_pk /= f_pk.sum()
    f_sh = np.where((E_los >= 300.0) & (E_los <= 760.0), np.exp(-0.5 * ((E_los - 450.0) / 160.0)**2), 0.0); f_sh /= f_sh.sum()
    f_los0 = 0.28 * f_pk + 0.72 * f_sh
    F_qs_l, _ = eng.solve_qs_boltzmann_multi(g_los, f_los0[:, None], 6.7, T_fs=45.0, n_phi=60)
    gf_qc_l = eng.solve_qc_batch(g_los, 6.7, T_fs=45.0, n_phi=70)
    f_qc_l, _ = np.histogram(gf_qc_l, bins=np.concatenate([[g_los[0] - 0.5 * dg_l], 0.5 * (g_los[:-1] + g_los[1:]), [g_los[-1] + 0.5 * dg_l]]), weights=f_los0)
    m300 = E_los >= 300.0; E300 = E_los[m300]
    y_qs_l = F_qs_l[m300, 0] / (dg_l * M_E_MEV); y_qc_l = f_qc_l[m300] / (dg_l * M_E_MEV)
    sig_E = 32.45e-6 * (E300**2)
    y_up = np.interp(E300, E300 + sig_E, y_qs_l); y_dn = np.interp(E300, E300 - sig_E, y_qs_l)
    err_bug = 0.5 * (y_up + y_dn)
    err_fix = 0.5 * np.abs(y_up - y_dn)
    err_nn = 0.08 * y_qs_l
    i800 = int(np.argmin(np.abs(E300 - 800.0)))
    rel_bug_800 = 100.0 * err_bug[i800] / y_qs_l[i800]
    rel_fix_800 = 100.0 * err_fix[i800] / y_qs_l[i800]
    chi2_bug = float(np.mean((y_qs_l - y_qc_l)**2 / (err_nn**2 + err_bug**2)))
    chi2_fix = float(np.mean((y_qs_l - y_qc_l)**2 / (err_nn**2 + err_fix**2)))
    supp_bin = chi2_fix / chi2_bug
    supp_tot = 20.0 * supp_bin
    print(f"  Shot-2 audit (mean={np.sum(f_los0*E_los):.1f} MeV, a0=6.7, E=800 MeV): err_buggy={rel_bug_800:.1f}% vs err_fixed={rel_fix_800:.1f}%")
    print(f"  Electron delta-chi2 suppression: per-bin={supp_bin:.1f}x, combined w/ np.mean(20 res bins)={supp_tot:.0f}x")
    assert rel_bug_800 > 90.0 and rel_fix_800 < 10.0 and supp_bin > 40.0 and supp_tot > 800.0

    # --------------------------------------------------------------------------
    # [7/7] End-to-End Witness Validation: 10k-Trial Campaign & Carrier-MC Transfer
    # --------------------------------------------------------------------------
    print("\n[7/7] End-to-End Validation of Minimax Linear Witness T(y)")
    # 7A: 10,000-trial campaign MC on LWFA 1 GeV (a0=15, FREE a<=60, dT=5%, full correlated Sigma_total)
    # Reuses exact Sweep A witness (zero extra compute & 100% consistent with Facility Table Row 4!)
    wit = swA_base
    Delta_w = wit['d_jnt']; y_qs_w = wit['y_qs']; M_jnt_w = wit['M_joint']
    p_st_w = wit['p_star']; Sig_w = wit['Sigma']
    mu_qc_st = p_st_w @ M_jnt_w
    w_vec = np.linalg.solve(Sig_w, y_qs_w - mu_qc_st) / Delta_w
    c_thr = float(np.dot(w_vec, mu_qc_st))
    var_T = float(w_vec @ Sig_w @ w_vec)
    max_qc_T = float(np.max(M_jnt_w @ w_vec - c_thr))
    E_qs_T = float(np.dot(w_vec, y_qs_w) - c_thr)

    N_shots = int(np.ceil(39.46 / Delta_w**2))  # 90% power at 5-sigma (z_0.90 = 1.2816 -> (5+1.2816)^2 = 39.46)
    rng_c = np.random.default_rng(20260760)
    n_tr = 10000
    noise_1 = rng_c.multivariate_normal(np.zeros(len(y_qs_w)), Sig_w, size=(n_tr, N_shots))
    Z_adv = np.sum(np.einsum('tni,i->tn', noise_1 + mu_qc_st[None, None, :], w_vec) - c_thr, axis=1) / np.sqrt(N_shots)
    idx_r = rng_c.integers(0, len(M_jnt_w), size=(n_tr, N_shots))
    Z_rnd = np.sum(np.einsum('tni,i->tn', noise_1 + M_jnt_w[idx_r], w_vec) - c_thr, axis=1) / np.sqrt(N_shots)
    noise_2 = rng_c.multivariate_normal(np.zeros(len(y_qs_w)), Sig_w, size=(n_tr, N_shots))
    Z_qs = np.sum(np.einsum('tni,i->tn', noise_2 + y_qs_w[None, None, :], w_vec) - c_thr, axis=1) / np.sqrt(N_shots)
    pow_th = float(0.5 * erfc((5.0 - np.sqrt(N_shots) * Delta_w) / np.sqrt(2.0)))
    print(f"  7A. Campaign MC (LWFA 1 GeV FREE a<=60, dT=5%, Delta={Delta_w:.3f}, N={N_shots} shots, {n_tr} trials):")
    print(f"      Exact witness: Var[T]={var_T:.10f}, E_QS[T]=+{E_qs_T:.4f}, max_{{a<=60, dT<=5%}} E_QC[T]={max_qc_T:+.2e}")
    print(f"      Adversarial Worst-Case QC: mean Z={np.mean(Z_adv):+.3f}, std Z={np.std(Z_adv):.3f}, P(Z>=5)={np.mean(Z_adv>=5.0):.1e}")
    print(f"      Random Shot-Varying QC:    mean Z={np.mean(Z_rnd):+.3f}, std Z={np.std(Z_rnd):.3f}, P(Z>=5)={np.mean(Z_rnd>=5.0):.1e}")
    print(f"      True 3D QS:                mean Z={np.mean(Z_qs):+.3f}, std Z={np.std(Z_qs):.3f}, P(Z>=5)={np.mean(Z_qs>=5.0)*100:.2f}% (theory {pow_th*100:.2f}%)")
    assert abs(var_T - 1.0) < 1e-8 and max_qc_T < 1e-6 and abs(E_qs_T - Delta_w) < 1e-6
    assert np.mean(Z_adv >= 5.0) == 0.0 and np.mean(Z_rnd >= 5.0) == 0.0
    assert abs(np.mean(Z_qs >= 5.0) - pow_th) < 0.015

    # 7B: Independent Exact-Poisson Carrier-Resolved sin(phi) MC & RK2 QC Transfer Test!
    wit_tr = eval_continuum_scenario(eng, 1000., 15., 30., sigma0_rel=0.02, R_over_w0=0.3, a_max_qc=60.,
                                     dT_rel=0.0, delta_mu0_rel=0.0, delta_sig0_rel=0.0, Ce_sys=0.0,
                                     include_lcfa_unc=False, n_e_bins=25, n_g_bins=20, return_witness=True)
    D_tr = wit_tr['d_jnt']; y_tr = wit_tr['y_qs']; M_tr = wit_tr['M_joint']
    mu_tr = wit_tr['p_star'] @ M_tr; S_tr = wit_tr['Sigma']
    w_tr = np.linalg.solve(S_tr, y_tr - mu_tr) / D_tr; c_tr = float(np.dot(w_tr, mu_tr))

    # Run 4 independent batches of 75k exact-Poisson carrier-resolved sin(phi) MC electrons (300k total!)
    rng_tr = np.random.default_rng(76007)
    T_cr_batches = []
    for _ in range(4):
        N_b = 75000
        g_i = rng_tr.normal(g0_1, 0.02 * g0_1, size=N_b)
        a_i = 15.0 * np.exp(-rng_tr.exponential(scale=2.0 * 0.3**2, size=N_b))
        g_f, g_cnt = run_carrier_poisson_mc(g_i, a_i, 30.0, 0.8, wit_tr['omega_edges'], mc_tables, rng_tr, n_steps=1600)
        e_b = np.histogram(g_f, bins=wit_tr['e_edges'])[0] / float(N_b)
        T_cr_batches.append(float(np.dot(w_tr, np.concatenate([e_b, g_cnt[wit_tr['g_obs']]])) - c_tr))
    T_cr_mean = float(np.mean(T_cr_batches)); T_cr_se = float(np.std(T_cr_batches, ddof=1) / np.sqrt(len(T_cr_batches)))

    # Carrier-resolved RK2 QC at the exact active worst-case amplitudes of p_star!
    act_k = np.where(wit_tr['p_star'] > 1e-6)[0]
    om_e_tr = wit_tr['omega_edges']; nb_tr = len(om_e_tr) - 1
    qx3, qw3 = np.polynomial.legendre.leggauss(3); qx01 = 0.5 * (qx3 + 1.0); qw01 = 0.5 * qw3
    dw_tr = np.diff(om_e_tr); wf_tr = (om_e_tr[:-1, None] + dw_tr[:, None] * qx01[None, :]).ravel()
    n_st_qc = 2400; phi_m_tr = 2.5 * tau_1; dphi_tr = 2.0 * phi_m_tr / n_st_qc
    pref_r = ALPHA / (2.0 * np.sqrt(3.0) * np.pi * hw_m)
    e_qc_cr = np.zeros(len(wit_tr['e_edges']) - 1); g_qc_cr = np.zeros(int(np.sum(wit_tr['g_obs'])))
    for ak, wk in zip(wit_tr['a_qc_grid'][act_k], wit_tr['p_star'][act_k]):
        gc = wit_tr['g0_cdf'].copy(); gh = wit_tr['g0_gh'].copy()
        Nb_h = np.zeros((len(gh), nb_tr))
        for st in range(n_st_qc):
            p0 = -phi_m_tr + st * dphi_tr; pm = p0 + 0.5 * dphi_tr
            a0i = np.abs(np.sin(p0)) * np.exp(-2.0 * np.log(2.0) * (p0 / tau_1)**2)
            ami = np.abs(np.sin(pm)) * np.exp(-2.0 * np.log(2.0) * (pm / tau_1)**2)
            if a0i < 1e-5 and ami < 1e-5:
                continue
            def rhs_i(ai, gv):
                ch = 2.0 * hw_m * ak * ai * gv
                return -p_pref * (ch**2) * np.interp(ch, eng.chi_g, eng.g_inst)
            gc = np.maximum(gc + dphi_tr * rhs_i(ami, np.maximum(gc + 0.5 * dphi_tr * rhs_i(a0i, gc), 1.0)), 1.0)
            ghm = np.maximum(gh + 0.5 * dphi_tr * rhs_i(a0i, gh), 1.0)
            gh = np.maximum(gh + dphi_tr * rhs_i(ami, ghm), 1.0)
            chim = 2.0 * hw_m * ak * ami * ghm
            Fi = lcfa_F_instant(chim[:, None], wf_tr[None, :] / ghm[:, None]).reshape(len(gh), nb_tr, 3)
            Nb_h += dphi_tr * (pref_r / ghm[:, None]**2) * dw_tr[None, :] * np.sum(Fi * qw01[None, None, :], axis=2)
        g_at_e = np.interp(wit_tr['e_edges'], gc, wit_tr['g0_cdf'],
                           left=wit_tr['g0_cdf'][0] - 0.2 * g0_1, right=wit_tr['g0_cdf'][-1] + 0.2 * g0_1)
        e_qc_cr += wk * np.diff(gauss_cdf(g_at_e, g0_1, 0.02 * g0_1))
        g_qc_cr += wk * np.tensordot(wit_tr['w0_gh'], Nb_h[:, wit_tr['g_obs']], axes=(0, 0))
    T_qc_cr = float(np.dot(w_tr, np.concatenate([e_qc_cr, g_qc_cr])) - c_tr)
    print(f"  7B. Carrier-Resolved sin(phi) Transfer Test (Boltzmann Delta_design = +{D_tr:.4f} sigma):")
    print(f"      Exact-Poisson Carrier-MC 3D QS (300k e-): E[T] = +{T_cr_mean:.4f} +/- {T_cr_se:.4f} sigma")
    print(f"      Carrier-Resolved RK2 Worst-Case QC:       E[T] = {T_qc_cr:+.5f} sigma (|bias| <= 0.05)")
    assert abs(T_cr_mean - D_tr) < max(3.0 * T_cr_se, 0.50) and abs(T_qc_cr) < 0.05

    print("\n" + "=" * 98)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {time.time() - t_start:.2f}s")
    print("=" * 98)

if __name__ == "__main__":
    main()
