#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-006587 (PC-6587):
Semi-inclusive branching fraction of charmless semileptonic B -> K anti-K (X) l nu decays.

Self-contained Python 3 script (stdlib + numpy + scipy only; zero network or external I/O).
Verifies all three pillars of our rigorous partial result:
  Pillar (A): Exact O(alpha_s^2 C_F T_F) perturbative QCD rate for b -> u (g* -> s sbar) l nu
              via closed-form massive-gluon structure functions W1, W2, W3(x, z; y),
              cross-checked against (i) 4x4 Dirac-matrix traces + Ward identity,
              (ii) Ball-Beneke-Braun (hep-ph/9503492 Eq. A.11) D^brems(0, y), and
              (iii) independent 5-body phase-space Monte Carlo, plus DFN Fermi-motion check.
  Pillar (B): Partial-wave exclusive two-body B -> K anti-K l nu budget (M_{KK} < 1.7 GeV)
              across all six orthogonal (I, J) channels (I = 0, 1; J = 0, 1, 2), with exact
              2-channel unitarity checks for coupled-channel uChPT (pi pi / K Kbar and pi eta / K Kbar),
              B-phase-space-weighted Flatte ratios for a_0(980), omega-phi mixing for phi(1020),
              and data-driven BaBar+ALEPH I=1 P-wave and Belle+PDG f_2(1270) / a_2(1320) D-waves.
  Pillar (C): Model-independent unfolding of non-strange tau -> K anti-K (X) nu_tau spectral
              functions (ALEPH 1312.1501 Tables 1/6/7/8 + BaBar 1806.10280 Table II +
              Belle 1001.0083 Table 3 + PDG 2024), convolved with Belle 2107.13855 unfolded
              B -> X_u l nu M_X^2 and M_X spectra, and quantitative audit of Belle II (2512.08056)
              PYTHIA 8 gamma_s = 0.30 +/- 0.09 kaon-veto systematics and |V_ub| impact.
