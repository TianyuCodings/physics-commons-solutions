#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-001794 (PC-1794) — Revision Round 2:
Primordial Neutrino Lepton Asymmetries for eV-Scale 3+1 LSND / MiniBooNE Sterile
Neutrinos Using 2025-2026 Cosmological Bounds (with Full (Ny, Lambda) Convergence,
Fine Two-Sign Uniform-Asymmetry Scan, Fine 2D (xi_0, T_h) Sequential Collisional ->
2+1 MSW Scan on Both Signs of xi_0, and L150/N121 & L300/N181 Convergence Checks).

Self-contained Python 3 script using stdlib, numpy, and scipy ONLY (no network).
Reproduces every analytical identity, solver validation, literature cross-check
(Abazajian et al. astro-ph/0410175, Saviano et al. 1302.1200, Domcke et al.
2510.02438), convergence matrix, fine two-sign scan, fine 2D (xi_0, T_h) sequential
handoff scan on both signs of xi_0, and sampled Regime II/III scans reported in
SOLUTION.md, README.md, and CHANGES.md.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import math
import multiprocessing as mp
import resource
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.special import kn, roots_laguerre

T_START_GLOBAL = time.time()

# =============================================================================
# PHYSICAL CONSTANTS & PUBLISHED EXPERIMENTAL / COSMOLOGICAL PARAMETERS
# =============================================================================
GF = 1.1663787e-11       # MeV^-2
M_E = 0.51099895         # MeV
M_MU = 105.6583755       # MeV
M_W = 80377.0            # MeV
M_Z = 91187.6            # MeV
M_P_RED = 2.43536e21     # Reduced Planck mass M_Pl / sqrt(8 pi), MeV
SW2 = 0.22305            # On-shell 1 - M_W^2/M_Z^2 (Domcke et al. 2502.14960)
DELTA_M_NP = 1.29333236  # m_n - m_p, MeV
TAU_N = 878.4            # Neutron lifetime, s
HBAR_MEV_S = 6.582119569e-22  # MeV * s
ZETA3 = 1.2020569031595942

# COFLASY momentum-averaged active-active parameters (Domcke et al. 2502.14960, 2510.02438)
F_FD = 0.995             # Fermi-Dirac collision correction factor (2502.14960 Eq. B.23)
EPS_FD = 0.049           # Pauli-blocking correction factor (2502.14960 Eq. B.24)
TH12 = np.arcsin(np.sqrt(0.307))
TH13 = np.arcsin(np.sqrt(0.0220))
TH23 = np.arcsin(np.sqrt(0.546))
DM21_EV2 = 7.53e-5
DM31_NH_EV2 = +2.528e-3
DM31_IH_EV2 = -2.453e-3

# Published 2025-2026 cosmological bounds (verified directly from downloaded arXiv sources)
YP_LBT26_MEAN = 0.2458        # Aver et al. 2601.22238 (LBT Yp IV)
YP_LBT26_SIG = 0.0013
YP_PDG24_MEAN = 0.245         # PDG 2024 conservative check
YP_PDG24_SIG = 0.003
DNEFF_GH26_95 = 0.107         # Goldstein & Hill 2603.13226 (95% CL, Delta N_eff >= 0)
MEFF_CHENG_NO_FIX = 0.0560    # Cheng et al. 2612.35388 Case B.2.2 NO fixed N_eff^act (95% CL; max of 12 massive-active SPA+DESI)
MEFF_CHENG_IO_FIX = 0.0462    # Cheng et al. 2612.35388 Case B.2.2 IO fixed N_eff^act (95% CL)
MEFF_CHENG_IO_MAX = 0.0528    # Max of all 6 massive-active IO SPA+DESI models (Case A.2.3 IO, 2612.35388)
MEFF_CHENG_MAX_DESI = 0.0756  # Max of all 16 SPA+DESI models incl. 4 massless-active cases (Case B.1.2, 2612.35388)
MEFF_CHENG_SPA_ONLY = 0.212   # Most conservative SPA-only (no DESI) upper bound (Case B.1.1, 2612.35388)
SUM_MNU_DESI_LCDM = 0.0642    # DESI DR2 2503.14738 LambdaCDM CamSpec (95% CL)
SUM_MNU_DESI_W0WA = 0.163     # DESI DR2 2503.14738 w0waCDM (95% CL)

# =============================================================================
# SHARED C^2-SMOOTH e+- THERMODYNAMICS TABLES (O(1) HORNER SPLINE EVALUATION)
# =============================================================================
def _epm_thermo_exact(x):
    """Dimensionless (rho_e/T^4, P_e/T^4, (1/T^3)d(rho_e)/dT) for x = m_e / T."""
    if x > 60.0:
        return 0.0, 0.0, 0.0
    u = np.linspace(1e-5, 35.0, 1200)
    E = np.sqrt(u * u + x * x)
    ex = np.exp(np.minimum(E, 500.0))
    f = 1.0 / (ex + 1.0)
    fp = ex / ((ex + 1.0) ** 2)
    rho = (2.0 / np.pi**2) * np.trapezoid(u * u * E * f, u)
    P = (2.0 / (3.0 * np.pi**2)) * np.trapezoid((u**4 / E) * f, u)
    drho_dT = (2.0 / np.pi**2) * np.trapezoid(u * u * (E**2) * fp, u)
    return rho, P, drho_dT

_LOG_T_GRID = np.linspace(np.log(0.015), np.log(120.0), 400)
_RHO_E_ARR = np.empty_like(_LOG_T_GRID)
_P_E_ARR = np.empty_like(_LOG_T_GRID)
_DRHO_E_ARR = np.empty_like(_LOG_T_GRID)
for _i, _lt in enumerate(_LOG_T_GRID):
    _r, _p, _dr = _epm_thermo_exact(M_E / np.exp(_lt))
    _RHO_E_ARR[_i], _P_E_ARR[_i], _DRHO_E_ARR[_i] = _r, _p, _dr

_SPL_RHO_E = CubicSpline(_LOG_T_GRID, _RHO_E_ARR)
_SPL_P_E = CubicSpline(_LOG_T_GRID, _P_E_ARR)
_SPL_DRHO_E = CubicSpline(_LOG_T_GRID, _DRHO_E_ARR)

_LT0 = float(_LOG_T_GRID[0])
_DLT = float(_LOG_T_GRID[1] - _LOG_T_GRID[0])
_INV_DLT = 1.0 / _DLT
_NSEG_T = len(_LOG_T_GRID) - 1
_RHO_C = [tuple(float(_SPL_RHO_E.c[k, i]) for k in range(4)) for i in range(_NSEG_T)]
_P_C = [tuple(float(_SPL_P_E.c[k, i]) for k in range(4)) for i in range(_NSEG_T)]
_DR_C = [tuple(float(_SPL_DRHO_E.c[k, i]) for k in range(4)) for i in range(_NSEG_T)]
_R0_HIGH = 7.0 * np.pi**2 / 60.0
_ZG_LOW = (11.0 / 4.0) ** (1.0 / 3.0)

def fast_epm(T_g):
    if T_g < 0.015:
        return 0.0, 0.0, 0.0
    if T_g > 120.0:
        return _R0_HIGH, _R0_HIGH / 3.0, 4.0 * _R0_HIGH
    x = (math.log(T_g) - _LT0) * _INV_DLT
    i = int(x)
    if i >= _NSEG_T:
        i = _NSEG_T - 1
    elif i < 0:
        i = 0
    dt = (x - i) * _DLT
    a0, a1, a2, a3 = _RHO_C[i]
    b0, b1, b2, b3 = _P_C[i]
    d0, d1, d2, d3 = _DR_C[i]
    return (((a0 * dt + a1) * dt + a2) * dt + a3,
            ((b0 * dt + b1) * dt + b2) * dt + b3,
            ((d0 * dt + d1) * dt + d2) * dt + d3)

_S_EM_LOW = 4.0 * np.pi**2 / 45.0
_S_EM_HIGH = (4.0 * np.pi**2 / 45.0) * (11.0 / 4.0)
_ZG_GRID = np.empty_like(_LOG_T_GRID)
for _i in range(len(_LOG_T_GRID) - 1, -1, -1):
    _Tcm = math.exp(_LOG_T_GRID[_i])
    lo, hi = 1.0, _ZG_LOW + 1e-4
    for _ in range(45):
        mid = 0.5 * (lo + hi)
        _r, _p, _ = fast_epm(mid * _Tcm)
        if (_S_EM_LOW + _r + _p) * mid**3 < _S_EM_HIGH:
            lo = mid
        else:
            hi = mid
    _ZG_GRID[_i] = 0.5 * (lo + hi)

_SPL_ZG = CubicSpline(_LOG_T_GRID, _ZG_GRID)
_ZG_C = [tuple(float(_SPL_ZG.c[k, i]) for k in range(4)) for i in range(_NSEG_T)]

def fast_zg(T_cm):
    if T_cm >= 120.0:
        return 1.0
    if T_cm <= 0.015:
        return _ZG_LOW
    x = (math.log(T_cm) - _LT0) * _INV_DLT
    i = int(x)
    if i >= _NSEG_T:
        i = _NSEG_T - 1
    elif i < 0:
        i = 0
    dt = (x - i) * _DLT
    c0, c1, c2, c3 = _ZG_C[i]
    return ((c0 * dt + c1) * dt + c2) * dt + c3

def xi_from_tilde(t_xi):
    """Exact inverse of xi + xi^3 / pi^2 = t_xi."""
    arg = 3.0 * math.sqrt(3.0) / (2.0 * math.pi) * t_xi
    return (2.0 * math.pi / math.sqrt(3.0)) * math.sinh(math.asinh(arg) / 3.0)

def _r_init_exact(xi):
    y = np.linspace(0.0, 40.0 + max(0.0, xi), 2000)
    f = 1.0 / (np.exp(np.clip(y - xi, -500.0, 500.0)) + 1.0)
    return float(np.trapezoid(y * y * f, y) / (1.5 * ZETA3))

_XI_TAB = np.linspace(-8.0, 8.0, 401)
_R_INIT_SPL = CubicSpline(_XI_TAB, np.array([_r_init_exact(x) for x in _XI_TAB]))
_XI0_TAB = float(_XI_TAB[0])
_DXI_TAB = float(_XI_TAB[1] - _XI_TAB[0])
_INV_DXI = 1.0 / _DXI_TAB
_NSEG_XI = len(_XI_TAB) - 1
_RINIT_C = [tuple(float(_R_INIT_SPL.c[k, i]) for k in range(4)) for i in range(_NSEG_XI)]

def r_init_from_xi(xi):
    if -8.0 <= xi <= 8.0:
        x = (xi - _XI0_TAB) * _INV_DXI
        i = int(x)
        if i >= _NSEG_XI:
            i = _NSEG_XI - 1
        elif i < 0:
            i = 0
        dt = (x - i) * _DXI_TAB
        c0, c1, c2, c3 = _RINIT_C[i]
        return ((c0 * dt + c1) * dt + c2) * dt + c3
    return _r_init_exact(xi)

def D0_from_xi(xi):
    """Dimensionless asymmetry D0 = (n_+ - n_-)/(2 n_std) = (pi^2 / (9 zeta3)) (xi + xi^3/pi^2)."""
    return (np.pi**2 / (9.0 * ZETA3)) * (xi + xi**3 / np.pi**2)

def L_from_xi(xi):
    """Normalized lepton number per flavor L_a = (n_a - nb_a)/T_cm^3 = (xi + xi^3/pi^2)/6."""
    return (xi + xi**3 / np.pi**2) / 6.0

def xi_from_L(L_val):
    return xi_from_tilde(6.0 * L_val)


# =============================================================================
# MODULE 1: BORN WEAK-RATE BBN Y_p SOLVER (CALIBRATED TO PRIMAT SBBN = 0.2470)
# =============================================================================
_GL_U, _GL_W = roots_laguerre(48)
_LEG_T, _LEG_W = np.polynomial.legendre.leggauss(32)

def _compute_born_vacuum_phase_space():
    pmax = math.sqrt(DELTA_M_NP**2 - M_E**2)
    t, w = np.polynomial.legendre.leggauss(64)
    k = 0.5 * pmax * (t + 1.0)
    wk = 0.5 * pmax * w
    E = np.sqrt(k**2 + M_E**2)
    I_vac = float(np.sum(wk * (k**2) * (DELTA_M_NP - E)**2))
    gamma_n = HBAR_MEV_S / TAU_N
    return I_vac, gamma_n / I_vac

I_VAC_BORN, A_BORN = _compute_born_vacuum_phase_space()
T_NUC_CAL = 0.074446  # Calibrated to match PRIMAT Y_p^SBBN = 0.24700

def born_np_rates(T_g, T_cm, f_nue_fn, f_anue_fn):
    u, w = _GL_U, _GL_W
    fac_u = np.exp(u)
    q = DELTA_M_NP

    E_nu = u * T_cm
    E_e = E_nu + q
    k_e = np.sqrt(np.maximum(E_e**2 - M_E**2, 0.0))
    f_e = 1.0 / (np.exp(np.minimum(E_e / T_g, 500.0)) + 1.0)
    lam_1 = A_BORN * T_cm * np.sum(w * fac_u * E_nu**2 * k_e * E_e * f_nue_fn(u) * (1.0 - f_e))

    E_e2 = M_E + u * T_g
    k_e2 = np.sqrt(np.maximum(E_e2**2 - M_E**2, 0.0))
    E_nu2 = E_e2 + q
    f_ep = 1.0 / (np.exp(np.minimum(E_e2 / T_g, 500.0)) + 1.0)
    lam_2 = A_BORN * T_g * np.sum(w * fac_u * E_nu2**2 * E_e2 * k_e2 * f_ep * (1.0 - f_anue_fn(E_nu2 / T_cm)))

    pmax = math.sqrt(q**2 - M_E**2)
    k_e3 = 0.5 * pmax * (_LEG_T + 1.0)
    wk3 = 0.5 * pmax * _LEG_W
    E_e3 = np.sqrt(k_e3**2 + M_E**2)
    E_nu3 = q - E_e3
    f_e3 = 1.0 / (np.exp(np.minimum(E_e3 / T_g, 500.0)) + 1.0)
    f_anu3 = f_anue_fn(E_nu3 / T_cm)
    lam_3 = A_BORN * np.sum(wk3 * E_nu3**2 * k_e3**2 * (1.0 - f_anu3) * (1.0 - f_e3))
    lam_6 = A_BORN * np.sum(wk3 * E_nu3**2 * k_e3**2 * f_e3 * f_anu3)

    E_e4 = q + u * T_g
    k_e4 = np.sqrt(np.maximum(E_e4**2 - M_E**2, 0.0))
    E_nu4 = E_e4 - q
    f_e4 = 1.0 / (np.exp(np.minimum(E_e4 / T_g, 500.0)) + 1.0)
    lam_4 = A_BORN * T_g * np.sum(w * fac_u * E_nu4**2 * E_e4 * k_e4 * f_e4 * (1.0 - f_nue_fn(E_nu4 / T_cm)))

    E_nu5 = (q + M_E) + u * T_cm
    E_e5 = E_nu5 - q
    k_e5 = np.sqrt(np.maximum(E_e5**2 - M_E**2, 0.0))
    f_ep5 = 1.0 / (np.exp(np.minimum(E_e5 / T_g, 500.0)) + 1.0)
    lam_5 = A_BORN * T_cm * np.sum(w * fac_u * E_nu5**2 * k_e5 * E_e5 * f_anue_fn(E_nu5 / T_cm) * (1.0 - f_ep5))

    return float(lam_1 + lam_2 + lam_3), float(lam_4 + lam_5 + lam_6)

def solve_Yp_from_spectra(f_nue_fn, f_anue_fn, dNeff_total, T_nuc=T_NUC_CAL):
    T_cm_end = T_nuc / _ZG_LOW
    for _ in range(10):
        T_cm_end *= T_nuc / (fast_zg(T_cm_end) * T_cm_end)
    T_start = 5.0
    u_end = math.log(T_start / T_cm_end)

    def rhs(u, y):
        T_cm = T_start * math.exp(-u)
        zg = fast_zg(T_cm)
        T_g = zg * T_cm
        re, _, _ = fast_epm(T_g)
        eps_em = (np.pi**2 / 15.0 + re) * T_g**4
        eps_nu = (7.0 * np.pi**2 / 120.0) * (3.044 + dNeff_total) * T_cm**4
        H = math.sqrt((eps_em + eps_nu) / (3.0 * M_P_RED**2))
        gn2p, gp2n = born_np_rates(T_g, T_cm, f_nue_fn, f_anue_fn)
        Xn = y[0]
        return [(gp2n * (1.0 - Xn) - gn2p * Xn) / H]

    gn0, gp0 = born_np_rates(fast_zg(T_start) * T_start, T_start, f_nue_fn, f_anue_fn)
    Xn0 = gp0 / (gp0 + gn0)
    sol = solve_ivp(rhs, [0.0, u_end], [Xn0], method='Radau', t_eval=[u_end], rtol=1e-7, atol=1e-9)
    return 2.0 * float(sol.y[0, -1])

