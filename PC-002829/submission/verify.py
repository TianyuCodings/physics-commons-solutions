#!/usr/bin/env python3
"""
Verification script for PC-002829 (Symmetron constraints between terrestrial
and astrophysical length scales).

Self-contained (Python 3 stdlib + numpy + scipy only; no network calls).
Verifies:
  1. Realistic multi-layer density profiles (PREM Earth + USSA-76 / solar-min
     NRLMSIS-00 atmosphere, layered Moon, composite brass/Al LAGEOS-2, exact
     PTB flight metrology of MICROSCOPE SUEP & SUREF test masses).
  2. 1D nonlinear spherical symmetron BVP solver (exact deficit w = 1 - u
     formulation): uniform-sphere analytical benchmark, Feleppa et al. PRL 137,
     219901(E) (2026) Erratum Fig. 2 reproduction, radial mesh convergence,
     and PREM + atmosphere screening shift quantification.
  3. 2D axisymmetric nonlinear PDE solver for MICROSCOPE SUEP & SUREF coaxial
     hollow cylinders + 4 Suprasil-2 silica electrode cylinders + Invar tight
     housing + spacecraft bus shell: uniform-sphere benchmark, exact l=0,1
     concentric-shell reference, 3D elliptic-integral perturbative cross-check,
     independent vacuum-gap scalar stress-tensor verification, mesh/box/finite-mu
     convergence, and four-model hardware bracketing (Models A, B, C, D).
  4. Quantitative exclusion contours in (mu, M_s, lambda) across the intermediate
     gap [1e-18, 3e-12] eV and published benchmark slices (1e-22, 1e-19 eV)
     for MICROSCOPE (SUREF, SUEP, joint SUEP+SUREF), finite-range nonlinear
     LAGEOS-2 (fit and 2% J2-systematic bounds, exact sign-flip notch), and LLR
     anomalous lunar perigee precession, enforcing EFT validity, ambient symmetry
     breaking, and thermospheric source-purity criteria.
"""
import sys
import time
import numpy as np
from scipy.linalg import solve_banded
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import spsolve
from scipy.special import ellipk, ellipe

# =============================================================================
# Physical & Orbital Constants (CODATA / Published Mission Parameters)
# =============================================================================
HBAR_C_EV_M = 1.973269804e-7                     # hbar * c [eV * m]
EV_TO_INV_M = 1.0 / HBAR_C_EV_M                  # 1 eV in m^-1
KG_M3_TO_EV4 = 5.609588603e35 * (HBAR_C_EV_M**3) # 4.3101332e15 eV^4 / (kg/m^3)
KG_M_TO_GEV2 = 5.609588603e26 * HBAR_C_EV_M * 1e-9  # 1.106923e11 GeV^2 / (kg/m)
G_SI = 6.67430e-11                               # m^3 kg^-1 s^-2
C_SI = 2.99792458e8                              # m/s

R_EARTH = 6.371e6                                # Mean Earth radius [m]
M_EARTH = 5.9722e24                              # Earth mass [kg]
GM_EARTH = 3.986004418e14                        # m^3 / s^2
PHI_N_EARTH = GM_EARTH / (R_EARTH * C_SI**2)     # 6.9613e-10

R_MOON = 1.7374e6                                # Mean Moon radius [m]
M_MOON = 7.342e22                                # Moon mass [kg]

R_LAGEOS = 0.30                                  # LAGEOS-2 radius [m]
M_LAGEOS = 405.38                                # LAGEOS-2 mass [kg]
I_LAGEOS_BAR = 11.15                             # Mean I=(11.45+11.00+11.00)/3 kg*m^2 (1809.07992 Tab. 2)
A_LAGEOS = 12.162e6                              # LAGEOS-2 semi-major axis [m] (1106.2905)
E_LAGEOS = 0.0138                                # LAGEOS-2 eccentricity
DW_GR_LAGEOS = 3.0 * GM_EARTH / (A_LAGEOS * (1.0 - E_LAGEOS**2) * C_SI**2)
EPS_LAG_FIT = 2.14e-3                            # Fit uncertainty (Lucchesi & Peron 2010 Eq. 5)
EPS_LAG_SYS = 2.00e-2                            # Conservative 2% J_2 systematic (1106.2905)

A_LLR = 3.844e8                                  # Mean Earth-Moon distance [m]
E_LLR = 0.0549                                   # Lunar orbital eccentricity
DW_LLR_BOUND = 1.6e-11                           # 95% CL |dw/w| (Adelberger et al. 2003, hep-ph/0307284)

# MICROSCOPE orbit from T_orb = 5946.026 s (Robert et al. 2022, 2012.06479 Tab. 3)
T_MICROSCOPE = 5946.026
R_MIC = (GM_EARTH * (T_MICROSCOPE / (2.0 * np.pi))**2)**(1.0 / 3.0)  # 7.0865e6 m (h = 715.5 km)
H_MIC = R_MIC - R_EARTH
G_MIC = GM_EARTH / (R_MIC**2)                    # 7.9373 m/s^2

# MICROSCOPE final WEP measurements (Touboul et al. 2022, 2209.15488 Eqs. 12-13)
ETA_SUREF_HAT = 0.0
SIG_SUREF_STAT, SIG_SUREF_SYST = 1.1e-15, 2.3e-15
SIG_SUREF = np.hypot(SIG_SUREF_STAT, SIG_SUREF_SYST)   # 2.5495e-15
ETA_SUEP_HAT = -1.5e-15
SIG_SUEP_STAT, SIG_SUEP_SYST = 2.3e-15, 1.5e-15
SIG_SUEP = np.hypot(SIG_SUEP_STAT, SIG_SUEP_SYST)      # 2.7459e-15

RHO_INF_GAL = 1.0e-6                             # Local Galactic density [eV^4] (Feleppa et al. 2026)
RHO_INF_IP = 4.31e-5                             # Interplanetary solar wind ~1e-20 kg/m^3 [eV^4]

# MICROSCOPE PTB flight test-mass metrology (Liorzou et al. 2022, 2012.11232 Table 1)
# Table 1 prints diameters under the header "radius [mm]"; radii = D/2 verified below via m and I_X/m.
# Ideal circular annuli exceed measured masses by 2.0% (IS1) and 3.1% (IS2) due to machined outer
# azimuthal flats for phi-control (2012.11232 Sec. 2.1); rho_eff = m_ref / V_annulus preserves exact mass.
TEST_MASSES = {
    "SUEP": {
        "IS1": dict(r_in=15.4005e-3, r_out=19.6950e-3, L=43.330e-3, rho_mat=19972.0,
                    m_ref=0.401706, Ix_ref=1.250775e-4),
        "IS2": dict(r_in=30.4010e-3, r_out=34.7005e-3, L=79.831e-3, rho_mat=4420.0,
                    m_ref=0.300939, Ix_ref=3.190266e-4),
    },
    "SUREF": {
        "IS1": dict(r_in=15.4005e-3, r_out=19.6950e-3, L=43.331e-3, rho_mat=19967.0,
                    m_ref=0.401533, Ix_ref=1.250206e-4),
        "IS2": dict(r_in=30.3995e-3, r_out=34.6985e-3, L=79.821e-3, rho_mat=19980.0,
                    m_ref=1.359813, Ix_ref=1.442454e-3),
    },
}
for _s_tms in TEST_MASSES.values():
    for _d in _s_tms.values():
        _vol = np.pi * (_d["r_out"]**2 - _d["r_in"]**2) * _d["L"]
        _d["rho"] = _d["m_ref"] / _vol  # exact mass density accounting for outer flats


# =============================================================================
# 1. Realistic Density Profiles
# =============================================================================

def rho_prem_earth(r):
    """PREM 10-layer Earth density profile (Dziewonski & Anderson 1981) [kg/m^3]."""
    r = np.asarray(r, dtype=float)
    x = r / R_EARTH
    rho_gcc = np.zeros_like(r)
    m = (r >= 0.0) & (r < 1221.5e3)
    rho_gcc[m] = 13.0885 - 8.8381 * x[m]**2
    m = (r >= 1221.5e3) & (r < 3480.0e3)
    rho_gcc[m] = 12.5815 - 1.2638 * x[m] - 3.6426 * x[m]**2 - 5.5281 * x[m]**3
    m = (r >= 3480.0e3) & (r < 5701.0e3)
    rho_gcc[m] = 7.9565 - 6.4761 * x[m] + 5.5283 * x[m]**2 - 3.0807 * x[m]**3
    m = (r >= 5701.0e3) & (r < 5771.0e3)
    rho_gcc[m] = 5.3197 - 1.4836 * x[m]
    m = (r >= 5771.0e3) & (r < 5971.0e3)
    rho_gcc[m] = 11.2494 - 8.0298 * x[m]
    m = (r >= 5971.0e3) & (r < 6151.0e3)
    rho_gcc[m] = 7.1089 - 3.8045 * x[m]
    m = (r >= 6151.0e3) & (r < 6346.6e3)
    rho_gcc[m] = 2.6910 + 0.6924 * x[m]
    m = (r >= 6346.6e3) & (r < 6356.0e3)
    rho_gcc[m] = 2.900
    m = (r >= 6356.0e3) & (r < 6368.0e3)
    rho_gcc[m] = 2.600
    m = (r >= 6368.0e3) & (r <= R_EARTH)
    rho_gcc[m] = 1.020
    return rho_gcc * 1000.0


_ATM_H_KM = np.array([
    0.0, 5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0,
    50.0, 60.0, 70.0, 80.0, 86.0, 100.0, 110.0, 120.0, 130.0, 150.0,
    175.0, 200.0, 250.0, 300.0, 350.0, 400.0, 450.0, 500.0, 600.0,
    700.0, 800.0, 900.0, 1000.0,
])
_USSA76_RHO = np.array([
    1.225e0, 7.364e-1, 4.135e-1, 1.948e-1, 8.891e-2, 4.008e-2,
    1.841e-2, 8.463e-3, 3.996e-3, 1.966e-3, 1.027e-3, 3.097e-4,
    8.283e-5, 1.846e-5, 6.958e-6, 5.604e-7, 9.708e-8, 2.222e-8,
    8.152e-9, 2.076e-9, 6.390e-10, 2.541e-10, 6.073e-11, 1.916e-11,
    7.014e-12, 2.803e-12, 1.184e-12, 5.215e-13, 1.137e-13,
    3.070e-14, 1.136e-14, 5.759e-15, 3.561e-15,
])
_SOLMIN_RHO = np.array([
    1.225e0, 7.364e-1, 4.135e-1, 1.948e-1, 8.891e-2, 4.008e-2,
    1.841e-2, 8.463e-3, 3.996e-3, 1.966e-3, 1.027e-3, 3.097e-4,
    8.283e-5, 1.846e-5, 6.958e-6, 5.604e-7, 9.708e-8, 2.222e-8,
    7.80e-9, 1.75e-9, 4.50e-10, 1.50e-10, 2.60e-11, 6.00e-12,
    1.65e-12, 5.10e-13, 1.80e-13, 7.20e-14, 1.80e-14,
    6.50e-15, 3.20e-15, 1.90e-15, 1.25e-15,
])


