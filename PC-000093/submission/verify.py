#!/usr/bin/env python3
"""
Standalone Offline Verification Script for Physics Commons PC-000093 (Revision):
  "Existence of Planet Nine in the Outer Solar System"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Runtime target: ~1-2 minutes (< 4 min).

Reproduces every quantitative result in SOLUTION.md and CHANGES.md:
  Part 1: Two-epoch Izzo-Lambert bound-Keplerian manifold, bilinear retrograde threshold,
          astrometric MC propagation, 67-day IRAS parallax audit, and CORRECTED 3-band
          far-IR blackbody audit using official IRAS FSC v2.0 catalog uncertainties
          (16% at 60 um [fqual=3], 23% at 100 um [fqual=2]) showing blackbody
          compatibility (withdrawing the previous SED incompatibility claim).
  Part 2: Closed-form thermal-optical flux coupling across all 18 exact Fortney et al.
          (2016) Table 1 models (5-20 Me), Russell & White (2025) mini-Neptune models,
          and Phan/Chen limits; DES Y6 polygon inclusion; AND exposure- and CCD-level
          DES Y6 DESTNOSIM recovery-probability simulation using the official DES Y6
          y6a1c griz exposure catalog and active-CCD bitmasks across allowed bound
          orbits and all Belyakov et al. (2022) Table 1 color/albedo models.
  Part 3: Post-2025 ETNO apsidal clustering audit confirming Siraj, Chyba & Tremaine
          (2026, ApJ 1003, 76; arXiv:2604.25990) with complementary two-sample
          nonparametric tests (Kuiper V, Watson U^2), direct replication of SCT26's
          Simple Rayleigh decline (N=21->25), Monte Carlo Look-Elsewhere calibration
          of the SCT25 a_sep-scan, and strictly-stable / 4-sednoid / Leleakuhonua
          sensitivity breakdowns.
  Part 4: 3D double-averaged Gauss-Milankovitch secular dynamics (4.0 Gyr), benchmarked
          against Chen et al. (2025) N-body precession rates, quantifying non-crossing
          vZLK instability under Phan et al.'s retrograde orbit and the post-2025
          two-sided secular vise (2023 KQ14 vs 2017 OF201) on prograde Planet Nine.
"""
import time, zlib, base64, struct
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.integrate import solve_ivp
from scipy.stats import norm, chi2

T_GLOBAL_START = time.time()

# ==============================================================================
# PHYSICAL CONSTANTS (SI 2019 & IAU 2012/2015)
# ==============================================================================
H_P          = 6.62607015e-34
C_L          = 2.99792458e8
K_B          = 1.380649e-23
AU_M         = 1.495978707e11
R_E          = 6.371e6
GM_SI        = 1.32712440018e20
YR_S         = 365.25 * 86400.0
GM_SUN       = GM_SI * (YR_S**2) / (AU_M**3)     # 39.4769264143 AU^3 / Julian yr^2
M_EARTH_MSUN = 3.0034896e-6
JY           = 1e-26
C_AU_DAY     = C_L * 86400.0 / AU_M              # 173.144632674 AU/day

# Solar magnitudes: Willmer (2018, ApJS 236, 47) & DESTNOSIM destnosim/tno/magnitude.py
M_SUN_V  = -26.74                                # Vega V
SOLAR_M  = {'g': -26.52, 'r': -26.96, 'i': -27.05, 'z': -27.07}  # DES AB
M_SUN_R  = SOLAR_M['r']

# Belyakov et al. (2022, arXiv:2203.07642) Table 1 color models (g-r, g-i, g-z)
COLOR_MODELS = {
    'Solar (Fiducial)':   {'r':  0.44, 'i':  0.53, 'z':  0.55},
    'Fortney 40K 0.1CH4': {'r':  0.60, 'i': -0.30, 'z': -0.20},
    'Neptune-like':       {'r': -0.30, 'i': -1.35, 'z': -2.15},
    'Super-Ganymede':     {'r':  0.72, 'i':  0.88, 'z':  0.87},
    'Super-KBO':          {'r':  1.00, 'i':  1.25, 'z':  1.50},
}
DES_TRANSIENT_EFF = 0.95529          # Bernardinelli et al. (2022) & DESTNOSIM population.py
DES_LINKING_EFF   = 3710.0 / 3749.0  # Bernardinelli et al. (2022) Sec II.10.1 (98.96%)

# J2000 equatorial <-> ecliptic obliquity (IAU 2000: 23 deg 26' 21.448")
EPS_J2000 = np.radians(23.4392911111)
R_EQ2ECL = np.array([
    [1.0, 0.0, 0.0],
    [0.0, np.cos(EPS_J2000), np.sin(EPS_J2000)],
    [0.0, -np.sin(EPS_J2000), np.cos(EPS_J2000)],
])

# Four giant planets (IAU/JPL masses in M_sun and semimajor axes in AU)
GIANT_PLANETS = [
    ("Jupiter", 9.547919e-4,  5.2044),
    ("Saturn",  2.858860e-4,  9.5826),
    ("Uranus",  4.366244e-5, 19.2184),
    ("Neptune", 5.151389e-5, 30.1104),
]
C2_GP = sum(m * a**2 for _, m, a in GIANT_PLANETS)
C4_GP = sum(m * a**4 for _, m, a in GIANT_PLANETS)

# Vertical Galactic tide (Heisler & Tremaine 1986; rho_0 = 0.1 M_sun/pc^3)
RHO_GAL = 0.1 / (206264.806247**3)
G_TIDE_Z = 4.0 * np.pi * GM_SUN * RHO_GAL
_ra_g, _dec_g = np.radians(192.85948), np.radians(27.12825)
GNP_ECL = R_EQ2ECL @ np.array([np.cos(_dec_g)*np.cos(_ra_g), np.cos(_dec_g)*np.sin(_ra_g), np.sin(_dec_g)])

# ==============================================================================
# EMBEDDED PUBLISHED DATA (OFFLINE, ZERO NETWORK CALLS)
# ==============================================================================
# 1. Official DES Y6 wide-survey footprint polygon (des-round19-poly.txt, 553 vertices)
DES_ROUND19_POLY = np.array([(23.0, -7.0), (22.0, -7.0), (21.0, -7.0), (20.0, -7.0), (19.0, -7.0), (18.0, -7.0), (17.0, -7.0), (16.0, -7.0), (15.0, -7.0), (14.0, -7.0), (13.0, -7.0), (12.0, -7.0), (11.0, -7.0), (10.0, -7.0), (9.0, -7.0), (8.0, -7.0), (7.0, -7.0), (6.0, -7.0), (5.0, -7.0), (4.0, -7.0), (3.0, -7.0), (2.0, -7.0), (1.0, -7.0), (0.0, -7.0), (0.0, -6.0), (0.0, -5.0), (0.0, -4.0), (0.0, -3.0), (0.0, -2.0), (-1.0, -2.0), (-2.0, -2.0), (-3.0, -2.0), (-4.0, -2.0), (-5.0, -2.0), (-6.0, -2.0), (-7.0, -2.0), (-8.0, -2.0), (-9.0, -2.0), (-10.0, -2.0), (-11.0, -2.0), (-12.0, -2.0), (-13.0, -2.0), (-14.0, -2.0), (-15.0, -2.0), (-16.0, -2.0), (-17.0, -2.0), (-18.0, -2.0), (-19.0, -2.0), (-20.0, -2.0), (-21.0, -2.0), (-22.0, -2.0), (-23.0, -2.0), (-24.0, -2.0), (-25.0, -2.0), (-26.0, -2.0), (-27.0, -2.0), (-28.0, -2.0), (-29.0, -2.0), (-30.0, -2.0), (-31.0, -2.0), (-32.0, -2.0), (-33.0, -2.0), (-34.0, -2.0), (-35.0, -2.0), (-36.0, -2.0), (-37.0, -2.0), (-38.0, -2.0), (-39.0, -2.0), (-40.0, -2.0), (-41.0, -2.0), (-42.0, -2.0), (-43.0, -2.0), (-43.0, -1.0), (-43.0, 0.0), (-43.0, 1.0), (-43.0, 2.0), (-42.0, 2.0), (-41.0, 2.0), (-40.0, 2.0), (-39.0, 2.0), (-38.0, 2.0), (-37.0, 2.0), (-36.0, 2.0), (-35.0, 2.0), (-34.0, 2.0), (-33.0, 2.0), (-32.0, 2.0), (-31.0, 2.0), (-30.0, 2.0), (-29.0, 2.0), (-28.0, 2.0), (-27.0, 2.0), (-26.0, 2.0), (-25.0, 2.0), (-24.0, 2.0), (-23.0, 2.0), (-22.0, 2.0), (-21.0, 2.0), (-20.0, 2.0), (-19.0, 2.0), (-18.0, 2.0), (-17.0, 2.0), (-16.0, 2.0), (-15.0, 2.0), (-14.0, 2.0), (-13.0, 2.0), (-12.0, 2.0), (-11.0, 2.0), (-10.0, 2.0), (-9.0, 2.0), (-8.0, 2.0), (-7.0, 2.0), (-6.0, 2.0), (-5.0, 2.0), (-4.0, 2.0), (-3.0, 2.0), (-2.0, 2.0), (-1.0, 2.0), (0.0, 2.0), (0.0, 2.0), (0.0, 3.0), (0.0, 4.0), (0.0, 5.0), (1.0, 5.0), (2.0, 5.0), (3.0, 5.0), (4.0, 5.0), (5.0, 5.0), (6.0, 5.0), (7.0, 5.0), (8.0, 5.0), (9.0, 5.0), (10.0, 5.0), (11.0, 5.0), (12.0, 5.0), (13.0, 5.0), (14.0, 5.0), (15.0, 5.0), (16.0, 5.0), (17.0, 5.0), (18.0, 5.0), (19.0, 5.0), (20.0, 5.0), (21.0, 5.0), (22.0, 5.0), (23.0, 5.0), (24.0, 5.0), (25.0, 5.0), (26.0, 5.0), (27.0, 5.0), (28.0, 5.0), (29.0, 5.0), (30.0, 5.0), (31.0, 5.0), (32.0, 5.0), (33.0, 5.0), (34.0, 5.0), (35.0, 5.0), (36.0, 5.0), (37.0, 5.0), (38.0, 5.0), (39.0, 5.0), (40.0, 5.0), (41.0, 5.0), (42.0, 5.0), (43.0, 5.0), (44.0, 5.0), (45.0, 5.0), (45.0, 5.0), (45.0, 4.0), (45.0, 3.0), (45.0, 2.0), (45.0, 1.0), (45.0, 0.0), (45.0, -1.0), (45.0, -2.0), (45.0, -3.0), (45.0, -4.0), (45.0, -5.0), (45.0, -6.0), (45.0, -7.0), (45.0, -8.0), (45.0, -9.0), (45.8358, -9.0684), (46.3674, -9.1457), (46.897, -9.2289), (47.4243, -9.3181), (47.9493, -9.4134), (48.4718, -9.5147), (48.9918, -9.6223), (49.5091, -9.736), (50.0236, -9.8559), (50.5353, -9.9822), (51.044, -10.1148), (51.5496, -10.2538), (52.052, -10.3993), (52.5512, -10.5512), (53.0471, -10.7096), (53.5395, -10.8747), (54.0286, -11.0463), (54.514, -11.2246), (54.996, -11.4095), (55.4742, -11.6012), (55.9488, -11.7996), (56.4196, -12.0047), (56.8867, -12.2166), (57.35, -12.4353), (57.8094, -12.6609), (58.2649, -12.8932), (58.7166, -13.1323), (59.1643, -13.3783), (59.6081, -13.631), (60.0479, -13.8906), (60.4838, -14.1569), (60.9157, -14.43), (61.3436, -14.7098), (61.7675, -14.9963), (62.1875, -15.2895), (62.6035, -15.5893), (63.0156, -15.8957), (63.4237, -16.2087), (63.8278, -16.5281), (64.228, -16.8539), (66.0, -18.0), (67.0, -18.0), (68.0, -18.0), (69.0, -18.0), (70.0, -18.0), (71.0, -18.0), (72.0, -18.0), (73.0, -18.0), (74.0, -18.0), (75.0, -18.0), (76.0, -18.0), (77.0, -18.0), (78.0, -18.0), (79.0, -18.0), (80.0, -18.0), (81.0, -18.0), (82.0, -18.0), (83.0, -18.0), (84.0, -18.0), (85.0, -18.0), (86.0, -18.0), (86.6667, -19.0), (87.3333, -20.0), (88.0, -21.0), (88.6667, -22.0), (89.416, -23.1317), (89.6815, -24.3655), (89.9588, -25.5911), (90.2475, -26.8081), (90.547, -28.0162), (90.8569, -29.2149), (91.1764, -30.4038), (91.505, -31.5826), (91.8418, -32.751), (92.1862, -33.9084), (92.5373, -35.0546), (92.8941, -36.1893), (93.2557, -37.312), (93.6209, -38.4225), (93.9886, -39.5204), (94.3576, -40.6054), (94.7264, -41.677), (95.0937, -42.7352), (95.4577, -43.7794), (95.8169, -44.8095), (96.1692, -45.8251), (96.5129, -46.8259), (96.8456, -47.8117), (97.1652, -48.7821), (97.4692, -49.737), (97.7549, -50.676), (98.0195, -51.5988), (98.26, -52.5054), (98.4732, -53.3953), (98.6556, -54.2683), (98.8036, -55.1243), (98.9134, -55.963), (98.9808, -56.7842), (99.0014, -57.5876), (98.9706, -58.3731), (98.8837, -59.1405), (98.7355, -59.8896), (98.5207, -60.6202), (98.2338, -61.3321), (98.0, -61.5), (97.0, -61.5), (96.0, -61.5), (95.0, -61.5), (94.0, -61.5), (93.0, -61.5), (92.0, -61.5), (91.0, -61.5), (90.0, -61.5), (89.0, -61.5), (88.0, -61.5), (87.0, -61.5), (86.0, -61.5), (85.0, -61.5), (84.0, -61.5), (83.0, -62.0), (78.6667, -63.0), (74.3333, -64.0), (69.1922, -65.6271), (68.293, -65.9913), (67.3522, -66.3456), (66.3692, -66.6891), (65.3435, -66.9), (64.275, -66.9), (63.1635, -66.9), (62.0091, -66.9), (60.812, -66.9), (59.5728, -66.9), (58.2923, -66.9), (56.9717, -66.9), (55.6122, -66.9), (54.2156, -66.9), (52.7838, -66.9), (51.3192, -66.9), (49.8245, -66.9), (48.3026, -66.5), (46.7568, -66.5), (45.1906, -66.5), (43.6078, -66.5), (42.0123, -66.5), (40.4083, -66.5), (23.3844, -65.5), (21.9878, -65.5), (20.6283, -65.5), (19.3076, -65.5), (18.0272, -65.5), (16.788, -65.5), (15.5909, -65.5), (14.4365, -65.5), (13.325, -65.5), (12.2564, -65.5), (11.2308, -65.5), (10.2478, -65.5), (9.307, -65.2), (8.4078, -65.2), (7.5495, -65.2), (4.0, -65.0), (3.0, -65.0), (2.0, -65.0), (1.0, -65.0), (0.0, -65.0), (-1.0, -65.0), (-2.0, -65.0), (-3.0, -65.0), (-4.0, -65.0), (-5.0, -65.0), (-6.0, -65.0), (-7.0, -65.0), (-8.0, -65.0), (-9.0, -65.0), (-10.0, -65.0), (-11.0, -65.0), (-12.0, -65.0), (-13.0, -65.0), (-14.0, -65.0), (-15.0, -65.0), (-16.0, -65.0), (-17.0, -65.0), (-18.0, -65.0), (-19.0, -65.0), (-20.0, -65.0), (-21.0, -65.0), (-22.0, -65.0), (-23.0, -65.0), (-24.0, -65.0), (-25.0, -65.0), (-26.0, -65.0), (-27.0, -65.0), (-28.0, -65.0), (-29.0, -65.0), (-30.0, -65.0), (-31.0, -65.0), (-32.0, -65.0), (-33.0, -65.0), (-34.0, -65.0), (-35.0, -65.0), (-36.0, -65.0), (-37.0, -65.0), (-38.0, -65.0), (-39.0, -65.0), (-40.0, -65.0), (-41.0, -65.0), (-42.0, -65.0), (-43.0, -65.0), (-44.0, -65.0), (-45.0, -65.0), (-46.0, -65.0), (-47.0, -65.0), (-48.0, -65.0), (-49.0, -65.0), (-50.0, -65.0), (-51.0, -65.0), (-52.0, -65.0), (-53.0, -65.0), (-54.0, -65.0), (-55.0, -65.0), (-56.0, -65.0), (-57.0, -65.0), (-56.8, -64.0), (-56.6, -63.0), (-56.4, -62.0), (-56.2, -61.0), (-56.0, -60.0), (-60.0, -60.0), (-60.0, -55.2685), (-60.0, -52.4931), (-59.9266, -50.9207), (-58.355, -50.0), (-56.6089, -50.0), (-54.9615, -50.0), (-54.8, -48.0), (-54.7, -47.0), (-54.6, -46.0), (-54.5, -45.0), (-54.4, -44.0), (-54.3, -43.0), (-54.2, -42.0), (-54.1, -41.0), (-54.0, -40.0), (-53.0, -40.0), (-52.0, -40.0), (-51.0, -40.0), (-50.0, -40.0), (-49.0, -40.0), (-48.0, -40.0), (-47.0, -40.0), (-46.0, -40.0), (-45.0, -40.0), (-44.0, -40.0), (-43.0, -40.0), (-42.0, -40.0), (-41.0, -40.0), (-40.0, -40.0), (-39.0, -40.0), (-38.0, -40.0), (-37.0, -40.0), (-36.0, -40.0), (-35.0, -40.0), (-34.0, -40.0), (-33.0, -40.0), (-32.0, -40.0), (-31.0, -40.0), (-30.0, -40.0), (-29.0, -40.0), (-28.0, -40.0), (-27.0, -40.0), (-26.0, -40.0), (-25.0, -40.0), (-24.0, -40.0), (-23.0, -40.0), (-22.0, -40.0), (-21.0, -40.0), (-20.0, -40.0), (-19.0, -40.0), (-18.0, -40.0), (-17.0, -40.0), (-16.0, -40.0), (-15.0, -40.0), (-14.0, -40.0), (-13.0, -40.0), (-12.0, -40.0), (-11.0, -40.0), (-10.0, -40.0), (-9.0, -40.0), (-8.0, -40.0), (-7.0, -40.0), (-6.0, -40.0), (-5.0, -40.0), (-4.0, -40.0), (-3.0, -40.0), (-1.4722, -38.6405), (-1.2752, -38.1281), (-1.0723, -37.6167), (-0.8638, -37.1064), (-0.6497, -36.5972), (-0.4303, -36.0893), (-0.2056, -35.5828), (0.0241, -35.0778), (0.2587, -34.5744), (0.4982, -34.0728), (0.7423, -33.573), (0.9911, -33.0752), (1.2444, -32.5795), (1.5021, -32.086), (1.7641, -31.5949), (2.0304, -31.1062), (2.3008, -30.6201), (2.5753, -30.1368), (2.8539, -29.6563), (3.1365, -29.1788), (3.423, -28.7044), (3.7134, -28.2333), (4.0077, -27.7655), (4.3058, -27.3012), (4.6077, -26.8405), (4.9134, -26.3835), (5.2228, -25.9305), (5.536, -25.4815), (5.8529, -25.0366), (6.1735, -24.5959), (6.4978, -24.1596), (6.8258, -23.7279), (7.1576, -23.3007), (7.493, -22.8784), (7.8321, -22.4608), (8.175, -22.0483), (8.5215, -21.6408), (8.8719, -21.2386), (9.2259, -20.8416), (9.5837, -20.4501), (9.9453, -20.0641), (10.3107, -19.6837), (10.6799, -19.309), (11.0529, -18.9402), (11.4297, -18.5772), (11.8104, -18.2203), (12.195, -17.8694), (12.5834, -17.5247), (12.9758, -17.1861), (13.372, -16.8539), (13.7722, -16.5281), (14.1763, -16.2087), (14.5844, -15.8957), (14.9965, -15.5893), (15.4125, -15.2895), (15.8324, -14.9963), (16.2564, -14.7098), (16.6843, -14.43), (17.1162, -14.1569), (17.5521, -13.8906), (17.9919, -13.631), (18.4357, -13.3783), (18.8834, -13.1323), (19.3351, -12.8932), (19.7906, -12.6609), (20.25, -12.4353), (20.7133, -12.2166), (21.1804, -12.0047), (21.6512, -11.7996), (22.1258, -11.6012), (22.604, -11.4095), (23.086, -11.2246), (23.0, -10.0), (23.0, -9.0), (23.0, -8.0), (23.0, -7.0)], dtype=float)

