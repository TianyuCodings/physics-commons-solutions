#!/usr/bin/env python3
"""
Verification script for PC-000187 (Revision Round 2):
First-row CKM unitarity and the Cabibbo-angle anomaly (End-2026 synthesis).

Uses only Python standard library, numpy, and scipy. Makes zero network calls.
Reproduces every benchmark, audit, uncorrected-vs-corrected Wu/Novario control,
subset refit, and table in SOLUTION.md and CHANGES.md, and verifies all
analytical identities, limiting cases, and numerical convergence.
"""

import math
import time
import numpy as np
from scipy import integrate, special
from scipy.optimize import minimize, minimize_scalar
from scipy.stats import chi2 as chi2_dist

t_start = time.time()

# =============================================================================
# 0. FUNDAMENTAL CONSTANTS & PUBLISHED INPUT TABLES (VERIFIED FROM SOURCES)
# =============================================================================
ALPHA = 1.0 / 137.035999084          # CODATA / PDG 2026 fine-structure constant
M_E = 0.51099895000                  # MeV
HBAR_C = 197.3269804                 # MeV fm
HBAR_MEV_S = 6.582119569e-22         # MeV s
G_F = 1.1663788e-5                   # GeV^-2 (PDG 2024/2026)
K_CONST = 8120.27618e-10             # GeV^-4 s = 2 pi^3 ln(2) / m_e^5
K_OVER_2GF2 = K_CONST / (2.0 * G_F**2)
K_P2_WU = math.pi**3 * math.log(2.0) * HBAR_MEV_S / ((G_F * 1e-6)**2 * M_E**5)  # 2984.43121 s
C_HT_WU = 2912.95                    # s (Wu et al. Eq. S34)
M_N = 939.56542                      # MeV
M_P = 938.27209                      # MeV
DELTA_NP_EXACT = 1.29333236          # MeV (2501.17916)
M_MU = 105.6583755                   # MeV
M_PI = 139.57039                     # MeV
KAPPA_P = 1.79284734463
KAPPA_N = -1.91304273
MF0 = np.sqrt(2.0)

# PDG 2026 Sec. 12 Eq. (12.12) |V_ub|
VUB, SVUB = 3.89e-3, 0.16e-3
VUB2 = VUB**2


# NLL QED running of g_V(mu) from m_n down to nuclear scale mu_pi (2611.18843 Eqs. 11-13)
def run_gV(mu_target, gV_mn=1.01143):
    def alpha_run(mu):
        if mu <= M_MU:
            b0 = -4.0 / 3.0
            return ALPHA / (1.0 + (b0 * ALPHA / (2.0 * np.pi)) * np.log(mu / M_E))
        a_mu = ALPHA / (1.0 + (-4.0 / 3.0 * ALPHA / (2.0 * np.pi)) * np.log(M_MU / M_E))
        b0 = -8.0 / 3.0
        return a_mu / (1.0 + (b0 * a_mu / (2.0 * np.pi)) * np.log(mu / M_MU))

    def integrate_ln_gV(mu1, mu2, n_tilde):
        xs = np.linspace(np.log(mu1), np.log(mu2), 201)
        g0 = -0.75
        g1 = 5.0 * n_tilde / 24.0 + 5.0 / 32.0 - np.pi**2 / 6.0
        vals = [(alpha_run(np.exp(x)) / np.pi) * g0 + (alpha_run(np.exp(x)) / np.pi)**2 * g1 for x in xs]
        return np.trapezoid(vals, xs)

    if mu_target < M_MU:
        dln = integrate_ln_gV(M_N, M_MU, 2) + integrate_ln_gV(M_MU, mu_target, 1)
    else:
        dln = integrate_ln_gV(M_N, mu_target, 2)
    return gV_mn * np.exp(dln)


# 12 superallowed transitions from Novario et al. (arXiv:2611.18843 Tables 2-8, 15)
TRANSITIONS = [
    # (name, A, Z_d, Tz, Q_EC[keV], t[s], st[s], dC[%], sdC[%], Pbar_anch, sPgV, sPmu, fE, Rch_d[fm],
    #  MTp, sMTp, MTn, sMTn, MLS, sMLS, MFE, sMFE, MFp, sMFp, MF3b, sMF3b,
    #  Pbar_t_tab[s], sPbar_t_tab[s], Pt_HT[s], sPt_HT[s])
    ("10C",   10,  5, -1, 1907.994, 1321.8,    1.8,      0.175, 0.018, 2.39668, 0.00057, 0.00000, 1.10, 2.531,
      0.0019, 0.0020,  0.0016, 0.0014,  0.0086, 0.0039,  -4.9,  0.1, -1.8, 0.2,  -11.0,  0.6, 3168.2, 4.3, 3169.1, 4.3),
    ("14O",   14,  7, -1, 2831.543,   71.075,  0.015,    0.330, 0.025, 44.483,  0.011,   0.000,   0.95, 2.623,
      0.0048, 0.0013,  0.0130, 0.0053, -0.0138, 0.0020,  -6.4,  0.3, -1.9, 0.5,  -19.0,  1.3, 3163.4, 0.8, 3164.9, 1.2),
    ("26Si",  26, 13, -1, 4840.85,     2.9690, 0.0054,   0.435, 0.027, 1064.2,  0.3,     0.0,     0.87, 3.088,
      0.0040, 0.0019,  0.0025, 0.0030,  0.0100, 0.0045, -10.8,  0.8, -2.1, 0.8,  -62.7,  5.0, 3168.4, 6.1, 3172.0, 5.9),
    ("34Ar",  34, 17, -1, 6061.83,     0.89655, 0.00081, 0.659, 0.040, 3519.9,  0.8,     0.2,     0.86, 3.327,
      0.0017, 0.0015,  0.0097, 0.0017, -0.0095, 0.0028, -14.1,  0.9, -2.4, 1.0, -104.0, 10.0, 3173.6, 4.6, 3177.2, 3.0),
    ("38Ca",  38, 19, -1, 6612.12,     0.5748, 0.0011,   0.745, 0.047, 5488.4,  1.3,     0.5,     0.85, 3.440,
      0.0020, 0.0009,  0.0101, 0.0016, -0.0183, 0.0029, -15.6,  0.9, -2.6, 1.2, -128.0, 12.0, 3177.6, 7.5, 3182.2, 6.3),
    ("26mAl", 26, 12,  0, 4232.72,     6.35124, 0.00055, 0.310, 0.018, 495.79,  0.12,    0.02,    0.89, 3.030,
     -0.0035, 0.0042, -0.0030, 0.0011, -0.0042, 0.0037, -10.0,  0.6, -1.9, 0.7,  -51.6,  3.2, 3155.7, 1.4, 3158.1, 1.0),
    ("34Cl",  34, 16,  0, 5491.662,    1.52777, 0.000455,0.613, 0.049, 2062.5,  0.5,     0.1,     0.86, 3.284,
     -0.0139, 0.0024, -0.0010, 0.0011, -0.0006, 0.0074, -13.2,  0.8, -2.2, 1.0,  -89.0,  6.0, 3165.5, 2.8, 3169.3, 1.3),
    ("38mK",  38, 18,  0, 6044.240,    0.92542, 0.00028, 0.628, 0.054, 3401.4,  0.8,     0.3,     0.86, 3.402,
     -0.0143, 0.0022, -0.0013, 0.0006,  0.0022, 0.0062, -14.8,  0.8, -2.4, 1.1, -112.0,  8.0, 3167.4, 3.3, 3171.3, 1.2),
    ("42Sc",  42, 20,  0, 6426.34,     0.68144, 0.00026, 0.690, 0.046, 4610.1,  1.1,     0.4,     0.86, 3.510,
     -0.0056, 0.0021, -0.0026, 0.0026, -0.0217, 0.0039, -16.5,  0.9, -2.6, 1.3, -139.0, 11.0, 3165.7, 4.2, 3167.8, 1.5),
    ("46V",   46, 22,  0, 7052.45,     0.423114,0.0000605,0.620,0.063, 7413.4,  1.8,     0.9,     0.85, 3.610,
     -0.0045, 0.0035, -0.0001, 0.0013, -0.0081, 0.0058, -18.1,  0.9, -2.4, 1.5, -168.0, 14.0, 3167.4, 4.8, 3170.2, 1.0),
    ("50Mn",  50, 24,  0, 7634.453,    0.28368, 0.00011, 0.660, 0.032, 11023.3, 2.6,     1.5,     0.85, 3.664,
     -0.0039, 0.0068, -0.0008, 0.0022, -0.0100, 0.0079, -19.3,  1.0, -2.0, 1.6, -193.0, 17.0, 3165.6, 6.0, 3168.2, 1.5),
    ("54Co",  54, 26,  0, 8244.38,     0.193495,0.0000745,0.770,0.067, 16129.5, 3.8,     2.6,     0.84, 3.688,
     -0.0029, 0.0063, -0.0026, 0.0040, -0.0113, 0.0055, -20.3,  1.2, -1.3, 1.8, -215.0, 20.0, 3167.6, 7.4, 3170.7, 1.6),
]

# Table 1 of 2611.18843: GT magnetic and contact NMEs
GT_NMES = {
    "EM": {
        "T1": {
            "10C": (-0.375, 0.087, 0.082, 0.045), "14O": (-0.484, 0.181, 0.083, 0.043),
            "26Si": (-0.377, 0.126, 0.104, 0.067), "34Ar": (-0.452, 0.231, 0.100, 0.071),
            "38Ca": (-0.483, 0.229, 0.101, 0.071), "26mAl": (-0.188, 0.259, 0.068, 0.106),
            "34Cl": (-0.342, 0.309, 0.071, 0.101), "38mK": (-0.339, 0.331, 0.071, 0.103),
            "42Sc": (-0.217, 0.264, 0.089, 0.124), "46V": (-0.267, 0.238, 0.095, 0.117),
            "50Mn": (-0.276, 0.245, 0.101, 0.122), "54Co": (-0.283, 0.252, 0.105, 0.127),
        },
        "N10": {
            "10C": (-0.337, 0.081, 0.078, 0.046), "14O": (-0.500, 0.222, 0.087, 0.050),
            "26Si": (-0.392, 0.141, 0.105, 0.083), "34Ar": (-0.475, 0.278, 0.100, 0.081),
            "38Ca": (-0.493, 0.270, 0.100, 0.082), "26mAl": (-0.208, 0.270, 0.083, 0.107),
            "34Cl": (-0.408, 0.324, 0.080, 0.101), "38mK": (-0.397, 0.338, 0.081, 0.102),
            "42Sc": (-0.226, 0.234, 0.093, 0.111), "46V": (-0.268, 0.232, 0.101, 0.116),
            "50Mn": (-0.274, 0.241, 0.105, 0.120), "54Co": (-0.281, 0.251, 0.110, 0.126),
        },
        "N8": {
            "10C": (-0.340, 0.082, 0.079, 0.047), "14O": (-0.501, 0.223, 0.087, 0.050),
            "26Si": (-0.394, 0.143, 0.106, 0.085), "34Ar": (-0.477, 0.280, 0.102, 0.082),
            "38Ca": (-0.496, 0.271, 0.102, 0.083), "26mAl": (-0.210, 0.271, 0.085, 0.108),
            "34Cl": (-0.410, 0.326, 0.082, 0.103), "38mK": (-0.399, 0.340, 0.082, 0.103),
            "42Sc": (-0.228, 0.237, 0.095, 0.113), "46V": (-0.272, 0.235, 0.103, 0.119),
            "50Mn": (-0.278, 0.243, 0.107, 0.122), "54Co": (-0.284, 0.253, 0.112, 0.128),
        },
    },
    "SAT": {
        "T1": {
            "10C": (-0.331, 0.089, 0.066, 0.042), "14O": (-0.434, 0.180, 0.065, 0.039),
            "26Si": (-0.330, 0.122, 0.077, 0.056), "34Ar": (-0.396, 0.202, 0.074, 0.056),
            "38Ca": (-0.423, 0.210, 0.075, 0.058), "26mAl": (-0.183, 0.228, 0.057, 0.080),
            "34Cl": (-0.300, 0.272, 0.056, 0.076), "38mK": (-0.311, 0.291, 0.057, 0.076),
            "42Sc": (-0.200, 0.221, 0.068, 0.086), "46V": (-0.243, 0.208, 0.074, 0.087),
            "50Mn": (-0.244, 0.214, 0.076, 0.089), "54Co": (-0.246, 0.212, 0.078, 0.089),
        },
        "N10": {
            "10C": (-0.293, 0.082, 0.063, 0.043), "14O": (-0.457, 0.228, 0.069, 0.045),
            "26Si": (-0.354, 0.134, 0.080, 0.068), "34Ar": (-0.436, 0.270, 0.077, 0.066),
            "38Ca": (-0.442, 0.248, 0.075, 0.065), "26mAl": (-0.196, 0.243, 0.068, 0.083),
            "34Cl": (-0.394, 0.298, 0.065, 0.079), "38mK": (-0.366, 0.303, 0.064, 0.077),
            "42Sc": (-0.208, 0.205, 0.071, 0.082), "46V": (-0.241, 0.207, 0.077, 0.088),
            "50Mn": (-0.239, 0.210, 0.078, 0.087), "54Co": (-0.239, 0.215, 0.079, 0.089),
        },
        "N8": {
            "10C": (-0.294, 0.082, 0.063, 0.042), "14O": (-0.455, 0.225, 0.069, 0.045),
            "26Si": (-0.354, 0.133, 0.080, 0.068), "34Ar": (-0.436, 0.268, 0.078, 0.067),
            "38Ca": (-0.443, 0.249, 0.077, 0.066), "26mAl": (-0.196, 0.244, 0.068, 0.083),
            "34Cl": (-0.392, 0.298, 0.066, 0.079), "38mK": (-0.366, 0.304, 0.065, 0.078),
            "42Sc": (-0.209, 0.207, 0.071, 0.083), "46V": (-0.242, 0.209, 0.078, 0.088),
            "50Mn": (-0.241, 0.212, 0.079, 0.088), "54Co": (-0.242, 0.217, 0.080, 0.090),
        },
    },
}

# Table 13 (tab:phase3) & Table 4 (tab:charge_radii) of 2611.18843
PHASE3_INFO = {
    # name: (P0, dC0, dL0sub, dU, dS, dr, dRec, RW_anch_mean[fm])
    "10C":   (2.39308,  -0.00019, -0.00002, 0.00044, 0.00444, -0.00053, -0.00054, 0.5*(2.988+2.909)),
    "14O":   (44.4364,  -0.0129,  -0.0001,  0.0118,  0.0650,  -0.0057,  -0.0119,  0.5*(3.138+3.141)),
    "26Si":  (1063.8,   -1.50,     0.024,   0.52,    1.73,    -0.085,   -0.29,    0.5*(3.586+3.552)),
    "34Ar":  (3522.0,   -9.6,      0.24,    2.2,     6.3,     -0.24,    -0.93,    0.5*(3.854+3.828)),
    "38Ca":  (5494.5,  -19.0,      0.62,    3.8,    10.3,     -0.35,    -1.4,     0.5*(3.941+3.924)),
    "26mAl": (495.37,   -0.51,     0.008,   0.23,    0.85,    -0.045,   -0.11,    0.5*(3.582+3.564)),
    "34Cl":  (2062.5,   -4.5,      0.10,    1.2,     3.8,     -0.15,    -0.49,    0.5*(3.862+3.850)),
    "38mK":  (3403.1,   -9.7,      0.29,    2.3,     6.6,     -0.24,    -0.80,    0.5*(3.947+3.944)),
    "42Sc":  (4614.4,  -16.4,      0.60,    3.4,     9.5,     -0.31,    -1.0,     0.5*(4.104+4.136)),
    "46V":   (7425.9,  -33.3,      1.5,     5.9,    15.7,     -0.47,    -1.7,     0.5*(4.162+4.192)),
    "50Mn":  (11048.2, -58.2,      3.3,     9.4,    24.0,     -0.67,    -2.5,     0.5*(4.145+4.161)),
    "54Co":  (16176.8, -99.9,      6.9,    14.7,    35.9,     -0.92,    -3.7,     0.5*(4.129+4.143)),
}

