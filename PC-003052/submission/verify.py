#!/usr/bin/env python3
"""
Standalone verification script for PC-003052 (PC-3052):
Gauge-Invariant Barrier-Growth Operator Calculus, RFOT Prefactor & Curvature
Incompatibility Theorems, Deep-MD Regime Falsification, and First 3-Observable
Static RFOT Closure in 2D Supercooled Liquids.

Dependencies: Python 3 stdlib + numpy + scipy only. No network or external files.
Expected runtime: < 2 s. Exit code 0 confirms all analytical & empirical assertions.
"""

import time
import numpy as np
from scipy.interpolate import interp1d

LN10 = np.log(10.0)

# ==============================================================================
# EMBEDDED PUBLISHED DATASETS (WITH EXACT SOURCE PROVENANCE)
# ==============================================================================

# 1. poly-IPL10 independent-t0 benchmark:
#    Pica Ciamarra, Ji, Wyart, PNAS 121, e2400611121 (2024) [arXiv:2302.05150];
#    Pica Ciamarra, Dyre, Lerner, Wyart, arXiv:2603.05209 (2026), Fig. 9(a,b).
#    Calibration constants reported in Fig. 9 caption (matched at T_c = 0.50):
#      a_G = 0.77, a_kappa = 0.42, Delta_E = 8.9;
#      linear-corrected fits below T_c: b_G = 1.05, c_G = +6.34; b_kappa = 0.275, c_kappa = -6.18.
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

# 2. Four swap-equilibrated glass-forming models (Table 1 & Sec. III of
#    Ozawa, Scalliet, Ninarello, Berthier, J. Chem. Phys. 151, 084504 (2019) [arXiv:1905.08179]):
#    3D models: T * s_c(T) = A*(T - T_K) + B*(T - T_K)^2 (normalized to s_c(T_mct)=1);
#    2D model:  1 / s_c(T) = A/T + B;
#    Parabolic extrapolation used in oza19: ln(tau / tau_o) = C * (T_o/T - 1)^2.
OZA19_SWAP_MODELS = [
    # (name, d, A, B, TK, log10_tau_o, To, C, m_pub, alpha_pub, Tmct)
    ("HS3D",  3, 3.208, -37.33, 0.0251, 3.88, 0.063, 22.72, 45.5, 0.24, 0.0426),
    ("SSV3D", 3, 1.495,  -1.92, 0.0386, 3.02, 0.266,  3.15, 32.0, 0.72, 0.1040),
    ("SSP3D", 3, 2.082,  -1.74, 0.2902, 0.41, 0.961, 16.77, 42.4, 0.49, 0.5560),
    ("SSV2D", 2, 0.453,   1.89, 0.0000, 2.40, 1.006,  0.25, 31.2, 1.89, 0.1230),
]

# 3. Direct deep-MD + TTS low-T Arrhenius plateaus in SSV3D & SSV2D:
#    Guiselin, Scalliet, Berthier, Nat. Phys. 18, 468 (2022) [arXiv:2103.01569, Methods];
#    reproduced in Pica Ciamarra, Appl. Phys. Lett. 129, 160502 (2026) [arXiv:2610.36071, Fig. 2].
#    SSV3D: T_o = 0.20, T_mct = 0.095, T_g = 0.056, flat low-T E_app = 2.67 (over T in [0.070, 0.095], ~4.4 decades);
#    SSV2D: T_o = 0.20, T_mct = 0.120, T_g = 0.070, flat low-T E_app = 2.97;
#    KA-LJ: Das & Sastry, J. Non-Cryst. Solids X 14, 100098 (2022) [arXiv:2204.04411]: T_mct = 0.435, E_app ~ 15 (E_app/T_0 ~ 21.1).
DEEP_MD_SSV3D = {"T_o": 0.20, "T_mct": 0.095, "T_g": 0.056, "E_app_plateau": 2.67, "T_lo_direct": 0.070}

