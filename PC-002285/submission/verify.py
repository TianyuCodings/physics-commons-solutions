#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-002285:
"Binary-evolution prescriptions and the Type Ia supernova rate and delay-time distribution"

Reproduces every quantitative result in SOLUTION.md and CHANGES.md across five modules
grounded exclusively in embedded published BPS grids, binary-evolution equations,
digitized published DTDs/curves, and multi-population observational datasets:
  Module 1: Six-code BPS harmonization (binary_c, SeBa, StarTrack, Brussels, Yunnan/BSE,
            COMPAS), multi-grid screening (Claeys+ 2014 35 variants, StarTrack Ruiter+ 2011
            Table 1, SeBa Bours+ 2013 SD retention grid), and direct analytical tests of
            first mass-transfer orbital evolution (Mennekens+ 2010 Eqs. 2-5, Soberman+ 1997
            isotropic re-emission, Nelemans+ 2000 / Woods+ 2012 gamma-CE vs alpha-CE).
  Module 2: Analytical DWD-to-DTD slope bridge (Maoz+ 2018 -> s_DWD) and donor-mass-
            dependent common-envelope binding-energy analysis (Claeys+ 2014 Appendix A,
            Webbink 1984, Peters 1964) across RGB (1.2-1.8 Msun) and TP-AGB (3.5-6.0 Msun)
            donors, explicitly demonstrating non-universality of constant-(alpha_CE, lam_ion).
  Module 3: IMF-independent DWD merger-to-Ia efficiency (sub-M_Ch DD lower bound) and
            multi-population scalings (galaxy clusters top-heavy vs bottom-light IMF
            turnoff-light distinction; low-Z dSph enhancement vs OTW-SD suppression).
  Module 4: Direct analysis of Yoon+ 2026 (arXiv:2604.24846) using their digitized published
            channel DTDs (DTD.pdf, 49 bins) and TNG100+COMPAS cosmic R_vol(z) (Cosmic_crossover.pdf),
            evaluating crossover redshift and Palicio+ 2024 / SDSS-II fits without circular
            hand-picked templates or main-sequence-lifetime exclusions.
  Module 5: Zero-double-counting three-tier profile-likelihood identifiability of f_SD vs
            f_DD for canonical 3-channel BPS (Model A) and extended 4-channel late-RG SD
            (Model B), directly auditing Gilfanov & Bogdan (2010) Table 1, Bogdan & Gilfanov
            (2010) Table 2, and Woods & Gilfanov (2013) Fig. 9 + Johansson et al. (2014) Table 3
            He II 4686/Hbeta measurements, with Tier 3 formulated via (a) direct observable
            He II likelihood and (b) hard conditional external bounds (NO zero-centered
            Gaussian tail-extrapolation penalties and NO Gaussian-tail sigma claims).

