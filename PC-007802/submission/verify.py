#!/usr/bin/env python3
"""
Standalone verification script for PC-7802 (PC-007802):
How Venus's lithosphere transfers interior heat to the surface.

Dependencies: Python 3 stdlib + numpy + scipy only (no network, no external files).
All published datasets, rheological flow laws, thermal conductivity relations,
and Venera/Vega radiogenic abundances are embedded verbatim from opened primary sources.
"""

import time
import numpy as np
from scipy.integrate import solve_bvp, trapezoid
from scipy.linalg import solve_banded
from scipy.optimize import brentq


# =============================================================================
# 1. EMBEDDED PHYSICAL CONSTANTS & PUBLISHED DATA (OPENED PRIMARY SOURCES)
# =============================================================================

# Planetary constants (O'Rourke+2023 SSRv; Tian+2023 Table 1; Garcia+2026 Table 1; Ruiz+2026)
R_V = 6.0518e6               # m (Venus mean radius; Ruiz+2026 uses 6052 km)
A_V = 4.0 * np.pi * R_V**2   # 4.60228e14 m^2
g_V = 8.87                   # m s^-2 (Tian+2023 Table 1; Garcia+2026: 8.867)
R_GAS = 8.31446              # J mol^-1 K^-1 (Ruiz+2026 p. 8)
T_S = 740.0                  # K (Ruiz+2026 p. 9; Tian+2023 Table 1)
RHO_C = 2900.0               # kg m^-3 (basaltic crust; Ruiz+2026 p. 1, 10; Tian+2023 Table A1)
RHO_M = 3300.0               # kg m^-3 (lithospheric mantle; Ruiz+2026 p. 10)
CP_C = 1200.0                # J kg^-1 K^-1 (basaltic crust specific heat)
CP_M = 1265.0                # J kg^-1 K^-1 (mantle specific heat; Garcia+2026 Table 1)
L_M = 4.0e5                  # J kg^-1 (basalt latent heat of melting; sensitivity 320-500 kJ/kg)
E_YOUNG = 100.0e9            # Pa (lithospheric Young's modulus)
NU_POIS = 0.25               # Poisson's ratio
M_V = 4.867e24               # kg (Garcia+2026 Table 1)
M_E = 5.972e24               # kg (Garcia+2026 Table 1)
R_CORE = 3.087e6             # m (Garcia+2026 Table 1)
RHO_CORE = 10985.0           # kg m^-3 (Garcia+2026 Table 1)
M_CORE = (4.0 / 3.0) * np.pi * R_CORE**3 * RHO_CORE
M_SIL = M_V - M_CORE         # 3.513e24 kg silicate Venus mass
SEC_YR = 3.15576e7
SEC_MYR = 1.0e6 * SEC_YR
SEC_GYR = 1.0e9 * SEC_YR
TW_PER_MWM2 = 1.0e-3 * A_V * 1.0e-12  # 0.46023 TW per mW m^-2

# Bulk Venus radiogenic heat production scaled by M_V / M_E from Earth models (Ruiz+2026 p. 4, 9):
# Earth models: 13.7 TW (Jackson & Jellinek 2013 / Javoy & Kaminski 2014) to 19.8 TW (McDonough & Sun 1995)
Q_RAD_BULK_LO = 13.7 * (M_V / M_E)   # 11.165 TW (sub-chondritic)
Q_RAD_BULK_MID = 16.4 * (M_V / M_E)  # 13.365 TW (Lyubetskaya & Korenaga 2007 pyrolite)
Q_RAD_BULK_HI = 19.8 * (M_V / M_E)   # 16.136 TW (McDonough & Sun 1995 chondritic BSE)

