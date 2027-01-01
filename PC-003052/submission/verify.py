#!/usr/bin/env python3
"""
Standalone verification script for PC-003052 (PC-3052, revision of issue #12786):
Gauge- and Baseline-Invariant Curvature Calculus, Index-Mismatch Consistency Relations,
RFOT Curvature Scope & Consistent-State-Point Deep-MD Confrontation, and 2D Static
Cavity-Overlap / PTS Self-Consistency Audit across 15 Glass-Forming Systems.

Analyzed systems (15 total):
  - 1 local-excitation / elastic benchmark: poly-IPL10 (arXiv:2302.05150, 2603.05209 Fig. 18)
  - 4 swap-equilibrated models: HS3D, SSV3D, SSP3D, SSV2D (arXiv:1905.08179 Table 1;
    SSV3D deep-MD from arXiv:2103.01569 Fig. 1(b); SSV2D static overlap/PTS from
    arXiv:2201.10183 Figs. 3-4 & arXiv:1805.09035)
  - 10 molecular glass formers: 2MTHF, ETB, Ethanol, Glycerol, OTP, 1-Propanol, PC,
    Salol, Toluene, 3-Bromopentane (arXiv:1905.08179 Figs. 3a-3b, 2610.36071 Fig. 1a)

Dependencies: Python 3 stdlib + numpy + scipy only. No network or external files.
Expected runtime: < 2 s. Exit code 0 confirms all analytical & numerical assertions.
"""

import time
import numpy as np
from scipy.interpolate import interp1d
from scipy.optimize import brentq, curve_fit

LN10 = np.log(10.0)

# ==============================================================================
# EMBEDDED PUBLISHED DATASETS (WITH EXACT SOURCE PROVENANCE — 15 SYSTEMS TOTAL)
# ==============================================================================

# 1. poly-IPL10 benchmark (1 system):
#    Pica Ciamarra, Ji, Wyart, PNAS 121, e2400611121 (2024) [arXiv:2302.05150];
#    Pica Ciamarra, Dyre, Lerner, Wyart, arXiv:2603.05209 (2026), Sec. VIII.A, Fig. 18(a,b).
#    Calibration constants in Fig. 18 caption (matched at T_c = 0.5):
#      a_G = 0.77, a_kappa = 0.42, Delta_E = 8.9;
#      affine-corrected fits in Fig. 18(b): b_G = 1.05, c_G = +6.34; b_kappa = 0.275, c_kappa = -6.18.
POLY_IPL10 = {
    "T":      np.array([0.40, 0.43, 0.45, 0.47, 0.50, 0.54, 0.60, 0.65, 0.68, 0.70]),
    "Ea":     np.array([11.043, 10.337, 9.857, 9.519, 8.891, 8.072, 7.232, 6.851, 6.717, 6.682]),
    "aG_G":   np.array([10.013,  9.688, 9.476, 9.251, 8.912, 8.474, 7.910, 7.585, 7.444, 7.373]),
    "ak_k":   np.array([13.097, 11.784,10.923,10.090, 8.905, 7.479, 5.913, 5.164, 4.882, 4.755]),
    "Eg_dE":  np.array([11.184, 10.493,10.126, 9.632, 8.898, 8.291, 7.359, 6.950, 6.710, 6.766]),
    "a_G": 0.77, "a_kappa": 0.42, "Delta_E": 8.9,
    "b_G_pub": 1.05, "c_G_pub": 6.34,
    "b_k_pub": 0.275, "c_k_pub": -6.18,
}

# 2. Four swap-equilibrated polydisperse models (4 systems; Table 1 & Sec. II of
#    Ozawa, Scalliet, Ninarello, Berthier, J. Chem. Phys. 151, 084504 (2019) [arXiv:1905.08179]):
#    State points: SSV3D at rho = 1.02 (T_mct = 0.104), SSV2D at rho = 1.01 (T_mct = 0.123),
#    SSP3D at P = 30.0 (T_mct = 0.556), HS3D hard spheres (T_mct = 0.0426 in 1/p units).
#    3D models: T * s_c(T) = A*(T - T_K) + B*(T - T_K)^2 (normalized to s_c(T_mct) = 1);
#    2D model:  1 / s_c(T) = A/T + B;
#    Parabolic fit used in oza19 (Eq. 8): ln(tau / tau_o) = C * (T_o/T - 1)^2.
OZA19_SWAP_MODELS = [
    # (name, d, A, B, TK, log10_tau_o, To, C, m_pub, alpha_pub, Tmct)
    ("HS3D",  3, 3.208, -37.33, 0.0251, 3.88, 0.063, 22.72, 45.5, 0.24, 0.0426),
    ("SSV3D", 3, 1.495,  -1.92, 0.0386, 3.02, 0.266,  3.15, 32.0, 0.72, 0.1040),
    ("SSP3D", 3, 2.082,  -1.74, 0.2902, 0.41, 0.961, 16.77, 42.4, 0.49, 0.5560),
    ("SSV2D", 2, 0.453,   1.89, 0.0000, 2.40, 1.006,  0.25, 31.2, 1.89, 0.1230),
]

# 3. Direct deep-MD + TTS relaxation times for SSV3D at rho = 1.00:
#    Guiselin, Scalliet, Berthier, Nat. Phys. 18, 468 (2022) [arXiv:2103.01569, Fig. 1(b) & Methods];
#    also Scalliet, Guiselin, Berthier, Phys. Rev. X 12, 041028 (2022) [arXiv:2207.00491].
#    State point: rho = 1.00, T_o = 0.20, T_mct = 0.095, T_g = 0.056, published Arrhenius-fit E_A = 2.67.
#    Exact vector-extracted points from arXiv:2103.01569 fig1.pdf panel (b) for T <= 0.100:
#      15 direct-MD squares (T in [0.0770, 0.1000], of which 12 have T <= 0.095)
#      + 4 TTS circles (T = 0.0750, 0.0730, 0.0715, 0.0700).
GUI22_SSV3D = {
    "rho_gui22": 1.00,
    "rho_oza19": 1.02,
    "T_o": 0.20,
    "T_mct": 0.095,
    "T_g": 0.056,
    "E_A_pub": 2.67,
    "invT": np.array([
        10.0008, 10.1968, 10.3104,  # direct MD, T in (0.095, 0.100] (window sensitivity)
        10.5230, 10.8654, 11.1104, 11.3632, 11.5594, 11.7631,
        11.9755, 12.1958, 12.4977, 12.6122, 12.7427, 12.9874,  # direct MD, T in [0.077, 0.095] (12 pts)
        13.3302, 13.6973, 13.9829, 14.2852,                    # TTS circles, T in [0.070, 0.075] (4 pts)
    ]),
    "log10_tau": np.array([
        2.8638, 3.0438, 3.1878,
        3.4341, 3.7761, 4.1120, 4.3645, 4.5803, 4.8387,
        5.0604, 5.3246, 5.6786, 5.8227, 6.0092, 6.2789,
        6.6512, 7.0476, 7.3775, 7.8041,
    ]),
    "is_tts": np.array([False]*15 + [True]*4),
}

