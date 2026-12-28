#!/usr/bin/env python3
"""
Verification script for PC-000187:
First-row CKM unitarity and the Cabibbo-angle anomaly (End-2026 synthesis).

Uses only Python standard library, numpy, and scipy. Makes zero network calls.
Reproduces every benchmark and new quantitative result in SOLUTION.md and
verifies all analytical identities, limiting cases, and numerical convergence.
"""

import time
import numpy as np
from scipy.optimize import minimize
from scipy.stats import chi2 as chi2_dist

t_start = time.time()

# =============================================================================
# 0. FUNDAMENTAL CONSTANTS & PUBLISHED INPUT TABLES (VERIFIED FROM SOURCES)
# =============================================================================
ALPHA = 1.0 / 137.035999084          # CODATA / PDG 2026 fine-structure constant
M_E = 0.51099895000                  # MeV
HBAR_C = 197.3269804                 # MeV fm
G_F = 1.1663788e-5                   # GeV^-2 (PDG 2024/2026)
K_CONST = 8120.27618e-10             # GeV^-4 s = 2 pi^3 ln(2) / m_e^5 (2611.18843 Eq. G2)
K_OVER_2GF2 = K_CONST / (2.0 * G_F**2)
M_N = 939.56542                      # MeV
M_P = 938.27209                      # MeV
DELTA_NP = M_N - M_P                 # 1.29333 MeV (exact PDG value used below: 1.29333236)
DELTA_NP_EXACT = 1.29333236          # MeV (2501.17916)
M_MU = 105.6583755                   # MeV
M_PI = 139.57039                     # MeV
KAPPA_P = 1.79284734463
KAPPA_N = -1.91304273
MF0 = np.sqrt(2.0)

# PDG 2026 Sec. 12 |V_ub|
VUB, SVUB = 3.89e-3, 0.16e-3
VUB2 = VUB**2

# NLL QED running of g_V(mu) from m_n down to nuclear scale mu_pi (2611.18843 Eq. 17-19)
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

# 12 superallowed transitions from Novario et al. (arXiv:2611.18843 Tables 2-7, 12)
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

# Table tab:phase3 & Table tab:charge_radii of 2611.18843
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

# Neutron master formula constants (2501.17916 Eq. 17 + 2611.34804 Eq. 11)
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
# 1. BENCHMARK REPRODUCTION OF NOVARIO ET AL. (2611.18843)
# =============================================================================
def build_items(inter="EM", trunc="T1", exclude_10C=True, z0a2=None,
                dC_src="HT20", gV_src="disp", gV_delta=0.0, mu_shift=0.0, remove_U=False):
    gV0, sgV = (GV_DISP, SGV_DISP) if gV_src == "disp" else (GV_LAT, SGV_LAT)
    gV_eval = gV0 + gV_delta * sgV
    gV_ratio = gV_eval / GV_DISP
    items = []
    for row in TRANSITIONS:
        (name, A, Z, Tz, Q_EC, t, st, dC_pct, sdC_pct, Pbar, sPgV, sPmu, fE, Rch_d,
         MTp, sMTp, MTn, sMTn, MLS, sMLS, MFE, sMFE, MFp, sMFp, MF3b, sMF3b,
         Pbar_t_tab, sPbar_t_tab, Pt_HT, sPt_HT) = row
        if exclude_10C and name == "10C":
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
                     dC_src="HT20", gV_src="disp", gV_delta=0.0, mu_shift=0.0, remove_U=False):
    exclude_10C = variant[1] in ("C", "D")
    n_lecs = int(variant[0])
    prior_1 = (variant[1] == "D")
    items = build_items(inter, trunc, exclude_10C, z0a2, dC_src, gV_src, gV_delta, mu_shift, remove_U)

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
    # Check Hessian step-size convergence (eps vs eps/2)
    _, errs_half, _ = numerical_cov(chi2_fn, res.x, eps * 0.5)
    assert np.allclose(errs, errs_half, rtol=1e-4), f"Hessian step-size convergence failed: {errs} vs {errs_half}"
    return res.x, errs, cov, corr, res.fun, len(items) - len(x0), items


