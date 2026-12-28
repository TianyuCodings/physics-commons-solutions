#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-001794 (PC-1794):
Quantitative Exclusion of Primordial Neutrino Lepton Asymmetries for eV-Scale
3+1 LSND / MiniBooNE Sterile Neutrinos Using 2025-2026 Cosmological Bounds.

Self-contained Python 3 script using stdlib, numpy, and scipy ONLY (no network).
Reproduces every analytical identity, solver validation, convergence test,
and numerical exclusion reported in SOLUTION.md.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import math
import multiprocessing as mp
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
F_FD = 0.995             # Fermi-Dirac collision correction factor (2502.14960)
EPS_FD = 0.049           # Pauli-blocking correction factor (2502.14960)
TH12 = np.arcsin(np.sqrt(0.307))
TH13 = np.arcsin(np.sqrt(0.0220))
TH23 = np.arcsin(np.sqrt(0.546))
DM21_EV2 = 7.53e-5
DM31_NH_EV2 = +2.528e-3
DM31_IH_EV2 = -2.453e-3

# Published 2025-2026 cosmological bounds
YP_LBT26_MEAN = 0.2458        # Aver et al. 2601.22238 (LBT Yp IV)
YP_LBT26_SIG = 0.0013
YP_PDG24_MEAN = 0.245         # PDG 2024 conservative check
YP_PDG24_SIG = 0.003
DNEFF_GH26_95 = 0.107         # Goldstein & Hill 2603.13226 (95% CL, Delta N_eff >= 0)
MEFF_CHENG_NO_FIX = 0.0560    # Cheng et al. 2612.35388 Case B.2.2 NO fixed N_eff^act (95% CL; max of all 12 massive-active cases)
MEFF_CHENG_IO_FIX = 0.0462    # Cheng et al. 2612.35388 Case B.2.2 IO fixed N_eff^act (95% CL)
MEFF_CHENG_MAX_DESI = 0.0756  # Most conservative SPA+DESI DR2 across all 16 cases (Case B.1.2 massless active, 2612.35388)
MEFF_CHENG_SPA_ONLY = 0.212   # Most conservative SPA-only (no DESI) upper bound (Case B.1.1, 2612.35388)
SUM_MNU_DESI_LCDM = 0.0642    # DESI DR2 2503.14738 LambdaCDM CamSpec (95% CL)
SUM_MNU_DESI_W0WA = 0.163     # DESI DR2 2503.14738 w0waCDM (95% CL)

# =============================================================================
# SHARED C^2-SMOOTH e+- THERMODYNAMICS TABLES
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

def fast_epm(T_g):
    if T_g < 0.015:
        return 0.0, 0.0, 0.0
    if T_g > 120.0:
        r0 = 7.0 * np.pi**2 / 60.0
        return r0, r0 / 3.0, 4.0 * r0
    lt = math.log(T_g)
    return float(_SPL_RHO_E(lt)), float(_SPL_P_E(lt)), float(_SPL_DRHO_E(lt))

# Exact entropy-conserving photon temperature z_g(T_cm) table for Boltzmann & BBN
_S_EM_LOW = 4.0 * np.pi**2 / 45.0
_S_EM_HIGH = (4.0 * np.pi**2 / 45.0) * (11.0 / 4.0)
_ZG_GRID = np.empty_like(_LOG_T_GRID)
_H_RAD_GRID = np.empty_like(_LOG_T_GRID)
_Z_CURR = 1.0
for _i in range(len(_LOG_T_GRID) - 1, -1, -1):
    _Tcm = math.exp(_LOG_T_GRID[_i])
    # Solve (4pi^2/45 + rho_e(z Tcm) + P_e(z Tcm)) * z^3 = S_EM_HIGH
    lo, hi = 1.0, (11.0 / 4.0) ** (1.0 / 3.0) + 1e-4
    for _ in range(45):
        mid = 0.5 * (lo + hi)
        _r, _p, _ = fast_epm(mid * _Tcm)
        if (_S_EM_LOW + _r + _p) * mid**3 < _S_EM_HIGH:
            lo = mid
        else:
            hi = mid
    _zg = 0.5 * (lo + hi)
    _ZG_GRID[_i] = _zg

_SPL_ZG = CubicSpline(_LOG_T_GRID, _ZG_GRID)

def fast_zg(T_cm):
    if T_cm >= 120.0:
        return 1.0
    if T_cm <= 0.015:
        return (11.0 / 4.0) ** (1.0 / 3.0)
    return float(_SPL_ZG(math.log(T_cm)))

# Utility mappings for Fermi-Dirac degeneracy parameter xi
def xi_from_tilde(t_xi):
    """Exact inverse of xi + xi^3 / pi^2 = t_xi."""
    arg = 3.0 * np.sqrt(3.0) / (2.0 * np.pi) * t_xi
    return (2.0 * np.pi / np.sqrt(3.0)) * np.sinh(np.arcsinh(arg) / 3.0)

def _r_init_exact(xi):
    """Exact COFLASY initial diagonal element r_aa = -(4/(3 zeta3)) Li_3(-e^xi)."""
    y = np.linspace(0.0, 40.0 + max(0.0, xi), 2000)
    f = 1.0 / (np.exp(np.clip(y - xi, -500.0, 500.0)) + 1.0)
    return float(np.trapezoid(y * y * f, y) / (1.5 * ZETA3))

_XI_TAB = np.linspace(-8.0, 8.0, 401)
_R_INIT_SPL = CubicSpline(_XI_TAB, np.array([_r_init_exact(x) for x in _XI_TAB]))

def r_init_from_xi(xi):
    if -8.0 <= xi <= 8.0:
        return float(_R_INIT_SPL(xi))
    return _r_init_exact(xi)

def D0_from_xi(xi):
    """Exact dimensionless asymmetry D0 = (n_+ - n_-)/(2 n_std) = (pi^2 / (9 zeta3)) (xi + xi^3/pi^2)."""
    return (np.pi**2 / (9.0 * ZETA3)) * (xi + xi**3 / np.pi**2)

