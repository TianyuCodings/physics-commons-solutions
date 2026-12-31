#!/usr/bin/env python3
"""
Verification script for PC-004042 (PC-4042), Revision 2 (addressing issue #11766):
Role of AGN feedback from low-mass black holes in self-quenching dwarf galaxies.

Self-contained Python 3 script using ONLY stdlib + numpy + scipy, with zero
network calls and all published observational and simulation datasets embedded
directly from the primary literature (with source citations).
Reproduces every analytical threshold, threshold-sensitivity scan, uncertainty
band, statistical test, Aravindan+ (2023) vs Liu+ (2020) raw & L_SN-normalized
outflow comparison, Fig. 6 re-analysis, Tobit MLE regression, Savorgnan+ (2016)
bulge-to-total (B/T) control on the Greene+ (2020) Early-Late offset, bootstrap
CI, Monte Carlo truncation simulation, and assertion reported in SOLUTION.md.
"""

import itertools
import math
import os
import re
import time

for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np
from scipy import stats, optimize
from scipy.special import gammainc, gammaincinv

t_start = time.time()

# =============================================================================
# PHYSICAL & COSMOLOGICAL CONSTANTS (CODATA 2018 / IAU 2015 / Planck 2014)
# =============================================================================
G = 6.67430e-8              # cm^3 g^-1 s^-2
C_LIGHT = 2.99792458e10     # cm s^-1
MSUN = 1.98847e33           # g
LSUN = 3.828e33             # erg s^-1
KPC = 3.085677581e21        # cm
PC = 3.085677581e18         # cm
YR = 3.15576e7              # s
K_B = 1.380649e-16          # erg K^-1
M_P = 1.67262192369e-24     # g
M_E = 9.1093837015e-28      # g
SIGMA_T = 6.6524587321e-25  # cm^2
KAPPA_ES_HE = SIGMA_T / (1.14 * M_P)  # 0.3489 cm^2/g (H+He, mu_e=1.14; King & Pounds 2015)
KAPPA_ES_H = SIGMA_T / M_P            # 0.3977 cm^2/g (pure H)
H_COSMO = 0.6777            # Planck 2014 (matching AURIGA, Arjona-Galvez+ 2024)
H0_CGS = 100.0 * H_COSMO * 1e5 / (1e3 * KPC)
RHO_CRIT_MSUN_KPC3 = (3.0 * H0_CGS**2 / (8.0 * np.pi * G)) / (MSUN / KPC**3)
FB_COSMO = 0.048 / 0.307    # 0.15635 (Planck 2014 / AURIGA)

# =============================================================================
# EMBEDDED PUBLISHED DATASETS (FROM PRIMARY SOURCES)
# =============================================================================

# 1. Kado-Fong et al. (2025, arXiv:2509.20444) SAGAbg III Table t:shmr
# Columns: logM*, logMh_16, logMh_50, logMh_84
KF25_LOGMS = np.array([6.75, 7.25, 7.75, 8.25, 8.75, 9.25, 9.75])
KF25_MH16  = np.array([9.99, 10.20, 10.40, 10.59, 10.79, 10.99, 11.22])
KF25_MH50  = np.array([10.05, 10.24, 10.44, 10.63, 10.84, 11.06, 11.31])
KF25_MH84  = np.array([10.11, 10.29, 10.47, 10.67, 10.89, 11.12, 11.38])

# 2. Geha et al. (2012, ApJ 757, 85; arXiv:1206.3573) Table 1 (d_host > 1.5 Mpc)
# Columns: logM*, N_quenched, N_total, f_quenched, sigma_fq
GEHA12_TABLE1 = [
    (9.9, 238, 2843, 0.084, 0.0052),
    (9.7,  71, 2910, 0.031, 0.0032),
    (9.5,  24, 2620, 0.017, 0.0023),
    (9.3,   5, 2071, 0.007, 0.0016),
    (9.1,   1, 1594, 0.002, 0.0014),
    (8.9,   0,  999, 0.000, 0.0019),
    (8.7,   0,  686, 0.000, 0.0028),
    (8.5,   0,  448, 0.000, 0.0043),
    (8.3,   0,  296, 0.000, 0.0065),
    (8.1,   0,  215, 0.000, 0.0091),
    (7.8,   0,  210, 0.000, 0.0093),
    (7.3,   0,  105, 0.000, 0.0193),
]

# 3. Bradford et al. (2018, ApJ 861, 50; arXiv:1805.10874) Table tbl_int_samples
# Isolated (D_host > 1.5 Mpc) large-d_BPT dwarfs (N=9 HI-depleted, N=15 HI-normal)
# Columns: NSAID, BPT_class, d_BPT, Delta_MHI_dex, logM*, g-r, r_eff_kpc, sersic_n, Dn4000, Ha_EW
BRADFORD18_DEP = [
    (35979,  "Comp", 0.34, -2.2, 9.5, 0.63, 1.60, 1.7, 1.54,  2.0),
    (39954,  "Comp", 0.27, -1.3, 9.2, 0.50, 0.72, 2.1, 1.33, 13.5),
    (50121,  "Comp", 0.23, -1.4, 9.2, 0.66, 0.78, 2.1, 1.46, 33.2),
    (58455,  "Comp", 0.27, -1.6, 9.4, 0.44, 1.44, 3.5, 1.22, 19.4),
    (68105,  "SF",   0.11, -1.5, 9.5, 0.70, 2.53, 1.8, 1.55,  5.4),
    (78759,  "Comp", 0.32, -1.3, 9.4, 0.59, 1.43, 3.5, 1.40,  1.9),
    (79150,  "Comp", 0.28, -1.2, 9.4, 0.58, 0.94, 1.4, 1.34,  8.3),
    (93958,  "Comp", 0.30, -1.2, 9.3, 0.97, 0.28, 5.8, 1.38, 22.8),
    (123656, "AGN",  0.47, -1.1, 9.3, 0.62, 0.64, 5.9, 1.49,  4.0),
]
BRADFORD18_NORM = [
    (1933,   "Comp", 0.27, -0.3, 9.1, 0.27, 2.02, 1.0, 1.12,  92.3),
    (5512,   "SF",   0.15, -0.2, 9.3, 0.40, 5.66, 1.3, 1.23,  11.9),
    (47492,  "SF",   0.14, -0.2, 8.4, 0.14, 0.87, 2.0, 1.06,  89.5),
    (48538,  "SF",   0.19, -0.2, 9.3, 0.56, 4.25, 0.8, 1.30,   6.7),
    (56919,  "Comp", 0.33, -0.2, 9.4, 0.32, 0.25, 6.0, 1.18,  50.1),
    (64878,  "Comp", 0.26, -0.2, 9.4, 0.46, 5.18, 1.6, 1.34,   7.3),
    (65192,  "Comp", 0.22, -0.7, 9.3, 0.45, 2.96, 1.2, 1.33,   5.9),
    (74744,  "Comp", 0.29, -0.6, 9.2, 0.51, 0.47, 2.2, 1.32,   5.6),
    (90179,  "Comp", 0.24,  0.1, 9.4, 0.36, 7.82, 1.9, 1.25,  15.5),
    (106991, "Comp", 0.30, -0.3, 9.2, 0.53, 0.36, 6.0, 1.54,   4.5),
    (109873, "SF",   0.19, -0.4, 8.8, 0.27, 1.12, 1.9, 1.08,  35.8),
    (114208, "SF",   0.12, -0.6, 9.5, 0.79, 1.89, 0.7, 1.34,  17.2),
    (119809, "SF",   0.18,  0.1, 9.2, 0.44, 5.27, 3.5, 0.88,   9.7),
    (119983, "SF",   0.12, -0.2, 9.4, 0.45, 5.53, 1.1, 1.35,   9.8),
    (124169, "SF",   0.12, -0.1, 9.3, 0.23, 2.90, 3.4, 1.12, 105.9),
]

# 4. Forbes et al. (2026, arXiv:2609.00693) Tables 1, 3, 4 (KCWI LSB dwarfs)
# Name, logM*, Re_kpc, n_sersic_assumed, Age_Gyr, tq_Gyr
FORBES26_LSB = [
    ("DFUWS 68",  8.05, 1.30, 1.0, 8.70, 0.5),
    ("DFUWS 258", 7.64, 1.23, 1.0, 9.01, 1.5),
]

# 5. Liu et al. (2020, ApJ 905, 166; arXiv:2010.09008) Tables 1, 3, 4, 5 (N=7 AGN outflow dwarfs)
# Columns: Name, logM*, R50_kpc, logL_OIII, logL_AGN, SFR_max, med_v50, med_W80, max_W80,
#          logM_out, R_out, logMdot_res, logEdot_res, log_cpdot_Lsun, v_esc, f_esc_pct
LIU20_AGN = [
    ("J0100-01", 9.47, 1.2, 40.96, 43.5, 0.6,  -40, 310,  650, 7.3, 3.1, -0.5, 40.8, 9.5, 320, 1.0),
    ("J0811+23", 9.02, 0.6, 39.63, 42.0, 0.01, -40, 140,  220, 4.8, 0.9, -2.5, 37.1, 6.8, 260, 0.1),
    ("J0842+03", 9.34, 1.0, 40.51, 43.1, 0.3, -110, 500,  750, 5.9, 1.6, -1.2, 39.4, 8.6, 300, 6.0),
    ("J0906+56", 9.36, 1.5, 41.15, 43.7, 0.3,  -70, 980, 1250, 5.9, 2.1, -1.5, 39.9, 8.3, 300, 6.0),
    ("J0954+47", 9.12, 2.0, 41.36, 43.9, 0.3,  -60, 730, 1100, 5.8, 1.6, -1.5, 39.6, 8.2, 320, 1.0),
    ("J1005+12", 9.97, 1.0, 40.20, 43.2, 0.1, -140, 730, 1200, 5.2, 0.3, -1.2, 40.1, 9.0, 380, 1.0),
    ("J1009+26", 8.77, 0.7, 40.48, 43.0, 0.1,  -20, 210,  480, 5.5, 0.8, -2.0, 38.2, 7.5, 240, 0.3),
]

# 6. Aravindan et al. (2023, ApJ 950, 33; arXiv:2304.04737) Tables 1-4 (N=10 SF outflow dwarfs, C2)
# Columns: Name, logM*, R50_kpc, logL_OIII, SFR, med_v50, med_W80, max_W80, logM_out, R_out,
#          logMdot_blue, logMdot_rb, logEdot_blue, logEdot_rb, log_cpdot_blue, log_cpdot_rb, v_esc, f_esc_pct
ARAVINDAN23_SF = [
    ("J0838", 9.13, 0.86, 40.63, 0.5,  -5, 397,  625, 5.9, 2.9, -2.3, -2.0, 36.7, 34.0, 7.0, 7.4, 260, 2.0),
    ("J0850", 9.35, 1.10, 40.05, 0.1,  21, 593,  832, 4.4, 1.2, -3.5, -2.5, 35.5, 36.7, 5.8, 6.9, 279, 0.0),
    ("J1014", 8.56, 0.81, 39.82, 0.1,   7, 378,  855, 4.6, 2.7, -1.9, -2.5, 37.3, 36.2, 7.6, 6.7, 213, 0.0),
    ("J1047", 9.59, 1.14, 39.84, 0.2, -28, 651,  830, 2.0, 2.0, -1.8, -2.7, 37.3, 36.2, 7.6, 6.7, 308, 1.0),
    ("J1302", 9.42, 1.50, 40.26, 0.4,  23, 721, 1203, 3.9, 2.5, -4.2, -2.6, 37.2, 37.2, 5.1, 7.0, 288, 1.0),
    ("J1307", 9.10, 1.21, 40.11, 0.3,   9, 385,  385, 5.2, 1.4, -2.7, -2.5, 35.7, 37.3, 6.4, 7.2, 255, 0.0),
    ("J1325", 9.37, 1.00, 39.77, 0.1, -12, 586,  760, 5.3, 1.5, -2.2, -2.8, 35.8, 36.3, 7.1, 6.6, 282, 1.0),
    ("J1415", 9.11, 0.59, 39.70, 0.1,  -4, 488,  641, 5.3, 1.4, -2.5, -3.1, 35.2, 35.3, 6.5, 6.0, 256, 1.0),
    ("J1622", 9.48, 0.96, 40.41, 0.4, -20, 462,  671, 5.8, 2.9, -2.1, -2.3, 37.2, 37.0, 7.4, 7.2, 294, 1.0),
    ("J1717", 9.85, 1.00, 40.26, 0.3,  10, 178,  725, 5.7, 3.0, -2.4, -2.4, 38.0, 37.5, 7.4, 7.2, 337, 0.0),
]

# 7. Dickey et al. (2019, ApJ 884, 180; arXiv:1902.01401) Table tab:bpt (N=27 isolated dwarfs)
# Columns: NSAID, Type, logM*, Ha_EW, Dn4000, BPT_class, d_BPT (None if emission-free)
DICKEY19_BPT = [
    (81964,  "SF", 9.10,  64.7,  1.14, "AGN", 0.34),
    (71202,  "SF", 9.14,  11.89, 1.34, "AGN", 0.30),
    (76069,  "SF", 9.20, 240.0,  1.00, "SF",  0.08),
    (84573,  "SF", 9.20,  39.3,  1.17, "SF",  0.16),
    (112551, "SF", 9.25,  19.8,  1.31, "SF",  0.08),
    (77944,  "SF", 9.30, 136.8,  1.03, "SF",  0.21),
    (66890,  "SF", 9.44, 103.6,  1.08, "SF",  0.14),
    (55500,  "qQ", 8.69,   1.97, 1.35, "AGN", 0.55),
    (89958,  "qQ", 8.99,   5.53, 1.61, "SF",  0.13),
    (67565,  "qQ", 9.12,   1.10, 1.49, "AGN", 0.57),
    (106991, "qQ", 9.18,   4.48, 1.54, "AGN", 0.52),
    (91686,  "qQ", 9.25,   0.82, 1.26, "AGN", 0.89),
    (15814,  "qQ", 9.38,   6.25, 1.99, "SF",  0.19),
    (61814,  "qQ", 9.39,   1.71, 1.45, "AGN", 0.27),
    (78759,  "qQ", 9.44,   1.91, 1.40, "AGN", 0.53),
    (35979,  "qQ", 9.46,   1.98, 1.53, "AGN", 0.59),
    (26085,  "qQ", 9.47,   1.79, 1.53, "AGN", 0.52),
    (122277, "Q",  9.01,   0.97, 1.53, "AGN", 0.45),
    (120659, "Q",  9.29,   0.38, 1.66, "AGN", 1.07),
    (3478,   "Q",  9.31,   0.21, 1.58, "Q",   None),
    (51306,  "Q",  9.32,  -0.05, 1.58, "AGN", 1.07),
    (6831,   "Q",  9.33,   1.89, 1.60, "AGN", 0.77),
    (26385,  "Q",  9.37,   0.98, 2.01, "AGN", 1.21),
    (8762,   "Q",  9.41,   0.95, 1.56, "AGN", 0.57),
    (20626,  "Q",  9.41,   1.53, 1.63, "AGN", 1.19),
    (119887, "Q",  9.43,   1.69, 1.57, "AGN", 0.77),
    (18953,  "Q",  9.46,  -0.08, 1.61, "Q",   None),
]

# 8. Arjona-Galvez, Di Cintio & Grand (2024, A&A 690, A286; arXiv:2402.00929)
# Tables 1-2 + Fig. 6 (SFR_rvir_W350_order.pdf vector coordinates)
# NOTE: no-AGN runs in Arjona-Galvez+ (2024, Sec. 2.2) contain NO black holes.
# Columns: Halo, Run, M200_agn(1e10), R200_agn(kpc), Mstar_agn(1e9), Mbh(1e6),
#          M200_no(1e10), R200_no(kpc), Mstar_no(1e9), Reff_agn, Reff_no,
#          R_SFR_fig6 (<SFR>_AGN/<SFR>_noAGN), Mbh_over_Mstar_fig6
AURIGA24 = [
    ("Au5",  "H0",  27.44, 136.97, 5.70, 13.34, 28.99, 139.51, 6.58, 2.83, 3.86, 0.70262, 0.002141),
    ("Au3",  "H1",  21.50, 126.27, 4.21,  9.37, 22.53, 128.25, 5.89, 1.90, 1.13, 0.65977, 0.002157),
    ("Au1",  "H2",  20.31, 123.91, 2.74,  4.18, 21.08, 125.45, 3.70, 1.34, 2.17, 0.76670, 0.001412),
    ("Au4",  "H3",  28.62, 138.90, 2.89,  2.76, 29.30, 140.00, 3.65, 3.18, 3.55, 0.98675, 0.000796),
    ("Au2",  "H4",  12.41, 105.13, 0.96,  1.97, 12.94, 106.60, 1.88, 1.36, 1.36, 0.64889, 0.001956),
    ("Au0",  "H5",   9.37,  95.73, 0.69,  1.80,  9.63,  96.61, 1.05, 0.76, 0.61, 0.61035, 0.002560),
    ("Au7",  "H6",  13.84, 109.03, 1.13,  1.67, 14.77, 111.41, 1.82, 2.89, 3.22, 0.75338, 0.001301),
    ("Au11", "H7",   7.52,  88.96, 0.64,  1.14,  7.90,  90.43, 0.90, 1.42, 1.26, 0.76882, 0.001694),
    ("Au6",  "H8",   7.78,  90.00, 0.78,  0.88,  7.93,  90.56, 0.86, 1.06, 1.03, 0.90445, 0.001093),
    ("Au10", "H9",   6.54,  84.93, 0.41,  0.41,  6.71,  85.66, 0.50, 1.20, 1.08, 0.81379, 0.000935),
    ("Au8",  "H10",  9.67,  96.74, 0.36,  0.41,  9.84,  97.31, 0.41, 2.02, 2.29, 0.79976, 0.000928),
    ("Au9",  "H11",  8.85,  93.92, 0.24,  0.29,  8.92,  94.19, 0.25, 1.98, 1.91, 0.96688, 0.000671),
]

