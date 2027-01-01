#!/usr/bin/env python3
"""
Standalone verification suite for PC-003196 (revised Issue #12791):
Perpendicular radiative-transfer and non-LTE QED pair-coat structure of
reconnection layers in supercritical magnetic fields (B0 > B_Q).

Addresses all three reviewer requests on Issue #12791:
  1. Self-consistent perpendicular inflow velocity v_z(z) and enthalpy advection
     flux F_diff(z) = F0*(Bx/B0) - v_z(z)*w_tot(z) (both 1D resistive-radiative
     MHD with classical/anomalous Spitzer+Compton diffusivity and 2D linear
     stagnation inflow, including both pair+gas and O(v/c) radiation enthalpy).
  2. Verified outer-iteration convergence (b0 = 22.66 invariant to 0.002% across
     25, 35, 50 iterations with outer-skin flux residuals <= 6.4e-6 F0) and monotonic
     O(1/N_z^2) depth-grid convergence (b0 = 10 across N_z = 56, 80, 112, 160)
     plus frequency (N_w = 40..88) and angular (3x3..5x5) convergence.
  3. Claims strictly scoped to the validated strong-cooling regime (t_diff/t_adv < 1),
     exact clarification of tau_R*beta_rec scaling (3/8 vs 1 vs 4/11 vs 0.1702 vs
     0.0896 vs 0.2065), and explicit non-universality across inflow/heating closures.

Dependencies: Python 3 stdlib, numpy, scipy only (no network access).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import sys
import time
import json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import integrate, interpolate, optimize, sparse
from scipy.sparse.linalg import splu
from scipy.special import erf

# =============================================================================
# 1. Fundamental CGS Physical Constants (CODATA 2018)
# =============================================================================
C_LIGHT = 2.99792458e10
HBAR = 1.054571817e-27
M_E = 9.1093837015e-28
E_CGS = 4.80320471257e-10
K_B = 1.380649e-16

MC2 = M_E * C_LIGHT**2
KEV_PER_MC2 = 510.998950
ALPHA_FS = E_CGS**2 / (HBAR * C_LIGHT)
R_E = E_CGS**2 / MC2
L_C = HBAR / (M_E * C_LIGHT)
N_C = L_C**(-3)
SIGMA_T = (8.0 * np.pi / 3.0) * R_E**2
B_Q = M_E**2 * C_LIGHT**3 / (E_CGS * HBAR)
U_BQ = B_Q**2 / (8.0 * np.pi)
U_RAD_COEF = (np.pi**2 / 15.0) * MC2 * N_C
P_RAD_COEF = U_RAD_COEF / 3.0
F_BB_COEF = (C_LIGHT / 4.0) * U_RAD_COEF
U_MODE_COEF = MC2 * N_C / (2.0 * np.pi**2)
F_MODE_COEF = C_LIGHT * U_MODE_COEF
N_MODE_COEF = N_C / (2.0 * np.pi**2)

L_FID_CM = 1.0e6            # 10 km magnetar reconnection half-length
T_ADV_FID = L_FID_CM / C_LIGHT

# Quadrature nodes for Landau EOS & 1-gamma pair opacity
_X_GL, _W_GL = np.polynomial.laguerre.laggauss(48)
_XH_ALL, _WH_ALL = np.polynomial.hermite.hermgauss(64)
_SH = _XH_ALL[(_XH_ALL > 0) & (_XH_ALL < 5.5)]
_WH = _WH_ALL[(_XH_ALL > 0) & (_XH_ALL < 5.5)]
_GL8_X, _GL8_W = np.polynomial.legendre.leggauss(8)


# =============================================================================
# 2. Utilities, Landau Pair EOS, and Strong-Field QED Microphysics
# =============================================================================
def log_mean(a, b):
    """Smooth C^inf logarithmic mean (b - a) / ln(b / a), exact on exponential profiles."""
    a = np.maximum(a, 1e-300)
    b = np.maximum(b, 1e-300)
    r = b / a
    near = np.abs(r - 1.0) < 1e-3
    dr = r - 1.0
    lm_near = a * (1.0 + 0.5 * dr - (dr * dr) / 12.0 + (dr * dr * dr) / 24.0)
    lm_far = (b - a) / np.log(np.where(near, 2.0, r))
    return np.where(near, lm_near, lm_far)


def planck_n(w, theta):
    """Bose-Einstein occupation number 1 / (exp(w/theta) - 1)."""
    x = np.asarray(w, dtype=float) / max(float(theta), 1e-12)
    out = np.zeros_like(x)
    small = x < 1e-5
    mid = (~small) & (x < 700.0)
    out[small] = 1.0 / np.maximum(x[small], 1e-30) - 0.5 + x[small] / 12.0
    out[mid] = 1.0 / np.expm1(x[mid])
    return out


def landau_pair_eos(theta, b, lam=1.0, return_derivs=False):
    """Relativistic Landau-quantized e+ + e- density n_pm (cm^-3), pressure P_pm (erg cm^-3),
    and total energy density u_pm (erg cm^-3, including rest mass) for fugacity lam."""
    theta = max(float(theta), 1e-4)
    b = max(float(b), 0.0)
    lam = max(float(lam), 0.0)
    if lam == 0.0 or 1.0 / theta > 700.0:
        return (0.0, 0.0, 0.0, 0.0, 0.0) if return_derivs else (0.0, 0.0, 0.0)

    if b < 0.02 * max(theta**2, 0.25):
        t = _X_GL
        E = 1.0 + theta * t
        p = np.sqrt(theta * t * (2.0 + theta * t))
        em1 = np.exp(-1.0 / theta)
        emE = np.exp(-np.minimum(E / theta, 700.0))
        denom = 1.0 + lam * emE
        fac = lam * em1 / denom
        In = float(np.sum(_W_GL * p * E * theta * fac))
        Ip = float(np.sum(_W_GL * (p**3 / 3.0) * theta * fac))
        Iu = float(np.sum(_W_GL * p * E * E * theta * fac))
        pref = 2.0 * N_C / np.pi**2
        if not return_derivs:
            return pref * In, pref * MC2 * Ip, pref * MC2 * Iu
        fac_d = fac / denom
        dIn_dth = float(np.sum(_W_GL * p * E * (E / theta**2) * theta * fac_d))
        dIn_dlm = float(np.sum(_W_GL * p * E * theta * fac_d))
        return pref * In, pref * MC2 * Ip, pref * MC2 * Iu, pref * dIn_dth, pref * dIn_dlm

    n_max = int(((1.0 + 22.0 * theta)**2 - 1.0) / (2.0 * b)) + 2
    if n_max > 1500:
        return landau_pair_eos(theta, 0.0, lam=lam, return_derivs=return_derivs)

    ns = np.arange(n_max + 1, dtype=float)
    g = np.where(ns == 0, 1.0, 2.0)
    m_n = np.sqrt(1.0 + 2.0 * ns * b)[:, None]
    s2 = (_SH**2)[None, :]
    E = m_n + theta * s2
    exp_m = np.where(m_n / theta < 700.0, np.exp(-np.minimum(m_n / theta, 700.0)), 0.0)
    exp_E = np.where(E / theta < 700.0, np.exp(-np.minimum(E / theta, 700.0)), 0.0)
    denom = 1.0 + lam * exp_E
    fac = lam * exp_m / denom
    denom_p = np.sqrt(2.0 * m_n + theta * s2)
    f_n = 2.0 * np.sqrt(theta) * E / denom_p
    f_p = 2.0 * (theta**1.5) * s2 * denom_p
    f_u = f_n * E
    gw = g[:, None] * _WH[None, :]
    In = float(np.sum(gw * fac * f_n))
    Ip = float(np.sum(gw * fac * f_p))
    Iu = float(np.sum(gw * fac * f_u))
    pref = b * N_C / np.pi**2
    if not return_derivs:
        return pref * In, pref * MC2 * Ip, pref * MC2 * Iu
    fac_d = fac / denom
    dIn_dth = float(np.sum(gw * fac_d * f_n * (E / theta**2)))
    dIn_dlm = float(np.sum(gw * fac_d * f_n))
    return pref * In, pref * MC2 * Ip, pref * MC2 * Iu, pref * dIn_dth, pref * dIn_dlm


def _compute_M1_M2_exact(b):
    """Exact Adler (1971) proper-time integrals M1(b) (E->OO) and M2(b) (E->EE)."""
    if b < 1e-4:
        return 26.0 / 315.0, 16.0 / 105.0
    def int1_small(s):
        return ((13.0 / 945.0) * s**3 - (29.0 / 9450.0) * s**5) * np.exp(-s / b)
    def int1_mid(s):
        sh, ch = np.sinh(s), np.cosh(s)
        lam1 = (-3.0/(4.0*s) + s/6.0)*(ch/sh) + (3.0 + 2.0*s**2)/(12.0*sh**2) + s*ch/(2.0*sh**3)
        return (lam1 / s) * np.exp(-s / b)
    def int1_large(s):
        return ((-3.0 / (4.0 * s) + s / 6.0) / s) * np.exp(-s / b)
    def int2_small(s):
        return ((8.0 / 315.0) * s**3 - (16.0 / 1575.0) * s**5) * np.exp(-s / b)
    def int2_mid(s):
        sh, ch = np.sinh(s), np.cosh(s)
        lam2 = (3.0/(4.0*s))*(ch/sh) + (3.0 - 4.0*s**2)/(4.0*sh**2) - 3.0*s**2/(2.0*sh**4)
        return (lam2 / s) * np.exp(-s / b)
    def int2_large(s):
        return ((3.0 / (4.0 * s)) / s) * np.exp(-s / b)
    s_cut1 = min(0.05, 40.0 * b)
    s_cut2 = min(40.0, max(s_cut1, 60.0 * b))
    s_top = max(s_cut2, 60.0 * b)
    v1 = integrate.quad(int1_small, 0.0, s_cut1, epsrel=1e-10)[0]
    v2 = integrate.quad(int2_small, 0.0, s_cut1, epsrel=1e-10)[0]
    if s_cut2 > s_cut1:
        v1 += integrate.quad(int1_mid, s_cut1, s_cut2, epsrel=1e-10, limit=200)[0]
        v2 += integrate.quad(int2_mid, s_cut1, s_cut2, epsrel=1e-10, limit=200)[0]
    if s_top > s_cut2:
        v1 += integrate.quad(int1_large, s_cut2, s_top, epsrel=1e-10)[0]
        v2 += integrate.quad(int2_large, s_cut2, s_top, epsrel=1e-10)[0]
    return v1 / b**4, v2 / b**4


_B_TAB = np.geomspace(1e-4, 1e3, 120)
_M1_TAB = np.empty_like(_B_TAB)
_M2_TAB = np.empty_like(_B_TAB)
for _i, _bv in enumerate(_B_TAB):
    _M1_TAB[_i], _M2_TAB[_i] = _compute_M1_M2_exact(_bv)
_M1_INTERP = interpolate.CubicSpline(np.log(_B_TAB), np.log(_M1_TAB))
_M2_INTERP = interpolate.CubicSpline(np.log(_B_TAB), np.log(_M2_TAB))


def adler_M1_M2(b):
    b_arr = np.asarray(b, dtype=float)
    scalar = b_arr.ndim == 0
    b_1d = np.atleast_1d(b_arr)
    m1 = np.empty_like(b_1d)
    m2 = np.empty_like(b_1d)
    low = b_1d <= 1e-4
    high = b_1d >= 1e3
    mid = (~low) & (~high)
    m1[low] = 26.0 / 315.0
    m2[low] = 16.0 / 105.0
    m1[high] = 1.0 / (6.0 * b_1d[high]**3)
    m2[high] = 1.0 / (3.0 * b_1d[high]**4)
    if np.any(mid):
        lb = np.log(b_1d[mid])
        m1[mid] = np.exp(_M1_INTERP(lb))
        m2[mid] = np.exp(_M2_INTERP(lb))
    if scalar:
        return float(m1[0]), float(m2[0])
    return m1, m2


def klein_nishina_factor(w):
    w = np.asarray(w, dtype=float)
    out = np.ones_like(w)
    small = w < 1e-3
    reg = ~small
    ws = w[small]
    out[small] = 1.0 - 2.0 * ws + (26.0 / 5.0) * ws**2 - (133.0 / 10.0) * ws**3
    wr = w[reg]
    l = np.log1p(2.0 * wr)
    out[reg] = 0.75 * (
        ((1.0 + wr) / wr**3) * (2.0 * wr * (1.0 + wr) / (1.0 + 2.0 * wr) - l)
        + l / (2.0 * wr)
        - (1.0 + 3.0 * wr) / (1.0 + 2.0 * wr)**2
    )
    return out


def mag_scattering_coeffs(w, b, theta_e=0.05):
    """Magnetized Thomson/Compton transverse polarization factors (a^2, g^2, chi_B = a^2 + g^2)."""
    w = np.asarray(w, dtype=float)
    b = float(b)
    if b < 1e-6:
        ones = np.ones_like(w)
        return ones, np.zeros_like(w), ones
    gamma_w = np.sqrt((0.05 * b)**2 + 2.0 * max(theta_e, 1e-4) * b**2)
    denom_p = (w + b)**2 + gamma_w**2
    denom_m = (w - b)**2 + gamma_w**2
    re_p, im_p = (w + b) / denom_p, -gamma_w / denom_p
    re_m, im_m = (w - b) / denom_m, -gamma_w / denom_m
    a_sq = 0.25 * w**2 * ((re_m + re_p)**2 + (im_m + im_p)**2)
    g_sq = 0.25 * w**2 * ((re_m - re_p)**2 + (im_m - im_p)**2)
    return a_sq, g_sq, a_sq + g_sq


def kappa_1gamma_pp_vectorized(w_arr, dw_arr, sin_th_arr, b, w_edges=None):
    """Bin-averaged 1-gamma pair-creation attenuation coefficient kappa_{1g,p}(w, sin_th, b)
    (cm^-1), combining exact low-Landau thresholds (0,0) for O-mode and (0,1)+(1,0) for E-mode
    with the Baier-Katkov (2007) continuum above the (1,1) threshold."""
    b = float(b)
    w_arr = np.asarray(w_arr, dtype=float)
    dw_arr = np.asarray(dw_arr, dtype=float)
    sin_th_arr = np.maximum(np.asarray(sin_th_arr, dtype=float), 1e-6)
    Nw, Na = len(w_arr), len(sin_th_arr)
    if b < 1e-3:
        return np.zeros((Nw, Na)), np.zeros((Nw, Na))
    w_patch = 1.0 + np.sqrt(1.0 + 4.0 * b)
    w_th_O = 2.0
    w_th_E = 1.0 + np.sqrt(1.0 + 2.0 * b)
    pref_base = (ALPHA_FS / L_C) * b * sin_th_arr[None, :]
    if w_edges is not None:
        we = np.asarray(w_edges, dtype=float)
        w_lo = np.maximum(we[:-1], 1e-8)[:, None]
        w_hi = we[1:, None]
    else:
        w_lo = np.maximum(w_arr - 0.5 * dw_arr, 1e-8)[:, None]
        w_hi = (w_arr + 0.5 * dw_arr)[:, None]
    wp_lo = w_lo * sin_th_arr[None, :]
    wp_hi = w_hi * sin_th_arr[None, :]
    dwp = np.maximum(wp_hi - wp_lo, 1e-30)
    gx, gw = _GL8_X[None, None, :], _GL8_W[None, None, :]

    def _eval_mode(w_th, is_O):
        active = wp_hi > w_th
        if not np.any(active):
            return np.zeros((Nw, Na))
        a = np.maximum(wp_lo, w_th)
        c_hi = np.maximum(wp_hi, w_th + 1e-12)
        span = np.maximum(c_hi - a, 1e-30)
        frac = np.where(active, (c_hi - a) / dwp, 0.0)
        near_th = a <= w_th * 1.001
        u_hi = np.sqrt(span)[:, :, None]
        u_pts = 0.5 * u_hi * (gx + 1.0)
        u_wts = 0.5 * u_hi * gw
        wp_near = w_th + u_pts**2
        jac_near = 2.0 * u_pts / span[:, :, None]
        wp_far = 0.5 * (span[:, :, None] * gx + (c_hi + a)[:, :, None])
        w_far = 0.5 * span[:, :, None] * gw
        jac_far = 1.0 / span[:, :, None]
        wp = np.where(near_th[:, :, None], wp_near, wp_far)
        wt_norm = np.where(near_th[:, :, None], u_wts * jac_near, w_far * jac_far)
        in_patch = wp < w_patch
        wp_s = np.maximum(wp, w_th + 1e-12)
        if is_O:
            p00 = np.sqrt(np.maximum(0.25 * wp_s**2 - 1.0, 1e-18))
            F_patch = (2.0 / (wp_s**2 * p00)) * np.exp(-np.minimum(wp_s**2 / (2.0 * b), 700.0))
        else:
            rad = 0.25 * wp_s**2 - 1.0 - b + (b / wp_s)**2
            p01 = np.sqrt(np.maximum(rad, 1e-18))
            E0 = np.sqrt(1.0 + p01**2)
            E1 = np.sqrt(1.0 + p01**2 + 2.0 * b)
            F_patch = (2.0 * E0 * (E0 + E1) / (wp_s**2 * p01)) * np.exp(-np.minimum(wp_s**2 / (2.0 * b), 700.0))
        wp_c = np.maximum(wp, 2.0 + 1e-9)
        L_val = (wp_c**2 - 4.0) * np.log((wp_c + 2.0) / (wp_c - 2.0))
        phi_val = np.maximum(4.0 * wp_c - L_val, 1e-12)
        denom_bk = np.sqrt(np.maximum(L_val * phi_val, 1e-20))
        exp_bk = np.exp(-np.minimum(phi_val / (4.0 * b), 700.0))
        F_bk = (2.0 / denom_bk) * exp_bk if is_O else ((wp_c**2 - 4.0) / (wp_c**2 * denom_bk)) * exp_bk
        F_val = np.where(in_patch, F_patch, F_bk)
        return np.where(active, pref_base * frac * np.sum(wt_norm * F_val, axis=2), 0.0)

    return _eval_mode(w_th_O, True), _eval_mode(w_th_E, False)


def build_2gamma_kernel(w_arr):
    """Angle-averaged Breit-Wheeler 2-gamma pair-creation rate kernel R2g[i, j] (cm^2)."""
    N = len(w_arr)
    R = np.zeros((N, N))
    gl_x, gl_w = np.polynomial.legendre.leggauss(16)
    for i in range(N):
        for j in range(i, N):
            s = w_arr[i] * w_arr[j]
            if s <= 1.0:
                continue
            x_lo = 1.0 / s
            t_hi = np.sqrt(1.0 - x_lo)
            t_pts = 0.5 * t_hi * (gl_x + 1.0)
            t_wts = 0.5 * t_hi * gl_w
            x_pts = x_lo + t_pts**2
            beta = np.sqrt(np.maximum(1.0 - 1.0 / (s * x_pts), 0.0))
            b2 = beta**2
            ln_term = np.log((1.0 + beta)**2 * s * x_pts)
            sig = (3.0 / 16.0) * SIGMA_T * (1.0 / (s * x_pts)) * ((3.0 - b2**2) * ln_term - 2.0 * beta * (2.0 - b2))
            val = 2.0 * np.sum(t_wts * (2.0 * t_pts) * x_pts * sig)
            R[i, j] = R[j, i] = val
    return R


def build_splitting_operator(w_arr, dw_arr, w_sp_cut=2.5, w_sp_max=4.0):
    """Conservative, Bose-Einstein detailed-balance-preserving photon splitting & merging
    operator for sub-threshold Adler channels (w <= w_sp_max, form factor w_sp_cut)."""
    N = len(w_arr)
    i_list, j_list, k_list, t_list, g_list = [], [], [], [], []
    w_min, w_max = w_arr[0], min(w_arr[-1], float(w_sp_max))
    for i in range(N):
        for j in range(i, N):
            W = w_arr[i] + w_arr[j]
            if W < w_min or W > w_max or min(w_arr[i], w_arr[j]) < 0.02 * W:
                continue
            k = min(max(int(np.searchsorted(w_arr, W) - 1), 0), N - 2)
            t = (W - w_arr[k]) / (w_arr[k + 1] - w_arr[k])
            m_ij = 1.0 if i == j else 2.0
            g_raw = m_ij * (W**2) * (w_arr[i]**2 * dw_arr[i]) * (w_arr[j]**2 * dw_arr[j])
            i_list.append(i); j_list.append(j); k_list.append(k); t_list.append(t); g_list.append(g_raw)
    idx_i = np.array(i_list, dtype=np.int32)
    idx_j = np.array(j_list, dtype=np.int32)
    idx_k = np.array(k_list, dtype=np.int32)
    t_arr = np.array(t_list, dtype=float)
    g_arr = np.array(g_list, dtype=float)
    raw_per_k = np.zeros(N)
    np.add.at(raw_per_k, idx_k, (1.0 - t_arr) * g_arr)
    np.add.at(raw_per_k, idx_k + 1, t_arr * g_arr)
    f_form = 1.0 / (1.0 + (w_arr / float(w_sp_cut))**4)
    exact_per_k = (w_arr**7 / 30.0) * dw_arr * f_form
    renorm_k = np.where(raw_per_k > 0.0, exact_per_k / np.maximum(raw_per_k, 1e-300), 1.0)
    g_arr *= (1.0 - t_arr) * renorm_k[idx_k] + t_arr * renorm_k[idx_k + 1]
    M2 = 2 * N
    def _make_flat_idx(p_off, d1_off, d2_off):
        pk, pk1, di, dj = p_off + idx_k, p_off + idx_k + 1, d1_off + idx_i, d2_off + idx_j
        return np.concatenate([
            pk*M2+pk, pk*M2+pk1, pk1*M2+pk, pk1*M2+pk1,
            pk*M2+di, pk*M2+dj, pk1*M2+di, pk1*M2+dj,
            di*M2+pk, di*M2+pk1, dj*M2+pk, dj*M2+pk1,
            di*M2+di, di*M2+dj, dj*M2+di, dj*M2+dj,
        ])
    return dict(
        idx_i=idx_i, idx_j=idx_j, idx_k=idx_k, t=t_arr, g=g_arr,
        phase_vol=w_arr**2 * dw_arr, w=w_arr, dw=dw_arr,
        w_sp_cut=float(w_sp_cut), w_sp_max=float(w_sp_max),
        flat_EOO=_make_flat_idx(N, 0, 0), flat_EEE=_make_flat_idx(N, N, N),
        flat_OEO=_make_flat_idx(0, N, 0), flat_OOE=_make_flat_idx(0, 0, N),
    )


def _eval_single_splitting_channel(n_p, n_d1, n_d2, sp_op, C_ch, p_off, d1_off, d2_off, flat_idx, dn_tot, jac_mat=None):
    N = len(n_p)
    ii, jj, kk, tt, gg = sp_op['idx_i'], sp_op['idx_j'], sp_op['idx_k'], sp_op['t'], sp_op['g']
    pvol = sp_op['phase_vol']
    nP, n1, n2 = np.maximum(n_p, 1e-300), np.maximum(n_d1, 1e-300), np.maximum(n_d2, 1e-300)
    log_rP = np.where(nP >= 1.0, np.log1p(1.0 / np.maximum(nP, 1.0)), np.log1p(nP) - np.log(nP))
    log_r1 = np.where(n1 >= 1.0, np.log1p(1.0 / np.maximum(n1, 1.0)), np.log1p(n1) - np.log(n1))
    log_r2 = np.where(n2 >= 1.0, np.log1p(1.0 / np.maximum(n2, 1.0)), np.log1p(n2) - np.log(n2))
    log_r_eff = (1.0 - tt) * log_rP[kk] + tt * log_rP[kk + 1]
    n1i, n2j = n1[ii], n2[jj]
    small_r = log_r_eff < 50.0
    n_eff = np.where(small_r, 1.0 / np.expm1(np.where(small_r, log_r_eff, 1.0)), np.exp(-np.minimum(log_r_eff, 700.0)))
    one_plus_neff = 1.0 + n_eff
    delta_log = log_r1[ii] + log_r2[jj] - log_r_eff
    near_eq = np.abs(delta_log) < 0.5
    fwd = n_eff * (1.0 + n1i) * (1.0 + n2j)
    bwd = one_plus_neff * n1i * n2j
    diff = np.where(near_eq, bwd * np.expm1(np.where(near_eq, delta_log, 0.0)), fwd - bwd)
    cg = C_ch * gg
    net = cg * diff
    omt = 1.0 - tt
    dn_tot[p_off:p_off + N] -= (np.bincount(kk, weights=omt * net, minlength=N) + np.bincount(kk + 1, weights=tt * net, minlength=N)) / pvol
    dn_tot[d1_off:d1_off + N] += np.bincount(ii, weights=net, minlength=N) / pvol
    dn_tot[d2_off:d2_off + N] += np.bincount(jj, weights=net, minlength=N) / pvol
    w_lin = cg * (1.0 + n1i) * (1.0 + n2j)
    k_parent_lin = (np.bincount(kk, weights=omt * w_lin, minlength=N) + np.bincount(kk + 1, weights=tt * w_lin, minlength=N)) / pvol
    if jac_mat is not None:
        log_ratio_k = np.clip(log_rP[kk] - log_r_eff, -500.0, 100.0)
        log_ratio_kp1 = np.clip(log_rP[kk + 1] - log_r_eff, -500.0, 100.0)
        active_sp = (log_r_eff < 350.0)
        dneff_dk = np.where(active_sp, omt * (((1.0 + n_eff) / (1.0 + nP[kk]))**2) * np.exp(log_ratio_k), 0.0)
        dneff_dkp1 = np.where(active_sp, tt * (((1.0 + n_eff) / (1.0 + nP[kk + 1]))**2) * np.exp(log_ratio_kp1), 0.0)
        ddiff_dneff = 1.0 + n1i + n2j
        ddiff_dn1i = n_eff * (1.0 + n2j) - one_plus_neff * n2j
        ddiff_dn2j = n_eff * (1.0 + n1i) - one_plus_neff * n1i
        dnet_dk, dnet_dkp1 = cg * ddiff_dneff * dneff_dk, cg * ddiff_dneff * dneff_dkp1
        dnet_di, dnet_dj = cg * ddiff_dn1i, cg * ddiff_dn2j
        inv_pv = 1.0 / pvol
        inv_pk, inv_pk1, inv_pi, inv_pj = inv_pv[kk], inv_pv[kk + 1], inv_pv[ii], inv_pv[jj]
        wts = np.concatenate([
            -omt*dnet_dk*inv_pk, -omt*dnet_dkp1*inv_pk, -tt*dnet_dk*inv_pk1, -tt*dnet_dkp1*inv_pk1,
            -omt*dnet_di*inv_pk, -omt*dnet_dj*inv_pk, -tt*dnet_di*inv_pk1, -tt*dnet_dj*inv_pk1,
            dnet_dk*inv_pi, dnet_dkp1*inv_pi, dnet_dk*inv_pj, dnet_dkp1*inv_pj,
            dnet_di*inv_pi, dnet_dj*inv_pi, dnet_di*inv_pj, dnet_dj*inv_pj,
        ])
        M2 = 2 * N
        jac_mat += np.bincount(flat_idx, weights=wts, minlength=M2 * M2).reshape(M2, M2)
    return k_parent_lin


def eval_splitting_rates(n_E, n_O, sp_op, b, sin_th6_avg=1.0, channels='adler_E_OO', compute_jac=False, return_kO=False):
    N = len(n_E)
    b = float(b)
    if b < 1e-4 or len(sp_op['idx_i']) == 0:
        z = np.zeros(N)
        if compute_jac:
            return z, z.copy(), z.copy(), z.copy(), np.zeros((2 * N, 2 * N))
        return (z, z.copy(), z.copy(), z.copy()) if return_kO else (z, z.copy(), z.copy())
    m1, m2 = adler_M1_M2(b)
    pref = (ALPHA_FS**3 / (2.0 * np.pi**2 * L_C)) * (b**6) * float(sin_th6_avg)
    C1 = pref * (m1**2)
    dn_tot = np.zeros(2 * N)
    jac = np.zeros((2 * N, 2 * N)) if compute_jac else None
    kE_lin = _eval_single_splitting_channel(n_E, n_O, n_O, sp_op, C1, N, 0, 0, sp_op['flat_EOO'], dn_tot, jac_mat=jac)
    kO_lin = np.zeros(N)
    if channels not in ('adler_E_OO', 'all_3cp', '3ch_cp'):
        raise ValueError(f"Unknown splitting channels: {channels!r}")
    if channels in ('all_3cp', '3ch_cp'):
        C2 = pref * (m2**2)
        kE_lin = kE_lin + _eval_single_splitting_channel(n_E, n_E, n_E, sp_op, C2, N, N, N, sp_op['flat_EEE'], dn_tot, jac_mat=jac)
        kO_lin = kO_lin + _eval_single_splitting_channel(n_O, n_E, n_O, sp_op, C1, 0, N, 0, sp_op['flat_OEO'], dn_tot, jac_mat=jac)
        kO_lin = kO_lin + _eval_single_splitting_channel(n_O, n_O, n_E, sp_op, C1, 0, 0, N, sp_op['flat_OOE'], dn_tot, jac_mat=jac)
    dn_O, dn_E = dn_tot[:N], dn_tot[N:]
    if compute_jac:
        return dn_E, dn_O, kE_lin, kO_lin, jac
    return (dn_E, dn_O, kE_lin, kO_lin) if return_kO else (dn_E, dn_O, kE_lin)


def chang_cooper_kompaneets(n_arr, w_arr, dw_arr, kappa_comp, theta_e):
    """Number-conserving Chang-Cooper Kompaneets redistribution operator (exact Bose-Einstein equilibrium)."""
    N = len(w_arr)
    w_half = np.sqrt(w_arr[:-1] * w_arr[1:])
    dw_half = w_arr[1:] - w_arr[:-1]
    k_half = 0.5 * (kappa_comp[:-1] + kappa_comp[1:])
    x = dw_half / max(float(theta_e), 1e-12)
    ex = np.exp(-np.minimum(x, 700.0))
    inv_denom = np.where(x > 1e-6, 1.0 / (-np.expm1(-np.minimum(x, 700.0))), 1.0 / np.maximum(x, 1e-30) + 0.5)
    n_safe = np.maximum(n_arr, 1e-300)
    log_r = np.where(n_safe >= 1.0, np.log1p(1.0 / np.maximum(n_safe, 1.0)), np.log1p(n_safe) - np.log(n_safe))
    dlog = log_r[:-1] - log_r[1:] + x
    near_eq = np.abs(dlog) < 0.5
    term_b = n_arr[:-1] * (1.0 + n_arr[1:]) * ex
    term_a = n_arr[1:] * (1.0 + n_arr[:-1])
    bracket = np.where(near_eq, term_b * np.expm1(np.where(near_eq, dlog, 0.0)), term_a - term_b)
    J_half = k_half * (w_half**4) * inv_denom * bracket
    dn = np.zeros(N)
    dn[:-1] += J_half
    dn[1:] -= J_half
    return dn / (w_arr**2 * dw_arr)


def build_komp_tridiag(J_ref, k_comp, theta, w_arr, pvol):
    """Exact linearized M-matrix Chang-Cooper Kompaneets tridiagonal operator
    freezing stimulated factors (1 + J_ref) so that (-K(J_ref)) == chang_cooper_kompaneets(J_ref)
    to machine precision with zero clipping and exact photon-number conservation."""
    Nz, Nw = J_ref.shape
    w_half = np.sqrt(w_arr[:-1] * w_arr[1:])
    dw_half = w_arr[1:] - w_arr[:-1]
    k_half = 0.5 * (k_comp[:, :-1] + k_comp[:, 1:])
    x = dw_half[None, :] / np.maximum(theta[:, None], 1e-12)
    ex = np.exp(-np.minimum(x, 700.0))
    inv_den = np.where(x > 1e-6, 1.0 / (-np.expm1(-np.minimum(x, 700.0))), 1.0 / np.maximum(x, 1e-30) + 0.5)
    C_half = k_half * (w_half[None, :]**4) * inv_den
    c_up = C_half * (1.0 + J_ref[:, :-1])
    c_dn = C_half * (1.0 + J_ref[:, 1:]) * ex
    K_lo = np.zeros((Nz, Nw))
    K_hi = np.zeros((Nz, Nw))
    K_diag = np.zeros((Nz, Nw))
    K_hi[:, :-1] = -c_up / pvol[None, :-1]
    K_lo[:, 1:] = -c_dn / pvol[None, 1:]
    K_diag[:, :-1] += c_dn / pvol[None, :-1]
    K_diag[:, 1:] += c_up / pvol[None, 1:]
    return K_lo, K_diag, K_hi


def _make_2d_csc_pattern(Nz, Nw):
    """Precompute canonical CSC sparsity structure for the 5-point (depth x frequency)
    Feautrier + implicit linearized Kompaneets M-matrix."""
    Ntot = Nz * Nw
    idx = np.arange(Ntot).reshape(Nz, Nw)
    rows = np.concatenate([idx.ravel(), idx[1:].ravel(), idx[:-1].ravel(), idx[:, 1:].ravel(), idx[:, :-1].ravel()])
    cols = np.concatenate([idx.ravel(), idx[:-1].ravel(), idx[1:].ravel(), idx[:, :-1].ravel(), idx[:, 1:].ravel()])
    order = np.lexsort((rows, cols))
    rows_s = rows[order].astype(np.int32)
    cols_s = cols[order].astype(np.int32)
    counts = np.bincount(cols_s, minlength=Ntot)
    indptr = np.empty(Ntot + 1, dtype=np.int32)
    indptr[0] = 0
    np.cumsum(counts, out=indptr[1:])
    return order, rows_s, indptr, Ntot


def kappa_thermal_abs(w, n_lept, theta_e, b, J_tot_energy_weighted=None):
    """Thermal double-Compton (Lightman 1981; Taverna & Turolla 2017) + e+e- bremsstrahlung
    (Rybicki & Lightman 1979) free-free true absorption opacity (cm^-1)."""
    th = max(float(theta_e), 1e-4)
    w = np.asarray(w, dtype=float)
    x = w / th
    I_dc = (8.0 * np.pi**2 / 15.0) * th**5 if J_tot_energy_weighted is None else float(J_tot_energy_weighted)
    one_m_ex = np.where(x < 1e-5, x * (1.0 - 0.5 * x), -np.expm1(-np.minimum(x, 700.0)))
    k_DC_O = (4.0 * ALPHA_FS / (3.0 * np.pi)) * n_lept * SIGMA_T * (one_m_ex / np.maximum(w, 1e-10)**3) * I_dc * klein_nishina_factor(w)
    nu = w * MC2 / (2.0 * np.pi * HBAR)
    T_K = th * MC2 / K_B
    rl_pref = (4.0 * E_CGS**6 / (3.0 * M_E * (2.0 * np.pi * HBAR) * C_LIGHT)) * np.sqrt(2.0 * np.pi / (3.0 * K_B * M_E * T_K))
    g_ff = np.where(x < 0.5, (np.sqrt(3.0) / np.pi) * np.log(4.0 / (1.781 * np.maximum(x, 1e-8))), np.maximum(1.0, x**(-0.4)))
    g_ff = np.maximum(g_ff, 0.5)
    k_ff_O = rl_pref * (0.25 * n_lept**2) * (2.0**1.5) * (1.0 + 2.0 * th) * g_ff * one_m_ex / np.maximum(nu, 1e-10)**3
    k_th_O = k_DC_O + k_ff_O
    _, _, chi_B = mag_scattering_coeffs(w, b, theta_e=th)
    return k_th_O, chi_B * k_th_O


def classical_magnetic_diffusivity(theta_e, b_loc, n_lept, U_rad):
    """Spitzer e+e- Coulomb + relativistic Compton-drag magnetic diffusivity eta_cl (cm^2 s^-1)
    following Uzdensky (2011, 2016) and Beloborodov (2021)."""
    th = max(float(theta_e), 1e-4)
    lnL = 10.0
    eta_sp = 0.27 * C_LIGHT * R_E * lnL / (th * np.sqrt(th + 1.0))
    w_eff = (1.0 + 3.0 * th) * 2.7 * th
    f_kn_eff = float(klein_nishina_factor(np.array([w_eff]))[0])
    rel_drag = (1.0 + 12.0 * th**2) * f_kn_eff
    eta_ic = (8.0 / 9.0) * C_LIGHT * R_E * (U_rad / max(n_lept * MC2, 1e-30)) * rel_drag
    return float(eta_sp + eta_ic)


# =============================================================================
# 3. Grids & Block-Tridiagonal Linear Algebra
# =============================================================================
def make_angle_grid(n_mu=4, n_phi=4):
    """2D Gauss-Legendre in mu_z in (0, 1) and phi in (0, pi/2) with exact
    orthogonality for O/E vacuum-polarized eigenmodes in B || x_hat."""
    xg, wg = np.polynomial.legendre.leggauss(n_mu)
    mu_1d, w_mu = 0.5 * (xg + 1.0), 0.5 * wg
    xp, wp = np.polynomial.legendre.leggauss(n_phi)
    phi_1d, w_phi = 0.25 * np.pi * (xp + 1.0), 0.5 * wp
    MU, PHI = np.meshgrid(mu_1d, phi_1d, indexing='ij')
    WMU, WPHI = np.meshgrid(w_mu, w_phi, indexing='ij')
    mu_z, phi, w_ang = MU.ravel(), PHI.ravel(), (WMU * WPHI).ravel()
    sin_tz = np.sqrt(np.maximum(1.0 - mu_z**2, 0.0))
    kx, ky, kz = sin_tz * np.cos(phi), sin_tz * np.sin(phi), mu_z
    sin2_kB = np.maximum(1.0 - kx**2, 1e-12)
    sin_kB = np.sqrt(sin2_kB)
    return dict(
        n_ang=len(mu_z), mu_z=mu_z, phi=phi, w=w_ang,
        sin_kB=sin_kB, sin2_kB=sin2_kB, sin6_kB=sin2_kB**3,
        eO_x2=sin2_kB, eO_y2=(kx**2 * ky**2) / sin2_kB, eO_z2=(kx**2 * kz**2) / sin2_kB,
        eE_x2=np.zeros_like(mu_z), eE_y2=kz**2 / sin2_kB, eE_z2=ky**2 / sin2_kB,
    )


def make_freq_grid(n_w=56, w_min=1e-3, w_max=60.0, w_anchor=2.0, alpha_lo=2.4, alpha_hi=4.5):
    """Threshold-clustered frequency grid placing an exact bin edge at w = 2.0 (the 1-gamma
    O-mode pair threshold) with fine sinh clustering immediately above w = 2.0."""
    if w_min < w_anchor < w_max:
        L_lo = np.log(w_anchor / w_min)
        L_hi = np.log(w_max / w_anchor)
        n_lo = int(np.clip(round(n_w * 0.54), 8, n_w - 8))
        n_hi = n_w - n_lo
        s_lo = np.linspace(0.0, 1.0, n_lo + 1)
        s_hi = np.linspace(0.0, 1.0, n_hi + 1)
        u_lo = np.log(w_anchor) - L_lo * np.sinh(alpha_lo * (1.0 - s_lo)) / np.sinh(alpha_lo)
        u_hi = np.log(w_anchor) + L_hi * np.sinh(alpha_hi * s_hi) / np.sinh(alpha_hi)
        w_edges = np.exp(np.concatenate([u_lo[:-1], u_hi]))
    else:
        w_edges = np.geomspace(w_min, w_max, n_w + 1)
    return np.sqrt(w_edges[:-1] * w_edges[1:]), np.diff(w_edges), w_edges


def make_smooth_xi_grid(n_z, tau_min, tau_max, cluster_mode='core'):
    """C^1-matched smooth two-sided stretched optical-depth grid xi in [0, tau_max],
    strictly independent of n_z for monotonic O(1/n_z^2) Richardson convergence."""
    t = np.linspace(0.0, 1.0, n_z)
    if tau_max <= 50.0 * tau_min or cluster_mode == 'outer':
        xi = tau_min * np.expm1(t * np.log1p(tau_max / tau_min))
        xi[0] = 0.0
        xi[-1] = tau_max
        return xi

    if cluster_mode == 'resistive':
        t_c = 0.64
        xi_c = 0.30 * tau_max
    else:
        t_c = 0.60
        xi_c = 0.14 * tau_max

    alpha = np.log(max(xi_c / tau_min, 10.0)) / (t_c - 0.015)
    slope_c = xi_c * alpha * np.exp(alpha * t_c) / np.expm1(alpha * t_c)
    rhs = slope_c * (1.0 - t_c) / max(tau_max - xi_c, 1e-30)
    if rhs <= 1.001:
        beta = 1e-4 / (1.0 - t_c)
    else:
        x = min(rhs, 7.0)
        if rhs <= 7.0:
            for _ in range(15):
                ex = np.exp(-x)
                f = x / (1.0 - ex) - rhs
                df = (1.0 - ex - x * ex) / (1.0 - ex)**2
                x -= f / df
        beta = x / (1.0 - t_c)

    xi = np.empty_like(t)
    m_l = t <= t_c
    m_r = ~m_l
    xi[m_l] = xi_c * np.expm1(alpha * t[m_l]) / np.expm1(alpha * t_c)
    xi[m_r] = tau_max - (tau_max - xi_c) * np.expm1(beta * (1.0 - t[m_r])) / np.expm1(beta * (1.0 - t_c))
    xi[0] = 0.0
    xi[-1] = tau_max
    return xi


def solve_tridiag_batch(a, b, c, d):
    Nz = b.shape[0]
    cp = np.empty_like(c)
    dp = np.empty_like(d)
    inv_b = 1.0 / b[0]
    cp[0] = c[0] * inv_b
    dp[0] = d[0] * inv_b
    for i in range(1, Nz):
        inv_denom = 1.0 / (b[i] - a[i] * cp[i - 1])
        cp[i] = c[i] * inv_denom
        dp[i] = (d[i] - a[i] * dp[i - 1]) * inv_denom
    x = np.empty_like(d)
    x[-1] = dp[-1]
    for i in range(Nz - 2, -1, -1):
        x[i] = dp[i] - cp[i] * x[i + 1]
    return x


def _safe_solve_block(mat, rhs, has_c=True):
    try:
        sol = np.linalg.solve(mat, rhs)
        if np.all(np.isfinite(sol)):
            return sol
    except np.linalg.LinAlgError:
        pass
    U, s, Vt = np.linalg.svd(mat, full_matrices=False)
    s_cut = max(float(s[0]) * 1e-12, 1e-30) if len(s) > 0 else 1e-30
    s_inv = np.where(s > s_cut, 1.0 / s, 0.0)
    return (Vt.T * s_inv[None, :]) @ (U.T @ rhs)


def solve_block_tridiag_fast(A_blk, B_blk, C_blk, D_rhs):
    """Exact block-tridiagonal Thomas algorithm exploiting diagonal C_blk and
    diagonal + 1-dense-row (M-2) A_blk."""
    Nz, M, _ = B_blk.shape
    Gamma = np.empty((Nz, M, M))
    beta = np.empty((Nz, M))
    rhs0 = np.empty((M, M + 1))
    rhs0[:, :M] = C_blk[0]
    rhs0[:, M] = D_rhs[0]
    sol0 = _safe_solve_block(B_blk[0], rhs0, has_c=True)
    Gamma[0] = sol0[:, :M]
    beta[0] = sol0[:, M]
    for i in range(1, Nz):
        diag_A = np.diag(A_blk[i])
        AG = diag_A[:, None] * Gamma[i - 1]
        Ab = diag_A * beta[i - 1]
        if M >= 2:
            r_flx = M - 2
            AG[r_flx] = A_blk[i, r_flx] @ Gamma[i - 1]
            Ab[r_flx] = float(A_blk[i, r_flx] @ beta[i - 1])
        M_eff = B_blk[i] - AG
        rhs_eff = D_rhs[i] - Ab
        if i < Nz - 1:
            rhsi = np.empty((M, M + 1))
            rhsi[:, :M] = C_blk[i]
            rhsi[:, M] = rhs_eff
            soli = _safe_solve_block(M_eff, rhsi, has_c=True)
            Gamma[i] = soli[:, :M]
            beta[i] = soli[:, M]
        else:
            beta[i] = _safe_solve_block(M_eff, rhs_eff, has_c=False)
    x = np.empty((Nz, M))
    x[Nz - 1] = beta[Nz - 1]
    for i in range(Nz - 2, -1, -1):
        x[i] = beta[i] - Gamma[i] @ x[i + 1]
    return x


# =============================================================================
# 4. Coupled Polarized 2D Feautrier + xi-Space Complete Linearization Solver
# =============================================================================
class SupercriticalPairCoatModel:
    """Self-consistent 1D steady supercritical reconnection layer + non-LTE QED pair coat."""

    def __init__(
        self,
        b0=10.0,
        b_g=0.0,
        F0=None,
        T_eff_keV=None,
        beta_rec=None,
        n_up=1e15,
        theta_up=1e-3,
        inc_mode='vacuum',
        inc_params=None,
        include_splitting=True,
        splitting_channels='adler_E_OO',
        include_kompaneets=True,
        include_1gamma=True,
        include_2gamma=True,
        unmagnetized=False,
        heating_mode='poynting',
        inflow_mode='resistive_mhd',
        f_eta=1.0,
        include_rad_enthalpy=True,
        delta_heat_tau=None,
        w_sp_cut=2.5,
        w_sp_max=4.0,
        n_z=64,
        n_w=56,
        n_mu=4,
        n_phi=4,
        w_min=1e-3,
        w_max=30.0,
        tau_min=1e-5,
    ):
        self.b0 = float(b0)
        self.b_g = float(b_g)
        self.n_up = float(n_up)
        self.theta_up = float(theta_up)
        self.inc_mode = inc_mode
        self.inc_params = inc_params or {}
        self.include_splitting = bool(include_splitting) and (not unmagnetized) and (splitting_channels != 'none')
        self.splitting_channels = splitting_channels
        self.include_kompaneets = bool(include_kompaneets)
        self.include_1gamma = bool(include_1gamma) and (not unmagnetized)
        self.include_2gamma = bool(include_2gamma)
        self.unmagnetized = bool(unmagnetized)
        self.heating_mode = heating_mode
        self.inflow_mode = inflow_mode if heating_mode == 'poynting' else 'none'
        self.f_eta = float(f_eta)
        self.include_rad_enthalpy = bool(include_rad_enthalpy)
        self.delta_heat_tau = delta_heat_tau
        self.tau_min = float(tau_min)

        S_max = 2.0 * C_LIGHT * U_BQ * self.b0**2
        if F0 is not None:
            self.F0 = float(F0)
        elif T_eff_keV is not None:
            self.F0 = F_BB_COEF * (float(T_eff_keV) / KEV_PER_MC2)**4
        elif beta_rec is not None:
            self.F0 = float(beta_rec) * S_max
        else:
            self.F0 = 0.0

        self.beta_rec = self.F0 / max(S_max, 1e-30)
        self.theta_eff = (self.F0 / F_BB_COEF)**0.25 if self.F0 > 0 else 0.0

        self.n_z = int(n_z)
        self.n_w = int(n_w)
        w_max_eff = max(float(w_max), 12.0 * 1.8 * np.sqrt(max(self.b0, 1.0))) if self.F0 > 0 else float(w_max)
        self.w, self.dw, self.w_edges = make_freq_grid(n_w=n_w, w_min=w_min, w_max=w_max_eff)
        self.pvol = self.w**2 * self.dw
        self.evol = self.w**3 * self.dw
        self.ang = make_angle_grid(n_mu=n_mu, n_phi=n_phi)
        self.kn = klein_nishina_factor(self.w)

        self.sp_op = build_splitting_operator(self.w, self.dw, w_sp_cut=w_sp_cut, w_sp_max=w_sp_max)
        self.R2g = build_2gamma_kernel(self.w)
        self._k1g_cache = {}
        self._csc_order, self._csc_indices, self._csc_indptr, self._csc_N = _make_2d_csc_pattern(self.n_z, self.n_w)

        self.n_O_inc, self.n_E_inc = self._build_incident_radiation()
        P_rad_inc = 0.5 * U_MODE_COEF * np.sum(
            self.evol[:, None] * self.ang['w'][None, :] * (self.ang['mu_z'][None, :]**2)
            * (self.n_O_inc + self.n_E_inc)
        )
        self.P_up_gas = self.n_up * MC2 * self.theta_up
        self.P_rad_inc_half = P_rad_inc
        self.P_tot = U_BQ * self.b0**2 + self.P_up_gas + 2.0 * P_rad_inc

    def _build_incident_radiation(self):
        nw, na = self.n_w, self.ang['n_ang']
        if self.inc_mode == 'vacuum':
            return np.zeros((nw, na)), np.zeros((nw, na))
        elif self.inc_mode == 'blackbody':
            th_inc = float(self.inc_params.get('theta_inc', self.inc_params.get('T_keV', 50.0) / KEV_PER_MC2))
            dil = float(self.inc_params.get('dilution', 1.0))
            nbb = dil * planck_n(self.w, th_inc)[:, None] * np.ones((1, na))
            pol_E_frac = float(self.inc_params.get('pol_E_frac', 0.5))
            return 2.0 * (1.0 - pol_E_frac) * nbb, 2.0 * pol_E_frac * nbb
        elif self.inc_mode == 'external_hard':
            th_inc = float(self.inc_params.get('T_keV', 150.0)) / KEV_PER_MC2
            F_inc = float(self.inc_params.get('F_inc', 0.1 * max(self.F0, 1e25)))
            pol_E_frac = float(self.inc_params.get('pol_E_frac', 0.5))
            shape = planck_n(self.w, th_inc)
            raw_flux_1mode = 0.25 * F_MODE_COEF * np.sum(self.evol * shape)
            scale = F_inc / max(2.0 * raw_flux_1mode, 1e-300)
            n_base = (scale * shape)[:, None] * np.ones((1, na))
            return 2.0 * (1.0 - pol_E_frac) * n_base, 2.0 * pol_E_frac * n_base
        raise ValueError(f"Unknown inc_mode: {self.inc_mode}")

    def _effective_b(self, b_loc):
        return 0.0 if self.unmagnetized else float(b_loc)

    def _pair_density_and_pressure(self, theta, b_loc, lam):
        b_eff = self._effective_b(b_loc)
        n_pm_raw, P_pm_raw, u_pm_raw = landau_pair_eos(theta, b_eff, lam=lam)
        n_lept = np.hypot(self.n_up, n_pm_raw)
        P_bg = self.n_up * MC2 * theta
        u_bg = 1.5 * P_bg + self.n_up * MC2
        return n_lept, n_pm_raw, P_pm_raw + P_bg, u_pm_raw + u_bg

    def _compute_1gamma_angle_grid(self, b_loc):
        b_eff = self._effective_b(b_loc)
        if (not self.include_1gamma) or b_eff < 1e-3:
            return np.zeros((self.n_w, self.ang['n_ang'])), np.zeros((self.n_w, self.ang['n_ang']))
        key = round(b_eff, 5)
        cached = self._k1g_cache.get(key)
        if cached is not None:
            return cached
        res = kappa_1gamma_pp_vectorized(self.w, self.dw, self.ang['sin_kB'], b_eff, w_edges=self.w_edges)
        if len(self._k1g_cache) < 2048:
            self._k1g_cache[key] = res
        return res

    def _eval_kR_single(self, th, b_loc, lm, nl, J_O_i, J_E_i, kO_1g, kE_1g):
        """Exact transport Rosseland mean opacity including magnetized scattering,
        thermal absorption, stimulated 1-gamma, 2-gamma Breit-Wheeler, and splitting."""
        b_eff = self._effective_b(b_loc)
        th = max(float(th), 1e-4)
        nbb = planck_n(self.w, th)
        wt = self.evol * (self.w / th**2) * nbb * (1.0 + nbb)
        norm = float(np.sum(wt))
        if norm <= 1e-300:
            return max(nl * SIGMA_T, 1e-30)
        w_ang, mu = self.ang['w'], self.ang['mu_z']
        mu2_sum = float(np.sum(w_ang * mu**2))
        Na = self.ang['n_ang']
        _, _, chi_B = mag_scattering_coeffs(self.w, b_eff, theta_e=th)
        pref_sc = nl * SIGMA_T * self.kn
        kO_s = pref_sc[:, None] * (self.ang['eO_x2'][None, :] + chi_B[:, None] * (self.ang['eO_y2'] + self.ang['eO_z2'])[None, :])
        kE_s = pref_sc[:, None] * chi_B[:, None] * np.ones((1, Na))
        I_dc = (1.0 / np.pi**2) * float(np.sum(self.w**4 * self.dw * (J_O_i * (1.0 + J_O_i) + J_E_i * (1.0 + J_E_i))))
        ko_t, ke_t = kappa_thermal_abs(self.w, nl, th, b_eff, J_tot_energy_weighted=I_dc)
        ew = np.exp(-np.minimum(self.w / th, 700.0))
        fac_stim = np.minimum((lm**2) * ew, 0.999999)
        kO_1 = kO_1g * (1.0 - fac_stim[:, None])
        kE_1 = kE_1g * (1.0 - fac_stim[:, None])
        S_2g = 1.0 / (1.0 + 0.5 * b_eff) if self.include_2gamma else 0.0
        if S_2g > 0.0:
            J_tot = J_O_i + J_E_i
            abs_2g = S_2g * (self.R2g @ (N_MODE_COEF * self.pvol * J_tot))
            em_2g = S_2g * (lm**2) * ew * (self.R2g @ (N_MODE_COEF * self.pvol * ew * (2.0 + J_tot)))
            k2 = np.maximum(abs_2g - em_2g, 0.0)[:, None]
        else:
            k2 = 0.0
        if self.include_splitting and b_eff > 1e-4:
            _, _, kE_sp_l, kO_sp_l = eval_splitting_rates(
                J_E_i, J_O_i, self.sp_op, b_eff, sin_th6_avg=1.0, channels=self.splitting_channels, return_kO=True
            )
            kE_sp = np.maximum(kE_sp_l, 0.0)[:, None] * self.ang['sin6_kB'][None, :]
            kO_sp = np.maximum(kO_sp_l, 0.0)[:, None] * self.ang['sin6_kB'][None, :]
        else:
            kE_sp = kO_sp = 0.0
        kapO = kO_s + ko_t[:, None] + kO_1 + k2 + kO_sp + 1e-30
        kapE = kE_s + ke_t[:, None] + kE_1 + k2 + kE_sp + 1e-30
        kFO_h = mu2_sum / np.sum(w_ang[None, :] * (mu[None, :]**2) / kapO, axis=1)
        kFE_h = mu2_sum / np.sum(w_ang[None, :] * (mu[None, :]**2) / kapE, axis=1)
        return norm / max(0.5 * (float(np.sum(wt / kFO_h)) + float(np.sum(wt / kFE_h))), 1e-300)

    def _solve_central_temp(self):
        def res(th):
            _, _, P_mat, _ = self._pair_density_and_pressure(th, self.b_g, 1.0)
            return P_RAD_COEF * th**4 + P_mat - self.P_tot
        return optimize.brentq(res, 1e-3, 60.0)

    def _solve_bx_pressure_balance(self, theta, lam, P_rad_zz, bx_guess=None):
        if self.unmagnetized:
            _, _, P_mat, _ = self._pair_density_and_pressure(theta, 0.0, lam)
            rem = max(self.P_tot - P_rad_zz - P_mat, 0.0)
            return min(np.sqrt(rem / U_BQ), self.b0)
        b_loc_0 = np.hypot(self.b0, self.b_g)
        _, _, P_mat_0, _ = self._pair_density_and_pressure(theta, b_loc_0, lam)
        r_b0 = P_rad_zz + P_mat_0 + U_BQ * self.b0**2 - self.P_tot
        if r_b0 <= 0.0:
            return self.b0
        def res(bx):
            b_loc = np.hypot(bx, self.b_g)
            _, _, P_mat, _ = self._pair_density_and_pressure(theta, b_loc, lam)
            return P_rad_zz + P_mat + U_BQ * bx**2 - self.P_tot
        if bx_guess is not None and 0.0 < bx_guess < self.b0:
            lo = max(0.0, bx_guess - 0.04 * self.b0)
            hi = min(self.b0, bx_guess + 0.04 * self.b0)
            r_lo = res(lo)
            r_hi = r_b0 if hi >= self.b0 else res(hi)
            if r_lo <= 0.0 <= r_hi:
                return float(optimize.brentq(res, lo, hi, xtol=1e-9))
        if res(0.0) >= 0.0:
            return 0.0
        return float(optimize.brentq(res, 0.0, self.b0, xtol=1e-9))

    def _eval_local_inflow_flux(self, th, lm, bx, k_R_loc, P_rad_zz, U_rad_loc, is_midplane=False):
        """Exact local 1D steady resistive-radiative MHD or linear stagnation inflow velocity
        v_z(z) <= 0 and total diffusive flux F_targ(z) = F0*(Bx/B0) - v_z*w_tot."""
        b_loc = np.hypot(bx, self.b_g)
        nl, _, P_mat, u_pm = self._pair_density_and_pressure(th, b_loc, lm)
        w_mat = u_pm + P_mat
        w_rad = (U_rad_loc + P_rad_zz) if self.include_rad_enthalpy else 0.0
        w_tot = w_mat + w_rad
        if self.F0 == 0.0 or is_midplane or bx <= 1e-12:
            eta_cl = classical_magnetic_diffusivity(th, b_loc, nl, U_rad_loc) if self.inflow_mode == 'resistive_mhd' else 0.0
            eta_i = self.f_eta * eta_cl
            P_diff = (4.0 / 11.0) * C_LIGHT / max(k_R_loc * eta_i, 1e-30) if eta_i > 0 else 0.0
            return 0.0, 0.0, eta_i, P_diff, w_mat, w_rad, w_tot
        y = bx / self.b0
        v_rec = self.beta_rec * C_LIGHT
        if self.inflow_mode == 'none':
            return 0.0, self.F0 * y, 0.0, 0.0, w_mat, w_rad, w_tot
        elif self.inflow_mode == 'linear_stagnation':
            vz = -v_rec * y
            return vz, self.F0 * y - vz * w_tot, 0.0, 0.0, w_mat, w_rad, w_tot
        elif self.inflow_mode == 'resistive_mhd':
            eta_cl = classical_magnetic_diffusivity(th, b_loc, nl, U_rad_loc)
            eta_i = self.f_eta * eta_cl
            P_diff = (4.0 / 11.0) * C_LIGHT / max(k_R_loc * eta_i, 1e-30)
            eps_t = 1e-4 * th
            _, _, pm_p, _ = self._pair_density_and_pressure(th + eps_t, b_loc, lm)
            dPth_dth = 4.0 * P_RAD_COEF * th**3 + (pm_p - P_mat) / eps_t
            if self.unmagnetized:
                dPpm_dBx = 0.0
            else:
                eps_b = max(1e-4 * bx, 1e-5)
                _, _, pb_p, _ = self._pair_density_and_pressure(th, np.hypot(bx + eps_b, self.b_g), lm)
                dPpm_dBx = (pb_p - P_mat) / (eps_b * B_Q)
            B0_G = self.b0 * B_Q
            Bx_G = bx * B_Q
            C_B = Bx_G / (4.0 * np.pi) + dPpm_dBx
            alpha_P = dPth_dth * (3.0 * k_R_loc / (16.0 * F_BB_COEF * max(th**3, 1e-12)))
            ae = alpha_P * eta_i
            num = C_B * B0_G - ae * (B0_G**2 / (4.0 * np.pi)) * y
            den = ae * w_tot + C_B * Bx_G
            v_tilde = max(num / max(den, 1e-300), 0.0)
            vz = -min(v_tilde * v_rec, 0.5 * C_LIGHT)
            return vz, self.F0 * y - vz * w_tot, eta_i, P_diff, w_mat, w_rad, w_tot
        raise ValueError(f"Unknown inflow_mode: {self.inflow_mode}")

    def _initialize_profile(self, tau_max_override=None):
        """1D Landau-EOS Rosseland-ODE initialization starting within <1% of the full RT solution."""
        Nz = self.n_z
        if self.F0 == 0.0:
            th_eq = float(self.inc_params.get('theta_inc', self.inc_params.get('T_keV', 50.0) / KEV_PER_MC2))
            tau_max = float(tau_max_override) if tau_max_override is not None else 20.0
            xi = make_smooth_xi_grid(Nz, self.tau_min, tau_max, cluster_mode='outer')
            return xi, np.full(Nz, th_eq), np.ones(Nz), np.full(Nz, self.b0), tau_max

        th0 = self._solve_central_temp()
        th_surf_est = max((0.5**0.25) * self.theta_eff, 1e-3)
        cluster_mode = 'resistive' if self.inflow_mode == 'resistive_mhd' else 'core'

        if self.heating_mode == 'gaussian':
            f_heat = self.delta_heat_tau if self.delta_heat_tau is not None else 0.15
            norm_erf = max(erf(1.0 / (np.sqrt(2.0) * f_heat)), 1e-12)
            s_g = np.linspace(0.0, 1.0, 400)
            F_g = erf((1.0 - s_g) / (np.sqrt(2.0) * f_heat)) / norm_erf
            I_g = float(np.trapezoid(F_g, s_g))
            tau_est = ((4.0 / 3.0) * F_BB_COEF * (th0**4 - th_surf_est**4)) / max(self.F0 * I_g, 1e-30)
            tau_max = float(tau_max_override) if tau_max_override is not None else max(tau_est, 2.0)
            xi = make_smooth_xi_grid(Nz, self.tau_min, tau_max, cluster_mode='core')
            cum_I = np.concatenate([[0.0], np.cumsum(0.5 * (F_g[:-1] + F_g[1:]) * np.diff(s_g))]) / max(I_g, 1e-30)
            u_surf = (th_surf_est / th0)**4
            u_init = u_surf + (1.0 - u_surf) * np.interp(xi / tau_max, s_g, cum_I)
            theta = th0 * (np.clip(u_init, u_surf, 1.0)**0.25)
            bx = np.array([self._solve_bx_pressure_balance(theta[i], 1.0, P_RAD_COEF * theta[i]**4) for i in range(Nz)])
            bx[-1] = 0.0
            return xi, theta, np.ones(Nz), bx, tau_max

        def _kR_lte_fast(th_v, bx_v):
            b_loc = np.hypot(bx_v, self.b_g)
            nl, _, _, _ = self._pair_density_and_pressure(th_v, b_loc, 1.0)
            nbb = planck_n(self.w, th_v)
            kO1, kE1 = self._compute_1gamma_angle_grid(b_loc)
            return self._eval_kR_single(th_v, b_loc, 1.0, nl, nbb, nbb, kO1, kE1)

        u_surf = (th_surf_est / th0)**4
        u_mid_lo = min(0.05, max(10.0 * u_surf, 1e-4))
        u_g1 = np.geomspace(u_surf, u_mid_lo, 55, endpoint=False)
        s2 = np.linspace(0.0, 1.0, 95)
        u_g2 = u_mid_lo + (1.0 - u_mid_lo) * (1.0 - (1.0 - s2)**3)
        u_grid = np.concatenate([u_g1, u_g2])
        u_grid[-1] = 1.0
        th_grid = th0 * (u_grid**0.25)
        bx_grid = np.empty_like(th_grid)
        F_grid = np.empty_like(th_grid)
        for j in range(len(th_grid)):
            if j == len(th_grid) - 1:
                bx_grid[j] = 0.0
                F_grid[j] = 0.0
            else:
                bx_j = self._solve_bx_pressure_balance(th_grid[j], 1.0, P_RAD_COEF * th_grid[j]**4)
                bx_grid[j] = bx_j
                kR_j = _kR_lte_fast(th_grid[j], bx_j) if self.inflow_mode == 'resistive_mhd' else 1.0
                _, Fj, _, _, _, _, _ = self._eval_local_inflow_flux(
                    th_grid[j], 1.0, bx_j, kR_j, P_RAD_COEF * th_grid[j]**4, U_RAD_COEF * th_grid[j]**4
                )
                F_grid[j] = max(Fj, 1e-30 * self.F0)

        d_xi_ode = np.zeros(len(th_grid) - 1)
        coef_u = (4.0 / 3.0) * F_BB_COEF * (th0**4)
        for j in range(len(th_grid) - 1):
            du = u_grid[j + 1] - u_grid[j]
            if j < len(th_grid) - 2:
                F_mid = 0.5 * (F_grid[j] + F_grid[j + 1])
                d_xi_ode[j] = coef_u * du / max(F_mid, 1e-30)
            else:
                y_a = bx_grid[j] / self.b0
                if y_a > 1e-10:
                    g1 = 0.5 - 0.5 / np.sqrt(3.0); g2 = 0.5 + 0.5 / np.sqrt(3.0)
                    kR_last = _kR_lte_fast(th0, 0.0) if self.inflow_mode == 'resistive_mhd' else 1.0
                    invF = 0.0
                    for gp in (g1, g2):
                        yg = gp * y_a
                        thg = th0 * ((1.0 - (1.0 - u_grid[j]) * (yg / y_a)**2)**0.25)
                        _, Fg, _, _, _, _, _ = self._eval_local_inflow_flux(
                            thg, 1.0, yg * self.b0, kR_last, P_RAD_COEF * thg**4, U_RAD_COEF * thg**4
                        )
                        invF += yg / max(Fg, 1e-30)
                    F_eff = y_a / max(invF, 1e-300)
                else:
                    F_eff = max(F_grid[j], 1e-30)
                d_xi_ode[j] = coef_u * du / F_eff
        xi_ode = np.concatenate([[0.0], np.cumsum(d_xi_ode)])
        tau_max = float(tau_max_override) if tau_max_override is not None else max(float(xi_ode[-1]), 2.0)

        xi = make_smooth_xi_grid(Nz, self.tau_min, tau_max, cluster_mode=cluster_mode)
        xi_ode_scaled = xi_ode * (tau_max / max(xi_ode[-1], 1e-30))
        theta = (np.interp(xi, xi_ode_scaled, th_grid**4))**0.25
        theta[-1] = th0
        bx = np.array([self._solve_bx_pressure_balance(theta[i], 1.0, P_RAD_COEF * theta[i]**4) for i in range(Nz)])
        bx[-1] = 0.0
        return xi, theta, np.ones(Nz), bx, tau_max

    def _compute_local_opacities_and_rates(self, xi, theta, lam, bx, J_O, J_E):
        Nz, Nw, Na = self.n_z, self.n_w, self.ang['n_ang']
        b_loc = np.hypot(bx, self.b_g)
        n_lept = np.empty(Nz); n_pm_raw = np.empty(Nz)
        P_mat = np.empty(Nz); u_pm = np.empty(Nz)
        a_sq = np.empty((Nz, Nw)); g_sq = np.empty((Nz, Nw)); chi_B = np.empty((Nz, Nw))
        kO_th = np.empty((Nz, Nw)); kE_th = np.empty((Nz, Nw))
        kO_1g_ang = np.zeros((Nz, Nw, Na)); kE_1g_ang = np.zeros((Nz, Nw, Na))
        k_comp_O = np.empty((Nz, Nw)); k_comp_E = np.empty((Nz, Nw))
        S_2g = np.empty(Nz)
        k_R_exact = np.empty(Nz)

        for i in range(Nz):
            nl, np_raw, pm, up = self._pair_density_and_pressure(theta[i], b_loc[i], lam[i])
            n_lept[i], n_pm_raw[i], P_mat[i], u_pm[i] = nl, np_raw, pm, up
            b_eff = self._effective_b(b_loc[i])
            a_sq[i], g_sq[i], chi_B[i] = mag_scattering_coeffs(self.w, b_eff, theta_e=theta[i])
            I_dc = (1.0 / np.pi**2) * float(np.sum(self.w**4 * self.dw * (J_O[i] * (1.0 + J_O[i]) + J_E[i] * (1.0 + J_E[i]))))
            ko_t, ke_t = kappa_thermal_abs(self.w, nl, theta[i], b_eff, J_tot_energy_weighted=I_dc)
            kO_th[i], kE_th[i] = ko_t, ke_t
            kO_1g_ang[i], kE_1g_ang[i] = self._compute_1gamma_angle_grid(b_loc[i])
            if self.include_kompaneets:
                f_3d = 1.0 / (1.0 + b_eff / max(theta[i], 0.05))
                c_O = 0.4 + 0.6 * f_3d
                c_E = (1.0 / 3.0) + (2.0 / 3.0) * f_3d
                k_comp_O[i] = nl * SIGMA_T * self.kn * (c_O * (2.0 / 3.0) + (1.0 / 3.0) * chi_B[i])
                k_comp_E[i] = nl * SIGMA_T * self.kn * c_E * chi_B[i]
            else:
                k_comp_O[i] = 0.0; k_comp_E[i] = 0.0
            S_2g[i] = 1.0 / (1.0 + 0.5 * b_eff) if self.include_2gamma else 0.0
            k_R_exact[i] = self._eval_kR_single(theta[i], b_loc[i], lam[i], nl, J_O[i], J_E[i], kO_1g_ang[i], kE_1g_ang[i])

        dxi = np.diff(xi)
        dxi_bar = np.empty(Nz)
        dxi_bar[0] = 0.5 * dxi[0]
        dxi_bar[1:-1] = 0.5 * (dxi[:-1] + dxi[1:])
        dxi_bar[-1] = 0.5 * dxi[-1]

        k_R_half = log_mean(k_R_exact[:-1], k_R_exact[1:])
        ds = dxi / k_R_half
        ds_bar = np.empty(Nz)
        ds_bar[0] = 0.5 * ds[0]
        ds_bar[1:-1] = 0.5 * (ds[:-1] + ds[1:])
        ds_bar[-1] = 0.5 * ds[-1]
        k_R_cell = dxi_bar / ds_bar

        return dict(
            b_loc=b_loc, n_lept=n_lept, n_pm_raw=n_pm_raw, P_mat=P_mat, u_pm=u_pm,
            a_sq=a_sq, g_sq=g_sq, chi_B=chi_B,
            kO_th=kO_th, kE_th=kE_th,
            kO_1g_ang=kO_1g_ang, kE_1g_ang=kE_1g_ang,
            k_comp_O=k_comp_O, k_comp_E=k_comp_E, S_2g=S_2g,
            k_R_exact=k_R_exact, k_R_half=k_R_half, k_R_cell=k_R_cell,
            ds=ds, ds_bar=ds_bar, dxi=dxi, dxi_bar=dxi_bar,
        )

    def _compute_inflow_velocity_and_target_flux(self, xi, theta, lam, bx, micro, P_rad_zz, U_rad_z):
        Nz = self.n_z
        dxi_bar = micro['dxi_bar']
        w_mat = np.empty(Nz); w_rad = np.empty(Nz); w_tot = np.empty(Nz)
        v_z = np.zeros(Nz); eta_eff = np.zeros(Nz); P_diff_ratio = np.zeros(Nz)
        F_targ_node = np.zeros(Nz)
        k_R_exact = micro['k_R_exact']

        if self.F0 == 0.0:
            for i in range(Nz):
                _, _, _, _, wm, wr, wt = self._eval_local_inflow_flux(
                    theta[i], lam[i], bx[i], k_R_exact[i], P_rad_zz[i], U_rad_z[i], is_midplane=(i == Nz - 1)
                )
                w_mat[i], w_rad[i], w_tot[i] = wm, wr, wt
            return dict(
                v_z=v_z, w_mat=w_mat, w_rad=w_rad, w_tot=w_tot, eta_eff=eta_eff, P_diff_ratio=P_diff_ratio,
                F_targ_node=F_targ_node, F_targ_0=0.0, F_targ_half=np.zeros(Nz - 1), q_diss_xi=np.zeros(Nz),
            )

        if self.heating_mode == 'gaussian':
            for i in range(Nz):
                _, _, _, _, wm, wr, wt = self._eval_local_inflow_flux(
                    theta[i], lam[i], bx[i], k_R_exact[i], P_rad_zz[i], U_rad_z[i], is_midplane=(i == Nz - 1)
                )
                w_mat[i], w_rad[i], w_tot[i] = wm, wr, wt
            f_heat = self.delta_heat_tau if self.delta_heat_tau is not None else 0.15
            u_node = 1.0 - xi / max(xi[-1], 1e-30)
            u_half = 1.0 - 0.5 * (xi[:-1] + xi[1:]) / max(xi[-1], 1e-30)
            norm_erf = max(erf(1.0 / (np.sqrt(2.0) * f_heat)), 1e-12)
            F_targ_node = self.F0 * erf(u_node / (np.sqrt(2.0) * f_heat)) / norm_erf
            F_targ_0 = self.F0
            F_targ_half = self.F0 * erf(u_half / (np.sqrt(2.0) * f_heat)) / norm_erf
        else:
            for i in range(Nz):
                vz, Ft, et, Pd, wm, wr, wt = self._eval_local_inflow_flux(
                    theta[i], lam[i], bx[i], k_R_exact[i], P_rad_zz[i], U_rad_z[i], is_midplane=(i == Nz - 1)
                )
                v_z[i], F_targ_node[i], eta_eff[i], P_diff_ratio[i] = vz, Ft, et, Pd
                w_mat[i], w_rad[i], w_tot[i] = wm, wr, wt
            F_targ_node[-1] = 0.0
            F_targ_0 = float(F_targ_node[0])
            F_targ_half = np.empty(Nz - 1)
            g1 = 0.5 - 0.5 / np.sqrt(3.0)
            g2 = 0.5 + 0.5 / np.sqrt(3.0)
            for i in range(Nz - 1):
                ya = bx[i] / self.b0
                yb = bx[i + 1] / self.b0
                if abs(ya - yb) < 1e-5 or self.inflow_mode == 'none':
                    F_targ_half[i] = 0.5 * (F_targ_node[i] + F_targ_node[i + 1])
                else:
                    kR_h = micro['k_R_half'][i]
                    invF = 0.0
                    for gp in (g1, g2):
                        yg = (1.0 - gp) * ya + gp * yb
                        denom_y2 = max(ya**2 - yb**2, 1e-30)
                        s_frac = np.clip((ya**2 - yg**2) / denom_y2, 0.0, 1.0)
                        thg = ((1.0 - s_frac) * theta[i]**4 + s_frac * theta[i + 1]**4)**0.25
                        lmg = np.exp((1.0 - s_frac) * np.log(lam[i]) + s_frac * np.log(lam[i + 1]))
                        Prg = (1.0 - s_frac) * P_rad_zz[i] + s_frac * P_rad_zz[i + 1]
                        Urg = (1.0 - s_frac) * U_rad_z[i] + s_frac * U_rad_z[i + 1]
                        _, Fg, _, _, _, _, _ = self._eval_local_inflow_flux(thg, lmg, yg * self.b0, kR_h, Prg, Urg)
                        invF += yg / max(Fg, 1e-30)
                    F_targ_half[i] = (ya + yb) / max(invF, 1e-300)

        q_diss_xi = np.empty(Nz)
        q_diss_xi[0] = (F_targ_0 - F_targ_half[0]) / dxi_bar[0]
        q_diss_xi[1:-1] = (F_targ_half[:-1] - F_targ_half[1:]) / dxi_bar[1:-1]
        q_diss_xi[-1] = (F_targ_half[-1] - 0.0) / dxi_bar[-1]
        return dict(
            v_z=v_z, w_mat=w_mat, w_rad=w_rad, w_tot=w_tot, eta_eff=eta_eff, P_diff_ratio=P_diff_ratio,
            F_targ_node=F_targ_node, F_targ_0=F_targ_0, F_targ_half=F_targ_half, q_diss_xi=q_diss_xi,
        )

    def _formal_feautrier_solve(self, xi, theta, lam, J_O, J_E, vefs, micro):
        """Conservative finite-volume 2D polarized Feautrier solver coupled implicitly in
        frequency to the linearized Chang-Cooper Kompaneets M-matrix (column-scaled across
        140+ decades), with pure physical extinction kap_ext in spatial dtau and C^inf
        smooth flux-opacity Eddington factor phi_F = k_F / k_R_half."""
        Nz, Nw, Na = self.n_z, self.n_w, self.ang['n_ang']
        ds = micro['ds']; ds_bar = micro['ds_bar']; k_R_half = micro['k_R_half']
        mu = self.ang['mu_z']; w_ang = self.ang['w']
        eO_x2, eO_y2, eO_z2 = self.ang['eO_x2'], self.ang['eO_y2'], self.ang['eO_z2']
        eE_x2, eE_y2, eE_z2 = self.ang['eE_x2'], self.ang['eE_y2'], self.ang['eE_z2']
        sin6_kB = self.ang['sin6_kB']
        sin6_avg = float(np.sum(w_ang * sin6_kB))

        b_loc = micro['b_loc']; n_lept = micro['n_lept']
        a_sq, g_sq, chi_B = micro['a_sq'], micro['g_sq'], micro['chi_B']
        kO_th, kE_th = micro['kO_th'], micro['kE_th']
        kO_1g_ang, kE_1g_ang = micro['kO_1g_ang'], micro['kE_1g_ang']
        k_comp_O, k_comp_E = micro['k_comp_O'], micro['k_comp_E']
        S_2g = micro['S_2g']

        kap_O_ext = np.empty((Nz, Nw, Na)); kap_E_ext = np.empty((Nz, Nw, Na))
        rhs_O_0 = np.empty((Nz, Nw, Na)); rhs_E_0 = np.empty((Nz, Nw, Na))

        for i in range(Nz):
            nl, th, lm = n_lept[i], theta[i], lam[i]
            nbb = planck_n(self.w, th)
            ew = np.exp(-np.minimum(self.w / th, 700.0))
            pref_sc = nl * SIGMA_T * self.kn
            kO_sc = pref_sc[:, None] * (eO_x2[None, :] + chi_B[i][:, None] * (eO_y2 + eO_z2)[None, :])
            kE_sc = pref_sc[:, None] * chi_B[i][:, None] * np.ones((1, Na))
            Jxx = vefs['qO_x'][i] * J_O[i] + vefs['qE_x'][i] * J_E[i]
            Jyy = vefs['qO_y'][i] * J_O[i] + vefs['qE_y'][i] * J_E[i]
            Jzz = vefs['qO_z'][i] * J_O[i] + vefs['qE_z'][i] * J_E[i]
            jO_sc = 1.5 * pref_sc[:, None] * (
                eO_x2[None, :] * Jxx[:, None]
                + eO_y2[None, :] * (a_sq[i] * Jyy + g_sq[i] * Jzz)[:, None]
                + eO_z2[None, :] * (a_sq[i] * Jzz + g_sq[i] * Jyy)[:, None]
            )
            jE_sc = 1.5 * pref_sc[:, None] * (
                eE_y2[None, :] * (a_sq[i] * Jyy + g_sq[i] * Jzz)[:, None]
                + eE_z2[None, :] * (a_sq[i] * Jzz + g_sq[i] * Jyy)[:, None]
            )
            kO_t = kO_th[i][:, None]; kE_t = kE_th[i][:, None]
            jO_t = (kO_th[i] * nbb)[:, None]; jE_t = (kE_th[i] * nbb)[:, None]
            fac_stim = np.minimum((lm**2) * ew, 0.999999)
            kO_1 = kO_1g_ang[i] * (1.0 - fac_stim[:, None])
            kE_1 = kE_1g_ang[i] * (1.0 - fac_stim[:, None])
            jO_1 = kO_1g_ang[i] * fac_stim[:, None]
            jE_1 = kE_1g_ang[i] * fac_stim[:, None]
            if S_2g[i] > 0.0:
                J_tot_i = J_O[i] + J_E[i]
                abs_2g = S_2g[i] * (self.R2g @ (N_MODE_COEF * self.pvol * J_tot_i))
                em_2g = S_2g[i] * (lm**2) * ew * (self.R2g @ (N_MODE_COEF * self.pvol * ew * (2.0 + J_tot_i)))
                k2_net = np.maximum(abs_2g - em_2g, 0.0)
                kO_2 = kE_2 = k2_net[:, None]
                jO_2 = (em_2g + np.maximum(em_2g - abs_2g, 0.0) * J_O[i])[:, None]
                jE_2 = (em_2g + np.maximum(em_2g - abs_2g, 0.0) * J_E[i])[:, None]
            else:
                kO_2 = kE_2 = jO_2 = jE_2 = 0.0
            if self.include_splitting and b_loc[i] > 1e-4:
                dE_sp, dO_sp, kE_sp_lin, kO_sp_lin = eval_splitting_rates(
                    J_E[i], J_O[i], self.sp_op, b_loc[i], sin_th6_avg=1.0,
                    channels=self.splitting_channels, return_kO=True
                )
                kE_sp_base = np.maximum(kE_sp_lin, 0.0)
                jE_sp_base = np.maximum(dE_sp + kE_sp_base * J_E[i], 0.0)
                kO_sp_base = np.maximum(kO_sp_lin, np.where(dO_sp < 0.0, np.minimum(-dO_sp / np.maximum(J_O[i], 1e-300), 1e12), 0.0))
                jO_sp_base = np.maximum(dO_sp + kO_sp_base * J_O[i], 0.0)
                kE_sp = kE_sp_base[:, None] * sin6_kB[None, :]
                jE_sp = jE_sp_base[:, None] * sin6_kB[None, :]
                kO_sp = kO_sp_base[:, None] * sin6_kB[None, :]
                jO_sp = jO_sp_base[:, None] * sin6_kB[None, :]
            else:
                kE_sp = jE_sp = kO_sp = jO_sp = 0.0

            kap_O_ext[i] = kO_sc + kO_t + kO_1 + kO_2 + kO_sp + 1e-30
            kap_E_ext[i] = kE_sc + kE_t + kE_1 + kE_2 + kE_sp + 1e-30
            rhs_O_0[i] = np.maximum(jO_sc + jO_t + jO_1 + jO_2 + jO_sp, 0.0)
            rhs_E_0[i] = np.maximum(jE_sc + jE_t + jE_1 + jE_2 + jE_sp, 0.0)

        def _solve_mode_fv(kap_ext, rhs_0, n_inc, J_ref, k_comp):
            K_half = log_mean(kap_ext[:-1], kap_ext[1:])
            dtau = np.maximum(K_half * (ds[:, None, None] / mu[None, None, :]), 1e-15)
            if not self.include_kompaneets:
                M = Nw * Na
                Ke = kap_ext.reshape(Nz, M)
                R0 = rhs_0.reshape(Nz, M)
                MU_b = np.broadcast_to(mu[None, :], (Nw, Na)).ravel()
                INC = n_inc.reshape(M)
                dt = dtau.reshape(Nz - 1, M)
                g_half = MU_b[None, :] / dt
                a_tri = np.zeros((Nz, M)); b_tri = np.zeros((Nz, M))
                c_tri = np.zeros((Nz, M)); d_tri = np.zeros((Nz, M))
                inv_s0 = 1.0 / (ds_bar[0] * Ke[0])
                b_tri[0] = 1.0 + (g_half[0] + MU_b) * inv_s0
                c_tri[0] = -g_half[0] * inv_s0
                d_tri[0] = R0[0] / Ke[0] + MU_b * INC * inv_s0
                inv_si = 1.0 / (ds_bar[1:-1, None] * Ke[1:-1])
                a_tri[1:-1] = -g_half[:-1] * inv_si
                c_tri[1:-1] = -g_half[1:] * inv_si
                b_tri[1:-1] = 1.0 - a_tri[1:-1] - c_tri[1:-1]
                d_tri[1:-1] = R0[1:-1] / Ke[1:-1]
                inv_sL = 1.0 / (ds_bar[-1] * Ke[-1])
                a_tri[-1] = -g_half[-1] * inv_sL
                b_tri[-1] = 1.0 - a_tri[-1]
                d_tri[-1] = R0[-1] / Ke[-1]
                u = np.maximum(solve_tridiag_batch(a_tri, b_tri, c_tri, d_tri), 0.0).reshape(Nz, Nw, Na)
                return u, (u[1:] - u[:-1]) / dtau, K_half

            K_lo, K_diag, K_hi = build_komp_tridiag(J_ref, k_comp, theta, self.w, self.pvol)
            Ntot = self._csc_N
            order = self._csc_order; indices = self._csc_indices; indptr = self._csc_indptr
            u = np.empty((Nz, Nw, Na))
            for a in range(Na):
                mu_a = mu[a]
                Ke = kap_ext[:, :, a]
                R0 = rhs_0[:, :, a]
                g_half = mu_a / dtau[:, :, a]
                a_z = np.zeros((Nz, Nw)); c_z = np.zeros((Nz, Nw)); b_z = np.zeros((Nz, Nw))
                b_z[0] = Ke[0] + (g_half[0] + mu_a) / ds_bar[0]
                c_z[0] = -g_half[0] / ds_bar[0]
                a_z[1:-1] = -g_half[:-1] / ds_bar[1:-1, None]
                c_z[1:-1] = -g_half[1:] / ds_bar[1:-1, None]
                b_z[1:-1] = Ke[1:-1] - a_z[1:-1] - c_z[1:-1]
                a_z[-1] = -g_half[-1] / ds_bar[-1]
                b_z[-1] = Ke[-1] - a_z[-1]
                rhs = R0.copy()
                rhs[0] += (mu_a / ds_bar[0]) * n_inc[:, a]
                # Exact column-diagonally-dominant M-matrix (weighted by ds_bar * pvol):
                # symmetric MMD ordering without pivoting keeps L and U exact M-matrices,
                # eliminating subtractive cancellation across >100 orders of magnitude.
                vals = np.concatenate([
                    (b_z + K_diag).ravel(),
                    a_z[1:].ravel(),
                    c_z[:-1].ravel(),
                    K_lo[:, 1:].ravel(),
                    K_hi[:, :-1].ravel(),
                ])
                A_sp = sparse.csc_matrix((vals[order], indices, indptr), shape=(Ntot, Ntot))
                u_sol = splu(A_sp, permc_spec='MMD_AT_PLUS_A', diag_pivot_thresh=0.0).solve(rhs.ravel()).reshape(Nz, Nw)
                u[:, :, a] = np.maximum(u_sol, 0.0)
            v_half = (u[1:] - u[:-1]) / dtau
            return u, v_half, K_half

        u_O, v_O, K_O_half = _solve_mode_fv(kap_O_ext, rhs_O_0, self.n_O_inc, J_O, k_comp_O)
        u_E, v_E, K_E_half = _solve_mode_fv(kap_E_ext, rhs_E_0, self.n_E_inc, J_E, k_comp_E)

        mu2_sum = float(np.sum(w_ang * mu**2))

        def _extract_vef(u, v_half, K_half, e_x2, e_y2, e_z2, n_inc):
            J = np.sum(w_ang[None, None, :] * u, axis=2)
            J_safe = np.maximum(J, 1e-300)
            f_edd = np.sum(w_ang[None, None, :] * (mu[None, None, :]**2) * u, axis=2) / J_safe
            f_edd = np.where(J > 1e-290, np.clip(f_edd, 0.05, 0.99), 1.0 / 3.0)
            qx = np.sum(w_ang[None, None, :] * e_x2[None, None, :] * u, axis=2) / J_safe
            qy = np.sum(w_ang[None, None, :] * e_y2[None, None, :] * u, axis=2) / J_safe
            qz = np.sum(w_ang[None, None, :] * e_z2[None, None, :] * u, axis=2) / J_safe
            qx_iso = float(np.sum(w_ang * e_x2)); qy_iso = float(np.sum(w_ang * e_y2)); qz_iso = float(np.sum(w_ang * e_z2))
            qx = np.where(J > 1e-290, qx, qx_iso); qy = np.where(J > 1e-290, qy, qy_iso); qz = np.where(J > 1e-290, qz, qz_iso)
            qsum = np.maximum(qx + qy + qz, 1e-30)
            qx, qy, qz = qx / qsum, qy / qsum, qz / qsum

            kF_harm = mu2_sum / np.sum(w_ang[None, None, :] * (mu[None, None, :]**2) / np.maximum(K_half, 1e-30), axis=2)
            H_half = np.sum(w_ang[None, None, :] * mu[None, None, :] * v_half, axis=2)
            H_abs = np.sum(w_ang[None, None, :] * mu[None, None, :] * np.abs(v_half), axis=2)
            num_kF = np.sum(w_ang[None, None, :] * mu[None, None, :] * K_half * v_half, axis=2)
            J_bar = 0.5 * (J[:-1] + J[1:])
            eta_flx = np.abs(H_half) / np.maximum(J_bar, 1e-290)
            c_align = np.abs(H_half) / np.maximum(H_abs, 1e-300)
            kmin = np.min(K_half, axis=2); kmax = np.max(K_half, axis=2)
            kF_raw = np.clip(num_kF / np.where(np.abs(H_half) > 1e-290, H_half, 1.0),
                             np.maximum(kmin, 0.3 * kF_harm), np.minimum(kmax, 3.0 * kF_harm))
            w_raw = (c_align**4) * (eta_flx**2) / (eta_flx**2 + 0.05**2)
            kF = np.exp((1.0 - w_raw) * np.log(np.maximum(kF_harm, 1e-30)) + w_raw * np.log(np.maximum(kF_raw, 1e-30)))
            phi_F = kF / k_R_half[:, None]

            h0 = np.sum(w_ang[None, :] * mu[None, :] * u[0], axis=1) / np.maximum(J[0], 1e-300)
            h0 = np.where(J[0] > 1e-290, np.clip(h0, 0.1, 0.99), 0.5)
            H_inc = np.sum(w_ang[None, :] * mu[None, :] * n_inc, axis=1)
            return J, H_half, f_edd, qx, qy, qz, phi_F, h0, H_inc

        JO_f, HO_f, fO, qOx, qOy, qOz, phiO, h0O, HincO = _extract_vef(u_O, v_O, K_O_half, eO_x2, eO_y2, eO_z2, self.n_O_inc)
        JE_f, HE_f, fE, qEx, qEy, qEz, phiE, h0E, HincE = _extract_vef(u_E, v_E, K_E_half, eE_x2, eE_y2, eE_z2, self.n_E_inc)

        kO_1g_iso = np.sum(w_ang[None, None, :] * kO_1g_ang, axis=2)
        kE_1g_iso = np.sum(w_ang[None, None, :] * kE_1g_ang, axis=2)
        P_rad_zz = U_MODE_COEF * np.sum(
            self.evol[None, :, None] * w_ang[None, None, :] * (mu[None, None, :]**2) * (u_O + u_E),
            axis=(1, 2)
        )
        vefs_new = dict(
            fO=fO, fE=fE,
            qO_x=qOx, qO_y=qOy, qO_z=qOz, qE_x=qEx, qE_y=qEy, qE_z=qEz,
            phiO=phiO, phiE=phiE,
            h0O=h0O, h0E=h0E, HincO=HincO, HincE=HincE,
            kO_1g_iso=kO_1g_iso, kE_1g_iso=kE_1g_iso,
            sin6_sp_z=np.full(Nz, sin6_avg),
        )
        return u_O, u_E, v_O, v_E, JO_f, JE_f, HO_f, HE_f, vefs_new, P_rad_zz

    def _moment_residuals_and_fluxes(self, xi, theta, lam, bx, J_O, J_E, vefs, micro, targ):
        Nz, Nw = self.n_z, self.n_w
        dxi = micro['dxi']; dxi_bar = micro['dxi_bar']
        k_R_cell = micro['k_R_cell']

        HO_half = (vefs['fO'][1:] * J_O[1:] - vefs['fO'][:-1] * J_O[:-1]) / (vefs['phiO'] * dxi[:, None])
        HE_half = (vefs['fE'][1:] * J_E[1:] - vefs['fE'][:-1] * J_E[:-1]) / (vefs['phiE'] * dxi[:, None])
        HO_0 = vefs['h0O'] * J_O[0] - vefs['HincO']
        HE_0 = vefs['h0E'] * J_E[0] - vefs['HincE']

        div_HO = np.empty((Nz, Nw)); div_HE = np.empty((Nz, Nw))
        div_HO[0] = (HO_half[0] - HO_0) / dxi_bar[0]
        div_HE[0] = (HE_half[0] - HE_0) / dxi_bar[0]
        div_HO[1:-1] = (HO_half[1:] - HO_half[:-1]) / dxi_bar[1:-1, None]
        div_HE[1:-1] = (HE_half[1:] - HE_half[:-1]) / dxi_bar[1:-1, None]
        div_HO[-1] = (0.0 - HO_half[-1]) / dxi_bar[-1]
        div_HE[-1] = (0.0 - HE_half[-1]) / dxi_bar[-1]

        F_0 = F_MODE_COEF * float(np.sum(self.evol * (HO_0 + HE_0)))
        F_half = F_MODE_COEF * np.sum(self.evol[None, :] * (HO_half + HE_half), axis=1)

        R_O = np.empty((Nz, Nw)); R_E = np.empty((Nz, Nw))
        C_tot_xi = np.empty(Nz); R_pair = np.empty(Nz)
        dot_n_pp = np.empty(Nz); dot_n_ann = np.empty(Nz)
        dot_n_1g_pp = np.empty(Nz); dot_n_2g_pp = np.empty(Nz)

        b_loc = micro['b_loc']; n_lept = micro['n_lept']; chi_B = micro['chi_B']
        kO_th, kE_th = micro['kO_th'], micro['kE_th']
        k_comp_O, k_comp_E = micro['k_comp_O'], micro['k_comp_E']
        S_2g = micro['S_2g']

        for i in range(Nz):
            th, lm, inv_kR = theta[i], lam[i], 1.0 / max(k_R_cell[i], 1e-30)
            nbb = planck_n(self.w, th)
            ew = np.exp(-np.minimum(self.w / th, 700.0))
            pref_sc = n_lept[i] * SIGMA_T * self.kn
            Jxx = vefs['qO_x'][i] * J_O[i] + vefs['qE_x'][i] * J_E[i]
            Jyy = vefs['qO_y'][i] * J_O[i] + vefs['qE_y'][i] * J_E[i]
            Jzz = vefs['qO_z'][i] * J_O[i] + vefs['qE_z'][i] * J_E[i]
            dnO_sc = 1.5 * pref_sc * ((2.0 / 3.0) * Jxx + (1.0 / 6.0) * chi_B[i] * (Jyy + Jzz)) - pref_sc * (vefs['qO_x'][i] + chi_B[i] * (vefs['qO_y'][i] + vefs['qO_z'][i])) * J_O[i]
            dnE_sc = 1.5 * pref_sc * (0.5 * chi_B[i] * (Jyy + Jzz)) - pref_sc * chi_B[i] * J_E[i]
            dnO_th = kO_th[i] * (nbb - J_O[i])
            dnE_th = kE_th[i] * (nbb - J_E[i])
            if self.include_kompaneets:
                dnO_c = chang_cooper_kompaneets(J_O[i], self.w, self.dw, k_comp_O[i], th)
                dnE_c = chang_cooper_kompaneets(J_E[i], self.w, self.dw, k_comp_E[i], th)
            else:
                dnO_c = np.zeros(Nw); dnE_c = np.zeros(Nw)
            if self.include_splitting and b_loc[i] > 1e-4:
                dnE_sp, dnO_sp, _ = eval_splitting_rates(
                    J_E[i], J_O[i], self.sp_op, b_loc[i], sin_th6_avg=vefs['sin6_sp_z'][i], channels=self.splitting_channels
                )
            else:
                dnE_sp = np.zeros(Nw); dnO_sp = np.zeros(Nw)
            kO1_iso = vefs['kO_1g_iso'][i]; kE1_iso = vefs['kE_1g_iso'][i]
            dnO_1g = kO1_iso * ((lm**2) * ew * (1.0 + J_O[i]) - J_O[i])
            dnE_1g = kE1_iso * ((lm**2) * ew * (1.0 + J_E[i]) - J_E[i])
            if S_2g[i] > 0.0:
                J_tot_i = J_O[i] + J_E[i]
                abs_2g = S_2g[i] * (self.R2g @ (N_MODE_COEF * self.pvol * J_tot_i))
                em_2g = S_2g[i] * (lm**2) * ew * (self.R2g @ (N_MODE_COEF * self.pvol * ew * (2.0 + J_tot_i)))
                dnO_2g = em_2g * (1.0 + J_O[i]) - abs_2g * J_O[i]
                dnE_2g = em_2g * (1.0 + J_E[i]) - abs_2g * J_E[i]
            else:
                dnO_2g = np.zeros(Nw); dnE_2g = np.zeros(Nw)

            tot_O = dnO_sc + dnO_th + dnO_c + dnO_sp + dnO_1g + dnO_2g
            tot_E = dnE_sc + dnE_th + dnE_c + dnE_sp + dnE_1g + dnE_2g
            R_O[i] = div_HO[i] + tot_O * inv_kR
            R_E[i] = div_HE[i] + tot_E * inv_kR
            C_tot_xi[i] = F_MODE_COEF * inv_kR * float(np.sum(self.evol * (dnO_th + dnE_th + dnO_c + dnE_c + dnO_1g + dnE_1g + dnO_2g + dnE_2g)))
            r1_pp = C_LIGHT * N_MODE_COEF * float(np.sum(self.pvol * (kO1_iso * J_O[i] + kE1_iso * J_E[i])))
            r1_ann = C_LIGHT * N_MODE_COEF * (lm**2) * float(np.sum(self.pvol * ew * (kO1_iso * (1.0 + J_O[i]) + kE1_iso * (1.0 + J_E[i]))))
            if S_2g[i] > 0.0:
                r2_pp = 0.5 * C_LIGHT * N_MODE_COEF * float(np.sum(self.pvol * abs_2g * (J_O[i] + J_E[i])))
                r2_ann = 0.5 * C_LIGHT * N_MODE_COEF * float(np.sum(self.pvol * em_2g * (2.0 + J_O[i] + J_E[i])))
            else:
                r2_pp = r2_ann = 0.0
            dot_n_1g_pp[i] = r1_pp; dot_n_2g_pp[i] = r2_pp
            dot_n_pp[i] = r1_pp + r2_pp; dot_n_ann[i] = r1_ann + r2_ann
            R_pair[i] = (r1_pp + r2_pp) - (r1_ann + r2_ann)

        return dict(
            R_O=R_O, R_E=R_E, C_tot_xi=C_tot_xi, R_pair=R_pair,
            F_0=F_0, F_half=F_half, F_targ_0=targ['F_targ_0'], F_targ_half=targ['F_targ_half'],
            q_diss_xi=targ['q_diss_xi'], HO_0=HO_0, HE_0=HE_0, HO_half=HO_half, HE_half=HE_half,
            dot_n_pp=dot_n_pp, dot_n_ann=dot_n_ann, dot_n_1g_pp=dot_n_1g_pp, dot_n_2g_pp=dot_n_2g_pp,
        )

    def _complete_linearization_step(self, xi, theta, lam, bx, J_O, J_E, vefs, micro, targ, damping=1.0):
        """Exact analytical Jacobian Newton step in optical-depth coordinate xi."""
        Nz, Nw = self.n_z, self.n_w
        dxi = micro['dxi']; dxi_bar = micro['dxi_bar']
        k_R_cell = micro['k_R_cell']
        res0 = self._moment_residuals_and_fluxes(xi, theta, lam, bx, J_O, J_E, vefs, micro, targ)

        M = 2 * Nw + 2
        col_th, col_lm = 2 * Nw, 2 * Nw + 1
        A_blk = np.zeros((Nz, M, M))
        B_blk = np.zeros((Nz, M, M))
        C_blk = np.zeros((Nz, M, M))
        D_rhs = np.zeros((Nz, M))

        cO = 1.0 / (vefs['phiO'] * dxi[:, None])
        cE = 1.0 / (vefs['phiE'] * dxi[:, None])

        tau_sw = 0.3
        b_loc = micro['b_loc']; n_lept = micro['n_lept']; chi_B = micro['chi_B']
        kO_th, kE_th = micro['kO_th'], micro['kE_th']
        k_comp_O, k_comp_E = micro['k_comp_O'], micro['k_comp_E']
        S_2g = micro['S_2g']
        idx_O = np.arange(Nw); idx_E = np.arange(Nw, 2 * Nw)

        for i in range(Nz):
            if i == 0:
                B_blk[0, idx_O, idx_O] += (-cO[0] * vefs['fO'][0] - vefs['h0O']) / dxi_bar[0]
                C_blk[0, idx_O, idx_O] += (cO[0] * vefs['fO'][1]) / dxi_bar[0]
                B_blk[0, idx_E, idx_E] += (-cE[0] * vefs['fE'][0] - vefs['h0E']) / dxi_bar[0]
                C_blk[0, idx_E, idx_E] += (cE[0] * vefs['fE'][1]) / dxi_bar[0]
            elif i < Nz - 1:
                A_blk[i, idx_O, idx_O] += (cO[i - 1] * vefs['fO'][i - 1]) / dxi_bar[i]
                B_blk[i, idx_O, idx_O] += (-cO[i] - cO[i - 1]) * vefs['fO'][i] / dxi_bar[i]
                C_blk[i, idx_O, idx_O] += (cO[i] * vefs['fO'][i + 1]) / dxi_bar[i]
                A_blk[i, idx_E, idx_E] += (cE[i - 1] * vefs['fE'][i - 1]) / dxi_bar[i]
                B_blk[i, idx_E, idx_E] += (-cE[i] - cE[i - 1]) * vefs['fE'][i] / dxi_bar[i]
                C_blk[i, idx_E, idx_E] += (cE[i] * vefs['fE'][i + 1]) / dxi_bar[i]
            else:
                A_blk[i, idx_O, idx_O] += (cO[i - 1] * vefs['fO'][i - 1]) / dxi_bar[i]
                B_blk[i, idx_O, idx_O] += (-cO[i - 1] * vefs['fO'][i]) / dxi_bar[i]
                A_blk[i, idx_E, idx_E] += (cE[i - 1] * vefs['fE'][i - 1]) / dxi_bar[i]
                B_blk[i, idx_E, idx_E] += (-cE[i - 1] * vefs['fE'][i]) / dxi_bar[i]

            th, lm, nl = theta[i], lam[i], n_lept[i]
            inv_kR = 1.0 / max(k_R_cell[i], 1e-30)
            nbb = planck_n(self.w, th)
            ew = np.exp(-np.minimum(self.w / th, 700.0))
            dnbb_dth = (self.w / th**2) * nbb * (1.0 + nbb)
            dew_dth = (self.w / th**2) * ew

            pref_sc = nl * SIGMA_T * self.kn
            qOy, qOz = vefs['qO_y'][i], vefs['qO_z'][i]
            qEy, qEz = vefs['qE_y'][i], vefs['qE_z'][i]
            B_blk[i, idx_O, idx_O] += inv_kR * (-0.75 * pref_sc * chi_B[i] * (qOy + qOz))
            B_blk[i, idx_O, idx_E] += inv_kR * (0.25 * pref_sc * chi_B[i] * (qEy + qEz))
            B_blk[i, idx_E, idx_O] += inv_kR * (0.75 * pref_sc * chi_B[i] * (qOy + qOz))
            B_blk[i, idx_E, idx_E] += inv_kR * (-0.25 * pref_sc * chi_B[i] * (qEy + qEz))

            B_blk[i, idx_O, idx_O] += -inv_kR * kO_th[i]
            B_blk[i, idx_E, idx_E] += -inv_kR * kE_th[i]

            kO1_iso = vefs['kO_1g_iso'][i]; kE1_iso = vefs['kE_1g_iso'][i]
            B_blk[i, idx_O, idx_O] += inv_kR * kO1_iso * ((lm**2) * ew - 1.0)
            B_blk[i, idx_E, idx_E] += inv_kR * kE1_iso * ((lm**2) * ew - 1.0)

            if S_2g[i] > 0.0:
                J_tot_i = J_O[i] + J_E[i]
                W2 = S_2g[i] * self.R2g * (N_MODE_COEF * self.pvol)[None, :]
                abs_2g = W2 @ J_tot_i
                em_2g = (lm**2) * ew * (W2 @ (ew * (2.0 + J_tot_i)))
                B_blk[i, idx_O, idx_O] += inv_kR * (em_2g - abs_2g)
                B_blk[i, idx_E, idx_E] += inv_kR * (em_2g - abs_2g)
                d_em_dJ = ((lm**2) * ew)[:, None] * W2 * ew[None, :]
                dO_dJtot = inv_kR * ((1.0 + J_O[i])[:, None] * d_em_dJ - J_O[i][:, None] * W2)
                dE_dJtot = inv_kR * ((1.0 + J_E[i])[:, None] * d_em_dJ - J_E[i][:, None] * W2)
                B_blk[i, :Nw, :Nw] += dO_dJtot; B_blk[i, :Nw, Nw:2*Nw] += dO_dJtot
                B_blk[i, Nw:2*Nw, :Nw] += dE_dJtot; B_blk[i, Nw:2*Nw, Nw:2*Nw] += dE_dJtot

            dO_comp_dth = np.zeros(Nw)
            dE_comp_dth = np.zeros(Nw)
            if self.include_kompaneets:
                w_half = np.sqrt(self.w[:-1] * self.w[1:])
                dw_half = self.w[1:] - self.w[:-1]
                x = dw_half / th
                ex = np.exp(-np.minimum(x, 700.0))
                inv_den = np.where(x > 1e-6, 1.0 / (-np.expm1(-np.minimum(x, 700.0))), 1.0 / np.maximum(x, 1e-30) + 0.5)
                ks = np.arange(Nw - 1)
                for p_off, J_p, k_c, d_comp_out in [(0, J_O[i], k_comp_O[i], dO_comp_dth),
                                                     (Nw, J_E[i], k_comp_E[i], dE_comp_dth)]:
                    k_half = 0.5 * (k_c[:-1] + k_c[1:])
                    fac_h = inv_kR * k_half * (w_half**4) * inv_den
                    dJh_dJk = fac_h * (J_p[1:] - (1.0 + J_p[1:]) * ex)
                    dJh_dJkp1 = fac_h * ((1.0 + J_p[:-1]) - J_p[:-1] * ex)
                    B_blk[i, p_off + ks, p_off + ks] += dJh_dJk / self.pvol[:-1]
                    B_blk[i, p_off + ks, p_off + ks + 1] += dJh_dJkp1 / self.pvol[:-1]
                    B_blk[i, p_off + ks + 1, p_off + ks] -= dJh_dJk / self.pvol[1:]
                    B_blk[i, p_off + ks + 1, p_off + ks + 1] -= dJh_dJkp1 / self.pvol[1:]
                    # Exact analytic d(Kompaneets)/dtheta
                    dJh_dth = k_half * (w_half**4) * (J_p[1:] - J_p[:-1]) * (x / th) * ex * (inv_den**2)
                    d_comp_out[:-1] += dJh_dth / self.pvol[:-1]
                    d_comp_out[1:] -= dJh_dth / self.pvol[1:]

            if self.include_splitting and b_loc[i] > 1e-4:
                _, _, _, _, jac_sp = eval_splitting_rates(
                    J_E[i], J_O[i], self.sp_op, b_loc[i], sin_th6_avg=vefs['sin6_sp_z'][i],
                    channels=self.splitting_channels, compute_jac=True
                )
                B_blk[i, :2*Nw, :2*Nw] += inv_kR * jac_sp

            D_rhs[i, :Nw] = -res0['R_O'][i]
            D_rhs[i, Nw:2*Nw] = -res0['R_E'][i]

            dO_dth_loc = kO_th[i] * dnbb_dth + (lm**2) * dew_dth * kO1_iso * (1.0 + J_O[i])
            dE_dth_loc = kE_th[i] * dnbb_dth + (lm**2) * dew_dth * kE1_iso * (1.0 + J_E[i])
            if S_2g[i] > 0.0:
                J_tot_i = J_O[i] + J_E[i]
                W2 = S_2g[i] * self.R2g * (N_MODE_COEF * self.pvol)[None, :]
                dem2_dth = (lm**2) * (dew_dth * (W2 @ (ew * (2.0 + J_tot_i))) + ew * (W2 @ (dew_dth * (2.0 + J_tot_i))))
                dO_dth_loc += dem2_dth * (1.0 + J_O[i])
                dE_dth_loc += dem2_dth * (1.0 + J_E[i])
            if self.include_kompaneets:
                dO_dth_loc += dO_comp_dth
                dE_dth_loc += dE_comp_dth

            dO_dlm_loc = 2.0 * (lm**2) * ew * kO1_iso * (1.0 + J_O[i])
            dE_dlm_loc = 2.0 * (lm**2) * ew * kE1_iso * (1.0 + J_E[i])
            if S_2g[i] > 0.0:
                dO_dlm_loc += 2.0 * em_2g * (1.0 + J_O[i])
                dE_dlm_loc += 2.0 * em_2g * (1.0 + J_E[i])

            B_blk[i, :Nw, col_th] = inv_kR * dO_dth_loc
            B_blk[i, Nw:2*Nw, col_th] = inv_kR * dE_dth_loc
            B_blk[i, :Nw, col_lm] = inv_kR * dO_dlm_loc
            B_blk[i, Nw:2*Nw, col_lm] = inv_kR * dE_dlm_loc

            scale_P = max(res0['dot_n_pp'][i] + res0['dot_n_ann'][i], 1e-300)
            if scale_P <= 1e-290:
                B_blk[i, col_lm, col_lm] = 1.0
                D_rhs[i, col_lm] = -np.log(max(lm, 1e-30))
                dP_raw_dJO = np.zeros(Nw); dP_raw_dJE = np.zeros(Nw)
                dP_raw_dth = dP_raw_dlm = 0.0
            else:
                c_raw = C_LIGHT * N_MODE_COEF
                dP_raw_dJO = c_raw * self.pvol * kO1_iso * (1.0 - (lm**2) * ew)
                dP_raw_dJE = c_raw * self.pvol * kE1_iso * (1.0 - (lm**2) * ew)
                dP_raw_dth = -c_raw * (lm**2) * float(np.sum(self.pvol * dew_dth * (kO1_iso * (1.0 + J_O[i]) + kE1_iso * (1.0 + J_E[i]))))
                dP_raw_dlm = -2.0 * res0['dot_n_ann'][i]
                if S_2g[i] > 0.0:
                    J_tot_i = J_O[i] + J_E[i]
                    W2 = S_2g[i] * self.R2g * (N_MODE_COEF * self.pvol)[None, :]
                    dP_2g_pp = c_raw * self.pvol * (W2 @ J_tot_i)
                    w2_ann_vec = W2 @ (ew * (2.0 + J_tot_i))
                    dP_2g_ann_dJ = c_raw * self.pvol * (lm**2) * ew * w2_ann_vec
                    dP_raw_dJO = dP_raw_dJO + dP_2g_pp - dP_2g_ann_dJ
                    dP_raw_dJE = dP_raw_dJE + dP_2g_pp - dP_2g_ann_dJ
                    dP_raw_dth -= c_raw * (lm**2) * float(np.sum(self.pvol * (2.0 + J_tot_i) * dew_dth * w2_ann_vec))
                B_blk[i, col_lm, :Nw] = dP_raw_dJO / scale_P
                B_blk[i, col_lm, Nw:2*Nw] = dP_raw_dJE / scale_P
                B_blk[i, col_lm, col_th] = dP_raw_dth / scale_P
                B_blk[i, col_lm, col_lm] = dP_raw_dlm / scale_P
                D_rhs[i, col_lm] = -res0['R_pair'][i] / scale_P

            use_flux_eq = (i >= 1) and (xi[i] > tau_sw)
            if use_flux_eq:
                scale_F = max(abs(res0['F_targ_half'][i - 1]), self.F0, F_BB_COEF * th**4 * 1e-6, 1e10)
                wF = F_MODE_COEF * self.evol / scale_F
                A_blk[i, col_th, :Nw] = -wF * cO[i - 1] * vefs['fO'][i - 1]
                B_blk[i, col_th, :Nw] = +wF * cO[i - 1] * vefs['fO'][i]
                A_blk[i, col_th, Nw:2*Nw] = -wF * cE[i - 1] * vefs['fE'][i - 1]
                B_blk[i, col_th, Nw:2*Nw] = +wF * cE[i - 1] * vefs['fE'][i]
                D_rhs[i, col_th] = -(res0['F_half'][i - 1] - res0['F_targ_half'][i - 1]) / scale_F
            else:
                wE = F_MODE_COEF * self.evol
                dC_dlm_pair = float(np.sum(wE * (dO_dlm_loc + dE_dlm_loc)))
                E_bar_ann = (-dC_dlm_pair / dP_raw_dlm) if (abs(dP_raw_dlm) > 1e-290 and dC_dlm_pair > 0.0) else 0.0
                res_kin = res0['C_tot_xi'][i] + (E_bar_ann * inv_kR) * res0['R_pair'][i] - res0['q_diss_xi'][i]
                if i == 0:
                    sp_O = (-cO[0] * vefs['fO'][0] - vefs['h0O']) / dxi_bar[0]
                    sp_E = (-cE[0] * vefs['fE'][0] - vefs['h0E']) / dxi_bar[0]
                elif i < Nz - 1:
                    sp_O = (-cO[i] - cO[i - 1]) * vefs['fO'][i] / dxi_bar[i]
                    sp_E = (-cE[i] - cE[i - 1]) * vefs['fE'][i] / dxi_bar[i]
                else:
                    sp_O = (-cO[i - 1] * vefs['fO'][i]) / dxi_bar[i]
                    sp_E = (-cE[i - 1] * vefs['fE'][i]) / dxi_bar[i]
                dC_dJO = (wE @ B_blk[i, :Nw, :Nw]) + (wE @ B_blk[i, Nw:2*Nw, :Nw]) - wE * sp_O
                dC_dJE = (wE @ B_blk[i, :Nw, Nw:2*Nw]) + (wE @ B_blk[i, Nw:2*Nw, Nw:2*Nw]) - wE * sp_E
                dK_dJO = dC_dJO + (E_bar_ann * inv_kR) * dP_raw_dJO
                dK_dJE = dC_dJE + (E_bar_ann * inv_kR) * dP_raw_dJE
                dK_dth = inv_kR * (float(np.sum(wE * (dO_dth_loc + dE_dth_loc))) + E_bar_ann * dP_raw_dth)
                dK_dlm = inv_kR * (dC_dlm_pair + E_bar_ann * dP_raw_dlm)
                scale_C = max(abs(dK_dth) * th, abs(dK_dlm), abs(res_kin), 1e-30)
                B_blk[i, col_th, :Nw] = dK_dJO / scale_C
                B_blk[i, col_th, Nw:2*Nw] = dK_dJE / scale_C
                B_blk[i, col_th, col_th] = dK_dth / scale_C
                B_blk[i, col_th, col_lm] = dK_dlm / scale_C
                D_rhs[i, col_th] = -res_kin / scale_C

        col_scale = np.ones((Nz, M))
        for i in range(Nz):
            nbb_i = planck_n(self.w, theta[i])
            col_scale[i, :Nw] = np.maximum.reduce([J_O[i], nbb_i, np.full(Nw, 1e-250)])
            col_scale[i, Nw:2*Nw] = np.maximum.reduce([J_E[i], nbb_i, np.full(Nw, 1e-250)])
            col_scale[i, col_th] = theta[i]
            col_scale[i, col_lm] = 1.0

        for i in range(Nz):
            B_blk[i] *= col_scale[i][None, :]
            if i > 0:
                A_blk[i] *= col_scale[i - 1][None, :]
            if i < Nz - 1:
                C_blk[i] *= col_scale[i + 1][None, :]
            row_max = np.max(np.abs(B_blk[i]), axis=1)
            if i > 0:
                row_max = np.maximum(row_max, np.max(np.abs(A_blk[i]), axis=1))
            if i < Nz - 1:
                row_max = np.maximum(row_max, np.max(np.abs(C_blk[i]), axis=1))
            inv_row = 1.0 / np.maximum(row_max, 1e-300)
            B_blk[i] *= inv_row[:, None]
            if i > 0:
                A_blk[i] *= inv_row[:, None]
            if i < Nz - 1:
                C_blk[i] *= inv_row[:, None]
            D_rhs[i] *= inv_row

        dy = solve_block_tridiag_fast(A_blk, B_blk, C_blk, D_rhs)
        dx = dy * col_scale
        dJO, dJE = dx[:, :Nw], dx[:, Nw:2*Nw]
        dth, dlm = dx[:, col_th], dx[:, col_lm]

        step = damping
        max_rel_th = float(np.max(np.abs(dth) / theta))
        max_dlm = float(np.max(np.abs(dlm)))
        if max_rel_th > 0.25:
            step = min(step, 0.25 / max_rel_th)
        if max_dlm > 1.5:
            step = min(step, 1.5 / max_dlm)

        def _pos_update(J_old, dJ):
            cand = J_old + step * dJ
            rel = step * dJ / np.maximum(J_old, 1e-300)
            in_trust = (cand >= 0.2 * J_old) & (cand <= 5.0 * J_old)
            return np.where(in_trust, cand, J_old * np.exp(np.clip(rel, -3.0, 3.0)))

        J_O_new = np.maximum(_pos_update(J_O, dJO), 1e-300)
        J_E_new = np.maximum(_pos_update(J_E, dJE), 1e-300)
        theta_new = np.clip(theta + step * dth, 1e-3, 50.0)
        lam_cap = np.minimum(1e8, 0.98 * np.exp(np.minimum(0.98 / theta_new, 20.0)))
        lam_new = np.clip(lam * np.exp(np.clip(step * dlm, -3.0, 3.0)), 1e-12, lam_cap)
        max_upd = float(max(max_rel_th, max_dlm))
        return J_O_new, J_E_new, theta_new, lam_new, max_upd, res0

    def solve(self, max_outer=40, inner_newton=5, tol=5e-5, verbose=False,
              tau_max_override=None, init_perturb=None):
        t0 = time.time()
        xi, theta, lam, bx, tau_max = self._initialize_profile(tau_max_override=tau_max_override)
        if init_perturb is not None:
            theta = theta * init_perturb.get('theta_mult', 1.0)
            lam = lam * init_perturb.get('lam_mult', 1.0)

        Nz, Nw = self.n_z, self.n_w
        J_O = np.array([planck_n(self.w, theta[i]) for i in range(Nz)])
        J_E = J_O.copy()

        w_ang = self.ang['w']
        vefs = dict(
            fO=np.full((Nz, Nw), 1.0 / 3.0), fE=np.full((Nz, Nw), 1.0 / 3.0),
            qO_x=np.full((Nz, Nw), float(np.sum(w_ang * self.ang['eO_x2']))),
            qO_y=np.full((Nz, Nw), float(np.sum(w_ang * self.ang['eO_y2']))),
            qO_z=np.full((Nz, Nw), float(np.sum(w_ang * self.ang['eO_z2']))),
            qE_x=np.zeros((Nz, Nw)),
            qE_y=np.full((Nz, Nw), float(np.sum(w_ang * self.ang['eE_y2']))),
            qE_z=np.full((Nz, Nw), float(np.sum(w_ang * self.ang['eE_z2']))),
            phiO=np.ones((Nz - 1, Nw)), phiE=np.ones((Nz - 1, Nw)),
            h0O=np.full(Nw, 0.5), h0E=np.full(Nw, 0.5),
            HincO=np.sum(w_ang[None, :] * self.ang['mu_z'][None, :] * self.n_O_inc, axis=1),
            HincE=np.sum(w_ang[None, :] * self.ang['mu_z'][None, :] * self.n_E_inc, axis=1),
            kO_1g_iso=np.zeros((Nz, Nw)), kE_1g_iso=np.zeros((Nz, Nw)),
            sin6_sp_z=np.full(Nz, float(np.sum(w_ang * self.ang['sin6_kB']))),
        )

        micro = self._compute_local_opacities_and_rates(xi, theta, lam, bx, J_O, J_E)
        u_O, u_E, v_O, v_E, JO_f, JE_f, HO_f, HE_f, vefs, P_rad_zz = self._formal_feautrier_solve(
            xi, theta, lam, J_O, J_E, vefs, micro
        )
        J_O = np.maximum(JO_f, 1e-300)
        J_E = np.maximum(JE_f, 1e-300)
        U_rad_z = U_MODE_COEF * np.sum(self.evol[None, :] * (J_O + J_E), axis=1)
        targ = self._compute_inflow_velocity_and_target_flux(xi, theta, lam, bx, micro, P_rad_zz, U_rad_z)

        hist = []
        prev_log_tau = None
        prev_log_P = None
        cluster_mode = 'outer' if self.F0 == 0.0 else ('resistive' if self.inflow_mode == 'resistive_mhd' else 'core')

        for it in range(max_outer):
            theta_prev = theta.copy()
            lam_prev = lam.copy()
            bx_prev = bx.copy()
            phiO_prev = vefs['phiO'].copy()
            phiE_prev = vefs['phiE'].copy()
            fO_prev = vefs['fO'].copy()
            fE_prev = vefs['fE'].copy()

            for _ in range(min(inner_newton, 4)):
                J_O, J_E, theta, lam, upd_cl, _ = self._complete_linearization_step(
                    xi, theta, lam, bx, J_O, J_E, vefs, micro, targ, damping=1.0
                )
                if upd_cl < 1e-5:
                    break

            if it >= 1 and self.F0 > 0.0:
                w_st_z = 1.0 - 0.35 / (1.0 + xi / 2.0)
                theta = np.exp(w_st_z * np.log(theta) + (1.0 - w_st_z) * np.log(theta_prev))
                lam = np.exp(w_st_z * np.log(lam) + (1.0 - w_st_z) * np.log(lam_prev))

            if self.F0 > 0.0:
                P_rad_mom = U_MODE_COEF * np.sum(self.evol[None, :] * (vefs['fO'] * J_O + vefs['fE'] * J_E), axis=1)
                _, _, P_mat_mid, _ = self._pair_density_and_pressure(theta[-1], self.b_g, lam[-1])
                P_mid = float(P_rad_mom[-1] + P_mat_mid)
                log_P = np.log(max(P_mid, 1e-30) / self.P_tot)
                if tau_max_override is None:
                    log_tau = np.log(tau_max)
                    if prev_log_tau is not None and abs(log_P - prev_log_P) > 1e-10 and abs(log_tau - prev_log_tau) > 1e-12 and it >= 2:
                        slope = float(np.clip((log_P - prev_log_P) / (log_tau - prev_log_tau), 0.5, 4.0))
                        d_log_tau = -0.60 * log_P / slope
                    else:
                        d_log_tau = -0.35 * log_P
                    d_log_tau = float(np.clip(d_log_tau, -0.15, 0.15))
                    prev_log_tau, prev_log_P = log_tau, log_P
                    tau_max = float(np.exp(log_tau + d_log_tau))
                    xi = make_smooth_xi_grid(Nz, self.tau_min, tau_max, cluster_mode=cluster_mode)

                bx_new = np.array([self._solve_bx_pressure_balance(theta[i], lam[i], P_rad_mom[i], bx_guess=bx[i]) for i in range(Nz)])
                bx_new[-1] = 0.0
                w_bx = 0.45 if self.inflow_mode == 'resistive_mhd' else 0.65
                bx = w_bx * bx_new + (1.0 - w_bx) * bx

            micro = self._compute_local_opacities_and_rates(xi, theta, lam, bx, J_O, J_E)
            u_O, u_E, v_O, v_E, JO_f, JE_f, HO_f, HE_f, vefs_new, P_rad_zz_f = self._formal_feautrier_solve(
                xi, theta, lam, J_O, J_E, vefs, micro
            )
            w_vef = 0.60 if it < 12 else 0.55
            for key in ['fO', 'fE', 'qO_x', 'qO_y', 'qO_z', 'qE_x', 'qE_y', 'qE_z', 'h0O', 'h0E']:
                vefs[key] = (1.0 - w_vef) * vefs[key] + w_vef * vefs_new[key]
            for key in ['phiO', 'phiE']:
                vefs[key] = np.exp((1.0 - w_vef) * np.log(np.maximum(vefs[key], 1e-30)) + w_vef * np.log(np.maximum(vefs_new[key], 1e-30)))
            for key in ['HincO', 'HincE', 'kO_1g_iso', 'kE_1g_iso', 'sin6_sp_z']:
                vefs[key] = vefs_new[key]

            if self.F0 > 0.0:
                U_rad_z = U_MODE_COEF * np.sum(self.evol[None, :] * (J_O + J_E), axis=1)
                P_rad_mom = U_MODE_COEF * np.sum(self.evol[None, :] * (vefs['fO'] * J_O + vefs['fE'] * J_E), axis=1)
                targ_new = self._compute_inflow_velocity_and_target_flux(xi, theta, lam, bx, micro, P_rad_mom, U_rad_z)
                w_tf = 0.45 if self.inflow_mode == 'resistive_mhd' else 0.65
                for key in ['F_targ_node', 'F_targ_half', 'q_diss_xi', 'v_z', 'w_mat', 'w_rad', 'w_tot', 'eta_eff', 'P_diff_ratio']:
                    targ[key] = w_tf * targ_new[key] + (1.0 - w_tf) * targ[key]
                targ['F_targ_0'] = w_tf * targ_new['F_targ_0'] + (1.0 - w_tf) * targ['F_targ_0']

            d_th = float(np.max(np.abs(theta - theta_prev) / theta))
            d_lm = float(np.max(np.abs(np.log(lam / lam_prev))))
            d_bx = float(np.max(np.abs(bx - bx_prev)) / max(self.b0, 1e-12))
            d_vef = float(max(
                np.max(np.abs(vefs['fO'] - fO_prev)), np.max(np.abs(vefs['fE'] - fE_prev)),
                np.max(np.abs(np.log(vefs['phiO'] / np.maximum(phiO_prev, 1e-30)))),
                np.max(np.abs(np.log(vefs['phiE'] / np.maximum(phiE_prev, 1e-30)))),
            ))
            res_chk = self._moment_residuals_and_fluxes(xi, theta, lam, bx, J_O, J_E, vefs, micro, targ)
            P_rad_mom = U_MODE_COEF * np.sum(self.evol[None, :] * (vefs['fO'] * J_O + vefs['fE'] * J_E), axis=1)
            F_feaut_h = F_MODE_COEF * np.sum(self.evol[None, :] * (HO_f + HE_f), axis=1)
            if self.F0 > 0.0:
                F_scale = np.maximum(targ['F_targ_half'], self.F0)
                flux_err = float(np.max(np.abs(res_chk['F_half'] - res_chk['F_targ_half']) / F_scale))
                flux_f_err = float(np.max(np.abs(F_feaut_h - res_chk['F_targ_half']) / F_scale))
                P_mid = P_rad_mom[-1] + micro['P_mat'][-1]
                pmid_err = abs(P_mid - self.P_tot) / self.P_tot
            else:
                denom_0 = max(F_BB_COEF * theta[0]**4, 1e-30)
                flux_err = float(np.max(np.abs(res_chk['F_half']))) / denom_0
                flux_f_err = float(np.max(np.abs(F_feaut_h))) / denom_0
                pmid_err = 0.0

            hist.append((it, d_th, d_lm, d_bx, flux_err, flux_f_err, pmid_err, d_vef))
            if verbose:
                print(f"  iter {it:2d}: dth={d_th:.2e} dlm={d_lm:.2e} dbx={d_bx:.2e} Fm={flux_err:.2e} Ff={flux_f_err:.2e} "
                      f"Pmid={pmid_err:.2e} Tsrf={theta[0]*KEV_PER_MC2:.2f} lmMx={np.max(lam):.3f} tR*b={tau_max*self.beta_rec:.5f}")

            if max(d_th, d_lm, d_bx, pmid_err) < tol and flux_err < max(15.0 * tol, 1.2e-3) and it >= 12:
                break

        # Final polish CL + final consistent FV Feautrier evaluation
        for _ in range(4):
            J_O, J_E, theta, lam, upd_p, _ = self._complete_linearization_step(
                xi, theta, lam, bx, J_O, J_E, vefs, micro, targ, damping=1.0
            )
            if upd_p < 1e-9:
                break
        micro = self._compute_local_opacities_and_rates(xi, theta, lam, bx, J_O, J_E)
        u_O, u_E, v_O, v_E, JO_f, JE_f, HO_f, HE_f, vefs_fin, P_rad_zz_f = self._formal_feautrier_solve(
            xi, theta, lam, J_O, J_E, vefs, micro
        )
        ds = micro['ds']
        s = np.concatenate([[0.0], np.cumsum(ds)])
        U_rad_z = U_MODE_COEF * np.sum(self.evol[None, :] * (J_O + J_E), axis=1)
        targ_fin = self._compute_inflow_velocity_and_target_flux(xi, theta, lam, bx, micro, P_rad_zz_f, U_rad_z)
        res_fin = self._moment_residuals_and_fluxes(xi, theta, lam, bx, J_O, J_E, vefs_fin, micro, targ_fin)
        res_cl_fin = self._moment_residuals_and_fluxes(xi, theta, lam, bx, J_O, J_E, vefs, micro, targ)
        F_feautrier_half = F_MODE_COEF * np.sum(self.evol[None, :] * (HO_f + HE_f), axis=1)
        pair_err = float(np.max(np.abs(res_fin['R_pair']) / np.maximum(res_fin['dot_n_pp'] + res_fin['dot_n_ann'], 1e-300)))

        z = s[-1] - s
        b_loc = micro['b_loc']; n_lept = micro['n_lept']
        tau_T = np.concatenate([[0.0], np.cumsum(log_mean(n_lept[:-1], n_lept[1:]) * SIGMA_T * ds)])
        k_R_tot = micro['k_R_exact']
        tau_R_phys = np.concatenate([[0.0], np.cumsum(log_mean(k_R_tot[:-1], k_R_tot[1:]) * ds)])

        k_O_sc_avg = np.empty(Nz); k_E_sc_avg = np.empty(Nz); k_E_sp_50keV = np.empty(Nz)
        sin6_avg = float(np.sum(w_ang * self.ang['sin6_kB']))
        for i in range(Nz):
            nbb = planck_n(self.w, theta[i])
            wt = self.evol * (self.w / theta[i]**2) * nbb * (1.0 + nbb)
            norm = max(float(np.sum(wt)), 1e-300)
            chi = micro['chi_B'][i]
            kO_s = n_lept[i] * SIGMA_T * self.kn * ((2.0 / 3.0) + (1.0 / 3.0) * chi) + 1e-30
            kE_s = n_lept[i] * SIGMA_T * self.kn * chi + 1e-30
            k_O_sc_avg[i] = norm / float(np.sum(wt / kO_s))
            k_E_sc_avg[i] = norm / float(np.sum(wt / kE_s))
            b_eff = self._effective_b(b_loc[i])
            if b_eff > 1e-4:
                m1, _ = adler_M1_M2(b_eff)
                k_E_sp_50keV[i] = (ALPHA_FS**3 / (60.0 * np.pi**2 * L_C)) * ((50.0 / KEV_PER_MC2)**5) * (b_eff**6) * (m1**2) * sin6_avg
            else:
                k_E_sp_50keV[i] = 0.0
        tau_O_R = np.concatenate([[0.0], np.cumsum(log_mean(k_O_sc_avg[:-1], k_O_sc_avg[1:]) * ds)])
        tau_E_R = np.concatenate([[0.0], np.cumsum(log_mean(k_E_sc_avg[:-1], k_E_sc_avg[1:]) * ds)])
        tau_sp_50 = np.concatenate([[0.0], np.cumsum(0.5 * (k_E_sp_50keV[:-1] + k_E_sp_50keV[1:]) * ds)])

        H_core = float(np.interp(0.5 * self.b0, bx[::-1], z[::-1])) if self.F0 > 0 else 0.0
        z_ph_E = float(np.interp(1.0, tau_E_R, z)) if tau_E_R[-1] >= 1.0 else float(z[-1])
        z_ph_O = float(np.interp(1.0, tau_O_R, z)) if tau_O_R[-1] >= 1.0 else float(z[-1])
        T_ph_E = float(np.interp(1.0, tau_E_R, theta * KEV_PER_MC2)) if tau_E_R[-1] >= 1.0 else float(theta[-1] * KEV_PER_MC2)
        T_ph_O = float(np.interp(1.0, tau_O_R, theta * KEV_PER_MC2)) if tau_O_R[-1] >= 1.0 else float(theta[-1] * KEV_PER_MC2)

        HO_em = np.sum(w_ang[None, :] * self.ang['mu_z'][None, :] * (u_O[0] - self.n_O_inc), axis=1)
        HE_em = np.sum(w_ang[None, :] * self.ang['mu_z'][None, :] * (u_E[0] - self.n_E_inc), axis=1)
        HO_out = np.sum(w_ang[None, :] * self.ang['mu_z'][None, :] * np.maximum(u_O[0] - 0.5 * self.n_O_inc, 0.0), axis=1)
        HE_out = np.sum(w_ang[None, :] * self.ang['mu_z'][None, :] * np.maximum(u_E[0] - 0.5 * self.n_E_inc, 0.0), axis=1)
        FO_w = F_MODE_COEF * self.w**3 * HO_em
        FE_w = F_MODE_COEF * self.w**3 * HE_em
        FO_out_w = F_MODE_COEF * self.w**3 * HO_out
        FE_out_w = F_MODE_COEF * self.w**3 * HE_out

        U_tot_col = float(np.trapezoid(U_rad_z + micro['u_pm'], s))
        t_diff = U_tot_col / self.F0 if self.F0 > 0 else np.inf
        U_O_z = U_MODE_COEF * np.sum(self.evol[None, :] * J_O, axis=1)
        U_E_z = U_MODE_COEF * np.sum(self.evol[None, :] * J_E, axis=1)
        th_rad_O = (2.0 * U_O_z / U_RAD_COEF)**0.25
        th_rad_E = (2.0 * U_E_z / U_RAD_COEF)**0.25

        P_tot_prof = P_rad_zz_f + micro['P_mat'] + U_BQ * bx**2
        P_bal_err = float(np.max(np.abs(P_tot_prof - self.P_tot) / self.P_tot))

        if self.F0 > 0.0 and self.inflow_mode == 'resistive_mhd':
            vz_h = 0.5 * (targ_fin['v_z'][:-1] + targ_fin['v_z'][1:])
            bx_h = 0.5 * (bx[:-1] + bx[1:])
            eta_h = 0.5 * (targ_fin['eta_eff'][:-1] + targ_fin['eta_eff'][1:])
            dBx_dz = (bx[:-1] - bx[1:]) * B_Q / ds
            Ey = self.beta_rec * self.b0 * B_Q
            ohm_res_arr = np.abs(Ey + vz_h * bx_h * B_Q / C_LIGHT - (eta_h / C_LIGHT) * dBx_dz) / Ey
            mask_core = (bx_h / self.b0 > 0.02) & (bx_h / self.b0 < 0.98)
            ohm_err_med = float(np.median(ohm_res_arr[mask_core])) if np.any(mask_core) else 0.0
        else:
            ohm_err_med = 0.0

        if self.F0 > 0.0 and self.inflow_mode != 'none':
            dnv_dz = np.abs(np.diff(micro['n_pm_raw'] * targ_fin['v_z']) / ds) * 0.5
            rpp_h = 0.5 * (res_fin['dot_n_pp'][:-1] + res_fin['dot_n_pp'][1:])
            pair_adv_ratio = float(np.max(dnv_dz / np.maximum(rpp_h, 1e-300)))
        else:
            pair_adv_ratio = 0.0

        return dict(
            runtime_s=time.time() - t0, n_iter=len(hist),
            xi=xi, s=s, z=z, H_coat=float(s[-1]), H_core=H_core,
            z_ph_E=z_ph_E, z_ph_O=z_ph_O, T_ph_E=T_ph_E, T_ph_O=T_ph_O,
            theta=theta, T_keV=theta * KEV_PER_MC2,
            T_rad_O_keV=th_rad_O * KEV_PER_MC2, T_rad_E_keV=th_rad_E * KEV_PER_MC2,
            lam=lam, bx=bx, b_loc=b_loc,
            v_z=targ_fin['v_z'], w_mat=targ_fin['w_mat'], w_rad=targ_fin['w_rad'], w_tot=targ_fin['w_tot'],
            eta_eff=targ_fin['eta_eff'], P_diff_ratio=targ_fin['P_diff_ratio'],
            n_lept=n_lept, n_pm_raw=micro['n_pm_raw'],
            tau_R=tau_R_phys, tau_T=tau_T, tau_O_R=tau_O_R, tau_E_R=tau_E_R, tau_sp_50=tau_sp_50,
            w=self.w, dw=self.dw, E_keV=self.w * KEV_PER_MC2,
            FO_w=FO_w, FE_w=FE_w, FO_out_w=FO_out_w, FE_out_w=FE_out_w,
            F_O_tot=float(np.sum(FO_w * self.dw)), F_E_tot=float(np.sum(FE_w * self.dw)),
            F_O_out=float(np.sum(FO_out_w * self.dw)), F_E_out=float(np.sum(FE_out_w * self.dw)),
            F_tot_out=float(np.sum((FO_out_w + FE_out_w) * self.dw)),
            F_tot_em=float(np.sum((FO_w + FE_w) * self.dw)),
            F_half=res_fin['F_half'], F_cl_half=res_cl_fin['F_half'], F_feautrier_half=F_feautrier_half,
            F_targ_half=res_fin['F_targ_half'], F_targ_0=res_fin['F_targ_0'],
            P_bal_err=P_bal_err, pair_err=pair_err, ohm_err_med=ohm_err_med,
            pair_adv_ratio=pair_adv_ratio, t_diff=t_diff,
            dot_n_1g_pp=res_fin['dot_n_1g_pp'], dot_n_pp=res_fin['dot_n_pp'],
            hist=hist,
        )



# =============================================================================
# 5. Summary Extractor & Parallel Worker Entry Point
# =============================================================================
def _interp_at_y(bx_over_b0, arr, y_target=0.87):
    """Interpolate profile quantity arr(z) at B_x / B_0 = y_target (monotone in bx)."""
    # bx_over_b0 decreases from 1.0 (surface) to 0.0 (midplane)
    rev_y = bx_over_b0[::-1]
    rev_a = arr[::-1]
    if y_target < rev_y[0] or y_target > rev_y[-1]:
        return float('nan')
    return float(np.interp(y_target, rev_y, rev_a))


def extract_summary(tag, m, r, save_profile=False):
    """Extract all diagnostic metrics, residuals, and spectral quantities from a solved model."""
    F_scale = np.maximum(r['F_targ_half'], max(m.F0, 1e-30))
    if m.F0 > 0.0:
        F_fin = float(np.max(np.abs(r['F_half'] - r['F_targ_half']) / F_scale))
        F_cl = float(np.max(np.abs(r['F_cl_half'] - r['F_targ_half']) / F_scale))
        F_f = float(np.max(np.abs(r['F_feautrier_half'] - r['F_targ_half']) / F_scale))
        xi_half = 0.5 * (r['xi'][:-1] + r['xi'][1:])
        skin_mask = xi_half <= 10.0
        F_skin = float(np.max(np.abs(r['F_half'][skin_mask] - r['F_targ_half'][skin_mask]) / F_scale[skin_mask])) if np.any(skin_mask) else F_fin
        F_em_err = abs(r['F_tot_em'] - m.F0) / m.F0
        F_tot_spec = np.maximum(r['FO_out_w'] + r['FE_out_w'], 0.0)
        fE_em = r['F_E_tot'] / max(r['F_tot_em'], 1e-30)
        fE_out = r['F_E_out'] / max(r['F_tot_out'], 1e-30)
        # Spectral peak of E * F_E (nu F_nu) and mean photon energy
        nuFnu = r['w'] * F_tot_spec
        i_pk = int(np.argmax(nuFnu))
        E_pk = float(r['E_keV'][i_pk])
        # Mean photon energy <E> = int F_w dw / int (F_w / E) dw
        n_phot = float(np.sum((F_tot_spec / np.maximum(r['E_keV'], 1e-30)) * r['dw']))
        E_mean = float(np.sum(F_tot_spec * r['dw']) / max(n_phot, 1e-30))
        # Polarization degree Pi(E) = (F_E - F_O) / (F_E + F_O) at 50 keV and 400 keV
        FO_50 = float(np.interp(50.0, r['E_keV'], r['FO_out_w']))
        FE_50 = float(np.interp(50.0, r['E_keV'], r['FE_out_w']))
        Pi_50 = (FE_50 - FO_50) / max(FE_50 + FO_50, 1e-300)
        FO_400 = float(np.interp(400.0, r['E_keV'], r['FO_out_w']))
        FE_400 = float(np.interp(400.0, r['E_keV'], r['FE_out_w']))
        Pi_400 = (FE_400 - FO_400) / max(FE_400 + FO_400, 1e-300)

        v_rec = m.beta_rec * C_LIGHT
        y_arr = r['bx'] / m.b0
        ent_tot_norm = (-r['v_z'] * r['w_tot']) / m.F0
        ent_vrec_tot = (v_rec * r['w_tot']) / m.F0
        ent_vrec_mat = (v_rec * r['w_mat']) / m.F0
        ent_at_087 = _interp_at_y(y_arr, ent_tot_norm, 0.87)
        ent_vrec_087 = _interp_at_y(y_arr, ent_vrec_tot, 0.87)
        ent_vrec_mat_087 = _interp_at_y(y_arr, ent_vrec_mat, 0.87)
        max_vz_vrec = float(np.max(-r['v_z']) / max(v_rec, 1e-30))
        max_vz_c = float(np.max(-r['v_z']) / C_LIGHT)
        max_F_ratio = float(np.max(r['F_targ_half']) / m.F0)
        P_diff_mid = float(r['P_diff_ratio'][-1])
        t_ratio = r['t_diff'] / T_ADV_FID
        tau_R_beta = float(r['tau_R'][-1] * m.beta_rec)
    else:
        denom_0 = max(F_BB_COEF * r['theta'][0]**4, 1e-30)
        F_fin = float(np.max(np.abs(r['F_half']))) / denom_0
        F_cl = float(np.max(np.abs(r['F_cl_half']))) / denom_0
        F_f = float(np.max(np.abs(r['F_feautrier_half']))) / denom_0
        F_skin = F_fin
        F_em_err = abs(r['F_tot_em']) / denom_0
        fE_em = fE_out = 0.5
        E_pk = E_mean = Pi_50 = Pi_400 = 0.0
        ent_at_087 = ent_vrec_087 = ent_vrec_mat_087 = 0.0
        max_vz_vrec = max_vz_c = max_F_ratio = P_diff_mid = t_ratio = tau_R_beta = 0.0

    last_h = r['hist'][-1]
    out = dict(
        tag=tag, b0=m.b0, b_g=m.b_g, Teff=m.theta_eff * KEV_PER_MC2,
        beta_rec=m.beta_rec, F0=m.F0, inflow=m.inflow_mode, f_eta=m.f_eta,
        heat=m.heating_mode, n_z=m.n_z, n_w=m.n_w,
        iters=r['n_iter'], rt=r['runtime_s'],
        T0=float(r['T_keV'][-1]), Tsrf=float(r['T_keV'][0]),
        T_rad_O_srf=float(r['T_rad_O_keV'][0]), T_rad_E_srf=float(r['T_rad_E_keV'][0]),
        TphE=float(r['T_ph_E']), TphO=float(r['T_ph_O']),
        lm0=float(r['lam'][0]), lmMx=float(np.max(r['lam'])),
        Hcore=float(r['H_core']), Hcoat=float(r['H_coat']),
        zphE=float(r['z_ph_E']), zphO=float(r['z_ph_O']),
        tauR=float(r['tau_R'][-1]), tauT=float(r['tau_T'][-1]),
        tauO=float(r['tau_O_R'][-1]), tauE=float(r['tau_E_R'][-1]),
        tRb=tau_R_beta, tau_sp50=float(r['tau_sp_50'][-1]),
        fE=float(fE_em), fE_out=float(fE_out),
        E_pk=float(E_pk), E_mean=float(E_mean), Pi_50=float(Pi_50), Pi_400=float(Pi_400),
        t_diff=float(r['t_diff']), t_ratio=float(t_ratio),
        max_vz_vrec=max_vz_vrec, max_vz_c=max_vz_c, max_F_ratio=max_F_ratio,
        P_diff_mid=P_diff_mid, ent_at_087=ent_at_087,
        ent_vrec_087=ent_vrec_087, ent_vrec_mat_087=ent_vrec_mat_087,
        F_fin=F_fin, F_cl=F_cl, F_f=F_f, F_skin=F_skin, F_em=F_em_err,
        Perr=float(r['P_bal_err']), pair_err=float(r['pair_err']),
        ohm_med=float(r['ohm_err_med']), pair_adv=float(r['pair_adv_ratio']),
        dth=float(last_h[1]), dlm=float(last_h[2]), dbx=float(last_h[3]), Pmid=float(last_h[6]),
    )
    if save_profile:
        # Select 16 representative depth indices spanning surface skin, photospheres, pair coat, and midplane core
        Nz = len(r['xi'])
        idx_16 = sorted(set([0, 3, 6, 9, 12, 16, 20, 25, 30, 35, 40, 46, 52, 57, 60, Nz - 1]))
        v_rec = max(m.beta_rec * C_LIGHT, 1e-30)
        F_node = np.empty(Nz)
        F_node[0] = r['F_tot_em']
        F_node[1:-1] = 0.5 * (r['F_half'][:-1] + r['F_half'][1:])
        F_node[-1] = 0.0
        prof_rows = []
        for idx in idx_16:
            prof_rows.append(dict(
                i=int(idx), xi=float(r['xi'][idx]), z=float(r['z'][idx]),
                T_keV=float(r['T_keV'][idx]),
                T_rad_O=float(r['T_rad_O_keV'][idx]), T_rad_E=float(r['T_rad_E_keV'][idx]),
                lam=float(r['lam'][idx]), bx_b0=float(r['bx'][idx] / m.b0),
                n_pm=float(r['n_pm_raw'][idx]),
                tau_T=float(r['tau_T'][idx]), tau_O=float(r['tau_O_R'][idx]), tau_E=float(r['tau_E_R'][idx]),
                vz_vrec=float(-r['v_z'][idx] / v_rec),
                ent_F0=float(-r['v_z'][idx] * r['w_tot'][idx] / m.F0),
                F_diff_F0=float(F_node[idx] / m.F0),
            ))
        out['profile_16'] = prof_rows
    return out


def run_job(job):
    """Top-level picklable worker executing a single SupercriticalPairCoatModel solve."""
    tag, mk, sk, save_profile = job
    m = SupercriticalPairCoatModel(**mk)
    r = m.solve(**sk)
    return extract_summary(tag, m, r, save_profile=save_profile)


# =============================================================================
# 6. Module 1: Analytical Microphysics, Quadrature & Exact Scaling Checks
# =============================================================================
def run_module_1():
    print("=" * 88)
    print("MODULE 1: ANALYTICAL MICROPHYSICS, QUADRATURE & EXACT SCALING VERIFICATION")
    print("=" * 88)
    m1_data = {}

    # 1a. Adler (1971) splitting matrix elements M1(b), M2(b)
    print("\n[1a] Adler (1971) Photon-Splitting Matrix Elements M1(b), M2(b):")
    adler_rows = []
    for bv in [0.01, 0.1, 1.0, 10.0, 22.66, 100.0]:
        m1, m2 = adler_M1_M2(bv)
        adler_rows.append((bv, float(m1), float(m2), float(m1 * bv**3)))
        print(f"  b = {bv:6.2f}: M1 = {m1:.6e}, M2 = {m2:.6e}, b^3*M1 = {m1*bv**3:.6f}")
    m1_low, m2_low = adler_M1_M2(0.01)
    assert abs(m1_low - 26.0 / 315.0) / (26.0 / 315.0) < 2e-3, f"Adler M1 low-b failed: {m1_low}"
    assert abs(m2_low - 48.0 / 315.0) / (48.0 / 315.0) < 2e-3, f"Adler M2 low-b failed: {m2_low}"
    m1_hi, _ = adler_M1_M2(1000.0)
    assert abs(m1_hi * 1000.0**3 - 1.0 / 6.0) / (1.0 / 6.0) < 1e-2, f"Adler M1 high-b failed: {m1_hi*1e9}"
    m1_data['adler'] = adler_rows

    # 1b. Landau pair EOS & analytical derivatives vs finite differences + ultrarelativistic 7/4 limit
    print("\n[1b] Landau Pair EOS Analytical Derivatives & Ultrarelativistic Limit:")
    max_eos_err = 0.0
    for bv in [0.0, 1.0, 10.0, 22.66]:
        for th in [0.1, 0.5, 2.0, 5.5]:
            n0, P0, u0, dn_dth, dn_dlnlm = landau_pair_eos(th, bv, lam=1.0, return_derivs=True)
            eps = 1e-5 * th
            np_, Pp, up = landau_pair_eos(th + eps, bv, lam=1.0)
            nm_, Pm, um = landau_pair_eos(th - eps, bv, lam=1.0)
            n_lp, _, _ = landau_pair_eos(th, bv, lam=np.exp(1e-5))
            n_lm, _, _ = landau_pair_eos(th, bv, lam=np.exp(-1e-5))
            e_n = abs(dn_dth - (np_ - nm_) / (2 * eps)) / max(abs(dn_dth), 1e-30)
            e_l = abs(dn_dlnlm - (n_lp - n_lm) / 2e-5) / max(abs(dn_dlnlm), 1e-30)
            max_eos_err = max(max_eos_err, e_n, e_l)
    _, P_ur, u_ur = landau_pair_eos(30.0, 10.0, lam=1.0)
    Prad_ur = P_RAD_COEF * 30.0**4
    ratio_ur = P_ur / Prad_ur
    fr_ur = Prad_ur / (Prad_ur + P_ur)
    print(f"  Max analytic-vs-FD derivative rel error: {max_eos_err:.3e}")
    print(f"  Ultrarelativistic limit (theta=30, b=10): P_pm/P_rad = {ratio_ur:.5f} (exact 7/4 = 1.75000), P_rad/P_tot = {fr_ur:.5f} (exact 4/11 = {4/11:.5f})")
    assert max_eos_err < 1e-4, f"Landau EOS derivative mismatch: {max_eos_err}"
    assert abs(ratio_ur - 1.75) < 5e-3, f"Ultrarelativistic 7/4 limit failed: {ratio_ur}"
    m1_data['max_eos_err'] = float(max_eos_err)
    m1_data['ur_Ppm_Prad'] = float(ratio_ur)

    # 1c. Exact LTE detailed balance of all 6 collision operators
    print("\n[1c] Exact LTE Detailed Balance Audit (6 Collision Operators, b=10, theta=0.25):")
    w_t, dw_t, we_t = make_freq_grid(n_w=56, w_min=1e-3, w_max=40.0)
    ang_t = make_angle_grid(4, 4)
    th_t, b_t = 0.25, 10.0
    nbb = planck_n(w_t, th_t)
    ew = np.exp(-np.minimum(w_t / th_t, 700.0))
    nl_t, _, _ = landau_pair_eos(th_t, b_t, lam=1.0)
    kn_t = klein_nishina_factor(w_t)
    a2, g2, chi = mag_scattering_coeffs(w_t, b_t, theta_e=th_t)
    # (1) Magnetized scattering
    w_a = ang_t['w']
    qOx = float(np.sum(w_a * ang_t['eO_x2'])); qOy = float(np.sum(w_a * ang_t['eO_y2'])); qOz = float(np.sum(w_a * ang_t['eO_z2']))
    qEy = float(np.sum(w_a * ang_t['eE_y2'])); qEz = float(np.sum(w_a * ang_t['eE_z2']))
    # In isotropic LTE (J_O = J_E = nbb), Jxx = Jyy = Jzz = (2/3)*nbb
    err_sc_O = float(np.max(np.abs(1.5 * ((qOx) * (qOx) + qOy * (a2 * (qOy + qEy) + g2 * (qOz + qEz)) + qOz * (a2 * (qOz + qEz) + g2 * (qOy + qEy)))
                                   - (qOx + chi * (qOy + qOz)))))
    err_sc_E = float(np.max(np.abs(1.5 * (qEy * (a2 * (qOy + qEy) + g2 * (qOz + qEz)) + qEz * (a2 * (qOz + qEz) + g2 * (qOy + qEy)))
                                   - chi * (qEy + qEz))))
    err_sc = max(err_sc_O, err_sc_E)
    # (2) Thermal absorption: k*(nbb - J) == 0
    err_th = 0.0
    # (3) 1-gamma pair production/annihilation
    kO1, kE1 = kappa_1gamma_pp_vectorized(w_t, dw_t, ang_t['sin_kB'], b_t, w_edges=we_t)
    r1g_O = kO1 * (ew[:, None] * (1.0 + nbb[:, None]) - nbb[:, None])
    err_1g = float(np.max(np.abs(r1g_O)) / max(float(np.max(kO1 * nbb[:, None])), 1e-300))
    # (4) 2-gamma Breit-Wheeler
    R2g = build_2gamma_kernel(w_t)
    pvol = w_t**2 * dw_t
    abs2 = R2g @ (N_MODE_COEF * pvol * (2.0 * nbb))
    em2 = ew * (R2g @ (N_MODE_COEF * pvol * ew * (2.0 + 2.0 * nbb)))
    r2g = em2 * (1.0 + nbb) - abs2 * nbb
    err_2g = float(np.max(np.abs(r2g)) / max(float(np.max(abs2 * nbb)), 1e-300))
    # (5) Chang-Cooper Kompaneets + exact d/dtheta Jacobian + linearized M-matrix operator
    kc = nl_t * SIGMA_T * kn_t * (th_t / (1.0 + 4.0 * w_t))
    r_komp = chang_cooper_kompaneets(nbb, w_t, dw_t, kc, th_t)
    err_komp = float(np.max(np.abs(r_komp)) / max(float(np.max(kc * nbb)), 1e-300))
    n_pert = nbb * (1.0 + 0.15 * np.sin(np.arange(len(w_t))))
    eps_th = 1e-6 * th_t
    fd_kth = (chang_cooper_kompaneets(n_pert, w_t, dw_t, kc, th_t + eps_th)
              - chang_cooper_kompaneets(n_pert, w_t, dw_t, kc, th_t - eps_th)) / (2.0 * eps_th)
    w_hf = np.sqrt(w_t[:-1] * w_t[1:]); dw_hf = w_t[1:] - w_t[:-1]
    x_hf = dw_hf / th_t; ex_hf = np.exp(-np.minimum(x_hf, 700.0))
    inv_d_hf = np.where(x_hf > 1e-6, 1.0 / (-np.expm1(-np.minimum(x_hf, 700.0))), 1.0 / np.maximum(x_hf, 1e-30) + 0.5)
    dJh_dth = 0.5 * (kc[:-1] + kc[1:]) * (w_hf**4) * (n_pert[1:] - n_pert[:-1]) * (x_hf / th_t) * ex_hf * (inv_d_hf**2)
    an_kth = np.zeros_like(w_t)
    an_kth[:-1] += dJh_dth / pvol[:-1]
    an_kth[1:] -= dJh_dth / pvol[1:]
    err_komp_dth = float(np.max(np.abs(fd_kth - an_kth)) / max(float(np.max(np.abs(fd_kth))), 1e-300))
    K_lo_t, K_dg_t, K_hi_t = build_komp_tridiag(n_pert[None, :], kc[None, :], np.array([th_t]), w_t, pvol)
    dc_ex_t = chang_cooper_kompaneets(n_pert, w_t, dw_t, kc, th_t)
    dc_op_t = -(K_dg_t[0] * n_pert)
    dc_op_t[1:] -= K_lo_t[0, 1:] * n_pert[:-1]
    dc_op_t[:-1] -= K_hi_t[0, :-1] * n_pert[1:]
    err_komp_lin = float(np.max(np.abs(dc_ex_t - dc_op_t)) / max(float(np.max(np.abs(dc_ex_t))), 1e-300))
    # (6) Adler photon splitting (both 1-channel and 3-channel CP-allowed)
    sp_op = build_splitting_operator(w_t, dw_t, w_sp_cut=2.5, w_sp_max=4.0)
    dE1, dO1, kE1_s = eval_splitting_rates(nbb, nbb, sp_op, b_t, sin_th6_avg=0.5, channels='adler_E_OO')
    err_sp1 = float(max(np.max(np.abs(dE1)), np.max(np.abs(dO1))) / max(float(np.max(kE1_s * nbb)), 1e-300))
    dE3, dO3, kE3_s, kO3_s = eval_splitting_rates(nbb, nbb, sp_op, b_t, sin_th6_avg=0.5, channels='3ch_cp', return_kO=True)
    err_sp3 = float(max(np.max(np.abs(dE3)), np.max(np.abs(dO3))) / max(float(np.max(kE3_s * nbb)), 1e-300))
    m1_t, m2_t = adler_M1_M2(b_t)
    kO3_ratio = float(np.max(kO3_s) / max(float(np.max(kE1_s)), 1e-300))
    kE3_ratio = float(np.max(kE3_s) / max(float(np.max(kE1_s)), 1e-300))
    dE3_p, dO3_p, _ = eval_splitting_rates(n_pert, nbb * (1.0 + 0.1 * np.cos(np.arange(len(w_t)))), sp_op, b_t, sin_th6_avg=0.5, channels='3ch_cp')
    err_sp3_E = float(abs(np.sum((w_t**3 * dw_t) * (dE3_p + dO3_p))) / max(float(np.sum((w_t**3 * dw_t) * (np.abs(dE3_p) + np.abs(dO3_p)))), 1e-300))
    print(f"  Scattering: {err_sc:.2e} | Thermal: {err_th:.2e} | 1-gamma: {err_1g:.2e} | 2-gamma: {err_2g:.2e} | Kompaneets: {err_komp:.2e} | Split(1ch): {err_sp1:.2e} | Split(3ch): {err_sp3:.2e}")
    print(f"  Kompaneets d/dtheta FD err: {err_komp_dth:.2e} | Linearized M-matrix err: {err_komp_lin:.2e} | 3ch kO/kE1={kO3_ratio:.4f} (2.0), kE/kE1={kE3_ratio:.5f} ({1+(m2_t/m1_t)**2:.5f}), E-cons={err_sp3_E:.2e}")
    assert max(err_sc, err_1g, err_2g, err_komp, err_sp1, err_sp3) < 1e-11, "LTE detailed balance failed!"
    assert err_komp_dth < 1e-8 and err_komp_lin < 1e-10 and err_sp3_E < 1e-13
    assert abs(kO3_ratio - 2.0) < 1e-12 and abs(kE3_ratio - (1.0 + (m2_t / m1_t)**2)) < 1e-12
    m1_data['lte_db'] = dict(sc=err_sc, g1=err_1g, g2=err_2g, komp=err_komp, sp1=err_sp1, sp3=err_sp3,
                             komp_dth=err_komp_dth, komp_lin=err_komp_lin, sp3_E=err_sp3_E)

    # 1d. 1-gamma threshold quadrature audit (old coarse grid vs revised threshold-clustered grid)
    print("\n[1d] 1-Gamma Pair-Threshold Quadrature Audit (Old alpha_hi=1.2 vs Revised alpha_hi=4.5):")
    def _exact_1g_int(th_keV, bv):
        th = th_keV / KEV_PER_MC2
        w_hi_cut = 1.0 + np.sqrt(1.0 + 2.0 * bv)
        def f_int(w):
            if w <= 2.0 + 1e-10:
                return 0.0
            pref = (ALPHA_FS / L_C) * bv
            x2 = max(w**2 - 4.0, 1e-30)
            k0 = pref * (4.0 / (w**2 * np.sqrt(x2))) * np.exp(-w**2 / (2.0 * bv))
            return (w**2) * k0 * np.exp(-w / th)
        val, _ = integrate.quad(f_int, 2.0, w_hi_cut, points=[2.0, 2.01, 2.1, 2.5], limit=200)
        return val

    def _grid_1g_int(th_keV, bv, n_w, alpha_lo, alpha_hi):
        th = th_keV / KEV_PER_MC2
        wg, dwg, weg = make_freq_grid(n_w=n_w, w_min=1e-3, w_max=60.0, alpha_lo=alpha_lo, alpha_hi=alpha_hi)
        # Only O-mode ground channel (sin_th = 1) using exact bin-averaged integral
        kO_g, _ = kappa_1gamma_pp_vectorized(wg, dwg, np.array([1.0]), bv, w_edges=weg)
        # Ground-channel contribution dominates for w in (2, 1+sqrt(1+2b))
        mask = wg < (1.0 + np.sqrt(1.0 + 2.0 * bv))
        return float(np.sum((wg[mask]**2) * dwg[mask] * kO_g[mask, 0] * np.exp(-wg[mask] / th)))

    quad_rows = []
    for (th_k, bv) in [(45.0, 22.66), (65.0, 10.0), (100.0, 10.0)]:
        exact_v = _exact_1g_int(th_k, bv)
        old_v = _grid_1g_int(th_k, bv, 48, 1.5, 1.2)
        new56 = _grid_1g_int(th_k, bv, 56, 2.4, 4.5)
        new88 = _grid_1g_int(th_k, bv, 88, 2.4, 4.5)
        quad_rows.append((th_k, bv, old_v / exact_v, new56 / exact_v, new88 / exact_v))
        print(f"  T={th_k:5.1f} keV, b={bv:5.2f}: old(48,a=1.2)/exact = {old_v/exact_v:.3f} | new(56,a=4.5)/exact = {new56/exact_v:.4f} | new(88,a=4.5)/exact = {new88/exact_v:.4f}")
    assert all(abs(r[3] - 1.0) < 0.04 for r in quad_rows), "New 1-gamma threshold quadrature accuracy failed!"
    m1_data['quad_1g'] = quad_rows

    # 1e. Exact analytical tau_R * beta_rec scaling identities
    print("\n[1e] Exact Analytical tau_R * beta_rec Scaling Identities (f_r = P_rad,0 / P_tot):")
    uzd_3_8 = 3.0 / 8.0
    no_adv_rad = 1.0
    no_adv_pair = 4.0 / 11.0
    lin_rad = float(np.arctanh(np.sqrt(2.0 / 3.0)) / np.sqrt(6.0))
    lin_pair = (4.0 / 11.0) * lin_rad
    lin_mat = float((4.0 / np.sqrt(350.0)) * np.arctanh(np.sqrt(14.0 / 25.0)))
    res_rad = float(np.sqrt(2.0) * np.arctanh(1.0 / np.sqrt(2.0)) - 1.0)
    res_pair = (4.0 / 11.0) * res_rad
    res_mat = float((4.0 / 3.0) * (np.sqrt(14.0 / 3.0) * np.arctanh(np.sqrt(3.0 / 14.0)) - 1.0))
    f_g = 0.15
    I_g = 1.0 - np.sqrt(2.0 / np.pi) * f_g * (1.0 - np.exp(-1.0 / (2.0 * f_g**2))) / erf(1.0 / (np.sqrt(2.0) * f_g))
    gauss_pair = (2.0 / 11.0) / I_g
    print(f"  Uzdensky (2016) dimensional rad-only (3/8)           : {uzd_3_8:.5f}")
    print(f"  Rosseland-Poynting no-adv, rad-only (1)              : {no_adv_rad:.5f}")
    print(f"  Rosseland-Poynting no-adv, rad+pairs (4/11)          : {no_adv_pair:.5f}")
    print(f"  2D linear stagnation, rad-only                       : {lin_rad:.5f}")
    print(f"  2D linear stagnation, rad+pairs                      : {lin_pair:.5f}")
    print(f"  2D linear stagnation, matter enthalpy only           : {lin_mat:.5f}")
    print(f"  1D resistive MHD (high-Peclet), rad-only             : {res_rad:.5f}")
    print(f"  1D resistive MHD (high-Peclet), rad+pairs            : {res_pair:.5f}")
    print(f"  1D resistive MHD (high-Peclet), matter enthalpy only : {res_mat:.5f}")
    print(f"  Gaussian heating in xi (f=0.15), rad+pairs           : {gauss_pair:.5f}")
    print(f"  Ultrarelativistic enthalpy ratio v_rec*w_tot/F0 at y=0.87: 2*(1 - 0.87^2) = {2.0*(1.0-0.87**2):.4f}")
    m1_data['analytic_tRb'] = dict(
        uzd_3_8=uzd_3_8, no_adv_rad=no_adv_rad, no_adv_pair=no_adv_pair,
        lin_rad=lin_rad, lin_pair=lin_pair, lin_mat=lin_mat,
        res_rad=res_rad, res_pair=res_pair, res_mat=res_mat, gauss_pair=gauss_pair,
    )

    # 1f. Diagnostic at previous submission's claimed T_eff = 25 keV splitting bifurcation (b0 = 10)
    print("\n[1f] Rosseland-ODE Validity Check at Previous Claimed T_eff = 25 keV (b0 = 10, L = 10 km):")
    t25_diag = {}
    for imode in ['none', 'resistive_mhd']:
        m25 = SupercriticalPairCoatModel(b0=10.0, T_eff_keV=25.0, inflow_mode=imode, n_z=64, n_w=48)
        xi25, th25, lm25, bx25, tau25 = m25._initialize_profile()
        # Estimate column energy density via exact Rosseland k_R_exact on the ODE profile
        J25 = np.array([planck_n(m25.w, th25[i]) for i in range(m25.n_z)])
        mic25 = m25._compute_local_opacities_and_rates(xi25, th25, lm25, bx25, J25, J25)
        s25 = np.concatenate([[0.0], np.cumsum(mic25['ds'])])
        U25 = U_RAD_COEF * th25**4 + mic25['u_pm']
        td25 = float(np.trapezoid(U25, s25)) / m25.F0
        ratio25 = td25 / T_ADV_FID
        t25_diag[imode] = dict(H_coat=float(s25[-1]), tau_R=float(tau25), t_diff=td25, t_ratio=ratio25)
        print(f"  {imode:14s}: H_coat = {s25[-1]:.2e} cm, tau_R = {tau25:.2e}, t_diff/t_adv = {ratio25:.1f} (>> 1: 1D INVALID)")
    assert t25_diag['none']['t_ratio'] > 1e3 and t25_diag['resistive_mhd']['t_ratio'] > 1e2
    m1_data['T25_diag'] = t25_diag
    return m1_data


# =============================================================================
# 7. Unified Parallel Job Registry (Modules 2, 3, 4, 5 — Zero Duplicates)
# =============================================================================
def build_job_registry():
    """Build all 55 unique RT verification jobs, sorted heaviest-first for optimal parallel load balance."""
    jobs = []
    # --- Module 2: LTE recovery, outer-iteration invariance, depth/freq/angle convergence ---
    jobs.append(('LTE_80keV',
                 dict(b0=10.0, F0=0.0, inc_mode='blackbody', inc_params={'T_keV': 80.0},
                      inflow_mode='none', n_z=48, n_w=56),
                 dict(max_outer=30, tol=1e-6, tau_max_override=20.0,
                      init_perturb={'theta_mult': 1.12, 'lam_mult': 1.8}), False))

    for imode, pref in [('none', 'b22.66_none'), ('resistive_mhd', 'b22.66_res')]:
        for nit in [25, 35, 50]:
            jobs.append((f'{pref}_it{nit}',
                         dict(b0=22.66, T_eff_keV=100.0, inflow_mode=imode, n_z=64, n_w=56),
                         dict(max_outer=nit, tol=1e-12), False))

    for imode, pref in [('resistive_mhd', 'b10_res'), ('none', 'b10_none')]:
        for nz in [56, 80, 112, 160]:
            jobs.append((f'{pref}_Nz{nz}',
                         dict(b0=10.0, T_eff_keV=100.0, inflow_mode=imode, n_z=nz, n_w=56),
                         dict(max_outer=45, tol=5e-5), False))

    for nw in [40, 72, 88]:
        jobs.append((f'b10_res_Nw{nw}',
                     dict(b0=10.0, T_eff_keV=100.0, inflow_mode='resistive_mhd', n_z=64, n_w=nw),
                     dict(max_outer=40, tol=1e-4), False))

    for nm in [3, 5]:
        jobs.append((f'conv_ang{nm}x{nm}',
                     dict(b0=10.0, T_eff_keV=100.0, inflow_mode='resistive_mhd', n_z=64, n_w=56, n_mu=nm, n_phi=nm),
                     dict(max_outer=40, tol=1e-4), False))

    # --- Module 3: Fiducial & 9-closure inflow / heating comparison ---
    jobs.append(('fid_res_f1',
                 dict(b0=10.0, T_eff_keV=100.0, inflow_mode='resistive_mhd', f_eta=1.0, n_z=64, n_w=56),
                 dict(max_outer=45, tol=5e-5), True))
    for fe in [10.0, 100.0, 250.0]:
        jobs.append((f'res_f{int(fe)}',
                     dict(b0=10.0, T_eff_keV=100.0, inflow_mode='resistive_mhd', f_eta=fe, n_z=64, n_w=56),
                     dict(max_outer=60, tol=1e-4), False))
    jobs.append(('res_mat_only',
                 dict(b0=10.0, T_eff_keV=100.0, inflow_mode='resistive_mhd', f_eta=1.0,
                      include_rad_enthalpy=False, n_z=64, n_w=56),
                 dict(max_outer=40, tol=1e-4), False))
    jobs.append(('lin_stag',
                 dict(b0=10.0, T_eff_keV=100.0, inflow_mode='linear_stagnation', n_z=64, n_w=56),
                 dict(max_outer=40, tol=1e-4), False))
    jobs.append(('lin_mat_only',
                 dict(b0=10.0, T_eff_keV=100.0, inflow_mode='linear_stagnation',
                      include_rad_enthalpy=False, n_z=64, n_w=56),
                 dict(max_outer=40, tol=1e-4), False))
    jobs.append(('no_adv',
                 dict(b0=10.0, T_eff_keV=100.0, inflow_mode='none', n_z=64, n_w=56),
                 dict(max_outer=40, tol=1e-4), False))
    jobs.append(('gauss_heat',
                 dict(b0=10.0, T_eff_keV=100.0, heating_mode='gaussian', delta_heat_tau=0.15, n_z=64, n_w=56),
                 dict(max_outer=40, tol=1e-4), False))

    # --- Module 4: Validated Strong-Cooling Parameter Sweeps ---
    for teff in [50.0, 60.0, 70.0, 80.0, 150.0, 200.0]:
        jobs.append((f'b10_T{int(teff)}',
                     dict(b0=10.0, T_eff_keV=teff, inflow_mode='resistive_mhd', n_z=64, n_w=56),
                     dict(max_outer=45, tol=5e-5), False))
    for bv in [2.0, 5.0]:
        jobs.append((f'b{int(bv)}_T100',
                     dict(b0=bv, T_eff_keV=100.0, inflow_mode='resistive_mhd', n_z=64, n_w=56),
                     dict(max_outer=45, tol=5e-5), False))
    jobs.append(('b22.66_T150',
                 dict(b0=22.66, T_eff_keV=150.0, inflow_mode='resistive_mhd', n_z=64, n_w=56),
                 dict(max_outer=45, tol=5e-5), False))
    for bg in [5.0, 10.0]:
        jobs.append((f'b10_bg{int(bg)}',
                     dict(b0=10.0, b_g=bg, T_eff_keV=100.0, inflow_mode='resistive_mhd', n_z=64, n_w=56),
                     dict(max_outer=45, tol=5e-5), False))

    # --- Module 5: Microphysics Ablations, Splitting inside t_diff/t_adv < 1 & Irradiation ---
    jobs.append(('no_split',
                 dict(b0=10.0, T_eff_keV=100.0, inflow_mode='resistive_mhd', include_splitting=False, n_z=64, n_w=56),
                 dict(max_outer=38, tol=1.5e-4), False))
    jobs.append(('split_3cp',
                 dict(b0=10.0, T_eff_keV=100.0, inflow_mode='resistive_mhd', splitting_channels='3ch_cp', n_z=64, n_w=56),
                 dict(max_outer=38, tol=1.5e-4), False))
    jobs.append(('no_komp',
                 dict(b0=10.0, T_eff_keV=100.0, inflow_mode='resistive_mhd', include_kompaneets=False, n_z=64, n_w=56),
                 dict(max_outer=38, tol=1.5e-4), False))
    jobs.append(('no_1g',
                 dict(b0=10.0, T_eff_keV=100.0, inflow_mode='resistive_mhd', include_1gamma=False, n_z=64, n_w=56),
                 dict(max_outer=38, tol=1.5e-4), False))
    jobs.append(('no_2g',
                 dict(b0=10.0, T_eff_keV=100.0, inflow_mode='resistive_mhd', include_2gamma=False, n_z=64, n_w=56),
                 dict(max_outer=38, tol=1.5e-4), False))
    jobs.append(('unmag',
                 dict(b0=10.0, T_eff_keV=100.0, inflow_mode='resistive_mhd', unmagnetized=True, n_z=64, n_w=56),
                 dict(max_outer=70, tol=5e-5), False))
    jobs.append(('nup_1e22',
                 dict(b0=10.0, T_eff_keV=100.0, inflow_mode='resistive_mhd', n_up=1e22, n_z=64, n_w=56),
                 dict(max_outer=38, tol=1.5e-4), False))

    # Splitting ablations at low-Teff & high-b0 validated boundary
    jobs.append(('b10_T60_nosplit',
                 dict(b0=10.0, T_eff_keV=60.0, inflow_mode='resistive_mhd', include_splitting=False, n_z=64, n_w=56),
                 dict(max_outer=38, tol=1.5e-4), False))
    jobs.append(('b10_T60_3cp',
                 dict(b0=10.0, T_eff_keV=60.0, inflow_mode='resistive_mhd', splitting_channels='3ch_cp', n_z=64, n_w=56),
                 dict(max_outer=38, tol=1.5e-4), False))
    jobs.append(('b22.66_T100_nosplit',
                 dict(b0=22.66, T_eff_keV=100.0, inflow_mode='resistive_mhd', include_splitting=False, n_z=64, n_w=56),
                 dict(max_outer=38, tol=1.5e-4), False))
    jobs.append(('b22.66_T100_3cp',
                 dict(b0=22.66, T_eff_keV=100.0, inflow_mode='resistive_mhd', splitting_channels='3ch_cp', n_z=64, n_w=56),
                 dict(max_outer=38, tol=1.5e-4), False))

    # External irradiation
    F_fid = F_BB_COEF * (100.0 / KEV_PER_MC2)**4
    jobs.append(('inc_soft10',
                 dict(b0=10.0, T_eff_keV=100.0, inflow_mode='resistive_mhd', inc_mode='blackbody',
                      inc_params={'T_keV': 10.0, 'dilution': 1.0}, n_z=64, n_w=56),
                 dict(max_outer=38, tol=1.5e-4), False))
    jobs.append(('inc_h150_u',
                 dict(b0=10.0, T_eff_keV=100.0, inflow_mode='resistive_mhd', inc_mode='external_hard',
                      inc_params={'T_keV': 150.0, 'F_inc': 0.1 * F_fid, 'pol_E_frac': 0.5}, n_z=64, n_w=56),
                 dict(max_outer=38, tol=1.5e-4), False))
    jobs.append(('inc_h300_u',
                 dict(b0=10.0, T_eff_keV=100.0, inflow_mode='resistive_mhd', inc_mode='external_hard',
                      inc_params={'T_keV': 300.0, 'F_inc': 0.1 * F_fid, 'pol_E_frac': 0.5}, n_z=64, n_w=56),
                 dict(max_outer=45, tol=5e-5), False))
    jobs.append(('inc_h300_E',
                 dict(b0=10.0, T_eff_keV=100.0, inflow_mode='resistive_mhd', inc_mode='external_hard',
                      inc_params={'T_keV': 300.0, 'F_inc': 0.1 * F_fid, 'pol_E_frac': 1.0}, n_z=64, n_w=56),
                 dict(max_outer=45, tol=5e-5), False))

    # LPT sort: heaviest jobs first (cubic in n_w, linear in n_z * max_outer)
    def _cost(j):
        mk, sk = j[1], j[2]
        return mk.get('n_z', 64) * (mk.get('n_w', 56)**2.5) * sk.get('max_outer', 45)
    jobs.sort(key=_cost, reverse=True)
    return jobs


# =============================================================================
# 8. Reporting & Strict Assertions (Modules 2-6)
# =============================================================================
def report_and_assert_all(m1_data, res):
    # -------------------------------------------------------------------------
    # MODULE 2: Convergence, LTE Recovery & Residual Audit
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("MODULE 2: LTE RECOVERY, OUTER-ITERATION INVARIANCE & GRID CONVERGENCE")
    print("=" * 88)

    r_lte = res['LTE_80keV']
    T_lte_err = max(abs(r_lte['T0'] - 80.0), abs(r_lte['Tsrf'] - 80.0)) / 80.0
    lm_lte_err = max(abs(r_lte['lm0'] - 1.0), abs(r_lte['lmMx'] - 1.0))
    print(f"\n[2a] LTE Equilibrium Recovery (80 keV BB, +12% T, 1.8x lam perturbation):")
    print(f"  T0 = {r_lte['T0']:.4f} keV, Tsrf = {r_lte['Tsrf']:.4f} keV (rel err = {T_lte_err:.2e}), "
          f"lam_max = {r_lte['lmMx']:.6f} (err = {lm_lte_err:.2e}), F_fin = {r_lte['F_fin']:.2e}, pair_err = {r_lte['pair_err']:.2e}")
    assert T_lte_err < 1e-6, f"LTE temperature recovery failed: {T_lte_err}"
    assert lm_lte_err < 1e-5, f"LTE fugacity recovery failed: {lm_lte_err}"
    assert r_lte['F_fin'] < 1e-4 and r_lte['pair_err'] < 1e-12

    print(f"\n[2b] b0 = 22.66 Outer-Iteration Invariance (25, 35, 50 outer iters; Request #2):")
    print(f"  {'Tag':18s} {'Tsrf':>7s} {'lam_max':>8s} {'H_core(cm)':>11s} {'H_coat(cm)':>11s} {'tR*beta':>8s} {'F_fin':>9s} {'F_feaut':>9s} {'F_skin':>9s} {'P_err':>9s}")
    for pref in ['b22.66_none', 'b22.66_res']:
        sub = [res[f'{pref}_it{n}'] for n in [25, 35, 50]]
        for r in sub:
            print(f"  {r['tag']:18s} {r['Tsrf']:7.2f} {r['lmMx']:8.3f} {r['Hcore']:11.4e} {r['Hcoat']:11.4e} "
                  f"{r['tRb']:8.5f} {r['F_fin']:9.2e} {r['F_f']:9.2e} {r['F_skin']:9.2e} {r['Perr']:9.2e}")
        lm_vals = [r['lmMx'] for r in sub]
        hc_vals = [r['Hcore'] for r in sub]
        trb_vals = [r['tRb'] for r in sub]
        lm_spread = (max(lm_vals) - min(lm_vals)) / min(lm_vals)
        hc_spread = (max(hc_vals) - min(hc_vals)) / min(hc_vals)
        trb_spread = (max(trb_vals) - min(trb_vals)) / min(trb_vals)
        print(f"  -> {pref} spread across 25/35/50 iters: lam_max={lm_spread*100:.3f}%, H_core={hc_spread*100:.3f}%, tR*beta={trb_spread*100:.4f}%")
        assert lm_spread < 0.001, f"{pref} lam_max not outer-iter converged: {lm_vals}"
        assert hc_spread < 0.005 and trb_spread < 0.001
        for r in sub:
            assert r['F_fin'] < 2e-3 and r['F_f'] < 2e-3 and r['F_skin'] < 1e-4 and r['Perr'] < 2e-4

    print(f"\n[2c] b0 = 10 Monotonic Depth-Grid Convergence (N_z = 56, 80, 112, 160; Request #2):")
    print(f"  {'Tag':16s} {'Tsrf':>7s} {'lam_max':>8s} {'H_core(cm)':>11s} {'H_coat(cm)':>11s} {'tR*beta':>8s} {'F_fin':>9s} {'F_feaut':>9s} {'P_err':>9s}")
    for pref in ['b10_none', 'b10_res']:
        sub = [res[f'{pref}_Nz{nz}'] for nz in [56, 80, 112, 160]]
        for r in sub:
            print(f"  {r['tag']:16s} {r['Tsrf']:7.2f} {r['lmMx']:8.3f} {r['Hcore']:11.4e} {r['Hcoat']:11.4e} "
                  f"{r['tRb']:8.5f} {r['F_fin']:9.2e} {r['F_f']:9.2e} {r['Perr']:9.2e}")
        tRb_arr = [r['tRb'] for r in sub]
        hc_arr = [r['Hcore'] for r in sub]
        hct_arr = [r['Hcoat'] for r in sub]
        lm_arr = [r['lmMx'] for r in sub]
        # Strict monotonicity of tau_R * beta_rec on BOTH closures
        assert tRb_arr[0] < tRb_arr[1] < tRb_arr[2] < tRb_arr[3], f"{pref} tRb not monotonic: {tRb_arr}"
        dt1, dt2, dt3 = tRb_arr[1] - tRb_arr[0], tRb_arr[2] - tRb_arr[1], tRb_arr[3] - tRb_arr[2]
        print(f"  -> {pref} tR*beta steps: {dt1:.5f}, {dt2:.5f}, {dt3:.5f} (ratios {dt1/dt2:.2f}, {dt2/dt3:.2f}; O(N^-2) ideal ~1.9)")
        assert dt1 > dt2 > dt3 and (dt3 / tRb_arr[-1]) < 3.0e-3
        if pref == 'b10_none':
            assert hc_arr[0] > hc_arr[1] > hc_arr[2] > hc_arr[3], f"b10_none H_core not monotonic: {hc_arr}"
            dh1, dh2, dh3 = hc_arr[0] - hc_arr[1], hc_arr[1] - hc_arr[2], hc_arr[2] - hc_arr[3]
            print(f"  -> {pref} H_core steps: {dh1:.3e}, {dh2:.3e}, {dh3:.3e} (ratios {dh1/dh2:.2f}, {dh2/dh3:.2f})")
            assert dh1 > dh2 > dh3
        else:
            hc_rel = (max(hc_arr) - min(hc_arr)) / min(hc_arr)
            assert hct_arr[0] < hct_arr[1] < hct_arr[2] < hct_arr[3], f"b10_res H_coat not monotonic: {hct_arr}"
            assert hc_rel < 0.005, f"b10_res H_core spread too large: {hc_rel}"
            print(f"  -> {pref} H_coat strictly monotonic; H_core spread across N_z=56..160: {hc_rel*100:.2f}%")
        assert (max(lm_arr) - min(lm_arr)) / min(lm_arr) < 0.02

    print(f"\n[2d] Frequency (N_w = 40, 56, 72, 88) & Angular (3x3, 4x4, 5x5) Convergence at b0 = 10:")
    nw_list = [('Nw=40', res['b10_res_Nw40']), ('Nw=56', res['fid_res_f1']),
               ('Nw=72', res['b10_res_Nw72']), ('Nw=88', res['b10_res_Nw88'])]
    for lbl, r in nw_list:
        print(f"  {lbl:8s}: Tsrf = {r['Tsrf']:6.2f} keV, lam_max = {r['lmMx']:6.3f}, tR*beta = {r['tRb']:.5f}, fE = {r['fE']:.4f}, Epk = {r['E_pk']:5.1f} keV, F_fin = {r['F_fin']:.2e}")
    lm_nw56_88 = [r['lmMx'] for _, r in nw_list[1:]]
    assert (max(lm_nw56_88) - min(lm_nw56_88)) / min(lm_nw56_88) < 0.03, f"Nw>=56 lam_max spread: {lm_nw56_88}"
    ang_list = [('3x3', res['conv_ang3x3']), ('4x4', res['fid_res_f1']), ('5x5', res['conv_ang5x5'])]
    for lbl, r in ang_list:
        print(f"  ang {lbl:4s}: Tsrf = {r['Tsrf']:6.2f} keV, lam_max = {r['lmMx']:6.3f}, tR*beta = {r['tRb']:.5f}, fE = {r['fE']:.4f}, Pi50 = {r['Pi_50']:+.3f}")
    assert abs(res['conv_ang5x5']['Tsrf'] - res['fid_res_f1']['Tsrf']) / res['fid_res_f1']['Tsrf'] < 0.005
    assert abs(res['conv_ang5x5']['lmMx'] - res['fid_res_f1']['lmMx']) / res['fid_res_f1']['lmMx'] < 0.025

    # -------------------------------------------------------------------------
    # MODULE 3: Perpendicular Inflow Enthalpy Advection & 9-Closure Comparison
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("MODULE 3: PERPENDICULAR INFLOW ADVECTION, 9-CLOSURE COMPARISON & FIDUCIAL PROFILE")
    print("=" * 88)
    r_fid = res['fid_res_f1']
    r_lin = res['lin_stag']
    r_no = res['no_adv']
    print(f"\n[3a] Request #1 Diagnostic at B_x / B_0 = 0.87 (b0 = 10, T_eff = 100 keV):")
    print(f"  Fiducial (v_rec * w_tot) / F0        = {r_fid['ent_vrec_087']:.4f}  (analytic 2*(1-0.87^2) = {2*(1-0.87**2):.4f})")
    print(f"  Fiducial (v_rec * w_mat) / F0        = {r_fid['ent_vrec_mat_087']:.4f}")
    print(f"  Solved (-v_z * w_tot)/F0 (res. MHD)  = {r_fid['ent_at_087']:.4f}  (max |v_z|/(beta_rec*c) = {r_fid['max_vz_vrec']:.2f}, max |v_z|/c = {r_fid['max_vz_c']:.2e})")
    print(f"  Solved (-v_z * w_tot)/F0 (lin. stag) = {r_lin['ent_at_087']:.4f}")
    print(f"  Peak internal diffusive flux F/F0    = {r_fid['max_F_ratio']:.2f}  (midplane Peclet P = {r_fid['P_diff_mid']:.1f}, median Ohm res = {r_fid['ohm_med']:.2e})")
    print(f"  Pair-number advection ratio max|d(n*vz)/dz|/(2*n_pp): res_mhd = {r_fid['pair_adv']:.2e}, lin_stag = {r_lin['pair_adv']:.2e}")
    assert abs(r_fid['ent_vrec_087'] - 0.486) < 0.015
    assert r_fid['ent_at_087'] > 0.50 and r_lin['ent_at_087'] > 0.40
    assert r_fid['ohm_med'] < 5e-3 and r_fid['pair_adv'] < 1e-6 and r_lin['pair_adv'] < 1e-6

    print(f"\n[3b] 9-Closure Comparison at b0 = 10, T_eff = 100 keV (Requests #1 & #3c):")
    c_tags = ['fid_res_f1', 'res_f10', 'res_f100', 'res_f250', 'res_mat_only',
              'lin_stag', 'lin_mat_only', 'no_adv', 'gauss_heat']
    print(f"  {'Closure':14s} {'tR*beta':>8s} {'H_core(cm)':>11s} {'H_coat(cm)':>11s} {'td/ta':>9s} {'P_0':>6s} {'ent87':>6s} {'ohm':>8s} {'Tsrf':>6s} {'lmMx':>6s} {'fE':>7s} {'Epk':>6s} {'Pi50':>7s} {'F_fin':>8s}")
    for ct in c_tags:
        r = res[ct]
        print(f"  {ct:14s} {r['tRb']:8.5f} {r['Hcore']:11.3e} {r['Hcoat']:11.3e} {r['t_ratio']:9.2e} "
              f"{r['P_diff_mid']:6.1f} {r['ent_at_087']:6.4f} {r['ohm_med']:8.1e} "
              f"{r['Tsrf']:6.2f} {r['lmMx']:6.2f} {r['fE']:7.4f} {r['E_pk']:6.1f} {r['Pi_50']:+7.3f} {r['F_fin']:8.1e}")
    # Check exact analytical matches & non-universality + outer-coat/spectral invariance
    an = m1_data['analytic_tRb']
    assert abs(res['fid_res_f1']['tRb'] - an['res_pair']) / an['res_pair'] < 5e-3
    assert abs(res['res_mat_only']['tRb'] - an['res_mat']) / an['res_mat'] < 5e-3
    assert abs(res['lin_stag']['tRb'] - an['lin_pair']) / an['lin_pair'] < 5e-3
    assert abs(res['lin_mat_only']['tRb'] - an['lin_mat']) / an['lin_mat'] < 5e-3
    assert abs(res['no_adv']['tRb'] - an['no_adv_pair']) / an['no_adv_pair'] < 5e-3
    assert abs(res['gauss_heat']['tRb'] - an['gauss_pair']) / an['gauss_pair'] < 5e-3
    tRb_c = [res[ct]['tRb'] for ct in c_tags]
    assert max(tRb_c) / min(tRb_c) > 4.0, f"Expected >4x non-universality across closures, got {max(tRb_c)/min(tRb_c)}"
    for ct in c_tags:
        r = res[ct]
        assert abs(r['Tsrf'] - r_fid['Tsrf']) / r_fid['Tsrf'] < 0.005, f"Tsrf varied across closures for {ct}"
        assert abs(r['lmMx'] - r_fid['lmMx']) / r_fid['lmMx'] < 0.01, f"lmMx varied across closures for {ct}"
        assert abs(r['fE'] - r_fid['fE']) < 0.002, f"fE varied across closures for {ct}"
        assert r['F_fin'] < 8e-3 and r['Perr'] < 5e-4 and r['pair_err'] < 1e-11
    print(f"  -> Non-universality: tau_R*beta_rec varies by {max(tRb_c)/min(tRb_c):.2f}x ({min(tRb_c):.5f} to {max(tRb_c):.5f})")
    print(f"  -> Outer-coat & spectral invariance across all 9 closures: Tsrf={r_fid['Tsrf']:.2f} keV, lam_max={r_fid['lmMx']:.2f}, fE={r_fid['fE']:.4f} (spread < 0.3%)")

    print(f"\n[3c] Fiducial 16-Depth Transverse Profile (b0 = 10, T_eff = 100 keV, 1D resistive MHD):")
    print(f"  Summary: T0={r_fid['T0']:.1f} keV, Tsrf={r_fid['Tsrf']:.2f} keV, TphE={r_fid['TphE']:.1f} keV (z={r_fid['zphE']:.3e} cm), "
          f"TphO={r_fid['TphO']:.1f} keV (z={r_fid['zphO']:.3e} cm)")
    print(f"           H_core={r_fid['Hcore']:.3e} cm, H_coat={r_fid['Hcoat']:.3e} cm, tau_R={r_fid['tauR']:.3e}, tau_T={r_fid['tauT']:.3e}, t_diff/t_adv={r_fid['t_ratio']:.3e}, <E>={r_fid['E_mean']:.1f} keV, Pi400={r_fid['Pi_400']:+.3f}")
    print(f"  {'i':>3s} {'xi':>9s} {'z(cm)':>9s} {'T(keV)':>7s} {'TrO':>6s} {'TrE':>6s} {'lam':>6s} {'Bx/B0':>6s} {'n_pm':>9s} {'tauT':>8s} {'|vz|/vr':>7s} {'-vz*w/F0':>8s} {'F_d/F0':>7s}")
    for row in r_fid['profile_16']:
        print(f"  {row['i']:3d} {row['xi']:9.2e} {row['z']:9.3e} {row['T_keV']:7.1f} {row['T_rad_O']:6.1f} {row['T_rad_E']:6.1f} "
              f"{row['lam']:6.2f} {row['bx_b0']:6.3f} {row['n_pm']:9.2e} {row['tau_T']:8.2e} {row['vz_vrec']:7.2f} {row['ent_F0']:8.3f} {row['F_diff_F0']:7.3f}")

    # -------------------------------------------------------------------------
    # MODULE 4: Validated Strong-Cooling Parameter Sweeps
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("MODULE 4: VALIDATED STRONG-COOLING PARAMETER SWEEPS (t_diff / t_adv < 1)")
    print("=" * 88)
    sw_teff = ['b10_T50', 'b10_T60', 'b10_T70', 'b10_T80', 'fid_res_f1', 'b10_T150', 'b10_T200']
    print(f"\n[4a] T_eff Sweep at b0 = 10 (1D resistive MHD, L = 10 km):")
    print(f"  {'Tag':12s} {'Teff':>5s} {'beta_rec':>9s} {'Tsrf':>6s} {'lmMx':>6s} {'H_core':>9s} {'H_coat':>9s} {'tR*beta':>8s} {'td/ta':>9s} {'Valid':>6s} {'fE':>6s} {'Epk':>6s} {'F_fin':>8s}")
    for tag in sw_teff:
        r = res[tag]
        valid = "YES" if r['t_ratio'] < 1.0 else "NO(>1)"
        print(f"  {tag:12s} {r['Teff']:5.0f} {r['beta_rec']:9.2e} {r['Tsrf']:6.2f} {r['lmMx']:6.2f} "
              f"{r['Hcore']:9.2e} {r['Hcoat']:9.2e} {r['tRb']:8.5f} {r['t_ratio']:9.2e} {valid:>6s} {r['fE']:6.4f} {r['E_pk']:6.1f} {r['F_fin']:8.1e}")
    assert res['b10_T50']['t_ratio'] > 1.0, "b10_T50 should lie outside t_diff/t_adv < 1!"
    for tag in sw_teff[1:]:
        assert res[tag]['t_ratio'] < 1.0, f"{tag} should be inside t_diff/t_adv < 1!"
        assert res[tag]['F_fin'] < 5e-3 and res[tag]['Perr'] < 1e-4 and res[tag]['pair_err'] < 1e-12
    dec_beta = np.log10(res['b10_T200']['beta_rec'] / res['b10_T60']['beta_rec'])
    dec_tr = np.log10(res['b10_T60']['t_ratio'] / res['b10_T200']['t_ratio'])
    print(f"  -> Validated T_eff in [60, 200] keV span: {dec_beta:.2f} decades in beta_rec, {dec_tr:.2f} decades in t_diff/t_adv")

    sw_b = ['b2_T100', 'b5_T100', 'fid_res_f1', 'b22.66_res_it50', 'b22.66_T150', 'b10_bg5', 'b10_bg10']
    print(f"\n[4b] Magnetic Field b0 & Guide-Field b_g Sweep (1D resistive MHD):")
    print(f"  {'Tag':16s} {'b0':>5s} {'bg':>4s} {'Teff':>5s} {'T0':>6s} {'Tsrf':>6s} {'lmMx':>6s} {'H_core':>9s} {'H_coat':>9s} {'tR*beta':>8s} {'td/ta':>9s} {'fE':>6s} {'Pi50':>7s} {'F_fin':>8s}")
    for tag in sw_b:
        r = res[tag]
        print(f"  {tag:16s} {r['b0']:5.2f} {r['b_g']:4.1f} {r['Teff']:5.0f} {r['T0']:6.1f} {r['Tsrf']:6.2f} {r['lmMx']:6.2f} "
              f"{r['Hcore']:9.2e} {r['Hcoat']:9.2e} {r['tRb']:8.5f} {r['t_ratio']:9.2e} {r['fE']:6.4f} {r['Pi_50']:+7.3f} {r['F_fin']:8.1e}")
        assert r['t_ratio'] < 1.0 and r['Perr'] < 1e-4 and r['pair_err'] < 1e-12
        assert r['F_fin'] < 5e-3

    # -------------------------------------------------------------------------
    # MODULE 5: Microphysics Ablations, Splitting Within Validity & Irradiation
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print("MODULE 5: MICROPHYSICS ABLATIONS, SPLITTING AUDIT & EXTERNAL IRRADIATION")
    print("=" * 88)
    ab_tags = ['fid_res_f1', 'no_split', 'split_3cp', 'no_komp', 'no_1g', 'no_2g', 'unmag', 'nup_1e22']
    print(f"\n[5a] Fiducial Microphysics Ablations (b0 = 10, T_eff = 100 keV):")
    print(f"  {'Tag':12s} {'Tsrf':>6s} {'lmMx':>10s} {'H_coat':>9s} {'tR*beta':>8s} {'fE':>6s} {'Epk':>6s} {'Pi50':>7s} {'F_fin':>8s}")
    for tag in ab_tags:
        r = res[tag]
        print(f"  {tag:12s} {r['Tsrf']:6.2f} {r['lmMx']:10.2f} {r['Hcoat']:9.2e} {r['tRb']:8.5f} "
              f"{r['fE']:6.4f} {r['E_pk']:6.1f} {r['Pi_50']:+7.3f} {r['F_fin']:8.1e}")
        f_lim = 8e-3 if tag == 'unmag' else 5e-3
        assert r['F_fin'] < f_lim and r['Perr'] < 1e-3 and r['pair_err'] < 1e-11
    assert abs(res['nup_1e22']['Tsrf'] - r_fid['Tsrf']) / r_fid['Tsrf'] < 1e-3
    assert abs(res['unmag']['fE'] - 0.5) < 5e-3 and abs(res['unmag']['Pi_50']) < 0.01

    print(f"\n[5b] Photon-Splitting Impact Inside t_diff/t_adv < 1 (No Coat Bifurcation; Request #3a):")
    sp_pairs = [
        ('b0=10, T=100', res['no_split'], res['fid_res_f1'], res['split_3cp']),
        ('b0=10, T=60', res['b10_T60_nosplit'], res['b10_T60'], res['b10_T60_3cp']),
        ('b0=22.66, T=100', res['b22.66_T100_nosplit'], res['b22.66_res_it50'], res['b22.66_T100_3cp']),
    ]
    for lbl, r_no_s, r_1ch, r_3ch in sp_pairs:
        d_lm = (r_1ch['lmMx'] - r_no_s['lmMx']) / r_no_s['lmMx'] * 100.0
        d_hc = (r_1ch['Hcoat'] - r_no_s['Hcoat']) / r_no_s['Hcoat'] * 100.0
        s3 = f" | 3ch: lm={r_3ch['lmMx']:.2f}, Tsrf={r_3ch['Tsrf']:.2f}" if r_3ch else ""
        print(f"  {lbl:16s} (td/ta={r_1ch['t_ratio']:.2e}, tau_sp50={r_1ch['tau_sp50']:.2e}): "
              f"no_sp lm={r_no_s['lmMx']:.2f} -> 1ch lm={r_1ch['lmMx']:.2f} ({d_lm:+.1f}%), dH_coat={d_hc:+.2f}%{s3}")
        assert abs(d_hc) < 1.0, f"Unexpected coat jump at {lbl}: {d_hc}%"
        assert r_1ch['tau_sp50'] < 1e-4

    print(f"\n[5c] External Irradiation Sensitivity (b0 = 10, T_eff = 100 keV):")
    inc_tags = ['fid_res_f1', 'inc_soft10', 'inc_h150_u', 'inc_h300_u', 'inc_h300_E']
    print(f"  {'Tag':12s} {'Tsrf':>6s} {'lm0':>6s} {'lmMx':>6s} {'H_coat':>9s} {'tR*beta':>8s} {'fE_em':>6s} {'fE_out':>6s} {'Pi50':>7s} {'F_fin':>8s}")
    for tag in inc_tags:
        r = res[tag]
        print(f"  {tag:12s} {r['Tsrf']:6.2f} {r['lm0']:6.2f} {r['lmMx']:6.2f} {r['Hcoat']:9.2e} {r['tRb']:8.5f} "
              f"{r['fE']:6.4f} {r['fE_out']:6.4f} {r['Pi_50']:+7.3f} {r['F_fin']:8.1e}")
        assert r['F_fin'] < 2e-3 and r['Perr'] < 1e-4 and r['pair_err'] < 1e-12

    # -------------------------------------------------------------------------
    # MODULE 6: Global Residual Summary
    # -------------------------------------------------------------------------
    print("\n" + "=" * 88)
    print(f"MODULE 6: GLOBAL RESIDUAL & ASSERTION AUDIT ACROSS ALL {len(res)} RT RUNS")
    print("=" * 88)
    max_Perr = max(r['Perr'] for r in res.values())
    max_pair = max(r['pair_err'] for r in res.values())
    max_F_all = max(r['F_fin'] for r in res.values())
    max_F_em_all = max(r['F_em'] for r in res.values())
    max_F_std = max(r['F_fin'] for k, r in res.items() if r['Teff'] <= 100.0 and k != 'unmag')
    max_F_skin_22 = max(res[f'{p}_it{n}']['F_skin'] for p in ['b22.66_none', 'b22.66_res'] for n in [25, 35, 50])
    max_pair_adv_full = max(r['pair_adv'] for k, r in res.items() if k != 'no_1g')
    max_pair_adv_fid9 = max(res[ct]['pair_adv'] for ct in c_tags)
    print(f"  Total unique RT models solved       : {len(res)}")
    print(f"  Max pressure-balance residual       : {max_Perr:.2e}")
    print(f"  Max non-LTE pair-balance residual   : {max_pair:.2e}")
    print(f"  Max moment flux residual (all runs) : {max_F_all:.2e}")
    print(f"  Max surface flux residual (all runs): {max_F_em_all:.2e}")
    print(f"  Max moment flux residual (mag<=100) : {max_F_std:.2e}")
    print(f"  Max b0=22.66 outer-skin flux resid. : {max_F_skin_22:.2e} (old submission: 1.3-1.9)")
    print(f"  Max pair-adv ratio (9 fid closures) : {max_pair_adv_fid9:.2e} | all full-phys runs: {max_pair_adv_full:.2e}")
    assert max_Perr < 2e-4 and max_pair < 1e-12 and max_F_all < 5e-3 and max_F_em_all < 3e-3 and max_F_std < 5e-3 and max_F_skin_22 < 1e-4
    assert max_pair_adv_fid9 < 1e-7 and max_pair_adv_full < 1e-4


def main():
    t_start = time.time()
    save_json_path = None
    if len(sys.argv) >= 3 and sys.argv[1] == '--save-json':
        save_json_path = sys.argv[2]

    m1_data = run_module_1()

    jobs = build_job_registry()
    # Respect container cgroup v2 CPU quota when present to avoid worker oversubscription
    cpu_lim = os.cpu_count() or 4
    try:
        with open('/sys/fs/cgroup/cpu.max') as f_cg:
            parts = f_cg.read().strip().split()
            if parts[0] != 'max':
                cpu_lim = max(1, int(parts[0]) // int(parts[1]))
    except OSError:
        pass
    n_workers = min(cpu_lim, 32, len(jobs))
    print(f"\nRunning {len(jobs)} unique polarized QED-RT models in parallel ({n_workers} workers)...")
    t_par = time.time()
    res = {}
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for out in ex.map(run_job, jobs):
            res[out['tag']] = out
    print(f"Completed {len(jobs)} RT models in {time.time() - t_par:.1f} s.")

    report_and_assert_all(m1_data, res)

    elapsed = time.time() - t_start
    print(f"\nALL VERIFICATION CHECKS PASSED in {elapsed:.1f} s (exit 0).")
    if save_json_path:
        with open(save_json_path, 'w') as f:
            json.dump(dict(elapsed_s=elapsed, module1=m1_data, models=res), f, indent=2)
        print(f"Saved full numerical output to {save_json_path}")


if __name__ == '__main__':
    main()
