#!/usr/bin/env python3
"""
Standalone Quantitative Verification Suite for PC-000760 (Revised):
Experimental Discrimination of Stochastic Quantum Radiation Reaction (QS)
from Continuous Semiclassical Radiation Reaction (QC).

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no external files).

Verifies:
  [1/7] Exact LCFA Gaunt moments g(chi), g2(chi), 1D factorization of F_bar(chi_env, s),
        and 1D Boltzmann solver vs independent exact-Poisson carrier-resolved sin(phi) MC.
  [2/7] Theorem 1: exact pushforward electron mimic p_QC*(a), bulk-photon degeneracy,
        cap-explicit continuum bin-refinement invariance (a_max=60), and calibrated
        straggling DPI bound (a_max=16.5).
  [3/7] Theorem 2: leading-edge radiative cap chi_max(a) (exact CL & QC ODE vs self-consistent)
        and explicit cap-dependent 2D concave envelope Y_QS / U_QC(Delta E; a_max) across
        a_max in [1.1 a0, 1.5 a0, 2 a0, 3 a0, 100, 300, 1000] with exact crossover a_crit.
  [4/7] Theorem 3 (Revised — Exact Heteroscedastic & Common-Systematic Minimax Witness):
        - 4A: Explicit audit of previous QS-covariance witness defects (Reviewer Points 1 & 2):
              amplitude-cap drop (a_max=60->300), QC null variance blowup (Var_stat=7.87 vs 0.94
              for QS at a=60 for 1 GeV), and common-systematic saturation on Los CsI (2.79 sigma at N=7).
        - 4B: Universal 4-facility x cap-sensitivity table solved to certified primal-dual
              optimality (rel_gap < 1e-5) via Nesterov-Nemirovskii self-concordant log-barrier
              IPM for Model I (calibration+theory common, beam jitter per-shot) and Model II
              (all systematics common), with median-discovery N5 and 90%-power N5_90 shot counts.
        - 4C: Calibration / common-systematic precision floor scan showing exact precision
              needed to achieve 5 sigma on Los 2026 CsI, Los + hard-gamma, and LWFA 1 GeV.
  [5/7] Experimental Design Phase Diagrams (Sweeps A-D, cap-explicit & heteroscedastic) and
        Exact Heteroscedastic + Common-Systematic Arbitrary-Chirp pi(gamma0, a) Multi-Slice IPM.
  [6/7] Quantitative Audit of Los et al. (2026) (Nature Commun. 17, 1157): published 10-shot
        Bayes factors, 10-shot sigma_a0 inflation summary, analytic Taylor verification of the
        (up+down)/2 dispersion sign error, and parametric per-bin variance-inflation sensitivity
        table (explicitly without any synthetic hard-coded 1067x claim).
  [7/7] End-to-End Validation:
        - 7A: 20,000-trial campaign MC with TRUE Poisson photon + Multinomial electron sampling
              and campaign-common systematics held fixed across shots: demonstrates old-witness
              Type-I breakdown (FPR ~ 45% at a=60) and new minimax witness exact Type-I control
              (0/20,000 false positives across p*, worst pure vertex, extreme a_max, and random
              shot-varying QC sequences) with QS power matching analytical theory.
        - 7B: Independent exact-Poisson carrier-resolved sin(phi) MC & RK2 QC transfer test
              directly on the revised heteroscedastic minimax witness.
"""
import os
# Prevent BLAS thread thrashing on small (50x50) Cholesky/dgemv operations across cores
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import concurrent.futures
import math
import time
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.linalg import solve_triangular
from scipy.optimize import brentq, minimize_scalar
from scipy.special import erf, erfc, i0e, kv

# Physical constants
ALPHA = 1.0 / 137.035999084
M_E_MEV = 0.510998950
HBAR_C_MEV_UM = 1.973269804e-7
C_UM_FS = 0.299792458


def hbar_omega_MeV(lam_um=0.8):
    return 2.0 * np.pi * HBAR_C_MEV_UM / lam_um


def gauss_cdf(x, mu, sig):
    return 0.5 * (1.0 + erf((x - mu) / (np.sqrt(2.0) * sig)))


# ==============================================================================
# 1. Exact LCFA Ritus-Nikishov Kernel & Exact 1D Factorization
# ==============================================================================

_GL_X, _GL_W = np.polynomial.legendre.leggauss(20)
_U_GL = 0.5 * (_GL_X + 1.0)
_WU_GL = 0.5 * _GL_W


def int_K13(xi):
    """Exact int_xi^inf K_{1/3}(y) dy via 20-pt Gauss-Legendre substitution y = xi / u^2."""
    xi = np.asarray(xi, dtype=float)
    out = np.zeros_like(xi)
    m = (xi > 0.0) & (xi < 65.0)
    if np.any(m):
        xm = xi[m]
        y = xm[:, None] / (_U_GL[None, :] ** 2)
        jac = 2.0 * xm[:, None] / (_U_GL[None, :] ** 3)
        kvals = np.where(y < 80.0, kv(1.0 / 3.0, np.minimum(y, 80.0)), 0.0)
        out[m] = np.sum(_WU_GL[None, :] * kvals * jac, axis=1)
    out[xi <= 0.0] = np.pi / np.sqrt(3.0)
    return out


def lcfa_F_instant(chi, s):
    """Exact instantaneous Ritus-Nikishov LCFA kernel F(chi, s), s = omega / gamma."""
    chi = np.asarray(chi, dtype=float)
    s = np.asarray(s, dtype=float)
    valid = (chi > 1e-12) & (s > 1e-12) & (s < 1.0 - 1e-12)
    out = np.zeros(np.broadcast(chi, s).shape, dtype=float)
    if not np.any(valid):
        return out
    ch = np.broadcast_to(chi, out.shape)[valid]
    sv = np.broadcast_to(s, out.shape)[valid]
    xi = 2.0 * sv / (3.0 * ch * (1.0 - sv))
    m = xi < 65.0
    vals = np.zeros_like(xi)
    if np.any(m):
        xm, sm = xi[m], sv[m]
        vals[m] = (1.0 - sm + 1.0 / (1.0 - sm)) * kv(2.0 / 3.0, xm) - int_K13(xm)
    out[valid] = np.maximum(vals, 0.0)
    return out


def exact_moment_tilde(order, chi_arr):
    """Exact LCFA moments g(chi) [order=1] and g2(chi) [order=2] via 36-pt Gauss-Legendre on u."""
    gx, gw = np.polynomial.legendre.leggauss(36)
    u = 0.5 * (gx + 1.0)
    wu = 0.5 * gw
    y = 2.0 * u / (1.0 - u) ** 2
    dyd_u = 2.0 * (1.0 + u) / (1.0 - u) ** 3
    chi_arr = np.asarray(chi_arr, dtype=float)
    out = np.ones_like(chi_arr)
    for i, c in enumerate(chi_arr):
        if c < 1e-7:
            out[i] = 1.0
            continue
        arg = 3.0 * c * y / 2.0
        s = arg / (1.0 + arg)
        ds_dy = (3.0 * c / 2.0) / (1.0 + arg) ** 2
        F = lcfa_F_instant(c, s)
        if order == 1:
            norm = (2.0 * np.pi / np.sqrt(3.0)) * c ** 2
            out[i] = float(np.sum(wu * dyd_u * ds_dy * s * F) / norm)
        elif order == 2:
            norm = (55.0 * np.pi / 24.0) * c ** 3
            out[i] = float(np.sum(wu * dyd_u * ds_dy * (s ** 2) * F) / norm)
    return out


class LCFAEngine:
    """
    Cycle-averaged LCFA radiation-reaction engine using exact 1D factorization:
      F_bar(chi_env, s) = (1 - s + 1/(1-s)) * K23_bar(xi_env) - IK13_bar(xi_env)
    with extended chi_g up to 1000.0 (preventing any clipping at extreme a_max <= 1000).
    """

    def __init__(self, n_theta=16):
        self.chi_g = np.concatenate([[0.0], np.geomspace(1e-5, 1000.0, 600)])
        self.g_inst = exact_moment_tilde(1, self.chi_g)
        self.g2_inst = exact_moment_tilde(2, self.chi_g)

        th_x, th_w = np.polynomial.legendre.leggauss(n_theta)
        self.sin_th = np.sin(0.25 * np.pi * (th_x + 1.0))
        self.w_th = 0.5 * th_w
        chi_th = self.chi_g[:, None] * self.sin_th[None, :]
        g_th = np.interp(chi_th, self.chi_g, self.g_inst)
        self.P_cyc = np.sum(self.w_th[None, :] * (chi_th ** 2) * g_th, axis=1)

        self.xi_grid = np.concatenate([np.geomspace(1e-9, 1e-1, 200), np.geomspace(1e-1, 55.0, 400)[1:]])
        self.log_xi = np.log(self.xi_grid)
        xi_inst = self.xi_grid[:, None] / self.sin_th[None, :]
        k23_mat = np.where(xi_inst < 65.0, kv(2.0 / 3.0, np.minimum(xi_inst, 65.0)), 0.0)
        ik13_mat = int_K13(xi_inst)
        self.K23_bar = np.sum(self.w_th[None, :] * k23_mat, axis=1)
        self.IK13_bar = np.sum(self.w_th[None, :] * ik13_mat, axis=1)
        self.log_K23_bar = np.log(np.maximum(self.K23_bar, 1e-300))
        self.log_IK13_bar = np.log(np.maximum(self.IK13_bar, 1e-300))

    def power_cyc(self, chi_env):
        return np.interp(chi_env, self.chi_g, self.P_cyc)

    def F_bar(self, chi_env, s):
        chi_env = np.asarray(chi_env, dtype=float)
        s = np.asarray(s, dtype=float)
        shape = np.broadcast(chi_env, s).shape
        out = np.zeros(shape, dtype=float)
        valid = (chi_env > 1e-10) & (s > 1e-10) & (s < 1.0 - 1e-10)
        if not np.any(valid):
            return out
        ch = np.broadcast_to(chi_env, shape)[valid]
        sv = np.broadcast_to(s, shape)[valid]
        xi = 2.0 * sv / (3.0 * ch * (1.0 - sv))
        m = xi < 54.0
        vals = np.zeros_like(xi)
        if np.any(m):
            lxi = np.log(np.maximum(xi[m], 1e-9))
            k23 = np.exp(np.interp(lxi, self.log_xi, self.log_K23_bar))
            ik13 = np.exp(np.interp(lxi, self.log_xi, self.log_IK13_bar))
            sm = sv[m]
            vals[m] = (1.0 - sm + 1.0 / (1.0 - sm)) * k23 - ik13
        out[valid] = np.maximum(vals, 0.0)
        return out

    def solve_qc_batch(self, gamma0, a_arr, T_fs=30.0, lam_um=0.8, n_phi=80, omega_edges=None):
        """Vectorized cycle-averaged QC RK2 trajectory + exact 3-pt GL photon bin integral."""
        hw_m = hbar_omega_MeV(lam_um) / M_E_MEV
        tau = (2.0 * np.pi * C_UM_FS / lam_um) * T_fs
        phi_max = 2.5 * tau
        phis = np.linspace(-phi_max, phi_max, n_phi + 1)
        dphi = phis[1] - phis[0]
        f_env = np.exp(-2.0 * np.log(2.0) * (phis / tau) ** 2)
        f_mid = np.exp(-2.0 * np.log(2.0) * ((phis[:-1] + 0.5 * dphi) / tau) ** 2)

        g0_b, a_b = np.broadcast_arrays(np.asarray(gamma0, dtype=float), np.asarray(a_arr, dtype=float))
        g = g0_b.copy()
        pref_e = ALPHA / (3.0 * hw_m)

        want_g = omega_edges is not None
        if want_g:
            om_e = np.asarray(omega_edges, dtype=float)
            nb = len(om_e) - 1
            dw = np.diff(om_e)
            qx, qw = np.polynomial.legendre.leggauss(3)
            qx01 = 0.5 * (qx + 1.0)
            qw01 = 0.5 * qw
            w_flat = (om_e[:-1, None] + dw[:, None] * qx01[None, :]).ravel()
            pref_r = ALPHA / (2.0 * np.sqrt(3.0) * np.pi * hw_m)
            N_bins = np.zeros(g.shape + (nb,), dtype=float)

        for k in range(n_phi):
            chi1 = 2.0 * hw_m * a_b * f_env[k] * g
            g_m = np.maximum(g - 0.5 * dphi * pref_e * self.power_cyc(chi1), 1.0)
            chi_m = 2.0 * hw_m * a_b * f_mid[k] * g_m
            if want_g:
                s_mat = w_flat[(None,) * g.ndim + (slice(None),)] / g_m[..., None]
                Fb = self.F_bar(chi_m[..., None], s_mat).reshape(g.shape + (nb, 3))
                N_bins += dphi * (pref_r / (g_m[..., None] ** 2)) * dw * np.sum(Fb * qw01, axis=-1)
            g = np.maximum(g - dphi * pref_e * self.power_cyc(chi_m), 1.0)

        return (g, N_bins) if want_g else g

    def solve_qs_boltzmann_multi(self, gamma_grid, F_init_mat, a, T_fs=30.0, lam_um=0.8, n_phi=48, omega_edges=None):
        """
        Conservative Crank-Nicolson LCFA linear Boltzmann solver with exact sub-grid
        energy-conservation closure and 3-pt Gauss-Legendre jump-bin quadrature,
        propagating multiple columns simultaneously.
        """
        F = np.atleast_2d(F_init_mat)
        if F.shape[0] != len(gamma_grid):
            F = F.T
        F = F.copy()
        M, C = F.shape
        dg = gamma_grid[1] - gamma_grid[0]
        hw_m = hbar_omega_MeV(lam_um) / M_E_MEV
        pref_const = ALPHA / (2.0 * np.sqrt(3.0) * np.pi * hw_m)
        p_pref = ALPHA / (3.0 * hw_m)
        tau = (2.0 * np.pi * C_UM_FS / lam_um) * T_fs

        want_g = omega_edges is not None
        if want_g:
            om_e = np.asarray(omega_edges, dtype=float)
            nb = len(om_e) - 1
            dw_b = np.diff(om_e)
            qx, qw = np.polynomial.legendre.leggauss(3)
            qx01 = 0.5 * (qx + 1.0); qw01 = 0.5 * qw
            w_flat = (om_e[:-1, None] + dw_b[:, None] * qx01[None, :]).ravel()
            N_bins = np.zeros((C, nb), dtype=float)
        else:
            qx, qw = np.polynomial.legendre.leggauss(3)
            qx01 = 0.5 * (qx + 1.0); qw01 = 0.5 * qw
            N_bins = None

        if a < 1e-6:
            return (F, N_bins) if want_g else F

        I_mat = np.eye(M)
        iu, ju = np.triu_indices(M, k=1)
        ks = (ju - iu).astype(float)
        gj = gamma_grid[ju]
        w_lo = (ks - 0.5) * dg
        w_hi = np.minimum((ks + 0.5) * dg, gj * (1.0 - 1e-9))
        dw = np.maximum(w_hi - w_lo, 0.0)
        s_tri = (w_lo[:, None] + dw[:, None] * qx01[None, :]) / gj[:, None]
        fac_tri = (pref_const / gj) * (dw / gj)
        j_sub = np.arange(1, M); i_sub = j_sub - 1

        phi_edges = np.linspace(-2.5 * tau, 2.5 * tau, n_phi + 1)
        dphi = phi_edges[1] - phi_edges[0]
        phi_mids = 0.5 * (phi_edges[:-1] + phi_edges[1:])

        for n in range(n_phi):
            a_env = a * np.exp(-2.0 * np.log(2.0) * (phi_mids[n] / tau) ** 2)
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
            if want_g:
                act = np.where(np.max(F_mid, axis=1) > 1e-14)[0]
                if len(act) > 0:
                    ga = gamma_grid[act]; Fa = F_mid[act, :]
                    F_aw = self.F_bar(chi_all[act, None], w_flat[None, :] / ga[:, None]).reshape(len(act), nb, 3)
                    bin_rate = (pref_const / ga[:, None] ** 2) * dw_b[None, :] * np.sum(F_aw * qw01[None, None, :], axis=2)
                    N_bins += dphi * (Fa.T @ bin_rate)
        return (F, N_bins) if want_g else F


# ==============================================================================
# 2. Exact Carrier-Resolved sin(phi) Poisson Monte Carlo Engine
# ==============================================================================