# 9. Greene, Strader & Ho (2020, ARAA 58, 257; arXiv:1911.09678)
# Supplemental Tables tab:scaleappendix (incl. 4 commented low-mass rows), tab:scalekh1, tab:scalekh2
# Columns: Name, sigma_kms, logM* (None if nodata), M_BH_Msun, HubbleType, is_commented_lowmass
GSH20_APP = [
    ('ESO558-G009', 170.0, None, 17000000.0, 'S', False),
    ('IC4296', 322.1, 11.7, 1300000000.0, 'E', False),
    ('J0437+2456', 110.0, None, 2800000.0, 'S', False),
    ('Mrk1029', 132.0, None, 1900000.0, 'S', False),
    ('NGC0307', 204.2, 10.9, 400000000.0, 'E', False),
    ('NGC0584', 189.0, 10.9, 130000000.0, 'E', False),
    ('NGC1320', 141.0, 10.9, 5500000.0, 'S', False),
    ('NGC1398', 233.9, 11.4, 110000000.0, 'S', False),
    ('NGC1600', 293.0, 11.7, 17000000000.0, 'E', False),
    ('NGC2784', 188.0, 10.7, 100000000.0, 'E', False),
    ('NGC2974', 227.0, 10.9, 170000000.0, 'E', False),
    ('NGC3031', 142.9, 10.8, 65000000.0, 'S', False),
    ('NGC3079', 145.9, 10.8, 2500000.0, 'S', False),
    ('NGC3414', 205.1, 11.0, 250000000.0, 'E', False),
    ('NGC3627', 122.5, 10.9, 8500000.0, 'S', False),
    ('NGC3640', 176.0, 11.1, 77000000.0, 'E', False),
    ('NGC3923', 222.3, 11.3, 2800000000.0, 'E', False),
    ('NGC4151', 156.0, 10.8, 65000000.0, 'S', False),
    ('NGC4281', 227.0, 10.9, 540000000.0, 'E', False),
    ('NGC4339', 95.0, 10.2, 43000000.0, 'E', False),
    ('NGC4371', 142.6, 10.7, 7000000.0, 'S', False),
    ('NGC4434', 98.0, 10.3, 70000000.0, 'E', False),
    ('NGC4501', 157.4, 11.2, 20000000.0, 'S', False),
    ('NGC4552', 251.8, 10.9, 500000000.0, 'E', False),
    ('NGC4570', 170.0, 10.6, 68000000.0, 'E', False),
    ('NGC4578', 107.0, 10.3, 19000000.0, 'E', False),
    ('NGC4621', 224.9, 11.1, 400000000.0, 'E', False),
    ('NGC4699', 181.1, 11.2, 180000000.0, 'S', False),
    ('NGC4762', 134.0, 11.0, 23000000.0, 'S', False),
    ('NGC5018', 209.4, 11.4, 100000000.0, 'E', False),
    ('NGC5419', 367.3, 11.8, 7200000000.0, 'E', False),
    ('NGC5495', 166.0, None, 10000000.0, 'S', False),
    ('NGC5765b', 162.0, None, 44000000.0, 'S', False),
    ('NGC5813', 230.1, 11.4, 710000000.0, 'E', False),
    ('NGC5846', 237.1, 11.3, 1100000000.0, 'E', False),
    ('NGC7049', 245.0, 11.4, 320000000.0, 'E', False),
    ('NGC5102', 42.3, 9.4, 910000.0, 'E', True),
    ('NGC5206', 35.4, 8.9, 630000.0, 'E', True),
    ('NGC0205', 23.3, 8.7, 6800.0, 'E', True),
    ('NGC4395', 20.0, 8.2, 500000.0, 'S', True),
]
GSH20_KH1 = [
    ('M32', 77.0, 9.0, 2400000.0, 'E', False),
    ('NGC1332', 328.0, 11.1, 1500000000.0, 'E', False),
    ('NGC1374', 167.0, 10.6, 590000000.0, 'E', False),
    ('NGC1399', 315.0, 11.4, 880000000.0, 'E', False),
    ('NGC1407', 276.0, 11.6, 4600000000.0, 'E', False),
    ('NGC1550', 270.0, 11.2, 3900000000.0, 'E', False),
    ('NGC3091', 297.0, 11.5, 3700000000.0, 'E', False),
    ('NGC3377', 145.0, 10.5, 180000000.0, 'E', False),
    ('NGC3379', 206.0, 10.8, 420000000.0, 'E', False),
    ('NGC3608', 182.0, 10.9, 460000000.0, 'E', False),
    ('NGC3842', 270.0, 11.6, 9100000000.0, 'E', False),
    ('NGC4291', 242.0, 10.7, 980000000.0, 'E', False),
    ('NGC4374', 296.0, 11.5, 920000000.0, 'E', False),
    ('NGC4472', 300.0, 11.7, 2500000000.0, 'E', False),
    ('NGC4473', 190.0, 10.8, 90000000.0, 'E', False),
    ('M87', 324.0, 11.6, 6200000000.0, 'E', False),
    ('NGC4486B', 185.0, 9.5, 600000000.0, 'E', False),
    ('NGC4649', 380.0, 11.5, 4700000000.0, 'E', False),
    ('NGC4697', 177.0, 10.9, 200000000.0, 'E', False),
    ('NGC4751', 355.0, 11.0, 1700000000.0, 'E', False),
    ('NGC4889', 347.0, 11.9, 21000000000.0, 'E', False),
    ('NGC5077', 222.0, 11.2, 860000000.0, 'E', False),
    ('NGC5328', 333.0, 11.5, 4800000000.0, 'E', False),
    ('NGC5516', 328.0, 11.4, 3700000000.0, 'E', False),
    ('NGC5576', 183.0, 10.9, 270000000.0, 'E', False),
    ('NGC5845', 239.0, 10.4, 490000000.0, 'E', False),
    ('NGC6086', 318.0, 11.5, 3700000000.0, 'E', False),
    ('NGC6861', 389.0, 11.1, 2100000000.0, 'E', False),
    ('NGC7619', 292.0, 11.5, 2300000000.0, 'E', False),
    ('NGC7768', 257.0, 11.6, 1300000000.0, 'E', False),
    ('IC1459', 331.0, 11.5, 2500000000.0, 'E', False),
    ('NGC1316', 226.0, 11.8, 170000000.0, 'E', False),
    ('NGC2960', 166.0, 11.0, 11000000.0, 'E', False),
    ('NGC4382', 182.0, 11.4, 13000000.0, 'E', False),
    ('NGC5128', 150.0, 11.0, 57000000.0, 'E', False),
    ('NGC2778', 175.0, 10.2, 14000000.0, 'E', False),
    ('NGC3607', 229.0, 11.2, 140000000.0, 'E', False),
    ('NGC4261', 315.0, 11.5, 530000000.0, 'E', False),
    ('NGC4459', 167.0, 10.8, 70000000.0, 'E', False),
    ('NGC7052', 266.0, 11.5, 400000000.0, 'E', False),
    ('A1836BCG', 288.0, 11.6, 3700000000.0, 'E', False),
    ('A3565BCG', 322.0, 11.6, 1300000000.0, 'E', False),
]
GSH20_KH2 = [
    ('NGC524', 247.0, 11.2, 870000000.0, 'S0', False),
    ('NGC821', 209.0, 10.9, 160000000.0, 'S0', False),
    ('NGC1023', 205.0, 10.8, 41000000.0, 'S0', False),
    ('NGC1194', 148.0, 10.9, 71000000.0, 'S0', False),
    ('NGC1277', 333.0, 11.1, 17000000000.0, 'S0', False),
    ('NGC2549', 145.0, 10.2, 14000000.0, 'S0', False),
    ('NGC3115', 230.0, 10.9, 900000000.0, 'S0', False),
    ('NGC3245', 205.0, 10.8, 240000000.0, 'S0', False),
    ('NGC3585', 213.0, 11.2, 330000000.0, 'S0', False),
    ('NGC3998', 275.0, 10.6, 840000000.0, 'S0', False),
    ('NGC4026', 180.0, 10.5, 180000000.0, 'S0', False),
    ('NGC4342', 225.0, 10.4, 450000000.0, 'S0', False),
    ('NGC4526', 222.0, 11.1, 450000000.0, 'S0', False),
    ('NGC4564', 162.0, 10.5, 88000000.0, 'S0', False),
    ('NGC7457', 67.0, 10.2, 9000000.0, 'S0', False),
    ('NGC3384', 146.0, 10.7, 11000000.0, 'S0', False),
    ('NGC3945', 192.0, 10.8, 8800000.0, 'S0', False),
    ('NGC3998', 275.0, 10.6, 230000000.0, 'S0', False),
    ('NGC4596', 136.0, 10.7, 77000000.0, 'S0', False),
    ('M31', 169.0, 10.8, 140000000.0, 'S', False),
    ('M81', 143.0, 10.8, 65000000.0, 'S', False),
    ('NGC4258', 115.0, 10.8, 38000000.0, 'S', False),
    ('NGC4594', 240.0, 11.4, 660000000.0, 'S', False),
    ('Circinus', 79.0, 10.3, 1100000.0, 'S', False),
    ('NGC1068', 151.0, 11.3, 8400000.0, 'S', False),
    ('NGC1300', 88.0, 10.9, 76000000.0, 'S', False),
    ('NGC2273', 125.0, 10.8, 8600000.0, 'S', False),
    ('NGC2748', 115.0, 10.5, 44000000.0, 'S', False),
    ('NGC2787', 189.0, 10.1, 41000000.0, 'S', False),
    ('NGC3227', 133.0, 10.9, 21000000.0, 'S', False),
    ('NGC3368', 125.0, 10.8, 7700000.0, 'S', False),
    ('NGC3393', 148.0, 11.0, 16000000.0, 'S', False),
    ('NGC3489', 113.0, 10.5, 5900000.0, 'S', False),
    ('NGC4388', 99.0, 10.5, 7300000.0, 'S', False),
    ('NGC4736', 120.0, 10.6, 6800000.0, 'S', False),
    ('NGC4826', 104.0, 10.8, 1600000.0, 'S', False),
    ('NGC4945', 134.0, 10.6, 1400000.0, 'S', False),
    ('NGC7582', 156.0, 11.0, 55000000.0, 'S', False),
    ('IC2560', 141.0, 10.9, 5000000.0, 'S', False),
    ('UGC3789', 107.0, 10.9, 9600000.0, 'S', False),
    ('NGC4596', 136.0, 10.7, 77000000.0, 'S', False),
]

# Greene+2020 Table tab:limnuclei (13 galactic upper limits used in GSH2020 Sec. 4) + M33 (Gebhardt+2001)
GSH20_LIMS_GAL = [
    ("IC342",   33.0, None,            3.3e5, "S"),
    ("NGC300",  13.0, math.log10(2.0e9),  1.0e5, "S"),
    ("NGC404",  40.0, math.log10(8.5e8),  1.5e5, "E"),
    ("NGC428",  24.0, math.log10(6.3e9),  7.0e4, "S"),
    ("NGC1042", 32.0, math.log10(1.0e10), 3.0e6, "S"),
    ("NGC1493", 25.0, math.log10(4.0e9),  8.0e5, "S"),
    ("NGC2139", 17.0, math.log10(1.3e10), 4.0e5, "S"),
    ("NGC3423", 30.0, math.log10(7.9e9),  7.0e5, "S"),
    ("NGC3621", 43.0, math.log10(1.6e10), 3.0e6, "S"),
    ("NGC4244", 28.0, math.log10(2.0e9),  5.0e5, "S"),
    ("NGC7418", 34.0, math.log10(1.6e10), 9.0e6, "S"),
    ("NGC7424", 16.0, math.log10(4.0e9),  4.0e5, "S"),
    ("NGC7793", 25.0, math.log10(4.0e9),  8.0e5, "S"),
]
M33_LIM = ("M33", 21.0, math.log10(4.8e9), 1500.0, "S")

# Updated low-mass dynamical detections in GSH2020 Table tab:allnuclei (sensitivity check)
GSH20_ALLNUCLEI_LOW = [
    ("NGC205",  40.0, math.log10(9.7e8), 6.8e3, "E"),
    ("NGC5102", 42.3, math.log10(5.9e9), 9.1e5, "E"),
    ("NGC5206", 35.4, math.log10(2.4e9), 6.3e5, "E"),
]
FORNAX_LIM = ("Fornax", 10.0, math.log10(2.0e7), 1.0e5, "E")

# 10. Baldassare et al. (2020, ApJ 898, L3; arXiv:2006.15150) Table 1 (11 intact active + 4 dynamical)
BALDASSARE20 = [
    ("NSA 62996",  "S0",     9.45, 5.80, 66.0, "active"),
    ("NSA 10779",  "dE",     9.30, 5.44, 34.0, "active"),
    ("NSA 125318", "S0",     9.24, 5.00, 41.0, "active"),
    ("NSA 52675",  "S0",     9.29, 6.10, 53.0, "active"),
    ("NSA 15235",  "Spiral", 9.30, 5.29, 42.0, "active"),
    ("NSA 47066",  "Spiral", 9.12, 5.42, 32.0, "active"),
    ("NSA 18913",  "Disk",   8.96, 5.18, 33.0, "active"),
    ("NSA 99052",  "Disk",   9.36, 5.21, 52.0, "active"),
    ("NSA 166155", "Spiral", 9.34, 4.70, 28.0, "active"),
    ("NSA 79874",  "S0",     9.36, 5.46, 28.0, "active"),
    ("Pox 52",     "dE",     9.08, 5.20, 36.0, "active"),
    ("NGC 205",    "dE",     8.99, 3.83, 40.0, "dyn"),
    ("NGC 5206",   "dE",     9.38, 5.80, 35.4, "dyn"),
    ("NGC 5102",   "S0",     9.77, 5.96, 42.3, "dyn"),
    ("M 32",       "dE_str", 9.00, 6.38, 77.0, "dyn_stripped"),
]

