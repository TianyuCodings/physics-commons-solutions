#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-002285:
"Binary-evolution prescriptions and the Type Ia supernova rate and delay-time distribution"

Reproduces all quantitative results and verifies all key claims in SOLUTION.md across
five coupled modules grounded exclusively in embedded published BPS grids, binary-evolution
equations, and multi-population observational datasets:
  Module 1: Multi-code BPS harmonization (Claeys+ 2014 35-model grid, SeBa, Bours+ 2013,
            StarTrack, Brussels, Wang+ 2010, Meng & Podsiadlowski 2017, Yoon+ 2026)
            and prescription variance decomposition + constraint screening.
  Module 2: Analytical DWD-to-DTD slope bridge (Maoz+ 2018 -> s_DWD) and common-envelope
            binding-energy (Claeys+ 2014 Appendix A + Webbink 1984 + Peters 1964)
            resolution of the low-alpha_CE catastrophe across RGB vs TP-AGB donors.
  Module 3: IMF-independent DWD merger-to-Ia efficiency (sub-M_Ch DD requirement) and
            multi-population scalings (galaxy clusters top-heavy vs bottom-light IMF
            turnoff-light distinction; low-Z dSph enhancement vs OTW-SD collapse).
  Module 4: Four-point quantitative audit of Yoon+ 2026 (arXiv:2604.24846) using HPT00
            MS lifetimes and cosmic R_vol(z) / z_crossover convolution against all 26
            Palicio+ 2024 redshift bins on both MF17 and MD14 CSFRDs.
  Module 5: Zero-double-counting three-tier joint profile-likelihood identifiability
            bounds on f_SD vs f_DD across canonical 3-channel BPS (Model A) and extended
            4-channel late-RG SD (Model B), delay-time-resolved f_DD(tau), and synthetic
            injection-recovery validation.

