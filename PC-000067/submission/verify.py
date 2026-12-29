#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-67 (PC-000067):
"The solar abundance discrepancy between spectroscopy and helioseismology"

Requirements: Python 3 + stdlib + numpy + scipy ONLY. Zero network, zero external files.
Reproduces every numerical result, table, algebraic identity, nonlinear stellar-evolution
audit, exact active-set QP constrained opacity fit, uncertainty-propagated helium-8B
scaling analysis, baseline+opacity(+kloc)+mixing sound-speed test against BiSON-13, and
joint 6-observable [5 global + c(0.48)] fit reported in SOLUTION.md and CHANGES.md.
"""

import math
import sys
import numpy as np
from scipy import stats

# ==============================================================================
# 0. PUBLISHED DATA & SENSITIVITY MATRICES (ALL DIRECTLY FROM OPENED SOURCES)
# ==============================================================================

# 10 solar observables order:
#   0: pp (1e10 cm^-2 s^-1), 1: pep (1e8), 2: hep (1e3), 3: 7Be (1e9), 4: 8B (1e6),
#   5: 13N (1e8), 6: 15O (1e8), 7: 17F (1e6), 8: Y_s, 9: R_cz (R_sun)
OBS10_NAMES = ["pp", "pep", "hep", "7Be", "8B", "13N", "15O", "17F", "Y_s", "R_cz"]

# B16-HZ (GS98) & B16-LZ (AGSS09met) GARSTEC SSMs:
# Source: Vinyoles et al. (2017, ApJ 835, 202, arXiv:1611.09867) Tables 3 & 4;
#         Villante & Serenelli (2021, arXiv:2101.03077) Table 3.
B16_GS98 = np.array([5.98, 1.44, 7.98, 4.93, 5.46, 2.78, 2.05, 5.29, 0.2426, 0.7116])
B16_AGSS09met = np.array([6.03, 1.46, 8.25, 4.50, 4.50, 2.04, 1.44, 3.26, 0.2317, 0.7223])

# Nuclear logarithmic derivatives alpha_{Q,I} = d ln Q / d ln I (B16-HZ):
# Source: Villante & Serenelli (2021, arXiv:2101.03077) Table 4.
# Columns: S11, S33, S34, Se7, S17, Shep, S114, S116
NUC_NAMES = ["S11", "S33", "S34", "Se7", "S17", "Shep", "S114", "S116"]
ALPHA_NUC = np.array([
    [ 0.101,  0.034, -0.066,  0.000,  0.000,  0.000, -0.006,  0.000],  # pp
    [-0.222,  0.049, -0.095,  0.000,  0.000,  0.000, -0.010,  0.000],  # pep
    [-0.104, -0.463, -0.081,  0.000,  0.000,  1.000, -0.006,  0.000],  # hep
    [-1.035, -0.440,  0.874,  0.002, -0.001,  0.000, -0.001,  0.000],  # 7Be
    [-2.665, -0.419,  0.831, -0.998,  1.028,  0.000,  0.007,  0.000],  # 8B
    [-2.114,  0.030, -0.061,  0.001,  0.000,  0.000,  0.762,  0.001],  # 13N
    [-2.916,  0.023, -0.050,  0.001,  0.000,  0.000,  1.051,  0.001],  # 15O
    [-3.072,  0.021, -0.046,  0.001,  0.000,  0.000,  0.007,  1.158],  # 17F
    [ 0.131, -0.005,  0.010,  0.000,  0.000,  0.000,  0.001,  0.000],  # Y_s
    [-0.059,  0.002, -0.004,  0.000,  0.000,  0.000,  0.000,  0.000],  # R_cz
])

# Environmental & radiative opacity derivatives (B16-HZ):
# Source: Villante & Serenelli (2021, arXiv:2101.03077) Table 5 (left).
# Opacity parametrization (Vinyoles et al. 2017, arXiv:1611.09867, Eq. 5):
#   delta_kappa(T) = kappa_a + kappa_b * x,  x = log10(T_c / T) / Delta in [0, 1], Delta = 0.9,
#   so delta_kappa(x=0) = kappa_a and delta_kappa(x=1) = kappa_a + kappa_b.
# Columns: age, diffu, lumi, kappa_a, kappa_b
ENV_NAMES = ["age", "diffu", "lumi", "kappa_a", "kappa_b"]
ALPHA_ENV = np.array([
    [-0.085, -0.013,  0.773, -0.084, -0.019],  # pp
    [-0.003, -0.018,  0.999, -0.270, -0.001],  # pep
    [-0.125, -0.039,  0.149, -0.395, -0.107],  # hep
    [ 0.753,  0.132,  3.466,  1.332,  0.380],  # 7Be
    [ 1.319,  0.278,  6.966,  2.863,  0.658],  # 8B
    [ 0.863,  0.345,  4.446,  1.592,  0.314],  # 13N
    [ 1.328,  0.395,  5.960,  2.220,  0.456],  # 15O
    [ 1.424,  0.418,  6.401,  2.427,  0.503],  # 17F
    [-0.195, -0.077,  0.351,  0.608,  0.255],  # Y_s
    [-0.081, -0.018, -0.016,  0.008, -0.079],  # R_cz
])

# Chemical composition derivatives (B16-HZ):
# Source: Villante & Serenelli (2021, arXiv:2101.03077) Table 5 (right).
# Columns: C, N, O, Ne, Mg, Si, S, Ar, Fe
EL_NAMES = ["C", "N", "O", "Ne", "Mg", "Si", "S", "Ar", "Fe"]
ALPHA_EL = np.array([
    [-0.007, -0.001, -0.005, -0.005, -0.003, -0.009, -0.006, -0.001, -0.019],  # pp
    [-0.014, -0.002, -0.011, -0.005, -0.003, -0.012, -0.013, -0.004, -0.060],  # pep
    [-0.008, -0.002, -0.024, -0.018, -0.016, -0.036, -0.027, -0.006, -0.066],  # hep
    [-0.000,  0.002,  0.057,  0.053,  0.052,  0.106,  0.075,  0.018,  0.209],  # 7Be
    [ 0.022,  0.007,  0.128,  0.102,  0.092,  0.198,  0.138,  0.034,  0.498],  # 8B
    [ 0.864,  0.154,  0.073,  0.051,  0.047,  0.110,  0.078,  0.020,  0.272],  # 13N
    [ 0.819,  0.209,  0.104,  0.075,  0.068,  0.153,  0.107,  0.027,  0.388],  # 15O
    [ 0.026,  0.007,  1.112,  0.082,  0.074,  0.167,  0.116,  0.029,  0.424],  # 17F
    [-0.008, -0.001,  0.019,  0.032,  0.032,  0.062,  0.042,  0.010,  0.084],  # Y_s
    [-0.003, -0.003, -0.024, -0.012, -0.004,  0.003,  0.005,  0.001, -0.008],  # R_cz
])

# Spectroscopic abundance compilations A(i) = log10(N_i / N_H) + 12:
#   GS98, AGSS09met: Vinyoles et al. (2017, arXiv:1611.09867) Table 1
#   AAG21:           Asplund, Amarsi & Grevesse (2021, arXiv:2105.01661) Table 2
#   MB22p:           Magg et al. (2022, arXiv:2203.02255) Table 5 (photospheric)
#   BLP25:           Bergemann, Lodders & Palme (2025, arXiv:2503.05402) Table 1
#   AG26:            Amarsi & Grevesse (Aug 2026, arXiv:2608.23155) Table 2
COMP_DEX = {
    "GS98":      np.array([8.52, 7.92, 8.83, 8.08, 7.58, 7.56, 7.20, 6.40, 7.50]),
    "AGSS09met": np.array([8.43, 7.83, 8.69, 7.93, 7.53, 7.51, 7.15, 6.40, 7.45]),
    "AAG21":     np.array([8.46, 7.83, 8.69, 8.06, 7.55, 7.51, 7.12, 6.38, 7.46]),
    "MB22p":     np.array([8.56, 7.98, 8.77, 8.15, 7.55, 7.59, 7.16, 6.50, 7.50]),
    "BLP25":     np.array([8.51, 7.94, 8.76, 8.15, 7.58, 7.56, 7.16, 6.50, 7.51]),
    "AG26":      np.array([8.47, 7.84, 8.70, 8.07, 7.56, 7.55, 7.06, 6.38, 7.46]),
}
COMP_SIG_DEX = {
    "GS98":      np.array([0.06, 0.06, 0.06, 0.06, 0.01, 0.01, 0.06, 0.06, 0.01]),
    "AGSS09met": np.array([0.05, 0.05, 0.05, 0.10, 0.01, 0.01, 0.02, 0.13, 0.01]),
    "AAG21":     np.array([0.04, 0.07, 0.04, 0.05, 0.03, 0.03, 0.03, 0.10, 0.04]),
    "MB22p":     np.array([0.05, 0.08, 0.04, 0.11, 0.05, 0.07, 0.11, 0.10, 0.06]),
    "BLP25":     np.array([0.09, 0.11, 0.05, 0.12, 0.05, 0.05, 0.11, 0.12, 0.05]),
    "AG26":      np.array([0.04, 0.07, 0.04, 0.05, 0.03, 0.04, 0.04, 0.10, 0.04]),
}
COMP_ZX = {
    "GS98":      (0.02292, 0.0014),
    "AGSS09met": (0.01780, 0.0009),
    "AAG21":     (0.01870, 0.0009),
    "AG26":      (0.01910, 0.0009),
    "BLP25":     (0.02160, 0.0017),
    "MB22p":     (0.02250, 0.0014),
}

# Nuclear S-factor shifts from B16 (Vinyoles et al. 2017) to Solar Fusion III (Acharya et al. 2025, arXiv:2405.06470):
DLN_NUC_SFIII = np.log([
    4.09 / 4.03, 5.21 / 5.21, 0.561 / 0.560, 1.0,
    20.5 / 21.3, 8.6 / 8.6, 1.68 / 1.59, 10.92 / 10.6,
])
SIG_NUC_SFIII = np.array([0.015, 0.066, 0.0507, 0.020, 0.0341, 0.302, 0.0833, 0.0403])

# Post-SFIII S114 measurement: Chen et al. (2024/2025, arXiv:2410.16086): S114 = 1.92 +/- 0.08 keV b
DLN_S114_CHEN24 = math.log(1.92 / 1.68)
SIG_S114_CHEN24 = 0.08 / 1.92

# Published B23-SFIII neutrino fluxes (Acharya et al. 2025 Table 1) + Magg et al. (2022) Table 6 (Y_s, R_cz)
# propagated with the B16->SFIII nuclear shift (+0.201% on Y_s, -0.088% on R_cz):
DLN_SFIII_SHIFT = ALPHA_NUC @ DLN_NUC_SFIII
SFIII_Y_FAC = math.exp(DLN_SFIII_SHIFT[8])
SFIII_R_FAC = math.exp(DLN_SFIII_SHIFT[9])

B23_RAW = {
    "GS98":  np.array([5.96, 1.43, 7.95, 4.85, 5.03, 2.80, 2.07, 5.35, 0.2425, 0.7122]),
    "AAG21": np.array([6.00, 1.45, 8.16, 4.52, 4.31, 2.22, 1.58, 3.40, 0.2343, 0.7197]),
    "MB22p": np.array([5.95, 1.42, 7.93, 4.88, 5.07, 3.10, 2.30, 4.70, 0.2439, 0.7123]),
}
B23_CONSISTENT = {}
for _k, _v in B23_RAW.items():
    _c = _v.copy()
    _c[8] *= SFIII_Y_FAC
    _c[9] *= SFIII_R_FAC
    B23_CONSISTENT[_k] = _c

# Exact GARSTEC B23/SF-III dataset (Herrera & Serenelli 2023, Zenodo DOI:10.5281/zenodo.10174172, SSM-variations.R):
B23_ZENODO = {
    "GS98":      np.array([5.96, 1.425, 7.94966, 4.854, 5.024799, 2.795, 2.067, 5.349739, 0.24293369, 0.7111655734]),
    "AGSS09met": np.array([6.01, 1.451, 8.21566, 4.429, 4.135059, 2.052, 1.447, 3.290205, 0.23200218, 0.7221316935]),
    "AAG21":     np.array([6.00, 1.447, 8.16095, 4.517, 4.308688, 2.221, 1.577, 3.401173, 0.23467429, 0.7188408371]),
    "MB22p":     np.array([5.95, 1.422, 7.93373, 4.875, 5.073959, 3.102, 2.304, 4.698527, 0.24369318, 0.7116922929]),
}

def get_b23_10obs(comp_name, consistent_sf3_yr=True, use_zenodo=False):
    if use_zenodo:
        bank = B23_ZENODO
    else:
        bank = B23_CONSISTENT if consistent_sf3_yr else B23_RAW
    if comp_name in bank:
        return bank[comp_name].copy()
    if comp_name in ("AG26", "AGSS09met"):
        anchor = "AAG21"
    elif comp_name == "BLP25":
        anchor = "GS98"
    else:
        raise KeyError(comp_name)
    dln_el = (COMP_DEX[comp_name] - COMP_DEX[anchor]) * math.log(10.0)
    return bank[anchor] * np.exp(ALPHA_EL @ dln_el)

# Strictly independent 5-observable set: [7Be, 8B, CNO, Y_s, R_cz]
OBS5_NAMES = ["7Be", "8B", "CNO", "Y_s", "R_cz"]
W13, W15, W17 = 2.80 / 4.9235, 2.07 / 4.9235, 0.0535 / 4.9235

def to_5obs(q10):
    return np.array([q10[3], q10[4], q10[5] + q10[6] + 0.01 * q10[7], q10[8], q10[9]])

def make_a5(a10):
    return np.vstack([a10[3], a10[4], W13 * a10[5] + W15 * a10[6] + W17 * a10[7], a10[8], a10[9]])

A5_NUC = make_a5(ALPHA_NUC)
A5_ENV = make_a5(ALPHA_ENV)
A5_EL  = make_a5(ALPHA_EL)
J_KAP5 = A5_ENV[:, 3:5]  # 5x2 opacity Jacobian wrt [kappa_a, kappa_b]

# Full nonlinear CLES evolutionary models from Buldgen et al. (2024b, arXiv:2404.10478, Tables 1 & 2, MB22):
CLES_B24 = {
    "OPAL_SSM":       np.array([4.95, 5.53, 6.21, 0.2460, 0.7173]),
    "OPLIB_SSM":      np.array([4.61, 4.58, 5.45, 0.2404, 0.7142]),
    "OPAL_DR":        np.array([4.77, 5.12, 5.58, 0.2545, 0.7210]),
    "OPLIB_DR":       np.array([4.44, 4.24, 4.92, 0.2484, 0.7185]),
    "OPAL_DR_OPAC":   np.array([4.77, 5.13, 5.57, 0.2546, 0.7136]),  # +11% localized BCZ bump exp(-150*(logT-6.33)^2)
    "OPLIB_DR_OPAC":  np.array([4.45, 4.25, 4.92, 0.2485, 0.7132]),  # +8%  localized BCZ bump exp(-150*(logT-6.33)^2)
}

# Localized BCZ opacity response column (per +100% bump at BCZ, log10 T = 6.33):
_kloc_opal  = np.log(CLES_B24["OPAL_DR_OPAC"] / CLES_B24["OPAL_DR"]) / 0.11
_kloc_oplib = np.log(CLES_B24["OPLIB_DR_OPAC"] / CLES_B24["OPLIB_DR"]) / 0.08
COL_KLOC = 0.5 * (_kloc_opal + _kloc_oplib)

# Villante (2010, ApJ 724, 98, arXiv:1006.3875, Table 2) two-zone opacity kernels (split at r_c = 0.3 R_sun):
COL_KIN  = np.array([0.85, 1.93, 0.57 * 1.14 + 0.43 * 1.65, 0.073 / 0.232, +0.12])
COL_KOUT = np.array([0.41, 0.75, 0.57 * 0.28 + 0.43 * 0.50, 0.069 / 0.232, -0.14])

# All 6 published Li/Be-calibrated turbulent-mixing (TM) shift vectors Delta ln Q = ln(Q_NSSM / Q_SSM):
TM_MODELS = {
    "B24_OPAL_DR":  np.log(CLES_B24["OPAL_DR"] / CLES_B24["OPAL_SSM"]),
    "B24_OPLIB_DR": np.log(CLES_B24["OPLIB_DR"] / CLES_B24["OPLIB_SSM"]),
    "B23_OP_DTR":   np.log([4.73 / 4.89, 5.04 / 5.42, 5.53 / 6.11, 0.2522 / 0.2443, 0.7182 / 0.7148]),
    "B23_OP_DT5":   np.log([4.76 / 4.89, 5.10 / 5.42, 5.63 / 6.11, 0.2503 / 0.2443, 0.7174 / 0.7148]),
    "LSM_diff072":  A5_ENV[:, 1] * math.log(0.72),
    "LSM_diff060":  A5_ENV[:, 1] * math.log(0.60),
}
TM_FIDUCIAL = 0.5 * (TM_MODELS["B24_OPAL_DR"] + TM_MODELS["B24_OPLIB_DR"])

# Observational datasets for [7Be (1e9), 8B (1e6), CNO (1e8), Y_s, R_cz]:
OBS_GG24_BA04  = np.array([4.93, 5.20, 6.065, 0.2485, 0.7130])
SIG_GG24_BA04  = np.array([0.09, 0.10, 0.75,  0.0035, 0.0010]) / OBS_GG24_BA04

OBS_GG24_AG26Y = np.array([4.93, 5.20, 6.065, 0.2506, 0.7130])
SIG_GG24_AG26Y = np.array([0.09, 0.10, 0.75,  0.0042, 0.0010]) / OBS_GG24_AG26Y

OBS_GG24_B26Y  = np.array([4.93, 5.20, 6.065, 0.2575, 0.7130])
SIG_GG24_B26Y  = np.array([0.09, 0.10, 0.75,  0.0025, 0.0010]) / OBS_GG24_B26Y

OBS_BX_BA04    = np.array([4.80, 5.16, 6.70,  0.2485, 0.7130])
SIG_BX_BA04    = np.array([0.23, 0.11, 1.00,  0.0035, 0.0010]) / OBS_BX_BA04

ZX_SEIS, SIG_ZX_SEIS = 0.0187, 0.0012

# ------------------------------------------------------------------------------
# 5-RADIUS SOUND-SPEED PROFILE DATA (FROM OPENED PRIMARY SOURCES)
# ------------------------------------------------------------------------------
# Radii of the 5 Vinyoles et al. (2017, arXiv:1611.09867, Fig. 7) sound-speed opacity kernels:
R5_CS = np.array([0.06, 0.15, 0.28, 0.48, 0.66])

# Sound-speed opacity Jacobian J_C5[i, j] = d ln c(r_i) / d p_j for p = [kappa_a, kappa_b, kappa_loc],
# integrated via Vinyoles et al. (2017) Eq. (A.2) from the vector kernels in Fig. 7 (arXiv:1611.09867)
# with x = (7.19 - log10 T) / 0.9 and Buldgen et al. (2024b) Eq. (1) g(T) = exp(-150*(log10 T - 6.33)^2).
# Normalization cross-checked against Villante & Serenelli (2021) Table 5 via Fig. 8/9 to 0.2-1%.
J_C5 = np.array([
    [-0.011626, -0.011884, -0.000030],  # r = 0.06 R_sun
    [-0.005172, -0.009991, -0.000256],  # r = 0.15 R_sun
    [-0.006829, -0.002869, -0.001120],  # r = 0.28 R_sun
    [-0.008877, +0.022249, -0.000234],  # r = 0.48 R_sun (k_loc kernel ~ 0!)
    [-0.007063, +0.039256, +0.025411],  # r = 0.66 R_sun
])

# Total helioseismic sound-speed inversion errors sigma_inv(r_i) (BiSON-13 frequency + reference-model
# + inversion-parameter errors) from Vinyoles et al. (2017, arXiv:1611.09867, Fig. 3 solid black curve):
SIG_INV5 = np.array([0.0024161, 0.0013458, 0.0003265, 0.0003240, 0.0005638])

# Baseline B23/SF-III log sound-speed residuals ln(c_obs / c_base) at R5_CS:
# Source: Herrera & Serenelli (2023, Zenodo DOI:10.5281/zenodo.10174172) struct+nu_SF3_*.dat vs Cs_obs.dat
#         (BiSON-13 inversion), with AG26 and BLP25 shifted from AAG21 and GS98 via dlnc_dlnz_*.dat.
BASE_DC5 = {
    "GS98":      np.array([0.003479,  0.000946, 0.001333, -0.000227, 0.002326]),
    "AGSS09met": np.array([0.001099, -0.000767, 0.001158,  0.003945, 0.009225]),
    "AAG21":     np.array([0.001620, -0.000254, 0.001480,  0.002390, 0.006844]),
    "AG26":      np.array([0.001754, -0.000062, 0.001562,  0.001732, 0.006148]),
    "BLP25":     np.array([0.003209,  0.000849, 0.001590, -0.000678, 0.002314]),
    "MB22p":     np.array([0.003557,  0.001045, 0.001422, -0.000230, 0.002653]),
}

# Sound-speed non-opacity partial logarithmic derivatives d ln c(r_i) / d ln I at R5_CS:
# Source: Herrera & Serenelli (2023, Zenodo DOI:10.5281/zenodo.10174172, PLD/dlnc_dlnz_aag21.dat).
# Embedded into the same 8 nuclear, 5 environmental, and 9 elemental columns as A5_NUC, A5_ENV, A5_EL.
A_C5_NUC = np.array([
    [-0.129391,  0.003418, -0.006676, 0.0, 0.0, 0.0, -0.000521, 0.0],
    [-0.086209,  0.001145, -0.002301, 0.0, 0.0, 0.0, -0.000259, 0.0],
    [-0.009887,  0.000319, -0.000515, 0.0, 0.0, 0.0, -0.000073, 0.0],
    [ 0.039147, -0.000572,  0.001039, 0.0, 0.0, 0.0,  0.000081, 0.0],
    [ 0.059331, -0.000922,  0.001683, 0.0, 0.0, 0.0,  0.000145, 0.0],
])
A_C5_ENV = np.array([
    [-0.058658, -0.004246, 0.001098, 0.0, 0.0],
    [-0.009484, -0.002197, 0.033406, 0.0, 0.0],
    [ 0.010949,  0.000447, 0.016094, 0.0, 0.0],
    [ 0.032913,  0.005252, 0.007378, 0.0, 0.0],
    [ 0.039828,  0.006087, 0.006375, 0.0, 0.0],
])
A_C5_EL = np.array([
    [-0.000412, -0.000237, -0.002029, -0.001613, -0.001263, -0.002586, -0.001679, 0.0, -0.000312],
    [-0.000320, -0.000137, -0.001428, -0.001400, -0.001253, -0.002058, -0.000742, 0.0, -0.000402],
    [-0.000063, -0.000017, -0.000190, -0.000414,  0.000052,  0.001413,  0.001429, 0.0, -0.001941],
    [-0.000512,  0.000046,  0.003607,  0.004713,  0.003758,  0.002304, -0.001288, 0.0,  0.003723],
    [ 0.000410,  0.000963,  0.009583,  0.006425,  0.002263, -0.001085, -0.002482, 0.0,  0.004722],
])

# ==============================================================================
# HELPER FUNCTIONS (INCLUDING EXACT ACTIVE-SET CONVEX QP SOLVER)
# ==============================================================================

def build_cov(A_nuc, A_env, A_el, sig_obs, comp_name=None, diff_err=0.0,
              s11_err=0.015, s114_err=0.0833, rho_BeB=0.0, custom_comp_sig_dex=None):
    snuc = SIG_NUC_SFIII.copy()
    snuc[0] = s11_err
    snuc[6] = s114_err
    senv = np.array([0.0044, diff_err, 0.004, 0.0, 0.0])  # age=0.44%, lumi=0.4% (Vinyoles 2017)
    C_exp = np.diag(sig_obs**2)
    if len(sig_obs) >= 2 and rho_BeB != 0.0:
        C_exp[0, 1] = C_exp[1, 0] = rho_BeB * sig_obs[0] * sig_obs[1]
    C = C_exp + A_nuc @ np.diag(snuc**2) @ A_nuc.T + A_env @ np.diag(senv**2) @ A_env.T
    if custom_comp_sig_dex is not None:
        sel = custom_comp_sig_dex * math.log(10.0)
        C = C + A_el @ np.diag(sel**2) @ A_el.T
    elif comp_name is not None:
        sel = COMP_SIG_DEX[comp_name] * math.log(10.0)
        C = C + A_el @ np.diag(sel**2) @ A_el.T
    return C

def build_cov5(sig_obs, comp_name=None, diff_err=0.0, s11_err=0.015,
               s114_err=0.0833, rho_BeB=0.0, custom_comp_sig_dex=None):
    return build_cov(A5_NUC, A5_ENV, A5_EL, sig_obs, comp_name=comp_name,
                     diff_err=diff_err, s11_err=s11_err, s114_err=s114_err,
                     rho_BeB=rho_BeB, custom_comp_sig_dex=custom_comp_sig_dex)

def gls_fit(y, J, C):
    Cinv = np.linalg.inv(C)
    cov_p = np.linalg.inv(J.T @ Cinv @ J)
    ph = cov_p @ (J.T @ Cinv @ y)
    r = y - J @ ph
    chi2 = float(r @ Cinv @ r)
    return chi2, ph, np.sqrt(np.diag(cov_p)), cov_p

def gls_fit_ineq(y, J, C, A_ineq):
    """
    Exact global active-set KKT solver for strictly convex QP:
        min_p (y - J p)^T C^{-1} (y - J p)   subject to   A_ineq @ p >= 0.
    Enumerates all 2^m candidate active constraint sets (m <= 3), verifies primal
    feasibility (A_ineq @ p >= 0) and dual feasibility (Lagrange multipliers >= 0).
    """
    Cinv = np.linalg.inv(C)
    H = J.T @ Cinv @ J
    g = J.T @ Cinv @ y
    m, n = A_ineq.shape
    best_chi2, best_p, best_act = float("inf"), None, None
    for mask in range(1 << m):
        act = [i for i in range(m) if (mask >> i) & 1]
        if len(act) > n:
            continue
        if len(act) == 0:
            p = np.linalg.solve(H, g)
            lam = np.array([])
        else:
            A = A_ineq[act]
            if np.linalg.matrix_rank(A) < len(act):
                continue
            KKT = np.block([[H, -A.T], [A, np.zeros((len(act), len(act)))]])
            rhs = np.concatenate([g, np.zeros(len(act))])
            sol = np.linalg.solve(KKT, rhs)
            p, lam = sol[:n], sol[n:]
            if np.any(lam < -1e-11):
                continue
        if np.all(A_ineq @ p >= -1e-11):
            r = y - J @ p
            c2 = float(r @ Cinv @ r)
            if c2 < best_chi2:
                best_chi2, best_p, best_act = c2, p, act
    assert best_p is not None, "Active-set QP failed to find feasible KKT optimum"
    return best_chi2, best_p, best_act

def get_ncn(dex):
    return (10.0**(dex[0] - 12.0) + 10.0**(dex[1] - 12.0)) * 1e4

def get_ncn_err(dex, sig_dex):
    nc = 10.0**(dex[0] - 12.0) * 1e4
    nn = 10.0**(dex[1] - 12.0) * 1e4
    return math.hypot(nc * sig_dex[0] * math.log(10.0), nn * sig_dex[1] * math.log(10.0))

# Linear inequality constraint matrices A_ineq @ p >= 0:
A_NONNEG_2LIN = np.array([[1.0, 0.0], [1.0, 1.0]])                     # ka >= 0, ka + kb >= 0
A_NONNEG_2Z   = np.eye(2)                                              # kin >= 0, kout >= 0
A_NONNEG_3    = np.array([[1.0, 0.0, 0.0], [1.0, 1.0, 0.0], [0.0, 0.0, 1.0]])  # ka>=0, ka+kb>=0, kloc>=0
A_MONO_3      = np.eye(3)                                              # ka>=0, kb>=0, kloc>=0 (outward-increasing)

# ==============================================================================
# SECTION 1: LSM VALIDATION, ZENODO B23 CROSS-CHECK & AG26/BLP25 PREDICTIONS
# ==============================================================================
print("=" * 92)
print("SECTION 1: LSM VALIDATION, SFIII & ZENODO B23 CROSS-CHECK, AND FIRST AG26/BLP25 PREDICTIONS")
print("=" * 92)

pred_b16_a09 = B16_GS98 * np.exp(ALPHA_EL @ ((COMP_DEX["AGSS09met"] - COMP_DEX["GS98"]) * math.log(10.0)))
rel_b16 = (pred_b16_a09 - B16_AGSS09met) / B16_AGSS09met * 100.0
max_b16_err = float(np.max(np.abs(rel_b16)))
print(f"1A. B16-GS98 -> B16-AGSS09met max abs error across 10 observables: {max_b16_err:.2f}%")
assert max_b16_err < 0.60

print("1B. B23-GS98 -> B23-AAG21 & B23-MB22p (5 primary observables):")
for cname in ("AAG21", "MB22p"):
    pred10 = B23_CONSISTENT["GS98"] * np.exp(ALPHA_EL @ ((COMP_DEX[cname] - COMP_DEX["GS98"]) * math.log(10.0)))
    err5 = (to_5obs(pred10) - to_5obs(B23_CONSISTENT[cname])) / to_5obs(B23_CONSISTENT[cname]) * 100.0
    print(f"    GS98 -> {cname:5s}: max abs err = {np.max(np.abs(err5)):.2f}%  "
          + ", ".join(f"{n}:{e:+.2f}%" for n, e in zip(OBS5_NAMES, err5)))
    assert np.max(np.abs(err5)) < 0.65

# 1C: SFIII shift validation vs T. Sandron et al. (2026, arXiv:2605.20366) & Herrera & Serenelli (2023, Zenodo)
dln_sf2_sf3 = ALPHA_NUC @ np.log([4.09 / 4.01, 1.0, 0.561 / 0.560, 1.0, 20.5 / 20.8, 1.0, 1.68 / 1.66, 10.92 / 10.6])
cles_sf3_y = 0.5 * (math.log(0.2379 / 0.2372) + math.log(0.2466 / 0.2459))
cles_sf3_r = 0.5 * (math.log(0.7219 / 0.7229) + math.log(0.7163 / 0.7173))
print(f"1C. SFII->SFIII shift on (Y_s, R_cz): LSM=({dln_sf2_sf3[8]*100:+.3f}%, {dln_sf2_sf3[9]*100:+.3f}%) "
      f"vs CLES T. Sandron+26=({cles_sf3_y*100:+.3f}%, {cles_sf3_r*100:+.3f}%)")
print("    Cross-check of SFIII-shifted Magg22 (Y_s, R_cz) vs exact Herrera & Serenelli (2023) Zenodo B23:")
for cname in ("GS98", "AAG21", "MB22p"):
    dy_z = (B23_CONSISTENT[cname][8] - B23_ZENODO[cname][8]) / B23_ZENODO[cname][8] * 100.0
    dr_z = (B23_CONSISTENT[cname][9] - B23_ZENODO[cname][9]) / B23_ZENODO[cname][9] * 100.0
    print(f"      {cname:6s}: Y_s diff={dy_z:+.3f}% ({B23_CONSISTENT[cname][8]:.4f} vs {B23_ZENODO[cname][8]:.4f}) | "
          f"R_cz diff={dr_z:+.3f}% ({B23_CONSISTENT[cname][9]:.4f} vs {B23_ZENODO[cname][9]:.4f})")
    assert abs(dy_z) < 0.35 and abs(dr_z) < 0.10

# 1D: First B23-SFIII SSM predictions for AG26 & BLP25
ag26_from_aag21 = get_b23_10obs("AG26", consistent_sf3_yr=True)
ag26_from_gs98  = B23_CONSISTENT["GS98"] * np.exp(ALPHA_EL @ ((COMP_DEX["AG26"] - COMP_DEX["GS98"]) * math.log(10.0)))
ag26_anchor_diff = float(np.max(np.abs((to_5obs(ag26_from_aag21) - to_5obs(ag26_from_gs98)) / to_5obs(ag26_from_aag21))) * 100.0)
blp25_from_gs98  = get_b23_10obs("BLP25", consistent_sf3_yr=True)
blp25_from_mb22p = B23_CONSISTENT["MB22p"] * np.exp(ALPHA_EL @ ((COMP_DEX["BLP25"] - COMP_DEX["MB22p"]) * math.log(10.0)))
blp25_anchor_diff = float(np.max(np.abs((to_5obs(blp25_from_gs98) - to_5obs(blp25_from_mb22p)) / to_5obs(blp25_from_gs98))) * 100.0)
print("1D. First B23-SFIII SSM Predictions (consistent SFIII Y_s, R_cz):")
for label, vec in [("AG26  (anchored to B23-AAG21)", ag26_from_aag21),
                   ("BLP25 (anchored to B23-GS98) ", blp25_from_gs98)]:
    cno_tot = vec[5] + vec[6] + 0.01 * vec[7]
    print(f"    {label}: pp={vec[0]:.3f}, pep={vec[1]:.3f}, 7Be={vec[3]:.3f}, 8B={vec[4]:.3f}, "
          f"13N={vec[5]:.3f}, 15O={vec[6]:.3f}, 17F={vec[7]:.3f} (CNO={cno_tot:.3f}), Y_s={vec[8]:.4f}, R_cz={vec[9]:.4f}")
print(f"    Anchor invariance on 5 primary obs: AG26={ag26_anchor_diff:.2f}% | BLP25={blp25_anchor_diff:.2f}%")
assert ag26_anchor_diff < 0.35 and blp25_anchor_diff < 0.55

# ==============================================================================
# SECTION 2: EXACT 3D OPACITY-INVARIANT NULLSPACE & GLS PROJECTION THEOREM
# ==============================================================================
print("\n" + "=" * 92)
print("SECTION 2: EXACT 3D OPACITY-INVARIANT LEFT NULLSPACE & HELIUM-8B SCALING INVARIANT")
print("=" * 92)

M_RB = np.array([J_KAP5[1], J_KAP5[4]]).T
c_YRB   = -np.linalg.solve(M_RB, J_KAP5[3])
c_BeRB  = -np.linalg.solve(M_RB, J_KAP5[0])
c_CNORB = -np.linalg.solve(M_RB, J_KAP5[2])

v_YRB   = np.array([0.0, c_YRB[0],   0.0, 1.0, c_YRB[1]])
v_BeRB  = np.array([1.0, c_BeRB[0],  0.0, 0.0, c_BeRB[1]])
v_CNORB = np.array([0.0, c_CNORB[0], 1.0, 0.0, c_CNORB[1]])
N_NULL  = np.vstack([v_YRB, v_BeRB, v_CNORB])

null_res = float(np.max(np.abs(N_NULL @ J_KAP5)))
assert null_res < 1e-14 and np.linalg.matrix_rank(N_NULL) == 3

r_YB = J_KAP5[3, 0] / J_KAP5[1, 0]  # 0.608 / 2.863 = 0.212365
v_YB = np.array([0.0, -r_YB, 0.0, 1.0, 0.0])

print(f"Exact left-nullspace residual ||N J_kappa||_inf = {null_res:.2e} (rank = 3)")
for name, vec in [
    ("I_YRB   = ln(Y_s) + cB*ln(8B) + cR*ln(R_cz)", v_YRB),
    ("I_BeRB  = ln(7Be) + cB*ln(8B) + cR*ln(R_cz)", v_BeRB),
    ("I_CNOab = ln(CNO) + cB*ln(8B) + cR*ln(R_cz)", v_CNORB),
    ("I_YB    = ln(Y_s) - r*ln(8B)               ", v_YB),
]:
    print(f"  {name}: coeffs=[{vec[0]:+.4f},{vec[1]:+.4f},{vec[2]:+.4f},{vec[3]:+.4f},{vec[4]:+.4f}] | "
          f"ka={vec@J_KAP5[:,0]:+.4f}, kb={vec@J_KAP5[:,1]:+.4f}, kloc={vec@COL_KLOC:+.4f}, "
          f"TM={vec@TM_FIDUCIAL*100:+.2f}%, C+N={(vec@A5_EL)[:2].sum():+.4f}, allZ={(vec@A5_EL).sum():+.4f}")

assert abs(v_YB @ J_KAP5[:, 0]) < 1e-15 and abs(v_YB @ COL_KLOC) < 1e-3
assert abs((v_YB @ J_KAP5[:, 1]) - 0.1153) < 5e-4 and abs((v_YB @ A5_EL).sum()) < 0.015

q_ag26_5 = to_5obs(ag26_from_aag21)
C_ag26 = build_cov5(SIG_GG24_BA04, comp_name="AG26", diff_err=0.0)
y_ag26_tm = np.log(OBS_GG24_BA04) - np.log(q_ag26_5) - TM_FIDUCIAL
chi2_gls, kh_ag26, sk_ag26, cov_k_ag26 = gls_fit(y_ag26_tm, J_KAP5, C_ag26)
z_null = N_NULL @ y_ag26_tm
C_null = N_NULL @ C_ag26 @ N_NULL.T
chi2_null = float(z_null @ np.linalg.inv(C_null) @ z_null)
print(f"GLS-Nullspace Projection Identity check (AG26+TM): chi2_GLS={chi2_gls:.10f}, "
      f"chi2_null={chi2_null:.10f}, |diff|={abs(chi2_gls - chi2_null):.2e}")
assert abs(chi2_gls - chi2_null) < 1e-12

# ==============================================================================
# SECTION 3: FULL NONLINEAR STELLAR-EVOLUTION AUDIT
# ==============================================================================
print("\n" + "=" * 92)
print("SECTION 3: FULL NONLINEAR STELLAR-EVOLUTION AUDIT (GARSTEC B16/B23 & CLES B24)")
print("=" * 92)

nl_pairs = [
    ("GARSTEC B16: AGSS09met vs GS98 (dZ/Z=-22%)",   to_5obs(B16_AGSS09met),           to_5obs(B16_GS98)),
    ("GARSTEC B23: AAG21 vs GS98 (dZ/Z=-18%)",       to_5obs(B23_CONSISTENT["AAG21"]), to_5obs(B23_CONSISTENT["GS98"])),
    ("GARSTEC B23: MB22p vs GS98 (reweighted Z)",    to_5obs(B23_CONSISTENT["MB22p"]), to_5obs(B23_CONSISTENT["GS98"])),
    ("CLES B24 MB22 SSM: OPLIB vs OPAL (opac tbl)",  CLES_B24["OPLIB_SSM"],            CLES_B24["OPAL_SSM"]),
    ("CLES B24 OPAL D_R: +11% BCZ bump vs base",     CLES_B24["OPAL_DR_OPAC"],         CLES_B24["OPAL_DR"]),
    ("CLES B24 OPLIB D_R: +8% BCZ bump vs base",     CLES_B24["OPLIB_DR_OPAC"],        CLES_B24["OPLIB_DR"]),
    ("CLES B24 OPAL: D_R (TM) vs SSM (Li/Be mix)",   CLES_B24["OPAL_DR"],              CLES_B24["OPAL_SSM"]),
    ("CLES B24 OPLIB: D_R (TM) vs SSM (Li/Be mix)",  CLES_B24["OPLIB_DR"],             CLES_B24["OPLIB_SSM"]),
]
for lbl, q2, q1 in nl_pairs:
    dl = np.log(q2 / q1)
    print(f"  {lbl:44s} | dI_YB={v_YB@dl*100:+6.2f}%  dI_YRB={v_YRB@dl*100:+6.2f}%  "
          f"dI_BeRB={v_BeRB@dl*100:+6.2f}%  dI_CNOab={v_CNORB@dl*100:+6.2f}%")

assert abs(v_YB @ np.log(to_5obs(B16_AGSS09met) / to_5obs(B16_GS98))) < 0.006
assert abs(v_YB @ np.log(CLES_B24["OPAL_DR_OPAC"] / CLES_B24["OPAL_DR"])) < 0.0005
assert abs(v_CNORB @ np.log(CLES_B24["OPLIB_SSM"] / CLES_B24["OPAL_SSM"])) < 0.006

# ==============================================================================
# SECTION 4: CLASSIC 2-PARAMETER LINEAR OPACITY-COMPOSITION DEGENERACY BREAKDOWN
# ==============================================================================
print("\n" + "=" * 92)
print("SECTION 4: 2-PARAMETER LINEAR OPACITY FIT (SSM vs NSSM) — 5 GLOBAL OBSERVABLES")
print("=" * 92)

COMPS = ["GS98", "AGSS09met", "AAG21", "AG26", "BLP25", "MB22p"]
J_KALOC = np.column_stack([A5_ENV[:, 3], COL_KLOC])
J_2ZONE = np.column_stack([COL_KIN, COL_KOUT])
J_3OPAC = np.column_stack([A5_ENV[:, 3], A5_ENV[:, 4], COL_KLOC])

def run_2p_table(title, obs, sig_obs, tm_vec, diff_err, use_zenodo=False):
    print(f"\n--- {title} ---")
    out = {}
    for c in COMPS:
        q5 = to_5obs(get_b23_10obs(c, consistent_sf3_yr=True, use_zenodo=use_zenodo))
        C = build_cov5(sig_obs, comp_name=c, diff_err=diff_err)
        y = np.log(obs) - np.log(q5) - tm_vec
        chi2_0 = float(y @ np.linalg.inv(C) @ y)
        chi2_m, kh, sk, cov_k = gls_fit(y, J_KAP5, C)
        p_val = float(stats.chi2.sf(chi2_m, 3))
        zn = N_NULL @ y
        Cn = N_NULL @ C @ N_NULL.T
        w2 = np.linalg.solve(np.linalg.cholesky(Cn), zn)**2
        assert abs(np.sum(w2) - chi2_m) < 1e-11
        out[c] = (chi2_0, chi2_m, p_val, kh, sk, w2, Cn)
        print(f"  {c:9s}: c2_0={chi2_0:6.2f} | c2_min(3d)={chi2_m:5.2f} (p={p_val:.4f}) | "
              f"ka={kh[0]*100:+5.1f}+/-{sk[0]*100:3.1f}%, kb={kh[1]*100:+5.1f}+/-{sk[1]*100:3.1f}% | "
              f"w2=[{w2[0]:4.2f},{w2[1]:4.2f},{w2[2]:4.2f}]")
    return out

res_ssm_gg24  = run_2p_table("4A. SSM (no TM, 15% diffu err) [GG24 + BA04]",
                             OBS_GG24_BA04, SIG_GG24_BA04, np.zeros(5), 0.15)
res_nssm_gg24 = run_2p_table("4B. NSSM (CLES Li/Be TM, 0% diffu err) [GG24 + BA04]",
                             OBS_GG24_BA04, SIG_GG24_BA04, TM_FIDUCIAL, 0.0)
res_nssm_zen  = run_2p_table("4C. Cross-check: Exact Zenodo B23 baselines (NSSM) [GG24 + BA04]",
                             OBS_GG24_BA04, SIG_GG24_BA04, TM_FIDUCIAL, 0.0, use_zenodo=True)
res_nssm_bx   = run_2p_table("4D. NSSM (CLES Li/Be TM) [Borexino-final CNO + OG21 + BA04]",
                             OBS_BX_BA04, SIG_BX_BA04, TM_FIDUCIAL, 0.0)
res_nssm_agY  = run_2p_table("4E. NSSM (CLES Li/Be TM) [GG24 + AG26 7-study Y_s=0.2506]",
                             OBS_GG24_AG26Y, SIG_GG24_AG26Y, TM_FIDUCIAL, 0.0)
res_nssm_b26Y = run_2p_table("4F. NSSM (CLES Li/Be TM) [GG24 + Buldgen+26 Y_s=0.2575]",
                             OBS_GG24_B26Y, SIG_GG24_B26Y, TM_FIDUCIAL, 0.0)

assert res_ssm_gg24["AG26"][1] < 3.6 and res_ssm_gg24["AG26"][2] > 0.30
assert abs(res_nssm_gg24["AG26"][1] - 10.62) < 0.02 and res_nssm_gg24["AG26"][2] < 0.015
assert abs(res_nssm_gg24["AG26"][1] - res_nssm_zen["AG26"][1]) < 0.20

# ==============================================================================
# SECTION 5: CORRECTED NON-NEGATIVE OPACITY CONE (REVIEWER POINT 1) & ROBUSTNESS
# ==============================================================================
print("\n" + "=" * 92)
print("SECTION 5: CORRECTED NON-NEGATIVE OPACITY CONE (ka>=0, ka+kb>=0, kloc>=0) vs MONOTONE (kb>=0)")
print("=" * 92)

print("5A. 5-Observable Opacity Basis Comparison under NSSM [GG24 + BA04]:")
basis_store = {}
for bname, J, A_con in [
    ("2-param linear (ka, kb) unconstrained",             J_KAP5,  None),
    ("2-param linear NON-NEGATIVE (ka>=0, ka+kb>=0)",     J_KAP5,  A_NONNEG_2LIN),
    ("2-param localized (ka, kloc) unconstrained",        J_KALOC, None),
    ("2-zone Villante10 (kin, kout) unconstrained",       J_2ZONE, None),
    ("2-zone Villante10 NON-NEGATIVE (kin>=0, kout>=0)",  J_2ZONE, A_NONNEG_2Z),
    ("3-param (ka, kb, kloc) unconstrained",              J_3OPAC, None),
    ("3-param NON-NEGATIVE (ka>=0, ka+kb>=0, kloc>=0)",   J_3OPAC, A_NONNEG_3),
    ("3-param MONOTONE (ka>=0, kb>=0, kloc>=0)",          J_3OPAC, A_MONO_3),
]:
    print(f"  -- {bname} --")
    dof5 = 5 - J.shape[1]
    basis_store[bname] = {}
    for c in ("AGSS09met", "AAG21", "AG26", "BLP25", "MB22p"):
        q5 = to_5obs(get_b23_10obs(c))
        C = build_cov5(SIG_GG24_BA04, comp_name=c, diff_err=0.0)
        y = np.log(OBS_GG24_BA04) - np.log(q5) - TM_FIDUCIAL
        if A_con is None:
            c5, ph, _, _ = gls_fit(y, J, C)
            act = []
        else:
            c5, ph, act = gls_fit_ineq(y, J, C, A_con)
        zx_m, zx_s = COMP_ZX[c]
        c_zx = ((zx_m - ZX_SEIS) / math.hypot(SIG_ZX_SEIS, zx_s))**2
        c_tot = c5 + c_zx
        p5 = float(stats.chi2.sf(c5, dof5))
        pz = float(stats.chi2.sf(c_tot, dof5 + 1))
        basis_store[bname][c] = (c5, c_zx, c_tot, ph, p5, pz, act)
        pstr = ", ".join(f"{v*100:+5.1f}%" for v in ph)
        print(f"    {c:9s}: c2_5({dof5}d)={c5:5.2f} (p={p5:.4f}) | +G1({dof5+1}d)={c_tot:5.2f} "
              f"(p={pz:.4f}, dZ={c_zx:4.2f}) | p=[{pstr}] act={act}")

# Verify exact Reviewer Point 1 assertions:
# 1. Under true non-negative condition (ka>=0, ka+kb>=0, kloc>=0), AG26 chi2_5 falls from 7.42 to 6.05
assert abs(basis_store["3-param MONOTONE (ka>=0, kb>=0, kloc>=0)"]["AG26"][0] - 7.42) < 0.02
assert abs(basis_store["3-param NON-NEGATIVE (ka>=0, ka+kb>=0, kloc>=0)"]["AG26"][0] - 6.05) < 0.02
# 2. Adding Gamma1 Z/X yields p(3 dof) > 0.05 for ALL FIVE compositions under true 3-param non-negative cone!
for c in ("AGSS09met", "AAG21", "AG26", "BLP25", "MB22p"):
    assert basis_store["3-param NON-NEGATIVE (ka>=0, ka+kb>=0, kloc>=0)"][c][5] > 0.05
# 3. 2-param linear non-negative is UNCHANGED for AGSS09met, AAG21, AG26 (optima already satisfy ka>0, kb>0):
for c in ("AGSS09met", "AAG21", "AG26"):
    assert abs(basis_store["2-param linear (ka, kb) unconstrained"][c][0]
               - basis_store["2-param linear NON-NEGATIVE (ka>=0, ka+kb>=0)"][c][0]) < 1e-10

# Also print 3-param non-negative cross-check for exact Zenodo B23 and Borexino-final:
print("\n5B. 3-param NON-NEGATIVE cross-checks (Exact Zenodo B23 & Borexino-final):")
for lbl, obs_v, sig_v, use_z in [
    ("Exact Zenodo B23 [GG24+BA04]", OBS_GG24_BA04, SIG_GG24_BA04, True),
    ("Borexino-final   [Bx+BA04]  ", OBS_BX_BA04,   SIG_BX_BA04,   False),
]:
    parts = []
    for c in ("AGSS09met", "AAG21", "AG26", "BLP25", "MB22p"):
        q5 = to_5obs(get_b23_10obs(c, use_zenodo=use_z))
        C = build_cov5(sig_v, comp_name=c, diff_err=0.0)
        y = np.log(obs_v) - np.log(q5) - TM_FIDUCIAL
        c5, _, _ = gls_fit_ineq(y, J_3OPAC, C, A_NONNEG_3)
        zx_m, zx_s = COMP_ZX[c]
        c_tot = c5 + ((zx_m - ZX_SEIS) / math.hypot(SIG_ZX_SEIS, zx_s))**2
        parts.append(f"{c}:{c5:.2f}(+G1={c_tot:.2f},p={stats.chi2.sf(c_tot,3):.3f})")
    print(f"    {lbl}: " + " | ".join(parts))

print("\n5C. Sensitivity to rho(7Be, 8B) in [-0.5, 0] and S11 error (0.5% vs 1.5%) [AG26+TM, 2-param linear]:")
for s11_e in (0.005, 0.015):
    c_vals = []
    for rho in (-0.5, -0.3, 0.0):
        C_r = build_cov5(SIG_GG24_BA04, comp_name="AG26", diff_err=0.0, s11_err=s11_e, rho_BeB=rho)
        c_ab, _, _, _ = gls_fit(y_ag26_tm, J_KAP5, C_r)
        c_vals.append(c_ab)
    print(f"    s11={s11_e*100:.1f}%: chi2_ab across rho in [-0.5, 0] = [{min(c_vals):.2f}, {max(c_vals):.2f}]")
    assert max(c_vals) - min(c_vals) < 0.05

# ==============================================================================
# SECTION 6: UNCERTAINTY-PROPAGATED HELIUM-8B SCALING RELATION (REVIEWER POINT 2)
# ==============================================================================
print("\n" + "=" * 92)
print("SECTION 6: UNCERTAINTY-PROPAGATED HELIUM-8B SCALING RELATION (NO 'UNIVERSAL FLOOR')")
print("=" * 92)

sig_8B_tot = math.sqrt(C_ag26[1, 1])
sig_8B_nuc = math.sqrt(float((A5_NUC[1]**2 * SIG_NUC_SFIII**2).sum()))
sig_8B_el  = math.sqrt(float((A5_EL[1]**2 * (COMP_SIG_DEX["AG26"] * math.log(10.0))**2).sum()))
sig_8B_exp = SIG_GG24_BA04[1]

C_ag26_noYexp = C_ag26.copy()
C_ag26_noYexp[3, 3] -= SIG_GG24_BA04[3]**2
sig_lnYpred_ag26 = math.sqrt(float(v_YB @ C_ag26_noYexp @ v_YB))
sig_Iyb_ba04 = math.sqrt(float(v_YB @ C_ag26 @ v_YB))

print(f"6A. AG26 8B fractional uncertainty: total={sig_8B_tot*100:.2f}% "
      f"(nuclear={sig_8B_nuc*100:.2f}%, comp={sig_8B_el*100:.2f}%, exp={sig_8B_exp*100:.2f}%)")
print(f"    Propagated 1-sigma uncertainty in Y_s^pred (excl. Y_s_obs err): "
      f"{sig_lnYpred_ag26*100:.2f}% (+/-{0.2568*sig_lnYpred_ag26:.4f} at Y_s=0.2568)")

def implied_ys(q5, tm_vec, phi_8B_target, slope_mode="kb0"):
    rhs = math.log(phi_8B_target) - math.log(q5[1]) - tm_vec[1]
    if slope_mode == "kb0":
        ka = rhs / A5_ENV[1, 3]
        kb = 0.0
    elif slope_mode == "kb_neg_ka":
        ka = rhs / (A5_ENV[1, 3] - A5_ENV[1, 4])
        kb = -ka
    else:
        raise ValueError(slope_mode)
    return q5[3] * math.exp(tm_vec[3] + A5_ENV[3, 3] * ka + A5_ENV[3, 4] * kb), ka, kb

print("\n6B. AG26 + fiducial TM implied Y_s across opacity slope and -10% (~1 sigma) 8B target shift:")
y_kb0_520, ka0, _ = implied_ys(q_ag26_5, TM_FIDUCIAL, 5.20, "kb0")
y_kb0_468, _, _   = implied_ys(q_ag26_5, TM_FIDUCIAL, 5.20 * 0.90, "kb0")
y_kbn_520, kan, _ = implied_ys(q_ag26_5, TM_FIDUCIAL, 5.20, "kb_neg_ka")
y_kbn_468, _, _   = implied_ys(q_ag26_5, TM_FIDUCIAL, 5.20 * 0.90, "kb_neg_ka")
print(f"    kb = 0,   Phi(8B)=5.20 (central) : Y_s = {y_kb0_520:.4f} +/- {y_kb0_520*sig_lnYpred_ag26:.4f} (ka={ka0*100:+.1f}%)")
print(f"    kb = 0,   Phi(8B)=4.68 (-10%/-1s): Y_s = {y_kb0_468:.4f}")
print(f"    kb = -ka, Phi(8B)=5.20 (central) : Y_s = {y_kbn_520:.4f} +/- {y_kbn_520*sig_lnYpred_ag26:.4f} (ka={kan*100:+.1f}%, kb={-kan*100:+.1f}%)")
print(f"    kb = -ka, Phi(8B)=4.68 (-10%/-1s): Y_s = {y_kbn_468:.4f}")
assert abs(y_kb0_520 - 0.2568) < 0.0002
assert abs(y_kb0_468 - 0.2511) < 0.0002
assert abs(y_kbn_520 - 0.2534) < 0.0002

print("\n6C. Spread across all 6 published Li/Be mixing prescriptions (AG26, Phi(8B)=5.20, +/- 1-sigma model+8B err):")
ys_kb0_all, ys_kbn_all = [], []
for tm_name, tm_vec in TM_MODELS.items():
    y0, _, _ = implied_ys(q_ag26_5, tm_vec, 5.20, "kb0")
    yn, _, _ = implied_ys(q_ag26_5, tm_vec, 5.20, "kb_neg_ka")
    ys_kb0_all.append(y0); ys_kbn_all.append(yn)
    z_ba = float(v_YB @ (np.log(OBS_GG24_BA04) - np.log(q_ag26_5) - tm_vec)) / sig_Iyb_ba04
    C_b26 = build_cov5(SIG_GG24_B26Y, comp_name="AG26", diff_err=0.0)
    z_b26 = float(v_YB @ (np.log(OBS_GG24_B26Y) - np.log(q_ag26_5) - tm_vec)) / math.sqrt(float(v_YB @ C_b26 @ v_YB))
    print(f"    {tm_name:13s}: Y(kb=0)={y0:.4f}+/-{y0*sig_lnYpred_ag26:.4f} | "
          f"Y(kb=-ka)={yn:.4f}+/-{yn*sig_lnYpred_ag26:.4f} | "
          f"z_BA04(kb=0)={z_ba:+.2f}s, z_B26(kb=0)={z_b26:+.2f}s")
print(f"    Full central spread across 6 mixing prescriptions: kb=0: [{min(ys_kb0_all):.4f}, {max(ys_kb0_all):.4f}] | "
      f"kb=-ka: [{min(ys_kbn_all):.4f}, {max(ys_kbn_all):.4f}]")
assert abs(min(ys_kb0_all) - 0.2536) < 0.0002 and abs(max(ys_kb0_all) - 0.2619) < 0.0002

print("\n6D. Full covariance-propagated I_YB z-scores across compositions (at kb=0, fiducial TM vs SSM):")
for y_lbl, obs_v, sig_v in [
    ("BA04 (Y_s=0.2485+/-0.0035)", OBS_GG24_BA04,  SIG_GG24_BA04),
    ("AG26 (Y_s=0.2506+/-0.0042)", OBS_GG24_AG26Y, SIG_GG24_AG26Y),
    ("B26  (Y_s=0.2575+/-0.0025)", OBS_GG24_B26Y,  SIG_GG24_B26Y),
]:
    print(f"  vs {y_lbl}:")
    for c in ("GS98", "AAG21", "AG26", "MB22p"):
        q5 = to_5obs(get_b23_10obs(c))
        C_fix = build_cov5(sig_v, comp_name=c, diff_err=0.0)
        C_d15 = build_cov5(sig_v, comp_name=c, diff_err=0.15)
        r_ssm = float(v_YB @ (np.log(obs_v) - np.log(q5)))
        r_tm  = float(v_YB @ (np.log(obs_v) - np.log(q5) - TM_FIDUCIAL))
        s_fix = math.sqrt(float(v_YB @ C_fix @ v_YB))
        s_d15 = math.sqrt(float(v_YB @ C_d15 @ v_YB))
        y0, _, _ = implied_ys(q5, TM_FIDUCIAL, 5.20, "kb0")
        yn, _, _ = implied_ys(q5, TM_FIDUCIAL, 5.20, "kb_neg_ka")
        print(f"    {c:6s}: SSM={r_ssm*100:+5.2f}% ({r_ssm/s_fix:+5.2f}s fix / {r_ssm/s_d15:+5.2f}s 15%d) | "
              f"NSSM={r_tm*100:+5.2f}% ({r_tm/s_fix:+5.2f}s) | Y(kb=0)={y0:.4f}, Y(kb=-ka)={yn:.4f}")
        if "B26" in y_lbl:
            assert r_ssm / s_fix > 2.15 and r_ssm / s_d15 > 1.55 and abs(r_tm / s_fix) < 0.20

# ==============================================================================
# SECTION 7: BASELINE + OPACITY (+ k_loc) + MIXING SOUND-SPEED TEST & 6-OBS FIT (POINT 3)
# ==============================================================================
print("\n" + "=" * 92)
print("SECTION 7: BASELINE + OPACITY (incl. k_loc) + MIXING SOUND-SPEED TEST & JOINT 6-OBS FIT")
print("=" * 92)

dc_tm5_d72 = A_C5_ENV[:, 1] * math.log(0.72)  # global settling reduction (diff=0.72) sound-speed shift

print("7A. Forward Sound-Speed Test: Baseline B23/SF-III + 5-obs Fitted Opacity vs BiSON-13 at R5_CS:")
print("    (Includes exact Vinyoles+17 Fig. 7 k_loc kernel; checks BOTH TM_c=0 and TM_c=diff=0.72)")
ag26_cs_store = {}
for c in ("GS98", "AGSS09met", "AAG21", "AG26", "BLP25", "MB22p"):
    q5 = to_5obs(get_b23_10obs(c))
    C_ssm5 = build_cov5(SIG_GG24_BA04, comp_name=c, diff_err=0.15)
    C_tm5  = build_cov5(SIG_GG24_BA04, comp_name=c, diff_err=0.0)
    y_ssm5 = np.log(OBS_GG24_BA04) - np.log(q5)
    y_tm5  = np.log(OBS_GG24_BA04) - np.log(q5) - TM_FIDUCIAL
    _, p_slin, _, _ = gls_fit(y_ssm5, J_KAP5, C_ssm5)
    _, p_tlin, _, _ = gls_fit(y_tm5,  J_KAP5, C_tm5)
    _, p_tloc, _, _ = gls_fit(y_tm5,  J_KALOC, C_tm5)
    _, p_3nn,  _    = gls_fit_ineq(y_tm5, J_3OPAC, C_tm5, A_NONNEG_3)
    _, p_3u,   _, _ = gls_fit(y_tm5,  J_3OPAC, C_tm5)

    C_c5 = build_cov(A_C5_NUC, A_C5_ENV, A_C5_EL, SIG_INV5, comp_name=c, diff_err=0.0)
    s_c5 = np.sqrt(np.diag(C_c5))
    print(f"\n  [{c}] (non-opacity model+inv 1-sigma at 0.48, 0.66 R_sun = {s_c5[3]*100:.3f}%, {s_c5[4]*100:.3f}%):")
    rows = [
        ("SSM baseline",               [0.0,       0.0,       0.0],      False),
        ("SSM + 2p linear fit",        [p_slin[0], p_slin[1], 0.0],      False),
        ("NSSM + 2p linear (TM_c=0)",  [p_tlin[0], p_tlin[1], 0.0],      False),
        ("NSSM + 2p linear (TM_c=d72)",[p_tlin[0], p_tlin[1], 0.0],      True),
        ("NSSM + 2p loc    (TM_c=0)",  [p_tloc[0], 0.0,       p_tloc[1]],False),
        ("NSSM + 3p NONNEG (TM_c=0)",  p_3nn,                            False),
        ("NSSM + 3p NONNEG (TM_c=d72)",p_3nn,                            True),
        ("NSSM + 3p UNCON  (TM_c=0)",  p_3u,                             False),
        ("NSSM + 3p UNCON  (TM_c=d72)",p_3u,                             True),
    ]
    for lbl, p3, use_d72 in rows:
        dc_tm = dc_tm5_d72 if use_d72 else np.zeros(5)
        res = BASE_DC5[c] - dc_tm - J_C5 @ np.array(p3)
        rms5 = math.sqrt(float(np.mean(res**2)))
        z48, z66 = res[3] / s_c5[3], res[4] / s_c5[4]
        if c == "AG26":
            ag26_cs_store[lbl] = (res, rms5, z48, z66)
        print(f"    {lbl:28s}: p=[{p3[0]*100:+5.1f},{p3[1]*100:+6.1f},{p3[2]*100:+5.1f}]% | "
              f"dc/c(0.48)={res[3]*100:+5.2f}% ({z48:+4.1f}s) | "
              f"dc/c(0.66)={res[4]*100:+5.2f}% ({z66:+4.1f}s) | RMS5={rms5*100:.2f}%")

# Key Reviewer Point 3 assertions:
# 1. Both AG26 linear fits IMPROVE baseline RMS5 and keep r=0.48, 0.66 within 2 sigma!
assert ag26_cs_store["SSM + 2p linear fit"][1] < ag26_cs_store["SSM baseline"][1]
assert ag26_cs_store["NSSM + 2p linear (TM_c=0)"][1] < ag26_cs_store["SSM baseline"][1]
assert ag26_cs_store["NSSM + 2p linear (TM_c=d72)"][1] < ag26_cs_store["SSM baseline"][1]
assert abs(ag26_cs_store["SSM + 2p linear fit"][2]) < 1.0 and abs(ag26_cs_store["SSM + 2p linear fit"][3]) < 2.0
assert abs(ag26_cs_store["NSSM + 2p linear (TM_c=d72)"][2]) < 1.0 and abs(ag26_cs_store["NSSM + 2p linear (TM_c=d72)"][3]) < 2.0
# 2. AG26 3-param non-negative (kb = -ka) and unconstrained (kb = -28.7%) WORSEN c(0.48) by > 4.5 sigma and > 8.5 sigma even at TM_c=0!
assert ag26_cs_store["NSSM + 3p NONNEG (TM_c=0)"][2] > 4.5
assert ag26_cs_store["NSSM + 3p UNCON  (TM_c=0)"][2] > 8.5

# 7B. Joint 6-Observable Fit: [7Be, 8B, CNO, Y_s, R_cz, c(0.48 R_sun)] with full 6x6 cross-covariance
print("\n7B. Joint 6-Observable Fit [7Be, 8B, CNO, Y_s, R_cz, c(0.48)] (cleanly below 0.65-0.70 tachocline peak):")
A6_NUC = np.vstack([A5_NUC, A_C5_NUC[3:4]])
A6_ENV = np.vstack([A5_ENV, A_C5_ENV[3:4]])
A6_EL  = np.vstack([A5_EL,  A_C5_EL[3:4]])
J6_3OP = np.vstack([J_3OPAC, J_C5[3:4]])
SIG6_GG24_BA04 = np.concatenate([SIG_GG24_BA04, [SIG_INV5[3]]])

fit6_store = {}
for m_lbl, tm5, tmc48, derr in [
    ("SSM CONTROL (no TM, 15% diff err)",           np.zeros(5), 0.0,           0.15),
    ("NSSM (TM_c=0, envelope-only mixing)",         TM_FIDUCIAL, 0.0,           0.00),
    ("NSSM (TM_c=diff=0.72, global settling red.)", TM_FIDUCIAL, dc_tm5_d72[3], 0.00),
]:
    print(f"  -- {m_lbl} -- (3-param opacity, 3 dof on 6-obs / 4 dof with +Gamma1)")
    fit6_store[m_lbl] = {}
    for c in COMPS:
        q5 = to_5obs(get_b23_10obs(c))
        y6 = np.concatenate([np.log(OBS_GG24_BA04) - np.log(q5) - tm5, [BASE_DC5[c][3] - tmc48]])
        C6 = build_cov(A6_NUC, A6_ENV, A6_EL, SIG6_GG24_BA04, comp_name=c, diff_err=derr)
        c6_u, p6_u, _, _ = gls_fit(y6, J6_3OP, C6)
        c6_n, p6_n, act  = gls_fit_ineq(y6, J6_3OP, C6, A_NONNEG_3)
        zx_m, zx_s = COMP_ZX[c]
        c_zx = ((zx_m - ZX_SEIS) / math.hypot(SIG_ZX_SEIS, zx_s))**2
        fit6_store[m_lbl][c] = (c6_u, p6_u, c6_n, p6_n, c6_n + c_zx, act)
        print(f"    {c:9s}: uncon c2_6(3d)={c6_u:5.2f} (p={stats.chi2.sf(c6_u,3):.4f}) "
              f"p=[{p6_u[0]*100:+5.1f},{p6_u[1]*100:+5.1f},{p6_u[2]*100:+5.1f}]% | "
              f"nonneg c2_6={c6_n:5.2f} (+G1={c6_n+c_zx:5.2f}, p4d={stats.chi2.sf(c6_n+c_zx,4):.4f}) act={act}")

# Verify SSM control test passes for ALL 6 compositions (p > 0.15) while NSSM breaks degeneracy for low-Z!
for c in COMPS:
    assert stats.chi2.sf(fit6_store["SSM CONTROL (no TM, 15% diff err)"][c][0], 3) > 0.15
for c in ("AGSS09met", "AAG21", "AG26"):
    c6_u, p6_u, _, _, c6_g1, _ = fit6_store["NSSM (TM_c=0, envelope-only mixing)"][c]
    assert p6_u[1] > 0.08  # sound speed at 0.48 R_sun forces positive slope kb > 0 automatically!
    assert stats.chi2.sf(c6_u, 3) < 0.025 and stats.chi2.sf(c6_g1, 4) < 0.05
# BLP25 remains viable on 6-obs + Gamma1!
assert stats.chi2.sf(fit6_store["NSSM (TM_c=0, envelope-only mixing)"]["BLP25"][4], 4) > 0.20

# ==============================================================================
# SECTION 8: EXACT 2-PARAMETER OPACITY-FREE CNO METER (I_CNOab)
# ==============================================================================
print("\n" + "=" * 92)
print("SECTION 8: EXACT 2-PARAMETER OPACITY-FREE CNO METALLICITY METER (N_CN & Delta_cs)")
print("=" * 92)

ncn_gs98 = get_ncn(COMP_DEX["GS98"])
ncn_ag26, s_ncn_ag26 = get_ncn(COMP_DEX["AG26"]), get_ncn_err(COMP_DEX["AG26"], COMP_SIG_DEX["AG26"])
ncn_mb22, s_ncn_mb22 = get_ncn(COMP_DEX["MB22p"]), get_ncn_err(COMP_DEX["MB22p"], COMP_SIG_DEX["MB22p"])
q5_gs98 = to_5obs(B23_CONSISTENT["GS98"])
s_cn_meter = float((v_CNORB @ A5_EL)[:2].sum())  # +0.9966

cno_cases = [
    ("SSM  + SFIII   + GG24  ", OBS_GG24_BA04, SIG_GG24_BA04, np.zeros(5), 0.0,            0.0833,          0.15),
    ("NSSM + SFIII   + GG24  ", OBS_GG24_BA04, SIG_GG24_BA04, TM_FIDUCIAL, 0.0,            0.0833,          0.00),
    ("SSM  + SFIII   + Bx-fin", OBS_BX_BA04,   SIG_BX_BA04,   np.zeros(5), 0.0,            0.0833,          0.15),
    ("NSSM + SFIII   + Bx-fin", OBS_BX_BA04,   SIG_BX_BA04,   TM_FIDUCIAL, 0.0,            0.0833,          0.00),
    ("SSM  + Chen24  + GG24  ", OBS_GG24_BA04, SIG_GG24_BA04, np.zeros(5), DLN_S114_CHEN24, SIG_S114_CHEN24, 0.15),
    ("NSSM + Chen24  + GG24  ", OBS_GG24_BA04, SIG_GG24_BA04, TM_FIDUCIAL, DLN_S114_CHEN24, SIG_S114_CHEN24, 0.00),
    ("NSSM + Chen24  + Bx-fin", OBS_BX_BA04,   SIG_BX_BA04,   TM_FIDUCIAL, DLN_S114_CHEN24, SIG_S114_CHEN24, 0.00),
]
ncn_table = {}
for lbl, obs, sig_obs, tm_v, s114_sh, s114_e, d_err in cno_cases:
    y = np.log(obs) - np.log(q5_gs98) - tm_v - A5_NUC[:, 6] * s114_sh
    C = build_cov5(sig_obs, comp_name=None, diff_err=d_err, s114_err=s114_e)
    dln_I = float(v_CNORB @ y)
    sig_I = math.sqrt(float(v_CNORB @ C @ v_CNORB))
    dln_cn, sig_dln_cn = dln_I / s_cn_meter, sig_I / s_cn_meter
    ncn_inf = ncn_gs98 * math.exp(dln_cn)
    sig_ncn = ncn_inf * sig_dln_cn
    dcs_ag26 = math.log(ncn_inf / ncn_ag26)
    sig_dcs_ag26 = math.hypot(sig_dln_cn, s_ncn_ag26 / ncn_ag26)
    z_ag26 = dcs_ag26 / sig_dcs_ag26
    z_mb22 = math.log(ncn_inf / ncn_mb22) / math.hypot(sig_dln_cn, s_ncn_mb22 / ncn_mb22)
    ncn_table[lbl.strip()] = (ncn_inf, sig_ncn, dcs_ag26, sig_dcs_ag26, z_ag26, z_mb22)
    print(f"  {lbl}: N_CN={ncn_inf:.2f}+/-{sig_ncn:.2f} ({sig_dln_cn*100:4.1f}%) | "
          f"vs AG26: Dcs={dcs_ag26*100:+5.1f}+/-{sig_dcs_ag26*100:4.1f}% ({z_ag26:+4.2f}s) | vs MB22p: ({z_mb22:+4.2f}s)")

assert abs(ncn_table["SSM  + Chen24  + GG24"][0] - 4.45) < 0.05
nssm_boost = ncn_table["NSSM + SFIII   + GG24"][0] / ncn_table["SSM  + SFIII   + GG24"][0] - 1.0
print(f"  NSSM upward shift in inferred N_CN relative to SSM: {nssm_boost*100:+.2f}%")
assert 0.058 < nssm_boost < 0.065 and ncn_table["NSSM + SFIII   + GG24"][4] > 2.10

# ==============================================================================
# SECTION 9: CONTINUOUS (Z/X) PARETO FRONTIER WITH GAMMA1 (Z/X)_seis
# ==============================================================================
print("\n" + "=" * 92)
print("SECTION 9: CONTINUOUS (Z/X) PARETO FRONTIER (5-OBS & 6-OBS + GAMMA1 SEISMIC Z/X)")
print("=" * 92)

C_fixed5 = build_cov5(SIG_GG24_BA04, comp_name=None, diff_err=0.0)
C_fixed6 = build_cov(A6_NUC, A6_ENV, A6_EL, SIG6_GG24_BA04, comp_name=None, diff_err=0.0)
best_ab5, best_loc5, best_3nn5, best_3nn6 = (1e9, 0.0), (1e9, 0.0), (1e9, 0.0), (1e9, 0.0)
print(f"  {'t':>5s} {'Z/X':>7s} | {'2p-lin(5+Z)':>11s} {'2p-loc(5+Z)':>11s} {'3p-NN(5+Z)':>11s} | {'3p-NN(6+Z)':>11s}")
for t in np.linspace(-0.2, 1.2, 15):
    dex_t = (1.0 - t) * COMP_DEX["AG26"] + t * COMP_DEX["MB22p"]
    zx_t = 0.0191 * math.exp(t * math.log(0.0225 / 0.0191))
    dln_el = (dex_t - COMP_DEX["AAG21"]) * math.log(10.0)
    q5_t = to_5obs(B23_CONSISTENT["AAG21"] * np.exp(ALPHA_EL @ dln_el))
    y5_t = np.log(OBS_GG24_BA04) - np.log(q5_t) - TM_FIDUCIAL
    dc48_t = BASE_DC5["AAG21"][3] - float(A_C5_EL[3] @ dln_el)
    y6_t = np.concatenate([y5_t, [dc48_t]])
    c_z = ((zx_t - ZX_SEIS) / SIG_ZX_SEIS)**2

    c_ab5, _, _, _  = gls_fit(y5_t, J_KAP5,  C_fixed5)
    c_loc5, _, _, _ = gls_fit(y5_t, J_KALOC, C_fixed5)
    c_3nn5, _, _    = gls_fit_ineq(y5_t, J_3OPAC, C_fixed5, A_NONNEG_3)
    c_3nn6, _, _    = gls_fit_ineq(y6_t, J6_3OP,  C_fixed6, A_NONNEG_3)

    if c_ab5 + c_z < best_ab5[0]:   best_ab5  = (c_ab5 + c_z, zx_t)
    if c_loc5 + c_z < best_loc5[0]: best_loc5 = (c_loc5 + c_z, zx_t)
    if c_3nn5 + c_z < best_3nn5[0]: best_3nn5 = (c_3nn5 + c_z, zx_t)
    if c_3nn6 + c_z < best_3nn6[0]: best_3nn6 = (c_3nn6 + c_z, zx_t)
    print(f"  {t:5.2f} {zx_t:7.4f} | {c_ab5+c_z:11.2f} {c_loc5+c_z:11.2f} {c_3nn5+c_z:11.2f} | {c_3nn6+c_z:11.2f}")

print(f"  Pareto minima (fixed-comp C):")
print(f"    5-obs + Z/X: 2p-linear={best_ab5[0]:.2f} (4d, p={stats.chi2.sf(best_ab5[0],4):.4f}) at Z/X={best_ab5[1]:.4f}")
print(f"    5-obs + Z/X: 2p-loc   ={best_loc5[0]:.2f} (4d, p={stats.chi2.sf(best_loc5[0],4):.4f}) at Z/X={best_loc5[1]:.4f}")
print(f"    5-obs + Z/X: 3p-NONNEG={best_3nn5[0]:.2f} (3d, p={stats.chi2.sf(best_3nn5[0],3):.4f}) at Z/X={best_3nn5[1]:.4f}")
print(f"    6-obs + Z/X: 3p-NONNEG={best_3nn6[0]:.2f} (4d, p={stats.chi2.sf(best_3nn6[0],4):.4f}) at Z/X={best_3nn6[1]:.4f} (TM_c=0)")
assert best_ab5[0] > 11.4 and abs(best_3nn5[0] - 7.20) < 0.05 and best_3nn6[0] > 10.0

# ==============================================================================
# SECTION 10: QUANTITATIVE COORDINATES OF MINIMAL VIABLE MULTI-INGREDIENT PATHWAYS
# ==============================================================================
print("\n" + "=" * 92)
print("SECTION 10: MINIMAL VIABLE MULTI-INGREDIENT PATHWAYS (PATHWAY I & PATHWAY II)")
print("=" * 92)

J_3CS = np.column_stack([A5_ENV[:, 3], COL_KLOC, np.array([0.0, 0.0, 1.0, 0.0, 0.0])])
for s_lbl, s114_sh, s114_e in [
    ("SFIII  (S114=1.68+/-0.14)", 0.0,             0.0833),
    ("Chen24 (S114=1.92+/-0.08)", DLN_S114_CHEN24, SIG_S114_CHEN24),
]:
    print(f"\n  10A. Pathway I — AG26 + Li/Be TM + (ka, k_loc, Delta_cs) with {s_lbl}:")
    for o_lbl, obs_v, sig_v in [
        ("GG24 + BA04 (Y=0.2485)", OBS_GG24_BA04,  SIG_GG24_BA04),
        ("GG24 + AG26 (Y=0.2506)", OBS_GG24_AG26Y, SIG_GG24_AG26Y),
        ("GG24 + B26  (Y=0.2575)", OBS_GG24_B26Y,  SIG_GG24_B26Y),
    ]:
        C = build_cov5(sig_v, comp_name="AG26", diff_err=0.0, s114_err=s114_e)
        y = np.log(obs_v) - np.log(q_ag26_5) - TM_FIDUCIAL - A5_NUC[:, 6] * s114_sh
        c2_0, _, _, _  = gls_fit(y, J_KALOC, C)
        y_k5 = y - np.array([0.0, 0.0, math.log(1.05), 0.0, 0.0])
        c2_k5, _, _, _ = gls_fit(y_k5, J_KALOC, C)
        c2_3, p3, s3, _ = gls_fit(y, J_3CS, C)
        print(f"    {o_lbl:22s}: Dcs=0: c2(3d)={c2_0:4.2f} (p={stats.chi2.sf(c2_0,3):.3f}) | "
              f"Dcs=+5%: c2(3d)={c2_k5:4.2f} (p={stats.chi2.sf(c2_k5,3):.3f}) | "
              f"Dcs free: c2(2d)={c2_3:4.2f} (p={stats.chi2.sf(c2_3,2):.3f}) "
              f"ka={p3[0]*100:+4.1f}+/-{s3[0]*100:3.1f}%, kloc={p3[1]*100:+4.1f}+/-{s3[1]*100:3.1f}%, "
              f"Dcs={p3[2]*100:+4.1f}+/-{s3[2]*100:4.1f}%")
        if "Chen24" in s_lbl and "B26" in o_lbl:
            assert c2_k5 < 2.9
        if "SFIII" in s_lbl and "AG26" in o_lbl:
            assert c2_3 < 2.0

# 10B: AG26 + Hoppe+25 3D NLTE CH Carbon A(C) = 8.52
dex_h25 = COMP_DEX["AG26"].copy(); dex_h25[0] = 8.52
zx_h25 = 0.0191 + (10.0**(8.52 - 12.0) - 10.0**(8.47 - 12.0)) * 12.011 / 1.008
q5_h25 = to_5obs(B23_CONSISTENT["AAG21"] * np.exp(ALPHA_EL @ ((dex_h25 - COMP_DEX["AAG21"]) * math.log(10.0))))
print(f"\n  10B. AG26 + Hoppe+25 3D NLTE CH A(C)=8.52 (Z/X={zx_h25:.4f} inside Gamma1 [0.0175,0.0199], N_CN={get_ncn(dex_h25):.3f}e-4):")
assert zx_h25 < 0.0199
for sigC_lbl, sigC in [("sig(C)=0.07 dex (Hoppe+25)", 0.07), ("sig(C)=0.04 dex (tight AG26)", 0.04)]:
    sig_h = COMP_SIG_DEX["AG26"].copy(); sig_h[0] = sigC
    for y_lbl, obs_v, sig_v in [("AG26 Y_s=0.2506", OBS_GG24_AG26Y, SIG_GG24_AG26Y),
                                ("B26  Y_s=0.2575", OBS_GG24_B26Y,  SIG_GG24_B26Y)]:
        C_sf = build_cov5(sig_v, diff_err=0.0, s114_err=0.0833, custom_comp_sig_dex=sig_h)
        C_ch = build_cov5(sig_v, diff_err=0.0, s114_err=SIG_S114_CHEN24, custom_comp_sig_dex=sig_h)
        y_sf_k5 = np.log(obs_v) - np.log(q5_h25) - TM_FIDUCIAL - np.array([0.0, 0.0, math.log(1.05), 0.0, 0.0])
        y_ch_k5 = y_sf_k5 - A5_NUC[:, 6] * DLN_S114_CHEN24
        c_sf, _, _, _ = gls_fit(y_sf_k5, J_KALOC, C_sf)
        c_ch, p_ch, _, _ = gls_fit(y_ch_k5, J_KALOC, C_ch)
        print(f"    {sigC_lbl:28s} | {y_lbl} | Dcs=+5%: SFIII c2(3d)={c_sf:4.2f} (p={stats.chi2.sf(c_sf,3):.3f}) | "
              f"Chen24 c2(3d)={c_ch:4.2f} (p={stats.chi2.sf(c_ch,3):.3f}, ka={p_ch[0]*100:+.1f}%, kloc={p_ch[1]*100:+.1f}%)")
        if "B26" in y_lbl:
            assert c_sf < 2.2 and c_ch < 0.7

# 10C: Pathway II — BLP25 (intermediate-high Z/X = 0.0216 +/- 0.0017) + Li/Be TM + small opacity adjustment
c6_blp_u, p6_blp_u, c6_blp_n, p6_blp_n, c6_blp_g1, _ = fit6_store["NSSM (TM_c=0, envelope-only mixing)"]["BLP25"]
print(f"\n  10C. Pathway II — BLP25 (Z/X=0.0216+/-0.0017) + Li/Be TM + 3-param non-neg opacity (TM_c=0):")
print(f"    6-obs [5 global + c(0.48)]: c2_6(3d)={c6_blp_n:.2f} (p={stats.chi2.sf(c6_blp_n,3):.3f}), "
      f"+Gamma1(4d)={c6_blp_g1:.2f} (p={stats.chi2.sf(c6_blp_g1,4):.3f}) at "
      f"ka={p6_blp_n[0]*100:+.1f}%, kb={p6_blp_n[1]*100:+.1f}%, kloc={p6_blp_n[2]*100:+.1f}%")

print("\n" + "=" * 92)
print("ALL VERIFICATION ASSERTIONS PASSED (exit 0)")
print("=" * 92)
sys.exit(0)
