#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-009914 (Phase-3 Upgraded):
Iron isotope fractionation during high-pressure melting of plume mantle sources.

Uses ONLY Python 3 standard library, numpy, and scipy (no network, no external files required).
Reproduces every benchmark, statistical reanalysis, thermoelastic calculation,
thermal-softening sensitivity decomposition & andradite expansivity sensitivity
(Skinner 1956; Holland & Powell 2011 hp_tmt vs. MGD), SLB (2022) Fo90 peridotite slope
derivation and parametric range, direct integration of high-T AIMD melt (Luo 2024;
Rabin 2023) and 300 K pyrolite-glass (Ni 2022) compression slopes into 3.8-22.6 GPa
melting trajectories, continuous T(P)- and fO2-dependent K3(P,T,fO2) along the Katsura
mantle adiabat (O'Neill 1987 QFM + Holland & Powell 2011 dV0; Holycross & Cottrell 2023
via Tang et al. 2024), propagated barometric uncertainty budget, joint precision targets
(absolute and relative differential barometry), Monte Carlo cross-check, lithology-
pressure overlap check, quantitative confrontation with Tao et al. (2026) and opened
OIB datasets (Soderman et al. 2024; Gleeson et al. 2020), polybaric adiabatic
decompression column melting ODE integration & dilution analysis [10], and joint
2-observable (delta57Fe, Fe3+/SigmaFe) identifiability & K3 re-coupling analysis [11].
"""

import math
import os
import sys
import zipfile
import xml.etree.ElementTree as ET
import numpy as np
from scipy import integrate, optimize, stats


# =============================================================================
# 1. Fundamental Physical Constants & Harmonic High-T Prefactors
# =============================================================================
HBAR = 1.054571817e-34    # J s (CODATA 2018)
KB = 1.380649e-23         # J K^-1 (CODATA 2018)
AMU = 1.66053906660e-27   # kg (CODATA 2018)
R_GAS = 8.314462618       # J mol^-1 K^-1

M54 = 53.93960899 * AMU
M56 = 55.93493633 * AMU
M57 = 56.93539284 * AMU

B1_56_HARMONIC = 1000.0 * (HBAR**2) / (8.0 * KB**2) * (1.0 / M54 - 1.0 / M56)
B1_57_HARMONIC = 1000.0 * (HBAR**2) / (8.0 * KB**2) * (1.0 / M54 - 1.0 / M57)


# =============================================================================
# 2. Published Experimental Datasets (Verbatim from Opened Sources)
# =============================================================================
# Tao et al. (2026) Supplementary Table 1 (300 K DAC-NRIXS)
ALM_P  = np.array([2.13, 8.46, 15.23, 21.67, 28.27])
ALM_SP = np.array([0.13, 0.44,  0.23,  0.44,  0.08])
ALM_F  = np.array([109.2, 123.1, 163.7, 175.0, 191.6])
ALM_SF = np.array([11.4,  12.5,  15.1,  18.6,  21.8])

# Nie et al. (2021) Table 3 ambient almandine (0.0001 GPa, 110 +/- 14 N/m)
ALM6_P  = np.concatenate([[0.0001], ALM_P])
ALM6_SP = np.concatenate([[1e-4],   ALM_SP])
ALM6_F  = np.concatenate([[110.0],  ALM_F])
ALM6_SF = np.concatenate([[14.0],   ALM_SF])

# Tao et al. (2026) Supplementary Table 1 andradite (3-pt fit excludes 1.08 GPa)
AND3_P  = np.array([9.37, 15.53, 25.37])
AND3_SP = np.array([0.29,  0.48,  0.37])
AND3_F  = np.array([231.1, 240.3, 255.9])
AND3_SF = np.array([24.9,  15.4,  17.9])

AND4_P  = np.array([1.08, 9.37, 15.53, 25.37])
AND4_SP = np.array([0.03, 0.29,  0.48,  0.37])
AND4_F  = np.array([182.8, 231.1, 240.3, 255.9])
AND4_SF = np.array([15.6,  24.9,  15.4,  17.9])

# Liu et al. (2017) Supplementary Table 2 basaltic glass (0-26 GPa subset & 35.1 GPa jump)
BAS3_P  = np.array([0.0001, 9.5, 25.8])
BAS3_SP = np.array([1e-4,   0.3,  0.6])
BAS3_F  = np.array([187.9, 193.3, 218.3])
BAS3_SF = np.array([9.1,   20.0,  26.4])
BAS_35_F, BAS_35_SF = 300.1, 29.6

# Embedded representative benchmark cells from Tao et al. (2026) Supplementary Tables 2, 3, 4
TAO_BENCH_T2_S1 = [
    (0.01, 2.7431429201065463e-2),
    (0.10, 2.2970026904439767e-2),
    (0.20, 1.8597883289917801e-2),
    (0.50, 8.8369962639872294e-3),
]
TAO_BENCH_T2_S2 = [
    (0.01, 7.2460887726597936e-2),
    (0.10, 6.6032031572562003e-2),
    (0.20, 5.9300946871907186e-2),
]
TAO_BENCH_T3_GP = [
    (3.8,  1882.0, 0.10, 0.036, 0.1079),
    (12.6, 1988.0, 0.10, 0.036, 0.07472),
    (21.0, 2172.0, 0.10, 0.036, 0.04901),
    (3.8,  1882.0, 0.10, 0.10,  0.1329),
    (12.6, 1988.0, 0.10, 0.10,  0.09699),
    (21.0, 2172.0, 0.10, 0.10,  0.06751),
    (3.8,  1882.0, 0.10, 0.25,  0.1639),
    (21.0, 2172.0, 0.10, 0.25,  0.09172),
    (3.8,  1882.0, 0.01, 0.40,  0.1959),
    (21.0, 2172.0, 0.20, 0.40,  0.09406),
]
TAO_BENCH_T4_EC = [
    (8.5,  1943.0, 0.10, 0.136, 0.2725),
    (14.9, 2071.0, 0.10, 0.136, 0.2428),
    (22.6, 2187.0, 0.10, 0.136, 0.2171),
    (8.5,  1943.0, 0.10, 0.20,  0.2824),
    (14.9, 2071.0, 0.10, 0.20,  0.2516),
    (22.6, 2187.0, 0.10, 0.20,  0.2249),
    (8.5,  1943.0, 0.10, 0.30,  0.2918),
    (22.6, 2187.0, 0.10, 0.30,  0.2326),
    (8.5,  1943.0, 0.01, 0.40,  0.3142),
    (22.6, 2187.0, 0.20, 0.40,  0.2254),
]

# Stixrude & Lithgow-Bertelloni (2022) MGD EOS parameters (verbatim from BurnMan SLB_2022.py)
# + Holland & Powell (2011) ds62 andradite V0/K0/Kp0 with garnet-analog MGD defaults (Theta0=760, gamma0=1.10, q0=1.5)
SLB_MINERALS = {
    "Almandine":        dict(V0=1.1543e-4,  K0_GPa=173.89637, Kp0=4.91341, Theta0=741.38227, gamma0=1.06493, q0=1.42169, n_atoms=20),
    "Pyrope":           dict(V0=1.1308e-4,  K0_GPa=170.23964, Kp0=4.11067, Theta0=823.23783, gamma0=1.01422, q0=1.42169, n_atoms=20),
    "Mg-Majorite":      dict(V0=1.14324e-4, K0_GPa=165.11837, Kp0=4.21183, Theta0=822.48562, gamma0=0.97681, q0=1.53581, n_atoms=20),
    "Forsterite":       dict(V0=4.3603e-5,  K0_GPa=127.95550, Kp0=4.21796, Theta0=809.19770, gamma0=0.99280, q0=2.10671, n_atoms=7),
    "Fayalite":         dict(V0=4.6290e-5,  K0_GPa=136.48558, Kp0=4.88157, Theta0=618.96116, gamma0=1.08388, q0=2.88055, n_atoms=7),
    "Mg-Wadsleyite":    dict(V0=4.0515e-5,  K0_GPa=168.70106, Kp0=4.12303, Theta0=845.20132, gamma0=1.20388, q0=2.21007, n_atoms=7),
    "Mg-Ringwoodite":   dict(V0=3.9493e-5,  K0_GPa=184.89993, Kp0=4.22034, Theta0=875.13511, gamma0=1.10720, q0=2.39042, n_atoms=7),
    "Fe-Wadsleyite":    dict(V0=4.2800e-5,  K0_GPa=168.57921, Kp0=4.12303, Theta0=647.34559, gamma0=1.20388, q0=2.21007, n_atoms=7),
    "Fe-Ringwoodite":   dict(V0=4.1860e-5,  K0_GPa=213.41028, Kp0=4.22034, Theta0=662.84304, gamma0=1.26584, q0=2.39042, n_atoms=7),
    "Enstatite":        dict(V0=6.2676e-5,  K0_GPa=107.07681, Kp0=7.02751, Theta0=812.21227, gamma0=0.78477, q0=3.43847, n_atoms=10),
    "HP-Clinoenstatite":dict(V0=6.0760e-5,  K0_GPa=116.02490, Kp0=6.23682, Theta0=822.89602, gamma0=1.12442, q0=0.20362, n_atoms=10),
    "Diopside":         dict(V0=6.6039e-5,  K0_GPa=113.75990, Kp0=4.80610, Theta0=782.57306, gamma0=1.00921, q0=0.60142, n_atoms=10),
    "Andradite_MGD":    dict(V0=1.3204e-4,  K0_GPa=158.8,     Kp0=5.68,    Theta0=760.0,     gamma0=1.10,    q0=1.5,     n_atoms=20),
}

# Deng et al. (2020) Supplementary Table 1 FPMD silicate melt EOS (T0 = 3000 K)
DENG_FE2 = dict(V0=1180.10, K0=26.76, Kp=2.80, Kpp=0.01, a=35.70, b=71.10, c=36.60)
DENG_FE3 = dict(V0=1204.69, K0=23.18, Kp=3.22, Kpp=0.01, a=34.53, b=68.64, c=35.27)

# Rabin et al. (2021) Table 2 PBE-DFT mineral force constants (N/m)
RABIN21_FO_M1 = 146.4
RABIN21_DI = 135.9
RABIN21_FA = 99.6

# Yang et al. (2019) high-spin ferropericlase (Mg0.75Fe0.25)O DAC-NRIXS compression slope (0-60 GPa)
YANG19_FP_SLOPE = 3.00
YANG19_FP_SLOPE_ERR = 0.18

# Holland & Powell (2011) ds62 andradite hp_tmt EOS parameters (verbatim from BurnMan HP_2011_ds62.py)
HP11_ANDR = dict(
    V_0=1.3204e-4, K_0=158.8e9, Kprime_0=5.68, Kdprime_0=-3.6e-11,
    a_0=2.86e-5, S_0=316.4, n=20.0, T_0=298.15, P_0=1e5,
    Cp=(638.6, 0.0, -4955100.0, -3989.2),
)

# Holland & Powell (2011) ds62 QFM solid volume change: 3 fa + O2 = 2 mt + 3 q (m^3/mol)
HP11_QFM_DV0 = 2.0 * 4.452e-5 + 3.0 * 2.269e-5 - 3.0 * 4.631e-5  # +1.818e-5 m^3/mol (+18.18 cm^3/mol)

# Published high-P melt & pyrolite-glass force constants (verbatim from opened primary sources)
# Luo, Vocadlo & Brodholt (2024, Table 1, 2SD): PM (Fe2+) 0->20 GPa, PM+2O (Fe3+) 0->50 GPa
LUO24_FE2_0, LUO24_FE2_0_2SD   = 169.0, 14.2
LUO24_FE2_20, LUO24_FE2_20_2SD = 223.4, 0.6
LUO24_FE3_0, LUO24_FE3_0_2SD   = 245.1, 0.6
LUO24_FE3_50, LUO24_FE3_50_2SD = 394.8, 24.2

# Ni et al. (2022, Eq. 1 text, 95% CI ~ 2SD): 300 K pyrolitic BSE glass (0-30 GPa)
NI22_A1, NI22_A2, NI22_A2_2SD = 150.5, 4.65, 0.39
NI22_B1, NI22_B2, NI22_B2_2SD = 284.5, -1.18, 0.55

# Rabin et al. (2023, Tables 1 & 6, 4000 K VAF, 2SE): Basalt_IR (1.1 GPa) -> Basalt_IR_HP (11.7 GPa)
RABIN23_P1, RABIN23_F1, RABIN23_F1_2SE = 1.1, 235.0, 24.0
RABIN23_P2, RABIN23_F2, RABIN23_F2_2SE = 11.7, 269.0, 33.0

# Exact Katsura (2022) adiabat grids used in Tao et al. (2026) Tables 3 (GP) & 4 (Eclogite)
GP_ADIABAT_PT = [
    (3.8, 1882.0), (4.4, 1891.0), (5.1, 1900.0), (5.8, 1909.0), (7.1, 1926.0),
    (8.5, 1943.0), (9.9, 1959.0), (12.6, 1988.0), (17.1, 2092.0), (21.0, 2172.0),
]
EC_ADIABAT_PT = [
    (8.5, 1943.0), (9.2, 1951.0), (9.9, 1959.0), (10.6, 1966.0), (11.9, 1981.0),
    (13.4, 1996.0), (14.9, 2071.0), (18.7, 2150.0), (22.6, 2187.0),
]


# Combined 17-point Katsura (2022) plume adiabat from Tao Tables 3 & 4 (with shallow 15.0 K/GPa extension below 3.8 GPa)
KATSURA_ADIABAT_PT = sorted(set(GP_ADIABAT_PT + EC_ADIABAT_PT))
_KATSURA_P = np.array([p for p, _ in KATSURA_ADIABAT_PT])
_KATSURA_T = np.array([t for _, t in KATSURA_ADIABAT_PT])
_KATSURA_SLOPE_LOW = (_KATSURA_T[1] - _KATSURA_T[0]) / (_KATSURA_P[1] - _KATSURA_P[0])  # 15.0 K/GPa


def katsura_adiabat_T(P):
    """Piecewise-linear Katsura (2022) plume adiabat T(P) [K] across 2.0-22.6 GPa."""
    if np.ndim(P) == 0:
        if P < _KATSURA_P[0]:
            return float(_KATSURA_T[0] + _KATSURA_SLOPE_LOW * (P - _KATSURA_P[0]))
        return float(np.interp(P, _KATSURA_P, _KATSURA_T))
    P_arr = np.asarray(P, dtype=float)
    return np.where(P_arr < _KATSURA_P[0], _KATSURA_T[0] + _KATSURA_SLOPE_LOW * (P_arr - _KATSURA_P[0]),
                    np.interp(P_arr, _KATSURA_P, _KATSURA_T))


# =============================================================================
# 3. Core Models: Dauphas (2014) Melting, Regression, MGD, Polybaric ODE & Jacobian
# =============================================================================
def dauphas_weights(f, R0, K2=1.0, K3=4.5):
    """Dauphas (2014) fractional melting weights with cancellation-free K3 -> K2 and f -> 0 limits."""
    lnx = math.log1p(-f)
    qm1 = math.expm1(K3 * lnx)
    rm1 = math.expm1(K2 * lnx)
    Q = 1.0 + qm1
    R = 1.0 + rm1
    R_cl = R0 * (qm1 / rm1)
    fe3_cl = R_cl / (1.0 + R_cl)
    E = (R + R0 * Q) / (-rm1 - R0 * qm1)
    A = math.log1p((rm1 + R0 * qm1) / (1.0 + R0))
    dk = K2 - K3
    if abs(dk) > 1e-12:
        sm1 = math.expm1(dk * lnx)
        S = 1.0 + sm1
        um1 = math.expm1(-dk * lnx)
        U = 1.0 + um1
        B = math.log1p(R0 * sm1 / (R0 + S))
        C = (R0 / (1.0 + R0)) * (um1 / (1.0 + R0 * U))
        D = (K3 / dk) * B
    else:
        C = 0.0
        D = K2 * (R0 / (1.0 + R0)) * lnx
    w2 = -E * A
    w3l = -E * D
    w3s = -E * (C - D)
    return R_cl, fe3_cl, w2, w3l, w3s


def melting_model(T, f, R0, F2l, F3l, F2s, F3s, delta0=0.0, K2=1.0, K3=4.5, prefactor=4284.0):
    R_cl, fe3_cl, w2, w3l, w3s = dauphas_weights(f, R0, K2, K3)
    d_2l_2s = prefactor * (F2l - F2s) / (T**2)
    d_3l_2l = prefactor * (F3l - F2l) / (T**2)
    d_3s_2s = prefactor * (F3s - F2s) / (T**2)
    d_cl_minus_d0 = w2 * d_2l_2s + w3l * d_3l_2l + w3s * d_3s_2s
    return dict(
        R_cl=R_cl, fe3_cl=fe3_cl,
        d_cl_minus_d0=d_cl_minus_d0, d_cl=d_cl_minus_d0 + delta0,
        d_2l_2s=d_2l_2s, d_3l_2l=d_3l_2l, d_3s_2s=d_3s_2s,
        w2=w2, w3l=w3l, w3s=w3s,
        alpha_2l=w2 - w3l, alpha_3l=w3l, alpha_2s=-w2 - w3s, alpha_3s=w3s,
    )


def fit_wls(x, y, sy):
    w = 1.0 / (sy**2)
    Sw = np.sum(w)
    Swx = np.sum(w * x)
    Swy = np.sum(w * y)
    Swxx = np.sum(w * x * x)
    Swxy = np.sum(w * x * y)
    Delta = Sw * Swxx - Swx**2
    a = (Swxx * Swy - Swx * Swxy) / Delta
    b = (Sw * Swxy - Swx * Swy) / Delta
    var_a = Swxx / Delta
    var_b = Sw / Delta
    cov_ab = -Swx / Delta
    chi2 = float(np.sum(w * (y - (a + b * x))**2))
    dof = len(x) - 2
    mswd = chi2 / dof
    return dict(
        a=float(a), sa=math.sqrt(var_a),
        b=float(b), sb=math.sqrt(var_b),
        cov_ab=float(cov_ab), chi2=chi2, dof=dof, mswd=mswd,
        sa_rel=math.sqrt(var_a * mswd), sb_rel=math.sqrt(var_b * mswd),
    )


def fit_york(x, y, sx, sy):
    """York et al. (2004, Am. J. Phys. 72:367) linear regression (uncorrelated x, y errors)."""
    b = fit_wls(x, y, sy)["b"]
    wx = 1.0 / np.maximum(sx, 1e-12)**2
    wy = 1.0 / sy**2
    for _ in range(300):
        W = (wx * wy) / (wx + (b**2) * wy)
        SW = np.sum(W)
        xbar = np.sum(W * x) / SW
        ybar = np.sum(W * y) / SW
        U = x - xbar
        V = y - ybar
        beta = W * (U / wy + b * V / wx)
        b_new = float(np.sum(W * beta * V) / np.sum(W * beta * U))
        if abs(b_new - b) < 1e-13:
            b = b_new
            break
        b = b_new
    a = float(ybar - b * xbar)
    x_adj = xbar + beta
    x_adj_bar = np.sum(W * x_adj) / SW
    u = x_adj - x_adj_bar
    var_b = float(1.0 / np.sum(W * u**2))
    var_a = float(1.0 / SW + (x_adj_bar**2) * var_b)
    cov_ab = float(-x_adj_bar * var_b)
    chi2 = float(np.sum(W * (y - a - b * x)**2))
    dof = len(x) - 2
    return dict(
        a=a, sa=math.sqrt(var_a), b=b, sb=math.sqrt(var_b),
        cov_ab=cov_ab, chi2=chi2, dof=dof, mswd=chi2 / dof,
    )


_GL32_NODES, _GL32_WEIGHTS = np.polynomial.legendre.leggauss(32)


def debye_integral(x):
    if x < 1e-6:
        return 1.0 - 3.0 * x / 8.0 + x * x / 20.0
    t = 0.5 * x * (_GL32_NODES + 1.0)
    w = 0.5 * x * _GL32_WEIGHTS
    return float((3.0 / (x**3)) * np.sum(w * (t**3) / np.expm1(t)))


def slb_pressure(V, T, V0, K0_GPa, Kp0, Theta0, gamma0, q0, n_atoms, T0=300.0):
    f = 0.5 * ((V0 / V)**(2.0 / 3.0) - 1.0)
    P_iso = 3.0 * K0_GPa * f * ((1.0 + 2.0 * f)**2.5) * (1.0 + 1.5 * (Kp0 - 4.0) * f)
    a_ii = 6.0 * gamma0
    a_iikk = -12.0 * gamma0 + 36.0 * gamma0**2 - 18.0 * q0 * gamma0
    theta_sq = 1.0 + a_ii * f + 0.5 * a_iikk * f**2
    Theta = Theta0 * math.sqrt(max(theta_sq, 1e-6))
    gamma = (1.0 + 2.0 * f) * (a_ii + a_iikk * f) / (6.0 * theta_sq)
    Eth_T = 3.0 * n_atoms * R_GAS * T * debye_integral(Theta / T)
    Eth_0 = 3.0 * n_atoms * R_GAS * T0 * debye_integral(Theta / T0)
    P_th = (gamma / V) * (Eth_T - Eth_0) * 1e-9
    return P_iso + P_th


def slb_volume(P_GPa, T, params):
    V0 = params["V0"]
    return optimize.brentq(lambda V: slb_pressure(V, T, **params) - P_GPa, 0.55 * V0, 1.25 * V0)


def slb_theta(P_GPa, T, params):
    """SLB (2022) finite-strain Debye temperature Theta_D(P, T) [K]."""
    V = slb_volume(P_GPa, T, params)
    f = 0.5 * ((params["V0"] / V) ** (2.0 / 3.0) - 1.0)
    g0, q0 = params["gamma0"], params["q0"]
    a_ii = 6.0 * g0
    a_iikk = -12.0 * g0 + 36.0 * g0**2 - 18.0 * q0 * g0
    return params["Theta0"] * math.sqrt(max(1.0 + a_ii * f + 0.5 * a_iikk * f**2, 1e-6))


def qha_F_const_gamma(P_GPa, T, F0, params, gamma_val=None):
    g = params["gamma0"] if gamma_val is None else gamma_val
    r = slb_volume(P_GPa, T, params) / params["V0"]
    return F0 * (r ** (-2.0 * g))


def qha_F_var_gamma(P_GPa, T, F0, params):
    r = slb_volume(P_GPa, T, params) / params["V0"]
    g0, q0 = params["gamma0"], params["q0"]
    return F0 * math.exp((2.0 * g0 / q0) * (1.0 - r**q0))


def deng_melt_P(V, T, V0, K0, Kp, Kpp, a, b, c, T0=3000.0):
    f = 0.5 * ((V0 / V)**(2.0 / 3.0) - 1.0)
    c2 = 1.5 * (Kp - 4.0)
    c3 = 1.5 * (K0 * Kpp + Kp * (Kp - 7.0) + 143.0 / 9.0)
    P_iso = 3.0 * K0 * f * ((1.0 + 2.0 * f)**2.5) * (1.0 + c2 * f + c3 * f**2)
    B_th = (a - b * (V / V0) + c * (V / V0)**2) / 1000.0
    return P_iso + B_th * (T - T0)


def deng_melt_V(P_GPa, T, p):
    V0 = p["V0"]
    return optimize.brentq(lambda V: deng_melt_P(V, T, **p) - P_GPa, 0.45 * V0, 1.35 * V0)


def fit_gamma_fe(P_arr, F_arr, sF_arr, mineral_params):
    V0 = mineral_params["V0"]
    V_arr = np.array([slb_volume(p, 300.0, mineral_params) for p in P_arr])
    x = np.log(V0 / V_arr)
    sol = optimize.least_squares(lambda th: (th[0] * np.exp(2.0 * th[1] * x) - F_arr) / sF_arr, [F_arr[0], 1.5])
    F0, gFe = sol.x
    cov = np.linalg.inv(sol.jac.T @ sol.jac)
    return float(F0), math.sqrt(cov[0, 0]), float(gFe), math.sqrt(cov[1, 1])


def slb_alpha_v(P_GPa, T, params):
    """Volumetric thermal expansivity (1/V)(dV/dT)_P [K^-1] for SLB MGD EOS."""
    dT = 0.5
    Vp = slb_volume(P_GPa, T + dT, params)
    Vm = slb_volume(P_GPa, T - dT, params)
    V0 = slb_volume(P_GPa, T, params)
    return (Vp - Vm) / (2.0 * dT * V0)


def skinner1956_andradite_alpha(T, instantaneous=True):
    """Skinner (1956, Am. Mineral. 41:428-436, pp. 431-432 & Table 10) synthetic pure andradite alpha_v(T) [K^-1].

    Table 10 gives alpha_{v,298}(T) = (1/V_ms)(dV_m/dT)_P = b1 + c1*T - d1*T^-2 referenced to V_ms = V(298.16 K),
    with integrated Delta V_m / V_ms = I + b1*T + 0.5*c1*T^2 + d1/T (I = -7.3238e-3).
    Dividing by (1 + Delta V_m / V_ms) yields instantaneous (1/V(T))(dV/dT)_P for apples-to-apples EOS comparison.
    """
    b1, c1, d1, I_int = 2.103e-5, 6.839e-9, 0.2245, -7.3238e-3
    a_298 = b1 + c1 * T - d1 / (T**2)
    if not instantaneous:
        return a_298
    dV_rel = I_int + b1 * T + 0.5 * c1 * (T**2) + d1 / T
    return a_298 / (1.0 + dV_rel)


def hp_einstein_E(T, Theta_E, n):
    x = Theta_E / T
    return 3.0 * n * R_GAS * Theta_E * (0.5 + 1.0 / math.expm1(x))


def hp_einstein_Cv(T, Theta_E, n):
    x = Theta_E / T
    ex = math.exp(x)
    return 3.0 * n * R_GAS * (x**2) * ex / ((ex - 1.0)**2)


def hp_tmt_volume(P_GPa, T, p):
    """Holland & Powell (2011) Modified Tait + Einstein thermal-pressure EOS (hp_tmt)."""
    Theta_E = 10636.0 / (p["S_0"] / p["n"] + 6.44)
    a = (1.0 + p["Kprime_0"]) / (1.0 + p["Kprime_0"] + p["K_0"] * p["Kdprime_0"])
    b = p["Kprime_0"] / p["K_0"] - p["Kdprime_0"] / (1.0 + p["Kprime_0"])
    c = (1.0 + p["Kprime_0"] + p["K_0"] * p["Kdprime_0"]) / (
        p["Kprime_0"]**2 + p["Kprime_0"] - p["K_0"] * p["Kdprime_0"]
    )
    Cv0 = hp_einstein_Cv(p["T_0"], Theta_E, p["n"])
    P_th = (p["a_0"] * p["K_0"] / Cv0) * (
        hp_einstein_E(T, Theta_E, p["n"]) - hp_einstein_E(p["T_0"], Theta_E, p["n"])
    )
    P_eff = P_GPa * 1e9 - p["P_0"] - P_th
    Vrel = 1.0 - a * (1.0 - (1.0 + b * P_eff)**(-c))
    return Vrel * p["V_0"]


def oneill1987_qfm_poly(T):
    """O'Neill (1987, Am. Mineral. 72:67-75) 1-bar QFM log10(fO2) valid for 900 < T < 1420 K."""
    mu = -587474.0 + 1584.427 * T - 203.3164 * T * math.log(T) + 0.092710 * (T**2)
    return mu / (R_GAS * T * math.log(10.0))


