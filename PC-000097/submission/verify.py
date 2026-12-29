#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-97 (PC-000097, revision of issue #11488):
Kinematically coherent satellite planes around the Milky Way and Andromeda.

Self-contained Python 3 script using ONLY stdlib, numpy, and scipy (no network).
Independently derives, validates, and reproduces every analytical theorem and
numerical value reported in SOLUTION.md on verbatim primary observational catalogs:
  - MW 11 classical satellites: Sawala et al. (2023, arXiv:2205.02860, Tables A1-A2)
  - MW 73 dwarf galaxies: Martínez-García (2026, arXiv:2609.02245, Table A.1)
  - MW 150 globular clusters: Riley & Strigari (2020, arXiv:2001.11564, Tables B1-B3)
  - M31 37 satellite systems: Savino et al. (2022, arXiv:2206.02801, Table 2),
    Conn et al. (2012, arXiv:1209.4952, Table 2), Collins et al. (2013, arXiv:1302.6590),
    McConnachie (2012, arXiv:1204.1562), Martin et al. (2014, arXiv:1408.5130),
    Sohn et al. (2020, arXiv:2008.06055) / Pawlowski & Sohn (2021, arXiv:2109.13253),
    Casetti-Dinescu et al. (2024, arXiv:2409.08252),
    Wu, Huang & Zhang (2026, arXiv:2612.10982), Sawala et al. (2026, arXiv:2612.07969).