# Table 6 (tab:Fermi_3b) of 2611.18843: EM-consistent density v2 M_{F,p}^{+,3b}
NOV_M3B_EM_V2 = {
    "10C": -10.4, "14O": -17.7, "26Si": -57.7, "34Ar": -94.6, "38Ca": -116.4,
    "26mAl": -48.4, "34Cl": -82.8, "38mK": -103.7, "42Sc": -128.7,
    "46V": -154.5, "50Mn": -176.3, "54Co": -194.7,
}

# Crosas & Mereghetti (arXiv:2612.02397 Table 1): exact MSbar_chi O(alpha^2 Z) and Z^0 O(alpha^2) fractional shifts
CROSAS_A2Z_REL = {
    "10C":   (2.39308 - 2.39146) / 2.39146, "14O":   (44.436  - 44.394)  / 44.394,
    "26Si":  (1063.84 - 1061.96) / 1061.96, "34Ar":  (3521.96 - 3513.86) / 3513.86,
    "38Ca":  (5494.5  - 5480.4)  / 5480.4,  "26mAl": (495.37  - 494.56)  / 494.56,
    "34Cl":  (2062.48 - 2058.01) / 2058.01, "38mK":  (3403.04 - 3394.75) / 3394.75,
    "42Sc":  (4614.4  - 4601.9)  / 4601.9,  "46V":   (7425.9  - 7403.8)  / 7403.8,
    "50Mn":  (11048.1 - 11012.3) / 11012.3, "54Co":  (16176.7 - 16119.9) / 16119.9,
}
CROSAS_Z0A2_REL = {
    "10C":   (2.39313 - 2.39308) / 2.39308, "14O":   (44.438  - 44.436)  / 44.436,
    "26Si":  (1063.87 - 1063.84) / 1063.84, "34Ar":  (3522.09 - 3521.96) / 3521.96,
    "38Ca":  (5494.7  - 5494.5)  / 5494.5,  "26mAl": (495.39  - 495.37)  / 495.37,
    "34Cl":  (2062.55 - 2062.48) / 2062.48, "38mK":  (3403.16 - 3403.04) / 3403.04,
    "42Sc":  (4614.6  - 4614.4)  / 4614.4,  "46V":   (7426.1  - 7425.9)  / 7425.9,
    "50Mn":  (11048.5 - 11048.1) / 11048.1, "54Co":  (16177.3 - 16176.7) / 16176.7,
}
# Cao, Hill, Plestid, Vander Griend (arXiv:2611.34804 Table 2): <delta^(2,0)> at mu_L=2 E_m
CHPV_Z0A2_REL = {
    "10C": 0.0133e-3, "14O": 0.0134e-3, "26Si": 0.0144e-3, "34Ar": 0.0177e-3,
    "38Ca": 0.0199e-3, "26mAl": 0.0135e-3, "34Cl": 0.0159e-3, "38mK": 0.0176e-3,
    "42Sc": 0.0191e-3, "46V": 0.0219e-3, "50Mn": 0.0249e-3, "54Co": 0.0285e-3,
}
# Xayavong, Smirnova, Nowacki 2025 (arXiv:2508.18189 Table 2): delta_C = delta_C1 + delta_C2 [%]
XSN25_DC = {
    "10C":   (0.102 + 0.227, np.hypot(0.045, 0.042)),
    "14O":   (0.039 + 0.303, np.hypot(0.021, 0.066)),
    "26Si":  (0.025 + 0.384, np.hypot(0.004, 0.080)),
    "34Ar":  (0.010 + 0.648, np.hypot(0.001, 0.145)),
    "38Ca":  (0.012 + 0.604, np.hypot(0.001, 0.106)),
    "26mAl": (0.007 + 0.279, np.hypot(0.001, 0.059)),
    "34Cl":  (0.052 + 0.525, np.hypot(0.004, 0.112)),
    "38mK":  (0.094 + 0.424, np.hypot(0.003, 0.099)),
    "42Sc":  (0.035 + 0.480, np.hypot(0.020, 0.103)),
    "46V":   (0.072 + 0.541, np.hypot(0.024, 0.113)),
    "50Mn":  (0.041 + 0.466, np.hypot(0.002, 0.097)),
    "54Co":  (0.021 + 0.523, np.hypot(0.001, 0.119)),
}

# Wu et al. (arXiv:2612.03502v2) official Zenodo dataset (doi:10.5281/zenodo.24856624):
# superallowed_decay_data.xlsx (Fit inputs + Nuclear terms at e_max=12 for all 11 global-fit transitions)
# Format: (A, Z_d, t_s, sigma_t_s, delta_C, sigma_delta_C, E0_MeV, Pbar_wu, r_ch_d_fm, R_W_anch_fm)
WU_FIT_INPUTS = {
    "10C":   (10,  5, 1321.80000000, 1.8,      0.001750, 0.000180, 1.39699505,     2.39505445, 2.4277, 2.9485),
    "22Mg":  (22, 11,    7.29300000, 0.016,    0.003850, 0.000180, 3.61349105,   432.58497296, 2.9852, 3.5100),
    "26mAl": (26, 12,    6.35124000, 0.000545, 0.003100, 0.000180, 3.72172105,   494.15420638, 3.0337, 3.5730),
    "26Si":  (26, 13,    2.96900000, 0.0054,   0.004350, 0.000270, 4.32985105,  1060.16061917, 3.0610, 3.5690),
    "34Cl":  (34, 16,    1.52777000, 0.000455, 0.006130, 0.000490, 4.98066305,  2051.01249869, 3.2847, 3.8560),
    "34Ar":  (34, 17,    0.89655000, 0.00081,  0.006590, 0.000400, 5.55083105,  3498.08963863, 3.3100, 3.8410),
    "46V":   (46, 22,    0.42311400, 6.05e-05, 0.006200, 0.000630, 6.54145105,  7339.47775451, 3.6070, 4.1770),
    "50Mn":  (50, 24,    0.28368000, 0.00011,  0.006600, 0.000320, 7.12345405, 10892.32822217, 3.6588, 4.1530),
    "54Co":  (54, 26,    0.19349500, 7.45e-05, 0.007700, 0.000670, 7.73338105, 15905.82920870, 3.6933, 4.1360),
    "62Ga":  (62, 30,    0.11644100, 4.2e-05,  0.014800, 0.002100, 8.67007105, 26362.93354301, 3.9031, 4.3800),
    "74Rb":  (74, 36,    0.06520100, 4.7e-05,  0.016200, 0.002700, 9.90580105, 46454.18055617, 4.1870, 4.6500),
}
# Format: (delta0_CT0_x1000, deltaE_F_x1000, F_alpha2_x1000, dp_x1000, dn_x1000)
WU_NUC_EM = {
    "10C":   (-3.48325174,  +1.00806898, -0.12392737, +0.89256120, +0.30153455),
    "22Mg":  (-2.82225815,  +5.22362529, -0.11925230, +1.25756377, +0.73214525),
    "26mAl": (+0.47772742,  +5.98732341, -0.09975973, +0.66591023, +1.32970447),
    "26Si":  (-2.88616035,  +7.46984219, -0.10633291, +1.27912977, +0.64727882),
    "34Cl":  (+0.01176589, +11.28957745, -0.12305313, +0.57120707, +1.17766991),
    "34Ar":  (-2.63031486, +13.30176338, -0.12847703, +1.12467760, +0.55238158),
    "46V":   (-0.01992050, +21.29429817, -0.06464207, +0.96300282, +1.46890167),
    "50Mn":  (-0.00456906, +25.43675561, -0.02858172, +0.91265580, +1.46105384),
    "54Co":  (+0.03580866, +29.99927624, +0.01600970, +0.84576102, +1.42214480),
    "62Ga":  (-0.43812253, +40.52405755, +0.02046690, +0.94427523, +1.69988463),
    "74Rb":  (+0.16978279, +59.13512977, -0.01892046, +0.62328250, +1.43185030),
}
WU_NUC_GO = {
    "10C":   (-3.11210945,  +0.99367676, -0.11747727, +0.89827611, +0.34660813),
    "22Mg":  (-2.49661956,  +5.31744244, -0.14342568, +1.15248659, +0.71826900),
    "26mAl": (+0.30473018,  +6.02817506, -0.11140133, +0.64865852, +1.21494388),
    "26Si":  (-2.62055652,  +7.51744884, -0.11980816, +1.17157385, +0.63208200),
    "34Cl":  (-0.04178032, +11.72196898, -0.18743783, +0.50487065, +1.09337345),
    "34Ar":  (-2.60792821, +13.80981233, -0.19663847, +1.04740765, +0.49466435),
    "46V":   (-0.32076234, +22.02352796, -0.14413487, +0.89499841, +1.29384429),
    "50Mn":  (-0.26644110, +26.26807961, -0.11185541, +0.85787475, +1.28602626),
    "54Co":  (-0.12118918, +30.97479569, -0.07339566, +0.78662275, +1.25221344),
    "62Ga":  (-0.55427053, +42.16376973, -0.10845766, +0.81939950, +1.51369211),
    "74Rb":  (-0.13253655, +61.41995308, -0.16221419, +0.54918817, +1.26913696),
}

# Positron Wilkinson L_0 fit coefficients (Hayen et al. RMP 90, 015008 (2018) Table II)
WILK_B1_M1, WILK_B1_0, WILK_B1_1, WILK_B2_0 = 0.0701, -0.002308, 0.07936, 0.066463

# Neutron master formula constants (2501.17916v2 Eqs. 28, 35 + 2611.34804v1 Eq. 41)
C_NEUT, SC_NEUT = 5263.284, 0.017
DELTA_R_STATIC_26, SDELTA_R_STATIC_26 = 29.199e-3, 0.001e-3
DELTA_RECOIL, DELTA_RADREC = -2.06e-3, -0.08e-3
LD_FAC_26 = 1.0 + DELTA_R_STATIC_26 + DELTA_RECOIL + DELTA_RADREC  # 1.027059
R_DELTA_MP = 1.0234650
GV_DISP, SGV_DISP, DRV_DISP, SDRV_DISP = 1.01143, 0.00012, 0.02451, 0.00025
GV_LAT,  SGV_LAT,  DRV_LAT,  SDRV_LAT  = 1.011355, np.hypot(0.000024, 0.000074), 0.02436, 0.00016


def numerical_cov(fn, x, eps):
    n = len(x)
    H = np.zeros((n, n))
    f0 = fn(x)
    for i in range(n):
        for j in range(i, n):
            ei = np.zeros(n); ei[i] = eps[i]
            ej = np.zeros(n); ej[j] = eps[j]
            if i == j:
                H[i, i] = (fn(x + ei) - 2.0 * f0 + fn(x - ei)) / eps[i]**2
            else:
                H[i, j] = (fn(x + ei + ej) - fn(x + ei - ej)
                           - fn(x - ei + ej) + fn(x - ei - ej)) / (4.0 * eps[i] * eps[j])
                H[j, i] = H[i, j]
    cov = 2.0 * np.linalg.inv(H)
    errs = np.sqrt(np.diag(cov))
    corr = cov / np.outer(errs, errs)
    return cov, errs, corr


# =============================================================================
# 1. BENCHMARK REPRODUCTION OF NOVARIO ET AL. (arXiv:2611.18843)
# =============================================================================
def build_items(inter="EM", trunc="T1", exclude_10C=True, z0a2=None,
                dC_src="HT20", gV_src="disp", gV_delta=0.0, mu_shift=0.0, remove_U=False,
                subset=None):
    gV0, sgV = (GV_DISP, SGV_DISP) if gV_src == "disp" else (GV_LAT, SGV_LAT)
    gV_eval = gV0 + gV_delta * sgV
    gV_ratio = gV_eval / GV_DISP
    items = []
    for row in TRANSITIONS:
        (name, A, Z, Tz, Q_EC, t, st, dC_pct, sdC_pct, Pbar, sPgV, sPmu, fE, Rch_d,
         MTp, sMTp, MTn, sMTn, MLS, sMLS, MFE, sMFE, MFp, sMFp, MF3b, sMF3b,
         Pbar_t_tab, sPbar_t_tab, Pt_HT, sPt_HT) = row
        if subset is not None:
            if name not in subset:
                continue
        elif exclude_10C and name == "10C":
            continue
        R_ch_uni = np.sqrt(5.0 / 3.0) * Rch_d
        mu_pi = (HBAR_C / R_ch_uni) * np.exp(0.5 - np.euler_gamma)
        gV_mupi = run_gV(mu_pi, gV_eval)
        MGTp, MGTn, MCTp, MCTn = GT_NMES[inter][trunc][name]
        pref_a = (2.0 * ALPHA) / (gV_mupi * MF0)
        dNS_a = pref_a * (MGTp + MGTn + MTp + MTn + MLS)
        sdNS_a = pref_a * np.sqrt(sMTp**2 + sMTn**2 + sMLS**2)
        dp, dn = pref_a * MCTp, pref_a * MCTn

        R_A = 1.2 * A**(1.0 / 3.0)
        E0 = Q_EC * 1e-3 - M_E
        dNSE = -ALPHA * (2.0 / MF0) * (R_A * E0 / HBAR_C) * fE * MFE
        dNSa2 = (2.0 / MF0) * ALPHA**2 * (MFp + MF3b)
        z0_fac = 1.0
        if z0a2 == "crosas":
            z0_fac = 1.0 + CROSAS_Z0A2_REL[name]
        elif z0a2 == "chpv":
            z0_fac = 1.0 + CHPV_Z0A2_REL[name]
        mu_fac = 1.0 + mu_shift * (sPmu / Pbar)
        P0, _, _, dU, _, _, _, _ = PHASE3_INFO[name]
        U_fac = (1.0 - dU / P0) if remove_U else 1.0
        if dC_src == "XSN25":
            dC, sdC = XSN25_DC[name][0] * 1e-2, XSN25_DC[name][1] * 1e-2
        else:
            dC, sdC = dC_pct * 1e-2, sdC_pct * 1e-2
        Pbt = Pbar_t_tab * (gV_ratio**2) * z0_fac * mu_fac * U_fac
        sPbt = sPbar_t_tab * (gV_ratio**2) * z0_fac * mu_fac * U_fac
        Pt_ex = Pbt / (1.0 + dNSE + dNSa2)
        items.append((name, A, Z, Tz, Pbt, sPbt, Pt_ex, dC, sdC, dNS_a, sdNS_a, dp, dn))
    return items


