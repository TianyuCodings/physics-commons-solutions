#!/usr/bin/env python3
"""
Standalone verification script for PC-7802 (PC-007802):
How Venus's lithosphere transfers interior heat to the surface.

Dependencies: Python 3 stdlib + numpy + scipy only (no network, no external files).
All published datasets (Ruiz+2026, Romeo+2026, Smrekar+2023 Tables 1 & 3 via Zenodo
10.5281/zenodo.7114821, Yang/Gerya/Gulcher+2026, Cascioli+2025, Tian+2023, Garcia+2026,
Surkov+1987), rheological flow laws, and temperature-dependent thermal conductivity laws
are embedded from opened primary sources and standard laboratory/observational
parameterizations cited therein.
"""

import time
import numpy as np
from scipy.integrate import solve_bvp, trapezoid
from scipy.linalg import solve_banded
from scipy.optimize import brentq


# =============================================================================
# 1. EMBEDDED PHYSICAL CONSTANTS & PUBLISHED DATA (OPENED PRIMARY SOURCES)
# =============================================================================

# Planetary constants (O'Rourke+2023 SSRv; Tian+2023 Table 1; Garcia+2026 Table 2; Ruiz+2026)
R_V = 6.0518e6               # m (Venus mean radius; Ruiz+2026 uses 6052 km)
A_V = 4.0 * np.pi * R_V**2   # 4.60228e14 m^2
g_V = 8.87                   # m s^-2 (Tian+2023 Table 1; Yang+2026 Methods)
R_GAS = 8.31446              # J mol^-1 K^-1 (Ruiz+2026 Methods)
T_S = 740.0                  # K (Ruiz+2026 Methods; Tian+2023 Table 1)
RHO_C = 2900.0               # kg m^-3 (basaltic crust; Ruiz+2026; Tian+2023 Table A1)
RHO_M = 3300.0               # kg m^-3 (lithospheric mantle; Ruiz+2026; Yang+2026)
CP_C = 1200.0                # J kg^-1 K^-1 (basaltic crust specific heat)
CP_M = 1265.0                # J kg^-1 K^-1 (mantle specific heat; Garcia+2026 Table 2)
L_M = 4.0e5                  # J kg^-1 (basalt latent heat of melting)
E_YOUNG = 100.0e9            # Pa (lithospheric Young's modulus)
NU_POIS = 0.25               # Poisson's ratio
M_V = 4.867e24               # kg (Garcia+2026 Table 2)
M_E = 5.972e24               # kg (Garcia+2026 Table 2)
R_CORE = 3.087e6             # m (Garcia+2026 Table 2)
RHO_CORE = 10985.0           # kg m^-3 (Garcia+2026 Table 2)
M_CORE = (4.0 / 3.0) * np.pi * R_CORE**3 * RHO_CORE
M_SIL = M_V - M_CORE         # 3.513e24 kg silicate Venus mass
SEC_YR = 3.15576e7
SEC_MYR = 1.0e6 * SEC_YR
SEC_GYR = 1.0e9 * SEC_YR
TW_PER_MWM2 = 1.0e-3 * A_V * 1.0e-12  # 0.46023 TW per mW m^-2

# Bulk Venus radiogenic heat production scaled by M_V / M_E from Earth models (Ruiz+2026 Methods):
# Earth models: 13.7 TW (Jackson & Jellinek 2013 / Javoy & Kaminski 2014) to 19.8 TW (McDonough & Sun 1995)
Q_RAD_BULK_LO = 13.7 * (M_V / M_E)   # 11.165 TW (sub-chondritic)
Q_RAD_BULK_MID = 16.4 * (M_V / M_E)  # 13.365 TW (Lyubetskaya & Korenaga 2007 pyrolite)
Q_RAD_BULK_HI = 19.8 * (M_V / M_E)   # 16.136 TW (McDonough & Sun 1995 chondritic BSE)

# Venera 8, 9, 10 & Vega 1, 2 surface gamma-ray K, U, Th measurements (Surkov+1987; Ruiz+2026 Methods)
# Format: (K_wt%, sigma_K, U_ppm, sigma_U, Th_ppm, sigma_Th)
LANDER_HPE = {
    "Venera 8":  (4.00, 1.20, 2.20, 0.70, 6.50, 0.20),  # anomalous alkali/evolved rock
    "Venera 9":  (0.50, 0.10, 0.60, 0.20, 3.70, 0.40),
    "Venera 10": (0.30, 0.20, 0.50, 0.30, 0.70, 0.30),
    "Vega 1":    (0.45, 0.22, 0.64, 0.47, 1.50, 1.20),
    "Vega 2":    (0.40, 0.20, 0.68, 0.38, 2.00, 1.00),
}

# Dislocation-creep flow laws: eps_dot = A * sigma^n * exp(-Q / (R T)), sigma in MPa, eps_dot in s^-1
# Plus algebraic conversion of Tian+2023 Table A2 viscosity parameterization:
#   eta_disl = eta0 * Delta_eta * (sigma0/sigma)^(n-1) * exp(Ea/(R T) - Ea/(R T0))
#   with eta0 = 1e20 Pa s = 1e14 MPa s, sigma0 = 0.3 MPa, T0 = 1600 K
A_T23_PLAG = (
    1.0 / (2.0 * 1.0e14 * 0.0133 * (0.3 ** (3.2 - 1.0)))
) * np.exp(238.0e3 / (R_GAS * 1600.0))
A_T23_OL = (
    1.0 / (2.0 * 1.0e14 * 1.0 * (0.3 ** (3.5 - 1.0)))
) * np.exp(532.0e3 / (R_GAS * 1600.0))

FLOW_LAWS = {
    "dry_dunite":    (28840.0,    3.6, 535.0e3),  # Chopra & Paterson 1984 (Ruiz+2026 Methods)
    "maryland_diab": (8.0,        4.7, 485.0e3),  # Mackwell+1998 strong dry diabase
    "columbia_diab": (190.0,      4.7, 485.0e3),  # Mackwell+1998 weak dry diabase
    "dry_anorthite": (10.0**12.7, 3.0, 648.0e3),  # Rybacki & Dresen 2000 (Nimmo & Mackwell 2023)
    "plag_An75_R95": (3.3e-4,     3.2, 238.0e3),  # Ranalli 1995 An75 (Tian+2023; Gulcher+2020)
    "plag_An75_T23": (A_T23_PLAG, 3.2, 238.0e3),  # Tian+2023 Table A2 exact Arrhenius form
    "olivine_T23":   (A_T23_OL,   3.5, 532.0e3),  # Tian+2023 Table A2 olivine
}

# Romeo+2026 (EPSL 693:120275 / arXiv:2506.18568) Table 2 mapped plains (area in km^2, mean Te_km, Tc_km)
ROMEO_PLAINS_KM2 = {
    "North Plains": (192_511_630.0, 36.4, 25.0),
    "South Plains": ( 73_966_292.0, 44.0, 25.0),
    "BAT Plains":   ( 70_219_895.0, 55.5, 27.0),
}

# Smrekar et al. (2023, Nat. Geosci. 16:13; corr. 18:105) Supplementary Table 3 (Zenodo 10.5281/zenodo.7114821)
# All 7 Dali & Parga Chasmata flexure profiles: (Name, Te_km, Tm_S23_km, Kappa_m^-1, dTdz_S23_Kkm)
SMREKAR_RIFTS_T3 = [
    ("DaliRift1",   5.2000, 10.439, 1.820e-06, 26.600),
    ("DaliRift2",  13.3000, 39.863, 2.970e-06,  6.900),
    ("PargaRift1",  7.1306, 10.485, 5.430e-07, 28.464),
    ("PargaRift2",  8.4745, 12.752, 6.280e-07, 23.135),
    ("PargaRift3",  8.0773, 13.261, 7.050e-07, 22.652),
    ("PargaRift4",  9.4582, 11.385, 2.050e-07, 24.050),
    ("PargaRift5",  6.0255,  9.348, 9.030e-07, 34.639),
]

# Smrekar et al. (2023) Supplementary Table 1 (Zenodo 10.5281/zenodo.7114821):
# All N=87 valid corona flexure profiles (Te_km, Kappa_m^-1, Diameter_km), excluding 2 Table 1
# outliers documented in text: Ved-Ava (corrupted Kappa=18.857 m^-1, missing 1e-7 exponent)
# and Artemis (unique D=2600 km trench, Te=45 km > global mean -> zero positive excess).
SMREKAR_CORONAE_T1 = [
    (5.5, 2.950e-07, 250.0), (12.4, 1.490e-06, 150.0), (12.2, 1.380e-06, 385.0), (13.8, 3.100e-07, 350.0),
    (21.8, 3.330e-07, 810.0), (9.3, 2.050e-07, 500.0), (14.2, 1.420e-06, 150.0), (4.5, 1.350e-06, 240.0),
    (7.8, 3.660e-06, 498.0), (19.3, 6.200e-07, 290.0), (8.3, 1.160e-07, 200.0), (7.3, 9.243e-07, 320.0),
    (1.9, 3.440e-06, 550.0), (26.9, 6.250e-07, 275.0), (15.5, 1.030e-06, 240.0), (10.1, 1.670e-06, 150.0),
    (18.3, 8.710e-07, 120.0), (8.4, 2.590e-07, 120.0), (18.2, 3.040e-07, 675.0), (17.0, 3.660e-07, 90.0),
    (3.5, 8.930e-07, 90.0), (5.7, 1.540e-06, 316.0), (8.0, 5.500e-07, 350.0), (7.2, 4.500e-07, 550.0),
    (16.1, 4.800e-07, 500.0), (9.3, 1.250e-06, 180.0), (12.7, 1.550e-06, 200.0), (3.8, 2.290e-06, 200.0),
    (8.6, 1.400e-06, 675.0), (18.6, 4.360e-08, 370.0), (14.8, 7.400e-08, 510.0), (6.09, 6.690e-07, 510.0),
    (11.2, 7.200e-07, 380.0), (3.5, 1.600e-06, 195.0), (16.5, 1.310e-06, 310.0), (3.2, 4.250e-07, 400.0),
    (6.73, 3.890e-06, 290.0), (14.0, 6.813e-07, 300.0), (7.29, 3.720e-06, 263.0), (2.48, 1.130e-06, 263.0),
    (7.4, 5.150e-07, 263.0), (12.0, 1.680e-06, 140.0), (22.7, 3.100e-07, 1060.0), (4.1, 2.070e-07, 150.0),
    (28.2, 3.690e-07, 150.0), (6.5, 3.000e-07, 250.0), (10.5, 8.300e-07, 200.0), (4.8, 2.290e-06, 188.0),
    (16.8, 1.060e-06, 400.0), (14.2, 2.340e-06, 300.0), (6.9, 9.700e-07, 300.0), (6.6, 6.383e-06, 110.0),
    (4.0, 1.370e-06, 500.0), (13.4, 6.400e-07, 500.0), (8.2, 3.130e-06, 300.0), (7.5, 5.080e-07, 300.0),
    (9.9, 3.800e-07, 450.0), (23.9, 9.090e-07, 300.0), (6.5, 1.214e-06, 225.0), (4.5, 1.160e-06, 375.0),
    (5.3, 5.040e-07, 375.0), (14.4, 1.240e-06, 525.0), (1.2, 2.300e-06, 345.0), (14.4, 3.580e-07, 218.0),
    (5.5, 5.210e-07, 218.0), (12.8, 1.190e-07, 520.0), (9.9, 2.400e-07, 275.0), (5.4, 2.510e-06, 175.0),
    (7.3, 1.447e-06, 175.0), (11.0, 4.000e-07, 206.0), (8.9, 1.400e-07, 455.0), (3.2, 9.110e-07, 800.0),
    (10.1, 2.390e-06, 470.0), (11.3, 3.400e-07, 300.0), (5.7, 8.530e-07, 300.0), (5.0, 7.390e-07, 225.0),
    (10.3, 3.260e-07, 375.0), (7.6, 4.470e-06, 500.0), (18.9, 5.300e-07, 225.0), (16.4, 3.900e-07, 380.0),
    (8.9, 5.250e-07, 209.0), (10.0, 1.415e-06, 145.0), (13.2, 1.800e-06, 325.0), (9.5, 4.270e-06, 300.0),
    (4.8, 1.274e-06, 180.0), (5.1, 6.220e-07, 151.0), (10.8, 5.050e-07, 65.0),
]

# Yang, Gerya & Gulcher (2026, Nat. Geosci. 19:880, PMC13447105) Extended Data Table 3:
# Measured rift-valley widths (median, 25th, 75th percentile, km) & global chasmata extent (~40,000 km, ~8% area)
YANG2026_RIFT_WIDTHS_KM = {
    "Dali":   (192.0, 192.0, 224.0),  # flank uplift width: 112 (104-122) km
    "Ganis":  (192.0, 160.0, 212.0),  # flank uplift width: 160 (88-192) km
    "Devana": (192.0, 176.0, 224.0),  # flank uplift width: 184 (176-200) km
}


# =============================================================================
# 2. CORE THERMO-PHYSICAL & YSE FUNCTIONS
# =============================================================================

def H_radiogenic_uWm3(K_wtpct, U_ppm, Th_ppm, age_Ga=0.0, rho=RHO_C):
    """Volumetric radiogenic heat production (uW m^-3) using Van Schmus (1995) constants."""
    fU238 = 0.9928 * 2.0 ** (age_Ga / 4.468)
    fU235 = 0.0072 * 2.0 ** (age_Ga / 0.7038)
    fTh   = 1.0000 * 2.0 ** (age_Ga / 14.05)
    fK40  = 1.167e-4 * 2.0 ** (age_Ga / 1.248)
    h_U  = 9.46e-5 * fU238 + 5.69e-4 * fU235
    h_Th = 2.64e-5 * fTh
    h_K  = 2.92e-5 * fK40
    H_Wkg = (U_ppm * 1.0e-6) * h_U + (Th_ppm * 1.0e-6) * h_Th + (K_wtpct * 1.0e-2) * h_K
    return rho * H_Wkg * 1.0e6


def k_crust_Miao14(T_K):
    """Experimental gabbro thermal conductivity k_c(T) [W m^-1 K^-1], Miao et al. (2014) Table 5."""
    return 1.0 / (0.33727 + 2.7932e-4 * T_K)


def k_mantle_MJP05(T_K):
    """Olivine mantle thermal conductivity k_m(T) [W m^-1 K^-1], McKenzie et al. (2005) Eq. 5."""
    T_C = T_K - 273.15
    k_lat = 5.3 / (1.0 + 0.0015 * T_C)
    k_rad = np.maximum(
        0.0,
        1.753e-2 - 1.0365e-4 * T_K + 2.2451e-7 * T_K**2 - 3.4071e-11 * T_K**3,
    )
    return k_lat + k_rad


def T_basalt_solidus(z_m):
    """Dry basalt solidus temperature [K] (Hess & Head 1990 / Maia+2022)."""
    P_GPa = RHO_C * g_V * z_m * 1.0e-9
    return 1350.0 + 120.0 * P_GPa


def z_eclogite_km(T_K):
    """Basalt-to-eclogite transition depth [km] from Tian+2023 Table A1 (83 km at 1600 K, +1.76 MPa/K)."""
    P_ref = RHO_C * g_V * 83.0e3 * 1.0e-9
    P_ecl = P_ref + 1.76e-3 * (T_K - 1600.0)
    return (P_ecl * 1.0e9) / (RHO_C * g_V) * 1.0e-3


def T_ductile_bound(flow_key, sigma_MPa=10.0, eps_dot=1.0e-16):
    """Bounding isotherm T_b [K] where ductile stress equals sigma_MPa."""
    A, n, Q = FLOW_LAWS[flow_key]
    return Q / (R_GAS * np.log(A * (sigma_MPa**n) / eps_dot))