# 4. Ten molecular glass formers (10 systems):
#    Raw S_conf(T) [J/(mol K)] and log10(tau_alpha [s]) vs 1/T [K^-1] extracted from
#    vector EPS Figs. 3(a) & 3(b) of Ozawa et al. (2019) [arXiv:1905.08179],
#    plus RFOT intercepts log10(t0 [s]) from vector PDF Fig. 1(a) of arXiv:2610.36071.
MOL10_DATA = {
  "2MTHF": {
    "S_T": [93.53, 94.62, 95.84, 97.07, 98.43, 99.65, 142.36, 144.0, 145.49, 146.99, 148.48, 150.12],
    "S_val": [18.27, 19.13, 20.02, 20.87, 21.69, 22.54, 39.99, 40.35, 40.71, 41.03, 41.35, 41.67],
    "tau_invT": [
      0.007282, 0.007597, 0.007709, 0.007806, 0.007919, 0.008044, 0.008168, 0.008292,
      0.008417, 0.008553, 0.008693, 0.008829, 0.008976, 0.00914,  0.009237, 0.009326,
      0.009439, 0.009524, 0.009614, 0.009723, 0.009921, 0.01001,  0.010208, 0.010333,
      0.01043,  0.010531, 0.010593, 0.010826
    ],
    "tau_log10": [
      -9.893, -9.58,  -9.452, -9.324, -9.196, -9.033, -8.912, -8.734,
      -8.535, -8.321, -8.03,  -7.752, -7.411, -7.027, -6.785, -6.507,
      -6.159, -5.846, -5.504, -5.127, -4.309, -3.833, -2.794, -2.154,
      -1.571, -0.86,  -0.532,  0.926
    ]
  },
  "ETB": {
    "S_T": [
      115.7,  117.06, 118.42, 119.78, 121.14, 122.5,  124.0,  125.36, 126.86, 128.22,
      159.64, 161.27, 163.04, 164.81, 166.58, 168.34, 170.25, 172.15, 174.06, 176.1,
      178.14, 179.5,  181.54, 183.44, 185.48
    ],
    "S_val": [
      10.42, 11.09, 11.95, 12.8,  13.62, 14.43, 15.25, 16.07, 16.85, 17.63,
      31.25, 31.78, 32.35, 32.88, 33.42, 33.95, 34.48, 35.02, 35.59, 36.12,
      36.65, 37.01, 37.47, 37.97, 38.43
    ],
    "tau_invT": [
      0.003996, 0.005459, 0.005626, 0.005789, 0.005968, 0.006061, 0.006174, 0.006248,
      0.007472, 0.007581, 0.007694, 0.007818, 0.007939, 0.008071, 0.008203, 0.008335,
      0.008475, 0.008619
    ],
    "tau_log10": [
      -9.001, -9.865, -9.708, -9.538, -9.353, -9.217, -9.111, -8.997,
      -6.102, -5.625, -5.092, -4.466, -3.769, -2.965, -2.047, -0.973,
       0.165,  1.737
    ]
  },
  "Ethanol": {
    "S_T": [
       93.6,   98.9,  103.94, 109.1,  113.87, 119.17, 123.66, 128.96, 134.27, 139.17,
      144.2,  149.23, 154.27, 159.03, 164.06, 168.82, 173.85, 178.89, 184.33, 189.63, 194.39
    ],
    "S_val": [
      12.43, 14.77, 16.83, 18.72, 20.46, 22.02, 23.55, 25.05, 26.15, 27.36,
      28.57, 29.53, 30.48, 31.52, 32.3,  33.26, 33.93, 34.72, 35.6,  36.35, 37.06
    ],
    "tau_invT": [
      0.004073, 0.004167, 0.004248, 0.004326, 0.004423, 0.004551, 0.004653, 0.004754,
      0.004862, 0.004971, 0.005123, 0.005243, 0.005368, 0.005543, 0.005679, 0.005877,
      0.006032, 0.006258, 0.006409, 0.006619, 0.006848, 0.007089, 0.00735,  0.007634,
      0.007933, 0.008263, 0.008481, 0.008625, 0.008776, 0.008928, 0.009087, 0.009258,
      0.009433, 0.009522, 0.009612, 0.009705, 0.009802, 0.009899, 0.009997, 0.010098
    ],
    "tau_log10": [
      -8.922, -8.823, -8.752, -8.673, -8.581, -8.46,  -8.375, -8.275,
      -8.183, -8.076, -7.941, -7.82,  -7.713, -7.55,  -7.421, -7.251,
      -7.101, -6.881, -6.71,  -6.49,  -6.234, -5.935, -5.601, -5.202,
      -4.733, -4.142, -3.744, -3.395, -2.997, -2.57,  -2.087, -1.553,
      -0.948, -0.614, -0.258,  0.119,  0.503,  0.915,  1.356,  1.868
    ]
  },
  "Glycerol": {
    "S_T": [
      185.28, 190.31, 195.21, 200.51, 205.55, 210.31, 215.34, 220.78, 225.54, 230.58,
      235.34, 240.37, 245.68, 250.17, 255.61, 260.37, 265.4,  270.71, 275.47, 280.5,
      285.94, 290.97, 296.01
    ],
    "S_val": [
      23.98, 26.22, 28.46, 30.63, 32.62, 34.57, 36.49, 38.38, 40.3,  42.11,
      43.82, 45.74, 47.44, 49.08, 50.75, 52.46, 54.02, 55.83, 57.29, 58.75,
      60.42, 62.05, 63.58
    ],
    "tau_invT": [
      0.003001, 0.003094, 0.003191, 0.0033,   0.0033,   0.003389, 0.003459, 0.003533,
      0.003568, 0.003634, 0.003673, 0.003673, 0.003716, 0.003759, 0.003801, 0.003844,
      0.003891, 0.003934, 0.003934, 0.00398,  0.004046, 0.004097, 0.004147, 0.004217,
      0.004272, 0.004272, 0.004326, 0.004404, 0.004462, 0.004672, 0.004715, 0.004761,
      0.004804, 0.004851, 0.004901, 0.004901, 0.004948, 0.004998, 0.005049, 0.005099,
      0.005127, 0.005154, 0.005208, 0.005263, 0.005317
    ],
    "tau_log10": [
      -9.918, -9.669, -9.427, -9.193, -9.107, -9.05,  -8.809, -8.602,
      -8.474, -8.239, -8.218, -8.083, -7.934, -7.784, -7.628, -7.45,
      -7.265, -7.002, -7.173, -6.788, -6.575, -6.248, -5.97,  -5.693,
      -5.479, -5.394, -5.003, -4.718, -4.356, -3.21,  -2.919, -2.606,
      -2.3,   -1.98,  -1.845, -1.638, -1.268, -0.891, -0.451, -0.024,
      -0.202,  0.467,  0.901,  1.399,  1.961
    ]
  },
  "OTP": {
    "S_T": [
      247.24, 252.41, 254.59, 261.8,  275.67, 303.56, 310.63, 320.42,
      330.08, 331.85, 334.03, 335.52, 337.43, 339.06, 346.27
    ],
    "S_val": [
      17.56, 19.77, 20.73, 23.64, 28.9,  37.97, 39.99, 42.66,
      45.11, 45.54, 46.04, 46.43, 46.86, 47.21, 48.81
    ],
    "tau_invT": [
      0.002847, 0.002929, 0.003018, 0.003104, 0.003178, 0.003228, 0.003279, 0.003337,
      0.003387, 0.003442, 0.003508, 0.003543, 0.003617, 0.003656, 0.003679, 0.003729,
      0.003761, 0.003784, 0.003823, 0.003846, 0.003877, 0.003916, 0.003963, 0.00397,
      0.003994, 0.004017, 0.00404,  0.004048
    ],
    "tau_log10": [
      -9.879, -9.694, -9.431, -9.146, -8.812, -8.57,  -8.307, -8.015,
      -7.489, -7.048, -6.493, -6.002, -5.426, -4.942, -4.551, -3.968,
      -3.47,  -3.001, -2.474, -2.069, -1.578, -1.052, -0.397, -0.105,
       0.407,  0.848,  1.253,  1.459
    ]
  },
  "1-Propanol": {
    "S_T": [
       96.32,  99.31, 102.03, 104.75, 107.61, 110.46, 113.32, 116.04, 119.03,
      122.03, 125.02, 127.74, 130.32, 133.18, 136.17, 139.17, 142.02, 144.61
    ],
    "S_val": [
      18.5,  19.82, 21.21, 22.56, 23.84, 25.08, 26.22, 27.32, 28.39,
      29.42, 30.41, 31.3,  32.16, 32.94, 33.65, 34.36, 35.0,  35.68
    ],
    "tau_invT": [
      0.004963, 0.005177, 0.005527, 0.005741, 0.006028, 0.006304, 0.006911, 0.007412,
      0.007529, 0.007634, 0.007762, 0.00789,  0.008007, 0.008139, 0.008267, 0.008384,
      0.008496, 0.008652, 0.008803, 0.008869, 0.008955, 0.009013, 0.009118, 0.009176,
      0.009293, 0.00934,  0.009456, 0.009515, 0.009631, 0.009829, 0.010028, 0.010226
    ],
    "tau_log10": [
      -9.498, -9.264, -8.865, -8.595, -8.197, -7.763, -6.867, -6.084,
      -5.921, -5.693, -5.444, -5.167, -4.882, -4.562, -4.235, -3.986,
      -3.637, -3.282, -2.89,  -2.755, -2.492, -2.314, -2.051, -1.866,
      -1.589, -1.382, -1.069, -0.87,  -0.479,  0.133,  0.816,  1.769
    ]
  },
  "PC": {
    "S_T": [
      159.43, 160.93, 162.43, 163.92, 165.42, 205.28, 207.18, 209.22, 211.26, 213.17,
      215.21, 217.25, 219.29, 221.33, 223.37, 225.41, 227.45, 229.62, 231.67, 233.71,
      235.88, 237.92, 240.1,  242.14, 244.32, 246.49, 248.53, 250.71, 252.89, 255.06
    ],
    "S_val": [
      10.36, 11.04, 11.68, 12.32, 12.96, 25.69, 26.18, 26.65, 27.11, 27.57,
      28.0,  28.42, 28.85, 29.28, 29.7,  30.09, 30.48, 30.88, 31.27, 31.62,
      31.98, 32.33, 32.69, 33.04, 33.36, 33.68, 34.0,  34.32, 34.64, 34.96
    ],
    "tau_invT": [
      0.003988, 0.004151, 0.00433,  0.004404, 0.004443, 0.004482, 0.00452,  0.004583,
      0.004625, 0.004668, 0.004711, 0.00473,  0.0048,   0.004843, 0.005088, 0.00522,
      0.005356, 0.0055,   0.005655, 0.005818, 0.00599,  0.006172, 0.00625,  0.006289, 0.006366
    ],
    "tau_log10": [
      -9.883, -9.726, -9.477, -9.37,  -9.328, -9.25,  -9.193, -9.107,
      -9.05,  -8.965, -8.88,  -8.787, -8.702, -8.574, -7.919, -7.429,
      -6.824, -6.084, -5.33,  -4.277, -2.883, -1.162, -0.301,  0.104,  1.207
    ]
  },
  "Salol": {
    "S_T": [
      219.15, 221.19, 223.1,  225.14, 227.04, 233.43, 282.4,  287.98, 293.83,
      299.82, 305.8,  311.79, 317.91, 324.3,  330.69, 337.22, 343.89
    ],
    "S_val": [
      16.82, 17.74, 18.66, 19.59, 20.51, 23.32, 40.35, 41.88, 43.41,
      44.9,  46.32, 47.64, 48.95, 50.23, 51.48, 52.69, 53.9
    ],
    "tau_invT": [
      0.002974, 0.003067, 0.00316,  0.003242, 0.003327, 0.003393, 0.003463, 0.003529,
      0.003595, 0.003642, 0.003685, 0.003739, 0.003786, 0.003813, 0.003836, 0.00386,
      0.003895, 0.003918, 0.003941, 0.003972, 0.004011, 0.004042, 0.004077, 0.004112,
      0.004143, 0.004178, 0.004217, 0.004256, 0.004295, 0.00433,  0.004365, 0.004412,
      0.004454, 0.004482, 0.004532
    ],
    "tau_log10": [
      -9.858, -9.694, -9.53,  -9.346, -9.168, -8.983, -8.777, -8.577,
      -8.307, -8.101, -7.859, -7.589, -7.29,  -7.098, -6.906, -6.714,
      -6.472, -6.244, -5.967, -5.697, -5.348, -4.964, -4.58,  -4.203,
      -3.755, -3.314, -2.844, -2.375, -1.855, -1.336, -0.795, -0.226,
       0.357,  0.947,  1.587
    ]
  },
  "Toluene": {
    "S_T": [
      121.48, 122.84, 124.2,  125.56, 150.73, 153.18, 155.63, 158.21, 160.66,
      163.24, 165.83, 168.28, 170.86, 173.45, 176.03, 178.61, 183.1
    ],
    "S_val": [
       8.28,  8.96,  9.6,  10.24, 19.98, 20.73, 21.47, 22.22, 22.89,
      23.57, 24.21, 24.85, 25.42, 26.02, 26.59, 27.13, 28.01
    ],
    "tau_invT": [
      0.005348, 0.005492, 0.005562, 0.005647, 0.005807, 0.005966, 0.006141, 0.006238,
      0.006328, 0.00639,  0.006475, 0.006627, 0.006716, 0.006821, 0.006918, 0.007016,
      0.007113, 0.007218, 0.007323, 0.007428, 0.008205, 0.008286, 0.008349, 0.008434, 0.008496
    ],
    "tau_log10": [
      -9.922, -9.851, -9.801, -9.68,  -9.53,  -9.239, -8.997, -8.848,
      -8.698, -8.577, -8.407, -8.065, -7.845, -7.574, -7.283, -6.984,
      -6.621, -6.23,  -5.889, -5.519, -1.357, -0.618,  0.015,  0.848,  1.801
    ]
  },
  "3-Bromopentane": {
    "S_T": [
      108.42, 110.06, 111.42, 113.05, 114.68, 116.04, 159.43, 160.93, 162.7,  164.33,
      166.1,  167.46, 169.36, 171.0,  172.77, 174.53, 176.3,  177.93, 179.97, 181.74,
      183.51, 185.55, 187.32, 189.09, 191.13, 193.03, 194.8,  196.84, 198.75, 200.92,
      202.69, 204.87
    ],
    "S_val": [
      22.65, 23.71, 24.78, 25.85, 26.84, 27.84, 47.89, 48.42, 48.88, 49.45,
      49.98, 50.48, 51.05, 51.58, 52.12, 52.65, 53.01, 53.61, 54.07, 54.57,
      55.07, 55.57, 55.99, 56.49, 56.99, 57.45, 57.91, 58.3,  58.8,  59.26, 59.73, 60.15
    ],
    "tau_invT": [
      0.004901, 0.005154, 0.005714, 0.006059, 0.00801,  0.008057, 0.008271,
      0.008465, 0.008656, 0.008831, 0.008897, 0.009005, 0.009215
    ],
    "tau_log10": [
      -9.922, -9.772, -9.289, -8.798, -3.968, -3.868, -2.83,
      -2.062, -1.066, -0.397,  0.001,  0.478,  1.694
    ]
  }
}