def build_mc_tables(n_chi=180, n_s=240):
    chi_mc = np.geomspace(1e-4, 10.0, n_chi)
    s_u = np.linspace(0.0, 1.0, n_s + 1)
    s_edges = 0.5 * (1.0 - np.cos(np.pi * s_u))
    s_edges[0] = 1e-7
    s_edges[-1] = 1.0 - 1e-7
    s_mid = 0.5 * (s_edges[:-1] + s_edges[1:])
    ds = np.diff(s_edges)
    F_mat = lcfa_F_instant(chi_mc[:, None], s_mid[None, :])
    w_mat = F_mat * ds[None, :]
    rate_int = np.sum(w_mat, axis=1)
    cdf_mat = np.cumsum(w_mat, axis=1)
    cdf_mat /= np.maximum(cdf_mat[:, -1:], 1e-30)
    cdf_mat = np.hstack([np.zeros((n_chi, 1)), cdf_mat])
    return dict(log_chi=np.log(chi_mc), rate_int=rate_int, cdf_mat=cdf_mat, s_edges=s_edges)


def run_carrier_poisson_mc(gamma_init, a_init, T_fs, lam_um, omega_edges, tables, rng, n_steps=1400):
    hw_m = hbar_omega_MeV(lam_um) / M_E_MEV
    tau = (2.0 * np.pi * C_UM_FS / lam_um) * T_fs
    phi_max = 2.5 * tau
    dphi = 2.0 * phi_max / n_steps
    pref_r = ALPHA / (2.0 * np.sqrt(3.0) * np.pi * hw_m)

    g = np.asarray(gamma_init, dtype=float).copy()
    a = np.asarray(a_init, dtype=float)
    N = len(g)
    nb = len(omega_edges) - 1
    g_counts = np.zeros(nb, dtype=float)

    log_chi_t = tables["log_chi"]
    rate_int_t = tables["rate_int"]
    cdf_t = tables["cdf_mat"]
    s_e = tables["s_edges"]
    n_chi = len(log_chi_t)

    for st in range(n_steps):
        phi = -phi_max + (st + 0.5) * dphi
        a_inst = np.abs(np.sin(phi)) * np.exp(-2.0 * np.log(2.0) * (phi / tau) ** 2)
        if a_inst < 1e-5:
            continue
        chi = 2.0 * hw_m * a * a_inst * g
        active = chi > 1e-4
        if not np.any(active):
            continue
        idx_a = np.where(active)[0]
        lch = np.clip(np.log(chi[idx_a]), log_chi_t[0], log_chi_t[-1])
        r_int = np.interp(lch, log_chi_t, rate_int_t)
        lam_step = dphi * (pref_r / g[idx_a]) * r_int
        n_em = rng.poisson(lam_step)
        em_loc = np.where(n_em > 0)[0]
        if len(em_loc) == 0:
            continue
        for loc in em_loc:
            p_i = idx_a[loc]
            k_em = int(n_em[loc])
            ic = int(np.clip(np.searchsorted(log_chi_t, lch[loc]), 1, n_chi - 1))
            t_w = (lch[loc] - log_chi_t[ic - 1]) / (log_chi_t[ic] - log_chi_t[ic - 1])
            cdf_row = (1.0 - t_w) * cdf_t[ic - 1] + t_w * cdf_t[ic]
            for _ in range(k_em):
                if g[p_i] <= 1.5:
                    break
                s_draw = float(np.interp(rng.random(), cdf_row, s_e))
                om = s_draw * g[p_i]
                g[p_i] = max(g[p_i] - om, 1.0)
                if omega_edges[0] <= om < omega_edges[-1]:
                    b_i = int(np.searchsorted(omega_edges, om, side="right") - 1)
                    if 0 <= b_i < nb:
                        g_counts[b_i] += 1.0
    return g, g_counts / float(N)


# ==============================================================================
# 3. Exact Optimizers: Wolfe-MNP Simplex & Nesterov-Nemirovskii Self-Concordant IPM
# ==============================================================================

def wolfe_mnp_simplex(P, y, tol=1e-11, max_iter=500):
    """Exact finite-step Wolfe Minimum-Norm-Point solver on conv(P): min_{p in Delta} ||P^T p - y||_2."""
    Q = P - y[None, :]
    n = Q.shape[0]
    sq = np.einsum("ij,ij->i", Q, Q)
    i0 = int(np.argmin(sq))
    S = [i0]
    w = np.array([1.0])
    x = Q[i0].copy()

    for _ in range(max_iter):
        dots = Q @ x
        nx2 = float(np.dot(x, x))
        j = int(np.argmin(dots))
        gap = nx2 - float(dots[j])
        if gap <= tol * max(1.0, nx2):
            break
        if j in S:
            break
        S.append(j)
        w = np.append(w, 0.0)
        for _minor in range(max_iter):
            Qs = Q[S]
            G = Qs @ Qs.T
            m = len(S)
            A = np.zeros((m + 1, m + 1))
            A[:m, :m] = G + 1e-13 * np.eye(m)
            A[:m, m] = 1.0
            A[m, :m] = 1.0
            rhs = np.zeros(m + 1)
            rhs[m] = 1.0
            try:
                u = np.linalg.solve(A, rhs)[:m]
            except np.linalg.LinAlgError:
                u = np.linalg.lstsq(A, rhs, rcond=None)[0][:m]
            if np.all(u > 1e-13):
                w = u / np.sum(u)
                x = w @ Qs
                break
            neg = u <= 1e-13
            denom = np.where(neg, w - u, 1.0)
            ratios = np.where(neg, w / np.maximum(denom, 1e-30), np.inf)
            theta = float(np.clip(np.min(ratios), 0.0, 1.0))
            w = (1.0 - theta) * w + theta * u
            keep = w > 1e-13
            if not np.any(keep):
                ib = int(np.argmax(w))
                S = [S[ib]]
                w = np.array([1.0])
                x = Q[S[0]].copy()
                break
            S = [S[k] for k in range(m) if keep[k]]
            w = w[keep]
            w /= np.sum(w)
            x = w @ Q[S]

    p_full = np.zeros(n)
    for k, idx in enumerate(S):
        p_full[idx] = w[k]
    dist = float(np.linalg.norm(x))
    kkt = float(np.dot(x, x) - np.min(Q @ x))
    return dist, p_full, max(kkt, 0.0)


def wolfe_mnp_minkowski(M_slices, q_slices, y, tol=1e-10, max_iter=600):
    """Exact Wolfe-MNP on Minkowski sum sum_j q_j conv(M_j) for QS-cov reference."""
    J, Ka, d = M_slices.shape
    M_c = M_slices - y[None, None, :]

    def lmo(x):
        best = np.zeros(d)
        for j in range(J):
            best += q_slices[j] * M_c[j, int(np.argmin(M_c[j] @ x))]
        return best

    v0 = lmo(np.mean(np.tensordot(q_slices, M_c, axes=(0, 0)), axis=0))
    V = [v0]
    w = np.array([1.0])
    x = v0.copy()
    for it in range(max_iter):
        v = lmo(x)
        nx2 = float(np.dot(x, x))
        gap = nx2 - float(np.dot(v, x))
        if gap <= tol * max(1.0, nx2) or nx2 < 1e-14:
            return float(np.sqrt(max(nx2, 0.0))), max(gap, 0.0), it
        V.append(v)
        w = np.append(w, 0.0)
        for _ in range(100):
            Vm = np.array(V)
            m = len(V)
            A = np.zeros((m + 1, m + 1))
            A[:m, :m] = Vm @ Vm.T + 1e-13 * np.eye(m)
            A[:m, m] = 1.0
            A[m, :m] = 1.0
            rhs = np.zeros(m + 1)
            rhs[m] = 1.0
            try:
                u = np.linalg.solve(A, rhs)[:m]
            except np.linalg.LinAlgError:
                u = np.linalg.lstsq(A, rhs, rcond=None)[0][:m]
            if np.all(u > 1e-13):
                w = u / np.sum(u)
                x = w @ Vm
                break
            neg = u <= 1e-13
            ratios = np.where(neg, w / np.maximum(w - u, 1e-30), np.inf)
            th = float(np.clip(np.min(ratios), 0.0, 1.0))
            w = (1.0 - th) * w + th * u
            keep = w > 1e-13
            if not np.any(keep):
                ib = int(np.argmax(w))
                V = [V[ib]]
                w = np.array([1.0])
                x = V[0].copy()
                break
            V = [V[k] for k in range(m) if keep[k]]
            w = w[keep]
            w /= np.sum(w)
            x = w @ np.array(V)
    nx2 = float(np.dot(x, x))
    return float(np.sqrt(max(nx2, 0.0))), max(nx2 - float(np.dot(lmo(x), x)), 0.0), max_iter


def solve_ipm_sc(
    y_qs, d_stat_qs, V_rand_qs, V_com_qs,
    M_qc, D_stat_qc, V_rand_qc, V_com_qc,
    N_shots, all_sys_common=False,
    use_stat_env=True,
    z_alpha=5.0, z_beta=0.0, theta=1.0,
    tol=1e-6,
):
    """
    BLAS-accelerated Nesterov-Nemirovskii self-concordant log-barrier IPM solving:
      Q* = min_{p in Delta_K} (y_qs - M_qc^T p)^T Sigma_N(p)^{-1} (y_qs - M_qc^T p)
         = max_{w in R^d} [ 2 w^T y_qs - max_{k=1..K} (2 w^T mu_k + w^T Sigma_{N,k} w) ].
    Returns certified dual lower bound Qd(w) <= Q* <= Qp(p) and exact minimax witness w_star.
    By AM-GM, any dual-feasible w_star guarantees worst-case null Z >= sqrt(Qd) over ALL p in Delta_K.
    """
    K, d = M_qc.shape
    invN = 1.0 / float(N_shots)
    D_eff = np.maximum(D_stat_qc, d_stat_qs[None, :]) if use_stat_env else D_stat_qc
    D_N = invN * D_eff
    d_N_qs = invN * d_stat_qs

    if all_sys_common:
        V_all = np.concatenate([V_rand_qc, V_com_qc], axis=1)
        V_qs_all = np.concatenate([V_rand_qs, V_com_qs], axis=0)
    else:
        V_all = np.concatenate([np.sqrt(invN) * V_rand_qc, V_com_qc], axis=1)
        V_qs_all = np.concatenate([np.sqrt(invN) * V_rand_qs, V_com_qs], axis=0)
    R = V_all.shape[1]

    diag_qs = d_N_qs + (np.sum(V_qs_all ** 2, axis=0) if len(V_qs_all) > 0 else 0.0)
    s_ref = np.sqrt(np.maximum(diag_qs, 1e-30))
    yw = y_qs / s_ref
    Mw = M_qc / s_ref[None, :]
    Dw = D_N / (s_ref[None, :] ** 2)
    Vw = V_all / s_ref[None, None, :] if R > 0 else V_all

    if z_beta > 0.0:
        c0 = (z_alpha ** 2) / theta
        c1 = (z_beta ** 2) / (1.0 - theta)
        Dw = c0 * Dw
        if R > 0:
            Vw = np.sqrt(c0) * Vw
        V_qs_w = V_qs_all / s_ref[None, :] if len(V_qs_all) > 0 else np.zeros((0, d))
        S_shift = c1 * (np.diag(d_N_qs / (s_ref ** 2)) + (V_qs_w.T @ V_qs_w if len(V_qs_w) > 0 else 0.0))
    else:
        S_shift = None

    Vw_2d = np.ascontiguousarray(Vw.reshape(K * R, d)) if R > 0 else None

    V_qs_w0 = V_qs_all / s_ref[None, :] if len(V_qs_all) > 0 else np.zeros((0, d))
    S_qs_w = np.diag(d_N_qs / (s_ref ** 2)) + (V_qs_w0.T @ V_qs_w0 if len(V_qs_w0) > 0 else 0.0)
    if z_beta > 0.0:
        S_qs_w = ((z_alpha ** 2) / theta + (z_beta ** 2) / (1.0 - theta)) * S_qs_w
    L_qs_w = np.linalg.cholesky(S_qs_w)
    _, p_mnp, _ = wolfe_mnp_simplex(np.linalg.solve(L_qs_w, Mw.T).T, np.linalg.solve(L_qs_w, yw))
    act0 = p_mnp > 1e-12
    pa0 = p_mnp[act0] / np.sum(p_mnp[act0])
    S0 = np.diag(pa0 @ Dw[act0])
    if R > 0:
        Va0 = (Vw[act0] * np.sqrt(pa0)[:, None, None]).reshape(-1, d)
        S0 += Va0.T @ Va0
    if S_shift is not None:
        S0 += S_shift
    r0 = yw - pa0 @ Mw[act0]
    L0 = np.linalg.cholesky(S0)
    Q_ub = float(r0 @ np.linalg.solve(L0.T, np.linalg.solve(L0, r0)))
    if Q_ub < 1e-14:
        return dict(val=0.0, Qd=0.0, Qp=Q_ub, rel_gap=0.0, w_star=np.zeros(d), p_star=p_mnp,
                    tau_med=0.0, min_vtx_Z_env=0.0, var_qs=0.0, means_k=np.zeros(K), vars_env_k=np.ones(K))
    c_scale = np.sqrt(Q_ub)
    yw = yw / c_scale
    Mw = Mw / c_scale

    def phi_only(w):
        quad = Dw @ (w * w)
        if R > 0:
            Vwu = (Vw_2d @ w).reshape(K, R)
            quad = quad + np.sum(Vwu * Vwu, axis=1)
        if S_shift is not None:
            quad = quad + float(w @ (S_shift @ w))
        return 2.0 * (Mw @ w) + quad

    def phi_and_G(w):
        Sig_w = Dw * w[None, :]
        if R > 0:
            Vwu = (Vw_2d @ w).reshape(K, R)
            Sig_w = Sig_w + np.sum(Vwu[:, :, None] * Vw, axis=1)
            quad = Dw @ (w * w) + np.sum(Vwu * Vwu, axis=1)
        else:
            quad = Dw @ (w * w)
        if S_shift is not None:
            Sw = S_shift @ w
            Sig_w = Sig_w + Sw[None, :]
            quad = quad + float(np.dot(w, Sw))
        return 2.0 * (Mw @ w) + quad, 2.0 * (Mw + Sig_w)

    def quad_step(dw):
        q = Dw @ (dw * dw)
        if R > 0:
            Vdw = (Vw_2d @ dw).reshape(K, R)
            q = q + np.sum(Vdw * Vdw, axis=1)
        if S_shift is not None:
            q = q + float(dw @ (S_shift @ dw))
        return q

    w = np.zeros(d); t = 1.0; mu = float(K)
    best_gap = np.inf; best_Qd = 0.0; best_Qp = 1.0; best_w = np.zeros(d); best_p = p_mnp.copy()

    for outer in range(28):
        dec = np.inf
        for _nt in range(35):
            phi, G = phi_and_G(w)
            s = t - phi
            inv_s = 1.0 / s
            inv_s2 = inv_s * inv_s
            B_val = mu * (t - 2.0 * float(np.dot(yw, w))) - float(np.sum(np.log(s)))
            gw = -2.0 * mu * yw + inv_s @ G
            gt = mu - float(np.sum(inv_s))
            grad = np.empty(d + 1); grad[:d] = gw; grad[d] = gt
            S_inv = np.diag(inv_s @ Dw)
            if R > 0:
                Va = Vw_2d * np.repeat(np.sqrt(inv_s), R)[:, None]
                S_inv += Va.T @ Va
            if S_shift is not None:
                S_inv += float(np.sum(inv_s)) * S_shift
            Gs = G * inv_s[:, None]
            H = np.empty((d + 1, d + 1))
            H[:d, :d] = 2.0 * S_inv + Gs.T @ Gs
            h_wt = -inv_s2 @ G
            H[:d, d] = h_wt; H[d, :d] = h_wt
            H[d, d] = float(np.sum(inv_s2))
            try:
                L = np.linalg.cholesky(H)
                step = -np.linalg.solve(L.T, np.linalg.solve(L, grad))
            except np.linalg.LinAlgError:
                H_reg = H + 1e-13 * np.diag(np.maximum(np.diag(H), 1.0))
                step = -np.linalg.lstsq(H_reg, grad, rcond=None)[0]
            dec = -float(np.dot(grad, step))
            if dec <= 1e-6:
                break
            dw = step[:d]; dt = float(step[d])
            a_q = quad_step(dw); b_q = dt - (G @ dw)
            disc = np.sqrt(np.maximum(b_q * b_q + 4.0 * a_q * s, 0.0))
            denom = -b_q + disc
            al_vec = np.where(denom > 1e-30, 2.0 * s / np.maximum(denom, 1e-30), np.inf)
            al_max = float(np.min(al_vec))
            lam = np.sqrt(max(dec, 0.0))
            al_sc = 1.0 / (1.0 + lam) if lam > 0.25 else 1.0
            al = min(al_sc, 0.95 * al_max)
            accepted = False
            for _ls in range(25):
                wn = w + al * dw; tn = t + al * dt
                sn = tn - phi_only(wn)
                if np.all(sn > 0.0):
                    Bn = mu * (tn - 2.0 * float(np.dot(yw, wn))) - float(np.sum(np.log(sn)))
                    if Bn <= B_val - 1e-4 * al * dec + 1e-12 * max(1.0, abs(B_val)):
                        w, t = wn, tn; accepted = True; break
                al *= 0.5
            if not accepted:
                break

        phi = phi_only(w); s = t - phi
        Qd = 2.0 * float(np.dot(yw, w)) - float(np.max(phi))
        p_raw = 1.0 / np.maximum(mu * s, 1e-300)
        p = p_raw / np.sum(p_raw)
        S = np.diag(p @ Dw)
        if R > 0:
            Va = Vw_2d * np.repeat(np.sqrt(p), R)[:, None]
            S += Va.T @ Va
        if S_shift is not None:
            S += S_shift
        r = yw - p @ Mw
        try:
            Lp = np.linalg.cholesky(S)
            Qp = float(r @ np.linalg.solve(Lp.T, np.linalg.solve(Lp, r)))
        except np.linalg.LinAlgError:
            Qp = np.inf
        gap = Qp - Qd
        if Qd > 0.0 and gap < best_gap:
            best_gap, best_Qd, best_Qp, best_w, best_p = gap, Qd, Qp, w.copy(), p.copy()
        if best_gap <= tol * max(1e-6, best_Qd) and best_Qd > 0.0:
            break
        if outer >= 10 and gap > 5.0 * best_gap and best_gap < 1e-4 * max(1e-6, best_Qd):
            break
        if dec <= 1e-3:
            mu *= 8.0
        elif dec <= 1.0:
            mu *= 1.5

    Qd_f = (c_scale ** 2) * best_Qd
    Qp_f = (c_scale ** 2) * best_Qp
    gap_f = (c_scale ** 2) * best_gap
    val = np.sqrt(max(Qd_f, 0.0))
    w_star = (c_scale * best_w / s_ref) / val if val > 1e-12 else np.zeros(d)
    tau_med = float(np.dot(w_star, y_qs))

    means_k = M_qc @ w_star
    vars_env_k = D_N @ (w_star * w_star)
    vars_raw_k = (invN * D_stat_qc) @ (w_star * w_star)
    if R > 0:
        Vw_orig = (V_all.reshape(K * R, d) @ w_star).reshape(K, R)
        sys_v = np.sum(Vw_orig * Vw_orig, axis=1)
        vars_env_k = vars_env_k + sys_v
        vars_raw_k = vars_raw_k + sys_v
    var_qs = float(np.dot(d_N_qs, w_star * w_star) + (np.sum((V_qs_all @ w_star) ** 2) if len(V_qs_all) > 0 else 0.0))
    min_vtx_Z_env = float(np.min((tau_med - means_k) / np.sqrt(np.maximum(vars_env_k, 1e-30))))
    return dict(val=val, Qd=Qd_f, Qp=Qp_f, rel_gap=gap_f / max(1e-12, Qd_f),
                w_star=w_star, p_star=best_p, tau_med=tau_med,
                min_vtx_Z_env=min_vtx_Z_env, var_qs=var_qs,
                means_k=means_k, vars_env_k=vars_env_k, vars_raw_k=vars_raw_k)