def ductile_stress_MPa(T_K, flow_key, eps_dot=1.0e-16):
    A, n, Q = FLOW_LAWS[flow_key]
    arg = np.minimum(Q / (n * R_GAS * np.maximum(T_K, 100.0)), 100.0)
    return np.minimum((eps_dot / A) ** (1.0 / n) * np.exp(arg), 1.0e6)


def byerlee_stress_MPa(z_m, Tc_m, mode="comp", mu=0.6):
    """Dry Coulomb/Byerlee brittle strength [MPa] with zero pore pressure."""
    P = np.where(
        z_m <= Tc_m,
        RHO_C * g_V * z_m,
        RHO_C * g_V * Tc_m + RHO_M * g_V * (z_m - Tc_m),
    ) * 1.0e-6
    sf = np.sqrt(1.0 + mu**2)
    return (2.0 * mu / (sf - mu)) * P if mode == "comp" else (2.0 * mu / (sf + mu)) * P


def compute_Te_YSE(
    z_grid,
    T_grid,
    Tc_m,
    crust_flow,
    mantle_flow="dry_dunite",
    eps_dot=1.0e-16,
    sigma_def=10.0,
    K_curv=0.0,
    concave_up=True,
):
    """
    Compute effective elastic thickness Te [m] from a 2-layer crust-mantle Yield-Strength Envelope:
    - K_curv == 0: zero-curvature mechanical thickness limit (coupled single plate vs
      Burov & Diament 1995 decoupled jelly-sandwich Te = (h_c^3 + h_m^3)^(1/3)).
    - K_curv > 0: exact McNutt (1984) / Burov & Diament (1995) zero-net-force bending-moment
      equivalence across coupled or decoupled neutral planes (concave_up=True places upper
      brittle lithosphere in compression; concave_up=False places it in extension).
    """
    sc = ductile_stress_MPa(T_grid, crust_flow, eps_dot)
    sm = ductile_stress_MPa(T_grid, mantle_flow, eps_dot)
    in_c = z_grid <= Tc_m
    in_m = z_grid > Tc_m

    z_c = z_grid[in_c]
    sc_c = sc[in_c]
    idx_w = np.where(sc_c < sigma_def)[0]
    if len(idx_w) == 0:
        h_c = Tc_m
    elif idx_w[0] == 0:
        h_c = 0.0
    else:
        i = idx_w[0]
        h_c = z_c[i - 1] + (z_c[i] - z_c[i - 1]) * (
            np.log(sc_c[i - 1] / sigma_def) / np.log(sc_c[i - 1] / sc_c[i])
        )

    T_moho = float(np.interp(Tc_m, z_grid, T_grid))
    sc_moho = float(ductile_stress_MPa(T_moho, crust_flow, eps_dot))

    z_m = z_grid[in_m]
    sm_m = sm[in_m]
    if len(sm_m) == 0 or sm_m[0] < sigma_def:
        z_bm = Tc_m
        h_m = 0.0
    else:
        idx_mw = np.where(sm_m < sigma_def)[0]
        if len(idx_mw) == 0:
            z_bm = z_m[-1]
        else:
            j = idx_mw[0]
            if j == 0:
                z_bm = Tc_m
            else:
                z_bm = z_m[j - 1] + (z_m[j] - z_m[j - 1]) * (
                    np.log(sm_m[j - 1] / sigma_def) / np.log(sm_m[j - 1] / sm_m[j])
                )
        h_m = max(0.0, z_bm - Tc_m)

    decoupled = bool((sc_moho < sigma_def) and (h_m > 0.0))

    if K_curv == 0.0:
        Te = (h_c**3 + h_m**3) ** (1.0 / 3.0) if decoupled else (z_bm if h_m > 0.0 else h_c)
        return Te, h_c, h_m, decoupled, T_moho

    sig_d = np.where(z_grid <= Tc_m, sc, sm)
    s_comp = np.minimum(byerlee_stress_MPa(z_grid, Tc_m, "comp", 0.6), sig_d) * 1.0e6
    s_ext  = np.minimum(byerlee_stress_MPa(z_grid, Tc_m, "ext",  0.6), sig_d) * 1.0e6
    s_top, s_bot = (s_comp, s_ext) if concave_up else (s_ext, s_comp)
    E_eff = E_YOUNG / (1.0 - NU_POIS**2)

    def layer_moment(zs, st, sb):
        if len(zs) < 4 or (zs[-1] - zs[0]) < 100.0:
            return 0.0
        def F_net(zn):
            sel = E_eff * K_curv * (zn - zs)
            sig = np.where(sel >= 0.0, np.minimum(sel, st), -np.minimum(-sel, sb))
            return trapezoid(sig, zs)
        zn = brentq(F_net, zs[0], zs[-1])
        sel = E_eff * K_curv * (zn - zs)
        sig = np.where(sel >= 0.0, np.minimum(sel, st), -np.minimum(-sel, sb))
        return max(0.0, float(trapezoid(sig * (zn - zs), zs)))

    if decoupled:
        mc = z_grid <= h_c
        mm = (z_grid >= Tc_m) & (z_grid <= z_bm)
        M_tot = layer_moment(z_grid[mc], s_top[mc], s_bot[mc]) + layer_moment(
            z_grid[mm], s_top[mm], s_bot[mm]
        )
    else:
        z_end = z_bm if h_m > 0.0 else h_c
        ma = z_grid <= z_end
        M_tot = layer_moment(z_grid[ma], s_top[ma], s_bot[ma])

    Te = (12.0 * M_tot / (E_eff * K_curv)) ** (1.0 / 3.0) if M_tot > 0.0 else 0.0
    return Te, h_c, h_m, decoupled, T_moho