def D_grt_hc23_linear(T, log10_fO2):
    """Holycross & Cottrell (2023) Eq. (1) from Tang et al. (2024) Text S1."""
    return 6.24 - 0.15 * log10_fO2 - 0.00412 * T


_GL16_NODES, _GL16_WEIGHTS = np.polynomial.legendre.leggauss(16)


def polybaric_ode(Pi, Pf, f_tot, R0, F2l_fn, F3l_fn, F2s_fn, F3s_fn,
                  delta0=0.0, K2=1.0, K3=4.5, beta=0.0, prefactor=4284.0):
    """Coupled 5-state polybaric fractional melting ODE system along Katsura (2022) adiabat.

    Decompression coordinate xi in [0, 1], P(xi) = Pi - xi*(Pi - Pf), melt productivity
    df/dxi = f_tot*(1 + beta*xi)/(1 + beta/2). Integrates [f, c2s, c3s, delta_s, I_melt]
    piecewise across Katsura adiabat knots with DOP853 and verifies mass-balance closure.
    """
    norm_b = 1.0 + 0.5 * beta

    def rhs(xi, y):
        f, c2s, c3s, ds, _ = y
        df_dxi = f_tot * (1.0 + beta * xi) / norm_b
        P = Pi - xi * (Pi - Pf)
        T = katsura_adiabat_T(P)
        c_tot_s = c2s + c3s
        c2l, c3l = K2 * c2s, K3 * c3s
        c_tot_l = c2l + c3l
        X3s, X3l = c3s / c_tot_s, c3l / c_tot_l
        cT = prefactor / (T * T)
        Delta_ls = cT * (
            (F2l_fn(P) - F2s_fn(P))
            + X3l * (F3l_fn(P) - F2l_fn(P))
            - X3s * (F3s_fn(P) - F2s_fn(P))
        )
        return [
            df_dxi,
            ((1.0 - K2) / (1.0 - f)) * c2s * df_dxi,
            ((1.0 - K3) / (1.0 - f)) * c3s * df_dxi,
            -(c_tot_l / ((1.0 - f) * c_tot_s)) * Delta_ls * df_dxi,
            c_tot_l * (ds + Delta_ls) * df_dxi,
        ]

    knots = [0.0, 1.0]
    if Pi > Pf:
        for pk in _KATSURA_P:
            if Pf < pk < Pi:
                knots.append((Pi - pk) / (Pi - Pf))
    knots = sorted(set(knots))
    y = np.array([0.0, 1.0 / (1.0 + R0), R0 / (1.0 + R0), delta0, 0.0])
    for a, b in zip(knots[:-1], knots[1:]):
        sol = integrate.solve_ivp(rhs, (a, b), y, method="DOP853", rtol=1e-13, atol=1e-15)
        assert sol.success
        y = sol.y[:, -1]
    f_end, c2s_end, c3s_end, ds_end, Im_end = y
    m_s_end = (1.0 - f_end) * (c2s_end + c3s_end)
    m_l_acc = 1.0 - m_s_end
    d_cl_mb = delta0 - (m_s_end / m_l_acc) * (ds_end - delta0)
    d_cl_dir = Im_end / m_l_acc
    m2l = 1.0 / (1.0 + R0) - (1.0 - f_end) * c2s_end
    m3l = R0 / (1.0 + R0) - (1.0 - f_end) * c3s_end
    return dict(
        d_cl=float(d_cl_mb), d_cl_direct=float(d_cl_dir),
        massbal_err=float(abs(d_cl_mb - d_cl_dir)),
        X3l=float(m3l / (m2l + m3l)),
    )


def polybaric_linear_coeffs(Pi, Pf, f_tot, R0, K2=1.0, K3=4.5, beta=0.0, prefactor=4284.0):
    """Column-integrated linear force-constant sensitivity vectors A_j = [A_{j,0}, A_{j,1}]
    such that delta_cl_poly - delta0 = sum_j (A_{j,0}*F_{j,0} + A_{j,1}*F'_j), plus flux-weighted P_bar.
    """
    norm_b = 1.0 + 0.5 * beta
    x_tot = 1.0 - f_tot
    m_s_tot = (x_tot**K2 + R0 * x_tot**K3) / (1.0 + R0)
    E_tot = m_s_tot / (1.0 - m_s_tot)
    knots = [0.0, 1.0]
    if Pi > Pf:
        for pk in _KATSURA_P:
            if Pf < pk < Pi:
                knots.append((Pi - pk) / (Pi - Pf))
    knots = sorted(set(knots))
    A = {k: np.zeros(2) for k in ("2l", "3l", "2s", "3s")}
    num_P, den_P = 0.0, 0.0
    for a, b in zip(knots[:-1], knots[1:]):
        xi = 0.5 * (b - a) * _GL16_NODES + 0.5 * (a + b)
        w = 0.5 * (b - a) * _GL16_WEIGHTS
        df_dxi = f_tot * (1.0 + beta * xi) / norm_b
        f = f_tot * (xi + 0.5 * beta * xi * xi) / norm_b
        P = Pi - xi * (Pi - Pf)
        T = katsura_adiabat_T(P)
        Rs = R0 * ((1.0 - f) ** (K3 - K2))
        X3s = Rs / (1.0 + Rs)
        X3l = (K3 * Rs) / (K2 + K3 * Rs)
        flux = ((K2 + K3 * Rs) / ((1.0 - f) * (1.0 + Rs))) * df_dxi * w
        fac = E_tot * flux * (prefactor / (T * T))
        A["2l"][0] += float(np.sum(fac * (1.0 - X3l)))
        A["2l"][1] += float(np.sum(fac * (1.0 - X3l) * P))
        A["3l"][0] += float(np.sum(fac * X3l))
        A["3l"][1] += float(np.sum(fac * X3l * P))
        A["2s"][0] += float(np.sum(-fac * (1.0 - X3s)))
        A["2s"][1] += float(np.sum(-fac * (1.0 - X3s) * P))
        A["3s"][0] += float(np.sum(-fac * X3s))
        A["3s"][1] += float(np.sum(-fac * X3s * P))
        num_P += float(np.sum(flux * P))
        den_P += float(np.sum(flux))
    return A, num_P / den_P


def eval_poly_from_A(A, f2l0, f2lp, f3l0, f3lp, f2s0, f2sp, f3s0, f3sp, d0):
    return float(
        d0
        + A["2l"][0] * f2l0 + A["2l"][1] * f2lp
        + A["3l"][0] * f3l0 + A["3l"][1] * f3lp
        + A["2s"][0] * f2s0 + A["2s"][1] * f2sp
        + A["3s"][0] * f3s0 + A["3s"][1] * f3sp
    )


def analytical_jacobian_2obs(P, T, dT_dP, f, R0, F2l0, F2lp, F3l0, F3lp,
                             F2s0, F2sp, F3s0, F3sp, delta0, K2=1.0, K3=4.5, prefactor=4284.0):
    """Analytical partial derivatives of (delta_cl, X3l) with respect to (P, R0, K3).

    Uses closed-form expressions for d/dP, d/dR0, dX3l/dK3, and cancellation-free
    central differentiation for d(delta_cl)/dK3 smoothly across K3 -> K2.
    """
    x = 1.0 - f
    lnx = math.log(x)
    R, Q = x**K2, x**K3
    gamma = (1.0 - Q) / (1.0 - R)
    R_cl = R0 * gamma
    X3l = R_cl / (1.0 + R_cl)
    dX_dR0 = gamma / ((1.0 + R_cl)**2)
    dX_dK3 = (R0 / ((1.0 + R_cl)**2)) * (-Q * lnx / (1.0 - R))

    F2l, F3l, F2s, F3s = F2l0 + F2lp * P, F3l0 + F3lp * P, F2s0 + F2sp * P, F3s0 + F3sp * P
    m = melting_model(T, f, R0, F2l, F3l, F2s, F3s, delta0, K2, K3, prefactor)
    cT = prefactor / (T * T)
    dd_dP = (
        cT * (m["alpha_2l"] * F2lp + m["alpha_3l"] * F3lp + m["alpha_2s"] * F2sp + m["alpha_3s"] * F3sp)
        - (2.0 / T) * dT_dP * m["d_cl_minus_d0"]
    )

    # Analytical d(w2, w3l, w3s)/dR0
    N_e = R + R0 * Q
    D_e = 1.0 + R0 - N_e
    E = N_e / D_e
    A = math.log(N_e / (1.0 + R0))
    dE_dR0 = (Q * (1.0 - R) - R * (1.0 - Q)) / (D_e**2)
    dA_dR0 = Q / N_e - 1.0 / (1.0 + R0)
    dk = K2 - K3
    if abs(dk) > 1e-12:
        sm1 = math.expm1(dk * lnx)
        S = 1.0 + sm1
        um1 = math.expm1(-dk * lnx)
        U = 1.0 + um1
        B = math.log1p(R0 * sm1 / (R0 + S))
        dB_dR0 = 1.0 / (1.0 + R0) - 1.0 / (R0 + S)
        C = (R0 / (1.0 + R0)) * (um1 / (1.0 + R0 * U))
        dC_dR0 = um1 * (1.0 - (R0**2) * U) / (((1.0 + R0)**2) * ((1.0 + R0 * U)**2))
        D = (K3 / dk) * B
        dD_dR0 = (K3 / dk) * dB_dR0
    else:
        C, dC_dR0 = 0.0, 0.0
        D = K2 * (R0 / (1.0 + R0)) * lnx
        dD_dR0 = K2 * lnx / ((1.0 + R0)**2)
    dw2_dR0 = -(dE_dR0 * A + E * dA_dR0)
    dw3l_dR0 = -(dE_dR0 * D + E * dD_dR0)
    dw3s_dR0 = -(dE_dR0 * (C - D) + E * (dC_dR0 - dD_dR0))
    dd_dR0 = dw2_dR0 * m["d_2l_2s"] + dw3l_dR0 * m["d_3l_2l"] + dw3s_dR0 * m["d_3s_2s"]

    # Smooth cancellation-free d(delta_cl)/dK3 (identical to analytical to <1e-9, smooth at K3=K2)
    eps = 1e-6
    dd_dK3 = (
        melting_model(T, f, R0, F2l, F3l, F2s, F3s, delta0, K2, K3 + eps, prefactor)["d_cl"]
        - melting_model(T, f, R0, F2l, F3l, F2s, F3s, delta0, K2, K3 - eps, prefactor)["d_cl"]
    ) / (2.0 * eps)

    X3s = R0 / (1.0 + R0)
    return dict(
        d_cl=m["d_cl"], X3l=X3l,
        dd_dP=dd_dP, dd_dR0=dd_dR0, dX_dP=0.0, dX_dR0=dX_dR0,
        dd_dK3=dd_dK3, dX_dK3=dX_dK3,
        dd_dX_fixK=dd_dR0 / dX_dR0,
        s_K3_fixX=dd_dK3 - (dd_dR0 / dX_dR0) * dX_dK3,
        s_K3_smallf=(X3s * (1.0 - X3s) / K3) * m["d_3s_2s"],
    )