# 2. Official DES Y6 y6a1c griz exposures & active-CCD masks covering all 3 candidates
# Extracted from official bernardinelli/DESTNOSIM DES Y6 catalogs:
#   y6a1c.exposures.positions.fits (sha256:514dcf72...) & y6a1c.ccdcorners.fits.gz (sha256:45a95d48...)
#   N_exp = 1438 griz exposures (Phan+25 <2.5 deg: 241; Chen+25 <4.8 deg: 1197)
DECAM_EMP_CCD_BOUNDS = [
    ( 1, -0.45925, -0.16211, +0.83032, +0.97765),
    ( 2, -0.14910, +0.14830, +0.83004, +0.97758),
    ( 3, +0.16190, +0.45902, +0.83034, +0.97774),
    ( 4, -0.61461, -0.31746, +0.66608, +0.81364),
    ( 5, -0.30415, -0.00678, +0.66658, +0.81398),
    ( 6, +0.00662, +0.30399, +0.66654, +0.81395),
    ( 7, +0.31717, +0.61432, +0.66608, +0.81365),
    ( 8, -0.76972, -0.47286, +0.50152, +0.64940),
    ( 9, -0.45972, -0.16221, +0.50228, +0.64974),
    (10, -0.14892, +0.14872, +0.50238, +0.64976),
    (11, +0.16198, +0.45939, +0.50212, +0.64982),
    (12, +0.47269, +0.76958, +0.50148, +0.64935),
    (13, -0.92489, -0.62825, +0.33703, +0.48477),
    (14, -0.61520, -0.31796, +0.33762, +0.48540),
    (15, -0.30456, -0.00685, +0.33799, +0.48569),
    (16, +0.00659, +0.30433, +0.33779, +0.48543),
    (17, +0.31766, +0.61485, +0.33752, +0.48550),
    (18, +0.62824, +0.92492, +0.33714, +0.48483),
    (19, -0.92486, -0.62837, +0.17292, +0.32073),
    (20, -0.61532, -0.31805, +0.17301, +0.32080),
    (21, -0.30468, -0.00689, +0.17332, +0.32113),
    (22, +0.00660, +0.30439, +0.17330, +0.32123),
    (23, +0.31800, +0.61523, +0.17306, +0.32099),
    (24, +0.62841, +0.92491, +0.17278, +0.32060),
    (25, -1.08002, -0.78367, +0.00832, +0.15591),
    (26, -0.77030, -0.47352, +0.00854, +0.15627),
    (27, -0.46010, -0.16248, +0.00834, +0.15617),
    (28, -0.14882, +0.14912, +0.00846, +0.15640),
    (29, +0.16230, +0.45995, +0.00831, +0.15616),
    (30, +0.47355, +0.77037, +0.00835, +0.15608),
    (31, +0.78356, +1.07998, +0.00889, +0.15601),
    (32, -1.08016, -0.78379, -0.15615, -0.00846),
    (33, -0.77037, -0.47359, -0.15625, -0.00847),
    (34, -0.46020, -0.16256, -0.15633, -0.00850),
    (35, -0.14911, +0.14881, -0.15637, -0.00850),
    (36, +0.16207, +0.45972, -0.15655, -0.00847),
    (37, +0.47321, +0.76998, -0.15621, -0.00847),
    (38, +0.78345, +1.07981, -0.15609, -0.00856),
    (39, -0.92517, -0.62860, -0.32063, -0.17296),
    (40, -0.61544, -0.31814, -0.32095, -0.17315),
    (41, -0.30466, -0.00680, -0.32094, -0.17317),
    (42, +0.00668, +0.30449, -0.32113, -0.17328),
    (43, +0.31788, +0.61511, -0.32101, -0.17312),
    (44, +0.62832, +0.92482, -0.32073, -0.17296),
    (45, -0.92508, -0.62837, -0.48480, -0.33715),
    (46, -0.61549, -0.31817, -0.48531, -0.33757),
    (47, -0.30456, -0.00687, -0.48564, -0.33785),
    (48, +0.00636, +0.30406, -0.48569, -0.33788),
    (49, +0.31771, +0.61495, -0.48540, -0.33758),
    (50, +0.62814, +0.92475, -0.48491, -0.33713),
    (51, -0.76981, -0.47292, -0.64947, -0.50163),
    (52, -0.45976, -0.16230, -0.64968, -0.50206),
    (53, -0.14881, +0.14882, -0.64966, -0.50229),
    (54, +0.16205, +0.45952, -0.64983, -0.50227),
    (55, +0.47269, +0.76959, -0.64940, -0.50164),
    (56, -0.61454, -0.31744, -0.81363, -0.66600),
    (57, -0.30436, -0.00696, -0.81373, -0.66645),
    (58, +0.00656, +0.30392, -0.81389, -0.66642),
    (59, +0.31718, +0.61423, -0.81360, -0.66594),
    (60, -0.45916, -0.16208, -0.97775, -0.83028),
    (61, +0.00000, +0.00000, +0.00000, +0.00000),
    (62, +0.16194, +0.45909, -0.97766, -0.83043),
]
DES_Y6_EXPOSURES_B85 = (
    'c-mB*cU%<7^Y?cbGqMvFMNttHL;+C{6+{Wef?`HJc3}ddf;pjL&Ji<a1p{Wx+0!#zuQ`V^o$<^$pW%#8^?iTWy$}DsU!Urpp6=?Z'
    '>Yk;9(G|XKZR~Iij0Hotv@Pc1Re%2Puh#t{uJC?aV@J^7STO#rRS~N*WNvSUIvuT!_=5|;^g=lxU1BKhm;iec8al!qh^i@X<ZTQ+'
    '_i=}ceWM(5-Xbs@O*`wRRrwFCLzL4e%5fBtF-sp}=577$?GEvWnmL4hOTbi1eIhMjsJd1LPOXY_9HywcIzZaXkYTk8bn4&4@yp6('
    ';4;<bX9@KE54|{B8n%sT?wGlH85oOd{l%xO8;v@c;c+Lcqg>%KFhr%zH@9L2&qtZy{qi`+<6riIVVhP=n#fca^)eu?jB~6^M)arV'
    'BQ9VlIJY!Rnj7s%u_1b|Jr#kW&iGu_4mWfB(H_w&?Y1z4qk|>k)(CLS@3RjK?X*y714GR}6^B)en>w2HMO2_&7n)Z&_w8RKgzhT|'
    'B~kTc{8@aJdVL{*b^f2<N<t|_`4i59@w!@7s>@Kzi{E2=PET-jTy!1`32FTVFNQ|_T^ugtH+7WHLu5}o?Iu_KzqZ_hJ`{)7h|VE0'
    'YP!Rm!BkiNDGou{!*TiN!BksaDlKJ5I8YLLjs!>eVnm?!m##AOS59fThy#^B_97VGYW`v*dt{}73F_cmP8x?OM$Z&4F!aJ+2A<)_'
    'Uzvuehu&SN!VJ#5Q4}VIH*)Npb{$;a+kX{zGF1541-ktb?|3#HQNxt((s715__)E~PKk~`W+F1B^p~zMG;NUwRL^SSD4KsA44!Fu'
    '<}M6PK{TXq6UQDzMvFdK=)h3rt!D6O66+Wec@tc^rrZ)g_^^?G-~kTo#=C}yI;Zp%PgEUv?){*K=Z4n$v92ui?%%?Z-UQK<l<6X$'
    '8^W4$@IEQVK}I|Qm!Y;smZPk#k1noIxT~?_!IWp<^4$K&sq^D-9)>T7b}X8T=x_TtiLXjuMC<28J1XY90@E|)v9zC|Zzfmxvc0k6'
    'JVmm4MY_e%z$)&b;;NiD`4zYvN?9WEw;X~iWx{G)l|z4kalbyze6H&E|3la4B0@B1*bgvuP(gaeP|S?d&}n|OBX~HfmgtMk(-@kI'
    '%Y0`+oa1G<G0r$ic_6o`@*f&m*&TcjHgnh_5bah*J0agQrQzA==8i>?MdA!g^uy-nXz;+fgRj5V8hXAo%t7=4k?DzY0Y~FMRX%!v'
    'Iq2Ea8WxE&8ucZDjiD*01h{8y=-7+M@JL@_Zp4svMp3BwON^stMA10Ip0tYQIEF+-O%Y8*ge&EtxgSHHrx%6Jh#n&{ZC5r*4;Tua'
    'RumSujdAP<E)nOl&HhnZ%aCK12i)w}#IdptqK)<_`8Y!*vGeEAef^+lk$t1QlA+);0vtrQY!5>;)xOtBb^20K_@jO!N9npH;!N|E'
    '(b9ZA^6Sh{Bq7#u6p^8;zE>E|hWG1R7ifsH_eMQLSM?D>eWsG%xxiRNb?cXiGybEU6NWK#3soNw%|K+zRa`9mxt3!$YT<%?hRASS'
    'KVc5wk9@f(BqFkgqd^zFoXF9Y4QBX=J^VpYNxh?RiuLgLdNWjP9P3Dlz_wN@Y4QxF%Dn9X{jeLo8(>?ewDrO@rb@lz0X3529VZbP'
    'JLyKDF;o4Hs`rShMWVq+%5TynhGxf@pe|1AsbQt!To&4c<RuKXN-F~)=)M})MbtJ$kv1`OX{HAp7|_H~5G2Q$ZYkZR3cmlLrt8bW'
    '30sWASQF7j<)&1cq3!!i!d!IbVYMyzmQzYgJD9;V+#L+)duLJfYf4SY&QQ-T66CLM=@=V=Xl9B<@?xmy`R}orQxhDutGLIxT(k-9'
    'Ef|{b<qnT}MLCLAMKr)ZTOQ75?-d!wp(>rCWcxDt07L7pevkb$CBcyxST@eoNR5)#F?0e|2PP*t3K1F2dYmwbp&Okg*uS==<4_Qy'
    'WbK+znxY>R^~;oC@Vb_c_O;NUJ9>Z=hDuzM;RLp|kD~g@Bl##ZcprDzS3RN}{c0nMQOd}h8OpBU2DLI19h(9x#2GrI*~~@%4~_Ic'
    'jwmf7(NQ9(LY(oHwp+OW-`wz@hG-V<4jmAg@|E%OcxG_=+On`btA%4fB12@_5wpn9-NLdkre6z(M@=-?Quh%~u*nv@u`HZIRTd&s'
    'q#BN~&3|Y}`!W!SGwMZ9#W-V(x<*nM+K;i#OWcX7`BaWGY)|Wko9}<9!de$tjm}{-BI8@_i(ugs;Isf5dVrWJh<fQ^LJ~s@H<W`p'
    '?P44OerWLTwCd(L3<Yj12hr%G#v?MirFolwFl6c;0_%S*AS0><#JMEeBP9cyqQBG)2gqMYBws{L?5m~K3_WcU4p*)fk_bOU&Fycb'
    'Z_Hp>_h_*HRzS{BWVN@EJ~A}tcs!h1w2-u~hA7ScRg7Q;d(4Q3&+T)_JBr%a$4Y1UXk7aqyAG$Q#XU66*h=pz)MDu5RT;M9w8=tb'
    'kkjl!Z9Z)}Nze>eN)L}ZafTjgJ<JoU{5RQZJ_?5+6%$B>T_nyWETyD)#_K;-uL6INmsckNh3Dd2zS_FW4J)&iBKts-yWylCMI-IM'
    'NpDzN6{q>bFBKC>0Y&-tof7Y1x0l|q+Ll6IQuK@chcuEs^1(8}P*h1F71tqB?2Dv(O!a(i7#x|~m1I!V+qTZaokNE#f4H!qE16A^'
    'ZV!=8a^G7#81`KqOm0)OKl!I+G;6E%@-S%Yl}LVHkEkH|uw@pTy&;>!pm4-05)yEcPV5inBh26nk7%g2vw*ZmWN=A~79xE9L$Nob'
    'VbA?MGL5Rd^%+7#rdnA8Alo{Z>_KEIrkSLg43*vy4TINCA>{(mV5zkFLK;Jp|L_7wKmyrc`&yjQS1TjVWhmM$9Ohq4B1ZzQ$GOzD'
    '|08o}-pDf?mNd;G0fC4t_KWf^hTd$5f>EV9kQ9n;*?inD^BBNC9Cm0qq+RXnai*84hh+!fQ(F0hqx5((mZE;jP^lk#<oze3;A6~a'
    'vWueHN`}0ZsS>k1;jMQfnHPLJ&gEP3H<>So&l$dOV0tV$Oi`Rom-z(nT<-;BX(o9~k)N%F+@GPzUjv|jatP_T@ot>4z7{OX%wWGR'
    'p-}gIT~dD2-8j>FMUZClwfrRj{5pk@3+wO287^q;1wJ=6{u2N#5&b}9Dy@Xd+}k`Z9}M?ChLgYz_u`C4)j482hB___gO(AA*bPJ{'
    ')dRvSHX6U1!{OfTBr*e$NmM{~XPxg_FB0l!rI7tpby$rPe_;l{R|to<ZL>(ZO{jXF+C-knkh(bv&X?~%;wgHPx<YQwQ026ESZd26'
    'rp<`*Q(fi3tQ-37XmH;?h190#RO&7{nRR2@;7HigV=>Vvnvq&p<_oq+l?d4XV+FY#{2<OWC^f-ypP|2}#>1hM9O70B(Jq`DW@hl}'
    '@0DQou_Q9K;6a>Wuxge%^UZgHKkUT`unm#%v2sxy=gl_XTY=!}mq2b))o!(noWeT4cxVW$oEl3?FGm%qo>Dk7SPAE0fy;O@x)4=$'
    ')D)>4L#`b|VRWZt;<g^qH)Wy3=b_i&Xn4>unUwZ@7-yKMz7cr<bGm#2yk3||UQ?8#xru#Q53?_LfuVW=@vQMM&U7L5wp5Qj@)%bi'
    'Sp6WJG)83b)4|Ncp3xos;Khr&q(36#9MxTHz@Dpeo<B@jQ=Jr0m6u*l*v}kn_|rgGwaJg1rK&+{52qlo^&)@BEv!!b1F#$4QyWNa'
    'neX)&?+?M16G=Nnm=vEi^Ub%{%|H-qB#<$PjBC~LLK0JDql4{vKb&l)s?qv)v%uQYI)uWBmvzZas)|)xivjGB>*j}ne^s3GfvCEt'
    'hDuLZTPtzn5U{Noh>Us43h6d8NS1~{{=BXvJ_uE>w2lJbMhC5ng0Dq8kba1aPn5ROG49L<MT3a%YZ)TbmXt4Y3{#b}Mne7{gUMNH'
    'aJbe+c*HlvIniLanN7Y>)!Nk0l9j1?9gl*7Mx%*;O>C>0>MiYHo!{w^04Yl{NirhSveb)G8k+#CCpCc`mj;vjR8>@KFK%J4^7Ehs'
    'Xm)HiX%vjA9jTM$pWHdrDF+oZlF6>Mh_aL#ay;usN^egn^hqT55E&<_uf>`SwJ+@hiI2ibx59rXK!(7R$NQub>_3`B<`vS}i$VKc'
    'hPL4P`Wp=%Mr7)%1WT>ib4_aI2j|k0$vbLrjry0!BiJwdyup59FsZx_4W{Wc%=>v>8RQ4;Z)B6^h>SzjSg93L9q!=|Q}9&|rm9)`'
    '0`p@YeVq-2%gZv!DymwqR+91<+Fm*s+Nvq!B2|si>j_={hYtR%bp$8doXlimSdXfS>R6E{s!f)JK{`HH5F%4kB~12Z1GWB1I0WIU'
    'OhIHQqkj}~nQ8>?=6x{+xKCC6l)=&>hCY@HhY7J+MBIRFjaLVVJP6!lih#zG$C4;SrbNXi6YgzRg~6=i<4Jc!hG*JZA(nL`v06BM'
    'P;<xvYA{$O(m1Btp+th>H;o*ns>=E?F_@uhFQZ`XkX-VfsuI-xPEpEUDFQ|wolU$qVmIQI2+MYcYJQD{`6b7bmK1>^$R8LQ_&gA{'
    'FZUxmmp+O!l+=$1N7$>hB6_vTkK9FMDxuz$5}4|ICtpaO6idWqsA{9P6^b#`=}sUluAD#`Au_#H%8UIf{fF`<`os1LiKIIs<036y'
    '$l}?}@DO-0A(kwn2BUO$u_Hr6p9H|;BT3{aMY(zlp&CQwg<yzHP9c9&gPB@^z&FH+okC%#mQ1`0up3VmO*+j`;ouNR|B+5wAi~_-'
    'LpaB0?}b3{n3qWgQ&qUyUb@ay1vodF&gx3mAToB-MhI&d@?7c<C6`qvu`3bnQ!9&0n5(ou^M;B^DWo?=qW0Bk0vu@W2iNV%Bp;D!'
    'xzgCFu<(1lFZg{;CnpdY7V1&v4A#S=z5U_Nw65d>H8?>l6!@zwe<c9AL}U@4RjB$+j}&h5+@Wqcu%;%H7ZmN*1d*qKbKHDDz7kGG'
    'tj2EKNXe1!Ff`_RG#tH~M+U8V9A`MI<cMiJO0h)1wZpTCe<7k+b%V&a?3#KcjP{*|JM7~))2bA!MPQE{V+@987Y7s9b%=hZERf@w'
    '>Kv}G+A&!q0+FGZ`j@nrp=}qvV5>jQDE}vMF0XAlau_psr-Lt4!;QWhB2%5zHWpr4x`si;4Rm_*DGExxFBfO3W-}^*1=sRniYBEd'
    '%K1#yY^@hG$j8tTk+HQpOXS6w_K&<FASH!Vs{SO-a9Han>|+QX1;Af8MVlis&Q{~a5Qf&^Hrm-IfefOms`@Y?kj;&eWie0rE1axC'
    'Wcr*MCtqZ$m+09VKCDYFQdMI;MeM`SGxUdLG4c6HRZSFKs?N(Ss4A`}lb{-?>Z5NKlGyvo925ezj2(y_k@1#VMii^?jUyaR9ZDkO'
    'DRR-a2nU(LDo?{9rfLG&hR9Syag}+L;vEtR>v1$90<f(OdX|~5FZ=s&a9f;7G7*`Qlml{ChI(9%g~qeHk~vg0S2qY%ST_nT#X<}s'
    'g2=c+RV6Fy{1ilAap}FH26v|}kw-IRoZJLD;Eehahz395`r_et3rvcm<}D=W*Q4ss)Rl4xhEjba;2+aUa^CM{oJ)1Pw<Ph6{*Esw'
    'kMc-xwU==wCDqeu_Ij)e05fLUDk7KFwpA9sar{~s2nz1zIaF0M^|jodsc!WNf#ySV$u6pTWBWt)U}%pq0)F7eVem)vkL`vO$IyKY'
    'MLzwRO`1?t%pN22fm(&J=wgg*2K-O8O!j6f0Y~HI&A}wMI-(J_Tsf45BG+TRU@`6vPgcB&Gb&n|z$2o`e^-S^gK|lkm9OGlw%Scj'
    'p-4hWKj>39g#aR>MXM(EWT+UTH<)tvMr692I^4qjVfzCCV8^X3pBmhO2G_H0*bW53hACswv!THXS|_n1d#*kGL*R1MX!41w7TSkN'
    'Jg=;j9ty{BG<;W~>Q8l^@Sdp}w-1H6*Rx3yB2%0)O8TA6jX!XBTTUHI@~CREI#=An4EB$YgaelclVgZnj@TDU)!1m9K{WBoVDdLL'
    'Sg2Sf3qv#KM#C#?%V#wjY_C-nzq4*kyb=q3i@K7Qh+H1ow@K-&8^3ubz}tdM;<E--r!ftj$ws5q(I#-%e;PS~$R*dlM*7Sh(Zv90'
    '9i2tWE`1Yctf@vw6L?6R778;jXA>(T!xeRb_>=DrT0DG-&mu#;-^LltY2};>TsPEsScPaUBI66qTbNtLc@bUzb1=Dr$Rw)|rP}O~'
    'cTA55Z_Mb^e9&NyzDd~041OBm1tX@9B}XW#q%RUKF@xRrdPAQZgULHY#{24hVGuLu8sG<yZfBFqRZ!JRvx<ZHM&HdJV)MI_=7>xS'
    'QcGK`JpY>H4bO0(h9JU`C&DUb@O3diXtiz%DWnF+>g@#{N7ZfN52>ZblPgp;3g`SMUW5HD5aMud6sd};Oud<q$~r&pXHC#>G(r#='
    'k7%dNvze;ui75CddNfI=suTJs^Ijf(l?;cYXOhSnin{4N1YY`hTo?t{OLZXad=Wj=YKWg$TamuF>$T4zV<?)U4VFgmx4b3{MmL^I'
    'wjeSEDUq_s6YytI&~JDyxlK`3rG;|>{yYl456dMz{m@_r8mz!j?L$pqXTUU)kH~mby(KN<Wida1J_&Qlaf*s-`<#|}>B_#a6IZ2I'
    '<@XqVs}sf6{Osm^O$e(#jkKtOsJ04H1TQ*O0~iuNm-O^Sv{LgEc+KG$hCOd^lbW>n?>K{`rwe>E>OKvC?YNEZL}c<*o=QBBo`n(7'
    'Ow9G}Au<-K<wRPXdHw0%bjj)q!(BQMVF{{yQWwj28A`(#;MCb9vKWzZl^Q7V65LnJ%~u8_kdufEGqt(GY1WOln1DyTs!M#ABI>M_'
    'mtM2AoZZO}K0L2W+8{CwNqr@4WhiTC2qaIAC7UTqN||YKW$&xQFO@(?f9Spp4Juk&(UYIuVD7MK(pb`zqP<#Of#<O0_6I^Mbd`e;'
    'nXadvm-#?VYv~W$FrHsURjsvmB43ra_65K{xL_|LGJaPk$T>Vb$O-`!U*%7VTC2N-P7LkL4uN^aI*_0OZ0kTu2TL8+R;${P@B%mb'
    'REqAWtdpnmDLOD3d@w_th{(8AX(<ii;rF|6sEaYcE<}br^^7!-N6Y9%@1isJT#l%_wm{?=M?3du@ZDKJ9<D%xYn4<fgyni2GX0>^'
    '<GRFJ;bWZ3c>85>5gU2(uqIqp7n2&55xucjl+H7Bv6Vl(Ei#^DQS{c{L#oSON{d?la3XpxSw_(w`zDEJh|T}530JC2BTp#0VZS2%'
    '#yUR@ccRr7vq@QRM0@T1q%iJaasQGUjV5u3OhuHjQcH#|^bLV;19M3qiux;>{5P+r>S%Dy6tWnR@v(YF<U3I*MD_=H<RnEe)fkb7'
    'sh`({!GhSi<P##pVl6@Bb?i|XnZG_VoA~*lDo*Po_F||{{cvb7cOhwu$aF+GC~2&%gn^L|q%S6;5E)wPZsKG1Qubl66lz>aHd2F&'
    'wY!1~GkCpBG_2TGKyFZjYn0AX5JNwAL_=|WF4rokO4D8m+}kKen!vrP(?|nE2CE(-T;nIIh*n_cn~BJDUYRX%kKKKJ7(9xZOUhLE'
    '8t1avuFAahF$9z1DHy=SQDn0hI3?iyLnEPhrxenUqEvf^bcvx1+$&dL#!;u@S2_VMNc^R2>+K0P??e*5@N1l@q}pAo#M-LXz!T2T'
    '#|RdY%Z-$qW?mRiK{RP0MzB=1Rrx9MJf+mv@^GQpc#^mXRSx@Zkyl`b4e^2=7z7SPWLl;Sk=im<g9F~s7lYeXR8=?Sr;x+Yq?&#('
    '<7zg!Kvi9pMA^vDVsx-i+b5HsRQ13vi$>PgQ;%Rc_As2(%tLg=zDc~rtB#m}pFsDu6On0iN^J{IREsPNgGM+S_o(Vka$|QpTVKf^'
    '!{OPIOfn-M(d*<^mcz_o-}Qlzjq~t#it=n7Es4zFaE#ePFsgh>(aq#o_e_Q|aL(6wm`9o{#%_3|E|>iniufK2;l;<31BhJ8*?L)S'
    'u}rF5g#=i+ER&R6f+)ehOy)Jcu}u=-6b^4aM5fcJ<K-&MpjZQ7g>^3JNL9bvuS+~B{)B1!P&I`px!*AHNlmx#&A0LfFPOL}lT1Qn'
    'c%WVpzp$0k=AbwDT^LMuQq`{1da{kbl&b-d9GOKPP_!-eyL_H!zU?ES5qg`o3%<n}&#Pr6p6iY2;RzY#5=qZ;-{TCP`eK3SUsW;l'
    'y*)9OEJkG9tyu+Lt6cTL1MF9_NsaQ~<4jRXh*LL~POAiyqq0acBEuX#+04(EzoExg@VTZUGOpHg1%7=0Cff_f;208$qP05$ud}6A'
    '^o4^BN0V2yty8J{WFEB7!kBHO?=(`;^E<s^vc}Bo*adH@LWRM(BoUEunU*E+Vs+lzsxTQ*HX>7D>J#}DLk|M|L5iD8R#1Z;dM&Xj'
    'Lp4?eK>zs*$vJAUf|e@H<2&r~0C<FH;5TZpF}_NtbJ%+|AwL~AjtXe-v}Trg@_16feHqiGDHXrRxm2_Fm+CN8+3nF_#@YKTMLzad'
    'GLK-F$0dM@QRPF5qV3rdFjdiO(NF`Od9zB0n%d7vJajBMI061RJev%n=okALsRmR1)~*s9NXa4Z7JR2JWrNs|p%QDopb5S&?}dnZ'
    'Duq%ML+NV+;dku3n1`cLRexvZ=*_#DFbf@QBSfbA%0-DMkI}gFJkeu!Lu9zE=LpRiI<_(lV$prgrv{7YRx>}l>4xc2{quv#5sHRu'
    '?F4>kvNt{fOc>j=%149q_1^@3!^AZq0h%BhhRFDr)=%J3%H#o&P%LdR*+9`TZKaUU)|ZB3*ztZI`4f@prV=By=eYwW`{(g37h8;N'
    'oz(v{^J7zKNCFha+`JAV<0qVKb-C}YQx2M`$z<rfpK(T;e$UKfwkhGB(0*oDatV=PhHeme^&s}M2kiMHn;7S#Do777^E%s^f6BvX'
    'j5j7CGHllE=1L41zm$i|h;|?{4O91uykuH{@!>>#%Xg{4cKRi^vJBmx><zg-(};Nisy?XA#Y?P*T8tO0Iy9R^A~F={!-OJyH^1Wx'
    'weIGTITU%OWttcAB7BfPe8+8+ATn;z_qqi#)iy*&5WS>r9af3RUCM5pQ7^Eq@(a;mNLp*Ni6I}%0&3%Ko`A@BS~r<ru(lp)q40L)'
    '6w(iosjhZMT*6eL{X)Pmax_^=4c1E|ZY$Yaj{X)4(_F@ra}@PWYh*6LR0E&XglG1}#AOk-^{4J(=BF?<)KDmTFOSqlWT=(4$joDa'
    'U4>y#3WFt$s$S{W-1u6)+ARd4wil4eh)f|`b@5kbuy54}==Ea-*-Z`JNt<itX91Z_!a=-HNFGpw-O`S^@c^bsVmRzLUr3}pG}uhL'
    'A(Urr8UFHxrP#xAO$=6Jwl+xMA=ZkO0k8lAvtUGqSiPaRj-j*%HQ^vGhj>IL7bRBaC#sWX2SOFYN}^JO9kgZQ8>ZUO9fud6D~lRz'
    'sV@|k^D~Y<AuuRAm*h|sp>GlSNpT~L56fUTmQvJCuO?LF2Ws`gq1v2<WEXAg7j22iNB-)TFjzEn6**0NSYCNA@dDR39F2iE8uzHd'
    '*7|v;#OD((*tN44k{Zp>;0*Psc$XQJFjz`LZ}WZvB3G@RQ#JKNp%?tRFq4#;hz37uUZTW<+d(1F*VutnMPy1)s>`#P!Aj=>VJy1J'
    '2&yWsr-}S>*NfF*kb`Ztrm7ao4w-xGs|N$1YHAKyPE{|p<-%3Ae-%SywdasMRHZ37@=%5@y{`%-`sb2!RMk{JAh`0v-6s#oJ)2F='
    'oJ2HScNcg`rwe+U#xuH-2Z)SIwRukYavxmgJ#gtopTf3+R2PX)wvspjrhi{Sd`_dmZfT)re#~98M+gkrT0rU}GG5lJn|X0&Q11{p'
    'HXxU@q-eeV#*JSv=rc3{W|G;Y3pHp<>u=`Wc(*wW)(=}n7EyFh-)ZKT@p|BbonLf3nb*u{HC{qzKAovN48gGB%wVz^k)g4^K;Tv4'
    '2<&_?&fepQFkSj0^K7(gZYB8CD2w<{GFn~k+x+F0tSw`l7koM~n~W%FvbyxO-IUug)b~jM96OOjHc&L&)>q;cPIE>mOnX_EI4Ejj'
    'dnNO2^zVN>;13Lz-c!`ewpHe}uO?RlpfAR3uB8yov}MYZ8Jdd8{-kf|#D}8wwny?8HUXaDKz$vtiX3+Rw})?J?rqZU`a&*x03{Jo'
    'c1jhIw{_z8N>KYy5}B8SsD*8fWgJ6W_65SWoU!EcWJGsu*JZxzMdf(Ih#J#~-nfX>rI<ZO-pN##2YSH~R1KPh=#G8AIF|3Q#r<H`'
    '>M3M3MeFTjB))$w3iN}a*RshziZ0mwooYmLKLx<9Rw3jPMKSg*(qFu=fTQtfS}ZA-gQ&DUTIQ~@%h^DvpO;B$<^0=2Ukg93ik(pj'
    'LU4HVj}^5V19UGlUk>eN#6urkdXGvJvl@Tb9tq1>$utUM?0e5AkU{0a>hjZe*6BiH*Kz*PV9{_goua<B2Qm+_9{LAED5_Rb)Zd;V'
    'SK#UGxiFZtvmse_Io|40!dBkGv$hY}kr3arCmD4G(IxwGk>5Z3R16@gmPS@lWV6?j_{E7<fu686Z#Z$WCt6+RCLgl|F@ry*1GvO5'
    'CFQO)wVIZt?30t3!Cun<23nVrar2v7U1IHpatH3`Peg)yhczVcf5;*~WawrCe>e_HNy|$utr$9n%QqO>+9?w9UNk3vQB=gfRCZzA'
    '7#bZ6!n5Y&6GcaCcKI5cy`#c{;dRHJ#C#di6Wc!$zv>2mhQYxl!-+3NCv1H!{OGyH%t*NOVgiYzsI>jI)PSkp1_OAbstrXSY$gjo'
    '<ht>>3G{zCfpn#)qP>pO4X)&dp3r007;@Co+UhdZ-cI_?FaGWKhSN_bkXwjMqEbwL&ArWNf2c8kIC)RebY-Fx&J3PHl!~a7duyxl'
    'uKG-P$4~bCf}zdR3B(7HX`Zq`;>W=&ss%%rXA?+$sye6M6qoWm1y#dP)e?~*ReL1z;MQ_249+hYPBN%!oLWcVN%5(xVc<7!I2lIU'
    'x|~{4<_WkmJrXj};4F$ND!pYlo~R;<#%`>o1}CbUM4mi;4Fc$j&-FV+o75r__q{_ASrA>N2JfZLk;^fI>W3z<7u$MCRp-@{BEMQ6'
    '^RWpe;qVqIgQ}WJ7nz?)Wkh<yOnfQLXCn$xD$0DjS+&m_g3w?`M8@CM(M}nn5mCb931kQ&!xycA01PFK@`r1=!$~ehFSM-!zx7cM'
    'A9*2mqmZIx-B;jIr466Ueb#VtkRs5liM-%n3!f_s+qy#0OueJPs|WRKc|uIVaPmE=jn()}D=JK8s!cJT5U_s?v9xJpHEhDYvMf_|'
    'LI>*=G@ryE!p*mn^e0ofA^ILTpV$x?o9o-m{7RTN2JOcX^`r*x>4Tjvx>U&UhZCh|knz-@ry4BtTRM{vwRf9A@~FWgdZ^&Tk3SH('
    'nP-q~)L@oA&)k5agB63p8{0ZT4Q^5POZ=F7Nrhmzh@Jn78XTp)5cnB=7NS`J^T|hQa2#eg{3_|lyJ7GO+j47*s=-<rk$;g<5z$`k'
    'ye}eCcjdFwL1F2?!eAYCJ`#~(r{2oxsO9esk#GjvN}>kmYYT-~o_}qOgsX_UP=jGg6Pahe|E!OMJvHW&5!7Ik{#NM4@1<zydtGOc'
    'dDP%EZN9)=r43PS?BND#FjLteujbbh5RE|9A!=}#-d4EH46bkF2^V&cAq{fdT8$^Qvu1u!SiYe@OpRMg9EdPqekayvJ^UlmA9B$5'
    'UZbiC`d;%XURp%-K6WX2g~)JG-({}D3k$`AA+G%zQgjv?Jfzf-_>FPj62VY5Z4If2$XHshBBZk(zAP3D{)j>m86N0^oZ4FYAPjC`'
    'TZvTlRhuaAI(D-MH1SzV(r8;Rl>Op-hBhD)u=Cl};AQ=ynO9Rs9gBnz?BP_ZlGJY^FQ$z_^clOcg0|IA?_lPi3^YXa5YZlLuuwM('
    '{FtB-Zf&=*t@Bj%S_=}E^4tMYG3?=Es=BJLGtXr^(V4<X7*l;dnR>P@ZlgAv+=i!|9_W@4t)OUmvgpp8UY{UOsIhc7`HiAXTc*^M'
    'm*8G|!<Y1)r0h9FACga4hVn>nsXvUXrja0u47R71>I{wi)gR_;X-KRTJxSgu^8=cb<$Pe!%jP7NqN~X{mI+MtrAaWvX9tlSiq_hq'
    '<Wuaq_Ida~-2LXHd$D#_mumKsavD?Z?dAy~UK;6K9MN?9aHsfiOu9d;FE)c1&4}`BADnV?+ZcaP<_;(2DC%JgmNFO$dKd;>|LH_#'
    'Q}mC`RqoB_#^gw7QD*>IN6|Ce1<}NVit+#zzH}mlqK~$wl9^xpYZVMP_O&CC0-~k1sTO|98HFBT{x~a168`PsAc<dE8&Wh87T=mo'
    '+(blMZ71bZtQ$3A0Fr+jLw=DE9kS&)9daF7773w$P9}pX`pZ^Cmiep15Nqf1;UrE-Mz^f2mm2YURCyox^1L}wDAJS#;tqzk;;US{'
    'wIRu($g2Dl|KMMmU_|s8Bce$ZwNxHUd^uD)9|je-H6%+Z3RGOB77UHY5GxQTz%Gg!Dx1V~_Q(@T0F(&SNV16NdFnE0B5SLv0&t?l'
    '4DuHum#6lNBHtY%dU(PjAB`MnfvR6qhs(S;(|wyKv>IzArk1D*vE7z=_}#jd4_r<NBjqV-X8R!jU~P37<_YCKb|T*>YHdH_bpBNs'
    '9t@YRP9_Ph5VgeUE0d{~qa!NBfK#KWjy+Ru%fE%e8C4g<)czC|weOW{@s(236U-RttvB1OhEqzo$UlZU<>>>{A2%m`TiP($*VYUE'
    'Ow|U_n+G`Zh%jG{7e@0epqD53RnbVz({`)zgW5^t7xK-$J>e1#logTTzSiC;a?mhLjl{6$!?YBu!J1ah?Kyj{lp&GON$W{mr>9s='
    'o7GVwznGLcI1;*~_9Rsh8UN7hx$$Jgj4FrHlSCjgWTs7W<EeCsQUJ@mHPVWz&g(tg_yp)z5}+^kFq5jH(<YdCfolN9*gdhWtTU)8'
    ')O3MYU}ho$wI`W`$h1m1E%61r1CfNCUy8^e=!->ulJ)DQFgSzV*hN))l-5oc*N-5|#xXoi+Zv(;h$hyJ;fRK!x4BOZ`spJ?{u$bf'
    'j7X@1FXanW<!Q&vJm8#xUUZGUC+XZY6@x(ao|wgY=!fVtc78Y_V^zJ5(-v_1l{fg~7|uat@J$Oa^Q%)U(f78-&aa~ei>pS7M_;`V'
    'EyB(dYVftz!Re;%h9&;cABXoUHMm^wYL4cQ92E>@9yTYhsOp3kDRgJ3H!gFxC(TKbW~iE=%fbOR8ZNlZAFORiDj+gm(#!(C_0bD6'
    '#5JoMl2EETrI!)-0S!Ty61l!1X-ZXvnkt;(!O|Xo2q<hw(y1y#FLXL6oS7I5U3&(Rfrw1o6c4BC?jDFTdj*l{)L<JeP~`VFEQlJQ'
    'YGt#3A34X&-<Ks5^RK7P$<pSCM(GIxFFQ}iy|Qc7`6Qx6s@3Ja{kX&nl99K=U<U3ftts+M@s{}U;+5B7FyQShl8MOZuU8a)vi++q'
    'qABlYk>Q9;HPu{+$5GL5!e9=nW+O6O(BGIx@$zgzB)qshnXIP<A8G{xzo;35s3Ial4N4ee^AcRy<&hAE=o&R>)qfFq4(sTFS-{`3'
    '$ZM*S)qIJ^q8||rLsYaSwslxbcRF7l-V>lGqKb$NjWA5*`&UA#L}++rG6_Xwny9=L7x5e8h!jML)ZhedmB0_wGD{}H5A0zYHP}qI'
    'i0KUd-X{`{9B)VZoW$XMZM!IS<OiVG!`B~YkqcJE>T=YcB=Ng*cmFO5^8%wCYbLh08dJ1G;$LhG!`>H#@rd>#GTlu5X5rsFu6$P%'
    'Y6V3*E+I1f)cnMK{M(8XX2^+*b3CW2{L~hftNaSzDKm6OWSoR;y;mQJJmc7Q+zb+;a)=C`dOMMSzufMJ2gD~fcGRM(?%Gp<PtnNl'
    '9<ZlLV@Coa(}mPO|Mwy4|EhC{GEk*bgT?gc0<W~^hr7XkTQf(0s!~#WS-9WmRo@LRAgWp<ou)7=1P@*ZK-30N1R|F}`y30u9T8dA'
    '4Mcl0M{7iew@P<2U*?sCBG3wZ*qN$E*(b^``PF(vpApSLWEz;7W#RjBfVl|h*!gwTV5(M9;uYzS10o^dWIOV@IQFoymLe`^ZOuf~'
    '5+^{>5@;}6`62FM=u|X7<pX2L0gCpe7RbD<If(o)8@+_c=&L?(x~g3aQ3VW^o+C1JRwJZPh7RQ5{?%vzF_lEsHN{8f#hG(Y!eI5D'
    'G34hleB`xuv(v4QJ>>v4V0;M2u^VNTGa_H+&(C_pDGU#47VBVjvDj-#d@bu)n6`hKMLHesKue3iNX__tY<$bDai9hi??_8k4=n5X'
    'g^=^!Fb5aW1eeZMV_CJNRGJ^qAR2)vACcj{x<=yP6MgCD50~H1BHIy}Qj`*wEBsOoqEon*Pf&xSRg=U$cE|qy@D){mQG@Z?C8wIh'
    'MkN>qv<M@a4m4OJ^{dnOdJ`jpVL1kzqbS;+GQ`49=>B?D6v_ldJ9>1TVs-h|{#YvDoj+=ZO%ZX9ffOCEPj<R{(AVGtEgKFX<!esE'
    'SXAvT73I0!R)45%%pkrLT~uA1K2N9^-~-1Gw<EPEs-*6dc-`jSP*2!o$RG_UnxIT_Dpj@I>IunHtR#V=vg#6P1)l)lykW3)0Qs?Y'
    'y4Cnx`)=lkLCSY;Ac#s8PPZCX>xa$!i;RXd{b4^&(K3jPd$lFP0ESj0I&*Lg@kV4CralzkGxQrG>+fSoAT?Mot&^GmK*YD$U^oW@'
    'NIhzBvo=ZKLB%3O)3F;sRi?C&0>4#tpt%o>X&XkaoW{0}D;9|#(Kb8g4^4Be<U2)mm2FNNM;%<SixL_;CR=A>*rVQ(_yK6W5uT7;'
    'JcDF3MO0V&>=aa#t?2`e&bK3DD6(pMoObh1+daWD!%F%$n@JtfN;A(!f5B<<;5JShiVCzZW?qo=3=9UfLLQky(Qn!{^CR}YN+$Zi'
    'z0@!=s|%tzTA;v-Y2!Bf!+UcEN$QGdm)2Y0lkK;gVen&)m5ALCMQJ9Hp9Ks~#`w?{Mk-R&Tbm~E8$o@J`$LV{R<e|$8yGF~+ee`-'
    'gCX~ic4Qqzv$eNoUXTp97X}-}46=)&r<%XOKcjy0C=Bi&9z(8CbVrLY^Wx{1-H|ZAVjj6qQ7PT%bh7{FyD%tdu!4M{Xrq=P@Y3Q>'
    'oY;}34B|3jrqwV|^AS_nKt0&(38ir4Jt>-|trGbbV8*%O-X@IrQFKqOBxW<!wK~B-Fy-7c5mCOLA-rVhf?qJy^2{TLDO#zg3H++|'
    '^tWM9BYXw<PEqZ&SYZ!qt0g}2BgYt0ViF>AS{0|8Gga?~!E@IPVxcH9ZKj!DJ_&Du6Z>2{QkkMIX(!$Ioxqv+mc>#TB!Hs9X-nPs'
    'E$)!&J|LWJN9t14Jgu&oR~<VY^@piA=VK_crj0Pa<wwu9U?|cqj5PlrTI}>mX;X~!E>E=*8$}J%cDen^Q1PrtSc&^r2a4+Ag5`<N'
    'r!oL#@VSC=X40Vjj(H3lr~?xs;Sny_`V`em>tN;sHTKs?C{;d>07Y(TkIn83UA|WmvL`lmlzB4KYI>=ZbNUjw5u%3^nmW7@8UN9i'
    '2|d_o+&F1~VgnN#^{FaGoiFkGHb+hwAQ%x)RcAfh=|*dd(*_uuo#1GJ$gn@Hvhb7{95UM#0=k03>N3mf^4SKK4Sdd{YS(}S$Nmn8'
    '?6!Oh|K9xK>~QFPW;B_)ZWhjYwZF(6EVM2MKaZr7EyrimgA7sTH!-gL^n%5?N#qbk*KFIR^9=P{<_8axW65QTJnRP~ew4W&Gzeao'
    '3n70|RKe~o^P5inehr0R+s2aT6rHpcIMsWPE=ho@MY71%6Nv65r(3SD_f@V`IVkiRP4Z46+HIR8^Me19b6#-Jltorkw8a)Kb!7%?'
    'rTM{&N~6hEiZ<JJ%G;U279%2H%)o`@07b`b>m*(WsI11opYsdId5XT+ZacMgXIm(AT~I*mrw|Ra6|wM|`R~sHA#d11(*4xG1GU3a'
    'n!T^dVL^}}g^(LhW?N0Gl`>K`Q~6!+f(_sMlHyI~SPh*tPm$l!xf&7#A1a2Bq;7Mp#>Yw($%|*ch?aSV5EYT(r8>#!?m^)0P?+~i'
    'Ea^g3&lF#o-y^!eD-_DuVo5)$YNS<ky6#@$QUXX(Ii!F0IaU`xduchBhx(y0;IHM92^0;m?{_+stl!=Oo#(Z5l$|oiYO0_dlKIz*'
    'mpp=CROu|zuIpT@ajyExsR)0sY!D17l||AJ8MbN5#i9J8*S(>TSY<TnPE~KzNrKLvD|b&Qyzv=LvZ?C1HdWZh&~-He%s6dEQ<aaF'
    'A@Wt(^$#yN?~+BPQ{<r?69`kecJhPQl}D3>6n#^F7pgPVyQ3cz!M0Y?wjOGWoxaL^?p6-oBHBV#FV$-TufW73s$6w6`HiZ4^jA)&'
    '6<v3`!}LM8mM6}&npUafCI02zs^@{QK6@eAUWmv;JtKYL3Ehi8SUzAOIf%%Zt#uHiSP$b+m4dVPBqBp?y|&0Rj&nOhVWB;jT&4yK'
    'lpL9VGH@4BhAo%;MGZ!4#UzdYF4m4vXoIR3)L@`KUgYJ7b=@N1X=D!hL=C=DmPloI9UIZGMmfZ^4h>G!1_}H#v@cyF-~+16hzw!+'
    '2&e1Q9dJfnNX;eXsj8b+QRFwB)Q}kPP;!YcBGX3YnZ&P7)kU-zRkf(W484X^I4As(03ER#kyQ0q$&lvo3g?9c@IjP7+d8bZ7Wid`'
    '<%s4YN}>h>^cI4`P|LZlFe(!qLdkhnlbaH0;X%dZd9H8_ktZVKD(#fOCw3V`7dwNa2_nN<Jx7S)pBuj_14~k(9HXeJj`mdK-!8RB'
    'Gyu^Q+E!_0zsv{f`a&=07n?(-)<D%TZK#=_21YOPf+{gNWIiI(G-ZS|iGM@azz_DTxnu=J=M^_O#Fr-selSAMC7Y<hOIll}8qt14'
    'Zix0E!U(pNnMWygU4o!DcH=Nrt=C=){E(}iDF{|a=aBQXt<B1>QeTE1B07z#8`R)keYKf?8ukVq(Q91hkEm*((o7o9Mx%2|1dMgd'
    'BJU{Lsx*@LA#x2w-O#0crv|_3`Q{URin_%>0xrE00ocPm7>hb>h=`gYvLG_8ROU<k_fl?@j)73W(ZmapVUFHP=*~anS(*UV(MJVP'
    'gPOKi;7;$u;sgl99@eD>dnl!4Ud8$qQI2aCiJ=Dj>$Qbnn8BFm(V!enC+ic@;IHapr_=U`XVI|uP&(O#2(#>TiGTL4APPnmL1gHv'
    '7Zq2t{cCBH2xy*@L{3wK3EE(h=P7FwBcQ^hByx=!ETc4*`EQHGB3d{liQK0K+v=kPp5Cs;jYDXkOYWDLZ*_TW8z*n(_bTyKmbB)O'
    '4-_4<t&*lOR0gNbnY3I|yd<JKws{gilj`s54i*PEhF3$>Ipwv~n-~1kJ>X4dKaxk$6Z=Jx|5{y(JTGX3ZLOhb9ww^%3WVo4KbU+a'
    'o$R4#hkdEjuM3Xz3xY%WN#qnoXY6?*|HS?bK3C_f>EsGUbL|zRKweF4UJkrSI=S3wJ|?P4L%B6;>twzkgf)vLei?|SC_AOO488k`'
    't8#o2sZG(J%4{i{e<xMW3x-$fNE#w?@klu@@JhwKJHBwKM<{7SQA$c{aR9%va?l;_V-Wa&q8Iisrv$vuWfNrEqa1H2a!<MClsxWw'
    '8Vx_O^A$TII%=D18Nw#p5_IM#JV%q=6uq-$I{mK5DO&_=``VW{D5_-N?o??nTPg;G3ZuzciqdRTETy=g?-Bu((3$^9k)N%rh1Xzf'
    'R!o4NMQ4!*6cw}2l7{i<3nRU;C(_Bhqc~7^l|-i^VI_Pi?(Jg94T?r81=3gkdwLjEp1~;P5hCM2jELH@=gLA<3}c(OhztpOO%Zr$'
    '5hp<3nMve3RkhS+iUkb0BU(B&iIg~oZM9RnOZ*`I93oFtSr8e9=<Y&4hN`rWf!^~9h&NRYRAxx8`TeN07`Tln5D_NDMMOLQ%^5`7'
    '5!IsxTj_V5epX`14==FHOCoE07g&voe$!lx4OC-{u>)o&k!^?!b@XKd-?GQw^MyItq2vHnmDW~>d)Y;@BZx{23?(NJnOu~T7XGpP'
    'D~CIL9+Kb~?uROiUPkn12GiSnz|YS8$Yn&Pxym+)S5vQ#@q@OP(#g7Ns2ZypoK}i?tRJ+$kWO|YGQ8BDnv3(O@@5F!%~(h3R7cfy'
    '&CThadH*>P(CpVj@(Uu<5@m<eZ+$eL8v*YSwMS$)rSB8?=XH~Dcj$5|om5XigR}Jo=D*qSc0?3@GM$7WGThYD&AhPSIW`<}{W_9p'
    'M5c=BMv2G0hlFUD@VpIaN>PDQ!s%x~?jmZ4=oi{nTWz<vm9^!KqhUUiPC8K4YGtg<zo9!kG6FI&`r1iVZrWq98$&r5VhzIy@Pn$%'
    'scU5ZMPc!l<zNvV!;W-#^{Y<T!d)@{nveO{%W(_nwI5HX%2LuHcW8lWVEgfi_UIFwF1l<g69n6T_9f2|nNpNaPLV^Mry)=?xgYt6'
    '$oNY6Eb`*a2G?@nfti$P0;(dEJ~FQn-AMC*GxmPO4Uy4bz2WrxY_-pOK@j?l@>KOEb&kw`>!aJlO0ed{XyQv%L)D#5zkIT!vjqms'
    'ZRvQl5|NksT&l{3*N$lSoR*Hahz#Skm*NGUn^$#*e*3}EVATRzpFb=fXR5Qou5fr$lp~&^;+nhEfjhmLu25xjl%q8wgQq@H;K#u='
    '+WWzLeB^V8OgB;=Iz6&y!$3H6ax}R?4F+nJCH~2FUqqu$VU$7**2f5z|DeY|IJ`lr{m5HtuoZ3`{CdpYCm|4O>qov(l~Gs4+N>MR'
    'W`#rYag0({qiT>cR@%rb6_}0o#8BTt(JW=E<oExf&ixk>FGPl+`dXns_oBEQyk{4X8i<VTwL2pJC5_KG4~xtyAa$u~lNKcMUoqM}'
    'F9OJxLJ~t&S5-~=jrDL|D_;<5EFy0y`k`Es>M<m?_J!!`i^w->aF=?|>GwB+ss%zP*IA_a8dUkIlFWaRtfpTe+(2YOWC&54NGJJs'
    '0gpnU$D17DMO8DDEcqg@&(Af$#{=M4bp%mm{ejc{sN-`Cpds3d$kbT*>2#m%GNMC>_8~G<OPgut-;ItQS`zA=NpKvas`;s<E&L$9'
    'L<M&^jjBg33$3R8YJ|jxw-ZJw^V;?!KM)!G(q6dnWnQ6@7hL!3NJ<u2Xf^(>*ERE>9NAsb3rcu(B<_ez@6{NQ|NO$l3SO|Ua!2Bg'
    '$j~V*&*`*%S)vzo-2fzz8r-kncH{RCv+w&tuil}g9#vIKyXy8g+XALE^@6>HK(^Di`m5K(lKf6P8l1io$N{RltIsy`%M22RSQ8px'
    'PE-_;OIotIC{HU!`oh&Gm=hr~4N;3Z{jNyi2wzz8G>2%2jLG^rC*Ql(KM;BqnMJx#RbREM#P3KSza0XV^mSx1ZOcEcpVP&^vWttu'
    'wwLG}5>T~Vjh49I@Lp0Jo*;UQ$oO9W;x>tIzKCKGeM4l}mv+MS7NR@<`=y#AzVPH>8}cR-RayEIH||Ay9`%J$kJ^xLh)k(!bEiZ9'
    '4yda8qzx(F84U)eZFBSG#m`oOFu6)cA|o;m)9;)4-MJ-*Tzoo`N{CGL)s_+u9fu%#<=v6gpa#upZ_GSje)B8@%-F*)YOt>U*v!A='
    '>iawdsyuE(qNzbattv(GpD94}H+H`1{|vebJ$QCAE*w@??MRaUXRxi)PdyYz<boSwI#u1)XPN)tr7GO@uA{*o6n(*0$<w7vzs5sZ'
    'R1Kuv2vIMK+_QxtT83?nrES&FTMM^%g%i;_9H{Bk;8T6F(}y7^4$IK}c2h^?iKtqk?=<t<Ea`8`z@5}6M*t#2&9qcAuYULM5C~;9'
    '0U5d~&uVzAPj{;7Z+IO78*n*HKxFEwE){utn~$hM-%yf^2;bKzGyl}60irw%zZX-3i!j&Y5mD~oaL8T<WGyvVTCFefwLEA@IE+}2'
    '>x&xvtOW`D_m=CU$`cptL2B><w#9#o+m4TX93Oeo=zOcGp7KEE*R&>8cZDvvNsS+aXom7i;z;sz2XAylxrhu$^aAr){-Y?30%7Ip'
    '(WKc}R0&FF%OURB=7hrz+@z8b8A|FOgsS`=Y;ZKVr}QJ~h>WVXPYh=UYa^P88+}h|@Ji}1*{Q@`Ga9@Q4Wb60s--0lruy(C9!B6s'
    'KbESLR96fCwbd_(ZX%ja+p?((CH})QZH~w==4MmJ`f+IRtePYGGgM@FNidvEaI_hZ=#jeLDQLf`THql@4#Nxb=^e8WnSW9E6rJ7('
    'd|yi_DwPr|dh%1VVI`sW`2@!!M8=W2o6~9gx>df=C%qqew;WNv-qrk^-z9bngs*YSNz0Y_^msAd>1Tu+BU)`;PErt=PN`2se*Tq&'
    'C_R2T>4eDOmX;^*AGF_dKLl!3TSR(OgLBYt@alnAk}m}MFCs&!!M*D5BL7Ia)SVE>NMA=LP!y~668WmEb+;rOp3v0MYusXb0zN@r'
    '!G4YZ8Sds545S0bBTBcIl|0!$!q`{jXKa_P;8<N`snxVAb+)AlLmkSMf*S=<j{Ow<kvi9s$qbTrWne6(oad`9wYro^Z7=3C6xS*O'
    '4v$PC!vN7p`wFQnGkBx0609gaixhTPO79=ulUlL=XyCf85_~K*i|jyTRJ2oKOJ*>2XE^l2F?`iwnbq`EiIReu!TyNi5dDM57^T+`'
    'J~GvHMEQt{c3eiU)|VCdzew0MAR0Pjlp-QB?$qW8aSV+_v>9JY1w^J6N_)8<L(LJHG3@cD2484@3Jn?Ro?jgDU$t~RELet_Z^}BH'
    'hyS5iBExrF=JIkxB~lv7c?@}Cym9wjf};jS4N|=1G5nvT__~6yJ<1VHk(4q|mKd@h_XV$4ZO9CQC?h3B@MEKK>2W1+KRcS_QPe8s'
    'j?j`Jag8s$Qu~qP6tzw{DC9FVFgg(2&x|IwDauOeC;~%kUxvVLRDGamOv+1PIzu-ng+oK!zg!*vqO-yq*2DJbMGd$~c~G=9rLnM?'
    'p+Ri}As)AYDip0vDJEnvgF`w6!X#X<H7Qb4qJ&6>hN6S*u^mVzMGaG`h})UL8GGZQRke=fE=A>1hKpU8sx7XR$Cz?ni!HFa*zM1x'
    'hfEcWOK%{)%KH>mv+t5CFtopPAmk+AWTPn7?q})C{#8dlu1Yyz5h)4<v|!T4@{Ui@>}UwU8C8j*M)vx$E1TFIaLxk;w~Go2=+)m@'
    '@+PK=!eHseiyX3rq93+vaxd2TbPSe0;BxqlqHngcavVd3$06W_s$&%WZF7@bFqE+}9P&_gk)r#yeKP-_CdFDuL(=mca*HB2`+7Nu'
    'sVY8=hwJA?lfVCG&>#<GXbSpy*NlFo)N({+>`P_-FJppp!{MI`qlwS*e@Ekkq%xIlM>s?@UQWU(dTVPTg){VVRXE7#0g8`aZZ$Ph'
    'CdhnMzQpJ1|2l_QC|aVdl%kpHLsB$^yu>VkqQlB!sV+kS4?<uLzRDUD9aEM`^%#1Ds0O0uhz#CZ8Of8iHQgrxo|c?NI#Si<)E1U>'
    'hP)8{S$q~5OjTC(vG|6)N>4c&*1c;(J}p~rb*W;XD+Mx@?wtTr+-8y01<UCv%tGM+L)&rJn}!3m6_FuP_ZNmT)Dhp;c6?uz2&y`3'
    'QNk|nQdZy?;<TxO$k0+x#DwlY6o#*|1dc`+RW;D|iia4=L-Za|G*xA2HKdUY)yLtLUgeOc6fMyDiu^w)HS1Oa)*nc4xR%^wHQh<Q'
    'E_deBrfE@Vek96qu@s^SsRQN541LjEpyvGq#}-#a#guv$Z#MGMxYBU)MN`L#CWziCUF9|Wf9rUeVdFV)T%zbTzOQQxoo(p>|NNEU'
    'a7je8T}hDmGGBDs0Lq{Q$B3SY8mZHy^$d-_R}voMu9rhm1@)E0U!}TMg8nC)Ix^QHs;9=wU)if%R@wsj8^Mu9(Qx&!RD`MA+f@Yj'
    'g9(n-h5vTLAU9#C=(EbObGky(HtwZWeGlm-L#wmOL!{D-sAu-lL*&x33mc7BksdJPR*b`==WkY1Kc$fz!&DwmE5n<43W-GIa@GD_'
    'oWoE?!}3u3M0b*~VV~8-YVRaZX6SB14;XMg#$l&ugKdlZS@vAJ?*u`UVM|DA^ZiznK{HGKOw}6E=b=kTCL&`8-6q^-XzjtuFijjr'
    'idR2qb!lhMmnO2#3+~=fylN!rO;Mt~k;MJ{))jSNxz>!BY9RV<D<SiLHI<+@04;Vp8BNhedlRV?Gx*z&7${e50+~wDA$t*N15-`y'
    '*8uK}T0$03<Y)gwG&9xd^>v`cvejfIMGft*B);p-yA=fS_{i=7zgu0_+0*5h%;4}<bzr+Tk5s0}-+o>;F;zCANBTSxfXLJ+wUg7n'
    'JkZ_%?qlccQuH~cp=BjQKYU{0dD=V@Lk%{!Z<hBkG<Q;C@F_ivG^gm2&0#6V+Nx@80O{so#70qN+==+aF7PM<i}6)feU5FNN*!t8'
    'e#5PN5%_^97?E*@I?QQ`mO?ZbQ3N7GGd*5t&rtN^(h&F5>WHTXjf%m-z0F0jES&$;#L=1>yr?#nObi`Cv>A~?RoTi}c?y3nMAs2@'
    'rfucw<Aj%Nvi-Hv7aDcyN0gF;UTFMH?9Ehdhx@`M+@vxo%2RJh*V#7uCvJ$h(ZP<O$WM!q{$U2cJ*fnva3?xc9Z?UhtT>1n9D`HT'
    '*L4^<i^x=6G0Hp$3`MlD<S=p_k+G+`ShO%SYI!yI>vjNH-x<**HD6rB4EhyRg9$eR$Sy=CKjnnj+M9)rh*n<<APz)^McNjzE9+sE'
    'm!-iShj(rlH0Y(>6n`-EON<A&;7eIXQM}ed{FVQ|wrCHS_h*b_10sV(|1PYrGV;Fz(9ULnlMNla5t-&H!SXMxhix*=@DP!M8mz80'
    'ldkc9d4|s6@!{^|4n?QctD*~2wR>3^+DuW%bBgY$6U62GU!L`;29J+)Cm$)grS1{==358REHr5Birwg@%#;6N=ydODFy~lz;)cj@'
    'OtT5I7+NURgv&V!DTl~-N-Zyy=2KLz34q<GN)5h9-R$(1x1g%}421+!gYUEeu^v-(##Q+a+iE}!ep62f3mGbcXg78~o*L}0c*t8B'
    's=cxfv_;gK8my;Z7rc3hRj&agU=J0lic>nvJZ9^KXyR0bWYV^NS6!r@3<V(4Cn+S08oZ@d5$y~m;TEuNnnFfUv_bpBJdST|k>w%$'
    'cy}_Hwlz%YB(37>3z34(d~Vl&C%`&k6&nrHfbuY_Wizsyc4MRZr+AA0vpJk>H6L3Yx2a0gRl${^Wqv03@J|!R(aES<teq6N`+Dqa'
    'g0hG%A~Ic4666wWIjl!?2+=J>hE2M=)2mz^>k17@v~WD3Dw}#j;v+vl#ua`+^q#h5(0zp#4CNy#gXkwU_*g$s`hVNa$U8r4E$Lq#'
    'CZshZGjbfXjy*|oW!;GDR~{C1Y(^F#GMv^132&Lfd$KnKRgWaAsj98AUi!h%3&|U@5p6|e{HQJz_&<)Ef@q~*B-uv|uF<LqcNt2Y'
    'QVmLWYDWH`21hB&C7E@@9Z^z7Gjf|6Ow_&!4Om;l5Do3nj69<T|J2e&ZcwOH6B^ctBp;~3bmf~A&z%FJf`CY3nCzfm-!E}mU!9lN'
    'ftuJ2S45_}sTNt}|GyHq(IbdFs47nL5_d6ISqhO?dNWc5ks(2!A>80$Pm>1lP##8VQiJ1_Y^NAI`*34e8#kRqQ1n{4B6%<*Bg%*A'
    '#7f&LtG5wznZas^vT)Z^Xj?OJPqFfU=I9p-CDP}SOlt7FQeO&YC}nLO7>FBUUuy6-ZKc5X$^(eDx1UFbQG;#ubYT=j*=hr5hTWL-'
    '|C&1QxTub<k1vZoaLZ!Bf)Hs^R$L@O#fQjo0ZWR4$}YS2qF@agqo^^81-qyu*hQled+#lYWmW}I6zh}NNbD_YRMbR$^gZW!KJU!_'
    '{r&uYGk0e0%$YN@cS$u?n=Vh`Xtbj(1Y$Mjl4>Hp%RM=o`YaM$s9Hv<0a`odju^d&j^iV*|6gk?Rz;W^if9F@c9UV8-d$eC(XutI'
    ';M?G->@XRgcfOa`aWoKTn=C{p$*`tln3}-RPdMB32%XA)CBqWUC5ueOz@)a|Q!kg@AVXCvl;?_|J+UnmsJZOX|Elp+{#^tWuiHcY'
    '=2O|<RF<FPgzCXZ)arlQ!z&Dys?9`0KkcZ}T{IM;31L&2jL7i2c1sr7gE9HZ@XRNdH6qnh=Q>$zVd~CIh5|$(h>Wcrx0L04Y;0*_'
    'h8>}CEbW+!E*N~EbmE4OXZgdB!~)i}6wwo#MOn;Mj;Iju$XdW0gr3{RDlr@_eh~@FlL}aWLgDtkii4xb8fLguH<t|~6lLEkf5Xd~'
    'x4sq3!PXc{D8znBel7MXsUc7kA9*?<uy<Cval@L!L*U$R+3ZI`_3dSHI!94;&2VR_gKZ>K!~Tc7fE%7)+X|YaYA>OdcC#Y>!1Pd?'
    'ws7(X2Xhhn#C}^AgKgrK_R!$hY<7x}-M&l_F?JVA5QKje%@U6zYGdCg&*bm22`BUOe_CAuClFQHI;mwMFsol5K7Z5E6+y^gPgGBE'
    'bYY$Wa$Vq>wCae}vm(vrBc`uwef^-pgG?5B_lVVaFa4T&pR1<N4uLSe3yVhNnPfAXyt!&oH8bR6EE-R$Iu6O_nAkja!-xn6TPH$K'
    '(!JdB8>`JBFb!vb?u2fpuXjr<gy7hyz!$a`p+)J#Oq%%j)zl`?6?alK?qfAt+f}ze2#)C^!NSw+Tw#Phwi`?)kv_ub+W2cG`>^^k'
    'I&3|l#BkKGj~}F6$Yha-aPgfbi?R;R^#flWSZhSa5=W*gp6kaJL2x-Jnsp$<A=*FkJs#;*79_)S&s;X8CK~qA_A2waYEa7{coZ7V'
    'n)N+KIft%l7yc5piwc5w5z)+y$ndp(M!N6+|LC`ykpQEYvFz!HqIHLISo|mQmR4|i(Hb@qk#U)$zj{uru$x<f15q9#kC9rqEMC3+'
    'n_58yqFH3PT%RwC?b6T@Z6OFZbc;xJMoW;zWWHp0Taa*1w1re1^-Zz}md30Mfr1<1toZ0LtLGHkc{QFt*PtV@uxc2vlEf0L=S-Vb'
    '6{+BaHWs)T9nH=X^0zHlJ96~trf}Rx1G`En#nxNR6MwS2Hy%3FC}L}p5v@+ka+|ReOOhc4XY3t>{z}`TByiR4cfQcgZz>y|RBAOY'
    'Pxo@mIrs-ugVPvDf0A5E-#u7fcan%4B8`yrx}$4GKSV#<JWb+npqE^256Ks^nYBL}#^Df6<mgCW3ABoKuHZ?fR)bf@3TYc}jqY`P'
    'p!YU#SrB=Q*Yl-W9394i-2ex6J3{sJYw`t-s#2Q3Q$)#R_+D=#*AZo1ZVzP@*{s`YR7L6*xfxg8MdVqY&76n~i}bl}UHOwS5iVZK'
    'WCIWxeVsq6uQ=LR-3;ltCmKP9ak@+TS?s?MeT#ddLNYw7N4Tv-EpZmz-)t&dN~-$$YiR~Y%~C?31kqYj&C^H8c8=OHe+b2SV<#b9'
    '50syXRd2RGjBQ`Q4w7MYeYJd1<Q#Bv7>bj_2~zdL0A?3Q!`}LW;lruyPf{J#blJ&~sYM8cI2W*2gbr$ca&3;T;Y73`eE~DBK|^m{'
    'm&<t@9{DmH&fh9z5+Y-jW4C%nJXeGTDobauhJ@mrKdQ4hs)w=7G&BrG<l(1}ktcA&FhngJ3s_4k>kGZBEJFP!YgIT>-q{scimF=J'
    'yt}xnUZEfK=>@E^*>SpMdd6*Rlzi_8+i{M%kH}D}S9zc3sA8Q8z9&1o;sOzM&p78T0?zJld?5@wB`UbgYG{?Q)muy{;gNn2yeW^x'
    'Au=9zK9@yOH`we4vo_?hBt#xl^uyklxvKr2fzZ5Z4(mo}jQ-qP<d%CjHA7g#IHplq5gGF&u^S!S+5+_=quBr|>wt5hB65{W5RGmb'
    '&2q@_hF;(;QdP>vaM+v;Y&@Y;`a|zTUe?nM;V=<VJ{hieHdMr4X_vTS!5h(hQmxSUdW-+CzIr$o)_w_WT4EV}oaenF@`ra1#e(lZ'
    'U~>=|_Uqrv;_T*<ArX#LX0qTUGz`*p>8yAi<^;mxT1BjPUo@<6zEDIGegdNEhz23@c%e6yM2uYn(W06~Y!o8HnG8)52WlCghC`R2'
    'Vm65kRjo)_%)7D=qPD@stbh!IGOl=ga&);%IG6*ASrHj_&sZpl&HmgV3!JD{#8#84Nk&~s#Pcb^7C7!%#I{jc$DC=3$T~g?v_PBc'
    'MeG+ctjsv*eM*D}FJoaImR0({8g6t;1^@6O7F4X^IVx*O#$Vnd!POMeZG5h4WN7H+AqiF5?s)hd=lT0&_|!SZZ4Vo?Cmz~hLsgOC'
    'gp8fum&Axd)fhzY$?#o9xwpsz9L!9Fx%Ug%2mMerB4e$$NFd+toe1;q6|(w>jPIP26`4QsSAKQi?T_)UpR6aWp8L~A_=xb}`YIJ#'
    ';`?>*D5A@@J!+{q3m8}nVh<*{=G;P*X&>vBki3aY!1Jx(`hn0m`&IQ@kxNO7hjXh_*f-XbR^u)EmnLyq(GnNL+k=6ztdsOztToc7'
    '9Q_-Y(Mn4+D<`xaBZm##a8pq@==U<&uZVDnmPw7dYQ^Gk7<wm@-9%)(?bxi0<){v#<2N(eV=}y@XGu*tiul+9L)N9Re@J!3aZ?fJ'
    'l}kRdK<xSyR;>?~WzpwLVt3OOQ92?8kztqakdAUxS{@7UZ)dW`q>}ZEZmQm=V&UPfOcsL3_`74S>c^|`9#y&cToy9iuRoH+F`SPh'
    '9xAb{c4Syf_m@>3m|abehuK*9j-)!Me<kJf*WuELc=)hc4of9fq`p;J$7Afok?~OOpTl&jMu_u?@}8HKkE)XaIqXX^{6}B!y^b3O'
    'Uyg;!&3SAD8UCy-l*9nIcqtYNaDtschL;>AN*6KMQ1u?sOfsCI$4Fir4YF9E8BVYZN!8b}PkqhH3P&`(Q4TAnvdXk7X$nV!agiEw'
    'Vg}nn=&rU|68n^5L{rLUu>Dk4rancA6sh~Wv2gBgAv;Q{f9c01ae6x&(aSr9tb(c$=PXdg>Fpv!Z%}oa3=J9e<(u5_%G`Lkie=p)'
    '!-o29DN`8EiwE1u8SE(;)^R4Q$s7eBx`dT~ONJ-)osu{WoSc;iKjRBqvo9jw3|%_NANhh51dBGLu;dQqR*!XBU-=kEBjg~6MwEic'
    '=;h2(+wdAnN)W6<q$4tz^>n!hS512u2;Bm6*g#SRIy2Q&UX7a%0wDm$#&A*v=p&@MV#dx3hsihq#*@nE+^(kbvTh;ji)bd*a1PdR'
    'E-x#0LO6Ki09ZhV33|MInyVJHuz(#0+X_Paw8`=)uA0z49Fnm$Hj!bvR-uSH6*UInT8W*qk5ox|q}z^OI~)j!*t|zb^-TLz7Kg~6'
    'ut1oPopPEgzud7xy(N+}s9J+vd5H{b>w9Fe!mjhPz=RGPn8{jBpQMXWh2cO%*AV$3@>rm)l*}A?G_`;kQFBCwTzp~U#qOqsAN1Xt'
    '$7*JkQ#vBsEz)cMxCu<eNA8KpxX#g06>p0FlP1s)Q6?gfrP@j9fVk&?szrzfXZ^RAC(F4aVbZ@A{DCpH^JY2ywtchmkT>t?0kxnD'
    'qW*{sleCHQmt6I+mk+ewj$0K%m$WVNaB*seLv-YWLe_2NDf&p%J5_9NhvA6YADqKJaUlvyvzbzO<=^4hn6f30btYuT<wl%I&1-3a'
    '8aPJ{A~ZZL*Qc2{$-?<i#>xB}LgUl=`G_ry1?S#-Yf{)GLM_s+n?&kkgDoDeZAoE+C!V%?=Gtni&AH*)cUEY0Ka-6jv=o=Ne~DWk'
    'jqAYU74fcWH%`+h1dqy9{E<5}ssq`@@h%0C;g$B#Ek{&_hJ{$e+a48G!+A|s#GCSFXgt)%*7ysN=M`Imn#AYcE@o^)902u<74#LO'
    'W0Kf%Rw9~!C;*W$(K%hQh#XO5B5d21$086J`sg3ZV&QmJ>wUrx*k5xJ(6EJeO%Z3lYmDy`2JZmZ;NBHf`A4!i^VK}xC$vN~3Xx}o'
    '{emjeeP!PVLKuc~dkM9+f2)WbQ6mhN#$hOOgwRBLh1`s*M%;>p{D(M;=2g%)T9>-bqBWaaV0Xm~c9~EITe0aKU%&P~XaW<S6tXT1'
    'QM^rZyAd=E-^zt&XRtIv*VEpp<3!kllS4C9WfJnXMfr%><~qKWzs7A~d9xl^JujvmH~Df^R1iSJtYWr>(EGG`J_~rK_;rYbe#u4b'
    'Cqi9qr_?l&b13Wxs&_s+OUT!j?ju6S&z>hhugE#<E}_P@@jgSj$`S4dUf7id*$=Irr8cWu^Y(8N3PsQI*kVGh?fVs95iOrK!=4Q}'
    'Y!xAky`?JR`T4_Qped@h5t8i*YAbOw%_k17ugYOR6SCWH$lLi4eQ-Phs-dcckl8*+6*sull?l-H%Pe-5&^cR`@;PsfPKV6!otn?&'
    'L5RB9zfi|=)rk=?u*W=yH6oO6FIJ*>HFh?SgKBa<3n5f$&zAq@st>RlsaTB+M8;I-R=0~u(*i<a{^LB>fBj?n=+H09R1s9z17Nw7'
    '&&Cnbw0H7sabw|#8IrM6$`Bc2oW0b6V$6RV1Ea&{u-Y3?m7{&6h;;hWh&ULBs(Ofwj~w^aeH>X|CO~QU92P*TLE2KKkGK=~A^}E5'
    '%wZ9vdgFMZ{wXq?h??R6_!yDlg#KC@#9RLL+>Y=PD-UG2RU0pN6&pH4n-G0QhVz{7l~o+wMU;bWXd^?PjL+pCd0B_C^4*nuwvG&I'
    '>#N;v&Wu2G3=MaY>Nh>c?U>*Sw#HlRuR~N;E9XO1%uyW?J;TbMAk{;Cw_7eH2Aek&2f)9ntl8S%axHNd;4(un*6=#1dg#;K*2?~G'
    'Ltqq^^(U2e-O<b>GPfo~3ZlQsaH{r34iYzl-h{wtY+lceXy~v1E-&M4*boQ6P<$>4k+G{|yxWb1sn$3++Odc=M&z+ji&A!o`v8d6'
    'bSh#Yr1E#>xNTtyLjdabFJ=}}4bvJa;_z-)Fu-<1?MT(!xl;X<qeZ<u!T)BG>p|&by3DZBB<@E=*J%XT2W7EW#}OT}ZB)fc)@S<z'
    'z|k_5)h$Exf$h3Uta@99#K4Tdfej>7KMj0DYplO(hRprZ>}uJ6hs{h`>;jDU%&>BAG`oukgWE=K5z#_4>{12n8L3v{V9ONA&uak?'
    'jE413{P%TWvWYkE7l@7`YKF*g2!o|294%=V3L9{8s3cURWy<3@nsdzz{i9OZ140+I;YvMT)^9^&pyhxp_JYtOd|}0D`&3&19LLe?'
    'e-e?V`MI4GM|;G9JtmcXhsbkSnzQZ*u>rqohLc#<<OkR(D;>|2PP`2l)@TGxhGntu5qW&9%~M1cYhles5IZD`EhW`XM~d4E`xPSN'
    '*I8^WA`Hx~NFp%%Y)=5xvZS&dq`KhfuiAK7qY&MTPGtwEtfATuZk-Z?$PatDj0}hCJ!KJ?jg1S1vp6;`kl{ARQuPnf8rZy1Si|4R'
    '(5m^k9r{1NVun1d#sfnAwB>SFuBv~>3^lR8UXtN3$7GW@hWl-B3{<=T=JD_`eLG^m8pV+pqP2*;5E))-=M-@`ehQa>ZbP%!K2p_m'
    'SWKNnp6yBie0Ct3J*@Er7hhWsx0NU*Effa51@=*$Cv>ao3)5=eQ0;Mu4m%Xh+7o)0ruc}!tX8EN&b3NqpAzbv_P`{1`9Istklwk7'
    '#e_VeuW2n&L&S}s*C7xbHHUS6@Pxi)TI3^Qwhz++prcPd>p`e*T0>K%xQ&UgL)eHc95#sB+R{|9NOi#HT87Wnx%pG<<@7&HYj`y('
    'dW6EB*T8xbDo+nHi8M=}o}p0w5?F6UIB$F}jo}Sd8(X6RzRQCU8Sd!A<phpm&zT`&Qx5xvR1>u;@^Wq%fM_c&^pmKpP)C$W1nsxZ'
    'nn6NTK!%6)Y`M9(N;)zIhE!qXKq|%YjY$L*eu&P#$YZOhtWUIY^4A>wf+!!+HZq*A50b<Ro9i0~^EYGUK&tD`9*Rh`4r>qxhqmOf'
    '5-O`WeYQy)sqd;E2cx#;u(M<sqPJCCT(!Ph9Q1FK%8rGh%HUY5HW3%(5G`q&%FZJ4h|&fqV%xsUGY%qSQ`uEShJE^3=@2(OzXsQ3'
    '?8>{O`dV8k_v2BDzBU22jLc%sNcBcPB#BH#DF#dLMrW~ir1HkqJWlj7&QbB-WU<=ePw9lN%rsqWD^4Xq_g5I1Bl3vQrYqvENbm9l'
    'c!X^jfXJ{@FLb-AU4`LX9IBdyJ)@vvo7=wfO5;%Y2~}o9hI9HxNvuRqam-)+tcbNi<k4C`DvJbHD555atYnz%w78wn<stG#^aUAa'
    'WGs?I{%~q;3}g>1W)4yfb@o--i3As-8i@K)S&8~bG82^_69WSg4JE^g8GGGo*b_tIHeHHXE}>o-Ke?fHxK_T!wQ@S4oQ!IcxGi?3'
    'v>~Lt%wvTeu^I;)gWY~WG2nPZ$iaqMipZm{7BBA=*TPX%`F9>$hsaQ=Ytm>D>CFm&%R6$|PBL8V7^sR1`EfG?;K<$_c90B9v?;PU'
    'y$wRu_MJKG1R1{4FG|_m@J>lX*#10^E$RJ?PUw1?Ld9+rszaNSc-Q(&M6YbkRXayN`byC20=RY)s%Bqq(#4&n=>c#bUvp;`q8yvQ'
    '`n9-n*|7mUypiPEPblBE%%^~>40&EK;b~{r8A37k4^1NaimoTY$@AcnYgJi27Hj)uaR+9#wE>h|PjWRPbWs~Ai+iwpvGR|O#JheC'
    'MdX)}Dv2|x&J85kbq-uN5E)#(YIuLa(YHwr;1(J-ZjNY5uYbIL;OHZ3b(n>QdC7<xWPC4)G>bmL3!?t&?3zU=Bx8rSxcE0g^MoLL'
    '<o{%1HC#A-iI(4m=r2UIvry&L>wqNgM-3n61>2r?c7^pp)nl!$;=>JH7h~bs_B__~dKI0~C%a8Vx4w%9$LSd?j8KT}7gIQI`Tqm<'
    'pEBV'
)