# 11. Xiao et al. (2011, ApJ 739, 28; arXiv:1106.6232) Table 1 (N=73 measured sigma_* & M_BH)
XIAO11_TABLE1 = [
    ('SDSS J000111.15$-$100155.5', 0.0493, 76.0, 3.0, 40.11, 6.0),
    ('SDSS J002228.36$-$005830.6', 0.1059, 57.0, 4.0, 41.37, 5.69),
    ('SDSS J004042.10$-$110957.6', 0.0277, 55.0, 3.0, 39.67, 6.13),
    ('SDSS J010712.03+140844.9', 0.0771, 38.0, 4.0, 41.44, 6.03),
    ('SDSS J012055.92$-$084945.4', 0.1246, 53.0, 4.0, 40.82, 6.28),
    ('SDSS J014429.16$-$011047.3', 0.0609, 70.0, 6.0, 40.38, 6.5),
    ('SDSS J015804.75$-$005221.9', 0.0807, 45.0, 3.0, 40.56, 5.9),
    ('SDSS J022849.51$-$090153.7', 0.0724, 63.0, 5.0, 40.39, 5.38),
    ('SDSS J023310.79$-$074813.3', 0.0312, 107.0, 4.0, 39.92, 5.99),
    ('SDSS J024402.24$-$091540.9', 0.122, 76.0, 6.0, 41.47, 6.16),
    ('SDSS J024912.86$-$081525.6', 0.0297, 53.0, 3.0, 40.31, 5.32),
    ('SDSS J032515.59+003408.4', 0.1023, 50.0, 5.0, 41.31, 5.98),
    ('SDSS J032707.32$-$075639.3', 0.1537, 75.0, 6.0, 40.8, 5.74),
    ('SDSS J034745.41+005737.2', 0.1792, 107.0, 11.0, 41.55, 7.58),
    ('SDSS J074836.80+182154.2', 0.0715, 42.0, 4.0, 40.16, 6.08),
    ('SDSS J080629.80+241955.6', 0.0416, 71.0, 5.0, 40.83, 5.95),
    ('SDSS J080907.58+441641.4', 0.0541, 65.0, 3.0, 40.78, 5.94),
    ('SDSS J081550.23+250640.9', 0.0726, 65.0, 2.0, 40.63, 5.55),
    ('SDSS J082325.91+065106.4', 0.0723, 55.0, 7.0, 39.93, 5.7),
    ('SDSS J082347.95+060636.2', 0.1037, 69.0, 9.0, 40.21, 6.06),
    ('SDSS J082443.28+295923.5', 0.0254, 107.0, 3.0, 40.35, 5.33),
    ('SDSS J082912.67+500652.3', 0.0436, 60.0, 2.0, 41.12, 5.76),
    ('SDSS J083346.04+062026.6', 0.1095, 45.0, 4.0, 40.72, 5.42),
    ('SDSS J091032.80+040832.4', 0.0732, 72.0, 12.0, 40.09, 5.14),
    ('SDSS J092700.53+084329.4', 0.1124, 100.0, 10.0, 41.29, 6.26),
    ('SDSS J093147.25+063503.2', 0.0853, 52.0, 9.0, 41.0, 6.29),
    ('SDSS J093147.25+063503.2', 0.0857, 35.0, 6.0, 41.0, 6.22),
    ('SDSS J093829.38+034826.6', 0.1193, 56.0, 7.0, 41.21, 5.84),
    ('SDSS J094057.19+032401.2', 0.0606, 82.0, 3.0, 41.45, 5.95),
    ('SDSS J094529.36+093610.4', 0.0131, 76.0, 2.0, 40.53, 6.22),
    ('SDSS J095151.82+060143.7', 0.0932, 76.0, 6.0, 41.01, 5.58),
    ('SDSS J101108.40+002908.7', 0.1002, 55.0, 5.0, 41.36, 6.18),
    ('SDSS J101627.32$-$000714.5', 0.095, 55.0, 7.0, 41.06, 5.57),
    ('SDSS J102124.87+012720.3', 0.0668, 78.0, 3.0, 40.39, 6.09),
    ('SDSS J102348.44+040553.7', 0.0988, 91.0, 13.0, 40.95, 5.34),
    ('SDSS J103518.74+073406.2', 0.0674, 109.0, 4.0, 41.27, 5.87),
    ('SDSS J105755.66+482502.0', 0.0732, 45.0, 2.0, 40.62, 5.68),
    ('SDSS J110501.97+594103.6', 0.0337, 123.0, 7.0, 40.51, 6.89),
    ('SDSS J111031.61+022043.2', 0.0799, 77.0, 3.0, 41.39, 6.05),
    ('SDSS J111749.17+044315.5', 0.1082, 69.0, 5.0, 41.38, 5.77),
    ('SDSS J112526.51+022039.0', 0.049, 87.0, 5.0, 41.14, 5.96),
    ('SDSS J114339.49$-$024316.3', 0.0937, 97.0, 5.0, 41.18, 6.37),
    ('SDSS J114343.76+550019.3', 0.0272, 31.0, 2.0, 40.39, 5.97),
    ('SDSS J114439.34+025506.5', 0.1018, 47.0, 4.0, 40.51, 5.43),
    ('SDSS J114633.98+100244.9', 0.1245, 62.0, 8.0, 41.54, 5.97),
    ('SDSS J121518.23+014751.1', 0.0713, 81.0, 3.0, 41.08, 5.99),
    ('SDSS J122342.81+581446.1', 0.0146, 45.0, 2.0, 40.3, 6.04),
    ('SDSS J124035.81$-$002919.4', 0.0812, 56.0, 3.0, 41.64, 5.93),
    ('SDSS J125055.28$-$015556.6', 0.0815, 66.0, 4.0, 41.27, 6.8),
    ('SDSS J131310.12+051942.1', 0.0492, 74.0, 3.0, 40.68, 5.32),
    ('SDSS J131310.12+051942.1', 0.0489, 65.0, 3.0, 40.68, 5.41),
    ('SDSS J131651.29+055646.9', 0.0554, 82.0, 3.0, 41.04, 5.95),
    ('SDSS J131659.37+035319.8', 0.0459, 81.0, 7.0, 40.61, 5.66),
    ('SDSS J131926.52+105610.9', 0.0647, 47.0, 3.0, 41.1, 5.86),
    ('SDSS J143450.62+033842.5', 0.0284, 57.0, 3.0, 40.34, 5.65),
    ('SDSS J144052.60$-$023506.2', 0.0448, 73.0, 8.0, 41.21, 5.89),
    ('SDSS J144705.46+003653.2', 0.0953, 64.0, 4.0, 40.96, 6.29),
    ('SDSS J145045.54$-$014752.8', 0.0996, 138.0, 6.0, 41.49, 6.96),
    ('SDSS J150754.38+010816.7', 0.0613, 132.0, 3.0, 40.4, 6.14),
    ('SDSS J155005.95+091035.7', 0.0916, 78.0, 6.0, 41.1, 6.08),
    ('SDSS J161751.98$-$001957.4', 0.0573, 65.0, 6.0, 40.37, 5.68),
    ('SDSS J162403.63$-$005410.3', 0.0468, 94.0, 4.0, 40.64, 6.05),
    ('SDSS J162636.40+350242.0', 0.0342, 52.0, 1.0, 40.76, 5.54),
    ('SDSS J163159.59+243740.2', 0.0436, 66.0, 2.0, 40.84, 5.33),
    ('SDSS J170246.09+602818.9', 0.0692, 81.0, 7.0, 41.25, 6.16),
    ('SDSS J172759.15+542147.0', 0.0997, 67.0, 8.0, 41.27, 5.68),
    ('SDSS J205822.14$-$065004.3', 0.0742, 58.0, 3.0, 41.54, 6.06),
    ('SDSS J215658.30+110343.1', 0.1081, 88.0, 8.0, 42.14, 6.45),
    ('SDSS J221139.16$-$010535.0', 0.0925, 68.0, 7.0, 40.95, 6.31),
    ('SDSS J230649.77+005023.4', 0.061, 65.0, 3.0, 40.55, 6.1),
    ('SDSS J232159.06+000738.8', 0.184, 76.0, 9.0, 41.52, 6.56),
    ('SDSS J233837.10$-$002810.3', 0.0357, 56.0, 2.0, 40.06, 5.92),
    ('SDSS J234807.14$-$091202.6', 0.0779, 80.0, 7.0, 40.76, 6.19),
]

# 12. Savorgnan et al. (2016, ApJ 817, 21; arXiv:1511.07437) Table 1 (N=66 galaxies
#     with kinematic-checked multi-component 3.6 um bulge-disk decompositions)
# Columns: Name, Type, M_BH_1e8, MAG_sph_3p6, MAG_gal_3p6, is_ul_gal, M_sph_1e10
SAVORGNAN16_TABLE1 = [
    ('IC 1459'  , 'E'           , 24.000, -26.15, -26.15, False, 27.00),
    ('IC 2560'  , 'Sp (bar)'    ,  0.044, -22.27, -24.76, False,  1.00),
    ('IC 4296'  , 'E'           , 11.000, -26.35, -26.35, False, 31.00),
    ('M31'      , 'Sp (bar)'    ,  1.400, -22.74, -24.67, False,  1.50),
    ('M49'      , 'E'           , 25.000, -26.54, -26.54, False, 39.00),
    ('M59'      , 'E'           ,  3.900, -25.18, -25.27, False, 14.00),
    ('M64'      , 'Sp'          ,  0.016, -21.54, -24.24, False,  0.64),
    ('M81'      , 'Sp (bar)'    ,  0.740, -23.01, -24.43, False,  1.90),
    ('M84'      , 'E'           ,  9.000, -26.01, -26.01, False, 28.00),
    ('M87'      , 'E'           , 58.000, -26.00, -26.00, False, 26.00),
    ('M89'      , 'E'           ,  4.700, -24.48, -24.74, False,  6.30),
    ('M94'      , 'Sp (bar)'    ,  0.060, -22.08, -23.36, True ,  1.00),
    ('M96'      , 'Sp (bar)'    ,  0.073, -22.15, -24.20, False,  0.97),
    ('M104'     , 'S0/Sp'       ,  6.400, -23.91, -25.21, False,  3.40),
    ('M105'     , 'E'           ,  4.000, -24.29, -24.29, False,  5.60),
    ('M106'     , 'Sp (bar)'    ,  0.390, -21.11, -24.04, False,  0.37),
    ('NGC 0524' , 'S0'          ,  8.300, -23.19, -24.92, False,  2.20),
    ('NGC 0821' , 'E'           ,  0.390, -24.00, -24.26, False,  4.70),
    ('NGC 1023' , 'S0 (bar)'    ,  0.420, -22.82, -24.20, False,  1.50),
    ('NGC 1300' , 'Sp (bar)'    ,  0.730, -22.06, -24.16, False,  0.70),
    ('NGC 1316' , 'merger'      ,  1.500, -24.89, -26.48, False,  9.50),
    ('NGC 1332' , 'E/S0'        , 14.000, -24.89, -24.95, False,  8.20),
    ('NGC 1374' , 'E'           ,  5.800, -23.68, -23.70, False,  3.60),
    ('NGC 1399' , 'E'           ,  4.700, -26.43, -26.46, False, 33.00),
    ('NGC 2273' , 'Sp (bar)'    ,  0.083, -23.00, -24.21, False,  2.00),
    ('NGC 2549' , 'S0 (bar)'    ,  0.140, -21.25, -22.60, False,  0.35),
    ('NGC 2778' , 'S0 (bar)'    ,  0.150, -20.80, -22.44, False,  0.25),
    ('NGC 2787' , 'S0 (bar)'    ,  0.400, -20.11, -22.28, False,  0.12),
    ('NGC 2974' , 'Sp (bar)'    ,  1.700, -22.95, -24.16, False,  1.80),
    ('NGC 3079' , 'Sp (bar)'    ,  0.024, -23.01, -24.45, True ,  2.40),
    ('NGC 3091' , 'E'           , 36.000, -26.28, -26.28, False, 30.00),
    ('NGC 3115' , 'E/S0'        ,  8.800, -24.22, -24.40, False,  4.90),
    ('NGC 3227' , 'Sp (bar)'    ,  0.140, -21.76, -24.26, False,  0.67),
    ('NGC 3245' , 'S0 (bar)'    ,  2.000, -22.43, -23.88, False,  1.00),
    ('NGC 3377' , 'E'           ,  0.770, -23.49, -23.57, False,  4.00),
    ('NGC 3384' , 'S0 (bar)'    ,  0.170, -22.43, -23.74, False,  1.20),
    ('NGC 3393' , 'Sp (bar)'    ,  0.340, -23.48, -25.29, False,  2.80),
    ('NGC 3414' , 'E'           ,  2.400, -24.35, -24.42, False,  6.50),
    ('NGC 3489' , 'S0/Sp (bar)' ,  0.058, -21.13, -23.07, False,  0.42),
    ('NGC 3585' , 'E'           ,  3.100, -25.52, -25.55, False, 18.00),
    ('NGC 3607' , 'E'           ,  1.300, -25.36, -25.45, False, 15.00),
    ('NGC 3608' , 'E'           ,  2.000, -24.50, -24.50, False,  7.80),
    ('NGC 3842' , 'E'           , 97.000, -27.00, -27.04, False, 61.00),
    ('NGC 3998' , 'S0 (bar)'    ,  8.100, -22.32, -23.53, False,  0.78),
    ('NGC 4026' , 'S0 (bar)'    ,  1.800, -21.58, -23.16, False,  0.50),
    ('NGC 4151' , 'Sp (bar)'    ,  0.650, -23.40, -24.44, False,  2.80),
    ('NGC 4261' , 'E'           ,  5.000, -25.72, -25.76, False, 18.00),
    ('NGC 4291' , 'E'           ,  3.300, -24.05, -24.05, False,  3.90),
    ('NGC 4388' , 'Sp (bar)'    ,  0.075, -21.26, -23.50, True ,  0.46),
    ('NGC 4459' , 'S0'          ,  0.680, -23.48, -24.01, False,  2.90),
    ('NGC 4473' , 'E'           ,  1.200, -23.88, -24.11, False,  3.90),
    ('NGC 4564' , 'S0'          ,  0.600, -22.30, -22.99, False,  0.82),
    ('NGC 4596' , 'S0 (bar)'    ,  0.790, -22.73, -24.18, False,  1.60),
    ('NGC 4697' , 'E'           ,  1.800, -24.82, -24.94, False, 10.00),
    ('NGC 4889' , 'E'           ,210.000, -27.54, -27.54, False, 91.00),
    ('NGC 4945' , 'Sp (bar)'    ,  0.014, -20.96, -23.79, True ,  0.36),
    ('NGC 5077' , 'E'           ,  7.400, -25.45, -25.45, False, 15.00),
    ('NGC 5128' , 'merger'      ,  0.450, -23.89, -24.97, False,  5.00),
    ('NGC 5576' , 'E'           ,  1.600, -24.44, -24.44, False,  7.10),
    ('NGC 5845' , 'S0'          ,  2.600, -22.96, -23.10, False,  1.40),
    ('NGC 5846' , 'E'           , 11.000, -25.81, -25.81, False, 22.00),
    ('NGC 6251' , 'E'           ,  5.000, -26.75, -26.75, False, 46.00),
    ('NGC 7052' , 'E'           ,  3.700, -26.32, -26.32, False, 33.00),
    ('NGC 7619' , 'E'           , 25.000, -26.35, -26.41, False, 33.00),
    ('NGC 7768' , 'E'           , 13.000, -26.90, -26.90, False, 57.00),
    ('UGC 03789', 'Sp (bar)'    ,  0.108, -22.77, -24.20, False,  1.90),
]

# 13. Schutte, Reines & Greene (2019, ApJ 887, 245; arXiv:1908.00020) Table tab:masslum
# Columns: ID, logM_inner, logM_outer (None if single-component), B_over_T_mass
SCHUTTE19_DWARF_BT = [
    ("RGG 1",   8.21, 8.93, 0.16),
    ("RGG 9",   8.96, None, 1.00),  # J0906+56
    ("RGG 11",  7.97, 9.03, 0.08),  # J0954+47
    ("RGG 32",  8.14, 8.98, 0.13),
    ("RGG 48",  7.87, 8.73, 0.11),
    ("RGG 119", 7.49, 8.80, 0.05),
    ("RGG 127", 7.75, 8.11, 0.09),
]


# =============================================================================
# HELPER FUNCTIONS (HALO PROFILE, GAS MASS, TOBIT MLE WITH ANALYTIC GRADIENT)
# =============================================================================
def nfw_halo(log_mh):
    mh = 10.0**log_mh
    r200 = (3.0 * mh / (4.0 * np.pi * 200.0 * RHO_CRIT_MSUN_KPC3))**(1.0 / 3.0)
    # Dutton & Maccio (2014) z=0 Planck NFW concentration-mass relation
    c200 = 10.0**(0.905 - 0.101 * np.log10(mh / (1e12 / H_COSMO)))
    rs = r200 / c200
    f_c = np.log(1.0 + c200) - c200 / (1.0 + c200)
    v200 = np.sqrt(G * mh * MSUN / (r200 * KPC)) / 1e5
    vesc0 = v200 * np.sqrt(2.0 * c200 / f_c)
    x_e = 0.02 * c200  # r = 0.02 R200 (~1-2 kpc typical dwarf Reff)
    vesc_re = v200 * np.sqrt(2.0 * (np.log(1.0 + x_e) / x_e) * c200 / f_c)
    x01 = 0.1 * c200
    m01 = mh * (np.log(1.0 + x01) - x01 / (1.0 + x01)) / f_c
    v01 = np.sqrt(G * m01 * MSUN / (0.1 * r200 * KPC)) / 1e5
    x1, x05 = 1.0 / rs, 0.5 / rs
    mdm1 = mh * (np.log(1.0 + x1) - x1 / (1.0 + x1)) / f_c
    mdm05 = mh * (np.log(1.0 + x05) - x05 / (1.0 + x05)) / f_c
    return dict(Mh=mh, R200=r200, c200=c200, Rs=rs, f_c=f_c, V200=v200,
                Vesc0=vesc0, Vesc_Re=vesc_re, V01=v01, Mdm1=mdm1, Mdm05=mdm05)


def shmr_logmh(log_ms, pct="50"):
    arr = {"16": KF25_MH16, "50": KF25_MH50, "84": KF25_MH84}[pct]
    if log_ms <= KF25_LOGMS[-1]:
        return float(np.interp(log_ms, KF25_LOGMS, arr))
    slope = (arr[-1] - arr[-2]) / (KF25_LOGMS[-1] - KF25_LOGMS[-2])
    return float(arr[-1] + slope * (log_ms - KF25_LOGMS[-1]))


