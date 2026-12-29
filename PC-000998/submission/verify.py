#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-000998:
Astrophysical Sources of the Solar-System p-Nuclides (all 35 isotopes, 74Se-196Hg).

Zero external files, zero network calls. Uses Python 3 stdlib + numpy + scipy only.
Embeds verbatim published yield, GCE, nuclear-uncertainty, and meteoritic tables from:
  - Travaglio et al. (2018, ApJ 854, 18, arXiv:1801.01929 Table 3; Lodders 2009 solar)
  - Travaglio et al. (2015, ApJ 799, 54, arXiv:1411.2399 Table 3)
  - Bisterzo et al. (2014, ApJ 787, 10, arXiv:1403.1764 Table 1 col 8)
  - Sieverding et al. (2018, ApJ 865, 143, arXiv:1805.10231 Table 1)
  - Rauscher et al. (2002, ApJ 576, 323, astro-ph/0112478 Tables 7-14)
  - Choplin et al. (2022, A&A 661, A86, arXiv:2203.16380 Table 2 & Eq. 5)
  - Martinet, Goriely & Choplin (2026, A&A, arXiv:2607.09208 Tables 1-2)
  - Rauscher et al. (2016, MNRAS 463, 4153, arXiv:1606.05671 Table 2)
  - Nishimura et al. (2018, MNRAS 474, 3133, arXiv:1711.09098 Table 1)
  - Soos, Trueman, Lugaro et al. (2026, arXiv:2604.00719 Tables 1 & 3)
  - Travaglio et al. (2014, ApJ 795, 141, arXiv:1408.6643 Tables 1 & 3)
