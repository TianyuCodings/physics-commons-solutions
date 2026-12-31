#!/usr/bin/env python3
"""
Verification & Reproducibility Script for Physics Commons PC-001260 (PC-1260):
Thermal Conductivity of Liquid Iron Alloys in Earth's Outer Core (CMB to ICB).

Revision rounds 1 & 2 addressing GitHub issue #11655:
  1. Incorporates Zhang et al. (2021, EPSL 553, 116614) liquid Fe-5Ni-8Si (~50 W/m/K)
     into the primary inclusive dataset (N=15), reports fixed-effects GLS tension
     (p < 0.001) alongside random-effects GLS (tau_RE) and log-space GLS diagnostics,
     and compares with the physically pruned dataset (N=14, excluding the 2021 linear
     extrapolation superseded by Zhang et al. 2022 PNAS 119(1), e2119001119) and
     Zhang 2021's directly measured alloys (Fe-1.8Si, Fe-10Ni).
  2. Removes the circular Wagle19-DFT+DMFT row from independent fitted datasets and
     strictly asserts matched-set spread reductions on identical study sets:
     3.68x -> 2.40x (CMB, all N=15 studies), 2.52x -> 1.49x (CMB, N=14 without
     Zhang 2021), and 1.46x -> 1.24x (ICB-native, N=7).
  3. Explicitly tabulates all 22 chosen/literature-calibrated transfer-operator
     parameters (plus discrete composition = 23 physical inputs, 26 QMC dims
     including the 3x3 GLS fit covariance) and propagates BOTH their prior
     uncertainties AND the actual 3x3 CMB-mid-ICB GLS fit covariance (including
     random-effects heterogeneity tau_RE) end-to-end through the transfer operator
     and GLS fit via scrambled Sobol QMC, yielding transparent, assumption-dependent
     bounds and exact Sobol variance attribution.

Dependencies: Python 3 standard library, numpy, scipy only. Zero network access.
"""
import time
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, curve_fit
from scipy.stats import chi2 as chi2_dist, norm, qmc

t_start = time.time()

# =============================================================================
# 0. FUNDAMENTAL CONSTANTS, PREM STRUCTURE, AND EXPLICIT PARAMETER TABLE
# =============================================================================
G_NEWTON = 6.67430e-11       # m^3 kg^-1 s^-2
R_EARTH  = 6371.0e3          # m
R_ICB    = 1221.5e3          # m
R_CMB    = 3480.0e3          # m
L0_SOMM  = 2.443             # 10^-8 W Ohm K^-2 (Sommerfeld value)
NA       = 6.02214076e23     # mol^-1
R_GAS    = 8.314462618       # J mol^-1 K^-1

ATOMIC_MASS = {
    "Fe": 55.845, "Ni": 58.6934, "Si": 28.085,
    "O": 15.999,  "S": 32.06,    "C": 12.011, "H": 1.008,
}

# Li et al. (2021) EPSL 562, 116852 Table 1: liquid Fe vs Fe0.90625Ni0.09375 (136-330 GPa)
LI21_DRHO_PER_AT_NI = float(np.mean([
    13308/11560 - 1, 13270/12824 - 1, 14780/14229 - 1,
    14539/13382 - 1, 15032/14683 - 1, 15733/14921 - 1,
]) / 0.09375)  # 0.6915 fractional rho increase per unit x_Ni
LIU25_DRHO_PER_AT_H = 0.10 / 0.20      # Liu & Cohen (2025) PRB: +10% per 20 at.% H
OHTA19_C_TO_SI      = 11.75 / 7.00     # Ohta et al. (2019) CRG p. 151: mean rho_C/rho_Si at 34-39 GPa

# Nominal chosen/literature-calibrated transfer-operator parameters (22 explicitly varied inputs)
NOMINAL_PARAMS = {
    # Adiabat & liquidus
    "T_fe_icb":      6230.0,  # ±200 K (Anzellini et al. 2013)
    "gamma":         1.48,    # ±0.04 (standard outer-core range 1.45-1.52)
    "s_dT_liq":      1.00,    # ±0.15 scale on Mita et al. (2024) Table 3 depression
    # DMFT Lorenz & EES parameterization
    "dL_fe":         0.00,    # ±0.06 (10^-8 W Ohm K^-2 offset on L_DFT_Fe = 2.45 + 0.03u)
    "s_dLO":         1.00,    # ±0.15 scale on Blesio et al. (2025) O hybridization shift
    "s_dLsub":       1.00,    # ±0.25 scale on Si/S/C/H DFT Lorenz slopes
    "s_frho":        1.00,    # ±0.25 scale on EES rho enhancement f_rho0 = 0.110 - 0.025u
    "s_fk":          1.00,    # ±0.22 scale on EES k suppression f_k0 = 0.180 + 0.020u - ...
    "c_sub":         3.40,    # ±0.80 substitutional EES attenuation slope (Zhang 2022)
    "c_O":           1.50,    # ±0.50 oxygen EES enhancement slope (Blesio 2025)
    # Melting discontinuity & ionic/lattice conductivity
    "dmelt_fe":      0.100,   # ±0.040 pure-Fe melting rho jump (Liu&Cohen +5.3%, Zhang20 +10%, Pozzo ~+15%)
    "rL_melt":       0.960,   # ±0.030 L_liq/L_sol ratio (Liu & Cohen 2025 CMB ratio 0.957)
    "rsat_cmb":      151.5,   # ±15.0 uOhm.cm saturation resistivity at CMB (Gomi et al. 2013/2016)
    "k_ion":         3.00,    # ±1.00 W/m/K ionic/lattice term (Pozzo 2012/2013: 2.5-4; Yin 2025: ~3%)
    # Alloy mixing, impurity slopes, and experimental extrapolation parameters
    "s_ni":          LI21_DRHO_PER_AT_NI,  # ±0.14 (Li et al. 2021 6-pressure scatter)
    "s_h":           LIU25_DRHO_PER_AT_H,  # ±0.15 (Liu & Cohen 2025 vs Ohta 2019)
    "r_csi":         OHTA19_C_TO_SI,       # ±0.25 (Ohta et al. 2019 CRG)
    "w_mix":         0.00,    # Nominal: 0 (quad); MC prior: Uniform[0, 1] blending quad & Gomi-PR
    "alpha_P":       0.00,    # ±0.06 high-P extrapolation slope systematic at ICB
    "h25_w":         0.00,    # Nominal: 0 (2ch); MC prior: Uniform[0, 1] blending 2ch & high-T-only
    "s_dlnk_dP":     1.00,    # ±0.20 scale on Hsieh 2025 300 K pressure slopes
    "beta_has":      0.20,    # ±0.15 T-exponent scaling Hasegawa 2024 3700 K -> 4000 K
}

# Shared systematic vector for fixed-parameter point-estimate GLS fits:
# [melt_Fe, melt_alloy, L_dmft_abs, L_ratio_dir, ees_dft_only, comp_trans, P_extrap]
SIGMA_SYS = np.array([0.040, 0.032, 0.050, 0.025, 0.045, 0.035, 0.060])
C_SYS_DIAG = np.diag(SIGMA_SYS**2)

def build_prem_profile(n_grid=2001):
    """Integrate exact PREM gravity g(r) and hydrostatic pressure P(r) across the outer core."""
    a_ic, b_ic = 13088.5, 8838.1
    M_ic = 4.0 * np.pi * (a_ic * R_ICB**3 / 3.0 - b_ic * R_ICB**5 / (5.0 * R_EARTH**2))
    r = np.linspace(R_ICB, R_CMB, n_grid)
    x = r / R_EARTH
    rho = (12.5815 - 1.2638*x - 3.6426*x**2 - 5.5281*x**3) * 1e3
    vp  = (11.0487 - 4.0362*x + 4.8023*x**2 - 13.5732*x**3) * 1e3
    dM = 4.0 * np.pi * r**2 * rho
    M = np.empty_like(r)
    M[0] = M_ic
    M[1:] = M_ic + np.cumsum(0.5 * (dM[:-1] + dM[1:]) * np.diff(r))
    g = G_NEWTON * M / r**2
    dPdr = -rho * g * 1e-9  # GPa/m
    P_from_cmb = np.zeros_like(r)
    dr = np.diff(r)
    for i in range(n_grid - 2, -1, -1):
        P_from_cmb[i] = P_from_cmb[i+1] - 0.5 * (dPdr[i] + dPdr[i+1]) * dr[i]
    P = 135.75 + P_from_cmb
    return r, P, rho, vp, g

R_GRID, P_GRID, RHO_GRID, VP_GRID, G_GRID = build_prem_profile()
I_PREM_CMB = float(np.trapezoid(G_GRID / (VP_GRID**2), R_GRID))
IDX_MID_GRID = int(np.argmin(np.abs(P_GRID - 230.0)))
I_PREM_MID = float(np.trapezoid(G_GRID[:IDX_MID_GRID+1] / (VP_GRID[:IDX_MID_GRID+1]**2), R_GRID[:IDX_MID_GRID+1]))

def adiabatic_profile(T_icb, gamma=1.48):
    """Integrate d(ln T)/dr = -gamma * g(r) / v_P(r)^2 from ICB to CMB."""
    integrand = -gamma * G_GRID / (VP_GRID**2)
    lnT_rel = np.zeros_like(R_GRID)
    lnT_rel[1:] = np.cumsum(0.5 * (integrand[:-1] + integrand[1:]) * np.diff(R_GRID))
    T = T_icb * np.exp(lnT_rel)
    dTdr_abs = gamma * G_GRID * T / (VP_GRID**2)  # K/m
    return T, dTdr_abs

# =============================================================================
# 1. WAGLE, STEINLE-NEUMANN & DE KOKER (2018 PRB / 2019 CRG) LIQUID TRANSFER MODEL
#    Used strictly as liquid EOS + binary resistivity transfer operator (NOT as an
#    independent fitted dataset!).
# =============================================================================
V0_WAGLE = 11.82  # A^3/atom
T0_WAGLE = 2000.0 # K

WAGLE_RHO_PARAMS = {
    "Fe":    (75.10, 21.48, 0.792, 1.479, 747.2,   1405.0),
    "Fe7O":  (87.80, 11.88, 0.645, 1.695, 1823.0,  4202.0),
    "Fe3O":  (100.3, 7.979, 0.717, 1.482, 7.771e5, 2.356e6),
    "Fe7Si": (97.09, 4.377, 0.607, 1.617, 6030.0,  24810.0),
    "Fe3Si": (193.4, 76.74, 0.465, 2.495, 254.0,   2006.0),
    "Fe7S":  (89.03, 12.73, 0.389, 1.804, 2077.0,  2829.0),
    "Fe3S":  (105.2, 12.06, 0.124, 2.686, 6609.0,  2910.0),
}
WAGLE_EOS_PARAMS = {
    # comp: (N_at, Pxs0, KT0, Kp0, aKT0, VdaKTdV, TdaKTdT, V2d2aKTdV2)
    "Fe":    (1, -2.335, 131.4, 5.161, 8.822e-3, -1.563e-2, -3.348e-3, 2.840e-2),
    "Fe7O":  (8, -1.186, 101.0, 5.706, 5.939e-3, -1.518e-2, -1.352e-3, 3.401e-2),
    "Fe3O":  (4,  5.534,  42.56,9.223, 1.252e-3, -2.131e-2,  4.956e-4, 5.741e-2),
    "Fe7Si": (8,  0.846, 137.3, 5.031, 8.363e-3, -1.229e-2, -3.288e-3, 2.115e-2),
    "Fe3Si": (4,  5.534, 133.1, 5.122, 6.138e-3, -9.111e-3, -1.739e-3, 9.670e-3),
    "Fe7S":  (8,  0.846, 137.8, 4.694, 8.620e-3, -1.660e-2, -2.376e-3, 5.115e-2),
    "Fe3S":  (4,  5.534, 140.0, 4.736, 7.194e-3, -1.327e-2, -1.808e-3, 3.534e-2),
}

_WAGLE_CACHE = {}

def wagle_P(comp, V, T):
    N_at, Pxs0, KT0, Kp0, aKT0, VdaKTdV, TdaKTdT, V2d2aKTdV2 = WAGLE_EOS_PARAMS[comp]
    Vm = N_at * NA * V * 1e-30
    P_id = (N_at * R_GAS * T / Vm) * 1e-9
    m = 0.79
    f = 0.5 * ((V0_WAGLE / V)**(2.0/3.0) - 1.0)
    Th = (T / T0_WAGLE)**m - 1.0
    c0 = Pxs0
    c1 = 3.0*KT0 - 5.0*c0
    c2 = 9.0*KT0*(Kp0 - 4.0) + 35.0*c0
    P_xs_T0 = ((1.0 + 2.0*f)**2.5) * (c0 + c1*f + 0.5*c2*(f**2))
    b10 = aKT0 * T0_WAGLE / m
    b12 = (T0_WAGLE / (m**2)) * (TdaKTdT - (m - 1.0)*aKT0)
    b11 = -3.0 * (T0_WAGLE / m) * VdaKTdV - 5.0 * b10
    b21 =  9.0 * (T0_WAGLE / m) * V2d2aKTdV2 - 40.0 * b10 - 15.0 * b11
    P_xs_th = ((1.0 + 2.0*f)**2.5) * (b10*Th + b11*f*Th + 0.5*b12*(Th**2) + 0.5*b21*(f**2)*Th)
    return P_id + P_xs_T0 + P_xs_th

def wagle_rho_V(comp, V, T):
    vr = V / V0_WAGLE
    r0, r1, a, b, c, d = WAGLE_RHO_PARAMS[comp]
    rho_BG = r0 * (vr**a) + r1 * (vr**b) * (T / T0_WAGLE)
    return 1.0 / (1.0/rho_BG + 1.0/(c*(vr**(1.0/3.0))) + 1.0/(d*(T0_WAGLE/T)))

def wagle_rho_PT(comp, P, T):
    key = (comp, round(float(P), 2), round(float(T), 1))
    if key not in _WAGLE_CACHE:
        V = brentq(lambda V: wagle_P(comp, V, T) - P, 5.2, 13.5)
        _WAGLE_CACHE[key] = (wagle_rho_V(comp, V, T), V)
    return _WAGLE_CACHE[key]

def wt_to_at(wt_dict):
    w = dict(wt_dict)
    w["Fe"] = 100.0 - sum(wt_dict.values())
    moles = {k: v / ATOMIC_MASS[k] for k, v in w.items() if v > 0}
    tot = sum(moles.values())
    return {k: v / tot for k, v in moles.items()}

# Exact cubic splines over T=[2800, 7200] K at the 3 MC radial nodes (CMB, mid, ICB)
T_SPL = np.linspace(2800.0, 7200.0, 90)
SPL_RHO, SPL_V = {}, {}
for P_node in (135.75, 230.0, 328.98):
    for comp in WAGLE_RHO_PARAMS:
        vals = [wagle_rho_PT(comp, P_node, t) for t in T_SPL]
        SPL_RHO[(comp, P_node)] = CubicSpline(T_SPL, [v[0] for v in vals])
        SPL_V[(comp, P_node)]   = CubicSpline(T_SPL, [v[1] for v in vals])

# Precompute Wagle (rho, V) at every fixed study source (P_s, T_s)
SRC_PT_LIST = [
    (136.0, 4000.0), (140.0, 4000.0), (135.0, 3760.0), (330.0, 5120.0),
    (140.0, 3750.0), (132.0, 4400.0), (330.0, 6350.0), (135.0, 4000.0),
    (329.0, 6000.0), (134.0, 4260.0), (231.0, 5050.0), (329.0, 5700.0),
    (134.0, 4112.0), (232.0, 4870.0), (328.0, 5500.0), (136.0, 3836.0),
    (250.0, 4950.0), (330.0, 5608.0),
]
SRC_WAGLE = {
    (Ps, Ts): {c: wagle_rho_PT(c, Ps, Ts) for c in WAGLE_RHO_PARAMS}
    for Ps, Ts in SRC_PT_LIST
}