def L_from_xi(xi):
    """Normalized lepton number per flavor L_a = (n_a - nb_a) / (2 n_gamma_std_norm) = (xi + xi^3/pi^2)/6."""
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
    """Born weak n <-> p conversion rates (MeV) via Gauss-Laguerre/Legendre quadrature."""
    u, w = _GL_U, _GL_W
    fac_u = np.exp(u)
    q = DELTA_M_NP

    # 1) n + nu_e -> p + e^-
    E_nu = u * T_cm
    E_e = E_nu + q
    k_e = np.sqrt(np.maximum(E_e**2 - M_E**2, 0.0))
    f_e = 1.0 / (np.exp(np.minimum(E_e / T_g, 500.0)) + 1.0)
    lam_1 = A_BORN * T_cm * np.sum(w * fac_u * E_nu**2 * k_e * E_e * f_nue_fn(u) * (1.0 - f_e))

    # 2) n + e^+ -> p + bar_nu_e
    E_e2 = M_E + u * T_g
    k_e2 = np.sqrt(np.maximum(E_e2**2 - M_E**2, 0.0))
    E_nu2 = E_e2 + q
    f_ep = 1.0 / (np.exp(np.minimum(E_e2 / T_g, 500.0)) + 1.0)
    lam_2 = A_BORN * T_g * np.sum(w * fac_u * E_nu2**2 * E_e2 * k_e2 * f_ep * (1.0 - f_anue_fn(E_nu2 / T_cm)))

    # 3) n <-> p + e^- + bar_nu_e
    pmax = math.sqrt(q**2 - M_E**2)
    k_e3 = 0.5 * pmax * (_LEG_T + 1.0)
    wk3 = 0.5 * pmax * _LEG_W
    E_e3 = np.sqrt(k_e3**2 + M_E**2)
    E_nu3 = q - E_e3
    f_e3 = 1.0 / (np.exp(np.minimum(E_e3 / T_g, 500.0)) + 1.0)
    f_anu3 = f_anue_fn(E_nu3 / T_cm)
    lam_3 = A_BORN * np.sum(wk3 * E_nu3**2 * k_e3**2 * (1.0 - f_anu3) * (1.0 - f_e3))
    lam_6 = A_BORN * np.sum(wk3 * E_nu3**2 * k_e3**2 * f_e3 * f_anu3)

    # 4) p + e^- -> n + nu_e
    E_e4 = q + u * T_g
    k_e4 = np.sqrt(np.maximum(E_e4**2 - M_E**2, 0.0))
    E_nu4 = E_e4 - q
    f_e4 = 1.0 / (np.exp(np.minimum(E_e4 / T_g, 500.0)) + 1.0)
    lam_4 = A_BORN * T_g * np.sum(w * fac_u * E_nu4**2 * E_e4 * k_e4 * f_e4 * (1.0 - f_nue_fn(E_nu4 / T_cm)))

    # 5) p + bar_nu_e -> n + e^+
    E_nu5 = (q + M_E) + u * T_cm
    E_e5 = E_nu5 - q
    k_e5 = np.sqrt(np.maximum(E_e5**2 - M_E**2, 0.0))
    f_ep5 = 1.0 / (np.exp(np.minimum(E_e5 / T_g, 500.0)) + 1.0)
    lam_5 = A_BORN * T_cm * np.sum(w * fac_u * E_nu5**2 * k_e5 * E_e5 * f_anue_fn(E_nu5 / T_cm) * (1.0 - f_ep5))

    return float(lam_1 + lam_2 + lam_3), float(lam_4 + lam_5 + lam_6)