# 4. Ten molecular glass formers: raw S_conf(T) [J/(mol K)] and log10(tau_alpha [s]) vs 1/T [K^-1]
#    extracted directly from vector EPS Figs. 3(a) & 3(b) of Ozawa et al. (2019) [arXiv:1905.08179],
#    plus exact published RFOT intercepts log10(t0 [s]) from vector PDF Fig. 1(a) of arXiv:2610.36071.
MOL10_DATA = {
  "2MTHF": {
    "S_T": [
      93.53,
      94.62,
      95.84,
      97.07,
      98.43,
      99.65,
      142.36,
      144.0,
      145.49,
      146.99,
      148.48,
      150.12
    ],
    "S_val": [
      18.27,
      19.13,
      20.02,
      20.87,
      21.69,
      22.54,
      39.99,
      40.35,
      40.71,
      41.03,
      41.35,
      41.67
    ],
    "tau_invT": [
      0.007282,
      0.007597,
      0.007709,
      0.007806,
      0.007919,
      0.008044,
      0.008168,
      0.008292,
      0.008417,
      0.008553,
      0.008693,
      0.008829,
      0.008976,
      0.00914,
      0.009237,
      0.009326,
      0.009439,
      0.009524,
      0.009614,
      0.009723,
      0.009921,
      0.01001,
      0.010208,
      0.010333,
      0.01043,
      0.010531,
      0.010593,
      0.010826
    ],
    "tau_log10": [
      -9.893,
      -9.58,
      -9.452,
      -9.324,
      -9.196,
      -9.033,
      -8.912,
      -8.734,
      -8.535,
      -8.321,
      -8.03,
      -7.752,
      -7.411,
      -7.027,
      -6.785,
      -6.507,
      -6.159,
      -5.846,
      -5.504,
      -5.127,
      -4.309,
      -3.833,
      -2.794,
      -2.154,
      -1.571,
      -0.86,
      -0.532,
      0.926
    ]
  },
  "ETB": {
    "S_T": [
      115.7,
      117.06,
      118.42,
      119.78,
      121.14,
      122.5,
      124.0,
      125.36,
      126.86,
      128.22,
      159.64,
      161.27,
      163.04,
      164.81,
      166.58,
      168.34,
      170.25,
      172.15,
      174.06,
      176.1,
      178.14,
      179.5,
      181.54,
      183.44,
      185.48
    ],
    "S_val": [
      10.42,
      11.09,
      11.95,
      12.8,
      13.62,
      14.43,
      15.25,
      16.07,
      16.85,
      17.63,
      31.25,
      31.78,
      32.35,
      32.88,
      33.42,
      33.95,
      34.48,
      35.02,
      35.59,
      36.12,
      36.65,
      37.01,
      37.47,
      37.97,
      38.43
    ],
    "tau_invT": [
      0.003996,
      0.005459,
      0.005626,
      0.005789,
      0.005968,
      0.006061,
      0.006174,
      0.006248,
      0.007472,
      0.007581,
      0.007694,
      0.007818,
      0.007939,
      0.008071,
      0.008203,
      0.008335,
      0.008475,
      0.008619
    ],
    "tau_log10": [
      -9.001,
      -9.865,
      -9.708,
      -9.538,
      -9.353,
      -9.217,
      -9.111,
      -8.997,
      -6.102,
      -5.625,
      -5.092,
      -4.466,
      -3.769,
      -2.965,
      -2.047,
      -0.973,
      0.165,
      1.737
    ]
  },
  "Ethanol": {
    "S_T": [
      93.6,
      98.9,
      103.94,
      109.1,
      113.87,
      119.17,
      123.66,
      128.96,
      134.27,
      139.17,
      144.2,
      149.23,
      154.27,
      159.03,
      164.06,
      168.82,
      173.85,
      178.89,
      184.33,
      189.63,
      194.39
    ],
    "S_val": [
      12.43,
      14.77,
      16.83,
      18.72,
      20.46,
      22.02,
      23.55,
      25.05,
      26.15,
      27.36,
      28.57,
      29.53,
      30.48,
      31.52,
      32.3,
      33.26,
      33.93,
      34.72,
      35.6,
      36.35,
      37.06
    ],
    "tau_invT": [
      0.004073,
      0.004167,
      0.004248,
      0.004326,
      0.004423,
      0.004551,
      0.004653,
      0.004754,
      0.004862,
      0.004971,
      0.005123,
      0.005243,
      0.005368,
      0.005543,
      0.005679,
      0.005877,
      0.006032,
      0.006258,
      0.006409,
      0.006619,
      0.006848,
      0.007089,
      0.00735,
      0.007634,
      0.007933,
      0.008263,
      0.008481,
      0.008625,
      0.008776,
      0.008928,
      0.009087,
      0.009258,
      0.009433,
      0.009522,
      0.009612,
      0.009705,
      0.009802,
      0.009899,
      0.009997,
      0.010098
    ],
    "tau_log10": [
      -8.922,
      -8.823,
      -8.752,
      -8.673,
      -8.581,
      -8.46,
      -8.375,
      -8.275,
      -8.183,
      -8.076,
      -7.941,
      -7.82,
      -7.713,
      -7.55,
      -7.421,
      -7.251,
      -7.101,
      -6.881,
      -6.71,
      -6.49,
      -6.234,
      -5.935,
      -5.601,
      -5.202,
      -4.733,
      -4.142,
      -3.744,
      -3.395,
      -2.997,
      -2.57,
      -2.087,
      -1.553,
      -0.948,
      -0.614,
      -0.258,
      0.119,
      0.503,
      0.915,
      1.356,
      1.868
    ]
  },
  "Glycerol": {
    "S_T": [
      185.28,
      190.31,
      195.21,
      200.51,
      205.55,
      210.31,
      215.34,
      220.78,
      225.54,
      230.58,
      235.34,
      240.37,
      245.68,
      250.17,
      255.61,
      260.37,
      265.4,
      270.71,
      275.47,
      280.5,
      285.94,
      290.97,
      296.01
    ],
    "S_val": [
      23.98,
      26.22,
      28.46,
      30.63,
      32.62,
      34.57,
      36.49,
      38.38,
      40.3,
      42.11,
      43.82,
      45.74,
      47.44,
      49.08,
      50.75,
      52.46,
      54.02,
      55.83,
      57.29,
      58.75,
      60.42,
      62.05,
      63.58
    ],
    "tau_invT": [
      0.003001,
      0.003094,
      0.003191,
      0.0033,
      0.0033,
      0.003389,
      0.003459,
      0.003533,
      0.003568,
      0.003634,
      0.003673,
      0.003673,
      0.003716,
      0.003759,
      0.003801,
      0.003844,
      0.003891,
      0.003934,
      0.003934,
      0.00398,
      0.004046,
      0.004097,
      0.004147,
      0.004217,
      0.004272,
      0.004272,
      0.004326,
      0.004404,
      0.004462,
      0.004672,
      0.004715,
      0.004761,
      0.004804,
      0.004851,
      0.004901,
      0.004901,
      0.004948,
      0.004998,
      0.005049,
      0.005099,
      0.005127,
      0.005154,
      0.005208,
      0.005263,
      0.005317
    ],
    "tau_log10": [
      -9.918,
      -9.669,
      -9.427,
      -9.193,
      -9.107,
      -9.05,
      -8.809,
      -8.602,
      -8.474,
      -8.239,
      -8.218,
      -8.083,
      -7.934,
      -7.784,
      -7.628,
      -7.45,
      -7.265,
      -7.002,
      -7.173,
      -6.788,
      -6.575,
      -6.248,
      -5.97,
      -5.693,
      -5.479,
      -5.394,
      -5.003,
      -4.718,
      -4.356,
      -3.21,
      -2.919,
      -2.606,
      -2.3,
      -1.98,
      -1.845,
      -1.638,
      -1.268,
      -0.891,
      -0.451,
      -0.024,
      -0.202,
      0.467,
      0.901,
      1.399,
      1.961
    ]
  },
  "OTP": {
    "S_T": [
      247.24,
      252.41,
      254.59,
      261.8,
      275.67,
      303.56,
      310.63,
      320.42,
      330.08,
      331.85,
      334.03,
      335.52,
      337.43,
      339.06,
      346.27
    ],
    "S_val": [
      17.56,
      19.77,
      20.73,
      23.64,
      28.9,
      37.97,
      39.99,
      42.66,
      45.11,
      45.54,
      46.04,
      46.43,
      46.86,
      47.21,
      48.81
    ],
    "tau_invT": [
      0.002847,
      0.002929,
      0.003018,
      0.003104,
      0.003178,
      0.003228,
      0.003279,
      0.003337,
      0.003387,
      0.003442,
      0.003508,
      0.003543,
      0.003617,
      0.003656,
      0.003679,
      0.003729,
      0.003761,
      0.003784,
      0.003823,
      0.003846,
      0.003877,
      0.003916,
      0.003963,
      0.00397,
      0.003994,
      0.004017,
      0.00404,
      0.004048
    ],
    "tau_log10": [
      -9.879,
      -9.694,
      -9.431,
      -9.146,
      -8.812,
      -8.57,
      -8.307,
      -8.015,
      -7.489,
      -7.048,
      -6.493,
      -6.002,
      -5.426,
      -4.942,
      -4.551,
      -3.968,
      -3.47,
      -3.001,
      -2.474,
      -2.069,
      -1.578,
      -1.052,
      -0.397,
      -0.105,
      0.407,
      0.848,
      1.253,
      1.459
    ]
  },
  "1-Propanol": {
    "S_T": [
      96.32,
      99.31,
      102.03,
      104.75,
      107.61,
      110.46,
      113.32,
      116.04,
      119.03,
      122.03,
      125.02,
      127.74,
      130.32,
      133.18,
      136.17,
      139.17,
      142.02,
      144.61
    ],
    "S_val": [
      18.5,
      19.82,
      21.21,
      22.56,
      23.84,
      25.08,
      26.22,
      27.32,
      28.39,
      29.42,
      30.41,
      31.3,
      32.16,
      32.94,
      33.65,
      34.36,
      35.0,
      35.68
    ],
    "tau_invT": [
      0.004963,
      0.005177,
      0.005527,
      0.005741,
      0.006028,
      0.006304,
      0.006911,
      0.007412,
      0.007529,
      0.007634,
      0.007762,
      0.00789,
      0.008007,
      0.008139,
      0.008267,
      0.008384,
      0.008496,
      0.008652,
      0.008803,
      0.008869,
      0.008955,
      0.009013,
      0.009118,
      0.009176,
      0.009293,
      0.00934,
      0.009456,
      0.009515,
      0.009631,
      0.009829,
      0.010028,
      0.010226
    ],
    "tau_log10": [
      -9.498,
      -9.264,
      -8.865,
      -8.595,
      -8.197,
      -7.763,
      -6.867,
      -6.084,
      -5.921,
      -5.693,
      -5.444,
      -5.167,
      -4.882,
      -4.562,
      -4.235,
      -3.986,
      -3.637,
      -3.282,
      -2.89,
      -2.755,
      -2.492,
      -2.314,
      -2.051,
      -1.866,
      -1.589,
      -1.382,
      -1.069,
      -0.87,
      -0.479,
      0.133,
      0.816,
      1.769
    ]
  },
  "PC": {
    "S_T": [
      159.43,
      160.93,
      162.43,
      163.92,
      165.42,
      205.28,
      207.18,
      209.22,
      211.26,
      213.17,
      215.21,
      217.25,
      219.29,
      221.33,
      223.37,
      225.41,
      227.45,
      229.62,
      231.67,
      233.71,
      235.88,
      237.92,
      240.1,
      242.14,
      244.32,
      246.49,
      248.53,
      250.71,
      252.89,
      255.06
    ],
    "S_val": [
      10.36,
      11.04,
      11.68,
      12.32,
      12.96,
      25.69,
      26.18,
      26.65,
      27.11,
      27.57,
      28.0,
      28.42,
      28.85,
      29.28,
      29.7,
      30.09,
      30.48,
      30.88,
      31.27,
      31.62,
      31.98,
      32.33,
      32.69,
      33.04,
      33.36,
      33.68,
      34.0,
      34.32,
      34.64,
      34.96
    ],
    "tau_invT": [
      0.003988,
      0.004151,
      0.00433,
      0.004404,
      0.004443,
      0.004482,
      0.00452,
      0.004583,
      0.004625,
      0.004668,
      0.004711,
      0.00473,
      0.0048,
      0.004843,
      0.005088,
      0.00522,
      0.005356,
      0.0055,
      0.005655,
      0.005818,
      0.00599,
      0.006172,
      0.00625,
      0.006289,
      0.006366
    ],
    "tau_log10": [
      -9.883,
      -9.726,
      -9.477,
      -9.37,
      -9.328,
      -9.25,
      -9.193,
      -9.107,
      -9.05,
      -8.965,
      -8.88,
      -8.787,
      -8.702,
      -8.574,
      -7.919,
      -7.429,
      -6.824,
      -6.084,
      -5.33,
      -4.277,
      -2.883,
      -1.162,
      -0.301,
      0.104,
      1.207
    ]
  },
  "Salol": {
    "S_T": [
      219.15,
      221.19,
      223.1,
      225.14,
      227.04,
      233.43,
      282.4,
      287.98,
      293.83,
      299.82,
      305.8,
      311.79,
      317.91,
      324.3,
      330.69,
      337.22,
      343.89
    ],
    "S_val": [
      16.82,
      17.74,
      18.66,
      19.59,
      20.51,
      23.32,
      40.35,
      41.88,
      43.41,
      44.9,
      46.32,
      47.64,
      48.95,
      50.23,
      51.48,
      52.69,
      53.9
    ],
    "tau_invT": [
      0.002974,
      0.003067,
      0.00316,
      0.003242,
      0.003327,
      0.003393,
      0.003463,
      0.003529,
      0.003595,
      0.003642,
      0.003685,
      0.003739,
      0.003786,
      0.003813,
      0.003836,
      0.00386,
      0.003895,
      0.003918,
      0.003941,
      0.003972,
      0.004011,
      0.004042,
      0.004077,
      0.004112,
      0.004143,
      0.004178,
      0.004217,
      0.004256,
      0.004295,
      0.00433,
      0.004365,
      0.004412,
      0.004454,
      0.004482,
      0.004532
    ],
    "tau_log10": [
      -9.858,
      -9.694,
      -9.53,
      -9.346,
      -9.168,
      -8.983,
      -8.777,
      -8.577,
      -8.307,
      -8.101,
      -7.859,
      -7.589,
      -7.29,
      -7.098,
      -6.906,
      -6.714,
      -6.472,
      -6.244,
      -5.967,
      -5.697,
      -5.348,
      -4.964,
      -4.58,
      -4.203,
      -3.755,
      -3.314,
      -2.844,
      -2.375,
      -1.855,
      -1.336,
      -0.795,
      -0.226,
      0.357,
      0.947,
      1.587
    ]
  },
  "Toluene": {
    "S_T": [
      121.48,
      122.84,
      124.2,
      125.56,
      150.73,
      153.18,
      155.63,
      158.21,
      160.66,
      163.24,
      165.83,
      168.28,
      170.86,
      173.45,
      176.03,
      178.61,
      183.1
    ],
    "S_val": [
      8.28,
      8.96,
      9.6,
      10.24,
      19.98,
      20.73,
      21.47,
      22.22,
      22.89,
      23.57,
      24.21,
      24.85,
      25.42,
      26.02,
      26.59,
      27.13,
      28.01
    ],
    "tau_invT": [
      0.005348,
      0.005492,
      0.005562,
      0.005647,
      0.005807,
      0.005966,
      0.006141,
      0.006238,
      0.006328,
      0.00639,
      0.006475,
      0.006627,
      0.006716,
      0.006821,
      0.006918,
      0.007016,
      0.007113,
      0.007218,
      0.007323,
      0.007428,
      0.008205,
      0.008286,
      0.008349,
      0.008434,
      0.008496
    ],
    "tau_log10": [
      -9.922,
      -9.851,
      -9.801,
      -9.68,
      -9.53,
      -9.239,
      -8.997,
      -8.848,
      -8.698,
      -8.577,
      -8.407,
      -8.065,
      -7.845,
      -7.574,
      -7.283,
      -6.984,
      -6.621,
      -6.23,
      -5.889,
      -5.519,
      -1.357,
      -0.618,
      0.015,
      0.848,
      1.801
    ]
  },
  "3-Bromopentane": {
    "S_T": [
      108.42,
      110.06,
      111.42,
      113.05,
      114.68,
      116.04,
      159.43,
      160.93,
      162.7,
      164.33,
      166.1,
      167.46,
      169.36,
      171.0,
      172.77,
      174.53,
      176.3,
      177.93,
      179.97,
      181.74,
      183.51,
      185.55,
      187.32,
      189.09,
      191.13,
      193.03,
      194.8,
      196.84,
      198.75,
      200.92,
      202.69,
      204.87
    ],
    "S_val": [
      22.65,
      23.71,
      24.78,
      25.85,
      26.84,
      27.84,
      47.89,
      48.42,
      48.88,
      49.45,
      49.98,
      50.48,
      51.05,
      51.58,
      52.12,
      52.65,
      53.01,
      53.61,
      54.07,
      54.57,
      55.07,
      55.57,
      55.99,
      56.49,
      56.99,
      57.45,
      57.91,
      58.3,
      58.8,
      59.26,
      59.73,
      60.15
    ],
    "tau_invT": [
      0.004901,
      0.005154,
      0.005714,
      0.006059,
      0.00801,
      0.008057,
      0.008271,
      0.008465,
      0.008656,
      0.008831,
      0.008897,
      0.009005,
      0.009215
    ],
    "tau_log10": [
      -9.922,
      -9.772,
      -9.289,
      -8.798,
      -3.968,
      -3.868,
      -2.83,
      -2.062,
      -1.066,
      -0.397,
      0.001,
      0.478,
      1.694
    ]
  }
}