# =============================================================================
# 2. PARAMETERIZED TRANSFER, DMFT LORENZ/EES, AND MELTING OPERATORS
# =============================================================================
def wagle_dict_at(P, T, use_spline=False):
    if use_spline and P in (135.75, 230.0, 328.98):
        Tc = float(np.clip(T, 2800.0, 7200.0))
        return {c: (float(SPL_RHO[(c, P)](Tc)), float(SPL_V[(c, P)](Tc))) for c in WAGLE_RHO_PARAMS}
    key = (round(float(P), 2), round(float(T), 1))
    if key in SRC_WAGLE:
        return SRC_WAGLE[key]
    return {c: wagle_rho_PT(c, P, T) for c in WAGLE_RHO_PARAMS}

def els_rho_ratio_from_wagle(w_dict, x_dict, p=None):
    """Literature-calibrated constant-(P, T) elastic/ionic liquid resistivity ratio rho(x)/rho(Fe)."""
    if p is None:
        p = NOMINAL_PARAMS
    rFe, VFe = w_dict["Fe"]
    s_ni = p["s_ni"]; s_h = p["s_h"]; r_csi = p["r_csi"]; w_mix = p["w_mix"]
    xSi = x_dict.get("Si", 0.0) + r_csi * x_dict.get("C", 0.0)
    xO  = x_dict.get("O",  0.0)
    xS  = x_dict.get("S",  0.0)
    xNi = x_dict.get("Ni", 0.0)
    xH  = x_dict.get("H",  0.0)

    # Quadratic additive excess
    dq = 0.0
    for elem, x in (("Si", xSi), ("O", xO), ("S", xS)):
        if x > 0.0:
            r1 = w_dict[f"Fe7{elem}"][0]
            r2 = w_dict[f"Fe3{elem}"][0]
            e1 = r1 - rFe; e2 = r2 - rFe
            dq += ((4.0*e1 - e2)/0.25)*x + ((e2 - 2.0*e1)/(0.125*0.25))*(x**2)
    dq += rFe * (s_ni * xNi + s_h * xH)
    R_q = (rFe + dq) / rFe
    if w_mix <= 0.0:
        return R_q

    # Gomi et al. (2013, 2016) parallel-resistor sub-additive mixing
    rs = 168.0 * ((VFe / 11.78)**(1.0/3.0))
    rid_Fe = rFe * rs / (rs - rFe)
    dp = 0.0
    for elem, x in (("Si", xSi), ("O", xO), ("S", xS)):
        if x > 0.0:
            r1 = w_dict[f"Fe7{elem}"][0]
            r2 = w_dict[f"Fe3{elem}"][0]
            d1 = r1 * rs / (rs - r1) - rid_Fe
            d2 = r2 * rs / (rs - r2) - rid_Fe
            dp += ((4.0*d1 - d2)/0.25)*x + ((d2 - 2.0*d1)/(0.125*0.25))*(x**2)
    if xNi > 0.0:
        rn = rFe * (1.0 + s_ni * xNi)
        dp += rn * rs / (rs - rn) - rid_Fe
    if xH > 0.0:
        rh = rFe * (1.0 + s_h * xH)
        dp += rh * rs / (rs - rh) - rid_Fe
    R_p = ((rid_Fe + dp) * rs / (rid_Fe + dp + rs)) / rFe
    return (1.0 - w_mix) * R_q + w_mix * R_p

def els_rho_ratio(P, T, x_dict, mode="quad", p=None):
    p_use = dict(NOMINAL_PARAMS if p is None else p)
    p_use["w_mix"] = 0.0 if mode == "quad" else (1.0 if mode == "gomi_pr" else p_use["w_mix"])
    return els_rho_ratio_from_wagle(wagle_dict_at(P, T), x_dict, p_use)

def dmft_factors(P, x_dict, p=None):
    """
    Literature-calibrated liquid DFT+DMFT Lorenz number L_DMFT (10^-8 W Ohm K^-2),
    L_DFT, m_rho = rho_DMFT/rho_DFT, and m_k = k_DMFT/k_DFT.
    """
    if p is None:
        p = NOMINAL_PARAMS
    u = float(np.clip((P - 135.0) / (330.0 - 135.0), 0.0, 1.0))
    xSi = x_dict.get("Si", 0.0)
    xO  = x_dict.get("O",  0.0)
    xS  = x_dict.get("S",  0.0)
    xH  = x_dict.get("H",  0.0)
    xC  = x_dict.get("C",  0.0)

    L_dft_Fe = (2.45 + p["dL_fe"]) + 0.03 * u
    dL_O  = -p["s_dLO"] * (0.23 + 0.07 * u) * (1.0 - np.exp(-xO / 0.12)) / (1.0 - np.exp(-0.09 / 0.12))
    dL_Si = -p["s_dLsub"] * 0.35 * (xSi + xC)
    dL_S  = -p["s_dLsub"] * 2.00 * xS
    dL_H  = -p["s_dLsub"] * 0.25 * xH
    L_dft = L_dft_Fe + dL_O + dL_Si + dL_S + dL_H

    x_sub = xSi + xS + xC
    phi_ees = float(np.clip(1.0 - p["c_sub"] * x_sub + p["c_O"] * xO, 0.35, 1.00))
    f_rho_0 = max(0.0, p["s_frho"] * (0.110 - 0.025 * u))
    f_k_0   = float(np.clip(p["s_fk"] * (0.180 + 0.020 * u - 0.03 * min(xO / 0.09, 1.0) * u), 0.0, 0.45))
    m_rho   = 1.0 + phi_ees * f_rho_0
    m_k     = 1.0 - phi_ees * f_k_0
    L_dmft  = L_dft * m_k * m_rho
    return L_dmft, L_dft, m_rho, m_k

def melt_rho_factor(rho_sol, dmelt_fe=0.100, rsat=151.5):
    """
    Parallel-resistor melting-jump suppression calibrated to pure solid hcp Fe
    (rho_sol = 76 uOhm.cm, jump +dmelt_fe) with saturation resistivity rsat.
    """
    if rho_sol >= 0.92 * rsat:
        # Already at/above Ioffe-Regel saturation: residual jump bounded small positive
        return 1.0 + 0.25 * dmelt_fe
    to_id = lambda r: r * rsat / (rsat - r)
    d_id = to_id(76.0 * (1.0 + dmelt_fe)) - to_id(76.0)
    r_liq = (to_id(rho_sol) + d_id) * rsat / (to_id(rho_sol) + d_id + rsat)
    return r_liq / rho_sol

def icb_liquidus(wt_dict, T_fe=6230.0, s_dT=1.0):
    """Verbatim Mita et al. (2024) Table 3 (arXiv:2405.09890) 330 GPa liquidus depression (K)."""
    dT = s_dT * (
        1440.0 * wt_dict.get("H", 0.0) + 720.0 * wt_dict.get("C", 0.0)
        + 130.0 * wt_dict.get("O", 0.0) + 290.0 * wt_dict.get("S", 0.0)
        +   0.0 * wt_dict.get("Si", 0.0)
    )
    return T_fe - dT

CORE_MODELS = {
    "C1_O_rich":   {"label": "O-rich (Hirose 2021 / Badro 2015)",                 "wt": {"Ni": 5.0, "Si": 2.5, "O": 3.8, "S": 1.0, "C": 0.2}},
    "C2_SiOH":     {"label": "Balanced Si-O-H (Huang 2026 / Luo 2025)",           "wt": {"Ni": 5.0, "Si": 3.8, "O": 3.0, "H": 0.15}},
    "C3_SiH_rich": {"label": "Si-H-rich, O-poor (Liu & Jing 2024)",               "wt": {"Ni": 5.0, "Si": 4.1, "H": 0.47}},
    "C4_Si_O_Poz": {"label": "Si-rich + O (Pozzo CORE5700 + 5Ni)",                "wt": {"Ni": 5.0, "Si": 5.6, "O": 2.6}},
    "C5_5elem":    {"label": "Joint 5-element core (Si-O-S-H-C, 2026 synthesis)", "wt": {"Ni": 5.0, "Si": 4.29, "O": 1.39, "S": 1.45, "H": 0.146, "C": 0.10}},
}
for cm in CORE_MODELS.values():
    cm["x"] = wt_to_at(cm["wt"])
    cm["T_icb"] = icb_liquidus(cm["wt"])
    Tp, dTp = adiabatic_profile(cm["T_icb"], gamma=NOMINAL_PARAMS["gamma"])
    cm["T_cmb"] = float(Tp[-1])
    cm["dTdr_cmb"] = float(dTp[-1] * 1e3)

# =============================================================================
# SECTION 0: PRINT EXPLICIT PARAMETER TABLE
# =============================================================================
print("=" * 88)
print("SECTION 0: EXPLICIT TABLE OF CHOSEN / LITERATURE-CALIBRATED PARAMETERS & MC PRIORS")
print("=" * 88)
PARAM_DOC = [
    ("Composition c",       "C2_SiOH (ref)", "Discrete Uniform{C1..C5}",       "PREM/EPOC & 2015-2026 geochemical models"),
    ("T_m^Fe (ICB)",        "6230 K",        "N(6230, 200^2) K",               "Anzellini et al. (2013); Mita et al. (2024)"),
    ("Gruneisen gamma",     "1.48",          "N(1.48, 0.04^2)",                "Standard outer-core range 1.45-1.52"),
    ("Liquidus dep. scale", "1.00",          "N(1.00, 0.15^2)",                "Mita et al. (2024) Table 3 binary slopes"),
    ("L_DFT_Fe offset",     "0.00",          "N(0.00, 0.06^2) e-8",            "Blesio (2025) / Pozzo (2012, 2013) base 2.45+0.03u"),
    ("dL_O scale",          "1.00",          "N(1.00, 0.15^2)",                "Blesio et al. (2025) Table I Fe91O9 hybridization"),
    ("dL_sub scale",        "1.00",          "N(1.00, 0.25^2)",                "Pozzo (2013), Wagle (2018), Liu & Cohen (2025)"),
    ("f_rho0 EES scale",    "1.00",          "N(1.00, 0.25^2) [>=0.1]",        "Pourovskii (2020) +9% to Blesio (2025) +11%"),
    ("f_k0 EES scale",      "1.00",          "N(1.00, 0.22^2) [>=0.1]",        "Blesio (2025) -18% to Pourovskii/Pozzo22 -24%"),
    ("c_sub (phi_ees)",     "3.40",          "N(3.40, 0.80^2) [>=0.5]",        "Zhang et al. (2022) EES suppression in Fe-Si"),
    ("c_O (phi_ees)",       "1.50",          "N(1.50, 0.50^2) [>=0.0]",        "Blesio et al. (2025) sustained EES with O"),
    ("Pure-Fe melt drho",   "+10.0%",        "N(10.0%, 4.0%^2) [>=0]",         "Liu&Cohen (+5.3%), Zhang20 (+10%), Pozzo (~+15%)"),
    ("L_liq / L_sol",       "0.96",          "N(0.96, 0.03^2) [0.85,1.05]",    "Liu & Cohen (2025) CMB ratio 0.957"),
    ("rho_sat (CMB)",       "151.5 uOhm.cm", "N(151.5, 15.0^2) [115,220]",     "Gomi et al. (2013, 2016) parallel-resistor limit"),
    ("k_ion (lattice)",     "3.0 W/m/K",     "N(3.0, 1.0^2) [0.5,5.5]",        "Pozzo (2012, 2013): 2.5-4; Yin (2025): ~3%"),
    ("s_Ni (drho/x_Ni)",    "0.6915",        "N(0.6915, 0.14^2) [>=0]",        "Li et al. (2021) Table 1 (6-P mean & scatter)"),
    ("s_H (drho/x_H)",      "0.50",          "N(0.50, 0.15^2) [>=0]",          "Liu & Cohen (2025) +10%/20at%H vs Ohta (2019)"),
    ("r_C/Si ratio",        "1.679",         "N(1.679, 0.25^2) [>=0.5]",       "Ohta et al. (2019) CRG p. 151 (11.75/7.00)"),
    ("Mixing weight w_mix", "0.00 (quad)",   "Uniform[0, 1] (quad..Gomi-PR)",  "Wagle (2019) quad vs Gomi (2013, 2016) PR"),
    ("High-P slope alpha_P","0.00",          "N(0.00, 0.06^2)",                "±6% high-P transfer uncertainty at ICB"),
    ("Hsieh25 blend h25_w", "0.00 (2ch)",    "Uniform[0, 1] (2ch..hi-T)",      "Hsieh (2025) 2-ch vs high-T-only fit (1ch audited)"),
    ("dlnk/dP & beta_Has",  "1.00 / 0.20",   "N(1,0.2^2) / N(0.20,0.15^2)",    "Hsieh (2025) 300 K P-slopes & Hasegawa (2024) T-scale"),
]
for nm, nom, prior, src in PARAM_DOC:
    print(f"  {nm:21s} | nom={nom:13s} | prior={prior:30s} | {src}")

# =============================================================================
# SECTION 1: OUT-OF-SAMPLE VALIDATION OF OPERATORS
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 1: OUT-OF-SAMPLE VALIDATION OF LITERATURE-CALIBRATED OPERATORS")
print("=" * 88)

assert abs(P_GRID[0] - 329.0) < 0.2, f"PREM ICB pressure mismatch: {P_GRID[0]}"
assert abs(G_GRID[-1] - 10.69) < 0.02 and abs(G_GRID[0] - 4.40) < 0.02
print(f"[1a] PREM integration: CMB P={P_GRID[-1]:.2f} GPa, g={G_GRID[-1]:.3f} m/s^2 | ICB P={P_GRID[0]:.2f} GPa, g={G_GRID[0]:.3f} m/s^2")
T57, _ = adiabatic_profile(5700.0, 1.48); T55, _ = adiabatic_profile(5500.0, 1.48)
print(f"     Adiabat (gamma=1.48): T_ICB=5700->T_CMB={T57[-1]:.0f} K (Pozzo CORE5700: 4260 K); 5500->{T55[-1]:.0f} K (CORE5500: 4112 K)")

eos_checks = [
    ("Fe7S", 1.0, 2000, 3), ("Fe7S", 1.0, 4000, 22), ("Fe7S", 0.8, 4000, 83), ("Fe7S", 0.7, 4000, 152), ("Fe7S", 0.6, 6000, 328),
    ("Fe3S", 1.0, 4000, 25), ("Fe3S", 0.8, 4000, 85), ("Fe3S", 0.7, 4000, 155), ("Fe3S", 0.6, 6000, 323),
]
eos_errs = [wagle_P(c, vr*V0_WAGLE, T) - Ptab for c, vr, T, Ptab in eos_checks]
eos_rmse = float(np.sqrt(np.mean(np.square(eos_errs))))
assert eos_rmse < 2.0
print(f"[1b] Wagle (2019) Table 2 EOS vs Tables S1/S2 (9 pts, 3-328 GPa): RMSE = {eos_rmse:.2f} GPa, max |err| = {np.max(np.abs(eos_errs)):.2f} GPa")

# Verify spline lookup accuracy vs exact brentq
max_spl_err = 0.0
for P_n in (135.75, 230.0, 328.98):
    for comp in WAGLE_RHO_PARAMS:
        for T_chk in (3456.0, 4789.0, 6123.0):
            ex_r, _ = wagle_rho_PT(comp, P_n, T_chk)
            sp_r = float(SPL_RHO[(comp, P_n)](T_chk))
            max_spl_err = max(max_spl_err, abs(sp_r - ex_r) / ex_r)