def solve_Yp_thermal(xi_e, dNeff_total=0.0):
    fnu = lambda y: 1.0 / (np.exp(np.clip(y - xi_e, -500.0, 500.0)) + 1.0)
    fanu = lambda y: 1.0 / (np.exp(np.clip(y + xi_e, -500.0, 500.0)) + 1.0)
    return solve_Yp_from_spectra(fnu, fanu, dNeff_total)

def Yp_domcke_fit(xi_e, dNeff, dT=0.0):
    """Published PRIMAT fit from Domcke et al. (2510.02438) Eq. (2.22a)."""
    return 0.2470 * np.exp(
        -0.961 * xi_e - 0.185 * xi_e**2 + 0.001 * xi_e**3
        + 0.053 * dNeff - 0.682 * dT + 0.72 * dT**2
        + 0.011 * xi_e * dNeff - 3.5 * xi_e * dT - 0.9 * xi_e**2 * dT
        + 2.2 * xi_e * dT**2 + 0.016 * dNeff * dT
    )


# =============================================================================
# MODULE 2: MOMENTUM-RESOLVED 3+1 BOLTZMANN SOLVER (UNIFORM / FIXED-FLAVOR)
# =============================================================================
def solve_boltzmann_3p1(dm41_eV2, Ue4_sq, Umu4_sq, Utau4_sq, xi_ini,
                        T_ini=40.0, T_fin=1.0, Ny=25, ymax=14.0, rtol=1e-5, atol=1e-7,
                        return_spectra=False, compute_Yp=True, T_eval_list=None):
    """
    Momentum-resolved 3+1 active-sterile Boltzmann solver with dynamical active
    distributions f_a(y), fb_a(y), sterile distributions f_s(y), fb_s(y),
    lepton-number evolution L_a(T), and oscillation-averaged denominator V_z^2 + D^2 + V_x^2.
    Uses L-stable Radau throughout for strict warning-free numerical stability.
    """
    dm41 = dm41_eV2 * 1e-12
    Usq = np.array([Ue4_sq, Umu4_sq, Utau4_sq], dtype=float)
    sin2_2th = 4.0 * Usq * (1.0 - Usq)
    cos2th = np.sqrt(np.maximum(1.0 - sin2_2th, 0.0))

    t_g, w_g = np.polynomial.legendre.leggauss(Ny)
    y = 0.5 * (ymax - 0.15) * t_g + 0.5 * (ymax + 0.15)
    wy = 0.5 * (ymax - 0.15) * w_g
    f0 = 1.0 / (np.exp(y) + 1.0)
    wy2 = wy * y**2
    wy3 = wy * y**3
    norm_n = float(np.sum(wy2 * f0))
    norm_e = float(np.sum(wy3 * f0))

    y0 = np.zeros(8 * Ny + 3)
    for a in range(3):
        xi = xi_ini[a]
        y0[a*Ny:(a+1)*Ny] = 1.0 / (np.exp(np.clip(y - xi, -500.0, 500.0)) + 1.0)
        y0[(3+a)*Ny:(4+a)*Ny] = 1.0 / (np.exp(np.clip(y + xi, -500.0, 500.0)) + 1.0)
        y0[8*Ny + a] = L_from_xi(xi)

    C_e_epm = np.array([0.68, 0.33, 0.33])
    C_nu_part = np.array([0.59, 0.59, 0.59])
    if T_eval_list is not None:
        all_T = sorted(set(T_eval_list), reverse=True)
        u_eval = [math.log(T_ini / T) for T in all_T]
        u_end = u_eval[-1]
    else:
        all_T = [T_fin]
        u_end = math.log(T_ini / T_fin)
        u_eval = [u_end]

    c_nu_e = 7.0 * np.pi**2 / (240.0 * norm_e)
    inv_3mp2 = 1.0 / (3.0 * M_P_RED**2)
    inv_2pi2 = 1.0 / (2.0 * np.pi**2)
    inv_MW2 = 1.0 / (M_W**2)
    inv_MZ2 = 1.0 / (M_Z**2)
    c_vth_y = -(8.0 * math.sqrt(2.0) * GF / 3.0) * y
    c_vl = math.sqrt(2.0) * GF
    dm_over_2y = dm41 / (2.0 * y)
    pi2_15 = np.pi**2 / 15.0
    inv_r0 = 1.0 / _R0_HIGH

    def rhs(u, st):
        T_cm = T_ini * math.exp(-u)
        zg = fast_zg(T_cm)
        T_g = zg * T_cm
        re, _, _ = fast_epm(T_g)
        T_g4 = T_g**4
        T_cm4 = T_cm**4
        eps_e = re * T_g4
        eps_em = (pi2_15 + re) * T_g4
        e_fac = min(1.0, re * inv_r0)

        f_s = st[6*Ny:7*Ny]
        fb_s = st[7*Ny:8*Ny]
        L_vec = st[8*Ny:8*Ny+3]

        sum_e_nu = float(np.dot(wy3, f_s + fb_s))
        for a in range(3):
            sum_e_nu += float(np.dot(wy3, st[a*Ny:(a+1)*Ny] + st[(3+a)*Ny:(4+a)*Ny]))
        eps_nu_tot = c_nu_e * sum_e_nu * T_cm4
        H = math.sqrt((eps_em + eps_nu_tot) * inv_3mp2)
        invH = 1.0 / H

        T_cm3 = T_cm * T_cm * T_cm
        dn_vec = L_vec * T_cm3
        dn_sum = float(dn_vec[0] + dn_vec[1] + dn_vec[2])

        Delta = dm_over_2y / T_cm
        out = np.zeros_like(st)
        dfs = np.zeros(Ny)
        dfbs = np.zeros(Ny)
        dL = np.zeros(3)
        zg4 = zg**4
        GF2_y_T5 = (GF * GF) * y * (T_cm4 * T_cm)

        for a in range(3):
            if Usq[a] == 0.0:
                continue
            fa = st[a*Ny:(a+1)*Ny]
            fba = st[(3+a)*Ny:(4+a)*Ny]
            rho_nua = c_nu_e * float(np.dot(wy3, fa + fba)) * T_cm4
            if a == 0:
                V_th = c_vth_y * (T_cm * (eps_e * inv_MW2 + rho_nua * inv_MZ2))
            else:
                V_th = c_vth_y * (T_cm * (rho_nua * inv_MZ2))
            V_L = c_vl * (dn_vec[a] + dn_sum)

            Gam = (C_e_epm[a] * e_fac * zg4 + C_nu_part[a]) * GF2_y_T5
            D = 0.5 * Gam
            Vx2 = (Delta * Delta) * sin2_2th[a]
            base_z = -Delta * cos2th[a] + V_th
            Vz_nu = base_z + V_L
            Vz_anu = base_z - V_L

            num = 0.5 * D * Vx2
            G_nu = num / (Vz_nu * Vz_nu + D * D + Vx2)
            G_anu = num / (Vz_anu * Vz_anu + D * D + Vx2)

            r_nu = G_nu * (fa - f_s)
            r_anu = G_anu * (fba - fb_s)

            xi_a = xi_from_L(L_vec[a])
            feq_nu = 1.0 / (np.exp(np.clip(y - xi_a, -500.0, 500.0)) + 1.0)
            feq_anu = 1.0 / (np.exp(np.clip(y + xi_a, -500.0, 500.0)) + 1.0)
            Gam_rep = Gam * e_fac
            out[a*Ny:(a+1)*Ny] = (-r_nu + Gam_rep * (feq_nu - fa)) * invH
            out[(3+a)*Ny:(4+a)*Ny] = (-r_anu + Gam_rep * (feq_anu - fba)) * invH
            dfs += r_nu
            dfbs += r_anu
            dL[a] = -float(np.dot(wy2, r_nu - r_anu)) * inv_2pi2

        out[6*Ny:7*Ny] = dfs * invH
        out[7*Ny:8*Ny] = dfbs * invH
        out[8*Ny:8*Ny+3] = dL * invH
        return out

    sol = solve_ivp(rhs, [0.0, u_end], y0, method='Radau', t_eval=u_eval, rtol=rtol, atol=atol)

    m4 = math.sqrt(abs(dm41_eV2))
    def unpack_col(col_idx, do_yp):
        st = sol.y[:, col_idx]
        f_a = [st[a*Ny:(a+1)*Ny] for a in range(3)]
        fb_a = [st[(3+a)*Ny:(4+a)*Ny] for a in range(3)]
        f_s = st[6*Ny:7*Ny]
        fb_s = st[7*Ny:8*Ny]
        L_vec = st[8*Ny:8*Ny+3]
        dNeff_s = float(np.dot(wy3, f_s + fb_s) / (2.0 * norm_e))
        sum_e = sum(np.dot(wy3, f_a[a] + fb_a[a]) for a in range(3)) + np.dot(wy3, f_s + fb_s)
        dNeff_tot = float(sum_e / (2.0 * norm_e) - 3.0)
        Rn_s = float(np.dot(wy2, f_s + fb_s) / (2.0 * norm_n))
        xi_fin = np.array([xi_from_L(L_vec[a]) for a in range(3)])
        Yp_born = None
        if do_yp:
            fnu_c = np.clip(f_a[0], 0.0, 1.0)
            fanu_c = np.clip(fb_a[0], 0.0, 1.0)
            def mk_spec(arr, xi_tail):
                feq_g = 1.0 / (np.exp(np.clip(y - xi_tail, -500.0, 500.0)) + 1.0)
                ratio_g = np.clip(arr / np.maximum(feq_g, 1e-30), 0.0, 5.0)
                def fn(yv):
                    feq = 1.0 / (np.exp(np.clip(yv - xi_tail, -500.0, 500.0)) + 1.0)
                    rat = np.interp(yv, y, ratio_g, left=ratio_g[0], right=1.0)
                    return np.clip(rat * feq, 0.0, 1.0)
                return fn
            Yp_born = solve_Yp_from_spectra(mk_spec(fnu_c, xi_fin[0]), mk_spec(fanu_c, -xi_fin[0]), dNeff_tot)
        res = dict(dNeff_s=dNeff_s, dNeff_tot=dNeff_tot, Rn_s=Rn_s, m_eff_s=m4*Rn_s,
                   xi_vec=xi_fin, L_vec=L_vec, Yp=Yp_born, ok=sol.success)
        if return_spectra:
            res.update(y=y, f_a=f_a, fb_a=fb_a, f_s=f_s, fb_s=fb_s)
        return res

    if T_eval_list is not None:
        return {T: unpack_col(idx, compute_Yp and abs(T - 1.0) < 1e-9) for idx, T in enumerate(all_T)}
    return unpack_col(-1, compute_Yp)


# =============================================================================
# MODULE 3: TWO-WAY COUPLED 3+1 COFLASY QKE + MOMENTUM-RESOLVED STERILE BOLTZMANN
# =============================================================================
GL3 = np.diag([SW2 + 0.5, SW2 - 0.5, SW2 - 0.5])
GR3 = np.diag([SW2, SW2, SW2])
GL3_2 = GL3 @ GL3
GR3_2 = GR3 @ GR3
GLR3_2 = GL3_2 + GR3_2
I3 = np.eye(3)

def _build_U3():
    def rot(i, j, th):
        R = np.eye(3)
        c, s = np.cos(th), np.sin(th)
        R[i, i] = c; R[j, j] = c; R[i, j] = s; R[j, i] = -s
        return R
    return rot(1, 2, TH23) @ rot(0, 2, TH13) @ rot(0, 1, TH12)

U_PMNS = _build_U3()

def _pack_h3(M):
    return np.array([M[0,0].real, M[1,1].real, M[2,2].real,
                     M[0,1].real, M[0,1].imag,
                     M[0,2].real, M[0,2].imag,
                     M[1,2].real, M[1,2].imag])

def _unpack_h3(v):
    M = np.zeros((3, 3), dtype=np.complex128)
    M[0,0] = v[0]; M[1,1] = v[1]; M[2,2] = v[2]
    M[0,1] = v[3] + 1j*v[4]; M[1,0] = v[3] - 1j*v[4]
    M[0,2] = v[5] + 1j*v[6]; M[2,0] = v[5] - 1j*v[6]
    M[1,2] = v[7] + 1j*v[8]; M[2,1] = v[7] - 1j*v[8]
    return M