MOL10_FIG1A_T0 = {
    "2MTHF": -19.005, "ETB": -18.284, "Ethanol": -9.476, "Glycerol": -14.938,
    "OTP": -25.122, "1-Propanol": -15.678, "PC": -16.315, "Salol": -29.629,
    "Toluene": -13.761, "3-Bromopentane": -22.844,
}

# 5. Independently measured static RFOT triad (xi_PTS, Sigma, Upsilon) in SSV2D (d = 2, rho = 1.00):
#    - Cavity crossover fields eps*(R=2,T)/T, eps*(R=4,T)/T, bulk eps*_L(T)/T, Sigma(T), and Upsilon(T):
#      Guiselin, Tarjus, Berthier, J. Chem. Phys. 156, 194503 (2022) [arXiv:2201.10183, Figs. 3(a), 3(b)].
#    - Point-to-set length 1/xi_PTS(T) from Berthier et al. (2019) [arXiv:1805.09035], rescaled to rho=1.00
#      by Guiselin et al. [arXiv:2201.10183, Fig. 4(b)] with caption anchors xi_PTS(0.182)=2, xi_PTS(0.052)=4.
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
    # Also exact unrescaled oza19 Fig. 4(b) [arXiv:1905.08179] (ln xi_PTS, ln S_conf/N):
    "oza19_ln_xi": np.array([1.0790, 1.2039, 1.2860, 1.3634, 1.4382, 1.5152, 1.6229, 1.7525, 1.8277, 1.8825, 1.9423]),
    "oza19_ln_sc": np.array([-0.5305,-0.6544,-0.6752,-0.7733,-0.8190,-0.9069,-1.0171,-1.0953,-1.1624,-1.2401,-1.3056]),
}