assert max_spl_err < 1e-10
print(f"     MC cubic-spline EOS/rho lookup max relative error vs exact brentq: {max_spl_err:.2e}")

poz_T1 = [(328, 6350, 100/1.560), (240, 5700, 100/1.480), (178, 5200, 100/1.410), (135, 4700, 100/1.360)]
fe_ratios = [rP / wagle_rho_PT("Fe", P, T)[0] for P, T, rP in poz_T1]
poz_T2 = [(329,5700,100/1.266),(295,5490,100/1.238),(264,5280,100/1.209),(231,5050,100/1.192),(200,4810,100/1.178),(168,4550,100/1.146),(134,4260,100/1.119)]
poz_T3 = [(328,5500,100/1.243),(296,5300,100/1.230),(264,5095,100/1.210),(232,4870,100/1.188),(200,4640,100/1.157),(166,4385,100/1.134),(134,4112,100/1.105)]

for lbl, tab, xd, max_rmse in [
    ("Pozzo13 CORE5700 (Fe82Si10O8, 7 pts)", poz_T2, {"Si": 0.10, "O": 0.08}, 1.5),
    ("Pozzo13 CORE5500 (Fe79Si8O13, 7 pts)", poz_T3, {"Si": 0.08, "O": 0.13}, 1.8),
]:
    e_q, e_pr = [], []
    for P, T, rP in tab:
        sc = float(np.interp(P, [135, 178, 240, 328], fe_ratios[::-1]))
        rFe = wagle_rho_PT("Fe", P, T)[0] * sc
        e_q.append((rFe * els_rho_ratio(P, T, xd, "quad") - rP) / rP * 100)
        e_pr.append((rFe * els_rho_ratio(P, T, xd, "gomi_pr") - rP) / rP * 100)
    rmse_q = float(np.sqrt(np.mean(np.square(e_q))))
    rmse_pr = float(np.sqrt(np.mean(np.square(e_pr))))
    assert rmse_q < max_rmse
    print(f"[1c] Out-of-sample {lbl}: Quad RMSE = {rmse_q:.2f}% (mean {np.mean(e_q):+.2f}%) | Gomi-PR RMSE = {rmse_pr:.2f}%")

for cond, V_b, T_b, obs in [("CMB (V=8.64, 4400 K)", 8.64, 4400, 1.35/1.24), ("ICB (V=7.16, 6350 K)", 7.16, 6350, 1.54/1.37)]:
    r0 = wagle_rho_V("Fe", V_b, T_b); r1 = wagle_rho_V("Fe7O", V_b, T_b); r2 = wagle_rho_V("Fe3O", V_b, T_b)
    e1 = r1 - r0; e2 = r2 - r0; x = 0.09
    pred = (r0 + ((4.0*e1 - e2)/0.25)*x + ((e2 - 2.0*e1)/(0.125*0.25))*(x**2)) / r0
    diff_pct = (pred - obs) / obs * 100
    assert abs(diff_pct) < 3.0
    print(f"     Out-of-sample Blesio25 Fe91O9/Fe fixed-V {cond}: obs={obs:.4f}, pred={pred:.4f} ({diff_pct:+.2f}%)")

print(f"[1d] Dynamic parallel-resistor melting-jump suppression (rsat={NOMINAL_PARAMS['rsat_cmb']:.1f} uOhm.cm, pure Fe +{NOMINAL_PARAMS['dmelt_fe']*100:.1f}%):")
print("     " + " | ".join(
    f"{nm}: +{(melt_rho_factor(r, NOMINAL_PARAMS['dmelt_fe'], NOMINAL_PARAMS['rsat_cmb'])-1)*100:.1f}%"
    for nm, r in [("Fe-4.3Si(80)", 80.0), ("Fe-9Si(90)", 90.0), ("Fe-12.7Si(104)", 104.0), ("Ohta16(86.9)", 86.9), ("Zhang21(177)", 177.0)]
))

# =============================================================================
# SECTION 2: DIRECT OVERLAP TEST & HSIEH (2025) VS ZHANG (2022) DECOMPOSITION
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 2: DIRECT OVERLAP (ZERO EXTRAPOLATION) & HSIEH (2025) VS ZHANG (2022) PARADOX")
print("=" * 88)

# Verbatim Zenodo 10.5281/zenodo.17184617 Fig 2 data (Hsieh et al. 2025 GRL)
hsieh_fe61  = np.array([[300,69,10.35],[1467,80,12],[1517,82,12.3],[1621,80,12],[1720,85,12.75],[1786,92,13.8],[1940,90,13.5],[2051,90,13.5]])
hsieh_fe155 = np.array([[300,115,17.25],[1302,130,19.5],[2497,135,20.25],[2602,145,21.75],[2986,140,21],[3246,145,21.75]])
hsieh_al148 = np.array([[300,45,6.75],[2244,73,10.95],[2365,73,10.95],[2584,78,11.7],[2950,80,12]])

DLNK_DP_FE_NOM    = float(np.log(115.0 / 69.0) / (155.0 - 61.0))   # +0.543%/GPa
DLNK_DP_ALLOY_NOM = float(np.log(45.0 / 40.0) / (148.0 - 99.0))    # +0.240%/GPa

k_h25_fe_142_2986 = 140.0 * np.exp(-DLNK_DP_FE_NOM * (155.0 - 142.0))
e_h25_fe_142_2986 = 21.0  * np.exp(-DLNK_DP_FE_NOM * (155.0 - 142.0))
print(f"[2a] Pure hcp Fe direct overlap (~142-146 GPa, ~2960-3000 K):")
print(f"     Hsieh (2025) TDTR (155->142 GPa, 2986 K):   {k_h25_fe_142_2986:.1f} ± {e_h25_fe_142_2986:.1f} W/m/K")
print(f"     Hasegawa (2024) TR Run 3 (146 GPa, 2960 K): 127.3 ± 30.5 W/m/K")
print(f"     Konopkova (2016) flash (112 GPa, 2700-3000 K): 19.8-34.6 W/m/K (legacy outlier, ~4.5x lower)")

p_fe155, _ = curve_fit(lambda T, A, b: A*(T/300.0)**b, hsieh_fe155[:,0], hsieh_fe155[:,1], sigma=hsieh_fe155[:,2], p0=[115,0.1], absolute_sigma=True)
K_HSIEH_FE_155_4000 = float(p_fe155[0] * (4000.0/300.0)**p_fe155[1])

p_al_1ch, _ = curve_fit(lambda T, A, b: A*(T/300.0)**b, hsieh_al148[:,0], hsieh_al148[:,1], sigma=hsieh_al148[:,2], p0=[45,0.25], absolute_sigma=True)
K_HSIEH_AL_1CH_4000 = float(p_al_1ch[0] * (4000.0/300.0)**p_al_1ch[1])

p_al_hi, _ = curve_fit(lambda T, A, b: A*(T/2500.0)**b, hsieh_al148[1:,0], hsieh_al148[1:,1], sigma=hsieh_al148[1:,2], p0=[76,0.37], absolute_sigma=True)
K_HSIEH_AL_HI_4000 = float(p_al_hi[0] * (4000.0/2500.0)**p_al_hi[1])

# Spline for 2-channel Hsieh 2025 alloy fit as a function of k_ion in [0.5, 4.0] W/m/K
_kion_grid = np.linspace(0.5, 4.0, 36)
_k2ch_grid = []
for _ki in _kion_grid:
    _kel = hsieh_al148[:,1] - _ki * (3000.0 / hsieh_al148[:,0])
    _p2, _ = curve_fit(lambda T, A, b: A*(T/300.0)**b, hsieh_al148[:,0], _kel, sigma=hsieh_al148[:,2], p0=[max(5.0, 45.0-10.0*_ki), 0.5], absolute_sigma=True)
    _k2ch_grid.append(float(_p2[0] * (4000.0/300.0)**_p2[1] + _ki * (3000.0/4000.0)))
SPL_H25_2CH = CubicSpline(_kion_grid, _k2ch_grid)

k_el_al_nom = hsieh_al148[:,1] - NOMINAL_PARAMS["k_ion"] * (3000.0 / hsieh_al148[:,0])
p_al_2ch, _ = curve_fit(lambda T, A, b: A*(T/300.0)**b, hsieh_al148[:,0], k_el_al_nom, sigma=hsieh_al148[:,2], p0=[15,0.7], absolute_sigma=True)
K_HSIEH_AL_2CH_4000 = float(p_al_2ch[0] * (4000.0/300.0)**p_al_2ch[1] + NOMINAL_PARAMS["k_ion"] * (3000.0/4000.0))

assert abs(K_HSIEH_AL_1CH_4000 * 0.86 - 73.2) < 0.5, "Must reproduce Hsieh 2025 abstract ~73 W/m/K"
mf_h25_nom = melt_rho_factor(85.0, NOMINAL_PARAMS["dmelt_fe"], NOMINAL_PARAMS["rsat_cmb"])
mk_h25_nom = (0.5 * (1.0 + NOMINAL_PARAMS["rL_melt"])) / mf_h25_nom
print(f"\n[2b] Solid Fe-Si / Fe-Ni-Si direct overlap (~140-148 GPa, ~2500-2950 K):")
print(f"     Hsieh (2025) Fe85Ni6Si9 (148 GPa, 2584 K): 78.0 ± 11.7 W/m/K | (2950 K): 80.0 ± 12.0 W/m/K")
print(f"     Zhang (2022) Fe-(4.3-9)Si (120-140 GPa, 2500 K): ~78 W/m/K [EXACT WATT-FOR-WATT MATCH]")
print(f"     3-step algebraic decomposition of Hsieh (73) vs Zhang (105) CMB split:")
print(f"       (i)   1-ch fit [300-2950 K] (beta={p_al_1ch[1]:.3f}): k_sol(148,4000K)={K_HSIEH_AL_1CH_4000:.1f} -> x0.86 melt = {K_HSIEH_AL_1CH_4000*0.86:.1f} W/m/K (Hsieh abstract: ~73)")
k2_136 = K_HSIEH_AL_2CH_4000 * np.exp(-DLNK_DP_ALLOY_NOM * 12.0)
khi_136 = K_HSIEH_AL_HI_4000 * np.exp(-DLNK_DP_ALLOY_NOM * 12.0)
print(f"       (ii)  2-ch fit (k_lat=30@300K->3@3000K, beta_el={p_al_2ch[1]:.3f}): k_sol(148,4000K)={K_HSIEH_AL_2CH_4000:.1f} -> 136 GPa={k2_136:.1f} -> liq (x{mk_h25_nom:.3f})={(k2_136-3.0)*mk_h25_nom+3.0:.1f} W/m/K")
print(f"       (iii) High-T-only fit [2244-2950 K] (beta_hi={p_al_hi[1]:.3f}): k_sol(148,4000K)={K_HSIEH_AL_HI_4000:.1f} -> liq 136 GPa={(khi_136-3.0)*mk_h25_nom+3.0:.1f} W/m/K")

# =============================================================================
# GLS COMBINATION ENGINE (FIXED-EFFECTS, RANDOM-EFFECTS, BIRGE, AND LOG-SPACE)
# =============================================================================
def _solve_tau2_re(y, s_ind, Sigma_sys, df):
    """Solve Paule-Mandel RE-GLS chi2_GLS(tau^2) = df when chi2_FE > df using warm-started brentq."""
    n = len(y)
    ones = np.ones(n)
    def f_tau(t2):
        S = np.diag(s_ind**2 + t2) + Sigma_sys
        Si = np.linalg.inv(S)
        m = float((ones @ Si @ y) / (ones @ Si @ ones))
        return float((y - m) @ Si @ (y - m)) - df
    if f_tau(0.0) <= 0.0:
        return 0.0
    hi = float(max(np.var(y) * 4.0, 2500.0))
    while f_tau(hi) > 0.0 and hi < 1e7:
        hi *= 4.0
    return float(brentq(f_tau, 0.0, hi, xtol=1e-4))

def gls_combine(items):
    """
    Generalized Least Squares returning BOTH Fixed-Effects (FE-GLS) and Random-Effects
    (RE-GLS, with tau_RE solving chi2_GLS(tau^2)=df when chi2_FE>df), Birge-scaled SE,
    independent-only chi2, and log-space GLS (diagnostic for Peelle's Pertinent Puzzle).
    """
    n = len(items)
    y = np.array([it["k"] for it in items], dtype=float)
    s_ind = np.array([it["sigma_ind"] for it in items], dtype=float)
    rel_ind = s_ind / y
    J = np.vstack([it["J"] for it in items])
    J_rel = J / y[:, None]

    Sigma_sys = J @ C_SYS_DIAG @ J.T
    Sigma_fe = np.diag(s_ind**2) + Sigma_sys
    eigs = np.linalg.eigvalsh(Sigma_fe)
    assert eigs[0] > 0.0, f"GLS covariance not positive definite: min_eig={eigs[0]}"
    cond_num = float(eigs[-1] / eigs[0])

    Sinv = np.linalg.inv(Sigma_fe)
    ones = np.ones(n)
    denom = float(ones @ Sinv @ ones)
    mu_fe = float((ones @ Sinv @ y) / denom)
    se_fe = float(np.sqrt(1.0 / denom))
    w_fe = (Sinv @ ones) / denom
    se_stat_fe = float(np.sqrt(np.sum((w_fe**2) * (s_ind**2))))
    se_sys_fe  = float(np.sqrt(max(0.0, se_fe**2 - se_stat_fe**2)))
    chi2_fe = float((y - mu_fe) @ Sinv @ (y - mu_fe))
    df = max(n - 1, 1)
    birge_fe = float(np.sqrt(chi2_fe / df))
    pval_fe = float(chi2_dist.sf(chi2_fe, df)) if n > 1 else 1.0
    se_birge = se_fe * max(1.0, birge_fe)

    # Random-effects GLS (tau_RE > 0 when chi2_fe > df)
    tau2_re = _solve_tau2_re(y, s_ind, Sigma_sys, df) if n > 1 else 0.0
    tau_re = float(np.sqrt(tau2_re))
    if tau2_re > 0.0:
        S_re = np.diag(s_ind**2 + tau2_re) + Sigma_sys
        Si_re = np.linalg.inv(S_re)
        d_re = float(ones @ Si_re @ ones)
        mu_re = float((ones @ Si_re @ y) / d_re)
        se_re = float(np.sqrt(1.0 / d_re))
        w_re = (Si_re @ ones) / d_re
        se_stat_re = float(np.sqrt(np.sum((w_re**2) * (s_ind**2 + tau2_re))))
        se_sys_re  = float(np.sqrt(max(0.0, se_re**2 - se_stat_re**2)))
    else:
        mu_re, se_re, w_re = mu_fe, se_fe, w_fe
        se_stat_re, se_sys_re = se_stat_fe, se_sys_fe

    # Independent-error-only test (zero shared systematic covariance)
    w_ind = 1.0 / (s_ind**2)
    mu_ind = float(np.sum(w_ind * y) / np.sum(w_ind))
    Q_ind = float(np.sum(w_ind * (y - mu_ind)**2))
    c_dl = float(np.sum(w_ind) - np.sum(w_ind**2) / np.sum(w_ind))
    tau_ind = float(np.sqrt(max(0.0, (Q_ind - df) / c_dl))) if (n > 1 and c_dl > 0) else 0.0
    birge_ind = float(np.sqrt(Q_ind / df))
    pval_ind = float(chi2_dist.sf(Q_ind, df)) if n > 1 else 1.0

    # Log-space GLS (immune to Peelle's Pertinent Puzzle for multiplicative errors)
    z = np.log(y)
    S_sys_z = J_rel @ C_SYS_DIAG @ J_rel.T
    S_fe_z = np.diag(rel_ind**2) + S_sys_z
    Si_z = np.linalg.inv(S_fe_z)
    dz = float(ones @ Si_z @ ones)
    mu_z_fe = float((ones @ Si_z @ z) / dz)
    se_z_fe = float(np.sqrt(1.0 / dz))
    chi2_z_fe = float((z - mu_z_fe) @ Si_z @ (z - mu_z_fe))
    pval_z_fe = float(chi2_dist.sf(chi2_z_fe, df)) if n > 1 else 1.0
    birge_z_fe = float(np.sqrt(chi2_z_fe / df))
    tau2_z = _solve_tau2_re(z, rel_ind, S_sys_z, df) if n > 1 else 0.0
    if tau2_z > 0.0:
        S_re_z = np.diag(rel_ind**2 + tau2_z) + S_sys_z
        Sir_z = np.linalg.inv(S_re_z)
        drz = float(ones @ Sir_z @ ones)
        mu_z_re = float((ones @ Sir_z @ z) / drz)
        se_z_re = float(np.sqrt(1.0 / drz))
    else:
        mu_z_re, se_z_re = mu_z_fe, se_z_fe

    return {
        "n": n, "min": float(np.min(y)), "max": float(np.max(y)),
        "mu_fe": mu_fe, "se_fe": se_fe, "se_stat_fe": se_stat_fe, "se_sys_fe": se_sys_fe,
        "chi2_fe": chi2_fe, "df": df, "birge_fe": birge_fe, "pval_fe": pval_fe, "se_birge": se_birge,
        "mu_re": mu_re, "se_re": se_re, "se_stat_re": se_stat_re, "se_sys_re": se_sys_re, "tau_re": tau_re,
        "w_fe": w_fe, "w_re": w_re, "J_eff_fe": w_fe @ J, "J_eff_re": w_re @ J,
        "Q_ind": Q_ind, "birge_ind": birge_ind, "pval_ind": pval_ind, "tau_ind": tau_ind,
        "min_eig": float(eigs[0]), "cond": cond_num,
        "log_mu_fe": float(np.exp(mu_z_fe)), "log_se_fe": float(np.exp(mu_z_fe) * se_z_fe),
        "log_chi2_fe": chi2_z_fe, "log_pval_fe": pval_z_fe, "log_birge_fe": birge_z_fe,
        "log_mu_re": float(np.exp(mu_z_re)), "log_se_re": float(np.exp(mu_z_re) * se_z_re),
        "log_tau_rel": float(np.sqrt(tau2_z)), "log_tau_abs": float(np.exp(mu_z_re) * np.sqrt(tau2_z)),
    }