"""
import time
import numpy as np
from scipy.optimize import linprog

P35 = ['74Se', '78Kr', '84Sr', '92Mo', '94Mo', '96Ru', '98Ru', '102Pd', '106Cd', '108Cd', '113In', '112Sn', '114Sn', '115Sn', '120Te', '124Xe', '126Xe', '130Ba', '132Ba', '138La', '136Ce', '138Ce', '144Sm', '152Gd', '156Dy', '158Dy', '162Er', '164Er', '168Yb', '174Hf', '180Ta', '180W', '184Os', '190Pt', '196Hg']

# Exact Table 3 of Travaglio et al. (2015, ApJ 799, 54, arXiv:1411.2399): GCE mass fraction & reported GCE/Solar
TRV15_GCE = {
    '74Se' : (4.1860e-10, 0.410),
    '78Kr' : (9.9680e-11, 0.230),
    '84Sr' : (5.7600e-10, 1.930),
    '92Mo' : (3.6430e-10, 0.370),
    '94Mo' : (3.6630e-11, 0.060),
    '96Ru' : (1.4310e-10, 0.550),
    '98Ru' : (6.2940e-11, 0.710),
    '102Pd': (7.2510e-11, 1.840),
    '106Cd': (1.1730e-10, 2.020),
    '108Cd': (3.0670e-11, 0.740),
    '113In': (1.2320e-12, 0.050),
    '112Sn': (1.4510e-10, 1.350),
    '114Sn': (5.1770e-11, 0.690),
    '115Sn': (8.7940e-14, 0.002),
    '120Te': (1.2540e-11, 0.760),
    '124Xe': (3.3500e-11, 1.410),
    '126Xe': (4.2810e-11, 2.070),
    '130Ba': (3.1860e-11, 1.830),
    '132Ba': (2.3640e-11, 1.400),
    '138La': (5.8250e-14, 0.040),
    '136Ce': (5.8160e-12, 0.720),
    '138Ce': (1.0450e-11, 0.950),
    '144Sm': (5.2380e-11, 1.660),
    '152Gd': (8.2580e-14, 0.030),
    '156Dy': (6.4480e-13, 0.650),
    '158Dy': (4.4390e-13, 0.260),
    '162Er': (1.2310e-12, 0.780),
    '164Er': (3.7920e-12, 0.200),
    '168Yb': (3.7920e-12, 2.750),
    '174Hf': (2.8020e-12, 1.960),
    '180Ta': (2.2610e-15, 0.180),
    '180W' : (4.4160e-12, 4.480),
    '184Os': (7.1570e-13, 1.420),
    '190Pt': (6.6400e-13, 0.640),
    '196Hg': (8.8840e-12, 1.650),
}

# Exact solar mass fractions & yields (Msun) from Rauscher et al. (2002, ApJ 576, 323, astro-ph/0112478 Tables 7-14)
# Format: iso: (X_sun_R02, S15, S19, S20_OC, S21, S25)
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

# Exact July 2026 BFMC tables (Martinet, Goriely & Choplin 2026, A&A, arXiv:2607.09208 Tables 1 & 2)
# Format: iso: (lo, hi, ratio_span) for W7 (all 35), M25z14 (33), M25z01S4 (33)
BFMC_W7 = {
    '74Se' : (15.1, 55.6, 3.7),
    '78Kr' : (4.2, 24.0, 5.7),
    '84Sr' : (23.2, 84.0, 3.6),
    '92Mo' : (18.2, 37.4, 2.1),
    '94Mo' : (8.4, 21.8, 2.6),
    '96Ru' : (10.8, 69.3, 6.4),
    '98Ru' : (41.9, 183.0, 4.4),
    '102Pd': (134.0, 1170.0, 8.7),
    '106Cd': (157.0, 896.0, 5.7),
    '108Cd': (81.0, 588.0, 7.3),
    '113In': (7.1, 63.1, 8.9),
    '112Sn': (83.2, 637.0, 7.7),
    '114Sn': (147.0, 847.0, 5.8),
    '115Sn': (0.4, 7.5, 19.7),
    '120Te': (291.0, 1530.0, 5.3),
    '124Xe': (239.0, 1320.0, 5.5),
    '126Xe': (358.0, 1320.0, 3.7),
    '130Ba': (424.0, 2720.0, 6.4),
    '132Ba': (326.0, 1700.0, 5.2),
    '138La': (1.1, 25.7, 22.9),
    '136Ce': (180.0, 875.0, 4.9),
    '138Ce': (183.0, 919.0, 5.0),
    '144Sm': (282.0, 642.0, 2.3),
    '152Gd': (15.7, 40.5, 2.6),
    '156Dy': (538.0, 1030.0, 1.9),
    '158Dy': (244.0, 596.0, 2.4),
    '162Er': (1010.0, 1470.0, 1.5),
    '164Er': (26.9, 50.3, 1.9),
    '168Yb': (1130.0, 1850.0, 1.6),
    '174Hf': (592.0, 1300.0, 2.2),
    '180Ta': (23.0, 29.5, 1.3),
    '180W' : (539.0, 1370.0, 2.5),
    '184Os': (1000.0, 2110.0, 2.1),
    '190Pt': (969.0, 1810.0, 1.9),
    '196Hg': (466.0, 675.0, 1.4),
}
BFMC_M25Z14 = {
    '74Se' : (175.0, 530.0, 3.0),
    '78Kr' : (24.3, 151.0, 6.2),
    '84Sr' : (81.9, 205.0, 2.5),
    '92Mo' : (2.1, 4.6, 2.1),
    '94Mo' : (3.0, 4.8, 1.6),
    '96Ru' : (1.3, 7.0, 5.6),
    '98Ru' : (6.7, 19.5, 2.9),
    '102Pd': (12.5, 114.0, 9.1),
    '106Cd': (17.0, 77.3, 4.5),
    '108Cd': (10.4, 50.6, 4.9),
    '113In': (2.7, 7.6, 2.8),
    '112Sn': (6.4, 46.3, 7.3),
    '114Sn': (10.6, 58.2, 5.5),
    '115Sn': (1.1, 1.9, 1.7),
    '120Te': (17.3, 88.3, 5.1),
    '124Xe': (14.5, 77.3, 5.3),
    '126Xe': (23.2, 85.2, 3.7),
    '130Ba': (40.1, 258.0, 6.4),
    '132Ba': (44.6, 263.0, 5.9),
    '136Ce': (27.8, 135.0, 4.9),
    '144Sm': (52.8, 106.0, 2.0),
    '152Gd': (38.6, 58.2, 1.5),
    '156Dy': (48.5, 115.0, 2.4),
    '158Dy': (108.0, 213.0, 2.0),
    '162Er': (202.0, 308.0, 1.5),
    '164Er': (9.8, 18.9, 1.9),
    '168Yb': (324.0, 620.0, 1.9),
    '174Hf': (310.0, 711.0, 2.3),
    '180Ta': (118.0, 138.0, 1.2),
    '180W' : (558.0, 1090.0, 2.0),
    '184Os': (381.0, 670.0, 1.8),
    '190Pt': (635.0, 1130.0, 1.8),
    '196Hg': (202.0, 360.0, 1.8),
}
BFMC_M25Z01S4 = {
    '74Se' : (84.3, 167.0, 2.0),
    '78Kr' : (55.2, 114.0, 2.1),
    '84Sr' : (208.0, 335.0, 1.6),
    '92Mo' : (20.3, 36.8, 1.8),
    '94Mo' : (20.6, 38.6, 1.9),
    '96Ru' : (9.1, 41.0, 4.5),
    '98Ru' : (62.3, 162.0, 2.6),
    '102Pd': (88.5, 572.0, 6.5),
    '106Cd': (74.1, 326.0, 4.4),
    '108Cd': (83.5, 353.0, 4.2),
    '113In': (134.0, 186.0, 1.4),
    '112Sn': (24.1, 188.0, 7.8),
    '114Sn': (71.9, 341.0, 4.7),
    '115Sn': (8.6, 13.5, 1.6),
    '120Te': (76.5, 332.0, 4.3),
    '124Xe': (27.5, 145.0, 5.3),
    '126Xe': (36.2, 167.0, 4.6),
    '130Ba': (29.8, 207.0, 6.9),
    '132Ba': (24.8, 166.0, 6.7),
    '136Ce': (3.4, 16.5, 4.9),
    '144Sm': (3.5, 7.3, 2.1),
    '152Gd': (1.0, 507.0, 510.6),
    '156Dy': (2.5, 8.9, 3.5),
    '158Dy': (5.9, 13.6, 2.3),
    '162Er': (11.6, 20.7, 1.8),
    '164Er': (0.5, 1.3, 2.4),
    '168Yb': (23.4, 39.4, 1.7),
    '174Hf': (10.4, 27.9, 2.7),
    '180Ta': (3.7, 4.3, 1.2),
    '180W' : (16.3, 38.5, 2.4),
    '184Os': (7.9, 20.1, 2.5),
    '190Pt': (10.8, 52.3, 4.8),
    '196Hg': (14.6, 31.3, 2.1),
}

# Exact 2016/2018 full-network MC 90% CI factors: (down, up)
# Rauscher et al. (2016, MNRAS 463, 4153, arXiv:1606.05671 Table 2): KEPLER 15 & 25 Msun
# Nishimura et al. (2018, MNRAS 474, 3133, arXiv:1711.09098 Table 1): DDT-a SN Ia
MC_KEP15 = {
    '74Se' : (0.804, 1.198),
    '78Kr' : (0.808, 1.361),
    '84Sr' : (0.652, 1.386),
    '92Mo' : (0.843, 1.891),
    '94Mo' : (0.831, 1.084),
    '96Ru' : (0.766, 1.682),
    '98Ru' : (0.886, 1.437),
    '102Pd': (0.756, 1.384),
    '106Cd': (0.753, 1.240),
    '108Cd': (0.813, 1.342),
    '113In': (0.819, 2.660),
    '112Sn': (0.912, 1.154),
    '114Sn': (0.857, 1.119),
    '115Sn': (0.720, 3.500),
    '120Te': (0.839, 1.108),
    '124Xe': (0.920, 1.130),
    '126Xe': (0.922, 1.122),
    '130Ba': (0.854, 1.085),
    '132Ba': (0.796, 1.152),
    '138La': (0.858, 1.093),
    '136Ce': (0.853, 1.095),
    '138Ce': (0.833, 1.126),
    '144Sm': (0.865, 1.076),
    '152Gd': (0.758, 1.300),
    '156Dy': (0.853, 2.040),
    '158Dy': (0.897, 1.152),
    '162Er': (0.893, 1.490),
    '164Er': (0.712, 1.559),
    '168Yb': (0.825, 2.495),
    '174Hf': (0.888, 1.186),
    '180Ta': (0.694, 1.160),
    '180W' : (0.808, 1.981),
    '184Os': (0.903, 1.038),
    '190Pt': (0.704, 1.153),
    '196Hg': (0.858, 1.209),
}
MC_KEP25 = {
    '74Se' : (0.834, 1.373),
    '78Kr' : (0.789, 2.049),
    '84Sr' : (0.822, 1.245),
    '92Mo' : (0.819, 1.499),
    '94Mo' : (0.835, 1.082),
    '96Ru' : (0.753, 1.823),
    '98Ru' : (0.895, 1.239),
    '102Pd': (0.819, 2.018),
    '106Cd': (0.733, 1.364),
    '108Cd': (0.844, 1.310),
    '113In': (0.947, 1.013),
    '112Sn': (0.814, 1.198),
    '114Sn': (0.856, 1.214),
    '115Sn': (0.891, 1.764),
    '120Te': (0.816, 1.155),
    '124Xe': (0.834, 1.273),
    '126Xe': (0.850, 1.353),
    '130Ba': (0.804, 1.142),
    '132Ba': (0.776, 1.209),
    '138La': (0.944, 1.017),
    '136Ce': (0.845, 1.347),
    '138Ce': (0.836, 1.223),
    '144Sm': (0.831, 1.116),
    '152Gd': (0.835, 1.339),
    '156Dy': (0.860, 1.148),
    '158Dy': (0.924, 1.155),
    '162Er': (0.946, 1.456),
    '164Er': (0.803, 1.851),
    '168Yb': (0.838, 3.476),
    '174Hf': (0.759, 3.328),
    '180Ta': (0.960, 1.091),
    '180W' : (0.753, 1.829),
    '184Os': (0.932, 1.130),
    '190Pt': (0.841, 1.498),
    '196Hg': (0.843, 1.239),
}
MC_SNIA = {
    '74Se' : (0.988, 1.020),
    '78Kr' : (0.974, 1.018),
    '84Sr' : (0.986, 1.022),
    '92Mo' : (0.978, 1.034),
    '94Mo' : (0.967, 1.041),
    '96Ru' : (0.976, 1.034),
    '98Ru' : (0.978, 1.030),
    '102Pd': (0.970, 1.044),
    '106Cd': (0.975, 1.034),
    '108Cd': (0.974, 1.035),
    '113In': (0.896, 1.170),
    '112Sn': (0.963, 1.030),
    '114Sn': (0.969, 1.040),
    '115Sn': (0.845, 1.346),
    '120Te': (0.957, 1.068),
    '124Xe': (0.965, 1.044),
    '126Xe': (0.958, 1.035),
    '130Ba': (0.941, 1.070),
    '132Ba': (0.928, 1.077),
    '138La': (0.741, 1.173),
    '136Ce': (0.951, 1.045),
    '138Ce': (0.952, 1.042),
    '144Sm': (0.974, 1.032),
    '152Gd': (0.764, 1.601),
    '156Dy': (0.737, 1.733),
    '158Dy': (0.829, 1.219),
    '162Er': (0.848, 1.988),
    '164Er': (0.933, 1.110),
    '168Yb': (0.891, 1.187),
    '174Hf': (0.873, 1.102),
    '180Ta': (0.864, 2.590),
    '180W' : (0.914, 1.260),
    '184Os': (0.880, 1.170),
    '190Pt': (0.858, 1.195),
    '196Hg': (0.936, 1.060),
}

# Exact Table 3 of Travaglio et al. (2018, ApJ 854, 18, arXiv:1801.01929 pp. 43-44)
# Columns: (Solar_Lodders09, KEPLER_xi45, KEPLER_xi25, KEPLER_nocutoff, KEPLER_ertl, NuGrid)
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

    # 1. Cross-check TRV15 & TRV18 shared Lodders 2009 GCE normalization
    max_norm_diff = max(
        abs(TRV15_GCE[iso][0] / TRV18_TAB3[iso][0] - TRV15_GCE[iso][1]) for iso in P35
    )
    print(f"[CHECK 1] TRV15 vs TRV18 Lodders 2009 GCE normalization max |diff| = {max_norm_diff:.4f}")
    assert max_norm_diff < 0.006

    # 2. Construct solar-normalized site yield vectors
    # 2a. Non-rotating CCSN GCE (Travaglio et al. 2018 Table 3) with 35% 180mTa isomer survival
    #     and Sieverding et al. (2018) modern low-T_nu scaling (0.46/0.77 for 138La, 0.49/0.84 for 180mTa)
    def get_ccsn_col(col_idx, modern_nu=True):
        v = np.array([TRV18_TAB3[iso][col_idx] / TRV18_TAB3[iso][0] for iso in P35])
        v[IDX["180Ta"]] *= 0.35 * (0.49 / 0.84 if (modern_nu and col_idx < 5) else 1.0)
        if modern_nu and col_idx < 5:
            v[IDX["138La"]] *= (0.46 / 0.77)
        return v

    g_ccsn = get_ccsn_col(1, modern_nu=True)   # KEPLER xi45
    g_xi25 = get_ccsn_col(2, modern_nu=True)   # KEPLER xi25
    g_ertl = get_ccsn_col(4, modern_nu=True)   # KEPLER ertl
    g_nugrid = get_ccsn_col(5, modern_nu=False) # NuGrid (no nu-process built in)

    # 2b. Single-degenerate DDT-a SN Ia full GCE (Travaglio et al. 2015 Table 3, at f_SD=1.0)
    g_sdia = np.array([TRV15_GCE[iso][0] / TRV18_TAB3[iso][0] for iso in P35])

    # 2c. AGB s-process GCE (Bisterzo et al. 2014 Table 1 col 8)
    g_agb = np.array([AGB_S_DICT.get(iso, 0.0) for iso in P35])

    # 2d. Rauscher et al. (2002) O-normalized yields & empirical secondary GCE transfer factor eta_sec
    Xo_r02 = R02_DATA["16O"][0]
    bins = [(13, 17), (17, 20), (20, 23), (23, 28)]
    w_imf = np.array([(b[0]**(-1.35) - b[1]**(-1.35)) for b in bins])
    w_imf /= w_imf.sum()
    nonm_cols = [1, 2, 4, 5]  # S15, S19, S21, S25
    Mo_nonm = sum(w_imf[k] * R02_DATA["16O"][c] for k, c in enumerate(nonm_cols))
    Mo_s20 = R02_DATA["16O"][3]

    P_nonm = np.zeros(N)
    P_s20 = np.zeros(N)
    eta_list = []
    for i, iso in enumerate(P35):
        Xi = R02_DATA[iso][0]
        Mi_nonm = sum(w_imf[k] * R02_DATA[iso][c] for k, c in enumerate(nonm_cols))
        P_nonm[i] = (Mi_nonm / Xi) / (Mo_nonm / Xo_r02)
        P_s20[i] = (R02_DATA[iso][3] / Xi) / (Mo_s20 / Xo_r02)
        if iso not in ("74Se", "78Kr", "84Sr", "138La", "180Ta", "196Hg"):
            eta_list.append((TRV18_TAB3[iso][1] / TRV18_TAB3[iso][0]) / P_nonm[i])

    eta_sec = float(np.median(eta_list))
    eta_q25, eta_q75 = np.percentile(eta_list, [25, 75])
    print(f"[CHECK 2] Empirical GCE secondary transfer eta_sec = {eta_sec:.3f}, IQR = [{eta_q25:.3f}, {eta_q75:.3f}]")
    assert abs(eta_sec - 0.468) < 0.002

    P_s20_iso = P_s20.copy()
    P_s20_iso[IDX["180Ta"]] *= 0.35

    # Exact K/Cl/Sc co-production check in S20 O-C merger
    print("[CHECK 3] S20 O-C shell merger odd-Z K/Cl/Sc co-production factors P(i/16O):")
    for el in ["35Cl", "39K", "41K", "45Sc"]:
        Xi = R02_DATA[el][0]
        p20 = (R02_DATA[el][3] / Xi) / (Mo_s20 / Xo_r02)
        pnm = np.mean([(R02_DATA[el][c] / Xi) / (R02_DATA["16O"][c] / Xo_r02) for c in nonm_cols])
        print(f"   {el:4s}: P_nonm={pnm:.3f}, P_S20={p20:.3f} (boost {p20/pnm:.2f}x) | f_OC=0.15 -> {0.85*pnm+0.15*p20:.2f}x(prim)/{0.85*pnm+0.15*eta_sec*p20:.2f}x(sec) | f_OC=0.50 -> {0.50*pnm+0.50*p20:.2f}x(prim)/{0.50*pnm+0.50*eta_sec*p20:.2f}x(sec)")
    assert abs((R02_DATA["39K"][3]/R02_DATA["39K"][0])/(Mo_s20/Xo_r02) - 13.018) < 0.01
    assert abs((R02_DATA["35Cl"][3]/R02_DATA["35Cl"][0])/(Mo_s20/Xo_r02) - 14.332) < 0.01

    # 2e. Low-Z rotating massive star M25z01S4 (Martinet 2026 Table 2 + Choplin 2022 Eq. 5)
    f_Z = 0.001 / 0.014
    M_p, M_CO, Y_O, M_ini = 2.93, 7.61, 4.56, 25.0
    denom_O = Y_O / 6.59e-3 - f_Z * M_ini
    g_rot_mid = np.zeros(N); g_rot_lo = np.zeros(N); g_rot_hi = np.zeros(N)
    for i, iso in enumerate(P35):
        if iso in BFMC_M25Z01S4:
            lo, hi, _ = BFMC_M25Z01S4[iso]
            g_rot_mid[i] = max(0.0, (np.sqrt(lo * hi) * M_p - f_Z * M_CO) / denom_O)
            g_rot_lo[i]  = max(0.0, (lo * M_p - f_Z * M_CO) / denom_O)
            g_rot_hi[i]  = max(0.0, (hi * M_p - f_Z * M_CO) / denom_O)
        elif iso == "138Ce":
            lo, hi, _ = BFMC_M25Z01S4["136Ce"]
            g_rot_mid[i] = max(0.0, (np.sqrt(lo * hi) * M_p - f_Z * M_CO) / denom_O)
            g_rot_lo[i]  = max(0.0, (lo * M_p - f_Z * M_CO) / denom_O)
            g_rot_hi[i]  = max(0.0, (hi * M_p - f_Z * M_CO) / denom_O)

    # 3. Nuclear uncertainty multiplicative envelopes
    mc_ccsn_dn = np.array([min(MC_KEP15[iso][0], MC_KEP25[iso][0]) for iso in P35])
    mc_ccsn_up = np.array([max(MC_KEP15[iso][1], MC_KEP25[iso][1]) for iso in P35])
    mc_snia_dn = np.array([MC_SNIA[iso][0] for iso in P35])
    mc_snia_up = np.array([MC_SNIA[iso][1] for iso in P35])

    bfmc_ccsn_sp = np.array([BFMC_M25Z14[iso][2] if iso in BFMC_M25Z14 else BFMC_W7[iso][2] for iso in P35])
    bfmc_snia_sp = np.array([BFMC_W7[iso][2] for iso in P35])
    bfmc_ccsn_dn, bfmc_ccsn_up = bfmc_ccsn_sp**(-0.5), bfmc_ccsn_sp**(0.5)
    bfmc_snia_dn, bfmc_snia_up = bfmc_snia_sp**(-0.5), bfmc_snia_sp**(0.5)

    tot_ccsn_dn, tot_ccsn_up = mc_ccsn_dn * bfmc_ccsn_dn, mc_ccsn_up * bfmc_ccsn_up
    tot_snia_dn, tot_snia_up = mc_snia_dn * bfmc_snia_dn, mc_snia_up * bfmc_snia_up

    def build_G(nuc_mode="nominal", ccsn_vec=None, kappa_rot=2.08, mu_3d=1.0):
        gc = g_ccsn if ccsn_vec is None else ccsn_vec
        go = mu_3d * eta_sec * P_s20_iso
        gr_m, gr_l, gr_h = kappa_rot * g_rot_mid, kappa_rot * g_rot_lo, kappa_rot * g_rot_hi
        gs = g_sdia
        if nuc_mode == "nominal":
            return np.column_stack([gc, go, gr_m, gs]), np.column_stack([gc, go, gr_m, gs])
        elif nuc_mode == "mc2016":
            return (np.column_stack([gc*mc_ccsn_dn, go*mc_ccsn_dn, gr_m*mc_ccsn_dn, gs*mc_snia_dn]),
                    np.column_stack([gc*mc_ccsn_up, go*mc_ccsn_up, gr_m*mc_ccsn_up, gs*mc_snia_up]))
        elif nuc_mode == "bfmc2026":
            return (np.column_stack([gc*bfmc_ccsn_dn, go*bfmc_ccsn_dn, gr_l, gs*bfmc_snia_dn]),
                    np.column_stack([gc*bfmc_ccsn_up, go*bfmc_ccsn_up, gr_h, gs*bfmc_snia_up]))
        elif nuc_mode == "union":
            return (np.column_stack([gc*tot_ccsn_dn, go*tot_ccsn_dn, gr_l*mc_ccsn_dn, gs*tot_snia_dn]),
                    np.column_stack([gc*tot_ccsn_up, go*tot_ccsn_up, gr_h*mc_ccsn_up, gs*tot_snia_up]))
        raise ValueError(nuc_mode)

    def solve_minimax(G_lo, G_hi, sidx, f_sd_max, f_oc_max, f_rot_max, o16_cap=1.0):
        bounds = [(0.0, o16_cap), (0.0, f_oc_max), (0.0, f_rot_max), (0.0, f_sd_max)]
        A_o = np.array([[1.0, 1.0, 1.0, 0.0]])
        b_o = np.array([o16_cap])
        def ok(R):
            A_ub = np.vstack([-G_hi[sidx], G_lo[sidx], A_o])
            b_ub = np.concatenate([g_agb[sidx] - 1.0 / R, R - g_agb[sidx], b_o])
            return linprog(np.zeros(4), A_ub=A_ub, b_ub=b_ub, bounds=bounds, method="highs")
        lo, hi = 1.0, 1.0
        while not ok(hi).success:
            hi *= 2.0
            if hi > 1e4:
                return np.inf, None, ([], [])
        for _ in range(38):
            mid = 0.5 * (lo + hi)
            if ok(mid).success: hi = mid
            else: lo = mid
        w = ok(hi * (1.0 + 1e-8)).x
        yh = g_agb[sidx] + G_hi[sidx] @ w
        yl = g_agb[sidx] + G_lo[sidx] @ w
        low_a = sorted([(P35[sidx[j]], yh[j]) for j in range(len(sidx)) if yh[j] <= 1.0/hi * 1.02], key=lambda x: x[1])
        hi_a  = sorted([(P35[sidx[j]], yl[j]) for j in range(len(sidx)) if yl[j] >= hi * 0.98], key=lambda x: -x[1])
        return hi, w, (low_a, hi_a)

    def farkas_dual(G_lo, G_hi, sidx, R_t, f_sd_max, f_oc_max, f_rot_max, o16_cap=1.0):
        m = len(sidx)
        A_ub = np.vstack([
            np.column_stack([-G_hi[sidx], -np.ones(m)]),
            np.column_stack([ G_lo[sidx], -np.ones(m)]),
            np.array([[1.0, 1.0, 1.0, 0.0, 0.0]]),
            np.array([[0.0, 1.0, 0.0, 0.0, 0.0]]),
            np.array([[0.0, 0.0, 1.0, 0.0, 0.0]]),
            np.array([[0.0, 0.0, 0.0, 1.0, 0.0]]),
        ])
        b_ub = np.concatenate([
            g_agb[sidx] - 1.0 / R_t,
            R_t - g_agb[sidx],
            [o16_cap, f_oc_max, f_rot_max, f_sd_max],
        ])
        res = linprog(np.array([0., 0., 0., 0., 1.]), A_ub=A_ub, b_ub=b_ub, bounds=[(0, None)]*5, method="highs")
        lam = np.maximum(0.0, -res.ineqlin.marginals)
        if res.fun > 1e-9:
            # Verify exact Farkas certificate: lam >= 0, lam^T A_w >= 0, lam^T b = -t* < 0
            dA = lam @ A_ub[:, :4]
            db = float(lam @ b_ub)
            assert dA.min() >= -1e-11, f"Farkas dual A violated: {dA.min()}"
            assert abs(db + res.fun) < 1e-8, f"Strong duality gap: {db} vs {-res.fun}"
            alo = [(P35[sidx[j]], float(lam[j])) for j in range(m) if lam[j] > 1e-4]
            ahi = [(P35[sidx[j]], float(lam[m+j])) for j in range(m) if lam[m+j] > 1e-4]
            return float(res.fun), alo, ahi, lam[2*m:], float(dA.min()), db
        return 0.0, [], [], None, 0.0, 0.0

    SUB_ALL35 = list(range(N))
    SUB_PURE29 = [i for i, iso in enumerate(P35) if iso not in ("113In","115Sn","138La","152Gd","164Er","180Ta")]
    SUB_GE102_ALL = [i for i, iso in enumerate(P35) if i >= IDX["102Pd"]]
    SUB_GE102 = [i for i, iso in enumerate(P35) if i >= IDX["102Pd"] and iso not in ("113In","115Sn","138La","152Gd","164Er","180Ta")]
    SUB_GE136 = [i for i, iso in enumerate(P35) if i >= IDX["136Ce"] and iso not in ("138La","152Gd","164Er","180Ta")]

    # 4. Theorem 1: Minimax R* across benchmark & 2025-crisis scenarios
    print("\n[THEOREM 1] Exact 16O-Conserving Minimax R* Across Scenarios")
    scens = [
        ("Baseline CCSN+AGB only",               0.00, 0.00, 0.00, "nominal",  None,     2.08, 1.00),
        ("Uncapped TRV15 SD-Ia (f_SD<=0.70)",    0.70, 0.00, 0.00, "nominal",  None,     2.08, 1.00),
        ("2025 Crisis (f_SD<=0.06) NOMINAL",     0.06, 0.50, 0.20, "nominal",  None,     2.08, 1.00),
        ("2025 Crisis (f_SD<=0.06) MC2016",      0.06, 0.50, 0.20, "mc2016",   None,     2.08, 1.00),
        ("2025 Crisis (f_SD<=0.06) BFMC2026",    0.06, 0.50, 0.20, "bfmc2026", None,     2.08, 1.00),
        ("2025 Crisis (f_SD<=0.06) UNION",       0.06, 0.50, 0.20, "union",    None,     2.08, 1.00),
        ("2025 Crisis K/Sc-strict (f_OC<=0.15) BFMC2026", 0.06, 0.15, 0.20, "bfmc2026", None, 2.08, 1.00),
        ("2025 Crisis K/Sc-strict (f_OC<=0.15) UNION",    0.06, 0.15, 0.20, "union",    None, 2.08, 1.00),
        ("2025 Crisis + taggart19 (k=23.2) NOMINAL",      0.06, 0.50, 0.20, "nominal",  None, 23.2, 1.00),
        ("2025 Crisis + taggart19 (k=23.2) BFMC2026",     0.06, 0.50, 0.20, "bfmc2026", None, 23.2, 1.00),
        ("2025 Crisis + Issa 3D (mu=4.47) BFMC2026",      0.06, 0.50, 0.20, "bfmc2026", None, 2.08, 4.47),
        ("2025 Crisis + NuGrid CCSN BFMC2026",            0.06, 0.50, 0.20, "bfmc2026", g_nugrid, 2.08, 1.00),
        ("2025 Crisis + NuGrid CCSN UNION",               0.06, 0.50, 0.20, "union",    g_nugrid, 2.08, 1.00),
    ]
    R_store = {}
    for lbl, fsd, foc, frot, nm, cvec, kr, m3d in scens:
        Glo, Ghi = build_G(nm, cvec, kr, m3d)
        r_all, _, _ = solve_minimax(Glo, Ghi, SUB_ALL35, fsd, foc, frot)
        r_p29, _, _ = solve_minimax(Glo, Ghi, SUB_PURE29, fsd, foc, frot)
        r_102a, _, a102a = solve_minimax(Glo, Ghi, SUB_GE102_ALL, fsd, foc, frot)
        r_102, _, a102 = solve_minimax(Glo, Ghi, SUB_GE102, fsd, foc, frot)
        r_136, w136, a136 = solve_minimax(Glo, Ghi, SUB_GE136, fsd, foc, frot)
        R_store[lbl] = (r_all, r_p29, r_102a, r_102, r_136)
        print(f"  {lbl:47s} | ALL35={r_all:6.3f} | P29={r_p29:6.3f} | >=102a={r_102a:6.3f} | >=102p={r_102:5.3f} | >=136p={r_136:5.3f} ({a136[0][0][0]})")

    assert abs(R_store["Baseline CCSN+AGB only"][0] - 20.183) < 0.02
    assert abs(R_store["2025 Crisis (f_SD<=0.06) NOMINAL"][4] - 6.373) < 0.02
    assert abs(R_store["2025 Crisis (f_SD<=0.06) BFMC2026"][4] - 2.883) < 0.02
    assert abs(R_store["2025 Crisis (f_SD<=0.06) UNION"][4] - 2.280) < 0.02
    assert R_store["2025 Crisis (f_SD<=0.06) UNION"][4] > 2.0  # strict R=2 obstruction!
    assert R_store["2025 Crisis (f_SD<=0.06) UNION"][1] > 6.7  # strict Mo/Ru obstruction!

    # 5. Exact Farkas dual certificates at R=2.0 & R=3.0
    print("\n[FARKAS DUALS] Machine-Precision Infeasibility Certificates (2025 Crisis f_SD<=0.06, f_OC<=0.50, f_rot<=0.20)")
    for nm in ["nominal", "bfmc2026", "union"]:
        Glo, Ghi = build_G(nm)
        for sl, si in [("A>=102(all)", SUB_GE102_ALL), ("A>=102(pure)", SUB_GE102), ("A>=136(pure)", SUB_GE136)]:
            t2, alo, ahi, lcap, dAmin, db = farkas_dual(Glo, Ghi, si, 2.0, 0.06, 0.50, 0.20)
            assert t2 > 0.06
            print(f"  [{nm:8s} | {sl:12s} | R=2.0] t*={t2:.4f}, lam^T b={db:.4f}, min(lam^T A)={dAmin:.1e} | LOW={[(x,round(v,3)) for x,v in alo]} | Caps[O16,OC,rot,SD]={np.round(lcap,3)}")
            if nm == "union" and sl == "A>=136(pure)":
                assert abs(t2 - 0.0614) < 0.001
                assert dict(alo)["136Ce"] > 0.99
                assert lcap[1] < 1e-6 and lcap[3] > 1.60  # zero shadow price on f_OC, high shadow price on f_SD!

    # 6. Theorem 2: Exact (f_SD, f_OC) phase boundary
    print("\n[THEOREM 2] Exact Critical f_SD Phase Boundary (A>=136 pure, f_rot<=0.20 <V>best13)")
    phase = {}
    for nm in ["nominal", "mc2016", "bfmc2026", "union"]:
        Glo, Ghi = build_G(nm)
        for foc_cap in [0.0, 0.15, 0.50]:
            row = []
            for R_t in [2.0, 3.0]:
                r0, _, _ = solve_minimax(Glo, Ghi, SUB_GE136, 0.0, foc_cap, 0.20)
                if r0 <= R_t:
                    fc = 0.0
                else:
                    r1, _, _ = solve_minimax(Glo, Ghi, SUB_GE136, 1.0, foc_cap, 0.20)
                    if r1 > R_t:
                        fc = np.nan
                    else:
                        a, b = 0.0, 1.0
                        for _ in range(25):
                            m = 0.5*(a+b)
                            if solve_minimax(Glo, Ghi, SUB_GE136, m, foc_cap, 0.20)[0] <= R_t: b = m
                            else: a = m
                        fc = b
                phase[(nm, foc_cap, R_t)] = fc
                row.append("INFEAS" if np.isnan(fc) else f"{fc:.3f}")
            print(f"  {nm:8s} | f_OC<={foc_cap:4.2f} | R<=2: f_SD>={row[0]:6s} | R<=3: f_SD>={row[1]:6s}")
    assert abs(phase[("nominal", 0.50, 3.0)] - 0.306) < 0.003
    assert abs(phase[("bfmc2026", 0.15, 3.0)] - 0.100) < 0.003
    assert abs(phase[("bfmc2026", 0.50, 2.0)] - 0.163) < 0.003
    assert abs(phase[("union", 0.50, 2.0)] - 0.097) < 0.003
    assert abs(phase[("union", 0.15, 2.0)] - 0.302) < 0.003

    # 7. Robustness: generous TRV15 ref=0.70, +20% O16, KEPLER xi25/ertl/NuGrid, S20 boosts, and homogeneous 2026 TALYS shape test
    print("\n[ROBUSTNESS] Generous f_SD_ref=0.70 (0.0857), +20% O16, & Explodability Variants")
    Glo_b, Ghi_b = build_G("bfmc2026")
    Glo_u, Ghi_u = build_G("union")
    r_gen_b, _, _ = solve_minimax(Glo_b, Ghi_b, SUB_GE136, 0.06/0.70, 0.50, 0.20, 1.0)
    r_gen_u, _, _ = solve_minimax(Glo_u, Ghi_u, SUB_GE136, 0.06/0.70, 0.50, 0.20, 1.0)
    r_o20_b, _, _ = solve_minimax(Glo_b, Ghi_b, SUB_GE136, 0.06, 0.50, 0.20, 1.20)
    r_o20_u, _, _ = solve_minimax(Glo_u, Ghi_u, SUB_GE136, 0.06, 0.50, 0.20, 1.20)
    r_o20_u_15, _, _ = solve_minimax(Glo_u, Ghi_u, SUB_GE136, 0.06, 0.15, 0.20, 1.20)
    r_xi25, _, _ = solve_minimax(*build_G("union", g_xi25), SUB_GE136, 0.06, 0.50, 0.20, 1.0)
    r_ertl, _, _ = solve_minimax(*build_G("union", g_ertl), SUB_GE136, 0.06, 0.50, 0.20, 1.0)
    print(f"  BFMC2026 A>=136(pure): f_SD_ref=0.70 -> R*={r_gen_b:.3f} | +20% O16 -> {r_o20_b:.3f}")
    print(f"  UNION    A>=136(pure): f_SD_ref=0.70 -> R*={r_gen_u:.3f} | +20% O16 (OC<=0.50/0.15) -> {r_o20_u:.3f}/{r_o20_u_15:.3f} | xi25 -> {r_xi25:.3f} | ertl -> {r_ertl:.3f}")
    print("  S20/nonm O-C merger boost ratios P_S20/P_nonm (explaining 136Ce no-man's-land):")
    for iso in ["130Ba", "132Ba", "136Ce", "138Ce", "144Sm", "156Dy", "158Dy", "168Yb", "190Pt", "196Hg"]:
        ii = IDX[iso]
        print(f"    {iso:5s}: P_nonm={P_nonm[ii]:.3f}, P_S20={P_s20_iso[ii]:.3f} (boost {P_s20_iso[ii]/P_nonm[ii]:.2f}x), M25z01S4_rot={2.08*g_rot_mid[ii]:.3f}")
    assert r_gen_u > 2.07 and r_o20_b > 2.50 and r_o20_u_15 > 2.45 and abs(r_o20_u - 1.974) < 0.01 and r_xi25 > 2.48 and r_ertl > 2.50
    assert P_s20_iso[IDX["136Ce"]] / P_nonm[IDX["136Ce"]] < 1.00  # 136Ce is NOT boosted by S20 O-C merger!

    print("\n[ROBUSTNESS] Homogeneous July 2026 TALYS BFMC 3-Site Unconstrained Shape Test (2607.09208 Table 2)")
    iso33 = [iso for iso in P35 if iso in BFMC_M25Z14]
    iso28 = [iso for iso in iso33 if iso not in ("113In","115Sn","152Gd","164Er","180Ta")]
    iso21 = [iso for iso in iso28 if IDX[iso] >= IDX["102Pd"]]
    shape_R = {}
    for lbl, isos in [("33+AGB", iso33), ("28pure", iso28), ("21_A>=102", iso21)]:
        M_lo = np.array([[BFMC_M25Z14[x][0], BFMC_M25Z01S4[x][0], BFMC_W7[x][0]] for x in isos])
        M_hi = np.array([[BFMC_M25Z14[x][1], BFMC_M25Z01S4[x][1], BFMC_W7[x][1]] for x in isos])
        M_gm = np.sqrt(M_lo * M_hi)
        agb_v = np.array([g_agb[IDX[x]] for x in isos])
        for mode, Alo, Ahi in [("mid", M_gm, M_gm), ("bfmc", M_lo, M_hi)]:
            def chk3(R):
                return linprog(np.zeros(3), A_ub=np.vstack([-Ahi, Alo]), b_ub=np.concatenate([agb_v - 1.0/R, R - agb_v]), bounds=[(0, None)]*3, method="highs")
            lo, hi = 1.0, 1.0
            while not chk3(hi).success: hi *= 2.0
            for _ in range(38):
                m = 0.5*(lo+hi)
                if chk3(m).success: hi = m
                else: lo = m
            shape_R[(lbl, mode)] = hi
            print(f"  {lbl:10s} | {mode:4s}: R* = {hi:.3f}")
    assert abs(shape_R[("33+AGB", "bfmc")] - 3.500) < 0.01
    assert abs(shape_R[("28pure", "bfmc")] - 2.219) < 0.01
    assert abs(shape_R[("21_A>=102", "bfmc")] - 1.359) < 0.01

    # 8. Theorem 3: April 2026 146Sm/144Sm Chronometric No-Go Constraint (2604.00719)
    print("\n[THEOREM 3] April 2026 146Sm/144Sm Chronometer (Soos et al. 2604.00719)")
    R_ESS, R_ESS_err, T_Gal = 8.28e-3, 0.44e-3, 8500.0
    P_Ia_RATH, P_Ia_R13 = 0.347, 0.835
    f_Gd_R13 = P_Ia_R13 / P_Ia_RATH
    # Exact Rauscher 2002 Table 14 number ratios: (M_146 / M_144) * (144 / 146)
    P_s15 = (R02_DATA["146Sm"][1] / R02_DATA["144Sm"][1]) * (144.0 / 146.0)
    P_s20 = (R02_DATA["146Sm"][3] / R02_DATA["144Sm"][3]) * (144.0 / 146.0)
    P_s21 = (R02_DATA["146Sm"][4] / R02_DATA["144Sm"][4]) * (144.0 / 146.0)
    P_s25 = (R02_DATA["146Sm"][5] / R02_DATA["144Sm"][5]) * (144.0 / 146.0)
    w3 = np.array([13**-1.35 - 17**-1.35, 20**-1.35 - 23**-1.35, 23**-1.35 - 28**-1.35])
    w3 /= w3.sum()
    P_cc_RATH = float(w3[0]*P_s15 + w3[1]*P_s21 + w3[2]*P_s25)
    print(f"  R02 P(146Sm/144Sm) number ratios: S15={P_s15:.4f}, S21={P_s21:.4f}, S25={P_s25:.4f} -> IMF nonm={P_cc_RATH:.4f}; S20(OC)={P_s20:.4f}")
    assert abs(P_s20 - 0.0332) < 0.0002
    assert abs(P_cc_RATH - 0.1732) < 0.001

    tau_26 = 103.5      # Tang et al. (2025) / Soos et al. (2026) Table 2 (t1/2 = 71.74 Myr)
    tau_chiera = 92.0 / np.log(2.0)   # Chiera et al. (2024) t1/2 = 92.0 Myr -> tau = 132.73 Myr
    tau_marks  = 103.0 / np.log(2.0)  # Marks et al. (2014)  t1/2 = 103.0 Myr -> tau = 148.60 Myr
    P_req_best = R_ESS * T_Gal / (2.3 * tau_26)
    P_req_maxK = R_ESS * T_Gal / (5.7 * tau_26)
    phi_max_ia_best = (P_Ia_RATH - P_req_best) / (P_Ia_RATH - P_s20)
    phi_max_cc_R13_best = (P_cc_RATH*f_Gd_R13 - P_req_best) / ((P_cc_RATH - P_s20)*f_Gd_R13)
    phi_max_ia_R13_best = (P_Ia_R13 - P_req_best) / (P_Ia_R13 - P_s20*f_Gd_R13)
    print(f"  Tang25 (tau=103.5 Ma): P_req(K=2.3,dt=0)={P_req_best:.3f}, P_req(K=5.7,dt=0)={P_req_maxK:.3f}")
    print(f"  Chiera24 (tau={tau_chiera:.1f} Ma): P_req(K=2.3,dt=0)={R_ESS*T_Gal/(2.3*tau_chiera):.3f} | Marks14 (tau={tau_marks:.1f} Ma): P_req(K=2.3,dt=0)={R_ESS*T_Gal/(2.3*tau_marks):.3f}")
    print(f"  Max O-C 144Sm share at K=2.3 (Tang25): vs SD-Ia(RATH)={phi_max_ia_best:.3f}, vs CCSN(2.41x boost)={phi_max_cc_R13_best:.3f}, vs SD-Ia(R13)={phi_max_ia_R13_best:.3f}")
    assert abs(P_req_best - 0.2957) < 0.002
    assert phi_max_ia_best < 0.17 and phi_max_cc_R13_best < 0.37

    iSm = IDX["144Sm"]
    for slbl, wcc, foc, frot, fsd, m3d in [
        ("TRV15 SD-Ia (f_SD=0.70)",         1.00, 0.00, 0.00, 0.70, 1.0),
        ("2025 Crisis (f_SD=0.06,OC=0.50)", 0.30, 0.50, 0.20, 0.06, 1.0),
        ("2025 Crisis + Issa 3D (4.47x)",   0.30, 0.50, 0.20, 0.06, 4.47),
    ]:
        c_cc, c_oc, c_rt, c_sd = wcc*g_ccsn[iSm], foc*m3d*eta_sec*P_s20_iso[iSm], frot*2.08*g_rot_mid[iSm], fsd*g_sdia[iSm]
        tot = c_cc + c_oc + c_rt + c_sd
        Peff = ((c_cc + c_rt)*P_cc_RATH + c_oc*P_s20 + c_sd*P_Ia_RATH) / tot
        ism23 = Peff * 2.3 * tau_26 / T_Gal
        ism57 = Peff * 5.7 * tau_26 / T_Gal
        ism23_R13 = Peff * f_Gd_R13 * 2.3 * tau_26 / T_Gal
        ism57_R13 = Peff * f_Gd_R13 * 5.7 * tau_26 / T_Gal
        ism23_M14 = Peff * 2.3 * tau_marks / T_Gal
        print(f"  {slbl:33s}: phi_OC={c_oc/tot:.2f}, P_eff={Peff:.3f} | ISM(K=2.3)={ism23*1e3:.2f}e-3 (K=5.7:{ism57*1e3:.2f}e-3, 2.41x/2.3:{ism23_R13*1e3:.2f}e-3, 2.41x/5.7:{ism57_R13*1e3:.2f}e-3, M14/2.3:{ism23_M14*1e3:.2f}e-3)")
        if "OC=0.50" in slbl:
            assert c_oc/tot > 0.69 and ism23 < 3.2e-3
        if "Issa" in slbl:
            assert c_oc/tot > 0.90 and ism57 < 4.0e-3 and ism23_R13 < 4.0e-3 and ism23_M14 < 2.3e-3

    # 9. Theorem 4: Anti-correlated (g,n) driver-pair coupling (2607.09208 Tables 1-2)
    print("\n[THEOREM 4] Anti-Correlated (g,n) Driver Pairs (2607.09208)")
    for plbl, ea, eb in [
        ("92Mo/94Mo via 94Mo(g,n) [W7]",      1.30, 1/2.12),
        ("92Mo/94Mo via 94Mo(g,n) [M25z01S4]",1.40, 1/1.70),
        ("96Ru/98Ru via 98Ru(g,n) [W7]",      2.04, 1/2.48),
        ("96Ru/98Ru via 98Ru(g,n) [M25z01S4]",2.00, 1/1.80),
        ("112Sn/114Sn via 114Sn(g,n) [W7]",   1.27, 1/2.59),
    ]:
        print(f"  {plbl:36s}: ratio swing={ea/eb:.2f}x | indep-box overestimate of min={np.sqrt(min(ea, 1/eb)):.2f}x")

    # 10. Theorem 5: Complete 35-nuclide taxonomy table & counts (f_SD<=0.06, f_OC<=0.50, f_rot<=0.20)
    counts = {"CLOSED": 0, "MARGINAL": 0, "NUC_BFMC": 0, "NUC_UNION": 0, "OBS_R2": 0, "OBS_R3": 0}
    obs_list = []
    print("\n[THEOREM 5] Complete 35-Nuclide Solar-Normalized Budget (2025 Crisis: f_SD<=0.06, f_OC<=0.50, f_rot<=0.20)")
    print(f"  {'Iso':6s} {'CCSN':>6s} {'OC_S20':>6s} {'Rot_m':>6s} {'SDIa*':>6s} {'AGB':>5s} | {'MaxNom':>6s} {'MaxBFMC':>7s} {'MaxUni':>6s} | Class")
    for i, iso in enumerate(P35):
        def max_ach(gcv, gov, grv, gsv):
            items = sorted([(gov, 0.50), (grv, 0.20), (gcv, 1.00)], key=lambda x: -x[0])
            rem, s = 1.0, g_agb[i] + 0.06 * gsv
            for val, cap in items:
                tk = min(rem, cap)
                s += tk * val
                rem -= tk
            return float(s)
        mn = max_ach(g_ccsn[i], eta_sec*P_s20_iso[i], 2.08*g_rot_mid[i], g_sdia[i])
        mb = max_ach(g_ccsn[i]*bfmc_ccsn_up[i], eta_sec*P_s20_iso[i]*bfmc_ccsn_up[i], 2.08*g_rot_hi[i], g_sdia[i]*bfmc_snia_up[i])
        mu = max_ach(g_ccsn[i]*tot_ccsn_up[i], eta_sec*P_s20_iso[i]*tot_ccsn_up[i], 2.08*g_rot_hi[i]*mc_ccsn_up[i], g_sdia[i]*tot_snia_up[i])
        if mn >= 0.50: cls = "CLOSED"
        elif mn >= 1.0/3.0: cls = "MARGINAL"
        elif mb >= 0.50: cls = "NUC_BFMC"
        elif mu >= 0.50: cls = "NUC_UNION"
        elif mu >= 1.0/3.0:
            cls = "OBS_R2"
            obs_list.append((iso, round(mn,3), round(mb,3), round(mu,3)))
        else:
            cls = "OBS_R3"
            obs_list.append((iso, round(mn,3), round(mb,3), round(mu,3)))
        counts[cls] += 1
        print(f"  {iso:6s} {g_ccsn[i]:6.3f} {eta_sec*P_s20_iso[i]:6.3f} {2.08*g_rot_mid[i]:6.3f} {0.06*g_sdia[i]:6.3f} {g_agb[i]:5.3f} | {mn:6.3f} {mb:7.3f} {mu:6.3f} | {cls}")
    print(f"  Taxonomy Counts (f_SD<=0.06): {counts} (sum={sum(counts.values())})")
    print(f"  Astrophysically Obstructed (max Union < 0.50): {obs_list}")
    assert sum(counts.values()) == 35
    assert counts["CLOSED"] == 15 and counts["MARGINAL"] == 7 and counts["NUC_BFMC"] == 5 and counts["NUC_UNION"] == 3
    assert counts["OBS_R2"] == 3 and counts["OBS_R3"] == 2
    assert {x[0] for x in obs_list} == {"92Mo", "94Mo", "96Ru", "115Sn", "136Ce"}

    print(f"\nALL VERIFICATIONS PASSED in {time.time()-t0:.2f} s.")

if __name__ == "__main__":
    main()
