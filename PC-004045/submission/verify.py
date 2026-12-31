#!/usr/bin/env python3
"""
Self-contained verification script for PC-004045 (Revision 2):
  Intrinsic rates and mass-dependent selection of tidal disruption events in dwarf galaxies.

Requirements: Python 3 stdlib + numpy + scipy ONLY. Zero network calls, zero external files.
Embeds verbatim published catalog tables from:
  - Yao et al. (2023), ApJL 955, L6 (arXiv:2303.06523), Tables 2, 3, 4 (N=33 ZTF TDEs)
  - Hannah et al. (2024, 2025), ApJ (arXiv:2407.10911, 2412.19935), Table 1 (N=91 galaxies)
  - Pfister et al. (2020), MNRAS 497, 2276 (arXiv:2003.08133), Table 1 (all N=44 numeric bulge+NSC components)
  - Desai, Hinkle, Shappee et al. (Nov 2026) (arXiv:2611.21731), Tables 1 & 3 (N=21 ASAS-SN std TDEs)
  - Grotova et al. (2025), A&A 697, A159 (arXiv:2504.08424), Tables 1, 3, 4 (N=31 eROSITA-DE TDEs)
  - Sazonov et al. (2021), MNRAS 508, 3820 (arXiv:2108.02449), Tables 1 & 3 (N=13 eROSITA-RU TDEs)

Published analytical relations embedded verbatim:
  - Baldry et al. (2012), MNRAS 421, 621 (arXiv:1111.5707): double-Schechter GSMF
  - Greene, Strader & Ho (2020), ARA&A 58, 257 (arXiv:1911.09678), Table 5: M_BH-M_*, M_BH-sigma_*
  - Neumayer, Seth & Boker (2020), A&ARv 28, 4 (arXiv:2001.03626) / Sanchez-Janssen+2019 (1812.01019): f_NSC(M_*)
  - Zou, Gallo, Seth et al. (Oct 2025) (arXiv:2510.05252): Chandra MBH occupation fraction f_occ(M_*)
  - Hannah et al. (2024) Table 2: Early/Late nucleated rho_5pc(M_gal) and gamma(M_gal)
  - Morrison & McCammon (1983), ApJ 270, 119, Table 2: ISM photoelectric cross-section sigma(E)
  - Calzetti et al. (2000), ApJ 533, 682 (astro-ph/9911459): dust attenuation curve k'(lambda)
"""

import math
import numpy as np
from scipy import integrate, optimize, stats

# =============================================================================
# EMBEDDED PUBLISHED TABLES (VERBATIM FROM ARXIV LATEX SOURCES)
# =============================================================================

# Yao et al. (2023) arXiv:2303.06523 (N=33):
# (iau, survey, z, logT_bb, logL_g, logL_bb, t_half, D_max_t, z_max_t, z_max_h,
#  f_loss, logM_gal, u_r, EBV_h, logM_BH, logM_BH_err, sigma_star, method)
YAO_2023 = [
    ('AT2018iih', 'ZTF-I', 0.212, 4.22, 44.11, 44.59, 117.5, 1501.0, 0.291, 0.6, 0.525, 10.69, 2.17, 0.13, 7.93, 0.35, 148.64, 'M-sigma'),
    ('AT2018jbv', 'ZTF-I', 0.34, 4.5, 44.23, 45.33, 100.3, 2052.0, 0.381, 0.52, 0.328, 10.2, 1.98, 0.15, 6.77, 0.4, None, 'M-Mgal'),
    ('AT2018lna', 'ZTF-I', 0.0914, 4.49, 43.21, 44.27, 45.7, 488.0, 0.106, 0.26, 0.241, 9.5, 1.84, 0.06, 5.56, 0.51, None, 'M-Mgal'),
    ('AT2019baf', 'ZTF-I', 0.089, 4.1, 43.52, 43.81, 50.8, 668.0, 0.141, 0.43, 0.475, 10.27, 1.75, 0.17, 6.89, 0.24, None, 'M-Mgal'),
    ('AT2019azh', 'ZTF-I', 0.0222, 4.46, 43.3, 44.31, 68.8, 547.0, 0.118, 0.41, 0.652, 9.88, 1.76, 0.06, 6.44, 0.33, 67.99, 'M-sigma'),
    ('AT2019bhf', 'ZTF-I', 0.121, 4.14, 43.46, 43.81, 39.0, 630.0, 0.134, 0.45, 0.207, 10.39, 1.96, 0.12, 7.1, 0.24, None, 'M-Mgal'),
    ('AT2019cmw', 'ZTF-I', 0.519, 4.34, 44.68, 45.41, 42.9, 3714.0, 0.626, 0.63, 0.288, 10.88, 2.22, 0.16, 7.94, 0.42, None, 'M-Mgal'),
    ('AT2019dsg', 'ZTF-I', 0.0512, 4.41, 43.18, 44.05, 62.8, 465.0, 0.101, 0.42, 0.526, 10.34, 2.12, 0.01, 6.9, 0.32, 86.89, 'M-sigma'),
    ('AT2019ehz', 'ZTF-I', 0.074, 4.29, 43.28, 43.9, 43.7, 521.0, 0.112, 0.32, 0.38, 9.65, 1.93, 0.13, 5.81, 0.46, None, 'M-Mgal'),
    ('AT2019qiz', 'ZTF-I', 0.0151, 4.23, 42.9, 43.4, 29.5, 322.0, 0.0714, 0.27, 0.545, 10.28, 2.36, 0.03, 6.48, 0.33, 69.7, 'M-sigma'),
    ('AT2019vcb', 'ZTF-I', 0.089, 4.11, 43.35, 43.65, 38.2, 546.0, 0.117, 0.44, 0.309, 9.77, 1.54, 0.1, 6.03, 0.36, None, 'M-Mgal'),
    ('AT2020pj', 'ZTF-I', 0.068, 4.1, 42.95, 43.24, 29.6, 335.0, 0.0742, 0.35, 0.158, 10.01, 2.01, 0.17, 6.44, 0.31, None, 'M-Mgal'),
    ('AT2020mot', 'ZTF-I', 0.069, 4.29, 43.22, 43.84, 88.7, 485.0, 0.105, 0.49, 0.515, 10.4, 2.2, 0.12, 6.66, 0.34, 76.61, 'M-sigma'),
    ('AT2020neh', 'ZTF-I', 0.062, 4.19, 43.26, 43.7, 22.8, 501.0, 0.108, 0.38, 0.269, 9.8, 1.49, 0.12, 5.43, 0.46, 40.0, 'M-sigma'),
    ('AT2020ysg', 'ZTF-I', 0.277, 4.37, 44.24, 45.04, 96.5, 1963.0, 0.367, 0.56, 0.463, 10.7, 2.09, 0.07, 8.04, 0.33, 157.78, 'M-sigma'),
    ('AT2020vdq', 'ZTF-I', 0.045, 4.16, 42.62, 42.99, 35.2, 227.0, 0.0511, 0.27, 0.21, 9.25, 1.69, 0.06, 5.59, 0.37, 43.56, 'M-sigma'),
    ('AT2020vwl', 'ZTF-II', 0.0325, 4.3, 43.13, 43.77, 49.6, 515.0, 0.111, 0.27, 0.623, 9.89, 2.08, 0.05, 5.79, 0.35, 48.49, 'M-sigma'),
    ('AT2020wey', 'ZTF-II', 0.0274, 4.32, 42.47, 43.15, 19.1, 228.0, 0.0514, 0.24, 0.302, 9.67, 2.05, 0.11, 5.4, 0.38, 39.36, 'M-sigma'),
    ('AT2020yue', 'ZTF-II', 0.204, 4.06, 44.0, 44.24, 82.3, 1399.0, 0.274, 0.59, 0.465, 10.19, 1.48, 0.16, 6.75, 0.32, None, 'M-Mgal'),
    ('AT2020abri', 'ZTF-II', 0.178, 4.1, 43.66, 43.95, 48.4, 948.0, 0.194, 0.36, 0.261, 9.54, 1.85, 0.05, 5.62, 0.51, None, 'M-Mgal'),
    ('AT2020acka', 'ZTF-II', 0.338, 4.45, 44.47, 45.44, 55.7, 3629.0, 0.614, 0.7, 0.514, 11.03, 2.21, 0.21, 8.23, 0.4, 174.47, 'M-sigma'),
    ('AT2021axu', 'ZTF-II', 0.192, 4.58, 43.75, 45.05, 57.3, 1253.0, 0.249, 0.51, 0.368, 10.2, 1.78, 0.06, 6.59, 0.55, 73.5, 'M-sigma'),
    ('AT2021crk', 'ZTF-II', 0.155, 4.3, 43.5, 44.14, 31.1, 831.0, 0.173, 0.48, 0.216, 9.89, 1.28, 0.06, 6.12, 0.39, 57.62, 'M-sigma'),
    ('AT2021ehb', 'ZTF-II', 0.018, 4.44, 42.58, 43.54, 74.2, 265.0, 0.0593, 0.27, 0.661, 10.23, 2.34, 0.01, 7.16, 0.32, 99.58, 'M-sigma'),
    ('AT2021jjm', 'ZTF-II', 0.153, 4.17, 43.59, 43.99, 38.2, 893.0, 0.184, 0.52, 0.304, 9.47, 1.13, 0.11, 5.51, 0.51, None, 'M-Mgal'),
    ('AT2021mhg', 'ZTF-II', 0.073, 4.49, 43.22, 44.28, 31.9, 595.0, 0.127, 0.31, 0.399, 9.65, 2.05, 0.12, 6.13, 0.37, 57.78, 'M-sigma'),
    ('AT2021nwa', 'ZTF-II', 0.047, 4.51, 42.68, 43.81, 103.3, 301.0, 0.0669, 0.36, 0.483, 10.13, 2.24, 0.06, 7.22, 0.32, 102.44, 'M-sigma'),
    ('AT2021qth', 'ZTF-II', 0.0805, 3.96, 43.14, 43.3, 54.9, 481.0, 0.104, 0.31, 0.374, 9.73, 1.91, 0.4, 5.95, 0.48, None, 'M-Mgal'),
    ('AT2021sdu', 'ZTF-II', 0.059, 4.3, 43.09, 43.73, 23.2, 488.0, 0.106, 0.42, 0.34, 10.15, 1.45, 0.07, 6.68, 0.29, None, 'M-Mgal'),
    ('AT2021uqv', 'ZTF-II', 0.106, 4.29, 43.15, 43.77, 50.9, 525.0, 0.113, 0.49, 0.251, 10.14, 1.65, 0.21, 6.27, 0.39, 62.3, 'M-sigma'),
    ('AT2021utq', 'ZTF-II', 0.127, 4.39, 43.39, 44.22, 58.0, 736.0, 0.155, 0.45, 0.39, 9.66, 1.49, 0.09, 5.84, 0.43, None, 'M-Mgal'),
    ('AT2021yzv', 'ZTF-II', 0.286, 4.43, 44.07, 45.01, 121.7, 1920.0, 0.36, 0.61, 0.456, 10.83, 2.15, 0.13, 7.9, 0.4, 146.38, 'M-sigma'),
    ('AT2021yte', 'ZTF-II', 0.053, 4.29, 42.9, 43.52, 42.1, 385.0, 0.0847, 0.29, 0.413, 9.17, 1.38, 0.15, 5.13, 0.45, 34.22, 'M-sigma'),
]

# Hannah et al. (2024, 2025) arXiv:2407.10911 & 2412.19935 Table 1 (N=91):
# (name, type, logM_gal, NSC, gamma, log_rho_5pc, logM_BH, src_MBH,
#  log_Ndot_EHS, log_Ndot_EHS_err, log_Ndot_raw, BW_cusp)
HANNAH_2025 = [
    ('BTS 076', 'Late', 7.51, True, -2.41, 0.41, 4.03, 5, -7.66, 0.21, -7.66, True),
    ('BTS 109', 'Late', 6.58, True, -2.97, 0.15, 3.12, 5, -6.4, 0.57, -6.4, True),
    ('DDO 084', 'Late', 8.53, True, -2.9, 1.1, 5.03, 5, -6.14, 0.39, -6.14, True),
    ('ESO 274-1', 'Late', 9.12, True, -2.71, 2.3, 5.61, 5, -4.74, 0.29, -4.74, True),
    ('IC 5052', 'Late', 9.18, True, -2.42, 2.4, 5.67, 5, -5.16, 0.28, -5.16, True),
    ('LeG 09', 'Early', 6.99, True, -2.15, 1.24, 3.26, 5, -6.22, 0.23, -6.22, True),
    ('NGC 0584', 'Early', 10.56, False, -1.38, 3.74, 8.11, 3, None, None, -4.97, False),
    ('NGC 0596', 'Early', 10.46, True, -1.45, 3.75, 7.89, 4, -5.83, 0.16, -4.89, False),
    ('NGC 0821', 'Early', 10.7, False, -1.36, 4.03, 8.22, 1, None, None, -4.78, False),
    ('NGC 1374', 'Early', 10.3, False, -0.4, 3.64, 8.77, 3, None, None, -5.27, False),
    ('NGC 1399', 'Early', 11.16, True, -1.12, 2.63, 8.94, 3, None, None, -5.46, False),
    ('NGC 1427', 'Early', 10.39, True, -2.24, 3.7, 7.97, 4, -6.0, 0.52, -4.71, True),
    ('NGC 1439', 'Early', 10.49, True, -2.23, 4.02, 7.86, 4, -4.99, 0.56, -4.16, True),
    ('NGC 2300', 'Early', 10.81, False, -0.82, 2.47, 9.09, 4, None, None, -5.68, False),
    ('NGC 2434', 'Early', 10.58, True, -1.15, 3.98, 8.29, 4, None, None, -4.96, False),
    ('NGC 2778', 'Early', 9.94, True, -2.05, 4.29, 7.15, 3, -3.33, 0.4, -3.33, True),
    ('NGC 2787', 'Late', 9.95, True, -1.31, 3.7, 7.61, 3, -5.24, 0.18, -4.9, False),
    ('NGC 2903', 'Late', 10.4, True, -1.65, 3.45, 7.06, 1, -5.0, 0.11, -5.0, False),
    ('NGC 3115B', 'Early', 9.03, True, -1.85, 2.9, 4.69, 4, -4.5, 0.2, -4.5, True),
    ('NGC 3274', 'Late', 8.22, True, -2.84, 1.92, 4.73, 5, -5.07, 0.24, -5.07, True),
    ('NGC 3344', 'Late', 9.9, True, -1.62, 3.49, 6.54, 4, -4.69, 0.12, -4.69, False),
    ('NGC 3379', 'Early', 10.63, False, -1.08, 3.51, 8.62, 3, None, None, -4.9, False),
    ('NGC 3384', 'Early', 10.13, True, -1.98, 3.75, 7.04, 3, -4.12, 0.29, -4.12, True),
    ('NGC 3412', 'Early', 10.01, True, -2.23, 2.87, 7.31, 4, -5.66, 0.65, -5.61, True),
    ('NGC 3522', 'Early', 9.69, True, -1.94, 3.73, 7.1, 4, -4.17, 0.4, -4.17, True),
    ('NGC 3585', 'Early', 10.93, False, -1.23, 3.8, 8.52, 3, None, None, -4.94, False),
    ('NGC 3607', 'Early', 10.87, False, -0.95, 3.48, 8.15, 3, None, None, -5.0, False),
    ('NGC 3608', 'Early', 10.45, False, -0.98, 3.74, 8.66, 3, None, None, -4.88, False),
    ('NGC 3610', 'Early', 10.8, False, -1.77, 4.05, 8.1, 4, None, None, -4.72, True),
    ('NGC 3640', 'Early', 10.9, False, -0.23, 3.56, 7.89, 3, -5.65, 0.04, -4.76, False),
    ('NGC 3945', 'Early', 10.54, True, -2.4, 4.11, 6.94, 3, -3.35, 0.33, -3.35, True),
    ('NGC 4026', 'Early', 10.06, True, -1.67, 3.93, 8.26, 3, None, None, -5.07, False),
    ('NGC 4242', 'Late', 9.1, True, -3.07, 1.67, 5.59, 5, -5.51, 0.38, -5.51, True),
    ('NGC 4262', 'Early', 9.97, True, -1.32, 4.17, 8.61, 4, None, None, -4.81, False),
    ('NGC 4291', 'Early', 10.5, False, -0.56, 2.91, 8.99, 3, None, None, -5.45, False),
    ('NGC 4342', 'Early', 9.93, True, -1.99, 4.48, 8.65, 3, None, None, -4.35, True),
    ('NGC 4365', 'Early', 11.09, True, -0.5, 2.97, 8.89, 4, None, None, -5.28, False),
    ('NGC 4377', 'Early', 10.02, True, -2.29, 3.16, 7.62, 4, -5.64, 0.77, -5.28, True),
    ('NGC 4379', 'Early', 9.92, True, -2.32, 3.96, 7.48, 4, -4.1, 0.5, -3.92, True),
    ('NGC 4382', 'Early', 11.02, False, -0.57, 2.99, 7.11, 3, -5.18, 0.25, -5.18, False),
    ('NGC 4387', 'Early', 9.84, True, -2.15, 3.75, 7.16, 4, -4.28, 0.4, -4.28, True),
    ('NGC 4434', 'Early', 10.03, True, -1.87, 4.17, 7.85, 3, -5.11, 0.18, -4.31, True),
    ('NGC 4458', 'Early', 9.73, False, -0.62, 3.79, 7.12, 4, -4.53, 0.08, -4.53, False),
    ('NGC 4464', 'Early', 9.58, True, -1.53, 3.7, 7.57, 4, -5.19, 0.21, -4.91, False),
    ('NGC 4467', 'Early', 9.04, True, -1.33, 3.58, 6.41, 4, -4.73, 0.04, -4.73, False),
    ('NGC 4472', 'Early', 11.3, True, -1.46, 2.76, 9.4, 3, None, None, -5.31, False),
    ('NGC 4473', 'Early', 10.49, False, -0.81, 3.52, 7.95, 3, -6.16, 0.11, -4.96, False),
    ('NGC 4474', 'Early', 9.97, True, -2.18, 3.61, 6.97, 4, -4.1, 0.42, -4.1, True),
    ('NGC 4478', 'Early', 10.08, True, -1.79, 3.61, 7.81, 4, -5.57, 0.13, -4.89, True),
    ('NGC 4483', 'Early', 9.72, True, -1.66, 3.87, 7.16, 4, -4.44, 0.19, -4.44, False),
    ('NGC 4486B', 'Early', 9.33, False, -1.0, 3.46, 8.78, 3, None, None, -6.59, False),
    ('NGC 4489', 'Early', 9.65, True, -1.35, 3.42, 6.13, 4, -4.77, 0.1, -4.77, False),
    ('NGC 4494', 'Early', 10.68, False, -1.44, 4.24, 7.91, 4, -5.36, 0.17, -4.38, False),
    ('NGC 4517', 'Late', 9.86, True, -2.72, 2.12, 5.97, 4, -5.33, 0.42, -5.33, True),
    ('NGC 4528', 'Early', 9.85, True, -1.55, 3.71, 7.24, 4, -4.69, 0.13, -4.69, False),
    ('NGC 4551', 'Early', 9.86, True, -1.88, 3.62, 7.2, 4, -4.68, 0.28, -4.68, True),
    ('NGC 4552', 'Early', 10.7, True, -2.15, 3.52, 8.7, 3, None, None, -4.77, True),
    ('NGC 4589', 'Early', 10.72, False, -0.79, 3.33, 8.67, 4, None, None, -5.61, False),
    ('NGC 4592', 'Late', 9.45, True, -2.99, 2.33, 5.93, 5, -2.89, 1.42, -2.89, True),
    ('NGC 4600', 'Early', 9.01, True, -2.02, 2.83, 6.59, 4, -5.31, 0.37, -5.31, True),
    ('NGC 4605', 'Late', 9.17, True, -2.9, 2.97, 5.4, 4, -3.0, 0.38, -3.0, True),
    ('NGC 4612', 'Early', 9.97, True, -2.53, 3.7, 6.77, 4, -3.81, 0.41, -3.81, True),
    ('NGC 4623', 'Early', 9.71, True, -2.85, 3.58, 6.68, 4, -3.08, 0.73, -3.08, True),
    ('NGC 4638', 'Early', 10.14, True, -1.36, 4.37, 7.51, 4, -4.3, 0.13, -4.08, False),
    ('NGC 4649', 'Early', 11.18, False, -1.47, 3.02, 9.67, 3, None, None, -5.43, False),
    ('NGC 4660', 'Early', 9.93, False, -2.65, 4.57, 8.59, 4, None, None, -3.15, True),
    ('NGC 4733', 'Early', 9.83, True, -3.98, 3.24, 6.12, 4, -4.24, 0.2, -4.24, True),
    ('NGC 5011C', 'Early', 7.52, True, -2.63, 0.98, 3.96, 5, -5.91, 0.24, -5.91, True),
    ('NGC 5055', 'Late', 10.5, True, -1.66, 3.58, 8.92, 1, None, None, -6.67, False),
    ('NGC 5068', 'Late', 9.39, True, -1.84, 2.27, 5.88, 5, -5.93, 0.23, -5.93, True),
    ('NGC 5195', 'Early', 10.1, True, -1.77, 4.09, 7.57, 4, -4.65, 0.25, -4.36, True),
    ('NGC 5236', 'Late', 10.44, True, -2.54, 3.95, 6.91, 5, -3.28, 0.57, -3.28, True),
    ('NGC 5238', 'Late', 7.75, True, -2.94, 1.59, 4.27, 5, -4.69, 0.25, -4.69, True),
    ('NGC 5457', 'Late', 10.21, True, -1.81, 3.05, 6.41, 1, -5.06, 0.07, -5.06, True),
    ('NGC 5557', 'Early', 10.88, False, -0.72, 3.39, 9.16, 4, None, None, -5.05, False),
    ('NGC 5576', 'Early', 10.58, False, -1.11, 4.0, 8.43, 3, None, None, -4.71, False),
    ('NGC 5813', 'Early', 11.08, False, -0.01, 2.37, 8.85, 3, None, None, -5.13, False),
    ('NGC 5982', 'Early', 10.97, False, -0.53, 2.68, 8.89, 4, None, None, -5.31, False),
    ('NGC 6503', 'Late', 9.64, True, -2.32, 3.06, 6.3, 1, -4.36, 0.06, -4.36, True),
    ('NGC 7457', 'Early', 9.88, True, -2.58, 3.79, 6.95, 3, -3.52, 0.38, -3.52, True),
    ('NGC 7713', 'Late', 8.97, True, -3.36, 1.5, 5.47, 5, -5.65, 0.34, -5.65, True),
    ('NGC 7727', 'Late', 10.67, False, -1.29, 3.68, 7.59, 4, -5.1, 0.13, -4.79, False),
    ('PGC 4310323', 'Late', 6.61, True, -2.76, 0.87, 3.15, 5, -5.98, 0.21, -5.98, True),
    ('UGC 07242', 'Late', 7.75, True, -2.88, 1.05, 4.27, 5, -6.01, 0.22, -6.01, True),
    ('VCC 1199', 'Early', 8.6, True, -1.59, 2.99, 5.39, 5, -5.12, 0.22, -5.12, False),
    ('VCC 1440', 'Early', 8.83, True, -1.61, 2.85, 5.7, 5, -5.37, 0.15, -5.37, False),
    ('VCC 1545', 'Early', 8.85, True, -1.23, 2.37, 5.72, 5, -6.27, 0.1, -6.27, False),
    ('VCC 1627', 'Early', 8.8, True, -1.27, 3.08, 5.66, 5, -5.45, 0.12, -5.45, False),
    ('[KK2000] 03', 'Early', 8.16, True, -1.84, 1.21, 4.81, 5, -7.2, 0.09, -7.2, True),
    ('[KK2000] 53', 'Early', 6.85, True, -1.65, 0.84, 3.07, 5, -7.62, 0.33, -7.62, False),
    ('[KK98] 096', 'Early', 7.07, True, -2.31, 1.1, 3.36, 5, -6.37, 0.22, -6.37, True),
]