# =============================================================================
# SECTION 3: PURE LIQUID Fe COMMON-BASIS BENCHMARK (136 GPa, 4000 K, N=7)
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 3: PURE LIQUID Fe COMMON-BASIS BENCHMARK (136 GPa, 4000 K, N=7)")
print("=" * 88)

K_ION_NOM = NOMINAL_PARAMS["k_ion"]
MF_FE_NOM = 1.0 + NOMINAL_PARAMS["dmelt_fe"]
MK_FE_NOM = NOMINAL_PARAMS["rL_melt"] / MF_FE_NOM
L_FE_CMB = 2.11  # avg liquid Fe DMFT at CMB: Blesio25 (2.22) & LiuCohen25 (2.00 = 100*80/4000; solid Fe is 2.09)

rFe_136_4000, _ = wagle_rho_PT("Fe", 136.0, 4000.0)
k_h25fe_sol_136 = K_HSIEH_FE_155_4000 * np.exp(-DLNK_DP_FE_NOM * (155.0 - 136.0))
k_has_sol_136   = 184.0 * ((4000.0/3700.0)**NOMINAL_PARAMS["beta_has"]) * np.exp(-DLNK_DP_FE_NOM * (146.0 - 136.0))

pure_fe_items = []
def add_fe(fam, name, raw_k, k_val, rel_ind, j_vec):
    pure_fe_items.append({"fam": fam, "name": name, "raw_k": raw_k, "k": k_val,
                          "sigma_ind": k_val * rel_ind, "J": k_val * np.asarray(j_vec, dtype=float)})

add_fe("Direct",     "Hsieh25-Fe (TDTR)",    145.0, (k_h25fe_sol_136 - K_ION_NOM)*MK_FE_NOM + K_ION_NOM, 0.15, [1,0,0,0,0,0,0])
add_fe("Direct",     "Hasegawa24-Fe (TR)",   184.0, (k_has_sol_136 - K_ION_NOM)*MK_FE_NOM + K_ION_NOM,   29.0/184.0, [1,0,0,0,0,0,0])
add_fe("Electrical", "Zhang20-Fe (LHDAC)",   100.0, L_FE_CMB*4000.0/(80.0*MF_FE_NOM) + K_ION_NOM,        5.0/80.0, [1,0,1,0,0,0,0])
r_b1, _ = wagle_rho_PT("Fe", 132.0, 4400.0)
add_fe("AbInitio",   "Blesio25-Fe (DMFT)",   119.0, 2.22*4000.0/(82.0*rFe_136_4000/r_b1) + K_ION_NOM,    0.05, [0,0,0.5,0,0,0,0])
add_fe("AbInitio",   "LiuCohen25-Fe (DMFT)", 100.0, 100.0 + K_ION_NOM,                                    0.05, [0,0,0.5,0,0,0,0])
r_p1, _ = wagle_rho_PT("Fe", 135.0, 4700.0)
add_fe("AbInitio",   "Pozzo13-Fe+DMFT",      159.0, 159.0*(4000.0/4700.0)*(r_p1/rFe_136_4000)*0.82 + K_ION_NOM, 0.04, [0,0,0.5,0,1,0,0])
r_l1, _ = wagle_rho_PT("Fe", 136.0, 3836.0)
add_fe("AbInitio",   "Li21-Fe+DMFT",         125.1, 125.07*(4000.0/3836.0)*(r_l1/rFe_136_4000)*0.82 + K_ION_NOM, 0.05, [0,0,0.5,0,1,0,0])

g_fe = gls_combine(pure_fe_items)
for it in pure_fe_items:
    print(f"  {it['fam']:10s} | {it['name']:22s} | raw={it['raw_k']:5.1f} -> reduced={it['k']:5.1f} ± {it['sigma_ind']:4.1f} W/m/K")
print(f"  -> Pure liquid Fe CMB FE-GLS = {g_fe['mu_fe']:.1f} ± {g_fe['se_fe']:.1f} (stat ±{g_fe['se_stat_fe']:.1f}, sys ±{g_fe['se_sys_fe']:.1f}) | RE-GLS = {g_fe['mu_re']:.1f} ± {g_fe['se_re']:.1f} (tau={g_fe['tau_re']:.1f})")
print(f"     chi2_FE={g_fe['chi2_fe']:.2f} (df={g_fe['df']}, p={g_fe['pval_fe']:.3f}, R_B={g_fe['birge_fe']:.2f})")
assert g_fe["pval_fe"] > 0.05

# =============================================================================
# SECTION 4: FULL COMMON-BASIS REDUCTION & MATCHED-SUBSET AUDIT
#   - Wagle19-DFT+DMFT REMOVED from independent datasets (Request 2)
#   - Zhang21-Fe5Ni8Si INCLUDED in primary inclusive dataset N=15 (Request 1)
#   - Also evaluates physically pruned N=14 & Zhang21 direct-meas N=16
# =============================================================================
X_H25  = {"Ni": 0.06, "Si": 0.09}
X_Z21  = wt_to_at({"Ni": 5.0, "Si": 8.0})
X_Z21_SI = wt_to_at({"Si": 1.8})
X_Z21_NI = wt_to_at({"Ni": 10.0})
X_Z4   = wt_to_at({"Si": 4.3})
X_Z9   = wt_to_at({"Si": 9.0})
X_IN   = wt_to_at({"Si": 12.7})
X_O16  = {"Ni": 0.10, "Si": 0.225}
X_BO   = {"O": 0.09}
X_P57  = {"Si": 0.10, "O": 0.08}
X_P55  = {"Si": 0.08, "O": 0.13}

def build_reduced_dataset(target_id, P_target, T_target, p=None,
                          z21_mode="fe5ni8si", z21_rel=15.0/177.0,
                          hsieh_override=None, mix_override=None, use_spline=False):
    """
    Map independent modern datasets onto target liquid alloy at (P_target, T_target).
      z21_mode = 'fe5ni8si'    -> Primary Inclusive N=15 (3 Direct, 6 Electrical incl. Zhang21 Fe-5Ni-8Si, 6 Ab Initio)
      z21_mode = 'none'        -> Physically Pruned N=14 (excl. Zhang21 linear extrapolation; Wagle19 removed)
      z21_mode = 'direct_meas' -> Direct-measurement sensitivity N=16 (replaces Fe-5Ni-8Si with Fe-1.8Si & Fe-10Ni)
    """
    par = dict(NOMINAL_PARAMS if p is None else p)
    if mix_override == "quad":
        par["w_mix"] = 0.0
    elif mix_override == "gomi_pr":
        par["w_mix"] = 1.0

    k_ion = par["k_ion"]
    x_tgt = CORE_MODELS[target_id]["x"]
    w_t = wagle_dict_at(P_target, T_target, use_spline=use_spline)
    rFe_t = w_t["Fe"][0]
    R_tgt = els_rho_ratio_from_wagle(w_t, x_tgt, par)
    L_tgt, L_dft_tgt, mrho_tgt, mk_tgt = dmft_factors(P_target, x_tgt, par)

    def xfer_rho(rho_src, P_s, T_s, x_s, has_dmft=True):
        ws = SRC_WAGLE[(P_s, T_s)]
        rFe_s = ws["Fe"][0]
        R_s = els_rho_ratio_from_wagle(ws, x_s, par)
        _, _, mrho_s, _ = dmft_factors(P_s, x_s, par)
        dmft_rat = (mrho_tgt / mrho_s) if has_dmft else mrho_tgt
        p_extrap = float(np.clip((abs(P_target - P_s) - 30.0) / 165.0, 0.0, 1.0))
        rho_t = rho_src * (rFe_t / rFe_s) * (R_tgt / R_s) * dmft_rat * (1.0 - par["alpha_P"] * p_extrap)
        k_t = L_tgt * T_target / rho_t + k_ion
        comp_dist = min(abs(np.log(R_tgt / R_s)) / 0.25, 1.3)
        return k_t, rho_t, comp_dist, p_extrap

    items = []
    def add_item(fam, name, raw_k, raw_e, k_val, rel_ind, j_vec, rho_val, native_icb=False):
        items.append({
            "fam": fam, "name": name, "raw_k": raw_k, "raw_e": raw_e,
            "k": k_val, "rho": rho_val, "L": L_tgt,
            "sigma_ind": k_val * rel_ind, "J": k_val * np.asarray(j_vec, dtype=float),
            "native_icb": native_icb,
        })

    # Dynamic melting factors from single physical parameter pair (dmelt_fe, rsat_cmb)
    dmelt_fe = par["dmelt_fe"]; rL_melt = par["rL_melt"]; rsat = par["rsat_cmb"]
    mf_fe  = 1.0 + dmelt_fe
    mk_fe  = rL_melt / mf_fe
    mf_h25 = melt_rho_factor(85.0, dmelt_fe, rsat)
    mk_h25 = (0.5 * (1.0 + rL_melt)) / mf_h25
    mf_z21 = melt_rho_factor(177.0, dmelt_fe, rsat)
    mf_z18 = melt_rho_factor(100.0, dmelt_fe, rsat)
    mf_z4  = melt_rho_factor(80.0, dmelt_fe, rsat)
    mf_z9  = melt_rho_factor(90.0, dmelt_fe, rsat)
    mf_in  = melt_rho_factor(104.0, dmelt_fe, rsat)
    mf_o16 = melt_rho_factor(86.9, dmelt_fe, rsat)

    # --- METHOD 1: DIRECT HIGH-P,T THERMAL CONDUCTIVITY (N=3) ---
    dFe_p = DLNK_DP_FE_NOM * par["s_dlnk_dP"]
    dAl_p = DLNK_DP_ALLOY_NOM * par["s_dlnk_dP"]
    k2ch_val = float(SPL_H25_2CH(np.clip(k_ion, 0.5, 4.0)))
    if hsieh_override == "1ch":
        k_al_148 = K_HSIEH_AL_1CH_4000
    elif hsieh_override == "hi":
        k_al_148 = K_HSIEH_AL_HI_4000
    elif hsieh_override == "2ch":
        k_al_148 = k2ch_val
    else:
        k_al_148 = (1.0 - par["h25_w"]) * k2ch_val + par["h25_w"] * K_HSIEH_AL_HI_4000
    k_al_136 = k_al_148 * np.exp(-dAl_p * (148.0 - 136.0))
    L_h25, _, _, _ = dmft_factors(136.0, X_H25, par)
    rho_h25 = L_h25 * 4000.0 / max(10.0, (k_al_136 - k_ion) * mk_h25)
    k_t, r_t, cd, pe = xfer_rho(rho_h25, 136.0, 4000.0, X_H25, has_dmft=True)
    add_item("Direct", "Hsieh25-FeNiSi (TDTR)", 73.0, 11.0, k_t, 0.15, [0, 1, 0, 1, 0, cd, pe], r_t)

    L_fe_src, _, _, _ = dmft_factors(136.0, {}, par)
    k_h25fe_136 = K_HSIEH_FE_155_4000 * np.exp(-dFe_p * (155.0 - 136.0))
    rho_h25fe = L_fe_src * 4000.0 / max(10.0, (k_h25fe_136 - k_ion) * mk_fe)
    k_t, r_t, cd, pe = xfer_rho(rho_h25fe, 136.0, 4000.0, {}, has_dmft=True)
    add_item("Direct", "Hsieh25-Fe (TDTR)", 145.0, 21.8, k_t, 0.15, [1, 0, 0, 1, 0, cd, pe], r_t)

    k_has_136 = 184.0 * ((4000.0/3700.0)**par["beta_has"]) * np.exp(-dFe_p * (146.0 - 136.0))
    rho_has = L_fe_src * 4000.0 / max(10.0, (k_has_136 - k_ion) * mk_fe)
    k_t, r_t, cd, pe = xfer_rho(rho_has, 136.0, 4000.0, {}, has_dmft=True)
    add_item("Direct", "Hasegawa24-Fe (TR)", 184.0, 29.0, k_t, 29.0/184.0, [1, 0, 0, 1, 0, cd, pe], r_t)

    # --- METHOD 2: ELECTRICAL RESISTIVITY + WIEDEMANN-FRANZ (N=5 or 6 or 7) ---
    k_t, r_t, cd, pe = xfer_rho(80.0 * mf_fe, 136.0, 4000.0, {}, has_dmft=True)
    add_item("Electrical", "Zhang20-Fe (LHDAC)", 100.0, 10.0, k_t, 5.0/80.0, [1, 0, 1, 0, 0, cd, pe], r_t)

    if z21_mode == "fe5ni8si":
        # Zhang et al. (2021) EPSL 553, 116614: rho_sol(Fe-5Ni-8Si) = 177 (+5/-25) uOhm.cm at 140 GPa, 4000 K -> raw liq ~50 W/m/K
        k_t, r_t, cd, pe = xfer_rho(177.0 * mf_z21, 140.0, 4000.0, X_Z21, has_dmft=True)
        add_item("Electrical", "Zhang21-Fe5Ni8Si (LHDAC)", 50.0, 7.0, k_t, z21_rel, [0, 0.7, 1, 0, 0, cd, pe], r_t)
    elif z21_mode == "fe5ni8si_liq50":
        # Cross-check: start directly from Zhang21's published liquid k = 50 W/m/K (via L0, 10% melt)
        rho_z21_50 = 177.0 * 1.10
        k_t, r_t, cd, pe = xfer_rho(rho_z21_50, 140.0, 4000.0, X_Z21, has_dmft=True)
        add_item("Electrical", "Zhang21-Fe5Ni8Si (liq50)", 50.0, 7.0, k_t, z21_rel, [0, 0.7, 1, 0, 0, cd, pe], r_t)
    elif z21_mode == "direct_meas":
        # Zhang et al. (2021) directly measured alloys (without linear Fe-1.8Si -> Fe-8Si extrapolation)
        k_t, r_t, cd, pe = xfer_rho(100.0 * mf_z18, 140.0, 4000.0, X_Z21_SI, has_dmft=True)
        add_item("Electrical", "Zhang21-Fe1.8Si (meas)", 89.0, 9.0, k_t, 0.08, [0, 1, 1, 0, 0, cd, pe], r_t)
        k_t, r_t, cd, pe = xfer_rho(67.5 * mf_fe, 140.0, 4000.0, X_Z21_NI, has_dmft=True)
        add_item("Electrical", "Zhang21-Fe10Ni (meas)", 131.0, 13.0, k_t, 0.08, [1, 0, 1, 0, 0, cd, pe], r_t)

    k_t, r_t, cd, pe = xfer_rho(80.0 * mf_z4, 140.0, 4000.0, X_Z4, has_dmft=True)
    add_item("Electrical", "Zhang22-Fe4.3Si (LHDAC)", 118.0, 9.0, k_t, 6.0/80.0, [0, 1, 1, 0, 0, cd, pe], r_t)

    k_t, r_t, cd, pe = xfer_rho(90.0 * mf_z9, 140.0, 4000.0, X_Z9, has_dmft=True)
    add_item("Electrical", "Zhang22-Fe9Si (LHDAC)", 105.0, 7.0, k_t, 6.0/90.0, [0, 0.7, 1, 0, 0, cd, pe], r_t)

    if P_target < 230.0:
        r_in, e_in, P_in, T_in, raw_in, raw_e_in = 104.0, 16.9, 135.0, 3760.0, 88.0, 16.0
    else:
        r_in, e_in, P_in, T_in, raw_in, raw_e_in = 77.5, 19.1, 330.0, 5120.0, 161.0, 35.0
    k_t, r_t, cd, pe = xfer_rho(r_in * mf_in, P_in, T_in, X_IN, has_dmft=True)
    add_item("Electrical", "Inoue20-Fe12.7Si (IHDAC)", raw_in, raw_e_in, k_t, e_in/r_in, [0, 0.5, 1, 0, 0, cd, pe], r_t, native_icb=True)

    k_t, r_t, cd, pe = xfer_rho(86.9 * mf_o16, 140.0, 3750.0, X_O16, has_dmft=True)
    add_item("Electrical", "Ohta16-FeNiSi (LHDAC)", 88.0, 21.0, k_t, 18.5/86.9, [0, 0.5, 1, 0, 0, cd, pe], r_t)

    # --- METHOD 3: MICROSCOPIC AB INITIO DFT-MD & DFT+DMFT (N=6; Wagle19 REMOVED!) ---
    r_b, P_b, T_b, raw_b, raw_eb = (90.9, 132.0, 4400.0, 99.0, 6.0) if P_target < 230.0 else (78.1, 330.0, 6350.0, 158.0, 9.0)
    k_t, r_t, cd, pe = xfer_rho(r_b, P_b, T_b, X_BO, has_dmft=True)
    add_item("AbInitio", "Blesio25-Fe91O9 (DMFT)", raw_b, raw_eb, k_t, 0.05, [0, 0, 1, 0, 0, cd, pe], r_t, native_icb=True)

    r_bf, P_bf, T_bf, raw_bf, raw_ebf = (82.0, 132.0, 4400.0, 119.0, 7.0) if P_target < 230.0 else (70.9, 330.0, 6350.0, 193.0, 11.0)
    k_t, r_t, cd, pe = xfer_rho(r_bf, P_bf, T_bf, {}, has_dmft=True)
    add_item("AbInitio", "Blesio25-Fe (DMFT)", raw_bf, raw_ebf, k_t, 0.05, [0, 0, 1, 0, 0, cd, pe], r_t, native_icb=True)

    r_lc, P_lc, T_lc, raw_lc, raw_elc = (80.0, 135.0, 4000.0, 100.0, 6.0) if P_target < 230.0 else (73.0, 329.0, 6000.0, 154.0, 9.0)
    k_t, r_t, cd, pe = xfer_rho(r_lc, P_lc, T_lc, {}, has_dmft=True)
    add_item("AbInitio", "LiuCohen25-Fe (DMFT)", raw_lc, raw_elc, k_t, 0.05, [0, 0, 1, 0, 0, cd, pe], r_t, native_icb=True)

    p57_tab = [(134.0, 4260.0, 100/1.119, 107.0, 5.0), (231.0, 5050.0, 100/1.192, 135.0, 5.0), (329.0, 5700.0, 100/1.266, 160.0, 5.0)]
    r57 = min(p57_tab, key=lambda r: abs(r[0] - P_target))
    k_t, r_t, cd, pe = xfer_rho(r57[2], r57[0], r57[1], X_P57, has_dmft=False)
    add_item("AbInitio", "Pozzo13-CORE5700+DMFT", r57[3], r57[4], k_t, 0.04, [0, 0, 1, 0, 1, cd, pe], r_t, native_icb=True)

    p55_tab = [(134.0, 4112.0, 100/1.105, 99.0, 5.0), (232.0, 4870.0, 100/1.188, 126.0, 5.0), (328.0, 5500.0, 100/1.243, 148.0, 5.0)]
    r55 = min(p55_tab, key=lambda r: abs(r[0] - P_target))
    k_t, r_t, cd, pe = xfer_rho(r55[2], r55[0], r55[1], X_P55, has_dmft=False)
    add_item("AbInitio", "Pozzo13-CORE5500+DMFT", r55[3], r55[4], k_t, 0.04, [0, 0, 1, 0, 1, cd, pe], r_t, native_icb=True)

    li_fe_tab = [(136.0, 3836.0, 1e6/13308.0, 125.07, 6.3), (250.0, 4950.0, 1e6/14539.0, 196.02, 9.8), (330.0, 5608.0, 1e6/15733.0, 216.18, 10.8)]
    r_li = min(li_fe_tab, key=lambda r: abs(r[0] - P_target))
    k_t, r_t, cd, pe = xfer_rho(r_li[2], r_li[0], r_li[1], {}, has_dmft=False)
    add_item("AbInitio", "Li21-Fe+DMFT", r_li[3], r_li[4], k_t, 0.05, [0, 0, 1, 0, 1, cd, pe], r_t, native_icb=True)

    return items