def fit_superallowed(inter="EM", trunc="T1", variant="2C", z0a2=None,
                     dC_src="HT20", gV_src="disp", gV_delta=0.0, mu_shift=0.0,
                     remove_U=False, subset=None):
    exclude_10C = variant[1] in ("C", "D")
    n_lecs = int(variant[0])
    prior_1 = (variant[1] == "D")
    items = build_items(inter, trunc, exclude_10C, z0a2, dC_src, gV_src, gV_delta,
                        mu_shift, remove_U, subset=subset)

    def chi2_fn(p):
        if n_lecs == 0:
            Vud, gp, gn = p[0], 0.0, 0.0
        elif n_lecs == 1:
            Vud, gn = p[0], p[1]
            gp = ((1.0 + KAPPA_P) / KAPPA_N) * gn
        else:
            Vud, gp, gn = p[0], p[1], p[2]
        s = 0.0
        for (name, A, Z, Tz, Pbt, sPbt, Pt_ex, dC, sdC, dNSa, sdNSa, dp, dn) in items:
            lhs = (Pbt + Pt_ex * (dNSa + dp * gp + dn * gn)) * (1.0 - dC)
            sig = np.sqrt((sPbt * (1.0 - dC))**2 + (Pt_ex * sdNSa * (1.0 - dC))**2
                          + ((Pbt + Pt_ex * (dNSa + dp * gp + dn * gn)) * sdC)**2)
            rhs = K_OVER_2GF2 / Vud**2
            s += ((lhs - rhs) / sig)**2
        if prior_1:
            s += gp**2 + gn**2
        return s

    x0 = [0.974] if n_lecs == 0 else ([0.974, -0.5] if n_lecs == 1 else [0.974, 1.0, -0.5])
    res = minimize(chi2_fn, x0, method="BFGS", options={"gtol": 1e-13})
    eps = np.array([1e-5] + [1e-3] * (len(x0) - 1))
    cov, errs, corr = numerical_cov(chi2_fn, res.x, eps)
    _, errs_half, _ = numerical_cov(chi2_fn, res.x, eps * 0.5)
    assert np.allclose(errs, errs_half, rtol=1e-4), f"Hessian convergence failed: {errs} vs {errs_half}"
    dof = len(items) - len(x0)
    return res.x, errs, cov, corr, res.fun, dof, items


print("=" * 80)
print("1. BENCHMARK REPRODUCTION OF NOVARIO ET AL. (arXiv:2611.18843)")
print("=" * 80)
# Table 15 (tab:phase4, Pbar*t) exact check
max_pbt_diff = 0.0
for row in TRANSITIONS:
    (name, A, Z, Tz, Q_EC, t, st, dC_pct, sdC_pct, Pbar, sPgV, sPmu, fE, Rch_d,
     MTp, sMTp, MTn, sMTn, MLS, sMLS, MFE, sMFE, MFp, sMFp, MF3b, sMF3b,
     Pbar_t_tab, sPbar_t_tab, Pt_HT, sPt_HT) = row
    R_A = 1.2 * A**(1.0 / 3.0)
    E0 = Q_EC * 1e-3 - M_E
    dNS_E = -ALPHA * (2.0 / MF0) * (R_A * E0 / HBAR_C) * fE * MFE
    dNS_a2 = (2.0 / MF0) * ALPHA**2 * (MFp + MF3b)
    Pbar_t_calc = Pbar * t * (1.0 + dNS_E + dNS_a2)
    max_pbt_diff = max(max_pbt_diff, abs(Pbar_t_calc - Pbar_t_tab))
assert max_pbt_diff < 0.35, f"Table 15 mismatch: {max_pbt_diff}"
print(f"Table 15 (tab:phase4, Pbar*t) max |calc - tab| across 12 nuclei: {max_pbt_diff:.2f} s (< 0.01% rounding)")

benchmarks_2611 = [
    ("0C", "EM",  0.97413, 0.00013),
    ("0C", "SAT", 0.97405, 0.00013),
    ("1C", "EM",  0.97387, 0.00018),
    ("1C", "SAT", 0.97393, 0.00021),
    ("2C", "EM",  0.97361, 0.00127),
    ("2C", "SAT", 0.97357, 0.00171),
    ("2D", "EM",  0.97430, 0.00047),
    ("2D", "SAT", 0.97409, 0.00041),
]
for var, inter, pub_val, pub_err in benchmarks_2611:
    x, e, _, corr, c2, dof, _ = fit_superallowed(inter, "T1", var)
    diff = x[0] - pub_val
    assert abs(diff) < 6e-5 and abs(e[0] - pub_err) < 3e-5, f"Benchmark failed: {var} {inter}"
    extra = ""
    if len(x) == 3:
        extra = f"  gp={x[1]:+.2f}({e[1]:.2f})  gn={x[2]:+.2f}({e[2]:.2f})  rho_Vp={corr[0,1]:+.3f}"
    print(f"  EFT ({var}) {inter:3s}: calc={x[0]:.5f}({e[0]*1e5:3.0f})  pub={pub_val:.5f}({pub_err*1e5:3.0f})  "
          f"diff={diff*1e5:+4.1f}e-5  chi2/dof={c2/dof:.2f}{extra}")

# =============================================================================
# 2. END-2026 SUPERALLOWED EFT EXTENSIONS, SVD COLLINEARITY & CVC BOUNDS
# =============================================================================
print("\n" + "=" * 80)
print("2. END-2026 SUPERALLOWED EFT: Z^0 O(a^2) QED, XSN25 dC, NLL_s gV, SVD & CVC")
print("=" * 80)


def full_eft_2D_average(z0a2="crosas", dC_src="HT20", gV_src="disp"):
    res_inter = {}
    for inter in ["EM", "SAT"]:
        x0, e_stat, _, corr, c2, dof, _ = fit_superallowed(inter, "T1", "2D", z0a2, dC_src, gV_src)
        x_gVp, *_ = fit_superallowed(inter, "T1", "2D", z0a2, dC_src, gV_src, gV_delta=+1.0)
        x_gVm, *_ = fit_superallowed(inter, "T1", "2D", z0a2, dC_src, gV_src, gV_delta=-1.0)
        x_mup, *_ = fit_superallowed(inter, "T1", "2D", z0a2, dC_src, gV_src, mu_shift=+1.0)
        x_mum, *_ = fit_superallowed(inter, "T1", "2D", z0a2, dC_src, gV_src, mu_shift=-1.0)
        x_N10, *_ = fit_superallowed(inter, "N10", "2D", z0a2, dC_src, gV_src)
        x_N8,  *_ = fit_superallowed(inter, "N8",  "2D", z0a2, dC_src, gV_src)
        x_noU, *_ = fit_superallowed(inter, "T1", "2D", z0a2, dC_src, gV_src, remove_U=True)
        e_gV = max(abs(x_gVp[0] - x0[0]), abs(x_gVm[0] - x0[0]))
        e_mu = max(abs(x_mup[0] - x0[0]), abs(x_mum[0] - x0[0]))
        e_CC = np.hypot(x_N10[0] - x0[0], x_N10[0] - x_N8[0])
        e_U  = abs(x_noU[0] - x0[0])
        res_inter[inter] = (x0[0], e_stat[0], e_gV, e_mu, e_CC, e_U, x0[1], x0[2])
    # Average EM and SAT following Novario et al. (2611.18843 Eq. 56)
    v_em, v_sat = res_inter["EM"], res_inter["SAT"]
    val = 0.5 * (v_em[0] + v_sat[0])
    s_stat = 0.5 * (v_em[1] + v_sat[1])
    s_gV   = 0.5 * (v_em[2] + v_sat[2])
    s_mu   = 0.5 * (v_em[3] + v_sat[3])
    s_CC   = 0.5 * (v_em[4] + v_sat[4])
    s_U    = 0.5 * (v_em[5] + v_sat[5])
    s_chi  = 0.5 * abs(v_em[0] - v_sat[0])
    s_tot  = np.sqrt(s_stat**2 + s_gV**2 + s_mu**2 + s_CC**2 + s_U**2 + s_chi**2)
    return val, s_tot, (s_stat, s_gV, s_mu, s_CC, s_U, s_chi), res_inter


print("\n(a) Incremental impact of post-Nov-13-2026 updates on EFT fits (11 transitions):")
for var in ["0C", "2C", "2D"]:
    print(f"  Variant ({var}):")
    for lbl, z0, dc, gv in [
        ("Novario26 baseline",   None,     "HT20",  "disp"),
        ("+Crosas26 Z0a2",       "crosas", "HT20",  "disp"),
        ("+CHPV26 Z0a2",         "chpv",   "HT20",  "disp"),
        ("+Crosas26 + XSN25 dC", "crosas", "XSN25", "disp"),
        ("+Crosas26 + Lat gV",   "crosas", "HT20",  "lat"),
        ("+Crosas26+XSN25+Lat",  "crosas", "XSN25", "lat"),
    ]:
        xE, eE, _, cE, c2E, dE, _ = fit_superallowed("EM",  "T1", var, z0, dc, gv)
        xS, eS, _, cS, c2S, dS, _ = fit_superallowed("SAT", "T1", var, z0, dc, gv)
        if var == "0C":
            print(f"    {lbl:22s}: EM={xE[0]:.5f}({eE[0]*1e5:2.0f}) [c2/10={c2E/dE:.2f}] | "
                  f"SAT={xS[0]:.5f}({eS[0]*1e5:2.0f}) [c2/10={c2S/dS:.2f}]")
        else:
            print(f"    {lbl:22s}: EM={xE[0]:.5f}({eE[0]*1e5:3.0f}) gp={xE[1]:+.2f} gn={xE[2]:+.2f} | "
                  f"SAT={xS[0]:.5f}({eS[0]*1e5:3.0f}) gp={xS[1]:+.2f} gn={xS[2]:+.2f}")

print("\n(b) Full EFT (2D) EM/SAT-averaged error budgets (reproducing 2611.18843 Eq. 56):")
eft2d_summary = {}
for lbl, z0, dc, gv in [
    ("Novario26 baseline (Eq. 56)", None,     "HT20",  "disp"),
    ("EFT2D+Crosas26+HT20 [disp]",  "crosas", "HT20",  "disp"),
    ("EFT2D+Crosas26+XSN25[disp]",  "crosas", "XSN25", "disp"),
    ("EFT2D+Crosas26+HT20 [lat]",   "crosas", "HT20",  "lat"),
    ("EFT2D+Crosas26+XSN25[lat]",   "crosas", "XSN25", "lat"),
]:
    val, stot, (ss, sg, sm, scc, su, schi), _ = full_eft_2D_average(z0, dc, gv)
    eft2d_summary[lbl] = (val, stot)
    print(f"  {lbl:28s}: Vud={val:.5f}({ss*1e5:2.0f})st({sg*1e5:2.0f})gV({sm*1e5:1.0f})mu"
          f"({scc*1e5:1.0f})CC({su*1e5:1.0f})U({schi*1e5:2.0f})chi => TOT={stot*1e5:2.0f}x10^-5")
assert abs(eft2d_summary["Novario26 baseline (Eq. 56)"][0] - 0.97420) < 2e-5
print(f"  Shift from Novario26 Eq. (56) baseline: +Crosas26 [disp] = {(eft2d_summary['EFT2D+Crosas26+HT20 [disp]'][0]-eft2d_summary['Novario26 baseline (Eq. 56)'][0])*1e5:+.1f}x10^-5 "
      f"(+Lat gV = {(eft2d_summary['EFT2D+Crosas26+HT20 [lat]'][0]-eft2d_summary['Novario26 baseline (Eq. 56)'][0])*1e5:+.1f}x10^-5)")
print("  Note: Novario26 Eq. (57) / 2611.18830 Eq. (8) conservative published value = 0.97390(60).")

print("\n(c) Exact Fisher/SVD eigenstructure of 11-transition EFT (2C, +Crosas26, HT20, disp):")
for inter in ["EM", "SAT"]:
    x, e, cov, corr, c2, dof, items = fit_superallowed(inter, "T1", "2C", "crosas", "HT20", "disp")
    N = len(items)
    X = np.zeros((N, 3))
    sig_y = np.zeros(N)
    for k, (name, A, Z, Tz, Pbt, sPbt, Pt_ex, dC, sdC, dNSa, sdNSa, dp, dn) in enumerate(items):
        base = (Pbt + Pt_ex * dNSa) * (1.0 - dC)
        sig_base = np.sqrt((sPbt * (1.0 - dC))**2 + (Pt_ex * sdNSa * (1.0 - dC))**2 + (base * sdC / (1.0 - dC))**2)
        sig_y[k] = 0.5 * sig_base / base
        X[k, 0] = 1.0
        X[k, 1] = 0.5 * (Pt_ex * dp * (1.0 - dC)) / base
        X[k, 2] = 0.5 * (Pt_ex * dn * (1.0 - dC)) / base
    Aw = (X @ np.diag([1e-3, 1.0, 1.0])) / sig_y[:, None]
    _, svals, Vt = np.linalg.svd(Aw, full_matrices=False)
    F = Aw.T @ Aw
    C_lin = np.linalg.inv(F)
    VIF = np.diag(F) * np.diag(C_lin)
    slope = cov[0, 1] / cov[1, 1]
    sig_cond = np.sqrt(cov[0, 0] - cov[0, 1]**2 / cov[1, 1])
    Vud_gp0 = x[0] - slope * x[1]
    assert abs(np.sqrt(C_lin[0, 0]) * 1e-3 * x[0] - e[0]) / e[0] < 0.015
    print(f"  {inter:3s}: s = [{svals[0]:.4f}, {svals[1]:.4f}, {svals[2]:.4f}], kappa = {svals[0]/svals[2]:.2f}")
    print(f"       VIF = [lnVud:{VIF[0]:.2f}, gp:{VIF[1]:.2f}, gn:{VIF[2]:.2f}]")
    print(f"       soft mode v3 = [{Vt[2,0]:+.4f} (1e3 dlnVud), {Vt[2,1]:+.4f} (gp), {Vt[2,2]:+.4f} (gn)]")
    print(f"       exact profile dVud/dgp = {slope*1e4:+.3f}e-4, sigma(Vud|gp) = {sig_cond*1e4:.3f}e-4, Vud(gp=0) = {Vud_gp0:.5f}({sig_cond*1e5:.0f})")

print("\n(d) CVC-constrained unitarity restoration bounds (11 transitions, EFT 0C+Crosas26):")
Vud_unit_Kl3 = np.sqrt(1.0 - (0.21656 / 0.9698)**2 - VUB2)
for inter in ["EM", "SAT"]:
    _, _, _, _, c2_0C, dof_0C, items = fit_superallowed(inter, "T1", "0C", "crosas", "HT20", "disp")
    Zs = np.array([it[2] for it in items], dtype=float)
    Tzs = np.array([it[3] for it in items], dtype=float)
    dps = np.array([it[11] for it in items], dtype=float)
    dns = np.array([it[12] for it in items], dtype=float)
    mechs = [
        ("Universal c0",          np.ones_like(Zs)),
        ("Linear c1*(Z/20)",      Zs / 20.0),
        ("Quadratic c2*(Z/20)^2", (Zs / 20.0)**2),
        ("LEC gp * dp_i",         dps),
        ("LEC gn * dn_i",         dns),
        ("Isospin cT*(1+2Tz)",    1.0 + 2.0 * Tzs),
    ]
    print(f"  [{inter}] Target Vud_unit(Kl3) = {Vud_unit_Kl3:.5f} (baseline 0C chi2={c2_0C:.2f}, dof={dof_0C}):")
    for mname, basis in mechs:
        def c2_fixed(c_arr):
            c = c_arr[0]
            s = 0.0
            for k, (name, A, Z, Tz, Pbt, sPbt, Pt_ex, dC, sdC, dNSa, sdNSa, dp, dn) in enumerate(items):
                lhs = (Pbt + Pt_ex * (dNSa + c * basis[k])) * (1.0 - dC)
                sig = np.sqrt((sPbt * (1.0 - dC))**2 + (Pt_ex * sdNSa * (1.0 - dC))**2
                              + ((Pbt + Pt_ex * (dNSa + c * basis[k])) * sdC)**2)
                s += ((lhs - K_OVER_2GF2 / Vud_unit_Kl3**2) / sig)**2
            return s
        res = minimize(c2_fixed, [0.0], method="BFGS")
        print(f"    {mname:22s}: c={res.x[0]:+.5f}, mean_shift={np.mean(res.x[0]*basis)*1e3:+.3f}e-3, "
              f"chi2={res.fun:5.2f} (dchi2={res.fun-c2_0C:+6.2f}, p={chi2_dist.sf(res.fun, 10):.4f})")