# Pfister et al. (2020) arXiv:2003.08133 Table 1 (all N=44 numeric bulge & NSC components;
# excludes the 9 massive bulges with M_BH >= 10^8 M_sun marked xmark in Table 1):
# (name, component, logM_BH, log_rho_inf, log_Gamma)
PFISTER_2020_TABLE1 = [
    ('Milky Way', 'bulge', 6.6, 1.29, -6.84),
    ('Milky Way', 'NSC', 6.6, 5.98, -4.04),
    ('Circinus', 'bulge', 6.25, 3.43, -5.5),
    ('Circinus', 'NSC', 6.25, 4.6, -4.74),
    ('M32', 'bulge', 6.4, 3.4, -5.45),
    ('M32', 'NSC', 6.4, 6.46, -4.16),
    ('NGC 205', 'bulge', 4.4, 1.67, -8.45),
    ('NGC 205', 'NSC', 4.4, 6.36, -4.78),
    ('NGC 5102', 'bulge', 5.94, 3.33, -5.86),
    ('NGC 5102', 'NSC', 5.94, 5.67, -4.21),
    ('NGC 5102', 'NSC', 5.94, 5.34, -4.76),
    ('NGC 5206', 'bulge', 5.67, 2.62, -6.55),
    ('NGC 5206', 'NSC', 5.67, 4.16, -5.66),
    ('NGC 5206', 'NSC', 5.67, 5.15, -4.94),
    ('ESO 558-G009', 'bulge', 7.26, 2.53, -5.52),
    ('IC 2560', 'bulge', 6.49, 0.4, -7.61),
    ('J0437+2456', 'bulge', 6.51, 3.04, -5.6),
    ('Mrk 1029', 'bulge', 6.33, 2.65, -6.04),
    ('NGC 0253', 'bulge', 7.0, 2.68, -5.71),
    ('NGC 1068', 'bulge', 6.75, 1.51, -6.76),
    ('NGC 1320', 'bulge', 6.78, 4.65, -4.55),
    ('NGC 2273', 'bulge', 6.97, 3.56, -5.07),
    ('NGC 2960', 'bulge', 7.06, 3.84, -4.87),
    ('NGC 3031', 'bulge', 7.83, 3.79, -4.87),
    ('NGC 3079', 'bulge', 6.38, 0.85, -7.95),
    ('NGC 3227', 'bulge', 7.88, 1.94, -5.93),
    ('NGC 3368', 'bulge', 6.89, 2.45, -5.78),
    ('NGC 3393', 'bulge', 7.49, 2.34, -5.52),
    ('NGC 3627', 'bulge', 6.95, 4.05, -4.97),
    ('NGC 4151', 'bulge', 7.68, 3.43, -4.95),
    ('NGC 4258', 'bulge', 7.6, 2.97, -5.48),
    ('NGC 4303', 'bulge', 6.58, 2.82, -5.73),
    ('NGC 4388', 'bulge', 6.9, -0.07, -7.73),
    ('NGC 4501', 'bulge', 7.13, 2.59, -5.65),
    ('NGC 4736', 'bulge', 6.78, 2.66, -5.75),
    ('NGC 4826', 'bulge', 6.07, 1.25, -7.52),
    ('NGC 4945', 'bulge', 6.15, 4.4, -5.09),
    ('NGC 5495', 'bulge', 7.04, 2.98, -5.43),
    ('NGC 5765', 'bulge', 7.72, 1.84, -5.79),
    ('NGC 6264', 'bulge', 7.51, 1.06, -6.38),
    ('NGC 6323', 'bulge', 7.02, 2.42, -5.8),
    ('NGC 7582', 'bulge', 7.67, 3.37, -4.99),
    ('UGC 3789', 'bulge', 7.06, 4.2, -4.64),
    ('UGC 6093', 'bulge', 7.41, 1.59, -6.09),
]

# Desai, Hinkle, Shappee et al. (Nov 2026) arXiv:2611.21731 Standard Sample (N=21):
# (iau, disc, z, M_g_peak, logL_bb, logM_BH, method, logM_old_formed, logM_burst_formed,
#  t_burst_Gyr, Ha_EW, Hd_A)
# Note: Bagpipes table reports formed stellar masses; text explicitly notes TDE 2023clx has surviving M_* = 10^8.8 M_sun.
DESAI_2026 = [
    ('\\nodata', 'ASASSN-14ae', 0.0436, -19.43, 43.96, 6.12, 'plateau', 9.63, 7.89, 0.196, 0.7, 3.4),
    ('\\nodata', 'ASASSN-14li', 0.0206, -18.36, 44.08, 6.14, 'plateau', 3.78, 9.2, 1.235, 0.6, 5.7),
    ('\\nodata', 'ASASSN-15oi', 0.0479, -20.58, 44.29, 5.86, 'plateau', 10.15, 7.65, 0.104, -0.1, 1.9),
    ('2018fyk', 'ASASSN-18ul', 0.059, -19.39, 44.6, 7.54, 'plateau', 10.25, 8.14, 0.119, 1.26, -1.24),
    ('2018hyz', 'ASASSN-18zj', 0.0457, -19.97, 44.16, 6.91, 'plateau', 10.35, 8.47, 0.284, 0.35, 5.43),
    ('2018zr', 'PS18kh', 0.071, -19.99, 43.86, 7.01, 'plateau', 10.0, 7.07, 0.073, 0.96, -0.29),
    ('2019ahk', 'ASASSN-19bt', 0.0262, -20.22, 44.02, 6.88, 'plateau', 9.61, 8.57, 1.206, 27.97, 6.08),
    ('2019azh', 'ASASSN-19dj', 0.0223, -19.53, 44.38, 6.43, 'plateau', 9.23, 9.25, 0.662, 1.73, 7.67),
    ('2019dsg', 'ZTF19aapreis', 0.0512, -19.05, 44.44, 6.88, 'plateau', 10.36, 6.38, 1.884, 11.53, -0.82),
    ('2019qiz', 'ZTF19abzrhgq', 0.0151, -18.52, 43.53, 5.42, 'plateau', 7.83, 8.83, 0.5, 0.02, 0.87),
    ('2020neh', 'ZTF20abgwfek', 0.062, -19.3, 43.78, 5.46, 'plateau', 10.23, 8.36, 0.083, 30.67, 1.86),
    ('2020vwl', 'Gaia20etp', 0.0325, -18.25, 43.9, 6.08, 'plateau', 9.89, 7.55, 0.143, 0.04, 0.2),
    ('2022bdw', 'ATLAS22dth', 0.0378, -18.65, 44.3, 6.19, 'plateau', 9.92, 8.13, 0.11, 9.41, 1.61),
    ('2022dbl', 'ASASSN-22ci', 0.0284, -18.28, 43.69, 5.68, 'plateau', 10.06, 7.85, 0.217, 0.23, 2.15),
    ('2022dsb', 'ASASSN-22cs', 0.0234, -18.27, 44.54, 6.58, 'plateau', 10.21, 9.51, 0.371, 13.87, 4.66),
    ('2022hvp', 'ZTF22aagyuao', 0.112, -21.69, 45.35, 7.47, 'plateau', 10.72, 5.88, 1.512, 0.51, -1.02),
    ('2022lri', 'ATLAS22pnz', 0.0328, -18.02, 44.31, 5.05, 'host-scaling', 9.8, 7.19, 0.077, 0.73, -1.12),
    ('2023clx', 'ASASSN-23bd', 0.0111, -17.03, 42.74, 4.63, 'plateau', 9.28, 7.0, 0.131, 3.37, 0.52),
    ('2023mhs', 'ZTF23aaqdjhi', 0.0482, -20.74, 44.32, 6.19, 'host-scaling', 10.4, 8.38, 0.097, 13.92, 2.38),
    ('2024pvu', 'ZTF18abxnvoz', 0.0488, -19.6, 43.951, 7.9, 'host-scaling', 4.68, 10.19, 1.453, 0.63, 4.03),
    ('2024tvd', 'ZTF22aaigqsr', 0.0449, -19.44, 43.719, 5.5, 'plateau', None, None, None, None, None),
]

# Grotova et al. (2025) arXiv:2504.08424 eROSITA-DE (N=31; 28 with surviving M_gal):
# (short, z, z_type, Gamma_peak, kT_keV_first, logM_gal_surv)
GROTOVA_2025 = [
    ('J0114', 0.16, 'spec', 4.11, 0.1, 10.9134),
    ('J0141', 0.09, 'spec', 4.15, 0.08, 9.7226),
    ('J0240', 0.21, 'photo', 2.86, 0.2, 10.63),
    ('J0318', 0.27, 'photo', 4.07, 0.05, 10.0333),
    ('J0340', 0.21, 'photo', 2.93, 0.24, 10.5263),
    ('J0341', 0.34, 'photo', 2.65, 0.17, 10.6403),
    ('J0439', 0.15, 'spec', 4.89, 0.08, 11.0197),
    ('J0608', 0.08, 'spec', 4.09, 0.11, 10.1426),
    ('J0615', 0.1, 'photo', 3.24, 0.14, 10.5588),
    ('J0634', 0.13, 'spec', 4.25, 0.12, 10.0279),
    ('J0644', 0.12, 'spec', 6.13, 0.08, 10.1117),
    ('J0707', 0.17, 'photo', 4.14, 0.14, 10.2878),
    ('J0744', 0.04, 'spec', 4.25, 0.1, 9.0711),
    ('J0820', 0.12, 'spec', 5.17, 0.08, 10.1394),
    ('J0823', 0.03, 'spec', 4.12, 0.09, 10.1522),
    ('J0847', None, 'none', 2.75, 0.32, None),
    ('J0916', 0.09, 'spec', 5.4, 0.06, 9.7645),
    ('J1102', 0.33, 'photo', 4.92, 0.08, 10.2847),
    ('J1305', 0.33, 'photo', 3.68, 0.09, 10.2625),
    ('J1401', 0.26, 'photo', 5.19, 0.06, 10.8267),
    ('J1421', 0.06, 'spec', 3.1, 0.17, None),
    ('J1436', 0.19, 'photo', 4.55, 0.1, 10.8236),
    ('J1456', 0.09, 'spec', 5.3, 0.09, 11.0296),
    ('J1459', 0.09, 'spec', 2.94, 0.18, 9.7226),
    ('J1534', 0.02, 'spec', 4.24, 0.12, 10.1489),
    ('J1646', 0.02, 'spec', 4.47, 0.1, None),
    ('J1730', 0.33, 'photo', 3.0, 0.24, 11.1515),
    ('J1901', 0.06, 'spec', 5.05, 0.09, 10.4395),
    ('J1921', 0.06, 'spec', 2.81, 0.2, 10.7514),
    ('J2108', 0.04, 'spec', 3.24, 0.19, 10.673),
    ('J2344', 0.1, 'spec', 4.62, 0.08, 10.1949),
]

# Sazonov et al. (2021) arXiv:2108.02449 eROSITA-RU (N=13):
# (name, z, Lx_02_6_1e43, Vmax_Gpc3, logM_gal, u_r, EBV_h)
SAZONOV_2021 = [
    ('J135514.8+311605', 0.1989, 5.8, 1.9, 9.85, 1.69, 0.58),
    ('J013204.6+122236', 0.132, 4.2, 0.439, 10.46, 2.31, 0.11),
    ('J153503.4+455056', 0.2314, 8.8, 1.87, 10.84, 2.24, 0.5),
    ('J163831.7+534020', 0.581, 25.0, 10.6, 11.71, 2.36, 0.06),
    ('J163030.2+470125', 0.294, 20.0, 4.16, 10.35, 2.03, 0.48),
    ('J021939.9+361819', 0.3879, 25.0, 8.43, 11.25, 2.23, 0.06),
    ('J161001.2+330121', 0.1309, 1.2, 0.235, 10.17, 2.05, 0.26),
    ('J171423.6+085236', 0.036, 0.53, 0.0965, 10.42, 2.26, 0.13),
    ('J071310.6+725627', 0.104, 11.0, 1.06, 9.72, 2.05, 0.68),
    ('J095928.6+643023', 0.454, 89.0, 13.8, 9.88, 1.73, 0.17),
    ('J091747.6+524821', 0.1876, 48.0, 0.747, 9.96, 2.1, 0.58),
    ('J133053.3+734824', 0.1505, 3.4, 0.477, 9.94, 1.89, 0.62),
    ('J144738.4+671821', 0.125, 2.7, 0.179, 10.63, 2.42, 0.04),
]