def solve_Yp_from_spectra(f_nue_fn, f_anue_fn, dNeff_total, T_nuc=T_NUC_CAL):
    """Integrate dX_n/d(ln(1/T_cm)) from T_cm = 5 MeV to T_g = T_nuc."""
    T_cm_end = T_nuc / ((11.0 / 4.0) ** (1.0 / 3.0))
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
    sol = solve_ivp(rhs, [0.0, u_end], [Xn0], method='Radau', rtol=1e-7, atol=1e-9)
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
                        T_ini=40.0, T_fin=1.0, Ny=25, ymax=14.0, rtol=1e-5, atol=1e-7):
    """
    Momentum-resolved 3+1 active-sterile Boltzmann solver with dynamical active
    distributions f_a(y), fb_a(y), sterile distributions f_s(y), fb_s(y),
    exact lepton-number evolution L_a(T), and full oscillation-averaged denominator
    V_z^2 + D^2 + V_x^2 (providing a strict lower bound on collisional production).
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
    norm_n = np.sum(wy2 * f0)
    norm_e = np.sum(wy3 * f0)

    # State: 3 active f_a, 3 active fb_a, f_s, fb_s (8 * Ny) + 3 exact L_a
    y0 = np.zeros(8 * Ny + 3)
    for a in range(3):
        xi = xi_ini[a]
        y0[a*Ny:(a+1)*Ny] = 1.0 / (np.exp(np.clip(y - xi, -500.0, 500.0)) + 1.0)
        y0[(3+a)*Ny:(4+a)*Ny] = 1.0 / (np.exp(np.clip(y + xi, -500.0, 500.0)) + 1.0)
        y0[8*Ny + a] = L_from_xi(xi)

    C_e_epm = np.array([0.68, 0.33, 0.33])
    C_nu_part = np.array([0.59, 0.59, 0.59])
    u_end = math.log(T_ini / T_fin)

    def rhs(u, st):
        T_cm = T_ini * math.exp(-u)
        zg = fast_zg(T_cm)
        T_g = zg * T_cm
        re, _, _ = fast_epm(T_g)
        eps_e = re * T_g**4
        eps_em = (np.pi**2 / 15.0 + re) * T_g**4
        e_fac = min(1.0, re / (7.0 * np.pi**2 / 60.0))

        f_a = [st[a*Ny:(a+1)*Ny] for a in range(3)]
        fb_a = [st[(3+a)*Ny:(4+a)*Ny] for a in range(3)]
        f_s = st[6*Ny:7*Ny]
        fb_s = st[7*Ny:8*Ny]
        L_vec = st[8*Ny:8*Ny+3]

        # Active & sterile energy densities
        sum_e_nu = sum(np.dot(wy3, f_a[a] + fb_a[a]) for a in range(3)) + np.dot(wy3, f_s + fb_s)
        eps_nu_tot = (7.0 * np.pi**2 / 120.0) * (sum_e_nu / (2.0 * norm_e)) * T_cm**4
        H = math.sqrt((eps_em + eps_nu_tot) / (3.0 * M_P_RED**2))
        invH = 1.0 / H

        # Lepton potentials: dn_a = L_a * T_cm^3 (since n_a - nb_a = T^3/(2pi^2) int y^2 (f-fb) = (T^3/6)(xi+xi^3/pi^2) = T^3 L_a)
        # Wait: check! int_0^inf y^2 (f(y-xi) - f(y+xi)) dy / (2 pi^2) = (pi^2 xi/3 + xi^3/3)/(2 pi^2) = (xi + xi^3/pi^2)/6 = L_a!
        dn_vec = L_vec * (T_cm**3)
        dn_sum = float(np.sum(dn_vec))

        Delta = dm41 / (2.0 * y * T_cm)
        out = np.zeros_like(st)
        dfs = np.zeros(Ny)
        dfbs = np.zeros(Ny)
        dL = np.zeros(3)

        for a in range(3):
            if Usq[a] == 0.0:
                continue
            rho_nua = (7.0 * np.pi**2 / 120.0) * (np.dot(wy3, f_a[a] + fb_a[a]) / (2.0 * norm_e)) * T_cm**4
            if a == 0:
                V_th = -(8.0 * np.sqrt(2.0) * GF * y * T_cm / 3.0) * (eps_e / M_W**2 + rho_nua / M_Z**2)
            else:
                V_th = -(8.0 * np.sqrt(2.0) * GF * y * T_cm / 3.0) * (rho_nua / M_Z**2)
            V_L = np.sqrt(2.0) * GF * (dn_vec[a] + dn_sum)

            Gam = (C_e_epm[a] * e_fac * (zg**4) + C_nu_part[a]) * (GF**2) * y * (T_cm**5)
            D = 0.5 * Gam
            Vx2 = (Delta**2) * sin2_2th[a]
            Vz_nu = -Delta * cos2th[a] + V_th + V_L
            Vz_anu = -Delta * cos2th[a] + V_th - V_L

            G_nu = 0.5 * D * Vx2 / (Vz_nu**2 + D**2 + Vx2)
            G_anu = 0.5 * D * Vx2 / (Vz_anu**2 + D**2 + Vx2)

            r_nu = G_nu * (f_a[a] - f_s)
            r_anu = G_anu * (fb_a[a] - fb_s)

            # Active repopulation toward thermal FD with live xi_a
            xi_a = xi_from_L(L_vec[a])
            feq_nu = 1.0 / (np.exp(np.clip(y - xi_a, -500.0, 500.0)) + 1.0)
            feq_anu = 1.0 / (np.exp(np.clip(y + xi_a, -500.0, 500.0)) + 1.0)
            # Active scattering repopulation rate (e+- annihilation weighted by e_fac)
            Gam_rep = Gam * e_fac
            rep_nu = Gam_rep * (feq_nu - f_a[a])
            rep_anu = Gam_rep * (feq_anu - fb_a[a])

            out[a*Ny:(a+1)*Ny] = (-r_nu + rep_nu) * invH
            out[(3+a)*Ny:(4+a)*Ny] = (-r_anu + rep_anu) * invH
            dfs += r_nu
            dfbs += r_anu
            dL[a] = -np.dot(wy2, r_nu - r_anu) / (2.0 * np.pi**2)

        out[6*Ny:7*Ny] = dfs * invH
        out[7*Ny:8*Ny] = dfbs * invH
        out[8*Ny:8*Ny+3] = dL * invH
        return out

    sol = solve_ivp(rhs, [0.0, u_end], y0, method='BDF', rtol=rtol, atol=atol)
    if not sol.success:
        sol = solve_ivp(rhs, [0.0, u_end], y0, method='Radau', rtol=rtol, atol=atol)
    st = sol.y[:, -1]
    f_a = [st[a*Ny:(a+1)*Ny] for a in range(3)]
    fb_a = [st[(3+a)*Ny:(4+a)*Ny] for a in range(3)]
    f_s = st[6*Ny:7*Ny]
    fb_s = st[7*Ny:8*Ny]
    L_vec = st[8*Ny:8*Ny+3]

    dNeff_s = float(np.dot(wy3, f_s + fb_s) / (2.0 * norm_e))
    sum_e = sum(np.dot(wy3, f_a[a] + fb_a[a]) for a in range(3)) + np.dot(wy3, f_s + fb_s)
    dNeff_tot = float(sum_e / (2.0 * norm_e) - 3.0)
    Rn_s = float(np.dot(wy2, f_s + fb_s) / (2.0 * norm_n))
    m4 = math.sqrt(abs(dm41_eV2))
    xi_fin = np.array([xi_from_L(L_vec[a]) for a in range(3)])

    # Born Y_p using actual distorted nu_e / bar_nu_e spectra (ratio-to-FD interpolation eliminates convexity bias)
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

    return dict(dNeff_s=dNeff_s, dNeff_tot=dNeff_tot, Rn_s=Rn_s, m_eff_s=m4*Rn_s,
                xi_vec=xi_fin, Yp=Yp_born, ok=sol.success)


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
                      ordering='NH', T_ini=30.0, T_ave=1.0, Ny=20, ymax=14.0,
                      include_sterile=True, rtol=1e-4, atol=1e-5):
    """
    Two-way coupled 3x3 active-active COFLASY QKE (Domcke et al. 2502.14960/2510.02438,
    adiabatic V_s^active = 0) + Ny-mode momentum-resolved active-sterile Boltzmann solver
    with exact particle, lepton-number, and energy backreaction.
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
    norm_n = np.sum(wy2 * f0)
    norm_e = np.sum(wy3 * f0)

    xi_e, xi_mu, xi_tau = xi_ini
    r0 = np.diag([r_init_from_xi(xi_e), r_init_from_xi(xi_mu), r_init_from_xi(xi_tau)]).astype(np.complex128)
    rb0 = np.diag([r_init_from_xi(-xi_e), r_init_from_xi(-xi_mu), r_init_from_xi(-xi_tau)]).astype(np.complex128)

    y0 = np.zeros(20 + 2 * Ny)
    y0[0:9] = _pack_h3(r0)
    y0[9:18] = _pack_h3(rb0)
    y0[18] = 1.0  # z_nu
    y0[19] = 1.0  # z_g

    u_span = [0.0, math.log(T_ini / T_ave)]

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

        e_fac = min(1.0, rho_e_dim / (7.0 * np.pi**2 / 60.0))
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

    sol = solve_ivp(rhs, u_span, y0, method='Radau', rtol=rtol, atol=atol)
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

    # Bright-state static conservation-law floor (for v_B = c_a^2 v_e + s_a^2 v_mu)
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
# MODULE 4: EXACT SIGL-RAFFELT COHERENT COLLISIONLESS MSW QKE (1+1 & 2+1)
# =============================================================================
def run_1p1_bright_msw(dm2, UB4_sq, xi0, L_oth_factor=2.0, Lambda=150.0, Ny=15,
                       tau_span=(0.3, 2.5), rtol=1e-7, atol=1e-9):
    """
    Exact 1+1 bright-state (B, s) collisionless MSW QKE in Sigl-Raffelt convention.
    By U(3)-covariance of V_L^act, mathematically identical to full 3+1 for uniform xi_0
    in the collisionless rank-one (H_vac^act = 0) limit with U_B4^2 = |U_e4|^2 + |U_mu4|^2 + |U_tau4|^2
    and L_oth_factor = 2.0. Uses DOP853 for tight Bloch-vector unitarity preservation.
    """
    sin2_2th = 4.0 * UB4_sq * (1.0 - UB4_sq)
    c2 = 1.0 - 2.0 * UB4_sq
    s2 = math.sqrt(max(sin2_2th, 0.0))

    t_g, w_g = np.polynomial.legendre.leggauss(Ny)
    y = 0.5 * (12.0 - 0.3) * t_g + 0.5 * (12.0 + 0.3)
    wy = 0.5 * (12.0 - 0.3) * w_g
    f0 = 1.0 / (np.exp(y) + 1.0)
    w_n = wy * y**2
    norm_n = np.sum(w_n * f0)

    fp = 1.0 / (np.exp(np.clip(y - xi0, -500.0, 500.0)) + 1.0)
    fm = 1.0 / (np.exp(np.clip(y + xi0, -500.0, 500.0)) + 1.0)
    D0 = float(np.sum(w_n * (fp - fm)) / (2.0 * norm_n))
    v_scale = (2.0 + L_oth_factor) * max(abs(D0), 1e-8)

    y0 = np.zeros(6 * Ny)
    y0[2*Ny:3*Ny] = 1.0
    y0[5*Ny:6*Ny] = 1.0

    w_fp = w_n * fp / (4.0 * norm_n)
    w_fm = w_n * fm / (4.0 * norm_n)
    Delta_base = 3.1514 / y

    def rhs(tau, st):
        Px = st[0:Ny]; Py = st[Ny:2*Ny]; Pz = st[2*Ny:3*Ny]
        Pbx = st[3*Ny:4*Ny]; Pby = st[4*Ny:5*Ny]; Pbz = st[5*Ny:6*Ny]
        d_BB = np.dot(w_fp, 1.0 + Pz) - np.dot(w_fm, 1.0 + Pbz)
        v_B = ((2.0 * d_BB + L_oth_factor * D0) / v_scale) * (tau ** (-3))
        Delta = Delta_base * tau
        fac = Lambda * tau
        Bx = fac * Delta * s2
        Bz = fac * (-Delta * c2 + v_B)
        Bbx = -fac * Delta * s2
        Bbz = fac * (Delta * c2 + v_B)

        out = np.empty_like(st)
        out[0:Ny]      = -Bz * Py
        out[Ny:2*Ny]   = Bz * Px - Bx * Pz
        out[2*Ny:3*Ny] = Bx * Py
        out[3*Ny:4*Ny] = -Bbz * Pby
        out[4*Ny:5*Ny] = Bbz * Pbx - Bbx * Pbz
        out[5*Ny:6*Ny] = Bbx * Pby
        return out

    sol = solve_ivp(rhs, tau_span, y0, method='DOP853', rtol=rtol, atol=atol)
    st = sol.y[:, -1]
    Px, Py, Pz = st[0:Ny], st[Ny:2*Ny], st[2*Ny:3*Ny]
    Pbx, Pby, Pbz = st[3*Ny:4*Ny], st[4*Ny:5*Ny], st[5*Ny:6*Ny]
    u_err = float(max(np.max(np.abs(Px**2 + Py**2 + Pz**2 - 1.0)),
                      np.max(np.abs(Pbx**2 + Pby**2 + Pbz**2 - 1.0))))
    Rn4 = float(np.dot(w_fp, 1.0 - c2 * Pz + s2 * Px) + np.dot(w_fm, 1.0 - c2 * Pbz + s2 * Pbx))
    m4 = math.sqrt(dm2)
    return dict(Rn4=Rn4, meff4=m4*Rn4, floor=(1.0 + 0.5*L_oth_factor)*abs(D0), D0=D0, u_err=u_err)