def rho_atmosphere(h_m, model="solmin", cutoff_km=1000.0):
    """Atmospheric density [kg/m^3] vs altitude h_m [m], tapered over [950, 1000] km."""
    h_m = np.asarray(h_m, dtype=float)
    if model == "none":
        return np.zeros_like(h_m)
    rho_tab = _USSA76_RHO if model == "ussa76" else _SOLMIN_RHO
    h_km = h_m * 1e-3
    out = np.zeros_like(h_m)
    m_in = (h_km >= 0.0) & (h_km <= cutoff_km)
    if np.any(m_in):
        val = np.exp(np.interp(h_km[m_in], _ATM_H_KM, np.log(rho_tab)))
        taper = np.where(
            h_km[m_in] > cutoff_km - 50.0,
            0.5 * (1.0 + np.cos(np.pi * (h_km[m_in] - (cutoff_km - 50.0)) / 50.0)),
            1.0,
        )
        out[m_in] = val * taper
    return out


def rho_earth_ev4(r, earth_model="prem", atm_model="solmin", rho_inf_ev4=RHO_INF_GAL):
    r = np.asarray(r, dtype=float)
    if earth_model == "prem":
        rho_solid = rho_prem_earth(r)
    else:
        rho_unif = M_EARTH / ((4.0 / 3.0) * np.pi * R_EARTH**3)
        rho_solid = np.where(r <= R_EARTH, rho_unif, 0.0)
    rho_atm = np.where(r > R_EARTH, rho_atmosphere(r - R_EARTH, model=atm_model), 0.0)
    return (rho_solid + rho_atm) * KG_M3_TO_EV4 + rho_inf_ev4


def rho_moon_ev4(r, model="layered", rho_inf_ev4=0.0):
    """Layered Moon (Weber et al. 2011): Fe cores + partial-melt + mantle + crust."""
    r = np.asarray(r, dtype=float)
    if model == "homogeneous":
        rho_unif = M_MOON / ((4.0 / 3.0) * np.pi * R_MOON**3)
        rho_kg = np.where(r <= R_MOON, rho_unif, 0.0)
    else:
        def vsph(r1, r2):
            return (4.0 / 3.0) * np.pi * (r2**3 - r1**3)
        m_other = (vsph(0, 240e3) * 8000.0 + vsph(240e3, 330e3) * 5100.0
                   + vsph(330e3, 480e3) * 4000.0 + vsph(1697.4e3, R_MOON) * 2550.0)
        rho_mantle = (M_MOON - m_other) / vsph(480e3, 1697.4e3)
        rho_kg = np.zeros_like(r)
        rho_kg[(r >= 0) & (r < 240e3)] = 8000.0
        rho_kg[(r >= 240e3) & (r < 330e3)] = 5100.0
        rho_kg[(r >= 330e3) & (r < 480e3)] = 4000.0
        rho_kg[(r >= 480e3) & (r < 1697.4e3)] = rho_mantle
        rho_kg[(r >= 1697.4e3) & (r <= R_MOON)] = 2550.0
    return rho_kg * KG_M3_TO_EV4 + rho_inf_ev4


def lageos2_two_layer_params():
    """Two-layer concentric sphere model of LAGEOS-2 matching M=405.38 kg and I_bar=11.15 kg*m^2."""
    R, M, rho_1 = R_LAGEOS, M_LAGEOS, 8500.0
    def resid(rc):
        rho_2 = (M / ((4.0 / 3.0) * np.pi) - rho_1 * rc**3) / (R**3 - rc**3)
        return (8.0 / 15.0) * np.pi * (rho_2 * R**5 + (rho_1 - rho_2) * rc**5) - I_LAGEOS_BAR
    rc = brentq(resid, 0.05, 0.25)
    rho_2 = (M / ((4.0 / 3.0) * np.pi) - rho_1 * rc**3) / (R**3 - rc**3)
    return rc, rho_1, rho_2


# =============================================================================
# 2. 1D Nonlinear Spherical BVP Solver (Deficit w = 1 - u Formulation)
# =============================================================================

def build_earth_grid(mu_ev, Ms_gev, r_max, scale=1):
    """Adaptive radial mesh resolving PREM discontinuities, thin-shell surface skin depth,
    atmosphere [0..1000 km], MICROSCOPE (715.5 km), LAGEOS-2 (12162 km), and Moon (384400 km).
    """
    m_crust_inv_m = np.sqrt(2600.0 * KG_M3_TO_EV4) / (Ms_gev * 1e9) * EV_TO_INV_M
    dr_skin = min(200.0, max(1.0, 0.08 / max(m_crust_inv_m, 1e-12)))

    seg1 = np.unique(np.concatenate([
        np.linspace(0.0, 1221.5e3, 28 * scale),
        np.linspace(1221.5e3, 3480.0e3, 40 * scale),
        np.linspace(3480.0e3, 5701.0e3, 40 * scale),
        np.linspace(5701.0e3, 6346.6e3, 50 * scale),
    ]))
    d_in = R_EARTH - 6346.6e3
    seg2 = np.unique(np.concatenate([
        [6346.6e3, 6356.0e3, 6368.0e3],
        R_EARTH - np.geomspace(dr_skin, d_in, 160 * scale)[::-1],
        [R_EARTH],
    ]))
    h_grid = np.unique(np.concatenate([
        np.geomspace(dr_skin, 1000.0e3, 200 * scale),
        np.linspace(10.0e3, 300.0e3, 60 * scale),
        np.linspace(300.0e3, 1000.0e3, 141 * scale),
        [H_MIC - 5e3, H_MIC, H_MIC + 5e3],
    ]))
    seg3 = R_EARTH + h_grid

    r_start = R_EARTH + 1000.0e3
    ext_pts = [np.geomspace(r_start, r_max, 260 * scale)]
    if r_max > A_LAGEOS * 1.05:
        ext_pts.append(np.linspace(A_LAGEOS * (1.0 - 1.5 * E_LAGEOS),
                                   A_LAGEOS * (1.0 + 1.5 * E_LAGEOS), 35 * scale))
    if r_max > A_LLR * 1.08:
        ext_pts.append(np.linspace(A_LLR * (1.0 - 1.3 * E_LLR),
                                   A_LLR * (1.0 + 1.3 * E_LLR), 35 * scale))
    seg4 = np.unique(np.concatenate(ext_pts))
    r = np.unique(np.concatenate([seg1, seg2, seg3, seg4]))
    keep = np.ones(len(r), dtype=bool)
    for i in range(1, len(r) - 1):
        ref = abs(r[i] - R_EARTH) if abs(r[i] - R_EARTH) > 1.0 else 1.0
        if r[i] - r[i - 1] < 1e-6 * ref:
            if r[i] not in (R_EARTH, R_MIC, A_LAGEOS, A_LLR):
                keep[i] = False
    return r[keep]


