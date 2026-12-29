#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-001794 (PC-1794) — Revised Submission:
Primordial Neutrino Lepton Asymmetries for eV-Scale 3+1 LSND / MiniBooNE Sterile
Neutrinos Using 2025-2026 Cosmological Bounds (with Full (Ny, Lambda) Convergence,
Fine Two-Sign Uniform-Asymmetry Scan, and Sequential Collisional -> MSW Evolution).

Self-contained Python 3 script using stdlib, numpy, and scipy ONLY (no network).
Reproduces every analytical identity, solver validation, convergence matrix,
fine two-sign scan, sequential handoff test, and sampled-point scan reported in
SOLUTION.md and CHANGES.md.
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
F_FD = 0.995             # Fermi-Dirac collision correction factor (2502.14960 Eq. B.23)
EPS_FD = 0.049           # Pauli-blocking correction factor (2502.14960 Eq. B.24)
TH12 = np.arcsin(np.sqrt(0.307))
TH13 = np.arcsin(np.sqrt(0.0220))
TH23 = np.arcsin(np.sqrt(0.546))
DM21_EV2 = 7.53e-5
DM31_NH_EV2 = +2.528e-3
DM31_IH_EV2 = -2.453e-3

# Published 2025-2026 cosmological bounds (verified directly from downloaded arXiv papers)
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

_S_EM_LOW = 4.0 * np.pi**2 / 45.0
_S_EM_HIGH = (4.0 * np.pi**2 / 45.0) * (11.0 / 4.0)
_ZG_GRID = np.empty_like(_LOG_T_GRID)
for _i in range(len(_LOG_T_GRID) - 1, -1, -1):
    _Tcm = math.exp(_LOG_T_GRID[_i])
    lo, hi = 1.0, (11.0 / 4.0) ** (1.0 / 3.0) + 1e-4
    for _ in range(45):
        mid = 0.5 * (lo + hi)
        _r, _p, _ = fast_epm(mid * _Tcm)
        if (_S_EM_LOW + _r + _p) * mid**3 < _S_EM_HIGH:
            lo = mid
        else:
            hi = mid
    _ZG_GRID[_i] = 0.5 * (lo + hi)

_SPL_ZG = CubicSpline(_LOG_T_GRID, _ZG_GRID)

def fast_zg(T_cm):
    if T_cm >= 120.0:
        return 1.0
    if T_cm <= 0.015:
        return (11.0 / 4.0) ** (1.0 / 3.0)
    return float(_SPL_ZG(math.log(T_cm)))

def xi_from_tilde(t_xi):
    """Exact inverse of xi + xi^3 / pi^2 = t_xi."""
    arg = 3.0 * np.sqrt(3.0) / (2.0 * np.pi) * t_xi
    return (2.0 * np.pi / np.sqrt(3.0)) * np.sinh(np.arcsinh(arg) / 3.0)