# 3. 51 stable/metastable TNOs from Table 1 of Siraj, Chyba & Tremaine (2025, arXiv:2410.18170)
SCT25_TABLE1 = [('1996 GQ21', 92.1, 38.2, 13.38, 190.46, 194.32, False), ('2013 RG124', 92.3, 39.0, 43.46, 323.52, 35.7, False), ('2014 FJ72', 93.5, 38.1, 15.38, 74.71, 302.71, False), ('2005 RP43', 95.8, 38.4, 22.89, 331.27, 344.16, False), ('2014 QR562', 96.2, 39.9, 28.26, 8.02, 148.17, False), ('2010 ER65', 96.7, 40.0, 21.31, 176.23, 212.61, False), ('2000 OM67', 100.2, 39.3, 23.33, 316.53, 327.04, False), ('2014 US277', 100.6, 54.9, 36.36, 133.34, 143.2, False), ('2008 ST291', 101.0, 42.7, 20.75, 296.77, 330.95, False), ('2013 VS46', 102.5, 37.2, 20.17, 335.8, 69.4, False), ('2017 FE173', 103.9, 42.0, 31.03, 160.61, 178.97, False), ('2014 ST373', 107.2, 50.2, 43.15, 67.16, 130.33, False), ('2014 UZ224', 109.5, 38.8, 26.78, 159.61, 130.91, False), ('2005 QU182', 114.2, 37.1, 14.01, 303.17, 78.51, False), ('2020 BB95', 116.7, 38.4, 18.18, 218.17, 91.65, False), ('2014 RV86', 124.0, 39.3, 28.49, 33.07, 129.57, False), ('2013 RE124', 124.0, 40.1, 31.61, 336.11, 175.64, False), ('2014 MJ70', 125.1, 37.7, 15.52, 349.16, 96.04, False), ('2015 KE172', 128.8, 44.2, 38.44, 243.22, 227.64, False), ('2014 QS562', 132.3, 40.4, 24.91, 54.76, 77.32, False), ('2022 GV6', 133.6, 38.2, 13.71, 165.89, 200.68, False), ('2007 TC434', 134.2, 39.6, 26.41, 7.79, 16.19, False), ('2014 JW80', 136.8, 38.1, 40.89, 192.0, 60.8, False), ('2014 VP43', 137.7, 41.0, 35.82, 13.67, 59.35, False), ('2014 SQ403', 142.9, 46.6, 43.99, 11.41, 180.18, False), ('2013 GP136', 148.1, 41.0, 33.62, 253.55, 210.78, False), ('2014 SS349', 148.4, 45.5, 48.18, 292.25, 144.16, False), ('2015 KH163', 152.3, 39.9, 27.19, 298.75, 67.58, False), ('2003 HB57', 155.9, 38.1, 15.53, 208.67, 197.96, True), ('2005 RH52', 159.7, 39.1, 20.44, 339.05, 306.09, False), ('2021 LP43', 165.8, 39.5, 9.0, 144.18, 134.24, True), ('2016 TP120', 170.7, 40.4, 32.64, 116.9, 126.69, False), ('2016 QV89', 177.8, 40.1, 21.36, 93.81, 173.1, False), ('2015 UN105', 194.2, 41.4, 37.02, 1.11, 129.32, False), ('2003 SS422', 200.7, 39.6, 16.78, 358.14, 150.99, True), ('2013 UT15', 208.7, 44.1, 10.62, 83.5, 191.91, False), ('2000 CR105', 222.1, 43.9, 22.77, 84.62, 128.3, False), ('2012 VP113', 273.9, 80.6, 24.02, 24.92, 90.85, False), ('2013 FT28', 281.5, 43.4, 17.43, 258.71, 217.69, False), ('2018 VM35', 295.3, 44.7, 8.47, 135.6, 192.23, False), ('2014 WB556', 301.7, 42.8, 24.15, 350.59, 114.89, False), ('2014 SR349', 324.7, 47.5, 17.94, 16.23, 35.02, False), ('2010 GB174', 339.3, 48.4, 21.57, 117.49, 130.77, False), ('2004 VN112', 355.3, 47.3, 25.5, 33.05, 66.04, False), ('2016 SD106', 386.9, 42.7, 4.8, 22.26, 219.5, True), ('2015 RX245', 467.2, 45.7, 12.1, 73.26, 8.58, True), ('2015 BP519', 484.7, 35.4, 54.12, 122.77, 135.15, True), ('2013 RA109', 527.1, 46.0, 12.4, 7.91, 104.82, True), ('2003 VB12', 541.6, 76.4, 11.93, 95.14, 144.3, False), ('2021 DK18', 735.2, 44.5, 15.45, 196.98, 322.22, True), ('2013 SY99', 884.5, 50.1, 4.21, 61.31, 29.53, True)]