# =============================================================================
# 3. COMPLETE AUDIT & UNCORRECTED-CONTROL REFIT: WU ET AL. VS NOVARIO ET AL.
# =============================================================================
print("\n" + "=" * 80)
print("3. COMPLETE AUDIT & CONTROL REFIT: WU ET AL. (2612.03502) VS NOVARIO ET AL. (2611.18843)")
print("=" * 80)

# 3(a) Exact Lambda-invariance verification (54Co, Z=26)
Z_test = 26
R_test = np.sqrt(5.0 / 3.0) * 3.688
mu_pi_test = (HBAR_C / R_test) * np.exp(0.5 - np.euler_gamma)
gV_test = run_gV(mu_pi_test, GV_DISP)
r12_test = 4.50       # fm (Novario Table 3)
rijk_test = 1.5 * 4.82  # fm (Novario Table 6)


def rate_a2_true_EFT(ln_Lam):
    Lam = np.exp(ln_Lam)
    ell = np.log(mu_pi_test / Lam)
    Cd = -ALPHA**2 * (ell - 7.0 / 8.0 + np.euler_gamma)
    Cd3 = -ALPHA**2 * (0.5 * ell - 0.5 + 0.5 * np.euler_gamma)
    MFp = -Z_test * MF0 * np.log(r12_test * Lam / HBAR_C)
    MF3 = -0.5 * Z_test * (Z_test - 1) * MF0 * np.log(rijk_test * Lam / HBAR_C)
    return 2.0 * Z_test * Cd + 2.0 * Z_test * (Z_test - 1) * Cd3 + (2.0 * ALPHA**2 / MF0) * (MFp + MF3)


def rate_a2_Wu(ln_Lam):
    Lam = np.exp(ln_Lam)
    ell = np.log(mu_pi_test / Lam)
    # Wu et al. (2612.03502) Eq. (S23) & Eq. (3) (omitting M_F^{+,3b} and dividing M_F^+ by g_V):
    MFp = -Z_test * MF0 * np.log(r12_test * Lam / HBAR_C)
    return (-ALPHA**2 * Z_test * (2.0 * ell - 13.0 / 8.0 + 2.0 * np.euler_gamma)
            - ALPHA**2 * Z_test * (Z_test - 1) * (ell + np.euler_gamma - 0.75)
            + (2.0 * ALPHA**2 / (gV_test * MF0)) * MFp)


lnL0 = np.log(HBAR_C / (1.2 * 54**(1.0 / 3.0)))
d_true = (rate_a2_true_EFT(lnL0 + 1e-4) - rate_a2_true_EFT(lnL0 - 1e-4)) / 2e-4
d_wu = (rate_a2_Wu(lnL0 + 1e-4) - rate_a2_Wu(lnL0 - 1e-4)) / 2e-4
d_wu_exact = ALPHA**2 * Z_test * (Z_test - 1) + 2.0 * ALPHA**2 * Z_test * (1.0 - 1.0 / gV_test)
assert abs(d_true) < 1e-13, f"True EFT Lambda invariance failed: {d_true}"
assert abs(d_wu - d_wu_exact) < 1e-12, f"Wu Lambda-derivative theorem failed: {d_wu} vs {d_wu_exact}"
# Also verify 74Rb (Z=36, rch=4.1870 fm) Wu Lambda-violation derivative including 1/g_V term
Z_74 = 36
mu_pi_74 = (HBAR_C / (np.sqrt(5.0 / 3.0) * 4.1870)) * np.exp(0.5 - np.euler_gamma)
gV_74 = run_gV(mu_pi_74, GV_DISP)
d_wu_74 = ALPHA**2 * Z_74 * (Z_74 - 1) + 2.0 * ALPHA**2 * Z_74 * (1.0 - 1.0 / gV_74)
assert abs(d_wu_74 - 67.1622e-3) < 1e-6, f"74Rb Wu Lambda-derivative mismatch: {d_wu_74}"
print("\n(a) Exact Lambda-invariance verification (54Co, Z=26; 74Rb, Z=36):")
print(f"  True EFT d(ln Gamma)/d(ln Lambda) = {d_true:.2e} (exact zero)")
print(f"  Wu et al. 54Co d(ln Gamma)/d(ln Lambda) = {d_wu*1e3:+.4f}e-3 (analytic: {d_wu_exact*1e3:+.4f}e-3)")
print(f"  Wu et al. 74Rb d(ln Gamma)/d(ln Lambda) = {d_wu_74*1e3:+.4f}e-3 (3-body: {ALPHA**2*Z_74*(Z_74-1)*1e3:+.4f}e-3 + 2-body 1/gV: {2*ALPHA**2*Z_74*(1-1/gV_74)*1e3:+.4f}e-3)")

# 3(b) Exact reproduction of Wu et al. published global fits + complete 6-correction model
WU_11 = ["10C", "22Mg", "26mAl", "26Si", "34Cl", "34Ar", "46V", "50Mn", "54Co", "62Ga", "74Rb"]
WU_10 = ["22Mg", "26mAl", "26Si", "34Cl", "34Ar", "46V", "50Mn", "54Co", "62Ga", "74Rb"]
OV_8  = ["10C", "26mAl", "26Si", "34Cl", "34Ar", "46V", "50Mn", "54Co"]
OV_7  = ["26mAl", "26Si", "34Cl", "34Ar", "46V", "50Mn", "54Co"]
NOV_11 = ["14O", "26Si", "34Ar", "38Ca", "26mAl", "34Cl", "38mK", "42Sc", "46V", "50Mn", "54Co"]
GV_WU = 1.01494
C3B_PREF = MF0 * ALPHA**2
NOV_TRANS_MAP = {row[0]: row for row in TRANSITIONS}


def fermi_F0_pos(Z, E):
    p = math.sqrt(max(E * E - M_E * M_E, 1e-30))
    beta = p / E
    eta = math.sqrt(1.0 - (ALPHA * Z)**2)
    y = -ALPHA * Z / beta
    g = special.gamma(eta + 1j * y)
    return (abs(g)**2) * math.exp(math.pi * y) * ((2.0 * p)**(2.0 * (eta - 1.0)))


def compute_wu_6_corrections(p, nuc_dict):
    A, Z, t_s, sig_t, dC, sig_dC, E0, Pbar_wu, rch, rw_anch = WU_FIT_INPUTS[p]
    d0_x, dE_x, fa2_x, dp_x, dn_x = nuc_dict[p]
    R_A = 1.2 * (A**(1.0 / 3.0))
    R_s = math.sqrt(5.0 / 3.0) * rch
    R_nat = R_s * M_E / HBAR_C
    Rw_nat = math.sqrt(5.0 / 3.0) * rw_anch * M_E / HBAR_C

    def w(E):
        pp = math.sqrt(max(E * E - M_E * M_E, 0.0))
        return pp * E * (E0 - E)**2 * fermi_F0_pos(Z, E)

    den, _ = integrate.quad(w, M_E, E0, limit=200)
    avg_W, _ = integrate.quad(lambda E: w(E) * (E / M_E), M_E, E0, limit=200)
    avg_invW, _ = integrate.quad(lambda E: w(E) * (M_E / E), M_E, E0, limit=200)
    avg_W2, _ = integrate.quad(lambda E: w(E) * ((E / M_E)**2), M_E, E0, limit=200)
    avg_W /= den; avg_invW /= den; avg_W2 /= den
    W0 = E0 / M_E

    # 1. C_delta + C_delta^{3b} finite parts (Novario Eqs. 8-9 vs Wu Eq. S23)
    c1_Cd = ALPHA**2 * Z / 8.0 + ALPHA**2 * Z * (Z - 1) / 4.0
    # 2. O(alpha^2 Z) ultrasoft QED (2511.05446 / 2612.02397; exact where tabulated, 2.548*a^2*Z else)
    c2_a2Z = CROSAS_A2Z_REL[p] if p in CROSAS_A2Z_REL else 2.548 * ALPHA**2 * Z
    # 3. Omitted 3-body Fermi M_{F,p}^{+,3b} (exact Table 6 for overlap; Eq. 49 scaling for 22Mg, 62Ga, 74Rb)
    if p in NOV_M3B_EM_V2:
        M3b_em = NOV_M3B_EM_V2[p]
        M3b_ad, sM3b_ad = NOV_TRANS_MAP[p][24], NOV_TRANS_MAP[p][25]
    else:
        M3b_em = -0.5 * Z * (Z - 1) * MF0 * math.log(1.4898 * R_s / R_A)
        M3b_ad = -0.5 * Z * (Z - 1) * MF0 * math.log(1.5535 * R_s / R_A)
        sM3b_ad = 0.10 * abs(M3b_ad)
    c3_em = C3B_PREF * M3b_em
    c3_ad = C3B_PREF * M3b_ad
    s3_ad = C3B_PREF * sM3b_ad
    # 4. Remove spurious 1/g_V(M_pi) on dE and F_alpha2 (Wu Eqs. 3-4, S21)
    c4_gV = (dE_x * 1e-3 + fa2_x * 1e-3) * (GV_WU - 1.0)
    # 5. Nuclear recoil R(E0) = 1 - 3 E0 / (2 M_A) (Novario Eq. 80)
    c5_rec = -3.0 * E0 / (2.0 * A * 931.494)
    # 6. L_0^{sub} remainder (Novario App. B.3 Eq. eq:L0subpure vs Cirigliano 2024 App. G)
    c6_L0sub = (ALPHA * Z) * (WILK_B1_M1 * R_nat * avg_invW + WILK_B1_0 + WILK_B1_1 * R_nat * avg_W) + WILK_B2_0 * (ALPHA * Z)**2
    # Weak-radius shift in C^sub (R_W^anch vs r_ch,d) & single-nucleon g_V shift (1.01494 -> 1.014848)
    c_shape = -0.2 + (4.0 / 15.0) * (avg_W / W0) + (2.0 / 15.0) * (avg_invW / W0) - (4.0 / 15.0) * (avg_W2 / (W0**2))
    c_Rw = ((W0 * Rw_nat)**2 - (W0 * R_nat)**2) * c_shape
    c_gVrun = (1.014848 / GV_WU)**2 - 1.0

    # Exact Novario Pbar_anch where available; analytic 6-piece Pbar for 22Mg, 62Ga, 74Rb
    Pbar_model_rel = c1_Cd + c2_a2Z + c5_rec + c6_L0sub + c_Rw + c_gVrun
    if p in NOV_TRANS_MAP:
        Pbar_corr = NOV_TRANS_MAP[p][9]
        Pbar_exact_rel = Pbar_corr / Pbar_wu - 1.0
    else:
        Pbar_corr = Pbar_wu * (1.0 + Pbar_model_rel)
        Pbar_exact_rel = Pbar_model_rel

    sum5_em = c1_Cd + c2_a2Z + c3_em + c4_gV + c_Rw + c5_rec  # omits L0sub and gVrun
    sum5_ad = c1_Cd + c2_a2Z + c3_ad + c4_gV + c_Rw + c5_rec
    net6_em = Pbar_exact_rel + c4_gV + c3_em
    net6_ad = Pbar_exact_rel + c4_gV + c3_ad
    return {
        "c1_Cd": c1_Cd, "c2_a2Z": c2_a2Z, "c3_em": c3_em, "c3_ad": c3_ad, "s3_ad": s3_ad,
        "c4_gV": c4_gV, "c5_rec": c5_rec, "c6_L0sub": c6_L0sub, "c_Rw": c_Rw, "c_gVrun": c_gVrun,
        "Pbar_model_rel": Pbar_model_rel, "Pbar_exact_rel": Pbar_exact_rel, "Pbar_corr": Pbar_corr,
        "sum5_em": sum5_em, "sum5_ad": sum5_ad, "net6_em": net6_em, "net6_ad": net6_ad,
    }


corr_em_11 = {p: compute_wu_6_corrections(p, WU_NUC_EM) for p in WU_11}
corr_go_11 = {p: compute_wu_6_corrections(p, WU_NUC_GO) for p in WU_11}

# Assert analytic phase-space decomposition reproduces Novario/Wu Pbar ratio to < 0.08e-3 across all 8 overlap nuclei!
for p in OV_8:
    diff_ps = abs(corr_em_11[p]["Pbar_model_rel"] - corr_em_11[p]["Pbar_exact_rel"])
    assert diff_ps < 0.08e-3, f"Phase-space model mismatch for {p}: {diff_ps*1e3:.3f}e-3"

print("\n(b) Complete 6-correction decomposition (EFT_Novario - Wu26) across all 11 Wu transitions [10^-3]:")
print(f"{'Nucl':5s} {'Z':>2s} {'P_ex-1':>7s} {'P_mod':>7s} {'L0sub':>6s} {'3b_EM':>7s} {'3b_ad':>7s} {'1/gV':>6s} | {'Sum5_ad':>8s} {'Net6_EM':>8s} {'Net6_ad':>8s} | {'dVud6_EM':>8s} {'dVud6_ad':>8s}")
for p in WU_11:
    c = corr_em_11[p]
    Z = WU_FIT_INPUTS[p][1]
    dv_em = -0.5 * 0.9735 * c["net6_em"]
    dv_ad = -0.5 * 0.9735 * c["net6_ad"]
    print(f"{p:5s} {Z:2d} {c['Pbar_exact_rel']*1e3:+7.3f} {c['Pbar_model_rel']*1e3:+7.3f} {c['c6_L0sub']*1e3:+6.3f} "
          f"{c['c3_em']*1e3:+7.3f} {c['c3_ad']*1e3:+7.3f} {c['c4_gV']*1e3:+6.3f} | "
          f"{c['sum5_ad']*1e3:+8.3f} {c['net6_em']*1e3:+8.3f} {c['net6_ad']*1e3:+8.3f} | "
          f"{dv_em*1e4:+7.2f}e-4 {dv_ad*1e4:+7.2f}e-4")