def solve_coupled_3p1(xi_ini, dm41_eV2=1.2, Ue4_sq=0.02739, Umu4_sq=0.02739, Utau4_sq=0.0,
                      ordering='NH', T_ini=30.0, T_ave=1.0, Ny=14, ymax=14.0,
                      include_sterile=True, rtol=1e-4, atol=1e-5):
    """
    Two-way coupled 3x3 active-active COFLASY QKE (Domcke et al. 2502.14960/2510.02438,
    adiabatic V_s^active = 0) + Ny-mode momentum-resolved active-sterile Boltzmann solver
    with particle, lepton-number, and energy backreaction.
    """
    dm31 = DM31_NH_EV2 if ordering == 'NH' else DM31_IH_EV2
    H0_3 = U_PMNS @ np.diag([0.0, DM21_EV2, dm31]) * 1e-12 @ U_PMNS.T

    dm41 = dm41_eV2 * 1e-12
    Usq = np.array([Ue4_sq, Umu4_sq, Utau4_sq]) if include_sterile else np.zeros(3)
    sin2_2th = 4.0 * Usq * (1.0 - Usq)
    cos2th = np.sqrt(np.maximum(1.0 - sin2_2th, 0.0))

    t_g, w_g = np.polynomial.legendre.leggauss(Ny)
    y = 0.5 * (ymax - 0.15) * t_g + 0.5 * (ymax + 0.15)
    wy = 0.5 * (ymax - 0.15) * w_g
    f0 = 1.0 / (np.exp(y) + 1.0)
    wy2 = wy * y**2
    wy3 = wy * y**3
    norm_n = float(np.sum(wy2 * f0))
    norm_e = float(np.sum(wy3 * f0))

    xi_e, xi_mu, xi_tau = xi_ini
    r0 = np.diag([r_init_from_xi(xi_e), r_init_from_xi(xi_mu), r_init_from_xi(xi_tau)]).astype(np.complex128)
    rb0 = np.diag([r_init_from_xi(-xi_e), r_init_from_xi(-xi_mu), r_init_from_xi(-xi_tau)]).astype(np.complex128)

    y0 = np.zeros(20 + 2 * Ny)
    y0[0:9] = _pack_h3(r0)
    y0[9:18] = _pack_h3(rb0)
    y0[18] = 1.0
    y0[19] = 1.0

    u_end = math.log(T_ini / T_ave)
    C_VAC = np.pi**2 / (36.0 * ZETA3)
    C_VC = 2.0 * np.sqrt(2.0) * (7.0 * np.pi**4 / (180.0 * ZETA3)) * GF / M_W**2
    C_NUE = 32.0 * F_FD * (1.0 - EPS_FD) * GF**2 / np.pi**3
    C_ANN = 8.0 * F_FD * GF**2 / np.pi**3
    C_NN = 2.0 * F_FD * GF**2 / np.pi**3
    C_DE_ANN = 128.0 * F_FD * GF**2 / np.pi**5
    C_DE_SC = 112.0 * F_FD * GF**2 / np.pi**5
    C_e_epm = np.array([0.68, 0.33, 0.33])
    C_nu_part = np.array([0.59, 0.59, 0.59])

    def rhs(u, state):
        T_cm = T_ini * math.exp(-u)
        r = _unpack_h3(state[0:9])
        rb = _unpack_h3(state[9:18])
        z_nu = state[18]
        z_g = state[19]
        f_s = state[20:20+Ny]
        fb_s = state[20+Ny:20+2*Ny]
        T_g = z_g * T_cm

        rho_e_dim, P_e_dim, drho_e_dT_dim = fast_epm(T_g)
        eps_g = (np.pi**2 / 15.0) * T_g**4
        eps_e = rho_e_dim * T_g**4
        P_e = P_e_dim * T_g**4
        tr_sum = np.trace(r).real + np.trace(rb).real
        eps_nu_act = (7.0 * np.pi**2 / 240.0) * tr_sum * (z_nu * T_cm)**4
        eps_s = (7.0 * np.pi**2 / 120.0) * (np.dot(wy3, f_s + fb_s) / (2.0 * norm_e)) * T_cm**4
        H = math.sqrt((eps_g + eps_e + eps_nu_act + eps_s) / (3.0 * M_P_RED**2))
        invH = 1.0 / H

        H_vac3 = (C_VAC / (z_nu * T_cm)) * H0_3
        EP_ee = rho_e_dim + P_e_dim
        x_mu = M_MU / T_g
        EP_mumu = (2.0 / np.pi**2) * (x_mu**3) * kn(3, x_mu) if x_mu < 40.0 else 0.0
        V_c3 = -C_VC * z_nu * (z_g**4) * (T_cm**5) * np.diag([EP_ee, EP_mumu, 0.0])
        H_act = H_vac3 + V_c3

        e_fac = min(1.0, rho_e_dim / _R0_HIGH)
        T5 = T_cm**5
        c_nue = C_NUE * T5 * (z_g**4) * z_nu * e_fac
        I_nue = c_nue * (2.0 * (GL3 @ r @ GL3) - (r @ GL3_2 + GL3_2 @ r))
        Ib_nue = c_nue * (2.0 * (GL3 @ rb @ GL3) - (rb @ GL3_2 + GL3_2 @ rb))

        c_ann = C_ANN * T5 / (z_nu**3) * e_fac
        z_g8 = z_g**8; z_n8 = z_nu**8
        I_ann = c_ann * (2.0 * GLR3_2 * z_g8 - (r @ GL3 @ rb @ GL3 + GL3 @ rb @ GL3 @ r
                                              + r @ GR3 @ rb @ GR3 + GR3 @ rb @ GR3 @ r) * z_n8)
        Ib_ann = c_ann * (2.0 * GLR3_2 * z_g8 - (rb @ GL3 @ r @ GL3 + GL3 @ r @ GL3 @ rb
                                               + rb @ GR3 @ r @ GR3 + GR3 @ r @ GR3 @ rb) * z_n8)

        c_nn = C_NN * T5 * (z_nu**5)
        tr_rrb = np.trace(r @ rb).real
        I_nn = c_nn * (2.0 * tr_rrb * I3 - 3.0 * (r @ rb + rb @ r))
        Ib_nn = c_nn * (2.0 * tr_rrb * I3 - 3.0 * (rb @ r + r @ rb))

        I_tot = I_nue + I_ann + I_nn
        Ib_tot = Ib_nue + Ib_ann + Ib_nn

        dfs_dt = np.zeros(Ny)
        dfbs_dt = np.zeros(Ny)
        dE_a2s_dt = 0.0
        dn_a2s = np.zeros(3)
        dnb_a2s = np.zeros(3)

        if include_sterile:
            dr_diag = np.array([r[0,0].real - rb[0,0].real, r[1,1].real - rb[1,1].real, r[2,2].real - rb[2,2].real])
            dn_vec = (3.0 * ZETA3 / (4.0 * np.pi**2)) * ((z_nu * T_cm)**3) * dr_diag
            dn_sum = float(np.sum(dn_vec))
            Delta = dm41 / (2.0 * y * T_cm)

            for a in range(3):
                if Usq[a] == 0.0:
                    continue
                t_xi_a = 6.0 * (3.0 * ZETA3 / (4.0 * np.pi**2)) * dr_diag[a]
                xi_a = xi_from_tilde(t_xi_a)
                fa_fd = 1.0 / (np.exp(np.clip(y / z_nu - xi_a, -500.0, 500.0)) + 1.0)
                fba_fd = 1.0 / (np.exp(np.clip(y / z_nu + xi_a, -500.0, 500.0)) + 1.0)
                scale_nu = max(0.0, r[a,a].real) / max(r_init_from_xi(xi_a), 1e-12)
                scale_anu = max(0.0, rb[a,a].real) / max(r_init_from_xi(-xi_a), 1e-12)
                f_a_y = np.minimum(1.0, scale_nu * fa_fd)
                fb_a_y = np.minimum(1.0, scale_anu * fba_fd)

                rho_nua = (7.0 * np.pi**2 / 240.0) * (r[a,a].real + rb[a,a].real) * (z_nu * T_cm)**4
                if a == 0:
                    V_th = -(8.0 * np.sqrt(2.0) * GF * y * T_cm / 3.0) * (eps_e / M_W**2 + rho_nua / M_Z**2)
                else:
                    V_th = -(8.0 * np.sqrt(2.0) * GF * y * T_cm / 3.0) * (rho_nua / M_Z**2)
                V_L = np.sqrt(2.0) * GF * (dn_vec[a] + dn_sum)

                Gam = (C_e_epm[a] * e_fac * (z_g**4) + C_nu_part[a] * (z_nu**4) * (tr_sum / 6.0)) * (GF**2) * y * T5
                D = 0.5 * Gam
                Vx2 = (Delta**2) * sin2_2th[a]
                Vz_nu = -Delta * cos2th[a] + V_th + V_L
                Vz_anu = -Delta * cos2th[a] + V_th - V_L

                G_nu = 0.5 * D * Vx2 / (Vz_nu**2 + D**2 + Vx2)
                G_anu = 0.5 * D * Vx2 / (Vz_anu**2 + D**2 + Vx2)
                r_nu = G_nu * (f_a_y - f_s)
                r_anu = G_anu * (fb_a_y - fb_s)
                dfs_dt += r_nu
                dfbs_dt += r_anu

                dn_a2s[a] = np.dot(wy2, r_nu) / (norm_n * z_nu**3)
                dnb_a2s[a] = np.dot(wy2, r_anu) / (norm_n * z_nu**3)
                dE_a2s_dt += (T_cm**4 / (2.0 * np.pi**2)) * np.dot(wy3, r_nu + r_anu)

            I_tot = I_tot - np.diag(dn_a2s)
            Ib_tot = Ib_tot - np.diag(dnb_a2s)

        T9 = T_cm**9
        tr_ann = np.trace(GLR3_2 * (z_g**9) - (z_nu**9) * (GL3 @ rb @ GL3 @ r + GR3 @ rb @ GR3 @ r)).real
        tr_sc = np.trace((r + rb) @ GLR3_2).real
        de_em2nu_dt = e_fac * T9 * (C_DE_ANN * tr_ann + C_DE_SC * (z_g**4) * (z_nu**4) * (z_g - z_nu) * tr_sc)

        tr_I_sum = np.trace(I_tot).real + np.trace(Ib_tot).real
        dln_znu_du = ((de_em2nu_dt - dE_a2s_dt) / (H * eps_nu_act)) - (tr_I_sum / (H * tr_sum))
        dz_nu_du = z_nu * dln_znu_du

        d_eps_em_dTg = (4.0 * np.pi**2 / 15.0 + drho_e_dT_dim) * T_g**3
        dTg_du = -(4.0 * eps_g + 3.0 * (eps_e + P_e) + de_em2nu_dt / H) / d_eps_em_dTg
        dz_g_du = z_g + dTg_du / T_cm

        dr_du = (-1j * (H_act @ r - r @ H_act) + I_tot) * invH - 3.0 * dln_znu_du * r
        drb_du = (+1j * (H_act @ rb - rb @ H_act) + Ib_tot) * invH - 3.0 * dln_znu_du * rb

        out = np.empty_like(state)
        out[0:9] = _pack_h3(dr_du)
        out[9:18] = _pack_h3(drb_du)
        out[18] = dz_nu_du
        out[19] = dz_g_du
        out[20:20+Ny] = dfs_dt * invH
        out[20+Ny:20+2*Ny] = dfbs_dt * invH
        return out

    sol = solve_ivp(rhs, [0.0, u_end], y0, method='Radau', t_eval=[u_end], rtol=rtol, atol=atol, max_step=0.08)
    st = sol.y[:, -1]
    r_f = _unpack_h3(st[0:9])
    rb_f = _unpack_h3(st[9:18])
    z_nu_f = st[18]
    z_g_f = st[19]
    f_s_f = st[20:20+Ny]
    fb_s_f = st[20+Ny:20+2*Ny]

    re_ave, Pe_ave, _ = fast_epm(z_g_f * T_ave)
    s_em_ave = (4.0 * np.pi**2 / 45.0 + re_ave + Pe_ave) * z_g_f**3
    z_g_inf = (s_em_ave / (4.0 * np.pi**2 / 45.0)) ** (1.0 / 3.0)

    r_flav_ave = U_PMNS @ np.diag(np.diag(U_PMNS.T @ r_f @ U_PMNS).real) @ U_PMNS.T
    rb_flav_ave = U_PMNS @ np.diag(np.diag(U_PMNS.T @ rb_f @ U_PMNS).real) @ U_PMNS.T

    N_eff_act = (11.0 / 4.0) ** (4.0 / 3.0) * (z_nu_f / z_g_inf)**4 * 0.5 * (np.trace(r_f).real + np.trace(rb_f).real)
    dNeff_s = (11.0 / 4.0) ** (4.0 / 3.0) * (1.0 / z_g_inf)**4 * (np.dot(wy3, f_s_f + fb_s_f) / (2.0 * norm_e))
    N_eff_tot = N_eff_act + dNeff_s

    Rn_s = (11.0 / 4.0) * (1.0 / z_g_inf)**3 * (np.dot(wy2, f_s_f + fb_s_f) / (2.0 * norm_n))
    m4 = math.sqrt(abs(dm41_eV2))

    sum_e = 0.5 * (r_flav_ave[0,0].real + rb_flav_ave[0,0].real)
    dif_e = r_flav_ave[0,0].real - rb_flav_ave[0,0].real
    ratio_e = (z_nu_f**4) * sum_e
    delta_T = (ratio_e**0.25) / z_g_inf - (4.0 / 11.0) ** (1.0 / 3.0)
    dn_e_Tcm3 = (3.0 * ZETA3 / (4.0 * np.pi**2)) * (z_nu_f**3) * dif_e
    xi_e_eff = 6.0 * dn_e_Tcm3 * (ratio_e ** (-0.75))

    dn_fin_vec = (3.0 * ZETA3 / (4.0 * np.pi**2)) * (z_nu_f**3) * np.diag(r_flav_ave - rb_flav_ave).real
    d_vec = dn_fin_vec * (11.0 / 4.0) / (z_g_inf**3 * (3.0 * ZETA3 / (2.0 * np.pi**2)))

    ve = 2.0 * d_vec[0] + d_vec[1] + d_vec[2]
    vm = d_vec[0] + 2.0 * d_vec[1] + d_vec[2]
    if include_sterile and (Ue4_sq + Umu4_sq) > 0:
        ca2 = Ue4_sq / (Ue4_sq + Umu4_sq)
        sa2 = Umu4_sq / (Ue4_sq + Umu4_sq)
        vB = ca2 * ve + sa2 * vm
        Rn_msw_bright = 0.5 * abs(vB)
        Rn_msw_2flav = abs((2.0 * ve - vm) / 3.0) + abs((2.0 * vm - ve) / 3.0)
    else:
        Rn_msw_bright = 0.0
        Rn_msw_2flav = 0.0

    L_act_fin = float(np.sum(dn_fin_vec))
    L_s_fin = float(np.dot(wy2, f_s_f - fb_s_f) / (2.0 * np.pi**2))
    L_ini = sum(L_from_xi(x) for x in xi_ini)

    return dict(
        N_eff_tot=N_eff_tot, N_eff_act=N_eff_act, dNeff_s=dNeff_s,
        Rn_s=Rn_s, Rn_msw_bright=Rn_msw_bright, Rn_msw_2flav=Rn_msw_2flav,
        m_eff_s=m4*Rn_s, m_eff_bright=m4*(Rn_s + Rn_msw_bright), m_eff_2flav=m4*(Rn_s + Rn_msw_2flav),
        xi_e_eff=xi_e_eff, delta_T=delta_T, d_vec=d_vec,
        y=y, f_s=f_s_f, fb_s=fb_s_f,
        L_err=abs((L_act_fin + L_s_fin) - L_ini), ok=sol.success
    )


# =============================================================================
# MODULE 4: SIGL-RAFFELT COHERENT COLLISIONLESS MSW QKE (1+1, 2+1, & SEQUENTIAL)
# =============================================================================
def run_1p1_bright_msw(dm2, UB4_sq, xi0, L_oth_factor=2.0, Lambda=150.0, Ny=161,
                       tau_span=(0.25, 3.0), ymin=0.3, ymax=12.0, rtol=1e-7, atol=1e-9):
    """
    1+1 bright-state (B, s) collisionless MSW QKE in Sigl-Raffelt convention.
    By U(3)-covariance of V_L^act, algebraically identical to full 3+1 for uniform xi_0
    in the collisionless rank-one (H_vac^act = 0) limit with U_B4^2 = |U_e4|^2 + |U_mu4|^2 + |U_tau4|^2
    and L_oth_factor = 2.0. Uses DOP853 with t_eval=[tau_span[1]] for O(1) memory.
    """
    sin2_2th = 4.0 * UB4_sq * (1.0 - UB4_sq)
    c2 = 1.0 - 2.0 * UB4_sq
    s2 = math.sqrt(max(sin2_2th, 0.0))

    t_g, w_g = np.polynomial.legendre.leggauss(Ny)
    y = 0.5 * (ymax - ymin) * t_g + 0.5 * (ymax + ymin)
    wy = 0.5 * (ymax - ymin) * w_g
    f0 = 1.0 / (np.exp(y) + 1.0)
    w_n = wy * y**2
    norm_n = float(np.sum(w_n * f0))

    fp = 1.0 / (np.exp(np.clip(y - xi0, -500.0, 500.0)) + 1.0)
    fm = 1.0 / (np.exp(np.clip(y + xi0, -500.0, 500.0)) + 1.0)
    D0 = float(np.sum(w_n * (fp - fm)) / (2.0 * norm_n))
    v_scale = (2.0 + L_oth_factor) * max(abs(D0), 1e-8)

    y0 = np.zeros(6 * Ny)
    y0[2*Ny:3*Ny] = 1.0
    y0[5*Ny:6*Ny] = 1.0

    w_fp = w_n * fp / (4.0 * norm_n)
    w_fm = w_n * fm / (4.0 * norm_n)
    sum_wfp_m_wfm = float(np.sum(w_fp) - np.sum(w_fm))
    Delta_base = 3.1514 / y
    inv_vscale = 1.0 / v_scale
    L_oth_D0 = L_oth_factor * D0
    Delta_s2 = Delta_base * s2
    Delta_c2 = Delta_base * c2
    n2, n3, n4, n5, n6 = 2*Ny, 3*Ny, 4*Ny, 5*Ny, 6*Ny

    def rhs(tau, st):
        Px = st[:Ny]; Py = st[Ny:n2]; Pz = st[n2:n3]
        Pbx = st[n3:n4]; Pby = st[n4:n5]; Pbz = st[n5:n6]
        d_BB = sum_wfp_m_wfm + float(np.dot(w_fp, Pz) - np.dot(w_fm, Pbz))
        fac = Lambda * tau
        fac_vB = fac * (((2.0 * d_BB + L_oth_D0) * inv_vscale) / (tau * tau * tau))
        fac_tau = fac * tau
        Bx = fac_tau * Delta_s2
        dc_tau = fac_tau * Delta_c2
        Bz = fac_vB - dc_tau
        Bbz = fac_vB + dc_tau

        res = np.empty(n6)
        res[:Ny]   = -Bz * Py
        res[Ny:n2] = Bz * Px - Bx * Pz
        res[n2:n3] = Bx * Py
        res[n3:n4] = -Bbz * Pby
        res[n4:n5] = Bbz * Pbx + Bx * Pbz
        res[n5:n6] = -Bx * Pby
        return res

    sol = solve_ivp(rhs, tau_span, y0, method='DOP853', t_eval=[tau_span[1]], rtol=rtol, atol=atol)
    st = sol.y[:, -1]
    Px, Py, Pz = st[:Ny], st[Ny:n2], st[n2:n3]
    Pbx, Pby, Pbz = st[n3:n4], st[n4:n5], st[n5:n6]
    u_err = float(max(np.max(np.abs(Px*Px + Py*Py + Pz*Pz - 1.0)),
                      np.max(np.abs(Pbx*Pbx + Pby*Pby + Pbz*Pbz - 1.0))))
    Rn4 = float(np.dot(w_fp, 1.0 - c2 * Pz + s2 * Px) + np.dot(w_fm, 1.0 - c2 * Pbz + s2 * Pbx))
    m4 = math.sqrt(dm2)
    return dict(Rn4=Rn4, meff4=m4*Rn4, floor=(1.0 + 0.5*L_oth_factor)*abs(D0), D0=D0, u_err=u_err)