Dependencies: Python 3 stdlib + numpy + scipy only. No network access.
"""
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize, brentq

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

# 2. Maoz, Mannucci & Brandt 2012 (arXiv:1206.0465) Table 4: SDSS-II 3-bin DTD
SDSS_BINS = [(0.0, 0.42), (0.42, 2.4), (2.4, 14.0)]
SDSS_VALS = np.array([140.0, 25.1, 1.83])     # 10^-14 yr^-1 Msun^-1
SDSS_ERRS = np.array([30.0, 6.3, 0.42])

# 3. Friedmann & Maoz 2018 (arXiv:1803.04421) Table 6: 11 independent cluster DTD bins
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

# 4. Palicio et al. 2024 (arXiv:2402.16635) Table 1: 25 detections + 1 UL at z=2.1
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

# 5. Gilfanov & Bogdan 2010 (arXiv:1002.3359) Table 1: 6 early-type galaxies (0.3-0.7 keV)
GB10 = [
    ('M32',       8.5e8,  1.5e36, 7.1e37),
    ('NGC3377',   2.0e10, 4.7e37, 2.7e39),
    ('M31 bulge', 3.7e10, 6.3e37, 2.3e39),
    ('M105',      4.1e10, 8.3e37, 5.5e39),
    ('NGC4278',   5.5e10, 1.5e38, 7.6e39),
    ('NGC3585',   1.5e11, 3.8e38, 1.4e40),
]

# ==============================================================================
# MODULE 1: MULTI-CODE HARMONIZATION & PRESCRIPTION SCREENING
# ==============================================================================
print("=" * 78)
print("MODULE 1: MULTI-CODE HARMONIZATION & PRESCRIPTION SCREENING")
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

def prog_rate_per_mass(imf_fn, fbin_fn, fclose_3_8, mmin=0.1, mmax=80.0):
    n_3_8, _ = quad(imf_fn, 3.0, 8.0)
    m_tot, _ = quad(lambda m: m * (1.0 + 0.5 * fbin_fn(m)) * imf_fn(m), mmin, mmax, limit=200)
    return (n_3_8 * fclose_3_8) / m_tot

fc_claeys = np.log10(2150.0 / 5.0) / np.log10(5e6 / 5.0)
fc_seba   = 0.5 * np.log10(2150.0 / 5.0) / np.log10(1e6 / 5.0)

r_ref_k01 = prog_rate_per_mass(imf_k01, f_bin_moe17, 0.60)
r_ref_c03 = prog_rate_per_mass(imf_c03, f_bin_moe17, 0.60)
r_claeys  = prog_rate_per_mass(imf_ktg93, lambda m: 1.0, fc_claeys)
r_seba    = prog_rate_per_mass(imf_ktg93, lambda m: 0.5, fc_seba)

harm_claeys_k01 = r_ref_k01 / r_claeys
harm_claeys_c03 = r_ref_c03 / r_claeys
harm_seba_k01   = r_ref_k01 / r_seba
harm_seba_c03   = r_ref_c03 / r_seba
harm_seba_dwd   = prog_rate_per_mass(imf_k01, f_bin_moe17, 0.42) / r_seba
seba_dwd_harm   = 2.4e-3 * harm_seba_dwd

print(f"F_close(a<10 AU): Claeys14={fc_claeys:.3f}, SeBa12={fc_seba:.3f}, Moe17/19(3-8Msun)=0.600")
print(f"Harmonization -> Kroupa01+Moe17:   Claeys14 x{harm_claeys_k01:.2f}, SeBa12(3-8Msun) x{harm_seba_k01:.2f}, SeBa12(all-DWD) x{harm_seba_dwd:.2f}")
print(f"Harmonization -> Chabrier03+Moe17: Claeys14 x{harm_claeys_c03:.2f}, SeBa12(3-8Msun) x{harm_seba_c03:.2f}")
print(f"SeBa all-DWD merger yield harmonized: {seba_dwd_harm*1e3:.2f}e-3 Msun^-1 (obs Maoz+18: 4.6-6.3e-3; ZTF: 4.8e-3)")

assert 2.05 < harm_claeys_k01 < 2.15
assert 3.05 < harm_seba_k01 < 3.15
assert 4.6e-3 <= seba_dwd_harm <= 6.3e-3

def powerlaw_bin_mean(t1, t2, s, A=0.21):
    if abs(s - 1.0) < 1e-6:
        return A * np.log(t2 / t1) / (t2 - t1)
    return A * (t2**(1.0 - s) - t1**(1.0 - s)) / ((1.0 - s) * (t2 - t1))

def implied_slope_34(r3, r4):
    if r4 <= 0 or r3 <= 0: return np.nan
    target = r4 / r3
    return brentq(lambda s: powerlaw_bin_mean(1.0, 10.0, s) / powerlaw_bin_mean(0.3, 1.0, s) - target, 0.01, 4.0)

passing_models = []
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
    if (0.8e-3 <= tot_h <= 2.2e-3) and (r4_h >= 0.030) and (0.95 <= s_tot <= 1.45) and (f_sdh <= 0.15) and (f_sdh_late <= 0.05):
        passing_models.append(code)

r_a1_drop = 0.023 / 0.0015
r_f1_jump = 133.3 / 0.87
s_a1 = implied_slope_34(0.073, 0.0016)
print(f"Claeys+14 variance: retention SD_H jump (#F1/Std)={r_f1_jump:.1f}x; CE 1-10 Gyr DD drop (Std/#A1)={r_a1_drop:.1f}x; s(#A1)={s_a1:.2f}")
print(f"Claeys+14 35-variant screening (before PCEB CE filter): {len(passing_models)}/35 pass ({', '.join(passing_models)})")
assert len(passing_models) == 18
assert '#A1' not in passing_models and '#A2' not in passing_models and '#F1' not in passing_models and '#F2' not in passing_models
assert abs(r_a1_drop - 15.33) < 0.1 and abs(r_f1_jump - 153.2) < 0.5 and s_a1 > 2.2

# ==============================================================================
# MODULE 2: COMMON-ENVELOPE BINDING ENERGY & LOW-ALPHA_CE CATASTROPHE
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 2: COMMON-ENVELOPE BINDING ENERGY & LOW-ALPHA_CE CATASTROPHE")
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

def eggleton_rL(q):
    q13 = q**(1.0 / 3.0)
    q23 = q13 * q13
    return 0.49 * q23 / (0.6 * q23 + np.log(1.0 + q13))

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

# Verify Eq. A.4 published sign typo (-0.9 gives unphysical negative lambda_ce = -2.33)
lam_typo = lambda_ce_claeys(3.5, 3.3, 120.0, 2.2, 2.75, 'E-AGB', 0.0, fix_A4=False)
lam_fix  = lambda_ce_claeys(3.5, 3.3, 120.0, 2.2, 2.75, 'E-AGB', 0.0, fix_A4=True)
print(f"Claeys+14 Eq. A.4 sign-typo check (3.5 Msun E-AGB): literal(-0.9)={lam_typo:.2f} vs fixed(+0.9)={lam_fix:.2f}")
assert lam_typo < 0.0 and 1.0 < lam_fix < 2.0

# Compatibility window over (alpha_ce, lambda_ion)
alphas = np.linspace(0.05, 1.20, 231)
lions  = np.linspace(0.00, 1.00, 201)
AA, LL = np.meshgrid(alphas, lions)

pairs = [
    ("RGB 1.2 Msun (logL=2.0)", (1.2, 2.0, 20.0, 1.1, 0.85, 'GB'), "TP-AGB 5.0 Msun (logL=4.2)", (5.0, 4.2, 420.0, 2.7, 4.05, 'TP-AGB')),
    ("RGB 1.4 Msun (logL=2.2)", (1.4, 2.2, 28.0, 1.3, 1.02, 'GB'), "TP-AGB 4.0 Msun (logL=3.9)", (4.0, 3.9, 280.0, 2.4, 3.15, 'TP-AGB')),
    ("RGB 1.4 Msun (logL=2.2)", (1.4, 2.2, 28.0, 1.3, 1.02, 'GB'), "TP-AGB 5.0 Msun (logL=4.2)", (5.0, 4.2, 420.0, 2.7, 4.05, 'TP-AGB')),
    ("RGB 1.4 Msun (logL=2.2)", (1.4, 2.2, 28.0, 1.3, 1.02, 'GB'), "TP-AGB 6.0 Msun (logL=4.4)", (6.0, 4.4, 550.0, 3.0, 4.90, 'TP-AGB')),
    ("RGB 1.8 Msun (logL=2.6)", (1.8, 2.6, 50.0, 1.6, 1.35, 'GB'), "TP-AGB 5.0 Msun (logL=4.2)", (5.0, 4.2, 420.0, 2.7, 4.05, 'TP-AGB')),
]
for r_lbl, rp, a_lbl, ap in pairs:
    l_rgb = np.array([lambda_ce_claeys(*rp, li) for li in lions])[:, None]
    l_agb = np.array([lambda_ce_claeys(*ap, li) for li in lions])[:, None]
    ok = (AA * l_rgb >= 0.25) & (AA * l_rgb <= 0.60) & (AA * l_agb >= 1.00) & (AA * l_agb <= 2.50)
    assert not np.any(ok[0, :]), f"Unexpected lam_ion=0 overlap for {r_lbl} vs {a_lbl}"
    assert np.any(ok), f"Expected overlap for {r_lbl} vs {a_lbl}"
    print(f"  {r_lbl} vs {a_lbl}: lam_ion=0 ok=False | overlap alpha_ce=[{AA[ok].min():.2f},{AA[ok].max():.2f}], lam_ion=[{LL[ok].min():.2f},{LL[ok].max():.2f}] (max ratio {l_agb[-1,0]/l_rgb[-1,0]:.2f}x)")

# Pre-CE 1-10 Gyr merger window for 3.5 Msun and 5.0 Msun TP-AGB CO-WD donors
for m_lbl, Md, Mc, Mwd, logL, R, Rz, Rmax, ai_test in [
    ("5.0 Msun TP-AGB (Mc=0.90, Mwd1=0.80)", 5.0, 0.90, 0.80, 4.2, 420.0, 2.7, 600.0, 300.0),
    ("3.5 Msun TP-AGB (Mc=0.72, Mwd1=0.70)", 3.5, 0.72, 0.70, 3.8, 250.0, 2.2, 320.0, 170.0),
]:
    a_max = Rmax / eggleton_rL(Md / Mwd)
    print(f"\n2nd-CE pre-CE 1-10 Gyr window for {m_lbl} (a_i,max_RLOF={a_max:.0f} Rsun):")
    for lbl, ace, li in [
        ("Claeys #A1 (a=0.20, li=0.00)", 0.20, 0.00),
        ("PCEB naive (a=0.25, li=0.00)", 0.25, 0.00),
        ("Claeys Std (a=1.00, li=0.00)", 1.00, 0.00),
        ("Unified    (a=0.25, li=0.55)", 0.25, 0.55),
    ]:
        l_agb = lambda_ce_claeys(Md, logL, R, Rz, Md - Mc, 'TP-AGB', li)
        l_rgb = lambda_ce_claeys(1.4, 2.2, 28.0, 1.3, 1.02, 'GB', li)
        af = a_final_ce(ai_test, Md, Mc, Mwd, ace, l_agb)
        tgw = t_gw_gyr(af, Mc, Mwd)
        ai_1  = brentq(lambda ai: t_gw_gyr(a_final_ce(ai, Md, Mc, Mwd, ace, l_agb), Mc, Mwd) - 1.0, 5.0, 1e5)
        ai_10 = brentq(lambda ai: t_gw_gyr(a_final_ce(ai, Md, Mc, Mwd, ace, l_agb), Mc, Mwd) - 10.0, 5.0, 1e5)
        dlog = max(0.0, np.log10(min(ai_10, a_max) / min(ai_1, a_max)))
        print(f"  {lbl:30s} | a*l_RGB={ace*l_rgb:.2f}, a*l_AGB={ace*l_agb:.2f} | t_GW({ai_test:.0f})={tgw:6.3f} Gyr | a_i(1-10)=[{ai_1:4.0f},{ai_10:4.0f}] ({dlog:.2f} dex)")
        if 'A1' in lbl:
            assert dlog < 0.16 and tgw < 0.05
        if 'Unified' in lbl:
            assert abs(dlog - 0.25) < 0.01 and ace * l_rgb < 0.62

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
seba_aa_supCh, seba_aa_allCO = 3.3e-4 / 2.4e-3, 9.3e-4 / 2.4e-3

f_sub_ga_0  = 1.0 - seba_ga_supCh / f_m2ia
f_sub_ga_15 = 1.0 - seba_ga_supCh / (0.85 * f_m2ia)
f_sub_ztf_0 = 1.0 - seba_ga_supCh / f_m2ia_ztf
f_sub_ztf_15= 1.0 - seba_ga_supCh / (0.85 * f_m2ia_ztf)
print(f"IMF-independent MW f_merger->Ia: SDSS+SPY={f_m2ia*100:.2f}% +/- {f_m2ia_err*100:.2f}% | ZTF={f_m2ia_ztf*100:.2f}%")
print(f"SeBa gamma-alpha: super-M_Ch={seba_ga_supCh*100:.2f}%, all CO+CO={seba_ga_allCO*100:.2f}%, CO+(CO+He)={seba_ga_COHe*100:.2f}%")
print(f"  Min sub-M_Ch share of DD (0% AIC): f_SD=0% -> {f_sub_ga_0*100:.1f}% (ZTF {f_sub_ztf_0*100:.1f}%); f_SD=15% -> {f_sub_ga_15*100:.1f}% (ZTF {f_sub_ztf_15*100:.1f}%)")
assert f_sub_ga_15 > 0.43 and f_sub_ga_0 > 0.52 and f_sub_ztf_0 > 0.63

# Galaxy clusters: top-heavy vs bottom-light IMF (true formed mass vs 10 Gyr turnoff light)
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

# Low-Z dwarf / dSph scaling
feh_m19 = np.array([-3.0, -1.0, -0.2, 0.5])
fc_m19  = np.array([0.53, 0.40, 0.24, 0.10])
boost_bin = np.interp(-1.5, feh_m19, fc_m19) / np.interp(0.0, feh_m19, fc_m19)
comb_lo, comb_hi = 1.30 * 1.50, 1.60 * boost_bin
print(f"Low-Z dSph ([Fe/H]=-1.5 vs 0): Moe+19 F_close={boost_bin:.2f}x * Toonen+12 SE(1.30-1.60x) -> DD boost {comb_lo:.2f}-{comb_hi:.2f}x (Z^-{np.log10(comb_lo)/1.5:.2f} to -{np.log10(comb_hi)/1.5:.2f})")
assert 1.9 < comb_lo < 2.0 and 3.4 < comb_hi < 3.5

# ==============================================================================
# MODULE 4: AUDIT OF YOON+ 2026 (2604.24846) & COSMIC R_vol(z) / z_crossover
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 4: AUDIT OF YOON+ 2026 (2604.24846) & COSMIC R_vol(z) / z_crossover")
print("=" * 78)

def t_ms_hpt00_gyr(M, Z=0.0142):
    zeta = np.log10(Z / 0.02)
    def poly(c): return c[0] + c[1]*zeta + c[2]*zeta**2 + c[3]*zeta**3
    a1 = poly([1.593890e3,  2.053038e3,  1.231226e3,  2.327785e2])
    a2 = poly([2.706708e3,  1.483131e3,  5.772723e2,  7.411230e1])
    a3 = poly([1.466143e2, -1.048442e2, -6.795374e1, -1.391127e1])
    a4 = poly([4.141960e-2, 4.564888e-2, 2.958542e-2, 5.571483e-3])
    a5 = 3.426349e-1
    a6 = poly([1.949814e1,  1.758178e0, -6.008212e0, -4.470533e0])
    a7 = 4.903830e0
    a8 = poly([5.212154e-2, 3.166411e-2, -2.750074e-3,-2.271549e-3])
    a9 = poly([1.312179e0, -3.294936e-1, 9.231860e-2, 2.610989e-2])
    a10= 8.073972e-1
    t_bgb = (a1 + a2*M**4 + a3*M**5.5 + M**7) / (a4*M**2 + a5*M**7)
    mu = max(0.5, 1.0 - 0.01 * max(a6 / M**a7, a8 + a9 / M**a10))
    x = max(0.95, min(0.95 - 0.03 * (zeta + 0.30103), 0.99))
    return max(mu * t_bgb, x * t_bgb) / 1e3

tms_38 = t_ms_hpt00_gyr(3.8) * 1e3
tms_30 = t_ms_hpt00_gyr(3.0) * 1e3
tms_22 = t_ms_hpt00_gyr(2.2) * 1e3
print(f"HPT00 tau_MS(Z=0.0142): M2=3.8 -> {tms_38:.1f} Myr; M2=3.0 -> {tms_30:.1f} Myr; M2=2.2 -> {tms_22:.1f} Myr")
assert tms_38 > 190.0 and tms_30 > 350.0

H0_GYR, OM, OL = 70.0 * 1.0227e-3, 0.3, 0.7
def cosmic_time_gyr(z):
    val, _ = quad(lambda zp: 1.0 / ((1.0 + zp) * np.sqrt(OM * (1.0 + zp)**3 + OL)), z, np.inf)
    return val / H0_GYR

z_grid = np.concatenate([np.linspace(0.0, 2.0, 400), np.linspace(2.01, 15.0, 400)])
t_grid = np.array([cosmic_time_gyr(z) for z in z_grid])
def z_of_t(t_arr): return np.interp(t_arr, t_grid[::-1], z_grid[::-1])

def csfr_mf17(z): return 0.010 * (1.0 + z)**2.6 / (1.0 + ((1.0 + z) / 3.2)**6.2)
def csfr_md14(z): return 0.66 * 0.015 * (1.0 + z)**2.7 / (1.0 + ((1.0 + z) / 2.9)**5.6)
def Z_cosmic(z):  return 10.0**(-0.15 * z)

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

PDF_SD_YOON = make_lognormal_pdf(np.log(0.18), 0.90, 0.045)
PDF_SDH     = make_lognormal_pdf(np.log(0.65), 0.55, 0.22)
PDF_SDHE    = make_lognormal_pdf(np.log(0.09), 0.45, 0.04)
PDF_SDRG    = make_lognormal_pdf(np.log(4.50), 0.65, 1.00)

def dtd_dd_norm(tau, s=1.10, tmin=0.045, tmax=13.5):
    tau = np.asarray(tau, dtype=float)
    out = np.zeros_like(tau)
    m = (tau >= tmin) & (tau <= tmax)
    norm = np.log(tmax / tmin) if abs(s - 1.0) < 1e-6 else (tmax**(1.0 - s) - tmin**(1.0 - s)) / (1.0 - s)
    out[m] = (tau[m]**(-s)) / norm
    return out

def convolve_rvol(z_eval, csfr_fn, y_dd, s_dd, y_sd1, pdf_sd1, y_sd2=0.0, pdf_sd2=None, z_dd_exp=0.0, z_sd_otw=False):
    r_dd = np.zeros(len(z_eval))
    r_sd = np.zeros(len(z_eval))
    for i, z in enumerate(z_eval):
        tz = cosmic_time_gyr(z)
        if tz <= 0.05: continue
        tau = np.geomspace(0.04, tz - 0.005, 500)
        z_form = z_of_t(tz - tau)
        sfr = csfr_fn(z_form)
        Z_rel = Z_cosmic(z_form)
        fZ_dd = np.minimum(Z_rel**(-z_dd_exp), 4.0) if z_dd_exp != 0.0 else 1.0
        fZ_sd = ((1.0 / (1.0 + (0.28 / Z_rel)**3.4)) / (1.0 / (1.0 + 0.28**3.4))) if z_sd_otw else 1.0
        psi_dd = y_dd * fZ_dd * dtd_dd_norm(tau, s=s_dd) if y_dd > 0 else 0.0
        psi_sd = fZ_sd * ((y_sd1 * pdf_sd1(tau) if y_sd1 > 0 else 0.0) +
                          (y_sd2 * pdf_sd2(tau) if (y_sd2 > 0 and pdf_sd2 is not None) else 0.0))
        r_dd[i] = np.trapezoid(sfr * psi_dd, tau) * 1e4
        r_sd[i] = np.trapezoid(sfr * psi_sd, tau) * 1e4
    return r_dd, r_sd, r_dd + r_sd

def palicio_chi2(r_pred_26, r_pred_ul):
    obs = PALICIO24[:, 1]
    sig = np.where(r_pred_26 >= obs, PALICIO24[:, 2], PALICIO24[:, 3])
    c2 = np.sum(((r_pred_26 - obs) / sig)**2)
    if r_pred_ul > PALICIO24_UL_RATE:
        c2 += ((r_pred_ul - PALICIO24_UL_RATE) / 0.25)**2
    return c2

z_scan = np.linspace(0.0, 5.0, 101)
z_pal  = PALICIO24[:, 0]

mod4_specs = [
    ("M0: Yoon+26 raw (Y_SD=1.0, Y_DD=0.9, prem SD)",  0.90e-3, 1.05, 1.00e-3, PDF_SD_YOON, 0.0,     None,     0.15, False, False),
    ("M0r: Yoon+26 shape rescaled to Palicio+24",      0.90e-3, 1.05, 1.00e-3, PDF_SD_YOON, 0.0,     None,     0.15, False, True),
    ("M1: Timing-fixed MP17 CE-wind (0.24e-3) + DD",   1.05e-3, 1.08, 0.24e-3, PDF_SDH,     0.0,     None,     0.15, False, True),
    ("M2: CE-wind + WD+He (0.30e-3 flat Z) + DD",      1.00e-3, 1.08, 0.24e-3, PDF_SDH,     0.06e-3, PDF_SDHE, 0.15, False, True),
    ("M3: SSS-compliant OTW-SD(Z) + low-Z DD(Z^-0.3)", 1.05e-3, 1.08, 0.15e-3, PDF_SDH,     0.05e-3, PDF_SDHE, 0.30, True,  True),
    ("M4: Pure DD (flat Z, s=1.08, opt Y)",            1.30e-3, 1.08, 0.0,     PDF_SDH,     0.0,     None,     0.00, False, True),
]

for csfr_name, csfr_fn in [("MF17 (K01)", csfr_mf17), ("MD14 (0.66*Sal)", csfr_md14)]:
    print(f"  --- CSFRD: {csfr_name} ---")
    for name, ydd, sdd, ys1, p1, ys2, p2, zexp, otw, opt_norm in mod4_specs:
        rdd_p, rsd_p, _ = convolve_rvol(z_pal, csfr_fn, ydd, sdd, ys1, p1, ys2, p2, zexp, otw)
        rdd_u, rsd_u, _ = convolve_rvol(np.array([PALICIO24_UL_Z]), csfr_fn, ydd, sdd, ys1, p1, ys2, p2, zexp, otw)
        if opt_norm:
            if name.startswith("M0r"):
                sc = minimize(lambda a: palicio_chi2(a[0]*(rdd_p + rsd_p), a[0]*(rdd_u[0] + rsd_u[0])), [0.7], bounds=[(0.2, 3.0)]).x[0]
                k_dd, k_sd = sc, sc
            else:
                k_sd = 1.0
                k_dd = minimize(lambda a: palicio_chi2(a[0]*rdd_p + rsd_p, a[0]*rdd_u[0] + rsd_u[0]), [1.0], bounds=[(0.2, 3.0)]).x[0]
        else:
            k_dd, k_sd = 1.0, 1.0
        c2 = palicio_chi2(k_dd*rdd_p + k_sd*rsd_p, k_dd*rdd_u[0] + k_sd*rsd_u[0])
        if csfr_name.startswith("MF17"):
            rdd_s, rsd_s, _ = convolve_rvol(z_scan, csfr_fn, k_dd*ydd, sdd, k_sd*ys1, p1, k_sd*ys2, p2, zexp, otw)
            fsd_s = rsd_s / np.maximum(rdd_s + rsd_s, 1e-12)
            idx = np.where(fsd_s >= 0.5)[0]
            zc = f"{z_scan[idx[0]]:.2f}" if len(idx) > 0 else "NONE (z<=5)"
            print(f"    {name:46s} | chi2/26={c2/26:4.2f} | f_SD(0,0.5,1,2)={fsd_s[0]*100:4.1f},{fsd_s[10]*100:4.1f},{fsd_s[20]*100:4.1f},{fsd_s[40]*100:4.1f}% | z_cross={zc}")
            if name.startswith("M0:"):
                assert len(idx) > 0 and 0.4 <= z_scan[idx[0]] <= 1.0 and c2 / 26 > 5.0
            elif name.startswith(("M1:", "M2:", "M3:", "M4:")):
                assert len(idx) == 0 and c2 / 26 < 1.0
        else:
            rdd_s, rsd_s, _ = convolve_rvol(np.array([0.0, 0.5, 1.0, 2.0, 5.0]), csfr_fn, k_dd*ydd, sdd, k_sd*ys1, p1, k_sd*ys2, p2, zexp, otw)
            fsd_s = rsd_s / np.maximum(rdd_s + rsd_s, 1e-12)
            print(f"    {name:46s} | chi2/26={c2/26:4.2f} | f_SD(0,0.5,1,2,5)={fsd_s[0]*100:4.1f},{fsd_s[1]*100:4.1f},{fsd_s[2]*100:4.1f},{fsd_s[3]*100:4.1f},{fsd_s[4]*100:4.1f}%")
            if name.startswith(("M1:", "M2:", "M3:", "M4:")):
                assert np.all(fsd_s < 0.35) and c2 / 26 < 0.70

# ==============================================================================
# MODULE 5: ZERO-DOUBLE-COUNTING THREE-TIER PROFILE-LIKELIHOOD IDENTIFIABILITY
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 5: THREE-TIER PROFILE-LIKELIHOOD IDENTIFIABILITY (MODEL A & MODEL B)")
print("=" * 78)

gb_ratios = np.array([obs / pred for _, _, obs, pred in GB10])
print(f"Gilfanov & Bogdan (2010) Table 1 (6 ellipticals): L_X,obs/L_X,pred mean={gb_ratios.mean()*100:.2f}%, max={gb_ratios.max()*100:.2f}%")
assert gb_ratios.max() < 0.03

s_basis = np.linspace(0.60, 1.80, 61)
t_des   = np.geomspace(0.1, 10.0, 25)
log_t_des = np.log(t_des)
lt_mean = log_t_des.mean()
lt_denom = np.sum((log_t_des - lt_mean)**2)
cl_t = CLUSTER_11[:, 0]

def bin_avg_norm(fn, t1, t2):
    val, _ = quad(fn, t1, t2)
    return (val / (t2 - t1)) * 100.0

R_pal_dd = np.zeros((len(s_basis), len(z_pal)))
R_ul_dd  = np.zeros(len(s_basis))
sdss_dd  = np.zeros((len(s_basis), 3))
cl_dd    = np.zeros((len(s_basis), len(cl_t)))
des_dd   = np.zeros((len(s_basis), len(t_des)))
a1_dd    = np.zeros(len(s_basis))

for idx, sb in enumerate(s_basis):
    rdd_p, _, _ = convolve_rvol(z_pal, csfr_mf17, 1e-3, sb, 0.0, PDF_SDH)
    rdd_u, _, _ = convolve_rvol(np.array([PALICIO24_UL_Z]), csfr_mf17, 1e-3, sb, 0.0, PDF_SDH)
    R_pal_dd[idx] = rdd_p
    R_ul_dd[idx]  = rdd_u[0]
    sdss_dd[idx]  = [bin_avg_norm(lambda t: dtd_dd_norm(t, s=sb), a, b) for a, b in SDSS_BINS]
    cl_dd[idx]    = dtd_dd_norm(cl_t, s=sb) * 100.0
    des_dd[idx]   = dtd_dd_norm(t_des, s=sb)
    a1_dd[idx]    = dtd_dd_norm(1.0, s=sb) * 10.0

_, R_pal_sdh, _  = convolve_rvol(z_pal, csfr_mf17, 0.0, 1.1, 1e-3, PDF_SDH)
_, R_ul_sdh, _   = convolve_rvol(np.array([PALICIO24_UL_Z]), csfr_mf17, 0.0, 1.1, 1e-3, PDF_SDH)
_, R_pal_sdhe, _ = convolve_rvol(z_pal, csfr_mf17, 0.0, 1.1, 1e-3, PDF_SDHE)
_, R_ul_sdhe, _  = convolve_rvol(np.array([PALICIO24_UL_Z]), csfr_mf17, 0.0, 1.1, 1e-3, PDF_SDHE)
_, R_pal_sdrg, _ = convolve_rvol(z_pal, csfr_mf17, 0.0, 1.1, 1e-3, PDF_SDRG)
_, R_ul_sdrg, _  = convolve_rvol(np.array([PALICIO24_UL_Z]), csfr_mf17, 0.0, 1.1, 1e-3, PDF_SDRG)

sdss_sdh  = np.array([bin_avg_norm(lambda t: PDF_SDH(t), a, b) for a, b in SDSS_BINS])
sdss_sdhe = np.array([bin_avg_norm(lambda t: PDF_SDHE(t), a, b) for a, b in SDSS_BINS])
sdss_sdrg = np.array([bin_avg_norm(lambda t: PDF_SDRG(t), a, b) for a, b in SDSS_BINS])

cl_sdh, cl_sdhe, cl_sdrg    = PDF_SDH(cl_t) * 100.0, PDF_SDHE(cl_t) * 100.0, PDF_SDRG(cl_t) * 100.0
des_sdh, des_sdhe, des_sdrg = PDF_SDH(t_des), PDF_SDHE(t_des), PDF_SDRG(t_des)
a1_sdh, a1_sdhe, a1_sdrg    = float(PDF_SDH(1.0)) * 10.0, float(PDF_SDHE(1.0)) * 10.0, float(PDF_SDRG(1.0)) * 10.0

def interp_s(s, arr):
    pos = (s - s_basis[0]) / (s_basis[1] - s_basis[0])
    i = int(np.clip(np.floor(pos), 0, len(s_basis) - 2))
    w = pos - i
    return (1.0 - w) * arr[i] + w * arr[i + 1]

def total_chi2(y_dd, y_sdh, y_sdhe, y_sdrg, s_dd, C_cl, tier=1, sss_mode='standard', data_override=None):
    if y_dd < 0 or y_sdh < 0 or y_sdhe < 0 or y_sdrg < 0 or s_dd < 0.60 or s_dd > 1.80 or C_cl < 0.5 or C_cl > 8.0:
        return 1e12
    y_tot = y_dd + y_sdh + y_sdhe + y_sdrg
    if y_tot < 1e-4:
        return 1e12

    pred_sdss = y_dd * interp_s(s_dd, sdss_dd) + y_sdh * sdss_sdh + y_sdhe * sdss_sdhe + y_sdrg * sdss_sdrg
    obs_sdss  = SDSS_VALS if data_override is None else data_override['sdss']
    c2_sdss   = np.sum(((pred_sdss - obs_sdss) / SDSS_ERRS)**2)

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

    if tier >= 3:
        sdh_late_frac = (y_sdh * sdss_sdh[2] + y_sdrg * sdss_sdrg[2]) / max(pred_sdss[2], 1e-12)
        sdh_tot_frac  = (y_sdh + y_sdrg) / y_tot
        if sss_mode == 'standard':
            c2 += (sdh_late_frac / 0.0255)**2 + (sdh_tot_frac / 0.0765)**2
        elif sss_mode == 'strict_spiral':
            c2 += (sdh_late_frac / 0.0255)**2 + (sdh_tot_frac / 0.041)**2
        elif sss_mode == 'ce_wind_loophole':
            c2 += (sdh_late_frac / 0.051)**2 + (sdh_tot_frac / 0.153)**2

    return c2

def fit_model(tier=1, sss_mode='standard', allow_rg=False, data_override=None):
    best = None
    inits = [
        [1.25, 0.05, 0.05, 0.02, 1.08, 2.5],
        [1.00, 0.20, 0.10, 0.10, 1.05, 2.5],
        [1.30, 0.001, 0.001, 0.001, 1.10, 2.5],
    ]
    for x0 in inits:
        if not allow_rg:
            fn = lambda u: total_chi2(u[0], u[1], u[2], 0.0, u[3], u[4], tier, sss_mode, data_override)
            bnds = [(0, 5), (0, 5), (0, 5), (0.60, 1.80), (0.5, 8.0)]
            x_in = [x0[0], x0[1], x0[2], x0[4], x0[5]]
        else:
            fn = lambda u: total_chi2(u[0], u[1], u[2], u[3], u[4], u[5], tier, sss_mode, data_override)
            bnds = [(0, 5), (0, 5), (0, 5), (0, 5), (0.60, 1.80), (0.5, 8.0)]
            x_in = x0
        res = minimize(fn, x_in, method='Powell', bounds=bnds)
        if best is None or res.fun < best.fun:
            best = res
    return best

def profile_fsd(tier=1, sss_mode='standard', allow_rg=False, mode='total', grid=None):
    if grid is None:
        grid = np.linspace(0.0, 0.60, 25)
    prof = np.zeros_like(grid)
    warm = None
    for k, f_fix in enumerate(grid):
        b_val = 1e12
        b_x = None
        if not allow_rg:
            def obj(u):
                y_tot, r, s_dd, ccl = u
                if mode == 'total':
                    y_dd = (1.0 - f_fix) * y_tot
                    y_sdh, y_sdhe = r * f_fix * y_tot, (1.0 - r) * f_fix * y_tot
                elif mode == 'sdh':
                    y_sdh = f_fix * y_tot
                    y_sdhe, y_dd = r * (1.0 - f_fix) * y_tot, (1.0 - r) * (1.0 - f_fix) * y_tot
                else:
                    y_sdhe = f_fix * y_tot
                    y_sdh, y_dd = r * (1.0 - f_fix) * y_tot, (1.0 - r) * (1.0 - f_fix) * y_tot
                return total_chi2(y_dd, y_sdh, y_sdhe, 0.0, s_dd, ccl, tier, sss_mode)
            starts = [[1.30, 0.15, 1.08, 2.5], [1.30, 0.85, 1.08, 2.5]] if mode == 'total' else [[1.30, 0.05, 1.08, 2.5]]
            if warm is not None: starts.append(list(warm))
            for st in starts:
                res = minimize(obj, st, method='Powell', bounds=[(0.3, 4.0), (0, 1), (0.60, 1.80), (0.5, 8.0)])
                if res.fun < b_val: b_val, b_x = res.fun, res.x
        else:
            def obj_b(u):
                y_tot, r1, r2, s_dd, ccl = u
                y_dd = (1.0 - f_fix) * y_tot
                y_sd = f_fix * y_tot
                y_sdh = r1 * y_sd
                y_sdhe = (1.0 - r1) * r2 * y_sd
                y_sdrg = (1.0 - r1) * (1.0 - r2) * y_sd
                return total_chi2(y_dd, y_sdh, y_sdhe, y_sdrg, s_dd, ccl, tier, sss_mode)
            starts = [[1.30, 0.1, 0.7, 1.08, 2.5], [1.30, 0.1, 0.1, 1.08, 2.5]]
            if warm is not None: starts.append(list(warm))
            for st in starts:
                res = minimize(obj_b, st, method='Powell', bounds=[(0.3, 4.0), (0, 1), (0, 1), (0.60, 1.80), (0.5, 8.0)])
                if res.fun < b_val: b_val, b_x = res.fun, res.x
        prof[k] = b_val
        warm = b_x
    return grid, prof

def ci_from_profile(grid, dchi2, thresh):
    mask = dchi2 <= thresh
    if not np.any(mask): return (np.nan, np.nan)
    idx = np.where(mask)[0]
    lo, hi = grid[idx[0]], grid[idx[-1]]
    if idx[-1] < len(grid) - 1:
        y1, y2 = dchi2[idx[-1]], dchi2[idx[-1] + 1]
        if y2 > y1: hi = grid[idx[-1]] + (thresh - y1) / (y2 - y1) * (grid[idx[-1] + 1] - grid[idx[-1]])
    if idx[0] > 0:
        y1, y2 = dchi2[idx[0] - 1], dchi2[idx[0]]
        if y1 > y2: lo = grid[idx[0] - 1] + (y1 - thresh) / (y1 - y2) * (grid[idx[0]] - grid[idx[0] - 1])
    return lo, hi

res_puresd_A    = minimize(lambda u: total_chi2(0.0, u[0], u[1], 0.0, 1.08, u[2], tier=1),
                           [0.8, 0.5, 2.5], method='Powell', bounds=[(0, 5), (0, 5), (0.5, 8.0)])
res_puresd_B_T1 = minimize(lambda u: total_chi2(0.0, u[0], u[1], u[2], 1.08, u[3], tier=1),
                           [0.5, 0.5, 0.3, 2.5], method='Powell', bounds=[(0, 5), (0, 5), (0, 5), (0.5, 8.0)])
res_puresd_B_T3 = minimize(lambda u: total_chi2(0.0, u[0], u[1], u[2], 1.08, u[3], tier=3),
                           [0.5, 0.5, 0.3, 2.5], method='Powell', bounds=[(0, 5), (0, 5), (0, 5), (0.5, 8.0)])

print("--- MODEL A: Canonical 3-Channel BPS (DD + SD_H[MS] + SD_He; 41 obs, dof=36) ---")
tier_hi95_A = {}
for label, tier, sss_mode in [
    ("Tier 1 (SN Ia DTDs + 26-bin R_vol alone)",     1, 'standard'),
    ("Tier 2 (+ Maoz+18 DWD alpha_sep & merger)",    2, 'standard'),
    ("Tier 3 (+ GB10/BG10 SSS + WG13 He II)",        3, 'standard'),
    ("Tier 3-strict (+ tighter 8% spiral SSS)",      3, 'strict_spiral'),
    ("Tier 3-CEwind (+ 50% obscured loophole)",      3, 'ce_wind_loophole'),
]:
    best = fit_model(tier, sss_mode, allow_rg=False)
    ydd, ysdh, ysdhe, sdd, ccl = best.x
    ytot = ydd + ysdh + ysdhe
    g, ptot = profile_fsd(tier, sss_mode, False, 'total')
    _, psdh = profile_fsd(tier, sss_mode, False, 'sdh', grid=np.linspace(0.0, 0.25, 26))
    _, phe  = profile_fsd(tier, sss_mode, False, 'sdhe', grid=np.linspace(0.0, 0.45, 19))
    cmin = min(best.fun, ptot.min())
    lo68, hi68 = ci_from_profile(g, ptot - cmin, 1.0)
    lo95, hi95 = ci_from_profile(g, ptot - cmin, 3.841)
    _, hi95_h  = ci_from_profile(np.linspace(0.0, 0.25, 26), psdh - cmin, 3.841)
    _, hi95_he = ci_from_profile(np.linspace(0.0, 0.45, 19), phe  - cmin, 3.841)
    tier_hi95_A[(tier, sss_mode)] = (hi95, hi95_h, hi95_he)
    print(f"  {label:43s} | chi2={cmin:5.2f} | Y={ytot:.2f}e-3, s={sdd:.3f}, C_cl={ccl:.2f} | f_SD 68%=[{lo68*100:4.1f},{hi68*100:4.1f}]%, 95%=[{lo95*100:4.1f},{hi95*100:4.1f}]% | SD_H<={hi95_h*100:4.1f}%, SD_He<={hi95_he*100:4.1f}%")
    if tier == 1:
        dc2 = res_puresd_A.fun - cmin
        print(f"    -> Pure-SD (f_DD=0) rejected at Delta chi2 = {dc2:.1f} ({np.sqrt(dc2):.1f} sigma)!")
        assert dc2 > 500.0

assert tier_hi95_A[(1, 'standard')][0] > tier_hi95_A[(2, 'standard')][0] > tier_hi95_A[(3, 'standard')][0]
assert tier_hi95_A[(3, 'standard')][0] < 0.31 and tier_hi95_A[(3, 'standard')][1] < 0.10

print("\n--- MODEL B: Extended 4-Channel SD (+ Late WD+RG Symbiotic 1-12 Gyr Tail) ---")
rg_fine = np.concatenate([np.linspace(0.0, 0.03, 16), np.linspace(0.04, 0.40, 10)])
for label, tier, sss_mode in [
    ("Tier 1 (SN Ia DTDs + R_vol alone)",            1, 'standard'),
    ("Tier 2 (+ Maoz+18 DWD alpha_sep)",             2, 'standard'),
    ("Tier 3 (+ GB10/BG10 SSS + WG13 He II)",        3, 'standard'),
]:
    bestB = fit_model(tier, sss_mode, allow_rg=True)
    gB, ptotB = profile_fsd(tier, sss_mode, True, 'total', grid=np.linspace(0.0, 1.00, 21))
    cminB = min(bestB.fun, ptotB.min())
    lo95, hi95 = ci_from_profile(gB, ptotB - cminB, 3.841)
    min_tardy_fdd = 1.0
    for ysdrg_g in rg_fine:
        res_t = minimize(lambda u: total_chi2(u[0], u[1], u[2], ysdrg_g, u[3], u[4], tier, sss_mode),
                         [1.1, 0.04, 0.05, 1.08, 2.5], method='Powell', bounds=[(0, 5), (0, 5), (0, 5), (0.6, 1.8), (0.5, 8.0)])
        if res_t.fun - cminB <= 3.841:
            ydd_g, ysdh_g, ysdhe_g, sdd_g, _ = res_t.x
            b_dd3  = ydd_g * interp_s(sdd_g, sdss_dd)[2]
            b_tot3 = b_dd3 + ysdh_g * sdss_sdh[2] + ysdhe_g * sdss_sdhe[2] + ysdrg_g * sdss_sdrg[2]
            min_tardy_fdd = min(min_tardy_fdd, b_dd3 / max(b_tot3, 1e-12))
    print(f"  {label:43s} | chi2={cminB:5.2f} | f_SD(tot) 95%=[{lo95*100:4.1f},{hi95*100:5.1f}]% | tardy(>2.4Gyr) f_DD >= {min_tardy_fdd*100:5.1f}% (95% CL)")
    if tier == 1:
        dc1 = res_puresd_B_T1.fun - cminB
        dc3 = res_puresd_B_T3.fun - cminB
        print(f"    -> Pure-SD (with late RG) at T1 Delta chi2={dc1:.1f} ({np.sqrt(dc1):.1f} sig) vs at T3 Delta chi2={dc3:.1f} ({np.sqrt(dc3):.1f} sig)!")
        assert dc1 < 4.0 and dc3 > 1500.0 and hi95 > 0.90
    if tier == 3:
        assert hi95 < 0.32 and 0.93 <= min_tardy_fdd <= 0.97

# Delay-time-resolved f_DD(tau) under Tier 3 (Model A)
best3A = fit_model(3, 'standard', allow_rg=False)
min_fdd_bin = [1.0, 1.0, 1.0]
for ysdh_g in np.linspace(0.0, 0.20, 11):
    for ysdhe_g in np.linspace(0.0, 0.36, 13):
        res_b = minimize(lambda u: total_chi2(u[0], ysdh_g, ysdhe_g, 0.0, u[1], u[2], 3, 'standard'),
                         [1.2, 1.08, 2.5], method='Powell', bounds=[(0.1, 4.0), (0.6, 1.8), (0.5, 8.0)])
        if res_b.fun - best3A.fun <= 3.841:
            ydd_g, sdd_g, _ = res_b.x
            b_dd = ydd_g * interp_s(sdd_g, sdss_dd)
            b_tot = b_dd + ysdh_g * sdss_sdh + ysdhe_g * sdss_sdhe
            for j in range(3):
                min_fdd_bin[j] = min(min_fdd_bin[j], b_dd[j] / max(b_tot[j], 1e-12))
print("\nDelay-time-resolved f_DD(tau) 95% bounds under Tier 3 (Model A):")
for bn, mv in zip(["Prompt (0.04-0.42 Gyr)", "Intermediate (0.42-2.4 Gyr)", "Tardy (2.4-14.0 Gyr)"], min_fdd_bin):
    print(f"  {bn:28s}: f_DD in [{mv*100:5.1f}%, 100.0%] (95% CL)")
assert min_fdd_bin[0] > 0.50 and min_fdd_bin[1] > 0.70 and min_fdd_bin[2] > 0.99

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