def solve_chirp_ipm(y_qs, d_stat_qs, V_com_qs, M_slices, D_stat_slices, V_com_slices, q_slices, N_shots, tol=1e-5):
    """Exact multi-slice self-concordant log-barrier IPM for arbitrary chirp pi(gamma0, a)."""
    J, Ka, d = M_slices.shape
    invN = 1.0 / float(N_shots)
    D_eff = np.maximum(D_stat_slices, d_stat_qs[None, None, :])
    D_N = invN * D_eff
    R = V_com_slices.shape[2]

    diag_qs = invN * d_stat_qs + (np.sum(V_com_qs ** 2, axis=0) if len(V_com_qs) > 0 else 0.0)
    s_ref = np.sqrt(np.maximum(diag_qs, 1e-30))
    yw = y_qs / s_ref
    Mw = M_slices / s_ref[None, None, :]
    Dw = D_N / (s_ref[None, None, :] ** 2)
    Vw = V_com_slices / s_ref[None, None, None, :] if R > 0 else V_com_slices

    JK = J * Ka
    Mw_2d = np.ascontiguousarray(Mw.reshape(JK, d))
    Dw_2d = np.ascontiguousarray(Dw.reshape(JK, d))
    Vw_3d = np.ascontiguousarray(Vw.reshape(JK, R, d)) if R > 0 else None
    Vw_2d = np.ascontiguousarray(Vw.reshape(JK * R, d)) if R > 0 else None

    S_qs_w = np.diag(invN * d_stat_qs / (s_ref ** 2)) + ((V_com_qs / s_ref[None, :]).T @ (V_com_qs / s_ref[None, :]) if len(V_com_qs) > 0 else 0.0)
    L_qs_w = np.linalg.cholesky(S_qs_w)
    M_qs_w = np.array([np.linalg.solve(L_qs_w, Mw[j].T).T for j in range(J)])
    d_mink, _, _ = wolfe_mnp_minkowski(M_qs_w, q_slices, np.linalg.solve(L_qs_w, yw), max_iter=600)
    if d_mink < 1e-4:
        return dict(val=0.0, d_qs_cov=d_mink, rel_gap=0.0)
    c_scale = max(d_mink, 0.5)
    yw = yw / c_scale
    Mw_2d = Mw_2d / c_scale

    def phi_only(w):
        quad = Dw_2d @ (w * w)
        if R > 0:
            Vwu = (Vw_2d @ w).reshape(JK, R)
            quad = quad + np.sum(Vwu * Vwu, axis=1)
        return 2.0 * (Mw_2d @ w) + quad

    def phi_and_G(w):
        Sig_w = Dw_2d * w[None, :]
        if R > 0:
            Vwu = (Vw_2d @ w).reshape(JK, R)
            Sig_w = Sig_w + np.sum(Vwu[:, :, None] * Vw_3d, axis=1)
            quad = Dw_2d @ (w * w) + np.sum(Vwu * Vwu, axis=1)
        else:
            quad = Dw_2d @ (w * w)
        return 2.0 * (Mw_2d @ w) + quad, 2.0 * (Mw_2d + Sig_w)

    def quad_step(dw):
        q = Dw_2d @ (dw * dw)
        if R > 0:
            Vdw = (Vw_2d @ dw).reshape(JK, R)
            q = q + np.sum(Vdw * Vdw, axis=1)
        return q

    w = np.zeros(d)
    mu = float(JK)
    t = float(Ka) / (mu * q_slices)
    best_gap = np.inf; best_Qd = 0.0; best_Qp = np.inf

    for outer in range(26):
        dec = np.inf
        for _nt in range(30):
            phi, G = phi_and_G(w)
            s = np.repeat(t, Ka) - phi
            inv_s = 1.0 / s
            inv_s2 = inv_s * inv_s
            B_val = mu * (float(np.dot(q_slices, t)) - 2.0 * float(np.dot(yw, w))) - float(np.sum(np.log(s)))
            gw = -2.0 * mu * yw + inv_s @ G
            inv_s_2d = inv_s.reshape(J, Ka)
            inv_s2_2d = inv_s2.reshape(J, Ka)
            gt = mu * q_slices - np.sum(inv_s_2d, axis=1)
            grad = np.empty(d + J); grad[:d] = gw; grad[d:] = gt

            S_inv = np.diag(inv_s @ Dw_2d)
            if R > 0:
                Va = Vw_2d * np.repeat(np.sqrt(inv_s), R)[:, None]
                S_inv += Va.T @ Va
            Gs = G * inv_s[:, None]
            H = np.zeros((d + J, d + J))
            H[:d, :d] = 2.0 * S_inv + Gs.T @ Gs
            H_wt = -np.sum(inv_s2_2d[:, :, None] * G.reshape(J, Ka, d), axis=1).T
            H[:d, d:] = H_wt; H[d:, :d] = H_wt.T
            H[d:, d:] = np.diag(np.sum(inv_s2_2d, axis=1))
            try:
                L = np.linalg.cholesky(H)
                step = -np.linalg.solve(L.T, np.linalg.solve(L, grad))
            except np.linalg.LinAlgError:
                H_reg = H + 1e-13 * np.diag(np.maximum(np.diag(H), 1.0))
                step = -np.linalg.lstsq(H_reg, grad, rcond=None)[0]
            dec = -float(np.dot(grad, step))
            if dec <= 1e-6:
                break
            dw = step[:d]; dt = step[d:]
            a_q = quad_step(dw); b_q = np.repeat(dt, Ka) - (G @ dw)
            disc = np.sqrt(np.maximum(b_q * b_q + 4.0 * a_q * s, 0.0))
            denom = -b_q + disc
            al_vec = np.where(denom > 1e-30, 2.0 * s / np.maximum(denom, 1e-30), np.inf)
            al_max = float(np.min(al_vec))
            lam = np.sqrt(max(dec, 0.0))
            al_sc = 1.0 / (1.0 + lam) if lam > 0.25 else 1.0
            al = min(al_sc, 0.95 * al_max)
            accepted = False
            for _ls in range(25):
                wn = w + al * dw; tn = t + al * dt
                sn = np.repeat(tn, Ka) - phi_only(wn)
                if np.all(sn > 0.0):
                    Bn = mu * (float(np.dot(q_slices, tn)) - 2.0 * float(np.dot(yw, wn))) - float(np.sum(np.log(sn)))
                    if Bn <= B_val - 1e-4 * al * dec + 1e-12 * max(1.0, abs(B_val)):
                        w, t = wn, tn; accepted = True; break
                al *= 0.5
            if not accepted:
                break

        phi = phi_only(w)
        phi_2d = phi.reshape(J, Ka)
        Qd = 2.0 * float(np.dot(yw, w)) - float(np.dot(q_slices, np.max(phi_2d, axis=1)))
        s_2d = t[:, None] - phi_2d
        p_raw = 1.0 / np.maximum(mu * s_2d, 1e-300)
        p_2d = p_raw / np.sum(p_raw, axis=1, keepdims=True)
        w_jk = (q_slices[:, None] * p_2d).ravel()
        S = np.diag(w_jk @ Dw_2d)
        if R > 0:
            Va = Vw_2d * np.repeat(np.sqrt(w_jk), R)[:, None]
            S += Va.T @ Va
        r = yw - w_jk @ Mw_2d
        try:
            Lp = np.linalg.cholesky(S)
            Qp = float(r @ np.linalg.solve(Lp.T, np.linalg.solve(Lp, r)))
        except np.linalg.LinAlgError:
            Qp = np.inf
        gap = Qp - Qd
        if Qd > 0.0 and gap < best_gap:
            best_gap, best_Qd, best_Qp = gap, Qd, Qp
        if best_gap <= tol * max(1e-6, best_Qd) and best_Qd > 0.0:
            break
        if outer >= 10 and gap > 5.0 * best_gap and best_gap < 1e-4 * max(1e-6, best_Qd):
            break
        if dec <= 1e-3:
            mu *= 8.0
        elif dec <= 1.0:
            mu *= 1.5

    Qd_f = (c_scale ** 2) * best_Qd
    gap_f = (c_scale ** 2) * best_gap
    return dict(val=np.sqrt(max(Qd_f, 0.0)), d_qs_cov=d_mink, rel_gap=gap_f / max(1.0, Qd_f))


def exact_critical_threshold(means_k, vars_k, z_alpha=5.0):
    """Exact worst-case null threshold tau_alpha = max_{p in Delta_K} (m(p) + z_alpha*sqrt(v(p))) via 1D convex dual."""
    v_pos = np.maximum(vars_k, 1e-30)
    def dual(log_eta):
        eta = np.exp(log_eta)
        return 0.5 * z_alpha / eta + float(np.max(means_k + 0.5 * z_alpha * eta * v_pos))
    res = minimize_scalar(dual, bounds=(-15.0, 15.0), method="bounded", options={"xatol": 1e-11})
    return float(res.fun), float(np.exp(res.x))


def pchip_rebin(target_edges, src_edges, src_cdf):
    y_c = np.clip(src_cdf, 0.0, 1.0)
    pchip = PchipInterpolator(src_edges, y_c, extrapolate=False)
    vals = pchip(target_edges)
    vals = np.where(target_edges <= src_edges[0], 0.0, np.where(target_edges >= src_edges[-1], 1.0, vals))
    return np.maximum(np.diff(np.clip(vals, 0.0, 1.0)), 0.0)


# ==============================================================================
# 4. Heteroscedastic & Common-Systematic Scenario Builder (with Cap Caching)
# ==============================================================================