# =============================================================================
# PHYSICAL CONSTANTS & FLAT LCDM COSMOLOGY (H0=70, Om=0.3, Ol=0.7)
# =============================================================================
H_P = 6.62607015e-27       # erg s
K_B = 1.380649e-16         # erg K^-1
C_L = 2.99792458e10        # cm s^-1
G_N = 6.67430e-8           # cm^3 g^-1 s^-2
MSUN = 1.98847e33          # g
RSUN = 6.957e10            # cm
SIG_SB = 5.670374419e-5    # erg cm^-2 s^-1 K^-4
MPC_CM = 3.08567758149e24  # cm Mpc^-1
NU_G = C_L / 4770e-8       # g-band effective frequency (Hz)
NU_R = C_L / 6231e-8       # r-band effective frequency (Hz)
LOG_LG_ZP = math.log10(NU_G * 4.0 * math.pi * (10.0 * 3.08567758149e18)**2 * 10.0**(-19.44))

Z_GRID = np.linspace(0.0, 2.0, 2001)
D_C_GRID = (299792.458 / 70.0) * np.concatenate(
    [[0.0], integrate.cumulative_trapezoid(1.0 / np.sqrt(0.3 * (1.0 + Z_GRID)**3 + 0.7), Z_GRID)]
)
D_L_GRID = D_C_GRID * (1.0 + Z_GRID)
V_C_GRID = (4.0 * math.pi / 3.0) * (D_C_GRID**3)

# =============================================================================
# PUBLISHED SCALING RELATIONS (VERBATIM)
# =============================================================================
def gsmf_baldry2012(lmg):
    """Baldry et al. (2012) double-Schechter GSMF (dn/dlogM in Mpc^-3 dex^-1) split Early/Late."""
    x = (10.0**lmg) / (10.0**10.66)
    phi_s1 = math.log(10.0) * np.exp(-x) * (3.96e-3 * x**(1.0 - 0.35))
    phi_s2 = math.log(10.0) * np.exp(-x) * (0.79e-3 * x**(1.0 - 1.47))
    phi_early = phi_s1 + 0.15 * phi_s2
    phi_late = 0.85 * phi_s2
    return phi_s1 + phi_s2, phi_early, phi_late

def f_occ_zou2025(lmg):
    """Zou, Gallo, Seth et al. (Oct 2025, arXiv:2510.05252) Chandra MBH occupation fraction."""
    return (1.0 + 3.91 * np.exp(-0.80 * 3.91 * (lmg - 9.46)))**(-1.0 / 3.91)

def f_nsc_early(lmg):
    """Neumayer et al. (2020) / Sanchez-Janssen et al. (2019) early-type nucleation fraction."""
    return 0.90 * np.exp(-((lmg - 8.8) / 1.1)**2)

def f_nsc_late(lmg):
    """Neumayer et al. (2020) Fig. 3 late-type nucleation fraction."""
    return 0.75 / (1.0 + np.exp(-1.35 * (lmg - 7.9))) / (1.0 + np.exp(2.2 * (lmg - 10.6)))

def calzetti_k(lam_um):
    """Calzetti et al. (2000, ApJ 533, 682) Eq. (4) attenuation curve k'(lambda) for 0.12-0.63 um."""
    return 2.659 * (-2.156 + 1.509 / lam_um - 0.198 / lam_um**2 + 0.011 / lam_um**3) + 4.05

def kroupa_hills_suppression(lmb_arr, r_cap_rg=4.0, spin_frac_fast=0.0):
    """Kroupa (2001) IMF parabolic Hills capture suppression g_EH(M_BH)."""
    ms = np.linspace(0.08, 1.0, 1000)
    imf = np.where(ms < 0.5, (ms / 0.5)**(-1.3), (ms / 0.5)**(-2.3))
    rs = ms**0.8
    w = imf * (rs**0.25) * (ms**(-1.0 / 12.0))
    wtot = np.trapezoid(w, ms)
    c_base = ((C_L**2 / (r_cap_rg * G_N))**1.5 * (RSUN**1.5) / (MSUN**0.5)) / MSUN
    mh_base = c_base * (rs**1.5) * (ms**(-0.5))
    c_kerr = ((C_L**2 / (1.4 * G_N))**1.5 * (RSUN**1.5) / (MSUN**0.5)) / MSUN
    mh_kerr = c_kerr * (rs**1.5) * (ms**(-0.5))
    mbh = 10.0**lmb_arr
    g_base = np.array([np.trapezoid(w * (m < mh_base), ms) / wtot for m in mbh])
    if spin_frac_fast <= 0.0:
        return g_base
    g_kerr = np.array([np.trapezoid(w * (m < mh_kerr), ms) / wtot for m in mbh])
    return (1.0 - spin_frac_fast) * g_base + spin_frac_fast * g_kerr

def sigma_mm83(E_keV):
    """Morrison & McCammon (1983, ApJ 270, 119) Table 2 ISM photoelectric cross-section (cm^2 / H)."""
    E = np.asarray(E_keV, dtype=float)
    conds = [E<0.284, E<0.400, E<0.532, E<0.707, E<0.867, E<1.303, E<1.840, E<2.471, E<3.210, E<4.038]
    c0 = np.select(conds, [17.3, 34.6, 78.1, 71.4, 95.5, 308.9, 120.6, 141.3, 202.7, 342.7], default=352.2)
    c1 = np.select(conds, [608.1, 267.9, 18.8, 66.8, 145.8, -380.6, 169.3, 146.8, 104.7, 18.7], default=18.7)
    c2 = np.select(conds, [-2150.0, -476.1, 4.3, -51.4, -61.1, 294.0, -47.7, -31.5, -17.0, 0.0], default=0.0)
    return (c0 + c1 * E + c2 * E**2) * (E**(-3.0)) * 1e-24

E_BOL = np.geomspace(0.005, 15.0, 400)
E_X = np.geomspace(0.2, 2.3, 180)
E_GFIT = np.geomspace(0.3, 2.0, 90)
SIG_X = sigma_mm83(E_X)
SIG_G = sigma_mm83(E_GFIT)

Z_XK = np.geomspace(1e-3, 1.2, 45)
DL_XK = np.interp(Z_XK, Z_GRID, D_L_GRID) * MPC_CM
E_REST_XK = E_X[None, :] * (1.0 + Z_XK[:, None])
SIG_REST_XK = sigma_mm83(E_REST_XK)
E_GREST_XK = E_GFIT[None, :] * (1.0 + Z_XK[:, None])
SIG_GREST_XK = sigma_mm83(E_GREST_XK)

def mcd_dNdE(E_keV, kT_in_keV):
    """Mitsuda et al. (1984) multi-color disk photon spectrum dN/dE for R_out/R_in = 100 (u_min = 100^-0.75)."""
    u = np.geomspace(100.0**(-0.75), 1.0, 70)
    arg = np.clip(E_keV[:, None] / (kT_in_keV * u[None, :]), 1e-4, 500.0)
    integrand = (u[None, :]**(-11.0 / 3.0)) / np.expm1(arg)
    return (E_keV**2) * np.trapezoid(integrand, u, axis=1)

def xray_disk_props(lmb, NH_cm2, f_col=2.0, edd_frac=0.5, single_bb=False):
    """Rest-frame 0.2-2.3 keV band fractions (unabs/abs) and effective 0.3-2.0 keV Gamma_eff."""
    kT_in = 0.050 * f_col * (10.0**(-0.25 * (lmb - 6.0))) * (edd_frac**0.25)
    if single_bb:
        dNb = (E_BOL**2) / np.expm1(np.clip(E_BOL / kT_in, 1e-4, 500.0))
        dNx = (E_X**2) / np.expm1(np.clip(E_X / kT_in, 1e-4, 500.0))
        dNg = (E_GFIT**2) / np.expm1(np.clip(E_GFIT / kT_in, 1e-4, 500.0))
    else:
        dNb = mcd_dNdE(E_BOL, kT_in)
        dNx = mcd_dNdE(E_X, kT_in)
        dNg = mcd_dNdE(E_GFIT, kT_in)
    bol = np.trapezoid(E_BOL * dNb, E_BOL)
    tx = np.exp(-NH_cm2 * SIG_X)
    tg = np.exp(-NH_cm2 * SIG_G)
    fx_unabs = np.trapezoid(E_X * dNx, E_X) / bol
    fx_abs = np.trapezoid(E_X * dNx * tx, E_X) / bol
    yg = np.log(np.maximum(dNg * tg, 1e-40))
    wg = dNg * tg * E_GFIT
    if wg.sum() <= 0:
        gamma_eff = 10.0
    else:
        wg /= wg.sum()
        lx = np.log(E_GFIT)
        mx = np.dot(wg, lx)
        my = np.dot(wg, yg)
        gamma_eff = -np.dot(wg, (lx - mx) * (yg - my)) / np.dot(wg, (lx - mx)**2)
    return kT_in, fx_unabs, fx_abs, gamma_eff

def xray_kcorr_veff_single(lmb, NH_gal, NH_host, F_lim=2e-13, f_col=2.0, edd_frac=0.5, single_bb=False):
    """Cosmologically K-corrected 0.2-2.3 keV effective volume and median-z Gamma_eff."""
    kT_in = 0.050 * f_col * (10.0**(-0.25 * (lmb - 6.0))) * (edd_frac**0.25)
    Lbol = edd_frac * 1.26e38 * (10.0**lmb)
    if single_bb:
        dNb = (E_BOL**2) / np.expm1(np.clip(E_BOL / kT_in, 1e-4, 500.0))
        dNr = (E_REST_XK**2) / np.expm1(np.clip(E_REST_XK / kT_in, 1e-4, 500.0))
        dNg = (E_GREST_XK**2) / np.expm1(np.clip(E_GREST_XK / kT_in, 1e-4, 500.0))
    else:
        dNb = mcd_dNdE(E_BOL, kT_in)
        dNr = mcd_dNdE(E_REST_XK.ravel(), kT_in).reshape(E_REST_XK.shape)
        dNg = mcd_dNdE(E_GREST_XK.ravel(), kT_in).reshape(E_GREST_XK.shape)
    bol = np.trapezoid(E_BOL * dNb, E_BOL)
    tx = np.exp(-NH_gal * SIG_X)[None, :] * np.exp(-NH_host * SIG_REST_XK)
    fx_z = np.trapezoid(E_REST_XK * dNr * tx, E_REST_XK, axis=1) / bol
    flux_z = Lbol * fx_z / (4.0 * math.pi * DL_XK**2)
    if flux_z[0] <= F_lim:
        z0 = math.sqrt(max(flux_z[0] / F_lim, 0.0)) * Z_XK[0]
        ve = float(np.interp(z0, Z_GRID, V_C_GRID)) / (1.0 + z0)
        iz = 0
    else:
        logf = np.log10(np.maximum(flux_z, 1e-40))
        z0 = float(np.interp(math.log10(F_lim), logf[::-1], Z_XK[::-1]))
        ve = float(np.interp(z0, Z_GRID, V_C_GRID)) / (1.0 + z0)
        iz = min(int(np.searchsorted(Z_XK, 0.79 * z0)), len(Z_XK) - 1)
    spec = dNg[iz] * np.exp(-NH_gal * SIG_G - NH_host * SIG_GREST_XK[iz])
    wg = spec * E_GFIT
    if wg.sum() <= 0:
        gam = 10.0
    else:
        wg /= wg.sum()
        lx = np.log(E_GFIT)
        yg = np.log(np.maximum(spec, 1e-40))
        mx = np.dot(wg, lx)
        my = np.dot(wg, yg)
        gam = -np.dot(wg, (lx - mx) * (yg - my)) / np.dot(wg, (lx - mx)**2)
    return z0, ve, gam