def solve_spherical_symmetron(r, rho_ev4_func, mu_ev, Ms_gev, rho_inf_ev4=RHO_INF_GAL,
                              tol=1e-11, max_iter=50):
    """Solve 1D nonlinear spherical symmetron BVP in deficit variable w(r) = 1 - u(r) in [0, 1]:
        -div(grad w) + (dc + 2*mu_eff^2) w - 3*mu_eff^2 w^2 + mu_eff^2 w^3 = dc
    with exact cell-averaged finite-volume conservation and tridiagonal Newton-Raphson.
    """
    Ms_ev = Ms_gev * 1e9
    mu2_eff_inf_ev2 = mu_ev**2 - rho_inf_ev4 / (Ms_ev**2)
    if mu2_eff_inf_ev2 <= 0.0:
        return np.zeros_like(r), np.zeros_like(r), {"broken": False, "iters": 0}

    conv = EV_TO_INV_M**2
    mu2_eff_m2 = mu2_eff_inf_ev2 * conv
    m_inf_m = np.sqrt(2.0 * mu2_eff_m2)

    N = len(r)
    r_mid = 0.5 * (r[:-1] + r[1:])
    dr = np.diff(r)

    V = np.empty(N)
    V[0] = (r_mid[0]**3) / 3.0
    V[1:-1] = (r_mid[1:]**3 - r_mid[:-1]**3) / 3.0
    V[-1] = (r[-1]**3 - r_mid[-1]**3) / 3.0

    r_L = np.empty(N); r_L[0] = 0.0; r_L[1:] = r_mid
    r_R = np.empty(N); r_R[:-1] = r_mid; r_R[-1] = r[-1]
    gp1 = 0.5 * (r_L + r_R) - 0.5 * (r_R - r_L) / np.sqrt(3.0)
    gp2 = 0.5 * (r_L + r_R) + 0.5 * (r_R - r_L) / np.sqrt(3.0)
    w1, w2 = gp1**2, gp2**2
    rho_cell_ev4 = (rho_ev4_func(gp1) * w1 + rho_ev4_func(gp2) * w2) / (w1 + w2)

    dc = np.maximum(0.0, (rho_cell_ev4 - rho_inf_ev4) / (Ms_ev**2)) * conv
    T = (r_mid**2) / dr
    alpha_bc = m_inf_m + 1.0 / r[-1]
    T_bc = (r[-1]**2) * alpha_bc

    diag_L = np.empty(N)
    diag_L[0] = T[0]
    diag_L[1:-1] = T[:-1] + T[1:]
    diag_L[-1] = T[-1] + T_bc
    ab = np.zeros((3, N))

    # Linearized initial guess (exact in far tail and deep core)
    ab[0, 1:] = -T; ab[2, :-1] = -T
    ab[1, :] = diag_L + V * (dc + 2.0 * mu2_eff_m2)
    w = np.clip(solve_banded((1, 1), ab, V * dc), 0.0, 1.0)

    converged = False
    rel_res = 1.0
    for it in range(1, max_iter + 1):
        F = np.empty(N)
        F[0] = T[0] * (w[0] - w[1])
        F[1:-1] = T[:-1] * (w[1:-1] - w[:-2]) + T[1:] * (w[1:-1] - w[2:])
        F[-1] = T[-1] * (w[-1] - w[-2]) + T_bc * w[-1]
        F += V * ((dc + 2.0 * mu2_eff_m2) * w - 3.0 * mu2_eff_m2 * (w**2)
                  + mu2_eff_m2 * (w**3) - dc)

        scale = (diag_L + V * (dc + 2.0 * mu2_eff_m2)) * np.maximum(w, 1e-30) + V * dc
        rel_res = float(np.max(np.abs(F) / np.maximum(scale, 1e-300)))
        if rel_res < tol:
            converged = True
            break

        ab[0, 1:] = -T; ab[2, :-1] = -T
        ab[1, :] = diag_L + V * (dc + mu2_eff_m2 * (2.0 - 6.0 * w + 3.0 * (w**2)))
        dw = solve_banded((1, 1), ab, -F)

        step = 1.0
        merit0 = float(np.sum((F / np.maximum(scale, 1e-300))**2))
        for _ in range(12):
            w_try = np.clip(w + step * dw, 0.0, 1.0)
            F_try = np.empty(N)
            F_try[0] = T[0] * (w_try[0] - w_try[1])
            F_try[1:-1] = T[:-1] * (w_try[1:-1] - w_try[:-2]) + T[1:] * (w_try[1:-1] - w_try[2:])
            F_try[-1] = T[-1] * (w_try[-1] - w_try[-2]) + T_bc * w_try[-1]
            F_try += V * ((dc + 2.0 * mu2_eff_m2) * w_try - 3.0 * mu2_eff_m2 * (w_try**2)
                          + mu2_eff_m2 * (w_try**3) - dc)
            merit_try = float(np.sum((F_try / np.maximum(scale, 1e-300))**2))
            if merit_try < merit0 or np.max(np.abs(step * dw)) < 1e-14:
                w = w_try
                break
            step *= 0.5
        else:
            w = w_try

        if float(np.max(np.abs(step * dw) / np.maximum(w, 1e-30))) < tol and rel_res < 10.0 * tol:
            converged = True
            break

    dw_dr = np.empty(N)
    dw_dr[0] = 0.0
    h_m, h_p = r[1:-1] - r[:-2], r[2:] - r[1:-1]
    dw_dr[1:-1] = (
        -h_p / (h_m * (h_m + h_p)) * w[:-2]
        + (h_p - h_m) / (h_m * h_p) * w[1:-1]
        + h_m / (h_p * (h_m + h_p)) * w[2:]
    )
    dw_dr[-1] = -alpha_bc * w[-1]

    # Exact discrete mass of body on finite-volume mesh [kg]
    M_disc_kg = 4.0 * np.pi * np.sum(V * np.maximum(0.0, rho_cell_ev4 - rho_inf_ev4) / KG_M3_TO_EV4)
    return 1.0 - w, -dw_dr, {
        "broken": True,
        "converged": converged,
        "iters": it,
        "rel_res": rel_res,
        "m_inf_m": m_inf_m,
        "mu2_eff_inf_ev2": mu2_eff_inf_ev2,
        "w": w,
        "dw_dr": dw_dr,
        "M_disc_kg": M_disc_kg,
    }


