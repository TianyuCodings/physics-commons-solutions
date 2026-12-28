#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-003659:
Experimental bounds on the remaining viable spatial-cutoff window of the
Markovian Diósi-Penrose (DP) collapse model in the Diósi convention.

Dependencies: Python 3 standard library, numpy, scipy (no network, no numba).
Reproduces every published baseline benchmark and every novel bound/sensitivity
check reported in SOLUTION.md, with explicit numerical assertions.
"""

import math
import time
import numpy as np
from scipy.stats import chi2, norm

# =============================================================================
# 0. CODATA 2018/2022 SI CONSTANTS & EXACT DIÓSI-CONVENTION PREFACTORS
# =============================================================================
G_N = 6.67430e-11           # m^3 kg^-1 s^-2
E_CHG = 1.602176634e-19     # C
EPS0 = 8.8541878128e-12     # F m^-1
C_LIGHT = 2.99792458e8      # m s^-1
HBAR = 1.054571817e-34      # J s
N_AVOGADRO = 6.02214076e23  # mol^-1
AMU_KG = 1.66053906660e-27  # kg
HBAR_C_MEV_FM = 197.3269804 # MeV fm
HBAR_C_EV_A = 1973.269804   # eV A
M_E_MEV = 0.51099895000     # MeV
ALPHA_EM = 1.0 / 137.035999084
R_E_CM = 2.8179403262e-13   # cm (classical electron radius)
YEAR_SEC = 365.25 * 86400.0 # Julian year in seconds

# Diósi-convention spontaneous radiation prefactor: G e^2 / (12 pi^(5/2) eps0 c^3)
PREF_DIOSI = G_N * E_CHG**2 / (12.0 * math.pi**2.5 * EPS0 * C_LIGHT**3)
# Penrose (8*pi-larger) convention prefactor (Donadi 2021 Eq. 4 / Majorana 2022)
PREF_PENROSE = 2.0 * G_N * E_CHG**2 / (3.0 * math.pi**1.5 * EPS0 * C_LIGHT**3)
CONV_8PI_CBRT = (8.0 * math.pi) ** (1.0 / 3.0)

# Nuclear parameters (Angeli & Marinova ADNDT 99, 69 (2013); de Vries et al. ADNDT 36, 495 (1987))
M_12C_MEV = 11177.93        # 12C nuclear mass energy (MeV)
M_16O_MEV = 14899.17        # 16O nuclear mass energy (MeV)
M_1H_MEV = 938.272088       # proton mass energy (MeV)
R_RMS_12C_FM = 2.4702       # fm (Angeli & Marinova 2013)
R_RMS_16O_FM = 2.6991       # fm (Angeli & Marinova 2013)
# Harmonic-oscillator charge form factor parameters (de Vries et al. 1987 ADNDT 36, 495)
HO_12C_A, HO_12C_ALPHA = 1.649, 1.247  # fm, dimensionless
HO_16O_A, HO_16O_ALPHA = 1.833, 1.544  # fm, dimensionless

# =============================================================================
# 1. EMBEDDED EXPERIMENTAL DATA (EXTRACTED FROM PUBLISHED ARXIV SOURCES)
# =============================================================================

# XENONnT SR0 (PRL 136, 120201 / arXiv:2506.05507) Table S1: Xe atomic orbitals (occ, mean radius in A)
XE_ORBITALS = [
    (2, 0.015), (2, 0.064), (6, 0.055), (2, 0.170), (6, 0.165), (10, 0.149),
    (2, 0.395), (6, 0.412), (10, 0.461), (2, 1.024), (6, 1.231),
]

# Borexino 2026 (arXiv:2604.08950) Fig4.eps green curve: 16.4 MeV gamma GEANT4 MC response
# Each tuple is (E_vis_lo_MeV, E_vis_hi_MeV, histogram_density_arb) directly parsed from Fig4.eps
BOREXINO_FIG4_GAMMA_MC = [
    (5.9361, 6.0354, 7.0), (6.0354, 6.1347, 5.0), (6.1347, 6.2341, 7.0),
    (6.2341, 6.3334, 8.02), (6.3334, 6.4327, 7.0), (6.4327, 6.5321, 4.02),
    (6.5321, 6.6314, 5.0), (6.6314, 6.7307, 8.02), (6.7307, 6.8363, 4.02),
    (6.8363, 6.9356, 3.0), (6.9356, 7.035, 5.0), (7.035, 7.1343, 8.02),
    (7.1343, 7.333, 6.0), (7.333, 7.4323, 3.0), (7.4323, 7.5316, 9.99),
    (7.5316, 7.631, 8.02), (7.631, 7.7303, 9.99), (7.7303, 7.8296, 5.0),
    (7.8296, 7.929, 9.03), (7.929, 8.0283, 8.02), (8.0283, 8.227, 7.0),
    (8.227, 8.3263, 11.04), (8.3263, 8.4257, 9.99), (8.4257, 8.525, 6.0),
    (8.525, 8.6243, 7.0), (8.6243, 8.7175, 5.0), (8.7175, 8.8168, 13.03),
    (8.8168, 9.0155, 6.0), (9.0155, 9.1148, 8.02), (9.1148, 9.2141, 9.03),
    (9.2141, 9.3135, 8.02), (9.3135, 9.4128, 4.02), (9.4128, 9.5121, 11.99),
    (9.5121, 9.6115, 8.02), (9.6115, 9.7108, 9.03), (9.7108, 9.8101, 8.02),
    (9.8101, 9.9095, 6.0), (9.9095, 10.0088, 11.04), (10.0088, 10.2075, 8.02),
    (10.2075, 10.3068, 13.03), (10.3068, 10.4062, 9.99), (10.4062, 10.5055, 15.02),
    (10.5055, 10.5986, 5.0), (10.5986, 10.698, 7.0), (10.698, 10.7973, 8.02),
    (10.7973, 10.8966, 9.99), (10.8966, 10.996, 9.03), (10.996, 11.0953, 17.0),
    (11.0953, 11.1946, 7.0), (11.1946, 11.294, 9.99), (11.294, 11.3933, 8.02),
    (11.3933, 11.4926, 11.99), (11.4926, 11.5858, 13.99), (11.5858, 11.6851, 13.03),
    (11.6851, 11.7844, 13.99), (11.7844, 11.8838, 22.06), (11.8838, 11.9831, 9.03),
    (11.9831, 12.0824, 7.0), (12.0824, 12.1818, 11.04), (12.1818, 12.2811, 15.02),
    (12.2811, 12.3742, 13.99), (12.3742, 12.5729, 22.99), (12.5729, 12.6723, 52.01),
    (12.6723, 12.7716, 78.23), (12.7716, 12.8709, 112.89), (12.8709, 12.9703, 168.8),
    (12.9703, 13.0634, 233.7), (13.0634, 13.1627, 372.92), (13.1627, 13.2621, 461.42),
    (13.2621, 13.3614, 612.93), (13.3614, 13.4607, 740.66), (13.4607, 13.5601, 916.45),
    (13.5601, 13.6532, 1188.9), (13.6532, 13.7525, 1354.14), (13.7525, 13.8519, 1579.28),
    (13.8519, 13.9512, 1830.98), (13.9512, 14.0505, 2097.84), (14.0505, 14.1499, 2278.97),
    (14.1499, 14.243, 2520.07), (14.243, 14.3423, 2642.2), (14.3423, 14.4417, 2853.4),
    (14.4417, 14.541, 2956.49), (14.541, 14.6403, 3045.25), (14.6403, 14.7335, 3155.27),
    (14.7335, 14.8328, 3045.25), (14.8328, 14.9321, 2956.49), (14.9321, 15.0315, 2887.36),
    (15.0315, 15.1308, 2786.68), (15.1308, 15.3233, 2626.61), (15.3233, 15.4226, 2417.85),
    (15.4226, 15.5219, 2135.4), (15.5219, 15.6151, 1977.34), (15.6151, 15.7144, 1736.05),
    (15.7144, 15.8137, 1370.26), (15.8137, 15.9131, 1043.82), (15.9131, 16.0062, 868.93),
    (16.0062, 16.1055, 658.02), (16.1055, 16.2049, 489.54), (16.2049, 16.3042, 351.5),
    (16.3042, 16.4036, 246.48), (16.4036, 16.4967, 208.86), (16.4967, 16.596, 142.19),
    (16.596, 16.6953, 108.96), (16.6953, 16.7885, 0.0),
]

# Super-Kamiokande I (arXiv:1111.5031, PRD 85, 052007 (2012)) Fig. 12:
# All-theta_C Cherenkov angle distribution (16-88 MeV, 1497 d, ALL cuts except Cherenkov angle cut)
# Exact integer counts decoded from 12.ps (4 deg bins centered at 12..88 deg)
SK1_ALL_THETAC_COUNTS = [0, 0, 1, 3, 13, 18, 12, 22, 211, 12, 9, 1, 3, 6, 4, 3, 9, 14, 14, 22]

# Super-Kamiokande I (arXiv:1111.5031) Fig. 10: signal efficiency vs total positron energy (includes 0.95 theta_C cut)
SK1_EFF_BINS = [
    (16.0, 17.0, 0.508), (17.0, 18.0, 0.577), (18.0, 19.0, 0.696), (19.0, 20.0, 0.778),
    (20.0, 22.0, 0.819), (22.0, 24.0, 0.809), (24.0, 28.0, 0.905), (28.0, 34.0, 0.924),
    (34.0, 40.0, 0.915), (40.0, 60.0, 0.902), (60.0, 88.0, 0.869),
]

# Super-Kamiokande I, II, III (arXiv:1111.5031) Figs. 14, 15, 16:
# Signal region (38-50 deg) 18 bins of 4 MeV across [16, 88] MeV (bin centers 18, 22, ..., 86 MeV)
SK1_DATA    = np.array([7, 10, 9, 21, 24, 21, 22, 28, 21, 11, 12, 5, 5, 10, 12, 9, 5, 7], dtype=float)
SK1_NUMU_CC = np.array([5.24, 8.766, 13.076, 15.646, 17.605, 19.732, 21.398, 20.271, 14.711, 7.352, 2.362, 0.47, 0.034, 0.0, 0.0, 0.0, 0.0, 0.0])
SK1_NUE_CC  = np.array([0.348, 0.718, 1.162, 1.573, 2.009, 2.48, 2.991, 3.502, 4.026, 4.563, 5.104, 5.628, 6.153, 6.67, 7.149, 7.609, 8.043, 8.427])
SK1_NC      = np.array([1.914, 0.673, 0.24, 0.114, 0.081, 0.073, 0.061, 0.049, 0.049, 0.049, 0.049, 0.037, 0.024, 0.024, 0.024, 0.024, 0.024, 0.024])
SK1_MUPI    = np.array([0.314, 0.407, 0.439, 0.456, 0.48, 0.509, 0.549, 0.586, 0.628, 0.666, 0.701, 0.727, 0.749, 0.757, 0.757, 0.736, 0.696, 0.642])

SK2_DATA    = np.array([4, 7, 8, 6, 9, 12, 12, 16, 8, 10, 6, 5, 6, 3, 1, 4, 2, 6], dtype=float)
SK2_NUMU_CC = np.array([2.029, 4.316, 6.341, 8.111, 9.088, 9.73, 9.897, 9.062, 6.873, 4.082, 1.901, 0.686, 0.205, 0.036, 0.0, 0.0, 0.0, 0.0])
SK2_NUE_CC  = np.array([0.134, 0.344, 0.555, 0.775, 0.991, 1.22, 1.456, 1.698, 1.951, 2.21, 2.479, 2.748, 3.024, 3.309, 3.581, 3.852, 4.113, 4.366])
SK2_NC      = np.array([0.869, 0.49, 0.156, 0.076, 0.052, 0.047, 0.047, 0.047, 0.047, 0.047, 0.047, 0.036, 0.031, 0.031, 0.031, 0.031, 0.031, 0.031])
SK2_MUPI    = np.array([0.213, 0.459, 0.524, 0.567, 0.567, 0.567, 0.567, 0.567, 0.567, 0.556, 0.551, 0.54, 0.528, 0.515, 0.499, 0.483, 0.465, 0.446])

SK3_DATA    = np.array([4, 6, 6, 6, 8, 8, 7, 9, 11, 8, 2, 0, 5, 4, 1, 4, 6, 7], dtype=float)
SK3_NUMU_CC = np.array([1.585, 2.679, 4.049, 5.094, 5.814, 6.346, 6.838, 6.688, 5.053, 2.655, 0.956, 0.248, 0.034, 0.0, 0.0, 0.0, 0.0, 0.0])
SK3_NUE_CC  = np.array([0.263, 0.454, 0.681, 0.883, 1.109, 1.349, 1.606, 1.872, 2.149, 2.424, 2.702, 2.969, 3.236, 3.492, 3.729, 3.947, 4.149, 4.319])
SK3_NC      = np.array([0.355, 0.161, 0.066, 0.03, 0.018, 0.012, 0.012, 0.012, 0.012, 0.012, 0.012, 0.012, 0.012, 0.012, 0.012, 0.012, 0.012, 0.004])
SK3_MUPI    = np.array([0.123, 0.165, 0.177, 0.178, 0.189, 0.195, 0.202, 0.213, 0.223, 0.233, 0.242, 0.248, 0.256, 0.26, 0.26, 0.259, 0.248, 0.24])

# Normalized LMA DSNB positron shape extracted from 1111.5031 Fig. 10 (blue dashed curve)
SK_LMA_RAW = np.array([1368.7, 979.38, 625.5, 430.0, 249.38, 166.38, 100.25, 74.62, 44.25, 24.33, 18.5, 11.25, 4.67, 4.25, 1.0, 1.0, 1.0, 0.0])

# Super-Kamiokande I (arXiv:1111.5031) Fig. 9 (9.ps black curve): single-e+ LMA MC Cherenkov angle distribution
# Each tuple is (theta_lo_deg, theta_hi_deg, bin_height_arb) directly decoded from 9.ps (94.5% inside [38, 50] deg)
SK1_FIG9_THETAC_BINS = [
    (30.61, 31.5, 1.0), (32.39, 35.99, 1.0), (35.99, 36.88, 2.0), (36.88, 37.77, 6.0),
    (37.77, 38.71, 11.0), (38.71, 39.59, 19.0), (39.59, 40.48, 54.0), (40.48, 41.37, 141.0),
    (41.37, 42.31, 412.0), (42.31, 43.2, 973.0), (43.2, 44.09, 1600.0), (44.09, 44.97, 1582.0),
    (44.97, 45.91, 1068.0), (45.91, 46.8, 569.0), (46.8, 47.69, 263.0), (47.69, 48.58, 146.0),
    (48.58, 49.47, 105.0), (49.47, 50.41, 72.0), (50.41, 51.29, 55.0), (51.29, 52.18, 46.0),
    (52.18, 54.01, 27.0), (54.01, 54.9, 22.0), (54.9, 55.79, 14.0), (55.79, 56.67, 17.0),
    (56.67, 57.56, 14.0), (57.56, 58.5, 7.0), (58.5, 59.39, 8.0), (59.39, 60.28, 6.0),
    (60.28, 61.17, 8.0), (61.17, 62.99, 5.0), (62.99, 63.88, 7.0), (63.88, 64.77, 2.0),
    (64.77, 65.71, 3.0), (65.71, 66.6, 4.0), (66.6, 67.49, 3.0), (67.49, 68.37, 2.0),
    (68.37, 71.09, 1.0), (71.09, 71.98, 4.0), (71.98, 72.87, 2.0), (72.87, 74.7, 1.0),
    (74.7, 75.58, 2.0), (75.58, 76.47, 3.0), (76.47, 78.3, 2.0), (78.3, 80.08, 3.0),
    (80.08, 80.96, 4.0), (80.96, 81.9, 1.0), (81.9, 82.79, 3.0), (82.79, 83.68, 5.0),
    (83.68, 84.57, 4.0), (84.57, 85.51, 6.0), (85.51, 86.4, 5.0), (86.4, 87.28, 7.0),
    (87.28, 88.17, 14.0),
]

# =============================================================================
# 2. PHYSICS KERNELS: NUCLEAR FORM FACTORS, PHOTON CROSS SECTIONS, STATISTICS
# =============================================================================

def F_ch_HO_sq(E_MeV, a_fm, alpha_ho):
    """Harmonic-oscillator elastic nuclear charge form factor squared |F_ch(k)|^2."""
    q = E_MeV / HBAR_C_MEV_FM
    F = (1.0 - (alpha_ho / (2.0 * (2.0 + 3.0 * alpha_ho))) * (q * a_fm)**2) * math.exp(-0.25 * (q * a_fm)**2)
    return F * F

def F_ch_gauss_sq(E_MeV, r_rms_fm):
    """Gaussian elastic nuclear charge form factor squared |F_ch(k)|^2 = exp(-q^2 <r^2> / 3)."""
    q = E_MeV / HBAR_C_MEV_FM
    return math.exp(-(q * r_rms_fm)**2 / 3.0)

def sigma_KN_cm2(E_MeV):
    """Exact total Klein-Nishina Compton cross section per electron (cm^2)."""
    x = E_MeV / M_E_MEV
    t1 = ((1.0 + x) / x**3) * (2.0 * x * (1.0 + x) / (1.0 + 2.0 * x) - math.log(1.0 + 2.0 * x))
    t2 = math.log(1.0 + 2.0 * x) / (2.0 * x)
    t3 = -(1.0 + 3.0 * x) / (1.0 + 2.0 * x)**2
    return 2.0 * math.pi * R_E_CM**2 * (t1 + t2 + t3)

def dsigma_KN_dTe_cm2_MeV(E_MeV, Te_MeV):
    """Exact Klein-Nishina differential cross section dsigma/dTe (cm^2 / MeV per electron)."""
    Te_max = E_MeV / (1.0 + M_E_MEV / (2.0 * E_MeV))
    if Te_MeV <= 0.0 or Te_MeV >= Te_max:
        return 0.0
    Ep = E_MeV - Te_MeV
    cos_th = 1.0 - M_E_MEV * (1.0 / Ep - 1.0 / E_MeV)
    sin2_th = max(0.0, 1.0 - cos_th * cos_th)
    return math.pi * R_E_CM**2 * (M_E_MEV / E_MeV**2) * (Ep / E_MeV + E_MeV / Ep - sin2_th)

def sigma_BH_unscreened_cm2(E_MeV, Z):
    """Maximon (1968) high-accuracy unscreened Bethe-Heitler nuclear pair cross section (cm^2)."""
    k = E_MeV / M_E_MEV
    if k <= 2.0:
        return 0.0
    lk = math.log(2.0 * k)
    zeta3 = 1.2020569031595942
    s = (
        (28.0 / 9.0) * lk - 218.0 / 27.0
        + (2.0 / k)**2 * (
            6.0 * lk - 3.5 + (2.0 / 3.0) * lk**3 - lk**2
            - (math.pi**2 / 3.0) * lk + 2.0 * zeta3 + math.pi**2 / 6.0
        )
        - (2.0 / k)**4 * (3.0 / 16.0 * lk + 1.0 / 8.0)
        - (2.0 / k)**6 * (29.0 / 2304.0 * lk - 77.0 / 13824.0)
    )
    return ALPHA_EM * Z**2 * R_E_CM**2 * max(0.0, s)

def schiff_screening_ratio(E_MeV, Z):
    """Schiff (1951) Thomas-Fermi atomic screening reduction ratio for pair production."""
    k = E_MeV / M_E_MEV
    if k <= 2.05:
        return 1.0
    u = np.linspace(1e-4, 1.0 - 1e-4, 400)
    ep = 1.0 + (k - 2.0) * u
    em = k - ep
    L_unscr = np.log(2.0 * ep * em / k) - 0.5
    b_scr = 183.0 * (Z ** (-1.0 / 3.0))
    L_scr = -0.5 * np.log((k / (2.0 * ep * em))**2 + (1.0 / b_scr)**2) - 0.5
    w = ep**2 + em**2 + (2.0 / 3.0) * ep * em
    den = np.trapezoid(w * np.maximum(L_unscr, 0.0), ep)
    if den <= 0.0:
        return 1.0
    return float(np.trapezoid(w * np.maximum(L_scr, 0.0), ep) / den)

def water_photon_coeffs(E_MeV):
    """Mass attenuation coefficients (cm^2/g) and branching fractions for pure water (H2O)."""
    M_H2O = 18.01528
    mu_C = 10.0 * sigma_KN_cm2(E_MeV) * N_AVOGADRO / M_H2O
    s_O = sigma_BH_unscreened_cm2(E_MeV, 8) * schiff_screening_ratio(E_MeV, 8)
    s_H = sigma_BH_unscreened_cm2(E_MeV, 1) * schiff_screening_ratio(E_MeV, 1)
    mu_Pnuc = (s_O + 2.0 * s_H) * N_AVOGADRO / M_H2O
    k = E_MeV / M_E_MEV
    # Borsellino/Hubbell triplet pair production (threshold 4 m_e) with Z=8 screening
    s_trip = max(0.0, (28.0 / 9.0) * math.log(2.0 * k) - 100.0 / 9.0) * ALPHA_EM * R_E_CM**2
    mu_Ptrip = 10.0 * s_trip * schiff_screening_ratio(E_MeV, 8) * N_AVOGADRO / M_H2O
    mu_P = mu_Pnuc + mu_Ptrip
    mu_tot = mu_C + mu_P
    return mu_C, mu_P, mu_tot, mu_P / mu_tot, mu_C / mu_tot

def poisson_pmf(n, mu):
    if mu <= 0.0:
        return 1.0 if n == 0 else 0.0
    return math.exp(n * math.log(mu) - mu - math.lgamma(n + 1))

def feldman_cousins_upper(n_obs, b, cl=0.90, s_max=20.0, ds=0.002):
    """Exact Feldman & Cousins (PRD 57, 3873 (1998)) upper limit for Poisson(s+b)."""
    ns = np.arange(0, max(60, int(n_obs + b + 40)))
    mu_best = np.maximum(b, ns)
    p_best = np.array([poisson_pmf(int(n), float(mb)) for n, mb in zip(ns, mu_best)])
    last_in = 0.0
    s_grid = np.arange(0.0, s_max, ds)
    for s in s_grid:
        mu = s + b
        probs = np.array([poisson_pmf(int(n), mu) for n in ns])
        R = probs / np.maximum(p_best, 1e-300)
        order = np.argsort(-R, kind="stable")
        cum = 0.0
        accepted = set()
        for idx in order:
            accepted.add(int(ns[idx]))
            cum += probs[idx]
            if cum >= cl:
                break
        if n_obs in accepted:
            last_in = float(s)
    return last_in

def cousins_highland_upper(n_obs, b, sigma_rel, cl, bayesian_bkg=False):
    """
    One-sided Poisson upper limit with Gaussian relative efficiency systematic sigma_rel.
    - bayesian_bkg=False (used for b=0): frequentist Cousins-Highland (1992) integral over eps.
    - bayesian_bkg=True (used for b>0): Bayesian flat-prior posterior on s>=0 marginalized over eps.
    """
    z = np.linspace(-5.0, 5.0, 201)
    dz = z[1] - z[0]
    w = np.exp(-0.5 * z**2) / math.sqrt(2.0 * math.pi) * dz
    eps = 1.0 + sigma_rel * z
    mask = eps > 0.05
    eps, w = eps[mask], w[mask] / np.sum(w[mask])

    if not bayesian_bkg:
        # Exact Poisson CDF via regularized upper incomplete gamma = chi2 survival function
        lo, hi = 0.0, n_obs + 10.0 * math.sqrt(n_obs + 1.0) + 30.0
        df = 2 * (n_obs + 1)
        for _ in range(70):
            mid = 0.5 * (lo + hi)
            mus = eps * mid + b
            # P(Pois(mu) <= n_obs) = P(chi2_{2(n_obs+1)} >= 2*mu)
            cdfs = chi2.sf(2.0 * mus, df)
            if float(np.sum(w * cdfs)) > 1.0 - cl:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)
    else:
        s_hi = max(25.0, n_obs + 6.0 * math.sqrt(n_obs + 1.0))
        s_grid = np.linspace(0.0, s_hi, 2001)
        post = np.zeros_like(s_grid)
        log_fact = math.lgamma(n_obs + 1)
        for i, s in enumerate(s_grid):
            mus = eps * s + b
            pmfs = np.exp(n_obs * np.log(mus) - mus - log_fact)
            post[i] = float(np.sum(w * pmfs))
        cdf = np.cumsum(post)
        cdf = (cdf - cdf[0]) / (cdf[-1] - cdf[0])
        return float(np.interp(cl, cdf, s_grid))


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================
def main():
    t0 = time.time()
    print("=" * 78)
    print("PC-003659 VERIFICATION SUITE — MARKOVIAN DIÓSI-PENROSE COLLAPSE BOUNDS")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # SECTION 1: Prefactors, Conventions & MeV Elastic Nuclear Physics Checks
    # -------------------------------------------------------------------------
    print("\n[1] Theoretical Prefactors, Conventions & MeV Regime Validity")
    # Check quantum derivation vs Donadi 2021 / (8*pi) vs classical Larmor from Diósi heating
    assert abs(PREF_DIOSI - 3.421053e-65) / 3.421053e-65 < 1e-5
    assert abs(PREF_PENROSE / PREF_DIOSI - 8.0 * math.pi) < 1e-12
    # Classical Larmor check: heating dE/(M dt) = G hbar / (4 sqrt(pi) R0^3) => C_a = G hbar / (2 sqrt(pi) R0^3)
    # dGamma/dE = [Z^2 e^2 / (6 pi^2 eps0 c^3)] * [C_a / (hbar E)]
    pref_larmor = (E_CHG**2 / (6.0 * math.pi**2 * EPS0 * C_LIGHT**3)) * (G_N / (2.0 * math.sqrt(math.pi)))
    assert abs(pref_larmor / PREF_DIOSI - 1.0) < 1e-12
    print(f"  Diósi radiation prefactor:   {PREF_DIOSI:.6e} m^3/s (Larmor match: {pref_larmor/PREF_DIOSI:.12f})")
    print(f"  Penrose/Diósi R0 factor:     (8*pi)^(1/3) = {CONV_8PI_CBRT:.6f}")

    # Check e-N interference suppression F_1s(k) = (1 + (k a_K / 2)^2)^(-2) at MeV energies
    a_bohr_fm = 52917.7210903
    for nuc, Z, Emin in [("12C", 6, 12.5), ("16O", 8, 16.0)]:
        a_K = a_bohr_fm / Z
        k_min = Emin / HBAR_C_MEV_FM
        F1s = 1.0 / (1.0 + (0.5 * k_min * a_K)**2)**2
        assert F1s < 2.0e-10
        print(f"  {nuc} at {Emin:.1f} MeV: k*a_K = {k_min*a_K:.1f}, atomic F_1s(k) = {F1s:.2e} (< 2e-10)")

    # Check nuclear recoil and form-factor model-independence
    rec_12C_17 = (1.0 + 17.0 / (2.0 * M_12C_MEV))**(-2)
    rec_16O_88 = (1.0 + 88.0 / (2.0 * M_16O_MEV))**(-2)
    f_c12_ho_17 = F_ch_HO_sq(17.0, HO_12C_A, HO_12C_ALPHA)
    f_c12_ga_17 = F_ch_gauss_sq(17.0, R_RMS_12C_FM)
    f_o16_ho_30 = F_ch_HO_sq(30.0, HO_16O_A, HO_16O_ALPHA)
    f_o16_ga_30 = F_ch_gauss_sq(30.0, R_RMS_16O_FM)
    f_o16_ho_80 = F_ch_HO_sq(80.0, HO_16O_A, HO_16O_ALPHA)
    f_o16_ga_80 = F_ch_gauss_sq(80.0, R_RMS_16O_FM)
    assert abs(f_c12_ho_17 - f_c12_ga_17) / f_c12_ga_17 < 0.001
    assert abs(f_o16_ho_80 - f_o16_ga_80) / f_o16_ga_80 < 0.011
    print(f"  12C at 17 MeV: recoil factor = {rec_12C_17:.5f}, |F_ch|^2 = {f_c12_ga_17:.5f} (HO: {f_c12_ho_17:.5f})")
    print(f"  16O at 30/80 MeV: |F_HO|^2 = {f_o16_ho_30:.4f}/{f_o16_ho_80:.4f} (Gauss: {f_o16_ga_30:.4f}/{f_o16_ga_80:.4f}), recoil@88MeV = {rec_16O_88:.5f}")

    # -------------------------------------------------------------------------
    # SECTION 2: Published Baseline Reproductions (6 Benchmarks)
    # -------------------------------------------------------------------------
    print("\n[2] Published Baseline Validations")

    # 2a. XENONnT SR0 (PRL 136, 120201 / arXiv:2506.05507) Table S1 & Fig. S1
    def S_Xe(E_keV, alpha_p=1.25, beta_p=1.04):
        k = (E_keV * 1e3) / HBAR_C_EV_A
        Z = 54
        s = Z**2 + Z
        for i, (ni, ri) in enumerate(XE_ORBITALS):
            s -= 2.0 * Z * ni * (math.sin(ri * k) / (ri * k))
            s += ni * (ni - 1) * (math.sin(alpha_p * ri * k) / (alpha_p * ri * k))
            for j in range(i + 1, len(XE_ORBITALS)):
                nj, rj = XE_ORBITALS[j]
                arg = beta_p * abs(ri - rj) * k
                s += 2.0 * ni * nj * (1.0 if arg == 0.0 else math.sin(arg) / arg)
        return s

    N_Xe_per_t = (1e6 / 131.293) * N_AVOGADRO
    # Differential rate Events/(t*yr*keV) at R0 = 4.5e-10 m (95% CL red curve in XENONnT Fig. S1)
    xe_rates_45 = {Ek: N_Xe_per_t * YEAR_SEC * PREF_DIOSI * S_Xe(Ek) / ((4.5e-10)**3 * Ek) for Ek in [5, 30, 100, 140]}
    Es_keV = np.linspace(1.0, 140.0, 2000)
    I_Xe = float(np.trapezoid([S_Xe(Ek) / Ek for Ek in Es_keV], Es_keV))
    N_Xe_49 = 1.16 * N_Xe_per_t * YEAR_SEC * PREF_DIOSI * I_Xe / (4.9e-10)**3
    N_Xe_45 = 1.16 * N_Xe_per_t * YEAR_SEC * PREF_DIOSI * I_Xe / (4.5e-10)**3
    # CSL GRW equivalence check: lambda/r_C^2 <-> G m0^2 / (3 sqrt(pi) hbar R0^3)
    csl_equiv_45 = G_N * AMU_KG**2 / (3.0 * math.sqrt(math.pi) * HBAR * (4.5e-10)**3)
    assert 5.2 < xe_rates_45[5] < 5.6 and 3.2 < xe_rates_45[30] < 3.6
    assert 1.35 < xe_rates_45[100] < 1.55 and 1.20 < xe_rates_45[140] < 1.35
    assert abs(csl_equiv_45 - 3.60e-3) / 3.60e-3 < 0.01
    print(f"  XENONnT Fig. S1 (R0=4.5e-10 m): dR/dE = {xe_rates_45[5]:.2f} (5 keV), {xe_rates_45[30]:.2f} (30 keV), {xe_rates_45[100]:.2f} (100 keV), {xe_rates_45[140]:.2f} (140 keV) ev/(t*yr*keV)")
    print(f"  XENONnT 1.16 t*yr emitted photons: {N_Xe_49:.1f} (R0=4.9e-10 m, 90% CL), {N_Xe_45:.1f} (R0=4.5e-10 m, 95% CL); CSL equiv@4.5A = {csl_equiv_45:.2e} s^-1 m^-2")

    # 2b. Majorana 2023 Erratum & Gran Sasso 2021 convention audit
    R0_maj_diosi = 2.54e-10 / CONV_8PI_CBRT
    R0_gs_diosi = 5.4e-11 / CONV_8PI_CBRT
    assert abs(R0_maj_diosi - 8.671e-11) < 1e-13
    assert abs(R0_gs_diosi - 1.844e-11) < 1e-13
    print(f"  Convention unification: Majorana 2023 2.54e-10 m -> {R0_maj_diosi:.3e} m (2610.35608: 8.7e-11 m)")
    print(f"  Convention unification: Gran Sasso 2021 5.4e-11 m -> {R0_gs_diosi:.3e} m (unconverted in 2610.35608!)")

    # 2c. Vinante & Ulbricht 2021 cryostat heating benchmark
    R0_vu = (G_N * HBAR / (4.0 * math.sqrt(math.pi) * 1.0e-11)) ** (1.0 / 3.0)
    assert abs(R0_vu - 4.630e-12) < 1e-14
    print(f"  Vinante & Ulbricht 2021 (1e-11 W/kg): R0 > {R0_vu:.3e} m (published: 4.6e-12 m)")

    # 2d. Borexino 2026 PEP gamma lifetime & Feldman-Cousins reproduction
    S90_bx_fc = feldman_cousins_upper(3, 2.8, 0.90)
    S95_bx_fc = feldman_cousins_upper(3, 2.8, 0.95)
    tau_bx_pep = 2.04e31 * 8 * 10.94 * 0.270 / S90_bx_fc
    assert abs(S90_bx_fc - 4.62) < 0.01
    assert abs(tau_bx_pep - 1.043e32) / 1.043e32 < 0.01
    print(f"  Borexino 2026 PEP check: FC S90(3, 2.8) = {S90_bx_fc:.3f} (pub: 4.62), S95 = {S95_bx_fc:.3f}; tau_gamma >= {tau_bx_pep:.3e} yr (pub: 1.05e32 yr)")

    # 2e. Figurato et al. (2024, 2406.18494) exact 3D cube recalibration in Diósi convention
    m_C_kg = 12.011 * AMU_KG
    L_cube = 10.0e-6
    d_cube = 4.0 * L_cube
    tau_obs = 0.01
    n_C_graphite = 2.0 / (1.5 * math.sqrt(3.0) * (1.42e-10)**2 * 3.35e-10)
    N_cube = n_C_graphite * L_cube**3
    M_cube = N_cube * m_C_kg
    rho_graphite = M_cube / L_cube**3

    gl_x, gl_w = np.polynomial.legendre.leggauss(64)
    x_pos = 0.5 * L_cube * (gl_x + 1.0)
    w_pos = 0.5 * L_cube * gl_w
    x_tri = np.concatenate([-x_pos, x_pos])
    w_tri = np.concatenate([w_pos, w_pos]) * (1.0 - np.abs(x_tri) / L_cube) / L_cube

    def E_DP_cube_diosi(R0_val):
        s_n, s_w = np.polynomial.legendre.leggauss(120)
        s = 0.5 * (s_n + 1.0)
        ws = 0.5 * s_w
        scale = max(R0_val**2, L_cube**2)
        t = scale * s**2 / (1.0 - s**2)
        dt_ds = scale * 2.0 * s / (1.0 - s**2)**2
        a_arr = R0_val**2 + t
        # Vectorized evaluation over (t, x_tri)
        inv4a = 1.0 / (4.0 * a_arr[:, None])
        norm_a = 1.0 / np.sqrt(4.0 * math.pi * a_arr)
        I0 = norm_a * np.sum(w_tri[None, :] * np.exp(-(x_tri[None, :]**2) * inv4a), axis=1)
        Id = norm_a * np.sum(w_tri[None, :] * np.exp(-((x_tri[None, :] - d_cube)**2) * inv4a), axis=1)
        return float(4.0 * math.pi * G_N * M_cube**2 * np.sum(ws * dt_ds * (I0**2) * (I0 - Id)))

    tau_plat_diosi = HBAR / E_DP_cube_diosi(1.0e-10)
    tau_plat_penrose = tau_plat_diosi / (8.0 * math.pi)
    def solve_cube_R0(conv_mult):
        lo, hi = 1.0e-5, 1.0e-2
        for _ in range(60):
            mid = math.sqrt(lo * hi)
            if HBAR / (conv_mult * E_DP_cube_diosi(mid)) < tau_obs:
                lo = mid
            else:
                hi = mid
        return math.sqrt(lo * hi)

    R0_fig_cube_diosi = solve_cube_R0(1.0)
    R0_fig_cube_penrose = solve_cube_R0(8.0 * math.pi)
    R0_fig_asymp_diosi = (G_N * M_cube**2 * d_cube**2 * tau_obs / (12.0 * math.sqrt(math.pi) * HBAR))**(1.0 / 3.0)
    R0_fig_5e4_rescaled = 5.0e-4 / CONV_8PI_CBRT
    assert abs(R0_fig_cube_diosi - 1.3466e-4) / 1.3466e-4 < 0.002
    assert abs(R0_fig_cube_penrose - 3.9529e-4) / 3.9529e-4 < 0.002
    assert abs(R0_fig_5e4_rescaled - 1.7070e-4) / 1.7070e-4 < 0.001
    print(f"  Figurato 10 um graphite cube (N={N_cube:.3e}, rho={rho_graphite:.1f} kg/m^3):")
    print(f"    Plateau tau: {tau_plat_penrose:.2e} s (Penrose 8pi; pub ~6e-8 s) -> {tau_plat_diosi:.2e} s (Diósi)")
    print(f"    3D continuum cube upper bound: {R0_fig_cube_penrose:.4e} m (Penrose) -> {R0_fig_cube_diosi:.4e} m (Diósi; asymp {R0_fig_asymp_diosi:.4e} m)")
    print(f"    Rescaled Figurato rounded 5e-4 m -> {R0_fig_5e4_rescaled:.4e} m (Diósi)")

    # -------------------------------------------------------------------------
    # SECTION 3: TIER 1 — Borexino Complete 14-Year Dataset (arXiv:2604.08950)
    # -------------------------------------------------------------------------
    print("\n[3] TIER 1 (Primary Zero-Assumption Benchmark): Borexino 2026 (2604.08950)")
    N_C_bx = 2.04e31
    T_bx = 10.94 * YEAR_SEC
    eps_bx_164 = 0.270
    # Build exact Fig4.eps 16.4 MeV gamma response kernel
    bx_e1 = np.array([b[0] for b in BOREXINO_FIG4_GAMMA_MC])
    bx_e2 = np.array([b[1] for b in BOREXINO_FIG4_GAMMA_MC])
    bx_ec = 0.5 * (bx_e1 + bx_e2)
    bx_w = bx_e2 - bx_e1
    bx_v = np.array([b[2] for b in BOREXINO_FIG4_GAMMA_MC])
    area_tot = float(np.sum(bx_v * bx_w))
    in_win = (bx_ec >= 12.5) & (bx_ec <= 17.0)
    frac_in_win = float(np.sum(bx_v[in_win] * bx_w[in_win])) / area_tot
    mean_vis_164 = float(np.sum(bx_ec * bx_v * bx_w)) / area_tot
    std_vis_164 = math.sqrt(float(np.sum((bx_ec - mean_vis_164)**2 * bx_v * bx_w)) / area_tot)
    eps0_bx = eps_bx_164 / frac_in_win

    def borexino_convolved_integral(E_hi_vis=16.8, scale_mult=1.0, use_additive_offset=False):
        u_grid = bx_ec / 16.4
        du_grid = bx_w / 16.4
        p_u = bx_v / (area_tot / 16.4)
        Eg_grid = np.linspace(10.5, 28.0, 1751)
        dEg = Eg_grid[1] - Eg_grid[0]
        I_val = 0.0
        for Eg in Eg_grid:
            if not use_additive_offset:
                u_lo = 12.5 / (Eg * scale_mult)
                u_hi = E_hi_vis / (Eg * scale_mult)
                mask = (u_grid >= u_lo) & (u_grid <= u_hi)
                prob = float(np.sum(p_u[mask] * du_grid[mask]))
            else:
                # Additive shift test: E_vis shifted by (Eg - 16.4) relative to 16.4 MeV PDF
                ev_shifted = bx_ec + (Eg - 16.4)
                mask = (ev_shifted >= 12.5) & (ev_shifted <= E_hi_vis)
                prob = float(np.sum(bx_v[mask] * bx_w[mask])) / area_tot
            spec = F_ch_gauss_sq(Eg, R_RMS_12C_FM) / (Eg * (1.0 + Eg / (2.0 * M_12C_MEV))**2)
            I_val += eps0_bx * prob * spec * dEg
        return I_val

    I_bx_conv = borexino_convolved_integral(E_hi_vis=16.8, scale_mult=1.0)
    Es_168 = np.linspace(12.5, 16.8, 500)
    I_bx_flat = eps_bx_164 * float(np.trapezoid([F_ch_gauss_sq(E, R_RMS_12C_FM) / (E * (1.0 + E / (2.0 * M_12C_MEV))**2) for E in Es_168], Es_168))
    I_bx_scale_m4 = borexino_convolved_integral(E_hi_vis=16.8, scale_mult=0.96)
    I_bx_scale_p4 = borexino_convolved_integral(E_hi_vis=16.8, scale_mult=1.04)
    I_bx_offset = borexino_convolved_integral(E_hi_vis=16.8, use_additive_offset=True)
    assert abs(I_bx_conv - I_bx_flat) / I_bx_flat < 0.005

    # Statistical + systematic limits (sigma_sys = 5.5%: <0.2% N_C*T, 1-4% E-scale, 5% MC efficiency)
    S90_bx_zb_stat = float(0.5 * chi2.ppf(0.90, 8))
    S95_bx_zb_stat = float(0.5 * chi2.ppf(0.95, 8))
    S90_bx_zb_ch = cousins_highland_upper(3, 0.0, 0.055, 0.90, bayesian_bkg=False)
    S95_bx_zb_ch = cousins_highland_upper(3, 0.0, 0.055, 0.95, bayesian_bkg=False)
    S90_bx_bayes = cousins_highland_upper(3, 2.8, 0.055, 0.90, bayesian_bkg=True)
    S95_bx_bayes = cousins_highland_upper(3, 2.8, 0.055, 0.95, bayesian_bkg=True)

    def bx_R0(S_lim, I_val=I_bx_conv, include_H=False):
        Z2_eff = 36.0 + (12.0 / 9.0) * (1.0 + 15.0 / (2.0 * M_1H_MEV))**(-2) if include_H else 36.0
        return (N_C_bx * T_bx * PREF_DIOSI * Z2_eff * I_val / S_lim) ** (1.0 / 3.0)

    R0_bx_zb90 = bx_R0(S90_bx_zb_ch)
    R0_bx_zb95 = bx_R0(S95_bx_zb_ch)
    R0_bx_fc90 = bx_R0(S90_bx_fc)
    R0_bx_fc95 = bx_R0(S95_bx_fc)
    R0_bx_bay90 = bx_R0(S90_bx_bayes)
    R0_bx_bay95 = bx_R0(S95_bx_bayes)
    R0_bx_zb90_H = bx_R0(S90_bx_zb_ch, include_H=True)
    R0_bx_offset90 = bx_R0(S90_bx_zb_ch, I_val=I_bx_offset)
    R0_bx_m4 = bx_R0(S90_bx_zb_ch, I_val=I_bx_scale_m4)
    R0_bx_p4 = bx_R0(S90_bx_zb_ch, I_val=I_bx_scale_p4)

    assert abs(R0_bx_zb90 - 4.6751e-9) / 4.6751e-9 < 0.002
    assert abs(R0_bx_zb95 - 4.4463e-9) / 4.4463e-9 < 0.002
    assert abs(R0_bx_fc90 - 5.2951e-9) / 5.2951e-9 < 0.002
    assert abs(R0_bx_fc95 - 5.0128e-9) / 5.0128e-9 < 0.002
    assert abs(R0_bx_bay90 - 5.3480e-9) / 5.3480e-9 < 0.002
    assert abs(R0_bx_bay95 - 4.9851e-9) / 4.9851e-9 < 0.002
    assert abs(R0_bx_offset90 - 4.5115e-9) / 4.5115e-9 < 0.002
    assert abs(R0_bx_zb90_H - 4.7313e-9) / 4.7313e-9 < 0.002
    print(f"  Fig4.eps 16.4 MeV gamma kernel: mean={mean_vis_164:.3f} MeV (ratio {mean_vis_164/16.4:.4f}), std={std_vis_164:.3f} MeV, in-window={frac_in_win:.4f}")
    print(f"  Convolved I_bx = {I_bx_conv:.5f} (flat-eff check: {I_bx_flat:.5f}, +-4% E-scale: [{I_bx_scale_m4:.5f}, {I_bx_scale_p4:.5f}], offset: {I_bx_offset:.5f})")
    print(f"  Zero-bkg + 5.5% sys (Cousins-Highland, 12C only): S90={S90_bx_zb_ch:.3f}, S95={S95_bx_zb_ch:.3f}")
    print(f"    -> R0 > {R0_bx_zb90:.4e} m (90% CL, {R0_bx_zb90/4.9e-10:.2f}x XENONnT), {R0_bx_zb95:.4e} m (95% CL, {R0_bx_zb95/4.5e-10:.2f}x XENONnT)")
    print(f"  Zero-bkg stat-only (12C only): S90={S90_bx_zb_stat:.3f}, S95={S95_bx_zb_stat:.3f} -> R0 > {bx_R0(S90_bx_zb_stat):.4e} m (90%), {bx_R0(S95_bx_zb_stat):.4e} m (95%)")
    print(f"  Feldman-Cousins (N=3, b=2.8, 12C only): S90={S90_bx_fc:.3f}, S95={S95_bx_fc:.3f}")
    print(f"    -> R0 > {R0_bx_fc90:.4e} m (90% CL, {R0_bx_fc90/4.9e-10:.2f}x XENONnT), {R0_bx_fc95:.4e} m (95% CL, {R0_bx_fc95/4.5e-10:.2f}x XENONnT)")
    print(f"  Bayesian flat-prior (N=3, b=2.8, 5.5% sys): S90={S90_bx_bayes:.3f}, S95={S95_bx_bayes:.3f} -> R0 > {R0_bx_bay90:.4e} m (90%), {R0_bx_bay95:.4e} m (95%)")
    print(f"  Systematics checks (zero-bkg 90%): +-4% E-scale -> [{R0_bx_p4:.4e}, {R0_bx_m4:.4e}] m; additive offset -> {R0_bx_offset90:.4e} m; incl. 1H -> {R0_bx_zb90_H:.4e} m")

    # -------------------------------------------------------------------------
    # SECTION 4: TIER 2 — Super-Kamiokande I All-theta_C (1111.5031 Fig. 12)
    # -------------------------------------------------------------------------
    print("\n[4] TIER 2 (Uncut-Angle, Zero-Background Bound): Super-Kamiokande I All-theta_C (1111.5031)")

    # 4a. Water Cherenkov shift & pair opening angle & Compton >60 deg kinematic bound
    n_water = 1.333
    gamma_th = 1.0 / math.sqrt(1.0 - 1.0 / n_water**2)
    E_th_MeV = gamma_th * M_E_MEV
    T_th_MeV = E_th_MeV - M_E_MEV
    dE_ch_tot = E_th_MeV                  # Exact total-energy shift: E_e^rec = E_gamma - E_th
    dE_ch_kin = 2.0 * E_th_MeV - M_E_MEV  # Kinetic-energy shift: T_e^rec = E_gamma - (2 E_th - m_e)
    E_comp_60_max = 2.0 * M_E_MEV         # Exact kinematic ceiling for Compton gamma' at theta >= 60 deg
    assert abs(E_th_MeV - 0.7725) < 0.002 and abs(dE_ch_kin - 1.034) < 0.005
    print(f"  Water Cherenkov (n={n_water}): E_th={E_th_MeV:.4f} MeV (T_th={T_th_MeV:.4f} MeV)")
    print(f"  Pair energy shift: threshold-balance total-E dE={dE_ch_tot:.3f} MeV (nominal conservative: 1.30 MeV; extreme: 1.60 MeV)")
    print(f"  Pair opening angle 4*m_e/E: {math.degrees(4*M_E_MEV/20):.2f} deg (20 MeV), {math.degrees(4*M_E_MEV/50):.2f} deg (50 MeV) << 60 deg cut")
    print(f"  Kinematic Compton theta>=60 deg ceiling: E_gamma' <= 2*m_e*c^2 = {E_comp_60_max:.3f} MeV (below ring threshold)")

    # 4b. Verify water photon cross sections against NIST XCOM benchmarks
    muC10, muP10, mut10, fp10, _ = water_photon_coeffs(10.0)
    muC20, muP20, mut20, fp20, _ = water_photon_coeffs(20.0)
    muC50, muP50, mut50, fp50, _ = water_photon_coeffs(50.0)
    muC80, muP80, mut80, fp80, _ = water_photon_coeffs(80.0)
    assert abs(muC10 - 0.01704) < 0.0002 and 0.0045 < muP10 < 0.0052
    assert 0.41 < fp20 < 0.46 and 0.68 < fp50 < 0.72 and 0.78 < fp80 < 0.82
    print(f"  H2O photon coeffs (NIST XCOM check): 10 MeV mu_tot={mut10:.4f} (f_p={fp10:.3f}); 20 MeV {mut20:.4f} ({fp20:.3f}); 50 MeV {mut50:.4f} ({fp50:.3f}); 80 MeV {mut80:.4f} ({fp80:.3f})")

    # 4c. Exact 3D cylindrical fiducial-volume conversion balance (22.5 kt FV inside 32.5 kt ID)
    # ID cylinder: R_ID = 16.9 m, H_ID = 36.2 m; FV inset by 2.0 m: R_FV = 14.9 m, H_FV = 32.2 m
    R_id, H_id, d_buf = 16.9, 36.2, 2.0
    R_fv, H_fv = R_id - d_buf, H_id - 2.0 * d_buf
    lam_max_m = 0.605  # maximum photon mfp in water (at ~45 MeV: 60.5 cm)
    # Deterministic quadrature over (r, z, cos_theta, phi) inside FV
    rng = np.random.default_rng(42)
    n_mc_geom = 80000
    r_s = R_fv * np.sqrt(rng.uniform(0.0, 1.0, n_mc_geom))
    z_s = rng.uniform(-0.5 * H_fv, 0.5 * H_fv, n_mc_geom)
    cos_t = rng.uniform(-1.0, 1.0, n_mc_geom)
    sin_t = np.sqrt(1.0 - cos_t**2)
    phi = rng.uniform(0.0, 2.0 * math.pi, n_mc_geom)
    dx, dy, dz = sin_t * np.cos(phi), sin_t * np.sin(phi), cos_t
    # Distance from (r_s, 0, z_s) along (dx, dy, dz) to ID cylinder boundary
    a_q = dx**2 + dy**2
    b_q = 2.0 * r_s * dx
    c_q = r_s**2 - R_id**2
    t_rad = np.where(a_q > 1e-12, (-b_q + np.sqrt(np.maximum(0.0, b_q**2 - 4.0 * a_q * c_q))) / (2.0 * a_q), 1e9)
    t_top = np.where(dz > 1e-12, (0.5 * H_id - z_s) / dz, 1e9)
    t_bot = np.where(dz < -1e-12, (-0.5 * H_id - z_s) / dz, 1e9)
    l_wall = np.minimum(t_rad, np.minimum(t_top, t_bot))
    fv_balance = float(1.0 - np.mean(np.exp(-l_wall / lam_max_m)))
    assert fv_balance > 0.996
    print(f"  3D cylindrical FV conversion balance (22.5 kt inside 32.5 kt ID, lam=60.5 cm): {fv_balance*100:.2f}% (> 99.6%)")

    # 4d. SK-I all-theta_C count verification & cross-check with Fig. 14
    N_sk1_all = sum(SK1_ALL_THETAC_COUNTS)
    N_sk1_low_12 = sum(SK1_ALL_THETAC_COUNTS[2:7])   # 20-38 deg bins
    N_sk1_sig_12 = sum(SK1_ALL_THETAC_COUNTS[7:10])  # 38-50 deg bins
    N_sk1_gap_12 = sum(SK1_ALL_THETAC_COUNTS[10:17]) # 50-78 deg gap
    N_sk1_hi_12 = sum(SK1_ALL_THETAC_COUNTS[17:20])  # 78-90 deg bins
    assert N_sk1_all == 377 and N_sk1_low_12 == 47 and N_sk1_sig_12 == 245 and N_sk1_gap_12 == 35 and N_sk1_hi_12 == 50

    def sk1_eff_curve(E_rec, remove_cangle=True):
        for e1, e2, ef in SK1_EFF_BINS:
            if e1 <= E_rec <= e2:
                return min(1.0, ef / 0.95) if remove_cangle else ef
        return 0.0

    def compute_sk1_all_angle_integrals(dE_shift=1.30, remove_cangle=True):
        Eg_grid = np.linspace(16.0 + dE_shift, 88.0 + dE_shift, 1200)
        dEg = Eg_grid[1] - Eg_grid[0]
        I_pair, I_pair_comp1, I_full = 0.0, 0.0, 0.0
        for Eg in Eg_grid:
            spec = F_ch_HO_sq(Eg, HO_16O_A, HO_16O_ALPHA) / (Eg * (1.0 + Eg / (2.0 * M_16O_MEV))**2)
            _, _, _, fp, fc = water_photon_coeffs(Eg)
            ef_p = sk1_eff_curve(Eg - dE_shift, remove_cangle=remove_cangle)
            I_pair += fp * ef_p * spec * dEg
            I_full += ef_p * spec * dEg
            # Primary Compton electron lower bound: requires 1st recoil e- ALONE to have E_e in [16, 88] MeV
            # Restrict Eg <= 88.0 so total deposited energy never exceeds 800 p.e. even if secondary gamma' converts!
            if Eg <= 88.0:
                Te_max = Eg / (1.0 + M_E_MEV / (2.0 * Eg))
                Te_lo = 16.0 - M_E_MEV
                if Te_max > Te_lo:
                    Tes = np.linspace(Te_lo, min(Te_max, 88.0 - M_E_MEV), 80)
                    sig_kn = sigma_KN_cm2(Eg)
                    prob_c = float(np.trapezoid([dsigma_KN_dTe_cm2_MeV(Eg, te) / sig_kn * sk1_eff_curve(te + M_E_MEV, remove_cangle=remove_cangle) for te in Tes], Tes))
                    I_pair_comp1 += (fp * ef_p + fc * prob_c) * spec * dEg
                else:
                    I_pair_comp1 += fp * ef_p * spec * dEg
            else:
                I_pair_comp1 += fp * ef_p * spec * dEg
        return I_pair, I_pair_comp1, I_full

    I_sk1_pair, I_sk1_pc1, I_sk1_full = compute_sk1_all_angle_integrals(dE_shift=1.30, remove_cangle=True)
    I_sk1_pair_077, _, _ = compute_sk1_all_angle_integrals(dE_shift=0.77, remove_cangle=True)
    I_sk1_pair_160, I_sk1_pc1_160, _ = compute_sk1_all_angle_integrals(dE_shift=1.60, remove_cangle=True)
    I_sk1_pair_keep95, I_sk1_pc1_keep95, _ = compute_sk1_all_angle_integrals(dE_shift=1.30, remove_cangle=False)

    N_O_sk = (22.5e9 / 18.01528) * N_AVOGADRO
    T_sk1 = 1497.0 * 86400.0
    # Cousins-Highland on N_obs = 377 (zero background):
    # sigma_sys = sqrt(3.51%^2 [SK-I Table IV] + 5.0%^2 [conservative single-gamma margin]) = 6.11%
    sig_sk1_sys = math.hypot(0.0351, 0.05)
    S90_sk1_stat = float(0.5 * chi2.ppf(0.90, 2 * (N_sk1_all + 1)))
    S95_sk1_stat = float(0.5 * chi2.ppf(0.95, 2 * (N_sk1_all + 1)))
    S90_sk1_ch = cousins_highland_upper(N_sk1_all, 0.0, sig_sk1_sys, 0.90, bayesian_bkg=False)
    S95_sk1_ch = cousins_highland_upper(N_sk1_all, 0.0, sig_sk1_sys, 0.95, bayesian_bkg=False)
    S90_sk1_ch10 = cousins_highland_upper(N_sk1_all, 0.0, 0.10, 0.90, bayesian_bkg=False)

    def sk1_R0(I_val, S_lim):
        # Multiply by fv_balance (0.997) conservatively
        return (N_O_sk * T_sk1 * PREF_DIOSI * 64.0 * I_val * fv_balance / S_lim) ** (1.0 / 3.0)

    R0_sk1_pair90 = sk1_R0(I_sk1_pair, S90_sk1_ch)
    R0_sk1_pair95 = sk1_R0(I_sk1_pair, S95_sk1_ch)
    R0_sk1_pc1_90 = sk1_R0(I_sk1_pc1, S90_sk1_ch)
    R0_sk1_pc1_95 = sk1_R0(I_sk1_pc1, S95_sk1_ch)
    R0_sk1_full90 = sk1_R0(I_sk1_full, S90_sk1_ch)
    R0_sk1_full95 = sk1_R0(I_sk1_full, S95_sk1_ch)
    R0_sk1_pair90_10sys = sk1_R0(I_sk1_pair, S90_sk1_ch10)
    R0_sk1_pair90_160 = sk1_R0(I_sk1_pair_160, S90_sk1_ch)
    R0_sk1_pair90_077 = sk1_R0(I_sk1_pair_077, S90_sk1_ch)
    R0_sk1_pair90_k95 = sk1_R0(I_sk1_pair_keep95, S90_sk1_ch)

    assert abs(R0_sk1_pair90 - 7.3793e-9) / 7.3793e-9 < 0.002
    assert abs(R0_sk1_pair95 - 7.3055e-9) / 7.3055e-9 < 0.002
    assert abs(R0_sk1_pc1_90 - 8.2951e-9) / 8.2951e-9 < 0.002
    assert abs(R0_sk1_pc1_95 - 8.2121e-9) / 8.2121e-9 < 0.002
    assert abs(R0_sk1_full90 - 8.6529e-9) / 8.6529e-9 < 0.002
    assert abs(R0_sk1_full95 - 8.5664e-9) / 8.5664e-9 < 0.002
    assert abs(R0_sk1_pair90_10sys - 7.2637e-9) / 7.2637e-9 < 0.002
    assert abs(R0_sk1_pair90_k95 - 7.2542e-9) / 7.2542e-9 < 0.002
    print(f"  SK-I Fig. 12 total events (ALL theta_C, 16-88 MeV): N_obs = {N_sk1_all} (Low:{N_sk1_low_12}, Sig:{N_sk1_sig_12}, Gap:{N_sk1_gap_12}, Hi:{N_sk1_hi_12})")
    print(f"  Zero-bkg Cousins-Highland (sig_sys={sig_sk1_sys*100:.2f}%): S90={S90_sk1_ch:.2f} (stat:{S90_sk1_stat:.2f}), S95={S95_sk1_ch:.2f} (stat:{S95_sk1_stat:.2f})")
    print(f"  Pair-only (16O, NO theta_C cut):        I={I_sk1_pair:.4f} -> R0 > {R0_sk1_pair90:.4e} m (90%, {R0_sk1_pair90/4.9e-10:.1f}x XENONnT), {R0_sk1_pair95:.4e} m (95%)")
    print(f"  Pair + 1st-Compton e- (NO theta_C cut): I={I_sk1_pc1:.4f} -> R0 > {R0_sk1_pc1_90:.4e} m (90%, {R0_sk1_pc1_90/4.9e-10:.1f}x XENONnT), {R0_sk1_pc1_95:.4e} m (95%)")
    print(f"  Full single-gamma (NO theta_C cut):     I={I_sk1_full:.4f} -> R0 > {R0_sk1_full90:.4e} m (90%, {R0_sk1_full90/4.9e-10:.1f}x XENONnT), {R0_sk1_full95:.4e} m (95%)")
    print(f"  SK-I Pair-only sensitivity checks (90%): dE=0.77 MeV -> {R0_sk1_pair90_077:.4e} m; dE=1.60 MeV -> {R0_sk1_pair90_160:.4e} m; 10% sys -> {R0_sk1_pair90_10sys:.4e} m; keep 0.95 -> {R0_sk1_pair90_k95:.4e} m")

    # -------------------------------------------------------------------------
    # SECTION 5: TIER 3 — Super-Kamiokande I–III Combined Spectral Fit (1111.5031)
    # -------------------------------------------------------------------------
    print("\n[5] TIER 3 (Background-Modeled Spectral Fit): SK-I + SK-II + SK-III (2853 d = 175.8 kt*yr)")
    sk_phases = [
        ("SK-I",   SK1_DATA, SK1_NUMU_CC, SK1_NUE_CC, SK1_NC, SK1_MUPI, 1497.0, 16.0, 1.000, 0.785, 0.0351),
        ("SK-II",  SK2_DATA, SK2_NUMU_CC, SK2_NUE_CC, SK2_NC, SK2_MUPI,  794.0, 17.5, 0.692 / 0.785, 0.692, 0.0465),
        ("SK-III", SK3_DATA, SK3_NUMU_CC, SK3_NUE_CC, SK3_NC, SK3_MUPI,  562.0, 16.0, 0.767 / 0.785, 0.767, 0.0341),
    ]

    def profile_logL_phase_grid(d, b1, b2, b3, b4, s_grid_2d, nc_prior=True):
        """Vectorized EM/Newton profile Poisson log-likelihood over a grid of signal spectra s_grid_2d (N_A, 18)."""
        N_A = s_grid_2d.shape[0]
        c1 = np.ones((N_A, 1))
        c2 = np.ones((N_A, 1))
        c3 = np.ones((N_A, 1))
        c4 = np.ones((N_A, 1))
        d2 = d[None, :]
        b1_2, b2_2, b3_2, b4_2 = b1[None, :], b2[None, :], b3[None, :], b4[None, :]
        sb1, sb2, sb3, sb4 = float(np.sum(b1)), float(np.sum(b2)), float(np.sum(b3)), float(np.sum(b4))
        for _ in range(160):
            mu = np.maximum(s_grid_2d + c1 * b1_2 + c2 * b2_2 + c3 * b3_2 + c4 * b4_2, 1e-12)
            r = d2 / mu
            c1 = np.maximum(1e-6, c1 * np.sum(b1_2 * r, axis=1, keepdims=True) / sb1)
            c2 = np.maximum(1e-6, c2 * np.sum(b2_2 * r, axis=1, keepdims=True) / sb2)
            if nc_prior:
                g3 = np.sum(b3_2 * (r - 1.0), axis=1, keepdims=True) - (c3 - 1.0)
                h3 = -np.sum(d2 * (b3_2 / mu)**2, axis=1, keepdims=True) - 1.0
                c3 = np.maximum(0.0, c3 - g3 / h3)
            else:
                c3 = np.maximum(1e-6, c3 * np.sum(b3_2 * r, axis=1, keepdims=True) / sb3)
                c4 = np.maximum(1e-6, c4 * np.sum(b4_2 * r, axis=1, keepdims=True) / sb4)
        mu = np.maximum(s_grid_2d + c1 * b1_2 + c2 * b2_2 + c3 * b3_2 + c4 * b4_2, 1e-12)
        mask = d > 0
        dev = 2.0 * np.sum(mu - d2, axis=1) + 2.0 * np.sum(d2[:, mask] * np.log(d2[:, mask] / mu[:, mask]), axis=1)
        if nc_prior:
            dev += (c3[:, 0] - 1.0)**2
        return -0.5 * dev

    # 5a. Baseline Validation: reproduce SK-I/II/III LMA DSNB interacting-rate limits (2109.11174 Table IX)
    lma_norm = SK_LMA_RAW / np.sum(SK_LMA_RAW)
    rate_grid = np.linspace(0.0, 25.0, 251)
    ll_lma_comb = np.zeros_like(rate_grid)
    lma_limits = {}
    for nm, d, b1, b2, b3, b4, days, e_thr, _, eff_tot, _ in sk_phases:
        t_yr = days / 365.25
        tmpl = lma_norm.copy()
        if e_thr > 16.0:
            tmpl[0] *= (20.0 - e_thr) / 4.0
            tmpl /= np.sum(tmpl)
        s_2d = (rate_grid * t_yr * eff_tot)[:, None] * tmpl[None, :]
        ll = profile_logL_phase_grid(d, b1, b2, b3, b4, s_2d, nc_prior=True)
        ll -= np.max(ll)
        ll_lma_comb += ll
        post = np.exp(ll)
        cdf = np.cumsum(post) / np.sum(post)
        lma_limits[nm] = (float(rate_grid[np.argmax(ll)]), float(np.interp(0.90, cdf, rate_grid)))
    ll_lma_comb -= np.max(ll_lma_comb)
    post_lma = np.exp(ll_lma_comb)
    cdf_lma = np.cumsum(post_lma) / np.sum(post_lma)
    lma_comb_90 = float(np.interp(0.90, cdf_lma, rate_grid))
    assert 3.5 < lma_limits["SK-I"][1] < 4.5 and 11.5 < lma_limits["SK-III"][1] < 13.5
    print(f"  Baseline validation (LMA DSNB 90% CL interacting ev/yr): SK-I={lma_limits['SK-I'][1]:.1f} (pub 4.2), SK-II={lma_limits['SK-II'][1]:.1f} (pub 11.8), SK-III={lma_limits['SK-III'][1]:.1f} (pub 12.4), Comb={lma_comb_90:.1f}")

    # 5b. Physical Highland/Moliere MCS + Bethe-Heitler pair theta_C acceptance substantiation (< 0.6 s)
    #     Quantifies Cherenkov-ring angular broadening of 16-88 MeV gamma -> e+e- pairs in water (X0=36.08 cm)
    #     vs single e+ of equal energy, via BOTH:
    #       (i) Deterministic Highland/Moliere MCS + BH sharing integration calibrated to SK-I Fig. 9 (9.ps);
    #       (ii) Vectorized 3D 3-hit Cherenkov-cone peak reconstruction (1111.5031 Sec. II.I) with two-cone cross-hits.
    X0_water = 36.08   # cm (PDG water radiation length)
    a_ion_w = 2.05     # MeV/cm (5-80 MeV average collisional stopping power in water)
    Es_hl = 13.6       # MeV (Highland/Lynch-Dahl MCS constant)
    th_C0_deg = math.degrees(math.acos(1.0 / n_water))

    def track_mcs_med_deg(E0):
        if E0 <= E_th_MeV + 0.05:
            return 0.0, 0.0, 0.0
        L = X0_water * math.log((E0 + a_ion_w * X0_water) / (E_th_MeV + a_ion_w * X0_water))
        ds = L / 64.0
        s_m = (np.arange(64) + 0.5) * ds
        E_s = (E0 + a_ion_w * X0_water) * np.exp(-s_m / X0_water) - a_ion_w * X0_water
        p_s = np.sqrt(np.maximum(E_s**2 - M_E_MEV**2, 1e-8))
        b_s = p_s / E_s
        sin2 = np.maximum(0.0, 1.0 - 1.0 / (n_water * b_s)**2)
        c_hl = 1.0 + 0.038 * np.log(np.maximum(s_m / (X0_water * b_s**2), 1e-3))
        var3d = 2.0 * np.cumsum((Es_hl / (b_s * p_s))**2 * (ds / X0_water)) * (c_hl**2)
        w = sin2 * ds
        wt = float(np.sum(w))
        idx = int(np.searchsorted(np.cumsum(w) / wt, 0.5))
        return L, math.degrees(math.sqrt(var3d[min(idx, 63)])), wt

    def pair_bh_spread_ratio(E_gam, n_x=31):
        L_e, th_e, _ = track_mcs_med_deg(E_gam)
        xmin = (E_th_MeV + 0.1) / E_gam
        xs = np.linspace(xmin, 1.0 - xmin, n_x)
        wbh = xs**2 + (1.0 - xs)**2 + (2.0 / 3.0) * xs * (1.0 - xs)
        wbh /= np.sum(wbh)
        th_p_vals = []
        for x in xs:
            Ep, Em = x * E_gam, (1.0 - x) * E_gam
            _, thp, wp = track_mcs_med_deg(Ep)
            _, thm, wm = track_mcs_med_deg(Em)
            var_p = math.degrees(M_E_MEV / Ep)**2 + thp**2
            var_m = math.degrees(M_E_MEV / Em)**2 + thm**2
            th_p_vals.append(math.sqrt((wp * var_p + wm * var_m) / max(wp + wm, 1e-12)))
        th_bh_avg = float(np.sum(wbh * np.array(th_p_vals)))
        _, th_half, _ = track_mcs_med_deg(0.5 * E_gam)
        th_sym = math.hypot(math.degrees(2.0 * M_E_MEV / E_gam), th_half)
        return L_e, th_e, th_bh_avg, th_sym, th_bh_avg / th_e, th_sym / th_e

    f9_b1 = np.array([b[0] for b in SK1_FIG9_THETAC_BINS])
    f9_b2 = np.array([b[1] for b in SK1_FIG9_THETAC_BINS])
    f9_h = np.array([b[2] for b in SK1_FIG9_THETAC_BINS])
    f9_p = (f9_h * (f9_b2 - f9_b1)) / np.sum(f9_h * (f9_b2 - f9_b1))

    def fig9_stretched_acc(R_scale, anchor=th_C0_deg):
        lo = anchor + R_scale * (f9_b1 - anchor)
        hi = anchor + R_scale * (f9_b2 - anchor)
        ov = np.maximum(0.0, np.minimum(hi, 50.0) - np.maximum(lo, 38.0))
        return float(np.sum(f9_p * ov / (hi - lo)))

    eps_fig9_base = fig9_stretched_acc(1.0)
    assert 0.94 < eps_fig9_base < 0.96

    def vec_3hit_thetaC_acc(is_pair, E_tot, n_events=300, sigma_det_deg=2.5, f_scat=0.05, seed=2026):
        rng_c = np.random.default_rng(seed)
        sig_det = math.radians(sigma_det_deg)
        N_pe_tot = min(180, max(60, int(round(5.5 * (E_tot - (2.0 if is_pair else 1.0) * E_th_MeV)))))
        n_sub = 10
        if not is_pair:
            E_legs = np.full((n_events, 1), E_tot)
            th_init = np.zeros((n_events, 1))
            phi_init = np.zeros((n_events, 1))
            n_legs = 1
        else:
            xmin = (E_th_MeV + 0.15) / E_tot
            xs = np.empty(n_events)
            need = np.ones(n_events, dtype=bool)
            while np.any(need):
                m = int(np.sum(need))
                xc = rng_c.uniform(xmin, 1.0 - xmin, m)
                ok = rng_c.uniform(0.0, 1.0, m) < (xc**2 + (1.0 - xc)**2 + (2.0 / 3.0) * xc * (1.0 - xc))
                idx_n = np.where(need)[0]
                xs[idx_n[ok]] = xc[ok]
                need[idx_n[ok]] = False
            Ep, Em = xs * E_tot, (1.0 - xs) * E_tot
            u1, u2 = rng_c.uniform(0.0, 0.99, n_events), rng_c.uniform(0.0, 0.99, n_events)
            phi0 = rng_c.uniform(0.0, 2.0 * math.pi, n_events)
            E_legs = np.stack([Ep, Em], axis=1)
            th_init = np.stack([(M_E_MEV / Ep) * np.sqrt(u1 / (1.0 - u1)), (M_E_MEV / Em) * np.sqrt(u2 / (1.0 - u2))], axis=1)
            phi_init = np.stack([phi0, phi0 + math.pi], axis=1)
            n_legs = 2
        L_legs = X0_water * np.log((E_legs + a_ion_w * X0_water) / (E_th_MeV + a_ion_w * X0_water))
        u_all = np.empty((n_events, n_legs, n_sub, 3))
        thC_all = np.empty((n_events, n_legs, n_sub))
        w_all = np.empty((n_events, n_legs, n_sub))
        for lg in range(n_legs):
            E0, L = E_legs[:, lg], L_legs[:, lg]
            ds = L / n_sub
            c_hl = np.maximum(0.7, 1.0 + 0.038 * np.log(np.maximum(L / X0_water, 1e-3)))
            thi, phii = th_init[:, lg], phi_init[:, lg]
            u = np.stack([np.sin(thi) * np.cos(phii), np.sin(thi) * np.sin(phii), np.cos(thi)], axis=1)
            for k in range(n_sub):
                s_m = (k + 0.5) * ds
                E_m = (E0 + a_ion_w * X0_water) * np.exp(-s_m / X0_water) - a_ion_w * X0_water
                p_m = np.sqrt(np.maximum(E_m**2 - M_E_MEV**2, 1e-6))
                b_m = p_m / E_m
                thC_all[:, lg, k] = np.arccos(np.clip(1.0 / (n_water * b_m), -1.0, 1.0))
                w_all[:, lg, k] = np.maximum(0.0, 1.0 - 1.0 / (n_water * b_m)**2) * ds
                sig_s = c_hl * (Es_hl / (b_m * p_m)) * np.sqrt(ds / X0_water)
                for _half in range(2):
                    ref = np.where((np.abs(u[:, 2]) < 0.9)[:, None], np.array([0.0, 0.0, 1.0]), np.array([1.0, 0.0, 0.0]))
                    e1 = np.cross(u, ref)
                    e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
                    e2 = np.cross(u, e1)
                    d1 = rng_c.normal(0.0, sig_s / math.sqrt(2.0))
                    d2 = rng_c.normal(0.0, sig_s / math.sqrt(2.0))
                    u = u + d1[:, None] * e1 + d2[:, None] * e2
                    u /= np.linalg.norm(u, axis=1, keepdims=True)
                    if _half == 0:
                        u_all[:, lg, k, :] = u
        M = n_legs * n_sub
        u_flat = u_all.reshape(n_events, M, 3)
        thC_flat = thC_all.reshape(n_events, M)
        cdf = np.cumsum(w_all.reshape(n_events, M), axis=1)
        cdf /= cdf[:, -1:]
        cell_idx = np.clip(np.sum(rng_c.uniform(0.0, 1.0, (n_events, N_pe_tot))[:, :, None] > cdf[:, None, :], axis=2), 0, M - 1)
        ev_idx = np.arange(n_events)[:, None]
        u_ph, th_ph = u_flat[ev_idx, cell_idx], thC_flat[ev_idx, cell_idx]
        ref = np.where((np.abs(u_ph[:, :, 2]) < 0.9)[:, :, None], np.array([0.0, 0.0, 1.0]), np.array([1.0, 0.0, 0.0]))
        e1 = np.cross(u_ph, ref)
        e1 /= np.linalg.norm(e1, axis=2, keepdims=True)
        e2 = np.cross(u_ph, e1)
        phis = rng_c.uniform(0.0, 2.0 * math.pi, (n_events, N_pe_tot))
        V = np.cos(th_ph)[:, :, None] * u_ph + np.sin(th_ph)[:, :, None] * (np.cos(phis)[:, :, None] * e1 + np.sin(phis)[:, :, None] * e2)
        V += rng_c.normal(0.0, sig_det, V.shape)
        V /= np.linalg.norm(V, axis=2, keepdims=True)
        n_sc = max(1, int(round(f_scat * N_pe_tot)))
        sc = rng_c.normal(size=(n_events, n_sc, 3))
        sc /= np.linalg.norm(sc, axis=2, keepdims=True)
        V = np.concatenate([V, sc], axis=1)
        N_tot = V.shape[1]
        n_trip = 450
        i1 = rng_c.integers(0, N_tot, (n_events, n_trip))
        i2 = (i1 + rng_c.integers(1, N_tot - 1, (n_events, n_trip))) % N_tot
        i3 = (i2 + rng_c.integers(1, N_tot - 2, (n_events, n_trip))) % N_tot
        i3 = np.where(i3 == i1, (i3 + 1) % N_tot, i3)
        v1, v2, v3 = V[ev_idx, i1], V[ev_idx, i2], V[ev_idx, i3]
        ax = np.cross(v2 - v1, v3 - v1)
        na = np.linalg.norm(ax, axis=2, keepdims=True)
        ax = np.where(na > 1e-6, ax / np.maximum(na, 1e-12), 0.0)
        th_deg = np.degrees(np.arccos(np.clip(np.abs(np.sum(ax * v1, axis=2)), 0.0, 1.0)))
        peaks = np.empty(n_events)
        for ev in range(n_events):
            h, _ = np.histogram(th_deg[ev], bins=90, range=(0.0, 90.0))
            sm = np.convolve(h, [0.25, 0.5, 0.25], mode="same")
            peaks[ev] = np.argmax(sm) + 0.5
        return float(np.mean((peaks >= 38.0) & (peaks <= 50.0)))

    E_mcs_pts = [20.0, 35.0, 55.0, 80.0]
    w_dp_pts = [water_photon_coeffs(E)[3] * F_ch_HO_sq(E, HO_16O_A, HO_16O_ALPHA) / E for E in E_mcs_pts]
    w_dp_pts = np.array(w_dp_pts) / sum(w_dp_pts)
    R_bh_pts, eps_f9_pts, eps_3h_e, eps_3h_p = [], [], [], []
    for E in E_mcs_pts:
        _, th_e, th_p_bh, th_p_sym, r_bh, r_sym = pair_bh_spread_ratio(E)
        R_bh_pts.append((E, th_e, th_p_bh, r_bh, r_sym))
        eps_f9_pts.append(fig9_stretched_acc(r_bh))
        eps_3h_e.append(vec_3hit_thetaC_acc(False, E))
        eps_3h_p.append(vec_3hit_thetaC_acc(True, E))
    eps_pair_f9_dp = float(np.sum(w_dp_pts * np.array(eps_f9_pts)))
    eps_pair_3h_dp = float(np.sum(w_dp_pts * np.array(eps_3h_p)))
    eps_e_3h_dp = float(np.sum(w_dp_pts * np.array(eps_3h_e)))
    assert 0.85 < eps_pair_f9_dp < 0.94
    assert 0.75 < eps_pair_3h_dp < 0.95
    assert eps_3h_p[0] >= 0.70 and eps_3h_p[-1] <= 0.98
    print(f"  Highland/Moliere MCS + BH pair theta_C physics (X0={X0_water} cm, SK-I Fig. 9 base={eps_fig9_base*100:.1f}%):")
    print(f"    20/55/80 MeV med 3D spread: e+={R_bh_pts[0][1]:.1f}/{R_bh_pts[2][1]:.1f}/{R_bh_pts[3][1]:.1f} deg -> BH-pair={R_bh_pts[0][2]:.1f}/{R_bh_pts[2][2]:.1f}/{R_bh_pts[3][2]:.1f} deg (R_BH={R_bh_pts[0][3]:.2f}-{R_bh_pts[3][3]:.2f}x)")
    print(f"    SK-I Fig. 9 stretched pair acc (DP-weighted): {eps_pair_f9_dp*100:.1f}% (range {min(eps_f9_pts)*100:.1f}-{max(eps_f9_pts)*100:.1f}%)")
    print(f"    3D 3-hit cone estimator [20/35/55/80 MeV]: e+={eps_3h_e[0]*100:.1f}/{eps_3h_e[1]*100:.1f}/{eps_3h_e[2]*100:.1f}/{eps_3h_e[3]*100:.1f}% (DP-wt {eps_e_3h_dp*100:.1f}%) | pair={eps_3h_p[0]*100:.1f}/{eps_3h_p[1]*100:.1f}/{eps_3h_p[2]*100:.1f}/{eps_3h_p[3]*100:.1f}% (DP-wt {eps_pair_3h_dp*100:.1f}%)")

    # 5c. DP spectral fit across SK-I+II+III with Bayesian flat-prior + efficiency marginalization (matching 1111.5031 Eq. 4)
    #     AND CCGV profile-likelihood ratio cross-check!
    # Build DP bin templates at reference R0_ref = 1.0e-8 m (A = (1e-8 / R0)^3)
    def build_sk_dp_templates(mode="pair_only", rel_cangle_eff=1.0, dE_shift=1.30):
        # rel_cangle_eff = ratio of pair/gamma theta_C in [38,50] acceptance to SK e+ acceptance (0.95)
        tmpls = {}
        for nm, _, _, _, _, _, days, e_thr, eff_sc, _, _ in sk_phases:
            T = days * 86400.0
            s_bin = np.zeros(18)
            for b in range(18):
                e_lo = max(16.0 + 4.0 * b, e_thr)
                e_hi = 20.0 + 4.0 * b
                if e_hi <= e_lo:
                    continue
                Es = np.linspace(e_lo, e_hi, 80)
                vals = []
                for Er in Es:
                    Eg = Er + dE_shift
                    ef = sk1_eff_curve(Er, remove_cangle=False) * eff_sc * rel_cangle_eff
                    _, _, _, fp, _ = water_photon_coeffs(Eg)
                    w_ch = fp if mode == "pair_only" else 1.0
                    vals.append(ef * w_ch * F_ch_HO_sq(Eg, HO_16O_A, HO_16O_ALPHA) / (Eg * (1.0 + Eg / (2.0 * M_16O_MEV))**2))
                I_b = float(np.trapezoid(vals, Es))
                s_bin[b] = N_O_sk * T * PREF_DIOSI * 64.0 * I_b * fv_balance / (1.0e-8)**3
            tmpls[nm] = s_bin
        return tmpls

    def fit_sk123_dp(mode="pair_only", rel_cangle_eff=1.0, nc_prior=True, sig_eff_extra=0.05):
        tmpls = build_sk_dp_templates(mode=mode, rel_cangle_eff=rel_cangle_eff)
        A_grid = np.linspace(0.0, 1.5, 301)
        ll_tot = np.zeros_like(A_grid)
        for nm, d, b1, b2, b3, b4, _, _, _, _, sig_eff in sk_phases:
            s_2d = A_grid[:, None] * tmpls[nm][None, :]
            ll_tot += profile_logL_phase_grid(d, b1, b2, b3, b4, s_2d, nc_prior=nc_prior)
        ll_tot -= np.max(ll_tot)
        # Marginalize likelihood over global efficiency systematic sigma_glob = hypot(0.038, sig_eff_extra)
        sig_glob = math.hypot(0.038, sig_eff_extra)
        z = np.linspace(-4.0, 4.0, 81)
        dz = z[1] - z[0]
        w = np.exp(-0.5 * z**2) / math.sqrt(2.0 * math.pi) * dz
        eps_g = 1.0 + sig_glob * z
        m_e = eps_g > 0.1
        eps_g, w = eps_g[m_e], w[m_e] / np.sum(w[m_e])
        L_raw = np.exp(ll_tot)
        L_marg = np.array([float(np.sum(w * np.interp(a * eps_g, A_grid, L_raw, right=0.0))) for a in A_grid])
        # Bayesian flat-prior (A >= 0) credible upper limits (SK's method in 1111.5031!)
        cdf = np.cumsum(L_marg)
        cdf = (cdf - cdf[0]) / (cdf[-1] - cdf[0])
        A_best = float(A_grid[np.argmax(L_marg)])
        A90_bay = float(np.interp(0.90, cdf, A_grid))
        A95_bay = float(np.interp(0.95, cdf, A_grid))
        # Frequentist profile-likelihood ratio q_tilde (CCGV 2011 one-sided: dchi2 = 1.6424 for 90%, 2.7055 for 95%)
        dchi2 = -2.0 * np.log(np.maximum(L_marg, 1e-300) / np.max(L_marg))
        idx_min = int(np.argmin(dchi2))
        A90_plr = float(np.interp(1.6424, dchi2[idx_min:], A_grid[idx_min:]))
        A95_plr = float(np.interp(2.7055, dchi2[idx_min:], A_grid[idx_min:]))
        tot_s_ref = sum(float(np.sum(tmpls[k])) for k in tmpls)
        return {
            "A_best": A_best, "N_best": A_best * tot_s_ref,
            "N90_bay": A90_bay * tot_s_ref,
            "R90_bay": 1.0e-8 / (A90_bay ** (1.0 / 3.0)),
            "R95_bay": 1.0e-8 / (A95_bay ** (1.0 / 3.0)),
            "R90_plr": 1.0e-8 / (A90_plr ** (1.0 / 3.0)),
            "R95_plr": 1.0e-8 / (A95_plr ** (1.0 / 3.0)),
        }

    res_sk_pair_nom = fit_sk123_dp("pair_only", rel_cangle_eff=1.0, nc_prior=True)
    res_sk_pair_free = fit_sk123_dp("pair_only", rel_cangle_eff=1.0, nc_prior=False)
    res_sk_full_nom = fit_sk123_dp("full_gamma", rel_cangle_eff=1.0, nc_prior=True)
    assert abs(res_sk_pair_nom["R90_bay"] - 1.4404e-8) / 1.4404e-8 < 0.002
    assert abs(res_sk_pair_nom["R95_bay"] - 1.3595e-8) / 1.3595e-8 < 0.002
    assert abs(res_sk_pair_nom["R90_plr"] - 1.5326e-8) / 1.5326e-8 < 0.002
    assert abs(res_sk_pair_free["R90_bay"] - 1.4476e-8) / 1.4476e-8 < 0.002
    assert abs(res_sk_full_nom["R90_bay"] - 1.9071e-8) / 1.9071e-8 < 0.002
    print(f"  SK-I-III Pair-only (eps_thetaC = 0.95, NC 100% prior, +sys):")
    print(f"    Bayesian flat-prior: R0 > {res_sk_pair_nom['R90_bay']:.4e} m (90% CL, {res_sk_pair_nom['R90_bay']/4.9e-10:.1f}x XENONnT), {res_sk_pair_nom['R95_bay']:.4e} m (95% CL)")
    print(f"    Profile-likelihood:  R0 > {res_sk_pair_nom['R90_plr']:.4e} m (90% CL), {res_sk_pair_nom['R95_plr']:.4e} m (95% CL); N_best={res_sk_pair_nom['N_best']:.1f}, N90_bay={res_sk_pair_nom['N90_bay']:.1f}")
    print(f"  SK-I-III Pair-only (all 4 bkg 100% free): Bayesian R0 > {res_sk_pair_free['R90_bay']:.4e} m (90%), {res_sk_pair_free['R95_bay']:.4e} m (95%)")
    print(f"  SK-I-III Full-gamma (eps_thetaC = 0.95, NC 100% prior): Bayesian R0 > {res_sk_full_nom['R90_bay']:.4e} m (90%), {res_sk_full_nom['R95_bay']:.4e} m (95%)")

    # Sensitivity scan over pair-production theta_C in [38,50] acceptance (0.50 to 0.95)
    print("  Sensitivity scan over pair-production theta_C in [38,50] deg acceptance (Bayesian 90% / 95% CL):")
    for eps_th in [0.50, 0.70, 0.85, 0.95]:
        r_scan = fit_sk123_dp("pair_only", rel_cangle_eff=eps_th / 0.95, nc_prior=True)
        print(f"    eps_thetaC = {eps_th:.2f}: R0 > {r_scan['R90_bay']:.4e} m (90% CL), {r_scan['R95_bay']:.4e} m (95% CL)")
        if abs(eps_th - 0.50) < 1e-6:
            assert r_scan["R90_bay"] > 1.15e-8

    # -------------------------------------------------------------------------
    # SECTION 6: TIER 4 — Complementary THz Heating Bound (Lunar Heat Flow)
    # -------------------------------------------------------------------------
    print("\n[6] TIER 4 (Complementary THz Heating Bound): Lunar Heat Flow (Ocampo et al. 2406.04463)")
    M_moon = 7.342e22      # kg
    R_moon = 1.7374e6      # m
    A_moon = 4.0 * math.pi * R_moon**2
    F_moon_mean, F_moon_sig = 4.9e-3, 0.2e-3  # W/m^2 (Chang'E-2 / Diviner, 2406.04463)
    F_moon_90 = F_moon_mean + float(norm.ppf(0.90)) * F_moon_sig
    F_moon_95 = F_moon_mean + float(norm.ppf(0.95)) * F_moon_sig
    F_moon_3s = F_moon_mean + 3.0 * F_moon_sig
    F_apollo_max = 18.0e-3 # W/m^2 (Apollo 15/17 upper value)

    def moon_R0(F_W_m2):
        PM = F_W_m2 * A_moon / M_moon
        return (G_N * HBAR / (4.0 * math.sqrt(math.pi) * PM)) ** (1.0 / 3.0), PM

    R0_moon_cen, PM_cen = moon_R0(F_moon_mean)
    R0_moon_90, PM_90 = moon_R0(F_moon_90)
    R0_moon_95, PM_95 = moon_R0(F_moon_95)
    R0_moon_3s, _ = moon_R0(F_moon_3s)
    R0_apollo, PM_ap = moon_R0(F_apollo_max)
    assert abs(R0_moon_90 - 7.1962e-12) / 7.1962e-12 < 0.002
    assert abs(R0_moon_95 - 7.1627e-12) / 7.1627e-12 < 0.002
    assert abs(R0_apollo - 4.7438e-12) / 4.7438e-12 < 0.002
    assert R0_moon_95 > R0_vu  # Strictly improves on Vinante & Ulbricht 2021!
    print(f"  Lunar heat flow 4.9+-0.2 mW/m^2: P/M = {PM_cen:.3e} W/kg (90%: {PM_90:.3e}, 95%: {PM_95:.3e})")
    print(f"    -> R0 > {R0_moon_90:.4e} m (90% CL), {R0_moon_95:.4e} m (95% CL), {R0_moon_3s:.4e} m (3sigma)")
    print(f"    -> Improvement over Vinante & Ulbricht (4.6e-12 m): {R0_moon_90/4.6e-12:.2f}x in R0 ({(R0_moon_90/4.6e-12)**3:.2f}x in heating rate)")
    print(f"  Apollo 15/17 conservative upper value (18 mW/m^2, P/M={PM_ap:.3e} W/kg): R0 > {R0_apollo:.4e} m")

    # -------------------------------------------------------------------------
    # SECTION 7: Updated Remaining Viable R0 Window Summary
    # -------------------------------------------------------------------------
    print("\n[7] Summary: Remaining Viable R0 Window (Unified Diósi Convention)")
    old_dec = math.log10(5.0e-4 / 4.9e-10)
    bx_dec_exact = math.log10(R0_fig_cube_diosi / R0_bx_zb90)
    bx_dec_5e4 = math.log10(R0_fig_5e4_rescaled / R0_bx_zb90)
    sk1_dec_exact = math.log10(R0_fig_cube_diosi / R0_sk1_pc1_90)
    sk123_dec_exact = math.log10(R0_fig_cube_diosi / res_sk_pair_nom["R90_bay"])
    assert abs(old_dec - 6.01) < 0.01
    assert abs(bx_dec_exact - 4.46) < 0.01
    assert abs(sk1_dec_exact - 4.21) < 0.01
    assert abs(sk123_dec_exact - 3.97) < 0.01
    print(f"  Prior nominal window (XENONnT 90% to Figurato 5e-4 m):             {old_dec:.2f} decades in R0 ({3*old_dec:.2f} in rate)")
    print(f"  New window (Borexino zero-bkg 90% to Diósi graphite 1.35e-4 m):    {bx_dec_exact:.2f} decades in R0 ({3*bx_dec_exact:.2f} in rate) [to 1.71e-4 m: {bx_dec_5e4:.2f} dec]")
    print(f"  New window (SK-I all-thetaC P+C1 90% to Diósi graphite 1.35e-4 m): {sk1_dec_exact:.2f} decades in R0 ({3*sk1_dec_exact:.2f} in rate)")
    print(f"  New window (SK-I-III pair-only 90% to Diósi graphite 1.35e-4 m):   {sk123_dec_exact:.2f} decades in R0 ({3*sk123_dec_exact:.2f} in rate)")

    elapsed = time.time() - t0
    print(f"\nALL ASSERTIONS PASSED in {elapsed:.2f} s.")

if __name__ == "__main__":
    main()