def integrate_steady_conductive(
    z_grid, Fs_Wm2, Hc_Wm3, Tc_m, var_k=False, kc_const=2.0, km_const=3.0, k_scale=1.0
):
    """RK4 integration of steady 2-layer conductive geotherm with optional nonlinear k(T)."""
    T = np.zeros_like(z_grid)
    T[0] = T_S
    for i in range(len(z_grid) - 1):
        z0 = z_grid[i]
        dz = z_grid[i + 1] - z0
        def slope(zv, Tv):
            if zv <= Tc_m:
                return (Fs_Wm2 - Hc_Wm3 * zv) / (k_scale * k_crust_Miao14(Tv) if var_k else kc_const)
            return (Fs_Wm2 - Hc_Wm3 * Tc_m) / (k_scale * k_mantle_MJP05(Tv) if var_k else km_const)
        k1 = slope(z0, T[i])
        k2 = slope(z0 + 0.5 * dz, T[i] + 0.5 * dz * k1)
        k3 = slope(z0 + 0.5 * dz, T[i] + 0.5 * dz * k2)
        k4 = slope(z0 + dz, T[i] + dz * k3)
        T[i + 1] = T[i] + (dz / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    return T


def invert_Fs_conductive(
    Te_km,
    Tc_km=25.0,
    Hc_uW=0.45,
    crust_flow="dry_dunite",
    var_k=False,
    K_curv=0.0,
    eps_dot=1.0e-16,
    sigma_def=10.0,
    k_scale=1.0,
    concave_up=True,
    nz=1601,
):
    z_g = np.linspace(0.0, 160.0e3, nz)
    Tc_m = Tc_km * 1.0e3
    Hc = Hc_uW * 1.0e-6

    def resid(Fs_mW):
        T_g = integrate_steady_conductive(z_g, Fs_mW * 1.0e-3, Hc, Tc_m, var_k=var_k, k_scale=k_scale)
        Te, _, _, _, _ = compute_Te_YSE(
            z_g, T_g, Tc_m, crust_flow, eps_dot=eps_dot, sigma_def=sigma_def,
            K_curv=K_curv, concave_up=concave_up,
        )
        return Te * 1.0e-3 - Te_km

    Fs_sol = brentq(resid, 5.0, 300.0, xtol=1.0e-3)
    T_g = integrate_steady_conductive(z_g, Fs_sol * 1.0e-3, Hc, Tc_m, var_k=var_k, k_scale=k_scale)
    Te, hc, hm, dec, Tcb = compute_Te_YSE(
        z_g, T_g, Tc_m, crust_flow, eps_dot=eps_dot, sigma_def=sigma_def,
        K_curv=K_curv, concave_up=concave_up,
    )
    return {
        "Fs_mW": Fs_sol,
        "Fm_mW": Fs_sol - Hc_uW * Tc_km,
        "Qs_TW": Fs_sol * TW_PER_MWM2,
        "Qr_TW": (Hc_uW * Tc_km) * TW_PER_MWM2,
        "Qm_TW": (Fs_sol - Hc_uW * Tc_km) * TW_PER_MWM2,
        "hc_km": hc * 1.0e-3,
        "hm_km": hm * 1.0e-3,
        "dec": dec,
        "Tcb_K": Tcb,
    }


def invert_Fs_conductive_vec(
    Te_km,
    K_curv,
    Tc_km=22.5,
    Hc_uW=0.393,
    crust_flow="maryland_diab",
    eps_dot=1.0e-16,
    sigma_def=10.0,
    var_k=True,
    k_scale=1.0,
    concave_up=True,
):
    """Vectorized 2-layer YSE + nonlinear k(T) + zero-net-force McNutt inversion for arrays of (Te, K)."""
    Te_km, K_curv = np.broadcast_arrays(
        np.atleast_1d(np.asarray(Te_km, float)),
        np.atleast_1d(np.asarray(K_curv, float)),
    )
    N = Te_km.size
    Te_m = Te_km * 1.0e3
    Tc_m = Tc_km * 1.0e3
    Hc = Hc_uW * 1.0e-6
    A_m, n_m_fl, Q_m = FLOW_LAWS["dry_dunite"]
    A_c, n_c_fl, Q_c = FLOW_LAWS[crust_flow]
    Tb_m = Q_m / (R_GAS * np.log(A_m * (sigma_def ** n_m_fl) / eps_dot))
    Tb_c = Q_c / (R_GAS * np.log(A_c * (sigma_def ** n_c_fl) / eps_dot))

    z_c_pts = np.linspace(0.0, Tc_m, 91)
    z_m_pts = np.linspace(Tc_m, 160.0e3, 181)[1:]
    z_g = np.concatenate([z_c_pts, z_m_pts])
    dz_g = np.diff(z_g)
    in_c_g = z_g <= Tc_m
    in_m_g = z_g > Tc_m

    def eval_Te(Fs_Wm2):
        T = np.empty((N, len(z_g)))
        T[:, 0] = T_S
        Tc_cur = np.full(N, T_S)
        for i in range(len(z_g) - 1):
            z0 = z_g[i]
            dz = dz_g[i]
            in_cr = z0 < Tc_m
            def sl(zv, Tv):
                if in_cr:
                    return (Fs_Wm2 - Hc * zv) / (k_scale * k_crust_Miao14(Tv) if var_k else 2.0)
                return (Fs_Wm2 - Hc * Tc_m) / (k_scale * k_mantle_MJP05(Tv) if var_k else 3.0)
            k1 = sl(z0, Tc_cur)
            k2 = sl(z0 + 0.5 * dz, Tc_cur + 0.5 * dz * k1)
            k3 = sl(z0 + 0.5 * dz, Tc_cur + 0.5 * dz * k2)
            k4 = sl(z0 + dz, Tc_cur + dz * k3)
            Tc_cur = Tc_cur + (dz / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
            T[:, i + 1] = Tc_cur

        T_c_arr = T[:, in_c_g]
        T_m_arr = T[:, in_m_g]
        z_c_arr = z_g[in_c_g]
        z_m_arr = z_g[in_m_g]

        bc = T_c_arr >= Tb_c
        hwc = np.any(bc, axis=1)
        ic = np.argmax(bc, axis=1)
        h_c = np.full(N, Tc_m)
        mwc = hwc & (ic > 0)
        if np.any(mwc):
            r = np.where(mwc)[0]
            ii = ic[r]
            h_c[r] = z_c_arr[ii - 1] + (z_c_arr[ii] - z_c_arr[ii - 1]) * (
                (Tb_c - T_c_arr[r, ii - 1]) / np.maximum(T_c_arr[r, ii] - T_c_arr[r, ii - 1], 1.0e-9)
            )
        h_c[hwc & (ic == 0)] = 0.0

        T_cb = T[:, len(z_c_pts) - 1]
        bm = T_m_arr >= Tb_m
        hwm = np.any(bm, axis=1)
        im = np.argmax(bm, axis=1)
        z_bm = np.full(N, 160.0e3)
        mwm = hwm & (im > 0)
        if np.any(mwm):
            r = np.where(mwm)[0]
            jj = im[r]
            z_bm[r] = z_m_arr[jj - 1] + (z_m_arr[jj] - z_m_arr[jj - 1]) * (
                (Tb_m - T_m_arr[r, jj - 1]) / np.maximum(T_m_arr[r, jj] - T_m_arr[r, jj - 1], 1.0e-9)
            )
        z_bm[hwm & (im == 0)] = Tc_m
        z_bm = np.where(T_cb >= Tb_m, Tc_m, z_bm)
        h_m = np.maximum(0.0, z_bm - Tc_m)
        dec = (T_cb > Tb_c) & (h_m > 0.0)
        Te_0 = np.where(dec, (h_c**3 + h_m**3) ** (1.0 / 3.0), np.where(h_m > 0.0, z_bm, h_c))

        Te_out = Te_0.copy()
        has_K = K_curv > 0.0
        if np.any(has_K):
            rowsK = np.where(has_K)[0]
            E_eff = E_YOUNG / (1.0 - NU_POIS**2)
            sf = np.sqrt(1.0 + 0.6**2)
            u = np.linspace(0.0, 1.0, 101)[None, :]
            w = np.ones((1, 101))
            w[0, 0] = 0.5
            w[0, -1] = 0.5

            def moment_layer(rows_idx, z_start, z_end):
                M_k = len(rows_idx)
                if M_k == 0:
                    return np.zeros(0)
                L = np.maximum(z_end - z_start, 0.0)
                zs = z_start[:, None] + L[:, None] * u
                Ts = np.empty_like(zs)
                for ii, rr in enumerate(rows_idx):
                    Ts[ii] = np.interp(zs[ii], z_g, T[rr])
                in_cr = zs <= Tc_m
                P_MPa = np.where(
                    in_cr, RHO_C * g_V * zs, RHO_C * g_V * Tc_m + RHO_M * g_V * (zs - Tc_m)
                ) * 1.0e-6
                sb_c = (2.0 * 0.6 / (sf - 0.6)) * P_MPa
                sb_e = (2.0 * 0.6 / (sf + 0.6)) * P_MPa
                sd_c = np.minimum((eps_dot / A_c) ** (1.0 / n_c_fl) * np.exp(Q_c / (n_c_fl * R_GAS * Ts)), 1.0e6)
                sd_m = np.minimum((eps_dot / A_m) ** (1.0 / n_m_fl) * np.exp(Q_m / (n_m_fl * R_GAS * Ts)), 1.0e6)
                sd = np.where(in_cr, sd_c, sd_m)
                s_top = np.minimum(sb_c if concave_up else sb_e, sd) * 1.0e6
                s_bot = np.minimum(sb_e if concave_up else sb_c, sd) * 1.0e6
                Kv = K_curv[rows_idx, None]
                lo = z_start[:, None].copy()
                hi = z_end[:, None].copy()
                dz_u = (L / 100.0)[:, None]
                for _ in range(25):
                    mid = 0.5 * (lo + hi)
                    sel = E_eff * Kv * (mid - zs)
                    sig = np.where(sel >= 0.0, np.minimum(sel, s_top), -np.minimum(-sel, s_bot))
                    Fn = np.sum(sig * w, axis=1, keepdims=True) * dz_u
                    hi = np.where(Fn > 0.0, mid, hi)
                    lo = np.where(Fn <= 0.0, mid, lo)
                zn = 0.5 * (lo + hi)
                sel = E_eff * Kv * (zn - zs)
                sig = np.where(sel >= 0.0, np.minimum(sel, s_top), -np.minimum(-sel, s_bot))
                M_val = np.maximum(0.0, np.sum(sig * (zn - zs) * w, axis=1) * (L / 100.0))
                return np.where(L < 100.0, 0.0, M_val)

            r_coup = rowsK[~dec[rowsK]]
            r_dec  = rowsK[dec[rowsK]]
            if len(r_coup) > 0:
                ze = np.where(h_m[r_coup] > 0.0, z_bm[r_coup], h_c[r_coup])
                Mc = moment_layer(r_coup, np.zeros(len(r_coup)), ze)
                Te_out[r_coup] = (12.0 * Mc / (E_eff * K_curv[r_coup])) ** (1.0 / 3.0)
            if len(r_dec) > 0:
                M1 = moment_layer(r_dec, np.zeros(len(r_dec)), h_c[r_dec])
                M2 = moment_layer(r_dec, np.full(len(r_dec), Tc_m), z_bm[r_dec])
                Te_out[r_dec] = (12.0 * (M1 + M2) / (E_eff * K_curv[r_dec])) ** (1.0 / 3.0)
        return Te_out

    lo = np.full(N, 0.005)
    hi = np.full(N, 0.800)
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        te_mid = eval_Te(mid)
        lo = np.where(te_mid > Te_m, mid, lo)
        hi = np.where(te_mid <= Te_m, mid, hi)
    return 0.5 * (lo + hi) * 1.0e3


def solve_adv_intr_bvp(
    Fm_base_mW,
    V_tot_km3yr,
    eps_erupt,
    z_i_frac=0.90,
    sig_i_frac=0.05,
    Tc_km=25.0,
    Hc_uW=0.45,
    T_mag=1550.0,
    var_k=False,
    k_scale=1.0,
):
    """
    Exact 1-D nonlinear BVP solver for steady crustal advection + plutonic intrusion + conduction:
      d/dz(-k_c(T) dT/dz) + rho_c c_p v(z) dT/dz = H_c + rho_c (1-eps) v_tot g(z) [L_m + c_p(T_mag - T)]
    with v(z) = v_tot * [eps + (1-eps) * int_0^z g(z') dz'], T(0) = T_S, q_up(z_c) = Fm_base.
    """
    Tc_m = Tc_km * 1.0e3
    Hc = Hc_uW * 1.0e-6
    Fm_base = Fm_base_mW * 1.0e-3
    v_tot = (V_tot_km3yr * 1.0e9 / SEC_YR) / A_V
    z_i = z_i_frac * Tc_m
    sig_i = sig_i_frac * Tc_m

    z_tab = np.linspace(0.0, Tc_m, 2001)
    g_raw = np.exp(-0.5 * ((z_tab - z_i) / sig_i) ** 2)
    norm_g = trapezoid(g_raw, z_tab)
    G_tab = np.zeros_like(z_tab)
    G_tab[1:] = np.cumsum(0.5 * (g_raw[:-1] + g_raw[1:]) * np.diff(z_tab)) / norm_g

    def ode(z, y):
        T, q = y[0], y[1]
        k = (k_scale * k_crust_Miao14(T)) if var_k else 2.0
        gz = np.exp(-0.5 * ((z - z_i) / sig_i) ** 2) / norm_g
        Gz = np.interp(z, z_tab, G_tab)
        vz = v_tot * (eps_erupt + (1.0 - eps_erupt) * Gz)
        dTdz = q / k
        dqdz = (
            RHO_C * CP_C * vz * dTdz
            - Hc
            - RHO_C * (1.0 - eps_erupt) * v_tot * gz * (L_M + CP_C * (T_mag - T))
        )
        return np.vstack([dTdz, dqdz])

    def bc(ya, yb):
        return np.array([ya[0] - T_S, yb[1] - Fm_base])

    z_mesh = np.linspace(0.0, Tc_m, 251)
    y_init = np.vstack(
        [T_S + max(Fm_base, 0.005) / 2.0 * z_mesh, np.full_like(z_mesh, Fm_base + Hc * Tc_m)]
    )
    sol = solve_bvp(ode, bc, z_mesh, y_init, tol=1.0e-9, max_nodes=8000)
    assert sol.success, f"BVP failed: {sol.message}"

    z_m = np.linspace(Tc_m, 160.0e3, 1351)
    T_m = np.zeros_like(z_m)
    T_m[0] = sol.y[0, -1]
    for i in range(len(z_m) - 1):
        dz = z_m[i + 1] - z_m[i]
        def fm(Tv):
            return Fm_base / ((k_scale * k_mantle_MJP05(Tv)) if var_k else 3.0)
        k1 = fm(T_m[i])
        k2 = fm(T_m[i] + 0.5 * dz * k1)
        k3 = fm(T_m[i] + 0.5 * dz * k2)
        k4 = fm(T_m[i] + dz * k3)
        T_m[i + 1] = T_m[i] + (dz / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

    z_full = np.concatenate([sol.x, z_m[1:]])
    T_full = np.concatenate([sol.y[0], T_m[1:]])

    q_c0 = float(sol.y[1, 0])
    T_cb = float(sol.y[0, -1])
    q_ex = RHO_C * eps_erupt * v_tot * (L_M + CP_C * (T_mag - T_S))
    q_rad = Hc * Tc_m
    q_intr = RHO_C * (1.0 - eps_erupt) * v_tot * (L_M + CP_C * (T_mag - T_cb))
    q_bur = RHO_C * eps_erupt * v_tot * CP_C * (T_cb - T_S)
    q_mag_net = RHO_C * v_tot * (L_M + CP_C * (T_mag - T_cb))

    err_cond = abs(q_c0 - (Fm_base + q_rad + q_intr - q_bur))
    err_tot = abs((q_c0 + q_ex) - (Fm_base + q_rad + q_mag_net))

    return {
        "z": z_full,
        "T": T_full,
        "T_cb": T_cb,
        "q_c0_mW": q_c0 * 1.0e3,
        "q_ex_mW": q_ex * 1.0e3,
        "q_tot_mW": (q_c0 + q_ex) * 1.0e3,
        "q_m_base_mW": Fm_base_mW,
        "q_rad_mW": q_rad * 1.0e3,
        "q_intr_mW": q_intr * 1.0e3,
        "q_bur_mW": q_bur * 1.0e3,
        "q_mag_net_mW": q_mag_net * 1.0e3,
        "err_cons_Wm2": max(err_cond, err_tot),
    }


def invert_Fm_adv_intr(
    Te_target_km,
    V_tot_km3yr,
    eps_erupt,
    z_i_frac=0.90,
    crust_flow="maryland_diab",
    var_k=False,
    Tc_km=25.0,
    Hc_uW=0.45,
    K_curv=0.0,
    k_scale=1.0,
    eps_dot=1.0e-16,
):
    def resid(Fm_mW):
        r = solve_adv_intr_bvp(
            Fm_mW, V_tot_km3yr, eps_erupt, z_i_frac=z_i_frac, Tc_km=Tc_km,
            Hc_uW=Hc_uW, var_k=var_k, k_scale=k_scale,
        )
        Te, _, _, _, _ = compute_Te_YSE(
            r["z"], r["T"], Tc_km * 1.0e3, crust_flow, eps_dot=eps_dot, K_curv=K_curv
        )
        return Te * 1.0e-3 - Te_target_km

    Fm_sol = brentq(resid, 0.05, 80.0, xtol=1.0e-3)
    r = solve_adv_intr_bvp(
        Fm_sol, V_tot_km3yr, eps_erupt, z_i_frac=z_i_frac, Tc_km=Tc_km,
        Hc_uW=Hc_uW, var_k=var_k, k_scale=k_scale,
    )
    Te, _, _, dec, _ = compute_Te_YSE(
        r["z"], r["T"], Tc_km * 1.0e3, crust_flow, eps_dot=eps_dot, K_curv=K_curv
    )
    r["Te_km"] = Te * 1.0e-3
    r["dec"] = dec
    return r


def solve_adv_intr_vec(
    Te_km,
    Tc_km,
    Hc_uW,
    V_tot_km3yr,
    eps_erupt,
    z_i_frac,
    K_curv=0.0,
    k_scale=1.0,
    eps_dot=1.0e-16,
    sigma_def=10.0,
    T_mag=1550.0,
    crust_flow="maryland_diab",
    mantle_flow="dry_dunite",
    n_c=100,
    n_m=80,
):
    """
    Exact vectorized RK4 shooting solver for the coupled 1-D nonlinear advective-intrusive-
    conductive BVP + 2-layer YSE + McNutt bending moment. Shooting directly on surface
    conductive flux q0 = q_cond(0) turns the crustal BVP into an initial-value problem from z=0,
    enabling 10,000 coupled Monte Carlo realizations in seconds with <1e-6 W m^-2 conservation.
    """
    Te_km, Tc_km, Hc_uW, V_tot_km3yr, eps_erupt, z_i_frac, K_curv, k_scale, eps_dot = [
        np.atleast_1d(a)
        for a in np.broadcast_arrays(
            np.asarray(Te_km, float),
            np.asarray(Tc_km, float),
            np.asarray(Hc_uW, float),
            np.asarray(V_tot_km3yr, float),
            np.asarray(eps_erupt, float),
            np.asarray(z_i_frac, float),
            np.asarray(K_curv, float),
            np.asarray(k_scale, float),
            np.asarray(eps_dot, float),
        )
    ]
    N = Te_km.size
    Te_m = Te_km * 1.0e3
    Tc_m = Tc_km * 1.0e3
    Hc = Hc_uW * 1.0e-6
    v_tot = (V_tot_km3yr * 1.0e9 / SEC_YR) / A_V

    # Normalized crustal grid s in [0, 1] with RK4-consistent Simpson normalization of g(s)
    s_grid = np.linspace(0.0, 1.0, n_c + 1)
    ds = s_grid[1] - s_grid[0]
    sig_s = 0.05
    s_all = np.linspace(0.0, 1.0, 2 * n_c + 1)
    g_raw = np.exp(-0.5 * ((s_all[None, :] - z_i_frac[:, None]) / sig_s) ** 2)
    # Exact Simpson weights matching RK4 (1, 4, 2, 4, ..., 1) * (ds / 6)
    simp_w = np.ones(2 * n_c + 1)
    simp_w[1:-1:2] = 4.0
    simp_w[2:-1:2] = 2.0
    norm_s = np.sum(g_raw * simp_w[None, :], axis=1, keepdims=True) * (ds / 6.0)
    g_s = g_raw / norm_s
    # Cumulative integral G(s) using high-resolution sub-Simpson on each step
    G_s = np.zeros_like(g_s)
    for i in range(n_c):
        # Midpoint increment via quadratic fit on [2i, 2i+1, 2i+2]
        g0, g1, g2 = g_s[:, 2 * i], g_s[:, 2 * i + 1], g_s[:, 2 * i + 2]
        G_s[:, 2 * i + 1] = G_s[:, 2 * i] + (ds / 24.0) * (5.0 * g0 + 8.0 * g1 - g2)
        G_s[:, 2 * i + 2] = G_s[:, 2 * i] + (ds / 6.0) * (g0 + 4.0 * g1 + g2)

    A_m, n_m_fl, Q_m = FLOW_LAWS[mantle_flow]
    A_c, n_c_fl, Q_c = FLOW_LAWS[crust_flow]
    Tb_m = Q_m / (R_GAS * np.log(A_m * (sigma_def ** n_m_fl) / eps_dot))
    Tb_c = Q_c / (R_GAS * np.log(A_c * (sigma_def ** n_c_fl) / eps_dot))

    def eval_Te_from_q0(q0):
        T_c = np.empty((N, n_c + 1))
        T_c[:, 0] = T_S
        T = np.full(N, T_S)
        q = q0.copy()
        dz_c = Tc_m * ds

        def rhs_c(idx2, Tv, qv):
            k = k_scale * k_crust_Miao14(Tv)
            gz = g_s[:, idx2] / Tc_m
            Gz = G_s[:, idx2]
            vz = v_tot * (eps_erupt + (1.0 - eps_erupt) * Gz)
            dTdz = qv / k
            dqdz = (
                RHO_C * CP_C * vz * dTdz
                - Hc
                - RHO_C * (1.0 - eps_erupt) * v_tot * gz * (L_M + CP_C * (T_mag - Tv))
            )
            return dTdz, dqdz

        for i in range(n_c):
            k1T, k1q = rhs_c(2 * i, T, q)
            k2T, k2q = rhs_c(2 * i + 1, T + 0.5 * dz_c * k1T, q + 0.5 * dz_c * k1q)
            k3T, k3q = rhs_c(2 * i + 1, T + 0.5 * dz_c * k2T, q + 0.5 * dz_c * k2q)
            k4T, k4q = rhs_c(2 * i + 2, T + dz_c * k3T, q + dz_c * k3q)
            T = T + (dz_c / 6.0) * (k1T + 2.0 * k2T + 2.0 * k3T + k4T)
            q = q + (dz_c / 6.0) * (k1q + 2.0 * k2q + 2.0 * k3q + k4q)
            T_c[:, i + 1] = T

        T_cb = T
        Fm_base = q

        z_max = 140.0e3
        dz_m = (z_max - Tc_m) / n_m
        T_m = np.empty((N, n_m + 1))
        T_m[:, 0] = T_cb
        Tm_cur = T_cb.copy()
        Fm_pos = np.maximum(Fm_base, 1.0e-6)
        for i in range(n_m):
            k1 = Fm_pos / (k_scale * k_mantle_MJP05(Tm_cur))
            k2 = Fm_pos / (k_scale * k_mantle_MJP05(Tm_cur + 0.5 * dz_m * k1))
            k3 = Fm_pos / (k_scale * k_mantle_MJP05(Tm_cur + 0.5 * dz_m * k2))
            k4 = Fm_pos / (k_scale * k_mantle_MJP05(Tm_cur + dz_m * k3))
            Tm_cur = Tm_cur + (dz_m / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
            T_m[:, i + 1] = Tm_cur

        z_c_mat = Tc_m[:, None] * s_grid[None, :]
        z_m_mat = Tc_m[:, None] + np.linspace(0.0, 1.0, n_m + 1)[None, :] * (z_max - Tc_m)[:, None]
        z_full = np.concatenate([z_c_mat, z_m_mat[:, 1:]], axis=1)
        T_full = np.concatenate([T_c, T_m[:, 1:]], axis=1)

        below_c = T_c >= Tb_c[:, None]
        has_weak_c = np.any(below_c, axis=1)
        idx_c = np.argmax(below_c, axis=1)
        h_c = Tc_m.copy()
        m_wc = has_weak_c & (idx_c > 0)
        if np.any(m_wc):
            rows = np.where(m_wc)[0]
            ic = idx_c[rows]
            T0, T1 = T_c[rows, ic - 1], T_c[rows, ic]
            z0, z1 = z_c_mat[rows, ic - 1], z_c_mat[rows, ic]
            h_c[rows] = z0 + (z1 - z0) * (Tb_c[rows] - T0) / np.maximum(T1 - T0, 1.0e-9)
        h_c[has_weak_c & (idx_c == 0)] = 0.0

        below_m = T_m >= Tb_m[:, None]
        has_weak_m = np.any(below_m, axis=1)
        idx_m = np.argmax(below_m, axis=1)
        z_bm = np.full(N, z_max)
        m_wm = has_weak_m & (idx_m > 0)
        if np.any(m_wm):
            rows = np.where(m_wm)[0]
            im = idx_m[rows]
            T0, T1 = T_m[rows, im - 1], T_m[rows, im]
            z0, z1 = z_m_mat[rows, im - 1], z_m_mat[rows, im]
            z_bm[rows] = z0 + (z1 - z0) * (Tb_m[rows] - T0) / np.maximum(T1 - T0, 1.0e-9)
        z_bm[has_weak_m & (idx_m == 0)] = Tc_m[has_weak_m & (idx_m == 0)]
        z_bm = np.where(T_cb >= Tb_m, Tc_m, z_bm)
        h_m = np.maximum(0.0, z_bm - Tc_m)
        dec = (T_cb > Tb_c) & (h_m > 0.0)
        Te_0 = np.where(dec, (h_c**3 + h_m**3) ** (1.0 / 3.0), np.where(h_m > 0.0, z_bm, h_c))

        has_K = K_curv > 0.0
        Te_out = Te_0.copy()
        if np.any(has_K):
            rowsK = np.where(has_K)[0]
            E_eff = E_YOUNG / (1.0 - NU_POIS**2)
            sf = np.sqrt(1.0 + 0.6**2)
            u = np.linspace(0.0, 1.0, 101)[None, :]
            w = np.ones((1, 101))
            w[0, 0] = 0.5
            w[0, -1] = 0.5

            def moment_layer_vec(rows_idx, z_start, z_end_arr):
                M_k = len(rows_idx)
                if M_k == 0:
                    return np.zeros(0)
                L = np.maximum(z_end_arr - z_start, 0.0)
                zs = z_start[:, None] + L[:, None] * u
                Ts = np.empty_like(zs)
                for idx_r, r in enumerate(rows_idx):
                    Ts[idx_r] = np.interp(zs[idx_r], z_full[r], T_full[r])
                Tcr = Tc_m[rows_idx, None]
                in_cr = zs <= Tcr
                P_MPa = np.where(
                    in_cr, RHO_C * g_V * zs, RHO_C * g_V * Tcr + RHO_M * g_V * (zs - Tcr)
                ) * 1.0e-6
                sb_comp = (2.0 * 0.6 / (sf - 0.6)) * P_MPa
                sb_ext  = (2.0 * 0.6 / (sf + 0.6)) * P_MPa
                ed = eps_dot[rows_idx, None]
                arg_c = np.minimum(Q_c / (n_c_fl * R_GAS * np.maximum(Ts, 100.0)), 100.0)
                arg_m = np.minimum(Q_m / (n_m_fl * R_GAS * np.maximum(Ts, 100.0)), 100.0)
                sd_c = np.minimum((ed / A_c) ** (1.0 / n_c_fl) * np.exp(arg_c), 1.0e6)
                sd_m = np.minimum((ed / A_m) ** (1.0 / n_m_fl) * np.exp(arg_m), 1.0e6)
                sd = np.where(in_cr, sd_c, sd_m)
                sc = np.minimum(sb_comp, sd) * 1.0e6
                se = np.minimum(sb_ext, sd) * 1.0e6
                Kv = K_curv[rows_idx, None]
                lo_n = z_start[:, None].copy()
                hi_n = z_end_arr[:, None].copy()
                dz_u = (L / 100.0)[:, None]
                for _ in range(25):
                    mid = 0.5 * (lo_n + hi_n)
                    sel = E_eff * Kv * (mid - zs)
                    sig = np.where(sel >= 0.0, np.minimum(sel, sc), -np.minimum(-sel, se))
                    F_net = np.sum(sig * w, axis=1, keepdims=True) * dz_u
                    hi_n = np.where(F_net > 0.0, mid, hi_n)
                    lo_n = np.where(F_net <= 0.0, mid, lo_n)
                zn = 0.5 * (lo_n + hi_n)
                sel = E_eff * Kv * (zn - zs)
                sig = np.where(sel >= 0.0, np.minimum(sel, sc), -np.minimum(-sel, se))
                M_val = np.maximum(0.0, np.sum(sig * (zn - zs) * w, axis=1) * (L / 100.0))
                return np.where(L < 100.0, 0.0, M_val)

            r_coup = rowsK[~dec[rowsK]]
            r_dec = rowsK[dec[rowsK]]
            if len(r_coup) > 0:
                ze = np.where(h_m[r_coup] > 0.0, z_bm[r_coup], h_c[r_coup])
                Mc = moment_layer_vec(r_coup, np.zeros(len(r_coup)), ze)
                Te_out[r_coup] = (12.0 * Mc / (E_eff * K_curv[r_coup])) ** (1.0 / 3.0)
            if len(r_dec) > 0:
                M1 = moment_layer_vec(r_dec, np.zeros(len(r_dec)), h_c[r_dec])
                M2 = moment_layer_vec(r_dec, Tc_m[r_dec], z_bm[r_dec])
                Te_out[r_dec] = (12.0 * (M1 + M2) / (E_eff * K_curv[r_dec])) ** (1.0 / 3.0)

        return Te_out, T_cb, Fm_base, dec

    q_lo = np.full(N, 0.008)
    q_hi = np.full(N, 0.075)
    for _ in range(30):
        q_mid = 0.5 * (q_lo + q_hi)
        Te_mid, _, _, _ = eval_Te_from_q0(q_mid)
        q_lo = np.where(Te_mid > Te_m, q_mid, q_lo)
        q_hi = np.where(Te_mid <= Te_m, q_mid, q_hi)

    q0 = 0.5 * (q_lo + q_hi)
    Te_fin, T_cb, Fm_base, dec = eval_Te_from_q0(q0)

    q_rad = Hc * Tc_m
    q_ex = RHO_C * eps_erupt * v_tot * (L_M + CP_C * (T_mag - T_S))
    q_intr = RHO_C * (1.0 - eps_erupt) * v_tot * (L_M + CP_C * (T_mag - T_cb))
    q_bur = RHO_C * eps_erupt * v_tot * CP_C * (T_cb - T_S)
    q_tot = q0 + q_ex
    err_cons = float(np.max(np.abs(q0 - (Fm_base + q_rad + q_intr - q_bur))))
    return {
        "q0": q0,
        "Fm_base": Fm_base,
        "q_rad": q_rad,
        "q_intr": q_intr,
        "q_ex": q_ex,
        "q_bur": q_bur,
        "q_tot": q_tot,
        "T_cb": T_cb,
        "Te_km": Te_fin * 1.0e-3,
        "dec": dec,
        "err_cons": err_cons,
    }


def solve_transient_pde(
    tau_Myr,
    Tc_km=25.0,
    Hc_uW=0.45,
    T_m=1600.0,
    var_k=True,
    nz=601,
    nt=500,
    uniform_test=False,
):
    """Implicit 1-D transient cooling solver with quadratic time clustering and z_max=600 km."""
    z_max = 600.0e3
    z = np.linspace(0.0, z_max, nz)
    dz = z[1] - z[0]
    Tc_m = Tc_km * 1.0e3

    if uniform_test:
        rho = np.full(nz, RHO_M)
        cp = np.full(nz, CP_M)
        H = np.zeros(nz)
    else:
        rho = np.where(z <= Tc_m, RHO_C, RHO_M)
        cp = np.where(z <= Tc_m, CP_C, CP_M)
        H = np.where(z <= Tc_m, Hc_uW * 1.0e-6, 0.0)

    T = np.full(nz, T_m)
    T[0] = T_S
    t_end = tau_Myr * SEC_MYR
    t_grid = t_end * (np.linspace(0.0, 1.0, nt + 1) ** 2)
    C = rho * cp
    ab = np.zeros((3, nz))

    for step in range(nt):
        dt = t_grid[step + 1] - t_grid[step]
        if uniform_test:
            k = np.full(nz, 3.0)
        elif var_k:
            k = np.where(z <= Tc_m, k_crust_Miao14(T), k_mantle_MJP05(T))
        else:
            k = np.where(z <= Tc_m, 2.0, 3.0)
        kh = 0.5 * (k[:-1] + k[1:])
        fac = dt / (C[1:-1] * dz**2)
        ab[0, 2:] = -fac * kh[1:]
        ab[1, 1:-1] = 1.0 + fac * (kh[:-1] + kh[1:])
        ab[2, :-2] = -fac * kh[:-1]
        ab[0, 1] = 0.0
        ab[1, 0] = 1.0
        ab[2, -2] = 0.0
        ab[1, -1] = 1.0
        rhs = T.copy()
        rhs[0] = T_S
        rhs[-1] = T_m
        rhs[1:-1] = T[1:-1] + (dt / C[1:-1]) * H[1:-1]
        T = solve_banded((1, 1), ab, rhs)

    kf = (
        np.full(nz, 3.0)
        if uniform_test
        else (
            np.where(z <= Tc_m, k_crust_Miao14(T), k_mantle_MJP05(T))
            if var_k
            else np.where(z <= Tc_m, 2.0, 3.0)
        )
    )
    q_surf = float(kf[0] * (-3.0 * T[0] + 4.0 * T[1] - T[2]) / (2.0 * dz))
    E_cool = float(trapezoid(rho * cp * (T_m - T), z))
    q_bar_cool = E_cool / t_end
    q_bar_tot = q_bar_cool + (0.0 if uniform_test else Hc_uW * 1.0e-6 * Tc_m)
    Te_md = compute_Te_YSE(z, T, Tc_m, "maryland_diab")[0] * 1.0e-3
    Te_an = compute_Te_YSE(z, T, Tc_m, "plag_An75_R95")[0] * 1.0e-3
    return {
        "q_surf_mW": q_surf * 1.0e3,
        "q_bar_tot_mW": q_bar_tot * 1.0e3,
        "q_bar_cool_mW": q_bar_cool * 1.0e3,
        "Te_md_km": Te_md,
        "Te_an75_km": Te_an,
        "Tcb_K": float(np.interp(Tc_m, z, T)),
    }


def circle_strip_overlap_fraction(D_cor, W_strip, y_offset=0.0):
    """
    Exact geometric fraction of a circle of diameter D_cor whose center is offset by y_offset
    from the centerline of an infinite strip of width W_strip that lies inside the strip.
    For a centered circle (y_offset = 0, maximizing overlap), reduces to:
      eta_ov(u) = (2/pi) * [arcsin(u) + u * sqrt(1 - u^2)],  u = min(1, W_strip / D_cor).
    """
    R = 0.5 * D_cor
    a = np.clip((-0.5 * W_strip - y_offset) / R, -1.0, 1.0)
    b = np.clip((+0.5 * W_strip - y_offset) / R, -1.0, 1.0)
    F_a = a * np.sqrt(np.maximum(0.0, 1.0 - a**2)) + np.arcsin(a)
    F_b = b * np.sqrt(np.maximum(0.0, 1.0 - b**2)) + np.arcsin(b)
    return (F_b - F_a) / np.pi


def eval_corona_rift_excess(
    L_r, W_r, fa_r, dF_r, fa_c, f_off, D_c, dF_c, N_cor_tot=740.0, y_offset=0.0
):
    """
    Evaluate active chasmata rift trough excess, gross/net corona excess, and combined
    non-double-counted excess [TW] using circle-strip overlap geometry and exact
    inclusion-exclusion area capping A_ov = min(A_rift, A_cor*(1-f_off)*fa_r*eta_ov).
    Inputs L_r, W_r, D_c, y_offset in m; dF_r, dF_c in W m^-2.
    """
    A_rift = L_r * W_r * fa_r
    A_cor  = N_cor_tot * fa_c * np.pi * (0.5 * D_c) ** 2
    eta_ov = circle_strip_overlap_fraction(D_c, W_r, y_offset=y_offset)
    A_ov   = np.minimum(A_rift, A_cor * (1.0 - f_off) * fa_r * eta_ov)

    dQ_rift = A_rift * dF_r * 1.0e-12
    dQ_cor_gross = A_cor * dF_c * 1.0e-12
    dQ_cor_net = (A_cor * dF_c - A_ov * np.minimum(dF_c, dF_r)) * 1.0e-12
    dQ_comb = dQ_rift + dQ_cor_net
    return {
        "dQ_rift": dQ_rift,
        "dQ_cor_gross": dQ_cor_gross,
        "dQ_cor_net": dQ_cor_net,
        "dQ_comb": dQ_comb,
        "A_rift_pct": 100.0 * A_rift / A_V,
        "A_cor_pct": 100.0 * A_cor / A_V,
        "eta_ov": eta_ov,
    }


def compute_corona_rift_excess_mc(
    rng,
    N_mc,
    dF_rift_lo_mW,
    dF_rift_hi_mW,
    dF_cor_lo_mW,
    dF_cor_hi_mW,
    L_rift_lo_km=30_000.0,
    L_rift_hi_km=50_000.0,
    W_rift_lo_km=160.0,
    W_rift_hi_km=250.0,
    f_act_rift_lo=0.50,
    f_act_rift_hi=0.86,
    f_act_cor_lo=0.28,
    f_act_cor_hi=0.69,
    f_off_lo=0.38,
    f_off_hi=0.69,
    D_cor_lo_km=220.0,
    D_cor_hi_km=300.0,
    N_cor_tot=740.0,
    random_offset=False,
):
    """
    Derive combined localized corona + chasmata rift excess heat loss [TW] from published
    observational geometry and re-inverted Smrekar+2023 Table 1 & Table 3 flexure fluxes,
    using circle-strip overlap subtraction with strict inclusion-exclusion area capping.
    """
    L_r = rng.uniform(L_rift_lo_km * 1.0e3, L_rift_hi_km * 1.0e3, N_mc)
    W_r = rng.uniform(W_rift_lo_km * 1.0e3, W_rift_hi_km * 1.0e3, N_mc)
    fa_r = rng.uniform(f_act_rift_lo, f_act_rift_hi, N_mc)
    dF_r = rng.uniform(dF_rift_lo_mW, dF_rift_hi_mW, N_mc) * 1.0e-3

    fa_c = rng.uniform(f_act_cor_lo, f_act_cor_hi, N_mc)
    f_off = rng.uniform(f_off_lo, f_off_hi, N_mc)
    D_c = rng.uniform(D_cor_lo_km * 1.0e3, D_cor_hi_km * 1.0e3, N_mc)
    dF_c = rng.uniform(dF_cor_lo_mW, dF_cor_hi_mW, N_mc) * 1.0e-3
    y_off = rng.uniform(-0.5 * W_r, 0.5 * W_r) if random_offset else 0.0

    out = eval_corona_rift_excess(
        L_r, W_r, fa_r, dF_r, fa_c, f_off, D_c, dF_c, N_cor_tot=N_cor_tot, y_offset=y_off
    )
    # Inclusion-exclusion & monotonicity invariants: max(rift, cor_gross) <= comb <= rift + cor_gross
    assert np.all(out["dQ_cor_net"] >= -1.0e-12)
    assert np.all(out["dQ_comb"] <= out["dQ_rift"] + out["dQ_cor_gross"] + 1.0e-12)
    assert np.all(out["dQ_comb"] >= np.maximum(out["dQ_rift"], out["dQ_cor_gross"]) - 1.0e-12)
    return out


def pct_summary(arr):
    p5, p16, p50, p84, p95 = np.percentile(arr, [5, 16, 50, 84, 95])
    return p50, p16, p84, p5, p95, float(np.min(arr)), float(np.max(arr))


# =============================================================================
# 3. MAIN VERIFICATION SUITE
# =============================================================================

def main():
    t0 = time.time()
    print("=" * 92)
    print("PC-7802 STANDALONE QUANTITATIVE VERIFICATION: VENUS LITHOSPHERIC HEAT LOSS")
    print("=" * 92)
    dT_per_TW = 1.0e12 * SEC_GYR / (M_SIL * CP_M)
    print(f"A_V = {A_V:.4e} m^2 | M_sil = {M_SIL:.3e} kg | dT_m/dt = {dT_per_TW:.2f} K/Gyr/TW")
    print(
        f"Bulk Venus Q_rad = {Q_RAD_BULK_LO:.2f} - {Q_RAD_BULK_HI:.2f} TW "
        f"(pyrolite {Q_RAD_BULK_MID:.2f} TW; {Q_RAD_BULK_LO/TW_PER_MWM2:.1f}-{Q_RAD_BULK_HI/TW_PER_MWM2:.1f} mW m^-2)"
    )

    # -------------------------------------------------------------------------
    # CHECK 1: Exact reproduction of Ruiz et al. (2026) benchmarks
    # -------------------------------------------------------------------------
    print("\n[1] EXACT REPRODUCTION OF RUIZ ET AL. (2026, Comms Earth Env 7:286)")
    Tb_dun_16 = T_ductile_bound("dry_dunite", 10.0, 1.0e-16)
    Tb_dun_15 = T_ductile_bound("dry_dunite", 10.0, 1.0e-15)
    H_ruiz_0 = H_radiogenic_uWm3(0.4, 0.6, 2.0, 0.0)
    H_ruiz_1 = H_radiogenic_uWm3(0.4, 0.6, 2.0, 1.0)
    r_nom = invert_Fs_conductive(40.5, 25.0, 0.45, "dry_dunite", False, 0.0, 1.0e-16)
    r_hc0 = invert_Fs_conductive(40.5, 25.0, 0.00, "dry_dunite", False, 0.0, 1.0e-16)
    r_f15 = invert_Fs_conductive(40.5, 25.0, 0.45, "dry_dunite", False, 0.0, 1.0e-15)
    r_t20 = invert_Fs_conductive(40.0, 20.0, 0.45, "dry_dunite", False, 0.0, 1.0e-16)
    r_t25 = invert_Fs_conductive(40.0, 25.0, 0.45, "dry_dunite", False, 0.0, 1.0e-16)

    print(f"  Dry dunite T_b(10 MPa): 1e-16 s^-1 -> {Tb_dun_16:.1f} K | 1e-15 s^-1 -> {Tb_dun_15:.1f} K")
    print(f"  Venera/Vega basaltic mean H_c (0-1 Ga): {H_ruiz_0:.3f} - {H_ruiz_1:.3f} uW m^-3 (Ruiz26: 0.36-0.44)")
    print(f"  Nominal (Te=40.5, Tc=25, Hc=0.45): Fs={r_nom['Fs_mW']:.2f} mW/m2 ({r_nom['Qs_TW']:.2f} TW), Qm={r_nom['Qm_TW']:.2f} TW (Ruiz26: 31.2, 14.4, 9.2)")
    print(f"  Zero H_c (Hc=0.00):                Fs={r_hc0['Fs_mW']:.2f} mW/m2 ({r_hc0['Qs_TW']:.2f} TW) (Ruiz26: 11.0 TW)")
    print(f"  Fast strain (1e-15 s^-1):          Fs={r_f15['Fs_mW']:.2f} mW/m2 ({r_f15['Qs_TW']:.2f} TW) (Ruiz26: 34.0, 15.6 TW)")
    print(f"  Tc=20 vs 25 km at Te=40 km:        delta Fs = +{r_t20['Fs_mW'] - r_t25['Fs_mW']:.2f} mW/m2 (Ruiz26: +0.3)")

    assert abs(H_ruiz_0 - 0.363) < 0.005 and abs(H_ruiz_1 - 0.440) < 0.005
    assert abs(r_nom["Qs_TW"] - 14.32) < 0.05 and abs(r_nom["Qm_TW"] - 9.15) < 0.05
    assert abs(r_hc0["Qs_TW"] - 10.98) < 0.05 and abs(r_f15["Qs_TW"] - 15.64) < 0.05

    # -------------------------------------------------------------------------
    # CHECK 2: 2-Layer Rheology, Decoupling, Nonlinear k(T), Curvature & Tian+23 Forward Test
    # -------------------------------------------------------------------------
    print("\n[2] 2-LAYER YSE RHEOLOGY + NONLINEAR k(T) + CURVATURE AUDIT (Te=40.5 km, Tc=25 km)")
    for k in ["dry_dunite", "maryland_diab", "columbia_diab", "dry_anorthite", "plag_An75_R95", "plag_An75_T23"]:
        print(
            f"  Flow law {k:14s}: T_b(10 MPa, 1e-16) = {T_ductile_bound(k, 10.0, 1e-16):6.1f} K | "
            f"(50 MPa) = {T_ductile_bound(k, 50.0, 1e-16):6.1f} K"
        )
    assert abs(T_ductile_bound("plag_An75_R95") - T_ductile_bound("plag_An75_T23")) < 2.0

    audit_cases = [
        ("Ruiz26 baseline (dunite, const k, K=0)",        "dry_dunite",    False, 0.0,   10.0),
        ("Dry Maryland diabase + Miao14/MJP05 k(T), K=0", "maryland_diab", True,  0.0,   10.0),
        ("Dry Columbia diabase + Miao14/MJP05 k(T), K=0", "columbia_diab", True,  0.0,   10.0),
        ("Dry Anorthite (RD00) + Miao14/MJP05 k(T), K=0", "dry_anorthite", True,  0.0,   10.0),
        ("Plagioclase An75 (R95) + const k, K=0",         "plag_An75_R95", False, 0.0,   10.0),
        ("Plagioclase An75 (T23) + Miao14/MJP05 k(T)",    "plag_An75_T23", True,  0.0,   10.0),
        ("Dry Maryland diabase + k(T), K=5e-8 m^-1",      "maryland_diab", True,  5e-8,  10.0),
        ("Dry Maryland diabase + k(T), K=1e-7 m^-1",      "maryland_diab", True,  1e-7,  10.0),
        ("Plagioclase An75 (R95) + k(T), K=5e-8 m^-1",    "plag_An75_R95", True,  5e-8,  10.0),
        ("Dry Maryland diabase + k(T), sigma_def=50 MPa", "maryland_diab", True,  0.0,   50.0),
    ]
    audit_out = {}
    for label, fl, vk, Kc, sdef in audit_cases:
        res = invert_Fs_conductive(40.5, 25.0, 0.45, fl, vk, Kc, 1.0e-16, sdef)
        audit_out[label] = res
        print(
            f"  {label:48s} | Fs={res['Fs_mW']:5.2f} ({res['Qs_TW']:5.2f} TW) | "
            f"Qm={res['Qm_TW']:5.2f} TW | hc={res['hc_km']:4.1f} hm={res['hm_km']:4.1f} "
            f"dec={'YES' if res['dec'] else 'NO ':3s} Tcb={res['Tcb_K']:6.1f}K"
        )
    assert audit_out["Plagioclase An75 (T23) + Miao14/MJP05 k(T)"]["dec"] is True
    assert audit_out["Dry Maryland diabase + Miao14/MJP05 k(T), K=0"]["dec"] is False
    assert audit_out["Plagioclase An75 (T23) + Miao14/MJP05 k(T)"]["Qm_TW"] < 5.25

    print("\n  Provincial crust-mantle coupling check (Tc=25 km, BAT Tc=27 km, Hc=0.45, Miao14/MJP05 k(T), K=0):")
    for pname, te_p, tc_p in [
        ("North Plains (Romeo+26)", 36.4, 25.0),
        ("South Plains (Romeo+26)", 44.0, 25.0),
        ("BAT Plains   (Romeo+26)", 55.5, 27.0),
        ("Alpha Regio  (Maia+22)",  20.0, 25.0),
        ("Coronae mean (Smrekar23)",11.0, 25.0),
    ]:
        r_md = invert_Fs_conductive(te_p, tc_p, 0.45, "maryland_diab", True, 0.0)
        r_cd = invert_Fs_conductive(te_p, tc_p, 0.45, "columbia_diab", True, 0.0)
        r_da = invert_Fs_conductive(te_p, tc_p, 0.45, "dry_anorthite", True, 0.0)
        r_an = invert_Fs_conductive(te_p, tc_p, 0.45, "plag_An75_R95", True, 0.0)
        print(
            f"    {pname:25s} (Te={te_p:4.1f}): "
            f"MD={r_md['Fs_mW']:5.1f}[{'D' if r_md['dec'] else 'C'}] | "
            f"Col={r_cd['Fs_mW']:5.1f}[{'D' if r_cd['dec'] else 'C'}] | "
            f"Anorth={r_da['Fs_mW']:5.1f}[{'D' if r_da['dec'] else 'C'}] | "
            f"An75={r_an['Fs_mW']:5.1f}[{'D' if r_an['dec'] else 'C'}]"
        )

    print("\n  Forward Te test on Tian+2023 preferred model E20P03Pl (Fs=44.37 mW/m^2, Tc=36.7 km):")
    z_g = np.linspace(0.0, 160.0e3, 1601)
    T_sol_367 = T_basalt_solidus(36.7e3)
    for fl in ["plag_An75_T23", "columbia_diab", "maryland_diab"]:
        for vk in [False, True]:
            Tg = integrate_steady_conductive(z_g, 44.37e-3, 0.45e-6, 36.7e3, var_k=vk)
            Te, hc, hm, dec, Tcb = compute_Te_YSE(z_g, Tg, 36.7e3, fl, eps_dot=1.0e-16)
            print(
                f"    {fl:14s} var_k={str(vk):5s}: Te={Te*1e-3:5.2f} km (hc={hc*1e-3:4.1f}, hm={hm*1e-3:4.1f}), "
                f"Tcb={Tcb:6.1f} K (basalt solidus={T_sol_367:.0f} K)"
            )
            if fl == "plag_An75_T23":
                assert Te * 1.0e-3 < 3.0

    # -------------------------------------------------------------------------
    # CHECK 3: Exact Conservation Theorem (Theorem 1), Moho Ceiling (Theorem 2) & Vec Benchmark
    # -------------------------------------------------------------------------
    print("\n[3] EXACT ADVECTIVE-INTRUSIVE-CONDUCTIVE CONSERVATION & MOHO SUPPORT CEILING")
    Tc_25 = 25.0e3
    Hc_045 = 0.45e-6
    Fs_ad_const = (2.0 * (Tb_dun_16 - T_S) / Tc_25 + 0.5 * Hc_045 * Tc_25) * 1.0e3
    a_m, b_m = 0.33727, 2.7932e-4
    I_miao = (1.0 / b_m) * np.log((a_m + b_m * Tb_dun_16) / (a_m + b_m * T_S))
    Fs_ad_miao = (I_miao / Tc_25 + 0.5 * Hc_045 * Tc_25) * 1.0e3
    print(f"  Theorem 2 Moho ceiling (const k_c=2.0): {Fs_ad_const:.2f} mW/m2 ({Fs_ad_const*TW_PER_MWM2:.2f} TW)")
    print(f"  Theorem 2 Moho ceiling (Miao14 k_c(T)): {Fs_ad_miao:.2f} mW/m2 ({Fs_ad_miao*TW_PER_MWM2:.2f} TW)")
    R_c = 25.0e3 / 2.0
    R_m = 15.5e3 / 3.0
    phi_m = R_m / (R_c + R_m)
    print(f"  Moho intrusion sensitivity factor phi_m = {phi_m:.4f} (dT_cb/dq_intr = {R_c*R_m/(R_c+R_m)*1e-3:.2f} K per mW/m2)")
    assert abs(Fs_ad_const * TW_PER_MWM2 - 18.11) < 0.05
    assert abs(Fs_ad_miao * TW_PER_MWM2 - 15.50) < 0.05

    print("\n  Exact inverse BVP solutions at fixed Te=40.5 km (Miao14/MJP05 k(T), Dry Maryland Diabase):")
    bvp_cases = [
        ("Stagnant (V=0)",                          0.0,   0.20, 0.90),
        ("Tian23/G26 (V_ex=1.6, eps=0.2 -> V=8)",   8.0,   0.20, 0.90),
        ("G26 mean  (V_ex=1.6, eps=0.1 -> V=16)",  16.0,   0.10, 0.90),
        ("Sulcanese-lo (V_ex=5, eps=0.2 -> V=25)", 25.0,   0.20, 0.90),
        ("Sulcanese-lo (V_ex=5, eps=0.1 -> V=50)", 50.0,   0.10, 0.90),
        ("Mid-crustal (V_ex=5, eps=0.1, zi=0.5)",  50.0,   0.10, 0.50),
        ("Sulcanese-hi (V_ex=15, eps=0.2->V=75)",  75.0,   0.20, 0.90),
        ("Heat-pipe (V_ex=100, eps=1.0 -> V=100)",100.0,   1.00, 0.90),
    ]
    max_cons_err = 0.0
    max_vec_diff = 0.0
    for label, Vtot, eps, zif in bvp_cases:
        r = invert_Fm_adv_intr(40.5, Vtot, eps, z_i_frac=zif, crust_flow="maryland_diab", var_k=True)
        max_cons_err = max(max_cons_err, r["err_cons_Wm2"])
        if Vtot <= 50.0:
            rv = solve_adv_intr_vec(40.5, 25.0, 0.45, Vtot, eps, zif, K_curv=0.0)
            max_vec_diff = max(max_vec_diff, abs(rv["q_tot"][0] * 1.0e3 - r["q_tot_mW"]))
        Qt = r["q_tot_mW"] * TW_PER_MWM2
        Qc0 = r["q_c0_mW"] * TW_PER_MWM2
        Qr = r["q_rad_mW"] * TW_PER_MWM2
        Qmb = r["q_m_base_mW"] * TW_PER_MWM2
        Qi = r["q_intr_mW"] * TW_PER_MWM2
        Qex = r["q_ex_mW"] * TW_PER_MWM2
        Qman = Qt - Qr
        z_ecl = z_eclogite_km(r["T_cb"])
        print(
            f"    {label:40s} | Qt={Qt:5.2f} (Qc0={Qc0:5.2f} Qr={Qr:4.2f} Qmb={Qmb:4.2f} "
            f"Qi={Qi:4.2f} Qex={Qex:5.2f}) | Qman={Qman:5.2f}TW Tcb={r['T_cb']:6.1f}K z_ecl={z_ecl:4.1f}km"
        )
    # Cross-check vectorized solver with finite curvature K=5e-8 m^-1
    rv_k5 = solve_adv_intr_vec(40.5, 25.0, 0.45, 0.0, 0.15, 0.90, K_curv=5.0e-8)
    diff_k5 = abs(rv_k5["q0"][0] * 1.0e3 - audit_out["Dry Maryland diabase + k(T), K=5e-8 m^-1"]["Fs_mW"])
    print(f"  Max Theorem 1 conservation residual across all BVP runs: {max_cons_err:.2e} W m^-2")
    print(f"  Vectorized RK4-shooting vs scipy solve_bvp max diff:     {max_vec_diff:.2e} mW m^-2 (K=5e-8 diff: {diff_k5:.2e} mW m^-2)")
    assert max_cons_err < 1.0e-8
    assert max_vec_diff < 5.0e-3 and diff_k5 < 1.0e-2

    kappa_c = 2.0 / (RHO_C * CP_C)
    V_Pe1_km3yr = (kappa_c / Tc_25) * A_V * SEC_YR * 1.0e-9
    Q_Pe1_TW = (RHO_C * (V_Pe1_km3yr * 1.0e9 / SEC_YR) * (L_M + CP_C * (1550.0 - T_S))) * 1.0e-12
    print(f"  Heat-pipe Pe=1 threshold (Tc=25 km): V_extr >= {V_Pe1_km3yr:.1f} km^3/yr -> Q_extr >= {Q_Pe1_TW:.1f} TW")
    assert V_Pe1_km3yr > 300.0

    # -------------------------------------------------------------------------
    # CHECK 4: Monte Carlo Venera/Vega Crustal Radiogenic Separation
    # -------------------------------------------------------------------------
    print("\n[4] MONTE CARLO VENERA/VEGA CRUSTAL RADIOGENIC HEAT & DEPLETED MANTLE BUDGET")
    rng = np.random.default_rng(42)
    N_rad = 50_000
    bas_sites = [LANDER_HPE[k] for k in ["Venera 9", "Venera 10", "Vega 1", "Vega 2"]]
    K_s = np.mean([np.clip(rng.normal(s[0], s[1], N_rad), 0.05, None) for s in bas_sites], axis=0)
    U_s = np.mean([np.clip(rng.normal(s[2], s[3], N_rad), 0.05, None) for s in bas_sites], axis=0)
    Th_s = np.mean([np.clip(rng.normal(s[4], s[5], N_rad), 0.10, None) for s in bas_sites], axis=0)
    age_s = rng.uniform(0.0, 0.75, N_rad)
    H_bas_mc = H_radiogenic_uWm3(K_s, U_s, Th_s, age_s)
    v8 = LANDER_HPE["Venera 8"]
    H_v8_mc = H_radiogenic_uWm3(
        np.clip(rng.normal(v8[0], v8[1], N_rad), 0.5, None),
        np.clip(rng.normal(v8[2], v8[3], N_rad), 0.2, None),
        np.clip(rng.normal(v8[4], v8[5], N_rad), 1.0, None),
        age_s,
    )
    Tc_rad_mc = rng.uniform(20.0, 25.0, N_rad)
    Q_cr_bas = H_bas_mc * 1.0e-6 * A_V * (Tc_rad_mc * 1.0e3) * 1.0e-12
    Q_cr_hyb = 0.92 * Q_cr_bas + 0.08 * H_v8_mc * 1.0e-6 * A_V * 35.0e3 * 1.0e-12

    H_med, H_16, H_84 = np.percentile(H_bas_mc, [50, 16, 84])
    Qb_med, Qb_16, Qb_84 = np.percentile(Q_cr_bas, [50, 16, 84])
    Qh_med, Qh_16, Qh_84 = np.percentile(Q_cr_hyb, [50, 16, 84])
    enrich_hi = (H_med * 1.0e-6 / RHO_C) / (Q_RAD_BULK_HI * 1.0e12 / M_SIL)
    enrich_lo = (H_med * 1.0e-6 / RHO_C) / (Q_RAD_BULK_LO * 1.0e12 / M_SIL)
    print(f"  Basaltic 4-lander H_c:         {H_med:.3f} [{H_16:.3f}, {H_84:.3f}] uW m^-3 (68% CI)")
    print(f"  Q_crust,rad (basalt 20-25 km): {Qb_med:.2f} [{Qb_16:.2f}, {Qb_84:.2f}] TW (enrichment {enrich_hi:.1f}x-{enrich_lo:.1f}x BSE)")
    print(f"  Q_crust,rad (+8% V8 tesserae): {Qh_med:.2f} [{Qh_16:.2f}, {Qh_84:.2f}] TW")
    print(f"  Depleted mantle Q_mantle,rad:  {Q_RAD_BULK_LO - Qb_med:.2f} - {Q_RAD_BULK_HI - Qb_med:.2f} TW (at median basalt crust)")
    assert 3.3 < Qb_16 < Qb_med < Qb_84 < 5.0

    # -------------------------------------------------------------------------
    # CHECK 5: Provincial Decomposition, Jensen Convexity, and DIRECT DERIVATION
    #          of Combined Corona + Chasmata Rift Excess (Reviewer Request 2)
    # -------------------------------------------------------------------------
    print("\n[5] PROVINCIAL DECOMPOSITION & DERIVED CORONA + CHASMATA RIFT EXCESS")
    A_V_km2 = A_V * 1.0e-6
    mapped_sum = sum(v[0] for v in ROMEO_PLAINS_KM2.values()) / A_V_km2
    scale_pl = 0.77 / mapped_sum
    f_N = (ROMEO_PLAINS_KM2["North Plains"][0] / A_V_km2) * scale_pl
    f_S = (ROMEO_PLAINS_KM2["South Plains"][0] / A_V_km2) * scale_pl
    f_B = (ROMEO_PLAINS_KM2["BAT Plains"][0]   / A_V_km2) * scale_pl
    provinces = [
        ("North Volcanic Plains", f_N, 36.4, 25.0, 5.0e-8),
        ("South Volcanic Plains", f_S, 44.0, 25.0, 5.0e-8),
        ("BAT Volcanic Plains",   f_B, 55.5, 27.0, 5.0e-8),
        ("Volcanic Rises",        0.1000, 38.0, 28.0, 1.0e-7),
        ("Tesserae / Plateaus",   0.0800, 20.0, 32.0, 2.2e-7),
        ("Active Chasmata Rifts", 0.0500, 14.0, 22.0, 2.0e-7),
    ]
    assert abs(sum(p[1] for p in provinces) - 1.0) < 1.0e-9
    Te_prov_mean = sum(p[1] * p[2] for p in provinces)
    Te_plains_mean = (f_N * 36.4 + f_S * 44.0 + f_B * 55.5) / 0.77
    print(f"  6-province area-weighted mean Te = {Te_prov_mean:.2f} km (77% plains mean Te = {Te_plains_mean:.2f} km)")

    for label, fl, vk, use_K in [
        ("Ruiz26-equiv (dunite, const-k, K=0)",      "dry_dunite",    False, False),
        ("Dry Maryland Diabase + k(T), K=0",         "maryland_diab", True,  False),
        ("Dry Maryland Diabase + k(T) + finite K",   "maryland_diab", True,  True),
        ("Dry Columbia Diabase + k(T) + finite K",   "columbia_diab", True,  True),
        ("Plagioclase An75     + k(T), K=0",         "plag_An75_R95", True,  False),
        ("Plagioclase An75     + k(T) + finite K",   "plag_An75_R95", True,  True),
    ]:
        Qs_t = Qr_t = Qm_t = 0.0
        for _, af, te, tc, Kc_p in provinces:
            r = invert_Fs_conductive(te, tc, 0.45, fl, vk, Kc_p if use_K else 0.0, nz=801)
            Qs_t += af * r["Qs_TW"]
            Qr_t += af * r["Qr_TW"]
            Qm_t += af * r["Qm_TW"]
        print(
            f"  {label:42s}: Q_cond={Qs_t:5.2f} TW ({Qs_t/TW_PER_MWM2:4.1f} mW/m2) = "
            f"Q_rad {Qr_t:4.2f} ({100*Qr_t/Qs_t:4.1f}%) + Q_man {Qm_t:5.2f} TW ({100*Qm_t/Qs_t:4.1f}%)"
        )

    # Large-scale provincial Jensen convexity excess: compare 3 plains separately vs plains mean Te
    r_pl_N = invert_Fs_conductive(36.4, 22.5, H_med, "maryland_diab", True, 0.0, nz=801)
    r_pl_S = invert_Fs_conductive(44.0, 22.5, H_med, "maryland_diab", True, 0.0, nz=801)
    r_pl_B = invert_Fs_conductive(55.5, 24.5, H_med, "maryland_diab", True, 0.0, nz=801)
    Tc_pl_mean = 22.5 + (f_B / 0.77) * 2.0
    r_pl_hom = invert_Fs_conductive(Te_plains_mean, Tc_pl_mean, H_med, "maryland_diab", True, 0.0, nz=801)
    dQ_jensen_plains = ((f_N * r_pl_N["Qs_TW"] + f_S * r_pl_S["Qs_TW"] + f_B * r_pl_B["Qs_TW"]) / 0.77) - r_pl_hom["Qs_TW"]
    dQ_jensen_ruiz = 14.40 - r_nom["Qs_TW"]  # Ruiz+2026 pixel-averaged map (14.4) vs mean-Te (14.32)
    print(f"  Large-scale Jensen convexity excess: +{dQ_jensen_ruiz:.2f} TW (Ruiz26 map vs mean-Te) to +{dQ_jensen_plains:.2f} TW (Romeo26 N/S/BAT plains)")
    assert 0.05 < dQ_jensen_ruiz < 0.12 and 0.10 < dQ_jensen_plains < 0.22

    # --- 5b. Direct re-inversion of Smrekar+2023 Table 3 (7 rifts) & Table 1 (87 coronae) ---
    F_bg_ref = float(invert_Fs_conductive_vec(40.5, 0.0, 22.5, H_med, "maryland_diab", 1.0e-16)[0])
    r_Te = np.array([x[1] for x in SMREKAR_RIFTS_T3])
    r_K  = np.array([x[3] for x in SMREKAR_RIFTS_T3])
    r_Tm_s23 = np.array([x[2] for x in SMREKAR_RIFTS_T3])
    # Reproduce Ruiz+2026 corrected linear gradients on Smrekar Table 3 (Parga 42-59, Dali 14-53 at k=2)
    F_r_ruiz_k2 = 2.0 * (1013.0 - 737.0) / r_Tm_s23
    assert abs(np.min(F_r_ruiz_k2[2:]) - 41.6) < 0.5 and abs(np.max(F_r_ruiz_k2[2:]) - 59.0) < 0.5
    assert abs(np.min(F_r_ruiz_k2[:2]) - 13.8) < 0.5 and abs(np.max(F_r_ruiz_k2[:2]) - 52.9) < 0.5

    r_fs_col16_dn = invert_Fs_conductive_vec(r_Te, r_K, 22.5, H_med, "columbia_diab", 1.0e-16, concave_up=False)
    r_fs_md16_dn  = invert_Fs_conductive_vec(r_Te, r_K, 22.5, H_med, "maryland_diab", 1.0e-16, concave_up=False)
    r_fs_md16_up  = invert_Fs_conductive_vec(r_Te, r_K, 22.5, H_med, "maryland_diab", 1.0e-16, concave_up=True)
    r_fs_md15_up  = invert_Fs_conductive_vec(r_Te, r_K, 22.5, H_med, "maryland_diab", 1.0e-15, concave_up=True)
    act6 = np.array([0, 2, 3, 4, 5, 6])  # 6 active rift profiles (DaliRift2 is relaxed/cool)

    dF_rift_lo = float(np.maximum(0.0, r_fs_col16_dn - F_bg_ref).mean())
    dF_rift_mid = float(np.maximum(0.0, r_fs_md16_up - F_bg_ref).mean())
    dF_rift_hi = float(np.maximum(0.0, r_fs_md15_up[act6] - F_bg_ref).mean())

    print(f"\n  Re-inversion of Smrekar+2023 Table 3 Chasmata Rifts (N=7, measured Te & K; F_bg={F_bg_ref:.2f} mW/m^2):")
    for idx_r, (nm, te, _, kap, _) in enumerate(SMREKAR_RIFTS_T3):
        print(
            f"    {nm:10s} (Te={te:5.2f} km, K={kap:.2e}): Col16(dn)={r_fs_col16_dn[idx_r]:5.1f} | "
            f"MD16(dn)={r_fs_md16_dn[idx_r]:5.1f} | MD16(up)={r_fs_md16_up[idx_r]:5.1f} | "
            f"MD15(up)={r_fs_md15_up[idx_r]:5.1f} mW/m^2"
        )
    print(f"    -> Derived rift excess dF_rift range: {dF_rift_lo:.1f} (Col16 dn, all 7) to {dF_rift_hi:.1f} mW/m^2 (MD15 up, 6 active; MD16 up all-7={dF_rift_mid:.1f})")

    c_Te = np.array([x[0] for x in SMREKAR_CORONAE_T1])
    c_K  = np.array([x[1] for x in SMREKAR_CORONAE_T1])
    c_D  = np.array([x[2] for x in SMREKAR_CORONAE_T1])
    c_fs_col16_dn = invert_Fs_conductive_vec(c_Te, c_K, 22.5, H_med, "columbia_diab", 1.0e-16, concave_up=False)
    c_fs_md16_dn  = invert_Fs_conductive_vec(c_Te, c_K, 22.5, H_med, "maryland_diab", 1.0e-16, concave_up=False)
    c_fs_md16_up  = invert_Fs_conductive_vec(c_Te, c_K, 22.5, H_med, "maryland_diab", 1.0e-16, concave_up=True)
    c_fs_md15_up  = invert_Fs_conductive_vec(c_Te, c_K, 22.5, H_med, "maryland_diab", 1.0e-15, concave_up=True)

    dF_cor_lo = float(np.maximum(0.0, c_fs_col16_dn - F_bg_ref).mean())
    dF_cor_mid = float(np.maximum(0.0, c_fs_md16_up - F_bg_ref).mean())
    dF_cor_hi = float(np.maximum(0.0, c_fs_md15_up - F_bg_ref).mean())
    dF_cor_aw_mid = float(np.sum(np.maximum(0.0, c_fs_md16_up - F_bg_ref) * c_D**2) / np.sum(c_D**2))

    # Also compare zero-curvature corona heat flow at Te=11 km (for continuity with check [2])
    r_cor_md = invert_Fs_conductive(11.0, 25.0, 0.45, "maryland_diab", True, 0.0)
    r_cor_cd = invert_Fs_conductive(11.0, 25.0, 0.45, "columbia_diab", True, 0.0)
    r_cor_an = invert_Fs_conductive(11.0, 25.0, 0.45, "plag_An75_R95", True, 0.0)
    print(f"\n  Re-inversion of Smrekar+2023 Table 1 Coronae (N={len(c_Te)} valid profiles, measured Te & K):")
    print(f"    Col16(dn): mean Fs={c_fs_col16_dn.mean():5.1f} (med {np.median(c_fs_col16_dn):4.1f}) -> mean dF={dF_cor_lo:4.1f} mW/m^2")
    print(f"    MD16 (dn): mean Fs={c_fs_md16_dn.mean():5.1f} (med {np.median(c_fs_md16_dn):4.1f}) -> mean dF={np.maximum(0.0, c_fs_md16_dn-F_bg_ref).mean():4.1f} mW/m^2")
    print(f"    MD16 (up): mean Fs={c_fs_md16_up.mean():5.1f} (med {np.median(c_fs_md16_up):4.1f}) -> mean dF={dF_cor_mid:4.1f} (area-wt {dF_cor_aw_mid:4.1f}) mW/m^2")
    print(f"    MD15 (up): mean Fs={c_fs_md15_up.mean():5.1f} (med {np.median(c_fs_md15_up):4.1f}) -> mean dF={dF_cor_hi:4.1f} mW/m^2")
    print(f"    Zero-curvature K=0 check at Te=11 km: MD={r_cor_md['Fs_mW']:.1f}, Col={r_cor_cd['Fs_mW']:.1f}, An75={r_cor_an['Fs_mW']:.1f} mW/m^2")

    # --- 5c. Derived Corona + Rift Excess MC (N=10,000, shared into Section [7]!) ---
    N_mc = 10_000
    rng_cr = np.random.default_rng(101)
    # Rift trough geometry: L_rift ~ U(30,000, 50,000) km (Yang+2026 / Price & Suppe 1995: ~40,000 km +/- 25%),
    # W_rift ~ U(160, 250) km (Yang+2026 ED Table 3 measured valley width IQR 160-224 km up to 250 km inner flank),
    # f_act_rift ~ U(0.50, 0.86) [Assumption grounded in 6/7=86% hot Smrekar Table 3 profiles].
    cr_base = compute_corona_rift_excess_mc(
        rng_cr, N_mc, dF_rift_lo, dF_rift_hi, dF_cor_lo, dF_cor_hi,
        L_rift_lo_km=30_000.0, L_rift_hi_km=50_000.0,
        W_rift_lo_km=160.0, W_rift_hi_km=250.0,
        f_act_rift_lo=0.50, f_act_rift_hi=0.86,
        f_act_cor_lo=0.28, f_act_cor_hi=0.69,
        f_off_lo=0.38, f_off_hi=0.69,
        D_cor_lo_km=220.0, D_cor_hi_km=300.0,
        N_cor_tot=740.0,
    )
    print("\n  Derived Localized Corona + Chasmata Rift Excess (exact circle-strip overlap, N=10,000):")
    for lbl, arr in [
        ("Active chasmata rift trough dQ_rift",     cr_base["dQ_rift"]),
        ("Active coronae (gross, before overlap)",  cr_base["dQ_cor_gross"]),
        ("Active coronae (net, non-overlapping)",   cr_base["dQ_cor_net"]),
        ("COMBINED dQ_corona+rift (baseline)",      cr_base["dQ_comb"]),
    ]:
        med, p16, p84, p5, p95, mn, mx = pct_summary(arr)
        print(f"    {lbl:40s}: med={med:.2f} | 68%=[{p16:.2f}, {p84:.2f}] | 90%=[{p5:.2f}, {p95:.2f}] | min-max=[{mn:.2f}, {mx:.2f}] TW")
    ar_med, ar_16, ar_84, _, _, _, _ = pct_summary(cr_base["A_rift_pct"])
    ac_med, ac_16, ac_84, _, _, _, _ = pct_summary(cr_base["A_cor_pct"])
    ov_med, ov_16, ov_84, _, _, _, _ = pct_summary(cr_base["eta_ov"])
    print(f"    Geometry diagnostics (68% CI): A_rift={ar_med:.2f}% [{ar_16:.2f}%, {ar_84:.2f}%], A_cor={ac_med:.2f}% [{ac_16:.2f}%, {ac_84:.2f}%], eta_ov={ov_med:.2f} [{ov_16:.2f}, {ov_84:.2f}]")

    # 5d. Sensitivity tests on corona + rift assumptions (broad 8% belt, L_rift=55,000 km, f_act_rift, all-740 active)
    rng_s = np.random.default_rng(102)
    # Broad rift-belt sensitivity: Price & Suppe 1995 / Yang+2026 8% area (5-8% span) at 0.5 * dF_rift across flanks+trough
    A_belt = rng_s.uniform(0.05, 0.08, N_mc) * A_V
    fa_r_s = rng_s.uniform(0.50, 0.86, N_mc)
    dF_r_s = rng_s.uniform(dF_rift_lo, dF_rift_hi, N_mc) * 1.0e-3
    fa_c_s = rng_s.uniform(0.28, 0.69, N_mc)
    f_off_s = rng_s.uniform(0.38, 0.69, N_mc)
    D_c_s = rng_s.uniform(220.0e3, 300.0e3, N_mc)
    dF_c_s = rng_s.uniform(dF_cor_lo, dF_cor_hi, N_mc) * 1.0e-3
    A_cor_s = 740.0 * fa_c_s * np.pi * (0.5 * D_c_s) ** 2
    A_belt_act = A_belt * fa_r_s
    A_ov_belt = np.minimum(A_belt_act, A_cor_s * (1.0 - f_off_s) * fa_r_s)
    dQ_rift_belt = A_belt_act * (0.5 * dF_r_s) * 1.0e-12
    dQ_comb_belt = dQ_rift_belt + (A_cor_s * dF_c_s - A_ov_belt * np.minimum(dF_c_s, 0.5 * dF_r_s)) * 1.0e-12
    cr_off = compute_corona_rift_excess_mc(
        np.random.default_rng(105), N_mc, dF_rift_lo, dF_rift_hi, dF_cor_lo, dF_cor_hi,
        random_offset=True,
    )
    cr_55k = compute_corona_rift_excess_mc(
        np.random.default_rng(103), N_mc, dF_rift_lo, dF_rift_hi, dF_cor_lo, dF_cor_hi,
        L_rift_lo_km=55_000.0, L_rift_hi_km=55_000.0,
    )
    cr_all740 = compute_corona_rift_excess_mc(
        np.random.default_rng(104), N_mc, dF_rift_lo, dF_rift_hi, dF_cor_lo, dF_cor_hi,
        f_act_cor_lo=1.0, f_act_cor_hi=1.0,
    )
    print("  Assumption sensitivity tests for dQ_corona+rift:")
    for lbl, arr in [
        ("Broad rift belt (5-8% area, 0.5*dF_rift)", dQ_comb_belt),
        ("Laterally offset coronae y0~U(-Wr/2,Wr/2)", cr_off["dQ_comb"]),
        ("Extended rift length L_rift = 55,000 km",  cr_55k["dQ_comb"]),
        ("Extreme upper: all 740 coronae active",    cr_all740["dQ_comb"]),
    ]:
        med, p16, p84, p5, p95, _, _ = pct_summary(arr)
        print(f"    {lbl:42s}: med={med:.2f} | 68%=[{p16:.2f}, {p84:.2f}] | 90%=[{p5:.2f}, {p95:.2f}] TW")
    print(f"    Offset corona median overlap fraction eta_ov = {np.median(cr_off['eta_ov']):.2f} (vs centered {ov_med:.2f})")
    # 1-D sensitivity to assumed active rift fraction f_act_rift in {0.25, 0.50, 0.70, 0.86, 1.00}
    sens_fa = []
    for fa_val in [0.25, 0.50, 0.70, 0.86, 1.00]:
        s_tmp = compute_corona_rift_excess_mc(
            np.random.default_rng(200), 4000, dF_rift_lo, dF_rift_hi, dF_cor_lo, dF_cor_hi,
            f_act_rift_lo=fa_val, f_act_rift_hi=fa_val,
        )
        sens_fa.append((fa_val, float(np.median(s_tmp["dQ_rift"])), float(np.median(s_tmp["dQ_comb"]))))
    print("    f_act_rift sweep (med dQ_rift / med dQ_comb): " + " | ".join(
        f"f={v:.2f}->{dr:.2f}/{dc:.2f} TW" for v, dr, dc in sens_fa
    ))

    # -------------------------------------------------------------------------
    # CHECK 6: Transient Episodic-Overturn Cooling & North-South Crater-Age Test
    # -------------------------------------------------------------------------
    print("\n[6] TRANSIENT POST-OVERTURN COOLING & NORTH-SOUTH DICHOTOMY AGE TEST")
    bench = solve_transient_pde(500.0, uniform_test=True, nz=1201, nt=800)
    kappa_u = 3.0 / (RHO_M * CP_M)
    qs_ana = 3.0 * (1600.0 - T_S) / np.sqrt(np.pi * kappa_u * 500.0 * SEC_MYR) * 1.0e3
    rel_qs = abs(bench["q_surf_mW"] - qs_ana) / qs_ana
    rel_qb = abs(bench["q_bar_tot_mW"] - 2.0 * qs_ana) / (2.0 * qs_ana)
    print(f"  Analytical half-space benchmark (500 Myr): qs err={rel_qs:.2e}, qbar err={rel_qb:.2e}")
    assert rel_qs < 1.0e-3 and rel_qb < 1.0e-3

    for lbl, key_te, vk in [
        ("Dry Maryland Diabase (coupled, const-k)", "Te_md_km",   False),
        ("Dry Maryland Diabase (coupled, var-k)",   "Te_md_km",   True),
        ("Plagioclase An75 (decoupled, const-k)",   "Te_an75_km", False),
        ("Plagioclase An75 (decoupled, var-k)",     "Te_an75_km", True),
    ]:
        tN = brentq(lambda t: solve_transient_pde(t, var_k=vk)[key_te] - 36.4, 50.0, 900.0, xtol=0.1)
        tS = brentq(lambda t: solve_transient_pde(t, var_k=vk)[key_te] - 44.0, 50.0, 900.0, xtol=0.1)
        tG = brentq(lambda t: solve_transient_pde(t, var_k=vk)[key_te] - 40.5, 50.0, 900.0, xtol=0.1)
        rG = solve_transient_pde(tG, var_k=vk)
        younger_pct = 100.0 * (1.0 - tN / tS)
        print(
            f"  {lbl:42s}: tau_N={tN:5.1f}, tau_S={tS:5.1f} Myr (N younger by {younger_pct:4.1f}% > 13% CI!) | "
            f"tau_G={tG:5.1f} Myr, Q_now={rG['q_surf_mW']*TW_PER_MWM2:5.2f} TW, Q_bar={rG['q_bar_tot_mW']*TW_PER_MWM2:5.2f} TW"
        )
        assert younger_pct > 17.0

    # -------------------------------------------------------------------------
    # CHECK 7: Joint Coupled Global Heat-Loss Uncertainty Propagation (Reviewer Requests 1 & 2)
    # -------------------------------------------------------------------------
    print("\n[7] JOINT COUPLED GLOBAL HEAT-LOSS PROPAGATION, CORRELATIONS & EXTREMAL BOUNDS")
    rng_g = np.random.default_rng(7802)
    # Sample ALL fundamental physical inputs jointly (N = 10,000):
    # [Observed] Venera 9/10 & Vega 1/2 K, U, Th with 1-sigma errors, surface age 0-0.75 Ga
    K_g  = np.mean([np.clip(rng_g.normal(s[0], s[1], N_mc), 0.05, None) for s in bas_sites], axis=0)
    U_g  = np.mean([np.clip(rng_g.normal(s[2], s[3], N_mc), 0.05, None) for s in bas_sites], axis=0)
    Th_g = np.mean([np.clip(rng_g.normal(s[4], s[5], N_mc), 0.10, None) for s in bas_sites], axis=0)
    age_g = rng_g.uniform(0.0, 0.75, N_mc)
    Hc_mc = H_radiogenic_uWm3(K_g, U_g, Th_g, age_g)
    # [Observed] Mean crustal thickness Tc in [20, 25] km (Maia & Wieczorek 2022; Ruiz+2026)
    Tc_mc = rng_g.uniform(20.0, 25.0, N_mc)
    # [Observed] Global mean Te in Ruiz+2026 Bouguer-coherence framework: N(40.5, 1.5^2) trunc [37.5, 43.5] km
    Te_mc = np.clip(rng_g.normal(40.5, 1.5, N_mc), 37.5, 43.5)
    # [Experimental] Conductivity factor k_scale ~ U(0.95, 1.15) on Miao14/MJP05 (spans -5% to Ruiz const k=2/3)
    ks_mc = rng_g.uniform(0.95, 1.15, N_mc)
    # [Assumption] Background plains curvature K_bg ~ U(0, 5e-8) m^-1 (Ruiz26 K=0 upper limit to gentle plains bend)
    K_mc  = rng_g.uniform(0.0, 5.0e-8, N_mc)
    # [Geophysical range / Assumption] Strain rate log10(eps_dot) ~ U(-16.5, -15.5) centered on 1e-16 s^-1
    ed_mc = 10.0 ** rng_g.uniform(-16.5, -15.5, N_mc)
    # [Observed / Modeled] Extrusive volcanic flux V_extr ~ U(0.5, 5.0) km^3/yr (SO2/crater/Tian23/Garcia26/Sulcanese-lo)
    Vex_mc = rng_g.uniform(0.5, 5.0, N_mc)
    # [Assumption / Terrestrial analog] Eruption efficiency eps ~ U(0.10, 0.25) (Crisp 1984; Tian+2023)
    eps_mc = rng_g.uniform(0.10, 0.25, N_mc)
    Vtot_mc = Vex_mc / eps_mc
    # [Assumption] Lower-crustal to Moho plutonic emplacement depth z_i/z_c ~ U(0.70, 0.95)
    zi_mc = rng_g.uniform(0.70, 0.95, N_mc)
    # [Derived in Section 5] Localized corona + rift excess & large-scale provincial Jensen convexity excess
    dQ_cr_mc = cr_base["dQ_comb"]
    dQ_jen_mc = rng_g.uniform(dQ_jensen_ruiz, dQ_jensen_plains, N_mc)
    # [Observed / Mass-scaled BSE] Bulk Venus radiogenic production Q_rad,bulk ~ U(11.17, 16.14) TW
    Q_rad_bulk_mc = rng_g.uniform(Q_RAD_BULK_LO, Q_RAD_BULK_HI, N_mc)

    t_mc0 = time.time()
    mc_out = solve_adv_intr_vec(
        Te_mc, Tc_mc, Hc_mc, Vtot_mc, eps_mc, zi_mc,
        K_curv=K_mc, k_scale=ks_mc, eps_dot=ed_mc,
    )
    assert mc_out["err_cons"] < 1.0e-5
    tw_fac = A_V * 1.0e-12
    Q_cr_mc  = mc_out["q_rad"] * tw_fac
    Q_mb_mc  = mc_out["Fm_base"] * tw_fac
    Q_in_mc  = mc_out["q_intr"] * tw_fac
    Q_ex_mc  = mc_out["q_ex"] * tw_fac
    Q_bu_mc  = mc_out["q_bur"] * tw_fac
    Q_tot_mc = mc_out["q_tot"] * tw_fac + dQ_cr_mc + dQ_jen_mc
    Q_man_mc = Q_tot_mc - Q_cr_mc
    Q_cond_share_mc = 100.0 * (Q_tot_mc - Q_ex_mc) / Q_tot_mc
    Q_crust_share_mc = 100.0 * Q_cr_mc / Q_tot_mc
    Q_man_share_mc = 100.0 * Q_man_mc / Q_tot_mc
    Q_mb_tot_share_mc = 100.0 * Q_mb_mc / Q_tot_mc
    Q_mb_man_share_mc = 100.0 * Q_mb_mc / Q_man_mc
    Ur_bulk_mc = Q_rad_bulk_mc / Q_tot_mc
    Ur_man_mc = (Q_rad_bulk_mc - Q_cr_mc) / Q_man_mc
    dTm_dt_mc = (Q_rad_bulk_mc - Q_tot_mc) * dT_per_TW  # >0 warming, <0 cooling

    # Exact sample-by-sample Theorem 1 + heterogeneity closure check
    mc_closure_err = float(
        np.max(np.abs((Q_cr_mc + Q_mb_mc + Q_in_mc + dQ_cr_mc + dQ_jen_mc + Q_ex_mc - Q_bu_mc) - Q_tot_mc))
    )
    assert mc_closure_err < 1.0e-5
    print(f"  Coupled nonlinear BVP+YSE Monte Carlo (N={N_mc:,}, elapsed {time.time()-t_mc0:.2f} s, max closure err={mc_closure_err:.2e} TW):")
    mc_table = [
        ("Total surface Q_tot (TW)",       Q_tot_mc),
        ("Mean surface flux Fs (mW/m^2)",  Q_tot_mc / TW_PER_MWM2),
        ("Crustal radiogenic Q_crust,rad", Q_cr_mc),
        ("Deep mantle total Q_mantle,tot", Q_man_mc),
        ("  Basal mantle cond Q_m,cond",   Q_mb_mc),
        ("  Plutonic intr+delam Q_intr",   Q_in_mc),
        ("  Corona+rift excess dQ_cr",     dQ_cr_mc),
        ("  Provincial Jensen dQ_Jensen",  dQ_jen_mc),
        ("  Direct extrusive Q_extr",      Q_ex_mc),
        ("  Extrusive burial -Q_burial",   Q_bu_mc),
        ("Surface conductive share (%)",   Q_cond_share_mc),
        ("Crustal radiogenic share (%)",   Q_crust_share_mc),
        ("Deep mantle total share (%)",    Q_man_share_mc),
        ("Basal cond share of Q_tot (%)",  Q_mb_tot_share_mc),
        ("Basal cond share of mantle (%)", Q_mb_man_share_mc),
        ("Bulk Urey ratio Ur_bulk",        Ur_bulk_mc),
        ("Mantle Urey ratio Ur_mantle",    Ur_man_mc),
        ("Mantle drift dT_m/dt (K/Gyr)",   dTm_dt_mc),
    ]
    for lbl, arr in mc_table:
        med, p16, p84, p5, p95, mn, mx = pct_summary(arr)
        print(f"    {lbl:32s}: med={med:6.2f} | 68%=[{p16:6.2f}, {p84:6.2f}] | 90%=[{p5:6.2f}, {p95:6.2f}] | MC min-max=[{mn:6.2f}, {mx:6.2f}]")

    # Component correlation & naive endpoint sum comparison (directly answering Reviewer Request 1!)
    corr_mb_in = float(np.corrcoef(Q_mb_mc, Q_in_mc)[0, 1])
    corr_mb_cr = float(np.corrcoef(Q_mb_mc, Q_cr_mc)[0, 1])
    # Also compute partial anti-correlation at fixed (Te, K, k_scale, eps_dot) to expose pure Theorem 1 coupling:
    mc_fix = solve_adv_intr_vec(
        np.full(2000, 40.5), Tc_mc[:2000], Hc_mc[:2000], Vtot_mc[:2000], eps_mc[:2000], zi_mc[:2000],
        K_curv=np.full(2000, 2.5e-8), k_scale=np.full(2000, 1.05), eps_dot=np.full(2000, 1.0e-16),
    )
    corr_fix_mb_in = float(np.corrcoef(mc_fix["Fm_base"], mc_fix["q_intr"])[0, 1])
    corr_fix_mb_cr = float(np.corrcoef(mc_fix["Fm_base"], mc_fix["q_rad"])[0, 1])

    comps_pos = [Q_cr_mc, Q_mb_mc, Q_in_mc, dQ_cr_mc, dQ_jen_mc, Q_ex_mc]
    naive_68_lo = sum(float(np.percentile(a, 16)) for a in comps_pos) - float(np.percentile(Q_bu_mc, 84))
    naive_68_hi = sum(float(np.percentile(a, 84)) for a in comps_pos) - float(np.percentile(Q_bu_mc, 16))
    naive_90_lo = sum(float(np.percentile(a,  5)) for a in comps_pos) - float(np.percentile(Q_bu_mc, 95))
    naive_90_hi = sum(float(np.percentile(a, 95)) for a in comps_pos) - float(np.percentile(Q_bu_mc,  5))
    q_p5, q_p16, q_p50, q_p84, q_p95 = np.percentile(Q_tot_mc, [5, 16, 50, 84, 95])
    print("\n  Anti-correlation & Naive Endpoint Summation Audit (Reviewer Request 1):")
    print(f"    Full-MC correlations:           Corr(Q_m,cond, Q_intr) = {corr_mb_in:+.3f} | Corr(Q_m,cond, Q_crust,rad) = {corr_mb_cr:+.3f}")
    print(f"    Fixed-(Te,K,k) correlations:    Corr(Q_m,cond, Q_intr) = {corr_fix_mb_in:+.3f} | Corr(Q_m,cond, Q_crust,rad) = {corr_fix_mb_cr:+.3f}")
    print(f"    Naive sum of marginal 68% ends: [{naive_68_lo:.2f}, {naive_68_hi:.2f}] TW (width {naive_68_hi-naive_68_lo:.2f}) vs coupled 68% CI [{q_p16:.2f}, {q_p84:.2f}] TW (width {q_p84-q_p16:.2f})")
    print(f"    Naive sum of marginal 90% ends: [{naive_90_lo:.2f}, {naive_90_hi:.2f}] TW (width {naive_90_hi-naive_90_lo:.2f}) vs coupled 90% CI [{q_p5:.2f}, {q_p95:.2f}] TW (width {q_p95-q_p5:.2f})")
    assert corr_mb_in < -0.25 and corr_mb_cr < -0.20
    assert (naive_90_hi - naive_90_lo) > 2.0 * (q_p95 - q_p5)

    # 7d. Deterministic extremal-corner bounds (all inputs simultaneously at heat-loss min / max)
    # Using 5th/95th pct of Venera/Vega H_c (which is Gaussian-sampled) & exact endpoints of uniform ranges
    H_p5, H_p95 = np.percentile(Hc_mc, [5, 95])
    # Exact deterministic extremal corners of the 8-D corona+rift box (all 2^8 = 256 vertices)
    cr_bounds = [
        (30_000.0e3, 50_000.0e3),
        (160.0e3, 250.0e3),
        (0.50, 0.86),
        (dF_rift_lo * 1.0e-3, dF_rift_hi * 1.0e-3),
        (0.28, 0.69),
        (0.38, 0.69),
        (220.0e3, 300.0e3),
        (dF_cor_lo * 1.0e-3, dF_cor_hi * 1.0e-3),
    ]
    grids = np.meshgrid(*cr_bounds, indexing="ij")
    cr_corners = eval_corona_rift_excess(*(g.ravel() for g in grids), N_cor_tot=740.0)
    dQ_cr_det_lo = float(np.min(cr_corners["dQ_comb"]))
    dQ_cr_det_hi = float(np.max(cr_corners["dQ_comb"]))
    assert dQ_cr_det_lo <= float(np.min(cr_base["dQ_comb"])) + 1.0e-12
    assert dQ_cr_det_hi >= float(np.max(cr_base["dQ_comb"])) - 1.0e-12
    c_lo = invert_Fm_adv_intr(
        43.5, 0.5 / 0.25, 0.25, z_i_frac=0.95, crust_flow="maryland_diab",
        var_k=True, Tc_km=20.0, Hc_uW=float(H_p5), K_curv=5.0e-8, k_scale=0.95, eps_dot=10.0 ** (-16.5),
    )
    c_hi = invert_Fm_adv_intr(
        37.5, 5.0 / 0.10, 0.10, z_i_frac=0.70, crust_flow="maryland_diab",
        var_k=True, Tc_km=25.0, Hc_uW=float(H_p95), K_curv=0.0, k_scale=1.15, eps_dot=10.0 ** (-15.5),
    )
    Q_det_lo = c_lo["q_tot_mW"] * TW_PER_MWM2 + dQ_cr_det_lo + dQ_jensen_ruiz
    Q_det_hi = c_hi["q_tot_mW"] * TW_PER_MWM2 + dQ_cr_det_hi + dQ_jensen_plains
    # Cross-check vectorized RK4-shooting solver against solve_bvp at BOTH extremal corners
    v_lo = solve_adv_intr_vec(
        43.5, 20.0, float(H_p5), 0.5 / 0.25, 0.25, 0.95, K_curv=5.0e-8, k_scale=0.95, eps_dot=10.0 ** (-16.5)
    )
    v_hi = solve_adv_intr_vec(
        37.5, 25.0, float(H_p95), 5.0 / 0.10, 0.10, 0.70, K_curv=0.0, k_scale=1.15, eps_dot=10.0 ** (-15.5)
    )
    corner_vec_diff = max(
        abs(v_lo["q_tot"][0] * 1.0e3 - c_lo["q_tot_mW"]),
        abs(v_hi["q_tot"][0] * 1.0e3 - c_hi["q_tot_mW"]),
    )
    assert corner_vec_diff < 1.0e-2
    print(f"\n  Deterministic Extremal-Corner Bounds (solve_bvp at simultaneous min/max input corners; dQ_cr box=[{dQ_cr_det_lo:.2f}, {dQ_cr_det_hi:.2f}] TW; vec-vs-bvp corner max diff={corner_vec_diff:.2e} mW/m^2):")
    print(f"    Simultaneous low corner  (Te=43.5, Tc=20, Hc=p5,  K=5e-8, k=0.95, ed=3.2e-17, Vex=0.5, eps=0.25, zi=0.95): Q_tot = {Q_det_lo:.2f} TW (Tcb={c_lo['T_cb']:.1f} K)")
    print(f"    Simultaneous high corner (Te=37.5, Tc=25, Hc=p95, K=0,    k=1.15, ed=3.2e-16, Vex=5.0, eps=0.10, zi=0.70): Q_tot = {Q_det_hi:.2f} TW (Tcb={c_hi['T_cb']:.1f} K)")
    assert Q_det_lo < float(np.min(Q_tot_mc)) < q_p5 < q_p50 < q_p95 < float(np.max(Q_tot_mc)) < Q_det_hi

    # 7e. Key Physical Sensitivity Ensembles (N=2,500 each for fast exact comparison)
    N_sens = 2_500
    print("\n  Key Physical Sensitivity Ensembles (holding all other inputs at baseline distributions):")
    sens_specs = [
        ("Zero background curvature (K_bg=0, Ruiz26 upper bound)",
         dict(Te=Te_mc[:N_sens], K=np.zeros(N_sens), ks=ks_mc[:N_sens], dQ_cr=dQ_cr_mc[:N_sens], add_v8=False)),
        ("Fixed Miao+14 / MJP+05 conductivity (k_scale=1.00)",
         dict(Te=Te_mc[:N_sens], K=K_mc[:N_sens], ks=np.ones(N_sens), dQ_cr=dQ_cr_mc[:N_sens], add_v8=False)),
        ("Broad rift-belt sensitivity (5-8% area, 0.5*dF_rift)",
         dict(Te=Te_mc[:N_sens], K=K_mc[:N_sens], ks=ks_mc[:N_sens], dQ_cr=dQ_comb_belt[:N_sens], add_v8=False)),
        ("Equivalent global H_c (+8% Venera-8 tesserae, Tc=35 km)",
         dict(Te=Te_mc[:N_sens], K=K_mc[:N_sens], ks=ks_mc[:N_sens], dQ_cr=dQ_cr_mc[:N_sens], add_v8=True)),
        ("Lower global Te: Anderson & Smrekar 2006 (Te=32.2 km)",
         dict(Te=np.full(N_sens, 32.2), K=K_mc[:N_sens], ks=ks_mc[:N_sens], dQ_cr=dQ_cr_mc[:N_sens], add_v8=False)),
        ("Higher global Te: Ruiz26 l=80 truncation (Te=51.2 km)",
         dict(Te=np.full(N_sens, 51.2), K=K_mc[:N_sens], ks=ks_mc[:N_sens], dQ_cr=dQ_cr_mc[:N_sens], add_v8=False)),
    ]
    for slbl, sp in sens_specs:
        Hc_use = Hc_mc[:N_sens].copy()
        if sp["add_v8"]:
            # Equivalent effective Hc raising crustal radiogenic output by (Q_cr_hyb - Q_cr_bas)
            dHc = (Qh_med - Qb_med) * 1.0e12 / (A_V * Tc_mc[:N_sens] * 1.0e3) * 1.0e6
            Hc_use = Hc_use + dHc
        s_out = solve_adv_intr_vec(
            sp["Te"], Tc_mc[:N_sens], Hc_use, Vtot_mc[:N_sens], eps_mc[:N_sens], zi_mc[:N_sens],
            K_curv=sp["K"], k_scale=sp["ks"], eps_dot=ed_mc[:N_sens],
        )
        Qt_s = s_out["q_tot"] * tw_fac + sp["dQ_cr"] + dQ_jen_mc[:N_sens]
        med, p16, p84, p5, p95, _, _ = pct_summary(Qt_s)
        print(f"    {slbl:56s}: med={med:5.2f} | 68%=[{p16:5.2f}, {p84:5.2f}] | 90%=[{p5:5.2f}, {p95:5.2f}] TW")

    # Localized 8% Venera-8 tesserae check (strictly confined to 8% area at Te=20 km, Tc=35 km):
    H_v8_mid = H_radiogenic_uWm3(4.0, 2.2, 6.5, 0.375)
    r_tes_b0 = invert_Fs_conductive(20.0, 35.0, float(H_med), "maryland_diab", True, 0.0, k_scale=1.05)
    r_tes_v0 = invert_Fs_conductive(20.0, 35.0, H_v8_mid,     "maryland_diab", True, 0.0, k_scale=1.05)
    r_tes_bK = invert_Fs_conductive(20.0, 35.0, float(H_med), "maryland_diab", True, 2.2e-7, k_scale=1.05)
    r_tes_vK = invert_Fs_conductive(20.0, 35.0, H_v8_mid,     "maryland_diab", True, 2.2e-7, k_scale=1.05)
    dQ_tes_loc_0 = 0.08 * (r_tes_v0["Qs_TW"] - r_tes_b0["Qs_TW"])
    dQ_tes_loc_K = 0.08 * (r_tes_vK["Qs_TW"] - r_tes_bK["Qs_TW"])
    print(
        f"    Localized 8% Venera-8 tesserae shift (Te=20, Tc=35 km) : "
        f"+{dQ_tes_loc_0:.2f} TW (K=0) to +{dQ_tes_loc_K:.2f} TW (K=2.2e-7 m^-1)"
    )

    # 7f. Illustrative Central Closed Model at Exact Input Medians (via exact scipy solve_bvp!)
    dQ_cr_med = float(np.median(dQ_cr_mc))
    dQ_jen_med = float(np.median(dQ_jen_mc))
    Vex_med = 2.75     # midpoint of U(0.5, 5.0)
    eps_med = 0.175    # midpoint of U(0.10, 0.25) -> V_tot = 15.71 km^3/yr
    Vtot_med = Vex_med / eps_med
    r_pref = invert_Fm_adv_intr(
        40.5, Vtot_med, eps_med, z_i_frac=0.825, crust_flow="maryland_diab",
        var_k=True, Tc_km=22.5, Hc_uW=float(H_med), K_curv=2.5e-8, k_scale=1.05, eps_dot=1.0e-16,
    )
    Q_cr_c = r_pref["q_rad_mW"] * TW_PER_MWM2
    Q_mb_c = r_pref["q_m_base_mW"] * TW_PER_MWM2
    Q_in_c = r_pref["q_intr_mW"] * TW_PER_MWM2
    Q_ex_c = r_pref["q_ex_mW"] * TW_PER_MWM2
    Q_bu_c = r_pref["q_bur_mW"] * TW_PER_MWM2
    Q_tot_c = (r_pref["q_tot_mW"] * TW_PER_MWM2) + dQ_cr_med + dQ_jen_med
    Q_man_c = Q_tot_c - Q_cr_c
    Ur_b_lo, Ur_b_hi = Q_RAD_BULK_LO / Q_tot_c, Q_RAD_BULK_HI / Q_tot_c
    Ur_m_lo, Ur_m_hi = (Q_RAD_BULK_LO - Q_cr_c) / Q_man_c, (Q_RAD_BULK_HI - Q_cr_c) / Q_man_c
    res_tw = abs((Q_cr_c + Q_mb_c + Q_in_c + dQ_cr_med + dQ_jen_med + Q_ex_c - Q_bu_c) - Q_tot_c)

    print(
        f"\n  Central Closed Model at Exact Input Medians (Te=40.5 km, Tc=22.5 km, Hc={H_med:.3f} uW/m^3, "
        f"k_scale=1.05, K=2.5e-8 m^-1, Vex={Vex_med:.2f}, eps={eps_med:.3f} -> Vtot={Vtot_med:.2f} km^3/yr, "
        f"z_i/z_c=0.825, derived dQ_cr=+{dQ_cr_med:.2f}, dQ_Jensen=+{dQ_jen_med:.2f} TW):"
    )
    print(f"    Total surface heat loss Q_tot        = {Q_tot_c:.2f} TW ({Q_tot_c/TW_PER_MWM2:.1f} mW m^-2) [MC med: {q_p50:.2f} TW]")
    print(f"    1. Crustal radiogenic Q_crust,rad    = {Q_cr_c:.2f} TW ({100*Q_cr_c/Q_tot_c:4.1f}% of Q_tot)")
    print(f"    2. Deep mantle total  Q_mantle,tot   = {Q_man_c:.2f} TW ({100*Q_man_c/Q_tot_c:4.1f}% of Q_tot):")
    print(f"       - Basal mantle conduction         = {Q_mb_c:.2f} TW ({100*Q_mb_c/Q_tot_c:4.1f}% of Q_tot; {100*Q_mb_c/Q_man_c:4.1f}% of mantle)")
    print(f"       - Plutonic intrusion+delam (cond) = {Q_in_c:.2f} TW ({100*Q_in_c/Q_tot_c:4.1f}% of Q_tot; {100*Q_in_c/Q_man_c:4.1f}% of mantle)")
    print(f"       - Derived corona+rift excess      = {dQ_cr_med:.2f} TW ({100*dQ_cr_med/Q_tot_c:4.1f}% of Q_tot; {100*dQ_cr_med/Q_man_c:4.1f}% of mantle)")
    print(f"       - Provincial Jensen excess        = {dQ_jen_med:.2f} TW ({100*dQ_jen_med/Q_tot_c:4.1f}% of Q_tot; {100*dQ_jen_med/Q_man_c:4.1f}% of mantle)")
    print(f"       - Direct extrusive volcanism      = {Q_ex_c:.2f} TW ({100*Q_ex_c/Q_tot_c:4.1f}% of Q_tot; minus burial {Q_bu_c:.2f} TW)")
    print(f"    Surface conductive share Q_cond/Qtot = {100*(Q_tot_c - Q_ex_c)/Q_tot_c:.1f}%")
    print(f"    Bulk Urey ratio Ur_bulk              = {Ur_b_lo:.2f} - {Ur_b_hi:.2f}")
    print(f"    Mantle Urey ratio Ur_mantle          = {Ur_m_lo:.2f} - {Ur_m_hi:.2f}")
    print(f"    Closure identity residual            = {res_tw:.2e} TW")
    assert res_tw < 1.0e-5
    assert abs(Q_tot_c - q_p50) < 0.30

    print(f"\nALL ASSERTIONS PASSED in {time.time() - t0:.2f} s.")


if __name__ == "__main__":
    main()