def run_2p1_msw(dm2, Ue4_sq, Umu4_sq, xi_vec=None, d_vec_in=None,
                fs_init=None, fbs_init=None, y_in=None,
                Lambda=150.0, Ny=41, tau_span=(0.3, 2.5), rtol=1e-5, atol=1e-7):
    """
    2-active + 1-sterile (e, mu, s) coherent collisionless MSW QKE in Sigl-Raffelt convention,
    using an algebraically exact 1D-real vectorized 3x3 Hermitian commutator (zero 3D complex allocs).
    """
    u0 = math.sqrt(Ue4_sq)
    u1 = math.sqrt(Umu4_sq)
    u2 = math.sqrt(max(1.0 - Ue4_sq - Umu4_sq, 0.0))
    p00, p11, p22 = u0*u0, u1*u1, u2*u2
    p01, p02, p12 = u0*u1, u0*u2, u1*u2

    t_g, w_g = np.polynomial.legendre.leggauss(Ny)
    y = 0.5 * (12.0 - 0.3) * t_g + 0.5 * (12.0 + 0.3)
    wy = 0.5 * (12.0 - 0.3) * w_g
    f0 = 1.0 / (np.exp(y) + 1.0)
    w_n = wy * y**2
    norm_n = float(np.sum(w_n * f0))
    w_2n = w_n / (2.0 * norm_n)

    if xi_vec is not None:
        fp = [1.0 / (np.exp(np.clip(y - xi_vec[a], -500.0, 500.0)) + 1.0) for a in range(3)]
        fm = [1.0 / (np.exp(np.clip(y + xi_vec[a], -500.0, 500.0)) + 1.0) for a in range(3)]
        D0_vec = np.array([np.sum(w_n * (fp[a] - fm[a])) / (2.0 * norm_n) for a in range(3)])
    else:
        D0_vec = np.array(d_vec_in, dtype=float)
        fp, fm = [], []
        for a in range(3):
            xi = 1.1 * D0_vec[a]
            for _ in range(12):
                f_p = 1.0 / (np.exp(np.clip(y - xi, -500.0, 500.0)) + 1.0)
                f_m = 1.0 / (np.exp(np.clip(y + xi, -500.0, 500.0)) + 1.0)
                val = np.sum(w_n * (f_p - f_m)) / (2.0 * norm_n) - D0_vec[a]
                df = np.sum(w_n * (f_p * (1.0 - f_p) + f_m * (1.0 - f_m))) / (2.0 * norm_n)
                xi -= val / max(df, 1e-12)
            fp.append(1.0 / (np.exp(np.clip(y - xi, -500.0, 500.0)) + 1.0))
            fm.append(1.0 / (np.exp(np.clip(y + xi, -500.0, 500.0)) + 1.0))

    v0_e = 2.0 * D0_vec[0] + D0_vec[1] + D0_vec[2]
    v0_m = D0_vec[0] + 2.0 * D0_vec[1] + D0_vec[2]
    inv_vscale = 1.0 / max(abs(v0_e), abs(v0_m), 1e-6)
    D_tau = float(D0_vec[2])
    Delta_base = 3.1514 / y

    y0 = np.zeros(18 * Ny)
    y0[0:Ny] = fp[0]; y0[Ny:2*Ny] = fp[1]
    y0[9*Ny:10*Ny] = fm[0]; y0[10*Ny:11*Ny] = fm[1]
    if fs_init is not None and fbs_init is not None and y_in is not None:
        y0[2*Ny:3*Ny] = np.clip(np.interp(y, y_in, fs_init, left=fs_init[0], right=0.0), 0.0, 1.0)
        y0[11*Ny:12*Ny] = np.clip(np.interp(y, y_in, fbs_init, left=fbs_init[0], right=0.0), 0.0, 1.0)
    tr0 = float(np.dot(w_n, y0[0:Ny] + y0[Ny:2*Ny] + y0[2*Ny:3*Ny] + y0[9*Ny:10*Ny] + y0[10*Ny:11*Ny] + y0[11*Ny:12*Ny]))

    def rhs(tau, st):
        r00 = st[0:Ny]; r11 = st[Ny:2*Ny]; r22 = st[2*Ny:3*Ny]
        r01r = st[3*Ny:4*Ny]; r01i = st[4*Ny:5*Ny]
        r02r = st[5*Ny:6*Ny]; r02i = st[6*Ny:7*Ny]
        r12r = st[7*Ny:8*Ny]; r12i = st[8*Ny:9*Ny]
        b00 = st[9*Ny:10*Ny]; b11 = st[10*Ny:11*Ny]; b22 = st[11*Ny:12*Ny]
        b01r = st[12*Ny:13*Ny]; b01i = st[13*Ny:14*Ny]
        b02r = st[14*Ny:15*Ny]; b02i = st[15*Ny:16*Ny]
        b12r = st[16*Ny:17*Ny]; b12i = st[17*Ny:18*Ny]

        d00 = float(np.dot(w_2n, r00 - b00))
        d11 = float(np.dot(w_2n, r11 - b11))
        d01r = float(np.dot(w_2n, r01r - b01r))
        d01i = float(np.dot(w_2n, r01i - b01i))
        tr_d = d00 + d11 + D_tau
        cVL = inv_vscale / (tau * tau * tau)
        vl00 = (d00 + tr_d) * cVL
        vl11 = (d11 + tr_d) * cVL
        vl01r = d01r * cVL
        vl01i = d01i * cVL

        Delta = Delta_base * tau
        fac = Lambda * tau
        out = np.empty_like(st)

        # nu: H = +Delta*P4 + VL
        h00 = Delta * p00 + vl00; h11 = Delta * p11 + vl11; h22 = Delta * p22
        h01r = Delta * p01 + vl01r; h01i = vl01i; h02r = Delta * p02; h12r = Delta * p12
        t01 = h01i*r01r - h01r*r01i; t02 = -h02r*r02i; t12 = -h12r*r12i
        out[0:Ny]      = (2.0 * fac) * (t01 + t02)
        out[Ny:2*Ny]   = (2.0 * fac) * (-t01 + t12)
        out[2*Ny:3*Ny] = (2.0 * fac) * (-t02 - t12)
        dh01 = h00 - h11; dr01 = r00 - r11
        out[3*Ny:4*Ny] =  fac * (dh01*r01i - dr01*h01i - h02r*r12i - r02i*h12r)
        out[4*Ny:5*Ny] = -fac * (dh01*r01r - dr01*h01r + h02r*r12r - r02r*h12r)
        dh02 = h00 - h22; dr02 = r00 - r22
        out[5*Ny:6*Ny] =  fac * (dh02*r02i + h01r*r12i + h01i*r12r - r01i*h12r)
        out[6*Ny:7*Ny] = -fac * (dh02*r02r - dr02*h02r + h01r*r12r - h01i*r12i - r01r*h12r)
        dh12 = h11 - h22; dr12 = r11 - r22
        out[7*Ny:8*Ny] =  fac * (dh12*r12i + h01r*r02i - h01i*r02r + r01i*h02r)
        out[8*Ny:9*Ny] = -fac * (dh12*r12r - dr12*h12r + h01r*r02r + h01i*r02i - r01r*h02r)

        # anu: H = -Delta*P4 + VL
        h00 = -Delta * p00 + vl00; h11 = -Delta * p11 + vl11; h22 = -Delta * p22
        h01r = -Delta * p01 + vl01r; h02r = -Delta * p02; h12r = -Delta * p12
        t01 = h01i*b01r - h01r*b01i; t02 = -h02r*b02i; t12 = -h12r*b12i
        out[9*Ny:10*Ny]  = (2.0 * fac) * (t01 + t02)
        out[10*Ny:11*Ny] = (2.0 * fac) * (-t01 + t12)
        out[11*Ny:12*Ny] = (2.0 * fac) * (-t02 - t12)
        dh01 = h00 - h11; dr01 = b00 - b11
        out[12*Ny:13*Ny] =  fac * (dh01*b01i - dr01*h01i - h02r*b12i - b02i*h12r)
        out[13*Ny:14*Ny] = -fac * (dh01*b01r - dr01*h01r + h02r*b12r - b02r*h12r)
        dh02 = h00 - h22; dr02 = b00 - b22
        out[14*Ny:15*Ny] =  fac * (dh02*b02i + h01r*b12i + h01i*b12r - b01i*h12r)
        out[15*Ny:16*Ny] = -fac * (dh02*b02r - dr02*h02r + h01r*b12r - h01i*b12i - b01r*h12r)
        dh12 = h11 - h22; dr12 = b11 - b22
        out[16*Ny:17*Ny] =  fac * (dh12*b12i + h01r*b02i - h01i*b02r + b01i*h02r)
        out[17*Ny:18*Ny] = -fac * (dh12*b12r - dr12*h12r + h01r*b02r + h01i*b02i - b01r*h02r)
        return out

    sol = solve_ivp(rhs, tau_span, y0, method='DOP853', t_eval=[tau_span[1]], rtol=rtol, atol=atol)
    st = sol.y[:, -1]
    trf = float(np.dot(w_n, st[0:Ny]+st[Ny:2*Ny]+st[2*Ny:3*Ny]+st[9*Ny:10*Ny]+st[10*Ny:11*Ny]+st[11*Ny:12*Ny]))
    f4 = p00*st[0:Ny] + p11*st[Ny:2*Ny] + p22*st[2*Ny:3*Ny] + 2.0*(p01*st[3*Ny:4*Ny] + p02*st[5*Ny:6*Ny] + p12*st[7*Ny:8*Ny])
    fb4 = p00*st[9*Ny:10*Ny] + p11*st[10*Ny:11*Ny] + p22*st[11*Ny:12*Ny] + 2.0*(p01*st[12*Ny:13*Ny] + p02*st[14*Ny:15*Ny] + p12*st[16*Ny:17*Ny])
    Rn4 = float(np.dot(w_n, f4 + fb4) / (2.0 * norm_n))
    return dict(Rn4=Rn4, meff4=math.sqrt(dm2)*Rn4, tr_err=abs(trf - tr0) / tr0)

def run_2p1_seq_msw(dm2, Ue4_sq, Umu4_sq, bstate, T_start, T_end, T_ref,
                    Lambda_target=80.0, Ny=61, init_basis='flavor', rtol=1e-5, atol=1e-7):
    """
    Physical-temperature 2+1 (e, mu, s) collisionless MSW QKE initialized sequentially
    from post-collisional momentum spectra (f_e, fb_e, f_mu, fb_mu, f_s, fb_s, L_tau)
    at handoff temperature T_start. Uses exact 1D-real vectorized 3x3 Hermitian commutator
    and O(1) spline thermodynamics (matches 3D complex matrix commutator to 1.5e-16).
    """
    dm = dm2 * 1e-12
    u0 = math.sqrt(Ue4_sq)
    u1 = math.sqrt(Umu4_sq)
    u2 = math.sqrt(max(1.0 - Ue4_sq - Umu4_sq, 0.0))
    p00, p11, p22 = u0*u0, u1*u1, u2*u2
    p01, p02, p12 = u0*u1, u0*u2, u1*u2

    t_g, w_g = np.polynomial.legendre.leggauss(Ny)
    y = 0.5 * (12.0 - 0.3) * t_g + 0.5 * (12.0 + 0.3)
    wy = 0.5 * (12.0 - 0.3) * w_g
    f0 = 1.0 / (np.exp(y) + 1.0)
    w_n = wy * y**2
    norm_n = float(np.sum(w_n * f0))
    w_n_2pi2 = w_n / (2.0 * np.pi**2)

    def interp_f(arr, xi_tail):
        feq_in = 1.0 / (np.exp(np.clip(bstate['y'] - xi_tail, -500.0, 500.0)) + 1.0)
        rat_in = np.clip(arr / np.maximum(feq_in, 1e-30), 0.0, 5.0)
        feq_out = 1.0 / (np.exp(np.clip(y - xi_tail, -500.0, 500.0)) + 1.0)
        return np.clip(np.interp(y, bstate['y'], rat_in, left=rat_in[0], right=1.0) * feq_out, 0.0, 1.0)

    fe = interp_f(bstate['f_a'][0], bstate['xi_vec'][0])
    fbe = interp_f(bstate['fb_a'][0], -bstate['xi_vec'][0])
    fmu = interp_f(bstate['f_a'][1], bstate['xi_vec'][1])
    fbmu = interp_f(bstate['fb_a'][1], -bstate['xi_vec'][1])
    fs = np.clip(np.interp(y, bstate['y'], bstate['f_s'], left=bstate['f_s'][0], right=0.0), 0.0, 1.0)
    fbs = np.clip(np.interp(y, bstate['y'], bstate['fb_s'], left=bstate['fb_s'][0], right=0.0), 0.0, 1.0)
    L_tau = float(bstate['L_vec'][2])

    H_ref = math.sqrt((np.pi**2 / 30.0) * 10.75) * (T_ref**2) / (math.sqrt(3.0) * M_P_RED)
    Delta_ref = dm / (2.0 * 3.1514 * T_ref)
    alpha = Lambda_target / (Delta_ref / H_ref)

    y0 = np.zeros(18 * Ny)
    y0[0:Ny] = fe; y0[Ny:2*Ny] = fmu; y0[2*Ny:3*Ny] = fs
    y0[9*Ny:10*Ny] = fbe; y0[10*Ny:11*Ny] = fbmu; y0[11*Ny:12*Ny] = fbs

    if init_basis == 'matter':
        zg0 = fast_zg(T_start); Tg0 = zg0 * T_start
        re0, _, _ = fast_epm(Tg0)
        eps_e0 = re0 * Tg0**4
        rho_nu10 = (7.0 * np.pi**2 / 120.0) * T_start**4
        L00 = float(np.dot(w_n_2pi2, fe - fbe))
        L11 = float(np.dot(w_n_2pi2, fmu - fbmu))
        trL0 = L00 + L11 + L_tau
        cVL0 = math.sqrt(2.0) * GF * (T_start**3)
        P4_mat = np.array([[p00, p01, p02], [p01, p11, p12], [p02, p12, p22]])
        VL0 = np.diag([cVL0 * (L00 + trL0), cVL0 * (L11 + trL0), 0.0])
        for i in range(Ny):
            Di = dm / (2.0 * y[i] * T_start)
            Vth_e = -(8.0 * math.sqrt(2.0) * GF * y[i] * T_start / 3.0) * (eps_e0 / M_W**2 + rho_nu10 / M_Z**2)
            Vth_m = -(8.0 * math.sqrt(2.0) * GF * y[i] * T_start / 3.0) * (rho_nu10 / M_Z**2)
            Vth0 = np.diag([Vth_e, Vth_m, 0.0])
            Hnu0 = Di * P4_mat + Vth0 + VL0
            Hanu0 = -Di * P4_mat - Vth0 + VL0
            R0i = np.diag([fe[i], fmu[i], fs[i]])
            Rb0i = np.diag([fbe[i], fbmu[i], fbs[i]])
            _, U = np.linalg.eigh(Hnu0)
            Rm = U @ np.diag(np.real(np.diag(U.T @ R0i @ U))) @ U.T
            _, Ub = np.linalg.eigh(Hanu0)
            Rbm = Ub @ np.diag(np.real(np.diag(Ub.T @ Rb0i @ Ub))) @ Ub.T
            y0[i] = Rm[0,0]; y0[Ny+i] = Rm[1,1]; y0[2*Ny+i] = Rm[2,2]
            y0[3*Ny+i] = Rm[0,1]; y0[5*Ny+i] = Rm[0,2]; y0[7*Ny+i] = Rm[1,2]
            y0[9*Ny+i] = Rbm[0,0]; y0[10*Ny+i] = Rbm[1,1]; y0[11*Ny+i] = Rbm[2,2]
            y0[12*Ny+i] = Rbm[0,1]; y0[14*Ny+i] = Rbm[0,2]; y0[16*Ny+i] = Rbm[1,2]

    tr0 = float(np.dot(w_n, y0[0:Ny]+y0[Ny:2*Ny]+y0[2*Ny:3*Ny]+y0[9*Ny:10*Ny]+y0[10*Ny:11*Ny]+y0[11*Ny:12*Ny]))
    u_end = math.log(T_start / T_end)

    dm_over_2y = dm / (2.0 * y)
    c_vth_y = -(8.0 * math.sqrt(2.0) * GF / 3.0) * y
    c_vl_gf = math.sqrt(2.0) * GF
    c_eps_nu = (7.0 * np.pi**2 / 120.0) * 3.044
    c_rho_nu1 = 7.0 * np.pi**2 / 120.0
    inv_3mp2 = 1.0 / (3.0 * M_P_RED**2)
    inv_MW2 = 1.0 / (M_W**2)
    inv_MZ2 = 1.0 / (M_Z**2)
    pi2_15 = np.pi**2 / 15.0

    def rhs(u, st):
        T_cm = T_start * math.exp(-u)
        zg = fast_zg(T_cm); T_g = zg * T_cm
        re, _, _ = fast_epm(T_g)
        T_g4 = T_g**4; T_cm4 = T_cm**4
        eps_e = re * T_g4
        H = math.sqrt(((pi2_15 + re) * T_g4 + c_eps_nu * T_cm4) * inv_3mp2)
        fac = alpha / H

        r00 = st[0:Ny]; r11 = st[Ny:2*Ny]; r22 = st[2*Ny:3*Ny]
        r01r = st[3*Ny:4*Ny]; r01i = st[4*Ny:5*Ny]
        r02r = st[5*Ny:6*Ny]; r02i = st[6*Ny:7*Ny]
        r12r = st[7*Ny:8*Ny]; r12i = st[8*Ny:9*Ny]
        b00 = st[9*Ny:10*Ny]; b11 = st[10*Ny:11*Ny]; b22 = st[11*Ny:12*Ny]
        b01r = st[12*Ny:13*Ny]; b01i = st[13*Ny:14*Ny]
        b02r = st[14*Ny:15*Ny]; b02i = st[15*Ny:16*Ny]
        b12r = st[16*Ny:17*Ny]; b12i = st[17*Ny:18*Ny]

        L00 = float(np.dot(w_n_2pi2, r00 - b00))
        L11 = float(np.dot(w_n_2pi2, r11 - b11))
        L01r = float(np.dot(w_n_2pi2, r01r - b01r))
        L01i = float(np.dot(w_n_2pi2, r01i - b01i))
        trL = L00 + L11 + L_tau
        cVL = c_vl_gf * (T_cm * T_cm * T_cm)
        vl00 = cVL * (L00 + trL); vl11 = cVL * (L11 + trL)
        vl01r = cVL * L01r; vl01i = cVL * L01i

        rho_nu1 = c_rho_nu1 * T_cm4
        vth_m = c_vth_y * (T_cm * rho_nu1 * inv_MZ2)
        vth_e = c_vth_y * (T_cm * (eps_e * inv_MW2 + rho_nu1 * inv_MZ2))
        Delta = dm_over_2y / T_cm

        out = np.empty_like(st)

        # nu: H = +Hvac + Vth + VL
        h00 = Delta * p00 + vth_e + vl00; h11 = Delta * p11 + vth_m + vl11; h22 = Delta * p22
        h01r = Delta * p01 + vl01r; h01i = vl01i; h02r = Delta * p02; h12r = Delta * p12
        t01 = h01i*r01r - h01r*r01i; t02 = -h02r*r02i; t12 = -h12r*r12i
        out[0:Ny]      = (2.0 * fac) * (t01 + t02)
        out[Ny:2*Ny]   = (2.0 * fac) * (-t01 + t12)
        out[2*Ny:3*Ny] = (2.0 * fac) * (-t02 - t12)
        dh01 = h00 - h11; dr01 = r00 - r11
        out[3*Ny:4*Ny] =  fac * (dh01*r01i - dr01*h01i - h02r*r12i - r02i*h12r)
        out[4*Ny:5*Ny] = -fac * (dh01*r01r - dr01*h01r + h02r*r12r - r02r*h12r)
        dh02 = h00 - h22; dr02 = r00 - r22
        out[5*Ny:6*Ny] =  fac * (dh02*r02i + h01r*r12i + h01i*r12r - r01i*h12r)
        out[6*Ny:7*Ny] = -fac * (dh02*r02r - dr02*h02r + h01r*r12r - h01i*r12i - r01r*h12r)
        dh12 = h11 - h22; dr12 = r11 - r22
        out[7*Ny:8*Ny] =  fac * (dh12*r12i + h01r*r02i - h01i*r02r + r01i*h02r)
        out[8*Ny:9*Ny] = -fac * (dh12*r12r - dr12*h12r + h01r*r02r + h01i*r02i - r01r*h02r)

        # anu: H = -Hvac - Vth + VL
        h00 = -Delta * p00 - vth_e + vl00; h11 = -Delta * p11 - vth_m + vl11; h22 = -Delta * p22
        h01r = -Delta * p01 + vl01r; h02r = -Delta * p02; h12r = -Delta * p12
        t01 = h01i*b01r - h01r*b01i; t02 = -h02r*b02i; t12 = -h12r*b12i
        out[9*Ny:10*Ny]  = (2.0 * fac) * (t01 + t02)
        out[10*Ny:11*Ny] = (2.0 * fac) * (-t01 + t12)
        out[11*Ny:12*Ny] = (2.0 * fac) * (-t02 - t12)
        dh01 = h00 - h11; dr01 = b00 - b11
        out[12*Ny:13*Ny] =  fac * (dh01*b01i - dr01*h01i - h02r*b12i - b02i*h12r)
        out[13*Ny:14*Ny] = -fac * (dh01*b01r - dr01*h01r + h02r*b12r - b02r*h12r)
        dh02 = h00 - h22; dr02 = b00 - b22
        out[14*Ny:15*Ny] =  fac * (dh02*b02i + h01r*b12i + h01i*b12r - b01i*h12r)
        out[15*Ny:16*Ny] = -fac * (dh02*b02r - dr02*h02r + h01r*b12r - h01i*b12i - b01r*h12r)
        dh12 = h11 - h22; dr12 = b11 - b22
        out[16*Ny:17*Ny] =  fac * (dh12*b12i + h01r*b02i - h01i*b02r + b01i*h02r)
        out[17*Ny:18*Ny] = -fac * (dh12*b12r - dr12*h12r + h01r*b02r + h01i*b02i - b01r*h02r)
        return out

    sol = solve_ivp(rhs, [0.0, u_end], y0, method='DOP853', t_eval=[u_end], rtol=rtol, atol=atol)
    st = sol.y[:, -1]
    trf = float(np.dot(w_n, st[0:Ny]+st[Ny:2*Ny]+st[2*Ny:3*Ny]+st[9*Ny:10*Ny]+st[10*Ny:11*Ny]+st[11*Ny:12*Ny]))
    f4 = p00*st[0:Ny] + p11*st[Ny:2*Ny] + p22*st[2*Ny:3*Ny] + 2.0*(p01*st[3*Ny:4*Ny] + p02*st[5*Ny:6*Ny] + p12*st[7*Ny:8*Ny])
    fb4 = p00*st[9*Ny:10*Ny] + p11*st[10*Ny:11*Ny] + p22*st[11*Ny:12*Ny] + 2.0*(p01*st[12*Ny:13*Ny] + p02*st[14*Ny:15*Ny] + p12*st[16*Ny:17*Ny])
    Rn4 = float(np.dot(w_n, f4 + fb4) / (2.0 * norm_n))
    return dict(Rn4=Rn4, meff4=math.sqrt(dm2)*Rn4, tr_err=abs(trf - tr0) / tr0)