MOL10_FIG1A_T0 = {
    "2MTHF": -19.005, "ETB": -18.284, "Ethanol": -9.476, "Glycerol": -14.938,
    "OTP": -25.122, "1-Propanol": -15.678, "PC": -16.315, "Salol": -29.629,
    "Toluene": -13.761, "3-Bromopentane": -22.844,
}

# 5. Static cavity-overlap, bulk-overlap, and PTS observables in SSV2D (d = 2, rho = 1.00):
#    - Unconstrained-cavity crossover fields eps*(R=2,T)/T, eps*(R=4,T)/T;
#      cavity-derived Sigma(T) [Eq. 11, assuming theta=1] and Upsilon(T) [Eq. 12, assuming theta=1];
#      and independent bulk periodic-boundary crossover field eps*_L(T)/T [L=8, Eq. 5]:
#      Guiselin, Tarjus, Berthier, J. Chem. Phys. 156, 194503 (2022) [arXiv:2201.10183, Figs. 3(a), 3(b)].
#    - Independent frozen-boundary point-to-set length 1/xi_PTS(T) from Berthier et al. (2019)
#      [arXiv:1805.09035], rescaled to rho = 1.00 in arXiv:2201.10183 Fig. 4(b) with caption anchors
#      xi_PTS(0.182) = 2, xi_PTS(0.052) = 4.
#    NOTE: Sigma_g22 and Upsilon_g22 are NOT independently measured; both are derived from the same
#    two cavity radii R=2,4 via Eqs. (11)-(12) of arXiv:2201.10183 assuming theta = 1.
SSV2D_STATIC = {
    "T_g22":       np.array([0.0700, 0.1000, 0.1250, 0.1650, 0.2000]),
    "eps4_over_T": np.array([0.8685, 0.9873, 1.0538, 1.1352, 1.1965]),
    "eps2_over_T": np.array([1.2139, 1.2482, 1.3224, 1.3741, 1.3870]),
    "Sigma_g22":   np.array([0.5282, 0.7187, 0.7955, 0.8963, 1.0060]),
    "Upsilon_g22": np.array([0.04800, 0.05292, 0.06586, 0.07880, 0.07609]),
    "dUpsilon":    np.array([0.00112, 0.00122, 0.00236, 0.00320, 0.00788]),
    "T_bulk":      np.array([0.0600, 0.0900, 0.1200, 0.1600, 0.2000]),
    "epsL_over_T": np.array([0.4752, 0.7187, 0.8052, 0.9033, 1.0499]),
    "T_pts":       np.array([0.1878, 0.1314, 0.0949, 0.0657, 0.0469, 0.0366, 0.0329, 0.0310, 0.0296, 0.0263]),
    "invxi_plot":  np.array([0.9380, 0.8232, 0.6736, 0.5461, 0.4403, 0.3603, 0.3224, 0.3147, 0.2984, 0.2798]),
    # Unrescaled oza19 Fig. 4(b) [arXiv:1905.08179] (ln xi_PTS, ln S_conf/N):
    "oza19_ln_xi": np.array([1.0790, 1.2039, 1.2860, 1.3634, 1.4382, 1.5152, 1.6229, 1.7525, 1.8277, 1.8825, 1.9423]),
    "oza19_ln_sc": np.array([-0.5305,-0.6544,-0.6752,-0.7733,-0.8190,-0.9069,-1.0171,-1.0953,-1.1624,-1.2401,-1.3056]),
}


# ==============================================================================
# PART 1: ANALYTICAL OPERATOR IDENTITIES, RFOT CURVATURE CRITERION & COUNTEREXAMPLE
# ==============================================================================