def build_hetero_scenario(
    eng, E0_MeV, a0_true, T_fs, lam_um=0.8,
    sigma0_rel=0.02, R_over_w0=0.4, rd_over_w0=0.0,
    a_max_qc=60.0, extra_a_pts=(), dT_rel=0.05,
    delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5,
    delta_g_norm=0.05, delta_g_Escale=0.03,
    include_lcfa_unc=True,
    N_e_shot=1e8, det_eff_g=1e-3, N_eff_e=1e4,
    n_e_bins=30, n_g_bins=20,
    e_min_frac=0.10, g_max_frac=0.85,
    K_a=220, n_phi_qc=80,
):
    """Build 3D QS observables & full per-vertex QC mean + stat/rand/common covariance tensors."""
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
    de_frac = (e_edges[1] - e_edges[0]) / (e_edges[-1] - e_edges[0])
    e_floor = 1e-4 * de_frac
    dz_edges = Ce_sys * ((e_edges * M_E_MEV) ** 2) / M_E_MEV if Ce_sys > 0 else None

    if R_over_w0 <= 1e-6:
        a_pts = np.array([a0_true]); w_pts = np.array([1.0])
    else:
        beta = 1.0 / (2.0 * R_over_w0 ** 2)
        lam = (rd_over_w0 ** 2) / (2.0 * R_over_w0 ** 2)
        x_lo = max(0.0, np.sqrt(lam) - 4.5); x_hi = np.sqrt(lam) + 4.5
        qx, qw = np.polynomial.legendre.leggauss(12)
        x_pts = 0.5 * (x_hi - x_lo) * qx + 0.5 * (x_hi + x_lo)
        dx_w = 0.5 * (x_hi - x_lo) * qw
        w_pts = 2.0 * x_pts * np.exp(-(x_pts - np.sqrt(lam)) ** 2) * i0e(2.0 * x_pts * np.sqrt(lam)) * dx_w
        w_pts /= np.sum(w_pts)
        a_pts = a0_true * np.exp(-(x_pts ** 2) / beta)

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
    y_qs = np.concatenate([e_qs, g_qs_o])

    d_stat_qs = np.concatenate([np.maximum(e_qs, e_floor) / N_eff_e, np.maximum(g_qs_o, 1e-15) / (N_e_shot * det_eff_g)])
    V_rand_qs = []
    col_idx = 1
    if has_mu:
        V_rand_qs.append(0.5 * np.concatenate([E_qs_all[col_idx] - E_qs_all[col_idx + 1], G_qs_acc[col_idx, g_obs] - G_qs_acc[col_idx + 1, g_obs]]))
        col_idx += 2
    if has_sig:
        V_rand_qs.append(0.5 * np.concatenate([E_qs_all[col_idx] - E_qs_all[col_idx + 1], G_qs_acc[col_idx, g_obs] - G_qs_acc[col_idx + 1, g_obs]]))
        col_idx += 2
    V_com_qs = []
    if Ce_sys > 0:
        cdf_e = np.concatenate([[0.0], np.cumsum(F_qs_acc[:, 0])])
        V_com_qs.append(np.concatenate([0.5 * (pchip_rebin(e_edges + dz_edges, g_edges_b, cdf_e) - pchip_rebin(e_edges - dz_edges, g_edges_b, cdf_e)), np.zeros(ng_o)]))
    if delta_g_norm > 0 and ng_o > 0:
        V_com_qs.append(np.concatenate([np.zeros(n_e_bins), delta_g_norm * g_qs_o]))
    if delta_g_Escale > 0 and ng_o > 0:
        cdf_g = np.concatenate([[0.0], np.cumsum(g_qs)])
        V_com_qs.append(np.concatenate([np.zeros(n_e_bins), 0.5 * (np.diff(np.interp(omega_edges * (1.0 + delta_g_Escale), omega_edges, cdf_g)) - np.diff(np.interp(omega_edges * (1.0 - delta_g_Escale), omega_edges, cdf_g)))[g_obs]]))
    hw_m = hbar_omega_MeV(lam_um) / M_E_MEV
    s_o = np.clip(om_mids_o / g0, 1e-3, 0.99)
    if include_lcfa_unc:
        chi0 = 2.0 * hw_m * a0_true * g0
        rel_lcfa_g = np.minimum(0.21 * ((chi0 / max(a0_true ** 3, 1.0)) * (1.0 - s_o) / s_o) ** (2.0 / 3.0), 0.5)
        rel_lcfa_e = 0.02 * (E0_MeV / 2000.0) ** 0.23 * (a0_true / 10.0) ** (-1.33)
        V_com_qs.append(np.concatenate([rel_lcfa_e * e_qs, rel_lcfa_g * g_qs_o]))

    # Dense QC amplitude grid including exact requested boundary points
    T_vals = [T_fs] if dT_rel <= 0 else [T_fs * (1.0 - dT_rel), T_fs, T_fs * (1.0 + dT_rel)]
    a_base = np.concatenate([[0.0], np.geomspace(0.2, a_max_qc, K_a - 1)])
    if extra_a_pts:
        a_qc_grid = np.unique(np.concatenate([a_base, [x for x in extra_a_pts if 0.0 <= x <= a_max_qc]]))
    else:
        a_qc_grid = a_base
    Ka_eff = len(a_qc_grid)

    sig_g = max(sigma0_rel, 1e-4) * g0
    z_nodes = np.linspace(-5.5, 5.5, 29)
    g0_nodes = g0 + sig_g * z_nodes

    def g0_weights(mu_g, s_g):
        w = np.exp(-0.5 * ((g0_nodes - mu_g) / s_g) ** 2)
        w[0] *= 0.5; w[-1] *= 0.5
        return w / np.sum(w)

    w0_base = g0_weights(g0, sig_g)
    w0_mu_p = g0_weights(g0 + delta_mu0_rel * g0, sig_g) if has_mu else None
    w0_mu_m = g0_weights(g0 - delta_mu0_rel * g0, sig_g) if has_mu else None
    w0_sg_p = g0_weights(g0, sig_g * (1.0 + delta_sig0_rel)) if has_sig else None
    w0_sg_m = g0_weights(g0, max(sig_g * (1.0 - delta_sig0_rel), 1e-4 * g0)) if has_sig else None

    M_list, D_stat_list, V_rand_list, V_com_list, a_all_list, T_all_list = [], [], [], [], [], []
    e_init_0 = np.diff(gauss_cdf(e_edges, g0, sig_g))
    for Tv in T_vals:
        gf_nd, Nb_nd = eng.solve_qc_batch(g0_nodes[:, None], a_qc_grid[None, :], T_fs=Tv, lam_um=lam_um, n_phi=n_phi_qc, omega_edges=omega_edges)
        for k in range(Ka_eff):
            ak = a_qc_grid[k]
            gfk = gf_nd[:, k]
            def e_bins_for(edges, mu_g, s_g):
                g_at_e = np.interp(edges, gfk, g0_nodes, left=g0_nodes[0] - 10 * sig_g, right=g0_nodes[-1] + 10 * sig_g)
                return np.diff(gauss_cdf(g_at_e, mu_g, s_g))

            ek = e_bins_for(e_edges, g0, sig_g)
            gk_full = w0_base @ Nb_nd[:, k, :]
            gk_o = gk_full[g_obs]
            M_list.append(np.concatenate([ek, gk_o]))
            D_stat_list.append(np.concatenate([np.maximum(ek, e_floor) / N_eff_e, np.maximum(gk_o, 1e-15) / (N_e_shot * det_eff_g)]))
            a_all_list.append(ak)
            T_all_list.append(Tv)

            vr = []
            if has_mu:
                dmu = delta_mu0_rel * g0
                ep = e_bins_for(e_edges, g0 + dmu, sig_g); em = e_bins_for(e_edges, g0 - dmu, sig_g)
                gp = (w0_mu_p @ Nb_nd[:, k, :])[g_obs]; gm = (w0_mu_m @ Nb_nd[:, k, :])[g_obs]
                vr.append(0.5 * np.concatenate([ep - em, gp - gm]))
            if has_sig:
                sp = sig_g * (1.0 + delta_sig0_rel); sm = max(sig_g * (1.0 - delta_sig0_rel), 1e-4 * g0)
                ep = e_bins_for(e_edges, g0, sp); em = e_bins_for(e_edges, g0, sm)
                gp = (w0_sg_p @ Nb_nd[:, k, :])[g_obs]; gm = (w0_sg_m @ Nb_nd[:, k, :])[g_obs]
                vr.append(0.5 * np.concatenate([ep - em, gp - gm]))
            V_rand_list.append(vr)

            vc = []
            if Ce_sys > 0:
                ep = e_bins_for(e_edges + dz_edges, g0, sig_g); em = e_bins_for(e_edges - dz_edges, g0, sig_g)
                vc.append(np.concatenate([0.5 * (ep - em), np.zeros(ng_o)]))
            if delta_g_norm > 0 and ng_o > 0:
                vc.append(np.concatenate([np.zeros(n_e_bins), delta_g_norm * gk_o]))
            if delta_g_Escale > 0 and ng_o > 0:
                cdf_gk = np.concatenate([[0.0], np.cumsum(gk_full)])
                vc.append(np.concatenate([np.zeros(n_e_bins), 0.5 * (np.diff(np.interp(omega_edges * (1.0 + delta_g_Escale), omega_edges, cdf_gk)) - np.diff(np.interp(omega_edges * (1.0 - delta_g_Escale), omega_edges, cdf_gk)))[g_obs]]))
            if include_lcfa_unc:
                if ak <= 1e-6:
                    vc.append(np.zeros(dim))
                else:
                    a_eff_l = max(ak, 2.0)
                    chi_k = 2.0 * hw_m * a_eff_l * g0
                    rel_lg = np.minimum(0.21 * ((chi_k / (a_eff_l ** 3)) * (1.0 - s_o) / s_o) ** (2.0 / 3.0), 0.5)
                    frac_scat = min(1.0, float(np.sum(np.abs(ek - e_init_0))) / max(float(np.sum(np.abs(e_qs - e_init_0))), 1e-6))
                    rel_le = min(0.02 * (E0_MeV / 2000.0) ** 0.23 * (a_eff_l / 10.0) ** (-1.33) * frac_scat, 0.25)
                    vc.append(np.concatenate([rel_le * ek, rel_lg * gk_o]))
            V_com_list.append(vc)

    return dict(
        y_qs=y_qs, d_stat_qs=d_stat_qs,
        V_rand_qs=np.array(V_rand_qs) if V_rand_qs else np.zeros((0, dim)),
        V_com_qs=np.array(V_com_qs) if V_com_qs else np.zeros((0, dim)),
        M_qc=np.array(M_list), D_stat_qc=np.array(D_stat_list),
        V_rand_qc=np.array(V_rand_list) if len(V_rand_list[0]) > 0 else np.zeros((len(M_list), 0, dim)),
        V_com_qc=np.array(V_com_list) if len(V_com_list[0]) > 0 else np.zeros((len(M_list), 0, dim)),
        a_all=np.array(a_all_list), T_all=np.array(T_all_list),
        ne=n_e_bins, ng=ng_o, e_edges=e_edges, omega_edges=omega_edges, g_obs=g_obs,
        g0_nodes=g0_nodes, w0_base=w0_base,
    )


def slice_scenario_cap(sc, a_max):
    """Exact lossless slice of a cached scenario to a <= a_max."""
    m = sc["a_all"] <= a_max + 1e-9
    out = dict(sc)
    for k in ("M_qc", "D_stat_qc", "V_rand_qc", "V_com_qc", "a_all", "T_all"):
        out[k] = sc[k][m]
    return out


def slice_scenario_gmax(sc, g0, g_max_frac):
    """Truncate a fixed gamma-spectrometer scenario to observed bins with upper edge <= g_max_frac * g0 (exact DPI nested subsets)."""
    ne = sc["ne"]
    om_mids = np.sqrt(sc["omega_edges"][:-1] * sc["omega_edges"][1:])[sc["g_obs"]]
    keep_g = om_mids <= g_max_frac * g0 + 1e-9
    idx = np.concatenate([np.arange(ne), ne + np.where(keep_g)[0]])
    out = dict(sc)
    out["y_qs"] = sc["y_qs"][idx]
    out["d_stat_qs"] = sc["d_stat_qs"][idx]
    out["V_rand_qs"] = sc["V_rand_qs"][:, idx]
    out["V_com_qs"] = sc["V_com_qs"][:, idx]
    out["M_qc"] = sc["M_qc"][:, idx]
    out["D_stat_qc"] = sc["D_stat_qc"][:, idx]
    out["V_rand_qc"] = sc["V_rand_qc"][:, :, idx]
    out["V_com_qc"] = sc["V_com_qc"][:, :, idx]
    out["ng"] = int(np.sum(keep_g))
    return out


def legacy_qs_tiers(sc):
    """Compute legacy single-shot QS-covariance Mahalanobis distances T1(e-), T3b(g), T3(e+g)."""
    V_all_qs = np.concatenate([sc["V_rand_qs"], sc["V_com_qs"]], axis=0)
    S_qs = np.diag(sc["d_stat_qs"]) + (V_all_qs.T @ V_all_qs if len(V_all_qs) > 0 else 0.0)
    ne = sc["ne"]
    Le = np.linalg.cholesky(S_qs[:ne, :ne])
    Lg = np.linalg.cholesky(S_qs[ne:, ne:])
    Lj = np.linalg.cholesky(S_qs)
    de, _, ke = wolfe_mnp_simplex(np.linalg.solve(Le, sc["M_qc"][:, :ne].T).T, np.linalg.solve(Le, sc["y_qs"][:ne]))
    dg, _, kg = wolfe_mnp_simplex(np.linalg.solve(Lg, sc["M_qc"][:, ne:].T).T, np.linalg.solve(Lg, sc["y_qs"][ne:]))
    dj, pj, kj = wolfe_mnp_simplex(np.linalg.solve(Lj, sc["M_qc"].T).T, np.linalg.solve(Lj, sc["y_qs"]))
    return de, dg, dj, pj, S_qs, max(ke, kg, kj)


def find_N5_bracket(sc, all_sys_common=False, N_cap=2000):
    """Exponential-bracket + binary search for exact minimum N achieving Z*(N) >= 5.0."""
    r1 = solve_ipm_sc(sc["y_qs"], sc["d_stat_qs"], sc["V_rand_qs"], sc["V_com_qs"],
                      sc["M_qc"], sc["D_stat_qc"], sc["V_rand_qc"], sc["V_com_qc"], 1, all_sys_common)
    rc = solve_ipm_sc(sc["y_qs"], sc["d_stat_qs"], sc["V_rand_qs"], sc["V_com_qs"],
                      sc["M_qc"], sc["D_stat_qc"], sc["V_rand_qc"], sc["V_com_qc"], N_cap, all_sys_common)
    if r1["val"] >= 5.0:
        return 1, r1, rc
    if rc["val"] < 5.0:
        return -1, r1, rc
    lo, hi = 1, 2
    while hi < N_cap:
        rh = solve_ipm_sc(sc["y_qs"], sc["d_stat_qs"], sc["V_rand_qs"], sc["V_com_qs"],
                          sc["M_qc"], sc["D_stat_qc"], sc["V_rand_qc"], sc["V_com_qc"], hi, all_sys_common, tol=1e-5)
        if rh["val"] >= 5.0:
            break
        lo = hi
        hi = min(hi * 2, N_cap)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        rm = solve_ipm_sc(sc["y_qs"], sc["d_stat_qs"], sc["V_rand_qs"], sc["V_com_qs"],
                          sc["M_qc"], sc["D_stat_qc"], sc["V_rand_qc"], sc["V_com_qc"], mid, all_sys_common, tol=1e-5)
        if rm["val"] >= 5.0:
            hi = mid
        else:
            lo = mid
    return hi, r1, rc


def eval_90pct_power(sc, N_shots, all_sys_common=False, z_alpha=5.0, z_beta=1.2815515655446004):
    best_pow, best_tau, best_r = 0.0, 0.0, None
    for th in (0.75, 0.82):
        r = solve_ipm_sc(sc["y_qs"], sc["d_stat_qs"], sc["V_rand_qs"], sc["V_com_qs"],
                         sc["M_qc"], sc["D_stat_qc"], sc["V_rand_qc"], sc["V_com_qc"],
                         N_shots, all_sys_common, z_alpha=z_alpha, z_beta=z_beta, theta=th, tol=1e-5)
        tau5, _ = exact_critical_threshold(r["means_k"], r["vars_env_k"], z_alpha=z_alpha)
        z_pow = (r["tau_med"] - tau5) / np.sqrt(max(r["var_qs"], 1e-30))
        pw = float(0.5 * erfc(-z_pow / np.sqrt(2.0)))
        if pw > best_pow:
            best_pow, best_tau, best_r = pw, tau5, r
    return best_pow, best_tau, best_r


def find_N5_90_bracket(sc, all_sys_common=False, N_lo_hint=1, N_cap=2000):
    if N_lo_hint < 0:
        return -1
    p_lo, _, _ = eval_90pct_power(sc, N_lo_hint, all_sys_common)
    if p_lo >= 0.90:
        return N_lo_hint
    lo, hi = N_lo_hint, min(max(2 * N_lo_hint, 2), N_cap)
    while hi < N_cap:
        ph, _, _ = eval_90pct_power(sc, hi, all_sys_common)
        if ph >= 0.90:
            break
        lo = hi
        hi = min(hi * 2, N_cap)
    else:
        ph, _, _ = eval_90pct_power(sc, N_cap, all_sys_common)
        if ph < 0.90:
            return -1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        pm, _, _ = eval_90pct_power(sc, mid, all_sys_common)
        if pm >= 0.90:
            hi = mid
        else:
            lo = mid
    return hi


# Top-level picklable workers for ProcessPoolExecutor
def _build_sc_task(args):
    eng, kw = args
    return build_hetero_scenario(eng, **kw)


def _eval_bin_ref_task(args):
    eng, ne, ng = args
    sc_b = build_hetero_scenario(eng, 1000., 15., 30., sigma0_rel=0.02, R_over_w0=0.3, a_max_qc=60., n_e_bins=ne, n_g_bins=ng)
    de_b, dg_b, dj_b, _, _, kkt_b = legacy_qs_tiers(sc_b)
    r_b = solve_ipm_sc(sc_b["y_qs"], sc_b["d_stat_qs"], sc_b["V_rand_qs"], sc_b["V_com_qs"],
                       sc_b["M_qc"], sc_b["D_stat_qc"], sc_b["V_rand_qc"], sc_b["V_com_qc"], 1, False)
    return dict(ne=ne, ng=ng, de=de_b, dj=dj_b, kkt=kkt_b, Z1=r_b["val"], gap=r_b["rel_gap"])


def _eval_facility_row_task(args):
    lbl, sc = args
    de, dg, dj, _, _, kkt = legacy_qs_tiers(sc)
    n5_I, r1, rc_I = find_N5_bracket(sc, False, N_cap=2000)
    r10 = solve_ipm_sc(sc["y_qs"], sc["d_stat_qs"], sc["V_rand_qs"], sc["V_com_qs"],
                       sc["M_qc"], sc["D_stat_qc"], sc["V_rand_qc"], sc["V_com_qc"], 10, False)
    n5_II, _, rc_II = find_N5_bracket(sc, True, N_cap=2000)
    n90_I = find_N5_90_bracket(sc, False, N_lo_hint=n5_I, N_cap=2000)
    return dict(
        lbl=lbl, de=de, dg=dg, dj=dj, kkt=kkt,
        Z1=r1["val"], Z10=r10["val"], Z2k_I=rc_I["val"], N5_I=n5_I, N90_I=n90_I,
        Z2k_II=rc_II["val"], N5_II=n5_II,
        max_gap=max(r1["rel_gap"], r10["rel_gap"], rc_I["rel_gap"], rc_II["rel_gap"]),
        min_vtx_Z=r1["min_vtx_Z_env"],
    )


def _eval_sweep_row_task(args):
    """Lightweight Model-I sweep evaluator (skips unused Model-II and 90%-power searches)."""
    lbl, sc, need_z10 = args
    de, _, dj, _, _, _ = legacy_qs_tiers(sc)
    n5_I, r1, rc_I = find_N5_bracket(sc, False, N_cap=2000)
    if need_z10:
        r10 = solve_ipm_sc(sc["y_qs"], sc["d_stat_qs"], sc["V_rand_qs"], sc["V_com_qs"],
                           sc["M_qc"], sc["D_stat_qc"], sc["V_rand_qc"], sc["V_com_qc"], 10, False)
        z10, g10 = r10["val"], r10["rel_gap"]
    else:
        z10, g10 = 0.0, 0.0
    return dict(lbl=lbl, de=de, dj=dj, Z1=r1["val"], Z10=z10, Z2k_I=rc_I["val"], N5_I=n5_I,
                max_gap=max(r1["rel_gap"], g10, rc_I["rel_gap"]))


def _eval_build_and_sweep_task(args):
    lbl, eng, kw, need_z10 = args
    sc = build_hetero_scenario(eng, **kw)
    return _eval_sweep_row_task((lbl, sc, need_z10))