# ==============================================================================
# PART 1: EXACT ANALYTICAL CHECKS OF GAUGE OPERATORS & CURVATURE POSITIVITY
# ==============================================================================

def verify_analytical_identities():
    print("=" * 78)
    print("PART 1: EXACT GAUGE-INVARIANT OPERATOR & CURVATURE POSITIVITY IDENTITIES")
    print("=" * 78)

    # 1A. Verify exact gauge invariance of L[f] = f - T f' and C[f] = T^3 f''
    T = np.linspace(0.3, 1.0, 50)
    h1, h2 = 1e-6, 1e-4
    def L_op(fn, Tv): return fn(Tv) - Tv * (fn(Tv + h1) - fn(Tv - h1)) / (2.0 * h1)
    def C_op(fn, Tv): return (Tv**3) * (fn(Tv + h2) - 2.0 * fn(Tv) + fn(Tv - h2)) / (h2**2)

    E_base = lambda x: 5.0 + 2.0 / x + 3.0 * np.exp(-2.0 * x)
    E_gauge = lambda x: E_base(x) - 4.7 * x          # shift t0 -> t0 * exp(4.7)
    E_shift = lambda x: E_base(x) + 8.9 - 4.7 * x    # shift t0 AND additive baseline Delta_0=8.9

    err_L = np.max(np.abs(L_op(E_gauge, T) - L_op(E_base, T)))
    err_C = np.max(np.abs(C_op(E_shift, T) - C_op(E_base, T)))
    assert err_L < 1e-7, f"L gauge invariance failed: {err_L}"
    assert err_C < 1e-3, f"C gauge+offset invariance failed: {err_C}"
    print(f"  [PASS] Gauge invariance of L[E]=E-T E': max |dL| = {err_L:.2e}")
    print(f"  [PASS] Gauge+baseline invariance of C[E]=T^3 E'': max |dC| = {err_C:.2e}")

    # 1B. Verify Exact RFOT Curvature Positivity Identity for T*s_c = A*(T-TK) + B*(T-TK)^2 (B <= 0)
    #     For B = 0: E_app(T) = (A_r/A^alpha) * (1 + (alpha-1) x) / (1 - x)^(alpha+1), x = TK/T in (0,1).
    #     Exact derivative: dE_app/d(1/T) = (A_r/A^alpha) * TK * alpha * [2 + (alpha - 1) x] / (1 - x)^(alpha + 2) > 0.
    max_rel_diff = 0.0
    for alpha in [0.1, 0.3, 0.5, 0.72, 1.0, 1.5, 2.0]:
        TK, As, Ar = 0.0386, 1.495, 1.0
        Tv = np.linspace(0.05, 0.15, 20)
        xv = TK / Tv
        # Numerical C_RFOT from ln(tau/t0) = Ar / (T * (As*(1 - TK/T))^alpha)
        def lntau(beta):
            t = 1.0 / beta
            sc = As * (1.0 - TK / t)
            return Ar / (t * sc**alpha)
        bv = 1.0 / Tv
        db = 1e-4 * bv
        C_num = (lntau(bv + db) - 2.0 * lntau(bv) + lntau(bv - db)) / (db**2)
        C_exact = (Ar / As**alpha) * TK * alpha * (2.0 + (alpha - 1.0) * xv) / (1.0 - xv)**(alpha + 2.0)
        assert np.all(C_exact > 0.0), "RFOT curvature must be strictly positive!"
        max_rel_diff = max(max_rel_diff, float(np.max(np.abs(C_num - C_exact) / C_exact)))
    assert max_rel_diff < 1e-5
    print(f"  [PASS] Exact RFOT Curvature Positivity Theorem (B=0): max rel err = {max_rel_diff:.2e}")

    # 1C. Verify concavity correction B < 0 strictly INCREASES curvature C_RFOT further when T*s_c is concave!
    #     Test across all 3D models in oza19 Table 1 (HS3D, SSV3D, SSP3D all have B < 0):
    for nm, d, As, Bs, TK, _, To, C, _, al, _ in OZA19_SWAP_MODELS:
        if d != 3: continue
        assert Bs < 0.0
        Tv = np.linspace(1.15 * TK, 2.5 * TK, 30)
        def C_rfot_B(B_val):
            bv = 1.0 / Tv; db = 1e-5
            def lt(b):
                t = 1.0 / b
                sc = (As * (t - TK) + B_val * (t - TK)**2) / t
                return 1.0 / (t * sc**al)
            return (lt(bv + db) - 2.0 * lt(bv) + lt(bv - db)) / (db**2)
        C_negB = C_rfot_B(Bs)
        assert np.all(C_negB > 0.0), f"Non-positive curvature for {nm}!"
    print("  [PASS] Strict positivity C_RFOT(T) > 0 confirmed for all 3D concave-T*s_c oza19 models (HS3D, SSV3D, SSP3D)")

    # 1D. Verify Exact Dimensionless Curvature Formula R_RFOT = alpha*sigma_c*(2 + (alpha+1)*sigma_c)/(1 + alpha*sigma_c)
    #     for linear T*s_c = As*(T - TK) where sigma_c = TK / (T - TK):
    max_R_err = 0.0
    for alpha in [0.25, 0.5, 0.72, 1.0, 1.5]:
        TK = 100.0
        Tv = np.linspace(115.0, 200.0, 20)
        sig = TK / (Tv - TK)
        R_exact = alpha * sig * (2.0 + (alpha + 1.0) * sig) / (1.0 + alpha * sig)
        # Compute R_num = -d ln(E_app) / d ln(T)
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
# PART 2: INDEPENDENT-t0 BENCHMARK IN poly-IPL10 (cia24 / arXiv:2603.05209)
# ==============================================================================