def verify_analytical_identities():
    print("=" * 78)
    print("PART 1: GAUGE/BASELINE OPERATORS, EXACT RFOT CURVATURE CRITERION & COUNTEREXAMPLE")
    print("=" * 78)

    # 1A. Gauge invariance of L[f] = f - T f' and gauge+baseline invariance of C[f] = T^3 f''
    T = np.linspace(0.3, 1.0, 50)
    h1, h2 = 1e-6, 1e-4
    def L_op(fn, Tv): return fn(Tv) - Tv * (fn(Tv + h1) - fn(Tv - h1)) / (2.0 * h1)
    def C_op(fn, Tv): return (Tv**3) * (fn(Tv + h2) - 2.0 * fn(Tv) + fn(Tv - h2)) / (h2**2)

    E_base = lambda x: 5.0 + 2.0 / x + 3.0 * np.exp(-2.0 * x)
    E_gauge = lambda x: E_base(x) - 4.7 * x
    E_shift = lambda x: E_base(x) + 8.9 - 4.7 * x

    err_L = float(np.max(np.abs(L_op(E_gauge, T) - L_op(E_base, T))))
    err_C = float(np.max(np.abs(C_op(E_shift, T) - C_op(E_base, T))))
    assert err_L < 1e-7 and err_C < 1e-3
    print(f"  [PASS] Gauge invariance of L[E]=E-T E': max |dL| = {err_L:.2e}")
    print(f"  [PASS] Gauge+baseline invariance of C[E]=T^3 E'': max |dC| = {err_C:.2e}")

    # 1B. General RFOT curvature identity:
    #     C_RFOT(T) = A * T^3 * d^2/dT^2 [s_c(T)^(-alpha)]
    #               = alpha * A * T^3 * s_c^(-alpha-2) * [(alpha+1)*(s_c')^2 - s_c * s_c'']
    #     Check on B_s = 0 closed form (Eq. 13) and on all 3D (B_s <= 0) and 2D (B >= 0) oza19 forms:
    max_rel_diff = 0.0
    for alpha in [0.1, 0.3, 0.5, 0.72, 1.0, 1.5, 2.0]:
        TK, As, Ar = 0.0386, 1.495, 1.0
        Tv = np.linspace(0.05, 0.15, 20)
        xv = TK / Tv
        def lntau(beta):
            t = 1.0 / beta
            sc = As * (1.0 - TK / t)
            return Ar / (t * sc**alpha)
        bv = 1.0 / Tv
        db = 1e-4 * bv
        C_num = (lntau(bv + db) - 2.0 * lntau(bv) + lntau(bv - db)) / (db**2)
        C_exact = (Ar / As**alpha) * TK * alpha * (2.0 + (alpha - 1.0) * xv) / (1.0 - xv)**(alpha + 2.0)
        sc = As * (1.0 - xv)
        scp = As * TK / Tv**2
        scpp = -2.0 * As * TK / Tv**3
        C_gen = alpha * Ar * Tv**3 * sc**(-alpha - 2.0) * ((alpha + 1.0) * scp**2 - sc * scpp)
        assert np.all(C_exact > 0.0)
        assert float(np.max(np.abs(C_gen - C_exact) / C_exact)) < 1e-12
        max_rel_diff = max(max_rel_diff, float(np.max(np.abs(C_num - C_exact) / C_exact)))
    assert max_rel_diff < 1e-5
    print(f"  [PASS] Exact RFOT curvature identity (B_s=0 & general formula): max rel err = {max_rel_diff:.2e}")

    # Analytical concavity proof s_c''(T) <= 0 for all oza19 3D (B_s <= 0) & 2D (B >= 0) forms:
    for nm, d, As, Bs, TK, _, _, _, _, al, Tmct in OZA19_SWAP_MODELS:
        if d == 3:
            Tv = np.linspace(1.15 * TK, 2.5 * TK, 30)
            sc = (As * (Tv - TK) + Bs * (Tv - TK)**2) / Tv
            scp = Bs + TK * (As - Bs * TK) / Tv**2
            scpp = -2.0 * TK * (As - Bs * TK) / Tv**3  # strictly < 0 since As > 0, Bs <= 0, TK > 0
            assert Bs <= 0.0 and np.all(scpp < 0.0) and np.all(sc > 0.0)
        else:
            Tv = np.linspace(0.05, 0.25, 30)
            sc = Tv / (As + Bs * Tv)
            scp = As / (As + Bs * Tv)**2
            scpp = -2.0 * As * Bs / (As + Bs * Tv)**3  # strictly <= 0 since As > 0, Bs >= 0
            assert As > 0.0 and Bs >= 0.0 and np.all(scpp <= 0.0)
        C_gen = al * Tv**3 * sc**(-al - 2.0) * ((al + 1.0) * scp**2 - sc * scpp)
        assert np.all(C_gen > 0.0), f"Non-positive curvature for {nm}!"
    print("  [PASS] Analytical concavity s_c''(T) <= 0 => C_RFOT(T) > 0 confirmed for all 4 oza19 models (HS3D, SSV3D, SSP3D, SSV2D)")

    # 1C. Finite-window counterexample (reviewer request 1):
    #     s_c(T) = [A / (a - b*T)]^(1/alpha) with a > 0, b > 0 on T in [T_lo, T_hi] subset (0, a/b)
    #     Decreases strictly on cooling (s_c' > 0), sits on the exact zero-curvature boundary
    #     s_c * s_c'' = (alpha + 1) * (s_c')^2 > 0 (convex s_c), yielding E_app(T) = a = const, C_RFOT = 0!
    lam = 1.02**4
    a_ce, b_ce, A_ce, al_ce = lam * 2.67, 15.0, 1.0, 0.72
    Tv_ce = np.linspace(lam * 0.070, lam * 0.095, 50)
    sc_ce = (A_ce / (a_ce - b_ce * Tv_ce))**(1.0 / al_ce)
    scp_ce = (b_ce / (al_ce * A_ce)) * sc_ce**(al_ce + 1.0)
    scpp_ce = (al_ce + 1.0) * scp_ce**2 / sc_ce
    assert np.all(scp_ce > 0.0) and np.all(scpp_ce > 0.0)
    bv_ce = 1.0 / Tv_ce
    db = 1e-5
    def lntau_ce(b):
        t = 1.0 / b
        s = (A_ce / (a_ce - b_ce * t))**(1.0 / al_ce)
        return A_ce / (t * s**al_ce)
    Eapp_ce = (lntau_ce(bv_ce + db) - lntau_ce(bv_ce - db)) / (2.0 * db)
    C_ce = (lntau_ce(bv_ce + db) - 2.0 * lntau_ce(bv_ce) + lntau_ce(bv_ce - db)) / (db**2)
    sc_drop_ce = (1.0 - sc_ce[0] / sc_ce[-1]) * 100.0
    max_E_dev = float(np.max(np.abs(Eapp_ce - a_ce)))
    max_C_dev = float(np.max(np.abs(C_ce)))
    assert max_E_dev < 1e-7 and max_C_dev < 1e-3
    print(f"  [PASS] Counterexample s_c=[A/(a-bT)]^(1/alpha) (a={a_ce:.4f}, b={b_ce}, alpha={al_ce}):")
    print(f"         s_c drops {sc_drop_ce:.1f}% on cooling ({sc_ce[-1]:.4f}->{sc_ce[0]:.4f}), yet max|E_app-a|={max_E_dev:.2e}, C_RFOT=0 (convex s_c''>0)")

    # 1D. Dimensionless curvature identity R_RFOT = alpha*sigma_c*(2 + (alpha+1)*sigma_c)/(1 + alpha*sigma_c) (B_s=0)
    max_R_err = 0.0
    for alpha in [0.25, 0.5, 0.72, 1.0, 1.5]:
        TK = 100.0
        Tv = np.linspace(115.0, 200.0, 20)
        sig = TK / (Tv - TK)
        R_exact = alpha * sig * (2.0 + (alpha + 1.0) * sig) / (1.0 + alpha * sig)
        def Eapp(t):
            sc = 1.0 - TK / t
            s = TK / (t - TK)
            return sc**(-alpha) * (1.0 + alpha * s)
        dt = 1e-4
        R_num = -Tv * (np.log(Eapp(Tv + dt)) - np.log(Eapp(Tv - dt))) / (2.0 * dt)
        max_R_err = max(max_R_err, float(np.max(np.abs(R_num - R_exact) / R_exact)))
    assert max_R_err < 1e-6
    print(f"  [PASS] Exact RFOT dimensionless curvature identity R_RFOT: max rel err = {max_R_err:.2e}")


# ==============================================================================
# PART 2: poly-IPL10 TANGENT CONSISTENCY & CURVATURE TEST (2603.05209 Fig. 18)
# ==============================================================================

def verify_poly_ipl10():
    print("\n" + "=" * 78)
    print("PART 2: poly-IPL10 TANGENT CONSISTENCY & CURVATURE TEST (2603.05209 Fig. 18)")
    print("=" * 78)
    T = POLY_IPL10["T"]
    Ea = POLY_IPL10["Ea"]
    G = POLY_IPL10["aG_G"] / POLY_IPL10["a_G"]
    kappa = POLY_IPL10["ak_k"] / POLY_IPL10["a_kappa"]
    Eg_dE = POLY_IPL10["Eg_dE"]

    low = T <= 0.54
    Tstar = 0.47
    def local_lin(f):
        f1, f0 = np.polyfit(T[low] - Tstar, f[low], 1)
        I_f = -Tstar * f1 / f0
        L_f = f0 - Tstar * f1
        return f0, f1, I_f, L_f

    Ea0, Ea1, IE, LE = local_lin(Ea)
    G0, G1, IG, LG = local_lin(G)
    k0, k1, Ik, Lk = local_lin(kappa)
    Egd0, Egd1, IEgd, LEgd = local_lin(Eg_dE)

    print(f"  Activated window T in [0.40, 0.54] (T* = {Tstar}):")
    print(f"    Ea(T)    : f0={Ea0:6.3f}, df/dT={Ea1:7.2f}, I_E={IE:5.3f}, L[Ea]={LE:6.3f}")
    print(f"    G(T)     : f0={G0:6.3f}, df/dT={G1:7.2f}, I_G={IG:5.3f}, L[G]={LG:6.3f}")
    print(f"    kappa(T) : f0={k0:6.3f}, df/dT={k1:7.2f}, I_k={Ik:5.3f}, L[k]={Lk:6.3f}")
    print(f"    Eg+DeltaE: f0={Egd0:6.3f}, df/dT={Egd1:7.2f}, I  ={IEgd:5.3f}, L   ={LEgd:6.3f}")

    # Local-tangent consistency relation (computed from the same below-Tc Ea, G, kappa data
    # to which Fig. 18(b) of arXiv:2603.05209 fitted b_X and c_X):
    b_G_tan = LE / LG
    c_G_tan = (Ea0 / Tstar) * (IE - IG) / (1.0 + IG)
    b_k_tan = LE / Lk
    c_k_tan = (Ea0 / Tstar) * (IE - Ik) / (1.0 + Ik)

    err_bG = abs(b_G_tan - POLY_IPL10["b_G_pub"]) / POLY_IPL10["b_G_pub"]
    err_bk = abs(b_k_tan - POLY_IPL10["b_k_pub"]) / POLY_IPL10["b_k_pub"]
    assert err_bG < 0.03 and abs(c_G_tan - POLY_IPL10["c_G_pub"]) < 0.3
    assert err_bk < 0.03 and abs(c_k_tan - POLY_IPL10["c_k_pub"]) < 0.5
    print("  Local-tangent consistency check vs Fig. 18(b) fits on the same data:")
    print(f"    Shoving G(T)    : b_G = {b_G_tan:.4f} (pub {POLY_IPL10['b_G_pub']:.4f}, diff {err_bG*100:.1f}%), "
          f"c_G = {c_G_tan:+.3f} (pub {POLY_IPL10['c_G_pub']:+.3f})")
    print(f"    Local kappa(T)  : b_k = {b_k_tan:.4f} (pub {POLY_IPL10['b_k_pub']:.4f}, diff {err_bk*100:.1f}%), "
          f"c_k = {c_k_tan:+.3f} (pub {POLY_IPL10['c_k_pub']:+.3f})")

    # Gauge- and baseline-invariant crossover curvature Delta L across T_c ~= 0.53:
    print("  Gauge- & baseline-invariant crossover curvature across T_c ~= 0.53 (ker C = span{1, T}):")
    curv = {}
    for nm, f in [("True Ea(T)", Ea), ("1.05*G(T)", 1.05 * G), ("0.275*kappa(T)", 0.275 * kappa), ("Eg(T)+8.9", Eg_dE)]:
        _, L_lo = np.polyfit(T[:5], f[:5], 1)
        _, L_hi = np.polyfit(T[6:], f[6:], 1)
        dL = float(L_lo - L_hi)
        f_pp = float(2.0 * np.polyfit(T, f, 2)[0])
        curv[nm] = (dL, f_pp)
        print(f"    {nm:16s}: L_lo={L_lo:6.2f}, L_hi={L_hi:6.2f}, Delta_L={dL:+6.2f}, mean f''={f_pp:+6.1f}")

    assert curv["1.05*G(T)"][0] < 0.55 * curv["True Ea(T)"][0]
    assert abs(curv["Eg(T)+8.9"][0] - curv["True Ea(T)"][0]) / curv["True Ea(T)"][0] < 0.03
    assert curv["0.275*kappa(T)"][0] > 1.20 * curv["True Ea(T)"][0]
    res_G_hi = float((1.05 * G[-2] - 6.34 * T[-2]) - Ea[-2])
    res_k_hi = float((0.275 * kappa[-2] + 6.18 * T[-2]) - Ea[-2])
    res_Eg_hi = float(Eg_dE[-2] - Ea[-2])
    assert res_G_hi < -0.7 and res_k_hi > +0.5 and abs(res_Eg_hi) < 0.1
    print(f"  High-T residual at T=0.68 after affine gauge match: G={res_G_hi:+.3f}, kappa={res_k_hi:+.3f}, Eg+dE={res_Eg_hi:+.3f}")
    print("  [PASS] Tangent consistency & opposite-sign curvature bracketing verified in poly-IPL10.")