def _eval_sweepD_pair_task(args):
    s0, eng = args
    scD_base = build_hetero_scenario(eng, 1000., 15., 30., sigma0_rel=s0, R_over_w0=0.3, a_max_qc=60.,
                                     extra_a_pts=(16.5, 60.0), delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5, K_a=180)
    rcal = _eval_sweep_row_task((f"s0={s0*100:4.1f}% (cal10%)", slice_scenario_cap(scD_base, 16.5), False))
    r60 = _eval_sweep_row_task((f"s0={s0*100:4.1f}% (a<=60)", scD_base, False))
    return rcal, r60


def _eval_sys_scale_task(args):
    lbl, sc0, s_com = args
    sc_s = dict(sc0)
    sc_s["V_com_qs"] = s_com * sc0["V_com_qs"]
    sc_s["V_com_qc"] = s_com * sc0["V_com_qc"]
    n5_I, r1, rc_I = find_N5_bracket(sc_s, False, N_cap=2000)
    return dict(lbl=lbl, s_com=s_com, Z1=r1["val"], Z2k=rc_I["val"], N5_I=n5_I, gap=rc_I["rel_gap"])


def _eval_chirp_case_task(args):
    lbl, E0, a0, T, s0, Rw, amax, eng_state = args
    eng = eng_state
    g0 = E0 / M_E_MEV; M = 140
    gg = np.linspace(0.02 * g0, g0 * (1.0 + 4.5 * s0), M); dg = gg[1] - gg[0]
    geb = np.concatenate([[gg[0] - 0.5 * dg], 0.5 * (gg[:-1] + gg[1:]), [gg[-1] + 0.5 * dg]])
    fi = np.diff(gauss_cdf(geb, g0, s0 * g0)); fi /= fi.sum()
    ne, ng = 25, 20
    ee = np.linspace(0.10 * g0, g0 * (1.0 + 3.0 * s0), ne + 1)
    oe = np.geomspace(0.03 * g0, 0.85 * g0, ng + 1)
    beta = 1.0 / (2.0 * Rw ** 2); qx, qw = np.polynomial.legendre.leggauss(9)
    xp = 4.5 * 0.5 * (qx + 1.0); wp = 2.0 * xp * np.exp(-xp ** 2) * 4.5 * 0.5 * qw; wp /= wp.sum()
    ap = a0 * np.exp(-(xp ** 2) / beta)
    Fq = np.zeros(M); gq = np.zeros(ng)
    for ak, wk in zip(ap, wp):
        fk, Nbk = eng.solve_qs_boltzmann_multi(gg, fi[:, None], ak, T_fs=T, n_phi=44, omega_edges=oe)
        Fq += wk * fk[:, 0]; gq += wk * Nbk[0]
    eq = pchip_rebin(ee, geb, np.concatenate([[0.0], np.cumsum(Fq)]))
    go = (gq * 1e5) >= 1.0; gqo = gq[go]; ngo = len(gqo); dim = ne + ngo
    def_ = (ee[1] - ee[0]) / (ee[-1] - ee[0]); e_fl = 1e-4 * def_
    y_qs = np.concatenate([eq, gqo])
    d_stat_qs = np.concatenate([np.maximum(eq, e_fl) / 1e4, np.maximum(gqo, 1e-15) / 1e5])
    cg = np.concatenate([[0.0], np.cumsum(gq)])
    v1_q = np.concatenate([np.zeros(ne), 0.05 * gqo])
    v2_q = np.concatenate([np.zeros(ne), 0.5 * (np.diff(np.interp(oe * 1.03, oe, cg)) - np.diff(np.interp(oe * 0.97, oe, cg)))[go]])
    V_com_qs = np.vstack([v1_q, v2_q])

    J = 11; ze = np.linspace(-3.3, 3.3, J + 1)
    qsl = np.diff(gauss_cdf(ze, 0.0, 1.0)); qsl /= qsl.sum()
    Ka = 140; aqc = np.concatenate([[0.0], np.geomspace(0.2, amax, Ka - 1)])
    zs = np.linspace(-3.3, 3.3, 3 * J + 1); gs = g0 * (1.0 + s0 * zs)
    gfs, Nbs = eng.solve_qc_batch(gs[:, None], aqc[None, :], T_fs=T, n_phi=50, omega_edges=oe)
    M_sl = np.zeros((J, Ka, dim)); D_sl = np.zeros((J, Ka, dim)); V_sl = np.zeros((J, Ka, 2, dim))
    for j in range(J):
        glo, ghi = g0 * (1.0 + s0 * ze[j]), g0 * (1.0 + s0 * ze[j + 1])
        sl = slice(3 * j, 3 * j + 4); gn = gs[sl]
        wt = np.array([0.5, 1.0, 1.0, 0.5]) * np.exp(-0.5 * ((gn - g0) / (s0 * g0)) ** 2); wt /= wt.sum()
        clo, chi = gauss_cdf(glo, g0, s0 * g0), gauss_cdf(ghi, g0, s0 * g0)
        for k in range(Ka):
            ge = np.clip(np.interp(ee, gfs[sl, k], gn, left=glo - 1.0, right=ghi + 1.0), glo, ghi)
            ejk = np.diff(gauss_cdf(ge, g0, s0 * g0)) / (chi - clo)
            gjk_full = np.tensordot(wt, Nbs[sl, k, :], axes=(0, 0))
            gjk = gjk_full[go]
            M_sl[j, k] = np.concatenate([ejk, gjk])
            D_sl[j, k] = np.concatenate([np.maximum(ejk, e_fl) / 1e4, np.maximum(gjk, 1e-15) / 1e5])
            cg_jk = np.concatenate([[0.0], np.cumsum(gjk_full)])
            V_sl[j, k, 0, ne:] = 0.05 * gjk
            V_sl[j, k, 1, ne:] = 0.5 * (np.diff(np.interp(oe * 1.03, oe, cg_jk)) - np.diff(np.interp(oe * 0.97, oe, cg_jk)))[go]

    r1 = solve_chirp_ipm(y_qs, d_stat_qs, V_com_qs, M_sl, D_sl, V_sl, qsl, N_shots=1)
    r10 = solve_chirp_ipm(y_qs, d_stat_qs, V_com_qs, M_sl, D_sl, V_sl, qsl, N_shots=10)
    r500 = solve_chirp_ipm(y_qs, d_stat_qs, V_com_qs, M_sl, D_sl, V_sl, qsl, N_shots=500)
    return dict(lbl=lbl, leg=r1["d_qs_cov"], Z1=r1["val"], Z10=r10["val"], Z500=r500["val"], gap=r1["rel_gap"])


def _eval_7b_mc_batch(args):
    seed, g0_1, omega_edges, e_edges, g_obs, mc_tables, w_tr, c_tr = args
    rng_b = np.random.default_rng(seed)
    N_b = 75000
    g_i = rng_b.normal(g0_1, 0.02 * g0_1, size=N_b)
    a_i = 15.0 * np.exp(-rng_b.exponential(scale=2.0 * 0.3 ** 2, size=N_b))
    g_f, g_cnt = run_carrier_poisson_mc(g_i, a_i, 30.0, 0.8, omega_edges, mc_tables, rng_b, n_steps=1600)
    e_b = np.histogram(g_f, bins=e_edges)[0] / float(N_b)
    return float(np.dot(w_tr, np.concatenate([e_b, g_cnt[g_obs]])) - c_tr)


def _eval_7b_qc_vtx(args):
    ak, wk, g0_1, g0_nd, e_edges, om_e_tr, g_obs, tau_1, hw_m, p_pref, chi_g, g_inst = args
    nb_tr = len(om_e_tr) - 1
    qx3, qw3 = np.polynomial.legendre.leggauss(3); qx01 = 0.5 * (qx3 + 1.0); qw01 = 0.5 * qw3
    dw_tr = np.diff(om_e_tr); wf_tr = (om_e_tr[:-1, None] + dw_tr[:, None] * qx01[None, :]).ravel()
    # 9 Gauss-Hermite nodes for smooth photon quadrature (exact & 3x faster than 29 nodes!)
    gh_x, gh_w = np.polynomial.hermite.hermgauss(9)
    gh = g0_1 * (1.0 + 0.02 * np.sqrt(2.0) * gh_x)
    w_gh = gh_w / np.sqrt(np.pi)
    gc = g0_nd.copy()
    Nb_h = np.zeros((len(gh), nb_tr))
    n_st_qc = 2000; phi_m_tr = 2.5 * tau_1; dphi_tr = 2.0 * phi_m_tr / n_st_qc
    pref_r = ALPHA / (2.0 * np.sqrt(3.0) * np.pi * hw_m)
    for st in range(n_st_qc):
        p0 = -phi_m_tr + st * dphi_tr; pm = p0 + 0.5 * dphi_tr
        a0i = np.abs(np.sin(p0)) * np.exp(-2.0 * np.log(2.0) * (p0 / tau_1) ** 2)
        ami = np.abs(np.sin(pm)) * np.exp(-2.0 * np.log(2.0) * (pm / tau_1) ** 2)
        if a0i < 1e-5 and ami < 1e-5:
            continue
        def rhs_i(ai, gv):
            ch = 2.0 * hw_m * ak * ai * gv
            return -p_pref * (ch ** 2) * np.interp(ch, chi_g, g_inst)
        gcm = np.maximum(gc + 0.5 * dphi_tr * rhs_i(a0i, gc), 1.0)
        gc = np.maximum(gc + dphi_tr * rhs_i(ami, gcm), 1.0)
        ghm = np.maximum(gh + 0.5 * dphi_tr * rhs_i(a0i, gh), 1.0)
        gh = np.maximum(gh + dphi_tr * rhs_i(ami, ghm), 1.0)
        chim = 2.0 * hw_m * ak * ami * ghm
        Fi = lcfa_F_instant(chim[:, None], wf_tr[None, :] / ghm[:, None]).reshape(len(gh), nb_tr, 3)
        Nb_h += dphi_tr * (pref_r / ghm[:, None] ** 2) * dw_tr[None, :] * np.sum(Fi * qw01[None, None, :], axis=2)
    g_at_e = np.interp(e_edges, gc, g0_nd, left=g0_nd[0] - 0.2 * g0_1, right=g0_nd[-1] + 0.2 * g0_1)
    return wk * np.diff(gauss_cdf(g_at_e, g0_1, 0.02 * g0_1)), wk * np.tensordot(w_gh, Nb_h[:, g_obs], axes=(0, 0))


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


# ==============================================================================
# 5. Main Verification Suite
# ==============================================================================