# 4. Post-SCT25 discoveries & (541132) Leleakuhonua
#    - 2023 KQ14 "Ammonite": Chen et al. (2025, arXiv:2508.02162; 4.5-Gyr stable)
#    - 2017 OF201: Cheng, Li & Yang (2025, arXiv:2505.15806)
#    - 2021 RR205 & 2024 FX26: additional a>160 AU objects in SCT26 (arXiv:2604.25990),
#      barycentric elements from JPL Horizons (epoch 2025-Jan-01 TDB). Note: SCT26
#      did not individually tabulate stable vs. metastable labels for the 4 new objects,
#      so the strictly 4-Gyr-stable subsample restricts cleanly to SCT25 + 2023 KQ14.
#    - (541132) Leleakuhonua: Sheppard et al. (2019); Huang & Gladman (2024, arXiv:2310.20614)
OBJ_KQ14  = ("2023 KQ14",   251.9,  65.9,    10.98,  270.814,  72.104, False)
OBJ_OF201 = ("2017 OF201",  830.1,  44.9189, 16.205, 306.3204, 328.5914, True)
OBJ_RR205 = ("2021 RR205",  988.56, 55.55,    7.643, 316.934, 108.343, False)
OBJ_FX26  = ("2024 FX26",   246.50, 40.84,   15.682, 193.232, 158.339, True)
OBJ_LELE  = ("541132 Lele",1089.6,  65.0,    11.7,    59.0,   301.0,   False)