Dependencies: Python 3 stdlib + numpy + scipy only. No network access.
"""
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize, brentq

_trapz = getattr(np, "trapezoid", getattr(np, "trapz", None))

T0 = time.perf_counter()

# ==============================================================================
# EMBEDDED PUBLISHED DATASETS (VERBATIM FROM OPENED ARXIV SOURCES)
# ==============================================================================

# 1. Claeys et al. 2014 (arXiv:1401.2895) Tables 4 & 5
# (code, desc, DD_1e5, SDH_1e5, SDHe_1e5, TOT_1e5, DD_4bin, SDH_4bin, SDHe_3bin, TOT_4bin)
# Table 4: Hubble-time yields per 1e5 Msun formed; Table 5: SNuM = 1e-12 yr^-1 Msun^-1
# in starburst delay bins [0-0.1, 0.1-0.3, 0.3-1.0, 1.0-10.0] Gyr.
CLAEYS14 = [
    ('Std150', 'Standard (N=150, a_ce=1)',   42.60,   0.87,  1.51,  45.00, [2.2e-5, 0.052, 0.27, 0.023], [0.0, 0.028, 0.0045, 6.1e-8], [0.085, 0.033, 0.0], [0.085, 0.11, 0.28, 0.023]),
    ('Std100', 'Standard (N=100, a_ce=1)',   42.70,   0.87,  1.47,  45.00, [0.0, 0.056, 0.27, 0.023],    [0.0, 0.028, 0.0046, 0.0],    [0.084, 0.031, 0.0], [0.084, 0.11, 0.28, 0.023]),
    ('#A1',    'alpha_ce=0.2',                4.50,   8.97,  3.38,  16.80, [0.0, 0.026, 0.034, 0.0015],  [0.018, 0.30, 0.038, 1.4e-4], [0.20, 0.069, 0.0],  [0.22, 0.39, 0.073, 0.0016]),
    ('#A2',    'alpha_ce=0.5',               21.60,   1.33,  2.22,  25.10, [0.0, 0.12, 0.17, 0.0078],    [0.0, 0.037, 0.0085, 6.2e-7], [0.11, 0.055, 0.0],  [0.11, 0.21, 0.17, 0.0078]),
    ('#A3',    'alpha_ce=3.0',               24.10,   0.01,  2.28,  26.40, [0.002, 0.047, 0.059, 0.017], [0.0, 0.0, 1.2e-4, 7.8e-7],   [0.20, 0.021, 0.0],  [0.20, 0.068, 0.059, 0.017]),
    ('#A4',    'alpha_ce=10.0',               7.60,   0.08,  1.19,   8.90, [6.9e-5, 0.0026, 0.021, 0.0057],[0.0, 0.0, 1.3e-4, 8.2e-5], [0.021, 0.049, 0.0], [0.021, 0.052, 0.021, 0.0058]),
    ('#B1',    'lambda_ce=1',                44.40,   1.09,  0.96,  46.40, [0.0, 0.16, 0.34, 0.018],     [0.0, 0.035, 0.0056, 0.0],    [0.045, 0.026, 0.0], [0.045, 0.22, 0.35, 0.018]),
    ('#B2',    'lambda_ion=0.5',             45.00,   0.78,  1.42,  47.30, [0.0, 0.067, 0.27, 0.025],    [0.0, 0.024, 0.0041, 5.0e-6], [0.080, 0.031, 0.0], [0.080, 0.12, 0.27, 0.025]),
    ('#C',     'Q_crit,He-HG=1.28',          20.00,   0.87,  1.38,  22.30, [0.059, 0.31, 0.061, 0.0087], [6.7e-5, 0.028, 0.0046, 0.0], [0.075, 0.031, 0.0], [0.13, 0.37, 0.066, 0.0087]),
    ('#D',     'Q_crit,HG=0.5',              32.90,   0.74,  1.12,  34.70, [0.0, 0.037, 0.19, 0.019],    [0.0, 0.023, 0.0039, 0.0],    [0.079, 0.016, 0.0], [0.079, 0.077, 0.20, 0.019]),
    ('#E1',    'sigma=1',                    37.30,   0.64,  1.62,  39.60, [0.0, 0.053, 0.20, 0.022],    [0.0, 0.023, 0.0027, 0.0],    [0.087, 0.037, 0.0], [0.087, 0.11, 0.21, 0.022]),
    ('#E2',    'sigma=1000',                 48.70,   0.87,  1.55,  51.10, [7.5e-5, 0.070, 0.34, 0.024], [0.0, 0.028, 0.0044, 0.0],    [0.11, 0.024, 0.0],  [0.11, 0.12, 0.35, 0.024]),
    ('#F1',    'eta_H=1, eta_He=1',          36.00, 133.30, 16.35, 185.60, [0.0, 0.055, 0.26, 0.017],    [0.0023, 0.39, 0.62, 0.089],  [0.93, 0.35, 2e-4],  [0.93, 0.80, 0.89, 0.11]),
    ('#F2',    'eta_H=1, eta_He=1, sig=inf', 38.60, 131.30, 27.39, 197.30, [0.0, 0.060, 0.34, 0.015],    [0.0026, 0.38, 0.60, 0.090],  [1.50, 0.72, 1.9e-4],[1.50, 1.20, 0.94, 0.10]),
    ('#G',     'gamma_wind=2',               49.20,   0.98,  1.68,  51.90, [0.0, 0.074, 0.31, 0.026],    [0.0, 0.028, 0.0046, 1.1e-4], [0.099, 0.034, 0.0], [0.099, 0.14, 0.32, 0.026]),
    ('#H1',    'gamma_RLOF=Ma/Md',           47.90,   0.94,  1.88,  50.70, [0.0, 0.066, 0.30, 0.026],    [0.0, 0.029, 0.0051, 0.0],    [0.092, 0.048, 0.0], [0.092, 0.14, 0.30, 0.026]),
    ('#H2',    'gamma_RLOF=2',               39.40,   0.98,  1.11,  41.50, [7.6e-5, 0.075, 0.28, 0.019], [0.0, 0.028, 0.0060, 0.0],    [0.076, 0.018, 0.0], [0.076, 0.12, 0.29, 0.019]),
    ('#I',     'eta_Reimers=5',              45.70,   0.87,  0.85,  47.50, [1.4e-4, 0.081, 0.36, 0.020], [0.0, 0.027, 0.0045, 2.6e-7], [0.063, 0.011, 0.0], [0.064, 0.12, 0.37, 0.020]),
    ('#J1',    'TP-AGB Karakas02',           42.50,   0.89,  1.46,  44.90, [0.0, 0.058, 0.27, 0.023],    [0.0, 0.028, 0.0045, 0.0],    [0.083, 0.032, 0.0], [0.083, 0.12, 0.27, 0.023]),
    ('#J2',    'TP-AGB Reimers75',           44.90,   0.89,  1.47,  47.20, [0.0, 0.067, 0.29, 0.024],    [0.0, 0.028, 0.0046, 1.9e-6], [0.084, 0.032, 0.0], [0.084, 0.13, 0.30, 0.024]),
    ('#J3',    'TP-AGB Bloecker95',          41.20,   0.89,  1.45,  43.50, [0.0, 0.057, 0.26, 0.022],    [0.0, 0.028, 0.0045, 0.0],    [0.082, 0.032, 0.0], [0.082, 0.12, 0.26, 0.022]),
    ('#J4',    'TP-AGB VanLoon05',           43.40,   0.89,  1.46,  45.80, [0.0, 0.063, 0.27, 0.024],    [0.0, 0.028, 0.0045, 0.0],    [0.083, 0.032, 0.0], [0.083, 0.12, 0.28, 0.024]),
    ('#K',     'CE accr=0.05 Msun',          45.00,   0.89,  1.49,  47.40, [0.0, 0.058, 0.27, 0.026],    [0.0, 0.027, 0.0049, 0.0],    [0.084, 0.032, 0.0], [0.084, 0.12, 0.27, 0.026]),
    ('#L',     'alpha_BH=5',                 44.50,   0.88,  1.55,  46.90, [0.0, 0.061, 0.29, 0.023],    [0.0, 0.028, 0.0046, 6.2e-7], [0.088, 0.034, 0.0], [0.088, 0.12, 0.29, 0.023]),
    ('#M',     'B_wind=1e3',                 39.50,   0.87,  0.67,  41.00, [2.8e-4, 0.061, 0.31, 0.017], [0.0, 0.028, 0.0045, 0.0],    [0.056, 0.0058, 0.0],[0.056, 0.095, 0.32, 0.017]),
    ('#N1',    'q^-1',                       12.40,   0.39,  0.47,  13.30, [0.0, 0.015, 0.075, 0.0070],  [0.0, 0.011, 0.0024, 0.0],    [0.024, 0.011, 0.0], [0.024, 0.038, 0.077, 0.0070]),
    ('#N2',    'q^-0.5',                     29.30,   0.77,  1.10,  31.20, [0.0, 0.038, 0.18, 0.016],    [0.0, 0.023, 0.0043, 0.0],    [0.060, 0.025, 0.0], [0.060, 0.086, 0.19, 0.016]),
    ('#N3',    'q^-0.4',                     32.50,   0.81,  1.20,  34.50, [0.0, 0.042, 0.20, 0.018],    [0.0, 0.025, 0.0045, 0.0],    [0.066, 0.027, 0.0], [0.066, 0.093, 0.21, 0.018]),
    ('#N4',    'q^+0.5',                     51.40,   0.81,  1.61,  53.80, [0.0, 0.068, 0.34, 0.027],    [0.0, 0.027, 0.0039, 0.0],    [0.096, 0.032, 0.0], [0.096, 0.13, 0.34, 0.027]),
    ('#N5',    'q^+1.0',                     56.90,   0.68,  1.60,  59.20, [0.0, 0.077, 0.39, 0.029],    [0.0, 0.024, 0.0030, 0.0],    [0.10, 0.030, 0.0],  [0.10, 0.13, 0.39, 0.029]),
    ('#O1',    'IMF Scalo98',                55.20,   1.13,  1.90,  58.20, [0.0, 0.072, 0.35, 0.030],    [0.0, 0.036, 0.0059, 0.0],    [0.11, 0.041, 0.0],  [0.11, 0.15, 0.36, 0.030]),
    ('#O2',    'IMF Kroupa01',               58.30,   1.41,  2.41,  62.20, [0.0, 0.079, 0.36, 0.032],    [0.0, 0.044, 0.0074, 0.0],    [0.14, 0.051, 0.0],  [0.14, 0.17, 0.37, 0.032]),
    ('#O3',    'IMF Chabrier03',             61.40,   1.48,  2.54,  65.40, [0.0, 0.083, 0.38, 0.034],    [0.0, 0.047, 0.0078, 0.0],    [0.15, 0.054, 0.0],  [0.15, 0.18, 0.39, 0.034]),
    ('#O4',    'IMF Bell03',                 59.10,   1.40,  2.39,  62.90, [0.0, 0.079, 0.37, 0.033],    [0.0, 0.044, 0.0074, 0.0],    [0.14, 0.051, 0.0],  [0.14, 0.17, 0.37, 0.033]),
    ('#P',     'Q_crit,He + a_ce=0.2',        3.70,   8.97,  3.09,  15.80, [0.0, 0.012, 0.028, 0.0015],  [0.018, 0.30, 0.038, 1.4e-4], [0.17, 0.069, 0.0],  [0.19, 0.38, 0.066, 0.0016]),
    ('#Q',     'gamma_wind=2 + a_BH=5',      47.90,   0.98,  1.75,  50.70, [0.0, 0.076, 0.31, 0.025],    [0.0, 0.028, 0.0046, 1.1e-4], [0.10, 0.036, 0.0],  [0.10, 0.14, 0.32, 0.025]),
    ('#R',     'Chabrier03 + q^+1',          80.50,   1.15,  2.76,  84.40, [0.0, 0.11, 0.53, 0.043],     [0.0, 0.040, 0.0051, 0.0],    [0.17, 0.051, 0.0],  [0.17, 0.20, 0.53, 0.043]),
]

# 2. StarTrack (Ruiter et al. 2011, arXiv:1011.1407, Table 1) starburst DDS rates (SNuM, 50% binarity)
# Evaluated at [0.1, 0.5, 1.0, 3.0, 5.0, 10.0] Gyr
STARTRACK11_T = np.array([0.1, 0.5, 1.0, 3.0, 5.0, 10.0])
STARTRACK11_DDS = [
    ('A1 (alpha*lam=1.0)',    np.array([0.20, 0.16,  0.080,  0.025, 0.012, 0.005])),
    ('A.125 (alpha*lam=0.125)',np.array([1e-4,0.065, 0.025,  1e-4,  0.0,   0.0])),
    ('G1.5 (gamma=1.5)',      np.array([0.020,0.022, 0.0053, 0.002, 0.002, 0.001])),
]

# 3. SeBa SD retention grid (Bours, Toonen & Nelemans 2013, arXiv:1302.2629, Table 1)
# Units: 10^-4 Msun^-1 for (gamma-CE, alpha-CE)
BOURS13_SD = [
    ('NSKH07',  0.59,  1.30),
    ('RBF09',   0.19,  0.35),
    ('Y10',     0.001, 0.001),  # published upper limit <0.001
    ('Islands', 0.73,  1.50),
]

# 4. Maoz, Mannucci & Brandt 2012 (arXiv:1206.0465) Table 2: SDSS-II 3-bin DTD
SDSS_BINS = [(0.0, 0.42), (0.42, 2.4), (2.4, 14.0)]
SDSS_VALS = np.array([140.0, 25.1, 1.83])     # 10^-14 yr^-1 Msun^-1
SDSS_ERRS = np.array([30.0, 6.3, 0.42])

# 5. Friedmann & Maoz 2018 (arXiv:1803.04421) Table 6: 11 independent cluster DTD bins
CLUSTER_11 = np.array([
    [1.9,  35.0, 66.0, 28.0],
    [2.8,  22.0, 26.0, 13.0],
    [3.2,  20.0, 18.0, 15.0],
    [4.1,  12.0, 13.0,  6.0],
    [5.7,   8.0,  7.2,  6.1],
    [6.6,   9.3,  7.2,  6.1],
    [8.4,   5.7,  8.3,  3.7],
    [8.7,   4.5,  1.3,  1.0],
    [9.5,   5.0,  3.4,  2.5],
    [10.3,  3.0,  1.5,  1.1],
    [11.1,  3.3,  1.4,  1.0],
])

# 6. Palicio et al. 2024 (arXiv:2402.16635) Table 1: 26 detections + 1 UL at z=2.1
# Units: 10^-4 yr^-1 Mpc^-3
PALICIO24 = np.array([
    [0.01,   0.183,  0.046,  0.046],
    [0.02,   0.265,  0.055,  0.054],
    [0.024,  0.228,  0.020,  0.020],
    [0.0375, 0.278,  0.115,  0.083],
    [0.073,  0.242,  0.043,  0.034],
    [0.09,   0.290,  0.090,  0.070],
    [0.102,  0.2506, 0.0281, 0.0286],
    [0.1425, 0.254,  0.0392, 0.0280],
    [0.20,   0.348,  0.088,  0.031],
    [0.2525, 0.3455, 0.0794, 0.0284],
    [0.30,   0.369,  0.220,  0.037],
    [0.356,  0.360,  0.062,  0.053],
    [0.407,  0.505,  0.284,  0.140],
    [0.452,  0.4296, 0.057,  0.053],
    [0.55,   0.520,  0.064,  0.065],
    [0.644,  0.602,  0.070,  0.077],
    [0.747,  0.717,  0.078,  0.083],
    [0.802,  0.921,  0.164,  0.152],
    [0.843,  0.674,  0.088,  0.092],
    [0.947,  0.775,  0.123,  0.120],
    [1.05,   0.841,  0.170,  0.189],
    [1.187,  0.857,  0.180,  0.147],
    [1.237,  0.844,  0.197,  0.196],
    [1.558,  0.389,  0.286,  0.106],
    [1.664,  0.590,  0.219,  0.152],
    [2.25,   0.490,  1.050,  0.449],
])
PALICIO24_UL_Z = 2.1
PALICIO24_UL_RATE = 1.07

# 7. Gilfanov & Bogdan 2010 (arXiv:1002.3359) Table 1: 6 early-type galaxies (0.3-0.7 keV)
# (name, L_K [L_Ksun], L_X_obs [erg/s], L_X_pred_100%SD [erg/s])
GB10 = [
    ('M32',       8.5e8,  1.5e36, 7.1e37),
    ('NGC3377',   2.0e10, 4.7e37, 2.7e39),
    ('M31 bulge', 3.7e10, 6.3e37, 2.3e39),
    ('M105',      4.1e10, 8.3e37, 5.5e39),
    ('NGC4278',   5.5e10, 1.5e38, 7.6e39),
    ('NGC3585',   1.5e11, 3.8e38, 1.4e40),
]

# 8. Bogdan & Gilfanov 2010 (arXiv:1009.3475) Table 2: 9 spiral galaxies (0.3-0.7 keV)
# (name, N_H_int [cm^-2], (L_X/L_K)_obs, (L_X/L_K)_pred_100%SD) [erg s^-1 L_Ksun^-1]
BG10_SPIRALS = [
    ('M51',     7.7e20, 4.7e28, 3.1e29),
    ('M74',     3.9e20, 1.7e28, 1.9e29),
    ('M81',     7.8e20, 5.4e27, 1.7e29),
    ('M83',     6.0e20, 4.3e28, 3.1e29),
    ('M94',     4.6e20, 9.5e27, 2.5e29),
    ('M95',     2.1e20, 1.2e28, 3.1e29),
    ('M101',    1.0e21, 1.4e28, 2.8e29),
    ('NGC2403', 2.9e21, 7.4e27, 1.4e28),  # high N_H, weak constraint
    ('NGC3184', 2.7e20, 2.4e28, 3.6e29),
]

# 9. Johansson et al. 2014 (arXiv:1401.1344) Table 3 (PCA retired-galaxy stacks, ~11,500 SDSS galaxies)
# (label, mean_age_Gyr, HeII_Hb_obs, HeII_Hb_err, OIII_Hb_obs)
J14_HEII = [
    ('<4 Gyr PCA',  2.8,  0.075, 0.023, 1.95),
    ('4-6 Gyr PCA', 4.9,  0.089, 0.023, 2.22),
    ('6-9 Gyr PCA', 6.6,  0.087, 0.026, 2.31),
    ('>9 Gyr PCA', 10.7,  0.103, 0.029, 2.32),
]

# Woods & Gilfanov 2013 (arXiv:1302.5911) Fig. 9 (HeIIHb_dm.eps) & Fig. 7 (output_HeIIHb.eps, Delta M = 0)
# Vector-digitized shaded band (-4.0 <= log U <= -3.5; T_eff = 2e5 K, Delta M_SB = 0.3 Msun for f_SD = 1):
#   U35 (upper edge of band, log U = -3.5, matched to J14 [OIII]/Hbeta)
#   U40 (lower edge of band, log U = -4.0, sensitivity check)
WG13_FSD     = np.array([0.0, 0.005, 0.007, 0.009, 0.02, 0.04, 0.06, 0.08, 0.10, 0.20, 0.30]) / 0.30
WG13_3G_U35  = np.array([0.0697, 0.0869, 0.0935, 0.0998, 0.1315, 0.1779, 0.2143, 0.2434, 0.2672, 0.3411, 0.3793])
WG13_3G_U40  = np.array([0.0469, 0.0580, 0.0621, 0.0663, 0.0871, 0.1185, 0.1435, 0.1641, 0.1809, 0.2352, 0.2645])
WG13_10G_U35 = np.array([0.0475, 0.0499, 0.0509, 0.0519, 0.0572, 0.0666, 0.0757, 0.0842, 0.0926, 0.1298, 0.1612])

# 10. Yoon et al. 2026 (arXiv:2604.24846) published DTDs digitized from vector PDF DTD.pdf
# (49 log-spaced bins in Gyr; rates in 10^-4 Msun^-1 Gyr^-1; SD_H = WD+MS + WD+GB;
#  SD_He = WD+He + SD_subMCh; DD = WD+WD + DD_subMCh with >7.6 Gyr tail from Total - WD+WD)
YOON26_DTD_TAU = np.array([
    0.0593, 0.0664, 0.0743, 0.0832, 0.0931, 0.1043, 0.1167, 0.1306, 0.1462, 0.1637, 0.1832,
    0.2051, 0.2296, 0.2570, 0.2877, 0.3221, 0.3605, 0.4036, 0.4518, 0.5057, 0.5661, 0.6337,
    0.7094, 0.7941, 0.8889, 0.9951, 1.1139, 1.2469, 1.3958, 1.5625, 1.7491, 1.9579, 2.1917,
    2.4534, 2.7464, 3.0743, 3.4414, 3.8523, 4.3123, 4.8273, 5.4037, 6.0489, 6.7712, 7.5798,
    8.4849, 9.4980, 10.6322, 11.9018, 13.3229
])
YOON26_DTD_SDH = np.array([
    27.1823, 49.2693, 25.1473, 21.2793, 17.4948, 11.2248,  8.6423,  7.1258,  9.9667, 10.8995, 10.3699,
    11.4691,  8.9077,  8.3974,  7.4778,  8.1665,  9.7943,  9.5423,  7.7950,  6.5458,  4.8880,  3.9414,
     3.3328,  2.4937,  1.5840,  0.9497,  0.6549,  0.8290,  0.7936,  0.4619,  0.3376,  0.3117,  0.2458,
     0.1950,  0.1317,  0.0,     0.0,     0.0,     0.0,     0.0,     0.0,     0.0,     0.0,     0.0,
     0.0,     0.0,     0.0,     0.0,     0.0
]) * 1e-4
YOON26_DTD_SDHE = np.array([
    0.0,    1.7344, 6.3137, 8.0770, 6.8362, 6.3494, 3.1508, 2.1370, 2.8065, 2.5390, 1.4008, 0.9147,
    1.2422, 1.8763, 2.1645, 2.9042, 2.8825, 2.8372, 2.7423, 2.6487, 2.5539, 2.5825, 2.5460, 2.3248,
    2.1106, 1.7109, 1.2389, 0.6648, 0.3530, 0.1929, 0.1276, 0.0,    0.0,    0.0,    0.0,    0.0,
    0.0,    0.0,    0.0,    0.0,    0.0,    0.0,    0.0,    0.0,    0.0,    0.0,    0.0,    0.0,
    0.0
]) * 1e-4
YOON26_DTD_DD = np.array([
    0.0,    0.0,    0.0,    0.0,    0.0,    0.0,    0.0,    0.0,    0.0,    0.0,    0.0,    0.0,
    0.0,    0.0,    0.0,    0.4155, 0.8922, 1.7456, 1.6060, 1.2590, 1.2068, 1.1491, 1.2367, 1.2225,
    0.9890, 1.0885, 1.0937, 1.6700, 1.7442, 1.7041, 1.4367, 1.3534, 1.2092, 1.0674, 1.0837, 0.9573,
    0.9094, 0.8116, 0.6736, 0.6184, 0.5452, 0.5086, 0.4170, 0.3588, 0.3201, 0.2909, 0.2183, 0.1900,
    0.1386
]) * 1e-4

# Yoon et al. 2026 published TNG100+COMPAS cosmic R_vol(z) (Cosmic_crossover.pdf, z=0..5 step 0.1)
YOON26_CC_Z = np.linspace(0.0, 5.0, 51)
YOON26_CC_RSD = np.array([
    0.1056, 0.1422, 0.1800, 0.2188, 0.2589, 0.2997, 0.3409, 0.3822, 0.4234, 0.4647, 0.5044, 0.5424,
    0.5784, 0.6119, 0.6426, 0.6698, 0.6934, 0.7130, 0.7283, 0.7392, 0.7456, 0.7474, 0.7446, 0.7373,
    0.7257, 0.7099, 0.6902, 0.6670, 0.6407, 0.6116, 0.5802, 0.5473, 0.5130, 0.4783, 0.4435, 0.4088,
    0.3748, 0.3425, 0.3119, 0.2834, 0.2573, 0.2336, 0.2124, 0.1935, 0.1766, 0.1611, 0.1462, 0.1311,
    0.1143, 0.0942, 0.0694
])
YOON26_CC_RDD = np.array([
    0.1912, 0.2227, 0.2494, 0.2715, 0.2892, 0.3027, 0.3121, 0.3177, 0.3199, 0.3189, 0.3150, 0.3085,
    0.2998, 0.2892, 0.2771, 0.2636, 0.2491, 0.2340, 0.2183, 0.2025, 0.1869, 0.1712, 0.1561, 0.1415,
    0.1276, 0.1145, 0.1023, 0.0910, 0.0806, 0.0713, 0.0629, 0.0554, 0.0488, 0.0431, 0.0381, 0.0337,
    0.0299, 0.0266, 0.0236, 0.0209, 0.0184, 0.0160, 0.0137, 0.0116, 0.0096, 0.0076, 0.0060, 0.0048,
    0.0042, 0.0045, 0.0060
])

# ==============================================================================
# MODULE 1: SIX-CODE HARMONIZATION, MULTI-GRID SCREENING & FIRST-MT TESTS
# ==============================================================================
print("=" * 78)
print("MODULE 1: SIX-CODE HARMONIZATION, MULTI-GRID SCREENING & FIRST-MT TESTS")
print("=" * 78)

def imf_ktg93(m):
    if m < 0.5: return (m / 0.5)**(-1.3)
    if m < 1.0: return (m / 0.5)**(-2.2)
    return (1.0 / 0.5)**(-2.2) * (m / 1.0)**(-2.7)

def imf_k01(m, gamma_hi=2.3, gamma_lo=1.3):
    if m < 0.08: return (0.08 / 0.5)**(-gamma_lo) * (m / 0.08)**(-0.3)
    if m < 0.5: return (m / 0.5)**(-gamma_lo)
    return (m / 0.5)**(-gamma_hi)

def imf_c03(m):
    if m <= 1.0:
        return (0.158 / (m * np.log(10.0))) * np.exp(-((np.log10(m) - np.log10(0.079))**2) / (2.0 * 0.69**2))
    c1 = (0.158 / np.log(10.0)) * np.exp(-((0.0 - np.log10(0.079))**2) / (2.0 * 0.69**2))
    return c1 * m**(-2.3)

def f_bin_moe17(m):
    return np.clip(0.50 + 0.32 * np.log10(max(m, 0.15)), 0.25, 0.95)

def prog_rate_per_mass(imf_fn, fbin_fn, fclose_val, mmin=0.1, mmax=100.0, m_lo=3.0, m_hi=8.0):
    pts_n = [p for p in (0.5, 1.0) if m_lo < p < m_hi]
    pts_m = [p for p in (0.5, 1.0) if mmin < p < mmax]
    if callable(fclose_val):
        n_prog, _ = quad(lambda m: imf_fn(m) * fclose_val(m), m_lo, m_hi, points=pts_n, limit=200)
    else:
        n_raw, _ = quad(imf_fn, m_lo, m_hi, points=pts_n, limit=200)
        n_prog = n_raw * fclose_val
    m_tot, _ = quad(lambda m: m * (1.0 + 0.5 * fbin_fn(m)) * imf_fn(m), mmin, mmax, points=pts_m, limit=200)
    return n_prog / m_tot

def fc_moe17_mass(m):
    # Moe & Di Stefano (2017) mass-dependent close-binary fraction F_close(a < 10 AU) over 1-8 Msun
    return float(np.interp(np.log10(m), [0.0, 0.30, 0.60, 0.90], [0.20, 0.37, 0.58, 0.70]))

def prog_rate_ms79_egg89(fbin_val, fclose_3_8, mmin=0.1, mmax=100.0):
    # Analytical CDF variable substitution for Eggleton et al. (1989) fit to Miller & Scalo (1979):
    # M(X) = 0.19*X / ((1-X)^0.75 + 0.032*(1-X)^0.25), X ~ Uniform(0,1)
    def M_of_X(X): return 0.19 * X / ((1.0 - X)**0.75 + 0.032 * (1.0 - X)**0.25)
    x_min = brentq(lambda x: M_of_X(x) - mmin, 0.0, 1.0 - 1e-12)
    x_max = brentq(lambda x: M_of_X(x) - mmax, 0.0, 1.0 - 1e-12)
    x_3   = brentq(lambda x: M_of_X(x) - 3.0,  0.0, 1.0 - 1e-12)
    x_8   = brentq(lambda x: M_of_X(x) - 8.0,  0.0, 1.0 - 1e-12)
    n_3_8 = x_8 - x_3
    m_tot, _ = quad(lambda X: M_of_X(X) * (1.0 + 0.5 * fbin_val), x_min, x_max, limit=200)
    return (n_3_8 * fclose_3_8) / m_tot

# Reference Kroupa01+Moe17 and Chabrier03+Moe17 on [0.1, 100] Msun
r_ref_k01 = prog_rate_per_mass(imf_k01, f_bin_moe17, 0.60, 0.1, 100.0)
r_ref_c03 = prog_rate_per_mass(imf_c03, f_bin_moe17, 0.60, 0.1, 100.0)

# Code-specific F_close(a < 10 AU = 2150 Rsun) on each code's published initial distribution
fc_claeys    = 1.0 * np.log10(2150.0 / 5.0) / np.log10(5e6 / 5.0)
fc_seba      = 0.5 * np.log10(2150.0 / 5.0) / np.log10(1e6 / 5.0)
fc_startrack = 0.5 * np.log10(2150.0 / 6.0) / np.log10(1e5 / 6.0)
fc_brussels  = 1.0 * np.log10(2150.0 / 5.0) / np.log10(1e6 / 5.0)
norm_han95   = (1.0 / 1.2) + np.log(5.75e6 / 10.0)
fc_yunnan    = ((1.0 / 1.2) + np.log(2150.0 / 10.0)) / norm_han95

r_claeys    = prog_rate_per_mass(imf_ktg93, lambda m: 1.0, fc_claeys,    0.1,  80.0)
r_seba      = prog_rate_per_mass(imf_ktg93, lambda m: 0.5, fc_seba,      0.1, 100.0)
r_startrack = prog_rate_per_mass(imf_ktg93, lambda m: 0.5, fc_startrack, 0.08,150.0)
r_brussels  = prog_rate_per_mass(imf_ktg93, lambda m: 1.0, fc_brussels,  0.1, 100.0)
r_yunnan    = prog_rate_ms79_egg89(1.0, fc_yunnan, 0.1, 100.0)
r_compas    = r_ref_c03

harm_claeys_k01    = r_ref_k01 / r_claeys
harm_claeys_c03    = r_ref_c03 / r_claeys
harm_seba_k01      = r_ref_k01 / r_seba
harm_seba_c03      = r_ref_c03 / r_seba
harm_startrack_k01 = r_ref_k01 / r_startrack
harm_brussels_k01  = r_ref_k01 / r_brussels
harm_yunnan_k01    = r_ref_k01 / r_yunnan
harm_compas_k01    = r_ref_k01 / r_compas
# All-mass DWD harmonization genuinely integrated over M1 in [1.0, 8.0] Msun (not [3, 8] Msun!)
r_seba_1_8         = prog_rate_per_mass(imf_ktg93, lambda m: 0.5, fc_seba, 0.1, 100.0, m_lo=1.0, m_hi=8.0)
harm_seba_dwd_mw   = prog_rate_per_mass(imf_k01, f_bin_moe17, fc_moe17_mass, 0.1, 100.0, m_lo=1.0, m_hi=8.0) / r_seba_1_8
harm_seba_dwd_042  = prog_rate_per_mass(imf_k01, f_bin_moe17, 0.42,          0.1, 100.0, m_lo=1.0, m_hi=8.0) / r_seba_1_8
seba_dwd_harm_mw   = 2.4e-3 * harm_seba_dwd_mw
seba_dwd_harm_042  = 2.4e-3 * harm_seba_dwd_042
# Convert Maoz+18 / Maoz24 MW rate per present M_* (4.6-6.3e-13 yr^-1 Msun_pres^-1; ZTF 4.8e-13)
# over t_Gal=10 Gyr with Kroupa01/Chabrier03 surviving-mass fraction (1 - R_ret ~ 0.60; MD14 R=0.41):
mw_dwd_form_lo, mw_dwd_form_hi = 4.6e-13 * 1e10 * 0.60, 6.3e-13 * 1e10 * 0.60
ztf_dwd_form = 4.8e-13 * 1e10 * 0.60

six_codes = [
    ("binary_c (Claeys+14 Std)",      fc_claeys,    harm_claeys_k01,    harm_claeys_c03,    0.426, 0.024),
    ("SeBa g-a (Toonen+12/Bours+13)", fc_seba,      harm_seba_k01,      harm_seba_c03,      0.200, 0.073),
    ("SeBa a-a (Toonen+12/Bours+13)", fc_seba,      harm_seba_k01,      harm_seba_c03,      0.330, 0.150),
    ("StarTrack A1 (Ruiter+09/11)",   fc_startrack, harm_startrack_k01, r_ref_c03/r_startrack, 0.400, 0.017),
    ("Brussels a=1 (Mennekens+10)",   fc_brussels,  harm_brussels_k01,  r_ref_c03/r_brussels,  np.nan, 0.370),
    ("Yunnan/BSE (Wang+10)",          fc_yunnan,    harm_yunnan_k01,    r_ref_c03/r_yunnan,    0.580, 0.426),
    ("Yunnan CEW (MP17 WD+MS)",       fc_yunnan,    harm_yunnan_k01,    r_ref_c03/r_yunnan,    np.nan, 0.240),
    ("COMPAS (Yoon+26 global DTD)",   0.600,        harm_compas_k01,    1.000,                 0.759, 0.977),
]
print("1A. Six-code harmonization onto Kroupa01+Moe17 (and Chabrier03+Moe17):")
dd_harm_vals = []
for nm, fc, mk, mc, ydd, ysd in six_codes:
    dd_s = f"{ydd*mk:4.2f}" if not np.isnan(ydd) else "  --"
    if not np.isnan(ydd): dd_harm_vals.append(ydd * mk)
    print(f"  {nm:30s} | F_cl={fc:.3f} | xK01={mk:.2f} (xC03={mc:.2f}) | DD: {ydd if not np.isnan(ydd) else 0:.3f}->{dd_s} | SD: {ysd:.3f}->{ysd*mk:.2f} (10^-3 Msun^-1)")
print(f"  Harmonized DD convergence across 5 codes (K01+Moe17): [{min(dd_harm_vals):.2f}, {max(dd_harm_vals):.2f}]e-3 Msun^-1 (spread {max(dd_harm_vals)/min(dd_harm_vals):.2f}x vs raw 3.80x)")
print(f"  SeBa all-DWD yield harmonized on [1,8] Msun: x{harm_seba_dwd_mw:.2f} (Moe+17 F_close(M1)) -> {seba_dwd_harm_mw*1e3:.2f}e-3, x{harm_seba_dwd_042:.2f} (F_close=0.42) -> {seba_dwd_harm_042*1e3:.2f}e-3 Msun_form^-1")
print(f"    (obs formed-mass equiv at 10 Gyr, 1-R=0.60: Maoz+18 {mw_dwd_form_lo*1e3:.2f}-{mw_dwd_form_hi*1e3:.2f}e-3; ZTF {ztf_dwd_form*1e3:.2f}e-3 Msun_form^-1)")
assert 2.04 < harm_claeys_k01 < 2.10
assert 3.02 < harm_seba_k01 < 3.10
assert mw_dwd_form_lo <= seba_dwd_harm_mw <= mw_dwd_form_hi
assert mw_dwd_form_lo <= seba_dwd_harm_042 <= mw_dwd_form_hi
assert max(dd_harm_vals) / min(dd_harm_vals) < 1.8

# 1B. Multi-grid screening: Claeys+ 2014 (35 variants), StarTrack (Ruiter+11), SeBa SD (Bours+13)
def powerlaw_bin_mean(t1, t2, s, A=0.21):
    if abs(s - 1.0) < 1e-6: return A * np.log(t2 / t1) / (t2 - t1)
    return A * (t2**(1.0 - s) - t1**(1.0 - s)) / ((1.0 - s) * (t2 - t1))

def implied_slope_34(r3, r4):
    if r4 <= 0 or r3 <= 0: return np.nan
    return brentq(lambda s: powerlaw_bin_mean(1.0, 10.0, s) / powerlaw_bin_mean(0.3, 1.0, s) - (r4 / r3), 0.01, 4.0)

passing_claeys = []
claeys_diag = {}
for row in CLAEYS14[2:]:
    code, desc, dd, sdh, sdhe, tot, dd4, sdh4, sdhe3, tot4 = row
    scale = harm_claeys_k01
    if code == '#O1': scale = harm_claeys_k01 / (58.2 / 45.0)
    elif code == '#O2': scale = harm_claeys_k01 / (62.2 / 45.0)
    elif code in ('#O3', '#R'): scale = harm_claeys_c03 / (65.4 / 45.0)
    elif code == '#O4': scale = harm_claeys_k01 / (62.9 / 45.0)
    tot_h = tot * 1e-5 * scale
    r4_h  = tot4[3] * scale
    s_tot = implied_slope_34(tot4[2], tot4[3])
    f_sdh = sdh / tot
    f_sdh_late = sdh4[3] / tot4[3] if tot4[3] > 0 else 0.0
    ok = (0.8e-3 <= tot_h <= 2.2e-3) and (r4_h >= 0.030) and (0.95 <= s_tot <= 1.45) and (f_sdh <= 0.15) and (f_sdh_late <= 0.05)
    claeys_diag[code] = (desc, tot_h, r4_h, s_tot, f_sdh, f_sdh_late, ok)
    if ok: passing_claeys.append(code)

r_a1_drop = 0.023 / 0.0015
r_f1_jump = 133.3 / 0.87
s_a1 = implied_slope_34(0.073, 0.0016)
print(f"\n1B. Multi-grid screening:")
print(f"  Claeys+14 (35 binary_c variants, pre-PCEB CE filter): {len(passing_claeys)}/35 pass ({', '.join(passing_claeys)})")
print(f"    Key MT/CE/retention diagnostics:")
for ck in ['#A1', '#A2', '#B2', '#C', '#D', '#E1', '#E2', '#F1', '#H1', '#H2']:
    desc, th, r4h, st, fh, fhl, ok = claeys_diag[ck]
    print(f"      {ck:4s} ({desc:20s}): Y={th*1e3:.2f}e-3, R_1-10={r4h:.4f} SNuM, s={st:.2f}, f_SDH={fh*100:4.1f}% -> {'PASS' if ok else 'FAIL'}")

print(f"  StarTrack (Ruiter+11 Table 1 DDS, harmonized x{harm_startrack_k01:.2f}):")
for nm, arr in STARTRACK11_DDS:
    vs = arr * harm_startrack_k01
    y_int = _trapz(vs * 1e-3, STARTRACK11_T)
    s_1_10 = -np.log10(vs[5] / vs[2]) if vs[5] > 0 else np.inf
    ok_st = (y_int >= 0.8e-3) and (vs[5] >= 0.008) and (0.95 <= s_1_10 <= 1.45)
    print(f"    {nm:26s}: R(1,5,10Gyr)=({vs[2]:.3f},{vs[4]:.4f},{vs[5]:.4f}) SNuM, Y_0.1-10={y_int*1e3:.2f}e-3, s(1-10)={s_1_10:4.2f} -> {'PASS' if ok_st else 'FAIL'}")

print(f"  SeBa SD retention span (Bours+13 Table 1, harmonized x{harm_seba_k01:.2f}):")
for nm, yg, ya in BOURS13_SD:
    pfx = "<" if nm == 'Y10' else " "
    print(f"    {nm:10s}: gamma-CE={pfx}{yg*harm_seba_k01*0.1:.4f}e-3, alpha-CE={pfx}{ya*harm_seba_k01*0.1:.4f}e-3 Msun^-1")
assert len(passing_claeys) == 18
assert not claeys_diag['#A1'][6] and not claeys_diag['#C'][6] and not claeys_diag['#D'][6] and not claeys_diag['#H2'][6] and not claeys_diag['#F1'][6]
assert claeys_diag['#H1'][6] and claeys_diag['#E1'][6] and claeys_diag['#B2'][6]
assert abs(r_a1_drop - 15.33) < 0.1 and abs(r_f1_jump - 153.2) < 0.5

# 1C. Direct analytical tests of first mass-transfer orbital evolution
print("\n1C. Analytical tests of first mass-transfer phase:")
M1i, M2i, M1f, Pi = 4.0, 3.6, 0.65, 5.0
def eggleton_rL(q):
    q13 = q**(1.0 / 3.0)
    q23 = q13 * q13
    return 0.49 * q23 / (0.6 * q23 + np.log(1.0 + q13))

def pf_mennekens(beta, eta=2.3):
    M2f = M2i + beta * (M1i - M1f)
    if beta == 1.0:
        pr = ((M1i * M2i) / (M1f * M2f))**3
    elif beta == 0.0:
        pr = ((M1f + M2f) / (M1i + M2i)) * (M1f / M1i)**(3.0 * (np.sqrt(eta) - 1.0)) * np.exp(3.0 * np.sqrt(eta) * (M1f - M1i) / M2i)
    else:
        pr = ((M1f + M2f) / (M1i + M2i)) * (M1f / M1i)**(3.0 * (np.sqrt(eta) * (1.0 - beta) - 1.0)) * (M2f / M2i)**(-3.0 * (np.sqrt(eta) * (1.0 - beta) / beta + 1.0))
    pf = Pi * pr
    af = (74.505 * (M1f + M2f) * pf**2)**(1.0 / 3.0)
    return pf, af, M2f

def pf_iso_reemission(beta):
    M2f = M2i + beta * (M1i - M1f)
    ai = (74.505 * (M1i + M2i) * Pi**2)**(1.0 / 3.0)
    def integrand(m1):
        m2 = M2i + beta * (M1i - m1)
        mt = m1 + m2
        return 2.0 * (1.0 - beta) * (m1 / (m2 * mt)) - 2.0 / m1 + 2.0 * beta / m2 + (1.0 - beta) / mt
    val, _ = quad(integrand, M1i, M1f, epsabs=1e-12, epsrel=1e-12)
    af = ai * np.exp(val)
    pf = np.sqrt(af**3 / (74.505 * (M1f + M2f)))
    return pf, af, M2f

print("  Stable 1st RLOF (Mennekens+10 canonical 4.0+3.6 Msun, P_i=5.0 d -> M1f=0.65 Msun):")
for beta in [1.0, 0.9, 0.8, 0.5, 0.0]:
    pf_l2, af_l2, m2f = pf_mennekens(beta, eta=2.3)
    rL2_l2 = af_l2 * eggleton_rL(m2f / M1f)
    pf_is, af_is, _   = pf_iso_reemission(beta)
    r_zams = m2f**0.72
    st_l2 = "MERGES" if rL2_l2 < 1.5 * r_zams else "WIDE"
    print(f"    beta={beta:.1f} | L2-loss(eta=2.3): P_f={pf_l2:6.2f} d, a_f={af_l2:5.1f} Rsun ({st_l2:6s}) | Iso-reem(gamma=Md/Ma): P_f={pf_is:6.2f} d, a_f={af_is:5.1f} Rsun")
assert abs(pf_iso_reemission(1.0)[0] - pf_mennekens(1.0)[0]) < 1e-10
assert pf_mennekens(1.0)[0] > 155.0 and pf_mennekens(0.5)[1] < 10.0 and pf_iso_reemission(0.0)[1] > 240.0

print("  First-CE gamma-algorithm (Nelemans+00 / Woods+12 Eq. 4) vs Webbink alpha-CE (alpha*lam=1):")
for lbl, Md, Mc, Ma in [("4.0+3.6 -> 0.65+3.6 Msun (CO-WD)", 4.0, 0.65, 3.6),
                        ("2.0+1.5 -> 0.40+1.5 Msun (He-WD)", 2.0, 0.40, 1.5)]:
    qf, q1 = Mc / Md, Ma / Md
    A = np.sqrt((q1 + qf) / (1.0 + q1)) / qf
    B = ((1.0 - qf) / (1.0 + q1)) * A
    rL = eggleton_rL(Md / Ma)
    af_alpha = 1.0 / ((2.0 * Md * (Md - Mc)) / (1.0 * rL * Mc * Ma) + Md / Mc)
    g15, g175 = (A - 1.5 * B)**2, (A - 1.75 * B)**2
    d15, d175 = -2.0 * B * (A - 1.5 * B), -2.0 * B * (A - 1.75 * B)
    print(f"    {lbl:34s}: alpha-CE a_f/a_i={af_alpha:.4f} ({1/af_alpha:.0f}x shrink) | gamma=1.50->a_f/a_i={g15:.2f} (d/dg={d15:.2f}), gamma=1.75->{g175:.2f} (d/dg={d175:.2f})")
assert g15 > 1.0 and af_alpha < 0.04

# ==============================================================================
# MODULE 2: DWD-TO-DTD SLOPE BRIDGE & MASS-DEPENDENT COMMON-ENVELOPE WINDOW
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 2: DWD-TO-DTD SLOPE BRIDGE & MASS-DEPENDENT COMMON-ENVELOPE WINDOW")
print("=" * 78)

alpha_sep, alpha_sep_stat, alpha_sep_sys = -1.30, 0.15, 0.05
s_dwd = (3.0 - alpha_sep) / 4.0
s_dwd_stat = alpha_sep_stat / 4.0
s_dwd_sys = alpha_sep_sys / 4.0
s_dwd_tot = np.hypot(s_dwd_stat, s_dwd_sys)
print(f"Maoz+18 alpha_sep=-1.30 +/- 0.15 (+0.05 sys) -> s_DWD = {s_dwd:.3f} +/- {s_dwd_stat:.3f} (-{s_dwd_sys:.3f} sys)")
for nm, val, err in [
    ("Maoz & Graur 2017 volumetric", 1.07, 0.09),
    ("Maoz & Graur 2017 field avg",  1.13, 0.06),
    ("Wiseman+ 2021 DES",            1.13, 0.05),
    ("Freundlich & Maoz 2021 clust", 1.09, 0.135),
]:
    z_sig = abs(val - s_dwd) / np.hypot(err, s_dwd_tot)
    print(f"  vs {nm:30s}: {val:.2f} +/- {err:.3f} ({z_sig:.2f} sigma)")
    assert z_sig < 1.0

G_SI, C_SI, MSUN, RSUN, YR = 6.67430e-11, 2.99792458e8, 1.98847e30, 6.957e8, 3.15576e7

def t_gw_gyr(a_rsun, m1_msun, m2_msun):
    a = a_rsun * RSUN
    m1, m2 = m1_msun * MSUN, m2_msun * MSUN
    return (5.0 / 256.0) * (C_SI**5 / G_SI**3) * (a**4 / (m1 * m2 * (m1 + m2))) / (YR * 1e9)

def a_final_ce(a_i, M_d, M_c, M_2, alpha_ce, lam_ce):
    M_env = M_d - M_c
    R_d = eggleton_rL(M_d / M_2) * a_i
    return 1.0 / ((2.0 * M_d * M_env) / (alpha_ce * lam_ce * R_d * M_c * M_2) + (M_d / (M_c * a_i)))

def lambda_ce_claeys(M, logL, R, R_zams, M_env, stage, lam_ion=0.0, fix_A4=True):
    lam2 = 0.42 * (R_zams / R)**0.4
    if stage in ('HG', 'GB'):
        lam1 = min(0.80, 3.0 / (2.4 + M**(-1.5)) - 0.15 * logL)
        a = min(-0.5, 1.2 * (np.log10(M) - 0.25)**2 - 0.7)
        d = max(0.0, min(0.15, 0.15 - 0.25 * np.log10(M)))
    else:
        c_lim = 0.9 if fix_A4 else -0.9
        lam3 = min(c_lim, 0.58 + 0.75 * np.log10(M)) - 0.08 * logL
        if stage in ('CHeB', 'E-AGB'):
            lam1 = min(0.8, 1.25 - 0.15 * logL, lam3)
        else:
            lam1 = min(1.0, max(-3.5 - 0.75 * np.log10(M) + logL, lam3))
        a = max(-0.5, -0.2 - np.log10(M))
        d = 0.0
    b = max(1.5, 3.0 - 5.0 * np.log10(M))
    c = max(3.7 + 1.6 * np.log10(M), 3.3 + 2.1 * np.log10(M))
    denom = a + np.arctan(b * (c - logL)) + d * (logL - 2.0)
    lam5 = 1.0 / denom if denom > 1e-4 else 100.0
    lam4 = max(min(lam5, 100.0), lam1)
    lam1_eff = lam1 + lam_ion * (lam4 - lam1)
    if M_env <= 0: return 2.0 * lam2
    if M_env < 1.0: return 2.0 * (lam2 + (M_env**0.5) * (lam1_eff - lam2))
    return 2.0 * lam1_eff

lam_typo = lambda_ce_claeys(3.5, 3.3, 120.0, 2.2, 2.75, 'E-AGB', 0.0, fix_A4=False)
lam_fix  = lambda_ce_claeys(3.5, 3.3, 120.0, 2.2, 2.75, 'E-AGB', 0.0, fix_A4=True)
print(f"Claeys+14 Eq. A.4 sign-typo check (3.5 Msun E-AGB): literal(-0.9)={lam_typo:.2f} vs fixed(+0.9)={lam_fix:.2f}")
assert lam_typo < 0.0 and 1.0 < lam_fix < 2.0

# Donor-mass-dependent compatibility grid in (alpha_ce, lambda_ion) including 3.5 Msun!
alphas = np.linspace(0.05, 1.20, 231)
lions  = np.linspace(0.00, 1.00, 201)
AA, LL = np.meshgrid(alphas, lions)

pairs = [
    ("RGB 1.4 (logL=2.2)", (1.4, 2.2, 28.0, 1.3, 1.02, 'GB'), "TP-AGB 3.5 (logL=3.8)", (3.5, 3.8, 250.0, 2.2, 2.78, 'TP-AGB')),
    ("RGB 1.4 (logL=2.2)", (1.4, 2.2, 28.0, 1.3, 1.02, 'GB'), "TP-AGB 4.0 (logL=3.9)", (4.0, 3.9, 280.0, 2.4, 3.15, 'TP-AGB')),
    ("RGB 1.4 (logL=2.2)", (1.4, 2.2, 28.0, 1.3, 1.02, 'GB'), "TP-AGB 5.0 (logL=4.2)", (5.0, 4.2, 420.0, 2.7, 4.05, 'TP-AGB')),
    ("RGB 1.4 (logL=2.2)", (1.4, 2.2, 28.0, 1.3, 1.02, 'GB'), "TP-AGB 6.0 (logL=4.4)", (6.0, 4.4, 550.0, 3.0, 4.90, 'TP-AGB')),
    ("RGB 1.2 (logL=2.0)", (1.2, 2.0, 20.0, 1.1, 0.85, 'GB'), "TP-AGB 5.0 (logL=4.2)", (5.0, 4.2, 420.0, 2.7, 4.05, 'TP-AGB')),
    ("RGB 1.8 (logL=2.6)", (1.8, 2.6, 50.0, 1.6, 1.35, 'GB'), "TP-AGB 5.0 (logL=4.2)", (5.0, 4.2, 420.0, 2.7, 4.05, 'TP-AGB')),
]

joint_rgb14_all_agb = np.ones_like(AA, dtype=bool)
joint_all_6 = np.ones_like(AA, dtype=bool)
print("Donor-mass-dependent (alpha_CE, lam_ion) overlap [a*l_RGB in [0.25,0.60], a*l_AGB in [1.00,2.50]]:")
for idx, (r_lbl, rp, a_lbl, ap) in enumerate(pairs):
    l_rgb = np.array([lambda_ce_claeys(*rp, li) for li in lions])[:, None]
    l_agb = np.array([lambda_ce_claeys(*ap, li) for li in lions])[:, None]
    ok = (AA * l_rgb >= 0.25) & (AA * l_rgb <= 0.60) & (AA * l_agb >= 1.00) & (AA * l_agb <= 2.50)
    assert not np.any(ok[0, :]), f"Unexpected lam_ion=0 overlap for {r_lbl} vs {a_lbl}"
    assert np.any(ok), f"Expected pairwise overlap for {r_lbl} vs {a_lbl}"
    joint_all_6 &= ok
    if idx < 4:
        joint_rgb14_all_agb &= ok
    print(f"  {r_lbl} vs {a_lbl}: lam_ion=0 ok=False | alpha=[{AA[ok].min():.2f},{AA[ok].max():.2f}], lam_ion=[{LL[ok].min():.2f},{LL[ok].max():.2f}] (max ratio {l_agb[-1,0]/l_rgb[-1,0]:.2f}x)")

assert np.any(joint_rgb14_all_agb) and not np.any(joint_all_6)
print(f"  Joint intersection (fixed 1.4 Msun RGB vs ALL 3.5-6.0 Msun TP-AGB): alpha=[{AA[joint_rgb14_all_agb].min():.2f},{AA[joint_rgb14_all_agb].max():.2f}], lam_ion=[{LL[joint_rgb14_all_agb].min():.2f},{LL[joint_rgb14_all_agb].max():.2f}]")
print(f"  Joint intersection (ALL 6 pairs incl. 1.8 Msun RGB + 3.5-4.0 Msun AGB): EMPTY (window is NOT universal!)")

# 2nd-CE pre-CE 1-10 Gyr merger window for 5.0 Msun and 3.5 Msun TP-AGB CO-WD donors
for m_lbl, Md, Mc, Mwd, logL, R, Rz, Rmax, ai_test in [
    ("5.0 Msun TP-AGB (Mc=0.90, Mwd1=0.80)", 5.0, 0.90, 0.80, 4.2, 420.0, 2.7, 600.0, 300.0),
    ("3.5 Msun TP-AGB (Mc=0.72, Mwd1=0.70)", 3.5, 0.72, 0.70, 3.8, 250.0, 2.2, 320.0, 170.0),
]:
    a_max = Rmax / eggleton_rL(Md / Mwd)
    print(f"\n2nd-CE pre-CE 1-10 Gyr window for {m_lbl} (a_i,max_RLOF={a_max:.0f} Rsun):")
    for lbl, ace, li in [
        ("Claeys #A1    (a=0.20, li=0.00)", 0.20, 0.00),
        ("PCEB naive    (a=0.25, li=0.00)", 0.25, 0.00),
        ("Claeys Std    (a=1.00, li=0.00)", 1.00, 0.00),
        ("Mod-rec       (a=0.25, li=0.55)", 0.25, 0.55),
        ("High-rec      (a=0.20, li=0.90)", 0.20, 0.90),
    ]:
        l_agb = lambda_ce_claeys(Md, logL, R, Rz, Md - Mc, 'TP-AGB', li)
        l_rgb14 = lambda_ce_claeys(1.4, 2.2, 28.0, 1.3, 1.02, 'GB', li)
        af = a_final_ce(ai_test, Md, Mc, Mwd, ace, l_agb)
        tgw = t_gw_gyr(af, Mc, Mwd)
        ai_1  = brentq(lambda ai: t_gw_gyr(a_final_ce(ai, Md, Mc, Mwd, ace, l_agb), Mc, Mwd) - 1.0, 5.0, 1e5)
        ai_10 = brentq(lambda ai: t_gw_gyr(a_final_ce(ai, Md, Mc, Mwd, ace, l_agb), Mc, Mwd) - 10.0, 5.0, 1e5)
        dlog = max(0.0, np.log10(min(ai_10, a_max) / min(ai_1, a_max)))
        print(f"  {lbl:32s} | a*l_RGB1.4={ace*l_rgb14:.2f}, a*l_AGB={ace*l_agb:.2f} | t_GW({ai_test:.0f})={tgw:6.3f} Gyr | a_i(1-10)=[{ai_1:4.0f},{ai_10:4.0f}] ({dlog:.2f} dex)")
        if 'A1' in lbl:
            assert dlog < 0.16 and tgw < 0.05
        if 'High-rec' in lbl:
            assert 0.25 <= ace * l_rgb14 <= 0.60 and 1.00 <= ace * l_agb <= 2.50 and abs(dlog - 0.25) < 0.01

# ==============================================================================
# MODULE 3: DIMENSIONLESS DWD MERGER EFFICIENCY & MULTI-POPULATION SCALINGS
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 3: DIMENSIONLESS DWD MERGER EFFICIENCY & MULTI-POPULATION SCALINGS")
print("=" * 78)

r_ia_wd, r_ia_wd_err = 1.7e-12, 0.2e-12
r_m_wd, r_m_wd_err   = 9.7e-12, 1.1e-12
f_m2ia = r_ia_wd / r_m_wd
f_m2ia_err = f_m2ia * np.hypot(r_ia_wd_err / r_ia_wd, r_m_wd_err / r_m_wd)
f_m2ia_ztf = 1.1e-13 / 4.8e-13

seba_ga_supCh, seba_ga_allCO, seba_ga_COHe = 2.0e-4 / 2.4e-3, 8.3e-4 / 2.4e-3, 1.6e-3 / 2.4e-3
f_sub_ga_0   = 1.0 - seba_ga_supCh / f_m2ia
f_sub_ga_15  = 1.0 - seba_ga_supCh / (0.85 * f_m2ia)
f_sub_ztf_0  = 1.0 - seba_ga_supCh / f_m2ia_ztf
f_sub_ztf_15 = 1.0 - seba_ga_supCh / (0.85 * f_m2ia_ztf)
print(f"IMF-independent MW f_merger->Ia: SDSS+SPY={f_m2ia*100:.2f}% +/- {f_m2ia_err*100:.2f}% | ZTF={f_m2ia_ztf*100:.2f}%")
print(f"SeBa gamma-alpha: super-M_Ch={seba_ga_supCh*100:.2f}%, all CO+CO={seba_ga_allCO*100:.2f}%, CO+(CO+He)={seba_ga_COHe*100:.2f}%")
print(f"  Min sub-M_Ch share of DD (0% AIC): f_SD=0% -> {f_sub_ga_0*100:.1f}% (ZTF {f_sub_ztf_0*100:.1f}%); f_SD=15% -> {f_sub_ga_15*100:.1f}% (ZTF {f_sub_ztf_15*100:.1f}%)")
assert f_sub_ga_15 > 0.43 and f_sub_ga_0 > 0.52 and f_sub_ztf_0 > 0.63

def cluster_ratios(ghi=2.3, glo=1.3):
    n38  = quad(lambda m: imf_k01(m, ghi, glo), 3.0, 8.0)[0]
    mtot = quad(lambda m: m * imf_k01(m, ghi, glo), 0.08, 100.0)[0]
    nto  = quad(lambda m: imf_k01(m, ghi, glo), 0.88, 1.05)[0]
    return n38 / mtot, n38 / nto

c0_m, c0_l = cluster_ratios(2.3, 1.3)
gamma_cl = brentq(lambda g: cluster_ratios(g, 1.3)[1] / c0_l - (3.1 / 1.3), 1.3, 2.3)
rm_cl, rl_cl = cluster_ratios(gamma_cl, 1.3)
rm_peak, _   = cluster_ratios(2.00, 1.3)
rm_bl, rl_bl = cluster_ratios(2.3, 0.0)
print(f"Cluster vs Field (Freundlich & Maoz 2021: 2.38x at slope -1.09):")
print(f"  Top-heavy Gamma={gamma_cl:.2f}: per true formed mass={rm_cl/c0_m:.2f}x (max {rm_peak/c0_m:.2f}x at Gamma=2.00); per 10 Gyr turnoff light={rl_cl/c0_l:.2f}x")
print(f"  Bottom-light g_lo=0.00:     per true formed mass={rm_bl/c0_m:.2f}x; per 10 Gyr turnoff light={rl_bl/c0_l:.2f}x")
assert abs(gamma_cl - 1.74) < 0.02 and rm_peak / c0_m < 1.15 and abs(rl_bl / c0_l - 1.0) < 1e-6

feh_m19 = np.array([-3.0, -1.0, -0.2, 0.5])
fc_m19  = np.array([0.53, 0.40, 0.24, 0.10])
boost_bin = np.interp(-1.5, feh_m19, fc_m19) / np.interp(0.0, feh_m19, fc_m19)
comb_lo, comb_hi = 1.30 * 1.50, 1.60 * boost_bin
print(f"Low-Z dSph ([Fe/H]=-1.5 vs 0): Moe+19 F_close={boost_bin:.2f}x * Toonen+12 SE(1.30-1.60x) -> DD boost {comb_lo:.2f}-{comb_hi:.2f}x (Z^-{np.log10(comb_lo)/1.5:.2f} to -{np.log10(comb_hi)/1.5:.2f})")
assert 1.9 < comb_lo < 2.0 and 3.4 < comb_hi < 3.5

# ==============================================================================
# MODULE 4: YOON+ 2026 PUBLISHED DTD ANALYSIS & CROSSOVER PRESCRIPTION SENSITIVITY
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 4: YOON+ 2026 (2604.24846) PUBLISHED DTDs & CROSSOVER SENSITIVITY")
print("=" * 78)

# Planck 2015 / TNG100 cosmology (Yoon+ 2026 Sec. 2.1 parameters)
H0_P15_GYR, OM_P15, OL_P15 = 67.74 * 1.0227e-3, 0.3089, 0.6911
def cosmic_time_p15(z):
    val, _ = quad(lambda zp: 1.0 / ((1.0 + zp) * np.sqrt(OM_P15 * (1.0 + zp)**3 + OL_P15)), z, np.inf)
    return val / H0_P15_GYR

z_g_p15 = np.concatenate([np.linspace(0.0, 2.0, 400), np.linspace(2.01, 15.0, 400)])
t_g_p15 = np.array([cosmic_time_p15(z) for z in z_g_p15])
def z_of_t_p15(t_arr): return np.interp(t_arr, t_g_p15[::-1], z_g_p15[::-1])

def csfr_mf17(z): return 0.010 * (1.0 + z)**2.6 / (1.0 + ((1.0 + z) / 3.2)**6.2)
def csfr_md14(z): return 0.66 * 0.015 * (1.0 + z)**2.7 / (1.0 + ((1.0 + z) / 2.9)**5.6)

def eval_yoon_tab(tau, arr):
    tau = np.asarray(tau, dtype=float)
    return np.interp(tau, YOON26_DTD_TAU, arr, left=0.0, right=0.0)

def dtd_dd_norm(tau, s=1.08, tmin=0.045, tmax=13.5):
    tau = np.asarray(tau, dtype=float)
    out = np.zeros_like(tau)
    m = (tau >= tmin) & (tau <= tmax)
    norm = np.log(tmax / tmin) if abs(s - 1.0) < 1e-6 else (tmax**(1.0 - s) - tmin**(1.0 - s)) / (1.0 - s)
    out[m] = (tau[m]**(-s)) / norm
    return out

# 4A. Published Yoon+26 DTD yields and prompt (<1 Gyr) fraction vs continuous tau^-1.08 DD
Y_y_sdh  = _trapz(YOON26_DTD_SDH,  YOON26_DTD_TAU)
Y_y_sdhe = _trapz(YOON26_DTD_SDHE, YOON26_DTD_TAU)
Y_y_sd   = Y_y_sdh + Y_y_sdhe
Y_y_dd   = _trapz(YOON26_DTD_DD,   YOON26_DTD_TAU)
m_lt1    = YOON26_DTD_TAU <= 1.0
f_sd_lt1 = _trapz((YOON26_DTD_SDH + YOON26_DTD_SDHE)[m_lt1], YOON26_DTD_TAU[m_lt1]) / Y_y_sd
f_dd_lt1 = _trapz(YOON26_DTD_DD[m_lt1], YOON26_DTD_TAU[m_lt1]) / Y_y_dd
t_pl_chk = np.geomspace(0.045, 13.5, 2000)
f_pl_lt1 = _trapz(dtd_dd_norm(t_pl_chk[t_pl_chk <= 1.0], 1.08), t_pl_chk[t_pl_chk <= 1.0])
print(f"Yoon+26 published global DTD (DTD.pdf): Y_SD={Y_y_sd*1e3:.3f}e-3 (SD_H={Y_y_sdh*1e3:.3f}, SD_He={Y_y_sdhe*1e3:.3f}), Y_DD={Y_y_dd*1e3:.3f}e-3 Msun^-1")
print(f"  Prompt (<1 Gyr) share: Yoon+26 SD={f_sd_lt1*100:.1f}%, Yoon+26 DD={f_dd_lt1*100:.1f}% vs continuous tau^-1.08 DD={f_pl_lt1*100:.1f}%")
assert f_dd_lt1 < 0.15 and f_pl_lt1 > 0.55

# 4B. Published Yoon+26 TNG100+COMPAS cosmic R_vol(z) (Cosmic_crossover.pdf) vs Palicio+24
y_cc_tot = YOON26_CC_RSD + YOON26_CC_RDD
y_cc_fsd = YOON26_CC_RSD / y_cc_tot
z_pal = PALICIO24[:, 0]
def palicio_chi2(r_pred_26, r_pred_ul=None):
    obs = PALICIO24[:, 1]
    sig = np.where(r_pred_26 >= obs, PALICIO24[:, 2], PALICIO24[:, 3])
    c2 = np.sum(((r_pred_26 - obs) / sig)**2)
    if r_pred_ul is not None and r_pred_ul > PALICIO24_UL_RATE:
        c2 += ((r_pred_ul - PALICIO24_UL_RATE) / 0.25)**2
    return c2

def find_zcross(z_arr, fsd_arr):
    idx = np.where(fsd_arr >= 0.5)[0]
    if len(idx) == 0: return np.nan
    j = idx[0]
    if j == 0: return float(z_arr[0])
    return float(z_arr[j - 1] + (0.5 - fsd_arr[j - 1]) / (fsd_arr[j] - fsd_arr[j - 1]) * (z_arr[j] - z_arr[j - 1]))

zc_pub = find_zcross(YOON26_CC_Z, y_cc_fsd)
r_cc_pal = np.interp(z_pal, YOON26_CC_Z, y_cc_tot)
c2_cc_pal = palicio_chi2(r_cc_pal)
print(f"Yoon+26 published TNG100+COMPAS R_vol(z) (Cosmic_crossover.pdf):")
print(f"  R_tot(0)={y_cc_tot[0]:.3f}, peak={y_cc_tot.max():.3f} at z={YOON26_CC_Z[np.argmax(y_cc_tot)]:.1f} | f_SD(0)={y_cc_fsd[0]*100:.1f}%, z_cross={zc_pub:.2f} | vs Palicio+24: chi2/26={c2_cc_pal/26:.2f} (mean ratio {np.mean(r_cc_pal/PALICIO24[:,1])*100:.1f}%)")
assert abs(zc_pub - 0.51) < 0.03

# 4C. Convolving published Yoon+26 DTDs vs continuous tau^-1.08 DD against Palicio+24 + SDSS-II
def bin_mean_1e14_fn(fn, t1, t2):
    tg = np.linspace(max(t1, 0.001), min(t2, 13.5), 2000)
    return (_trapz(fn(tg), tg) / (t2 - t1)) * 1e5

sdss_y_sdh  = np.array([bin_mean_1e14_fn(lambda t: eval_yoon_tab(t, YOON26_DTD_SDH),  a, b) for a, b in SDSS_BINS])
sdss_y_sdhe = np.array([bin_mean_1e14_fn(lambda t: eval_yoon_tab(t, YOON26_DTD_SDHE), a, b) for a, b in SDSS_BINS])
sdss_y_dd   = np.array([bin_mean_1e14_fn(lambda t: eval_yoon_tab(t, YOON26_DTD_DD),   a, b) for a, b in SDSS_BINS])
sdss_pl_dd  = np.array([bin_mean_1e14_fn(lambda t: 1e-3 * dtd_dd_norm(t, 1.08),      a, b) for a, b in SDSS_BINS])

c2_sdss_yraw = np.sum(((sdss_y_sdh + sdss_y_sdhe + sdss_y_dd - SDSS_VALS) / SDSS_ERRS)**2)
print(f"Yoon+26 published DTD vs SDSS-II 3 bins: pred={np.round(sdss_y_sdh+sdss_y_sdhe+sdss_y_dd, 2)} (obs {SDSS_VALS}) -> chi2_SDSS={c2_sdss_yraw:.1f}")

def conv_p15(z_eval, csfr_fn, dtd_fn):
    out = np.zeros(len(z_eval))
    for i, z in enumerate(z_eval):
        tz = cosmic_time_p15(z)
        if tz <= 0.06: continue
        tau = np.geomspace(0.04, tz - 0.005, 800)
        sfr = csfr_fn(z_of_t_p15(tz - tau))
        out[i] = _trapz(sfr * dtd_fn(tau), tau) * 1e4
    return out

z_scan = np.linspace(0.0, 5.0, 101)
for cname, cfn in [("MD14 (0.66*Sal)", csfr_md14), ("MF17 (K01)", csfr_mf17)]:
    R_sdh_p  = conv_p15(z_pal,  cfn, lambda t: eval_yoon_tab(t, YOON26_DTD_SDH))
    R_sdhe_p = conv_p15(z_pal,  cfn, lambda t: eval_yoon_tab(t, YOON26_DTD_SDHE))
    R_dd_p   = conv_p15(z_pal,  cfn, lambda t: eval_yoon_tab(t, YOON26_DTD_DD))
    R_pl_p   = conv_p15(z_pal,  cfn, lambda t: 1e-3 * dtd_dd_norm(t, 1.08))
    R_sdh_s  = conv_p15(z_scan, cfn, lambda t: eval_yoon_tab(t, YOON26_DTD_SDH))
    R_sdhe_s = conv_p15(z_scan, cfn, lambda t: eval_yoon_tab(t, YOON26_DTD_SDHE))
    R_dd_s   = conv_p15(z_scan, cfn, lambda t: eval_yoon_tab(t, YOON26_DTD_DD))
    R_pl_s   = conv_p15(z_scan, cfn, lambda t: 1e-3 * dtd_dd_norm(t, 1.08))

    # (1) Raw published Yoon+26 DTD convolved with CSFRD
    fsd_raw = (R_sdh_s + R_sdhe_s) / np.maximum(R_sdh_s + R_sdhe_s + R_dd_s, 1e-12)
    fsh0_raw = R_sdh_s[0] / (R_sdh_s[0] + R_sdhe_s[0] + R_dd_s[0])
    zc_raw = find_zcross(z_scan, fsd_raw)
    c2_raw = palicio_chi2(R_sdh_p + R_sdhe_p + R_dd_p)

    # (2) Yoon+26 published DTD shapes, freely rescaled (k_SD, k_DD) to Palicio+24 + SDSS-II (29 obs)
    def obj_yfree(u):
        ksd, kdd = u
        if ksd < 0 or kdd < 0: return 1e12
        return palicio_chi2(ksd*(R_sdh_p + R_sdhe_p) + kdd*R_dd_p) + np.sum(((ksd*(sdss_y_sdh+sdss_y_sdhe) + kdd*sdss_y_dd - SDSS_VALS)/SDSS_ERRS)**2)
    rf = minimize(obj_yfree, [0.85, 0.60], method='Nelder-Mead')
    ksd_f, kdd_f = rf.x
    fsd_f = (ksd_f*(R_sdh_s + R_sdhe_s)) / np.maximum(ksd_f*(R_sdh_s + R_sdhe_s) + kdd_f*R_dd_s, 1e-12)
    zc_f = find_zcross(z_scan, fsd_f)

    # (3) Yoon+26 published shapes + unobscured spiral SSS cap f_SD,H(z=0) <= 15% (letting SD_He adjust freely)
    def obj_ysss(u):
        ksh, kshe, kdd = u
        return palicio_chi2(ksh*R_sdh_p + kshe*R_sdhe_p + kdd*R_dd_p) + np.sum(((ksh*sdss_y_sdh + kshe*sdss_y_sdhe + kdd*sdss_y_dd - SDSS_VALS)/SDSS_ERRS)**2)
    cons_ysss = {'type': 'ineq', 'fun': lambda u: 0.15*(u[1]*R_sdhe_s[0] + u[2]*R_dd_s[0]) - 0.85*u[0]*R_sdh_s[0]}
    rs = min(
        [minimize(obj_ysss, st, method='SLSQP', bounds=[(0, 5), (0, 10), (0, 5)], constraints=cons_ysss, options={'ftol': 1e-10})
         for st in ([0.4, 1.8, 0.6], [0.2, 2.5, 0.5], [0.5, 1.0, 0.5])],
        key=lambda r: r.fun
    )
    k1, k2, k3 = rs.x
    fsd_s = (k1*R_sdh_s + k2*R_sdhe_s) / np.maximum(k1*R_sdh_s + k2*R_sdhe_s + k3*R_dd_s, 1e-12)
    zc_s = find_zcross(z_scan, fsd_s)

    # (4) Continuous tau^-1.08 DD + Yoon+26 SD shape fitted freely to the same 29 obs!
    def obj_plfree(u):
        ksd, ydd_m = u
        if ksd < 0 or ydd_m < 0: return 1e12
        return palicio_chi2(ksd*(R_sdh_p + R_sdhe_p) + ydd_m*R_pl_p) + np.sum(((ksd*(sdss_y_sdh+sdss_y_sdhe) + ydd_m*sdss_pl_dd - SDSS_VALS)/SDSS_ERRS)**2)
    rp = minimize(obj_plfree, [0.1, 1.2], method='Nelder-Mead')
    ksd_p, ydd_p = rp.x
    fsd_p = (ksd_p*(R_sdh_s + R_sdhe_s)) / np.maximum(ksd_p*(R_sdh_s + R_sdhe_s) + ydd_p*R_pl_s, 1e-12)
    zc_p = find_zcross(z_scan, fsd_p)

    # (5) Pure continuous tau^-1.08 DD fitted to same 29 obs
    r_pdd = minimize(lambda u: palicio_chi2(u[0]*R_pl_p) + np.sum(((u[0]*sdss_pl_dd - SDSS_VALS)/SDSS_ERRS)**2), [1.2], method='Nelder-Mead')

    print(f"  --- CSFRD: {cname} ---")
    print(f"    Yoon+26 published DTD (raw)                 | Palicio chi2/26={c2_raw/26:.2f} | f_SD(0)={fsd_raw[0]*100:4.1f}% (SD_H={fsh0_raw*100:4.1f}%) | z_cross={zc_raw:.2f}")
    print(f"    Yoon+26 published shapes rescaled (kSD={ksd_f:.2f},kDD={kdd_f:.2f}) | 29-pt chi2={rf.fun:5.1f} | f_SD(0)={fsd_f[0]*100:4.1f}% | z_cross={zc_f:.2f}")
    print(f"    Yoon+26 shapes + f_SDH(0)<=15% (SD_He free) | 29-pt chi2={rs.fun:5.1f} | f_SD(0)={fsd_s[0]*100:4.1f}% | z_cross={zc_s:.2f}")
    print(f"    Continuous tau^-1.08 DD + Yoon SD shape     | 29-pt chi2={rp.fun:5.1f} | f_SD(0)={fsd_p[0]*100:4.1f}%, max f_SD={fsd_p.max()*100:4.1f}% | z_cross={'NONE (z<=5)' if np.isnan(zc_p) else f'{zc_p:.2f}'}")
    print(f"    Pure continuous tau^-1.08 DD (Y={r_pdd.x[0]:.2f}e-3)  | 29-pt chi2={r_pdd.fun:5.1f} | f_SD(z)=0.0% | z_cross=NONE (z<=5)")
    assert 0.50 <= zc_raw <= 0.70
    assert rf.fun < 25.0 and not np.isnan(zc_f)
    assert r_pdd.fun < 25.0 and np.isnan(zc_p)

# ==============================================================================
# MODULE 5: ZERO-DOUBLE-COUNTING THREE-TIER IDENTIFIABILITY (MODEL A & MODEL B)
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 5: THREE-TIER PROFILE-LIKELIHOOD IDENTIFIABILITY (MODEL A & MODEL B)")
print("=" * 78)

# 5A. Direct audit of ALL THREE external progenitor probes (GB10, BG10, WG13+J14 He II)
gb_ratios = np.array([obs / pred for _, _, obs, pred in GB10])
bg_ratios_all = np.array([obs / pred for _, _, obs, pred in BG10_SPIRALS])
bg_ratios_8   = np.array([obs / pred for nm, _, obs, pred in BG10_SPIRALS if nm != 'NGC2403'])
print(f"5A. External progenitor observational audits:")
print(f"  Gilfanov & Bogdan (2010) Table 1 (6 ellipticals, 0.3-0.7 keV): L_X,obs/L_X,pred = {gb_ratios.min()*100:.2f}-{gb_ratios.max()*100:.2f}% (mean {gb_ratios.mean()*100:.2f}%) -> f_SD,H(late) <= 5%")
print(f"  Bogdan & Gilfanov (2010) Table 2 (8 constraining spirals):     (L_X/L_K)_obs/pred = {bg_ratios_8.min()*100:.1f}-{bg_ratios_8.max()*100:.1f}% (median {np.median(bg_ratios_8)*100:.1f}%, mean {bg_ratios_8.mean()*100:.1f}%) -> f_SD,H(tot) <= 15% (unobscured SSS)")

# Woods & Gilfanov (2013) Fig. 9 + Johansson et al. (2014) Table 3 He II 4686 / Hbeta
j14_3g_obs, j14_3g_err = J14_HEII[0][2], J14_HEII[0][3]   # 2.8 Gyr: 0.075 +/- 0.023
# Invert WG13 Fig. 9 3 Gyr curve at log U = -3.5 (upper edge of [-4.0, -3.5] band, matched to J14 [OIII]/Hbeta):
#   +1.282 sig = 90% 1-sided UL; +1.645 sig = 95% 1-sided / 90% 2-sided (Delta chi2=2.71);
#   +1.960 sig = 97.5% 1-sided / 95% 2-sided (Delta chi2=3.84)
r_ul90_1s = j14_3g_obs + 1.28155 * j14_3g_err
r_ul95_1s = j14_3g_obs + 1.64485 * j14_3g_err
r_ul95_2s = j14_3g_obs + 1.95996 * j14_3g_err
fsd_heii_90_1s = float(np.interp(r_ul90_1s, WG13_3G_U35, WG13_FSD))
fsd_heii_95_1s = float(np.interp(r_ul95_1s, WG13_3G_U35, WG13_FSD))
fsd_heii_95_2s = float(np.interp(r_ul95_2s, WG13_3G_U35, WG13_FSD))
heii_puresd_c2_u35 = ((WG13_3G_U35[-1] - j14_3g_obs) / j14_3g_err)**2
heii_puresd_c2_u40 = ((WG13_3G_U40[-1] - j14_3g_obs) / j14_3g_err)**2
fsd_heii_95_1s_u40 = float(np.interp(r_ul95_1s, WG13_3G_U40, WG13_FSD))
print(f"  Johansson+ (2014) Table 3 + Woods & Gilfanov (2013) Fig. 9 (He II 4686/Hbeta, T_eff=2e5 K, dM=0.3 Msun):")
print(f"    2.8 Gyr stack: obs={j14_3g_obs:.3f} +/- {j14_3g_err:.3f} vs log U=-3.5 [pAGB={WG13_3G_U35[0]:.3f}, 100%SD={WG13_3G_U35[-1]:.3f}, Delta chi2={heii_puresd_c2_u35:.1f}]")
print(f"      (log U=-4.0 lower-edge sensitivity: pAGB={WG13_3G_U40[0]:.3f}, 100%SD={WG13_3G_U40[-1]:.3f}, Delta chi2={heii_puresd_c2_u40:.1f}, 95% 1-sided UL={fsd_heii_95_1s_u40*100:.1f}%)")
print(f"    Direct SSP inversion (log U=-3.5): f_SD,H(3 Gyr) <= {fsd_heii_90_1s*100:.1f}% (90% 1-sided), <= {fsd_heii_95_1s*100:.1f}% (95% 1-sided / 90% 2-sided), <= {fsd_heii_95_2s*100:.1f}% (95% 2-sided); J14 composite-SFH <= 10% (90% CL)")
assert gb_ratios.max() < 0.03 and 0.05 < np.median(bg_ratios_8) < 0.07 and fsd_heii_95_2s < 0.10

# Cosmology for Module 5 (standard flat LCDM H0=70, Om=0.3, OL=0.7 matching Palicio+24 & Maoz+12/17)
H0_GYR, OM, OL = 70.0 * 1.0227e-3, 0.3, 0.7
def cosmic_time_gyr(z):
    val, _ = quad(lambda zp: 1.0 / ((1.0 + zp) * np.sqrt(OM * (1.0 + zp)**3 + OL)), z, np.inf)
    return val / H0_GYR
z_grid = np.concatenate([np.linspace(0.0, 2.0, 400), np.linspace(2.01, 15.0, 400)])
t_grid = np.array([cosmic_time_gyr(z) for z in z_grid])
def z_of_t(t_arr): return np.interp(t_arr, t_grid[::-1], z_grid[::-1])

def make_lognormal_pdf(mu_ln, sig_ln, tmin, tmax=13.5):
    raw = lambda x: np.exp(-0.5 * ((np.log(x) - mu_ln) / sig_ln)**2) / (x * sig_ln * np.sqrt(2.0 * np.pi))
    norm, _ = quad(raw, tmin, tmax)
    def pdf(tau):
        tau = np.asarray(tau, dtype=float)
        out = np.zeros_like(tau)
        m = (tau >= tmin) & (tau <= tmax)
        out[m] = raw(tau[m]) / norm
        return out
    return pdf

PDF_SDH  = make_lognormal_pdf(np.log(0.65), 0.55, 0.22)
PDF_SDHE = make_lognormal_pdf(np.log(0.09), 0.45, 0.04)
PDF_SDRG = make_lognormal_pdf(np.log(4.50), 0.65, 1.00)

def convolve_rvol_m5(z_eval, y_dd, s_dd, y_sd, pdf_sd):
    r_dd, r_sd = np.zeros(len(z_eval)), np.zeros(len(z_eval))
    for i, z in enumerate(z_eval):
        tz = cosmic_time_gyr(z)
        if tz <= 0.05: continue
        tau = np.geomspace(0.04, tz - 0.005, 500)
        sfr = csfr_mf17(z_of_t(tz - tau))
        if y_dd > 0: r_dd[i] = _trapz(sfr * y_dd * dtd_dd_norm(tau, s=s_dd), tau) * 1e4
        if y_sd > 0: r_sd[i] = _trapz(sfr * y_sd * pdf_sd(tau), tau) * 1e4
    return r_dd, r_sd

s_basis = np.linspace(0.60, 1.80, 61)
t_des   = np.geomspace(0.1, 10.0, 25)
log_t_des = np.log(t_des)
lt_mean = log_t_des.mean()
lt_denom = np.sum((log_t_des - lt_mean)**2)
cl_t = CLUSTER_11[:, 0]

def bin_avg_norm(fn, t1, t2):
    return (quad(fn, t1, t2)[0] / (t2 - t1)) * 100.0

R_pal_dd = np.zeros((len(s_basis), len(z_pal)))
R_ul_dd  = np.zeros(len(s_basis))
sdss_dd  = np.zeros((len(s_basis), 3))
cl_dd    = np.zeros((len(s_basis), len(cl_t)))
des_dd   = np.zeros((len(s_basis), len(t_des)))
a1_dd    = np.zeros(len(s_basis))
d3_dd_b  = np.zeros(len(s_basis))
for idx, sb in enumerate(s_basis):
    R_pal_dd[idx], _ = convolve_rvol_m5(z_pal, 1e-3, sb, 0.0, PDF_SDH)
    ru, _ = convolve_rvol_m5(np.array([PALICIO24_UL_Z]), 1e-3, sb, 0.0, PDF_SDH)
    R_ul_dd[idx]  = ru[0]
    sdss_dd[idx]  = [bin_avg_norm(lambda t: dtd_dd_norm(t, s=sb), a, b) for a, b in SDSS_BINS]
    cl_dd[idx]    = dtd_dd_norm(cl_t, s=sb) * 100.0
    des_dd[idx]   = dtd_dd_norm(t_des, s=sb)
    a1_dd[idx]    = float(dtd_dd_norm(1.0, s=sb)) * 10.0
    d3_dd_b[idx]  = float(dtd_dd_norm(3.0, s=sb))

_, R_pal_sdh  = convolve_rvol_m5(z_pal, 0.0, 1.1, 1e-3, PDF_SDH)
_, R_ul_sdh   = convolve_rvol_m5(np.array([PALICIO24_UL_Z]), 0.0, 1.1, 1e-3, PDF_SDH)
_, R_pal_sdhe = convolve_rvol_m5(z_pal, 0.0, 1.1, 1e-3, PDF_SDHE)
_, R_ul_sdhe  = convolve_rvol_m5(np.array([PALICIO24_UL_Z]), 0.0, 1.1, 1e-3, PDF_SDHE)
_, R_pal_sdrg = convolve_rvol_m5(z_pal, 0.0, 1.1, 1e-3, PDF_SDRG)
_, R_ul_sdrg  = convolve_rvol_m5(np.array([PALICIO24_UL_Z]), 0.0, 1.1, 1e-3, PDF_SDRG)

sdss_sdh  = np.array([bin_avg_norm(PDF_SDH,  a, b) for a, b in SDSS_BINS])
sdss_sdhe = np.array([bin_avg_norm(PDF_SDHE, a, b) for a, b in SDSS_BINS])
sdss_sdrg = np.array([bin_avg_norm(PDF_SDRG, a, b) for a, b in SDSS_BINS])
cl_sdh, cl_sdhe, cl_sdrg    = PDF_SDH(cl_t) * 100.0, PDF_SDHE(cl_t) * 100.0, PDF_SDRG(cl_t) * 100.0
des_sdh, des_sdhe, des_sdrg = PDF_SDH(t_des), PDF_SDHE(t_des), PDF_SDRG(t_des)
a1_sdh, a1_sdhe, a1_sdrg    = float(PDF_SDH(1.0)) * 10.0, float(PDF_SDHE(1.0)) * 10.0, float(PDF_SDRG(1.0)) * 10.0
d3_sdh, d3_sdhe, d3_sdrg    = float(PDF_SDH(3.0)), float(PDF_SDHE(3.0)), float(PDF_SDRG(3.0))

def interp_s(s, arr):
    pos = (s - s_basis[0]) / (s_basis[1] - s_basis[0])
    i = int(np.clip(np.floor(pos), 0, len(s_basis) - 2))
    w = pos - i
    return (1.0 - w) * arr[i] + w * arr[i + 1]

def total_chi2(y_dd, y_sdh, y_sdhe, y_sdrg, s_dd, C_cl, tier=1,
               hard_late_max=None, hard_tot_max=None, use_heii_obs=False, data_override=None):
    if y_dd < 0 or y_sdh < 0 or y_sdhe < 0 or y_sdrg < 0 or s_dd < 0.60 or s_dd > 1.80 or C_cl < 0.5 or C_cl > 8.0:
        return 1e12
    y_tot = y_dd + y_sdh + y_sdhe + y_sdrg
    if y_tot < 1e-4:
        return 1e12

    pred_sdss = y_dd * interp_s(s_dd, sdss_dd) + y_sdh * sdss_sdh + y_sdhe * sdss_sdhe + y_sdrg * sdss_sdrg
    sdh_late_frac = (y_sdh * sdss_sdh[2] + y_sdrg * sdss_sdrg[2]) / max(pred_sdss[2], 1e-12)
    sdh_tot_frac  = (y_sdh + y_sdrg) / y_tot

    obs_sdss = SDSS_VALS if data_override is None else data_override['sdss']
    c2_sdss  = np.sum(((pred_sdss - obs_sdss) / SDSS_ERRS)**2)

    dtd_des   = y_dd * interp_s(s_dd, des_dd) + y_sdh * des_sdh + y_sdhe * des_sdhe + y_sdrg * des_sdrg
    log_y     = np.log(np.maximum(dtd_des, 1e-12))
    slope_des = -np.sum((log_t_des - lt_mean) * (log_y - log_y.mean())) / lt_denom
    a1_pred   = y_dd * interp_s(s_dd, a1_dd) + y_sdh * a1_sdh + y_sdhe * a1_sdhe + y_sdrg * a1_sdrg
    obs_ds    = 1.13 if data_override is None else data_override['des_s']
    obs_da    = 2.11 if data_override is None else data_override['des_a']
    c2_des    = ((slope_des - obs_ds) / 0.05)**2 + ((a1_pred - obs_da) / 0.15)**2

    pred_cl = C_cl * (y_dd * interp_s(s_dd, cl_dd) + y_sdh * cl_sdh + y_sdhe * cl_sdhe + y_sdrg * cl_sdrg)
    obs_cl  = CLUSTER_11[:, 1] if data_override is None else data_override['cl']
    sig_cl  = np.where(pred_cl >= obs_cl, CLUSTER_11[:, 2], CLUSTER_11[:, 3])
    c2_cl   = np.sum(((pred_cl - obs_cl) / sig_cl)**2)

    pred_pal = y_dd * interp_s(s_dd, R_pal_dd) + y_sdh * R_pal_sdh + y_sdhe * R_pal_sdhe + y_sdrg * R_pal_sdrg
    pred_ul  = y_dd * interp_s(s_dd, R_ul_dd)  + y_sdh * R_ul_sdh[0] + y_sdhe * R_ul_sdhe[0] + y_sdrg * R_ul_sdrg[0]
    obs_pal  = PALICIO24[:, 1] if data_override is None else data_override['pal']
    sig_pal  = np.where(pred_pal >= obs_pal, PALICIO24[:, 2], PALICIO24[:, 3])
    c2_pal   = np.sum(((pred_pal - obs_pal) / sig_pal)**2)
    if pred_ul > PALICIO24_UL_RATE:
        c2_pal += ((pred_ul - PALICIO24_UL_RATE) / 0.25)**2

    c2 = c2_sdss + c2_des + c2_cl + c2_pal

    if tier >= 2:
        obs_sdwd = 1.075 if data_override is None else data_override['s_dwd']
        c2 += ((s_dd - obs_sdwd) / 0.040)**2
        if y_dd > 4.2:
            c2 += ((y_dd - 4.2) / 0.5)**2

    if use_heii_obs:
        # Direct observable likelihood on Johansson+14 Table 3 (<4 Gyr, mean 2.8 Gyr: 0.075 +/- 0.023)
        # using Woods & Gilfanov (2013) Fig. 9 nonlinear photoionization curve at log U = -3.5
        d3_dd = y_dd * interp_s(s_dd, d3_dd_b)
        d3_h  = y_sdh * d3_sdh + y_sdrg * d3_sdrg
        d3_he = y_sdhe * d3_sdhe
        f3_h  = d3_h / max(d3_dd + d3_h + d3_he, 1e-12)
        r3_pred = float(np.interp(np.clip(f3_h, 0.0, 1.0), WG13_FSD, WG13_3G_U35))
        c2 += ((r3_pred - j14_3g_obs) / j14_3g_err)**2

    # Optional exterior guard (used only if called without explicit SLSQP inequality constraints)
    if hard_late_max is not None and sdh_late_frac > hard_late_max:
        c2 += 1e9 * (sdh_late_frac - hard_late_max)**2
    if hard_tot_max is not None and sdh_tot_frac > hard_tot_max:
        c2 += 1e9 * (sdh_tot_frac - hard_tot_max)**2

    return c2

def _unpack(v, allow_rg):
    if not allow_rg:
        return v[0]**2, v[1]**2, v[2]**2, 0.0, v[3], v[4]
    return v[0]**2, v[1]**2, v[2]**2, v[3]**2, v[4], v[5]

def _build_constraints(hard_late, hard_tot, allow_rg):
    cons = []
    if hard_late is not None:
        def c_late(v, hl=hard_late):
            ydd, ysdh, ysdhe, ysdrg, sdd, _ = _unpack(v, allow_rg)
            b_dd = ydd * interp_s(sdd, sdss_dd)[2]
            b_h  = ysdh * sdss_sdh[2] + ysdrg * sdss_sdrg[2]
            b_he = ysdhe * sdss_sdhe[2]
            return hl * (b_dd + b_h + b_he) - b_h
        cons.append({'type': 'ineq', 'fun': c_late})
    if hard_tot is not None:
        def c_tot(v, ht=hard_tot):
            ydd, ysdh, ysdhe, ysdrg, _, _ = _unpack(v, allow_rg)
            return ht * (ydd + ysdh + ysdhe + ysdrg) - (ysdh + ysdrg)
        cons.append({'type': 'ineq', 'fun': c_tot})
    return cons

def _feasible(v, cons, tol=1e-6):
    return all(c['fun'](v) >= -tol for c in cons)

def fit_model(tier=1, hard_late=None, hard_tot=None, use_heii=False, allow_rg=False, data_override=None):
    cons = _build_constraints(hard_late, hard_tot, allow_rg)
    def fn(v):
        ydd, ysdh, ysdhe, ysdrg, sdd, ccl = _unpack(v, allow_rg)
        return total_chi2(ydd, ysdh, ysdhe, ysdrg, sdd, ccl, tier, None, None, use_heii, data_override)
    if not allow_rg:
        bnds = [(-3.0, 3.0), (-3.0, 3.0), (-3.0, 3.0), (0.60, 1.80), (0.5, 8.0)]
        inits = [
            [np.sqrt(1.25), np.sqrt(0.02), np.sqrt(0.05), 1.08, 2.5],
            [np.sqrt(1.15), np.sqrt(0.05), np.sqrt(0.08), 1.08, 2.5],
            [np.sqrt(1.30), np.sqrt(0.001), np.sqrt(0.001), 1.10, 2.5],
        ]
    else:
        bnds = [(-3.0, 3.0), (-3.0, 3.0), (-3.0, 3.0), (-3.0, 3.0), (0.60, 1.80), (0.5, 8.0)]
        inits = [
            [np.sqrt(1.25), np.sqrt(0.02), np.sqrt(0.05), np.sqrt(0.002), 1.08, 2.5],
            [np.sqrt(1.15), np.sqrt(0.05), np.sqrt(0.08), np.sqrt(0.005), 1.08, 2.5],
            [np.sqrt(1.30), np.sqrt(0.001), np.sqrt(0.001), np.sqrt(0.001), 1.10, 2.5],
            [np.sqrt(0.01), np.sqrt(0.30), np.sqrt(0.30), np.sqrt(0.40), 1.075, 2.5],
        ]
    best = None
    for x0 in inits:
        res = minimize(fn, x0, method='SLSQP', bounds=bnds, constraints=cons, options={'ftol': 1e-10, 'maxiter': 500})
        if _feasible(res.x, cons) and (best is None or res.fun < best.fun):
            best = res
    if not cons:
        res_p = minimize(fn, best.x, method='Nelder-Mead', options={'xatol': 1e-6, 'fatol': 1e-6, 'maxiter': 3000})
        if res_p.fun < best.fun:
            best = res_p
    # Return physical parameters in best.x
    ydd, ysdh, ysdhe, ysdrg, sdd, ccl = _unpack(best.x, allow_rg)
    best.x = np.array([ydd, ysdh, ysdhe, sdd, ccl] if not allow_rg else [ydd, ysdh, ysdhe, ysdrg, sdd, ccl])
    return best

def bound_95_slsqp(cmin, tier, hard_late, hard_tot, use_heii, allow_rg, target_fn, maximize=True):
    """Constrained 95% CL (Delta chi2 <= 3.841) extremum via multi-start SLSQP (non-negative y_i = v_i^2)."""
    cons = _build_constraints(hard_late, hard_tot, allow_rg)
    def c2_fn(v):
        ydd, ysdh, ysdhe, ysdrg, sdd, ccl = _unpack(v, allow_rg)
        return total_chi2(ydd, ysdh, ysdhe, ysdrg, sdd, ccl, tier, None, None, use_heii)
    def phys_target(v):
        ydd, ysdh, ysdhe, ysdrg, sdd, ccl = _unpack(v, allow_rg)
        return target_fn((ydd, ysdh, ysdhe, sdd, ccl) if not allow_rg else (ydd, ysdh, ysdhe, ysdrg, sdd, ccl))
    if not allow_rg:
        bnds = [(-3.0, 3.0), (-3.0, 3.0), (-3.0, 3.0), (0.60, 1.80), (0.5, 8.0)]
        inits = [
            [np.sqrt(1.00), np.sqrt(0.05), np.sqrt(0.25), 1.08, 2.5],
            [np.sqrt(1.00), np.sqrt(0.12), np.sqrt(0.05), 1.08, 2.5],
            [np.sqrt(0.85), np.sqrt(0.15), np.sqrt(0.30), 1.10, 2.5],
            [np.sqrt(1.10), np.sqrt(0.02), np.sqrt(0.20), 1.08, 2.5],
            [np.sqrt(0.90), np.sqrt(0.005), np.sqrt(0.35), 1.08, 2.5],
        ]
    else:
        bnds = [(-3.0, 3.0), (-3.0, 3.0), (-3.0, 3.0), (-3.0, 3.0), (0.60, 1.80), (0.5, 8.0)]
        inits = [
            [np.sqrt(0.90), np.sqrt(0.05), np.sqrt(0.25), np.sqrt(0.05), 1.08, 2.5],
            [np.sqrt(0.80), np.sqrt(0.10), np.sqrt(0.30), np.sqrt(0.05), 1.08, 2.5],
            [np.sqrt(0.90), np.sqrt(0.005), np.sqrt(0.35), np.sqrt(0.02), 1.08, 2.5],
            [np.sqrt(1.10), np.sqrt(0.02), np.sqrt(0.05), np.sqrt(0.05), 1.08, 2.5],
            [np.sqrt(0.005), np.sqrt(0.35), np.sqrt(0.35), np.sqrt(0.45), 1.075, 2.5],
        ]
    cons_ci = list(cons) + [{'type': 'ineq', 'fun': lambda v: (cmin + 3.841) - c2_fn(v)}]
    sgn = -1.0 if maximize else 1.0
    best_val = -np.inf if maximize else np.inf
    for st in inits:
        r = minimize(lambda v: sgn * phys_target(v), st, method='SLSQP', bounds=bnds, constraints=cons_ci,
                     options={'ftol': 1e-9, 'maxiter': 500})
        if _feasible(r.x, cons, tol=1e-5) and c2_fn(r.x) <= cmin + 3.843:
            val = float(phys_target(r.x))
            if (maximize and val > best_val) or ((not maximize) and val < best_val):
                best_val = val
    return best_val

# Pure-SD tests: Model A Tier 1, Model B Tier 1, Model B Tier 2 + Direct He II obs
res_puresd_A_T1 = minimize(lambda v: total_chi2(0.0, v[0]**2, v[1]**2, 0.0, 1.08, v[2], tier=1),
                           [np.sqrt(0.8), np.sqrt(0.5), 2.5], method='SLSQP', bounds=[(-3, 3), (-3, 3), (0.5, 8.0)], options={'ftol': 1e-10})
res_puresd_B_T1 = min(
    [minimize(lambda v: total_chi2(0.0, v[0]**2, v[1]**2, v[2]**2, 1.075, v[3], tier=1),
              st, method='SLSQP', bounds=[(-3, 3), (-3, 3), (-3, 3), (0.5, 8.0)], options={'ftol': 1e-10})
     for st in ([np.sqrt(0.5), np.sqrt(0.5), np.sqrt(0.3), 2.5], [np.sqrt(0.2), np.sqrt(0.4), np.sqrt(0.5), 2.5])],
    key=lambda r: r.fun
)
res_puresd_B_He = min(
    [minimize(lambda v: total_chi2(0.0, v[0]**2, v[1]**2, v[2]**2, 1.075, v[3], tier=2, use_heii_obs=True),
              st, method='SLSQP', bounds=[(-3, 3), (-3, 3), (-3, 3), (0.5, 8.0)], options={'ftol': 1e-10})
     for st in ([np.sqrt(0.5), np.sqrt(0.5), np.sqrt(0.3), 2.5], [np.sqrt(0.05), np.sqrt(0.8), np.sqrt(0.25), 2.5])],
    key=lambda r: r.fun
)

print("\n--- MODEL A: Canonical 3-Channel BPS (DD + SD_H[MS] + SD_He; 42 SN Ia obs + 1 UL) ---")
tier_A = {}
for label, tier, hl, ht, uhe in [
    ("Tier 1 (SN Ia DTDs + 26-bin R_vol alone)",         1, None, None, False),
    ("Tier 2 (+ Maoz+18 DWD alpha_sep & merger)",        2, None, None, False),
    ("Tier 3A (Tier 2 + direct J14 He II obs)",          2, None, None, True),
    ("Tier 3B-cond (GB10<=5%, BG10<=15% hard)",          2, 0.05, 0.15, False),
    ("Tier 3B-strict (GB10<=5%, BG10<=8% hard)",         2, 0.05, 0.08, False),
]:
    best = fit_model(tier, hl, ht, uhe, allow_rg=False)
    assert best.fun < 30.0, f"Model A {label} did not converge: fun={best.fun}"
    ydd, ysdh, ysdhe, sdd, ccl = best.x
    ytot = ydd + ysdh + ysdhe
    cmin = float(best.fun)
    lo95    = bound_95_slsqp(cmin, tier, hl, ht, uhe, False, lambda u: (u[1] + u[2]) / (u[0] + u[1] + u[2]), maximize=False)
    hi95    = bound_95_slsqp(cmin, tier, hl, ht, uhe, False, lambda u: (u[1] + u[2]) / (u[0] + u[1] + u[2]), maximize=True)
    hi95_h  = bound_95_slsqp(cmin, tier, hl, ht, uhe, False, lambda u: u[1] / (u[0] + u[1] + u[2]), maximize=True)
    hi95_he = bound_95_slsqp(cmin, tier, hl, ht, uhe, False, lambda u: u[2] / (u[0] + u[1] + u[2]), maximize=True)
    if ht is not None:
        hi95_h = min(hi95_h, ht)
    assert not (np.isnan(hi95) or np.isnan(hi95_h) or np.isnan(hi95_he))
    tier_A[label] = (hi95, hi95_h, hi95_he)
    print(f"  {label:44s} | chi2={cmin:5.2f} | Y={ytot:.2f}e-3, s={sdd:.3f}, C_cl={ccl:.2f} | f_SD 95%=[{lo95*100:4.1f},{hi95*100:4.1f}]% | SD_H<={hi95_h*100:4.1f}%, SD_He<={hi95_he*100:4.1f}%")
    if tier == 1:
        dc2 = res_puresd_A_T1.fun - cmin
        print(f"    -> Pure-SD (f_DD=0) on SN Ia rate+DTD alone: Delta chi2 = {dc2:.1f}")
        assert dc2 > 500.0

print("\n--- MODEL B: Extended 4-Channel SD (+ Late WD+RG Symbiotic 1-12 Gyr Tail) ---")
def tardy_fdd_fn(u):
    b_dd = u[0] * interp_s(u[4], sdss_dd)[2]
    b_tot = b_dd + u[1] * sdss_sdh[2] + u[2] * sdss_sdhe[2] + u[3] * sdss_sdrg[2]
    return b_dd / max(b_tot, 1e-12)

for label, tier, hl, ht, uhe in [
    ("Tier 1 (SN Ia DTDs + R_vol alone)",                1, None, None, False),
    ("Tier 2 (+ Maoz+18 DWD alpha_sep)",                 2, None, None, False),
    ("Tier 3A (Tier 2 + direct J14 He II obs)",          2, None, None, True),
    ("Tier 3B-cond (GB10<=5%, BG10<=15% hard)",          2, 0.05, 0.15, False),
    ("Tier 3B-HeII-cond (J14<=10%, no spiral cap)",      2, 0.10, None, False),
    ("Tier 3B-strict (GB10<=5%, BG10<=8% hard)",         2, 0.05, 0.08, False),
]:
    bestB = fit_model(tier, hl, ht, uhe, allow_rg=True)
    assert bestB.fun < 30.0, f"Model B {label} did not converge: fun={bestB.fun}"
    cminB = float(bestB.fun)
    lo95 = bound_95_slsqp(cminB, tier, hl, ht, uhe, True, lambda u: (u[1] + u[2] + u[3]) / (u[0] + u[1] + u[2] + u[3]), maximize=False)
    hi95 = bound_95_slsqp(cminB, tier, hl, ht, uhe, True, lambda u: (u[1] + u[2] + u[3]) / (u[0] + u[1] + u[2] + u[3]), maximize=True)
    min_tardy_fdd = bound_95_slsqp(cminB, tier, hl, ht, uhe, True, tardy_fdd_fn, maximize=False)
    if hl is not None:
        min_tardy_fdd = max(min_tardy_fdd, 1.0 - hl)
    print(f"  {label:44s} | chi2={cminB:5.2f} | f_SD(tot) 95%=[{lo95*100:4.1f},{hi95*100:5.1f}]% | tardy(>2.4Gyr) f_DD >= {min_tardy_fdd*100:5.1f}% (95% CL)")
    if tier == 1:
        dc1 = res_puresd_B_T1.fun - cminB
        print(f"    -> Pure-SD (with late RG) on SN Ia rate+DTD alone: Delta chi2 = {dc1:.1f} (NOT rejected!)")
        assert dc1 < 4.0 and hi95 > 0.99 and min_tardy_fdd < 1e-4
    if uhe:
        dc_he = res_puresd_B_He.fun - cminB
        print(f"    -> Pure-SD (steady-burning T=2e5 K, dM=0.3 Msun, log U=-3.5) on SN Ia + direct J14 He II obs: Delta chi2 = {dc_he:.1f}")
        assert dc_he > 100.0 and hi95 < 0.35 and min_tardy_fdd > 0.93
    if hl == 0.05 and ht == 0.15:
        assert 0.30 < hi95 < 0.40 and abs(min_tardy_fdd - 0.95) < 0.005
    if hl == 0.10 and ht is None:
        assert 0.35 < hi95 < 0.42 and abs(min_tardy_fdd - 0.90) < 0.005

# Delay-time-resolved f_DD(tau) under Tier 3B-cond (GB10<=5%, BG10<=15% hard) for Model A (continuous bound)
best3A = fit_model(2, 0.05, 0.15, False, allow_rg=False)
assert best3A.fun < 25.0
min_fdd_bin = []
for j in range(3):
    mv = bound_95_slsqp(float(best3A.fun), 2, 0.05, 0.15, False, False,
                        lambda u, jj=j: (u[0] * interp_s(u[3], sdss_dd)[jj]) / max(u[0] * interp_s(u[3], sdss_dd)[jj] + u[1] * sdss_sdh[jj] + u[2] * sdss_sdhe[jj], 1e-12),
                        maximize=False)
    min_fdd_bin.append(mv)
print("\nDelay-time-resolved f_DD(tau) 95% bounds under Tier 3B-cond (Model A, GB10<=5% & BG10<=15%):")
for bn, mv in zip(["Prompt (0.04-0.42 Gyr)", "Intermediate (0.42-2.4 Gyr)", "Tardy (2.4-14.0 Gyr)"], min_fdd_bin):
    print(f"  {bn:28s}: f_DD in [{mv*100:5.1f}%, 100.0%] (95% CL)")
assert min_fdd_bin[0] > 0.45 and min_fdd_bin[1] > 0.70 and min_fdd_bin[2] > 0.99

# Synthetic injection-recovery verification
print("\nSynthetic Injection-Recovery Verification (Tier 2):")
for gt_name, (ydd, ysdh, ysdhe, sdd, ccl) in [
    ("Ground Truth A (Pure DD, f_SD=0%)",  (1.30, 0.00, 0.00, 1.08, 2.40)),
    ("Ground Truth B (Hybrid, f_SD=20%)",  (1.04, 0.13, 0.13, 1.08, 2.40)),
]:
    dtd_d = ydd * interp_s(sdd, des_dd) + ysdh * des_sdh + ysdhe * des_sdhe
    ly = np.log(np.maximum(dtd_d, 1e-12))
    synth = {
        'sdss':  ydd * interp_s(sdd, sdss_dd) + ysdh * sdss_sdh + ysdhe * sdss_sdhe,
        'des_s': -np.sum((log_t_des - lt_mean) * (ly - ly.mean())) / lt_denom,
        'des_a': ydd * interp_s(sdd, a1_dd) + ysdh * a1_sdh + ysdhe * a1_sdhe,
        'cl':    ccl * (ydd * interp_s(sdd, cl_dd) + ysdh * cl_sdh + ysdhe * cl_sdhe),
        'pal':   ydd * interp_s(sdd, R_pal_dd) + ysdh * R_pal_sdh + ysdhe * R_pal_sdhe,
        's_dwd': sdd,
    }
    rec = fit_model(tier=2, allow_rg=False, data_override=synth)
    rydd, rysdh, rysdhe, rsdd, rccl = rec.x
    fsd_t = (ysdh + ysdhe) / (ydd + ysdh + ysdhe)
    fsd_r = (rysdh + rysdhe) / (rydd + rysdh + rysdhe)
    print(f"  {gt_name:35s} -> recovered f_SD={fsd_r*100:4.1f}% (true {fsd_t*100:4.1f}%), s_DD={rsdd:.3f} (true {sdd:.3f}), C_cl={rccl:.2f}, chi2={rec.fun:.5f}")
    assert abs(fsd_r - fsd_t) < 0.005 and abs(rsdd - sdd) < 0.005 and rec.fun < 1e-4

elapsed = time.perf_counter() - T0
print(f"\nALL ASSERTIONS PASSED. Total runtime: {elapsed:.2f} s")
