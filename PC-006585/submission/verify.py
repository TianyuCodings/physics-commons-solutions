#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-006585:
"Confirmation and origin of the apparent excess in the rare decay B^+ -> K^+ nu anti-nu"

Dependencies: Python 3 standard library + numpy + scipy ONLY.
No network access and no external files required. All published tables,
BGL Dispersive Matrix form-factor covariance matrices, and vector-extracted
experimental spectra/limits are embedded directly with verified source citations.
"""

import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"

import time
import numpy as np
from scipy.optimize import minimize, minimize_scalar
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.special import erf
from scipy.stats import chi2

T_START = time.time()

# ==============================================================================
# EMBEDDED PUBLISHED INPUTS (DIRECTLY FROM PRIMARY ARXIV SOURCES)
# ==============================================================================

# 1. Fundamental constants (PDG 2024 / HFLAV 2024 arXiv:2411.18639)
GF = 1.1663788e-5            # GeV^-2
HBAR_S = 6.582119569e-25     # GeV * s
TAU_BP = 1.638e-12 / HBAR_S  # GeV^-1 (B+ lifetime)
TAU_B0 = 1.519e-12 / HBAR_S  # GeV^-1 (B0 lifetime)
ALPHA_0 = 1.0 / 137.035999   # fine-structure constant
M_BP = 5.27934               # GeV
M_B0 = 5.27966               # GeV
M_KP = 0.493677              # GeV
M_K0 = 0.497611              # GeV
M_KSTP = 0.89167             # GeV
M_KST0 = 0.89555             # GeV
M_TAU = 1.77686              # GeV
MB_MS = 4.18                 # GeV (MSbar m_b(m_b))
MS_MS = 0.093                # GeV (MSbar m_s)
MB_1S = 4.75                 # GeV (1S mass, Felkl et al. 2111.04327)

# HFLAV 2024 (arXiv:2411.18639, PRD 113, 012008 (2026))
R_FPM_F00 = 1.052
SR_FPM_F00 = 0.031
F_PM_HFLAV = R_FPM_F00 / (1.0 + R_FPM_F00)        # 0.512671
SF_PM_HFLAV = SR_FPM_F00 / (1.0 + R_FPM_F00)**2   # 0.007362
F_00_HFLAV = 1.0 - F_PM_HFLAV                     # 0.487329
TAU_RATIO_HFLAV = 1.076                           # tau(B+)/tau(B0) = 1.076 +- 0.004

# 2. Ciuchini et al. (arXiv:2607.03531, July 2026) Dispersive Matrix BGL FFs
#    Appendix A Table V (pole masses) & susceptibilities; Appendix B Tables VI-IX
M_BS_0M = [5.367, 5.984]
M_BS_1M = [5.415, 6.012]
M_BS_1P = [5.829, 6.295]
CHI_0P = 0.0142
CHI_0M = 0.0139
CHI_1M = 0.00062
CHI_1P = 0.00054
CHI_TT = 0.00037
CHI_BB = 0.00029


def build_corr(upper_rows):
    n = len(upper_rows)
    C = np.eye(n)
    for i, row in enumerate(upper_rows):
        for j, val in enumerate(row):
            C[i, i + j] = val
            C[i + j, i] = val
    return C


# Table VI (tab:BGL_BtoK): [a0_fp, a1_fp, a2_fp, a1_f0, a2_f0, a0_fT, a1_fT, a2_fT]
BK_MEAN = np.array([0.0304, -0.0313, -0.073, -0.451, 0.28, 0.0620, -0.012, -0.22])
BK_STD = np.array([0.0005, 0.0084, 0.027, 0.035, 0.11, 0.0014, 0.025, 0.10])
BK_CORR = build_corr([
    [1.00, -0.70,  0.53, -0.02,  0.03,  0.01,  0.00, -0.01],
    [1.00, -0.97,  0.08, -0.13,  0.00,  0.00,  0.00],
    [1.00, -0.13,  0.21,  0.00,  0.00,  0.00],
    [1.00, -0.96,  0.01,  0.02, -0.02],
    [1.00, -0.01, -0.01,  0.02],
    [1.00, -0.62,  0.39],
    [1.00, -0.93],
    [1.00],
])
BK_COV = np.outer(BK_STD, BK_STD) * BK_CORR

# Table VII (tab:BGL_BtoKst_1, LQCD DM vector/axial)
BKS_LQCD_VA_MEAN = np.array([0.0418, -0.066, 0.00, 0.0326, -0.042, -0.01, -0.019, -0.03, -0.068, -0.02])
BKS_LQCD_VA_STD = np.array([0.0023, 0.063, 0.23, 0.0030, 0.073, 0.23, 0.021, 0.11, 0.076, 0.24])
BKS_LQCD_VA_CORR = build_corr([
    [1.00, -0.60,  0.03, -0.01,  0.03, -0.04, -0.51,  0.19, -0.18, -0.06],
    [1.00, -0.18,  0.00,  0.04,  0.03,  0.31, -0.13,  0.07,  0.07],
    [1.00,  0.02, -0.04, -0.05, -0.16,  0.22,  0.06,  0.02],
    [1.00, -0.68,  0.14, -0.01, -0.02, -0.02, -0.05],
    [1.00, -0.27,  0.00,  0.03,  0.01,  0.06],
    [1.00, -0.01,  0.03, -0.02,  0.03],
    [1.00, -0.65,  0.39,  0.06],
    [1.00,  0.23,  0.24],
    [1.00, -0.28],
    [1.00],
])
BKS_LQCD_VA_COV = np.outer(BKS_LQCD_VA_STD, BKS_LQCD_VA_STD) * BKS_LQCD_VA_CORR

# Table VIII (tab:BGL_BtoKst_2, LQCD DM tensor)
BKS_LQCD_T_MEAN = np.array([0.0202, -0.034, -0.02, -0.052, 0.00, -0.112, 0.01])
BKS_LQCD_T_STD = np.array([0.0016, 0.040, 0.24, 0.034, 0.21, 0.059, 0.27])
BKS_LQCD_T_CORR = build_corr([
    [1.00, -0.77,  0.44, -0.01, -0.10,  0.01,  0.01],
    [1.00, -0.70,  0.14, -0.03, -0.03, -0.02],
    [1.00,  0.08,  0.48,  0.07,  0.07],
    [1.00, -0.55,  0.39, -0.08],
    [1.00, -0.19,  0.13],
    [1.00, -0.24],
    [1.00],
])
BKS_LQCD_T_COV = np.outer(BKS_LQCD_T_STD, BKS_LQCD_T_STD) * BKS_LQCD_T_CORR

# Table IX (tab:BGL_BtoKst_3, LQCD+LCSR DM full 17x17)
BKS_LCSR_MEAN = np.array([
    0.0411, -0.073, 0.035, 0.0324, -0.035, -0.016, -0.015, -0.030, -0.056, -0.022,
    0.0200, -0.022, -0.043, -0.044, 0.011, -0.050, -0.023
])
BKS_LCSR_STD = np.array([
    0.0019, 0.022, 0.065, 0.0023, 0.025, 0.075, 0.011, 0.057, 0.030, 0.085,
    0.0012, 0.017, 0.053, 0.015, 0.051, 0.022, 0.076
])
BKS_LCSR_CORR = build_corr([
    [1.00, -0.66,  0.46,  0.00,  0.04,  0.00, -0.38,  0.11,  0.03, -0.04, -0.01,  0.06, -0.04,  0.13, -0.11,  0.10, -0.06],
    [1.00, -0.90,  0.10,  0.14, -0.10,  0.43, -0.17,  0.16, -0.08,  0.00,  0.21, -0.17,  0.16, -0.08,  0.06,  0.00],
    [1.00, -0.08, -0.07,  0.04, -0.51,  0.36, -0.11,  0.08, -0.01, -0.14,  0.12, -0.09,  0.05, -0.03, -0.01],
    [1.00, -0.69,  0.47,  0.02,  0.01,  0.09, -0.03, -0.03,  0.08, -0.05,  0.05, -0.02,  0.04, -0.02],
    [1.00, -0.91, -0.04,  0.07,  0.00, -0.04,  0.04,  0.15, -0.13,  0.20, -0.14,  0.10, -0.03],
    [1.00,  0.02, -0.04,  0.01,  0.04, -0.04, -0.10,  0.09, -0.14,  0.10, -0.07,  0.02],
    [1.00, -0.91,  0.11, -0.08,  0.08, -0.10,  0.09, -0.11,  0.08, -0.08,  0.07],
    [1.00,  0.02,  0.04, -0.07,  0.13, -0.12,  0.12, -0.08,  0.11, -0.08],
    [1.00, -0.78,  0.01,  0.06, -0.04,  0.07, -0.03,  0.06,  0.00],
    [1.00, -0.05, -0.01,  0.00, -0.04,  0.01, -0.02, -0.02],
    [1.00, -0.73,  0.55, -0.10,  0.05, -0.09,  0.05],
    [1.00, -0.94,  0.47, -0.39,  0.17, -0.06],
    [1.00, -0.44,  0.40, -0.10,  0.01],
    [1.00, -0.93,  0.49, -0.25],
    [1.00, -0.33,  0.17],
    [1.00, -0.91],
    [1.00],
])
BKS_LCSR_COV = np.outer(BKS_LCSR_STD, BKS_LCSR_STD) * BKS_LCSR_CORR

# 3. Belle II (PRD 109, 112006 (2024), arXiv:2311.14647) vector-extracted figures:
#    Fig. 16 Combination profile likelihood -2 ln(L/Lmax) vs mu (ref BR_SM = 4.97e-6, f+- = 0.516)
FIG16_COMB_MU = np.array([
    0.0533, 0.2553, 0.4573, 0.6593, 0.8614, 1.0634, 1.2654, 1.4674, 1.6694, 1.8715,
    2.0735, 2.2755, 2.4775, 2.6795, 2.8816, 3.0836, 3.2856, 3.4876, 3.6896, 3.8917,
    4.0937, 4.2957, 4.4977, 4.6997, 4.9018, 5.1038, 5.3058, 5.5078, 5.7098, 5.9119,
    6.1139, 6.3159, 6.5179, 6.7199, 6.9220, 7.1240, 7.3260, 7.5280, 7.7300, 7.9321
])
FIG16_COMB_NLL = np.array([
    11.7025, 10.7025, 9.7434, 8.8262, 7.9519, 7.1212, 6.3347, 5.5929, 4.8962, 4.2450,
    3.6395, 3.0802, 2.5671, 2.1005, 1.6805, 1.3074, 0.9810, 0.7016, 0.4690, 0.2833,
    0.1443, 0.0519, 0.0058, 0.0057, 0.0513, 0.1421, 0.2778, 0.4577, 0.6812, 0.9478,
    1.2566, 1.6070, 1.9981, 2.4291, 2.8991, 3.4073, 3.9525, 4.5339, 5.1505, 5.8013
])

#    Fig. 6 left & right: signal efficiencies (%) vs q^2 in 2 GeV^2 bins [0,2]..[22,24]
ITA_EFF_PCT = np.array([16.9900, 15.3735, 13.1065, 10.0947, 6.9766, 4.5168, 2.2453, 1.1256, 0.4510, 0.0676, 0.0, 0.0])
HTA_EFF_PCT = np.array([0.4816, 0.5013, 0.4970, 0.4858, 0.4589, 0.4144, 0.3583, 0.2898, 0.2020, 0.0950, 0.0152, 0.0])
EFF_Q2_CENTERS = np.arange(1.0, 24.0, 2.0)

#    Fig. 18 top-right: ITA high-purity region eta(BDT2) > 0.98 (21 bins, q2_rec in [-1, 20] GeV^2)
ITA_098_DATA = np.array([50, 64, 87, 152, 184, 160, 108, 92, 73, 67, 49, 32, 25, 16, 8, 2, 0, 0, 0, 1, 0], float)
ITA_098_CONT = np.array([30.02, 22.24, 29.46, 19.14, 15.22, 10.23, 9.31, 7.63, 3.58, 4.28, 1.36, 0.98, 2.13, 0.0, 0.0, 0.0, 0.0, 0.0, 0.38, 0.0, 0.0])
ITA_098_BPBM = np.array([11.35, 22.61, 37.81, 63.94, 66.77, 60.13, 52.68, 43.75, 37.70, 37.25, 33.34, 21.91, 13.83, 10.69, 6.53, 3.57, 1.73, 0.58, 0.45, 0.0, 0.11])
ITA_098_B0B0 = np.array([1.56, 3.96, 11.36, 40.93, 47.29, 40.53, 27.80, 22.81, 17.57, 14.73, 9.23, 6.63, 4.89, 2.66, 2.81, 2.16, 0.51, 0.14, 0.0, 0.0, 0.0])
ITA_098_SIG  = np.array([13.66, 23.17, 31.47, 30.86, 26.37, 21.75, 17.08, 13.01, 9.39, 6.65, 4.55, 2.99, 1.71, 1.05, 0.63, 0.28, 0.10, 0.04, 0.01, 0.0, 0.0])

#    Fig. 17 top-right: ITA full signal region eta(BDT2) > 0.92 (21 bins, q2_rec in [-1, 20] GeV^2)
ITA_092_DATA = np.array([804, 917, 1159, 1631, 1875, 1866, 1563, 1486, 1264, 1235, 1182, 874, 703, 609, 434, 291, 200, 108, 74, 29, 19], float)
ITA_092_CONT = np.array([763.43, 811.40, 842.04, 859.82, 765.61, 698.57, 561.12, 445.60, 328.09, 258.25, 185.57, 172.88, 106.08, 68.59, 49.96, 31.36, 22.00, 10.88, 7.17, 0.88, 0.79])
ITA_092_BPBM = np.array([40.67, 91.73, 171.55, 386.70, 484.40, 549.77, 526.07, 524.42, 558.48, 588.10, 555.72, 464.37, 366.38, 299.86, 237.49, 164.84, 112.34, 68.68, 38.22, 17.03, 7.06])
ITA_092_B0B0 = np.array([8.62, 25.29, 82.73, 331.18, 413.89, 449.35, 370.90, 387.94, 412.41, 390.36, 345.80, 295.29, 233.99, 182.66, 136.61, 90.90, 54.71, 34.81, 18.13, 7.57, 1.79])
ITA_092_SIG  = np.array([34.59, 62.36, 89.90, 95.19, 90.99, 83.65, 74.40, 64.03, 54.52, 45.02, 36.45, 28.03, 21.17, 14.96, 10.32, 6.56, 3.67, 2.05, 0.95, 0.38, 0.11])

#    Fig. 20 top-left: HTA q^2 distribution (12 bins, q^2 in [-2, 22] GeV^2, width 2 GeV^2)
HTA_Q2_DATA = np.array([3, 17, 19, 25, 30, 42, 33, 31, 21, 18, 13, 0], float)
HTA_Q2_BKG  = np.array([2.22, 17.24, 23.72, 20.73, 27.13, 30.11, 28.24, 34.76, 25.14, 15.50, 6.80, 0.42])
HTA_Q2_SIG  = np.array([0.15, 2.44, 2.66, 2.60, 2.48, 2.26, 1.93, 1.54, 1.10, 0.63, 0.21, 0.02])

# 4. BaBar 2013 HT (PRD 87, 112005 (2013), arXiv:1303.7465) Figs. 6a, 6c, 6d (EPS vector extracted)
#    Model-independent partial branching fractions in Delta s_B = 0.1 bins (units: 10^-5, orig f+-=f00=0.500)
#    Columns: [sB_lo, sB_hi, val, err_hi, err_lo]
BABAR13_KP_SB = np.array([
    [0.0, 0.1, +0.354, 0.583, 0.140],
    [0.1, 0.2, +0.008, 0.517, 0.070],
    [0.2, 0.3, +0.314, 0.659, 0.212],
    [0.3, 0.4, -0.636, 0.615, 0.180],
    [0.4, 0.5, +0.310, 0.905, 0.456],
    [0.5, 0.6, -0.409, 0.878, 0.438],
    [0.6, 0.7, +0.229, 1.056, 0.607],
    [0.7, 0.8, +0.489, 1.084, 0.639],
])
BABAR13_KSP_SB = np.array([
    [0.0, 0.1, -0.142, 1.874, 0.256],
    [0.1, 0.2, +0.690, 2.130, 0.520],
    [0.2, 0.3, +0.786, 2.386, 0.769],
    [0.3, 0.4, -3.513, 1.994, 0.480],
    [0.4, 0.5, -0.551, 3.283, 1.697],
    [0.5, 0.6, +2.540, 4.148, 2.498],
])
BABAR13_KS0_SB = np.array([
    [0.0, 0.1, +1.108, 1.880, 0.594],
    [0.1, 0.2, -0.618, 1.494, 0.241],
    [0.2, 0.3, +0.337, 2.193, 0.932],
    [0.3, 0.4, +0.048, 2.602, 1.333],
    [0.4, 0.5, +2.651, 3.502, 2.161],
    [0.5, 0.6, -2.522, 3.446, 2.249],
])

# 5. Belle & Belle II 2026 (arXiv:2601.07104) 711 fb^-1 B+ -> K+ X_inv 90% CL UL (PRL_Limit.pdf vector extracted)
BELLE26_VETOES = [(1.7415, 2.1130), (2.9295, 3.1469), (3.4750, 3.5473)]
BELLE26_MX = np.array([
    0.042, 0.355, 0.506, 0.621, 0.717, 0.802, 0.877, 0.947, 1.011, 1.071, 1.128,
    1.181, 1.232, 1.281, 1.328, 1.372, 1.416, 1.457, 1.498, 1.537, 1.574, 1.611,
    1.647, 1.681, 1.715, 2.142, 2.167, 2.191, 2.214, 2.237, 2.282, 2.305, 2.326,
    2.348, 2.369, 2.390, 2.410, 2.450, 2.470, 2.489, 2.527, 2.546, 2.565, 2.583,
    2.601, 2.618, 2.653, 2.670, 2.687, 2.704, 2.737, 2.753, 2.769, 2.784, 2.800,
    2.815, 2.831, 2.846, 2.861, 2.875, 2.890, 2.904, 2.919, 3.165, 3.177, 3.189, 3.200
])
BELLE26_UL_1E6 = np.array([
    3.482, 4.816, 13.448, 4.267, 3.732, 9.693, 6.333, 8.565, 7.762, 5.103, 3.660,
    3.123, 11.410, 2.878, 12.271, 2.721, 5.446, 2.648, 7.486, 2.508, 11.031, 10.327,
    7.674, 7.035, 6.901, 1.022, 0.977, 0.998, 1.161, 1.444, 2.759, 3.201, 3.793,
    3.715, 3.545, 3.524, 2.740, 2.496, 2.539, 2.725, 3.582, 3.314, 2.877, 2.699,
    2.382, 2.767, 2.131, 2.256, 2.671, 2.606, 3.157, 3.138, 3.022, 3.124, 3.280,
    3.646, 3.822, 3.754, 3.987, 3.754, 3.376, 2.379, 1.816, 2.550, 2.316, 5.976, 1.971
])


# ==============================================================================
# HELPER FUNCTIONS: FORM FACTORS, KINEMATICS, LIKELIHOODS
# ==============================================================================

def lam(a, b, c):
    return np.maximum(0.0, a*a + b*b + c*c - 2.0*a*b - 2.0*a*c - 2.0*b*c)


def z_var(q2, tp, t0):
    s1 = np.sqrt(tp - q2)
    s2 = np.sqrt(tp - t0)
    return (s1 - s2) / (s1 + s2)


def blaschke(z, poles, tp, t0):
    P = np.ones_like(z, dtype=float)
    for mP in poles:
        zP = z_var(mP**2, tp, t0)
        P *= (z - zP) / (1.0 - zP * z)
    return P


def eval_BK_FFs(q2, params=BK_MEAN, mB=M_BP, mP=M_KP):
    tp, tm = (mB + mP)**2, (mB - mP)**2
    t0 = tm
    rP = mP / mB
    nI = 2.0
    z = z_var(q2, tp, t0)
    z0 = z_var(0.0, tp, t0)
    D = lambda zv: (1.0 + rP)*(1.0 - zv) + 2.0*np.sqrt(rP)*(1.0 + zv)
    phi_fp = lambda zv: (16.0*rP**2 / mB)*np.sqrt(2.0*nI/(3.0*np.pi))*(1.0+zv)**2*np.sqrt(1.0-zv)/D(zv)**5 / np.sqrt(CHI_1M)
    phi_f0 = lambda zv: 2.0*rP*(1.0-rP**2)*np.sqrt(2.0*nI/np.pi)*(1.0-zv**2)*np.sqrt(1.0-zv)/D(zv)**4 / np.sqrt(CHI_0P)
    phi_fT = lambda zv: (16.0*rP**2/(mB*(1.0+rP)))*np.sqrt(2.0*nI/(3.0*np.pi))*(1.0+zv)**2/np.sqrt(1.0-zv)/D(zv)**4 / np.sqrt(CHI_TT)
    Pp = blaschke(z, [M_BS_1M[0]], tp, t0)
    Pp0 = blaschke(z0, [M_BS_1M[0]], tp, t0)
    a0p, a1p, a2p, a10, a20, a0T, a1T, a2T = params
    fp = (a0p + a1p*z + a2p*z**2) / (Pp * phi_fp(z))
    fp0 = (a0p + a1p*z0 + a2p*z0**2) / (Pp0 * phi_fp(z0))
    a00 = fp0 * phi_f0(z0) - a10*z0 - a20*z0**2
    f0 = (a00 + a10*z + a20*z**2) / phi_f0(z)
    fT = (a0T + a1T*z + a2T*z**2) / (Pp * phi_fT(z))
    return fp, f0, fT


def eval_BKs_FFs(q2, params_VA, params_T, mB=M_B0, mV=M_KST0):
    tp, tm = (mB + mV)**2, (mB - mV)**2
    t0 = tm
    rV = mV / mB
    nI = 2.0
    z = z_var(q2, tp, t0)
    z0 = z_var(0.0, tp, t0)
    ztm = 0.0
    D = lambda zv: (1.0 + rV)*(1.0 - zv) + 2.0*np.sqrt(rV)*(1.0 + zv)
    phi_g  = lambda zv: 16.0*rV**2*np.sqrt(nI/(3.0*np.pi))*(1.0+zv)**2/np.sqrt(1.0-zv)/D(zv)**4 / np.sqrt(CHI_1M)
    phi_f  = lambda zv: (4.0*rV/mB**2)*np.sqrt(nI/(3.0*np.pi))*(1.0+zv)*(1.0-zv)**1.5/D(zv)**4 / np.sqrt(CHI_1P)
    phi_F1 = lambda zv: (2.0*rV/mB**3)*np.sqrt(2.0*nI/(3.0*np.pi))*(1.0+zv)*(1.0-zv)**2.5/D(zv)**5 / np.sqrt(CHI_1P)
    phi_F2 = lambda zv: 8.0*rV**2*np.sqrt(2.0*nI/np.pi)*(1.0+zv)**2/np.sqrt(1.0-zv)/D(zv)**4 / np.sqrt(CHI_0M)
    phi_T0 = lambda zv: (2.0*rV*(1.0+rV)/mB)*np.sqrt(2.0*nI/(3.0*np.pi))*(1.0+zv)*(1.0-zv)**1.5/D(zv)**4 / np.sqrt(CHI_BB)
    phi_T1 = lambda zv: (32.0*rV**2/mB)*np.sqrt(nI/(3.0*np.pi))*(1.0+zv)**2*np.sqrt(1.0-zv)/D(zv)**5 / np.sqrt(CHI_TT)
    phi_T2 = lambda zv: (4.0*rV*(1.0-rV**2)/mB)*np.sqrt(nI/(3.0*np.pi))*(1.0+zv)*(1.0-zv)**2.5/D(zv)**5 / np.sqrt(CHI_BB)
    P0m = lambda zv: blaschke(zv, M_BS_0M, tp, t0)
    P1m = lambda zv: blaschke(zv, M_BS_1M, tp, t0)
    P1p = lambda zv: blaschke(zv, [M_BS_1P[0]], tp, t0)
    a0f, a1f, a2f, a0g, a1g, a2g, a1F1, a2F1, a1F2, a2F2 = params_VA
    a0T1, a1T1, a2T1, a1T2, a2T2, a1T0, a2T0 = params_T
    g = (a0g + a1g*z + a2g*z**2) / (P1m(z)*phi_g(z))
    f = (a0f + a1f*z + a2f*z**2) / (P1p(z)*phi_f(z))
    f_tm = a0f / (P1p(ztm)*phi_f(ztm))
    a0F1 = (mB - mV)*f_tm*P1p(ztm)*phi_F1(ztm)
    F1 = (a0F1 + a1F1*z + a2F1*z**2) / (P1p(z)*phi_F1(z))
    F1_0 = (a0F1 + a1F1*z0 + a2F1*z0**2) / (P1p(z0)*phi_F1(z0))
    a0F2 = (2.0/(mB**2 - mV**2))*F1_0*P0m(z0)*phi_F2(z0) - a1F2*z0 - a2F2*z0**2
    F2 = (a0F2 + a1F2*z + a2F2*z**2) / (P0m(z)*phi_F2(z))
    T1 = (a0T1 + a1T1*z + a2T1*z**2) / (P1m(z)*phi_T1(z))
    T1_0 = (a0T1 + a1T1*z0 + a2T1*z0**2) / (P1m(z0)*phi_T1(z0))
    a0T2 = T1_0*P1p(z0)*phi_T2(z0) - a1T2*z0 - a2T2*z0**2
    T2 = (a0T2 + a1T2*z + a2T2*z**2) / (P1p(z)*phi_T2(z))
    T2_tm = a0T2 / (P1p(ztm)*phi_T2(ztm))
    a0T0 = T2_tm*P1p(ztm)*phi_T0(ztm)
    T0 = (a0T0 + a1T0*z + a2T0*z**2) / (P1p(z)*phi_T0(z))
    V = 0.5*(mB + mV)*g
    A1 = f / (mB + mV)
    A12 = F1 / (8.0*mB*mV)
    A0 = 0.5*F2
    T23 = ((mB + mV)**2 / (4.0*mB*mV))*T0
    return V, A1, A12, A0, T1, T2, T23


XG64, WG64 = np.polynomial.legendre.leggauss(64)


def integrate_BK_WET(params=BK_MEAN, mB=M_BP, mP=M_KP):
    q2m = (mB - mP)**2
    q2 = 0.5*q2m*(XG64 + 1.0)
    dq2 = 0.5*q2m*WG64
    fp, f0, fT = eval_BK_FFs(q2, params, mB, mP)
    L = lam(mB**2, mP**2, q2)
    fac = np.sqrt(L)*q2 / ((4.0*np.pi)**3 * mB**3)
    IV = np.sum(fac * (L/(24.0*q2)) * fp**2 * dq2)
    IS = np.sum(fac * ((mB**2 - mP**2)**2 / (8.0*(MB_MS - MS_MS)**2)) * f0**2 * dq2)
    IT = np.sum(fac * (2.0*L / (3.0*(mB + mP)**2)) * fT**2 * dq2)
    return IV, IS, IT


def integrate_BKs_WET(params_VA, params_T, mB=M_B0, mV=M_KST0):
    q2m = (mB - mV)**2
    q2 = 0.5*q2m*(XG64 + 1.0)
    dq2 = 0.5*q2m*WG64
    V, A1, A12, A0, T1, T2, T23 = eval_BKs_FFs(q2, params_VA, params_T, mB, mV)
    L = lam(mB**2, mV**2, q2)
    fac = np.sqrt(L)*q2 / ((4.0*np.pi)**3 * mB**3)
    IVp = np.sum(fac * (L*V**2 / (12.0*(mB + mV)**2)) * dq2)
    IVmT = np.sum(fac * ((mB + mV)**2 * A1**2 / 12.0) * dq2)
    IVmL = np.sum(fac * (8.0*mB**2*mV**2*A12**2 / (3.0*q2)) * dq2)
    IS = np.sum(fac * (L*A0**2 / (8.0*(MB_MS + MS_MS)**2)) * dq2)
    ITT = np.sum(fac * ((4.0*L*T1**2 + 4.0*(mB**2 - mV**2)**2*T2**2) / (3.0*q2)) * dq2)
    ITL = np.sum(fac * (32.0*mB**2*mV**2*T23**2 / (3.0*(mB + mV)**2)) * dq2)
    return IVp, IVmT, IVmL, IS, ITT, ITL


def nll_barlow2(x, x0, sp, sm):
    denom = sp*sm + (sp - sm)*(x - x0)
    floor = 0.25 * min(sp, sm)**2
    return (x - x0)**2 / np.maximum(denom, floor)


def poisson_profile_nll_fast(br_grid, N_obs, b0, sb, eff0, seff, N_B):
    """Poisson + Gaussian(b, eff) profile -2lnL on a 181-point grid, PCHIP interpolated."""
    c_grid = np.linspace(br_grid[0], br_grid[-1], 181)
    c_vals = np.zeros_like(c_grid)
    for i, br in enumerate(c_grid):
        def obj(p):
            e, b = p[0], p[1]
            S = br*1e-5*N_B*e
            lam_v = S + b
            if lam_v <= 1e-9 or e <= 0.1*eff0:
                return 1e8 + 1e6*(1e-9 - lam_v)**2
            pois = 2.0*(lam_v - N_obs + (N_obs*np.log(N_obs/lam_v) if N_obs > 0 else 0.0))
            return pois + ((b - b0)/sb)**2 + ((e - eff0)/seff)**2
        S0 = br*1e-5*N_B*eff0
        b_init = max(b0, -S0 + max(N_obs, 0.5))
        res = minimize(obj, [eff0, b_init], method='Nelder-Mead',
                       options={'xatol': 1e-7, 'fatol': 1e-9, 'maxiter': 800})
        c_vals[i] = res.fun
    c_vals = c_vals - np.min(c_vals)
    interp = PchipInterpolator(c_grid, c_vals)
    vals = np.maximum(0.0, interp(br_grid))
    return vals - np.min(vals)


def summarize_nll(grid, nll):
    n0 = nll - np.min(nll)
    im = int(np.argmin(n0))
    xb = float(grid[im])
    xlo = float(grid[:im+1][int(np.argmin(np.abs(n0[:im+1] - 1.0)))])
    xhi = float(grid[im:][int(np.argmin(np.abs(n0[im:] - 1.0)))])
    mpos = grid >= 0.0
    pdf = np.exp(-0.5 * np.minimum(n0[mpos], 200.0))
    cdf = np.cumsum(pdf) / np.sum(pdf)
    ul90 = float(grid[mpos][min(int(np.searchsorted(cdf, 0.90)), int(np.sum(mpos)) - 1)])
    ul95 = float(grid[mpos][min(int(np.searchsorted(cdf, 0.95)), int(np.sum(mpos)) - 1)])
    dn0 = float(np.interp(0.0, grid, n0))
    return xb, xhi - xb, xb - xlo, ul90, ul95, float(np.sqrt(max(dn0, 0.0)))


# ==============================================================================
# PILLAR 1: CONVENTION-MATCHED, ASYMMETRIC-LIKELIHOOD WORLD COMBINATION
# ==============================================================================
print("=" * 88)
print("PILLAR 1: CONVENTION-MATCHED ASYMMETRIC-LIKELIHOOD WORLD COMBINATION (2026)")
print("=" * 88)

# DM isospin ratios (lifetime + phase-space mass differences)
iv_kp, _, _ = integrate_BK_WET(BK_MEAN, M_BP, M_KP)
iv_k0, _, _ = integrate_BK_WET(BK_MEAN, M_B0, M_K0)
ISO_K_DM = float((TAU_BP * iv_kp) / (TAU_B0 * iv_k0))

ivp_ksp, ivmt_ksp, ivml_ksp, _, _, _ = integrate_BKs_WET(BKS_LCSR_MEAN[:10], BKS_LCSR_MEAN[10:], M_BP, M_KSTP)
ivp_ks0, ivmt_ks0, ivml_ks0, _, _, _ = integrate_BKs_WET(BKS_LCSR_MEAN[:10], BKS_LCSR_MEAN[10:], M_B0, M_KST0)
ISO_KS_DM = float((TAU_BP*(ivp_ksp + ivmt_ksp + ivml_ksp)) / (TAU_B0*(ivp_ks0 + ivmt_ks0 + ivml_ks0)))
print(f"DM isospin ratios: BR(B+->K+)/BR(B0->K0) = {ISO_K_DM:.4f}, BR(B+->K*+)/BR(B0->K*0) = {ISO_KS_DM:.4f}")
assert abs(ISO_K_DM - 3.95/3.71) < 0.005

# 1A. Audit of Belle II (2311.14647 Sec. XV, Discussion) 5-point symmetrized weighted average
b2_5_v = np.array([0.20, 1.50, 2.94, 1.03, 2.30])
b2_5_e = np.array([0.75, 1.29, 1.67, 0.59, 0.68])
w5 = 1.0 / b2_5_e**2
mean_b2_audit = float(np.sum(w5 * b2_5_v) / np.sum(w5))
err_b2_audit = float(1.0 / np.sqrt(np.sum(w5)))
chi2_b2_audit = float(np.sum(((b2_5_v - mean_b2_audit) / b2_5_e)**2))
p_dof5_pub = float(1.0 - chi2.cdf(5.6, 5))
p_dof4_cor = float(1.0 - chi2.cdf(5.6, 4))
print(f"\n[Audit of Belle II 2311.14647 Sec. XV (Discussion)]:")
print(f"  Reproduced 5-pt symm avg = ({mean_b2_audit:.2f} +- {err_b2_audit:.2f}) x 10^-5, chi2 = {chi2_b2_audit:.2f} [published: (1.3+-0.4)e-5, chi2=5.6]")
print(f"  Published dof=5 -> p = {p_dof5_pub:.3f} (35%) | Correct dof=N-1=4 -> p = {p_dof4_cor:.3f} (23.1%)")
assert abs(p_dof5_pub - 0.347) < 0.005 and abs(p_dof4_cor - 0.231) < 0.005

# 1B. Polarized V-A B+ -> tau+(-> K+ nubar_tau) nu_tau cascade kinematics
E_tau = (M_BP**2 + M_TAU**2) / (2.0 * M_BP)
p_tau = (M_BP**2 - M_TAU**2) / (2.0 * M_BP)
gam_tau, bet_tau = E_tau / M_TAU, p_tau / E_tau
EK_st = (M_TAU**2 + M_KP**2) / (2.0 * M_TAU)
pK_st = (M_TAU**2 - M_KP**2) / (2.0 * M_TAU)
EK_sB03 = (M_BP**2 + M_KP**2 - 0.3*M_BP**2) / (2.0 * M_BP)
ct_cut = (EK_sB03 / gam_tau - EK_st) / (bet_tau * pK_st)
frac_tau_sB03 = 1.0 - (1.0 + ct_cut)**2 / 4.0
# BaBar 2013 subtracted B(B+->tau+nu)=1.65e-4 (PDG2012) vs SM BR_LD=0.61e-6 (Parrott et al. 2207.13371)
N_tau_bb13_old = 471e6 * (1.65e-4 * 6.96e-3) * 9.0e-4 * frac_tau_sB03
N_tau_bb13_sm  = 471e6 * 0.61e-6 * 9.0e-4 * frac_tau_sB03
dN_tau_bb13 = N_tau_bb13_old - N_tau_bb13_sm
print(f"\n[Polarized V-A tau-cascade kinematics]:")
print(f"  Fraction in BaBar 2013 0<sB<0.3 = {frac_tau_sB03:.3f}; expected tau bkg = {N_tau_bb13_old:.2f} ev ({100*N_tau_bb13_old/2.9:.1f}% of 2.9 bkg, cf. BaBar '<15%')")
print(f"  Over-subtraction shift (PDG12 1.65e-4 -> SM 0.61e-6): dN = {dN_tau_bb13:.3f} ev (dBR_BB13 = +{dN_tau_bb13/(2*F_PM_HFLAV*471e6*43.8e-5)*1e5:.3f}e-5)")
assert 0.58 < frac_tau_sB03 < 0.62 and N_tau_bb13_old / 2.9 < 0.15

# 1C. Convention-matched B+ -> K+ nunu (5 expts) & B0 -> K0 nunu (4 expts) & Isospin (9 expts)
br_K = np.linspace(-8.0, 24.0, 6401)
s_old_p = 0.500 / F_PM_HFLAV
s_old_0 = 0.500 / F_00_HFLAV
s_b2_p = 0.516 / F_PM_HFLAV

cs_b2_comb = CubicSpline(FIG16_COMB_MU * 0.497 * s_b2_p, FIG16_COMB_NLL, extrapolate=True)
nll_b2_comb = np.where(br_K <= 4.0, cs_b2_comb(br_K), cs_b2_comb(4.0) + 18.0*(br_K - 4.0)**2)
nll_b2_comb -= np.min(nll_b2_comb)

nll_bb10_kp = nll_barlow2(br_K, 0.20*s_old_p, 0.80*s_old_p, 0.70*s_old_p)
nll_bb10_kp_absw = nll_barlow2(br_K, 0.20*s_old_p/0.9, 0.80*s_old_p/0.9, 0.70*s_old_p/0.9)

nll_bb13_kp = poisson_profile_nll_fast(br_K, 6, 2.9, np.hypot(0.6, 0.1), 43.8e-5, np.hypot(0.7, 3.0)*1e-5, 2*F_PM_HFLAV*471e6)
nll_bb13_kp_tau = poisson_profile_nll_fast(br_K, 6, 2.9 - dN_tau_bb13, np.hypot(0.6, 0.1), 43.8e-5, np.hypot(0.7, 3.0)*1e-5, 2*F_PM_HFLAV*471e6)

d_b13_kp = 2*F_PM_HFLAV*772e6 * 5.68e-4 * 1e-5
nll_b13_kp = nll_barlow2(br_K, 13.3/d_b13_kp, np.sqrt(7.4**2+2.3**2+(0.12*13.3)**2)/d_b13_kp, np.sqrt(6.6**2+2.3**2+(0.12*13.3)**2)/d_b13_kp)

d_b17_kp = 2*F_PM_HFLAV*772e6 * 2.16e-3 * 1e-5
nll_b17_kp = ((br_K - 17.7/d_b17_kp) / (np.sqrt(9.1**2+3.4**2+(0.114*17.7)**2)/d_b17_kp))**2

# Neutral B0 -> K0 nunu (4 independent, zero tau-cascade), on B+ equiv scale = ISO_K_DM * BR(K0)
nll_bb10_k0 = nll_barlow2(br_K/ISO_K_DM, 1.7*s_old_0, 3.1*s_old_0, 2.1*s_old_0)
nll_bb13_k0 = poisson_profile_nll_fast(br_K/ISO_K_DM, 3, 2.9, np.hypot(0.6, 0.2), 10.3e-5, np.hypot(0.2, 1.2)*1e-5, 2*F_00_HFLAV*471e6)
d_b13_k0 = 2*F_00_HFLAV*772e6 * 0.84e-4 * 1e-5 / 2.0
nll_b13_k0 = nll_barlow2(br_K/ISO_K_DM, 1.8/d_b13_k0, np.sqrt(3.3**2+1.0**2+(0.12*1.8)**2)/d_b13_k0, np.sqrt(2.4**2+1.0**2+(0.12*1.8)**2)/d_b13_k0)
d_b17_k0 = 2*F_00_HFLAV*772e6 * 0.91e-3 * 1e-5 / 2.0
nll_b17_k0 = ((br_K/ISO_K_DM - 0.6/d_b17_k0) / (np.sqrt(4.2**2+1.4**2+(0.115*0.6)**2)/d_b17_k0))**2

nll_kp_5 = nll_bb10_kp + nll_bb13_kp + nll_b13_kp + nll_b17_kp + nll_b2_comb
nll_kp_5_adj = nll_bb10_kp_absw + nll_bb13_kp_tau + nll_b13_kp + nll_b17_kp + nll_b2_comb
nll_kp_pre = nll_bb10_kp + nll_bb13_kp + nll_b13_kp + nll_b17_kp
nll_k0_4 = nll_bb10_k0 + nll_bb13_k0 + nll_b13_k0 + nll_b17_k0
nll_K_9 = nll_kp_5 + nll_k0_4
nll_K_9_adj = nll_kp_5_adj + nll_k0_4

print("\n[Convention-matched B -> K nunu world averages (x10^-5, HFLAV f+-=0.5127)]:")
for nm, arr in [
    ("Belle II 2024 (Fig 16 curve)",     nll_b2_comb),
    ("Pre-Belle II B+->K+ (4 expts)",    nll_kp_pre),
    ("World B+->K+ (5 expts, base)",     nll_kp_5),
    ("World B+->K+ (5 expts,+ABSW+tau)", nll_kp_5_adj),
    ("World B0->K0 (4 expts, B0 scale)", nll_k0_4),
    ("World B->K isospin (9 expts)",     nll_K_9),
    ("World B->K isospin (+ABSW+tau)",   nll_K_9_adj),
]:
    g = br_K / ISO_K_DM if "B0 scale" in nm else br_K
    xb, sp, sm, u90, u95, z0 = summarize_nll(g, arr)
    print(f"  {nm:34s}: {xb:+.3f} +{sp:.3f}/-{sm:.3f} | 90%<{u90:.2f} | 95%<{u95:.2f} | Z0={z0:.2f}sigma")

chi2_kp5 = float(np.min(nll_kp_5))
chi2_kp5a = float(np.min(nll_kp_5_adj))
chi2_K9 = float(np.min(nll_K_9))
print(f"  Compatibility: 5-expt K+ chi2/dof = {chi2_kp5:.2f}/4 (p={1-chi2.cdf(chi2_kp5,4):.3f}) | +ABSW+tau: {chi2_kp5a:.2f}/4 (p={1-chi2.cdf(chi2_kp5a,4):.3f})")
print(f"  Compatibility: 9-expt isospin K chi2/dof = {chi2_K9:.2f}/8 (p={1-chi2.cdf(chi2_K9,8):.3f})")

SM_BENCH = [
    ("Parrott/HPQCD 2023 (2207.13371)",      0.497, 0.037),
    ("Becirevic 2023 excl Vcb (2301.06990)", 0.444, 0.030),
    ("Becirevic 2023 incl Vcb (2301.06990)", 0.494, 0.027),
    ("Ciuchini DM 2026 (2607.03531)",        0.395, 0.014),
]
print("\n[SM tension of convention-matched world averages]:")
for lbl, nll_a in [("Belle II only (2311.14647)", nll_b2_comb),
                   ("World B+->K+ (5 expts)", nll_kp_5),
                   ("World B->K isospin (9 expts)", nll_K_9)]:
    n0 = nll_a - np.min(nll_a)
    xb, sp, sm, _, _, _ = summarize_nll(br_K, n0)
    print(f"  {lbl}:")
    for sname, sv, se in SM_BENCH:
        dn = float(np.min(n0 + ((br_K - sv) / se)**2))
        print(f"    vs {sname:36s}: R_K = {xb/sv:.2f} +{sp/sv:.2f}/-{sm/sv:.2f}, tension = {np.sqrt(max(dn,0)):.2f}sigma (Delta chi2 = {dn:.2f})")

# 1D. World B -> K* nunu combination including Belle II 2026 MR2 (2511.10980)
br_Ks = np.linspace(-12.0, 20.0, 6401)
iso_avg_Ks = F_PM_HFLAV * ISO_KS_DM + F_00_HFLAV

nll_bb13_ks0 = (poisson_profile_nll_fast(br_Ks, 7, 7.0, np.hypot(0.9, 0.5), 12.2e-5, np.hypot(0.3, 1.4)*1e-5, 2*F_00_HFLAV*471e6) +
                poisson_profile_nll_fast(br_Ks, 2, 0.7, 0.3, 1.2e-5, np.hypot(0.1, 0.1)*1e-5, 2*F_00_HFLAV*471e6))
nll_bb13_ksp = (poisson_profile_nll_fast(br_Ks*ISO_KS_DM, 3, 2.3, np.hypot(0.5, 0.1), 4.9e-5, np.hypot(0.2, 0.4)*1e-5, 2*F_PM_HFLAV*471e6) +
                poisson_profile_nll_fast(br_Ks*ISO_KS_DM, 3, 2.0, np.hypot(0.5, 0.1), 6.0e-5, np.hypot(0.2, 0.5)*1e-5, 2*F_PM_HFLAV*471e6))
d_b13_ks0 = 2*F_00_HFLAV*772e6 * 1.44e-4 * 1e-5
nll_b13_ks0 = nll_barlow2(br_Ks, -2.3/d_b13_ks0, np.hypot(10.2, 0.9)/d_b13_ks0, np.hypot(3.5, 0.9)/d_b13_ks0)
d_b13_ksp = 2*F_PM_HFLAV*772e6 * 1.47e-4 * 1e-5
nll_b13_ksp = nll_barlow2(br_Ks*ISO_KS_DM, -1.7/d_b13_ksp, np.hypot(1.7, 1.5)/d_b13_ksp, np.hypot(1.1, 1.5)/d_b13_ksp)
d_b17_ks0 = 2*F_00_HFLAV*772e6 * 0.51e-3 * 1e-5
nll_b17_ks0 = ((br_Ks - (-2.0/d_b17_ks0)) / (np.hypot(3.6, 1.8)/d_b17_ks0))**2
d_b17_ksp = 2*F_PM_HFLAV*772e6 * 0.57e-3 * 1e-5
nll_b17_ksp = ((br_Ks*ISO_KS_DM - 16.2/d_b17_ksp) / (np.sqrt(7.4**2+1.8**2+(0.12*16.2)**2)/d_b17_ksp))**2
nll_b2_26_mr2 = nll_barlow2(br_Ks * iso_avg_Ks, 3.5, np.hypot(2.7, 3.1), np.hypot(2.5, 2.6))

nll_ks_pre26 = nll_bb13_ks0 + nll_bb13_ksp + nll_b13_ks0 + nll_b13_ksp + nll_b17_ks0 + nll_b17_ksp
nll_ks_all7 = nll_ks_pre26 + nll_b2_26_mr2

xks_pre, spks_pre, smks_pre, ul90_pre, ul95_pre, _ = summarize_nll(br_Ks, nll_ks_pre26)
xks_all, spks_all, smks_all, ul90_ks, ul95_ks, _ = summarize_nll(br_Ks, nll_ks_all7)
chi2_ks7 = float(np.min(nll_ks_all7))
print("\n[World B -> K* nunu combination (B0 -> K*0 equiv, x10^-5)]:")
print(f"  Pre-2026 (6 independent modes):       {xks_pre:+.3f} +{spks_pre:.3f}/-{smks_pre:.3f} | 90%<{ul90_pre:.2f} | 95%<{ul95_pre:.2f}")
print(f"  WORLD + Belle II 2026 MR2 (7 modes):  {xks_all:+.3f} +{spks_all:.3f}/-{smks_all:.3f} | 90%<{ul90_ks:.2f} | 95%<{ul95_ks:.2f} | chi2/dof={chi2_ks7:.2f}/6 (p={1-chi2.cdf(chi2_ks7,6):.3f})")
print(f"  Charged equiv B+ -> K*+ nunu:         {xks_all*ISO_KS_DM:+.3f} +{spks_all*ISO_KS_DM:.3f}/-{smks_all*ISO_KS_DM:.3f} | 90%<{ul90_ks*ISO_KS_DM:.2f} | 95%<{ul95_ks*ISO_KS_DM:.2f}")
print(f"  vs SM B0->K*0 (0.89+-0.07 x10^-5):    R_K* = {xks_all/0.89:.2f} +{spks_all/0.89:.2f}/-{smks_all/0.89:.2f} | 90% R_K*<{ul90_ks/0.89:.2f} | 95% R_K*<{ul95_ks/0.89:.2f}")

xK5, spK5, smK5, _, _, z0K5 = summarize_nll(br_K, nll_kp_5)
xK9, spK9, smK9, _, _, z0K9 = summarize_nll(br_K, nll_K_9)
assert 1.35 < xK5 < 1.45 and 3.9 < z0K5 < 4.1
assert 1.28 < xK9 < 1.38 and 3.9 < z0K9 < 4.1
assert 1.55 < ul90_ks < 1.75 and 1.80 < ul95_ks < 2.05


# ==============================================================================
# PILLAR 2: CHIRALITY NO-CANCELLATION & DATASET-BY-DATASET WET BOUNDS
# ==============================================================================
print("\n" + "=" * 88)
print("PILLAR 2: CHIRALITY NO-CANCELLATION & DATASET-BY-DATASET WET TENSOR/SCALAR/VECTOR BOUNDS")
print("=" * 88)

# 2A. 4D Clifford-algebra identity: (sigma^{mu nu} P_L) otimes (sigma_{mu nu} P_R) == 0 identically
I2 = np.eye(2, dtype=complex)
Z2 = np.zeros((2, 2), dtype=complex)
sx = np.array([[0, 1], [1, 0]], dtype=complex)
sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
sz = np.array([[1, 0], [0, -1]], dtype=complex)
g0 = np.block([[Z2, I2], [I2, Z2]])
g1 = np.block([[Z2, sx], [-sx, Z2]])
g2 = np.block([[Z2, sy], [-sy, Z2]])
g3 = np.block([[Z2, sz], [-sz, Z2]])
gam = [g0, g1, g2, g3]
eta = np.diag([1.0, -1.0, -1.0, -1.0])
g5 = 1j * g0 @ g1 @ g2 @ g3
PL = 0.5 * (np.eye(4) - g5)
PR = 0.5 * (np.eye(4) + g5)
sig = [[0.5j * (gam[mu] @ gam[nu] - gam[nu] @ gam[mu]) for nu in range(4)] for mu in range(4)]
T_LR = np.zeros((16, 16), dtype=complex)
T_LL = np.zeros((16, 16), dtype=complex)
for mu in range(4):
    for nu in range(4):
        sgn = eta[mu, mu] * eta[nu, nu]
        T_LR += sgn * np.kron(sig[mu][nu] @ PL, sig[mu][nu] @ PR)
        T_LL += sgn * np.kron(sig[mu][nu] @ PL, sig[mu][nu] @ PL)
max_LR = float(np.max(np.abs(T_LR)))
max_LL = float(np.max(np.abs(T_LL)))
print(f"[4D Clifford identity]: max|(sigma^mn P_L) x (sigma_mn P_R)| = {max_LR:.2e} (identically 0), vs LL = {max_LL:.1f}")
assert max_LR < 1e-14 and max_LL > 1.0

# 2B. Verify PD of all 4 Ciuchini (2607.03531) BGL correlation matrices + MC propagation
for nm, C in [("BK", BK_CORR), ("BKs_LQCD_VA", BKS_LQCD_VA_CORR), ("BKs_LQCD_T", BKS_LQCD_T_CORR), ("BKs_LCSR", BKS_LCSR_CORR)]:
    ev = np.linalg.eigvalsh(C)
    assert ev[0] > 0.0, f"{nm} not strictly PD!"

rng = np.random.default_rng(2026)
N_MC = 4000


def sample_mv(mean, cov, n):
    vals, vecs = np.linalg.eigh(cov)
    L = vecs @ np.diag(np.sqrt(np.maximum(vals, 0.0)))
    return mean[None, :] + (rng.standard_normal((n, len(mean))) @ L.T)


d_BK = sample_mv(BK_MEAN, BK_COV, N_MC)
d_LCSR = sample_mv(BKS_LCSR_MEAN, BKS_LCSR_COV, N_MC)
d_LQCD_VA = sample_mv(BKS_LQCD_VA_MEAN, BKS_LQCD_VA_COV, N_MC)
d_LQCD_T = sample_mv(BKS_LQCD_T_MEAN, BKS_LQCD_T_COV, N_MC)

BK_IV, BK_IS, BK_IT = np.zeros(N_MC), np.zeros(N_MC), np.zeros(N_MC)
LCSR_Vp, LCSR_VmT, LCSR_VmL, LCSR_S, LCSR_TT, LCSR_TL = [np.zeros(N_MC) for _ in range(6)]
LQCD_Vp, LQCD_VmT, LQCD_VmL, LQCD_S, LQCD_TT, LQCD_TL = [np.zeros(N_MC) for _ in range(6)]

for i in range(N_MC):
    BK_IV[i], BK_IS[i], BK_IT[i] = integrate_BK_WET(d_BK[i])
    LCSR_Vp[i], LCSR_VmT[i], LCSR_VmL[i], LCSR_S[i], LCSR_TT[i], LCSR_TL[i] = integrate_BKs_WET(d_LCSR[i, :10], d_LCSR[i, 10:])
    LQCD_Vp[i], LQCD_VmT[i], LQCD_VmL[i], LQCD_S[i], LQCD_TT[i], LQCD_TL[i] = integrate_BKs_WET(d_LQCD_VA[i], d_LQCD_T[i])

LCSR_IT = LCSR_TT + LCSR_TL
LQCD_IT = LQCD_TT + LQCD_TL
LCSR_IV = LCSR_Vp + LCSR_VmT + LCSR_VmL
LQCD_IV = LQCD_Vp + LQCD_VmT + LQCD_VmL

pref_C_Bp = 3.0 * TAU_BP * (4.0*GF/np.sqrt(2.0) * ALPHA_0/(2.0*np.pi))**2 * 0.04105**2
pref_C_B0 = 3.0 * TAU_B0 * (4.0*GF/np.sqrt(2.0) * ALPHA_0/(2.0*np.pi))**2 * 0.04105**2
sm_Kp_C = pref_C_Bp * BK_IV * 6.32**2
sm_Ks_lcsr_C = pref_C_B0 * LCSR_IV * 6.32**2
sm_Ks_lqcd_C = pref_C_B0 * LQCD_IV * 6.32**2
print(f"\n[Validation vs Ciuchini 2607.03531 Table I]:")
print(f"  BR_SM(B+->K+)  = ({np.mean(sm_Kp_C)*1e6:.2f} +- {np.std(sm_Kp_C)*1e6:.2f}) x 10^-6  [Table I: 3.95 +- 0.14]")
print(f"  BR_SM(B0->K*0) = ({np.mean(sm_Ks_lcsr_C)*1e6:.2f} +- {np.std(sm_Ks_lcsr_C)*1e6:.2f}) x 10^-6 [LQCD+LCSR, Table I: 8.9 +- 0.7]")
print(f"  BR_SM(B0->K*0) = ({np.mean(sm_Ks_lqcd_C)*1e6:.2f} +- {np.std(sm_Ks_lqcd_C)*1e6:.2f}) x 10^-6 [LQCD only, Table I: 9.3 +- 1.7]")
assert abs(np.mean(sm_Kp_C)*1e6 - 3.95) < 0.05

R_T_LCSR = (TAU_B0 * LCSR_IT) / (TAU_BP * BK_IT)
R_T_LQCD = (TAU_B0 * LQCD_IT) / (TAU_BP * BK_IT)
f_plus_LCSR = float(np.mean(LCSR_Vp / LCSR_IV))
F_L_SM_LCSR = float(np.mean(LCSR_VmL / LCSR_IV))
print(f"\n[Normalization-independent hadronic tensor ratio R_T = BR_T(B0->K*0) / BR_T(B+->K+)]:")
print(f"  LQCD+LCSR DM: R_T = {np.mean(R_T_LCSR):.2f} +- {np.std(R_T_LCSR):.2f}  (5th-95th pct: [{np.percentile(R_T_LCSR,5):.2f}, {np.percentile(R_T_LCSR,95):.2f}])")
print(f"  LQCD DM only: R_T = {np.mean(R_T_LQCD):.2f} +- {np.std(R_T_LQCD):.2f}  (5th-95th pct: [{np.percentile(R_T_LQCD,5):.2f}, {np.percentile(R_T_LQCD,95):.2f}])")
print(f"  Vector parameters (LQCD+LCSR DM): f_+^vec = {f_plus_LCSR:.4f}, F_L^SM(K*) = {F_L_SM_LCSR:.4f}")
assert 13.0 < np.mean(R_T_LCSR) < 14.8 and np.percentile(R_T_LCSR, 5) > 11.0

# 2C. Dataset 1: World B -> K* nunu (ONLY dataset excluding the ENTIRE 68% HDI [2.3, 9.6])
pref_B2_Bp = 3.0 * TAU_BP * (4.0*GF/np.sqrt(2.0) * ALPHA_0/(2.0*np.pi))**2 * 0.0415**2
pref_B2_B0 = 3.0 * TAU_B0 * (4.0*GF/np.sqrt(2.0) * ALPHA_0/(2.0*np.pi))**2 * 0.0415**2
cT_B0_LCSR_eos = 4.6019e-7 * R_T_LCSR
cT_B0_LQCD_eos = 4.6019e-7 * R_T_LQCD

brK_mode_eos = 1.1023e-7 * 11.3**2 + 4.6019e-7 * 8.2**2
brKs_mode_lcsr = cT_B0_LCSR_eos * 8.2**2
brKs_mode_lqcd = cT_B0_LQCD_eos * 8.2**2
brKs_hdi_lcsr  = cT_B0_LCSR_eos * 2.3**2
brKs_hdi_lqcd  = cT_B0_LQCD_eos * 2.3**2

print(f"\n[DATASET 1: World B -> K* nunu (7 modes incl. Belle II 2026 MR2) — ONLY dataset excluding ALL of [2.3, 9.6]]:")
print(f"  Belle II EOS prediction for B+->K+ at mode (11.3, 0, 8.2): BR_V={1.1023e-7*11.3**2*1e5:.2f}e-5, BR_T={4.6019e-7*8.2**2*1e5:.2f}e-5, Total={brK_mode_eos*1e5:.2f}e-5")
print(f"  BR_T(B0->K*0) at |C_TL|=8.2: ({np.mean(brKs_mode_lcsr)*1e4:.2f} +- {np.std(brKs_mode_lcsr)*1e4:.2f}) x 10^-4 [LQCD+LCSR] | ({np.mean(brKs_mode_lqcd)*1e4:.2f} +- {np.std(brKs_mode_lqcd)*1e4:.2f}) x 10^-4 [LQCD]")
print(f"    -> {np.mean(brKs_mode_lcsr)/(ul95_ks*1e-5):.1f}x [LQCD+LCSR] ({np.mean(brKs_mode_lqcd)/(ul95_ks*1e-5):.1f}x [LQCD]) above World 95% CL (<{ul95_ks:.2f}e-5), {np.mean(brKs_mode_lcsr)/1.8e-5:.1f}x above Belle 2017 (<1.8e-5), {np.mean(brKs_mode_lcsr)/9.3e-5:.1f}x above Belle II 2026 MR2 (<9.3e-5)")
print(f"  BR_T(B0->K*0) at |C_TL|=2.3 (68% HDI lower edge): ({np.mean(brKs_hdi_lcsr)*1e5:.2f} +- {np.std(brKs_hdi_lcsr)*1e5:.2f}) x 10^-5 [LQCD+LCSR] | ({np.mean(brKs_hdi_lqcd)*1e5:.2f} +- {np.std(brKs_hdi_lqcd)*1e5:.2f}) x 10^-5 [LQCD]")

ct_g = np.linspace(0.0, 5.0, 2001)
nll_ks_interp = CubicSpline(br_Ks, nll_ks_all7 - np.min(nll_ks_all7))
br_v_floor_rk = f_plus_LCSR * (xK9 / 0.497) * 0.89
CT_BOUNDS_KS = {}
for fl_lbl, fl_val in [("Zero floor (C_V=C_S=0)", 0.0),
                       ("World-K vector floor", br_v_floor_rk),
                       ("SM vector baseline (0.89e-5)", 0.89)]:
    for ff_lbl, cT_mc in [("LQCD+LCSR DM", cT_B0_LCSR_eos), ("LQCD only DM", cT_B0_LQCD_eos)]:
        # Marginalize over ALL N_MC=4000 correlated DM form-factor draws (chunked for low memory)
        like_mc = np.zeros_like(ct_g)
        for k0 in range(0, N_MC, 1000):
            pred_1e5 = fl_val + np.outer(ct_g**2, cT_mc[k0:k0+1000] * 1e5)
            like_mc += np.sum(np.exp(-0.5 * np.clip(nll_ks_interp(pred_1e5), 0.0, 200.0)), axis=1)
        like_mc /= N_MC
        cdf_ct = np.cumsum(like_mc) / np.sum(like_mc)
        dnll_ct = -2.0 * np.log(np.maximum(like_mc / np.max(like_mc), 1e-300))
        i_min_ct = int(np.argmin(dnll_ct))
        ct_90_freq = float(np.interp(2.706, dnll_ct[i_min_ct:], ct_g[i_min_ct:]))
        ct_95_freq = float(np.interp(3.841, dnll_ct[i_min_ct:], ct_g[i_min_ct:]))
        ct_95_bayes = float(np.interp(0.95, cdf_ct, ct_g))
        dnll_23 = float(np.interp(2.3, ct_g, dnll_ct))
        print(f"  World K* |C_TL| [{fl_lbl:28s} | {ff_lbl:12s}]: <{ct_90_freq:.2f} (90%), <{ct_95_freq:.2f} (95% prof), <{ct_95_bayes:.2f} (95% Bayes) | d(-2lnL)@2.3={dnll_23:+.2f} ({np.sqrt(max(dnll_23,0)):.2f}sigma)")
        CT_BOUNDS_KS[(fl_lbl, ff_lbl)] = (ct_90_freq, ct_95_freq, dnll_23)

assert CT_BOUNDS_KS[("Zero floor (C_V=C_S=0)", "LQCD+LCSR DM")][1] < 1.90
assert CT_BOUNDS_KS[("World-K vector floor", "LQCD+LCSR DM")][1] < 1.70
assert CT_BOUNDS_KS[("Zero floor (C_V=C_S=0)", "LQCD only DM")][1] < 2.10  # < 2.3 (rules out entire [2.3, 9.6])

# 2D. Dataset 2: Model-independent BaBar 2013 s_B-binned B -> K* (12 bins; excludes 8.2, ALLOWS [2.3, 3.77])
def asym_chi2(pred, data):
    val, ehi, elo = data[:, 2], data[:, 3], data[:, 4]
    return float(np.sum(((pred - val) / np.where(pred >= val, ehi, elo))**2))


bb13_ks0_m = BABAR13_KS0_SB.copy(); bb13_ks0_m[:, 2:] *= s_old_0
bb13_ksp_m = BABAR13_KSP_SB.copy(); bb13_ksp_m[:, 2:] *= s_old_p


def ks_sB_bin(s1, s2, mB, mV, pref):
    q1 = max(1e-4, s1*mB**2); q2 = min((mB - mV)**2 - 1e-4, s2*mB**2)
    if q2 <= q1:
        return 0.0, 0.0
    qg = np.linspace(q1, q2, 80)
    V, A1, A12, A0, T1, T2, T23 = eval_BKs_FFs(qg, BKS_LCSR_MEAN[:10], BKS_LCSR_MEAN[10:], mB, mV)
    L = lam(mB**2, mV**2, qg)
    fac = pref * np.sqrt(L) * qg / ((4.0*np.pi)**3 * mB**3)
    dV = fac * (L*V**2/(12*(mB+mV)**2) + (mB+mV)**2*A1**2/12 + 8*mB**2*mV**2*A12**2/(3*qg))
    dT = fac * (32*mB**2*mV**2*T23**2/(3*(mB+mV)**2) + (4*L*T1**2 + 4*(mB**2-mV**2)**2*T2**2)/(3*qg))
    return float(np.trapezoid(dV, qg)*1e5), float(np.trapezoid(dT, qg)*1e5)


ks0_V_b = np.array([ks_sB_bin(r[0], r[1], M_B0, M_KST0, pref_B2_B0)[0] for r in bb13_ks0_m])
ks0_T_b = np.array([ks_sB_bin(r[0], r[1], M_B0, M_KST0, pref_B2_B0)[1] for r in bb13_ks0_m])
ksp_V_b = np.array([ks_sB_bin(r[0], r[1], M_BP, M_KSTP, pref_B2_Bp)[0] for r in bb13_ksp_m])
ksp_T_b = np.array([ks_sB_bin(r[0], r[1], M_BP, M_KSTP, pref_B2_Bp)[1] for r in bb13_ksp_m])
c2_bbks_sm = asym_chi2(ks0_V_b*6.6**2, bb13_ks0_m) + asym_chi2(ksp_V_b*6.6**2, bb13_ksp_m)
c2_bbks_mode = asym_chi2(ks0_T_b*8.2**2, bb13_ks0_m) + asym_chi2(ksp_T_b*8.2**2, bb13_ksp_m)
ct_s = np.linspace(0.0, 10.0, 1001)
c2_bbks_sc = np.array([asym_chi2(ks0_T_b*c**2, bb13_ks0_m) + asym_chi2(ksp_T_b*c**2, bb13_ksp_m) for c in ct_s])
c2_bbks_sc_rel = c2_bbks_sc - np.min(c2_bbks_sc)
c2_bbks_smv = np.array([asym_chi2(ks0_V_b*6.6**2 + ks0_T_b*c**2, bb13_ks0_m) + asym_chi2(ksp_V_b*6.6**2 + ksp_T_b*c**2, bb13_ksp_m) for c in ct_s])
c2_bbks_smv_rel = c2_bbks_smv - np.min(c2_bbks_smv)
ct_bbks_90 = float(ct_s[np.searchsorted(c2_bbks_sc_rel, 2.706)])
ct_bbks_95 = float(ct_s[np.searchsorted(c2_bbks_sc_rel, 3.841)])
ct_bbks_smv_95 = float(ct_s[np.searchsorted(c2_bbks_smv_rel, 3.841)])
print(f"\n[DATASET 2: BaBar 2013 model-independent s_B-binned B->K* (12 bins) — excludes mode 8.2, ALLOWS [2.3, {ct_bbks_95:.2f}]]:")
print(f"  Zero vector floor: 90% CL |C_TL|<{ct_bbks_90:.2f}, 95% CL |C_TL|<{ct_bbks_95:.2f} (SM V floor 95%<{ct_bbks_smv_95:.2f})")
print(f"  dchi2 vs best fit: at |C_TL|=2.3 -> {c2_bbks_sc_rel[230]:+.2f} (allowed); at |C_TL|=8.2 -> {c2_bbks_sc_rel[820]:+.1f} (vs SM: {c2_bbks_mode-c2_bbks_sm:+.1f}, {np.sqrt(c2_bbks_mode-c2_bbks_sm):.1f}sigma)")
assert c2_bbks_mode - c2_bbks_sm > 100.0 and 3.6 < ct_bbks_95 < 3.9 and c2_bbks_sc_rel[230] < 1.0

# 2E. Dataset 3: Form-factor-independent inclusive B -> Xs nunu (Belle II 2026 PRL <3.3e-4 at 90% CL + Fael 2512.19138)
q2m_xs = (MB_1S - MS_MS)**2
q2_xs = 0.5*q2m_xs*(XG64 + 1.0); dq2_xs = 0.5*q2m_xs*WG64
L_xs = lam(MB_1S**2, MS_MS**2, q2_xs)
fac_xs = np.sqrt(L_xs) / (768.0*np.pi**3 * MB_1S)
IV_xs = float(np.sum(fac_xs * (3*q2_xs/MB_1S**2*(MB_1S**2+MS_MS**2-q2_xs) + L_xs/MB_1S**2) * dq2_xs))
IS_xs = float(np.sum(fac_xs * (3*q2_xs/MB_1S**2*(MB_1S**2+MS_MS**2-q2_xs)) * dq2_xs))
IT_xs = float(np.sum(fac_xs * 16.0*(3*q2_xs/MB_1S**2*(MB_1S**2+MS_MS**2-q2_xs) + 2*L_xs/MB_1S**2) * dq2_xs))
r_TV_xs = IT_xs / IV_xs
brXs_SM = 3.485e-5  # Fael et al. (2512.19138) N3LO+HQE isospin avg (3.485 +- 0.106)e-5
brXs_T_mode = brXs_SM * r_TV_xs * (8.2 / 6.6)**2
brXs_T_23   = brXs_SM * r_TV_xs * (2.3 / 6.6)**2
ct_xs_90_K1 = 6.6 * np.sqrt(3.3e-4 / (brXs_SM * r_TV_xs))
ct_xs_90_K07 = 6.6 * np.sqrt(3.3e-4 / (0.7 * brXs_SM * r_TV_xs))
ct_xs_90_sm_K1 = 6.6 * np.sqrt((3.3e-4 - brXs_SM) / (brXs_SM * r_TV_xs))
ct_xs_90_sm_K07 = 6.6 * np.sqrt((3.3e-4 - brXs_SM) / (0.7 * brXs_SM * r_TV_xs))
print(f"\n[DATASET 3: Form-factor-independent inclusive B -> Xs nunu (Belle II 2026 PRL <3.3e-4 90% CL) — excludes mode 8.2, ALLOWS [2.3, {ct_xs_90_K1:.2f}]]:")
print(f"  LO partonic ratios: I_T/I_V = {r_TV_xs:.4f}, I_S/I_V = {IS_xs/IV_xs:.4f}")
print(f"  BR_T(B->Xs) at |C_TL|=8.2: {brXs_T_mode*1e3:.2f}e-3 (K=1.0, {brXs_T_mode/3.3e-4:.1f}x UL) | {0.7*brXs_T_mode*1e3:.2f}e-3 (K=0.7, {0.7*brXs_T_mode/3.3e-4:.1f}x UL)")
print(f"  BR_T(B->Xs) at |C_TL|=2.3: {brXs_T_23*1e4:.2f}e-4 (K=1.0) | {0.7*brXs_T_23*1e4:.2f}e-4 (K=0.7)  [both < 3.3e-4 UL, allowed!]")
print(f"  90% CL bound (zero floor): |C_TL| < {ct_xs_90_K1:.2f} (K=1.0), < {ct_xs_90_K07:.2f} (K=0.7) | (SM V floor: < {ct_xs_90_sm_K1:.2f}, < {ct_xs_90_sm_K07:.2f})")
assert abs(r_TV_xs - 24.0) < 0.05 and brXs_T_mode > 1.2e-3 and 4.1 < ct_xs_90_K1 < 4.2 and brXs_T_23 < 3.3e-4

# 2F. Dataset 4: Same-channel BaBar K+ alone (BaBar 2013 8-bin s_B + BaBar 2010 high-s_B; excludes 8.2, ALLOWS [2.3, 7.47])
bb13_kp_m = BABAR13_KP_SB.copy(); bb13_kp_m[:, 2:] *= s_old_p
q2_500 = np.linspace(0.01, (M_BP - M_KP)**2 - 0.01, 500)
dq2_500 = q2_500[1] - q2_500[0]
fp_500, f0_500, fT_500 = eval_BK_FFs(q2_500)
L_500 = lam(M_BP**2, M_KP**2, q2_500)
dBR_V_u = L_500**1.5 * fp_500**2; dBR_V_u /= np.sum(dBR_V_u * dq2_500)
dBR_S_u = np.sqrt(L_500) * q2_500 * f0_500**2; dBR_S_u /= np.sum(dBR_S_u * dq2_500)
dBR_T_u = L_500**1.5 * q2_500 * fT_500**2; dBR_T_u /= np.sum(dBR_T_u * dq2_500)
q2_T_peak = float(q2_500[int(np.argmax(dBR_T_u))])
print(f"\n[Tensor spectrum peak (DM BGL FFs)]: q^2_peak = {q2_T_peak:.2f} GeV^2")
bV_8 = np.array([1.1023e-2 * np.sum(dBR_V_u[(q2_500>=r[0]*M_BP**2)&(q2_500<r[1]*M_BP**2)]*dq2_500) for r in bb13_kp_m])
bS_8 = np.array([3.1482e-2 * np.sum(dBR_S_u[(q2_500>=r[0]*M_BP**2)&(q2_500<r[1]*M_BP**2)]*dq2_500) for r in bb13_kp_m])
bT_8 = np.array([4.6019e-2 * np.sum(dBR_T_u[(q2_500>=r[0]*M_BP**2)&(q2_500<r[1]*M_BP**2)]*dq2_500) for r in bb13_kp_m])

cs_scan = np.linspace(0.0, 16.0, 321)
c2_cs_bb = np.array([
    minimize_scalar(
        lambda cv: asym_chi2(bV_8*cv**2 + bS_8*cs**2, bb13_kp_m) +
                   ((np.sum(bV_8[4:]*cv**2 + bS_8[4:]*cs**2) - (-1.8*s_old_p))/(3.8*s_old_p))**2,
        bounds=(0.0, 16.0), method='bounded').fun
    for cs in cs_scan
])
c2_cs_bb -= np.min(c2_cs_bb)
i_cs0 = int(np.argmin(c2_cs_bb))
cs_bb_90 = float(np.interp(2.706, c2_cs_bb[i_cs0:], cs_scan[i_cs0:]))
cs_bb_95 = float(np.interp(3.841, c2_cs_bb[i_cs0:], cs_scan[i_cs0:]))

ct_scan_kp = np.linspace(0.0, 10.0, 201)
c2_ct_bb = np.array([
    minimize_scalar(
        lambda cv: asym_chi2(bV_8*cv**2 + bT_8*ct**2, bb13_kp_m) +
                   ((np.sum(bV_8[4:]*cv**2 + bT_8[4:]*ct**2) - (-1.8*s_old_p))/(3.8*s_old_p))**2,
        bounds=(0.0, 16.0), method='bounded').fun
    for ct in ct_scan_kp
])
c2_ct_bb -= np.min(c2_ct_bb)
i_ct0 = int(np.argmin(c2_ct_bb))
ct_bb_90 = float(np.interp(2.706, c2_ct_bb[i_ct0:], ct_scan_kp[i_ct0:]))
ct_bb_95 = float(np.interp(3.841, c2_ct_bb[i_ct0:], ct_scan_kp[i_ct0:]))
dchi2_bbkp_23 = float(np.interp(2.3, ct_scan_kp, c2_ct_bb))
dchi2_bbkp_82 = float(np.interp(8.2, ct_scan_kp, c2_ct_bb))
print(f"\n[DATASET 4: Same-channel BaBar K+ alone (BaBar13 8-bin s_B + BaBar10 high-s_B) — excludes mode 8.2, ALLOWS [2.3, {ct_bb_95:.2f}]]:")
print(f"  |C_SL+C_SR| bound (profiling C_V>=0): <{cs_bb_90:.2f} (90% CL), <{cs_bb_95:.2f} (95% CL)  [vs Belle II 2507.12393 95% HDI: 15.4]")
print(f"  |C_TL|      bound (profiling C_V>=0): <{ct_bb_90:.2f} (90% CL), <{ct_bb_95:.2f} (95% CL)  | dchi2@2.3={dchi2_bbkp_23:+.2f} (allowed), dchi2@8.2={dchi2_bbkp_82:+.2f} ({np.sqrt(dchi2_bbkp_82):.2f}sigma)")
assert cs_bb_95 < 10.5 and 7.3 < ct_bb_95 < 7.7 and dchi2_bbkp_23 < 1.0

# 2G. Global (C_VL, C_VR) Vector Fit using Pillar 1 world K + world K* + Belle II 2026 Xs
f_VTp = float(np.mean(LCSR_Vp / LCSR_IV))
f_VTm = float(np.mean(LCSR_VmT / LCSR_IV))
f_VL  = float(np.mean(LCSR_VmL / LCSR_IV))
print(f"\n[Global WET Vector Fit (C_VL, C_VR) using Pillar 1 world K + world K* + Belle II 2026 Xs]:")
for lbl_v, brK_sm, eK_sm, brKs_sm, eKs_sm, csm in [
    ("HPQCD/Becirevic (4.97+-0.37, 9.05+-1.37)", 0.497, 0.037, 0.905, 0.137, 6.60),
    ("Ciuchini LQCD+LCSR DM (3.95+-0.14, 8.9+-0.7)", 0.395, 0.014, 0.890, 0.070, 6.32),
]:
    def c2_vec(cL, cR):
        rK = ((cL + cR)/csm)**2
        rKs = f_VTp*((cL + cR)/csm)**2 + (1.0 - f_VTp)*((cL - cR)/csm)**2
        rXs = (cL**2 + cR**2)/(csm**2)
        pK, sK = rK*brK_sm, np.hypot(0.5*(spK9+smK9), rK*eK_sm)
        pKs, sKs = rKs*brKs_sm, np.hypot(0.5*(spks_all+smks_all), rKs*eKs_sm)
        return ((pK - xK9)/sK)**2 + ((pKs - xks_all)/sKs)**2 + ((rXs*3.485 - 8.8)/14.4)**2
    c2_sm = c2_vec(csm, 0.0)
    r_lh = minimize(lambda x: c2_vec(x[0], 0.0), [1.4*csm], method='Nelder-Mead')
    r_2d = minimize(lambda x: c2_vec(x[0], x[1]), [1.05*csm, 0.65*csm], method='Nelder-Mead')
    # Canonicalize to SM-connected branch (C_VL >= C_VR >= 0; observables are symmetric under C_VL <-> C_VR)
    cL2, cR2 = sorted([abs(float(r_2d.x[0])), abs(float(r_2d.x[1]))], reverse=True)
    FL_2d = (f_VL*(cL2 - cR2)**2) / (f_VTp*(cL2 + cR2)**2 + (f_VTm + f_VL)*(cL2 - cR2)**2)
    z_rh = np.sqrt(max(0.0, r_lh.fun - r_2d.fun))
    print(f"  [{lbl_v}]:")
    print(f"    SM chi2={c2_sm:.2f} | Pure LH (C_VR=0): chi2={r_lh.fun:.2f} (C_VL={r_lh.x[0]:.2f}, R_K=R_K*={(r_lh.x[0]/csm)**2:.2f})")
    print(f"    General (C_VL,C_VR) [SM-connected]: chi2={r_2d.fun:.2f} at ({cL2:.2f}, {cR2:.2f}) | pref for C_VR!=0: {z_rh:.2f}sigma | F_L(K*)={FL_2d:.2f} (SM={f_VL:.2f})")


# ==============================================================================
# PILLAR 3: UNIFIED 60-OBSERVABLE FINE-BINNED SURROGATE LIKELIHOOD (2026)
# ==============================================================================
print("\n" + "=" * 88)
print("PILLAR 3: UNIFIED 60-OBSERVABLE FINE-BINNED DIFFERENTIAL SPECTRUM & MODEL COMPARISON")
print("=" * 88)


def merge_tail(arr):
    return np.concatenate([arr[:17], [np.sum(arr[17:])]])


d_A = merge_tail(ITA_098_DATA); c_A = merge_tail(ITA_098_CONT)
bp_A = merge_tail(ITA_098_BPBM); b0_A = merge_tail(ITA_098_B0B0); s_A_fit = merge_tail(ITA_098_SIG)
d_92 = merge_tail(ITA_092_DATA); c_92 = merge_tail(ITA_092_CONT)
bp_92 = merge_tail(ITA_092_BPBM); b0_92 = merge_tail(ITA_092_B0B0); s_92_fit = merge_tail(ITA_092_SIG)
d_B = np.maximum(0.0, d_92 - d_A); c_B = np.maximum(0.0, c_92 - c_A)
bp_B = np.maximum(0.0, bp_92 - bp_A); b0_B = np.maximum(0.0, b0_92 - b0_A)
d_H = HTA_Q2_DATA.copy(); b_H = HTA_Q2_BKG.copy(); s_H_fit = HTA_Q2_SIG.copy()

# Special-relativistic q^2 -> q^2_rec smearing kernel (Fridell et al. 2312.12507 Eqs. (3)-(5); Abumusabh et al. 2510.18953 Eq. (4))
SQRT_S = 10.5794
EB_STAR = 0.5 * SQRT_S
PB_STAR = np.sqrt(EB_STAR**2 - M_BP**2)
GAM_B = EB_STAR / M_BP
BET_B = PB_STAR / EB_STAR
N_BP_B2 = 2.0 * 387e6 * 0.516
BR_SM_HPQCD = 4.97e-6

EK_ss = (M_BP**2 + M_KP**2 - q2_500) / (2.0 * M_BP)
pK_ss = np.sqrt(L_500) / (2.0 * M_BP)
q2r_c = q2_500 + EB_STAR**2 - M_BP**2 - 2.0*PB_STAR*GAM_B*BET_B*EK_ss
q2r_hw = 2.0*PB_STAR*GAM_B*pK_ss
q2r_lo, q2r_hi = q2r_c - q2r_hw, q2r_c + q2r_hw

edges_18 = np.concatenate([np.arange(-1.0, 16.5, 1.0), [20.0]])
q2r_mid_18 = 0.5 * (edges_18[:-1] + edges_18[1:])
M_ITA = np.zeros((18, len(q2_500)))
w_q = np.maximum(q2r_hi - q2r_lo, 1e-9)
for ib in range(18):
    M_ITA[ib] = np.maximum(0.0, np.minimum(q2r_hi, edges_18[ib+1]) - np.maximum(q2r_lo, edges_18[ib])) / w_q

edges_hta = np.arange(-2.0, 22.5, 2.0)
M_HTA = np.zeros((12, len(q2_500)))
for ib in range(12):
    M_HTA[ib] = 0.5*(erf((edges_hta[ib+1] - q2_500)/(np.sqrt(2)*0.7)) - erf((edges_hta[ib] - q2_500)/(np.sqrt(2)*0.7)))

eps_ita_g = np.interp(q2_500, EFF_Q2_CENTERS, ITA_EFF_PCT/100.0, left=ITA_EFF_PCT[0]/100.0, right=0.0)
eps_hta_g = np.interp(q2_500, EFF_Q2_CENTERS, HTA_EFF_PCT/100.0, left=HTA_EFF_PCT[0]/100.0, right=0.0)

pred_92_raw = M_ITA @ (dBR_V_u * eps_ita_g * dq2_500)
l1_fig17 = float(np.sum(np.abs(pred_92_raw/np.sum(pred_92_raw) - s_92_fit/np.sum(s_92_fit))))
norm_ITA = (s_92_fit.sum() / 5.389) / (N_BP_B2 * BR_SM_HPQCD * np.sum(pred_92_raw))
norm_HTA = (s_H_fit.sum() / 2.183) / (N_BP_B2 * BR_SM_HPQCD * np.sum(M_HTA @ (dBR_V_u * eps_hta_g * dq2_500)))

res_rA = minimize(lambda p: np.sum((N_BP_B2*BR_SM_HPQCD*norm_ITA*5.389 *
                                    (M_ITA @ (dBR_V_u*eps_ita_g*np.clip(p[0]*np.exp(-p[1]*q2_500-p[2]*q2_500**2),0,1)*dq2_500)) - s_A_fit)**2),
                  [0.40, 0.07, 0.006], method='Nelder-Mead')
r_A_g = np.clip(res_rA.x[0]*np.exp(-res_rA.x[1]*q2_500 - res_rA.x[2]*q2_500**2), 0.0, 1.0)
eps_A_g = eps_ita_g * r_A_g * norm_ITA
eps_B_g = eps_ita_g * (1.0 - r_A_g) * norm_ITA
eps_H_g = eps_hta_g * norm_HTA
pred_A_chk = N_BP_B2 * BR_SM_HPQCD * 5.389 * (M_ITA @ (dBR_V_u * eps_A_g * dq2_500))
l1_fig18 = float(np.sum(np.abs(pred_A_chk - s_A_fit)) / np.sum(s_A_fit))
print(f"[Forward-folding validation]: Fig. 17 L1 diff (0 shape params) = {l1_fig17:.4f}, Fig. 18 L1 diff = {l1_fig18:.4f}")
assert l1_fig17 < 0.02 and l1_fig18 < 0.02


def predict_yields(dBR_arr):
    return (N_BP_B2*(M_ITA @ (dBR_arr * eps_A_g * dq2_500)),
            N_BP_B2*(M_ITA @ (dBR_arr * eps_B_g * dq2_500)),
            N_BP_B2*(M_HTA @ (dBR_arr * eps_H_g * dq2_500)))


def predict_2body(mX, BR_X):
    q2X = mX**2
    if q2X < 0.0 or q2X >= (M_BP - M_KP)**2:
        return np.zeros(18), np.zeros(18), np.zeros(12)
    eA = float(np.interp(q2X, q2_500, eps_A_g))
    eB = float(np.interp(q2X, q2_500, eps_B_g))
    eH = float(np.interp(q2X, q2_500, eps_H_g))
    EK = (M_BP**2 + M_KP**2 - q2X) / (2.0 * M_BP)
    pK = np.sqrt(lam(M_BP**2, M_KP**2, q2X)) / (2.0 * M_BP)
    cc = q2X + EB_STAR**2 - M_BP**2 - 2.0*PB_STAR*GAM_B*BET_B*EK
    hw = 2.0*PB_STAR*GAM_B*pK
    lo, hi = cc - hw, cc + hw
    f_ita = np.maximum(0.0, np.minimum(hi, edges_18[1:]) - np.maximum(lo, edges_18[:-1])) / max(hi - lo, 1e-9)
    f_hta = 0.5*(erf((edges_hta[1:] - q2X)/(np.sqrt(2)*0.7)) - erf((edges_hta[:-1] - q2X)/(np.sqrt(2)*0.7)))
    return N_BP_B2*BR_X*eA*f_ita, N_BP_B2*BR_X*eB*f_ita, N_BP_B2*BR_X*eH*f_hta


def coarsen3(v):
    return np.array([np.sum(v[:5]), np.sum(v[5:9]), np.sum(v[9:])])


yA_SM, yB_SM, yH_SM = predict_yields(BR_SM_HPQCD * dBR_V_u)
tilt_vec = (q2r_mid_18 - 5.0) / 10.0


def fit_coarse3(sA, sB, sH, sdA=0.065, sh=0.055):
    dAc, cAc, bpAc, b0Ac, sAc = map(coarsen3, (d_A, c_A, bp_A, b0_A, sA))
    dBc, cBc, bpBc, b0Bc, sBc = map(coarsen3, (d_B, c_B, bp_B, b0_B, sB))
    def obj(p):
        tc, tbp, tb0, dA, th, tsig = p
        pen = ((tc-1)/0.05)**2 + ((tbp-1)/0.50)**2 + ((tb0-1)/0.50)**2 + (dA/sdA)**2 + ((th-1)/sh)**2 + ((tsig-1)/0.05)**2
        eA = np.maximum(tc*cAc + (1+dA)*(tbp*bpAc + tb0*b0Ac) + tsig*sAc, 1e-9)
        eB = np.maximum(tc*cBc + (tbp*bpBc + tb0*b0Bc) + tsig*sBc, 1e-9)
        eH = np.maximum(th*b_H + tsig*sH, 1e-9)
        return (pen + 2*np.sum(eA - dAc + np.where(dAc>0, dAc*np.log(np.maximum(dAc,1e-30)/eA), 0))
                    + 2*np.sum(eB - dBc + np.where(dBc>0, dBc*np.log(np.maximum(dBc,1e-30)/eB), 0))
                    + 2*np.sum(eH - d_H + np.where(d_H>0, d_H*np.log(np.maximum(d_H,1e-30)/eH), 0)))
    return minimize(obj, [1,1,1,0,1,1], method='L-BFGS-B',
                    bounds=[(0.6,1.4),(0.3,1.8),(0.3,1.8),(-0.5,0.5),(0.5,1.5),(0.7,1.3)]).fun


mu_chk = np.linspace(0.0, 7.0, 71)
nc_c = np.array([fit_coarse3(m*yA_SM, m*yB_SM, m*yH_SM) for m in mu_chk])
nc_c -= np.min(nc_c)
im_c = int(np.argmin(nc_c))
mu_c_best = mu_chk[im_c]
z0_c = np.sqrt(nc_c[0]); zsm_c = np.sqrt(nc_c[10])
print(f"[Coarse 3-bin calibration vs Fig. 16]: mu={mu_c_best:.2f}, Z0={z0_c:.2f}sigma (Fig16: 3.46sigma), Z_SM={zsm_c:.2f}sigma (Fig16: 2.72sigma)")
assert abs(zsm_c - 2.72) < 0.25 and abs(z0_c - 3.46) < 0.30

# Exact Belle 2013 (1303.3719) kinematic acceptance in B_sig rest frame: 1.6 < p_K < 2.5 GeV/c
Q2_B13_LO = float(M_BP**2 + M_KP**2 - 2.0 * M_BP * np.hypot(2.5, M_KP))  # 1.2087 GeV^2
Q2_B13_HI = float(M_BP**2 + M_KP**2 - 2.0 * M_BP * np.hypot(1.6, M_KP))  # 10.4354 GeV^2
f_SM_b13 = float(np.sum(dBR_V_u[(q2_500 >= Q2_B13_LO) & (q2_500 <= Q2_B13_HI)] * dq2_500))


def interp_belle26_ul(mX):
    """Segment-wise Belle 2026 (2601.07104) 90% CL UL (x10^-5), never interpolating across vetoes."""
    for v0, v1 in BELLE26_VETOES:
        if v0 <= mX <= v1:
            return np.inf
    if mX < BELLE26_VETOES[0][0]:
        seg = BELLE26_MX < BELLE26_VETOES[0][0]
    elif mX < BELLE26_VETOES[1][0]:
        seg = (BELLE26_MX > BELLE26_VETOES[0][1]) & (BELLE26_MX < BELLE26_VETOES[1][0])
    else:
        seg = BELLE26_MX > BELLE26_VETOES[1][1]
    return float(np.interp(mX, BELLE26_MX[seg], BELLE26_UL_1E6[seg]) / 10.0)


def _b2_nll_48_fg(p, sA, sB, sH, sdA=0.065, stilt=0.030, sh=0.055):
    tc, tbp, tb0, dA, tilt, th, tsig = p
    pen = (((tc-1)/0.05)**2 + ((tbp-1)/0.50)**2 + ((tb0-1)/0.50)**2 +
           (dA/sdA)**2 + (tilt/stilt)**2 + ((th-1)/sh)**2 + ((tsig-1)/0.05)**2)
    f_tilt = 1.0 + tilt*tilt_vec
    f_A = (1.0 + dA)*f_tilt
    BB_A = tbp*bp_A + tb0*b0_A
    BB_B = tbp*bp_B + tb0*b0_B
    eA = np.maximum(tc*c_A + f_A*BB_A + tsig*sA, 1e-9)
    eB = np.maximum(tc*c_B + f_tilt*BB_B + tsig*sB, 1e-9)
    eH = np.maximum(th*b_H + tsig*sH, 1e-9)
    val = (pen + 2.0*np.sum(np.where(d_A>0, eA - d_A + d_A*np.log(np.maximum(d_A,1e-30)/eA), eA))
               + 2.0*np.sum(np.where(d_B>0, eB - d_B + d_B*np.log(np.maximum(d_B,1e-30)/eB), eB))
               + 2.0*np.sum(np.where(d_H>0, eH - d_H + d_H*np.log(np.maximum(d_H,1e-30)/eH), eH)))
    gA = 2.0*(1.0 - d_A/eA); gB = 2.0*(1.0 - d_B/eB); gH = 2.0*(1.0 - d_H/eH)
    grad = np.array([
        2.0*(tc-1)/0.05**2 + np.sum(gA*c_A) + np.sum(gB*c_B),
        2.0*(tbp-1)/0.50**2 + np.sum(gA*f_A*bp_A) + np.sum(gB*f_tilt*bp_B),
        2.0*(tb0-1)/0.50**2 + np.sum(gA*f_A*b0_A) + np.sum(gB*f_tilt*b0_B),
        2.0*dA/sdA**2 + np.sum(gA*f_tilt*BB_A),
        2.0*tilt/stilt**2 + np.sum(gA*(1.0+dA)*tilt_vec*BB_A) + np.sum(gB*tilt_vec*BB_B),
        2.0*(th-1)/sh**2 + np.sum(gH*b_H),
        2.0*(tsig-1)/0.05**2 + np.sum(gA*sA) + np.sum(gB*sB) + np.sum(gH*sH),
    ])
    return val, grad


# Self-check analytic gradient of b2_nll_48 against central finite differences
_p_chk = np.array([1.02, 0.95, 1.07, -0.03, 0.02, 0.98, 1.01])
_, _g_ana = _b2_nll_48_fg(_p_chk, 2.8*yA_SM, 2.8*yB_SM, 2.8*yH_SM)
_g_fd = np.array([
    (_b2_nll_48_fg(_p_chk + 1e-6*np.eye(7)[i], 2.8*yA_SM, 2.8*yB_SM, 2.8*yH_SM)[0] -
     _b2_nll_48_fg(_p_chk - 1e-6*np.eye(7)[i], 2.8*yA_SM, 2.8*yB_SM, 2.8*yH_SM)[0]) / 2e-6
    for i in range(7)
])
assert np.max(np.abs(_g_ana - _g_fd)) < 1e-5, "b2_nll_48 analytic gradient mismatch!"


def b2_nll_48(sA, sB, sH, sdA=0.065, stilt=0.030, sh=0.055):
    res = minimize(_b2_nll_48_fg, [1,1,1,0,0,1,1], args=(sA, sB, sH, sdA, stilt, sh),
                   jac=True, method='L-BFGS-B',
                   bounds=[(0.6,1.4),(0.3,1.8),(0.3,1.8),(-0.5,0.5),(-0.5,0.5),(0.5,1.5),(0.7,1.3)],
                   options={'ftol': 1e-11, 'gtol': 1e-7})
    return float(res.fun)


def ext_chi2_60_parts(br8, blo, bhi, btot, bb13):
    c_bb13 = asym_chi2(br8, bb13_kp_m)
    v_lo = 0.20*s_old_p
    s_lo = (0.60 if blo >= v_lo else 0.50)*s_old_p
    c_bb10_lo = ((blo - v_lo)/s_lo)**2
    c_bb10_hi = ((bhi - (-1.8*s_old_p))/(3.8*s_old_p))**2
    c_b17 = ((btot - 1.035)/0.580)**2
    b13_eff = bb13 / f_SM_b13
    s_b13 = 1.76 if b13_eff >= 2.96 else 1.60
    c_b13 = ((b13_eff - 2.96)/s_b13)**2
    return float(c_bb13 + c_bb10_lo + c_bb10_hi + c_b17 + c_b13), float(c_bb13), float(c_bb10_lo), float(c_bb10_hi), float(c_b17), float(c_b13)


def ext_chi2_60(br8, blo, bhi, btot, bb13):
    tot, c13, _, _, _, _ = ext_chi2_60_parts(br8, blo, bhi, btot, bb13)
    return tot, c13


def ext_metrics_cont(dBR_arr):
    b8 = np.array([np.sum(dBR_arr[(q2_500 >= r[0]*M_BP**2) & (q2_500 < r[1]*M_BP**2)] * dq2_500)*1e5 for r in bb13_kp_m])
    blo = float(np.sum(dBR_arr[q2_500 < 0.4*M_BP**2]*dq2_500)*1e5)
    bhi = float(np.sum(dBR_arr[q2_500 >= 0.4*M_BP**2]*dq2_500)*1e5)
    btot = float(np.sum(dBR_arr*dq2_500)*1e5)
    bb13 = float(np.sum(dBR_arr[(q2_500 >= Q2_B13_LO) & (q2_500 <= Q2_B13_HI)]*dq2_500)*1e5)
    return b8, blo, bhi, btot, bb13


def ext_metrics_2body(mX, brX_1e5, br_sm=BR_SM_HPQCD):
    b8, blo, bhi, btot, bb13 = ext_metrics_cont(br_sm * dBR_V_u)
    q2X = mX**2
    sBX = q2X / M_BP**2
    ib = int(np.floor(sBX / 0.1))
    if 0 <= ib < 8:
        b8[ib] += brX_1e5
    if sBX < 0.4:
        blo += brX_1e5
    else:
        bhi += brX_1e5
    btot += brX_1e5
    if Q2_B13_LO <= q2X <= Q2_B13_HI:
        bb13 += brX_1e5
    return b8, blo, bhi, btot, bb13


# 3B. Exact sub-dataset decomposition of H3a & full 60-obs K+ profile on |C_TL|
print(f"\n[Decomposition of Belle II 2507.12393 mode (C_V=11.3, C_T=8.2) across 60 K+ observables (Belle 2013 q^2 in [{Q2_B13_LO:.2f}, {Q2_B13_HI:.2f}] GeV^2)]:")
def eval_decomp(dBR_arr):
    yA, yB, yH = predict_yields(dBR_arr)
    nb = b2_nll_48(yA, yB, yH, stilt=0.030)
    ext, c13, c10l, c10h, c17, cb13 = ext_chi2_60_parts(*ext_metrics_cont(dBR_arr))
    return dict(tot=nb+ext, B2=nb, BB13=c13, BB10lo=c10l, BB10hi=c10h, B17=c17, B13=cb13)

br_V_opt = float(minimize_scalar(lambda br: eval_decomp(br*1e-5*dBR_V_u)['tot'], bounds=(0.5, 2.5), method='bounded').x)
dec_V = eval_decomp(br_V_opt*1e-5 * dBR_V_u)
dec_H3a = eval_decomp(11.3**2*1.1023e-7*dBR_V_u + 8.2**2*4.6019e-7*dBR_T_u)
dec_diff = {k: dec_H3a[k] - dec_V[k] for k in dec_V}
print(f"  H2 (WET-V {br_V_opt*10:.2f}e-6) : tot={dec_V['tot']:6.2f} | B2={dec_V['B2']:5.2f} | BB13={dec_V['BB13']:4.2f} | BB10lo={dec_V['BB10lo']:5.2f} | BB10hi={dec_V['BB10hi']:4.2f} | B17={dec_V['B17']:5.2f} | B13={dec_V['B13']:4.2f}")
print(f"  H3a (11.3, 8.2)     : tot={dec_H3a['tot']:6.2f} | B2={dec_H3a['B2']:5.2f} | BB13={dec_H3a['BB13']:4.2f} | BB10lo={dec_H3a['BB10lo']:5.2f} | BB10hi={dec_H3a['BB10hi']:4.2f} | B17={dec_H3a['B17']:5.2f} | B13={dec_H3a['B13']:4.2f}")
print(f"  Delta (H3a - H2)    : tot={dec_diff['tot']:+6.2f} | B2={dec_diff['B2']:+5.2f} | BB13={dec_diff['BB13']:+4.2f} | BB10lo={dec_diff['BB10lo']:+5.2f} | BB10hi={dec_diff['BB10hi']:+4.2f} | B17={dec_diff['B17']:+5.2f} | B13={dec_diff['B13']:+4.2f}")
# 59-observable sensitivity check dropping Belle 2017's unmeasured-efficiency total rate (continuous opt)
def eval_59(dBR_arr):
    yA, yB, yH = predict_yields(dBR_arr)
    nb = b2_nll_48(yA, yB, yH, stilt=0.030)
    ext, _, _, _, c17, _ = ext_chi2_60_parts(*ext_metrics_cont(dBR_arr))
    return nb + (ext - c17)

jV_59 = float(minimize_scalar(lambda br: eval_59(br*1e-5*dBR_V_u), bounds=(0.5, 2.8), method='bounded').fun)
jH3a_59 = eval_59(11.3**2*1.1023e-7*dBR_V_u + 8.2**2*4.6019e-7*dBR_T_u)
def _f_h6c_59(p):
    mx, br = p
    if mx < 0.005 or mx > 1.8 or br < 0.05 or br > 3.5:
        return 1e9
    sp = np.where(q2_500>4*mx**2, L_500**1.5*np.sqrt(np.maximum(0,1-4*mx**2/q2_500))*(1+2*mx**2/q2_500)*fp_500**2, 0.0)
    s = np.sum(sp*dq2_500)
    return 1e9 if s <= 0 else eval_59(BR_SM_HPQCD*dBR_V_u + br*1e-5*(sp/s))
jH6c_59 = (1e9, 0.0, 0.0)
for m0 in [0.25, 0.45, 0.65]:
    r59 = minimize(_f_h6c_59, [m0, 1.3], method='Nelder-Mead', options={'xatol': 1e-3, 'fatol': 1e-4})
    if r59.fun < jH6c_59[0]:
        jH6c_59 = (float(r59.fun), float(r59.x[0]), float(r59.x[1]))
print(f"  59-obs sensitivity (dropping Belle 2017 flat-eff): H2={jV_59:.2f}, H3a={jH3a_59:.2f} (Delta={jH3a_59-jV_59:+.2f}), H6c={jH6c_59[0]:.2f} (Delta={jH6c_59[0]-jV_59:+.2f}, dAIC_vs_H2={(jH6c_59[0]-jV_59)+2.0:+.2f} at m={jH6c_59[1]:.2f} GeV, BR={jH6c_59[2]*10:.1f}e-6)")
assert dec_diff['tot'] > 45.0 and dec_diff['B17'] > 34.0 and (jH3a_59 - jV_59) > 14.0

# Full 60-obs K+ profile on |C_TL| (continuous profiling over C_V >= 0)
ct_60_g = np.linspace(0.0, 9.0, 37)
c2_60_ct = []
for ct in ct_60_g:
    def _obj_cv(cv):
        dBR = cv**2*1.1023e-7*dBR_V_u + ct**2*4.6019e-7*dBR_T_u
        yA, yB, yH = predict_yields(dBR)
        return b2_nll_48(yA, yB, yH, stilt=0.030) + ext_chi2_60(*ext_metrics_cont(dBR))[0]
    res_cv = minimize_scalar(_obj_cv, bounds=(0.0, 15.0), method='bounded', options={'xatol': 1e-3})
    c2_60_ct.append(float(res_cv.fun))
c2_60_ct = np.array(c2_60_ct)
c2_60_ct_rel = c2_60_ct - np.min(c2_60_ct)
i_60_0 = int(np.argmin(c2_60_ct_rel))
ct_60_90 = float(np.interp(2.706, c2_60_ct_rel[i_60_0:], ct_60_g[i_60_0:]))
ct_60_95 = float(np.interp(3.841, c2_60_ct_rel[i_60_0:], ct_60_g[i_60_0:]))
d60_23 = float(np.interp(2.3, ct_60_g, c2_60_ct_rel))
d60_82 = float(np.interp(8.2, ct_60_g, c2_60_ct_rel))
print(f"  Full 60-obs K+ profile (C_V>=0): 90% CL |C_TL|<{ct_60_90:.2f}, 95% CL |C_TL|<{ct_60_95:.2f} | d(-2lnL)@2.3={d60_23:+.2f} (allowed), @8.2={d60_82:+.2f}")
assert 4.1 < ct_60_90 < 4.5 and 4.6 < ct_60_95 < 5.0 and d60_23 < 1.0


def run_60obs_suite(br_sm_val, stilt_val, tag):
    yA_sm, yB_sm, yH_sm = predict_yields(br_sm_val * dBR_V_u)
    N_OBS = 60.0
    lnN = np.log(N_OBS)

    def eval_c(dBR_arr):
        yA, yB, yH = predict_yields(dBR_arr)
        nb = b2_nll_48(yA, yB, yH, stilt=stilt_val)
        ce, c13 = ext_chi2_60(*ext_metrics_cont(dBR_arr))
        return nb + ce, nb, ce, c13

    def eval_2b(mX, brX_1e5):
        uA, uB, uH = predict_2body(mX, brX_1e5*1e-5)
        nb = b2_nll_48(yA_sm + uA, yB_sm + uB, yH_sm + uH, stilt=stilt_val)
        ce, c13 = ext_chi2_60(*ext_metrics_2body(mX, brX_1e5, br_sm_val))
        return nb + ce, nb, ce, c13

    print(f"\n=== 60-OBSERVABLE JOINT FIT [{tag}: BR_SM={br_sm_val*1e6:.2f}e-6, q2-tilt={100*stilt_val:.1f}%] ===")
    print(f"  {'Model':36s} | {'k':>1s} | {'-2lnL':>6s} | {'B2':>5s} | {'ext':>5s} | {'BB13':>4s} | {'dSM':>6s} | {'dV':>6s} | {'dAIC':>6s} | {'dBIC':>6s} | Best-fit params")
    print("  " + "-" * 130)

    def row(name, k, res_t, pstr):
        tot, nb, ce, c13 = res_t[:4]
        dsm = tot - j_SM; dv = tot - j_V
        if abs(dsm) < 1e-6: dsm = 0.0
        if abs(dv) < 1e-6: dv = 0.0
        daic = dsm + 2.0*k; dbic = dsm + lnN*k
        print(f"  {name:36s} | {k:1d} | {tot:6.2f} | {nb:5.2f} | {ce:5.2f} | {c13:4.2f} | {dsm:+6.2f} | {dv:+6.2f} | {daic:+6.2f} | {dbic:+6.2f} | {pstr}")
        return tot, daic, dbic

    r_SM = eval_c(br_sm_val * dBR_V_u)
    j_SM = r_SM[0]

    # H2: Continuous 1D optimization over total vector BR
    opt_V = minimize_scalar(lambda br: eval_c(br*1e-5 * dBR_V_u)[0], bounds=(0.4, 2.6), method='bounded', options={'xatol': 1e-4})
    r_V = eval_c(float(opt_V.x)*1e-5 * dBR_V_u) + (float(opt_V.x),)
    j_V = r_V[0]
    opt_V_b2 = minimize_scalar(lambda br: eval_c(br*1e-5 * dBR_V_u)[1], bounds=(0.4, 3.5), method='bounded', options={'xatol': 1e-4})
    r_V_b2 = eval_c(float(opt_V_b2.x)*1e-5 * dBR_V_u) + (float(opt_V_b2.x),)

    row("H0: SM-only", 0, r_SM, f"BR={br_sm_val*1e6:.2f}e-6")
    _, daic_V, dbic_V = row("H2: Heavy WET Vector (C_VL,C_VR)", 1, r_V, f"BR={r_V[4]*10:.2f}e-6 (mu={r_V[4]*1e-5/br_sm_val:.2f})")

    r_H3a = eval_c(11.3**2*1.1023e-7*dBR_V_u + 8.2**2*4.6019e-7*dBR_T_u)
    row("H3a: Belle II 2507.12393 mode(K+)", 2, r_H3a, "CV=11.3, CT=8.2 (60-obs K+)")

    # H3c: Continuous bounded 2D multi-start optimization (respects exact nesting H2 subset H3c!)
    ct_ks_bound = CT_BOUNDS_KS[("World-K vector floor", "LQCD+LCSR DM")][1]  # 1.61 at 95% CL
    cv_init = float(np.sqrt(r_V[4]*1e-5 / 1.1023e-7))
    r_H3c = (1e9,)
    for ct0 in [0.0, 0.8, ct_ks_bound]:
        res_3c = minimize(lambda p: eval_c(p[0]**2*1.1023e-7*dBR_V_u + p[1]**2*4.6019e-7*dBR_T_u)[0],
                          [cv_init, ct0], method='L-BFGS-B', bounds=[(5.0, 15.0), (0.0, ct_ks_bound)],
                          options={'ftol': 1e-10, 'eps': 1e-4})
        cv_f, ct_f = float(res_3c.x[0]), float(res_3c.x[1])
        rr = eval_c(cv_f**2*1.1023e-7*dBR_V_u + ct_f**2*4.6019e-7*dBR_T_u) + (cv_f, ct_f)
        if rr[0] < r_H3c[0]:
            r_H3c = rr
    row(f"H3c: K*-constr WET V+T(|CT|<={ct_ks_bound:.2f})", 2, r_H3c, f"CV={r_H3c[4]:.2f}, CT={r_H3c[5]:.2f}")

    # H4a (in-veto narrow 2-body) & H4b (outside-veto + Belle 2026 segment-wise UL)
    prof_4a = []
    r_H4a = (1e9,)
    for mX in np.linspace(1.60, 2.50, 73):
        opt_br = minimize_scalar(lambda br: eval_2b(mX, br)[0], bounds=(0.01, 1.20), method='bounded', options={'xatol': 1e-3})
        rr = eval_2b(mX, float(opt_br.x)) + (float(mX), float(opt_br.x))
        prof_4a.append((float(mX), rr[0]))
        if rr[0] < r_H4a[0]:
            r_H4a = rr
    # Continuous 2D polish of H4a inside D0/D*0 veto
    res_4a = minimize(lambda p: eval_2b(p[0], p[1])[0] if (BELLE26_VETOES[0][0] < p[0] < BELLE26_VETOES[0][1] and 0.01 < p[1] < 1.5) else 1e9,
                      [r_H4a[4], r_H4a[5]], method='Nelder-Mead', options={'xatol': 1e-4, 'fatol': 1e-5})
    rr_4a = eval_2b(float(res_4a.x[0]), float(res_4a.x[1])) + (float(res_4a.x[0]), float(res_4a.x[1]))
    if rr_4a[0] < r_H4a[0]:
        r_H4a = rr_4a
    prof_4a = np.array(prof_4a)
    m95 = prof_4a[prof_4a[:, 1] - r_H4a[0] <= 3.841, 0]

    # H4b: dense non-vetoed scan (incl. all Belle 2026 grid points & BaBar s_B bin edges) with segment-wise UL
    m_grid_4b = np.unique(np.concatenate([
        np.linspace(1.50, 1.741, 25),
        np.linspace(2.114, 2.60, 50),
        BELLE26_MX[(BELLE26_MX >= 1.50) & (BELLE26_MX <= 2.60)],
        [np.sqrt(0.1)*M_BP - 1e-3, np.sqrt(0.1)*M_BP + 1e-3, np.sqrt(0.2)*M_BP - 1e-3, np.sqrt(0.2)*M_BP + 1e-3],
    ]))
    r_H4b = (1e9,)
    for mX in m_grid_4b:
        ul = interp_belle26_ul(float(mX))
        if not np.isfinite(ul):
            continue
        opt_br = minimize_scalar(lambda br: eval_2b(float(mX), br)[0], bounds=(0.0, ul), method='bounded', options={'xatol': 1e-4})
        rr = eval_2b(float(mX), float(opt_br.x)) + (float(mX), float(opt_br.x), ul)
        if rr[0] < r_H4b[0]:
            r_H4b = rr
    _, daic_4a, dbic_4a = row("H4a: Narrow 2-body (in D0/D*0 veto)", 2, r_H4a, f"mX={r_H4a[4]:.3f} (95%:[{m95[0]:.2f},{m95[-1]:.2f}]), BR={r_H4a[5]*10:.2f}e-6")
    row("H4b: Narrow 2-body (outside veto)", 2, r_H4b, f"mX={r_H4b[4]:.3f}, BR={r_H4b[5]*10:.2f}e-6 (UL={r_H4b[6]*10:.2f}e-6)")

    # H5: Continuous 2D fixed-width benchmarks (0.10, 0.30, 0.50 GeV) + continuous 3D free-width global optimum
    def eval_bw(mX, Gam, brx):
        bw = np.sqrt(L_500) / ((q2_500 - mX**2)**2 + (mX*Gam)**2)
        bw /= np.sum(bw * dq2_500)
        return eval_c(br_sm_val*dBR_V_u + brx*1e-5*bw)

    h5_by_gam = {}
    for Gam in [0.10, 0.30, 0.50]:
        def _obj_2d(p):
            if p[0] < 1.5 or p[0] > 2.6 or p[1] < 0.05 or p[1] > 2.0:
                return 1e9
            return eval_bw(p[0], Gam, p[1])[0]
        res_g = minimize(_obj_2d, [2.08, 0.75], method='Nelder-Mead', options={'xatol': 1e-4, 'fatol': 1e-5})
        r_g = eval_bw(float(res_g.x[0]), Gam, float(res_g.x[1])) + (float(res_g.x[0]), Gam, float(res_g.x[1]))
        h5_by_gam[Gam] = r_g
        row(f"H5: Broad 2-body (fixed Gam={Gam:.2f})", 2, r_g, f"mX={r_g[4]:.3f}, Gam={r_g[5]:.2f}, BR={r_g[6]*10:.2f}e-6")

    r_H5_best = (1e9,)
    for g0 in [0.20, 0.42, 0.65]:
        def _obj_3d(p):
            if p[0] < 1.5 or p[0] > 2.6 or p[1] < 0.02 or p[1] > 2.0 or p[2] < 0.05 or p[2] > 2.0:
                return 1e9
            return eval_bw(p[0], p[1], p[2])[0]
        res_5 = minimize(_obj_3d, [2.08, g0, 0.80], method='Nelder-Mead', options={'xatol': 1e-4, 'fatol': 1e-5})
        rr5 = eval_bw(float(res_5.x[0]), float(res_5.x[1]), float(res_5.x[2])) + (float(res_5.x[0]), float(res_5.x[1]), float(res_5.x[2]))
        if rr5[0] < r_H5_best[0]:
            r_H5_best = rr5
    _, daic_5, dbic_5 = row("H5: Broad 2-body (free Gam_X)", 3, r_H5_best, f"mX={r_H5_best[4]:.3f}, Gam={r_H5_best[5]:.3f}, BR={r_H5_best[6]*10:.2f}e-6")

    # H6a-H6e: 3-body models (H6e includes exact f_0^2 helicity-flip term from 2111.04327 App. C / 2404.17440!)
    models_3b = [
        ("H6a: 3-body scalar-cpld scalars",  lambda m: np.where(q2_500>4*m**2, np.sqrt(L_500)*np.sqrt(np.maximum(0,1-4*m**2/q2_500))*f0_500**2, 0.0)),
        ("H6b: 3-body vector-cpld scalars",  lambda m: np.where(q2_500>4*m**2, L_500**1.5*np.maximum(0,1-4*m**2/q2_500)**1.5*fp_500**2, 0.0)),
        ("H6c: 3-body vector-cpld fermions", lambda m: np.where(q2_500>4*m**2, L_500**1.5*np.sqrt(np.maximum(0,1-4*m**2/q2_500))*(1+2*m**2/q2_500)*fp_500**2, 0.0)),
        ("H6d: 3-body scalar-cpld fermions", lambda m: np.where(q2_500>4*m**2, np.sqrt(L_500)*q2_500*np.maximum(0,1-4*m**2/q2_500)**1.5*f0_500**2, 0.0)),
        ("H6e: 3-body single sterile nu N_R",lambda m: np.where(q2_500>m**2, np.sqrt(L_500)*(1-m**2/q2_500)**2*(L_500*(1+0.5*m**2/q2_500)*fp_500**2 + 1.5*(m**2/q2_500)*(M_BP**2-M_KP**2)**2*f0_500**2), 0.0)),
    ]
    h6_res = {}
    for mnm, fsp in models_3b:
        m_hi = 3.0 if "H6e" in mnm else 1.8
        seeds = [0.15, 0.55, 1.00, 1.50] if "H6e" in mnm else [0.02, 0.20, 0.45, 0.70]
        def _eval_3b(m, br):
            sp = fsp(m); s = np.sum(sp*dq2_500)
            if s <= 0:
                return (1e9, 1e9, 1e9, 1e9)
            return eval_c(br_sm_val*dBR_V_u + br*1e-5*(sp/s))
        b6 = (1e9,); b6_b2 = (1e9,)
        for m0 in seeds:
            r6 = minimize(lambda p: _eval_3b(p[0], p[1])[0] if (0.001 <= p[0] <= m_hi and 0.05 <= p[1] <= 3.5) else 1e9,
                          [m0, 1.0], method='Nelder-Mead', options={'xatol': 1e-3, 'fatol': 1e-4})
            rr6 = _eval_3b(float(r6.x[0]), float(r6.x[1])) + (float(r6.x[0]), float(r6.x[1]))
            if rr6[0] < b6[0]:
                b6 = rr6
            r6b = minimize(lambda p: _eval_3b(p[0], p[1])[1] if (0.001 <= p[0] <= m_hi and 0.05 <= p[1] <= 5.0) else 1e9,
                           [m0, 2.5], method='Nelder-Mead', options={'xatol': 1e-3, 'fatol': 1e-4})
            rr6b = _eval_3b(float(r6b.x[0]), float(r6b.x[1]))
            if rr6b[1] < b6_b2[0]:
                b6_b2 = (rr6b[1], rr6b[2], float(r6b.x[0]), float(r6b.x[1]))
        h6_res[mnm[:3]] = (b6, b6_b2)
        row(mnm, 2, b6, f"m={b6[4]:.2f} GeV, BR={b6[5]*10:.1f}e-6 [B2-only dV={b6_b2[0]-r_V_b2[1]:+.2f} at BR={b6_b2[3]*10:.0f}e-6]")

    # Explicit non-discrimination summary statistics
    dlrt_5_4a = r_H4a[0] - r_H5_best[0]
    p_lrt_5_4a = float(1.0 - chi2.cdf(max(dlrt_5_4a, 0.0), 1))
    print(f"\n  [Model non-discrimination diagnostics ({tag})]:")
    print(f"    Broad H5 (free Gam, k=3) vs Narrow H4a (k=2): Delta(-2lnL)={-dlrt_5_4a:+.2f} (LRT p={p_lrt_5_4a:.3f}), DeltaAIC={daic_5-daic_4a:+.2f}, DeltaBIC={dbic_5-dbic_4a:+.2f} (BIC prefers H4a!)")
    print(f"    Fixed-width H5 (Gam=0.50 vs Gam=0.10, both k=2): Delta(-2lnL)={h5_by_gam[0.50][0]-h5_by_gam[0.10][0]:+.2f}")
    for k6 in ["H6b", "H6c", "H6e"]:
        t6 = h6_res[k6][0][0]
        print(f"    {k6} (k=2) vs H2 (k=1): -2lnL={t6:.2f} vs {j_V:.2f} (Delta={t6-j_V:+.2f}, slightly better), DeltaAIC_vs_H2={(t6-j_V)+2.0:+.2f}, DeltaBIC_vs_H2={(t6-j_V)+lnN:+.2f}")

    return j_SM, j_V, r_H3a[0], r_H3c[0], r_H4a, r_H4b, r_H5_best, h6_res, daic_4a, dbic_4a, daic_5, dbic_5, p_lrt_5_4a


jSM1, jV1, j3a1, j3c1, r4a1, r4b1, r5_1, h6_1, daic4a1, dbic4a1, daic51, dbic51, plrt1 = run_60obs_suite(4.97e-6, 0.030, "Primary: HPQCD SM")
jSM2, jV2, _, j3c2, r4a2, r4b2, r5_2, h6_2, daic4a2, dbic4a2, daic52, dbic52, plrt2 = run_60obs_suite(3.95e-6, 0.030, "Robustness: Ciuchini DM SM")

# Pillar 3 Assertions (reflecting exact nesting & honest non-discrimination between H4a/H5 and H2/H6b,c,e)
assert j3a1 - jV1 > 45.0, "Belle II 2507.12393 WET mode must be penalized in the 60-obs K+ fit!"
assert j3c1 <= jV1 + 1e-4 and abs(j3c1 - jV1) < 1e-3, "K*-constrained WET V+T must respect exact nesting with WET-V!"
assert j3c2 <= jV2 + 1e-4 and abs(j3c2 - jV2) < 1e-3, "DM: K*-constrained WET V+T must respect exact nesting with WET-V!"
assert BELLE26_VETOES[0][0] < r4a1[4] < BELLE26_VETOES[0][1], "Best-fit narrow 2-body mass must lie inside D0/D*0 veto!"
assert r4b1[0] - r4a1[0] > 7.0, "Excluding D0/D*0 veto + applying Belle 2026 UL must penalize narrow 2-body!"
# Non-discrimination checks (Reviewer Request 1):
assert abs(daic51 - daic4a1) < 2.0 and dbic4a1 < dbic51, "HPQCD: |dAIC(H5-H4a)| < 2 and BIC prefers narrow H4a!"
assert abs(daic52 - daic4a2) < 2.0 and dbic4a2 < dbic52, "DM: |dAIC(H5-H4a)| < 2 and BIC prefers narrow H4a!"
for k6 in ["H6b", "H6c", "H6e"]:
    t6 = h6_1[k6][0][0]
    assert t6 < jV1 and ((t6 - jV1) + 2.0) < 2.0, f"{k6} fits slightly better than H2 with dAIC_vs_H2 < 2!"
assert h6_1["H6d"][0][0] - jV1 > 4.0, "Scalar-coupled fermions H6d must be disfavored!"

print("\n" + "=" * 88)
print(f"ALL ASSERTIONS PASSED CLEANLY! Total runtime: {time.time() - T_START:.2f} s")
print("=" * 88)