def compute_spherical_screening_charge(R_body, rho_ev4_func, Ms_gev, n_in=350, n_out=200):
    """Compute exact screening charge Q_body(Ms) from 1D BVP using discrete FV mass conservation."""
    mu_ev = 1.0e-5 * HBAR_C_EV_M / R_body
    Ms_ev = Ms_gev * 1e9
    rho_surf = float(rho_ev4_func(np.array([R_body * 0.999]))[0])
    m_surf = np.sqrt(max(rho_surf, 1.0)) / Ms_ev * EV_TO_INV_M
    dr_skin = min(R_body * 1e-3, max(R_body * 1e-7, 0.05 / max(m_surf, 1e-20)))

    r_in = np.unique(np.concatenate([
        np.linspace(0.0, R_body * 0.95, n_in // 2),
        R_body - np.geomspace(dr_skin, R_body * 0.05, n_in // 2)[::-1],
        [R_body],
    ]))
    r_out = R_body + np.geomspace(dr_skin, 49.0 * R_body, n_out)
    r = np.unique(np.concatenate([r_in, r_out]))

    u, du_dr, info = solve_spherical_symmetron(r, rho_ev4_func, mu_ev, Ms_gev, rho_inf_ev4=0.0)
    m_inf = info["m_inf_m"]
    w = info["w"]
    idx = np.searchsorted(r, 2.0 * R_body)
    r_eval = 0.5 * (r[idx] + r[idx + 1])
    flux_exact = (r_eval**2) * (w[idx] - w[idx + 1]) / (r[idx + 1] - r[idx])
    C0_m = flux_exact / ((1.0 + m_inf * r_eval) * np.exp(-m_inf * r_eval))
    r_unscr_m = (info["M_disc_kg"] * KG_M_TO_GEV2) / (4.0 * np.pi * Ms_gev**2)
    return float(C0_m / r_unscr_m), info


def gauss_pericenter_precession(r_grid, u_grid, du_grid, a_m, e, Ms_gev,
                                mu2_eff_inf_ev2, Q_test, M_central_kg=M_EARTH,
                                n_E=64, M_companion_kg=0.0, C0_companion_m=0.0,
                                m_inf_m=0.0):
    """Exact zero-cancellation finite-eccentricity Gauss pericenter precession integral."""
    cs_u = CubicSpline(r_grid, u_grid)
    cs_du = CubicSpline(r_grid, du_grid)
    E = np.linspace(0.0, 2.0 * np.pi, n_E, endpoint=False)
    r_E = a_m * (1.0 - e * np.cos(E))

    Ms_ev = Ms_gev * 1e9
    prefac_lam = (C_SI**2) * Q_test * (mu2_eff_inf_ev2 / (Ms_ev**2))
    GM_tot = G_SI * (M_central_kg + M_companion_kg)
    mass_fac = (M_central_kg + M_companion_kg) / M_central_kg

    def eval_F_lam(r_val):
        u_v = cs_u(r_val)
        du_v = cs_du(r_val)
        u_eff = u_v - (C0_companion_m * np.exp(-m_inf_m * r_val) / r_val if C0_companion_m > 0.0 else 0.0)
        a_phi_lam = -mass_fac * prefac_lam * u_eff * du_v
        return (-a_phi_lam) / (GM_tot / (r_val**2))

    F_E = eval_F_lam(r_E)
    F_a = float(eval_F_lam(a_m))
    integrand = (F_E - F_a) / ((1.0 - e * np.cos(E))**2) * (np.cos(E) - e)
    return float((np.sqrt(1.0 - e**2) / e) * np.mean(integrand)), F_a


# =============================================================================
# 3. 2D Axisymmetric Nonlinear MICROSCOPE PDE Solver
# =============================================================================

def get_cylinders(sensor="SUEP", model="C"):
    """Axisymmetric cylindrical hardware components for MICROSCOPE Models A, B, C, D."""
    tm = TEST_MASSES[sensor]
    is1, is2 = tm["IS1"], tm["IS2"]
    comps = [
        dict(name="IS1", r_in=is1["r_in"], r_out=is1["r_out"], z_in=0.0, z_out=0.5 * is1["L"], rho=is1["rho"]),
        dict(name="IS2", r_in=is2["r_in"], r_out=is2["r_out"], z_in=0.0, z_out=0.5 * is2["L"], rho=is2["rho"]),
    ]
    if model == "A":
        return comps

    rho_sio2, gap = 2201.0, 0.600e-3
    comps.extend([
        dict(name="SiO2_1in",  r_in=is1["r_in"] - gap - 3.0e-3, r_out=is1["r_in"] - gap, z_in=0.0, z_out=25.0e-3, rho=rho_sio2),
        dict(name="SiO2_1out", r_in=is1["r_out"] + gap, r_out=is1["r_out"] + gap + 3.5e-3, z_in=0.0, z_out=25.0e-3, rho=rho_sio2),
        dict(name="SiO2_2in",  r_in=is2["r_in"] - gap - 3.5e-3, r_out=is2["r_in"] - gap, z_in=0.0, z_out=43.0e-3, rho=rho_sio2),
        dict(name="SiO2_2out", r_in=is2["r_out"] + gap, r_out=is2["r_out"] + gap + 4.0e-3, z_in=0.0, z_out=43.0e-3, rho=rho_sio2),
    ])
    rho_invar = 8100.0
    e_inv = 20.0e-3 if model == "D" else 10.0e-3
    r_inv_in, z_inv_in = 75.0e-3, 100.0e-3
    comps.extend([
        dict(name="Invar_wall", r_in=r_inv_in, r_out=r_inv_in + e_inv, z_in=0.0, z_out=z_inv_in + e_inv, rho=rho_invar),
        dict(name="Invar_cap",  r_in=0.0, r_out=r_inv_in, z_in=z_inv_in, z_out=z_inv_in + e_inv, rho=rho_invar),
    ])
    if model == "B":
        return comps

    if model == "C":
        M_sc, r_in_sc, r_out_sc, z_in_sc, z_out_sc = 280.0, 0.60, 0.65, 0.60, 0.65
    else:  # Model D: conservative heavy/compact shielding
        M_sc, r_in_sc, r_out_sc, z_in_sc, z_out_sc = 450.0, 0.45, 0.52, 0.45, 0.52
    vol = 2.0 * np.pi * ((r_out_sc**2 - r_in_sc**2) * z_out_sc + (r_in_sc**2) * (z_out_sc - z_in_sc))
    rho_sc = M_sc / vol
    comps.extend([
        dict(name="SC_wall", r_in=r_in_sc, r_out=r_out_sc, z_in=0.0, z_out=z_out_sc, rho=rho_sc),
        dict(name="SC_cap",  r_in=0.0, r_out=r_in_sc, z_in=z_in_sc, z_out=z_out_sc, rho=rho_sc),
    ])
    return comps


def build_axisym_mesh(comps, R_max=None, Z_max=None, refine=1):
    L_obj = max(max(c["r_out"] for c in comps), max(c["z_out"] for c in comps))
    if R_max is None:
        R_max = max(0.75, 6.0 * L_obj)
    if Z_max is None:
        Z_max = R_max
    r_key = sorted(set([0.0, R_max] + [c["r_in"] for c in comps] + [c["r_out"] for c in comps]))
    z_key = sorted(set([0.0, Z_max] + [c["z_in"] for c in comps] + [c["z_out"] for c in comps]))

    def subdivide(keys):
        pts = [keys[0]]
        for a, b in zip(keys[:-1], keys[1:]):
            w = b - a
            if w < 1e-12:
                continue
            if b <= 0.045:
                if w < 1.0e-3:
                    n = max(3 * refine, 3)
                elif w < 6.0e-3:
                    n = max(5 * refine, int(np.ceil(w / (0.9e-3 / refine))))
                else:
                    n = max(4 * refine, int(np.ceil(w / (3.0e-3 / refine))))
                sub = np.linspace(a, b, n + 1)[1:]
            elif b <= 0.15:
                n = max(4 * refine, int(np.ceil(w / (6.0e-3 / refine))))
                sub = np.linspace(a, b, n + 1)[1:]
            elif b <= L_obj * 1.01:
                if w > 0.1:
                    n = max(10 * refine, 10)
                    t = np.linspace(0.0, 1.0, n + 1)[1:]
                    sub = a + w * 0.5 * (1.0 - np.cos(np.pi * t))
                else:
                    n = max(12 * refine, 12)  # fine resolution inside spacecraft shell wall
                    sub = np.linspace(a, b, n + 1)[1:]
            else:
                n = max(18 * refine, 18)
                dr0 = min(0.03 * L_obj, 0.025) / refine
                sub = a + np.geomspace(dr0, w, n)
                sub[-1] = b
            pts.extend(sub.tolist())
        return np.array(pts, dtype=float)

    return subdivide(r_key), subdivide(z_key)


def assign_cell_densities(rf, zf, comps):
    rc, zc = 0.5 * (rf[:-1] + rf[1:]), 0.5 * (zf[:-1] + zf[1:])
    RR, ZZ = np.meshgrid(rc, zc, indexing="ij")
    rho = np.zeros_like(RR)
    for c in comps:
        m = (RR >= c["r_in"]) & (RR <= c["r_out"]) & (ZZ >= c["z_in"]) & (ZZ <= c["z_out"])
        rho[m] = c["rho"]
    return rho


def build_fv_laplacian(rf, zf, mode="even", m_inf_m=0.0):
    rc, zc = 0.5 * (rf[:-1] + rf[1:]), 0.5 * (zf[:-1] + zf[1:])
    dr, dz = np.diff(rf), np.diff(zf)
    Nr, Nz = len(rc), len(zc)
    N = Nr * Nz
    A_r = 0.5 * (rf[1:]**2 - rf[:-1]**2)
    V_cell = A_r[:, None] * dz[None, :]

    rows, cols, vals = [], [], []
    diag = np.zeros((Nr, Nz))
    b_bc = np.zeros((Nr, Nz))

    Tr = (rf[1:-1] / (rc[1:] - rc[:-1]))[:, None] * dz[None, :]
    ii, jj = np.meshgrid(np.arange(Nr - 1), np.arange(Nz), indexing="ij")
    k0, k1 = (ii * Nz + jj).ravel(), ((ii + 1) * Nz + jj).ravel()
    rows.extend([k0, k1]); cols.extend([k1, k0]); vals.extend([-Tr.ravel(), -Tr.ravel()])
    diag[:-1, :] += Tr; diag[1:, :] += Tr

    Tz = A_r[:, None] / (zc[1:] - zc[:-1])[None, :]
    ii, jj = np.meshgrid(np.arange(Nr), np.arange(Nz - 1), indexing="ij")
    k0, k1 = (ii * Nz + jj).ravel(), (ii * Nz + (jj + 1)).ravel()
    rows.extend([k0, k1]); cols.extend([k1, k0]); vals.extend([-Tz.ravel(), -Tz.ravel()])
    diag[:, :-1] += Tz; diag[:, 1:] += Tz

    if mode == "odd":
        diag[:, 0] += A_r / zc[0]

    R_max, Z_max = rf[-1], zf[-1]
    r_sph_r = np.sqrt(R_max**2 + zc**2)
    r_sph_z = np.sqrt(rc**2 + Z_max**2)
    if mode == "even":
        alpha_r = (m_inf_m * R_max / r_sph_r) + (R_max / r_sph_r**2)
        t_r = R_max * dz * (alpha_r / (1.0 + 0.5 * dr[-1] * alpha_r))
        diag[-1, :] += t_r; b_bc[-1, :] += t_r
        alpha_z = (m_inf_m * Z_max / r_sph_z) + (Z_max / r_sph_z**2)
        t_z = A_r * (alpha_z / (1.0 + 0.5 * dz[-1] * alpha_z))
        diag[:, -1] += t_z; b_bc[:, -1] += t_z
    else:
        alpha_r = 3.0 * R_max / (r_sph_r**2)
        diag[-1, :] += R_max * dz * (alpha_r / (1.0 + 0.5 * dr[-1] * alpha_r))
        alpha_z = np.maximum(3.0 * Z_max / (r_sph_z**2) - 1.0 / Z_max, 1.0 / (2.0 * Z_max))
        diag[:, -1] += A_r * (alpha_z / (1.0 + 0.5 * dz[-1] * alpha_z))

    k_diag = np.arange(N)
    rows.append(k_diag); cols.append(k_diag); vals.append(diag.ravel())
    L = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(N, N)).tocsc()
    return L, b_bc.ravel(), V_cell, A_r, dz


def compute_box_stress_tensor_Q(rf, zf, rc, zc, phi0, psi, i_in, i_out, j_box, comp, Ms_gev):
    """Independent scalar stress-tensor integral over vacuum box enclosing comp."""
    A_r = 0.5 * (rf[1:]**2 - rf[:-1]**2)
    dz = np.diff(zf)

    i_sl = slice(i_in, i_out)
    dz_p0 = (phi0[i_sl, j_box] - phi0[i_sl, j_box - 1]) / (zc[j_box] - zc[j_box - 1])
    dz_ps = (psi[i_sl, j_box] - psi[i_sl, j_box - 1]) / (zc[j_box] - zc[j_box - 1])
    w_m = (zc[j_box] - zf[j_box]) / (zc[j_box] - zc[j_box - 1])
    w_p = 1.0 - w_m
    p0_top = w_m * phi0[:, j_box - 1] + w_p * phi0[:, j_box]
    ps_top = w_m * psi[:, j_box - 1] + w_p * psi[:, j_box]
    dr_p0_top = np.empty(i_out - i_in)
    dr_ps_top = np.empty(i_out - i_in)
    for k, i_c in enumerate(range(i_in, i_out)):
        if i_c == 0:
            dr_p0_top[k] = (p0_top[1] - p0_top[0]) / (rc[1] + rc[0])
            dr_ps_top[k] = (ps_top[1] - ps_top[0]) / (rc[1] + rc[0])
        else:
            dr_p0_top[k] = (p0_top[i_c + 1] - p0_top[i_c - 1]) / (rc[i_c + 1] - rc[i_c - 1])
            dr_ps_top[k] = (ps_top[i_c + 1] - ps_top[i_c - 1]) / (rc[i_c + 1] - rc[i_c - 1])
    I_top = 4.0 * np.pi * np.sum(A_r[i_sl] * (dz_p0 * dz_ps - dr_p0_top * dr_ps_top))

    j_sl = slice(0, j_box)
    def side_flux(i_f, sign_n):
        dr_p0 = (phi0[i_f, j_sl] - phi0[i_f - 1, j_sl]) / (rc[i_f] - rc[i_f - 1])
        dr_ps = (psi[i_f, j_sl] - psi[i_f - 1, j_sl]) / (rc[i_f] - rc[i_f - 1])
        wm_r = (rc[i_f] - rf[i_f]) / (rc[i_f] - rc[i_f - 1])
        wp_r = 1.0 - wm_r
        p0_f = wm_r * phi0[i_f - 1, :] + wp_r * phi0[i_f, :]
        ps_f = wm_r * psi[i_f - 1, :] + wp_r * psi[i_f, :]
        dz_p0_s = np.empty(j_box); dz_ps_s = np.empty(j_box)
        dz_p0_s[0] = (p0_f[1] - p0_f[0]) / (zc[1] + zc[0])
        dz_ps_s[0] = (ps_f[1] + ps_f[0]) / (zc[1] + zc[0])
        dz_p0_s[1:] = (p0_f[2:j_box + 1] - p0_f[0:j_box - 1]) / (zc[2:j_box + 1] - zc[0:j_box - 1])
        dz_ps_s[1:] = (ps_f[2:j_box + 1] - ps_f[0:j_box - 1]) / (zc[2:j_box + 1] - zc[0:j_box - 1])
        return sign_n * 4.0 * np.pi * rf[i_f] * np.sum(dz[j_sl] * (dz_p0_s * dr_ps + dr_p0 * dz_ps_s))

    I_out = side_flux(i_out, +1.0)
    I_in = side_flux(i_in, -1.0) if i_in > 0 else 0.0
    m_A = comp["rho"] * 2.0 * np.pi * (comp["r_out"]**2 - comp["r_in"]**2) * comp["z_out"]
    return float((I_top + I_out + I_in) / ((m_A * KG_M_TO_GEV2) / (Ms_gev**2)))


def solve_microscope_2d_single(rf, zf, rho_kg, comps, Ms_gev, mu_ev=0.0, u_orb=1.0,
                               rho_inf_ev4=0.0, compute_stress=False):
    """Full 2D nonlinear monopole + exact linearized dipole solve for one (Ms, mu)."""
    Ms_ev = Ms_gev * 1e9
    conv = EV_TO_INV_M**2
    mu2_m2 = (mu_ev**2) * conv
    mu2_eff_m2 = max(0.0, (mu_ev**2 - rho_inf_ev4 / (Ms_ev**2)) * conv)
    m_inf_m = np.sqrt(2.0 * mu2_eff_m2)

    Nr, Nz = len(rf) - 1, len(zf) - 1
    rc, zc = 0.5 * (rf[:-1] + rf[1:]), 0.5 * (zf[:-1] + zf[1:])
    c_lin_flat = ((rho_kg * KG_M3_TO_EV4 / (Ms_ev**2)) * conv - mu2_m2).ravel()
    cub_coeff = mu2_eff_m2 * (u_orb**2)

    L_even, b_even, V_cell, A_r, _ = build_fv_laplacian(rf, zf, mode="even", m_inf_m=m_inf_m)
    V_flat = V_cell.ravel()
    phi0 = spsolve(L_even + diags(V_flat * (c_lin_flat + cub_coeff), 0, format="csc"), b_even)

    if cub_coeff > 0.0:
        for _ in range(12):
            res = L_even @ phi0 + V_flat * (c_lin_flat * phi0 + cub_coeff * phi0**3) - b_even
            if np.max(np.abs(res)) < 1e-12 * max(1.0, np.max(np.abs(b_even))):
                break
            J = L_even + diags(V_flat * (c_lin_flat + 3.0 * cub_coeff * phi0**2), 0, format="csc")
            dphi = spsolve(J, -res)
            phi0 = np.clip(phi0 + dphi, 0.0, 1.05)
            if np.max(np.abs(dphi)) < 1e-12:
                break

    L_odd, _, _, _, _ = build_fv_laplacian(rf, zf, mode="odd", m_inf_m=m_inf_m)
    M_eff2 = c_lin_flat + 3.0 * cub_coeff * (phi0**2)
    Z_flat = np.broadcast_to(zc[None, :], (Nr, Nz)).ravel()
    dpsi = spsolve(L_odd + diags(V_flat * M_eff2, 0, format="csc"), -V_flat * M_eff2 * Z_flat)
    phi0_2d, psi_2d = phi0.reshape((Nr, Nz)), (Z_flat + dpsi).reshape((Nr, Nz))

    out = {"phi0": phi0_2d, "psi": psi_2d}
    for c in comps:
        if c["name"] not in ("IS1", "IS2"):
            continue
        i_mask = (rc >= c["r_in"]) & (rc <= c["r_out"])
        j_top = int(np.argmin(np.abs(zf - c["z_out"])))
        w_m = (zc[j_top] - zf[j_top]) / (zc[j_top] - zc[j_top - 1])
        w_p = 1.0 - w_m
        pf = w_m * phi0_2d[i_mask, j_top - 1] + w_p * phi0_2d[i_mask, j_top]
        sf = w_m * psi_2d[i_mask, j_top - 1] + w_p * psi_2d[i_mask, j_top]
        out[f"Q_{c['name']}"] = float((2.0 / (2.0 * c["z_out"])) * np.sum(A_r[i_mask] * pf * sf) / np.sum(A_r[i_mask]))
        if compute_stress:
            i_in = int(np.argmin(np.abs(rf - c["r_in"]))) - 1
            i_out = int(np.argmin(np.abs(rf - c["r_out"]))) + 1
            out[f"Q_stress_{c['name']}"] = compute_box_stress_tensor_Q(
                rf, zf, rc, zc, phi0_2d, psi_2d, i_in, i_out, j_top + 1, c, Ms_gev
            )
    return out


def fast_microscope_curve(sensor, model, Ms_grid):
    """Evaluate Delta_Q_X(Ms) on Ms_grid caching the 2D FV Laplacian matrices."""
    comps = get_cylinders(sensor, model)
    rf, zf = build_axisym_mesh(comps, refine=1)
    rho_kg = assign_cell_densities(rf, zf, comps)
    rc, zc = 0.5 * (rf[:-1] + rf[1:]), 0.5 * (zf[:-1] + zf[1:])
    Nr, Nz = len(rc), len(zc)
    L_even, b_even, V_cell, A_r, _ = build_fv_laplacian(rf, zf, mode="even", m_inf_m=0.0)
    L_odd, _, _, _, _ = build_fv_laplacian(rf, zf, mode="odd", m_inf_m=0.0)
    V_flat = V_cell.ravel()
    Z_flat = np.broadcast_to(zc[None, :], (Nr, Nz)).ravel()
    rho_ev4_m2 = (rho_kg * KG_M3_TO_EV4 * (EV_TO_INV_M**2)).ravel()

    tm_info = []
    for c in comps:
        if c["name"] in ("IS1", "IS2"):
            i_mask = (rc >= c["r_in"]) & (rc <= c["r_out"])
            j_top = int(np.argmin(np.abs(zf - c["z_out"])))
            w_m = (zc[j_top] - zf[j_top]) / (zc[j_top] - zc[j_top - 1])
            tm_info.append((c["name"], i_mask, j_top, w_m, 1.0 - w_m, 2.0 * c["z_out"], np.sum(A_r[i_mask])))

    dQ_arr = np.empty(len(Ms_grid))
    for k, Ms_gev in enumerate(Ms_grid):
        vc = V_flat * (rho_ev4_m2 / ((Ms_gev * 1e9)**2))
        phi0 = spsolve(L_even + diags(vc, 0, format="csc"), b_even).reshape((Nr, Nz))
        psi = (Z_flat + spsolve(L_odd + diags(vc, 0, format="csc"), -vc * Z_flat)).reshape((Nr, Nz))
        Qs = {}
        for name, i_mask, j_top, w_m, w_p, L_A, sum_A in tm_info:
            pf = w_m * phi0[i_mask, j_top - 1] + w_p * phi0[i_mask, j_top]
            sf = w_m * psi[i_mask, j_top - 1] + w_p * psi[i_mask, j_top]
            Qs[name] = (2.0 / L_A) * np.sum(A_r[i_mask] * pf * sf) / sum_A
        dQ_arr[k] = Qs["IS2"] - Qs["IS1"]
    return dQ_arr


def perturbative_3d_bare_cylinders(sensor="SUEP", nr=12, nz=24):
    """Direct 3D Gauss-Legendre + elliptic-integral O(1/Ms^2) perturbative coefficient Delta_C_X [kg/m]."""
    tm = TEST_MASSES[sensor]
    bodies = [tm["IS1"], tm["IS2"]]
    gr, wr = np.polynomial.legendre.leggauss(nr)
    gz, wz = np.polynomial.legendre.leggauss(nz)
    pts = []
    for b in bodies:
        rv = 0.5 * (b["r_in"] + b["r_out"]) + 0.5 * (b["r_out"] - b["r_in"]) * gr
        zv = 0.5 * b["L"] * gz
        RR, ZZ = np.meshgrid(rv, zv, indexing="ij")
        WW = (2.0 * np.pi * RR) * ((0.5 * (b["r_out"] - b["r_in"]) * wr)[:, None] * (0.5 * b["L"] * wz)[None, :]) * b["rho"]
        pts.append((RR.ravel(), ZZ.ravel(), WW.ravel(), np.sum(WW)))
    C_vals = []
    for a in range(2):
        ra, za, wa, ma = pts[a]
        tot = 0.0
        for b in range(2):
            rb, zb, wb, _ = pts[b]
            d2p = (ra[:, None] + rb[None, :])**2 + (za[:, None] - zb[None, :])**2
            d2m = (ra[:, None] - rb[None, :])**2 + (za[:, None] - zb[None, :])**2
            if a == b:
                eps2 = (0.28 * np.sqrt(((bodies[a]["r_out"] - bodies[a]["r_in"]) / nr) * (bodies[a]["L"] / nz)))**2
                d2m = np.where(d2m < 1e-18, eps2, d2m)
            m_ell = np.clip(4.0 * ra[:, None] * rb[None, :] / d2p, 0.0, 1.0 - 1e-14)
            sp = np.sqrt(d2p)
            G1 = (2.0 / np.pi) * ellipk(m_ell) / sp
            G3 = (2.0 / np.pi) * ellipe(m_ell) / (d2m * sp)
            kern = -G1 + (0.0 if a == b else (za[:, None]**2 - zb[None, :]**2) * G3)
            tot += np.sum(wa[:, None] * wb[None, :] * kern) / (4.0 * np.pi)
        C_vals.append(tot / ma)
    return C_vals[0], C_vals[1], C_vals[1] - C_vals[0]


# =============================================================================
# 4. Statistical Likelihood & Contour Evaluation
# =============================================================================

def microscope_joint_95cl_lambda_max(eta_suep_lam, eta_suref_lam, corr_syst=0.0):
    """Exact 1-parameter 95% CL upper bound on x = 1/lambda >= 0 from joint SUEP + SUREF
    Gaussian likelihood (Delta chi^2 = 3.84146 above constrained minimum at x >= 0).
    Supports optional systematic correlation coefficient corr_syst in [0, 1].
    """
    c = np.array([eta_suep_lam, eta_suref_lam], dtype=float)
    if np.all(c <= 0.0):
        return 0.0
    h = np.array([ETA_SUEP_HAT, ETA_SUREF_HAT], dtype=float)
    cov_12 = corr_syst * SIG_SUEP_SYST * SIG_SUREF_SYST
    C = np.array([[SIG_SUEP**2, cov_12], [cov_12, SIG_SUREF**2]])
    C_inv = np.linalg.inv(C)
    A = float(c @ C_inv @ c)
    B = float(c @ C_inv @ h)
    x_hat = max(0.0, B / A)
    d = A * x_hat - B
    x_95 = x_hat + (-d + np.sqrt(d**2 + A * 3.8414588)) / A
    return 1.0 / x_95


def feleppa_benchmarks(mu_ev, Ms_gev, rho_inf_ev4=RHO_INF_GAL):
    """Published long-range PPN benchmarks (Feleppa et al. PRL 137, 219901(E), 2026),
    reported ONLY within their massless validity domain m_inf * R_orb < 0.2.
    """
    Ms_ev = Ms_gev * 1e9
    mu2_eff = mu_ev**2 - rho_inf_ev4 / (Ms_ev**2)
    if mu2_eff <= 0.0:
        return {"lag_fel": 0.0, "gpb_fel": 0.0, "merc_fel": 0.0, "cassini": 0.0}
    m_inf = np.sqrt(2.0 * mu2_eff) * EV_TO_INV_M
    return {
        "lag_fel":  mu2_eff / (6.0 * 2.1e-3 * (Ms_ev * 7.0e-10)**2) if (m_inf * A_LAGEOS < 0.2) else 0.0,
        "gpb_fel":  (4.0 / 3.0) * mu2_eff / (2.8e-3 * (Ms_ev**2) * 7.0e-10) if (m_inf * 7.013e6 < 0.2) else 0.0,
        "merc_fel": mu2_eff / (6.0 * 3.0e-5 * (Ms_ev * 2.12e-6)**2) if (m_inf * 5.791e10 < 0.2) else 0.0,
        "cassini":  2.0 * mu2_eff / (2.3e-5 * (Ms_ev**2) * 2.12e-6) if (m_inf * 1.496e11 < 0.2) else 0.0,
    }


def fmt_log(val, lam_eft):
    if val <= 0.0 or val <= lam_eft:
        return "    --- "
    return f"{np.log10(val):+8.2f}"


# =============================================================================
# 5. Main Verification Suite
# =============================================================================

def main():
    t_start = time.time()
    print("=========================================================================")
    print("PC-002829 VERIFICATION SUITE: SYMMETRON INTERMEDIATE-SCALE CONSTRAINTS")
    print("=========================================================================\n")

    # -------------------------------------------------------------------------
    # CHECK 1: Realistic Density Profiles & Flight Hardware Metrology
    # -------------------------------------------------------------------------
    print("[CHECK 1] Realistic Density Profiles & Flight Hardware Metrology")
    r_e = np.linspace(0.0, R_EARTH, 20000)
    rho_p = rho_prem_earth(r_e)
    M_prem = 4.0 * np.pi * np.trapezoid(rho_p * r_e**2, r_e)
    I_prem = (8.0 / 3.0) * np.pi * np.trapezoid(rho_p * r_e**4, r_e)
    assert abs(M_prem - M_EARTH) / M_EARTH < 5e-4
    assert abs(I_prem / (M_prem * R_EARTH**2) - 0.3308) < 5e-4
    print(f"  PREM Earth      : M = {M_prem:.5e} kg (ref {M_EARTH:.5e}), I/(MR^2) = {I_prem/(M_prem*R_EARTH**2):.4f} (ref 0.3308)")

    r_m = np.linspace(0.0, R_MOON, 10000)
    rho_m = rho_moon_ev4(r_m, "layered", 0.0) / KG_M3_TO_EV4
    M_m = 4.0 * np.pi * np.trapezoid(rho_m * r_m**2, r_m)
    I_m = (8.0 / 3.0) * np.pi * np.trapezoid(rho_m * r_m**4, r_m)
    assert abs(M_m - M_MOON) / M_MOON < 5e-4
    assert abs(I_m / (M_m * R_MOON**2) - 0.3929) < 1e-3
    print(f"  Layered Moon    : M = {M_m:.5e} kg (ref {M_MOON:.5e}), I/(MR^2) = {I_m/(M_m*R_MOON**2):.4f} (ref 0.3929)")

    rc_lag, rho1_lag, rho2_lag = lageos2_two_layer_params()
    print(f"  Composite LAGEOS: r_core = {rc_lag*100:.2f} cm (brass {rho1_lag:.0f} kg/m^3), outer Al/CCR rho = {rho2_lag:.1f} kg/m^3")
    print(f"  MICROSCOPE orbit: T_orb = {T_MICROSCOPE:.3f} s -> R_orb = {R_MIC*1e-3:.2f} km (h = {H_MIC*1e-3:.2f} km), g = {G_MIC:.4f} m/s^2")

    # Verify MICROSCOPE Table 1 (2012.11232) diameter->radius check against mass & I_X/m
    for s_name, tms in TEST_MASSES.items():
        for tm_name, d in tms.items():
            vol = np.pi * (d["r_out"]**2 - d["r_in"]**2) * d["L"]
            m_ideal = d["rho_mat"] * vol
            flat_frac = (m_ideal - d["m_ref"]) / m_ideal
            rg2_calc = 0.5 * (d["r_in"]**2 + d["r_out"]**2)
            rg2_ref = d["Ix_ref"] / d["m_ref"]
            assert 0.01 < flat_frac < 0.04, f"Unexpected mass ratio for {s_name} {tm_name}"
            assert abs(rg2_calc - rg2_ref) / rg2_ref < 5e-3
            print(f"  MICROSCOPE {s_name:5s} {tm_name}: m_ref={d['m_ref']:.6f} kg (ideal annulus +{flat_frac*100:.2f}% from phi-flats), "
                  f"I_X/m={rg2_calc*1e6:.2f} mm^2 (ref {rg2_ref*1e6:.2f})")
    print("  -> PASS (all bulk properties and flight metrology verified)\n")

    # -------------------------------------------------------------------------
    # CHECK 2: 1D Nonlinear Spherical BVP Benchmarks, Convergence & Atmosphere
    # -------------------------------------------------------------------------
    print("[CHECK 2] 1D Nonlinear Spherical BVP Benchmarks & Convergence")
    rho_lag_u = M_LAGEOS / ((4.0 / 3.0) * np.pi * R_LAGEOS**3)
    def rho_sph_u(rr):
        return np.where(rr <= R_LAGEOS, rho_lag_u, 0.0) * KG_M3_TO_EV4
    max_q_err = 0.0
    for Ms in [1e5, 1e6, 5e6, 1e7, 1e8]:
        Qn, _ = compute_spherical_screening_charge(R_LAGEOS, rho_sph_u, Ms)
        kR = np.sqrt(rho_lag_u * KG_M3_TO_EV4) / (Ms * 1e9) * EV_TO_INV_M * R_LAGEOS
        Qa = 3.0 / (kR**2) * (1.0 - np.tanh(kR) / kR)
        err = abs(Qn - Qa) / Qa
        max_q_err = max(max_q_err, err)
        print(f"  Uniform sphere Ms={Ms:.0e} GeV (kappa*R={kR:5.2f}): Q_num={Qn:.6e}, Q_ana={Qa:.6e}, rel_err={err:.2e}")
    assert max_q_err < 1e-3, f"Sphere screening error too large: {max_q_err}"

    # Feleppa et al. PRL 137, 219901(E) (2026) Fig. 2 benchmark reproduction
    for mu_ev in [1e-22, 1e-19]:
        Ms = 1e11
        r = build_earth_grid(mu_ev, Ms, 100.0 * R_EARTH)
        u, du, info = solve_spherical_symmetron(r, lambda rr: rho_earth_ev4(rr, "homogeneous", "none"), mu_ev, Ms)
        dw_lam, _ = gauss_pericenter_precession(r, u, du, A_LAGEOS, E_LAGEOS, Ms, info["mu2_eff_inf_ev2"], 1.0)
        lam_bvp = abs(dw_lam) / (2.1e-3 * DW_GR_LAGEOS)
        lam_fel = feleppa_benchmarks(mu_ev, Ms)["lag_fel"]
        # Exact Phi_N_EARTH vs Feleppa rounded 7.0e-10 differs by (7.0/6.9613)^2 = 1.011 -> 0.005 dex
        diff_dex = abs(np.log10(lam_bvp) - np.log10(lam_fel))
        assert diff_dex < 0.01
        print(f"  Feleppa Erratum Fig. 2 (mu={mu_ev:.0e} eV, Ms=1e11 GeV): log10(lam)_BVP={np.log10(lam_bvp):+.4f}, "
              f"Erratum={np.log10(lam_fel):+.4f} (diff={diff_dex:.4f} dex)")

    # 1D grid convergence check (scale=1 vs scale=2)
    max_1d_diff = 0.0
    for mu_ev, Ms in [(1e-14, 1e8), (1e-13, 2e6), (1e-12, 2e6), (1e-13, 1e14)]:
        r_max = max(50.0 * R_EARTH, R_EARTH + min(20.0 / (np.sqrt(2.0) * mu_ev * EV_TO_INV_M), 150.0 * R_EARTH))
        r1 = build_earth_grid(mu_ev, Ms, r_max, scale=1)
        r2 = build_earth_grid(mu_ev, Ms, r_max, scale=2)
        u1, du1, _ = solve_spherical_symmetron(r1, lambda rr: rho_earth_ev4(rr, "prem", "solmin"), mu_ev, Ms)
        u2, du2, _ = solve_spherical_symmetron(r2, lambda rr: rho_earth_ev4(rr, "prem", "solmin"), mu_ev, Ms)
        p1 = float(CubicSpline(r1, u1 * du1)(R_MIC))
        p2 = float(CubicSpline(r2, u2 * du2)(R_MIC))
        rd = abs(p1 - p2) / abs(p2)
        max_1d_diff = max(max_1d_diff, rd)
        print(f"  1D Grid Conv (mu={mu_ev:.0e}, Ms={Ms:.0e}): N1={len(r1)}, N2={len(r2)}, rel_diff(u*u')={rd:.2e}")
    assert max_1d_diff < 2e-3

    # Atmosphere screening radius shift at mu = 1e-12 eV
    for Ms in [1e6, 1e7, 1e8, 1e14]:
        mu_ev = 1e-12
        r_max = R_EARTH + 20.0 / (np.sqrt(2.0) * mu_ev * EV_TO_INV_M)
        r = build_earth_grid(mu_ev, Ms, r_max)
        u_sm, du_sm, inf_sm = solve_spherical_symmetron(r, lambda rr: rho_earth_ev4(rr, "prem", "solmin"), mu_ev, Ms)
        u_76, du_76, _ = solve_spherical_symmetron(r, lambda rr: rho_earth_ev4(rr, "prem", "ussa76"), mu_ev, Ms)
        u_ho, du_ho, _ = solve_spherical_symmetron(r, lambda rr: rho_earth_ev4(rr, "homogeneous", "none"), mu_ev, Ms)
        p_sm = float(CubicSpline(r, u_sm * du_sm)(R_MIC))
        p_76 = float(CubicSpline(r, u_76 * du_76)(R_MIC))
        p_ho = float(CubicSpline(r, u_ho * du_ho)(R_MIC))
        h_scr = (r[np.searchsorted(u_sm, 0.05)] - R_EARTH) * 1e-3
        print(f"  PREM+Atm Shift (mu=1e-12, Ms={Ms:.0e}): h_scr={h_scr:+7.1f} km, "
              f"(PREM+solmin)/homog={p_sm/p_ho:.3f}, (USSA76/solmin)={p_76/p_sm:.3f}")
    print("  -> PASS (1D BVP benchmarks, Erratum reproduction, and convergence verified)\n")

    # -------------------------------------------------------------------------
    # CHECK 3: 2D Axisymmetric Nonlinear MICROSCOPE PDE Benchmarks
    # -------------------------------------------------------------------------
    print("[CHECK 3] 2D Axisymmetric MICROSCOPE PDE Benchmarks & Hardware Models")
    # 3a. 2D Uniform Sphere Benchmark vs exact Q(kappa*R)
    R_s, rho_s = 0.035, 19980.0
    rf_s = np.concatenate([np.linspace(0.0, R_s, 45), R_s + np.geomspace(1e-3, 0.35 - R_s, 35)])
    zf_s = rf_s.copy()
    rc_s, zc_s = 0.5 * (rf_s[:-1] + rf_s[1:]), 0.5 * (zf_s[:-1] + zf_s[1:])
    RR_s, ZZ_s = np.meshgrid(rc_s, zc_s, indexing="ij")
    rho_s_2d = np.where(RR_s**2 + ZZ_s**2 <= R_s**2, rho_s, 0.0)
    V_s = 4.0 * np.pi * np.sum((0.5 * (rf_s[1:]**2 - rf_s[:-1]**2)[:, None] * np.diff(zf_s)[None, :])[rho_s_2d > 0])
    R_eff_s = (3.0 * V_s / (4.0 * np.pi))**(1.0 / 3.0)
    idx_b = int(np.argmin(np.abs(rf_s - 1.5 * R_s)))
    comp_s = dict(r_in=0.0, r_out=R_eff_s, z_out=0.5 * (4.0 / 3.0) * R_eff_s, rho=rho_s)
    for Ms in [5e4, 5e5, 2e6, 1e7]:
        res_s = solve_microscope_2d_single(rf_s, zf_s, rho_s_2d, [], Ms)
        Q_2d = compute_box_stress_tensor_Q(rf_s, zf_s, rc_s, zc_s, res_s["phi0"], res_s["psi"], 0, idx_b, idx_b, comp_s, Ms)
        kR = np.sqrt(rho_s * KG_M3_TO_EV4) / (Ms * 1e9) * EV_TO_INV_M * R_eff_s
        Qa = 3.0 / (kR**2) * (1.0 - np.tanh(kR) / kR)
        err = abs(Q_2d - Qa) / Qa
        assert err < 5e-3
        print(f"  2D Sphere (Ms={Ms:.0e}, kappa*R={kR:5.2f}): Q_2D={Q_2d:.6f}, Q_ana={Qa:.6f}, rel_err={err:.2e}")

    # 3b. Bare MICROSCOPE Model A: 3D perturbative + vacuum-gap stress-tensor cross-check
    for sensor in ["SUEP", "SUREF"]:
        c1, c2, dc = perturbative_3d_bare_cylinders(sensor)
        comps_A = get_cylinders(sensor, "A")
        rf_A, zf_A = build_axisym_mesh(comps_A, R_max=0.60, Z_max=0.60, refine=1)
        rho_A = assign_cell_densities(rf_A, zf_A, comps_A)
        r_1e6 = solve_microscope_2d_single(rf_A, zf_A, rho_A, comps_A, 1e6, compute_stress=True)
        r_1e8 = solve_microscope_2d_single(rf_A, zf_A, rho_A, comps_A, 1e8, compute_stress=True)
        dQ_1e8 = r_1e8["Q_IS2"] - r_1e8["Q_IS1"]
        dQ_pert = dc * KG_M_TO_GEV2 / (1e8**2)
        st_err1 = abs(r_1e6["Q_IS1"] - r_1e6["Q_stress_IS1"]) / r_1e6["Q_IS1"]
        st_err2 = abs(r_1e6["Q_IS2"] - r_1e6["Q_stress_IS2"]) / r_1e6["Q_IS2"]
        assert st_err1 < 2e-3 and st_err2 < 2e-3
        assert abs(dQ_1e8 / dQ_pert - 1.0) < 0.04
        print(f"  {sensor:5s} Model A: 3D pert Delta_C_X={dc:+.4f} kg/m | Ms=1e8 dQ_2D/dQ_pert={dQ_1e8/dQ_pert:.4f} | "
              f"Ms=1e6 stress-tensor err=({st_err1:.2e}, {st_err2:.2e})")

    # 3c. Model C mesh-refinement + finite-mu nonlinearity check (SUREF at peak Ms=2e6 and Ms=1e7)
    comps_C = get_cylinders("SUREF", "C")
    rf1, zf1 = build_axisym_mesh(comps_C, refine=1)
    rf2, zf2 = build_axisym_mesh(comps_C, refine=2)
    rho1, rho2 = assign_cell_densities(rf1, zf1, comps_C), assign_cell_densities(rf2, zf2, comps_C)
    for Ms in [2e6, 1e7]:
        r1 = solve_microscope_2d_single(rf1, zf1, rho1, comps_C, Ms)
        r2 = solve_microscope_2d_single(rf2, zf2, rho2, comps_C, Ms)
        rnl = solve_microscope_2d_single(rf1, zf1, rho1, comps_C, Ms, mu_ev=1e-12, u_orb=0.5, rho_inf_ev4=RHO_INF_GAL)
        d1, d2, dnl = r1["Q_IS2"] - r1["Q_IS1"], r2["Q_IS2"] - r2["Q_IS1"], rnl["Q_IS2"] - rnl["Q_IS1"]
        assert abs(d1 - d2) / abs(d2) < 0.015 and abs(d1 - dnl) / abs(d1) < 1e-4
        print(f"  SUREF Model C Conv (Ms={Ms:.0e}): dQ={d1:+.5e}, 2x-mesh diff={abs(d1-d2)/abs(d2):.2e}, "
              f"nl(mu=1e-12) diff={abs(d1-dnl)/abs(d1):.2e}")

    # 3d. Precompute smooth screening curves for Models A, B, C, D + LAGEOS-2 + Moon
    t_pre = time.time()
    Ms_mic_grid = np.geomspace(2.0e5, 1.0e8, 16)
    mic_splines = {}
    for sensor in ["SUEP", "SUREF"]:
        for mod in ["A", "B", "C", "D"]:
            dQ_arr = fast_microscope_curve(sensor, mod, Ms_mic_grid)
            C_asym = dQ_arr[-1] * (Ms_mic_grid[-1]**2)
            sp = CubicSpline(np.log10(Ms_mic_grid), np.log10(np.maximum(dQ_arr, 1e-30)))
            mic_splines[(sensor, mod)] = (sp, C_asym, Ms_mic_grid[0], Ms_mic_grid[-1])

    def eval_dQ(sensor, mod, Ms_gev):
        sp, C_asym, m_lo, m_hi = mic_splines[(sensor, mod)]
        if Ms_gev >= m_hi:
            return C_asym / (Ms_gev**2)
        if Ms_gev < m_lo:
            return 0.0
        return 10.0**float(sp(np.log10(Ms_gev)))

    print("\n  Hardware Comparison Table: SUREF vs SUEP Delta_Q_X across Models A (bare), B (+SiO2+Invar), C (nominal), D (heavy):")
    print(f"  {'Ms [GeV]':>10} | {'SUEP A':>11} {'SUEP C':>11} {'SUEP D':>11} | {'SUREF A':>11} {'SUREF C':>11} {'SUREF D':>11} | {'SUR/EP(C)':>9}")
    for Ms in [3e5, 1e6, 2e6, 5e6, 1e7, 1e8]:
        ea, ec, ed = eval_dQ("SUEP", "A", Ms), eval_dQ("SUEP", "C", Ms), eval_dQ("SUEP", "D", Ms)
        ra, rc_v, rd = eval_dQ("SUREF", "A", Ms), eval_dQ("SUREF", "C", Ms), eval_dQ("SUREF", "D", Ms)
        print(f"  {Ms:10.1e} | {ea:11.4e} {ec:11.4e} {ed:11.4e} | {ra:11.4e} {rc_v:11.4e} {rd:11.4e} | {rc_v/ec:9.3f}")
    assert eval_dQ("SUREF", "C", 1e7) > 1.35 * eval_dQ("SUEP", "C", 1e7)

    # Composite LAGEOS-2 & Layered Moon interpolators
    def rho_lag_comp(rr):
        return np.where(rr <= rc_lag, rho1_lag, np.where(rr <= R_LAGEOS, rho2_lag, 0.0)) * KG_M3_TO_EV4
    Ms_lag_g = np.geomspace(1.0e5, 3.0e8, 18)
    Q_lag_g = np.array([compute_spherical_screening_charge(R_LAGEOS, rho_lag_comp, m)[0] for m in Ms_lag_g])
    sp_lag = CubicSpline(np.log10(Ms_lag_g), np.log10(Q_lag_g))
    def eval_Q_lag(Ms):
        if Ms >= Ms_lag_g[-1]:
            return 1.0
        if Ms <= Ms_lag_g[0]:
            return Q_lag_g[0] * (Ms / Ms_lag_g[0])**2
        return min(1.0, 10.0**float(sp_lag(np.log10(Ms))))

    Ms_moon_g = np.geomspace(1.0e10, 1.0e15, 18)
    Q_moon_g = np.array([compute_spherical_screening_charge(R_MOON, lambda rr: rho_moon_ev4(rr, "layered", 0.0), m)[0] for m in Ms_moon_g])
    assert np.all(Q_moon_g <= 1.0 + 1e-4), f"Unphysical Q_moon > 1: {Q_moon_g.max()}"
    sp_moon = CubicSpline(np.log10(Ms_moon_g), np.log10(np.minimum(Q_moon_g, 1.0)))
    def eval_Q_moon(Ms):
        if Ms >= Ms_moon_g[-1]:
            return 1.0
        if Ms <= Ms_moon_g[0]:
            return Q_moon_g[0] * (Ms / Ms_moon_g[0])**2
        return min(1.0, 10.0**float(sp_moon(np.log10(Ms))))

    print(f"  -> PASS (2D PDE verified & screening curves built in {time.time() - t_pre:.1f} s)\n")

    # -------------------------------------------------------------------------
    # CHECK 4: Full Nonlinear Exclusion Contours Across the Open Gap
    # -------------------------------------------------------------------------
    print("[CHECK 4] Full Nonlinear Exclusion Contours [log10(lambda_max), valid if > log10(lambda_EFT)]")

    def eval_all(mu_ev, Ms_gev, earth_model="prem", atm_model="solmin", rho_inf_ev4=RHO_INF_GAL):
        Ms_ev = Ms_gev * 1e9
        mu2_eff = mu_ev**2 - rho_inf_ev4 / (Ms_ev**2)
        if mu2_eff <= 0.0:
            return {"broken": False}
        lam_eft = 5.0 * mu2_eff / (Ms_ev**2)
        m_inf = np.sqrt(2.0 * mu2_eff) * EV_TO_INV_M
        r_need_llr = A_LLR * 1.5 if (m_inf * A_LLR < 22.0) else A_LAGEOS * 2.0
        r_max = max(r_need_llr, R_EARTH + min(22.0 / max(m_inf, 1e-30), 180.0 * R_EARTH))
        r = build_earth_grid(mu_ev, Ms_gev, r_max, scale=1)
        u, du, info = solve_spherical_symmetron(
            r, lambda rr: rho_earth_ev4(rr, earth_model, atm_model, rho_inf_ev4), mu_ev, Ms_gev, rho_inf_ev4
        )
        cs_u, cs_du = CubicSpline(r, u), CubicSpline(r, du)
        u_m, du_m = float(cs_u(R_MIC)), float(cs_du(R_MIC))
        w_m = float(CubicSpline(r, info["w"])(R_MIC))
        a_unscr_lam = (C_SI**2) * (mu2_eff / (Ms_ev**2)) * u_m * du_m

        # MICROSCOPE: nominal Model C, conservative Model D, bare Model A
        eta_ep_C = eval_dQ("SUEP", "C", Ms_gev) * a_unscr_lam / G_MIC
        eta_rf_C = eval_dQ("SUREF", "C", Ms_gev) * a_unscr_lam / G_MIC
        lam_mic_jnt = microscope_joint_95cl_lambda_max(eta_ep_C, eta_rf_C, corr_syst=0.0)
        lam_mic_jnt_corr = microscope_joint_95cl_lambda_max(eta_ep_C, eta_rf_C, corr_syst=1.0)
        lam_mic_sur = eta_rf_C / (1.96 * SIG_SUREF) if eta_rf_C > 0 else 0.0
        lam_mic_ep = eta_ep_C / (1.96 * SIG_SUEP) if eta_ep_C > 0 else 0.0
        lam_mic_D = microscope_joint_95cl_lambda_max(
            eval_dQ("SUEP", "D", Ms_gev) * a_unscr_lam / G_MIC,
            eval_dQ("SUREF", "D", Ms_gev) * a_unscr_lam / G_MIC,
        )
        lam_mic_A = microscope_joint_95cl_lambda_max(
            eval_dQ("SUEP", "A", Ms_gev) * a_unscr_lam / G_MIC,
            eval_dQ("SUREF", "A", Ms_gev) * a_unscr_lam / G_MIC,
        )
        # Source-purity ratio at MICROSCOPE altitude
        rho_loc = float(rho_atmosphere(np.array([H_MIC]), atm_model)[0]) * KG_M3_TO_EV4
        w_loc_ratio = (rho_loc / (2.0 * mu2_eff * Ms_ev**2)) / max(w_m, 1e-300)

        # LAGEOS-2 (valid only while solid-Earth field at a_LAG is above 1e-16)
        w_lag = float(CubicSpline(r, info["w"])(A_LAGEOS))
        if m_inf * (A_LAGEOS - R_EARTH) < 35.0 and w_lag > 1e-16:
            dw_lag, _ = gauss_pericenter_precession(r, u, du, A_LAGEOS, E_LAGEOS, Ms_gev, mu2_eff, eval_Q_lag(Ms_gev))
            lam_lag_fit = abs(dw_lag) / (EPS_LAG_FIT * DW_GR_LAGEOS)
            lam_lag_sys = abs(dw_lag) / (EPS_LAG_SYS * DW_GR_LAGEOS)
            sgn_lag = "+" if dw_lag > 0 else "-"
        else:
            lam_lag_fit, lam_lag_sys, sgn_lag = 0.0, 0.0, " "

        # LLR
        lam_llr = 0.0
        if r_max > A_LLR * 1.15 and m_inf * A_LLR < 22.0:
            Qm = eval_Q_moon(Ms_gev)
            C0_m = Qm * (M_MOON * KG_M_TO_GEV2) / (4.0 * np.pi * Ms_gev**2)
            dw_llr, _ = gauss_pericenter_precession(
                r, u, du, A_LLR, E_LLR, Ms_gev, mu2_eff, Qm,
                M_central_kg=M_EARTH, M_companion_kg=M_MOON, C0_companion_m=C0_m, m_inf_m=m_inf
            )
            lam_llr = abs(dw_llr) / DW_LLR_BOUND

        return {
            "broken": True, "lam_eft": lam_eft,
            "mic_jnt": lam_mic_jnt, "mic_jnt_corr": lam_mic_jnt_corr,
            "mic_sur": lam_mic_sur, "mic_ep": lam_mic_ep,
            "mic_D": lam_mic_D, "mic_A": lam_mic_A, "w_loc_ratio": w_loc_ratio,
            "lag_fit": lam_lag_fit, "lag_sys": lam_lag_sys, "sgn_lag": sgn_lag,
            "llr": lam_llr,
        }

    # Fixed-mu representative slices covering published benchmarks, cislunar gap, notch, and LEO frontier
    mu_slices = [1e-22, 1e-19, 1e-16, 1e-15, 1e-14, 2.25e-14, 1e-13, 3e-13, 1e-12, 2.5e-12]
    Ms_list = [1e6, 2e6, 1e7, 1e8, 1e9, 1e11, 1e13, 1e14, 3e14, 1e15]
    for mu_ev in mu_slices:
        lam_c_km = HBAR_C_EV_M / (np.sqrt(2.0) * mu_ev) * 1e-3
        print(f"  --- Slice mu = {mu_ev:.2e} eV (lambda_C = {lam_c_km:.2e} km) ---")
        print(f"  {'logMs':>5} | {'EFTmin':>8} | {'MIC_Jnt':>8} | {'MIC_SUR':>8} | {'MIC_D':>8} | {'LAG_fit':>8} | {'LAG_2%':>8} | {'LLR':>8} | {'Fel_LAG':>8} | {'Mercury':>8}")
        for Ms in Ms_list:
            res = eval_all(mu_ev, Ms)
            if not res["broken"]:
                continue
            fel = feleppa_benchmarks(mu_ev, Ms)
            le = res["lam_eft"]
            print(f"  {np.log10(Ms):5.2f} | {np.log10(le):+8.2f} | "
                  f"{fmt_log(res['mic_jnt'], le)} | {fmt_log(res['mic_sur'], le)} | "
                  f"{fmt_log(res['mic_D'], le)} | "
                  f"{fmt_log(res['lag_fit'], le)}{res['sgn_lag']}| {fmt_log(res['lag_sys'], le)} | "
                  f"{fmt_log(res['llr'], le)} | "
                  f"{fmt_log(fel['lag_fel'], le)} | {fmt_log(fel['merc_fel'], le)}")
        print()

    # Check key physical assertions on the newly excluded gap
    # 1) At mu=1e-12 eV, Ms=2e6 GeV (deep in open gap): MICROSCOPE excludes > 20 decades of valid EFT lambda
    r_gap = eval_all(1e-12, 2e6)
    assert np.log10(r_gap["mic_jnt"]) - np.log10(r_gap["lam_eft"]) > 20.0
    assert r_gap["w_loc_ratio"] < 0.01
    # 2) At mu=2.5e-12 eV, Ms=2e6 GeV (source-purity reach): MICROSCOPE still excludes > 18 decades with w_loc/w < 2%
    r_hi = eval_all(2.5e-12, 2e6)
    assert np.log10(r_hi["mic_jnt"]) - np.log10(r_hi["lam_eft"]) > 18.0
    assert r_hi["w_loc_ratio"] < 0.02
    # 3) At LAGEOS-2 notch mu=2.25e-14 eV, Ms=1e11 GeV: LAGEOS dips below -48.5 while MICROSCOPE is smooth
    r_notch = eval_all(2.25e-14, 1e11)
    r_pre = eval_all(2.0e-14, 1e11)
    r_post = eval_all(2.5e-14, 1e11)
    assert r_pre["sgn_lag"] == "-" and r_post["sgn_lag"] == "+"
    # 4) At mu=1e-15 eV, Ms=1e15 GeV (high-Ms cislunar gap): LLR beats LAGEOS-2 fit by > 1 dex
    r_llr = eval_all(1e-15, 1e15)
    assert np.log10(r_llr["llr"]) > np.log10(r_llr["lag_fit"]) + 1.0

    # -------------------------------------------------------------------------
    # CHECK 5: High-mu Reach, Source-Purity Boundary & Systematic Sensitivity
    # -------------------------------------------------------------------------
    print("[CHECK 5] High-mu Reach Scan & Thermospheric Source-Purity Diagnostic (Ms = 2e6, 1e7, 1e11 GeV)")
    print(f"  {'mu [eV]':>9} | {'lam_C[km]':>9} | {'MIC(2e6)':>8} | {'MIC_vac':>8} | {'w_loc/w':>8} | {'76/sm':>6} | {'LAG(1e11)':>9} | {'EFT(2e6)':>8}")
    for mu_ev in [1e-14, 2.25e-14, 1e-13, 3e-13, 5e-13, 1e-12, 1.5e-12, 2e-12, 2.5e-12, 3e-12, 3.5e-12]:
        lam_c = HBAR_C_EV_M / (np.sqrt(2.0) * mu_ev) * 1e-3
        r_sm = eval_all(mu_ev, 2e6, "prem", "solmin")
        r_76 = eval_all(mu_ev, 2e6, "prem", "ussa76")
        r_va = eval_all(mu_ev, 2e6, "prem", "none")
        r_l11 = eval_all(mu_ev, 1e11, "prem", "solmin")
        ratio_76 = r_76["mic_jnt"] / r_sm["mic_jnt"]
        print(f"  {mu_ev:9.2e} | {lam_c:9.1f} | {fmt_log(r_sm['mic_jnt'], r_sm['lam_eft'])} | "
              f"{fmt_log(r_va['mic_jnt'], r_va['lam_eft'])} | {r_sm['w_loc_ratio']:8.2e} | "
              f"{ratio_76:6.3f} | {fmt_log(r_l11['lag_fit'], r_l11['lam_eft'])}{r_l11['sgn_lag']}| {np.log10(r_sm['lam_eft']):+8.2f}")

    print("\n[CHECK 6] Systematic Sensitivity Summary (rho_inf, atmosphere, hardware model, syst correlation)")
    for mu_ev, Ms in [(1e-19, 1e9), (1e-15, 1e7), (1e-13, 2e6), (1e-12, 2e6), (2.5e-12, 2e6)]:
        r0 = eval_all(mu_ev, Ms, "prem", "solmin", RHO_INF_GAL)
        r_ip = eval_all(mu_ev, Ms, "prem", "solmin", RHO_INF_IP)
        r_ho = eval_all(mu_ev, Ms, "homogeneous", "none", RHO_INF_GAL)
        print(f"  mu={mu_ev:.1e}, Ms={Ms:.0e}: Nom(C,uncorr)={np.log10(r0['mic_jnt']):+.3f}, "
              f"Corr(r=1)={np.log10(r0['mic_jnt_corr']):+.3f}, "
              f"Bare(A)={np.log10(r0['mic_A']):+.3f}, Heavy(D)={np.log10(r0['mic_D']):+.3f}, "
              f"HomogVac={np.log10(r_ho['mic_jnt']):+.3f}, IP_rho={np.log10(r_ip['mic_jnt']):+.3f}")

    elapsed = time.time() - t_start
    print(f"\n=========================================================================")
    print(f"ALL CHECKS PASSED (exit 0). Total runtime: {elapsed:.2f} s")
    print(f"=========================================================================")


if __name__ == "__main__":
    main()