def run_2p1_msw(dm2, Ue4_sq, Umu4_sq, xi_vec=None, d_vec_in=None,
                fs_init=None, fbs_init=None, y_in=None,
                Lambda=150.0, Ny=15, tau_span=(0.3, 3.0), rtol=1e-5, atol=1e-7):
    """
    Full 2-active + 1-sterile (e, mu, s) coherent collisionless MSW QKE in Sigl-Raffelt
    convention: i dR/dt = [+H_vac + V_L, R], i dRb/dt = [-H_vac + V_L, Rb].
    """
    u4 = np.array([math.sqrt(Ue4_sq), math.sqrt(Umu4_sq), math.sqrt(max(1.0 - Ue4_sq - Umu4_sq, 0.0))])
    P4_mat = np.outer(u4, u4)
    P_act3 = np.diag([1.0, 1.0, 0.0])

    t_g, w_g = np.polynomial.legendre.leggauss(Ny)
    y = 0.5 * (12.0 - 0.3) * t_g + 0.5 * (12.0 + 0.3)
    wy = 0.5 * (12.0 - 0.3) * w_g
    f0 = 1.0 / (np.exp(y) + 1.0)
    w_n = wy * y**2
    norm_n = np.sum(w_n * f0)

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
    v_scale = max(abs(v0_e), abs(v0_m), 1e-6)
    D_tau = D0_vec[2]

    def pack(R, Rb):
        out = np.empty(18 * Ny)
        for k, M in enumerate((R, Rb)):
            off = 9 * Ny * k
            out[off:off+Ny] = M[:, 0, 0].real
            out[off+Ny:off+2*Ny] = M[:, 1, 1].real
            out[off+2*Ny:off+3*Ny] = M[:, 2, 2].real
            out[off+3*Ny:off+4*Ny] = M[:, 0, 1].real
            out[off+4*Ny:off+5*Ny] = M[:, 0, 1].imag
            out[off+5*Ny:off+6*Ny] = M[:, 0, 2].real
            out[off+6*Ny:off+7*Ny] = M[:, 0, 2].imag
            out[off+7*Ny:off+8*Ny] = M[:, 1, 2].real
            out[off+8*Ny:off+9*Ny] = M[:, 1, 2].imag
        return out

    def unpack(v):
        R = np.zeros((Ny, 3, 3), dtype=np.complex128)
        Rb = np.zeros((Ny, 3, 3), dtype=np.complex128)
        for k, M in enumerate((R, Rb)):
            off = 9 * Ny * k
            M[:, 0, 0] = v[off:off+Ny]
            M[:, 1, 1] = v[off+Ny:off+2*Ny]
            M[:, 2, 2] = v[off+2*Ny:off+3*Ny]
            c01 = v[off+3*Ny:off+4*Ny] + 1j * v[off+4*Ny:off+5*Ny]
            c02 = v[off+5*Ny:off+6*Ny] + 1j * v[off+6*Ny:off+7*Ny]
            c12 = v[off+7*Ny:off+8*Ny] + 1j * v[off+8*Ny:off+9*Ny]
            M[:, 0, 1] = c01; M[:, 1, 0] = c01.conj()
            M[:, 0, 2] = c02; M[:, 2, 0] = c02.conj()
            M[:, 1, 2] = c12; M[:, 2, 1] = c12.conj()
        return R, Rb

    R0 = np.zeros((Ny, 3, 3), dtype=np.complex128)
    Rb0 = np.zeros((Ny, 3, 3), dtype=np.complex128)
    R0[:, 0, 0] = fp[0]; R0[:, 1, 1] = fp[1]
    Rb0[:, 0, 0] = fm[0]; Rb0[:, 1, 1] = fm[1]
    if fs_init is not None and fbs_init is not None and y_in is not None:
        R0[:, 2, 2] = np.clip(np.interp(y, y_in, fs_init, left=fs_init[0], right=0.0), 0.0, 1.0)
        Rb0[:, 2, 2] = np.clip(np.interp(y, y_in, fbs_init, left=fbs_init[0], right=0.0), 0.0, 1.0)
    y0 = pack(R0, Rb0)
    tr0 = float(np.sum(w_n * (np.trace(R0, axis1=1, axis2=2).real + np.trace(Rb0, axis1=1, axis2=2).real)))

    def rhs(tau, v):
        R, Rb = unpack(v)
        dM = np.tensordot(w_n, R - Rb, axes=([0], [0])) / (2.0 * norm_n)
        dM_act = P_act3 @ dM @ P_act3
        tr_dM = dM_act[0, 0].real + dM_act[1, 1].real + D_tau
        VL_mat = ((dM_act + tr_dM * P_act3) / v_scale) * (tau ** (-3))
        Delta = (3.1514 / y) * tau
        H_vac = Delta[:, None, None] * P4_mat[None, :, :]
        H_nu = H_vac + VL_mat[None, :, :]
        H_anu = -H_vac + VL_mat[None, :, :]
        fac = Lambda * tau
        return pack((-1j * fac) * (H_nu @ R - R @ H_nu),
                    (-1j * fac) * (H_anu @ Rb - Rb @ H_anu))

    sol = solve_ivp(rhs, tau_span, y0, method='DOP853', rtol=rtol, atol=atol)
    Rf, Rbf = unpack(sol.y[:, -1])
    trf = float(np.sum(w_n * (np.trace(Rf, axis1=1, axis2=2).real + np.trace(Rbf, axis1=1, axis2=2).real)))
    tr_err = abs(trf - tr0) / tr0
    f4 = np.einsum('ij,nji->n', P4_mat, Rf).real
    fb4 = np.einsum('ij,nji->n', P4_mat, Rbf).real
    Rn4 = float(np.sum(w_n * (f4 + fb4)) / (2.0 * norm_n))
    m4 = math.sqrt(dm2)
    return dict(Rn4=Rn4, meff4=m4*Rn4, tr_err=tr_err)