def bradford18_mgas(log_ms):
    # Bradford et al. (2018) m_star_m_hi_fit.tex: log10(M_HI) = 9.2 arctan(logM* - 5.3) - 2.7
    # Total cold neutral gas including He: M_gas = 1.4 * M_HI
    log_mhi = 9.2 * np.arctan(log_ms - 5.3) - 2.7
    return 1.4 * (10.0**log_mhi)


def tobit_mle(x, y, is_lim, n_boot=1000, seed=42):
    """Left-censored Tobit MLE with analytic gradient, observed Fisher SE, and bootstrap SE."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    is_lim = np.asarray(is_lim, dtype=bool)

    def fit_one(xx, yy, lm):
        det = ~lm
        r0 = stats.linregress(xx[det], yy[det])
        e0 = max(float(np.std(yy[det] - (r0.intercept + r0.slope * xx[det]))), 0.15)
        if not np.any(lm):
            return np.array([r0.intercept, r0.slope, e0])
        xd, yd = xx[det], yy[det]
        xl, yl = xx[lm], yy[lm]

        def nll_and_grad(th):
            a, b, log_e = th
            e = np.exp(log_e)
            zd = (yd - (a + b * xd)) / e
            zl = (yl - (a + b * xl)) / e
            log_cdf = stats.norm.logcdf(zl)
            nll = float(np.sum(0.5 * zd**2 + log_e + 0.5 * np.log(2.0 * np.pi)) - np.sum(log_cdf))
            mills = np.exp(stats.norm.logpdf(zl) - log_cdf)
            ga = -np.sum(zd) / e + np.sum(mills) / e
            gb = -np.sum(zd * xd) / e + np.sum(mills * xl) / e
            gloge = len(xd) - np.sum(zd**2) + np.sum(mills * zl)
            return nll, np.array([ga, gb, gloge])

        res = optimize.minimize(nll_and_grad, [r0.intercept, r0.slope, np.log(e0)],
                                jac=True, method="BFGS")
        return np.array([res.x[0], res.x[1], np.exp(res.x[2])])

    th = fit_one(x, y, is_lim)

    # Observed Fisher Information via central-difference Hessian of NLL(a, b, e)
    def nll_plain(theta):
        a, b, e = theta
        mu = a + b * x
        val = 0.0
        if np.any(~is_lim):
            val += np.sum(stats.norm.logpdf(y[~is_lim], loc=mu[~is_lim], scale=e))
        if np.any(is_lim):
            val += np.sum(stats.norm.logcdf(y[is_lim], loc=mu[is_lim], scale=e))
        return -float(val)

    h = 1e-4
    H = np.zeros((3, 3))
    f0 = nll_plain(th)
    for i in range(3):
        ei = np.zeros(3); ei[i] = h
        H[i, i] = (nll_plain(th + ei) - 2.0 * f0 + nll_plain(th - ei)) / (h**2)
        for j in range(i + 1, 3):
            ej = np.zeros(3); ej[j] = h
            H[i, j] = H[j, i] = (
                nll_plain(th + ei + ej) - nll_plain(th + ei - ej)
                - nll_plain(th - ei + ej) + nll_plain(th - ei - ej)
            ) / (4.0 * h**2)
    se_fish = np.sqrt(np.diag(np.linalg.inv(H)))

    # Non-parametric bootstrap SEs
    rng = np.random.default_rng(seed)
    n = len(x)
    boots = np.empty((n_boot, 3))
    for k in range(n_boot):
        idx = rng.integers(0, n, n)
        if np.sum(~is_lim[idx]) < 3:
            boots[k] = th
        else:
            boots[k] = fit_one(x[idx], y[idx], is_lim[idx])
    se_boot = np.std(boots, axis=0)
    return th, se_fish, se_boot


def partial_spearman(x, y, z):
    rx = stats.rankdata(x)
    ry = stats.rankdata(y)
    if z.ndim == 1:
        Z = np.column_stack([np.ones(len(x)), stats.rankdata(z)])
    else:
        Z = np.column_stack([np.ones(len(x))] + [stats.rankdata(z[:, j]) for j in range(z.shape[1])])
    ex = rx - Z @ np.linalg.lstsq(Z, rx, rcond=None)[0]
    ey = ry - Z @ np.linalg.lstsq(Z, ry, rcond=None)[0]
    r = float(np.corrcoef(ex, ey)[0, 1])
    dof = len(x) - Z.shape[1] - 1
    t_stat = r * np.sqrt(dof / max(1e-12, 1.0 - r**2))
    pval = float(2.0 * stats.t.sf(abs(t_stat), dof))
    return r, pval


# =============================================================================
# SECTION 1: GATE 1 — GRAVITATIONAL CONFINEMENT vs CGM VIRIALIZATION
#            (WITH FULL THRESHOLD-SENSITIVITY AUDIT FOR REQUEST 1)
# =============================================================================
print("=" * 78)
print("SECTION 1: GATE 1 — OVERCOMING SN-DRIVEN BH STARVATION & THRESHOLD AUDIT")
print("=" * 78)

pdot_mstar_fid = 6.0e-8  # cm s^-2 (Byrne+ 2023 Sec. 4.1.1; Grudic+ 2018, 2020)
sigma_crit = (pdot_mstar_fid / (np.pi * G)) / (MSUN / KPC**2)
sigma_crit_lo = (3.0e-8 / (np.pi * G)) / (MSUN / KPC**2)
sigma_crit_hi = (1.2e-7 / (np.pi * G)) / (MSUN / KPC**2)
log_sc_fid = float(np.log10(sigma_crit))
log_sc_lo = float(np.log10(sigma_crit_lo))
log_sc_hi = float(np.log10(sigma_crit_hi))
vesc_1kpc_crit = np.sqrt(2.0 * np.pi * G * (sigma_crit * MSUN / KPC**2) * KPC) / 1e5
vesc_1kpc_fire = np.sqrt(2.0 * np.pi * G * (10**9.5 * MSUN / KPC**2) * KPC) / 1e5
max_sig_star_1kpc_dwarf = float(np.log10((10.0**9.5) / np.pi))

print(f"Force-balance Sigma_crit = <pdot/m*>/(pi*G) = {sigma_crit:.3e} Msun/kpc^2 "
      f"(log10 = {log_sc_fid:.3f}, +/-0.30 dex band: [{log_sc_lo:.3f}, {log_sc_hi:.3f}])")
print(f"Characteristic v_esc(1 kpc) at Sigma_crit = {vesc_1kpc_crit:.1f} km/s "
      f"(at FIRE-2 empirical 10^9.5 Msun/kpc^2: {vesc_1kpc_fire:.1f} km/s)")
print(f"Hard mathematical ceiling on log10(Sigma_*,1kpc) for logM* <= 9.5: "
      f"log10(10^9.5/pi) = {max_sig_star_1kpc_dwarf:.3f} < {log_sc_fid:.3f}")
assert abs(log_sc_fid - 9.137) < 0.005
assert abs(log_sc_lo - 8.836) < 0.005
assert max_sig_star_1kpc_dwarf < log_sc_fid

# 1A. Inner CGM virialization check (Stern+ 2021 Eq. 14 / Byrne+ 2023 Sec. 2.4) at r = 0.1 R200
print("\n1A. Inner CGM virialization t_cool^(s)/t_ff at r = 0.1 R200 (Stern+ 2021 Eq. 14, z=0, f_gas=0.3):")
tc_ratios_dwarf = []
for lm, lmh_ov in [(7.5, None), (8.0, None), (8.5, None), (9.0, None), (9.5, None), (9.75, None), (10.5, 12.0)]:
    lmh = shmr_logmh(lm, "50") if lmh_ov is None else lmh_ov
    hd = nfw_halo(lmh)
    v100 = hd["V01"] / 100.0
    f_vc = hd["V01"] / hd["V200"]
    tc_03Z = 0.09 * (v100**3.4) * f_vc * (1.0 / 0.3) * (1.0 / 0.3) * np.sqrt(2.0)
    tc_05Z = 0.09 * (v100**3.4) * f_vc * (1.0 / 0.5) * (1.0 / 0.3) * np.sqrt(2.0)
    print(f"  logM*={lm:5.2f} (logMh={lmh:5.2f}, V01={hd['V01']:5.1f} km/s, f_vc={f_vc:.2f}): "
          f"t_cool/t_ff(0.3Z)={tc_03Z:.3f}, (0.5Z)={tc_05Z:.3f}")
    if lm <= 9.5:
        tc_ratios_dwarf.append(tc_05Z)
    elif lm >= 10.5:
        assert tc_03Z > 1.0 and tc_05Z > 1.0
assert max(tc_ratios_dwarf) < 0.70

# 1B. Shin+ (2026) MandelZoom III NSC local Gate-1 confinement
m_nsc_shin = 3.16e6
re_nsc_shin_kpc = 0.005
sig_nsc_shin = (0.5 * m_nsc_shin) / (np.pi * re_nsc_shin_kpc**2)
print(f"\n1B. Shin+ (2026) MandelZoom III NSC: Sigma_NSC,eff = {sig_nsc_shin:.2e} Msun/kpc^2 "
      f"(log10={np.log10(sig_nsc_shin):.2f}) = {sig_nsc_shin/sigma_crit:.1f} x Sigma_crit")
assert sig_nsc_shin / sigma_crit > 14.0

# 1C. Empirical Gate-1 test & full threshold sensitivity scan on Bradford et al. (2018) (N=24)
def compute_bradford_sigmas(rows):
    res = {k: [] for k in ["s1", "t1", "t1g", "s05", "t05", "t05g", "db", "lm"]}
    for r in rows:
        lm, re_kpc, n_ser = r[4], r[6], r[7]
        bn = gammaincinv(2.0 * n_ser, 0.5)
        f1 = gammainc(2.0 * n_ser, bn * (1.0 / re_kpc)**(1.0 / n_ser))
        f05 = gammainc(2.0 * n_ser, bn * (0.5 / re_kpc)**(1.0 / n_ser))
        ms1, ms05 = (10.0**lm) * f1, (10.0**lm) * f05
        hd = nfw_halo(shmr_logmh(lm, "50"))
        mgas_pre = bradford18_mgas(lm)
        rd_g = 2.0 * re_kpc  # extended exponential gas disk
        fg1 = 1.0 - (1.0 + 1.0 / rd_g) * np.exp(-1.0 / rd_g)
        fg05 = 1.0 - (1.0 + 0.5 / rd_g) * np.exp(-0.5 / rd_g)
        res["s1"].append(np.log10(ms1 / np.pi))
        res["t1"].append(np.log10((ms1 + hd["Mdm1"]) / np.pi))
        res["t1g"].append(np.log10((ms1 + hd["Mdm1"] + mgas_pre * fg1) / np.pi))
        res["s05"].append(np.log10(ms05 / (np.pi * 0.25)))
        res["t05"].append(np.log10((ms05 + hd["Mdm05"]) / (np.pi * 0.25)))
        res["t05g"].append(np.log10((ms05 + hd["Mdm05"] + mgas_pre * fg05) / (np.pi * 0.25)))
        res["db"].append(r[2])
        res["lm"].append(lm)
    return {k: np.array(v) for k, v in res.items()}

b_dep = compute_bradford_sigmas(BRADFORD18_DEP)
b_nrm = compute_bradford_sigmas(BRADFORD18_NORM)
d_c_mask = b_dep["db"] >= 0.22
n_c_mask = b_nrm["db"] >= 0.22

print("\n1C. Bradford+ (2018) isolated large-d_BPT dwarfs (N=9 HI-depleted vs N=15 HI-normal):")
print("  Threshold-free rank tests (Mann-Whitney U, mass-matched logM*>=9.2, KS, ROC AUC):")
for k, lbl in [
    ("s1",   "logSig_*(<1 kpc)      "),
    ("t1",   "logSig_tot(<1 kpc)    "),
    ("t1g",  "logSig_tot+gas(<1 kpc)"),
    ("s05",  "logSig_*(<0.5 kpc)    "),
    ("t05",  "logSig_tot(<0.5 kpc)  "),
    ("t05g", "logSig_tot+gas(<0.5kpc)"),
]:
    vd, vn = b_dep[k], b_nrm[k]
    u, pmw = stats.mannwhitneyu(vd, vn, alternative="two-sided")
    _, pmw_m = stats.mannwhitneyu(vd, vn[b_nrm["lm"] >= 9.2], alternative="two-sided")
    ks, pks = stats.ks_2samp(vd, vn)
    auc = u / (len(vd) * len(vn))
    print(f"    {lbl}: dep med={np.median(vd):.2f} [{vd.min():.2f},{vd.max():.2f}] vs "
          f"norm med={np.median(vn):.2f} [{vn.min():.2f},{vn.max():.2f}] | "
          f"MW p={pmw:.5f} (M*>=9.2 p={pmw_m:.5f}), KS D={ks:.3f} (p={pks:.5f}), AUC={auc:.3f}")

print("\n  Explicit Gate-1 threshold tests & sensitivity scan (Fisher exact 2-sided p):")
scan_cuts = [8.45, 8.60, 8.70, 8.84, 8.90, 9.00, 9.14, 9.44]
for k, lbl in [
    ("s1",   "logSig_*(<1 kpc)"),
    ("t1",   "logSig_tot(<1 kpc)"),
    ("t05",  "logSig_tot(<0.5 kpc)"),
    ("t05g", "logSig_tot+gas(<0.5 kpc)"),
]:
    vd, vn = b_dep[k], b_nrm[k]
    print(f"  [{lbl}]")
    for cut in scan_cuts:
        nd, nn = int(np.sum(vd >= cut)), int(np.sum(vn >= cut))
        orr, pf = stats.fisher_exact([[nd, 9 - nd], [nn, 15 - nn]])
        ndc, nnc = int(np.sum(vd[d_c_mask] >= cut)), int(np.sum(vn[n_c_mask] >= cut))
        _, pfc = stats.fisher_exact([[ndc, 8 - ndc], [nnc, 7 - nnc]])
        tag = ""
        if abs(cut - 9.14) < 1e-6:
            tag = " <-- fiducial log Sigma_crit (9.14)"
        elif abs(cut - 8.84) < 1e-6:
            tag = " <-- low end of +/-0.30 dex band (8.84)"
        elif abs(cut - 9.44) < 1e-6:
            tag = " <-- high end of +/-0.30 dex band (9.44)"
        print(f"    cut={cut:4.2f}: All {nd}/9 vs {nn:2d}/15 (p={pf:.5f}, OR={orr:5.1f}) | "
              f"Comp/AGN {ndc}/8 vs {nnc}/7 (p={pfc:.5f}){tag}")

# Verify exact Reviewer Request 1 benchmark counts at 9.14 (and 9.137) and at 8.84 (and 8.836)
assert int(np.sum(b_dep["s1"] >= 9.14)) == 0 and int(np.sum(b_nrm["s1"] >= 9.14)) == 0
assert int(np.sum(b_dep["t05"] >= 9.14)) == 1 and int(np.sum(b_nrm["t05"] >= 9.14)) == 1
assert int(np.sum(b_dep["t05g"] >= 9.14)) == 2 and int(np.sum(b_nrm["t05g"] >= 9.14)) == 3
assert int(np.sum(b_dep["t05"] >= 8.84)) == 7 and int(np.sum(b_nrm["t05"] >= 8.84)) == 3
assert int(np.sum(b_dep["t05g"] >= 8.84)) == 8 and int(np.sum(b_nrm["t05g"] >= 8.84)) == 3
assert stats.fisher_exact([[7, 2], [3, 12]])[1] < 0.011
assert stats.fisher_exact([[8, 1], [3, 12]])[1] < 0.0023
assert stats.mannwhitneyu(b_dep["s1"], b_nrm["s1"], alternative="two-sided")[1] < 0.01
assert stats.mannwhitneyu(b_dep["t05"], b_nrm["t05"], alternative="two-sided")[1] < 0.011

# 1D. Forbes et al. (2026) quiescent LSB dwarfs in low-density environments (DFUWS 68 & 258)
print("\n1D. Forbes+ (2026) quiescent LSB dwarfs in low-density environments (global Gate-1 failure):")
for nm, lm, re_kpc, n_ser, age, tq in FORBES26_LSB:
    bn = gammaincinv(2.0 * n_ser, 0.5)
    f1 = gammainc(2.0 * n_ser, bn * (1.0 / re_kpc)**(1.0 / n_ser))
    f05 = gammainc(2.0 * n_ser, bn * (0.5 / re_kpc)**(1.0 / n_ser))
    hd = nfw_halo(shmr_logmh(lm, "50"))
    ls_star1 = np.log10((10.0**lm) * f1 / np.pi)
    ls_tot1 = np.log10(((10.0**lm) * f1 + hd["Mdm1"]) / np.pi)
    ls_tot05 = np.log10(((10.0**lm) * f05 + hd["Mdm05"]) / (np.pi * 0.25))
    print(f"  {nm:10s}: logM*={lm:.2f}, Re={re_kpc:.2f} kpc -> "
          f"logSig_*1={ls_star1:.2f}, logSig_tot1={ls_tot1:.2f} ({ls_tot1 - log_sc_fid:+.2f} dex vs 9.14), "
          f"logSig_tot05={ls_tot05:.2f} ({ls_tot05 - log_sc_fid:+.2f} dex vs 9.14, {ls_tot05 - log_sc_lo:+.2f} vs 8.84)")
    assert ls_tot1 < log_sc_fid - 1.1 and ls_tot05 < log_sc_lo - 0.75


# =============================================================================
# SECTION 2: GATE 2 — MOMENTUM vs ENERGY CROSSOVER, PREVENTIVE HEATING,
#            CUMULATIVE QUENCHING MASS, GEHA+12 & FEEDBACK VALLEY
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 2: GATE 2 — ENERGETICS, MOMENTUM-ENERGY CROSSOVER & FEEDBACK VALLEY")
print("=" * 78)

# 2A. Compton cooling radius R_C & momentum-vs-energy crossover sigma_cross
print("2A. Compton cooling radius R_C (King & Pounds 2015 Eq. rcool) vs R_inf:")
for mbh, sig in [(1e8, 200.0), (1e6, 50.0), (1e5, 40.0), (1e5, 30.0)]:
    r_inf = (G * mbh * MSUN / (sig * 1e5)**2) / PC
    r_c = 500.0 * (mbh / 1e8)**0.5 * (sig / 200.0)
    print(f"  M_BH={mbh:.0e} Msun, sigma={sig:5.1f} km/s: R_inf={r_inf:5.2f} pc, R_C={r_c:6.2f} pc")

print("\n2B. Generalized energy-vs-momentum crossover sigma_cross = 2*eps_kin*c / (1.5*zeta^3 + 5*zeta):")
for eps_kin, lbl in [
    (0.05,   "Ideal UFO (King & Pounds 2015: 5%)"),
    (0.01,   "FUV multi-phase high (Liu+ 2024: 1%)"),
    (0.005,  "FUV multi-phase moderate (0.5%)"),
    (0.001,  "Warm ionized high (Liu+ 2020: 0.1%)"),
    (1.6e-4, "Warm ionized median (Liu+ 2020: 0.016%)"),
]:
    s_lo = (2.0 * eps_kin * C_LIGHT / (1.5 * 3.5**3 + 5.0 * 3.5)) / 1e5
    s_md = (2.0 * eps_kin * C_LIGHT / (1.5 * 3.0**3 + 5.0 * 3.0)) / 1e5
    s_hi = (2.0 * eps_kin * C_LIGHT / (1.5 * 2.5**3 + 5.0 * 2.5)) / 1e5
    print(f"  {lbl:40s}: sigma_cross = {s_md:6.1f} km/s (zeta in [2.5,3.5]: [{s_lo:5.1f}, {s_hi:6.1f}])")
assert abs((2.0 * 0.05 * C_LIGHT / (1.5 * 27.0 + 15.0)) / 1e5 - 540.17) < 0.5
assert abs((2.0 * 0.01 * C_LIGHT / (1.5 * 27.0 + 15.0)) / 1e5 - 108.03) < 0.2

# 2C. Preventive heating vs ISM unbinding energy ratio
print("\n2C. Virial heating vs ISM gravitational unbinding ratio:")
for lm in [8.0, 8.5, 9.0, 9.5]:
    hd = nfw_halo(shmr_logmh(lm, "50"))
    r0 = (0.5 * hd["Vesc0"]**2) / (0.75 * hd["V200"]**2)
    rre = (0.5 * hd["Vesc_Re"]**2) / (0.75 * hd["V200"]**2)
    print(f"  logM*={lm:.1f}: V200={hd['V200']:5.1f}, Vesc(Re)={hd['Vesc_Re']:5.1f}, Vesc(0)={hd['Vesc0']:5.1f} km/s "
          f"| E_ej(0)/E_heat={r0:.2f}x, E_ej(Re)/E_heat={rre:.2f}x")
    assert 8.9 < r0 < 9.7 and 8.1 < rre < 8.8

# 2D. Cumulative quenching BH mass Delta M_BH,quench(M*) & parameter uncertainty grid
def delta_mbh_quench(lm, eps_eff, eta_rad=0.10, mode="ej0", shmr="50"):
    hd = nfw_halo(shmr_logmh(lm, shmr))
    mgas = bradford18_mgas(lm)
    if mode == "ej0":
        E = 0.5 * mgas * MSUN * (hd["Vesc0"] * 1e5)**2
    elif mode == "ejRe":
        E = 0.5 * mgas * MSUN * (hd["Vesc_Re"] * 1e5)**2
    elif mode == "heat":
        E = 0.75 * mgas * MSUN * (hd["V200"] * 1e5)**2
    else:
        raise ValueError(mode)
    return float(np.log10(((1.0 - eta_rad) / (eta_rad * eps_eff)) * E / (MSUN * C_LIGHT**2)))


def find_upper_crossing(eps_eff, eta_rad=0.10, mode="ej0", shmr="50", rel="GSH_E"):
    def diff(lm):
        ldm = delta_mbh_quench(lm, eps_eff, eta_rad, mode, shmr)
        if rel == "GSH_E":
            mbh = 7.89 + 1.33 * (lm - np.log10(3e10))
        elif rel == "GSH_L":
            mbh = 6.70 + 1.61 * (lm - np.log10(3e10))
        else:
            raise ValueError(rel)
        return mbh - ldm

    grid = np.linspace(8.0, 11.4, 341)
    vals = [diff(x) for x in grid]
    if min(vals) > 0.0:
        return None, None
    for i in range(len(grid) - 1):
        if vals[i] <= 0.0 < vals[i + 1]:
            r = float(optimize.brentq(diff, grid[i], grid[i + 1]))
            return r, delta_mbh_quench(r, eps_eff, eta_rad, mode, shmr)
    return np.nan, np.nan


print("\n2D. Upper-branch crossing logM*_cross where M_BH(M*) = Delta M_BH,quench(M*):")
for mode in ["ej0", "ejRe", "heat"]:
    for eps_eff in [0.005, 0.01, 0.014, 0.02]:
        r50, m50 = find_upper_crossing(eps_eff, 0.10, mode, "50", "GSH_E")
        r16, _ = find_upper_crossing(eps_eff, 0.10, mode, "16", "GSH_E")
        r84, _ = find_upper_crossing(eps_eff, 0.10, mode, "84", "GSH_E")
        if r50 is None:
            print(f"  mode={mode:4s}, GSH_E, eps_eff={eps_eff:5.3f}, eta=0.10: ALWAYS above threshold (all M*>=8.0)")
        else:
            print(f"  mode={mode:4s}, GSH_E, eps_eff={eps_eff:5.3f}, eta=0.10: "
                  f"logM*_cross={r50:.2f} [SHMR 16-84: {r16:.2f}, {r84:.2f}], logM_BH={m50:.2f}")

r_fid, m_fid = find_upper_crossing(0.01, 0.10, "ej0", "50", "GSH_E")
assert abs(r_fid - 8.99) < 0.02 and abs(m_fid - 5.91) < 0.02

print("  Sensitivity to eta_rad in [0.057, 0.20] (ej0, eps_eff=0.01, GSH_E):")
for eta in [0.057, 0.10, 0.20]:
    rx, mx = find_upper_crossing(0.01, eta, "ej0", "50", "GSH_E")
    if rx is None:
        print(f"    eta={eta:.3f}: ALWAYS above threshold across [8.0, 11.4]")
    else:
        print(f"    eta={eta:.3f}: logM*_cross={rx:.2f}, logM_BH={mx:.2f}")

r_l01, m_l01 = find_upper_crossing(0.01, 0.10, "ej0", "50", "GSH_L")
r_l05, m_l05 = find_upper_crossing(0.05, 0.10, "ej0", "50", "GSH_L")
print(f"  Late-type (GSH_L, ej0, eta=0.10): eps=1% -> logM*_cross={r_l01:.2f}; eps=5% -> logM*_cross={r_l05:.2f}")
assert r_l01 > 10.5 and r_l05 > 10.0

# 2E. Generalized Dashyan+ (2018) Eq. (mbhcrit) at logM*=9.0 (logMh=10.95)
lmh_9 = shmr_logmh(9.0, "50")
d18_5pct = 2.8 + 1.1 * (lmh_9 - 9.0) + np.log10(0.10 / 0.1)
d18_1pct = d18_5pct + np.log10(0.05 / 0.01)
d18_01pct = d18_5pct + np.log10(0.05 / 0.001)
print(f"\n2E. Dashyan+ (2018) M_BH,crit generalized at logM*=9.0 (eps_w=0.10, lam=0.1): "
      f"5% UFO -> {d18_5pct:.2f}, 1% FUV -> {d18_1pct:.2f}, 0.1% opt -> {d18_01pct:.2f}")

# 2F. Feedback Valley & Geha+ (2012) isolated quenched fraction
print("\n2F. Feedback Valley (E_SN/E_ISM vs M_BH/Delta_M_BH_quench at eps_eff=1%):")
valley_sn, valley_agn = [], []
for lm in [7.0, 7.5, 8.0, 8.25, 8.5, 8.75, 9.0, 9.25, 9.5, 9.75]:
    hd = nfw_halo(shmr_logmh(lm, "50"))
    mgas = bradford18_mgas(lm)
    e_ism = 0.5 * mgas * MSUN * (hd["Vesc0"] * 1e5)**2
    e_sn_10 = 0.10 * (1e51 / 100.0) * (10.0**lm)
    dm1 = delta_mbh_quench(lm, 0.01, 0.10, "ej0", "50")
    gsh_e = 7.89 + 1.33 * (lm - np.log10(3e10))
    gsh_l = 6.70 + 1.61 * (lm - np.log10(3e10))
    r_sn = e_sn_10 / e_ism
    r_ag_e = 10.0**(gsh_e - dm1)
    r_ag_l = 10.0**(gsh_l - dm1)
    print(f"  logM*={lm:4.2f} (V200={hd['V200']:4.1f}, Vesc0={hd['Vesc0']:5.1f}): "
          f"E_SN(10%)/E_ISM={r_sn:5.2f} | Mbh_E/dMbh(1%)={r_ag_e:5.2f} | Mbh_L/dMbh(1%)={r_ag_l:5.3f}")
    if 8.0 <= lm <= 8.75:
        valley_sn.append(r_sn)
        valley_agn.append(r_ag_e)
assert max(valley_sn) < 0.80 and max(valley_agn) < 0.85

sig_tot_g2 = np.sqrt(0.65**2 + 0.33**2)
print("\n2G. Geha+ (2012) Table 1 isolated f_q vs constant-f_G1=0.05:")
for lm, nq, nt, fq, sfq in GEHA12_TABLE1[:8]:
    dm002 = delta_mbh_quench(lm, 0.002, 0.10, "ej0", "50")
    gsh_e = 7.89 + 1.33 * (lm - np.log10(3e10))
    p_const = 0.05 * stats.norm.sf((dm002 - gsh_e) / sig_tot_g2)
    print(f"  logM*={lm:4.1f}: Geha12={100*fq:5.2f}+/-{100*sfq:4.2f}% ({nq:3d}/{nt:4d}) "
          f"| const f_G1=0.05 (eps=0.2%)={100*p_const:5.2f}%")
n_below_9 = sum(r[2] for r in GEHA12_TABLE1 if r[0] < 9.0)
nq_below_9 = sum(r[1] for r in GEHA12_TABLE1 if r[0] < 9.0)
gehrels_1sig = 1.841 / n_below_9
print(f"  Geha12 sum(logM* < 9.0): {nq_below_9}/{n_below_9}, 1-sigma upper limit = {100*gehrels_1sig:.3f}%")
assert nq_below_9 == 0 and n_below_9 == 2959


# =============================================================================
# SECTION 3: MATCHED IFU OUTFLOW ENERGETICS & MULTI-PHASE ACCOUNTING
#            (ARAVINDAN+ 2023 ATTRIBUTION + L_SN NORMALIZATION & RANK TESTS)
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 3: MATCHED IFU OUTFLOWS (LIU+2020 AGN vs ARAVINDAN+2023 SF) + FUV/JWST")
print("=" * 78)

L_SN_PER_SFR = 7.0e41  # erg s^-1 / (Msun yr^-1) (Liu+ 2020 Sec. 6.3, alpha_SN=0.02; 1e51 erg/100 Msun -> 3.17e41)
L_SN_CANON_100 = (1e51 / 100.0) / YR  # 3.1688e41 erg s^-1 / (Msun yr^-1) (Sec. 2.3 yield)
# Aravindan+ (2023) Table 3 C1 log(Edot) [Blue, R+B] for C1+C2 robustness check
ARAVINDAN23_C1_EDOT_B  = np.array([37.0, 36.2, 37.3, 33.2, 35.5, 34.6, 34.1, 34.1, 36.7, 37.0])
ARAVINDAN23_C1_EDOT_RB = np.array([37.0, 37.03, 36.2, 35.8, 37.1, 36.8, 35.0, 35.9, 36.5, 37.4])
agn_lm = np.array([x[1] for x in LIU20_AGN])
agn_lagn = np.array([10.0**x[4] for x in LIU20_AGN])
agn_sfr = np.array([x[5] for x in LIU20_AGN])
agn_v50 = np.array([x[6] for x in LIU20_AGN])
agn_w80 = np.array([x[7] for x in LIU20_AGN])
agn_rout = np.array([x[10] for x in LIU20_AGN])
agn_logmdot = np.array([x[11] for x in LIU20_AGN])
agn_logedot = np.array([x[12] for x in LIU20_AGN])
agn_logpdot = np.array([x[13] for x in LIU20_AGN])
agn_edot = 10.0**agn_logedot
agn_fesc = np.array([x[15] for x in LIU20_AGN])

sf_lm = np.array([x[1] for x in ARAVINDAN23_SF])
sf_sfr = np.array([x[4] for x in ARAVINDAN23_SF])
sf_v50 = np.array([x[5] for x in ARAVINDAN23_SF])
sf_w80 = np.array([x[6] for x in ARAVINDAN23_SF])
sf_rout = np.array([x[9] for x in ARAVINDAN23_SF])
sf_logmdot_b = np.array([x[10] for x in ARAVINDAN23_SF])
sf_logmdot_rb = np.array([x[11] for x in ARAVINDAN23_SF])
sf_logedot_b = np.array([x[12] for x in ARAVINDAN23_SF])
sf_logedot_rb = np.array([x[13] for x in ARAVINDAN23_SF])
sf_logpdot_b = np.array([x[14] for x in ARAVINDAN23_SF])
sf_logpdot_rb = np.array([x[15] for x in ARAVINDAN23_SF])
sf_edot_b = 10.0**sf_logedot_b
sf_edot_rb = 10.0**sf_logedot_rb
sf_fesc = np.array([x[17] for x in ARAVINDAN23_SF])

agn_eps_kin = agn_edot / agn_lagn
agn_log_sn = np.log10(agn_edot / (L_SN_PER_SFR * agn_sfr))
agn_log_sn_3x = agn_log_sn - np.log10(3.0)  # Ho (2005) 1/3 [OII] sensitivity (100% [OII] to SF)
sf_log_sn_b = np.log10(sf_edot_b / (L_SN_PER_SFR * sf_sfr))
sf_log_sn_rb = np.log10(sf_edot_rb / (L_SN_PER_SFR * sf_sfr))
agn_log_eta = agn_logmdot - np.log10(agn_sfr)
sf_log_eta_b = sf_logmdot_b - np.log10(sf_sfr)
sf_log_eta_rb = sf_logmdot_rb - np.log10(sf_sfr)


def exact_rank_perm_p(a, b):
    """Exact two-sided and one-sided rank-sum permutation p-values (handles internal ties)."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    na, nb = len(a), len(b)
    ranks = stats.rankdata(np.concatenate([a, b]))
    obs = float(np.sum(ranks[:na]))
    mean_r = na * (na + nb + 1) / 2.0
    tot = math.comb(na + nb, na)
    ge_count = 0
    two_count = 0
    abs_obs = abs(obs - mean_r) - 1e-12
    for comb in itertools.combinations(ranks, na):
        s = sum(comb)
        if s >= obs - 1e-12:
            ge_count += 1
        if abs(s - mean_r) >= abs_obs:
            two_count += 1
    return ge_count / tot, two_count / tot