"""
import math
import time
import numpy as np
from scipy.optimize import brentq
from scipy.special import logsumexp
from scipy.stats import binom

T_START = time.time()
DEG2RAD = np.pi / 180.0
RAD2DEG = 180.0 / np.pi
K_PM = 4.740470463533349  # km/s per (kpc * mas/yr)
G_KPC = 4.30091e-6        # kpc (km/s)^2 / Msun

# Exact Hipparcos / Gaia ICRS -> Galactic rotation matrix
R_EQ2GAL = np.array([
    [-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
    [+0.4941094278755837, -0.4448296299600112, +0.7469822444972189],
    [-0.8676661490190047, -0.1980763734312015, +0.4559837761750669],
])

def hms_to_deg(h, m, s): return 15.0 * (h + m / 60.0 + s / 3600.0)
def dms_to_deg(sign, d, m, s): return sign * (d + m / 60.0 + s / 3600.0)

def radec_to_gal_basis(ra_deg, dec_deg):
    a, d = ra_deg * DEG2RAD, dec_deg * DEG2RAD
    u  = R_EQ2GAL @ np.array([np.cos(d)*np.cos(a), np.cos(d)*np.sin(a), np.sin(d)])
    eE = R_EQ2GAL @ np.array([-np.sin(a), np.cos(a), 0.0])
    eN = R_EQ2GAL @ np.array([-np.sin(d)*np.cos(a), -np.sin(d)*np.sin(a), np.cos(d)])
    return u, eE, eN

def lb_to_vec(l_deg, b_deg):
    l, b = l_deg * DEG2RAD, b_deg * DEG2RAD
    return np.array([np.cos(b)*np.cos(l), np.cos(b)*np.sin(l), np.sin(b)])

def vec_to_lb(v):
    vn = v / np.linalg.norm(v)
    return float((np.arctan2(vn[1], vn[0]) * RAD2DEG) % 360.0), float(np.arcsin(np.clip(vn[2], -1.0, 1.0)) * RAD2DEG)

def fib_sphere(M):
    i = np.arange(M) + 0.5
    phi = np.arccos(1.0 - 2.0 * i / M)
    th = np.pi * (1.0 + 5.0**0.5) * i
    return np.column_stack([np.sin(phi)*np.cos(th), np.sin(phi)*np.sin(th), np.cos(phi)])

def gini_inertia(r):
    """Exact Gini coefficient of inertia, Eq. (3) of Sawala et al. (2023, arXiv:2205.02860)."""
    r2s = np.sort(np.asarray(r, dtype=np.float64)**2)
    n = len(r2s)
    idx = np.arange(1, n + 1, dtype=np.float64)
    return float(np.sum((2.0 * idx - n - 1.0) * r2s) / ((n - 1.0) * np.sum(r2s)))

def gini_linear(r):
    """Linear-radius Gini coefficient (retained only for provenance comparison)."""
    rs = np.sort(np.asarray(r, dtype=np.float64))
    n = len(rs)
    idx = np.arange(1, n + 1, dtype=np.float64)
    return float(np.sum((2.0 * idx - n - 1.0) * rs) / (n * np.sum(rs)))

def eigvals_sym3x3_fast(m00, m11, m22, m01, m02, m12):
    """
    Exact closed-form (Smith 1961 / Kopp 2008) minimum and maximum eigenvalues
    of vectorized 3x3 real symmetric positive-semidefinite matrices.
    """
    q = (m00 + m11 + m22) / 3.0
    b00 = m00 - q; b11 = m11 - q; b22 = m22 - q
    p2 = (b00*b00 + b11*b11 + b22*b22 + 2.0*(m01*m01 + m02*m02 + m12*m12)) / 6.0
    p = np.sqrt(np.maximum(p2, 1e-300))
    invp = 1.0 / p
    c00 = b00 * invp; c11 = b11 * invp; c22 = b22 * invp
    c01 = m01 * invp; c02 = m02 * invp; c12 = m12 * invp
    detB = (c00*(c11*c22 - c12*c12)
            - c01*(c01*c22 - c12*c02)
            + c02*(c01*c12 - c11*c02))
    r = np.clip(0.5 * detB, -1.0, 1.0)
    phi = np.arccos(r) / 3.0
    eig_max = q + 2.0 * p * np.cos(phi)
    eig_min = q + 2.0 * p * np.cos(phi + 2.0 * np.pi / 3.0)
    return np.maximum(eig_min, 0.0), np.maximum(eig_max, 1e-300)

def wilson_ci95(k, n):
    """95% Wilson score confidence interval for binomial proportion k/n."""
    z = 1.959963984540054
    p = k / n
    denom = 1.0 + z*z / n
    center = (p + z*z / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + z*z / (4.0 * n)) / n) / denom
    return max(0.0, center - half), min(1.0, center + half)

def p_cond_co(theta_pred_deg, alpha_deg=36.87):
    th = np.asarray(theta_pred_deg, dtype=float) * DEG2RAD
    al = alpha_deg * DEG2RAD
    ratio = np.cos(al) / np.maximum(np.cos(th), 1e-12)
    return np.where(th <= al, np.arccos(np.clip(ratio, -1.0, 1.0)) / np.pi, 0.0)

def poisson_binomial_sf(k_obs, probs):
    pmf = np.array([1.0], dtype=np.float64)
    for p in probs:
        nxt = np.zeros(len(pmf) + 1, dtype=np.float64)
        nxt[:-1] += pmf * (1.0 - p)
        nxt[1:]  += pmf * p
        pmf = nxt
    if k_obs <= 0:
        return 1.0
    if k_obs > len(probs):
        return 0.0
    return float(np.sum(pmf[k_obs:]))

def nfw_vesc(r_kpc, M200=1.5e12, c=10.0, H0=67.4):
    H0_kpc = H0 / 1000.0
    rho_c = 3.0 * H0_kpc**2 / (8.0 * np.pi * G_KPC)
    R200 = (3.0 * M200 / (4.0 * np.pi * 200.0 * rho_c))**(1.0/3.0)
    rs = R200 / c
    gc = np.log(1.0 + c) - c / (1.0 + c)
    x = np.maximum(r_kpc / rs, 1e-6)
    phi = -(G_KPC * M200 / (rs * gc)) * np.log(1.0 + x) / x
    return np.sqrt(-2.0 * phi)

# =====================================================================
# VERBATIM PRIMARY OBSERVATIONAL CATALOGS
# =====================================================================
# 1. Sawala+23 (2205.02860) Tables A1-A2: 11 classical MW satellites
# (name, ra, dec, dist_modulus, pm_ra, pm_dec, r_GC_tabA2)
MW_CL11_S23 = [
    ("LMC",         80.9, -69.8, 18.477,  1.850,  0.234,  49.1),
    ("SMC",         13.2, -72.8, 18.977,  0.797, -1.220,  59.7),
    ("Sagittarius",283.8, -30.5, 17.250, -2.692, -1.359,  20.4),
    ("Fornax",      40.0, -34.4, 20.770,  0.382, -0.359, 144.5),
    ("Leo I",      152.1,  12.3, 22.070, -0.050, -0.110, 262.7),
    ("Sculptor",    15.0, -33.7, 19.620,  0.099, -0.160,  84.1),
    ("Leo II",     168.4,  22.2, 21.680, -0.140, -0.120, 219.1),
    ("Sextans",    153.3,  -1.6, 19.550, -0.410,  0.040,  84.3),
    ("Carina",     100.4, -51.0, 20.120,  0.530,  0.120, 108.0),
    ("Draco",      260.1,  57.9, 19.350,  0.042, -0.190,  70.4),
    ("Ursa Minor", 227.3,  67.2, 19.180, -0.124,  0.078,  74.1),
]

# 2. M31 + 37 M31 satellite systems (27 PAndAS Conn+12 + 10 additional Savino+22)
# Fields: (name, ra, dec, D_C12, D_S22, eD_S22, v_los, ev_los, in_PAndAS27, in_GPoA15, Q_S22)
M31_INFO = {
    "ra": hms_to_deg(0, 42, 44.3), "dec": dms_to_deg(+1, 41, 16, 9),
    "D_C12": 779.0, "eD_C12": 18.5, "D_S22": 776.2, "eD_S22": 21.5,
    "v_los": -300.1, "ev_los": 3.9,
}
M31_PMS = {
    "Wu26_DR4":     (36.57, 2.15, -24.93,  2.29),
    "HST_Sats":     (34.30, 8.40, -20.20,  7.80),
    # Sawala+26 evaluates Gaia Collaboration+26 DR4 fiducial (19^{+2+1}_{-7-2}, -68^{+2+5}_{-17-4});
    # (5.0, 12.0) is a symmetric Gaussian approximation to the asymmetric stat+sys errors.
    "Sawala26_DR4": (19.00, 5.00, -68.00, 12.00),
    "Radial_MW":    (36.38, 0.00, -20.24,  0.00),
}
M31_MEASURED_PMS = {
    "NGC 147": ( 23.2, 14.3, 37.8, 14.6),
    "NGC 185": ( 24.2, 14.1,  5.8, 14.7),
    "And III": (-10.5, 12.5, 47.5, 12.5),
}
M31_SATS = [
    # 15 Ibata+13 GPoA members
    ("And I",     hms_to_deg(0,45,39.8), dms_to_deg(+1,38, 2,28), 727.0, 776.2, 18.0, -376.3, 2.2, True,  True,  0.980),
    ("And III",   hms_to_deg(0,35,33.8), dms_to_deg(+1,36,29,52), 723.0, 721.1, 16.5, -344.3, 1.7, True,  True,  0.188),
    ("And IX",    hms_to_deg(0,52,53.0), dms_to_deg(+1,43,11,45), 600.0, 701.5, 19.5, -209.4, 2.5, True,  True,  0.339),
    ("And XI",    hms_to_deg(0,46,20.0), dms_to_deg(+1,33,48, 5), 763.0, 751.6, 24.5, -427.5, 3.5, True,  True,  0.669),
    ("And XII",   hms_to_deg(0,47,27.0), dms_to_deg(+1,34,22,29), 928.0, 717.8, 25.0, -557.1, 1.7, True,  True,  0.762),
    ("And XIII",  hms_to_deg(0,51,51.0), dms_to_deg(+1,33, 0,16), 760.0, 820.4, 26.5, -185.4, 2.4, True,  True,  0.803),
    ("And XIV",   hms_to_deg(0,51,35.0), dms_to_deg(+1,29,41,49), 793.0, 772.7, 21.5, -480.6, 1.2, True,  True,  0.835),
    ("And XVI",   hms_to_deg(0,59,29.8), dms_to_deg(+1,32,22,36), 476.0, 517.6, 19.0, -367.3, 2.8, True,  True,  0.874),
    ("And XVII",  hms_to_deg(0,37, 7.0), dms_to_deg(+1,44,19,20), 727.0, 758.6, 24.5, -251.6, 2.0, True,  True,  0.798),
    ("And XXV",   hms_to_deg(0,30, 8.9), dms_to_deg(+1,46,51, 7), 736.0, 751.6, 23.0, -107.8, 1.0, True,  True,  0.553),
    ("And XXVI",  hms_to_deg(0,23,45.6), dms_to_deg(+1,47,54,58), 754.0, 787.0, 23.5, -261.6, 3.0, True,  True,  0.312),
    ("And XXVII", hms_to_deg(0,37,27.1), dms_to_deg(+1,45,23,13),1255.0,  None, None, -539.6, 4.7, True,  True,   None),
    ("And XXX",   hms_to_deg(0,36,34.6), dms_to_deg(+1,49,38,49), 681.0, 559.8, 15.5, -139.8, 6.3, True,  True,  0.855),
    ("NGC 147",   hms_to_deg(0,33,12.1), dms_to_deg(+1,48,30,32), 712.0, 734.5, 20.5, -193.1, 0.8, True,  True,  0.856),
    ("NGC 185",   hms_to_deg(0,38,58.0), dms_to_deg(+1,48,20,15), 620.0, 648.6, 18.0, -203.8, 1.1, True,  True,  0.931),
    # 12 non-GPoA Ibata+13 PAndAS27 members
    ("And II",    hms_to_deg(1,16,29.8), dms_to_deg(+1,33,25, 9), 630.0, 666.8, 15.5, -193.6, 1.0, True,  False, 0.017),
    ("And V",     hms_to_deg(1,10,17.1), dms_to_deg(+1,47,37,41), 742.0, 758.6, 21.0, -397.3, 1.5, True,  False, 0.002),
    ("And X",     hms_to_deg(1, 6,33.7), dms_to_deg(+1,44,48,16), 670.0, 631.0, 17.5, -164.1, 1.7, True,  False, 0.057),
    ("And XV",    hms_to_deg(1,14,18.7), dms_to_deg(+1,38, 7, 3), 626.0, 748.2, 17.0, -323.0, 1.4, True,  False, 0.004),
    ("And XVIII", hms_to_deg(0, 2,14.5), dms_to_deg(+1,45, 5,20),1214.0,  None, None, -332.1, 2.7, True,  False,  None),
    ("And XIX",   hms_to_deg(0,19,32.1), dms_to_deg(+1,35, 2,37), 821.0, 812.8, 31.5, -111.6, 1.6, True,  False, 0.001),
    ("And XX",    hms_to_deg(0, 7,30.7), dms_to_deg(+1,35, 7,56), 741.0, 741.3, 27.5, -456.2, 3.4, True,  False, 0.000),
    ("And XXI",   hms_to_deg(23,54,47.7),dms_to_deg(+1,42,28,15), 827.0, 772.7, 23.5, -362.5, 0.9, True,  False, 0.000),
    ("And XXII",  hms_to_deg(1,27,40.0), dms_to_deg(+1,28, 5,25), 920.0, 755.1, 24.5, -129.8, 2.0, True,  False, 0.000),
    ("And XXIII", hms_to_deg(1,29,21.8), dms_to_deg(+1,38,43, 8), 748.0, 744.7, 24.0, -237.7, 1.2, True,  False, 0.000),
    ("And XXIV",  hms_to_deg(1,18,30.0), dms_to_deg(+1,46,21,58), 898.0, 608.1, 19.5, -128.2, 5.2, True,  False, 0.006),
    ("M33",       hms_to_deg(1,33,50.9), dms_to_deg(+1,30,39,37), 820.0, 859.0, 23.5, -179.2, 1.7, True,  False, 0.000),
    # 10 additional M31 satellites in Savino+22 (all 35 in Savino+22 GMM)
    ("M32",       hms_to_deg(0,42,41.8), dms_to_deg(+1,40,51,55),  None, 772.7, 21.5, -199.0, 6.0, False, False, 0.953),
    ("NGC 205",   hms_to_deg(0,40,22.1), dms_to_deg(+1,41,41, 7),  None, 835.6, 23.0, -246.0, 1.0, False, False, 0.919),
    ("And VI",    hms_to_deg(23,51,46.3),dms_to_deg(+1,24,34,57),  None, 831.8, 23.0, -339.8, 1.9, False, False, 0.000),
    ("And VII",   hms_to_deg(23,26,31.7),dms_to_deg(+1,50,40,33),  None, 824.1, 23.0, -307.2, 1.3, False, False, 0.000),
    ("And XXVIII",hms_to_deg(22,32,41.2),dms_to_deg(+1,31,12,58),  None, 744.7, 17.0, -326.2, 2.7, False, False, 0.000),
    ("And XXIX",  hms_to_deg(23,58,55.6),dms_to_deg(+1,30,45,20),  None, 711.2, 19.5, -194.4, 1.5, False, False, 0.000),
    ("And XXXI",  hms_to_deg(22,58,16.3),dms_to_deg(+1,41,17,28),  None, 744.7, 17.0, -198.4, 1.1, False, False, 0.000),
    ("And XXXII", hms_to_deg(0,35,59.4), dms_to_deg(+1,51,33,35),  None, 801.7, 22.5, -371.6, 0.7, False, False, 0.582),
    ("And XXXIII",hms_to_deg(3, 1,23.6), dms_to_deg(+1,40,59,18),  None, 704.7, 19.5, -326.0, 3.0, False, False, 0.000),
    ("Pisces",    hms_to_deg(1, 3,55.0), dms_to_deg(+1,21,53, 6),  None, 605.3, 14.0, -286.5, 0.3, False, False, 0.900),
]

MW_DWARFS_73 = [
    ('Antlia II', 143.8867, -36.7673, 132.0, 7.0, -0.1, 0.007, 0.087, 0.0075, 290.7, 0.5),
    ('Aquarius II', 338.4813, -9.3274, 108.0, 3.5, -0.0, 0.2, -0.5, 0.2, -71.0, 3.0),
    ('Aquarius III', 357.218, -3.489, 86.0, 4.0, 1.0, 0.3, -0.1, 0.2, -13.1, 0.95),
    ('Balbinot 1', 332.68, 14.94, 32.0, 1.5, 1.5, 0.1, -1.3, 0.1, -176.0, 1.5),
    ('Bootes I', 210.0225, 14.5006, 66.0, 2.0, -0.39, 0.02, -1.06, 0.01, 101.8, 0.7),
    ('Bootes II', 209.5179, 12.8525, 42.0, 1.0, -2.46, 0.07, -0.45, 0.055, -117.0, 5.0),
    ('Bootes III', 209.3, 26.8, 47.0, 2.0, -1.16, 0.02, -0.88, 0.01, 198.0, 4.0),
    ('Bootes V', 213.909, 32.914, 102.0, 7.0, -0.22, 0.05, -0.28, 0.07, 5.0, 13.0),
    ('Canes Venatici I', 202.0091, 33.5521, 211.0, 5.0, -0.1, 0.03, -0.12, 0.02, 30.9, 0.6),
    ('Canes Venatici II', 194.2927, 34.3226, 160.0, 4.0, -0.1, 0.1, -0.29, 0.08, -129.0, 1.0),
    ('Carina', 100.4065, -50.9593, 106.0, 6.0, 0.53, 0.006, 0.127, 0.006, 222.9, 0.1),
    ('Carina II', 114.1067, -57.9991, 36.1, 0.8, 1.88, 0.015, 0.13, 0.015, 477.0, 1.0),
    ('Carina III', 114.6298, -57.8997, 28.0, 1.0, 3.1, 0.035, 1.39, 0.04, 285.0, 3.0),
    ('Centaurus I', 189.5908, -40.9043, 118.0, 4.0, -0.14, 0.05, -0.19, 0.04, 44.8, 0.8),
    ('Columba I', 82.857, -28.0425, 183.0, 9.0, 0.17, 0.07, -0.41, 0.08, 154.0, 5.0),
    ('Coma Berenices', 186.7458, 23.9069, 42.0, 2.0, 0.43, 0.02, -1.72, 0.02, 98.1, 0.9),
    ('Crater I', 174.066, -10.8778, 145.0, 3.0, -0.0, 0.1, -0.12, 0.1, 149.0, 1.0),
    ('Crater II', 177.328, -18.418, 117.0, 4.0, -0.07, 0.02, -0.11, 0.01, 87.5, 0.4),
    ('DELVE 1', 247.725, -0.972, 22.0, 2.0, 0.02, 0.07, -1.54, 0.05, -403.0, 1.0),
    ('DELVE 3', 290.396, -60.784, 56.0, 4.0, -0.3, 0.3, -0.8, 0.3, -85.0, 3.0),
    ('DELVE 4', 230.775, 27.395, 45.0, 4.0, 0.42, 0.08, -0.8, 0.1, -168.0, 1.0),
    ('DELVE 6', 33.07, -66.056, 80.0, 5.0, 0.9, 0.4, -1.3, 0.4, 171.0, 6.5),
    ('Draco', 260.0684, 57.9185, 81.0, 3.0, 0.044, 0.005, -0.187, 0.006, -292.3, 0.4),
    ('Draco II', 238.174, 64.579, 21.6, 0.5, 1.12, 0.09, 0.91, 0.1, -343.0, 1.0),
    ('Eridanus II', 56.0838, -43.5338, 363.0, 16.5, 0.2, 0.1, 0.0, 0.1, 76.0, 3.0),
    ('Eridanus III', 35.695, -52.284, 91.0, 4.0, 1.36, 0.075, -0.64, 0.08, 54.0, 2.5),
    ('Eridanus IV', 76.4246, -9.5189, 70.0, 3.5, 0.25, 0.06, -0.1, 0.05, -32.0, 1.0),
    ('Fornax', 39.9667, -34.5136, 139.0, 3.0, 0.381, 0.001, -0.358, 0.002, 54.1, 0.5),
    ('Grus I', 344.166, -50.168, 126.0, 6.0, 0.07, 0.05, -0.27, 0.075, -141.0, 2.0),
    ('Grus II', 331.025, -46.442, 55.0, 2.0, 0.39, 0.035, -1.51, 0.04, -110.0, 0.5),
    ('Hercules', 247.7722, 12.7852, 137.0, 10.5, -0.04, 0.05, -0.34, 0.04, 45.0, 1.0),
    ('Horologium I', 43.8813, -54.116, 79.0, 7.5, 0.85, 0.035, -0.61, 0.04, 113.0, 3.0),
    ('Horologium II', 49.1077, -50.0486, 78.0, 7.5, 1.0, 0.2, -0.8, 0.2, 169.0, 13.0),
    ('Hydra II', 185.4251, -31.986, 151.0, 8.5, -0.4, 0.1, -0.0, 0.1, 303.0, 1.0),
    ('Hydrus I', 37.3892, -79.3089, 27.5, 0.5, 3.79, 0.01, -1.5, 0.01, 80.4, 0.6),
    ('Kim 1', 332.921, 7.027, 20.0, 1.0, -1.1, 0.1, -0.09, 0.09, -261.0, 1.0),
    ('Kim 3', 200.688, -30.6, 15.1, 0.65, -0.9, 0.2, 3.3, 0.1, 163.2, 0.75),
    ('Koposov 2', 119.572, 26.257, 24.0, 2.0, -0.6, 0.2, 0.1, 0.1, 110.0, 1.5),
    ('Leo I', 152.1146, 12.3059, 269.0, 12.5, -0.06, 0.01, -0.117, 0.0095, 282.9, 0.5),
    ('Leo II', 168.3627, 22.1529, 217.0, 11.0, -0.11, 0.03, -0.14, 0.03, 78.3, 0.6),
    ('Leo IV', 173.2405, -0.5453, 154.0, 5.0, -0.0, 0.1, -0.3, 0.1, 131.0, 1.0),
    ('Leo T', 143.7292, 17.0482, 409.0, 28.0, 0.2, 0.4, -0.1, 0.2, 38.0, 2.0),
    ('Leo V', 172.7857, 2.2194, 178.0, 6.5, 0.1, 0.2, -0.4, 0.2, 173.0, 0.9),
    ('Leo VI', 171.077, 24.874, 111.0, 5.0, -0.1, 0.2, -0.2, 0.2, 170.0, 1.5),
    ('LMC', 81.28, -69.78, 49.6, 0.6, 1.86, 0.02, 0.39, 0.02, 262.0, 3.0),
    ('Muñoz 1', 225.45, 66.969, 45.0, 5.0, -0.0, 0.6, 0.8, 0.6, -139.0, 4.5),
    ('NGC 6822', 296.2358, -14.7892, 470.0, 36.5, -0.058, 0.009, -0.069, 0.0075, -55.0, 2.0),
    ('Pegasus III', 336.1074, 5.415, 215.0, 12.0, -0.0, 0.2, -0.6, 0.2, -260.0, 1.0),
    ('Pegasus IV', 328.539, 26.62, 90.0, 1.0, 0.33, 0.07, -0.21, 0.08, -271.0, 1.0),
    ('Phoenix', 27.7763, -44.4447, 409.0, 22.5, 0.08, 0.03, -0.06, 0.04, -21.0, 1.0),
    ('Phoenix II', 354.9928, -54.405, 83.0, 7.5, 0.5, 0.05, -1.2, 0.06, 32.0, 4.0),
    ('Pictor II', 101.175, -59.901, 45.0, 2.0, 1.16, 0.05, 1.18, 0.05, 327.0, 1.0),
    ('Pisces II', 344.6345, 5.9526, 183.0, 14.5, 0.7, 0.4, -0.6, 0.25, -227.0, 3.0),
    ('Reticulum II', 53.9493, -54.0466, 32.0, 1.0, 2.37, 0.02, -1.35, 0.02, 64.7, 1.05),
    ('Reticulum III', 56.36, -60.45, 92.0, 13.0, 0.3, 0.1, -0.6, 0.25, 274.0, 7.5),
    ('Sagittarius', 284.0951, -30.5499, 26.0, 2.0, -2.679, 0.001, -1.394, 0.001, 140.0, 2.0),
    ('Sagittarius II', 298.1647, -22.0651, 69.0, 6.5, -0.77, 0.04, -0.91, 0.02, -177.2, 0.55),
    ('Sculptor', 15.0183, -33.7186, 84.0, 2.0, 0.099, 0.002, -0.159, 0.002, 110.6, 0.5),
    ('Segue 1', 151.7504, 16.0756, 23.0, 2.0, -2.06, 0.05, -3.42, 0.045, 208.5, 0.9),
    ('Segue 2', 34.8226, 20.1624, 34.0, 3.0, 1.43, 0.055, -0.31, 0.045, -40.2, 0.9),
    ('Sextans', 153.268, -1.618, 84.7, 0.4, -0.401, 0.008, 0.022, 0.009, 226.0, 0.6),
    ('SMC', 16.25, -72.42, 63.0, 3.0, 0.8, 0.1, -1.21, 0.03, 145.6, 0.6),
    ('Triangulum II', 33.3252, 36.1702, 28.0, 1.0, 0.58, 0.05, 0.08, 0.06, -382.0, 1.0),
    ('Tucana II', 342.9796, -58.5689, 58.0, 5.5, 0.91, 0.02, -1.27, 0.03, -129.0, 4.0),
    ('Tucana III', 359.1075, -59.5833, 23.0, 1.0, -0.08, 0.02, -1.63, 0.02, -101.2, 0.5),
    ('Tucana IV', 0.717, -60.83, 47.0, 4.0, 0.56, 0.05, -1.69, 0.05, 16.0, 2.0),
    ('Tucana V', 354.347, -63.266, 55.0, 5.5, -0.14, 0.045, -1.18, 0.055, -36.0, 2.5),
    ('Ursa Major I', 158.7706, 51.9479, 97.0, 6.0, -0.4, 0.03, -0.63, 0.04, -55.0, 1.0),
    ('Ursa Major II', 132.8726, 63.1335, 35.0, 2.5, 1.73, 0.02, -1.9, 0.02, -117.0, 2.0),
    ('Ursa Major III', 174.708, 31.078, 10.0, 1.0, -0.76, 0.085, 1.2, 0.1, 89.0, 0.6),
    ('Ursa Minor', 227.242, 67.2221, 76.0, 4.0, -0.124, 0.004, 0.071, 0.005, -246.9, 0.4),
    ('Willman 1', 162.3436, 51.0501, 38.0, 7.0, 0.28, 0.065, -1.11, 0.08, -14.0, 1.0),
    ('YMCA-1', 110.838, -64.832, 55.0, 4.0, 0.9, 0.2, 1.2, 0.2, 362.0, 2.0),
]

MW_GCS_150 = [
    ('NGC 104', 'BD', 51.1, -80.2, 0.0),
    ('NGC 288', 'OH', 44.7, 49.2, 0.0),
    ('NGC 362', 'YH', 27.0, 29.1, 0.946),
    ('Whiting 1', 'UN', 43.7, -67.9, 0.0),
    ('NGC 1261', 'YH', 21.6, -79.4, 0.004),
    ('Pal 1', 'BD', 66.9, 73.4, 0.0),
    ('E 1', 'YH', 6.5, 56.9, 0.223),
    ('Eridanus', 'YH', 35.7, 41.5, 0.24),
    ('Pal 2', 'YH', 84.7, -86.2, 0.0),
    ('NGC 1851', 'OH', 40.3, -53.0, 0.0),
    ('NGC 1904', 'OH', 49.0, 53.2, 0.0),
    ('NGC 2298', 'OH', 41.7, 49.2, 0.0),
    ('NGC 2419', 'OH', 61.9, 81.3, 0.0),
    ('Pyxis', 'YH', 8.8, 15.9, 1.0),
    ('NGC 2808', 'OH', 23.1, 85.0, 0.0),
    ('E 3', 'UN', 25.4, 71.8, 0.0),
    ('Pal 3', 'YH', 16.6, 26.4, 0.753),
    ('NGC 3201', 'YH', 46.1, 77.7, 0.0),
    ('Pal 4', 'YH', 16.2, -58.4, 0.225),
    ('Crater', 'UN', 9.4, 49.7, 0.347),
    ('NGC 4147', 'SG', 20.4, 68.9, 0.028),
    ('NGC 4372', 'OH', 35.9, 68.2, 0.0),
    ('Rup 106', 'YH', 19.0, 50.2, 0.0),
    ('NGC 4590', 'YH', 12.8, 56.2, 0.0),
    ('NGC 4833', 'OH', 29.0, -56.7, 0.0),
    ('NGC 5024', 'OH', 12.6, 12.9, 1.0),
    ('NGC 5053', 'YH', 12.5, 17.1, 1.0),
    ('NGC 5139', 'UN', 39.1, -52.4, 0.0),
    ('NGC 5272', 'YH', 31.2, 34.7, 0.827),
    ('NGC 5286', 'OH', 8.0, 41.2, 0.227),
    ('NGC 5466', 'YH', 15.8, -50.6, 0.0),
    ('NGC 5634', 'OH', 26.1, -57.1, 0.006),
    ('NGC 5694', 'OH', 47.3, 79.4, 0.0),
    ('IC 4499', 'YH', 17.7, -23.0, 1.0),
    ('NGC 5824', 'OH', 54.7, -54.9, 0.0),
    ('Pal 5', 'YH', 28.1, -28.1, 1.0),
    ('NGC 5897', 'OH', 24.5, -40.1, 0.101),
    ('NGC 5904', 'OH', 25.9, 55.1, 0.0),
    ('NGC 5927', 'BD', 10.9, 82.8, 0.0),
    ('NGC 5946', 'OH', 19.0, 23.2, 0.993),
    ('BH 176', 'BD', 49.5, -88.7, 0.0),
    ('NGC 5986', 'OH', 25.2, -31.1, 0.822),
    ('FSR 1716', 'UN', 11.5, -64.2, 0.0),
    ('Pal 14', 'YH', 32.5, -48.4, 0.252),
    ('BH 184', 'BD', 6.8, -57.1, 0.0),
    ('NGC 6093', 'OH', 25.3, -39.4, 0.104),
    ('NGC 6121', 'OH', 73.7, -77.6, 0.0),
    ('NGC 6101', 'OH', 23.3, -50.9, 0.0),
    ('NGC 6144', 'OH', 15.0, 54.9, 0.0),
    ('NGC 6139', 'OH', 34.7, 52.5, 0.016),
    ('Terzan 3', 'BD', 3.7, 57.6, 0.0),
    ('NGC 6171', 'OH', 39.2, 48.9, 0.005),
    ('ESO 452-11', 'YH', 5.9, -27.2, 0.791),
    ('NGC 6205', 'OH', 44.0, 76.1, 0.0),
    ('NGC 6229', 'YH', 9.0, -29.6, 0.652),
    ('NGC 6218', 'OH', 59.4, 60.8, 0.0),
    ('FSR 1735', 'UN', 37.4, 38.4, 0.369),
    ('NGC 6235', 'OH', 51.2, -63.2, 0.0),
    ('NGC 6254', 'OH', 65.2, 71.3, 0.0),
    ('NGC 6256', 'BD', 51.6, 54.6, 0.0),
    ('Pal 15', 'OH', 48.5, 60.0, 0.0),
    ('NGC 6266', 'OH', 41.4, 52.9, 0.0),
    ('NGC 6273', 'OH', 25.8, 26.7, 0.861),
    ('NGC 6284', 'OH', 70.9, -81.6, 0.0),
    ('NGC 6287', 'OH', 33.8, -86.4, 0.0),
    ('NGC 6293', 'OH', 48.5, 51.7, 0.0),
    ('NGC 6304', 'BD', 63.1, 69.1, 0.0),
    ('NGC 6316', 'BD', 68.1, -72.4, 0.0),
    ('NGC 6341', 'OH', 41.6, -55.4, 0.0),
    ('NGC 6325', 'OH', 18.0, -31.8, 0.653),
    ('NGC 6333', 'OH', 15.5, 66.2, 0.0),
    ('NGC 6342', 'BD', 5.7, 87.8, 0.0),
    ('NGC 6356', 'BD', 59.2, -61.2, 0.0),
    ('NGC 6355', 'OH', 52.4, 83.1, 0.0),
    ('NGC 6352', 'BD', 47.0, -87.1, 0.0),
    ('IC 1257', 'OH', 51.0, 75.0, 0.0),
    ('Terzan 2', 'BD', 37.9, -71.8, 0.0),
    ('NGC 6366', 'OH', 76.1, 77.6, 0.0),
    ('Terzan 4', 'OH', 49.7, 52.5, 0.106),
    ('BH 229', 'OH', 17.8, -36.8, 0.502),
    ('NGC 6362', 'OH', 16.5, 56.5, 0.0),
    ('NGC 6380', 'BD', 61.4, -79.5, 0.0),
    ('Terzan 1', 'YH', 66.8, 78.3, 0.0),
    ('Ton 2', 'BD', 7.2, 46.7, 0.0),
    ('NGC 6388', 'BD', 35.4, -57.9, 0.0),
    ('NGC 6402', 'OH', 3.3, -62.1, 0.0),
    ('NGC 6401', 'OH', 61.7, -86.0, 0.0),
    ('NGC 6397', 'OH', 71.4, -76.0, 0.0),
    ('Pal 6', 'YH', 80.8, 83.9, 0.0),
    ('NGC 6426', 'YH', 32.5, -68.7, 0.0),
    ('Djorg 1', 'UN', 65.1, 72.9, 0.0),
    ('Terzan 5', 'BD', 74.8, 75.1, 0.0),
    ('NGC 6440', 'BD', 4.2, 39.5, 0.377),
    ('NGC 6441', 'BD', 68.7, 74.1, 0.0),
    ('Terzan 6', 'BD', 70.5, 78.1, 0.0),
    ('NGC 6453', 'OH', 74.2, 88.6, 0.0),
    ('NGC 6496', 'BD', 47.8, 69.6, 0.0),
    ('Terzan 9', 'YH', 74.5, 79.8, 0.0),
    ('Djorg 2', 'BD', 84.4, -84.4, 0.0),
    ('NGC 6517', 'OH', 17.1, 44.0, 0.102),
    ('Terzan 10', 'BD', 57.8, -65.0, 0.0),
    ('NGC 6522', 'OH', 43.8, -70.1, 0.061),
    ('NGC 6535', 'OH', 41.9, -66.1, 0.0),
    ('NGC 6528', 'BD', 27.6, -76.6, 0.0),
    ('NGC 6539', 'BD', 26.0, -52.5, 0.0),
    ('NGC 6540', 'OH', 84.4, -88.9, 0.0),
    ('NGC 6544', 'OH', 82.5, -82.7, 0.0),
    ('NGC 6541', 'OH', 18.6, -75.7, 0.0),
    ('ESO 280-06', 'UN', 65.3, -86.7, 0.0),
    ('NGC 6553', 'BD', 83.7, -84.8, 0.0),
    ('NGC 6558', 'OH', 46.8, -78.9, 0.0),
    ('Pal 7', 'BD', 65.6, 82.7, 0.0),
    ('Terzan 12', 'BD', 89.0, -89.3, 0.0),
    ('NGC 6569', 'OH', 59.4, 63.1, 0.0),
    ('BH 261', 'UN', 73.5, -77.0, 0.0),
    ('NGC 6584', 'YH', 42.3, 85.6, 0.0),
    ('NGC 6624', 'BD', 21.0, 82.9, 0.021),
    ('NGC 6626', 'OH', 80.9, 88.6, 0.0),
    ('NGC 6638', 'OH', 22.7, -42.7, 0.169),
    ('NGC 6637', 'BD', 13.6, 76.8, 0.0),
    ('NGC 6642', 'YH', 17.1, -49.3, 0.313),
    ('NGC 6652', 'OH', 35.1, 86.6, 0.005),
    ('NGC 6656', 'OH', 85.2, -86.0, 0.0),
    ('Pal 8', 'BD', 39.7, 65.0, 0.0),
    ('NGC 6681', 'OH', 12.6, -57.4, 0.001),
    ('NGC 6712', 'OH', 43.5, 44.4, 0.104),
    ('NGC 6715', 'SG', 60.4, -76.2, 0.0),
    ('NGC 6717', 'OH', 42.7, -62.4, 0.0),
    ('NGC 6723', 'OH', 1.0, -42.1, 0.0),
    ('NGC 6749', 'OH', 31.4, 89.1, 0.0),
    ('NGC 6752', 'OH', 58.8, -84.1, 0.0),
    ('NGC 6760', 'BD', 37.2, 89.0, 0.0),
    ('NGC 6779', 'OH', 34.7, -35.1, 0.845),
    ('Terzan 7', 'SG', 53.2, -77.7, 0.0),
    ('Pal 10', 'BD', 54.4, 89.4, 0.0),
    ('Arp 2', 'SG', 51.7, -75.9, 0.0),
    ('NGC 6809', 'OH', 60.0, -80.8, 0.0),
    ('Terzan 8', 'SG', 48.3, -76.5, 0.0),
    ('Pal 11', 'BD', 9.5, 76.1, 0.0),
    ('NGC 6838', 'BD', 71.4, -86.6, 0.0),
    ('NGC 6864', 'OH', 31.5, 35.4, 0.593),
    ('NGC 6934', 'YH', 6.7, 86.7, 0.0),
    ('NGC 6981', 'YH', 6.7, -63.2, 0.187),
    ('NGC 7006', 'YH', 2.6, -41.5, 0.405),
    ('NGC 7078', 'YH', 34.4, -86.1, 0.0),
    ('NGC 7089', 'OH', 24.1, 32.9, 0.841),
    ('NGC 7099', 'OH', 33.0, 63.6, 0.005),
    ('Pal 12', 'SG', 3.3, -72.8, 0.0),
    ('Pal 13', 'YH', 25.2, -59.8, 0.0),
    ('NGC 7492', 'OH', 9.2, 11.8, 1.0),
]

# =====================================================================
# SECTION 1: EXACT STATISTICAL-GEOMETRIC MOMENT THEOREMS (THEOREMS 1A-1D & 2B)
# =====================================================================
def run_section_1():
    print("=" * 78)
    print("SECTION 1: EXACT WEIGHTED-INERTIA-TENSOR, ZoA, & NON-SUFFICIENCY THEOREMS")
    print("=" * 78)
    rng = np.random.default_rng(202601)

    # Validate fast closed-form 3x3 eigensolver against np.linalg.eigvalsh
    A_val = rng.normal(size=(10000, 11, 3))
    M_val = np.einsum("mni,mnj->mij", A_val, A_val)
    ev_np = np.linalg.eigvalsh(M_val)
    emin_f, emax_f = eigvals_sym3x3_fast(
        M_val[:,0,0], M_val[:,1,1], M_val[:,2,2],
        M_val[:,0,1], M_val[:,0,2], M_val[:,1,2]
    )
    ca_err = float(np.max(np.abs(np.sqrt(np.maximum(ev_np[:,0], 0.0)/ev_np[:,2]) - np.sqrt(emin_f/emax_f))))
    assert ca_err < 1e-13, f"Fast 3x3 eigensolver mismatch: {ca_err}"
    print(f"  Fast 3x3 eigensolver validated vs eigvalsh (10,000 matrices): max |diff c/a| = {ca_err:.2e}")

    # Observed MW 11 classical axis ratios from Sawala+23 Table A1
    R_SUN_S23, Z_SUN_S23 = 8.178, 0.0208
    pos_s23 = []
    for x in MW_CL11_S23:
        d_kpc = 10.0**((x[3] - 10.0) / 5.0)
        u_s, _, _ = radec_to_gal_basis(x[1], x[2])
        pos_s23.append(d_kpc * u_s + np.array([-R_SUN_S23, 0.0, Z_SUN_S23]))
    pos_s23 = np.array(pos_s23)
    ev_obs_h = np.linalg.eigvalsh(pos_s23.T @ pos_s23 / len(pos_s23))
    pos_s23_c = pos_s23 - pos_s23.mean(axis=0)
    ev_obs_c = np.linalg.eigvalsh(pos_s23_c.T @ pos_s23_c / len(pos_s23))
    ca_obs_h = math.sqrt(ev_obs_h[0] / ev_obs_h[2])
    ca_obs_c = math.sqrt(ev_obs_c[0] / ev_obs_c[2])
    assert abs(ca_obs_c - 0.1830) < 0.001, f"Observed MW c/a_cen mismatch: {ca_obs_c}"
    print(f"  MW 11 classical observed (Sawala+23 Table A1): c/a_host={ca_obs_h:.4f}, c/a_cen={ca_obs_c:.4f} (published 0.183+/-0.004)")

    r_cl = np.array([x[6] for x in MW_CL11_S23], dtype=np.float64)
    N = len(r_cl)
    w = r_cl**2 / np.sum(r_cl**2)
    S2 = float(np.sum(w**2))
    S3 = float(np.sum(w**3))
    Neff = 1.0 / S2
    G_in_mw = gini_inertia(r_cl)
    G_lin_mw = gini_linear(r_cl)
    w_sorted_desc = np.sort(w)[::-1]
    W_gt3 = float(np.sum(w_sorted_desc[3:]))
    assert abs(Neff - 4.1736) < 0.001 and abs(G_in_mw - 0.6560) < 0.0005
    print(f"  MW 11 classical (Sawala+23 Table A2 r_GC): N={N}, S2={S2:.5f}, N_eff={Neff:.3f}, S3={S3:.5f}, "
          f"G_inertia(Eq.3)={G_in_mw:.4f} [G_r={G_lin_mw:.4f}], W_>3={W_gt3:.4f}")

    # Monte Carlo verification of Theorems 1A & 1B (200,000 draws)
    N_MC = 200000
    U = rng.normal(size=(N_MC, N, 3))
    U /= np.linalg.norm(U, axis=2, keepdims=True)
    M_h = np.einsum("n,mni,mnj->mij", w, U, U)
    Q_h = M_h - (1.0/3.0)*np.eye(3)[None]
    trQ2_th, trQ3_th = 2.0*S2/3.0, 2.0*S3/9.0
    trQ2_mc = float(np.mean(np.einsum("mij,mji->m", Q_h, Q_h)))
    trQ3_mc = float(np.mean(np.einsum("mij,mjk,mki->m", Q_h, Q_h, Q_h)))
    assert abs(trQ2_mc - trQ2_th) / trQ2_th < 0.01, f"Theorem 1A TrQ2 mismatch: {trQ2_mc} vs {trQ2_th}"
    assert abs(trQ3_mc - trQ3_th) / trQ3_th < 0.02, f"Theorem 1A TrQ3 mismatch: {trQ3_mc} vs {trQ3_th}"
    print(f"  Theorem 1A (host-centered): E[Tr(Q^2)]={trQ2_th:.6f} (MC {trQ2_mc:.6f}), E[Tr(Q^3)]={trQ3_th:.6f} (MC {trQ3_mc:.6f})")

    X = U * r_cl[None, :, None]
    Xc = X - X.mean(axis=1, keepdims=True)
    M_c = np.einsum("mni,mnj->mij", Xc, Xc) / np.sum(r_cl**2)
    trMc = np.einsum("mii->m", M_c)
    Q_c = M_c - (trMc[:, None, None]/3.0)*np.eye(3)[None]
    var_tr_th = (2.0 / (3.0 * N**2)) * (1.0 - S2)
    trQc2_th = (2.0 * (N - 1)**2 / (3.0 * N**2)) * S2 + (10.0 / (9.0 * N**2)) * (1.0 - S2)
    var_tr_mc = float(np.var(trMc))
    trQc2_mc = float(np.mean(np.einsum("mij,mji->m", Q_c, Q_c)))
    assert abs(var_tr_mc - var_tr_th) / var_tr_th < 0.015
    assert abs(trQc2_mc - trQc2_th) / trQc2_th < 0.01
    print(f"  Theorem 1B (centroid): Var(Tr M_c)={var_tr_th:.6f} (MC {var_tr_mc:.6f}), E[Tr(Q_c^2)]={trQc2_th:.6f} (MC {trQc2_mc:.6f})")

    # Limiting case check: N=3 equal radii -> centroid c=0 identically, Tr(Q_c^2) check
    U3 = rng.normal(size=(50000, 3, 3)); U3 /= np.linalg.norm(U3, axis=2, keepdims=True)
    X3c = U3 - U3.mean(axis=1, keepdims=True)
    M3c = np.einsum("mni,mnj->mij", X3c, X3c) / 3.0
    e3 = np.linalg.eigvalsh(M3c)
    assert np.max(np.abs(e3[:, 0])) < 1e-13, "N=3 centroid minor axis must vanish identically"
    trM3 = np.einsum("mii->m", M3c)
    Q3c = M3c - (trM3[:, None, None]/3.0)*np.eye(3)[None]
    trQ3c2_th = (2.0 * 4 / 27.0) * (1.0/3.0) + (10.0 / 81.0) * (2.0/3.0)  # = 44/243
    trQ3c2_mc = float(np.mean(np.einsum("mij,mji->m", Q3c, Q3c)))
    assert abs(trQ3c2_mc - trQ3c2_th) / trQ3c2_th < 0.01
    print(f"  Limiting case N=3 equal radii: max(lambda_min)={np.max(np.abs(e3[:,0])):.1e}, E[Tr(Q_c^2)]={trQ3c2_th:.6f} (MC {trQ3c2_mc:.6f})")

    # High-precision vectorized MC for consistent-centring decomposition + Theorem 1C
    def mc_ca_stats(r_vec, bmask_deg=0.0, n_mc=4_000_000, seed=101, chunk=400_000, compute_bn=True):
        rl = np.random.default_rng(seed)
        r_vec = np.asarray(r_vec, dtype=np.float64)
        n = len(r_vec)
        r2_sum = float(np.sum(r_vec**2))
        s = math.sin(bmask_deg * DEG2RAD)
        cnt_h = 0; cnt_c = 0
        sum_cah = 0.0; sum_cac = 0.0
        # Accumulate ensemble-mean normalized inertia tensors E[M] and E[M_c]
        sum_Mh = np.zeros((3, 3), dtype=np.float64)
        sum_Mc = np.zeros((3, 3), dtype=np.float64)
        cah_sub = None; cac_sub = None
        pbn15_h = np.nan; pbn15_c = np.nan
        done = 0
        while done < n_mc:
            m = min(chunk, n_mc - done)
            u_raw = rl.uniform(-(1.0 - s), 1.0 - s, size=(m, n))
            uz = np.where(u_raw >= 0.0, u_raw + s, u_raw - s)
            ph = rl.uniform(0.0, 2.0 * np.pi, size=(m, n))
            rh = np.sqrt(1.0 - uz * uz)
            x = (rh * np.cos(ph)) * r_vec[None, :]
            y = (rh * np.sin(ph)) * r_vec[None, :]
            z = uz * r_vec[None, :]

            m00 = np.sum(x*x, axis=1); m11 = np.sum(y*y, axis=1); m22 = np.sum(z*z, axis=1)
            m01 = np.sum(x*y, axis=1); m02 = np.sum(x*z, axis=1); m12 = np.sum(y*z, axis=1)
            emin_h, emax_h = eigvals_sym3x3_fast(m00, m11, m22, m01, m02, m12)
            ca_h = np.sqrt(emin_h / emax_h)

            xb = np.mean(x, axis=1); yb = np.mean(y, axis=1); zb = np.mean(z, axis=1)
            c00 = m00 - n*xb*xb; c11 = m11 - n*yb*yb; c22 = m22 - n*zb*zb
            c01 = m01 - n*xb*yb; c02 = m02 - n*xb*zb; c12 = m12 - n*yb*zb
            emin_c, emax_c = eigvals_sym3x3_fast(c00, c11, c22, c01, c02, c12)
            ca_c = np.sqrt(emin_c / emax_c)

            cnt_h += int(np.sum(ca_h <= 0.183))
            cnt_c += int(np.sum(ca_c <= 0.183))
            sum_cah += float(np.sum(ca_h)); sum_cac += float(np.sum(ca_c))

            # Accumulate ensemble-mean tensors (normalized by sum r_i^2)
            inv_r2 = 1.0 / r2_sum
            s_m = np.array([
                [np.sum(m00), np.sum(m01), np.sum(m02)],
                [np.sum(m01), np.sum(m11), np.sum(m12)],
                [np.sum(m02), np.sum(m12), np.sum(m22)],
            ]) * inv_r2
            s_c = np.array([
                [np.sum(c00), np.sum(c01), np.sum(c02)],
                [np.sum(c01), np.sum(c11), np.sum(c12)],
                [np.sum(c02), np.sum(c12), np.sum(c22)],
            ]) * inv_r2
            sum_Mh += s_m; sum_Mc += s_c

            if cah_sub is None:
                cah_sub = ca_h.copy(); cac_sub = ca_c.copy()
                if compute_bn:
                    Mh_b = np.empty((m, 3, 3))
                    Mh_b[:,0,0]=m00; Mh_b[:,1,1]=m11; Mh_b[:,2,2]=m22
                    Mh_b[:,0,1]=Mh_b[:,1,0]=m01; Mh_b[:,0,2]=Mh_b[:,2,0]=m02; Mh_b[:,1,2]=Mh_b[:,2,1]=m12
                    _, vh = np.linalg.eigh(Mh_b)
                    pbn15_h = float(np.mean(np.abs(vh[:, 2, 0]) < math.sin(15.0 * DEG2RAD)))
                    Mc_b = np.empty((m, 3, 3))
                    Mc_b[:,0,0]=c00; Mc_b[:,1,1]=c11; Mc_b[:,2,2]=c22
                    Mc_b[:,0,1]=Mc_b[:,1,0]=c01; Mc_b[:,0,2]=Mc_b[:,2,0]=c02; Mc_b[:,1,2]=Mc_b[:,2,1]=c12
                    _, vc = np.linalg.eigh(Mc_b)
                    pbn15_c = float(np.mean(np.abs(vc[:, 2, 0]) < math.sin(15.0 * DEG2RAD)))
            done += m

        EM_h = sum_Mh / n_mc
        EM_c = sum_Mc / n_mc
        ev_EM_h = np.linalg.eigvalsh(EM_h)
        ev_EM_c = np.linalg.eigvalsh(EM_c)
        ar_EM_h = math.sqrt(ev_EM_h[0] / ev_EM_h[2])
        ar_EM_c = math.sqrt(ev_EM_c[0] / ev_EM_c[2])

        p_h = cnt_h / n_mc; p_c = cnt_c / n_mc
        se_h = math.sqrt(p_h * (1.0 - p_h) / n_mc)
        se_c = math.sqrt(p_c * (1.0 - p_c) / n_mc)
        return {
            "n_mc": n_mc,
            "cnt_h": cnt_h, "p_h": p_h, "se_h": se_h, "ci_h": wilson_ci95(cnt_h, n_mc),
            "cnt_c": cnt_c, "p_c": p_c, "se_c": se_c, "ci_c": wilson_ci95(cnt_c, n_mc),
            "mean_h": sum_cah / n_mc, "mean_c": sum_cac / n_mc,
            "med_h": float(np.median(cah_sub)), "med_c": float(np.median(cac_sub)),
            "pbn15_h": pbn15_h, "pbn15_c": pbn15_c,
            "ar_EM_h": ar_EM_h, "ar_EM_c": ar_EM_c,
        }

    print("\n  Consistent-Centring Factor Decomposition of p(c/a <= 0.183) & Theorem 1C (N=11):")
    print("  (10,000,000 draws for full-sky equal-radius baseline; 4,000,000 draws for all other rows)")
    grid_rows = [
        ("Equal radii (N_eff=11.00), full sky",    np.ones(11), 0.0,  10_000_000, 101),
        ("Equal radii (N_eff=11.00), |b|>=12 deg", np.ones(11), 12.0,  4_000_000, 102),
        ("Equal radii (N_eff=11.00), |b|>=19.5",   np.ones(11), 19.5,  4_000_000, 103),
        ("MW 11 r_GC (N_eff=4.17), full sky",      r_cl,        0.0,   4_000_000, 104),
        ("MW 11 r_GC (N_eff=4.17), |b|>=12 deg",   r_cl,        12.0,  4_000_000, 105),
        ("MW 11 r_GC (N_eff=4.17), |b|>=19.5",     r_cl,        19.5,  4_000_000, 106),
    ]
    res_grid = {}
    for lbl, r_arr, bm, nmc, sd in grid_rows:
        res = mc_ca_stats(r_arr, bm, n_mc=nmc, seed=sd)
        res_grid[lbl] = res
        s = math.sin(bm * DEG2RAD)
        ar_EM_th = math.sqrt((2.0 - s - s**2) / (2.0 * (1.0 + s + s**2)))
        # Assert Theorem 1C: axis ratio of ensemble-mean inertia tensor E[M] AND E[M_c] equals exact formula
        assert abs(res["ar_EM_h"] - ar_EM_th) < 0.002, f"Theorem 1C E[M] mismatch: {res['ar_EM_h']} vs {ar_EM_th}"
        assert abs(res["ar_EM_c"] - ar_EM_th) < 0.002, f"Theorem 1C E[M_c] mismatch: {res['ar_EM_c']} vs {ar_EM_th}"
        print(f"    {lbl:40s} ({nmc//1_000_000:2d}M):")
        print(f"      Host-centred: p={100*res['p_h']:.4f}+/-{100*res['se_h']:.4f}% ({res['cnt_h']:6d}, 95% [{100*res['ci_h'][0]:.4f},{100*res['ci_h'][1]:.4f}]%) | "
              f"<c/a>={res['mean_h']:.4f} (med {res['med_h']:.4f}) | P(|b_n|<15)={100*res['pbn15_h']:.1f}%")
        print(f"      Centroid-sub: p={100*res['p_c']:.4f}+/-{100*res['se_c']:.4f}% ({res['cnt_c']:6d}, 95% [{100*res['ci_c'][0]:.4f},{100*res['ci_c'][1]:.4f}]%) | "
              f"<c/a>={res['mean_c']:.4f} (med {res['med_c']:.4f}) | P(|b_n|<15)={100*res['pbn15_c']:.1f}%")
        print(f"      Theorem 1C ar(E[M]) exact={ar_EM_th:.4f} (MC E[M]={res['ar_EM_h']:.4f}, MC E[M_c]={res['ar_EM_c']:.4f})")

    b0 = res_grid["Equal radii (N_eff=11.00), full sky"]
    print("\n  Consistent-Centring Geometric Inflation Ratios (relative to same-centring equal-radius full-sky baseline):")
    ratios = {}
    for lbl, _, _, _, _ in grid_rows[1:]:
        r = res_grid[lbl]
        rh = r["p_h"] / b0["p_h"]
        se_rh = rh * math.sqrt((r["se_h"]/r["p_h"])**2 + (b0["se_h"]/b0["p_h"])**2)
        rc = r["p_c"] / b0["p_c"]
        se_rc = rc * math.sqrt((r["se_c"]/r["p_c"])**2 + (b0["se_c"]/b0["p_c"])**2)
        ratios[lbl] = (rh, se_rh, rc, se_rc)
        print(f"    {lbl:40s}: host={rh:6.1f} +/- {se_rh:4.1f}x | centroid={rc:6.1f} +/- {se_rc:4.1f}x")
    cen_vs_host_eq = b0["p_c"] / b0["p_h"]
    mw0 = res_grid["MW 11 r_GC (N_eff=4.17), full sky"]
    cen_vs_host_mw = mw0["p_c"] / mw0["p_h"]
    print(f"    Centroid-subtraction factor alone: equal radii={cen_vs_host_eq:.2f}x, MW 11 r_GC={cen_vs_host_mw:.2f}x")

    # Assert key Request 1 & Request 2 numbers
    assert 0.000060 < b0["p_h"] < 0.000080, f"Host baseline out of range: {b0['p_h']}"
    assert 0.000285 < b0["p_c"] < 0.000330, f"Centroid baseline out of range: {b0['p_c']}"
    rh_fs, _, rc_fs, _ = ratios["MW 11 r_GC (N_eff=4.17), full sky"]
    rh_19, _, rc_19, _ = ratios["MW 11 r_GC (N_eff=4.17), |b|>=19.5"]
    assert 70.0 < rh_fs < 92.0 and 180.0 < rh_19 < 225.0, f"Host inflation out of range: {rh_fs}, {rh_19}"
    assert 32.0 < rc_fs < 39.0 and 70.0 < rc_19 < 80.0, f"Centroid inflation out of range: {rc_fs}, {rc_19}"
    assert abs(b0["mean_h"] - 0.597) < 0.005
    assert abs(res_grid["Equal radii (N_eff=11.00), |b|>=12 deg"]["mean_h"] - 0.573) < 0.005
    assert abs(res_grid["Equal radii (N_eff=11.00), |b|>=19.5"]["mean_h"] - 0.530) < 0.005

    # Theorem 1D: Non-Sufficiency of Sawala+23 Eq. (3) Gini of Inertia G_inertia, N_eff, and Joint (G_inertia, N_eff)
    # Verify exact extreme-point identity: e^(k) (k-1 zeros, N+1-k equal weights) has G_inertia = (k-1)/(N-1)
    c_vec = np.array([2*i - N - 1 for i in range(1, N + 1)], dtype=np.float64) / (N - 1.0)
    for k in range(1, N + 1):
        ek = np.zeros(N); ek[k-1:] = 1.0 / (N + 1 - k)
        assert abs(float(np.dot(c_vec, ek)) - (k - 1.0) / (N - 1.0)) < 1e-14

    # Analytical min N_eff at fixed G_inertia: bimodal (10 small + 1 large), N_eff_min = N / (1 + (N-1) G^2)
    neff_min_th = N / (1.0 + (N - 1.0) * G_in_mw**2)
    w_bi_gin = (1.0 - G_in_mw) * (np.ones(N) / N) + G_in_mw * np.array([0.0]*10 + [1.0])
    assert abs(1.0 / np.sum(w_bi_gin**2) - neff_min_th) < 1e-12

    # Analytical KKT max N_eff at fixed G_inertia: linear ramp w_i = max(0, alpha + beta c_i)
    w_ramp_gin = None
    for m_act in range(2, N + 1):
        c_act = c_vec[N - m_act:]
        C1 = float(np.sum(c_act)); C2 = float(np.sum(c_act**2))
        beta_k = (m_act * G_in_mw - C1) / (m_act * C2 - C1**2)
        alpha_k = (1.0 - C1 * beta_k) / m_act
        w_try = np.zeros(N)
        w_try[N - m_act:] = alpha_k + beta_k * c_act
        ok_pos = np.all(w_try[N - m_act:] > 0.0)
        ok_zero = True if m_act == N else (alpha_k + beta_k * c_vec[N - m_act - 1] <= 0.0)
        if ok_pos and ok_zero and beta_k > 0.0:
            w_ramp_gin = w_try
            break
    assert w_ramp_gin is not None and abs(float(np.dot(c_vec, w_ramp_gin)) - G_in_mw) < 1e-12
    neff_max_th = 1.0 / float(np.sum(w_ramp_gin**2))

    # Iso-G_inertia (7 small + 4 large) step profile: (1 - 10G/7)*e^(1) + (10G/7)*e^(8)
    a8_g = G_in_mw / 0.7
    w_74_gin = (1.0 - a8_g) * (np.ones(N) / N) + a8_g * np.array([0.0]*7 + [0.25]*4)
    assert abs(gini_inertia(np.sqrt(w_74_gin)) - G_in_mw) < 1e-12

    # Iso-N_eff (10+1 bimodal) and (7+4 step) matching exact S2 = 1/N_eff_mw
    y_ne101 = brentq(lambda y: (y**2 + 10.0) / (y + 10.0)**2 - S2, 1.0, 200.0)
    w_101_ne = np.array([1.0]*10 + [y_ne101]); w_101_ne /= np.sum(w_101_ne)
    y_ne74 = brentq(lambda y: (4.0*y**2 + 7.0) / (4.0*y + 7.0)**2 - S2, 1.0, 200.0)
    w_74_ne = np.array([1.0]*7 + [y_ne74]*4); w_74_ne /= np.sum(w_74_ne)
    assert abs(1.0/np.sum(w_101_ne**2) - Neff) < 1e-10 and abs(1.0/np.sum(w_74_ne**2) - Neff) < 1e-10

    # Simultaneously Iso-(G_inertia, N_eff) strictly positive profile: a0*e^(1) + a6*e^(6) + a8*e^(8) + a11*e^(11)
    a0_j = 0.001
    def make_joint_w(a11):
        rem = 1.0 - a0_j - a11
        a8 = (G_in_mw - 1.0*a11 - 0.5*rem) / (0.7 - 0.5)
        a6 = rem - a8
        wv = a0_j * (np.ones(N)/N) + a6 * np.array([0.0]*5 + [1.0/6.0]*6) + a8 * np.array([0.0]*7 + [0.25]*4) + a11 * np.array([0.0]*10 + [1.0])
        return wv
    a11_lo = max(0.0, (G_in_mw - 0.7*(1.0 - a0_j)) / (1.0 - 0.7))
    a11_hi = min(1.0 - a0_j, (G_in_mw - 0.5*(1.0 - a0_j)) / (1.0 - 0.5))
    a11_sol = brentq(lambda a11: float(np.sum(make_joint_w(a11)**2)) - S2, a11_lo, a11_hi)
    w_joint = make_joint_w(a11_sol)
    assert np.all(w_joint > 0.0)
    assert abs(gini_inertia(np.sqrt(w_joint)) - G_in_mw) < 1e-12
    assert abs(1.0/np.sum(w_joint**2) - Neff) < 1e-10

    print(f"\n  Theorem 1D (Non-sufficiency of Sawala+23 G_inertia={G_in_mw:.4f}, N_eff={Neff:.3f}, and joint pair; 1,000,000 draws per constructed profile, 4M for MW):")
    print(f"    Exact feasible N_eff range at G_inertia={G_in_mw:.4f}: [{neff_min_th:.3f}, {neff_max_th:.3f}] ({neff_max_th/neff_min_th:.2f}x)")
    th1d_profiles = [
        ("MW 11 classical (actual)",         w),
        ("Iso-G_in (7+4 step)",              w_74_gin),
        ("Iso-G_in (10+1 bimodal, min Neff)",w_bi_gin),
        ("Iso-N_eff (10+1 bimodal)",         w_101_ne),
        ("Iso-N_eff (7+4 step)",             w_74_ne),
        ("Iso-(G_in, N_eff) joint (e6+8+11)",w_joint),
    ]
    th1d_res = {}
    for idx_p, (lbl, wv) in enumerate(th1d_profiles):
        ws = np.sort(wv)[::-1]
        if lbl == "MW 11 classical (actual)":
            rr = mw0
        else:
            rr = mc_ca_stats(np.sqrt(wv), 0.0, n_mc=1_000_000, seed=210 + idx_p, compute_bn=False)
        th1d_res[lbl] = rr
        print(f"    {lbl:34s}: G_in={gini_inertia(np.sqrt(wv)):.4f} | N_eff={1/np.sum(wv**2):5.2f} | "
              f"S3={np.sum(wv**3):.4f} | W_>3={np.sum(ws[3:]):.4f} | "
              f"p_host={100*rr['p_h']:6.3f}% | p_cen={100*rr['p_c']:6.3f}% | <c/a>_c={rr['mean_c']:.3f} | med_c={rr['med_c']:.3f}")

    # Assert non-sufficiency spreads
    r_mw1d = th1d_res["MW 11 classical (actual)"]
    r_g74 = th1d_res["Iso-G_in (7+4 step)"]
    r_ne101 = th1d_res["Iso-N_eff (10+1 bimodal)"]
    r_ne74 = th1d_res["Iso-N_eff (7+4 step)"]
    r_jnt = th1d_res["Iso-(G_in, N_eff) joint (e6+8+11)"]
    print(f"    Spreads at fixed G_in={G_in_mw:.4f}: host {r_g74['p_h']/r_mw1d['p_h']:.1f}x, centroid {r_g74['p_c']/r_mw1d['p_c']:.1f}x")
    print(f"    Spreads at fixed N_eff={Neff:.3f}: host {r_ne74['p_h']/r_ne101['p_h']:.0f}x, centroid {r_ne74['p_c']/r_ne101['p_c']:.0f}x")
    print(f"    Spreads at fixed BOTH (G_in, N_eff): host {r_jnt['p_h']/r_mw1d['p_h']:.1f}x, centroid {r_jnt['p_c']/r_mw1d['p_c']:.1f}x")
    assert r_g74["p_c"] / r_mw1d["p_c"] > 8.0 and r_g74["p_h"] / r_mw1d["p_h"] > 13.0
    assert r_ne74["p_c"] / r_ne101["p_c"] > 45.0 and r_ne74["p_h"] / r_ne101["p_h"] > 150.0
    assert r_jnt["p_c"] / r_mw1d["p_c"] > 3.2 and r_jnt["p_h"] / r_mw1d["p_h"] > 5.5

    # Theorem 2B: Exact ZoA orbital-pole marginal density (500,000 MC draws)
    print("\n  Theorem 2B (Exact ZoA orbital-pole latitude density & polar bias):")
    N_Z = 500000
    for bm_deg in [12.0, 19.5, 30.0]:
        bm = bm_deg * DEG2RAD
        s = np.sin(bm)
        uz = rng.uniform(s, 1.0, N_Z) * rng.choice([-1.0, 1.0], N_Z)
        ph = rng.uniform(0, 2*np.pi, N_Z)
        rh = np.sqrt(1.0 - uz**2)
        rv = np.column_stack([rh*np.cos(ph), rh*np.sin(ph), uz])
        vv = rng.normal(size=(N_Z, 3))
        Lv = np.cross(rv, vv)
        sin_bL = Lv[:, 2] / np.linalg.norm(Lv, axis=1)
        ug = np.linspace(-np.cos(bm)*0.999999, np.cos(bm)*0.999999, 10001)
        pth = (1.0 / (np.pi*(1.0 - s))) * np.arccos(np.clip(s / np.sqrt(1.0 - ug**2), -1.0, 1.0))
        norm_th = float(np.trapezoid(pth, ug))
        ex_th = (1.0 - 2.0*bm/np.pi) / (1.0 - s)
        ex_mc = float(np.mean(np.abs(sin_bL) < 0.05) / 0.05)
        u15 = np.sin(15.0 * DEG2RAD)
        p15_th = float(np.trapezoid(pth[np.abs(ug) <= u15], ug[np.abs(ug) <= u15]))
        p15_mc = float(np.mean(np.abs(sin_bL) <= u15))
        assert abs(norm_th - 1.0) < 1e-4
        assert abs(p15_mc - p15_th) < 0.003
        assert abs(ex_mc - ex_th) / ex_th < 0.015
        print(f"    b_mask={bm_deg:4.1f} deg: polar excess th={ex_th:.4f} (MC {ex_mc:.4f}) | P(|b_L|<15) th={p15_th:.4f} (MC {p15_mc:.4f}, iso=0.2588)")

# =====================================================================
# SECTION 2: EXACT POSITION-CONDITIONED KINEMATIC DECOUPLING ON MW CATALOGS
# =====================================================================
def run_section_2():
    print("\n" + "=" * 78)
    print("SECTION 2: POSITION-CONDITIONED KINEMATIC DECOUPLING (MW DWARFS & GCs)")
    print("=" * 78)
    rng = np.random.default_rng(202602)
    R_SUN, Z_SUN, V_SUN = 8.122, 0.0208, np.array([12.9, 245.6, 7.78])
    n_VPOS = lb_to_vec(169.3, -2.8)
    cos_cut = np.cos(36.87 * DEG2RAD)

    # Verify Theorem 2A limiting values & MC check with strong anisotropy
    assert abs(float(p_cond_co(0.0, 36.87)) - 36.87/180.0) < 1e-12
    assert float(p_cond_co(36.87, 36.87)) == 0.0
    assert float(p_cond_co(40.0, 36.87)) == 0.0
    rhat_t = np.array([np.cos(15*DEG2RAD), 0.0, np.sin(15*DEG2RAD)])
    n_t = np.array([0.0, 0.0, 1.0])
    vr = rng.normal(0, 180.0, 400000)
    e1_t = np.array([0.0, 1.0, 0.0]); e2_t = np.cross(rhat_t, e1_t)
    vt1 = rng.normal(0, 90.0, 400000); vt2 = rng.normal(0, 90.0, 400000)
    V_t = vr[:, None]*rhat_t + vt1[:, None]*e1_t + vt2[:, None]*e2_t
    L_t = np.cross(rhat_t[None, :], V_t)
    p_mc_t = float(np.mean((L_t @ n_t) / np.linalg.norm(L_t, axis=1) >= cos_cut))
    p_an_t = float(p_cond_co(15.0, 36.87))
    assert abs(p_mc_t - p_an_t) < 0.002, f"Theorem 2A anisotropy invariance failed: {p_mc_t} vs {p_an_t}"
    print(f"  Theorem 2A verified (beta=+0.75, theta_pred=15 deg): analytic={p_an_t:.5f}, MC={p_mc_t:.5f}; at theta_pred=0: p_co={float(p_cond_co(0.0)):.4f} (2.048x uncond)")

    def hel_to_gc(ra, dec, d, pma, pmd, vlos):
        u, eE, eN = radec_to_gal_basis(ra, dec)
        r_gc = d*u + np.array([-R_SUN, 0.0, Z_SUN])
        v_gc = vlos*u + K_PM*d*pma*eE + K_PM*d*pmd*eN + V_SUN
        return r_gc, v_gc

    CL_SET = {"LMC", "SMC", "Sagittarius", "Fornax", "Leo I", "Sculptor", "Leo II", "Sextans", "Carina", "Draco", "Ursa Minor"}
    LMC_CORE = {"LMC", "SMC", "Carina II", "Carina III", "Horologium I", "Hydrus I", "Phoenix II", "Reticulum II"}
    LMC_EXT  = LMC_CORE | {"Carina", "Fornax", "Draco II", "Tucana IV", "Tucana V", "Reticulum III", "Grus II", "Pictor II"}

    dprops = []
    N_EMC = 2000
    for row in MW_DWARFS_73:
        name, ra, dec, d0, ed, pma0, epma, pmd0, epmd, v0, ev = row
        r_gc, v_gc = hel_to_gc(ra, dec, d0, pma0, pmd0, v0)
        L = np.cross(r_gc, v_gc); Lhat = L / np.linalg.norm(L)
        rhat = r_gc / np.linalg.norm(r_gc)
        th_pred = float(np.arcsin(abs(np.dot(rhat, n_VPOS))) * RAD2DEG)
        th_co = float(np.arccos(np.clip(np.dot(Lhat, n_VPOS), -1.0, 1.0)) * RAD2DEG)
        th_both = min(th_co, 180.0 - th_co)
        u, eE, eN = radec_to_gal_basis(ra, dec)
        ds = np.maximum(rng.normal(d0, ed, N_EMC), 1.0)
        pmas = rng.normal(pma0, epma, N_EMC)
        pmds = rng.normal(pmd0, epmd, N_EMC)
        vs = rng.normal(v0, ev, N_EMC)
        rgc_e = ds[:, None]*u + np.array([-R_SUN, 0.0, Z_SUN])
        vgc_e = vs[:, None]*u + (K_PM*ds*pmas)[:, None]*eE + (K_PM*ds*pmds)[:, None]*eN + V_SUN
        Le = np.cross(rgc_e, vgc_e)
        cosLe = (Le @ n_VPOS) / np.linalg.norm(Le, axis=1)
        thp_e = np.arcsin(np.abs((rgc_e / np.linalg.norm(rgc_e, axis=1, keepdims=True)) @ n_VPOS)) * RAD2DEG
        dprops.append({
            "name": name, "r_gc": r_gc, "Lhat": Lhat, "rhat": rhat,
            "th_pred": th_pred, "th_co": th_co, "th_both": th_both,
            "p_in_co_err": float(np.mean(cosLe >= cos_cut)),
            "p_in_bo_err": float(np.mean(np.abs(cosLe) >= cos_cut)),
            "p_c_err": float(np.mean(p_cond_co(thp_e))),
            "is_cl": name in CL_SET,
        })

    assert len(dprops) == 73 and sum(p["is_cl"] for p in dprops) == 11
    cl_p = [p for p in dprops if p["is_cl"]]
    Xc_cl = np.array([p["r_gc"] for p in cl_p])
    Xc_cl -= Xc_cl.mean(axis=0)
    ev_cl = np.linalg.eigvalsh(Xc_cl.T @ Xc_cl / 11.0)
    print(f"  MW 11 classical (2609.02245) observed c/a(centroid)={math.sqrt(ev_cl[0]/ev_cl[2]):.4f}, rms_z={math.sqrt(ev_cl[0]):.1f} kpc")

    print("\n  Exact Position-Conditioned Poisson-Binomial Test (alpha=36.87 deg, nominal poles) on MW Dwarfs:")
    mw_tab = {}
    for lbl, flt in [
        ("11 Classical MW satellites",     lambda p: p["is_cl"]),
        ("All 73 MW dwarfs (2609.02245)",  lambda p: True),
        ("62 Non-classical MW dwarfs",     lambda p: not p["is_cl"]),
        ("65 Non-LMC-core MW dwarfs",      lambda p: p["name"] not in LMC_CORE),
        ("56 Non-cl non-LMC-core dwarfs",  lambda p: (not p["is_cl"]) and (p["name"] not in LMC_CORE)),
        ("50 Non-cl non-LMC-ext dwarfs",   lambda p: (not p["is_cl"]) and (p["name"] not in LMC_EXT)),
    ]:
        sub = [p for p in dprops if flt(p)]
        N = len(sub)
        k_co = sum(p["th_co"] <= 36.87 for p in sub)
        k_bo = sum(p["th_both"] <= 36.87 for p in sub)
        pc = p_cond_co([p["th_pred"] for p in sub])
        pu_co = float(binom.sf(k_co - 1, N, 0.10))
        pc_co = poisson_binomial_sf(k_co, pc)
        pu_bo = float(binom.sf(k_bo - 1, N, 0.20))
        pc_bo = poisson_binomial_sf(k_bo, 2.0*pc)
        sum_co_e = sum(p["p_in_co_err"] for p in sub)
        sum_bo_e = sum(p["p_in_bo_err"] for p in sub)
        mw_tab[lbl] = (N, k_co, pu_co, pc_co, k_bo, pu_bo, pc_bo)
        print(f"    {lbl:30s} (N={N:2d}):")
        print(f"      Co-orb: k={k_co:2d} (err:{sum_co_e:5.2f}) | E_u={0.1*N:4.1f} p_u={pu_co:.2e} | E_c={np.sum(pc):4.1f} p_c={pc_co:.2e} (x{pc_co/max(pu_co,1e-30):.1f})")
        print(f"      Either: k={k_bo:2d} (err:{sum_bo_e:5.2f}) | E_u={0.2*N:4.1f} p_u={pu_bo:.2e} | E_c={2*np.sum(pc):4.1f} p_c={pc_bo:.2e} (x{pc_bo/max(pu_bo,1e-30):.1f})")

    # Assert key MW dwarf Poisson-Binomial claims
    assert mw_tab["All 73 MW dwarfs (2609.02245)"][1] == 27
    assert mw_tab["All 73 MW dwarfs (2609.02245)"][4] == 33
    assert 1900.0 < mw_tab["All 73 MW dwarfs (2609.02245)"][3] / mw_tab["All 73 MW dwarfs (2609.02245)"][2] < 2100.0
    assert mw_tab["56 Non-cl non-LMC-core dwarfs"][6] > 0.05 and mw_tab["56 Non-cl non-LMC-core dwarfs"][3] < 0.005
    assert mw_tab["50 Non-cl non-LMC-ext dwarfs"][6] > 0.05 and mw_tab["50 Non-cl non-LMC-ext dwarfs"][3] < 0.02

    # All 150 Riley & Strigari (2020) GCs
    assert len(MW_GCS_150) == 150
    print("\n  Exact Position-Conditioned Poisson-Binomial Test on Riley & Strigari (2020) 150 GCs:")
    gc_tab = {}
    for lbl, flt in [
        ("All 150 GCs",     lambda g: True),
        ("Young Halo (YH)", lambda g: g[1] == "YH"),
        ("Old Halo (OH)",   lambda g: g[1] == "OH"),
        ("Bulge/Disk (BD)", lambda g: g[1] == "BD"),
        ("Sagittarius (SG)",lambda g: g[1] == "SG"),
    ]:
        sub = [g for g in MW_GCS_150 if flt(g)]
        N = len(sub)
        k_co = sum(0.0 <= g[3] <= 36.87 for g in sub)
        k_bo = sum(abs(g[3]) <= 36.87 for g in sub)
        pc = p_cond_co([g[2] for g in sub])
        pu_co, pc_co = float(binom.sf(k_co-1, N, 0.10)), poisson_binomial_sf(k_co, pc)
        pu_bo, pc_bo = float(binom.sf(k_bo-1, N, 0.20)), poisson_binomial_sf(k_bo, 2.0*pc)
        gc_tab[lbl] = (N, k_co, pu_co, pc_co, k_bo, pu_bo, pc_bo)
        print(f"    {lbl:17s} (N={N:3d}): co={k_co:2d} (E_u={0.1*N:4.1f} p_u={pu_co:.4f} | E_c={np.sum(pc):4.1f} p_c={pc_co:.4f}) | both={k_bo:2d} (E_u={0.2*N:4.1f} p_u={pu_bo:.4f} | E_c={2*np.sum(pc):4.1f} p_c={pc_bo:.4f})")

    assert abs(gc_tab["Young Halo (YH)"][5] - 0.1287) < 0.001 and abs(gc_tab["Young Halo (YH)"][6] - 0.3937) < 0.001
    assert abs(gc_tab["Old Halo (OH)"][5] - 0.9155) < 0.001 and abs(gc_tab["Old Halo (OH)"][6] - 0.5825) < 0.001

    # Position-conditioned look-elsewhere Delta_std(k) for 11 classical MW satellites (50,000 trials)
    print("\n  Position-Conditioned Look-Elsewhere Delta_std(k) (11 Classical MW, 50,000 MC trials):")
    GRID_S = fib_sphere(1500)
    def dstd_batch(L_batch):
        B, N_s, _ = L_batch.shape
        out = np.empty((B, N_s))
        ks = np.arange(1, N_s + 1)
        for b0 in range(0, B, 50):
            blk = L_batch[b0:b0+50]
            dots = np.clip(np.einsum("mj,bnj->bmn", GRID_S, blk), -1.0, 1.0)
            angs = np.arccos(dots) * RAD2DEG
            angs.sort(axis=2)
            out[b0:b0+len(blk)] = np.min(np.sqrt(np.cumsum(angs**2, axis=2) / ks[None, None, :]), axis=1)
        return out

    vlos_map = {r[0]: r[9] for r in MW_DWARFS_73 if r[0] in CL_SET}
    L_mg26 = np.array([p["Lhat"] for p in cl_p])
    rhat_mg26 = np.array([p["rhat"] for p in cl_p])
    L_s23 = []
    for x in MW_CL11_S23:
        d_kpc = 10.0**((x[3] - 10.0)/5.0)
        r2, v2 = hel_to_gc(x[1], x[2], d_kpc, x[4], x[5], vlos_map[x[0]])
        L2 = np.cross(r2, v2); L_s23.append(L2 / np.linalg.norm(L2))
    L_s23 = np.array(L_s23)

    obs_s23  = dstd_batch(L_s23[None])[0]
    obs_mg26 = dstd_batch(L_mg26[None])[0]
    assert abs(obs_s23[6] - 18.90) < 0.25, f"Sawala+23 Delta_std(7) validation mismatch: {obs_s23[6]}"
    print(f"    Validation: Sawala+23 Delta_std(k=7) = {obs_s23[6]:.2f} deg (published 18.9 deg)")

    N_TR = 50000
    e1 = np.zeros_like(rhat_mg26); e2 = np.zeros_like(rhat_mg26)
    for i, rh in enumerate(rhat_mg26):
        ref = np.array([1.,0.,0.]) if abs(rh[0]) < 0.9 else np.array([0.,1.,0.])
        v1 = np.cross(rh, ref); v1 /= np.linalg.norm(v1); v2 = np.cross(rh, v1)
        e1[i], e2[i] = v1, v2
    Lu = rng.normal(size=(N_TR, 11, 3)); Lu /= np.linalg.norm(Lu, axis=2, keepdims=True)
    ph = rng.uniform(0, 2*np.pi, (N_TR, 11))
    Lp = np.cos(ph)[:, :, None]*e1[None] + np.sin(ph)[:, :, None]*e2[None]
    du = dstd_batch(Lu)
    dp = dstd_batch(Lp)

    ks_idx = np.arange(2, 11)
    ranks_u = np.empty((N_TR, len(ks_idx))); ranks_p = np.empty((N_TR, len(ks_idx)))
    for j, ki in enumerate(ks_idx):
        ou = np.argsort(du[:, ki]); ru = np.empty(N_TR); ru[ou] = np.arange(1, N_TR+1)/N_TR; ranks_u[:, j] = ru
        op = np.argsort(dp[:, ki]); rp = np.empty(N_TR); rp[op] = np.arange(1, N_TR+1)/N_TR; ranks_p[:, j] = rp
    min_ru = np.min(ranks_u, axis=1); min_rp = np.min(ranks_p, axis=1)

    for cname, obs in [("Sawala+23 (EDR3)", obs_s23), ("Martínez-García 2026 (DR3)", obs_mg26)]:
        pu = np.array([np.mean(du[:, k-1] <= obs[k-1]) for k in range(1, 12)])
        pp = np.array([np.mean(dp[:, k-1] <= obs[k-1]) for k in range(1, 12)])
        min_u = float(np.min(pu[ks_idx])); min_p = float(np.min(pp[ks_idx]))
        c_lu = int(np.sum(min_ru <= min_u)); c_lp = int(np.sum(min_rp <= min_p))
        p_lu = c_lu / N_TR; p_lp = c_lp / N_TR
        se_lu = math.sqrt(p_lu * (1.0 - p_lu) / N_TR)
        se_lp = math.sqrt(p_lp * (1.0 - p_lp) / N_TR)
        print(f"    {cname}:")
        for k in [5, 6, 7, 8, 9, 10, 11]:
            print(f"      k={k:2d} (obs={obs[k-1]:5.2f} deg): p_unc={pu[k-1]:.5f} | p_pos={pp[k-1]:.5f}")
        print(f"      LEE k=[3..11]: p_LEE_unc={p_lu:.5f}+/-{se_lu:.5f} ({c_lu}/{N_TR}) | p_LEE_pos={p_lp:.5f}+/-{se_lp:.5f} ({c_lp}/{N_TR}) | inflation={p_lp/max(p_lu,1e-9):.2f}x")
        assert 0.0001 < p_lu < 0.0006 and 0.0008 < p_lp < 0.0020 and p_lp > 3.0 * p_lu

    # Also test 9 non-Magellanic classical satellites (removing LMC & SMC)
    idx_nomag = [i for i, p in enumerate(cl_p) if p["name"] not in {"LMC", "SMC"}]
    obs_9 = dstd_batch(L_mg26[idx_nomag][None])[0]
    Lu9 = Lu[:20000, :9, :]
    Lp9 = Lp[:20000, idx_nomag, :]
    du9 = dstd_batch(Lu9); dp9 = dstd_batch(Lp9)
    ks9 = np.arange(2, 9)
    r9u = np.empty((20000, len(ks9))); r9p = np.empty((20000, len(ks9)))
    for j, ki in enumerate(ks9):
        ou = np.argsort(du9[:, ki]); ru = np.empty(20000); ru[ou] = np.arange(1, 20001)/20000; r9u[:, j] = ru
        op = np.argsort(dp9[:, ki]); rp = np.empty(20000); rp[op] = np.arange(1, 20001)/20000; r9p[:, j] = rp
    pu9 = np.array([np.mean(du9[:, k-1] <= obs_9[k-1]) for k in range(1, 10)])
    pp9 = np.array([np.mean(dp9[:, k-1] <= obs_9[k-1]) for k in range(1, 10)])
    p_l9u = float(np.mean(np.min(r9u, axis=1) <= np.min(pu9[ks9])))
    p_l9p = float(np.mean(np.min(r9p, axis=1) <= np.min(pp9[ks9])))
    assert 0.004 < p_l9u < 0.008 and 0.010 < p_l9p < 0.016
    print(f"    9 Non-Magellanic Classical MW (no LMC/SMC, 20,000 trials):")
    for k in [4, 5, 6, 7, 8, 9]:
        print(f"      k={k:2d} (obs={obs_9[k-1]:5.2f} deg): p_unc={pu9[k-1]:.5f} | p_pos={pp9[k-1]:.5f}")
    print(f"      LEE k=[3..9]: p_LEE_unc={p_l9u:.5f} | p_LEE_pos={p_l9p:.5f} (inflation {p_l9p/max(p_l9u,1e-6):.2f}x)")

# =====================================================================
# SECTION 3: M31 GPoA 3D KINEMATICS, BAYESIAN POSTERIOR & ASTROMETRY FORECAST
# =====================================================================
def run_section_3():
    print("\n" + "=" * 78)
    print("SECTION 3: M31 GPoA (SAVINO+22 RR LYRAE + GAIA DR4) & 3D IDENTIFIABILITY")
    print("=" * 78)
    u_m31, eE_m31, eN_m31 = radec_to_gal_basis(M31_INFO["ra"], M31_INFO["dec"])
    l_m31, b_m31 = vec_to_lb(u_m31)
    assert abs(l_m31 - 121.174) < 0.02 and abs(b_m31 - (-21.573)) < 0.02
    n_PS21 = lb_to_vec(205.8, 7.6)

    def m31_vel(pm_key, D_m):
        ma, _, md, _ = M31_PMS[pm_key]
        return M31_INFO["v_los"]*u_m31 + K_PM*D_m*(ma/1000.0)*eE_m31 + K_PM*D_m*(md/1000.0)*eN_m31

    def fit_plane(sats, use_s22=True):
        Dm = M31_INFO["D_S22"] if use_s22 else M31_INFO["D_C12"]
        rm = Dm * u_m31
        pos = np.array([(s[4] if use_s22 else s[3])*radec_to_gal_basis(s[1], s[2])[0] - rm for s in sats])
        vals, vecs = np.linalg.eigh(pos.T @ pos / len(pos))
        n = vecs[:, 0]
        if np.dot(n, n_PS21) < 0: n = -n
        c, b, a = np.sqrt(np.maximum(vals, 0.0))
        return n, float(c), float(b), float(a)

    # Validation vs Pawlowski & Sohn (2021) Table 2
    v_m_hst = m31_vel("HST_Sats", M31_INFO["D_C12"])
    r_m_c12 = M31_INFO["D_C12"] * u_m31
    for nm, exp_th in [("NGC 147", 2.4), ("NGC 185", 17.9)]:
        s = [x for x in M31_SATS if x[0] == nm][0]
        u_s, eE_s, eN_s = radec_to_gal_basis(s[1], s[2])
        ma, _, md, _ = M31_MEASURED_PMS[nm]
        v_s = s[6]*u_s + K_PM*s[3]*(ma/1000.0)*eE_s + K_PM*s[3]*(md/1000.0)*eN_s
        L = np.cross(s[3]*u_s - r_m_c12, v_s - v_m_hst)
        th0 = float(np.arccos(np.clip(np.dot(L/np.linalg.norm(L), n_PS21), -1, 1)) * RAD2DEG)
        assert abs(th0 - exp_th) < 0.15, f"PS21 validation failed for {nm}: {th0} vs {exp_th}"
        print(f"  Validation vs Pawlowski & Sohn (2021): {nm} theta_0 = {th0:.2f} deg (published {exp_th:.1f} deg)")

    # Plane geometry & 3D perspective-corrected LOS co-rotation
    gpoa15 = [s for s in M31_SATS if s[9]]
    gpoa14 = [s for s in M31_SATS if s[9] and s[4] is not None]
    q50_15 = [s for s in M31_SATS if s[10] is not None and s[10] > 0.5]
    n_c12_15, c_c12_15, _, a_c12_15 = fit_plane(gpoa15, False)
    n_s22_14, c_s22_14, b_s22_14, a_s22_14 = fit_plane(gpoa14, True)
    n_s22_q50, c_s22_q50, b_s22_q50, a_s22_q50 = fit_plane(q50_15, True)
    print("\n  GPoA Plane Geometry (Conn+12 vs Savino+22):")
    for lbl, nv, c, a in [
        ("Ibata+13 15-GPoA (Conn+12)", n_c12_15, c_c12_15, a_c12_15),
        ("Ibata+13 14-GPoA (Savino+22)", n_s22_14, c_s22_14, a_s22_14),
        ("Savino+22 15 Q>0.5 (Savino+22)", n_s22_q50, c_s22_q50, a_s22_q50),
    ]:
        l, b = vec_to_lb(nv)
        incl = abs(np.arcsin(np.dot(nv, u_m31))) * RAD2DEG
        d_ps = np.arccos(np.clip(np.dot(nv, n_PS21), -1, 1)) * RAD2DEG
        print(f"    {lbl:32s}: (l,b)=({l:5.1f},{b:+5.1f}), rms={c:4.1f} kpc, c/a={c/a:.3f}, incl_LOS={incl:3.1f} deg, d_PS21={d_ps:3.1f} deg")

    # Explicit verification of Pisces perspective flip & z_i sign flips (Conn+12 -> Savino+22)
    vm_wu = m31_vel("Wu26_DR4", M31_INFO["D_S22"])
    s_pisces = [x for x in M31_SATS if x[0] == "Pisces"][0]
    u_pi, _, _ = radec_to_gal_basis(s_pisces[1], s_pisces[2])
    dv_pi_raw = s_pisces[6] - M31_INFO["v_los"]
    dv_pi_3d = s_pisces[6] - float(np.dot(vm_wu, u_pi))
    assert abs(dv_pi_raw - 13.6) < 0.1 and abs(dv_pi_3d - (-46.0)) < 0.2
    print(f"\n  Pisces 3D perspective projection flip: raw dv={dv_pi_raw:+.1f} km/s -> 3D perspective dv={dv_pi_3d:+.1f} km/s (co-rotating)")
    for nm, exp_c12, exp_s22 in [("And XII", +154.7, -52.7), ("And XIII", -10.5, +52.6), ("And XXVI", -18.4, +17.4)]:
        s = [x for x in M31_SATS if x[0] == nm][0]
        u_s, _, _ = radec_to_gal_basis(s[1], s[2])
        zc = float(np.dot(s[3]*u_s - M31_INFO["D_C12"]*u_m31, u_s))
        zs = float(np.dot(s[4]*u_s - M31_INFO["D_S22"]*u_m31, u_s))
        assert abs(zc - exp_c12) < 0.2 and abs(zs - exp_s22) < 0.2 and zc * zs < 0
        print(f"    LOS sign flip {nm:8s}: z_C12={zc:+6.1f} kpc -> z_S22={zs:+6.1f} kpc")

    print("\n  3D Perspective-Corrected LOS Co-Rotation Counts:")
    for lbl, slist, us22, nv, exp_nco in [
        ("Ibata+13 15-GPoA (Conn+12)", gpoa15, False, n_PS21, 13),
        ("Ibata+13 14-GPoA (Savino+22)", gpoa14, True, n_s22_14, 13),
        ("Savino+22 15 Q>0.5 (Savino+22)", q50_15, True, n_s22_q50, 12),
    ]:
        Dm = M31_INFO["D_S22"] if us22 else M31_INFO["D_C12"]
        rm = Dm * u_m31
        for pmk in ["Wu26_DR4", "HST_Sats", "Sawala26_DR4", "Radial_MW"]:
            vm = m31_vel(pmk, Dm)
            nco, ctr = 0, []
            for s in slist:
                Ds = s[4] if us22 else s[3]
                u_s, _, _ = radec_to_gal_basis(s[1], s[2])
                dv = s[6] - float(np.dot(vm, u_s))
                if float(np.dot(np.cross(Ds*u_s - rm, dv*u_s), nv)) > 0:
                    nco += 1
                else:
                    ctr.append(f"{s[0]}({dv:+.0f})")
            assert nco == exp_nco, f"Co-rotation count mismatch for {lbl} {pmk}: {nco} vs {exp_nco}"
            p_two = float(2.0 * binom.sf(nco - 1, len(slist), 0.5))
            if pmk in {"Wu26_DR4", "Sawala26_DR4"}:
                print(f"    {lbl:31s} | {pmk:12s}: {nco:2d}/{len(slist)} (2-sided p={p_two:.4f}) | counter: {', '.join(ctr)}")

    # Exact Conic-Section 2D Integration & Bayes-Factor Factorization
    def sat_bf(s, n_vec, pm_key="Wu26_DR4", M200=1.5e12, sigma_1d=115.0, beta=0.0, theta_max=36.87, use_s22=True, n_grid=160):
        Dm = M31_INFO["D_S22"] if use_s22 else M31_INFO["D_C12"]
        Ds = s[4] if use_s22 else s[3]
        ma_m, ema_m, md_m, emd_m = M31_PMS[pm_key]
        vm = m31_vel(pm_key, Dm)
        u_s, eE_s, eN_s = radec_to_gal_basis(s[1], s[2])
        r_rel = Ds*u_s - Dm*u_m31
        r_mag = float(np.linalg.norm(r_rel))
        r_hat = r_rel / r_mag
        z_los = float(np.dot(r_rel, u_s))
        th_pred = float(np.arcsin(abs(np.dot(r_hat, n_vec))) * RAD2DEG)
        p_pr = float(p_cond_co(th_pred, theta_max))
        v_esc = float(nfw_vesc(r_mag, M200=M200))
        v_los_rel = s[6] - float(np.dot(vm, u_s))
        if abs(v_los_rel) >= v_esc:
            return {"bound": False, "name": s[0], "BF_los": 1.0, "BF_los_ctr": 1.0, "BF_3D": 1.0, "BF_3D_ctr": 1.0, "BF_pm_given_los": None, "P_co_los": 0.0, "P_ctr_los": 0.0}
        v_pmax = math.sqrt(v_esc**2 - v_los_rel**2)
        g = np.linspace(-v_pmax, v_pmax, n_grid)
        VE, VN = np.meshgrid(g, g)
        msk = (VE**2 + VN**2) <= v_pmax**2
        ve, vn = VE[msk], VN[msk]
        V = v_los_rel*u_s[None] + ve[:, None]*eE_s[None] + vn[:, None]*eN_s[None]
        sig_r2 = 3.0 * sigma_1d**2 / (3.0 - 2.0 * beta)
        sig_t2 = (1.0 - beta) * sig_r2
        vr = V @ r_hat
        vt2 = np.sum(V**2, axis=1) - vr**2
        lw = -0.5 * (vr**2 / sig_r2 + vt2 / sig_t2)
        lw -= np.max(lw)
        w = np.exp(lw); w /= np.sum(w)
        L = np.cross(r_rel[None], V)
        cos_th = (L @ n_vec) / np.maximum(np.linalg.norm(L, axis=1), 1e-12)
        ccut = np.cos(theta_max * DEG2RAD)
        m_co = cos_th >= ccut
        m_ctr = cos_th <= -ccut
        P_co = float(np.sum(w[m_co]))
        P_ctr = float(np.sum(w[m_ctr]))
        BF_los = P_co / p_pr if p_pr > 1e-12 else 0.0
        BF_los_ctr = P_ctr / p_pr if p_pr > 1e-12 else 0.0
        mu_a = (float(np.dot(vm, eE_s)) + ve) / (K_PM * Ds) * 1000.0
        mu_d = (float(np.dot(vm, eN_s)) + vn) / (K_PM * Ds) * 1000.0
        mu_iso = np.array([float(np.sum(w*mu_a)), float(np.sum(w*mu_d))])
        if P_co > 1e-9:
            wc = w[m_co] / P_co
            mu_co = np.array([float(np.sum(wc*mu_a[m_co])), float(np.sum(wc*mu_d[m_co]))])
        else:
            mu_co = np.array([np.nan, np.nan])
        res = {
            "bound": True, "name": s[0], "r_mag": r_mag, "z_los": z_los, "v_los_rel": v_los_rel,
            "v_esc": v_esc, "th_pred": th_pred, "p_pr": p_pr, "P_co_los": P_co, "P_ctr_los": P_ctr,
            "BF_los": BF_los, "BF_los_ctr": BF_los_ctr, "BF_pm_given_los": None,
            "BF_3D": BF_los, "BF_3D_ctr": BF_los_ctr, "P_co_3D": None,
            "mu_a": mu_a, "mu_d": mu_d, "w": w, "m_co": m_co, "mu_iso": mu_iso, "mu_co": mu_co,
        }
        if s[0] in M31_MEASURED_PMS:
            ma_o, ema_s, md_o, emd_s = M31_MEASURED_PMS[s[0]]
            sa = math.sqrt(ema_s**2 + (Dm/Ds * ema_m)**2)
            sd = math.sqrt(emd_s**2 + (Dm/Ds * emd_m)**2)
            ll = -0.5*(((ma_o - mu_a)/sa)**2 + ((md_o - mu_d)/sd)**2)
            lp = np.log(np.maximum(w, 1e-300)) + ll
            lp -= logsumexp(lp)
            wp = np.exp(lp)
            P3 = float(np.sum(wp[m_co])); P3c = float(np.sum(wp[m_ctr]))
            bfpm = P3 / P_co if P_co > 1e-12 else 0.0
            bfpmc = P3c / P_ctr if P_ctr > 1e-12 else 0.0
            res["P_co_3D"] = P3; res["BF_pm_given_los"] = bfpm
            res["BF_3D"] = BF_los * bfpm; res["BF_3D_ctr"] = BF_los_ctr * bfpmc
        return res

    # Numerical grid convergence check (n_grid=120 vs n_grid=240 on And IX)
    r_120 = sat_bf(gpoa14[2], n_s22_14, n_grid=120)
    r_240 = sat_bf(gpoa14[2], n_s22_14, n_grid=240)
    assert abs(r_120["P_co_los"] - r_240["P_co_los"]) < 0.002, "Grid convergence failed"
    print(f"\n  Grid convergence check (And IX P_co|v): n=120 -> {r_120['P_co_los']:.5f}, n=240 -> {r_240['P_co_los']:.5f}")

    def hier_post(results, use_pms=True):
        pis = np.linspace(0.0, 1.0, 1001)
        dpi = pis[1] - pis[0]
        lLp, lLm = np.zeros_like(pis), np.zeros_like(pis)
        for r in results:
            bp = r["BF_3D"] if (use_pms and r["BF_pm_given_los"] is not None) else r["BF_los"]
            bm = r["BF_3D_ctr"] if (use_pms and r["BF_pm_given_los"] is not None) else r["BF_los_ctr"]
            lLp += np.log(np.maximum(pis*bp + (1.0 - pis), 1e-300))
            lLm += np.log(np.maximum(pis*bm + (1.0 - pis), 1e-300))
        mm = np.maximum(lLp, lLm)
        lLs = mm + np.log(0.5*(np.exp(lLp - mm) + np.exp(lLm - mm)))
        Lr = np.exp(lLs - np.max(lLs))
        Z = float(np.trapezoid(Lr, pis))
        post = Lr / Z
        log_BF = float(np.max(lLs) + np.log(Z))
        cdf = np.concatenate([[0.0], np.cumsum(0.5*(post[:-1] + post[1:])*dpi)])
        pi_med = float(np.interp(0.50, cdf, pis))
        pi_68 = (float(np.interp(0.15865, cdf, pis)), float(np.interp(0.84135, cdf, pis)))
        pi_95 = (float(np.interp(0.025, cdf, pis)), float(np.interp(0.975, cdf, pis)))
        unm = [r for r in results if r["BF_pm_given_los"] is None]
        nu = len(unm)
        idx = np.arange(0, 1001, 10)
        ps = pis[idx]; pos = post[idx]; pos /= np.trapezoid(pos, ps)
        tw = np.full(len(ps), ps[1] - ps[0]); tw[0] *= 0.5; tw[-1] *= 0.5; tw *= pos
        pmf_u = np.zeros(nu + 1); pmf_0 = None; p_sat_post = np.zeros(nu)
        for ki, pv in enumerate(ps):
            pmf = np.array([1.0])
            for j, r in enumerate(unm):
                pi_i = (pv*r["BF_los"] + (1.0 - pv)*r["P_co_los"]) / max(pv*r["BF_los"] + (1.0 - pv), 1e-300)
                p_sat_post[j] += tw[ki] * pi_i
                nxt = np.zeros(len(pmf) + 1); nxt[:-1] += pmf*(1.0 - pi_i); nxt[1:] += pmf*pi_i; pmf = nxt
            pmf_u += tw[ki] * pmf
            if ki == 0: pmf_0 = pmf.copy()
        ks = np.arange(nu + 1)
        cdf_u = np.cumsum(pmf_u)
        return {
            "log_BF": log_BF, "BF": float(np.exp(min(log_BF, 500))),
            "pi_med": pi_med, "pi_68": pi_68, "pi_95": pi_95,
            "E_null": float(np.sum(ks * pmf_0)), "E_post": float(np.sum(ks * pmf_u)),
            "N_med": int(np.searchsorted(cdf_u, 0.50)),
            "N_68": (int(np.searchsorted(cdf_u, 0.15865)), int(np.searchsorted(cdf_u, 0.84135))),
            "N_95": (int(np.searchsorted(cdf_u, 0.025)), int(np.searchsorted(cdf_u, 0.975))),
            "unm_names": [r["name"] for r in unm], "p_sat_post": p_sat_post,
        }

    # Fiducial table + Conn+12 PM shift comparison
    res_fid = [sat_bf(s, n_s22_14, "Wu26_DR4", 1.5e12, 115.0, 0.0, 36.87, True, n_grid=160) for s in gpoa14]
    res_c12 = [sat_bf(s, n_PS21,   "HST_Sats", 1.5e12, 115.0, 0.0, 36.87, False, n_grid=140) for s in gpoa14]
    print("\n  Fiducial Per-Satellite Exact Bayes-Factor Decomposition & PM Shifts (Savino+22+Wu26 vs Conn+12+HST):")
    print(f"  {'Name':9s} {'z_S22':>6s} {'dv':>6s} {'p_pr':>5s} {'Pco|v':>6s} {'Pctr|v':>6s} {'BFlos':>6s} {'Pco3D':>6s} {'BFpm':>5s} {'mu_co(S22)':>15s} {'|dmu|':>6s}")
    bf_pm_tot = 1.0
    for r, r1 in zip(res_fid, res_c12):
        p3 = f"{r['P_co_3D']:6.3f}" if r["P_co_3D"] is not None else "   ---"
        bp = f"{r['BF_pm_given_los']:5.2f}" if r["BF_pm_given_los"] is not None else "  ---"
        if r["BF_pm_given_los"] is not None: bf_pm_tot *= r["BF_pm_given_los"]
        dmu = float(np.linalg.norm(r["mu_co"] - r1["mu_co"])) if (np.all(np.isfinite(r["mu_co"])) and np.all(np.isfinite(r1["mu_co"]))) else np.nan
        dmu_s = f"{dmu:6.1f}" if np.isfinite(dmu) else "   ---"
        print(f"  {r['name']:9s} {r['z_los']:+6.1f} {r['v_los_rel']:+6.1f} {r['p_pr']:5.3f} {r['P_co_los']:6.3f} {r['P_ctr_los']:6.3f} {r['BF_los']:6.2f} {p3} {bp} ({r['mu_co'][0]:+5.1f},{r['mu_co'][1]:+6.1f}) {dmu_s}")
    assert abs(bf_pm_tot - 7.17) < 0.05
    print(f"  Combined marginal BF_PM|los (3 HST PMs, fixed Savino+22 D) = {bf_pm_tot:.2f} (ln BF = {math.log(bf_pm_tot):.2f})")

    hp_los = hier_post(res_fid, False)
    hp_fid = hier_post(res_fid, True)
    assert abs(hp_fid["pi_med"] - 0.816) < 0.005 and abs(hp_fid["log_BF"] - 6.97) < 0.05
    assert abs(hp_fid["E_null"] - 5.08) < 0.05 and abs(hp_fid["E_post"] - 9.40) < 0.05
    print("\n  Hierarchical Bayesian Posterior (Ibata+13 14-GPoA, Savino+22 + Wu+26):")
    print(f"    LOS only:     ln BF={hp_los['log_BF']:.2f} (BF={hp_los['BF']:.1e}), pi={hp_los['pi_med']:.3f} [{hp_los['pi_68'][0]:.3f},{hp_los['pi_68'][1]:.3f}] (95% [{hp_los['pi_95'][0]:.3f},{hp_los['pi_95'][1]:.3f}])")
    print(f"    LOS + 3 PMs:  ln BF={hp_fid['log_BF']:.2f} (BF={hp_fid['BF']:.1e}), pi={hp_fid['pi_med']:.3f} [{hp_fid['pi_68'][0]:.3f},{hp_fid['pi_68'][1]:.3f}] (95% [{hp_fid['pi_95'][0]:.3f},{hp_fid['pi_95'][1]:.3f}])")
    print(f"    11 Unmeasured GPoA dwarfs: E_null(pi=0) = {hp_fid['E_null']:.2f}/11 | E_post = {hp_fid['E_post']:.2f}/11, med={hp_fid['N_med']}/11, 68%={hp_fid['N_68']}, 95%={hp_fid['N_95']}")

    # Full 12-variant sensitivity table
    print("\n  Sensitivity Grid (12 model variants):")
    configs = [
        ("Fiducial (Wu26, 1.5e12, b=0, s=115)", gpoa14, n_s22_14,  "Wu26_DR4",     1.5e12, 115.0,  0.0, 36.87, True),
        ("Low mass M200=1.0e12, s=100",         gpoa14, n_s22_14,  "Wu26_DR4",     1.0e12, 100.0,  0.0, 36.87, True),
        ("High mass M200=2.0e12, s=130",        gpoa14, n_s22_14,  "Wu26_DR4",     2.0e12, 130.0,  0.0, 36.87, True),
        ("Radial anisotropy beta=+0.3",         gpoa14, n_s22_14,  "Wu26_DR4",     1.5e12, 115.0,  0.3, 36.87, True),
        ("Radial anisotropy beta=+0.5",         gpoa14, n_s22_14,  "Wu26_DR4",     1.5e12, 115.0,  0.5, 36.87, True),
        ("Tangential anisotropy beta=-0.5",     gpoa14, n_s22_14,  "Wu26_DR4",     1.5e12, 115.0, -0.5, 36.87, True),
        ("Tighter cap theta_max=25 deg",        gpoa14, n_s22_14,  "Wu26_DR4",     1.5e12, 115.0,  0.0, 25.00, True),
        ("Wider cap theta_max=45 deg",          gpoa14, n_s22_14,  "Wu26_DR4",     1.5e12, 115.0,  0.0, 45.00, True),
        ("M31 PM = HST+Sats",                   gpoa14, n_s22_14,  "HST_Sats",     1.5e12, 115.0,  0.0, 36.87, True),
        ("M31 PM = Sawala+26 DR4",              gpoa14, n_s22_14,  "Sawala26_DR4", 1.5e12, 115.0,  0.0, 36.87, True),
        ("Conn+12 distances (14 no-XXVII)",     gpoa14, n_PS21,    "HST_Sats",     1.5e12, 115.0,  0.0, 36.87, False),
        ("Savino+22 15 Q>0.5 (incl M32/CasIII)",q50_15, n_s22_q50, "Wu26_DR4",     1.5e12, 115.0,  0.0, 36.87, True),
    ]
    for lbl, slist, nv, pmk, m200, s1d, bet, thm, us22 in configs:
        rr = [sat_bf(s, nv, pmk, m200, s1d, bet, thm, us22, n_grid=120) for s in slist]
        bpm = 1.0
        for r in rr:
            if r["BF_pm_given_los"] is not None: bpm *= r["BF_pm_given_los"]
        hp = hier_post(rr, True)
        nu = len(hp["unm_names"])
        print(f"    {lbl:37s} | BFpm={bpm:5.2f} | lnBF={hp['log_BF']:5.2f} | pi={hp['pi_med']:.3f}[{hp['pi_68'][0]:.2f},{hp['pi_68'][1]:.2f}] | Enull={hp['E_null']:4.2f} | Epost={hp['E_post']:4.2f}/{nu} {hp['N_95']}")

    # Distance+M31-PM-marginalized BFs & Information-Theoretic Astrometric Target Ranking
    print("\n  Distance+M31-PM-Marginalized Target Ranking (11 Unmeasured GPoA Dwarfs):")
    rng = np.random.default_rng(202603)
    N_D = 15000
    cos_cut = np.cos(36.87 * DEG2RAD)
    ma_m0, ema_m, md_m0, emd_m = M31_PMS["Wu26_DR4"]
    rank_rows = []
    bf_pm_marg = 1.0
    for s in gpoa14:
        name, ra, dec, _, Ds0, eDs, vs0, evs = s[:8]
        u_s, eE_s, eN_s = radec_to_gal_basis(ra, dec)
        Dm = rng.normal(M31_INFO["D_S22"], M31_INFO["eD_S22"], N_D)
        Ds = rng.normal(Ds0, eDs, N_D)
        vm_l = rng.normal(M31_INFO["v_los"], M31_INFO["ev_los"], N_D)
        vs_l = rng.normal(vs0, evs, N_D)
        ma_m = rng.normal(ma_m0, ema_m, N_D)
        md_m = rng.normal(md_m0, emd_m, N_D)
        r_rel = Ds[:, None]*u_s - Dm[:, None]*u_m31
        r_mag = np.linalg.norm(r_rel, axis=1)
        th_pr = np.arcsin(np.abs((r_rel / r_mag[:, None]) @ n_s22_14)) * RAD2DEG
        p_pr_m = float(np.mean(p_cond_co(th_pr)))
        vm = vm_l[:, None]*u_m31 + (K_PM*Dm*ma_m/1000.0)[:, None]*eE_m31 + (K_PM*Dm*md_m/1000.0)[:, None]*eN_m31
        v_los = vs_l - (vm @ u_s)
        v_esc = nfw_vesc(r_mag, M200=1.5e12)
        ve = rng.normal(0.0, 115.0, N_D); vn = rng.normal(0.0, 115.0, N_D)
        can = np.abs(v_los) < v_esc
        ok = (v_los**2 + ve**2 + vn**2) < v_esc**2
        for _ in range(15):
            redo = can & (~ok)
            if not np.any(redo): break
            ve[redo] = rng.normal(0.0, 115.0, int(np.sum(redo)))
            vn[redo] = rng.normal(0.0, 115.0, int(np.sum(redo)))
            ok = (v_los**2 + ve**2 + vn**2) < v_esc**2
        V_u = v_los[ok, None]*u_s + ve[ok, None]*eE_s + vn[ok, None]*eN_s
        L_u = np.cross(r_rel[ok], V_u)
        cos_L = (L_u @ n_s22_14) / np.maximum(np.linalg.norm(L_u, axis=1), 1e-12)
        m_co = cos_L >= cos_cut
        P_co_m = float(np.mean(m_co))
        mu_a = ((vm[ok] @ eE_s) + ve[ok]) / (K_PM * Ds[ok]) * 1000.0
        mu_d = ((vm[ok] @ eN_s) + vn[ok]) / (K_PM * Ds[ok]) * 1000.0
        if name in M31_MEASURED_PMS:
            mao, emao, mdo, emdo = M31_MEASURED_PMS[name]
            ll = -0.5*(((mao - mu_a)/emao)**2 + ((mdo - mu_d)/emdo)**2)
            ll -= logsumexp(ll)
            bf_pm_marg *= float(np.sum(np.exp(ll[m_co]))) / P_co_m
            continue

        def mi_kl(sig_mu):
            ga, gd = mu_a[:1200], mu_d[:1200]
            ico = np.where(m_co)[0]
            gac, gdc = mu_a[ico[:min(1200, len(ico))]], mu_d[ico[:min(1200, len(ico))]]
            inv2 = 0.5 / (sig_mu**2)
            def ll2(oa, od):
                d2i = (oa[:, None] - ga[None])**2 + (od[:, None] - gd[None])**2
                d2c = (oa[:, None] - gac[None])**2 + (od[:, None] - gdc[None])**2
                mi = np.min(d2i, axis=1, keepdims=True); mc = np.min(d2c, axis=1, keepdims=True)
                li = -inv2*mi[:,0] + np.log(np.mean(np.exp(-inv2*(d2i - mi)), axis=1))
                lc = -inv2*mc[:,0] + np.log(np.mean(np.exp(-inv2*(d2c - mc)), axis=1))
                return lc, li
            nt = 1200
            ic = rng.integers(0, len(gac), nt); ii = rng.integers(0, len(ga), nt)
            lcc, lic = ll2(gac[ic] + rng.normal(0, sig_mu, nt), gdc[ic] + rng.normal(0, sig_mu, nt))
            lci, lii = ll2(ga[ii]  + rng.normal(0, sig_mu, nt), gd[ii]  + rng.normal(0, sig_mu, nt))
            lmc = np.logaddexp(lcc, lic) - np.log(2.0); lmi = np.logaddexp(lci, lii) - np.log(2.0)
            mi_b = float(0.5*(np.mean(lcc - lmc) + np.mean(lii - lmi))/np.log(2.0))
            return mi_b, float(np.mean(lcc - lic)), float(np.mean(lii - lci))

        mi15, klc15, kli15 = mi_kl(15.0)
        mi05, klc05, kli05 = mi_kl(5.0)
        rank_rows.append((name, P_co_m, P_co_m/p_pr_m, mi15, mi05, klc15, kli15, klc05, kli05))

    rank_rows.sort(key=lambda x: x[3], reverse=True)
    assert abs(bf_pm_marg - 8.54) < 0.25
    print(f"    Distance+M31-PM-marginalized combined BF_PM|los (3 HST PMs) = {bf_pm_marg:.2f} (ln BF = {math.log(bf_pm_marg):.2f})")
    print(f"    {'Rk':>2s} {'Name':9s} {'Pco|v':>6s} {'BFlos':>6s} {'MI_15(b)':>8s} {'MI_05(b)':>8s} {'KLco15':>7s} {'KLis15':>7s} {'KLco05':>7s} {'KLis05':>7s}")
    for rk, x in enumerate(rank_rows, 1):
        print(f"    {rk:2d} {x[0]:9s} {x[1]:6.3f} {x[2]:6.2f} {x[3]:8.3f} {x[4]:8.3f} {x[5]:7.2f} {x[6]:7.2f} {x[7]:7.2f} {x[8]:7.2f}")

    co_only = [x for x in rank_rows if x[0] != "And XIII"]
    top4 = co_only[:4]; bot4 = co_only[-4:]
    mi_top4 = sum(x[3] for x in top4); mi_bot4 = sum(x[3] for x in bot4)
    kl_top4 = sum(x[6] for x in top4); kl_bot4 = sum(x[6] for x in bot4)
    assert rank_rows[0][0] == "And XIII"
    assert [x[0] for x in top4] == ["And XVI", "And IX", "And XXX", "And XXVI"]
    assert mi_top4 / mi_bot4 > 6.5 and kl_top4 / kl_bot4 > 10.0
    print(f"    Top-4 co-rotating ({', '.join(x[0] for x in top4)}): sum MI_15={mi_top4:.3f} bits, sum KLco15={sum(x[5] for x in top4):.2f}, sum KLis15={kl_top4:.2f}")
    print(f"    Bot-4 co-rotating ({', '.join(x[0] for x in bot4)}): sum MI_15={mi_bot4:.3f} bits, sum KLco15={sum(x[5] for x in bot4):.2f}, sum KLis15={kl_bot4:.2f}")
    print(f"    Top-4 / Bot-4 ratio: MI_15={mi_top4/mi_bot4:.1f}x, KLis15={kl_top4/kl_bot4:.1f}x")

    # Exact Inversion-Invariance Theorem check on M31 35-satellite Savino+22 system
    all35 = [s for s in M31_SATS if s[4] is not None]
    pos35 = np.array([s[4]*radec_to_gal_basis(s[1], s[2])[0] - M31_INFO["D_S22"]*u_m31 for s in all35])
    near35 = int(np.sum((pos35 @ u_m31) < 0))
    pos35_inv = np.where(((pos35 @ u_m31) > 0)[:, None], -pos35, pos35)
    SDIRS = fib_sphere(2000)
    p_orig = np.abs(SDIRS @ pos35.T); p_inv = np.abs(SDIRS @ pos35_inv.T)
    assert np.max(np.abs(p_orig - p_inv)) < 1e-12, "Inversion invariance failed!"
    rms_15_orig = float(np.min(np.sqrt(np.mean(np.partition(p_orig, 14, axis=1)[:, :15]**2, axis=1))))
    rms_15_inv  = float(np.min(np.sqrt(np.mean(np.partition(p_inv,  14, axis=1)[:, :15]**2, axis=1))))
    assert abs(rms_15_orig - rms_15_inv) < 1e-12
    print(f"\n  Theorem 3B (M31 Inversion-Invariance of Lopsidedness): {near35}/35 ({100*near35/35:.1f}%) near-side; max |d_orig - d_inv| = {np.max(np.abs(p_orig - p_inv)):.1e}, rms_15 = {rms_15_orig:.3f} kpc (identically invariant!)")

if __name__ == "__main__":
    run_section_1()
    run_section_2()
    run_section_3()
    print(f"\nALL VERIFICATION CHECKS PASSED (elapsed: {time.time() - T_START:.1f}s).")