# 5. All 18 exact Fortney et al. (2016, arXiv:1604.07424) Table 1 5-20 Me models
#    + Russell & White (2025, arXiv:2507.22297) mini-Neptune radii (1.98-2.57 Re, med 2.31 Re;
#      paired with conservative T_eff=47 K from Fortney+16/Linder&Mordasini16, above the
#      Fortney+16 Table 1 5-8 Me range 36.7-46.2 K) + Phan/Chen 53 K upper envelope
PHYSICAL_P9_MODELS = [
    ("Fortney16  5Me (3+2, 2:1)",              5.0, 4.12, 36.7),
    ("Fortney16  5Me (4.5+0.5, 2:1)",          5.0, 2.94, 42.2),
    ("Fortney16  5Me (4.5+0.5, 1:4)",          5.0, 2.71, 38.9),
    ("Fortney16  8Me (5+3, 2:1)",              8.0, 4.44, 39.5),
    ("Fortney16  8Me (7+1, 2:1)",              8.0, 3.44, 46.2),
    ("Fortney16  8Me (7+1, 1:4)",              8.0, 3.17, 42.6),
    ("Fortney16 10Me (5+5, 2:1)",             10.0, 5.09, 40.3),
    ("Fortney16 10Me (9+1, 2:1)",             10.0, 3.46, 48.3),
    ("Fortney16 10Me (9+1, 1:4)",             10.0, 3.16, 45.1),
    ("Fortney16 12Me (5+7, 2:1)",             12.0, 5.57, 41.4),
    ("Fortney16 12Me (10+2, 2:1)",            12.0, 3.93, 46.1),
    ("Fortney16 12Me (10+2, 1:4)",            12.0, 3.64, 44.6),
    ("Fortney16 15Me (5+10, 2:1)",            15.0, 6.16, 43.2),
    ("Fortney16 15Me (13+2, 2:1)",            15.0, 3.92, 48.7),
    ("Fortney16 15Me (13+2, 1:4)",            15.0, 3.63, 46.8),
    ("Fortney16 20Me (5+15, 2:1)",            20.0, 6.74, 46.2),
    ("Fortney16 20Me (15+5, 2:1)",            20.0, 4.72, 50.6),
    ("Fortney16 20Me (15+5, 1:4)",            20.0, 4.48, 50.2),
    ("Russell&W25 6.6Me (med 2.31Re, 47K)",    6.6, 2.31, 47.0),
    ("Russell&W25 6.6Me (max 2.57Re, 47K)",    6.6, 2.57, 47.0),
    ("Phan/Chen  12Me (3.55Re, 53K)",         12.0, 3.55, 53.0),
    ("Phan/Chen  17Me (3.95Re, 53K)",         17.0, 3.95, 53.0),
]

# ==============================================================================
# HELPER FUNCTIONS: COORDINATES, EPHEMERIS, LAMBERT, KEPLER, DES Y6 DESTNOSIM
# ==============================================================================
def jd(y, m, d):
    if m <= 2:
        y -= 1; m += 12
    A = y // 100
    B = 2 - A + A // 4
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + B - 1524.5