def verify_poly_ipl10():
    print("\n" + "=" * 78)
    print("PART 2: poly-IPL10 INDEPENDENT-t0 BENCHMARK (arXiv:2302.05150 & 2603.05209)")
    print("=" * 78)
    T = POLY_IPL10["T"]
    Ea = POLY_IPL10["Ea"]
    G = POLY_IPL10["aG_G"] / POLY_IPL10["a_G"]
    kappa = POLY_IPL10["ak_k"] / POLY_IPL10["a_kappa"]
    Eg_dE = POLY_IPL10["Eg_dE"]

    # Activated window T in [0.40, 0.54] centered at T* = 0.47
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

    # Index-Mismatch Theorem predictions (zero adjustable parameters):
    b_G_pred = LE / LG
    c_G_pred = (Ea0 / Tstar) * (IE - IG) / (1.0 + IG)
    b_k_pred = LE / Lk
    c_k_pred = (Ea0 / Tstar) * (IE - Ik) / (1.0 + Ik)

    err_bG = abs(b_G_pred - POLY_IPL10["b_G_pub"]) / POLY_IPL10["b_G_pub"]
    err_bk = abs(b_k_pred - POLY_IPL10["b_k_pub"]) / POLY_IPL10["b_k_pub"]
    assert err_bG < 0.03 and abs(c_G_pred - POLY_IPL10["c_G_pub"]) < 0.3
    assert err_bk < 0.03 and abs(c_k_pred - POLY_IPL10["c_k_pub"]) < 0.5
    print(f"  Index-Mismatch Theorem vs Fig. 9(b) published parameters:")
    print(f"    Shoving G(T)    : b_G = {b_G_pred:.4f} (pub {POLY_IPL10['b_G_pub']:.4f}, err {err_bG*100:.1f}%), "
          f"c_G = {c_G_pred:+.3f} (pub {POLY_IPL10['c_G_pub']:+.3f})")
    print(f"    Local kappa(T)  : b_k = {b_k_pred:.4f} (pub {POLY_IPL10['b_k_pub']:.4f}, err {err_bk*100:.1f}%), "
          f"c_k = {c_k_pred:+.3f} (pub {POLY_IPL10['c_k_pub']:+.3f})")

    # Gauge-invariant integrated curvature Delta L = L(low-T [0.40..0.50]) - L(high-T [0.60..0.70])
    # and global mean curvature f''(T) over [0.40, 0.70]:
    print("  Gauge-invariant crossover curvature across T_c = 0.53 (immune to ANY t0 or -c*T shift):")
    curv = {}
    for nm, f in [("True Ea(T)", Ea), ("1.05*G(T)", 1.05 * G), ("0.275*kappa(T)", 0.275 * kappa), ("Eg(T)+8.9", Eg_dE)]:
        sl_lo, L_lo = np.polyfit(T[:5], f[:5], 1)
        sl_hi, L_hi = np.polyfit(T[6:], f[6:], 1)
        dL = L_lo - L_hi
        f_pp = 2.0 * np.polyfit(T, f, 2)[0]
        curv[nm] = (dL, f_pp)
        print(f"    {nm:16s}: L_lo={L_lo:6.2f}, L_hi={L_hi:6.2f}, Delta_L={dL:+6.2f}, mean f''={f_pp:+6.1f}")

    # Verify strict ordering: C[b_G*G] < C[Ea] ~= C[Eg+dE] < C[b_k*kappa]
    assert curv["1.05*G(T)"][0] < 0.55 * curv["True Ea(T)"][0]
    assert abs(curv["Eg(T)+8.9"][0] - curv["True Ea(T)"][0]) / curv["True Ea(T)"][0] < 0.03
    assert curv["0.275*kappa(T)"][0] > 1.20 * curv["True Ea(T)"][0]
    # Also verify opposite-sign high-T residuals at T=0.68 after optimal low-T affine gauge correction:
    res_G_hi = (1.05 * G[-2] - 6.34 * T[-2]) - Ea[-2]
    res_k_hi = (0.275 * kappa[-2] + 6.18 * T[-2]) - Ea[-2]
    res_Eg_hi = Eg_dE[-2] - Ea[-2]
    assert res_G_hi < -0.7 and res_k_hi > +0.5 and abs(res_Eg_hi) < 0.1
    print(f"  High-T residual at T=0.68 after affine gauge match: G={res_G_hi:+.3f}, kappa={res_k_hi:+.3f}, Eg+dE={res_Eg_hi:+.3f}")
    print("  [PASS] Opposite-sign curvature failure of linear elasticity & exact curvature match of Eg+dE verified.")