# =============================================================================
# PARALLEL WORKER WRAPPERS (FORK-FRIENDLY TOP-LEVEL CALLABLES)
# =============================================================================
def _w_boltz(args):
    dm2, ue, um, ut, xis, Ny = args
    return solve_boltzmann_3p1(dm2, ue, um, ut, xis, T_ini=40.0, T_fin=1.0, Ny=Ny)

def _w_boltz_multi(args):
    name, dm2, ue, um, xi0, th_list = args
    all_T = sorted(set(list(th_list) + [1.0]), reverse=True)
    states = solve_boltzmann_3p1(dm2, ue, um, 0.0, (xi0, xi0, xi0), T_ini=40.0, T_fin=min(all_T),
                                 Ny=31, rtol=1e-6, atol=1e-8, return_spectra=True,
                                 compute_Yp=True, T_eval_list=all_T)
    return (name, xi0, states)

def _w_1p1(args):
    dm2, UB4, xi0, L_oth, Lam, Ny, tau_span, ymin, ymax, rtol, atol = args
    return run_1p1_bright_msw(dm2, UB4, xi0, L_oth_factor=L_oth, Lambda=Lam, Ny=Ny,
                              tau_span=tau_span, ymin=ymin, ymax=ymax, rtol=rtol, atol=atol)

def _w_2p1(args):
    dm2, ue, um, xi_vec, d_vec_in, fs_i, fbs_i, y_i, Lam, Ny, tau_span, rtol, atol = args
    return run_2p1_msw(dm2, ue, um, xi_vec=xi_vec, d_vec_in=d_vec_in,
                       fs_init=fs_i, fbs_init=fbs_i, y_in=y_i,
                       Lambda=Lam, Ny=Ny, tau_span=tau_span, rtol=rtol, atol=atol)

def _w_coflasy(args):
    xis, dm2, ue, um, ord_, T_ini, T_ave, Ny, inc_s = args
    return solve_coupled_3p1(xis, dm41_eV2=dm2, Ue4_sq=ue, Umu4_sq=um, ordering=ord_,
                             T_ini=T_ini, T_ave=T_ave, Ny=Ny, include_sterile=inc_s,
                             rtol=1e-4, atol=1e-5)

def _w_lowdm2_phi0(args):
    dm2, ue, um, A, Ny_cof, Ny_msw, Lam_msw = args
    xis = (xi_from_tilde(A), xi_from_tilde(-0.5 * A), xi_from_tilde(-0.5 * A))
    res = solve_coupled_3p1(xis, dm41_eV2=dm2, Ue4_sq=ue, Umu4_sq=um, ordering='NH',
                            T_ini=30.0, T_ave=1.0, Ny=Ny_cof, rtol=1e-4, atol=1e-5)
    r_msw = run_2p1_msw(dm2, ue, um, d_vec_in=res['d_vec'],
                        fs_init=res['f_s'], fbs_init=res['fb_s'], y_in=res['y'],
                        Lambda=Lam_msw, Ny=Ny_msw, tau_span=(0.3, 2.5), rtol=1e-5, atol=1e-7)
    return res, r_msw

def _w_seq_single(args):
    name, dm2, ue, um, xi0, T_h, Lam, Ny, init_basis = args
    U4 = ue + um
    c2B = max(abs(1.0 - 2.0 * U4), 0.05)
    L_eff = 4.0 * abs(L_from_xi(xi0))
    T_res = ((dm2 * 1e-12 * c2B) / (2.0 * 3.1514 * math.sqrt(2.0) * GF * L_eff)) ** 0.25
    T_end = min(T_res / 2.8, T_h / 2.5)
    bs = solve_boltzmann_3p1(dm2, ue, um, 0.0, (xi0, xi0, xi0), T_ini=40.0, T_fin=T_h,
                             Ny=31, rtol=1e-6, atol=1e-8, return_spectra=True, compute_Yp=False)
    r_m = run_2p1_seq_msw(dm2, ue, um, bs, T_start=T_h, T_end=T_end, T_ref=T_res,
                          Lambda_target=Lam, Ny=Ny, init_basis=init_basis)
    ve_h = 2.0 * bs['xi_vec'][0] + bs['xi_vec'][1] + bs['xi_vec'][2]
    return dict(name=name, xi0=xi0, T_res=T_res, T_h=T_h, T_end=T_end, Lam=Lam, Ny=Ny,
                init_basis=init_basis, coll_m=bs['m_eff_s'], ve_h=ve_h,
                meff4=r_m['meff4'], tr_err=r_m['tr_err'])

def _w_seq_from_state(args):
    name, dm2, ue, um, xi0, T_h, T_res, bs, Lam, Ny, init_basis = args
    T_end = min(T_res / 2.8, T_h / 2.5)
    r_m = run_2p1_seq_msw(dm2, ue, um, bs, T_start=T_h, T_end=T_end, T_ref=T_res,
                          Lambda_target=Lam, Ny=Ny, init_basis=init_basis)
    ve_h = 2.0 * bs['xi_vec'][0] + bs['xi_vec'][1] + bs['xi_vec'][2]
    return dict(name=name, xi0=xi0, T_res=T_res, T_h=T_h, T_end=T_end, Lam=Lam, Ny=Ny,
                init_basis=init_basis, coll_m=bs['m_eff_s'], ve_h=ve_h,
                meff4=r_m['meff4'], tr_err=r_m['tr_err'])