print("3A. Formal non-parametric rank/permutation tests on quantities compared by Aravindan+ (2023):")
for lbl, a, b in [
    ("logM* (mass match)",     agn_lm,      sf_lm),
    ("v_50 (km/s)",            agn_v50,     sf_v50),
    ("W_80 (km/s)",            agn_w80,     sf_w80),
    ("R_out (kpc)",            agn_rout,    sf_rout),
    ("f_esc (%)",              agn_fesc,    sf_fesc),
    ("log(Mdot) Blue",         agn_logmdot, sf_logmdot_b),
    ("log(Mdot) R+B",          agn_logmdot, sf_logmdot_rb),
    ("log(cpdot/Lsun) Blue",   agn_logpdot, sf_logpdot_b),
    ("log(cpdot/Lsun) R+B",    agn_logpdot, sf_logpdot_rb),
    ("log(Edot) Blue",         agn_logedot, sf_logedot_b),
    ("log(Edot) R+B",          agn_logedot, sf_logedot_rb),
]:
    u_val, p_mw = stats.mannwhitneyu(a, b, alternative="two-sided")
    _, p_ex2 = exact_rank_perm_p(a, b)
    print(f"  {lbl:22s}: AGN med={np.median(a):+6.2f} [{a.min():+.2f},{a.max():+.2f}] vs "
          f"SF med={np.median(b):+6.2f} [{b.min():+.2f},{b.max():+.2f}] | "
          f"diff={np.median(a)-np.median(b):+6.2f} | U={u_val:4.1f}/70 | MW p={p_mw:.5f}, exact 2-sided p={p_ex2:.5f}")