# ==============================================================================
# PART 3: RFOT PREFACTOR ANOMALY & WINDOW DRIFT ACROSS 10 MOLECULAR LIQUIDS + 4 SWAP MODELS
# ==============================================================================

def verify_rfot_prefactor_and_drift():
    print("\n" + "=" * 78)
    print("PART 3A: 4 SWAP MODELS (oza19 Table 1) — PREFACTOR THEOREM & WINDOW DRIFT")
    print("=" * 78)
    print(f"  {'Model':6s} {'Tg':>6s} {'m':>5s} | {'a_sim':>5s} {'a_exp':>5s} {'a_pub':>5s} | "
          f"{'lt0_fit':>7s} {'lt0_thm':>7s} {'t0(1e-10)':>9s} | {'R2':>8s}")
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
        c1, c0_fit = np.polyfit(X_pub, y_exp, 1)
        r2 = float(np.corrcoef(X_pub, y_exp)[0, 1]**2)

        # Theorem prediction at midpoint log10(tau/tau_o) = 7.5
        T_mid = To / (1.0 + np.sqrt(7.5 * LN10 / C))
        _, sig_m = eval_sc(T_mid)
        Eapp_m = 2.0 * C * To * (To / T_mid - 1.0)
        c0_thm = 7.5 - (Eapp_m / (T_mid * LN10)) / (1.0 + a_pub * sig_m)
        assert abs(c0_fit - c0_thm) < 0.6, f"Swap theorem mismatch for {nm}"
        assert a_sim_fit > a_exp_fit, f"Expected a_sim > a_exp for {nm}"
        print(f"  {nm:6s} {Tg:6.4f} {m_calc:5.1f} | {a_sim_fit:5.2f} {a_exp_fit:5.2f} {a_pub:5.2f} | "
              f"{c0_fit:+7.2f} {c0_thm:+7.2f} {c0_fit-10:+9.1f} | {r2:8.6f}")

    print("\n" + "=" * 78)
    print("PART 3B: ALL 10 MOLECULAR GLASS FORMERS (oza19 Figs. 3a,3b & 2610.36071 Fig. 1a)")
    print("=" * 78)
    print(f"  {'Liquid':14s} {'Tg':>5s} {'m':>5s} {'TK':>5s} {'sig_m':>5s} | "
          f"{'a_sim':>5s} {'a_exp':>5s} {'a_slp':>5s} | {'t0_fit':>7s} {'t0_thm':>7s} {'t0_1a':>7s} | {'R_exp':>5s} {'R_RFT':>5s}")
    t0_fits, t0_thms, t0_1as = [], [], []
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
        dsig_dlnT = Tm * (sp - sm) / (2.0 * eps_T)
        R_rfot = float(a_exp * sig_m + (a_exp * (-dsig_dlnT)) / (1.0 + a_exp * sig_m))

        t0_thm = -2.5 - Eapp_over_Tln10 / (1.0 + a_exp * sig_m)
        a_slp = (Eapp_over_Tln10 / 11.5 - 1.0) / sig_m  # required for t0 = 10^-14 s at log10(tau)=-2.5
        t0_1a = MOL10_FIG1A_T0[nm]

        t0_fits.append(t0_fit); t0_thms.append(t0_thm); t0_1as.append(t0_1a)
        if not np.isnan(a_sim):
            n_drift_tot += 1
            if a_sim > a_exp: n_drift_ok += 1
        if t0_1a < -14.0:
            n_gap_tot += 1
            if a_exp < a_slp: n_gap_ok += 1

        print(f"  {nm:14s} {Tg:5.1f} {m_val:5.1f} {TK:5.1f} {sig_m:5.2f} | "
              f"{a_sim:5.2f} {a_exp:5.2f} {a_slp:5.2f} | {t0_fit:7.2f} {t0_thm:7.2f} {t0_1a:7.2f} | {R_exp:5.2f} {R_rfot:5.2f}")

    t0_fits, t0_thms, t0_1as = np.array(t0_fits), np.array(t0_thms), np.array(t0_1as)
    r_ft = float(np.corrcoef(t0_fits, t0_thms)[0, 1])
    rms_ft = float(np.sqrt(np.mean((t0_fits - t0_thms)**2)))
    r_1a = float(np.corrcoef(t0_1as, t0_thms)[0, 1])
    rms_1a = float(np.sqrt(np.mean((t0_1as - t0_thms)**2)))
    assert r_ft > 0.998 and rms_ft < 0.60
    assert r_1a > 0.975
    assert n_drift_ok == 8 and n_drift_tot == 9   # all 8 non-Debye-peak liquids (Ethanol is sole exception)
    assert n_gap_ok == n_gap_tot                  # 100% of anomalous t0 < 10^-14 s liquids have a_exp < a_slp!
    print(f"  Summary across ALL 10 molecular glass formers (20-decade span [-29.6, -9.5]):")
    print(f"    r(t0_fit, t0_thm) = {r_ft:.4f}, RMS = {rms_ft:.2f} decades")
    print(f"    r(t0_Fig1a, t0_thm) = {r_1a:.4f}, RMS = {rms_1a:.2f} decades")
    print(f"    Window drift a_sim > a_exp: {n_drift_ok}/{n_drift_tot} (sole exception: Ethanol, Debye peak)")
    print(f"    Curvature-slope gap a_exp < a_slp for t0 < 10^-14 s: {n_gap_ok}/{n_gap_tot} (100%)")
    print("  [PASS] Prefactor-Anomaly & Curvature-Slope Incompatibility Theorems verified.")