# =============================================================================
# PARALLEL WORKER WRAPPERS (FORK-FRIENDLY TOP-LEVEL CALLABLES)
# =============================================================================
def _w_boltz(args):
    dm2, ue, um, ut, xis, Ny = args
    return solve_boltzmann_3p1(dm2, ue, um, ut, xis, T_ini=40.0, T_fin=1.0, Ny=Ny)

def _w_1p1(args):
    dm2, UB4, xi0, L_oth, Lam, Ny, tau_span, rtol, atol = args
    return run_1p1_bright_msw(dm2, UB4, xi0, L_oth_factor=L_oth, Lambda=Lam, Ny=Ny,
                              tau_span=tau_span, rtol=rtol, atol=atol)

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
    dm2, ue, um, A, Ny_cof = args
    xis = (xi_from_tilde(A), xi_from_tilde(-0.5 * A), xi_from_tilde(-0.5 * A))
    res = solve_coupled_3p1(xis, dm41_eV2=dm2, Ue4_sq=ue, Umu4_sq=um, ordering='NH',
                            T_ini=30.0, T_ave=1.0, Ny=Ny_cof, rtol=1e-4, atol=1e-5)
    r_msw = run_2p1_msw(dm2, ue, um, d_vec_in=res['d_vec'],
                        fs_init=res['f_s'], fbs_init=res['fb_s'], y_in=res['y'],
                        Lambda=150.0, Ny=15, tau_span=(0.3, 2.5), rtol=1e-4, atol=1e-6)
    return res, r_msw