n_sf_above_j0811 = int(np.sum(sf_logedot_b > agn_logedot.min()))
print(f"  Raw-rate overlap note: faint AGN J0811+23 (logEdot={agn_logedot.min():.1f}) sits below "
      f"{n_sf_above_j0811}/10 Blue SF dwarfs (raw U=65.0/70).")

print("\n3B. L_SN-normalized warm-ionized coupling log(Edot_ion/L_SN) and mass loading log(Mdot/SFR):")
u_lm, p_lm = stats.mannwhitneyu(agn_lm, sf_lm, alternative="two-sided")
u_v50, p_v50 = stats.mannwhitneyu(agn_v50, sf_v50, alternative="two-sided")
u_fesc, p_fesc = stats.mannwhitneyu(agn_fesc, sf_fesc, alternative="two-sided")
u_edot_b, p_edot_b = stats.mannwhitneyu(agn_logedot, sf_logedot_b, alternative="two-sided")
u_sn_b, p_sn_b = stats.mannwhitneyu(agn_log_sn, sf_log_sn_b, alternative="two-sided")
u_sn_rb, p_sn_rb = stats.mannwhitneyu(agn_log_sn, sf_log_sn_rb, alternative="two-sided")
p_sn_b_1s, p_sn_b_2s = exact_rank_perm_p(agn_log_sn, sf_log_sn_b)
p_sn_rb_1s, p_sn_rb_2s = exact_rank_perm_p(agn_log_sn, sf_log_sn_rb)
p_perm_exact_1sided = 1.0 / math.comb(17, 7)

gap_b = float(np.median(agn_log_sn) - np.median(sf_log_sn_b))
gap_rb = float(np.median(agn_log_sn) - np.median(sf_log_sn_rb))
mingap_b = float(agn_log_sn.min() - sf_log_sn_b.max())
mingap_rb = float(agn_log_sn.min() - sf_log_sn_rb.max())
print(f"  log(Edot_ion/L_SN) Blue: AGN lower-lim med={np.median(agn_log_sn):.2f} [{agn_log_sn.min():.2f},{agn_log_sn.max():.2f}] "
      f"vs SF med={np.median(sf_log_sn_b):.2f} [{sf_log_sn_b.min():.2f},{sf_log_sn_b.max():.2f}]")
print(f"    Gap = {gap_b:+.2f} dex ({10**gap_b:.0f}x), min gap = {mingap_b:+.2f} dex; "
      f"ZERO OVERLAP (U={u_sn_b:.0f}/70, exact 1-sided p={p_sn_b_1s:.2e}, exact 2-sided p={p_sn_b_2s:.2e}, MW asymp p={p_sn_b:.5f})")
print(f"  log(Edot_ion/L_SN) R+B : AGN med={np.median(agn_log_sn):.2f} vs SF med={np.median(sf_log_sn_rb):.2f} "
      f"[{sf_log_sn_rb.min():.2f},{sf_log_sn_rb.max():.2f}] | Gap = {gap_rb:+.2f} dex ({10**gap_rb:.0f}x), min gap = {mingap_rb:+.2f} dex; "
      f"U={u_sn_rb:.0f}/70, exact 2-sided p={p_sn_rb_2s:.2e}, MW p={p_sn_rb:.5f}")

# Robustness checks on L_SN normalization
u_sn_3x, _ = stats.mannwhitneyu(agn_log_sn_3x, sf_log_sn_b, alternative="two-sided")
mingap_3x_b = float(agn_log_sn_3x.min() - sf_log_sn_b.max())
mingap_3x_rb = float(agn_log_sn_3x.min() - sf_log_sn_rb.max())
gap_3x_b = float(np.median(agn_log_sn_3x) - np.median(sf_log_sn_b))
print(f"  Robustness (1) 3x Ho-2005 SFR sensitivity (100% [OII] to SF in AGN):")
print(f"    Gap = {gap_3x_b:+.2f} dex ({10**gap_3x_b:.0f}x), min gap = {mingap_3x_b:+.2f} dex (Blue) / {mingap_3x_rb:+.2f} dex (R+B), U={u_sn_3x:.0f}/70 (still ZERO OVERLAP)")

u_no2_b, _ = stats.mannwhitneyu(agn_log_sn, sf_log_sn_b[2:], alternative="two-sided")
p_no2_1s, p_no2_2s = exact_rank_perm_p(agn_log_sn, sf_log_sn_b[2:])
print(f"  Robustness (2) Excl. J0838 & J0850 (N=8 pure SF): U={u_no2_b:.0f}/56, "
      f"exact 1-sided p={p_no2_1s:.2e}, exact 2-sided p={p_no2_2s:.2e}")

# Robustness (3): Sum BOTH C1+C2 components for Aravindan+23 SF dwarfs vs single primary component in Liu+20
sf_log_sn_c12_b = np.log10((10.0**ARAVINDAN23_C1_EDOT_B + sf_edot_b) / (L_SN_PER_SFR * sf_sfr))
sf_log_sn_c12_rb = np.log10((10.0**ARAVINDAN23_C1_EDOT_RB + sf_edot_rb) / (L_SN_PER_SFR * sf_sfr))
u_c12_b, _ = stats.mannwhitneyu(agn_log_sn, sf_log_sn_c12_b, alternative="two-sided")
u_c12_rb, _ = stats.mannwhitneyu(agn_log_sn, sf_log_sn_c12_rb, alternative="two-sided")
mingap_c12_b = float(agn_log_sn.min() - sf_log_sn_c12_b.max())
mingap_c12_rb = float(agn_log_sn.min() - sf_log_sn_c12_rb.max())
gap_c12_b = float(np.median(agn_log_sn) - np.median(sf_log_sn_c12_b))
print(f"  Robustness (3) Summing SF C1+C2 vs AGN primary component: Gap={gap_c12_b:+.2f} dex, "
      f"min gap={mingap_c12_b:+.2f} (Blue) / {mingap_c12_rb:+.2f} (R+B), U={u_c12_b:.0f}/70 & {u_c12_rb:.0f}/70 (still ZERO OVERLAP)")

# Normalization invariance check: Liu+20 (7.0e41, alpha_SN=0.02) vs canonical 1e51 erg / 100 Msun (3.17e41)
sn_norm_shift = float(np.log10(L_SN_PER_SFR / L_SN_CANON_100))
sf_log_sn_b_canon = sf_log_sn_b + sn_norm_shift
sf_log_sn_rb_canon = sf_log_sn_rb + sn_norm_shift
print(f"  L_SN normalization check: 1e51 erg/100 Msun = {L_SN_CANON_100:.2e} erg/s/(Msun/yr) "
      f"(shift={sn_norm_shift:+.2f} dex -> abs SF coupling {np.median(sf_log_sn_b_canon):.2f} Blue / {np.median(sf_log_sn_rb_canon):.2f} R+B; "
      f"AGN/SF gap & U=70/70 strictly invariant)")

u_eta_b, p_eta_b = stats.mannwhitneyu(agn_log_eta, sf_log_eta_b, alternative="two-sided")
u_eta_rb, p_eta_rb = stats.mannwhitneyu(agn_log_eta, sf_log_eta_rb, alternative="two-sided")
_, p_eta_b_ex2 = exact_rank_perm_p(agn_log_eta, sf_log_eta_b)
_, p_eta_rb_ex2 = exact_rank_perm_p(agn_log_eta, sf_log_eta_rb)
print(f"  Mass loading log(Mdot/SFR): AGN lower-lim med={np.median(agn_log_eta):.2f} vs "
      f"SF Blue med={np.median(sf_log_eta_b):.2f} (diff={np.median(agn_log_eta)-np.median(sf_log_eta_b):+.2f}, U={u_eta_b:.0f}/70, exact p={p_eta_b_ex2:.5f}) | "
      f"SF R+B med={np.median(sf_log_eta_rb):.2f} (diff={np.median(agn_log_eta)-np.median(sf_log_eta_rb):+.2f}, U={u_eta_rb:.0f}/70, exact p={p_eta_rb_ex2:.5f})")

print(f"  AGN optical warm-ionized eps_kin range: [{agn_eps_kin.min():.2e}, {agn_eps_kin.max():.2e}], med={np.median(agn_eps_kin):.2e}")
t_clear_opt_gyr = np.array([bradford18_mgas(x[1]) / (10.0**x[11]) / 1e9 for x in LIU20_AGN])
print(f"  Optical-only ISM clearing times t_clear = M_gas/Mdot_ion: [{t_clear_opt_gyr.min():.1f}, {t_clear_opt_gyr.max():.0f}] Gyr "
      f"(med={np.median(t_clear_opt_gyr):.0f} Gyr)")
assert u_sn_b == 70.0 and u_sn_rb == 70.0 and u_sn_3x == 70.0 and u_no2_b == 56.0
assert u_c12_b == 70.0 and u_c12_rb == 70.0 and mingap_c12_b > 0.45 and abs(sn_norm_shift - 0.344) < 0.01
assert abs(p_sn_b_1s - p_perm_exact_1sided) < 1e-12 and abs(p_sn_b_2s - 2.0 * p_perm_exact_1sided) < 1e-12
assert n_sf_above_j0811 == 5 and u_edot_b == 65.0 and p_lm > 0.5 and p_fesc > 0.1

print("\n3C. Multi-phase energetics in J0954+47 (logM*=9.12, logL_OIII_bol=43.9, logL_FUV_bol=42.8):")
L_o3, L_fuv = 10.0**43.9, 10.0**42.8
mgas_954 = bradford18_mgas(9.12)
for ph, lmd, led, lp_dyn in [
    ("Optical [OIII]/Hb C3 (Liu+20, 1.6 kpc)",  -1.50, 39.60, np.log10(10**8.20 * LSUN / C_LIGHT)),
    ("JWST [Si VI] C2 (Aravindan+25, 0.10 kpc)", -1.81, 38.70, np.log10(10**7.99 * LSUN / C_LIGHT)),
    ("HST/COS FUV entire (Liu+24, 0.49 kpc)",   -0.10, 40.60, 33.20),
    ("HST/COS FUV high-v (Liu+24, 0.52 kpc)",   -0.30, 40.90, 33.20),
]:
    eps_fuv = (10.0**led) / L_fuv
    mom_fuv = (10.0**lp_dyn) / (L_fuv / C_LIGHT)
    mom_o3 = (10.0**lp_dyn) / (L_o3 / C_LIGHT)
    tc_gyr = mgas_954 / (10.0**lmd) / 1e9
    print(f"  {ph:42s}: eps_FUV={eps_fuv:.4f}, pdot/(L_FUV/c)={mom_fuv:5.2f} "
          f"(L_OIII: {mom_o3:.2f}), t_clear={tc_gyr:5.1f} Gyr")
mom_boost_fuv = (10.0**33.20) / (L_fuv / C_LIGHT)
assert abs(mom_boost_fuv - 7.53) < 0.05
assert abs((10.0**-0.10) / (10.0**-1.50) - 25.12) < 0.1


# =============================================================================
# SECTION 4: DICKEY ET AL. (2019) BPT STAR-FORMATION DILUTION TEST
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 4: DICKEY ET AL. (2019) BPT INCIDENCE & SF-DILUTION PARTIAL CORRELATIONS")
print("=" * 78)

or_d_all, p_d_all = stats.fisher_exact([[16, 4], [2, 5]])
or_d_em, p_d_em = stats.fisher_exact([[16, 2], [2, 5]])
d_det = [x for x in DICKEY19_BPT if x[6] is not None]
dm = np.array([x[2] for x in d_det])
dha = np.array([x[3] for x in d_det])
ddn = np.array([x[4] for x in d_det])
ddb = np.array([x[6] for x in d_det])

r_raw, p_raw = stats.spearmanr(ddn, ddb)
r_ha_raw, p_ha_raw = stats.spearmanr(dha, ddb)
r_dn_m, p_dn_m = partial_spearman(ddn, ddb, dm)
r_dn_ha, p_dn_ha = partial_spearman(ddn, ddb, dha)
r_ha_dn, p_ha_dn = partial_spearman(dha, ddb, ddn)
r_dn_mha, p_dn_mha = partial_spearman(ddn, ddb, np.column_stack([dm, dha]))

q_mask = np.array([x[1] in ("Q", "qQ") for x in d_det])
r_qq_dn, p_qq_dn = stats.spearmanr(ddn[q_mask], ddb[q_mask])
r_qq_ha, p_qq_ha = stats.spearmanr(dha[q_mask], ddb[q_mask])
r_qq_part, p_qq_part = partial_spearman(ddn[q_mask], ddb[q_mask], dha[q_mask])

print(f"Fisher exact Q+qQ vs SF AGN-like: 16/20 vs 2/7 -> OR={or_d_all:.2f}, p={p_d_all:.5f} "
      f"(emission-detected 16/18 vs 2/7 -> OR={or_d_em:.2f}, p={p_d_em:.5f})")
print(f"Raw Spearman (N=25):      rho(Dn4000, d_BPT) = {r_raw:+.3f} (p={p_raw:.5f}); "
      f"rho(Ha_EW, d_BPT) = {r_ha_raw:+.3f} (p={p_ha_raw:.2e})")
print(f"Partial Spearman (N=25):  rho(Dn4000, d_BPT | logM*)        = {r_dn_m:+.3f} (p={p_dn_m:.5f})")
print(f"                          rho(Dn4000, d_BPT | Ha_EW)        = {r_dn_ha:+.3f} (p={p_dn_ha:.5f})")
print(f"                          rho(Dn4000, d_BPT | logM*, Ha_EW) = {r_dn_mha:+.3f} (p={p_dn_mha:.5f})")
print(f"                          rho(Ha_EW,  d_BPT | Dn4000)       = {r_ha_dn:+.3f} (p={p_ha_dn:.5f})")
print(f"Within Q+qQ only (N=18):  rho(Dn4000, d_BPT)={r_qq_dn:+.3f} (p={p_qq_dn:.4f}), "
      f"rho(Ha_EW, d_BPT)={r_qq_ha:+.3f} (p={p_qq_ha:.4f}), partial |Ha_EW={r_qq_part:+.3f} (p={p_qq_part:.4f})")
assert p_d_all < 0.03 and p_dn_ha > 0.35 and abs(r_ha_dn) > 0.65 and p_ha_dn < 0.001


# =============================================================================
# SECTION 5: AURIGA PAIRED SIMULATIONS (ARJONA-GALVEZ+ 2024) — REQUESTS 2 & 3
#            HOST STELLAR SUPPRESSION (NO-BH CONTROL) & DIRECT FIG. 6 AUDIT
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 5: AURIGA PAIRED DWARFS (N=12) — HOST M* SUPPRESSION & FIG. 6 AUDIT")
print("=" * 78)

ms_a = np.array([x[4] * 1e9 for x in AURIGA24])
mbh_a = np.array([x[5] * 1e6 for x in AURIGA24])
m200_n = np.array([x[6] * 1e10 for x in AURIGA24])
r200_n = np.array([x[7] for x in AURIGA24])
ms_n = np.array([x[8] * 1e9 for x in AURIGA24])
r_sfr = np.array([x[11] for x in AURIGA24])
rat_fig6 = np.array([x[12] for x in AURIGA24])

mseed_au = 1e5 / H_COSMO
e_agn_au = 0.07 * 0.20 * (mbh_a - mseed_au) * MSUN * C_LIGHT**2
e_bind_au = FB_COSMO * G * (m200_n * MSUN)**2 / (r200_n * KPC)
psi_au = e_agn_au / e_bind_au

# 5A. Host stellar-mass suppression relative to BH-free control (Request 2)
dlogms_au = np.log10(ms_a / ms_n)
S_au = 1.0 - ms_a / ms_n
fit_ag = stats.linregress(np.log10(ms_a / 1e9), np.log10(mbh_a))
horiz_au_mean = -fit_ag.slope * float(np.mean(dlogms_au))
horiz_au_max = -fit_ag.slope * float(np.min(dlogms_au))
horiz_emp_mean = -1.51 * float(np.mean(dlogms_au))
horiz_emp_max = -1.51 * float(np.min(dlogms_au))