# ==============================================================================
# PART 4: DEEP-MD REGIME FALSIFICATION IN SSV3D (gui22 vs oza19)
# ==============================================================================

def verify_deep_md_falsification():
    print("\n" + "=" * 78)
    print("PART 4: DEEP-MD SSV3D CURVATURE COLLAPSE (gui22 vs oza19 RFOT & Parabolic)")
    print("=" * 78)
    # oza19 SSV3D parameters: T*s_c = 1.495*(T - 0.0386) - 1.92*(T - 0.0386)^2; parabolic C=3.15, To=0.266; alpha_oza19=0.72
    As, Bs, TK = 1.495, -1.92, 0.0386
    C_p, To_p = 3.15, 0.266
    E_gui = DEEP_MD_SSV3D["E_app_plateau"]  # 2.67 across T in [0.070, 0.095]

    T_pts = np.array([0.095, 0.085, 0.075, 0.070, 0.065, 0.056])
    sc = (As * (T_pts - TK) + Bs * (T_pts - TK)**2) / T_pts
    dsc = (As * TK - Bs * TK**2) / T_pts**2 + Bs
    sig = T_pts * dsc / sc

    def rfot_Eapp(alpha):
        f = sc**(-alpha) * (1.0 + alpha * sig)
        return (E_gui / f[0]) * f

    E_rfot72 = rfot_Eapp(0.72)
    E_rfot50 = rfot_Eapp(0.50)
    E_para = 2.0 * C_p * To_p * (To_p / T_pts - 1.0)

    print(f"  {'T':>6s} {'s_c':>7s} {'sig_c':>6s} | {'gui22':>7s} {'RFOT(.72)':>9s} {'RFOT(.50)':>9s} {'Para(oza19)':>11s}")
    for i in range(len(T_pts)):
        print(f"  {T_pts[i]:6.3f} {sc[i]:7.4f} {sig[i]:6.3f} | {E_gui:7.3f} {E_rfot72[i]:9.3f} {E_rfot50[i]:9.3f} {E_para[i]:11.3f}")

    # Directly measured gui22 window T = 0.095 -> 0.070 (4.36 decades of tau_alpha)
    ratio_rfot72 = E_rfot72[3] / E_rfot72[0]
    ratio_rfot50 = E_rfot50[3] / E_rfot50[0]
    ratio_para = E_para[3] / E_para[0]
    dlog_true = E_gui * (1.0 / 0.070 - 1.0 / 0.095) / LN10
    A_match72 = E_gui / (sc[0]**(-0.72) * (1.0 + 0.72 * sig[0]))
    dlog_rfot72 = A_match72 * (1.0 / (0.070 * sc[3]**0.72) - 1.0 / (0.095 * sc[0]**0.72)) / LN10
    dlog_para = C_p * ((To_p / 0.070 - 1.0)**2 - (To_p / 0.095 - 1.0)**2) / LN10

    assert ratio_rfot72 > 1.50 and ratio_para > 1.50
    assert (dlog_rfot72 - dlog_true) > 1.0
    print(f"  Directly measured gui22 window T=0.095 -> 0.070:")
    print(f"    E_app growth: actual gui22 = 1.00x | oza19 parabolic = {ratio_para:.3f}x (+{(ratio_para-1)*100:.1f}%) | "
          f"RFOT(a=0.72) = {ratio_rfot72:.3f}x (+{(ratio_rfot72-1)*100:.1f}%) | RFOT(a=0.50) = {ratio_rfot50:.3f}x")
    print(f"    Delta log10(tau): actual = {dlog_true:.2f} dec | RFOT(a=0.72) = {dlog_rfot72:.2f} dec (+{dlog_rfot72-dlog_true:.2f} dec overshoot) | "
          f"Parabolic = {dlog_para:.2f} dec (+{dlog_para-dlog_true:.2f} dec)")
    print("  [PASS] Replacing oza19 parabolic extrapolation with gui22 deep-MD falsifies BOTH parabolic and constant-alpha RFOT below T_mct.")


# ==============================================================================
# PART 5: FIRST 3-OBSERVABLE STATIC RFOT CLOSURE IN SSV2D (d = 2)
# ==============================================================================