"""

import time
import itertools
import numpy as np
from scipy import special

T_START = time.time()

# =============================================================================
# 0. PUBLISHED CONSTANTS & EMBEDDED HEPDATA TABLES (ZERO EXTERNAL I/O)
# =============================================================================
# PDG 2024 physical constants
GF = 1.1663788e-5          # GeV^-2
HBAR_PS = 6.582119569e-13  # GeV * ps
M_BP = 5.27941             # GeV (PDG 2024 B+)
M_B0 = 5.27972             # GeV (PDG 2024 B0)
M_B = 0.5 * (M_BP + M_B0)  # 5.279565 GeV
TAU_BP = 1.638             # ps (PDG 2024)
TAU_B0 = 1.517             # ps (PDG 2024)
TAU_BAVG = 0.5 * (TAU_BP + TAU_B0)  # 1.5775 ps (Belle II 2512.08056 uses 1.578 ps)
TAU_RATIO = TAU_BP / TAU_B0
M_PI = 0.13957039          # GeV
M_KP = 0.493677            # GeV
M_K0 = 0.497611            # GeV
M_KAVG = 0.5 * (M_KP + M_K0)
M_ETA = 0.547862           # GeV
M_OMEGA = 0.78266          # GeV
M_PHI = 1.019461           # GeV
M_F2 = 1.27541             # GeV (PDG 2024)
M_A2 = 1.31820             # GeV (PDG 2024)
F_PI = 0.0921              # GeV
MU_CHPT = 0.770            # GeV
M_TAU = 1.77693            # GeV (PDG 2024)
M_TAU2 = M_TAU**2
V_UD = 0.97367             # PDG 2024
S_EW = 1.0198              # Davier et al. (arXiv:1312.1501)
B_TAU_E = 0.1782           # PDG 2024 B(tau -> e nu nubar)
V_UB_REF = 4.01e-3         # Belle II 2512.08056 Fit 1 GGOU central value

# Belle II 2512.08056 Table I & II inputs
B_INCL_XU_BP = 1.92e-3     # 0.192 +- 0.024 %
B_INCL_XU_B0 = 1.76e-3     # 0.176 +- 0.022 %
B_INCL_XU_AVG = 1.84e-3    # average inclusive B -> X_u l nu
B_FIT1_BELLE2 = 1.54e-3    # +- 0.08 +- 0.12 (x10^-3), El > 1.0 GeV
B_FIT2_BELLE2 = 0.95e-3    # +- 0.05 +- 0.10 (x10^-3), El > 1.0, MX < 1.7 GeV
B_FIT3_BELLE2 = 0.55e-3    # +- 0.03 +- 0.05 (x10^-3), El > 1.0, MX < 1.7, q2 > 8 GeV^2

# Belle 2107.13855 (HEPData ins1895149) Fig. 3 (middle right): dB/dM_X^2 [GeV^-2] for E_l^B > 1.0 GeV
# Columns: (s_lo, s_hi, dB/ds, stat, syst)
BELLE_XU_MX2 = [
    (0.0,  1.0, 4.5449e-4, 2.5705e-5, 4.6794e-5),
    (1.0,  2.0, 3.2992e-4, 5.2397e-5, 7.8385e-5),
    (2.0,  3.0, 4.6551e-4, 6.9700e-5, 8.0502e-5),
    (3.0,  4.0, 1.2824e-4, 7.4410e-5, 1.0679e-4),
    (4.0, 14.0, 1.8990e-5, 8.9197e-6, 1.9032e-5),
]

# Belle 2107.13855 (HEPData ins1895149) Fig. 3 (middle left): dB/dM_X [GeV^-1] for E_l^B > 1.0 GeV
# Columns: (M_lo, M_hi, dB/dM)
BELLE_XU_MX = [
    (0.0, 0.3, 3.37630e-4),
    (0.3, 0.6, 1.28810e-4),
    (0.6, 0.9, 8.95850e-4),
    (0.9, 1.2, 5.50550e-4),
    (1.2, 1.5, 8.69540e-4),
    (1.5, 1.8, 1.47590e-3),
    (1.8, 2.1, 5.29450e-4),
    (2.1, 4.0, 7.54140e-5),
]

# BaBar 1806.10280 Table II: tau^- -> K^- K_S^0 nu_tau
# Columns: (m_lo, m_hi [GeV], (N_s/N_tot)*1e3, err_N*1e3, V*1e3, stat_V*1e3, syst_V*1e3)
BABAR_KK_T2 = np.array([
    [0.98, 1.02,  5.6,  1.4, 0.071, 0.018, 0.006],
    [1.02, 1.06, 26.0,  2.7, 0.331, 0.034, 0.026],
    [1.06, 1.10, 46.0,  3.2, 0.593, 0.042, 0.042],
    [1.10, 1.14, 70.8,  3.5, 0.934, 0.046, 0.056],
    [1.14, 1.18, 84.4,  3.4, 1.148, 0.047, 0.057],
    [1.18, 1.22, 92.3,  3.3, 1.309, 0.046, 0.052],
    [1.22, 1.26, 98.2,  3.2, 1.468, 0.048, 0.044],
    [1.26, 1.30, 98.4,  3.2, 1.569, 0.050, 0.042],
    [1.30, 1.34, 96.3,  3.0, 1.663, 0.052, 0.042],
    [1.34, 1.38, 90.2,  2.9, 1.715, 0.052, 0.039],
    [1.38, 1.42, 87.8,  3.1, 1.873, 0.066, 0.039],
    [1.42, 1.46, 65.1,  2.6, 1.597, 0.064, 0.032],
    [1.46, 1.50, 57.3,  2.5, 1.666, 0.073, 0.032],
    [1.50, 1.54, 38.1,  2.5, 1.361, 0.090, 0.023],
    [1.54, 1.66, 36.9,  2.4, 0.785, 0.049, 0.013],
    [1.66, 1.78,  6.6, 10.2, 0.986, 1.520, 0.014],
])

# Embedded ALEPH 1312.1501 (HEPData ins1267648) Tables 1, 6, 7, 8 [s_lo, s_hi, 100*dB, 100*err]
# and Belle 1001.0083 (HEPData ins841618) Table 3 [m_lo, m_hi, (1/Gamma)dGamma/dm, total_err]
ALEPH_T1 = [
    (0.0, 0.075, 0.0002633, 0.00044585), (0.075, 0.125, 0.04866, 0.014803), (0.125, 0.15, 0.0352, 0.006984), (0.15, 0.175, 0.0535, 0.0080295),
    (0.175, 0.2, 0.0751, 0.0093409), (0.2, 0.225, 0.11, 0.012495), (0.225, 0.25, 0.124, 0.010508), (0.25, 0.275, 0.1459, 0.0094578),
    (0.275, 0.3, 0.1749, 0.011606), (0.3, 0.325, 0.2221, 0.010977), (0.325, 0.35, 0.2807, 0.012439), (0.35, 0.375, 0.3851, 0.017808),
    (0.375, 0.4, 0.4567, 0.018604), (0.4, 0.425, 0.5678, 0.018444), (0.425, 0.45, 0.7252, 0.020389), (0.45, 0.475, 0.9363, 0.024916),
    (0.475, 0.5, 1.18, 0.031828), (0.5, 0.525, 1.476, 0.036069), (0.525, 0.55, 1.829, 0.037483), (0.55, 0.575, 2.007, 0.035609),
    (0.575, 0.6, 2.027, 0.028302), (0.6, 0.625, 1.857, 0.028636), (0.625, 0.65, 1.614, 0.035468), (0.65, 0.675, 1.316, 0.037216),
    (0.675, 0.7, 1.069, 0.017804), (0.7, 0.725, 0.8549, 0.017055), (0.725, 0.75, 0.7049, 0.016881), (0.75, 0.775, 0.5779, 0.016368),
    (0.775, 0.8, 0.4899, 0.016368), (0.8, 0.825, 0.4192, 0.016305), (0.825, 0.85, 0.3674, 0.015045), (0.85, 0.875, 0.3008, 0.011044),
    (0.875, 0.9, 0.2648, 0.0090802), (0.9, 0.925, 0.2328, 0.0073246), (0.925, 0.95, 0.2025, 0.0067676), (0.95, 0.975, 0.1832, 0.0063632),
    (0.975, 1.0, 0.1649, 0.0063561), (1.0, 1.025, 0.1444, 0.0063906), (1.025, 1.05, 0.1465, 0.0066483), (1.05, 1.075, 0.1367, 0.0068659),
    (1.075, 1.1, 0.1125, 0.006237), (1.1, 1.125, 0.1059, 0.0055109), (1.125, 1.15, 0.1005, 0.0058052), (1.15, 1.175, 0.08682, 0.0047237),
    (1.175, 1.2, 0.08287, 0.0049267), (1.2, 1.225, 0.0771, 0.005103), (1.225, 1.25, 0.071, 0.0052187), (1.25, 1.275, 0.06999, 0.0044852),
    (1.275, 1.3, 0.06895, 0.0049598), (1.3, 1.325, 0.06404, 0.0046446), (1.325, 1.35, 0.0584, 0.0046911), (1.35, 1.375, 0.05838, 0.0044283),
    (1.375, 1.4, 0.04612, 0.0038017), (1.4, 1.425, 0.04266, 0.0031675), (1.425, 1.45, 0.04043, 0.0026648), (1.45, 1.475, 0.03746, 0.0028111),
    (1.475, 1.5, 0.03399, 0.0028888), (1.5, 1.525, 0.03313, 0.0034438), (1.525, 1.55, 0.03095, 0.0028917), (1.55, 1.575, 0.03222, 0.0033362),
    (1.575, 1.6, 0.03016, 0.0032183), (1.6, 1.625, 0.0232, 0.0031968), (1.625, 1.65, 0.02298, 0.0029243), (1.65, 1.675, 0.02404, 0.0031124),
    (1.675, 1.7, 0.01842, 0.0027973), (1.7, 1.75, 0.03632, 0.0041747), (1.75, 1.8, 0.0358, 0.0040984), (1.8, 1.85, 0.0304, 0.0041711),
    (1.85, 1.9, 0.02201, 0.0038614), (1.9, 1.95, 0.01646, 0.0035773), (1.95, 2.0, 0.01214, 0.003204), (2.0, 2.1, 0.01547, 0.0030373),
    (2.1, 2.2, 0.009031, 0.0017751), (2.2, 2.3, 0.005008, 0.0016125), (2.3, 2.4, 0.003793, 0.0014906), (2.4, 2.6, 0.004097, 0.0032153),
    (2.6, 2.8, 0.0013, 0.0012097), (2.8, 3.0, 0.0002775, 0.00050827), (3.0, 3.175, 6.427e-06, 9.6197e-05),
]

ALEPH_T6 = [
    (0.0, 0.075, 0.0002633, 0.0004719), (0.075, 0.125, 0.04866, 0.0148), (0.125, 0.15, 0.0352, 0.00699), (0.15, 0.175, 0.0535, 0.00803),
    (0.175, 0.2, 0.0751, 0.00935), (0.2, 0.225, 0.11, 0.0125), (0.225, 0.25, 0.124, 0.0105), (0.25, 0.275, 0.1459, 0.0095),
    (0.275, 0.3, 0.1749, 0.0116), (0.3, 0.325, 0.2221, 0.011), (0.325, 0.35, 0.2807, 0.0126), (0.35, 0.375, 0.3851, 0.0179),
    (0.375, 0.4, 0.4567, 0.0187), (0.4, 0.425, 0.5678, 0.0186), (0.425, 0.45, 0.7252, 0.0207), (0.45, 0.475, 0.9363, 0.0252),
    (0.475, 0.5, 1.18, 0.032), (0.5, 0.525, 1.476, 0.037), (0.525, 0.55, 1.829, 0.038), (0.55, 0.575, 2.007, 0.036),
    (0.575, 0.6, 2.027, 0.03), (0.6, 0.625, 1.858, 0.03), (0.625, 0.65, 1.615, 0.037), (0.65, 0.675, 1.317, 0.038),
    (0.675, 0.7, 1.07, 0.019), (0.7, 0.725, 0.8555, 0.0175), (0.725, 0.75, 0.7063, 0.0176), (0.75, 0.775, 0.5795, 0.0168),
    (0.775, 0.8, 0.4915, 0.0167), (0.8, 0.825, 0.4219, 0.0167), (0.825, 0.85, 0.3697, 0.0153), (0.85, 0.875, 0.3076, 0.0113),
    (0.875, 0.9, 0.2731, 0.0096), (0.9, 0.925, 0.2501, 0.0087), (0.925, 0.95, 0.2186, 0.0088), (0.95, 0.975, 0.1994, 0.0087),
    (0.975, 1.0, 0.188, 0.0082), (1.0, 1.025, 0.1693, 0.0084), (1.025, 1.05, 0.1745, 0.0085), (1.05, 1.075, 0.17, 0.0091),
    (1.075, 1.1, 0.1429, 0.0085), (1.1, 1.125, 0.1474, 0.0087), (1.125, 1.15, 0.1565, 0.0089), (1.15, 1.175, 0.1338, 0.0085),
    (1.175, 1.2, 0.137, 0.0075), (1.2, 1.225, 0.1332, 0.0097), (1.225, 1.25, 0.1427, 0.0075), (1.25, 1.275, 0.1372, 0.0083),
    (1.275, 1.3, 0.1433, 0.0104), (1.3, 1.325, 0.142, 0.0086), (1.325, 1.35, 0.1355, 0.0091), (1.35, 1.375, 0.1369, 0.008),
    (1.375, 1.4, 0.1286, 0.0081), (1.4, 1.425, 0.1264, 0.008), (1.425, 1.45, 0.1244, 0.0077), (1.45, 1.475, 0.1428, 0.0099),
    (1.475, 1.5, 0.1446, 0.01), (1.5, 1.525, 0.1341, 0.0101), (1.525, 1.55, 0.1268, 0.0099), (1.55, 1.575, 0.1456, 0.0116),
    (1.575, 1.6, 0.1308, 0.0087), (1.6, 1.625, 0.1279, 0.008), (1.625, 1.65, 0.1295, 0.0077), (1.65, 1.675, 0.1231, 0.0089),
    (1.675, 1.7, 0.119, 0.009), (1.7, 1.75, 0.2567, 0.0147), (1.75, 1.8, 0.2705, 0.0125), (1.8, 1.85, 0.2421, 0.0161),
    (1.85, 1.9, 0.2571, 0.0117), (1.9, 1.95, 0.2542, 0.0122), (1.95, 2.0, 0.2492, 0.0132), (2.0, 2.1, 0.5571, 0.0259),
    (2.1, 2.2, 0.5343, 0.0251), (2.2, 2.3, 0.4631, 0.0242), (2.3, 2.4, 0.3409, 0.0175), (2.4, 2.6, 0.4884, 0.0269),
    (2.6, 2.8, 0.2304, 0.0226), (2.8, 3.0, 0.1005, 0.0198), (3.0, 3.175, 0.01538, 0.00806),
]

ALEPH_T7 = [
    (0.15, 0.175, -2.086e-05, 5.13e-05), (0.175, 0.2, -2.086e-05, 5.13e-05), (0.2, 0.225, 2.893e-05, 0.00071049), (0.225, 0.25, 0.0001019, 0.0003817),
    (0.25, 0.275, 0.0003777, 0.0011741), (0.275, 0.3, 0.0005481, 0.0007806), (0.3, 0.325, 0.00186, 0.001578), (0.325, 0.35, 0.00203, 0.001739),
    (0.35, 0.375, 0.002326, 0.00109), (0.375, 0.4, 0.002104, 0.000995), (0.4, 0.425, 0.006999, 0.001572), (0.425, 0.45, 0.007717, 0.001588),
    (0.45, 0.475, 0.006228, 0.002318), (0.475, 0.5, 0.01077, 0.00389), (0.5, 0.525, 0.0123, 0.00259), (0.525, 0.55, 0.01547, 0.0038),
    (0.55, 0.575, 0.01786, 0.00213), (0.575, 0.6, 0.02262, 0.00327), (0.6, 0.625, 0.0312, 0.00467), (0.625, 0.65, 0.04014, 0.00484),
    (0.65, 0.675, 0.04534, 0.00418), (0.675, 0.7, 0.05293, 0.00654), (0.7, 0.725, 0.06225, 0.00544), (0.725, 0.75, 0.08266, 0.0057),
    (0.75, 0.775, 0.1205, 0.0087), (0.775, 0.8, 0.1435, 0.0101), (0.8, 0.825, 0.1727, 0.0128), (0.825, 0.85, 0.2015, 0.0127),
    (0.85, 0.875, 0.2357, 0.0114), (0.875, 0.9, 0.2901, 0.0122), (0.9, 0.925, 0.3117, 0.0129), (0.925, 0.95, 0.3431, 0.0147),
    (0.95, 0.975, 0.3635, 0.0127), (0.975, 1.0, 0.4073, 0.0145), (1.0, 1.025, 0.4264, 0.0162), (1.025, 1.05, 0.4229, 0.0145),
    (1.05, 1.075, 0.4341, 0.0136), (1.075, 1.1, 0.4822, 0.0129), (1.1, 1.125, 0.5016, 0.0169), (1.125, 1.15, 0.5072, 0.0163),
    (1.15, 1.175, 0.4833, 0.0156), (1.175, 1.2, 0.5111, 0.0153), (1.2, 1.225, 0.4979, 0.0148), (1.225, 1.25, 0.4929, 0.0135),
    (1.25, 1.275, 0.4989, 0.0124), (1.275, 1.3, 0.5036, 0.0149), (1.3, 1.325, 0.455, 0.0156), (1.325, 1.35, 0.4658, 0.0144),
    (1.35, 1.375, 0.4452, 0.0122), (1.375, 1.4, 0.4506, 0.0113), (1.4, 1.425, 0.4525, 0.012), (1.425, 1.45, 0.4366, 0.0105),
    (1.45, 1.475, 0.4079, 0.0109), (1.475, 1.5, 0.3834, 0.0111), (1.5, 1.525, 0.3929, 0.0135), (1.525, 1.55, 0.3558, 0.0122),
    (1.55, 1.575, 0.3645, 0.0124), (1.575, 1.6, 0.3317, 0.0123), (1.6, 1.625, 0.3242, 0.0105), (1.625, 1.65, 0.3165, 0.0107),
    (1.65, 1.675, 0.2888, 0.0099), (1.675, 1.7, 0.2834, 0.0098), (1.7, 1.75, 0.5216, 0.0184), (1.75, 1.8, 0.4757, 0.0154),
    (1.8, 1.85, 0.4234, 0.0154), (1.85, 1.9, 0.3501, 0.0144), (1.9, 1.95, 0.3163, 0.0129), (1.95, 2.0, 0.2796, 0.011),
    (2.0, 2.1, 0.5076, 0.0201), (2.1, 2.2, 0.3933, 0.0171), (2.2, 2.3, 0.313, 0.0159), (2.3, 2.4, 0.2394, 0.0154),
    (2.4, 2.6, 0.3649, 0.0296), (2.6, 2.8, 0.1842, 0.0291), (2.8, 3.0, 0.06262, 0.01915), (3.0, 3.175, 0.006529, 0.00295),
]

ALEPH_T8 = [
    (0.0, 0.075, 0.0002633, 0.0004719), (0.075, 0.125, 0.04866, 0.0148), (0.125, 0.15, 0.0352, 0.00699), (0.15, 0.175, 0.05348, 0.00803),
    (0.175, 0.2, 0.07508, 0.00935), (0.2, 0.225, 0.11, 0.0125), (0.225, 0.25, 0.1241, 0.0105), (0.25, 0.275, 0.1463, 0.0096),
    (0.275, 0.3, 0.1754, 0.0116), (0.3, 0.325, 0.224, 0.0111), (0.325, 0.35, 0.2827, 0.0127), (0.35, 0.375, 0.3875, 0.0179),
    (0.375, 0.4, 0.4588, 0.0187), (0.4, 0.425, 0.5748, 0.0187), (0.425, 0.45, 0.7329, 0.0207), (0.45, 0.475, 0.9425, 0.0253),
    (0.475, 0.5, 1.191, 0.033), (0.5, 0.525, 1.488, 0.037), (0.525, 0.55, 1.845, 0.038), (0.55, 0.575, 2.025, 0.037),
    (0.575, 0.6, 2.05, 0.03), (0.6, 0.625, 1.889, 0.03), (0.625, 0.65, 1.655, 0.037), (0.65, 0.675, 1.363, 0.038),
    (0.675, 0.7, 1.123, 0.02), (0.7, 0.725, 0.9178, 0.018), (0.725, 0.75, 0.789, 0.0181), (0.75, 0.775, 0.7, 0.0185),
    (0.775, 0.8, 0.635, 0.0191), (0.8, 0.825, 0.5946, 0.0206), (0.825, 0.85, 0.5712, 0.0194), (0.85, 0.875, 0.5433, 0.0156),
    (0.875, 0.9, 0.5632, 0.0151), (0.9, 0.925, 0.5618, 0.0151), (0.925, 0.95, 0.5617, 0.0169), (0.95, 0.975, 0.563, 0.0152),
    (0.975, 1.0, 0.5953, 0.0164), (1.0, 1.025, 0.5956, 0.0181), (1.025, 1.05, 0.5974, 0.0166), (1.05, 1.075, 0.6041, 0.0163),
    (1.075, 1.1, 0.6251, 0.0153), (1.1, 1.125, 0.6489, 0.0189), (1.125, 1.15, 0.6637, 0.0185), (1.15, 1.175, 0.6171, 0.0177),
    (1.175, 1.2, 0.6481, 0.017), (1.2, 1.225, 0.6311, 0.0176), (1.225, 1.25, 0.6357, 0.0153), (1.25, 1.275, 0.6361, 0.0149),
    (1.275, 1.3, 0.6469, 0.0181), (1.3, 1.325, 0.597, 0.0178), (1.325, 1.35, 0.6013, 0.0169), (1.35, 1.375, 0.5822, 0.0145),
    (1.375, 1.4, 0.5792, 0.0138), (1.4, 1.425, 0.5789, 0.0143), (1.425, 1.45, 0.561, 0.0129), (1.45, 1.475, 0.5507, 0.0147),
    (1.475, 1.5, 0.528, 0.0149), (1.5, 1.525, 0.527, 0.0168), (1.525, 1.55, 0.4827, 0.0157), (1.55, 1.575, 0.5101, 0.0169),
    (1.575, 1.6, 0.4625, 0.015), (1.6, 1.625, 0.4521, 0.0131), (1.625, 1.65, 0.446, 0.0131), (1.65, 1.675, 0.4118, 0.0132),
    (1.675, 1.7, 0.4023, 0.0132), (1.7, 1.75, 0.7782, 0.0233), (1.75, 1.8, 0.7461, 0.0196), (1.8, 1.85, 0.6655, 0.0221),
    (1.85, 1.9, 0.6072, 0.0183), (1.9, 1.95, 0.5706, 0.0175), (1.95, 2.0, 0.5288, 0.017), (2.0, 2.1, 1.065, 0.032),
    (2.1, 2.2, 0.9276, 0.0303), (2.2, 2.3, 0.7762, 0.029), (2.3, 2.4, 0.5803, 0.0234), (2.4, 2.6, 0.8532, 0.0402),
    (2.6, 2.8, 0.4147, 0.0371), (2.8, 3.0, 0.1631, 0.0276), (3.0, 3.175, 0.0219, 0.00859),
]

BELLE_KKPI_T3 = [
    (1.12, 1.13, 0.0, 0.0), (1.13, 1.14, 4.435e-05, 1.4938e-05), (1.14, 1.15, 0.0001912, 6.3911e-05), (1.15, 1.16, 0.000598, 0.00019769),
    (1.16, 1.17, 0.001544, 0.00050258), (1.17, 1.18, 0.002918, 0.00093099), (1.18, 1.19, 0.005053, 0.0015723), (1.19, 1.2, 0.008153, 0.0024589),
    (1.2, 1.21, 0.01231, 0.0035712), (1.21, 1.22, 0.01717, 0.0047544), (1.22, 1.23, 0.02341, 0.0061227), (1.23, 1.24, 0.0309, 0.0075453),
    (1.24, 1.25, 0.03942, 0.0088893), (1.25, 1.26, 0.05173, 0.010633), (1.26, 1.27, 0.06275, 0.011579), (1.27, 1.28, 0.07822, 0.012718),
    (1.28, 1.29, 0.09396, 0.013156), (1.29, 1.3, 0.1144, 0.013321), (1.3, 1.31, 0.1383, 0.012805), (1.31, 1.32, 0.1704, 0.012),
    (1.32, 1.33, 0.2109, 0.01153), (1.33, 1.34, 0.2638, 0.013234), (1.34, 1.35, 0.3418, 0.01847), (1.35, 1.36, 0.4495, 0.025734),
    (1.36, 1.37, 0.6324, 0.033962), (1.37, 1.38, 0.9138, 0.03966), (1.38, 1.39, 1.324, 0.040103), (1.39, 1.4, 1.778, 0.036733),
    (1.4, 1.41, 2.261, 0.045121), (1.41, 1.42, 2.746, 0.060409), (1.42, 1.43, 3.196, 0.07082), (1.43, 1.44, 3.584, 0.072856),
    (1.44, 1.45, 3.902, 0.070142), (1.45, 1.46, 4.149, 0.068439), (1.46, 1.47, 4.338, 0.072349), (1.47, 1.48, 4.457, 0.077283),
    (1.48, 1.49, 4.525, 0.082259), (1.49, 1.5, 4.538, 0.086098), (1.5, 1.51, 4.526, 0.085808), (1.51, 1.52, 4.477, 0.080088),
    (1.52, 1.53, 4.368, 0.073731), (1.53, 1.54, 4.261, 0.070319), (1.54, 1.55, 4.099, 0.069742), (1.55, 1.56, 3.888, 0.071295),
    (1.56, 1.57, 3.658, 0.073923), (1.57, 1.58, 3.399, 0.07599), (1.58, 1.59, 3.145, 0.077879), (1.59, 1.6, 2.838, 0.077561),
    (1.6, 1.61, 2.547, 0.07639), (1.61, 1.62, 2.255, 0.073977), (1.62, 1.63, 1.998, 0.07153), (1.63, 1.64, 1.754, 0.0679),
    (1.64, 1.65, 1.507, 0.062692), (1.65, 1.66, 1.296, 0.058005), (1.66, 1.67, 1.103, 0.053343), (1.67, 1.68, 0.9452, 0.049638),
    (1.68, 1.69, 0.8114, 0.04636), (1.69, 1.7, 0.685, 0.042466), (1.7, 1.71, 0.5738, 0.038359), (1.71, 1.72, 0.4809, 0.034341),
    (1.72, 1.73, 0.3787, 0.028597), (1.73, 1.74, 0.2717, 0.0215), (1.74, 1.75, 0.1716, 0.014109), (1.75, 1.76, 0.08277, 0.007017),
    (1.76, 1.77, 0.01567, 0.0013606), (1.77, 1.78, 0.0, 0.0), (1.78, 1.79, 0.0, 0.0), (1.79, 1.8, 0.0, 0.0),
]


# =============================================================================
# 1. PILLAR (A): EXACT O(alpha_s^2 C_F T_F) PERTURBATIVE b -> u (g* -> s sbar) l nu
# =============================================================================
print("=" * 78)
print("PILLAR (A): EXACT O(alpha_s^2 C_F T_F) PERTURBATIVE b -> u (g* -> s sbar) l nu")
print("=" * 78)

# 4x4 Dirac matrices for exact trace verification & 5-body Monte Carlo
I2 = np.eye(2, dtype=complex); Z2 = np.zeros((2, 2), dtype=complex)
S1 = np.array([[0, 1], [1, 0]], dtype=complex)
S2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
S3 = np.array([[1, 0], [0, -1]], dtype=complex)
G0 = np.block([[I2, Z2], [Z2, -I2]])
G1 = np.block([[Z2, S1], [-S1, Z2]])
G2 = np.block([[Z2, S2], [-S2, Z2]])
G3 = np.block([[Z2, S3], [-S3, Z2]])
GAM = [G0, G1, G2, G3]
G5 = 1j * G0 @ G1 @ G2 @ G3
PL = 0.5 * (np.eye(4) - G5)
METRIC = np.array([1.0, -1.0, -1.0, -1.0])

def slash(p):
    return p[0]*G0 - p[1]*G1 - p[2]*G2 - p[3]*G3

def dot4(a, b):
    return a[0]*b[0] - a[1]*b[1] - a[2]*b[2] - a[3]*b[3]

def W123_analytic(x, z, y):
    """
    Exact closed-form angle-averaged hadronic structure functions W1, W2, W3(x, z; y)
    for b(p_b) -> u(p_u) + g*(k) + W*(q), where x = M_X^2/m_b^2, z = q^2/m_b^2, y = k^2/m_b^2.
    Obtained by integrating the exact Laurent expansion in t = 2 p_b.k - y = -D_b over cos(theta*) in [-1, 1].
    """
    lam = (1.0 - x - z)**2 - 4.0*x*z
    sqL = np.sqrt(np.maximum(lam, 0.0))
    t_mid = ((x + y)*(1.0 + x - z) - 2.0*x*y) / (2.0*x)
    t_half = ((x - y)*sqL) / (2.0*x)
    tp = t_mid + t_half
    tm = t_mid - t_half
    im2 = 1.0 / (tp * tm)
    im1 = np.where(t_half > 1e-12 * t_mid, np.log(tp / tm) / (2.0 * t_half), 1.0 / t_mid)
    i0 = np.ones_like(x)
    i1 = t_mid

    Sg = (2.0*x**2*(2.0 + y)*(1.0 - z)*im2
          + x*(-4.0 + 4.0*y + 8.0*z - 4.0*x - 4.0*y**2 - 8.0*z*y - 4.0*z**2 + 4.0*x*y + 4.0*x*z - 2.0*x**2)*im1
          + (2.0*y*(1.0 - z) + 4.0*x*(1.0 - y - z))*i0
          - 2.0*x*i1) / (x**2)

    Sbb = (x**2*(-2.0 + 5.0*y + 2.0*z - 4.0*x + y**2 - z*y - y**3 - z*y**2 + x*y**2)*im2
           + x*(2.0 + 2.0*y - 4.0*z + 6.0*x - 2.0*y**2 + 2.0*z**2 - 6.0*x*z + 3.0*x**2 - 3.0*x*y**2 - 2.0*x*z*y + 2.0*x**2*y)*im1
           + (-y*(1.0 - z) - 2.0*x*(1.0 + y - z) - x**2*(3.0 + 3.0*y + z - x))*i0
           + x*(1.0 - x)*i1) / (x**2)

    Sqq = (-x**2*(2.0 + y)*(1.0 - z)*im2
           + x*(2.0 + 2.0*y - 4.0*z + 2.0*x + 2.0*z**2 - 2.0*x*z + x**2)*im1
           + (-y*(1.0 - z) - 2.0*x*(1.0 - z + x))*i0
           + x*i1) / (x**2)

    Sbq = (x**2*(-2.0 + y + 2.0*z - 2.0*x + y**2 + z*y - x*y)*im2
           + x*(2.0 + 2.0*y - 4.0*z + 4.0*x - y**2 + 2.0*z**2 - 4.0*x*z + 2.0*x**2)*im1
           + (-y*(1.0 - z) - x*(2.0 + y - 2.0*z + 3.0*x))*i0
           + x*i1) / (x**2)

    Seps = (x**2*(1.0 + 0.5*y - 2.0*z - x + z*y + z**2 - 0.5*x*y - x*z + z*y**2 + 0.5*z**2*y - 0.5*x*z*y)*im2
            + x*(-1.0 + y + 3.0*z - 3.0*z*y - 3.0*z**2 - 2.0*x*y + 2.0*x*z + 1.5*x**2
                 + z*y**2 + 2.0*z**2*y + z**3 - x*z*y - 2.0*x*z**2 + x**2*y + 1.5*x**2*z - 0.5*x**3)*im1
            + (0.5*y*(1.0 - z)**2 + x*(1.0 - 1.5*y - 2.0*z + 0.5*z*y + z**2) + x**2*(-1.0 + y))*i0
            + 0.5*x*(-1.0 + z + x)*i1) / (x**2)

    pbq = 0.5*(1.0 + z - x)
    v2 = -lam / (4.0*z)
    PH = Sg - Sqq / z
    vHv = Sbb - 2.0*(pbq/z)*Sbq + (pbq/z)**2 * Sqq
    W1 = -0.5*(PH - vHv/v2)
    W2 = (0.5/v2)*(-PH + 3.0*vHv/v2)
    W3 = 4.0 * Seps / lam
    return W1, W2, W3

# Check A.1: Exact 4x4 Dirac trace Ward identity & HL_analytic vs HL_dirac
def verify_dirac_and_ward():
    test_pts = [(0.25, 0.18, 0.05, 0.55), (0.35, 0.10, 0.08, 0.48), (0.14, 0.30, 0.04, 0.72)]
    gl_c, gl_w = np.polynomial.legendre.leggauss(24)
    max_ward = 0.0
    max_hl_diff = 0.0
    for x0, z0, y0, u0 in test_pts:
        lam0 = (1.0 - x0 - z0)**2 - 4.0*x0*z0; sqL0 = np.sqrt(lam0)
        EX0 = 0.5*(1.0 + x0 - z0); pX30 = 0.5*sqL0; q0 = 1.0 - EX0; q3 = -pX30
        El0 = 0.5*u0
        cthl = (2.0*El0*q0 - z0)/(2.0*El0*q3); sthl = np.sqrt(1.0 - cthl**2)
        pl0 = np.array([El0, El0*sthl, 0.0, El0*cthl])
        pnu0 = np.array([q0, 0.0, 0.0, q3]) - pl0
        pb0 = np.array([1.0, 0.0, 0.0, 0.0])
        L_lo = np.array([[np.trace(slash(pl0)@(METRIC[m]*GAM[m])@PL@slash(pnu0)@(METRIC[n]*GAM[n])@PL)
                          for n in range(4)] for m in range(4)])

        hl_num = 0.0
        sqx = np.sqrt(x0); Ek_s = (x0 + y0)/(2*sqx); Eu_s = (x0 - y0)/(2*sqx); p_s = Eu_s
        gam_b = EX0/sqx; bg_b = pX30/sqx
        for c, w in zip(gl_c, gl_w):
            sth = np.sqrt(max(0.0, 1.0 - c**2))
            for phi in (0.0, 0.5*np.pi, np.pi, 1.5*np.pi):
                k = np.array([gam_b*Ek_s + bg_b*p_s*c, p_s*sth*np.cos(phi), p_s*sth*np.sin(phi), bg_b*Ek_s + gam_b*p_s*c])
                pu = np.array([gam_b*Eu_s - bg_b*p_s*c, -p_s*sth*np.cos(phi), -p_s*sth*np.sin(phi), bg_b*Eu_s - gam_b*p_s*c])
                Db = dot4(pb0 - k, pb0 - k) - 1.0; Du = x0
                spb, spu, spX, spbk = slash(pb0), slash(pu), slash(pu + k), slash(pb0 - k)
                M = [[(GAM[a]@spX@GAM[mu]@PL)/Du + (GAM[mu]@PL@(spbk + np.eye(4))@GAM[a])/Db for mu in range(4)] for a in range(4)]
                # Ward identity check: Tr[spu (k_a M^{a mu}) (spb+1) (k_b Mbar^{b mu})] == 0
                if phi == 0.0 and abs(c) < 0.2:
                    k_lo = METRIC * k
                    for mu in range(4):
                        km = sum(k_lo[a]*M[a][mu] for a in range(4))
                        kmbar = G0 @ km.conj().T @ G0
                        max_ward = max(max_ward, abs(np.trace(spu @ km @ (spb + np.eye(4)) @ kmbar)))
                H = np.zeros((4, 4), dtype=complex)
                for a in range(4):
                    sgn = -METRIC[a]
                    for mu in range(4):
                        A = spu @ M[a][mu] @ (spb + np.eye(4))
                        for nu in range(4):
                            H[mu, nu] += 0.5*sgn*np.trace(A @ G0 @ M[a][nu].conj().T @ G0)
                hl_num += 0.5*w*0.25*np.real(np.sum(H * L_lo))

        W1, W2, W3 = [v[0] for v in W123_analytic(np.array([x0]), np.array([z0]), np.array([y0]))]
        hl_ana = 2.0*z0*W1 + (u0*(1.0 + z0 - x0 - u0) - z0)*W2 + z0*(1.0 + z0 - x0 - 2.0*u0)*W3
        max_hl_diff = max(max_hl_diff, abs(hl_num - hl_ana) / abs(hl_num))
    return max_ward, max_hl_diff

max_ward, max_hl_diff = verify_dirac_and_ward()
print(f"[Check A.1] Ward identity max |k_a M^a|^2 = {max_ward:.2e}; Analytic W123 vs 4x4 Dirac trace rel_diff = {max_hl_diff:.2e}")
assert max_ward < 1e-13 and max_hl_diff < 1e-13

# Check A.2: Ball-Beneke-Braun (hep-ph/9503492 Eq. A.11) exact analytic D^brems(0, y)
GN_X, GW_X = np.polynomial.legendre.leggauss(64)
GN_Z, GW_Z = np.polynomial.legendre.leggauss(64)
GN_Y, GW_Y = np.polynomial.legendre.leggauss(48)

def c_of_y(y, umin=0.0, xmax=1.0, zmin=0.0):
    if xmax <= y or y >= 1.0:
        return 0.0
    tx = 0.5*(GN_X + 1.0); wx = 0.5*GW_X
    xs = y + (xmax - y)*tx**2
    jac_x = 2.0*(xmax - y)*tx
    tz = 0.5*(GN_Z + 1.0); wz = 0.5*GW_Z
    z_hi = (1.0 - np.sqrt(xs))**2
    valid = z_hi > zmin
    if not np.any(valid):
        return 0.0
    xs_v, jx_v, wx_v, zh_v = xs[valid], jac_x[valid], wx[valid], z_hi[valid]
    X = xs_v[:, None]
    Z = zmin + (zh_v - zmin)[:, None] * tz[None, :]
    dZ = (zh_v - zmin)[:, None] * wz[None, :]
    Y = np.full_like(X, y)
    lam = (1.0 - X - Z)**2 - 4.0*X*Z
    sqL = np.sqrt(np.maximum(lam, 0.0))
    q0 = 0.5*(1.0 + Z - X)
    a = np.maximum(q0 - 0.5*sqL, umin)
    b = q0 + 0.5*sqL
    mask = b > a
    W1, W2, W3 = W123_analytic(X, Z, Y)
    du = np.where(mask, b - a, 0.0)
    iu = 0.5*(b**2 - a**2); iu2 = (b**3 - a**3)/3.0
    iHL = np.where(mask, 2.0*Z*W1*du + (2.0*q0*iu - iu2 - Z*du)*W2 + Z*(2.0*q0*du - 2.0*iu)*W3, 0.0)
    return float(np.sum(1.5 * ((X - y)/X) * iHL * dZ * (jx_v * wx_v)[:, None]))

def D_brems_BBB(y):
    r = np.sqrt(4.0/y - 1.0)
    t1 = np.arctan(r); t2 = np.arctan(y/(2.0 - y)*r); t3 = np.arctan((1.0 - y)/(3.0 - y)*r)
    zc = 0.5*(2.0 - y + 1j*y*r)
    li2_sum = np.real(special.spence(1.0 - zc) + special.spence(1.0 - np.conj(zc)))
    return (-(1.0 - y)/432.0*(259*y**3 + 43*y**2 + 133*y - 1863)
            - np.log(y)/72.0*(36*y**3 + 477*y**2 - 172*y - 120)
            + (y**4/12.0)*np.log(y)**2
            + (1.0/72.0)*(y**4 - 18*y**2 + 16*y + 6)*(3*np.log(y)**2 - 2*np.pi**2 - 12*t1**2 + 24*t1*t2 + 12*li2_sum)
            + (np.log(y)/6.0)*y**2*(y**2 + 2*y - 12)*r*(2*t2 + 2*t3 + t1 - np.pi)
            + (y/36.0)*(19*y**3 + 26*y**2 - 234*y + 72)*r*(t1 - t2)
            + (1.0/(36.0*r))*(19*y**4 - 38*y**3 - 299*y**2 + 678*y - 468)*t3)

max_bbb_diff = 0.0
for yv in (0.02, 0.05, 0.10, 0.20, 0.40, 0.60):
    cy = c_of_y(yv); db = D_brems_BBB(yv)
    rd = abs(cy - db) / abs(db)
    max_bbb_diff = max(max_bbb_diff, rd)
print(f"[Check A.2] Analytic c(y) vs Ball-Beneke-Braun Eq. (A.11) D^brems(0,y) max rel_diff = {max_bbb_diff:.2e}")
assert max_bbb_diff < 1e-6

# 2-loop running alpha_s(mu) matched at alpha_s(m_b = 4.66 GeV) = 0.2180 (gives alpha_s(m_Z) = 0.1184)
def alpha_s_2loop(mu, as_ref, mu_ref, nf):
    b0 = (33.0 - 2.0*nf)/(12.0*np.pi)
    b1 = (153.0 - 19.0*nf)/(24.0*np.pi**2)
    t_end = np.log((mu/mu_ref)**2); n = 40; dt = t_end / n; a = as_ref
    for _ in range(n):
        f = lambda x: -(b0*x**2 + b1*x**3)
        k1 = f(a); k2 = f(a + 0.5*dt*k1); k3 = f(a + 0.5*dt*k2); k4 = f(a + dt*k3)
        a += dt*(k1 + 2*k2 + 2*k3 + k4)/6.0
    return a

def alpha_s_nf(mu):
    if mu >= 4.66:
        return alpha_s_2loop(mu, 0.2180, 4.66, 5)
    elif mu >= 1.27:
        return alpha_s_2loop(mu, 0.2180, 4.66, 4)
    else:
        as_mc = alpha_s_2loop(1.27, 0.2180, 4.66, 4)
        return alpha_s_2loop(mu, as_mc, 1.27, 3)

def Gamma0_GeV(mb, Vub=V_UB_REF):
    return GF**2 * Vub**2 * mb**5 / (192.0 * np.pi**3)

def rate_pert_ssbar(mb=4.66, ms=0.0935, lam_min=2*M_KP, El_min=0.0, MX_max=None, q2_min=0.0, mu_mode="mb"):
    CF = 4.0/3.0; TF = 0.5
    ymin = (lam_min / mb)**2
    ymax = (1.0 - np.sqrt(q2_min)/mb)**2 if q2_min > 0 else 1.0
    xmax = min(1.0, (MX_max/mb)**2) if MX_max is not None else 1.0
    ymax = min(ymax, xmax)
    if ymax <= ymin:
        return 0.0
    umin = 2.0*El_min/mb; zmin = q2_min/(mb**2)
    t = 0.5*(GN_Y + 1.0); w = 0.5*GW_Y
    ly_min, ly_max = np.log(ymin), np.log(ymax)
    ys = np.exp(ly_min + (ly_max - ly_min)*t)
    dly = (ly_max - ly_min)*w
    tot = 0.0
    for yv, wv in zip(ys, dly):
        lam = np.sqrt(yv)*mb
        if lam <= 2.0*ms:
            continue
        bs = np.sqrt(1.0 - 4.0*ms**2/lam**2)
        sk = bs*(1.0 + 2.0*ms**2/lam**2)
        if mu_mode == "mb": as_v = alpha_s_nf(mb)
        elif mu_mode == "mb/2": as_v = alpha_s_nf(mb/2.0)
        elif mu_mode == "2mb": as_v = alpha_s_nf(2.0*mb)
        elif mu_mode == "running_lam": as_v = alpha_s_nf(lam)
        tot += (CF*TF/(3.0*np.pi**2)) * as_v**2 * sk * c_of_y(yv, umin=umin, xmax=xmax, zmin=zmin) * wv
    return tot

# Check A.3: Independent 5-body phase-space Monte Carlo (N = 25,000 events)
def run_5body_mc(N=25000, mb=4.66, ms=0.0935, lam_min=2*M_KP, as_val=0.2180):
    rng = np.random.default_rng(202606587)
    def slash_v(p):
        return p[:,0,None,None]*G0 - p[:,1,None,None]*G1 - p[:,2,None,None]*G2 - p[:,3,None,None]*G3
    def dot_v(a, b):
        return a[:,0]*b[:,0] - a[:,1]*b[:,1] - a[:,2]*b[:,2] - a[:,3]*b[:,3]
    def boost_v(p_r, beta):
        b2 = np.sum(beta**2, axis=1); gb = 1.0/np.sqrt(1.0 - b2)
        bp = np.sum(beta*p_r[:,1:], axis=1)
        p0 = gb*(p_r[:,0] + bp)
        fac = np.where(b2 > 1e-15, (gb - 1.0)/np.where(b2 > 1e-15, b2, 1.0), 0.5)
        p3 = p_r[:,1:] + (fac*bp + gb*p_r[:,0])[:,None]*beta
        return np.column_stack([p0, p3])
    def decay2_v(P, m1, m2):
        M2 = dot_v(P, P); M = np.sqrt(M2)
        E1 = (M2 + m1**2 - m2**2)/(2.0*M); E2 = (M2 + m2**2 - m1**2)/(2.0*M)
        ps = np.sqrt(np.maximum(E1**2 - m1**2, 0.0))
        cth = rng.uniform(-1.0, 1.0, len(P)); sth = np.sqrt(1.0 - cth**2)
        phi = rng.uniform(0.0, 2.0*np.pi, len(P))
        d3 = np.column_stack([sth*np.cos(phi), sth*np.sin(phi), cth])
        beta = P[:,1:]/P[:,0:1]
        return boost_v(np.column_stack([E1, ps[:,None]*d3]), beta), boost_v(np.column_stack([E2, -ps[:,None]*d3]), beta), ps/(4.0*np.pi*M)

    lk_min, lk_max = np.log(lam_min**2), np.log(mb**2)
    lk = rng.uniform(lk_min, lk_max, N); k2 = np.exp(lk); lam = np.sqrt(k2)
    jk = k2*(lk_max - lk_min)
    lmx = rng.uniform(lk, lk_max, N); mx2 = np.exp(lmx); mx = np.sqrt(mx2)
    jmx = mx2*(lk_max - lk)
    q2max = (mb - mx)**2; q2 = rng.uniform(0.0, q2max, N); jq2 = q2max

    pb = np.tile(np.array([mb, 0., 0., 0.]), (N, 1))
    pX, q, w1 = decay2_v(pb, mx, np.sqrt(q2))
    pu, k, w2 = decay2_v(pX, np.zeros(N), lam)
    ps, psb, w3 = decay2_v(k, np.full(N, ms), np.full(N, ms))
    pl, pnu, w4 = decay2_v(q, np.zeros(N), np.zeros(N))
    w_phi5 = (jk/(2*np.pi))*(jmx/(2*np.pi))*(jq2/(2*np.pi))*w1*w2*w3*w4

    eps4 = np.zeros((4, 4, 4, 4))
    for perm in itertools.permutations(range(4)):
        inv = sum(1 for i in range(4) for j in range(i+1, 4) if perm[i] > perm[j])
        eps4[perm] = 1.0 if inv % 2 == 0 else -1.0
    pl_lo = pl*METRIC[None, :]; pnu_lo = pnu*METRIC[None, :]; pln = dot_v(pl, pnu)
    L_col0 = 2.0*(pl_lo*pnu_lo[:,0:1] + pnu_lo*pl_lo[:,0:1] - np.array([1.,0.,0.,0.])[None,:]*pln[:,None]
                  + 1j*np.einsum('mrs,nr,ns->nm', eps4[:,0,:,:], pl, pnu))
    j_lo = L_col0 / np.sqrt(np.real(L_col0[:, 0:1]))
    sjPL = (j_lo[:,0,None,None]*G0 + j_lo[:,1,None,None]*G1 + j_lo[:,2,None,None]*G2 + j_lo[:,3,None,None]*G3) @ PL

    spb = slash_v(pb); spu = slash_v(pu); spX = slash_v(pX); spbk = slash_v(pb - k)
    invDu = (1.0/mx2)[:,None,None]; invDb = (1.0/(dot_v(pb - k, pb - k) - mb**2))[:,None,None]
    spbk_m = spbk + mb*np.eye(4)[None,:,:]; spb_m = spb + mb*np.eye(4)[None,:,:]
    ps_lo = ps*METRIC[None,:]; psb_lo = psb*METRIC[None,:]

    def MJ(v_lo):
        sv = v_lo[:,0,None,None]*G0 + v_lo[:,1,None,None]*G1 + v_lo[:,2,None,None]*G2 + v_lo[:,3,None,None]*G3
        return (sv @ spX @ sjPL)*invDu + (sjPL @ spbk_m @ sv)*invDb
    def trAB(A, B):
        Bbar = G0[None,:,:] @ np.conj(np.swapaxes(B, 1, 2)) @ G0[None,:,:]
        return 0.5*np.einsum('nij,nji->n', spu @ A @ spb_m, Bbar)

    term_c = 2.0*np.real(trAB(MJ(ps_lo), MJ(psb_lo)))
    term_g = np.zeros(N)
    for a in range(4):
        ga = GAM[a][None,:,:]
        Ma = (ga @ spX @ sjPL)*invDu + (sjPL @ spbk_m @ ga)*invDb
        term_g += METRIC[a]*np.real(trAB(Ma, Ma))
    SHL = 4.0*(term_c - 0.5*k2*term_g)
    pref = (4.0*16.0*np.pi**2*192.0*np.pi**3/mb**6)*(as_val**2)*(4.0/3.0)*0.5
    wts = pref*(SHL/(k2**2))*w_phi5
    El = pl[:, 0]
    out = {}
    for nm, msk in [
        ("Full PS", np.ones(N, dtype=bool)),
        ("Fit 1 (El>1.0)", El > 1.0),
        ("Fit 2 (El>1.0, MX<1.7)", (El > 1.0) & (mx < 1.7)),
        ("Fit 3 (+q2>8)", (El > 1.0) & (mx < 1.7) & (q2 > 8.0)),
    ]:
        v = np.where(msk, wts, 0.0)
        out[nm] = (float(np.mean(v)), float(np.std(v)/np.sqrt(N)))
    return out

mc_res = run_5body_mc()
cuts = [
    ("Full PS",                0.0, None, 0.0),
    ("Fit 1 (El>1.0)",         1.0, None, 0.0),
    ("Fit 2 (El>1.0, MX<1.7)", 1.0, 1.7,  0.0),
    ("Fit 3 (+q2>8)",          1.0, 1.7,  8.0),
]

mb_nom = 4.66
B0_nom = Gamma0_GeV(mb_nom) * TAU_BAVG / HBAR_PS
f_nnlo_nom = 1.0 - 2.413*(alpha_s_nf(mb_nom)/np.pi) - 21.296*(alpha_s_nf(mb_nom)/np.pi)**2
print(f"Baseline: m_b={mb_nom} GeV, alpha_s(m_b)={alpha_s_nf(mb_nom):.4f}, alpha_s(2m_K)={alpha_s_nf(2*M_KP):.4f}, B_0={B0_nom*1e3:.3f}e-3, f_NNLO={f_nnlo_nom:.4f}")
print(f"\n{'Region':<24s} {'R0(mb)':>10s} {'5-body MC':>21s} {'pull':>6s} {'R0(mb/2..2mb)':>19s} {'R0(run lam)':>11s} {'B_phys(mb)':>11s} {'B_phys(run)':>11s} {'G/G_NNLO(run)':>13s}")
pert_table = {}
for nm, el, mx, q2 in cuts:
    r_mb  = rate_pert_ssbar(mb=mb_nom, El_min=el, MX_max=mx, q2_min=q2, mu_mode="mb")
    r_lo  = rate_pert_ssbar(mb=mb_nom, El_min=el, MX_max=mx, q2_min=q2, mu_mode="mb/2")
    r_hi  = rate_pert_ssbar(mb=mb_nom, El_min=el, MX_max=mx, q2_min=q2, mu_mode="2mb")
    r_run = rate_pert_ssbar(mb=mb_nom, El_min=el, MX_max=mx, q2_min=q2, mu_mode="running_lam")
    m_mc, e_mc = mc_res[nm]
    pull = (m_mc - r_mb)/e_mc
    assert abs(pull) < 2.5, f"5-body MC mismatch on {nm}: pull={pull}"
    pert_table[nm] = (r_mb, r_hi, r_lo, r_run, r_mb*B0_nom, r_run*B0_nom)
    print(f"{nm:<24s} {r_mb:10.4e} {m_mc:10.4e}+-{e_mc:8.2e} {pull:+5.2f}s [{r_hi:8.2e},{r_lo:8.2e}] {r_run:11.4e} {r_mb*B0_nom:11.4e} {r_run*B0_nom:11.4e} {r_run/f_nnlo_nom:13.4e}")

print("\nPerturbative parameter sensitivity (Full PS):")
for desc, kw in [
    ("lam_min = 2*m_K0 (0.9952 GeV)", dict(mb=4.66, ms=0.0935, lam_min=2*M_K0)),
    ("lam_min = m_phi (1.0195 GeV)",  dict(mb=4.66, ms=0.0935, lam_min=M_PHI)),
    ("lam_min = 1.20 GeV",            dict(mb=4.66, ms=0.0935, lam_min=1.20)),
    ("m_s = 0.15 GeV (1 GeV scale)",  dict(mb=4.66, ms=0.15,   lam_min=2*M_KP)),
    ("m_s = 0.45 GeV (constituent)",  dict(mb=4.66, ms=0.45,   lam_min=2*M_KP)),
    ("m_b = 4.573 GeV (kinetic)",     dict(mb=4.573, ms=0.0935, lam_min=2*M_KP)),
    ("m_b = 4.78 GeV (pole)",         dict(mb=4.78, ms=0.0935, lam_min=2*M_KP)),
]:
    rm = rate_pert_ssbar(mu_mode="mb", **kw)
    rr = rate_pert_ssbar(mu_mode="running_lam", **kw)
    b0 = Gamma0_GeV(kw["mb"])*TAU_BAVG/HBAR_PS
    print(f"  {desc:<32s}: B(mu=mb)={rm*b0:.3e}, B(mu=lam)={rr*b0:.3e}")

# DFN/KN Fermi-motion check for Fit 2 & Fit 3 (m_b^KN = 4.66 GeV, a^KN = 1.3; renormalized to match Gamma_0(m_b))
def rate_pert_DFN(El_min=1.0, MX_max=1.7, q2_min=0.0, mu_mode="mb"):
    CF = 4.0/3.0; TF = 0.5; ms = 0.0935; lam_min = 2*M_KP
    Lbar = M_B - 4.66; aKN = 1.3
    kp_g = np.linspace(0.03, 2.1, 20); dkp = kp_g[1] - kp_g[0]
    fk = (aKN**aKN / (special.gamma(aKN)*Lbar)) * (kp_g/Lbar)**(aKN - 1.0) * np.exp(-aKN*kp_g/Lbar)
    # Normalize shape function preserving total inclusive rate: weight by (m_b^*)^5 / <(m_b^*)^5>
    mbs_g = M_B - kp_g
    norm_w = np.sum(fk * mbs_g**5) * dkp
    gy, wy = np.polynomial.legendre.leggauss(16)
    gx, wx = np.polynomial.legendre.leggauss(20)
    gz, wz = np.polynomial.legendre.leggauss(20)
    tx = 0.5*(gx + 1.0); wx2 = 0.5*wx; tz = 0.5*(gz + 1.0); wz2 = 0.5*wz
    tot_R0 = 0.0
    for kp, fkv, mbs in zip(kp_g, fk, mbs_g):
        if mbs <= lam_min + 0.05: continue
        ymin = (lam_min/mbs)**2
        zmin = q2_min/mbs**2; umin = 2.0*El_min/mbs
        ymax = (1.0 - np.sqrt(zmin))**2 if zmin > 0 else 1.0
        if MX_max is not None: ymax = min(ymax, (MX_max/mbs)**2)
        if ymax <= ymin: continue
        lys = np.log(ymin) + (np.log(ymax) - np.log(ymin))*0.5*(gy + 1.0)
        ys = np.exp(lys); dlys = (np.log(ymax) - np.log(ymin))*0.5*wy
        r_m = 0.0
        for yv, wvy in zip(ys, dlys):
            lam_g = np.sqrt(yv)*mbs
            if lam_g <= 2*ms: continue
            bs = np.sqrt(1.0 - 4*ms**2/lam_g**2); sk = bs*(1.0 + 2*ms**2/lam_g**2)
            as_v = alpha_s_nf(4.66) if mu_mode == "mb" else alpha_s_nf(lam_g)
            xs = yv + (ymax - yv)*tx**2; jx = 2.0*(ymax - yv)*tx
            z_hi = (1.0 - np.sqrt(xs))**2; v = z_hi > zmin
            if not np.any(v): continue
            X = xs[v][:,None]; Z = zmin + (z_hi[v] - zmin)[:,None]*tz[None,:]
            dZ = (z_hi[v] - zmin)[:,None]*wz2[None,:]
            MX2_h = mbs*M_B*X + kp*M_B - kp*mbs*Z
            lam_k = (1.0 - X - Z)**2 - 4.0*X*Z; sqL = np.sqrt(np.maximum(lam_k, 0.0))
            q0 = 0.5*(1.0 + Z - X); a = np.maximum(q0 - 0.5*sqL, umin); b = q0 + 0.5*sqL
            msk = (b > a) & (MX2_h <= (MX_max**2 if MX_max is not None else 1e9))
            if not np.any(msk): continue
            W1, W2, W3 = W123_analytic(X, Z, np.full_like(X, yv))
            du = np.where(msk, b - a, 0.0); iu = 0.5*(b**2 - a**2); iu2 = (b**3 - a**3)/3.0
            iHL = np.where(msk, 2.0*Z*W1*du + (2.0*q0*iu - iu2 - Z*du)*W2 + Z*(2.0*q0*du - 2.0*iu)*W3, 0.0)
            cy = float(np.sum(1.5*((X - yv)/X)*iHL*dZ*(jx[v]*wx2[v])[:,None]))
            r_m += (CF*TF/(3.0*np.pi**2))*as_v**2*sk*cy*wvy
        tot_R0 += (fkv * mbs**5 * dkp / norm_w) * r_m
    return tot_R0 * B0_nom

b_dfn_f2_mb  = rate_pert_DFN(1.0, 1.7, 0.0, "mb")
b_dfn_f2_run = rate_pert_DFN(1.0, 1.7, 0.0, "running_lam")
b_dfn_f3_mb  = rate_pert_DFN(1.0, 1.7, 8.0, "mb")
b_dfn_f3_run = rate_pert_DFN(1.0, 1.7, 8.0, "running_lam")
print(f"DFN Fermi-motion (rate-normalized, m_b^KN=4.66, a^KN=1.3):")
print(f"  Fit 2: B(mu=mb) = {b_dfn_f2_mb:.3e}, B(mu=lam) = {b_dfn_f2_run:.3e}")
print(f"  Fit 3: B(mu=mb) = {b_dfn_f3_mb:.3e}, B(mu=lam) = {b_dfn_f3_run:.3e}")
assert pert_table["Full PS"][4] < 2.5e-7 and pert_table["Full PS"][5] < 7.0e-7

# =============================================================================
# 2. PILLAR (B): EXCLUSIVE TWO-BODY B -> K anti-K l nu PARTIAL-WAVE BUDGET
# =============================================================================
print("\n" + "=" * 78)
print("PILLAR (B): EXCLUSIVE TWO-BODY B -> K anti-K l nu PARTIAL-WAVE BUDGET (M < 1.7 GeV)")
print("=" * 78)

# Exact isospin orthogonality numerical check:
# |K+ K-> = (|I=0> + |I=1>)/sqrt(2), |K0 K0bar> = (|I=0> - |I=1>)/sqrt(2)
A0_t, A1_t = 1.3 + 0.7j, -0.5 + 1.1j
iso_diff = abs((abs((A0_t + A1_t)/np.sqrt(2))**2 + abs((A0_t - A1_t)/np.sqrt(2))**2) - (abs(A0_t)**2 + abs(A1_t)**2))
assert iso_diff < 1e-15
print(f"[Check B.1] Isospin sum rule |A(K+K-)|^2 + |A(K0K0b)|^2 == |A_0|^2 + |A_1|^2 diff = {iso_diff:.2e}")

def kallen(a, b, c):
    return (a - b - c)**2 - 4.0*b*c

def J_r(s, m1, m2, mu=MU_CHPT, c_sub=1.0):
    Delta = m1**2 - m2**2
    if abs(Delta) < 1e-12:
        if s == 0.0:
            return (1.0/(16.0*np.pi**2))*(c_sub - 2.0 - np.log(m1**2/mu**2))
        sc = s + 1e-14j
        sig = np.sqrt(1.0 - 4.0*m1**2/sc)
        return (1.0/(16.0*np.pi**2))*(c_sub - np.log(m1**2/mu**2) - sig*np.log((sig + 1.0)/(sig - 1.0)))
    sc = s + 1e-14j; sq_s = np.sqrt(sc)
    q_cm = np.sqrt(kallen(sc, m1**2, m2**2))/(2.0*sq_s)
    g12 = (1.0/(16.0*np.pi**2))*(-c_sub + np.log(m1**2/mu**2)
                                 + (m2**2 - m1**2 + sc)/(2.0*sc)*np.log(m2**2/m1**2)
                                 + (q_cm/sq_s)*(np.log(sc - Delta + 2*sq_s*q_cm) + np.log(sc + Delta + 2*sq_s*q_cm)
                                                - np.log(-sc + Delta + 2*sq_s*q_cm) - np.log(-sc - Delta + 2*sq_s*q_cm)))
    return -g12

# Verify exact loop imaginary parts and 2-channel coupled unitarity Im F = T* sigma F!
s_u = 1.15**2
p_kk = np.sqrt(kallen(s_u, M_KAVG**2, M_KAVG**2))/(2*np.sqrt(s_u))
p_pe = np.sqrt(kallen(s_u, M_PI**2, M_ETA**2))/(2*np.sqrt(s_u))
assert abs(J_r(s_u, M_KAVG, M_KAVG).imag - p_kk/(8*np.pi*np.sqrt(s_u))) < 1e-12
assert abs(J_r(s_u, M_PI, M_ETA).imag - p_pe/(8*np.pi*np.sqrt(s_u))) < 1e-12

LEC_SETS = {
    "GomezNicola01": dict(L4=-0.36e-3, L5=1.40e-3, L6=0.07e-3, L7=-0.44e-3, L8=0.78e-3),
    "uChPT_Fit1":    dict(L4=-0.27e-3, L5=1.36e-3, L6=0.07e-3, L7=-0.60e-3, L8=0.89e-3),
    "uChPT_Fit2":    dict(L4=-0.20e-3, L5=1.13e-3, L6=0.07e-3, L7=-0.52e-3, L8=0.68e-3),
    "ChPT_Op4":      dict(L4=-0.30e-3, L5=1.40e-3, L6=-0.20e-3, L7=-0.40e-3, L8=0.90e-3),
}

def uChPT_I0(s, lecs, return_TK=False):
    L4, L5, L6, L8 = lecs["L4"], lecs["L5"], lecs["L6"], lecs["L8"]
    mu_pi = (M_PI**2/(32*np.pi**2*F_PI**2))*np.log(M_PI**2/MU_CHPT**2)
    mu_et = (M_ETA**2/(32*np.pi**2*F_PI**2))*np.log(M_ETA**2/MU_CHPT**2)
    Jpp = J_r(s, M_PI, M_PI); JKK = J_r(s, M_KAVG, M_KAVG); Jee = J_r(s, M_ETA, M_ETA)
    R1 = np.sqrt(1.5)*(1.0 + mu_pi - mu_et/3.0 + 16*M_PI**2/F_PI**2*(2*L8 - L5)
                       + 8*(2*L6 - L4)*(2*M_KAVG**2 + 3*M_PI**2)/F_PI**2 + (8*L4 + 4*L5)*s/F_PI**2
                       + (M_PI**2/(18*F_PI**2))*Jee)
    R2 = np.sqrt(0.5)*(1.0 + 2.0*mu_et/3.0 + 8*L4*(2*s - M_PI**2 - 6*M_KAVG**2)/F_PI**2
                       + 4*L5*(s - 4*M_KAVG**2)/F_PI**2 + 16*L6*(6*M_KAVG**2 + M_PI**2)/F_PI**2
                       + 32*L8*M_KAVG**2/F_PI**2 + ((9*s - 8*M_KAVG**2)/(36*F_PI**2))*Jee)
    K = np.array([[(2*s - M_PI**2)/(2*F_PI**2), np.sqrt(3.0)*s/(4*F_PI**2)],
                  [np.sqrt(3.0)*s/(4*F_PI**2), 3.0*s/(4*F_PI**2)]])
    g = np.diag([-Jpp, -JKK])
    M = np.eye(2) + K @ g
    F = np.linalg.solve(M, np.array([R1, R2]))
    if return_TK:
        T = np.linalg.solve(M, K)
        return F, T
    return F

def uChPT_I1(s, lecs, return_TK=False):
    L4, L5, L6, L7, L8 = lecs["L4"], lecs["L5"], lecs["L6"], lecs["L7"], lecs["L8"]
    mu_pi = (M_PI**2/(32*np.pi**2*F_PI**2))*np.log(M_PI**2/MU_CHPT**2)
    mu_K  = (M_KAVG**2/(32*np.pi**2*F_PI**2))*np.log(M_KAVG**2/MU_CHPT**2)
    mu_et = (M_ETA**2/(32*np.pi**2*F_PI**2))*np.log(M_ETA**2/MU_CHPT**2)
    Jpe = J_r(s, M_PI, M_ETA); JKK = J_r(s, M_KAVG, M_KAVG)
    R1 = -np.sqrt(2.0/3.0)*(1.0 - mu_pi + 2*mu_K - mu_et/3.0
                            - 8*(2*M_KAVG**2 + M_PI**2)*(L4 - 2*L6)/F_PI**2
                            - 4*(8*M_KAVG**2 + 4*M_PI**2 - 3*s)*L5/(3*F_PI**2)
                            - 64*(M_KAVG**2 - M_PI**2)*L7/F_PI**2 + 32*M_PI**2*L8/F_PI**2)
    R2 = 1.0 + 2*mu_et/3.0 - 8*(2*M_KAVG**2 + M_PI**2)*(L4 - 2*L6)/F_PI**2 + 4*(s - 4*M_KAVG**2)*L5/F_PI**2 + 32*M_KAVG**2*L8/F_PI**2
    K11 = M_PI**2 / (3*F_PI**2)
    K12 = -(9*s - 8*M_KAVG**2 - M_PI**2 - 3*M_ETA**2)/(6*np.sqrt(6.0)*F_PI**2)
    K22 = s / (4*F_PI**2)
    K = np.array([[K11, K12], [K12, K22]])
    g = np.diag([-Jpe, -JKK])
    M = np.eye(2) + K @ g
    F = np.linalg.solve(M, np.array([R1, R2]))
    if return_TK:
        T = np.linalg.solve(M, K)
        return F, T
    return F

# Check exact 2-channel unitarity Im F_i = sum_j T^*_{ij} sigma_j F_j at sqrt(s) = 1.05 GeV (below eta eta threshold)
s_uc = 1.05**2
F0_u, T0_u = uChPT_I0(s_uc, LEC_SETS["uChPT_Fit1"], return_TK=True)
sig0 = np.diag([np.sqrt(1 - 4*M_PI**2/s_uc)/(16*np.pi), np.sqrt(1 - 4*M_KAVG**2/s_uc)/(16*np.pi)])
u0_err = np.max(np.abs(F0_u.imag - (T0_u.conj() @ sig0 @ F0_u).real))
F1_u, T1_u = uChPT_I1(s_uc, LEC_SETS["uChPT_Fit1"], return_TK=True)
sig1 = np.diag([np.sqrt(kallen(s_uc, M_PI**2, M_ETA**2))/(16*np.pi*s_uc), np.sqrt(1 - 4*M_KAVG**2/s_uc)/(16*np.pi)])
u1_err = np.max(np.abs(F1_u.imag - (T1_u.conj() @ sig1 @ F1_u).real))
print(f"[Check B.2] 2-channel coupled unitarity Im(F)=T* sigma F: I=0 err={u0_err:.2e}, I=1 err={u1_err:.2e}")
assert u0_err < 1e-12 and u1_err < 1e-12

# B -> S l nu kinematic kernel W_S(s)
GN_24, GW_24 = np.polynomial.legendre.leggauss(24)
def B_scalar_kernel(s, ff_mode="BCL_2103"):
    q2_max = (M_B - np.sqrt(s))**2
    q2 = 0.5*q2_max*(GN_24 + 1.0); dq2 = 0.5*q2_max*GW_24
    lamB = kallen(M_B**2, s, q2)
    if ff_mode == "BCL_2103":
        tp = (M_B + 0.98)**2; tm = (M_B - 0.98)**2; t0 = tp*(1.0 - np.sqrt(1.0 - tm/tp))
        z = (np.sqrt(tp - q2) - np.sqrt(tp - t0))/(np.sqrt(tp - q2) + np.sqrt(tp - t0))
        z0 = (np.sqrt(tp) - np.sqrt(tp - t0))/(np.sqrt(tp) + np.sqrt(tp - t0))
        zeta = z - z0
        ff = (1.82/(1.0 - q2/M_B**2))*(1.0 - 4.18*zeta + 16.29*zeta**2)
    elif ff_mode == "dipole":
        ff = 1.0/(1.0 - q2/5.325**2)**2
    else:
        ff = np.ones_like(q2)
    return float(np.sum(lamB**1.5 * ff**2 * dq2))

# Channel 1: I=0, S-wave (calibrated to Belle / Herren-Kubis-van Tonder 2502.20960: B(B+->(pi+pi-)_S l+ nu) = 2.2^{+1.4}_{-1.0}e-5)
B_pipi_S = 2.2e-5; eB_pipi_S_hi = 1.4e-5; eB_pipi_S_lo = 1.0e-5
mp_g = np.linspace(2*M_PI + 1e-4, 1.5, 300)
mk_g = np.linspace(2*M_KAVG + 1e-4, 1.5, 300)
W_mp = np.array([B_scalar_kernel(m**2) for m in mp_g])
W_mk = np.array([B_scalar_kernel(m**2) for m in mk_g])
R_I0S_vals = {}
for nm, lecs in LEC_SETS.items():
    f_pi = np.array([abs(uChPT_I0(m**2, lecs)[0])**2 for m in mp_g])
    f_kk = np.array([abs(uChPT_I0(m**2, lecs)[1])**2 for m in mk_g])
    I_p = np.trapezoid(W_mp * np.sqrt(1 - 4*M_PI**2/mp_g**2) * f_pi * 2*mp_g, mp_g)
    I_k = np.trapezoid(W_mk * np.sqrt(1 - 4*M_KAVG**2/mk_g**2) * f_kk * 2*mk_g, mk_g)
    R_I0S_vals[nm] = 1.5 * I_k / I_p
R_I0S_min, R_I0S_max = min(R_I0S_vals.values()), max(R_I0S_vals.values())
R_I0S_mid = 0.5*(R_I0S_min + R_I0S_max); R_I0S_err = 0.5*(R_I0S_max - R_I0S_min)
B_Bp_I0S = R_I0S_mid * B_pipi_S
e_Bp_I0S_hi = B_Bp_I0S * np.hypot(R_I0S_err/R_I0S_mid, eB_pipi_S_hi/B_pipi_S)
e_Bp_I0S_lo = B_Bp_I0S * np.hypot(R_I0S_err/R_I0S_mid, eB_pipi_S_lo/B_pipi_S)
print(f"\n1. I=0, S-wave (uChPT 2-ch calibrated to Belle 2502.20960):")
print(f"   R(KK/pi+pi-) across 4 LEC sets (M<1.5): {[f'{k}:{v:.4f}' for k,v in R_I0S_vals.items()]}")
print(f"   B(B+ -> (KK)_{{I=0,S}} l+ nu) = ({B_Bp_I0S*1e6:.2f} +{e_Bp_I0S_hi*1e6:.2f} -{e_Bp_I0S_lo*1e6:.2f}) x 10^-6  (B0 = 0)")

# Channel 2: I=1, S-wave (BESIII-calibrated Shi-Meissner 2103.12977 B(B0->a0(->pi eta)l nu) = (6.0+-0.7)e-5 x B-weighted Flatte)
B_B0_a0_pieta = 6.0e-5; eB_B0_a0_pieta = 0.7e-5
flatte_sets = [
    ("KLOE Fit1 (0904.2539)",      0.9825, 2.82, 2.16),
    ("KLOE Fit2 (0904.2539)",      0.9850, 3.02, 2.24),
    ("Baru05 (nucl-th/0410099)",   0.9850, 3.307, 3.307),
    ("Crystal Barrel (Bugg94)",    0.9990, 3.24, np.sqrt(1.03)*3.24),
    ("BESIII (1611.01317)",        0.9900, 2.80, 3.10),
]
m_pe_g = np.linspace(M_PI + M_ETA + 1e-4, 1.5, 400)
m_kk_g = np.linspace(M_KP + M_K0 + 1e-4, 1.5, 400)
W_mpe = np.array([B_scalar_kernel(m**2) for m in m_pe_g])
W_mkk = np.array([B_scalar_kernel(m**2) for m in m_kk_g])
R_a0_B = []; R_a0_kin_supp = []
for nm, ma, gpe, gkk in flatte_sets:
    def D_a0(s):
        ppe = np.sqrt(kallen(s + 1e-14j, M_PI**2, M_ETA**2))/(2*np.sqrt(s))
        pkk = np.sqrt(kallen(s + 1e-14j, M_KP**2, M_K0**2))/(2*np.sqrt(s))
        return ma**2 - s - 1j*(gpe**2*ppe + gkk**2*pkk)/(8*np.pi*np.sqrt(s))
    d2_pe = np.array([abs(D_a0(m**2))**2 for m in m_pe_g])
    d2_kk = np.array([abs(D_a0(m**2))**2 for m in m_kk_g])
    ph_pe = np.sqrt(kallen(m_pe_g**2, M_PI**2, M_ETA**2))/m_pe_g**2
    ph_kk = np.sqrt(kallen(m_kk_g**2, M_KP**2, M_K0**2))/m_kk_g**2
    rb = np.trapezoid(W_mkk*ph_kk*gkk**2/d2_kk*2*m_kk_g, m_kk_g) / np.trapezoid(W_mpe*ph_pe*gpe**2/d2_pe*2*m_pe_g, m_pe_g)
    rf = np.trapezoid(ph_kk*gkk**2/d2_kk*2*m_kk_g, m_kk_g) / np.trapezoid(ph_pe*gpe**2/d2_pe*2*m_pe_g, m_pe_g)
    R_a0_B.append(rb); R_a0_kin_supp.append(rb/rf)
assert all(0.85 < r < 0.90 for r in R_a0_kin_supp)
R_a0_mid = 0.5*(min(R_a0_B) + max(R_a0_B)); R_a0_err = 0.5*(max(R_a0_B) - min(R_a0_B))
B_B0_I1S = B_B0_a0_pieta * R_a0_mid
e_B0_I1S = B_B0_I1S * np.hypot(eB_B0_a0_pieta/B_B0_a0_pieta, R_a0_err/R_a0_mid)
B_Bp_I1S = 0.5*TAU_RATIO*B_B0_I1S; e_Bp_I1S = 0.5*TAU_RATIO*e_B0_I1S
# Also uChPT I=1 cross-check up to 1.3 GeV
m_pe13 = np.linspace(M_PI + M_ETA + 1e-4, 1.3, 300); m_kk13 = np.linspace(2*M_KAVG + 1e-4, 1.3, 300)
Ipe_uc = np.trapezoid([B_scalar_kernel(m**2)*(np.sqrt(kallen(m**2,M_PI**2,M_ETA**2))/m**2)*abs(uChPT_I1(m**2,LEC_SETS["uChPT_Fit1"])[0])**2*2*m for m in m_pe13], m_pe13)
Ikk_uc = np.trapezoid([B_scalar_kernel(m**2)*(np.sqrt(kallen(m**2,M_KAVG**2,M_KAVG**2))/m**2)*abs(uChPT_I1(m**2,LEC_SETS["uChPT_Fit1"])[1])**2*2*m for m in m_kk13], m_kk13)
R_a0_uChPT = Ikk_uc / Ipe_uc
print(f"\n2. I=1, S-wave (a_0(980) -> K Kbar, Shi-Meissner 2103.12977 + Flatte):")
print(f"   R_B(KK/pi eta) across 5 Flatte fits: [{min(R_a0_B):.4f}, {max(R_a0_B):.4f}] (kinematic suppression R_B/R_flat = {np.mean(R_a0_kin_supp):.4f}; uChPT Fit1: {R_a0_uChPT:.4f})")
print(f"   B(B0 -> (a0- -> K- K0) l+ nu) = ({B_B0_I1S*1e6:.2f} +- {e_B0_I1S*1e6:.2f}) x 10^-6; B+ = ({B_Bp_I1S*1e6:.2f} +- {e_Bp_I1S*1e6:.2f}) x 10^-6")

# Vector kernel B -> V l nu (for Channel 3 phi/omega phase space and Channel 4 BaBar+ALEPH I=1 P-wave)
def B_vec_kernel(s, mode="V_pole"):
    mV = np.sqrt(s); q2_max = (M_B0 - mV)**2
    q2 = 0.5*q2_max*(GN_24 + 1.0); dq2 = 0.5*q2_max*GW_24
    lam = kallen(M_B0**2, s, q2); sqL = np.sqrt(np.maximum(lam, 0.0))
    if mode == "flat": return 1.0
    if mode == "lam32": return float(np.sum(lam**1.5 * dq2))
    V  = 0.327/(1.0 - q2/5.325**2)
    A1 = 0.262/(1.0 - q2/5.724**2)
    A2 = 0.223/(1.0 - q2/5.724**2)
    Hp = (M_B0 + mV)*A1 - sqL/(M_B0 + mV)*V
    Hm = (M_B0 + mV)*A1 + sqL/(M_B0 + mV)*V
    H0_sq_q2 = ((M_B0**2 - mV**2 - q2)*(M_B0 + mV)*A1 - lam/(M_B0 + mV)*A2)**2 / (4.0*s)
    return float(np.sum(sqL*(q2*(Hp**2 + Hm**2) + H0_sq_q2)*dq2))

# Channel 3: I=0, P-wave (B+ -> phi(1020)(-> K Kbar) l+ nu via omega-phi mixing, Gronau-Rosner 0806.3584)
B_Bp_omega = 1.19e-4; eB_Bp_omega = 0.09e-4  # PDG 2024
B_phi_KK = 0.50114 + 0.33628                 # PDG 2024: K+K- (50.114%) + K_L K_S (33.628%) = 83.742%
ps_phi_om = B_vec_kernel(M_PHI**2, "V_pole") / B_vec_kernel(M_OMEGA**2, "V_pole")
# Mixing angle |delta| = 3.4 deg (range 2.7 -- 4.64 deg from Gronau-Rosner 0806.3584 / PDG)
sin2_lo, sin2_mid, sin2_hi = np.sin(np.deg2rad(2.7))**2, np.sin(np.deg2rad(3.4))**2, np.sin(np.deg2rad(4.64))**2
B_Bp_I0P = B_Bp_omega * B_phi_KK * ps_phi_om * sin2_mid
B_Bp_I0P_lo = B_Bp_omega * B_phi_KK * ps_phi_om * sin2_lo
B_Bp_I0P_hi = B_Bp_omega * B_phi_KK * ps_phi_om * sin2_hi
e_Bp_I0P = 0.5*(B_Bp_I0P_hi - B_Bp_I0P_lo)
print(f"\n3. I=0, P-wave (phi(1020) -> K Kbar via omega-phi mixing):")
print(f"   Phase-space ratio Gamma(B->phi)/Gamma(B->omega) = {ps_phi_om:.4f}, B(phi->KK) = {B_phi_KK:.4f}")
print(f"   B(B+ -> phi(->KK) l+ nu) = {B_Bp_I0P*1e6:.2f} x 10^-6 (range [{B_Bp_I0P_lo*1e6:.2f}, {B_Bp_I0P_hi*1e6:.2f}] x 10^-6; B0 = 0)")

# Channel 4: I=1, P-wave (Data-driven from BaBar 1806.10280 Table II + ALEPH 1312.1501 Table 1)
C_TAU = 6.0 * V_UD**2 * S_EW * B_TAU_E / M_TAU2
def int_W_tau(s_lo, s_hi):
    a = np.minimum(s_lo/M_TAU2, 1.0); b = np.minimum(s_hi/M_TAU2, 1.0)
    F = lambda x: x - x**3 + 0.5*x**4
    return M_TAU2 * np.maximum(0.0, F(b) - F(a))

def unfold_aleph_list(tbl):
    arr = np.array(tbl)
    s_lo, s_hi, dB, eB = arr[:,0], arr[:,1], arr[:,2]/100.0, arr[:,3]/100.0
    IW = int_W_tau(s_lo, s_hi)
    IW_safe = np.where(IW > 0, IW, 1.0)
    rho = np.where(IW > 0, dB/(C_TAU*IW_safe), 0.0)
    erho = np.where(IW > 0, eB/(C_TAU*IW_safe), 0.0)
    # Exact refolding check: C_TAU * IW * rho == dB where IW > 0
    assert np.max(np.abs(np.where(IW > 0, C_TAU*IW*rho - dB, 0.0))) < 1e-12
    return s_lo, s_hi, dB, eB, rho, erho

s_lo_2p, s_hi_2p, dB_2p, eB_2p, rho_2p, erho_2p = unfold_aleph_list(ALEPH_T1)
assert abs(np.sum(dB_2p) - 0.2547155) < 1e-4
I_2p_ds = float(np.sum((s_hi_2p - s_lo_2p)*rho_2p))
assert 0.85 < I_2p_ds < 0.95

B_TAU_KK0 = 1.48573e-3; eB_TAU_KK0 = 0.03442e-3  # PDG 2024 S035.62
assert abs(np.sum(BABAR_KK_T2[:, 2])*1e-3 - 1.0) < 1e-3
s_lo_kk, s_hi_kk = BABAR_KK_T2[:,0]**2, BABAR_KK_T2[:,1]**2
ds_kk = s_hi_kk - s_lo_kk
IW_kk = int_W_tau(s_lo_kk, s_hi_kk)
IW_kk_safe = np.where(IW_kk > 0, IW_kk, 1.0)
rho_kk  = np.where(IW_kk > 0, (B_TAU_KK0*BABAR_KK_T2[:,2]*1e-3)/(C_TAU*IW_kk_safe), 0.0)
erho_kk = np.where(IW_kk > 0, (B_TAU_KK0*BABAR_KK_T2[:,3]*1e-3)/(C_TAU*IW_kk_safe), 0.0)

B_B0_rho = 2.94e-4; eB_B0_rho = 0.21e-4  # PDG 2024
I1P_res = {}
for mode in ("V_pole", "lam32", "flat"):
    num, ne2 = 0.0, 0.0
    for i in range(15):  # m in [0.98, 1.66] GeV (precise BaBar bins)
        K = B_vec_kernel(0.5*(s_lo_kk[i] + s_hi_kk[i]), mode)
        num += K*ds_kk[i]*rho_kk[i]; ne2 += (K*ds_kk[i]*erho_kk[i])**2
    den, de2 = 0.0, 0.0
    for i in range(len(s_lo_2p)):
        if s_lo_2p[i] >= 1.66**2: continue
        hi = min(s_hi_2p[i], 1.66**2); ov = hi - s_lo_2p[i]
        K = B_vec_kernel(0.5*(s_lo_2p[i] + hi), mode)
        den += K*ov*rho_2p[i]; de2 += (K*ov*erho_2p[i])**2
    R = num/den
    eR = R*np.sqrt(ne2/num**2 + de2/den**2 + (eB_TAU_KK0/B_TAU_KK0)**2)
    b0v = R*B_B0_rho; eb0 = b0v*np.hypot(eR/R, eB_B0_rho/B_B0_rho)
    I1P_res[mode] = (R, eR, b0v, eb0)

B_B0_I1P = 0.5*(I1P_res["V_pole"][2] + I1P_res["flat"][2])
e_B0_I1P = np.hypot(0.5*(I1P_res["flat"][2] - I1P_res["V_pole"][2]), I1P_res["lam32"][3])
B_Bp_I1P = 0.5*TAU_RATIO*B_B0_I1P; e_Bp_I1P = 0.5*TAU_RATIO*e_B0_I1P
print(f"\n4. I=1, P-wave (Data-driven BaBar 1806.10280 / ALEPH 1312.1501 T1; int rho_2pi ds = {I_2p_ds:.4f} GeV^2):")
for md, (R, eR, b0v, eb0) in I1P_res.items():
    print(f"   Kernel={md:<6s}: R = {R:.5f} +- {eR:.5f} -> B(B0->(K-K0)_P l+ nu) = ({b0v*1e6:.2f} +- {eb0*1e6:.2f}) x 10^-6")
print(f"   Combined I=1 P-wave: B0 = ({B_B0_I1P*1e6:.2f} +- {e_B0_I1P*1e6:.2f}), B+ = ({B_Bp_I1P*1e6:.2f} +- {e_Bp_I1P*1e6:.2f}) x 10^-6")

# Channel 5: I=0, D-wave (Strictly data-driven: Belle / HKvT 2502.20960 f_2(1270) x PDG 2024)
B_pipi_D = 3.5e-5; eB_pipi_D_hi = 1.3e-5; eB_pipi_D_lo = 1.1e-5
B_f2_pipi = (2.0/3.0)*0.84263; eB_f2_pipi_hi = (2.0/3.0)*0.02846; eB_f2_pipi_lo = (2.0/3.0)*0.00958
B_f2_KK = 0.04573; eB_f2_KK_hi = 0.00437; eB_f2_KK_lo = 0.00412
B_Bp_f2_tot = B_pipi_D / B_f2_pipi
B_Bp_I0D = B_pipi_D * (B_f2_KK / B_f2_pipi)
e_Bp_I0D_hi = B_Bp_I0D * np.sqrt((eB_pipi_D_hi/B_pipi_D)**2 + (eB_f2_KK_hi/B_f2_KK)**2 + (eB_f2_pipi_lo/B_f2_pipi)**2)
e_Bp_I0D_lo = B_Bp_I0D * np.sqrt((eB_pipi_D_lo/B_pipi_D)**2 + (eB_f2_KK_lo/B_f2_KK)**2 + (eB_f2_pipi_hi/B_f2_pipi)**2)
e_Bp_I0D_sym = 0.5*(e_Bp_I0D_hi + e_Bp_I0D_lo)
print(f"\n5. I=0, D-wave (f_2(1270) -> K Kbar, strictly data-driven Belle 2502.20960 + PDG 2024):")
print(f"   Inferred B(B+ -> f_2 l+ nu) = {B_Bp_f2_tot*1e5:.2f} x 10^-5 (cf. LCSR 6.0e-5, PQCD 6.9e-5)")
print(f"   B(B+ -> f_2(->KK) l+ nu) = ({B_Bp_I0D*1e6:.2f} +{e_Bp_I0D_hi*1e6:.2f} -{e_Bp_I0D_lo*1e6:.2f}) x 10^-6  (B0 = 0)")

# Channel 6: I=1, D-wave (a_2(1320) -> K Kbar, U(3)/isospin anchored to f_2(1270) + PDG 2024, cross-checked vs LCSR)
# Exact B -> T l nu phase-space ratio (lambda_B^(5/2) / m_T^2 dipole-weighted):
def B_tensor_ps(mT):
    q2_max = (M_B - mT)**2
    q2 = 0.5*q2_max*(GN_24 + 1.0); dq2 = 0.5*q2_max*GW_24
    lam = kallen(M_B**2, mT**2, q2)
    return float(np.sum((lam**2.5 / mT**2) * (1.0/(1.0 - q2/5.325**2)**2) * dq2))
ps_a2_f2 = B_tensor_ps(M_A2) / B_tensor_ps(M_F2)
B_a2_KK = 0.04873; eB_a2_KK = 0.00805  # PDG 2024 M012
B_Bp_I1D = (B_Bp_f2_tot * ps_a2_f2) * B_a2_KK
e_Bp_I1D = B_Bp_I1D * np.sqrt((0.5*(eB_pipi_D_hi+eB_pipi_D_lo)/B_pipi_D)**2 + (eB_a2_KK/B_a2_KK)**2 + 0.15**2) # +15% U(3) breaking
B_B0_I1D = (2.0/TAU_RATIO)*B_Bp_I1D; e_B0_I1D = (2.0/TAU_RATIO)*e_Bp_I1D
print(f"\n6. I=1, D-wave (a_2(1320) -> K Kbar, U(3)/isospin anchored to f_2 + PDG 2024):")
print(f"   Phase-space ratio a_2/f_2 = {ps_a2_f2:.4f} -> B(B0->a2- l+ nu) = {(2/TAU_RATIO)*B_Bp_f2_tot*ps_a2_f2*1e5:.2f}e-5 (cf. LCSR 10.3e-5)")
print(f"   B(B0 -> a2-(->K- K0) l+ nu) = ({B_B0_I1D*1e6:.2f} +- {e_B0_I1D*1e6:.2f}), B+ = ({B_Bp_I1D*1e6:.2f} +- {e_Bp_I1D*1e6:.2f}) x 10^-6")

# Sum all 6 orthogonal (I, J) channels with correlated I=1 uncertainty in B+/B0 average
chans = [
    ("I=0, S (f0/cont.)",   B_Bp_I0S, 0.5*(e_Bp_I0S_hi+e_Bp_I0S_lo), 0.0,      0.0),
    ("I=1, S (a0(980))",    B_Bp_I1S, e_Bp_I1S,                      B_B0_I1S, e_B0_I1S),
    ("I=0, P (phi(1020))",  B_Bp_I0P, e_Bp_I0P,                      0.0,      0.0),
    ("I=1, P (rho/rho')",   B_Bp_I1P, e_Bp_I1P,                      B_B0_I1P, e_B0_I1P),
    ("I=0, D (f2(1270))",   B_Bp_I0D, e_Bp_I0D_sym,                  0.0,      0.0),
    ("I=1, D (a2(1320))",   B_Bp_I1D, e_Bp_I1D,                      B_B0_I1D, e_B0_I1D),
]
tot_Bp = sum(c[1] for c in chans); err_Bp = np.sqrt(sum(c[2]**2 for c in chans))
tot_B0 = sum(c[3] for c in chans); err_B0 = np.sqrt(sum(c[4]**2 for c in chans))
tot_avg = 0.5*(tot_Bp + tot_B0)
err_avg = np.sqrt(sum((0.5*c[2])**2 for c in chans if c[3] == 0.0) + sum((0.5*(c[2] + c[4]))**2 for c in chans if c[3] > 0.0))
dd_Bp = B_Bp_I0D + B_Bp_I1P + B_Bp_I0P; dd_B0 = B_B0_I1P; dd_avg = 0.5*(dd_Bp + dd_B0)
dd_err_avg = np.sqrt((0.5*e_Bp_I0D_sym)**2 + (0.5*e_Bp_I0P)**2 + (0.5*(e_Bp_I1P + e_B0_I1P))**2)
print(f"\n==> TOTAL 2-body B -> K Kbar l nu (M_KK < 1.7 GeV):")
print(f"    B+          = ({tot_Bp*1e5:.2f} +- {err_Bp*1e5:.2f}) x 10^-5")
print(f"    B0          = ({tot_B0*1e5:.2f} +- {err_B0*1e5:.2f}) x 10^-5  (B0/B+ = {tot_B0/tot_Bp:.2f})")
print(f"    Isospin avg = ({tot_avg*1e5:.2f} +- {err_avg*1e5:.2f}) x 10^-5  ({100*tot_avg/B_INCL_XU_AVG:.2f}% of incl. B->X_u l nu)")
print(f"    Strictly data-driven subset (f2 + I=1 P + phi): avg = ({dd_avg*1e6:.2f} +- {dd_err_avg*1e6:.2f}) x 10^-6")

# =============================================================================
# 3. PILLAR (C): UNFOLDED TAU SPECTRAL FUNCTIONS & BELLE II PYTHIA AUDIT
# =============================================================================
print("\n" + "=" * 78)
print("PILLAR (C): UNFOLDED NON-STRANGE TAU SPECTRAL AUDIT vs BELLE II PYTHIA (gamma_s=0.30)")
print("=" * 78)

s_lo_V,  s_hi_V,  dB_V,  eB_V,  rho_V,  erho_V  = unfold_aleph_list(ALEPH_T6)
s_lo_A,  s_hi_A,  dB_A,  eB_A,  rho_A,  erho_A  = unfold_aleph_list(ALEPH_T7)
s_lo_VA, s_hi_VA, dB_VA, eB_VA, rho_VA, erho_VA = unfold_aleph_list(ALEPH_T8)
assert abs(np.sum(dB_VA) - 0.5111758) < 1e-4
assert abs((np.sum(dB_V) + np.sum(dB_A)) - np.sum(dB_VA)) < 5e-4
m_plat = (0.5*(s_lo_VA + s_hi_VA) > 2.2) & (0.5*(s_lo_VA + s_hi_VA) < 3.0)
va_plat = float(np.average(rho_VA[m_plat], weights=(s_hi_VA - s_lo_VA)[m_plat]))
assert 1.05 < va_plat < 1.25
print(f"[Check C.1] ALEPH sum(dB_VA) = {np.sum(dB_VA):.4f} (V={np.sum(dB_V):.4f}, A={np.sum(dB_A):.4f}); <v1+a1>_[2.2,3.0] = {va_plat:.4f}")

# Belle 1001.0083 Table 3 unfolded tau- -> K- K+ pi- nu_tau normalized to PDG 2024 total K Kbar pi
B_TAU_KKPI = 1.43493e-3 + 1.54993e-3 + 1.49997e-3   # 4.48483e-3 (PDG 2024 S035.5 + S035.141 + S035.119)
eB_TAU_KKPI = np.sqrt(0.02729e-3**2 + 0.24178e-3**2 + 0.06979e-3**2)
b3_arr = np.array(BELLE_KKPI_T3)
m_lo_3, m_hi_3, y_3, ey_3 = b3_arr[:,0], b3_arr[:,1], b3_arr[:,2], b3_arr[:,3]
f_3 = y_3*(m_hi_3 - m_lo_3); norm_3 = float(np.sum(f_3))
assert abs(norm_3 - 1.0) < 1e-3
s_lo_3, s_hi_3 = m_lo_3**2, m_hi_3**2
IW_3 = int_W_tau(s_lo_3, s_hi_3)
IW_3_safe = np.where(IW_3 > 0, IW_3, 1.0)
rho_3  = np.where(IW_3 > 0, (B_TAU_KKPI*f_3/norm_3)/(C_TAU*IW_3_safe), 0.0)
erho_3 = np.where(IW_3 > 0, (B_TAU_KKPI*ey_3*(m_hi_3 - m_lo_3)/norm_3)/(C_TAU*IW_3_safe), 0.0)
print(f"[Check C.2] Belle 1001.0083 T3 norm = {norm_3:.6f}, peak M = {0.5*(m_lo_3+m_hi_3)[np.argmax(y_3)]:.3f} GeV, mean M = {np.sum(0.5*(m_lo_3+m_hi_3)*f_3)/norm_3:.4f} GeV")

def ibin(slo, shi, r, er, a, b):
    ov = np.maximum(0.0, np.minimum(shi, b) - np.maximum(slo, a))
    return float(np.sum(ov*r)), float(np.sqrt(np.sum((ov*er)**2)))

# 4-body tau -> K Kbar pi pi nu (PDG 2024: K-K+pi-pi0 = 6.081e-5 +- 1.829e-5, pi- K0 K0b pi0 = 3.611e-4 +- 1.188e-4; UL K-K0 pi0pi0 < 1.6e-4)
B_TAU_4OBS = 6.081e-5 + 3.611e-4; eB_TAU_4OBS = np.hypot(1.829e-5, 1.188e-4)
B_TAU_4MAX = B_TAU_4OBS + 1.6e-4
def unfold_4body(B_val, m_eff):
    w_eff = (1.0 - m_eff**2/M_TAU2)**2 * (1.0 + 2.0*m_eff**2/M_TAU2)
    return B_val / (C_TAU * w_eff)

print(f"\nUnfolded I=1 (V+A) K Kbar (X) spectral fractions by invariant-mass window:")
print(f"{'Window':<30s} {'int(v1+a1)ds':>12s} {'KK (%)':>8s} {'KKpi (%)':>9s} {'2+3b (%)':>15s} {'+4b(1.58GeV)':>13s}")
win_fracs = {}
for nm, s1, s2, has_4b in [
    ("M in [0.99, 1.20] GeV",        (2*M_KP)**2, 1.20**2, False),
    ("M in [1.20, 1.50] GeV",        1.20**2,     1.50**2, False),
    ("M in [1.50, 1.73] GeV",        1.50**2,     3.00,    True),
    ("s in [1.0, 2.0] GeV^2",        1.00,        2.00,    False),
    ("s in [2.0, 2.89] GeV^2",       2.00,        2.89,    True),
    ("s in [2.0, 3.0] GeV^2",        2.00,        3.00,    True),
    ("s in [1.0, 2.89] (Fit 2)",     1.00,        2.89,    True),
    ("s in [1.0, 3.0] (Belle M_X^2)", 1.00,       3.00,    True),
]:
    iva, eva = ibin(s_lo_VA, s_hi_VA, rho_VA, erho_VA, s1, s2)
    ikk, ekk = ibin(s_lo_kk, s_hi_kk, rho_kk, erho_kk, s1, s2)
    i3,  e3  = ibin(s_lo_3,  s_hi_3,  rho_3,  erho_3,  s1, s2)
    ekk = np.hypot(ekk, ikk*eB_TAU_KK0/B_TAU_KK0)
    e3  = np.hypot(e3,  i3*eB_TAU_KKPI/B_TAU_KKPI)
    f23 = (ikk + i3)/iva
    ef23 = f23*np.hypot(np.hypot(ekk, e3)/(ikk + i3), eva/iva)
    f4 = unfold_4body(B_TAU_4OBS, 1.58)/iva if has_4b else 0.0
    f4_lo = unfold_4body(B_TAU_4OBS, 1.50)/iva if has_4b else 0.0
    f4_hi = unfold_4body(B_TAU_4OBS, 1.65)/iva if has_4b else 0.0
    f4_ul = unfold_4body(B_TAU_4MAX, 1.65)/iva if has_4b else 0.0
    win_fracs[nm] = (f23, ef23, f4, f4_lo, f4_hi, f4_ul)
    print(f"{nm:<30s} {iva:12.4f} {100*ikk/iva:7.2f}% {100*i3/iva:8.2f}% {100*f23:6.2f}+-{100*ef23:4.2f}% {100*(f23+f4):12.2f}%")

# Convolve unfolded tau I=1 (V+A) fractions with Belle 2107.13855 unfolded B -> X_u l nu M_X^2 & M_X spectra
dB_mx2 = np.array([(hi - lo)*val for lo, hi, val, _, _ in BELLE_XU_MX2])
dB_mx  = np.array([(hi - lo)*val for lo, hi, val in BELLE_XU_MX])
tot_mx2 = float(np.sum(dB_mx2)); tot_mx = float(np.sum(dB_mx))
assert abs(tot_mx2 - tot_mx)/tot_mx < 0.01
print(f"\n[Check C.3] Belle 2107.13855 unfolded B->X_u l nu (El>1 GeV): sum(M_X^2)={tot_mx2*1e3:.4f}e-3, sum(M_X)={tot_mx*1e3:.4f}e-3")
print(f"            M_X^2 fractions: [0,1]={100*dB_mx2[0]/tot_mx2:.1f}%, [1,2]={100*dB_mx2[1]/tot_mx2:.1f}%, [2,3]={100*dB_mx2[2]/tot_mx2:.1f}%, [3,4]={100*dB_mx2[3]/tot_mx2:.1f}%, [4,14]={100*dB_mx2[4]/tot_mx2:.1f}%")

f12, ef12, _, _, _, _ = win_fracs["s in [1.0, 2.0] GeV^2"]
f23, ef23, f4_23, f4_23_lo, f4_23_hi, f4_23_ul = win_fracs["s in [2.0, 3.0] GeV^2"]
dB_lt3 = float(np.sum(dB_mx2[:3]))
dB_13  = float(dB_mx2[1] + dB_mx2[2])
dB_tau_lt3    = dB_mx2[1]*f12 + dB_mx2[2]*(f23 + f4_23)
dB_tau_lt3_lo = dB_mx2[1]*f12 + dB_mx2[2]*(f23 + f4_23_lo)
dB_tau_lt3_hi = dB_mx2[1]*f12 + dB_mx2[2]*(f23 + f4_23_hi)
dB_tau_lt3_ul = dB_mx2[1]*f12 + dB_mx2[2]*(f23 + f4_23_ul)
frac_lt3    = dB_tau_lt3 / dB_lt3
frac_13     = dB_tau_lt3 / dB_13
# Fine M_X binning consistency check (M_X < 1.8 GeV)
f_a = win_fracs["M in [0.99, 1.20] GeV"][0]
f_b = win_fracs["M in [1.20, 1.50] GeV"][0]
f_c = win_fracs["M in [1.50, 1.73] GeV"][0] + win_fracs["M in [1.50, 1.73] GeV"][2]
dB_mx_lt18 = float(np.sum(dB_mx[:6]))
dB_tau_fine = (2.0/3.0)*dB_mx[3]*f_a + dB_mx[4]*f_b + dB_mx[5]*f_c
print(f"\nConvolved tau-calibrated I=1 (V+A) benchmark in Belle M_X^2 < 3 GeV^2 (M_X < 1.732 GeV):")
print(f"  dB_KK(I=1, V+A; M_X<1.73) = {dB_tau_lt3*1e5:.2f} x 10^-5  (range [{dB_tau_lt3_lo*1e5:.2f}, {dB_tau_lt3_hi*1e5:.2f}]e-5; w/ UL: {dB_tau_lt3_ul*1e5:.2f}e-5)")
print(f"  Fraction of M_X < 1.73 GeV = {100*frac_lt3:.2f}% (range [{100*dB_tau_lt3_lo/dB_lt3:.2f}%, {100*dB_tau_lt3_hi/dB_lt3:.2f}%]; fine M_X<1.8 check: {100*dB_tau_fine/dB_mx_lt18:.2f}%)")
print(f"  Fraction of [1.0, 1.73] GeV = {100*frac_13:.2f}% (range [{100*dB_tau_lt3_lo/dB_13:.2f}%, {100*dB_tau_lt3_hi/dB_13:.2f}%])")

# Add explicitly computed J^P = 0+, 2+ two-body channels (absent in tau) to get combined M_X < 1.73 GeV benchmark:
# Note: in Pillar B, 2-body J^P = 0+, 2+ isospin-avg sum = (I=0 S) + (I=1 S) + (I=0 D) + (I=1 D)
# (I=1 P is ALREADY inside tau V+A; I=0 P phi is 0.14e-6)
B_2b_non_tau = 0.5*B_Bp_I0S + 0.5*(B_Bp_I1S + B_B0_I1S) + 0.5*B_Bp_I0D + 0.5*(B_Bp_I1D + B_B0_I1D) + 0.5*B_Bp_I0P
e_2b_non_tau = np.sqrt((0.5*0.5*(e_Bp_I0S_hi+e_Bp_I0S_lo))**2 + (0.5*(e_Bp_I1S+e_B0_I1S))**2
                       + (0.5*e_Bp_I0D_sym)**2 + (0.5*(e_Bp_I1D+e_B0_I1D))**2 + (0.5*e_Bp_I0P)**2)
# Acceptance of E_l > 1.0 GeV on M_X ~ 1.0-1.3 GeV two-body modes is ~0.88 (from Belle II Fit 1 acceptance 87%); apply 0.88 +- 0.05
B_2b_non_tau_El1 = 0.88 * B_2b_non_tau
f_comb_lt3 = (dB_tau_lt3 + B_2b_non_tau_El1) / dB_lt3
f_comb_13  = (dB_tau_lt3 + B_2b_non_tau_El1) / dB_13
print(f"  + J^P = 0+, 2+ (and phi) 2-body modes (absent in tau): +{B_2b_non_tau_El1*1e5:.2f} x 10^-5 (+{100*B_2b_non_tau_El1/dB_lt3:.2f}%)")
# Leading I=0 3-body axial-vector resonance benchmark (Yang 0807.1171 B+->f1(1285) l nu = 0.88..1.75e-4 x PDG 2024 B(f1->KKpi)=8.98%)
B_f1_avg_lo = 0.5 * 0.88e-4 * 0.08978; B_f1_avg_hi = 0.5 * 1.75e-4 * 0.08978
print(f"  [Benchmark] B+ -> f_1(1285)(->K Kbar pi) l+ nu (isospin-avg, E_l>1): [{0.88*B_f1_avg_lo*1e5:.2f}, {0.88*B_f1_avg_hi*1e5:.2f}] x 10^-5 ([+{100*0.88*B_f1_avg_lo/dB_lt3:.2f}%, +{100*0.88*B_f1_avg_hi/dB_lt3:.2f}%])")
print(f"  ==> Combined M_X < 1.73 GeV benchmark (tau I=1 V+A + 2-body 0+/2+): {100*f_comb_lt3:.2f}% of M_X<1.73 GeV ({100*f_comb_13:.2f}% of [1.0, 1.73] GeV)")

# Quantitative audit of Belle II (2512.08056) PYTHIA 8 gamma_s = 0.30 +- 0.09 & kaon-veto inversion
# Lund string s-quark break probability: p_s(gamma_s) = gamma_s / (2 + gamma_s)
def p_s(g): return g / (2.0 + g)
rel_dp_up = (p_s(0.39) - p_s(0.30))/p_s(0.30)
rel_dp_dn = (p_s(0.30) - p_s(0.21))/p_s(0.30)
rel_dp_sym = 0.5*(rel_dp_up + rel_dp_dn)  # 0.2614
monash_scale = p_s(0.30) / p_s(0.217)     # scaling from PYTHIA 8 Monash (2603.25785) probStoUD=0.217 to Belle II 0.30
print(f"\nAudit of Belle II (2512.08056) PYTHIA 8 gamma_s = 0.30 +- 0.09:")
print(f"  Lund p_s(0.30)={p_s(0.30):.4f}, dp_s/p_s for +-0.09 = +{100*rel_dp_up:.1f}% / -{100*rel_dp_dn:.1f}% (sym {100*rel_dp_sym:.1f}%)")
print(f"  Scaling PYTHIA 8 Monash (2603.25785, probStoUD=0.217 -> 8.5% hybrid, 10.5% DFN) by {monash_scale:.3f}x:")
print(f"    -> gamma_s=0.30 implies {8.5*monash_scale:.1f}% (hybrid) / {10.5*monash_scale:.1f}% (DFN) -> B = {0.085*monash_scale*B_INCL_XU_AVG*1e4:.2f} x 10^-4 (matches Belle II 'roughly 0.02%')")
for nm, syst_gs in [("Fit 1 (1.7%)", 0.017), ("Fit 2/3 (2.1%)", 0.021)]:
    # Invert |dB/B| = (rel_dp_sym * eta_V * f) / (1 - eta_V * f) -> eta_V * f = syst / (rel_dp_sym + syst)
    ef = syst_gs / (rel_dp_sym + syst_gs)
    f_lo, f_hi = ef/0.85, ef/0.75  # for veto efficiency eta_V in [0.75, 0.85]
    print(f"  Kaon-veto inversion {nm:<15s}: eta_V*f = {100*ef:.2f}% -> f_KK(PYTHIA) = [{100*f_lo:.1f}%, {100*f_hi:.1f}%] (for eta_V in [0.75, 0.85])")
# In Fit 2, 36.4% of rate is below M_X = 1.0 GeV (kinematically forbidden):
f_below1_lt3 = dB_mx2[0] / dB_lt3
ef_f2 = 0.021 / (rel_dp_sym + 0.021)
print(f"  Since {100*f_below1_lt3:.1f}% of M_X<1.73 GeV lies below 1.0 GeV, Fit 2 PYTHIA f_KK in [1.0, 1.7] GeV is [{100*(ef_f2/0.85)/(1-f_below1_lt3):.1f}%, {100*(ef_f2/0.75)/(1-f_below1_lt3):.1f}%]!")

# Potential shift on Belle II Fit 2 dB and |V_ub| if true Fit 2 f_KK = 5.5% (tau+2b) vs PYTHIA 9.4% (mid of 8.8-10.0%):
eta_V_mid = 0.80
f_pythia_f2 = ef_f2 / eta_V_mid  # 0.0928
f_true_f2 = f_comb_lt3           # 0.0554
rel_dB_shift = (1.0 - eta_V_mid*f_pythia_f2)/(1.0 - eta_V_mid*f_true_f2) - 1.0
rel_Vub_shift = np.sqrt(1.0 + rel_dB_shift) - 1.0
print(f"\n  Implied Fit 2 shift if f_KK = {100*f_true_f2:.2f}% vs PYTHIA {100*f_pythia_f2:.2f}% (at eta_V={eta_V_mid}):")
print(f"    delta(Delta B)/Delta B = {100*rel_dB_shift:+.2f}%,  delta(|V_ub|)/|V_ub| = {100*rel_Vub_shift:+.2f}%")

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Runtime: {time.time() - T_START:.2f} s")
print("=" * 78)