print("=" * 80)
print("1. BENCHMARK REPRODUCTION OF NOVARIO ET AL. (arXiv:2611.18843)")
print("=" * 80)
# Table 12 (Pbar*t) exact check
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
assert max_pbt_diff < 0.35, f"Table 12 mismatch: {max_pbt_diff}"
print(f"Table 12 (Pbar*t) max |calc - tab| across 12 nuclei: {max_pbt_diff:.2f} s (< 0.01% rounding)")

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
    # Average EM and SAT following Novario et al. (2611.18843 Eq. 68)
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

print("\n(b) Full EFT (2D) EM/SAT-averaged error budgets (following 2611.18843 Eq. 68):")
eft2d_summary = {}
for lbl, z0, dc, gv in [
    ("Novario26 baseline (check)", None,     "HT20",  "disp"),
    ("EFT2D+Crosas26+HT20 [disp]", "crosas", "HT20",  "disp"),
    ("EFT2D+Crosas26+XSN25[disp]", "crosas", "XSN25", "disp"),
    ("EFT2D+Crosas26+HT20 [lat]",  "crosas", "HT20",  "lat"),
    ("EFT2D+Crosas26+XSN25[lat]",  "crosas", "XSN25", "lat"),
]:
    val, stot, (ss, sg, sm, scc, su, schi), _ = full_eft_2D_average(z0, dc, gv)
    eft2d_summary[lbl] = (val, stot)
    print(f"  {lbl:27s}: Vud={val:.5f}({ss*1e5:2.0f})st({sg*1e5:2.0f})gV({sm*1e5:1.0f})mu"
          f"({scc*1e5:1.0f})CC({su*1e5:1.0f})U({schi*1e5:2.0f})chi => TOT={stot*1e5:2.0f}x10^-5")
# Verify Novario26 Eq. (68) baseline: 0.97420(44)st(12)gV(1)mu(5)CC(9)U(11)chi = 0.9742(5)
assert abs(eft2d_summary["Novario26 baseline (check)"][0] - 0.97420) < 2e-5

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
    # Check exact agreement between linearized SVD covariance and full nonlinear Hessian covariance!
    assert abs(np.sqrt(C_lin[0, 0]) * 1e-3 * x[0] - e[0]) / e[0] < 0.015
    print(f"  {inter:3s}: s = [{svals[0]:.4f}, {svals[1]:.4f}, {svals[2]:.4f}], kappa = {svals[0]/svals[2]:.2f}")
    print(f"       VIF = [lnVud:{VIF[0]:.2f}, gp:{VIF[1]:.2f}, gn:{VIF[2]:.2f}]")
    print(f"       soft mode v3 = [{Vt[2,0]:+.4f} (1e3 dlnVud), {Vt[2,1]:+.4f} (gp), {Vt[2,2]:+.4f} (gn)]")
    print(f"       exact profile dVud/dgp = {slope*1e4:+.3f}e-4, sigma(Vud|gp) = {sig_cond*1e4:.3f}e-4, Vud(gp=0) = {Vud_gp0:.5f}({sig_cond*1e5:.0f})")