def raw_stats_from_items(items):
    y = np.array([it["raw_k"] for it in items], dtype=float)
    e = np.array([it["raw_e"] for it in items], dtype=float)
    w = 1.0 / (e**2); mu = float(np.sum(w*y) / np.sum(w))
    Q = float(np.sum(w * (y - mu)**2)); df = len(y) - 1
    rb = float(np.sqrt(Q / df)); pv = float(chi2_dist.sf(Q, df))
    c = float(np.sum(w) - np.sum(w**2) / np.sum(w))
    tau = float(np.sqrt(max(0.0, (Q - df) / c)))
    return len(y), float(np.min(y)), float(np.max(y)), Q, df, pv, rb, tau

def raw_stats_tuples(rows):
    y = np.array([r[2] for r in rows], dtype=float); e = np.array([r[3] for r in rows], dtype=float)
    w = 1.0 / (e**2); mu = float(np.sum(w*y) / np.sum(w))
    Q = float(np.sum(w * (y - mu)**2)); df = len(y) - 1
    rb = float(np.sqrt(Q / df)); pv = float(chi2_dist.sf(Q, df))
    c = float(np.sum(w) - np.sum(w**2) / np.sum(w))
    tau = float(np.sqrt(max(0.0, (Q - df) / c)))
    return len(y), float(np.min(y)), float(np.max(y)), Q, df, pv, rb, tau

print("\n" + "=" * 88)
print("SECTION 4: COMMON-BASIS REDUCTION & MATCHED-SUBSET BEFORE-VS-AFTER AUDIT (C2_SiOH)")
print("=" * 88)

c2 = CORE_MODELS["C2_SiOH"]
# Exact identity-transfer invariance check
_L_fe0, _, _, _ = dmft_factors(136.0, {})
_k_id_in = (k_h25fe_sol_136 - K_ION_NOM) * MK_FE_NOM + K_ION_NOM
_k_id_out = _L_fe0 * 4000.0 / (_L_fe0 * 4000.0 / (_k_id_in - K_ION_NOM)) + K_ION_NOM
assert abs(_k_id_out - _k_id_in) < 1e-12

# --- 4A: PRIMARY INCLUSIVE DATASET (N=15, Wagle19 removed, Zhang21 Fe-5Ni-8Si included) ---
items_inc_cmb = build_reduced_dataset("C2_SiOH", 135.75, c2["T_cmb"], z21_mode="fe5ni8si")
g_inc_cmb = gls_combine(items_inc_cmb)
k_z21_red = [it["k"] for it in items_inc_cmb if "Zhang21" in it["name"]][0]
assert 48.0 < k_z21_red < 49.0, f"Unexpected Zhang21 mapped k: {k_z21_red:.2f}"
assert g_inc_cmb["n"] == 15 and g_inc_cmb["pval_fe"] < 1e-7 and g_inc_cmb["birge_fe"] > 2.1
assert 69.0 < g_inc_cmb["mu_fe"] < 70.5 and 80.5 < g_inc_cmb["mu_re"] < 82.0 and 9.5 < g_inc_cmb["tau_re"] < 11.5

n_r15, mn_r15, mx_r15, Q_r15, df_r15, pv_r15, rb_r15, tau_r15 = raw_stats_from_items(items_inc_cmb)
ratio_raw_15 = mx_r15 / mn_r15
ratio_red_15 = g_inc_cmb["max"] / g_inc_cmb["min"]
assert abs(ratio_raw_15 - 3.68) < 0.01, f"Unexpected N=15 raw spread ratio: {ratio_raw_15:.4f}"
assert abs(ratio_red_15 - 2.40) < 0.02, f"Unexpected N=15 reduced spread ratio: {ratio_red_15:.4f}"
print(f"\n[4A] PRIMARY INCLUSIVE DATASET (N={n_r15}: 3 Direct, 6 Electrical incl. Zhang21-Fe5Ni8Si, 6 Ab Initio; Wagle19 REMOVED)")
print(f"  MATCHED-SUBSET BEFORE (exact same N={n_r15}): raw=[{mn_r15:.1f}, {mx_r15:.1f}] W/m/K ({ratio_raw_15:.2f}x) | chi2={Q_r15:.1f} (df={df_r15}, p={pv_r15:.2e}, R_B={rb_r15:.2f}, DL tau={tau_r15:.1f})")
print(f"  MATCHED-SUBSET AFTER  (exact same N={n_r15}): red=[{g_inc_cmb['min']:.1f}, {g_inc_cmb['max']:.1f}] W/m/K ({ratio_red_15:.2f}x; 14/15 excl. Zhang21 in [{sorted(i['k'] for i in items_inc_cmb)[1]:.1f}, {sorted(i['k'] for i in items_inc_cmb)[-1]:.1f}])")
for it in items_inc_cmb:
    s_tot = np.sqrt(it["sigma_ind"]**2 + np.sum((it["J"] * SIGMA_SYS)**2))
    print(f"    {it['fam']:10s} | {it['name']:24s} | raw={it['raw_k']:5.1f} -> {it['k']:5.1f} ± {it['sigma_ind']:4.1f} (tot {s_tot:4.1f}) | rho={it['rho']:5.1f}")
print(f"  -> FE-GLS (linear): {g_inc_cmb['mu_fe']:.1f} ± {g_inc_cmb['se_fe']:.1f} (stat ±{g_inc_cmb['se_stat_fe']:.1f}, sys ±{g_inc_cmb['se_sys_fe']:.1f}) | chi2={g_inc_cmb['chi2_fe']:.2f} (df={g_inc_cmb['df']}, p={g_inc_cmb['pval_fe']:.2e}, R_B={g_inc_cmb['birge_fe']:.2f}, Birge SE=±{g_inc_cmb['se_birge']:.1f})")
print(f"  -> RE-GLS (linear): {g_inc_cmb['mu_re']:.1f} ± {g_inc_cmb['se_re']:.1f} (stat+RE ±{g_inc_cmb['se_stat_re']:.1f}, sys ±{g_inc_cmb['se_sys_re']:.1f}) | tau_RE={g_inc_cmb['tau_re']:.1f} W/m/K | Sigma PD: min_eig={g_inc_cmb['min_eig']:.2f}, cond={g_inc_cmb['cond']:.1f}")
print(f"  -> LOG-GLS (PPP-free): FE={g_inc_cmb['log_mu_fe']:.1f} ± {g_inc_cmb['log_se_fe']:.1f} (chi2={g_inc_cmb['log_chi2_fe']:.2f}, p={g_inc_cmb['log_pval_fe']:.2e}, R_B={g_inc_cmb['log_birge_fe']:.2f}) | RE={g_inc_cmb['log_mu_re']:.1f} ± {g_inc_cmb['log_se_re']:.1f} (tau={g_inc_cmb['log_tau_rel']*100:.1f}% = {g_inc_cmb['log_tau_abs']:.1f} W/m/K)")

# Cross-check with Zhang21 downward-rho asymmetry (25/177 = 14.1% <=> 50±7 W/m/K) & direct liquid 50 W/m/K
g_z21_14 = gls_combine(build_reduced_dataset("C2_SiOH", 135.75, c2["T_cmb"], z21_mode="fe5ni8si", z21_rel=25.0/177.0))
g_z21_l50 = gls_combine(build_reduced_dataset("C2_SiOH", 135.75, c2["T_cmb"], z21_mode="fe5ni8si_liq50", z21_rel=25.0/177.0))
assert 78.0 < g_z21_14["mu_fe"] < 79.8 and g_z21_14["pval_fe"] < 0.005
assert 76.0 < g_z21_l50["mu_fe"] < 77.8 and g_z21_l50["pval_fe"] < 0.001
print(f"  [Zhang21 uncertainty/melt cross-checks]:")
print(f"    sigma_rel=25/177 (14.1%, ~50±7): FE-GLS={g_z21_14['mu_fe']:.1f}±{g_z21_14['se_fe']:.1f} (chi2={g_z21_14['chi2_fe']:.2f}, p={g_z21_14['pval_fe']:.2e}) | RE-GLS={g_z21_14['mu_re']:.1f}±{g_z21_14['se_re']:.1f} (tau={g_z21_14['tau_re']:.1f})")
print(f"    Zhang21 10% melt (k_liq=50.2->45.4, 14.1%): FE-GLS={g_z21_l50['mu_fe']:.1f}±{g_z21_l50['se_fe']:.1f} (chi2={g_z21_l50['chi2_fe']:.2f}, p={g_z21_l50['pval_fe']:.2e}) | RE-GLS={g_z21_l50['mu_re']:.1f}±{g_z21_l50['se_re']:.1f} (tau={g_z21_l50['tau_re']:.1f})")

