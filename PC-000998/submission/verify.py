#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-000998 (Revision):
Astrophysical Sources of the Solar-System p-Nuclides (all 35 isotopes, 74Se-196Hg).

Zero external files, zero network calls. Uses Python 3 stdlib + numpy + scipy only.
Embeds verbatim published yield, GCE, nuclear-uncertainty, O-C merger, and meteoritic tables from:
  - Travaglio et al. (2018, ApJ 854, 18, arXiv:1801.01929 Table 3; Lodders 2009 solar)
  - Travaglio et al. (2015, ApJ 799, 54, arXiv:1411.2399 Table 3)
  - Bisterzo et al. (2014, ApJ 787, 10, arXiv:1403.1764 Table 1 col 8)
  - Sieverding et al. (2018, ApJ 865, 143, arXiv:1805.10231 Table 1)
  - Rauscher et al. (2002, ApJ 576, 323, astro-ph/0112478 Tables 7-14)
  - Ritter et al. (2018, MNRAS 474, L1, arXiv:1704.05985) & Roberti et al. (2023, A&A 677, A22,
    arXiv:2306.11409 Tables 1 & 3, Figs. Rit_F0_15z0p02 & Rau_F0_20)
  - Issa, Herwig, Denissenkov & Pignatari (2025, ApJ, arXiv:2507.16965 Table 1 & Figs.
    initial_composition, impact_mixing_cases, impact_mixing_GOSH_partial)
  - Choplin et al. (2022, A&A 661, A86, arXiv:2203.16380 Table 2 & Eq. 5)
  - Martinet, Goriely & Choplin (2026, A&A, arXiv:2607.09208 Tables 1-2 & Figs. 1, 2, 4)
  - Rauscher et al. (2016, MNRAS 463, 4153, arXiv:1606.05671 Table 2)
  - Nishimura et al. (2018, MNRAS 474, 3133, arXiv:1711.09098 Table 1)
  - Soos, Trueman, Yague Lopez, Roberti & Lugaro (2026, arXiv:2604.00719 Tables 1-2)
  - Travaglio et al. (2014, ApJ 795, 141, arXiv:1408.6643 Table 1)