def fit_wu_zenodo(nuclei, nuc_dict, Pbar_override=None, extra_dNS=None, fix_gV=False,
                  extra_rel_err=None, prior_sigma=None, zero_lecs=False):
    def eval_Ft(gp, gn):
        Fts, sigs = [], []
        for p in nuclei:
            A, Z, t_s, sig_t, dC, sig_dC, E0, Pbar_wu, rch, rw_anch = WU_FIT_INPUTS[p]
            d0_x, dE_x, fa2_x, dp_x, dn_x = nuc_dict[p]
            Pbar = Pbar_override[p] if (Pbar_override and p in Pbar_override) else Pbar_wu
            d0 = d0_x * 1e-3
            dE = dE_x * 1e-3
            fa2 = fa2_x * 1e-3
            dp = dp_x * 1e-3
            dn = dn_x * 1e-3
            if fix_gV:
                dE = dE * GV_WU
                d0 = d0 + fa2 * (GV_WU - 1.0)
            dNS = d0 + dE + gp * dp + gn * dn + (extra_dNS[p] if (extra_dNS and p in extra_dNS) else 0.0)
            Ft = C_HT_WU * (t_s * Pbar / K_P2_WU) * (1.0 - dC) * (1.0 + dNS)
            rel2 = (sig_t / t_s)**2 + (sig_dC / (1.0 - dC))**2
            if extra_rel_err and p in extra_rel_err:
                rel2 += extra_rel_err[p]**2
            Fts.append(Ft)
            sigs.append(Ft * math.sqrt(rel2))
        return np.array(Fts), np.array(sigs)

    def chi2_fn(params):
        if zero_lecs:
            Ftbar, gp, gn = params[0], 0.0, 0.0
        else:
            Ftbar, gp, gn = params
        Fts, sigs = eval_Ft(gp, gn)
        c2 = float(np.sum(((Fts - Ftbar) / sigs)**2))
        if (not zero_lecs) and prior_sigma is not None:
            c2 += (gp / prior_sigma)**2 + (gn / prior_sigma)**2
        return c2

    x0 = [3075.0] if zero_lecs else [3075.0, 0.0, 0.0]
    res = minimize(chi2_fn, x0, method="BFGS", options={"gtol": 1e-11})
    eps = np.array([1e-3] + [1e-4] * (len(x0) - 1))
    _, errs, _ = numerical_cov(chi2_fn, res.x, eps)
    Ftbar, sig_Ft = res.x[0], errs[0]
    Vud = math.sqrt(C_HT_WU / Ftbar)
    sig_Vud = 0.5 * Vud * (sig_Ft / Ftbar)
    gp = 0.0 if zero_lecs else res.x[1]
    gn = 0.0 if zero_lecs else res.x[2]
    sgp = 0.0 if zero_lecs else errs[1]
    sgn = 0.0 if zero_lecs else errs[2]
    dof = len(nuclei) - (1 if (zero_lecs or prior_sigma is not None) else 3)
    return {"Vud": Vud, "sig": sig_Vud, "Ft": Ftbar, "sig_Ft": sig_Ft,
            "gp": gp, "sgp": sgp, "gn": gn, "sgn": sgn, "chi2": res.fun, "dof": dof}


# Verify exact reproduction of Wu et al.'s published Zenodo global fits!
r_wu_em_pub = fit_wu_zenodo(WU_11, WU_NUC_EM)
r_wu_go_pub = fit_wu_zenodo(WU_11, WU_NUC_GO)
assert abs(r_wu_em_pub["Vud"] - 0.973054) < 2e-6 and abs(r_wu_em_pub["chi2"] - 5.7641) < 1e-3
assert abs(r_wu_go_pub["Vud"] - 0.973498) < 2e-6 and abs(r_wu_go_pub["chi2"] - 7.6526) < 1e-3

Pbar_corr_map = {p: corr_em_11[p]["Pbar_corr"] for p in WU_11}
d3b_em_map    = {p: corr_em_11[p]["c3_em"] for p in WU_11}
d3b_ad_map    = {p: corr_em_11[p]["c3_ad"] for p in WU_11}
s3b_ad_map    = {p: corr_em_11[p]["s3_ad"] for p in WU_11}

print("\n(c) Complete refits of Wu et al. Zenodo data: UNCORRECTED controls vs ALL 6 corrections (11, 10, 8, 7 transitions):")
wu_refit_cases = [
    ("Wu EM  11-nuc UNCORR (unconst 2A)",            WU_11, WU_NUC_EM, None,          None,       False, None,       None, False),
    ("Wu EM  11-nuc UNCORR (prior=1 2D)",            WU_11, WU_NUC_EM, None,          None,       False, None,       1.0,  False),
    ("Wu EM  11-nuc UNCORR (g=0 0A)",                WU_11, WU_NUC_EM, None,          None,       False, None,       None, True),
    ("Wu EM  11-nuc + 6 corr EM-3b (unconst 2A)",    WU_11, WU_NUC_EM, Pbar_corr_map, d3b_em_map, True,  s3b_ad_map, None, False),
    ("Wu EM  11-nuc + 6 corr EM-3b (prior=1 2D)",    WU_11, WU_NUC_EM, Pbar_corr_map, d3b_em_map, True,  s3b_ad_map, 1.0,  False),
    ("Wu EM  11-nuc + 6 corr EM-3b (g=0 0A)",        WU_11, WU_NUC_EM, Pbar_corr_map, d3b_em_map, True,  s3b_ad_map, None, True),
    ("Wu EM  11-nuc + 6 corr Ad-3b (unconst 2A)",    WU_11, WU_NUC_EM, Pbar_corr_map, d3b_ad_map, True,  s3b_ad_map, None, False),
    ("Wu EM  11-nuc + 6 corr Ad-3b (prior=1 2D)",    WU_11, WU_NUC_EM, Pbar_corr_map, d3b_ad_map, True,  s3b_ad_map, 1.0,  False),
    ("Wu EM  10-nuc (no 10C) UNCORR (2C)",           WU_10, WU_NUC_EM, None,          None,       False, None,       None, False),
    ("Wu EM  10-nuc (no 10C) UNCORR (2D)",           WU_10, WU_NUC_EM, None,          None,       False, None,       1.0,  False),
    ("Wu EM  10-nuc (no 10C) + 6 corr EM-3b (2C)",   WU_10, WU_NUC_EM, Pbar_corr_map, d3b_em_map, True,  s3b_ad_map, None, False),
    ("Wu EM  10-nuc (no 10C) + 6 corr EM-3b (2D)",   WU_10, WU_NUC_EM, Pbar_corr_map, d3b_em_map, True,  s3b_ad_map, 1.0,  False),
    ("Wu EM   8-ov UNCORR (unconst)",                OV_8,  WU_NUC_EM, None,          None,       False, None,       None, False),
    ("Wu EM   8-ov UNCORR (prior=1 2D)",             OV_8,  WU_NUC_EM, None,          None,       False, None,       1.0,  False),
    ("Wu EM   8-ov UNCORR (g=0)",                    OV_8,  WU_NUC_EM, None,          None,       False, None,       None, True),
    ("Wu EM   8-ov + 6 corr EM-3b (unconst)",        OV_8,  WU_NUC_EM, Pbar_corr_map, d3b_em_map, True,  s3b_ad_map, None, False),
    ("Wu EM   8-ov + 6 corr EM-3b (prior=1 2D)",     OV_8,  WU_NUC_EM, Pbar_corr_map, d3b_em_map, True,  s3b_ad_map, 1.0,  False),
    ("Wu EM   8-ov + 6 corr Ad-3b (unconst)",        OV_8,  WU_NUC_EM, Pbar_corr_map, d3b_ad_map, True,  s3b_ad_map, None, False),
    ("Wu EM   8-ov + 6 corr Ad-3b (prior=1 2D)",     OV_8,  WU_NUC_EM, Pbar_corr_map, d3b_ad_map, True,  s3b_ad_map, 1.0,  False),
    ("Wu EM   7-ov (no 10C) UNCORR (unconst 2C)",    OV_7,  WU_NUC_EM, None,          None,       False, None,       None, False),
    ("Wu EM   7-ov (no 10C) UNCORR (prior=1 2D)",    OV_7,  WU_NUC_EM, None,          None,       False, None,       1.0,  False),
    ("Wu EM   7-ov (no 10C) UNCORR (g=0 0C)",        OV_7,  WU_NUC_EM, None,          None,       False, None,       None, True),
    ("Wu EM   7-ov (no 10C) + 6 corr EM-3b (2C)",    OV_7,  WU_NUC_EM, Pbar_corr_map, d3b_em_map, True,  s3b_ad_map, None, False),
    ("Wu EM   7-ov (no 10C) + 6 corr EM-3b (2D)",    OV_7,  WU_NUC_EM, Pbar_corr_map, d3b_em_map, True,  s3b_ad_map, 1.0,  False),
    ("Wu EM   7-ov (no 10C) + 6 corr Ad-3b (2C)",    OV_7,  WU_NUC_EM, Pbar_corr_map, d3b_ad_map, True,  s3b_ad_map, None, False),
    ("Wu EM   7-ov (no 10C) + 6 corr Ad-3b (2D)",    OV_7,  WU_NUC_EM, Pbar_corr_map, d3b_ad_map, True,  s3b_ad_map, 1.0,  False),
    ("Wu EM   7-ov (no 10C) + 6 corr EM-3b (0C)",    OV_7,  WU_NUC_EM, Pbar_corr_map, d3b_em_map, True,  s3b_ad_map, None, True),
    ("Wu GO  11-nuc UNCORR (unconst 2A)",            WU_11, WU_NUC_GO, None,          None,       False, None,       None, False),
    ("Wu GO  11-nuc UNCORR (prior=1 2D)",            WU_11, WU_NUC_GO, None,          None,       False, None,       1.0,  False),
    ("Wu GO  11-nuc + 6 corr EM-3b (unconst 2A)",    WU_11, WU_NUC_GO, Pbar_corr_map, d3b_em_map, True,  s3b_ad_map, None, False),
    ("Wu GO  11-nuc + 6 corr EM-3b (prior=1 2D)",    WU_11, WU_NUC_GO, Pbar_corr_map, d3b_em_map, True,  s3b_ad_map, 1.0,  False),
    ("Wu GO   8-ov UNCORR (prior=1 2D)",             OV_8,  WU_NUC_GO, None,          None,       False, None,       1.0,  False),
    ("Wu GO   8-ov + 6 corr EM-3b (prior=1 2D)",     OV_8,  WU_NUC_GO, Pbar_corr_map, d3b_em_map, True,  s3b_ad_map, 1.0,  False),
    ("Wu GO   7-ov (no 10C) UNCORR (prior=1 2D)",    OV_7,  WU_NUC_GO, None,          None,       False, None,       1.0,  False),
    ("Wu GO   7-ov (no 10C) + 6 corr EM-3b (2D)",    OV_7,  WU_NUC_GO, Pbar_corr_map, d3b_em_map, True,  s3b_ad_map, 1.0,  False),
]
wu_refit_store = {}
for lbl, nucs, nd, pb, d3, fg, er, pr, zl in wu_refit_cases:
    r = fit_wu_zenodo(nucs, nd, pb, d3, fg, er, pr, zl)
    wu_refit_store[lbl] = r
    print(f"  {lbl:44s}: Vud={r['Vud']:.5f}({r['sig']*1e5:5.1f})  gp={r['gp']:+5.2f}({r['sgp']:.2f})  "
          f"gn={r['gn']:+5.2f}({r['sgn']:.2f})  chi2={r['chi2']:5.2f}/{r['dof']}")

print("\n(d) Apples-to-apples Novario et al. (CCSDT-1) fits on identical 8-ov / 7-ov subsets & 14O bridge:")
nov_sub_store = {}
for sub_lbl, sub in [
    ("8-overlap",                    OV_8),
    ("7-overlap (no 10C)",           OV_7),
    ("7-ov + 38mK + 42Sc + 38Ca",    OV_7 + ["38mK", "42Sc", "38Ca"]),
    ("7-ov + 14O",                   OV_7 + ["14O"]),
    ("Full 11 (Novario baseline)",   NOV_11),
]:
    for inter in ["EM", "SAT"]:
        for var in ["0C", "2C", "2D"]:
            if sub_lbl == "7-ov + 38mK + 42Sc + 38Ca" and (inter == "SAT" or var == "2C"):
                continue
            if sub_lbl in ("7-ov + 14O", "Full 11 (Novario baseline)") and var == "2C":
                continue
            x, e, _, _, c2, dof, _ = fit_superallowed(inter, "T1", var, subset=sub)
            nov_sub_store[(inter, sub_lbl, var)] = (x, e, c2, dof)
            gp = 0.0 if var == "0C" else x[1]; sgp = 0.0 if var == "0C" else e[1]
            gn = 0.0 if var == "0C" else x[2]; sgn = 0.0 if var == "0C" else e[2]
            print(f"  Nov {inter:3s} {sub_lbl:26s} ({var}): Vud={x[0]:.5f}({e[0]*1e5:5.1f})  "
                  f"gp={gp:+5.2f}({sgp:.2f})  gn={gn:+5.2f}({sgn:.2f})  chi2={c2:5.2f}/{dof}")

print("\n(e) Side-by-side Wu/Novario control audit (uncorrected vs corrected, sigma=1 prior vs unconstrained):")
w8u_2d  = wu_refit_store["Wu EM   8-ov UNCORR (prior=1 2D)"]
w8c_2d  = wu_refit_store["Wu EM   8-ov + 6 corr EM-3b (prior=1 2D)"]
w8a_2d  = wu_refit_store["Wu EM   8-ov + 6 corr Ad-3b (prior=1 2D)"]
w8u_2c  = wu_refit_store["Wu EM   8-ov UNCORR (unconst)"]
w8c_2c  = wu_refit_store["Wu EM   8-ov + 6 corr EM-3b (unconst)"]
w8a_2c  = wu_refit_store["Wu EM   8-ov + 6 corr Ad-3b (unconst)"]
n8e_2d  = nov_sub_store[("EM",  "8-overlap", "2D")]
n8s_2d  = nov_sub_store[("SAT", "8-overlap", "2D")]
n8e_2c  = nov_sub_store[("EM",  "8-overlap", "2C")]
n8s_2c  = nov_sub_store[("SAT", "8-overlap", "2C")]

w7u_2d  = wu_refit_store["Wu EM   7-ov (no 10C) UNCORR (prior=1 2D)"]
w7c_2d  = wu_refit_store["Wu EM   7-ov (no 10C) + 6 corr EM-3b (2D)"]
w7a_2d  = wu_refit_store["Wu EM   7-ov (no 10C) + 6 corr Ad-3b (2D)"]
w7u_2c  = wu_refit_store["Wu EM   7-ov (no 10C) UNCORR (unconst 2C)"]
w7c_2c  = wu_refit_store["Wu EM   7-ov (no 10C) + 6 corr EM-3b (2C)"]
w7a_2c  = wu_refit_store["Wu EM   7-ov (no 10C) + 6 corr Ad-3b (2C)"]
n7e_2d  = nov_sub_store[("EM",  "7-overlap (no 10C)", "2D")]
n7s_2d  = nov_sub_store[("SAT", "7-overlap (no 10C)", "2D")]
n7e_2c  = nov_sub_store[("EM",  "7-overlap (no 10C)", "2C")]
n7s_2c  = nov_sub_store[("SAT", "7-overlap (no 10C)", "2C")]