# =============================================================================
# SECTION 1: PILLAR 1 — INTRINSIC DWARF TDE RATES (HANNAH+25, PFISTER+20, SFH)
# =============================================================================
def run_pillar1():
    print("=" * 80)
    print("SECTION 1: PILLAR 1 — INTRINSIC DWARF TDE RATE DECOMPOSITION")
    print("=" * 80)
    h_low = [g for g in HANNAH_2025 if g[8] is not None and g[6] < 7.0]
    y = np.array([g[8] for g in h_low])
    rho = np.array([g[5] for g in h_low])
    ngam = np.array([-g[4] for g in h_low])
    mb6 = np.array([g[6] - 6.0 for g in h_low])
    X = np.column_stack([np.ones(len(y)), rho, ngam, mb6])
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    dof = len(y) - 4
    s2 = np.sum(resid**2) / dof
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    r2 = 1.0 - np.sum(resid**2) / np.sum((y - y.mean())**2)
    rms_raw = float(np.std(y))
    rms_res = float(np.sqrt(np.mean(resid**2)))

    h_nobw = [g for g in h_low if not g[11]]
    yn = np.array([g[8] for g in h_nobw])
    rhon = np.array([g[5] for g in h_nobw])
    pn = np.array([-g[4] for g in h_nobw])
    mb6n = np.array([g[6] - 6.0 for g in h_nobw])
    Xn = np.column_stack([np.ones(len(yn)), rhon, pn, mb6n])
    bn, _, _, _ = np.linalg.lstsq(Xn, yn, rcond=None)
    rn = yn - Xn @ bn
    sen = np.sqrt(np.diag((np.sum(rn**2) / (len(yn) - 4)) * np.linalg.inv(Xn.T @ Xn)))
    r2_nobw = 1.0 - np.sum(rn**2) / np.sum((yn - yn.mean())**2)
    rms_nobw = float(np.sqrt(np.mean(rn**2)))

    print(f"Hannah 2025 multivariate OLS (logM_BH<7, N={len(y)}, median -gamma={np.median(ngam):.2f}):")
    print(f"  logNdot = ({beta[0]:.2f}+/-{se[0]:.2f}) + ({beta[1]:.2f}+/-{se[1]:.2f})*log(rho_5pc) "
          f"+ ({beta[2]:.2f}+/-{se[2]:.2f})*(-gamma) + ({beta[3]:+.2f}+/-{se[3]:.2f})*log(M_BH/1e6)")
    print(f"  R^2 = {r2:.3f}, RMS = {rms_raw:.3f} -> {rms_res:.3f} dex")
    print(f"Hannah 2025 Non-BW pure power-law subset (N={len(yn)}, mean p={pn.mean():.2f}, range [{pn.min():.2f}, {pn.max():.2f}]):")
    print(f"  logNdot = ({bn[0]:.2f}+/-{sen[0]:.2f}) + ({bn[1]:.2f}+/-{sen[1]:.2f})*log(rho_5pc) "
          f"+ ({bn[2]:.2f}+/-{sen[2]:.2f})*(-gamma) + ({bn[3]:+.2f}+/-{sen[3]:.2f})*log(M_BH/1e6)")
    print(f"  R^2 = {r2_nobw:.3f}, RMS = {rms_nobw:.3f} dex")

    # 1.1b Correct two-variable critical-radius scaling & Pfister+20 full Table 1 audit (Reviewer Request 2)
    print("\nTwo-Variable Critical-Radius Loss-Cone Scaling & Pfister (2020) Audit:")
    # Verify algebraic mismatch of naive 1-var substitution into Gamma ~ rho_inf^0.65:
    for p_chk in [1.5, 2.0]:
        pf_r5 = 0.65 * 3.0 / (3.0 - p_chk)
        pf_m = -0.65 * p_chk / (3.0 - p_chk)
        an_ri = 7.0 * (3.0 - p_chk) / (6.0 * (4.0 - p_chk))
        an_mi = (9.0 - 4.0 * p_chk) / (2.0 * (4.0 - p_chk))
        an_r5 = 7.0 / (2.0 * (4.0 - p_chk))
        an_m5 = (27.0 - 19.0 * p_chk) / (6.0 * (4.0 - p_chk))
        assert abs(an_r5 - an_ri * 3.0 / (3.0 - p_chk)) < 1e-12
        assert abs(an_m5 - (an_mi - an_ri * p_chk / (3.0 - p_chk))) < 1e-12
        print(f"  p={p_chk:.2f}: Naive Pfister 1-var -> rho5^{pf_r5:+.2f} M^{pf_m:+.2f} | "
              f"Analytic 2-var r_crit -> rho_inf^{an_ri:+.2f} M^{an_mi:+.2f} <=> rho5^{an_r5:+.2f} M^{an_m5:+.2f}")
    p_bw_chk = 1.75
    an_r5_bw = 7.0 / (2.0 * (4.0 - p_bw_chk))
    an_m5_bw = (27.0 - 19.0 * p_bw_chk) / (6.0 * (4.0 - p_bw_chk))
    p_nb_mean = float(pn.mean())
    an_ri_nb = 7.0 * (3.0 - p_nb_mean) / (6.0 * (4.0 - p_nb_mean))
    an_mi_nb = (9.0 - 4.0 * p_nb_mean) / (2.0 * (4.0 - p_nb_mean))
    an_r5_nb = 7.0 / (2.0 * (4.0 - p_nb_mean))
    an_m5_nb = (27.0 - 19.0 * p_nb_mean) / (6.0 * (4.0 - p_nb_mean))
    print(f"  p=1.75 (BW cusp): Analytic 2-var -> rho5^{an_r5_bw:+.2f} M^{an_m5_bw:+.2f}")
    print(f"  p={p_nb_mean:.2f} (Non-BW mean): Analytic 2-var -> rho_inf^{an_ri_nb:+.2f} M^{an_mi_nb:+.2f} <=> rho5^{an_r5_nb:+.2f} M^{an_m5_nb:+.2f}")

    # Direct exact power-law rho_inf evaluation on Hannah+25 Non-BW (N=8)
    lrho_inf_nb = []
    for g in h_nobw:
        p_i = -g[4]
        rho5 = 10.0**g[5]
        mbh = 10.0**g[6]
        r_inf = ((3.0 - p_i) * mbh / (4.0 * math.pi * rho5 * (5.0**p_i)))**(1.0 / (3.0 - p_i))
        lrho_inf_nb.append(math.log10(rho5 * (r_inf / 5.0)**(-p_i)))
    lrho_inf_nb = np.array(lrho_inf_nb)
    Xnb2 = np.column_stack([np.ones(len(yn)), lrho_inf_nb, mb6n])
    bnb2, _, _, _ = np.linalg.lstsq(Xnb2, yn, rcond=None)
    rnb2 = yn - Xnb2 @ bnb2
    senb2 = np.sqrt(np.diag((np.sum(rnb2**2) / (len(yn) - 3)) * np.linalg.inv(Xnb2.T @ Xnb2)))
    rms_nb2 = float(np.sqrt(np.mean(rnb2**2)))
    print(f"  Hannah Non-BW (N=8) direct (rho_inf, M_BH) OLS: int={bnb2[0]:+.2f}+/-{senb2[0]:.2f}, "
          f"b_rhoinf={bnb2[1]:+.2f}+/-{senb2[1]:.2f}, b_M6={bnb2[2]:+.2f}+/-{senb2[2]:.2f}, RMS={rms_nb2:.3f} dex")

    # Pfister+20 FULL Table 1 (N=44 components): 1-var vs 2-var OLS
    lri_p = np.array([r[3] for r in PFISTER_2020_TABLE1])
    lmb_p = np.array([r[2] - 6.0 for r in PFISTER_2020_TABLE1])
    lg_p = np.array([r[4] for r in PFISTER_2020_TABLE1])
    rp1 = stats.linregress(lri_p, lg_p)
    rms_p1 = float(np.sqrt(np.mean((lg_p - (rp1.intercept + rp1.slope * lri_p))**2)))
    Xp2 = np.column_stack([np.ones(len(lg_p)), lri_p, lmb_p])
    bp2, _, _, _ = np.linalg.lstsq(Xp2, lg_p, rcond=None)
    rp2 = lg_p - Xp2 @ bp2
    sep2 = np.sqrt(np.diag((np.sum(rp2**2) / (len(lg_p) - 3)) * np.linalg.inv(Xp2.T @ Xp2)))
    r2_p2 = 1.0 - np.sum(rp2**2) / np.sum((lg_p - lg_p.mean())**2)
    rms_p2 = float(np.sqrt(np.mean(rp2**2)))
    print(f"  Pfister 2020 Table 1 (N={len(lg_p)}) 1-var OLS: ({rp1.intercept:+.2f}+/-{rp1.intercept_stderr:.2f}) + "
          f"({rp1.slope:.2f}+/-{rp1.stderr:.2f})*log(rho_inf), RMS={rms_p1:.3f} dex")
    print(f"  Pfister 2020 Table 1 (N={len(lg_p)}) 2-var OLS: ({bp2[0]:+.2f}+/-{sep2[0]:.2f}) + "
          f"({bp2[1]:.2f}+/-{sep2[1]:.2f})*log(rho_inf) + ({bp2[2]:+.2f}+/-{sep2[2]:.2f})*log(M6), "
          f"R^2={r2_p2:.3f}, RMS={rms_p2:.3f} dex ({rms_p1/rms_p2:.2f}x RMS drop)")

    # 6 resolved NSC/bulge pairs from Pfister+20 Table 1 (summing double NSCs in NGC 5102 & NGC 5206)
    pair_names = ['Milky Way', 'Circinus', 'M32', 'NGC 205', 'NGC 5102', 'NGC 5206']
    boosts = []
    for nm in pair_names:
        g_bul = sum(10.0**r[4] for r in PFISTER_2020_TABLE1 if r[0] == nm and r[1] == 'bulge')
        g_nsc = sum(10.0**r[4] for r in PFISTER_2020_TABLE1 if r[0] == nm and r[1] == 'NSC')
        boosts.append(g_nsc / g_bul)
    print(f"Pfister 2020 resolved NSC/bulge boost (N=6): min={min(boosts):.1f}x (Circinus), max={max(boosts):.0f}x (NGC 205), median={np.median(boosts):.0f}x")

    dwarfs = [g for g in HANNAH_2025 if g[2] < 9.5 and g[8] is not None]
    n_nuc = sum(1 for g in dwarfs if g[3] is True)
    n_extrap = sum(1 for g in dwarfs if g[7] == 5)
    r_dw_mg = stats.linregress([g[2] for g in dwarfs], [g[8] for g in dwarfs])
    print(f"\nHannah 2025 dwarfs (logM_gal<9.5, N={len(dwarfs)}): {n_nuc}/{len(dwarfs)} ({100*n_nuc/len(dwarfs):.0f}%) nucleated, "
          f"{n_extrap}/{len(dwarfs)} ({100*n_extrap/len(dwarfs):.0f}%) extrapolated M_BH; Ndot ~ M_gal^({r_dw_mg.slope:+.2f}+/-{r_dw_mg.stderr:.2f})")

    b56 = [g for g in HANNAH_2025 if g[8] is not None and 5.0 <= g[6] < 6.0]
    b67 = [g for g in HANNAH_2025 if g[8] is not None and 6.0 <= g[6] < 7.0]
    y56 = np.array([g[8] for g in b56])
    y67 = np.array([g[8] for g in b67])
    am56 = math.log10(np.mean(10.0**y56))
    gm56 = float(np.mean(y56))
    med56 = float(np.median(y56))
    am67 = math.log10(np.mean(10.0**y67))
    am_gm_ratio = 10.0**(am56 - gm56)
    b56_no2 = [g for g in b56 if g[0] not in ("NGC 4592", "NGC 4605")]
    am56_no2 = math.log10(np.mean(10.0**np.array([g[8] for g in b56_no2])))
    drop_2out = 10.0**(am56 - am56_no2)

    b_low_iv = [g for g in HANNAH_2025 if g[8] is not None and g[9] is not None and 4.5 <= g[6] < 6.9]
    yv = np.array([g[8] for g in b_low_iv])
    ev = np.array([g[9] for g in b_low_iv])
    r_rate_err = stats.pearsonr(yv, ev).statistic
    iv_mean = np.sum(yv / ev**2) / np.sum(1.0 / ev**2)
    am_low = math.log10(np.mean(10.0**yv))
    iv_bias = iv_mean - am_low
    print(f"Hannah 2025 [5,6) (N={len(b56)}): std={np.std(y56):.2f} dex, med={med56:.2f}, GM={gm56:.2f}, "
          f"log(AM)={am56:.2f} (AM/GM={am_gm_ratio:.1f}x; [6,7) log(AM)={am67:.2f})")
    print(f"  Drop NGC 4592 & NGC 4605: [5,6) log(AM) {am56:.2f} -> {am56_no2:.2f} ({drop_2out:.1f}x drop)")
    print(f"  Rate-error correlation [4.5,6.9) (N={len(b_low_iv)}): Pearson r={r_rate_err:+.2f}; IV-weighted mean={iv_mean:.2f} vs log(AM)={am_low:.2f} (bias {iv_bias:+.2f} dex)")

    lmb_chk = np.array([7.0, 7.2, 7.4, 7.6, 7.8, 8.0])
    g4 = kroupa_hills_suppression(lmb_chk, r_cap_rg=4.0)
    g2 = kroupa_hills_suppression(lmb_chk, r_cap_rg=2.0)
    h_ehs = [(g[6], 10.0**(g[8] - g[10])) for g in HANNAH_2025 if g[8] is not None and g[10] is not None and g[6] > 7.2]
    hm_arr = np.array([x[0] for x in h_ehs])
    hr_arr = np.array([x[1] for x in h_ehs])
    rms_2rg = float(np.sqrt(np.mean((hr_arr - kroupa_hills_suppression(hm_arr, 2.0))**2)))
    rms_4rg = float(np.sqrt(np.mean((hr_arr - kroupa_hills_suppression(hm_arr, 4.0))**2)))
    print(f"Hills capture g_EH(M_BH) [Hannah N={len(h_ehs)} galaxies >7.2: RMS vs 2rg={rms_2rg:.3f} vs 4rg={rms_4rg:.3f}]:")
    for lm, v4, v2 in zip(lmb_chk, g4, g2):
        print(f"  logM_BH={lm:.1f}: g_EH(4rg)={v4:.4f} | g_EH(2rg)={v2:.4f}")

    rho_14li_30pc = 5900.0
    rho_h24_quiesc_5pc = 10.0**(2.86 + 0.96 * (9.20 - 9.0))
    rate_boost_14li = (rho_14li_30pc / rho_h24_quiesc_5pc)**beta[1]
    rho_h24_early_97 = 10.0**(2.86 + 0.96 * (9.70 - 9.0))
    rho_h24_late_97 = 10.0**(2.21 + 0.86 * (9.70 - 9.0))
    rate_boost_14li_e97 = (rho_14li_30pc / rho_h24_early_97)**beta[1]
    rate_boost_14li_l97 = (rho_14li_30pc / rho_h24_late_97)**beta[1]
    print(f"Newsome 2025 HST/STIS ASASSN-14li (<30pc rho={rho_14li_30pc:.0f} Msun/pc^3):")
    print(f"  vs Hannah24 5pc at logM*=9.20 (Desai26 Bagpipes): Early={rho_h24_quiesc_5pc:.0f} => >={rho_14li_30pc/rho_h24_quiesc_5pc:.1f}x density, >={rate_boost_14li:.1f}x rate via rho^1.30")
    print(f"  vs Hannah24 5pc at logM*=9.70 (French16/Newsome25): Early={rho_h24_early_97:.0f} (>={rho_14li_30pc/rho_h24_early_97:.2f}x dens, >={rate_boost_14li_e97:.2f}x rate) | Late={rho_h24_late_97:.0f} (>={rho_14li_30pc/rho_h24_late_97:.1f}x dens, >={rate_boost_14li_l97:.1f}x rate)")

    d_low = [d for d in DESAI_2026 if d[5] < 6.0 and d[9] is not None]
    d_hi = [d for d in DESAI_2026 if d[5] >= 6.0 and d[9] is not None]
    f_lt1_lo = np.mean([d[9] < 1.0 for d in d_low])
    med_tb_lo = np.median([d[9] for d in d_low])
    med_tb_hi = np.median([d[9] for d in d_hi])
    print(f"Desai 2026 ASAS-SN burst age: logM_BH<6 (N={len(d_low)}): {100*f_lt1_lo:.0f}% < 1 Gyr, med t_burst={med_tb_lo*1e3:.0f} Myr "
          f"| logM_BH>=6 (N={len(d_hi)}): {100*np.mean([d[9]<1.0 for d in d_hi]):.0f}% < 1 Gyr, med={med_tb_hi*1e3:.0f} Myr")

    assert abs(r2 - 0.853) < 0.005
    assert abs(r2_nobw - 0.995) < 0.005
    assert abs(beta[1] - 1.30) < 0.02 and abs(beta[2] - 0.95) < 0.02 and abs(beta[3] + 0.29) < 0.02
    assert abs(bn[1] - 1.30) < 0.02 and abs(bn[3] + 0.13) < 0.02
    assert abs(bp2[1] - 0.67) < 0.02 and abs(bp2[2] - 0.63) < 0.02 and rms_p2 < 0.22 and rms_p1 > 0.48
    assert abs(bnb2[1] - 0.78) < 0.02 and abs(bnb2[2] - 0.46) < 0.02 and rms_nb2 < 0.10
    assert abs(min(boosts) - 5.8) < 0.2 and abs(max(boosts) - 4677) < 20
    assert n_nuc == 26 and len(dwarfs) == 26 and n_extrap == 22
    assert abs(am_gm_ratio - 23.7) < 0.5 and abs(drop_2out - 37.4) < 1.0
    assert r_rate_err > 0.30 and iv_bias < -1.1
    assert rms_2rg < 0.04 and rms_4rg > 0.35
    assert abs(g4[1] - 0.436) < 0.01 and abs(g2[3] - 0.510) < 0.01
    assert f_lt1_lo == 1.0 and abs(med_tb_lo - 0.12) < 0.02
    return beta

# =============================================================================
# SECTION 2: PILLAR 2 — DEDUPLICATED MALMQUIST OPTICAL L_g & X-RAY HARDENING
# =============================================================================
def optical_veff_Lg(lg_grid, m_lim, z_cap=1.5, T_bb=2.0e4):
    flim = NU_G * 10.0**(-0.4 * (m_lim + 48.60))
    dl0 = np.sqrt((10.0**lg_grid) / (4.0 * math.pi * flim)) / MPC_CM
    ze = np.interp(dl0, D_L_GRID, Z_GRID)
    x0 = H_P * NU_G / (K_B * T_bb)
    xz = x0 * (1.0 + ze)
    kf = (1.0 + ze) * ((1.0 + ze)**3 * np.expm1(x0) / np.expm1(xz))
    zt = np.minimum(np.interp(dl0 * np.sqrt(kf), D_L_GRID, Z_GRID), z_cap)
    return np.interp(zt, Z_GRID, V_C_GRID) / (1.0 + zt)

def fit_cond_malmquist_mle_multi(dataset_list, lg_grid):
    """Prior-free conditional Malmquist-debiased MLE across one or more independent catalogs."""
    nodes, weights = np.polynomial.hermite.hermgauss(7)
    weights = weights / math.sqrt(math.pi)
    def nll(th):
        L0, aL, lsig = th
        sig = math.exp(lsig)
        if sig < 0.08 or sig > 1.5:
            return 1e12
        ll = 0.0
        for m_arr, e_arr, l_arr, V_arr in dataset_list:
            for i in range(len(m_arr)):
                m_tr = m_arr[i] + math.sqrt(2.0) * e_arr[i] * nodes
                mu = L0 + aL * (m_tr - 6.0)
                Z = np.trapezoid(stats.norm.pdf(lg_grid[None, :], mu[:, None], sig) * V_arr[None, :], lg_grid, axis=1)
                vi = np.interp(l_arr[i], lg_grid, V_arr)
                pi = stats.norm.pdf(l_arr[i], mu, sig) * vi / np.maximum(Z, 1e-30)
                ll += math.log(max(np.dot(weights, pi), 1e-30))
        return -ll
    res = optimize.minimize(nll, [42.6, 0.4, math.log(0.4)], method="Nelder-Mead")
    L0, aL, lsig = res.x
    sig = math.exp(lsig)
    h = np.array([0.02, 0.02, 0.02])
    H = np.zeros((3, 3))
    for i in range(3):
        for j in range(3):
            ei = np.zeros(3); ei[i] = h[i]
            ej = np.zeros(3); ej[j] = h[j]
            H[i, j] = (nll(res.x + ei + ej) - nll(res.x + ei - ej) - nll(res.x - ei + ej) + nll(res.x - ei - ej)) / (4.0 * h[i] * h[j])
    se = np.sqrt(np.diag(np.linalg.inv(H)))
    return L0, se[0], aL, se[1], sig, sig * se[2]