# =============================================================================
# EXECUTION & VERIFICATION SECTIONS
# =============================================================================
def main():
    n_workers = min(8, os.cpu_count() or 1)
    try:
        mp_ctx = mp.get_context("fork")
    except ValueError:
        mp_ctx = None

    print("=" * 84)
    print(f"PC-001794 VERIFICATION SUITE: PRIMORDIAL LEPTON ASYMMETRIES FOR eV 3+1 STERILES")
    print(f"(parallel workers = {n_workers}, single-threaded BLAS per worker)")
    print("=" * 84)

    with ProcessPoolExecutor(max_workers=n_workers, mp_context=mp_ctx) as pool:
        # ---------------------------------------------------------------------
        # SECTION 1: VALIDATION SUITE
        # ---------------------------------------------------------------------
        print("\n[SECTION 1] SOLVER VALIDATION & CONVERGENCE SUITE", flush=True)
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
        print(f"  1b. Pure-active BBN 95% CL uniform xi_0 bounds:")
        print(f"      LBT 2026 (0.2458+-0.0013) at dNeff=0.000: [{xi_lbt0[0]:+.4f}, {xi_lbt0[1]:+.4f}]")
        print(f"      LBT 2026 (0.2458+-0.0013) at dNeff=0.107: [{xi_lbt1[0]:+.4f}, {xi_lbt1[1]:+.4f}]")
        print(f"      PDG 2024 (0.245 +-0.003 ) at dNeff=0.000: [{xi_pdg0[0]:+.4f}, {xi_pdg0[1]:+.4f}]")
        assert xi_lbt0[1] < 0.017 and xi_lbt1[1] < 0.023

        # 1c: Pure 3nu COFLASY validation (parallelized)
        cof3_jobs = [
            ((0.0, 0.0, 0.0),     1.2, 0.0, 0.0, 'NH', 25.0, 1.5, 10, False),
            ((-0.5, 0.75, 0.25),  1.2, 0.0, 0.0, 'NH', 25.0, 1.5, 10, False),
            ((-1.0, 1.0, 0.0),    1.2, 0.0, 0.0, 'NH', 25.0, 1.5, 10, False),
        ]
        sm3, bmk3, fc3 = list(pool.map(_w_coflasy, cof3_jobs))
        print(f"  1c. Pure 3nu COFLASY QKE validation:")
        print(f"      SM baseline: N_eff = {sm3['N_eff_tot']:.5f}")
        print(f"      (-0.5, +0.75, +0.25) NH: xi_e^fin = {bmk3['xi_e_eff']:+.4f}, dNeff = {bmk3['N_eff_tot']-sm3['N_eff_tot']:+.4f} (Domcke 2510.02438 Fig.1: ~+0.21, ~+0.085)")
        print(f"      (-1.0, +1.0,  0.00)  NH: xi_e^fin = {fc3['xi_e_eff']:+.4f}, dNeff = {fc3['N_eff_tot']-sm3['N_eff_tot']:+.4f} (L_err = {fc3['L_err']:.1e})")
        assert 3.00 < sm3['N_eff_tot'] < 3.05
        assert abs(bmk3['xi_e_eff'] - 0.207) < 0.02 and abs((bmk3['N_eff_tot'] - sm3['N_eff_tot']) - 0.085) < 0.015
        assert fc3['L_err'] < 1e-6

        # 1d: 3+1 Boltzmann validation vs Saviano et al. (1302.1200) Table I (parallelized)
        sav_cases = [
            ("xi=0",            (0.0, 0.0, 0.0),    1.00, 0.259),
            ("xi_e=+xi_mu=1e-3",(1e-3, 1e-3, 0.0),  0.77, 0.256),
            ("xi_e=-xi_mu=1e-3",(1e-3, -1e-3, 0.0), 0.98, 0.257),
            ("xi_e=+xi_mu=1e-2",(1e-2, 1e-2, 0.0),  0.22, 0.251),
            ("xi_e=-xi_mu=1e-2",(1e-2, -1e-2, 0.0), 0.52, 0.255),
        ]
        sav_res = list(pool.map(_w_boltz, [(0.89, 0.025, 0.023, 0.0, xis, 25) for _, xis, _, _ in sav_cases]))
        print(f"  1d. 3+1 Momentum-Resolved Boltzmann vs Saviano et al. (1302.1200) Table I (dm2=0.89, Ue4^2=0.025, Umu4^2=0.023):")
        for (lbl, xis, sav_dn, sav_yp), r in zip(sav_cases, sav_res):
            print(f"      {lbl:18s}: dNeff={r['dNeff_tot']:.3f} (Sav13: {sav_dn:.2f}) | Yp={r['Yp']:.4f} (Sav13: {sav_yp:.3f})")
            if abs(xis[0]) <= 1e-3:
                assert abs(r['dNeff_tot'] - sav_dn) < 0.06 and abs(r['Yp'] - sav_yp) < 0.003
            else:
                assert r['dNeff_tot'] < sav_dn

        # 1e: Exact Bright-State Reduction (rtol=1e-7) & Lambda/Ny Convergence on B1 & B2_Saviano (all in parallel!)
        print(f"  1e. Bright-State Reduction (2+1 vs 1+1, H_vac^act=0) & Lambda/Ny Convergence (DOP853):")
        fut_21 = pool.submit(_w_2p1, (1.20, 0.02739, 0.02739, (0.05, 0.05, 0.05), None, None, None, None, 150.0, 15, (0.3, 3.0), 1e-6, 1e-8))
        fut_11 = pool.submit(_w_1p1, (1.20, 2*0.02739, 0.05, 2.0, 150.0, 15, (0.3, 3.0), 1e-7, 1e-9))
        conv_specs = [(150.0, 21), (150.0, 31), (250.0, 21), (250.0, 31)]
        conv_futs = [pool.submit(_w_1p1, (1.20, 2*0.02739, 0.015, 2.0, l, n, (0.25, 3.0), 1e-7, 1e-9)) for l, n in conv_specs]
        b2_conv_specs = [(150.0, 21), (150.0, 31), (250.0, 31), (150.0, 51), (250.0, 51), (400.0, 51)]
        b2_conv_futs = [pool.submit(_w_1p1, (0.89, 0.048, 0.015, 2.0, l, n, (0.25, 3.0), 1e-7, 1e-9)) for l, n in b2_conv_specs]
        r21_chk = fut_21.result()
        r11_chk = fut_11.result()
        diff_red = abs(r21_chk['Rn4'] - r11_chk['Rn4'])
        print(f"      2+1 (e,mu,s) Rn4 = {r21_chk['Rn4']:.8f} (tr_err={r21_chk['tr_err']:.1e})")
        print(f"      1+1 (B, s)   Rn4 = {r11_chk['Rn4']:.8f} (u_err={r11_chk['u_err']:.1e}) | |diff| = {diff_red:.2e}")
        assert diff_red < 1e-5 and r21_chk['tr_err'] < 1e-13 and r11_chk['u_err'] < 1e-4

        conv_res = [f.result() for f in conv_futs]
        conv_vals = [(l, n, r['Rn4'], r['meff4'], r['u_err']) for (l, n), r in zip(conv_specs, conv_res)]
        print("      B1_LSND_sym xi0=0.015 convergence: " +
              ", ".join(f"L{int(l)}/N{n}={rn:.4f}({me:.4f}eV)" for l, n, rn, me, _ in conv_vals) +
              f" | max u_err={max(x[4] for x in conv_vals):.1e}")
        assert conv_vals[3][2] > conv_vals[1][2] and max(x[4] for x in conv_vals) < 1e-3
        assert abs(conv_vals[3][2] - conv_vals[2][2]) / conv_vals[2][2] < 0.15

        b2_res = [f.result() for f in b2_conv_futs]
        b2_vals = [(l, n, r['Rn4'], r['meff4'], r['u_err']) for (l, n), r in zip(b2_conv_specs, b2_res)]
        print("      B2_Saviano  xi0=0.015 convergence: " +
              ", ".join(f"L{int(l)}/N{n}={rn:.4f}({me:.4f}eV)" for l, n, rn, me, _ in b2_vals) +
              f" | max u_err={max(x[4] for x in b2_vals):.1e}")
        # Verify monotonic growth with Lambda at resolved Ny=51 and crossing above even massless-active 0.0756 eV:
        assert b2_vals[3][3] < b2_vals[4][3] < b2_vals[5][3]
        assert b2_vals[2][3] > MEFF_CHENG_MAX_DESI and b2_vals[5][3] > MEFF_CHENG_MAX_DESI
        assert min(x[3] for x in b2_vals) > MEFF_CHENG_NO_FIX and max(x[4] for x in b2_vals) < 2e-3

        # ---------------------------------------------------------------------
        # SECTION 2: ANALYTIC THEOREMS, ADIABATICITY & dm41^2 < 0 CLOSURE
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
        print(f"  2a. Two-flavor neutralization identity min(floor / [0.5 max(|ve|,|vm|)]) over 10^4 samples = {min_ratio:.6f} (>= 1.0)")
        assert min_ratio >= 1.0 - 1e-12

        sum_m_inv_min = 3.0 * math.sqrt(0.10)
        print(f"  2b. Inverted sterile ordering (dm41^2 <= -0.10 eV^2): sum m_active >= {sum_m_inv_min:.4f} eV "
              f"({sum_m_inv_min/SUM_MNU_DESI_LCDM:.1f}x DESI LCDM, {sum_m_inv_min/SUM_MNU_DESI_W0WA:.1f}x DESI w0waCDM)")
        assert sum_m_inv_min > 5.0 * SUM_MNU_DESI_W0WA

        # ---------------------------------------------------------------------
        # SECTION 3: REGIME I — UNIFORM PRIMORDIAL LEPTON ASYMMETRIES (PARALLEL)
        # ---------------------------------------------------------------------
        print(f"\n[SECTION 3] REGIME I: UNIFORM PRIMORDIAL LEPTON ASYMMETRIES (t={time.time()-T_START_GLOBAL:.1f}s)", flush=True)
        xi_boltz_grid = [0.0, 0.003, 0.005, 0.015, -0.010, -0.025]
        xi_msw_grid = [0.005, 0.010, 0.015, 0.030, 0.050, 0.100]

        boltz_keys, boltz_jobs = [], []
        for name, dm2, ue, um, _ in BENCHMARKS:
            for xi0 in xi_boltz_grid:
                boltz_keys.append((name, xi0))
                boltz_jobs.append((dm2, ue, um, 0.0, (xi0, xi0, xi0), 21))

        msw_keys, msw_jobs = [], []
        seen_u = set()
        for name, dm2, ue, um, _ in BENCHMARKS:
            U4_sq = ue + um
            ku = round(U4_sq, 6)
            if ku not in seen_u:
                seen_u.add(ku)
                xis_u = ([0.003] if dm2 < 0.5 else []) + xi_msw_grid
                for xi0 in xis_u:
                    msw_keys.append((ku, xi0))
                    msw_jobs.append((1.0, U4_sq, xi0, 2.0, 150.0, 21, (0.28, 2.5), 1e-7, 1e-9))

        boltz_out = dict(zip(boltz_keys, pool.map(_w_boltz, boltz_jobs)))
        msw_out = dict(zip(msw_keys, pool.map(_w_1p1, msw_jobs)))
        max_uerr_r1 = max(r['u_err'] for r in msw_out.values())
        print(f"  (All {len(msw_out)} Bright MSW DOP853 runs: max unitarity err | |P|^2 - 1 | = {max_uerr_r1:.2e})", flush=True)
        assert max_uerr_r1 < 1e-3

        for name, dm2, ue, um, desc in BENCHMARKS:
            m4 = math.sqrt(dm2)
            U4_sq = ue + um
            ku = round(U4_sq, 6)
            b_res = {xi0: boltz_out[(name, xi0)] for xi0 in xi_boltz_grid}
            xis_u = ([0.003] if dm2 < 0.5 else []) + xi_msw_grid
            m_res = {xi0: m4 * msw_out[(ku, xi0)]['Rn4'] for xi0 in xis_u}

            min_meff_all_xi = b_res[0.0]['m_eff_s']
            min_xi_at = 0.0
            for xi0, mv in sorted(m_res.items()):
                coll_m = b_res[xi0]['m_eff_s'] if xi0 in b_res else 0.0
                eff_m = max(coll_m, mv)
                if eff_m < min_meff_all_xi:
                    min_meff_all_xi = eff_m
                    min_xi_at = xi0
            if dm2 >= 0.5 and b_res[0.003]['m_eff_s'] < min_meff_all_xi:
                min_meff_all_xi = b_res[0.003]['m_eff_s']
                min_xi_at = 0.003
            floor_hi = 2.0 * D0_from_xi(0.10) * m4
            min_meff_with_floor = min(min_meff_all_xi, floor_hi)

            print(f"  {name:14s} (m4={m4:.3f} eV, U4^2={U4_sq:.4f}):")
            print(f"    Collisional (T=1MeV): xi=0: dN={b_res[0.0]['dNeff_tot']:.3f}/m={b_res[0.0]['m_eff_s']:.3f}/Yp={b_res[0.0]['Yp']:.4f} | "
                  f"xi=0.005: dN={b_res[0.005]['dNeff_tot']:.3f}/m={b_res[0.005]['m_eff_s']:.3f}/Yp={b_res[0.005]['Yp']:.4f} | "
                  f"xi=0.015: m={b_res[0.015]['m_eff_s']:.3f}/Yp={b_res[0.015]['Yp']:.4f} | "
                  f"xi=-0.010: Yp={b_res[-0.010]['Yp']:.4f}, xi=-0.025: Yp={b_res[-0.025]['Yp']:.4f}")
            msw_str = "  ".join(f"x={x:.3f}:{m_res[x]:.3f}" for x in sorted(m_res))
            print(f"    Bright MSW (Lam=150,Ny=21): {msw_str} eV | analytic floor(0.10)={floor_hi:.3f} eV")
            print(f"    ==> Min simulated m_sterile^eff = {min_meff_all_xi:.4f} eV (at xi_0={min_xi_at:.3f}); "
                  f"with |xi_0|>=0.10 linear floor: >= {min_meff_with_floor:.4f} eV", flush=True)
            assert min_meff_with_floor > MEFF_CHENG_NO_FIX
            assert max(b_res[-0.010]['Yp'], b_res[-0.025]['Yp']) > lbt_hi

        # ---------------------------------------------------------------------
        # SECTION 4: REGIME II — LARGE FLAVOR-CANCELING ASYMMETRIES (PARALLEL)
        # ---------------------------------------------------------------------
        print(f"\n[SECTION 4] REGIME II: LARGE FLAVOR-CANCELING ASYMMETRIES (t={time.time()-T_START_GLOBAL:.1f}s)", flush=True)
        # 4a: Full 40-point Domcke circle at LSND B1 (NH & IH: 4 angles x 4 amps + 2 CP angles x 2 amps)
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

        print("  4a. LSND best fit B1 (dm2=1.20, Ue4^2=Umu4^2=0.02739), 40-point Domcke circle scan (NH & IH):")
        print(f"      {'Ord':>3s} {'phi':>4s} {'A':>4s} | {'dNeff':>7s} {'meff_s':>7s} {'meff_B':>7s} {'xi_e':>7s} {'Yp':>7s} | {'L_err':>7s}")
        b1_fc_min = {'NH': 1e9, 'IH': 1e9}
        b1_fc_dneff_min = {'NH': 1e9, 'IH': 1e9}
        for (ord_, phi_deg, A), res in zip(fc_keys, fc_out):
            dNeff = res['N_eff_tot'] - sm3['N_eff_tot']
            yp = Yp_domcke_fit(res['xi_e_eff'], dNeff, res['delta_T'])
            assert res['L_err'] < 3e-5 and res['ok']
            b1_fc_min[ord_] = min(b1_fc_min[ord_], res['m_eff_bright'])
            b1_fc_dneff_min[ord_] = min(b1_fc_dneff_min[ord_], dNeff)
            if (phi_deg in (0, 90, 139, 150) and A in (0.5, 1.0, 1.8)) or (phi_deg in (270, 330) and A == 1.0):
                print(f"      {ord_:>3s} {phi_deg:4d} {A:4.1f} | {dNeff:+7.4f} {res['m_eff_s']:7.4f} {res['m_eff_bright']:7.4f} {res['xi_e_eff']:+7.4f} {yp:7.4f} | {res['L_err']:7.1e}")
        print(f"      ==> B1 (L_tot=0) global minima: NH meff_B >= {b1_fc_min['NH']:.4f} eV (dNeff >= {b1_fc_dneff_min['NH']:+.4f}); "
              f"IH meff_B >= {b1_fc_min['IH']:.4f} eV (dNeff >= {b1_fc_dneff_min['IH']:+.4f})", flush=True)
        assert b1_fc_min['NH'] > MEFF_CHENG_MAX_DESI and b1_fc_min['IH'] > MEFF_CHENG_SPA_ONLY
        assert b1_fc_dneff_min['IH'] > DNEFF_GH26_95

        # 4b: Asymmetric mixing split check at LSND B1 (parallel)
        asym_keys, asym_jobs = [], []
        for lbl, ue, um in [("muDom (0.0075,0.10)", 0.0075, 0.10), ("eDom (0.10,0.0075)", 0.10, 0.0075)]:
            for phi_deg in [0, 139, 150]:
                phi = math.radians(phi_deg)
                tx_e = math.cos(phi); tx_m = -0.5*math.cos(phi) + 0.5*math.sqrt(3.0)*math.sin(phi)
                xis = (xi_from_tilde(tx_e), xi_from_tilde(tx_m), xi_from_tilde(-tx_e - tx_m))
                asym_keys.append((lbl, phi_deg))
                asym_jobs.append((xis, 1.2, ue, um, 'NH', 30.0, 1.0, 14, True))
        asym_out = list(pool.map(_w_coflasy, asym_jobs))
        print("  4b. LSND B1 asymmetric splits (NH phi=0, 139, 150; A=1.0):")
        for (lbl, phi_deg), res in zip(asym_keys, asym_out):
            dNeff = res['N_eff_tot'] - sm3['N_eff_tot']
            yp = Yp_domcke_fit(res['xi_e_eff'], dNeff, res['delta_T'])
            print(f"      {lbl:20s} phi={phi_deg:3d}: dNeff={dNeff:+.4f}, meff_s={res['m_eff_s']:.4f}, meff_B={res['m_eff_bright']:.4f} eV, xi_e={res['xi_e_eff']:+.4f}, Yp={yp:.4f}")
            assert res['m_eff_bright'] > MEFF_CHENG_MAX_DESI

        # 4c: Low-dm2 benchmarks on Domcke circle + seamless 2+1 coherent MSW on NH phi=0 (parallel)
        low_bms = [
            ("B3_MB_sym",  0.191, 0.1021, 0.1021),
            ("B3_MB_best", 0.191, 0.0210, 0.5000),
            ("B4_Wood26",  0.100, 0.2210, 0.1300),
        ]
        low_circ_keys, low_circ_jobs = [], []
        low_p0_keys, low_p0_jobs = [], []
        for name, dm2, ue, um in low_bms:
            for ord_, phi_deg in [('NH', 139), ('IH', 150)]:
                phi = math.radians(phi_deg)
                tx_e = math.cos(phi); tx_m = -0.5*math.cos(phi) + 0.5*math.sqrt(3.0)*math.sin(phi)
                xis = (xi_from_tilde(tx_e), xi_from_tilde(tx_m), xi_from_tilde(-tx_e - tx_m))
                low_circ_keys.append((name, ord_, phi_deg))
                low_circ_jobs.append((xis, dm2, ue, um, ord_, 30.0, 1.0, 14, True))
            for A in [0.5, 1.0]:
                low_p0_keys.append((name, A))
                low_p0_jobs.append((dm2, ue, um, A, 14))
        low_circ_out = dict(zip(low_circ_keys, pool.map(_w_coflasy, low_circ_jobs)))
        low_p0_out = dict(zip(low_p0_keys, pool.map(_w_lowdm2_phi0, low_p0_jobs)))

        print("  4c. Low-dm2 benchmarks (B3_sym, B3_best, B4_Wood26) on Domcke circle + seamless 2+1 coherent MSW on NH phi=0:")
        for name, dm2, ue, um in low_bms:
            for ord_, phi_deg in [('NH', 139), ('IH', 150)]:
                res = low_circ_out[(name, ord_, phi_deg)]
                dNeff = res['N_eff_tot'] - sm3['N_eff_tot']
                print(f"      {name:11s} {ord_} phi={phi_deg:3d} A=1.0: dNeff={dNeff:+.4f}, meff_s={res['m_eff_s']:.4f}, meff_B={res['m_eff_bright']:.4f} eV, xi_e={res['xi_e_eff']:+.4f}")
                assert dNeff > DNEFF_GH26_95 and res['m_eff_bright'] > MEFF_CHENG_MAX_DESI
            for A in [0.5, 1.0]:
                res, r_msw = low_p0_out[(name, A)]
                dNeff = res['N_eff_tot'] - sm3['N_eff_tot']
                yp = Yp_domcke_fit(res['xi_e_eff'], dNeff, res['delta_T'])
                print(f"      {name:11s} NH phi=  0 A={A:.1f}: coll meff_s={res['m_eff_s']:.4f} eV, Yp={yp:.4f} | "
                      f"seamless 2+1 MSW: Rn4={r_msw['Rn4']:.4f}, meff4={r_msw['meff4']:.4f} eV (tr_err={r_msw['tr_err']:.1e})", flush=True)
                assert r_msw['meff4'] > MEFF_CHENG_MAX_DESI and r_msw['tr_err'] < 1e-13

        # ---------------------------------------------------------------------
        # SECTION 5: REGIME III — NON-ZERO TOTAL L & OBLIQUE TRAJECTORIES (PARALLEL)
        # ---------------------------------------------------------------------
        print(f"\n[SECTION 5] REGIME III: NON-ZERO TOTAL L & OBLIQUE BBN-EVADING TRAJECTORIES (t={time.time()-T_START_GLOBAL:.1f}s)", flush=True)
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

        print("  5a. Coupled 3+1 COFLASY scan on Domcke (2510.02438) non-zero L slices (LSND B1, 32 oblique points):")
        by_slice = {}
        all32_ms = []; all32_yp_pos = []; all32_yp_neg = []; all32_lerr = []
        for (ord_, L_tot, xis), res in zip(r3_keys, r3_out):
            assert res['L_err'] < 3e-5 and res['ok']
            dNeff = res['N_eff_tot'] - sm3['N_eff_tot']
            yp = Yp_domcke_fit(res['xi_e_eff'], dNeff, res['delta_T'])
            all32_ms.append(res['m_eff_s']); all32_lerr.append(res['L_err'])
            if L_tot > 0: all32_yp_pos.append(yp)
            else: all32_yp_neg.append(yp)
            cand = (res['m_eff_bright'], xis, dNeff, res['m_eff_s'], res['m_eff_2flav'], res['xi_e_eff'], yp)
            k = (ord_, L_tot)
            if k not in by_slice or cand[0] < by_slice[k][0]:
                by_slice[k] = cand
        for ord_ in ['NH', 'IH']:
            for L_tot in [0.04, 0.08, -0.04, -0.08]:
                mB, xis, dn, ms, m2, xe, yp = by_slice[(ord_, L_tot)]
                print(f"      {ord_} L={L_tot:+5.2f} min-mB: xi=({xis[0]:+5.2f},{xis[1]:+5.2f},{xis[2]:+5.2f}) | "
                      f"dNeff={dn:+.3f} meff_s={ms:.4f} meff_B={mB:.4f} meff_2f={m2:.4f} eV | xi_e={xe:+.4f} Yp={yp:.4f}")
                assert mB > 0.14
        print(f"      ==> All 32 oblique points: meff_s in [{min(all32_ms):.4f}, {max(all32_ms):.4f}] eV, "
              f"Yp(L>0) <= {max(all32_yp_pos):.4f}, Yp(L<0) >= {min(all32_yp_neg):.4f}, max L_err = {max(all32_lerr):.1e}")
        assert max(all32_yp_pos) < lbt_lo and min(all32_yp_neg) > lbt_hi

        ob_cases = [
            ("Oblique B1 (0,+0.05,+0.05)",  1.20,  0.02739, 0.02739, (0.00, 0.05, 0.05)),
            ("Oblique B1 (0,+0.10,+0.10)",  1.20,  0.02739, 0.02739, (0.00, 0.10, 0.10)),
            ("Zero-vB B1 (+0.05,-0.05,0)",  1.20,  0.02739, 0.02739, (0.05, -0.05, 0.00)),
            ("Oblique B3 (0,+0.10,+0.10)",  0.191, 0.10210, 0.10210, (0.00, 0.10, 0.10)),
            ("Oblique B4 (0,+0.10,+0.10)",  0.100, 0.22100, 0.13000, (0.00, 0.10, 0.10)),
        ]
        ob_out = list(pool.map(_w_2p1, [(dm2, ue, um, xv, None, None, None, None, 150.0, 15, (0.3, 2.5), 1e-5, 1e-7)
                                        for _, dm2, ue, um, xv in ob_cases]))
        print("  5b. Direct 2+1 (e,mu,s) coherent MSW QKE on BBN-evading oblique & zero-vB canceling cases:")
        for (lbl, _, _, _, _), r21 in zip(ob_cases, ob_out):
            print(f"      {lbl:28s}: Rn4 = {r21['Rn4']:.4f}, meff4 = {r21['meff4']:.4f} eV (tr_err={r21['tr_err']:.1e})", flush=True)
            assert r21['meff4'] > 0.12 and r21['tr_err'] < 1e-13

    # -------------------------------------------------------------------------
    # SECTION 6: SUMMARY & FINAL STATUS
    # -------------------------------------------------------------------------
    elapsed = time.time() - T_START_GLOBAL
    print("\n" + "=" * 84)
    print(f"ALL VALIDATIONS, CONVERGENCE CHECKS, AND EXCLUSION ASSERTIONS PASSED! (runtime = {elapsed:.1f} s)")
    print("=" * 84)

if __name__ == '__main__':
    main()