print(f"  [8-ov, sigma=1 prior (2D)]")
print(f"    Wu EM UNCORR (control)  : {w8u_2d['Vud']:.5f}({w8u_2d['sig']*1e5:4.1f})  chi2={w8u_2d['chi2']:4.2f} | diff vs Nov EM = {w8u_2d['Vud']-n8e_2d[0][0]:+.5f}, vs Nov SAT = {w8u_2d['Vud']-n8s_2d[0][0]:+.5f}")
print(f"    Wu EM +6corr (EM-3b)    : {w8c_2d['Vud']:.5f}({w8c_2d['sig']*1e5:4.1f})  chi2={w8c_2d['chi2']:4.2f} | diff vs Nov EM = {w8c_2d['Vud']-n8e_2d[0][0]:+.5f}, vs Nov SAT = {w8c_2d['Vud']-n8s_2d[0][0]:+.5f} (shift from control = {w8c_2d['Vud']-w8u_2d['Vud']:+.5f})")
print(f"    Wu EM +6corr (Ad-3b)    : {w8a_2d['Vud']:.5f}({w8a_2d['sig']*1e5:4.1f})  chi2={w8a_2d['chi2']:4.2f} | diff vs Nov EM = {w8a_2d['Vud']-n8e_2d[0][0]:+.5f}, vs Nov SAT = {w8a_2d['Vud']-n8s_2d[0][0]:+.5f} (shift from control = {w8a_2d['Vud']-w8u_2d['Vud']:+.5f})")
print(f"    Novario EM  (2D)        : {n8e_2d[0][0]:.5f}({n8e_2d[1][0]*1e5:4.1f})  chi2={n8e_2d[2]:4.2f}")
print(f"    Novario SAT (2D)        : {n8s_2d[0][0]:.5f}({n8s_2d[1][0]*1e5:4.1f})  chi2={n8s_2d[2]:4.2f}")
print(f"  [8-ov, UNCONSTRAINED (2A/2C)]")
print(f"    Wu EM UNCORR (control)  : {w8u_2c['Vud']:.5f}({w8u_2c['sig']*1e5:5.1f}) chi2={w8u_2c['chi2']:4.2f} | diff vs Nov EM = {w8u_2c['Vud']-n8e_2c[0][0]:+.5f}, vs Nov SAT = {w8u_2c['Vud']-n8s_2c[0][0]:+.5f}")
print(f"    Wu EM +6corr (EM-3b)    : {w8c_2c['Vud']:.5f}({w8c_2c['sig']*1e5:5.1f}) chi2={w8c_2c['chi2']:4.2f} | diff vs Nov EM = {w8c_2c['Vud']-n8e_2c[0][0]:+.5f}, vs Nov SAT = {w8c_2c['Vud']-n8s_2c[0][0]:+.5f}")
print(f"    Wu EM +6corr (Ad-3b)    : {w8a_2c['Vud']:.5f}({w8a_2c['sig']*1e5:5.1f}) chi2={w8a_2c['chi2']:4.2f} | diff vs Nov EM = {w8a_2c['Vud']-n8e_2c[0][0]:+.5f}, vs Nov SAT = {w8a_2c['Vud']-n8s_2c[0][0]:+.5f}")
print(f"    Novario EM  (2C)        : {n8e_2c[0][0]:.5f}({n8e_2c[1][0]*1e5:5.1f}) chi2={n8e_2c[2]:4.2f}")
print(f"    Novario SAT (2C)        : {n8s_2c[0][0]:.5f}({n8s_2c[1][0]*1e5:5.1f}) chi2={n8s_2c[2]:4.2f}")
print(f"  [7-ov (no 10C), sigma=1 prior (2D)]")
print(f"    Wu EM UNCORR (control)  : {w7u_2d['Vud']:.5f}({w7u_2d['sig']*1e5:4.1f})  chi2={w7u_2d['chi2']:4.2f} | diff vs Nov EM = {w7u_2d['Vud']-n7e_2d[0][0]:+.5f}, vs Nov SAT = {w7u_2d['Vud']-n7s_2d[0][0]:+.5f}")
print(f"    Wu EM +6corr (EM-3b)    : {w7c_2d['Vud']:.5f}({w7c_2d['sig']*1e5:4.1f})  chi2={w7c_2d['chi2']:4.2f} | diff vs Nov EM = {w7c_2d['Vud']-n7e_2d[0][0]:+.5f}, vs Nov SAT = {w7c_2d['Vud']-n7s_2d[0][0]:+.5f} (shift from control = {w7c_2d['Vud']-w7u_2d['Vud']:+.5f})")
print(f"    Wu EM +6corr (Ad-3b)    : {w7a_2d['Vud']:.5f}({w7a_2d['sig']*1e5:4.1f})  chi2={w7a_2d['chi2']:4.2f} | diff vs Nov EM = {w7a_2d['Vud']-n7e_2d[0][0]:+.5f}, vs Nov SAT = {w7a_2d['Vud']-n7s_2d[0][0]:+.5f} (shift from control = {w7a_2d['Vud']-w7u_2d['Vud']:+.5f})")
print(f"    Novario EM  (2D)        : {n7e_2d[0][0]:.5f}({n7e_2d[1][0]*1e5:4.1f})  chi2={n7e_2d[2]:4.2f}")
print(f"    Novario SAT (2D)        : {n7s_2d[0][0]:.5f}({n7s_2d[1][0]*1e5:4.1f})  chi2={n7s_2d[2]:4.2f}")
print(f"  [7-ov (no 10C), UNCONSTRAINED (2C)]")
print(f"    Wu EM UNCORR (control)  : {w7u_2c['Vud']:.5f}({w7u_2c['sig']*1e5:5.1f}) chi2={w7u_2c['chi2']:4.2f} | diff vs Nov EM = {w7u_2c['Vud']-n7e_2c[0][0]:+.5f}, vs Nov SAT = {w7u_2c['Vud']-n7s_2c[0][0]:+.5f}")
print(f"    Wu EM +6corr (EM-3b)    : {w7c_2c['Vud']:.5f}({w7c_2c['sig']*1e5:5.1f}) chi2={w7c_2c['chi2']:4.2f} | diff vs Nov EM = {w7c_2c['Vud']-n7e_2c[0][0]:+.5f}, vs Nov SAT = {w7c_2c['Vud']-n7s_2c[0][0]:+.5f}")
print(f"    Wu EM +6corr (Ad-3b)    : {w7a_2c['Vud']:.5f}({w7a_2c['sig']*1e5:5.1f}) chi2={w7a_2c['chi2']:4.2f} | diff vs Nov EM = {w7a_2c['Vud']-n7e_2c[0][0]:+.5f}, vs Nov SAT = {w7a_2c['Vud']-n7s_2c[0][0]:+.5f}")
print(f"    Novario EM  (2C)        : {n7e_2c[0][0]:.5f}({n7e_2c[1][0]*1e5:5.1f}) chi2={n7e_2c[2]:4.2f}")
print(f"    Novario SAT (2C)        : {n7s_2c[0][0]:.5f}({n7s_2c[1][0]*1e5:5.1f}) chi2={n7s_2c[2]:4.2f}")

# Assert uncorrected control values & EM-specific prior agreement vs unconstrained spread
assert abs(w8u_2d["Vud"] - 0.97334) < 1e-5
assert abs(n8e_2d[0][0] - 0.97345) < 1e-5
assert abs(w7u_2d["Vud"] - 0.97349) < 1e-5
assert abs(n7e_2d[0][0] - 0.97376) < 1e-5
assert abs(w8c_2d["Vud"] - n8e_2d[0][0]) < 1.0e-4
assert abs(w7c_2d["Vud"] - n7e_2d[0][0]) < 1.1e-4
assert abs(w7a_2d["Vud"] - n7e_2d[0][0]) < 1.0e-4
assert 1.4e-3 < (w8c_2c["Vud"] - n8e_2c[0][0]) < 1.5e-3
assert 0.95e-3 < (w7c_2c["Vud"] - n7e_2c[0][0]) < 1.05e-3
wgo8u_2d = wu_refit_store["Wu GO   8-ov UNCORR (prior=1 2D)"]
wgo8c_2d = wu_refit_store["Wu GO   8-ov + 6 corr EM-3b (prior=1 2D)"]
wgo7u_2d = wu_refit_store["Wu GO   7-ov (no 10C) UNCORR (prior=1 2D)"]
wgo7c_2d = wu_refit_store["Wu GO   7-ov (no 10C) + 6 corr EM-3b (2D)"]
assert abs((wgo8u_2d["Vud"] - n8e_2d[0][0]) - (-3.54e-5)) < 1e-6
assert abs((wgo7u_2d["Vud"] - n7e_2d[0][0]) - (-2.00e-4)) < 1e-6
print(f"  Wu GO 2D diffs vs Nov EM: 8-ov UNCORR={wgo8u_2d['Vud']-n8e_2d[0][0]:+.5f} -> +6corr={wgo8c_2d['Vud']-n8e_2d[0][0]:+.5f} | "
      f"7-ov UNCORR={wgo7u_2d['Vud']-n7e_2d[0][0]:+.5f} -> +6corr={wgo7c_2d['Vud']-n7e_2d[0][0]:+.5f}")

jump_14O_em = nov_sub_store[("EM", "7-ov + 14O", "2D")][0][0] - n7e_2d[0][0]
jump_14O_sat = nov_sub_store[("SAT", "7-ov + 14O", "2D")][0][0] - n7s_2d[0][0]
assert jump_14O_em > 5.0e-4
print(f"  14O-only leverage on 7-ov (2D): EM = {jump_14O_em*1e4:+.2f}x10^-4, SAT = {jump_14O_sat*1e4:+.2f}x10^-4 (avg = {0.5*(jump_14O_em+jump_14O_sat)*1e4:+.2f}x10^-4)")

print("\n(f) Term-by-term NME comparison: VS-IMSRG (Wu, 1/gV fixed) vs CCSDT-1 (Novario) [both 1.8/2.0 EM, 10^-3]:")
print(f"{'Nucl':5s} | {'GT+T+LS (Wu / CC / CC-Wu)':>27s} | {'dE (Wu / CC_ad / diff)':>24s} | {'dp (Wu / CC / diff)':>21s} | {'dn (Wu / CC / diff)':>21s}")
for p in OV_8:
    d0_x, dE_x, fa2_x, dp_x, dn_x = WU_NUC_EM[p]
    wu_gt_tls = d0_x - fa2_x
    wu_dE = dE_x * GV_WU
    row = NOV_TRANS_MAP[p]
    (name, A, Z, Tz, Q_EC, t, st, dC_pct, sdC_pct, Pbar, sPgV, sPmu, fE, Rch_d,
     MTp, sMTp, MTn, sMTn, MLS, sMLS, MFE, sMFE, MFp, sMFp, MF3b, sMF3b,
     Pbar_t_tab, sPbar_t_tab, Pt_HT, sPt_HT) = row
    mu_pi = (HBAR_C / (np.sqrt(5.0 / 3.0) * Rch_d)) * np.exp(0.5 - np.euler_gamma)
    gV_mupi = run_gV(mu_pi, GV_DISP)
    MGTp, MGTn, MCTp, MCTn = GT_NMES["EM"]["T1"][p]
    pref_a = (2.0 * ALPHA) / (gV_mupi * MF0)
    cc_gt_tls = pref_a * (MGTp + MGTn + MTp + MTn + MLS) * 1e3
    cc_dp, cc_dn = pref_a * MCTp * 1e3, pref_a * MCTn * 1e3
    R_A = 1.2 * A**(1.0 / 3.0)
    E0 = Q_EC * 1e-3 - M_E
    cc_dE_ad = -ALPHA * (2.0 / MF0) * (R_A * E0 / HBAR_C) * fE * MFE * 1e3
    print(f"{p:5s} | {wu_gt_tls:+7.3f} / {cc_gt_tls:+7.3f} / {cc_gt_tls-wu_gt_tls:+7.3f} | "
          f"{wu_dE:+6.3f} / {cc_dE_ad:+6.3f} / {cc_dE_ad-wu_dE:+6.3f} | "
          f"{dp_x:+5.3f} / {cc_dp:+5.3f} / {cc_dp-dp_x:+6.3f} | "
          f"{dn_x:+5.3f} / {cc_dn:+5.3f} / {cc_dn-dn_x:+6.3f}")

# =============================================================================
# 4. END-2026 FREE NEUTRON |Vud| & PRIOR-FREE JOINT (2C) + NEUTRON FIT
# =============================================================================
print("\n" + "=" * 80)
print("4. END-2026 FREE NEUTRON |Vud| & PRIOR-FREE JOINT SUPERALLOWED (2C) + NEUTRON FIT")
print("=" * 80)

K_N_ME5 = K_CONST / (np.log(2.0) * G_F**2)
f0_static_me5 = 0.0157528 * (DELTA_NP_EXACT / M_E)**5
assert abs(K_N_ME5 / f0_static_me5 - C_NEUT) < 0.02
# Verify 2501.17916v2 Eq. (35) example: Delta_R^V = 0.02426 -> Delta_R(Delta) = 45.03e-3
DR_check_CMS = R_DELTA_MP * (1.0 + 0.02426 - 11.0 * ALPHA / (8.0 * np.pi)) - 1.0
assert abs(DR_check_CMS - 45.03e-3) < 1e-5, f"DR_check_CMS={DR_check_CMS}"


def vud_neutron(tau, stau, lam, slam, gV_src="disp", gV_delta=0.0):
    gV0, sgV = (GV_DISP, SGV_DISP) if gV_src == "disp" else (GV_LAT, SGV_LAT)
    DRV0, SDRV0 = (DRV_DISP, SDRV_DISP) if gV_src == "disp" else (DRV_LAT, SDRV_LAT)
    gV_eval = gV0 + gV_delta * sgV
    DRV_eval = (1.0 + DRV0) * (gV_eval / gV0)**2 - 1.0
    DR = R_DELTA_MP * (1.0 + DRV_eval - 11.0 * ALPHA / (8.0 * np.pi)) - 1.0
    sDR = R_DELTA_MP * SDRV0
    Vud = np.sqrt(C_NEUT / (tau * (1.0 + 3.0 * lam**2) * (1.0 + DR) * LD_FAC_26))
    e_tau = 0.5 * Vud * (stau / tau)
    e_lam = Vud * (3.0 * abs(lam) * slam) / (1.0 + 3.0 * lam**2)
    e_DR  = 0.5 * Vud * (sDR / (1.0 + DR))
    e_LD  = 0.5 * Vud * np.hypot(SDELTA_R_STATIC_26 / LD_FAC_26, SC_NEUT / C_NEUT)
    e_noshared = np.sqrt(e_tau**2 + e_lam**2 + e_LD**2)
    e_tot = np.hypot(e_noshared, e_DR)
    return Vud, e_tot, (e_tau, e_lam, e_DR, e_LD), e_noshared


NEUT_SETS = [
    ("PDG26 UCN avg + PDG26 lam avg",     878.3,  0.4,  -1.2753,  0.0013),
    ("PDG26 all(UCN+beam) + PDG26 lam",   878.6,  0.6,  -1.2753,  0.0013),
    ("UCNtau25 + PERKEO-III (best)",      877.82, 0.29, -1.27641, 0.00056),
    ("PDG26 UCN avg + PERKEO-III",        878.3,  0.4,  -1.27641, 0.00056),
    ("UCNtau25 + aSPECT (Beck 20)",       877.82, 0.29, -1.2677,  0.0028),
    ("UCNtau25 + aCORN (Wietfeldt 24)",   877.82, 0.29, -1.2712,  0.0061),
    ("Beam (Yue 13) + PERKEO-III",        887.7,  2.2,  -1.27641, 0.00056),
]
print("\n(a) End-2026 Free Neutron |Vud^n| (CHPV26 Eq. 41 O(a^2) QED + MGJ26 NLL_s g_V):")
for gV_src in ["disp", "lat"]:
    print(f"  [g_V = {gV_src}]:")
    for lbl, tau, stau, lam, slam in NEUT_SETS:
        V, et, (etau, elam, eDR, eLD), _ = vud_neutron(tau, stau, lam, slam, gV_src)
        print(f"    {lbl:32s}: {V:.5f}({et*1e5:3.0f}) [tau:{etau*1e5:3.0f}, lam:{elam*1e5:3.0f}, gV:{eDR*1e5:2.0f}, QED:{eLD*1e5:1.0f}]")