def run_pillar2():
    print("\n" + "=" * 80)
    print("SECTION 2: PILLAR 2 — DEDUPLICATED OPTICAL L_g(M_BH) MLE & X-RAY HARDENING")
    print("=" * 80)
    yao_names = {t[0].replace("AT", "") for t in YAO_2023}
    des_names = {d[0] for d in DESAI_2026 if d[0] != "\\nodata"}

    mb_y = np.array([t[14] for t in YAO_2023])
    em_y = np.array([t[15] for t in YAO_2023])
    lg_y = np.array([t[4] for t in YAO_2023])
    mb_d = np.array([d[5] for d in DESAI_2026])
    em_d = np.full(len(mb_d), 0.40)
    lg_d = np.array([-0.4 * d[3] + LOG_LG_ZP for d in DESAI_2026])

    des_16 = [d for d in DESAI_2026 if d[0] not in yao_names]
    mb_d16 = np.array([d[5] for d in des_16])
    em_d16 = np.full(len(mb_d16), 0.40)
    lg_d16 = np.array([-0.4 * d[3] + LOG_LG_ZP for d in des_16])

    yao_28 = [t for t in YAO_2023 if t[0].replace("AT", "") not in des_names]
    mb_y28_no = np.array([t[14] for t in yao_28])
    em_y28_no = np.array([t[15] for t in yao_28])
    lg_y28_no = np.array([t[4] for t in yao_28])

    rf_y = stats.linregress(mb_y, lg_y)
    ri_y = stats.linregress(lg_y, mb_y)
    rf_d = stats.linregress(mb_d, lg_d)
    ri_d = stats.linregress(lg_d, mb_d)
    m28 = mb_y < 7.5
    rf_y28 = stats.linregress(mb_y[m28], lg_y[m28])
    print("OLS-Inversion Trap Check:")
    print(f"  ZTF (N=33):     forward OLS(Lg|M)={rf_y.slope:+.3f}+/-{rf_y.stderr:.3f} (logM<7.5: {rf_y28.slope:+.3f}+/-{rf_y28.stderr:.3f}) | "
          f"inverse OLS(M|Lg)={ri_y.slope:+.3f} -> naive 1/beta_inv = {1.0/ri_y.slope:.3f}")
    print(f"  ASAS-SN (N=21): forward OLS(Lg|M)={rf_d.slope:+.3f}+/-{rf_d.stderr:.3f} | "
          f"inverse OLS(M|Lg)={ri_d.slope:+.3f} -> naive 1/beta_inv = {1.0/ri_d.slope:.3f}")

    lg_grid = np.linspace(40.5, 45.2, 120)
    Vz_lg = (2.0 * optical_veff_Lg(lg_grid, 18.75) + 1.0 * optical_veff_Lg(lg_grid, 19.10)) / 3.0
    Va_lg = optical_veff_Lg(lg_grid, 18.0, z_cap=0.12)

    z_all = fit_cond_malmquist_mle_multi([(mb_y, em_y, lg_y, Vz_lg)], lg_grid)
    z_28 = fit_cond_malmquist_mle_multi([(mb_y[m28], em_y[m28], lg_y[m28], Vz_lg)], lg_grid)
    a_all = fit_cond_malmquist_mle_multi([(mb_d, em_d, lg_d, Va_lg)], lg_grid)
    m19 = mb_d < 7.5
    a_19 = fit_cond_malmquist_mle_multi([(mb_d[m19], em_d[m19], lg_d[m19], Va_lg)], lg_grid)
    j49_ztf = fit_cond_malmquist_mle_multi([(mb_y, em_y, lg_y, Vz_lg), (mb_d16, em_d16, lg_d16, Va_lg)], lg_grid)
    j49_asa = fit_cond_malmquist_mle_multi([(mb_y28_no, em_y28_no, lg_y28_no, Vz_lg), (mb_d, em_d, lg_d, Va_lg)], lg_grid)

    print("Malmquist-Debiased Optical L_g(M_BH) MLE Results (5 overlapping events deduplicated):")
    print(f"  ZTF Cond MLE (N=33):                   L0={z_all[0]:.2f}+/-{z_all[1]:.2f}, alpha_L={z_all[2]:+.3f}+/-{z_all[3]:.3f}, sig_L={z_all[4]:.3f}+/-{z_all[5]:.3f} (Malmquist +{3.454*z_all[4]**2:.2f} dex)")
    print(f"  ZTF Cond MLE (<7.5, N=28):             L0={z_28[0]:.2f}+/-{z_28[1]:.2f}, alpha_L={z_28[2]:+.3f}+/-{z_28[3]:.3f}, sig_L={z_28[4]:.3f}+/-{z_28[5]:.3f}")
    print(f"  ASAS-SN Cond MLE (N=21):               L0={a_all[0]:.2f}+/-{a_all[1]:.2f}, alpha_L={a_all[2]:+.3f}+/-{a_all[3]:.3f}, sig_L={a_all[4]:.3f}+/-{a_all[5]:.3f} (Malmquist +{3.454*a_all[4]**2:.2f} dex)")
    print(f"  ASAS-SN Cond (<7.5, N=19):             L0={a_19[0]:.2f}+/-{a_19[1]:.2f}, alpha_L={a_19[2]:+.3f}+/-{a_19[3]:.3f}, sig_L={a_19[4]:.3f}+/-{a_19[5]:.3f}")
    print(f"  Joint Deduplicated (33 ZTF+16 ASA=49): L0={j49_ztf[0]:.2f}+/-{j49_ztf[1]:.2f}, alpha_L={j49_ztf[2]:+.3f}+/-{j49_ztf[3]:.3f}, sig_L={j49_ztf[4]:.3f}+/-{j49_ztf[5]:.3f} (Malmquist +{3.454*j49_ztf[4]**2:.2f} dex)")
    print(f"  Joint Deduplicated (28 ZTF+21 ASA=49): L0={j49_asa[0]:.2f}+/-{j49_asa[1]:.2f}, alpha_L={j49_asa[2]:+.3f}+/-{j49_asa[3]:.3f}, sig_L={j49_asa[4]:.3f}+/-{j49_asa[5]:.3f} (Malmquist +{3.454*j49_asa[4]**2:.2f} dex)")

    k_g = calzetti_k(0.477)
    k_r = calzetti_k(0.6231)
    T_med = 10.0**np.median([t[3] for t in YAO_2023])
    b_g = (2.0 * H_P * NU_G**3 / C_L**2) / math.expm1(H_P * NU_G / (K_B * T_med))
    b_r = (2.0 * H_P * NU_R**3 / C_L**2) / math.expm1(H_P * NU_R / (K_B * T_med))
    gr0 = -2.5 * math.log10(b_g / b_r)
    ebv_cut = -gr0 / (k_g - k_r)
    ag_cut = k_g * ebv_cut
    nh_cut = 5.5e21 * ebv_cut
    ebv_p90 = np.percentile([t[13] for t in YAO_2023], 90)
    print(f"ZTF Blue-Color Cut (g-r<0) at med T_bb={T_med:.0f} K: (g-r)_0={gr0:.3f} mag => "
          f"rejects E(B-V)>{ebv_cut:.2f} (A_V>{4.05*ebv_cut:.2f}, A_g>{ag_cut:.2f}, N_H>{nh_cut:.2e} cm^-2; Yao 90th pct={ebv_p90:.2f})")

    print("\nSoft X-Ray MCD Disk (R_out/R_in=100, f_col=2.0, edd=0.5) 0.2-2.3 keV Band Fractions & Gamma_eff (0.3-2.0 keV):")
    print(f"  {'logM_BH':>7} {'kT_in(eV)':>10} {'fX_unabs':>9} {'Tr(1e21)':>9} {'Tr(1e22)':>9} {'Gam(3e20)':>10} {'Gam(1e21)':>10}")
    gams_3e20, gams_1e21 = {}, {}
    for lm in [7.0, 6.5, 6.0, 5.5, 5.0, 4.5, 4.0]:
        kT, fxu, _, g3 = xray_disk_props(lm, 3e20, f_col=2.0, edd_frac=0.5)
        _, _, fxa1, g1 = xray_disk_props(lm, 1e21, f_col=2.0, edd_frac=0.5)
        _, _, fxa2, _ = xray_disk_props(lm, 1e22, f_col=2.0, edd_frac=0.5)
        gams_3e20[lm] = g3
        gams_1e21[lm] = g1
        print(f"  {lm:7.1f} {kT*1e3:10.1f} {fxu:9.3f} {100*fxa1/fxu:8.1f}% {100*fxa2/fxu:8.2f}% {g3:10.2f} {g1:10.2f}")

    assert abs(rf_y.slope - 0.392) < 0.01 and abs(1.0 / ri_y.slope - 1.055) < 0.02
    assert abs(z_all[2] - 0.415) < 0.02 and abs(a_all[2] - 0.351) < 0.02
    assert 0.38 <= j49_ztf[2] <= 0.46 and abs(j49_ztf[2] - j49_asa[2]) < 0.02
    assert abs(ebv_cut - 0.30) < 0.02
    assert gams_3e20[6.0] > 3.5 and gams_3e20[5.0] < 2.7 and gams_1e21[6.0] < 3.0
    return j49_ztf

# =============================================================================
# SECTION 3: PILLAR 3A — ISOLATED BIAS B_s(M_BH) + EXPLICIT CADENCE/OBSCURATION MATRIX
# =============================================================================
def run_pillar3_bias_and_sensitivity(mle_49):
    print("\n" + "=" * 80)
    print("SECTION 3A: ISOLATED MULTI-BAND SELECTION BIAS B_s(M_BH) [WITH X-RAY K-CORRECTION]")
    print("=" * 80)
    masses = [4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5]
    L0_fit, _, aL_fit, _, sigL_fit, _ = mle_49

    def k_bol_g(T):
        x = H_P * NU_G / (K_B * T)
        bnu = (2.0 * H_P * NU_G**3 / C_L**2) / math.expm1(x)
        return (math.pi * NU_G * bnu) / (SIG_SB * T**4)
    k0 = k_bol_g(2.0e4)

    def opt_B(m_lim, aL, sigL, alpha_t, T_slope=0.0, use_h23=True, z_cap=2.0, L0=L0_fit):
        flim = NU_G * 10.0**(-0.4 * (m_lim + 48.60))
        V = []
        for lm in masses:
            Tm = 2.0e4 * (10.0**(T_slope * (lm - 6.0)))
            dbc = math.log10(k_bol_g(Tm) / k0) if T_slope != 0.0 else 0.0
            mu = L0 + aL * (lm - 6.0) + dbc
            ln = np.linspace(mu - 3.0 * sigL, mu + 3.0 * sigL, 41)
            wl = stats.norm.pdf(ln, mu, sigL); wl /= wl.sum()
            dl0 = np.sqrt((10.0**ln) / (4.0 * math.pi * flim)) / MPC_CM
            ze = np.interp(dl0, D_L_GRID, Z_GRID)
            x0 = H_P * NU_G / (K_B * Tm); xz = x0 * (1.0 + ze)
            kf = (1.0 + ze) * ((1.0 + ze)**3 * np.expm1(x0) / np.expm1(xz))
            zt = np.minimum(np.interp(dl0 * np.sqrt(kf), D_L_GRID, Z_GRID), z_cap)
            if use_h23:
                lmg_m = np.clip(9.6 + 0.50 * (lm - 6.0), 7.8, 11.2)
                zh = np.interp(10.0**(3.335 + 0.227 * (lmg_m - 10.0)), D_L_GRID, Z_GRID)
                zt = np.minimum(zt, zh)
            Vc = np.interp(zt, Z_GRID, V_C_GRID) / (1.0 + zt)
            fc = min(0.68, 10.0**(-0.468 + 0.411 * alpha_t * (lm - 6.0)))
            V.append(np.dot(wl, Vc) * fc)
        V = np.array(V)
        return V / V[masses.index(6.5)]

    def xray_B_kcorr(NH_gal, NH_host, gamma_cut=None, f_col=2.0, alpha_t=0.50, single_bb=False):
        V = []
        for lm in masses:
            pcad = min(1.0, (60.0 * (10.0**(alpha_t * (lm - 6.0)))) / 182.5)
            _, ve, gam = xray_kcorr_veff_single(lm, NH_gal, NH_host, F_lim=2e-13, f_col=f_col, edd_frac=0.5, single_bb=single_bb)
            if gamma_cut is not None and gam < gamma_cut:
                V.append(0.0); continue
            V.append(ve * pcad)
        V = np.array(V)
        return (V / V[masses.index(6.5)] if V[masses.index(6.5)] > 0 else V), V[masses.index(6.5)]

    rows = [
        ("ZTF baseline (aL=0.42 MLE, T=const, at=0.16)",     opt_B(18.85, aL_fit, sigL_fit, 0.16,  0.00, True), None),
        ("ZTF flux-only (aL=0.42, at=0, no h23)",            opt_B(18.85, aL_fit, sigL_fit, 0.00,  0.00, False), None),
        ("ZTF + fallback cadence (aL=0.42, at=0.50)",        opt_B(18.85, aL_fit, sigL_fit, 0.50,  0.00, True), None),
        ("ZTF + disk Wien shift (aL=0.60, T~M^-0.25)",       opt_B(18.85, 0.60,   0.40,     0.16, -0.25, True), None),
        ("ZTF Eddington L_g~M^0.98 (upper bound)",           opt_B(18.85, 0.98,   0.40,     0.16,  0.00, True), None),
        ("Rubin/LSST (m<24.0, aL=0.42, at=0.16)",            opt_B(24.00, aL_fit, sigL_fit, 0.16,  0.00, False, z_cap=1.2), None),
    ]
    for nm, args in [
        ("eROSITA-RU K-corr (NH=1e20 tot, fc=2, at=0.16)",   (1e20, 0.0,  None, 2.0, 0.16, False)),
        ("eROSITA-RU K-corr (NH=3e20 Gal, fc=2, at=0.16)",   (3e20, 0.0,  None, 2.0, 0.16, False)),
        ("eROSITA-RU K-corr (NH=3e20 Gal, fc=2, at=0.50)",   (3e20, 0.0,  None, 2.0, 0.50, False)),
        ("eROSITA-RU K-corr (NH=3e20, fc=1.5, at=0.50)",     (3e20, 0.0,  None, 1.5, 0.50, False)),
        ("eROSITA-RU K-corr (NHh=1e21, fc=2, at=0.50)",      (3e20, 1e21, None, 2.0, 0.50, False)),
        ("eROSITA-RU K-corr (NHh=3e21, fc=2, at=0.50)",      (3e20, 3e21, None, 2.0, 0.50, False)),
        ("eROSITA-RU K-corr (NHh=1e22, fc=2, at=0.50)",      (3e20, 1e22, None, 2.0, 0.50, False)),
        ("eROSITA-RU K-corr (single BB, NH=3e20, at=0.50)",  (3e20, 0.0,  None, 2.0, 0.50, True)),
        ("eROSITA-DE K-corr (Gam>3, NH=3e20, at=0.50)",      (3e20, 0.0,  3.0,  2.0, 0.50, False)),
        ("eROSITA-DE K-corr (Gam>3, NHh=1e21, at=0.50)",     (3e20, 1e21, 3.0,  2.0, 0.50, False)),
    ]:
        b_arr, v65 = xray_B_kcorr(*args)
        rows.append((nm, b_arr, v65))

    print(f"  {'Survey / Physical Variant':50s} " + " ".join(f"{m:7.1f}" for m in masses))
    res = {}
    for nm, arr, v65 in rows:
        res[nm] = arr
        vstr = f"  [V6.5={v65:.2e}]" if v65 is not None else ""
        print(f"  {nm:50s} " + " ".join(f"{v:7.4f}" if v < 10 else f"{v:7.2f}" for v in arr) + vstr)

    _, _, fxa_5, _ = xray_disk_props(5.0, 3e20)
    _, _, fxa_65, _ = xray_disk_props(6.5, 3e20)
    z0_5 = float(np.interp(math.sqrt(0.5*1.26e38*1e5*fxa_5/(4*math.pi*2e-13))/MPC_CM, D_L_GRID, Z_GRID))
    z0_65 = float(np.interp(math.sqrt(0.5*1.26e38*10**6.5*fxa_65/(4*math.pi*2e-13))/MPC_CM, D_L_GRID, Z_GRID))
    v0_5 = float(np.interp(z0_5, Z_GRID, V_C_GRID)) / (1.0 + z0_5)
    v0_65 = float(np.interp(z0_65, Z_GRID, V_C_GRID)) / (1.0 + z0_65)
    _, vk_5, _ = xray_kcorr_veff_single(5.0, 3e20, 0.0)
    _, vk_65, _ = xray_kcorr_veff_single(6.5, 3e20, 0.0)
    kcorr_boost_1e5 = (vk_5 / vk_65) / (v0_5 / v0_65)
    print(f"X-ray K-correction impact: V_k/V_0 = {vk_5/v0_5:.3f} at 10^5 vs {vk_65/v0_65:.3f} at 10^6.5 => raises B_RU(10^5) by {kcorr_boost_1e5:.2f}x")

    print("\n" + "=" * 80)
    print("SECTION 3B: EXPLICIT FINITE-CADENCE & DUST/PHOTOELECTRIC OBSCURATION SENSITIVITY")
    print("=" * 80)

    def optical_cadence_eff(lmb, dt_cad, N_req=3, alpha_t=0.50, p_weather=0.75, f_sky=0.65):
        t_half = 42.0 * (10.0**(alpha_t * (lmb - 6.0)))
        t_rise = 0.30 * t_half
        t_d = 0.70 * t_half / (2.0**0.6 - 1.0)
        dm = np.linspace(0.02, 5.0, 200)
        w_dm = 0.6 * math.log(10.0) * (10.0**(-0.6 * dm))
        w_dm /= np.trapezoid(w_dm, dm)
        t_vis = t_rise * np.sqrt(dm / (2.5 * math.log10(2.0))) + t_d * (10.0**(0.24 * dm) - 1.0)
        n_lo = np.floor(t_vis / dt_cad).astype(int)
        frac = (t_vis / dt_cad) - n_lo
        p_lo = 1.0 - stats.binom.cdf(N_req - 1, n_lo, p_weather)
        p_hi = 1.0 - stats.binom.cdf(N_req - 1, n_lo + 1, p_weather)
        return f_sky * float(np.trapezoid(w_dm * ((1.0 - frac) * p_lo + frac * p_hi), dm))

    def erosita_4scan_eff(lmb, alpha_t=0.50, R_min=4.0, dt_scan=182.5, eroday_span=1.0):
        t_half = 42.0 * (10.0**(alpha_t * (lmb - 6.0)))
        t_rise = 0.30 * t_half
        t_d = 0.70 * t_half / (2.0**0.6 - 1.0)
        sig_r = t_rise / math.sqrt(2.0 * math.log(2.0))
        dts = np.linspace(-0.5 * eroday_span, 0.5 * eroday_span, 6)
        def lc(t):
            tt = t + dts
            vals = np.where(tt < 0.0, np.exp(-0.5 * (tt / sig_r)**2), np.maximum(1.0 + tt / t_d, 1e-6)**(-5.0 / 3.0))
            return float(np.mean(vals))
        t_scans = [0.0, dt_scan, 2.0 * dt_scan, 3.0 * dt_scan]
        t_peaks = np.linspace(-2.0 * dt_scan, 3.0 * dt_scan, 600, endpoint=False)
        dt_step = (5.0 * dt_scan) / len(t_peaks)
        p2_vol, p1_vol = 0.0, 0.0
        for tp in t_peaks:
            fs = [lc(ts - tp) for ts in t_scans]
            kmax = int(np.argmax(fs))
            fmax = fs[kmax]
            if fmax < 1e-6:
                continue
            if kmax >= 1 and fmax >= R_min * max(fs[kmax - 1], 1e-12):
                p2_vol += (fmax**1.5) * dt_step
            elif kmax == 0 and fmax >= R_min * max(fs[1], 1e-12):
                p1_vol += (fmax**1.5) * dt_step
        return (p2_vol + p1_vol) / (4.0 * dt_scan), p2_vol / max(p2_vol + p1_vol, 1e-12)

    print("1) Finite-Cadence Relative Survival P_cad(M_BH)/P_cad(10^6.5) [Fallback t_1/2 = 42 d * M_6^0.5]:")
    cad_res = {}
    for nm, dt, nreq in [
        ("ASAS-SN (dt=1.5d, N_det>=3)",       1.5, 3),
        ("ZTF     (dt=2.5d, N_det>=3)",       2.5, 3),
        ("ZTF     (dt=2.5d, N_det>=5)",       2.5, 5),
        ("Rubin WFD multi-band (3.5d, N>=3)", 3.5, 3),
        ("Rubin WFD 1-band g   (10d,  N>=3)",10.0, 3),
    ]:
        vals = np.array([optical_cadence_eff(m, dt, nreq, alpha_t=0.50) for m in masses])
        rel = vals / vals[masses.index(6.5)]
        cad_res[nm] = rel
        print(f"  {nm:36s}: " + " ".join(f"{x:6.3f}" for x in rel))

    e4_out = [erosita_4scan_eff(m, alpha_t=0.50, R_min=4.0) for m in masses]
    e10_out = [erosita_4scan_eff(m, alpha_t=0.50, R_min=10.0) for m in masses]
    e4_v = np.array([x[0] for x in e4_out]); e4_rel = e4_v / e4_v[masses.index(6.5)]; e4_p2 = [x[1] for x in e4_out]
    e10_v = np.array([x[0] for x in e10_out]); e10_rel = e10_v / e10_v[masses.index(6.5)]
    print(f"  {'eRASS1-4 (182.5d/4h eroday, R_X>4)':36s}: " + " ".join(f"{x:6.3f}" for x in e4_rel))
    print(f"  {'  -> predicted P2 (rising) fraction':36s}: " + " ".join(f"{100*x:5.1f}%" for x in e4_p2))
    print(f"  {'eRASS1-4 (182.5d/4h eroday, R_X>10)':36s}: " + " ".join(f"{x:6.3f}" for x in e10_rel))

    k_g = calzetti_k(0.477); k_r = calzetti_k(0.6231); R_V = 4.05
    T_med = 19953.0
    b_g = (2.0 * H_P * NU_G**3 / C_L**2) / math.expm1(H_P * NU_G / (K_B * T_med))
    b_r = (2.0 * H_P * NU_R**3 / C_L**2) / math.expm1(H_P * NU_R / (K_B * T_med))
    gr0 = -2.5 * math.log10(b_g / b_r)

    def dust_veff_factor(av_mean, av_sig, apply_gr=True):
        av = np.linspace(0.0, 4.5, 181)
        w = stats.norm.pdf(av, av_mean, av_sig); w /= np.trapezoid(w, av)
        ebv = av / R_V
        ag = k_g * ebv
        surv = ((gr0 + (k_g - k_r) * ebv) < 0.0).astype(float) if apply_gr else np.ones_like(av)
        return float(np.trapezoid(w * (10.0**(-0.6 * ag)) * surv, av)), 1.0 - float(np.trapezoid(w * surv, av))

    print("\n2) Optical Calzetti Dust Attenuation (Flux Dimming + ZTF g-r<0 vs Host Mass M_*):")
    for m_star in [8.0, 9.0, 9.5, 10.0, 10.5, 11.0]:
        avm = float(np.clip(0.15 + 0.42 * (m_star - 8.5), 0.15, 1.35))
        vf_gr, f_rej = dust_veff_factor(avm, 0.45, True)
        vf_dim, _ = dust_veff_factor(avm, 0.45, False)
        print(f"  Late SF host logM*={m_star:4.1f} (<A_V>={avm:.2f} mag): V_fac(dim)={vf_dim:.3f} | V_fac(dim+g-r<0)={vf_gr:.3f} | f_MIR_rej(g-r>0)={100*f_rej:4.1f}%")

    lmg_d = np.linspace(7.0, 11.8, 121); lmb_d = np.array(masses)
    _, phi_ed, phi_ld = gsmf_baldry2012(lmg_d)
    fo_d = f_occ_zou2025(lmg_d)
    mu_ed = 7.89 + 1.33 * (lmg_d - math.log10(3e10))
    mu_ld = 6.70 + 1.61 * (lmg_d - math.log10(3e10))
    dust_e_arr = np.full_like(lmg_d, dust_veff_factor(0.15, 0.15, True)[0])
    dust_l_arr = np.array([dust_veff_factor(float(np.clip(0.15 + 0.42 * (m - 8.5), 0.15, 1.35)), 0.45, True)[0] for m in lmg_d])
    lrho_e = np.minimum(0.96 * (lmg_d - 9.0) + 2.86, 3.85); ngam_e = np.maximum(1.94 - 0.03 * (lmg_d - 9.0), 1.0)
    lrho_l = np.minimum(0.86 * (lmg_d - 9.0) + 2.21, 3.70); ngam_l = np.clip(2.49 - 0.28 * (lmg_d - 9.0), 1.5, 3.0)
    bulge_r = np.where(lmg_d < 9.5, 1e-3, np.minimum(0.5, 10.0**(-3.0 + 2.5 * (lmg_d - 9.5))))
    Ge = (10.0**(-10.584 + 1.300*lrho_e + 0.948*ngam_e))[None, :] * (10.0**(-0.286*(lmb_d[:, None]-6.0))) * 10.0**(0.5*math.log(10)*0.65**2) * (f_nsc_early(lmg_d) + (1-f_nsc_early(lmg_d))*bulge_r)[None, :]
    Gl = (10.0**(-10.584 + 1.300*lrho_l + 0.948*ngam_l))[None, :] * (10.0**(-0.286*(lmb_d[:, None]-6.0))) * 10.0**(0.5*math.log(10)*0.85**2) * (f_nsc_late(lmg_d) + (1-f_nsc_late(lmg_d))*bulge_r)[None, :]
    Je_d = stats.norm.pdf(lmb_d[:, None] - mu_ed[None, :], 0.0, 0.65) * (phi_ed * fo_d)[None, :] * Ge
    Jl_d = stats.norm.pdf(lmb_d[:, None] - mu_ld[None, :], 0.0, 0.65) * (phi_ld * fo_d)[None, :] * Gl
    df_mb = np.trapezoid(Je_d * dust_e_arr[None, :] + Jl_d * dust_l_arr[None, :], lmg_d, axis=1) / np.trapezoid(Je_d + Jl_d, lmg_d, axis=1)
    df_mb_rel = df_mb / df_mb[masses.index(6.5)]
    print(f"  2-Pop morphology-coupled dust V_fac : " + " ".join(f"{x:6.3f}" for x in df_mb))
    print(f"  2-Pop dust relative bias (/10^6.5)  : " + " ".join(f"{x:6.3f}" for x in df_mb_rel))

    b_ztf = res["ZTF baseline (aL=0.42 MLE, T=const, at=0.16)"]
    b_wien = res["ZTF + disk Wien shift (aL=0.60, T~M^-0.25)"]
    b_rub = res["Rubin/LSST (m<24.0, aL=0.42, at=0.16)"]
    b_ru16 = res["eROSITA-RU K-corr (NH=3e20 Gal, fc=2, at=0.16)"]
    b_ru50 = res["eROSITA-RU K-corr (NH=3e20 Gal, fc=2, at=0.50)"]
    b_ru22 = res["eROSITA-RU K-corr (NHh=1e22, fc=2, at=0.50)"]
    b_de3 = res["eROSITA-DE K-corr (Gam>3, NH=3e20, at=0.50)"]
    b_de1 = res["eROSITA-DE K-corr (Gam>3, NHh=1e21, at=0.50)"]
    assert 0.090 < b_ztf[2] < 0.110 and 0.015 < b_ztf[0] < 0.025
    assert abs(b_wien[2] - 0.0029) < 0.0005
    assert b_rub[2] / b_ztf[2] > 2.2
    assert abs(kcorr_boost_1e5 - 1.48) < 0.05
    assert 0.050 < b_ru16[2] < 0.062 and 0.014 < b_ru50[2] < 0.020
    assert b_ru22[2] > 1.0 and b_ru22[7] < 0.05
    assert b_de3[2] == 0.0 and b_de1[4] == 0.0
    assert cad_res["Rubin WFD 1-band g   (10d,  N>=3)"][0] < 0.025
    assert 0.74 < e4_p2[4] < 0.85 and e4_p2[6] > 0.95
    assert df_mb_rel[3] < df_mb_rel[0] and df_mb_rel[3] < df_mb_rel[7]