# Venera 8, 9, 10 & Vega 1, 2 surface gamma-ray K, U, Th measurements (Surkov+1987; Ruiz+2026 p. 9)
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
    "dry_dunite":    (28840.0,    3.6, 535.0e3),  # Chopra & Paterson 1984 (Ruiz+2026 p. 8)
    "maryland_diab": (8.0,        4.7, 485.0e3),  # Mackwell+1998 strong dry diabase
    "columbia_diab": (190.0,      4.7, 485.0e3),  # Mackwell+1998 weak dry diabase
    "dry_anorthite": (10.0**12.7, 3.0, 648.0e3),  # Rybacki & Dresen 2000 (Nimmo & Mackwell 2023)
    "plag_An75_R95": (3.3e-4,     3.2, 238.0e3),  # Ranalli 1995 An75 (Tian+2023; Gülcher+2020)
    "plag_An75_T23": (A_T23_PLAG, 3.2, 238.0e3),  # Tian+2023 Table A2 exact Arrhenius form
    "olivine_T23":   (A_T23_OL,   3.5, 532.0e3),  # Tian+2023 Table A2 olivine
}

# Romeo+2026 (EPSL 693:120275 / arXiv:2506.18568) Table 2 mapped plains + global geological provinces
# Mapped plains sum = 336.70e6 km^2 (73.16% of A_V; Romeo+2026 notes ~77% plains incl. Magellan gaps)
ROMEO_PLAINS_KM2 = {
    "North Plains": (192_511_630.0, 36.4, 25.0),
    "South Plains": ( 73_966_292.0, 44.0, 25.0),
    "BAT Plains":   ( 70_219_895.0, 55.5, 27.0),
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
    return np.minimum((eps_dot / A) ** (1.0 / n) * np.exp(Q / (n * R_GAS * T_K)), 1.0e6)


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
):
    """
    Compute effective elastic thickness Te [m] from a 2-layer crust-mantle Yield-Strength Envelope:
    - K_curv == 0: zero-curvature mechanical thickness limit (coupled single plate vs
      Burov & Diament 1995 decoupled jelly-sandwich Te = (h_c^3 + h_m^3)^(1/3)), with sub-grid
      log-stress interpolation for smooth root-finding.
    - K_curv > 0: exact McNutt (1984) / Burov & Diament (1995) bending-moment equivalence
      integrating brittle-ductile yield stress across coupled or decoupled neutral planes.
    """
    sc = ductile_stress_MPa(T_grid, crust_flow, eps_dot)
    sm = ductile_stress_MPa(T_grid, mantle_flow, eps_dot)
    in_c = z_grid <= Tc_m
    in_m = z_grid > Tc_m

    # Crustal mechanical thickness h_c (log-interpolated where sc crosses sigma_def)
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

    # Mantle mechanical thickness h_m below Moho Tc_m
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
    sig_comp = np.minimum(byerlee_stress_MPa(z_grid, Tc_m, "comp", 0.6), sig_d) * 1.0e6
    sig_ext  = np.minimum(byerlee_stress_MPa(z_grid, Tc_m, "ext",  0.6), sig_d) * 1.0e6
    E_eff = E_YOUNG / (1.0 - NU_POIS**2)

    def layer_moment(zs, scs, ses):
        if len(zs) < 4 or (zs[-1] - zs[0]) < 100.0:
            return 0.0
        def F_net(zn):
            sel = E_eff * K_curv * (zn - zs)
            sig = np.where(sel >= 0.0, np.minimum(sel, scs), -np.minimum(-sel, ses))
            return trapezoid(sig, zs)
        zn = brentq(F_net, zs[0], zs[-1])
        sel = E_eff * K_curv * (zn - zs)
        sig = np.where(sel >= 0.0, np.minimum(sel, scs), -np.minimum(-sel, ses))
        return max(0.0, float(trapezoid(sig * (zn - zs), zs)))

    if decoupled:
        mc = z_grid <= h_c
        mm = (z_grid >= Tc_m) & (z_grid <= z_bm)
        M_tot = layer_moment(z_grid[mc], sig_comp[mc], sig_ext[mc]) + layer_moment(
            z_grid[mm], sig_comp[mm], sig_ext[mm]
        )
    else:
        z_end = z_bm if h_m > 0.0 else h_c
        ma = z_grid <= z_end
        M_tot = layer_moment(z_grid[ma], sig_comp[ma], sig_ext[ma])

    Te = (12.0 * M_tot / (E_eff * K_curv)) ** (1.0 / 3.0) if M_tot > 0.0 else 0.0
    return Te, h_c, h_m, decoupled, T_moho