def fit_joint_2C_neutron(inter="EM", trunc="T1", dC_src="HT20", gV_src="disp",
                         gV_delta=0.0, mu_shift=0.0, remove_U=False,
                         tau=877.82, stau=0.29, lam=-1.27641, slam=0.00056):
    Vud_n, _, _, sVud_n = vud_neutron(tau, stau, lam, slam, gV_src, gV_delta)
    items = build_items(inter, trunc, True, "crosas", dC_src, gV_src, gV_delta, mu_shift, remove_U)

    def chi2_fn(p):
        Vud, gp, gn = p
        s = ((Vud - Vud_n) / sVud_n)**2
        for (name, A, Z, Tz, Pbt, sPbt, Pt_ex, dC, sdC, dNSa, sdNSa, dp, dn) in items:
            lhs = (Pbt + Pt_ex * (dNSa + dp * gp + dn * gn)) * (1.0 - dC)
            sig = np.sqrt((sPbt * (1.0 - dC))**2 + (Pt_ex * sdNSa * (1.0 - dC))**2
                          + ((Pbt + Pt_ex * (dNSa + dp * gp + dn * gn)) * sdC)**2)
            s += ((lhs - K_OVER_2GF2 / Vud**2) / sig)**2
        return s

    res = minimize(chi2_fn, [Vud_n, 0.5, -0.5], method="BFGS", options={"gtol": 1e-13})
    cov, errs, corr = numerical_cov(chi2_fn, res.x, np.array([1e-5, 1e-3, 1e-3]))
    return res.x, errs, cov, corr, res.fun


def full_joint_budget(inter, dC_src, gV_src, tau, stau, lam, slam):
    x0, est, _, corr, f0 = fit_joint_2C_neutron(inter, "T1", dC_src, gV_src, 0.0, 0.0, False, tau, stau, lam, slam)
    xgp, *_ = fit_joint_2C_neutron(inter, "T1", dC_src, gV_src, +1.0, 0.0, False, tau, stau, lam, slam)
    xgm, *_ = fit_joint_2C_neutron(inter, "T1", dC_src, gV_src, -1.0, 0.0, False, tau, stau, lam, slam)
    xmp, *_ = fit_joint_2C_neutron(inter, "T1", dC_src, gV_src, 0.0, +1.0, False, tau, stau, lam, slam)
    xmm, *_ = fit_joint_2C_neutron(inter, "T1", dC_src, gV_src, 0.0, -1.0, False, tau, stau, lam, slam)
    x10, *_ = fit_joint_2C_neutron(inter, "N10", dC_src, gV_src, 0.0, 0.0, False, tau, stau, lam, slam)
    x8,  *_ = fit_joint_2C_neutron(inter, "N8",  dC_src, gV_src, 0.0, 0.0, False, tau, stau, lam, slam)
    xnU, *_ = fit_joint_2C_neutron(inter, "T1", dC_src, gV_src, 0.0, 0.0, True,  tau, stau, lam, slam)
    egV = np.maximum(np.abs(xgp - x0), np.abs(xgm - x0))
    emu = np.maximum(np.abs(xmp - x0), np.abs(xmm - x0))
    eCC = np.sqrt((x10 - x0)**2 + (x10 - x8)**2)
    eU  = np.abs(xnU - x0)
    etot = np.sqrt(est**2 + egV**2 + emu**2 + eCC**2 + eU**2)
    assert egV[1] < 1e-3 and egV[2] < 1e-3, f"gV invariance check failed: {egV}"
    return x0, etot, (est, egV, emu, eCC, eU), f0


print("\n(b) Joint Correlated Fit: Unconstrained Superallowed EFT (2C, ZERO LEC prior) + Free Neutron:")
joint_headline = {}
for gV_src in ["disp", "lat"]:
    _, s2c_em_arr, *_ = fit_superallowed("EM", "T1", "2C", "crosas", "HT20", gV_src)
    _, s2c_sat_arr, *_ = fit_superallowed("SAT", "T1", "2C", "crosas", "HT20", gV_src)
    s2c_em, s2c_sat = s2c_em_arr[0], s2c_sat_arr[0]
    for nlbl, tau, stau, lam, slam in [
        ("UCNtau25+PERKEO-III", 877.82, 0.29, -1.27641, 0.00056),
        ("PDG26 UCN+lam avg",   878.3,  0.4,  -1.2753,  0.0013),
    ]:
        Vn_only, sVn_tot, _, sVn_ns = vud_neutron(tau, stau, lam, slam, gV_src)
        w_n_em  = (1.0 / sVn_ns**2) / (1.0 / sVn_ns**2 + 1.0 / s2c_em**2)
        w_n_sat = (1.0 / sVn_ns**2) / (1.0 / sVn_ns**2 + 1.0 / s2c_sat**2)
        print(f"  [{gV_src} g_V | {nlbl}] (Neutron-only = {Vn_only:.5f}({sVn_tot*1e5:2.0f}); "
              f"neutron Fisher weight on Vud: EM={w_n_em*100:.1f}%, SAT={w_n_sat*100:.1f}%, avg={50*(w_n_em+w_n_sat):.1f}%):")
        em_res = full_joint_budget("EM", "HT20", gV_src, tau, stau, lam, slam)
        sat_res = full_joint_budget("SAT", "HT20", gV_src, tau, stau, lam, slam)
        em_xsn = full_joint_budget("EM", "XSN25", gV_src, tau, stau, lam, slam)
        for tag, (x0, et, (est, egV, emu, eCC, eU), f0) in [
            ("EM  HT20 ", em_res), ("SAT HT20 ", sat_res), ("EM  XSN25", em_xsn)
        ]:
            print(f"    {tag}: Vud={x0[0]:.5f}({est[0]*1e5:2.0f})st({egV[0]*1e5:2.0f})gV({emu[0]*1e5:1.0f})mu"
                  f"({eCC[0]*1e5:2.0f})CC({eU[0]*1e5:2.0f})U => TOT={et[0]*1e5:2.0f}e-5 [c2/9={f0/9:.2f}]")
            print(f"               gp={x0[1]:+.2f}({est[1]:.2f})st({egV[1]:.4f})gV({eCC[1]:.2f})CC({eU[1]:.2f})U => TOT={et[1]:.2f} | "
                  f"gn={x0[2]:+.2f}({et[2]:.2f}) [gV:{egV[2]:.4f}]")
        v_avg = 0.5 * (em_res[0][0] + sat_res[0][0])
        s_chi = 0.5 * abs(em_res[0][0] - sat_res[0][0])
        s_avg = np.hypot(0.5 * (em_res[1][0] + sat_res[1][0]), s_chi)
        joint_headline[(gV_src, nlbl)] = (v_avg, s_avg)
        print(f"    EM/SAT avg (HT20): Vud = {v_avg:.5f}({s_avg*1e5:2.0f})  (chi spread = {s_chi*1e5:.1f}e-5)")

# =============================================================================
# 5. EXACT SCHUR-COMPLEMENT DECOMPOSITION & LEFT/SMEFT MODEL SELECTION
# =============================================================================
print("\n" + "=" * 80)
print("5. SCHUR-COMPLEMENT ORTHOGONAL DECOMPOSITION & LEFT/SMEFT MODEL SELECTION")
print("=" * 80)

# Kaon datasets:
# - FLAG 2024 lat-IB (Nf=2+1+1): pairs updated PDG 2026 Eq. (67.11) / FlaviaNet-Seng22 |V_us|f_+(0) = 0.21656(35)
#   with FLAG 2024 f_+(0) = 0.9698(17) (|V_us| = 0.22330(53)) and FLAG 2024 lat-IB |V_us/V_ud| = 0.23131(45)
#   (decomposed as 0.00028 non-QCD-lat + 0.00035 isosymmetric-fK/fpi lattice, hypot = 0.00045).
# - FLAG 2024 ChPT-IB (Nf=2+1+1) & FLAG 2024 (Nf=2+1): pure FLAG 2024 Eq. (65) experimental inputs 0.21654(41), 0.27599(41).
# - PDG 2026 Sec. 67 (Nf=2+1+1): PDG 2026 Eqs. (67.11)-(67.17) verbatim.
KAON_SETS = [
    ("FLAG 2024 lat-IB (Nf=2+1+1)",  0.21656/0.9698, 0.00035/0.9698, (0.21656/0.9698)*(0.0017/0.9698), 0.23131, 0.00028, 0.00035),
    ("FLAG 2024 ChPT-IB (Nf=2+1+1)", 0.21654/0.9698, 0.00041/0.9698, (0.21654/0.9698)*(0.0017/0.9698), 0.23126, 0.00034, 0.00037),
    ("PDG 2026 Sec. 67 (Nf=2+1+1)",  0.21656/0.9698, 0.00035/0.9698, (0.21656/0.9698)*(0.0017/0.9698), 0.23108, 0.00029, 0.00042),
    ("FLAG 2024 (Nf=2+1)",           0.21654/0.9677, 0.00041/0.9677, (0.21654/0.9677)*(0.0027/0.9677), 0.27599/1.1916, 0.00041/1.1916, (0.27599/1.1916)*(0.0034/1.1916)),
]

SCHUR_STATS = {"max_add_err": 0.0, "max_lin_err": 0.0, "max_nl_drift": 0.0}


def sm_schur(Vud_b, sVud_b, VK3, sK3e, sK3l, rK2, sre, srl, rho):
    Cov_K = np.array([[sK3e**2 + sK3l**2, rho * sK3l * srl],
                      [rho * sK3l * srl,  sre**2 + srl**2]])
    Cov_K_inv = np.linalg.inv(Cov_K)
    obs_K = np.array([VK3, rK2])

    def c2m_fn(p):
        Vus = p[0]; Vud = np.sqrt(1.0 - Vus**2 - VUB2)
        d = obs_K - np.array([Vus, Vus / Vud])
        return float(d @ Cov_K_inv @ d)

    res_m = minimize_scalar(lambda Vus: c2m_fn([Vus]), bounds=(0.15, 0.35), method="bounded", options={"xatol": 1e-14})
    Vus_m = float(res_m.x); Vud_m = np.sqrt(1.0 - Vus_m**2 - VUB2); c2m = float(res_m.fun)
    eps = 1e-6
    d2 = (c2m_fn([Vus_m + eps]) - 2.0 * c2m + c2m_fn([Vus_m - eps])) / eps**2
    sVus_m = np.sqrt(2.0 / d2); sVud_m = sVus_m * (Vus_m / Vud_m)

    def c2f_fn(p):
        Vus = p[0]; Vud = np.sqrt(1.0 - Vus**2 - VUB2)
        return c2m_fn([Vus]) + ((Vud_b - Vud) / sVud_b)**2

    res_f = minimize_scalar(lambda Vus: c2f_fn([Vus]), bounds=(0.15, 0.35), method="bounded", options={"xatol": 1e-14})
    c2f = float(res_f.fun)
    c2_bK_ex = c2f - c2m
    c2_bK_sc = (Vud_b - Vud_m)**2 / (sVud_b**2 + sVud_m**2)
    # 1. Exact nonlinear additive identity: chi2_meson + chi2_beta-K == chi2_SM to machine precision
    add_err = abs((c2m + c2_bK_ex) - c2f)
    assert add_err < 1e-14, f"Additive decomposition error: {add_err}"
    # 2. Exact algebraic linearized Gaussian Schur-complement identity around Vus_m (machine precision)
    J_K = np.array([1.0, (1.0 - VUB2) / (Vud_m**3)])
    r0 = np.array([VK3 - Vus_m, rK2 - Vus_m / Vud_m])
    F_K = float(J_K @ Cov_K_inv @ J_K)
    dVus_lin_K = float(J_K @ Cov_K_inv @ r0) / F_K
    c2m_lin = float((r0 - J_K * dVus_lin_K) @ Cov_K_inv @ (r0 - J_K * dVus_lin_K))
    sVud_lin = (1.0 / np.sqrt(F_K)) * (Vus_m / Vud_m)
    Vud_m_lin = Vud_m - (Vus_m / Vud_m) * dVus_lin_K
    J_b = -(Vus_m / Vud_m)
    rb0 = Vud_b - Vud_m
    dVus_lin_tot = (float(J_K @ Cov_K_inv @ r0) + J_b * rb0 / (sVud_b**2)) / (F_K + (J_b**2) / (sVud_b**2))
    c2f_lin = float((r0 - J_K * dVus_lin_tot) @ Cov_K_inv @ (r0 - J_K * dVus_lin_tot)) + ((rb0 - J_b * dVus_lin_tot) / sVud_b)**2
    c2_sc_lin = (Vud_b - Vud_m_lin)**2 / (sVud_b**2 + sVud_lin**2)
    lin_err = abs((c2f_lin - c2m_lin) - c2_sc_lin)
    assert lin_err < 1e-11, f"Exact linearized Schur identity failed: {lin_err}"
    # 3. Nonlinear curvature drift between exact nonlinear c2_bK_ex and quadratic Schur formula c2_bK_sc
    nl_drift = abs(c2_bK_ex - c2_bK_sc)
    assert nl_drift < 2e-3, f"Schur identity drift: {c2_bK_ex} vs {c2_bK_sc}"
    SCHUR_STATS["max_add_err"] = max(SCHUR_STATS["max_add_err"], add_err)
    SCHUR_STATS["max_lin_err"] = max(SCHUR_STATS["max_lin_err"], lin_err)
    SCHUR_STATS["max_nl_drift"] = max(SCHUR_STATS["max_nl_drift"], nl_drift)
    return Vus_m, sVus_m, Vud_m, sVud_m, c2m, c2f, c2_bK_ex


_, _, _, _, c2m_lim, c2f_lim, _ = sm_schur(0.97367, 1e6, *KAON_SETS[0][1:], 0.0)
assert abs(c2f_lim - c2m_lim) < 1e-10, "Limiting case sigma_beta->inf failed"

V_eft2d_d, sV_eft2d_d = eft2d_summary["EFT2D+Crosas26+HT20 [disp]"]
V_eft2d_l, sV_eft2d_l = eft2d_summary["EFT2D+Crosas26+HT20 [lat]"]
V_jnt_d,   sV_jnt_d   = joint_headline[("disp", "UCNtau25+PERKEO-III")]
V_jnt_l,   sV_jnt_l   = joint_headline[("lat",  "UCNtau25+PERKEO-III")]
V_jnt_pdg, sV_jnt_pdg = joint_headline[("disp", "PDG26 UCN+lam avg")]
V_nbest_d, sV_nbest_d, *_ = vud_neutron(877.82, 0.29, -1.27641, 0.00056, "disp")
V_npdg_d,  sV_npdg_d, *_  = vud_neutron(878.3,  0.4,  -1.2753,  0.0013,  "disp")