def main():
    t_start = time.time()
    n_workers = min(12, os.cpu_count() or 1)
    print("=" * 106)
    print("PC-000760 (REVISED) COMPLETE QUANTITATIVE VERIFICATION SUITE")
    print("=" * 106)
    eng = LCFAEngine()

    # --------------------------------------------------------------------------
    # [1/7] Exact LCFA Gaunt Moments, 1D Factorization & Boltzmann vs Carrier MC
    # --------------------------------------------------------------------------
    print("\n[1/7] Exact LCFA Gaunt Moments, 1D Factorization & Boltzmann vs Carrier-Resolved MC")
    chi_chk = np.array([0.05, 0.15, 0.30, 0.50, 1.00])
    g1_ex = exact_moment_tilde(1, chi_chk)
    g2_ex = exact_moment_tilde(2, chi_chk)
    g1_fit = (1.0 + 4.8 * (1.0 + chi_chk) * np.log(1.0 + 1.7 * chi_chk) + 2.44 * chi_chk ** 2) ** (-2.0 / 3.0)
    s_u = np.linspace(0.0, 1.0, 1201)
    s_chk = 0.5 * (1.0 - np.cos(np.pi * s_u))
    s_chk[0] = 1e-8; s_chk[-1] = 1.0 - 1e-8
    sm_chk = 0.5 * (s_chk[:-1] + s_chk[1:]); ds_chk = np.diff(s_chk)
    for c, g1, g1f, g2 in zip(chi_chk, g1_ex, g1_fit, g2_ex):
        Fc = lcfa_F_instant(c, sm_chk)
        g1_quad = float(np.sum(sm_chk * Fc * ds_chk)) / ((2.0 * np.pi / np.sqrt(3.0)) * c ** 2)
        g2_quad = float(np.sum((sm_chk ** 2) * Fc * ds_chk)) / ((55.0 * np.pi / 24.0) * c ** 3)
        print(f"  chi={c:4.2f}: g(chi)={g1:.6f} (quad {g1_quad:.6f}, fit {g1f:.6f}) | g2(chi)={g2:.6f} (quad {g2_quad:.6f})")
        assert abs(g1 / g1_quad - 1.0) < 5e-4
        assert abs(g2 / g2_quad - 1.0) < 5e-4
        assert abs(g1 / g1f - 1.0) < 0.025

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

    E0_1 = 1000.0; g0_1 = E0_1 / M_E_MEV; a0_1 = 15.0; T_1 = 30.0
    g_grid_1 = np.linspace(0.02 * g0_1, g0_1, 180)
    f_in_1 = np.zeros(180); f_in_1[-1] = 1.0
    om_check = np.array([10., 100., 300., 400., 500., 600., 990.]) / M_E_MEV
    F_b1, Nb_b1 = eng.solve_qs_boltzmann_multi(g_grid_1, f_in_1[:, None], a0_1, T_fs=T_1, n_phi=60, omega_edges=om_check)
    fb1 = F_b1[:, 0]; Nb1 = Nb_b1[0]
    prob_err = abs(float(np.sum(fb1)) - 1.0)
    mean_b = float(np.sum(fb1 * g_grid_1) * M_E_MEV)
    std_b = float(np.sqrt(np.sum(fb1 * (g_grid_1 * M_E_MEV - mean_b) ** 2)))
    skew_b = float(np.sum(fb1 * (g_grid_1 * M_E_MEV - mean_b) ** 3) / std_b ** 3)

    mc_tables = build_mc_tables()
    rng_1 = np.random.default_rng(76001)
    N_mc1 = 80000
    g_mc1, Nb_mc1 = run_carrier_poisson_mc(np.full(N_mc1, g0_1), np.full(N_mc1, a0_1), T_1, 0.8, om_check, mc_tables, rng_1, n_steps=1400)
    E_mc1 = g_mc1 * M_E_MEV
    mean_m = float(np.mean(E_mc1)); std_m = float(np.std(E_mc1))
    skew_m = float(np.mean(((E_mc1 - mean_m) / std_m) ** 3))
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
    a_fine = np.concatenate([[0.0], np.geomspace(0.05, 80.0, 500)])
    gf_a, Nb_a = eng.solve_qc_batch(np.full_like(a_fine, g0_1), a_fine, T_fs=T_1, n_phi=80, omega_edges=om_check)
    assert np.all(np.diff(gf_a) < 0.0), "Phi_QC must be strictly decreasing in a!"
    dg_1 = g_grid_1[1] - g_grid_1[0]
    g_edges_1 = np.concatenate([[g_grid_1[0] - 0.5 * dg_1], 0.5 * (g_grid_1[:-1] + g_grid_1[1:]), [g_grid_1[-1] + 0.5 * dg_1]])
    cdf_qs_1 = np.concatenate([[0.0], np.cumsum(fb1)])
    cdf_at_gf = np.interp(gf_a, g_edges_1, cdf_qs_1)
    w_mimic = np.maximum(cdf_at_gf[:-1] - cdf_at_gf[1:], 0.0); w_mimic /= np.sum(w_mimic)
    a_mid_m = 0.5 * (a_fine[:-1] + a_fine[1:])
    gf_mid_m = 0.5 * (gf_a[:-1] + gf_a[1:])
    Nb_mid_m = 0.5 * (Nb_a[:-1] + Nb_a[1:])
    e_bins_m = np.linspace(0.20 * g0_1, g0_1, 26)
    e_qs_m = np.diff(np.interp(e_bins_m, g_edges_1, cdf_qs_1))
    cdf_qc_on_gf = np.concatenate([[0.0], np.cumsum(w_mimic[::-1])])
    e_qc_m = np.diff(np.interp(e_bins_m, gf_a[::-1], cdf_qc_on_gf))
    l1_e_mimic = float(np.sum(np.abs(e_qs_m - e_qc_m)))
    mean_qc_m = float(np.sum(w_mimic * gf_mid_m) * M_E_MEV)
    std_qc_m = float(np.sqrt(np.sum(w_mimic * (gf_mid_m * M_E_MEV - mean_qc_m) ** 2)))
    Nb_qc_m = w_mimic @ Nb_mid_m
    r_bulk = Nb1.sum() / Nb_qc_m.sum()
    r_300 = Nb1[2:].sum() / Nb_qc_m[2:].sum()
    r_400 = Nb1[3:].sum() / Nb_qc_m[3:].sum()
    r_500 = Nb1[4:].sum() / Nb_qc_m[4:].sum()
    r_600 = Nb1[5:].sum() / Nb_qc_m[5:].sum()
    a_med_m = float(np.interp(0.5, np.cumsum(w_mimic), a_mid_m))
    a_95_m = float(np.interp(0.95, np.cumsum(w_mimic), a_mid_m))
    print(f"  Exact pushforward p_QC*(a) (a<=80): median a={a_med_m:.2f}, 95th pct a={a_95_m:.2f} (true a0=15.0)")
    print(f"  Electron match: QS=({mean_b:.2f} +/- {std_b:.2f} MeV) vs QC[p*]=({mean_qc_m:.2f} +/- {std_qc_m:.2f} MeV), L1={l1_e_mimic:.2e}")
    print(f"  Photon ratios QS / QC[p*]: bulk(>10MeV)={r_bulk:.4f}x | >300MeV={r_300:.2f}x | >400MeV={r_400:.2f}x | >500MeV={r_500:.2f}x | >600MeV={r_600:.2f}x")
    assert l1_e_mimic < 1e-3 and abs(r_bulk - 1.0) < 0.02 and r_500 > 1.8 and r_600 > 3.0

    # Continuum bin-refinement invariance at fixed explicit cap a_max=60 (both legacy QS-cov and heteroscedastic Z*(1))
    print("  Continuum bin-refinement check (LWFA 1 GeV, a0=15, s0=2%, R/w0=0.3, cap a_max=60):")
    pool = concurrent.futures.ProcessPoolExecutor(max_workers=n_workers)
    bin_out = list(pool.map(_eval_bin_ref_task, [(eng, ne, ng) for ne, ng in [(15, 12), (25, 16), (30, 20), (50, 30)]]))
    z1_ref = []; de_ref = []
    for br in bin_out:
        z1_ref.append(br["Z1"]); de_ref.append(br["de"])
        print(f"    (n_e={br['ne']:2d}, n_g={br['ng']:2d}): T1(e-)={br['de']:.4f} | leg_T3(e+g)={br['dj']:.4f} | hetero_Z*(1)={br['Z1']:.4f} | PDg={br['gap']:.1e}")
        assert br["de"] < 0.005 and br["kkt"] < 1e-6 and br["gap"] < 1e-5
    conv_err = abs(z1_ref[-1] - z1_ref[-2]) / z1_ref[-1]
    print(f"  Monotonic DPI refinement: hetero Z*(1) (30,20)={z1_ref[-2]:.4f} -> (50,30)={z1_ref[-1]:.4f} (diff {conv_err*100:.2f}%, max T1(e-)={max(de_ref):.1e})")
    assert z1_ref[0] < z1_ref[1] < z1_ref[2] < z1_ref[3] and conv_err < 0.08

    # Calibrated straggling DPI bound (a_max = 16.5, s0 = 2%)
    s0_dpi = 0.02
    g_grid_dpi = np.linspace(0.02 * g0_1, g0_1 * (1.0 + 4.5 * s0_dpi), 180)
    dg_d = g_grid_dpi[1] - g_grid_dpi[0]
    ge_d = np.concatenate([[g_grid_dpi[0] - 0.5 * dg_d], 0.5 * (g_grid_dpi[:-1] + g_grid_dpi[1:]), [g_grid_dpi[-1] + 0.5 * dg_d]])
    fi_d = np.diff(gauss_cdf(ge_d, g0_1, s0_dpi * g0_1)); fi_d /= fi_d.sum()
    F_qs_d = eng.solve_qs_boltzmann_multi(g_grid_dpi, fi_d[:, None], a0_1, T_fs=T_1, n_phi=60)
    cdf_qs_d = np.concatenate([[0.0], np.cumsum(F_qs_d[:, 0])])
    g_c_dpi = float(eng.solve_qc_batch(g0_1 * (1.0 - 3.0 * s0_dpi), 16.5, T_fs=T_1, n_phi=80))
    W_s_dpi = float(np.interp(g_c_dpi, ge_d, cdf_qs_d))
    q_m_dpi = float(gauss_cdf(-3.0, 0.0, 1.0))
    d_kl_bin = W_s_dpi * np.log(W_s_dpi / q_m_dpi) + (1.0 - W_s_dpi) * np.log((1.0 - W_s_dpi) / (1.0 - q_m_dpi))
    print(f"  Calibrated straggling DPI bound (a_max=16.5, s0=2%, E_c={g_c_dpi*M_E_MEV:.1f} MeV): W_strag={W_s_dpi:.4f} vs q_max={q_m_dpi:.5f} -> d_KL >= {d_kl_bin:.4f} nats/e-")
    assert W_s_dpi > 20.0 * q_m_dpi and d_kl_bin > 0.05

    # --------------------------------------------------------------------------
    # [3/7] Theorem 2: Leading-Edge Cap chi_max(a) & Cap-Dependent 2D Concave Envelope
    # --------------------------------------------------------------------------
    print("\n[3/7] Theorem 2: Leading-Edge Radiative Cap chi_max(a) & Cap-Dependent 2D Envelope Y_QS / U_QC(a_max)")
    hw_m = hbar_omega_MeV(0.8) / M_E_MEV
    tau_1 = (2.0 * np.pi * C_UM_FS / 0.8) * T_1
    s_phi_1 = tau_1 / np.sqrt(4.0 * np.log(2.0))
    p_pref = ALPHA / (3.0 * hw_m)
    phis = np.linspace(-4.0 * tau_1, 4.0 * tau_1, 1201); dphi = phis[1] - phis[0]
    for a in [10.0, 20.0, 50.0, 100.0, 300.0, 1000.0]:
        R_c = 2.0 * ALPHA * (a ** 2) * g0_1 * hw_m
        C_cl = R_c * s_phi_1 / 3.0
        x_ex = brentq(lambda x: x * (1.0 + 0.5 * np.sqrt(np.pi) * C_cl * erfc(x)) - C_cl * np.exp(-x ** 2), 0.0, 10.0)
        chi_0 = 2.0 * hw_m * a * g0_1
        chi_cl_ex = chi_0 * np.exp(-0.5 * x_ex ** 2) / (1.0 + 0.5 * np.sqrt(np.pi) * C_cl * erfc(x_ex))
        g_cl = g0_1; g_qc = g0_1; cm_cl = 0.0; cm_qc = 0.0
        for p in phis[:-1]:
            f_e = np.exp(-2.0 * np.log(2.0) * (p / tau_1) ** 2)
            c_cl = 2.0 * hw_m * a * f_e * g_cl; c_qc = 2.0 * hw_m * a * f_e * g_qc
            cm_cl = max(cm_cl, c_cl); cm_qc = max(cm_qc, c_qc)
            f_m = np.exp(-2.0 * np.log(2.0) * ((p + 0.5 * dphi) / tau_1) ** 2)
            g_cl_m = max(g_cl - 0.5 * dphi * p_pref * 0.5 * c_cl ** 2, 1.0)
            g_cl = max(g_cl - dphi * p_pref * 0.5 * (2.0 * hw_m * a * f_m * g_cl_m) ** 2, 1.0)
            g_qc_m = max(g_qc - 0.5 * dphi * p_pref * eng.power_cyc(c_qc), 1.0)
            g_qc = max(g_qc - dphi * p_pref * eng.power_cyc(2.0 * hw_m * a * f_m * g_qc_m), 1.0)
        c_sc = chi_cl_ex
        for _ in range(25):
            g_eff = float(2.0 * eng.power_cyc(c_sc) / max(c_sc ** 2, 1e-12))
            C_q = C_cl * g_eff
            x_q = brentq(lambda x: x * (1.0 + 0.5 * np.sqrt(np.pi) * C_q * erfc(x)) - C_q * np.exp(-x ** 2), 0.0, 10.0)
            c_sc = chi_0 * np.exp(-0.5 * x_q ** 2) / (1.0 + 0.5 * np.sqrt(np.pi) * C_q * erfc(x_q))
        print(f"  a={a:6.1f} | chi0={chi_0:5.2f} | CL: ODE={cm_cl:.4f} vs Exact={chi_cl_ex:.4f} | QC: ODE={cm_qc:.4f} vs SC={c_sc:.4f} | boost={chi_0/cm_qc:5.2f}x")
        assert abs(cm_cl - chi_cl_ex) / chi_cl_ex < 5e-4
        assert abs(cm_qc - c_sc) / cm_qc < 0.09

    print("  Cap-Dependent 2D Concave Envelope Ratio Y_QS / U_QC(Delta E; a_max) [converged n_phi=240, extended chi_g<=1000]:")
    print(f"  {'Benchmark':31s} | {'chi0':>4s} | {'1.1a0':>6s} | {'1.5a0':>6s} | {'2.0a0':>6s} | {'3.0a0':>6s} | {'a<=100':>6s} | {'a<=300':>6s} | {'a<=1000':>7s} | {'a_crit':>7s}")
    print("  " + "-" * 102)
    t2_results = {}
    for lbl, E0, a0, T, sc in [
        ("LWFA 1 GeV (a0=15, s_c=0.45)", 1000., 15., 30., 0.45),
        ("LWFA 1 GeV (a0=25, s_c=0.50)", 1000., 25., 30., 0.50),
        ("LWFA 2 GeV (a0=15, s_c=0.55)", 2000., 15., 30., 0.55),
        ("E-320 10 GeV (a0=6, s_c=0.60)", 10000., 6., 45., 0.60),
        ("LUXE 16.5 GeV (a0=6, s_c=0.60)", 16500., 6., 30., 0.60),
    ]:
        g0 = E0 / M_E_MEV
        chi0 = 2.0 * hbar_omega_MeV(0.8) / M_E_MEV * a0 * g0
        om_sc = np.array([sc * g0, 0.999 * g0])
        gg = np.linspace(0.02 * g0, g0, 160); fi = np.zeros(160); fi[-1] = 1.0
        F_q, Nb_q = eng.solve_qs_boltzmann_multi(gg, fi[:, None], a0, T_fs=T, n_phi=60, omega_edges=om_sc)
        dE_qs = float((g0 - np.sum(F_q[:, 0] * gg)) / g0)
        Y_qs = float(Nb_q[0, 0])
        caps = [1.1 * a0, 1.5 * a0, 2.0 * a0, 3.0 * a0, 100.0, 300.0, 1000.0]
        a_scan = np.unique(np.concatenate([[0.0], np.geomspace(0.2, 1000.0, 320), caps]))
        gf_sc, Nb_sc = eng.solve_qc_batch(np.full_like(a_scan, g0), a_scan, T_fs=T, n_phi=240, omega_edges=om_sc)
        dE_qc = (g0 - gf_sc) / g0; Y_qc = Nb_sc[:, 0]
        rats = []
        for cap in caps:
            mc = a_scan <= cap + 1e-9
            U_c = upper_concave_hull_eval(dE_qc[mc], Y_qc[mc], dE_qs)
            rats.append(Y_qs / U_c)
        # Find exact a_crit where Y_QS / U_QC(a_crit) crosses 1.0 (if <= 1000)
        a_crit_str = " >1000"
        if rats[-1] < 1.0:
            # Evaluate Y_QS/U_QC on scan indices > a0
            for idx_c in range(len(a_scan)):
                if a_scan[idx_c] < 1.5 * a0:
                    continue
                U_i = upper_concave_hull_eval(dE_qc[:idx_c + 1], Y_qc[:idx_c + 1], dE_qs)
                if Y_qs / U_i <= 1.0:
                    U_prev = upper_concave_hull_eval(dE_qc[:idx_c], Y_qc[:idx_c], dE_qs)
                    r_p, r_n = Y_qs / U_prev, Y_qs / U_i
                    a_cr = a_scan[idx_c - 1] + (1.0 - r_p) / (r_n - r_p) * (a_scan[idx_c] - a_scan[idx_c - 1])
                    a_crit_str = f"{a_cr:6.0f}"
                    break
        t2_results[lbl] = rats
        print(f"  {lbl:31s} | {chi0:4.2f} | {rats[0]:5.2f}x | {rats[1]:5.2f}x | {rats[2]:5.2f}x | {rats[3]:5.2f}x | {rats[4]:5.2f}x | {rats[5]:5.2f}x | {rats[6]:6.2f}x | {a_crit_str:>7s}")
    # Verify exact reproduction of Reviewer Point 1 checks (2.05->0.90 at 1 GeV a0=25; 1.53->0.81 at 2 GeV)
    assert abs(t2_results["LWFA 1 GeV (a0=25, s_c=0.50)"][4] - 2.05) < 0.05
    assert abs(t2_results["LWFA 1 GeV (a0=25, s_c=0.50)"][6] - 0.90) < 0.02
    assert abs(t2_results["LWFA 2 GeV (a0=15, s_c=0.55)"][4] - 1.53) < 0.05
    assert abs(t2_results["LWFA 2 GeV (a0=15, s_c=0.55)"][6] - 0.81) < 0.02
    # And confirm strict >1.3x violation at physically realistic facility ceilings (<= 3*a0) for chi0 >= 0.30!
    assert t2_results["LWFA 1 GeV (a0=25, s_c=0.50)"][3] > 2.0
    assert t2_results["LWFA 2 GeV (a0=15, s_c=0.55)"][3] > 1.9
    assert t2_results["E-320 10 GeV (a0=6, s_c=0.60)"][3] > 2.0
    assert t2_results["LUXE 16.5 GeV (a0=6, s_c=0.60)"][3] > 1.5

    # --------------------------------------------------------------------------
    # [4/7] Theorem 3 (Revised): Audit of Old Defects + Exact Heteroscedastic IPM Table + Floor Scan
    # --------------------------------------------------------------------------
    print("\n[4/7] Theorem 3 (Revised): Exact Heteroscedastic & Common-Systematic Minimax Witness")
    # Build cached base scenarios IN PARALLEL once per facility at maximum requested cap!
    base_specs = [
        dict(E0_MeV=609., a0_true=10., T_fs=45., sigma0_rel=0.07, R_over_w0=0.5,
             a_max_qc=35., delta_mu0_rel=0.02, delta_sig0_rel=0.15, Ce_sys=32.45e-6,
             delta_g_norm=0.25, delta_g_Escale=0.10, g_max_frac=0.20, K_a=200),
        dict(E0_MeV=609., a0_true=10., T_fs=45., sigma0_rel=0.07, R_over_w0=0.5,
             a_max_qc=35., extra_a_pts=(11.0,), delta_mu0_rel=0.02, delta_sig0_rel=0.15,
             Ce_sys=32.45e-6, K_a=200),
        dict(E0_MeV=1000., a0_true=15., T_fs=30., sigma0_rel=0.02, R_over_w0=0.3,
             a_max_qc=300., extra_a_pts=(15.75, 16.5, 18.75, 22.5, 30.0, 45.0, 60.0, 100.0, 300.0),
             delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5, K_a=240),
        dict(E0_MeV=2000., a0_true=15., T_fs=30., sigma0_rel=0.03, R_over_w0=0.4,
             a_max_qc=300., extra_a_pts=(30.0, 60.0, 100.0, 300.0),
             delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5, K_a=240),
        dict(E0_MeV=10000., a0_true=6., T_fs=45., sigma0_rel=0.01, R_over_w0=0.4,
             a_max_qc=100., extra_a_pts=(15.0, 30.0, 100.0),
             delta_mu0_rel=0.005, delta_sig0_rel=0.05, Ce_sys=2e-6, K_a=220),
        dict(E0_MeV=16500., a0_true=6., T_fs=30., sigma0_rel=0.01, R_over_w0=0.3,
             a_max_qc=100., extra_a_pts=(25.0, 100.0),
             delta_mu0_rel=0.002, delta_sig0_rel=0.05, Ce_sys=1e-6, K_a=220),
    ]
    base_los_csi, base_los_hg, base_1gev, base_2gev, base_e320, base_luxe = list(
        pool.map(_build_sc_task, [(eng, kw) for kw in base_specs])
    )

    # 4A: Explicit audit reproducing Reviewer Points 1 & 2 defects on previous QS-covariance witness
    print("  4A. Explicit Audit of Previous QS-Covariance Witness Defects (Reviewer Points 1 & 2):")
    sc_1_60 = slice_scenario_cap(base_1gev, 60.0)
    sc_1_300 = slice_scenario_cap(base_1gev, 300.0)
    sc_2_60 = slice_scenario_cap(base_2gev, 60.0)
    sc_2_300 = slice_scenario_cap(base_2gev, 300.0)
    _, _, dj_1_60, p_1_60, S_1_60, _ = legacy_qs_tiers(sc_1_60)
    _, _, dj_1_300, _, _, _ = legacy_qs_tiers(sc_1_300)
    _, _, dj_2_60, _, _, _ = legacy_qs_tiers(sc_2_60)
    _, _, dj_2_300, _, _, _ = legacy_qs_tiers(sc_2_300)
    w1_old = np.linalg.solve(S_1_60, sc_1_60["y_qs"] - p_1_60 @ sc_1_60["M_qc"]) / dj_1_60
    c1_old = float(np.dot(w1_old, p_1_60 @ sc_1_60["M_qc"]))
    m1_k = sc_1_60["M_qc"] @ w1_old - c1_old
    v1_stat_qs = float(np.dot(sc_1_60["d_stat_qs"], w1_old ** 2))
    v1_stat_k = sc_1_60["D_stat_qc"] @ (w1_old ** 2)
    v1_com_k = np.sum((sc_1_60["V_com_qc"].reshape(-1, len(w1_old)) @ w1_old).reshape(len(m1_k), -1) ** 2, axis=1)
    k_zero_hi = int(np.argmax(np.where(m1_k > -1e-3, v1_stat_k, -1.0)))
    print(f"      Cap sensitivity (legacy QS-cov): LWFA 1 GeV a<=60->300: {dj_1_60:.2f} -> {dj_1_300:.2f} sigma | LWFA 2 GeV a<=60->300: {dj_2_60:.2f} -> {dj_2_300:.2f} sigma")
    print(f"      QC null variance blowup (1 GeV a<=60 old witness): Var_stat(QS)={v1_stat_qs:.2f} vs QC vertex a={sc_1_60['a_all'][k_zero_hi]:.1f} (E[T]={m1_k[k_zero_hi]:+.1e}): Var_stat={v1_stat_k[k_zero_hi]:.2f}, Var_com={v1_com_k[k_zero_hi]:.1f}")

    _, _, dj_los, p_los, S_los, _ = legacy_qs_tiers(base_los_csi)
    w_los_old = np.linalg.solve(S_los, base_los_csi["y_qs"] - p_los @ base_los_csi["M_qc"]) / dj_los
    v_los_shot = float(np.dot(base_los_csi["d_stat_qs"], w_los_old ** 2) + np.sum((base_los_csi["V_rand_qs"] @ w_los_old) ** 2))
    v_los_com = float(np.sum((base_los_csi["V_com_qs"] @ w_los_old) ** 2))
    Z_los_N7_com = dj_los / np.sqrt(v_los_shot / 7.0 + v_los_com)
    Z_los_inf_com = dj_los / np.sqrt(v_los_com)
    print(f"      Los CsI old witness (Delta1={dj_los:.3f}): v_shot={v_los_shot:.3f}, v_com={v_los_com:.3f} -> common-sys Z(N=7)={Z_los_N7_com:.2f} sigma (old i.i.d. {dj_los*np.sqrt(7):.2f}), Z(inf)={Z_los_inf_com:.2f} sigma")
    assert v1_stat_k[k_zero_hi] > 6.5
    assert abs(Z_los_N7_com - 2.79) < 0.05

    # 4B: Universal Facility + Cap-Sensitivity Table via Exact Self-Concordant IPM (parallelized cleanly)
    print("\n  4B. Universal Facility & Cap-Sensitivity Table (Exact Heteroscedastic + Common-Systematic IPM):")
    print(f"  {'Facility & Physically Justified / Sensitivity Cap':37s} | {'legQS':>6s} | {'T1(e-)':>6s} | {'Z*(1)':>6s} | {'Z*(10)':>6s} | {'Z2k(I)':>7s} | {'N5(I)':>5s} | {'N90(I)':>6s} | {'Z2k(II)':>7s} | {'N5(II)':>6s} | {'PDgap':>7s}")
    print("  " + "-" * 119)
    fac_tasks = [
        ("Los2026 Gemini CsI (a<=35)",          base_los_csi),
        ("Los2026 Gemini + hard-g (a<=35)",     base_los_hg),
        ("Los2026 Gemini + cal10% (a<=11)",     slice_scenario_cap(base_los_hg, 11.0)),
        ("LWFA 1 GeV (a0=15, cal10% a<=16.5)",  slice_scenario_cap(base_1gev, 16.5)),
        ("LWFA 1 GeV (a0=15, a<=30 [2a0])",     slice_scenario_cap(base_1gev, 30.0)),
        ("LWFA 1 GeV (a0=15, a<=60 [4a0])",     sc_1_60),
        ("LWFA 1 GeV (a0=15, a<=100)",          slice_scenario_cap(base_1gev, 100.0)),
        ("LWFA 1 GeV (a0=15, a<=300)",          sc_1_300),
        ("LWFA 2 GeV (a0=15, a<=30 [2a0])",     slice_scenario_cap(base_2gev, 30.0)),
        ("LWFA 2 GeV (a0=15, a<=60 [4a0])",     sc_2_60),
        ("LWFA 2 GeV (a0=15, a<=100)",          slice_scenario_cap(base_2gev, 100.0)),
        ("LWFA 2 GeV (a0=15, a<=300)",          sc_2_300),
        ("SLAC E-320 10 GeV (a0=6, a<=15)",     slice_scenario_cap(base_e320, 15.0)),
        ("SLAC E-320 10 GeV (a0=6, a<=30)",     slice_scenario_cap(base_e320, 30.0)),
        ("SLAC E-320 10 GeV (a0=6, a<=100)",    base_e320),
        ("DESY LUXE 16.5 GeV (a0=6, a<=25)",    slice_scenario_cap(base_luxe, 25.0)),
        ("DESY LUXE 16.5 GeV (a0=6, a<=100)",   base_luxe),
    ]
    fac_out = list(pool.map(_eval_facility_row_task, fac_tasks))
    fac_map = {}
    for row in fac_out:
        fac_map[row["lbl"]] = row
        sI = f"{row['N5_I']:5d}" if row["N5_I"] > 0 else "  inf"
        s90 = f"{row['N90_I']:6d}" if row["N90_I"] > 0 else "   inf"
        sII = f"{row['N5_II']:6d}" if row["N5_II"] > 0 else "   inf"
        print(f"  {row['lbl']:37s} | {row['dj']:6.3f} | {row['de']:6.3f} | {row['Z1']:6.3f} | {row['Z10']:6.3f} | {row['Z2k_I']:7.3f} | {sI} | {s90} | {row['Z2k_II']:7.3f} | {sII} | {row['max_gap']:7.1e}")
        assert row["max_gap"] < 1e-4, f"Primal-dual gap too large on {row['lbl']}: {row['max_gap']}"
        assert row["min_vtx_Z"] >= row["Z1"] - 1e-3, f"AM-GM vertex Type-I guarantee violated on {row['lbl']}"
        assert row["Z2k_II"] <= row["Z2k_I"] + 1e-3, f"Model II must not exceed Model I on {row['lbl']}"

    # Key physics assertions on revised facility table
    assert fac_map["Los2026 Gemini CsI (a<=35)"]["N5_I"] == -1 and fac_map["Los2026 Gemini CsI (a<=35)"]["Z2k_I"] < 1.0
    assert fac_map["Los2026 Gemini + hard-g (a<=35)"]["N5_I"] == -1 and fac_map["Los2026 Gemini + hard-g (a<=35)"]["Z2k_I"] < 2.0
    assert fac_map["LWFA 1 GeV (a0=15, a<=60 [4a0])"]["N5_I"] > 100
    assert fac_map["LWFA 1 GeV (a0=15, a<=300)"]["N5_I"] == -1
    assert 1 <= fac_map["LWFA 2 GeV (a0=15, a<=60 [4a0])"]["N5_I"] <= 15
    assert 1 <= fac_map["SLAC E-320 10 GeV (a0=6, a<=30)"]["N5_I"] <= 5
    assert fac_map["DESY LUXE 16.5 GeV (a0=6, a<=100)"]["N5_I"] == 1

    # 4C: Calibration / Common-Systematic Precision Floor Scan (Reviewer Point 2b)
    print("\n  4C. Calibration / Common-Systematic Floor Scan (Model I, common_sys scaled by s_com):")
    sys_tasks = []
    for lbl, sc0 in [
        ("Los2026 Gemini CsI (a<=35)", base_los_csi),
        ("Los2026 Gemini + hard-g (a<=35)", base_los_hg),
        ("LWFA 1 GeV (a0=15, a<=60)", sc_1_60),
    ]:
        for s_com in (1.00, 0.50, 0.25, 0.15, 0.10, 0.05):
            sys_tasks.append((lbl, sc0, s_com))
    sys_out = list(pool.map(_eval_sys_scale_task, sys_tasks))
    cur_lbl = None
    for sr in sys_out:
        if sr["lbl"] != cur_lbl:
            cur_lbl = sr["lbl"]
            print(f"    {cur_lbl}:")
        sI = f"{sr['N5_I']:4d}" if sr["N5_I"] > 0 else " inf"
        print(f"      s_com={sr['s_com']:4.2f}: Z*(1)={sr['Z1']:6.3f} | Z*(2000)={sr['Z2k']:6.3f} | N5(I)={sI} | PDgap={sr['gap']:.1e}")
        assert sr["gap"] < 1e-4

    # --------------------------------------------------------------------------
    # [5/7] Experimental Design Phase Diagrams (Sweeps A-D) & Arbitrary-Chirp IPM
    # --------------------------------------------------------------------------
    print("\n[5/7] Experimental Design Phase Diagrams (Sweeps A-D) & Arbitrary-Chirp Multi-Slice IPM")

    print("  Sweep A — Intensity Cap Ratio rho_a = a_max/a_0 (LWFA 1 GeV, a0=15, s0=2%, R/w0=0.3):")
    swA_caps = [(rho, 15.0 * rho) for rho in (1.05, 1.10, 1.25, 1.50, 2.00, 3.00, 4.00, 6.67, 20.00)]
    swA_tasks = [(f"rho={rho:5.2f} (a<={amax:5.1f})", slice_scenario_cap(base_1gev, amax), False) for rho, amax in swA_caps]
    swA_out = list(pool.map(_eval_sweep_row_task, swA_tasks))
    for r in swA_out:
        sI = f"{r['N5_I']:4d}" if r["N5_I"] > 0 else " inf"
        print(f"    {r['lbl']:22s}: T1(e-)={r['de']:6.3f} | legQS={r['dj']:6.3f} | Z*(1)={r['Z1']:6.3f} | Z*(2000)={r['Z2k_I']:7.3f} | N5(I)={sI}")
        assert r["max_gap"] < 1e-4
    assert swA_out[0]["de"] > 15.0 and swA_out[6]["de"] < 0.005

    print("  Sweep B — 3D Transverse Size R/w0 & Misalignment rd/w0 (LWFA 2 GeV, a0=15, explicit cap a_max=60):")
    swB_tasks = [
        (f"R/w0={Rw:3.1f}, rd/w0={rd:3.1f}", eng,
         dict(E0_MeV=2000., a0_true=15., T_fs=30., sigma0_rel=0.03, R_over_w0=Rw, rd_over_w0=rd, a_max_qc=60.,
              delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5, K_a=180), True)
        for Rw, rd in [(0.0, 0.0), (0.3, 0.0), (0.6, 0.0), (1.0, 0.0), (1.5, 0.0), (0.4, 0.5), (0.4, 1.0)]
    ]
    swB_out = list(pool.map(_eval_build_and_sweep_task, swB_tasks))
    for r in swB_out:
        sI = f"{r['N5_I']:4d}" if r["N5_I"] > 0 else " inf"
        print(f"    {r['lbl']:20s}: T1(e-)={r['de']:5.3f} | Z*(1)={r['Z1']:6.3f} | Z*(10)={r['Z10']:6.3f} | Z*(2000)={r['Z2k_I']:6.3f} | N5(I)={sI}")
        assert r["de"] < 0.02 and r["max_gap"] < 1e-4
    assert all(swB_out[i]["N5_I"] > 0 for i in (0, 1, 2, 3, 5)) and swB_out[4]["N5_I"] == -1 and swB_out[6]["N5_I"] == -1

    print("  Sweep C — Gamma-Spectrometer Upper Reach omega_max/E0 (nested truncation of fixed LWFA 2 GeV spec, a_max=60):")
    g0_2 = 2000.0 / M_E_MEV
    swC_tasks = [
        (f"omega_max/E0={gfrac:4.2f}", slice_scenario_gmax(sc_2_60, g0_2, gfrac), True)
        for gfrac in (0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.85)
    ]
    swC_out = list(pool.map(_eval_sweep_row_task, swC_tasks))
    for r in swC_out:
        sI = f"{r['N5_I']:4d}" if r["N5_I"] > 0 else " inf"
        print(f"    {r['lbl']:18s}: legQS={r['dj']:6.3f} | Z*(1)={r['Z1']:6.3f} | Z*(10)={r['Z10']:6.3f} | Z*(2000)={r['Z2k_I']:6.3f} | N5(I)={sI}")
        assert r["max_gap"] < 1e-4
    # Exact DPI monotonicity across nested spectrometer upper cutoffs!
    assert all(swC_out[i]["Z1"] <= swC_out[i + 1]["Z1"] + 1e-3 for i in range(len(swC_out) - 1))
    assert all(swC_out[i]["Z2k_I"] <= swC_out[i + 1]["Z2k_I"] + 1e-2 for i in range(len(swC_out) - 1))
    assert swC_out[0]["N5_I"] == -1 and swC_out[-1]["N5_I"] > 0 and swC_out[-2]["Z1"] / swC_out[-1]["Z1"] > 0.90

    print("  Sweep D — Beam Spread sigma0/E0 (LWFA 1 GeV, a0=15, R/w0=0.3, full systematics, cal10% vs a<=60):")
    swD_pairs = list(pool.map(_eval_sweepD_pair_task, [(s0, eng) for s0 in (0.02, 0.05, 0.10, 0.15, 0.25)]))
    for rcal, r60 in swD_pairs:
        s_cal = f"{rcal['N5_I']:4d}" if rcal["N5_I"] > 0 else " inf"
        s_60 = f"{r60['N5_I']:4d}" if r60["N5_I"] > 0 else " inf"
        print(f"    {rcal['lbl'][:9]:9s} | cal10%: Z1={rcal['Z1']:6.2f}, Z2k={rcal['Z2k_I']:7.2f}, N5={s_cal} | a<=60: Z1={r60['Z1']:5.2f}, Z2k={r60['Z2k_I']:5.2f}, N5={s_60}")
        assert rcal["max_gap"] < 1e-4 and r60["max_gap"] < 1e-4

    print("  Arbitrary Energy-Position Chirp pi(gamma0, a) via Exact Heteroscedastic Multi-Slice IPM:")
    chirp_specs = [
        ("Los2026 (609MeV, s0=7%, a<=35)",    609.,  10., 45., 0.07, 0.5,  35.0, eng),
        ("LWFA 1GeV (s0=5%, a<=60)",         1000.,  15., 30., 0.05, 0.3,  60.0, eng),
        ("LWFA 1GeV (s0=2%, a<=60)",         1000.,  15., 30., 0.02, 0.3,  60.0, eng),
        ("LWFA 1GeV (s0=5%, cal10% a<=16.5)",1000.,  15., 30., 0.05, 0.3,  16.5, eng),
        ("LWFA 2GeV (s0=5%, a<=60)",         2000.,  15., 30., 0.05, 0.3,  60.0, eng),
        ("LWFA 2GeV (s0=5%, a<=300)",        2000.,  15., 30., 0.05, 0.3, 300.0, eng),
        ("E-320 10GeV (s0=1%, a<=30)",      10000.,   6., 45., 0.01, 0.3,  30.0, eng),
        ("LUXE 16.5GeV (s0=1%, a<=100)",    16500.,   6., 30., 0.01, 0.3, 100.0, eng),
    ]
    chirp_out = list(pool.map(_eval_chirp_case_task, chirp_specs))
    for cr in chirp_out:
        print(f"    {cr['lbl']:34s} | leg_chirp={cr['leg']:6.3f} | Z1={cr['Z1']:6.3f} | Z10={cr['Z10']:6.3f} | Z500={cr['Z500']:7.3f} | gap={cr['gap']:.1e}")
    assert chirp_out[0]["Z500"] < 0.02 and chirp_out[1]["Z500"] < 0.02
    assert chirp_out[3]["Z1"] > 20.0 and chirp_out[6]["Z1"] > 5.0 and chirp_out[7]["Z10"] > 5.0

    # --------------------------------------------------------------------------
    # [6/7] Quantitative Audit of Los et al. (2026) (Nature Commun. 17, 1157)
    # --------------------------------------------------------------------------
    print("\n[6/7] Quantitative Audit of Los et al. (2026): Published Evidences & Parametric Defect Sensitivity")
    # Exact 10-shot log-evidences summed from published ELos385/RadiationReaction Model_evidences.csv
    lnZ_cl, lnZ_qc, lnZ_qs = 52.632088, 55.472467, 55.500702
    BF_qs_cl = np.exp(lnZ_qs - lnZ_cl); BF_qc_cl = np.exp(lnZ_qc - lnZ_cl); BF_qs_qc = np.exp(lnZ_qs - lnZ_qc)
    print(f"  Published 10-shot Bayes factors (Model_evidences.csv): B(QS/CL)={BF_qs_cl:.3f}, B(QC/CL)={BF_qc_cl:.3f}, B(QS/QC)={BF_qs_qc:.3f}")
    assert abs(BF_qs_cl - 17.613) < 0.01 and abs(BF_qc_cl - 17.122) < 0.01 and abs(BF_qs_qc - 1.029) < 0.005

    # Published 10-shot posterior sigma_a0 ratios (QC / QS) verbatim from arXiv:2407.12071 Supplementary captions:
    # Shots 1..10: (shot_id, QS_sig_a0, QC_sig_a0)
    los_sig_a0 = [
        (1, 0.7, 1.1), (2, 0.4, 0.4), (3, 0.5, 0.5), (4, 0.5, 0.4), (5, 0.9, 2.8),
        (6, 0.5, 0.9), (7, 0.5, 0.4), (8, 0.5, 0.6), (9, 0.7, 2.1), (10, 8.6, 7.7),
    ]
    n_infl = sum(1 for _, sq, sc in los_sig_a0 if sc / sq >= 1.5)
    print(f"  Published 10-shot posterior sigma_a0 (arXiv:2407.12071 SI): QC inflates sigma_a0 >=1.5x on {n_infl}/10 shots (Shot 5: 3.1x, Shot 9: 3.0x, Shot 6: 1.8x, Shot 1: 1.6x)")
    assert n_infl == 4

    # Exact Taylor check of Defect 1 (Bayesian_Inference_RR2021.py L718 / arXiv:2406.19420 Eq. 9):
    # (f(E+sig_E) + f(E-sig_E))/2 = f(E) + 0.5*f''(E)*sig_E^2 ~ 100% relative error vs true |f'(E)|*sig_E
    E_t = 800.0; sig_E_t = 32.45e-6 * (E_t ** 2)  # 20.77 MeV at 800 MeV
    f_test = lambda E: np.exp(-0.5 * ((E - 600.0) / 150.0) ** 2)
    rel_bug_t = 0.5 * (f_test(E_t + sig_E_t) + f_test(E_t - sig_E_t)) / f_test(E_t)
    rel_true_t = 0.5 * abs(f_test(E_t + sig_E_t) - f_test(E_t - sig_E_t)) / f_test(E_t)
    print(f"  Defect 1 analytic Taylor check (E=800 MeV, sig_E={sig_E_t:.2f} MeV): buggy (up+dn)/2 = {rel_bug_t*100:.2f}% of signal vs true |up-dn|/2 = {rel_true_t*100:.2f}%")
    assert abs(rel_bug_t - 1.0) < 0.05 and rel_true_t < 0.25

    # Transparent parametric per-bin variance-inflation table R_var(delta_NN, delta_disp) = (1 + d_NN^2) / (d_disp^2 + d_NN^2)
    # (Explicitly NOT a claim about the unpublished full-MCMC Bayes factor change; Defect 2 separately divides by N_eff!)
    print("  Parametric per-bin variance-inflation factor R_var = (1 + d_NN^2) / (d_disp^2 + d_NN^2) [Defect 1 only; Defect 2 adds 1/N_eff]:")
    d_disp_grid = [0.02, 0.05, 0.10]
    print("    d_NN  | " + " | ".join(f"d_disp={dd*100:4.0f}%" for dd in d_disp_grid))
    for d_nn in [0.05, 0.10, 0.20, 0.30]:
        vals = [(1.0 + d_nn ** 2) / (dd ** 2 + d_nn ** 2) for dd in d_disp_grid]
        print(f"    {d_nn*100:4.0f}% | " + " | ".join(f"    {v:6.1f}x" for v in vals))

    # --------------------------------------------------------------------------
    # [7/7] End-to-End Validation: True Poisson/Multinomial + Common-Sys MC & Carrier Transfer
    # --------------------------------------------------------------------------
    print("\n[7/7] End-to-End Validation: True Poisson/Multinomial + Common-Sys MC & Carrier-MC Transfer")
    rng_mc = np.random.default_rng(20260760)
    N_e_eff = 1e4; N_g_eff = 1e5

    def sim_true_campaign(sc, w_vec, tau, N_shots, mode, k_idx=None, p_mix=None, n_tr=20000, denom=1.0):
        ne_l = sc["ne"]; ng_l = sc["ng"]; K_l = len(sc["M_qc"])
        R_com = sc["V_com_qs"].shape[0]; R_rand = sc["V_rand_qs"].shape[0]
        z_com = rng_mc.standard_normal((n_tr, R_com))
        z_rand = rng_mc.standard_normal((n_tr, N_shots, R_rand))
        if mode == "qs":
            e_b = np.clip(sc["y_qs"][:ne_l], 0.0, 1.0); g_b = np.maximum(sc["y_qs"][ne_l:], 0.0)
            ep = np.append(e_b, max(0.0, 1.0 - np.sum(e_b))); ep /= np.sum(ep)
            ec = rng_mc.multinomial(int(N_shots * N_e_eff), ep, size=n_tr)[:, :ne_l] / float(N_shots * N_e_eff)
            gc = rng_mc.poisson(N_shots * N_g_eff * g_b[None, :], size=(n_tr, ng_l)) / float(N_shots * N_g_eff)
            T_stat = np.hstack([ec, gc]) @ w_vec
            T_rand = np.mean(z_rand @ (sc["V_rand_qs"] @ w_vec), axis=1) if R_rand > 0 else 0.0
            T_com = z_com @ (sc["V_com_qs"] @ w_vec) if R_com > 0 else 0.0
            T_bar = T_stat + T_rand + T_com
        elif mode == "vtx":
            mk = sc["M_qc"][k_idx]
            e_b = np.clip(mk[:ne_l], 0.0, 1.0); g_b = np.maximum(mk[ne_l:], 0.0)
            ep = np.append(e_b, max(0.0, 1.0 - np.sum(e_b))); ep /= np.sum(ep)
            ec = rng_mc.multinomial(int(N_shots * N_e_eff), ep, size=n_tr)[:, :ne_l] / float(N_shots * N_e_eff)
            gc = rng_mc.poisson(N_shots * N_g_eff * g_b[None, :], size=(n_tr, ng_l)) / float(N_shots * N_g_eff)
            T_stat = np.hstack([ec, gc]) @ w_vec
            T_rand = np.mean(z_rand @ (sc["V_rand_qc"][k_idx] @ w_vec), axis=1) if R_rand > 0 else 0.0
            T_com = z_com @ (sc["V_com_qc"][k_idx] @ w_vec) if R_com > 0 else 0.0
            T_bar = T_stat + T_rand + T_com
        else:
            if mode == "mix":
                p_nz = np.maximum(p_mix, 0.0); p_nz /= np.sum(p_nz)
                ks = rng_mc.choice(K_l, size=(n_tr, N_shots), p=p_nz)
            else:
                ks = rng_mc.integers(0, K_l, size=(n_tr, N_shots))
            g_lam = np.sum(np.maximum(sc["M_qc"][ks, ne_l:], 0.0), axis=1) * N_g_eff
            gc = rng_mc.poisson(g_lam) / float(N_shots * N_g_eff)
            e_acc = np.zeros((n_tr, ne_l))
            for s_i in range(N_shots):
                k_col = ks[:, s_i]
                for uk in np.unique(k_col):
                    msk = k_col == uk
                    eb = np.clip(sc["M_qc"][uk, :ne_l], 0.0, 1.0)
                    ep = np.append(eb, max(0.0, 1.0 - np.sum(eb))); ep /= np.sum(ep)
                    e_acc[msk] += rng_mc.multinomial(int(N_e_eff), ep, size=int(np.sum(msk)))[:, :ne_l]
            ec = e_acc / float(N_shots * N_e_eff)
            T_stat = np.hstack([ec, gc]) @ w_vec
            vr_w = (sc["V_rand_qc"].reshape(K_l * R_rand, -1) @ w_vec).reshape(K_l, R_rand)
            vc_w = (sc["V_com_qc"].reshape(K_l * R_com, -1) @ w_vec).reshape(K_l, R_com)
            T_rand = np.mean(np.sum(z_rand * vr_w[ks], axis=2), axis=1)
            T_com = np.sum(z_com * np.mean(vc_w[ks], axis=1), axis=1)
            T_bar = T_stat + T_rand + T_com
        return (T_bar - tau) / denom

    # 7A-1: Old QS-cov witness failure at QC vertex a=60 (LWFA 1 GeV a<=60, N=4)
    Z_old_bad = sim_true_campaign(sc_1_60, w1_old, c1_old, 4, "vtx", k_idx=k_zero_hi, n_tr=20000, denom=0.5)
    fpr_old = float(np.mean(Z_old_bad >= 5.0))
    print(f"  7A-1. OLD QS-cov witness failure (LWFA 1 GeV a<=60, N=4, QC vertex a={sc_1_60['a_all'][k_zero_hi]:.1f}):")
    print(f"        mean Z={np.mean(Z_old_bad):+.3f}, std Z={np.std(Z_old_bad):.2f}, empirical FPR(Z>=5)={fpr_old*100:.2f}% (nominal 2.87e-5%!)")
    assert fpr_old > 0.30

    # 7A-2: NEW exact heteroscedastic + common-sys minimax witness (SLAC E-320 a<=30, N=5 shots for >90% power)
    sc_e320_30 = slice_scenario_cap(base_e320, 30.0)
    pw_e320, tau5_e320, r_e320 = eval_90pct_power(sc_e320_30, N_shots=5, all_sys_common=False)
    k_wc_e320 = int(np.argmax(r_e320["means_k"] + 5.0 * np.sqrt(r_e320["vars_env_k"])))
    print(f"  7A-2. NEW Minimax Witness (SLAC E-320 a<=30, N=5, exact 5-sigma tau5={tau5_e320:.4f}, theory power={pw_e320*100:.2f}%, 20k trials):")
    for tag, mode, kw in [
        ("Adversarial mixture p*", "mix", dict(p_mix=r_e320["p_star"])),
        (f"Worst pure vertex a={sc_e320_30['a_all'][k_wc_e320]:.1f}", "vtx", dict(k_idx=k_wc_e320)),
        ("Extreme high-a vertex a=30.0", "vtx", dict(k_idx=len(sc_e320_30["M_qc"]) - 1)),
        ("Random shot-varying QC", "rand_seq", dict()),
        ("True 3D QS", "qs", dict()),
    ]:
        res_m = sim_true_campaign(sc_e320_30, r_e320["w_star"], tau5_e320, 5, mode, n_tr=20000, denom=1.0, **kw)
        rate = float(np.mean(res_m >= 0.0))
        z_eff = float(np.mean(res_m) / np.std(res_m))
        if mode == "rand_seq":
            print(f"        {tag:30s}: mean(T-tau5)={np.mean(res_m):+.4f}, max={np.max(res_m):+.4f}, P(T>=tau5)={rate:.5f}")
            assert rate == 0.0 and float(np.max(res_m)) < 0.0
        else:
            print(f"        {tag:30s}: mean(T-tau5)={np.mean(res_m):+.4f}, std={np.std(res_m):.4f} (z={z_eff:+.2f}), P(T>=tau5)={rate:.5f}")
            if mode == "qs":
                assert abs(rate - pw_e320) < 0.015
            else:
                assert rate == 0.0 and z_eff < -4.8

    # 7A-3: Also verify LWFA 2 GeV (a<=60) at N=9 shots (median discovery Z*(9) > 5.0)
    r_2g_9 = solve_ipm_sc(sc_2_60["y_qs"], sc_2_60["d_stat_qs"], sc_2_60["V_rand_qs"], sc_2_60["V_com_qs"],
                          sc_2_60["M_qc"], sc_2_60["D_stat_qc"], sc_2_60["V_rand_qc"], sc_2_60["V_com_qc"], 9, False)
    tau5_2g, _ = exact_critical_threshold(r_2g_9["means_k"], r_2g_9["vars_env_k"], z_alpha=5.0)
    k_wc_2g = int(np.argmax(r_2g_9["means_k"] + 5.0 * np.sqrt(r_2g_9["vars_env_k"])))
    res_2g_wc = sim_true_campaign(sc_2_60, r_2g_9["w_star"], tau5_2g, 9, "vtx", k_idx=k_wc_2g, n_tr=20000)
    res_2g_qs = sim_true_campaign(sc_2_60, r_2g_9["w_star"], tau5_2g, 9, "qs", n_tr=20000)
    pow_2g_th = float(0.5 * erfc(-(r_2g_9["tau_med"] - tau5_2g) / np.sqrt(2.0 * r_2g_9["var_qs"])))
    print(f"  7A-3. NEW Minimax Witness (LWFA 2 GeV a<=60, N=9, Z*(9)={r_2g_9['val']:.3f}, worst vtx a={sc_2_60['a_all'][k_wc_2g]:.1f}):")
    print(f"        Worst pure QC vertex: z={np.mean(res_2g_wc)/np.std(res_2g_wc):+.2f}, P(T>=tau5)={np.mean(res_2g_wc>=0.0):.5f} | True QS: P(T>=tau5)={np.mean(res_2g_qs>=0.0)*100:.2f}% (theory {pow_2g_th*100:.2f}%)")
    assert np.mean(res_2g_wc >= 0.0) == 0.0 and abs(np.mean(res_2g_qs >= 0.0) - pow_2g_th) < 0.015

    # 7B: Independent Exact-Poisson Carrier-Resolved sin(phi) MC & RK2 QC Transfer Test on NEW Heteroscedastic Witness!
    sc_tr = build_hetero_scenario(eng, 1000., 15., 30., sigma0_rel=0.02, R_over_w0=0.3, a_max_qc=60.,
                                  dT_rel=0.0, delta_mu0_rel=0.0, delta_sig0_rel=0.0, Ce_sys=0.0,
                                  include_lcfa_unc=False, n_e_bins=25, n_g_bins=20, K_a=180)
    r_tr = solve_ipm_sc(sc_tr["y_qs"], sc_tr["d_stat_qs"], sc_tr["V_rand_qs"], sc_tr["V_com_qs"],
                        sc_tr["M_qc"], sc_tr["D_stat_qc"], sc_tr["V_rand_qc"], sc_tr["V_com_qc"], 1, False)
    w_tr = r_tr["w_star"]; c_tr = float(np.dot(w_tr, r_tr["p_star"] @ sc_tr["M_qc"]))
    Z_design_tr = r_tr["val"]

    mc_args = [(76007 + b, g0_1, sc_tr["omega_edges"], sc_tr["e_edges"], sc_tr["g_obs"], mc_tables, w_tr, c_tr) for b in range(4)]
    T_cr_batches = list(pool.map(_eval_7b_mc_batch, mc_args))
    T_cr_mean = float(np.mean(T_cr_batches))
    T_cr_se = float(np.std(T_cr_batches, ddof=1) / np.sqrt(len(T_cr_batches)))

    # Carrier-resolved RK2 QC at active vertices of p_star (parallel across workers, 9-pt GH photon quad)
    act_k = np.where(r_tr["p_star"] > 2e-3)[0]
    p_act = r_tr["p_star"][act_k]; p_act /= np.sum(p_act)
    qc_args = [
        (float(sc_tr["a_all"][k]), float(wk), g0_1, sc_tr["g0_nodes"], sc_tr["e_edges"],
         sc_tr["omega_edges"], sc_tr["g_obs"], tau_1, hw_m, p_pref, eng.chi_g, eng.g_inst)
        for k, wk in zip(act_k, p_act)
    ]
    qc_parts = list(pool.map(_eval_7b_qc_vtx, qc_args))
    pool.shutdown(wait=True)
    e_qc_cr = np.sum([p[0] for p in qc_parts], axis=0)
    g_qc_cr = np.sum([p[1] for p in qc_parts], axis=0)
    T_qc_cr = float(np.dot(w_tr, np.concatenate([e_qc_cr, g_qc_cr])) - c_tr)
    print(f"  7B. Carrier-Resolved sin(phi) Transfer Test on NEW Heteroscedastic Witness (Z*_design = +{Z_design_tr:.4f} sigma):")
    print(f"      Exact-Poisson Carrier-MC 3D QS (300k e-): E[T] = +{T_cr_mean:.4f} +/- {T_cr_se:.4f} sigma")
    print(f"      Carrier-Resolved RK2 Worst-Case QC:       E[T] = {T_qc_cr:+.5f} sigma (|bias| <= 0.05)")
    assert abs(T_cr_mean - Z_design_tr) < max(3.5 * T_cr_se, 0.35) and abs(T_qc_cr) < 0.05

    print("\n" + "=" * 106)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {time.time() - t_start:.2f}s")
    print("=" * 106)


if __name__ == "__main__":
    main()