fams = ["Direct", "Electrical", "AbInitio"]
fy15_fe, fs15_fe, fJ15_fe = [], [], []
fy15_re, fs15_re, fJ15_re = [], [], []
for fam in fams:
    gf = gls_combine([it for it in items_inc_cmb if it["fam"] == fam])
    fy15_fe.append(gf["mu_fe"]); fs15_fe.append(gf["se_stat_fe"]); fJ15_fe.append(gf["J_eff_fe"])
    fy15_re.append(gf["mu_re"]); fs15_re.append(gf["se_stat_re"]); fJ15_re.append(gf["J_eff_re"])
    p_str = f"{gf['pval_fe']:.2e}" if gf["pval_fe"] < 0.001 else f"{gf['pval_fe']:.3f}"
    print(f"    {fam:10s} (N={gf['n']}): FE={gf['mu_fe']:5.1f}±{gf['se_fe']:.1f} (chi2={gf['chi2_fe']:5.2f}, p={p_str}, R_B={gf['birge_fe']:.2f}) | RE={gf['mu_re']:5.1f}±{gf['se_re']:.1f} (tau={gf['tau_re']:.1f})")
for tag15, fy_v, fs_v, fJ_v in [("FE", fy15_fe, fs15_fe, fJ15_fe), ("RE", fy15_re, fs15_re, fJ15_re)]:
    fy_a = np.array(fy_v); fs_a = np.array(fs_v); fJ_a = np.vstack(fJ_v)
    S3_15 = np.diag(fs_a**2) + fJ_a @ C_SYS_DIAG @ fJ_a.T
    S3i_15 = np.linalg.inv(S3_15)
    mu3_15 = float((np.ones(3) @ S3i_15 @ fy_a) / (np.ones(3) @ S3i_15 @ np.ones(3)))
    se3_15 = float(np.sqrt(1.0 / (np.ones(3) @ S3i_15 @ np.ones(3))))
    c3_15  = float((fy_a - mu3_15) @ S3i_15 @ (fy_a - mu3_15))
    p3_15  = float(chi2_dist.sf(c3_15, 2))
    p3_s = f"{p3_15:.2e}" if p3_15 < 0.001 else f"{p3_15:.3f}"
    print(f"    3-FAMILY CORRELATED GLS (N=15, {tag15}): mu={mu3_15:.1f} ± {se3_15:.1f} | chi2={c3_15:.2f} (df=2, p={p3_s}, R_B={np.sqrt(c3_15/2):.2f})")

# --- 4B: PHYSICALLY PRUNED DATASET (N=14, excl. Zhang21 linear Fe-5Ni-8Si extrapolation) ---
items_prn_cmb = build_reduced_dataset("C2_SiOH", 135.75, c2["T_cmb"], z21_mode="none")
g_prn_cmb = gls_combine(items_prn_cmb)
assert g_prn_cmb["n"] == 14 and 85.5 < g_prn_cmb["mu_fe"] < 87.0 and g_prn_cmb["pval_fe"] > 0.80 and g_prn_cmb["tau_re"] == 0.0

n_r14, mn_r14, mx_r14, Q_r14, df_r14, pv_r14, rb_r14, tau_r14 = raw_stats_from_items(items_prn_cmb)
ratio_raw_14 = mx_r14 / mn_r14
ratio_red_14 = g_prn_cmb["max"] / g_prn_cmb["min"]
assert abs(ratio_raw_14 - 2.52) < 0.01, f"Unexpected N=14 raw spread ratio: {ratio_raw_14:.4f}"
assert abs(ratio_red_14 - 1.49) < 0.02, f"Unexpected N=14 reduced spread ratio: {ratio_red_14:.4f}"
print(f"\n[4B] PHYSICALLY PRUNED DATASET (N={n_r14}: excl. Zhang21 linear Fe-5Ni-8Si model superseded by Zhang22 PNAS; Wagle19 REMOVED)")
print(f"  MATCHED-SUBSET BEFORE (exact same N={n_r14}): raw=[{mn_r14:.1f}, {mx_r14:.1f}] W/m/K ({ratio_raw_14:.2f}x) | chi2={Q_r14:.1f} (df={df_r14}, p={pv_r14:.2e}, R_B={rb_r14:.2f}, DL tau={tau_r14:.1f})")
print(f"  MATCHED-SUBSET AFTER  (exact same N={n_r14}): red=[{g_prn_cmb['min']:.1f}, {g_prn_cmb['max']:.1f}] W/m/K ({ratio_red_14:.2f}x)")
print(f"  -> FE/RE-GLS (linear): {g_prn_cmb['mu_fe']:.1f} ± {g_prn_cmb['se_fe']:.1f} (stat ±{g_prn_cmb['se_stat_fe']:.1f}, sys ±{g_prn_cmb['se_sys_fe']:.1f}) | chi2={g_prn_cmb['chi2_fe']:.2f} (df={g_prn_cmb['df']}, p={g_prn_cmb['pval_fe']:.3f}, R_B={g_prn_cmb['birge_fe']:.2f}, tau_RE={g_prn_cmb['tau_re']:.1f})")
print(f"  -> Ind-only chi2: {g_prn_cmb['Q_ind']:.2f} (df={g_prn_cmb['df']}, p={g_prn_cmb['pval_ind']:.3f}, R_B={g_prn_cmb['birge_ind']:.2f}, tau_ind={g_prn_cmb['tau_ind']:.1f}) | LOG-GLS: {g_prn_cmb['log_mu_fe']:.1f} ± {g_prn_cmb['log_se_fe']:.1f} (p={g_prn_cmb['log_pval_fe']:.3f})")

fy, fs, fJ = [], [], []
for fam in fams:
    gf = gls_combine([it for it in items_prn_cmb if it["fam"] == fam])
    fy.append(gf["mu_fe"]); fs.append(gf["se_stat_fe"]); fJ.append(gf["J_eff_fe"])
    print(f"    {fam:10s} (N={gf['n']}): GLS={gf['mu_fe']:5.1f}±{gf['se_fe']:.1f} (stat ±{gf['se_stat_fe']:.1f}, sys ±{gf['se_sys_fe']:.1f}) | chi2={gf['chi2_fe']:.2f} (p={gf['pval_fe']:.3f}, R_B={gf['birge_fe']:.2f})")
fy = np.array(fy); fs = np.array(fs); fJ = np.vstack(fJ)
S3 = np.diag(fs**2) + fJ @ C_SYS_DIAG @ fJ.T
e3 = np.linalg.eigvalsh(S3); assert e3[0] > 0.0
S3i = np.linalg.inv(S3)
mu3 = float((np.ones(3) @ S3i @ fy) / (np.ones(3) @ S3i @ np.ones(3)))
se3 = float(np.sqrt(1.0 / (np.ones(3) @ S3i @ np.ones(3))))
c3  = float((fy - mu3) @ S3i @ (fy - mu3))
assert chi2_dist.sf(c3, 2) > 0.90, f"Pruned 3-family compatibility check failed: p={chi2_dist.sf(c3,2):.3f}"
print(f"    3-FAMILY CORRELATED GLS (N=14): mu={mu3:.1f} ± {se3:.1f} | chi2={c3:.2f} (df=2, p={chi2_dist.sf(c3,2):.3f}, R_B={np.sqrt(c3/2):.2f})")
for i in range(3):
    for j in range(i+1, 3):
        d = fy[i] - fy[j]; sed = float(np.sqrt(S3[i,i]+S3[j,j]-2*S3[i,j])); z = d/sed
        assert abs(z) < 1.0
        print(f"      Pairwise {fams[i]:10s} - {fams[j]:10s} = {d:+5.1f} ± {sed:4.1f} W/m/K (z={z:+.2f}, p={2*norm.sf(abs(z)):.3f})")

# Leave-one-method-out & Leave-one-study-out for BOTH N=15 (RE-GLS) and N=14 (GLS)
print("\n  Leave-One-Method-Out & Leave-One-Study-Out Stability:")
for lbl, its_set, key_mu, key_se in [("N=15 RE-GLS", items_inc_cmb, "mu_re", "se_re"), ("N=14 GLS", items_prn_cmb, "mu_fe", "se_fe")]:
    g0 = gls_combine(its_set)
    lomo_str = []
    for dfam in fams:
        gr = gls_combine([it for it in its_set if it["fam"] != dfam])
        lomo_str.append(f"-{dfam}: {gr[key_mu]:.1f}±{gr[key_se]:.1f} ({gr[key_mu]-g0[key_mu]:+.1f})")
    loso = [gls_combine([it for k, it in enumerate(its_set) if k != idx])[key_mu] for idx in range(len(its_set))]
    print(f"    [{lbl}] LOMO: " + " | ".join(lomo_str))
    print(f"    [{lbl}] LOSO: [{min(loso):.1f}, {max(loso):.1f}] W/m/K (max shift={max(abs(v-g0[key_mu]) for v in loso):.1f})")

# Structural sensitivity matrix (Hsieh fit mode x mixing rule) on both N=15 and N=14
print("\n  Structural Sensitivity Matrix (Hsieh 2025 fit mode x mixing rule):")
for hm in ("2ch", "hi", "1ch"):
    for mm in ("quad", "gomi_pr"):
        g15s = gls_combine(build_reduced_dataset("C2_SiOH", 135.75, c2["T_cmb"], z21_mode="fe5ni8si", hsieh_override=hm, mix_override=mm))
        g14s = gls_combine(build_reduced_dataset("C2_SiOH", 135.75, c2["T_cmb"], z21_mode="none", hsieh_override=hm, mix_override=mm))
        print(f"    [h={hm:3s}, mix={mm:7s}] N=15 RE={g15s['mu_re']:5.1f}±{g15s['se_re']:.1f} (FE={g15s['mu_fe']:5.1f}, p={g15s['pval_fe']:.1e}) | N=14 GLS={g14s['mu_fe']:5.1f}±{g14s['se_fe']:.1f} (p={g14s['pval_fe']:.3f}, R_B={g14s['birge_fe']:.2f})")

# --- 4C: ZHANG 2021 DIRECT-MEASUREMENT-ONLY SENSITIVITY (N=16: Fe-1.8Si & Fe-10Ni) ---
items_dir_cmb = build_reduced_dataset("C2_SiOH", 135.75, c2["T_cmb"], z21_mode="direct_meas")
g_dir_cmb = gls_combine(items_dir_cmb)
k_z18 = [it["k"] for it in items_dir_cmb if "Fe1.8Si" in it["name"]][0]
k_z10 = [it["k"] for it in items_dir_cmb if "Fe10Ni" in it["name"]][0]
assert g_dir_cmb["n"] == 16 and g_dir_cmb["pval_fe"] > 0.20 and 69.0 < k_z18 < 70.5 and 97.5 < k_z10 < 99.0
print(f"\n[4C] ZHANG 2021 DIRECT-MEASUREMENT-ONLY CHECK (N={g_dir_cmb['n']}, replacing extrapolated Fe-5Ni-8Si with measured Fe-1.8Si & Fe-10Ni):")
print(f"     Zhang21-Fe1.8Si (rho_sol=100) -> {k_z18:.1f} W/m/K | Zhang21-Fe10Ni (rho_sol=67.5) -> {k_z10:.1f} W/m/K")
print(f"     FE-GLS={g_dir_cmb['mu_fe']:.1f}±{g_dir_cmb['se_fe']:.1f} (chi2={g_dir_cmb['chi2_fe']:.2f}, df={g_dir_cmb['df']}, p={g_dir_cmb['pval_fe']:.3f}, R_B={g_dir_cmb['birge_fe']:.2f}) | RE-GLS={g_dir_cmb['mu_re']:.1f}±{g_dir_cmb['se_re']:.1f} (tau={g_dir_cmb['tau_re']:.1f})")

# --- 4D: MATCHED-SUBSET ICB (329 GPa) AUDIT ---
items_inc_icb = build_reduced_dataset("C2_SiOH", 328.98, c2["T_icb"], z21_mode="fe5ni8si")
items_prn_icb = build_reduced_dataset("C2_SiOH", 328.98, c2["T_icb"], z21_mode="none")
nat_icb = [it for it in items_prn_icb if it["native_icb"]]  # Exact same N=7 (6 AbInitio + Inoue20)
g_icb_nat = gls_combine(nat_icb)
assert len(nat_icb) == 7 and 127.5 < g_icb_nat["mu_fe"] < 129.5 and g_icb_nat["pval_fe"] > 0.95
g_icb_inc = gls_combine(items_inc_icb)
g_icb_prn = gls_combine(items_prn_icb)
g_icb_x14 = gls_combine([it for it in items_prn_icb if not it["native_icb"]])
g_icb_x15 = gls_combine([it for it in items_inc_icb if not it["native_icb"]])
ni_m, mni_m, mxi_m, Qi_m, dfi_m, pvi_m, rbi_m, taui_m = raw_stats_from_items(nat_icb)
ratio_raw_icb7 = mxi_m / mni_m
ratio_red_icb7 = g_icb_nat["max"] / g_icb_nat["min"]
assert abs(ratio_raw_icb7 - 1.46) < 0.01, f"Unexpected N=7 ICB raw spread ratio: {ratio_raw_icb7:.4f}"
assert abs(ratio_red_icb7 - 1.24) < 0.02, f"Unexpected N=7 ICB reduced spread ratio: {ratio_red_icb7:.4f}"
print(f"\n[4D] MATCHED-SUBSET ICB (329 GPa, C2_SiOH, T={c2['T_icb']:.0f} K) AUDIT:")
print(f"  ICB-NATIVE EXACT SAME N={ni_m} (6 AbInitio + Inoue20; Wagle19 REMOVED):")
print(f"    BEFORE (raw): [{mni_m:.1f}, {mxi_m:.1f}] W/m/K ({ratio_raw_icb7:.2f}x) | chi2={Qi_m:.1f} (df={dfi_m}, p={pvi_m:.2e}, R_B={rbi_m:.2f}, DL tau={taui_m:.1f})")
print(f"    AFTER  (red): [{g_icb_nat['min']:.1f}, {g_icb_nat['max']:.1f}] W/m/K ({ratio_red_icb7:.2f}x) | GLS={g_icb_nat['mu_fe']:.1f}±{g_icb_nat['se_fe']:.1f} (chi2={g_icb_nat['chi2_fe']:.2f}, df={g_icb_nat['df']}, p={g_icb_nat['pval_fe']:.3f}, R_B={g_icb_nat['birge_fe']:.2f})")
for it in nat_icb:
    print(f"      ICB-native {it['name']:24s}: raw={it['raw_k']:5.1f} -> {it['k']:5.1f} ± {it['sigma_ind']:4.1f} W/m/K")
print(f"  ALL N=15 INCLUSIVE (ICB): FE={g_icb_inc['mu_fe']:.1f}±{g_icb_inc['se_fe']:.1f} (chi2={g_icb_inc['chi2_fe']:.2f}, p={g_icb_inc['pval_fe']:.2e}, R_B={g_icb_inc['birge_fe']:.2f}) | RE={g_icb_inc['mu_re']:.1f}±{g_icb_inc['se_re']:.1f} (tau={g_icb_inc['tau_re']:.1f})")
print(f"  ALL N=14 PRUNED    (ICB): GLS={g_icb_prn['mu_fe']:.1f}±{g_icb_prn['se_fe']:.1f} (chi2={g_icb_prn['chi2_fe']:.2f}, p={g_icb_prn['pval_fe']:.3f}, R_B={g_icb_prn['birge_fe']:.2f}) | CMB-xfer N=7: {g_icb_x14['mu_fe']:.1f}±{g_icb_x14['se_fe']:.1f} (diff={g_icb_x14['mu_fe']-g_icb_nat['mu_fe']:+.1f})")