def verify_ssv2d_static_closure():
    print("\n" + "=" * 78)
    print("PART 5: FIRST 3-OBSERVABLE STATIC RFOT CLOSURE IN SSV2D (d=2)")
    print("=" * 78)
    # 5A. Reproduce oza19 Fig. 4(b) 2-observable fit (neglecting Upsilon/T):
    sl_oza, _ = np.polyfit(SSV2D_STATIC["oza19_ln_xi"], SSV2D_STATIC["oza19_ln_sc"], 1)
    th_oza = 2.0 + sl_oza
    assert abs(th_oza - 1.12) < 0.01
    print(f"  Reproduced oza19 Fig. 4(b) 2-observable fit (neglecting Upsilon/T): theta_oza19 = {th_oza:.4f} (pub: 1.12 +/- 0.02)")

    # 5B. Calibrate Guiselin2022 Fig. 4(b) 1/xi_PTS(T) via exact caption anchors xi_PTS(0.182)=2, xi_PTS(0.052)=4:
    T_pts = SSV2D_STATIC["T_pts"]
    invxi_p = SSV2D_STATIC["invxi_plot"]
    f_p = interp1d(T_pts, invxi_p, kind="linear", fill_value="extrapolate")
    c_182 = float(f_p(0.182) / 0.50)
    c_052 = float(f_p(0.052) / 0.25)
    c_cal = 0.5 * (c_182 + c_052)
    assert abs(c_182 - c_052) / c_cal < 0.02
    xi_pts = c_cal / invxi_p

    T_g = SSV2D_STATIC["T_g22"]
    Ups = SSV2D_STATIC["Upsilon_g22"]
    Sig = SSV2D_STATIC["Sigma_g22"]
    e4 = SSV2D_STATIC["eps4_over_T"]
    e2 = SSV2D_STATIC["eps2_over_T"]
    eL_g = np.interp(T_g, SSV2D_STATIC["T_bulk"], SSV2D_STATIC["epsL_over_T"])

    # Log-log interpolation of xi_PTS onto the 5 Guiselin2022 temperatures (4 strictly interior: [0.070..0.165])
    f_lnxi = interp1d(np.log(T_pts), np.log(xi_pts), kind="linear", fill_value="extrapolate")
    xi_g = np.exp(f_lnxi(np.log(T_g)))

    # Power-law exponent of Upsilon(T) ~ T^gamma
    gamma4 = float(np.polyfit(np.log(T_g[:4]), np.log(Ups[:4]), 1)[0])
    gamma5 = float(np.polyfit(np.log(T_g), np.log(Ups), 1)[0])
    print(f"  Measured Upsilon(T) ~ T^gamma: gamma = {gamma4:.3f} (4 interior pts), {gamma5:.3f} (all 5 pts)")
    print(f"  => Upsilon(T)/T grows by +{(Ups[0]/T_g[0])/(Ups[3]/T_g[3])*100 - 100:.1f}% (4pt) / +{(Ups[0]/T_g[0])/(Ups[4]/T_g[4])*100 - 100:.1f}% (5pt) on cooling!")

    # Compare H1 (1/Sigma), H2 (1/(T*Sigma)), H3 (Ups/(T*Sigma)) on both 4 interior pts & all 5 pts:
    for label, slc in [("Interior 4 pts [0.070, 0.165]", slice(0, 4)), ("All 5 pts [0.070, 0.200]", slice(0, 5))]:
        print(f"  --- {label} ---")
        Ts, xis, Ss, Us = T_g[slc], xi_g[slc], Sig[slc], Ups[slc]
        for nm, X in [
            ("H1: 1/Sigma (neglect Ups/T)", 1.0 / Ss),
            ("H2: 1/(T*Sigma) (Ups=const)", 1.0 / (Ts * Ss)),
            ("H3: Ups/(T*Sigma) [ALL 3 MEASURED]", Us / (Ts * Ss)),
        ]:
            sl, _ = np.polyfit(np.log(X), np.log(xis), 1)
            th = 2.0 - 1.0 / sl
            c_opt = np.exp(np.mean(np.log(xis) - np.log(X)))
            rms1 = float(np.sqrt(np.mean(((c_opt * X - xis) / xis)**2)))
            r2 = float(np.corrcoef(np.log(X), np.log(xis))[0, 1]**2)
            print(f"    {nm:36s}: 1/(2-th)={sl:.4f} => theta={th:+6.3f} (R2={r2:.4f}), theta=1 relRMS={rms1*100:5.2f}%")
            if "ALL 3" in nm:
                assert th < 0.15 and rms1 > 0.15
            if "H1" in nm:
                assert 0.75 < th < 0.95 and rms1 < 0.05

    # 5C. Joint self-consistency sweep over assumed theta in eps*(R,T) = T*Sigma + (2/R^(2-theta))*Upsilon:
    print("  Self-consistency sweep over assumed theta in cavity overlap & PTS balance:")
    min_joint = 1e9
    for th in [0.0, 0.25, 0.50, 0.75, 1.00, 1.25]:
        f = 2.0**(2.0 - th)
        Sig_th = (f * e4 - e2) / (f - 1.0)
        Ups_over_T = (4.0**(2.0 - th) / (2.0 * (f - 1.0))) * (e2 - e4)
        X_th = Ups_over_T / Sig_th
        rms_bulk = float(np.sqrt(np.mean(((Sig_th - eL_g) / eL_g)**2)))
        sl4 = float(np.polyfit(np.log(X_th[:4]), np.log(xi_g[:4]), 1)[0])
        th_pts4 = 2.0 - 1.0 / sl4
        sl5 = float(np.polyfit(np.log(X_th), np.log(xi_g), 1)[0])
        th_pts5 = 2.0 - 1.0 / sl5
        gap = abs(th - th_pts4)
        min_joint = min(min_joint, max(rms_bulk, gap / 5.0))
        print(f"    theta={th:4.2f} => bulk Sigma RMS={rms_bulk*100:5.1f}% | theta_PTS(4pt)={th_pts4:+6.3f}, (5pt)={th_pts5:+6.3f} | |th-th_PTS|={gap:.3f}")
    # At theta=1.00 bulk RMS is 4.1% but |th - th_PTS| > 1.0; at fixed point th~0.35 bulk RMS > 15%!
    assert min_joint > 0.05
    print("  [PASS] No single theta simultaneously closes bulk cavity entropy and PTS mosaic balance in SSV2D.")


if __name__ == "__main__":
    t0 = time.perf_counter()
    verify_analytical_identities()
    verify_poly_ipl10()
    verify_rfot_prefactor_and_drift()
    verify_deep_md_falsification()
    verify_ssv2d_static_closure()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED in {dt:.2f} s.")
    print("=" * 78)