print("\n(d) CVC-constrained unitarity restoration bounds (11 transitions, EFT 0C+Crosas26):")
Vud_unit_Kl3 = np.sqrt(1.0 - (0.21656 / 0.9698)**2 - VUB2)
Vud_unit_Kavg = np.sqrt(1.0 - 0.22431**2 - VUB2)
for inter in ["EM", "SAT"]:
    _, _, _, _, c2_0C, dof_0C, items = fit_superallowed(inter, "T1", "0C", "crosas", "HT20", "disp")
    Zs = np.array([it[2] for it in items], dtype=float)
    Tzs = np.array([it[3] for it in items], dtype=float)
    dps = np.array([it[11] for it in items], dtype=float)
    dns = np.array([it[12] for it in items], dtype=float)
    mechs = [
        ("Universal c0",        np.ones_like(Zs)),
        ("Linear c1*(Z/20)",    Zs / 20.0),
        ("Quadratic c2*(Z/20)^2", (Zs / 20.0)**2),
        ("LEC gp * dp_i",       dps),
        ("LEC gn * dn_i",       dns),
        ("Isospin cT*(1+2Tz)",  1.0 + 2.0 * Tzs),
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
# 3. QUANTITATIVE AUDIT OF WU ET AL. (2612.03502) VS NOVARIO ET AL. (2611.18843)
# =============================================================================
print("\n" + "=" * 80)
print("3. QUANTITATIVE AUDIT: WU ET AL. (2612.03502) VS NOVARIO ET AL. (2611.18843)")
print("=" * 80)
# Verify exact Lambda-invariance of true EFT vs violation in Wu et al.
# True EFT: 2*Z*C_delta + 2*Z*(Z-1)*C_delta^3b + (2*alpha^2/sqrt(2))*(M_F^+ + M_F^{+,3b})
# Check numerical derivative wrt ln(Lambda) for 54Co (Z=26):
Z_test = 26
R_test = np.sqrt(5.0 / 3.0) * 3.688
mu_pi_test = (HBAR_C / R_test) * np.exp(0.5 - np.euler_gamma)
gV_test = run_gV(mu_pi_test, GV_DISP)
r12_test = 4.50   # fm (e^<log r_12> from Table 3)
rijk_test = 1.5 * 4.82  # fm (from Table 5)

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
    # Wu et al. (2612.03502) Eq. (S18) & Eq. (4) (omitting M_F^{+,3b} and dividing M_F^+ by g_V):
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
print(f"Exact Lambda-invariance verification (54Co, Z=26):")
print(f"  True EFT d(ln Gamma)/d(ln Lambda) = {d_true:.2e} (exact zero)")
print(f"  Wu et al. d(ln Gamma)/d(ln Lambda) = {d_wu*1e3:+.4f}e-3 (analytic: {d_wu_exact*1e3:+.4f}e-3)")

print("\nTransition-by-transition exact omissions (EFT_Novario - Wu26) [units of 10^-3]:")
print(f"{'Nucl':5s} {'Z':>2s} {'dlnG/dlnL':>9s} {'3b+match':>9s} {'O(a2Z)':>8s} {'1/gV_E':>8s} {'RW-Rc':>8s} {'Recoil':>8s} {'Sum(5)':>8s}")
for row in TRANSITIONS:
    (name, A, Z, Tz, Q_EC, t, st, dC_pct, sdC_pct, Pbar, sPgV, sPmu, fE, Rch_d,
     MTp, sMTp, MTn, sMTn, MLS, sMLS, MFE, sMFE, MFp, sMFp, MF3b, sMF3b,
     Pbar_t_tab, sPbar_t_tab, Pt_HT, sPt_HT) = row
    R_A = 1.2 * A**(1.0 / 3.0)
    R_ch_uni = np.sqrt(5.0 / 3.0) * Rch_d
    mu_pi = (HBAR_C / R_ch_uni) * np.exp(0.5 - np.euler_gamma)
    gV_mupi = run_gV(mu_pi, GV_DISP)
    E0 = Q_EC * 1e-3 - M_E
    dlnL = ALPHA**2 * Z * (Z - 1) + 2.0 * ALPHA**2 * Z * (1.0 - 1.0 / gV_mupi)
    d_3b_m = (0.125 * ALPHA**2 * Z + 0.25 * ALPHA**2 * Z * (Z - 1)
              + (2.0 / MF0) * ALPHA**2 * MF3b
              + (1.0 - 1.0 / gV_mupi) * (2.0 / MF0) * ALPHA**2 * MFp)
    d_a2Z = CROSAS_A2Z_REL[name]
    dNS_E = -ALPHA * (2.0 / MF0) * (R_A * E0 / HBAR_C) * fE * MFE
    d_gVE = (1.0 - 1.0 / 1.01494) * dNS_E
    P0, dC0, _, _, _, _, dRec, RW_anch = PHASE3_INFO[name]
    d_RW = (dC0 / P0) * (1.0 - (Rch_d / RW_anch)**2)
    d_rec = dRec / P0
    s5 = d_3b_m + d_a2Z + d_gVE + d_RW + d_rec
    print(f"{name:5s} {Z:2d} {dlnL*1e3:+9.3f} {d_3b_m*1e3:+9.3f} {d_a2Z*1e3:+8.3f} {d_gVE*1e3:+8.3f} {d_RW*1e3:+8.3f} {d_rec*1e3:+8.3f} {s5*1e3:+8.3f}")

print("Geometric extrapolation to Wu et al.'s heaviest nuclei (using <r_ijk> = 1.50*sqrt(5/3)*Rch_d):")
for name, A, Z, Rch_d, dNSE_wu in [
    ("54Co (benchmark)", 54, 26, 3.688, 31.28e-3),
    ("62Ga",             62, 30, 3.880, 42.0e-3),
    ("74Rb",             74, 36, 4.194, 59.1e-3),  # 59.1e-3 from 2612.03502 main.tex l. 238!
]:
    R_A = 1.2 * A**(1.0 / 3.0)
    r_ijk = 1.50 * np.sqrt(5.0 / 3.0) * Rch_d
    dlnL = ALPHA**2 * Z * (Z - 1)
    d3b_only = -ALPHA**2 * Z * (Z - 1) * np.log(r_ijk / R_A)
    d3b_m = 0.125 * ALPHA**2 * Z + ALPHA**2 * Z * (Z - 1) * (0.25 - np.log(r_ijk / R_A))
    d_gVE = (1.0 - 1.0 / 1.01494) * dNSE_wu
    print(f"  {name:16s}: dlnG/dlnL = +{dlnL*1e3:.2f}e-3 (2x Lambda shift = +{dlnL*np.log(2)*1e2:.2f}%), "
          f"missing M_F^3b = {d3b_only*1e3:+.2f}e-3, net(3b+match) = {d3b_m*1e3:+.2f}e-3, 1/gV_E = {d_gVE*1e3:+.2f}e-3")

# =============================================================================
# 4. END-2026 FREE NEUTRON |Vud| & ZERO-PRIOR JOINT SUPERALLOWED (2C) + NEUTRON
# =============================================================================
print("\n" + "=" * 80)
print("4. END-2026 FREE NEUTRON |Vud| & FIRST JOINT SUPERALLOWED-EFT (2C) + NEUTRON FIT")
print("=" * 80)

# Cross-check neutron master formula against 2501.17916 and 2612.02397
K_N_ME5 = K_CONST / (np.log(2.0) * G_F**2)
f0_static_me5 = 0.0157528 * (DELTA_NP_EXACT / M_E)**5
assert abs(K_N_ME5 / f0_static_me5 - C_NEUT) < 0.02
DR_DELTA_DISP = R_DELTA_MP * (1.0 + DRV_DISP - 11.0 * ALPHA / (8.0 * np.pi)) - 1.0
DR_DELTA_LAT  = R_DELTA_MP * (1.0 + DRV_LAT  - 11.0 * ALPHA / (8.0 * np.pi)) - 1.0
# Also check exact reproduction of 2501.17916 Eq. (20) example: Delta_R^V = 0.02426 -> Delta_R(Delta) = 45.03e-3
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
print("\n(a) End-2026 Free Neutron |Vud^n| (CHPV26 O(a^2) QED + MGJ26 NLL_s g_V):")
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
    # Assert gV-invariance theorem for contact LECs (< 1e-3 shift per 1-sigma gV variation!)
    assert egV[1] < 1e-3 and egV[2] < 1e-3, f"gV invariance check failed: {egV}"
    return x0, etot, (est, egV, emu, eCC, eU), f0

print("\n(b) Joint Correlated Fit: Unconstrained Superallowed EFT (2C, ZERO LEC prior) + Free Neutron:")
joint_headline = {}
for gV_src in ["disp", "lat"]:
    for nlbl, tau, stau, lam, slam in [
        ("UCNtau25+PERKEO-III", 877.82, 0.29, -1.27641, 0.00056),
        ("PDG26 UCN+lam avg",   878.3,  0.4,  -1.2753,  0.0013),
    ]:
        print(f"  [{gV_src} g_V | {nlbl}]:")
        em_res = full_joint_budget("EM", "HT20", gV_src, tau, stau, lam, slam)
        sat_res = full_joint_budget("SAT", "HT20", gV_src, tau, stau, lam, slam)
        em_xsn = full_joint_budget("EM", "XSN25", gV_src, tau, stau, lam, slam)
        for tag, (x0, et, (est, egV, emu, eCC, eU), f0) in [
            ("EM  HT20 ", em_res), ("SAT HT20 ", sat_res), ("EM  XSN25", em_xsn)
        ]:
            print(f"    {tag}: Vud={x0[0]:.5f}({est[0]*1e5:2.0f})st({egV[0]*1e5:2.0f})gV({emu[0]*1e5:1.0f})mu"
                  f"({eCC[0]*1e5:2.0f})CC({eU[0]*1e5:2.0f})U => TOT={et[0]*1e5:2.0f}e-5 [c2/9={f0/9:.2f}]")
            print(f"               gp={x0[1]:+.2f}({est[1]:.2f})st({egV[1]:.4f})gV({eCC[1]:.2f})CC({eU[1]:.2f})U => TOT={et[1]:.2f} | "
                  f"gn={x0[2]:+.2f}({et[2]:.2f})")
        # EM/SAT average for headline table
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

KAON_SETS = [
    ("FLAG 2024 lat-IB (Nf=2+1+1)",  0.21656/0.9698, 0.00035/0.9698, (0.21656/0.9698)*(0.0017/0.9698), 0.23131, 0.00028, 0.00035),
    ("FLAG 2024 ChPT-IB (Nf=2+1+1)", 0.21654/0.9698, 0.00041/0.9698, (0.21654/0.9698)*(0.0017/0.9698), 0.23126, 0.00034, 0.00037),
    ("PDG 2026 Sec. 67 (Nf=2+1+1)",  0.21656/0.9698, 0.00035/0.9698, (0.21656/0.9698)*(0.0017/0.9698), 0.23108, 0.00029, 0.00042),
    ("FLAG 2024 (Nf=2+1)",           0.21654/0.9677, 0.00041/0.9677, (0.21654/0.9677)*(0.0027/0.9677), 0.27599/1.1916, 0.00041/1.1916, (0.27599/1.1916)*(0.0034/1.1916)),
]

def sm_schur(Vud_b, sVud_b, VK3, sK3e, sK3l, rK2, sre, srl, rho):
    Cov_K = np.array([[sK3e**2 + sK3l**2, rho * sK3l * srl],
                      [rho * sK3l * srl,  sre**2 + srl**2]])
    Cov_K_inv = np.linalg.inv(Cov_K)
    obs_K = np.array([VK3, rK2])
    def c2m_fn(p):
        Vus = p[0]; Vud = np.sqrt(1.0 - Vus**2 - VUB2)
        d = obs_K - np.array([Vus, Vus / Vud])
        return float(d @ Cov_K_inv @ d)
    res_m = minimize(c2m_fn, [0.2245], method="L-BFGS-B", bounds=[(0.15, 0.35)], options={"ftol": 1e-15, "gtol": 1e-14})
    Vus_m = res_m.x[0]; Vud_m = np.sqrt(1.0 - Vus_m**2 - VUB2); c2m = res_m.fun
    eps = 1e-6
    d2 = (c2m_fn([Vus_m + eps]) - 2.0 * c2m + c2m_fn([Vus_m - eps])) / eps**2
    sVus_m = np.sqrt(2.0 / d2); sVud_m = sVus_m * (Vus_m / Vud_m)
    def c2f_fn(p):
        Vus = p[0]; Vud = np.sqrt(1.0 - Vus**2 - VUB2)
        return c2m_fn([Vus]) + ((Vud_b - Vud) / sVud_b)**2
    res_f = minimize(c2f_fn, [Vus_m], method="L-BFGS-B", bounds=[(0.15, 0.35)], options={"ftol": 1e-15, "gtol": 1e-14})
    c2f = res_f.fun
    c2_bK_ex = c2f - c2m
    c2_bK_sc = (Vud_b - Vud_m)**2 / (sVud_b**2 + sVud_m**2)
    assert abs(c2_bK_ex - c2_bK_sc) < 2e-3, f"Schur identity drift: {c2_bK_ex} vs {c2_bK_sc}"
    return Vus_m, sVus_m, Vud_m, sVud_m, c2m, c2f, c2_bK_ex

# Verify limiting case: sigma(Vud_beta) -> infinity => chi2_SM -> chi2_meson exactly
_, _, _, _, c2m_lim, c2f_lim, _ = sm_schur(0.97367, 1e6, *KAON_SETS[0][1:], 0.0)
assert abs(c2f_lim - c2m_lim) < 1e-10, "Limiting case sigma_beta->inf failed"

V_eft2d_d, sV_eft2d_d = eft2d_summary["EFT2D+Crosas26+HT20 [disp]"]
V_eft2d_l, sV_eft2d_l = eft2d_summary["EFT2D+Crosas26+HT20 [lat]"]
V_jnt_d,   sV_jnt_d   = joint_headline[("disp", "UCNtau25+PERKEO-III")]
V_jnt_l,   sV_jnt_l   = joint_headline[("lat",  "UCNtau25+PERKEO-III")]
V_jnt_pdg, sV_jnt_pdg = joint_headline[("disp", "PDG26 UCN+lam avg")]
V_npdg_d,  sV_npdg_d, *_ = vud_neutron(878.3, 0.4, -1.2753, 0.0013, "disp")

print("\n(a) Exact Schur-complement decomposition chi2_SM = chi2_meson(rho_lat) + chi2_beta-K:")
for kname, VK3, sK3e, sK3l, rK2, sre, srl in KAON_SETS:
    print(f"  [{kname}]")
    for rho in [-0.50, 0.00, 0.25, 0.50, 0.75]:
        Vus_m, sVus_m, Vud_m, sVud_m, c2m, _, c2b_pdg = sm_schur(0.97367, 0.00032, VK3, sK3e, sK3l, rK2, sre, srl, rho)
        _, _, _, _, _, _, c2b_eft = sm_schur(V_eft2d_d, sV_eft2d_d, VK3, sK3e, sK3l, rK2, sre, srl, rho)
        _, _, _, _, _, _, c2b_jnt = sm_schur(V_jnt_l,   sV_jnt_l,   VK3, sK3e, sK3l, rK2, sre, srl, rho)
        _, _, _, _, _, _, c2b_npd = sm_schur(V_npdg_d,  sV_npdg_d,  VK3, sK3e, sK3l, rK2, sre, srl, rho)
        print(f"    rho={rho:+.2f}: Vud_m={Vud_m:.5f}({sVud_m*1e5:2.0f}) | chi2_meson={c2m:5.2f}({np.sqrt(c2m):.2f}s, p={chi2_dist.sf(c2m,1):.4f}) | "
              f"chi2_bK: PDG={c2b_pdg:4.2f} EFT2D={c2b_eft:4.2f} Joint={c2b_jnt:4.2f} NeutPDG={c2b_npd:4.2f}")

print("\n(b) Unitarity invariants Delta_CKM^(1,2,3) & exact 2-param (eR_d, eR_s) extraction (FLAG24 lat-IB, rho_lat=0):")
VK3, sK3e, sK3l, rK2, sre, srl = KAON_SETS[0][1:]
sVK3 = np.hypot(sK3e, sK3l)
srK2 = np.hypot(sre, srl)
D3_0 = VK3**2 * (1.0 + 1.0 / rK2**2) + VUB2 - 1.0
for rho in [-0.50, 0.00, 0.25, 0.50, 0.75]:
    dV = 2.0 * VK3 * (1.0 + 1.0 / rK2**2)
    dr = -2.0 * VK3**2 / rK2**3
    sD3 = np.sqrt((dV * sK3e)**2 + (dr * sre)**2 + (dV * sK3l)**2 + (dr * srl)**2 + 2.0 * rho * (dV * sK3l) * (dr * srl))
    print(f"  Pure-meson Delta_CKM^(3) (rho={rho:+.2f}): {D3_0*1e3:+.3f}({sD3*1e3:.3f})x10^-3 ({abs(D3_0)/sD3:.2f} sigma)")

SCENARIOS = [
    ("PDG 2026 Sec. 67 (HT20)",         0.97367,   0.00032),
    ("Novario26 EFT final (conserv.)",  0.97390,   0.00060),
    ("EFT 2D+Crosas26+HT20 [disp]",     V_eft2d_d, sV_eft2d_d),
    ("EFT 2D+Crosas26+HT20 [lat]",      V_eft2d_l, sV_eft2d_l),
    ("Joint 2C+best n [disp, 0prior]",  V_jnt_d,   sV_jnt_d),
    ("Joint 2C+best n [lat, 0prior]",   V_jnt_l,   sV_jnt_l),
    ("Joint 2C+PDG26 n [disp, 0prior]", V_jnt_pdg, sV_jnt_pdg),
    ("Neutron PDG26 UCN+lam [disp]",    V_npdg_d,  sV_npdg_d),
]
print(f"\n{'Scenario':33s} | {'Vud':>11s} | {'D_CKM^(1)[1e-3]':>17s} | {'D_CKM^(2)[1e-3]':>17s} | {'eR_d[1e-4]':>11s} | {'eR_s[1e-4]':>12s} | {'DeR[1e-4]':>12s}")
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
    print(f"{lbl:33s} | {Vud:.5f}({sVud*1e5:2.0f}) | {D1*1e3:+5.2f}({sD1*1e3:.2f}) [{abs(D1)/sD1:.1f}s] | "
          f"{D2*1e3:+5.2f}({sD2*1e3:.2f}) [{abs(D2)/sD2:.1f}s] | {eRd*1e4:+5.1f}({seRd*1e4:3.1f}) | "
          f"{eRs*1e4:+5.1f}({seRs*1e4:4.1f}) | {DeR*1e4:+5.1f}({sDeR*1e4:4.1f})")

print("\n(c) 1-Parameter LEFT/SMEFT Model Selection (FLAG24 lat-IB, rho_lat = 0.00 and +0.50):")
for rho in [0.00, 0.50]:
    Cov_K = np.array([[sK3e**2 + sK3l**2, rho * sK3l * srl], [rho * sK3l * srl, sre**2 + srl**2]])
    Cov_K_inv = np.linalg.inv(Cov_K)
    print(f"  [rho_lat = {rho:+.2f}]:")
    for lbl, Vud_b, sVud_b in [
        ("PDG26 HT20",           0.97367,   0.00032),
        ("EFT2D+Crosas [disp]",  V_eft2d_d, sV_eft2d_d),
        ("Joint 2C+bestn [lat]", V_jnt_l,   sV_jnt_l),
        ("Neutron PDG26 [disp]", V_npdg_d,  sV_npdg_d),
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
                res = minimize(obj, [0.2245], method="L-BFGS-B", bounds=[(0.15, 0.35)], options={"ftol": 1e-15, "gtol": 1e-14})
                return res.fun, res.x, [0.0]
            res = minimize(obj, [0.2245, 0.0], method="L-BFGS-B", bounds=[(0.15, 0.35), (-0.05, 0.05)], options={"ftol": 1e-15, "gtol": 1e-14})
            _, errs, _ = numerical_cov(obj, res.x, np.array([1e-5, 1e-5]))
            return res.fun, res.x, errs
        c2_sm, _, _ = fit_1p("SM")
        print(f"    {lbl:21s} | SM: chi2={c2_sm:5.2f} (p={chi2_dist.sf(c2_sm, 2):.4f})")
        for m in ["Univ_eL/eR", "Strange_eRs", "Pseudo_DeP"]:
            c2_m, xm, em = fit_1p(m)
            dc2 = c2_sm - c2_m
            print(f"      {m:13s}: chi2={c2_m:5.2f}, dchi2={dc2:5.2f}, dAIC={2.0-dc2:+6.2f}, "
                  f"param={xm[1]*1e3:+.3f}({em[1]*1e3:.3f})x10^-3 ({abs(xm[1])/em[1]:.2f}s)")

print("\n(d) All End-2026 |Vus| channels vs Unitarity (from Joint 2C+best n [lat]: Vud = "
      f"{V_jnt_l:.5f}({sV_jnt_l*1e5:.0f})):")
Vus_u = np.sqrt(1.0 - V_jnt_l**2 - VUB2)
sVus_u = (V_jnt_l / Vus_u) * sV_jnt_l
print(f"  Unitarity target |Vus|_unit = {Vus_u:.5f}({sVus_u*1e5:.0f}); Pion beta |Vud^pi| = 0.97346(283) [2602.11253]")
for cname, val, err in [
    ("K_l3 (FLAG24 Nf=2+1+1)",       VK3,            sVK3),
    ("K_l2/pi_l2 (FLAG24 lat-IB)",   rK2 * V_jnt_l,  np.hypot(srK2 * V_jnt_l, rK2 * sV_jnt_l)),
    ("K_l2/pi_l2 (Conigli26 Nf=2+1)",0.2330*V_jnt_l, np.hypot(0.0021 * V_jnt_l, 0.2330 * sV_jnt_l)),
    ("Excl. K+tau (Kirk-vanDyk 26)", 0.2249,         np.hypot(0.0004, 0.0003)),
    ("Lattice incl. tau (ETMC 24)",  0.2189,         np.hypot(0.0007, 0.0018)),
    ("HFLAV/PDG26 incl. tau",        0.2208,         0.0014),
    ("BESIII Nature26 Lambda+LQCD",  0.2339,         0.0041),
]:
    pu = (val - Vus_u) / np.hypot(err, sVus_u)
    pk = (val - VK3) / np.hypot(err, sVK3)
    print(f"  {cname:30s}: {val:.5f}({err*1e5:3.0f}) | vs unitarity: {pu:+.2f}s | vs K_l3: {pk:+.2f}s")

elapsed = time.time() - t_start
print(f"\nALL ASSERTIONS PASSED. Runtime: {elapsed:.2f} s.")