# =============================================================================
# SECTION 4: PILLAR 3B — YAO 1/Vmax AUDIT, ESTIMATOR OFFSETS & 89-HOST CENSUS
# =============================================================================
def run_pillar3_audit():
    print("\n" + "=" * 80)
    print("SECTION 4: PILLAR 3B — YAO (2023) 1/Vmax AUDIT, ESTIMATOR SYSTEMATICS & 89-HOST CENSUS")
    print("=" * 80)
    mb_y = np.array([t[14] for t in YAO_2023])
    em_y = np.array([t[15] for t in YAO_2023])
    mg_y = np.array([t[11] for t in YAO_2023])
    rates_i = []
    for t in YAO_2023:
        ze = min(t[8], t[9])
        vc = float(np.interp(ze, Z_GRID, V_C_GRID))
        T_span = 2.0 if t[1] == "ZTF-I" else 1.0
        rates_i.append((1.0 + t[2]) / (T_span * vc * t[10]))
    rates_i = np.array(rates_i)
    R_tot_yao = float(np.sum(rates_i))
    idx_sort = np.argsort(-rates_i)
    top1_f = rates_i[idx_sort[0]] / R_tot_yao
    top2_f = rates_i[idx_sort[1]] / R_tot_yao

    g_raw = np.linspace(5.13, 8.23, 311)
    raw_kde = np.sum(stats.norm.pdf(g_raw[:, None], mb_y[None, :], em_y[None, :]), axis=1)
    raw_peak = float(g_raw[np.argmax(raw_kde)])

    g53_73 = np.linspace(5.3, 7.3, 41)
    g53_63 = np.linspace(5.3, 6.3, 21)
    kde_full = stats.norm.pdf(g53_73[:, None], mb_y[None, :], em_y[None, :]) @ rates_i
    sl_full = stats.linregress(g53_73, np.log10(kde_full)).slope
    sl_full_lo = stats.linregress(g53_63, np.log10(stats.norm.pdf(g53_63[:, None], mb_y[None, :], em_y[None, :]) @ rates_i)).slope

    mask_no_wey = np.array([t[0] != "AT2020wey" for t in YAO_2023])
    kde_nowey = stats.norm.pdf(g53_73[:, None], mb_y[mask_no_wey][None, :], em_y[mask_no_wey][None, :]) @ rates_i[mask_no_wey]
    sl_nowey = stats.linregress(g53_73, np.log10(kde_nowey)).slope
    sl_nowey_lo = stats.linregress(g53_63, np.log10(stats.norm.pdf(g53_63[:, None], mb_y[mask_no_wey][None, :], em_y[mask_no_wey][None, :]) @ rates_i[mask_no_wey])).slope

    rms_err = float(np.sqrt(np.mean(em_y**2)))
    dbl_width = math.sqrt(2.0) * rms_err
    var_ratio = (dbl_width / 0.30)**2
    print(f"Yao 2023 reproduction: R_tot={R_tot_yao:.2e} Mpc^-3 yr^-1 (pub 3.1e-7), raw peak={raw_peak:.2f} (pub 6.6)")
    print(f"  Top-2 leverage: {YAO_2023[idx_sort[0]][0]} ({100*top1_f:.1f}%) + {YAO_2023[idx_sort[1]][0]} ({100*top2_f:.1f}%) = {100*(top1_f+top2_f):.1f}% of total rate")
    print(f"  KDE slope [5.3,7.3]: full={sl_full:+.3f} (pub -0.25) -> drop AT2020wey: {sl_nowey:+.3f}")
    print(f"  KDE slope [5.3,6.3]: full={sl_full_lo:+.3f} -> drop AT2020wey: {sl_nowey_lo:+.3f}")
    print(f"  Double-Gaussian smoothing: RMS err={rms_err:.3f} dex => sqrt(2)*RMS={dbl_width:.3f} dex ({var_ratio:.2f}x larger variance than 0.30 dex)")

    ms_kh, ms_g20, ms_mg = [], [], []
    mb_y_g20 = []
    for t in YAO_2023:
        if t[17] == "M-sigma" and t[16] is not None:
            mg20 = 7.87 + 4.55 * math.log10(t[16] / 160.0)
            ms_kh.append(t[14]); ms_g20.append(mg20); ms_mg.append(t[11])
            mb_y_g20.append(mg20)
        else:
            mb_y_g20.append(None)
    rg20 = stats.linregress(np.array(ms_mg) - math.log10(3e10), np.array(ms_g20))
    mb_y_g20 = np.array([mb_y_g20[i] if mb_y_g20[i] is not None else rg20.intercept + rg20.slope * (YAO_2023[i][11] - math.log10(3e10)) for i in range(len(YAO_2023))])
    shift_g20 = float(np.mean(np.array(ms_g20) - np.array(ms_kh)))

    ms_kh_arr = np.array(ms_kh); ms_mg_arr = np.array(ms_mg)
    off_z_e = float(np.mean(ms_kh_arr - (7.89 + 1.33 * (ms_mg_arr - math.log10(3e10)))))
    off_z_a = float(np.mean(ms_kh_arr - (7.43 + 1.61 * (ms_mg_arr - math.log10(3e10)))))
    off_z_l = float(np.mean(ms_kh_arr - (6.70 + 1.61 * (ms_mg_arr - math.log10(3e10)))))

    mg_d, mb_d_w = [], []
    for d in DESAI_2026:
        if d[7] is not None:
            mg_d.append(math.log10(10.0**d[7] + (10.0**d[8] if d[8] is not None else 0.0)))
            mb_d_w.append(d[5])
    mg_d = np.array(mg_d); mb_d_w = np.array(mb_d_w)
    off_a_e = float(np.mean(mb_d_w - (7.89 + 1.33 * (mg_d - math.log10(3e10)))))
    off_a_a = float(np.mean(mb_d_w - (7.43 + 1.61 * (mg_d - math.log10(3e10)))))
    off_a_l = float(np.mean(mb_d_w - (6.70 + 1.61 * (mg_d - math.log10(3e10)))))
    mb_d_plat = np.array([d[5] for d in DESAI_2026 if d[6] == "plateau"])
    print("\nEstimator-by-Estimator Systematics:")
    print(f"  ZTF (N=33) KH13 orig: med={np.median(mb_y):.2f}, f(<6)={np.mean(mb_y<6):.3f} | Greene20 M-sig: med={np.median(mb_y_g20):.2f}, f(<6)={np.mean(mb_y_g20<6):.3f} (shift {shift_g20:+.3f} dex)")
    print(f"  ASAS-SN plateau (N={len(mb_d_plat)}): med={np.median(mb_d_plat):.2f}, f(<6)={np.mean(mb_d_plat<6):.3f}")
    print(f"  Offsets from Greene20 (Early / All / Late): ZTF M-sig = ({off_z_e:+.2f} / {off_z_a:+.2f} / {off_z_l:+.2f}) dex | "
          f"ASAS-SN = ({off_a_e:+.2f} / {off_a_a:+.2f} / {off_a_l:+.2f}) dex")

    yao_names = {t[0].replace("AT", "") for t in YAO_2023}
    mg_d_uniq_formed, mg_d_uniq_surv = [], []
    n_overlap = 0
    for d in DESAI_2026:
        if d[0] in yao_names:
            n_overlap += 1
            continue
        if d[7] is not None:
            mf = math.log10(10.0**d[7] + (10.0**d[8] if d[8] is not None else 0.0))
            mg_d_uniq_formed.append(mf)
            mg_d_uniq_surv.append(8.80 if d[0] == "2023clx" else mf)
    mg_g_all = np.array([g[5] for g in GROTOVA_2025 if g[5] is not None])
    mg_g_spec = np.array([g[5] for g in GROTOVA_2025 if g[5] is not None and g[2] == "spec"])
    mg_g_phot = np.array([g[5] for g in GROTOVA_2025 if g[5] is not None and g[2] == "photo"])
    mg_s = np.array([s[4] for s in SAZONOV_2021])
    mg_all_formed = np.concatenate([mg_y, np.array(mg_d_uniq_formed), mg_g_all, mg_s])
    mg_all_surv = np.concatenate([mg_y, np.array(mg_d_uniq_surv), mg_g_all, mg_s])

    p_mw_de = stats.mannwhitneyu(mg_y, mg_g_all).pvalue
    p_ks_de = stats.ks_2samp(mg_y, mg_g_all).pvalue
    p_mw_des = stats.mannwhitneyu(mg_y, mg_g_spec).pvalue
    p_mw_ru = stats.mannwhitneyu(mg_y, mg_s).pvalue
    n_lt9_surv = int(np.sum(mg_all_surv < 9.0))
    n_lt9_form = int(np.sum(mg_all_formed < 9.0))
    ul95_k1 = 0.5 * stats.chi2.ppf(0.95, 2 * (n_lt9_surv + 1)) / len(mg_all_surv)
    print(f"\nUnique Host-Mass Census (N={len(mg_all_surv)}, removing {n_overlap} ZTF/ASAS-SN overlaps):")
    print(f"  ZTF (33): med={np.median(mg_y):.2f}, <9.5: {np.sum(mg_y<9.5)}/33 ({100*np.mean(mg_y<9.5):.1f}%), <9.0: {np.sum(mg_y<9.0)}/33")
    print(f"  eROSITA-DE ALL (28): med={np.median(mg_g_all):.2f} (spec-z N=17: {np.median(mg_g_spec):.2f}, photo-z N=11: {np.median(mg_g_phot):.2f}) | vs ZTF MW-U p={p_mw_de:.4f}, KS p={p_ks_de:.4f} (spec-z p={p_mw_des:.4f})")
    print(f"  eROSITA-RU Sazonov (13): med={np.median(mg_s):.2f} | vs ZTF MW-U p={p_mw_ru:.4f}")
    print(f"  COMBINED UNIQUE (N={len(mg_all_surv)}): <9.5: {np.sum(mg_all_surv<9.5)}/{len(mg_all_surv)} ({100*np.mean(mg_all_surv<9.5):.1f}%), "
          f"<9.0 (surviving mass, 2023clx=10^8.8): {n_lt9_surv}/{len(mg_all_surv)} ({100*n_lt9_surv/len(mg_all_surv):.1f}%; 95% Poisson UL < {100*ul95_k1:.1f}%) "
          f"[Bagpipes formed mass: {n_lt9_form}/{len(mg_all_formed)}]")

    assert abs(R_tot_yao - 3.11e-7) < 0.08e-7 and abs(raw_peak - 6.58) < 0.05
    assert abs((top1_f + top2_f) - 0.442) < 0.015
    assert abs(sl_full - (-0.217)) < 0.015 and abs(sl_nowey - (-0.059)) < 0.015
    assert abs(dbl_width - 0.552) < 0.01 and abs(var_ratio - 3.38) < 0.1
    assert abs(shift_g20 - (-0.252)) < 0.01
    assert abs(off_z_a - (-0.25)) < 0.03 and abs(off_a_a - (-0.25)) < 0.03
    assert len(mg_all_surv) == 89 and n_overlap == 5 and n_lt9_surv == 1 and n_lt9_form == 0 and np.sum(mg_all_surv < 9.5) == 6
    assert p_mw_de < 0.02 and p_ks_de < 0.05
    return mb_y_g20