def integrate_steady_conductive(z_grid, Fs_Wm2, Hc_Wm3, Tc_m, var_k=False, kc_const=2.0, km_const=3.0):
    """RK4 integration of steady 2-layer conductive geotherm with optional nonlinear k(T)."""
    T = np.zeros_like(z_grid)
    T[0] = T_S
    for i in range(len(z_grid) - 1):
        z0 = z_grid[i]
        dz = z_grid[i + 1] - z0
        def slope(zv, Tv):
            if zv <= Tc_m:
                return (Fs_Wm2 - Hc_Wm3 * zv) / (k_crust_Miao14(Tv) if var_k else kc_const)
            return (Fs_Wm2 - Hc_Wm3 * Tc_m) / (k_mantle_MJP05(Tv) if var_k else km_const)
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
    nz=1601,
):
    z_g = np.linspace(0.0, 160.0e3, nz)
    Tc_m = Tc_km * 1.0e3
    Hc = Hc_uW * 1.0e-6

    def resid(Fs_mW):
        T_g = integrate_steady_conductive(z_g, Fs_mW * 1.0e-3, Hc, Tc_m, var_k=var_k)
        Te, _, _, _, _ = compute_Te_YSE(
            z_g, T_g, Tc_m, crust_flow, eps_dot=eps_dot, sigma_def=sigma_def, K_curv=K_curv
        )
        return Te * 1.0e-3 - Te_km

    Fs_sol = brentq(resid, 5.0, 300.0, xtol=1.0e-3)
    T_g = integrate_steady_conductive(z_g, Fs_sol * 1.0e-3, Hc, Tc_m, var_k=var_k)
    Te, hc, hm, dec, Tcb = compute_Te_YSE(
        z_g, T_g, Tc_m, crust_flow, eps_dot=eps_dot, sigma_def=sigma_def, K_curv=K_curv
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
        k = k_crust_Miao14(T) if var_k else 2.0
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

    # Extend conductively into lithospheric mantle (z > Tc_m)
    z_m = np.linspace(Tc_m, 160.0e3, 1351)
    T_m = np.zeros_like(z_m)
    T_m[0] = sol.y[0, -1]
    for i in range(len(z_m) - 1):
        dz = z_m[i + 1] - z_m[i]
        def fm(Tv):
            return Fm_base / (k_mantle_MJP05(Tv) if var_k else 3.0)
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

    # Theorem 1 exact conservation checks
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
):
    def resid(Fm_mW):
        r = solve_adv_intr_bvp(
            Fm_mW, V_tot_km3yr, eps_erupt, z_i_frac=z_i_frac, Tc_km=Tc_km, Hc_uW=Hc_uW, var_k=var_k
        )
        Te, _, _, _, _ = compute_Te_YSE(r["z"], r["T"], Tc_km * 1.0e3, crust_flow, eps_dot=1.0e-16)
        return Te * 1.0e-3 - Te_target_km

    Fm_sol = brentq(resid, 0.05, 80.0, xtol=1.0e-3)
    r = solve_adv_intr_bvp(
        Fm_sol, V_tot_km3yr, eps_erupt, z_i_frac=z_i_frac, Tc_km=Tc_km, Hc_uW=Hc_uW, var_k=var_k
    )
    Te, hc, hm, dec, _ = compute_Te_YSE(r["z"], r["T"], Tc_km * 1.0e3, crust_flow, eps_dot=1.0e-16)
    r["Te_km"] = Te * 1.0e-3
    r["dec"] = dec
    return r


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


# =============================================================================
# 3. MAIN VERIFICATION SUITE
# =============================================================================