print("5A. Host stellar-mass suppression relative to BH-free controls (Request 2):")
print(f"  dlogM* = log10(M*_AGN/M*_noAGN): mean={np.mean(dlogms_au):+.4f} dex (all N=12), "
      f"Mbh>1e6 [N=8]: {np.mean(dlogms_au[mbh_a>1e6]):+.4f} dex, "
      f"max={np.min(dlogms_au):+.4f} dex (H4, S={np.max(S_au):.3f}), "
      f"Mbh<1e6 [N=4]: {np.mean(dlogms_au[mbh_a<1e6]):+.4f} dex")
print(f"  AGN-run M_BH-M* OLS fit (pivot 1e9 Msun): a={fit_ag.intercept:.4f}, b={fit_ag.slope:.4f}")
print("  NOTE: no-AGN runs have NO BHs, so M_BH is NOT held fixed; net M_BH-M* shift vs passive-BH control")
print("        is Delta_logM_BH|_M* = Delta_logM_BH (<=0 self-reg) - beta * Delta_logM* (>0 SF supp).")
print(f"  Conditional horizontal-only bound (-beta*dlogM*, IF Delta_logM_BH=0):")
print(f"    along beta_AGN={fit_ag.slope:.2f}: mean={horiz_au_mean:+.3f} dex, max(H4)={horiz_au_max:+.3f} dex")
print(f"    along beta_E  =1.51: mean={horiz_emp_mean:+.3f} dex, max(H4)={horiz_emp_max:+.3f} dex")

# 5B. Direct audit of Arjona-Galvez+ (2024) Fig. 6 (Request 3)
log_mbh_au = np.log10(mbh_a)
log_rat_fig6 = np.log10(rat_fig6)
u0 = np.log10(mbh_a / ms_n)       # pre-feedback M_BH / M*_noAGN (Table 1)
du = -np.log10(ms_a / ms_n)       # > 0 post-feedback M* suppression
u1 = u0 + du                      # post-feedback M_BH / M*_AGN (Table 1)
assert np.allclose(u1, np.log10(mbh_a / ms_a))

fl_f6 = stats.linregress(log_mbh_au, r_sfr)
fr_f6 = stats.linregress(log_rat_fig6, r_sfr)
r_rsfr_u1, p_rsfr_u1 = stats.pearsonr(r_sfr, u1)
rho_rsfr_u1, prho_rsfr_u1 = stats.spearmanr(r_sfr, u1)
r_rsfr_u0, p_rsfr_u0 = stats.pearsonr(r_sfr, u0)
rho_rsfr_u0, prho_rsfr_u0 = stats.spearmanr(r_sfr, u0)
r_rsfr_du, p_rsfr_du = stats.pearsonr(r_sfr, du)
r_rsfr_psi, p_rsfr_psi = stats.pearsonr(r_sfr, np.log10(psi_au))
rho_rsfr_psi, _ = stats.spearmanr(r_sfr, psi_au)
r_rsfr_mh, p_rsfr_mh = stats.pearsonr(r_sfr, np.log10(mbh_a / m200_n))
rho_rsfr_mh, _ = stats.spearmanr(r_sfr, mbh_a / m200_n)
r_rsfr_msrat, p_rsfr_msrat = stats.pearsonr(r_sfr, ms_a / ms_n)

# Exact covariance decomposition Cov(R_SFR, u1) = Cov(R_SFR, u0) + Cov(R_SFR, du)
cov_u0 = float(np.cov(r_sfr, u0, ddof=0)[0, 1])
cov_du = float(np.cov(r_sfr, du, ddof=0)[0, 1])
cov_u1 = float(np.cov(r_sfr, u1, ddof=0)[0, 1])
frac_pre = cov_u0 / cov_u1
frac_post = cov_du / cov_u1
assert abs((cov_u0 + cov_du) - cov_u1) < 1e-12

print("\n5B. Direct Audit of Arjona-Galvez+ (2024) Fig. 6 (R_SFR = <SFR>_AGN / <SFR>_noAGN):")
print(f"  Fig. 6 LEFT fit  (vs log10 M_BH):           y = {fl_f6.slope:.4f} x + {fl_f6.intercept:.4f} "
      f"(published: -0.11 x + 1.5), r={fl_f6.rvalue:+.4f}, p={fl_f6.pvalue:.4f}")
print(f"  Fig. 6 RIGHT fit (vs log10(M_BH/M*)_fig6):  y = {fr_f6.slope:.4f} x + {fr_f6.intercept:.4f} "
      f"(published: -0.58 x - 0.9), r={fr_f6.rvalue:+.4f}, p={fr_f6.pvalue:.5f}")
print(f"  R_SFR vs Table-1 post-feedback log(Mbh/M*_AGN):    r={r_rsfr_u1:+.4f} (p={p_rsfr_u1:.5f}), rho={rho_rsfr_u1:+.4f}")
print(f"  R_SFR vs Table-1 pre-feedback  log(Mbh/M*_noAGN):  r={r_rsfr_u0:+.4f} (p={p_rsfr_u0:.4f}), rho={rho_rsfr_u0:+.4f} (p={prho_rsfr_u0:.4f})")
print(f"  R_SFR vs post-feedback shift   du=-dlogM*:         r={r_rsfr_du:+.4f} (p={p_rsfr_du:.4f})")
print(f"  Additive covariance decomposition of Cov(R_SFR, u1): pre-feedback u0 = {100*frac_pre:.1f}%, post-feedback du = {100*frac_post:.1f}%")
print(f"  R_SFR vs non-circular log10(Mbh/M200_noAGN):       r={r_rsfr_mh:+.4f} (p={p_rsfr_mh:.4f}), rho={rho_rsfr_mh:+.4f}")
print(f"  R_SFR vs non-circular log10(Psi=E_AGN/E_bind):     r={r_rsfr_psi:+.4f} (p={p_rsfr_psi:.4f}), rho={rho_rsfr_psi:+.4f}")
print(f"  Relationship between R_SFR and M*_AGN/M*_noAGN:    r={r_rsfr_msrat:+.4f} (p={p_rsfr_msrat:.4f})")

# Separate diagnostic on integrated stellar-mass metric S = 1 - M*_AGN/M*_noAGN (NOT Fig. 6!)
r_s_u0, p_s_u0 = stats.pearsonr(S_au, u0)
r_s_u1, p_s_u1 = stats.pearsonr(S_au, u1)
r_s_du = float(np.corrcoef(S_au, du)[0, 1])
r_s_null = r_s_du * float(np.std(du) / np.sqrt(np.std(u0)**2 + np.std(du)**2))
print(f"  [Separate diagnostic, NOT Fig. 6] Integrated M* suppression S = 1 - M*_AGN/M*_noAGN:")
print(f"    corr(S, u0) = {r_s_u0:+.4f} (p={p_s_u0:.4f}) vs corr(S, u1) = {r_s_u1:+.4f} (p={p_s_u1:.4f}); null={r_s_null:+.4f}")

assert abs(fl_f6.slope - (-0.113)) < 0.005 and abs(fl_f6.intercept - 1.49) < 0.02
assert abs(fr_f6.slope - (-0.583)) < 0.005 and abs(fr_f6.intercept - (-0.89)) < 0.02
assert r_rsfr_u0 < -0.60 and p_rsfr_u0 < 0.035
assert r_rsfr_psi < -0.72 and p_rsfr_psi < 0.01
assert 0.58 < frac_pre < 0.63 and 0.37 < frac_post < 0.42


# =============================================================================
# SECTION 6: LOW-MASS SCALING RELATIONS — ABLATION, DOUBLE TRUNCATION & BOUNDS
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 6: LOW-MASS M_BH-sigma_* AND M_BH-M_* DECOMPOSITION & DOUBLE TRUNCATION")
print("=" * 78)

# 6A. Audit GSH2020 table duplicates
raw_gsh = []
for src_rows in (GSH20_APP, GSH20_KH1, GSH20_KH2):
    for nm, sig, lm, mbh, ht, is_c in src_rows:
        raw_gsh.append((nm, sig, lm, math.log10(mbh), ht, False))

dedup_gsh, seen_keys, dup_names = [], set(), []
for r in raw_gsh:
    k = r[0].upper().replace(" ", "")
    if k == "NGC3031":
        k = "M81"
    if k in seen_keys:
        dup_names.append(r[0])
        continue
    seen_keys.add(k)
    dedup_gsh.append(r)

print(f"6A. GSH2020 audit: raw rows={len(raw_gsh)}, deduplicated={len(dedup_gsh)}, duplicates removed={dup_names}")
assert len(raw_gsh) == 123 and len(dedup_gsh) == 120 and len(dup_names) == 3

lims_gal = [(nm, sig, lm, math.log10(mbh), ht, True) for nm, sig, lm, mbh, ht in GSH20_LIMS_GAL]
m33_row = [(M33_LIM[0], M33_LIM[1], M33_LIM[2], math.log10(M33_LIM[3]), M33_LIM[4], True)]
stripped_set = {"M32", "NGC4486B"}

print("\n6B. Calibrated GSH2020 Tobit MLE Ablation (Fisher SE / 1000-draw Bootstrap SE):")
ablation = {}
for key, lbl, rows in [
    ("raw_all_lim",   "0. RAW All (+13 lim) [repro GSH20]",      raw_gsh + lims_gal),
    ("dedup_all_nol", "1. Dedup All (no lim)",                   dedup_gsh),
    ("dedup_all_lim", "2. Dedup All (+13 lim)",                  dedup_gsh + lims_gal),
    ("dedup_nostr",   "3. Dedup All (+13 lim, no M32/4486B)",    [r for r in dedup_gsh + lims_gal if r[0].upper() not in stripped_set]),
    ("dedup_m33",     "4. Dedup All (+13 lim+M33, no strip)",    [r for r in dedup_gsh + lims_gal + m33_row if r[0].upper() not in stripped_set]),
    ("early_lim",     "5. Dedup Early (+lim)",                   [r for r in dedup_gsh + lims_gal if r[4] in ("E", "S0")]),
    ("early_nostr",   "6. Dedup Early (+lim, no M32/4486B)",     [r for r in dedup_gsh + lims_gal if r[4] in ("E", "S0") and r[0].upper() not in stripped_set]),
    ("late_nol",      "7. Dedup Late (no lim)",                  [r for r in dedup_gsh if r[4] == "S"]),
    ("late_lim",      "8. Dedup Late (+12 lim)",                 [r for r in dedup_gsh + lims_gal if r[4] == "S"]),
    ("late_m33",      "9. Dedup Late (+12 lim + M33)",           [r for r in dedup_gsh + lims_gal + m33_row if r[4] == "S"]),
]:
    xs = [math.log10(r[1] / 160.0) for r in rows]
    ys = [r[3] for r in rows]
    ls = [r[5] for r in rows]
    ts, sfs, sbs = tobit_mle(xs, ys, ls, n_boot=1000, seed=101)

    rm = [r for r in rows if r[2] is not None]
    xm = [r[2] - math.log10(3e10) for r in rm]
    ym = [r[3] for r in rm]
    lm_f = [r[5] for r in rm]
    tm, sfm, sbm = tobit_mle(xm, ym, lm_f, n_boot=1000, seed=202)
    ablation[key] = (ts, sfs, sbs, tm, sfm, sbm)
    print(f"  {lbl:40s} | M-sig (N={len(rows):3d},l={sum(ls):2d}): "
          f"a={ts[0]:.2f}+/-{sfs[0]:.2f}({sbs[0]:.2f}), b={ts[1]:.2f}+/-{sfs[1]:.2f}({sbs[1]:.2f}), e={ts[2]:.2f}"
          f" | M-M* (N={len(rm):3d},l={sum(lm_f):2d}): "
          f"a={tm[0]:.2f}+/-{sfm[0]:.2f}({sbm[0]:.2f}), b={tm[1]:.2f}+/-{sfm[1]:.2f}({sbm[1]:.2f}), e={tm[2]:.2f}")

assert abs(ablation["raw_all_lim"][0][0] - 7.87) < 0.03 and abs(ablation["raw_all_lim"][0][1] - 4.55) < 0.04
assert abs(ablation["raw_all_lim"][3][0] - 7.43) < 0.07 and abs(ablation["raw_all_lim"][3][1] - 1.61) < 0.04
assert abs(ablation["dedup_nostr"][0][1] - ablation["dedup_all_lim"][0][1]) < 0.01
assert ablation["dedup_nostr"][3][1] - ablation["dedup_all_lim"][3][1] > 0.11
early_late_mstar_off = ablation["early_nostr"][3][0] - ablation["late_m33"][3][0]
early_late_sig_off = ablation["early_nostr"][0][0] - ablation["late_m33"][0][0]
print(f"  Early (no strip) vs Late (+lim+M33) zero-point offset: "
      f"M_BH-M* = {early_late_mstar_off:+.2f} dex (slopes {ablation['early_nostr'][3][1]:.2f} vs {ablation['late_m33'][3][1]:.2f}), "
      f"M_BH-sigma = {early_late_sig_off:+.2f} dex")

# Sensitivity check replacing the 4 commented tab:scaleappendix rows with updated tab:allnuclei (+ Fornax)
dedup_base_no_comm = []
seen2 = set()
for src_rows in (GSH20_APP, GSH20_KH1, GSH20_KH2):
    for nm, sig, lm, mbh, ht, is_c in src_rows:
        if is_c:
            continue
        k = nm.upper().replace(" ", "")
        if k == "NGC3031":
            k = "M81"
        if k in seen2:
            continue
        seen2.add(k)
        dedup_base_no_comm.append((nm, sig, lm, math.log10(mbh), ht, False))
alt_low = [(nm, sig, lm, math.log10(mbh), ht, False) for nm, sig, lm, mbh, ht in GSH20_ALLNUCLEI_LOW]
alt_lims = lims_gal + [(FORNAX_LIM[0], FORNAX_LIM[1], FORNAX_LIM[2], math.log10(FORNAX_LIM[3]), FORNAX_LIM[4], True)]
alt_all = dedup_base_no_comm + alt_low + alt_lims
alt_nostr = [r for r in alt_all if r[0].upper() not in stripped_set]
ts_alt1, _, _ = tobit_mle([math.log10(r[1]/160.0) for r in alt_all], [r[3] for r in alt_all], [r[5] for r in alt_all], n_boot=200)
ts_alt2, _, _ = tobit_mle([math.log10(r[1]/160.0) for r in alt_nostr], [r[3] for r in alt_nostr], [r[5] for r in alt_nostr], n_boot=200)
rm1 = [r for r in alt_all if r[2] is not None]
rm2 = [r for r in alt_nostr if r[2] is not None]
tm_alt1, _, _ = tobit_mle([r[2]-math.log10(3e10) for r in rm1], [r[3] for r in rm1], [r[5] for r in rm1], n_boot=200)
tm_alt2, _, _ = tobit_mle([r[2]-math.log10(3e10) for r in rm2], [r[3] for r in rm2], [r[5] for r in rm2], n_boot=200)
print(f"  Sensitivity (tab:allnuclei + Fornax): M-sig b={ts_alt1[1]:.2f} -> {ts_alt2[1]:.2f} (no strip); "
      f"M-M* b={tm_alt1[1]:.2f} -> {tm_alt2[1]:.2f} (Delta b={tm_alt2[1]-tm_alt1[1]:+.2f})")

# 6B-bis. Mass-Regime Audit & Bulge-to-Total (B/T) Control on GSH2020 Early-Late Offset (Request 2)
print("\n6B-bis. Mass-Regime Audit & Savorgnan+ (2016) Bulge-to-Total (B/T) Control (Request 2):")
early_mstar_rows = [r for r in dedup_gsh + lims_gal if r[4] in ("E", "S0") and r[0].upper() not in stripped_set and r[2] is not None]
late_mstar_rows = [r for r in dedup_gsh + lims_gal + m33_row if r[4] == "S" and r[2] is not None]
e_lm = np.array([r[2] for r in early_mstar_rows])
l_lm = np.array([r[2] for r in late_mstar_rows])
l_det_lm = np.array([r[2] for r in late_mstar_rows if not r[5]])
print(f"  GSH20 Early (no strip, w/ M*, N={len(early_mstar_rows)}): med logM*={np.median(e_lm):.2f} "
      f"IQR=[{np.percentile(e_lm,25):.2f},{np.percentile(e_lm,75):.2f}], N(<=9.5)={int(np.sum(e_lm<=9.5))}")
print(f"  GSH20 Late (+lim+M33, w/ M*, N={len(late_mstar_rows)}): med logM*={np.median(l_lm):.2f} "
      f"IQR=[{np.percentile(l_lm,25):.2f},{np.percentile(l_lm,75):.2f}], N(<=9.5)={int(np.sum(l_lm<=9.5))} "
      f"(detections <=9.5: {int(np.sum(l_det_lm<=9.5))})")