# =============================================================================
# SECTION 5 & 6: FOUR-SURVEY FORWARD TEST, PARAMETER/AIC/BIC AUDIT & RUBIN FORECAST
# =============================================================================
def run_unified_forward_and_forecast(mb_y_g20, mle_49):
    print("\n" + "=" * 80)
    print("SECTION 5A: DEDUPLICATED FOUR-SURVEY FORWARD TEST (N=49; BASELINE vs ASSUMED/FITTED PARAMETERS)")
    print("=" * 80)
    print("Parameter provenance: external literature scalings + k_lum=3 optical MLE (L0, aL, sigL) from N=49;")
    print("  high-spin tail f_Kerr and green-valley boost B_GV are explicitly marked as assumed/fitted.")
    rng = np.random.default_rng(20260405)
    L0_fit, _, aL_fit, _, sigL_fit, _ = mle_49
    lmg_g = np.linspace(7.0, 11.8, 241)
    lmb_g = np.linspace(3.5, 9.0, 221)
    lg_g = np.linspace(40.5, 45.2, 95)

    _, phi_e, phi_l = gsmf_baldry2012(lmg_g)
    fo_zou = f_occ_zou2025(lmg_g)
    fnsc_e = f_nsc_early(lmg_g)
    fnsc_l = f_nsc_late(lmg_g)
    mu_e = 7.89 + 1.33 * (lmg_g - math.log10(3e10))
    mu_l = 6.70 + 1.61 * (lmg_g - math.log10(3e10))
    mu_a = 7.43 + 1.61 * (lmg_g - math.log10(3e10))

    g_eh_4rg = kroupa_hills_suppression(lmb_g, r_cap_rg=4.0, spin_frac_fast=0.0)
    g_eh_2rg = kroupa_hills_suppression(lmb_g, r_cap_rg=2.0, spin_frac_fast=0.0)
    g_eh_kerr1 = kroupa_hills_suppression(lmb_g, r_cap_rg=4.0, spin_frac_fast=1.0)
    g_eh_mix15 = kroupa_hills_suppression(lmb_g, r_cap_rg=4.0, spin_frac_fast=0.15)
    g_eh_2rg15 = kroupa_hills_suppression(lmb_g, r_cap_rg=2.0, spin_frac_fast=0.15)

    def gamma_struct(lmg, lmb, gtype):
        if gtype == "Early":
            lrho = np.minimum(0.96 * (lmg - 9.0) + 2.86, 3.85)
            ngam = np.maximum(1.94 - 0.03 * (lmg - 9.0), 1.0)
            ngam = np.where(lmg > 10.2, np.maximum(0.8, ngam - 1.2 * (lmg - 10.2)), ngam)
            sig_log = 0.65; fnsc = fnsc_e
        else:
            lrho = np.minimum(0.86 * (lmg - 9.0) + 2.21, 3.70)
            ngam = np.clip(2.49 - 0.28 * (lmg - 9.0), 1.5, 3.0)
            sig_log = 0.85; fnsc = fnsc_l
        log_nd = -10.584 + 1.300 * lrho + 0.948 * ngam - 0.286 * (lmb - 6.0)
        am = 10.0**(0.5 * math.log(10.0) * sig_log**2)
        bulge_rel = np.where(lmg < 9.5, 1e-3, np.minimum(0.5, 10.0**(-3.0 + 2.5 * (lmg - 9.5))))
        nuc = fnsc + (1.0 - fnsc) * bulge_rel
        return (10.0**log_nd) * am * nuc

    def build_J(mode, g_eh, occ_mode="zou", B_gv=1.0):
        fo = fo_zou if occ_mode == "zou" else np.ones_like(lmg_g)
        MG = lmg_g[None, :]; MB = lmb_g[:, None]
        if mode == "1Pop_SM16":
            Ka = stats.norm.pdf(MB - mu_a[None, :], 0.0, 0.81)
            Gsm = 1e-4 * (10.0**(MB - 6.0))**(-0.40) * g_eh[:, None]
            Je = Ka * (phi_e * fo)[None, :] * Gsm
            Jl = Ka * (phi_l * fo)[None, :] * Gsm
        else:
            Ke = stats.norm.pdf(MB - mu_e[None, :], 0.0, 0.65)
            Kl = stats.norm.pdf(MB - mu_l[None, :], 0.0, 0.65)
            Je = Ke * (phi_e * fo)[None, :] * gamma_struct(MG, MB, "Early") * g_eh[:, None]
            Jl = Kl * (phi_l * fo)[None, :] * gamma_struct(MG, MB, "Late") * g_eh[:, None]
            if B_gv != 1.0:
                w_psb = 1.0 / (1.0 + np.exp((lmg_g - 10.1) / 0.25))
                Jl = Jl * (1.0 + (B_gv - 1.0) * w_psb)[None, :]
        return Je + Jl, Je, Jl

    def build_V2d(m_lim, z_cap=1.5):
        Vc = optical_veff_Lg(lg_g, m_lim, z_cap=z_cap)
        fc = np.minimum(0.68, 10.0**(-0.468 + 0.411 * 0.16 * (lmb_g - 6.0)))
        return Vc[None, :] * fc[:, None]

    V2d_ztf = (2.0 * build_V2d(18.75) + 1.0 * build_V2d(19.10)) / 3.0
    V2d_asa = build_V2d(18.0, z_cap=0.12)
    V2d_rub = build_V2d(24.0, z_cap=1.2)
    zh_mg = np.interp(10.0**(3.335 + 0.227 * (lmg_g - 10.0)), D_L_GRID, Z_GRID)
    Vmax_h = np.interp(zh_mg, Z_GRID, V_C_GRID) / (1.0 + zh_mg)

    mb_y = np.array([t[14] for t in YAO_2023])
    em_y = np.array([t[15] for t in YAO_2023])
    lg_y = np.array([t[4] for t in YAO_2023])
    mg_y = np.array([t[11] for t in YAO_2023])
    mb_d21 = np.array([d[5] for d in DESAI_2026])
    yao_names = {t[0].replace("AT", "") for t in YAO_2023}
    des_16 = [d for d in DESAI_2026 if d[0] not in yao_names]
    mb_d16 = np.array([d[5] for d in des_16])
    lg_d16 = np.array([-0.4 * d[3] + LOG_LG_ZP for d in des_16])

    def eval_opt(label, Jt, aL=aL_fit, L0=L0_fit, sigL=sigL_fit, use_g20=False, n_mc=1500, verbose=True):
        phi_mb = np.trapezoid(Jt, lmg_g, axis=1)
        m53_73 = (lmb_g >= 5.3) & (lmb_g <= 7.3)
        sl_int = stats.linregress(lmb_g[m53_73], np.log10(np.maximum(phi_mb[m53_73], 1e-30))).slope
        R_tot = float(np.trapezoid(phi_mb, lmb_g))
        mu_lg = L0 + aL * (lmb_g - 6.0)
        plm = stats.norm.pdf(lg_g[None, :], mu_lg[:, None], sigL)
        plm /= np.trapezoid(plm, lg_g, axis=1)[:, None]
        Vz_m = np.trapezoid(plm * V2d_ztf, lg_g, axis=1)

        Wz = phi_mb[:, None] * plm * V2d_ztf
        Wz /= np.trapezoid(np.trapezoid(Wz, lg_g, axis=1), lmb_g)
        pmz = np.trapezoid(Wz, lg_g, axis=1)
        pmz_o = np.trapezoid(stats.norm.pdf(lmb_g[:, None] - lmb_g[None, :], 0.0, 0.39) * pmz[None, :], lmb_g, axis=1)
        pmz_o /= np.trapezoid(pmz_o, lmb_g)
        cdfz = np.concatenate([[0.0], integrate.cumulative_trapezoid(pmz_o, lmb_g)]); cdfz /= cdfz[-1]

        Jdet_z = Jt * np.minimum(Vz_m[:, None], Vmax_h[None, :])
        pmg_z = np.trapezoid(Jdet_z, lmb_g, axis=0); pmg_z /= np.trapezoid(pmg_z, lmg_g)
        cdfgz = np.concatenate([[0.0], integrate.cumulative_trapezoid(pmg_z, lmg_g)]); cdfgz /= cdfgz[-1]

        Wa = phi_mb[:, None] * plm * V2d_asa
        Wa /= np.trapezoid(np.trapezoid(Wa, lg_g, axis=1), lmb_g)
        pma = np.trapezoid(Wa, lg_g, axis=1)
        pma_o = np.trapezoid(stats.norm.pdf(lmb_g[:, None] - lmb_g[None, :], 0.0, 0.40) * pma[None, :], lmb_g, axis=1)
        pma_o /= np.trapezoid(pma_o, lmb_g)
        cdfa = np.concatenate([[0.0], integrate.cumulative_trapezoid(pma_o, lmb_g)]); cdfa /= cdfa[-1]

        mz_obs = mb_y_g20 if use_g20 else mb_y
        llz_arr = np.zeros(len(mz_obs))
        for i in range(len(mz_obs)):
            il = np.clip(np.searchsorted(lg_g, lg_y[i]), 1, len(lg_g) - 1)
            f = (lg_y[i] - lg_g[il - 1]) / (lg_g[il] - lg_g[il - 1])
            wm = (1.0 - f) * Wz[:, il - 1] + f * Wz[:, il]
            llz_arr[i] = math.log(max(np.trapezoid(wm * stats.norm.pdf(mz_obs[i], lmb_g, em_y[i]), lmb_g), 1e-30))
        lla_arr = np.zeros(len(mb_d16))
        for i in range(len(mb_d16)):
            il = np.clip(np.searchsorted(lg_g, lg_d16[i]), 1, len(lg_g) - 1)
            f = (lg_d16[i] - lg_g[il - 1]) / (lg_g[il] - lg_g[il - 1])
            wm = (1.0 - f) * Wa[:, il - 1] + f * Wa[:, il]
            lla_arr[i] = math.log(max(np.trapezoid(wm * stats.norm.pdf(mb_d16[i], lmb_g, 0.40), lmb_g), 1e-30))

        ll_lo = float(llz_arr[mb_y < 7.5].sum() + lla_arr[mb_d16 < 7.5].sum())
        ll_hi = float(llz_arr[mb_y >= 7.5].sum() + lla_arr[mb_d16 >= 7.5].sum())

        ksm_z = stats.kstest(mz_obs, lambda x: np.interp(x, lmb_g, cdfz)).pvalue
        ksg_z = stats.kstest(mg_y, lambda x: np.interp(x, lmg_g, cdfgz)).pvalue
        ksm_a = stats.kstest(mb_d21, lambda x: np.interp(x, lmb_g, cdfa)).pvalue

        p_kde, kde_med = float("nan"), float("nan")
        if n_mc > 0:
            Wf = Wz.ravel(); Wf /= Wf.sum()
            idx = rng.choice(len(Wf), size=(n_mc, 33), p=Wf)
            im, il = idx // len(lg_g), idx % len(lg_g)
            er = rng.choice(em_y, size=(n_mc, 33))
            mo = lmb_g[im] + rng.normal(0.0, er)
            winv = 1.0 / V2d_ztf[im, il]
            ge = np.linspace(5.3, 7.3, 41); x1 = ge - ge.mean(); xx = np.dot(x1, x1)
            sls = np.empty(n_mc)
            for k in range(n_mc):
                kde = stats.norm.pdf(ge[:, None], mo[k, None, :], er[k, None, :]) @ winv[k]
                lk = np.log10(np.maximum(kde, 1e-30))
                sls[k] = np.dot(x1, lk - lk.mean()) / xx
            kde_med = float(np.median(sls))
            p_kde = 100.0 * float(np.mean(sls <= -0.232))
        out = dict(sl_int=sl_int, R_tot=R_tot, medM_z=float(np.interp(0.5, cdfz, lmb_g)),
                   f6_z=float(np.interp(6.0, lmb_g, cdfz)), ksm_z=ksm_z,
                   medMg_z=float(np.interp(0.5, cdfgz, lmg_g)), ksg_z=ksg_z,
                   ksm_a=ksm_a, LL49=float(llz_arr.sum() + lla_arr.sum()),
                   LL_lo=ll_lo, LL_hi=ll_hi, kde_med=kde_med, p_kde=p_kde)
        if verbose:
            kstr = f"KDE={kde_med:+.2f} P={p_kde:4.1f}%" if n_mc > 0 else "            "
            print(f"  {label:44s} | int={sl_int:+.2f} R={R_tot:.1e} | ZTF M={out['medM_z']:.2f} f<6={out['f6_z']:.2f} "
                  f"KS_M={ksm_z:.3f} KS_Mg={ksg_z:.3f} | ASA={ksm_a:.3f} | LL49={out['LL49']:7.2f} (<7.5:{ll_lo:6.2f}, >=7.5:{ll_hi:6.2f}) | {kstr}")
        return out

    # Profile MLE of f_Kerr (r_cap = 4 r_g, B_GV = 1, KH13)
    def neg_ll_fk(fk):
        g = (1.0 - fk) * g_eh_4rg + fk * g_eh_kerr1
        J, _, _ = build_J("2Pop_H25", g, "zou", 1.0)
        return -eval_opt("", J, n_mc=0, verbose=False)["LL49"]

    opt_fk = optimize.minimize_scalar(neg_ll_fk, bounds=(0.0, 1.0), method="bounded")
    fk_mle = float(opt_fk.x)
    ll_fk_mle = float(-opt_fk.fun)
    fk_lo = float(optimize.brentq(lambda x: (-neg_ll_fk(x)) - (ll_fk_mle - 0.5), 1e-4, fk_mle))
    fk_hi = float(optimize.brentq(lambda x: (-neg_ll_fk(x)) - (ll_fk_mle - 0.5), fk_mle, 0.99))
    g_eh_mle = (1.0 - fk_mle) * g_eh_4rg + fk_mle * g_eh_kerr1

    res = {}
    # A. Baselines WITHOUT f_Kerr (f_Kerr=0) and WITHOUT B_GV (B_GV=1)
    J_sm4, _, _ = build_J("1Pop_SM16", g_eh_4rg, "full")
    J_sm2, _, _ = build_J("1Pop_SM16", g_eh_2rg, "full")
    J_2p2, Je_2p2, Jl_2p2 = build_J("2Pop_H25", g_eh_2rg, "zou")
    J_2p2f, _, _ = build_J("2Pop_H25", g_eh_2rg, "full")
    J_2p4, Je_2p4, Jl_2p4 = build_J("2Pop_H25", g_eh_4rg, "zou")
    J_2p4f, _, _ = build_J("2Pop_H25", g_eh_4rg, "full")
    # B. Assumed / fitted high-spin Kerr tail (B_GV=1)
    J_smm, _, _ = build_J("1Pop_SM16", g_eh_mix15, "full")
    J_2pm, Je_2pm, Jl_2pm = build_J("2Pop_H25", g_eh_mix15, "zou")
    J_2pmle, _, _ = build_J("2Pop_H25", g_eh_mle, "zou")
    J_2pf, _, _ = build_J("2Pop_H25", g_eh_mix15, "full")
    J_2p2k, _, _ = build_J("2Pop_H25", g_eh_2rg15, "zou")

    print("\n--- Baselines WITHOUT f_Kerr (f_Kerr=0, B_GV=1) ---")
    res["sm16_4rg"] = eval_opt("1Pop SM16 + f_occ=1 (pure 4rg, fK=0)",       J_sm4, n_mc=0)
    res["sm16_2rg"] = eval_opt("1Pop SM16 + f_occ=1 (pure 2rg, fK=0)",       J_sm2, n_mc=0)
    res["2p_2rg"]   = eval_opt("2Pop H25 + Zou25 (pure 2rg Hannah, fK=0)",   J_2p2, n_mc=1500)
    res["2p_2rg_f"] = eval_opt("2Pop H25 + f_occ=1 (pure 2rg, fK=0)",        J_2p2f, n_mc=0)
    res["2p_4rg"]   = eval_opt("2Pop H25 + Zou25 (pure 4rg Schw., fK=0)",    J_2p4, n_mc=1500)
    res["2p_4rg_f"] = eval_opt("2Pop H25 + f_occ=1 (pure 4rg Schw., fK=0)",  J_2p4f, n_mc=0)
    res["2p_4rg_g20"] = eval_opt("2Pop H25 + Zou25 (pure 4rg vs G20 M-sig)", J_2p4, use_g20=True, n_mc=0)
    res["2p_4rg_a98"] = eval_opt("2Pop H25 + Zou25 (pure 4rg, aL=0.98 test)",J_2p4, aL=0.98, L0=42.55, sigL=0.40, n_mc=0)
    res["2p_2rg_a98"] = eval_opt("2Pop H25 + Zou25 (pure 2rg, aL=0.98 test)",J_2p2, aL=0.98, L0=42.55, sigL=0.40, n_mc=0)

    print("\n--- Models WITH Assumed/Fitted High-Spin Kerr Tail (B_GV=1) ---")
    res["sm16_mix"] = eval_opt("1Pop SM16 + f_occ=1 (4rg+15%Kerr assumed)",  J_smm, n_mc=1500)
    res["2p_2rg15"] = eval_opt("2Pop H25 + Zou25 (2rg+15%Kerr, worsens)",    J_2p2k, n_mc=0)
    res["2p_mix"]   = eval_opt("2Pop H25 + Zou25 (4rg+15%Kerr assumed)",     J_2pm, n_mc=1500)
    res["2p_mle"]   = eval_opt(f"2Pop H25 + Zou25 (4rg+MLE fK={fk_mle:.3f})",J_2pmle, n_mc=0)
    res["2p_full"]  = eval_opt("2Pop H25 + f_occ=1 (4rg+15%Kerr assumed)",   J_2pf, n_mc=1500)
    res["2p_g20"]   = eval_opt("2Pop H25 + Zou25 (4rg+15%Kerr vs G20 M-sig)",J_2pm, use_g20=True, n_mc=1500)
    res["2p_a98"]   = eval_opt("2Pop H25 + Zou25 (4rg+15%Kerr, aL=0.98)",    J_2pm, aL=0.98, L0=42.55, sigL=0.40, n_mc=1500)

    dLL_4_vs_2 = res["2p_4rg"]["LL49"] - res["2p_2rg"]["LL49"]
    dLL_lo_4_vs_2 = res["2p_4rg"]["LL_lo"] - res["2p_2rg"]["LL_lo"]
    dLL_hi_4_vs_2 = res["2p_4rg"]["LL_hi"] - res["2p_2rg"]["LL_hi"]
    dLL_mix_4 = res["2p_mix"]["LL49"] - res["2p_4rg"]["LL49"]
    dLL_mix_2 = res["2p_mix"]["LL49"] - res["2p_2rg"]["LL49"]
    dLL_mle_4 = res["2p_mle"]["LL49"] - res["2p_4rg"]["LL49"]
    dAIC_mle_4 = -2.0 * dLL_mle_4 + 2.0
    dBIC_mle_4 = -2.0 * dLL_mle_4 + math.log(49.0)
    dLL_mle_2 = res["2p_mle"]["LL49"] - res["2p_2rg"]["LL49"]
    dAIC_mle_2 = -2.0 * dLL_mle_2 + 2.0
    dBIC_mle_2 = -2.0 * dLL_mle_2 + math.log(49.0)
    fo_90 = float(f_occ_zou2025(9.0)); fo_93 = float(f_occ_zou2025(9.3))
    fo_95 = float(f_occ_zou2025(9.5)); fo_10 = float(f_occ_zou2025(10.0))
    print(f"\nZou et al. (2025) f_occ point check: logM*=9.0: {100*fo_90:.1f}%, 9.3: {100*fo_93:.1f}%, 9.5: {100*fo_95:.1f}%, 10.0: {100*fo_10:.1f}%")
    print(f"4 r_g vs 2 r_g & f_Kerr Diagnostic:")
    print(f"  Pure 4 r_g vs pure 2 r_g (f_Kerr=0): total dLL = {dLL_4_vs_2:+.2f} "
          f"[bulk M<7.5 (N=42): {dLL_lo_4_vs_2:+.2f}; tail M>=7.5 (N=7): {dLL_hi_4_vs_2:+.2f}]")
    print(f"  Assumed f_Kerr=0.15 (4 r_g, B_GV=1): LL49={res['2p_mix']['LL49']:.2f} "
          f"(dLL={dLL_mix_4:+.2f} vs pure 4 r_g; dLL={dLL_mix_2:+.2f} vs pure 2 r_g)")
    print(f"  Profile MLE f_Kerr (4 r_g, B_GV=1): {fk_mle:.3f} (1-sig [{fk_lo:.3f}, {fk_hi:.3f}]), LL49={ll_fk_mle:.2f}")
    print(f"    vs pure 4 r_g (dk=1): dLL={dLL_mle_4:+.2f}, 2*dLL={2*dLL_mle_4:+.2f}, dAIC={dAIC_mle_4:+.2f}, dBIC={dBIC_mle_4:+.2f}")
    print(f"    vs pure 2 r_g (dk=1): dLL={dLL_mle_2:+.2f}, 2*dLL={2*dLL_mle_2:+.2f}, dAIC={dAIC_mle_2:+.2f}, dBIC={dBIC_mle_2:+.2f}")

    # SECTION 5B: SCANNED / FITTED PHENOMENOLOGICAL B_GV ENHANCEMENT AUDIT
    print("\n" + "=" * 80)
    print("SECTION 5B: PHENOMENOLOGICAL GREEN-VALLEY / LATE-TYPE BOOST SCAN (B_GV FITTED TO TDE DATA)")
    print("=" * 80)
    w_psb = 1.0 / (1.0 + np.exp((lmg_g - 10.1) / 0.25))
    gv_mix, gv_4rg = {}, {}
    print("--- Scan with 4 r_g + 15% Kerr (assumed) ---")
    for B_gv in [1.0, 2.0, 3.0, 4.0, 5.0, 7.0]:
        Jt_gv = Je_2pm + Jl_2pm * (1.0 + (B_gv - 1.0) * w_psb)[None, :]
        okh = eval_opt(f"B_GV={B_gv:3.1f} [4rg+15%K, KH13 ZTF+16 ASA]", Jt_gv, use_g20=False, n_mc=0)
        og2 = eval_opt(f"B_GV={B_gv:3.1f} [4rg+15%K, G20  ZTF+16 ASA]", Jt_gv, use_g20=True, n_mc=0)
        gv_mix[B_gv] = (okh, og2)
    print("--- Scan with pure 4 r_g Schwarzschild (f_Kerr=0) ---")
    for B_gv in [1.0, 2.0, 3.0, 4.0]:
        Jt_gv4 = Je_2p4 + Jl_2p4 * (1.0 + (B_gv - 1.0) * w_psb)[None, :]
        okh4 = eval_opt(f"B_GV={B_gv:3.1f} [pure 4rg, KH13 ZTF+16 ASA]", Jt_gv4, use_g20=False, n_mc=0)
        og24 = eval_opt(f"B_GV={B_gv:3.1f} [pure 4rg, G20  ZTF+16 ASA]", Jt_gv4, use_g20=True, n_mc=0)
        gv_4rg[B_gv] = (okh4, og24)

    dLL_gv_kh = gv_mix[3.0][0]["LL49"] - gv_mix[1.0][0]["LL49"]
    dLL_gv_g2 = gv_mix[4.0][1]["LL49"] - gv_mix[1.0][1]["LL49"]
    dLL_gv4_g2 = gv_4rg[4.0][1]["LL49"] - gv_4rg[1.0][1]["LL49"]
    print(f"B_GV AIC/BIC check (dk=1 for amplitude; dk=3 if counting cutoff M=10.1 & width=0.25):")
    print(f"  KH13 (4rg+15%K, B_GV=1->3): dLL={dLL_gv_kh:+.2f} => dAIC(dk=1)={-2*dLL_gv_kh+2:+.2f}, dBIC(dk=1)={-2*dLL_gv_kh+math.log(49):+.2f} (NOT required on KH13)")
    print(f"  G20  (4rg+15%K, B_GV=1->4): dLL={dLL_gv_g2:+.2f} => dAIC(dk=1)={-2*dLL_gv_g2+2:+.2f}, dBIC(dk=1)={-2*dLL_gv_g2+math.log(49):+.2f} [dk=3: dAIC={-2*dLL_gv_g2+6:+.2f}, dBIC={-2*dLL_gv_g2+3*math.log(49):+.2f}]")
    print(f"  G20  (pure 4rg, B_GV=1->4): dLL={dLL_gv4_g2:+.2f} => dAIC(dk=1)={-2*dLL_gv4_g2+2:+.2f}, dBIC(dk=1)={-2*dLL_gv4_g2+math.log(49):+.2f}")

    # Soft X-ray K-corrected 2-Pop forward check across pure 4rg, pure 2rg, and 4rg+15%Kerr
    def xray_veff_kcorr_dist(NH_host_med, NH_host_sig, gamma_cut=None, NH_gal=3e20, alpha_t=0.35):
        nh_n = np.linspace(NH_host_med - 2.5 * NH_host_sig, NH_host_med + 2.5 * NH_host_sig, 11)
        nh_w = stats.norm.pdf(nh_n, NH_host_med, NH_host_sig); nh_w /= nh_w.sum()
        nh_vals = 10.0**nh_n
        lm_c = np.linspace(lmb_g[0], lmb_g[-1], 45)
        vc = np.zeros_like(lm_c)
        lx = np.log(E_GFIT)
        t_gal_x = np.exp(-NH_gal * SIG_X)[None, :]
        t_gal_g = np.exp(-NH_gal * SIG_G)
        for i, lm in enumerate(lm_c):
            kT = 0.050 * 2.0 * (10.0**(-0.25 * (lm - 6.0))) * (0.5**0.25)
            Lbol = 0.5 * 1.26e38 * (10.0**lm)
            pcad = min(1.0, (60.0 * (10.0**(alpha_t * (lm - 6.0)))) / 182.5)
            dNb = mcd_dNdE(E_BOL, kT)
            bol = np.trapezoid(E_BOL * dNb, E_BOL)
            dNr = mcd_dNdE(E_REST_XK.ravel(), kT).reshape(E_REST_XK.shape)
            dNg = mcd_dNdE(E_GREST_XK.ravel(), kT).reshape(E_GREST_XK.shape)
            va = 0.0
            for nhh, wn in zip(nh_vals, nh_w):
                tx = t_gal_x * np.exp(-nhh * SIG_REST_XK)
                fx_z = np.trapezoid(E_REST_XK * dNr * tx, E_REST_XK, axis=1) / bol
                flux_z = Lbol * fx_z / (4.0 * math.pi * DL_XK**2)
                if flux_z[0] <= 2e-13:
                    continue
                logf = np.log10(np.maximum(flux_z, 1e-40))
                zmax = float(np.interp(math.log10(2e-13), logf[::-1], Z_XK[::-1]))
                if gamma_cut is not None:
                    iz = min(int(np.searchsorted(Z_XK, 0.79 * zmax)), len(Z_XK) - 1)
                    spec = dNg[iz] * t_gal_g * np.exp(-nhh * SIG_GREST_XK[iz])
                    wg = spec * E_GFIT
                    if wg.sum() <= 0:
                        gam = 10.0
                    else:
                        wg /= wg.sum()
                        yg = np.log(np.maximum(spec, 1e-40))
                        mx = np.dot(wg, lx); my = np.dot(wg, yg)
                        gam = -np.dot(wg, (lx - mx) * (yg - my)) / np.dot(wg, (lx - mx)**2)
                    if gam < gamma_cut:
                        continue
                ve = float(np.interp(zmax, Z_GRID, V_C_GRID)) / (1.0 + zmax)
                va += wn * ve * pcad
            vc[i] = va
        return np.interp(lmb_g, lm_c, vc)

    Vx_DE_e = xray_veff_kcorr_dist(20.30, 0.30, gamma_cut=3.0)
    Vx_DE_l = xray_veff_kcorr_dist(21.50, 0.60, gamma_cut=3.0)
    Vx_RU_e = xray_veff_kcorr_dist(20.30, 0.30, gamma_cut=None)
    Vx_RU_l = xray_veff_kcorr_dist(21.50, 0.60, gamma_cut=None)
    print("\nSoft X-Ray K-Corrected 2-Pop Forward Check (Pure 4rg, Pure 2rg, and 4rg+15%Kerr):")
    fq_map = {}
    for blbl, Je_b, Jl_b in [
        ("Pure 4rg (fK=0, B=1)", Je_2p4, Jl_2p4),
        ("Pure 2rg (fK=0, B=1)", Je_2p2, Jl_2p2),
        ("4rg+15%K (B=1)",       Je_2pm, Jl_2pm),
    ]:
        for sfx, ve, vl in [("DE", Vx_DE_e, Vx_DE_l), ("RU", Vx_RU_e, Vx_RU_l)]:
            Jx = Je_b * ve[:, None] + Jl_b * vl[:, None]
            fq = float(np.trapezoid(np.trapezoid(Je_b * ve[:, None], lmg_g, axis=1), lmb_g) /
                       np.trapezoid(np.trapezoid(Jx, lmg_g, axis=1), lmb_g))
            pmb = np.trapezoid(Jx, lmg_g, axis=1); pmb /= np.trapezoid(pmb, lmb_g)
            cdfm = np.concatenate([[0.0], integrate.cumulative_trapezoid(pmb, lmb_g)]); cdfm /= cdfm[-1]
            fq_map[(blbl, sfx)] = fq
            print(f"  {blbl:22s} eROSITA-{sfx}: pred medM_BH={np.interp(0.5, cdfm, lmb_g):.2f}, f(<6)={np.interp(6.0, lmb_g, cdfm):.3f}, f_early={100*fq:.1f}%")

    # SECTION 6: RUBIN/LSST vs ZTF 3-SIGMA SAMPLE-SIZE FORECAST ACROSS ALL BASELINES
    print("\n" + "=" * 80)
    print("SECTION 6: SAMPLE-SIZE FORECAST TO SEPARATE ZOU (2025) f_occ FROM f_occ = 1 (3-SIGMA)")
    print("=" * 80)
    mu_lg = L0_fit + aL_fit * (lmb_g - 6.0)
    plm = stats.norm.pdf(lg_g[None, :], mu_lg[:, None], sigL_fit)
    plm /= np.trapezoid(plm, lg_g, axis=1)[:, None]
    Vz_1d = np.trapezoid(plm * V2d_ztf, lg_g, axis=1)
    Vr_1d = np.trapezoid(plm * V2d_rub, lg_g, axis=1)
    n3_out = {}
    for blbl, Jz_b, Jf_b in [
        ("Pure 4rg (fK=0, B=1)", J_2p4, J_2p4f),
        ("Pure 2rg (fK=0, B=1)", J_2p2, J_2p2f),
        ("4rg+15%K (B=1)",       J_2pm, J_2pf),
    ]:
        print(f"  Baseline: {blbl}")
        for sname, V1d in [("ZTF", Vz_1d), ("Rubin", Vr_1d)]:
            fr = {}
            for oname, J in [("Zou25", Jz_b), ("Full1", Jf_b)]:
                Jd = J * V1d[:, None]
                tot = np.trapezoid(np.trapezoid(Jd, lmg_g, axis=1), lmb_g)
                fr[oname] = (
                    float(np.trapezoid(np.trapezoid(Jd[:, lmg_g < 9.0], lmg_g[lmg_g < 9.0], axis=1), lmb_g) / tot),
                    float(np.trapezoid(np.trapezoid(Jd[:, lmg_g < 9.5], lmg_g[lmg_g < 9.5], axis=1), lmb_g) / tot),
                    float(np.trapezoid(np.trapezoid(Jd[lmb_g < 5.5, :], lmg_g, axis=1), lmb_g[lmb_g < 5.5]) / tot),
                )
            for idx, k in [(0, "Mg<9.0"), (1, "Mg<9.5"), (2, "MBH<5.5")]:
                p1, p2 = fr["Zou25"][idx], fr["Full1"][idx]
                kl = p2 * math.log(p2 / p1) + (1.0 - p2) * math.log((1.0 - p2) / (1.0 - p1))
                n3_out[(blbl, sname, k)] = 9.0 / (2.0 * kl)
            print(f"    [{sname:5s}] Mg<9.0: {100*fr['Zou25'][0]:.2f}% vs {100*fr['Full1'][0]:.2f}% (N>={n3_out[(blbl,sname,'Mg<9.0')]:.0f}) | "
                  f"Mg<9.5: {100*fr['Zou25'][1]:.2f}% vs {100*fr['Full1'][1]:.2f}% (N>={n3_out[(blbl,sname,'Mg<9.5')]:.0f}) | "
                  f"MBH<5.5: {100*fr['Zou25'][2]:.2f}% vs {100*fr['Full1'][2]:.2f}% (N>={n3_out[(blbl,sname,'MBH<5.5')]:.0f})")

    # Strict assertions verifying BOTH baseline survival (f_Kerr=0, B_GV=1) AND fitted-parameter diagnostics
    # 1. Pure 4rg vs pure 2rg are indistinguishable in total LL49, but oppose in bulk vs tail:
    assert abs(dLL_4_vs_2) < 0.25 and dLL_lo_4_vs_2 > 11.0 and dLL_hi_4_vs_2 < -11.0
    assert abs(dLL_mix_4 - 4.88) < 0.05 and abs(dLL_mix_2 - 4.80) < 0.05
    assert 0.59 < fo_93 < 0.61 and 0.67 < fo_95 < 0.69 and 0.86 < fo_10 < 0.88
    # 2. Profile MLE f_Kerr (~0.183) drives the +4.9 gain (AIC/BIC favored vs both pure 4rg & pure 2rg); 2rg+Kerr worsens:
    assert 0.15 < fk_mle < 0.22 and dLL_mle_4 > 4.5 and dAIC_mle_4 < -7.0 and dBIC_mle_4 < -5.5
    assert res["2p_2rg15"]["LL49"] < res["2p_2rg"]["LL49"]
    # 3. Conclusions surviving WITHOUT f_Kerr and WITHOUT B_GV (under BOTH pure 4rg & pure 2rg):
    assert res["2p_4rg"]["LL49"] - res["sm16_4rg"]["LL49"] > 20.0
    assert res["2p_2rg"]["LL49"] - res["sm16_2rg"]["LL49"] > 9.0
    assert res["2p_4rg"]["LL49"] - res["2p_4rg_a98"]["LL49"] > 22.0
    assert res["2p_2rg"]["LL49"] - res["2p_2rg_a98"]["LL49"] > 45.0
    assert abs(res["2p_4rg_f"]["LL49"] - res["2p_4rg"]["LL49"]) < 0.5
    assert abs(res["2p_2rg_f"]["LL49"] - res["2p_2rg"]["LL49"]) < 1.5
    assert res["2p_4rg"]["ksm_z"] > 0.35 and res["2p_4rg"]["ksg_z"] > 0.50 and res["2p_4rg"]["p_kde"] > 30.0
    assert fq_map[("Pure 4rg (fK=0, B=1)", "DE")] > 0.80 and fq_map[("Pure 4rg (fK=0, B=1)", "RU")] > 0.80
    assert fq_map[("Pure 2rg (fK=0, B=1)", "DE")] > 0.85 and fq_map[("Pure 2rg (fK=0, B=1)", "RU")] > 0.85
    assert n3_out[("Pure 4rg (fK=0, B=1)", "Rubin", "Mg<9.5")] < 235
    assert n3_out[("Pure 2rg (fK=0, B=1)", "Rubin", "Mg<9.5")] < 260
    assert n3_out[("4rg+15%K (B=1)", "Rubin", "Mg<9.5")] < 240 and n3_out[("4rg+15%K (B=1)", "Rubin", "MBH<5.5")] > 600
    # 4. B_GV scan audit: NOT required by AIC/BIC on KH13; improves G20 zero-point:
    assert (-2.0 * dLL_gv_kh + 2.0) > 0.0
    assert gv_mix[4.0][1]["ksm_z"] > 0.15 and dLL_gv_g2 > 3.0
    assert gv_4rg[4.0][1]["ksm_z"] > 0.40 and dLL_gv4_g2 > 2.0

def main():
    run_pillar1()
    mle_49 = run_pillar2()
    run_pillar3_bias_and_sensitivity(mle_49)
    mb_y_g20 = run_pillar3_audit()
    run_unified_forward_and_forecast(mb_y_g20, mle_49)
    print("\n" + "=" * 80)
    print("ALL VERIFICATION ASSERTIONS PASSED (exit 0)")
    print("=" * 80)

if __name__ == "__main__":
    main()