"""
import time
import numpy as np
from scipy.optimize import linprog

P35 = [
    '74Se', '78Kr', '84Sr', '92Mo', '94Mo', '96Ru', '98Ru', '102Pd', '106Cd', '108Cd',
    '113In', '112Sn', '114Sn', '115Sn', '120Te', '124Xe', '126Xe', '130Ba', '132Ba', '138La',
    '136Ce', '138Ce', '144Sm', '152Gd', '156Dy', '158Dy', '162Er', '164Er', '168Yb', '174Hf',
    '180Ta', '180W', '184Os', '190Pt', '196Hg'
]

# Exact Table 3 of Travaglio et al. (2015, ApJ 799, 54, arXiv:1411.2399): GCE mass fraction & reported GCE/Solar
TRV15_GCE = {
    '74Se' : (4.1860e-10, 0.410), '78Kr' : (9.9680e-11, 0.230), '84Sr' : (5.7600e-10, 1.930),
    '92Mo' : (3.6430e-10, 0.370), '94Mo' : (3.6630e-11, 0.060), '96Ru' : (1.4310e-10, 0.550),
    '98Ru' : (6.2940e-11, 0.710), '102Pd': (7.2510e-11, 1.840), '106Cd': (1.1730e-10, 2.020),
    '108Cd': (3.0670e-11, 0.740), '113In': (1.2320e-12, 0.050), '112Sn': (1.4510e-10, 1.350),
    '114Sn': (5.1770e-11, 0.690), '115Sn': (8.7940e-14, 0.002), '120Te': (1.2540e-11, 0.760),
    '124Xe': (3.3500e-11, 1.410), '126Xe': (4.2810e-11, 2.070), '130Ba': (3.1860e-11, 1.830),
    '132Ba': (2.3640e-11, 1.400), '138La': (5.8250e-14, 0.040), '136Ce': (5.8160e-12, 0.720),
    '138Ce': (1.0450e-11, 0.950), '144Sm': (5.2380e-11, 1.660), '152Gd': (8.2580e-14, 0.030),
    '156Dy': (6.4480e-13, 0.650), '158Dy': (4.4390e-13, 0.260), '162Er': (1.2310e-12, 0.780),
    '164Er': (3.7920e-12, 0.200), '168Yb': (3.7920e-12, 2.750), '174Hf': (2.8020e-12, 1.960),
    '180Ta': (2.2610e-15, 0.180), '180W' : (4.4160e-12, 4.480), '184Os': (7.1570e-13, 1.420),
    '190Pt': (6.6400e-13, 0.640), '196Hg': (8.8840e-12, 1.650),
}

# Exact solar mass fractions & yields (Msun) from Rauscher et al. (2002, ApJ 576, 323, astro-ph/0112478 Tables 7-14)
# Format: iso: (X_sun_R02_AG89, S15, S19, S20_OC, S21, S25)
R02_DATA = {
    '16O'  : (9.5920e-03, 8.4950e-01, 1.7600e+00, 2.2050e+00, 2.3950e+00, 3.3160e+00),
    '35Cl' : (2.5320e-06, 1.5090e-04, 4.1740e-04, 8.3420e-03, 2.4610e-04, 6.5450e-04),
    '39K'  : (3.4720e-06, 1.2560e-04, 5.8680e-04, 1.0390e-02, 2.0120e-04, 5.5510e-04),
    '41K'  : (2.6340e-07, 8.8070e-06, 3.3920e-05, 4.5730e-04, 1.5740e-05, 4.3740e-05),
    '45Sc' : (3.8930e-08, 2.0480e-06, 4.8960e-06, 5.5180e-05, 3.9840e-06, 8.3220e-06),
    '56Fe' : (1.1690e-03, 1.2610e-01, 1.2330e-01, 1.0960e-01, 1.2390e-01, 1.2940e-01),
    '74Se' : (1.0300e-09, 1.0390e-07, 3.3180e-07, 2.7880e-07, 3.3960e-07, 1.0360e-06),
    '78Kr' : (3.0200e-10, 9.5450e-09, 9.6480e-08, 3.2740e-08, 2.4740e-08, 1.3820e-07),
    '84Sr' : (2.8000e-10, 5.2270e-09, 1.9500e-07, 6.6210e-08, 1.5490e-08, 1.9120e-07),
    '92Mo' : (8.8000e-10, 1.1220e-08, 1.3090e-08, 1.6180e-08, 1.6660e-08, 1.9640e-08),
    '94Mo' : (5.6100e-10, 7.2210e-09, 8.6210e-09, 1.5110e-08, 1.0620e-08, 1.2780e-08),
    '96Ru' : (2.5000e-10, 3.2220e-09, 3.5960e-09, 4.0990e-09, 4.6560e-09, 5.3920e-09),
    '98Ru' : (8.6800e-11, 1.2730e-09, 1.2770e-09, 2.3270e-09, 2.2500e-09, 2.7300e-09),
    '102Pd': (3.6600e-11, 9.8110e-10, 5.6790e-10, 1.3640e-09, 2.1100e-09, 2.3810e-09),
    '106Cd': (5.3900e-11, 1.5060e-09, 8.0460e-10, 1.6530e-09, 2.8490e-09, 3.3530e-09),
    '108Cd': (3.9100e-11, 1.0760e-09, 8.9460e-10, 2.2410e-09, 1.7780e-09, 2.2990e-09),
    '113In': (2.2600e-11, 3.4100e-10, 3.3310e-10, 5.5100e-10, 5.0810e-10, 4.7670e-10),
    '112Sn': (1.0500e-10, 3.1800e-09, 1.5180e-09, 3.3320e-09, 5.9050e-09, 6.2570e-09),
    '114Sn': (7.1800e-11, 1.8240e-09, 1.0690e-09, 5.9190e-09, 3.2910e-09, 4.3160e-09),
    '115Sn': (3.7500e-11, 4.6750e-10, 5.4990e-10, 1.2050e-09, 6.4360e-10, 7.2010e-10),
    '120Te': (1.3100e-11, 3.7920e-10, 1.9090e-10, 5.1680e-10, 6.9160e-10, 9.5740e-10),
    '124Xe': (1.7900e-11, 1.0810e-09, 2.5100e-10, 8.8700e-10, 2.0100e-09, 2.3040e-09),
    '126Xe': (1.6200e-11, 7.9580e-10, 2.6970e-10, 2.4160e-09, 1.4110e-09, 2.2990e-09),
    '130Ba': (1.5700e-11, 1.3550e-09, 2.4400e-10, 1.6300e-09, 3.0140e-09, 4.1140e-09),
    '132Ba': (1.5100e-11, 9.9460e-10, 4.9170e-10, 6.4320e-09, 2.2070e-09, 3.2320e-09),
    '138La': (1.4300e-12, 2.9180e-11, 3.9160e-11, 2.3310e-10, 5.0640e-11, 6.7720e-11),
    '136Ce': (7.4300e-12, 2.2970e-10, 1.1310e-10, 4.1310e-10, 5.2070e-10, 7.3510e-10),
    '138Ce': (9.8800e-12, 3.1940e-10, 2.4570e-10, 1.9750e-09, 7.2030e-10, 1.0840e-09),
    '144Sm': (2.9100e-11, 2.3680e-09, 4.7690e-10, 1.0040e-08, 4.9960e-09, 5.9870e-09),
    '152Gd': (2.5400e-12, 6.1360e-11, 7.3650e-11, 9.0470e-11, 6.9560e-11, 7.8910e-11),
    '156Dy': (8.7200e-13, 1.9570e-11, 2.1440e-11, 3.4760e-10, 4.7540e-11, 6.4510e-11),
    '158Dy': (1.5100e-12, 2.7150e-11, 3.7940e-11, 7.1620e-10, 6.8310e-11, 8.9940e-11),
    '162Er': (1.4400e-12, 4.0700e-11, 4.8840e-11, 1.2450e-09, 7.3840e-11, 1.0950e-10),
    '164Er': (1.6800e-11, 3.0480e-10, 2.7960e-10, 1.2010e-09, 5.0530e-10, 6.6280e-10),
    '168Yb': (1.3700e-12, 7.2530e-11, 6.7920e-11, 1.7370e-09, 1.5820e-10, 2.2720e-10),
    '174Hf': (1.1000e-12, 7.7550e-11, 8.7330e-11, 7.2010e-10, 1.6660e-10, 2.1040e-10),
    '180Ta': (1.1300e-14, 9.7940e-13, 2.1550e-12, 2.5240e-12, 4.0360e-12, 8.8620e-12),
    '180W' : (7.8800e-13, 9.4140e-11, 9.0190e-11, 2.2900e-10, 1.9000e-10, 2.5310e-10),
    '184Os': (5.6800e-13, 3.2130e-11, 3.8920e-11, 2.3420e-10, 8.0550e-11, 1.3650e-10),
    '190Pt': (8.1700e-13, 1.4210e-11, 1.7070e-11, 1.6110e-10, 2.7770e-11, 4.1220e-11),
    '196Hg': (2.3800e-12, 3.7470e-10, 3.4060e-10, 3.3640e-09, 8.1510e-10, 1.1550e-09),
    '146Sm': (0.0000e+00, 3.9400e-10, 6.3390e-12, 3.3830e-10, 8.4940e-10, 1.2360e-09),
    '92Nb' : (0.0000e+00, 6.4070e-12, 1.4750e-11, 6.5750e-10, 2.7060e-11, 6.6290e-11),
}

# Exact Roberti et al. (2023, A&A 677, A22, arXiv:2306.11409) RIT15 (NuGrid 15 Msun Z=0.02 O-C merger,
# F0=10.09, FO16=13.90) & RAU20 (S20, F0=17.88, FO16=26.81) on Asplund (2009) solar scale,
# plus exact Table 1 (tab:merper) merger mass-fraction percentages f_merg for RIT15.
# Format: iso: (RIT15_PiO_Aspl09, RAU20_PiO_Aspl09, RIT15_f_merg)
RIT15_ROBERTI23 = {
    '74Se' : (0.5488, 0.6872, 0.149), '78Kr' : (0.4738, 0.2251, 0.059), '84Sr' : (0.3819, 0.6751, 0.115),
    '92Mo' : (0.0868, 0.0411, 0.084), '94Mo' : (0.1149, 0.0673, 0.274), '96Ru' : (0.0813, 0.0336, 0.043),
    '98Ru' : (0.1987, 0.0656, 0.496), '102Pd': (0.3362, 0.1099, 0.402), '106Cd': (0.1563, 0.0728, 0.225),
    '108Cd': (0.4558, 0.1495, 0.634), '113In': (0.1212, 0.0594, 0.425), '112Sn': (0.2494, 0.0846, 0.355),
    '114Sn': (0.9551, 0.2430, 0.710), '115Sn': (0.2204, 0.0848, 0.649), '120Te': (0.2410, 0.0993, 0.625),
    '124Xe': (0.3277, 0.1094, 0.599), '126Xe': (1.0762, 0.4150, 0.874), '130Ba': (1.6334, 0.2694, 0.610),
    '132Ba': (2.8522, 1.1674, 0.959), '138La': (0.4041, 0.5158, 0.829), '136Ce': (0.7417, 0.1439, 0.510),
    '138Ce': (0.9403, 0.5596, 0.847), '144Sm': (2.1004, 0.8873, 0.840), '152Gd': (0.1978, 0.0783, 0.039),
    '156Dy': (1.1133, 1.1294, 0.937), '158Dy': (0.5104, 1.3559, 0.844), '162Er': (2.5130, 2.4447, 0.972),
    '164Er': (0.1829, 0.1995, 0.391), '168Yb': (2.4703, 4.5060, 0.944), '174Hf': (0.5013, 1.3284, 0.875),
    '180Ta': (0.3103, 0.5440, 0.983), '180W' : (0.3812, 0.5537, 0.707), '184Os': (0.5335, 0.9051, 0.889),
    '190Pt': (0.1598, 0.5164, 0.584), '196Hg': (1.8350, 3.0146, 0.844),
}

# Exact Issa, Herwig, Denissenkov & Pignatari (2025, arXiv:2507.16965) vector-extracted O-shell data
# (NuGrid 15 Msun Z=0.02, ingestion rate 4e-3 Msun/s):
# Format: iso: (log10_Xi_O, OP_MLT, OP_1x, OP_3x, OP_10x, OP_50x, OP_GOSH, OP_StrGOSH, OP_Part, OP_StrPart)
ISSA25_DATA = {
    '74Se' : ( -6.723, -0.112, -0.513, -0.247,  0.174,  0.675, -0.097, -0.104, -0.107, -0.095),
    '78Kr' : ( -6.911, -0.352, -0.812, -0.686, -0.421,  0.104, -0.261, -0.194, -0.301, -0.206),
    '84Sr' : ( -6.944, -0.585, -1.018, -1.173, -0.988, -0.513, -0.458, -0.363, -0.537, -0.454),
    '92Mo' : (-11.419,  2.022,  2.158,  2.592,  2.996,  3.324,  1.865,  1.575,  1.913,  1.669),
    '94Mo' : (-12.356,  2.442,  2.936,  3.359,  3.450,  2.975,  2.216,  1.859,  2.311,  2.041),
    '96Ru' : (-11.977,  1.937,  2.010,  2.401,  2.841,  3.298,  1.797,  1.526,  1.842,  1.620),
    '98Ru' : (-12.024,  2.183,  2.518,  2.909,  3.161,  3.121,  1.993,  1.667,  2.065,  1.808),
    '102Pd': (-11.660,  2.108,  2.243,  2.610,  3.056,  3.400,  1.961,  1.677,  2.009,  1.779),
    '106Cd': (-11.558,  1.840,  1.925,  2.266,  2.699,  3.220,  1.713,  1.455,  1.754,  1.544),
    '108Cd': (-12.063,  2.240,  2.581,  3.018,  3.337,  3.106,  2.025,  1.672,  2.101,  1.811),
    '113In': (-13.614,  3.404,  3.521,  3.985,  4.442,  4.565,  3.206,  2.866,  3.279,  2.988),
    '112Sn': (-11.404,  2.153,  2.341,  2.696,  3.091,  3.503,  2.012,  1.740,  2.057,  1.834),
    '114Sn': (-11.731,  2.641,  3.131,  3.597,  3.800,  3.551,  2.435,  2.102,  2.507,  2.231),
    '115Sn': (-13.742,  3.171,  3.971,  4.410,  4.265,  3.255,  3.022,  2.908,  3.026,  2.836),
    '120Te': (-12.640,  1.882,  2.086,  2.292,  2.487,  2.366,  1.721,  1.422,  1.800,  1.594),
    '124Xe': (-11.942,  1.870,  2.014,  2.329,  2.755,  2.660,  1.694,  1.329,  1.772,  1.499),
    '126Xe': (-12.384,  2.181,  2.624,  3.005,  3.142,  2.819,  1.949,  1.611,  2.032,  1.748),
    '130Ba': (-11.881,  2.562,  2.874,  3.204,  3.410,  3.107,  2.370,  2.041,  2.454,  2.206),
    '132Ba': (-12.040,  1.928,  2.663,  3.012,  2.794,  2.028,  1.657,  1.258,  1.758,  1.437),
    '138La': (-15.200,  2.389,  3.479,  3.656,  3.055,  1.960,  2.124,  1.671,  2.164,  1.676),
    '136Ce': (-12.799,  2.997,  3.334,  3.746,  4.029,  4.119,  2.826,  2.521,  2.886,  2.637),
    '138Ce': (-12.688,  2.492,  3.074,  3.444,  3.343,  2.890,  2.285,  1.949,  2.370,  2.112),
    '144Sm': (-11.683,  2.423,  2.912,  3.258,  3.303,  3.056,  2.227,  1.894,  2.306,  2.048),
    '152Gd': (-14.878,  2.890,  3.291,  3.389,  3.242,  2.827,  2.611,  2.187,  2.786,  2.552),
    '156Dy': (-13.424,  1.977,  2.222,  2.431,  2.400,  1.940,  1.727,  1.339,  1.879,  1.643),
    '158Dy': (-13.888,  2.604,  3.092,  3.174,  2.924,  2.453,  2.320,  1.890,  2.494,  2.254),
    '162Er': (-13.373,  2.402,  3.244,  3.456,  2.999,  2.093,  2.055,  1.549,  2.199,  1.797),
    '164Er': (-13.734,  2.885,  3.284,  3.392,  3.472,  3.409,  2.681,  2.360,  2.802,  2.600),
    '168Yb': (-13.335,  2.313,  3.142,  3.258,  2.782,  2.546,  2.067,  1.691,  2.177,  1.905),
    '174Hf': (-13.385,  2.450,  3.001,  3.046,  2.796,  2.530,  2.204,  1.873,  2.339,  2.096),
    '180Ta': (-15.872,  2.952,  3.447,  3.278,  2.903,  2.362,  3.169,  3.325,  2.910,  2.852),
    '180W' : (-13.558,  2.688,  3.096,  3.165,  3.169,  3.033,  2.487,  2.284,  2.588,  2.359),
    '184Os': (-13.582,  2.876,  3.294,  3.353,  3.160,  2.762,  2.623,  2.286,  2.772,  2.536),
    '190Pt': (-14.210,  2.874,  3.273,  3.314,  3.147,  2.812,  2.617,  2.270,  2.771,  2.539),
    '196Hg': (-13.330,  3.537,  3.814,  3.996,  4.058,  3.699,  3.334,  2.996,  3.446,  3.225),
}

# Exact July 2026 BFMC tables (Martinet, Goriely & Choplin 2026, A&A, arXiv:2607.09208 Tables 1 & 2)
# Format: iso: (lo, hi, ratio_span) for W7 (35), M25z14 (33 + Fig.1 138La/138Ce), M25z01S4 (33 + Fig.1 138La/138Ce)
BFMC_W7 = {
    '74Se' : (15.1, 55.6, 3.7),   '78Kr' : (4.2, 24.0, 5.7),    '84Sr' : (23.2, 84.0, 3.6),
    '92Mo' : (18.2, 37.4, 2.1),   '94Mo' : (8.4, 21.8, 2.6),    '96Ru' : (10.8, 69.3, 6.4),
    '98Ru' : (41.9, 183.0, 4.4),  '102Pd': (134.0, 1170.0, 8.7),'106Cd': (157.0, 896.0, 5.7),
    '108Cd': (81.0, 588.0, 7.3),  '113In': (7.1, 63.1, 8.9),    '112Sn': (83.2, 637.0, 7.7),
    '114Sn': (147.0, 847.0, 5.8), '115Sn': (0.4, 7.5, 19.7),    '120Te': (291.0, 1530.0, 5.3),
    '124Xe': (239.0, 1320.0, 5.5),'126Xe': (358.0, 1320.0, 3.7),'130Ba': (424.0, 2720.0, 6.4),
    '132Ba': (326.0, 1700.0, 5.2),'138La': (1.1, 25.7, 22.9),   '136Ce': (180.0, 875.0, 4.9),
    '138Ce': (183.0, 919.0, 5.0), '144Sm': (282.0, 642.0, 2.3), '152Gd': (15.7, 40.5, 2.6),
    '156Dy': (538.0, 1030.0, 1.9),'158Dy': (244.0, 596.0, 2.4), '162Er': (1010.0, 1470.0, 1.5),
    '164Er': (26.9, 50.3, 1.9),   '168Yb': (1130.0, 1850.0, 1.6),'174Hf': (592.0, 1300.0, 2.2),
    '180Ta': (23.0, 29.5, 1.3),   '180W' : (539.0, 1370.0, 2.5),'184Os': (1000.0, 2110.0, 2.1),
    '190Pt': (969.0, 1810.0, 1.9),'196Hg': (466.0, 675.0, 1.4),
}
BFMC_M25Z14 = {
    '74Se' : (175.0, 530.0, 3.0), '78Kr' : (24.3, 151.0, 6.2),  '84Sr' : (81.9, 205.0, 2.5),
    '92Mo' : (2.1, 4.6, 2.1),     '94Mo' : (3.0, 4.8, 1.6),     '96Ru' : (1.3, 7.0, 5.6),
    '98Ru' : (6.7, 19.5, 2.9),    '102Pd': (12.5, 114.0, 9.1),  '106Cd': (17.0, 77.3, 4.5),
    '108Cd': (10.4, 50.6, 4.9),   '113In': (2.7, 7.6, 2.8),     '112Sn': (6.4, 46.3, 7.3),
    '114Sn': (10.6, 58.2, 5.5),   '115Sn': (1.1, 1.9, 1.7),     '120Te': (17.3, 88.3, 5.1),
    '124Xe': (14.5, 77.3, 5.3),   '126Xe': (23.2, 85.2, 3.7),   '130Ba': (40.1, 258.0, 6.4),
    '132Ba': (44.6, 263.0, 5.9),  '136Ce': (27.8, 135.0, 4.9),  '144Sm': (52.8, 106.0, 2.0),
    '152Gd': (38.6, 58.2, 1.5),   '156Dy': (48.5, 115.0, 2.4),  '158Dy': (108.0, 213.0, 2.0),
    '162Er': (202.0, 308.0, 1.5), '164Er': (9.8, 18.9, 1.9),    '168Yb': (324.0, 620.0, 1.9),
    '174Hf': (310.0, 711.0, 2.3), '180Ta': (118.0, 138.0, 1.2), '180W' : (558.0, 1090.0, 2.0),
    '184Os': (381.0, 670.0, 1.8), '190Pt': (635.0, 1130.0, 1.8),'196Hg': (202.0, 360.0, 1.8),
}
BFMC_M25Z01S4 = {
    '74Se' : (84.3, 167.0, 2.0),  '78Kr' : (55.2, 114.0, 2.1),  '84Sr' : (208.0, 335.0, 1.6),
    '92Mo' : (20.3, 36.8, 1.8),   '94Mo' : (20.6, 38.6, 1.9),   '96Ru' : (9.1, 41.0, 4.5),
    '98Ru' : (62.3, 162.0, 2.6),  '102Pd': (88.5, 572.0, 6.5),  '106Cd': (74.1, 326.0, 4.4),
    '108Cd': (83.5, 353.0, 4.2),  '113In': (134.0, 186.0, 1.4), '112Sn': (24.1, 188.0, 7.8),
    '114Sn': (71.9, 341.0, 4.7),  '115Sn': (8.6, 13.5, 1.6),    '120Te': (76.5, 332.0, 4.3),
    '124Xe': (27.5, 145.0, 5.3),  '126Xe': (36.2, 167.0, 4.6),  '130Ba': (29.8, 207.0, 6.9),
    '132Ba': (24.8, 166.0, 6.7),  '136Ce': (3.4, 16.5, 4.9),    '144Sm': (3.5, 7.3, 2.1),
    '152Gd': (1.0, 507.0, 510.6), '156Dy': (2.5, 8.9, 3.5),     '158Dy': (5.9, 13.6, 2.3),
    '162Er': (11.6, 20.7, 1.8),   '164Er': (0.5, 1.3, 2.4),     '168Yb': (23.4, 39.4, 1.7),
    '174Hf': (10.4, 27.9, 2.7),   '180Ta': (3.7, 4.3, 1.2),     '180W' : (16.3, 38.5, 2.4),
    '184Os': (7.9, 20.1, 2.5),    '190Pt': (10.8, 52.3, 4.8),   '196Hg': (14.6, 31.3, 2.1),
}
# Exact Fig. 1 (Xsol_for_3_sites_with_xaxis.pdf) ranges for 138La & 138Ce (omitted from Table 2) and 152Gd M25z01S4
BFMC_FIG1_EXTRA = {
    'M25z14'  : {'138La': (1.03, 15.30), '138Ce': (29.30, 159.00)},
    'M25z01S4': {'138La': (0.06, 3.23),  '138Ce': (2.76, 16.60), '152Gd_fig1': (0.99, 3.73)},
}
# Exact Fig. 2 (W7 only-(alpha,gamma) midpoint) and Fig. 4 (M25z01S4 Model A default & band [lo,hi]) for asymmetry audit
MARTINET26_DEFAULT_AUDIT = {
    '74Se' : (  26.20,  110.96,  91.82, 148.05), '78Kr' : (   9.82,   78.28,  56.95, 109.25),
    '84Sr' : (  46.19,  278.92, 219.95, 314.05), '92Mo' : (  25.45,   27.49,  20.50,  35.26),
    '94Mo' : (  16.35,   32.39,  20.60,  38.21), '96Ru' : (  33.85,   26.59,  11.25,  36.34),
    '98Ru' : (  90.90,  104.97,  63.38, 155.00), '102Pd': ( 428.00,  270.94,  90.74, 547.50),
    '106Cd': ( 406.00,  135.95,  81.95, 296.25), '108Cd': ( 326.00,  205.95,  86.38, 332.90),
    '113In': (  24.70,  148.96, 134.00, 186.00), '112Sn': ( 337.50,   87.27,  27.00, 158.40),
    '114Sn': ( 386.50,  152.96,  76.78, 330.25), '115Sn': (   1.18,   11.50,   8.63,  13.40),
    '120Te': ( 797.00,  179.96,  77.10, 330.05), '124Xe': ( 705.50,   72.27,  32.28, 144.05),
    '126Xe': ( 744.50,   84.27,  40.18, 159.15), '130Ba': (1180.00,   90.96,  30.69, 142.40),
    '132Ba': ( 879.00,   83.08,  25.69, 166.00), '138La': (   7.37,    0.73,   0.09,   3.23),
    '136Ce': ( 592.00,   10.20,   3.54,  10.20), '138Ce': ( 608.50,    9.28,   3.16,  15.41),
    '144Sm': ( 432.50,    5.42,   3.93,   7.13), '152Gd': (  23.90,    1.52,   1.00,   2.44),
    '156Dy': ( 713.00,    5.10,   2.62,   7.17), '158Dy': ( 382.50,   11.00,   6.11,  12.60),
    '162Er': (1220.00,   15.80,  13.12,  19.00), '164Er': (  34.35,    0.97,   0.68,   1.14),
    '168Yb': (1360.00,   28.39,  24.99,  36.16), '174Hf': (1060.00,   20.09,  13.07,  25.05),
    '180Ta': (  25.70,    4.28,   3.68,   4.26), '180W' : ( 837.00,   24.69,  19.75,  35.17),
    '184Os': (1454.99,   11.70,   8.89,  19.20), '190Pt': (1230.00,   26.79,  18.00,  42.42),
    '196Hg': ( 561.00,   20.70,  15.64,  23.49),
}

# Exact 2016/2018 matched default-rate MC 90% CI factors: (down, up)
# Rauscher et al. (2016, MNRAS 463, 4153, arXiv:1606.05671 Table 2): KEPLER 15 & 25 Msun
# Nishimura et al. (2018, MNRAS 474, 3133, arXiv:1711.09098 Table 1): DDT-a SN Ia
MC_KEP15 = {
    '74Se' : (0.804, 1.198), '78Kr' : (0.808, 1.361), '84Sr' : (0.652, 1.386), '92Mo' : (0.843, 1.891),
    '94Mo' : (0.831, 1.084), '96Ru' : (0.766, 1.682), '98Ru' : (0.886, 1.437), '102Pd': (0.756, 1.384),
    '106Cd': (0.753, 1.240), '108Cd': (0.813, 1.342), '113In': (0.819, 2.660), '112Sn': (0.912, 1.154),
    '114Sn': (0.857, 1.119), '115Sn': (0.720, 3.500), '120Te': (0.839, 1.108), '124Xe': (0.920, 1.130),
    '126Xe': (0.922, 1.122), '130Ba': (0.854, 1.085), '132Ba': (0.796, 1.152), '138La': (0.858, 1.093),
    '136Ce': (0.853, 1.095), '138Ce': (0.833, 1.126), '144Sm': (0.865, 1.076), '152Gd': (0.758, 1.300),
    '156Dy': (0.853, 2.040), '158Dy': (0.897, 1.152), '162Er': (0.893, 1.490), '164Er': (0.712, 1.559),
    '168Yb': (0.825, 2.495), '174Hf': (0.888, 1.186), '180Ta': (0.694, 1.160), '180W' : (0.808, 1.981),
    '184Os': (0.903, 1.038), '190Pt': (0.704, 1.153), '196Hg': (0.858, 1.209),
}
MC_KEP25 = {
    '74Se' : (0.834, 1.373), '78Kr' : (0.789, 2.049), '84Sr' : (0.822, 1.245), '92Mo' : (0.819, 1.499),
    '94Mo' : (0.835, 1.082), '96Ru' : (0.753, 1.823), '98Ru' : (0.895, 1.239), '102Pd': (0.819, 2.018),
    '106Cd': (0.733, 1.364), '108Cd': (0.844, 1.310), '113In': (0.947, 1.013), '112Sn': (0.814, 1.198),
    '114Sn': (0.856, 1.214), '115Sn': (0.891, 1.764), '120Te': (0.816, 1.155), '124Xe': (0.834, 1.273),
    '126Xe': (0.850, 1.353), '130Ba': (0.804, 1.142), '132Ba': (0.776, 1.209), '138La': (0.944, 1.017),
    '136Ce': (0.845, 1.347), '138Ce': (0.836, 1.223), '144Sm': (0.831, 1.116), '152Gd': (0.835, 1.339),
    '156Dy': (0.860, 1.148), '158Dy': (0.924, 1.155), '162Er': (0.946, 1.456), '164Er': (0.803, 1.851),
    '168Yb': (0.838, 3.476), '174Hf': (0.759, 3.328), '180Ta': (0.960, 1.091), '180W' : (0.753, 1.829),
    '184Os': (0.932, 1.130), '190Pt': (0.841, 1.498), '196Hg': (0.843, 1.239),
}
MC_SNIA = {
    '74Se' : (0.988, 1.020), '78Kr' : (0.974, 1.018), '84Sr' : (0.986, 1.022), '92Mo' : (0.978, 1.034),
    '94Mo' : (0.967, 1.041), '96Ru' : (0.976, 1.034), '98Ru' : (0.978, 1.030), '102Pd': (0.970, 1.044),
    '106Cd': (0.975, 1.034), '108Cd': (0.974, 1.035), '113In': (0.896, 1.170), '112Sn': (0.963, 1.030),
    '114Sn': (0.969, 1.040), '115Sn': (0.845, 1.346), '120Te': (0.957, 1.068), '124Xe': (0.965, 1.044),
    '126Xe': (0.958, 1.035), '130Ba': (0.941, 1.070), '132Ba': (0.928, 1.077), '138La': (0.741, 1.173),
    '136Ce': (0.951, 1.045), '138Ce': (0.952, 1.042), '144Sm': (0.974, 1.032), '152Gd': (0.764, 1.601),
    '156Dy': (0.737, 1.733), '158Dy': (0.829, 1.219), '162Er': (0.848, 1.988), '164Er': (0.933, 1.110),
    '168Yb': (0.891, 1.187), '174Hf': (0.873, 1.102), '180Ta': (0.864, 2.590), '180W' : (0.914, 1.260),
    '184Os': (0.880, 1.170), '190Pt': (0.858, 1.195), '196Hg': (0.936, 1.060),
}

# Exact Table 3 of Travaglio et al. (2018, ApJ 854, 18, arXiv:1801.01929):
# (Solar_Lodders09, KEPLER_xi45, KEPLER_xi25, KEPLER_nocutoff, KEPLER_ertl, NuGrid)
TRV18_TAB3 = {
    "74Se":  (1.030e-09, 4.694e-10, 2.900e-10, 4.696e-10, 3.217e-10, 1.883e-09),
    "78Kr":  (4.273e-10, 8.208e-11, 5.191e-11, 8.209e-11, 5.790e-11, 3.276e-10),
    "84Sr":  (2.991e-10, 1.274e-10, 8.025e-11, 1.274e-10, 9.376e-11, 1.338e-10),
    "92Mo":  (9.722e-10, 4.817e-11, 4.529e-11, 4.818e-11, 4.449e-11, 2.306e-11),
    "94Mo":  (6.258e-10, 3.178e-11, 2.981e-11, 3.178e-11, 2.924e-11, 1.534e-11),
    "96Ru":  (2.603e-10, 1.331e-11, 1.259e-11, 1.331e-11, 1.235e-11, 6.775e-12),
    "98Ru":  (8.858e-11, 5.248e-12, 4.804e-12, 5.249e-12, 4.701e-12, 2.718e-12),
    "102Pd": (3.935e-11, 3.486e-12, 3.034e-12, 3.488e-12, 3.003e-12, 2.202e-12),
    "106Cd": (5.807e-11, 5.140e-12, 4.588e-12, 5.142e-12, 4.501e-12, 3.529e-12),
    "108Cd": (4.142e-11, 4.217e-12, 3.689e-12, 4.218e-12, 3.628e-12, 2.273e-12),
    "113In": (2.476e-11, 1.495e-12, 1.356e-12, 1.495e-12, 1.331e-12, 5.685e-13),
    "112Sn": (1.074e-10, 1.060e-11, 9.106e-12, 1.061e-11, 8.827e-12, 6.013e-12),
    "114Sn": (7.494e-11, 7.014e-12, 5.942e-12, 7.016e-12, 5.829e-12, 3.903e-12),
    "115Sn": (3.780e-11, 2.055e-12, 1.942e-12, 2.055e-12, 1.903e-12, 9.390e-13),
    "120Te": (1.643e-11, 1.434e-12, 1.241e-12, 1.435e-12, 1.187e-12, 8.873e-13),
    "124Xe": (2.377e-11, 3.507e-12, 2.913e-12, 3.508e-12, 2.740e-12, 2.024e-12),
    "126Xe": (2.071e-11, 2.911e-12, 2.406e-12, 2.912e-12, 2.332e-12, 1.979e-12),
    "130Ba": (1.740e-11, 4.755e-12, 3.624e-12, 4.757e-12, 3.456e-12, 3.958e-12),
    "132Ba": (1.683e-11, 3.713e-12, 2.790e-12, 3.715e-12, 2.707e-12, 3.186e-12),
    "138La": (1.428e-12, 5.518e-13, 4.302e-13, 5.521e-13, 3.806e-13, 5.501e-14),
    "136Ce": (8.095e-12, 9.219e-13, 7.293e-13, 9.222e-13, 7.109e-13, 6.147e-13),
    "138Ce": (1.104e-11, 1.156e-12, 9.275e-13, 1.157e-12, 8.976e-13, 8.967e-13),
    "144Sm": (3.155e-11, 4.448e-12, 3.522e-12, 4.450e-12, 3.545e-12, 5.222e-12),
    "152Gd": (2.898e-12, 2.913e-13, 2.790e-13, 2.913e-13, 2.686e-13, 1.393e-13),
    "156Dy": (9.864e-13, 9.542e-14, 7.213e-14, 9.545e-14, 8.230e-14, 6.064e-14),
    "158Dy": (1.695e-12, 1.383e-13, 1.157e-13, 1.385e-13, 1.148e-13, 8.593e-14),
    "162Er": (1.584e-12, 1.996e-13, 1.615e-13, 1.997e-13, 1.681e-13, 1.028e-13),
    "164Er": (1.847e-11, 1.115e-12, 1.048e-12, 1.116e-12, 1.020e-12, 7.288e-13),
    "168Yb": (1.381e-12, 2.114e-13, 1.705e-13, 2.119e-13, 1.692e-13, 1.858e-13),
    "174Hf": (1.430e-12, 2.471e-13, 2.049e-13, 2.482e-13, 1.955e-13, 1.670e-13),
    "180Ta": (1.282e-14, 1.358e-14, 9.225e-15, 1.358e-14, 7.716e-15, 3.864e-15),
    "180W":  (9.861e-13, 2.334e-13, 1.949e-13, 2.340e-13, 1.848e-13, 2.158e-13),
    "184Os": (5.040e-13, 1.689e-13, 1.344e-13, 1.693e-13, 1.324e-13, 2.234e-13),
    "190Pt": (1.041e-12, 8.680e-14, 7.500e-14, 8.697e-14, 7.223e-14, 6.595e-14),
    "196Hg": (5.369e-12, 1.245e-11, 9.223e-12, 1.248e-11, 8.476e-12, 1.114e-12),
}

# Exact Bisterzo et al. (2014, ApJ 787, 10, arXiv:1403.1764 Table 1 col 8): Lodders 2009 AGB s-process GCE fractions
AGB_S_DICT = {
    "94Mo": 0.010, "108Cd": 0.011, "113In": 0.0001, "114Sn": 0.001,
    "115Sn": 0.042, "152Gd": 0.866, "164Er": 0.834, "180Ta": 0.820, "180W": 0.045,
}


def main():
    t0 = time.time()
    N = len(P35)
    assert N == 35
    IDX = {iso: i for i, iso in enumerate(P35)}

    # 1. Shared Lodders 2009 GCE normalization & secondary transfer calibration
    max_norm_diff = max(
        abs(TRV15_GCE[iso][0] / TRV18_TAB3[iso][0] - TRV15_GCE[iso][1]) for iso in P35
    )
    print(f"[CHECK 1] TRV15 vs TRV18 Lodders 2009 GCE normalization max |diff| = {max_norm_diff:.4f}")
    assert max_norm_diff < 0.006

    def get_ccsn_col(col_idx, modern_nu=True):
        v = np.array([TRV18_TAB3[iso][col_idx] / TRV18_TAB3[iso][0] for iso in P35])
        v[IDX["180Ta"]] *= 0.35 * (0.49 / 0.84 if (modern_nu and col_idx < 5) else 1.0)
        if modern_nu and col_idx < 5:
            v[IDX["138La"]] *= (0.46 / 0.77)
        return v

    g_ccsn = get_ccsn_col(1, True)
    g_xi25 = get_ccsn_col(2, True)
    g_ertl = get_ccsn_col(4, True)
    g_nugrid = get_ccsn_col(5, False)
    g_sdia = np.array([TRV15_GCE[iso][0] / TRV18_TAB3[iso][0] for iso in P35])
    g_agb = np.array([AGB_S_DICT.get(iso, 0.0) for iso in P35])
    X_SUN = np.array([TRV18_TAB3[iso][0] for iso in P35])

    # Rauscher et al. (2002) IMF-averaged non-merger & S20 O-normalized production factors
    Xo_r02 = R02_DATA["16O"][0]
    bins = [(13, 17), (17, 20), (20, 23), (23, 28)]
    w_imf = np.array([(b[0]**(-1.35) - b[1]**(-1.35)) for b in bins])
    w_imf /= w_imf.sum()
    nonm_cols = [1, 2, 4, 5]
    Mo_nonm = sum(w_imf[k] * R02_DATA["16O"][c] for k, c in enumerate(nonm_cols))
    Mo_s20 = R02_DATA["16O"][3]

    P_nonm = np.zeros(N); P_s20 = np.zeros(N); eta_list = []
    for i, iso in enumerate(P35):
        Xi = R02_DATA[iso][0]
        Mi_nonm = sum(w_imf[k] * R02_DATA[iso][c] for k, c in enumerate(nonm_cols))
        P_nonm[i] = (Mi_nonm / Xi) / (Mo_nonm / Xo_r02)
        P_s20[i] = (R02_DATA[iso][3] / Xi) / (Mo_s20 / Xo_r02)
        if iso not in ("74Se", "78Kr", "84Sr", "138La", "180Ta", "196Hg"):
            eta_list.append((TRV18_TAB3[iso][1] / TRV18_TAB3[iso][0]) / P_nonm[i])

    eta_sec = float(np.median(eta_list))
    eta_q25, eta_q75 = np.percentile(eta_list, [25, 75])
    P_s20_iso = P_s20.copy(); P_s20_iso[IDX["180Ta"]] *= 0.35
    g_oc_s20 = eta_sec * P_s20_iso

    # Roberti et al. (2023) RIT15 & RAU20 cross-calibration onto identical GCE scale
    P_rit15_aspl = np.array([RIT15_ROBERTI23[iso][0] for iso in P35])
    P_rau20_aspl = np.array([RIT15_ROBERTI23[iso][1] for iso in P35])
    f_merg_rit15 = np.array([RIT15_ROBERTI23[iso][2] for iso in P35])
    conv_aspl_to_ag89 = float(np.median(P_s20 / P_rau20_aspl))
    eta_sec_aspl = eta_sec * conv_aspl_to_ag89
    P_rit15_iso = P_rit15_aspl.copy(); P_rit15_iso[IDX["180Ta"]] *= 0.35
    g_oc_rit15_mlt = eta_sec_aspl * P_rit15_iso
    print(f"[CHECK 1b] Empirical secondary GCE transfer eta_sec(AG89)={eta_sec:.3f} (IQR [{eta_q25:.3f},{eta_q75:.3f}]), Aspl09->AG89={conv_aspl_to_ag89:.4f} -> eta_sec(Aspl09)={eta_sec_aspl:.3f}")
    assert abs(eta_sec - 0.468) < 0.002
    assert abs(conv_aspl_to_ag89 - 1.681) < 0.01

    # 2. Odd-Z K/Cl/Sc stoichiometry in S20 (and Roberti et al. 2025 RIT15 comparison)
    print("\n[CHECK 2] S20 O-C merger odd-Z K/Cl/Sc co-production factors P(i/16O) (M_16O=2.205 Msun):")
    for el in ["35Cl", "39K", "41K", "45Sc"]:
        Xi = R02_DATA[el][0]
        p20 = (R02_DATA[el][3] / Xi) / (Mo_s20 / Xo_r02)
        pnm = np.mean([(R02_DATA[el][c] / Xi) / (R02_DATA["16O"][c] / Xo_r02) for c in nonm_cols])
        print(f"  {el:4s}: P_nonm={pnm:.3f}, P_S20={p20:.3f} ({p20/pnm:.2f}x) | f_OC=0.15: {0.85*pnm+0.15*p20:.2f}x(prim)/{0.85*pnm+0.15*eta_sec*p20:.2f}x(sec) | f_OC=0.50: {0.50*pnm+0.50*p20:.2f}x(prim)/{0.50*pnm+0.50*eta_sec*p20:.2f}x(sec)")
    assert abs((R02_DATA["35Cl"][3]/R02_DATA["35Cl"][0])/(Mo_s20/Xo_r02) - 14.332) < 0.01
    assert abs((R02_DATA["39K"][3]/R02_DATA["39K"][0])/(Mo_s20/Xo_r02) - 13.018) < 0.01

    # 3. Audit Martinet et al. (2026) default-rate asymmetry & Issa et al. (2025) Table 1 + non-uniform mixing
    theta_w7, theta_m25 = [], []
    for iso in P35:
        w7_ag, m_def, m_lo4, m_hi4 = MARTINET26_DEFAULT_AUDIT[iso]
        w7_lo, w7_hi, _ = BFMC_W7[iso]
        theta_w7.append(np.log(w7_ag / w7_lo) / np.log(w7_hi / w7_lo))
        if m_hi4 > m_lo4:
            theta_m25.append(np.clip(np.log(m_def / m_lo4) / np.log(m_hi4 / m_lo4), 0.0, 1.0))
    print(f"\n[CHECK 3a] Martinet et al. (2026) default-rate log-position theta = ln(def/lo)/ln(hi/lo):")
    print(f"  W7 (Fig. 2 only-(a,g) mid): range [{min(theta_w7):.2f}, {max(theta_w7):.2f}], 136Ce theta={theta_w7[IDX['136Ce']]:.2f} (hi/def={BFMC_W7['136Ce'][1]/MARTINET26_DEFAULT_AUDIT['136Ce'][0]:.2f}), 115Sn theta={theta_w7[IDX['115Sn']]:.2f}")
    print(f"  M25z01S4 (Fig. 4 Model A) : range [{min(theta_m25):.2f}, {max(theta_m25):.2f}], 136Ce Model A=10.20 (top of Fig. 4 band [3.54,10.20]; theta=0.69 inside Tab. 2 [3.4,16.5])")
    print(f"  M25z14                    : NO default-rate values tabulated or plotted anywhere in arXiv:2607.09208 -> requires covering [1/S, S] on transferred columns.")
    assert min(theta_w7) < 0.40 and max(theta_w7) > 0.73 and min(theta_m25) < 0.35 and max(theta_m25) > 0.99

    issa_cases = ["MLT", "1x", "3x", "10x", "50x", "GOSH", "StrGOSH", "Part", "StrPart"]
    issa_pub_means = [2.24, 2.58, 2.83, 2.89, 2.72, 2.06, 1.78, 2.13, 1.91]
    init_O = np.array([ISSA25_DATA[iso][0] for iso in P35])
    ISSA_OP = {lbl: np.array([ISSA25_DATA[iso][k+1] for iso in P35]) for k, lbl in enumerate(issa_cases)}
    print("\n[CHECK 3b] Issa et al. (2025, arXiv:2507.16965) Table 1 mean <OP> verification & non-uniform mixing ratios:")
    for lbl, pub in zip(issa_cases, issa_pub_means):
        calc = float(np.mean(ISSA_OP[lbl]))
        assert abs(calc - pub) < 0.006, f"Issa25 {lbl}: {calc} vs {pub}"
    spread_5 = float(np.mean(np.max([ISSA_OP[k] for k in issa_cases[:5]], axis=0) - np.min([ISSA_OP[k] for k in issa_cases[:5]], axis=0)))
    assert abs(spread_5 - 0.96) < 0.005
    print(f"  All 9 Table 1 <OP> means match to <0.006 dex; 5-case downturn mean spread = {spread_5:.3f} dex (Table/Fig: 0.96 dex).")
    for lbl in ["MLT", "1x", "3x", "10x", "50x"]:
        F_raw = 10.0**(init_O + ISSA_OP[lbl]) / X_SUN
        print(f"  Issa25 {lbl:3s} O-shell Xf/Xsun: 136Ce={F_raw[IDX['136Ce']]:5.1f}, 138Ce={F_raw[IDX['138Ce']]:4.1f}, 144Sm={F_raw[IDX['144Sm']]:5.1f}, 158Dy={F_raw[IDX['158Dy']]:4.1f}, 190Pt={F_raw[IDX['190Pt']]:4.1f} | 136Ce/144Sm={F_raw[IDX['136Ce']]/F_raw[IDX['144Sm']]:.2f}, 136Ce/190Pt={F_raw[IDX['136Ce']]/F_raw[IDX['190Pt']]:.2f}")

    # Build all 10 O-C merger GCE vectors (S20 + RIT15_MLT + 8 Issa25 non-uniform perturbations of RIT15 merger component)
    g_oc_all = {"S20": g_oc_s20, "RIT15_MLT": g_oc_rit15_mlt}
    for lbl in issa_cases[1:]:
        mult = 10.0**(ISSA_OP[lbl] - ISSA_OP["MLT"])
        g_oc_all[f"Issa_{lbl}"] = g_oc_rit15_mlt * ((1.0 - f_merg_rit15) + f_merg_rit15 * mult)
    all_oc_list = list(g_oc_all.values())

    # Low-Z rotating star M25z01S4 (exact published [lo, hi] from Martinet 2026 Table 2 + Fig. 1 for 138La/138Ce)
    f_Z = 0.001 / 0.014
    M_p, M_CO, Y_O, M_ini = 2.93, 7.61, 4.56, 25.0
    denom_O = Y_O / 6.59e-3 - f_Z * M_ini
    g_rot_mid = np.zeros(N); g_rot_lo = np.zeros(N); g_rot_hi = np.zeros(N)
    for i, iso in enumerate(P35):
        if iso in BFMC_M25Z01S4: lo, hi, _ = BFMC_M25Z01S4[iso]
        else: lo, hi = BFMC_FIG1_EXTRA["M25z01S4"][iso]
        g_rot_mid[i] = max(0.0, (np.sqrt(lo * hi) * M_p - f_Z * M_CO) / denom_O)
        g_rot_lo[i]  = max(0.0, (lo * M_p - f_Z * M_CO) / denom_O)
        g_rot_hi[i]  = max(0.0, (hi * M_p - f_Z * M_CO) / denom_O)

    # Nuclear uncertainty envelopes
    mc_ccsn_dn = np.array([min(MC_KEP15[iso][0], MC_KEP25[iso][0]) for iso in P35])
    mc_ccsn_up = np.array([max(MC_KEP15[iso][1], MC_KEP25[iso][1]) for iso in P35])
    mc_snia_dn = np.array([MC_SNIA[iso][0] for iso in P35])
    mc_snia_up = np.array([MC_SNIA[iso][1] for iso in P35])
    bfmc_ccsn_sp = np.array([BFMC_M25Z14[iso][2] if iso in BFMC_M25Z14 else BFMC_W7[iso][2] for iso in P35])
    bfmc_snia_sp = np.array([BFMC_W7[iso][2] for iso in P35])

    def build_matrices(oc_vecs, nuc_mode, ccsn_vec=None, kappa_rot=2.08):
        gc = g_ccsn if ccsn_vec is None else ccsn_vec
        gs = g_sdia
        gr_m, gr_l, gr_h = kappa_rot * g_rot_mid, kappa_rot * g_rot_lo, kappa_rot * g_rot_hi
        if nuc_mode == "nominal":
            dc, uc, ds, us, dl_r, dh_r = np.ones(N), np.ones(N), np.ones(N), np.ones(N), gr_m, gr_m
        elif nuc_mode == "mc2016":
            dc, uc, ds, us, dl_r, dh_r = mc_ccsn_dn, mc_ccsn_up, mc_snia_dn, mc_snia_up, gr_m*mc_ccsn_dn, gr_m*mc_ccsn_up
        elif nuc_mode == "bfmc_covering":
            dc, uc, ds, us, dl_r, dh_r = 1.0/bfmc_ccsn_sp, bfmc_ccsn_sp, 1.0/bfmc_snia_sp, bfmc_snia_sp, gr_l, gr_h
        elif nuc_mode == "outer_covering":
            dc, uc = np.minimum(1.0/bfmc_ccsn_sp, mc_ccsn_dn), np.maximum(bfmc_ccsn_sp, mc_ccsn_up)
            ds, us = np.minimum(1.0/bfmc_snia_sp, mc_snia_dn), np.maximum(bfmc_snia_sp, mc_snia_up)
            dl_r, dh_r = np.minimum(gr_l, gr_m*mc_ccsn_dn), np.maximum(gr_h, gr_m*mc_ccsn_up)
        elif nuc_mode == "union_covering":
            dc, uc, ds, us = mc_ccsn_dn/bfmc_ccsn_sp, mc_ccsn_up*bfmc_ccsn_sp, mc_snia_dn/bfmc_snia_sp, mc_snia_up*bfmc_snia_sp
            dl_r, dh_r = gr_l*mc_ccsn_dn, gr_h*mc_ccsn_up
        elif nuc_mode == "bfmc_centered":
            dc, uc, ds, us, dl_r, dh_r = bfmc_ccsn_sp**(-0.5), bfmc_ccsn_sp**(0.5), bfmc_snia_sp**(-0.5), bfmc_snia_sp**(0.5), gr_l, gr_h
        elif nuc_mode == "union_centered":
            dc, uc = mc_ccsn_dn*bfmc_ccsn_sp**(-0.5), mc_ccsn_up*bfmc_ccsn_sp**(0.5)
            ds, us = mc_snia_dn*bfmc_snia_sp**(-0.5), mc_snia_up*bfmc_snia_sp**(0.5)
            dl_r, dh_r = gr_l*mc_ccsn_dn, gr_h*mc_ccsn_up
        else:
            raise ValueError(nuc_mode)
        G_lo = np.column_stack([gc*dc] + [v*dc for v in oc_vecs] + [dl_r, gs*ds])
        G_hi = np.column_stack([gc*uc] + [v*uc for v in oc_vecs] + [dh_r, gs*us])
        return G_lo, G_hi

    def solve_minimax(oc_vecs, nuc_mode, sidx, f_sd_max, f_oc_max, f_rot_max, o16_cap=1.0, ccsn_vec=None, kappa_rot=2.08):
        G_lo, G_hi = build_matrices(oc_vecs, nuc_mode, ccsn_vec, kappa_rot)
        K = len(oc_vecs); nvar = K + 3
        bounds = [(0.0, o16_cap)] + [(0.0, f_oc_max)]*K + [(0.0, f_rot_max), (0.0, f_sd_max)]
        A_o = np.zeros((2, nvar))
        A_o[0, :K+2] = 1.0
        A_o[1, 1:K+1] = 1.0
        b_o = np.array([o16_cap, f_oc_max])
        def ok(R):
            A_ub = np.vstack([-G_hi[sidx], G_lo[sidx], A_o])
            b_ub = np.concatenate([g_agb[sidx] - 1.0/R, R - g_agb[sidx], b_o])
            return linprog(np.zeros(nvar), A_ub=A_ub, b_ub=b_ub, bounds=bounds, method="highs")
        lo, hi = 1.0, 1.0
        while not ok(hi).success:
            hi *= 2.0
            if hi > 1e4: return np.inf, None, ([], [])
        for _ in range(38):
            mid = 0.5*(lo+hi)
            if ok(mid).success: hi = mid
            else: lo = mid
        w = ok(hi*(1.0 + 1e-8)).x
        yh = g_agb[sidx] + G_hi[sidx] @ w
        yl = g_agb[sidx] + G_lo[sidx] @ w
        low_a = sorted([(P35[sidx[j]], float(yh[j])) for j in range(len(sidx)) if yh[j] <= 1.0/hi * 1.02], key=lambda x: x[1])
        hi_a  = sorted([(P35[sidx[j]], float(yl[j])) for j in range(len(sidx)) if yl[j] >= hi * 0.98], key=lambda x: -x[1])
        return float(hi), w, (low_a, hi_a)

    def farkas_dual(oc_vecs, nuc_mode, sidx, R_t, f_sd_max, f_oc_max, f_rot_max, o16_cap=1.0, kappa_rot=2.08):
        G_lo, G_hi = build_matrices(oc_vecs, nuc_mode, None, kappa_rot)
        K = len(oc_vecs); nvar = K + 3; m = len(sidx)
        caps = np.zeros((4, nvar + 1))
        caps[0, :K+2] = 1.0
        caps[1, 1:K+1] = 1.0
        caps[2, K+1] = 1.0
        caps[3, K+2] = 1.0
        A_ub = np.vstack([
            np.column_stack([-G_hi[sidx], -np.ones(m)]),
            np.column_stack([ G_lo[sidx], -np.ones(m)]),
            caps,
        ])
        b_ub = np.concatenate([g_agb[sidx] - 1.0/R_t, R_t - g_agb[sidx], [o16_cap, f_oc_max, f_rot_max, f_sd_max]])
        c = np.zeros(nvar + 1); c[-1] = 1.0
        res = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=[(0, None)]*(nvar+1), method="highs")
        lam = np.maximum(0.0, -res.ineqlin.marginals)
        if res.fun > 1e-9:
            dA = lam @ A_ub[:, :nvar]
            db = float(lam @ b_ub)
            assert dA.min() >= -1e-11, f"Farkas dual A violated: {dA.min()}"
            assert abs(db + res.fun) < 1e-8, f"Strong duality gap: {db} vs {-res.fun}"
            alo = [(P35[sidx[j]], round(float(lam[j]), 3)) for j in range(m) if lam[j] > 1e-3]
            ahi = [(P35[sidx[j]], round(float(lam[m+j]), 3)) for j in range(m) if lam[m+j] > 1e-3]
            return float(res.fun), alo, ahi, np.round(lam[2*m:], 3), float(dA.min()), db
        return 0.0, [], [], None, 0.0, 0.0

    def min_f_sd_direct(oc_vecs, nuc_mode, sidx, R_t, f_oc_max, f_rot_max, o16_cap=1.0, kappa_rot=2.08):
        G_lo, G_hi = build_matrices(oc_vecs, nuc_mode, None, kappa_rot)
        K = len(oc_vecs); nvar = K + 3
        c = np.zeros(nvar); c[-1] = 1.0
        bounds = [(0.0, o16_cap)] + [(0.0, f_oc_max)]*K + [(0.0, f_rot_max), (0.0, 1.0)]
        A_o = np.zeros((2, nvar))
        A_o[0, :K+2] = 1.0; A_o[1, 1:K+1] = 1.0
        b_o = np.array([o16_cap, f_oc_max])
        A_ub = np.vstack([-G_hi[sidx], G_lo[sidx], A_o])
        b_ub = np.concatenate([g_agb[sidx] - 1.0/R_t, R_t - g_agb[sidx], b_o])
        res = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=bounds, method="highs")
        return float(res.fun) if res.success else np.nan

    SUB_ALL35 = list(range(N))
    SUB_PURE29 = [i for i, iso in enumerate(P35) if iso not in ("113In","115Sn","138La","152Gd","164Er","180Ta")]
    SUB_GE102_ALL = [i for i, iso in enumerate(P35) if i >= IDX["102Pd"]]
    SUB_GE102 = [i for i, iso in enumerate(P35) if i >= IDX["102Pd"] and iso not in ("113In","115Sn","138La","152Gd","164Er","180Ta")]
    SUB_GE136 = [i for i, iso in enumerate(P35) if i >= IDX["136Ce"] and iso not in ("138La","152Gd","164Er","180Ta")]

    # 4. Reproduce BOTH reviewer checks explicitly
    print("\n[CHECK 4] Exact Reproduction of Reviewer Checks on Issue #12688")
    r_s20_bc, _, _ = solve_minimax([g_oc_s20], "bfmc_centered", SUB_GE136, 0.06, 0.50, 0.20)
    r_s20_uc, _, _ = solve_minimax([g_oc_s20], "union_centered", SUB_GE136, 0.06, 0.50, 0.20)
    r_s20_bv, _, _ = solve_minimax([g_oc_s20], "bfmc_covering", SUB_GE136, 0.06, 0.50, 0.20)
    r_s20_uv, _, _ = solve_minimax([g_oc_s20], "union_covering", SUB_GE136, 0.06, 0.50, 0.20)
    go_s20_15ce = g_oc_s20.copy(); go_s20_15ce[IDX["136Ce"]] *= 1.5
    r_s20_15ce, _, _ = solve_minimax([go_s20_15ce], "union_centered", SUB_GE136, 0.06, 0.50, 0.20)
    print(f"  Request 1 (S20 A>=136p): centered BFMC/Union = {r_s20_bc:.3f}/{r_s20_uc:.3f} -> covering [1/S,S] = {r_s20_bv:.3f}/{r_s20_uv:.3f}")
    print(f"  Request 2 (S20 +1.5x 136Ce only, union_centered A>=136p): R* = {r_s20_15ce:.3f} (reviewer: 1.91)")
    assert abs(r_s20_bc - 2.882) < 0.003 and abs(r_s20_uc - 2.279) < 0.003
    assert abs(r_s20_bv - 1.750) < 0.002 and abs(r_s20_uv - 1.199) < 0.002
    assert abs(r_s20_15ce - 1.913) < 0.003

    # 5. Theorem 1: Envelope- and Merger-Resolved Minimax R*
    print("\n[THEOREM 1] Envelope- and Merger-Resolved Minimax R* (f_SD<=0.06, f_rot<=0.20 unless noted)")
    for mtag, oclist, fsd, foc, frot, modes in [
        ("Baseline CCSN+AGB only", [g_oc_s20], 0.00, 0.00, 0.00, ["nominal"]),
        ("S20 (f_OC<=0.50)",       [g_oc_s20], 0.06, 0.50, 0.20, ["nominal","mc2016","bfmc_covering","outer_covering","union_covering","bfmc_centered","union_centered"]),
        ("S20 (K/Sc f_OC<=0.15)",  [g_oc_s20], 0.06, 0.15, 0.20, ["mc2016","bfmc_covering","union_covering","bfmc_centered","union_centered"]),
        ("RIT15 MLT (f_OC<=0.50)", [g_oc_rit15_mlt], 0.06, 0.50, 0.20, ["nominal","mc2016","bfmc_covering","union_covering","bfmc_centered","union_centered"]),
        ("Issa25 1x (f_OC<=0.50)", [g_oc_all["Issa_1x"]], 0.06, 0.50, 0.20, ["mc2016","bfmc_covering","union_covering"]),
        ("Issa25 3x (f_OC<=0.50)", [g_oc_all["Issa_3x"]], 0.06, 0.50, 0.20, ["mc2016","bfmc_covering","union_covering"]),
        ("Issa25 10x (f_OC<=0.50)",[g_oc_all["Issa_10x"]], 0.06, 0.50, 0.20, ["mc2016","bfmc_covering","union_covering"]),
        ("Issa25 50x (f_OC<=0.50)",[g_oc_all["Issa_50x"]], 0.06, 0.50, 0.20, ["mc2016","bfmc_covering","union_covering"]),
        ("Issa25 GOSH (f_OC<=0.50)",    [g_oc_all["Issa_GOSH"]], 0.06, 0.50, 0.20, ["bfmc_covering","union_covering"]),
        ("Issa25 StrGOSH (f_OC<=0.50)", [g_oc_all["Issa_StrGOSH"]], 0.06, 0.50, 0.20, ["bfmc_covering","union_covering"]),
        ("Issa25 Part (f_OC<=0.50)",    [g_oc_all["Issa_Part"]], 0.06, 0.50, 0.20, ["bfmc_covering","union_covering"]),
        ("Issa25 StrPart (f_OC<=0.50)", [g_oc_all["Issa_StrPart"]], 0.06, 0.50, 0.20, ["bfmc_covering","union_covering"]),
        ("ConvexHull10 (OC<=0.50)",all_oc_list, 0.06, 0.50, 0.20, ["nominal","mc2016","bfmc_covering","outer_covering","union_covering","bfmc_centered","union_centered"]),
        ("ConvexHull10 (OC<=0.15)",all_oc_list, 0.06, 0.15, 0.20, ["nominal","mc2016","bfmc_covering","union_covering","bfmc_centered","union_centered"]),
    ]:
        print(f"  -- {mtag} --")
        for nm in modes:
            ra, _, _ = solve_minimax(oclist, nm, SUB_ALL35, fsd, foc, frot)
            rp, _, ap = solve_minimax(oclist, nm, SUB_PURE29, fsd, foc, frot)
            r102a, _, a102a = solve_minimax(oclist, nm, SUB_GE102_ALL, fsd, foc, frot)
            r102p, _, _ = solve_minimax(oclist, nm, SUB_GE102, fsd, foc, frot)
            r136, _, a136 = solve_minimax(oclist, nm, SUB_GE136, fsd, foc, frot)
            bp = ap[0][0][0] if ap[0] else "-"
            b136 = a136[0][0][0] if a136[0] else "-"
            print(f"    {nm:15s} | ALL35={ra:6.3f} | P29={rp:6.3f}({bp:4s}) | >=102a={r102a:6.3f} | >=102p={r102p:5.3f} | >=136p={r136:5.3f}({b136:5s})")

    # Assert key Theorem 1 invariants
    assert solve_minimax(all_oc_list, "union_covering", SUB_PURE29, 0.06, 0.50, 0.20)[0] > 2.52
    assert solve_minimax(all_oc_list, "bfmc_covering", SUB_PURE29, 0.06, 0.50, 0.20)[0] > 3.35
    assert solve_minimax(all_oc_list, "mc2016", SUB_GE136, 0.06, 0.50, 0.20)[0] > 2.32
    assert solve_minimax(all_oc_list, "bfmc_covering", SUB_GE136, 0.06, 0.15, 0.20)[0] > 2.69
    for lbl in ["RIT15_MLT", "Issa_1x", "Issa_3x", "Issa_10x", "Issa_50x", "Issa_GOSH", "Issa_StrGOSH", "Issa_Part", "Issa_StrPart"]:
        assert solve_minimax([g_oc_all[lbl]], "bfmc_covering", SUB_GE136, 0.06, 0.50, 0.20)[0] > 2.65

    # Raw Issa25 O-shell free-amplitude check (no O16 or f_OC cap on OC!)
    print("\n[THEOREM 1b] Raw Issa25 O-Shell Yields with Completely Free Amplitude w_OC >= 0")
    for lbl in ["MLT", "1x", "3x", "10x", "50x", "GOSH", "StrGOSH", "Part", "StrPart"]:
        raw = 10.0**(init_O + ISSA_OP[lbl]) / X_SUN
        raw[IDX["180Ta"]] *= 0.35
        raw_norm = raw / raw[IDX["144Sm"]]
        row_s = []
        for nm in ["mc2016", "bfmc_covering", "union_covering"]:
            G_lo, G_hi = build_matrices([raw_norm], nm)
            vals = []
            for sidx in [SUB_PURE29, SUB_GE136]:
                def ok_free(R):
                    A_ub = np.vstack([-G_hi[sidx], G_lo[sidx], [[1., 0., 1., 0.]]])
                    b_ub = np.concatenate([g_agb[sidx]-1./R, R-g_agb[sidx], [1.0]])
                    return linprog(np.zeros(4), A_ub=A_ub, b_ub=b_ub, bounds=[(0,1),(0,None),(0,0.20),(0,0.06)], method="highs")
                lo, hi = 1.0, 1.0
                while not ok_free(hi).success: hi *= 2.0
                for _ in range(38):
                    m = 0.5*(lo+hi)
                    if ok_free(m).success: hi = m
                    else: lo = m
                vals.append(hi)
            row_s.append(f"{nm}:P29={vals[0]:.3f}/136p={vals[1]:.3f}")
            if nm == "union_covering":
                assert vals[0] > 3.23  # PURE29 strictly obstructed even with unconstrained O-shell amplitude!
        print(f"  RAW Issa_{lbl:7s} | " + " | ".join(row_s))

    # Full 35-nuclide homogeneous July 2026 TALYS 3-site unconstrained shape test (Table 2 + Fig. 1, zero transfer!)
    print("\n[THEOREM 1c] Full 35-Nuclide Homogeneous July 2026 TALYS 3-Site Unconstrained Shape Test (zero transfer)")
    M_lo_35 = np.zeros((N, 3)); M_hi_35 = np.zeros((N, 3))
    for i, iso in enumerate(P35):
        lo14, hi14 = BFMC_M25Z14[iso][:2] if iso in BFMC_M25Z14 else BFMC_FIG1_EXTRA["M25z14"][iso]
        lo01, hi01 = BFMC_M25Z01S4[iso][:2] if iso in BFMC_M25Z01S4 else BFMC_FIG1_EXTRA["M25z01S4"][iso]
        if iso == "152Gd": lo01, hi01 = BFMC_FIG1_EXTRA["M25z01S4"]["152Gd_fig1"]
        low7, hiw7 = BFMC_W7[iso][:2]
        M_lo_35[i] = [lo14, lo01, low7]; M_hi_35[i] = [hi14, hi01, hiw7]
    for lbl, sidx in [("ALL35+AGB", SUB_ALL35), ("PURE29", SUB_PURE29), ("A>=102_all", SUB_GE102_ALL), ("A>=102_pure", SUB_GE102), ("A>=136_pure", SUB_GE136)]:
        Alo, Ahi, agb_v = M_lo_35[sidx], M_hi_35[sidx], g_agb[sidx]
        def chk3(R):
            return linprog(np.zeros(3), A_ub=np.vstack([-Ahi, Alo]), b_ub=np.concatenate([agb_v-1./R, R-agb_v]), bounds=[(0,None)]*3, method="highs")
        lo, hi = 1.0, 1.0
        while not chk3(hi).success: hi *= 2.0
        for _ in range(38):
            m = 0.5*(lo+hi)
            if chk3(m).success: hi = m
            else: lo = m
        print(f"  TALYS 3-site {lbl:12s}: R* = {hi:.3f}")
        if lbl == "PURE29": assert abs(hi - 2.219) < 0.01
        if lbl == "A>=136_pure": assert abs(hi - 1.359) < 0.01

    # Exact Farkas Dual Certificates for surviving obstructions at R=2.0
    print("\n[FARKAS DUALS] Machine-Precision Infeasibility Certificates at R=2.0 (f_SD<=0.06, f_rot<=0.20)")
    for tag, oclist, nm, sl, sidx, foc in [
        ("S20 (OC<=0.50)",          [g_oc_s20],                 "union_covering", "PURE29",       SUB_PURE29,    0.50),
        ("S20 (OC<=0.50)",          [g_oc_s20],                 "union_covering", "A>=102(all)",  SUB_GE102_ALL, 0.50),
        ("S20 (OC<=0.50)",          [g_oc_s20],                 "mc2016",         "A>=136(pure)", SUB_GE136,     0.50),
        ("S20 (OC<=0.15)",          [g_oc_s20],                 "bfmc_covering",  "A>=136(pure)", SUB_GE136,     0.15),
        ("RIT15_MLT (OC<=0.50)",    [g_oc_rit15_mlt],           "bfmc_covering",  "A>=136(pure)", SUB_GE136,     0.50),
        ("RIT15_MLT (OC<=0.50)",    [g_oc_rit15_mlt],           "union_covering", "A>=136(pure)", SUB_GE136,     0.50),
        ("Issa_3x (OC<=0.50)",      [g_oc_all["Issa_3x"]],      "bfmc_covering",  "A>=136(pure)", SUB_GE136,     0.50),
        ("Issa_3x (OC<=0.50)",      [g_oc_all["Issa_3x"]],      "union_covering", "A>=136(pure)", SUB_GE136,     0.50),
        ("Issa_10x (OC<=0.50)",     [g_oc_all["Issa_10x"]],     "bfmc_covering",  "A>=136(pure)", SUB_GE136,     0.50),
        ("Issa_50x (OC<=0.50)",     [g_oc_all["Issa_50x"]],     "union_covering", "A>=136(pure)", SUB_GE136,     0.50),
        ("ConvexHull10 (OC<=0.50)", all_oc_list,                "bfmc_covering",  "PURE29",       SUB_PURE29,    0.50),
        ("ConvexHull10 (OC<=0.50)", all_oc_list,                "union_covering", "PURE29",       SUB_PURE29,    0.50),
        ("ConvexHull10 (OC<=0.50)", all_oc_list,                "mc2016",         "A>=136(pure)", SUB_GE136,     0.50),
        ("ConvexHull10 (OC<=0.15)", all_oc_list,                "bfmc_covering",  "A>=136(pure)", SUB_GE136,     0.15),
    ]:
        t2, alo, ahi, lcap, dAmin, db = farkas_dual(oclist, nm, sidx, 2.0, 0.06, foc, 0.20)
        assert t2 > 0.02
        print(f"  {tag:24s} | {nm:14s} | {sl:12s} | t*={t2:.4f} | min(lA)={dAmin:+.1e} | LOW={alo} | HI={ahi} | Caps={lcap}")

    # Robustness: explodability variants (xi25, ertl, NuGrid), generous f_SD_ref=0.70, +20% O16, taggart19
    print("\n[ROBUSTNESS] Explodability Variants, f_SD_ref=0.70 (0.0857), +20% O16, & taggart19 (k=23.2)")
    for rlbl, oclist, nm, sidx, fsd, foc, o16c, cvec, kr in [
        ("ConvexHull10 PURE29 xi25    union_cov", all_oc_list, "union_covering", SUB_PURE29, 0.06, 0.50, 1.0, g_xi25, 2.08),
        ("ConvexHull10 PURE29 ertl    union_cov", all_oc_list, "union_covering", SUB_PURE29, 0.06, 0.50, 1.0, g_ertl, 2.08),
        ("ConvexHull10 PURE29 NuGrid  union_cov", all_oc_list, "union_covering", SUB_PURE29, 0.06, 0.50, 1.0, g_nugrid, 2.08),
        ("ConvexHull10 PURE29 fSD=.086 union_cov",all_oc_list, "union_covering", SUB_PURE29, 0.06/0.70, 0.50, 1.0, None, 2.08),
        ("ConvexHull10 PURE29 +20%O16 union_cov", all_oc_list, "union_covering", SUB_PURE29, 0.06, 0.50, 1.20, None, 2.08),
        ("ConvexHull10 PURE29 tagg19  bfmc_cov",  all_oc_list, "bfmc_covering",  SUB_PURE29, 0.06, 0.50, 1.0, None, 23.17),
        ("ConvexHull10 136p   fSD=.086 OC.15 bc", all_oc_list, "bfmc_covering",  SUB_GE136,  0.06/0.70, 0.15, 1.0, None, 2.08),
        ("ConvexHull10 136p   +20%O16  OC.15 bc", all_oc_list, "bfmc_covering",  SUB_GE136,  0.06, 0.15, 1.20, None, 2.08),
        ("Issa_3x      136p   fSD=.086 OC.50 bc", [g_oc_all["Issa_3x"]], "bfmc_covering", SUB_GE136, 0.06/0.70, 0.50, 1.0, None, 2.08),
        ("Issa_3x      136p   +20%O16  OC.50 bc", [g_oc_all["Issa_3x"]], "bfmc_covering", SUB_GE136, 0.06, 0.50, 1.20, None, 2.08),
    ]:
        rv, _, av = solve_minimax(oclist, nm, sidx, fsd, foc, 0.20, o16c, cvec, kr)
        print(f"  {rlbl:42s}: R* = {rv:.3f} (low: {av[0][0][0] if av[0] else '-'})")

    # 6. Theorem 2: Exact Direct-LP 2D (f_SD, f_OC) Phase Boundary
    print("\n[THEOREM 2] Exact Direct-LP Critical f_SD Phase Boundary (A>=136 pure, f_rot<=0.20)")
    phase = {}
    for mname, oclist in [
        ("S20",          [g_oc_s20]),
        ("RIT15_MLT",    [g_oc_rit15_mlt]),
        ("Issa_3x",      [g_oc_all["Issa_3x"]]),
        ("Issa_10x",     [g_oc_all["Issa_10x"]]),
        ("ConvexHull10", all_oc_list),
    ]:
        print(f"  >>> {mname}")
        for nm in ["mc2016", "bfmc_covering", "union_covering", "bfmc_centered", "union_centered"]:
            row = []
            for foc_cap in [0.00, 0.15, 0.50]:
                pair = []
                for Rt in [2.0, 3.0]:
                    fc = min_f_sd_direct(oclist, nm, SUB_GE136, Rt, foc_cap, 0.20)
                    phase[(mname, nm, foc_cap, Rt)] = fc
                    pair.append("INFEAS" if np.isnan(fc) else f"{fc:.3f}")
                row.append(f"OC<={foc_cap:.2f}:{pair[0]:6s}/{pair[1]:6s}")
            print(f"    {nm:15s} | " + " | ".join(row))
    assert abs(phase[("S20", "bfmc_covering", 0.00, 2.0)] - 0.536) < 0.003
    assert abs(phase[("S20", "bfmc_covering", 0.15, 2.0)] - 0.167) < 0.003
    assert abs(phase[("S20", "bfmc_covering", 0.50, 2.0)] - 0.005) < 0.003
    assert abs(phase[("S20", "union_covering", 0.15, 2.0)] - 0.037) < 0.003
    assert abs(phase[("ConvexHull10", "mc2016", 0.50, 2.0)] - 0.159) < 0.003
    assert abs(phase[("ConvexHull10", "bfmc_covering", 0.15, 2.0)] - 0.167) < 0.003
    assert abs(phase[("Issa_3x", "bfmc_covering", 0.50, 2.0)] - 0.206) < 0.003
    assert abs(phase[("Issa_10x", "bfmc_covering", 0.50, 2.0)] - 0.184) < 0.003

    # 7. Theorem 3: April 2026 146Sm/144Sm Chronometer (S20 exact + model-independent lower bound for RIT15/Issa25)
    print("\n[THEOREM 3] April 2026 146Sm/144Sm Chronometer (Soos et al. 2604.00719)")
    R_ESS, T_Gal = 8.28e-3, 8500.0
    P_Ia_RATH, P_Ia_R13 = 0.347, 0.835
    f_Gd_R13 = P_Ia_R13 / P_Ia_RATH
    P_s15 = (R02_DATA["146Sm"][1] / R02_DATA["144Sm"][1]) * (144.0 / 146.0)
    P_s20_sm = (R02_DATA["146Sm"][3] / R02_DATA["144Sm"][3]) * (144.0 / 146.0)
    P_s21 = (R02_DATA["146Sm"][4] / R02_DATA["144Sm"][4]) * (144.0 / 146.0)
    P_s25 = (R02_DATA["146Sm"][5] / R02_DATA["144Sm"][5]) * (144.0 / 146.0)
    w3 = np.array([13**-1.35 - 17**-1.35, 20**-1.35 - 23**-1.35, 23**-1.35 - 28**-1.35])
    w3 /= w3.sum()
    P_cc_RATH = float(w3[0]*P_s15 + w3[1]*P_s21 + w3[2]*P_s25)
    tau_26, tau_chiera, tau_marks = 103.5, 92.0/np.log(2.0), 103.0/np.log(2.0)
    P_req_best = R_ESS * T_Gal / (2.3 * tau_26)
    P_req_maxK = R_ESS * T_Gal / (5.7 * tau_26)
    phi_max_ia_best = (P_Ia_RATH - P_req_best) / (P_Ia_RATH - P_s20_sm)
    phi_max_cc_R13_best = (P_cc_RATH*f_Gd_R13 - P_req_best) / ((P_cc_RATH - P_s20_sm)*f_Gd_R13)
    phi_max_ia_R13_best = (P_Ia_R13 - P_req_best) / (P_Ia_R13 - P_s20_sm*f_Gd_R13)
    print(f"  R02 P(146Sm/144Sm): S15={P_s15:.4f}, S21={P_s21:.4f}, S25={P_s25:.4f} -> IMF nonm={P_cc_RATH:.4f}; S20(OC)={P_s20_sm:.4f}")
    print(f"  P_req(dt=0): Tang25(K=2.3)={P_req_best:.3f}, Tang25(K=5.7)={P_req_maxK:.3f}, Chiera24(K=2.3)={R_ESS*T_Gal/(2.3*tau_chiera):.3f}, Marks14(K=2.3)={R_ESS*T_Gal/(2.3*tau_marks):.3f}")
    print(f"  S20 max 144Sm share phi_OC_max (K=2.3, Tang25): vs SD-Ia(RATH)={phi_max_ia_best:.3f}, vs CCSN(2.41x)={phi_max_cc_R13_best:.3f}, vs SD-Ia(R13)={phi_max_ia_R13_best:.3f}")
    assert abs(P_s20_sm - 0.0332) < 0.0002 and abs(P_cc_RATH - 0.1732) < 0.001 and abs(P_req_best - 0.2957) < 0.002

    iSm = IDX["144Sm"]
    print("  Direct S20 evaluation (P_OC=0.0332):")
    for slbl, wcc, foc, frot, fsd in [
        ("TRV15 SD-Ia (f_SD=0.70)",         1.00, 0.00, 0.00, 0.70),
        ("S20 Crisis (f_SD=0.06, f_OC=0.50)", 0.30, 0.50, 0.20, 0.06),
        ("S20 K/Sc   (f_SD=0.06, f_OC=0.15)", 0.65, 0.15, 0.20, 0.06),
    ]:
        c_cc, c_oc, c_rt, c_sd = wcc*g_ccsn[iSm], foc*g_oc_s20[iSm], frot*2.08*g_rot_mid[iSm], fsd*g_sdia[iSm]
        tot = c_cc + c_oc + c_rt + c_sd
        Peff = ((c_cc + c_rt)*P_cc_RATH + c_oc*P_s20_sm + c_sd*P_Ia_RATH) / tot
        ism23 = Peff * 2.3 * tau_26 / T_Gal
        ism57 = Peff * 5.7 * tau_26 / T_Gal
        ism23_R13 = Peff * f_Gd_R13 * 2.3 * tau_26 / T_Gal
        ism23_M14 = Peff * 2.3 * tau_marks / T_Gal
        print(f"    {slbl:36s}: phi_OC={c_oc/tot:.3f}, P_eff={Peff:.3f} | ISM(K=2.3)={ism23*1e3:.2f}e-3 (K=5.7:{ism57*1e3:.2f}e-3, 2.41x/2.3:{ism23_R13*1e3:.2f}e-3, M14/2.3:{ism23_M14*1e3:.2f}e-3)")

    print("  Model-independent required P_OC_min(146Sm/144Sm) for ANY O-C merger supplying phi_OC of 144Sm (f_SD=0.06, f_rot=0.20):")
    for mname in ["S20", "RIT15_MLT", "Issa_1x", "Issa_3x", "Issa_10x", "Issa_50x"]:
        for foc in [0.15, 0.50]:
            wcc = 1.0 - foc - 0.20
            c_cc, c_oc, c_rt, c_sd = wcc*g_ccsn[iSm], foc*g_oc_all[mname][iSm], 0.20*2.08*g_rot_mid[iSm], 0.06*g_sdia[iSm]
            tot = c_cc + c_oc + c_rt + c_sd
            phi_oc = c_oc / tot
            P_min23 = (P_req_best * tot - (c_cc + c_rt)*P_cc_RATH - c_sd*P_Ia_RATH) / c_oc
            P_min57 = (P_req_maxK * tot - (c_cc + c_rt)*P_cc_RATH - c_sd*P_Ia_RATH) / c_oc
            print(f"    {mname:10s} f_OC={foc:.2f}: y(144Sm)={tot:5.3f}, phi_OC={phi_oc:.3f} | P_OC_min(K=2.3)={P_min23:.3f} ({P_min23/P_s20_sm:4.1f}x S20), P_OC_min(K=5.7)={P_min57:.3f}")
            if foc == 0.50: assert P_min23 > 0.295
    # Sensitivity check on P_OC_min(K=2.3) across Issa 3x-10x: P_rot=0.347, non-OC*2.41 (R13), and 1-sigma (R_ESS, tau_146)
    P_req_1s = (8.28 - 0.44)*1e-3 * T_Gal / (2.3 * (103.5 + 10.7))
    print("  Sensitivity of P_OC_min(K=2.3) for Issa_3x/10x (P_rot=0.347, all non-OC*2.41 [R13], 1-sigma R_ESS/tau):")
    for mname in ["Issa_3x", "Issa_10x"]:
        for foc in [0.15, 0.50]:
            wcc = 1.0 - foc - 0.20
            c_cc, c_oc, c_rt, c_sd = wcc*g_ccsn[iSm], foc*g_oc_all[mname][iSm], 0.20*2.08*g_rot_mid[iSm], 0.06*g_sdia[iSm]
            tot = c_cc + c_oc + c_rt + c_sd
            p_rot = (P_req_best*tot - c_cc*P_cc_RATH - c_rt*P_Ia_RATH - c_sd*P_Ia_RATH)/c_oc
            p_r13 = (P_req_best*tot - (c_cc+c_rt)*(P_cc_RATH*f_Gd_R13) - c_sd*P_Ia_R13)/c_oc
            p_1s  = (P_req_1s*tot   - (c_cc+c_rt)*P_cc_RATH - c_sd*P_Ia_RATH)/c_oc
            print(f"    {mname:10s} f_OC={foc:.2f}: P_rot=0.347->{p_rot:.3f}, non-OC*2.41->{p_r13:.3f}, 1-sigma(R,tau)->{p_1s:.3f}")
            assert p_r13 > 0.250 and p_1s > 0.250

    # 8. Theorem 4: Anti-correlated (g,n) driver pairs (Martinet et al. 2026 Tables 1-2)
    print("\n[THEOREM 4] Anti-Correlated (g,n) Driver Pairs (Martinet et al. 2026 Tables 1-2)")
    for plbl, ea, eb in [
        ("92Mo/94Mo via 94Mo(g,n) [W7]",      1.30, 1/2.12),
        ("92Mo/94Mo via 94Mo(g,n) [M25z01S4]",1.40, 1/1.70),
        ("96Ru/98Ru via 98Ru(g,n) [W7]",      2.04, 1/2.48),
        ("96Ru/98Ru via 98Ru(g,n) [M25z01S4]",2.00, 1/1.80),
        ("112Sn/114Sn via 114Sn(g,n) [W7]",   1.27, 1/2.59),
    ]:
        db = 1.0 / eb
        phi_anti = float(np.exp((np.log(ea) * np.log(db)) / (np.log(ea) + np.log(db))))
        lb_sqrt = float(np.sqrt(min(ea, db)))
        assert phi_anti >= lb_sqrt - 1e-12
        print(f"  {plbl:36s}: ratio swing={ea/eb:.2f}x | matched-ceiling exact Phi_anti={phi_anti:.2f}x (lb sqrt(min)={lb_sqrt:.2f}x)")

    # 9. Theorem 5: Complete 35-nuclide multi-envelope, multi-merger budget & revised taxonomy
    def max_indiv(oc_vecs, nuc_mode, f_sd_max=0.06, f_oc_max=0.50, f_rot_max=0.20):
        _, Ghi = build_matrices(oc_vecs, nuc_mode)
        K = len(oc_vecs)
        go_max = np.max(Ghi[:, 1:K+1], axis=1)
        out = np.zeros(N)
        for i in range(N):
            items = sorted([(go_max[i], f_oc_max), (Ghi[i, K+1], f_rot_max), (Ghi[i, 0], 1.0)], key=lambda x: -x[0])
            rem, s = 1.0, g_agb[i] + f_sd_max * Ghi[i, K+2]
            for val, cap in items:
                tk = min(rem, cap); s += tk * val; rem -= tk
            out[i] = s
        return out

    m_s20_nom = max_indiv([g_oc_s20], "nominal")
    m_s20_mc  = max_indiv([g_oc_s20], "mc2016")
    m_s20_uc  = max_indiv([g_oc_s20], "union_centered")
    m_s20_bv  = max_indiv([g_oc_s20], "bfmc_covering")
    m_s20_uv  = max_indiv([g_oc_s20], "union_covering")
    m_ch_mc   = max_indiv(all_oc_list, "mc2016")
    m_ch_bv   = max_indiv(all_oc_list, "bfmc_covering")
    m_ch_ov   = max_indiv(all_oc_list, "outer_covering")
    m_ch_uv   = max_indiv(all_oc_list, "union_covering")
    m_10x_uv  = max_indiv([g_oc_all["Issa_10x"]], "union_covering")

    print("\n[THEOREM 5] Complete 35-Nuclide Multi-Envelope & Multi-Merger Reachability (f_SD<=0.06, f_OC<=0.50, f_rot<=0.20)")
    print(f"  {'Iso':6s} | {'S20:Nom':>7s} {'MC16':>6s} {'Uni_c':>6s} {'BF_cov':>6s} {'Un_cov':>6s} | {'CH10:MC16':>9s} {'BF_cov':>7s} {'Un_cov':>7s} | Tier")
    tier_counts = {"UNCOND_OBS": 0, "COND_SENS": 0, "CLOSABLE": 0}
    for i, iso in enumerate(P35):
        if iso in ("92Mo", "94Mo"): tier = "UNCOND_OBS"
        elif iso in ("96Ru", "115Sn", "136Ce", "190Pt"): tier = "COND_SENS"
        else: tier = "CLOSABLE"
        tier_counts[tier] += 1
        print(f"  {iso:6s} | {m_s20_nom[i]:7.3f} {m_s20_mc[i]:6.3f} {m_s20_uc[i]:6.3f} {m_s20_bv[i]:6.3f} {m_s20_uv[i]:6.3f} | {m_ch_mc[i]:9.3f} {m_ch_bv[i]:7.3f} {m_ch_uv[i]:7.3f} | {tier}")

    obs_s20_mc = [P35[i] for i in range(N) if m_s20_mc[i] < 0.50]
    obs_s20_uc = [P35[i] for i in range(N) if m_s20_uc[i] < 0.50]
    obs_s20_bv = [P35[i] for i in range(N) if m_s20_bv[i] < 0.50]
    obs_s20_uv = [P35[i] for i in range(N) if m_s20_uv[i] < 0.50]
    obs_ch_mc  = [P35[i] for i in range(N) if m_ch_mc[i]  < 0.50]
    obs_ch_bv  = [P35[i] for i in range(N) if m_ch_bv[i]  < 0.50]
    obs_ch_uv  = [P35[i] for i in range(N) if m_ch_uv[i]  < 0.50]
    print(f"\n  Individually obstructed (<0.50 solar):")
    print(f"    S20  mc2016         ({len(obs_s20_mc):2d}): {obs_s20_mc}")
    print(f"    S20  union_centered ({len(obs_s20_uc):2d}): {obs_s20_uc}")
    print(f"    S20  bfmc_covering  ({len(obs_s20_bv):2d}): {obs_s20_bv}")
    print(f"    S20  union_covering ({len(obs_s20_uv):2d}): {obs_s20_uv}")
    print(f"    CH10 mc2016         ({len(obs_ch_mc):2d}): {obs_ch_mc}")
    print(f"    CH10 bfmc_covering  ({len(obs_ch_bv):2d}): {obs_ch_bv}")
    print(f"    CH10 union_covering ({len(obs_ch_uv):2d}): {obs_ch_uv}")
    print(f"    92Mo/94Mo Tier-1 check: CH10 outer_covering = ({m_ch_ov[IDX['92Mo']]:.3f}, {m_ch_ov[IDX['94Mo']]:.3f}); Issa_10x union_covering = ({m_10x_uv[IDX['92Mo']]:.3f}, {m_10x_uv[IDX['94Mo']]:.3f})")
    print(f"  3-Tier Partition Counts: {tier_counts} (sum={sum(tier_counts.values())})")
    assert obs_s20_uc == ['92Mo', '94Mo', '96Ru', '115Sn', '136Ce']
    assert obs_s20_bv == ['92Mo', '94Mo', '113In', '115Sn']
    assert obs_s20_uv == ['92Mo', '94Mo', '115Sn']
    assert obs_ch_mc  == ['92Mo', '94Mo', '96Ru', '190Pt']
    assert obs_ch_bv  == ['92Mo', '94Mo']
    assert obs_ch_uv  == ['94Mo']
    assert m_ch_ov[IDX['92Mo']] < 0.50 and m_10x_uv[IDX['92Mo']] < 0.50
    assert sum(tier_counts.values()) == 35

    print(f"\nALL VERIFICATIONS PASSED in {time.time()-t0:.2f} s.")


if __name__ == "__main__":
    main()