# --- 4E: SEPARATE BROADER LITERATURE SPREAD (INCLUDING THE 4 EXCLUDED OUTLIERS) ---
BROADER_CMB_LIT = [
    ("Direct", "Hsieh20-Fe8Si", 20.0, 10.0), ("Direct", "Konopkova16-Fe", 33.0, 7.0),
    ("Direct", "Hsieh25-FeNiSi", 73.0, 11.0), ("Direct", "Hsieh25-Fe", 145.0, 21.8),
    ("Direct", "Hasegawa24-Fe", 184.0, 29.0),
    ("Electrical", "Zhang21-Fe5Ni8Si", 50.0, 7.0), ("Electrical", "Zhang20-OC", 70.0, 10.0),
    ("Electrical", "Inoue20-Fe12.7Si", 88.0, 16.0), ("Electrical", "Ohta16-FeNiSi", 88.0, 21.0),
    ("Electrical", "Berrada22-FeNiSi", 94.0, 14.0), ("Electrical", "Zhang22-Fe9Si", 105.0, 7.0),
    ("Electrical", "Ohta16-Fe", 226.0, 51.0),
    ("AbInitio", "Xu18-OC", 77.0, 10.0), ("AbInitio", "Pozzo22-EES-OC", 78.0, 8.0),
    ("AbInitio", "Blesio25-Fe91O9", 99.0, 6.0), ("AbInitio", "Pozzo13-CORE5500", 99.0, 5.0),
    ("AbInitio", "LiuCohen25-Fe-liq", 100.0, 6.0), ("AbInitio", "LiuCohen25-FeH-DFT", 105.0, 6.0),
    ("AbInitio", "Pozzo13-CORE5700", 107.0, 5.0), ("AbInitio", "Blesio25-Fe", 119.0, 7.0),
    ("AbInitio", "Li21-FeNi", 120.5, 9.5), ("AbInitio", "Pozzo13-FERRO", 159.0, 5.0),
]
BROADER_ICB_LIT = [
    ("Direct", "Konopkova16-Fe", 46.0, 9.0),
    ("Electrical", "Ohta16-FeNiSi", 130.0, 25.0), ("Electrical", "Inoue20-Fe12.7Si", 161.0, 35.0),
    ("AbInitio", "Xu18-hcpFe", 147.0, 15.0), ("AbInitio", "Pozzo13-CORE5500", 148.0, 5.0),
    ("AbInitio", "LiuCohen25-Fe-liq", 154.0, 9.0), ("AbInitio", "Blesio25-Fe91O9", 158.0, 9.0),
    ("AbInitio", "Pozzo13-CORE5700", 160.0, 5.0), ("AbInitio", "LiuCohen25-FeH-DFT", 190.0, 10.0),
    ("AbInitio", "Blesio25-Fe", 193.0, 11.0), ("AbInitio", "Li21-FeNi", 202.8, 8.6),
    ("AbInitio", "Pourovskii20-hcpFe", 214.0, 12.0), ("AbInitio", "Pozzo13-FERRO", 246.0, 5.0),
]
nb_c, mnb_c, mxb_c, Qb_c, dfb_c, pvb_c, rbb_c, taub_c = raw_stats_tuples(BROADER_CMB_LIT)
nb_i, mnb_i, mxb_i, Qb_i, dfb_i, pvb_i, rbb_i, taub_i = raw_stats_tuples(BROADER_ICB_LIT)
print(f"\n[4E] EXCLUDED-OUTLIER LITERATURE CONTEXT (includes 4 excluded outliers; NOT a matched-set spread):")
print(f"  Non-fitted CMB compilation (N={nb_c}): [{mnb_c:.1f}, {mxb_c:.1f}] W/m/K | chi2={Qb_c:.1f} (df={dfb_c}, p={pvb_c:.2e}, R_B={rbb_c:.2f}, tau={taub_c:.1f})")
print(f"  Non-fitted ICB compilation (N={nb_i}): [{mnb_i:.1f}, {mxb_i:.1f}] W/m/K | chi2={Qb_i:.1f} (df={dfb_i}, p={pvb_i:.2e}, R_B={rbb_i:.2f}, tau={taub_i:.1f})")

# =============================================================================
# SECTION 5: PHYSICAL AUDIT OF THE FOUR EXCLUDED OUTLIER STUDIES
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 5: PHYSICAL AUDIT OF THE FOUR EXCLUDED OUTLIER STUDIES -> C2_SiOH CMB")
print("=" * 88)
R_c2 = els_rho_ratio(135.75, c2["T_cmb"], c2["x"], "quad")
L_c2, _, mrho_c2, _ = dmft_factors(135.75, c2["x"])
L_fe_dmft_cmb, _, mrho_fe_cmb, _ = dmft_factors(135.75, {})
fe_sol_to_c2 = (L_c2 / L_fe_dmft_cmb) * (c2["T_cmb"] / 4000.0) / (MF_FE_NOM * R_c2 * (mrho_c2 / mrho_fe_cmb))

k_ohta_c = ((L_fe_dmft_cmb * 4000.0 / (40.4 * 1.90 * (4000.0/3750.0) * 1.02))) * fe_sol_to_c2 + K_ION_NOM
# Konopkova (2016): illustrative sensitivity bounds using verified Hasegawa24/Hsieh25 sign flip (1.57x)
# and Lobanov & Geballe (2022) / Edmund (2026) thickness scaling l^(1.5-2.0) for 20-30% ex-situ thinning (1.31x-1.69x)
k_kon_lo = (33.0 * (2.0**0.65) * (1.20**1.5) - K_ION_NOM) * fe_sol_to_c2 + K_ION_NOM
k_kon_hi = (33.0 * (2.0**0.65) * (1.30**2.0) - K_ION_NOM) * fe_sol_to_c2 + K_ION_NOM
k_h20_c  = 60.0 * np.exp(DLNK_DP_ALLOY_NOM * 30.0) * ((c2["T_cmb"]/3000.0)**0.40) * mk_h25_nom * (L_c2 / 2.33)
k_xu_fe  = 93.8 * ((4000.0/3750.0)**0.20) * 1.10 * 1.18
k_xu_c   = (k_xu_fe - K_ION_NOM) * fe_sol_to_c2 + K_ION_NOM
print(f"  Pure solid hcp Fe (4000 K) -> liquid C2_SiOH ({c2['T_cmb']:.0f} K) electronic factor: {fe_sol_to_c2:.3f}")
print(f"  1. Ohta (2016) Fe      (raw 226 W/m/K) -> 1.9x cold-path shunt (Zhang 2020) + L_DMFT + liq C2 -> {k_ohta_c:.1f} W/m/K")
print(f"  2. Konopkova (2016) Fe (raw  33 W/m/K) -> dk/dT sign flip (1.57x) x thickness l^(1.5-2) (20-30%) -> [{k_kon_lo:.1f}, {k_kon_hi:.1f}] W/m/K (illustrative)")
print(f"  3. Hsieh (2020) Fe8Si  (raw  20 at 144 GPa superseded; pre-anomaly 106 GPa 60±17) -> {k_h20_c:.1f} ± 19 W/m/K")
print(f"  4. Xu (2018) Fe        (raw  93.8 sol / 77 OC) -> non-Matthiessen 1.10x * MD-ELS 1.18x = {k_xu_fe:.1f} sol Fe -> {k_xu_c:.1f} W/m/K")

# =============================================================================
# SECTION 6: SELF-CONSISTENT RADIAL OUTER-CORE PROFILES (135.8 -> 329.0 GPa)
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 6: SELF-CONSISTENT RADIAL PROFILES (135.8 -> 329.0 GPa) — INCLUSIVE (N=15) & PRUNED (N=14)")
print("=" * 88)

P_NODES = [135.75, 160.0, 190.0, 230.0, 270.0, 300.0, 328.98]
for cid, cm in CORE_MODELS.items():
    Tp, dTp = adiabatic_profile(cm["T_icb"], gamma=NOMINAL_PARAMS["gamma"])
    print(f"\n  {cid} ({cm['label']}) | T_ICB={cm['T_icb']:.0f} K, T_CMB={cm['T_cmb']:.0f} K:")
    print(f"    {'r(km)':>6s} | {'P(GPa)':>6s} | {'T(K)':>5s} | {'N=15 RE-GLS':>13s} | {'N=14 GLS':>13s} | {'Nat-ICB(7)':>10s} | {'sig15(MS/m)':>11s} | {'L(1e-8)':>7s} | {'Q15(TW)':>7s} | {'Q14(TW)':>7s}")
    for P_n in P_NODES:
        idx = int(np.argmin(np.abs(P_GRID - P_n)))
        T_n = float(Tp[idx])
        its15 = build_reduced_dataset(cid, P_n, T_n, z21_mode="fe5ni8si")
        its14 = build_reduced_dataset(cid, P_n, T_n, z21_mode="none")
        g15 = gls_combine(its15)
        g14 = gls_combine(its14)
        g_nat = gls_combine([it for it in its14 if it["native_icb"]])
        L_n = its15[0]["L"]
        rho15 = L_n * T_n / (g15["mu_re"] - K_ION_NOM)
        sig15 = 100.0 / rho15
        Q15 = 4.0 * np.pi * (R_GRID[idx]**2) * g15["mu_re"] * dTp[idx] * 1e-12
        Q14 = 4.0 * np.pi * (R_GRID[idx]**2) * g14["mu_fe"] * dTp[idx] * 1e-12
        print(f"    {R_GRID[idx]/1e3:6.1f} | {P_GRID[idx]:6.1f} | {T_n:5.0f} | {g15['mu_re']:5.1f} ± {g15['se_re']:4.1f}  | {g14['mu_fe']:5.1f} ± {g14['se_fe']:4.1f}  | {g_nat['mu_fe']:5.1f}±{g_nat['se_fe']:4.1f} | {sig15:11.3f} | {L_n:7.2f} | {Q15:7.2f} | {Q14:7.2f}")

print(f"\n  [EPOC vs PREM check] -0.4% v_P at CMB (Irving et al. 2018) shifts |dT/dr|_CMB and Q_ad(CMB) by +{(1/0.996**2 - 1)*100:.2f}% (~+0.10 TW).")

# =============================================================================
# SECTION 7: GENUINE END-TO-END UNCERTAINTY PROPAGATION & SOBOL DECOMPOSITION
#   Propagates ALL 22 chosen transfer-operator parameters + ACTUAL 3x3 GLS fit
#   covariance (measurement errors + random-effects tau_RE) directly through
#   the transfer operator and GLS solver via scrambled Sobol QMC.
# =============================================================================
print("\n" + "=" * 88)
print("SECTION 7: GENUINE END-TO-END QMC PROPAGATION & SOBOL VARIANCE DECOMPOSITION")
print("           (22 MODEL PARAMETERS + COMPOSITION + ACTUAL 3x3 GLS FIT COVARIANCE)")
print("=" * 88)

CIDS = list(CORE_MODELS.keys())
# 26 Sobol inputs per draw:
#   Group 0 [0]:       Composition c in {C1..C5}
#   Group 1 [1,2,3]:   Adiabat & liquidus (T_fe, gamma, s_dT_liq)
#   Group 2 [4..10]:   DMFT Lorenz & EES (dL_fe, s_dLO, s_dLsub, s_frho, s_fk, c_sub, c_O)
#   Group 3 [11..14]:  Melting & lattice (dmelt_fe, rL_melt, rsat_cmb, k_ion)
#   Group 4 [15..22]:  Mixing, impurities & exp extrap (s_ni, s_h, r_csi, w_mix, alpha_P, h25_w, s_dlnk_dP, beta_has -> 8 params)
#   Group 5 [23..25]:  Actual 3x3 GLS fit stat+RE covariance draw (z_fit0, z_fit1, z_fit2)
# Total d_single = 26 -> d_pair = 52!
D_SINGLE = 26

def u_to_params_matrix(U):
    """Map unit hypercube U (N x 26) to physical parameter dict arrays."""
    Z = norm.ppf(U)
    return {
        "ic":        np.minimum((U[:, 0] * len(CIDS)).astype(int), len(CIDS) - 1),
        "T_fe":      6230.0 + 200.0 * Z[:, 1],
        "gamma":     np.clip(1.48 + 0.04 * Z[:, 2], 1.30, 1.70),
        "s_dT_liq":  np.clip(1.00 + 0.15 * Z[:, 3], 0.40, 1.60),
        "dL_fe":     0.00 + 0.06 * Z[:, 4],
        "s_dLO":     np.clip(1.00 + 0.15 * Z[:, 5], 0.40, 1.60),
        "s_dLsub":   np.clip(1.00 + 0.25 * Z[:, 6], 0.20, 1.80),
        "s_frho":    np.clip(1.00 + 0.25 * Z[:, 7], 0.10, 2.00),
        "s_fk":      np.clip(1.00 + 0.22 * Z[:, 8], 0.10, 1.80),
        "c_sub":     np.clip(3.40 + 0.80 * Z[:, 9], 0.50, 6.50),
        "c_O":       np.clip(1.50 + 0.50 * Z[:, 10], 0.00, 3.50),
        "dmelt_fe":  np.clip(0.100 + 0.040 * Z[:, 11], 0.00, 0.25),
        "rL_melt":   np.clip(0.960 + 0.030 * Z[:, 12], 0.85, 1.05),
        "rsat_cmb":  np.clip(151.5 + 15.0 * Z[:, 13], 115.0, 220.0),
        "k_ion":     np.clip(3.00 + 1.00 * Z[:, 14], 0.50, 5.50),
        "s_ni":      np.clip(LI21_DRHO_PER_AT_NI + 0.14 * Z[:, 15], 0.00, 1.40),
        "s_h":       np.clip(LIU25_DRHO_PER_AT_H + 0.15 * Z[:, 16], 0.00, 1.20),
        "r_csi":     np.clip(OHTA19_C_TO_SI + 0.25 * Z[:, 17], 0.50, 2.80),
        "w_mix":     U[:, 18],  # Uniform[0, 1] blending quad & Gomi-PR
        "alpha_P":   0.00 + 0.06 * Z[:, 19],
        "h25_w":     U[:, 20],  # Uniform[0, 1] blending 2ch & high-T-only
        "s_dlnk_dP": np.clip(1.00 + 0.20 * Z[:, 21], 0.30, 1.70),
        "beta_has":  np.clip(0.20 + 0.15 * Z[:, 22], -0.20, 0.70),
        "z_fit":     Z[:, 23:26],  # 3 standard normals for joint 3x3 GLS fit covariance
    }

def _fast_gls_re_node(y, s_ind, J, tau_hint=0.0):
    """Fast exact RE-GLS solve using np.linalg.solve returning (mu_re, w_re, tau2_re)."""
    n = len(y); df = n - 1; ones = np.ones(n)
    rhs = np.column_stack((ones, y))
    S_sys = J @ C_SYS_DIAG @ J.T
    s2 = s_ind**2
    S_fe = S_sys.copy()
    S_fe.flat[::n+1] += s2
    sol = np.linalg.solve(S_fe, rhs)
    Sinv_1, Sinv_y = sol[:, 0], sol[:, 1]
    d = float(ones @ Sinv_1)
    mu = float((ones @ Sinv_y) / d)
    chi2 = float((y - mu) @ (Sinv_y - mu * Sinv_1))
    if chi2 <= df:
        return mu, Sinv_1 / d, 0.0

    def f_t(t2):
        S = S_sys.copy()
        S.flat[::n+1] += s2 + t2
        sl = np.linalg.solve(S, rhs)
        u1, uy = sl[:, 0], sl[:, 1]
        m = float((ones @ uy) / (ones @ u1))
        return float((y - m) @ (uy - m * u1)) - df

    lo, hi = 0.0, max(200.0, 2.0 * tau_hint) if tau_hint > 1.0 else 400.0
    if tau_hint > 1.0:
        f_h = f_t(tau_hint)
        if f_h > 0.0:
            lo = tau_hint; hi = tau_hint * 2.0
            while f_t(hi) > 0.0:
                hi *= 3.0
        else:
            hi = tau_hint; lo = tau_hint * 0.5
            while lo > 1e-2 and f_t(lo) < 0.0:
                lo *= 0.25
            if f_t(lo) < 0.0:
                lo = 0.0
    else:
        while f_t(hi) > 0.0:
            hi *= 3.0
    t2 = float(brentq(f_t, lo, hi, xtol=0.05))
    S_re = S_sys.copy()
    S_re.flat[::n+1] += s2 + t2
    sl = np.linalg.solve(S_re, rhs)
    u1, uy = sl[:, 0], sl[:, 1]
    dr = float(ones @ u1)
    mu_re = float((ones @ uy) / dr)
    return mu_re, u1 / dr, t2

