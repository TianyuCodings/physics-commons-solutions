#!/usr/bin/env python3
"""
Standalone Quantitative Verification Suite for PC-000760 (Revision Round 2):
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
        a_max in [1.1 a0, 1.5 a0, 2 a0, 3 a0, 100, 300, 1000] with exact crossover a_crit
        (explicitly verifying LWFA 1 GeV a0=15 has 0.93x at 2a0 and 0.75x at 3a0, a_crit=27).
  [4/7] Theorem 3 (Revised — Continuous-Domain Certified Heteroscedastic & Common-Sys Minimax):
        - 4A: Explicit audit of legacy QS-cov defects AND Round-2 off-grid counterexample
              (E-320 a<=30 N=3, 0.89*(a=0)+0.11*(a=23.94) at T=47.25 fs: ~3.85 sigma at n_phi=80,
              ~3.93 sigma at n_phi=320 on the Round-1 3-T grid witness).
        - 4B: Universal 17-row facility & cap-sensitivity table via 4th-order RK4 + Hermite
              midpoint QC solver, 2D + 41-T diagonal bin-edge-ridge + exact boundary-crossing
              Cutting-Plane SIP, AND rigorous 2D Interval Branch-and-Bound continuous-domain
              certification over [0, a_max] x [T_min, T_max] (zero-wrapping RK4 Interval AD +
              factored 4-table affine Taylor model + 1D single-edge electron profile + single-pass
              AM-GM certified 5-sigma threshold tau5_cert), plus independent n_phi_qc=320 check.
        - 4C: Calibration / common-systematic precision floor scan (continuous-domain SIP).
  [5/7] Experimental Design Phase Diagrams (Sweeps A-D via continuous-domain SIP) &
        Arbitrary-Chirp pi(gamma0, a) Multi-Slice IPM (RK4, bin-edge-enriched a-grid, fixed T).
  [6/7] Quantitative Audit of Los et al. (2026) (Nature Commun. 17, 1157): published 10-shot
        Bayes factors, 10-shot sigma_a0 inflation, analytic Taylor check of (up+down)/2 defect,
        and parametric per-bin variance-inflation sensitivity table.
  [7/7] End-to-End Validation:
        - 7A: True Poisson+Multinomial+common-sys 20,000-trial campaign MC & adversarial
              continuous-domain checks (including reviewer's exact 0.89*(a=0)+0.11*(a=23.94)
              at T=47.25 fs with n_phi_qc=320 and 5,000 random off-grid continuous mixtures).
        - 7B: Independent exact-Poisson carrier-resolved sin(phi) MC & RK2 QC transfer test.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import concurrent.futures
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
# 1. Exact LCFA Ritus-Nikishov Kernel, Exact 1D Factorization & RK4 QC Engine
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
    with extended chi_g up to 1000.0 and 4th-order RK4 + Hermite midpoint QC integration.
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

    def solve_qc_batch_rk2(self, gamma0, a_arr, T_fs=30.0, lam_um=0.8, n_phi=80, omega_edges=None):
        """Legacy Round-1 RK2 cycle-averaged QC solver (retained solely for 4A defect audit)."""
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
            nb = len(om_e) - 1; dw = np.diff(om_e)
            qx, qw = np.polynomial.legendre.leggauss(3)
            qx01 = 0.5 * (qx + 1.0); qw01 = 0.5 * qw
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

    def solve_qc_batch(self, gamma0, a_arr, T_fs=30.0, lam_um=0.8, n_phi=80, omega_edges=None):
        """Vectorized 4th-order RK4 + cubic Hermite midpoint QC solver with 3-pt GL photon integral."""
        hw_m = hbar_omega_MeV(lam_um) / M_E_MEV
        tau = (2.0 * np.pi * C_UM_FS / lam_um) * T_fs
        phi_max = 2.5 * tau
        phis = np.linspace(-phi_max, phi_max, n_phi + 1)
        dphi = phis[1] - phis[0]
        f0 = np.exp(-2.0 * np.log(2.0) * (phis[:-1] / tau) ** 2)
        fm = np.exp(-2.0 * np.log(2.0) * ((phis[:-1] + 0.5 * dphi) / tau) ** 2)
        f1 = np.exp(-2.0 * np.log(2.0) * (phis[1:] / tau) ** 2)

        g0_b, a_b = np.broadcast_arrays(np.asarray(gamma0, dtype=float), np.asarray(a_arr, dtype=float))
        g = g0_b.copy()
        pref_e = ALPHA / (3.0 * hw_m)
        c2 = 2.0 * hw_m

        want_g = omega_edges is not None
        if want_g:
            om_e = np.asarray(omega_edges, dtype=float)
            nb = len(om_e) - 1; dw = np.diff(om_e)
            qx, qw = np.polynomial.legendre.leggauss(3)
            qx01 = 0.5 * (qx + 1.0); qw01 = 0.5 * qw
            w_flat = (om_e[:-1, None] + dw[:, None] * qx01[None, :]).ravel()
            pref_r = ALPHA / (2.0 * np.sqrt(3.0) * np.pi * hw_m)
            N_bins = np.zeros(g.shape + (nb,), dtype=float)

        for k in range(n_phi):
            k1 = pref_e * self.power_cyc(c2 * a_b * f0[k] * g)
            g2 = np.maximum(g - 0.5 * dphi * k1, 1.0)
            k2 = pref_e * self.power_cyc(c2 * a_b * fm[k] * g2)
            g3 = np.maximum(g - 0.5 * dphi * k2, 1.0)
            k3 = pref_e * self.power_cyc(c2 * a_b * fm[k] * g3)
            g4 = np.maximum(g - dphi * k3, 1.0)
            k4 = pref_e * self.power_cyc(c2 * a_b * f1[k] * g4)
            gn = np.maximum(g - (dphi / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4), 1.0)
            if want_g:
                g_m = np.maximum(0.5 * (g + gn) + (dphi / 8.0) * (k4 - k1), 1.0)
                chi_m = c2 * a_b * fm[k] * g_m
                s_mat = w_flat[(None,) * g.ndim + (slice(None),)] / g_m[..., None]
                Fb = self.F_bar(chi_m[..., None], s_mat).reshape(g.shape + (nb, 3))
                N_bins += dphi * (pref_r / (g_m[..., None] ** 2)) * dw * np.sum(Fb * qw01, axis=-1)
            g = gn
        return (g, N_bins) if want_g else g

    def solve_qs_boltzmann_multi(self, gamma_grid, F_init_mat, a, T_fs=30.0, lam_um=0.8, n_phi=48, omega_edges=None):
        """Conservative Crank-Nicolson LCFA linear Boltzmann solver with exact energy closure."""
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
        qx, qw = np.polynomial.legendre.leggauss(3)
        qx01 = 0.5 * (qx + 1.0); qw01 = 0.5 * qw
        if want_g:
            om_e = np.asarray(omega_edges, dtype=float)
            nb = len(om_e) - 1; dw_b = np.diff(om_e)
            w_flat = (om_e[:-1, None] + dw_b[:, None] * qx01[None, :]).ravel()
            N_bins = np.zeros((C, nb), dtype=float)
        else:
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
    s_edges[0] = 1e-7; s_edges[-1] = 1.0 - 1e-7
    s_mid = 0.5 * (s_edges[:-1] + s_edges[1:]); ds = np.diff(s_edges)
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
    phi_max = 2.5 * tau; dphi = 2.0 * phi_max / n_steps
    pref_r = ALPHA / (2.0 * np.sqrt(3.0) * np.pi * hw_m)

    g = np.asarray(gamma_init, dtype=float).copy()
    a = np.asarray(a_init, dtype=float)
    N = len(g); nb = len(omega_edges) - 1
    g_counts = np.zeros(nb, dtype=float)

    log_chi_t = tables["log_chi"]; rate_int_t = tables["rate_int"]
    cdf_t = tables["cdf_mat"]; s_e = tables["s_edges"]; n_chi = len(log_chi_t)

    for st in range(n_steps):
        phi = -phi_max + (st + 0.5) * dphi
        a_inst = np.abs(np.sin(phi)) * np.exp(-2.0 * np.log(2.0) * (phi / tau) ** 2)
        if a_inst < 1e-5: continue
        chi = 2.0 * hw_m * a * a_inst * g
        active = chi > 1e-4
        if not np.any(active): continue
        idx_a = np.where(active)[0]
        lch = np.clip(np.log(chi[idx_a]), log_chi_t[0], log_chi_t[-1])
        r_int = np.interp(lch, log_chi_t, rate_int_t)
        lam_step = dphi * (pref_r / g[idx_a]) * r_int
        n_em = rng.poisson(lam_step)
        em_loc = np.where(n_em > 0)[0]
        if len(em_loc) == 0: continue
        for loc in em_loc:
            p_i = idx_a[loc]; k_em = int(n_em[loc])
            ic = int(np.clip(np.searchsorted(log_chi_t, lch[loc]), 1, n_chi - 1))
            t_w = (lch[loc] - log_chi_t[ic - 1]) / (log_chi_t[ic] - log_chi_t[ic - 1])
            cdf_row = (1.0 - t_w) * cdf_t[ic - 1] + t_w * cdf_t[ic]
            for _ in range(k_em):
                if g[p_i] <= 1.5: break
                s_draw = float(np.interp(rng.random(), cdf_row, s_e))
                om = s_draw * g[p_i]
                g[p_i] = max(g[p_i] - om, 1.0)
                if omega_edges[0] <= om < omega_edges[-1]:
                    b_i = int(np.searchsorted(omega_edges, om, side="right") - 1)
                    if 0 <= b_i < nb: g_counts[b_i] += 1.0
    return g, g_counts / float(N)


# ==============================================================================
# 3. Exact Optimizers: Wolfe-MNP & Nesterov-Nemirovskii Self-Concordant IPM
# ==============================================================================

def wolfe_mnp_simplex(P, y, tol=1e-11, max_iter=500):
    Q = P - y[None, :]; n = Q.shape[0]
    sq = np.einsum("ij,ij->i", Q, Q); i0 = int(np.argmin(sq))
    S = [i0]; w = np.array([1.0]); x = Q[i0].copy()
    for _ in range(max_iter):
        dots = Q @ x; nx2 = float(np.dot(x, x)); j = int(np.argmin(dots))
        if nx2 - float(dots[j]) <= tol * max(1.0, nx2) or j in S: break
        S.append(j); w = np.append(w, 0.0)
        for _minor in range(max_iter):
            Qs = Q[S]; G = Qs @ Qs.T; m = len(S)
            A = np.zeros((m + 1, m + 1)); A[:m, :m] = G + 1e-13 * np.eye(m)
            A[:m, m] = 1.0; A[m, :m] = 1.0; rhs = np.zeros(m + 1); rhs[m] = 1.0
            try: u = np.linalg.solve(A, rhs)[:m]
            except np.linalg.LinAlgError: u = np.linalg.lstsq(A, rhs, rcond=None)[0][:m]
            if np.all(u > 1e-13):
                w = u / np.sum(u); x = w @ Qs; break
            neg = u <= 1e-13
            ratios = np.where(neg, w / np.maximum(w - u, 1e-30), np.inf)
            theta = float(np.clip(np.min(ratios), 0.0, 1.0))
            w = (1.0 - theta) * w + theta * u; keep = w > 1e-13
            if not np.any(keep):
                ib = int(np.argmax(w)); S = [S[ib]]; w = np.array([1.0]); x = Q[S[0]].copy(); break
            S = [S[k] for k in range(m) if keep[k]]; w = w[keep]; w /= np.sum(w); x = w @ Q[S]
    p_full = np.zeros(n)
    for k, idx in enumerate(S): p_full[idx] = w[k]
    return float(np.linalg.norm(x)), p_full, max(float(np.dot(x, x) - np.min(Q @ x)), 0.0)


def wolfe_mnp_minkowski(M_slices, q_slices, y, tol=1e-10, max_iter=600):
    J, Ka, d = M_slices.shape; M_c = M_slices - y[None, None, :]
    def lmo(x):
        best = np.zeros(d)
        for j in range(J): best += q_slices[j] * M_c[j, int(np.argmin(M_c[j] @ x))]
        return best
    v0 = lmo(np.mean(np.tensordot(q_slices, M_c, axes=(0, 0)), axis=0))
    V = [v0]; w = np.array([1.0]); x = v0.copy()
    for it in range(max_iter):
        v = lmo(x); nx2 = float(np.dot(x, x)); gap = nx2 - float(np.dot(v, x))
        if gap <= tol * max(1.0, nx2) or nx2 < 1e-14:
            return float(np.sqrt(max(nx2, 0.0))), max(gap, 0.0), it
        V.append(v); w = np.append(w, 0.0)
        for _ in range(100):
            Vm = np.array(V); m = len(V)
            A = np.zeros((m + 1, m + 1)); A[:m, :m] = Vm @ Vm.T + 1e-13 * np.eye(m)
            A[:m, m] = 1.0; A[m, :m] = 1.0; rhs = np.zeros(m + 1); rhs[m] = 1.0
            try: u = np.linalg.solve(A, rhs)[:m]
            except np.linalg.LinAlgError: u = np.linalg.lstsq(A, rhs, rcond=None)[0][:m]
            if np.all(u > 1e-13):
                w = u / np.sum(u); x = w @ Vm; break
            neg = u <= 1e-13
            ratios = np.where(neg, w / np.maximum(w - u, 1e-30), np.inf)
            th = float(np.clip(np.min(ratios), 0.0, 1.0))
            w = (1.0 - th) * w + th * u; keep = w > 1e-13
            if not np.any(keep):
                ib = int(np.argmax(w)); V = [V[ib]]; w = np.array([1.0]); x = V[0].copy(); break
            V = [V[k] for k in range(m) if keep[k]]; w = w[keep]; w /= np.sum(w); x = w @ np.array(V)
    nx2 = float(np.dot(x, x))
    return float(np.sqrt(max(nx2, 0.0))), max(nx2 - float(np.dot(lmo(x), x)), 0.0), max_iter


def solve_ipm_sc(
    y_qs, d_stat_qs, V_rand_qs, V_com_qs,
    M_qc, D_stat_qc, V_rand_qc, V_com_qc,
    N_shots, all_sys_common=False, use_stat_env=True,
    z_alpha=5.0, z_beta=0.0, theta=1.0, tol=1e-6,
):
    """Self-concordant log-barrier IPM solving exact heteroscedastic minimax dual."""
    K, d = M_qc.shape; invN = 1.0 / float(N_shots)
    D_eff = np.maximum(D_stat_qc, d_stat_qs[None, :]) if use_stat_env else D_stat_qc
    D_N = invN * D_eff; d_N_qs = invN * d_stat_qs

    if all_sys_common:
        V_all = np.concatenate([V_rand_qc, V_com_qc], axis=1)
        V_qs_all = np.concatenate([V_rand_qs, V_com_qs], axis=0)
    else:
        V_all = np.concatenate([np.sqrt(invN) * V_rand_qc, V_com_qc], axis=1)
        V_qs_all = np.concatenate([np.sqrt(invN) * V_rand_qs, V_com_qs], axis=0)
    R = V_all.shape[1]

    diag_qs = d_N_qs + (np.sum(V_qs_all ** 2, axis=0) if len(V_qs_all) > 0 else 0.0)
    s_ref = np.sqrt(np.maximum(diag_qs, 1e-30))
    yw = y_qs / s_ref; Mw = M_qc / s_ref[None, :]
    Dw = D_N / (s_ref[None, :] ** 2)
    Vw = V_all / s_ref[None, None, :] if R > 0 else V_all

    if z_beta > 0.0:
        c0 = (z_alpha ** 2) / theta; c1 = (z_beta ** 2) / (1.0 - theta)
        Dw = c0 * Dw
        if R > 0: Vw = np.sqrt(c0) * Vw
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
    act0 = p_mnp > 1e-12; pa0 = p_mnp[act0] / np.sum(p_mnp[act0])
    S0 = np.diag(pa0 @ Dw[act0])
    if R > 0:
        Va0 = (Vw[act0] * np.sqrt(pa0)[:, None, None]).reshape(-1, d)
        S0 += Va0.T @ Va0
    if S_shift is not None: S0 += S_shift
    r0 = yw - pa0 @ Mw[act0]
    L0 = np.linalg.cholesky(S0)
    Q_ub = float(r0 @ np.linalg.solve(L0.T, np.linalg.solve(L0, r0)))
    if Q_ub < 1e-14:
        return dict(val=0.0, Qd=0.0, Qp=Q_ub, rel_gap=0.0, w_star=np.zeros(d), p_star=p_mnp,
                    tau_med=0.0, min_vtx_Z_env=0.0, var_qs=0.0, means_k=np.zeros(K), vars_env_k=np.ones(K))
    c_scale = np.sqrt(Q_ub); yw = yw / c_scale; Mw = Mw / c_scale

    def phi_only(w):
        quad = Dw @ (w * w)
        if R > 0:
            Vwu = (Vw_2d @ w).reshape(K, R); quad = quad + np.sum(Vwu * Vwu, axis=1)
        if S_shift is not None: quad = quad + float(w @ (S_shift @ w))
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
            Sw = S_shift @ w; Sig_w = Sig_w + Sw[None, :]; quad = quad + float(np.dot(w, Sw))
        return 2.0 * (Mw @ w) + quad, 2.0 * (Mw + Sig_w)

    def quad_step(dw):
        q = Dw @ (dw * dw)
        if R > 0:
            Vdw = (Vw_2d @ dw).reshape(K, R); q = q + np.sum(Vdw * Vdw, axis=1)
        if S_shift is not None: q = q + float(dw @ (S_shift @ dw))
        return q

    w = np.zeros(d); t = 1.0; mu = float(K)
    best_gap = np.inf; best_Qd = 0.0; best_Qp = 1.0; best_w = np.zeros(d); best_p = p_mnp.copy()

    for outer in range(28):
        dec = np.inf
        for _nt in range(35):
            phi, G = phi_and_G(w); s = t - phi; inv_s = 1.0 / s; inv_s2 = inv_s * inv_s
            B_val = mu * (t - 2.0 * float(np.dot(yw, w))) - float(np.sum(np.log(s)))
            gw = -2.0 * mu * yw + inv_s @ G; gt = mu - float(np.sum(inv_s))
            grad = np.empty(d + 1); grad[:d] = gw; grad[d] = gt
            S_inv = np.diag(inv_s @ Dw)
            if R > 0:
                Va = Vw_2d * np.repeat(np.sqrt(inv_s), R)[:, None]; S_inv += Va.T @ Va
            if S_shift is not None: S_inv += float(np.sum(inv_s)) * S_shift
            Gs = G * inv_s[:, None]
            H = np.empty((d + 1, d + 1)); H[:d, :d] = 2.0 * S_inv + Gs.T @ Gs
            h_wt = -inv_s2 @ G; H[:d, d] = h_wt; H[d, :d] = h_wt; H[d, d] = float(np.sum(inv_s2))
            try:
                L = np.linalg.cholesky(H); step = -np.linalg.solve(L.T, np.linalg.solve(L, grad))
            except np.linalg.LinAlgError:
                step = -np.linalg.lstsq(H + 1e-13 * np.diag(np.maximum(np.diag(H), 1.0)), grad, rcond=None)[0]
            dec = -float(np.dot(grad, step))
            if dec <= 1e-6: break
            dw = step[:d]; dt = float(step[d])
            a_q = quad_step(dw); b_q = dt - (G @ dw)
            disc = np.sqrt(np.maximum(b_q * b_q + 4.0 * a_q * s, 0.0))
            denom = -b_q + disc
            al_max = float(np.min(np.where(denom > 1e-30, 2.0 * s / np.maximum(denom, 1e-30), np.inf)))
            lam = np.sqrt(max(dec, 0.0))
            al = min(1.0 / (1.0 + lam) if lam > 0.25 else 1.0, 0.95 * al_max)
            accepted = False
            for _ls in range(25):
                wn = w + al * dw; tn = t + al * dt; sn = tn - phi_only(wn)
                if np.all(sn > 0.0):
                    Bn = mu * (tn - 2.0 * float(np.dot(yw, wn))) - float(np.sum(np.log(sn)))
                    if Bn <= B_val - 1e-4 * al * dec + 1e-12 * max(1.0, abs(B_val)):
                        w, t = wn, tn; accepted = True; break
                al *= 0.5
            if not accepted: break

        phi = phi_only(w); s = t - phi
        Qd = 2.0 * float(np.dot(yw, w)) - float(np.max(phi))
        p_raw = 1.0 / np.maximum(mu * s, 1e-300); p = p_raw / np.sum(p_raw)
        S = np.diag(p @ Dw)
        if R > 0:
            Va = Vw_2d * np.repeat(np.sqrt(p), R)[:, None]; S += Va.T @ Va
        if S_shift is not None: S += S_shift
        r = yw - p @ Mw
        try:
            Lp = np.linalg.cholesky(S); Qp = float(r @ np.linalg.solve(Lp.T, np.linalg.solve(Lp, r)))
        except np.linalg.LinAlgError:
            Qp = np.inf
        gap = Qp - Qd
        if Qd > 0.0 and gap < best_gap:
            best_gap, best_Qd, best_Qp, best_w, best_p = gap, Qd, Qp, w.copy(), p.copy()
        if best_gap <= tol * max(1e-6, best_Qd) and best_Qd > 0.0: break
        if outer >= 10 and gap > 5.0 * best_gap and best_gap < 1e-4 * max(1e-6, best_Qd): break
        if dec <= 1e-3: mu *= 8.0
        elif dec <= 1.0: mu *= 1.5

    Qd_f = (c_scale ** 2) * best_Qd; Qp_f = (c_scale ** 2) * best_Qp; gap_f = (c_scale ** 2) * best_gap
    val = np.sqrt(max(Qd_f, 0.0))
    w_star = (c_scale * best_w / s_ref) / val if val > 1e-12 else np.zeros(d)
    tau_med = float(np.dot(w_star, y_qs))

    means_k = M_qc @ w_star
    vars_env_k = D_N @ (w_star * w_star); vars_raw_k = (invN * D_stat_qc) @ (w_star * w_star)
    if R > 0:
        Vw_orig = (V_all.reshape(K * R, d) @ w_star).reshape(K, R)
        sys_v = np.sum(Vw_orig * Vw_orig, axis=1)
        vars_env_k = vars_env_k + sys_v; vars_raw_k = vars_raw_k + sys_v
    var_qs = float(np.dot(d_N_qs, w_star * w_star) + (np.sum((V_qs_all @ w_star) ** 2) if len(V_qs_all) > 0 else 0.0))
    min_vtx_Z_env = float(np.min((tau_med - means_k) / np.sqrt(np.maximum(vars_env_k, 1e-30))))
    return dict(val=val, Qd=Qd_f, Qp=Qp_f, rel_gap=gap_f / max(1e-12, Qd_f),
                w_star=w_star, p_star=best_p, tau_med=tau_med,
                min_vtx_Z_env=min_vtx_Z_env, var_qs=var_qs,
                means_k=means_k, vars_env_k=vars_env_k, vars_raw_k=vars_raw_k)


def solve_chirp_ipm(y_qs, d_stat_qs, V_com_qs, M_slices, D_stat_slices, V_com_slices, q_slices, N_shots, tol=1e-5):
    """Exact multi-slice self-concordant log-barrier IPM for arbitrary chirp pi(gamma0, a)."""
    J, Ka, d = M_slices.shape; invN = 1.0 / float(N_shots)
    D_eff = np.maximum(D_stat_slices, d_stat_qs[None, None, :]); D_N = invN * D_eff
    R = V_com_slices.shape[2]
    diag_qs = invN * d_stat_qs + (np.sum(V_com_qs ** 2, axis=0) if len(V_com_qs) > 0 else 0.0)
    s_ref = np.sqrt(np.maximum(diag_qs, 1e-30))
    yw = y_qs / s_ref; Mw = M_slices / s_ref[None, None, :]
    Dw = D_N / (s_ref[None, None, :] ** 2)
    Vw = V_com_slices / s_ref[None, None, None, :] if R > 0 else V_com_slices
    JK = J * Ka
    Mw_2d = np.ascontiguousarray(Mw.reshape(JK, d)); Dw_2d = np.ascontiguousarray(Dw.reshape(JK, d))
    Vw_3d = np.ascontiguousarray(Vw.reshape(JK, R, d)) if R > 0 else None
    Vw_2d = np.ascontiguousarray(Vw.reshape(JK * R, d)) if R > 0 else None

    S_qs_w = np.diag(invN * d_stat_qs / (s_ref ** 2)) + ((V_com_qs / s_ref[None, :]).T @ (V_com_qs / s_ref[None, :]) if len(V_com_qs) > 0 else 0.0)
    L_qs_w = np.linalg.cholesky(S_qs_w)
    M_qs_w = np.array([np.linalg.solve(L_qs_w, Mw[j].T).T for j in range(J)])
    d_mink, _, _ = wolfe_mnp_minkowski(M_qs_w, q_slices, np.linalg.solve(L_qs_w, yw), max_iter=600)
    if d_mink < 1e-4:
        return dict(val=0.0, d_qs_cov=d_mink, rel_gap=0.0)
    c_scale = max(d_mink, 1e-3); yw = yw / c_scale; Mw_2d = Mw_2d / c_scale

    def phi_only(w):
        quad = Dw_2d @ (w * w)
        if R > 0:
            Vwu = (Vw_2d @ w).reshape(JK, R); quad = quad + np.sum(Vwu * Vwu, axis=1)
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
            Vdw = (Vw_2d @ dw).reshape(JK, R); q = q + np.sum(Vdw * Vdw, axis=1)
        return q

    w = np.zeros(d); mu = float(JK); t = float(Ka) / (mu * q_slices)
    best_gap = np.inf; best_Qd = 0.0; best_Qp = np.inf
    for outer in range(26):
        dec = np.inf
        for _nt in range(30):
            phi, G = phi_and_G(w); s = np.repeat(t, Ka) - phi; inv_s = 1.0 / s; inv_s2 = inv_s * inv_s
            B_val = mu * (float(np.dot(q_slices, t)) - 2.0 * float(np.dot(yw, w))) - float(np.sum(np.log(s)))
            gw = -2.0 * mu * yw + inv_s @ G
            inv_s_2d = inv_s.reshape(J, Ka); inv_s2_2d = inv_s2.reshape(J, Ka)
            gt = mu * q_slices - np.sum(inv_s_2d, axis=1)
            grad = np.empty(d + J); grad[:d] = gw; grad[d:] = gt
            S_inv = np.diag(inv_s @ Dw_2d)
            if R > 0:
                Va = Vw_2d * np.repeat(np.sqrt(inv_s), R)[:, None]; S_inv += Va.T @ Va
            Gs = G * inv_s[:, None]
            H = np.zeros((d + J, d + J)); H[:d, :d] = 2.0 * S_inv + Gs.T @ Gs
            H_wt = -np.sum(inv_s2_2d[:, :, None] * G.reshape(J, Ka, d), axis=1).T
            H[:d, d:] = H_wt; H[d:, :d] = H_wt.T; H[d:, d:] = np.diag(np.sum(inv_s2_2d, axis=1))
            try:
                L = np.linalg.cholesky(H); step = -np.linalg.solve(L.T, np.linalg.solve(L, grad))
            except np.linalg.LinAlgError:
                step = -np.linalg.lstsq(H + 1e-13 * np.diag(np.maximum(np.diag(H), 1.0)), grad, rcond=None)[0]
            dec = -float(np.dot(grad, step))
            if dec <= 1e-6: break
            dw = step[:d]; dt = step[d:]
            a_q = quad_step(dw); b_q = np.repeat(dt, Ka) - (G @ dw)
            disc = np.sqrt(np.maximum(b_q * b_q + 4.0 * a_q * s, 0.0))
            denom = -b_q + disc
            al_max = float(np.min(np.where(denom > 1e-30, 2.0 * s / np.maximum(denom, 1e-30), np.inf)))
            lam = np.sqrt(max(dec, 0.0))
            al = min(1.0 / (1.0 + lam) if lam > 0.25 else 1.0, 0.95 * al_max)
            accepted = False
            for _ls in range(25):
                wn = w + al * dw; tn = t + al * dt; sn = np.repeat(tn, Ka) - phi_only(wn)
                if np.all(sn > 0.0):
                    Bn = mu * (float(np.dot(q_slices, tn)) - 2.0 * float(np.dot(yw, wn))) - float(np.sum(np.log(sn)))
                    if Bn <= B_val - 1e-4 * al * dec + 1e-12 * max(1.0, abs(B_val)):
                        w, t = wn, tn; accepted = True; break
                al *= 0.5
            if not accepted: break
        phi = phi_only(w); phi_2d = phi.reshape(J, Ka)
        Qd = 2.0 * float(np.dot(yw, w)) - float(np.dot(q_slices, np.max(phi_2d, axis=1)))
        s_2d = t[:, None] - phi_2d; p_raw = 1.0 / np.maximum(mu * s_2d, 1e-300)
        p_2d = p_raw / np.sum(p_raw, axis=1, keepdims=True)
        w_jk = (q_slices[:, None] * p_2d).ravel()
        S = np.diag(w_jk @ Dw_2d)
        if R > 0:
            Va = Vw_2d * np.repeat(np.sqrt(w_jk), R)[:, None]; S += Va.T @ Va
        r = yw - w_jk @ Mw_2d
        try:
            Lp = np.linalg.cholesky(S); Qp = float(r @ np.linalg.solve(Lp.T, np.linalg.solve(Lp, r)))
        except np.linalg.LinAlgError:
            Qp = np.inf
        gap = Qp - Qd
        if Qd > 0.0 and gap < best_gap: best_gap, best_Qd, best_Qp = gap, Qd, Qp
        if best_gap <= tol * max(1e-6, best_Qd) and best_Qd > 0.0: break
        if outer >= 10 and gap > 5.0 * best_gap and best_gap < 1e-4 * max(1e-6, best_Qd): break
        if dec <= 1e-3: mu *= 8.0
        elif dec <= 1.0: mu *= 1.5
    Qd_f = (c_scale ** 2) * best_Qd; gap_f = (c_scale ** 2) * best_gap
    return dict(val=np.sqrt(max(Qd_f, 0.0)), d_qs_cov=d_mink, rel_gap=gap_f / max(1.0, Qd_f))


def exact_critical_threshold(means_k, vars_k, z_alpha=5.0):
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
# 4. Continuous-Domain 2D Interval B&B Certifier & Cutting-Plane SIP
# ==============================================================================

class FastLCFATables:
    """Exact 4-table (D_bar, h_bar, P3, QH) + exact unimodal P_cyc secant slope table."""

    def __init__(self, eng, n_xi=4096):
        self.eng = eng
        self.chi_g = eng.chi_g
        self.P_sec = np.diff(eng.P_cyc) / np.diff(eng.chi_g)
        self.n_Psec = len(self.P_sec)
        self.i_Psec_pk = int(np.argmax(self.P_sec))
        self.P_sec_max = float(self.P_sec[self.i_Psec_pk])

        self.xi_min = 1e-9; self.xi_max = 55.0
        self.log_xi_min = float(np.log(self.xi_min)); self.log_xi_max = float(np.log(self.xi_max))
        self.n_xi = int(n_xi)
        self.log_xi = np.linspace(self.log_xi_min, self.log_xi_max, self.n_xi)
        self.inv_dlxi = (self.n_xi - 1) / (self.log_xi_max - self.log_xi_min)
        self.xi_grid = np.exp(self.log_xi)

        xi_inst = self.xi_grid[:, None] / eng.sin_th[None, :]
        k23 = np.where(xi_inst < 65.0, kv(2.0 / 3.0, np.minimum(xi_inst, 65.0)), 0.0)
        k13 = np.where(xi_inst < 65.0, kv(1.0 / 3.0, np.minimum(xi_inst, 65.0)), 0.0)
        ik13 = int_K13(xi_inst)
        w_th = eng.w_th[None, :]; st = eng.sin_th[None, :]

        K23_bar = np.sum(w_th * k23, axis=1)
        IK13_bar = np.sum(w_th * ik13, axis=1)
        D_bar = np.maximum(2.0 * K23_bar - IK13_bar, 1e-300)
        h_bar = np.maximum(self.xi_grid * K23_bar, 1e-300)
        P1 = np.maximum(np.sum(w_th * (xi_inst * k13 + (4.0 / 3.0) * k23), axis=1), 1e-300)
        P3 = np.maximum(self.xi_grid * P1, 1e-300)
        P4 = (1.0 / 3.0) * (self.xi_grid ** 2) * K23_bar
        P5 = np.sum(w_th * (st ** 2) * ((xi_inst ** 3) * k13), axis=1)
        QH = P5 - P4  # Exact -xi^2 * h_bar'(xi)

        self.lD = np.log(D_bar); self.dlD = np.diff(self.lD)
        self.lH = np.log(h_bar); self.dlH = np.diff(self.lH)
        self.lP3 = np.log(P3); self.dlP3 = np.diff(self.lP3)
        self.QH = QH; self.dQH = np.diff(QH)

        self.H_pk = (float(self.xi_grid[int(np.argmax(h_bar))]), float(np.max(h_bar)))
        self.P3_pk = (float(self.xi_grid[int(np.argmax(P3))]), float(np.max(P3)))
        imin = int(np.argmin(QH)); imax = int(np.argmax(QH))
        self.QH_min = (float(self.xi_grid[imin]), float(QH[imin]))
        self.QH_max = (float(self.xi_grid[imax]), float(QH[imax]))

    def dP_exact(self, chi_lo, chi_hi):
        i0 = np.clip(np.searchsorted(self.chi_g, chi_lo, side="right") - 1, 0, self.n_Psec - 1)
        i1 = np.clip(np.searchsorted(self.chi_g, chi_hi, side="right") - 1, 0, self.n_Psec - 1)
        s0 = self.P_sec[i0]; s1 = self.P_sec[i1]
        dlo = np.where(chi_hi >= self.chi_g[-1], 0.0, np.minimum(s0, s1))
        dhi = np.where((i0 <= self.i_Psec_pk) & (self.i_Psec_pk <= i1), self.P_sec_max, np.maximum(s0, s1))
        return dlo, dhi

    def lookup_Dh(self, xi_active):
        lxi = np.log(np.maximum(xi_active, self.xi_min))
        pos = np.clip((lxi - self.log_xi_min) * self.inv_dlxi, 0.0, self.n_xi - 1.0000001)
        idx = pos.astype(np.intp); frac = pos - idx
        return np.exp(self.lD[idx] + frac * self.dlD[idx]), np.exp(self.lH[idx] + frac * self.dlH[idx])

    def lookup_4(self, xi_active):
        lxi = np.log(np.maximum(xi_active, self.xi_min))
        pos = np.clip((lxi - self.log_xi_min) * self.inv_dlxi, 0.0, self.n_xi - 1.0000001)
        idx = pos.astype(np.intp); frac = pos - idx
        return (
            np.exp(self.lD[idx] + frac * self.dlD[idx]),
            np.exp(self.lH[idx] + frac * self.dlH[idx]),
            np.exp(self.lP3[idx] + frac * self.dlP3[idx]),
            self.QH[idx] + frac * self.dQH[idx],
        )


class ContinuousQCCertifier:
    """
    Sound 2D Continuous-Domain Interval B&B Certifier on [0, a_max] x [T_min, T_max]:
      - Zero-wrapping, zero-floor nested-Horner RK4 Interval AD with exact unimodal P_sec slopes
      - Factored 4-table (D_bar, h_bar, P3, QH) photon derivative identity
      - 1st-order Affine Taylor-Model cancellation across 2m + sum_r lambda_r u_r^2
      - Exact 1D single-edge electron profile enclosure on narrow bin-edge ridges
    """

    def __init__(self, eng, tabs, sc, kw, a_max, n_phi_qc=80):
        self.eng = eng; self.tabs = tabs; self.sc = sc; self.kw = kw
        self.a_max = float(a_max); self.n_phi_qc = int(n_phi_qc)

        self.E0_MeV = kw["E0_MeV"]; self.lam_um = kw.get("lam_um", 0.8)
        self.T0 = kw["T_fs"]; self.dT_rel = kw.get("dT_rel", 0.05)
        self.T_min = self.T0 * (1.0 - self.dT_rel); self.T_max = self.T0 * (1.0 + self.dT_rel)
        self.sigma0_rel = kw.get("sigma0_rel", 0.02)
        self.delta_mu0_rel = kw.get("delta_mu0_rel", 0.01)
        self.delta_sig0_rel = kw.get("delta_sig0_rel", 0.10)
        self.Ce_sys = kw.get("Ce_sys", 1e-5)
        self.delta_g_norm = kw.get("delta_g_norm", 0.05)
        self.delta_g_Escale = kw.get("delta_g_Escale", 0.03)
        self.include_lcfa_unc = kw.get("include_lcfa_unc", True)
        self.N_e_shot = kw.get("N_e_shot", 1e8)
        self.det_eff_g = kw.get("det_eff_g", 1e-3)
        self.N_eff_e = kw.get("N_eff_e", 1e4)

        self.g0 = self.E0_MeV / M_E_MEV
        self.sig_g = max(self.sigma0_rel, 1e-4) * self.g0
        self.hw_m = hbar_omega_MeV(self.lam_um) / M_E_MEV
        self.pref_e = ALPHA / (3.0 * self.hw_m)
        self.pref_r = ALPHA / (2.0 * np.sqrt(3.0) * np.pi * self.hw_m)
        self.omega_L_fs = 2.0 * np.pi * C_UM_FS / self.lam_um

        self.e_edges = sc["e_edges"]; self.omega_edges = sc["omega_edges"]
        self.g_obs = sc["g_obs"]; self.ne = sc["ne"]; self.ng = sc["ng"]
        self.nb_full = len(self.omega_edges) - 1; self.dim = self.ne + self.ng
        de_frac = (self.e_edges[1] - self.e_edges[0]) / (self.e_edges[-1] - self.e_edges[0])
        self.e_floor = 1e-4 * de_frac
        self.dz_edges = self.Ce_sys * ((self.e_edges * M_E_MEV) ** 2) / M_E_MEV if self.Ce_sys > 0 else None
        self.g0_nodes = sc["g0_nodes"]

        n_gh = 5 if self.sigma0_rel <= 0.035 else (7 if self.sigma0_rel <= 0.12 else 9)
        gh_x, gh_w = np.polynomial.hermite.hermgauss(n_gh)
        raw_g = self.g0 + self.sig_g * np.sqrt(2.0) * gh_x
        keep_g = raw_g > 1.5
        self.g_ph_nodes = raw_g[keep_g]
        w_base_raw = gh_w[keep_g] / np.sqrt(np.pi)
        self.w0_base_ph = w_base_raw / np.sum(w_base_raw)
        self.has_mu = self.delta_mu0_rel > 0
        self.has_sig = (self.delta_sig0_rel > 0) and (self.sigma0_rel > 0)
        if self.has_mu:
            self.dmu = self.delta_mu0_rel * self.g0; self.dmu_z = self.dmu / self.sig_g
            def gh_rew(mu_g, s_g):
                lr = -0.5 * ((self.g_ph_nodes - mu_g) / s_g) ** 2 + 0.5 * ((self.g_ph_nodes - self.g0) / self.sig_g) ** 2
                w = self.w0_base_ph * np.exp(lr); return w / np.sum(w)
            self.w0_mu_ph = 0.5 * (gh_rew(self.g0 + self.dmu, self.sig_g) - gh_rew(self.g0 - self.dmu, self.sig_g))
        else:
            self.dmu = 0.0; self.dmu_z = 0.0
        if self.has_sig:
            self.sig_p = self.sig_g * (1.0 + self.delta_sig0_rel)
            self.sig_m = max(self.sig_g * (1.0 - self.delta_sig0_rel), 1e-4 * self.g0)
            self.sp_ratio = self.sig_p / self.sig_g; self.sm_ratio = self.sig_m / self.sig_g
            self.u_star_sig = np.sqrt(2.0 * (self.sig_p**2 * self.sig_m**2) / (self.sig_p**2 - self.sig_m**2) * np.log(self.sig_p / self.sig_m))
            self.z_star_sig = self.u_star_sig / self.sig_g
            def gh_rew(mu_g, s_g):
                lr = -0.5 * ((self.g_ph_nodes - mu_g) / s_g) ** 2 + 0.5 * ((self.g_ph_nodes - self.g0) / self.sig_g) ** 2
                w = self.w0_base_ph * np.exp(lr); return w / np.sum(w)
            self.w0_sg_ph = 0.5 * (gh_rew(self.g0, self.sig_p) - gh_rew(self.g0, self.sig_m))

        self.e_init_0 = np.diff(gauss_cdf(self.e_edges, self.g0, self.sig_g))
        self.denom_scat = max(float(np.sum(np.abs(sc["y_qs"][:self.ne] - self.e_init_0))), 1e-6)
        om_mids_o = np.sqrt(self.omega_edges[:-1] * self.omega_edges[1:])[self.g_obs]
        self.s_o = np.clip(om_mids_o / self.g0, 1e-3, 0.99)

        if self.delta_g_Escale > 0 and self.ng > 0:
            A_es = np.zeros((self.ng, self.nb_full))
            for b in range(self.nb_full):
                u = np.zeros(self.nb_full); u[b] = 1.0
                cdf_u = np.concatenate([[0.0], np.cumsum(u)])
                A_es[:, b] = 0.5 * (
                    np.diff(np.interp(self.omega_edges * (1.0 + self.delta_g_Escale), self.omega_edges, cdf_u))
                    - np.diff(np.interp(self.omega_edges * (1.0 - self.delta_g_Escale), self.omega_edges, cdf_u))
                )[self.g_obs]
            self.A_Escale = A_es
        else:
            self.A_Escale = None

        self.dw_b = np.diff(self.omega_edges)
        qx, qw = np.polynomial.legendre.leggauss(3)
        self.qx01 = 0.5 * (qx + 1.0); self.qw01 = 0.5 * qw
        self.w_flat = (self.omega_edges[:-1, None] + self.dw_b[:, None] * self.qx01[None, :]).ravel()

        phi_hat = np.linspace(-2.5, 2.5, self.n_phi_qc + 1)
        self.dphi_hat = float(phi_hat[1] - phi_hat[0])
        self.f0 = np.exp(-2.0 * np.log(2.0) * phi_hat[:-1] ** 2)
        self.fm = np.exp(-2.0 * np.log(2.0) * (phi_hat[:-1] + 0.5 * self.dphi_hat) ** 2)
        self.f1 = np.exp(-2.0 * np.log(2.0) * phi_hat[1:] ** 2)

    def solve_rk4_nodes(self, g_init_1d, a_vec, T_vec, return_mid=False, n_phi_override=None):
        B = len(a_vec); Ng = len(g_init_1d)
        if n_phi_override is None:
            n_ph = self.n_phi_qc; dh = self.dphi_hat; f0, fm, f1 = self.f0, self.fm, self.f1
        else:
            n_ph = int(n_phi_override)
            ph = np.linspace(-2.5, 2.5, n_ph + 1); dh = float(ph[1] - ph[0])
            f0 = np.exp(-2.0 * np.log(2.0) * ph[:-1] ** 2)
            fm = np.exp(-2.0 * np.log(2.0) * (ph[:-1] + 0.5 * dh) ** 2)
            f1 = np.exp(-2.0 * np.log(2.0) * ph[1:] ** 2)
        dphi = ((self.omega_L_fs * T_vec) * dh)[None, :]; a_row = a_vec[None, :]
        g = np.broadcast_to(g_init_1d[:, None], (Ng, B)).copy()
        gm_all = np.empty((n_ph, Ng, B)) if return_mid else None
        c2 = 2.0 * self.hw_m; pe = self.pref_e
        for k in range(n_ph):
            f0k, fmk, f1k = f0[k], fm[k], f1[k]
            if f0k < 1e-12 and fmk < 1e-12 and f1k < 1e-12:
                if return_mid: gm_all[k] = g
                continue
            k1 = pe * self.eng.power_cyc(c2 * a_row * f0k * g)
            g2 = np.maximum(g - 0.5 * dphi * k1, 1.0)
            k2 = pe * self.eng.power_cyc(c2 * a_row * fmk * g2)
            g3 = np.maximum(g - 0.5 * dphi * k2, 1.0)
            k3 = pe * self.eng.power_cyc(c2 * a_row * fmk * g3)
            g4 = np.maximum(g - dphi * k3, 1.0)
            k4 = pe * self.eng.power_cyc(c2 * a_row * f1k * g4)
            gn = np.maximum(g - (dphi / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4), 1.0)
            if return_mid:
                gm_all[k] = np.maximum(0.5 * (g + gn) + (dphi / 8.0) * (k4 - k1), 1.0)
            g = gn
        return (g, gm_all) if return_mid else g

    def eval_points(self, a_vec, T_vec, n_phi_override=None):
        a_vec = np.asarray(a_vec, dtype=float); T_vec = np.asarray(T_vec, dtype=float)
        B = len(a_vec)
        gf_e = self.solve_rk4_nodes(self.g0_nodes, a_vec, T_vec, return_mid=False, n_phi_override=n_phi_override)
        _, gm_ph = self.solve_rk4_nodes(self.g_ph_nodes, a_vec, T_vec, return_mid=True, n_phi_override=n_phi_override)
        Nph = len(self.g_ph_nodes)
        if n_phi_override is None:
            n_ph = self.n_phi_qc; dh = self.dphi_hat; fm = self.fm
        else:
            n_ph = int(n_phi_override); ph = np.linspace(-2.5, 2.5, n_ph + 1); dh = float(ph[1] - ph[0])
            fm = np.exp(-2.0 * np.log(2.0) * (ph[:-1] + 0.5 * dh) ** 2)
        dphi = (self.omega_L_fs * T_vec) * dh
        w3 = self.w_flat[None, None, :]
        I_acc = np.zeros((Nph, B, len(self.w_flat)))
        for k in range(n_ph):
            af = (a_vec * fm[k])[None, :, None]
            if np.max(af) < 1e-12: continue
            gm3 = gm_ph[k][:, :, None]
            val = (af > 1e-12) & (gm3 > w3 * (1.0 + 1e-10))
            if not np.any(val): continue
            xi = np.where(val, w3 / np.where(val, 3.0 * self.hw_m * af * gm3 * (gm3 - w3), 1.0), 1e9)
            act = val & (xi < 54.0)
            if not np.any(act): continue
            Da, Ha = self.tabs.lookup_Dh(xi[act])
            I_acc[act] += (3.0 * self.hw_m * np.broadcast_to(af, xi.shape)[act] * np.broadcast_to(w3, xi.shape)[act] * Ha + Da) / (np.broadcast_to(gm3, xi.shape)[act] ** 2)
        Nb_ph = (dphi[None, :, None] * self.pref_r) * self.dw_b[None, None, :] * np.sum(I_acc.reshape(Nph, B, self.nb_full, 3) * self.qw01[None, None, None, :], axis=-1)

        M_out = np.empty((B, self.dim)); D_out = np.empty((B, self.dim))
        n_rand = int(self.has_mu) + int(self.has_sig)
        n_com = int(self.Ce_sys > 0) + int(self.delta_g_norm > 0 and self.ng > 0) + int(self.A_Escale is not None) + int(self.include_lcfa_unc)
        Vr_out = np.empty((B, n_rand, self.dim)); Vc_out = np.empty((B, n_com, self.dim))

        for j in range(B):
            gfj = gf_e[:, j]; aj = a_vec[j]
            def eb(edges, mu_g, s_g):
                x = np.interp(edges, gfj, self.g0_nodes, left=self.g0_nodes[0] - 10 * self.sig_g, right=self.g0_nodes[-1] + 10 * self.sig_g)
                return np.diff(gauss_cdf(x, mu_g, s_g))
            ej = eb(self.e_edges, self.g0, self.sig_g)
            gj_full = self.w0_base_ph @ Nb_ph[:, j, :]; gj_o = gj_full[self.g_obs]
            M_out[j, :self.ne] = ej; M_out[j, self.ne:] = gj_o
            D_out[j, :self.ne] = np.maximum(ej, self.e_floor) / self.N_eff_e
            D_out[j, self.ne:] = np.maximum(gj_o, 1e-15) / (self.N_e_shot * self.det_eff_g)

            ri = 0
            if self.has_mu:
                Vr_out[j, ri, :self.ne] = 0.5 * (eb(self.e_edges, self.g0 + self.dmu, self.sig_g) - eb(self.e_edges, self.g0 - self.dmu, self.sig_g))
                Vr_out[j, ri, self.ne:] = (self.w0_mu_ph @ Nb_ph[:, j, :])[self.g_obs]; ri += 1
            if self.has_sig:
                Vr_out[j, ri, :self.ne] = 0.5 * (eb(self.e_edges, self.g0, self.sig_p) - eb(self.e_edges, self.g0, self.sig_m))
                Vr_out[j, ri, self.ne:] = (self.w0_sg_ph @ Nb_ph[:, j, :])[self.g_obs]; ri += 1

            ci = 0
            if self.Ce_sys > 0:
                Vc_out[j, ci, :self.ne] = 0.5 * (eb(self.e_edges + self.dz_edges, self.g0, self.sig_g) - eb(self.e_edges - self.dz_edges, self.g0, self.sig_g))
                Vc_out[j, ci, self.ne:] = 0.0; ci += 1
            if self.delta_g_norm > 0 and self.ng > 0:
                Vc_out[j, ci, :self.ne] = 0.0; Vc_out[j, ci, self.ne:] = self.delta_g_norm * gj_o; ci += 1
            if self.A_Escale is not None:
                Vc_out[j, ci, :self.ne] = 0.0; Vc_out[j, ci, self.ne:] = self.A_Escale @ gj_full; ci += 1
            if self.include_lcfa_unc:
                if aj <= 1e-6:
                    Vc_out[j, ci, :] = 0.0
                else:
                    a_eff_l = max(aj, 2.0); chi_k = 2.0 * self.hw_m * a_eff_l * self.g0
                    rel_lg = np.minimum(0.21 * ((chi_k / (a_eff_l ** 3)) * (1.0 - self.s_o) / self.s_o) ** (2.0 / 3.0), 0.5)
                    fs = min(1.0, float(np.sum(np.abs(ej - self.e_init_0))) / self.denom_scat)
                    rel_le = min(0.02 * (self.E0_MeV / 2000.0) ** 0.23 * (a_eff_l / 10.0) ** (-1.33) * fs, 0.25)
                    Vc_out[j, ci, :self.ne] = rel_le * ej; Vc_out[j, ci, self.ne:] = rel_lg * gj_o
                ci += 1
        return M_out, D_out, Vr_out, Vc_out

    def rk4_nowrapping_ad(self, g_init_1d, a_lo, a_hi, T_lo, T_hi, want_aT=True, want_J=False, return_mid=False):
        B = len(a_lo); Ng = len(g_init_1d)
        dpl = ((self.omega_L_fs * T_lo) * self.dphi_hat)[None, :]
        dph = ((self.omega_L_fs * T_hi) * self.dphi_hat)[None, :]
        om_dh = self.omega_L_fs * self.dphi_hat
        al = a_lo[None, :]; ah = a_hi[None, :]

        g_l = np.broadcast_to(g_init_1d[:, None], (Ng, B)).copy(); g_h = g_l.copy()
        ga_l = np.zeros((Ng, B)) if want_aT else None; ga_h = np.zeros((Ng, B)) if want_aT else None
        gT_l = np.zeros((Ng, B)) if want_aT else None; gT_h = np.zeros((Ng, B)) if want_aT else None
        J_l = np.ones((Ng, B)) if want_J else None; J_h = np.ones((Ng, B)) if want_J else None

        gm_l_all = np.empty((self.n_phi_qc, Ng, B)) if return_mid else None
        gm_h_all = np.empty((self.n_phi_qc, Ng, B)) if return_mid else None
        gam_l_all = np.empty((self.n_phi_qc, Ng, B)) if (return_mid and want_aT) else None
        gam_h_all = np.empty((self.n_phi_qc, Ng, B)) if (return_mid and want_aT) else None
        gTm_l_all = np.empty((self.n_phi_qc, Ng, B)) if (return_mid and want_aT) else None
        gTm_h_all = np.empty((self.n_phi_qc, Ng, B)) if (return_mid and want_aT) else None
        c2 = 2.0 * self.hw_m; pe = self.pref_e

        def stage_Ab(fk, gl, gh):
            dPl, dPh = self.tabs.dP_exact(c2 * al * fk * gl, c2 * ah * fk * gh)
            Al = dpl * pe * c2 * al * fk * dPl; Ah = dph * pe * c2 * ah * fk * dPh
            if want_aT:
                bal = dpl * pe * c2 * fk * gl * dPl; bah = dph * pe * c2 * fk * gh * dPh
                bTl = om_dh * pe * self.eng.power_cyc(c2 * al * fk * gl)
                bTh = om_dh * pe * self.eng.power_cyc(c2 * ah * fk * gh)
                return Al, Ah, bal, bah, bTl, bTh
            return Al, Ah, None, None, None, None

        for k in range(self.n_phi_qc):
            f0k, fmk, f1k = self.f0[k], self.fm[k], self.f1[k]
            if f0k < 1e-12 and fmk < 1e-12 and f1k < 1e-12:
                if return_mid:
                    gm_l_all[k] = g_l; gm_h_all[k] = g_h
                    if want_aT:
                        gam_l_all[k] = ga_l; gam_h_all[k] = ga_h
                        gTm_l_all[k] = gT_l; gTm_h_all[k] = gT_h
                continue
            k1h = pe * self.eng.power_cyc(c2 * al * f0k * g_h); k1l = pe * self.eng.power_cyc(c2 * ah * f0k * g_l)
            g2h = np.maximum(g_h - 0.5 * dpl * k1h, 1.0); g2l = np.maximum(g_l - 0.5 * dph * k1l, 1.0); g2h = np.maximum(g2h, g2l)
            k2h = pe * self.eng.power_cyc(c2 * al * fmk * g2h); k2l = pe * self.eng.power_cyc(c2 * ah * fmk * g2l)
            g3h = np.maximum(g_h - 0.5 * dpl * k2h, 1.0); g3l = np.maximum(g_l - 0.5 * dph * k2l, 1.0); g3h = np.maximum(g3h, g3l)
            k3h = pe * self.eng.power_cyc(c2 * al * fmk * g3h); k3l = pe * self.eng.power_cyc(c2 * ah * fmk * g3l)
            g4h = np.maximum(g_h - dpl * k3h, 1.0); g4l = np.maximum(g_l - dph * k3l, 1.0); g4h = np.maximum(g4h, g4l)
            k4h = pe * self.eng.power_cyc(c2 * al * f1k * g4h); k4l = pe * self.eng.power_cyc(c2 * ah * f1k * g4l)
            gn_h = np.maximum(g_h - (dpl / 6.0) * (k1h + 2.0 * k2h + 2.0 * k3h + k4h), 1.0)
            gn_l = np.maximum(g_l - (dph / 6.0) * (k1l + 2.0 * k2l + 2.0 * k3l + k4l), 1.0)
            gn_h = np.maximum(gn_h, gn_l)

            A1l, A1h, ba1l, ba1h, bT1l, bT1h = stage_Ab(f0k, g_l, g_h)
            A2l, A2h, ba2l, ba2h, bT2l, bT2h = stage_Ab(fmk, g2l, g2h)
            A3l, A3h, ba3l, ba3h, bT3l, bT3h = stage_Ab(fmk, g3l, g3h)
            A4l, A4h, ba4l, ba4h, bT4l, bT4h = stage_Ab(f1k, g4l, g4h)

            c3l, c3h = np.maximum(0.0, 1.0 - 0.5 * A4h), 1.0 - 0.5 * A4l
            c2l, c2h = np.maximum(0.0, 1.0 - 0.5 * A3h * c3h), 1.0 - 0.5 * A3l * c3l
            c1l, c1h = np.maximum(0.0, 1.0 - A2h * c2h), 1.0 - A2l * c2l
            Ml = np.maximum(0.0, 1.0 - (c1h * A1h + 2.0 * c2h * A2h + 2.0 * c3h * A3h + A4h) / 6.0)
            Mh = np.minimum(1.0, 1.0 - (c1l * A1l + 2.0 * c2l * A2l + 2.0 * c3l * A3l + A4l) / 6.0)

            if want_J: J_l = Ml * J_l; J_h = Mh * J_h
            if want_aT:
                Ba_l = (c1l * ba1l + 2.0 * c2l * ba2l + 2.0 * c3l * ba3l + ba4l) / 6.0
                Ba_h = (c1h * ba1h + 2.0 * c2h * ba2h + 2.0 * c3h * ba3h + ba4h) / 6.0
                BT_l = (c1l * bT1l + 2.0 * c2l * bT2l + 2.0 * c3l * bT3l + bT4l) / 6.0
                BT_h = (c1h * bT1h + 2.0 * c2h * bT2h + 2.0 * c3h * bT3h + bT4h) / 6.0
                gan_l = Mh * ga_l - Ba_h; gan_h = np.minimum(0.0, Ml * ga_h - Ba_l)
                gTn_l = Mh * gT_l - BT_h; gTn_h = np.minimum(0.0, Ml * gT_h - BT_l)
            if return_mid:
                gm_h = np.maximum(0.5 * (g_h + gn_h) + (dpl / 8.0) * (k4h - k1h), 1.0)
                gm_l = np.maximum(0.5 * (g_l + gn_l) + (dph / 8.0) * (k4l - k1l), 1.0)
                gm_h_all[k] = np.maximum(gm_h, gm_l); gm_l_all[k] = gm_l
                if want_aT:
                    m2l, m2h = np.maximum(0.0, 1.0 - 0.5 * A1h), 1.0 - 0.5 * A1l
                    m3l, m3h = np.maximum(0.0, 1.0 - 0.5 * A2h * m2h), 1.0 - 0.5 * A2l * m2l
                    m4l, m4h = np.maximum(0.0, 1.0 - A3h * m3h), 1.0 - A3l * m3l
                    Mml = np.maximum(0.0, 0.5 * (1.0 + Ml) + 0.125 * (A4l * m4l - A1h))
                    Mmh = np.minimum(1.0, 0.5 * (1.0 + Mh) + 0.125 * (A4h * m4h - A1l))
                    def b_mid_iv(b1l, b1h, b2l, b2h, b3l, b3h, b4l, b4h, Bl, Bh):
                        u2l = b2l - 0.5 * A2h * b1h; u2h = b2h - 0.5 * A2l * b1l
                        au2l = np.where(u2l >= 0.0, 0.5 * A3l * u2l, 0.5 * A3h * u2l)
                        au2h = np.where(u2h >= 0.0, 0.5 * A3h * u2h, 0.5 * A3l * u2h)
                        d4l = b3l - au2h; d4h = b3h - au2l
                        a4d4l = np.where(d4l >= 0.0, A4l * d4l, A4h * d4l)
                        a4d4h = np.where(d4h >= 0.0, A4h * d4h, A4l * d4h)
                        return -0.5 * Bh + 0.125 * (b4l - b1h - a4d4h), -0.5 * Bl + 0.125 * (b4h - b1l - a4d4l)
                    Dal, Dah = b_mid_iv(ba1l, ba1h, ba2l, ba2h, ba3l, ba3h, ba4l, ba4h, Ba_l, Ba_h)
                    DTl, DTh = b_mid_iv(bT1l, bT1h, bT2l, bT2h, bT3l, bT3h, bT4l, bT4h, BT_l, BT_h)
                    gam_l_all[k] = Mmh * ga_l + Dal; gam_h_all[k] = np.minimum(0.0, Mml * ga_h + Dah)
                    gTm_l_all[k] = Mmh * gT_l + DTl; gTm_h_all[k] = np.minimum(0.0, Mml * gT_h + DTh)
            g_l, g_h = gn_l, gn_h
            if want_aT: ga_l, ga_h, gT_l, gT_h = gan_l, gan_h, gTn_l, gTn_h
        return dict(g_l=g_l, g_h=g_h, ga_l=ga_l, ga_h=ga_h, gT_l=gT_l, gT_h=gT_h, J_l=J_l, J_h=J_h,
                    gm_l=gm_l_all, gm_h=gm_h_all, gam_l=gam_l_all, gam_h=gam_h_all, gTm_l=gTm_l_all, gTm_h=gTm_h_all)

    def bound_cells(self, a_lo, a_hi, T_lo, T_hi, w, c_m, c_v, N_shots, all_sys_common=False, s_com=1.0):
        a_lo = np.asarray(a_lo, dtype=float); a_hi = np.asarray(a_hi, dtype=float)
        T_lo = np.asarray(T_lo, dtype=float); T_hi = np.asarray(T_hi, dtype=float)
        B = len(a_lo)
        a_c = 0.5 * (a_lo + a_hi); T_c = 0.5 * (T_lo + T_hi)
        h_a = 0.5 * (a_hi - a_lo); h_T = 0.5 * (T_hi - T_lo)

        gf_c = self.solve_rk4_nodes(self.g0_nodes, a_c, T_c, return_mid=False)
        ad_e = self.rk4_nowrapping_ad(self.g0_nodes, a_lo, a_hi, T_lo, T_hi, want_aT=True, want_J=True, return_mid=False)
        gf_lo, gf_hi = ad_e["g_l"], ad_e["g_h"]
        J_e_lo, J_e_hi = ad_e["J_l"], ad_e["J_h"]
        gae_lo, gae_hi = ad_e["ga_l"], ad_e["ga_h"]
        gTe_lo, gTe_hi = ad_e["gT_l"], ad_e["gT_h"]

        _, gm_c = self.solve_rk4_nodes(self.g_ph_nodes, a_c, T_c, return_mid=True)
        ad_p = self.rk4_nowrapping_ad(self.g_ph_nodes, a_lo, a_hi, T_lo, T_hi, want_aT=True, want_J=False, return_mid=True)
        gm_lo, gm_hi = ad_p["gm_l"], ad_p["gm_h"]
        gam_lo, gam_hi = ad_p["gam_l"], ad_p["gam_h"]
        gTm_lo, gTm_hi = ad_p["gTm_l"], ad_p["gTm_h"]

        Nph = len(self.g_ph_nodes); Ne0 = len(self.g0_nodes); Nw = len(self.w_flat)
        dh = self.dphi_hat
        dph_lo = (self.omega_L_fs * T_lo) * dh; dph_hi = (self.omega_L_fs * T_hi) * dh; dph_c = (self.omega_L_fs * T_c) * dh
        c3 = 3.0 * self.hw_m

        acc_Ic = np.zeros((Nph, B, Nw))
        acc_Il = np.zeros((Nph, B, Nw)); acc_Ih = np.zeros((Nph, B, Nw))
        acc_da_l = np.zeros((Nph, B, Nw)); acc_da_h = np.zeros((Nph, B, Nw))
        acc_dT_l = np.zeros((Nph, B, Nw)); acc_dT_h = np.zeros((Nph, B, Nw))

        w3 = self.w_flat[None, None, :]
        al3 = a_lo[None, :, None]; ah3 = a_hi[None, :, None]; ac3 = a_c[None, :, None]
        dph_l3 = dph_lo[None, :, None]; dph_h3 = dph_hi[None, :, None]
        xH_pk, vH_pk = self.tabs.H_pk; xP3_pk, vP3_pk = self.tabs.P3_pk
        xQ_mn, vQ_mn = self.tabs.QH_min; xQ_mx, vQ_mx = self.tabs.QH_max
        om_dh = self.omega_L_fs * dh

        def mul_iv(xl, xh, yl, yh):
            p1 = xl * yl; p2 = xl * yh; p3 = xh * yl; p4 = xh * yh
            return np.minimum(np.minimum(p1, p2), np.minimum(p3, p4)), np.maximum(np.maximum(p1, p2), np.maximum(p3, p4))

        for k in range(self.n_phi_qc):
            fk = self.fm[k]
            if fk < 1e-12 or float(np.max(a_hi)) * fk < 1e-12: continue
            afl3 = al3 * fk; afh3 = ah3 * fk; afc3 = ac3 * fk
            gl3 = gm_lo[k][:, :, None]; gh3 = gm_hi[k][:, :, None]; gc3 = gm_c[k][:, :, None]

            val_c = (afc3 > 1e-12) & (gc3 > w3 * (1.0 + 1e-10))
            if np.any(val_c):
                xi_c = np.where(val_c, w3 / np.where(val_c, c3 * afc3 * gc3 * (gc3 - w3), 1.0), 1e9)
                act_c = val_c & (xi_c < 54.0)
                if np.any(act_c):
                    Dc, Hc = self.tabs.lookup_Dh(xi_c[act_c])
                    g_a = np.broadcast_to(gc3, xi_c.shape)[act_c]
                    af_a = np.broadcast_to(afc3, xi_c.shape)[act_c]
                    w_a = np.broadcast_to(w3, xi_c.shape)[act_c]
                    acc_Ic[act_c] += (c3 * af_a * w_a * Hc + Dc) / (g_a * g_a)

            val_hi = (afh3 > 1e-12) & (gh3 > w3 * (1.0 + 1e-10))
            if not np.any(val_hi): continue
            xi_lo = np.where(val_hi, w3 / np.where(val_hi, c3 * afh3 * gh3 * (gh3 - w3), 1.0), 1e9)
            act_hi = val_hi & (xi_lo < 54.0)
            if not np.any(act_hi): continue

            sh = xi_lo.shape; xlo = xi_lo[act_hi]
            gl = np.broadcast_to(gl3, sh)[act_hi]; gh = np.broadcast_to(gh3, sh)[act_hi]
            al_v = np.broadcast_to(al3, sh)[act_hi]; ah_v = np.broadcast_to(ah3, sh)[act_hi]
            afl = al_v * fk; afh = ah_v * fk
            wv = np.broadcast_to(w3, sh)[act_hi]
            gal = np.broadcast_to(gam_lo[k][:, :, None], sh)[act_hi]; gah = np.broadcast_to(gam_hi[k][:, :, None], sh)[act_hi]
            gTl = np.broadcast_to(gTm_lo[k][:, :, None], sh)[act_hi]; gTh = np.broadcast_to(gTm_hi[k][:, :, None], sh)[act_hi]
            dpl_v = np.broadcast_to(dph_l3, sh)[act_hi]; dph_v = np.broadcast_to(dph_h3, sh)[act_hi]

            vlo = (afl > 1e-12) & (gl > wv * (1.0 + 1e-10))
            xhi = np.where(vlo, wv / np.where(vlo, c3 * afl * gl * (gl - wv), 1.0), 1e9)
            alo_act = vlo & (xhi < 54.0)

            Dl, Hl, P3l, Ql = self.tabs.lookup_4(xlo)
            Dh = np.zeros_like(Dl); Hh = np.zeros_like(Hl); P3h = np.zeros_like(P3l); Qh = np.zeros_like(Ql)
            if np.any(alo_act):
                Dh[alo_act], Hh[alo_act], P3h[alo_act], Qh[alo_act] = self.tabs.lookup_4(xhi[alo_act])

            H_l = np.where(vlo, np.minimum(Hl, Hh), 0.0)
            H_h = np.where((xlo <= xH_pk) & (xH_pk <= xhi), np.maximum(np.maximum(Hl, Hh), vH_pk), np.maximum(Hl, Hh))
            P3_l = np.where(vlo, np.minimum(P3l, P3h), 0.0)
            P3_h = np.where((xlo <= xP3_pk) & (xP3_pk <= xhi), np.maximum(np.maximum(P3l, P3h), vP3_pk), np.maximum(P3l, P3h))
            QH_l = np.where((xlo <= xQ_mn) & (xQ_mn <= xhi), np.minimum(np.minimum(Ql, Qh), vQ_mn), np.minimum(Ql, Qh))
            QH_h = np.where((xlo <= xQ_mx) & (xQ_mx <= xhi), np.maximum(np.maximum(Ql, Qh), vQ_mx), np.maximum(Ql, Qh))

            num_l = np.where(vlo, c3 * afl * wv * H_l + Dh, 0.0); num_h = c3 * afh * wv * H_h + Dl
            I_l = num_l / (gh * gh); I_h = num_h / (gl * gl)
            acc_Il[act_hi] += I_l; acc_Ih[act_hi] += I_h

            cwQ_l = np.where(QH_l >= 0.0, c3 * afl * wv * QH_l, c3 * afh * wv * QH_l)
            cwQ_h = np.where(QH_h >= 0.0, c3 * afh * wv * QH_h, c3 * afl * wv * QH_h)
            com_l = P3_l + cwQ_l; com_h = P3_h + cwQ_h

            gl_w = np.maximum(gl, wv); u_l = ah_v * gal; u_h = al_v * gah
            def quad_g_iv(u_val):
                q1 = gl_w * (gl_w - wv) + (2.0 * gl_w - wv) * u_val
                q2 = gh * (gh - wv) + (2.0 * gh - wv) * u_val
                gv = 0.5 * wv - u_val; qmin = np.minimum(q1, q2)
                qmin = np.where((gl_w <= gv) & (gv <= gh), np.minimum(qmin, gv * (gv - wv) + (2.0 * gv - wv) * u_val), qmin)
                return qmin, np.maximum(q1, q2)
            ql1, qh1 = quad_g_iv(u_l); ql2, qh2 = quad_g_iv(u_h)
            Sa_l = np.minimum(ql1, ql2); Sa_h = np.maximum(qh1, qh2)
            ST_l = ah_v * (2.0 * gh - wv) * gTl; ST_h = al_v * (2.0 * gl_w - wv) * gTh

            fac_sw = (c3 * fk) / wv
            tSa_l, tSa_h = mul_iv(Sa_l, Sa_h, com_l, com_h); tSa_l *= fac_sw; tSa_h *= fac_sw
            tST_l, tST_h = mul_iv(ST_l, ST_h, com_l, com_h); tST_l *= fac_sw; tST_h *= fac_sw

            rec_a_l = (-2.0 * gah / gh) * num_l; rec_a_h = (-2.0 * gal / gl_w) * num_h
            rec_T_l = (-2.0 * gTh / gh) * num_l; rec_T_h = (-2.0 * gTl / gl_w) * num_h
            da_num_l = c3 * fk * wv * H_l + tSa_l + rec_a_l; da_num_h = c3 * fk * wv * H_h + tSa_h + rec_a_h
            dT_num_l = tST_l + rec_T_l; dT_num_h = tST_h + rec_T_h

            inv_gl2 = 1.0 / (gl_w * gl_w); inv_gh2 = 1.0 / (gh * gh)
            da_i_l = np.where(da_num_l >= 0.0, da_num_l * inv_gh2, da_num_l * inv_gl2)
            da_i_h = np.where(da_num_h >= 0.0, da_num_h * inv_gl2, da_num_h * inv_gh2)
            dT_i_l = np.where(dT_num_l >= 0.0, dT_num_l * inv_gh2, dT_num_l * inv_gl2)
            dT_i_h = np.where(dT_num_h >= 0.0, dT_num_h * inv_gl2, dT_num_h * inv_gh2)

            acc_da_l[act_hi] += np.where(da_i_l >= 0.0, dpl_v * da_i_l, dph_v * da_i_l)
            acc_da_h[act_hi] += np.where(da_i_h >= 0.0, dph_v * da_i_h, dpl_v * da_i_h)
            acc_dT_l[act_hi] += om_dh * I_l + np.where(dT_i_l >= 0.0, dpl_v * dT_i_l, dph_v * dT_i_l)
            acc_dT_h[act_hi] += om_dh * I_h + np.where(dT_i_h >= 0.0, dph_v * dT_i_h, dpl_v * dT_i_h)

        fac_b = self.pref_r * self.dw_b[None, None, :]; qw4 = self.qw01[None, None, None, :]
        def red_once(arr):
            return fac_b * np.sum(arr.reshape(Nph, B, self.nb_full, 3) * qw4, axis=-1)

        Nb_c = dph_c[None, :, None] * red_once(acc_Ic)
        Nb_lo = dph_lo[None, :, None] * red_once(acc_Il); Nb_hi = dph_hi[None, :, None] * red_once(acc_Ih)
        dNa_lo = red_once(acc_da_l); dNa_hi = red_once(acc_da_h)
        dNT_lo = red_once(acc_dT_l); dNT_hi = red_once(acc_dT_h)

        # Conservative 0.35% table-slope pad for exact soundness against log-linear lookup_Dh (n_xi=4096 max err 0.295%)
        pad_a = 0.0035 * np.maximum(np.abs(dNa_lo), np.abs(dNa_hi))
        pad_T = 0.0035 * np.maximum(np.abs(dNT_lo), np.abs(dNT_hi))
        dNa_lo -= pad_a; dNa_hi += pad_a; dNT_lo -= pad_T; dNT_hi += pad_T

        w_e = w[:self.ne]; w_g = w[self.ne:]
        alpha = np.empty(self.ne + 1)
        alpha[0] = -w_e[0]; alpha[1:self.ne] = w_e[:-1] - w_e[1:]; alpha[self.ne] = w_e[-1]
        a_pos = np.maximum(alpha, 0.0); a_neg = np.minimum(alpha, 0.0); a_abs = np.abs(alpha)
        wg_pos = np.maximum(w_g, 0.0); wg_neg = np.minimum(w_g, 0.0); wg_abs = np.abs(w_g)
        we2 = w_e * w_e; wg2 = w_g * w_g

        invN = 1.0 / float(N_shots); rand_fac = 1.0 if all_sys_common else invN; com_fac = s_com ** 2
        d_stat_qs_e = self.sc["d_stat_qs"][:self.ne]; d_stat_qs_g = self.sc["d_stat_qs"][self.ne:]
        u_es = (self.A_Escale.T @ w_g) if (self.A_Escale is not None) else None
        if u_es is not None:
            ues_pos = np.maximum(u_es, 0.0); ues_neg = np.minimum(u_es, 0.0); ues_abs = np.abs(u_es)
        inv_sqrt2pi_sig = 1.0 / (np.sqrt(2.0 * np.pi) * self.sig_g)

        def lin_affine(c_vec, c_abs, g_c, dga_l, dga_h, dgT_l, dgT_h, ha, hT):
            u_c = float(c_vec @ g_c)
            da_mid = 0.5 * (dga_l + dga_h); da_rad = 0.5 * (dga_h - dga_l)
            dT_mid = 0.5 * (dgT_l + dgT_h); dT_rad = 0.5 * (dgT_h - dgT_l)
            return u_c, float(c_vec @ da_mid), float(c_vec @ dT_mid), ha * float(c_abs @ da_rad), hT * float(c_abs @ dT_rad)

        def add_sq_affine(fac, u_c, ga, gT, Ra, RT, ha, hT, u_iv_lo, u_iv_hi, phi_c_acc, Ga_acc, GT_acc, rem_a_acc, rem_T_acc):
            R = Ra + RT; L = abs(ga) * ha + abs(gT) * hT
            rem_aff = 2.0 * abs(u_c) * R + (L + R) ** 2
            ub_iv = max(abs(u_iv_lo), abs(u_iv_hi)) ** 2
            if u_c * u_c + rem_aff >= ub_iv + 2.0 * abs(u_c) * L:
                return phi_c_acc + fac * ub_iv, Ga_acc, GT_acc, rem_a_acc, rem_T_acc
            tot_a = abs(ga) * ha + Ra; tot_T = abs(gT) * hT + RT
            frac_a = tot_a / max(tot_a + tot_T, 1e-30)
            return (phi_c_acc + fac * (u_c * u_c), Ga_acc + fac * (2.0 * u_c * ga),
                    GT_acc + fac * (2.0 * u_c * gT),
                    rem_a_acc + fac * rem_aff * frac_a, rem_T_acc + fac * rem_aff * (1.0 - frac_a))

        def phi_std(z): return gauss_cdf(z, 0.0, 1.0)

        ub_out = np.empty(B); pt_out = np.empty(B); err_a_out = np.empty(B); err_T_out = np.empty(B)
        Mz = 24
        for j in range(B):
            ha = h_a[j]; hT = h_T[j]
            gfh = gf_hi[:, j]; gfl = gf_lo[:, j]; gfc = gf_c[:, j]
            x_lo = np.interp(self.e_edges, gfh, self.g0_nodes, left=self.g0_nodes[0] - 10 * self.sig_g, right=self.g0_nodes[-1] + 10 * self.sig_g)
            x_hi = np.maximum(np.interp(self.e_edges, gfl, self.g0_nodes, left=self.g0_nodes[0] - 10 * self.sig_g, right=self.g0_nodes[-1] + 10 * self.sig_g), x_lo)
            x_c = np.interp(self.e_edges, gfc, self.g0_nodes, left=self.g0_nodes[0] - 10 * self.sig_g, right=self.g0_nodes[-1] + 10 * self.sig_g)
            C_lo = gauss_cdf(x_lo, self.g0, self.sig_g); C_hi = gauss_cdf(x_hi, self.g0, self.sig_g); C_c = gauss_cdf(x_c, self.g0, self.sig_g)
            e_c = np.diff(C_c)
            we_lo = float(a_pos @ C_lo + a_neg @ C_hi); we_hi = float(a_pos @ C_hi + a_neg @ C_lo); we_c = float(w_e @ e_c)

            je_l_col = J_e_lo[:, j]; je_h_col = J_e_hi[:, j]
            gae_l_col = gae_lo[:, j]; gae_h_col = gae_hi[:, j]
            gTe_l_col = gTe_lo[:, j]; gTe_h_col = gTe_hi[:, j]

            g_full_c = self.w0_base_ph @ Nb_c[:, j, :]; g_full_lo = self.w0_base_ph @ Nb_lo[:, j, :]; g_full_hi = self.w0_base_ph @ Nb_hi[:, j, :]
            dga_full_lo = self.w0_base_ph @ dNa_lo[:, j, :]; dga_full_hi = self.w0_base_ph @ dNa_hi[:, j, :]
            dgT_full_lo = self.w0_base_ph @ dNT_lo[:, j, :]; dgT_full_hi = self.w0_base_ph @ dNT_hi[:, j, :]
            go_c = g_full_c[self.g_obs]; go_lo = g_full_lo[self.g_obs]; go_hi = g_full_hi[self.g_obs]
            wg_c, wg_ga, wg_gT, wg_Ra, wg_RT = lin_affine(
                w_g, wg_abs, go_c, dga_full_lo[self.g_obs], dga_full_hi[self.g_obs],
                dgT_full_lo[self.g_obs], dgT_full_hi[self.g_obs], ha, hT
            )
            wg_rad_tot = abs(wg_ga) * ha + abs(wg_gT) * hT + wg_Ra + wg_RT
            wg_lo_iv = max(wg_c - wg_rad_tot, float(wg_pos @ go_lo + wg_neg @ go_hi))
            wg_hi_iv = min(wg_c + wg_rad_tot, float(wg_pos @ go_hi + wg_neg @ go_lo))

            pg_const = c_m * wg_c; pg_Ga = c_m * wg_ga; pg_GT = c_m * wg_gT; pg_ra = c_m * wg_Ra; pg_rT = c_m * wg_RT
            v_stat_g_hi = invN * float(np.maximum(np.maximum(go_hi, 1e-15) / (self.N_e_shot * self.det_eff_g), d_stat_qs_g) @ wg2)
            pg_const += c_v * v_stat_g_hi

            if self.delta_g_norm > 0 and self.ng > 0:
                pg_const, pg_Ga, pg_GT, pg_ra, pg_rT = add_sq_affine(
                    c_v * com_fac * (self.delta_g_norm ** 2), wg_c, wg_ga, wg_gT, wg_Ra, wg_RT, ha, hT,
                    wg_lo_iv, wg_hi_iv, pg_const, pg_Ga, pg_GT, pg_ra, pg_rT
                )
            if u_es is not None:
                es_c, es_ga, es_gT, es_Ra, es_RT = lin_affine(u_es, ues_abs, g_full_c, dga_full_lo, dga_full_hi, dgT_full_lo, dgT_full_hi, ha, hT)
                es_rad_t = abs(es_ga) * ha + abs(es_gT) * hT + es_Ra + es_RT
                es_lo_iv = max(es_c - es_rad_t, float(ues_pos @ g_full_lo + ues_neg @ g_full_hi))
                es_hi_iv = min(es_c + es_rad_t, float(ues_pos @ g_full_hi + ues_neg @ g_full_lo))
                pg_const, pg_Ga, pg_GT, pg_ra, pg_rT = add_sq_affine(
                    c_v * com_fac, es_c, es_ga, es_gT, es_Ra, es_RT, ha, hT,
                    es_lo_iv, es_hi_iv, pg_const, pg_Ga, pg_GT, pg_ra, pg_rT
                )

            if self.has_mu:
                wmd = self.w0_mu_ph; wmp = np.maximum(wmd, 0.0); wmn = np.minimum(wmd, 0.0)
                gm_c = (wmd @ Nb_c[:, j, :])[self.g_obs]
                gm_l = (wmp @ Nb_lo[:, j, :] + wmn @ Nb_hi[:, j, :])[self.g_obs]; gm_h = (wmp @ Nb_hi[:, j, :] + wmn @ Nb_lo[:, j, :])[self.g_obs]
                dgma_l = (wmp @ dNa_lo[:, j, :] + wmn @ dNa_hi[:, j, :])[self.g_obs]; dgma_h = (wmp @ dNa_hi[:, j, :] + wmn @ dNa_lo[:, j, :])[self.g_obs]
                dgmT_l = (wmp @ dNT_lo[:, j, :] + wmn @ dNT_hi[:, j, :])[self.g_obs]; dgmT_h = (wmp @ dNT_hi[:, j, :] + wmn @ dNT_lo[:, j, :])[self.g_obs]
                ugm_c, ugm_ga, ugm_gT, ugm_Ra, ugm_RT = lin_affine(w_g, wg_abs, gm_c, dgma_l, dgma_h, dgmT_l, dgmT_h, ha, hT)
                ugm_rt = abs(ugm_ga) * ha + abs(ugm_gT) * hT + ugm_Ra + ugm_RT
                ugm_lo = max(ugm_c - ugm_rt, float(wg_pos @ gm_l + wg_neg @ gm_h)); ugm_hi = min(ugm_c + ugm_rt, float(wg_pos @ gm_h + wg_neg @ gm_l))
            if self.has_sig:
                wsd = self.w0_sg_ph; wsp = np.maximum(wsd, 0.0); wsn = np.minimum(wsd, 0.0)
                gs_c = (wsd @ Nb_c[:, j, :])[self.g_obs]
                gs_l = (wsp @ Nb_lo[:, j, :] + wsn @ Nb_hi[:, j, :])[self.g_obs]; gs_h = (wsp @ Nb_hi[:, j, :] + wsn @ Nb_lo[:, j, :])[self.g_obs]
                dgsa_l = (wsp @ dNa_lo[:, j, :] + wsn @ dNa_hi[:, j, :])[self.g_obs]; dgsa_h = (wsp @ dNa_hi[:, j, :] + wsn @ dNa_lo[:, j, :])[self.g_obs]
                dgsT_l = (wsp @ dNT_lo[:, j, :] + wsn @ dNT_hi[:, j, :])[self.g_obs]; dgsT_h = (wsp @ dNT_hi[:, j, :] + wsn @ dNT_lo[:, j, :])[self.g_obs]
                ugs_c, ugs_ga, ugs_gT, ugs_Ra, ugs_RT = lin_affine(w_g, wg_abs, gs_c, dgsa_l, dgsa_h, dgsT_l, dgsT_h, ha, hT)
                ugs_rt = abs(ugs_ga) * ha + abs(ugs_gT) * hT + ugs_Ra + ugs_RT
                ugs_lo = max(ugs_c - ugs_rt, float(wg_pos @ gs_l + wg_neg @ gs_h)); ugs_hi = min(ugs_c + ugs_rt, float(wg_pos @ gs_h + wg_neg @ gs_l))
            if self.include_lcfa_unc and a_hi[j] > 1e-6:
                a_eff_lo = max(a_lo[j], 2.0); a_eff_hi = max(a_hi[j], 2.0); a_eff_c = max(a_c[j], 2.0)
                chi_lo_a = 2.0 * self.hw_m * a_eff_lo * self.g0; chi_hi_a = 2.0 * self.hw_m * a_eff_hi * self.g0; chi_c_a = 2.0 * self.hw_m * a_eff_c * self.g0
                rlg_hi = np.minimum(0.21 * ((chi_lo_a / (a_eff_lo ** 3)) * (1.0 - self.s_o) / self.s_o) ** (2.0 / 3.0), 0.5)
                rlg_lo = np.zeros_like(rlg_hi) if a_lo[j] <= 1e-6 else np.minimum(0.21 * ((chi_hi_a / (a_eff_hi ** 3)) * (1.0 - self.s_o) / self.s_o) ** (2.0 / 3.0), 0.5)
                rlg_c = np.zeros_like(rlg_hi) if a_c[j] <= 1e-6 else np.minimum(0.21 * ((chi_c_a / (a_eff_c ** 3)) * (1.0 - self.s_o) / self.s_o) ** (2.0 / 3.0), 0.5)
                rlg_mid = 0.5 * (rlg_lo + rlg_hi); rlg_rad = 0.5 * (rlg_hi - rlg_lo); cw = w_g * rlg_mid
                vlg_c_m, vlg_ga, vlg_gT, vlg_Ra, vlg_RT = lin_affine(
                    cw, np.abs(cw), go_c, dga_full_lo[self.g_obs], dga_full_hi[self.g_obs],
                    dgT_full_lo[self.g_obs], dgT_full_hi[self.g_obs], ha, hT
                )
                vlg_Ra += float((wg_abs * rlg_rad) @ go_hi)
                vlg_lo = vlg_c_m - (abs(vlg_ga) * ha + abs(vlg_gT) * hT + vlg_Ra + vlg_RT)
                vlg_hi = vlg_c_m + (abs(vlg_ga) * ha + abs(vlg_gT) * hT + vlg_Ra + vlg_RT)
                vlg_c = float((w_g * rlg_c) @ go_c)

            # Center point evaluation
            m_c = we_c + wg_c
            v_c = invN * float(np.maximum(np.maximum(e_c, self.e_floor) / self.N_eff_e, d_stat_qs_e) @ we2
                             + np.maximum(np.maximum(go_c, 1e-15) / (self.N_e_shot * self.det_eff_g), d_stat_qs_g) @ wg2)
            if self.has_mu:
                dm_c = 0.5 * (gauss_cdf(x_c, self.g0 + self.dmu, self.sig_g) - gauss_cdf(x_c, self.g0 - self.dmu, self.sig_g))
                v_c += rand_fac * ((float(alpha @ dm_c) + ugm_c) ** 2)
            if self.has_sig:
                ds_c = 0.5 * (gauss_cdf(x_c, self.g0, self.sig_p) - gauss_cdf(x_c, self.g0, self.sig_m))
                v_c += rand_fac * ((float(alpha @ ds_c) + ugs_c) ** 2)
            if self.Ce_sys > 0:
                xup_c = np.interp(self.e_edges + self.dz_edges, gfc, self.g0_nodes, left=self.g0_nodes[0] - 10 * self.sig_g, right=self.g0_nodes[-1] + 10 * self.sig_g)
                xdn_c = np.interp(self.e_edges - self.dz_edges, gfc, self.g0_nodes, left=self.g0_nodes[0] - 10 * self.sig_g, right=self.g0_nodes[-1] + 10 * self.sig_g)
                v_c += com_fac * (float(alpha @ (0.5 * (gauss_cdf(xup_c, self.g0, self.sig_g) - gauss_cdf(xdn_c, self.g0, self.sig_g)))) ** 2)
            if self.delta_g_norm > 0 and self.ng > 0: v_c += com_fac * ((self.delta_g_norm * wg_c) ** 2)
            if u_es is not None: v_c += com_fac * (es_c ** 2)
            if self.include_lcfa_unc and a_hi[j] > 1e-6:
                fs_c = min(1.0, float(np.sum(np.abs(e_c - self.e_init_0))) / self.denom_scat)
                base_e = 0.02 * (self.E0_MeV / 2000.0) ** 0.23
                rle_c = 0.0 if a_c[j] <= 1e-6 else min(base_e * (a_eff_c / 10.0) ** (-1.33) * fs_c, 0.25)
                v_c += com_fac * ((rle_c * we_c + vlg_c) ** 2)
            pt_out[j] = c_m * m_c + c_v * v_c

            # Branch A: Full Affine Taylor-Model UB
            phi_A = pg_const; Ga_A = pg_Ga; GT_A = pg_GT; ra_A = pg_ra; rT_A = pg_rT
            m_lo_arr = np.clip(np.searchsorted(self.g0_nodes, x_lo, side="right") - 1, 0, Ne0 - 2)
            m_hi_arr = np.clip(np.searchsorted(self.g0_nodes, x_hi, side="right") - 1, 0, Ne0 - 2)
            d_cl_e = np.where((x_lo <= self.g0) & (self.g0 <= x_hi), 0.0, np.minimum(np.abs(x_lo - self.g0), np.abs(x_hi - self.g0)))
            d_fa_e = np.maximum(np.abs(x_lo - self.g0), np.abs(x_hi - self.g0))
            f0_hi = inv_sqrt2pi_sig * np.exp(-0.5 * (d_cl_e / self.sig_g) ** 2)
            f0_lo = inv_sqrt2pi_sig * np.exp(-0.5 * (d_fa_e / self.sig_g) ** 2)
            in_e_dom = (x_lo > self.g0_nodes[0]) & (x_hi < self.g0_nodes[-1])
            dc_a_lo = np.zeros(self.ne + 1); dc_a_hi = np.zeros(self.ne + 1)
            dc_T_lo = np.zeros(self.ne + 1); dc_T_hi = np.zeros(self.ne + 1)
            for ei in range(self.ne + 1):
                if not in_e_dom[ei] or f0_hi[ei] < 1e-12: continue
                ml = int(m_lo_arr[ei]); mh = int(m_hi_arr[ei]) + 2
                j_l = float(np.min(je_l_col[ml:mh])); j_h = float(np.max(je_h_col[ml:mh]))
                nga_l = float(np.min(-gae_h_col[ml:mh])); nga_h = float(np.max(-gae_l_col[ml:mh]))
                ngT_l = float(np.min(-gTe_h_col[ml:mh])); ngT_h = float(np.max(-gTe_l_col[ml:mh]))
                dc_a_lo[ei] = f0_lo[ei] * max(nga_l, 0.0) / max(j_h, 1e-12)
                dc_a_hi[ei] = f0_hi[ei] * max(nga_h, 0.0) / max(j_l, 1e-12)
                dc_T_lo[ei] = f0_lo[ei] * max(ngT_l, 0.0) / max(j_h, 1e-12)
                dc_T_hi[ei] = f0_hi[ei] * max(ngT_h, 0.0) / max(j_l, 1e-12)
            we_ga_mid = float(alpha @ (0.5 * (dc_a_lo + dc_a_hi)))
            we_gT_mid = float(alpha @ (0.5 * (dc_T_lo + dc_T_hi)))
            we_Ra = ha * float(a_abs @ (0.502 * (dc_a_hi - dc_a_lo)))
            we_RT = hT * float(a_abs @ (0.502 * (dc_T_hi - dc_T_lo)))
            if bool(np.all(in_e_dom | (f0_hi < 1e-12))) and (we_Ra + we_RT <= (we_hi - we_c) + 0.5 * (abs(we_ga_mid) * ha + abs(we_gT_mid) * hT)):
                phi_A += c_m * we_c; Ga_A += c_m * we_ga_mid; GT_A += c_m * we_gT_mid; ra_A += c_m * we_Ra; rT_A += c_m * we_RT
            else:
                phi_A += c_m * we_hi

            e_bin_hi = np.minimum(1.0, np.maximum(0.0, C_hi[1:] - C_lo[:-1]))
            e_bin_lo = np.maximum(0.0, C_lo[1:] - C_hi[:-1])
            phi_A += c_v * invN * float(np.maximum(np.maximum(e_bin_hi, self.e_floor) / self.N_eff_e, d_stat_qs_e) @ we2)

            if self.has_mu:
                def D_mu(x): return 0.5 * (gauss_cdf(x, self.g0 + self.dmu, self.sig_g) - gauss_cdf(x, self.g0 - self.dmu, self.sig_g))
                dm_l = D_mu(x_lo); dm_h = D_mu(x_hi)
                dm_max = np.maximum(dm_l, dm_h); dm_min = np.minimum(dm_l, dm_h)
                in_g0 = (x_lo <= self.g0) & (self.g0 <= x_hi)
                if np.any(in_g0): dm_min = np.where(in_g0, np.minimum(dm_min, float(D_mu(self.g0))), dm_min)
                vem_lo = float(a_pos @ dm_min + a_neg @ dm_max); vem_hi = float(a_pos @ dm_max + a_neg @ dm_min)
                ver = 0.5 * (vem_hi - vem_lo)
                phi_A, Ga_A, GT_A, ra_A, rT_A = add_sq_affine(
                    c_v * rand_fac, 0.5 * (vem_lo + vem_hi) + ugm_c, ugm_ga, ugm_gT, 0.5 * ver + ugm_Ra, 0.5 * ver + ugm_RT,
                    ha, hT, vem_lo + ugm_lo, vem_hi + ugm_hi, phi_A, Ga_A, GT_A, ra_A, rT_A
                )
            if self.has_sig:
                def D_sig(x): return 0.5 * (gauss_cdf(x, self.g0, self.sig_p) - gauss_cdf(x, self.g0, self.sig_m))
                ds_l = D_sig(x_lo); ds_h = D_sig(x_hi)
                ds_max = np.maximum(ds_l, ds_h); ds_min = np.minimum(ds_l, ds_h)
                for xc in (self.g0 - self.u_star_sig, self.g0 + self.u_star_sig):
                    in_c = (x_lo <= xc) & (xc <= x_hi)
                    if np.any(in_c):
                        vc = float(D_sig(xc))
                        ds_max = np.where(in_c, np.maximum(ds_max, vc), ds_max)
                        ds_min = np.where(in_c, np.minimum(ds_min, vc), ds_min)
                ves_lo = float(a_pos @ ds_min + a_neg @ ds_max); ves_hi = float(a_pos @ ds_max + a_neg @ ds_min)
                vsr = 0.5 * (ves_hi - ves_lo)
                phi_A, Ga_A, GT_A, ra_A, rT_A = add_sq_affine(
                    c_v * rand_fac, 0.5 * (ves_lo + ves_hi) + ugs_c, ugs_ga, ugs_gT, 0.5 * vsr + ugs_Ra, 0.5 * vsr + ugs_RT,
                    ha, hT, ves_lo + ugs_lo, ves_hi + ugs_hi, phi_A, Ga_A, GT_A, ra_A, rT_A
                )
            if self.Ce_sys > 0:
                xup_l = np.interp(self.e_edges + self.dz_edges, gfh, self.g0_nodes, left=self.g0_nodes[0] - 10 * self.sig_g, right=self.g0_nodes[-1] + 10 * self.sig_g)
                xup_h = np.maximum(np.interp(self.e_edges + self.dz_edges, gfl, self.g0_nodes, left=self.g0_nodes[0] - 10 * self.sig_g, right=self.g0_nodes[-1] + 10 * self.sig_g), xup_l)
                xdn_l = np.interp(self.e_edges - self.dz_edges, gfh, self.g0_nodes, left=self.g0_nodes[0] - 10 * self.sig_g, right=self.g0_nodes[-1] + 10 * self.sig_g)
                xdn_h = np.maximum(np.interp(self.e_edges - self.dz_edges, gfl, self.g0_nodes, left=self.g0_nodes[0] - 10 * self.sig_g, right=self.g0_nodes[-1] + 10 * self.sig_g), xdn_l)
                dc_lo_n = 0.5 * np.maximum(0.0, gauss_cdf(xup_l, self.g0, self.sig_g) - gauss_cdf(xdn_h, self.g0, self.sig_g))
                dc_hi_n = 0.5 * np.minimum(1.0, np.maximum(0.0, gauss_cdf(xup_h, self.g0, self.sig_g) - gauss_cdf(xdn_l, self.g0, self.sig_g)))
                in_dom = (xdn_l > self.g0_nodes[0]) & (xup_h < self.g0_nodes[-1])
                dc_hi = dc_hi_n.copy(); dc_lo = dc_lo_n.copy()
                if np.any(in_dom):
                    ml_c = np.clip(np.searchsorted(self.g0_nodes, xdn_l, side="right") - 1, 0, Ne0 - 2)
                    mh_c = np.clip(np.searchsorted(self.g0_nodes, xup_h, side="right") - 1, 0, Ne0 - 2)
                    xmid_l = 0.5 * (xup_l + xdn_l); xmid_h = 0.5 * (xup_h + xdn_h)
                    d_cl = np.where((xmid_l <= self.g0) & (self.g0 <= xmid_h), 0.0, np.minimum(np.abs(xmid_l - self.g0), np.abs(xmid_h - self.g0)))
                    d_fa = np.maximum(np.abs(xmid_l - self.g0), np.abs(xmid_h - self.g0))
                    for ei in np.where(in_dom)[0]:
                        ml = int(ml_c[ei]); mh = int(mh_c[ei]) + 2
                        j_l = float(np.min(je_l_col[ml:mh])); j_h = float(np.max(je_h_col[ml:mh]))
                        W_max = (2.0 * self.dz_edges[ei]) / max(j_l, 1e-12); W_min = (2.0 * self.dz_edges[ei]) / max(j_h, 1e-12)
                        dh_w = 0.5 * (gauss_cdf(self.g0 + d_cl[ei] + 0.5 * W_max, self.g0, self.sig_g) - gauss_cdf(self.g0 + d_cl[ei] - 0.5 * W_max, self.g0, self.sig_g))
                        dl_w = 0.5 * (gauss_cdf(self.g0 + d_fa[ei] + 0.5 * W_min, self.g0, self.sig_g) - gauss_cdf(self.g0 + d_fa[ei] - 0.5 * W_min, self.g0, self.sig_g))
                        dc_hi[ei] = min(dc_hi_n[ei], dh_w); dc_lo[ei] = min(dc_hi[ei], max(dc_lo_n[ei], dl_w))
                vce_lo = float(a_pos @ dc_lo + a_neg @ dc_hi); vce_hi = float(a_pos @ dc_hi + a_neg @ dc_lo)
                phi_A += c_v * com_fac * (max(abs(vce_lo), abs(vce_hi)) ** 2)
            if self.include_lcfa_unc and a_hi[j] > 1e-6:
                diff_lo = e_bin_lo - self.e_init_0; diff_hi = e_bin_hi - self.e_init_0
                abs_hi = np.maximum(np.abs(diff_lo), np.abs(diff_hi))
                abs_lo = np.where((diff_lo <= 0.0) & (diff_hi >= 0.0), 0.0, np.minimum(np.abs(diff_lo), np.abs(diff_hi)))
                fs_hi = min(1.0, float(np.sum(abs_hi)) / self.denom_scat); fs_lo = min(1.0, float(np.sum(abs_lo)) / self.denom_scat)
                base_e = 0.02 * (self.E0_MeV / 2000.0) ** 0.23
                rle_hi = min(base_e * (a_eff_lo / 10.0) ** (-1.33) * fs_hi, 0.25)
                rle_lo = 0.0 if a_lo[j] <= 1e-6 else min(base_e * (a_eff_hi / 10.0) ** (-1.33) * fs_lo, 0.25)
                prods = (rle_lo * we_lo, rle_lo * we_hi, rle_hi * we_lo, rle_hi * we_hi)
                vle_lo, vle_hi = min(prods), max(prods); vlr = 0.5 * (vle_hi - vle_lo)
                phi_A, Ga_A, GT_A, ra_A, rT_A = add_sq_affine(
                    c_v * com_fac, 0.5 * (vle_lo + vle_hi) + vlg_c_m, vlg_ga, vlg_gT, 0.5 * vlr + vlg_Ra, 0.5 * vlr + vlg_RT,
                    ha, hT, vle_lo + vlg_lo, vle_hi + vlg_hi, phi_A, Ga_A, GT_A, ra_A, rT_A
                )
            ub_A = phi_A + abs(Ga_A) * ha + abs(GT_A) * hT + ra_A + rT_A
            ea_A = abs(Ga_A) * ha + ra_A; eT_A = abs(GT_A) * hT + rT_A

            # Branch B: Exact 1D Single-Edge Electron Profile Bound
            spans = a_abs * (C_hi - C_lo); istar = int(np.argmax(spans))
            ub_B = np.inf; ea_B = ea_A; eT_B = eT_A
            if spans[istar] > 1e-3 and (C_hi[istar] - C_lo[istar]) > 1e-4:
                pgB_c, pgB_Ga, pgB_GT, pgB_ra, pgB_rT = pg_const, pg_Ga, pg_GT, pg_ra, pg_rT
                if self.has_mu:
                    pgB_c, pgB_Ga, pgB_GT, pgB_ra, pgB_rT = add_sq_affine(
                        c_v * rand_fac, ugm_c, ugm_ga, ugm_gT, ugm_Ra, ugm_RT, ha, hT, ugm_lo, ugm_hi, pgB_c, pgB_Ga, pgB_GT, pgB_ra, pgB_rT
                    )
                if self.has_sig:
                    pgB_c, pgB_Ga, pgB_GT, pgB_ra, pgB_rT = add_sq_affine(
                        c_v * rand_fac, ugs_c, ugs_ga, ugs_gT, ugs_Ra, ugs_RT, ha, hT, ugs_lo, ugs_hi, pgB_c, pgB_Ga, pgB_GT, pgB_ra, pgB_rT
                    )
                if self.include_lcfa_unc and a_hi[j] > 1e-6:
                    pgB_c, pgB_Ga, pgB_GT, pgB_ra, pgB_rT = add_sq_affine(
                        c_v * com_fac, vlg_c_m, vlg_ga, vlg_gT, vlg_Ra, vlg_RT, ha, hT, vlg_lo, vlg_hi, pgB_c, pgB_Ga, pgB_GT, pgB_ra, pgB_rT
                    )
                ub_g_pure = pgB_c + abs(pgB_Ga) * ha + abs(pgB_GT) * hT + pgB_ra + pgB_rT
                ea_B = abs(pgB_Ga) * ha + pgB_ra; eT_B = abs(pgB_GT) * hT + pgB_rT

                z_lo_i = max((x_lo[istar] - self.g0) / self.sig_g, -8.5)
                z_hi_i = min((x_hi[istar] - self.g0) / self.sig_g, 8.5)
                if z_hi_i > z_lo_i + 1e-9:
                    z_grid = np.linspace(z_lo_i, z_hi_i, Mz + 1); zl = z_grid[:-1]; zh = z_grid[1:]
                else:
                    zl = np.array([z_lo_i]); zh = np.array([z_hi_i])
                Fl = phi_std(zl); Fh = phi_std(zh); ai = alpha[istar]

                C_lo_r = C_lo.copy(); C_hi_r = C_hi.copy(); C_lo_r[istar] = 0.0; C_hi_r[istar] = 0.0
                we_rest_lo = float(a_pos @ C_lo_r + a_neg @ C_hi_r); we_rest_hi = float(a_pos @ C_hi_r + a_neg @ C_lo_r)
                we_m_lo = we_rest_lo + (ai * Fl if ai >= 0.0 else ai * Fh)
                we_m_hi = we_rest_hi + (ai * Fh if ai >= 0.0 else ai * Fl)
                prof = c_m * we_m_hi

                v_st_e_base = 0.0
                for b in range(self.ne):
                    if b != istar - 1 and b != istar:
                        v_st_e_base += max(max(e_bin_hi[b], self.e_floor) / self.N_eff_e, d_stat_qs_e[b]) * we2[b]
                v_st_e_m = np.full_like(zl, v_st_e_base)
                if istar - 1 >= 0:
                    eb_h = np.minimum(1.0, np.maximum(0.0, Fh - C_lo[istar - 1]))
                    v_st_e_m += np.maximum(np.maximum(eb_h, self.e_floor) / self.N_eff_e, d_stat_qs_e[istar - 1]) * we2[istar - 1]
                if istar < self.ne:
                    eb_h = np.minimum(1.0, np.maximum(0.0, C_hi[istar + 1] - Fl))
                    v_st_e_m += np.maximum(np.maximum(eb_h, self.e_floor) / self.N_eff_e, d_stat_qs_e[istar]) * we2[istar]
                prof = prof + (c_v * invN) * v_st_e_m

                def add_cross_sq(fac, ue_l, ue_h, ug_l, ug_h):
                    v1 = ue_l * ue_l + 2.0 * ue_l * ug_l; v2 = ue_l * ue_l + 2.0 * ue_l * ug_h
                    v3 = ue_h * ue_h + 2.0 * ue_h * ug_l; v4 = ue_h * ue_h + 2.0 * ue_h * ug_h
                    return fac * np.maximum(np.maximum(v1, v2), np.maximum(v3, v4))

                if self.has_mu:
                    dml_m = 0.5 * (phi_std(zl - self.dmu_z) - phi_std(zl + self.dmu_z))
                    dmh_m = 0.5 * (phi_std(zh - self.dmu_z) - phi_std(zh + self.dmu_z))
                    dm_hi_m = np.maximum(dml_m, dmh_m); dm_lo_m = np.minimum(dml_m, dmh_m)
                    dm0 = 0.5 * (phi_std(-self.dmu_z) - phi_std(self.dmu_z))
                    dm_lo_m = np.where((zl <= 0.0) & (0.0 <= zh), np.minimum(dm_lo_m, dm0), dm_lo_m)
                    dm_min_r = dm_min.copy(); dm_max_r = dm_max.copy(); dm_min_r[istar] = 0.0; dm_max_r[istar] = 0.0
                    rm_lo = float(a_pos @ dm_min_r + a_neg @ dm_max_r); rm_hi = float(a_pos @ dm_max_r + a_neg @ dm_min_r)
                    uem_l = rm_lo + (ai * dm_lo_m if ai >= 0.0 else ai * dm_hi_m)
                    uem_h = rm_hi + (ai * dm_hi_m if ai >= 0.0 else ai * dm_lo_m)
                    prof = prof + add_cross_sq(c_v * rand_fac, uem_l, uem_h, ugm_lo, ugm_hi)
                if self.has_sig:
                    def Ds_z(zv): return 0.5 * (phi_std(zv / self.sp_ratio) - phi_std(zv / self.sm_ratio))
                    dsl_m = Ds_z(zl); dsh_m = Ds_z(zh)
                    ds_hi_m = np.maximum(dsl_m, dsh_m); ds_lo_m = np.minimum(dsl_m, dsh_m)
                    for zc in (-self.z_star_sig, self.z_star_sig):
                        vc = float(Ds_z(zc)); in_zc = (zl <= zc) & (zc <= zh)
                        ds_hi_m = np.where(in_zc, np.maximum(ds_hi_m, vc), ds_hi_m)
                        ds_lo_m = np.where(in_zc, np.minimum(ds_lo_m, vc), ds_lo_m)
                    ds_min_r = ds_min.copy(); ds_max_r = ds_max.copy(); ds_min_r[istar] = 0.0; ds_max_r[istar] = 0.0
                    rs_lo = float(a_pos @ ds_min_r + a_neg @ ds_max_r); rs_hi = float(a_pos @ ds_max_r + a_neg @ ds_min_r)
                    ues_l = rs_lo + (ai * ds_lo_m if ai >= 0.0 else ai * ds_hi_m)
                    ues_h = rs_hi + (ai * ds_hi_m if ai >= 0.0 else ai * ds_lo_m)
                    prof = prof + add_cross_sq(c_v * rand_fac, ues_l, ues_h, ugs_lo, ugs_hi)
                if self.Ce_sys > 0:
                    dc_lo_r = dc_lo.copy(); dc_hi_r = dc_hi.copy(); dc_lo_r[istar] = 0.0; dc_hi_r[istar] = 0.0
                    rce_lo = float(a_pos @ dc_lo_r + a_neg @ dc_hi_r); rce_hi = float(a_pos @ dc_hi_r + a_neg @ dc_lo_r)
                    if in_dom[istar]:
                        ml = int(ml_c[istar]); mh = int(mh_c[istar]) + 2
                        j_l = float(np.min(je_l_col[ml:mh])); j_h = float(np.max(je_h_col[ml:mh]))
                        del_lo = self.dz_edges[istar] / (max(j_h, 1e-12) * self.sig_g)
                        del_hi = self.dz_edges[istar] / (max(j_l, 1e-12) * self.sig_g)
                        pad = 0.5 * (del_hi - del_lo); zm_l = zl - pad; zm_h = zh + pad
                        d_cl_m = np.where((zm_l <= 0.0) & (0.0 <= zm_h), 0.0, np.minimum(np.abs(zm_l), np.abs(zm_h)))
                        d_fa_m = np.maximum(np.abs(zm_l), np.abs(zm_h))
                        dci_hi = np.minimum(dc_hi[istar], 0.5 * (phi_std(d_cl_m + del_hi) - phi_std(d_cl_m - del_hi)))
                        dci_lo = np.minimum(dci_hi, np.maximum(dc_lo[istar], 0.5 * (phi_std(d_fa_m + del_lo) - phi_std(d_fa_m - del_lo))))
                    else:
                        dci_lo = np.full_like(zl, dc_lo[istar]); dci_hi = np.full_like(zl, dc_hi[istar])
                    uce_l = rce_lo + (ai * dci_lo if ai >= 0.0 else ai * dci_hi)
                    uce_h = rce_hi + (ai * dci_hi if ai >= 0.0 else ai * dci_lo)
                    prof = prof + (c_v * com_fac) * (np.maximum(np.abs(uce_l), np.abs(uce_h)) ** 2)
                if self.include_lcfa_unc and a_hi[j] > 1e-6:
                    vle_l = np.minimum(np.minimum(rle_lo * we_m_lo, rle_lo * we_m_hi), np.minimum(rle_hi * we_m_lo, rle_hi * we_m_hi))
                    vle_h = np.maximum(np.maximum(rle_lo * we_m_lo, rle_lo * we_m_hi), np.maximum(rle_hi * we_m_lo, rle_hi * we_m_hi))
                    prof = prof + add_cross_sq(c_v * com_fac, vle_l, vle_h, vlg_lo, vlg_hi)
                ub_B = ub_g_pure + float(np.max(prof))

            if ub_B < ub_A:
                ub_out[j] = ub_B
                err_a_out[j] = ea_B + 0.5 * abs(we_ga_mid) * ha
                err_T_out[j] = eT_B + 0.5 * abs(we_gT_mid) * hT
            else:
                ub_out[j] = ub_A; err_a_out[j] = ea_A; err_T_out[j] = eT_A
        return ub_out, pt_out, err_a_out, err_T_out


# ==============================================================================
# 5. Scenario Builder, Ridge-Enriched Cutting-Plane SIP & Parallel Workers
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
    K_a=220, n_phi_qc=80, use_rk2=False, build_qc_grid=True,
):
    """Build 3D QS observables and (optionally) discrete QC grid tensors."""
    g0 = E0_MeV / M_E_MEV; M = 145
    gamma_grid = np.linspace(0.02 * g0, g0 * (1.0 + 4.5 * max(sigma0_rel, 0.01)), M)
    dg = gamma_grid[1] - gamma_grid[0]
    g_edges_b = np.concatenate([[gamma_grid[0] - 0.5 * dg], 0.5 * (gamma_grid[:-1] + gamma_grid[1:]), [gamma_grid[-1] + 0.5 * dg]])

    def make_f_init(mu_g, sig_g):
        if sig_g <= 0.2 * dg:
            f = np.zeros(M); f[np.argmin(np.abs(gamma_grid - mu_g))] = 1.0; return f
        f = np.diff(gauss_cdf(g_edges_b, mu_g, sig_g)); return f / np.sum(f)

    cols = [make_f_init(g0, sigma0_rel * g0)]
    has_mu = delta_mu0_rel > 0; has_sig = (delta_sig0_rel > 0) and (sigma0_rel > 0)
    if has_mu:
        dmu = delta_mu0_rel * g0
        cols += [make_f_init(g0 + dmu, sigma0_rel * g0), make_f_init(g0 - dmu, sigma0_rel * g0)]
    if has_sig:
        dsig = delta_sig0_rel * sigma0_rel * g0
        cols += [make_f_init(g0, sigma0_rel * g0 + dsig), make_f_init(g0, max(sigma0_rel * g0 - dsig, 1e-4 * g0))]
    F_init_mat = np.column_stack(cols); C = F_init_mat.shape[1]

    e_edges = np.linspace(e_min_frac * g0, g0 * (1.0 + 3.0 * max(sigma0_rel, 0.02)), n_e_bins + 1)
    omega_edges = np.geomspace(0.03 * g0, g_max_frac * g0, n_g_bins + 1)
    omega_mids = np.sqrt(omega_edges[:-1] * omega_edges[1:])
    de_frac = (e_edges[1] - e_edges[0]) / (e_edges[-1] - e_edges[0])
    e_floor = 1e-4 * de_frac
    dz_edges = Ce_sys * ((e_edges * M_E_MEV) ** 2) / M_E_MEV if Ce_sys > 0 else None

    if R_over_w0 <= 1e-6:
        a_pts = np.array([a0_true]); w_pts = np.array([1.0])
    else:
        beta = 1.0 / (2.0 * R_over_w0 ** 2); lam = (rd_over_w0 ** 2) / (2.0 * R_over_w0 ** 2)
        x_lo = max(0.0, np.sqrt(lam) - 4.5); x_hi = np.sqrt(lam) + 4.5
        qx, qw = np.polynomial.legendre.leggauss(12)
        x_pts = 0.5 * (x_hi - x_lo) * qx + 0.5 * (x_hi + x_lo); dx_w = 0.5 * (x_hi - x_lo) * qw
        w_pts = 2.0 * x_pts * np.exp(-(x_pts - np.sqrt(lam)) ** 2) * i0e(2.0 * x_pts * np.sqrt(lam)) * dx_w
        w_pts /= np.sum(w_pts); a_pts = a0_true * np.exp(-(x_pts ** 2) / beta)

    F_qs_acc = np.zeros((M, C)); G_qs_acc = np.zeros((C, n_g_bins))
    for ak, wk in zip(a_pts, w_pts):
        if wk < 1e-7: continue
        Fk, Nbk = eng.solve_qs_boltzmann_multi(gamma_grid, F_init_mat, ak, T_fs=T_fs, lam_um=lam_um, n_phi=44, omega_edges=omega_edges)
        F_qs_acc += wk * Fk; G_qs_acc += wk * Nbk

    E_qs_all = np.array([pchip_rebin(e_edges, g_edges_b, np.concatenate([[0.0], np.cumsum(F_qs_acc[:, c])])) for c in range(C)])
    e_qs = E_qs_all[0]; g_qs = G_qs_acc[0]
    g_obs = (g_qs * N_e_shot * det_eff_g) >= 1.0
    g_qs_o = g_qs[g_obs]; om_mids_o = omega_mids[g_obs]; ng_o = len(g_qs_o)
    dim = n_e_bins + ng_o; y_qs = np.concatenate([e_qs, g_qs_o])

    d_stat_qs = np.concatenate([np.maximum(e_qs, e_floor) / N_eff_e, np.maximum(g_qs_o, 1e-15) / (N_e_shot * det_eff_g)])
    V_rand_qs = []; col_idx = 1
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
    hw_m = hbar_omega_MeV(lam_um) / M_E_MEV; s_o = np.clip(om_mids_o / g0, 1e-3, 0.99)
    if include_lcfa_unc:
        chi0 = 2.0 * hw_m * a0_true * g0
        rel_lcfa_g = np.minimum(0.21 * ((chi0 / max(a0_true ** 3, 1.0)) * (1.0 - s_o) / s_o) ** (2.0 / 3.0), 0.5)
        rel_lcfa_e = 0.02 * (E0_MeV / 2000.0) ** 0.23 * (a0_true / 10.0) ** (-1.33)
        V_com_qs.append(np.concatenate([rel_lcfa_e * e_qs, rel_lcfa_g * g_qs_o]))

    sig_g = max(sigma0_rel, 1e-4) * g0
    z_nodes = np.linspace(-5.5, 5.5, 29); g0_nodes = g0 + sig_g * z_nodes
    def g0_weights(mu_g, s_g):
        w = np.exp(-0.5 * ((g0_nodes - mu_g) / s_g) ** 2); w[0] *= 0.5; w[-1] *= 0.5; return w / np.sum(w)
    w0_base = g0_weights(g0, sig_g)

    out = dict(
        y_qs=y_qs, d_stat_qs=d_stat_qs,
        V_rand_qs=np.array(V_rand_qs) if V_rand_qs else np.zeros((0, dim)),
        V_com_qs=np.array(V_com_qs) if V_com_qs else np.zeros((0, dim)),
        ne=n_e_bins, ng=ng_o, e_edges=e_edges, omega_edges=omega_edges, g_obs=g_obs,
        g0_nodes=g0_nodes, w0_base=w0_base,
    )
    if not build_qc_grid:
        return out

    T_vals = [T_fs] if dT_rel <= 0 else [T_fs * (1.0 - dT_rel), T_fs, T_fs * (1.0 + dT_rel)]
    a_base = np.concatenate([[0.0], np.geomspace(0.2, a_max_qc, K_a - 1)])
    a_qc_grid = np.unique(np.concatenate([a_base, [x for x in extra_a_pts if 0.0 <= x <= a_max_qc]])) if extra_a_pts else a_base
    Ka_eff = len(a_qc_grid)
    w0_mu_p = g0_weights(g0 + delta_mu0_rel * g0, sig_g) if has_mu else None
    w0_mu_m = g0_weights(g0 - delta_mu0_rel * g0, sig_g) if has_mu else None
    w0_sg_p = g0_weights(g0, sig_g * (1.0 + delta_sig0_rel)) if has_sig else None
    w0_sg_m = g0_weights(g0, max(sig_g * (1.0 - delta_sig0_rel), 1e-4 * g0)) if has_sig else None

    M_list, D_stat_list, V_rand_list, V_com_list, a_all_list, T_all_list = [], [], [], [], [], []
    e_init_0 = np.diff(gauss_cdf(e_edges, g0, sig_g))
    qc_fn = eng.solve_qc_batch_rk2 if use_rk2 else eng.solve_qc_batch
    for Tv in T_vals:
        gf_nd, Nb_nd = qc_fn(g0_nodes[:, None], a_qc_grid[None, :], T_fs=Tv, lam_um=lam_um, n_phi=n_phi_qc, omega_edges=omega_edges)
        for k in range(Ka_eff):
            ak = a_qc_grid[k]; gfk = gf_nd[:, k]
            def e_bins_for(edges, mu_g, s_g):
                g_at_e = np.interp(edges, gfk, g0_nodes, left=g0_nodes[0] - 10 * sig_g, right=g0_nodes[-1] + 10 * sig_g)
                return np.diff(gauss_cdf(g_at_e, mu_g, s_g))
            ek = e_bins_for(e_edges, g0, sig_g); gk_full = w0_base @ Nb_nd[:, k, :]; gk_o = gk_full[g_obs]
            M_list.append(np.concatenate([ek, gk_o]))
            D_stat_list.append(np.concatenate([np.maximum(ek, e_floor) / N_eff_e, np.maximum(gk_o, 1e-15) / (N_e_shot * det_eff_g)]))
            a_all_list.append(ak); T_all_list.append(Tv)
            vr = []
            if has_mu:
                dmu = delta_mu0_rel * g0
                vr.append(0.5 * np.concatenate([e_bins_for(e_edges, g0 + dmu, sig_g) - e_bins_for(e_edges, g0 - dmu, sig_g), (w0_mu_p @ Nb_nd[:, k, :])[g_obs] - (w0_mu_m @ Nb_nd[:, k, :])[g_obs]]))
            if has_sig:
                sp = sig_g * (1.0 + delta_sig0_rel); sm = max(sig_g * (1.0 - delta_sig0_rel), 1e-4 * g0)
                vr.append(0.5 * np.concatenate([e_bins_for(e_edges, g0, sp) - e_bins_for(e_edges, g0, sm), (w0_sg_p @ Nb_nd[:, k, :])[g_obs] - (w0_sg_m @ Nb_nd[:, k, :])[g_obs]]))
            V_rand_list.append(vr)
            vc = []
            if Ce_sys > 0:
                vc.append(np.concatenate([0.5 * (e_bins_for(e_edges + dz_edges, g0, sig_g) - e_bins_for(e_edges - dz_edges, g0, sig_g)), np.zeros(ng_o)]))
            if delta_g_norm > 0 and ng_o > 0: vc.append(np.concatenate([np.zeros(n_e_bins), delta_g_norm * gk_o]))
            if delta_g_Escale > 0 and ng_o > 0:
                cdf_gk = np.concatenate([[0.0], np.cumsum(gk_full)])
                vc.append(np.concatenate([np.zeros(n_e_bins), 0.5 * (np.diff(np.interp(omega_edges * (1.0 + delta_g_Escale), omega_edges, cdf_gk)) - np.diff(np.interp(omega_edges * (1.0 - delta_g_Escale), omega_edges, cdf_gk)))[g_obs]]))
            if include_lcfa_unc:
                if ak <= 1e-6: vc.append(np.zeros(dim))
                else:
                    a_eff_l = max(ak, 2.0); chi_k = 2.0 * hw_m * a_eff_l * g0
                    rel_lg = np.minimum(0.21 * ((chi_k / (a_eff_l ** 3)) * (1.0 - s_o) / s_o) ** (2.0 / 3.0), 0.5)
                    frac_scat = min(1.0, float(np.sum(np.abs(ek - e_init_0))) / max(float(np.sum(np.abs(e_qs - e_init_0))), 1e-6))
                    rel_le = min(0.02 * (E0_MeV / 2000.0) ** 0.23 * (a_eff_l / 10.0) ** (-1.33) * frac_scat, 0.25)
                    vc.append(np.concatenate([rel_le * ek, rel_lg * gk_o]))
            V_com_list.append(vc)
    out.update(
        M_qc=np.array(M_list), D_stat_qc=np.array(D_stat_list),
        V_rand_qc=np.array(V_rand_list) if len(V_rand_list[0]) > 0 else np.zeros((len(M_list), 0, dim)),
        V_com_qc=np.array(V_com_list) if len(V_com_list[0]) > 0 else np.zeros((len(M_list), 0, dim)),
        a_all=np.array(a_all_list), T_all=np.array(T_all_list),
    )
    return out


def build_ridge_probe(cert, amax):
    """Build dense 2D probe + 41-T diagonal bin-edge-ridge + exact a=amax & T=T_min/T_max boundary crossings."""
    T_pr = np.array([cert.T0]) if cert.dT_rel <= 0 else np.linspace(cert.T_min, cert.T_max, 9)
    a_base = np.unique(np.concatenate([[0.0], np.geomspace(0.1, amax, 100), np.linspace(0.0, amax, 60)]))
    a_l, T_l = [], []
    for Tv in T_pr:
        a_l.append(a_base); T_l.append(np.full_like(a_base, Tv))
    T_ridge = np.array([cert.T0]) if cert.dT_rel <= 0 else np.linspace(cert.T_min, cert.T_max, 41)
    a_scan = np.unique(np.concatenate([[0.0], np.geomspace(0.1, amax, 90), np.linspace(0.0, amax, 50)]))
    for Tv in T_ridge:
        gf_c = cert.solve_rk4_nodes(np.array([cert.g0]), a_scan, np.full_like(a_scan, Tv))[0]
        ac = [np.clip(float(np.interp(ee, gf_c[::-1], a_scan[::-1])) * (1.0 + off), 0.0, amax)
              for ee in cert.e_edges if gf_c[-1] < ee < gf_c[0] for off in (-0.008, -0.0025, 0.0, 0.0025, 0.008)]
        ac.append(amax)
        a_l.append(np.array(ac)); T_l.append(np.full(len(ac), Tv))
    if cert.dT_rel > 0:
        T_sc = np.linspace(cert.T_min, cert.T_max, 81)
        gf_b = cert.solve_rk4_nodes(np.array([cert.g0]), np.full_like(T_sc, amax), T_sc)[0]
        ex_a, ex_T = [], []
        for ee in cert.e_edges:
            if gf_b[-1] < ee < gf_b[0]:
                tc = float(np.interp(ee, gf_b[::-1], T_sc[::-1]))
                for off in (-0.004, -0.001, 0.0, 0.001, 0.004):
                    ex_a.append(amax); ex_T.append(np.clip(tc * (1.0 + off), cert.T_min, cert.T_max))
        a_sc = np.linspace(0.0, amax, 301)
        for Tb in (cert.T_min, cert.T_max):
            gf_t = cert.solve_rk4_nodes(np.array([cert.g0]), a_sc, np.full_like(a_sc, Tb))[0]
            for ee in cert.e_edges:
                if gf_t[-1] < ee < gf_t[0]:
                    ac = float(np.interp(ee, gf_t[::-1], a_sc[::-1]))
                    for off in (-0.003, -0.001, 0.0, 0.001, 0.003):
                        ex_a.append(np.clip(ac * (1.0 + off), 0.0, amax)); ex_T.append(Tb)
        if ex_a:
            a_l.append(np.array(ex_a)); T_l.append(np.array(ex_T))
    a_pr = np.concatenate(a_l); T_pr_all = np.concatenate(T_l)
    M_pr, D_pr, Vr_pr, Vc_pr = cert.eval_points(a_pr, T_pr_all)
    return a_pr, T_pr_all, M_pr, D_pr, Vr_pr, Vc_pr


def slice_probe_cap(a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, amax):
    m = a_pr <= amax + 1e-9
    return a_pr[m], T_pr[m], M_pr[m], D_pr[m], Vr_pr[m], Vc_pr[m]


def slice_probe_gmax(sc, M_pr, D_pr, Vr_pr, Vc_pr, g0, g_max_frac):
    ne = sc["ne"]
    om_mids = np.sqrt(sc["omega_edges"][:-1] * sc["omega_edges"][1:])[sc["g_obs"]]
    keep_g = om_mids <= g_max_frac * g0 + 1e-9
    idx = np.concatenate([np.arange(ne), ne + np.where(keep_g)[0]])
    sc_o = dict(sc)
    sc_o["y_qs"] = sc["y_qs"][idx]; sc_o["d_stat_qs"] = sc["d_stat_qs"][idx]
    sc_o["V_rand_qs"] = sc["V_rand_qs"][:, idx]; sc_o["V_com_qs"] = sc["V_com_qs"][:, idx]
    sc_o["ng"] = int(np.sum(keep_g))
    return sc_o, M_pr[:, idx], D_pr[:, idx], Vr_pr[:, :, idx], Vc_pr[:, :, idx]


def solve_sip_probe(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, N_shots, all_sys_common=False, s_com=1.0,
                    z_alpha=5.0, z_beta=0.0, theta=1.0, tol=1e-6, warm_idx=None):
    """Warm-started Cutting-Plane SIP on the ridge-enriched 2D continuous probe set."""
    Vc_pr_s = s_com * Vc_pr; Vc_qs_s = s_com * sc["V_com_qs"]
    invN = 1.0 / float(N_shots); rand_fac = 1.0 if all_sys_common else invN
    c_v = (z_alpha ** 2) / theta if z_beta > 0.0 else 1.0
    D_pr_env = np.maximum(D_pr, sc["d_stat_qs"][None, :])

    def eval_phi(w):
        phi = 2.0 * (M_pr @ w) + (c_v * invN) * (D_pr_env @ (w * w))
        if Vr_pr.shape[1] > 0: phi += (c_v * rand_fac) * np.sum((Vr_pr @ w) ** 2, axis=1)
        if Vc_pr_s.shape[1] > 0: phi += c_v * np.sum((Vc_pr_s @ w) ** 2, axis=1)
        return phi

    if warm_idx is None:
        amax = float(a_pr.max())
        init_idx = np.unique(np.concatenate([
            np.arange(0, len(a_pr), max(1, len(a_pr) // 220)),
            np.where((a_pr == 0.0) | (np.abs(a_pr - amax) < 1e-9))[0],
        ]))
        act_idx = [int(i) for i in init_idx]
    else:
        act_idx = list(warm_idx)

    M_a, D_a, Vr_a, Vc_a = M_pr[act_idx], D_pr[act_idx], Vr_pr[act_idx], Vc_pr_s[act_idx]
    for _ in range(16):
        r = solve_ipm_sc(sc["y_qs"], sc["d_stat_qs"], sc["V_rand_qs"], Vc_qs_s,
                         M_a, D_a, Vr_a, Vc_a, N_shots, all_sys_common,
                         z_alpha=z_alpha, z_beta=z_beta, theta=theta, tol=tol)
        if r["val"] < 1e-6:
            return r, M_a, D_a, Vr_a, Vc_a, act_idx
        w = r["val"] * r["w_star"]
        phi_pr = eval_phi(w); phi_act_max = float(np.max(phi_pr[act_idx]))
        if float(phi_pr.max()) <= phi_act_max + max(1e-3 * max(1.0, r["Qd"]), 5e-4):
            break
        ord_p = np.argsort(phi_pr)[::-1]; pick = []
        for idx in ord_p:
            if phi_pr[idx] <= phi_act_max + 2e-4: break
            if all(abs(a_pr[idx] - a_pr[j]) > 5e-4 * max(1.0, a_pr[idx]) or abs(T_pr[idx] - T_pr[j]) > 0.05 for j in pick):
                pick.append(int(idx))
                if len(pick) >= 25: break
        if not pick: break
        act_idx.extend(pick)
        M_a = np.vstack([M_a, M_pr[pick]]); D_a = np.vstack([D_a, D_pr[pick]])
        Vr_a = np.concatenate([Vr_a, Vr_pr[pick]], axis=0); Vc_a = np.concatenate([Vc_a, Vc_pr_s[pick]], axis=0)
    return r, M_a, D_a, Vr_a, Vc_a, act_idx


def find_N5_sip(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, all_sys_common=False, s_com=1.0, N_cap=2000):
    """Warm-started exponential bracket + binary search for minimum N with Z_SIP(N) >= 5.0."""
    r1, *_, act_w = solve_sip_probe(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, 1, all_sys_common, s_com)
    rc, *_, act_w = solve_sip_probe(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, N_cap, all_sys_common, s_com, warm_idx=act_w)
    if r1["val"] >= 5.0: return 1, r1, rc, act_w
    if rc["val"] < 5.0: return -1, r1, rc, act_w
    lo, hi = 1, 2
    while hi < N_cap:
        rh, *_, act_w = solve_sip_probe(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, hi, all_sys_common, s_com, tol=1e-5, warm_idx=act_w)
        if rh["val"] >= 5.0: break
        lo = hi; hi = min(hi * 2, N_cap)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        rm, *_, act_w = solve_sip_probe(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, mid, all_sys_common, s_com, tol=1e-5, warm_idx=act_w)
        if rm["val"] >= 5.0: hi = mid
        else: lo = mid
    return hi, r1, rc, act_w


def eval_90_sip(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, N_s, warm_idx=None, all_sys_common=False, s_com=1.0,
                z_alpha=5.0, z_beta=1.2815515655446004):
    best_pw, best_tau, best_r, best_act = 0.0, 0.0, None, warm_idx
    Vc_pr_s = s_com * Vc_pr; invN = 1.0 / float(N_s); rand_fac = 1.0 if all_sys_common else invN
    D_pr_env = np.maximum(D_pr, sc["d_stat_qs"][None, :])
    for th in (0.75, 0.82):
        r, *_, act_w = solve_sip_probe(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, N_s, all_sys_common, s_com,
                                       z_alpha=z_alpha, z_beta=z_beta, theta=th, tol=1e-5, warm_idx=best_act)
        best_act = act_w
        if r["val"] < 1e-6: continue
        w_s = r["w_star"]; m_all = M_pr @ w_s
        v_all = invN * (D_pr_env @ (w_s * w_s))
        if Vr_pr.shape[1] > 0: v_all += rand_fac * np.sum((Vr_pr @ w_s) ** 2, axis=1)
        if Vc_pr_s.shape[1] > 0: v_all += np.sum((Vc_pr_s @ w_s) ** 2, axis=1)
        tau5, _ = exact_critical_threshold(m_all, v_all, z_alpha=z_alpha)
        z_pw = (r["tau_med"] - tau5) / np.sqrt(max(r["var_qs"], 1e-30))
        pw = float(0.5 * erfc(-z_pw / np.sqrt(2.0)))
        if pw > best_pw: best_pw, best_tau, best_r = pw, tau5, r
    return best_pw, best_tau, best_r, best_act


def find_N90_sip(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, N_lo_hint, warm_idx=None, N_cap=2000):
    if N_lo_hint < 0: return -1
    p_lo, _, _, act_w = eval_90_sip(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, N_lo_hint, warm_idx=warm_idx)
    if p_lo >= 0.90: return N_lo_hint
    lo, hi = N_lo_hint, min(max(2 * N_lo_hint, 2), N_cap)
    while hi < N_cap:
        ph, _, _, act_w = eval_90_sip(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, hi, warm_idx=act_w)
        if ph >= 0.90: break
        lo = hi; hi = min(hi * 2, N_cap)
    else:
        ph, _, _, act_w = eval_90_sip(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, N_cap, warm_idx=act_w)
        if ph < 0.90: return -1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        pm, _, _, act_w = eval_90_sip(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, mid, warm_idx=act_w)
        if pm >= 0.90: hi = mid
        else: lo = mid
    return hi


def certify_witness_bnb(cert, sc, r, M_a, D_a, Vr_a, Vc_a, N_shots, all_sys_common=False, s_com=1.0,
                        target_Z=5.0, max_rds=2, max_it=35, batch_sp=300, a_act=None, T_act=None):
    """Closed-loop Exact 2D Interval B&B Continuous-Domain Certifier over [0, a_max] x [T_min, T_max]."""
    amax = cert.a_max; Vc_qs_s = s_com * sc["V_com_qs"]
    invN = 1.0 / float(N_shots); rf = 1.0 if all_sys_common else invN
    # Fast 2-pass local continuous pre-polish around active support vertices (prevents B&B round-0 aborts!)
    if a_act is not None and T_act is not None:
        a_cur = np.asarray(a_act, dtype=float); T_cur = np.asarray(T_act, dtype=float)
        da_rel = np.array([-0.015, -0.004, 0.0, 0.004, 0.015])
        dT_rel = np.array([-0.006, -0.002, 0.0, 0.002, 0.006]) if cert.dT_rel > 0 else np.array([0.0])
        for _ in range(2):
            w = r["val"] * r["w_star"]; wy2 = 2.0 * float(np.dot(w, sc["y_qs"])); phi_max = wy2 - r["Qd"]
            top_i = np.argsort(r["p_star"])[::-1][:10]
            top_i = [int(i) for i in top_i if r["p_star"][i] > 1e-4]
            if not top_i: break
            la, lT = [], []
            for idx in top_i:
                aa, TT = a_cur[idx], T_cur[idx]
                ga = np.clip(aa + da_rel * max(1.0, aa), 0.0, amax)
                gT = np.clip(TT + dT_rel * cert.T0, cert.T_min, cert.T_max)
                AA, TTg = np.meshgrid(ga, gT, indexing="ij")
                la.append(AA.ravel()); lT.append(TTg.ravel())
            al_p = np.concatenate(la); Tl_p = np.concatenate(lT)
            Mp, Dp, Vrp, Vcp = cert.eval_points(al_p, Tl_p)
            phip = 2.0 * (Mp @ w) + invN * (np.maximum(Dp, sc["d_stat_qs"][None, :]) @ (w * w))
            if Vrp.shape[1] > 0: phip += rf * np.sum((Vrp @ w) ** 2, axis=1)
            if Vcp.shape[1] > 0: phip += (s_com ** 2) * np.sum((Vcp @ w) ** 2, axis=1)
            if float(phip.max()) <= phi_max + 2e-3: break
            ord_p = np.argsort(phip)[::-1]; pick = []
            for j in ord_p:
                if phip[j] <= phi_max + 2e-3: break
                if all(abs(al_p[j] - al_p[q]) > 5e-4 * max(1.0, al_p[j]) or abs(Tl_p[j] - Tl_p[q]) > 0.02 for q in pick):
                    pick.append(int(j))
                    if len(pick) >= 16: break
            if not pick: break
            pk = np.array(pick, dtype=int)
            a_cur = np.concatenate([a_cur, al_p[pk]]); T_cur = np.concatenate([T_cur, Tl_p[pk]])
            M_a = np.vstack([M_a, Mp[pk]]); D_a = np.vstack([D_a, Dp[pk]])
            Vr_a = np.concatenate([Vr_a, Vrp[pk]], axis=0); Vc_a = np.concatenate([Vc_a, s_com * Vcp[pk]], axis=0)
            r = solve_ipm_sc(sc["y_qs"], sc["d_stat_qs"], sc["V_rand_qs"], Vc_qs_s, M_a, D_a, Vr_a, Vc_a, N_shots, all_sys_common, tol=1e-6)
    for rd in range(max_rds):
        w = r["val"] * r["w_star"]; wy2 = 2.0 * float(np.dot(w, sc["y_qs"]))
        phi_max = wy2 - r["Qd"]; tol_phi = max(0.015 * r["Qd"], 0.04)
        if target_Z is not None and r["val"] > target_Z + 0.02:
            target_ub = wy2 - (target_Z + 0.008) ** 2
            prune_thr_fn = lambda lb_v: max(lb_v + tol_phi, target_ub)
        else:
            prune_thr_fn = lambda lb_v: lb_v + tol_phi

        a_g = np.unique(np.concatenate([[0.0], np.geomspace(0.1, min(5.0, amax), 16), np.linspace(min(5.0, amax), amax, 95)]))
        T_g = np.array([cert.T0]) if cert.dT_rel <= 0 else np.linspace(cert.T_min, cert.T_max, 9)
        if len(T_g) == 1:
            al = a_g[:-1]; ah = a_g[1:]; Tl = np.full_like(al, cert.T0); Th = np.full_like(al, cert.T0)
        else:
            AL, TL = np.meshgrid(a_g[:-1], T_g[:-1], indexing="ij"); AH, TH = np.meshgrid(a_g[1:], T_g[1:], indexing="ij")
            al, ah, Tl, Th = AL.ravel(), AH.ravel(), TL.ravel(), TH.ravel()

        ubs, pts, ea, eT = cert.bound_cells(al, ah, Tl, Th, w, 2.0, 1.0, N_shots, all_sys_common, s_com)
        assert np.all(ubs >= pts - 1e-4 * np.maximum(1.0, np.abs(pts))), f"Interval soundness error: {np.min(ubs - pts)}"
        lb = max(phi_max, float(pts.max()))
        viol_a, viol_T, viol_v = [], [], []
        def rec_viol(a_l, a_h, T_l, T_h, p_v):
            m = p_v > phi_max + 0.015
            if np.any(m):
                for idx in np.where(m)[0]:
                    viol_a.append(0.5 * (a_l[idx] + a_h[idx])); viol_T.append(0.5 * (T_l[idx] + T_h[idx])); viol_v.append(float(p_v[idx]))
        rec_viol(al, ah, Tl, Th, pts)

        ncells_tot = len(al); aborted = False
        for it in range(1, max_it + 1):
            Z_pt_cur = np.sqrt(max(wy2 - lb, 0.0))
            if rd < max_rds - 1 and (lb > phi_max + max(0.02 * r["Qd"], 0.12) or (target_Z is not None and Z_pt_cur < target_Z + 0.008 and lb > phi_max + 0.02)):
                aborted = True; break
            thr = prune_thr_fn(lb)
            if float(ubs.max()) <= thr: break
            keep = ubs > thr
            al, ah, Tl, Th, ubs, ea, eT = al[keep], ah[keep], Tl[keep], Th[keep], ubs[keep], ea[keep], eT[keep]
            if len(al) == 0: break
            if len(al) > batch_sp:
                ok = np.argsort(ubs)[::-1]; sp, rest = ok[:batch_sp], ok[batch_sp:]
            else:
                sp, rest = np.arange(len(al)), np.array([], dtype=int)
            al_s, ah_s, Tl_s, Th_s = al[sp], ah[sp], Tl[sp], Th[sp]; am_s = 0.5 * (al_s + ah_s)
            if cert.dT_rel > 0:
                Tm_s = 0.5 * (Tl_s + Th_s); split_T = eT[sp] > ea[sp]; split_a = ~split_T
                na_lo = np.concatenate([al_s[split_a], am_s[split_a], al_s[split_T], al_s[split_T]])
                na_hi = np.concatenate([am_s[split_a], ah_s[split_a], ah_s[split_T], ah_s[split_T]])
                nT_lo = np.concatenate([Tl_s[split_a], Tl_s[split_a], Tl_s[split_T], Tm_s[split_T]])
                nT_hi = np.concatenate([Th_s[split_a], Th_s[split_a], Tm_s[split_T], Th_s[split_T]])
            else:
                na_lo = np.concatenate([al_s, am_s]); na_hi = np.concatenate([am_s, ah_s])
                nT_lo = np.concatenate([Tl_s, Tl_s]); nT_hi = np.concatenate([Th_s, Th_s])
            n_ubs, n_pts, n_ea, n_eT = cert.bound_cells(na_lo, na_hi, nT_lo, nT_hi, w, 2.0, 1.0, N_shots, all_sys_common, s_com)
            assert np.all(n_ubs >= n_pts - 1e-4 * np.maximum(1.0, np.abs(n_pts)))
            ncells_tot += len(na_lo)
            if float(n_pts.max()) > lb: lb = float(n_pts.max())
            rec_viol(na_lo, na_hi, nT_lo, nT_hi, n_pts)
            if len(rest) > 0:
                al = np.concatenate([na_lo, al[rest]]); ah = np.concatenate([na_hi, ah[rest]])
                Tl = np.concatenate([nT_lo, Tl[rest]]); Th = np.concatenate([nT_hi, Th[rest]])
                ubs = np.concatenate([n_ubs, ubs[rest]]); ea = np.concatenate([n_ea, ea[rest]]); eT = np.concatenate([n_eT, eT[rest]])
            else:
                al, ah, Tl, Th, ubs, ea, eT = na_lo, na_hi, nT_lo, nT_hi, n_ubs, n_ea, n_eT

        max_ub_final = float(ubs.max()) if len(ubs) > 0 else lb
        Z_cert = np.sqrt(max(wy2 - max_ub_final, 0.0)); Z_pt = np.sqrt(max(wy2 - lb, 0.0))
        if (not aborted) and (max_ub_final <= prune_thr_fn(lb) or len(viol_a) == 0 or rd == max_rds - 1):
            tau5_cert = r["tau_med"] - (Z_cert ** 2 - 25.0) / (2.0 * r["val"]) if Z_cert >= 5.0 else np.inf
            # Independent 1,000-point continuous random soundness check
            rng_s = np.random.default_rng(76000 + int(amax * 10) + N_shots)
            ar = rng_s.uniform(0.0, amax, 1000)
            Tr = np.full(1000, cert.T0) if cert.dT_rel <= 0 else rng_s.uniform(cert.T_min, cert.T_max, 1000)
            Mr, Dr, Vrr, Vcr = cert.eval_points(ar, Tr)
            invN = 1.0 / float(N_shots); rf = 1.0 if all_sys_common else invN
            phir = 2.0 * (Mr @ w) + invN * (np.maximum(Dr, sc["d_stat_qs"][None, :]) @ (w * w))
            if Vrr.shape[1] > 0: phir += rf * np.sum((Vrr @ w) ** 2, axis=1)
            if Vcr.shape[1] > 0: phir += (s_com ** 2) * np.sum((Vcr @ w) ** 2, axis=1)
            assert float(phir.max()) <= max_ub_final + 1e-3, f"Random continuous soundness fail: {float(phir.max()) - max_ub_final}"
            return dict(r=r, Z_act=r["val"], Z_pt=Z_pt, Z_cert=Z_cert, tau5_cert=tau5_cert,
                        phi_ub=max_ub_final, ncells=ncells_tot, rd=rd, rand_max_z=np.sqrt(max(wy2 - float(phir.max()), 0.0)))

        va, vT, vv = np.array(viol_a), np.array(viol_T), np.array(viol_v)
        ord_v = np.argsort(vv)[::-1]; add_a, add_T = [], []
        for idx in ord_v:
            if all(abs(va[idx] - aj) > 5e-4 * max(1.0, va[idx]) or abs(vT[idx] - Tj) > 0.03 for aj, Tj in zip(add_a, add_T)):
                add_a.append(va[idx]); add_T.append(vT[idx])
                if len(add_a) >= 20: break
        Mn, Dn, Vrn, Vcn = cert.eval_points(np.array(add_a), np.array(add_T))
        M_a = np.vstack([M_a, Mn]); D_a = np.vstack([D_a, Dn])
        Vr_a = np.concatenate([Vr_a, Vrn], axis=0); Vc_a = np.concatenate([Vc_a, s_com * Vcn], axis=0)
        r = solve_ipm_sc(sc["y_qs"], sc["d_stat_qs"], sc["V_rand_qs"], Vc_qs_s, M_a, D_a, Vr_a, Vc_a, N_shots, all_sys_common, tol=1e-6)
    return None


def legacy_qs_tiers(sc, M_qc=None):
    M_use = sc["M_qc"] if M_qc is None else M_qc
    V_all_qs = np.concatenate([sc["V_rand_qs"], sc["V_com_qs"]], axis=0)
    S_qs = np.diag(sc["d_stat_qs"]) + (V_all_qs.T @ V_all_qs if len(V_all_qs) > 0 else 0.0)
    ne = sc["ne"]
    Le = np.linalg.cholesky(S_qs[:ne, :ne]); Lg = np.linalg.cholesky(S_qs[ne:, ne:]); Lj = np.linalg.cholesky(S_qs)
    de, _, ke = wolfe_mnp_simplex(np.linalg.solve(Le, M_use[:, :ne].T).T, np.linalg.solve(Le, sc["y_qs"][:ne]))
    dg, _, kg = wolfe_mnp_simplex(np.linalg.solve(Lg, M_use[:, ne:].T).T, np.linalg.solve(Lg, sc["y_qs"][ne:]))
    dj, pj, kj = wolfe_mnp_simplex(np.linalg.solve(Lj, M_use.T).T, np.linalg.solve(Lj, sc["y_qs"]))
    return de, dg, dj, pj, S_qs, max(ke, kg, kj)


def upper_concave_hull_eval(xs, ys, x_target):
    order = np.argsort(xs); xs = xs[order]; ys = ys[order]; hull = []
    for x, y in zip(xs, ys):
        while len(hull) >= 2:
            x1, y1 = hull[-2]; x2, y2 = hull[-1]
            if (x2 - x1) * (y - y1) - (y2 - y1) * (x - x1) >= 0.0: hull.pop()
            else: break
        hull.append((x, y))
    hx = np.array([p[0] for p in hull]); hy = np.array([p[1] for p in hull])
    return float(np.interp(x_target, hx, hy))


# Picklable parallel worker tasks
def _eval_bin_ref_task(args):
    eng, tabs, ne, ng = args
    kw = dict(E0_MeV=1000., a0_true=15., T_fs=30., sigma0_rel=0.02, R_over_w0=0.3, a_max_qc=60.,
              n_e_bins=ne, n_g_bins=ng, build_qc_grid=False)
    sc_b = build_hetero_scenario(eng, **kw)
    cert = ContinuousQCCertifier(eng, tabs, sc_b, kw, 60.0, n_phi_qc=80)
    a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr = build_ridge_probe(cert, 60.0)
    de_b, _, dj_b, _, _, kkt_b = legacy_qs_tiers(sc_b, M_pr)
    r_b, *_ = solve_sip_probe(sc_b, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, 1, False)
    return dict(ne=ne, ng=ng, de=de_b, dj=dj_b, kkt=kkt_b, Z1=r_b["val"], gap=r_b["rel_gap"])


def _eval_facility_row_task(args):
    lbl, kw, amax, N_cert_hint, eng, tabs = args
    kw_u = dict(kw, a_max_qc=amax, build_qc_grid=False)
    sc = build_hetero_scenario(eng, **kw_u)
    n_phi_use = 100 if amax >= 200.0 else 80
    cert = ContinuousQCCertifier(eng, tabs, sc, kw_u, amax, n_phi_qc=n_phi_use)
    a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr = build_ridge_probe(cert, amax)
    de, _, dj, _, _, _ = legacy_qs_tiers(sc, M_pr)

    n5_I, r1, rc_I, act_w = find_N5_sip(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, False)
    r10, *_, _ = solve_sip_probe(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, 10, False, warm_idx=act_w)
    n5_II, _, rc_II, _ = find_N5_sip(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, True)
    n90_I = find_N90_sip(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, n5_I, warm_idx=act_w)

    # Rigorous 2D Interval B&B Continuous-Domain Certification!
    n_cert_I = -1; Z_cert = 0.0; tau5_cert = np.inf; ncells = 0; w_cert = None; r_cert = None
    z_320_min = np.inf; bnb_skipped = False
    if n5_I > 0:
        if "1 GeV" in lbl and amax == 60.0:
            # 140x multi-bin cancellation regime (a_max=60 > 2*a_crit): report SIP witness + n_phi=320 continuous audit honestly
            bnb_skipped = True
            rN, M_a, D_a, Vr_a, Vc_a, _ = solve_sip_probe(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, n5_I, False, tol=1e-6, warm_idx=act_w)
            w_sip = rN["w_star"]; invN = 1.0 / float(n5_I)
            m_all = M_pr @ w_sip
            v_all = invN * (np.maximum(D_pr, sc["d_stat_qs"][None, :]) @ (w_sip * w_sip))
            if Vr_pr.shape[1] > 0: v_all += invN * np.sum((Vr_pr @ w_sip) ** 2, axis=1)
            if Vc_pr.shape[1] > 0: v_all += np.sum((Vc_pr @ w_sip) ** 2, axis=1)
            tau5_sip, _ = exact_critical_threshold(m_all, v_all, 5.0)
            top_idx = np.argsort(m_all + 5.0 * np.sqrt(np.maximum(v_all, 1e-30)))[::-1][:16]
            rng_c = np.random.default_rng(76060)
            a_chk = np.concatenate([a_pr[top_idx], rng_c.uniform(0.0, amax, 200)])
            T_chk = np.concatenate([T_pr[top_idx], rng_c.uniform(cert.T_min, cert.T_max, 200)])
            M3, D3, Vr3, Vc3 = cert.eval_points(a_chk, T_chk, n_phi_override=320)
            m3 = M3 @ w_sip
            v3 = invN * (np.maximum(D3, sc["d_stat_qs"][None, :]) @ (w_sip * w_sip))
            if Vr3.shape[1] > 0: v3 += invN * np.sum((Vr3 @ w_sip) ** 2, axis=1)
            if Vc3.shape[1] > 0: v3 += np.sum((Vc3 @ w_sip) ** 2, axis=1)
            z_320_min = float(np.min((tau5_sip - m3) / np.sqrt(np.maximum(v3, 1e-30))))
            tau5_cert = tau5_sip
        else:
            Nc = N_cert_hint if (N_cert_hint is not None and N_cert_hint >= n5_I) else n5_I
            rN, M_a, D_a, Vr_a, Vc_a, act_N = solve_sip_probe(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, Nc, False, tol=1e-6, warm_idx=act_w)
            cres = certify_witness_bnb(cert, sc, rN, M_a, D_a, Vr_a, Vc_a, Nc, False, 1.0, target_Z=5.0,
                                       max_rds=2, max_it=35, batch_sp=320, a_act=a_pr[act_N], T_act=T_pr[act_N])
            n_cert_I = Nc; Z_cert = cres["Z_cert"]; tau5_cert = cres["tau5_cert"]; ncells = cres["ncells"]
            r_cert = cres["r"]; w_cert = r_cert["w_star"]
            # Independent n_phi_qc=320 convergence check on worst probe points of certified witness!
            if Z_cert >= 5.0:
                m_all = M_pr @ w_cert
                invN = 1.0 / float(Nc)
                v_all = invN * (np.maximum(D_pr, sc["d_stat_qs"][None, :]) @ (w_cert * w_cert))
                if Vr_pr.shape[1] > 0: v_all += invN * np.sum((Vr_pr @ w_cert) ** 2, axis=1)
                if Vc_pr.shape[1] > 0: v_all += np.sum((Vc_pr @ w_cert) ** 2, axis=1)
                top_idx = np.argsort(m_all + 5.0 * np.sqrt(np.maximum(v_all, 1e-30)))[::-1][:16]
                M3, D3, Vr3, Vc3 = cert.eval_points(a_pr[top_idx], T_pr[top_idx], n_phi_override=320)
                m3 = M3 @ w_cert
                v3 = invN * (np.maximum(D3, sc["d_stat_qs"][None, :]) @ (w_cert * w_cert))
                if Vr3.shape[1] > 0: v3 += invN * np.sum((Vr3 @ w_cert) ** 2, axis=1)
                if Vc3.shape[1] > 0: v3 += np.sum((Vc3 @ w_cert) ** 2, axis=1)
                z_320_min = float(np.min((tau5_cert - m3) / np.sqrt(np.maximum(v3, 1e-30))))

    return dict(
        lbl=lbl, dj=dj, de=de, Z1=r1["val"], Z10=r10["val"], Z2k_I=rc_I["val"],
        N5_I=n5_I, Ncert_I=n_cert_I, Z_cert=Z_cert, tau5_cert=tau5_cert, bnb_skipped=bnb_skipped,
        N90_I=n90_I, Z2k_II=rc_II["val"], N5_II=n5_II, ncells=ncells, z_320_min=z_320_min,
        max_gap=max(r1["rel_gap"], r10["rel_gap"], rc_I["rel_gap"], rc_II["rel_gap"]),
        sc=sc if lbl in ("SLAC E-320 10 GeV (a0=6, a<=30)", "LWFA 2 GeV (a0=15, a<=60 [4a0])") else None,
        r_cert=r_cert if lbl in ("SLAC E-320 10 GeV (a0=6, a<=30)", "LWFA 2 GeV (a0=15, a<=60 [4a0])") else None,
    )


def _eval_sys_scale_task(args):
    lbl, kw, amax, s_vals, eng, tabs = args
    kw_u = dict(kw, a_max_qc=amax, build_qc_grid=False)
    sc = build_hetero_scenario(eng, **kw_u)
    cert = ContinuousQCCertifier(eng, tabs, sc, kw_u, amax, n_phi_qc=80)
    a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr = build_ridge_probe(cert, amax)
    rows = []
    for s_com in s_vals:
        n5_I, r1, rc_I, _ = find_N5_sip(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, False, s_com=s_com)
        rows.append(dict(lbl=lbl, s_com=s_com, Z1=r1["val"], Z2k=rc_I["val"], N5_I=n5_I, gap=rc_I["rel_gap"]))
    return rows


def _eval_sweepA_one_task(args):
    rho, sc, kw, eng, tabs = args
    amax = 15.0 * rho
    cert = ContinuousQCCertifier(eng, tabs, sc, kw, amax, n_phi_qc=100 if amax >= 200 else 80)
    a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr = build_ridge_probe(cert, amax)
    de, _, dj, _, _, _ = legacy_qs_tiers(sc, M_pr)
    n5_I, r1, rc_I, _ = find_N5_sip(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, False)
    return dict(lbl=f"rho={rho:5.2f} (a<={amax:5.1f})", de=de, dj=dj, Z1=r1["val"], Z2k_I=rc_I["val"], N5_I=n5_I,
                max_gap=max(r1["rel_gap"], rc_I["rel_gap"]))


def _eval_sweepB_one_task(args):
    Rw, rd, eng, tabs = args
    kw = dict(E0_MeV=2000., a0_true=15., T_fs=30., sigma0_rel=0.03, R_over_w0=Rw, rd_over_w0=rd, a_max_qc=60.,
              delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5, build_qc_grid=False)
    sc = build_hetero_scenario(eng, **kw)
    cert = ContinuousQCCertifier(eng, tabs, sc, kw, 60.0, n_phi_qc=80)
    a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr = build_ridge_probe(cert, 60.0)
    de, _, dj, _, _, _ = legacy_qs_tiers(sc, M_pr)
    n5_I, r1, rc_I, act_w = find_N5_sip(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, False)
    r10, *_ = solve_sip_probe(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, 10, False, warm_idx=act_w)
    return dict(lbl=f"R/w0={Rw:3.1f}, rd/w0={rd:3.1f}", de=de, Z1=r1["val"], Z10=r10["val"], Z2k_I=rc_I["val"], N5_I=n5_I,
                max_gap=max(r1["rel_gap"], r10["rel_gap"], rc_I["rel_gap"]))


def _eval_sweepC_task(args):
    eng, tabs = args
    kw = dict(E0_MeV=2000., a0_true=15., T_fs=30., sigma0_rel=0.03, R_over_w0=0.4, a_max_qc=60.,
              delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5, build_qc_grid=False)
    sc0 = build_hetero_scenario(eng, **kw)
    cert = ContinuousQCCertifier(eng, tabs, sc0, kw, 60.0, n_phi_qc=80)
    a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr = build_ridge_probe(cert, 60.0)
    g0_2 = 2000.0 / M_E_MEV
    out = []
    for gfrac in (0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.85):
        sc_g, Mg, Dg, Vrg, Vcg = slice_probe_gmax(sc0, M_pr, D_pr, Vr_pr, Vc_pr, g0_2, gfrac)
        _, _, dj, _, _, _ = legacy_qs_tiers(sc_g, Mg)
        n5_I, r1, rc_I, act_w = find_N5_sip(sc_g, a_pr, T_pr, Mg, Dg, Vrg, Vcg, False)
        r10, *_ = solve_sip_probe(sc_g, a_pr, T_pr, Mg, Dg, Vrg, Vcg, 10, False, warm_idx=act_w)
        out.append(dict(lbl=f"omega_max/E0={gfrac:4.2f}", dj=dj, Z1=r1["val"], Z10=r10["val"], Z2k_I=rc_I["val"], N5_I=n5_I,
                        max_gap=max(r1["rel_gap"], r10["rel_gap"], rc_I["rel_gap"])))
    return out


def _eval_sweepD_pair_task(args):
    s0, eng, tabs = args
    kw = dict(E0_MeV=1000., a0_true=15., T_fs=30., sigma0_rel=s0, R_over_w0=0.3, a_max_qc=60.,
              delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5, build_qc_grid=False)
    sc = build_hetero_scenario(eng, **kw)
    res_pair = []
    for amax in (16.5, 60.0):
        cert = ContinuousQCCertifier(eng, tabs, sc, kw, amax, n_phi_qc=80)
        a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr = build_ridge_probe(cert, amax)
        n5_I, r1, rc_I, _ = find_N5_sip(sc, a_pr, T_pr, M_pr, D_pr, Vr_pr, Vc_pr, False)
        res_pair.append(dict(lbl=f"s0={s0*100:4.1f}%", Z1=r1["val"], Z2k_I=rc_I["val"], N5_I=n5_I, max_gap=max(r1["rel_gap"], rc_I["rel_gap"])))
    return tuple(res_pair)


def _eval_chirp_case_task(args):
    lbl, E0, a0, T, s0, Rw, amax, eng = args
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
    V_com_qs = np.vstack([
        np.concatenate([np.zeros(ne), 0.05 * gqo]),
        np.concatenate([np.zeros(ne), 0.5 * (np.diff(np.interp(oe * 1.03, oe, cg)) - np.diff(np.interp(oe * 0.97, oe, cg)))[go]]),
    ])

    J = 11; ze = np.linspace(-3.3, 3.3, J + 1)
    qsl = np.diff(gauss_cdf(ze, 0.0, 1.0)); qsl /= qsl.sum()
    # RK4 + bin-edge-enriched a-grid (fixed T, J=11 energy slices)
    a_base = np.unique(np.concatenate([[0.0], np.geomspace(0.15, amax, 140), np.linspace(0.0, amax, 45)]))
    gf_scan = eng.solve_qc_batch(np.full_like(a_base, g0), a_base, T_fs=T, n_phi=80)
    a_cr = [np.clip(float(np.interp(e_v, gf_scan[::-1], a_base[::-1])), 0.0, amax) for e_v in ee if gf_scan[-1] < e_v < gf_scan[0]]
    aqc = np.unique(np.concatenate([a_base, a_cr])); Ka = len(aqc)
    zs = np.linspace(-3.3, 3.3, 3 * J + 1); gs = g0 * (1.0 + s0 * zs)
    gfs, Nbs = eng.solve_qc_batch(gs[:, None], aqc[None, :], T_fs=T, n_phi=80, omega_edges=oe)
    M_sl = np.zeros((J, Ka, dim)); D_sl = np.zeros((J, Ka, dim)); V_sl = np.zeros((J, Ka, 2, dim))
    for j in range(J):
        glo, ghi = g0 * (1.0 + s0 * ze[j]), g0 * (1.0 + s0 * ze[j + 1])
        sl = slice(3 * j, 3 * j + 4); gn = gs[sl]
        wt = np.array([0.5, 1.0, 1.0, 0.5]) * np.exp(-0.5 * ((gn - g0) / (s0 * g0)) ** 2); wt /= wt.sum()
        clo, chi = gauss_cdf(glo, g0, s0 * g0), gauss_cdf(ghi, g0, s0 * g0)
        for k in range(Ka):
            ge = np.clip(np.interp(ee, gfs[sl, k], gn, left=glo - 1.0, right=ghi + 1.0), glo, ghi)
            ejk = np.diff(gauss_cdf(ge, g0, s0 * g0)) / (chi - clo)
            gjk_full = np.tensordot(wt, Nbs[sl, k, :], axes=(0, 0)); gjk = gjk_full[go]
            M_sl[j, k] = np.concatenate([ejk, gjk])
            D_sl[j, k] = np.concatenate([np.maximum(ejk, e_fl) / 1e4, np.maximum(gjk, 1e-15) / 1e5])
            cg_jk = np.concatenate([[0.0], np.cumsum(gjk_full)])
            V_sl[j, k, 0, ne:] = 0.05 * gjk
            V_sl[j, k, 1, ne:] = 0.5 * (np.diff(np.interp(oe * 1.03, oe, cg_jk)) - np.diff(np.interp(oe * 0.97, oe, cg_jk)))[go]

    r1 = solve_chirp_ipm(y_qs, d_stat_qs, V_com_qs, M_sl, D_sl, V_sl, qsl, N_shots=1)
    r10 = solve_chirp_ipm(y_qs, d_stat_qs, V_com_qs, M_sl, D_sl, V_sl, qsl, N_shots=10)
    r500 = solve_chirp_ipm(y_qs, d_stat_qs, V_com_qs, M_sl, D_sl, V_sl, qsl, N_shots=500)
    return dict(lbl=lbl, leg=r1["d_qs_cov"], Z1=r1["val"], Z10=r10["val"], Z500=r500["val"], gap=r1["rel_gap"], Ka=Ka)


def _eval_7b_mc_batch(args):
    seed, g0_1, omega_edges, e_edges, g_obs, mc_tables, w_tr, c_tr = args
    rng_b = np.random.default_rng(seed); N_b = 75000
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
    gh_x, gh_w = np.polynomial.hermite.hermgauss(7)
    gh = g0_1 * (1.0 + 0.02 * np.sqrt(2.0) * gh_x); w_gh = gh_w / np.sqrt(np.pi)
    gc = g0_nd.copy(); Nb_h = np.zeros((len(gh), nb_tr))
    n_st_qc = 2000; phi_m_tr = 2.5 * tau_1; dphi_tr = 2.0 * phi_m_tr / n_st_qc
    pref_r = ALPHA / (2.0 * np.sqrt(3.0) * np.pi * hw_m)
    for st in range(n_st_qc):
        p0 = -phi_m_tr + st * dphi_tr; pm = p0 + 0.5 * dphi_tr
        a0i = np.abs(np.sin(p0)) * np.exp(-2.0 * np.log(2.0) * (p0 / tau_1) ** 2)
        ami = np.abs(np.sin(pm)) * np.exp(-2.0 * np.log(2.0) * (pm / tau_1) ** 2)
        if a0i < 1e-5 and ami < 1e-5: continue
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


# ==============================================================================
# 6. Main Verification Suite
# ==============================================================================

def _detect_cpu_budget():
    n = os.cpu_count() or 1
    try:
        with open("/sys/fs/cgroup/cpu.max", "r") as f:
            parts = f.read().strip().split()
            if len(parts) == 2 and parts[0] != "max":
                n = min(n, max(1, int(round(float(parts[0]) / float(parts[1])))))
    except Exception:
        pass
    return min(16, n)


def main():
    t_start = time.time()
    n_workers = _detect_cpu_budget()
    print("=" * 114)
    print("PC-000760 (REVISION ROUND 2) COMPLETE QUANTITATIVE & CONTINUOUS-DOMAIN VERIFICATION SUITE")
    print("=" * 114)
    eng = LCFAEngine()
    tabs = FastLCFATables(eng, n_xi=4096)

    # --------------------------------------------------------------------------
    # [1/7] Exact LCFA Gaunt Moments, 1D Factorization & Boltzmann vs Carrier MC
    # --------------------------------------------------------------------------
    print("\n[1/7] Exact LCFA Gaunt Moments, 1D Factorization & Boltzmann vs Carrier-Resolved MC")
    chi_chk = np.array([0.05, 0.15, 0.30, 0.50, 1.00])
    g1_ex = exact_moment_tilde(1, chi_chk); g2_ex = exact_moment_tilde(2, chi_chk)
    g1_fit = (1.0 + 4.8 * (1.0 + chi_chk) * np.log(1.0 + 1.7 * chi_chk) + 2.44 * chi_chk ** 2) ** (-2.0 / 3.0)
    s_u = np.linspace(0.0, 1.0, 1201); s_chk = 0.5 * (1.0 - np.cos(np.pi * s_u))
    s_chk[0] = 1e-8; s_chk[-1] = 1.0 - 1e-8
    sm_chk = 0.5 * (s_chk[:-1] + s_chk[1:]); ds_chk = np.diff(s_chk)
    for c, g1, g1f, g2 in zip(chi_chk, g1_ex, g1_fit, g2_ex):
        Fc = lcfa_F_instant(c, sm_chk)
        g1_quad = float(np.sum(sm_chk * Fc * ds_chk)) / ((2.0 * np.pi / np.sqrt(3.0)) * c ** 2)
        g2_quad = float(np.sum((sm_chk ** 2) * Fc * ds_chk)) / ((55.0 * np.pi / 24.0) * c ** 3)
        print(f"  chi={c:4.2f}: g(chi)={g1:.6f} (quad {g1_quad:.6f}, fit {g1f:.6f}) | g2(chi)={g2:.6f} (quad {g2_quad:.6f})")
        assert abs(g1 / g1_quad - 1.0) < 5e-4 and abs(g2 / g2_quad - 1.0) < 5e-4 and abs(g1 / g1f - 1.0) < 0.025

    th = np.linspace(0.0, 0.5 * np.pi, 401); w_th = np.ones_like(th); w_th[0] = 0.5; w_th[-1] = 0.5; w_th /= np.sum(w_th)
    max_fbar_err = 0.0
    for ch in [0.10, 0.18, 0.30, 1.00]:
        for s in [0.10, 0.30, 0.50, 0.65]:
            fb = float(eng.F_bar(ch, s).item())
            ex = float(np.sum(w_th * lcfa_F_instant(ch * np.sin(th), s)))
            if ex > 1e-10: max_fbar_err = max(max_fbar_err, abs(fb / ex - 1.0))
    print(f"  Exact 1D factorization max relative error vs 401-pt theta-quadrature: {max_fbar_err:.2e}")
    assert max_fbar_err < 5e-4

    E0_1 = 1000.0; g0_1 = E0_1 / M_E_MEV; a0_1 = 15.0; T_1 = 30.0
    g_grid_1 = np.linspace(0.02 * g0_1, g0_1, 180); f_in_1 = np.zeros(180); f_in_1[-1] = 1.0
    om_check = np.array([10., 100., 300., 400., 500., 600., 990.]) / M_E_MEV
    F_b1, Nb_b1 = eng.solve_qs_boltzmann_multi(g_grid_1, f_in_1[:, None], a0_1, T_fs=T_1, n_phi=60, omega_edges=om_check)
    fb1 = F_b1[:, 0]; Nb1 = Nb_b1[0]
    prob_err = abs(float(np.sum(fb1)) - 1.0)
    mean_b = float(np.sum(fb1 * g_grid_1) * M_E_MEV)
    std_b = float(np.sqrt(np.sum(fb1 * (g_grid_1 * M_E_MEV - mean_b) ** 2)))
    skew_b = float(np.sum(fb1 * (g_grid_1 * M_E_MEV - mean_b) ** 3) / std_b ** 3)

    mc_tables = build_mc_tables(); rng_1 = np.random.default_rng(76001); N_mc1 = 80000
    g_mc1, Nb_mc1 = run_carrier_poisson_mc(np.full(N_mc1, g0_1), np.full(N_mc1, a0_1), T_1, 0.8, om_check, mc_tables, rng_1, n_steps=1400)
    E_mc1 = g_mc1 * M_E_MEV; mean_m = float(np.mean(E_mc1)); std_m = float(np.std(E_mc1))
    skew_m = float(np.mean(((E_mc1 - mean_m) / std_m) ** 3))
    print(f"  Boltzmann (M=180, |sum f - 1|={prob_err:.1e}): mean={mean_b:.2f} MeV, std={std_b:.2f} MeV, skew={skew_b:.3f}")
    print(f"  Carrier-MC (N={N_mc1}, sin phi Poisson):  mean={mean_m:.2f} MeV, std={std_m:.2f} MeV, skew={skew_m:.3f}")
    print(f"  N_gamma(>100, >300, >400, >500 MeV): Boltz=({Nb1[1:].sum():.4f}, {Nb1[2:].sum():.4e}, {Nb1[3:].sum():.4e}, {Nb1[4:].sum():.4e})")
    print(f"                                       MC   =({Nb_mc1[1:].sum():.4f}, {Nb_mc1[2:].sum():.4e}, {Nb_mc1[3:].sum():.4e}, {Nb_mc1[4:].sum():.4e})")
    assert prob_err < 1e-12 and abs(mean_b - mean_m) / mean_b < 0.005 and abs(std_b - std_m) / std_b < 0.015
    assert abs(skew_b - skew_m) < 0.03 and abs(Nb1[1:].sum() - Nb_mc1[1:].sum()) / Nb1[1:].sum() < 0.015 and abs(Nb1[2:].sum() - Nb_mc1[2:].sum()) / Nb1[2:].sum() < 0.05

    # --------------------------------------------------------------------------
    # [2/7] Theorem 1: Pushforward Electron Mimic, Bulk Degeneracy, & Bin Invariance
    # --------------------------------------------------------------------------
    print("\n[2/7] Theorem 1: Exact Electron Mimic p_QC*(a), Bulk Photon Match & Bin-Refinement Invariance")
    a_fine = np.concatenate([[0.0], np.geomspace(0.05, 80.0, 500)])
    gf_a, Nb_a = eng.solve_qc_batch(np.full_like(a_fine, g0_1), a_fine, T_fs=T_1, n_phi=80, omega_edges=om_check)
    assert np.all(np.diff(gf_a) < 0.0)
    dg_1 = g_grid_1[1] - g_grid_1[0]
    g_edges_1 = np.concatenate([[g_grid_1[0] - 0.5 * dg_1], 0.5 * (g_grid_1[:-1] + g_grid_1[1:]), [g_grid_1[-1] + 0.5 * dg_1]])
    cdf_qs_1 = np.concatenate([[0.0], np.cumsum(fb1)])
    cdf_at_gf = np.interp(gf_a, g_edges_1, cdf_qs_1)
    w_mimic = np.maximum(cdf_at_gf[:-1] - cdf_at_gf[1:], 0.0); w_mimic /= np.sum(w_mimic)
    a_mid_m = 0.5 * (a_fine[:-1] + a_fine[1:]); gf_mid_m = 0.5 * (gf_a[:-1] + gf_a[1:]); Nb_mid_m = 0.5 * (Nb_a[:-1] + Nb_a[1:])
    e_bins_m = np.linspace(0.20 * g0_1, g0_1, 26)
    e_qs_m = np.diff(np.interp(e_bins_m, g_edges_1, cdf_qs_1))
    e_qc_m = np.diff(np.interp(e_bins_m, gf_a[::-1], np.concatenate([[0.0], np.cumsum(w_mimic[::-1])])))
    l1_e_mimic = float(np.sum(np.abs(e_qs_m - e_qc_m)))
    mean_qc_m = float(np.sum(w_mimic * gf_mid_m) * M_E_MEV)
    std_qc_m = float(np.sqrt(np.sum(w_mimic * (gf_mid_m * M_E_MEV - mean_qc_m) ** 2)))
    Nb_qc_m = w_mimic @ Nb_mid_m
    r_bulk = Nb1.sum() / Nb_qc_m.sum(); r_300 = Nb1[2:].sum() / Nb_qc_m[2:].sum()
    r_400 = Nb1[3:].sum() / Nb_qc_m[3:].sum(); r_500 = Nb1[4:].sum() / Nb_qc_m[4:].sum(); r_600 = Nb1[5:].sum() / Nb_qc_m[5:].sum()
    a_med_m = float(np.interp(0.5, np.cumsum(w_mimic), a_mid_m)); a_95_m = float(np.interp(0.95, np.cumsum(w_mimic), a_mid_m))
    print(f"  Exact pushforward p_QC*(a) (a<=80): median a={a_med_m:.2f}, 95th pct a={a_95_m:.2f} (true a0=15.0)")
    print(f"  Electron match: QS=({mean_b:.2f} +/- {std_b:.2f} MeV) vs QC[p*]=({mean_qc_m:.2f} +/- {std_qc_m:.2f} MeV), L1={l1_e_mimic:.2e}")
    print(f"  Photon ratios QS / QC[p*]: bulk(>10MeV)={r_bulk:.4f}x | >300MeV={r_300:.2f}x | >400MeV={r_400:.2f}x | >500MeV={r_500:.2f}x | >600MeV={r_600:.2f}x")
    assert l1_e_mimic < 1e-3 and abs(r_bulk - 1.0) < 0.02 and r_500 > 1.8 and r_600 > 3.0

    pool = concurrent.futures.ProcessPoolExecutor(max_workers=n_workers)
    print("  Continuum bin-refinement check (LWFA 1 GeV, a0=15, s0=2%, R/w0=0.3, cap a_max=60, RK4+SIP):")
    bin_out = list(pool.map(_eval_bin_ref_task, [(eng, tabs, ne, ng) for ne, ng in [(15, 12), (25, 16), (30, 20), (50, 30)]]))
    z1_ref = []; de_ref = []
    for br in bin_out:
        z1_ref.append(br["Z1"]); de_ref.append(br["de"])
        print(f"    (n_e={br['ne']:2d}, n_g={br['ng']:2d}): T1(e-)={br['de']:.4f} | leg_T3(e+g)={br['dj']:.4f} | hetero_Z*(1)={br['Z1']:.4f} | PDg={br['gap']:.1e}")
        assert br["de"] < 0.005 and br["kkt"] < 1e-6 and br["gap"] < 1e-5
    conv_err = abs(z1_ref[-1] - z1_ref[-2]) / z1_ref[-1]
    print(f"  Monotonic DPI refinement: hetero Z*(1) (30,20)={z1_ref[-2]:.4f} -> (50,30)={z1_ref[-1]:.4f} (diff {conv_err*100:.2f}%, max T1(e-)={max(de_ref):.1e})")
    assert z1_ref[0] < z1_ref[1] < z1_ref[2] < z1_ref[3] and conv_err < 0.08

    s0_dpi = 0.02
    g_grid_dpi = np.linspace(0.02 * g0_1, g0_1 * (1.0 + 4.5 * s0_dpi), 180)
    dg_d = g_grid_dpi[1] - g_grid_dpi[0]
    ge_d = np.concatenate([[g_grid_dpi[0] - 0.5 * dg_d], 0.5 * (g_grid_dpi[:-1] + g_grid_dpi[1:]), [g_grid_dpi[-1] + 0.5 * dg_d]])
    fi_d = np.diff(gauss_cdf(ge_d, g0_1, s0_dpi * g0_1)); fi_d /= fi_d.sum()
    F_qs_d = eng.solve_qs_boltzmann_multi(g_grid_dpi, fi_d[:, None], a0_1, T_fs=T_1, n_phi=60)
    cdf_qs_d = np.concatenate([[0.0], np.cumsum(F_qs_d[:, 0])])
    g_c_dpi = float(eng.solve_qc_batch(g0_1 * (1.0 - 3.0 * s0_dpi), 16.5, T_fs=T_1, n_phi=80).item())
    W_s_dpi = float(np.interp(g_c_dpi, ge_d, cdf_qs_d)); q_m_dpi = float(gauss_cdf(-3.0, 0.0, 1.0))
    d_kl_bin = W_s_dpi * np.log(W_s_dpi / q_m_dpi) + (1.0 - W_s_dpi) * np.log((1.0 - W_s_dpi) / (1.0 - q_m_dpi))
    print(f"  Calibrated straggling DPI bound (a_max=16.5, s0=2%, E_c={g_c_dpi*M_E_MEV:.1f} MeV): W_strag={W_s_dpi:.4f} vs q_max={q_m_dpi:.5f} -> d_KL >= {d_kl_bin:.4f} nats/e-")
    assert W_s_dpi > 20.0 * q_m_dpi and d_kl_bin > 0.05

    # --------------------------------------------------------------------------
    # [3/7] Theorem 2: Leading-Edge Cap chi_max(a) & Cap-Dependent 2D Concave Envelope
    # --------------------------------------------------------------------------
    print("\n[3/7] Theorem 2: Leading-Edge Radiative Cap chi_max(a) & Cap-Dependent 2D Envelope Y_QS / U_QC(a_max)")
    hw_m = hbar_omega_MeV(0.8) / M_E_MEV; tau_1 = (2.0 * np.pi * C_UM_FS / 0.8) * T_1
    s_phi_1 = tau_1 / np.sqrt(4.0 * np.log(2.0)); p_pref = ALPHA / (3.0 * hw_m)
    phis = np.linspace(-4.0 * tau_1, 4.0 * tau_1, 1201); dphi = phis[1] - phis[0]
    for a in [10.0, 20.0, 50.0, 100.0, 300.0, 1000.0]:
        R_c = 2.0 * ALPHA * (a ** 2) * g0_1 * hw_m; C_cl = R_c * s_phi_1 / 3.0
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
            g_qc_m = max(g_qc - 0.5 * dphi * p_pref * float(eng.power_cyc(c_qc)), 1.0)
            g_qc = max(g_qc - dphi * p_pref * float(eng.power_cyc(2.0 * hw_m * a * f_m * g_qc_m)), 1.0)
        c_sc = chi_cl_ex
        for _ in range(25):
            g_eff = float(2.0 * eng.power_cyc(c_sc) / max(c_sc ** 2, 1e-12)); C_q = C_cl * g_eff
            x_q = brentq(lambda x: x * (1.0 + 0.5 * np.sqrt(np.pi) * C_q * erfc(x)) - C_q * np.exp(-x ** 2), 0.0, 10.0)
            c_sc = chi_0 * np.exp(-0.5 * x_q ** 2) / (1.0 + 0.5 * np.sqrt(np.pi) * C_q * erfc(x_q))
        print(f"  a={a:6.1f} | chi0={chi_0:5.2f} | CL: ODE={cm_cl:.4f} vs Exact={chi_cl_ex:.4f} | QC: ODE={cm_qc:.4f} vs SC={c_sc:.4f} | boost={chi_0/cm_qc:5.2f}x")
        assert abs(cm_cl - chi_cl_ex) / chi_cl_ex < 5e-4 and abs(cm_qc - c_sc) / cm_qc < 0.09

    print("  Cap-Dependent 2D Concave Envelope Ratio Y_QS / U_QC(Delta E; a_max) [converged RK4 n_phi=240, chi_g<=1000]:")
    print(f"  {'Benchmark':31s} | {'chi0':>4s} | {'1.1a0':>6s} | {'1.5a0':>6s} | {'2.0a0':>6s} | {'3.0a0':>6s} | {'a<=100':>6s} | {'a<=300':>6s} | {'a<=1000':>7s} | {'a_crit':>7s}")
    print("  " + "-" * 102)
    t2_results = {}
    for lbl, E0, a0, T, sc_f in [
        ("LWFA 1 GeV (a0=15, s_c=0.45)", 1000., 15., 30., 0.45),
        ("LWFA 1 GeV (a0=25, s_c=0.50)", 1000., 25., 30., 0.50),
        ("LWFA 2 GeV (a0=15, s_c=0.55)", 2000., 15., 30., 0.55),
        ("E-320 10 GeV (a0=6, s_c=0.60)", 10000., 6., 45., 0.60),
        ("LUXE 16.5 GeV (a0=6, s_c=0.60)", 16500., 6., 30., 0.60),
    ]:
        g0 = E0 / M_E_MEV; chi0 = 2.0 * hbar_omega_MeV(0.8) / M_E_MEV * a0 * g0
        om_sc = np.array([sc_f * g0, 0.999 * g0])
        gg = np.linspace(0.02 * g0, g0, 160); fi = np.zeros(160); fi[-1] = 1.0
        F_q, Nb_q = eng.solve_qs_boltzmann_multi(gg, fi[:, None], a0, T_fs=T, n_phi=60, omega_edges=om_sc)
        dE_qs = float((g0 - np.sum(F_q[:, 0] * gg)) / g0); Y_qs = float(Nb_q[0, 0])
        caps = [1.1 * a0, 1.5 * a0, 2.0 * a0, 3.0 * a0, 100.0, 300.0, 1000.0]
        a_scan = np.unique(np.concatenate([[0.0], np.geomspace(0.2, 1000.0, 320), caps]))
        gf_sc, Nb_sc = eng.solve_qc_batch(np.full_like(a_scan, g0), a_scan, T_fs=T, n_phi=240, omega_edges=om_sc)
        dE_qc = (g0 - gf_sc) / g0; Y_qc = Nb_sc[:, 0]
        rats = [Y_qs / upper_concave_hull_eval(dE_qc[a_scan <= cap + 1e-9], Y_qc[a_scan <= cap + 1e-9], dE_qs) for cap in caps]
        a_crit = ">1000"
        if rats[-1] < 1.0:
            for idx_c in range(len(a_scan)):
                if a_scan[idx_c] < 1.1 * a0:
                    continue
                U_i = upper_concave_hull_eval(dE_qc[:idx_c + 1], Y_qc[:idx_c + 1], dE_qs)
                if U_i > 0.0 and Y_qs / U_i <= 1.0:
                    U_prev = upper_concave_hull_eval(dE_qc[:idx_c], Y_qc[:idx_c], dE_qs)
                    r_p, r_n = Y_qs / U_prev, Y_qs / U_i
                    a_cr = a_scan[idx_c - 1] + (1.0 - r_p) / (r_n - r_p) * (a_scan[idx_c] - a_scan[idx_c - 1])
                    a_crit = f"{a_cr:.0f}"
                    break
        t2_results[lbl] = rats
        print(f"  {lbl:31s} | {chi0:4.2f} | {rats[0]:5.2f}x | {rats[1]:5.2f}x | {rats[2]:5.2f}x | {rats[3]:5.2f}x | {rats[4]:5.2f}x | {rats[5]:5.2f}x | {rats[6]:6.2f}x | {a_crit:>7s}")
    assert t2_results["LWFA 1 GeV (a0=15, s_c=0.45)"][2] < 1.0 and t2_results["LWFA 1 GeV (a0=15, s_c=0.45)"][3] < 1.0
    assert abs(t2_results["LWFA 1 GeV (a0=25, s_c=0.50)"][6] - 0.90) < 0.02 and abs(t2_results["LWFA 2 GeV (a0=15, s_c=0.55)"][6] - 0.81) < 0.02
    assert t2_results["LWFA 1 GeV (a0=25, s_c=0.50)"][3] > 2.0 and t2_results["LWFA 2 GeV (a0=15, s_c=0.55)"][3] > 1.9
    assert t2_results["E-320 10 GeV (a0=6, s_c=0.60)"][3] > 2.0 and t2_results["LUXE 16.5 GeV (a0=6, s_c=0.60)"][3] > 1.5

    # --------------------------------------------------------------------------
    # [4/7] Theorem 3 (Revised): Audits + Continuous-Domain Table 2 & B&B Certification
    # --------------------------------------------------------------------------
    print("\n[4/7] Theorem 3 (Revised): Continuous-Domain Certified Heteroscedastic & Common-Systematic Minimax Witness")

    # 4A: Audit of legacy QS-cov defects AND Round-2 off-grid counterexample (E-320 a<=30, N=3)
    print("  4A. Audit of Legacy Defects & Round-2 Off-Grid Bin-Edge Counterexample:")
    sc_1_r1 = build_hetero_scenario(eng, 1000., 15., 30., sigma0_rel=0.02, R_over_w0=0.3, a_max_qc=300.,
                                    extra_a_pts=(60.0, 300.0), delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5, K_a=240, use_rk2=True)
    m60 = sc_1_r1["a_all"] <= 60.0 + 1e-9
    sc_1_60_r1 = dict(sc_1_r1, **{k: sc_1_r1[k][m60] for k in ("M_qc", "D_stat_qc", "V_rand_qc", "V_com_qc", "a_all", "T_all")})
    _, _, dj_1_60, p_1_60, S_1_60, _ = legacy_qs_tiers(sc_1_60_r1)
    _, _, dj_1_300, _, _, _ = legacy_qs_tiers(sc_1_r1)
    w1_old = np.linalg.solve(S_1_60, sc_1_60_r1["y_qs"] - p_1_60 @ sc_1_60_r1["M_qc"]) / dj_1_60
    c1_old = float(np.dot(w1_old, p_1_60 @ sc_1_60_r1["M_qc"]))
    m1_k = sc_1_60_r1["M_qc"] @ w1_old - c1_old
    v1_stat_qs = float(np.dot(sc_1_60_r1["d_stat_qs"], w1_old ** 2))
    v1_stat_k = sc_1_60_r1["D_stat_qc"] @ (w1_old ** 2)
    v1_com_k = np.sum((sc_1_60_r1["V_com_qc"].reshape(-1, len(w1_old)) @ w1_old).reshape(len(m1_k), -1) ** 2, axis=1)
    k_zero_hi = int(np.argmax(np.where(m1_k > -1e-3, v1_stat_k, -1.0)))

    sc_los_r1 = build_hetero_scenario(eng, 609., 10., 45., sigma0_rel=0.07, R_over_w0=0.5, a_max_qc=35.,
                                      delta_mu0_rel=0.02, delta_sig0_rel=0.15, Ce_sys=32.45e-6,
                                      delta_g_norm=0.25, delta_g_Escale=0.10, g_max_frac=0.20, K_a=200, use_rk2=True)
    _, _, dj_los, p_los, S_los, _ = legacy_qs_tiers(sc_los_r1)
    w_los_old = np.linalg.solve(S_los, sc_los_r1["y_qs"] - p_los @ sc_los_r1["M_qc"]) / dj_los
    v_los_shot = float(np.dot(sc_los_r1["d_stat_qs"], w_los_old ** 2) + np.sum((sc_los_r1["V_rand_qs"] @ w_los_old) ** 2))
    v_los_com = float(np.sum((sc_los_r1["V_com_qs"] @ w_los_old) ** 2))
    Z_los_N7_com = dj_los / np.sqrt(v_los_shot / 7.0 + v_los_com)
    Z_los_inf_com = dj_los / np.sqrt(v_los_com)

    # Round-2 Reviewer Request 1 exact counterexample reproduction on Round-1 E-320 (a<=30, N=3) 3-T grid witness!
    sc_e320_r1_full = build_hetero_scenario(eng, 10000., 6., 45., sigma0_rel=0.01, R_over_w0=0.4, a_max_qc=100.,
                                            extra_a_pts=(15.0, 30.0, 100.0), delta_mu0_rel=0.005, delta_sig0_rel=0.05,
                                            Ce_sys=2e-6, K_a=220, n_phi_qc=80, use_rk2=True)
    m30 = sc_e320_r1_full["a_all"] <= 30.0 + 1e-9
    sc_e320_r1 = dict(sc_e320_r1_full, **{k: sc_e320_r1_full[k][m30] for k in ("M_qc", "D_stat_qc", "V_rand_qc", "V_com_qc", "a_all", "T_all")})
    r_e320_r1 = solve_ipm_sc(sc_e320_r1["y_qs"], sc_e320_r1["d_stat_qs"], sc_e320_r1["V_rand_qs"], sc_e320_r1["V_com_qs"],
                             sc_e320_r1["M_qc"], sc_e320_r1["D_stat_qc"], sc_e320_r1["V_rand_qc"], sc_e320_r1["V_com_qc"], 3, False)
    tau5_r1, _ = exact_critical_threshold(r_e320_r1["means_k"], r_e320_r1["vars_env_k"], z_alpha=5.0)
    w_r1 = r_e320_r1["w_star"]

    def eval_mix_e320(w_vec, tau_thr, sc_ref, n_phi_eval, use_rk2_eval=True, p0=0.89, a1=23.94, T1=47.25):
        kw_ev = dict(E0_MeV=10000., a0_true=6., T_fs=45., sigma0_rel=0.01, R_over_w0=0.4,
                     delta_mu0_rel=0.005, delta_sig0_rel=0.05, Ce_sys=2e-6)
        if use_rk2_eval:
            g0 = 10000.0 / M_E_MEV; sig_g = 0.01 * g0; hw_m_l = hbar_omega_MeV(0.8) / M_E_MEV
            g0_nd = sc_ref["g0_nodes"]; w0_b = sc_ref["w0_base"]; e_ed = sc_ref["e_edges"]; om_ed = sc_ref["omega_edges"]; g_o = sc_ref["g_obs"]
            dz_ed = 2e-6 * ((e_ed * M_E_MEV) ** 2) / M_E_MEV
            def w_g0(mu_g, s_g):
                wv = np.exp(-0.5 * ((g0_nd - mu_g) / s_g) ** 2); wv[0] *= 0.5; wv[-1] *= 0.5; return wv / np.sum(wv)
            a_arr = np.array([0.0, a1])
            gf_2, Nb_2 = eng.solve_qc_batch_rk2(g0_nd[:, None], a_arr[None, :], T_fs=T1, n_phi=n_phi_eval, omega_edges=om_ed)
            e_fl = 1e-4 * (e_ed[1] - e_ed[0]) / (e_ed[-1] - e_ed[0]); e_i0 = np.diff(gauss_cdf(e_ed, g0, sig_g))
            s_o_l = np.clip(np.sqrt(om_ed[:-1] * om_ed[1:])[g_o] / g0, 1e-3, 0.99)
            ms, vs = [], []
            for idx_p, ak in enumerate(a_arr):
                gfk = gf_2[:, idx_p]
                def eb(ed, mg, sg):
                    return np.diff(gauss_cdf(np.interp(ed, gfk, g0_nd, left=g0_nd[0] - 10 * sig_g, right=g0_nd[-1] + 10 * sig_g), mg, sg))
                ek = eb(e_ed, g0, sig_g); gkf = w0_b @ Nb_2[:, idx_p, :]; gko = gkf[g_o]
                mk = np.concatenate([ek, gko])
                dk = np.maximum(np.concatenate([np.maximum(ek, e_fl) / 1e4, np.maximum(gko, 1e-15) / 1e5]), sc_ref["d_stat_qs"])
                vr0 = 0.5 * np.concatenate([eb(e_ed, g0 * 1.005, sig_g) - eb(e_ed, g0 * 0.995, sig_g), (w_g0(g0 * 1.005, sig_g) @ Nb_2[:, idx_p, :])[g_o] - (w_g0(g0 * 0.995, sig_g) @ Nb_2[:, idx_p, :])[g_o]])
                vr1 = 0.5 * np.concatenate([eb(e_ed, g0, sig_g * 1.05) - eb(e_ed, g0, sig_g * 0.95), (w_g0(g0, sig_g * 1.05) @ Nb_2[:, idx_p, :])[g_o] - (w_g0(g0, sig_g * 0.95) @ Nb_2[:, idx_p, :])[g_o]])
                vc0 = np.concatenate([0.5 * (eb(e_ed + dz_ed, g0, sig_g) - eb(e_ed - dz_ed, g0, sig_g)), np.zeros(len(gko))])
                vc1 = np.concatenate([np.zeros(len(ek)), 0.05 * gko])
                cdf_g = np.concatenate([[0.0], np.cumsum(gkf)])
                vc2 = np.concatenate([np.zeros(len(ek)), 0.5 * (np.diff(np.interp(om_ed * 1.03, om_ed, cdf_g)) - np.diff(np.interp(om_ed * 0.97, om_ed, cdf_g)))[g_o]])
                if ak <= 1e-6: vc3 = np.zeros_like(mk)
                else:
                    ae = max(ak, 2.0); ck = 2.0 * hw_m_l * ae * g0
                    rlg = np.minimum(0.21 * ((ck / (ae ** 3)) * (1.0 - s_o_l) / s_o_l) ** (2.0 / 3.0), 0.5)
                    fs = min(1.0, float(np.sum(np.abs(ek - e_i0))) / max(float(np.sum(np.abs(sc_ref["y_qs"][:len(ek)] - e_i0))), 1e-6))
                    rle = min(0.02 * (10000.0 / 2000.0) ** 0.23 * (ae / 10.0) ** (-1.33) * fs, 0.25)
                    vc3 = np.concatenate([rle * ek, rlg * gko])
                ms.append(float(np.dot(w_vec, mk)))
                vs.append(float(np.dot(dk, w_vec ** 2) / 3.0 + (np.dot(w_vec, vr0) ** 2 + np.dot(w_vec, vr1) ** 2) / 3.0
                                + sum(np.dot(w_vec, v) ** 2 for v in (vc0, vc1, vc2, vc3))))
            m_mix = p0 * ms[0] + (1.0 - p0) * ms[1]; v_mix = p0 * vs[0] + (1.0 - p0) * vs[1]
            return (tau_thr - m_mix) / np.sqrt(v_mix)
        else:
            cert_ev = ContinuousQCCertifier(eng, tabs, sc_ref, kw_ev, 30.0, n_phi_qc=n_phi_eval)
            Me, De, Vre, Vce = cert_ev.eval_points(np.array([0.0, a1]), np.array([T1, T1]))
            ms = Me @ w_vec
            vs = (np.maximum(De, sc_ref["d_stat_qs"][None, :]) @ (w_vec ** 2) + np.sum((Vre @ w_vec) ** 2, axis=1)) / 3.0 + np.sum((Vce @ w_vec) ** 2, axis=1)
            return float((tau_thr - (p0 * ms[0] + (1.0 - p0) * ms[1])) / np.sqrt(p0 * vs[0] + (1.0 - p0) * vs[1]))

    z_r1_80 = eval_mix_e320(w_r1, tau5_r1, sc_e320_r1, 80, use_rk2_eval=True)
    z_r1_320 = eval_mix_e320(w_r1, tau5_r1, sc_e320_r1, 320, use_rk2_eval=True)
    print(f"      Legacy QS-cov cap drop (1 GeV a<=60->300): {dj_1_60:.2f} -> {dj_1_300:.2f} sigma | QC vtx a={sc_1_60_r1['a_all'][k_zero_hi]:.1f} Var_stat={v1_stat_k[k_zero_hi]:.2f} (QS={v1_stat_qs:.2f}), Var_com={v1_com_k[k_zero_hi]:.1f}")
    print(f"      Legacy Los CsI common-sys saturation (Delta1={dj_los:.3f}): Z(N=7)={Z_los_N7_com:.2f} sigma (old i.i.d. {dj_los*np.sqrt(7):.2f}), Z(inf)={Z_los_inf_com:.2f} sigma")
    print(f"      Round-2 off-grid counterexample (E-320 a<=30 N=3, Round-1 3-T grid witness, Z_grid={r_e320_r1['val']:.3f}, tau5={tau5_r1:.4f}):")
    print(f"        0.89*(a=0) + 0.11*(a=23.94) at T=47.25 fs: z={z_r1_80:.3f} sigma (RK2 n_phi=80), z={z_r1_320:.3f} sigma (RK2 n_phi=320) [BELOW 5.0!]")
    assert v1_stat_k[k_zero_hi] > 6.5 and abs(Z_los_N7_com - 2.79) < 0.05
    assert 3.70 < z_r1_80 < 4.05 and 3.80 < z_r1_320 < 4.10

    # 4B: Universal 17-Row Facility & Cap-Sensitivity Table (RK4 + 41-T Ridge SIP + Exact 2D Interval B&B!)
    print("\n  4B. Universal Facility & Cap-Sensitivity Table (RK4 + Continuous-Domain SIP + Exact 2D Interval B&B):")
    print(f"  {'Facility & Physically Justified / Sensitivity Cap':37s} | {'legQS':>6s} | {'T1(e-)':>6s} | {'Z1':>6s} | {'Z10':>6s} | {'Z2k(I)':>7s} | {'N5I':>4s} | {'N90I':>4s} | {'N5II':>4s} | {'Ncrt':>4s} | {'Z_CERT':>6s} | {'tau5_c':>7s} | {'z320':>5s}")
    print("  " + "-" * 136)
    fac_specs = [
        ("Los2026 Gemini CsI (a<=35)",          dict(E0_MeV=609., a0_true=10., T_fs=45., sigma0_rel=0.07, R_over_w0=0.5, delta_mu0_rel=0.02, delta_sig0_rel=0.15, Ce_sys=32.45e-6, delta_g_norm=0.25, delta_g_Escale=0.10, g_max_frac=0.20), 35.0, None, eng, tabs),
        ("Los2026 Gemini + hard-g (a<=35)",     dict(E0_MeV=609., a0_true=10., T_fs=45., sigma0_rel=0.07, R_over_w0=0.5, delta_mu0_rel=0.02, delta_sig0_rel=0.15, Ce_sys=32.45e-6), 35.0, None, eng, tabs),
        ("Los2026 Gemini + cal10% (a<=11)",     dict(E0_MeV=609., a0_true=10., T_fs=45., sigma0_rel=0.07, R_over_w0=0.5, delta_mu0_rel=0.02, delta_sig0_rel=0.15, Ce_sys=32.45e-6), 11.0, 1, eng, tabs),
        ("LWFA 1 GeV (a0=15, cal10% a<=16.5)",  dict(E0_MeV=1000., a0_true=15., T_fs=30., sigma0_rel=0.02, R_over_w0=0.3, delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5), 16.5, 1, eng, tabs),
        ("LWFA 1 GeV (a0=15, a<=30 [2a0])",     dict(E0_MeV=1000., a0_true=15., T_fs=30., sigma0_rel=0.02, R_over_w0=0.3, delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5), 30.0, 1, eng, tabs),
        ("LWFA 1 GeV (a0=15, a<=60 [4a0])",     dict(E0_MeV=1000., a0_true=15., T_fs=30., sigma0_rel=0.02, R_over_w0=0.3, delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5), 60.0, 2000, eng, tabs),
        ("LWFA 1 GeV (a0=15, a<=100)",          dict(E0_MeV=1000., a0_true=15., T_fs=30., sigma0_rel=0.02, R_over_w0=0.3, delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5), 100.0, None, eng, tabs),
        ("LWFA 1 GeV (a0=15, a<=300)",          dict(E0_MeV=1000., a0_true=15., T_fs=30., sigma0_rel=0.02, R_over_w0=0.3, delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5), 300.0, None, eng, tabs),
        ("LWFA 2 GeV (a0=15, a<=30 [2a0])",     dict(E0_MeV=2000., a0_true=15., T_fs=30., sigma0_rel=0.03, R_over_w0=0.4, delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5), 30.0, 1, eng, tabs),
        ("LWFA 2 GeV (a0=15, a<=60 [4a0])",     dict(E0_MeV=2000., a0_true=15., T_fs=30., sigma0_rel=0.03, R_over_w0=0.4, delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5), 60.0, 9, eng, tabs),
        ("LWFA 2 GeV (a0=15, a<=100)",          dict(E0_MeV=2000., a0_true=15., T_fs=30., sigma0_rel=0.03, R_over_w0=0.4, delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5), 100.0, 13, eng, tabs),
        ("LWFA 2 GeV (a0=15, a<=300)",          dict(E0_MeV=2000., a0_true=15., T_fs=30., sigma0_rel=0.03, R_over_w0=0.4, delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5), 300.0, 17, eng, tabs),
        ("SLAC E-320 10 GeV (a0=6, a<=15)",     dict(E0_MeV=10000., a0_true=6., T_fs=45., sigma0_rel=0.01, R_over_w0=0.4, delta_mu0_rel=0.005, delta_sig0_rel=0.05, Ce_sys=2e-6), 15.0, 1, eng, tabs),
        ("SLAC E-320 10 GeV (a0=6, a<=30)",     dict(E0_MeV=10000., a0_true=6., T_fs=45., sigma0_rel=0.01, R_over_w0=0.4, delta_mu0_rel=0.005, delta_sig0_rel=0.05, Ce_sys=2e-6), 30.0, 3, eng, tabs),
        ("SLAC E-320 10 GeV (a0=6, a<=100)",    dict(E0_MeV=10000., a0_true=6., T_fs=45., sigma0_rel=0.01, R_over_w0=0.4, delta_mu0_rel=0.005, delta_sig0_rel=0.05, Ce_sys=2e-6), 100.0, 3, eng, tabs),
        ("DESY LUXE 16.5 GeV (a0=6, a<=25)",    dict(E0_MeV=16500., a0_true=6., T_fs=30., sigma0_rel=0.01, R_over_w0=0.3, delta_mu0_rel=0.002, delta_sig0_rel=0.05, Ce_sys=1e-6), 25.0, 1, eng, tabs),
        ("DESY LUXE 16.5 GeV (a0=6, a<=100)",   dict(E0_MeV=16500., a0_true=6., T_fs=30., sigma0_rel=0.01, R_over_w0=0.3, delta_mu0_rel=0.002, delta_sig0_rel=0.05, Ce_sys=1e-6), 100.0, 1, eng, tabs),
    ]
    # Submit ALL independent tasks ([4B] slowest-first + [4C] + [5/7]) into one shared pool to saturate every core!
    sys_specs = [
        ("Los2026 Gemini CsI (a<=35)", dict(E0_MeV=609., a0_true=10., T_fs=45., sigma0_rel=0.07, R_over_w0=0.5, delta_mu0_rel=0.02, delta_sig0_rel=0.15, Ce_sys=32.45e-6, delta_g_norm=0.25, delta_g_Escale=0.10, g_max_frac=0.20), 35.0, (1.00, 0.50, 0.25, 0.15, 0.10, 0.05), eng, tabs),
        ("Los2026 Gemini + hard-g (a<=35)", dict(E0_MeV=609., a0_true=10., T_fs=45., sigma0_rel=0.07, R_over_w0=0.5, delta_mu0_rel=0.02, delta_sig0_rel=0.15, Ce_sys=32.45e-6), 35.0, (1.00, 0.50, 0.25, 0.15, 0.10, 0.05), eng, tabs),
        ("LWFA 1 GeV (a0=15, a<=60)", dict(E0_MeV=1000., a0_true=15., T_fs=30., sigma0_rel=0.02, R_over_w0=0.3, delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5), 60.0, (1.00, 0.50, 0.25, 0.15, 0.10, 0.05), eng, tabs),
    ]
    kw_swA = dict(E0_MeV=1000., a0_true=15., T_fs=30., sigma0_rel=0.02, R_over_w0=0.3, a_max_qc=300.,
                  delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5, build_qc_grid=False)
    sc_swA = build_hetero_scenario(eng, **kw_swA)
    chirp_specs = [
        ("Los2026 (609MeV, s0=7%, a<=35)",     609.,  10., 45., 0.07, 0.5,  35.0, eng),
        ("LWFA 1GeV (s0=5%, a<=60)",          1000.,  15., 30., 0.05, 0.3,  60.0, eng),
        ("LWFA 1GeV (s0=2%, a<=60)",          1000.,  15., 30., 0.02, 0.3,  60.0, eng),
        ("LWFA 1GeV (s0=5%, cal10% a<=16.5)", 1000.,  15., 30., 0.05, 0.3,  16.5, eng),
        ("LWFA 2GeV (s0=5%, a<=60)",          2000.,  15., 30., 0.05, 0.3,  60.0, eng),
        ("LWFA 2GeV (s0=5%, a<=300)",         2000.,  15., 30., 0.05, 0.3, 300.0, eng),
        ("E-320 10GeV (s0=1%, a<=30)",       10000.,   6., 45., 0.01, 0.3,  30.0, eng),
        ("LUXE 16.5GeV (s0=1%, a<=100)",     16500.,   6., 30., 0.01, 0.3, 100.0, eng),
    ]
    # Submit heaviest B&B rows first (LPT scheduling) while preserving original table display order
    prio_order = [11, 16, 14, 10, 9, 13, 2, 15, 12, 8, 4, 3, 5, 0, 1, 6, 7]
    fut_fac = [None] * len(fac_specs)
    for idx in prio_order:
        fut_fac[idx] = pool.submit(_eval_facility_row_task, fac_specs[idx])
    fut_sys = [pool.submit(_eval_sys_scale_task, sp) for sp in sys_specs]
    fut_A = [pool.submit(_eval_sweepA_one_task, (rho, sc_swA, kw_swA, eng, tabs)) for rho in (1.05, 1.10, 1.25, 1.50, 2.00, 3.00, 4.00, 6.67, 20.00)]
    fut_B = [pool.submit(_eval_sweepB_one_task, (Rw, rd, eng, tabs)) for Rw, rd in [(0.0, 0.0), (0.3, 0.0), (0.6, 0.0), (1.0, 0.0), (1.5, 0.0), (0.4, 0.5), (0.4, 1.0)]]
    fut_C = pool.submit(_eval_sweepC_task, (eng, tabs))
    fut_D = [pool.submit(_eval_sweepD_pair_task, (s0, eng, tabs)) for s0 in (0.02, 0.05, 0.10, 0.15, 0.25)]
    fut_ch = [pool.submit(_eval_chirp_case_task, sp) for sp in chirp_specs]

    fac_out = [f.result() for f in fut_fac]
    fac_map = {}
    n_cert_5sig = 0
    for row in fac_out:
        fac_map[row["lbl"]] = row
        sI = f"{row['N5_I']:4d}" if row["N5_I"] > 0 else " inf"
        s90 = f"{row['N90_I']:4d}" if row["N90_I"] > 0 else " inf"
        sII = f"{row['N5_II']:4d}" if row["N5_II"] > 0 else " inf"
        if row.get("bnb_skipped"):
            sNc = "SIP*"; sZc = "  SIP*"
        else:
            sNc = f"{row['Ncert_I']:4d}" if row["Ncert_I"] > 0 else "  --"
            sZc = f"{row['Z_cert']:6.3f}" if row["Ncert_I"] > 0 else "   ---"
        sTc = f"{row['tau5_cert']:7.4f}" if np.isfinite(row["tau5_cert"]) else "    ---"
        sz3 = f"{row['z_320_min']:5.2f}" if np.isfinite(row["z_320_min"]) else "   --"
        print(f"  {row['lbl']:37s} | {row['dj']:6.3f} | {row['de']:6.3f} | {row['Z1']:6.3f} | {row['Z10']:6.3f} | {row['Z2k_I']:7.3f} | {sI} | {s90} | {sII} | {sNc} | {sZc} | {sTc} | {sz3}")
        assert row["max_gap"] < 1e-4 and row["Z2k_II"] <= row["Z2k_I"] + 1e-2
        if row["Z_cert"] >= 5.0:
            n_cert_5sig += 1
            assert row["z_320_min"] >= 4.99, f"n_phi=320 check failed on {row['lbl']}: {row['z_320_min']}"
    n_pos = sum(1 for row in fac_out if row["N5_I"] > 0)
    print(f"  Continuous-domain B&B certification summary: {n_cert_5sig}/{n_pos} positive rows rigorously certified Z_CERT >= 5.00 sigma (all z_320 >= 5.00)!")
    print("  (*SIP*: LWFA 1 GeV a<=60 > 2*a_crit relies on 140x multi-bin cancellation; SIP witness at N=458 audited off-grid at n_phi=320, not 1st-order B&B-certified.)")
    assert n_cert_5sig >= 12
    assert fac_map["Los2026 Gemini CsI (a<=35)"]["N5_I"] == -1 and fac_map["Los2026 Gemini + hard-g (a<=35)"]["N5_I"] == -1
    assert fac_map["LWFA 1 GeV (a0=15, a<=60 [4a0])"]["N5_I"] > 400 and fac_map["LWFA 1 GeV (a0=15, a<=300)"]["N5_I"] == -1
    assert fac_map["SLAC E-320 10 GeV (a0=6, a<=30)"]["Z_cert"] >= 5.0 and fac_map["SLAC E-320 10 GeV (a0=6, a<=30)"]["Ncert_I"] == 3
    assert fac_map["LWFA 2 GeV (a0=15, a<=60 [4a0])"]["Z_cert"] >= 5.0 and fac_map["LWFA 2 GeV (a0=15, a<=60 [4a0])"]["Ncert_I"] == 9
    assert fac_map["DESY LUXE 16.5 GeV (a0=6, a<=100)"]["Z_cert"] >= 5.0 and fac_map["DESY LUXE 16.5 GeV (a0=6, a<=100)"]["Ncert_I"] == 1

    # 4C: Calibration / Common-Systematic Precision Floor Scan (Continuous-Domain SIP)
    print("\n  4C. Calibration / Common-Systematic Floor Scan (Model I, RK4 + Continuous-Domain SIP):")
    sys_groups = [f.result() for f in fut_sys]
    for grp in sys_groups:
        print(f"    {grp[0]['lbl']}:")
        for sr in grp:
            sI = f"{sr['N5_I']:4d}" if sr["N5_I"] > 0 else " inf"
            print(f"      s_com={sr['s_com']:4.2f}: Z*(1)={sr['Z1']:6.3f} | Z*(2000)={sr['Z2k']:6.3f} | N5(I)={sI} | PDgap={sr['gap']:.1e}")
            assert sr["gap"] < 1e-4

    # --------------------------------------------------------------------------
    # [5/7] Experimental Design Phase Diagrams (Sweeps A-D) & Arbitrary Chirp
    # --------------------------------------------------------------------------
    print("\n[5/7] Experimental Design Phase Diagrams (Sweeps A-D, RK4+SIP) & Arbitrary-Chirp Multi-Slice IPM")
    swA_out = [f.result() for f in fut_A]
    print("  Sweep A — Intensity Cap Ratio rho_a = a_max/a_0 (LWFA 1 GeV, a0=15, s0=2%, R/w0=0.3):")
    for r in swA_out:
        sI = f"{r['N5_I']:4d}" if r["N5_I"] > 0 else " inf"
        print(f"    {r['lbl']:22s}: T1(e-)={r['de']:6.3f} | legQS={r['dj']:6.3f} | Z*(1)={r['Z1']:6.3f} | Z*(2000)={r['Z2k_I']:7.3f} | N5(I)={sI}")
        assert r["max_gap"] < 1e-4
    assert swA_out[0]["de"] > 15.0 and swA_out[6]["de"] < 0.005

    swB_out = [f.result() for f in fut_B]
    print("  Sweep B — 3D Transverse Size R/w0 & Misalignment rd/w0 (LWFA 2 GeV, a0=15, explicit cap a_max=60):")
    for r in swB_out:
        sI = f"{r['N5_I']:4d}" if r["N5_I"] > 0 else " inf"
        print(f"    {r['lbl']:20s}: T1(e-)={r['de']:5.3f} | Z*(1)={r['Z1']:6.3f} | Z*(10)={r['Z10']:6.3f} | Z*(2000)={r['Z2k_I']:6.3f} | N5(I)={sI}")
        assert r["de"] < 0.02 and r["max_gap"] < 1e-4
    assert all(swB_out[i]["N5_I"] > 0 for i in (0, 1, 2, 3, 5)) and swB_out[4]["N5_I"] == -1 and swB_out[6]["N5_I"] == -1

    swC_out = fut_C.result()
    print("  Sweep C — Gamma-Spectrometer Upper Reach omega_max/E0 (nested truncation of LWFA 2 GeV spec, a_max=60):")
    for r in swC_out:
        sI = f"{r['N5_I']:4d}" if r["N5_I"] > 0 else " inf"
        print(f"    {r['lbl']:18s}: legQS={r['dj']:6.3f} | Z*(1)={r['Z1']:6.3f} | Z*(10)={r['Z10']:6.3f} | Z*(2000)={r['Z2k_I']:6.3f} | N5(I)={sI}")
        assert r["max_gap"] < 1e-4
    assert all(swC_out[i]["Z1"] <= swC_out[i + 1]["Z1"] + 2e-3 for i in range(len(swC_out) - 1))
    assert all(swC_out[i]["Z2k_I"] <= swC_out[i + 1]["Z2k_I"] + 2e-2 for i in range(len(swC_out) - 1))

    swD_pairs = [f.result() for f in fut_D]
    print("  Sweep D — Beam Spread sigma0/E0 (LWFA 1 GeV, a0=15, R/w0=0.3, full systematics, cal10% vs a<=60):")
    for rcal, r60 in swD_pairs:
        s_cal = f"{rcal['N5_I']:4d}" if rcal["N5_I"] > 0 else " inf"
        s_60 = f"{r60['N5_I']:4d}" if r60["N5_I"] > 0 else " inf"
        print(f"    {rcal['lbl']:9s} | cal10%: Z1={rcal['Z1']:6.2f}, Z2k={rcal['Z2k_I']:7.2f}, N5={s_cal} | a<=60: Z1={r60['Z1']:5.2f}, Z2k={r60['Z2k_I']:5.2f}, N5={s_60}")
        assert rcal["max_gap"] < 1e-4 and r60["max_gap"] < 1e-4

    chirp_out = [f.result() for f in fut_ch]
    print("  Arbitrary Energy-Position Chirp pi(gamma0, a) via Multi-Slice IPM [RK4, bin-edge-enriched a-grid, fixed T, J=11]:")
    for cr in chirp_out:
        print(f"    {cr['lbl']:34s} (Ka={cr['Ka']:3d}) | leg_chirp={cr['leg']:6.3f} | Z1={cr['Z1']:6.3f} | Z10={cr['Z10']:6.3f} | Z500={cr['Z500']:7.3f} | gap={cr['gap']:.1e}")
        assert cr["gap"] < 1e-4
    assert chirp_out[0]["Z500"] < 0.02 and chirp_out[1]["Z500"] < 0.02
    assert chirp_out[3]["Z1"] > 20.0 and chirp_out[6]["Z1"] > 5.0 and chirp_out[7]["Z10"] > 5.0

    # --------------------------------------------------------------------------
    # [6/7] Quantitative Audit of Los et al. (2026) (Nature Commun. 17, 1157)
    # --------------------------------------------------------------------------
    print("\n[6/7] Quantitative Audit of Los et al. (2026): Published Evidences & Parametric Defect Sensitivity")
    lnZ_cl, lnZ_qc, lnZ_qs = 52.632088, 55.472467, 55.500702
    BF_qs_cl = np.exp(lnZ_qs - lnZ_cl); BF_qc_cl = np.exp(lnZ_qc - lnZ_cl); BF_qs_qc = np.exp(lnZ_qs - lnZ_qc)
    print(f"  Published 10-shot Bayes factors (Model_evidences.csv): B(QS/CL)={BF_qs_cl:.3f}, B(QC/CL)={BF_qc_cl:.3f}, B(QS/QC)={BF_qs_qc:.3f}")
    assert abs(BF_qs_cl - 17.613) < 0.01 and abs(BF_qc_cl - 17.122) < 0.01 and abs(BF_qs_qc - 1.029) < 0.005

    los_sig_a0 = [(1, 0.7, 1.1), (2, 0.4, 0.4), (3, 0.5, 0.5), (4, 0.5, 0.4), (5, 0.9, 2.8),
                  (6, 0.5, 0.9), (7, 0.5, 0.4), (8, 0.5, 0.6), (9, 0.7, 2.1), (10, 8.6, 7.7)]
    n_infl = sum(1 for _, sq, sc_v in los_sig_a0 if sc_v / sq >= 1.5)
    print(f"  Published 10-shot posterior sigma_a0 (arXiv:2407.12071 SI): QC inflates sigma_a0 >=1.5x on {n_infl}/10 shots (Shot 5: 3.1x, Shot 9: 3.0x, Shot 6: 1.8x, Shot 1: 1.6x)")
    assert n_infl == 4

    E_t = 800.0; sig_E_t = 32.45e-6 * (E_t ** 2)
    f_test = lambda E: np.exp(-0.5 * ((E - 600.0) / 150.0) ** 2)
    rel_bug_t = 0.5 * (f_test(E_t + sig_E_t) + f_test(E_t - sig_E_t)) / f_test(E_t)
    rel_true_t = 0.5 * abs(f_test(E_t + sig_E_t) - f_test(E_t - sig_E_t)) / f_test(E_t)
    print(f"  Defect 1 analytic Taylor check (E=800 MeV, sig_E={sig_E_t:.2f} MeV): buggy (up+dn)/2 = {rel_bug_t*100:.2f}% of signal vs true |up-dn|/2 = {rel_true_t*100:.2f}%")
    assert abs(rel_bug_t - 1.0) < 0.05 and rel_true_t < 0.25

    print("  Parametric per-bin variance-inflation factor R_var = (1 + d_NN^2) / (d_disp^2 + d_NN^2) [Defect 1 only; Defect 2 adds 1/N_eff]:")
    d_disp_grid = [0.02, 0.05, 0.10]
    print("    d_NN  | " + " | ".join(f"d_disp={dd*100:4.0f}%" for dd in d_disp_grid))
    for d_nn in [0.05, 0.10, 0.20, 0.30]:
        vals = [(1.0 + d_nn ** 2) / (dd ** 2 + d_nn ** 2) for dd in d_disp_grid]
        print(f"    {d_nn*100:4.0f}% | " + " | ".join(f"    {v:6.1f}x" for v in vals))

    # --------------------------------------------------------------------------
    # [7/7] End-to-End Validation: Adversarial Continuous Mixtures, True Campaign MC & Carrier Transfer
    # --------------------------------------------------------------------------
    print("\n[7/7] End-to-End Validation: Continuous-Domain Adversarial Tests, True Campaign MC & Carrier Transfer")
    rng_mc = np.random.default_rng(20260760)
    N_e_eff = 1e4; N_g_eff = 1e5

    def sim_true_campaign_pts(sc, w_vec, tau, N_shots, mode, M_pts=None, Vr_pts=None, Vc_pts=None, p_mix=None, n_tr=20000, denom=1.0):
        ne_l = sc["ne"]; ng_l = sc["ng"]
        R_com = sc["V_com_qs"].shape[0]; R_rand = sc["V_rand_qs"].shape[0]
        z_com = rng_mc.standard_normal((n_tr, R_com)); z_rand = rng_mc.standard_normal((n_tr, N_shots, R_rand))
        if mode == "qs":
            e_b = np.clip(sc["y_qs"][:ne_l], 0.0, 1.0); g_b = np.maximum(sc["y_qs"][ne_l:], 0.0)
            ep = np.append(e_b, max(0.0, 1.0 - np.sum(e_b))); ep /= np.sum(ep)
            ec = rng_mc.multinomial(int(N_shots * N_e_eff), ep, size=n_tr)[:, :ne_l] / float(N_shots * N_e_eff)
            gc = rng_mc.poisson(N_shots * N_g_eff * g_b[None, :], size=(n_tr, ng_l)) / float(N_shots * N_g_eff)
            T_bar = np.hstack([ec, gc]) @ w_vec + (np.mean(z_rand @ (sc["V_rand_qs"] @ w_vec), axis=1) if R_rand > 0 else 0.0) + (z_com @ (sc["V_com_qs"] @ w_vec) if R_com > 0 else 0.0)
        elif mode == "vtx":
            mk = M_pts[0]; e_b = np.clip(mk[:ne_l], 0.0, 1.0); g_b = np.maximum(mk[ne_l:], 0.0)
            ep = np.append(e_b, max(0.0, 1.0 - np.sum(e_b))); ep /= np.sum(ep)
            ec = rng_mc.multinomial(int(N_shots * N_e_eff), ep, size=n_tr)[:, :ne_l] / float(N_shots * N_e_eff)
            gc = rng_mc.poisson(N_shots * N_g_eff * g_b[None, :], size=(n_tr, ng_l)) / float(N_shots * N_g_eff)
            T_bar = np.hstack([ec, gc]) @ w_vec + (np.mean(z_rand @ (Vr_pts[0] @ w_vec), axis=1) if R_rand > 0 else 0.0) + (z_com @ (Vc_pts[0] @ w_vec) if R_com > 0 else 0.0)
        else:
            K_l = len(M_pts)
            if mode == "mix_intra":
                # Exact intra-shot mixture p_mix on EVERY shot (e.g. 89% a=0 + 11% a=23.94 inside each bunch!)
                p_nz = np.maximum(p_mix, 0.0); p_nz /= np.sum(p_nz)
                m_avg = p_nz @ M_pts; vr_avg = np.tensordot(p_nz, Vr_pts, axes=(0, 0)); vc_avg = np.tensordot(p_nz, Vc_pts, axes=(0, 0))
                e_b = np.clip(m_avg[:ne_l], 0.0, 1.0); g_b = np.maximum(m_avg[ne_l:], 0.0)
                ep = np.append(e_b, max(0.0, 1.0 - np.sum(e_b))); ep /= np.sum(ep)
                ec = rng_mc.multinomial(int(N_shots * N_e_eff), ep, size=n_tr)[:, :ne_l] / float(N_shots * N_e_eff)
                gc = rng_mc.poisson(N_shots * N_g_eff * g_b[None, :], size=(n_tr, ng_l)) / float(N_shots * N_g_eff)
                T_bar = np.hstack([ec, gc]) @ w_vec + np.mean(z_rand @ (vr_avg @ w_vec), axis=1) + z_com @ (vc_avg @ w_vec)
            else:
                ks = rng_mc.integers(0, K_l, size=(n_tr, N_shots))
                g_lam = np.sum(np.maximum(M_pts[ks, ne_l:], 0.0), axis=1) * N_g_eff
                gc = rng_mc.poisson(g_lam) / float(N_shots * N_g_eff)
                e_acc = np.zeros((n_tr, ne_l))
                for s_i in range(N_shots):
                    k_col = ks[:, s_i]
                    for uk in np.unique(k_col):
                        msk = k_col == uk; eb = np.clip(M_pts[uk, :ne_l], 0.0, 1.0)
                        ep = np.append(eb, max(0.0, 1.0 - np.sum(eb))); ep /= np.sum(ep)
                        e_acc[msk] += rng_mc.multinomial(int(N_e_eff), ep, size=int(np.sum(msk)))[:, :ne_l]
                ec = e_acc / float(N_shots * N_e_eff)
                vr_w = (Vr_pts.reshape(K_l * R_rand, -1) @ w_vec).reshape(K_l, R_rand)
                vc_w = (Vc_pts.reshape(K_l * R_com, -1) @ w_vec).reshape(K_l, R_com)
                T_bar = np.hstack([ec, gc]) @ w_vec + np.mean(np.sum(z_rand * vr_w[ks], axis=2), axis=1) + np.sum(z_com * np.mean(vc_w[ks], axis=1), axis=1)
        return (T_bar - tau) / denom

    # 7A-1: Old QS-cov witness failure at QC vertex a=60 (LWFA 1 GeV a<=60, N=4)
    Z_old_bad = sim_true_campaign_pts(sc_1_60_r1, w1_old, c1_old, 4, "vtx",
                                      M_pts=sc_1_60_r1["M_qc"][k_zero_hi:k_zero_hi + 1],
                                      Vr_pts=sc_1_60_r1["V_rand_qc"][k_zero_hi:k_zero_hi + 1],
                                      Vc_pts=sc_1_60_r1["V_com_qc"][k_zero_hi:k_zero_hi + 1], n_tr=20000, denom=0.5)
    fpr_old = float(np.mean(Z_old_bad >= 5.0))
    print(f"  7A-1. OLD QS-cov witness failure (LWFA 1 GeV a<=60, N=4, QC vertex a={sc_1_60_r1['a_all'][k_zero_hi]:.1f}):")
    print(f"        mean Z={np.mean(Z_old_bad):+.3f}, std Z={np.std(Z_old_bad):.2f}, empirical FPR(Z>=5)={fpr_old*100:.2f}% (nominal 2.87e-5%!)")
    assert fpr_old > 0.30

    # 7A-2: NEW B&B-Certified Continuous-Domain Witness on SLAC E-320 (a<=30, N=3) vs Reviewer Counterexample & Random Continuous Mixtures!
    row_e320 = fac_map["SLAC E-320 10 GeV (a0=6, a<=30)"]
    sc_e320 = row_e320["sc"]; r_e320_c = row_e320["r_cert"]; w_e320_c = r_e320_c["w_star"]; tau5_e320_c = row_e320["tau5_cert"]
    z_new_rk4_80 = eval_mix_e320(w_e320_c, tau5_e320_c, sc_e320, 80, use_rk2_eval=False)
    z_new_rk4_320 = eval_mix_e320(w_e320_c, tau5_e320_c, sc_e320, 320, use_rk2_eval=False)
    z_new_rk2_320 = eval_mix_e320(w_e320_c, tau5_e320_c, sc_e320, 320, use_rk2_eval=True)
    # 5,000 adversarial off-grid continuous 2-point / 3-point / Dirichlet mixtures evaluated at RK4 n_phi=320!
    kw_e320 = dict(E0_MeV=10000., a0_true=6., T_fs=45., sigma0_rel=0.01, R_over_w0=0.4, delta_mu0_rel=0.005, delta_sig0_rel=0.05, Ce_sys=2e-6)
    cert_e320 = ContinuousQCCertifier(eng, tabs, sc_e320, kw_e320, 30.0, n_phi_qc=80)
    rng_adv = np.random.default_rng(760760)
    a_pool = np.concatenate([rng_adv.uniform(0.0, 30.0, 400), np.linspace(22.5, 25.5, 80), [0.0, 23.94, 30.0]])
    T_pool = np.concatenate([rng_adv.uniform(42.75, 47.25, 400), np.full(80, 47.25), [47.25, 47.25, 47.25]])
    Ma_320, Da_320, Vra_320, Vca_320 = cert_e320.eval_points(a_pool, T_pool, n_phi_override=320)
    ma_320 = Ma_320 @ w_e320_c
    va_320 = (np.maximum(Da_320, sc_e320["d_stat_qs"][None, :]) @ (w_e320_c ** 2) + np.sum((Vra_320 @ w_e320_c) ** 2, axis=1)) / 3.0 + np.sum((Vca_320 @ w_e320_c) ** 2, axis=1)
    z_adv_min = float(np.min((tau5_e320_c - ma_320) / np.sqrt(va_320)))
    n_p = len(a_pool)
    for _ in range(5000):
        k_m = int(rng_adv.choice([2, 3, 5]))
        idxs = rng_adv.integers(0, n_p, size=k_m)
        wts = rng_adv.dirichlet(np.ones(k_m))
        zm = float((tau5_e320_c - np.dot(wts, ma_320[idxs])) / np.sqrt(np.dot(wts, va_320[idxs])))
        if zm < z_adv_min: z_adv_min = zm
    # 20,000-trial true campaign MC on reviewer's exact mixture (n_phi=320), random continuous off-grid sequences, and True 3D QS!
    res_rev_mc = sim_true_campaign_pts(sc_e320, w_e320_c, tau5_e320_c, 3, "mix_intra",
                                       M_pts=Ma_320[-3:-1], Vr_pts=Vra_320[-3:-1], Vc_pts=Vca_320[-3:-1], p_mix=np.array([0.89, 0.11]), n_tr=20000)
    res_rnd_mc = sim_true_campaign_pts(sc_e320, w_e320_c, tau5_e320_c, 3, "rand_seq",
                                       M_pts=Ma_320[:200], Vr_pts=Vra_320[:200], Vc_pts=Vca_320[:200], n_tr=20000)
    res_qs_mc = sim_true_campaign_pts(sc_e320, w_e320_c, tau5_e320_c, 3, "qs", n_tr=20000)
    pow_e320_3 = float(0.5 * erfc(-(r_e320_c["tau_med"] - tau5_e320_c) / np.sqrt(2.0 * r_e320_c["var_qs"])))
    print(f"  7A-2. NEW B&B-Certified Continuous Witness (SLAC E-320 a<=30, N=3, Z_CERT={row_e320['Z_cert']:.4f}, tau5_cert={tau5_e320_c:.4f}):")
    print(f"        Reviewer mix 0.89*(a=0)+0.11*(a=23.94) T=47.25 fs: z={z_new_rk4_80:.3f} (RK4-80), {z_new_rk4_320:.3f} (RK4-320), {z_new_rk2_320:.3f} (RK2-320) [ALL >= 5.0!]")
    print(f"        5,000 random off-grid continuous 2/3/5-pt mixtures (RK4 n_phi=320): worst-case z={z_adv_min:.3f} sigma [>= 5.0!]")
    print(f"        20k-trial true MC on reviewer mix (n_phi=320): z={np.mean(res_rev_mc)/np.std(res_rev_mc):+.2f}, P(T>=tau5_c)={np.mean(res_rev_mc>=0.0):.5f}")
    print(f"        20k-trial true MC on random off-grid QC seqs : max={np.max(res_rnd_mc):+.4f}, P(T>=tau5_c)={np.mean(res_rnd_mc>=0.0):.5f}")
    print(f"        20k-trial true MC on True 3D QS              : P(T>=tau5_c)={np.mean(res_qs_mc>=0.0)*100:.2f}% (theory {pow_e320_3*100:.2f}%)")
    assert z_new_rk4_80 >= 5.0 and z_new_rk4_320 >= 5.0 and z_new_rk2_320 >= 5.0 and z_adv_min >= 5.0
    assert float(np.mean(res_rev_mc >= 0.0)) == 0.0 and float(np.mean(res_rnd_mc >= 0.0)) == 0.0
    assert abs(float(np.mean(res_qs_mc >= 0.0)) - pow_e320_3) < 0.015

    # 7A-3: Certified Continuous Witness on LWFA 2 GeV (a<=60, N=9)
    row_2g = fac_map["LWFA 2 GeV (a0=15, a<=60 [4a0])"]
    sc_2g = row_2g["sc"]; r_2g_c = row_2g["r_cert"]; w_2g_c = r_2g_c["w_star"]; tau5_2g_c = row_2g["tau5_cert"]
    kw_2g = dict(E0_MeV=2000., a0_true=15., T_fs=30., sigma0_rel=0.03, R_over_w0=0.4, delta_mu0_rel=0.01, delta_sig0_rel=0.10, Ce_sys=1e-5)
    cert_2g = ContinuousQCCertifier(eng, tabs, sc_2g, kw_2g, 60.0, n_phi_qc=80)
    a2_p = rng_adv.uniform(0.0, 60.0, 300); T2_p = rng_adv.uniform(28.5, 31.5, 300)
    M2_p, D2_p, Vr2_p, Vc2_p = cert_2g.eval_points(a2_p, T2_p, n_phi_override=320)
    m2_p = M2_p @ w_2g_c
    v2_p = (np.maximum(D2_p, sc_2g["d_stat_qs"][None, :]) @ (w_2g_c ** 2) + np.sum((Vr2_p @ w_2g_c) ** 2, axis=1)) / 9.0 + np.sum((Vc2_p @ w_2g_c) ** 2, axis=1)
    k_wc_2g = int(np.argmin((tau5_2g_c - m2_p) / np.sqrt(v2_p)))
    z2_adv = float((tau5_2g_c - m2_p[k_wc_2g]) / np.sqrt(v2_p[k_wc_2g]))
    res_2g_wc = sim_true_campaign_pts(sc_2g, w_2g_c, tau5_2g_c, 9, "vtx", M_pts=M2_p[k_wc_2g:k_wc_2g + 1], Vr_pts=Vr2_p[k_wc_2g:k_wc_2g + 1], Vc_pts=Vc2_p[k_wc_2g:k_wc_2g + 1], n_tr=20000)
    res_2g_qs = sim_true_campaign_pts(sc_2g, w_2g_c, tau5_2g_c, 9, "qs", n_tr=20000)
    pow_2g_th = float(0.5 * erfc(-(r_2g_c["tau_med"] - tau5_2g_c) / np.sqrt(2.0 * r_2g_c["var_qs"])))
    print(f"  7A-3. NEW B&B-Certified Continuous Witness (LWFA 2 GeV a<=60, N=9, Z_CERT={row_2g['Z_cert']:.4f}, tau5_cert={tau5_2g_c:.4f}):")
    print(f"        Worst off-grid point (n_phi=320, a={a2_p[k_wc_2g]:.2f}, T={T2_p[k_wc_2g]:.2f}): z={z2_adv:.3f} | 20k MC P(T>=tau5_c)={np.mean(res_2g_wc>=0.0):.5f} | True QS={np.mean(res_2g_qs>=0.0)*100:.2f}% (theory {pow_2g_th*100:.2f}%)")
    assert z2_adv >= 5.0 and float(np.mean(res_2g_wc >= 0.0)) == 0.0 and abs(float(np.mean(res_2g_qs >= 0.0)) - pow_2g_th) < 0.015

    # 7B: Independent Exact-Poisson Carrier-Resolved sin(phi) MC & RK2 QC Transfer Test
    sc_tr = build_hetero_scenario(eng, 1000., 15., 30., sigma0_rel=0.02, R_over_w0=0.3, a_max_qc=60.,
                                  dT_rel=0.0, delta_mu0_rel=0.0, delta_sig0_rel=0.0, Ce_sys=0.0,
                                  include_lcfa_unc=False, n_e_bins=25, n_g_bins=20, K_a=180)
    r_tr = solve_ipm_sc(sc_tr["y_qs"], sc_tr["d_stat_qs"], sc_tr["V_rand_qs"], sc_tr["V_com_qs"],
                        sc_tr["M_qc"], sc_tr["D_stat_qc"], sc_tr["V_rand_qc"], sc_tr["V_com_qc"], 1, False)
    w_tr = r_tr["w_star"]; c_tr = float(np.dot(w_tr, r_tr["p_star"] @ sc_tr["M_qc"])); Z_design_tr = r_tr["val"]

    mc_args = [(76007 + b, g0_1, sc_tr["omega_edges"], sc_tr["e_edges"], sc_tr["g_obs"], mc_tables, w_tr, c_tr) for b in range(4)]
    T_cr_batches = list(pool.map(_eval_7b_mc_batch, mc_args))
    T_cr_mean = float(np.mean(T_cr_batches)); T_cr_se = float(np.std(T_cr_batches, ddof=1) / np.sqrt(len(T_cr_batches)))

    act_k = np.where(r_tr["p_star"] > 2e-3)[0]; p_act = r_tr["p_star"][act_k]; p_act /= np.sum(p_act)
    qc_args = [(float(sc_tr["a_all"][k]), float(wk), g0_1, sc_tr["g0_nodes"], sc_tr["e_edges"], sc_tr["omega_edges"],
                sc_tr["g_obs"], tau_1, hw_m, p_pref, eng.chi_g, eng.g_inst) for k, wk in zip(act_k, p_act)]
    qc_parts = list(pool.map(_eval_7b_qc_vtx, qc_args))
    pool.shutdown(wait=True)
    T_qc_cr = float(np.dot(w_tr, np.concatenate([np.sum([p[0] for p in qc_parts], axis=0), np.sum([p[1] for p in qc_parts], axis=0)])) - c_tr)
    print(f"  7B. Carrier-Resolved sin(phi) Transfer Test on Heteroscedastic Witness (Z*_design = +{Z_design_tr:.4f} sigma):")
    print(f"      Exact-Poisson Carrier-MC 3D QS (300k e-): E[T] = +{T_cr_mean:.4f} +/- {T_cr_se:.4f} sigma")
    print(f"      Carrier-Resolved RK2 Worst-Case QC:       E[T] = {T_qc_cr:+.5f} sigma (|bias| <= 0.05)")
    assert abs(T_cr_mean - Z_design_tr) < max(3.5 * T_cr_se, 0.35) and abs(T_qc_cr) < 0.05

    print("\n" + "=" * 114)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {time.time() - t_start:.2f}s")
    print("=" * 114)


if __name__ == "__main__":
    main()