# ==============================================================================
# PART 3: RFOT TANGENT CONSISTENCY & CURVATURE-SLOPE TENSION (4 SWAP + 10 MOL)
# ==============================================================================

def verify_rfot_consistency_and_drift():
    print("\n" + "=" * 78)
    print("PART 3A: 4 SWAP MODELS (oza19 Table 1) — TANGENT CONSISTENCY & WINDOW DRIFT")
    print("=" * 78)
    print(f"  {'Model':6s} {'Tg':>6s} {'m_par':>5s} {'m_pub':>5s} | {'a_sim':>5s} {'a_exp':>5s} {'a_pub':>5s} | "
          f"{'lt0_fit':>7s} {'lt0_tan':>7s} {'t0(1e-10)':>9s} | {'R2':>8s}")
    for nm, d, As, Bs, TK, _, To, C, m_pub, a_pub, _ in OZA19_SWAP_MODELS:
        u_g = np.sqrt(12.0 * LN10 / C)
        Tg = To / (1.0 + u_g)
        m_calc = (2.0 * C / LN10) * (To / Tg) * u_g
        u_lo = np.sqrt(3.0 * LN10 / C)
        T_exp = np.linspace(Tg, To / (1.0 + u_lo), 200)
        T_sim = np.linspace(To / (1.0 + np.sqrt(5.0 * LN10 / C)), To / (1.0 + np.sqrt(0.2 * LN10 / C)), 100)

        def eval_sc(Tv):
            if d == 3:
                sc = (As * (Tv - TK) + Bs * (Tv - TK)**2) / Tv
                dsc = (As * TK - Bs * TK**2) / Tv**2 + Bs
                sig = Tv * dsc / sc
            else:
                sc = 1.0 / (As / Tv + Bs)
                sig = As / (As + Bs * Tv)
            return sc, sig

        def best_alpha(Tv):
            y = C * (To / Tv - 1.0)**2 / LN10
            sc, _ = eval_sc(Tv)
            best = (1e18, 0.5, 0.0)
            for al in np.linspace(0.05, 3.0, 591):
                X = 1.0 / (Tv * sc**al)
                p = np.polyfit(X, y, 1)
                rss = float(np.sum((np.polyval(p, X) - y)**2))
                if rss < best[0]: best = (rss, al, p[1])
            return best[1], best[2]

        a_exp_fit, _ = best_alpha(T_exp)
        a_sim_fit, _ = best_alpha(T_sim)
        sc_e, _ = eval_sc(T_exp)
        X_pub = 1.0 / (T_exp * sc_e**a_pub)
        y_exp = C * (To / T_exp - 1.0)**2 / LN10
        _, c0_fit = np.polyfit(X_pub, y_exp, 1)
        r2 = float(np.corrcoef(X_pub, y_exp)[0, 1]**2)

        # Tangent-intercept consistency relation at midpoint log10(tau/tau_o) = 7.5
        T_mid = To / (1.0 + np.sqrt(7.5 * LN10 / C))
        _, sig_m = eval_sc(T_mid)
        Eapp_m = 2.0 * C * To * (To / T_mid - 1.0)
        c0_tan = 7.5 - (Eapp_m / (T_mid * LN10)) / (1.0 + a_pub * sig_m)
        assert abs(c0_fit - c0_tan) < 0.6, f"Swap tangent mismatch for {nm}"
        assert a_sim_fit > a_exp_fit, f"Expected a_sim > a_exp for {nm}"
        print(f"  {nm:6s} {Tg:6.4f} {m_calc:5.1f} {m_pub:5.1f} | {a_sim_fit:5.2f} {a_exp_fit:5.2f} {a_pub:5.2f} | "
              f"{c0_fit:+7.2f} {c0_tan:+7.2f} {c0_fit-10:+9.1f} | {r2:8.6f}")

    print("\n" + "=" * 78)
    print("PART 3B: 10 MOLECULAR LIQUIDS (oza19 Figs. 3a,3b & 2610.36071 Fig. 1a)")
    print("=" * 78)
    print(f"  {'Liquid':14s} {'Tg':>5s} {'m':>5s} {'TK':>5s} {'sig':>4s} | "
          f"{'a_sim':>5s} {'a_exp':>5s} {'a_crv':>5s} {'a_slp':>5s} | "
          f"{'t0_fit':>7s} {'t0_tan':>7s} {'t0_crv':>7s} {'t0_1a':>7s}")
    t0_fits, t0_tans, t0_crvs, t0_1as = [], [], [], []
    a_exps, a_crvs = [], []
    n_drift_ok, n_drift_tot = 0, 0
    n_gap_ok, n_gap_tot = 0, 0

    for nm, dat in MOL10_DATA.items():
        Ts = np.array(dat["S_T"])
        Ss = np.array(dat["S_val"])
        invT = np.array(dat["tau_invT"])
        ltau = np.array(dat["tau_log10"])
        Tall = 1.0 / invT

        pS = np.polyfit(Ts, Ts * Ss, 2)
        roots = np.roots(pS)
        rr = roots[np.isreal(roots)].real
        TK = float(rr[np.argmin(np.abs(rr - 0.7 * Ts.min()))])

        def eval_sc(Tv):
            TS = np.polyval(pS, Tv)
            dTS = 2.0 * pS[0] * Tv + pS[1]
            return TS / Tv, (Tv * dTS / TS) - 1.0

        exp_m = (ltau >= -7.1) & (ltau <= 2.2) & (Tall > TK + 3.0)
        sim_m = (ltau >= -10.1) & (ltau <= -4.9) & (Tall > TK + 3.0)
        T_exp, y_exp = Tall[exp_m], ltau[exp_m]

        def fit_alpha(Tv, yv):
            Sv, _ = eval_sc(Tv)
            best = (1e18, 0.5, 0.0, 0.0)
            for al in np.linspace(0.15, 2.50, 471):
                X = 1.0 / (Tv * Sv**al)
                p = np.polyfit(X, yv, 1)
                rss = float(np.sum((np.polyval(p, X) - yv)**2))
                if rss < best[0]: best = (rss, al, p[0], p[1])
            return best[1], best[2], best[3]

        a_exp, _, t0_fit = fit_alpha(T_exp, y_exp)
        a_sim = fit_alpha(Tall[sim_m], ltau[sim_m])[0] if sim_m.sum() >= 5 else np.nan

        pq = np.polyfit(1.0 / T_exp, y_exp, 2)
        rt = np.roots([pq[0], pq[1], pq[2] - 2.0]); rt = rt[np.isreal(rt)].real
        invTg = float(rt[np.argmin(np.abs(rt - 1.0 / T_exp.min()))])
        Tg = 1.0 / invTg
        m_val = float((2.0 * pq[0] * invTg + pq[1]) * invTg)

        rtm = np.roots([pq[0], pq[1], pq[2] + 2.5]); rtm = rtm[np.isreal(rtm)].real
        invTm = float(rtm[np.argmin(np.abs(rtm - np.median(1.0 / T_exp)))])
        Tm = 1.0 / invTm
        _, sig_m = eval_sc(Tm)
        Eapp_over_Tln10 = float((2.0 * pq[0] * invTm + pq[1]) * invTm)
        R_exp = float((2.0 * pq[0] * invTm) / (2.0 * pq[0] * invTm + pq[1]))

        eps_T = 1e-3 * Tm
        _, sp = eval_sc(Tm + eps_T); _, sm = eval_sc(Tm - eps_T)
        neg_dsig = -Tm * (sp - sm) / (2.0 * eps_T)

        # Tangent-intercept consistency relation (built from same data & fitted a_exp):
        t0_tan = -2.5 - Eapp_over_Tln10 / (1.0 + a_exp * sig_m)
        # Local curvature-matching root solving R_RFOT(a_curv, T*) = R_exp(T*) (no global alpha fit):
        a_curv = float(brentq(lambda a: a * sig_m + a * neg_dsig / (1.0 + a * sig_m) - R_exp, 1e-4, 5.0))
        t0_crv = -2.5 - Eapp_over_Tln10 / (1.0 + a_curv * sig_m)
        a_slp = (Eapp_over_Tln10 / 11.5 - 1.0) / sig_m
        t0_1a = MOL10_FIG1A_T0[nm]

        t0_fits.append(t0_fit); t0_tans.append(t0_tan); t0_crvs.append(t0_crv); t0_1as.append(t0_1a)
        a_exps.append(a_exp); a_crvs.append(a_curv)
        if not np.isnan(a_sim):
            n_drift_tot += 1
            if a_sim > a_exp: n_drift_ok += 1
        if t0_1a < -14.0:
            n_gap_tot += 1
            if a_exp < a_slp: n_gap_ok += 1

        print(f"  {nm:14s} {Tg:5.1f} {m_val:5.1f} {TK:5.1f} {sig_m:4.2f} | "
              f"{a_sim:5.2f} {a_exp:5.2f} {a_curv:5.2f} {a_slp:5.2f} | "
              f"{t0_fit:7.2f} {t0_tan:7.2f} {t0_crv:7.2f} {t0_1a:7.2f}")

    t0_fits, t0_tans, t0_crvs, t0_1as = map(np.array, (t0_fits, t0_tans, t0_crvs, t0_1as))
    a_exps, a_crvs = np.array(a_exps), np.array(a_crvs)
    r_ft = float(np.corrcoef(t0_fits, t0_tans)[0, 1])
    rms_ft = float(np.sqrt(np.mean((t0_fits - t0_tans)**2)))
    r_1a = float(np.corrcoef(t0_1as, t0_tans)[0, 1])
    rms_1a = float(np.sqrt(np.mean((t0_1as - t0_tans)**2)))
    r_ac = float(np.corrcoef(a_exps, a_crvs)[0, 1])
    r_tc = float(np.corrcoef(t0_fits, t0_crvs)[0, 1])
    assert r_ft > 0.998 and rms_ft < 0.60
    assert r_1a > 0.975
    assert r_ac > 0.89 and r_tc > 0.85
    assert n_drift_ok == 8 and n_drift_tot == 9
    assert n_gap_ok == n_gap_tot
    print("  Summary across all 10 molecular glass formers (20-decade span [-29.6, -9.5]):")
    print(f"    Tangent consistency (same data & fitted a_exp): r(t0_fit, t0_tan) = {r_ft:.4f}, RMS = {rms_ft:.2f} dec")
    print(f"    Tangent vs 2610.36071 Fig. 1(a) intercepts:     r(t0_1a,  t0_tan) = {r_1a:.4f}, RMS = {rms_1a:.2f} dec")
    print(f"    Local curvature-root diagnostic (no alpha fit): r(a_exp, a_curv) = {r_ac:.4f}, r(t0_fit, t0_crv) = {r_tc:.4f}")
    print(f"    Window drift a_sim > a_exp: {n_drift_ok}/{n_drift_tot} (sole exception: Ethanol, Debye peak)")
    print(f"    Curvature-slope gap a_exp < a_slp for t0 < 10^-14 s: {n_gap_ok}/{n_gap_tot} (100%)")
    print("  [PASS] Tangent consistency relations & curvature-slope tension verified.")