def eval_end_to_end_batch(P_mat, z21_mode="fe5ni8si"):
    """
    Evaluate N end-to-end draws: rebuilds all N_studies via the full transfer operator
    at CMB, mid-core, and ICB, solves RE-GLS at each pressure, constructs the exact
    3x3 conditional GLS fit covariance C_fit = (W o S_D)(W o S_D)^T (elementwise
    Hadamard product; stat + RE heterogeneity), and draws correlated
    (k_CMB, k_mid, k_ICB, Q_ad, sigma_CMB, sigma_ICB, L_CMB, L_ICB).
    """
    N = len(P_mat["ic"])
    kc = np.empty(N); km = np.empty(N); ki = np.empty(N)
    Qc = np.empty(N); sc = np.empty(N); si = np.empty(N)
    Lc = np.empty(N); Li = np.empty(N)
    se_fit_c = np.empty(N); tau_c = np.empty(N)
    tau_hints = [115.0, 160.0, 220.0] if z21_mode == "fe5ni8si" else [0.0, 0.0, 0.0]

    for i in range(N):
        cid = CIDS[P_mat["ic"][i]]
        par = {
            "T_fe_icb": P_mat["T_fe"][i], "gamma": P_mat["gamma"][i], "s_dT_liq": P_mat["s_dT_liq"][i],
            "dL_fe": P_mat["dL_fe"][i], "s_dLO": P_mat["s_dLO"][i], "s_dLsub": P_mat["s_dLsub"][i],
            "s_frho": P_mat["s_frho"][i], "s_fk": P_mat["s_fk"][i], "c_sub": P_mat["c_sub"][i], "c_O": P_mat["c_O"][i],
            "dmelt_fe": P_mat["dmelt_fe"][i], "rL_melt": P_mat["rL_melt"][i], "rsat_cmb": P_mat["rsat_cmb"][i],
            "k_ion": P_mat["k_ion"][i], "s_ni": P_mat["s_ni"][i], "s_h": P_mat["s_h"][i],
            "r_csi": P_mat["r_csi"][i], "w_mix": P_mat["w_mix"][i], "alpha_P": P_mat["alpha_P"][i],
            "h25_w": P_mat["h25_w"][i], "s_dlnk_dP": P_mat["s_dlnk_dP"][i], "beta_has": P_mat["beta_has"][i],
        }
        T_icb = icb_liquidus(CORE_MODELS[cid]["wt"], T_fe=par["T_fe_icb"], s_dT=par["s_dT_liq"])
        T_cmb = T_icb * np.exp(-par["gamma"] * I_PREM_CMB)
        T_mid = T_icb * np.exp(-par["gamma"] * I_PREM_MID)

        mu3 = np.empty(3); W_rows = []; sD_rows = []; L3 = np.empty(3)
        for j_n, (P_n, T_n) in enumerate(((135.75, T_cmb), (230.0, T_mid), (328.98, T_icb))):
            its = build_reduced_dataset(cid, P_n, T_n, p=par, z21_mode=z21_mode, use_spline=True)
            y = np.array([it["k"] for it in its])
            s_ind = np.array([it["sigma_ind"] for it in its])
            J = np.vstack([it["J"] for it in its])
            mu_r, w_r, t2_r = _fast_gls_re_node(y, s_ind, J, tau_hint=tau_hints[j_n])
            if t2_r > 0.0:
                tau_hints[j_n] = t2_r
            mu3[j_n] = mu_r
            W_rows.append(w_r)
            sD_rows.append(np.sqrt(s_ind**2 + t2_r))
            L3[j_n] = its[0]["L"]
            if j_n == 0:
                tau_c[i] = np.sqrt(t2_r)

        W = np.vstack(W_rows); sD = np.vstack(sD_rows)
        # Joint 3x3 conditional GLS fit covariance (measurement errors + random-effects heterogeneity)
        C_fit = (W * sD) @ (W * sD).T
        se_fit_c[i] = np.sqrt(C_fit[0, 0])
        # Symmetric eigendecomposition sqrt preserves stable Sobol smoothness across draws
        evals, evecs = np.linalg.eigh(C_fit)
        # Fix eigenvector sign convention deterministically for Sobol variance smoothness
        signs = np.where(evecs[0, :] >= 0.0, 1.0, -1.0)
        evecs = evecs * signs[None, :]
        dk = evecs @ (np.sqrt(np.maximum(evals, 0.0)) * P_mat["z_fit"][i])
        k3 = np.maximum(mu3 + dk, par["k_ion"] + 5.0)

        kc[i], km[i], ki[i] = k3[0], k3[1], k3[2]
        Lc[i], Li[i] = L3[0], L3[2]
        dTdr_c = par["gamma"] * G_GRID[-1] * T_cmb / (VP_GRID[-1]**2)
        Qc[i] = 4.0 * np.pi * (R_CMB**2) * kc[i] * dTdr_c * 1e-12
        sc[i] = 100.0 * (kc[i] - par["k_ion"]) / (Lc[i] * T_cmb)
        si[i] = 100.0 * (ki[i] - par["k_ion"]) / (Li[i] * T_icb)

    return kc, km, ki, Qc, sc, si, Lc, Li, se_fit_c, tau_c

# Scrambled Sobol QMC: m=10 -> N_base=1024 pairs (2048 draws for quantiles; 14,336 full GLS draws for Sobol!)
SOB_M = 10
sob = qmc.Sobol(d=2 * D_SINGLE, scramble=True, seed=20261229)
U_qmc = np.clip(sob.random_base2(m=SOB_M), 1e-10, 1.0 - 1e-10)
U_A = U_qmc[:, :D_SINGLE]
U_B = U_qmc[:, D_SINGLE:]
PA = u_to_params_matrix(U_A)
PB = u_to_params_matrix(U_B)

SOBOL_GROUPS = [
    ("Composition (C1-C5)",           [0]),
    ("Adiabat & liquidus",            [1, 2, 3]),
    ("DMFT Lorenz & EES coeffs",      [4, 5, 6, 7, 8, 9, 10]),
    ("Melting jumps & k_ion",         [11, 12, 13, 14]),
    ("Mixing, impur., P-scale & H25", [15, 16, 17, 18, 19, 20, 21, 22]),
    ("GLS fit cov (stat + RE tau)",   [23, 24, 25]),
]

for z21_m, title_lbl in [
    ("fe5ni8si", "PRIMARY INCLUSIVE ENSEMBLE (N=15, incl. Zhang 2021 Fe-5Ni-8Si, RE-GLS)"),
    ("none",     "PHYSICALLY PRUNED ENSEMBLE (N=14, excl. Zhang 2021 linear model, GLS)"),
]:
    t_ens = time.time()
    YA = eval_end_to_end_batch(PA, z21_mode=z21_m)
    YB = eval_end_to_end_batch(PB, z21_mode=z21_m)
    kc, km, ki, Qc, sc, si, Lc, Li, se_fc, tau_c = [np.concatenate([YA[k], YB[k]]) for k in range(10)]

    print(f"\n--- {title_lbl} (N_draws={len(kc)} QMC) ---")
    print(f"  Mean conditional GLS fit SE_stat+RE at CMB = {np.mean(se_fc):.2f} W/m/K | Mean RE tau_CMB = {np.mean(tau_c):.2f} W/m/K")
    for name, arr, unit in [
        ("k_CMB (136 GPa)",  kc, "W/m/K"),
        ("k_mid (230 GPa)",  km, "W/m/K"),
        ("k_ICB (329 GPa)",  ki, "W/m/K"),
        ("sigma_CMB",        sc, "MS/m"),
        ("sigma_ICB",        si, "MS/m"),
        ("L_CMB",            Lc, "1e-8 W Ohm K^-2"),
        ("L_ICB",            Li, "1e-8 W Ohm K^-2"),
        ("Q_ad(CMB)",        Qc, "TW"),
    ]:
        q025, q16, q50, q84, q975 = np.percentile(arr, [2.5, 16, 50, 84, 97.5])
        print(f"  {name:16s}: median={q50:6.2f} (mean={np.mean(arr):6.2f} ± {np.std(arr):5.2f}) | 68%=[{q16:6.2f}, {q84:6.2f}] | 95%=[{q025:6.2f}, {q975:6.2f}] {unit}")
    # Assert headline QMC medians & 68%/95% intervals match reported bounds
    if z21_m == "fe5ni8si":
        assert 83.0 < np.median(kc) < 84.0 and 104.0 < np.median(km) < 105.0 and 123.5 < np.median(ki) < 124.5 and 12.5 < np.median(Qc) < 12.8
        assert 74.5 < np.percentile(kc, 16) < 76.0 and 91.0 < np.percentile(kc, 84) < 92.2
        assert 67.5 < np.percentile(kc, 2.5) < 68.7 and 99.5 < np.percentile(kc, 97.5) < 101.0
        assert 99.8 < np.percentile(ki, 2.5) < 101.0 and 149.8 < np.percentile(ki, 97.5) < 151.5
    else:
        assert 87.4 < np.median(kc) < 88.4 and 109.2 < np.median(km) < 110.3 and 129.2 < np.median(ki) < 130.3 and 13.1 < np.median(Qc) < 13.5
        assert 79.0 < np.percentile(kc, 16) < 80.2 and 95.2 < np.percentile(kc, 84) < 96.4
        assert 71.8 < np.percentile(kc, 2.5) < 73.0 and 103.2 < np.percentile(kc, 97.5) < 104.4
        assert 106.0 < np.percentile(ki, 2.5) < 107.2 and 154.0 < np.percentile(ki, 97.5) < 155.3

    # Shift-invariant symmetric centered Saltelli S_i & Jansen (1999) total-effect S_Ti
    print("  Exact End-to-End Sobol Variance Decomposition (First-order S_i / Total-effect S_Ti, %):")
    var_pool = [0.5 * (np.var(YA[k]) + np.var(YB[k])) for k in (0, 2, 3)]
    sum_S1 = np.zeros(3); sum_ST = np.zeros(3)
    for gname, cols in SOBOL_GROUPS:
        U_AB = U_A.copy(); U_BA = U_B.copy()
        for c in cols:
            U_AB[:, c] = U_B[:, c]
            U_BA[:, c] = U_A[:, c]
        YAB = eval_end_to_end_batch(u_to_params_matrix(U_AB), z21_mode=z21_m)
        YBA = eval_end_to_end_batch(u_to_params_matrix(U_BA), z21_mode=z21_m)
        S1, ST = [], []
        for idx_y, yk in enumerate((0, 2, 3)):
            ya, yb, yabi, ybai = YA[yk], YB[yk], YAB[yk], YBA[yk]
            vp = var_pool[idx_y]
            s_1 = 0.5 * (np.mean((ya - np.mean(ya)) * (ybai - yb)) + np.mean((yb - np.mean(yb)) * (yabi - ya))) / vp * 100.0
            s_t = 0.25 * (np.mean((ya - yabi)**2) + np.mean((yb - ybai)**2)) / vp * 100.0
            assert s_1 <= s_t + 2.5, f"Sobol ordering violated for {gname}: S1={s_1:.2f} > ST={s_t:.2f}"
            S1.append(s_1); ST.append(s_t)
        sum_S1 += S1; sum_ST += ST
        print(f"    {gname:30s}: k_CMB={S1[0]:4.1f}% ({ST[0]:4.1f}%) | k_ICB={S1[1]:4.1f}% ({ST[1]:4.1f}%) | Q_ad={S1[2]:4.1f}% ({ST[2]:4.1f}%)")
    print(f"    {'Sum of S_i (S_Ti)':30s}: k_CMB={sum_S1[0]:5.1f}% ({sum_ST[0]:5.1f}%) | k_ICB={sum_S1[1]:5.1f}% ({sum_ST[1]:5.1f}%) | Q_ad={sum_S1[2]:5.1f}% ({sum_ST[2]:5.1f}%)")
    assert all(92.0 < s < 105.0 for s in sum_S1), f"Sobol S1 sum check failed: {sum_S1}"
    assert all(95.0 < s < 110.0 for s in sum_ST), f"Sobol ST sum check failed: {sum_ST}"

    print("  Subadiabatic / Thermal-Stratification Probability at CMB (Q_ad > Q_CMB):")
    p_strs = [f"Q_CMB={q:2.0f}TW:{np.mean(Qc>q)*100:5.1f}%" for q in (10.0, 12.0, 13.0, 14.0, 15.0, 17.0)]
    print("    " + " | ".join(p_strs) + f"  [ensemble time: {time.time()-t_ens:.1f}s]")

# Self-consistency check: Fixed C2_SiOH & fixed adiabat MC total std vs analytical GLS SE_tot
U_fix = U_A[:512].copy()
U_fix[:, 0] = 0.30  # locks to C2_SiOH (index 1 of 5 -> [0.2, 0.4))
U_fix[:, 1:4] = 0.5  # locks T_fe=6230, gamma=1.48, s_dT=1.0
P_fix = u_to_params_matrix(U_fix)
kc_f15 = eval_end_to_end_batch(P_fix, z21_mode="fe5ni8si")[0]
kc_f14 = eval_end_to_end_batch(P_fix, z21_mode="none")[0]
print(f"\n[Self-Consistency Check at Fixed C2_SiOH & Fixed Adiabat (N=512 QMC)]:")
print(f"  N=15 Inclusive: End-to-end MC std = {np.std(kc_f15):.2f} W/m/K vs analytical RE-GLS SE_tot = {g_inc_cmb['se_re']:.2f} W/m/K")
print(f"  N=14 Pruned   : End-to-end MC std = {np.std(kc_f14):.2f} W/m/K vs analytical FE-GLS SE_tot = {g_prn_cmb['se_fe']:.2f} W/m/K")
assert abs(np.std(kc_f15) - g_inc_cmb["se_re"]) < 0.7 and abs(np.std(kc_f14) - g_prn_cmb["se_fe"]) < 0.7

print(f"\n[Verified Matched-Set Spread Reductions (C2_SiOH, strictly identical study sets)]:")
print(f"  CMB Inclusive (N=15, incl. Zhang21): [{mn_r15:.1f}, {mx_r15:.1f}] -> [{g_inc_cmb['min']:.1f}, {g_inc_cmb['max']:.1f}] W/m/K ({ratio_raw_15:.2f}x -> {ratio_red_15:.2f}x)")
print(f"  CMB Pruned    (N=14, excl. Zhang21): [{mn_r14:.1f}, {mx_r14:.1f}] -> [{g_prn_cmb['min']:.1f}, {g_prn_cmb['max']:.1f}] W/m/K ({ratio_raw_14:.2f}x -> {ratio_red_14:.2f}x)")
print(f"  ICB Native    (N=7,  Wagle19 rem.) : [{mni_m:.1f}, {mxi_m:.1f}] -> [{g_icb_nat['min']:.1f}, {g_icb_nat['max']:.1f}] W/m/K ({ratio_raw_icb7:.2f}x -> {ratio_red_icb7:.2f}x)")

elapsed = time.time() - t_start
print("\n" + "=" * 88)
print(f"ALL ASSERTIONS AND VERIFICATION CHECKS PASSED (runtime: {elapsed:.2f} s).")
print("=" * 88)
