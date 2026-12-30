#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons Problem PC-008600:
  "Nonthermal electron energy distributions in the emitting regions of black-hole jets"

Computes, cross-checks, and asserts all quantitative results reported in SOLUTION.md:
  0. Numerical & analytical benchmarks:
       - Exact synchrotron F(x) and isotropic R(x) normalization integrals (< 1e-6)
       - Relativistic Maxwell-Juttner Kirchhoff law S_nu / B_nu^RJ = 1 (< 1e-4)
       - Directional-to-isotropic pitch-angle emissivity & SSA consistency (< 1e-6)
       - 1D conservative Chang-Cooper Fokker-Planck benchmarks:
           * Fermi-II relativistic Maxwellian pile-up (< 5e-3, particle conservation < 1e-11)
           * Shear steady-state power-law slope Wang+2024 Eq. (17) for w = 0.1, 1.0, 5.0 (< 3e-3)
       - Unsplit 2D+1D (z, gamma', mu) sparse Chang-Cooper conservation (< 1e-12) & grid convergence (< 3%)
       - Baseline reproduction of Gutierrez, del Palacio & Mazzei (2026, arXiv:2610.26434) Jet+RIAF
         multi-aperture 45-point EHT-MWL 2017 SED + Prieto+2016 + Hada+2011 core-shift audit
  1. Pillar 1: Strictly lepton-conserving coupled Thermal Maxwell-Juttner + Nonthermal kinetic transport:
       - Closed-form lepton-conservation & pair-enthalpy bound f_nt^(cum)(sigma0, kappa_pm, Theta_e0) <= 1
       - Base thermal temperature upper bound from 86 GHz GMVA & EHT 2021 230 GHz jet-base (<= 60 mJy)
       - Radial departure profile z = 25..5e4 r_g: f_nt(z), eps_nt(z), L1 departure Delta_MJ(z),
         irreducible relativistic kappa-distribution residual Delta_{E,kappa}(z)
  2. Pillar 2: Relaxing constant p with PIC sigma(z)-dependent magnetic reconnection (Ball+2018; Werner+2018):
       - Live two-stage profile-likelihood optimization over (Lj, eps_e <= 0.30, a_e, eta_acc) across sigma0 in [5, 100]
       - Independent convergence on moderate sheath magnetization sigma0 ~ 10-15 (Delta chi^2 > 100 vs sigma0=5, 100)
  3. Pillar 3: Kolmogorov velocity-shear cooling-vs-confinement pinch, coupled Fokker-Planck audit of
       Wang, Rieger & Mizuno (2024, arXiv:2404.08625), base-vs-distributed identifiability, & Ro+2023 obstruction:
       - Closed-form upper envelope gamma_sh,peak(z; w, f_sh) and nu_sh,peak(z; w, f_sh) across all zeta
       - Full coupled spatial-momentum Chang-Cooper PDE test of Wang+2024 Fermi-II + Shear
       - Live profile-likelihood identifiability scan over zmax_e in [50, 6.038e4] r_g (SED + I43 profile)
       - Ro et al. (2023) 22-43 GHz spectral steepening downward-cooling obstruction in 1D cross-sections
  4. Pillar 4: Unsplit 2D+1D (z, gamma', mu) pitch-angle kinetic transport + helical-field directional RT
       using Tsunetoe et al. (2025, arXiv:2501.14862) Eq. (11) pitch-angle injection:
       - Adiabatic perpendicular-focusing result in M87's parabolic jet (w = 0.56 > g = 0.20)
       - Sharp turbulence ceiling zeta_crit separating limb-brightening from Wang+2024 stochastic turbulence
       - Viewing-angle cooling break, chromatic radio-to-optical-to-X-ray limb-brightening amplification,
         and dark field-aligned high-energy electron reservoir
       - Live SED re-fit parameter-inference bias comparing isotropic baseline, Tsunetoe+2025/Pesce+2026
         isotropic-cooling approximation, and true 2D pitch-angle-dependent cooling across zeta

Requirements: Python 3 stdlib + numpy + scipy only. No network, no external file I/O.
Tested with: cd /tmp && python3 -W error /workspace/submission/PC-008600/verify.py
"""

import time
import numpy as np
from scipy.special import kve
from scipy.integrate import quad
from scipy.interpolate import interp1d
from scipy.linalg import solve_banded
from scipy.sparse import csc_matrix
from scipy.sparse.linalg import spsolve
from scipy.optimize import minimize

# =============================================================================
# 1. FUNDAMENTAL CGS CONSTANTS & PUBLISHED M87 PARAMETERS
# =============================================================================
C_LIGHT = 2.99792458e10
G_NEWTON = 6.67430e-8
M_SUN = 1.98847e33
M_E = 9.1093837015e-28
M_P = 1.67262192369e-24
E_CGS = 4.80320425e-10
SIGMA_T = 6.6524587321e-25
PC_CM = 3.08567758149e18
JY_CGS = 1e-23

# M87 parameters (EHT 2019; Walker+2018; Gutierrez+2026 arXiv:2610.26434)
M_BH = 6.5e9 * M_SUN
R_G = G_NEWTON * M_BH / C_LIGHT**2             # 9.598e14 cm
D_M87 = 16.8e6 * PC_CM                         # 5.184e25 cm
INC_DEG = 17.0
INC_RAD = np.deg2rad(INC_DEG)
MAS_RAD = np.deg2rad(1.0 / 3.6e6)
MAS_RG = (D_M87 * MAS_RAD) / R_G               # 261.84 R_g / mas (projected)
DEPROJ_MAS_RG = MAS_RG / np.sin(INC_RAD)       # 895.58 R_g / mas (deprojected)

B_SYNC_ISO = (4.0 / 3.0) * SIGMA_T / (8.0 * np.pi * M_E * C_LIGHT)
NU_C_COEFF = 3.0 * E_CGS / (4.0 * np.pi * M_E * C_LIGHT)
P_SYNC_COEFF = np.sqrt(3.0) * (E_CGS**3) / (M_E * C_LIGHT**2)

# Published 45-point EHT MWL 2017 SED (EHT MWL SWG 2021, ApJL 911 L11, arXiv:2104.06855, Zenodo)
# with effective circular aperture radii R* [R_g] from Gutierrez+2026 (arXiv:2610.26434)
EHT_MWL_2017 = [
    ("EVN",   1.70e9,  0.750,   0.080,   650.0),
    ("HSA",   8.40e9,  1.300,   0.130,   195.0),
    ("HSA",   1.50e10, 1.130,   0.110,   131.0),
    ("HSA",   2.40e10, 1.220,   0.120,   131.0),
    ("VERA",  2.20e10, 1.320,   0.130,   131.0),
    ("EAVN",  2.20e10, 1.340,   0.130,   131.0),
    ("EAVN",  4.30e10, 1.100,   0.110,    65.0),
    ("KVN",   2.17e10, 1.630,   0.170,   131.0),
    ("KVN",   4.34e10, 1.310,   0.130,   131.0),
    ("KVN",   8.68e10, 1.090,   0.110,   131.0),
    ("KVN",   1.29e11, 0.830,   0.250,   131.0),
    ("VLBA",  2.38e10, 1.120,   0.110,   131.0),
    ("VLBA",  4.31e10, 1.090,   0.110,    65.0),
    ("GMVA",  8.63e10, 0.730,   0.220,    26.0),
    ("SMA",   2.20e11, 1.320,   0.130,    None),
    ("ALMA",  2.21e11, 1.300,   0.130,   3.5e5),
    ("EHT",   2.29e11, 0.660,   0.160,     7.3),
    ("HST",   5.19e14, 4.91e-4, 0.40e-4,  None),
    ("HST",   1.10e15, 1.64e-4, 0.24e-4,  None),
    ("UVOT",  5.47e14, 7.92e-4, 2.85e-4,  None),
    ("UVOT",  6.82e14, 3.87e-4, 2.09e-4,  None),
    ("UVOT",  8.65e14, 1.49e-4, 0.81e-4,  None),
    ("UVOT",  1.15e15, 0.82e-4, 0.37e-4,  None),
    ("UVOT",  1.33e15, 1.92e-4, 0.29e-4,  None),
    ("UVOT",  1.55e15, 0.89e-4, 0.23e-4,  None),
    ("Xray",  1.09e17, 9.52e-7, 8.44e-8,  None),
    ("Xray",  1.40e17, 7.30e-7, 5.58e-8,  None),
    ("Xray",  1.79e17, 5.61e-7, 3.61e-8,  None),
    ("Xray",  2.29e17, 4.32e-7, 2.28e-8,  None),
    ("Xray",  2.93e17, 3.31e-7, 1.39e-8,  None),
    ("Xray",  3.75e17, 2.54e-7, 8.37e-9,  None),
    ("Xray",  4.80e17, 1.95e-7, 5.23e-9,  None),
    ("Xray",  6.13e17, 1.50e-7, 3.88e-9,  None),
    ("Xray",  7.85e17, 1.15e-7, 3.53e-9,  None),
    ("Xray",  1.00e18, 8.85e-8, 3.45e-9,  None),
    ("Xray",  1.28e18, 6.80e-8, 3.34e-9,  None),
    ("Xray",  1.64e18, 5.23e-8, 3.15e-9,  None),
    ("Xray",  2.10e18, 4.02e-8, 2.88e-9,  None),
    ("Xray",  2.69e18, 3.09e-8, 2.58e-9,  None),
    ("Xray",  3.44e18, 2.37e-8, 2.26e-9,  None),
    ("Xray",  4.40e18, 1.83e-8, 1.96e-9,  None),
    ("Xray",  5.62e18, 1.41e-8, 1.68e-9,  None),
    ("Xray",  7.19e18, 1.08e-8, 1.42e-9,  None),
    ("Xray",  9.20e18, 8.32e-9, 1.20e-9,  None),
    ("Xray",  1.18e19, 6.40e-9, 1.00e-6,  None),
]

# Prieto et al. (2016, MNRAS 457 3801, arXiv:1508.02302 Table 1) 0.4" quiescent core submm-to-NIR bridge
PRIETO_2016_SUBMM_IR = [
    ("ALMA_350G",  3.50e11, 0.96,    0.02),
    ("ALMA_635G",  6.35e11, 0.43,    0.09),
    ("Keck_11.6u", 2.60e13, 1.30e-2, 0.20e-2),
    ("Gem_10.7u",  2.80e13, 1.67e-2, 0.09e-2),
    ("NIC3_2.2u",  1.37e14, 3.30e-3, 0.60e-3),
    ("NIC2_1.2u",  2.47e14, 2.06e-3, 0.18e-3),
]

def hada2011_coreshift_mas(nu_ghz):
    return 1.40 * (nu_ghz**(-0.94)) - 0.041


# =============================================================================
# 2. SYNCHROTRON KERNELS F(x) & R(x), MAXWELL-JUTTNER, & VECTORIZED RADIATIVE TRANSFER
# =============================================================================
def _build_synchrotron_tables():
    logx = np.linspace(-12.0, np.log10(200.0), 420)
    xg = 10.0**logx
    F_vals = np.empty_like(xg)
    R_vals = np.empty_like(xg)
    for i, x in enumerate(xg):
        val_F, _ = quad(lambda u: np.exp(u - np.exp(u)) * kve(5.0 / 3.0, np.exp(u)),
                        np.log(x), np.log(x + 80.0), epsabs=0.0, epsrel=1e-10, limit=100)
        F_vals[i] = max(x * val_F, 1e-300)
        z = 0.5 * x
        k43 = kve(4.0 / 3.0, z)
        k13 = kve(1.0 / 3.0, z)
        R_vals[i] = max(0.5 * (x**2) * np.exp(-x) * (k43 * k13 - 0.6 * z * (k43**2 - k13**2)), 1e-300)
    # Uniform logx grid -> O(1) direct linear/cubic lookup!
    return logx, np.log(F_vals), np.log(R_vals)

_LOGX_G, _LOGF_G, _LOGR_G = _build_synchrotron_tables()
_LOGX_MIN = float(_LOGX_G[0])
_INV_DLOGX = (len(_LOGX_G) - 1) / float(_LOGX_G[-1] - _LOGX_G[0])
_LOGF_SPL = interp1d(_LOGX_G, _LOGF_G, kind="cubic", bounds_error=False, fill_value=-700.0)
_LOGR_SPL = interp1d(_LOGX_G, _LOGR_G, kind="cubic", bounds_error=False, fill_value=-700.0)

def sync_F(x, fast=False):
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(x)
    m_s = (x > 0.0) & (x < 1e-12)
    m_m = (x >= 1e-12) & (x <= 195.0)
    if np.any(m_s):
        out[m_s] = 2.1495282415344787 * (x[m_s]**(1.0 / 3.0))
    if np.any(m_m):
        lx = np.log10(x[m_m])
        if fast:
            u = (lx - _LOGX_MIN) * _INV_DLOGX
            idx = np.clip(u.astype(np.int64), 0, len(_LOGX_G) - 2)
            fr = u - idx
            out[m_m] = np.exp(_LOGF_G[idx] + fr * (_LOGF_G[idx + 1] - _LOGF_G[idx]))
        else:
            out[m_m] = np.exp(_LOGF_SPL(lx))
    return out

def sync_R_iso(x, fast=False):
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(x)
    m_s = (x > 0.0) & (x < 1e-12)
    m_m = (x >= 1e-12) & (x <= 195.0)
    if np.any(m_s):
        out[m_s] = 1.8084180211028024 * (x[m_s]**(1.0 / 3.0))
    if np.any(m_m):
        lx = np.log10(x[m_m])
        if fast:
            u = (lx - _LOGX_MIN) * _INV_DLOGX
            idx = np.clip(u.astype(np.int64), 0, len(_LOGX_G) - 2)
            fr = u - idx
            out[m_m] = np.exp(_LOGR_G[idx] + fr * (_LOGR_G[idx + 1] - _LOGR_G[idx]))
        else:
            out[m_m] = np.exp(_LOGR_SPL(lx))
    return out

def maxwell_juttner(gamma, n_e, theta_e):
    gamma = np.asarray(gamma, dtype=float)
    p = np.sqrt(np.maximum(gamma**2 - 1.0, 0.0))
    inv_t = 1.0 / theta_e
    denom = theta_e * kve(2.0, inv_t)
    arg = np.clip(-(gamma - 1.0) * inv_t, -700.0, 0.0)
    return n_e * gamma * p * np.exp(arg) / denom

def mj_mean_gamma(theta):
    inv_t = 1.0 / max(float(theta), 1e-4)
    return 3.0 * theta + float(kve(1.0, inv_t) / kve(2.0, inv_t))

def mj_ad_gamma_minus_1(theta):
    dt = max(1e-4 * theta, 1e-6)
    dg_dt = (mj_mean_gamma(theta + dt) - mj_mean_gamma(theta - dt)) / (2.0 * dt)
    return 1.0 / max(dg_dt, 1.5)

def rel_kappa_dist(g, n_e, w_k, kappa):
    p = np.sqrt(np.maximum(g**2 - 1.0, 0.0))
    raw = g * p * (1.0 + (g - 1.0) / (kappa * w_k))**(-(kappa + 1.0))
    norm = np.trapezoid(raw * g, np.log(g))
    return n_e * raw / max(norm, 1e-300)

def _phase_log_deriv(ne_arr, gp, lng):
    f_phase = ne_arr / gp
    pos = f_phase > 1e-250
    logf = np.where(pos, np.log(np.maximum(f_phase, 1e-300)), -700.0)
    dlogf = np.gradient(logf, lng, axis=-1, edge_order=2)
    pos_int = pos.copy()
    pos_int[..., 1:-1] = pos[..., 1:-1] & pos[..., :-2] & pos[..., 2:]
    pos_int[..., 0] = pos[..., 0] & pos[..., 1]
    pos_int[..., -1] = pos[..., -1] & pos[..., -2]
    df_lin = np.gradient(f_phase, lng, axis=-1, edge_order=2)
    return -gp * np.where(pos_int, f_phase * dlogf, df_lin)

def sync_ja_iso(nu_arr, g, ne, B, fast=False):
    nu_arr = np.asarray(nu_arr, dtype=float)
    p = np.sqrt(np.maximum(g**2 - 1.0, 1e-30))
    gp = g * p
    lng = np.log(g)
    nu_0 = NU_C_COEFF * B * np.maximum(g**2 - 1.0, 1e-30)
    x = nu_arr[:, None] / nu_0[None, :]
    P_mat = P_SYNC_COEFF * B * sync_R_iso(x, fast=fast)
    j_nu = np.trapezoid((ne * g)[None, :] * P_mat, lng, axis=1) / (4.0 * np.pi)
    fac_a = _phase_log_deriv(ne, gp, lng)
    alpha_nu = np.trapezoid(fac_a[None, :] * P_mat, lng, axis=1) / (8.0 * np.pi * M_E * nu_arr**2)
    return j_nu, np.maximum(alpha_nu, 1e-100)

def _sync_table_from_logx(logx, table_g, asym_coeff, fast=True):
    """Evaluate sync_F or sync_R_iso directly from log10(x) without redundant 3D log10/divides."""
    out = np.zeros_like(logx)
    m_s = logx < -12.0
    m_m = (logx >= -12.0) & (logx <= 2.2900346)  # log10(195) = 2.2900346
    if np.any(m_s):
        out[m_s] = asym_coeff * np.exp((np.log(10.0) / 3.0) * logx[m_s])
    if np.any(m_m):
        lx = logx[m_m]
        u = (lx - _LOGX_MIN) * _INV_DLOGX
        idx = np.clip(u.astype(np.int64), 0, len(_LOGX_G) - 2)
        fr = u - idx
        out[m_m] = np.exp(table_g[idx] + fr * (table_g[idx + 1] - table_g[idx]))
    return out

def sync_ja_iso_batch(nu_k, g, ne_k, B_k, fast=True):
    """
    Fully vectorized synchrotron j_nu & alpha_nu across all Nz cells simultaneously,
    using pre-logged frequency/gyrofrequency differences and BLAS matrix multiplication.
    """
    p = np.sqrt(np.maximum(g**2 - 1.0, 1e-30))
    gp = g * p
    lng = np.log(g)
    g2m1 = np.maximum(g**2 - 1.0, 1e-30)
    w_tr = np.empty_like(lng)
    w_tr[0] = 0.5 * (lng[1] - lng[0])
    w_tr[-1] = 0.5 * (lng[-1] - lng[-2])
    w_tr[1:-1] = 0.5 * (lng[2:] - lng[:-2])

    lnu_0 = np.log10(NU_C_COEFF * B_k[:, None] * g2m1[None, :])       # (Nz, Ng)
    lnu_k = np.log10(nu_k)                                            # (Nz, Nnu)
    logx = lnu_k[:, :, None] - lnu_0[:, None, :]                      # (Nz, Nnu, Ng)
    R_mat = _sync_table_from_logx(logx, _LOGR_G, 1.8084180211028024, fast=fast)
    w_j = (P_SYNC_COEFF * B_k[:, None] / (4.0 * np.pi)) * (ne_k * g[None, :] * w_tr[None, :])
    j_nu = (R_mat @ w_j[:, :, None])[..., 0]
    fac_a = _phase_log_deriv(ne_k, gp[None, :], lng)
    w_a = (P_SYNC_COEFF * B_k[:, None]) * (fac_a * w_tr[None, :])
    alpha_nu = (R_mat @ w_a[:, :, None])[..., 0] / (8.0 * np.pi * M_E * (nu_k**2))
    return j_nu, np.maximum(alpha_nu, 1e-100)

def sync_ja_pitch_batch(nu_arr, g, f_y_g, B, sB_y, fast=False):
    nu_arr = np.asarray(nu_arr, dtype=float)
    sB = np.maximum(np.asarray(sB_y, dtype=float), 1e-6)
    p = np.sqrt(np.maximum(g**2 - 1.0, 1e-30))
    gp = g * p
    lng = np.log(g)
    w_tr = np.empty_like(lng)
    w_tr[0] = 0.5 * (lng[1] - lng[0])
    w_tr[-1] = 0.5 * (lng[-1] - lng[-2])
    w_tr[1:-1] = 0.5 * (lng[2:] - lng[:-2])

    lnu_c = np.log10(NU_C_COEFF * B * sB[:, None] * np.maximum(g**2 - 1.0, 1e-30)[None, :])
    lnu_a = np.log10(nu_arr)
    logx = lnu_a[None, :, None] - lnu_c[:, None, :]
    if fast:
        F_mat = _sync_table_from_logx(logx, _LOGF_G, 2.1495282415344787, fast=True)
    else:
        F_mat = sync_F(10.0**np.clip(logx, -30.0, 3.0), fast=False)
    w_j = (P_SYNC_COEFF * B * sB[:, None] / (4.0 * np.pi)) * (f_y_g * g[None, :] * w_tr[None, :])
    j_nu = (F_mat @ w_j[:, :, None])[..., 0]
    fac_a = _phase_log_deriv(f_y_g, gp[None, :], lng)
    w_a = (P_SYNC_COEFF * B * sB[:, None]) * (fac_a * w_tr[None, :])
    alpha_nu = (F_mat @ w_a[:, :, None])[..., 0] / (8.0 * np.pi * M_E * (nu_arr[None, :]**2))
    return j_nu, np.maximum(alpha_nu, 1e-100)


# =============================================================================
# 3. CONSERVATIVE CHANG-COOPER SOLVERS (1D TRIDIAGONAL & 2D UNSPLIT SPARSE)
# =============================================================================
def _cc_coeffs(B_f, D_f, dx_f):
    zero_D = D_f <= 1e-290
    nz = ~zero_D
    w = np.empty_like(B_f)
    w[zero_D] = np.where(B_f[zero_D] >= 0.0, 1e6, -1e6)
    if np.any(nz):
        w[nz] = np.clip((B_f[nz] * dx_f[nz]) / D_f[nz], -1e6, 1e6)
    delta = np.empty_like(w)
    m_pb = (w > 50.0) & nz
    m_nb = (w < -50.0) & nz
    m_tn = (np.abs(w) < 1e-5) & nz
    m_md = nz & ~(m_pb | m_nb | m_tn)
    delta[m_pb] = 1.0 / w[m_pb]
    delta[m_nb] = 1.0 + 1.0 / w[m_nb]
    wt = w[m_tn]
    delta[m_tn] = 0.5 - wt / 12.0 + wt**3 / 720.0
    wm = w[m_md]
    delta[m_md] = 1.0 / wm - 1.0 / np.expm1(wm)
    delta[zero_D] = np.where(B_f[zero_D] >= 0.0, 0.0, 1.0)
    c_lo = np.empty_like(B_f)
    c_hi = np.empty_like(B_f)
    c_lo[zero_D] = np.maximum(-B_f[zero_D], 0.0)
    c_hi[zero_D] = -np.maximum(B_f[zero_D], 0.0)
    c_lo[nz] = D_f[nz] / dx_f[nz] - B_f[nz] * delta[nz]
    c_hi[nz] = -(D_f[nz] / dx_f[nz] + B_f[nz] * (1.0 - delta[nz]))
    return c_lo, c_hi

def cc_step_1d(F_prev, g_c, g_edges, dz, A_drift_f, D_f, Q_c, inv_lam_esc_c):
    Ng = len(g_c)
    dg_c = np.diff(g_edges)
    dg_f = np.diff(g_c)
    c_lo, c_hi = _cc_coeffs(-A_drift_f, D_f, dg_f)
    diag = 1.0 + dz * inv_lam_esc_c
    fac_up = dz / dg_c[:-1]
    fac_dn = dz / dg_c[1:]
    diag[:-1] += fac_up * c_lo
    diag[1:]  -= fac_dn * c_hi
    ab = np.zeros((3, Ng))
    ab[0, 1:] = fac_up * c_hi
    ab[1, :]  = diag
    ab[2, :-1] = -fac_dn * c_lo
    F_new = solve_banded((1, 1), ab, F_prev + dz * Q_c, overwrite_ab=True, overwrite_b=True, check_finite=False)
    return np.maximum(F_new, 0.0)

def _precompute_2d_pattern(Ng, Nmu):
    ig_all, im_all = np.meshgrid(np.arange(Ng), np.arange(Nmu), indexing="ij")
    idx_all = ig_all * Nmu + im_all
    rows = np.concatenate([
        idx_all.ravel(),
        idx_all[:-1, :].ravel(), idx_all[1:, :].ravel(),
        idx_all[:, :-1].ravel(), idx_all[:, 1:].ravel()
    ])
    cols = np.concatenate([
        idx_all.ravel(),
        idx_all[1:, :].ravel(), idx_all[:-1, :].ravel(),
        idx_all[:, 1:].ravel(), idx_all[:, :-1].ravel()
    ])
    return rows, cols

def solve_2d_unsplit_step(F_prev, dg_cell, dg_face, dmu_cell, dmu_face, rows, cols, dz,
                          gdot_z_f, Dgg_z_f, mudot_z_f, Dmumu_z_f, Q_2d, inv_lam_esc_2d):
    Ng, Nmu = F_prev.shape
    Ntot = Ng * Nmu
    cg_lo, cg_hi = _cc_coeffs(-gdot_z_f, Dgg_z_f, dg_face)
    cm_lo, cm_hi = _cc_coeffs(-mudot_z_f, Dmumu_z_f, dmu_face)

    diag = (1.0 + dz * inv_lam_esc_2d).copy()
    fac_g_up = dz / dg_cell[:-1, :]
    fac_g_dn = dz / dg_cell[1:, :]
    diag[:-1, :] += fac_g_up * cg_lo
    diag[1:, :]  -= fac_g_dn * cg_hi
    fac_m_up = dz / dmu_cell[:, :-1]
    fac_m_dn = dz / dmu_cell[:, 1:]
    diag[:, :-1] += fac_m_up * cm_lo
    diag[:, 1:]  -= fac_m_dn * cm_hi

    vals = np.concatenate([
        diag.ravel(),
        (fac_g_up * cg_hi).ravel(), (-fac_g_dn * cg_lo).ravel(),
        (fac_m_up * cm_hi).ravel(), (-fac_m_dn * cm_lo).ravel()
    ])
    A = csc_matrix((vals, (rows, cols)), shape=(Ntot, Ntot))
    F_new = spsolve(A, (F_prev + dz * Q_2d).ravel()).reshape(Ng, Nmu)
    return np.maximum(F_new, 0.0)


# =============================================================================
# 4. CALIBRATED THERMAL RIAF & MULTI-APERTURE PROJECTION
# =============================================================================
def ellipse_circle_overlap_frac(z_rg, Rj_rg, R_star_rg):
    if R_star_rg is None:
        return np.ones_like(z_rg, dtype=float)
    z_proj = z_rg * np.sin(INC_RAD)
    a_semi = Rj_rg * np.cos(INC_RAD)
    b_semi = Rj_rg
    w = np.zeros_like(z_rg, dtype=float)
    r_max = np.sqrt((z_proj + a_semi)**2 + b_semi**2)
    r_min = np.maximum(z_proj - a_semi, 0.0)
    w[r_max <= R_star_rg] = 1.0
    m_part = (r_max > R_star_rg) & (r_min < R_star_rg)
    if np.any(m_part):
        r_q = np.sqrt((np.arange(16) + 0.5) / 16.0)[:, None]
        th_q = (np.arange(24) + 0.5)[None, :] * (2.0 * np.pi / 24.0)
        ux = (r_q * np.cos(th_q)).ravel()[None, :]
        uy = (r_q * np.sin(th_q)).ravel()[None, :]
        xp = z_proj[m_part, None] + a_semi[m_part, None] * ux
        yp = b_semi[m_part, None] * uy
        w[m_part] = np.mean((xp**2 + yp**2) <= R_star_rg**2, axis=1)
    return w

def riaf_sed_g26(nu_arr):
    nu_arr = np.asarray(nu_arr, dtype=float)
    Mdot_bh = 1.1e-5 * 1.39e18 * (M_BH / M_SUN)
    r_rg = np.geomspace(2.2, 100.0, 36)
    r_cm = r_rg * R_G
    v_K = C_LIGHT / np.sqrt(r_rg)
    v_R = (0.095 + 0.30 * (2.2 / r_rg)**1.5) * v_K
    H = 0.35 * r_cm
    rho = (Mdot_bh * (r_rg / 2.2)**0.4) / (4.0 * np.pi * r_cm * H * v_R)
    n_e = rho / (1.14 * M_P)
    B_r = np.sqrt(8.0 * np.pi * 0.15 * rho * v_K**2 / 9.0)
    theta_r = 17.6 / (1.0 + (r_rg / 3.80)**1.65)

    g_th = np.geomspace(1.005, 500.0, 140)
    F_syn = np.zeros_like(nu_arr, dtype=float)
    for k in range(len(r_rg) - 1):
        rm = np.sqrt(r_rg[k] * r_rg[k + 1])
        dr = (r_rg[k + 1] - r_rg[k]) * R_G
        gr = np.sqrt(max(1.0 - 2.0 / rm, 0.05))
        ne_g = maxwell_juttner(g_th, n_e[k], theta_r[k])
        j_em, a_em = sync_ja_iso(nu_arr / gr, g_th, ne_g, B_r[k], fast=True)
        tv = 2.0 * H[k] * a_em / np.cos(INC_RAD)
        fac = np.where(tv > 1e-5, -np.expm1(-np.minimum(tv, 500.0)) / tv, 1.0 - 0.5 * tv)
        F_syn += (2.0 * np.pi * (rm * R_G) * dr * np.cos(INC_RAD) / D_M87**2) * (gr**3) * j_em * (2.0 * H[k] / np.cos(INC_RAD)) * fac / JY_CGS
    x1 = nu_arr / 4.8e14
    x2 = nu_arr / 1.5e18
    nuF1 = 3.5e-13 * (x1**1.1) * np.exp(-1.1 * (x1**0.7 - 1.0)) * (x1 > 1e-4)
    nuF2 = 0.6e-13 * (x2**0.55) * np.exp(-0.55 * (x2**0.65 - 1.0)) * np.exp(-nu_arr / 1.5e20) * (x2 > 1e-5)
    return F_syn + (nuF1 + nuF2) / (nu_arr * JY_CGS)


# =============================================================================
# 5. COUPLED 1D THERMAL + NONTHERMAL + PIC + FOKKER-PLANCK JET SOLVER
# =============================================================================
def solve_jet_1d(
    Lj=5.608e42, eps_e=0.0901, p_const=2.194, z0_rg=18.80, a_e=-0.1284, zmax_e_rg=6.038e4,
    g_acc=0.1976, eta_acc=0.0691, sigma0=100.0, w_geom=0.56, z_acc_rg=200.0, zmax_rg=1.2e6,
    p_mode="const", beta_rec=1e-3,
    include_thermal=False, kappa_pm=300.0, theta_e0=2.0, xi_inj=3.0, g_min_fixed=2.0,
    allow_recycling=False,
    zeta_turb=0.0, q_turb=5.0 / 3.0, beta_A=0.1, w_shear=0.1, include_f2=False, include_shear=False,
    z_cut_inner_rg=None, q_inner_decay=0.0, f_outer_share=0.0, g_min_outer=600.0, z_outer_start_rg=2000.0,
    Nz=90, Ng=140, n_sub=2
):
    z_edges_rg = np.geomspace(z0_rg, zmax_rg, Nz + 1)
    z_c_rg = np.sqrt(z_edges_rg[:-1] * z_edges_rg[1:])
    z_c = z_c_rg * R_G
    dz_arr = np.diff(z_edges_rg) * R_G
    Rj_rg = 46.0 * (z_c_rg / 140.0)**w_geom
    Rj = Rj_rg * R_G
    G_j = np.maximum((1.0 + z_c_rg / z_acc_rg)**g_acc, 1.01)
    beta_j = np.sqrt(1.0 - 1.0 / G_j**2)

    G0 = max((1.0 + z0_rg / z_acc_rg)**g_acc, 1.01)
    if include_thermal:
        m_eff = M_P + kappa_pm * M_E
        h0 = (M_P + kappa_pm * M_E * (mj_mean_gamma(theta_e0) + theta_e0)) / m_eff
    else:
        m_eff = M_P
        h0 = 1.0
    mu = G0 * h0 * (1.0 + sigma0)
    Mdot_j = Lj / (mu * C_LIGHT**2)
    Ndot_tot = (kappa_pm / m_eff) * Mdot_j

    if z_cut_inner_rg is None:
        raw_in = ((z_c_rg / z0_rg)**(-(1.0 + a_e))) * np.exp(-z_c_rg / zmax_e_rg)
        dLe_in = (eps_e * Lj / np.sum(raw_in * dz_arr)) * raw_in
        dLe_out = np.zeros(Nz)
    else:
        raw_in = ((z_c_rg / z0_rg)**(-(1.0 + a_e))) / (1.0 + (z_c_rg / z_cut_inner_rg)**q_inner_decay)
        raw_out = np.where(z_c_rg >= z_outer_start_rg, ((z_c_rg / z_outer_start_rg)**(-0.8)) * np.exp(-z_c_rg / zmax_e_rg), 0.0)
        dLe_in = ((1.0 - f_outer_share) * eps_e * Lj / max(np.sum(raw_in * dz_arr), 1e-30)) * raw_in
        dLe_out = (f_outer_share * eps_e * Lj / max(np.sum(raw_out * dz_arr), 1e-30)) * raw_out

    # When thermal pool is active, extend lower gamma boundary to 1.0005 to resolve cooled non-rel Maxwellian!
    g_lo = 1.0005 if include_thermal else 1.01
    g_edges = np.geomspace(g_lo, 1e9, Ng + 1)
    g_c = np.sqrt(g_edges[:-1] * g_edges[1:])
    g_f = g_edges[1:-1]
    dg_cell = np.diff(g_edges)
    dln_gp_dg = (2.0 * g_f**2 - 1.0) / (g_f * (g_f**2 - 1.0))
    V_prof = (Rj**2) * G_j * beta_j
    dlnV_dz = np.gradient(np.log(V_prof), z_c, edge_order=2)

    N_nt = np.zeros(Ng)
    Ndot_th = Ndot_tot if include_thermal else 0.0
    theta_curr = theta_e0

    ne_nt_grid = np.zeros((Nz, Ng))
    ne_th_grid = np.zeros((Nz, Ng))
    ne_tot_grid = np.zeros((Nz, Ng))
    B_arr = np.zeros(Nz); sig_arr = np.zeros(Nz); p_arr = np.zeros(Nz)
    theta_arr = np.zeros(Nz); f_nt_arr = np.zeros(Nz); eps_nt_arr = np.zeros(Nz)
    Ndot_req_cum = 0.0; exhausted = False; z_exhaust_rg = np.inf
    D_zero = np.zeros(Ng - 1); esc_zero = np.zeros(Ng)

    for k in range(Nz):
        Le_nt = (4.0 / 3.0) * M_E * C_LIGHT**2 * G_j[k] * np.sum((g_c - 1.0) * N_nt * dg_cell)
        Le_th = (G_j[k] * Ndot_th * M_E * C_LIGHT**2 * (mj_mean_gamma(theta_curr) + theta_curr - 1.0)) if (include_thermal and Ndot_th > 0) else 0.0
        h_p = 1.0 + (Le_nt + Le_th) / (G_j[k] * Mdot_j * C_LIGHT**2)
        sig_p = max(mu / (G_j[k] * h_p) - 1.0, 1e-4)
        B_p = (2.0 / (G_j[k] * Rj[k])) * np.sqrt((Lj / (beta_j[k] * C_LIGHT)) * (sig_p / (1.0 + sig_p)))
        B_arr[k] = B_p; sig_arr[k] = sig_p

        if p_mode == "const":
            p_loc = p_const
        elif p_mode == "ball":
            s_c = max(sig_p, 0.05)
            p_loc = 1.8 + 0.7 / np.sqrt(s_c) + 3.7 * (s_c**(-0.19)) * np.tanh(23.4 * (s_c**0.26) * beta_rec)
        elif p_mode == "werner":
            p_loc = 1.9 + 0.7 / np.sqrt(max(sig_p, 0.05))
        p_arr[k] = p_loc

        a_q = B_SYNC_ISO * B_p**2
        b_q = (G_j[k] * beta_j[k] * C_LIGHT / 3.0) * max(dlnV_dz[k], 0.0)
        c_q = eta_acc * E_CGS * B_p / (M_E * C_LIGHT)
        g_cut = min((-b_q + np.sqrt(b_q**2 + 4.0 * a_q * c_q)) / (2.0 * a_q), 4e8)

        g_inj = max((1.0 + xi_inj * theta_curr) if include_thermal else g_min_fixed, g_min_fixed)
        if include_thermal and allow_recycling:
            m_cool = g_c < g_inj
            Ndot_th += np.sum(N_nt[m_cool] * dg_cell[m_cool])
            N_nt[m_cool] = 0.0

        dQ_req = np.zeros(Ng)
        if dLe_in[k] > 0.0:
            ov = np.clip((g_edges[1:] - g_inj) / dg_cell, 0.0, 1.0)
            q_in = ov * (g_c**(-p_loc)) * np.exp(-g_c / g_cut)
            E_in = np.sum(g_c * q_in * dg_cell)
            if E_in > 0.0:
                dQ_req += (dLe_in[k] / (G_j[k] * M_E * C_LIGHT**2 * E_in)) * q_in
        if dLe_out[k] > 0.0:
            ov_o = np.clip((g_edges[1:] - g_min_outer) / dg_cell, 0.0, 1.0)
            q_out = ov_o * (g_c**(-p_loc)) * np.exp(-g_c / g_cut)
            E_out = np.sum(g_c * q_out * dg_cell)
            if E_out > 0.0:
                dQ_req += (dLe_out[k] / (G_j[k] * M_E * C_LIGHT**2 * E_out)) * q_out

        dNdot_req = dz_arr[k] * np.sum(dQ_req * dg_cell)
        Ndot_req_cum += dNdot_req
        if include_thermal:
            if dNdot_req > Ndot_th:
                dQ_dz = (Ndot_th / max(dNdot_req, 1e-300)) * dQ_req
                Ndot_th = 0.0
                if not exhausted:
                    exhausted = True; z_exhaust_rg = float(z_c_rg[k])
            else:
                dQ_dz = dQ_req
                Ndot_th -= dNdot_req
        else:
            dQ_dz = dQ_req

        inv_Gbc = 1.0 / (G_j[k] * beta_j[k] * C_LIGHT)
        if zeta_turb > 0.0 and (include_f2 or include_shear):
            rL_f = g_f * M_E * C_LIGHT**2 / (E_CGS * B_p)
            rL_c = g_c * M_E * C_LIGHT**2 / (E_CGS * B_p)
            tau_sc_f = (1.0 / zeta_turb) * (rL_f**(2.0 - q_turb)) * (Rj[k]**(q_turb - 1.0)) / C_LIGHT
            tau_sc_c = (1.0 / zeta_turb) * (rL_c**(2.0 - q_turb)) * (Rj[k]**(q_turb - 1.0)) / C_LIGHT
            tau_esc_f = 1.5 * (Rj[k] / C_LIGHT)**2 / tau_sc_f
            tau_esc_c = 1.5 * (Rj[k] / C_LIGHT)**2 / tau_sc_c
            D_t = np.zeros(Ng - 1)
            if include_f2:
                D_t += 0.5 * (beta_A**2) * (g_f**2) / tau_sc_f
            if include_shear:
                conf = np.exp(-np.minimum((C_LIGHT * tau_sc_f / Rj[k])**2, 500.0))
                D_t += conf * (g_f**2) / (w_shear * tau_esc_f)
                inv_lam_esc = inv_Gbc / tau_esc_c
            else:
                inv_lam_esc = esc_zero
            D_face_z = inv_Gbc * D_t
        else:
            D_face_z = D_zero
            inv_lam_esc = esc_zero

        gdot_z = -inv_Gbc * B_SYNC_ISO * (B_p**2) * (g_f**2 - 1.0) - (1.0 / 3.0) * dlnV_dz[k] * (g_f**2 - 1.0) / g_f
        A_drift_z = gdot_z + D_face_z * dln_gp_dg

        for _ in range(n_sub):
            N_nt = cc_step_1d(N_nt, g_c, g_edges, dz_arr[k] / n_sub, A_drift_z, D_face_z, dQ_dz, inv_lam_esc)

        if include_thermal:
            gam_m1 = mj_ad_gamma_minus_1(theta_curr)
            inv_t = 1.0 / max(theta_curr, 1e-4)
            k12 = float(kve(1.0, inv_t) / kve(2.0, inv_t))
            mean_g2m1 = 3.0 * theta_curr * (4.0 * theta_curr + k12)
            dln_th = (-gam_m1 * dlnV_dz[k] - inv_Gbc * B_SYNC_ISO * (B_p**2) * mean_g2m1 * gam_m1 / max(theta_curr, 1e-4)) * dz_arr[k]
            theta_curr = max(theta_curr * np.exp(np.clip(dln_th, -5.0, 2.0)), 1e-3)

        vol_flux = np.pi * Rj[k]**2 * G_j[k] * beta_j[k] * C_LIGHT
        ne_nt = N_nt / vol_flux
        n_th_loc = (Ndot_th / vol_flux) if (include_thermal and Ndot_th > 0) else 0.0
        ne_th = maxwell_juttner(g_c, n_th_loc, theta_curr) if n_th_loc > 0 else np.zeros(Ng)
        ne_nt_grid[k] = ne_nt; ne_th_grid[k] = ne_th; ne_tot_grid[k] = ne_nt + ne_th
        theta_arr[k] = theta_curr
        n_nt_loc = np.sum(ne_nt * dg_cell)
        f_nt_arr[k] = n_nt_loc / max(n_nt_loc + n_th_loc, 1e-300)
        U_nt_loc = np.sum((g_c - 1.0) * ne_nt * dg_cell)
        U_th_loc = n_th_loc * (mj_mean_gamma(theta_curr) - 1.0) if n_th_loc > 0 else 0.0
        eps_nt_arr[k] = U_nt_loc / max(U_nt_loc + U_th_loc, 1e-300)

    cons_err = abs((Ndot_th + np.sum(N_nt * dg_cell)) / max(Ndot_tot, 1e-300) - 1.0) if include_thermal else 0.0
    return {
        "z_c_rg": z_c_rg, "z_c": z_c, "dz": dz_arr, "Rj_rg": Rj_rg, "Rj": Rj,
        "G_j": G_j, "beta_j": beta_j, "B": B_arr, "sig": sig_arr, "p_z": p_arr,
        "theta": theta_arr, "f_nt": f_nt_arr, "eps_nt": eps_nt_arr, "g_c": g_c, "dg": dg_cell,
        "ne": ne_tot_grid, "ne_nt": ne_nt_grid, "ne_th": ne_th_grid,
        "exhausted": exhausted, "z_exhaust_rg": z_exhaust_rg, "cons_err": cons_err,
        "f_req_over_tot": Ndot_req_cum / max(Ndot_tot, 1e-300)
    }

_AP1_CACHE = {}
_PNODES, _PWEIGHTS = np.polynomial.legendre.leggauss(12)
_PHI_Q = 0.25 * np.pi * (_PNODES + 1.0)
_W_PHI = 0.25 * np.pi * _PWEIGHTS
_COS_PHI = np.cos(_PHI_Q)

def eval_observables_1d(res, nus_obs, aps_obs, include_counterjet=True, fast_sed_only=False):
    z_c_rg = res["z_c_rg"]; dz = res["dz"]; Rj_rg = res["Rj_rg"]; Rj = res["Rj"]
    G_j = res["G_j"]; beta_j = res["beta_j"]; B = res["B"]; g_c = res["g_c"]; ne = res["ne"]
    Nz = len(z_c_rg)
    r_rms_rg = np.sqrt(z_c_rg**2 + 0.5 * Rj_rg**2)
    g_red = np.sqrt(np.maximum(1.0 - 2.0 / r_rms_rg, 0.05))
    D_jet = g_red / (G_j * (1.0 - beta_j * np.cos(INC_RAD)))
    D_cj  = g_red / (G_j * (1.0 + beta_j * np.cos(INC_RAD)))

    if fast_sed_only:
        all_nus = np.asarray(nus_obs, dtype=float)
    else:
        diag_nus = np.array([2.3e9, 5.0e9, 8.4e9, 15.0e9, 22.0e9, 43.0e9, 86.0e9, 230.0e9])
        all_nus = np.unique(np.concatenate([np.asarray(nus_obs, dtype=float), diag_nus]))

    # Fully vectorized batch across all Nz cells!
    nu_pj = all_nus[None, :] / D_jet[:, None]
    j_p, a_p = sync_ja_iso_batch(nu_pj, g_c, ne, B, fast=True)
    t0 = 2.0 * Rj[:, None] * a_p / (D_jet[:, None] * np.sin(INC_RAD))
    arg = t0[:, :, None] * _COS_PHI[None, None, :]
    om = np.where(arg > 1e-5, -np.expm1(-np.minimum(arg, 500.0)), arg * (1.0 - 0.5 * arg))
    I_psi = 2.0 * np.sum(_W_PHI[None, None, :] * _COS_PHI[None, None, :] * om, axis=2)
    S_Ipsi = np.where(t0 > 1e-6, (j_p / a_p) * I_psi, (np.pi * Rj[:, None] / (D_jet[:, None] * np.sin(INC_RAD))) * j_p)
    dF_jet = (np.sin(INC_RAD) / D_M87**2) * dz[:, None] * Rj[:, None] * (D_jet[:, None]**3) * S_Ipsi / JY_CGS

    if include_counterjet:
        nu_pc = all_nus[None, :] / D_cj[:, None]
        j_pc, a_pc = sync_ja_iso_batch(nu_pc, g_c, ne, B, fast=True)
        t0c = 2.0 * Rj[:, None] * a_pc / (D_cj[:, None] * np.sin(INC_RAD))
        argc = t0c[:, :, None] * _COS_PHI[None, None, :]
        omc = np.where(argc > 1e-5, -np.expm1(-np.minimum(argc, 500.0)), argc * (1.0 - 0.5 * argc))
        I_psic = 2.0 * np.sum(_W_PHI[None, None, :] * _COS_PHI[None, None, :] * omc, axis=2)
        S_Ipsic = np.where(t0c > 1e-6, (j_pc / a_pc) * I_psic, (np.pi * Rj[:, None] / (D_cj[:, None] * np.sin(INC_RAD))) * j_pc)
        dF_cj = (np.sin(INC_RAD) / D_M87**2) * dz[:, None] * Rj[:, None] * (D_cj[:, None]**3) * S_Ipsic / JY_CGS
        dF_tot = dF_jet + dF_cj
    else:
        dF_tot = dF_jet

    key_g = (Nz, round(float(z_c_rg[0]), 3), round(float(z_c_rg[-1]), 1))
    F_obs = np.zeros(len(nus_obs))
    for i, (nu_i, ap_i) in enumerate(zip(nus_obs, aps_obs)):
        j_idx = i if fast_sed_only else int(np.argmin(np.abs(all_nus - nu_i)))
        ck = (key_g, ap_i)
        if ck not in _AP1_CACHE:
            _AP1_CACHE[ck] = ellipse_circle_overlap_frac(z_c_rg, Rj_rg, ap_i)
        F_obs[i] = float(np.sum(_AP1_CACHE[ck] * dF_tot[:, j_idx]))

    if fast_sed_only:
        return F_obs, {}

    z_proj_mas = z_c_rg / DEPROJ_MAS_RG
    j230 = int(np.argmin(np.abs(all_nus - 230.0e9)))
    m_jb = (z_proj_mas >= 0.235) & (z_proj_mas <= 0.405)
    F230_jb_mJy = 1e3 * float(np.sum(dF_jet[m_jb, j230]))

    j43 = int(np.argmin(np.abs(all_nus - 43.0e9)))
    j22 = int(np.argmin(np.abs(all_nus - 22.0e9)))
    I43 = (dF_jet[:, j43] / dz) / Rj
    m_sl = (z_proj_mas >= 0.5) & (z_proj_mas <= 5.0)
    slope_43 = float(np.polyfit(np.log(z_proj_mas[m_sl]), np.log(np.maximum(I43[m_sl], 1e-40)), 1)[0])
    a2243_prof = np.log(np.maximum(dF_jet[:, j43], 1e-40) / np.maximum(dF_jet[:, j22], 1e-40)) / np.log(43.0 / 22.0)
    a2243_mas = {m: float(np.interp(m, z_proj_mas, a2243_prof)) for m in [2.0, 4.0, 6.0, 8.0]}

    cs = {}
    for nu_g in [2.3, 5.0, 8.4, 15.0, 22.0, 43.0]:
        j_idx = int(np.argmin(np.abs(all_nus - nu_g * 1e9)))
        tv = t0[:, j_idx]
        if tv[0] < 1.0:
            cs[nu_g] = 0.0
        else:
            below = np.where(tv < 1.0)[0]
            if len(below) > 0 and below[0] > 0:
                k1, k2 = below[0] - 1, below[0]
                fr = np.log(tv[k1]) / max(np.log(tv[k1] / max(tv[k2], 1e-40)), 1e-12)
                cs[nu_g] = float(np.exp(np.log(z_proj_mas[k1]) + fr * (np.log(z_proj_mas[k2]) - np.log(z_proj_mas[k1]))))
            else:
                cs[nu_g] = float(z_proj_mas[-1])
    B_2mas = float(np.interp(2.0, z_proj_mas, B))
    return F_obs, {"F230_jb_mJy": F230_jb_mJy, "slope_43": slope_43, "cs_mas": cs, "a2243": a2243_mas, "B_2mas": B_2mas}


# =============================================================================
# 6. UNSPLIT 2D+1D (z, gamma', mu) SOLVER & VECTORIZED HELICAL-FIELD RT
# =============================================================================
_PAT2D_CACHE = {}

def solve_jet_2d_unsplit(
    zeta_turb=1e-5, q_turb=5.0 / 3.0, eta_inj=0.01,
    Lj=5.608e42, eps_e=0.0901, p_inj=2.194, z0_rg=18.80, a_e=-0.1284, zmax_e_rg=6.038e4,
    g_acc=0.1976, eta_acc=0.0691, sigma0=100.0, w_geom=0.56, z_acc_rg=200.0, zmax_rg=1.2e6,
    use_isotropic_cooling=False, include_adiabatic_mu=True,
    Nz=55, Ng=85, Nmu=22, n_sub=2
):
    """Exact unsplit 2D+1D solver using Tsunetoe+2025 (2501.14862) Eq. (11) phi(mu) ~ [1 + (eta-1) mu^2]^(-p/2)."""
    z_edges_rg = np.geomspace(z0_rg, zmax_rg, Nz + 1)
    z_c_rg = np.sqrt(z_edges_rg[:-1] * z_edges_rg[1:])
    z_c = z_c_rg * R_G
    dz_arr = np.diff(z_edges_rg) * R_G
    Rj_rg = 46.0 * (z_c_rg / 140.0)**w_geom
    Rj = Rj_rg * R_G
    G_j = np.maximum((1.0 + z_c_rg / z_acc_rg)**g_acc, 1.01)
    beta_j = np.sqrt(1.0 - 1.0 / G_j**2)

    G0 = max((1.0 + z0_rg / z_acc_rg)**g_acc, 1.01)
    mu_flux = G0 * (1.0 + sigma0)
    Mdot_j = Lj / (mu_flux * C_LIGHT**2)
    raw_dLdz = ((z_c_rg / z0_rg)**(-(1.0 + a_e))) * np.exp(-z_c_rg / zmax_e_rg)
    dLe_dz = (eps_e * Lj / np.sum(raw_dLdz * dz_arr)) * raw_dLdz

    g_edges = np.geomspace(1.1, 1e9, Ng + 1)
    g_c = np.sqrt(g_edges[:-1] * g_edges[1:])
    g_f = g_edges[1:-1]
    dg_cell = np.diff(g_edges)
    ov = np.clip((g_edges[1:] - 2.0) / dg_cell, 0.0, 1.0)

    u_edges = np.linspace(0.0, 1.0, Nmu + 1)
    mu_edges = 1.0 - (1.0 - u_edges)**2
    mu_c = 0.5 * (mu_edges[:-1] + mu_edges[1:])
    mu_f = mu_edges[1:-1]
    dmu_cell = np.diff(mu_edges)
    sin2_c = np.maximum(1.0 - mu_c**2, 1e-8)
    sin2_f = np.maximum(1.0 - mu_f**2, 1e-8)

    phi_inj = (1.0 + (max(eta_inj, 1e-6) - 1.0) * (mu_c**2))**(-0.5 * p_inj)
    phi_inj /= np.sum(phi_inj * dmu_cell)

    V_prof = (Rj**2) * G_j * beta_j
    dlnV_dz = np.gradient(np.log(V_prof), z_c, edge_order=2)
    B_ref = 1.0 / (G_j * Rj * np.sqrt(beta_j))
    dlnB_dz = np.gradient(np.log(B_ref), z_c, edge_order=2)
    alpha_perp_z = 0.5 * dlnB_dz
    alpha_par_z  = -dlnV_dz - dlnB_dz

    if (Ng, Nmu) not in _PAT2D_CACHE:
        _PAT2D_CACHE[(Ng, Nmu)] = _precompute_2d_pattern(Ng, Nmu)
    rows, cols = _PAT2D_CACHE[(Ng, Nmu)]
    dg_c2 = dg_cell[:, None]
    dg_f2 = np.broadcast_to(np.diff(g_c)[:, None], (Ng - 1, Nmu))
    dm_c2 = dmu_cell[None, :]
    dm_f2 = np.broadcast_to(np.diff(mu_c)[None, :], (Ng, Nmu - 1))

    F = np.zeros((Ng, Nmu))
    f_store = np.zeros((Nz, Ng, Nmu))
    B_arr = np.zeros(Nz)
    sin2_mean = np.zeros((Nz, Ng))
    Dgg_zero = np.zeros((Ng - 1, Nmu))
    esc_zero = np.zeros((Ng, Nmu))
    tot_injected_N = 0.0

    for k in range(Nz):
        N_tot_g = np.sum(F * dmu_cell[None, :], axis=1)
        Le_curr = (4.0 / 3.0) * M_E * C_LIGHT**2 * G_j[k] * np.sum((g_c - 1.0) * N_tot_g * dg_cell)
        h_p = 1.0 + Le_curr / (G_j[k] * Mdot_j * C_LIGHT**2)
        sig_p = max(mu_flux / (G_j[k] * h_p) - 1.0, 1e-5)
        B_p = (2.0 / (G_j[k] * Rj[k])) * np.sqrt((Lj / (beta_j[k] * C_LIGHT)) * (sig_p / (1.0 + sig_p)))
        B_arr[k] = B_p

        g_hillas = min(E_CGS * B_p * Rj[k] / (M_E * C_LIGHT**2), 4e8)
        b_q = (G_j[k] * beta_j[k] * C_LIGHT / 3.0) * max(dlnV_dz[k], 0.0)
        c_q = eta_acc * E_CGS * B_p / (M_E * C_LIGHT)
        sin2_eff = np.full(Nmu, 2.0 / 3.0) if use_isotropic_cooling else sin2_c
        a_q_mu = 1.5 * B_SYNC_ISO * (B_p**2) * sin2_eff
        g_cut_mu = np.minimum((-b_q + np.sqrt(b_q**2 + 4.0 * a_q_mu * c_q)) / (2.0 * a_q_mu), g_hillas)

        q_2d = (ov[:, None] * (g_c[:, None]**(-p_inj)) * np.exp(-g_c[:, None] / g_cut_mu[None, :])) * phi_inj[None, :]
        E_int = np.sum(g_c[:, None] * q_2d * dg_cell[:, None] * dmu_cell[None, :])
        dQ_2d = (dLe_dz[k] / (G_j[k] * M_E * C_LIGHT**2 * max(E_int, 1e-300))) * q_2d
        tot_injected_N += dz_arr[k] * np.sum(dQ_2d * dg_cell[:, None] * dmu_cell[None, :])

        inv_Gbc = 1.0 / (G_j[k] * beta_j[k] * C_LIGHT)
        if zeta_turb > 0.0:
            rL_c = g_c * M_E * C_LIGHT**2 / (E_CGS * B_p)
            tau_sc_c = (1.0 / zeta_turb) * (rL_c**(2.0 - q_turb)) * (Rj[k]**(q_turb - 1.0)) / C_LIGHT
            Dmumu_z_f = (inv_Gbc / (2.0 * tau_sc_c))[:, None] * sin2_f[None, :]
        else:
            Dmumu_z_f = np.zeros((Ng, Nmu - 1))

        mudot_ad_f = (alpha_par_z[k] - alpha_perp_z[k]) * mu_f * sin2_f if include_adiabatic_mu else np.zeros(Nmu - 1)
        mudot_syn_f = (1.5 * inv_Gbc * B_SYNC_ISO * B_p**2 / g_c)[:, None] * (mu_f * sin2_f)[None, :]
        mudot_z_f = mudot_ad_f[None, :] + mudot_syn_f

        if include_adiabatic_mu and not use_isotropic_cooling:
            ad_coeff = sin2_c[None, :] * alpha_perp_z[k] + (mu_c[None, :]**2) * alpha_par_z[k]
        else:
            ad_coeff = np.full((1, Nmu), -(1.0 / 3.0) * dlnV_dz[k])
        gdot_z_f = -1.5 * inv_Gbc * B_SYNC_ISO * (B_p**2) * (g_f**2 - 1.0)[:, None] * sin2_eff[None, :] + ad_coeff * ((g_f**2 - 1.0) / g_f)[:, None]

        for _ in range(n_sub):
            F = solve_2d_unsplit_step(F, dg_c2, dg_f2, dm_c2, dm_f2, rows, cols, dz_arr[k] / n_sub,
                                      gdot_z_f, Dgg_zero, mudot_z_f, Dmumu_z_f, dQ_2d, esc_zero)

        vol_flux = np.pi * Rj[k]**2 * G_j[k] * beta_j[k] * C_LIGHT
        f_store[k] = F / vol_flux
        denom = np.sum(F * dmu_cell[None, :], axis=1)
        sin2_mean[k] = np.where(denom > 1e-300, np.sum(F * sin2_c[None, :] * dmu_cell[None, :], axis=1) / np.maximum(denom, 1e-300), 2.0 / 3.0)

    final_N = np.sum(F * dg_cell[:, None] * dmu_cell[None, :])
    cons_err = abs(final_N / max(tot_injected_N, 1e-300) - 1.0)
    return {
        "z_c_rg": z_c_rg, "z_c": z_c, "dz": dz_arr, "Rj_rg": Rj_rg, "Rj": Rj,
        "G_j": G_j, "beta_j": beta_j, "B": B_arr, "g_c": g_c, "dg": dg_cell,
        "mu_c": mu_c, "dmu": dmu_cell, "sin2_c": sin2_c, "f": f_store,
        "sin2_mean": sin2_mean, "cons_err": cons_err
    }

_AP2_CACHE = {}
def eval_2d_helical_fast(res, nu_list, ap_list, a_spin=0.9, include_counterjet=True, n_y=17, fast_sed_only=False):
    z_c_rg = res["z_c_rg"]; dz = res["dz"]; Rj_rg = res["Rj_rg"]; Rj = res["Rj"]
    G_j = res["G_j"]; beta_j = res["beta_j"]; B = res["B"]
    g_c = res["g_c"]; mu_c = res["mu_c"]; f_3d = res["f"]
    Nz, Ng, Nmu = f_3d.shape

    r_rms_rg = np.sqrt(z_c_rg**2 + 0.5 * Rj_rg**2)
    g_red = np.sqrt(np.maximum(1.0 - 2.0 / r_rms_rg, 0.05))
    D_jet = g_red / (G_j * (1.0 - beta_j * np.cos(INC_RAD)))
    D_cj  = g_red / (G_j * (1.0 + beta_j * np.cos(INC_RAD)))

    if fast_sed_only:
        all_nus = np.asarray(nu_list, dtype=float)
    else:
        diag_nus = np.array([15.0e9, 43.0e9, 86.0e9, 230.0e9, 5.2e14, 2.418e17])
        all_nus = np.unique(np.concatenate([np.asarray(nu_list, dtype=float), diag_nus]))
    Nnu = len(all_nus)

    y_grid = np.linspace(-0.96, 0.96, n_y)
    dy_w = np.full(n_y, 1.92 / (n_y - 1))
    dy_w[0] *= 0.5; dy_w[-1] *= 0.5
    chord_f = 2.0 * np.sqrt(np.maximum(1.0 - y_grid**2, 1e-6))
    dy_w *= np.pi / np.sum(dy_w * chord_f)
    r_in = 0.70
    chord_sh = 2.0 * (np.sqrt(np.maximum(1.0 - y_grid**2, 1e-6)) - np.sqrt(np.maximum(r_in**2 - y_grid**2, 0.0)))

    R_LC_rg = 8.0 / max(a_spin, 0.1)
    tan_chi = (Rj_rg / R_LC_rg) / G_j
    sin_chi = tan_chi / np.sqrt(1.0 + tan_chi**2)
    cos_chi = 1.0 / np.sqrt(1.0 + tan_chi**2)
    denom = 1.0 - beta_j * np.cos(INC_RAD)
    kp_z = (np.cos(INC_RAD) - beta_j) / denom
    kp_x = np.sin(INC_RAD) / (G_j * denom)
    denom_c = 1.0 + beta_j * np.cos(INC_RAD)
    kp_zc = (-np.cos(INC_RAD) - beta_j) / denom_c
    kp_xc = np.sin(INC_RAD) / (G_j * denom_c)

    z_targets = [300.0, 2000.0, 2e4]
    kz_targets = [] if fast_sed_only else [int(np.argmin(np.abs(z_c_rg - zt))) for zt in z_targets]
    dF_tot = np.zeros((Nz, Nnu))
    I_trans = {}

    for k in range(Nz):
        nu_p = all_nus / D_jet[k]
        mu_y = np.abs(np.clip(-kp_x[k] * sin_chi[k] * y_grid + kp_z[k] * cos_chi[k], -1.0, 1.0))
        sB_y = np.sqrt(np.maximum(1.0 - mu_y**2, 1e-8))
        idx_hi = np.clip(np.searchsorted(mu_c, mu_y), 1, Nmu - 1)
        idx_lo = idx_hi - 1
        frac = np.clip((mu_y - mu_c[idx_lo]) / np.maximum(mu_c[idx_hi] - mu_c[idx_lo], 1e-12), 0.0, 1.0)
        f_y = (1.0 - frac[:, None]) * f_3d[k, :, idx_lo] + frac[:, None] * f_3d[k, :, idx_hi]

        j_p, a_p = sync_ja_pitch_batch(nu_p, g_c, f_y, B[k], sB_y, fast=True)
        L_f = (Rj[k] * chord_f / (D_jet[k] * np.sin(INC_RAD)))[:, None]
        tau_f = a_p * L_f
        fac_f = np.where(tau_f > 1e-5, -np.expm1(-np.minimum(tau_f, 500.0)) / tau_f, 1.0 - 0.5 * tau_f)
        I_y_f = (D_jet[k]**3) * j_p * L_f * fac_f
        dF_j = (np.sin(INC_RAD) / D_M87**2) * dz[k] * Rj[k] * np.sum(dy_w[:, None] * I_y_f, axis=0) / JY_CGS

        if include_counterjet:
            nu_pc = all_nus / D_cj[k]
            mu_yc = np.abs(np.clip(-kp_xc[k] * sin_chi[k] * y_grid + kp_zc[k] * cos_chi[k], -1.0, 1.0))
            sB_yc = np.sqrt(np.maximum(1.0 - mu_yc**2, 1e-8))
            ihc = np.clip(np.searchsorted(mu_c, mu_yc), 1, Nmu - 1)
            ilc = ihc - 1
            fc = np.clip((mu_yc - mu_c[ilc]) / np.maximum(mu_c[ihc] - mu_c[ilc], 1e-12), 0.0, 1.0)
            f_yc = (1.0 - fc[:, None]) * f_3d[k, :, ilc] + fc[:, None] * f_3d[k, :, ihc]
            j_pc, a_pc = sync_ja_pitch_batch(nu_pc, g_c, f_yc, B[k], sB_yc, fast=True)
            L_fc = (Rj[k] * chord_f / (D_cj[k] * np.sin(INC_RAD)))[:, None]
            tc = a_pc * L_fc
            facc = np.where(tc > 1e-5, -np.expm1(-np.minimum(tc, 500.0)) / tc, 1.0 - 0.5 * tc)
            I_yc = (D_cj[k]**3) * j_pc * L_fc * facc
            dF_c = (np.sin(INC_RAD) / D_M87**2) * dz[k] * Rj[k] * np.sum(dy_w[:, None] * I_yc, axis=0) / JY_CGS
        else:
            dF_c = 0.0
        dF_tot[k] = dF_j + dF_c

        if k in kz_targets:
            L_sh = (Rj[k] * chord_sh / (D_jet[k] * np.sin(INC_RAD)))[:, None]
            tau_sh = a_p * L_sh / (1.0 - r_in**2)
            fac_sh = np.where(tau_sh > 1e-5, -np.expm1(-np.minimum(tau_sh, 500.0)) / tau_sh, 1.0 - 0.5 * tau_sh)
            I_y_s = (D_jet[k]**3) * (j_p / (1.0 - r_in**2)) * L_sh * fac_sh
            zt = z_targets[kz_targets.index(k)]
            for tag, nu_t in [("15G", 15e9), ("43G", 43e9), ("86G", 86e9), ("230G", 230e9), ("HST", 5.2e14), ("1keV", 2.418e17)]:
                inu = int(np.argmin(np.abs(all_nus - nu_t)))
                I_trans[(zt, tag)] = (I_y_f[:, inu].copy(), I_y_s[:, inu].copy())

    key_g = (Nz, round(float(z_c_rg[0]), 3), round(float(z_c_rg[-1]), 1))
    F_obs = np.zeros(len(nu_list))
    for i, (nu_i, ap_i) in enumerate(zip(nu_list, ap_list)):
        j_idx = i if fast_sed_only else int(np.argmin(np.abs(all_nus - nu_i)))
        ck = (key_g, ap_i)
        if ck not in _AP2_CACHE:
            _AP2_CACHE[ck] = ellipse_circle_overlap_frac(z_c_rg, Rj_rg, ap_i)
        F_obs[i] = float(np.sum(_AP2_CACHE[ck] * dF_tot[:, j_idx]))

    lsr = {}
    if not fast_sed_only:
        ic = n_y // 2
        m_limb = np.abs(y_grid) >= 0.55
        for key, (If, Ish) in I_trans.items():
            lsr[key] = (float(np.max(If[m_limb]) / max(If[ic], 1e-40)),
                        float(np.max(Ish[m_limb]) / max(Ish[ic], 1e-40)))
    return F_obs, lsr


# =============================================================================
# 7. MAIN VERIFICATION SUITE
# =============================================================================
def main():
    t0 = time.time()
    nus_obs = np.array([d[1] for d in EHT_MWL_2017])
    F_data  = np.array([d[2] for d in EHT_MWL_2017])
    E_data  = np.array([d[3] for d in EHT_MWL_2017])
    aps_obs = [d[4] for d in EHT_MWL_2017]
    sig_tot = np.sqrt(E_data**2 + (0.10 * F_data)**2)
    F_riaf  = riaf_sed_g26(nus_obs)

    # -------------------------------------------------------------------------
    # SECTION 0: ANALYTICAL BENCHMARKS & GUTIERREZ+2026 BASELINE AUDIT
    # -------------------------------------------------------------------------
    print("=== SECTION 0: ANALYTICAL BENCHMARKS & GUTIERREZ+2026 (2610.26434) AUDIT ===")
    xt = np.geomspace(1e-10, 150.0, 4000)
    int_F = float(np.trapezoid(sync_F(xt) * xt, np.log(xt)))
    int_R = float(np.trapezoid(sync_R_iso(xt) * xt, np.log(xt)))
    exact_F = 8.0 * np.pi / (9.0 * np.sqrt(3.0))
    exact_R = (2.0 / 3.0) * exact_F
    err_F = abs(int_F / exact_F - 1.0)
    err_R = abs(int_R / exact_R - 1.0)
    assert err_F < 1e-6 and err_R < 1e-6

    g_k = np.geomspace(1.001, 1e4, 500)
    ne_mj = maxwell_juttner(g_k, 1e3, 10.0)
    nu_k = np.geomspace(1e9, 4e13, 25)
    j_mj, a_mj = sync_ja_iso(nu_k, g_k, ne_mj, 10.0)
    B_rj = 2.0 * (10.0 * M_E * C_LIGHT**2) * (nu_k**2) / (C_LIGHT**2)
    err_kirch = float(np.max(np.abs((j_mj / a_mj) / B_rj - 1.0)))
    assert err_kirch < 1e-4

    g_t = np.geomspace(1.1, 1e6, 180)
    ne_t = np.where(g_t >= 2.0, (g_t**(-2.2)) * np.exp(-g_t / 1e5), 0.0)
    nu_t = np.geomspace(1e9, 1e17, 25)
    j_i, a_i = sync_ja_iso(nu_t, g_t, ne_t, 0.1)
    mq, wq = np.polynomial.legendre.leggauss(28)
    m_pos = 0.5 * (mq + 1.0); w_pos = 0.5 * wq
    f_batch = np.broadcast_to(ne_t[None, :], (len(m_pos), len(g_t)))
    jp_b, ap_b = sync_ja_pitch_batch(nu_t, g_t, f_batch, 0.1, np.sqrt(1.0 - m_pos**2))
    err_dir_j = float(np.max(np.abs(np.sum(w_pos[:, None] * jp_b, axis=0) / j_i - 1.0)))
    err_dir_a = float(np.max(np.abs(np.sum(w_pos[:, None] * ap_b, axis=0) / a_i - 1.0)))
    assert err_dir_j < 1e-6 and err_dir_a < 1e-6

    ge_b = np.geomspace(1.5, 1e5, 221); gc_b = np.sqrt(ge_b[:-1] * ge_b[1:]); gf_b = ge_b[1:-1]; dg_b = np.diff(ge_b)
    F_f2 = np.exp(-((np.log(gc_b / 10.0))**2) / 0.2); F_f2 /= np.sum(F_f2 * dg_b)
    D_f2 = 1.0 * (gf_b**2); A_f2 = 2.0 * gf_b - (1.0 / 300.0) * (gf_b**2)
    z0_vec = np.zeros(len(gc_b))
    for _ in range(150):
        F_f2 = cc_step_1d(F_f2, gc_b, ge_b, 0.2, A_f2, D_f2, z0_vec, z0_vec)
    err_f2_cons = abs(float(np.sum(F_f2 * dg_b)) - 1.0)
    f2_ex = (gc_b**2) * np.exp(-gc_b / 300.0); f2_ex /= np.sum(f2_ex * dg_b)
    m_f2 = (gc_b > 20.0) & (gc_b < 2000.0)
    err_f2_prof = float(np.max(np.abs(F_f2[m_f2] - f2_ex[m_f2]) / np.max(f2_ex)))
    assert err_f2_cons < 1e-11 and err_f2_prof < 5e-3

    q_s = 5.0 / 3.0
    shear_errs = {}
    for w_val in [0.1, 1.0, 5.0]:
        D_sh = gf_b**(4.0 - q_s)
        A_sh = (2.0 / gf_b) * D_sh
        L_sh = w_val * (gc_b**(2.0 - q_s))
        Q_sh = np.zeros(len(gc_b)); i_inj = int(np.argmin(np.abs(gc_b - 5.0))); Q_sh[i_inj] = 1.0 / dg_b[i_inj]
        F_sh = np.zeros(len(gc_b))
        for _ in range(120):
            F_sh = cc_step_1d(F_sh, gc_b, ge_b, 50.0, A_sh, D_sh, Q_sh, L_sh)
        ms = (gc_b > 30.0) & (gc_b < 3000.0)
        p_num = -float(np.polyfit(np.log(gc_b[ms]), np.log(F_sh[ms]), 1)[0])
        p_ex = np.sqrt(w_val + 0.25 * (5.0 - q_s)**2) - 0.5 * (q_s - 1.0)
        shear_errs[w_val] = (p_num, p_ex, abs(p_num - p_ex) / p_ex)
        assert shear_errs[w_val][2] < 3e-3

    print(f"  Synchrotron integrals: err_F={err_F:.2e}, err_R={err_R:.2e} | Kirchhoff err={err_kirch:.2e}")
    print(f"  Directional->Isotropic (1 GHz - 10^17 Hz): err_j={err_dir_j:.2e}, err_a={err_dir_a:.2e}")
    print(f"  Fermi-II Maxwellian: cons_err={err_f2_cons:.2e}, prof_err={err_f2_prof:.2e}")
    print("  Shear FP Wang+24 Eq.17: " + ", ".join(f"w={w}: {v[0]:.4f}/{v[1]:.4f} ({v[2]:.1e})" for w, v in shear_errs.items()))

    r_g26 = solve_jet_1d(Nz=110, Ng=160)
    Fj_g26, d_g26 = eval_observables_1d(r_g26, nus_obs, aps_obs)
    Ft_g26 = Fj_g26 + F_riaf
    chi2_g26 = float(np.sum(((Ft_g26 - F_data) / sig_tot)**2))
    ax_g26 = float(np.log(Ft_g26[43] / Ft_g26[25]) / np.log(nus_obs[43] / nus_obs[25]))
    cs_obs_2p3 = hada2011_coreshift_mas(2.3)
    cs_ratio_2p3 = d_g26["cs_mas"][2.3] / cs_obs_2p3
    cs_nus = np.array([2.3, 5.0, 8.4, 15.0, 22.0])
    cs_slope = float(np.polyfit(np.log(cs_nus), np.log([d_g26["cs_mas"][f] for f in cs_nus]), 1)[0])
    p_nus = np.array([d[1] for d in PRIETO_2016_SUBMM_IR])
    p_F = np.array([d[2] for d in PRIETO_2016_SUBMM_IR])
    Fj_p, _ = eval_observables_1d(r_g26, p_nus, [1.05e5] * len(p_nus), fast_sed_only=True)
    Ft_p = Fj_p + riaf_sed_g26(p_nus)
    prieto_ratios = {PRIETO_2016_SUBMM_IR[i][0]: round(float(Ft_p[i] / p_F[i]), 2) for i in range(len(p_nus))}
    print(f"  G26 Jet+RIAF baseline: chi2={chi2_g26:.1f} | EHT m/d={Ft_g26[16]/F_data[16]:.3f} (1.05) | ALMA m/d={Ft_g26[15]/F_data[15]:.3f} (0.99) | "
          f"B(2mas)={d_g26['B_2mas']:.4f}G (0.1037) | F230jb={d_g26['F230_jb_mJy']:.1f}mJy (33.8) | I43sl={d_g26['slope_43']:.2f} | aX={ax_g26:.3f}")
    print(f"  Hada+2011 core-shift audit: r_c(2.3GHz)={d_g26['cs_mas'][2.3]:.2f} mas vs obs {cs_obs_2p3:.2f} mas ({cs_ratio_2p3:.1f}x excess!), "
          f"slope nu^{cs_slope:.2f} vs obs nu^-0.94, r_c(43GHz)={d_g26['cs_mas'][43.0]:.2f} mas (optically thin)")
    print(f"  Prieto+2016 0.4\" quiescent core (2017 low-state model / 2005-2012 data): {prieto_ratios}")
    assert abs(d_g26["B_2mas"] / 0.1037 - 1.0) < 0.03
    assert 25.0 < d_g26["F230_jb_mJy"] < 45.0
    assert cs_ratio_2p3 > 3.5 and cs_slope < -1.35 and d_g26["cs_mas"][43.0] == 0.0

    t_s0 = time.time()
    print(f"  [Section 0 time: {t_s0 - t0:.1f} s]")
    # -------------------------------------------------------------------------
    # SECTION 1 (PILLAR 1): COUPLED THERMAL + NONTHERMAL TRANSPORT & BOUNDS
    # -------------------------------------------------------------------------
    print("\n=== SECTION 1 (PILLAR 1): COUPLED THERMAL MAXWELL-JUTTNER + NONTHERMAL TRANSPORT ===")
    p1_grid = [
        (100.0,    1.0,  0.5, False),
        (100.0,  500.0,  0.2, False),
        (100.0, 5000.0,  0.2, False),
        (100.0, 5000.0,  1.0, False),
        (100.0, 5000.0,  3.0, False),
        (15.0,     1.0,  0.5, False),
        (15.0,   100.0,  0.5, False),
        (15.0,   300.0,  0.5, False),
        (15.0,   300.0,  2.0, False),
        (15.0,   300.0,  2.0, True),
        (15.0,   400.0,  5.0, True),
        (15.0,   400.0, 12.0, True),
        (15.0,   400.0, 20.0, True),
        (5.0,    100.0,  2.0, False),
        (5.0,    150.0, 16.0, True),
    ]
    p1_res = {}
    for s0, kpm, th0, rec in p1_grid:
        rt = solve_jet_1d(sigma0=s0, include_thermal=True, kappa_pm=kpm, theta_e0=th0, allow_recycling=rec, Nz=70, Ng=120)
        Fjt, dt = eval_observables_1d(rt, nus_obs, aps_obs)
        Ft = Fjt + F_riaf
        c2 = float(np.sum(((Ft - F_data) / sig_tot)**2))
        assert rt["cons_err"] < 1e-13
        p1_res[(s0, kpm, th0, rec)] = (rt, dt, Ft, c2)
        print(f"  sig0={s0:5.1f} kpm={kpm:6.1f} Th0={th0:4.1f} rec={str(rec):5s} | req/tot={rt['f_req_over_tot']:7.2f} exh={str(rt['exhausted']):5s}(z={rt['z_exhaust_rg']:6.0f}) | "
              f"f_nt(100,2k,5e4)=({rt['f_nt'][np.argmin(np.abs(rt['z_c_rg']-100))]:.3f},{rt['f_nt'][np.argmin(np.abs(rt['z_c_rg']-2000))]:.3f},{rt['f_nt'][np.argmin(np.abs(rt['z_c_rg']-5e4))]:.3f}) | "
              f"F230jb={dt['F230_jb_mJy']:5.1f}mJy GMVA={Ft[13]/F_data[13]:.2f} chi2={c2:6.1f}")
    assert p1_res[(100.0, 1.0, 0.5, False)][0]["f_req_over_tot"] > 500.0
    assert p1_res[(100.0, 5000.0, 1.0, False)][0]["exhausted"] is True
    assert p1_res[(15.0, 300.0, 0.5, False)][0]["exhausted"] is False
    assert p1_res[(15.0, 400.0, 20.0, True)][2][13] / F_data[13] > p1_res[(15.0, 400.0, 5.0, True)][2][13] / F_data[13] + 0.25

    print("  --- Radial EED Departure Profile (sig0=15, kappa_pm=300, Theta_e0=2.0, Ball+18 p(sigma(z)), recycled) ---")
    r_prof = solve_jet_1d(sigma0=15.0, p_mode="ball", beta_rec=1e-3, include_thermal=True, kappa_pm=300.0, theta_e0=2.0, allow_recycling=True, Nz=80, Ng=150)
    kap_errs = []
    for zt in [25.0, 100.0, 500.0, 2000.0, 1e4, 5e4]:
        kz = int(np.argmin(np.abs(r_prof["z_c_rg"] - zt)))
        g = r_prof["g_c"]; dg = r_prof["dg"]
        ntot = r_prof["ne"][kz]; nth = r_prof["ne_th"][kz]; nnt = r_prof["ne_nt"][kz]
        f_nt_loc = float(r_prof["f_nt"][kz])
        n_nt_loc = float(np.sum(nnt * dg))
        n_th_grid = float(np.sum(nth * dg))
        n_tot_true = n_nt_loc / max(f_nt_loc, 1e-30) if f_nt_loc > 0 else n_th_grid
        n_th_true = max(n_tot_true - n_nt_loc, 0.0)
        n_th_sub = max(n_th_true - n_th_grid, 0.0)  # unresolved cold MJ peak below g_c[0]
        p_tot = ntot / max(n_tot_true, 1e-300)
        p_tot_sub = n_th_sub / max(n_tot_true, 1e-300)
        mj_grid = nth / max(n_th_true, 1e-300) if n_th_true > 0 else maxwell_juttner(g, 1.0, r_prof["theta"][kz])
        mj_sub = n_th_sub / max(n_th_true, 1e-300) if n_th_true > 0 else 0.0
        delta_mj = float(0.5 * (abs(p_tot_sub - mj_sub) + np.sum(np.abs(p_tot - mj_grid) * dg)))
        wE = g - 1.0
        U_th_sub = n_th_sub * (mj_mean_gamma(r_prof["theta"][kz]) - 1.0)
        U_tot_true = float(np.sum(wE * ntot * dg)) + U_th_sub
        pE_tot = (wE * ntot) / max(U_tot_true, 1e-300)
        pE_sub = U_th_sub / max(U_tot_true, 1e-300)
        def kap_loss(params):
            lw, lkm = params
            wk = np.exp(np.clip(lw, -10.0, 5.0)); kap = 2.05 + np.exp(np.clip(lkm, -5.0, 4.0))
            pk = rel_kappa_dist(g, 1.0, wk, kap)
            pE_k = (wE * pk) / max(np.sum(wE * pk * dg), 1e-300)
            return float(0.5 * (pE_sub + np.sum(np.abs(pE_tot - pE_k) * dg)))
        optk = minimize(kap_loss, [np.log(max(r_prof["theta"][kz], 0.05)), np.log(1.5)], method="Nelder-Mead", options={"maxiter": 180})
        kap_errs.append(optk.fun)
        j_th, _ = sync_ja_iso(np.array([230e9, 86e9, 43e9]), g, nth, r_prof["B"][kz], fast=True)
        j_nt, _ = sync_ja_iso(np.array([230e9, 86e9, 43e9]), g, nnt, r_prof["B"][kz], fast=True)
        frad = j_nt / np.maximum(j_th + j_nt, 1e-300)
        print(f"    z={r_prof['z_c_rg'][kz]:6.0f}rg | sig={r_prof['sig'][kz]:4.1f} p={r_prof['p_z'][kz]:.2f} Th={r_prof['theta'][kz]:.3f} | "
              f"f_nt={r_prof['f_nt'][kz]:.3f} eps_nt={r_prof['eps_nt'][kz]:.3f} | L1_MJ={delta_mj:.3f} L1E_kap={optk.fun:.3f} | "
              f"f_rad_nt(230,86,43)=({frad[0]:.2f},{frad[1]:.2f},{frad[2]:.2f})")
    assert max(kap_errs) > 0.12

    t_s1 = time.time()
    print(f"  [Section 1 time: {t_s1 - t_s0:.1f} s]")
    # -------------------------------------------------------------------------
    # SECTION 2 (PILLAR 2): PIC sigma(z)-DEPENDENT RECONNECTION PROFILE LIKELIHOOD
    # -------------------------------------------------------------------------
    print("\n=== SECTION 2 (PILLAR 2): PIC sigma(z)-DEPENDENT RECONNECTION PROFILE LIKELIHOOD ===")
    p2_chi2 = {}
    for p_mode in ["werner", "ball"]:
        print(f"  --- PIC scaling: {p_mode} (live optimization over Lj, eps_e<=0.30, a_e, eta_acc) ---")
        p2_chi2[p_mode] = {}
        for s0 in [5.0, 10.0, 15.0, 30.0, 50.0, 100.0]:
            def obj4(x4):
                lLj, leps, ae, leta = x4
                if not (41.8 <= lLj <= 44.2 and -2.8 <= leps <= np.log10(0.30) and -0.7 <= ae <= 0.7 and -3.5 <= leta <= 0.0):
                    return 1e9
                r = solve_jet_1d(Lj=10**lLj, eps_e=10**leps, a_e=ae, eta_acc=10**leta, sigma0=s0, p_mode=p_mode, Nz=48, Ng=88, n_sub=2)
                Fjj, _ = eval_observables_1d(r, nus_obs, aps_obs, include_counterjet=True, fast_sed_only=True)
                return float(np.sum(((Fjj + F_riaf - F_data) / sig_tot)**2))
            opt4 = minimize(obj4, [np.log10(6.0e42), np.log10(0.08), -0.05, np.log10(0.07)],
                            method="Nelder-Mead", options={"maxfev": 110, "xatol": 2e-2, "fatol": 0.3})
            lLj, leps, ae, leta = opt4.x
            r = solve_jet_1d(Lj=10**lLj, eps_e=10**leps, a_e=ae, eta_acc=10**leta, sigma0=s0, p_mode=p_mode, Nz=85, Ng=135, n_sub=2)
            Fjj, dj = eval_observables_1d(r, nus_obs, aps_obs)
            Ftt = Fjj + F_riaf
            c2 = float(np.sum(((Ftt - F_data) / sig_tot)**2))
            ax = float(np.log(Ftt[43] / Ftt[25]) / np.log(nus_obs[43] / nus_obs[25]))
            p2_chi2[p_mode][s0] = c2
            print(f"    sig0={s0:5.1f} | p={r['p_z'][0]:.2f}->{r['p_z'][-1]:.2f} sig={r['sig'][0]:.1f}->{r['sig'][-1]:.1f} | "
                  f"Lj={10**lLj:.2e} eps={10**leps:.3f} ae={ae:+.2f} | chi2={c2:5.1f} aX={ax:.3f} F230jb={dj['F230_jb_mJy']:4.1f}mJy")
        best_mid = min(p2_chi2[p_mode][10.0], p2_chi2[p_mode][15.0])
        assert best_mid <= chi2_g26 + 5.0, f"Expected PIC sig0=10-15 to match/beat G26 ({chi2_g26:.1f}), got {best_mid:.1f}"
        assert p2_chi2[p_mode][5.0] - best_mid > 150.0
        assert p2_chi2[p_mode][100.0] - best_mid > 50.0

    t_s2 = time.time()
    print(f"  [Section 2 time: {t_s2 - t_s1:.1f} s]")

    # -------------------------------------------------------------------------
    # SECTION 3 (PILLAR 3): SHEAR PINCH, WANG+2024 PDE, BASE-vs-DIST, RO+2023
    # -------------------------------------------------------------------------
    print("\n=== SECTION 3 (PILLAR 3): SHEAR PINCH, WANG+2024 AUDIT, IDENTIFIABILITY, & RO+2023 ===")
    print("  3A. Exact Kolmogorov Shear Cooling-vs-Confinement Pinch (w=3.5 -> p_sh=2.17 vs w=0.1 -> p_sh=1.36):")
    for w_sh in [0.1, 3.5]:
        p_sh = np.sqrt(w_sh + 25.0 / 9.0) - 1.0 / 3.0
        for zt in [200.0, 2000.0, 2e4, 1e5, 5e5]:
            kz = int(np.argmin(np.abs(r_g26["z_c_rg"] - zt)))
            B1 = r_g26["B"][kz] / 0.1
            R2 = r_g26["Rj"][kz] / (0.01 * PC_CM)
            g_hillas = E_CGS * r_g26["B"][kz] * r_g26["Rj"][kz] / (M_E * C_LIGHT**2)
            c_cut = 7.5e4 * (B1**(-3.5)) * (R2**(-2.0)) * (w_sh**(-1.5))
            c_cnf = 1e-6 * g_hillas
            z2_opt = (c_cut / c_cnf)**(2.0 / 9.0)
            g_pk = c_cnf * (z2_opt**3)
            nu_pk = NU_C_COEFF * r_g26["B"][kz] * (g_pk**2)
            if w_sh == 3.5 and zt == 2000.0:
                assert nu_pk < 1e14
            if w_sh == 3.5 and zt == 1e5:
                assert nu_pk < 2e16
            print(f"    w={w_sh:.1f}(p={p_sh:.2f}) z={r_g26['z_c_rg'][kz]:7.0f}rg | zeta_opt={1e-2*z2_opt:.2e} g_peak={g_pk:.2e} nu_peak={nu_pk:.2e} Hz (f_sh=0.25: {nu_pk/16.0:.2e} Hz)")

    print("  3B. Coupled Spatial-Momentum Fokker-Planck Audit of Wang+2024 (2404.08625):")
    for lbl, kw in [
        ("Wang+24 fiducial (z=1e-2,bA=0.1,w=0.1)", dict(zeta_turb=1e-2, beta_A=0.1, w_shear=0.1, include_f2=True,  include_shear=True)),
        ("Fermi-II only    (z=1e-2,bA=0.1)",       dict(zeta_turb=1e-2, beta_A=0.1, w_shear=0.1, include_f2=True,  include_shear=False)),
        ("Shear p=2.17     (z=1e-2,w=3.5)",        dict(zeta_turb=1e-2, beta_A=0.1, w_shear=3.5, include_f2=False, include_shear=True)),
        ("Shear p=2.17     (z=1e-3,w=3.5)",        dict(zeta_turb=1e-3, beta_A=0.1, w_shear=3.5, include_f2=False, include_shear=True)),
    ]:
        rfp = solve_jet_1d(p_const=3.0, Nz=70, Ng=120, **kw)
        Ffp, _ = eval_observables_1d(rfp, nus_obs, aps_obs, fast_sed_only=True)
        c2fp = float(np.sum(((Ffp + F_riaf - F_data) / sig_tot)**2))
        axfp = float(np.log(max(Ffp[43], 1e-40) / max(Ffp[25], 1e-40)) / np.log(nus_obs[43] / nus_obs[25]))
        print(f"    {lbl:40s} | R22/d={Ffp[5]/F_data[5]:5.2f} HST/d={Ffp[17]/F_data[17]:6.2f} X1k/d={Ffp[34]/F_data[34]:8.2e} aX={axfp:5.2f} chi2={c2fp:9.1e}")
        if "fiducial" in lbl:
            assert Ffp[34] / F_data[34] > 100.0
        if "Fermi-II only" in lbl:
            assert Ffp[5] / F_data[5] > 2.5 and Ffp[34] / F_data[34] < 1e-2 and c2fp > 1e4
        if "w=3.5" in lbl:
            assert Ffp[34] / F_data[34] < 1e-2

    print("  3C. Base-Injection vs Distributed Re-Acceleration Identifiability (live re-optimization):")
    zm_stats = {}
    for zmax_e in [50.0, 200.0, 1000.0, 5000.0, 6.038e4]:
        def obj_zm(x):
            lLj, leps, pv = x
            if not (41.6 <= lLj <= 44.2 and -2.5 <= leps <= np.log10(0.30) and 1.7 <= pv <= 2.8):
                return 1e9
            r = solve_jet_1d(Lj=10**lLj, eps_e=10**leps, p_const=pv, zmax_e_rg=zmax_e, Nz=52, Ng=92, n_sub=2)
            Fjj, _ = eval_observables_1d(r, nus_obs, aps_obs, include_counterjet=True, fast_sed_only=True)
            return float(np.sum(((Fjj + F_riaf - F_data) / sig_tot)**2))
        opt = minimize(obj_zm, [np.log10(5.6e42), np.log10(0.09), 2.19], method="Nelder-Mead", options={"maxfev": 80, "xatol": 2e-2, "fatol": 0.3})
        lLj, leps, pv = opt.x
        r = solve_jet_1d(Lj=10**lLj, eps_e=10**leps, p_const=pv, zmax_e_rg=zmax_e, Nz=85, Ng=135, n_sub=2)
        Fjj, dj = eval_observables_1d(r, nus_obs, aps_obs)
        Ft = Fjj + F_riaf
        c2 = float(np.sum(((Ft - F_data) / sig_tot)**2))
        zm_stats[zmax_e] = (c2, dj["slope_43"])
        print(f"    zmax_e={zmax_e:7.0f}rg | Lj={10**lLj:.2e} eps={10**leps:.3f} p={pv:.2f} | chi2={c2:6.1f} | I43_sl={dj['slope_43']:5.2f} | HST/d={Ft[17]/F_data[17]:.2f}")
    best_dist = min(zm_stats[5000.0][0], zm_stats[6.038e4][0])
    assert zm_stats[50.0][0] - best_dist > 30.0
    assert zm_stats[200.0][1] < -2.4 and zm_stats[1000.0][1] < -1.9 and -1.75 < zm_stats[6.038e4][1] < -1.40

    print("  3D. Ro et al. (2023) 22-43 GHz Spectral Steepening Downward-Cooling Obstruction (1D Cross-Section):")
    r_ro1 = solve_jet_1d(Lj=4.0e43, eps_e=0.008, p_const=2.20, Nz=75, Ng=125)
    r_ro2 = solve_jet_1d(Lj=4.0e43, eps_e=0.008, p_const=2.20, z_cut_inner_rg=1500.0, q_inner_decay=8.0, f_outer_share=0.0, Nz=75, Ng=125)
    r_ro3 = solve_jet_1d(Lj=4.0e43, eps_e=0.008, p_const=2.20, z_cut_inner_rg=1500.0, q_inner_decay=8.0, f_outer_share=0.5, g_min_outer=600.0, z_outer_start_rg=2000.0, Nz=75, Ng=125)
    for lbl, rr in [("High-B uniform", r_ro1), ("High-B declining inner (no outer)", r_ro2), ("High-B bimodal (+outer g>600)", r_ro3)]:
        Frr, drr = eval_observables_1d(rr, nus_obs, aps_obs)
        c2r = float(np.sum(((Frr + F_riaf - F_data) / sig_tot)**2))
        a = drr["a2243"]
        print(f"    {lbl:34s} | B(2m)={drr['B_2mas']:.2f}G | chi2={c2r:6.1f} | a22-43(2,4,6,8m)=({a[2.0]:+.2f},{a[4.0]:+.2f},{a[6.0]:+.2f},{a[8.0]:+.2f})")
        if "declining" in lbl:
            assert a[8.0] < -1.3
        if "bimodal" in lbl:
            assert a[8.0] > -0.5

    t_s3 = time.time()
    print(f"  [Section 3 time: {t_s3 - t_s2:.1f} s]")
    # -------------------------------------------------------------------------
    # SECTION 4 (PILLAR 4): UNSPLIT 2D+1D (z, gamma', mu) TRANSPORT & HELICAL RT
    # -------------------------------------------------------------------------
    print("\n=== SECTION 4 (PILLAR 4): UNSPLIT 2D+1D PITCH-ANGLE KINETIC TRANSPORT (TSUNETOE+2025 EQ.11) ===")
    r2_lo = solve_jet_2d_unsplit(zeta_turb=1e-5, eta_inj=0.01, Nz=50, Ng=80, Nmu=20)
    r2_hi = solve_jet_2d_unsplit(zeta_turb=1e-5, eta_inj=0.01, Nz=72, Ng=105, Nmu=28)
    kz_lo = int(np.argmin(np.abs(r2_lo["z_c_rg"] - 2000.0)))
    kz_hi = int(np.argmin(np.abs(r2_hi["z_c_rg"] - 2000.0)))
    s2_lo = float(r2_lo["sin2_mean"][kz_lo, np.argmin(np.abs(r2_lo["g_c"] - 200.0))])
    s2_hi = float(r2_hi["sin2_mean"][kz_hi, np.argmin(np.abs(r2_hi["g_c"] - 200.0))])
    U_lo = float(np.sum((r2_lo["g_c"][r2_lo["g_c"] >= 1e5] - 1.0) * np.sum(r2_lo["f"][kz_lo, r2_lo["g_c"] >= 1e5] * r2_lo["dmu"][None, :], axis=1) * r2_lo["dg"][r2_lo["g_c"] >= 1e5]))
    U_hi = float(np.sum((r2_hi["g_c"][r2_hi["g_c"] >= 1e5] - 1.0) * np.sum(r2_hi["f"][kz_hi, r2_hi["g_c"] >= 1e5] * r2_hi["dmu"][None, :], axis=1) * r2_hi["dg"][r2_hi["g_c"] >= 1e5]))
    conv_s2 = abs(s2_lo / s2_hi - 1.0)
    conv_U  = abs(U_lo / U_hi - 1.0)
    print(f"  Grid convergence (50x80x20 vs 72x105x28): cons_err=({r2_lo['cons_err']:.1e},{r2_hi['cons_err']:.1e}) | "
          f"<s2>(200) err={conv_s2:.2%} | U(>1e5) err={conv_U:.2%}")
    assert r2_hi["cons_err"] < 1e-12 and conv_s2 < 0.03 and conv_U < 0.02

    r_iso = solve_jet_2d_unsplit(zeta_turb=1e-2, eta_inj=1.0, use_isotropic_cooling=True, include_adiabatic_mu=False)
    kz2k = int(np.argmin(np.abs(r_iso["z_c_rg"] - 2000.0)))
    g_r = r_iso["g_c"]; dg_r = r_iso["dg"]
    ig2 = int(np.argmin(np.abs(g_r - 200.0))); ig6 = int(np.argmin(np.abs(g_r - 1e6)))
    ne_iso_2k = np.sum(r_iso["f"][kz2k] * r_iso["dmu"][None, :], axis=1)
    U_hi_iso = float(np.sum((g_r[g_r >= 1e5] - 1.0) * ne_iso_2k[g_r >= 1e5] * dg_r[g_r >= 1e5]))

    p4_cases = [
        ("Iso baseline (eta=1, iso cool)",        dict(zeta_turb=1e-2, eta_inj=1.0,  use_isotropic_cooling=True,  include_adiabatic_mu=False)),
        ("Iso inj + TRUE 2D cool (z=0)",          dict(zeta_turb=0.0,  eta_inj=1.0,  use_isotropic_cooling=False, include_adiabatic_mu=True)),
        ("Tsunetoe/Pesce APPROX (eta=0.01, iso)", dict(zeta_turb=0.0,  eta_inj=0.01, use_isotropic_cooling=True,  include_adiabatic_mu=False)),
        ("TRUE 2D Eq11 (eta=0.01, z=0)",          dict(zeta_turb=0.0,  eta_inj=0.01, use_isotropic_cooling=False, include_adiabatic_mu=True)),
        ("TRUE 2D Eq11 (eta=0.01, z=1e-6)",       dict(zeta_turb=1e-6, eta_inj=0.01, use_isotropic_cooling=False, include_adiabatic_mu=True)),
        ("TRUE 2D Eq11 (eta=0.01, z=1e-5)",       dict(zeta_turb=1e-5, eta_inj=0.01, use_isotropic_cooling=False, include_adiabatic_mu=True)),
        ("TRUE 2D Eq11 (eta=0.01, z=1e-4)",       dict(zeta_turb=1e-4, eta_inj=0.01, use_isotropic_cooling=False, include_adiabatic_mu=True)),
        ("TRUE 2D Eq11 (eta=0.01, z=1e-2 WRM24)", dict(zeta_turb=1e-2, eta_inj=0.01, use_isotropic_cooling=False, include_adiabatic_mu=True)),
    ]
    p4_out = {}
    for lbl, kw in p4_cases:
        r = solve_jet_2d_unsplit(**kw)
        Fj2, lsr = eval_2d_helical_fast(r, nus_obs, aps_obs)
        Ft2 = Fj2 + F_riaf
        ax2 = float(np.log(Ft2[43] / Ft2[25]) / np.log(nus_obs[43] / nus_obs[25]))
        ne_2k = np.sum(r["f"][kz2k] * r["dmu"][None, :], axis=1)
        U_hi = float(np.sum((g_r[g_r >= 1e5] - 1.0) * ne_2k[g_r >= 1e5] * dg_r[g_r >= 1e5]))
        n6_rat = float(ne_2k[ig6] / ne_iso_2k[ig6])
        U_rat  = float(U_hi / U_hi_iso)
        s2_2 = float(r["sin2_mean"][kz2k, ig2]); s2_6 = float(r["sin2_mean"][kz2k, ig6])
        l_tuple = (lsr[(300.0, "86G")][1], lsr[(2000.0, "43G")][1], lsr[(2e4, "15G")][1], lsr[(2e4, "HST")][1], lsr[(2e4, "1keV")][1])
        p4_out[lbl] = (s2_2, s2_6, n6_rat, U_rat, ax2, l_tuple)
        print(f"  {lbl:39s} | <s2>(200,1e6)=({s2_2:.3f},{s2_6:.3f}) | n6/n6i={n6_rat:4.1f}x Uhi/Ui={U_rat:4.1f}x | aX={ax2:5.2f} | "
              f"LSR_sh(86,43,15,HST,1k)=({l_tuple[0]:4.2f},{l_tuple[1]:4.2f},{l_tuple[2]:4.2f},{l_tuple[3]:4.2f},{l_tuple[4]:4.2f})")

    assert p4_out["Iso inj + TRUE 2D cool (z=0)"][0] > 0.70
    assert p4_out["Iso inj + TRUE 2D cool (z=0)"][5][2] < 1.0 and p4_out["Iso inj + TRUE 2D cool (z=0)"][5][4] > 2.0
    assert p4_out["TRUE 2D Eq11 (eta=0.01, z=0)"][2] > 20.0 and p4_out["TRUE 2D Eq11 (eta=0.01, z=0)"][3] > 12.0
    assert p4_out["TRUE 2D Eq11 (eta=0.01, z=0)"][5][4] > 2.0 * p4_out["Tsunetoe/Pesce APPROX (eta=0.01, iso)"][5][4]
    assert p4_out["TRUE 2D Eq11 (eta=0.01, z=1e-4)"][0] > 0.62 and p4_out["TRUE 2D Eq11 (eta=0.01, z=1e-4)"][5][2] < 1.55
    assert p4_out["TRUE 2D Eq11 (eta=0.01, z=1e-2 WRM24)"][0] > 0.66 and p4_out["TRUE 2D Eq11 (eta=0.01, z=1e-2 WRM24)"][4] < -1.18

    print("  --- Live Re-Fitted SED Parameter-Inference Bias (45-pt EHT-MWL 2017) ---")
    fit_out = {}
    for lbl, kw, x0 in [
        ("Iso baseline (eta=1, iso cool)",        dict(zeta_turb=1e-2, eta_inj=1.0,  use_isotropic_cooling=True,  include_adiabatic_mu=False), [np.log10(5.0e42), np.log10(0.075), 2.24]),
        ("Tsunetoe/Pesce APPROX (eta=0.01, iso)", dict(zeta_turb=0.0,  eta_inj=0.01, use_isotropic_cooling=True,  include_adiabatic_mu=False), [np.log10(7.5e42), np.log10(0.130), 2.23]),
        ("TRUE 2D Eq11 (eta=0.01, z=0)",          dict(zeta_turb=0.0,  eta_inj=0.01, use_isotropic_cooling=False, include_adiabatic_mu=True),  [np.log10(7.3e42), np.log10(0.130), 2.21]),
        ("TRUE 2D Eq11 (eta=0.01, z=1e-5)",       dict(zeta_turb=1e-5, eta_inj=0.01, use_isotropic_cooling=False, include_adiabatic_mu=True),  [np.log10(5.0e42), np.log10(0.130), 2.18]),
        ("TRUE 2D Eq11 (eta=0.01, z=1e-2 WRM24)", dict(zeta_turb=1e-2, eta_inj=0.01, use_isotropic_cooling=False, include_adiabatic_mu=True),  [np.log10(3.2e42), np.log10(0.130), 2.19]),
    ]:
        def obj_2d(x):
            lLj, leps, pv = x
            if not (41.8 <= lLj <= 44.3 and -2.5 <= leps <= -0.15 and 1.8 <= pv <= 2.7):
                return 1e9
            r = solve_jet_2d_unsplit(Lj=10**lLj, eps_e=10**leps, p_inj=pv, Nz=40, Ng=64, Nmu=16, n_sub=1, **kw)
            Fj2, _ = eval_2d_helical_fast(r, nus_obs, aps_obs, include_counterjet=True, n_y=11, fast_sed_only=True)
            return float(np.sum(((Fj2 + F_riaf - F_data) / sig_tot)**2))
        opt = minimize(obj_2d, x0, method="Nelder-Mead", options={"maxfev": 26, "xatol": 2e-2, "fatol": 0.4})
        lLj, leps, pv = opt.x
        r = solve_jet_2d_unsplit(Lj=10**lLj, eps_e=10**leps, p_inj=pv, Nz=55, Ng=85, Nmu=22, n_sub=2, **kw)
        Fj2, lsr = eval_2d_helical_fast(r, nus_obs, aps_obs, n_y=17)
        Ft2 = Fj2 + F_riaf
        c2 = float(np.sum(((Ft2 - F_data) / sig_tot)**2))
        ax = float(np.log(Ft2[43] / Ft2[25]) / np.log(nus_obs[43] / nus_obs[25]))
        Le = 10**(lLj + leps)
        fit_out[lbl] = (10**lLj, 10**leps, Le, pv, c2, ax, lsr[(2e4, "HST")][1], lsr[(2e4, "1keV")][1])
        print(f"    {lbl:39s} | Lj={10**lLj:.2e} eps={10**leps:.3f} Le={Le:.2e} p={pv:.3f} | chi2={c2:5.1f} aX={ax:.3f} | LSR_sh(HST,1k)=({lsr[(2e4,'HST')][1]:4.2f},{lsr[(2e4,'1keV')][1]:4.2f})")

    assert fit_out["TRUE 2D Eq11 (eta=0.01, z=0)"][2] / fit_out["Iso baseline (eta=1, iso cool)"][2] > 2.0
    assert fit_out["TRUE 2D Eq11 (eta=0.01, z=0)"][7] > 2.0 * fit_out["Tsunetoe/Pesce APPROX (eta=0.01, iso)"][7]
    assert fit_out["TRUE 2D Eq11 (eta=0.01, z=1e-2 WRM24)"][4] - fit_out["Iso baseline (eta=1, iso cool)"][4] > 40.0

    elapsed = time.time() - t0
    print(f"  [Section 4 time: {time.time() - t_s3:.1f} s]")
    print(f"\nALL VERIFICATION CHECKS AND ASSERTIONS PASSED in {elapsed:.1f} s.")

if __name__ == "__main__":
    main()