# ==============================================================================
# PART 4: CONSISTENT-STATE-POINT SSV3D COMPARISON (rho=1.00 <-> rho=1.02)
# ==============================================================================

def verify_ssv3d_consistent_state_point():
    print("\n" + "=" * 78)
    print("PART 4: CONSISTENT-STATE-POINT SSV3D CONFRONTATION (gui22 rho=1.00 vs oza19 rho=1.02)")
    print("=" * 78)

    # 4A. Audit Arrhenius-fit value E_A = 2.67 and quantify its uncertainty from the 16 gui22 points
    invT = GUI22_SSV3D["invT"]
    T_100 = 1.0 / invT
    ltau = GUI22_SSV3D["log10_tau"]
    is_tts = GUI22_SSV3D["is_tts"]

    m16 = T_100 <= 0.0955       # 16 pts: T in [0.070, 0.095] (12 direct MD + 4 TTS)
    m12 = m16 & (~is_tts)       # 12 direct MD pts: T in [0.077, 0.095]
    m19 = T_100 <= 0.1005       # 19 pts: T in [0.070, 0.100]
    m13 = T_100 <= 0.0885       # 13 pts: T in [0.070, 0.088]

    def fit_arrh(mask):
        x, y = invT[mask], ltau[mask]
        p, cov = np.polyfit(x, y, 1, cov=True)
        EA = float(p[0] * LN10)
        se = float(np.sqrt(cov[0, 0]) * LN10)
        rms = float(np.sqrt(np.mean((y - np.polyval(p, x))**2)))
        return EA, se, rms, int(mask.sum())

    EA16, se16, rms16, n16 = fit_arrh(m16)
    EA12, se12, rms12, n12 = fit_arrh(m12)
    EA19, se19, _, _ = fit_arrh(m19)
    EA13, se13, _, _ = fit_arrh(m13)
    EAtts, setts, _, _ = fit_arrh(is_tts)

    # Split-window and quadratic-curvature check on the 16 points (T <= 0.095):
    m_hi = m16 & (T_100 >= 0.0825)
    m_lo = m16 & (T_100 < 0.0825)
    EA_hi, se_hi, _, n_hi = fit_arrh(m_hi)
    EA_lo, se_lo, _, n_lo = fit_arrh(m_lo)
    ratio_hl = EA_lo / EA_hi
    se_hl = ratio_hl * np.sqrt((se_lo / EA_lo)**2 + (se_hi / EA_hi)**2)

    x16, y16 = invT[m16], ltau[m16]
    p2, cov2 = np.polyfit(x16 - x16.mean(), y16, 2, cov=True)
    C_fit = float(2.0 * LN10 * p2[0])
    se_C = float(2.0 * LN10 * np.sqrt(cov2[0, 0]))
    C_95_hi = C_fit + 1.96 * se_C
    max_rise_95 = C_95_hi * (1.0 / 0.070 - 1.0 / 0.095) / GUI22_SSV3D["E_A_pub"] * 100.0

    assert abs(EA16 - 2.67) < 0.01
    print("  Arrhenius-fit audit on gui22 SSV3D (rho=1.00, vector-extracted from 2103.01569 Fig. 1b):")
    print(f"    T <= 0.095 (12 direct + 4 TTS, N={n16}): E_A = {EA16:.4f} +/- {se16:.4f} (OLS SE), RMS = {rms16:.4f} dec (pub: 2.67)")
    print(f"    Direct MD only (T in [0.077, 0.095], N={n12}): E_A = {EA12:.4f} +/- {se12:.4f}, RMS = {rms12:.4f} dec")
    print(f"    TTS only (T in [0.070, 0.075], N=4):         E_A = {EAtts:.4f} +/- {setts:.4f}")
    print(f"    Window sensitivity (T_hi=0.100 vs 0.088):    E_A = {EA19:.4f} .. {EA13:.4f} (half-range +/- {(EA13-EA19)/2:.4f})")
    print(f"    Split-window ratio (lower/upper halves):     {EA_lo:.4f}/{EA_hi:.4f} = {ratio_hl:.4f} +/- {se_hl:.4f} ({(ratio_hl-1)*100:+.1f}% +/- {se_hl*100:.1f}%)")
    print(f"    Quadratic curvature fit (N=16):              C_fit = {C_fit:+.4f} +/- {se_C:.4f} (95% CL upper E_app rise <= {max_rise_95:.1f}%)")
    print("    Assigned uncertainty: E_A = 2.67 +/- 0.05 (global slope incl. window & TTS systematics;")
    print("                          +/- 0.15 conservative local-scatter bound matching 2610.36071 Fig. 2b).")

    # 4B. Consistent state-point comparison at rho = 1.02 via IPL-12 scaling factor lambda = 1.02^4
    As, Bs, TK = 1.495, -1.92, 0.0386
    C_p, To_p = 3.15, 0.266
    lam = (GUI22_SSV3D["rho_oza19"] / GUI22_SSV3D["rho_gui22"])**4  # 1.02^4 = 1.08243216
    lam_mct = 0.104 / 0.095                                         # 1.09473684 (1.1% higher, sensitivity check)
    E_gui_100 = GUI22_SSV3D["E_A_pub"]                              # 2.67 (Arrhenius-fit value)
    E_gui_102 = lam * E_gui_100                                     # 2.8901

    T_grid_100 = np.array([0.095, 0.085, 0.075, 0.070, 0.065, 0.056])
    T_grid_102 = lam * T_grid_100

    def eval_oza_sc(Tv):
        sc = (As * (Tv - TK) + Bs * (Tv - TK)**2) / Tv
        scp = Bs + TK * (As - Bs * TK) / Tv**2
        scpp = -2.0 * TK * (As - Bs * TK) / Tv**3
        sig = Tv * scp / sc
        return sc, scp, scpp, sig

    sc, scp, scpp, sig = eval_oza_sc(T_grid_102)
    sc_drop_pct = (1.0 - sc[3] / sc[0]) * 100.0
    print(f"\n  IPL-12 state-point scaling rho=1.00 -> 1.02: lambda = 1.02^4 = {lam:.6f} "
          f"(T_mct mapped: {0.095*lam:.5f} vs oza19 0.104, {abs(0.095*lam-0.104)/0.104*100:.1f}% diff)")
    print(f"  Mapped direct+TTS window: T_100 in [0.070, 0.095] <=> T_102 in [{T_grid_102[3]:.5f}, {T_grid_102[0]:.5f}]")
    print(f"  oza19 s_c(T_102) drops {sc_drop_pct:.2f}% ({sc[0]:.4f} -> {sc[3]:.4f}); strictly concave s_c'' = {scpp[0]:.1f} .. {scpp[3]:.1f} < 0")
    print(f"  (Flat E_app at alpha=0.72 would require convex s_c'' = +{(1.72*scp[0]**2/sc[0]):.1f} .. +{(1.72*scp[3]**2/sc[3]):.1f} > 0)")

    # Print table in rho=1.00 units (E_app^(1.00) = E_app^(1.02) / lambda; dimensionless ratios invariant):
    def rfot_Eapp_100(alpha):
        f = sc**(-alpha) * (1.0 + alpha * sig)
        return (E_gui_100 / f[0]) * f

    E_rfot72 = rfot_Eapp_100(0.72)
    E_rfot50 = rfot_Eapp_100(0.50)
    E_rfot100 = rfot_Eapp_100(1.00)
    E_para_100 = (2.0 * C_p * To_p * (To_p / T_grid_102 - 1.0)) / lam

    print(f"\n  {'T_100':>6s} {'T_102':>7s} {'s_c':>7s} {'sig_c':>6s} | "
          f"{'gui22':>7s} {'RFOT(.72)':>9s} {'RFOT(.50)':>9s} {'Para(oza)':>9s}  (all E_app in rho=1.00 units)")
    for i in range(len(T_grid_100)):
        print(f"  {T_grid_100[i]:6.3f} {T_grid_102[i]:7.5f} {sc[i]:7.4f} {sig[i]:6.3f} | "
              f"{E_gui_100:7.3f} {E_rfot72[i]:9.3f} {E_rfot50[i]:9.3f} {E_para_100[i]:9.3f}")

    # Quantitative excesses across T_100 = 0.095 -> 0.070 (T_102 = 0.10283 -> 0.07577):
    dlog_arrh = E_gui_100 * (1.0 / 0.070 - 1.0 / 0.095) / LN10
    dlog_data = float(y16[-1] - y16[0])
    print(f"\n  Consistent-state-point window T_100 = 0.095 -> 0.070 (Arrhenius fit dlog10 = {dlog_arrh:.3f} dec, data = {dlog_data:.3f} dec):")
    for al in [0.72, 0.50, 1.00]:
        f0 = sc[0]**(-al) * (1.0 + al * sig[0])
        f3 = sc[3]**(-al) * (1.0 + al * sig[3])
        rise_pct = (f3 / f0 - 1.0) * 100.0
        factor = ((1.0 / (T_grid_102[3] * sc[3]**al) - 1.0 / (T_grid_102[0] * sc[0]**al)) / f0
                  - (1.0 / T_grid_102[3] - 1.0 / T_grid_102[0])) / LN10
        exc = E_gui_102 * factor
        err05 = (lam * 0.05) * factor
        err15 = (lam * 0.15) * factor
        dlog_r = dlog_arrh + exc
        print(f"    RFOT alpha={al:.2f}: E_app rise = +{rise_pct:5.2f}% ({f3/f0:.4f}x) | "
              f"dlog10 = {dlog_r:.3f} dec | excess = +{exc:.3f} +/- {err05:.3f} (dE=0.05) / +/- {err15:.3f} (dE=0.15) dec")
        if abs(al - 0.72) < 1e-6:
            assert 45.0 < rise_pct < 47.0, f"Expected ~46% rise, got {rise_pct}"
            assert 0.88 < exc < 0.92, f"Expected ~0.90 dec excess, got {exc}"

    # Parabolic extrapolation at consistent state point rho=1.02:
    rise_para = (E_para_100[3] / E_para_100[0] - 1.0) * 100.0
    dlog_para = C_p * ((To_p / T_grid_102[3] - 1.0)**2 - (To_p / T_grid_102[0] - 1.0)**2) / LN10
    exc_para = dlog_para - dlog_arrh
    print(f"    oza19 Parabolic: E_app rise = +{rise_para:5.2f}% ({E_para_100[3]/E_para_100[0]:.4f}x) | "
          f"dlog10 = {dlog_para:.3f} dec | excess = +{exc_para:.3f} dec")

    # Sensitivity check with T_mct ratio scaling (0.104 / 0.095 = 1.09474):
    T_sens = lam_mct * T_grid_100
    sc_s, _, _, sig_s = eval_oza_sc(T_sens)
    f0_s = sc_s[0]**(-0.72) * (1.0 + 0.72 * sig_s[0])
    f3_s = sc_s[3]**(-0.72) * (1.0 + 0.72 * sig_s[3])
    rise_sens = (f3_s / f0_s - 1.0) * 100.0
    A_s = (lam_mct * E_gui_100) / f0_s
    exc_sens = A_s * (1.0 / (T_sens[3] * sc_s[3]**0.72) - 1.0 / (T_sens[0] * sc_s[0]**0.72)) / LN10 - dlog_arrh
    print(f"    Scaling sensitivity (lambda=0.104/0.095={lam_mct:.5f}, alpha=0.72): rise = +{rise_sens:.2f}%, excess = +{exc_sens:.3f} dec")

    # 4C. Direct nonlinear RFOT regression on ALL 16 gui22 data points at consistent rho=1.02:
    T16_102 = lam * T_100[m16]
    sc16, _, _, _ = eval_oza_sc(T16_102)
    def rfot_fn(T_s, c0, A_log, alpha):
        s_v = (As * (T_s - TK) + Bs * (T_s - TK)**2) / T_s
        return c0 + A_log / (T_s * s_v**alpha)

    popt, pcov = curve_fit(rfot_fn, T16_102, y16, p0=[-8.8, 1.25, 0.05])
    perr = np.sqrt(np.diag(pcov))
    rms_nl = float(np.sqrt(np.mean((y16 - rfot_fn(T16_102, *popt))**2)))
    X72 = 1.0 / (T16_102 * sc16**0.72)
    rms72 = float(np.sqrt(np.mean((y16 - np.polyval(np.polyfit(X72, y16, 1), X72))**2)))
    X50 = 1.0 / (T16_102 * sc16**0.50)
    rms50 = float(np.sqrt(np.mean((y16 - np.polyval(np.polyfit(X50, y16, 1), X50))**2)))
    assert popt[2] < 0.15 and rms72 > 2.5 * rms16
    # Direct-MD-only (N=12, T in [0.077, 0.095], ZERO TTS points) sensitivity check:
    T12_102 = lam * T_100[m12]
    y12 = ltau[m12]
    sc12, _, _, sig12 = eval_oza_sc(T12_102)
    f0_12 = sc12[0]**(-0.72) * (1.0 + 0.72 * sig12[0])
    fend_12 = sc12[-1]**(-0.72) * (1.0 + 0.72 * sig12[-1])
    rise12 = (fend_12 / f0_12 - 1.0) * 100.0
    dlog_arrh12 = EA12 * (1.0 / T_100[m12][-1] - 1.0 / T_100[m12][0]) / LN10
    exc12 = (lam * EA12 / f0_12) * (1.0 / (T12_102[-1] * sc12[-1]**0.72) - 1.0 / (T12_102[0] * sc12[0]**0.72)) / LN10 - dlog_arrh12
    X12_72 = 1.0 / (T12_102 * sc12**0.72)
    rms12_72 = float(np.sqrt(np.mean((y12 - np.polyval(np.polyfit(X12_72, y12, 1), X12_72))**2)))
    popt12, pcov12 = curve_fit(rfot_fn, T12_102, y12, p0=[-8.8, 1.25, 0.05])
    perr12 = np.sqrt(np.diag(pcov12))
    print(f"  Direct regression on all 16 gui22 points (T_102 = 1.02^4 * T_100):")
    print(f"    Free-slope RMS: Arrhenius (alpha=0) = {rms16:.4f} dec | RFOT(alpha=0.50) = {rms50:.4f} dec | RFOT(alpha=0.72) = {rms72:.4f} dec ({rms72/rms16:.2f}x worse)")
    print(f"    Free-alpha fit: alpha_eff = {popt[2]:.3f} +/- {perr[2]:.3f} (RMS = {rms_nl:.4f} dec; "
          f"{(0.72 - popt[2])/perr[2]:.1f} sigma below 0.72, {(0.50 - popt[2])/perr[2]:.1f} sigma below 0.50)")
    print(f"  Direct-MD-only check (N=12, T_100 in [0.077, 0.095], ZERO TTS points):")
    print(f"    Anchored RFOT(0.72): E_app rise = +{rise12:.2f}%, excess = +{exc12:.3f} dec | Free-slope RMS: Arrh={rms12:.4f} vs RFOT(.72)={rms12_72:.4f} | Free alpha_eff={popt12[2]:.3f} +/- {perr12[2]:.3f} ({(0.72-popt12[2])/perr12[2]:.1f} sigma below 0.72)")
    print("  [PASS] Consistent-state-point SSV3D confrontation & E_A uncertainty audit verified.")