# =============================================================================
# EXECUTION & VERIFICATION SECTIONS
# =============================================================================
def main():
    n_workers = min(16, os.cpu_count() or 1)
    try:
        mp_ctx = mp.get_context("fork")
    except ValueError:
        mp_ctx = None

    print("=" * 90)
    print("PC-001794 REVISION ROUND 2 VERIFICATION SUITE: PRIMORDIAL LEPTON ASYMMETRIES (3+1)")
    print(f"(parallel workers = {n_workers}, single-threaded BLAS, stdlib+numpy+scipy only)")
    print("=" * 90)

    with ProcessPoolExecutor(max_workers=n_workers, mp_context=mp_ctx) as pool:
        # ---------------------------------------------------------------------
        # SECTION 1: VALIDATION, LITERATURE CROSS-CHECKS & 1+1 CONVERGENCE
        # ---------------------------------------------------------------------
        print("\n[SECTION 1] SOLVER VALIDATION, LITERATURE CROSS-CHECKS & (Ny, Lambda) CONVERGENCE", flush=True)

        # Submit Section 1f convergence jobs early so they overlap with 1a-1e!
        conv_specs = [
            ("Conv_B2(-0.008)", 0.89, 0.04800, -0.008, 150.0, 21,  (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(-0.008)", 0.89, 0.04800, -0.008, 150.0, 81,  (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(-0.008)", 0.89, 0.04800, -0.008, 150.0, 161, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(-0.008)", 0.89, 0.04800, -0.008, 150.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(-0.008)", 0.89, 0.04800, -0.008, 300.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(-0.008)", 0.89, 0.04800, -0.008, 600.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(+0.015)", 0.89, 0.04800, +0.015, 300.0, 21,  (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(+0.015)", 0.89, 0.04800, +0.015, 150.0, 161, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(+0.015)", 0.89, 0.04800, +0.015, 300.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(+0.015)", 0.89, 0.04800, +0.015, 600.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B1(-0.010)", 1.20, 0.05478, -0.010, 150.0, 161, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B1(-0.010)", 1.20, 0.05478, -0.010, 300.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B1(-0.010)", 1.20, 0.05478, -0.010, 600.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Dom_B2(-0.008)",  0.89, 0.04800, -0.008, 150.0, 161, (0.20, 3.5), 0.3, 12.0),
            ("Dom_B2(-0.008)",  0.89, 0.04800, -0.008, 150.0, 161, (0.25, 3.0), 0.1, 16.0),
            ("Min_B3_best",     0.191,0.52100, -0.0050,150.0, 161, (0.25, 3.0), 0.3, 12.0),
            ("Min_B3_best",     0.191,0.52100, -0.0050,600.0, 321, (0.25, 3.0), 0.3, 12.0),
        ]
        order_idx = sorted(range(len(conv_specs)), key=lambda i: -(conv_specs[i][4] * conv_specs[i][5]))
        conv_futs_map = {}
        for i in order_idx:
            _, dm2, u4, x0, lam, ny, tsp, ymn, ymx = conv_specs[i]
            conv_futs_map[i] = pool.submit(_w_1p1, (dm2, u4, x0, 2.0, lam, ny, tsp, ymn, ymx, 1e-7, 1e-9))

        cof3_futs = [pool.submit(_w_coflasy, j) for j in [
            ((0.0, 0.0, 0.0),     1.2, 0.0, 0.0, 'NH', 25.0, 1.5, 10, False),
            ((-0.5, 0.75, 0.25),  1.2, 0.0, 0.0, 'NH', 25.0, 1.5, 10, False),
            ((-1.0, 1.0, 0.0),    1.2, 0.0, 0.0, 'NH', 25.0, 1.5, 10, False),
        ]]
        sav_cases = [
            ("xi=0",            (0.0, 0.0, 0.0),    1.00, 0.259),
            ("xi_e=+xi_mu=1e-3",(1e-3, 1e-3, 0.0),  0.77, 0.256),
            ("xi_e=-xi_mu=1e-3",(1e-3, -1e-3, 0.0), 0.98, 0.257),
            ("xi_e=+xi_mu=1e-2",(1e-2, 1e-2, 0.0),  0.22, 0.251),
            ("xi_e=-xi_mu=1e-2",(1e-2, -1e-2, 0.0), 0.52, 0.255),
        ]
        sav_futs = [pool.submit(_w_boltz, (0.89, 0.025, 0.023, 0.0, xis, 25)) for _, xis, _, _ in sav_cases]
        fut_21 = pool.submit(_w_2p1, (1.20, 0.02739, 0.02739, (0.05, 0.05, 0.05), None, None, None, None, 150.0, 15, (0.3, 3.0), 1e-6, 1e-8))
        fut_11 = pool.submit(_w_1p1, (1.20, 2*0.02739, 0.05, 2.0, 150.0, 15, (0.3, 3.0), 0.3, 12.0, 1e-7, 1e-9))

        I_dimless = I_VAC_BORN / (DELTA_M_NP**5)
        print(f"  1a. Born vacuum neutron phase space I_vac/Delta_m^5 = {I_dimless:.7f} (Domcke 2510.02438: 0.0157527)")
        assert abs(I_dimless - 0.0157527) < 2e-6

        max_yp_diff = 0.0
        for xi_t, dn_t in [(-0.10, 0.0), (-0.05, 0.0), (0.0, 0.0), (+0.05, 0.0), (+0.10, 0.0), (0.0, 0.2), (0.0, 1.0)]:
            yp_b = solve_Yp_thermal(xi_t, dn_t)
            yp_d = Yp_domcke_fit(xi_t, dn_t)
            if dn_t <= 0.2:
                max_yp_diff = max(max_yp_diff, abs(yp_b - yp_d))
            if xi_t == 0.0 and dn_t in (0.0, 1.0):
                print(f"      Yp(xi_e={xi_t:+.2f}, dNeff={dn_t:.1f}): Born={yp_b:.5f}, Domcke/PRIMAT={yp_d:.5f}")
        print(f"      Max |Yp_Born - Yp_PRIMAT_fit| over xi_e in [-0.10, +0.10], dNeff <= 0.2: {max_yp_diff:.2e}")
        assert max_yp_diff < 5e-4

        def find_xi_for_Yp(target, dn):
            x0, x1 = -0.02, 0.03
            f0 = solve_Yp_thermal(x0, dn) - target
            f1 = solve_Yp_thermal(x1, dn) - target
            for _ in range(8):
                if abs(f1 - f0) < 1e-12:
                    break
                x2 = x1 - f1 * (x1 - x0) / (f1 - f0)
                f2 = solve_Yp_thermal(x2, dn) - target
                x0, f0, x1, f1 = x1, f1, x2, f2
                if abs(f1) < 1e-7:
                    break
            return x1

        lbt_lo, lbt_hi = YP_LBT26_MEAN - 1.96 * YP_LBT26_SIG, YP_LBT26_MEAN + 1.96 * YP_LBT26_SIG
        pdg_lo, pdg_hi = YP_PDG24_MEAN - 1.96 * YP_PDG24_SIG, YP_PDG24_MEAN + 1.96 * YP_PDG24_SIG
        xi_lbt0 = (find_xi_for_Yp(lbt_hi, 0.0), find_xi_for_Yp(lbt_lo, 0.0))
        xi_lbt1 = (find_xi_for_Yp(lbt_hi, DNEFF_GH26_95), find_xi_for_Yp(lbt_lo, DNEFF_GH26_95))
        xi_pdg0 = (find_xi_for_Yp(pdg_hi, 0.0), find_xi_for_Yp(pdg_lo, 0.0))
        print("  1b. Pure-active BBN 95% CL uniform xi_0 bounds:")
        print(f"      LBT 2026 (0.2458+-0.0013) at dNeff=0.000: [{xi_lbt0[0]:+.4f}, {xi_lbt0[1]:+.4f}]")
        print(f"      LBT 2026 (0.2458+-0.0013) at dNeff=0.107: [{xi_lbt1[0]:+.4f}, {xi_lbt1[1]:+.4f}]")
        print(f"      PDG 2024 (0.245 +-0.003 ) at dNeff=0.000: [{xi_pdg0[0]:+.4f}, {xi_pdg0[1]:+.4f}]")
        assert xi_lbt0[1] < 0.017 and xi_lbt1[1] < 0.023

        sm3, bmk3, fc3 = [f.result() for f in cof3_futs]
        print("  1c. Pure 3nu COFLASY QKE & Abazajian et al. (astro-ph/0410175) closure-floor identity:")
        print(f"      SM baseline: N_eff = {sm3['N_eff_tot']:.5f}")
        print(f"      (-0.5, +0.75, +0.25) NH: xi_e^fin = {bmk3['xi_e_eff']:+.4f}, dNeff = {bmk3['N_eff_tot']-sm3['N_eff_tot']:+.4f}")
        print(f"      (-1.0, +1.0,  0.00)  NH: xi_e^fin = {fc3['xi_e_eff']:+.4f}, dNeff = {fc3['N_eff_tot']-sm3['N_eff_tot']:+.4f} (L_err = {fc3['L_err']:.1e})")
        # Abazajian et al. astro-ph/0410175 Eq. (27): Omega_s h^2 = 1.062e-2 * (beta/2) * L_pot * sqrt(dm2)
        # Here L_alpha = (n_a - nb_a)/n_gamma = (3/4) D0, so L_pot = 4 L_0 = 3 D0.
        # For beta = 4/3 (single channel, no active-active mixing), (beta/2)*L_pot = 2 D0 = R_n^(4),floor.
        xi_chk = 0.01
        L_abfw_pot = 4.0 * 0.75 * D0_from_xi(xi_chk)
        omega_abfw = 1.062e-2 * ((4.0 / 3.0) / 2.0) * L_abfw_pot * math.sqrt(1.20)
        omega_ours = (math.sqrt(1.20) * 2.0 * D0_from_xi(xi_chk)) / 94.14
        rel_abfw = abs(omega_abfw - omega_ours) / omega_ours
        print(f"      Abazajian (0410175) beta=4/3 closure floor (xi=0.01, dm2=1.2): {omega_abfw:.6e} vs ours {omega_ours:.6e} (rel diff={rel_abfw:.2e})")
        assert 3.00 < sm3['N_eff_tot'] < 3.05 and fc3['L_err'] < 1e-6 and rel_abfw < 1e-3

        sav_res = [f.result() for f in sav_futs]
        print("  1d. 3+1 Momentum-Resolved Boltzmann vs Saviano et al. (1302.1200) Table I:")
        for (lbl, xis, sav_dn, sav_yp), r in zip(sav_cases, sav_res):
            print(f"      {lbl:18s}: dNeff={r['dNeff_tot']:.3f} (Sav13: {sav_dn:.2f}) | Yp={r['Yp']:.4f} (Sav13: {sav_yp:.3f})")
            if abs(xis[0]) <= 1e-3:
                assert abs(r['dNeff_tot'] - sav_dn) < 0.06 and abs(r['Yp'] - sav_yp) < 0.003
            else:
                assert r['dNeff_tot'] < sav_dn

        r21_chk = fut_21.result()
        r11_chk = fut_11.result()
        diff_red = abs(r21_chk['Rn4'] - r11_chk['Rn4'])
        print("  1e. Bright-State Reduction (2+1 vs 1+1, H_vac^act = 0, DOP853):")
        print(f"      2+1 (e,mu,s) Rn4 = {r21_chk['Rn4']:.8f} (tr_err={r21_chk['tr_err']:.1e})")
        print(f"      1+1 (B, s)   Rn4 = {r11_chk['Rn4']:.8f} (u_err={r11_chk['u_err']:.1e}) | |diff| = {diff_red:.2e}")
        assert diff_red < 1e-5 and r21_chk['tr_err'] < 1e-13 and r11_chk['u_err'] < 1e-4

        conv_res = [conv_futs_map[i].result() for i in range(len(conv_specs))]
        conv_map = {}
        print("  1f. 1+1 Bright-State MSW (Ny, Lambda) & Domain Convergence Matrix:", flush=True)
        for (grp, dm2, u4, x0, lam, ny, tsp, ymn, ymx), r in zip(conv_specs, conv_res):
            conv_map[(grp, int(lam), ny, tsp, ymn)] = r
            print(f"      {grp:16s} L={int(lam):3d} N={ny:3d} span={str(tsp):11s} y=[{ymn:.1f},{ymx:4.1f}]: "
                  f"Rn4={r['Rn4']:.5f} meff4={r['meff4']:.5f} eV (u_err={r['u_err']:.1e})", flush=True)

        b2_c150 = conv_map[("Conv_B2(-0.008)", 150, 321, (0.25, 3.0), 0.3)]['meff4']
        b2_c300 = conv_map[("Conv_B2(-0.008)", 300, 321, (0.25, 3.0), 0.3)]['meff4']
        b2_c600 = conv_map[("Conv_B2(-0.008)", 600, 321, (0.25, 3.0), 0.3)]['meff4']
        assert max(b2_c150, b2_c300, b2_c600) < MEFF_CHENG_NO_FIX
        assert abs(b2_c300 - b2_c150) < 0.0005 and abs(b2_c600 - b2_c150) < 0.0006
        assert conv_map[("Conv_B2(+0.015)", 300, 21, (0.25, 3.0), 0.3)]['meff4'] > 0.11
        assert conv_map[("Conv_B2(+0.015)", 600, 321, (0.25, 3.0), 0.3)]['meff4'] < 0.070 < MEFF_CHENG_MAX_DESI
        assert conv_map[("Conv_B1(-0.010)", 600, 321, (0.25, 3.0), 0.3)]['meff4'] < MEFF_CHENG_MAX_DESI
        assert abs(conv_map[("Dom_B2(-0.008)", 150, 161, (0.25, 3.0), 0.1)]['meff4'] - b2_c150) < 0.001

        # ---------------------------------------------------------------------
        # SECTION 2: ANALYTIC BOUNDS, ADIABATICITY & dm41^2 < 0 CLOSURE
        # ---------------------------------------------------------------------
        print(f"\n[SECTION 2] ANALYTIC BOUNDS, ADIABATICITY & INVERTED-STERILE CLOSURE (t={time.time()-T_START_GLOBAL:.1f}s)", flush=True)
        BENCHMARKS = [
            ("B1_LSND_sym",   1.20,  0.02739, 0.02739, "LSND best fit (AM-GM min)"),
            ("B1_LSND_muDom", 1.20,  0.00750, 0.10000, "LSND best fit (mu-dominated)"),
            ("B2_Saviano",    0.89,  0.02500, 0.02300, "Saviano et al. 1302.1200"),
            ("B3_MB_sym",     0.191, 0.10210, 0.10210, "MiniBooNE 2201.01724 (AM-GM min)"),
            ("B3_MB_best",    0.191, 0.02100, 0.50000, "MiniBooNE 2201.01724 best fit"),
            ("B4_Wood26",     0.100, 0.22100, 0.13000, "Woodward et al. 2609.26965 SBI"),
            ("B5_LSND_7eV2",  7.00,  0.02739, 0.02739, "LSND high-dm2 pocket"),
            ("B6_LSND_2sig",  1.20,  0.02236, 0.02236, "LSND 2sig-low env (s2_mue=0.002)"),
        ]
        bm_lookup = {b[0]: b for b in BENCHMARKS}
        print(f"  {'Benchmark':14s} {'dm2':>6s} {'m4':>5s} {'s2_mue':>7s} {'U4^2':>6s} {'s2_2thB':>7s} | {'T_res(0.05)':>11s} {'gamma_ad':>10s} | {'m4*sqrt(s2)':>11s}")
        for name, dm2, ue, um, desc in BENCHMARKS:
            m4 = math.sqrt(dm2)
            s2_mue = 4.0 * ue * um
            U4_sq = ue + um
            assert U4_sq >= math.sqrt(s2_mue) - 1e-12
            s2_2thB = 4.0 * U4_sq * (1.0 - U4_sq)
            c2_B = abs(1.0 - 2.0 * U4_sq)
            L_eff_ref = 4.0 * L_from_xi(0.05)
            T_res = ((dm2 * 1e-12 * max(c2_B, 0.05)) / (2.0 * 3.1514 * math.sqrt(2.0) * GF * L_eff_ref)) ** 0.25
            H_res = math.sqrt((np.pi**2 / 30.0) * 10.75) * (T_res**2) / (math.sqrt(3.0) * M_P_RED)
            gamma_ad = (dm2 * 1e-12 / (2.0 * 3.1514 * T_res)) * (s2_2thB / max(c2_B, 0.05)) / (4.0 * H_res)
            print(f"  {name:14s} {dm2:6.3f} {m4:5.3f} {s2_mue:7.4f} {U4_sq:6.4f} {s2_2thB:7.4f} | {T_res:8.3f} MeV {gamma_ad:10.2e} | {m4*math.sqrt(s2_mue):8.4f} eV")
            assert gamma_ad > 1e5

        rng = np.random.default_rng(1794)
        d_rand = rng.uniform(-1.0, 1.0, size=(10000, 3))
        ve_r = 2.0 * d_rand[:, 0] + d_rand[:, 1] + d_rand[:, 2]
        vm_r = d_rand[:, 0] + 2.0 * d_rand[:, 1] + d_rand[:, 2]
        fl_2f = (np.abs(2.0 * ve_r - vm_r) + np.abs(2.0 * vm_r - ve_r)) / 3.0
        rhs_bound = 0.5 * np.maximum(np.abs(ve_r), np.abs(vm_r))
        min_ratio = float(np.min(fl_2f / np.maximum(rhs_bound, 1e-15)))
        print(f"  2a. Two-flavor neutralization identity min ratio over 10^4 samples = {min_ratio:.6f} (>= 1.0)")
        assert min_ratio >= 1.0 - 1e-12

        sum_m_inv_min = 3.0 * math.sqrt(0.10)
        print(f"  2b. Inverted sterile ordering (dm41^2 <= -0.10 eV^2): sum m_active >= {sum_m_inv_min:.4f} eV "
              f"({sum_m_inv_min/SUM_MNU_DESI_LCDM:.1f}x DESI LCDM, {sum_m_inv_min/SUM_MNU_DESI_W0WA:.1f}x DESI w0waCDM)")
        assert sum_m_inv_min > 5.0 * SUM_MNU_DESI_W0WA

        # ---------------------------------------------------------------------
        # SECTION 3: REGIME I — FINE TWO-SIGN SCAN & FINE 2D (xi_0, T_h) SEQ SCAN
        # ---------------------------------------------------------------------
        print(f"\n[SECTION 3] REGIME I: FINE TWO-SIGN SCAN & FINE 2D (xi_0, T_h) SEQUENTIAL SCAN (t={time.time()-T_START_GLOBAL:.1f}s)", flush=True)
        GRID_STD = [0.0, 0.007, 0.0075, 0.008, 0.0085, 0.010, 0.015, 0.019, 0.0195, 0.020, 0.100]
        GRID_B2  = [0.0, 0.0062, 0.007, 0.0074, 0.0076, 0.0078, 0.008, 0.0084, 0.0086, 0.0088, 0.009, 0.010, 0.0158, 0.017, 0.020, 0.100]
        GRID_LOW = [0.0, 0.002, 0.003, 0.0038, 0.004, 0.005, 0.0055, 0.0065, 0.010, 0.100]
        GRID_B5  = [0.0, 0.010, 0.0245, 0.030, 0.034, 0.040, 0.055, 0.056, 0.060, 0.064, 0.100]

        def get_pos_grid(name):
            if name == "B2_Saviano": return GRID_B2
            if name in ("B3_MB_sym", "B3_MB_best", "B4_Wood26"): return GRID_LOW
            if name == "B5_LSND_7eV2": return GRID_B5
            return GRID_STD

        boltz_keys, boltz_jobs = [], []
        msw_keys, msw_jobs = [], []
        seen_um = set()
        for name, dm2, ue, um, _ in BENCHMARKS:
            pos_g = get_pos_grid(name)
            both_g = sorted(set(pos_g + [-x for x in pos_g if x > 0.0]))
            for xi0 in both_g:
                boltz_keys.append((name, xi0))
                boltz_jobs.append((dm2, ue, um, 0.0, (xi0, xi0, xi0), 25))
            U4_sq = ue + um
            ku = round(U4_sq, 6)
            for xi0 in pos_g:
                if xi0 == 0.0:
                    continue
                if (ku, xi0) not in seen_um:
                    seen_um.add((ku, xi0))
                    msw_keys.append((ku, xi0))
                    msw_jobs.append((1.0, U4_sq, xi0, 2.0, 150.0, 161, (0.25, 3.0), 0.3, 12.0, 3e-7, 3e-9))

        msw_futs = [pool.submit(_w_1p1, j) for j in msw_jobs]
        boltz_futs = [pool.submit(_w_boltz, j) for j in boltz_jobs]
        boltz_out = {k: f.result() for k, f in zip(boltz_keys, boltz_futs)}
        msw_out = {k: f.result() for k, f in zip(msw_keys, msw_futs)}
        max_uerr_r1 = max(r['u_err'] for r in msw_out.values())
        print(f"  3a. Fine two-sign uniform scan under decoupled max() rule ({len(boltz_jobs)} Boltzmann + {len(msw_jobs)} L150/N161 Bright MSW; max u_err={max_uerr_r1:.2e}):", flush=True)
        assert max_uerr_r1 < 3e-3

        r1_summary = {}
        for name, dm2, ue, um, desc in BENCHMARKS:
            m4 = math.sqrt(dm2)
            U4_sq = ue + um
            ku = round(U4_sq, 6)
            pos_g = get_pos_grid(name)
            both_g = sorted(set(pos_g + [-x for x in pos_g if x > 0.0]))
            best_all = (1e9, None); best_lbt = (1e9, None); best_pos_lbt = (1e9, None)
            surv_056, surv_076 = [], []
            for xi0 in both_g:
                br = boltz_out[(name, xi0)]
                mm = m4 * msw_out[(ku, abs(xi0))]['Rn4'] if xi0 != 0.0 else 0.0
                cm = br['m_eff_s']
                mx = max(cm, mm)
                yp_ok = (lbt_lo <= br['Yp'] <= lbt_hi)
                dn_ok = (br['dNeff_tot'] < DNEFF_GH26_95)
                rec = (xi0, cm, mm, br['Yp'], br['dNeff_tot'])
                if mx < best_all[0]: best_all = (mx, rec)
                if yp_ok and dn_ok and mx < best_lbt[0]: best_lbt = (mx, rec)
                if xi0 >= 0.0 and yp_ok and dn_ok and mx < best_pos_lbt[0]: best_pos_lbt = (mx, rec)
                if yp_ok and dn_ok and mx < MEFF_CHENG_NO_FIX: surv_056.append((xi0, mx))
                if yp_ok and dn_ok and mx < MEFF_CHENG_MAX_DESI: surv_076.append((xi0, mx))
            floor_hi = 2.0 * D0_from_xi(0.10) * m4
            r1_summary[name] = dict(best_all=best_all, best_lbt=best_lbt, best_pos_lbt=best_pos_lbt,
                                    surv_056=surv_056, surv_076=surv_076, floor_hi=floor_hi)
            xa, _, _, _, _ = best_all[1]
            xl, cml, mml, ypl, dnl = best_lbt[1]
            xp, _, _, ypp, dnp = best_pos_lbt[1]
            print(f"      {name:14s} ({len(both_g):2d} pts): global={best_all[0]:.4f}@xi={xa:+.4f} "
                  f"| LBT+dN={best_lbt[0]:.4f}@xi={xl:+.4f} (Yp={ypl:.4f},dN={dnl:.4f}) "
                  f"| xi>=0 LBT={best_pos_lbt[0]:.4f}@xi={xp:+.4f} (Yp={ypp:.4f},dN={dnp:.4f})", flush=True)
            assert boltz_out[(name, 0.0)]['dNeff_tot'] > 0.99 and boltz_out[(name, 0.0)]['Yp'] > 0.258

        assert len(r1_summary["B2_Saviano"]["surv_056"]) >= 6
        assert 0.0538 < r1_summary["B2_Saviano"]["best_lbt"][0] < 0.0545
        assert r1_summary["B5_LSND_7eV2"]["best_pos_lbt"][0] > 0.35

        # ---------------------------------------------------------------------
        # SECTION 3b: FINE 2D (xi_0, T_h) SEQUENTIAL COLLISIONAL -> 2+1 MSW SCAN
        # (BOTH xi_0 < 0 AND xi_0 >= 0 ACROSS ALL 8 BENCHMARKS + L150/N121 & L300/N181)
        # ---------------------------------------------------------------------
        print(f"\n  3b. Fine 2D (xi_0, T_h) Sequential Scan (Boltzmann -> 2+1 MSW, BOTH signs of xi_0) (t={time.time()-T_START_GLOBAL:.1f}s):", flush=True)

        # Every candidate minimum slice includes its full weak-decoupling T_h span (with T_h/T_res <= 3.7).
        SEQ_2D_PLAN = [
            # B2_Saviano: neg valley [-0.010, -0.0062] + pos valley [+0.0158]
            ("B2_Saviano",    -0.0100, [1.8, 1.6]),
            ("B2_Saviano",    -0.0080, [2.2, 2.0, 1.8, 1.5, 1.0, 0.7]),
            ("B2_Saviano",    -0.0070, [2.0, 1.9, 1.8]),
            ("B2_Saviano",    -0.0062, [2.2, 2.0, 1.9, 1.5, 1.0, 0.7]),
            ("B2_Saviano",    +0.0158, [2.0, 1.5, 1.3, 1.2, 1.0, 0.7]),
            # B6_LSND_2sig: neg valley [-0.010, -0.0070] + pos valley [+0.0190]
            ("B6_LSND_2sig",  -0.0100, [2.0, 1.5]),
            ("B6_LSND_2sig",  -0.0080, [2.2, 2.0, 1.9, 1.0, 0.7]),
            ("B6_LSND_2sig",  -0.0070, [2.2, 2.0, 1.9, 1.5, 1.0, 0.7]),
            ("B6_LSND_2sig",  +0.0190, [2.0, 1.5, 1.25, 1.0, 0.7]),
            # B1_LSND_sym: neg valley [-0.010, -0.0082] + pos valley [+0.0195]
            ("B1_LSND_sym",   -0.0085, [2.0, 1.9, 1.5, 0.7]),
            ("B1_LSND_sym",   -0.0082, [2.2, 2.0, 1.95, 1.5, 1.0, 0.7]),
            ("B1_LSND_sym",   +0.0195, [2.0, 1.5, 1.3, 1.0, 0.7]),
            # B1_LSND_muDom: neg valley [-0.0075] + pos valley [+0.0150]
            ("B1_LSND_muDom", -0.0075, [2.5, 2.2, 2.0, 1.5, 0.7]),
            ("B1_LSND_muDom", +0.0150, [2.0, 1.7, 1.5, 1.0, 0.7]),
            # B3_MB_sym: neg valley [-0.0055, -0.0050] + pos valley [+0.0065]
            ("B3_MB_sym",     -0.0055, [2.0, 1.6, 1.5, 1.0, 0.7, 0.5]),
            ("B3_MB_sym",     -0.0050, [2.0, 1.7, 1.0, 0.5]),
            ("B3_MB_sym",     +0.0065, [2.0, 1.5, 1.0, 0.7, 0.5]),
            # B3_MB_best: neg valley [-0.0020] + pos valley [+0.0050] (T_res = 0.41-0.51 MeV)
            ("B3_MB_best",    -0.0020, [1.8, 1.7, 1.5, 1.0, 0.5]),
            ("B3_MB_best",    +0.0050, [1.5, 1.0, 0.7, 0.5]),
            # B4_Wood26: neg [-0.0040] + pos [+0.0040] (T_res = 0.57 MeV)
            ("B4_Wood26",     -0.0040, [1.7, 1.5, 1.0, 0.7, 0.5]),
            ("B4_Wood26",     +0.0040, [1.7, 1.5, 1.0, 0.7, 0.5]),
            # B5_LSND_7eV2: neg [-0.0340, -0.0245] + newly resolved pos LBT window [+0.0550]
            ("B5_LSND_7eV2",  -0.0340, [2.5, 2.0, 1.0]),
            ("B5_LSND_7eV2",  -0.0245, [2.5, 2.0, 1.9, 1.5, 1.0]),
            ("B5_LSND_7eV2",  +0.0550, [2.0, 1.5, 1.3, 1.2, 1.0]),
        ]

        # Step 1: Solve Boltzmann trajectories once per (bm, xi0) slice (reused for BOTH 2D scan AND convergence!)
        b_multi_jobs = [(bm, bm_lookup[bm][1], bm_lookup[bm][2], bm_lookup[bm][3], x0, ths)
                        for bm, x0, ths in SEQ_2D_PLAN]
        b_multi_res = list(pool.map(_w_boltz_multi, b_multi_jobs))
        b_multi_map = {(bm, x0): sts for bm, x0, sts in b_multi_res}

        # Step 2: Submit heaviest L300/N181 and L150/N121 convergence checks FIRST (reusing b_multi_map!)
        SEQ_CONV_SPECS = [
            # Exact Reviewer Round-2 reproductions (L80/N61 -> L150/N121 -> L300/N181)
            ("Rev2_B2(-0.008,1.8)",  "B2_Saviano",   -0.0080, 1.80, 150.0, 121, 'flavor'),
            ("Rev2_B2(-0.008,1.8)",  "B2_Saviano",   -0.0080, 1.80, 300.0, 181, 'flavor'),
            ("Rev2_B6(-0.008,2.0)",  "B6_LSND_2sig", -0.0080, 2.00, 150.0, 121, 'flavor'),
            ("Rev2_B6(-0.008,2.0)",  "B6_LSND_2sig", -0.0080, 2.00, 300.0, 181, 'flavor'),
            # L150/N121 & L300/N181 convergence at true 2D minima (both signs across all 8 benchmarks)
            ("Min_B2_neg",           "B2_Saviano",   -0.0062, 2.00, 150.0, 121, 'flavor'),
            ("Min_B2_neg",           "B2_Saviano",   -0.0062, 2.00, 300.0, 181, 'flavor'),
            ("Min_B2_pos",           "B2_Saviano",   +0.0158, 1.30, 150.0, 121, 'flavor'),
            ("Min_B6_neg",           "B6_LSND_2sig", -0.0070, 2.00, 150.0, 121, 'flavor'),
            ("Min_B6_pos",           "B6_LSND_2sig", +0.0190, 1.25, 150.0, 121, 'flavor'),
            ("Min_B1s_neg",          "B1_LSND_sym",  -0.0085, 1.90, 150.0, 121, 'flavor'),
            ("Min_B1s_pos",          "B1_LSND_sym",  +0.0195, 1.30, 150.0, 121, 'flavor'),
            ("Min_B1m_neg",          "B1_LSND_muDom",-0.0075, 2.20, 150.0, 121, 'flavor'),
            ("Min_B3s_neg",          "B3_MB_sym",    -0.0055, 1.60, 150.0, 121, 'flavor'),
            ("Min_B3s_pos",          "B3_MB_sym",    +0.0065, 1.50, 150.0, 121, 'flavor'),
            ("Min_B3b_neg",          "B3_MB_best",   -0.0020, 1.70, 150.0, 121, 'flavor'),
            ("Min_B4_pos",           "B4_Wood26",    +0.0040, 1.50, 150.0, 121, 'flavor'),
            ("Min_B4_pos",           "B4_Wood26",    +0.0040, 1.50, 300.0, 181, 'flavor'),
            ("Min_B5_neg",           "B5_LSND_7eV2", -0.0245, 2.00, 150.0, 121, 'flavor'),
            ("Min_B5_pos",           "B5_LSND_7eV2", +0.0550, 1.30, 150.0, 121, 'flavor'),
            # Matter-eigenbasis handoff comparisons at the flavor-dip minima (quantifying basis sensitivity)
            ("Matt_B2_neg",          "B2_Saviano",   -0.0080, 1.80,  80.0,  61, 'matter'),
            ("Matt_B2_pos",          "B2_Saviano",   +0.0158, 1.30,  80.0,  61, 'matter'),
            ("Matt_B6_neg",          "B6_LSND_2sig", -0.0070, 2.00,  80.0,  61, 'matter'),
            ("Matt_B1s_neg",         "B1_LSND_sym",  -0.0085, 1.90,  80.0,  61, 'matter'),
            ("Matt_B4_pos",          "B4_Wood26",    +0.0040, 1.50,  80.0,  61, 'matter'),
        ]
        def _calc_Tres(dm2, ue, um, x0):
            U4 = ue + um
            c2B = max(abs(1.0 - 2.0 * U4), 0.05)
            L_eff = 4.0 * abs(L_from_xi(x0))
            return ((dm2 * 1e-12 * c2B) / (2.0 * 3.1514 * math.sqrt(2.0) * GF * L_eff)) ** 0.25

        seq_conv_order = sorted(range(len(SEQ_CONV_SPECS)), key=lambda i: -(SEQ_CONV_SPECS[i][4] * SEQ_CONV_SPECS[i][5]))
        seq_conv_futs = {}
        for i in seq_conv_order:
            lbl, bm, x0, th, lam, ny, bas = SEQ_CONV_SPECS[i]
            _, dm2, ue, um, _ = bm_lookup[bm]
            T_res = _calc_Tres(dm2, ue, um, x0)
            bs = b_multi_map[(bm, x0)][th]
            seq_conv_futs[i] = pool.submit(_w_seq_from_state, (lbl, dm2, ue, um, x0, th, T_res, bs, lam, ny, bas))

        # Step 3: Dispatch all L80/N61 2D sequential MSW runs
        seq_2d_futs = []
        for bm, x0, ths in SEQ_2D_PLAN:
            _, dm2, ue, um, _ = bm_lookup[bm]
            T_res = _calc_Tres(dm2, ue, um, x0)
            sts = b_multi_map[(bm, x0)]
            for th in ths:
                seq_2d_futs.append(pool.submit(
                    _w_seq_from_state, (bm, dm2, ue, um, x0, th, T_res, sts[th], 80.0, 61, 'flavor')
                ))

        seq_2d_out = [f.result() for f in seq_2d_futs]
        seq_conv_out = [seq_conv_futs[i].result() for i in range(len(SEQ_CONV_SPECS))]
        seq_conv_map = {(r['name'], int(r['Lam']), r['Ny'], r['init_basis']): r for r in seq_conv_out}
        seq_2d_lookup = {(r['name'], r['xi0'], r['T_h']): r for r in seq_2d_out}

        print(f"      Completed {len(seq_2d_out)} fine 2D (xi_0, T_h) L80/N61 sequential runs + {len(seq_conv_out)} L150/N121, L300/N181 & matter-basis checks!", flush=True)

        # Print exact Reviewer Round-2 reproductions
        print("      3b-i. Reviewer Round-2 Diagnostic Reproduction & Convergence (L80/N61 -> L150/N121 -> L300/N181):")
        rev2_pairs = [
            ("Rev2_B2(-0.008,1.8)", "B2_Saviano",   -0.0080, 1.80),
            ("Rev2_B6(-0.008,2.0)", "B6_LSND_2sig", -0.0080, 2.00),
        ]
        for lbl, bm, x0, th in rev2_pairs:
            r80 = seq_2d_lookup[(bm, x0, th)]
            r150 = seq_conv_map[(lbl, 150, 121, 'flavor')]
            r300 = seq_conv_map[(lbl, 300, 181, 'flavor')]
            print(f"        {lbl:20s}: L80/N61={r80['meff4']:.5f}, L150/N121={r150['meff4']:.5f}, L300/N181={r300['meff4']:.5f} eV (max tr_err={max(r80['tr_err'],r150['tr_err'],r300['tr_err']):.1e})")
            assert max(r80['tr_err'], r150['tr_err'], r300['tr_err']) < 1e-13
        assert 0.0494 < seq_2d_lookup[("B2_Saviano", -0.0080, 1.80)]['meff4'] < 0.0499
        assert 0.0496 < seq_conv_map[("Rev2_B2(-0.008,1.8)", 150, 121, 'flavor')]['meff4'] < 0.0501
        assert seq_conv_map[("Rev2_B2(-0.008,1.8)", 300, 181, 'flavor')]['meff4'] < MEFF_CHENG_IO_MAX
        assert 0.0549 < seq_2d_lookup[("B6_LSND_2sig", -0.0080, 2.00)]['meff4'] < 0.0554
        assert seq_conv_map[("Rev2_B6(-0.008,2.0)", 150, 121, 'flavor')]['meff4'] < MEFF_CHENG_NO_FIX
        assert seq_conv_map[("Rev2_B6(-0.008,2.0)", 300, 181, 'flavor')]['meff4'] < MEFF_CHENG_NO_FIX

        # Analyze & summarize 2D (xi_0, T_h) sequential results per benchmark (BOTH signs!)
        print("      3b-ii. Fine 2D (xi_0, T_h) Sequential Summary per Benchmark (LBT+dNeff allowed, L80/N61):")
        by_bm_2d = {}
        for r in seq_2d_out:
            assert r['tr_err'] < 1e-13
            st1 = b_multi_map[(r['name'], r['xi0'])][1.0]
            r['Yp'] = st1['Yp']; r['dNeff'] = st1['dNeff_tot']
            r['ok_lbt'] = (lbt_lo <= r['Yp'] <= lbt_hi) and (r['dNeff'] < DNEFF_GH26_95)
            by_bm_2d.setdefault(r['name'], []).append(r)

        seq_2d_summary = {}
        for name, _, _, _, _ in BENCHMARKS:
            rows = [r for r in by_bm_2d[name] if r['ok_lbt']]
            neg_rows = [r for r in rows if r['xi0'] < 0]
            pos_rows = [r for r in rows if r['xi0'] > 0]
            best_neg = min(neg_rows, key=lambda r: r['meff4'])
            best_pos = min(pos_rows, key=lambda r: r['meff4'])
            neg_slice = [r['meff4'] for r in neg_rows if r['xi0'] == best_neg['xi0']]
            pos_slice = [r['meff4'] for r in pos_rows if r['xi0'] == best_pos['xi0']]
            neg_sp = max(neg_slice) - min(neg_slice)
            pos_sp = max(pos_slice) - min(pos_slice)
            surv_io = [r for r in rows if r['meff4'] < MEFF_CHENG_IO_MAX]
            surv_no = [r for r in rows if r['meff4'] < MEFF_CHENG_NO_FIX]
            surv_76 = [r for r in rows if r['meff4'] < MEFF_CHENG_MAX_DESI]
            seq_2d_summary[name] = dict(best_neg=best_neg, best_pos=best_pos, neg_sp=neg_sp, pos_sp=pos_sp,
                                        surv_io=surv_io, surv_no=surv_no, surv_76=surv_76)
            print(f"        {name:14s}: neg_min={best_neg['meff4']:.5f}@(xi={best_neg['xi0']:+.4f},Th={best_neg['T_h']:.2f},sp={neg_sp:.4f},Yp={best_neg['Yp']:.4f},dN={best_neg['dNeff']:.4f}) "
                  f"| pos_min={best_pos['meff4']:.5f}@(xi={best_pos['xi0']:+.4f},Th={best_pos['T_h']:.2f},sp={pos_sp:.4f},Yp={best_pos['Yp']:.4f},dN={best_pos['dNeff']:.4f}) "
                  f"| <0.0528:{len(surv_io)} <0.0560:{len(surv_no)} <0.0756:{len(surv_76)}", flush=True)

        print("      3b-iii. Convergence (L150/N121 & L300/N181) and Matter-Basis Checks at Key 2D Minima:")
        for r in seq_conv_out:
            if not r['name'].startswith("Rev2_"):
                print(f"        {r['name']:15s} (xi={r['xi0']:+.4f}, Th={r['T_h']:.2f}, L{int(r['Lam']):3d}/N{r['Ny']:3d}, {r['init_basis']:6s}): "
                      f"meff4={r['meff4']:.5f} eV (tr_err={r['tr_err']:.1e})")
                assert r['tr_err'] < 1e-13

        # Narrowed, exact Round-2 sequential assertions:
        # Tier 1: Handoff-error-controlled exclusions on BOTH signs vs ALL 16 SPA+DESI bounds (< 0.0756 eV)
        for nm in ("B3_MB_best", "B4_Wood26"):
            s = seq_2d_summary[nm]
            assert s['best_neg']['meff4'] > MEFF_CHENG_MAX_DESI and s['neg_sp'] < (s['best_neg']['meff4'] - MEFF_CHENG_MAX_DESI)
            assert s['best_pos']['meff4'] > MEFF_CHENG_MAX_DESI and s['pos_sp'] < (s['best_pos']['meff4'] - MEFF_CHENG_MAX_DESI)
        assert seq_conv_map[("Min_B3b_neg", 150, 121, 'flavor')]['meff4'] > 0.21
        assert seq_conv_map[("Min_B4_pos",  300, 181, 'flavor')]['meff4'] > 0.10
        # Tier 2: Every 2D point > 0.0756 eV on both signs (> 0.212 SPA-only for B5), but large T_h spread
        assert seq_2d_summary["B5_LSND_7eV2"]['best_neg']['meff4'] > MEFF_CHENG_SPA_ONLY
        assert seq_2d_summary["B5_LSND_7eV2"]['best_pos']['meff4'] > MEFF_CHENG_SPA_ONLY
        assert seq_2d_summary["B1_LSND_muDom"]['best_neg']['meff4'] > 0.11
        assert seq_2d_summary["B1_LSND_muDom"]['best_pos']['meff4'] > 0.12
        assert seq_2d_summary["B1_LSND_muDom"]['pos_sp'] < (seq_2d_summary["B1_LSND_muDom"]['best_pos']['meff4'] - MEFF_CHENG_NO_FIX)
        assert seq_2d_summary["B3_MB_sym"]['best_neg']['meff4'] > MEFF_CHENG_MAX_DESI
        assert seq_2d_summary["B3_MB_sym"]['best_pos']['meff4'] > MEFF_CHENG_MAX_DESI
        assert seq_conv_map[("Min_B3s_neg", 150, 121, 'flavor')]['meff4'] > MEFF_CHENG_MAX_DESI
        # Tier 3: Handoff-dependent / Open pockets (B2 survives IO max 0.0528; B6 survives NO 0.0560; none error-controlled on xi_0 >= 0)
        assert len(seq_2d_summary["B2_Saviano"]['surv_io']) >= 6
        assert MEFF_CHENG_IO_FIX < seq_2d_summary["B2_Saviano"]['best_neg']['meff4'] < 0.0490
        assert MEFF_CHENG_IO_FIX < seq_conv_map[("Min_B2_neg", 300, 181, 'flavor')]['meff4'] < 0.0490
        assert MEFF_CHENG_NO_FIX < seq_2d_summary["B2_Saviano"]['best_pos']['meff4'] < 0.0580
        assert seq_2d_summary["B2_Saviano"]['pos_sp'] > (seq_2d_summary["B2_Saviano"]['best_pos']['meff4'] - MEFF_CHENG_NO_FIX)
        assert len(seq_2d_summary["B6_LSND_2sig"]['surv_no']) >= 3
        assert MEFF_CHENG_IO_MAX < seq_2d_summary["B6_LSND_2sig"]['best_neg']['meff4'] < MEFF_CHENG_NO_FIX
        assert MEFF_CHENG_IO_MAX < seq_conv_map[("Min_B6_neg", 150, 121, 'flavor')]['meff4'] < MEFF_CHENG_NO_FIX
        assert MEFF_CHENG_NO_FIX < seq_2d_summary["B6_LSND_2sig"]['best_pos']['meff4'] < MEFF_CHENG_MAX_DESI
        assert seq_2d_summary["B6_LSND_2sig"]['pos_sp'] > (seq_2d_summary["B6_LSND_2sig"]['best_pos']['meff4'] - MEFF_CHENG_NO_FIX)
        assert MEFF_CHENG_NO_FIX < seq_2d_summary["B1_LSND_sym"]['best_neg']['meff4'] < MEFF_CHENG_MAX_DESI
        assert seq_2d_summary["B1_LSND_sym"]['best_pos']['meff4'] > MEFF_CHENG_MAX_DESI
        assert seq_2d_summary["B1_LSND_sym"]['neg_sp'] > (seq_2d_summary["B1_LSND_sym"]['best_neg']['meff4'] - MEFF_CHENG_NO_FIX)
        assert seq_2d_summary["B1_LSND_sym"]['pos_sp'] > (seq_2d_summary["B1_LSND_sym"]['best_pos']['meff4'] - MEFF_CHENG_NO_FIX)

        # ---------------------------------------------------------------------
        # SECTION 4: REGIME II — SCAN OF 58 SAMPLED POINTS ON L_tot = 0 CIRCLE
        # ---------------------------------------------------------------------
        print(f"\n[SECTION 4] REGIME II: SCAN OF 58 SAMPLED POINTS ON L_tot = 0 CIRCLE (t={time.time()-T_START_GLOBAL:.1f}s)", flush=True)
        fc_keys, fc_jobs = [], []
        for ord_ in ['NH', 'IH']:
            for phi_deg in [0, 90, 139, 150, 270, 330]:
                phi = math.radians(phi_deg)
                amps = [0.1, 0.5, 1.0, 1.8] if phi_deg < 200 else [0.5, 1.0]
                for A in amps:
                    tx_e = A * math.cos(phi)
                    tx_m = A * (-0.5 * math.cos(phi) + 0.5 * math.sqrt(3.0) * math.sin(phi))
                    xis = (xi_from_tilde(tx_e), xi_from_tilde(tx_m), xi_from_tilde(-tx_e - tx_m))
                    fc_keys.append((ord_, phi_deg, A))
                    fc_jobs.append((xis, 1.2, 0.02739, 0.02739, ord_, 30.0, 1.0, 14, True))
        fc_out = list(pool.map(_w_coflasy, fc_jobs))

        print("  4a. LSND best fit B1, 40 sampled points on Domcke circle (NH & IH):")
        b1_fc_min = {'NH': 1e9, 'IH': 1e9}; b1_fc_dneff_min = {'NH': 1e9, 'IH': 1e9}
        for (ord_, phi_deg, A), res in zip(fc_keys, fc_out):
            dNeff = res['N_eff_tot'] - sm3['N_eff_tot']
            yp = Yp_domcke_fit(res['xi_e_eff'], dNeff, res['delta_T'])
            assert res['L_err'] < 3e-5 and res['ok']
            b1_fc_min[ord_] = min(b1_fc_min[ord_], res['m_eff_bright'])
            b1_fc_dneff_min[ord_] = min(b1_fc_dneff_min[ord_], dNeff)
            if (phi_deg in (0, 90, 139, 150) and A in (0.5, 1.0, 1.8)) or (phi_deg in (270, 330) and A == 1.0):
                print(f"      {ord_:>3s} phi={phi_deg:3d} A={A:3.1f} | dN={dNeff:+7.4f} ms={res['m_eff_s']:.4f} mB={res['m_eff_bright']:.4f} xi_e={res['xi_e_eff']:+7.4f} Yp={yp:.4f} (L_err={res['L_err']:.1e})")
        print(f"      ==> B1 (40 sampled L_tot=0 pts) minima: NH mB >= {b1_fc_min['NH']:.4f} eV; IH mB >= {b1_fc_min['IH']:.4f} eV (dN >= {b1_fc_dneff_min['IH']:+.4f})", flush=True)
        assert b1_fc_min['NH'] > MEFF_CHENG_MAX_DESI and b1_fc_min['IH'] > MEFF_CHENG_SPA_ONLY and b1_fc_dneff_min['IH'] > DNEFF_GH26_95

        asym_keys, asym_jobs = [], []
        for lbl, ue, um in [("muDom (0.0075,0.10)", 0.0075, 0.10), ("eDom (0.10,0.0075)", 0.10, 0.0075)]:
            for phi_deg in [0, 139, 150]:
                phi = math.radians(phi_deg)
                tx_e = math.cos(phi); tx_m = -0.5*math.cos(phi) + 0.5*math.sqrt(3.0)*math.sin(phi)
                xis = (xi_from_tilde(tx_e), xi_from_tilde(tx_m), xi_from_tilde(-tx_e - tx_m))
                asym_keys.append((lbl, phi_deg))
                asym_jobs.append((xis, 1.2, ue, um, 'NH', 30.0, 1.0, 14, True))
        asym_out = list(pool.map(_w_coflasy, asym_jobs))
        print("  4b. LSND B1 asymmetric splits (6 sampled points, NH phi=0, 139, 150; A=1.0):")
        for (lbl, phi_deg), res in zip(asym_keys, asym_out):
            dNeff = res['N_eff_tot'] - sm3['N_eff_tot']
            yp = Yp_domcke_fit(res['xi_e_eff'], dNeff, res['delta_T'])
            print(f"      {lbl:20s} phi={phi_deg:3d}: dN={dNeff:+.4f}, mB={res['m_eff_bright']:.4f} eV, xi_e={res['xi_e_eff']:+.4f}, Yp={yp:.4f}")
            assert res['m_eff_bright'] > MEFF_CHENG_MAX_DESI

        low_bms = [("B3_MB_sym", 0.191, 0.1021, 0.1021), ("B3_MB_best", 0.191, 0.0210, 0.5000), ("B4_Wood26", 0.100, 0.2210, 0.1300)]
        low_circ_keys, low_circ_jobs, low_p0_keys, low_p0_jobs = [], [], [], []
        for name, dm2, ue, um in low_bms:
            for ord_, phi_deg in [('NH', 139), ('IH', 150)]:
                phi = math.radians(phi_deg)
                tx_e = math.cos(phi); tx_m = -0.5*math.cos(phi) + 0.5*math.sqrt(3.0)*math.sin(phi)
                xis = (xi_from_tilde(tx_e), xi_from_tilde(tx_m), xi_from_tilde(-tx_e - tx_m))
                low_circ_keys.append((name, ord_, phi_deg))
                low_circ_jobs.append((xis, dm2, ue, um, ord_, 30.0, 1.0, 14, True))
            for A in [0.5, 1.0]:
                low_p0_keys.append((name, A))
                low_p0_jobs.append((dm2, ue, um, A, 14, 41, 150.0))
        low_p0_keys.extend([("B4_Wood26_N81", 1.0), ("B4_Wood26_L300", 1.0)])
        low_p0_jobs.extend([(0.100, 0.2210, 0.1300, 1.0, 14, 81, 150.0), (0.100, 0.2210, 0.1300, 1.0, 14, 81, 300.0)])

        low_circ_out = dict(zip(low_circ_keys, pool.map(_w_coflasy, low_circ_jobs)))
        low_p0_out = dict(zip(low_p0_keys, pool.map(_w_lowdm2_phi0, low_p0_jobs)))
        print("  4c. Low-dm2 benchmarks (12 sampled points) + converged 2+1 MSW (Ny=41, L150) on NH phi=0:")
        for name, dm2, ue, um in low_bms:
            for ord_, phi_deg in [('NH', 139), ('IH', 150)]:
                res = low_circ_out[(name, ord_, phi_deg)]
                dNeff = res['N_eff_tot'] - sm3['N_eff_tot']
                print(f"      {name:11s} {ord_} phi={phi_deg:3d} A=1.0: dN={dNeff:+.4f}, mB={res['m_eff_bright']:.4f} eV")
                assert dNeff > DNEFF_GH26_95 and res['m_eff_bright'] > MEFF_CHENG_MAX_DESI
            for A in [0.5, 1.0]:
                res, r_msw = low_p0_out[(name, A)]
                dNeff = res['N_eff_tot'] - sm3['N_eff_tot']
                yp = Yp_domcke_fit(res['xi_e_eff'], dNeff, res['delta_T'])
                print(f"      {name:11s} NH phi=  0 A={A:.1f}: Yp={yp:.4f} | 2+1 MSW (N41): meff4={r_msw['meff4']:.4f} eV (tr_err={r_msw['tr_err']:.1e})")
                assert r_msw['meff4'] > MEFF_CHENG_MAX_DESI and r_msw['tr_err'] < 1e-13
        _, r_b4_n81 = low_p0_out[("B4_Wood26_N81", 1.0)]
        _, r_b4_l300 = low_p0_out[("B4_Wood26_L300", 1.0)]
        print(f"      Convergence check (B4_Wood26 A=1.0): L150/N41={low_p0_out[('B4_Wood26', 1.0)][1]['meff4']:.4f}, L150/N81={r_b4_n81['meff4']:.4f}, L300/N81={r_b4_l300['meff4']:.4f} eV")
        assert r_b4_n81['meff4'] > MEFF_CHENG_MAX_DESI and r_b4_l300['meff4'] > MEFF_CHENG_MAX_DESI

        # ---------------------------------------------------------------------
        # SECTION 5: REGIME III — SCAN OF 37 SAMPLED NON-ZERO L & OBLIQUE POINTS
        # ---------------------------------------------------------------------
        print(f"\n[SECTION 5] REGIME III: SCAN OF 37 SAMPLED NON-ZERO TOTAL L & OBLIQUE POINTS (t={time.time()-T_START_GLOBAL:.1f}s)", flush=True)
        r3_keys, r3_jobs = [], []
        for ord_ in ['NH', 'IH']:
            for L_tot in [0.04, 0.08, -0.04, -0.08]:
                sum_tx = 6.0 * L_tot
                pts = [(sum_tx/3.0, sum_tx/3.0), (0.0, sum_tx/2.0), (-0.4, 0.4 + sum_tx), (0.4, -0.4 + sum_tx)]
                for txe, txm in pts:
                    xis = (xi_from_tilde(txe), xi_from_tilde(txm), xi_from_tilde(sum_tx - txe - txm))
                    r3_keys.append((ord_, L_tot, xis))
                    r3_jobs.append((xis, 1.2, 0.02739, 0.02739, ord_, 30.0, 1.0, 14, True))
        r3_out = list(pool.map(_w_coflasy, r3_jobs))

        print("  5a. Coupled 3+1 COFLASY scan on 32 sampled oblique points across L in {+-0.04, +-0.08} (LSND B1):")
        by_slice = {}
        all32_ms, all32_yp, all32_lerr = [], [], []
        for (ord_, L_tot, xis), res in zip(r3_keys, r3_out):
            assert res['L_err'] < 3e-5 and res['ok']
            dNeff = res['N_eff_tot'] - sm3['N_eff_tot']
            yp = Yp_domcke_fit(res['xi_e_eff'], dNeff, res['delta_T'])
            all32_ms.append(res['m_eff_s']); all32_yp.append(yp); all32_lerr.append(res['L_err'])
            cand = (res['m_eff_bright'], xis, dNeff, res['m_eff_s'], res['m_eff_2flav'], res['xi_e_eff'], yp)
            k = (ord_, L_tot)
            if k not in by_slice or cand[0] < by_slice[k][0]:
                by_slice[k] = cand
        for ord_ in ['NH', 'IH']:
            for L_tot in [0.04, 0.08, -0.04, -0.08]:
                mB, xis, dn, ms, m2, xe, yp = by_slice[(ord_, L_tot)]
                print(f"      {ord_} L={L_tot:+5.2f} min-mB: mB={mB:.4f}, m2f={m2:.4f} eV | xi_e={xe:+.4f}, Yp={yp:.4f}")
                assert mB > 0.14
        n_out_lbt = sum(1 for yp in all32_yp if yp < lbt_lo or yp > lbt_hi)
        print(f"      ==> All 32 points: ms in [{min(all32_ms):.4f}, {max(all32_ms):.4f}] eV, {n_out_lbt}/32 outside LBT 95% CL, max L_err={max(all32_lerr):.1e}")
        assert n_out_lbt == 32

        ob_cases = [
            ("Oblique B1 (0,+0.05,+0.05)",  1.20,  0.02739, 0.02739, (0.00, 0.05, 0.05), 150.0, 41),
            ("Oblique B1 (0,+0.10,+0.10)",  1.20,  0.02739, 0.02739, (0.00, 0.10, 0.10), 150.0, 41),
            ("Zero-vB B1 (+0.05,-0.05,0)",  1.20,  0.02739, 0.02739, (0.05, -0.05, 0.00), 150.0, 41),
            ("Oblique B3 (0,+0.10,+0.10)",  0.191, 0.10210, 0.10210, (0.00, 0.10, 0.10), 150.0, 41),
            ("Oblique B4 (0,+0.10,+0.10)",  0.100, 0.22100, 0.13000, (0.00, 0.10, 0.10), 150.0, 41),
            ("Chk Obl B1 (0,+0.05,+0.05)",  1.20,  0.02739, 0.02739, (0.00, 0.05, 0.05), 300.0, 81),
            ("Chk ZvB B1 (+0.05,-0.05,0)",  1.20,  0.02739, 0.02739, (0.05, -0.05, 0.00), 150.0, 81),
        ]
        ob_out = list(pool.map(_w_2p1, [(dm2, ue, um, xv, None, None, None, None, lam, ny, (0.3, 2.5), 1e-5, 1e-7)
                                        for _, dm2, ue, um, xv, lam, ny in ob_cases]))
        print("  5b. Direct 2+1 (e,mu,s) coherent MSW QKE on 5 sampled BBN-evading oblique & zero-vB states:")
        for (lbl, _, _, _, _, lam, ny), r21 in zip(ob_cases, ob_out):
            print(f"      {lbl:28s} (L{int(lam)}/N{ny}): Rn4={r21['Rn4']:.4f}, meff4={r21['meff4']:.4f} eV (tr_err={r21['tr_err']:.1e})")
            assert r21['meff4'] > 0.11 and r21['tr_err'] < 1e-13

    elapsed = time.time() - T_START_GLOBAL
    ru_self = resource.getrusage(resource.RUSAGE_SELF)
    ru_child = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu_tot = ru_self.ru_utime + ru_self.ru_stime + ru_child.ru_utime + ru_child.ru_stime
    print("\n" + "=" * 90)
    print(f"ALL VALIDATIONS, CONVERGENCE CHECKS & FINE 2D (xi_0, T_h) ASSERTIONS PASSED! (wall = {elapsed:.1f} s, CPU = {cpu_tot:.1f} s)")
    print("=" * 90)

if __name__ == '__main__':
    main()