assert len(early_mstar_rows) == 83 and int(np.sum(e_lm <= 9.5)) == 4
assert len(late_mstar_rows) == 43 and int(np.sum(l_lm <= 9.5)) == 3 and int(np.sum(l_det_lm <= 9.5)) == 1

_alias_sav = {
    "M49": "NGC4472", "M59": "NGC4621", "M64": "NGC4826", "M84": "NGC4374",
    "M89": "NGC4552", "M94": "NGC4736", "M96": "NGC3368", "M104": "NGC4594",
    "M105": "NGC3379", "M106": "NGC4258", "NGC3031": "M81",
}


def _norm_gal_key(name):
    k = name.upper().replace(" ", "")
    k = re.sub(r"^(NGC|IC|UGC)0+", r"\1", k)
    return _alias_sav.get(k, k)


sav_map = {}
for nm, gt, mbh8, msph_mag, mgal_mag, is_ul, msph10 in SAVORGNAN16_TABLE1:
    log_bt = -0.4 * (msph_mag - mgal_mag)
    log_lsph = -0.4 * (msph_mag - 3.25)  # M_sun,3.6 = 3.25 mag (Savorgnan+ 2016 Sec. 2 / Sani+ 2011)
    log_lgal = -0.4 * (mgal_mag - 3.25)
    sav_map[_norm_gal_key(nm)] = (nm, gt, log_bt, math.log10(msph10 * 1e10), is_ul, log_lsph, log_lgal)

gsh_det_map = {_norm_gal_key(r[0]): r for r in dedup_gsh if r[0].upper() not in stripped_set and r[2] is not None}
bt_matched = []
for k, r in sorted(gsh_det_map.items()):
    if k in sav_map:
        sv = sav_map[k]
        bt_matched.append((r[0], r[4], sv[1], r[2], r[3], r[1], sv[2], sv[3], sv[4], sv[5], sv[6]))

assert len(bt_matched) == 65


def _ols_early_late(x, y, is_e):
    X = np.column_stack([np.ones(len(x)), x, is_e])
    c, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ c
    se = np.sqrt(np.diag((np.sum(res**2) / (len(x) - 3)) * np.linalg.inv(X.T @ X)))
    return c, se, float(np.std(res))


bt_summary = {}
for tag, sub, use_sav_ht in [
    ("all65_gsh",  bt_matched, False),
    ("noUL61_gsh", [x for x in bt_matched if not x[8]], False),
    ("clean61_sav", [x for x in bt_matched if "merger" not in x[2] and not x[2].startswith("S0/Sp")], True),
]:
    if use_sav_ht:
        ie = np.array([1.0 if x[2].startswith(("E", "S0")) else 0.0 for x in sub])
    else:
        ie = np.array([1.0 if x[1] in ("E", "S0") else 0.0 for x in sub])
    y = np.array([x[4] for x in sub])
    xt = np.array([x[3] - math.log10(3e10) for x in sub])
    xb = np.array([x[3] + x[6] - math.log10(3e10) for x in sub])
    xl_gal = np.array([x[10] - 10.5 for x in sub])
    xl_sph = np.array([x[9] - 10.5 for x in sub])
    xm_sph = np.array([x[7] - math.log10(3e10) for x in sub])
    xsig = np.array([math.log10(x[5] / 160.0) for x in sub])
    bt = np.array([x[6] for x in sub])
    _, p_bt = stats.mannwhitneyu(bt[ie == 1], bt[ie == 0], alternative="two-sided")
    c_tot, se_tot, rms_tot = _ols_early_late(xt, y, ie)
    c_bul, se_bul, rms_bul = _ols_early_late(xb, y, ie)
    c_lg, se_lg, rms_lg = _ols_early_late(xl_gal, y, ie)
    c_ls, se_ls, rms_ls = _ols_early_late(xl_sph, y, ie)
    c_ms, se_ms, rms_ms = _ols_early_late(xm_sph, y, ie)
    c_sg, se_sg, rms_sg = _ols_early_late(xsig, y, ie)
    rt_e, rt_l = y[ie == 1] - 1.51 * xt[ie == 1], y[ie == 0] - 1.51 * xt[ie == 0]
    rb_e, rb_l = y[ie == 1] - 1.51 * xb[ie == 1], y[ie == 0] - 1.51 * xb[ie == 0]
    rs_e, rs_l = y[ie == 1] - 1.51 * xm_sph[ie == 1], y[ie == 0] - 1.51 * xm_sph[ie == 0]
    rb116_e, rb116_l = y[ie == 1] - 1.16 * xb[ie == 1], y[ie == 0] - 1.16 * xb[ie == 0]
    rs116_e, rs116_l = y[ie == 1] - 1.16 * xm_sph[ie == 1], y[ie == 0] - 1.16 * xm_sph[ie == 0]
    rb124_e, rb124_l = y[ie == 1] - 1.24 * xb[ie == 1], y[ie == 0] - 1.24 * xb[ie == 0]
    rs124_e, rs124_l = y[ie == 1] - 1.24 * xm_sph[ie == 1], y[ie == 0] - 1.24 * xm_sph[ie == 0]
    bt_summary[tag] = (c_tot[2], c_bul[2], c_ms[2], float(np.mean(rt_e) - np.mean(rt_l)),
                       float(np.mean(rb_e) - np.mean(rb_l)), float(np.mean(rb116_e) - np.mean(rb116_l)),
                       float(np.mean(rb124_e) - np.mean(rb124_l)), float(np.mean(rs_e) - np.mean(rs_l)))
    print(f"  [{tag}] N={len(sub)} (Early={int(ie.sum())}, Late={int((1-ie).sum())}, detections only): "
          f"B/T med Early={10**np.median(bt[ie==1]):.3f} (log={np.median(bt[ie==1]):.3f}) vs "
          f"Late={10**np.median(bt[ie==0]):.3f} (log={np.median(bt[ie==0]):.3f}), "
          f"Delta_logBT med={np.median(bt[ie==1])-np.median(bt[ie==0]):+.3f}, mean={np.mean(bt[ie==1])-np.mean(bt[ie==0]):+.3f} (MW p={p_bt:.2e})")
    print(f"    Mean mass separation (Early - Late): M*_tot={np.mean(xt[ie==1])-np.mean(xt[ie==0]):+.3f} dex, "
          f"M*_bulge={np.mean(xb[ie==1])-np.mean(xb[ie==0]):+.3f} dex, M*_sph(Sav16)={np.mean(xm_sph[ie==1])-np.mean(xm_sph[ie==0]):+.3f} dex")
    print(f"    Common-slope OLS Early-Late offset: M*_tot={c_tot[2]:+.3f}+/-{se_tot[2]:.3f} (b={c_tot[1]:.3f}, rms={rms_tot:.3f}) -> "
          f"M*_bulge=(B/T)*M*_tot={c_bul[2]:+.3f}+/-{se_bul[2]:.3f} (b={c_bul[1]:.3f}, rms={rms_bul:.3f}, -{100*(1-c_bul[2]/c_tot[2]):.1f}%)")
    print(f"    Pure 3.6um luminosity & Sav16 M_sph: L_3.6,gal={c_lg[2]:+.3f}+/-{se_lg[2]:.3f} -> "
          f"L_3.6,sph={c_ls[2]:+.3f}+/-{se_ls[2]:.3f} (b={c_ls[1]:.3f}) | "
          f"M*_sph(Sav+16)={c_ms[2]:+.3f}+/-{se_ms[2]:.3f} (b={c_ms[1]:.3f}, -{100*(1-c_ms[2]/c_tot[2]):.1f}%) | "
          f"sigma_*={c_sg[2]:+.3f}+/-{se_sg[2]:.3f}")
    print(f"    Fixed-slope E-L mean residual:      beta=1.16 (KH13) M*_bulge={np.mean(rb116_e)-np.mean(rb116_l):+.3f} (M*_sph={np.mean(rs116_e)-np.mean(rs116_l):+.3f}) | "
          f"beta=1.24 (Sch19) M*_bulge={np.mean(rb124_e)-np.mean(rb124_l):+.3f} (M*_sph={np.mean(rs124_e)-np.mean(rs124_l):+.3f})")
    print(f"    At fixed censored beta*=1.51:       M*_tot E-L mean={np.mean(rt_e)-np.mean(rt_l):+.3f} (med={np.median(rt_e)-np.median(rt_l):+.3f}) -> "
          f"M*_bulge E-L mean={np.mean(rb_e)-np.mean(rb_l):+.3f} (med={np.median(rb_e)-np.median(rb_l):+.3f}) | M*_sph mean={np.mean(rs_e)-np.mean(rs_l):+.3f}")

s19_bt = np.array([r[3] for r in SCHUTTE19_DWARF_BT])
print(f"  Schutte+ (2019) HST active dwarfs (N=7): B/T={[float(x) for x in s19_bt]}, med={np.median(s19_bt):.2f} (6/7 disk-dominated, 0.05-0.16)")
assert abs(bt_summary["all65_gsh"][0] - 1.086) < 0.005 and abs(bt_summary["all65_gsh"][1] - 0.592) < 0.005
assert abs(bt_summary["all65_gsh"][2] - 0.748) < 0.005 and abs(bt_summary["noUL61_gsh"][0] - 0.964) < 0.005
assert abs(bt_summary["noUL61_gsh"][1] - 0.462) < 0.005 and abs(bt_summary["noUL61_gsh"][2] - 0.593) < 0.005
assert abs(bt_summary["all65_gsh"][3] - 0.978) < 0.005 and abs(bt_summary["all65_gsh"][4] - 0.071) < 0.005
assert abs(bt_summary["all65_gsh"][5] - 0.379) < 0.005 and abs(bt_summary["all65_gsh"][6] - 0.309) < 0.005
assert abs(bt_summary["all65_gsh"][7] - 0.146) < 0.005 and abs(np.median(s19_bt) - 0.11) < 0.005

# 6C. Analytical & 200k-draw Monte Carlo Double-Truncation Test (Xiao+ 2011 + Baldassare+ 2020)
print("\n6C. Double-Truncation Flattening Analysis (Xiao+ 2011 N=73 + Baldassare+ 2020 N=11 active):")
xsig = np.array([r[2] for r in XIAO11_TABLE1])
xlha = np.array([r[4] for r in XIAO11_TABLE1])
xmbh = np.array([r[5] for r in XIAO11_TABLE1])
bsig = np.array([r[4] for r in BALDASSARE20 if r[5] == "active"])
bmbh = np.array([r[3] for r in BALDASSARE20 if r[5] == "active"])
comb_sig = np.concatenate([xsig[xsig < 100.0], bsig])
comb_mbh = np.concatenate([xmbh[xsig < 100.0], bmbh])

r_x_all = stats.linregress(np.log10(xsig), xmbh)
r_x_100 = stats.linregress(np.log10(xsig[xsig < 100.0]), xmbh[xsig < 100.0])
r_comb = stats.linregress(np.log10(comb_sig), comb_mbh)
print(f"  Observed OLS: Xiao11 All (N={len(xsig)}): beta={r_x_all.slope:.2f}+/-{r_x_all.stderr:.2f}; "
      f"Xiao11(<100, N={np.sum(xsig<100)}): beta={r_x_100.slope:.2f}+/-{r_x_100.stderr:.2f}; "
      f"Xiao11(<100)+Bald20 (N={len(comb_sig)}): beta={r_comb.slope:.2f}+/-{r_comb.stderr:.2f}")
print(f"  Observed Xiao11 logL_Ha min={xlha.min():.2f}, logM_BH 95th pct={np.percentile(xmbh, 95):.2f}")

def analytic_hard_trunc_slope(sig_arr, a_t, b_t, e_t, y_min, y_max):
    x = np.log10(sig_arr / 160.0)
    mu = a_t + b_t * x
    za, zb = (y_min - mu) / e_t, (y_max - mu) / e_t
    den = np.clip(stats.norm.cdf(zb) - stats.norm.cdf(za), 1e-12, 1.0)
    ey = mu + e_t * (stats.norm.pdf(za) - stats.norm.pdf(zb)) / den
    return float(stats.linregress(x, ey).slope)

rng_mc = np.random.default_rng(12345)
N_MC = 200000
for lbl, a_t, b_t, e_t in [
    ("GSH2020 All+lim (a=7.87, b=4.55, e=0.55)", 7.87, 4.55, 0.55),
    ("GSH2020 Late+lim (a=7.44, b=3.61, e=0.58)", 7.44, 3.61, 0.58),
    ("King & Pounds 15 (a=8.12, b=4.00, e=0.50)", 8.12, 4.00, 0.50),
]:
    b_an_x = analytic_hard_trunc_slope(xsig[xsig < 100.0], a_t, b_t, e_t, 5.0, 6.35)
    b_an_c = analytic_hard_trunc_slope(comb_sig, a_t, b_t, e_t, 4.9, 6.35)
    s_mc = rng_mc.choice(comb_sig, size=N_MC, replace=True)
    x_mc = np.log10(s_mc / 160.0)
    mbh_true = a_t + b_t * x_mc + rng_mc.normal(0.0, e_t, N_MC)
    mbh_gh07 = mbh_true + rng_mc.normal(0.0, 0.30, N_MC)
    mbh_x11 = mbh_true + rng_mc.normal(0.0, 0.30, N_MC)
    log_lam = rng_mc.normal(-1.0, 0.50, N_MC)
    log_lha = np.log10(1.26e38) + mbh_true + log_lam - np.log10(130.0)
    sel_flux = log_lha >= 39.67
    sel_both = sel_flux & (mbh_gh07 < np.log10(2e6))
    b_flux = stats.linregress(np.log10(s_mc[sel_flux]), mbh_x11[sel_flux]).slope
    b_both = stats.linregress(np.log10(s_mc[sel_both]), mbh_x11[sel_both]).slope
    print(f"  Unbroken {lbl}: analytic hard-window Xiao={b_an_x:.2f}, Comb={b_an_c:.2f} | "
          f"MC flux-only={b_flux:.2f} | MC double-trunc={b_both:.2f} (kept {100*sel_both.mean():.1f}%)")
    assert b_both < 2.65 and b_an_x < 1.65 and b_an_c < 1.80

# 6D. Active intact dwarfs & dynamical limits vs King & Pounds (2015) self-regulation tracks
print("\n6D. Self-Regulation Envelope Check: Baldassare+ (2020) intact dwarfs & dynamical limits:")
m_mom_200 = (0.16 * KAPPA_ES_HE / (np.pi * G**2)) * (200e5)**4 / MSUN
print(f"  King & Pounds M_sigma_mom(200 km/s, f_g=0.16, mu_e=1.14) = {m_mom_200:.2e} Msun")
assert abs(m_mom_200 / 1e8 - 3.22) < 0.05

def log_m_mom(sig_kms, fg=0.16, lam=1.0):
    return float(np.log10((fg * KAPPA_ES_HE / (np.pi * G**2 * lam)) * (sig_kms * 1e5)**4 / MSUN))

def log_m_energy(sig_kms, fg=0.16, lam=0.1, eps_kin=0.005, zeta=3.0):
    pref = (fg * KAPPA_ES_HE / (2.0 * np.pi * G**2 * C_LIGHT * eps_kin * lam)) * (1.5 * zeta**3 + 5.0 * zeta)
    return float(np.log10(pref * (sig_kms * 1e5)**5 / MSUN))

res_mom = [r[3] - log_m_mom(r[4], 0.16, 1.0) for r in BALDASSARE20 if r[5] == "active"]
res_eng = [r[3] - log_m_energy(r[4], 0.16, 0.1, 0.005, 3.0) for r in BALDASSARE20 if r[5] == "active"]
res_etg = [r[3] - log_m_mom(r[4], 0.16, 1.0) for r in BALDASSARE20 if r[5] == "active" and r[1] in ("S0", "dE")]
res_ltg = [r[3] - log_m_mom(r[4], 0.16, 1.0) for r in BALDASSARE20 if r[5] == "active" and r[1] not in ("S0", "dE")]
print(f"  Active intact dwarfs (N=11) vs M_mom(lam=1): med={np.median(res_mom):+.3f} dex "
      f"(ETG med={np.median(res_etg):+.3f}, LTG med={np.median(res_ltg):+.3f})")
print(f"  Active intact dwarfs (N=11) vs M_E(eps=0.5%, lam=0.1): med={np.median(res_eng):+.3f} dex")
ngc404_off = math.log10(1.5e5) - log_m_mom(40.0, 0.16, 1.0)
m33_off = math.log10(1500.0) - log_m_mom(21.0, 0.16, 1.0)
print(f"  Key dynamical upper limits vs M_mom(lam=1): NGC 404 < {ngc404_off:+.2f} dex, M33 < {m33_off:+.2f} dex")
assert np.median(res_mom) < -0.30 and ngc404_off < -0.50 and m33_off < -1.40

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_start:.2f} s.")
print("=" * 78)