def main():
    t0 = time.time()
    print("=" * 84)
    print("PC-7802 STANDALONE QUANTITATIVE VERIFICATION: VENUS LITHOSPHERIC HEAT LOSS")
    print("=" * 84)
    print(f"A_V = {A_V:.4e} m^2 | M_sil = {M_SIL:.3e} kg | dT_m/dt = {1e12*SEC_GYR/(M_SIL*CP_M):.2f} K/Gyr/TW")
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
    assert abs(r_nom["Qs_TW"] - 14.33) < 0.05 and abs(r_nom["Qm_TW"] - 9.15) < 0.05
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

    # Dry Anorthite & Columbia Diabase decoupling transition across provinces (Tc=25 km, k(T), K=0)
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

    # Forward test on Tian+2023 preferred model E20P03Pl (Fs = 44.37 mW/m^2, Tc = 36.7 km)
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
                assert Te * 1.0e-3 < 3.0  # >15x thinner than Venus's 40.5 km!

    # -------------------------------------------------------------------------
    # CHECK 3: Exact Conservation Theorem (Theorem 1) & Moho Support Ceiling (Theorem 2)
    # -------------------------------------------------------------------------
    print("\n[3] EXACT ADVECTIVE-INTRUSIVE-CONDUCTIVE CONSERVATION & MOHO SUPPORT CEILING")
    # Theorem 2 analytical Moho thermal-support ceiling (z_c=25 km, H_c=0.45, T_b=1161.5 K):
    Tc_25 = 25.0e3
    Hc_045 = 0.45e-6
    Fs_ad_const = (2.0 * (Tb_dun_16 - T_S) / Tc_25 + 0.5 * Hc_045 * Tc_25) * 1.0e3
    # Analytic integral of Miao+2014 k_c(T) = 1/(a + b T) from T_S to Tb_dun_16
    a_m, b_m = 0.33727, 2.7932e-4
    I_miao = (1.0 / b_m) * np.log((a_m + b_m * Tb_dun_16) / (a_m + b_m * T_S))
    Fs_ad_miao = (I_miao / Tc_25 + 0.5 * Hc_045 * Tc_25) * 1.0e3
    print(f"  Theorem 2 Moho ceiling (const k_c=2.0): {Fs_ad_const:.2f} mW/m2 ({Fs_ad_const*TW_PER_MWM2:.2f} TW)")
    print(f"  Theorem 2 Moho ceiling (Miao14 k_c(T)): {Fs_ad_miao:.2f} mW/m2 ({Fs_ad_miao*TW_PER_MWM2:.2f} TW)")
    # Analytic thermal resistance factor phi_m = R_m / (R_c + R_m) at Te=40.5, Tc=25, k=2/3
    R_c = 25.0e3 / 2.0
    R_m = 15.5e3 / 3.0
    phi_m = R_m / (R_c + R_m)
    print(f"  Moho intrusion sensitivity factor phi_m = {phi_m:.4f} (dT_cb/dq_intr = {R_c*R_m/(R_c+R_m)*1e-3:.2f} K per mW/m2)")
    assert abs(Fs_ad_const * TW_PER_MWM2 - 18.11) < 0.05
    assert abs(Fs_ad_miao * TW_PER_MWM2 - 15.50) < 0.05

    # Exact BVP inversions at fixed Te = 40.5 km (Miao14/MJP05 k(T), Maryland diabase)
    print("\n  Exact inverse BVP solutions at fixed Te=40.5 km (Miao14/MJP05 k(T), Dry Maryland Diabase):")
    bvp_cases = [
        ("Stagnant (V=0)",                          0.0,   0.20, 0.90),
        ("Tian23/G26 (V_ex=1.6, eps=0.2 -> V=8)",   8.0,   0.20, 0.90),
        ("G26 mean  (V_ex=1.6, eps=0.1 -> V=16)",  16.0,   0.10, 0.90),
        ("Sulcanese-lo (V_ex=4, eps=0.2 -> V=20)", 20.0,   0.20, 0.90),
        ("Sulcanese-lo (V_ex=4, eps=0.1 -> V=40)", 40.0,   0.10, 0.90),
        ("Mid-crustal (V_ex=4, eps=0.1, zi=0.5)",  40.0,   0.10, 0.50),
        ("Sulcanese-hi (V_ex=30, eps=0.8->V=37.5)",37.5,   0.80, 0.90),
        ("Heat-pipe (V_ex=100, eps=1.0 -> V=100)",100.0,   1.00, 0.90),
    ]
    max_cons_err = 0.0
    for label, Vtot, eps, zif in bvp_cases:
        r = invert_Fm_adv_intr(40.5, Vtot, eps, z_i_frac=zif, crust_flow="maryland_diab", var_k=True)
        max_cons_err = max(max_cons_err, r["err_cons_Wm2"])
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
    print(f"  Max Theorem 1 conservation residual across all BVP runs: {max_cons_err:.2e} W m^-2")
    assert max_cons_err < 1.0e-8

    # Heat-pipe Pe = 1 threshold verification
    kappa_c = 2.0 / (RHO_C * CP_C)
    V_Pe1_km3yr = (kappa_c / Tc_25) * A_V * SEC_YR * 1.0e-9
    Q_Pe1_TW = (RHO_C * (V_Pe1_km3yr * 1.0e9 / SEC_YR) * (L_M + CP_C * (1550.0 - T_S))) * 1.0e-12
    print(f"  Heat-pipe Pe=1 threshold (Tc=25 km): V_extr >= {V_Pe1_km3yr:.1f} km^3/yr -> Q_extr >= {Q_Pe1_TW:.1f} TW")
    assert V_Pe1_km3yr > 300.0

    # -------------------------------------------------------------------------
    # CHECK 4: Monte Carlo Venera/Vega Crustal Radiogenic Separation & Mantle Urey Ratio
    # -------------------------------------------------------------------------
    print("\n[4] MONTE CARLO VENERA/VEGA CRUSTAL RADIOGENIC HEAT & MANTLE UREY RATIO")
    rng = np.random.default_rng(42)
    N_mc = 50_000
    bas_sites = [LANDER_HPE[k] for k in ["Venera 9", "Venera 10", "Vega 1", "Vega 2"]]
    K_s = np.mean([np.clip(rng.normal(s[0], s[1], N_mc), 0.05, None) for s in bas_sites], axis=0)
    U_s = np.mean([np.clip(rng.normal(s[2], s[3], N_mc), 0.05, None) for s in bas_sites], axis=0)
    Th_s = np.mean([np.clip(rng.normal(s[4], s[5], N_mc), 0.10, None) for s in bas_sites], axis=0)
    age_s = rng.uniform(0.0, 0.75, N_mc)
    H_bas_mc = H_radiogenic_uWm3(K_s, U_s, Th_s, age_s)
    v8 = LANDER_HPE["Venera 8"]
    H_v8_mc = H_radiogenic_uWm3(
        np.clip(rng.normal(v8[0], v8[1], N_mc), 0.5, None),
        np.clip(rng.normal(v8[2], v8[3], N_mc), 0.2, None),
        np.clip(rng.normal(v8[4], v8[5], N_mc), 1.0, None),
        age_s,
    )
    Tc_mc = rng.uniform(20.0, 25.0, N_mc)
    Q_cr_bas = H_bas_mc * 1.0e-6 * A_V * (Tc_mc * 1.0e3) * 1.0e-12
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
    # CHECK 5: Spatially Resolved Provincial Decomposition & Unresolved Corona Excess
    # -------------------------------------------------------------------------
    print("\n[5] SPATIALLY RESOLVED PROVINCIAL HEAT-LOSS BUDGET (100% OF VENUS SURFACE)")
    mapped_sum = sum(v[0] for v in ROMEO_PLAINS_KM2.values()) / (A_V * 1.0e-6)
    scale_pl = 0.77 / mapped_sum
    provinces = [
        ("North Volcanic Plains", (ROMEO_PLAINS_KM2["North Plains"][0] / (A_V * 1e-6)) * scale_pl, 36.4, 25.0, 5.0e-8),
        ("South Volcanic Plains", (ROMEO_PLAINS_KM2["South Plains"][0] / (A_V * 1e-6)) * scale_pl, 44.0, 25.0, 5.0e-8),
        ("BAT Volcanic Plains",   (ROMEO_PLAINS_KM2["BAT Plains"][0]   / (A_V * 1e-6)) * scale_pl, 55.5, 27.0, 5.0e-8),
        ("Volcanic Rises",        0.1100, 38.0, 28.0, 1.0e-7),
        ("Tesserae / Plateaus",   0.0800, 20.0, 32.0, 2.2e-7),
        ("Active Chasmata Rifts", 0.0400, 14.0, 22.0, 2.0e-7),
    ]
    assert abs(sum(p[1] for p in provinces) - 1.0) < 1.0e-9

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

    # Coronae flexure heat flow & sub-wavelet area-weighted excess
    r_cor_md = invert_Fs_conductive(11.0, 25.0, 0.45, "maryland_diab", True, 0.0)
    r_cor_cd = invert_Fs_conductive(11.0, 25.0, 0.45, "columbia_diab", True, 0.0)
    r_cor_an = invert_Fs_conductive(11.0, 25.0, 0.45, "plag_An75_R95", True, 0.0)
    print(
        f"  Coronae (Te=11 km, Tc=25 km, k(T)): MD={r_cor_md['Fs_mW']:.1f}, "
        f"Col={r_cor_cd['Fs_mW']:.1f}, An75={r_cor_an['Fs_mW']:.1f} mW/m^2"
    )
    # 207 active coronae (28% of 740, Gülcher+2020/2023), D=250-300 km, excess dF=30-50 mW/m^2
    dQ_cor_lo = 79 * np.pi * (125.0e3) ** 2 * 30.0e-3 * 1.0e-12   # 38% off-rift active, D=250 km, +30 mW/m2
    dQ_cor_hi = 207 * np.pi * (150.0e3) ** 2 * 50.0e-3 * 1.0e-12  # all 207 active, D=300 km, +50 mW/m2
    dQ_cor_all = 740 * np.pi * (125.0e3) ** 2 * 40.0e-3 * 1.0e-12 # extreme: all 740 active
    print(f"  Unresolved corona excess: {dQ_cor_lo:.2f} - {dQ_cor_hi:.2f} TW (extreme all-740 active: {dQ_cor_all:.2f} TW)")
    assert dQ_cor_hi < 1.0 and dQ_cor_all < 2.0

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
        # Romeo+2026 95% CI permits North Plains at most 13% younger than South Plains!
        assert younger_pct > 17.0

    # -------------------------------------------------------------------------
    # CHECK 7: Preferred Regime Budget Closure Summary
    # -------------------------------------------------------------------------
    print("\n[7] PREFERRED HYBRID/WEAKLY-PLUTONIC LID GLOBAL BUDGET CLOSURE CHECK")
    # Central preferred case: Dry diabase + Miao14/MJP05 k(T), modest plutonic flux V_tot=16-20 km3/yr (V_ex=1.6-4.0, eps=0.1-0.2),
    # provincial + corona/rift heterogeneity, median-to-upper crustal radiogenic Q_crust = 4.1-5.2 TW
    Q_crust_lo, Q_crust_hi = 3.4, 5.2
    Q_mcond_lo, Q_mcond_hi = 5.5, 8.2
    Q_intr_lo, Q_intr_hi   = 0.6, 3.2
    Q_cor_lo, Q_cor_hi     = 0.5, 1.5
    Q_extr_lo, Q_extr_hi   = 0.1, 0.7
    # Check exact non-double-counted central partition (e.g. V_ex=2.5 km^3/yr, eps=0.15 -> V_tot=16.7 km^3/yr, K~2e-8):
    r_pref = invert_Fm_adv_intr(40.5, 16.7, 0.15, z_i_frac=0.90, crust_flow="maryland_diab", var_k=True, Tc_km=22.5, Hc_uW=0.393)
    dQ_het = 0.80  # combined provincial Jensen excess + unresolved coronae/rifts (TW)
    Q_cr_c = r_pref["q_rad_mW"] * TW_PER_MWM2
    Q_mb_c = r_pref["q_m_base_mW"] * TW_PER_MWM2
    Q_in_c = r_pref["q_intr_mW"] * TW_PER_MWM2
    Q_ex_c = r_pref["q_ex_mW"] * TW_PER_MWM2
    Q_bu_c = r_pref["q_bur_mW"] * TW_PER_MWM2
    Q_tot_c = (r_pref["q_tot_mW"] * TW_PER_MWM2) + dQ_het
    Q_man_c = Q_tot_c - Q_cr_c
    Ur_b_lo, Ur_b_hi = Q_RAD_BULK_LO / Q_tot_c, Q_RAD_BULK_HI / Q_tot_c
    Ur_m_lo, Ur_m_hi = (Q_RAD_BULK_LO - Q_cr_c) / Q_man_c, (Q_RAD_BULK_HI - Q_cr_c) / Q_man_c
    print(f"  Illustrative central closed model (Tc=22.5 km, Hc=0.393 uW/m^3, V_tot=16.7 km^3/yr, eps=0.15, +0.80 TW corona/rift):")
    print(f"    Total surface heat loss Q_tot        = {Q_tot_c:.2f} TW ({Q_tot_c/TW_PER_MWM2:.1f} mW m^-2)")
    print(f"    1. Crustal radiogenic Q_crust,rad    = {Q_cr_c:.2f} TW ({100*Q_cr_c/Q_tot_c:4.1f}% of Q_tot)")
    print(f"    2. Deep mantle total  Q_mantle,tot   = {Q_man_c:.2f} TW ({100*Q_man_c/Q_tot_c:4.1f}% of Q_tot):")
    print(f"       - Basal mantle conduction         = {Q_mb_c:.2f} TW ({100*Q_mb_c/Q_tot_c:4.1f}% of Q_tot; {100*Q_mb_c/Q_man_c:4.1f}% of mantle)")
    print(f"       - Plutonic intrusion+delam (cond) = {Q_in_c:.2f} TW ({100*Q_in_c/Q_tot_c:4.1f}% of Q_tot; {100*Q_in_c/Q_man_c:4.1f}% of mantle)")
    print(f"       - Coronae & rift localized excess = {dQ_het:.2f} TW ({100*dQ_het/Q_tot_c:4.1f}% of Q_tot; {100*dQ_het/Q_man_c:4.1f}% of mantle)")
    print(f"       - Direct extrusive volcanism      = {Q_ex_c:.2f} TW ({100*Q_ex_c/Q_tot_c:4.1f}% of Q_tot; minus burial {Q_bu_c:.2f} TW)")
    print(f"    Surface conductive share Q_cond/Qtot = {100*(Q_tot_c - Q_ex_c)/Q_tot_c:.1f}%")
    print(f"    Bulk Urey ratio Ur_bulk              = {Ur_b_lo:.2f} - {Ur_b_hi:.2f}")
    print(f"    Mantle Urey ratio Ur_mantle          = {Ur_m_lo:.2f} - {Ur_m_hi:.2f}")
    # Also check Q_tot closure residual (in TW; BVP tol=1e-9 W/m^2 <-> ~5e-7 TW)
    res_tw = abs((Q_cr_c + Q_mb_c + Q_in_c + dQ_het + Q_ex_c - Q_bu_c) - Q_tot_c)
    print(f"    Closure identity residual            = {res_tw:.2e} TW")
    assert res_tw < 1.0e-5

    print(f"\nALL ASSERTIONS PASSED in {time.time() - t0:.2f} s.")


if __name__ == "__main__":
    main()