# =============================================================================
# 4. Main Verification Suite
# =============================================================================
def main():
    print("=" * 82)
    print("VERIFICATION SUITE — PC-009914 (Revised High-Pressure Mantle Melting Fe Isotopes)")
    print("=" * 82)

    # --- CHECK 1: Fundamental harmonic prefactors ---
    print("\n[1] Harmonic high-T prefactors:")
    print(f"    B1(56Fe/54Fe) = {B1_56_HARMONIC:.2f} K^2 m/N (Tao Excel Table 2: 2853; Tao text: 2904)")
    print(f"    B1(57Fe/54Fe) = {B1_57_HARMONIC:.2f} K^2 m/N (Tao Excel Tables 3-4: 4284; Tao text: 4281)")
    assert abs(B1_56_HARMONIC - 2904.49) < 0.05
    assert abs(B1_57_HARMONIC - 4284.17) < 0.05

    # --- CHECK 2: Benchmark reproduction of Tao et al. (2026) Tables 2-4 ---
    print("\n[2] Benchmark reproduction of Tao et al. (2026) Tables 2, 3, 4:")
    max_e_s1 = max(abs(melting_model(1573.15, f, 0.043, 199, 351, 197, 255, 0.0, 1.0, 4.5, 2853.0)["d_cl_minus_d0"] - exp)
                   for f, exp in TAO_BENCH_T2_S1)
    max_e_s2 = max(abs(melting_model(1573.15, f, 0.036, 193, 362, 149, 266, 0.0, 1.0, 4.5, 2853.0)["d_cl_minus_d0"] - exp)
                   for f, exp in TAO_BENCH_T2_S2)
    max_e_t3 = max(abs(melting_model(T, f, R0, 193+1.09*P, 362, 149+4.05*P, 216+1.56*P, 0.05, 1.0, 4.5, 4284.0)["d_cl"] - exp)
                   for P, T, f, R0, exp in TAO_BENCH_T3_GP)
    max_e_t4 = max(abs(melting_model(T, f, R0, 193+1.09*P, 362, 101+3.43*P, 216+1.56*P, 0.15, 1.0, 4.5, 4284.0)["d_cl"] - exp)
                   for P, T, f, R0, exp in TAO_BENCH_T4_EC)
    print(f"    Embedded benchmark: T2-S1 max|err|={max_e_s1:.2e}, T2-S2={max_e_s2:.2e}, T3={max_e_t3:.2e}, T4={max_e_t4:.2e} permil")
    assert max_e_s1 < 1e-14 and max_e_s2 < 1e-14 and max_e_t3 < 5.1e-5 and max_e_t4 < 5.1e-5

    xlsx_path = "/workspace/work/PC-009914/papers/tao2026_supp.xlsx"
    if os.path.exists(xlsx_path):
        ns = {"main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        with zipfile.ZipFile(xlsx_path) as z:
            sst = []
            if "xl/sharedStrings.xml" in z.namelist():
                root = ET.fromstring(z.read("xl/sharedStrings.xml"))
                for si in root.findall("main:si", ns):
                    sst.append("".join(t.text or "" for t in si.findall(".//main:t", ns)))
            def load_sheet(idx):
                root = ET.fromstring(z.read(f"xl/worksheets/sheet{idx}.xml"))
                out = {}
                for c in root.findall(".//main:c", ns):
                    v = c.find("main:v", ns)
                    if v is not None and v.text is not None:
                        val = sst[int(v.text)] if c.attrib.get("t") == "s" else v.text
                        try:
                            val = float(val)
                        except ValueError:
                            pass
                        out[c.attrib["r"]] = val
                return out
            t2, t3, t4 = load_sheet(2), load_sheet(3), load_sheet(4)
        e_all = []
        for r in range(45, 58):
            e_all.append(abs(melting_model(1573.15, t2[f"I{r}"], 0.043, 199, 351, 197, 255, 0.0, 1.0, 4.5, 2853.0)["d_cl_minus_d0"] - t2[f"Y{r}"]))
        for r in range(83, 96):
            e_all.append(abs(melting_model(1573.15, t2[f"I{r}"], 0.036, 193, 362, 149, 266, 0.0, 1.0, 4.5, 2853.0)["d_cl_minus_d0"] - t2[f"Y{r}"]))
        for col in ["M", "O", "Q", "S"]:
            P, T = t2[f"{col}140"], t2[f"{col}139"]
            for r in range(142, 147):
                e_all.append(abs(melting_model(T, t2[f"K{r}"], 0.036, 193+1.09*P, 362, 149+4.05*P, 266, 0.0, 1.0, 4.5, 2853.0)["d_cl_minus_d0"] - t2[f"{col}{r}"]))
        for R0, sr in [(0.036, 52), (0.06, 59), (0.10, 66), (0.15, 73), (0.25, 80), (0.40, 87)]:
            for dr in range(5):
                r = sr + dr
                f = t3[f"J{r}"]
                for col in ["L", "N", "P", "R", "T", "V", "X", "Z", "AB", "AD"]:
                    P, T = t3[f"{col}50"], t3[f"{col}49"]
                    e_all.append(abs(melting_model(T, f, R0, 193+1.09*P, 362, 149+4.05*P, 216+1.56*P, 0.05, 1.0, 4.5, 4284.0)["d_cl"] - t3[f"{col}{r}"]))
        for R0, sr in [(0.136, 52), (0.20, 59), (0.30, 66), (0.40, 73)]:
            for dr in range(5):
                r = sr + dr
                f = t4[f"J{r}"]
                for col in ["L", "N", "P", "R", "T", "V", "X", "Z", "AB"]:
                    P, T = t4[f"{col}50"], t4[f"{col}49"]
                    e_all.append(abs(melting_model(T, f, R0, 193+1.09*P, 362, 101+3.43*P, 216+1.56*P, 0.15, 1.0, 4.5, 4284.0)["d_cl"] - t4[f"{col}{r}"]))
        print(f"    Full Excel workbook check ({len(e_all)} cells): max|err| = {max(e_all):.2e} permil [PASS]")
        assert len(e_all) == 526 and max(e_all) < 5.1e-5

    # --- CHECK 3: Forensic WLS / York (2004) Regression Reanalysis ---
    print("\n[3] Forensic WLS & York (2004) regression of DAC-NRIXS compression slopes:")
    wls_alm  = fit_wls(ALM_P,  ALM_F,  ALM_SF)
    wls_and3 = fit_wls(AND3_P, AND3_F, AND3_SF)
    wls_bas3 = fit_wls(BAS3_P, BAS3_F, BAS3_SF)
    yk_alm   = fit_york(ALM_P,  ALM_F,  ALM_SP,  ALM_SF)
    yk_alm6  = fit_york(ALM6_P, ALM6_F, ALM6_SP, ALM6_SF)
    yk_and3  = fit_york(AND3_P, AND3_F, AND3_SP, AND3_SF)
    yk_and4  = fit_york(AND4_P, AND4_F, AND4_SP, AND4_SF)
    yk_bas3  = fit_york(BAS3_P, BAS3_F, BAS3_SP, BAS3_SF)

    print(f"    Almandine (5 pts): WLS(rel) = {wls_alm['a']:.2f}+/-{wls_alm['sa_rel']:.2f} + ({wls_alm['b']:.3f}+/-{wls_alm['sb_rel']:.3f})P  [Tao: 100.72+/-5.80, 3.43+/-0.42]")
    print(f"                       York     = {yk_alm['a']:.2f}+/-{yk_alm['sa']:.2f} + ({yk_alm['b']:.3f}+/-{yk_alm['sb']:.3f})P  (MSWD={wls_alm['mswd']:.4f}, factor={yk_alm['sb']/0.42:.2f}x)")
    print(f"    Almandine (+Nie21):York     = {yk_alm6['a']:.2f}+/-{yk_alm6['sa']:.2f} + ({yk_alm6['b']:.3f}+/-{yk_alm6['sb']:.3f})P")
    print(f"    Andradite (3 pts): WLS(rel) = {wls_and3['a']:.2f}+/-{wls_and3['sa_rel']:.2f} + ({wls_and3['b']:.3f}+/-{wls_and3['sb_rel']:.3f})P  [Tao: 216.22+/-0.51, 1.56+/-0.03]")
    print(f"                       York     = {yk_and3['a']:.2f}+/-{yk_and3['sa']:.2f} + ({yk_and3['b']:.3f}+/-{yk_and3['sb']:.3f})P  (MSWD={wls_and3['mswd']:.6f}, factor={yk_and3['sb']/0.03:.1f}x)")
    print(f"    Andradite (4 pts): York     = {yk_and4['a']:.2f}+/-{yk_and4['sa']:.2f} + ({yk_and4['b']:.3f}+/-{yk_and4['sb']:.3f})P  (MSWD={yk_and4['mswd']:.4f})")
    print(f"    Basalt gl (3 pts): WLS(rel) = {wls_bas3['a']:.2f}+/-{wls_bas3['sa_rel']:.2f} + ({wls_bas3['b']:.3f}+/-{wls_bas3['sb_rel']:.3f})P  [Tao slope: 1.09]")
    print(f"                       York     = {yk_bas3['a']:.2f}+/-{yk_bas3['sa']:.2f} + ({yk_bas3['b']:.3f}+/-{yk_bas3['sb']:.3f})P  (MSWD={wls_bas3['mswd']:.4f})")

    assert abs(wls_alm["a"] - 100.72) < 0.01 and abs(wls_alm["sa_rel"] - 5.80) < 0.01
    assert abs(wls_alm["b"] - 3.433) < 0.005 and abs(wls_alm["sb_rel"] - 0.417) < 0.005
    assert abs(wls_and3["a"] - 216.22) < 0.01 and abs(wls_and3["sa_rel"] - 0.51) < 0.01
    assert abs(wls_and3["b"] - 1.561) < 0.005 and abs(wls_and3["sb_rel"] - 0.027) < 0.005
    assert abs(wls_bas3["b"] - 1.091) < 0.005

    z_and_zero = yk_and3["b"] / yk_and3["sb"]
    p_and_zero = float(2.0 * stats.norm.sf(abs(z_and_zero)))
    diff_alm_and = yk_alm["b"] - yk_and3["b"]
    se_alm_and = math.hypot(yk_alm["sb"], yk_and3["sb"])
    z_alm_and = diff_alm_and / se_alm_and
    p_alm_and = float(2.0 * stats.norm.sf(abs(z_alm_and)))
    z_bas_zero = yk_bas3["b"] / yk_bas3["sb"]
    p_bas_zero = float(2.0 * stats.norm.sf(abs(z_bas_zero)))
    jump_bas = BAS_35_F - BAS3_F[-1]
    s_jump_bas = math.hypot(BAS_35_SF, BAS3_SF[-1])
    print(f"    Tests: H0(b_and=0) z={z_and_zero:.2f}, p={p_and_zero:.3f} | "
          f"H0(b_alm=b_and) diff={diff_alm_and:.3f}+/-{se_alm_and:.3f}, z={z_alm_and:.2f}, p={p_alm_and:.3f} | "
          f"H0(b_bas=0) z={z_bas_zero:.2f}, p={p_bas_zero:.3f}")
    print(f"    Liu (2017) glass jump 25.8->35.1 GPa: +{jump_bas:.1f}+/-{s_jump_bas:.1f} N/m ({jump_bas/s_jump_bas:.2f} sigma)")
    assert p_and_zero > 0.35 and p_alm_and > 0.30 and p_bas_zero > 0.25

    # --- CHECK 4: Analytical Decomposition & Small-f Limit Identity ---
    print("\n[4] Analytical decomposition of Tao et al.'s pressure signal & small-f limit:")
    for R0_t, K3_t in [(0.036, 4.5), (0.10, 4.5), (0.20, 1.5), (0.20, 1.0)]:
        _, X3l, w2, w3l, w3s = dauphas_weights(1e-7, R0_t, 1.0, K3_t)
        X3s = R0_t / (1.0 + R0_t)
        assert abs(w2 - 1.0) < 1e-6 and abs(w3l - X3l) < 1e-6 and abs(w3s + X3s) < 1e-6
    print("    Small-f limit lim_{f->0}(delta_cl-delta0) = Delta_{2l-2s} + X3l*Delta_{3l-2l} - X3s*Delta_{3s-2s}: verified to <1e-6")

    def decomp(label, P1, T1, P2, T2, f, R0, F2l0, F2lp, F3l0, F3lp, F2s0, F2sp, F3s0, F3sp, d0):
        m1 = melting_model(T1, f, R0, F2l0+F2lp*P1, F3l0+F3lp*P1, F2s0+F2sp*P1, F3s0+F3sp*P1, d0)
        m2 = melting_model(T2, f, R0, F2l0+F2lp*P2, F3l0+F3lp*P2, F2s0+F2sp*P2, F3s0+F3sp*P2, d0)
        mT = melting_model(T2, f, R0, F2l0+F2lp*P1, F3l0+F3lp*P1, F2s0+F2sp*P1, F3s0+F3sp*P1, d0)
        assert abs(m1["alpha_2l"] + m1["alpha_3l"] + m1["alpha_2s"] + m1["alpha_3s"]) < 1e-14
        d_tot = m2["d_cl"] - m1["d_cl"]
        d_T = mT["d_cl"] - m1["d_cl"]
        c2 = 4284.0 / (T2**2)
        dP = P2 - P1
        c2l = c2 * m1["alpha_2l"] * F2lp * dP
        c3l = c2 * m1["alpha_3l"] * F3lp * dP
        c2s = c2 * m1["alpha_2s"] * F2sp * dP
        c3s = c2 * m1["alpha_3s"] * F3sp * dP
        assert abs((d_T + c2l + c3l + c2s + c3s) - d_tot) < 1e-13
        print(f"    {label:30s}: drop={d_tot:+.5f} permil | 1/T^2={100*d_T/d_tot:4.1f}% | "
              f"F'2s={100*c2s/d_tot:+5.1f}% | F'2l={100*c2l/d_tot:+5.1f}% | F'3s={100*c3s/d_tot:+4.1f}%")
        return d_tot, d_T, c2s

    decomp("GP PM  (R0=0.036, 3.8->21)", 3.8, 1882, 21.0, 2172, 0.10, 0.036, 193, 1.09, 362, 0.0, 149, 4.05, 216, 1.56, 0.05)
    decomp("GP Ox  (R0=0.10,  3.8->21)", 3.8, 1882, 21.0, 2172, 0.10, 0.10,  193, 1.09, 362, 0.0, 149, 4.05, 216, 1.56, 0.05)
    decomp("GP Hi  (R0=0.25,  3.8->21)", 3.8, 1882, 21.0, 2172, 0.10, 0.25,  193, 1.09, 362, 0.0, 149, 4.05, 216, 1.56, 0.05)
    decomp("Ecl MB (R0=0.136, 8.5->22.6)", 8.5, 1943, 22.6, 2187, 0.10, 0.136, 193, 1.09, 362, 0.0, 101, 3.43, 216, 1.56, 0.15)
    decomp("Ecl Ox (R0=0.30,  8.5->22.6)", 8.5, 1943, 22.6, 2187, 0.10, 0.30,  193, 1.09, 362, 0.0, 101, 3.43, 216, 1.56, 0.15)
    P_cross_gp = (193.0 - 149.0) / (4.05 - 1.09)
    print(f"    Artificial sign inversion Delta_2l-2s < 0 in Tao GP above P_cross = {P_cross_gp:.2f} GPa")
    assert abs(P_cross_gp - 14.8649) < 0.01

    # --- CHECK 5a: Thermal Softening Sensitivity Decomposition (Reviewer Request 1) ---
    print("\n[5a] Quasiharmonic MGD V(P,T) thermal-softening sensitivity analysis (eclogite R0=0.20, f=0.10):")
    F0_alm_qh, sF0_alm_qh, gFe_alm, sgFe_alm = fit_gamma_fe(ALM_P, ALM_F, ALM_SF, SLB_MINERALS["Almandine"])
    F0_and_qh, sF0_and_qh, gFe_and, sgFe_and = fit_gamma_fe(AND3_P, AND3_F, AND3_SF, SLB_MINERALS["Andradite_MGD"])
    print(f"    Almandine QHA (300 K): F0={F0_alm_qh:.2f}+/-{sF0_alm_qh:.2f} N/m, gamma_Fe={gFe_alm:.2f}+/-{sgFe_alm:.2f} (bulk gamma0={SLB_MINERALS['Almandine']['gamma0']:.4f})")
    print(f"    Andradite QHA (300 K): F0={F0_and_qh:.2f}+/-{sF0_and_qh:.2f} N/m, gamma_Fe={gFe_and:.2f}+/-{sgFe_and:.2f} (bulk gamma0={SLB_MINERALS['Andradite_MGD']['gamma0']:.2f})")

    p_al = SLB_MINERALS["Almandine"]
    p_an = SLB_MINERALS["Andradite_MGD"]
    V0_al, V0_an = p_al["V0"], p_an["V0"]

    def thermal_state(P, T):
        # 300 K QHA baseline solids
        F_al_300 = F0_alm_qh * (slb_volume(P, 300.0, p_al) / V0_al)**(-2.0 * gFe_alm)
        F_an_300 = F0_and_qh * (slb_volume(P, 300.0, p_an) / V0_an)**(-2.0 * gFe_and)
        # Thermal expansion ratios V(P,T) / V(P,300)
        rv_al = slb_volume(P, T, p_al) / slb_volume(P, 300.0, p_al)
        rv_an = slb_volume(P, T, p_an) / slb_volume(P, 300.0, p_an)
        # Site gamma_Fe ratios and additive shifts
        r2_site, r3_site = rv_al**(-2.0 * gFe_alm), rv_an**(-2.0 * gFe_and)
        dF2_site, dF3_site = F_al_300 * (r2_site - 1.0), F_an_300 * (r3_site - 1.0)
        # Bulk gamma0 ratios and additive shifts
        r2_bulk, r3_bulk = rv_al**(-2.0 * p_al["gamma0"]), rv_an**(-2.0 * p_an["gamma0"])
        dF2_bulk, dF3_bulk = F_al_300 * (r2_bulk - 1.0), F_an_300 * (r3_bulk - 1.0)
        return dict(
            F_al_300=F_al_300, F_an_300=F_an_300,
            r2_site=r2_site, r3_site=r3_site, dF2_site=dF2_site, dF3_site=dF3_site,
            r2_bulk=r2_bulk, r3_bulk=r3_bulk, dF2_bulk=dF2_bulk, dF3_bulk=dF3_bulk,
        )

    th1 = thermal_state(8.5, 1943.0)
    th2 = thermal_state(22.6, 2187.0)
    print(f"    Solid Delta_F (300 K -> adiabat):")
    print(f"      Site gamma_Fe: Alm {th1['dF2_site']:+.2f} (8.5 GPa), {th2['dF2_site']:+.2f} N/m (22.6 GPa); "
          f"And {th1['dF3_site']:+.2f} (8.5 GPa), {th2['dF3_site']:+.2f} N/m (22.6 GPa)")
    print(f"      Bulk gamma0:   Alm {th1['dF2_bulk']:+.2f} (8.5 GPa), {th2['dF2_bulk']:+.2f} N/m (22.6 GPa); "
          f"And {th1['dF3_bulk']:+.2f} (8.5 GPa), {th2['dF3_bulk']:+.2f} N/m (22.6 GPa)")

    # Reference baselines at fixed F'2l = 1.09 vs F'2l = 1.29
    ec_tao_109_1 = melting_model(1943.0, 0.10, 0.20, 193+1.09*8.5,  362, 101+3.43*8.5,  216+1.56*8.5,  0.15)
    ec_tao_109_2 = melting_model(2187.0, 0.10, 0.20, 193+1.09*22.6, 362, 101+3.43*22.6, 216+1.56*22.6, 0.15)
    ec_tao_129_1 = melting_model(1943.0, 0.10, 0.20, 193+1.29*8.5,  362, 101+3.43*8.5,  216+1.56*8.5,  0.15)
    ec_tao_129_2 = melting_model(2187.0, 0.10, 0.20, 193+1.29*22.6, 362, 101+3.43*22.6, 216+1.56*22.6, 0.15)
    ec_q300_109_1 = melting_model(1943.0, 0.10, 0.20, 193+1.09*8.5,  362, th1["F_al_300"], th1["F_an_300"], 0.15)
    ec_q300_109_2 = melting_model(2187.0, 0.10, 0.20, 193+1.09*22.6, 362, th2["F_al_300"], th2["F_an_300"], 0.15)

    # Audit decomposition of prior submission's +0.02469 permil shift (8.5 GPa) & +0.02370 permil (22.6 GPa)
    shift_slope_1 = ec_tao_129_1["d_cl"] - ec_tao_109_1["d_cl"]
    shift_slope_2 = ec_tao_129_2["d_cl"] - ec_tao_109_2["d_cl"]
    shift_fit_1   = ec_q300_109_1["d_cl"] - ec_tao_109_1["d_cl"]
    shift_fit_2   = ec_q300_109_2["d_cl"] - ec_tao_109_2["d_cl"]

    # Scenario evaluation at fixed glass slope F'2l = 1.09 (relative to 300 K QHA solids)
    def eval_th_scenario(F2l_1, F3l_1, F2s_1, F3s_1, F2l_2, F3l_2, F2s_2, F3s_2):
        m1 = melting_model(1943.0, 0.10, 0.20, F2l_1, F3l_1, F2s_1, F3s_1, 0.15)
        m2 = melting_model(2187.0, 0.10, 0.20, F2l_2, F3l_2, F2s_2, F3s_2, 0.15)
        return dict(
            d1=m1["d_cl"], d2=m2["d_cl"],
            s1=m1["d_cl"] - ec_q300_109_1["d_cl"],
            s2=m2["d_cl"] - ec_q300_109_2["d_cl"],
            s1_vs_tao=m1["d_cl"] - ec_tao_109_1["d_cl"],
            drop=m2["d_cl"] - m1["d_cl"],
        )

    F2l_109_1, F2l_109_2 = 193.0 + 1.09 * 8.5, 193.0 + 1.09 * 22.6
    sc_solid_site = eval_th_scenario(
        F2l_109_1, 362.0, th1["F_al_300"]+th1["dF2_site"], th1["F_an_300"]+th1["dF3_site"],
        F2l_109_2, 362.0, th2["F_al_300"]+th2["dF2_site"], th2["F_an_300"]+th2["dF3_site"],
    )
    sc_solid_bulk = eval_th_scenario(
        F2l_109_1, 362.0, th1["F_al_300"]+th1["dF2_bulk"], th1["F_an_300"]+th1["dF3_bulk"],
        F2l_109_2, 362.0, th2["F_al_300"]+th2["dF2_bulk"], th2["F_an_300"]+th2["dF3_bulk"],
    )
    sc_add_site = eval_th_scenario(
        F2l_109_1+th1["dF2_site"], 362.0+th1["dF3_site"], th1["F_al_300"]+th1["dF2_site"], th1["F_an_300"]+th1["dF3_site"],
        F2l_109_2+th2["dF2_site"], 362.0+th2["dF3_site"], th2["F_al_300"]+th2["dF2_site"], th2["F_an_300"]+th2["dF3_site"],
    )
    sc_add_bulk = eval_th_scenario(
        F2l_109_1+th1["dF2_bulk"], 362.0+th1["dF3_bulk"], th1["F_al_300"]+th1["dF2_bulk"], th1["F_an_300"]+th1["dF3_bulk"],
        F2l_109_2+th2["dF2_bulk"], 362.0+th2["dF3_bulk"], th2["F_al_300"]+th2["dF2_bulk"], th2["F_an_300"]+th2["dF3_bulk"],
    )
    sc_frac_site = eval_th_scenario(
        F2l_109_1*th1["r2_site"], 362.0*th1["r3_site"], th1["F_al_300"]*th1["r2_site"], th1["F_an_300"]*th1["r3_site"],
        F2l_109_2*th2["r2_site"], 362.0*th2["r3_site"], th2["F_al_300"]*th2["r2_site"], th2["F_an_300"]*th2["r3_site"],
    )
    sc_frac_bulk = eval_th_scenario(
        F2l_109_1*th1["r2_bulk"], 362.0*th1["r3_bulk"], th1["F_al_300"]*th1["r2_bulk"], th1["F_an_300"]*th1["r3_bulk"],
        F2l_109_2*th2["r2_bulk"], 362.0*th2["r3_bulk"], th2["F_al_300"]*th2["r2_bulk"], th2["F_an_300"]*th2["r3_bulk"],
    )

    # Verify prior submission's +0.02469 permil exact 3-piece audit decomposition
    ec_prev_1 = melting_model(1943.0, 0.10, 0.20, 193+1.29*8.5,  362, th1["F_al_300"]+th1["dF2_site"], th1["F_an_300"]+th1["dF3_site"], 0.15)
    ec_prev_2 = melting_model(2187.0, 0.10, 0.20, 193+1.29*22.6, 362, th2["F_al_300"]+th2["dF2_site"], th2["F_an_300"]+th2["dF3_site"], 0.15)
    prev_shift_1 = ec_prev_1["d_cl"] - ec_tao_109_1["d_cl"]
    prev_shift_2 = ec_prev_2["d_cl"] - ec_tao_109_2["d_cl"]
    assert abs((shift_slope_1 + shift_fit_1 + sc_solid_site["s1"]) - prev_shift_1) < 1e-14
    assert abs((shift_slope_2 + shift_fit_2 + sc_solid_site["s2"]) - prev_shift_2) < 1e-14

    # Verify analytical matched-additive cancellation identity:
    # Delta_delta = (B1/T^2) * (w3l + w3s) * (dF3 - dF2)
    w_sum_3 = ec_q300_109_1["w3l"] + ec_q300_109_1["w3s"]
    id_add_site_1 = (4284.0 / 1943.0**2) * w_sum_3 * (th1["dF3_site"] - th1["dF2_site"])
    id_add_bulk_1 = (4284.0 / 1943.0**2) * w_sum_3 * (th1["dF3_bulk"] - th1["dF2_bulk"])
    assert abs(id_add_site_1 - sc_add_site["s1"]) < 1e-14
    assert abs(id_add_bulk_1 - sc_add_bulk["s1"]) < 1e-14

    sens_ec_20 = abs(ec_tao_109_2["d_cl"] - ec_tao_109_1["d_cl"]) / (22.6 - 8.5)
    drop_q300 = ec_q300_109_2["d_cl"] - ec_q300_109_1["d_cl"]
    frac_drop_red = 100.0 * (1.0 - abs(sc_frac_site["drop"]) / abs(drop_q300))
    span_th_85 = sc_solid_site["s1"] - sc_frac_bulk["s1"]
    print(f"    Baselines (R0=0.20, f=0.10): Tao linear (1.09) {ec_tao_109_1['d_cl']:.4f}->{ec_tao_109_2['d_cl']:.4f} (drop={ec_tao_109_2['d_cl']-ec_tao_109_1['d_cl']:+.5f}); "
          f"300 K QHA (1.09) {ec_q300_109_1['d_cl']:.4f}->{ec_q300_109_2['d_cl']:.4f} (drop={drop_q300:+.5f})")
    print(f"    Prior submission audit (+0.02469 permil at 8.5 GPa; +0.02370 at 22.6 GPa; prior 8.5->22.6: {ec_prev_1['d_cl']:.4f}->{ec_prev_2['d_cl']:.4f}):")
    print(f"      (i)   Glass slope 1.09->1.29 alone: {shift_slope_1:+.5f} (8.5 GPa), {shift_slope_2:+.5f} permil (22.6 GPa)")
    print(f"      (ii)  300 K QHA vs Tao linear fit:  {shift_fit_1:+.5f} (8.5 GPa), {shift_fit_2:+.5f} permil (22.6 GPa)")
    print(f"      (iii) Pure solid-only (site gFe):   {sc_solid_site['s1']:+.5f} (8.5 GPa), {sc_solid_site['s2']:+.5f} permil (22.6 GPa)")
    print(f"      Sum (i)+(ii)+(iii):                 {prev_shift_1:+.5f} (8.5 GPa), {prev_shift_2:+.5f} permil (22.6 GPa) [algebraic sum]")
    print(f"    Thermal-softening sensitivity range at fixed F'2l=1.09 (vs 300 K QHA solids, sens={sens_ec_20*1e3:.2f}e-3/GPa):")
    print(f"      One-sided solid-only (site gFe):    {sc_solid_site['s1']:+.5f} ({sc_solid_site['d1']:.4f}, {sc_solid_site['s1']/sens_ec_20:+.1f} GPa), {sc_solid_site['s2']:+.5f} ({sc_solid_site['d2']:.4f})")
    print(f"      One-sided solid-only (bulk g0):     {sc_solid_bulk['s1']:+.5f} ({sc_solid_bulk['d1']:.4f}, {sc_solid_bulk['s1']/sens_ec_20:+.1f} GPa), {sc_solid_bulk['s2']:+.5f} ({sc_solid_bulk['d2']:.4f})")
    print(f"      Two-sided matched add (site gFe):   {sc_add_site['s1']:+.5f} ({sc_add_site['d1']:.4f}, {sc_add_site['s1']/sens_ec_20:+.1f} GPa; vs Tao lin: {sc_add_site['s1_vs_tao']:+.5f}, +1.29: {sc_add_site['s1_vs_tao']+shift_slope_1:+.5f}), {sc_add_site['s2']:+.5f} ({sc_add_site['d2']:.4f})")
    print(f"      Two-sided matched add (bulk g0):    {sc_add_bulk['s1']:+.5f} ({sc_add_bulk['d1']:.4f}, {sc_add_bulk['s1']/sens_ec_20:+.1f} GPa), {sc_add_bulk['s2']:+.5f} ({sc_add_bulk['d2']:.4f})")
    print(f"      Two-sided matched frac (site gFe):  {sc_frac_site['s1']:+.5f} ({sc_frac_site['d1']:.4f}, {sc_frac_site['s1']/sens_ec_20:+.1f} GPa), {sc_frac_site['s2']:+.5f} ({sc_frac_site['d2']:.4f}; drop -{frac_drop_red:.1f}%)")
    print(f"      Two-sided matched frac (bulk g0):   {sc_frac_bulk['s1']:+.5f} ({sc_frac_bulk['d1']:.4f}, {sc_frac_bulk['s1']/sens_ec_20:+.1f} GPa), {sc_frac_bulk['s2']:+.5f} ({sc_frac_bulk['d2']:.4f})")
    print(f"      Full sensitivity envelope at 8.5 GPa: [{sc_frac_bulk['s1']:+.4f}, {sc_solid_site['s1']:+.4f}] permil (span {span_th_85:.4f} permil ~ {span_th_85/sens_ec_20:.1f} GPa)")
    assert abs(sc_add_site["s1"] - 0.00337) < 1e-4 and abs(sc_solid_site["s1"] - 0.02316) < 1e-4
    assert abs(sc_frac_bulk["s1"] + 0.00973) < 1e-4

    # --- CHECK 5a-ii: Andradite Thermal-Expansivity Sensitivity (Skinner 1956 vs HP11 hp_tmt vs MGD) ---
    print("\n[5a-ii] Andradite thermal-expansivity sensitivity (Skinner 1956 vs. HP11 hp_tmt vs. MGD):")
    Theta_E_and = 10636.0 / (HP11_ANDR["S_0"] / HP11_ANDR["n"] + 6.44)
    Cv_E_and_298 = hp_einstein_Cv(298.15, Theta_E_and, HP11_ANDR["n"])
    Cp_and_298 = (HP11_ANDR["Cp"][0] + HP11_ANDR["Cp"][1] * 298.15
                  + HP11_ANDR["Cp"][2] / (298.15**2) + HP11_ANDR["Cp"][3] / math.sqrt(298.15))
    g_hp_einst = HP11_ANDR["a_0"] * HP11_ANDR["K_0"] * HP11_ANDR["V_0"] / Cv_E_and_298
    g_hp_cp = HP11_ANDR["a_0"] * HP11_ANDR["K_0"] * HP11_ANDR["V_0"] / Cp_and_298
    print(f"    HP11 ds62 andradite: a_0={HP11_ANDR['a_0']*1e5:.2f}e-5 K^-1, Theta_E={Theta_E_and:.2f} K, "
          f"gamma_th(Einst)={g_hp_einst:.4f}, gamma_th(Cp)={g_hp_cp:.4f}")
    for T_chk in (300.0, 600.0, 973.0):
        a_sk_inst = skinner1956_andradite_alpha(T_chk, instantaneous=True)
        a_sk_298 = skinner1956_andradite_alpha(T_chk, instantaneous=False)
        a_mgd = slb_alpha_v(1e-4, T_chk, SLB_MINERALS["Andradite_MGD"])
        a_hp = (hp_tmt_volume(1e-4, T_chk + 0.5, HP11_ANDR) - hp_tmt_volume(1e-4, T_chk - 0.5, HP11_ANDR)) / hp_tmt_volume(1e-4, T_chk, HP11_ANDR)
        pct_mgd = 100.0 * (a_mgd / a_sk_inst - 1.0)
        pct_hp = 100.0 * (a_hp / a_sk_inst - 1.0)
        print(f"    1-bar alpha_v({T_chk:3.0f} K): Skinner56_inst={a_sk_inst*1e5:.3f} (V298={a_sk_298*1e5:.3f}), "
              f"MGD_base={a_mgd*1e5:.3f} ({pct_mgd:+.1f}% vs inst), HP11_tmt={a_hp*1e5:.3f} ({pct_hp:+.1f}%) x1e-5 K^-1")
        assert abs(pct_mgd) < 6.5  # Baseline MGD agrees with instantaneous Skinner (1956) within -5.9% to +6.2% across 300-973 K

    def _mgd_and_g0(g0):
        d = dict(SLB_MINERALS["Andradite_MGD"])
        d["gamma0"] = g0
        return d

    g0_sk_match = optimize.brentq(lambda g: slb_alpha_v(1e-4, 300.0, _mgd_and_g0(g)) - skinner1956_andradite_alpha(300.0), 0.5, 2.5)
    g0_hp_match = optimize.brentq(lambda g: slb_alpha_v(1e-4, 300.0, _mgd_and_g0(g)) - HP11_ANDR["a_0"], 0.5, 2.5)
    assert abs(g0_sk_match - 1.1688) < 0.002 and abs(g0_hp_match - 1.6236) < 0.002

    def _eval_andradite_variant(label, vol_fn, V0_an, g_bulk_an):
        V_arr = np.array([vol_fn(p, 300.0) for p in AND3_P])
        x = np.log(V0_an / V_arr)
        sol = optimize.least_squares(lambda th: (th[0] * np.exp(2.0 * th[1] * x) - AND3_F) / AND3_SF, [212.0, 0.8])
        F0_v, gFe_v = float(sol.x[0]), float(sol.x[1])
        res = {}
        for idx, (P, T) in enumerate([(8.5, 1943.0), (22.6, 2187.0)], 1):
            F_al_300 = F0_alm_qh * (slb_volume(P, 300.0, p_al) / V0_al)**(-2.0 * gFe_alm)
            F_an_300 = F0_v * (vol_fn(P, 300.0) / V0_an)**(-2.0 * gFe_v)
            rv_al = slb_volume(P, T, p_al) / slb_volume(P, 300.0, p_al)
            rv_an = vol_fn(P, T) / vol_fn(P, 300.0)
            r2s, r3s = rv_al**(-2.0 * gFe_alm), rv_an**(-2.0 * gFe_v)
            r2b, r3b = rv_al**(-2.0 * p_al["gamma0"]), rv_an**(-2.0 * g_bulk_an)
            dF2s, dF3s = F_al_300 * (r2s - 1.0), F_an_300 * (r3s - 1.0)
            F2l = 193.0 + 1.09 * P
            b300 = melting_model(T, 0.10, 0.20, F2l, 362.0, F_al_300, F_an_300, 0.15)["d_cl"]
            sol_s = melting_model(T, 0.10, 0.20, F2l, 362.0, F_al_300 + dF2s, F_an_300 + dF3s, 0.15)["d_cl"]
            add_s = melting_model(T, 0.10, 0.20, F2l + dF2s, 362.0 + dF3s, F_al_300 + dF2s, F_an_300 + dF3s, 0.15)["d_cl"]
            frc_s = melting_model(T, 0.10, 0.20, F2l * r2s, 362.0 * r3s, F_al_300 * r2s, F_an_300 * r3s, 0.15)["d_cl"]
            frc_b = melting_model(T, 0.10, 0.20, F2l * r2b, 362.0 * r3b, F_al_300 * r2b, F_an_300 * r3b, 0.15)["d_cl"]
            res[idx] = dict(b300=b300, dF3s=dF3s, sol_s=sol_s, add_s=add_s, frc_s=frc_s, frc_b=frc_b,
                            s_sol=sol_s - b300, s_add=add_s - b300, s_frcs=frc_s - b300, s_frcb=frc_b - b300)
        res["drop_sol"] = res[2]["sol_s"] - res[1]["sol_s"]
        res["drop_add"] = res[2]["add_s"] - res[1]["add_s"]
        res["drop_frcs"] = res[2]["frc_s"] - res[1]["frc_s"]
        res["drop_frcb"] = res[2]["frc_b"] - res[1]["frc_b"]
        print(f"    {label:27s}: And dF(site)={res[1]['dF3s']:+.2f}/{res[2]['dF3s']:+.2f} N/m | "
              f"8.5 GPa shifts: sol={res[1]['s_sol']:+.5f}, add={res[1]['s_add']:+.5f}, frc(s)={res[1]['s_frcs']:+.5f}, frc(b)={res[1]['s_frcb']:+.5f} | "
              f"drop(add)={res['drop_add']:+.5f}, drop(frcs)={res['drop_frcs']:+.5f}")
        return res

    and_v_base = _eval_andradite_variant("Baseline MGD (g0=1.100)",   lambda P, T: slb_volume(P, T, p_an), V0_an, 1.10)
    and_v_skin = _eval_andradite_variant("Skinner56 MGD (g0=1.169)",  lambda P, T: slb_volume(P, T, _mgd_and_g0(g0_sk_match)), V0_an, g0_sk_match)
    and_v_hptm = _eval_andradite_variant("HP11 hp_tmt (g_th=1.482)",  lambda P, T: hp_tmt_volume(P, T, HP11_ANDR), HP11_ANDR["V_0"], g_hp_einst)
    and_v_hpcp = _eval_andradite_variant("HP11 hp_tmt (g_Cp=1.705)",  lambda P, T: hp_tmt_volume(P, T, HP11_ANDR), HP11_ANDR["V_0"], g_hp_cp)
    and_v_hpmg = _eval_andradite_variant("HP11-matched MGD (g0=1.624)", lambda P, T: slb_volume(P, T, _mgd_and_g0(g0_hp_match)), V0_an, g0_hp_match)
    assert abs(and_v_skin[1]["s_sol"] - 0.02329) < 1e-4 and abs(and_v_skin[1]["s_add"] - 0.00311) < 1e-4
    assert abs(and_v_hptm[1]["s_sol"] - 0.02395) < 1e-4 and abs(and_v_hptm[1]["s_add"] - 0.00179) < 1e-4
    assert abs(and_v_hptm[1]["s_frcs"] + 0.01079) < 1e-4 and abs(and_v_hptm[1]["s_frcb"] + 0.01785) < 1e-4
    assert abs(and_v_hpcp[1]["s_frcb"] + 0.02026) < 1e-4
    # Robustness check: all site-gamma_Fe 8.5 GPa shifts agree within <=0.0030 permil and drops within <=0.0010 permil between baseline MGD and HP11 hp_tmt
    assert abs(and_v_hptm[1]["s_sol"] - and_v_base[1]["s_sol"]) < 0.0010
    assert abs(and_v_hptm[1]["s_add"] - and_v_base[1]["s_add"]) < 0.0020
    assert abs(and_v_hptm[1]["s_frcs"] - and_v_base[1]["s_frcs"]) < 0.0030
    assert abs(and_v_hptm["drop_frcs"] - and_v_base["drop_frcs"]) < 0.0011

    # --- CHECK 5b: Deng (2020) Melt EOS Compression & Published Melt/Glass Slopes ---
    print("\n[5b] Deng et al. (2020) silicate melt EOS compression check:")
    V2_0 = deng_melt_V(0.0, 1882.0, DENG_FE2)
    V3_0 = deng_melt_V(0.0, 1882.0, DENG_FE3)
    V2_21 = deng_melt_V(21.0, 2172.0, DENG_FE2)
    V3_21 = deng_melt_V(21.0, 2172.0, DENG_FE3)
    print(f"    Deng (2020) melt V(21 GPa, 2172 K)/V(0, 1882 K): Fe2+={V2_21/V2_0:.4f}, Fe3+={V3_21/V3_0:.4f} (Fe3+ more compressible)")
    assert V3_21 / V3_0 < V2_21 / V2_0
    # Published AIMD melt slopes (Rabin 2023; Luo 2024)
    rabin_slope = (269.0 - 235.0) / (11.7 - 1.1)
    rabin_slope_err = math.hypot(33.0, 24.0) / (11.7 - 1.1)
    luo_fe2_slope = (223.4 - 169.0) / 20.0
    luo_fe2_err = math.hypot(0.6, 14.2) / 20.0
    luo_fe3_slope = (394.8 - 245.1) / 50.0
    luo_fe3_err = math.hypot(24.2, 0.6) / 50.0
    print(f"    AIMD melt slopes: Rabin (2023) Fe2+ basalt (1.1->11.7 GPa, 4000 K) = {rabin_slope:+.2f}+/-{rabin_slope_err:.2f} N/m/GPa")
    print(f"                      Luo (2024) pyrolite melt Fe2+ (0->20 GPa) = {luo_fe2_slope:+.2f}+/-{luo_fe2_err:.2f}, Fe3+ (0->50 GPa) = {luo_fe3_slope:+.2f}+/-{luo_fe3_err:.2f} N/m/GPa (2SD)")
    print(f"                      Ni (2022) pyrolite glass (0->30 GPa, 300 K): Fe2+ = +4.65+/-0.39, Fe3+ = -1.18+/-0.55 N/m/GPa")

    # --- CHECK 5c: Derived SLB (2022) Fo90 Peridotite Slope & Parametric Range (Reviewer Request 3) ---
    print("\n[5c] SLB (2022) QHA derivation of Fo90 garnet-peridotite slope & parametric range:")
    # Ambient modal intercept (exact, unrounded)
    cpx_ratio_dft = RABIN21_DI / RABIN21_FO_M1
    cpx_from_fo82 = 197.0 * cpx_ratio_dft
    cpx_from_fo90 = 202.1 * cpx_ratio_dft
    cpx_mid = 0.5 * (cpx_from_fo82 + cpx_from_fo90)
    F_fo90_0 = 0.59 * 90.0 + 149.0  # Nie et al. (2021) Eq. 10 = 202.1 N/m
    F_opx_0 = 177.0                 # Dauphas et al. (2012) via Nie et al. (2021) Table 5
    F_cpx_0 = 185.0                 # Midpoint of Rabin (2021) DFT-scaled 182.9-187.6 N/m
    F_grt_0 = 110.0                 # Nie et al. (2021) Table 3 ambient almandine
    F2s_mp_0 = 0.60 * F_fo90_0 + 0.20 * F_opx_0 + 0.10 * F_cpx_0 + 0.10 * F_grt_0
    print(f"    Ambient modal intercept (60/20/10/10): Ol Fo90={F_fo90_0:.1f}, Opx={F_opx_0:.1f}, "
          f"Cpx={F_cpx_0:.1f} (DFT ratio {cpx_ratio_dft:.4f} -> {cpx_from_fo82:.1f}-{cpx_from_fo90:.1f}, mid {cpx_mid:.1f}), Grt={F_grt_0:.1f} => F2s,0 = {F2s_mp_0:.2f} N/m")
    assert abs(F2s_mp_0 - 186.16) < 1e-12

    # 300 K SLB (2022) quasiharmonic secant slopes over 3.8 -> 21.0 GPa
    def secant_300(fn, F0, name, P1=3.8, P2=21.0):
        p = SLB_MINERALS[name]
        return (fn(P2, 300.0, F0, p) - fn(P1, 300.0, F0, p)) / (P2 - P1)

    def ol_piecewise_slope(fn):
        # Continuous Ol -> Mg-Wad (13.7 GPa) -> Mg-Rw (17.9 GPa) along 3.8-21.0 GPa
        F38  = fn(3.8,  300.0, F_fo90_0, SLB_MINERALS["Forsterite"])
        F137 = fn(13.7, 300.0, F_fo90_0, SLB_MINERALS["Forsterite"])
        F179 = F137 * (fn(17.9, 300.0, 1.0, SLB_MINERALS["Mg-Wadsleyite"]) / fn(13.7, 300.0, 1.0, SLB_MINERALS["Mg-Wadsleyite"]))
        F210 = F179 * (fn(21.0, 300.0, 1.0, SLB_MINERALS["Mg-Ringwoodite"]) / fn(17.9, 300.0, 1.0, SLB_MINERALS["Mg-Ringwoodite"]))
        return (F210 - F38) / (21.0 - 3.8)

    def opx_piecewise_slope(fn):
        # Continuous En -> HP-Clinoenstatite at 8.0 GPa
        F38 = fn(3.8,  300.0, F_opx_0, SLB_MINERALS["Enstatite"])
        F80 = fn(8.0,  300.0, F_opx_0, SLB_MINERALS["Enstatite"])
        F21 = F80 * (fn(21.0, 300.0, 1.0, SLB_MINERALS["HP-Clinoenstatite"]) / fn(8.0, 300.0, 1.0, SLB_MINERALS["HP-Clinoenstatite"]))
        return (F21 - F38) / (21.0 - 3.8)

    s_fo_c, s_ol_pw_c = secant_300(qha_F_const_gamma, F_fo90_0, "Forsterite"), ol_piecewise_slope(qha_F_const_gamma)
    s_en_c, s_opx_pw_c = secant_300(qha_F_const_gamma, F_opx_0, "Enstatite"), opx_piecewise_slope(qha_F_const_gamma)
    s_di_c = secant_300(qha_F_const_gamma, F_cpx_0, "Diopside")
    s_al_c = secant_300(qha_F_const_gamma, F_grt_0, "Almandine")

    s_fo_v, s_ol_pw_v = secant_300(qha_F_var_gamma, F_fo90_0, "Forsterite"), ol_piecewise_slope(qha_F_var_gamma)
    s_en_v, s_opx_pw_v = secant_300(qha_F_var_gamma, F_opx_0, "Enstatite"), opx_piecewise_slope(qha_F_var_gamma)
    s_di_v = secant_300(qha_F_var_gamma, F_cpx_0, "Diopside")
    s_al_v = secant_300(qha_F_var_gamma, F_grt_0, "Almandine")

    # Modal 60/20/10/10 slopes
    F2sp_slb_bench   = 0.60 * s_ol_pw_c + 0.20 * s_en_c     + 0.10 * s_di_c + 0.10 * yk_alm["b"]  # Primary SLB-QHA const-gamma0 + York Grt
    F2sp_slb_c2      = 0.60 * s_ol_pw_c + 0.20 * s_opx_pw_c + 0.10 * s_di_c + 0.10 * yk_alm["b"]  # + En->HP-CEn
    F2sp_slb_notrans = 0.60 * s_fo_c    + 0.20 * s_en_c     + 0.10 * s_di_c + 0.10 * yk_alm["b"]  # No Ol transitions
    F2sp_slb_bulk_c  = 0.60 * s_ol_pw_c + 0.20 * s_en_c     + 0.10 * s_di_c + 0.10 * s_al_c       # All SLB bulk gamma0
    F2sp_slb_varg    = 0.60 * s_ol_pw_v + 0.20 * s_en_v     + 0.10 * s_di_v + 0.10 * yk_alm["b"]  # SLB gamma(V) + York Grt
    F2sp_slb_varg_c2 = 0.60 * s_ol_pw_v + 0.20 * s_opx_pw_v + 0.10 * s_di_v + 0.10 * yk_alm["b"]  # SLB gamma(V) + En->HP-CEn + York Grt
    F2sp_slb_bulk_v  = 0.60 * s_ol_pw_v + 0.20 * s_en_v     + 0.10 * s_di_v + 0.10 * s_al_v       # All SLB bulk gamma(V)
    F2sp_yang_analog = 0.90 * YANG19_FP_SLOPE + 0.10 * yk_alm["b"]                                 # Yang (2019) HS octahedral analog

    print(f"    SLB (2022) 300 K secant slopes (3.8->21.0 GPa, N/m/GPa):")
    print(f"      const-gamma0: Fo={s_fo_c:.3f}, Ol(pw Ol->Wad->Rw)={s_ol_pw_c:.3f}, En={s_en_c:.3f} (En->C2={s_opx_pw_c:.3f}), Di={s_di_c:.3f}, Alm(bulk)={s_al_c:.3f}")
    print(f"      var-gamma(V): Fo={s_fo_v:.3f}, Ol(pw Ol->Wad->Rw)={s_ol_pw_v:.3f}, En={s_en_v:.3f} (En->C2={s_opx_pw_v:.3f}), Di={s_di_v:.3f}, Alm(bulk)={s_al_v:.3f}")
    print(f"    Derived 60/20/10/10 modal slopes F'2s (N/m/GPa):")
    print(f"      All-SLB bulk gamma(V):             {F2sp_slb_bulk_v:.3f}")
    print(f"      SLB gamma(V) + York Grt:           {F2sp_slb_varg:.3f} (with En->C2: {F2sp_slb_varg_c2:.3f})")
    print(f"      All-SLB bulk gamma0:               {F2sp_slb_bulk_c:.3f}")
    print(f"      SLB const-gamma0 + York Grt [BM]:  {F2sp_slb_bench:.3f} (no Ol trans: {F2sp_slb_notrans:.3f}; with En->C2: {F2sp_slb_c2:.3f})")
    print(f"      Yang (2019) HS-fp analog + Grt:    {F2sp_yang_analog:.3f}")
    assert abs(F2sp_slb_bench - 2.518) < 0.005 and abs(F2sp_slb_varg - 2.185) < 0.005 and abs(F2sp_yang_analog - 3.043) < 0.005

    # Parametric amplitude-reduction sweep over F'2s in [2.00, 4.05] at both F'2l = 1.09 and 1.29
    gp_tao_1 = melting_model(1882.0, 0.10, 0.10, 193+1.09*3.8,  362, 149+4.05*3.8,  216+1.56*3.8,  0.05)
    gp_tao_2 = melting_model(2172.0, 0.10, 0.10, 193+1.09*21.0, 362, 149+4.05*21.0, 216+1.56*21.0, 0.05)
    drop_gp_tao = gp_tao_2["d_cl"] - gp_tao_1["d_cl"]
    print(f"    Tao Fa100 baseline (R0=0.10, f=0.10, 3.8->21.0 GPa): {gp_tao_1['d_cl']:.4f}->{gp_tao_2['d_cl']:.4f} (drop={drop_gp_tao:+.5f} permil)")
    print(f"    Parametric Fo90 amplitude reduction (F2s,0={F2s_mp_0:.2f} N/m):")
    sweep_slopes = [
        ("Lower bracket (2.00)", 2.00),
        ("SLB var-g(V) + York Grt", F2sp_slb_varg),
        ("SLB const-g0 + York Grt [BM]", F2sp_slb_bench),
        ("SLB const-g0 + En->C2 + Grt", F2sp_slb_c2),
        ("Prior fixed value (2.80)", 2.80),
        ("Yang (2019) HS-fp analog", F2sp_yang_analog),
        ("Almandine slope (3.43)", 3.43),
        ("Tao Fa100 upper limit (4.05)", 4.05),
    ]
    sweep_out = {}
    for lbl, slp in sweep_slopes:
        row = {}
        for F2lp in (1.09, 1.29):
            m1 = melting_model(1882.0, 0.10, 0.10, 193+F2lp*3.8,  362, F2s_mp_0+slp*3.8,  216+1.56*3.8,  0.05)
            m2 = melting_model(2172.0, 0.10, 0.10, 193+F2lp*21.0, 362, F2s_mp_0+slp*21.0, 216+1.56*21.0, 0.05)
            dr = m2["d_cl"] - m1["d_cl"]
            red = 100.0 * (1.0 - abs(dr) / abs(drop_gp_tao))
            row[F2lp] = (m1["d_cl"], m2["d_cl"], dr, abs(dr) / 17.2, red)
        sweep_out[lbl] = row
        r109, r129 = row[1.09], row[1.29]
        print(f"      {lbl:30s} (F'2s={slp:5.3f}): [1.09] {r109[0]:.4f}->{r109[1]:.4f} ({r109[2]:+.5f}, S_P={r109[3]*1e3:.2f}e-3, -{r109[4]:4.1f}%) | "
              f"[1.29] {r129[0]:.4f}->{r129[1]:.4f} ({r129[2]:+.5f}, S_P={r129[3]*1e3:.2f}e-3, -{r129[4]:4.1f}%)")
    # Assert range bounds match Reviewer Request 3 check (57% to 18% at 1.29; 54% to 15% at 1.09)
    assert abs(sweep_out["Lower bracket (2.00)"][1.29][4] - 56.9) < 0.15
    assert abs(sweep_out["Tao Fa100 upper limit (4.05)"][1.29][4] - 17.8) < 0.15
    assert abs(sweep_out["Lower bracket (2.00)"][1.09][4] - 53.9) < 0.15
    assert abs(sweep_out["Tao Fa100 upper limit (4.05)"][1.09][4] - 14.8) < 0.15
    assert abs(sweep_out["SLB const-g0 + York Grt [BM]"][1.09][4] - 44.0) < 0.15
    assert abs(sweep_out["SLB const-g0 + York Grt [BM]"][1.29][4] - 47.0) < 0.15

    # --- CHECK 5c-ii: Direct Integration of High-T AIMD Melt & Pyrolite-Glass Slopes (Upgrade 1) ---
    print("\n[5c-ii] High-T AIMD melt (Luo 2024; Rabin 2023) & 300 K pyrolite-glass (Ni 2022) trajectories:")
    luo_s20_1sd, luo_s220_1sd = LUO24_FE2_0_2SD / 2.0, LUO24_FE2_20_2SD / 2.0
    luo_s30_1sd, luo_s350_1sd = LUO24_FE3_0_2SD / 2.0, LUO24_FE3_50_2SD / 2.0
    luo_b2 = (LUO24_FE2_20 - LUO24_FE2_0) / 20.0
    luo_sb2_1sd = math.hypot(luo_s220_1sd, luo_s20_1sd) / 20.0
    luo_b3 = (LUO24_FE3_50 - LUO24_FE3_0) / 50.0
    luo_sb3_1sd = math.hypot(luo_s350_1sd, luo_s30_1sd) / 50.0
    ni_sb2_1sd, ni_sb3_1sd = NI22_A2_2SD / 2.0, NI22_B2_2SD / 2.0
    rab_b2 = (RABIN23_F2 - RABIN23_F1) / (RABIN23_P2 - RABIN23_P1)
    rab_sb2_1se = math.hypot(RABIN23_F2_2SE, RABIN23_F1_2SE) / (2.0 * (RABIN23_P2 - RABIN23_P1))

    def _eval_aimd_suite(label, P1, T1, P2, T2, R0, F2s0, F2sp, d0, sig_src, tao_ref_drop):
        c1, c2 = 4284.0 / (T1**2), 4284.0 / (T2**2)
        _, _, w2, w3l, _ = dauphas_weights(0.10, R0, 1.0, 4.5)
        a2l, a3l = w2 - w3l, w3l
        dD_db2 = a2l * (c2 * P2 - c1 * P1)
        dD_db3 = a3l * (c2 * P2 - c1 * P1)
        # Exact 2-point correlated endpoint error propagation for full Luo (2024) pyrolite melt
        sig_luo_full_1sd = math.sqrt(
            (a2l * (c2 * (1.0 - P2 / 20.0) - c1 * (1.0 - P1 / 20.0)) * luo_s20_1sd)**2
            + (a2l * (c2 * (P2 / 20.0) - c1 * (P1 / 20.0)) * luo_s220_1sd)**2
            + (a3l * (c2 * (1.0 - P2 / 50.0) - c1 * (1.0 - P1 / 50.0)) * luo_s30_1sd)**2
            + (a3l * (c2 * (P2 / 50.0) - c1 * (P1 / 50.0)) * luo_s350_1sd)**2
        )
        variants = [
            ("Tao_glass",    193.0,       1.09,    362.0,       0.0,     0.0,         0.0,         None),
            ("Luo24_slopes", 193.0,       luo_b2,  362.0,       luo_b3,  luo_sb2_1sd, luo_sb3_1sd, None),
            ("Luo24_full",   LUO24_FE2_0, luo_b2,  LUO24_FE3_0, luo_b3,  luo_sb2_1sd, luo_sb3_1sd, sig_luo_full_1sd),
            ("Ni22_slopes",  193.0,       NI22_A2, 362.0,       NI22_B2, ni_sb2_1sd,  ni_sb3_1sd,  None),
            ("Ni22_full",    NI22_A1,     NI22_A2, NI22_B1,     NI22_B2, ni_sb2_1sd,  ni_sb3_1sd,  None),
            ("Rabin23_AIMD", 193.0,       rab_b2,  362.0,       0.0,     rab_sb2_1se, 0.0,         None),
        ]
        out = {}
        print(f"    [{label}] (P={P1}->{P2} GPa, R0={R0}, F2s={F2s0:.2f}+{F2sp:.3f}P):")
        for key, f20, b2, f30, b3, sb2, sb3, sig_ov in variants:
            m1 = melting_model(T1, 0.10, R0, f20 + b2 * P1, f30 + b3 * P1, F2s0 + F2sp * P1, 216 + 1.56 * P1, d0)
            m2 = melting_model(T2, 0.10, R0, f20 + b2 * P2, f30 + b3 * P2, F2s0 + F2sp * P2, 216 + 1.56 * P2, d0)
            dr = m2["d_cl"] - m1["d_cl"]
            sig1 = sig_ov if sig_ov is not None else math.hypot(dD_db2 * sb2, dD_db3 * sb3)
            sp = dr / (P2 - P1)
            sig_sp = sig1 / (P2 - P1)
            z = dr / sig1 if sig1 > 0 else float("nan")
            red_tao = 100.0 * (1.0 - (-dr) / abs(tao_ref_drop))
            sigP_as = math.hypot(0.015, sig_src) / abs(sp)
            out[key] = dict(d1=m1["d_cl"], d2=m2["d_cl"], drop=dr, sig1=sig1, sp=sp, sig_sp=sig_sp, z=z, red_tao=red_tao, sigP_as=sigP_as)
            print(f"      {key:13s}: {m1['d_cl']:.4f}->{m2['d_cl']:.4f} | drop={dr:+.5f}+/-{sig1:.5f} (1SD) | "
                  f"S_P={sp*1e3:+.2f}+/-{sig_sp*1e3:.2f}e-3 | z={z:+.2f} | redVsTao={red_tao:+5.1f}% | Anal+Src={sigP_as:5.1f} GPa")
        return out

    drop_gp_tao_036 = (melting_model(2172.0, 0.10, 0.036, 193+1.09*21.0, 362, 149+4.05*21.0, 216+1.56*21.0, 0.05)["d_cl"]
                       - melting_model(1882.0, 0.10, 0.036, 193+1.09*3.8, 362, 149+4.05*3.8, 216+1.56*3.8, 0.05)["d_cl"])
    drop_gp_tao_25  = (melting_model(2172.0, 0.10, 0.25,  193+1.09*21.0, 362, 149+4.05*21.0, 216+1.56*21.0, 0.05)["d_cl"]
                       - melting_model(1882.0, 0.10, 0.25,  193+1.09*3.8, 362, 149+4.05*3.8, 216+1.56*3.8, 0.05)["d_cl"])
    drop_ec_tao_136 = (melting_model(2187.0, 0.10, 0.136, 193+1.09*22.6, 362, 101+3.43*22.6, 216+1.56*22.6, 0.15)["d_cl"]
                       - melting_model(1943.0, 0.10, 0.136, 193+1.09*8.5, 362, 101+3.43*8.5, 216+1.56*8.5, 0.15)["d_cl"])
    drop_ec_tao_30  = (melting_model(2187.0, 0.10, 0.30,  193+1.09*22.6, 362, 101+3.43*22.6, 216+1.56*22.6, 0.15)["d_cl"]
                       - melting_model(1943.0, 0.10, 0.30,  193+1.09*8.5, 362, 101+3.43*8.5, 216+1.56*8.5, 0.15)["d_cl"])

    aimd_gp_pm  = _eval_aimd_suite("GP Fo90 SLB-QHA PM", 3.8, 1882.0, 21.0, 2172.0, 0.036, F2s_mp_0, F2sp_slb_bench,   0.05, 0.020, drop_gp_tao_036)
    aimd_gp_ox  = _eval_aimd_suite("GP Fo90 SLB-QHA Ox", 3.8, 1882.0, 21.0, 2172.0, 0.10,  F2s_mp_0, F2sp_slb_bench,   0.05, 0.020, drop_gp_tao)
    aimd_gp_hi  = _eval_aimd_suite("GP Fo90 SLB-QHA Hi", 3.8, 1882.0, 21.0, 2172.0, 0.25,  F2s_mp_0, F2sp_slb_bench,   0.05, 0.020, drop_gp_tao_25)
    aimd_gp_yng = _eval_aimd_suite("GP Fo90 Yang19 Ox",  3.8, 1882.0, 21.0, 2172.0, 0.10,  F2s_mp_0, F2sp_yang_analog, 0.05, 0.020, drop_gp_tao)
    aimd_gp_fa  = _eval_aimd_suite("GP Tao Fa100 Ox",    3.8, 1882.0, 21.0, 2172.0, 0.10,  149.0,    4.05,             0.05, 0.020, drop_gp_tao)
    aimd_ec_mb  = _eval_aimd_suite("Eclogite MORB",      8.5, 1943.0, 22.6, 2187.0, 0.136, 101.0,    3.43,             0.15, 0.050, drop_ec_tao_136)
    aimd_ec_ox  = _eval_aimd_suite("Eclogite Ox",        8.5, 1943.0, 22.6, 2187.0, 0.30,  101.0,    3.43,             0.15, 0.050, drop_ec_tao_30)

    # Assertions for Upgrade 1 key cancellation & sign-reversal discoveries
    assert abs(aimd_gp_pm["Luo24_slopes"]["drop"] + 0.00384) < 1e-4 and abs(aimd_gp_pm["Luo24_slopes"]["z"]) < 1.0
    assert aimd_gp_pm["Luo24_full"]["drop"] > 0.0060 and aimd_gp_pm["Ni22_slopes"]["drop"] > 0.0124
    assert abs(aimd_gp_ox["Luo24_slopes"]["drop"] + 0.00954) < 1e-4 and abs(aimd_gp_ox["Luo24_slopes"]["sig1"] - 0.00361) < 1e-4
    assert abs(aimd_gp_ox["Luo24_slopes"]["sigP_as"] - 45.1) < 0.2
    assert aimd_gp_ox["Luo24_full"]["drop"] > 0.0042 and aimd_gp_ox["Ni22_full"]["drop"] > 0.0085
    assert abs(aimd_gp_ox["Ni22_slopes"]["drop"] + 0.00600) < 1e-4
    assert abs(aimd_gp_yng["Luo24_slopes"]["drop"] + 0.01610) < 1e-4
    assert abs(aimd_gp_fa["Luo24_slopes"]["drop"] + 0.03832) < 1e-4
    assert abs(aimd_ec_mb["Luo24_slopes"]["drop"] + 0.03476) < 1e-4 and abs(aimd_ec_mb["Luo24_slopes"]["sigP_as"] - 21.2) < 0.2
    assert abs(aimd_ec_ox["Luo24_slopes"]["drop"] + 0.03642) < 1e-4

    # --- CHECK 5d: Variable K3(P,T,fO2) Sensitivity ---
    print("\n[5d] Variable K3(P,T,fO2) sensitivity (eclogite):")
    ec_k15_fixR0 = melting_model(1943.0, 0.10, 0.20, 193+1.09*8.5, 362, 101+3.43*8.5, 216+1.56*8.5, 0.15, 1.0, 1.5)
    X3l_ec = melting_model(2071.0, 0.10, 0.136, 193+1.09*14.9, 362, 101+3.43*14.9, 216+1.56*14.9, 0.15)["fe3_cl"]
    R_cl_ec = X3l_ec / (1.0 - X3l_ec)
    R0_k10 = R_cl_ec
    ec_149_k45 = melting_model(2071.0, 0.10, 0.136,  193+1.09*14.9, 362, 101+3.43*14.9, 216+1.56*14.9, 0.15, 1.0, 4.5)
    ec_149_k10 = melting_model(2071.0, 0.10, R0_k10, 193+1.09*14.9, 362, 101+3.43*14.9, 216+1.56*14.9, 0.15, 1.0, 1.0)
    print(f"    K3=4.5->1.5 at fixed R0=0.20 (8.5 GPa eclogite): d57 shift = {ec_k15_fixR0['d_cl']-ec_tao_109_1['d_cl']:+.4f} permil, Fe3+/SFe: {ec_tao_109_1['fe3_cl']:.3f}->{ec_k15_fixR0['fe3_cl']:.3f}")
    print(f"    K3=4.5->1.0 at fixed melt Fe3+/SFe={X3l_ec:.4f} (14.9 GPa eclogite): d57 shift = {ec_149_k10['d_cl']-ec_149_k45['d_cl']:+.4f} permil, R0: 0.136->{R0_k10:.3f} ({R0_k10/0.136:.2f}x)")
    assert abs((ec_k15_fixR0["d_cl"] - ec_tao_109_1["d_cl"]) + 0.0338) < 1e-4
    assert abs((ec_149_k10["d_cl"] - ec_149_k45["d_cl"]) + 0.0176) < 1e-4

    # --- CHECK 5d-ii: Continuous K3(P,T,fO2) Along the Katsura Mantle Adiabat (Upgrade 2) ---
    print("\n[5d-ii] Continuous K3(P,T,fO2) along the Katsura adiabat (extrapolated above 1.3-2.0 GPa, 1230 C):")
    T_qfm_fit = np.linspace(1100.0, 1420.0, 321)
    y_qfm_fit = np.array([oneill1987_qfm_poly(t) for t in T_qfm_fit])
    A_qfm, B_qfm = np.polyfit(1.0 / T_qfm_fit, y_qfm_fit, 1)
    max_err_qfm = float(np.max(np.abs((A_qfm / T_qfm_fit + B_qfm) - y_qfm_fit)))
    C_qfm_P = (HP11_QFM_DV0 * 1e9) / (R_GAS * math.log(10.0))
    print(f"    O'Neill (1987) QFM 1/T linearization (1100-1420 K): log10(fO2) = {A_qfm:.1f}/T + {B_qfm:.3f} (max err={max_err_qfm:.4f} log units)")
    print(f"    HP11 ds62 Delta_V0(3fa+O2=2mt+3q) = {HP11_QFM_DV0*1e6:+.2f} cm^3/mol => P-term = +{C_qfm_P:.2f}*P(GPa)/T")
    assert max_err_qfm < 0.01 and abs(HP11_QFM_DV0 * 1e6 - 18.18) < 0.01 and abs(C_qfm_P - 949.61) < 0.1

    def log10_fO2_qfm(T, P_GPa=0.0, dQFM=0.0):
        return A_qfm / T + B_qfm + C_qfm_P * P_GPa / T + dQFM

    # Zero-crossing diagnostic of linear Holycross & Cottrell (2023) Eq. (1)
    T_zeros_1bar = {}
    for dQFM in (-1.0, 0.0, +1.0):
        Tz_1b = optimize.brentq(lambda T: D_grt_hc23_linear(T, log10_fO2_qfm(T, 0.0, dQFM)), 1200.0, 2200.0)
        Tz_85 = optimize.brentq(lambda T: D_grt_hc23_linear(T, log10_fO2_qfm(T, 8.5, dQFM)), 1200.0, 2200.0)
        T_zeros_1bar[dQFM] = Tz_1b
        print(f"    H&C23 linear D_grt = 0 at dQFM={dQFM:+.0f}: T_zero(1 bar)={Tz_1b:.1f} K, T_zero(8.5 GPa)={Tz_85:.1f} K (< adiabat min 1882 K)")
        assert Tz_1b < 1882.0 and Tz_85 < 1882.0
    assert abs(T_zeros_1bar[0.0] - 1729.8) < 0.5

    # Positive van 't Hoff re-parameterization matched to H&C23 over 1323-1523 K, dQFM in [-1, +1]
    X_vh, y_vh = [], []
    for T_c in np.linspace(1323.15, 1523.15, 41):
        for dq_c in np.linspace(-1.0, 1.0, 21):
            lf = log10_fO2_qfm(T_c, 0.0, dq_c)
            X_vh.append([1.0, 1000.0 / T_c, lf])
            y_vh.append(math.log(D_grt_hc23_linear(T_c, lf)))
    X_vh, y_vh = np.array(X_vh), np.array(y_vh)
    coef_vh, *_ = np.linalg.lstsq(X_vh, y_vh, rcond=None)
    rms_vh = float(np.sqrt(np.mean((X_vh @ coef_vh - y_vh)**2)))
    print(f"    Positive van 't Hoff fit (1323-1523 K, dQFM in [-1,+1]): ln(D_grt) = {coef_vh[0]:.4f} + {coef_vh[1]:.4f}*(1000/T) + {coef_vh[2]:.4f}*log10(fO2) (RMS={rms_vh:.4f})")
    assert rms_vh < 0.03

    def D_grt_vh(T, logfO2):
        return math.exp(coef_vh[0] + coef_vh[1] * (1000.0 / T) + coef_vh[2] * logfO2)

    D_CPX = 0.56
    ec_tao_drop_20 = ec_tao_109_2["d_cl"] - ec_tao_109_1["d_cl"]

    def _eval_ec_k3_path(label, k3_fn):
        P1, T1 = EC_ADIABAT_PT[0]
        P2, T2 = EC_ADIABAT_PT[-1]
        k1, k2 = k3_fn(P1, T1), k3_fn(P2, T2)
        m1 = melting_model(T1, 0.10, 0.20, 193+1.09*P1, 362, 101+3.43*P1, 216+1.56*P1, 0.15, 1.0, k1)
        m2 = melting_model(T2, 0.10, 0.20, 193+1.09*P2, 362, 101+3.43*P2, 216+1.56*P2, 0.15, 1.0, k2)
        m2_c = melting_model(T2, 0.10, 0.20, 193+1.09*P2, 362, 101+3.43*P2, 216+1.56*P2, 0.15, 1.0, k1)
        dr = m2["d_cl"] - m1["d_cl"]
        dr_c = m2_c["d_cl"] - m1["d_cl"]
        sp = dr / (P2 - P1)
        vs_const = 100.0 * (abs(dr) / abs(dr_c) - 1.0)
        vs_tao = 100.0 * (abs(dr) / abs(ec_tao_drop_20) - 1.0)
        print(f"    Ecl {label:34s}: K3={k1:.2f}->{k2:.2f} | drop={dr:+.5f} (const={dr_c:+.5f}) | "
              f"S_P={sp*1e3:+.2f}e-3 | vsConst={vs_const:+5.1f}% | vsTao={vs_tao:+5.1f}%")
        return dict(k1=k1, k2=k2, drop=dr, drop_c=dr_c, sp=sp, vs_const=vs_const, vs_tao=vs_tao)

    k3_ec_fix = {}
    k3_ec_mod = {}
    for dq in (-1.0, 0.0, +1.0):
        k3_ec_fix[dq] = _eval_ec_k3_path(
            f"Fixed 50/50 (1-bar QFM{dq:+.0f})",
            lambda P, T, dq=dq: 1.0 / (0.5 * D_grt_vh(T, log10_fO2_qfm(T, 0.0, dq)) + 0.5 * D_CPX),
        )
    for dq in (-1.0, 0.0, +1.0):
        k3_ec_mod[dq] = _eval_ec_k3_path(
            f"Modal 50->100% grt (1-bar QFM{dq:+.0f})",
            lambda P, T, dq=dq: 1.0 / ((0.5 + 0.5 * (P - 8.5) / 14.1) * D_grt_vh(T, log10_fO2_qfm(T, 0.0, dq))
                                       + (0.5 - 0.5 * (P - 8.5) / 14.1) * D_CPX),
        )
    k3_ec_pcorr = _eval_ec_k3_path(
        "Modal 50->100% grt (P-corr QFM+0)",
        lambda P, T: 1.0 / ((0.5 + 0.5 * (P - 8.5) / 14.1) * D_grt_vh(T, log10_fO2_qfm(T, P, 0.0))
                            + (0.5 - 0.5 * (P - 8.5) / 14.1) * D_CPX),
    )
    k3_ec_d10 = _eval_ec_k3_path(
        "Modal 50->100% grt (cal D_grt=1.0)",
        lambda P, T: 1.0 / ((0.5 + 0.5 * (P - 8.5) / 14.1) * 1.0 + (0.5 - 0.5 * (P - 8.5) / 14.1) * D_CPX),
    )
    k3_ec_d15 = _eval_ec_k3_path(
        "Modal 50->100% grt (cal D_grt=1.5)",
        lambda P, T: 1.0 / ((0.5 + 0.5 * (P - 8.5) / 14.1) * 1.5 + (0.5 - 0.5 * (P - 8.5) / 14.1) * D_CPX),
    )
    assert abs(k3_ec_fix[0.0]["vs_const"] + 7.0) < 0.2 and abs(k3_ec_fix[0.0]["vs_tao"] + 18.6) < 0.2
    assert abs(k3_ec_mod[0.0]["vs_const"] + 24.0) < 0.2 and abs(k3_ec_mod[0.0]["vs_tao"] + 33.5) < 0.2
    assert abs(k3_ec_pcorr["vs_const"] + 52.3) < 0.3 and abs(k3_ec_d10["vs_const"] - 9.2) < 0.2 and abs(k3_ec_d15["vs_const"] - 11.9) < 0.2

    # GP Fo90 SLB-QHA zero-free-parameter garnet+cpx Fe3+ host check (D_ol = D_opx = 0)
    drop_gp_slb_10 = sweep_out["SLB const-g0 + York Grt [BM]"][1.09][2]
    def _eval_gp_k3_path(label, k3_fn):
        P1, T1 = GP_ADIABAT_PT[0]
        P2, T2 = GP_ADIABAT_PT[-1]
        k1, k2 = k3_fn(P1, T1), k3_fn(P2, T2)
        m1 = melting_model(T1, 0.10, 0.10, 193+1.09*P1, 362, F2s_mp_0+F2sp_slb_bench*P1, 216+1.56*P1, 0.05, 1.0, k1)
        m2 = melting_model(T2, 0.10, 0.10, 193+1.09*P2, 362, F2s_mp_0+F2sp_slb_bench*P2, 216+1.56*P2, 0.05, 1.0, k2)
        m2_c = melting_model(T2, 0.10, 0.10, 193+1.09*P2, 362, F2s_mp_0+F2sp_slb_bench*P2, 216+1.56*P2, 0.05, 1.0, k1)
        dr, dr_c = m2["d_cl"] - m1["d_cl"], m2_c["d_cl"] - m1["d_cl"]
        vs_const = 100.0 * (abs(dr) / abs(dr_c) - 1.0)
        vs_k45 = 100.0 * (abs(dr) / abs(drop_gp_slb_10) - 1.0)
        print(f"    GP  {label:34s}: K3={k1:.2f}->{k2:.2f} | drop={dr:+.5f} (const={dr_c:+.5f}) | "
              f"S_P={dr/17.2*1e3:+.2f}e-3 | vsConst={vs_const:+5.1f}% | vsK45={vs_k45:+5.1f}%")
        return dict(k1=k1, k2=k2, drop=dr, vs_const=vs_const, vs_k45=vs_k45)

    k3_gp_vh  = _eval_gp_k3_path("Modal 10->25%grt,10->0%cpx (QFM+0)",
                                 lambda P, T: 1.0 / ((0.10 + 0.15 * (P - 3.8) / 17.2) * D_grt_vh(T, log10_fO2_qfm(T, 0.0, 0.0))
                                                     + (0.10 - 0.10 * (P - 3.8) / 17.2) * D_CPX))
    k3_gp_cal = _eval_gp_k3_path("Modal 10->25%grt,10->0%cpx (Dg=1.2)",
                                 lambda P, T: 1.0 / ((0.10 + 0.15 * (P - 3.8) / 17.2) * 1.2
                                                     + (0.10 - 0.10 * (P - 3.8) / 17.2) * D_CPX))
    assert abs(k3_gp_vh["vs_const"] + 11.4) < 0.2 and abs(k3_gp_cal["vs_const"] - 25.9) < 0.2

    # --- CHECK 6: Propagated Barometric Uncertainty Budget & Joint Targets (Reviewer Request 2) ---
    print("\n[6] Propagated single-sample barometric uncertainty estimates & joint targets for sigma_P <= 3.0 GPa:")
    cov_alm  = np.array([[yk_alm["sa"]**2,  yk_alm["cov_ab"]],  [yk_alm["cov_ab"],  yk_alm["sb"]**2]])
    cov_and3 = np.array([[yk_and3["sa"]**2, yk_and3["cov_ab"]], [yk_and3["cov_ab"], yk_and3["sb"]**2]])
    cov_bas3 = np.array([[yk_bas3["sa"]**2, yk_bas3["cov_ab"]], [yk_bas3["cov_ab"], yk_bas3["sb"]**2]])
    cov_ol_opt = np.array([[10.0**2, 0.0], [0.0, yk_alm["sb"]**2]])

    def barometric_budget(name, P1, T1, P2, T2, Pm, Tm, f, R0,
                          F2l0, F2lp, F2s0, F2sp, d0, cov_2s, sig_src, target_sigP=3.0):
        m1 = melting_model(T1, f, R0, F2l0+F2lp*P1, 362, F2s0+F2sp*P1, 216+1.56*P1, d0)
        m2 = melting_model(T2, f, R0, F2l0+F2lp*P2, 362, F2s0+F2sp*P2, 216+1.56*P2, d0)
        mm = melting_model(Tm, f, R0, F2l0+F2lp*Pm, 362, F2s0+F2sp*Pm, 216+1.56*Pm, d0)
        sens = abs(m2["d_cl"] - m1["d_cl"]) / (P2 - P1)
        cTm = 4284.0 / (Tm**2)
        v = np.array([1.0, Pm])
        sig_nrixs = cTm * math.sqrt(
            (mm["alpha_2l"]**2) * float(v @ cov_bas3 @ v) +
            (mm["alpha_2s"]**2) * float(v @ cov_2s @ v) +
            (mm["alpha_3s"]**2) * float(v @ cov_and3 @ v)
        )
        sig_anal = 0.015
        sig_mg = cTm * abs(mm["w2"]) * 25.0
        sig_f3lp = cTm * abs(mm["alpha_3l"]) * (1.5 * Pm)

        sig_P_nrixs   = sig_nrixs / sens
        sig_P_anal    = sig_anal / sens
        sig_P_src     = sig_src / sens
        sig_P_analsrc = math.hypot(sig_anal, sig_src) / sens
        sig_P_cal     = math.sqrt(sig_nrixs**2 + sig_anal**2 + sig_mg**2 + sig_f3lp**2) / sens
        sig_P_tot     = math.sqrt(sig_nrixs**2 + sig_anal**2 + sig_src**2 + sig_mg**2 + sig_f3lp**2) / sens

        # Total combined delta57Fe budget for sigma_P <= target_sigP
        d57_tot_req = target_sigP * sens
        # Marginal (necessary-only, if all other 4 components vanished) single-parameter caps
        dF_mg_marg  = d57_tot_req / (cTm * abs(mm["w2"]))
        dF3lp_marg  = d57_tot_req / (cTm * abs(mm["alpha_3l"]) * Pm)

        # Joint 5-way equal-variance allocation: each of the 5 independent components <= target_sigP / sqrt(5)
        d57_each = d57_tot_req / math.sqrt(5.0)
        sig_src_joint = d57_each
        src_red_factor = sig_src / sig_src_joint
        N_anal_joint = math.ceil((sig_anal / d57_each)**2)
        nrixs_red_factor = sig_nrixs / d57_each
        dF_mg_joint = d57_each / (cTm * abs(mm["w2"]))
        dF3lp_joint = d57_each / (cTm * abs(mm["alpha_3l"]) * Pm)

        # Verify joint sufficiency: plugging all 5 targets back gives sigma_P <= target_sigP
        sig_check = math.sqrt(
            (sig_nrixs / nrixs_red_factor)**2 +
            (sig_anal / math.sqrt(N_anal_joint))**2 +
            sig_src_joint**2 +
            (cTm * abs(mm["w2"]) * dF_mg_joint)**2 +
            (cTm * abs(mm["alpha_3l"]) * Pm * dF3lp_joint)**2
        ) / sens
        assert sig_check <= target_sigP + 1e-12

        # Relative differential barometry between two suites sharing an identical homogeneous source (sig_src = 0)
        c1, c2 = 4284.0 / (T1**2), 4284.0 / (T2**2)
        u_diff = np.array([c2 - c1, c2 * P2 - c1 * P1])
        sig_nrixs_diff = math.sqrt(
            (mm["alpha_2l"]**2) * float(u_diff @ cov_bas3 @ u_diff) +
            (mm["alpha_2s"]**2) * float(u_diff @ cov_2s @ u_diff) +
            (mm["alpha_3s"]**2) * float(u_diff @ cov_and3 @ u_diff)
        )
        sig_mg_diff = abs(mm["w2"] * (c2 - c1)) * 25.0
        sig_f3lp_diff = abs(mm["alpha_3l"] * (c2 * P2 - c1 * P1)) * 1.5
        sig_dP_rel_N1  = math.sqrt(sig_nrixs_diff**2 + 2.0 * sig_anal**2 + sig_mg_diff**2 + sig_f3lp_diff**2) / sens
        sig_dP_rel_N10 = math.sqrt(sig_nrixs_diff**2 + (2.0 / 10.0) * sig_anal**2 + sig_mg_diff**2 + sig_f3lp_diff**2) / sens

        # Joint 4-way equal-variance allocation for relative differential barometry (sigma_DeltaP <= 3.0 GPa, sig_src=0)
        d57_rel_each = d57_tot_req / math.sqrt(4.0)  # 1.50 GPa each
        N_rel_joint = math.ceil(2.0 * (sig_anal / d57_rel_each)**2)
        nrixs_rel_factor = sig_nrixs_diff / d57_rel_each
        dF_mg_rel_joint = d57_rel_each / abs(mm["w2"] * (c2 - c1))
        dF3lp_rel_joint = d57_rel_each / abs(mm["alpha_3l"] * (c2 * P2 - c1 * P1))
        sig_rel_check = math.sqrt(
            (sig_nrixs_diff / nrixs_rel_factor)**2 +
            (2.0 / N_rel_joint) * sig_anal**2 +
            (abs(mm["w2"] * (c2 - c1)) * dF_mg_rel_joint)**2 +
            (abs(mm["alpha_3l"] * (c2 * P2 - c1 * P1)) * dF3lp_rel_joint)**2
        ) / sens
        assert sig_rel_check <= target_sigP + 1e-12

        print(f"    {name:35s} | S_P={sens*1e3:.2f}e-3 | "
              f"NRIXS={sig_P_nrixs:4.1f}, Anal+Src={sig_P_analsrc:4.1f} (Src={sig_P_src:4.1f}), Cal+Anal={sig_P_cal:4.1f}, Tot={sig_P_tot:4.1f} GPa")
        print(f"       Budget(<=3 GPa): tot<={d57_tot_req:.4f} | Marg: dF<={dF_mg_marg:4.1f}, F'3l<={dF3lp_marg:4.2f} | "
              f"5-way joint (<=1.34 GPa ea): src<={sig_src_joint:.4f} ({src_red_factor:.1f}x), N>={N_anal_joint:2d}, NRIXS/{nrixs_red_factor:.1f}x, dF<={dF_mg_joint:4.1f}, F'3l<={dF3lp_joint:4.2f}")
        print(f"       Rel diff (src=0): sig_dP(N=1)={sig_dP_rel_N1:4.1f}, (N=10)={sig_dP_rel_N10:4.1f} GPa | "
              f"4-way joint (<=1.50 GPa ea): N>={N_rel_joint:2d}/suite, NRIXS/{nrixs_rel_factor:.1f}x, dF<={dF_mg_rel_joint:4.1f}, F'3l<={dF3lp_rel_joint:4.2f}")
        return dict(
            sens=sens, sig_P_nrixs=sig_P_nrixs, sig_P_analsrc=sig_P_analsrc,
            sig_P_cal=sig_P_cal, sig_P_tot=sig_P_tot,
            d57_tot_req=d57_tot_req, dF_mg_marg=dF_mg_marg, dF3lp_marg=dF3lp_marg,
            sig_src_joint=sig_src_joint, src_red_factor=src_red_factor,
            N_anal_joint=N_anal_joint, nrixs_red_factor=nrixs_red_factor,
            dF_mg_joint=dF_mg_joint, dF3lp_joint=dF3lp_joint,
            sig_dP_rel_N1=sig_dP_rel_N1, sig_dP_rel_N10=sig_dP_rel_N10,
            N_rel_joint=N_rel_joint, nrixs_rel_factor=nrixs_rel_factor,
            dF_mg_rel_joint=dF_mg_rel_joint, dF3lp_rel_joint=dF3lp_rel_joint,
        )

    # Primary 5 cases (all at consistent F'2l = 1.09, with Fo90 using SLB-QHA benchmark F'2s = 2.518)
    b_gp_pm  = barometric_budget("GP Tao Fa100 (R0=0.036, 1.09)",      3.8, 1882, 21.0, 2172, 12.6, 1988, 0.10, 0.036, 193, 1.09, 149.0,    4.05,           0.05, cov_ol_opt, 0.020)
    b_gp_ox  = barometric_budget("GP Tao Fa100 (R0=0.10,  1.09)",      3.8, 1882, 21.0, 2172, 12.6, 1988, 0.10, 0.10,  193, 1.09, 149.0,    4.05,           0.05, cov_ol_opt, 0.020)
    b_gp_slb = barometric_budget("GP Fo90 SLB-QHA (2.52, 1.09) [BM]",  3.8, 1882, 21.0, 2172, 12.6, 1988, 0.10, 0.10,  193, 1.09, F2s_mp_0, F2sp_slb_bench, 0.05, cov_ol_opt, 0.020)
    b_ec_mb  = barometric_budget("Eclogite Tao (R0=0.136, 1.09)",      8.5, 1943, 22.6, 2187, 14.9, 2071, 0.10, 0.136, 193, 1.09, 101.0,    3.43,           0.15, cov_alm,    0.050)
    b_ec_ox  = barometric_budget("Eclogite Tao (R0=0.30,  1.09)",      8.5, 1943, 22.6, 2187, 14.9, 2071, 0.10, 0.30,  193, 1.09, 101.0,    3.43,           0.15, cov_alm,    0.050)
    print("    --- Fo90 slope & glass-slope sensitivity rows ---")
    b_gp_lo  = barometric_budget("GP Fo90 lower (2.00, 1.09)",         3.8, 1882, 21.0, 2172, 12.6, 1988, 0.10, 0.10,  193, 1.09, F2s_mp_0, 2.00,           0.05, cov_ol_opt, 0.020)
    b_gp_hi  = barometric_budget("GP Fo90 upper (4.05, 1.09)",         3.8, 1882, 21.0, 2172, 12.6, 1988, 0.10, 0.10,  193, 1.09, F2s_mp_0, 4.05,           0.05, cov_ol_opt, 0.020)
    b_gp_129 = barometric_budget("GP Fo90 SLB-QHA (2.52, 1.29)",       3.8, 1882, 21.0, 2172, 12.6, 1988, 0.10, 0.10,  193, 1.29, F2s_mp_0, F2sp_slb_bench, 0.05, cov_ol_opt, 0.020)

    assert b_gp_ox["sig_P_tot"] > 10.0
    assert b_gp_slb["sig_P_tot"] > 17.2   # exceeds full 3.8-21.0 GPa span
    assert b_ec_mb["sig_P_tot"] > 14.1    # exceeds full 8.5-22.6 GPa span
    assert b_gp_lo["sig_P_tot"] > 22.0 and b_gp_hi["sig_P_tot"] > 12.0

    # --- CHECK 7: Midpoint & Relative Monte Carlo Validation (N=50,000, seed=20260227) ---
    print("\n[7] Monte Carlo cross-check (N=50,000, seed=20260227, midpoint + relative common-source):")
    rng = np.random.default_rng(20260227)
    N = 50000
    s_alm = rng.multivariate_normal([yk_alm["a"], yk_alm["b"]], cov_alm, size=N)
    s_and = rng.multivariate_normal([yk_and3["a"], yk_and3["b"]], cov_and3, size=N)
    s_bas = rng.multivariate_normal([193.0, yk_bas3["b"]], cov_bas3, size=N)

    # Eclogite R0=0.136: 8.5, 14.9 (midpoint), 22.6 GPa
    _, _, w2, w3l, w3s = dauphas_weights(0.10, 0.136, 1.0, 4.5)
    a2l, a3l, a2s, a3s = w2 - w3l, w3l, -w2 - w3s, w3s
    c1, cm, c2 = 4284.0 / 1943.0**2, 4284.0 / 2071.0**2, 4284.0 / 2187.0**2
    dF_mg = rng.normal(0.0, 25.0, size=N)
    b3l = rng.normal(0.0, 1.5, size=N)
    d1 = 0.15 + c1 * (a2l*(s_bas[:,0]+s_bas[:,1]*8.5)  + a3l*(362+b3l*8.5)  + a2s*(s_alm[:,0]+s_alm[:,1]*8.5)  + a3s*(s_and[:,0]+s_and[:,1]*8.5)  + w2*dF_mg)
    dm = 0.15 + cm * (a2l*(s_bas[:,0]+s_bas[:,1]*14.9) + a3l*(362+b3l*14.9) + a2s*(s_alm[:,0]+s_alm[:,1]*14.9) + a3s*(s_and[:,0]+s_and[:,1]*14.9) + w2*dF_mg)
    d2 = 0.15 + c2 * (a2l*(s_bas[:,0]+s_bas[:,1]*22.6) + a3l*(362+b3l*22.6) + a2s*(s_alm[:,0]+s_alm[:,1]*22.6) + a3s*(s_and[:,0]+s_and[:,1]*22.6) + w2*dF_mg)
    n1 = rng.normal(0.0, math.hypot(0.015, 0.050), size=N)
    nm = rng.normal(0.0, math.hypot(0.015, 0.050), size=N)
    n2 = rng.normal(0.0, math.hypot(0.015, 0.050), size=N)
    na1 = rng.normal(0.0, 0.015, size=N)
    na2 = rng.normal(0.0, 0.015, size=N)
    sens_ec_mc = abs(np.mean(d2 - d1)) / 14.1
    sigP_ec_mc_mid = float(np.std(dm + nm) / sens_ec_mc)
    p_mis_ec = float(np.mean((d2 + n2) >= (d1 + n1)))
    sigdP_ec_rel_mc = float(np.std((d2 + na2) - (d1 + na1)) / sens_ec_mc)
    p_mis_ec_rel = float(np.mean((d2 + na2) >= (d1 + na1)))
    print(f"    Eclogite (R0=0.136, 8.5 vs 22.6 GPa): midpoint MC sigma_P={sigP_ec_mc_mid:.2f} GPa (anal={b_ec_mb['sig_P_tot']:.2f}), "
          f"P_mis(indep. src)={p_mis_ec:.3f} | Rel(src=0, N=1): MC sig_dP={sigdP_ec_rel_mc:.2f} (anal={b_ec_mb['sig_dP_rel_N1']:.2f}), P_mis={p_mis_ec_rel:.3f}")
    assert abs(sigP_ec_mc_mid - b_ec_mb["sig_P_tot"]) < 0.25
    assert abs(sigdP_ec_rel_mc - b_ec_mb["sig_dP_rel_N1"]) < 0.20

    # GP Fo90 SLB-QHA benchmark (F'2s=2.518, F'2l=1.09, R0=0.10): 3.8, 12.6 (midpoint), 21.0 GPa
    _, _, w2g, w3lg, w3sg = dauphas_weights(0.10, 0.10, 1.0, 4.5)
    a2lg, a3lg, a2sg, a3sg = w2g - w3lg, w3lg, -w2g - w3sg, w3sg
    cg1, cgm, cg2 = 4284.0 / 1882.0**2, 4284.0 / 1988.0**2, 4284.0 / 2172.0**2
    f2s_a = rng.normal(F2s_mp_0, 10.0, size=N)
    f2s_b = rng.normal(F2sp_slb_bench, yk_alm["sb"], size=N)
    dF_mg2 = rng.normal(0.0, 25.0, size=N)
    b3l2 = rng.normal(0.0, 1.5, size=N)
    dg1 = 0.05 + cg1 * (a2lg*(s_bas[:,0]+s_bas[:,1]*3.8)  + a3lg*(362+b3l2*3.8)  + a2sg*(f2s_a+f2s_b*3.8)  + a3sg*(s_and[:,0]+s_and[:,1]*3.8)  + w2g*dF_mg2)
    dgm = 0.05 + cgm * (a2lg*(s_bas[:,0]+s_bas[:,1]*12.6) + a3lg*(362+b3l2*12.6) + a2sg*(f2s_a+f2s_b*12.6) + a3sg*(s_and[:,0]+s_and[:,1]*12.6) + w2g*dF_mg2)
    dg2 = 0.05 + cg2 * (a2lg*(s_bas[:,0]+s_bas[:,1]*21.0) + a3lg*(362+b3l2*21.0) + a2sg*(f2s_a+f2s_b*21.0) + a3sg*(s_and[:,0]+s_and[:,1]*21.0) + w2g*dF_mg2)
    ng1 = rng.normal(0.0, math.hypot(0.015, 0.020), size=N)
    ngm = rng.normal(0.0, math.hypot(0.015, 0.020), size=N)
    ng2 = rng.normal(0.0, math.hypot(0.015, 0.020), size=N)
    nag1 = rng.normal(0.0, 0.015, size=N)
    nag2 = rng.normal(0.0, 0.015, size=N)
    sens_gp_mc = abs(np.mean(dg2 - dg1)) / 17.2
    sigP_gp_mc_mid = float(np.std(dgm + ngm) / sens_gp_mc)
    p_mis_gp = float(np.mean((dg2 + ng2) >= (dg1 + ng1)))
    sigdP_gp_rel_mc = float(np.std((dg2 + nag2) - (dg1 + nag1)) / sens_gp_mc)
    p_mis_gp_rel = float(np.mean((dg2 + nag2) >= (dg1 + nag1)))
    print(f"    GP Fo90 SLB-QHA (R0=0.10, 3.8 vs 21.0): midpoint MC sigma_P={sigP_gp_mc_mid:.2f} GPa (anal={b_gp_slb['sig_P_tot']:.2f}), "
          f"P_mis(indep. src)={p_mis_gp:.3f} | Rel(src=0, N=1): MC sig_dP={sigdP_gp_rel_mc:.2f} (anal={b_gp_slb['sig_dP_rel_N1']:.2f}), P_mis={p_mis_gp_rel:.3f}")
    assert abs(sigP_gp_mc_mid - b_gp_slb["sig_P_tot"]) < 0.30
    assert abs(sigdP_gp_rel_mc - b_gp_slb["sig_dP_rel_N1"]) < 0.25

    # --- CHECK 8: Lithology-pressure degeneracy check ---
    gp_sh_p25 = melting_model(1882.0, 0.05, 0.25, 193+25+1.09*3.8, 362+25, 149+4.05*3.8, 216+1.56*3.8, 0.05)
    ec_dp_k15 = melting_model(2187.0, 0.15, 0.136, 193+1.09*22.6, 362, 101+3.43*22.6, 216+1.56*22.6, 0.15, 1.0, 1.5)
    ec_dp_m1s = melting_model(2187.0, 0.15, 0.136, 193+1.09*22.6, 362, 101+3.43*22.6, 216+1.56*22.6, 0.10, 1.0, 4.5)
    print(f"\n[8] Lithology-pressure degeneracy check:")
    print(f"    Shallow GP (3.8 GPa, R0=0.25, +25 N/m melt offset): d57={gp_sh_p25['d_cl']:.4f} permil")
    print(f"    Deep Eclogite (22.6 GPa, K3=1.5):                   d57={ec_dp_k15['d_cl']:.4f} permil")
    print(f"    Deep Eclogite (22.6 GPa, MORB-1sigma d0=0.10):      d57={ec_dp_m1s['d_cl']:.4f} permil")
    assert gp_sh_p25["d_cl"] > ec_dp_k15["d_cl"] and gp_sh_p25["d_cl"] > ec_dp_m1s["d_cl"]

    # --- CHECK 9: Quantitative Comparison vs. Tao et al. (2026) & Opened OIB Datasets (Upgrade 4) ---
    print("\n[9] Quantitative comparison against Tao et al. (2026) Fig. 6 & opened OIB/MORB datasets:")
    tao_oib_spread = 0.050  # Tao et al. (2026) Sec. 2.4 (p. 9) & Fig. 6 Cook-Austral/Louisville vertical spread
    slb_drop_10 = abs(aimd_gp_ox["Tao_glass"]["drop"])
    slb_drop_036 = abs(aimd_gp_pm["Tao_glass"]["drop"])
    luo_drop_10 = abs(aimd_gp_ox["Luo24_slopes"]["drop"])
    luo_drop_036 = abs(aimd_gp_pm["Luo24_slopes"]["drop"])
    dP_req_slb_10 = tao_oib_spread / (slb_drop_10 / 17.2)
    dP_req_slb_036 = tao_oib_spread / (slb_drop_036 / 17.2)
    ratio_luo_10 = tao_oib_spread / luo_drop_10
    ratio_luo_036 = tao_oib_spread / luo_drop_036
    # Soderman et al. (2024, p. 7) N-MORB inter-ridge mean difference: MAR 0.20+/-0.07 vs EPR 0.14+/-0.05 (1sigma)
    morb_mar_epr_diff = 0.20 - 0.14
    # Gleeson et al. (2020, pp. 9-10, Fig. 3B) GSC d56Fe = +0.052 to +0.242 permil, slope +0.108*[Sm/Yb]_n (r^2=0.78)
    ratio_57_56 = B1_57_HARMONIC / B1_56_HARMONIC
    gsc_d57_lo, gsc_d57_hi = 0.052 * ratio_57_56, 0.242 * ratio_57_56
    print(f"    Tao Fig. 6 Cook-Austral/Louisville vertical spread (~{tao_oib_spread:.2f} permil):")
    print(f"      vs. Fo90 SLB-QHA @ 1.09 (R0=0.10):  full 17.2 GPa drop={slb_drop_10:.5f} permil => needs dP={dP_req_slb_10:.1f} GPa (>17.2 GPa window)")
    print(f"      vs. Fo90 SLB-QHA @ 1.09 (R0=0.036): full 17.2 GPa drop={slb_drop_036:.5f} permil => needs dP={dP_req_slb_036:.1f} GPa (>17.2 GPa window)")
    print(f"      vs. Fo90 SLB-QHA + Luo24 AIMD:      drop={luo_drop_10:.5f} (R0=0.10, {ratio_luo_10:.1f}x smaller), {luo_drop_036:.5f} (R0=0.036, {ratio_luo_036:.1f}x smaller)")
    print(f"      vs. Single-sample Fo90 SLB-QHA sigma_P={b_gp_slb['sig_P_tot']:.1f} GPa (rel. common-src={b_gp_slb['sig_dP_rel_N1']:.1f} GPa; Luo Anal+Src={aimd_gp_ox['Luo24_slopes']['sigP_as']:.1f} GPa)")
    print(f"    Soderman et al. (2024): MAR-EPR N-MORB offset={morb_mar_epr_diff:.2f} permil (>0.05 permil & >{slb_drop_10:.4f} permil); Cook-Austral d57Fe=0.19-0.26 permil")
    print(f"    Gleeson et al. (2020): GSC d56Fe=+0.052 to +0.242 permil (d57Fe ~ +{gsc_d57_lo:.3f} to +{gsc_d57_hi:.3f} permil), positive slope +0.108*[Sm/Yb]_n (r^2=0.78)")
    assert slb_drop_10 < tao_oib_spread and slb_drop_036 < tao_oib_spread
    assert dP_req_slb_10 > 23.0 and dP_req_slb_036 > 30.0
    assert ratio_luo_10 > 5.0 and ratio_luo_036 > 12.5
    assert morb_mar_epr_diff > tao_oib_spread and morb_mar_epr_diff > slb_drop_10
    assert abs(gsc_d57_lo - 0.077) < 0.002 and abs(gsc_d57_hi - 0.357) < 0.002

    # --- CHECK 10: Polybaric Adiabatic Decompression Column Melting (Phase-3 Upgrade 1) ---
    print("\n[10] Polybaric adiabatic decompression column melting ODE & dilution analysis (f_tot=0.10):")
    # 10a. Verify isobaric limit Pi -> Pf (< 1e-14) and ODE vs quadrature agreement on full column (< 1e-14)
    for P_lim, beta_lim in [(12.6, 0.0), (12.6, 2.0), (8.5, 1.5), (21.0, 0.0)]:
        iso_ref = melting_model(katsura_adiabat_T(P_lim), 0.10, 0.10, 193+1.09*P_lim, 362.0,
                                149+4.05*P_lim, 216+1.56*P_lim, 0.05)
        ode_lim = polybaric_ode(P_lim, P_lim, 0.10, 0.10,
                                lambda P: 193+1.09*P, lambda P: 362.0,
                                lambda P: 149+4.05*P, lambda P: 216+1.56*P, 0.05, beta=beta_lim)
        A_lim, _ = polybaric_linear_coeffs(P_lim, P_lim, 0.10, 0.10, beta=beta_lim)
        q_lim = eval_poly_from_A(A_lim, 193.0, 1.09, 362.0, 0.0, 149.0, 4.05, 216.0, 1.56, 0.05)
        assert abs(ode_lim["d_cl"] - iso_ref["d_cl"]) < 1e-13
        assert abs(q_lim - iso_ref["d_cl"]) < 1e-14
        assert ode_lim["massbal_err"] < 1e-13
    ode_col = polybaric_ode(21.0, 3.0, 0.10, 0.10,
                            lambda P: 193+1.09*P, lambda P: 362.0,
                            lambda P: F2s_mp_0+F2sp_slb_bench*P, lambda P: 216+1.56*P, 0.05, beta=1.0)
    A_col, _ = polybaric_linear_coeffs(21.0, 3.0, 0.10, 0.10, beta=1.0)
    q_col = eval_poly_from_A(A_col, 193.0, 1.09, 362.0, 0.0, F2s_mp_0, F2sp_slb_bench, 216.0, 1.56, 0.05)
    assert abs(ode_col["d_cl"] - q_col) < 1e-13 and ode_col["massbal_err"] < 1e-13
    assert abs(sum(A_col[k][0] for k in A_col)) < 1e-14 and abs(sum(A_col[k][1] for k in A_col)) < 1e-14
    print(f"    Isobaric limit (Pi->Pf) & full-column ODE vs Gauss-Legendre: max|err|={abs(ode_col['d_cl']-q_col):.2e}, "
          f"mass-bal={ode_col['massbal_err']:.2e} permil [PASS]")

    # 10b. Evaluate polybaric sensitivity, dilution factor, propagated sigma_Pi, and Pf-vs-Pi leverage
    def _poly_sig_from_A(A_d, cov_2s, sig_src):
        s_nr = math.sqrt(
            float(A_d["2l"] @ cov_bas3 @ A_d["2l"])
            + float(A_d["2s"] @ cov_2s @ A_d["2s"])
            + float(A_d["3s"] @ cov_and3 @ A_d["3s"])
        )
        s_mg = abs(A_d["2l"][0] + A_d["3l"][0]) * 25.0
        s_f3 = abs(A_d["3l"][1]) * 1.5
        s_as = math.hypot(0.015, sig_src)
        s_tot = math.sqrt(s_nr**2 + 0.015**2 + sig_src**2 + s_mg**2 + s_f3**2)
        return s_nr, s_as, s_tot

    poly_models = [
        ("gp_fa_036",  "(a) Tao Fa100 GP (R0=0.036)",     6.0, 21.0, 13.5, 3.0, 0.036, 193.0, 1.09,   362.0, 0.0,    149.0,    4.05,           216.0, 1.56, 0.05, cov_ol_opt, 0.020),
        ("gp_fa_10",   "(a) Tao Fa100 GP (R0=0.10)",      6.0, 21.0, 13.5, 3.0, 0.10,  193.0, 1.09,   362.0, 0.0,    149.0,    4.05,           216.0, 1.56, 0.05, cov_ol_opt, 0.020),
        ("gp_slb_10",  "(b) SLB-QHA Fo90 GP (R0=0.10)",   6.0, 21.0, 13.5, 3.0, 0.10,  193.0, 1.09,   362.0, 0.0,    F2s_mp_0, F2sp_slb_bench, 216.0, 1.56, 0.05, cov_ol_opt, 0.020),
        ("gp_luo_10",  "(c) Fo90 + Luo24 AIMD (R0=0.10)", 6.0, 21.0, 13.5, 3.0, 0.10,  193.0, luo_b2, 362.0, luo_b3, F2s_mp_0, F2sp_slb_bench, 216.0, 1.56, 0.05, cov_ol_opt, 0.020),
        ("gp_luof_10", "(c') Fo90 + Luo24 full (R0=0.10)",6.0, 21.0, 13.5, 3.0, 0.10,  LUO24_FE2_0, luo_b2, LUO24_FE3_0, luo_b3, F2s_mp_0, F2sp_slb_bench, 216.0, 1.56, 0.05, cov_ol_opt, 0.020),
        ("ec_136",     "(d) Eclogite Tao (R0=0.136)",     8.5, 22.6, 15.5, 4.0, 0.136, 193.0, 1.09,   362.0, 0.0,    101.0,    3.43,           216.0, 1.56, 0.15, cov_alm,    0.050),
        ("ec_30",      "(d) Eclogite Tao (R0=0.30)",      8.5, 22.6, 15.5, 4.0, 0.30,  193.0, 1.09,   362.0, 0.0,    101.0,    3.43,           216.0, 1.56, 0.15, cov_alm,    0.050),
    ]
    poly_res = {}
    for key, name, Pi1, Pi2, Pim, Pf, R0, f2l0, f2lp, f3l0, f3lp, f2s0, f2sp, f3s0, f3sp, d0, cov2s, sig_src in poly_models:
        iso1 = melting_model(katsura_adiabat_T(Pi1), 0.10, R0, f2l0+f2lp*Pi1, f3l0+f3lp*Pi1, f2s0+f2sp*Pi1, f3s0+f3sp*Pi1, d0)["d_cl"]
        iso2 = melting_model(katsura_adiabat_T(Pi2), 0.10, R0, f2l0+f2lp*Pi2, f3l0+f3lp*Pi2, f2s0+f2sp*Pi2, f3s0+f3sp*Pi2, d0)["d_cl"]
        S_iso_signed = (iso2 - iso1) / (Pi2 - Pi1)
        Am_iso, _ = polybaric_linear_coeffs(Pim, Pim, 0.10, R0, beta=0.0)
        _, s_as_iso, s_tot_iso = _poly_sig_from_A(Am_iso, cov2s, sig_src)
        poly_res[key] = dict(S_iso=abs(S_iso_signed), sigP_as_iso=s_as_iso/abs(S_iso_signed), sigP_tot_iso=s_tot_iso/abs(S_iso_signed))
        print(f"    {name} [Pi={Pi1}->{Pi2}, Pf={Pf} GPa]: Isobaric drop={iso2-iso1:+.5f}, S_iso={S_iso_signed*1e3:+.3f}e-3/GPa, Tot={s_tot_iso/abs(S_iso_signed):.1f} GPa")
        for beta in (0.0, 1.0, 2.0):
            A1, _ = polybaric_linear_coeffs(Pi1, Pf, 0.10, R0, beta=beta)
            A2, _ = polybaric_linear_coeffs(Pi2, Pf, 0.10, R0, beta=beta)
            Am, Pbarm = polybaric_linear_coeffs(Pim, Pf, 0.10, R0, beta=beta)
            d1 = eval_poly_from_A(A1, f2l0, f2lp, f3l0, f3lp, f2s0, f2sp, f3s0, f3sp, d0)
            d2 = eval_poly_from_A(A2, f2l0, f2lp, f3l0, f3lp, f2s0, f2sp, f3s0, f3sp, d0)
            S_pi_signed = (d2 - d1) / (Pi2 - Pi1)
            S_pi = abs(S_pi_signed)
            dil = abs(S_iso_signed) / S_pi
            _, s_as, s_tot = _poly_sig_from_A(Am, cov2s, sig_src)
            # Lid vs onset sensitivity ratio at midpoint Pim
            Ap_f, _ = polybaric_linear_coeffs(Pim, Pf + 0.5, 0.10, R0, beta=beta)
            Am_f, _ = polybaric_linear_coeffs(Pim, Pf - 0.5, 0.10, R0, beta=beta)
            d_dPf = eval_poly_from_A(Ap_f, f2l0, f2lp, f3l0, f3lp, f2s0, f2sp, f3s0, f3sp, d0) - eval_poly_from_A(Am_f, f2l0, f2lp, f3l0, f3lp, f2s0, f2sp, f3s0, f3sp, d0)
            Ap_i, _ = polybaric_linear_coeffs(Pim + 0.5, Pf, 0.10, R0, beta=beta)
            Am_i, _ = polybaric_linear_coeffs(Pim - 0.5, Pf, 0.10, R0, beta=beta)
            d_dPi = eval_poly_from_A(Ap_i, f2l0, f2lp, f3l0, f3lp, f2s0, f2sp, f3s0, f3sp, d0) - eval_poly_from_A(Am_i, f2l0, f2lp, f3l0, f3lp, f2s0, f2sp, f3s0, f3sp, d0)
            lid_ratio = abs(d_dPf / d_dPi)
            poly_res[key][beta] = dict(d1=d1, d2=d2, drop=d2-d1, S_pi=S_pi, dil=dil,
                                       sigP_as=s_as/S_pi, sigP_tot=s_tot/S_pi, Pbar=Pbarm, lid_ratio=lid_ratio)
            print(f"      beta={beta:.0f}: {d1:.5f}->{d2:.5f} (drop={d2-d1:+.5f}, S_Pi={S_pi_signed*1e3:+.3f}e-3, dil={dil:.2f}x) | "
                  f"Anal+Src={s_as/S_pi:5.1f}, Tot={s_tot/S_pi:5.1f} GPa | |d/dPf|/|d/dPi|={lid_ratio:.2f}")

    # Lid pressure Pf sensitivity check (2.0 vs 3.0 vs 4.0 GPa, oceanic lithosphere 60-120 km)
    pf_drops = {}
    for Pf_t in (2.0, 3.0, 4.0):
        A1_t, _ = polybaric_linear_coeffs(6.0, Pf_t, 0.10, 0.10, beta=1.0)
        A2_t, _ = polybaric_linear_coeffs(21.0, Pf_t, 0.10, 0.10, beta=1.0)
        pf_drops[Pf_t] = (eval_poly_from_A(A2_t, 193, 1.09, 362, 0, F2s_mp_0, F2sp_slb_bench, 216, 1.56, 0.05)
                          - eval_poly_from_A(A1_t, 193, 1.09, 362, 0, F2s_mp_0, F2sp_slb_bench, 216, 1.56, 0.05))
    print(f"    Lid-thickness check (SLB-QHA Fo90, R0=0.10, beta=1, Pi=6->21 GPa): "
          f"drop(Pf=2)={pf_drops[2.0]:+.5f}, drop(Pf=3)={pf_drops[3.0]:+.5f}, drop(Pf=4)={pf_drops[4.0]:+.5f} permil")

    # Assertions for Check [10]
    assert abs(poly_res["gp_fa_10"][0.0]["drop"] + 0.03020) < 1e-4 and abs(poly_res["gp_fa_10"][0.0]["dil"] - 1.84) < 0.02
    assert abs(poly_res["gp_fa_10"][2.0]["drop"] + 0.02553) < 1e-4 and abs(poly_res["gp_fa_10"][2.0]["dil"] - 2.17) < 0.02
    assert abs(poly_res["gp_fa_10"][0.0]["drop"]) < tao_oib_spread  # Even Tao Fa100 polybaric drop falls short of Fig. 6 0.05 permil!
    assert abs(poly_res["gp_slb_10"][0.0]["drop"] + 0.01703) < 1e-4 and abs(poly_res["gp_slb_10"][0.0]["dil"] - 1.83) < 0.02
    assert abs(poly_res["gp_slb_10"][1.0]["drop"] + 0.01528) < 1e-4 and abs(poly_res["gp_slb_10"][2.0]["drop"] + 0.01440) < 1e-4
    assert abs(poly_res["gp_slb_10"][0.0]["sigP_tot"] - 34.5) < 0.2 and abs(poly_res["gp_slb_10"][2.0]["sigP_tot"] - 40.9) < 0.2
    assert poly_res["gp_slb_10"][1.0]["lid_ratio"] > 1.30 and poly_res["gp_slb_10"][2.0]["lid_ratio"] > 1.45
    assert abs(poly_res["gp_luo_10"][0.0]["drop"] + 0.00397) < 1e-4 and abs(poly_res["gp_luo_10"][0.0]["dil"] - 2.16) < 0.02
    assert abs(poly_res["gp_luo_10"][2.0]["drop"] + 0.00318) < 1e-4 and abs(poly_res["gp_luo_10"][2.0]["dil"] - 2.70) < 0.02
    assert abs(poly_res["gp_luo_10"][0.0]["sigP_as"] - 94.4) < 0.3
    assert poly_res["gp_luof_10"][0.0]["drop"] > 0.0020  # Sign reversal persists under polybaric integration
    assert abs(poly_res["ec_136"][0.0]["drop"] + 0.03003) < 1e-4 and abs(poly_res["ec_136"][0.0]["dil"] - 1.84) < 0.02
    assert abs(poly_res["ec_136"][2.0]["drop"] + 0.02519) < 1e-4 and abs(poly_res["ec_136"][2.0]["dil"] - 2.20) < 0.02
    assert abs(poly_res["ec_136"][0.0]["sigP_tot"] - 27.8) < 0.2 and abs(poly_res["ec_136"][2.0]["sigP_tot"] - 33.2) < 0.2
    assert poly_res["ec_136"][1.0]["lid_ratio"] > 1.15 and poly_res["ec_136"][2.0]["lid_ratio"] > 1.30

    # --- CHECK 11: Joint 2-Observable (delta57Fe, Fe3+/SigmaFe) Identifiability Analysis (Phase-3 Upgrade 2) ---
    print("\n[11] Joint 2-observable (delta57Fe, X3l) Jacobian & K3-mediated re-coupling analysis:")
    # 11a. Verify analytical derivatives vs central finite differences & small-f closed-form law
    j_fd_chk = analytical_jacobian_2obs(12.6, 1988.0, (2172.0-1882.0)/17.2, 0.10, 0.10,
                                        193, 1.09, 362, 0, F2s_mp_0, F2sp_slb_bench, 216, 1.56, 0.05, 1.0, 4.5)
    eps_fd = 1e-6
    m_Rp = melting_model(1988.0, 0.10, 0.10+eps_fd, 193+1.09*12.6, 362, F2s_mp_0+F2sp_slb_bench*12.6, 216+1.56*12.6, 0.05, 1.0, 4.5)
    m_Rm = melting_model(1988.0, 0.10, 0.10-eps_fd, 193+1.09*12.6, 362, F2s_mp_0+F2sp_slb_bench*12.6, 216+1.56*12.6, 0.05, 1.0, 4.5)
    m_Kp = melting_model(1988.0, 0.10, 0.10, 193+1.09*12.6, 362, F2s_mp_0+F2sp_slb_bench*12.6, 216+1.56*12.6, 0.05, 1.0, 4.5+eps_fd)
    m_Km = melting_model(1988.0, 0.10, 0.10, 193+1.09*12.6, 362, F2s_mp_0+F2sp_slb_bench*12.6, 216+1.56*12.6, 0.05, 1.0, 4.5-eps_fd)
    assert abs(j_fd_chk["dd_dR0"] - (m_Rp["d_cl"] - m_Rm["d_cl"]) / (2.0 * eps_fd)) < 1e-9
    assert abs(j_fd_chk["dX_dR0"] - (m_Rp["fe3_cl"] - m_Rm["fe3_cl"]) / (2.0 * eps_fd)) < 1e-9
    assert abs(j_fd_chk["dX_dK3"] - (m_Kp["fe3_cl"] - m_Km["fe3_cl"]) / (2.0 * eps_fd)) < 1e-9
    # Verify closed-form small-f limit s_{K3|X3l} -> (X3s*(1-X3s)/K3)*Delta_{3s-2s}
    j_smallf = analytical_jacobian_2obs(14.9, 2071.0, (2187.0-1943.0)/14.1, 1e-6, 0.351,
                                        193, 1.09, 362, 0, 101.0, 3.43, 216, 1.56, 0.15, 1.0, 1.5)
    assert abs(j_smallf["s_K3_fixX"] - j_smallf["s_K3_smallf"]) < 1e-7
    print(f"    Analytical 2x2 Jacobian vs FD (<1e-9) & small-f s_(K3|X3l) identity "
          f"(diff={abs(j_smallf['s_K3_fixX']-j_smallf['s_K3_smallf']):.2e}): [PASS]")

    # 11b. Fixed-K3 (=4.5) 2x2 Jacobian, condition numbers, and redox penalty (sig_X3l = 0.015)
    sig_X3l = 0.015
    jac_cases = [
        ("gp_fa_036", "GP Tao Fa100 (R0=0.036)",   3.8, 1882, 21.0, 2172, 12.6, 1988, 0.036, 193, 1.09,   362, 0.0,    149.0,    4.05,           0.05, cov_ol_opt, 0.020),
        ("gp_fa_10",  "GP Tao Fa100 (R0=0.10)",    3.8, 1882, 21.0, 2172, 12.6, 1988, 0.10,  193, 1.09,   362, 0.0,    149.0,    4.05,           0.05, cov_ol_opt, 0.020),
        ("gp_slb_10", "GP Fo90 SLB-QHA (R0=0.10)", 3.8, 1882, 21.0, 2172, 12.6, 1988, 0.10,  193, 1.09,   362, 0.0,    F2s_mp_0, F2sp_slb_bench, 0.05, cov_ol_opt, 0.020),
        ("gp_luo_10", "GP Fo90 + Luo24 (R0=0.10)", 3.8, 1882, 21.0, 2172, 12.6, 1988, 0.10,  193, luo_b2, 362, luo_b3, F2s_mp_0, F2sp_slb_bench, 0.05, cov_ol_opt, 0.020),
        ("ec_136",    "Eclogite Tao (R0=0.136)",   8.5, 1943, 22.6, 2187, 14.9, 2071, 0.136, 193, 1.09,   362, 0.0,    101.0,    3.43,           0.15, cov_alm,    0.050),
        ("ec_20",     "Eclogite Tao (R0=0.20)",    8.5, 1943, 22.6, 2187, 14.9, 2071, 0.20,  193, 1.09,   362, 0.0,    101.0,    3.43,           0.15, cov_alm,    0.050),
        ("ec_30",     "Eclogite Tao (R0=0.30)",    8.5, 1943, 22.6, 2187, 14.9, 2071, 0.30,  193, 1.09,   362, 0.0,    101.0,    3.43,           0.15, cov_alm,    0.050),
    ]
    j_out = {}
    for key, label, P1, T1, P2, T2, Pm, Tm, R0, f2l0, f2lp, f3l0, f3lp, f2s0, f2sp, d0, cov2s, sig_src in jac_cases:
        m1 = melting_model(T1, 0.10, R0, f2l0+f2lp*P1, f3l0+f3lp*P1, f2s0+f2sp*P1, 216+1.56*P1, d0)
        m2 = melting_model(T2, 0.10, R0, f2l0+f2lp*P2, f3l0+f3lp*P2, f2s0+f2sp*P2, 216+1.56*P2, d0)
        mm = melting_model(Tm, 0.10, R0, f2l0+f2lp*Pm, f3l0+f3lp*Pm, f2s0+f2sp*Pm, 216+1.56*Pm, d0)
        S_chord = (m2["d_cl"] - m1["d_cl"]) / (P2 - P1)
        jac = analytical_jacobian_2obs(Pm, Tm, (T2-T1)/(P2-P1), 0.10, R0, f2l0, f2lp, f3l0, f3lp, f2s0, f2sp, 216.0, 1.56, d0, 1.0, 4.5)
        cTm = 4284.0 / (Tm**2)
        vm = np.array([1.0, Pm])
        sig_nr = cTm * math.sqrt((mm["alpha_2l"]**2)*float(vm @ cov_bas3 @ vm) + (mm["alpha_2s"]**2)*float(vm @ cov2s @ vm) + (mm["alpha_3s"]**2)*float(vm @ cov_and3 @ vm))
        sig_as = math.hypot(0.015, sig_src)
        sig_tot = math.sqrt(sig_nr**2 + 0.015**2 + sig_src**2 + (cTm*abs(mm["w2"])*25.0)**2 + (cTm*abs(mm["alpha_3l"])*1.5*Pm)**2)

        J = np.array([[S_chord, jac["dd_dR0"]], [0.0, jac["dX_dR0"]]])
        J_inv = np.linalg.inv(J)
        kappa_raw = float(np.linalg.cond(J))
        kappa_W = float(np.linalg.cond(np.diag([1.0/sig_as, 1.0/sig_X3l]) @ J @ np.diag([P2-P1, R0])))
        redox_pen = abs(jac["dd_dX_fixK"] * sig_X3l / S_chord)
        redox_uncon_005 = abs(jac["dd_dR0"] * 0.05 / S_chord)
        C_as = J_inv @ np.diag([sig_as**2, sig_X3l**2]) @ J_inv.T
        C_tot = J_inv @ np.diag([sig_tot**2, sig_X3l**2]) @ J_inv.T
        sP_as_fixK = math.sqrt(C_as[0, 0])
        sP_base_fixK = math.sqrt(C_tot[0, 0])
        j_out[key] = dict(jac=jac, S_chord=S_chord, kappa_raw=kappa_raw, kappa_W=kappa_W,
                          redox_pen=redox_pen, redox_uncon_005=redox_uncon_005,
                          sP_as_knownR=sig_as/abs(S_chord), sP_as_fixK=sP_as_fixK,
                          sP_knownR=sig_tot/abs(S_chord), sP_base_fixK=sP_base_fixK)
        print(f"    {label:28s} | X3l={jac['X3l']:.4f}, J_dR={jac['dd_dR0']:+.4f}, J_XR={jac['dX_dR0']:+.4f}, dd/dX={jac['dd_dX_fixK']:+.4f} | "
              f"redox(sigR0=0.05)={redox_uncon_005:5.2f} -> pen(sigX=0.015)={redox_pen:4.2f} GPa | "
              f"Anal+Src: {sig_as/abs(S_chord):5.2f}->{sP_as_fixK:5.2f}, Base: {sig_tot/abs(S_chord):5.2f}->{sP_base_fixK:5.2f} GPa | kappa_raw={kappa_raw:6.1f}, kappa_W={kappa_W:4.1f}")

    # 11c. Uncertain K3 (sig_K3 = 1.0, 1.5) around K3=4.5 and experimental K3=1.5 in high-precision (1.5 GPa floor) regime
    hp_out = {}
    print("    Uncertain-K3 re-coupling in high-precision regime (1.50 GPa delta57Fe floor, sig_X3l=0.015):")
    for key, label, P1, T1, P2, T2, Pm, Tm, R0_b, f2l0, f2lp, f3l0, f3lp, f2s0, f2sp, d0 in [
        ("ec_136",    "Eclogite MORB (X3l=0.3393)",   8.5, 1943, 22.6, 2187, 14.9, 2071, 0.136, 193, 1.09, 362, 0.0, 101.0,    3.43,           0.15),
        ("ec_20",     "Eclogite Ox   (X3l=0.4302)",   8.5, 1943, 22.6, 2187, 14.9, 2071, 0.200, 193, 1.09, 362, 0.0, 101.0,    3.43,           0.15),
        ("gp_slb_10", "GP Fo90 SLB   (X3l=0.2741)",   3.8, 1882, 21.0, 2172, 12.6, 1988, 0.100, 193, 1.09, 362, 0.0, F2s_mp_0, F2sp_slb_bench, 0.05),
    ]:
        X_obs = melting_model(Tm, 0.10, R0_b, f2l0+f2lp*Pm, f3l0+f3lp*Pm, f2s0+f2sp*Pm, 216+1.56*Pm, d0, 1.0, 4.5)["fe3_cl"]
        R_cl_obs = X_obs / (1.0 - X_obs)
        hp_out[key] = {}
        for K3_op in (4.5, 2.5, 1.5, 1.0):
            gam = (1.0 - 0.9**K3_op) / 0.1
            R0_op = R_cl_obs / gam
            j_op = analytical_jacobian_2obs(Pm, Tm, (T2-T1)/(P2-P1), 0.10, R0_op, f2l0, f2lp, f3l0, f3lp, f2s0, f2sp, 216.0, 1.56, d0, 1.0, K3_op)
            d1_op = melting_model(T1, 0.10, R0_op, f2l0+f2lp*P1, f3l0+f3lp*P1, f2s0+f2sp*P1, 216+1.56*P1, d0, 1.0, K3_op)["d_cl"]
            d2_op = melting_model(T2, 0.10, R0_op, f2l0+f2lp*P2, f3l0+f3lp*P2, f2s0+f2sp*P2, 216+1.56*P2, d0, 1.0, K3_op)["d_cl"]
            Sc = (d2_op - d1_op) / (P2 - P1)
            J_op = np.array([[Sc, j_op["dd_dR0"]], [0.0, j_op["dX_dR0"]]])
            Ji_op = np.linalg.inv(J_op)
            gK_op = np.array([j_op["dd_dK3"], j_op["dX_dK3"]])
            S_hp = np.diag([(1.5 * abs(Sc))**2, sig_X3l**2])
            C0 = Ji_op @ S_hp @ Ji_op.T
            C1 = Ji_op @ (S_hp + (1.0**2) * np.outer(gK_op, gK_op)) @ Ji_op.T
            C15 = Ji_op @ (S_hp + (1.5**2) * np.outer(gK_op, gK_op)) @ Ji_op.T
            res_k = dict(
                s_K_fixX=j_op["s_K3_fixX"], dP_dK3=abs(j_op["s_K3_fixX"] / Sc),
                sP0=math.sqrt(C0[0,0]), rho0=C0[0,1]/math.sqrt(C0[0,0]*C0[1,1]),
                sP1=math.sqrt(C1[0,0]), rho1=C1[0,1]/math.sqrt(C1[0,0]*C1[1,1]),
                sP15=math.sqrt(C15[0,0]), rho15=C15[0,1]/math.sqrt(C15[0,0]*C15[1,1]),
            )
            hp_out[key][K3_op] = res_k
            if K3_op in (4.5, 1.5, 1.0):
                print(f"      {label} @ K3={K3_op:.1f}: |dP/dK3|_X={res_k['dP_dK3']:4.2f} GPa | "
                      f"fixK3: sP={res_k['sP0']:.2f}(rho={res_k['rho0']:+.2f}) -> "
                      f"sigK3=1.0: sP={res_k['sP1']:.2f}(rho={res_k['rho1']:+.2f}) -> "
                      f"sigK3=1.5: sP={res_k['sP15']:.2f}(rho={res_k['rho15']:+.2f})")

    # 11d. Nonlinear 1D null-space ridge (P(K3), R0(K3)) over K3 in [1.0, 4.5] (isobaric & polybaric) + Uniform(1, 4.5) correlation
    ridge_out = {}
    K3_gl = 0.5 * (4.5 - 1.0) * _GL16_NODES + 0.5 * (4.5 + 1.0)
    K3_gl_w = 0.5 * _GL16_WEIGHTS
    print("    Nonlinear 1D null-space ridge (K3: 4.5 -> 1.0 at fixed observed delta57Fe and X3l):")
    for key, label, P_ref, R0_ref, f2l0, f2lp, f3l0, f3lp, f2s0, f2sp, d0 in [
        ("ec_136",    "Iso Eclogite MORB (P=14.9)", 14.9, 0.136, 193, 1.09,   362, 0.0,    101.0,    3.43,           0.15),
        ("ec_20",     "Iso Eclogite Ox   (P=14.9)", 14.9, 0.200, 193, 1.09,   362, 0.0,    101.0,    3.43,           0.15),
        ("ec_30",     "Iso Eclogite Hi   (P=14.9)", 14.9, 0.300, 193, 1.09,   362, 0.0,    101.0,    3.43,           0.15),
        ("gp_slb_10", "Iso GP Fo90 SLB   (P=12.6)", 12.6, 0.100, 193, 1.09,   362, 0.0,    F2s_mp_0, F2sp_slb_bench, 0.05),
        ("gp_luo_10", "Iso GP Fo90+Luo24 (P=12.6)", 12.6, 0.100, 193, luo_b2, 362, luo_b3, F2s_mp_0, F2sp_slb_bench, 0.05),
    ]:
        m_ref = melting_model(katsura_adiabat_T(P_ref), 0.10, R0_ref, f2l0+f2lp*P_ref, f3l0+f3lp*P_ref, f2s0+f2sp*P_ref, 216+1.56*P_ref, d0, 1.0, 4.5)
        d_obs, R_cl_obs = m_ref["d_cl"], m_ref["R_cl"]
        def _solve_P_k(k3_val):
            r0_k = R_cl_obs / ((1.0 - 0.9**k3_val) / 0.1)
            f_res = lambda P: melting_model(katsura_adiabat_T(P), 0.10, r0_k, f2l0+f2lp*P, f3l0+f3lp*P, f2s0+f2sp*P, 216+1.56*P, d0, 1.0, k3_val)["d_cl"] - d_obs
            if f_res(0.5) * f_res(22.6) <= 0.0:
                return optimize.brentq(f_res, 0.5, 22.6), r0_k
            return None, r0_k
        P_k15, R0_k15 = _solve_P_k(1.5)
        P_k10, R0_k10 = _solve_P_k(1.0)
        if P_k10 is not None:
            Ps_gl, Rs_gl = zip(*[_solve_P_k(float(k)) for k in K3_gl])
            Ps_gl, Rs_gl = np.array(Ps_gl), np.array(Rs_gl)
            mP, mR = float(np.sum(K3_gl_w * Ps_gl)), float(np.sum(K3_gl_w * Rs_gl))
            sP_u = math.sqrt(float(np.sum(K3_gl_w * (Ps_gl - mP)**2)))
            sR_u = math.sqrt(float(np.sum(K3_gl_w * (Rs_gl - mR)**2)))
            rho_u = float(np.sum(K3_gl_w * (Ps_gl - mP) * (Rs_gl - mR))) / (sP_u * sR_u)
            ridge_out[key] = dict(dP_k15=P_k15-P_ref, dP_k10=P_k10-P_ref, sP_u=sP_u, rho_u=rho_u)
            print(f"      {label}: K3=1.5 -> dP={P_k15-P_ref:+5.2f} GPa; K3=1.0 -> dP={P_k10-P_ref:+5.2f} GPa (R0 {R0_k10/R0_ref:.2f}x) | Unif(1,4.5) std={sP_u:.2f} GPa, rho={rho_u:+.4f}")
        else:
            ridge_out[key] = dict(dP_k15=P_k15-P_ref, dP_k10=None)
            print(f"      {label}: K3=1.5 -> dP={P_k15-P_ref:+5.2f} GPa (P={P_k15:.2f}); K3=1.0 -> below 0.5 GPa (outside garnet field!)")

    # Linearized-chord 1D ridge checks for GP Tao Fa100 (R0=0.036, 0.10; K3: 4.5 -> 1.0 at P=12.6 GPa)
    for key, label, R0_ref in [("gp_fa_036", "GP Tao Fa100 (R0=0.036)", 0.036), ("gp_fa_10", "GP Tao Fa100 (R0=0.10)", 0.100)]:
        m_ref = melting_model(katsura_adiabat_T(12.6), 0.10, R0_ref, 193+1.09*12.6, 362, 149+4.05*12.6, 216+1.56*12.6, 0.05, 1.0, 4.5)
        r0_k1 = m_ref["R_cl"] / ((1.0 - 0.9**1.0) / 0.1)
        m_k1 = melting_model(katsura_adiabat_T(12.6), 0.10, r0_k1, 193+1.09*12.6, 362, 149+4.05*12.6, 216+1.56*12.6, 0.05, 1.0, 1.0)
        dP_lin = (m_ref["d_cl"] - m_k1["d_cl"]) / j_out[key]["S_chord"]
        ridge_out[key] = dict(dP_lin=dP_lin)
        print(f"      {label} linearized-chord ridge (K3: 4.5->1.0): dP*={dP_lin:+.2f} GPa")
    assert abs(ridge_out["gp_fa_036"]["dP_lin"] + 0.91) < 0.02 and abs(ridge_out["gp_fa_10"]["dP_lin"] + 1.68) < 0.02

    # Polybaric 1D ridge (beta=1): GP Fo90 SLB (Pi=13.5, Pf=3.0) and Eclogite MORB (Pi=15.5, Pf=4.0)
    A_pr_gp, _ = polybaric_linear_coeffs(13.5, 3.0, 0.10, 0.10, 1.0, 4.5, beta=1.0)
    d_obs_pgp = eval_poly_from_A(A_pr_gp, 193, 1.09, 362, 0, F2s_mp_0, F2sp_slb_bench, 216, 1.56, 0.05)
    R0_gp_k1 = dauphas_weights(0.10, 0.10, 1.0, 4.5)[0]
    Pi_gp_k1 = optimize.brentq(
        lambda Pi: eval_poly_from_A(polybaric_linear_coeffs(Pi, 3.0, 0.10, R0_gp_k1, 1.0, 1.0, beta=1.0)[0],
                                    193, 1.09, 362, 0, F2s_mp_0, F2sp_slb_bench, 216, 1.56, 0.05) - d_obs_pgp, 3.0, 21.0)
    A_pr_ec, _ = polybaric_linear_coeffs(15.5, 4.0, 0.10, 0.136, 1.0, 4.5, beta=1.0)
    d_obs_pec = eval_poly_from_A(A_pr_ec, 193, 1.09, 362, 0, 101.0, 3.43, 216, 1.56, 0.15)
    R0_ec_k1 = dauphas_weights(0.10, 0.136, 1.0, 4.5)[0]
    d_pec_lid_k1 = eval_poly_from_A(polybaric_linear_coeffs(4.0, 4.0, 0.10, R0_ec_k1, 1.0, 1.0, beta=1.0)[0],
                                    193, 1.09, 362, 0, 101.0, 3.43, 216, 1.56, 0.15)
    print(f"      Polybaric ridge (beta=1, K3: 4.5->1.0): GP Fo90 Pi 13.50->{Pi_gp_k1:.2f} GPa (dPi={Pi_gp_k1-13.5:+.2f} GPa); "
          f"Ecl MORB Pi=15.5 -> below lid Pf=4.0 GPa (resid at lid={d_pec_lid_k1-d_obs_pec:+.5f} permil, |dPi|>11.5 GPa)")

    # 11e. Non-triangular coupled K3(P) Jacobian (J_XP != 0) on Eclogite R0=0.20 (midpoint P=14.9, T=2071)
    coupled_out = {}
    for ckey, K3_m, K3_p in [("vh_modal", 2.60, +0.101), ("cal_d15", 0.80, -0.022)]:
        jc = analytical_jacobian_2obs(14.9, 2071.0, (2187.0-1943.0)/14.1, 0.10, 0.20, 193, 1.09, 362, 0, 101.0, 3.43, 216.0, 1.56, 0.15, 1.0, K3_m)
        dd_dP_tot = jc["dd_dP"] + jc["dd_dK3"] * K3_p
        J_XP = jc["dX_dK3"] * K3_p
        S_eff = (dd_dP_tot * jc["dX_dR0"] - jc["dd_dR0"] * J_XP) / jc["dX_dR0"]
        assert abs(S_eff - (jc["dd_dP"] + jc["s_K3_fixX"] * K3_p)) < 1e-12
        pct_fixR = 100.0 * (abs(dd_dP_tot) / abs(jc["dd_dP"]) - 1.0)
        pct_fixX = 100.0 * (abs(S_eff) / abs(jc["dd_dP"]) - 1.0)
        coupled_out[ckey] = dict(pct_fixR=pct_fixR, pct_fixX=pct_fixX, J_XP=J_XP)
        print(f"    Coupled K3(P) [{ckey:8s}, K3_m={K3_m:.2f}, K3'={K3_p:+.3f}]: "
              f"slope shift fix-R0={pct_fixR:+5.1f}% -> with X3l={pct_fixX:+5.1f}%, J_XP={J_XP:+.5f}/GPa")

    # Assertions for Check [11]
    assert abs(j_out["gp_fa_10"]["redox_pen"] - 0.56) < 0.02 and abs(j_out["gp_slb_10"]["redox_pen"] - 1.05) < 0.02
    assert abs(j_out["gp_slb_10"]["redox_uncon_005"] - 6.93) < 0.05 and abs(j_out["ec_136"]["redox_uncon_005"] - 2.12) < 0.05
    assert abs(j_out["gp_luo_10"]["redox_pen"] - 4.44) < 0.05 and abs(j_out["ec_136"]["redox_pen"] - 0.39) < 0.02
    assert abs(hp_out["ec_136"][1.5]["dP_dK3"] - 2.72) < 0.05 and abs(hp_out["ec_136"][1.5]["sP1"] - 3.12) < 0.05
    assert abs(hp_out["ec_136"][1.5]["sP15"] - 4.36) < 0.05 and hp_out["ec_136"][1.5]["rho1"] < -0.85
    assert abs(hp_out["ec_20"][1.5]["dP_dK3"] - 3.07) < 0.05 and abs(hp_out["ec_20"][1.5]["sP1"] - 3.42) < 0.05
    assert abs(hp_out["ec_20"][1.5]["sP15"] - 4.84) < 0.05 and hp_out["ec_20"][1.5]["rho1"] < -0.87
    assert abs(ridge_out["ec_136"]["dP_k10"] + 4.30) < 0.05 and abs(ridge_out["ec_20"]["dP_k10"] + 5.18) < 0.05
    assert abs(ridge_out["ec_30"]["dP_k10"] + 5.72) < 0.05 and abs(ridge_out["gp_slb_10"]["dP_k10"] + 1.65) < 0.05
    assert abs(ridge_out["gp_luo_10"]["dP_k15"] + 8.92) < 0.05 and ridge_out["gp_luo_10"]["dP_k10"] is None
    assert ridge_out["ec_136"]["rho_u"] < -0.985 and ridge_out["gp_slb_10"]["rho_u"] < -0.995
    assert abs((Pi_gp_k1 - 13.5) + 4.29) < 0.05 and d_pec_lid_k1 < d_obs_pec
    assert abs(coupled_out["vh_modal"]["pct_fixX"] + 10.2) < 0.2 and abs(coupled_out["cal_d15"]["pct_fixX"] - 9.9) < 0.2

    # --- CHECK 12: Mantle Transition Zone (410/520 km) Phase-Transition Cancellation (Phase-4 Upgrade) ---
    print("\n[12] Mantle Transition Zone (410/520 km) phase-transition cancellation (SLB-2022 Debye^2 + majorite):")
    r_mg_w_300 = (slb_theta(14.5, 300.0, SLB_MINERALS["Mg-Wadsleyite"]) / slb_theta(14.5, 300.0, SLB_MINERALS["Forsterite"]))**2
    r_mg_r_300 = (slb_theta(18.0, 300.0, SLB_MINERALS["Mg-Ringwoodite"]) / slb_theta(18.0, 300.0, SLB_MINERALS["Mg-Wadsleyite"]))**2
    r_mg_t_300 = (slb_theta(21.0, 300.0, SLB_MINERALS["Mg-Ringwoodite"]) / slb_theta(21.0, 300.0, SLB_MINERALS["Forsterite"]))**2
    r_fe_w_300 = (slb_theta(14.5, 300.0, SLB_MINERALS["Fe-Wadsleyite"]) / slb_theta(14.5, 300.0, SLB_MINERALS["Fayalite"]))**2
    r_fe_r_300 = (slb_theta(18.0, 300.0, SLB_MINERALS["Fe-Ringwoodite"]) / slb_theta(18.0, 300.0, SLB_MINERALS["Fe-Wadsleyite"]))**2
    r_fe_t_300 = (slb_theta(21.0, 300.0, SLB_MINERALS["Fe-Ringwoodite"]) / slb_theta(21.0, 300.0, SLB_MINERALS["Fayalite"]))**2
    r_mg_t_ad = (slb_theta(21.0, katsura_adiabat_T(21.0), SLB_MINERALS["Mg-Ringwoodite"]) / slb_theta(21.0, katsura_adiabat_T(21.0), SLB_MINERALS["Forsterite"]))**2
    r_fe_t_ad = (slb_theta(21.0, katsura_adiabat_T(21.0), SLB_MINERALS["Fe-Ringwoodite"]) / slb_theta(21.0, katsura_adiabat_T(21.0), SLB_MINERALS["Fayalite"]))**2
    print(f"    SLB-2022 (Theta_D ratio)^2 at 300 K: Mg Wad/Ol(14.5)={r_mg_w_300:.4f} ({(r_mg_w_300-1)*100:+.2f}%), "
          f"Rw/Wad(18)={r_mg_r_300:.4f} ({(r_mg_r_300-1)*100:+.2f}%), Rw/Ol(21)={r_mg_t_300:.4f} ({(r_mg_t_300-1)*100:+.2f}%; adiabat {(r_mg_t_ad-1)*100:+.2f}%)")
    print(f"                                         Fe Wad/Ol(14.5)={r_fe_w_300:.4f} ({(r_fe_w_300-1)*100:+.2f}%), "
          f"Rw/Wad(18)={r_fe_r_300:.4f} ({(r_fe_r_300-1)*100:+.2f}%), Rw/Ol(21)={r_fe_t_300:.4f} ({(r_fe_t_300-1)*100:+.2f}%; adiabat {(r_fe_t_ad-1)*100:+.2f}%)")

    def _F_ol_mtz(P, endm="Mg", jump=True):
        ol_n = "Forsterite" if endm == "Mg" else "Fayalite"
        wa_n = "Mg-Wadsleyite" if endm == "Mg" else "Fe-Wadsleyite"
        ri_n = "Mg-Ringwoodite" if endm == "Mg" else "Fe-Ringwoodite"
        th0 = SLB_MINERALS[ol_n]["Theta0"]
        if not jump:
            if P <= 14.5:
                return F_fo90_0 * (slb_theta(P, 300.0, SLB_MINERALS[ol_n]) / th0)**2
            F145 = F_fo90_0 * (slb_theta(14.5, 300.0, SLB_MINERALS[ol_n]) / th0)**2
            if P <= 18.0:
                return F145 * (slb_theta(P, 300.0, SLB_MINERALS[wa_n]) / slb_theta(14.5, 300.0, SLB_MINERALS[wa_n]))**2
            F180 = F145 * (slb_theta(18.0, 300.0, SLB_MINERALS[wa_n]) / slb_theta(14.5, 300.0, SLB_MINERALS[wa_n]))**2
            return F180 * (slb_theta(P, 300.0, SLB_MINERALS[ri_n]) / slb_theta(18.0, 300.0, SLB_MINERALS[ri_n]))**2
        if P < 14.5:
            return F_fo90_0 * (slb_theta(P, 300.0, SLB_MINERALS[ol_n]) / th0)**2
        if P < 18.0:
            return F_fo90_0 * (slb_theta(P, 300.0, SLB_MINERALS[wa_n]) / th0)**2
        return F_fo90_0 * (slb_theta(P, 300.0, SLB_MINERALS[ri_n]) / th0)**2

    def _F_px_mtz(P):
        return (
            (2.0 / 3.0) * F_opx_0 * (slb_theta(P, 300.0, SLB_MINERALS["Enstatite"]) / SLB_MINERALS["Enstatite"]["Theta0"])**2
            + (1.0 / 3.0) * F_cpx_0 * (slb_theta(P, 300.0, SLB_MINERALS["Diopside"]) / SLB_MINERALS["Diopside"]["Theta0"])**2
        )

    def _make_mtz_F2s(endm, jump, maj, g0=110.0):
        def _fn(P):
            xm = 0.0 if (not maj or P <= 10.0) else (1.0 if P >= 17.0 else (P - 10.0) / 7.0)
            return 0.60 * _F_ol_mtz(P, endm, jump) + 0.30 * (1.0 - xm) * _F_px_mtz(P) + (0.10 + 0.30 * xm) * (g0 + yk_alm["b"] * P)
        return _fn

    def _poly_mtz_gl(Pi, Pf, fn_F2s, F2l_fn, F3l_fn, beta=1.0, f_tot=0.10, R0=0.10, K2=1.0, K3=4.5, delta0=0.05):
        norm_b = 1.0 + 0.5 * beta
        x_tot = 1.0 - f_tot
        m_s_tot = (x_tot**K2 + R0 * x_tot**K3) / (1.0 + R0)
        E_tot = m_s_tot / (1.0 - m_s_tot)
        p_knots = list(_KATSURA_P) + [10.0, 14.5, 17.0, 18.0]
        knots = sorted(set([0.0, 1.0] + [(Pi - pk) / (Pi - Pf) for pk in p_knots if Pf < pk < Pi]))
        acc = 0.0
        for a, b in zip(knots[:-1], knots[1:]):
            xi = 0.5 * (b - a) * _GL16_NODES + 0.5 * (a + b)
            w = 0.5 * (b - a) * _GL16_WEIGHTS
            df_dxi = f_tot * (1.0 + beta * xi) / norm_b
            f = f_tot * (xi + 0.5 * beta * xi * xi) / norm_b
            P_arr = Pi - xi * (Pi - Pf)
            for j in range(len(P_arr)):
                pj = float(P_arr[j])
                T = katsura_adiabat_T(pj)
                Rs = R0 * ((1.0 - f[j]) ** (K3 - K2))
                X3s, X3l = Rs / (1.0 + Rs), (K3 * Rs) / (K2 + K3 * Rs)
                flux = ((K2 + K3 * Rs) / ((1.0 - f[j]) * (1.0 + Rs))) * df_dxi[j] * w[j]
                F2s = fn_F2s(pj)
                d_ls = (4284.0 / (T * T)) * ((F2l_fn(pj) - F2s) + X3l * (F3l_fn(pj) - F2l_fn(pj)) - X3s * ((216.0 + 1.56 * pj) - F2s))
                acc += E_tot * flux * d_ls
        return delta0 + acc

    # Cross-check piecewise GL integrator against DOP853 polybaric_ode on MTZ-0 continuous profile
    fn_mtz0 = _make_mtz_F2s("Mg", False, False, 110.0)
    ode_chk = polybaric_ode(12.0, 3.0, 0.10, 0.10, lambda P: 193.0 + 1.09 * P, lambda P: 362.0,
                            fn_mtz0, lambda P: 216.0 + 1.56 * P, 0.05, 1.0, 4.5, beta=1.0)
    gl_chk = _poly_mtz_gl(12.0, 3.0, fn_mtz0, lambda P: 193.0 + 1.09 * P, lambda P: 362.0, beta=1.0)
    assert abs(ode_chk["d_cl"] - gl_chk) < 1e-9
    print(f"    Piecewise GL vs DOP853 check (Pi=12->3 GPa, MTZ-0): diff={abs(ode_chk['d_cl']-gl_chk):.2e} permil [PASS]")
    print(f"    Phase F2s at 21.0 GPa (N/m): Ol_cont={_F_ol_mtz(21.0,'Mg',False):.2f}, Ol_MgJump={_F_ol_mtz(21.0,'Mg',True):.2f}, "
          f"Ol_FeJump={_F_ol_mtz(21.0,'Fe',True):.2f}, Px={_F_px_mtz(21.0):.2f}, Grt110={110+yk_alm['b']*21:.2f}, Grt101={101+yk_alm['b']*21:.2f}")

    mtz_out = {}
    for mkey, mlabel, em, jmp, maj, g0 in [
        ("MTZ-0", "SLB Debye cont, no Maj (base)", "Mg", False, False, 110.0),
        ("MTZ-A", "Cont Ol + Maj110 (soft only)",  "Mg", False, True,  110.0),
        ("MTZ-B", "Mg-jump + Maj110 (combined)",   "Mg", True,  True,  110.0),
        ("MTZ-C", "Fe-jump + Maj110 (combined)",   "Fe", True,  True,  110.0),
        ("MTZ-D", "Mg-jump + Maj101 (combined)",   "Mg", True,  True,  101.0),
        ("MTZ-E", "Mg-jump, no Maj (stiff only)",  "Mg", True,  False, 110.0),
    ]:
        fn = _make_mtz_F2s(em, jmp, maj, g0)
        F38, F21 = fn(3.8), fn(21.0)
        eff_s = (F21 - F38) / 17.2
        iso_t = (melting_model(2172.0, 0.10, 0.10, 193+1.09*21.0, 362.0, F21, 216+1.56*21.0, 0.05)["d_cl"]
                 - melting_model(1882.0, 0.10, 0.10, 193+1.09*3.8, 362.0, F38, 216+1.56*3.8, 0.05)["d_cl"])
        iso_l = (melting_model(2172.0, 0.10, 0.10, 193+luo_b2*21.0, 362+luo_b3*21.0, F21, 216+1.56*21.0, 0.05)["d_cl"]
                 - melting_model(1882.0, 0.10, 0.10, 193+luo_b2*3.8, 362+luo_b3*3.8, F38, 216+1.56*3.8, 0.05)["d_cl"])
        poly_t = (_poly_mtz_gl(21.0, 3.0, fn, lambda P: 193+1.09*P, lambda P: 362.0, beta=1.0)
                  - _poly_mtz_gl(6.0, 3.0, fn, lambda P: 193+1.09*P, lambda P: 362.0, beta=1.0))
        poly_l = (_poly_mtz_gl(21.0, 3.0, fn, lambda P: 193+luo_b2*P, lambda P: 362+luo_b3*P, beta=1.0)
                  - _poly_mtz_gl(6.0, 3.0, fn, lambda P: 193+luo_b2*P, lambda P: 362+luo_b3*P, beta=1.0))
        mtz_out[mkey] = dict(F38=F38, F21=F21, eff_s=eff_s, iso_t=iso_t, iso_l=iso_l, poly_t=poly_t, poly_l=poly_l)
        print(f"    {mkey} ({mlabel:29s}): F21={F21:6.2f}, s_eff={eff_s:.3f} | "
              f"Iso Tao={iso_t:+.5f}, Luo={iso_l:+.5f} | Poly(b=1) Tao={poly_t:+.5f}, Luo={poly_l:+.5f}")

    # Assertions for Check [12]
    assert abs(r_mg_w_300 - 1.0868) < 5e-4 and abs(r_mg_t_300 - 1.1296) < 5e-4
    assert abs(r_fe_w_300 - 1.0926) < 5e-4 and abs(r_fe_t_300 - 1.1198) < 5e-4
    assert abs(mtz_out["MTZ-0"]["eff_s"] - 2.192) < 0.005 and abs(mtz_out["MTZ-A"]["eff_s"] - 1.559) < 0.005
    assert abs(mtz_out["MTZ-B"]["eff_s"] - 2.707) < 0.005 and abs(mtz_out["MTZ-C"]["eff_s"] - 2.557) < 0.005
    assert abs(mtz_out["MTZ-D"]["eff_s"] - 2.550) < 0.005 and abs(mtz_out["MTZ-E"]["eff_s"] - 3.340) < 0.005
    assert mtz_out["MTZ-A"]["iso_l"] > 0.0035 and mtz_out["MTZ-A"]["poly_l"] > 0.0014  # Majorite-only reverses Luo24
    assert abs(mtz_out["MTZ-B"]["iso_t"]) < tao_oib_spread and abs(mtz_out["MTZ-E"]["iso_t"]) < tao_oib_spread
    assert abs(mtz_out["MTZ-B"]["poly_t"] - mtz_out["MTZ-0"]["poly_t"]) < 0.0005  # Near-total polybaric cancellation!
    assert abs(mtz_out["MTZ-C"]["poly_t"] - mtz_out["MTZ-0"]["poly_t"]) < 0.0007

    # 12b. Inter-mineral Fe2+ partitioning sensitivity K_D(grt/ol) in {0.7, 1.0, 1.5, 2.0} on MTZ-B (Mg-jump + Maj110)
    print("    MTZ-B Fe2+ inter-mineral partitioning sensitivity K_D(grt/ol) (Fe_grt share at 21 GPa):")
    kd_out = {}
    for kd in (0.7, 1.0, 1.5, 2.0):
        def _fn_kd(P, kd_v=kd):
            xm = 0.0 if P <= 10.0 else (1.0 if P >= 17.0 else (P - 10.0) / 7.0)
            m_ol, m_px, m_gt = 0.60, 0.30 * (1.0 - xm), 0.10 + 0.30 * xm
            return (m_ol * _F_ol_mtz(P, "Mg", True) + m_px * _F_px_mtz(P) + kd_v * m_gt * (110.0 + yk_alm["b"] * P)) / (m_ol + m_px + kd_v * m_gt)
        F38k, F21k = _fn_kd(3.8), _fn_kd(21.0)
        seff_k = (F21k - F38k) / 17.2
        wgt21 = (kd * 0.40) / (0.60 + kd * 0.40)
        iso_tk = (melting_model(2172.0, 0.10, 0.10, 193+1.09*21.0, 362.0, F21k, 216+1.56*21.0, 0.05)["d_cl"]
                  - melting_model(1882.0, 0.10, 0.10, 193+1.09*3.8, 362.0, F38k, 216+1.56*3.8, 0.05)["d_cl"])
        iso_lk = (melting_model(2172.0, 0.10, 0.10, 193+luo_b2*21.0, 362+luo_b3*21.0, F21k, 216+1.56*21.0, 0.05)["d_cl"]
                  - melting_model(1882.0, 0.10, 0.10, 193+luo_b2*3.8, 362+luo_b3*3.8, F38k, 216+1.56*3.8, 0.05)["d_cl"])
        poly_tk = (_poly_mtz_gl(21.0, 3.0, _fn_kd, lambda P: 193+1.09*P, lambda P: 362.0, beta=1.0)
                   - _poly_mtz_gl(6.0, 3.0, _fn_kd, lambda P: 193+1.09*P, lambda P: 362.0, beta=1.0))
        poly_lk = (_poly_mtz_gl(21.0, 3.0, _fn_kd, lambda P: 193+luo_b2*P, lambda P: 362+luo_b3*P, beta=1.0)
                   - _poly_mtz_gl(6.0, 3.0, _fn_kd, lambda P: 193+luo_b2*P, lambda P: 362+luo_b3*P, beta=1.0))
        kd_out[kd] = dict(F21=F21k, seff=seff_k, iso_t=iso_tk, iso_l=iso_lk, poly_t=poly_tk, poly_l=poly_lk)
        print(f"      KD={kd:.1f} (Fe_grt@21={wgt21*100:4.1f}%): F21={F21k:6.2f}, s_eff={seff_k:.3f} | "
              f"Iso Tao={iso_tk:+.5f}, Luo={iso_lk:+.5f} | Poly(b=1) Tao={poly_tk:+.5f}, Luo={poly_lk:+.5f}")
    assert abs(kd_out[0.7]["iso_t"]) < tao_oib_spread and kd_out[2.0]["poly_l"] > 0.0

    print("\nALL VERIFICATION CHECKS PASSED (exit 0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
