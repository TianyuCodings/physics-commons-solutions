#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-67 (PC-000067):
"The solar abundance discrepancy between spectroscopy and helioseismology" (Revision Round 2)

Requirements: Python 3 + stdlib + numpy + scipy ONLY. Zero network, zero external files.
Reproduces every numerical result, table, algebraic identity, nonlinear stellar-evolution
audit, consistent diffusion + mixing-prescription error budget across all 6 prescriptions,
exact active-set QP non-negative opacity fit, uncertainty-propagated helium-8B scaling
analysis, single-radius and full 5-radius sound-speed joint fits across stated radial
inversion-error correlations and Song et al. (2018) GP residual opacity-shape covariance,
opacity-free CNO metallicity meter, and minimal multi-ingredient viable pathways.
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
#   delta_kappa(T) = kappa_a + kappa_b * x,  x = log10(T_c / T) / Delta in [0, 1], Delta = 0.9.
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

# Post-SFIII S114 measurement: Chen, X. et al. (2024/2025, arXiv:2410.16086): S114 = 1.92 +/- 0.08 keV b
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

# Empirical mixing-prescription covariance across the 4 nonlinear CLES models and all 6 prescriptions:
_tm4_arr = np.array([TM_MODELS["B24_OPAL_DR"], TM_MODELS["B24_OPLIB_DR"],
                     TM_MODELS["B23_OP_DTR"],  TM_MODELS["B23_OP_DT5"]])
_tm6_arr = np.array(list(TM_MODELS.values()))
TM_MEAN4 = np.mean(_tm4_arr, axis=0)
COV_TM4  = np.cov(_tm4_arr, rowvar=False, ddof=1)
COV_TM6  = np.cov(_tm6_arr, rowvar=False, ddof=1)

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
# integrated via Vinyoles et al. (2017) Eq. (A.2) from fig7.eps vector kernels (arXiv:1611.09867)
# with x = (7.19 - log10 T) / 0.9 and Buldgen et al. (2024b) Eq. (1) g(T) = exp(-150*(log10 T - 6.33)^2).
J_C5 = np.array([
    [-0.011626, -0.011884, -0.000030],  # r = 0.06 R_sun
    [-0.005172, -0.009991, -0.000256],  # r = 0.15 R_sun
    [-0.006829, -0.002869, -0.001120],  # r = 0.28 R_sun
    [-0.008877, +0.022249, -0.000234],  # r = 0.48 R_sun (k_loc kernel ~ 0!)
    [-0.007063, +0.039256, +0.025411],  # r = 0.66 R_sun
])

# Sound-speed inversion errors extracted directly from Vinyoles et al. (2017, arXiv:1611.09867, Fig. 3
# fig3.eps) and BiSON-13 Cs_obs.dat (Basu et al. 2009; Herrera & Serenelli 2023):
SIG_FREQ5  = np.array([0.000180, 0.000091, 0.000064, 0.000049, 0.000043])  # BiSON-13 frequency error
SIG_PARAM5 = np.array([0.001971, 0.000646, 0.000294, 0.000305, 0.000413])  # Degl'Innocenti+97 inv. param.
SIG_REF5   = np.array([0.001386, 0.001177, 0.000127, 0.000097, 0.000381])  # 2000-SSM ref-model dispersion
SIG_INV5   = np.array([0.0024161, 0.0013458, 0.0003265, 0.0003240, 0.0005638])  # Fig. 3 black solid total

# Residual non-parametric Gaussian Process (GP) opacity-shape covariance (10x10 and bottom-right 5x5),
# computed directly from Song et al. (2018, arXiv:1710.02147, Sec. 3.2, Eqs. 14-16, L_GP = 0.2,
# sigma(T) = 0.02 + 0.05 x) projected orthogonal to [1, x, exp(-150*(logT-6.33)^2)] through all 10
# Vinyoles+17 (arXiv:1611.09867) Figs. 7-9 opacity kernels [7Be, 8B, CNO, Y_s, R_cz, c(0.06..0.66)] (units: 10^-6):
C_GP_RES10 = 1e-6 * np.array([
    [  10.62685,   63.88502,   41.60961,   -6.25402,   -1.96664,    1.29076,   -0.63721,   -0.55190,    1.76891,    0.81580],
    [  63.88502,  521.72074,  336.64106,  -79.64079,  -19.05309,   15.12189,    1.78767,  -12.92517,   17.77055,   18.43203],
    [  41.60961,  336.64106,  220.44482,  -53.02213,   -7.16848,    9.95224,    1.92555,   -8.03647,    8.77582,    9.48221],
    [  -6.25402,  -79.64079,  -53.02213,   18.37820,    0.10077,   -3.27636,   -2.08446,    3.40223,   -1.66699,   -3.22176],
    [  -1.96664,  -19.05309,   -7.16848,    0.10077,    8.91057,   -0.21443,    1.20592,    0.93226,   -4.98066,   -4.41809],
    [   1.29076,   15.12189,    9.95224,   -3.27636,   -0.21443,    0.59078,    0.32859,   -0.61583,    0.41069,    0.64933],
    [  -0.63721,    1.78767,    1.92555,   -2.08446,    1.20592,    0.32859,    0.56807,   -0.40078,   -0.47985,   -0.09718],
    [  -0.55190,  -12.92517,   -8.03647,    3.40223,    0.93226,   -0.61583,   -0.40078,    0.86672,   -0.87856,   -1.08941],
    [   1.76891,   17.77055,    8.77582,   -1.66699,   -4.98066,    0.41069,   -0.47985,   -0.87856,    3.04534,    2.57813],
    [   0.81580,   18.43203,    9.48221,   -3.22176,   -4.41809,    0.64933,   -0.09718,   -1.08941,    2.57813,    3.14571],
])
C_GP_RES5 = C_GP_RES10[5:, 5:].copy()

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