# ==============================================================================
# PART 5: 2D CAVITY-OVERLAP / BULK / PTS SELF-CONSISTENCY AUDIT IN SSV2D
# ==============================================================================

def verify_ssv2d_static_audit():
    print("\n" + "=" * 78)
    print("PART 5: SSV2D STATIC CAVITY-OVERLAP, BULK & PTS SELF-CONSISTENCY AUDIT (d=2)")
    print("=" * 78)

    # 5A. Reproduce oza19 Fig. 4(b) 2-observable fit (neglecting Upsilon/T):
    sl_oza, _ = np.polyfit(SSV2D_STATIC["oza19_ln_xi"], SSV2D_STATIC["oza19_ln_sc"], 1)
    th_oza = float(2.0 + sl_oza)
    assert abs(th_oza - 1.12) < 0.01
    print(f"  Reproduced oza19 Fig. 4(b) (neglecting Upsilon/T): theta_oza19 = {th_oza:.4f} (pub: 1.12 +/- 0.02)")

    # 5B. Confirm algebraic co-derivation of Sigma and Upsilon from eps*(R=2), eps*(R=4) assuming theta=1
    #     (arXiv:2201.10183 Eqs. 11 and 12):
    T_g = SSV2D_STATIC["T_g22"]
    Ups = SSV2D_STATIC["Upsilon_g22"]
    dUps = SSV2D_STATIC["dUpsilon"]
    Sig = SSV2D_STATIC["Sigma_g22"]
    e4 = SSV2D_STATIC["eps4_over_T"]
    e2 = SSV2D_STATIC["eps2_over_T"]
    Sig_eq11 = 2.0 * e4 - e2
    Ups_eq12 = 2.0 * T_g * (e2 - e4)
    assert float(np.max(np.abs(Sig - Sig_eq11))) < 0.015
    assert float(np.max(np.abs(Ups - Ups_eq12))) < 0.002
    print("  Verified arXiv:2201.10183 Eqs. (11)-(12) co-derivation from same two cavity radii R=2,4 (theta=1):")
    print(f"    max |Sigma_plot - (2*e4 - e2)| = {np.max(np.abs(Sig - Sig_eq11)):.4f}; "
          f"max |Ups_plot - 2T(e2 - e4)| = {np.max(np.abs(Ups - Ups_eq12)):.5f}")

    # 5C. Calibrate frozen-boundary xi_PTS(T) from 2201.10183 Fig. 4(b) (caption anchors xi(0.182)=2, xi(0.052)=4):
    T_pts = SSV2D_STATIC["T_pts"]
    invxi_p = SSV2D_STATIC["invxi_plot"]
    f_p = interp1d(T_pts, invxi_p, kind="linear", fill_value="extrapolate")
    c_182 = float(f_p(0.182) / 0.50)
    c_052 = float(f_p(0.052) / 0.25)
    c_cal = 0.5 * (c_182 + c_052)
    assert abs(c_182 - c_052) / c_cal < 0.02
    xi_pts = c_cal / invxi_p
    f_lnxi = interp1d(np.log(T_pts), np.log(xi_pts), kind="linear", fill_value="extrapolate")
    xi_g = np.exp(f_lnxi(np.log(T_g)))
    eL_g = np.interp(T_g, SSV2D_STATIC["T_bulk"], SSV2D_STATIC["epsL_over_T"])

    # Power-law scaling of cavity-derived Upsilon(T) ~ T^gamma (unweighted & weighted by published dUpsilon):
    gamma4_u = float(np.polyfit(np.log(T_g[:4]), np.log(Ups[:4]), 1)[0])
    gamma5_u = float(np.polyfit(np.log(T_g), np.log(Ups), 1)[0])
    p4_w, cov4_w = np.polyfit(np.log(T_g[:4]), np.log(Ups[:4]), 1, w=Ups[:4]/dUps[:4], cov="unscaled")
    p5_w, cov5_w = np.polyfit(np.log(T_g), np.log(Ups), 1, w=Ups/dUps, cov="unscaled")
    print(f"  Cavity-derived Upsilon(T) ~ T^gamma (Eq. 12, theta=1):")
    print(f"    4 interior pts [0.070, 0.165]: gamma = {gamma4_u:.3f} (unweighted), {p4_w[0]:.3f} +/- {np.sqrt(cov4_w[0,0]):.3f} (weighted)")
    print(f"    All 5 pts      [0.070, 0.200]: gamma = {gamma5_u:.3f} (unweighted), {p5_w[0]:.3f} +/- {np.sqrt(cov5_w[0,0]):.3f} (weighted)")
    print(f"    => Upsilon(T)/T grows +{(Ups[0]/T_g[0])/(Ups[3]/T_g[3])*100 - 100:.1f}% (4pt) / +{(Ups[0]/T_g[0])/(Ups[4]/T_g[4])*100 - 100:.1f}% (5pt) on cooling.")

    # Test mosaic balance Eq. (1) of 2201.10183 using BOTH cavity Sigma (Eq. 11) and independent bulk Sigma_bulk = eps_L*/T (Eq. 5):
    rng = np.random.default_rng(2026)
    for label, slc in [("Interior 4 pts [0.070, 0.165]", slice(0, 4)), ("All 5 pts [0.070, 0.200]", slice(0, 5))]:
        print(f"  --- {label} ---")
        Ts, xis, Ss, Sbs, Us, dUs = T_g[slc], xi_g[slc], Sig[slc], eL_g[slc], Ups[slc], dUps[slc]
        for nm, X, mc_sig in [
            ("H1 : 1/Sigma_cav (neglect Ups/T)",     1.0 / Ss,       None),
            ("H1b: 1/Sigma_bulk (independent bulk)", 1.0 / Sbs,      None),
            ("H2 : 1/(T*Sigma_cav) (Ups=const)",     1.0 / (Ts*Ss),  None),
            ("H3 : Ups/(T*Sigma_cav) [Eqs. 11-12]",  Us / (Ts*Ss),   Ss),
            ("H3b: Ups/(T*Sigma_bulk) [bulk Sigma]", Us / (Ts*Sbs),  Sbs),
        ]:
            sl, _ = np.polyfit(np.log(X), np.log(xis), 1)
            th = float(2.0 - 1.0 / sl)
            c_opt = np.exp(np.mean(np.log(xis) - np.log(X)))
            rms1 = float(np.sqrt(np.mean(((c_opt * X - xis) / xis)**2)))
            r2 = float(np.corrcoef(np.log(X), np.log(xis))[0, 1]**2)
            if mc_sig is not None:
                ths = []
                for _ in range(4000):
                    Um = Us + rng.normal(0.0, dUs)
                    sl_m = float(np.polyfit(np.log(Um / (Ts * mc_sig)), np.log(xis), 1)[0])
                    ths.append(2.0 - 1.0 / sl_m)
                err_th = float(np.std(ths))
                print(f"    {nm:38s}: theta={th:+6.3f} +/- {err_th:.3f} (R2={r2:.4f}), theta=1 relRMS={rms1*100:5.2f}%")
                assert th < 0.15 and rms1 > 0.15
            else:
                print(f"    {nm:38s}: theta={th:+6.3f}          (R2={r2:.4f}), theta=1 relRMS={rms1*100:5.2f}%")
                if nm.startswith("H1"):
                    assert 0.75 < th < 0.95 and rms1 < 0.05

    # 5D. Joint self-consistency sweep over assumed theta in Eqs. (11)-(12), bulk eps*_L/T, and xi_PTS:
    print("  Joint self-consistency sweep over assumed theta in Eqs. (11)-(12), bulk eps*_L/T & xi_PTS:")
    min_joint = 1e9
    for th in [0.0, 0.25, 0.50, 0.75, 1.00, 1.25]:
        f = 2.0**(2.0 - th)
        Sig_th = (f * e4 - e2) / (f - 1.0)
        Ups_over_T = (4.0**(2.0 - th) / (2.0 * (f - 1.0))) * (e2 - e4)
        X_th = Ups_over_T / Sig_th
        rms_bulk = float(np.sqrt(np.mean(((Sig_th - eL_g) / eL_g)**2)))
        sl4 = float(np.polyfit(np.log(X_th[:4]), np.log(xi_g[:4]), 1)[0])
        th_pts4 = float(2.0 - 1.0 / sl4)
        sl5 = float(np.polyfit(np.log(X_th), np.log(xi_g), 1)[0])
        th_pts5 = float(2.0 - 1.0 / sl5)
        gap = abs(th - th_pts4)
        min_joint = min(min_joint, max(rms_bulk, gap / 5.0))
        print(f"    theta={th:4.2f} => bulk Sigma RMS={rms_bulk*100:5.1f}% | theta_PTS(4pt)={th_pts4:+6.3f}, (5pt)={th_pts5:+6.3f} | |th-th_PTS|={gap:.3f}")
    assert min_joint > 0.05
    print("  [PASS] No single constant theta simultaneously reconciles cavity Eqs. (11)-(12), bulk eps*_L/T, and xi_PTS.")


def verify_system_inventory():
    systems = (
        ["poly-IPL10"]
        + [m[0] for m in OZA19_SWAP_MODELS]
        + list(MOL10_DATA.keys())
    )
    assert len(systems) == 15, f"Expected 15 analyzed systems, got {len(systems)}"
    print("\n" + "=" * 78)
    print(f"ANALYZED SYSTEM INVENTORY ({len(systems)} glass-forming systems):")
    print("  " + ", ".join(systems))
    print("=" * 78)


if __name__ == "__main__":
    t0 = time.perf_counter()
    verify_analytical_identities()
    verify_poly_ipl10()
    verify_rfot_consistency_and_drift()
    verify_ssv3d_consistent_state_point()
    verify_ssv2d_static_audit()
    verify_system_inventory()
    dt = time.perf_counter() - t0
    print(f"\nALL VERIFICATION CHECKS PASSED in {dt:.2f} s.")
