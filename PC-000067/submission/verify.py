#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-67 (PC-000067):
"The solar abundance discrepancy between spectroscopy and helioseismology"

Requirements: Python 3 + stdlib + numpy + scipy ONLY. Zero network, zero external files.
Reproduces every numerical result, table, algebraic identity, nonlinear stellar-evolution
audit, and statistical bound reported in SOLUTION.md, and asserts all headline claims.
"""

import math
import sys
import numpy as np
from scipy import optimize, stats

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
#   delta_kappa(T) = kappa_a + kappa_b * log10(T_c / T) / Delta, Delta = 0.9,
#   so delta_kappa(T_c) = kappa_a and delta_kappa(T_cz) = kappa_a + kappa_b.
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
#   AG26:            Amarsi & Grevesse (Aug 2026, arXiv:2608.23155) Table 2 / tab:massfractions
#   AG26+H25:        AG26 with Hoppe et al. (2025, arXiv:2511.14289) 3D NLTE CH A(C)=8.52+/-0.07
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
    # (Z/X, sigma_{Z/X}) from respective publications (GS98/AGSS09met V17; AAG21; MB22p; BLP25/L25; AG26)
    "GS98":      (0.02292, 0.0014),
    "AGSS09met": (0.01780, 0.0009),
    "AAG21":     (0.01870, 0.0009),
    "AG26":      (0.01910, 0.0009),
    "BLP25":     (0.02160, 0.0017),
    "MB22p":     (0.02250, 0.0014),
}

# Nuclear S-factor shifts from B16 (Vinyoles et al. 2017) to Solar Fusion III (Acharya et al. 2025, arXiv:2405.06470):
# B16:   S11=4.03e-25, S33=5.21, S34=0.560, Se7=1.0, S17=21.3, Shep=8.6, S114=1.59, S116=10.6
# SFIII: S11=4.09e-25, S33=5.21, S34=0.561, Se7=1.0, S17=20.5, Shep=8.6, S114=1.68, S116=10.92
DLN_NUC_SFIII = np.log([
    4.09 / 4.03, 5.21 / 5.21, 0.561 / 0.560, 1.0,
    20.5 / 21.3, 8.6 / 8.6, 1.68 / 1.59, 10.92 / 10.6,
])
SIG_NUC_SFIII = np.array([0.015, 0.066, 0.0507, 0.020, 0.0341, 0.302, 0.0833, 0.0403])
DLN_LUMI_B23 = math.log(3.828 / 3.8418)  # IAU nominal L_sun vs B16 L_sun

# Post-SFIII S114 measurement: Chen et al. (2024/2025, arXiv:2410.16086): S114 = 1.92 +/- 0.08 keV b
DLN_S114_CHEN24 = math.log(1.92 / 1.68)
SIG_S114_CHEN24 = 0.08 / 1.92

# Published B23-SFIII neutrino fluxes:
# Source: Acharya et al. (2025, Solar Fusion III, arXiv:2405.06470) Table 1
#         (4-sig-fig B23-GS98 from Gonzalez-Garcia et al. 2024, arXiv:2311.16226, Table 1)
# Published GARSTEC (Y_s, R_cz) with OPCD 3.3 and IAU L_sun:
# Source: Magg et al. (2022, arXiv:2203.02255) Table 6 (computed with B16 nuclear rates).
# Consistent SFIII propagation on (Y_s, R_cz): dln(Y_s) = +0.201%, dln(R_cz) = -0.088%
# (validated below against Sandron et al. 2026, arXiv:2605.20366, Table 1 CLES SFII->SFIII shifts).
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

# Anchor each spectroscopic mixture to its nearest published GARSTEC B23-SFIII baseline:
def get_b23_10obs(comp_name, consistent_sf3_yr=True):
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
# (pp excluded to eliminate luminosity-constraint double counting with 7Be and CNO).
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

# Full nonlinear CLES evolutionary models from Buldgen et al. (2024, arXiv:2404.10478, Tables 1 & 2, MB22):
# Columns: [7Be (1e9), 8B (1e6), CNO (1e8), Y_s, R_cz]
CLES_B24 = {
    "OPAL_SSM":       np.array([4.95, 5.53, 6.21, 0.2460, 0.7173]),
    "OPLIB_SSM":      np.array([4.61, 4.58, 5.45, 0.2404, 0.7142]),
    "OPAL_DR":        np.array([4.77, 5.12, 5.58, 0.2545, 0.7210]),
    "OPLIB_DR":       np.array([4.44, 4.24, 4.92, 0.2484, 0.7185]),
    "OPAL_DR_OPAC":   np.array([4.77, 5.13, 5.57, 0.2546, 0.7136]),  # +11% localized BCZ Gaussian bump
    "OPLIB_DR_OPAC":  np.array([4.45, 4.25, 4.92, 0.2485, 0.7132]),  # +8% localized BCZ Gaussian bump
}

# Localized BCZ opacity response column (per +100% bump at BCZ, log T = 6.33):
# Directly calibrated from Buldgen et al. (2024, arXiv:2404.10478, Tables 1 & 2):
_kloc_opal  = np.log(CLES_B24["OPAL_DR_OPAC"] / CLES_B24["OPAL_DR"]) / 0.11
_kloc_oplib = np.log(CLES_B24["OPLIB_DR_OPAC"] / CLES_B24["OPLIB_DR"]) / 0.08
COL_KLOC = 0.5 * (_kloc_opal + _kloc_oplib)  # approx [+0.014, +0.024, -0.008, +0.0045, -0.0935]

# Villante (2010, ApJ 724, 98, arXiv:1006.3875, Table 1) two-zone opacity & sound-speed kernels:
# Split at r_c = 0.3 R_sun; Delta Y_b normalized by AGS05 Y_b = 0.232:
COL_KIN  = np.array([0.85, 1.93, 0.57 * 1.14 + 0.43 * 1.65, 0.073 / 0.232, +0.12])
COL_KOUT = np.array([0.41, 0.75, 0.57 * 0.28 + 0.43 * 0.50, 0.069 / 0.232, -0.14])
# 4-point radiative sound-speed proxy u(r) = P/rho = c^2 / Gamma_1 at r/R_sun = [0.1, 0.2, 0.4, 0.65]:
V10_R_PTS = np.array([0.10, 0.20, 0.40, 0.65])
V10_DU0   = np.array([-0.017, -0.0025, +0.0037, +0.011])  # uniform kappa_a
V10_DU1   = np.array([-0.022, -0.0140, +0.0310, +0.110])  # linear tilt r/R_b (~ kappa_b)

# All 6 published Li/Be-calibrated turbulent-mixing (TM) shift vectors Delta ln Q = ln(Q_NSSM / Q_SSM):
#   B24_OPAL_DR, B24_OPLIB_DR: Buldgen et al. (2024, arXiv:2404.10478, Tables 1 & 2)
#   B23_OP_DTR,  B23_OP_DT5:   Buldgen et al. (2023, arXiv:2212.06473, Table 1)
#   LSM_diff072, LSM_diff060:  Villante & Serenelli (2021) uniform settling reduction
#                              (diffu=0.60 matches AG26 / Buldgen+26 15%->9% settling)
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
#   GG24:    Gonzalez-Garcia et al. (2024, JHEP 02, 064, arXiv:2311.16226, Eq. 3.1 wLC CNO-Rfixed)
#   Bx-fin:  Basilico et al. (2023, PRD 108, 102005, arXiv:2307.14636) CNO = 6.7^{+1.2}_{-0.8}
#            + Orebi Gann et al. (2021) 7Be = 4.80+/-0.23, 8B = 5.16+/-0.11 (as used in Buldgen+24)
#   BA04:    Basu & Antia (1997/2004, arXiv:astro-ph/0403485): Y_s = 0.2485+/-0.0035, R_cz = 0.7130+/-0.0010
#   AG26-Y:  Amarsi & Grevesse (2026, arXiv:2608.23155) 7-study mean Y_s = 0.2506+/-0.0042
#   B26-Y:   Buldgen et al. (2026, arXiv:2603.01895) FreeEOS/SAHA-S Y_s = 0.2575+/-0.0025
#   Gamma1:  Buldgen et al. (2024, arXiv:2308.13368; AG26 summary): (Z/X)_seis = 0.0187 +/- 0.0012
OBS_GG24_BA04  = np.array([4.93, 5.20, 6.065, 0.2485, 0.7130])
SIG_GG24_BA04  = np.array([0.09, 0.10, 0.75,  0.0035, 0.0010]) / OBS_GG24_BA04

OBS_GG24_AG26Y = np.array([4.93, 5.20, 6.065, 0.2506, 0.7130])
SIG_GG24_AG26Y = np.array([0.09, 0.10, 0.75,  0.0042, 0.0010]) / OBS_GG24_AG26Y

OBS_GG24_B26Y  = np.array([4.93, 5.20, 6.065, 0.2575, 0.7130])
SIG_GG24_B26Y  = np.array([0.09, 0.10, 0.75,  0.0025, 0.0010]) / OBS_GG24_B26Y

OBS_BX_BA04    = np.array([4.80, 5.16, 6.70,  0.2485, 0.7130])
SIG_BX_BA04    = np.array([0.23, 0.11, 1.00,  0.0035, 0.0010]) / OBS_BX_BA04

ZX_SEIS, SIG_ZX_SEIS = 0.0187, 0.0012

# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================

def build_cov5(sig_obs, comp_name=None, diff_err=0.0, s11_err=0.015,
               s114_err=0.0833, rho_BeB=0.0, custom_comp_sig_dex=None):
    snuc = SIG_NUC_SFIII.copy()
    snuc[0] = s11_err
    snuc[6] = s114_err
    senv = np.array([0.0044, diff_err, 0.004, 0.0, 0.0])  # age=0.44%, lumi=0.4% (Vinyoles 2017)
    C_exp = np.diag(sig_obs**2)
    C_exp[0, 1] = C_exp[1, 0] = rho_BeB * sig_obs[0] * sig_obs[1]
    C = C_exp + A5_NUC @ np.diag(snuc**2) @ A5_NUC.T + A5_ENV @ np.diag(senv**2) @ A5_ENV.T
    if custom_comp_sig_dex is not None:
        sel = custom_comp_sig_dex * math.log(10.0)
        C = C + A5_EL @ np.diag(sel**2) @ A5_EL.T
    elif comp_name is not None:
        sel = COMP_SIG_DEX[comp_name] * math.log(10.0)
        C = C + A5_EL @ np.diag(sel**2) @ A5_EL.T
    return C

def gls_fit(y, J, C, nonneg=False):
    Cinv = np.linalg.inv(C)
    if not nonneg:
        cov_p = np.linalg.inv(J.T @ Cinv @ J)
        ph = cov_p @ (J.T @ Cinv @ y)
        r = y - J @ ph
        chi2 = float(r @ Cinv @ r)
        return chi2, ph, np.sqrt(np.diag(cov_p)), cov_p
    else:
        def obj(p):
            r = y - J @ p
            return float(r @ Cinv @ r)
        res = optimize.minimize(obj, np.zeros(J.shape[1]), method="SLSQP",
                                bounds=[(0.0, None)] * J.shape[1],
                                options={"ftol": 1e-14, "maxiter": 500})
        assert res.success, f"SLSQP failed: {res.message}"
        return float(res.fun), res.x, None, None

def get_ncn(dex):
    return (10.0**(dex[0] - 12.0) + 10.0**(dex[1] - 12.0)) * 1e4

def get_ncn_err(dex, sig_dex):
    nc = 10.0**(dex[0] - 12.0) * 1e4
    nn = 10.0**(dex[1] - 12.0) * 1e4
    return math.hypot(nc * sig_dex[0] * math.log(10.0), nn * sig_dex[1] * math.log(10.0))

# ==============================================================================
# SECTION 1: LSM VALIDATION & FIRST B23-SFIII PREDICTIONS FOR AG26 & BLP25
# ==============================================================================
print("=" * 84)
print("SECTION 1: LSM VALIDATION, SFIII CONSISTENCY & FIRST B23-SFIII AG26/BLP25 PREDICTIONS")
print("=" * 84)

# 1A: B16-GS98 -> B16-AGSS09met (Delta Z/Z = -22%)
pred_b16_a09 = B16_GS98 * np.exp(ALPHA_EL @ ((COMP_DEX["AGSS09met"] - COMP_DEX["GS98"]) * math.log(10.0)))
rel_b16 = (pred_b16_a09 - B16_AGSS09met) / B16_AGSS09met * 100.0
max_b16_err = float(np.max(np.abs(rel_b16)))
print(f"1A. B16-GS98 -> B16-AGSS09met max abs error across 10 observables: {max_b16_err:.2f}%")
for n, lsm_v, pub_v, e in zip(OBS10_NAMES, pred_b16_a09, B16_AGSS09met, rel_b16):
    print(f"    {n:4s}: LSM={lsm_v:7.4f}  GARSTEC={pub_v:7.4f}  diff={e:+5.2f}%")
assert max_b16_err < 0.60, f"B16 validation error too large: {max_b16_err}%"

# 1B: B23-GS98 -> B23-AAG21 & B23-MB22p (within published SFIII models)
print("\n1B. B23-GS98 -> B23-AAG21 & B23-MB22p (5 primary observables [7Be, 8B, CNO, Y_s, R_cz]):")
for cname in ("AAG21", "MB22p"):
    pred10 = B23_CONSISTENT["GS98"] * np.exp(ALPHA_EL @ ((COMP_DEX[cname] - COMP_DEX["GS98"]) * math.log(10.0)))
    err5 = (to_5obs(pred10) - to_5obs(B23_CONSISTENT[cname])) / to_5obs(B23_CONSISTENT[cname]) * 100.0
    max_e5 = float(np.max(np.abs(err5)))
    print(f"    GS98 -> {cname:5s}: max abs error = {max_e5:.2f}%  "
          + ", ".join(f"{n}:{e:+.2f}%" for n, e in zip(OBS5_NAMES, err5)))
    assert max_e5 < 0.65, f"B23 cross-composition error too large for {cname}: {max_e5}%"

# 1C: SFIII nuclear shift validation against Sandron et al. (2026, arXiv:2605.20366, Table 1)
# CLES SFII -> SFIII: AAG21 (Y_s: 0.2372->0.2379, R_cz: 0.7229->0.7219), MB22 (0.2459->0.2466, 0.7173->0.7163)
dln_sf2_sf3 = ALPHA_NUC @ np.log([4.09 / 4.01, 1.0, 0.561 / 0.560, 1.0, 20.5 / 20.8, 1.0, 1.68 / 1.66, 10.92 / 10.6])
cles_sf3_y = 0.5 * (math.log(0.2379 / 0.2372) + math.log(0.2466 / 0.2459))
cles_sf3_r = 0.5 * (math.log(0.7219 / 0.7229) + math.log(0.7163 / 0.7173))
print(f"\n1C. SFII->SFIII nuclear shift on (Y_s, R_cz): LSM=({dln_sf2_sf3[8]*100:+.3f}%, {dln_sf2_sf3[9]*100:+.3f}%) "
      f"vs CLES Sandron+26=({cles_sf3_y*100:+.3f}%, {cles_sf3_r*100:+.3f}%)")
print(f"    B16->SFIII nuclear shift applied to Magg22 (Y_s, R_cz): ({DLN_SFIII_SHIFT[8]*100:+.3f}%, {DLN_SFIII_SHIFT[9]*100:+.3f}%)")
assert abs(dln_sf2_sf3[8] - cles_sf3_y) < 0.001 and abs(dln_sf2_sf3[9] - cles_sf3_r) < 0.001

# 1D: First B23-SFIII SSM predictions for AG26 & BLP25 + anchor-invariance check
ag26_from_aag21 = get_b23_10obs("AG26", consistent_sf3_yr=True)
ag26_from_gs98  = B23_CONSISTENT["GS98"] * np.exp(ALPHA_EL @ ((COMP_DEX["AG26"] - COMP_DEX["GS98"]) * math.log(10.0)))
ag26_anchor_diff = float(np.max(np.abs((to_5obs(ag26_from_aag21) - to_5obs(ag26_from_gs98)) / to_5obs(ag26_from_aag21))) * 100.0)

blp25_from_gs98  = get_b23_10obs("BLP25", consistent_sf3_yr=True)
blp25_from_mb22p = B23_CONSISTENT["MB22p"] * np.exp(ALPHA_EL @ ((COMP_DEX["BLP25"] - COMP_DEX["MB22p"]) * math.log(10.0)))
blp25_anchor_diff = float(np.max(np.abs((to_5obs(blp25_from_gs98) - to_5obs(blp25_from_mb22p)) / to_5obs(blp25_from_gs98))) * 100.0)

print("\n1D. First B23-SFIII SSM Predictions (consistent SFIII Y_s, R_cz):")
for label, vec in [("AG26  (anchored to B23-AAG21)", ag26_from_aag21),
                   ("BLP25 (anchored to B23-GS98) ", blp25_from_gs98)]:
    cno_tot = vec[5] + vec[6] + 0.01 * vec[7]
    print(f"    {label}: pp={vec[0]:.3f}, pep={vec[1]:.3f}, 7Be={vec[3]:.3f}, 8B={vec[4]:.3f}, "
          f"13N={vec[5]:.3f}, 15O={vec[6]:.3f}, 17F={vec[7]:.3f} (CNO={cno_tot:.3f}), Y_s={vec[8]:.4f}, R_cz={vec[9]:.4f}")
print(f"    Anchor invariance on 5 primary obs: AG26 (AAG21 vs GS98) = {ag26_anchor_diff:.2f}% | "
      f"BLP25 (GS98 vs MB22p) = {blp25_anchor_diff:.2f}%")
assert ag26_anchor_diff < 0.35 and blp25_anchor_diff < 0.55

# 1E: SFIII Table 1 B23-GS98 fractional uncertainty reproduction check
sf3_pub_err = np.array([0.6, 1.1, 31.0, 7.4, 13.0, 16.0, 18.0, 20.0])
senv_b16_tot = np.array([0.0044, 0.15, 0.004, 0.02, 0.067])
sel_gs98 = COMP_SIG_DEX["GS98"] * math.log(10.0)
C10_gs98 = (ALPHA_NUC @ np.diag(SIG_NUC_SFIII**2) @ ALPHA_NUC.T
            + ALPHA_ENV @ np.diag(senv_b16_tot**2) @ ALPHA_ENV.T
            + ALPHA_EL @ np.diag(sel_gs98**2) @ ALPHA_EL.T)
sf3_lsm_err = np.sqrt(np.diag(C10_gs98))[:8] * 100.0
max_sf3_err_diff = float(np.max(np.abs(sf3_lsm_err - sf3_pub_err)))
print("\n1E. SFIII Table 1 B23-GS98 total flux error reproduction (LSM vs published):")
print("    " + ", ".join(f"{OBS10_NAMES[i]}:{sf3_lsm_err[i]:.1f}%({sf3_pub_err[i]:.1f}%)" for i in range(8)))
assert max_sf3_err_diff < 1.2

# ==============================================================================
# SECTION 2: EXACT 3D OPACITY-INVARIANT NULLSPACE & GLS PROJECTION THEOREM
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 2: EXACT 3D OPACITY-INVARIANT LEFT NULLSPACE & HELIUM-8B INVARIANT")
print("=" * 84)

# Solve M_RB * [c_B, c_R]^T = -J_kap5[row]^T for rows Y_s(3), 7Be(0), CNO(2):
M_RB = np.array([J_KAP5[1], J_KAP5[4]]).T  # 2x2: cols = (8B, R_cz), rows = (ka, kb)
c_YRB   = -np.linalg.solve(M_RB, J_KAP5[3])
c_BeRB  = -np.linalg.solve(M_RB, J_KAP5[0])
c_CNORB = -np.linalg.solve(M_RB, J_KAP5[2])

v_YRB   = np.array([0.0, c_YRB[0],   0.0, 1.0, c_YRB[1]])
v_BeRB  = np.array([1.0, c_BeRB[0],  0.0, 0.0, c_BeRB[1]])
v_CNORB = np.array([0.0, c_CNORB[0], 1.0, 0.0, c_CNORB[1]])
N_NULL  = np.vstack([v_YRB, v_BeRB, v_CNORB])  # 3x5 exact left nullspace basis

null_res = float(np.max(np.abs(N_NULL @ J_KAP5)))
assert null_res < 1e-14, f"Nullspace residual failed: {null_res}"
assert np.linalg.matrix_rank(N_NULL) == 3

# Exact (kappa_a, kappa_loc)-invariant Helium-8B relation:
r_YB = J_KAP5[3, 0] / J_KAP5[1, 0]  # 0.608 / 2.863 = 0.212365
v_YB = np.array([0.0, -r_YB, 0.0, 1.0, 0.0])

print(f"Exact left-nullspace residual ||N J_kappa||_inf = {null_res:.2e} (rank = 3)")
for name, vec in [
    ("I_YRB   = ln(Y_s)   + cB*ln(8B) + cR*ln(R_cz)", v_YRB),
    ("I_BeRB  = ln(7Be)   + cB*ln(8B) + cR*ln(R_cz)", v_BeRB),
    ("I_CNOab = ln(CNO)   + cB*ln(8B) + cR*ln(R_cz)", v_CNORB),
    ("I_YB    = ln(Y_s)   - r*ln(8B)               ", v_YB),
]:
    s_ka, s_kb = float(vec @ J_KAP5[:, 0]), float(vec @ J_KAP5[:, 1])
    s_kloc = float(vec @ COL_KLOC)
    s_cn = float((vec @ A5_EL)[:2].sum())
    s_ofe = float((vec @ A5_EL)[2:].sum())
    s_allz = float((vec @ A5_EL).sum())
    s_diff = float(vec @ A5_ENV[:, 1])
    s_tm = float(vec @ TM_FIDUCIAL)
    print(f"  {name}")
    print(f"    coeffs = [{vec[0]:+.4f}, {vec[1]:+.4f}, {vec[2]:+.4f}, {vec[3]:+.4f}, {vec[4]:+.4f}]")
    print(f"    sens: ka={s_ka:+.4f}, kb={s_kb:+.4f}, kloc={s_kloc:+.4f}, diffu={s_diff:+.4f}, "
          f"TM={s_tm*100:+.2f}%, C+N={s_cn:+.4f}, O-Fe={s_ofe:+.4f}, allZ={s_allz:+.4f}")

assert abs(v_YB @ J_KAP5[:, 0]) < 1e-15
assert abs(v_YB @ COL_KLOC) < 1e-3
assert (v_YB @ J_KAP5[:, 1]) > 0.11  # strictly positive tilt sensitivity (+0.1153)
assert abs((v_YB @ A5_EL).sum()) < 0.015  # composition-invariant to < 1.5% per 100% Z shift

# Verify Exact GLS-Nullspace Projection Theorem on AG26 + TM:
q_ag26_5 = to_5obs(ag26_from_aag21)
C_ag26 = build_cov5(SIG_GG24_BA04, comp_name="AG26", diff_err=0.0)
y_ag26_tm = np.log(OBS_GG24_BA04) - np.log(q_ag26_5) - TM_FIDUCIAL
chi2_gls, kh_ag26, sk_ag26, cov_k_ag26 = gls_fit(y_ag26_tm, J_KAP5, C_ag26)
z_null = N_NULL @ y_ag26_tm
C_null = N_NULL @ C_ag26 @ N_NULL.T
chi2_null = float(z_null @ np.linalg.inv(C_null) @ z_null)
proj_diff = abs(chi2_gls - chi2_null)
print(f"\nExact GLS-Nullspace Identity check (AG26+TM): chi2_GLS={chi2_gls:.10f}, "
      f"chi2_null={chi2_null:.10f}, |diff|={proj_diff:.2e}")
assert proj_diff < 1e-12

# ==============================================================================
# SECTION 3: FULL NONLINEAR STELLAR-EVOLUTION AUDIT & LINEARIZATION BOUNDS
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 3: FULL NONLINEAR STELLAR-EVOLUTION AUDIT & LINEARIZATION VALIDITY BOUNDS")
print("=" * 84)

nl_pairs = [
    ("GARSTEC B16: AGSS09met vs GS98 (dZ/Z=-22%)",   to_5obs(B16_AGSS09met),        to_5obs(B16_GS98)),
    ("GARSTEC B23: AAG21 vs GS98 (dZ/Z=-18%)",       to_5obs(B23_CONSISTENT["AAG21"]), to_5obs(B23_CONSISTENT["GS98"])),
    ("GARSTEC B23: MB22p vs GS98 (reweighted Z)",    to_5obs(B23_CONSISTENT["MB22p"]), to_5obs(B23_CONSISTENT["GS98"])),
    ("CLES B24 MB22 SSM: OPLIB vs OPAL (opac tbl)",  CLES_B24["OPLIB_SSM"],         CLES_B24["OPAL_SSM"]),
    ("CLES B24 MB22 D_R: OPLIB vs OPAL (opac tbl)",  CLES_B24["OPLIB_DR"],          CLES_B24["OPAL_DR"]),
    ("CLES B24 OPAL D_R: +11% BCZ bump vs base",     CLES_B24["OPAL_DR_OPAC"],      CLES_B24["OPAL_DR"]),
    ("CLES B24 OPLIB D_R: +8% BCZ bump vs base",     CLES_B24["OPLIB_DR_OPAC"],     CLES_B24["OPLIB_DR"]),
    ("CLES B24 OPAL: D_R (TM) vs SSM (Li/Be mix)",   CLES_B24["OPAL_DR"],           CLES_B24["OPAL_SSM"]),
    ("CLES B24 OPLIB: D_R (TM) vs SSM (Li/Be mix)",  CLES_B24["OPLIB_DR"],          CLES_B24["OPLIB_SSM"]),
]
print(f"{'Full nonlinear comparison':45s} | {'d(8B)':>7s} {'d(Y_s)':>7s} {'d(Rcz)':>7s} | "
      f"{'dI_YB':>7s} {'dI_YRB':>7s} {'dI_BeRB':>8s} {'dI_CNOab':>9s}")
nl_results = {}
for lbl, q2, q1 in nl_pairs:
    dl = np.log(q2 / q1)
    vals = (float(v_YB @ dl), float(v_YRB @ dl), float(v_BeRB @ dl), float(v_CNORB @ dl))
    nl_results[lbl] = vals
    print(f"{lbl:45s} | {dl[1]*100:+6.2f}% {dl[3]*100:+6.2f}% {dl[4]*100:+6.2f}% | "
          f"{vals[0]*100:+6.2f}% {vals[1]*100:+6.2f}% {vals[2]*100:+7.2f}% {vals[3]*100:+8.2f}%")

# Assert nonlinear invariance bounds on full evolutionary codes:
assert abs(nl_results["GARSTEC B16: AGSS09met vs GS98 (dZ/Z=-22%)"][0]) < 0.006   # < 0.6% despite -19.3% on 8B
assert abs(nl_results["GARSTEC B23: AAG21 vs GS98 (dZ/Z=-18%)"][0]) < 0.003       # < 0.3% despite -15.5% on 8B
assert abs(nl_results["CLES B24 OPAL D_R: +11% BCZ bump vs base"][0]) < 0.0005    # < 0.05%
assert abs(nl_results["CLES B24 OPLIB D_R: +8% BCZ bump vs base"][0]) < 0.0005    # < 0.05%
assert abs(nl_results["CLES B24 MB22 SSM: OPLIB vs OPAL (opac tbl)"][3]) < 0.006  # I_CNOab stable to 0.53% across full OPAL->OPLIB
assert nl_results["CLES B24 MB22 SSM: OPLIB vs OPAL (opac tbl)"][0] > 0.015       # OPLIB raises I_YB (+1.70%, positive kappa_b)
assert nl_results["CLES B24 OPAL: D_R (TM) vs SSM (Li/Be mix)"][0] > 0.049        # TM shifts I_YB by +5.03%
assert nl_results["CLES B24 OPAL: D_R (TM) vs SSM (Li/Be mix)"][3] < -0.059       # TM shifts I_CNOab by -6.03%

# HZ (B16-GS98, 2101.03077) vs LZ (Villante 2010, 1006.3875; Villante+14, 1312.3885 Table 4) stability:
r_YB_V10_lz = (0.142 / 0.232) / 2.68  # Villante 2010 Table 1 AGS05 LZ
sumZ_I_YB_hz = float((v_YB @ A5_EL).sum())
sumZ_I_YB_lz = 0.246 - r_YB * 1.061   # Villante et al. 2014 Table 4 AGSS09 LZ (Y_b=0.246, 8B=1.061)
print(f"\nHZ vs LZ Jacobian stability: r_YB(B16-HZ)={r_YB:.4f} vs V10-LZ={r_YB_V10_lz:.4f} | "
      f"sens(all Z) on I_YB: B16-HZ={sumZ_I_YB_hz:+.4f} vs VSDP14-LZ={sumZ_I_YB_lz:+.4f}")

# Second-order nonlinearity indicator (exp(x) - (1+x))/exp(x) at AG26+TM best fits:
J_KALOC = np.column_stack([A5_ENV[:, 3], COL_KLOC])
chi2_loc_ag26, kl_ag26, _, _ = gls_fit(y_ag26_tm, J_KALOC, C_ag26)
dln_ab = J_KAP5 @ kh_ag26
dln_loc = J_KALOC @ kl_ag26
rel2_ab = (np.exp(dln_ab) - (1.0 + dln_ab)) / np.exp(dln_ab) * 100.0
rel2_loc = (np.exp(dln_loc) - (1.0 + dln_loc)) / np.exp(dln_loc) * 100.0
print("Second-order power-law vs additive shift at AG26+TM best fit:")
print("  Linear tilt (ka={:+.1f}%, kb={:+.1f}%): max |rel2| = {:.2f}% (on 8B: {:+.2f}%, Y_s: {:+.2f}%, R_cz: {:+.2f}%)".format(
    kh_ag26[0]*100, kh_ag26[1]*100, np.max(np.abs(rel2_ab)), rel2_ab[1], rel2_ab[3], rel2_ab[4]))
print("  Localized   (ka={:+.1f}%, kl={:+.1f}%): max |rel2| = {:.2f}% (on 8B: {:+.2f}%, Y_s: {:+.2f}%, R_cz: {:+.2f}%)".format(
    kl_ag26[0]*100, kl_ag26[1]*100, np.max(np.abs(rel2_loc)), rel2_loc[1], rel2_loc[3], rel2_loc[4]))
assert np.max(np.abs(rel2_ab)) < 1.0 and np.max(np.abs(rel2_loc)) < 1.7

# ==============================================================================
# SECTION 4: BREAKDOWN OF OPACITY-COMPOSITION DEGENERACY UNDER Li/Be MIXING
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 4: SSM vs NSSM (Li/Be MIXING) — 5-OBS GLOBAL FIT & CHOLESKY DECOMPOSITION")
print("=" * 84)

COMPS = ["GS98", "AGSS09met", "AAG21", "AG26", "BLP25", "MB22p"]

def print_ssm_nssm_table(title, obs, sig_obs, tm_vec, diff_err, consistent_yr=True):
    print(f"\n--- {title} ---")
    print(f"{'Comp':9s} | {'chi2_0(5)':>9s} {'chi2_min(3)':>11s} {'p(3dof)':>8s} {'Z(sig)':>6s} | "
          f"{'ka (%)':>12s} {'kb (%)':>12s} {'k_BCZ (%)':>12s} | {'w2=[YRB,BeRB,CNO]':>20s}")
    out = {}
    for c in COMPS:
        q5 = to_5obs(get_b23_10obs(c, consistent_sf3_yr=consistent_yr))
        C = build_cov5(sig_obs, comp_name=c, diff_err=diff_err)
        y = np.log(obs) - np.log(q5) - tm_vec
        chi2_0 = float(y @ np.linalg.inv(C) @ y)
        chi2_m, kh, sk, cov_k = gls_fit(y, J_KAP5, C)
        kbcz = float(kh[0] + kh[1])
        sbcz = math.sqrt(cov_k[0, 0] + cov_k[1, 1] + 2.0 * cov_k[0, 1])
        p_val = float(stats.chi2.sf(chi2_m, 3))
        z_eq = float(stats.norm.isf(p_val / 2.0))
        # Exact Cholesky orthogonalization of the 3 nullspace invariants [I_YRB, I_BeRB, I_CNOab]:
        zn = N_NULL @ y
        Cn = N_NULL @ C @ N_NULL.T
        L = np.linalg.cholesky(Cn)
        w = np.linalg.solve(L, zn)
        w2 = w**2
        assert abs(np.sum(w2) - chi2_m) < 1e-11
        out[c] = (chi2_0, chi2_m, p_val, z_eq, kh, sk, kbcz, sbcz, w, w2, Cn)
        print(f"{c:9s} | {chi2_0:9.2f} {chi2_m:11.2f} {p_val:8.4f} {z_eq:6.2f} | "
              f"{kh[0]*100:+5.1f}+/-{sk[0]*100:4.1f} {kh[1]*100:+5.1f}+/-{sk[1]*100:4.1f} "
              f"{kbcz*100:+5.1f}+/-{sbcz*100:4.1f} | [{w2[0]:4.2f}, {w2[1]:4.2f}, {w2[2]:4.2f}]")
    return out

res_ssm_gg24  = print_ssm_nssm_table("4A. SSM (no TM, 15% diffu err) [GG24 + BA04]",
                                     OBS_GG24_BA04, SIG_GG24_BA04, np.zeros(5), 0.15)
res_nssm_gg24 = print_ssm_nssm_table("4B. NSSM (CLES Li/Be TM, 0% diffu err) [GG24 + BA04]",
                                     OBS_GG24_BA04, SIG_GG24_BA04, TM_FIDUCIAL, 0.0)
res_nssm_bx   = print_ssm_nssm_table("4C. NSSM (CLES Li/Be TM) [Borexino-final CNO + OG21 + BA04]",
                                     OBS_BX_BA04, SIG_BX_BA04, TM_FIDUCIAL, 0.0)
res_nssm_agY  = print_ssm_nssm_table("4D. NSSM (CLES Li/Be TM) [GG24 + AG26 7-study Y_s=0.2506]",
                                     OBS_GG24_AG26Y, SIG_GG24_AG26Y, TM_FIDUCIAL, 0.0)
res_nssm_b26Y = print_ssm_nssm_table("4E. NSSM (CLES Li/Be TM) [GG24 + Buldgen+26 Y_s=0.2575]",
                                     OBS_GG24_B26Y, SIG_GG24_B26Y, TM_FIDUCIAL, 0.0)

# Unshifted Magg22 (Y_s, R_cz) cross-check for AG26:
res_nssm_raw = print_ssm_nssm_table("4F. Consistency check: unshifted Magg22 (Y_s, R_cz) [GG24 + BA04]",
                                    OBS_GG24_BA04, SIG_GG24_BA04, TM_FIDUCIAL, 0.0, consistent_yr=False)

# Correlation between I_YRB and I_CNOab for AG26+TM:
Cn_ag26 = res_nssm_gg24["AG26"][10]
corr_YRB_CNO = float(Cn_ag26[0, 2] / math.sqrt(Cn_ag26[0, 0] * Cn_ag26[2, 2]))
print(f"\nCorrelation between I_YRB and I_CNOab (AG26+TM, GG24+BA04): r = {corr_YRB_CNO:+.3f}")
print(f"AG26+TM shifted vs unshifted Magg22 (Y_s, R_cz): chi2_min = "
      f"{res_nssm_gg24['AG26'][1]:.2f} vs {res_nssm_raw['AG26'][1]:.2f} "
      f"(diff = {res_nssm_gg24['AG26'][1] - res_nssm_raw['AG26'][1]:+.2f})")

# Assertions on SSM vs NSSM degeneracy breakdown:
assert res_ssm_gg24["AG26"][1] < 3.6 and res_ssm_gg24["AG26"][2] > 0.30     # SSM degeneracy holds
assert res_nssm_gg24["AG26"][1] > 10.5 and res_nssm_gg24["AG26"][2] < 0.015 # NSSM breaks degeneracy
assert res_nssm_gg24["AAG21"][1] > 11.7 and res_nssm_gg24["AAG21"][2] < 0.010
assert res_nssm_gg24["AGSS09met"][1] > 13.8 and res_nssm_gg24["AGSS09met"][2] < 0.004
assert res_nssm_bx["AG26"][1] > 12.0 and res_nssm_bx["AG26"][2] < 0.008
assert abs(res_nssm_gg24["AG26"][1] - res_nssm_raw["AG26"][1]) < 0.15
assert abs(corr_YRB_CNO) < 0.12

# ==============================================================================
# SECTION 5: ROBUSTNESS ACROSS OPACITY BASES, 6 MIXING MODELS, rho_BeB, S11
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 5: ROBUSTNESS ACROSS OPACITY BASES, ALL 6 MIXING PRESCRIPTIONS, rho_BeB & S11")
print("=" * 84)

J_2ZONE = np.column_stack([COL_KIN, COL_KOUT])
J_3OPAC = np.column_stack([A5_ENV[:, 3], A5_ENV[:, 4], COL_KLOC])

print("5A. Opacity Basis Comparison under NSSM (CLES TM) [GG24 + BA04]:")
basis_store = {}
for bname, J, nonneg in [
    ("2-param linear (ka, kb) unconstrained",       J_KAP5,  False),
    ("2-param localized (ka, kloc) unconstrained",  J_KALOC, False),
    ("2-zone Villante10 (kin, kout) unconstrained", J_2ZONE, False),
    ("2-zone Villante10 (kin>=0, kout>=0) cone",    J_2ZONE, True),
    ("3-param (ka, kb, kloc) unconstrained",        J_3OPAC, False),
    ("3-param (ka>=0, kb>=0, kloc>=0) cone",        J_3OPAC, True),
]:
    print(f"  -- {bname} --")
    dof5 = 5 - J.shape[1]
    basis_store[bname] = {}
    for c in ("AGSS09met", "AAG21", "AG26", "BLP25", "MB22p"):
        q5 = to_5obs(get_b23_10obs(c))
        C = build_cov5(SIG_GG24_BA04, comp_name=c, diff_err=0.0)
        y = np.log(OBS_GG24_BA04) - np.log(q5) - TM_FIDUCIAL
        c5, ph, _, _ = gls_fit(y, J, C, nonneg=nonneg)
        zx_m, zx_s = COMP_ZX[c]
        c_zx = ((zx_m - ZX_SEIS) / math.hypot(SIG_ZX_SEIS, zx_s))**2
        c_tot = c5 + c_zx
        p5 = float(stats.chi2.sf(c5, dof5))
        pz = float(stats.chi2.sf(c_tot, dof5 + 1))
        basis_store[bname][c] = (c5, c_zx, c_tot, ph)
        pstr = ", ".join(f"{v*100:+5.1f}%" for v in ph)
        print(f"    {c:9s}: chi2_5({dof5}d)={c5:5.2f} (p={p5:.4f}) | +Gamma1({dof5+1}d)={c_tot:5.2f} "
              f"(p={pz:.4f}, dchi2_Z={c_zx:4.2f}) | p=[{pstr}]")

# Assert key basis findings:
assert basis_store["2-zone Villante10 (kin, kout) unconstrained"]["AG26"][0] > 9.65
assert basis_store["2-param localized (ka, kloc) unconstrained"]["AG26"][0] > 7.3
assert basis_store["3-param (ka>=0, kb>=0, kloc>=0) cone"]["AG26"][0] > 7.3
# In unconstrained 3-param fit, AG26 achieves low chi2 ONLY via kb ~ -29% unphysical dip!
ph_3u_ag26 = basis_store["3-param (ka, kb, kloc) unconstrained"]["AG26"][3]
assert ph_3u_ag26[1] < -0.25

print("\n5B. All 6 Published Li/Be Mixing Prescriptions on AG26 [GG24 + BA04]:")
for tm_name, tm_vec in TM_MODELS.items():
    y = np.log(OBS_GG24_BA04) - np.log(q_ag26_5) - tm_vec
    c_ab, _, _, _ = gls_fit(y, J_KAP5, C_ag26)
    c_loc, _, _, _ = gls_fit(y, J_KALOC, C_ag26)
    dka_8b = (math.log(OBS_GG24_BA04[1]) - math.log(q_ag26_5[1]) - tm_vec[1]) / A5_ENV[1, 3]
    y_floor = q_ag26_5[3] * math.exp(tm_vec[3] + A5_ENV[3, 3] * dka_8b)
    print(f"    {tm_name:13s}: chi2_ab={c_ab:5.2f} (p={stats.chi2.sf(c_ab,3):.4f}) | "
          f"chi2_loc={c_loc:5.2f} (p={stats.chi2.sf(c_loc,3):.4f}) | Y_floor={y_floor:.4f} | "
          f"dI_YB={v_YB@tm_vec*100:+5.2f}% | dI_CNOab={v_CNORB@tm_vec*100:+5.2f}%")
    assert c_ab > 7.5 and y_floor > 0.2530

print("\n5C. Sensitivity to rho(7Be, 8B) in [-0.5, 0] and S11 uncertainty (0.5% EFT vs 1.5% SFIII) [AG26+TM]:")
for s11_e in (0.005, 0.015):
    c_vals = []
    for rho in (-0.5, -0.3, 0.0):
        C_r = build_cov5(SIG_GG24_BA04, comp_name="AG26", diff_err=0.0, s11_err=s11_e, rho_BeB=rho)
        c_ab, _, _, _ = gls_fit(y_ag26_tm, J_KAP5, C_r)
        c_loc, _, _, _ = gls_fit(y_ag26_tm, J_KALOC, C_r)
        c_vals.append(c_ab)
        print(f"    s11={s11_e*100:.1f}%, rho_BeB={rho:+.1f}: chi2_ab={c_ab:5.2f} (p={stats.chi2.sf(c_ab,3):.4f}) | "
              f"chi2_loc={c_loc:5.2f} (p={stats.chi2.sf(c_loc,3):.4f})")
    assert max(c_vals) - min(c_vals) < 0.05  # negligible dependence on rho_BeB

# ==============================================================================
# SECTION 6: UNIVERSAL NSSM HELIUM FLOOR & SOUND-SPEED EXCLUSION OF kb < 0 DIP
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 6: UNIVERSAL NSSM HELIUM FLOOR & SOUND-SPEED EXCLUSION OF NEGATIVE-TILT DIP")
print("=" * 84)

for y_lbl, obs_v, sig_v in [
    ("BA04 (Y_s=0.2485+/-0.0035)", OBS_GG24_BA04,  SIG_GG24_BA04),
    ("AG26 (Y_s=0.2506+/-0.0042)", OBS_GG24_AG26Y, SIG_GG24_AG26Y),
    ("B26  (Y_s=0.2575+/-0.0025)", OBS_GG24_B26Y,  SIG_GG24_B26Y),
]:
    print(f"\n  I_YB = ln(Y_s) - {r_YB:.4f}*ln(8B) vs {y_lbl}:")
    y_floors = []
    for c in ("GS98", "AAG21", "AG26", "MB22p"):
        q5 = to_5obs(get_b23_10obs(c))
        C_c = build_cov5(sig_v, comp_name=c, diff_err=0.0)
        C_ssm = build_cov5(sig_v, comp_name=c, diff_err=0.15)
        sig_yb_tm = math.sqrt(float(v_YB @ C_c @ v_YB))
        sig_yb_ssm = math.sqrt(float(v_YB @ C_ssm @ v_YB))
        res_ssm = float(v_YB @ (np.log(obs_v) - np.log(q5)))
        res_tm  = float(v_YB @ (np.log(obs_v) - np.log(q5) - TM_FIDUCIAL))
        dka_tm  = (math.log(obs_v[1]) - math.log(q5[1]) - TM_FIDUCIAL[1]) / A5_ENV[1, 3]
        Y_fl    = q5[3] * math.exp(TM_FIDUCIAL[3] + A5_ENV[3, 3] * dka_tm)
        y_floors.append(Y_fl)
        print(f"    {c:6s}: SSM={res_ssm*100:+5.2f}% ({res_ssm/sig_yb_tm:+5.2f}sig fixed-diff / {res_ssm/sig_yb_ssm:+5.2f}sig 15%-diff) | "
              f"NSSM={res_tm*100:+5.2f}% ({res_tm/sig_yb_tm:+5.2f}sig) | "
              f"Y_floor(kb=0)={Y_fl:.4f} (at ka={dka_tm*100:+.1f}%)")
    if "BA04" in y_lbl:
        assert max(y_floors) - min(y_floors) < 0.0016  # universal to +/-0.0007 across GS98..MB22p!
        assert min(y_floors) > 0.2565 and max(y_floors) < 0.2585
    if "B26" in y_lbl:
        # Buldgen+26 Y_s rejects ALL mixing-free SSMs at > 2.15 sigma (fixed diffu) / > 1.55 sigma (15% diffu),
        # while NSSM matches Buldgen+26 to |z| < 0.20 sigma across all 4 compositions!
        for c in ("GS98", "AAG21", "AG26", "MB22p"):
            q5 = to_5obs(get_b23_10obs(c))
            C_fix = build_cov5(sig_v, comp_name=c, diff_err=0.0)
            C_d15 = build_cov5(sig_v, comp_name=c, diff_err=0.15)
            r_s = float(v_YB @ (np.log(obs_v) - np.log(q5)))
            r_tm = float(v_YB @ (np.log(obs_v) - np.log(q5) - TM_FIDUCIAL))
            assert r_s / math.sqrt(float(v_YB @ C_fix @ v_YB)) > 2.15
            assert r_s / math.sqrt(float(v_YB @ C_d15 @ v_YB)) > 1.55
            assert abs(r_tm / math.sqrt(float(v_YB @ C_fix @ v_YB))) < 0.20

# Radiative sound-speed check on unconstrained 3-param negative-tilt dip (Villante 2010 Table 1):
ka_3u, kb_3u, kloc_3u = ph_3u_ag26
du_3u = ka_3u * V10_DU0 + kb_3u * V10_DU1
dc_3u = 0.5 * du_3u
print(f"\nRadiative sound-speed check on unconstrained 3-param AG26+TM fit "
      f"(ka={ka_3u*100:+.1f}%, kb={kb_3u*100:+.1f}%, kloc={kloc_3u*100:+.1f}%):")
for r_pt, du_v, dc_v in zip(V10_R_PTS, du_3u, dc_3u):
    print(f"    r/R_sun = {r_pt:.2f}: delta u/u = {du_v*100:+6.2f}%, delta c/c = {dc_v*100:+6.2f}%")
assert dc_3u[3] < -0.014  # < -1.4% at 0.65 R_sun, >= 10 sigma excluded by seismic precision ~0.05-0.15%

# ==============================================================================
# SECTION 7: EXACT 2-PARAMETER OPACITY-FREE CNO METER (I_CNOab)
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 7: EXACT 2-PARAMETER OPACITY-FREE CNO METALLICITY METER (N_CN & Delta_cs)")
print("=" * 84)

print("Spectroscopic N_CN = (N_C + N_N)/N_H (x 10^-4):")
for c in COMPS:
    print(f"    {c:9s}: {get_ncn(COMP_DEX[c]):.3f} +/- {get_ncn_err(COMP_DEX[c], COMP_SIG_DEX[c]):.3f}")

ncn_gs98 = get_ncn(COMP_DEX["GS98"])
ncn_ag26, s_ncn_ag26 = get_ncn(COMP_DEX["AG26"]), get_ncn_err(COMP_DEX["AG26"], COMP_SIG_DEX["AG26"])
ncn_mb22, s_ncn_mb22 = get_ncn(COMP_DEX["MB22p"]), get_ncn_err(COMP_DEX["MB22p"], COMP_SIG_DEX["MB22p"])
q5_gs98 = to_5obs(B23_CONSISTENT["GS98"])
s_cn_meter = float((v_CNORB @ A5_EL)[:2].sum())  # +0.9966

cno_cases = [
    ("SSM  + SFIII   + GG24  ", OBS_GG24_BA04, SIG_GG24_BA04, np.zeros(5), 0.0,            0.0833,         0.15),
    ("NSSM + SFIII   + GG24  ", OBS_GG24_BA04, SIG_GG24_BA04, TM_FIDUCIAL, 0.0,            0.0833,         0.00),
    ("SSM  + SFIII   + Bx-fin", OBS_BX_BA04,   SIG_BX_BA04,   np.zeros(5), 0.0,            0.0833,         0.15),
    ("NSSM + SFIII   + Bx-fin", OBS_BX_BA04,   SIG_BX_BA04,   TM_FIDUCIAL, 0.0,            0.0833,         0.00),
    ("SSM  + Chen24  + GG24  ", OBS_GG24_BA04, SIG_GG24_BA04, np.zeros(5), DLN_S114_CHEN24, SIG_S114_CHEN24, 0.15),
    ("NSSM + Chen24  + GG24  ", OBS_GG24_BA04, SIG_GG24_BA04, TM_FIDUCIAL, DLN_S114_CHEN24, SIG_S114_CHEN24, 0.00),
    ("NSSM + Chen24  + Bx-fin", OBS_BX_BA04,   SIG_BX_BA04,   TM_FIDUCIAL, DLN_S114_CHEN24, SIG_S114_CHEN24, 0.00),
]
print("\nInferred opacity-free N_CN (x 10^-4) & required core-surface contrast Delta_cs vs AG26:")
ncn_table = {}
for lbl, obs, sig_obs, tm_v, s114_sh, s114_e, d_err in cno_cases:
    y = np.log(obs) - np.log(q5_gs98) - tm_v - A5_NUC[:, 6] * s114_sh
    C = build_cov5(sig_obs, comp_name=None, diff_err=d_err, s114_err=s114_e)
    dln_I = float(v_CNORB @ y)
    sig_I = math.sqrt(float(v_CNORB @ C @ v_CNORB))
    dln_cn = dln_I / s_cn_meter
    sig_dln_cn = sig_I / s_cn_meter
    ncn_inf = ncn_gs98 * math.exp(dln_cn)
    sig_ncn = ncn_inf * sig_dln_cn
    dcs_ag26 = math.log(ncn_inf / ncn_ag26)
    sig_dcs_ag26 = math.hypot(sig_dln_cn, s_ncn_ag26 / ncn_ag26)
    z_ag26 = dcs_ag26 / sig_dcs_ag26
    z_mb22 = math.log(ncn_inf / ncn_mb22) / math.hypot(sig_dln_cn, s_ncn_mb22 / ncn_mb22)
    ncn_table[lbl.strip()] = (ncn_inf, sig_ncn, dcs_ag26, sig_dcs_ag26, z_ag26, z_mb22)
    print(f"    {lbl}: N_CN = {ncn_inf:.2f} +/- {sig_ncn:.2f} ({sig_dln_cn*100:4.1f}%) | "
          f"vs AG26: Delta_cs = {dcs_ag26*100:+5.1f} +/- {sig_dcs_ag26*100:4.1f}% ({z_ag26:+4.2f}sig) | "
          f"vs MB22p: ({z_mb22:+4.2f}sig)")

# Assert Chen et al. (2024, arXiv:2410.16086) SSM benchmark reproduction (4.45^{+0.69}_{-0.61} x 10^-4):
assert abs(ncn_table["SSM  + Chen24  + GG24"][0] - 4.45) < 0.05
# Assert NSSM upward shift in N_CN is +6.0% (factor ~1.061):
nssm_boost = ncn_table["NSSM + SFIII   + GG24"][0] / ncn_table["SSM  + SFIII   + GG24"][0] - 1.0
print(f"    NSSM upward shift in inferred N_CN relative to SSM: {nssm_boost*100:+.2f}%")
assert 0.058 < nssm_boost < 0.065
assert ncn_table["NSSM + SFIII   + GG24"][4] > 2.10   # > 2.1 sigma above AG26
assert ncn_table["NSSM + SFIII   + Bx-fin"][4] > 2.45 # > 2.45 sigma above AG26

# ==============================================================================
# SECTION 8: CONTINUOUS (Z/X) PARETO FRONTIER WITH DIRECT GAMMA1 (Z/X)_seis
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 8: CONTINUOUS (Z/X) PARETO FRONTIER (5 GLOBAL OBS + GAMMA1 SEISMIC Z/X)")
print("=" * 84)

C_fixed = build_cov5(SIG_GG24_BA04, comp_name=None, diff_err=0.0)
print(f"  {'t':>5s} {'Z/X':>7s} | {'c2_5(ab)':>8s} {'c2_Z':>6s} {'c2_tot(ab)':>10s} {'p(4d)':>7s} | "
      f"{'c2_5(loc)':>9s} {'c2_tot(loc)':>11s} {'p(4d)':>7s} | {'ka_loc':>7s} {'kloc':>7s}")
best_ab, best_loc = (1e9, 0.0), (1e9, 0.0)
for t in np.linspace(-0.2, 1.2, 15):
    dex_t = (1.0 - t) * COMP_DEX["AG26"] + t * COMP_DEX["MB22p"]
    zx_t = 0.0191 * math.exp(t * math.log(0.0225 / 0.0191))
    dln_el = (dex_t - COMP_DEX["AAG21"]) * math.log(10.0)
    q5_t = to_5obs(B23_CONSISTENT["AAG21"] * np.exp(ALPHA_EL @ dln_el))
    y_t = np.log(OBS_GG24_BA04) - np.log(q5_t) - TM_FIDUCIAL
    c_ab, _, _, _ = gls_fit(y_t, J_KAP5, C_fixed)
    c_loc, kl_t, _, _ = gls_fit(y_t, J_KALOC, C_fixed)
    c_z = ((zx_t - ZX_SEIS) / SIG_ZX_SEIS)**2
    if c_ab + c_z < best_ab[0]:
        best_ab = (c_ab + c_z, zx_t)
    if c_loc + c_z < best_loc[0]:
        best_loc = (c_loc + c_z, zx_t)
    print(f"  {t:5.2f} {zx_t:7.4f} | {c_ab:8.2f} {c_z:6.2f} {c_ab+c_z:10.2f} {stats.chi2.sf(c_ab+c_z,4):7.4f} | "
          f"{c_loc:9.2f} {c_loc+c_z:11.2f} {stats.chi2.sf(c_loc+c_z,4):7.4f} | "
          f"{kl_t[0]*100:+6.1f}% {kl_t[1]*100:+6.1f}%")

print(f"  Pareto minima (4 dof): linear tilt min chi2 = {best_ab[0]:.2f} (p={stats.chi2.sf(best_ab[0],4):.4f}) at Z/X={best_ab[1]:.4f} | "
      f"localized BCZ min chi2 = {best_loc[0]:.2f} (p={stats.chi2.sf(best_loc[0],4):.4f}) at Z/X={best_loc[1]:.4f}")
assert best_ab[0] > 11.4 and best_loc[0] > 8.3  # No Z/X achieves chi2/dof ~ 1 with pure opacity + Li/Be mixing

# ==============================================================================
# SECTION 9: MINIMAL MULTI-INGREDIENT VIABLE PATHWAYS (PATHWAY I COORDINATES)
# ==============================================================================
print("\n" + "=" * 84)
print("SECTION 9: QUANTITATIVE COORDINATES OF MINIMAL VIABLE MULTI-INGREDIENT PATHWAYS")
print("=" * 84)

J_3CS = np.column_stack([A5_ENV[:, 3], COL_KLOC, np.array([0.0, 0.0, 1.0, 0.0, 0.0])])

for s_lbl, s114_sh, s114_e in [
    ("SFIII  (S114=1.68+/-0.14)", 0.0,            0.0833),
    ("Chen24 (S114=1.92+/-0.08)", DLN_S114_CHEN24, SIG_S114_CHEN24),
]:
    print(f"\n  9A. AG26 + Li/Be TM + (ka, k_loc, Delta_cs) with {s_lbl}:")
    for o_lbl, obs_v, sig_v in [
        ("GG24 + BA04 (Y=0.2485)", OBS_GG24_BA04,  SIG_GG24_BA04),
        ("GG24 + AG26 (Y=0.2506)", OBS_GG24_AG26Y, SIG_GG24_AG26Y),
        ("GG24 + B26  (Y=0.2575)", OBS_GG24_B26Y,  SIG_GG24_B26Y),
    ]:
        C = build_cov5(sig_v, comp_name="AG26", diff_err=0.0, s114_err=s114_e)
        y = np.log(obs_v) - np.log(q_ag26_5) - TM_FIDUCIAL - A5_NUC[:, 6] * s114_sh
        c2_0, p2_0, _, _ = gls_fit(y, J_KALOC, C)
        y_k5 = y - np.array([0.0, 0.0, math.log(1.05), 0.0, 0.0])  # Kunitomo+25 +5% accretion ceiling
        c2_k5, p2_k5, _, _ = gls_fit(y_k5, J_KALOC, C)
        c2_3, p3, s3, _ = gls_fit(y, J_3CS, C)
        print(f"    {o_lbl:22s}: Dcs=0: c2(3d)={c2_0:4.2f} (p={stats.chi2.sf(c2_0,3):.3f}) | "
              f"Dcs=+5%: c2(3d)={c2_k5:4.2f} (p={stats.chi2.sf(c2_k5,3):.3f}) | "
              f"Dcs free: c2(2d)={c2_3:4.2f} (p={stats.chi2.sf(c2_3,2):.3f}) at "
              f"ka={p3[0]*100:+4.1f}+/-{s3[0]*100:3.1f}%, kloc={p3[1]*100:+4.1f}+/-{s3[1]*100:3.1f}%, "
              f"Dcs={p3[2]*100:+4.1f}+/-{s3[2]*100:4.1f}%")
        if "Chen24" in s_lbl and "B26" in o_lbl:
            assert c2_k5 < 2.9  # chi2/dof < 1 achieved with Chen24 + 5% accretion + B26 Y_s!
        if "SFIII" in s_lbl and "AG26" in o_lbl:
            assert c2_3 < 2.0   # chi2/dof < 1 achieved with free Delta_cs + AG26 Y_s!

# 9B. Sub-case: AG26 with Hoppe et al. (2025, arXiv:2511.14289) 3D NLTE CH A(C) = 8.52 +/- 0.07
# Check BOTH Hoppe25 error (0.07 dex) AND AG26 tight error (0.04 dex) to separate mean shift from error bar:
dex_h25 = COMP_DEX["AG26"].copy(); dex_h25[0] = 8.52
zx_h25 = 0.0191 + (10.0**(8.52 - 12.0) - 10.0**(8.47 - 12.0)) * 12.011 / 1.008
ncn_h25 = get_ncn(dex_h25)
q5_h25 = to_5obs(B23_CONSISTENT["AAG21"] * np.exp(ALPHA_EL @ ((dex_h25 - COMP_DEX["AAG21"]) * math.log(10.0))))
print(f"\n  9B. AG26 + Hoppe+25 3D NLTE CH Carbon A(C)=8.52 (Z/X={zx_h25:.4f} inside Gamma1 [0.0175, 0.0199], N_CN={ncn_h25:.3f}e-4):")
assert zx_h25 < 0.0199
for sigC_lbl, sigC in [("sig(C)=0.07 dex (Hoppe+25)", 0.07), ("sig(C)=0.04 dex (tight AG26)", 0.04)]:
    sig_h = COMP_SIG_DEX["AG26"].copy(); sig_h[0] = sigC
    for y_lbl, obs_v, sig_v in [("AG26 Y_s=0.2506", OBS_GG24_AG26Y, SIG_GG24_AG26Y),
                                ("B26  Y_s=0.2575", OBS_GG24_B26Y,  SIG_GG24_B26Y)]:
        C_sf = build_cov5(sig_v, diff_err=0.0, s114_err=0.0833, custom_comp_sig_dex=sig_h)
        C_ch = build_cov5(sig_v, diff_err=0.0, s114_err=SIG_S114_CHEN24, custom_comp_sig_dex=sig_h)
        y_sf_k5 = np.log(obs_v) - np.log(q5_h25) - TM_FIDUCIAL - np.array([0.0, 0.0, math.log(1.05), 0.0, 0.0])
        y_ch_k5 = y_sf_k5 - A5_NUC[:, 6] * DLN_S114_CHEN24
        c_sf, p_sf, _, _ = gls_fit(y_sf_k5, J_KALOC, C_sf)
        c_ch, p_ch, _, _ = gls_fit(y_ch_k5, J_KALOC, C_ch)
        print(f"    {sigC_lbl:28s} | {y_lbl} | Dcs=+5%: SFIII c2(3d)={c_sf:4.2f} (p={stats.chi2.sf(c_sf,3):.3f}) | "
              f"Chen24 c2(3d)={c_ch:4.2f} (p={stats.chi2.sf(c_ch,3):.3f}, ka={p_ch[0]*100:+.1f}%, kloc={p_ch[1]*100:+.1f}%)")
        if "B26" in y_lbl:
            assert c_sf < 2.2 and c_ch < 0.7

# ==============================================================================
# SECTION 10: FINAL STATUS
# ==============================================================================
print("\n" + "=" * 84)
print("ALL VERIFICATION ASSERTIONS PASSED (exit 0)")
print("=" * 84)
sys.exit(0)