def _r_init_exact(xi):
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
                        return_spectra=False, compute_Yp=True):
    """
    Momentum-resolved 3+1 active-sterile Boltzmann solver with dynamical active
    distributions f_a(y), fb_a(y), sterile distributions f_s(y), fb_s(y),
    lepton-number evolution L_a(T), and oscillation-averaged denominator V_z^2 + D^2 + V_x^2.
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

        sum_e_nu = sum(np.dot(wy3, f_a[a] + fb_a[a]) for a in range(3)) + np.dot(wy3, f_s + fb_s)
        eps_nu_tot = (7.0 * np.pi**2 / 120.0) * (sum_e_nu / (2.0 * norm_e)) * T_cm**4
        H = math.sqrt((eps_em + eps_nu_tot) / (3.0 * M_P_RED**2))
        invH = 1.0 / H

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

            xi_a = xi_from_L(L_vec[a])
            feq_nu = 1.0 / (np.exp(np.clip(y - xi_a, -500.0, 500.0)) + 1.0)
            feq_anu = 1.0 / (np.exp(np.clip(y + xi_a, -500.0, 500.0)) + 1.0)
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

    sol = solve_ivp(rhs, [0.0, u_end], y0, method='BDF', t_eval=[u_end], rtol=rtol, atol=atol)
    if not sol.success:
        sol = solve_ivp(rhs, [0.0, u_end], y0, method='Radau', t_eval=[u_end], rtol=rtol, atol=atol)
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

    Yp_born = None
    if compute_Yp:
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

    sol = solve_ivp(rhs, [0.0, u_end], y0, method='Radau', t_eval=[u_end], rtol=rtol, atol=atol)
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

    def rhs(tau, st):
        Px = st[0:Ny]; Py = st[Ny:2*Ny]; Pz = st[2*Ny:3*Ny]
        Pbx = st[3*Ny:4*Ny]; Pby = st[4*Ny:5*Ny]; Pbz = st[5*Ny:6*Ny]
        d_BB = sum_wfp_m_wfm + float(np.dot(w_fp, Pz) - np.dot(w_fm, Pbz))
        v_B = ((2.0 * d_BB + L_oth_D0) * inv_vscale) / (tau * tau * tau)
        fac = Lambda * tau
        fac_tau = fac * tau
        Bx = fac_tau * Delta_s2
        dc_tau = Delta_c2 * tau
        Bz = fac * (v_B - dc_tau)
        Bbz = fac * (v_B + dc_tau)

        res = np.empty_like(st)
        res[0:Ny]      = -Bz * Py
        res[Ny:2*Ny]   = Bz * Px - Bx * Pz
        res[2*Ny:3*Ny] = Bx * Py
        res[3*Ny:4*Ny] = -Bbz * Pby
        res[4*Ny:5*Ny] = Bbz * Pbx + Bx * Pbz
        res[5*Ny:6*Ny] = -Bx * Pby
        return res

    sol = solve_ivp(rhs, tau_span, y0, method='DOP853', t_eval=[tau_span[1]], rtol=rtol, atol=atol)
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
                Lambda=150.0, Ny=41, tau_span=(0.3, 2.5), rtol=1e-5, atol=1e-7):
    """
    2-active + 1-sterile (e, mu, s) coherent collisionless MSW QKE in Sigl-Raffelt convention.
    """
    u4 = np.array([math.sqrt(Ue4_sq), math.sqrt(Umu4_sq), math.sqrt(max(1.0 - Ue4_sq - Umu4_sq, 0.0))])
    P4_mat = np.outer(u4, u4)
    P_act3 = np.diag([1.0, 1.0, 0.0])

    t_g, w_g = np.polynomial.legendre.leggauss(Ny)
    y = 0.5 * (12.0 - 0.3) * t_g + 0.5 * (12.0 + 0.3)
    wy = 0.5 * (12.0 - 0.3) * w_g
    f0 = 1.0 / (np.exp(y) + 1.0)
    w_n = wy * y**2
    norm_n = float(np.sum(w_n * f0))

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

    sol = solve_ivp(rhs, tau_span, y0, method='DOP853', t_eval=[tau_span[1]], rtol=rtol, atol=atol)
    Rf, Rbf = unpack(sol.y[:, -1])
    trf = float(np.sum(w_n * (np.trace(Rf, axis1=1, axis2=2).real + np.trace(Rbf, axis1=1, axis2=2).real)))
    tr_err = abs(trf - tr0) / tr0
    f4 = np.einsum('ij,nji->n', P4_mat, Rf).real
    fb4 = np.einsum('ij,nji->n', P4_mat, Rbf).real
    Rn4 = float(np.sum(w_n * (f4 + fb4)) / (2.0 * norm_n))
    m4 = math.sqrt(dm2)
    return dict(Rn4=Rn4, meff4=m4*Rn4, tr_err=tr_err)

def run_2p1_seq_msw(dm2, Ue4_sq, Umu4_sq, bstate, T_start, T_end, T_ref,
                    Lambda_target=80.0, Ny=61, init_basis='flavor', rtol=1e-5, atol=1e-7):
    """
    Physical-temperature 2+1 (e, mu, s) collisionless MSW QKE initialized sequentially
    from the post-collisional momentum spectra (f_e, fb_e, f_mu, fb_mu, f_s, fb_s, L_tau)
    at handoff temperature T_start. Preserves the physical ratio H_vac(T,y) : V_th(T,y) : V_L(T)
    with uniform stiffness scaling alpha such that Delta(T_ref)/H(T_ref) = Lambda_target.
    """
    dm = dm2 * 1e-12
    u4 = np.array([math.sqrt(Ue4_sq), math.sqrt(Umu4_sq), math.sqrt(max(1.0 - Ue4_sq - Umu4_sq, 0.0))])
    P4_mat = np.outer(u4, u4)
    P_act3 = np.diag([1.0, 1.0, 0.0])

    t_g, w_g = np.polynomial.legendre.leggauss(Ny)
    y = 0.5 * (12.0 - 0.3) * t_g + 0.5 * (12.0 + 0.3)
    wy = 0.5 * (12.0 - 0.3) * w_g
    f0 = 1.0 / (np.exp(y) + 1.0)
    w_n = wy * y**2
    norm_n = float(np.sum(w_n * f0))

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
    L_tau = bstate['L_vec'][2]

    H_ref = math.sqrt((np.pi**2 / 30.0) * 10.75) * (T_ref**2) / (math.sqrt(3.0) * M_P_RED)
    Delta_ref = dm / (2.0 * 3.1514 * T_ref)
    alpha = Lambda_target / (Delta_ref / H_ref)

    def build_H(T_cm, R, Rb):
        zg = fast_zg(T_cm); T_g = zg * T_cm
        re, _, _ = fast_epm(T_g)
        eps_e = re * T_g**4; eps_em = (np.pi**2 / 15.0 + re) * T_g**4
        eps_nu = (7.0 * np.pi**2 / 120.0) * 3.044 * T_cm**4
        H = math.sqrt((eps_em + eps_nu) / (3.0 * M_P_RED**2))

        L_mat = np.tensordot(w_n, R - Rb, axes=([0], [0])) / (2.0 * np.pi**2)
        L_act = P_act3 @ L_mat @ P_act3
        tr_L = L_act[0, 0].real + L_act[1, 1].real + L_tau
        VL = math.sqrt(2.0) * GF * (T_cm**3) * (L_act + tr_L * P_act3)

        rho_nu1 = (7.0 * np.pi**2 / 120.0) * T_cm**4
        Vth_e = -(8.0 * math.sqrt(2.0) * GF * y * T_cm / 3.0) * (eps_e / M_W**2 + rho_nu1 / M_Z**2)
        Vth_m = -(8.0 * math.sqrt(2.0) * GF * y * T_cm / 3.0) * (rho_nu1 / M_Z**2)
        Vth = np.zeros((Ny, 3, 3), dtype=np.complex128)
        Vth[:, 0, 0] = Vth_e; Vth[:, 1, 1] = Vth_m

        Delta = dm / (2.0 * y * T_cm)
        Hvac = Delta[:, None, None] * P4_mat[None, :, :]
        H_nu = Hvac + Vth + VL[None, :, :]
        H_anu = -Hvac - Vth + VL[None, :, :]
        return H, H_nu, H_anu

    R0 = np.zeros((Ny, 3, 3), dtype=np.complex128)
    Rb0 = np.zeros((Ny, 3, 3), dtype=np.complex128)
    R0[:, 0, 0] = fe; R0[:, 1, 1] = fmu; R0[:, 2, 2] = fs
    Rb0[:, 0, 0] = fbe; Rb0[:, 1, 1] = fbmu; Rb0[:, 2, 2] = fbs

    if init_basis == 'matter':
        _, Hnu0, Hanu0 = build_H(T_start, R0, Rb0)
        for i in range(Ny):
            _, U = np.linalg.eigh(Hnu0[i])
            R0[i] = U @ np.diag(np.real(np.diag(U.conj().T @ R0[i] @ U))) @ U.conj().T
            _, Ub = np.linalg.eigh(Hanu0[i])
            Rb0[i] = Ub @ np.diag(np.real(np.diag(Ub.conj().T @ Rb0[i] @ Ub))) @ Ub.conj().T

    def pack(R, Rb):
        out = np.empty(18 * Ny)
        for k, M in enumerate((R, Rb)):
            off = 9 * Ny * k
            out[off:off+Ny] = M[:, 0, 0].real; out[off+Ny:off+2*Ny] = M[:, 1, 1].real; out[off+2*Ny:off+3*Ny] = M[:, 2, 2].real
            out[off+3*Ny:off+4*Ny] = M[:, 0, 1].real; out[off+4*Ny:off+5*Ny] = M[:, 0, 1].imag
            out[off+5*Ny:off+6*Ny] = M[:, 0, 2].real; out[off+6*Ny:off+7*Ny] = M[:, 0, 2].imag
            out[off+7*Ny:off+8*Ny] = M[:, 1, 2].real; out[off+8*Ny:off+9*Ny] = M[:, 1, 2].imag
        return out

    def unpack(v):
        R = np.zeros((Ny, 3, 3), dtype=np.complex128); Rb = np.zeros((Ny, 3, 3), dtype=np.complex128)
        for k, M in enumerate((R, Rb)):
            off = 9 * Ny * k
            M[:, 0, 0] = v[off:off+Ny]; M[:, 1, 1] = v[off+Ny:off+2*Ny]; M[:, 2, 2] = v[off+2*Ny:off+3*Ny]
            c01 = v[off+3*Ny:off+4*Ny] + 1j*v[off+4*Ny:off+5*Ny]
            c02 = v[off+5*Ny:off+6*Ny] + 1j*v[off+6*Ny:off+7*Ny]
            c12 = v[off+7*Ny:off+8*Ny] + 1j*v[off+8*Ny:off+9*Ny]
            M[:, 0, 1] = c01; M[:, 1, 0] = c01.conj()
            M[:, 0, 2] = c02; M[:, 2, 0] = c02.conj()
            M[:, 1, 2] = c12; M[:, 2, 1] = c12.conj()
        return R, Rb

    y0 = pack(R0, Rb0)
    tr0 = float(np.sum(w_n * (np.trace(R0, axis1=1, axis2=2).real + np.trace(Rb0, axis1=1, axis2=2).real)))
    u_end = math.log(T_start / T_end)

    def rhs(u, v):
        T_cm = T_start * math.exp(-u)
        R, Rb = unpack(v)
        H, H_nu, H_anu = build_H(T_cm, R, Rb)
        fac = alpha / H
        return pack((-1j * fac) * (H_nu @ R - R @ H_nu),
                    (-1j * fac) * (H_anu @ Rb - Rb @ H_anu))

    sol = solve_ivp(rhs, [0.0, u_end], y0, method='DOP853', t_eval=[u_end], rtol=rtol, atol=atol)
    Rf, Rbf = unpack(sol.y[:, -1])
    trf = float(np.sum(w_n * (np.trace(Rf, axis1=1, axis2=2).real + np.trace(Rbf, axis1=1, axis2=2).real)))
    f4 = np.einsum('ij,nji->n', P4_mat, Rf).real
    fb4 = np.einsum('ij,nji->n', P4_mat, Rbf).real
    Rn4 = float(np.sum(w_n * (f4 + fb4)) / (2.0 * norm_n))
    return dict(Rn4=Rn4, meff4=math.sqrt(dm2)*Rn4, tr_err=abs(trf-tr0)/tr0)


# =============================================================================
# PARALLEL WORKER WRAPPERS (FORK-FRIENDLY TOP-LEVEL CALLABLES)
# =============================================================================
def _w_boltz(args):
    dm2, ue, um, ut, xis, Ny = args
    return solve_boltzmann_3p1(dm2, ue, um, ut, xis, T_ini=40.0, T_fin=1.0, Ny=Ny)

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


# =============================================================================
# EXECUTION & VERIFICATION SECTIONS
# =============================================================================
def main():
    n_workers = min(24, os.cpu_count() or 1)
    try:
        mp_ctx = mp.get_context("fork")
    except ValueError:
        mp_ctx = None

    print("=" * 88)
    print("PC-001794 REVISED VERIFICATION SUITE: PRIMORDIAL LEPTON ASYMMETRIES FOR eV 3+1 STERILES")
    print(f"(parallel workers = {n_workers}, single-threaded BLAS, stdlib+numpy+scipy only)")
    print("=" * 88)

    with ProcessPoolExecutor(max_workers=n_workers, mp_context=mp_ctx) as pool:
        # ---------------------------------------------------------------------
        # SECTION 1: VALIDATION & FULL (Ny, Lambda) CONVERGENCE SUITE
        # ---------------------------------------------------------------------
        print("\n[SECTION 1] SOLVER VALIDATION & FULL (Ny, Lambda) CONVERGENCE SUITE", flush=True)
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

        # 1c: Pure 3nu COFLASY validation
        cof3_jobs = [
            ((0.0, 0.0, 0.0),     1.2, 0.0, 0.0, 'NH', 25.0, 1.5, 10, False),
            ((-0.5, 0.75, 0.25),  1.2, 0.0, 0.0, 'NH', 25.0, 1.5, 10, False),
            ((-1.0, 1.0, 0.0),    1.2, 0.0, 0.0, 'NH', 25.0, 1.5, 10, False),
        ]
        sm3, bmk3, fc3 = list(pool.map(_w_coflasy, cof3_jobs))
        print("  1c. Pure 3nu COFLASY QKE validation:")
        print(f"      SM baseline: N_eff = {sm3['N_eff_tot']:.5f}")
        print(f"      (-0.5, +0.75, +0.25) NH: xi_e^fin = {bmk3['xi_e_eff']:+.4f}, dNeff = {bmk3['N_eff_tot']-sm3['N_eff_tot']:+.4f} (Domcke 2510.02438 Fig.1: ~+0.21, ~+0.085)")
        print(f"      (-1.0, +1.0,  0.00)  NH: xi_e^fin = {fc3['xi_e_eff']:+.4f}, dNeff = {fc3['N_eff_tot']-sm3['N_eff_tot']:+.4f} (L_err = {fc3['L_err']:.1e})")
        assert 3.00 < sm3['N_eff_tot'] < 3.05
        assert abs(bmk3['xi_e_eff'] - 0.207) < 0.02 and abs((bmk3['N_eff_tot'] - sm3['N_eff_tot']) - 0.085) < 0.015
        assert fc3['L_err'] < 1e-6

        # 1d: 3+1 Boltzmann validation vs Saviano et al. (1302.1200) Table I
        sav_cases = [
            ("xi=0",            (0.0, 0.0, 0.0),    1.00, 0.259),
            ("xi_e=+xi_mu=1e-3",(1e-3, 1e-3, 0.0),  0.77, 0.256),
            ("xi_e=-xi_mu=1e-3",(1e-3, -1e-3, 0.0), 0.98, 0.257),
            ("xi_e=+xi_mu=1e-2",(1e-2, 1e-2, 0.0),  0.22, 0.251),
            ("xi_e=-xi_mu=1e-2",(1e-2, -1e-2, 0.0), 0.52, 0.255),
        ]
        sav_res = list(pool.map(_w_boltz, [(0.89, 0.025, 0.023, 0.0, xis, 25) for _, xis, _, _ in sav_cases]))
        print("  1d. 3+1 Momentum-Resolved Boltzmann vs Saviano et al. (1302.1200) Table I (dm2=0.89, Ue4^2=0.025, Umu4^2=0.023):")
        for (lbl, xis, sav_dn, sav_yp), r in zip(sav_cases, sav_res):
            print(f"      {lbl:18s}: dNeff={r['dNeff_tot']:.3f} (Sav13: {sav_dn:.2f}) | Yp={r['Yp']:.4f} (Sav13: {sav_yp:.3f})")
            if abs(xis[0]) <= 1e-3:
                assert abs(r['dNeff_tot'] - sav_dn) < 0.06 and abs(r['Yp'] - sav_yp) < 0.003
            else:
                assert r['dNeff_tot'] < sav_dn

        # 1e: Exact Bright-State Reduction (2+1 vs 1+1, H_vac^act = 0)
        fut_21 = pool.submit(_w_2p1, (1.20, 0.02739, 0.02739, (0.05, 0.05, 0.05), None, None, None, None, 150.0, 15, (0.3, 3.0), 1e-6, 1e-8))
        fut_11 = pool.submit(_w_1p1, (1.20, 2*0.02739, 0.05, 2.0, 150.0, 15, (0.3, 3.0), 0.3, 12.0, 1e-7, 1e-9))

        # 1f: Full (Ny, Lambda) & domain convergence matrix (directly addressing Reviewer Requests 1 & 2)
        conv_specs = [
            # Exact reviewer diagnostic check on B2_Saviano xi_0 = -0.008 (previous span (0.28, 2.5))
            ("Rev1_B2(-0.008)_28", 0.89, 0.04800, -0.008, 150.0, 21,  (0.28, 2.5), 0.3, 12.0),
            ("Rev1_B2(-0.008)_28", 0.89, 0.04800, -0.008, 150.0, 61,  (0.28, 2.5), 0.3, 12.0),
            ("Rev1_B2(-0.008)_28", 0.89, 0.04800, -0.008, 150.0, 81,  (0.28, 2.5), 0.3, 12.0),
            ("Rev1_B2(-0.008)_28", 0.89, 0.04800, -0.008, 150.0, 121, (0.28, 2.5), 0.3, 12.0),
            ("Rev1_B2(-0.008)_28", 0.89, 0.04800, -0.008, 300.0, 81,  (0.28, 2.5), 0.3, 12.0),
            ("Rev1_B2(-0.008)_28", 0.89, 0.04800, -0.008, 300.0, 121, (0.28, 2.5), 0.3, 12.0),
            # Full (Lam, Ny) convergence on extended span (0.25, 3.0): B2(-0.008), B2(+0.015), B1(-0.010)
            ("Conv_B2(-0.008)", 0.89, 0.04800, -0.008, 150.0, 21,  (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(-0.008)", 0.89, 0.04800, -0.008, 150.0, 81,  (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(-0.008)", 0.89, 0.04800, -0.008, 150.0, 161, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(-0.008)", 0.89, 0.04800, -0.008, 150.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(-0.008)", 0.89, 0.04800, -0.008, 300.0, 81,  (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(-0.008)", 0.89, 0.04800, -0.008, 300.0, 161, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(-0.008)", 0.89, 0.04800, -0.008, 300.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(-0.008)", 0.89, 0.04800, -0.008, 600.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(+0.015)", 0.89, 0.04800, +0.015, 150.0, 21,  (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(+0.015)", 0.89, 0.04800, +0.015, 150.0, 81,  (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(+0.015)", 0.89, 0.04800, +0.015, 150.0, 161, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(+0.015)", 0.89, 0.04800, +0.015, 150.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(+0.015)", 0.89, 0.04800, +0.015, 300.0, 21,  (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(+0.015)", 0.89, 0.04800, +0.015, 300.0, 81,  (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(+0.015)", 0.89, 0.04800, +0.015, 300.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B2(+0.015)", 0.89, 0.04800, +0.015, 600.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B1(-0.010)", 1.20, 0.05478, -0.010, 150.0, 21,  (0.25, 3.0), 0.3, 12.0),
            ("Conv_B1(-0.010)", 1.20, 0.05478, -0.010, 150.0, 81,  (0.25, 3.0), 0.3, 12.0),
            ("Conv_B1(-0.010)", 1.20, 0.05478, -0.010, 150.0, 161, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B1(-0.010)", 1.20, 0.05478, -0.010, 150.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B1(-0.010)", 1.20, 0.05478, -0.010, 300.0, 21,  (0.25, 3.0), 0.3, 12.0),
            ("Conv_B1(-0.010)", 1.20, 0.05478, -0.010, 300.0, 81,  (0.25, 3.0), 0.3, 12.0),
            ("Conv_B1(-0.010)", 1.20, 0.05478, -0.010, 300.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Conv_B1(-0.010)", 1.20, 0.05478, -0.010, 600.0, 321, (0.25, 3.0), 0.3, 12.0),
            # Domain/freeze-out sensitivity at Lam=150, Ny=161
            ("Dom_B2(-0.008)",  0.89, 0.04800, -0.008, 150.0, 161, (0.20, 3.5), 0.3, 12.0),
            ("Dom_B2(-0.008)",  0.89, 0.04800, -0.008, 150.0, 161, (0.25, 3.0), 0.1, 16.0),
            ("Dom_B1(-0.010)",  1.20, 0.05478, -0.010, 150.0, 161, (0.20, 3.5), 0.3, 12.0),
            ("Dom_B1(-0.010)",  1.20, 0.05478, -0.010, 150.0, 161, (0.25, 3.0), 0.1, 16.0),
            # Convergence at remaining 5 benchmark minima (L150/N161 vs L300/N321, plus B3_MB_best L600/N321)
            ("Min_B1_muDom",    1.20, 0.10750, -0.0085, 150.0, 161, (0.25, 3.0), 0.3, 12.0),
            ("Min_B1_muDom",    1.20, 0.10750, -0.0085, 300.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Min_B3_sym",      0.191,0.20420, -0.0050, 150.0, 161, (0.25, 3.0), 0.3, 12.0),
            ("Min_B3_sym",      0.191,0.20420, -0.0050, 300.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Min_B3_best",     0.191,0.52100, -0.0050, 150.0, 161, (0.25, 3.0), 0.3, 12.0),
            ("Min_B3_best",     0.191,0.52100, -0.0050, 300.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Min_B3_best",     0.191,0.52100, -0.0050, 600.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Min_B4_Wood26",   0.100,0.35100, -0.0040, 150.0, 161, (0.25, 3.0), 0.3, 12.0),
            ("Min_B4_Wood26",   0.100,0.35100, -0.0040, 300.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Min_B5_7eV2",     7.00, 0.05478, -0.0340, 150.0, 161, (0.25, 3.0), 0.3, 12.0),
            ("Min_B5_7eV2",     7.00, 0.05478, -0.0340, 300.0, 321, (0.25, 3.0), 0.3, 12.0),
            ("Min_B6_2sig",     1.20, 0.04472, -0.0100, 150.0, 161, (0.25, 3.0), 0.3, 12.0),
            ("Min_B6_2sig",     1.20, 0.04472, -0.0100, 300.0, 321, (0.25, 3.0), 0.3, 12.0),
        ]
        # Submit longest convergence jobs first to eliminate tail latency!
        order_idx = sorted(range(len(conv_specs)), key=lambda i: -(conv_specs[i][4] * conv_specs[i][5]))
        conv_futs_map = {}
        for i in order_idx:
            _, dm2, u4, x0, lam, ny, tsp, ymn, ymx = conv_specs[i]
            conv_futs_map[i] = pool.submit(_w_1p1, (dm2, u4, x0, 2.0, lam, ny, tsp, ymn, ymx, 1e-7, 1e-9))

        r21_chk = fut_21.result()
        r11_chk = fut_11.result()
        diff_red = abs(r21_chk['Rn4'] - r11_chk['Rn4'])
        print("  1e. Bright-State Reduction (2+1 vs 1+1, H_vac^act = 0, DOP853):")
        print(f"      2+1 (e,mu,s) Rn4 = {r21_chk['Rn4']:.8f} (tr_err={r21_chk['tr_err']:.1e})")
        print(f"      1+1 (B, s)   Rn4 = {r11_chk['Rn4']:.8f} (u_err={r11_chk['u_err']:.1e}) | |diff| = {diff_red:.2e}")
        assert diff_red < 1e-5 and r21_chk['tr_err'] < 1e-13 and r11_chk['u_err'] < 1e-4

        conv_res = [conv_futs_map[i].result() for i in range(len(conv_specs))]
        conv_map = {}
        print("  1f. Full (Ny, Lambda) & Domain Convergence Matrix (DOP853, resolving Requests 1 & 2):", flush=True)
        cur_g = None
        for (grp, dm2, u4, x0, lam, ny, tsp, ymn, ymx), r in zip(conv_specs, conv_res):
            conv_map[(grp, int(lam), ny, tsp, ymn)] = r
            if grp != cur_g:
                print(f"      [{grp}]:", flush=True)
                cur_g = grp
            print(f"        L={int(lam):3d} N={ny:3d} span={str(tsp):11s} y=[{ymn:.1f},{ymx:4.1f}]: "
                  f"Rn4={r['Rn4']:.5f} meff4={r['meff4']:.5f} eV (u_err={r['u_err']:.1e})", flush=True)

        # Assertions verifying convergence & reviewer diagnostics
        # 1) Reviewer point 1 exact reproduction on span (0.28, 2.5):
        assert 0.0545 < conv_map[("Rev1_B2(-0.008)_28", 150, 61, (0.28, 2.5), 0.3)]['meff4'] < 0.0558
        assert 0.0545 < conv_map[("Rev1_B2(-0.008)_28", 150, 81, (0.28, 2.5), 0.3)]['meff4'] < 0.0555
        assert 0.0558 < conv_map[("Rev1_B2(-0.008)_28", 300, 81, (0.28, 2.5), 0.3)]['meff4'] < 0.0568
        assert conv_map[("Rev1_B2(-0.008)_28", 300, 121, (0.28, 2.5), 0.3)]['meff4'] < MEFF_CHENG_NO_FIX
        # 2) Converged B2(-0.008) plateau < 0.0560 eV across Lambda=150, 300, 600 at Ny=321:
        b2_c150 = conv_map[("Conv_B2(-0.008)", 150, 321, (0.25, 3.0), 0.3)]['meff4']
        b2_c300 = conv_map[("Conv_B2(-0.008)", 300, 321, (0.25, 3.0), 0.3)]['meff4']
        b2_c600 = conv_map[("Conv_B2(-0.008)", 600, 321, (0.25, 3.0), 0.3)]['meff4']
        assert max(b2_c150, b2_c300, b2_c600) < MEFF_CHENG_NO_FIX
        assert abs(b2_c300 - b2_c150) < 0.0005 and abs(b2_c600 - b2_c150) < 0.0006
        # 3) Converged B2(+0.015) & B1(-0.010) stay strictly below 0.0756 eV (proving previous L400/N51 growth was aliasing!):
        assert conv_map[("Conv_B2(+0.015)", 300, 21, (0.25, 3.0), 0.3)]['meff4'] > 0.11  # huge N21 aliasing!
        assert conv_map[("Conv_B2(+0.015)", 150, 321, (0.25, 3.0), 0.3)]['meff4'] < 0.068
        assert conv_map[("Conv_B2(+0.015)", 600, 321, (0.25, 3.0), 0.3)]['meff4'] < 0.070 < MEFF_CHENG_MAX_DESI
        assert conv_map[("Conv_B1(-0.010)", 150, 321, (0.25, 3.0), 0.3)]['meff4'] < MEFF_CHENG_MAX_DESI
        assert conv_map[("Conv_B1(-0.010)", 600, 321, (0.25, 3.0), 0.3)]['meff4'] < MEFF_CHENG_MAX_DESI
        # 4) Domain sensitivity < 1%
        assert abs(conv_map[("Dom_B2(-0.008)", 150, 161, (0.25, 3.0), 0.1)]['meff4'] - b2_c150) < 0.001
        assert abs(conv_map[("Dom_B1(-0.010)", 150, 161, (0.25, 3.0), 0.1)]['meff4'] - conv_map[("Conv_B1(-0.010)", 150, 321, (0.25, 3.0), 0.3)]['meff4']) < 0.001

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
        # SECTION 3: REGIME I — FINE TWO-SIGN SCAN & SEQUENTIAL EVOLUTION
        # ---------------------------------------------------------------------
        print(f"\n[SECTION 3] REGIME I: FINE TWO-SIGN UNIFORM xi_0 SCAN & SEQUENTIAL EVOLUTION (t={time.time()-T_START_GLOBAL:.1f}s)", flush=True)
        # Benchmark-tailored fine two-sign grids (dense in each benchmark's critical window + out to +-0.10)
        GRID_STD = [0.0, 0.003, 0.005, 0.006, 0.007, 0.0075, 0.008, 0.0085, 0.009, 0.010,
                    0.011, 0.012, 0.015, 0.017, 0.020, 0.030, 0.050, 0.100]
        GRID_B2  = sorted(set(GRID_STD + [0.0074, 0.0076, 0.0078, 0.0082, 0.0084, 0.0086, 0.0088, 0.0092]))
        GRID_LOW = [0.0, 0.001, 0.002, 0.003, 0.004, 0.005, 0.006, 0.008, 0.010, 0.015, 0.020, 0.030, 0.050, 0.100]
        GRID_B5  = [0.0, 0.005, 0.010, 0.015, 0.020, 0.025, 0.028, 0.030, 0.032, 0.034, 0.036, 0.040, 0.045, 0.050, 0.070, 0.100]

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
                    msw_jobs.append((1.0, U4_sq, xi0, 2.0, 150.0, 161, (0.25, 3.0), 0.3, 12.0, 1e-7, 1e-9))

        # Submit all MSW and Boltzmann jobs concurrently (longest MSW jobs first!)
        msw_futs = [pool.submit(_w_1p1, j) for j in msw_jobs]
        boltz_futs = [pool.submit(_w_boltz, j) for j in boltz_jobs]
        boltz_out = {k: f.result() for k, f in zip(boltz_keys, boltz_futs)}
        msw_out = {k: f.result() for k, f in zip(msw_keys, msw_futs)}
        max_uerr_r1 = max(r['u_err'] for r in msw_out.values())
        print(f"  3a. Fine two-sign uniform scan ({len(boltz_jobs)} Boltzmann + {len(msw_jobs)} converged Lam=150/Ny=161 Bright MSW runs; max u_err = {max_uerr_r1:.2e}):", flush=True)
        assert max_uerr_r1 < 1e-3

        r1_summary = {}
        for name, dm2, ue, um, desc in BENCHMARKS:
            m4 = math.sqrt(dm2)
            U4_sq = ue + um
            ku = round(U4_sq, 6)
            pos_g = get_pos_grid(name)
            both_g = sorted(set(pos_g + [-x for x in pos_g if x > 0.0]))

            best_all = (1e9, None)
            best_lbt = (1e9, None)
            best_pos_lbt = (1e9, None)
            surv_056, surv_076 = [], []
            for xi0 in both_g:
                br = boltz_out[(name, xi0)]
                mm = m4 * msw_out[(ku, abs(xi0))]['Rn4'] if xi0 != 0.0 else 0.0
                cm = br['m_eff_s']
                mx = max(cm, mm)
                yp_ok = (lbt_lo <= br['Yp'] <= lbt_hi)
                dn_ok = (br['dNeff_tot'] < DNEFF_GH26_95)
                rec = (xi0, cm, mm, br['Yp'], br['dNeff_tot'])
                if mx < best_all[0]:
                    best_all = (mx, rec)
                if yp_ok and dn_ok and mx < best_lbt[0]:
                    best_lbt = (mx, rec)
                if xi0 >= 0.0 and yp_ok and dn_ok and mx < best_pos_lbt[0]:
                    best_pos_lbt = (mx, rec)
                if yp_ok and dn_ok and mx < MEFF_CHENG_NO_FIX:
                    surv_056.append((xi0, mx, cm, mm, br['Yp'], br['dNeff_tot']))
                if yp_ok and dn_ok and mx < MEFF_CHENG_MAX_DESI:
                    surv_076.append((xi0, mx))
            floor_hi = 2.0 * D0_from_xi(0.10) * m4
            r1_summary[name] = dict(best_all=best_all, best_lbt=best_lbt, best_pos_lbt=best_pos_lbt,
                                    surv_056=surv_056, surv_076=surv_076, floor_hi=floor_hi)

            xa, cma, mma, ypa, dna = best_all[1]
            xl, cml, mml, ypl, dnl = best_lbt[1]
            pos_str = f"{best_pos_lbt[0]:.4f} eV (xi={best_pos_lbt[1][0]:+.4f})" if best_pos_lbt[1] else "NONE (all xi>=0 violate LBT Yp/dN)"
            print(f"      {name:14s} ({len(both_g):2d} pts): global min={best_all[0]:.4f} eV @ xi={xa:+.4f} "
                  f"| LBT+dN min={best_lbt[0]:.4f} eV @ xi={xl:+.4f} (coll={cml:.4f}, msw={mml:.4f}, Yp={ypl:.4f}, dN={dnl:.4f}) "
                  f"| xi>=0 LBT min: {pos_str} | floor(0.10)={floor_hi:.3f} eV", flush=True)
            if surv_056:
                xs = [s[0] for s in surv_056]
                print(f"        --> SURVIVES 0.0560 eV (Case B.2.2 NO) in xi_0 in [{min(xs):+.4f}, {max(xs):+.4f}] ({len(surv_056)} pts, min={min(s[1] for s in surv_056):.5f} eV; still > IO max 0.0528 eV!)")
            if surv_076:
                xs = [s[0] for s in surv_076]
                print(f"        --> below 0.0756 eV (massless-active ceiling) at {len(surv_076)} LBT-allowed pts, xi_0 in [{min(xs):+.4f}, {max(xs):+.4f}]")

        # Print exact B2_Saviano negative-pocket profile reproducing Request 1
        print("      B2_Saviano ultra-fine negative-xi_0 profile (Lam=150, Ny=161):")
        for xi0 in [-0.0092, -0.0090, -0.0088, -0.0086, -0.0084, -0.0082, -0.0080, -0.0078, -0.0076, -0.0074]:
            br = boltz_out[("B2_Saviano", xi0)]
            mm = math.sqrt(0.89) * msw_out[(round(0.048, 6), abs(xi0))]['Rn4']
            mx = max(br['m_eff_s'], mm)
            print(f"        xi0={xi0:+.4f}: coll={br['m_eff_s']:.5f}, msw={mm:.5f}, max={mx:.5f} eV | dN={br['dNeff_tot']:.4f}, Yp={br['Yp']:.5f}")

        # Exact narrowed assertions for Section 3a:
        # 1) B2_Saviano survives 0.0560 eV NO in [-0.0088, -0.0076], min at -0.0080, but STILL exceeds IO max 0.0528 eV AND xi>=0 LBT > 0.0560 eV!
        assert len(r1_summary["B2_Saviano"]["surv_056"]) >= 5
        assert 0.0538 < r1_summary["B2_Saviano"]["best_lbt"][0] < 0.0545
        assert r1_summary["B2_Saviano"]["best_all"][0] > MEFF_CHENG_IO_MAX
        assert r1_summary["B2_Saviano"]["best_pos_lbt"][0] > MEFF_CHENG_NO_FIX
        # 2) B1_LSND_sym & B6_LSND_2sig exceed 0.0560 eV everywhere, but fall below 0.0756 eV in negative pocket!
        for nm in ("B1_LSND_sym", "B6_LSND_2sig"):
            assert r1_summary[nm]["best_all"][0] > MEFF_CHENG_NO_FIX
            assert len(r1_summary[nm]["surv_056"]) == 0
            assert len(r1_summary[nm]["surv_076"]) >= 1
        # 3) All other 5 benchmarks exceed ALL 16 SPA+DESI bounds (< 0.0756 eV) everywhere on both signs!
        for nm in ("B1_LSND_muDom", "B3_MB_sym", "B3_MB_best", "B4_Wood26", "B5_LSND_7eV2"):
            assert r1_summary[nm]["best_all"][0] > MEFF_CHENG_MAX_DESI
            assert len(r1_summary[nm]["surv_076"]) == 0
        assert r1_summary["B5_LSND_7eV2"]["best_all"][0] > MEFF_CHENG_SPA_ONLY

        # 3b: Sequential evolution (Boltzmann 40->T_h -> physical-T 2+1 MSW QKE T_h->T_end) across all 8 minima!
        print(f"\n  3b. Sequential Evolution (Boltzmann -> physical-T 2+1 MSW, Lam=80, Ny=61) across all 8 Regime I minima (t={time.time()-T_START_GLOBAL:.1f}s):", flush=True)
        SEQ_SPECS = [
            ("B1_LSND_sym",   1.20,  0.02739, 0.02739, -0.0100, [2.0, 1.5, 1.0, 0.7]),
            ("B1_LSND_muDom", 1.20,  0.00750, 0.10000, -0.0085, [2.0, 1.5, 1.0, 0.7]),
            ("B2_Saviano",    0.89,  0.02500, 0.02300, -0.0080, [2.0, 1.5, 1.0, 0.7]),
            ("B3_MB_sym",     0.191, 0.10210, 0.10210, -0.0050, [2.0, 1.5, 1.0, 0.7]),
            ("B3_MB_best",    0.191, 0.02100, 0.50000, -0.0050, [1.5, 1.0, 0.7, 0.5]),
            ("B4_Wood26",     0.100, 0.22100, 0.13000, -0.0040, [1.5, 1.0, 0.7, 0.5]),
            ("B5_LSND_7eV2",  7.00,  0.02739, 0.02739, -0.0340, [2.5, 2.0, 1.5, 1.0]),
            ("B6_LSND_2sig",  1.20,  0.02236, 0.02236, -0.0100, [2.0, 1.5, 1.0, 0.7]),
        ]
        seq_jobs = []
        # Submit L150/N81 cross-checks first (longest), then all flavor & key matter handoffs concurrently
        seq_chk_specs = [
            ("B2_Saviano", 0.89,  0.02500, 0.02300, -0.0080, 2.0, 150.0, 81, 'flavor'),
            ("B3_MB_sym",  0.191, 0.10210, 0.10210, -0.0050, 1.5, 150.0, 81, 'flavor'),
            ("B4_Wood26",  0.100, 0.22100, 0.13000, -0.0040, 1.5, 150.0, 81, 'flavor'),
        ]
        seq_chk_futs = [pool.submit(_w_seq_single, j) for j in seq_chk_specs]
        for name, dm2, ue, um, xi0, ths in SEQ_SPECS:
            for th in ths:
                seq_jobs.append((name, dm2, ue, um, xi0, th, 80.0, 61, 'flavor'))
            # Also verify instantaneous matter-eigenbasis handoff at pre-resonance highest T_h and at T_h=1.0 MeV
            seq_jobs.append((name, dm2, ue, um, xi0, ths[0], 80.0, 61, 'matter'))
            seq_jobs.append((name, dm2, ue, um, xi0, 1.0,    80.0, 61, 'matter'))
        seq_futs = [pool.submit(_w_seq_single, j) for j in seq_jobs]
        seq_out = [f.result() for f in seq_futs]
        seq_chk = [f.result() for f in seq_chk_futs]

        by_bm_seq = {}
        matt_map = {}
        for r in seq_out:
            if r['init_basis'] == 'flavor':
                by_bm_seq.setdefault(r['name'], []).append(r)
            else:
                matt_map[(r['name'], r['T_h'])] = r['meff4']

        for name, dm2, ue, um, xi0, ths in SEQ_SPECS:
            rows = by_bm_seq[name]
            Tres = rows[0]['T_res']
            flavs = [r['meff4'] for r in rows]
            max_tr = max(r['tr_err'] for r in rows)
            spread_fl = max(flavs) - min(flavs)
            m_min = min(flavs)
            margin_056 = m_min - MEFF_CHENG_NO_FIX
            margin_076 = m_min - MEFF_CHENG_MAX_DESI
            print(f"      {name:14s} (xi0={xi0:+.4f}, T_res={Tres:.3f} MeV, max tr_err={max_tr:.1e}):")
            for r in rows:
                mm_val = matt_map.get((name, r['T_h']))
                mm_str = f", matt={mm_val:.4f} eV" if mm_val is not None else ""
                print(f"        T_h={r['T_h']:.1f}->T_end={r['T_end']:.2f} MeV: coll={r['coll_m']:.4f} eV, ve={r['ve_h']:+.5f} | "
                      f"flav={r['meff4']:.4f} eV{mm_str}")
            print(f"        ==> flav range [{min(flavs):.4f}, {max(flavs):.4f}] eV (spread={spread_fl:.4f} eV; "
                  f"margin vs 0.0560={margin_056:+.4f}, vs 0.0756={margin_076:+.4f} eV)", flush=True)
            assert max_tr < 1e-13

        print("      Sequential Lam=150, Ny=81 convergence cross-checks:")
        for r in seq_chk:
            print(f"        {r['name']:12s} T_h={r['T_h']:.1f} MeV (L150/N81): flav={r['meff4']:.5f} eV (tr_err={r['tr_err']:.1e})")
            assert r['tr_err'] < 1e-13

        # Sequential assertions:
        # 1) B3_MB_best & B4_Wood26: handoff spread strictly smaller than margin to BOTH 0.0560 and 0.0756 eV!
        for nm in ("B3_MB_best", "B4_Wood26"):
            fls = [r['meff4'] for r in by_bm_seq[nm]]
            assert (max(fls) - min(fls)) < (min(fls) - MEFF_CHENG_MAX_DESI)
        # 2) B3_MB_sym: [1.0, 2.0] MeV handoff spread strictly smaller than margin to 0.0560 eV, and all T_h > 0.0756 eV!
        b3s_12 = [r['meff4'] for r in by_bm_seq["B3_MB_sym"] if r['T_h'] >= 1.0]
        assert (max(b3s_12) - min(b3s_12)) < (min(b3s_12) - MEFF_CHENG_NO_FIX)
        assert min(r['meff4'] for r in by_bm_seq["B3_MB_sym"]) > MEFF_CHENG_MAX_DESI
        # 3) B5_LSND_7eV2 & B1_LSND_muDom: every T_h exceeds 0.0756 eV by large factor!
        assert min(r['meff4'] for r in by_bm_seq["B5_LSND_7eV2"]) > MEFF_CHENG_SPA_ONLY
        assert min(r['meff4'] for r in by_bm_seq["B1_LSND_muDom"]) > 0.11
        # 4) B2_Saviano: sequential straddles 0.0560 eV (T_h=2.0 below 0.0560, T_h=1.0 at ~0.096 eV)!
        b2_fls = [r['meff4'] for r in by_bm_seq["B2_Saviano"]]
        assert min(b2_fls) < MEFF_CHENG_NO_FIX < max(b2_fls)
        # 5) B1_LSND_sym & B6_LSND_2sig: all T_h exceed 0.0560 eV, while handoff spread exceeds margin to 0.0560 eV!
        for nm in ("B1_LSND_sym", "B6_LSND_2sig"):
            fls = [r['meff4'] for r in by_bm_seq[nm]]
            assert min(fls) > MEFF_CHENG_NO_FIX
            assert (max(fls) - min(fls)) > (min(fls) - MEFF_CHENG_NO_FIX)

        # ---------------------------------------------------------------------
        # SECTION 4: REGIME II — SCAN OF SAMPLED POINTS ON L_tot = 0 CIRCLE
        # ---------------------------------------------------------------------
        print(f"\n[SECTION 4] REGIME II: SCAN OF SAMPLED POINTS ON THE L_tot = 0 FLAVOR-CANCELING CIRCLE (t={time.time()-T_START_GLOBAL:.1f}s)", flush=True)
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

        print("  4a. LSND best fit B1 (dm2=1.20, Ue4^2=Umu4^2=0.02739), 40 sampled points on Domcke circle (NH & IH):")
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
        print(f"      ==> B1 (40 sampled L_tot=0 pts) minima: NH meff_B >= {b1_fc_min['NH']:.4f} eV (dNeff >= {b1_fc_dneff_min['NH']:+.4f}); "
              f"IH meff_B >= {b1_fc_min['IH']:.4f} eV (dNeff >= {b1_fc_dneff_min['IH']:+.4f})", flush=True)
        assert b1_fc_min['NH'] > MEFF_CHENG_MAX_DESI and b1_fc_min['IH'] > MEFF_CHENG_SPA_ONLY
        assert b1_fc_dneff_min['IH'] > DNEFF_GH26_95

        # 4b: 6 sampled asymmetric mixing splits at LSND B1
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
            print(f"      {lbl:20s} phi={phi_deg:3d}: dNeff={dNeff:+.4f}, meff_s={res['m_eff_s']:.4f}, meff_B={res['m_eff_bright']:.4f} eV, xi_e={res['xi_e_eff']:+.4f}, Yp={yp:.4f}")
            assert res['m_eff_bright'] > MEFF_CHENG_MAX_DESI

        # 4c: 12 sampled low-dm2 points + converged Ny=41 (plus Ny=81/Lam=300 check) 2+1 MSW on NH phi=0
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
                low_p0_jobs.append((dm2, ue, um, A, 14, 41, 150.0))
        # High-resolution convergence cross-check on tightest Regime II point (B4_Wood26 A=1.0)
        low_p0_keys.append(("B4_Wood26_N81", 1.0))
        low_p0_jobs.append((0.100, 0.2210, 0.1300, 1.0, 14, 81, 150.0))
        low_p0_keys.append(("B4_Wood26_L300", 1.0))
        low_p0_jobs.append((0.100, 0.2210, 0.1300, 1.0, 14, 81, 300.0))

        low_circ_out = dict(zip(low_circ_keys, pool.map(_w_coflasy, low_circ_jobs)))
        low_p0_out = dict(zip(low_p0_keys, pool.map(_w_lowdm2_phi0, low_p0_jobs)))

        print("  4c. Low-dm2 benchmarks (12 sampled points) + converged 2+1 coherent MSW (Ny=41, L150) on NH phi=0:")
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
                      f"2+1 MSW (N41): Rn4={r_msw['Rn4']:.4f}, meff4={r_msw['meff4']:.4f} eV (tr_err={r_msw['tr_err']:.1e})", flush=True)
                assert r_msw['meff4'] > MEFF_CHENG_MAX_DESI and r_msw['tr_err'] < 1e-13
        _, r_b4_n81 = low_p0_out[("B4_Wood26_N81", 1.0)]
        _, r_b4_l300 = low_p0_out[("B4_Wood26_L300", 1.0)]
        print(f"      Convergence check on tightest R2 point (B4_Wood26 A=1.0): L150/N41={low_p0_out[('B4_Wood26', 1.0)][1]['meff4']:.4f}, "
              f"L150/N81={r_b4_n81['meff4']:.4f}, L300/N81={r_b4_l300['meff4']:.4f} eV")
        assert r_b4_n81['meff4'] > MEFF_CHENG_MAX_DESI and r_b4_l300['meff4'] > MEFF_CHENG_MAX_DESI

        # ---------------------------------------------------------------------
        # SECTION 5: REGIME III — SCAN OF SAMPLED NON-ZERO L & OBLIQUE POINTS
        # ---------------------------------------------------------------------
        print(f"\n[SECTION 5] REGIME III: SCAN OF SAMPLED NON-ZERO TOTAL L & OBLIQUE POINTS (t={time.time()-T_START_GLOBAL:.1f}s)", flush=True)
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
        print(f"      ==> All 32 sampled oblique points: meff_s in [{min(all32_ms):.4f}, {max(all32_ms):.4f}] eV, "
              f"Yp(L>0) <= {max(all32_yp_pos):.4f}, Yp(L<0) >= {min(all32_yp_neg):.4f}, max L_err = {max(all32_lerr):.1e}")
        assert max(all32_yp_pos) < lbt_lo and min(all32_yp_neg) > lbt_hi

        # 5b: 5 sampled BBN-evading oblique & zero-vB states with converged Ny=41 (plus Ny=81/Lam=300 checks)
        ob_cases = [
            ("Oblique B1 (0,+0.05,+0.05)",  1.20,  0.02739, 0.02739, (0.00, 0.05, 0.05), 150.0, 41),
            ("Oblique B1 (0,+0.10,+0.10)",  1.20,  0.02739, 0.02739, (0.00, 0.10, 0.10), 150.0, 41),
            ("Zero-vB B1 (+0.05,-0.05,0)",  1.20,  0.02739, 0.02739, (0.05, -0.05, 0.00), 150.0, 41),
            ("Oblique B3 (0,+0.10,+0.10)",  0.191, 0.10210, 0.10210, (0.00, 0.10, 0.10), 150.0, 41),
            ("Oblique B4 (0,+0.10,+0.10)",  0.100, 0.22100, 0.13000, (0.00, 0.10, 0.10), 150.0, 41),
            ("Chk Obl B1 (0,+0.05,+0.05)",  1.20,  0.02739, 0.02739, (0.00, 0.05, 0.05), 300.0, 81),
            ("Chk ZvB B1 (+0.05,-0.05,0)",  1.20,  0.02739, 0.02739, (0.05, -0.05, 0.00), 300.0, 81),
        ]
        ob_out = list(pool.map(_w_2p1, [(dm2, ue, um, xv, None, None, None, None, lam, ny, (0.3, 2.5), 1e-5, 1e-7)
                                        for _, dm2, ue, um, xv, lam, ny in ob_cases]))
        print("  5b. Direct 2+1 (e,mu,s) coherent MSW QKE on 5 sampled BBN-evading oblique & zero-vB states (converged Ny=41 + L300/N81 checks):")
        for (lbl, _, _, _, _, lam, ny), r21 in zip(ob_cases, ob_out):
            print(f"      {lbl:28s} (L{int(lam)}/N{ny}): Rn4 = {r21['Rn4']:.4f}, meff4 = {r21['meff4']:.4f} eV (tr_err={r21['tr_err']:.1e})", flush=True)
            assert r21['meff4'] > 0.11 and r21['tr_err'] < 1e-13

    elapsed = time.time() - T_START_GLOBAL
    print("\n" + "=" * 88)
    print(f"ALL VALIDATIONS, CONVERGENCE CHECKS, FINE SCANS & SEQUENTIAL ASSERTIONS PASSED! (runtime = {elapsed:.1f} s)")
    print("=" * 88)

if __name__ == '__main__':
    main()