print("\n(a) Exact Schur-complement decomposition chi2_SM = chi2_meson(rho_lat) + chi2_beta-K:")
for kname, VK3, sK3e, sK3l, rK2, sre, srl in KAON_SETS:
    print(f"  [{kname}]")
    for rho in [-0.50, 0.00, 0.25, 0.50, 0.75]:
        Vus_m, sVus_m, Vud_m, sVud_m, c2m, _, c2b_pdg = sm_schur(0.97367,   0.00032,    VK3, sK3e, sK3l, rK2, sre, srl, rho)
        _, _, _, _, _, _, c2b_nov = sm_schur(0.97390,   0.00060,    VK3, sK3e, sK3l, rK2, sre, srl, rho)
        _, _, _, _, _, _, c2b_n56 = sm_schur(0.97420,   0.00048,    VK3, sK3e, sK3l, rK2, sre, srl, rho)
        _, _, _, _, _, _, c2b_eft = sm_schur(V_eft2d_d, sV_eft2d_d, VK3, sK3e, sK3l, rK2, sre, srl, rho)
        _, _, _, _, _, _, c2b_efl = sm_schur(V_eft2d_l, sV_eft2d_l, VK3, sK3e, sK3l, rK2, sre, srl, rho)
        _, _, _, _, _, _, c2b_jnd = sm_schur(V_jnt_d,   sV_jnt_d,   VK3, sK3e, sK3l, rK2, sre, srl, rho)
        _, _, _, _, _, _, c2b_jnl = sm_schur(V_jnt_l,   sV_jnt_l,   VK3, sK3e, sK3l, rK2, sre, srl, rho)
        _, _, _, _, _, _, c2b_npd = sm_schur(V_npdg_d,  sV_npdg_d,  VK3, sK3e, sK3l, rK2, sre, srl, rho)
        print(f"    rho={rho:+.2f}: Vud_m={Vud_m:.5f}({sVud_m*1e5:2.0f}) | chi2_m={c2m:5.2f}({np.sqrt(c2m):.2f}s, p={chi2_dist.sf(c2m,1):.4f}) | "
              f"chi2_bK: PDG={c2b_pdg:4.2f} Nov57={c2b_nov:4.2f} Nov56={c2b_n56:4.2f} EFTd={c2b_eft:4.2f} EFTl={c2b_efl:4.2f} Jntd={c2b_jnd:4.2f} Jntl={c2b_jnl:4.2f} nPDG={c2b_npd:4.2f}")
# Cross-check pure FLAG 2024 Eq. (65) |Vus|f+(0)=0.21654(41) + lat-IB 0.23131(45) sensitivity:
_, _, _, _, c2m_f24_m, _, _ = sm_schur(0.97420, 0.00048, 0.21654/0.9698, 0.00041/0.9698, (0.21654/0.9698)*(0.0017/0.9698), 0.23131, 0.00028, 0.00035, -0.50)
_, _, _, _, c2m_f24_0, _, _ = sm_schur(0.97420, 0.00048, 0.21654/0.9698, 0.00041/0.9698, (0.21654/0.9698)*(0.0017/0.9698), 0.23131, 0.00028, 0.00035,  0.00)
_, _, _, _, c2m_f24_p, _, _ = sm_schur(0.97420, 0.00048, 0.21654/0.9698, 0.00041/0.9698, (0.21654/0.9698)*(0.0017/0.9698), 0.23131, 0.00028, 0.00035, +0.50)
print(f"  [Sensitivity: pure FLAG24 Eq. (65) 0.21654(41) + lat-IB]: chi2_m(rho=0)={c2m_f24_0:.2f} ({np.sqrt(c2m_f24_0):.2f}s; "
      f"rho in [-0.5,+0.5]: {np.sqrt(c2m_f24_m):.2f}-{np.sqrt(c2m_f24_p):.2f}s)")
print(f"  Schur checks across all sets/rho: max |c2m+c2bK-c2SM|={SCHUR_STATS['max_add_err']:.2e}, "
      f"max linearized Gaussian Schur residual={SCHUR_STATS['max_lin_err']:.2e}, max nonlinear curvature drift={SCHUR_STATS['max_nl_drift']:.2e}")

SCENARIOS = [
    ("PDG 2026 Sec. 67 (HT20)",         0.97367,   0.00032),
    ("Novario26 Eq. (57) (conserv.)",   0.97390,   0.00060),
    ("Novario26 Eq. (56) (2D pub.)",    0.97420,   0.00048),
    ("EFT 2D+Crosas26+HT20 [disp]",     V_eft2d_d, sV_eft2d_d),
    ("EFT 2D+Crosas26+HT20 [lat]",      V_eft2d_l, sV_eft2d_l),
    ("Neutron-only best n [disp]",      V_nbest_d, sV_nbest_d),
    ("Joint 2C+best n [disp, 0prior]",  V_jnt_d,   sV_jnt_d),
    ("Joint 2C+best n [lat, 0prior]",   V_jnt_l,   sV_jnt_l),
    ("Joint 2C+PDG26 n [disp, 0prior]", V_jnt_pdg, sV_jnt_pdg),
    ("Neutron PDG26 UCN+lam [disp]",    V_npdg_d,  sV_npdg_d),
]

print("\n(b) Unitarity invariants Delta_CKM^(1,2,3) & exact 2-param (eR_d, eR_s, DeR) extraction (rho_lat=0):")
print("    Benchmark Cirigliano et al. (2208.11707 Eq. 11): eR = -6.9(2.7)e-4, DeR = -39(16)e-4 => eR_s = eR + DeR = -45.9e-4")
for kidx in [0, 3]:  # FLAG24 Nf=2+1+1 lat-IB AND FLAG24 Nf=2+1
    kname, VK3, sK3e, sK3l, rK2, sre, srl = KAON_SETS[kidx]
    sVK3, srK2 = np.hypot(sK3e, sK3l), np.hypot(sre, srl)
    D3_0 = VK3**2 * (1.0 + 1.0 / rK2**2) + VUB2 - 1.0
    print(f"\n  [{kname}]:")
    for rho in [-0.50, 0.00, 0.25, 0.50, 0.75]:
        dV = 2.0 * VK3 * (1.0 + 1.0 / rK2**2)
        dr = -2.0 * VK3**2 / rK2**3
        sD3 = np.sqrt((dV * sK3e)**2 + (dr * sre)**2 + (dV * sK3l)**2 + (dr * srl)**2 + 2.0 * rho * (dV * sK3l) * (dr * srl))
        print(f"    Pure-meson Delta_CKM^(3) (rho={rho:+.2f}): {D3_0*1e3:+.3f}({sD3*1e3:.3f})x10^-3 ({abs(D3_0)/sD3:.2f} sigma)")
    print(f"  {'Scenario':33s} | {'Vud':>11s} | {'D_CKM^(1)[1e-3]':>17s} | {'D_CKM^(2)[1e-3]':>17s} | {'eR_d[1e-4]':>11s} | {'eR_s[1e-4]':>12s} | {'DeR[1e-4]':>12s}")
    for lbl, Vud, sVud in SCENARIOS:
        D1 = Vud**2 + VK3**2 + VUB2 - 1.0
        sD1 = np.hypot(2.0 * Vud * sVud, 2.0 * VK3 * sVK3)
        D2 = Vud**2 * (1.0 + rK2**2) + VUB2 - 1.0
        sD2 = np.hypot(2.0 * Vud * (1.0 + rK2**2) * sVud, 2.0 * Vud**2 * rK2 * srK2)
        M = np.array([[2.0 * Vud**2, 2.0 * VK3**2], [-2.0 * Vud**2, 4.0 * Vud**2 + 2.0 * VK3**2]])
        Minv = np.linalg.inv(M)
        J_D = np.array([[2.0 * Vud, 2.0 * VK3, 0.0],
                        [0.0, 2.0 * VK3 * (1.0 + 1.0 / rK2**2), -2.0 * VK3**2 / rK2**3]])
        Cov_eps = Minv @ J_D @ np.diag([sVud**2, sVK3**2, srK2**2]) @ J_D.T @ Minv.T
        eRd, eRs = Minv @ np.array([D1, D3_0])
        seRd, seRs = np.sqrt(Cov_eps[0, 0]), np.sqrt(Cov_eps[1, 1])
        DeR = eRs - eRd
        sDeR = np.sqrt(Cov_eps[0, 0] + Cov_eps[1, 1] - 2.0 * Cov_eps[0, 1])
        print(f"  {lbl:33s} | {Vud:.5f}({sVud*1e5:2.0f}) | {D1*1e3:+5.2f}({sD1*1e3:.2f}) [{abs(D1)/sD1:.1f}s] | "
              f"{D2*1e3:+5.2f}({sD2*1e3:.2f}) [{abs(D2)/sD2:.1f}s] | {eRd*1e4:+5.1f}({seRd*1e4:3.1f}) | "
              f"{eRs*1e4:+5.1f}({seRs*1e4:4.1f}) | {DeR*1e4:+5.1f}({sDeR*1e4:4.1f})")

print("\n(c) 1-Parameter LEFT/SMEFT Model Selection (BOTH FLAG24 Nf=2+1+1 lat-IB AND FLAG24 Nf=2+1):")
for kidx in [0, 3]:
    kname, VK3, sK3e, sK3l, rK2, sre, srl = KAON_SETS[kidx]
    print(f"\n  === [{kname}] ===")
    for rho in [0.00, 0.50]:
        Cov_K = np.array([[sK3e**2 + sK3l**2, rho * sK3l * srl], [rho * sK3l * srl, sre**2 + srl**2]])
        Cov_K_inv = np.linalg.inv(Cov_K)
        print(f"  [rho_lat = {rho:+.2f}]:")
        for lbl, Vud_b, sVud_b in [
            ("PDG26 HT20",            0.97367,   0.00032),
            ("Novario26 conserv.",    0.97390,   0.00060),
            ("EFT2D+Crosas [disp]",   V_eft2d_d, sV_eft2d_d),
            ("Joint 2C+bestn [disp]", V_jnt_d,   sV_jnt_d),
            ("Joint 2C+bestn [lat]",  V_jnt_l,   sV_jnt_l),
            ("Neutron PDG26 [disp]",  V_npdg_d,  sV_npdg_d),
        ]:
            def fit_1p(model):
                def obj(p):
                    Vus = p[0]; Vud = np.sqrt(1.0 - Vus**2 - VUB2)
                    if model == "SM":
                        pb, pk3, pr = Vud, Vus, Vus / Vud
                    elif model == "Univ_eL/eR":
                        e = p[1]; pb, pk3, pr = Vud * (1 + e), Vus * (1 + e), Vus / Vud
                    elif model == "Strange_eRs":
                        es = p[1]; pb, pk3, pr = Vud, Vus * (1 + es), (Vus / Vud) * (1 - es)
                    elif model == "Pseudo_DeP":
                        dp = p[1]; pb, pk3, pr = Vud, Vus, (Vus / Vud) * (1 - dp)
                    dK = np.array([VK3 - pk3, rK2 - pr])
                    return ((Vud_b - pb) / sVud_b)**2 + float(dK @ Cov_K_inv @ dK)
                if model == "SM":
                    res = minimize_scalar(lambda Vus: obj([Vus]), bounds=(0.15, 0.35), method="bounded", options={"xatol": 1e-14})
                    return float(res.fun), np.array([float(res.x)]), [0.0]
                res = minimize(obj, [0.2245, 0.0], method="L-BFGS-B", bounds=[(0.15, 0.35), (-0.05, 0.05)], options={"ftol": 1e-15, "gtol": 1e-14})
                _, errs, _ = numerical_cov(obj, res.x, np.array([1e-5, 1e-5]))
                return res.fun, res.x, errs

            c2_sm, _, _ = fit_1p("SM")
            _, _, _, _, c2m_chk, c2f_chk, c2bk_chk = sm_schur(Vud_b, sVud_b, VK3, sK3e, sK3l, rK2, sre, srl, rho)
            assert abs(c2_sm - c2f_chk) < 1e-13 and abs(c2_sm - (c2m_chk + c2bk_chk)) < 1e-13, f"SM Schur sum mismatch: {c2_sm} vs {c2m_chk}+{c2bk_chk}"
            print(f"    {lbl:22s} | SM: chi2={c2_sm:5.2f} (p={chi2_dist.sf(c2_sm, 2):.4f})")
            for m in ["Univ_eL/eR", "Strange_eRs", "Pseudo_DeP"]:
                c2_m, xm, em = fit_1p(m)
                dc2 = c2_sm - c2_m
                print(f"      {m:13s}: chi2={c2_m:5.2f}, dchi2={dc2:5.2f}, dAIC={2.0-dc2:+6.2f}, "
                      f"param={xm[1]*1e3:+.3f}({em[1]*1e3:.3f})x10^-3 ({abs(xm[1])/em[1]:.2f}s)")

print("\n(d) End-2026 |Vus| channels vs Unitarity across Vud benchmarks:")
VK3_211, sK3e_211, sK3l_211, rK2_211, sre_211, srl_211 = KAON_SETS[0][1:]
sVK3_211, srK2_211 = np.hypot(sK3e_211, sK3l_211), np.hypot(sre_211, srl_211)
VK3_21, sK3e_21, sK3l_21, rK2_21, sre_21, srl_21 = KAON_SETS[3][1:]
sVK3_21, srK2_21 = np.hypot(sK3e_21, sK3l_21), np.hypot(sre_21, srl_21)
for v_lbl, Vb, sVb in [
    ("Novario26 Eq. (57) conserv. 0.97390(60)", 0.97390,   0.00060),
    ("Joint 2C+best n [disp]      0.97393(40)", V_jnt_d,   sV_jnt_d),
    ("EFT 2D+Crosas26 [disp]      0.97418(48)", V_eft2d_d, sV_eft2d_d),
]:
    Vus_u = np.sqrt(1.0 - Vb**2 - VUB2)
    sVus_u = (Vb / Vus_u) * sVb
    print(f"  [{v_lbl}] -> |Vus|_unit = {Vus_u:.5f}({sVus_u*1e5:.0f})")
    for cname, val, err in [
        ("K_l3 (FLAG24 Nf=2+1+1)",       VK3_211,          sVK3_211),
        ("K_l3 (FLAG24 Nf=2+1)",         VK3_21,           sVK3_21),
        ("K_l2/pi_l2 (FLAG24 2+1+1 IB)", rK2_211 * Vb,     np.hypot(srK2_211 * Vb, rK2_211 * sVb)),
        ("K_l2/pi_l2 (FLAG24 2+1)",      rK2_21  * Vb,     np.hypot(srK2_21  * Vb, rK2_21  * sVb)),
        ("HFLAV/PDG26 hadronic tau",     0.2208,           0.0014),
        ("BESIII Nature26 Lambda+LQCD",  0.2339,           0.0041),
    ]:
        pu = (val - Vus_u) / np.hypot(err, sVus_u)
        pk = (val - VK3_211) / np.hypot(err, sVK3_211)
        print(f"    {cname:30s}: {val:.5f}({err*1e5:3.0f}) | vs unitarity: {pu:+.2f}s | vs K_l3(2+1+1): {pk:+.2f}s")

elapsed = time.time() - t_start
print(f"\nALL ASSERTIONS PASSED. Runtime: {elapsed:.2f} s.")