def build_cov(A_nuc, A_env, A_el, sig_obs, comp_name=None, diff_err=0.15,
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

def build_cov5(sig_obs, comp_name=None, diff_err=0.15, s11_err=0.015,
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
    """Exact global active-set KKT solver for strictly convex QP min (y-Jp)^T C^-1 (y-Jp) s.t. A_ineq p >= 0."""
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

def R_exp(radii, Lc):
    return np.array([[math.exp(-abs(radii[i] - radii[j]) / Lc) for j in range(len(radii))]
                     for i in range(len(radii))])

# Linear inequality constraint matrices A_ineq @ p >= 0:
A_NONNEG_2LIN = np.array([[1.0, 0.0], [1.0, 1.0]])                             # ka >= 0, ka + kb >= 0
A_NONNEG_2Z   = np.eye(2)                                                      # kin >= 0, kout >= 0
A_NONNEG_3    = np.array([[1.0, 0.0, 0.0], [1.0, 1.0, 0.0], [0.0, 0.0, 1.0]])  # ka>=0, ka+kb>=0, kloc>=0
A_MONO_3      = np.eye(3)                                                      # ka>=0, kb>=0, kloc>=0

COMPS = ["GS98", "AGSS09met", "AAG21", "AG26", "BLP25", "MB22p"]
J_KALOC = np.column_stack([A5_ENV[:, 3], COL_KLOC])
J_2ZONE = np.column_stack([COL_KIN, COL_KOUT])
J_3OPAC = np.column_stack([A5_ENV[:, 3], A5_ENV[:, 4], COL_KLOC])
dc_tm5_d72 = A_C5_ENV[:, 1] * math.log(0.72)

# Verify Vinyoles+17 Fig. 3 quadrature decomposition & positive definiteness of C_GP_RES10 / C_GP_RES5:
assert float(np.max(np.abs(np.sqrt(SIG_FREQ5**2 + SIG_PARAM5**2 + SIG_REF5**2) - SIG_INV5))) < 5e-6
assert float(np.min(np.linalg.eigvalsh(C_GP_RES10))) > 0.0
assert float(np.min(np.linalg.eigvalsh(C_GP_RES5))) > 0.0

# ==============================================================================
# SECTION 1: LSM VALIDATION, ZENODO B23 CROSS-CHECK & AG26/BLP25 PREDICTIONS
# ==============================================================================
print("=" * 94)
print("SECTION 1: LSM VALIDATION, SFIII & ZENODO B23 CROSS-CHECK, AND FIRST AG26/BLP25 PREDICTIONS")
print("=" * 94)

pred_b16_a09 = B16_GS98 * np.exp(ALPHA_EL @ ((COMP_DEX["AGSS09met"] - COMP_DEX["GS98"]) * math.log(10.0)))
max_b16_err = float(np.max(np.abs((pred_b16_a09 - B16_AGSS09met) / B16_AGSS09met)) * 100.0)
print(f"1A. B16-GS98 -> B16-AGSS09met max abs error across 10 observables: {max_b16_err:.2f}%")
assert max_b16_err < 0.60

print("1B. B23-GS98 -> B23-AAG21 & B23-MB22p (5 primary observables):")
for cname in ("AAG21", "MB22p"):
    pred10 = B23_CONSISTENT["GS98"] * np.exp(ALPHA_EL @ ((COMP_DEX[cname] - COMP_DEX["GS98"]) * math.log(10.0)))
    err5 = (to_5obs(pred10) - to_5obs(B23_CONSISTENT[cname])) / to_5obs(B23_CONSISTENT[cname]) * 100.0
    print(f"    GS98 -> {cname:5s}: max abs err = {np.max(np.abs(err5)):.2f}%  "
          + ", ".join(f"{n}:{e:+.2f}%" for n, e in zip(OBS5_NAMES, err5)))
    assert np.max(np.abs(err5)) < 0.65

dln_sf2_sf3 = ALPHA_NUC @ np.log([4.09 / 4.01, 1.0, 0.561 / 0.560, 1.0, 20.5 / 20.8, 1.0, 1.68 / 1.66, 10.92 / 10.6])
cles_sf3_y = 0.5 * (math.log(0.2379 / 0.2372) + math.log(0.2466 / 0.2459))
cles_sf3_r = 0.5 * (math.log(0.7219 / 0.7229) + math.log(0.7163 / 0.7173))
print(f"1C. SFII->SFIII shift on (Y_s, R_cz): LSM=({dln_sf2_sf3[8]*100:+.3f}%, {dln_sf2_sf3[9]*100:+.3f}%) "
      f"vs CLES T. Sandron+26=({cles_sf3_y*100:+.3f}%, {cles_sf3_r*100:+.3f}%)")
for cname in ("GS98", "AAG21", "MB22p"):
    dy_z = (B23_CONSISTENT[cname][8] - B23_ZENODO[cname][8]) / B23_ZENODO[cname][8] * 100.0
    dr_z = (B23_CONSISTENT[cname][9] - B23_ZENODO[cname][9]) / B23_ZENODO[cname][9] * 100.0
    print(f"    Zenodo B23 check {cname:6s}: Y_s diff={dy_z:+.3f}%, R_cz diff={dr_z:+.3f}%")
    assert abs(dy_z) < 0.35 and abs(dr_z) < 0.10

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
# SECTION 2: EXACT 3D OPACITY-INVARIANT NULLSPACE, GLS THEOREM & DIFFUSION COLLINEARITY
# ==============================================================================
print("\n" + "=" * 94)
print("SECTION 2: EXACT 3D LEFT NULLSPACE, GLS PROJECTION IDENTITY & MIXING-DIFFUSION COLLINEARITY")
print("=" * 94)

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
y_ag26_tm = np.log(OBS_GG24_BA04) - np.log(q_ag26_5) - TM_FIDUCIAL
for derr in (0.15, 0.0):
    C_t = build_cov5(SIG_GG24_BA04, comp_name="AG26", diff_err=derr)
    c_gls, _, _, _ = gls_fit(y_ag26_tm, J_KAP5, C_t)
    zn = N_NULL @ y_ag26_tm
    Cn = N_NULL @ C_t @ N_NULL.T
    c_null = float(zn @ np.linalg.inv(Cn) @ zn)
    print(f"GLS-Nullspace Identity (AG26+TM, diff={derr*100:4.1f}%): chi2_GLS={c_gls:.10f}, "
          f"chi2_null={c_null:.10f}, |diff|={abs(c_gls - c_null):.2e}")
    assert abs(c_gls - c_null) < 1e-12

# Metric-invariant whitened collinearity (C_N0^-1 metric) + Sherman-Morrison rank-1 update + raw unweighted reference:
d_col = -A5_ENV[:, 1]
n_diff = N_NULL @ d_col
n_tm   = N_NULL @ TM_FIDUCIAL
U_j, _, _ = np.linalg.svd(J_KAP5)
Q_orth = U_j[:, 2:].T  # orthonormal 3x5 basis of ker(J_KAP5^T) for basis-invariance verification

cos_w3_by_comp = {}
for c in COMPS:
    C0_c = build_cov5(SIG_GG24_BA04, comp_name=c, diff_err=0.0)
    CN0_inv = np.linalg.inv(N_NULL @ C0_c @ N_NULL.T)
    CQ0_inv = np.linalg.inv(Q_orth @ C0_c @ Q_orth.T)
    cw_N = float((n_tm @ CN0_inv @ n_diff) / math.sqrt((n_tm @ CN0_inv @ n_tm) * (n_diff @ CN0_inv @ n_diff)))
    qd, qt = Q_orth @ d_col, Q_orth @ TM_FIDUCIAL
    cw_Q = float((qt @ CQ0_inv @ qd) / math.sqrt((qt @ CQ0_inv @ qt) * (qd @ CQ0_inv @ qd)))
    assert abs(cw_N - cw_Q) < 1e-14, f"Basis-invariance check failed: {abs(cw_N - cw_Q)}"
    cos_w3_by_comp[c] = cw_N

C0_ag26 = build_cov5(SIG_GG24_BA04, comp_name="AG26", diff_err=0.0)
CN0_ag_inv = np.linalg.inv(N_NULL @ C0_ag26 @ N_NULL.T)
C0_ag_inv  = np.linalg.inv(C0_ag26)
cos_w3_ag = cos_w3_by_comp["AG26"]
cos_w5_ag = float((TM_FIDUCIAL @ C0_ag_inv @ d_col) / math.sqrt((TM_FIDUCIAL @ C0_ag_inv @ TM_FIDUCIAL) * (d_col @ C0_ag_inv @ d_col)))
alpha_w   = float((n_tm @ CN0_ag_inv @ n_diff) / (n_diff @ CN0_ag_inv @ n_diff))

# Check all 6 published mixing prescriptions in the basis-invariant whitened nullspace metric:
cos_w3_tm_all = {}
for tn, tv in TM_MODELS.items():
    nt = N_NULL @ tv
    cos_w3_tm_all[tn] = float((nt @ CN0_ag_inv @ n_diff) / math.sqrt((nt @ CN0_ag_inv @ nt) * (n_diff @ CN0_ag_inv @ n_diff)))

# Exact Sherman-Morrison rank-1 update for diff_err = 15% on AG26 NSSM:
ny_ag = N_NULL @ y_ag26_tm
sig_d = 0.15
sm_den = 1.0 + sig_d**2 * float(n_diff @ CN0_ag_inv @ n_diff)
sm_dchi2 = sig_d**2 * float(ny_ag @ CN0_ag_inv @ n_diff)**2 / sm_den
diff_pull_sig = sig_d * float(ny_ag @ CN0_ag_inv @ (-n_diff)) / sm_den
c_ag_d0  = gls_fit(y_ag26_tm, J_KAP5, C0_ag26)[0]
c_ag_d15 = gls_fit(y_ag26_tm, J_KAP5, build_cov5(SIG_GG24_BA04, comp_name="AG26", diff_err=0.15))[0]
assert abs((c_ag_d0 - c_ag_d15) - sm_dchi2) < 1e-12

cos_5d   = float((TM_FIDUCIAL @ d_col) / (np.linalg.norm(TM_FIDUCIAL) * np.linalg.norm(d_col)))
cos_null = float((n_tm @ n_diff) / (np.linalg.norm(n_tm) * np.linalg.norm(n_diff)))
alpha_eff = float((n_tm @ n_diff) / (n_diff @ n_diff))
print(f"Mixing-Diffusion Collinearity (metric-invariant C_N0^-1 whitened):")
print(f"  3D nullspace (basis-invariant to <1e-14): cos_w = {cos_w3_ag:.5f} (AG26; range [{min(cos_w3_by_comp.values()):.5f}, {max(cos_w3_by_comp.values()):.5f}] across 6 comps)")
print(f"  All 6 TM prescriptions in C_N0^-1 metric: min cos_w = {min(cos_w3_tm_all.values()):.5f} (B24_OPLIB_DR={cos_w3_tm_all['B24_OPLIB_DR']:.5f}, B24_OPAL_DR={cos_w3_tm_all['B24_OPAL_DR']:.5f}, B23_DTR={cos_w3_tm_all['B23_OP_DTR']:.5f}, B23_DT5={cos_w3_tm_all['B23_OP_DT5']:.5f})")
print(f"  5D whitened (C_0^-1): cos_w5 = {cos_w5_ag:.4f} | Whitened projection: Delta ln(diffu) = {-alpha_w:+.4f} (diffu_eff={math.exp(-alpha_w):.3f}, {(1-math.exp(-alpha_w))*100:.1f}% reduction)")
print(f"  Exact Sherman-Morrison (AG26, d=0%->15%): Delta chi2 = -{sm_dchi2:.3f} (exact to {abs((c_ag_d0-c_ag_d15)-sm_dchi2):.1e}), optimal diff pull = {diff_pull_sig:+.2f} sigma")
print(f"  Raw unweighted reference: cos = {cos_5d:.4f} (5D), {cos_null:.4f} (N-basis 3D, Delta ln(diffu)={-alpha_eff:+.3f} / {(1-math.exp(-alpha_eff))*100:.1f}% reduction)")
assert cos_w3_ag > 0.9995 and min(cos_w3_tm_all.values()) > 0.9994 and cos_5d > 0.995 and cos_null > 0.994

# ==============================================================================
# SECTION 3: FULL NONLINEAR STELLAR-EVOLUTION AUDIT
# ==============================================================================
print("\n" + "=" * 94)
print("SECTION 3: FULL NONLINEAR STELLAR-EVOLUTION AUDIT (GARSTEC B16/B23 & CLES B24)")
print("=" * 94)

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
# SECTION 4: CONSISTENT ERROR BUDGET — 2-PARAMETER LINEAR OPACITY (REQUEST 1)
# ==============================================================================
print("\n" + "=" * 94)
print("SECTION 4: CONSISTENT DIFFUSION & MIXING-PRESCRIPTION ERROR BUDGET (REQUEST 1)")
print("=" * 94)

def run_2p_table(title, obs, sig_obs, tm_vec, diff_err, use_zenodo=False, extra_C=None):
    print(f"\n--- {title} ---")
    out = {}
    for c in COMPS:
        q5 = to_5obs(get_b23_10obs(c, consistent_sf3_yr=True, use_zenodo=use_zenodo))
        C = build_cov5(sig_obs, comp_name=c, diff_err=diff_err)
        if extra_C is not None:
            C = C + extra_C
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

res_ssm_d15  = run_2p_table("4A1. SSM  (no TM, consistent 15% diff err) [GG24 + BA04]",
                            OBS_GG24_BA04, SIG_GG24_BA04, np.zeros(5), 0.15)
res_nssm_d15 = run_2p_table("4A2. NSSM (fiducial CLES D_R, consistent 15% diff err) [GG24 + BA04]",
                            OBS_GG24_BA04, SIG_GG24_BA04, TM_FIDUCIAL, 0.15)
res_nssm_d15_tm4 = run_2p_table("4A3. NSSM (fiducial CLES D_R, 15% diff + 4-CLES TM cov) [GG24 + BA04]",
                                OBS_GG24_BA04, SIG_GG24_BA04, TM_FIDUCIAL, 0.15, extra_C=COV_TM4)
res_nssm_d0  = run_2p_table("4B1. NSSM (fiducial CLES D_R, fixed 0% diff err) [GG24 + BA04]",
                            OBS_GG24_BA04, SIG_GG24_BA04, TM_FIDUCIAL, 0.00)
res_ssm_d0   = run_2p_table("4B2. SSM  (no TM, fixed 0% diff err) [GG24 + BA04]",
                            OBS_GG24_BA04, SIG_GG24_BA04, np.zeros(5), 0.00)

# Exact Request 1 assertions reproducing reviewer's numbers:
assert abs(res_ssm_d15["AG26"][1] - 3.44) < 0.02 and abs(res_nssm_d15["AG26"][1] - 6.65) < 0.02
assert abs(res_nssm_d15["AG26"][2] - 0.084) < 0.002
assert abs(res_nssm_d15["AAG21"][1] - 7.43) < 0.02 and abs(res_nssm_d15["AAG21"][2] - 0.060) < 0.002
assert abs(res_nssm_d15["AGSS09met"][1] - 8.89) < 0.02 and res_nssm_d15["AGSS09met"][2] < 0.035
assert abs(res_nssm_d0["AG26"][1] - 10.62) < 0.02 and abs(res_ssm_d0["AG26"][1] - 3.46) < 0.02

print("\n4C. Consistent Diffusion-Error Sensitivity Sweep (0%, 7.5% V17 half-diff, 10%, 15%):")
for derr in (0.0, 0.075, 0.10, 0.15):
    parts_s, parts_n = [], []
    for c in ("AGSS09met", "AAG21", "AG26", "BLP25"):
        q5 = to_5obs(get_b23_10obs(c))
        C = build_cov5(SIG_GG24_BA04, comp_name=c, diff_err=derr)
        cs = gls_fit(np.log(OBS_GG24_BA04) - np.log(q5), J_KAP5, C)[0]
        cn = gls_fit(np.log(OBS_GG24_BA04) - np.log(q5) - TM_FIDUCIAL, J_KAP5, C)[0]
        parts_s.append(f"{c}:{cs:.2f}({stats.chi2.sf(cs,3):.3f})")
        parts_n.append(f"{c}:{cn:.2f}({stats.chi2.sf(cn,3):.3f})")
    print(f"  diff={derr*100:4.1f}% | SSM: {' '.join(parts_s)} || NSSM: {' '.join(parts_n)}")

print("\n4D. Full Range Across ALL 6 Mixing Prescriptions [GG24 + BA04] (consistent 15% vs fixed 0% diff):")
tm_range_store = {}
for c in COMPS:
    q5 = to_5obs(get_b23_10obs(c))
    tm_range_store[c] = {}
    for derr in (0.15, 0.0):
        C = build_cov5(SIG_GG24_BA04, comp_name=c, diff_err=derr)
        vals = []
        for tn, tv in TM_MODELS.items():
            c2 = gls_fit(np.log(OBS_GG24_BA04) - np.log(q5) - tv, J_KAP5, C)[0]
            vals.append((tn, c2, float(stats.chi2.sf(c2, 3))))
        c2s = [v[1] for v in vals]
        ps  = [v[2] for v in vals]
        tm_range_store[c][derr] = (min(c2s), max(c2s), min(ps), max(ps), vals)
        print(f"  {c:9s} diff={derr*100:4.1f}%: chi2=[{min(c2s):5.2f}, {max(c2s):5.2f}] p=[{min(ps):.4f}, {max(ps):.4f}] | "
              + ", ".join(f"{n}:{x:.2f}" for n, x, _ in vals))

assert abs(tm_range_store["GS98"][0.15][0] - 1.82) < 0.02 and abs(tm_range_store["GS98"][0.15][1] - 5.43) < 0.02
assert abs(tm_range_store["AG26"][0.15][0] - 5.28) < 0.02 and abs(tm_range_store["AG26"][0.15][1] - 10.36) < 0.02
assert abs(tm_range_store["AG26"][0.0][0] - 7.56) < 0.02 and abs(tm_range_store["AG26"][0.0][1] - 18.26) < 0.02

print("\n4E. Cross-checks (Consistent 15% diff vs fixed 0% diff): Borexino-final CNO, Zenodo B23, Villante 2010 2-zone:")
for derr in (0.15, 0.0):
    bx_p, zen_p, v10_p = [], [], []
    for c in ("AGSS09met", "AAG21", "AG26", "BLP25"):
        q5   = to_5obs(get_b23_10obs(c))
        q5_z = to_5obs(get_b23_10obs(c, use_zenodo=True))
        cb = gls_fit(np.log(OBS_BX_BA04) - np.log(q5) - TM_FIDUCIAL, J_KAP5, build_cov5(SIG_BX_BA04, c, derr))[0]
        cz = gls_fit(np.log(OBS_GG24_BA04) - np.log(q5_z) - TM_FIDUCIAL, J_KAP5, build_cov5(SIG_GG24_BA04, c, derr))[0]
        cv = gls_fit(np.log(OBS_GG24_BA04) - np.log(q5) - TM_FIDUCIAL, J_2ZONE, build_cov5(SIG_GG24_BA04, c, derr))[0]
        bx_p.append(f"{c}:{cb:.2f}({stats.chi2.sf(cb,3):.3f})")
        zen_p.append(f"{c}:{cz:.2f}({stats.chi2.sf(cz,3):.3f})")
        v10_p.append(f"{c}:{cv:.2f}({stats.chi2.sf(cv,3):.3f})")
    print(f"  diff={derr*100:4.1f}% Bx-final : " + " | ".join(bx_p))
    print(f"  diff={derr*100:4.1f}% ZenodoB23: " + " | ".join(zen_p))
    print(f"  diff={derr*100:4.1f}% Villante : " + " | ".join(v10_p))

# Verify Borexino-final with consistent 15% diff (fiducial + 6-prescription span for AG26):
C_bx_ag26_d15 = build_cov5(SIG_BX_BA04, "AG26", 0.15)
c2_bx_ag26_d15 = gls_fit(np.log(OBS_BX_BA04) - np.log(q_ag26_5) - TM_FIDUCIAL, J_KAP5, C_bx_ag26_d15)[0]
bx_ag26_6 = [gls_fit(np.log(OBS_BX_BA04) - np.log(q_ag26_5) - tv, J_KAP5, C_bx_ag26_d15)[0] for tv in TM_MODELS.values()]
print(f"  diff=15.0% Bx-final AG26 6-TM range: chi2=[{min(bx_ag26_6):.2f}, {max(bx_ag26_6):.2f}], "
      f"p=[{stats.chi2.sf(max(bx_ag26_6),3):.4f}, {stats.chi2.sf(min(bx_ag26_6),3):.4f}]")
assert abs(c2_bx_ag26_d15 - 8.21) < 0.02 and stats.chi2.sf(c2_bx_ag26_d15, 3) < 0.045
assert abs(min(bx_ag26_6) - 6.88) < 0.02 and abs(max(bx_ag26_6) - 11.90) < 0.02

# ==============================================================================
# SECTION 5: CORRECTED 3-PARAM NON-NEGATIVE OPACITY CONE (CONSISTENT 15% & 0% DIFF)
# ==============================================================================
print("\n" + "=" * 94)
print("SECTION 5: 3-PARAM NON-NEGATIVE OPACITY CONE (ka>=0, ka+kb>=0, kloc>=0) vs MONOTONE (kb>=0)")
print("=" * 94)

basis_store = {}
for derr in (0.15, 0.0):
    print(f"\n5A. 5-Observable Opacity Basis Comparison under NSSM [GG24 + BA04] (diff_err = {derr*100:.0f}%):")
    basis_store[derr] = {}
    for bname, J, A_con in [
        ("2-param linear NON-NEGATIVE (ka>=0, ka+kb>=0)",     J_KAP5,  A_NONNEG_2LIN),
        ("3-param NON-NEGATIVE (ka>=0, ka+kb>=0, kloc>=0)",   J_3OPAC, A_NONNEG_3),
        ("3-param MONOTONE (ka>=0, kb>=0, kloc>=0)",          J_3OPAC, A_MONO_3),
        ("3-param (ka, kb, kloc) unconstrained",              J_3OPAC, None),
    ]:
        print(f"  -- {bname} --")
        dof5 = 5 - J.shape[1]
        basis_store[derr][bname] = {}
        for c in ("AGSS09met", "AAG21", "AG26", "BLP25", "MB22p"):
            q5 = to_5obs(get_b23_10obs(c))
            C = build_cov5(SIG_GG24_BA04, comp_name=c, diff_err=derr)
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
            basis_store[derr][bname][c] = (c5, c_zx, c_tot, ph, p5, pz, act)
            pstr = ", ".join(f"{v*100:+5.1f}%" for v in ph)
            print(f"    {c:9s}: c2_5({dof5}d)={c5:5.2f} (p={p5:.4f}) | +G1({dof5+1}d)={c_tot:5.2f} "
                  f"(p={pz:.4f}, dZ={c_zx:4.2f}) | p=[{pstr}] act={act}")

assert abs(basis_store[0.15]["3-param NON-NEGATIVE (ka>=0, ka+kb>=0, kloc>=0)"]["AG26"][0] - 4.98) < 0.02
assert abs(basis_store[0.0]["3-param NON-NEGATIVE (ka>=0, ka+kb>=0, kloc>=0)"]["AG26"][0] - 6.05) < 0.02
assert abs(basis_store[0.0]["3-param MONOTONE (ka>=0, kb>=0, kloc>=0)"]["AG26"][0] - 7.42) < 0.02
for derr in (0.15, 0.0):
    for c in ("AGSS09met", "AAG21", "AG26", "BLP25", "MB22p"):
        assert basis_store[derr]["3-param NON-NEGATIVE (ka>=0, ka+kb>=0, kloc>=0)"][c][5] > 0.05

print("\n5B. Sensitivity to rho(7Be, 8B) in [-0.5, 0] and S11 error (0.5% vs 1.5%) [AG26+TM, diff=15%]:")
for s11_e in (0.005, 0.015):
    c_vals = [gls_fit(y_ag26_tm, J_KAP5, build_cov5(SIG_GG24_BA04, "AG26", 0.15, s11_err=s11_e, rho_BeB=rho))[0]
              for rho in (-0.5, -0.3, 0.0)]
    print(f"    s11={s11_e*100:.1f}%: chi2_ab across rho in [-0.5, 0] = [{min(c_vals):.2f}, {max(c_vals):.2f}]")
    assert max(c_vals) - min(c_vals) < 0.05

# ==============================================================================
# SECTION 6: UNCERTAINTY-PROPAGATED HELIUM-8B SCALING RELATION (NO FLOOR)
# ==============================================================================
print("\n" + "=" * 94)
print("SECTION 6: UNCERTAINTY-PROPAGATED HELIUM-8B SCALING RELATION (CONSISTENT 15% & 0% DIFF)")
print("=" * 94)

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

for derr in (0.15, 0.0):
    C_ag = build_cov5(SIG_GG24_BA04, comp_name="AG26", diff_err=derr)
    C_noY = C_ag.copy(); C_noY[3, 3] -= SIG_GG24_BA04[3]**2
    sig_8B = math.sqrt(C_ag[1, 1])
    sig_Ypred = math.sqrt(float(v_YB @ C_noY @ v_YB))
    print(f"6A. AG26 (diff_err={derr*100:4.1f}%): sig(8B)={sig_8B*100:.2f}%, "
          f"sig(Y_s^pred excl. Y_obs)={sig_Ypred*100:.2f}% (+/-{0.2568*sig_Ypred:.4f} at 0.2568)")

C_ag26_d15 = build_cov5(SIG_GG24_BA04, comp_name="AG26", diff_err=0.15)
C_ag26_d15_noY = C_ag26_d15.copy(); C_ag26_d15_noY[3, 3] -= SIG_GG24_BA04[3]**2
sig_lnYpred_d15 = math.sqrt(float(v_YB @ C_ag26_d15_noY @ v_YB))
C_ag26_d0  = build_cov5(SIG_GG24_BA04, comp_name="AG26", diff_err=0.0)
C_ag26_d0_noY = C_ag26_d0.copy(); C_ag26_d0_noY[3, 3] -= SIG_GG24_BA04[3]**2
sig_lnYpred_d0 = math.sqrt(float(v_YB @ C_ag26_d0_noY @ v_YB))

y_kb0_520, ka0, _ = implied_ys(q_ag26_5, TM_FIDUCIAL, 5.20, "kb0")
y_kb0_468, _, _   = implied_ys(q_ag26_5, TM_FIDUCIAL, 5.20 * 0.90, "kb0")
y_kbn_520, kan, _ = implied_ys(q_ag26_5, TM_FIDUCIAL, 5.20, "kb_neg_ka")
y_kbn_468, _, _   = implied_ys(q_ag26_5, TM_FIDUCIAL, 5.20 * 0.90, "kb_neg_ka")
print(f"6B. AG26 + fiducial TM implied Y_s:")
print(f"    kb=0,   Phi(8B)=5.20: {y_kb0_520:.4f} +/- {y_kb0_520*sig_lnYpred_d15:.4f} (15%d) / +/- {y_kb0_520*sig_lnYpred_d0:.4f} (0%d)")
print(f"    kb=0,   Phi(8B)=4.68: {y_kb0_468:.4f} | kb=-ka, 5.20: {y_kbn_520:.4f} | kb=-ka, 4.68: {y_kbn_468:.4f}")
assert abs(y_kb0_520 - 0.2568) < 0.0002 and abs(y_kb0_468 - 0.2511) < 0.0002 and abs(y_kbn_520 - 0.2534) < 0.0002

print("6C. Spread across all 6 mixing prescriptions (AG26, Phi(8B)=5.20, consistent 15% diff z-scores):")
ys_kb0_all, ys_kbn_all = [], []
s_ba_d15  = math.sqrt(float(v_YB @ build_cov5(SIG_GG24_BA04, "AG26", 0.15) @ v_YB))
s_b26_d15 = math.sqrt(float(v_YB @ build_cov5(SIG_GG24_B26Y, "AG26", 0.15) @ v_YB))
for tn, tv in TM_MODELS.items():
    y0, _, _ = implied_ys(q_ag26_5, tv, 5.20, "kb0")
    yn, _, _ = implied_ys(q_ag26_5, tv, 5.20, "kb_neg_ka")
    ys_kb0_all.append(y0); ys_kbn_all.append(yn)
    z_ba  = float(v_YB @ (np.log(OBS_GG24_BA04) - np.log(q_ag26_5) - tv)) / s_ba_d15
    z_b26 = float(v_YB @ (np.log(OBS_GG24_B26Y) - np.log(q_ag26_5) - tv)) / s_b26_d15
    print(f"    {tn:13s}: Y(kb=0)={y0:.4f}+/-{y0*sig_lnYpred_d15:.4f} | Y(kb=-ka)={yn:.4f} | "
          f"z_BA04(15%d)={z_ba:+.2f}s, z_B26(15%d)={z_b26:+.2f}s")
print(f"    Full central spread: kb=0 [{min(ys_kb0_all):.4f}, {max(ys_kb0_all):.4f}] | "
      f"kb=-ka [{min(ys_kbn_all):.4f}, {max(ys_kbn_all):.4f}]")
assert abs(min(ys_kb0_all) - 0.2536) < 0.0002 and abs(max(ys_kb0_all) - 0.2619) < 0.0002

print("6D. Consistent I_YB z-scores vs BA04, AG26, and Buldgen+26 (15% diff in BOTH SSM & NSSM, plus 0% ref):")
for y_lbl, obs_v, sig_v in [
    ("BA04 (0.2485+/-0.0035)", OBS_GG24_BA04,  SIG_GG24_BA04),
    ("AG26 (0.2506+/-0.0042)", OBS_GG24_AG26Y, SIG_GG24_AG26Y),
    ("B26  (0.2575+/-0.0025)", OBS_GG24_B26Y,  SIG_GG24_B26Y),
]:
    parts = []
    for c in ("GS98", "AAG21", "AG26", "MB22p"):
        q5 = to_5obs(get_b23_10obs(c))
        s15 = math.sqrt(float(v_YB @ build_cov5(sig_v, c, 0.15) @ v_YB))
        s0  = math.sqrt(float(v_YB @ build_cov5(sig_v, c, 0.00) @ v_YB))
        r_s = float(v_YB @ (np.log(obs_v) - np.log(q5)))
        r_n = float(v_YB @ (np.log(obs_v) - np.log(q5) - TM_FIDUCIAL))
        parts.append(f"{c}:SSM={r_s/s15:+.2f}s({r_s/s0:+.2f}s0),NSSM={r_n/s15:+.2f}s({r_n/s0:+.2f}s0)")
    print(f"  vs {y_lbl}: " + " | ".join(parts))

# ==============================================================================
# SECTION 7: SOUND-SPEED PROFILE TESTS — SINGLE-RADIUS & FULL 5-RADIUS JOINT FITS (REQUEST 2)
# ==============================================================================
print("\n" + "=" * 94)
print("SECTION 7: SOUND-SPEED PROFILE AUDIT — SINGLE-RADIUS & FULL 5-RADIUS JOINT FITS (REQUEST 2)")
print("=" * 94)

print("7A. Forward Sound-Speed Test (Baseline + 5-obs Fitted Opacity + TM vs BiSON-13, consistent 15% diff):")
ag26_cs_store = {}
for c in ("AG26", "BLP25"):
    q5 = to_5obs(get_b23_10obs(c))
    C5 = build_cov5(SIG_GG24_BA04, comp_name=c, diff_err=0.15)
    C_c5 = build_cov(A_C5_NUC, A_C5_ENV, A_C5_EL, SIG_INV5, comp_name=c, diff_err=0.15)
    s_c5 = np.sqrt(np.diag(C_c5))
    y_ssm5 = np.log(OBS_GG24_BA04) - np.log(q5)
    y_tm5  = y_ssm5 - TM_FIDUCIAL
    _, p_slin, _, _ = gls_fit(y_ssm5, J_KAP5, C5)
    _, p_tlin, _, _ = gls_fit(y_tm5,  J_KAP5, C5)
    _, p_3nn,  _    = gls_fit_ineq(y_tm5, J_3OPAC, C5, A_NONNEG_3)
    _, p_3u,   _, _ = gls_fit(y_tm5,  J_3OPAC, C5)
    print(f"  [{c}] (d=15% total non-op 1-sigma at 0.48, 0.66 R_sun = {s_c5[3]*100:.3f}%, {s_c5[4]*100:.3f}%):")
    for lbl, p3, use_d72 in [
        ("SSM baseline",               [0.0, 0.0, 0.0],             False),
        ("SSM + 2p linear fit",        [p_slin[0], p_slin[1], 0.0], False),
        ("NSSM + 2p linear (TM_c=0)",  [p_tlin[0], p_tlin[1], 0.0], False),
        ("NSSM + 2p linear (TM_c=d72)",[p_tlin[0], p_tlin[1], 0.0], True),
        ("NSSM + 3p NONNEG (TM_c=0)",  p_3nn,                       False),
        ("NSSM + 3p NONNEG (TM_c=d72)",p_3nn,                       True),
        ("NSSM + 3p UNCON  (TM_c=0)",  p_3u,                        False),
        ("NSSM + 3p UNCON  (TM_c=d72)",p_3u,                        True),
    ]:
        res = BASE_DC5[c] - (dc_tm5_d72 if use_d72 else np.zeros(5)) - J_C5 @ np.array(p3)
        rms5 = math.sqrt(float(np.mean(res**2)))
        z48, z66 = res[3] / s_c5[3], res[4] / s_c5[4]
        if c == "AG26":
            ag26_cs_store[lbl] = (res, rms5, z48, z66)
        print(f"    {lbl:28s}: p=[{p3[0]*100:+5.1f},{p3[1]*100:+6.1f},{p3[2]*100:+5.1f}]% | "
              f"dc48={res[3]*100:+5.2f}%({z48:+4.1f}s) | dc66={res[4]*100:+5.2f}%({z66:+4.1f}s) | RMS5={rms5*100:.2f}%")

assert ag26_cs_store["SSM + 2p linear fit"][1] < ag26_cs_store["SSM baseline"][1]
assert ag26_cs_store["NSSM + 2p linear (TM_c=0)"][1] < ag26_cs_store["SSM baseline"][1]
assert ag26_cs_store["NSSM + 3p NONNEG (TM_c=0)"][2] > 3.5
assert ag26_cs_store["NSSM + 3p UNCON  (TM_c=0)"][2] > 5.5

# 7B. Single-radius joint 6-observable fit [5 global + c(r_i)] across ALL FIVE radii (Request 2):
print("\n7B. Single-Radius Joint 6-Observable Fit [5 global + c(r_i)] across ALL FIVE radii (3 dof):")
single_r_store = {}
for idx, rval in enumerate(R5_CS):
    A6_N = np.vstack([A5_NUC, A_C5_NUC[idx:idx+1]])
    A6_E = np.vstack([A5_ENV, A_C5_ENV[idx:idx+1]])
    A6_L = np.vstack([A5_EL,  A_C5_EL[idx:idx+1]])
    J6_3 = np.vstack([J_3OPAC, J_C5[idx:idx+1]])
    S6   = np.concatenate([SIG_GG24_BA04, [SIG_INV5[idx]]])
    single_r_store[rval] = {}
    print(f"  -- r = {rval:.2f} R_sun (sigma_inv={SIG_INV5[idx]*100:.3f}%) --")
    for mlbl, tm5, tmc, derr in [
        ("SSM  (d=15%)         ", np.zeros(5), 0.0,             0.15),
        ("NSSM (d=0%,  TMc=0)  ", TM_FIDUCIAL, 0.0,             0.00),
        ("NSSM (d=15%, TMc=0)  ", TM_FIDUCIAL, 0.0,             0.15),
        ("NSSM (d=15%, TMc=d72)", TM_FIDUCIAL, dc_tm5_d72[idx], 0.15),
    ]:
        single_r_store[rval][mlbl.strip()] = {}
        parts = []
        for c in COMPS:
            q5 = to_5obs(get_b23_10obs(c))
            y6 = np.concatenate([np.log(OBS_GG24_BA04) - np.log(q5) - tm5, [BASE_DC5[c][idx] - tmc]])
            C6 = build_cov(A6_N, A6_E, A6_L, S6, comp_name=c, diff_err=derr)
            cu, pu, _, _ = gls_fit(y6, J6_3, C6)
            pval = float(stats.chi2.sf(cu, 3))
            single_r_store[rval][mlbl.strip()][c] = (cu, pval, pu)
            parts.append(f"{c}:{cu:.2f}({pval:.3f})")
        print(f"    {mlbl}: " + " | ".join(parts))

# Verify exact Reviewer Request 2 single-radius checks + consistent d=15% checks:
assert abs(single_r_store[0.15]["NSSM (d=0%,  TMc=0)"]["AG26"][1] - 0.105) < 0.002
assert abs(single_r_store[0.28]["NSSM (d=0%,  TMc=0)"]["GS98"][1] - 0.009) < 0.002
assert abs(single_r_store[0.48]["NSSM (d=0%,  TMc=0)"]["AG26"][1] - 0.023) < 0.002
assert abs(single_r_store[0.48]["NSSM (d=15%, TMc=0)"]["AG26"][1] - 0.105) < 0.002
assert abs(single_r_store[0.48]["NSSM (d=15%, TMc=d72)"]["AG26"][1] - 0.077) < 0.002

# Print 6-prescription spread for c(0.48) at d=15% & d=0%:
A6_N48 = np.vstack([A5_NUC, A_C5_NUC[3:4]])
A6_E48 = np.vstack([A5_ENV, A_C5_ENV[3:4]])
A6_L48 = np.vstack([A5_EL,  A_C5_EL[3:4]])
J6_348 = np.vstack([J_3OPAC, J_C5[3:4]])
S6_48  = np.concatenate([SIG_GG24_BA04, [SIG_INV5[3]]])
for derr in (0.15, 0.0):
    C6_ag = build_cov(A6_N48, A6_E48, A6_L48, S6_48, comp_name="AG26", diff_err=derr)
    c_list = [gls_fit(np.concatenate([np.log(OBS_GG24_BA04) - np.log(q_ag26_5) - tv, [BASE_DC5["AG26"][3]]]),
                      J6_348, C6_ag)[0] for tv in TM_MODELS.values()]
    p_list = [float(stats.chi2.sf(x, 3)) for x in c_list]
    print(f"  6-obs [5+c(0.48)] AG26 spread across 6 TM models (diff={derr*100:4.1f}%, TMc=0): "
          f"chi2=[{min(c_list):.2f}, {max(c_list):.2f}], p=[{min(p_list):.4f}, {max(p_list):.4f}]")

# Diagnose the r = 0.28 R_sun radial derivative node & model covariance:
C_c5_mod_gs98 = build_cov(A_C5_NUC, A_C5_ENV, A_C5_EL, np.zeros(5), comp_name="GS98", diff_err=0.15)
s_mod_gs98 = np.sqrt(np.diag(C_c5_mod_gs98))
R_mod_gs98 = C_c5_mod_gs98 / np.outer(s_mod_gs98, s_mod_gs98)
print(f"\n  Derivative-node check at R5_CS (GS98, d=15%):")
print(f"    sigma_mod (%): {np.round(s_mod_gs98*100, 4)}  (node at r=0.28 -> 0.0283%!)")
print(f"    R_mod(0.06,0.15)={R_mod_gs98[0,1]:+.3f}, R_mod(0.48,0.66)={R_mod_gs98[3,4]:+.3f}")
assert s_mod_gs98[2] < 0.00035 and R_mod_gs98[3, 4] > 0.93

# 7C. FULL 5-RADIUS JOINT FIT [5 global + ALL 5 radii] (10 observables, 7 dof) across 6 stated radial correlations:
print("\n7C. FULL 5-RADIUS JOINT FIT [5 global + all 5 radii] (10 obs, 7 dof, consistent 15% diff):")
A10_N = np.vstack([A5_NUC, A_C5_NUC])
A10_E = np.vstack([A5_ENV, A_C5_ENV])
A10_L = np.vstack([A5_EL,  A_C5_EL])
J10_3 = np.vstack([J_3OPAC, J_C5])

inv_cov_models = [
    ("Uncorrelated (Vinyoles+17/Villante+14)", np.diag(SIG_INV5**2)),
    ("Exp L_c=0.05 R_sun (Basu+09 SOLA)",      np.outer(SIG_INV5, SIG_INV5) * R_exp(R5_CS, 0.05)),
    ("Exp L_c=0.15 R_sun",                     np.outer(SIG_INV5, SIG_INV5) * R_exp(R5_CS, 0.15)),
    ("Exp L_c=0.30 R_sun",                     np.outer(SIG_INV5, SIG_INV5) * R_exp(R5_CS, 0.30)),
    ("Component V17-Fig3 (Freq+Param+Ref)",
     np.outer(SIG_FREQ5, SIG_FREQ5) * R_exp(R5_CS, 0.05)
     + np.outer(SIG_PARAM5, SIG_PARAM5) * R_exp(R5_CS, 0.15)
     + np.outer(SIG_REF5, SIG_REF5) * R_mod_gs98),
    ("Constant equicorrelation rho=0.50",      np.outer(SIG_INV5, SIG_INV5) * (0.5 * np.ones((5, 5)) + 0.5 * np.eye(5))),
]

fit10_store = {}
for mname, C_inv5 in inv_cov_models:
    print(f"  -- {mname} --")
    fit10_store[mname] = {}
    for mlbl, tm5, tmc5 in [
        ("SSM  (d=15%)         ", np.zeros(5), np.zeros(5)),
        ("NSSM (d=15%, TMc=0)  ", TM_FIDUCIAL, np.zeros(5)),
        ("NSSM (d=15%, TMc=d72)", TM_FIDUCIAL, dc_tm5_d72),
    ]:
        fit10_store[mname][mlbl.strip()] = {}
        parts = []
        for c in COMPS:
            q5 = to_5obs(get_b23_10obs(c))
            y10 = np.concatenate([np.log(OBS_GG24_BA04) - np.log(q5) - tm5, BASE_DC5[c] - tmc5])
            C10 = build_cov(A10_N, A10_E, A10_L, np.concatenate([SIG_GG24_BA04, np.zeros(5)]), comp_name=c, diff_err=0.15)
            C10[5:, 5:] += C_inv5
            cu, pu, _, _ = gls_fit(y10, J10_3, C10)
            pval = float(stats.chi2.sf(cu, 7))
            fit10_store[mname][mlbl.strip()][c] = (cu, pval, pu)
            parts.append(f"{c}:{cu:.2f}({pval:.4f})")
        print(f"    {mlbl}: " + " | ".join(parts))

# Verify 10-obs findings across ALL 6 correlation structures + Cholesky decomposition & fitted kb:
q5_gs_chk = to_5obs(get_b23_10obs("GS98"))
y10_gs_chk = np.concatenate([np.log(OBS_GG24_BA04) - np.log(q5_gs_chk), BASE_DC5["GS98"]])
C10_gs_chk = build_cov(A10_N, A10_E, A10_L, np.concatenate([SIG_GG24_BA04, SIG_INV5]), comp_name="GS98", diff_err=0.15)
_, pu_gs_chk, _, _ = gls_fit(y10_gs_chk, J10_3, C10_gs_chk)
w_gs10 = np.linalg.solve(np.linalg.cholesky(C10_gs_chk), y10_gs_chk - J10_3 @ pu_gs_chk)
kb_ag_r0  = fit10_store["Uncorrelated (Vinyoles+17/Villante+14)"]["NSSM (d=15%, TMc=0)"]["AG26"][2][1]
kb_ag_l15 = fit10_store["Exp L_c=0.15 R_sun"]["NSSM (d=15%, TMc=0)"]["AG26"][2][1]
print(f"  10-obs GS98 SSM Cholesky w^2 breakdown: c(0.28)={w_gs10[7]**2:.2f}, c(0.48->0.66)={w_gs10[9]**2:.2f} (sum={np.sum(w_gs10**2):.2f})")
print(f"  10-obs AG26 NSSM (TMc=0) fitted kb: {kb_ag_r0*100:+.1f}% (rho=0), {kb_ag_l15*100:+.1f}% (L_c=0.15) [strictly > 0, closing kb=-ka]")
assert abs(w_gs10[9]**2 - 16.60) < 0.05 and abs(w_gs10[7]**2 - 6.21) < 0.05
assert abs(kb_ag_r0 * 100 - 11.4) < 0.2 and abs(kb_ag_l15 * 100 - 8.5) < 0.2

for mname, _ in inv_cov_models:
    for c in COMPS:
        assert fit10_store[mname]["SSM  (d=15%)"][c][1] < 0.001
        assert fit10_store[mname]["NSSM (d=15%, TMc=0)"][c][1] < 0.015
    for c in ("AGSS09met", "AAG21", "AG26"):
        assert fit10_store[mname]["NSSM (d=15%, TMc=0)"][c][2][1] > 0.05  # strictly positive kb!
    assert (fit10_store[mname]["NSSM (d=15%, TMc=0)"]["AG26"][0]
            - fit10_store[mname]["NSSM (d=15%, TMc=0)"]["BLP25"][0]) > 14.0

# 7D. Vinyoles+17 no-peak 4-radius fit [0.06, 0.15, 0.28, 0.48] AND Song+18 GP residual opacity (5x5 block & full 10x10):
print("\n7D. Vinyoles+17 No-Peak 4-Radius Fit & Song+18 GP Residual Opacity (L_GP=0.2, 5x5 block & full 10x10 Figs. 7-9):")
# Verify single-radius r=0.28 GS98 SSM restoration under Song+18 GP:
A6_N28 = np.vstack([A5_NUC, A_C5_NUC[2:3]])
A6_E28 = np.vstack([A5_ENV, A_C5_ENV[2:3]])
A6_L28 = np.vstack([A5_EL,  A_C5_EL[2:3]])
J6_328 = np.vstack([J_3OPAC, J_C5[2:3]])
S6_28_gp = np.concatenate([SIG_GG24_BA04, [math.hypot(SIG_INV5[2], math.sqrt(C_GP_RES5[2, 2]))]])
y6_gs28 = np.concatenate([np.log(OBS_GG24_BA04) - np.log(q5_gs_chk), [BASE_DC5["GS98"][2]]])
c28_gp_gs = gls_fit(y6_gs28, J6_328, build_cov(A6_N28, A6_E28, A6_L28, S6_28_gp, comp_name="GS98", diff_err=0.15))[0]
p28_gp_gs = float(stats.chi2.sf(c28_gp_gs, 3))
print(f"  r=0.28 node cured by Song+18 GP (GS98 SSM, d=15%): chi2={single_r_store[0.28]['SSM  (d=15%)']['GS98'][0]:.2f} "
      f"(p={single_r_store[0.28]['SSM  (d=15%)']['GS98'][1]:.3f}) -> {c28_gp_gs:.2f} (p={p28_gp_gs:.3f})")
assert abs(p28_gp_gs - 0.412) < 0.003

idx4 = [0, 1, 2, 3]
A9_N = np.vstack([A5_NUC, A_C5_NUC[idx4]])
A9_E = np.vstack([A5_ENV, A_C5_ENV[idx4]])
A9_L = np.vstack([A5_EL,  A_C5_EL[idx4]])
J9_3 = np.vstack([J_3OPAC, J_C5[idx4]])

gp_store = {}
for cfg_lbl, use_all5, gp_mode, L_inv in [
    ("9-obs no-peak (6d) | no GP | uncorr inv",                False, "none", None),
    ("9-obs no-peak (6d) | no GP | Exp L_c=0.15",              False, "none", 0.15),
    ("10-obs all-5  (7d) | Song+18 GP 5x5  L=0.2 | uncorr",    True,  "5x5",  None),
    ("10-obs all-5  (7d) | Song+18 GP 5x5  L=0.2 | L_c=0.15",  True,  "5x5",  0.15),
    ("10-obs all-5  (7d) | Song+18 GP 10x10 L=0.2 | uncorr",   True,  "10x10",None),
    ("10-obs all-5  (7d) | Song+18 GP 10x10 L=0.2 | L_c=0.15", True,  "10x10",0.15),
    ("9-obs no-peak (6d) | Song+18 GP 5x5  L=0.2 | uncorr",    False, "5x5",  None),
    ("9-obs no-peak (6d) | Song+18 GP 5x5  L=0.2 | L_c=0.15",  False, "5x5",  0.15),
    ("9-obs no-peak (6d) | Song+18 GP 10x10 L=0.2 | uncorr",   False, "10x10",None),
    ("9-obs no-peak (6d) | Song+18 GP 10x10 L=0.2 | L_c=0.15", False, "10x10",0.15),
]:
    print(f"  -- {cfg_lbl} --")
    gp_store[cfg_lbl] = {}
    idx_use = [0, 1, 2, 3, 4] if use_all5 else idx4
    sel_all = [0, 1, 2, 3, 4] + [5 + i for i in idx_use]
    dof = 5 + len(idx_use) - 3
    An = A10_N if use_all5 else A9_N
    Ae = A10_E if use_all5 else A9_E
    Al = A10_L if use_all5 else A9_L
    Jk = J10_3 if use_all5 else J9_3
    R_i = np.eye(5) if L_inv is None else R_exp(R5_CS, L_inv)
    C_inv_sub = (np.outer(SIG_INV5, SIG_INV5) * R_i)[np.ix_(idx_use, idx_use)]
    for mlbl, tm5, tmc_full in [
        ("SSM  (d=15%)         ", np.zeros(5), np.zeros(5)),
        ("NSSM (d=15%, TMc=0)  ", TM_FIDUCIAL, np.zeros(5)),
        ("NSSM (d=15%, TMc=d72)", TM_FIDUCIAL, dc_tm5_d72),
    ]:
        gp_store[cfg_lbl][mlbl.strip()] = {}
        parts = []
        for c in COMPS:
            q5 = to_5obs(get_b23_10obs(c))
            yk = np.concatenate([np.log(OBS_GG24_BA04) - np.log(q5) - tm5, BASE_DC5[c][idx_use] - tmc_full[idx_use]])
            Ck = build_cov(An, Ae, Al, np.concatenate([SIG_GG24_BA04, np.zeros(len(idx_use))]), comp_name=c, diff_err=0.15)
            Ck[5:, 5:] += C_inv_sub
            if gp_mode == "5x5":
                Ck[5:, 5:] += C_GP_RES5[np.ix_(idx_use, idx_use)]
            elif gp_mode == "10x10":
                Ck += C_GP_RES10[np.ix_(sel_all, sel_all)]
            cu, pu, _, _ = gls_fit(yk, Jk, Ck)
            pv = float(stats.chi2.sf(cu, dof))
            gp_store[cfg_lbl][mlbl.strip()][c] = (cu, pv, pu)
            parts.append(f"{c}:{cu:.2f}({pv:.3f})")
        print(f"    {mlbl}: " + " | ".join(parts))

# Verify Song+18 GP diagnostics on BOTH 10-obs all-5 (full 10x10) AND 9-obs no-peak (5x5 & 10x10):
for cfg in ("10-obs all-5  (7d) | Song+18 GP 10x10 L=0.2 | uncorr",
            "10-obs all-5  (7d) | Song+18 GP 10x10 L=0.2 | L_c=0.15"):
    for c in ("GS98", "BLP25", "MB22p"):
        assert gp_store[cfg]["SSM  (d=15%)"][c][1] > 0.08
        assert gp_store[cfg]["NSSM (d=15%, TMc=0)"][c][1] > 0.13
    for c in ("AGSS09met", "AAG21", "AG26"):
        assert gp_store[cfg]["SSM  (d=15%)"][c][1] < 0.02
        assert gp_store[cfg]["NSSM (d=15%, TMc=0)"][c][1] < 0.02
for cfg in ("9-obs no-peak (6d) | Song+18 GP 5x5  L=0.2 | uncorr",
            "9-obs no-peak (6d) | Song+18 GP 5x5  L=0.2 | L_c=0.15"):
    for c in COMPS:
        assert gp_store[cfg]["SSM  (d=15%)"][c][1] > 0.09
    for c in ("GS98", "BLP25", "MB22p"):
        assert gp_store[cfg]["NSSM (d=15%, TMc=0)"][c][1] > 0.35
    assert 0.05 < gp_store[cfg]["NSSM (d=15%, TMc=0)"]["AG26"][1] < 0.08
    assert gp_store[cfg]["NSSM (d=15%, TMc=0)"]["AGSS09met"][1] < 0.045
for cfg in ("9-obs no-peak (6d) | Song+18 GP 10x10 L=0.2 | uncorr",
            "9-obs no-peak (6d) | Song+18 GP 10x10 L=0.2 | L_c=0.15"):
    for c in COMPS:
        assert gp_store[cfg]["SSM  (d=15%)"][c][1] > 0.09
    for c in ("GS98", "BLP25", "MB22p"):
        assert gp_store[cfg]["NSSM (d=15%, TMc=0)"][c][1] > 0.35
    assert 0.05 < gp_store[cfg]["NSSM (d=15%, TMc=0)"]["AG26"][1] < 0.07

# ==============================================================================
# SECTION 8: EXACT 2-PARAMETER OPACITY-FREE CNO METER (I_CNOab)
# ==============================================================================
print("\n" + "=" * 94)
print("SECTION 8: EXACT 2-PARAMETER OPACITY-FREE CNO METALLICITY METER (CONSISTENT 15% DIFF)")
print("=" * 94)

ncn_gs98 = get_ncn(COMP_DEX["GS98"])
ncn_ag26, s_ncn_ag26 = get_ncn(COMP_DEX["AG26"]), get_ncn_err(COMP_DEX["AG26"], COMP_SIG_DEX["AG26"])
ncn_mb22, s_ncn_mb22 = get_ncn(COMP_DEX["MB22p"]), get_ncn_err(COMP_DEX["MB22p"], COMP_SIG_DEX["MB22p"])
q5_gs98 = to_5obs(B23_CONSISTENT["GS98"])
s_cn_meter = float((v_CNORB @ A5_EL)[:2].sum())  # +0.9966

cno_cases = [
    ("SSM  + SFIII   + GG24  ", OBS_GG24_BA04, SIG_GG24_BA04, np.zeros(5), 0.0,            0.0833,          0.15),
    ("NSSM + SFIII   + GG24  ", OBS_GG24_BA04, SIG_GG24_BA04, TM_FIDUCIAL, 0.0,            0.0833,          0.15),
    ("SSM  + SFIII   + Bx-fin", OBS_BX_BA04,   SIG_BX_BA04,   np.zeros(5), 0.0,            0.0833,          0.15),
    ("NSSM + SFIII   + Bx-fin", OBS_BX_BA04,   SIG_BX_BA04,   TM_FIDUCIAL, 0.0,            0.0833,          0.15),
    ("SSM  + Chen24  + GG24  ", OBS_GG24_BA04, SIG_GG24_BA04, np.zeros(5), DLN_S114_CHEN24, SIG_S114_CHEN24, 0.15),
    ("NSSM + Chen24  + GG24  ", OBS_GG24_BA04, SIG_GG24_BA04, TM_FIDUCIAL, DLN_S114_CHEN24, SIG_S114_CHEN24, 0.15),
    ("NSSM + Chen24  + Bx-fin", OBS_BX_BA04,   SIG_BX_BA04,   TM_FIDUCIAL, DLN_S114_CHEN24, SIG_S114_CHEN24, 0.15),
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
print("\n" + "=" * 94)
print("SECTION 9: CONTINUOUS (Z/X) PARETO FRONTIER (CONSISTENT 15% DIFF vs FIXED 0% DIFF)")
print("=" * 94)

for derr in (0.15, 0.0):
    C_fixed5 = build_cov5(SIG_GG24_BA04, comp_name=None, diff_err=derr)
    C_fixed6 = build_cov(A6_N48, A6_E48, A6_L48, S6_48, comp_name=None, diff_err=derr)
    best_ab5, best_loc5, best_3nn5, best_3nn6 = (1e9, 0.0), (1e9, 0.0), (1e9, 0.0), (1e9, 0.0)
    for t in np.linspace(-0.2, 1.2, 15):
        dex_t = (1.0 - t) * COMP_DEX["AG26"] + t * COMP_DEX["MB22p"]
        zx_t = 0.0191 * math.exp(t * math.log(0.0225 / 0.0191))
        dln_el = (dex_t - COMP_DEX["AAG21"]) * math.log(10.0)
        q5_t = to_5obs(B23_CONSISTENT["AAG21"] * np.exp(ALPHA_EL @ dln_el))
        y5_t = np.log(OBS_GG24_BA04) - np.log(q5_t) - TM_FIDUCIAL
        dc48_t = BASE_DC5["AAG21"][3] - float(A_C5_EL[3] @ dln_el)
        y6_t = np.concatenate([y5_t, [dc48_t]])
        c_z = ((zx_t - ZX_SEIS) / SIG_ZX_SEIS)**2

        c_ab5  = gls_fit(y5_t, J_KAP5,  C_fixed5)[0] + c_z
        c_loc5 = gls_fit(y5_t, J_KALOC, C_fixed5)[0] + c_z
        c_3nn5 = gls_fit_ineq(y5_t, J_3OPAC, C_fixed5, A_NONNEG_3)[0] + c_z
        c_3nn6 = gls_fit_ineq(y6_t, J6_348,  C_fixed6, A_NONNEG_3)[0] + c_z
        if c_ab5  < best_ab5[0]:  best_ab5  = (c_ab5,  zx_t)
        if c_loc5 < best_loc5[0]: best_loc5 = (c_loc5, zx_t)
        if c_3nn5 < best_3nn5[0]: best_3nn5 = (c_3nn5, zx_t)
        if c_3nn6 < best_3nn6[0]: best_3nn6 = (c_3nn6, zx_t)
    print(f"  Pareto minima (diff={derr*100:4.1f}%, fixed-comp C):")
    print(f"    5-obs + Z/X: 2p-lin={best_ab5[0]:5.2f} (4d, p={stats.chi2.sf(best_ab5[0],4):.3f}) at Z/X={best_ab5[1]:.4f} | "
          f"2p-loc={best_loc5[0]:5.2f} (p={stats.chi2.sf(best_loc5[0],4):.3f}) | "
          f"3p-NN={best_3nn5[0]:5.2f} (3d, p={stats.chi2.sf(best_3nn5[0],3):.3f})")
    print(f"    6-obs [c48]+Z/X: 3p-NN={best_3nn6[0]:5.2f} (4d, p={stats.chi2.sf(best_3nn6[0],4):.3f}) at Z/X={best_3nn6[1]:.4f}")
    if derr == 0.15:
        assert abs(best_ab5[0] - 7.22) < 0.05 and abs(best_3nn5[0] - 5.74) < 0.05 and abs(best_3nn6[0] - 6.64) < 0.05
    else:
        assert abs(best_ab5[0] - 11.44) < 0.05 and abs(best_3nn5[0] - 7.20) < 0.05 and abs(best_3nn6[0] - 10.08) < 0.05

# ==============================================================================
# SECTION 10: QUANTITATIVE COORDINATES OF MINIMAL VIABLE MULTI-INGREDIENT PATHWAYS
# ==============================================================================
print("\n" + "=" * 94)
print("SECTION 10: MINIMAL VIABLE MULTI-INGREDIENT PATHWAYS (PATHWAY I & PATHWAY II, d=15%)")
print("=" * 94)

J_3CS = np.column_stack([A5_ENV[:, 3], COL_KLOC, np.array([0.0, 0.0, 1.0, 0.0, 0.0])])
for s_lbl, s114_sh, s114_e in [
    ("SFIII  (S114=1.68+/-0.14)", 0.0,             0.0833),
    ("Chen24 (S114=1.92+/-0.08)", DLN_S114_CHEN24, SIG_S114_CHEN24),
]:
    print(f"\n  10A. Pathway I — AG26 + Li/Be TM + (ka, k_loc, Delta_cs) with {s_lbl} (consistent d=15%):")
    for o_lbl, obs_v, sig_v in [
        ("GG24 + BA04 (Y=0.2485)", OBS_GG24_BA04,  SIG_GG24_BA04),
        ("GG24 + AG26 (Y=0.2506)", OBS_GG24_AG26Y, SIG_GG24_AG26Y),
        ("GG24 + B26  (Y=0.2575)", OBS_GG24_B26Y,  SIG_GG24_B26Y),
    ]:
        C = build_cov5(sig_v, comp_name="AG26", diff_err=0.15, s114_err=s114_e)
        y = np.log(obs_v) - np.log(q_ag26_5) - TM_FIDUCIAL - A5_NUC[:, 6] * s114_sh
        c2_0, _, _, _   = gls_fit(y, J_KALOC, C)
        y_k5 = y - np.array([0.0, 0.0, math.log(1.05), 0.0, 0.0])
        c2_k5, _, _, _  = gls_fit(y_k5, J_KALOC, C)
        c2_3, p3, s3, _ = gls_fit(y, J_3CS, C)
        print(f"    {o_lbl:22s}: Dcs=0: c2(3d)={c2_0:4.2f} (p={stats.chi2.sf(c2_0,3):.3f}) | "
              f"Dcs=+5%: c2(3d)={c2_k5:4.2f} (p={stats.chi2.sf(c2_k5,3):.3f}) | "
              f"Dcs free: c2(2d)={c2_3:4.2f} (p={stats.chi2.sf(c2_3,2):.3f}) "
              f"ka={p3[0]*100:+4.1f}%, kloc={p3[1]*100:+4.1f}%, Dcs={p3[2]*100:+4.1f}%")
        if "Chen24" in s_lbl and "B26" in o_lbl:
            assert c2_k5 < 2.5

# 10B: AG26 + Hoppe+25 3D NLTE CH Carbon A(C) = 8.52 (consistent d=15%):
dex_h25 = COMP_DEX["AG26"].copy(); dex_h25[0] = 8.52
zx_h25 = 0.0191 + (10.0**(8.52 - 12.0) - 10.0**(8.47 - 12.0)) * 12.011 / 1.008
q5_h25 = to_5obs(B23_CONSISTENT["AAG21"] * np.exp(ALPHA_EL @ ((dex_h25 - COMP_DEX["AAG21"]) * math.log(10.0))))
print(f"\n  10B. AG26 + Hoppe+25 3D NLTE CH A(C)=8.52 (Z/X={zx_h25:.4f} inside Gamma1, N_CN={get_ncn(dex_h25):.3f}e-4, d=15%):")
assert zx_h25 < 0.0199
for sigC_lbl, sigC in [("sig(C)=0.07 dex (Hoppe+25)", 0.07), ("sig(C)=0.04 dex (tight AG26)", 0.04)]:
    sig_h = COMP_SIG_DEX["AG26"].copy(); sig_h[0] = sigC
    for y_lbl, obs_v, sig_v in [("AG26 Y_s=0.2506", OBS_GG24_AG26Y, SIG_GG24_AG26Y),
                                ("B26  Y_s=0.2575", OBS_GG24_B26Y,  SIG_GG24_B26Y)]:
        C_sf = build_cov5(sig_v, diff_err=0.15, s114_err=0.0833, custom_comp_sig_dex=sig_h)
        C_ch = build_cov5(sig_v, diff_err=0.15, s114_err=SIG_S114_CHEN24, custom_comp_sig_dex=sig_h)
        y_sf_k5 = np.log(obs_v) - np.log(q5_h25) - TM_FIDUCIAL - np.array([0.0, 0.0, math.log(1.05), 0.0, 0.0])
        y_ch_k5 = y_sf_k5 - A5_NUC[:, 6] * DLN_S114_CHEN24
        c_sf, _, _, _    = gls_fit(y_sf_k5, J_KALOC, C_sf)
        c_ch, p_ch, _, _ = gls_fit(y_ch_k5, J_KALOC, C_ch)
        print(f"    {sigC_lbl:28s} | {y_lbl} | Dcs=+5%: SFIII c2(3d)={c_sf:4.2f} (p={stats.chi2.sf(c_sf,3):.3f}) | "
              f"Chen24 c2(3d)={c_ch:4.2f} (p={stats.chi2.sf(c_ch,3):.3f}, ka={p_ch[0]*100:+.1f}%, kloc={p_ch[1]*100:+.1f}%)")
        if "B26" in y_lbl:
            assert c_sf < 2.2 and c_ch < 0.6

# Sound-speed audit of Pathway I (Hoppe+25 C + Chen24 S114 + Dcs=+5% + B26 Y_s, consistent d=15%):
dln_h25 = (dex_h25 - COMP_DEX["AAG21"]) * math.log(10.0)
dc5_h25 = BASE_DC5["AAG21"] - (A_C5_EL @ dln_h25) - (A_C5_NUC[:, 6] * DLN_S114_CHEN24)
sig_h07 = COMP_SIG_DEX["AG26"].copy(); sig_h07[0] = 0.07
y5_p1 = np.log(OBS_GG24_B26Y) - np.log(q5_h25) - TM_FIDUCIAL - np.array([0.0, 0.0, math.log(1.05), 0.0, 0.0]) - A5_NUC[:, 6] * DLN_S114_CHEN24
_, p_p1_2, _, _ = gls_fit(y5_p1, J_KALOC, build_cov5(SIG_GG24_B26Y, diff_err=0.15, s114_err=SIG_S114_CHEN24, custom_comp_sig_dex=sig_h07))
res5_p1 = dc5_h25 - J_C5 @ np.array([p_p1_2[0], 0.0, p_p1_2[1]])
rms5_p1 = math.sqrt(float(np.mean(res5_p1**2)))
C9_p1 = build_cov(A9_N, A9_E, A9_L, np.concatenate([SIG_GG24_B26Y, np.zeros(4)]), diff_err=0.15, s114_err=SIG_S114_CHEN24, custom_comp_sig_dex=sig_h07)
C9_p1[5:, 5:] += np.diag(SIG_INV5[idx4]**2) + C_GP_RES5[np.ix_(idx4, idx4)]
c9_p1_3, p9_p1_3, _, _ = gls_fit(np.concatenate([y5_p1, dc5_h25[idx4]]), J9_3, C9_p1)
C10_p1 = build_cov(A10_N, A10_E, A10_L, np.concatenate([SIG_GG24_B26Y, np.zeros(5)]), diff_err=0.15, s114_err=SIG_S114_CHEN24, custom_comp_sig_dex=sig_h07)
C10_p1[5:, 5:] += np.diag(SIG_INV5**2) + C_GP_RES5
c10_p1_3, _, _, _ = gls_fit(np.concatenate([y5_p1, dc5_h25]), J10_3, C10_p1)
print(f"    Pathway I sound-speed check (TMc=0): 5-obs (ka,kloc) RMS5={rms5_p1*100:.2f}% | "
      f"9-obs no-peak+GP 3p={c9_p1_3:.2f} (6d, p={stats.chi2.sf(c9_p1_3,6):.3f}, kb={p9_p1_3[1]*100:+.1f}%) | "
      f"10-obs all-5+GP 3p={c10_p1_3:.2f} (7d, p={stats.chi2.sf(c10_p1_3,7):.3f})")
assert abs(rms5_p1 * 100 - 0.25) < 0.02 and stats.chi2.sf(c9_p1_3, 6) > 0.20 and stats.chi2.sf(c10_p1_3, 7) > 0.08

# 10C: Pathway II — BLP25 (Z/X=0.0216+/-0.0017) + Li/Be TM + small opacity adjustment (consistent d=15%):
c6_blp_d15, p6_blp_p, p6_blp_u = single_r_store[0.48]["NSSM (d=15%, TMc=0)"]["BLP25"]
zx_blp, szx_blp = COMP_ZX["BLP25"]
c_zx_blp = ((zx_blp - ZX_SEIS) / math.hypot(SIG_ZX_SEIS, szx_blp))**2
c9_blp_gp, p9_blp_gp, _ = gp_store["9-obs no-peak (6d) | Song+18 GP 5x5  L=0.2 | uncorr"]["NSSM (d=15%, TMc=0)"]["BLP25"]
c10_blp_gp10, p10_blp_gp10, _ = gp_store["10-obs all-5  (7d) | Song+18 GP 10x10 L=0.2 | uncorr"]["NSSM (d=15%, TMc=0)"]["BLP25"]
print(f"\n  10C. Pathway II — BLP25 (Z/X=0.0216+/-0.0017) + Li/Be TM (consistent d=15%, TMc=0):")
print(f"    6-obs [5 global + c(0.48)]: c2_6(3d)={c6_blp_d15:.2f} (p={p6_blp_p:.3f}), "
      f"+Gamma1(4d)={c6_blp_d15+c_zx_blp:.2f} (p={stats.chi2.sf(c6_blp_d15+c_zx_blp,4):.3f})")
print(f"    9-obs no-peak + Song+18 GP (5x5):  c2_9(6d)={c9_blp_gp:.2f} (p={p9_blp_gp:.3f}), "
      f"+Gamma1(7d)={c9_blp_gp+c_zx_blp:.2f} (p={stats.chi2.sf(c9_blp_gp+c_zx_blp,7):.3f})")
print(f"    10-obs all-5  + Song+18 GP (10x10): c2_10(7d)={c10_blp_gp10:.2f} (p={p10_blp_gp10:.3f}), "
      f"+Gamma1(8d)={c10_blp_gp10+c_zx_blp:.2f} (p={stats.chi2.sf(c10_blp_gp10+c_zx_blp,8):.3f})")
assert stats.chi2.sf(c6_blp_d15 + c_zx_blp, 4) > 0.35 and stats.chi2.sf(c9_blp_gp + c_zx_blp, 7) > 0.30 and stats.chi2.sf(c10_blp_gp10 + c_zx_blp, 8) > 0.14

print("\n" + "=" * 94)
print("ALL VERIFICATION ASSERTIONS PASSED (exit 0)")
print("=" * 94)
sys.exit(0)