def earth_helio_ecl(jdate):
    """Heliocentric Earth-Moon barycenter in J2000 ecliptic (AU), Standish (1992)."""
    T = (jdate - 2451545.0) / 36525.0
    a = 1.00000261 + 0.00000562 * T
    e = 0.01671123 - 0.00004392 * T
    L = np.radians((100.46457166 + 35999.37244981 * T) % 360.0)
    varpi = np.radians(102.93768193 + 0.32327364 * T)
    M = (L - varpi) % (2.0 * np.pi)
    E = M + e * np.sin(M)
    for _ in range(10):
        E -= (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
    xo = a * (np.cos(E) - e)
    yo = a * np.sqrt(1.0 - e**2) * np.sin(E)
    cw, sw = np.cos(varpi), np.sin(varpi)
    if np.ndim(jdate) == 0:
        return np.array([cw * xo - sw * yo, sw * xo + cw * yo, 0.0])
    return np.column_stack([cw * xo - sw * yo, sw * xo + cw * yo, np.zeros_like(T)])

def radec_to_ecl(ra_deg, dec_deg):
    r, d = np.radians(ra_deg), np.radians(dec_deg)
    return R_EQ2ECL @ np.array([np.cos(d)*np.cos(r), np.cos(d)*np.sin(r), np.sin(d)])

def ecl_to_radec(u_ecl):
    u_eq = R_EQ2ECL.T @ (u_ecl / np.linalg.norm(u_ecl))
    ra = np.degrees(np.arctan2(u_eq[1], u_eq[0])) % 360.0
    dec = np.degrees(np.arcsin(np.clip(u_eq[2], -1.0, 1.0)))
    return ra, dec

def radec_to_galactic(ra_deg, dec_deg):
    ra_g, dec_g, l_ncp = map(np.radians, (192.85948, 27.12825, 122.93192))
    ra, dec = np.radians(ra_deg), np.radians(dec_deg)
    sin_b = np.sin(dec)*np.sin(dec_g) + np.cos(dec)*np.cos(dec_g)*np.cos(ra - ra_g)
    b = np.degrees(np.arcsin(np.clip(sin_b, -1.0, 1.0)))
    y = np.cos(dec)*np.sin(ra - ra_g)
    x = np.sin(dec)*np.cos(dec_g) - np.cos(dec)*np.sin(dec_g)*np.cos(ra - ra_g)
    l = np.degrees(l_ncp - np.arctan2(y, x)) % 360.0
    return l, b

def solve_lambert_izzo(r1_vec, r2_vec, dt_yr, mu=GM_SUN):
    """Zero-revolution short-way Izzo (2015) Lambert solver."""
    r1 = np.linalg.norm(r1_vec); r2 = np.linalg.norm(r2_vec)
    c = np.linalg.norm(r2_vec - r1_vec); s = 0.5 * (r1 + r2 + c)
    lam2 = max(0.0, 1.0 - c / s); lam = np.sqrt(lam2)
    T_dim = np.sqrt(2.0 * mu / s**3) * dt_yr
    T_parab = (2.0 / 3.0) * (1.0 - lam**3)

    def T_of_x(x):
        y = np.sqrt(max(0.0, 1.0 - lam2 * (1.0 - x * x)))
        if abs(x - 1.0) < 1e-7:
            eta = 1.0 - x
            return T_parab + (2.0/5.0)*(1.0 - lam**5)*eta + (6.0/35.0)*(1.0 - lam**7)*eta**2
        elif x < 1.0:
            psi = np.arccos(np.clip(x * y + lam * (1.0 - x * x), -1.0, 1.0))
            return (psi / np.sqrt(1.0 - x * x) - x + lam * y) / (1.0 - x * x)
        else:
            psi = np.arccosh(max(1.0, x * y - lam * (x * x - 1.0)))
            return (-psi / np.sqrt(x * x - 1.0) + x - lam * y) / (x * x - 1.0)

    is_bound = (T_dim > T_parab)
    if is_bound:
        x_lo = -1.0 + 1e-12
        while T_of_x(x_lo) < T_dim and (1.0 + x_lo) > 1e-15:
            x_lo = -1.0 + 0.1 * (1.0 + x_lo)
        x = brentq(lambda xx: T_of_x(xx) - T_dim, x_lo, 1.0, xtol=1e-13, rtol=1e-13)
    else:
        x_hi = 2.0
        while T_of_x(x_hi) > T_dim:
            x_hi *= 2.0
        x = brentq(lambda xx: T_of_x(xx) - T_dim, 1.0, x_hi, xtol=1e-13, rtol=1e-13)

    y = np.sqrt(max(0.0, 1.0 - lam2 * (1.0 - x * x)))
    gamma = np.sqrt(mu * s / 2.0); rho = (r1 - r2) / c
    sigma = np.sqrt(max(0.0, 1.0 - rho * rho))
    vr1 = gamma * ((lam * y - x) - rho * (lam * y + x)) / r1
    vr2 = -gamma * ((lam * y - x) + rho * (lam * y + x)) / r2
    vt  = gamma * sigma * (y + lam * x)
    ir1, ir2 = r1_vec / r1, r2_vec / r2
    ih = np.cross(ir1, ir2); ih_norm = np.linalg.norm(ih)
    if ih_norm < 1e-15: return None
    ih /= ih_norm
    v1 = vr1 * ir1 + (vt / r1) * np.cross(ih, ir1)
    v2 = vr2 * ir2 + (vt / r2) * np.cross(ih, ir2)
    return v1, v2, is_bound

def rv_to_elements(r_vec, v_vec, mu=GM_SUN):
    r = np.linalg.norm(r_vec)
    E = 0.5 * np.dot(v_vec, v_vec) - mu / r
    a = -mu / (2.0 * E) if abs(E) > 1e-15 else np.inf
    h_vec = np.cross(r_vec, v_vec); h = np.linalg.norm(h_vec)
    e_vec = np.cross(v_vec, h_vec) / mu - r_vec / r; e = np.linalg.norm(e_vec)
    inc = np.degrees(np.arccos(np.clip(h_vec[2] / h, -1.0, 1.0)))
    q = h**2 / (mu * (1.0 + e))
    n_vec = np.cross([0.0, 0.0, 1.0], h_vec); n = np.linalg.norm(n_vec)
    Om = np.degrees(np.arccos(np.clip(n_vec[0] / (n + 1e-30), -1.0, 1.0)))
    if n_vec[1] < 0: Om = 360.0 - Om
    om = np.degrees(np.arccos(np.clip(np.dot(n_vec, e_vec) / (n * e + 1e-30), -1.0, 1.0)))
    if e_vec[2] < 0: om = 360.0 - om
    return dict(E=E, a=a, e=e, q=q, i=inc, Omega=Om, omega=om, varpi=(Om + om) % 360.0)

def stumpff_C(z):
    if z > 1e-8: return (1.0 - np.cos(np.sqrt(z))) / z
    if z < -1e-8: return (np.cosh(np.sqrt(-z)) - 1.0) / (-z)
    return 0.5 - z/24.0 + z**2/720.0

def stumpff_S(z):
    if z > 1e-8: sz = np.sqrt(z); return (sz - np.sin(sz)) / sz**3
    if z < -1e-8: sz = np.sqrt(-z); return (np.sinh(sz) - sz) / sz**3
    return 1.0/6.0 - z/120.0 + z**2/5040.0

def propagate_kepler(r0, v0, dt_yr, mu=GM_SUN):
    r0m = np.linalg.norm(r0)
    alpha = 2.0 / r0m - np.dot(v0, v0) / mu
    vr0 = np.dot(r0, v0) / r0m
    chi = np.sqrt(mu) * dt_yr / r0m
    for _ in range(30):
        z = alpha * chi * chi
        C, S = stumpff_C(z), stumpff_S(z)
        fc = (r0m * vr0 / np.sqrt(mu)) * chi**2 * C + (1.0 - alpha * r0m) * chi**3 * S + r0m * chi - np.sqrt(mu) * dt_yr
        dfc = (r0m * vr0 / np.sqrt(mu)) * chi * (1.0 - z * S) + (1.0 - alpha * r0m) * chi**2 * C + r0m
        dchi = fc / dfc; chi -= dchi
        if abs(dchi) < 1e-13: break
    z = alpha * chi * chi; C, S = stumpff_C(z), stumpff_S(z)
    f = 1.0 - chi**2 * C / r0m; g = dt_yr - chi**3 * S / np.sqrt(mu)
    r = f * r0 + g * v0; rm = np.linalg.norm(r)
    fdot = np.sqrt(mu) / (rm * r0m) * (z * S - 1.0) * chi
    gdot = 1.0 - chi**2 * C / rm
    return r, fdot * r0 + gdot * v0

def propagate_kepler_vec(r0, v0, dt_arr, mu=GM_SUN):
    """Vectorized universal-variable Kepler propagation for one orbit across many epochs."""
    r0m = np.linalg.norm(r0)
    alpha = 2.0 / r0m - np.dot(v0, v0) / mu
    vr0 = np.dot(r0, v0) / r0m
    smu = np.sqrt(mu)
    chi = smu * dt_arr / r0m
    for _ in range(12):
        z = alpha * chi * chi
        zp = np.maximum(z, 0.0); zm = np.maximum(-z, 0.0)
        C = np.where(z > 1e-8, (1.0 - np.cos(np.sqrt(zp))) / np.where(z > 1e-8, z, 1.0),
            np.where(z < -1e-8, (np.cosh(np.sqrt(zm)) - 1.0) / np.where(z < -1e-8, -z, 1.0),
                     0.5 - z/24.0 + z*z/720.0))
        S = np.where(z > 1e-8, (np.sqrt(zp) - np.sin(np.sqrt(zp))) / np.where(z > 1e-8, np.maximum(zp, 1e-30)**1.5, 1.0),
            np.where(z < -1e-8, (np.sinh(np.sqrt(zm)) - np.sqrt(zm)) / np.where(z < -1e-8, np.maximum(zm, 1e-30)**1.5, 1.0),
                     1.0/6.0 - z/120.0 + z*z/5040.0))
        fc = (r0m * vr0 / smu) * chi * chi * C + (1.0 - alpha * r0m) * chi**3 * S + r0m * chi - smu * dt_arr
        dfc = (r0m * vr0 / smu) * chi * (1.0 - z * S) + (1.0 - alpha * r0m) * chi * chi * C + r0m
        dchi = fc / dfc; chi -= dchi
        if np.max(np.abs(dchi)) < 1e-12: break
    z = alpha * chi * chi
    zp = np.maximum(z, 0.0); zm = np.maximum(-z, 0.0)
    C = np.where(z > 1e-8, (1.0 - np.cos(np.sqrt(zp))) / np.where(z > 1e-8, z, 1.0),
        np.where(z < -1e-8, (np.cosh(np.sqrt(zm)) - 1.0) / np.where(z < -1e-8, -z, 1.0),
                 0.5 - z/24.0 + z*z/720.0))
    S = np.where(z > 1e-8, (np.sqrt(zp) - np.sin(np.sqrt(zp))) / np.where(z > 1e-8, np.maximum(zp, 1e-30)**1.5, 1.0),
        np.where(z < -1e-8, (np.sinh(np.sqrt(zm)) - np.sqrt(zm)) / np.where(z < -1e-8, np.maximum(zm, 1e-30)**1.5, 1.0),
                 1.0/6.0 - z/120.0 + z*z/5040.0))
    f = 1.0 - chi * chi * C / r0m; g = dt_arr - chi**3 * S / smu
    r = f[:, None] * r0[None, :] + g[:, None] * v0[None, :]
    rm = np.linalg.norm(r, axis=1)
    fdot = smu / (rm * r0m) * (z * S - 1.0) * chi
    gdot = 1.0 - chi * chi * C / rm
    v = fdot[:, None] * r0[None, :] + gdot[:, None] * v0[None, :]
    return r, v

def point_in_des(ra_deg, dec_deg):
    ra = ra_deg - 360.0 if ra_deg > 180.0 else ra_deg
    poly = DES_ROUND19_POLY; n = len(poly); inside = False; j = n - 1
    for i in range(n):
        xi, yi = poly[i]; xj, yj = poly[j]
        if ((yi > dec_deg) != (yj > dec_deg)) and (ra < (xj - xi) * (dec_deg - yi) / (yj - yi + 1e-30) + xi):
            inside = not inside
        j = i
    rr, dd = np.radians(ra), np.radians(dec_deg)
    p = np.array([np.cos(dd)*np.cos(rr), np.cos(dd)*np.sin(rr), np.sin(dd)])
    vs = np.column_stack([np.cos(np.radians(poly[:,1]))*np.cos(np.radians(poly[:,0])),
                          np.cos(np.radians(poly[:,1]))*np.sin(np.radians(poly[:,0])),
                          np.sin(np.radians(poly[:,1]))])
    vs_next = np.roll(vs, -1, axis=0); ab = vs_next - vs
    t = np.clip(np.sum((p[None, :] - vs) * ab, axis=1) / (np.sum(ab * ab, axis=1) + 1e-30), 0.0, 1.0)
    q = vs + t[:, None] * ab; q /= np.linalg.norm(q, axis=1, keepdims=True)
    min_d = float(np.degrees(np.arccos(np.clip(np.max(q @ p), -1.0, 1.0))))
    return inside, min_d

def sep_deg(r1, d1, r2, d2):
    r1, d1, r2, d2 = map(np.radians, (r1, d1, r2, d2))
    return np.degrees(np.arccos(np.clip(np.sin(d1)*np.sin(d2) + np.cos(d1)*np.cos(d2)*np.cos(r1 - r2), -1.0, 1.0)))

def B_nu(lam_um, T):
    nu = C_L / (lam_um * 1e-6)
    return (2.0 * H_P * nu**3 / C_L**2) / np.expm1(H_P * nu / (K_B * T))

def implied_distance_au(R_re, S_jy, T, lam_um, emiss=1.0):
    return (R_re * R_E / AU_M) * np.sqrt(emiss * np.pi * B_nu(lam_um, T) / (S_jy * JY))

def opt_mag(R_re, d_au, albedo, m_sun=M_SUN_R):
    return m_sun - 2.5 * np.log10(albedo * (R_re * R_E / AU_M)**2) + 10.0 * np.log10(d_au)

def coupled_opt_mag(S_jy, lam_um, T, R_re, albedo, emiss=1.0, m_sun=M_SUN_R):
    R_au = R_re * R_E / AU_M
    flux_ratio = albedo * (S_jy * JY)**2 / ((emiss * np.pi * B_nu(lam_um, T))**2 * R_au**2)
    return m_sun - 2.5 * np.log10(flux_ratio)

# Decode embedded DES Y6 y6a1c exposure catalog
def load_embedded_des_y6():
    raw = zlib.decompress(base64.b85decode(DES_Y6_EXPOSURES_B85.encode('ascii')))
    rec_sz = struct.calcsize('<fffBHHHQ')
    n = len(raw) // rec_sz
    assert n * rec_sz == len(raw)
    ras = np.empty(n); decs = np.empty(n); mjds = np.empty(n)
    bands = np.empty(n, dtype='U1'); m50s = np.empty(n); ks = np.empty(n); cs = np.empty(n)
    masks = np.empty(n, dtype=np.uint64)
    bchars = ['g', 'r', 'i', 'z']
    for i in range(n):
        ra0, dec0, mjd_rel, bi, m50_i, k_i, c_i, m64 = struct.unpack_from('<fffBHHHQ', raw, i * rec_sz)
        ras[i] = ra0; decs[i] = dec0; mjds[i] = mjd_rel + 56500.0
        bands[i] = bchars[bi]; m50s[i] = m50_i / 1000.0; ks[i] = k_i / 1000.0; cs[i] = c_i / 10000.0
        masks[i] = m64
    obs_ecl = earth_helio_ecl(mjds + 2400000.5)
    ccd_b = np.zeros((62, 4)); valid_ccd = np.zeros(62, dtype=bool)
    for cn, x0, x1, y0, y1 in DECAM_EMP_CCD_BOUNDS:
        if x1 > x0:
            ccd_b[cn - 1] = [x0, x1, y0, y1]; valid_ccd[cn - 1] = True
    return dict(ra=ras, dec=decs, mjd=mjds, band=bands, m50=m50s, k=ks, c=cs,
                mask=masks, obs_ecl=obs_ecl, ccd_b=ccd_b, valid_ccd=valid_ccd, N=n)

DES_Y6 = load_embedded_des_y6()
assert np.all(np.diff(DES_Y6['mjd']) >= 0.0)

def check_destnosim_criteria(ts, thresh=90.0):
    """Exact Bernardinelli+22 / Belyakov+22 / DESTNOSIM popstat criteria."""
    if len(ts) < 7: return False, len(ts), 0.0
    uniq = [ts[0]]
    for t in ts[1:]:
        if t - uniq[-1] > 0.4:
            uniq.append(t)
    nu = len(uniq)
    if nu < 7: return False, nu, 0.0
    t1, t2 = ts[0], ts[-1]
    t1a, t2a = t2, t1
    for t in ts:
        if t - t1 > 0.7 and t < t1a: t1a = t
        if t2 - t > 0.7 and t > t2a: t2a = t
    arccut = min(t2 - t1a, t2a - t1)
    if arccut < 180.0: return False, nu, arccut
    for i in range(1, nu - 1):
        if (uniq[i] - uniq[i-1] < thresh) and (uniq[i+1] - uniq[i] < thresh):
            return True, nu, arccut
    return False, nu, arccut

def observe_orbit_des_y6(r0, v0, jd0, idx_sub):
    """Propagate Kepler orbit with light-travel-time correction into DES Y6 CCDs."""
    dt_arr = (DES_Y6['mjd'][idx_sub] + 2400000.5 - jd0) / 365.25
    rt, vt = propagate_kepler_vec(r0, v0, dt_arr)
    obs = DES_Y6['obs_ecl'][idx_sub]
    dr = rt - obs; dl = np.linalg.norm(dr, axis=1)
    rt = rt - vt * (dl / C_AU_DAY / 365.25)[:, None]
    dr = rt - obs; dl = np.linalg.norm(dr, axis=1)
    r_hel = np.linalg.norm(rt, axis=1)
    ueq = (R_EQ2ECL.T @ (dr / dl[:, None]).T).T
    ra = np.degrees(np.arctan2(ueq[:, 1], ueq[:, 0])) % 360.0
    dec = np.degrees(np.arcsin(np.clip(ueq[:, 2], -1.0, 1.0)))
    ra0 = DES_Y6['ra'][idx_sub]; dec0 = DES_Y6['dec'][idx_sub]
    dra = ((ra - ra0 + 180.0) % 360.0 - 180.0) * np.cos(np.radians(dec0))
    ddec = dec - dec0
    cand = np.where(dra * dra + ddec * ddec < 1.25 * 1.25)[0]
    hits = []
    cb = DES_Y6['ccd_b']; vc = DES_Y6['valid_ccd']
    for k in cand:
        gi = idx_sub[k]
        # Gnomonic projection onto exposure tangent plane (destnosim/des/ccd.py)
        c0, s0 = np.cos(np.radians(dec0[k])), np.sin(np.radians(dec0[k]))
        cc, sc = np.cos(np.radians(dec[k])), np.sin(np.radians(dec[k]))
        dlon = np.radians(ra[k] - ra0[k])
        cosc = s0 * sc + c0 * cc * np.cos(dlon)
        gx = cc * np.sin(dlon) / cosc * 180.0 / np.pi
        gy = (c0 * sc - s0 * cc * np.cos(dlon)) / cosc * 180.0 / np.pi
        in_b = vc & (gx >= cb[:, 0]) & (gx <= cb[:, 1]) & (gy >= cb[:, 2]) & (gy <= cb[:, 3])
        if np.any(in_b):
            cidx = int(np.argmax(in_b))
            if (int(DES_Y6['mask'][gi]) >> cidx) & 1:
                hits.append((DES_Y6['mjd'][gi], DES_Y6['band'][gi], DES_Y6['m50'][gi],
                             DES_Y6['k'][gi], DES_Y6['c'][gi], r_hel[k], dl[k]))
    return hits

def eval_des_recovery(hits, R_re, albedo_g, color_dict, n_mc=400, rng=None):
    """Vectorized Monte Carlo DES Y6 recovery probability under Belyakov+22 / Bernardinelli+22 criteria."""
    M = len(hits)
    if M < 7: return 0.0
    D_km = 2.0 * R_re * R_E / 1000.0
    H_g = SOLAR_M['g'] - 2.5 * np.log10(albedo_g * D_km**2 / 9e16)
    mjds = np.fromiter((h[0] for h in hits), dtype=float, count=M)
    pdet = np.empty(M)
    for i, h in enumerate(hits):
        b = h[1]
        col = 0.0 if b == 'g' else color_dict[b]
        mb = (H_g - col) + 5.0 * np.log10(h[5] * h[6])
        pdet[i] = (h[4] / (1.0 + np.exp(np.clip(h[3] * (mb - h[2]), -50.0, 50.0)))) * DES_TRANSIENT_EFF
    u = rng.random((n_mc, M))
    dm = u < pdet[None, :]
    dm_ok = dm[dm.sum(axis=1) >= 7]
    K = len(dm_ok)
    if K == 0: return 0.0
    # Exact ARCCUT >= 180 d check (matches check_destnosim_criteria for sorted mjds)
    t1 = mjds[np.argmax(dm_ok, axis=1)]
    t2 = mjds[M - 1 - np.argmax(dm_ok[:, ::-1], axis=1)]
    c1a = dm_ok & ((mjds[None, :] - t1[:, None]) > 0.7)
    t1a = np.where(c1a.any(axis=1), mjds[np.argmax(c1a, axis=1)], t2)
    c2a = dm_ok & ((t2[:, None] - mjds[None, :]) > 0.7)
    t2a = np.where(c2a.any(axis=1), mjds[M - 1 - np.argmax(c2a[:, ::-1], axis=1)], t1)
    dm_ok = dm_ok[np.minimum(t2 - t1a, t2a - t1) >= 180.0]
    K = len(dm_ok)
    if K == 0: return 0.0
    # Exact NUNIQUE >= 7 (>0.4 d separation) & triplet (<90 d consecutive gaps) check
    prev2 = np.full(K, -1e9)
    prev1 = np.full(K, -1e9)
    n_uniq = np.zeros(K, dtype=np.int32)
    has_trip = np.zeros(K, dtype=bool)
    for m in range(M):
        tm = mjds[m]
        take = dm_ok[:, m] & ((tm - prev1) > 0.4)
        has_trip |= take & (n_uniq >= 2) & ((prev1 - prev2) < 90.0) & ((tm - prev1) < 90.0)
        prev2 = np.where(take, prev1, prev2)
        prev1 = np.where(take, tm, prev1)
        n_uniq += take
    n_ok = int(np.count_nonzero((n_uniq >= 7) & has_trip))
    return (n_ok / n_mc) * DES_LINKING_EFF

# ==============================================================================
# PART 1: PHAN ET AL. (2025, arXiv:2504.17288) LAMBERT, PARALLAX, CORRECTED SED
# ==============================================================================
print("=" * 78)
print("PART 1: 2-EPOCH LAMBERT MANIFOLD, PARALLAX & CORRECTED SED AUDIT (2504.17288)")
print("=" * 78)

u1 = radec_to_ecl(35.74075, -48.5125)
u2 = radec_to_ecl(35.18379, -49.2135)
sep_arcmin = np.degrees(np.arccos(np.clip(np.dot(u1, u2), -1.0, 1.0))) * 60.0
assert abs(sep_arcmin - 47.4586) < 1e-3
lam1 = np.degrees(np.arctan2(u1[1], u1[0])) % 360.0; bet1 = np.degrees(np.arcsin(u1[2]))
lam2 = np.degrees(np.arctan2(u2[1], u2[0])) % 360.0; bet2 = np.degrees(np.arcsin(u2[2]))
print(f"IRAS  F02211-4844:         ecliptic (lam, bet) = ({lam1:.4f}, {bet1:.4f}) deg | gal b = {radec_to_galactic(35.74075,-48.5125)[1]:.2f} deg")
print(f"AKARI J0220440-491247:     ecliptic (lam, bet) = ({lam2:.4f}, {bet2:.4f}) deg | gal b = {radec_to_galactic(35.18379,-49.2135)[1]:.2f} deg")
print(f"Angular separation:        {sep_arcmin:.4f}' (published: 47.4586')")

t1_start, t1_mid, t1_end = jd(1983, 6, 26), jd(1983, 7, 30), jd(1983, 9, 1)
t2_no, t2_yes = jd(2006, 6, 26), jd(2006, 12, 26)
t_des_s, t_des_m, t_des_e = jd(2013, 9, 1), jd(2016, 10, 1), jd(2019, 1, 1)
t_2026 = jd(2026, 12, 28)

r1_t = earth_helio_ecl(t1_mid) + 500.0 * u1; r2_t = earth_helio_ecl(t2_yes) + 502.0 * u2
dt_t = (t2_yes - t1_mid) / 365.25
v1_t, v2_t, _ = solve_lambert_izzo(r1_t, r2_t, dt_t)
r2_p, v2_p = propagate_kepler(r1_t, v1_t, dt_t)
assert np.linalg.norm(r2_p - r2_t) < 1e-11 and np.linalg.norm(v2_p - v2_t) < 1e-12
print(f"Lambert+Kepler round-trip check: |dr|={np.linalg.norm(r2_p-r2_t):.2e} AU (PASS)")

u1xu2_z = u1[0]*u2[1] - u1[1]*u2[0]
assert u1xu2_z < 0.0
rE2 = earth_helio_ecl(t2_yes)

print("\n[1A] Bound-Orbit Ceilings, Retrograde Thresholds & DES Y6 Sky Corridors:")
_b2_u2 = float(np.dot(rE2, u2))
_rE2_sq = float(np.dot(rE2, rE2))
r1_max_by_ep = {}
for ep_key, ep_name, t1 in [
    ("early", "1983-06-26 (earliest)", t1_start),
    ("mid",   "1983-07-30 (mid-IRAS)", t1_mid),
    ("late",  "1983-09-01 (latest)",   t1_end),
]:
    rE1 = earth_helio_ecl(t1); dt_yr = (t2_yes - t1) / 365.25
    term_parab = 1.5 * np.sqrt(2.0 * GM_SUN) * dt_yr

    # Exact parabolic radial infall/outfall bound: r2 in [(r1^1.5 - 1.5*sqrt(2GM)*dt)^(2/3), (r1^1.5 + ...)^(2/3)]
    def hz_max_parab(D1):
        r1v = rE1 + D1 * u1; r1m = np.linalg.norm(r1v)
        r2_lo = max(0.0, r1m**1.5 - term_parab)**(2.0 / 3.0)
        r2_hi = (r1m**1.5 + term_parab)**(2.0 / 3.0)
        D2_lo = max(1.0, -_b2_u2 + np.sqrt(max(0.0, _b2_u2**2 - _rE2_sq + r2_lo**2)))
        D2_hi = -_b2_u2 + np.sqrt(max(0.0, _b2_u2**2 - _rE2_sq + r2_hi**2))
        return max(r1v[0]*(rE2[1]+D2*u2[1]) - r1v[1]*(rE2[0]+D2*u2[0]) for D2 in (D2_lo, D2_hi))

    D1_retro = float(brentq(hz_max_parab, 50.0, 250.0, xtol=1e-9))
    r1_retro = float(np.linalg.norm(rE1 + D1_retro * u1))
    assert hz_max_parab(D1_retro + 1e-4) < 0.0

    # Continuous root-finding/optimization for bound ceiling r_max and e <= 0.6 ceiling
    def bound_margin(D1, D2):
        r1v = rE1 + D1 * u1; r2v = rE2 + D2 * u2
        r1m, r2m = np.linalg.norm(r1v), np.linalg.norm(r2v)
        c = np.linalg.norm(r2v - r1v); s = 0.5 * (r1m + r2m + c)
        lam = np.sqrt(max(0.0, 1.0 - c / s))
        return np.sqrt(2.0 * GM_SUN / s**3) * dt_yr - (2.0 / 3.0) * (1.0 - lam**3)

    def bound_peak(D1):
        res = minimize_scalar(lambda D2: -bound_margin(D1, D2), bounds=(D1 - 20.0, D1 + 20.0),
                              method='bounded', options={'xatol': 1e-10})
        return -res.fun, res.x

    D1_max = float(brentq(lambda D1: bound_peak(D1)[0], 500.0, 750.0, xtol=1e-9))
    r1_max = float(np.linalg.norm(rE1 + D1_max * u1))
    r1_max_by_ep[ep_key] = r1_max

    def min_ecc_exact(D1):
        pk, D2_star = bound_peak(D1)
        if pk <= 0.0: return 1.0
        span = np.sqrt(2.0 * GM_SUN / D1) * dt_yr * 1.3
        D2_lo = brentq(lambda D2: bound_margin(D1, D2), max(1.0, D2_star - span), D2_star, xtol=1e-9)
        D2_hi = brentq(lambda D2: bound_margin(D1, D2), D2_star, D2_star + span, xtol=1e-9)
        r1v = rE1 + D1 * u1
        def e_fn(D2):
            sol = solve_lambert_izzo(r1v, rE2 + D2 * u2, dt_yr)
            return rv_to_elements(r1v, sol[0])['e'] if (sol is not None and sol[2]) else 1.0
        res = minimize_scalar(e_fn, bounds=(D2_lo + 1e-7, D2_hi - 1e-7), method='bounded', options={'xatol': 1e-10})
        return res.fun

    D1_e06 = float(brentq(lambda D1: min_ecc_exact(D1) - 0.6, 550.0, D1_max - 1e-5, xtol=1e-9))
    r1_e06 = float(np.linalg.norm(rE1 + D1_e06 * u1))
    assert abs(min_ecc_exact(D1_e06) - 0.6) < 1e-7

    # Inclination envelope (D1 >= 200 AU) and DES Y6 sky corridor across exact bound D2 brackets
    i_min_200, i_max_200 = 180.0, 0.0
    des_ra, des_dec = [360., 0.], [90., -90.]
    for D1 in list(np.arange(200.0, D1_max - 1.0, 20.0)) + [D1_max - 1e-3]:
        pk, D2_star = bound_peak(D1)
        span = np.sqrt(2.0 * GM_SUN / D1) * dt_yr * 1.3
        D2_lo = brentq(lambda D2: bound_margin(D1, D2), max(1.0, D2_star - span), D2_star, xtol=1e-9)
        D2_hi = brentq(lambda D2: bound_margin(D1, D2), D2_star, D2_star + span, xtol=1e-9)
        r1v = rE1 + D1 * u1
        for D2 in np.linspace(D2_lo + 1e-5, D2_hi - 1e-5, 25):
            r2v = rE2 + D2 * u2
            sol = solve_lambert_izzo(r1v, r2v, dt_yr)
            if sol is None or not sol[2]: continue
            v1, v2, _ = sol; el = rv_to_elements(r1v, v1)
            i_min_200 = min(i_min_200, el['i']); i_max_200 = max(i_max_200, el['i'])
            for te in (t_des_s, t_des_m, t_des_e):
                rt, _ = propagate_kepler(r2v, v2, (te - t2_yes)/365.25)
                rat, dect = ecl_to_radec(rt - earth_helio_ecl(te))
                des_ra[0]=min(des_ra[0],rat); des_ra[1]=max(des_ra[1],rat)
                des_dec[0]=min(des_dec[0],dect); des_dec[1]=max(des_dec[1],dect)
    assert i_min_200 > 100.0 and r1_max <= 701.0
    print(f"  {ep_name:22s}: r_max={r1_max:6.2f} AU (e<=0.6: {r1_e06:6.2f} AU), D_retro={D1_retro:6.2f} AU (r_retro={r1_retro:6.2f} AU), i(D1>=200) in [{i_min_200:.2f}, {i_max_200:.2f}] deg")
    print(f"    DES Y6 corridor: RA [{des_ra[0]:.3f}, {des_ra[1]:.3f}], Dec [{des_dec[0]:.3f}, {des_dec[1]:.3f}]")

# Astrometric MC (IRAS 30", AKARI 15", N=1000) — consistently maximizing heliocentric r1 over bound (D1, D2)
rng = np.random.default_rng(42)
rE1_mid = earth_helio_ecl(t1_mid); dt_mid = (t2_yes - t1_mid) / 365.25
rmax_mc, i500_mc = [], []
for _ in range(1000):
    d1, d2 = rng.normal(0, 30.0/3600.0, 2), rng.normal(0, 15.0/3600.0, 2)
    u1p = radec_to_ecl(35.74075 + d1[0]/np.cos(np.radians(-48.5125)), -48.5125 + d1[1])
    u2p = radec_to_ecl(35.18379 + d2[0]/np.cos(np.radians(-49.2135)), -49.2135 + d2[1])
    def fpar_opt(D1):
        r1v = rE1_mid + D1*u1p; r1m = np.linalg.norm(r1v)
        def neg_m(D2):
            r2v = rE2 + D2*u2p; r2m = np.linalg.norm(r2v)
            c = np.linalg.norm(r2v - r1v); s = 0.5*(r1m + r2m + c)
            lam = np.sqrt(max(0.0, 1.0 - c/s))
            return -(np.sqrt(2.0*GM_SUN/s**3)*dt_mid - (2.0/3.0)*(1.0 - lam**3))
        res = minimize_scalar(neg_m, bounds=(D1 - 15.0, D1 + 15.0), method='bounded', options={'xatol': 1e-7})
        return -res.fun
    D1_mc = brentq(fpar_opt, 500.0, 800.0, xtol=1e-7)
    rmax_mc.append(float(np.linalg.norm(rE1_mid + D1_mc*u1p)))
    h = np.cross(rE1_mid + 500.0*u1p, rE2 + 500.0*u2p)
    i500_mc.append(np.degrees(np.arccos(h[2]/np.linalg.norm(h))))
print(f"  Astrometric MC (mid-IRAS, 30/15 arcsec): r_max = {np.mean(rmax_mc):.2f} +- {np.std(rmax_mc):.2f} AU, i(500 AU) = {np.mean(i500_mc):.2f} +- {np.std(i500_mc):.2f} deg")

print("\n[1B] Minimum-Energy Bound Lambert Orbits, Circular Distance & 67-Day IRAS Parallax Audit:")
# Compare true circular Keplerian distance vs Phan+25 Eq. (1) (Cowan+16 Eq. 4's rounded 0.3"/day = 42'/23yr vs exact 0.1916"/day = 26.82'/23yr)
_d_nopar = (2.0 * np.pi * dt_mid / np.radians(sep_arcmin / 60.0))**(2.0 / 3.0)
_d_eq1 = 700.0 * (42.0 / sep_arcmin)**(2.0 / 3.0)
_dE_op = rE2 - rE1_mid; _dE_op_perp = _dE_op - np.dot(_dE_op, u1) * u1
_r1_550 = rE1_mid + 550.0 * u1; _r2_550 = rE2 + 550.0 * u2
_hel_sep = np.degrees(np.arccos(np.dot(_r1_550, _r2_550) / (np.linalg.norm(_r1_550) * np.linalg.norm(_r2_550)))) * 60.0
_tot_par_550 = np.degrees(np.linalg.norm(_dE_op_perp) / 550.0) * 60.0
print(f"  Parallax-free exact circular distance (dt={dt_mid:.3f} yr): {_d_nopar:.1f} AU (Phan+25 Eq. 1 gives {_d_eq1:.1f} AU via 1.57x-rounded 42'/23yr at 700 AU)")
print(f"  1983 Jul->2006 Dec Earth shift: |drE|={np.linalg.norm(_dE_op):.3f} AU (|drE_perp|={np.linalg.norm(_dE_op_perp):.3f} AU, total parallax={_tot_par_550:.2f}' at 550 AU); reduces helio sep to {_hel_sep:.2f}' (-{sep_arcmin-_hel_sep:.2f}')")
_circ_ds = []
for _elbl, _t1 in [("earliest", t1_start), ("mid", t1_mid), ("latest", t1_end)]:
    _rE1 = earth_helio_ecl(_t1); _dt = (t2_yes - _t1) / 365.25
    _be, _bd = 99.0, 0.0
    for _D1 in np.linspace(510.0, 590.0, 161):
        _rs = minimize_scalar(lambda D2: rv_to_elements(_rE1 + _D1*u1, solve_lambert_izzo(_rE1 + _D1*u1, rE2 + D2*u2, _dt)[0])['e'],
                              bounds=(_D1 - 6.0, _D1 + 6.0), method='bounded')
        _ev = rv_to_elements(_rE1 + _D1*u1, solve_lambert_izzo(_rE1 + _D1*u1, rE2 + _rs.x*u2, _dt)[0])['e']
        if _ev < _be: _be, _bd = _ev, _D1
    _circ_ds.append((_elbl, _bd, _be))
print("  Exact circular (min-e) Lambert D1: " + ", ".join(f"{l}={d:.1f} AU (e={e:.4f})" for l, d, e in _circ_ds))
_drE_67 = earth_helio_ecl(t1_end) - earth_helio_ecl(t1_start)
_drE_67_perp = _drE_67 - np.dot(_drE_67, u1) * u1
_d_stat60 = np.linalg.norm(_drE_67_perp) * 206264.806247 / 60.0
print(f"  67-day IRAS Earth shift (1983 Jun 26-Sep 01): |drE|={np.linalg.norm(_drE_67):.3f} AU, |drE_perp|={np.linalg.norm(_drE_67_perp):.3f} AU => <=60\" stationarity requires d>={_d_stat60:.1f} AU")
phan_circ_el = None
for D1 in [300.0, 400.0, 500.0, 550.0, 600.0, 650.0, 670.0]:
    res = minimize_scalar(lambda D2: rv_to_elements(rE1_mid + D1*u1, solve_lambert_izzo(rE1_mid + D1*u1, rE2 + D2*u2, dt_mid)[0])['E'],
                          bounds=(D1 - 12.0, D1 + 12.0), method='bounded')
    D2 = res.x
    v1, v2, _ = solve_lambert_izzo(rE1_mid + D1*u1, rE2 + D2*u2, dt_mid)
    el = rv_to_elements(rE1_mid + D1*u1, v1)
    if D1 == 550.0: phan_circ_el = el
    rs, _ = propagate_kepler(rE1_mid + D1*u1, v1, (t1_start - t1_mid)/365.25)
    re, _ = propagate_kepler(rE1_mid + D1*u1, v1, (t1_end - t1_mid)/365.25)
    us = rs - earth_helio_ecl(t1_start); us /= np.linalg.norm(us)
    ue = re - earth_helio_ecl(t1_end);   ue /= np.linalg.norm(ue)
    shift_67d = np.degrees(np.arccos(np.clip(np.dot(us, ue), -1.0, 1.0))) * 3600.0
    print(f"  D1={D1:5.1f} AU: a={el['a']:7.1f}, e={el['e']:.4f}, q={el['q']:5.1f}, i={el['i']:6.2f}deg | 67d IRAS={shift_67d:5.1f} arcsec ({shift_67d/60:.2f} arcmin)")
    if D1 <= 670.0: assert shift_67d > 300.0

print("\n[1C] CORRECTED 3-Band Far-IR Blackbody Audit (Request 3 — Incompatibility Claim Withdrawn):")
print("  Official IRAS FSC v2.0 (IPAC/IRSA) for F02211-4844:")
print("    60 um: fnu=0.2396 Jy, fqual=3 (high), relunc=16% | 100 um: fnu=0.5164 Jy, fqual=2 (moderate), relunc=23%")
print("    65 um (AKARI-MUSL): S65=0.09 Jy flagged by Phan+25 Sec 4.1 & 5 as potentially unreliable -> excluded from fit.")
lams3 = np.array([60.0, 90.0, 100.0])
for flbl, obs3 in [
    ("Phan+25 Table 2 (0.24, 0.27, 0.52 Jy)",     np.array([0.24, 0.27, 0.52])),
    ("Exact IRAS FSC + AKARI (0.2396,0.27,0.5164)", np.array([0.2396, 0.27, 0.5164])),
]:
    print(f"  -- {flbl} --")
    for ulbl, rel in [
        ("Previous uniform 15%/15%/15% (deprecated)", np.array([0.15, 0.15, 0.15])),
        ("IRAS FSC 16%/23% + AKARI 15%",              np.array([0.16, 0.15, 0.23])),
        ("IRAS FSC 16%/23% + AKARI 20%",              np.array([0.16, 0.20, 0.23])),
    ]:
        sig = rel * obs3
        def c2_fn(T):
            b = np.array([B_nu(l, T) for l in lams3])
            A = np.sum(obs3 * b / sig**2) / np.sum(b**2 / sig**2)
            return float(np.sum(((obs3 - A*b)/sig)**2))
        ro = minimize_scalar(c2_fn, bounds=(10.0, 200.0), method='bounded')
        pv = float(chi2.sf(ro.fun, df=1))
        print(f"    {ulbl:42s}: best T={ro.x:5.2f} K, chi2={ro.fun:5.2f} (1 d.o.f., p={pv:.4f})")
        if "16%/23% + AKARI 15%" in ulbl: assert 3.9 < ro.fun < 4.2 and pv > 0.04
        if "16%/23% + AKARI 20%" in ulbl: assert 3.5 < ro.fun < 3.8 and pv > 0.05

# ==============================================================================
# PART 2: THERMAL-OPTICAL COUPLING & EXPOSURE-/CCD-LEVEL DES Y6 DESTNOSIM AUDIT
# ==============================================================================
print("\n" + "=" * 78)
print("PART 2: THERMAL-OPTICAL COUPLING & DES Y6 DESTNOSIM RECOVERY PROBABILITIES")
print("=" * 78)

_dt = implied_distance_au(3.5, 0.89, 47.0, 90.0, emiss=0.7)
assert abs(opt_mag(3.5, _dt, 0.3, M_SUN_R) - coupled_opt_mag(0.89, 90.0, 47.0, 3.5, 0.3, emiss=0.7, m_sun=M_SUN_R)) < 1e-12
print("Closed-form thermal-optical flux coupling identity verified to <1e-12 mag (PASS)")
print(f"Loaded {DES_Y6['N']} official DES Y6 y6a1c griz exposures (MJD {DES_Y6['mjd'].min():.1f}-{DES_Y6['mjd'].max():.1f}) + 62-bit active-CCD masks.")

print("\n[2A] Official DES Y6 Footprint Polygon (des-round19-poly.txt) Inclusion:")
for name, ra, dec in [
    ("Phan+25 IRAS 1983 (F02211-4844)",       35.74075, -48.5125),
    ("Phan+25 AKARI 2006 (J0220440-491247)",  35.18379, -49.2135),
    ("Phan+25 DES-Y6 corridor center (2016)", 35.26,    -49.48),
    ("Chen+25 Cand 1 2007 (J0250422-150114)", 42.676,   -15.021),
    ("Chen+25 Cand 2 2006 (J0301112-164240)", 45.297,   -16.711),
]:
    ins, dist = point_in_des(ra, dec)
    _, gb = radec_to_galactic(ra, dec)
    assert ins
    print(f"  {name:40s}: INSIDE DES Y6 = {ins} (margin={dist:5.2f} deg, gal b={gb:+6.2f} deg)")
for d_chk in [115.0, 200.0, 300.0, 500.0]:
    dth = np.degrees((np.sqrt(2.0 * GM_SUN / d_chk) * 12.5 + 2.0) / d_chk)
    print(f"  Max 12.5-yr bound displacement (v<=v_esc + 2 AU parallax) at d={d_chk:5.1f} AU: {dth:.2f} deg")
assert np.degrees((np.sqrt(2.0 * GM_SUN / 115.0) * 12.5 + 2.0) / 115.0) < 6.44

print("\n[2B] Phan et al. (2025) Analytic DES r-band Brightness & Full DES Y6 DESTNOSIM Recovery:")
r_max_mid_au = r1_max_by_ep['mid']
r_max_early_au = r1_max_by_ep['early']
for R_re, lbl in [(1.98, "Russell&W25 min (1.98 Re)"), (2.31, "Russell&W25 med (2.31 Re)"), (2.57, "Russell&W25 max (2.57 Re)"),
                  (2.94, "Phan min 7Me (2.94 Re)"), (3.55, "12Me (3.55 Re)"), (3.95, "Phan max 17Me (3.95 Re)")]:
    for d, dtag in [(550.0, "mid-circ"), (r_max_mid_au, "mid r_max"), (r_max_early_au, "early r_max")]:
        r03 = opt_mag(R_re, d, 0.30, M_SUN_R); r01 = opt_mag(R_re, d, 0.10, M_SUN_R)
        pmax = 0.10 * 10.0**(-0.4 * (23.8 - r01))
        print(f"  {lbl:26s} at d={d:6.2f} AU ({dtag:11s}): r(.3)={r03:5.2f}, r(.1)={r01:5.2f} | r>23.8 => p_max={pmax:.4f}")

# Inject 83 bound Lambert orbits spanning 1983 Jun-Sep & D1=300-670 AU into DES Y6 exposures & CCDs
idx_phan = np.where(sep_deg(DES_Y6['ra'], DES_Y6['dec'], 35.3, -49.4) < 2.5)[0]
phan_orbits = []
for ep_lbl, t1 in [("early", t1_start), ("mid", t1_mid), ("late", t1_end)]:
    rE1 = earth_helio_ecl(t1); dt_yr = (t2_yes - t1) / 365.25
    for D1 in [300.0, 400.0, 500.0, 550.0, 600.0, 640.0, 670.0]:
        dD_max = np.sqrt(2.0 * GM_SUN / D1) * dt_yr
        for frac in [-0.6, -0.3, 0.0, 0.3, 0.6]:
            D2 = D1 + frac * dD_max
            sol = solve_lambert_izzo(rE1 + D1*u1, rE2 + D2*u2, dt_yr)
            if sol is None or not sol[2]: continue
            el = rv_to_elements(rE1 + D1*u1, sol[0])
            hits = observe_orbit_des_y6(rE2 + D2*u2, sol[1], t2_yes, idx_phan)
            ts = np.array([h[0] for h in hits])
            ok_g, nuniq_g, arc_g = check_destnosim_criteria(ts, 90.0) if len(ts) else (False, 0, 0.0)
            phan_orbits.append(dict(ep=ep_lbl, D1=D1, D2=D2, frac=frac, a=el['a'], e=el['e'],
                                   hits=hits, ok_g=ok_g, nuniq=nuniq_g, arc=arc_g))

assert len(phan_orbits) >= 80 and all(o['ok_g'] for o in phan_orbits)
print(f"\n  DESTNOSIM injection of {len(phan_orbits)} bound Phan+25 Lambert orbits (1983 Jun-Sep, D1=300-670 AU):")
print(f"    CCD hits: min={min(len(o['hits']) for o in phan_orbits)}, med={np.median([len(o['hits']) for o in phan_orbits]):.1f}, max={max(len(o['hits']) for o in phan_orbits)}")
print(f"    Geometric NUNIQUE nights: min={min(o['nuniq'] for o in phan_orbits)}, med={np.median([o['nuniq'] for o in phan_orbits]):.1f}, max={max(o['nuniq'] for o in phan_orbits)}")
print(f"    Geometric ARCCUT (days):  min={min(o['arc'] for o in phan_orbits):.1f}, med={np.median([o['arc'] for o in phan_orbits]):.1f}, max={max(o['arc'] for o in phan_orbits):.1f} | 100.0% meet geometric linking criteria")
print("    Late-IRAS D1=600-640 AU band-by-band active-CCD hit breakdown (inter-CCD-gap diagnostic):")
for o in phan_orbits:
    if o['ep'] == 'late' and o['D1'] in (600.0, 640.0):
        bc = {b: sum(1 for h in o['hits'] if h[1] == b) for b in 'griz'}
        print(f"      late D1={o['D1']:5.1f} AU (frac={o['frac']:+.1f}, a={o['a']:6.1f} AU, e={o['e']:.3f}): {len(o['hits']):2d} hits ({bc['g']}g, {bc['r']}r, {bc['i']}i, {bc['z']}z)")

rng_des = np.random.default_rng(2026)
ALL_COLOR_NAMES = ['Solar (Fiducial)', 'Fortney 40K 0.1CH4', 'Neptune-like', 'Super-Ganymede', 'Super-KBO']
for R_re, rlbl in [(1.98, "1.98 Re (Russell&W25 min)"), (2.57, "2.57 Re (Russell&W25 max)"), (2.94, "2.94 Re (Phan min 7Me)"), (3.95, "3.95 Re (Phan max 17Me)")]:
    print(f"  [Phan+25 DES Y6 P_rec across {len(phan_orbits)} bound orbits, R = {rlbl} (p in DES g ref band; all 5 Belyakov+22 Table 1 models)]:")
    for p_g in [0.30, 0.20, 0.10, 0.05]:
        for cname in ALL_COLOR_NAMES:
            probs = [eval_des_recovery(o['hits'], R_re, p_g, COLOR_MODELS[cname], n_mc=400, rng=rng_des) for o in phan_orbits]
            p550 = np.mean([probs[i] for i, o in enumerate(phan_orbits) if o['D1'] == 550.0])
            p670 = np.mean([probs[i] for i, o in enumerate(phan_orbits) if o['D1'] == 670.0])
            print(f"    p={p_g:.2f} | {cname:18s}: mean={100*np.mean(probs):5.1f}% (med={100*np.median(probs):5.1f}%, min={100*np.min(probs):5.1f}%) | D=550:{100*p550:5.1f}% | D=670:{100*p670:5.1f}%")
            if p_g >= 0.20 and cname in ('Solar (Fiducial)', 'Super-Ganymede', 'Super-KBO') and R_re >= 2.5:
                assert np.mean(probs) > 0.985

print("\n[2C] Chen et al. (2025, arXiv:2506.12854) Thermal-Optical Bounds Across All 18 Exact Fortney+16 Table 1 Models + Russell&W25 + 53K:")
for cname, S_min, S_mean in [("Cand 1 (J0250422-150114: 0.61/1.62 Jy)", 0.61, 1.115),
                             ("Cand 2 (J0301112-164240: 1.27/0.51 Jy)", 0.51, 0.890)]:
    print(f"  -- {cname} (emiss=1.0 conservative upper-d bound) --")
    r_f16_03, r_f16_01, p_f16, d_f16 = [], [], [], []
    for mlbl, Mm, Rre, Teff in PHYSICAL_P9_MODELS:
        dm = implied_distance_au(Rre, S_mean, Teff, 90.0, 1.0)
        dl = implied_distance_au(Rre, S_min,  Teff, 90.0, 1.0)
        rm03 = coupled_opt_mag(S_mean, 90.0, Teff, Rre, 0.30, 1.0, M_SUN_R)
        rl03 = coupled_opt_mag(S_min,  90.0, Teff, Rre, 0.30, 1.0, M_SUN_R)
        rl01 = coupled_opt_mag(S_min,  90.0, Teff, Rre, 0.10, 1.0, M_SUN_R)
        pmax = 0.10 * 10.0**(-0.4 * (23.8 - rl01))
        if mlbl.startswith("Fortney16"):
            r_f16_03.append(rl03); r_f16_01.append(rl01); p_f16.append(pmax); d_f16.append(dl)
        assert rl01 < 23.4
        print(f"    {mlbl:36s} | d_mn={dm:5.1f} r_mn(.3)={rm03:5.2f} | d_min={dl:5.1f} r_min(.3)={rl03:5.2f} r_min(.1)={rl01:5.2f} | p_max={pmax:.4f}")
    print(f"    >> Fortney16 (all 18 5-20Me models, S_min): d={min(d_f16):.1f}-{max(d_f16):.1f} AU, r(.3)={min(r_f16_03):.2f}-{max(r_f16_03):.2f}, r(.1)={min(r_f16_01):.2f}-{max(r_f16_01):.2f}, p_max={min(p_f16):.4f}-{max(p_f16):.4f}")

print("\n[2D] Chen et al. (2025) Exposure- & CCD-Level DES Y6 DESTNOSIM Recovery (Isotropic & Prograde P9 Bound Ensembles):")
def sample_chen_orbits(r0, n_orb, mode, rng_o):
    r0m = np.linalg.norm(r0); v_esc = np.sqrt(2.0 * GM_SUN / r0m)
    vs = []
    while len(vs) < n_orb:
        vd = rng_o.normal(size=3); vd /= np.linalg.norm(vd)
        v = rng_o.uniform(0.20, 0.95) * v_esc * vd
        if mode == 'prograde':
            el = rv_to_elements(r0, v)
            if el['E'] >= 0 or el['i'] > 35.0 or el['e'] > 0.60:
                continue
        vs.append(v)
    return vs

for cname, ra0, dec0, jd0, Smin, Smean in [
    ("Cand 1 (J0250422-150114, 2007-07-28)", 42.676, -15.021, jd(2007, 7, 28), 0.61, 1.115),
    ("Cand 2 (J0301112-164240, 2006-07-30)", 45.297, -16.711, jd(2006, 7, 30), 0.51, 0.890),
]:
    idx_c = np.where(sep_deg(DES_Y6['ra'], DES_Y6['dec'], ra0, dec0) < 4.8)[0]
    u0 = radec_to_ecl(ra0, dec0); rE0 = earth_helio_ecl(jd0)
    print(f"  -- {cname} (N_exp={len(idx_c)} griz exposures within 4.8 deg) --")
    for mlbl, Rre, Teff, S_use, flbl in [
        ("Fortney16  5Me (2.71Re, 38.9K)", 2.71, 38.9, Smin,  "S_min"),
        ("Fortney16 10Me (3.46Re, 48.3K)", 3.46, 48.3, Smin,  "S_min"),
        ("Fortney16 20Me (4.72Re, 50.6K)", 4.72, 50.6, Smin,  "S_min"),
        ("Fortney16 20Me (6.74Re, 46.2K)", 6.74, 46.2, Smin,  "S_min"),
        ("Russell&W25 6.6Me (2.57Re, 47K)",2.57, 47.0, Smin,  "S_min"),
        ("Extreme  17Me (3.95Re, 53.0K)",  3.95, 53.0, Smin,  "S_min"),
        ("Extreme  17Me (3.95Re, 53.0K)",  3.95, 53.0, Smean, "S_mean"),
    ]:
        d0 = implied_distance_au(Rre, S_use, Teff, 90.0, 1.0)
        r0 = rE0 + d0 * u0
        for mode in ['isotropic', 'prograde']:
            if mode == 'prograde' and mlbl not in ("Fortney16 10Me (3.46Re, 48.3K)", "Fortney16 20Me (4.72Re, 50.6K)", "Extreme  17Me (3.95Re, 53.0K)"):
                continue
            vs = sample_chen_orbits(r0, 200, mode, rng_des)
            hlist = [observe_orbit_des_y6(r0, v0, jd0, idx_c) for v0 in vs]
            g_ok = []; nuniqs = []; arccuts = []
            for h in hlist:
                ts = np.array([x[0] for x in h])
                ok, nu, ac = check_destnosim_criteria(ts, 90.0) if len(ts) else (False, 0, 0.0)
                g_ok.append(ok); nuniqs.append(nu); arccuts.append(ac)
            psol3 = np.mean([eval_des_recovery(h, Rre, 0.30, COLOR_MODELS['Solar (Fiducial)'],   150, rng_des) for h in hlist])
            psol1 = np.mean([eval_des_recovery(h, Rre, 0.10, COLOR_MODELS['Solar (Fiducial)'],   150, rng_des) for h in hlist])
            pf401 = np.mean([eval_des_recovery(h, Rre, 0.10, COLOR_MODELS['Fortney 40K 0.1CH4'], 150, rng_des) for h in hlist])
            pnep5 = np.mean([eval_des_recovery(h, Rre, 0.50, COLOR_MODELS['Neptune-like'],       150, rng_des) for h in hlist])
            pnep1 = np.mean([eval_des_recovery(h, Rre, 0.10, COLOR_MODELS['Neptune-like'],       150, rng_des) for h in hlist])
            pgan1 = np.mean([eval_des_recovery(h, Rre, 0.10, COLOR_MODELS['Super-Ganymede'],     150, rng_des) for h in hlist])
            pkbo1 = np.mean([eval_des_recovery(h, Rre, 0.10, COLOR_MODELS['Super-KBO'],          150, rng_des) for h in hlist])
            assert psol3 > 0.98 and psol1 > 0.96 and pf401 > 0.93 and pgan1 > 0.98 and pkbo1 > 0.98
            print(f"    {mlbl:30s} [{flbl:6s},{mode:9s}] d0={d0:5.1f}AU | geom={100*np.mean(g_ok):5.1f}% (med NUNIQ={np.median(nuniqs):4.1f}, ARCCUT={np.median(arccuts):6.1f}d) | P_rec: Sol(.3)={100*psol3:5.1f}%, Sol(.1)={100*psol1:5.1f}%, F40(.1)={100*pf401:5.1f}%, Nep(.5)={100*pnep5:5.1f}%, Nep(.1)={100*pnep1:5.1f}%, Gan(.1)={100*pgan1:5.1f}%, KBO(.1)={100*pkbo1:5.1f}%")

# ==============================================================================
# PART 3: CLUSTERING CONFIRMATION OF SIRAJ+26 (2604.25990) & LEE CALIBRATION
# ==============================================================================
print("\n" + "=" * 78)
print("PART 3: ETNO CLUSTERING CONFIRMATION OF SIRAJ+26 (2604.25990) & LEE AUDIT")
print("=" * 78)

def kuiper_V(x1, x2):
    x1 = np.sort(np.mod(x1, 360.0)); x2 = np.sort(np.mod(x2, 360.0))
    pts = np.sort(np.concatenate([x1, x2]))
    diff = np.searchsorted(x1, pts, side='right')/len(x1) - np.searchsorted(x2, pts, side='right')/len(x2)
    return float(np.max(diff) + np.max(-diff))

def kuiper_p_asymp(V, n1, n2):
    Ne = n1 * n2 / (n1 + n2)
    lam = (np.sqrt(Ne) + 0.155 + 0.24 / np.sqrt(Ne)) * V
    if lam < 0.4: return 1.0
    j = np.arange(1, 50)
    return float(np.clip(2.0 * np.sum((4.0 * j**2 * lam**2 - 1.0) * np.exp(-2.0 * j**2 * lam**2)), 0.0, 1.0))

def watson_U2(x1, x2):
    x1, x2 = np.mod(x1, 360.0), np.mod(x2, 360.0)
    n1, n2 = len(x1), len(x2); N = n1 + n2
    order = np.argsort(np.concatenate([x1, x2]))
    grp = np.concatenate([np.zeros(n1, dtype=int), np.ones(n2, dtype=int)])[order]
    d = np.cumsum(grp == 0)/n1 - np.cumsum(grp == 1)/n2
    return float((n1 * n2 / N**2) * np.sum((d - np.mean(d))**2))

def rayleigh_stats(angles_deg):
    rad = np.radians(angles_deg); n = len(rad)
    C, S = np.sum(np.cos(rad)), np.sum(np.sin(rad))
    Rbar = np.hypot(C, S) / n; z = n * Rbar**2
    p = np.exp(-z) * (1.0 + (2*z - z**2)/(4*n) - (24*z - 132*z**2 + 76*z**3 - 9*z**4)/(288*n**2))
    sig_circ = float(np.degrees(np.sqrt(-2.0 * np.log(max(Rbar, 1e-12)))))
    return float(Rbar), float(np.degrees(np.arctan2(S, C)) % 360.0), sig_circ, float(np.clip(p, 0.0, 1.0))

def e_vec_mc(a, q, inc_deg, varpi_deg, Om_deg, Nmc=100000, seed=7):
    rng_e = np.random.default_rng(seed)
    e = 1.0 - q / a; inc = np.radians(inc_deg)
    Om0 = np.radians(Om_deg); om0 = np.radians(varpi_deg - Om_deg)
    obs = float(np.linalg.norm([
        np.mean(e*(np.cos(Om0)*np.cos(om0) - np.sin(Om0)*np.sin(om0)*np.cos(inc))),
        np.mean(e*(np.sin(Om0)*np.cos(om0) + np.cos(Om0)*np.sin(om0)*np.cos(inc))),
        np.mean(e*(np.sin(om0)*np.sin(inc)))
    ]))
    Om = rng_e.uniform(0, 2*np.pi, size=(Nmc, len(a)))
    om = rng_e.uniform(0, 2*np.pi, size=(Nmc, len(a)))
    mx = np.mean(e*(np.cos(Om)*np.cos(om) - np.sin(Om)*np.sin(om)*np.cos(inc)), axis=1)
    my = np.mean(e*(np.sin(Om)*np.cos(om) + np.cos(Om)*np.sin(om)*np.cos(inc)), axis=1)
    mz = np.mean(e*(np.sin(om)*np.sin(inc)), axis=1)
    return obs, float(np.mean(np.sqrt(mx**2 + my**2 + mz**2) >= obs))

def p2sig2(p): return float(norm.isf(p / 2.0))
def p2sig1(p): return float(norm.isf(p))

def perm_and_lee(a_arr, w_arr, Nperm=10000, seed=42):
    rng_p = np.random.default_rng(seed)
    order = np.argsort(a_arr); a_s = a_arr[order]; w_s = np.mod(w_arr[order], 360.0)
    N = len(a_s); k_fix = int(np.sum(a_s <= 170.0))
    V_obs = kuiper_V(w_s[:k_fix], w_s[k_fix:])
    U2_obs = watson_U2(w_s[:k_fix], w_s[k_fix:])
    valid_ks = [k for k in range(10, N - 9) if 110.0 <= a_s[k] <= 320.0]
    def scan(wv):
        bp, bk = 1.0, -1
        for k in valid_ks:
            p = kuiper_p_asymp(kuiper_V(wv[:k], wv[k:]), k, N - k)
            if p < bp: bp, bk = p, k
        return bp, bk
    pmin_obs, kbest = scan(w_s)
    cV = cU = cG = 0
    for _ in range(Nperm):
        wp = rng_p.permutation(w_s)
        if kuiper_V(wp[:k_fix], wp[k_fix:]) >= V_obs - 1e-12: cV += 1
        if watson_U2(wp[:k_fix], wp[k_fix:]) >= U2_obs - 1e-12: cU += 1
        if scan(wp)[0] <= pmin_obs + 1e-12: cG += 1
    return dict(V=V_obs, p_ka=kuiper_p_asymp(V_obs, k_fix, N-k_fix), p_kp=(cV+1)/(Nperm+1),
                U2=U2_obs, p_up=(cU+1)/(Nperm+1), a_best=0.5*(a_s[kbest-1]+a_s[kbest]),
                p_min=pmin_obs, p_lee=(cG+1)/(Nperm+1), n_splits=len(valid_ks))

# [3A] Direct replication of Siraj, Chyba & Tremaine (2026, arXiv:2604.25990) Table 1 Simple row (a > 160 AU, 1-sided Z)
print("[3A] Direct Replication of Siraj, Chyba & Tremaine (2026) Table 1 'Simple' Row (a > 160 AU, 1-sided Z):")
for lbl, ds, pub in [
    ("SCT25 (a>160, N=21)",             [o for o in SCT25_TABLE1 if o[1] > 160.0], "2.8 sig, 67 +- 66 deg"),
    ("SCT25+KQ14+OF201 (a>160, N=23)",  [o for o in SCT25_TABLE1 if o[1] > 160.0] + [OBJ_KQ14, OBJ_OF201], "(intermediate)"),
    ("SCT26 outer (a>160, N=25)",       [o for o in SCT25_TABLE1 if o[1] > 160.0] + [OBJ_KQ14, OBJ_OF201, OBJ_RR205, OBJ_FX26], "1.6 sig, 58 +- 84 deg"),
]:
    Rb, mu, sc, pr = rayleigh_stats([o[4] for o in ds])
    print(f"  {lbl:32s}: Rbar={Rb:.4f}, mu={mu:5.1f} +- {sc:4.1f} deg, p={pr:.5f}, Z_1s={p2sig1(pr):.2f}sig (2s={p2sig2(pr):.2f}sig) | SCT26 pub: {pub}")
    if "N=21" in lbl: assert abs(p2sig1(pr) - 2.8) < 0.1 and abs(mu - 67.0) < 1.0
    if "N=25" in lbl: assert abs(p2sig1(pr) - 1.67) < 0.1 and abs(mu - 58.0) < 1.0

# [3B] Two-sample Kuiper/Watson, 3D |<e>|, and Monte Carlo Look-Elsewhere Calibration
datasets = [
    ("SCT25 original (N=51, a<1000)",                        SCT25_TABLE1),
    ("SCT25 + 2023 KQ14 + 2017 OF201 (N=53, a<1000)",        SCT25_TABLE1 + [OBJ_KQ14, OBJ_OF201]),
    ("SCT25 + 4 SCT26 a>160 objs (N=55, a<1000)*",           SCT25_TABLE1 + [OBJ_KQ14, OBJ_OF201, OBJ_RR205, OBJ_FX26]),
    ("SCT25 + KQ14 + OF201 + Leleakuhonua (N=54, all-a)",    SCT25_TABLE1 + [OBJ_KQ14, OBJ_OF201, OBJ_LELE]),
    ("SCT25 + 4 SCT26 + Leleakuhonua (N=56, all-a)*",        SCT25_TABLE1 + [OBJ_KQ14, OBJ_OF201, OBJ_RR205, OBJ_FX26, OBJ_LELE]),
    ("Strict 4-Gyr STABLE only (SCT25+KQ14, N=43)",          [o for o in SCT25_TABLE1 + [OBJ_KQ14] if not o[6]]),
]
print("\n[3B] Complementary Two-Sample Nonparametric Tests & Monte Carlo Look-Elsewhere Calibration:")
print("  (*Note: SCT26's 5 untabulated 90<a<=160 AU additions are not in SCT25 Table 1.)")
for lbl, ds in datasets:
    aa = np.array([o[1] for o in ds]); qq = np.array([o[2] for o in ds])
    ii = np.array([o[3] for o in ds]); ww = np.array([o[4] for o in ds]); OO = np.array([o[5] for o in ds])
    mo = aa > 170.0
    st = perm_and_lee(aa, ww, Nperm=10000, seed=42)
    Rb, mang, sc, pray = rayleigh_stats(ww[mo])
    eobs, pe = e_vec_mc(aa[mo], qq[mo], ii[mo], ww[mo], OO[mo], Nmc=100000, seed=7)
    print(f"\n  [{lbl}] (N_in={np.sum(~mo)}, N_out={np.sum(mo)})")
    print(f"    Kuiper (170 AU): V={st['V']:.4f}, p_asymp={st['p_ka']:.5f} (2s={p2sig2(st['p_ka']):.2f}s), p_perm={st['p_kp']:.5f} (2s={p2sig2(st['p_kp']):.2f}s, 1s={p2sig1(st['p_kp']):.2f}s)")
    print(f"    Watson U^2:      U2={st['U2']:.4f}, p_perm={st['p_up']:.5f} (2s={p2sig2(st['p_up']):.2f}s)")
    print(f"    LEE ({st['n_splits']} splits): a_best={st['a_best']:.1f} AU, p_min={st['p_min']:.5f} -> p_LEE={st['p_lee']:.5f} (2s={p2sig2(st['p_lee']):.2f}s, 1s={p2sig1(st['p_lee']):.2f}s) [TF={st['p_lee']/st['p_min']:.1f}x]")
    print(f"    Rayleigh/3D<e>:  Rbar={Rb:.4f} (<w>={mang:.1f}deg, p={pray:.5f}, 2s={p2sig2(pray):.2f}s, 1s={p2sig1(pray):.2f}s) | |<e>|={eobs:.4f} (p={pe:.5f}, 2s={p2sig2(pe):.2f}s)")

# Sensitivity of N=55 to SCT26's 5 untabulated 90 < a <= 160 AU inner additions (N=60)
rng_in5 = np.random.default_rng(777)
ds55 = SCT25_TABLE1 + [OBJ_KQ14, OBJ_OF201, OBJ_RR205, OBJ_FX26]
aa55 = np.array([o[1] for o in ds55]); ww55 = np.array([o[4] for o in ds55])
kp_in5, lee_in5 = [], []
for tr in range(25):
    st5 = perm_and_lee(np.concatenate([aa55, rng_in5.uniform(90.5, 159.5, 5)]),
                       np.concatenate([ww55, rng_in5.uniform(0.0, 360.0, 5)]), Nperm=400, seed=100 + tr)
    kp_in5.append(st5['p_kp']); lee_in5.append(st5['p_lee'])
print(f"\n  [Sensitivity: N=55 + 5 uniform random 90<a<=160 AU inner draws -> N=60 (25 realizations)]")
print(f"    Kuiper p_perm: med={np.median(kp_in5):.4f} (IQR [{np.percentile(kp_in5,25):.4f}, {np.percentile(kp_in5,75):.4f}]) | p_LEE: med={np.median(lee_in5):.4f} (IQR [{np.percentile(lee_in5,25):.4f}, {np.percentile(lee_in5,75):.4f}])")

# Sednoid-only (q > 60 AU, a > 200 AU) MC Rayleigh test
rng_s = np.random.default_rng(99)
for lbl, ws in [("Pre-2025 3 sednoids", np.array([24.7, 95.7, 59.0])),
                ("Post-2025 4 sednoids (+2023 KQ14)", np.array([24.7, 95.7, 59.0, 270.814]))]:
    Rb = float(np.hypot(np.mean(np.cos(np.radians(ws))), np.mean(np.sin(np.radians(ws)))))
    ang = rng_s.uniform(0, 2*np.pi, size=(300000, len(ws)))
    p_ex = float(np.mean(np.hypot(np.mean(np.cos(ang), axis=1), np.mean(np.sin(ang), axis=1)) >= Rb))
    print(f"\n  {lbl:36s}: Rbar={Rb:.4f}, p_MC_Rayleigh={p_ex:.4f} (2s={p2sig2(p_ex):.2f}s, 1s={p2sig1(p_ex):.2f}s)")

# ==============================================================================
# PART 4: 3D DOUBLE-AVERAGED SECULAR DYNAMICS (4.0 GYR) & TWO-SIDED VISE
# ==============================================================================
print("\n" + "=" * 78)
print("PART 4: 3D DOUBLE-AVERAGED SECULAR DYNAMICS (4.0 GYR) & TWO-SIDED VISE")
print("=" * 78)

def elems_to_je(e, inc_deg, Om_deg, om_deg):
    inc, Om, om = map(np.radians, (inc_deg, Om_deg, om_deg))
    cO, sO, co, so, ci, si = np.cos(Om), np.sin(Om), np.cos(om), np.sin(om), np.cos(inc), np.sin(inc)
    e_hat = np.array([cO*co - sO*so*ci, sO*co + cO*so*ci, so*si])
    h_hat = np.array([sO*si, -cO*si, ci])
    return np.sqrt(1.0 - e**2) * h_hat, e * e_hat

def je_to_elems(j_vec, e_vec):
    e = np.linalg.norm(e_vec); j = np.linalg.norm(j_vec)
    h_hat = j_vec / (j + 1e-30)
    inc = np.degrees(np.arccos(np.clip(h_hat[2], -1.0, 1.0)))
    nx, ny = -h_hat[1], h_hat[0]; nm = np.hypot(nx, ny)
    Om = np.degrees(np.arctan2(ny, nx)) % 360.0
    if nm > 1e-12 and e > 1e-12:
        om = np.degrees(np.arccos(np.clip((nx*e_vec[0] + ny*e_vec[1])/(nm*e), -1.0, 1.0)))
        if e_vec[2] < 0: om = 360.0 - om
    else: om = 0.0
    return e, inc, Om, om, (Om + om) % 360.0

def make_p9_ring(mp_me, ap, ep, ip_deg, Omp_deg, omp_deg, Np=64):
    if mp_me <= 0.0: return None, None, 0.0
    E = np.linspace(0.0, 2.0*np.pi, Np, endpoint=False)
    cE, sE = np.cos(E), np.sin(E)
    inc, Om, om = map(np.radians, (ip_deg, Omp_deg, omp_deg))
    cO, sO, co, so, ci, si = np.cos(Om), np.sin(Om), np.cos(om), np.sin(om), np.cos(inc), np.sin(inc)
    P1 = np.array([cO*co - sO*so*ci, sO*co + cO*so*ci, so*si])
    P2 = np.array([-cO*so - sO*co*ci, -sO*so + cO*co*ci, co*si])
    rp = (ap*(cE - ep))[:, None]*P1[None, :] + (ap*np.sqrt(1.0 - ep**2)*sE)[:, None]*P2[None, :]
    return rp, (1.0 - ep*cE)/Np, GM_SUN * (mp_me * M_EARTH_MSUN)

def gauss_rhs(t_gyr, y, a, p9_ring, Nt=64, eps_soft=3.0, include_tide=True):
    j_vec, e_vec = y[:3], y[3:]
    jm, em = np.linalg.norm(j_vec), np.linalg.norm(e_vec)
    if jm < 1e-4 or em >= 0.9999: return np.zeros(6)
    h_hat = j_vec / jm; e_hat = e_vec / (em + 1e-30); q_hat = np.cross(h_hat, e_hat)
    L = np.sqrt(GM_SUN * a); h_vec = L * j_vec
    E = np.linspace(0.0, 2.0*np.pi, Nt, endpoint=False)
    cE, sE = np.cos(E), np.sin(E); wt = (1.0 - em*cE)/Nt
    rt = (a*(cE - em))[:, None]*e_hat[None, :] + (a*jm*sE)[:, None]*q_hat[None, :]
    vp = np.sqrt(GM_SUN/a) / (1.0 - em*cE)
    vt = (vp*(-sE))[:, None]*e_hat[None, :] + (vp*(jm*cE))[:, None]*q_hat[None, :]
    r2 = np.sum(rt*rt, axis=1); r1 = np.sqrt(r2); r5 = r2*r2*r1; r7 = r5*r2
    u2 = (rt[:, 2]**2) / r2; u4 = u2*u2
    pj2 = -0.75 * GM_SUN * C2_GP / r5
    K4  = (3.0 / 64.0) * GM_SUN * C4_GP
    fr4 = K4 / r7 * (-315.0*u4 + 210.0*u2 - 15.0)
    fz4 = K4 / r7 * (140.0*u2 - 60.0) * rt[:, 2]
    acc = np.empty_like(rt)
    acc[:, 0] = (pj2*(1.0 - 5.0*u2) + fr4) * rt[:, 0]
    acc[:, 1] = (pj2*(1.0 - 5.0*u2) + fr4) * rt[:, 1]
    acc[:, 2] = (pj2*(3.0 - 5.0*u2) + fr4) * rt[:, 2] + fz4
    if include_tide:
        acc -= G_TIDE_Z * (rt @ GNP_ECL)[:, None] * GNP_ECL[None, :]
    rp, wp, gm_p9 = p9_ring
    if gm_p9 > 0.0:
        diff = rp[None, :, :] - rt[:, None, :]
        d2 = np.sum(diff*diff, axis=2) + eps_soft**2
        inv_d3 = wp[None, :] / (d2 * np.sqrt(d2))
        acc += gm_p9 * np.einsum('ij,ijk->ik', inv_d3, diff)
    rxa = np.cross(rt, acc)
    dj = np.sum(wt[:, None] * rxa, axis=0) / L
    de = np.sum(wt[:, None] * ((np.cross(acc, h_vec[None, :]) + np.cross(vt, rxa)) / GM_SUN), axis=0)
    return np.concatenate([dj, de]) * 1e9

key_objs = [
    ("2023 KQ14",   251.9, 65.9,    10.98,  270.814,  72.104),
    ("2012 VP113",  262.0, 80.5,    24.10,   24.70,   90.80),
    ("90377 Sedna", 506.4, 76.2,    11.90,   95.70,  144.40),
    ("541132 Lele",1089.6, 65.0,    11.70,   59.00,  301.00),
    ("2017 OF201",  830.1, 44.9189, 16.205, 306.3204,328.5914),
]

pub_rates = {"2023 KQ14": 610.0, "2012 VP113": 284.0, "90377 Sedna": 136.0, "541132 Lele": 51.0}
print("[4A] 4-Giant-Planet Secular Precession Benchmark vs Chen et al. (2025) N-body:")
for name, a, q, inc, varpi, Om in key_objs:
    j0, e0 = elems_to_je(1.0 - q/a, inc, Om, (varpi - Om) % 360.0)
    sol = solve_ivp(gauss_rhs, [0.0, 0.1], np.concatenate([j0, e0]), args=(a, (None,None,0.0), 64, 3.0, False), rtol=1e-8, atol=1e-10)
    _, _, _, _, w1 = je_to_elems(sol.y[:3, -1], sol.y[3:, -1])
    rate = ((w1 - varpi + 180.0) % 360.0 - 180.0) / 0.1
    if name in pub_rates:
        rel = 100.0 * (rate - pub_rates[name]) / pub_rates[name]
        assert abs(rel) < 6.0
        print(f"  {name:14s}: {rate:6.1f} deg/Gyr vs Chen+25 {pub_rates[name]:5.1f} deg/Gyr ({rel:+.1f}%) [PASS]")
    else:
        print(f"  {name:14s}: {rate:6.1f} deg/Gyr")

def make_nep_ev(a):
    def ev(t, y, *args): return a * (1.0 - np.linalg.norm(y[3:])) - 30.0
    ev.terminal = True; ev.direction = -1
    return ev

def mut_inc(i1, Om1, i2, Om2):
    i1, Om1, i2, Om2 = map(np.radians, (i1, Om1, i2, Om2))
    return float(np.degrees(np.arccos(np.clip(np.cos(i1)*np.cos(i2) + np.sin(i1)*np.sin(i2)*np.cos(Om1-Om2), -1.0, 1.0))))

print(f"\n[4B] Mutual Inclinations with Phan et al. Near-Circular Retrograde Orbit (a={phan_circ_el['a']:.1f} AU, e={phan_circ_el['e']:.4f}, i={phan_circ_el['i']:.2f} deg, Om={phan_circ_el['Omega']:.2f} deg):")
for name, a, q, inc, varpi, Om in key_objs:
    Im = mut_inc(inc, Om, phan_circ_el['i'], phan_circ_el['Omega'])
    assert 39.23 < Im < 140.77
    print(f"  {name:14s}: I_mut = {Im:6.2f} deg (inside vZLK band 39.23-140.77 deg)")

print("\n[4C] 4.0-Gyr Double-Averaged Secular Evolution (Nq=64, eps=3.0 AU; non-crossing for KQ14 & VP113):")
sec_models = [
    ("Control (No P9 + Galactic Tide)",           (0.0,  500.0, 0.0,   0.0,    0.0,    0.0)),
    ("Phan25 Retro 7Me  (541AU, q_p=529, i=115.7)",(7.0, phan_circ_el['a'], phan_circ_el['e'], phan_circ_el['i'], phan_circ_el['Omega'], phan_circ_el['omega'])),
    ("Phan25 Retro 10Me (541AU, q_p=529, i=115.7)",(10.0,phan_circ_el['a'], phan_circ_el['e'], phan_circ_el['i'], phan_circ_el['Omega'], phan_circ_el['omega'])),
    ("Phan25 Retro 17Me (541AU, q_p=529, i=115.7)",(17.0,phan_circ_el['a'], phan_circ_el['e'], phan_circ_el['i'], phan_circ_el['Omega'], phan_circ_el['omega'])),
    ("Wide650 Prograde 6.6Me (650AU, q_p=488)",    (6.6, 650.0, 0.250, 15.60, 97.50, 150.10)),
]
for mname, cfg in sec_models:
    ring = make_p9_ring(*cfg, Np=64)
    print(f"  [{mname}]")
    for name, a, q, inc, varpi, Om in key_objs:
        j0, e0 = elems_to_je(1.0 - q/a, inc, Om, (varpi - Om) % 360.0)
        sol = solve_ivp(gauss_rhs, [0.0, 4.0], np.concatenate([j0, e0]), args=(a, ring, 64, 3.0, True),
                        events=make_nep_ev(a), t_eval=np.linspace(0, 4.0, 101), rtol=1e-6, atol=1e-8)
        qs = [a*(1.0 - np.linalg.norm(sol.y[3:, k])) for k in range(sol.y.shape[1])]
        incs = [je_to_elems(sol.y[:3, k], sol.y[3:, k])[1] for k in range(sol.y.shape[1])]
        tej = sol.t_events[0][0] if len(sol.t_events[0]) > 0 else None
        st = f"NEPTUNE-CROSS at t={tej:.3f} Gyr" if tej is not None else f"4.0 Gyr SURV (q in [{min(qs):.1f},{max(qs):.1f}] AU)"
        print(f"    {name:12s}: {st:36s} | i in [{min(incs):5.1f}, {max(incs):5.1f}] deg")

print("\n[4D] Post-2025 Two-Sided Secular Vise (2023 KQ14 vs 2017 OF201, 8 Omega_p phases, varpi_p=247.6 deg, Nq=64, eps_soft=3.0 AU):")
print("  Note: quad_proxy(P9/GP@250) is an asymptotic coplanar hierarchical outer-quadrupole scaling proxy")
print("        evaluated at a=250 AU, q=45 AU (aphelion Q=455 AU) vs J2-only giant-planet precession at i=15 deg.")
def orbit_moid(a1, e1, i1, Om1, om1, a2, e2, i2, Om2, om2, N=360):
    E = np.linspace(0, 2*np.pi, N, endpoint=False)
    def pts(a, e, inc, Om, om):
        inc, Om, om = map(np.radians, (inc, Om, om))
        cO, sO, co, so, ci, si = np.cos(Om), np.sin(Om), np.cos(om), np.sin(om), np.cos(inc), np.sin(inc)
        P1 = np.array([cO*co - sO*so*ci, sO*co + cO*so*ci, so*si])
        P2 = np.array([-cO*so - sO*co*ci, -sO*so + cO*co*ci, co*si])
        return (a*(np.cos(E)-e))[:,None]*P1[None,:] + (a*np.sqrt(1-e**2)*np.sin(E))[:,None]*P2[None,:]
    p1, p2 = pts(a1,e1,i1,Om1,om1), pts(a2,e2,i2,Om2,om2)
    return float(np.sqrt(np.min(np.sum((p1[:,None,:]-p2[None,:,:])**2, axis=2))))

dv_gp_250 = 0.75 * np.sqrt(GM_SUN/250.0**3) * C2_GP / (250.0**2 * (1 - (1-45/250)**2)**2) * (0.5*(5*np.cos(np.radians(15))**2 - 1) - np.cos(np.radians(15))) * np.degrees(1.0) * 1e9
for mname, mp, ap, ep, ip in [
    ("SCT25 (4.1Me, 296AU, e=.339)", 4.1, 296.0, 0.339,  4.27),
    ("BB21  (6.2Me, 382AU, e=.200)", 6.2, 382.4, 0.200, 15.60),
    ("Brown24 (6.6Me, 500AU, e=.26)",6.6, 500.0, 0.260, 15.60),
    ("Wide650 (6.6Me, 650AU, e=.25)",6.6, 650.0, 0.250, 15.60),
    ("Wide800 (6.6Me, 800AU, e=.25)",6.6, 800.0, 0.250, 15.60),
]:
    dq_kq, dq_of = [], []
    for Omp in np.linspace(0, 315, 8):
        ring = make_p9_ring(mp, ap, ep, ip, Omp, (247.6 - Omp) % 360.0, Np=64)
        for lst, obj in [(dq_kq, key_objs[0]), (dq_of, key_objs[4])]:
            _, a, q, inc, varpi, Om = obj
            ev = 1.0 - q/a
            j0, e0 = elems_to_je(ev, inc, Om, (varpi - Om) % 360.0)
            dy = gauss_rhs(0.0, np.concatenate([j0, e0]), a, ring, 64, 3.0, True)
            lst.append(-a * (np.dot(e0, dy[3:]) / ev) * 0.1)
    R_H = ap * (mp * M_EARTH_MSUN / 3.0)**(1.0/3.0)
    moid_kq = orbit_moid(ap, ep, ip, 97.5, 150.1, 251.9, 1-65.9/251.9, 10.98, 72.104, 198.71)
    moids_all = [orbit_moid(ap, ep, ip, Omp, (247.6 - Omp) % 360.0, 251.9, 1-65.9/251.9, 10.98, 72.104, 198.71) for Omp in np.linspace(0, 315, 8)]
    e250 = 1.0 - 45.0/250.0
    qp_au = ap * (1.0 - ep)
    xtag = "non-crossing" if qp_au > 455.0 else "crossing    "
    dv_p9 = 0.75 * np.sqrt(GM_SUN/250.0**3) * (mp*M_EARTH_MSUN) * (250.0/ap)**3 / (1 - ep**2)**1.5 * np.sqrt(1 - e250**2) * np.degrees(1.0) * 1e9
    # Russell & White (2025) median mini-Neptune V_aph (R = 2.31*(m/6.6)^0.33 Re, p_V = 0.40)
    R_r25 = 2.31 * (mp / 6.6)**0.33
    V_aph = opt_mag(R_r25, ap*(1.0 + ep), 0.40, M_SUN_V)
    print(f"  {mname:30s} [q_p={qp_au:5.1f}AU, {xtag}]: MOID_KQ14(Om=97.5)={moid_kq:5.1f}AU ({moid_kq/R_H:4.1f}R_H; 8-Om:[{min(moids_all):5.1f},{max(moids_all):5.1f}]) | med dq/dt: KQ14={np.median(dq_kq):+7.2f}, OF201={np.median(dq_of):+6.2f} AU/100Myr | quad_proxy(P9/GP@250)={dv_p9/dv_gp_250:.3f} | V_aph={V_aph:.2f}")

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED. Total offline verification runtime: {time.time() - T_GLOBAL_START:.2f} s")
print("=" * 78)
