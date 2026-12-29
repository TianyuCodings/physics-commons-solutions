#!/usr/bin/env python3
"""
Standalone Offline Verification Script for Physics Commons PC-000093:
  "Existence of Planet Nine in the Outer Solar System"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Runtime target: ~45-70 seconds.

Reproduces every quantitative result reported in submission/PC-000093/SOLUTION.md:
  Part 1: Exact 2-epoch Izzo-Lambert bound-Keplerian manifold, exact retrograde threshold
          theorem, astrometric MC propagation, 67-day IRAS parallax audit, and 3-/4-band
          profiled far-IR blackbody SED audit for Phan et al. (2025, arXiv:2504.17288).
  Part 2: Exact closed-form thermal-optical flux coupling theorem, official DES Y6 footprint
          polygon (des-round19-poly.txt, 553 vertices) point-in-polygon & boundary-distance
          verification, and archival DES Y6 / Pan-STARRS1 / ZTF optical non-detection bounds
          for ALL THREE 2025 far-IR candidates (arXiv:2504.17288 and arXiv:2506.12854).
  Part 3: Post-2025 ETNO apsidal clustering reassessment updating Siraj, Chyba & Tremaine
          (2025, arXiv:2410.18170, 51 objects) with 2023 KQ14 "Ammonite" (arXiv:2508.02162),
          2017 OF201 (arXiv:2505.15806), and (541132) Leleakuhonua (arXiv:2310.20614),
          including Kuiper V, Watson U^2, Rayleigh Rbar, 3D eccentricity vector |<e>|,
          exact permutation p-values, and exact Monte Carlo Look-Elsewhere calibration.
  Part 4: Exact 3D double-averaged Gauss-Milankovitch secular dynamics (4.0 Gyr, 4 giant
          planets quadrupole + hexadecapole + vertical Galactic tide + exact orbit-averaged
          Planet Nine force), benchmarked against Chen et al. (2025) N-body precession rates,
          proving rapid vZLK destruction of sednoids by Phan et al.'s retrograde candidate
          and quantifying the post-2025 two-sided secular vise (2023 KQ14 vs 2017 OF201)
          on prograde Planet Nine parameter space.
"""
import time
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.integrate import solve_ivp
from scipy.stats import norm

T_GLOBAL_START = time.time()

# ==============================================================================
# EXACT PHYSICAL CONSTANTS (SI 2019 & IAU 2012/2015)
# ==============================================================================
H_P      = 6.62607015e-34          # Planck constant (J s)
C_L      = 2.99792458e8            # Speed of light (m/s)
K_B      = 1.380649e-23            # Boltzmann constant (J/K)
AU_M     = 1.495978707e11          # Astronomical unit (m)
R_E      = 6.371e6                 # Volumetric mean Earth radius (m)
M_E_KG   = 5.972168e24             # Earth mass (kg)
GM_SI    = 1.32712440018e20        # IAU nominal solar mass parameter (m^3/s^2)
YR_S     = 365.25 * 86400.0        # Julian year (s)
GM_SUN   = GM_SI * (YR_S**2) / (AU_M**3)   # 39.4769264143 AU^3 / Julian yr^2
M_EARTH_MSUN = 3.0034896e-6        # M_earth / M_sun
JY       = 1e-26                   # W m^-2 Hz^-1

# Solar apparent magnitudes (Willmer 2018, ApJS 236, 47)
M_SUN_V  = -26.74                  # Vega V
M_SUN_R  = -26.93                  # DES r AB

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

# Vertical Galactic tide (Heisler & Tremaine 1986; Levison et al. 2001; rho_0 = 0.1 M_sun/pc^3)
RHO_GAL = 0.1 / (206264.806247**3)
G_TIDE_Z = 4.0 * np.pi * GM_SUN * RHO_GAL
_ra_g, _dec_g = np.radians(192.85948), np.radians(27.12825)
GNP_ECL = R_EQ2ECL @ np.array([np.cos(_dec_g)*np.cos(_ra_g), np.cos(_dec_g)*np.sin(_ra_g), np.sin(_dec_g)])

# ==============================================================================
# EMBEDDED PUBLISHED DATA (OFFLINE)
# ==============================================================================
# 1. Official DES Y6 wide-survey footprint polygon (des-round19-poly.txt, E. Neilsen, 2019-03-19)
#    Unwrapped RA in [-180, +180] deg, Dec in [-90, +90] deg (553 vertices).
DES_ROUND19_POLY = np.array([(23.0, -7.0), (22.0, -7.0), (21.0, -7.0), (20.0, -7.0), (19.0, -7.0), (18.0, -7.0), (17.0, -7.0), (16.0, -7.0), (15.0, -7.0), (14.0, -7.0), (13.0, -7.0), (12.0, -7.0), (11.0, -7.0), (10.0, -7.0), (9.0, -7.0), (8.0, -7.0), (7.0, -7.0), (6.0, -7.0), (5.0, -7.0), (4.0, -7.0), (3.0, -7.0), (2.0, -7.0), (1.0, -7.0), (0.0, -7.0), (0.0, -6.0), (0.0, -5.0), (0.0, -4.0), (0.0, -3.0), (0.0, -2.0), (-1.0, -2.0), (-2.0, -2.0), (-3.0, -2.0), (-4.0, -2.0), (-5.0, -2.0), (-6.0, -2.0), (-7.0, -2.0), (-8.0, -2.0), (-9.0, -2.0), (-10.0, -2.0), (-11.0, -2.0), (-12.0, -2.0), (-13.0, -2.0), (-14.0, -2.0), (-15.0, -2.0), (-16.0, -2.0), (-17.0, -2.0), (-18.0, -2.0), (-19.0, -2.0), (-20.0, -2.0), (-21.0, -2.0), (-22.0, -2.0), (-23.0, -2.0), (-24.0, -2.0), (-25.0, -2.0), (-26.0, -2.0), (-27.0, -2.0), (-28.0, -2.0), (-29.0, -2.0), (-30.0, -2.0), (-31.0, -2.0), (-32.0, -2.0), (-33.0, -2.0), (-34.0, -2.0), (-35.0, -2.0), (-36.0, -2.0), (-37.0, -2.0), (-38.0, -2.0), (-39.0, -2.0), (-40.0, -2.0), (-41.0, -2.0), (-42.0, -2.0), (-43.0, -2.0), (-43.0, -1.0), (-43.0, 0.0), (-43.0, 1.0), (-43.0, 2.0), (-42.0, 2.0), (-41.0, 2.0), (-40.0, 2.0), (-39.0, 2.0), (-38.0, 2.0), (-37.0, 2.0), (-36.0, 2.0), (-35.0, 2.0), (-34.0, 2.0), (-33.0, 2.0), (-32.0, 2.0), (-31.0, 2.0), (-30.0, 2.0), (-29.0, 2.0), (-28.0, 2.0), (-27.0, 2.0), (-26.0, 2.0), (-25.0, 2.0), (-24.0, 2.0), (-23.0, 2.0), (-22.0, 2.0), (-21.0, 2.0), (-20.0, 2.0), (-19.0, 2.0), (-18.0, 2.0), (-17.0, 2.0), (-16.0, 2.0), (-15.0, 2.0), (-14.0, 2.0), (-13.0, 2.0), (-12.0, 2.0), (-11.0, 2.0), (-10.0, 2.0), (-9.0, 2.0), (-8.0, 2.0), (-7.0, 2.0), (-6.0, 2.0), (-5.0, 2.0), (-4.0, 2.0), (-3.0, 2.0), (-2.0, 2.0), (-1.0, 2.0), (0.0, 2.0), (0.0, 2.0), (0.0, 3.0), (0.0, 4.0), (0.0, 5.0), (1.0, 5.0), (2.0, 5.0), (3.0, 5.0), (4.0, 5.0), (5.0, 5.0), (6.0, 5.0), (7.0, 5.0), (8.0, 5.0), (9.0, 5.0), (10.0, 5.0), (11.0, 5.0), (12.0, 5.0), (13.0, 5.0), (14.0, 5.0), (15.0, 5.0), (16.0, 5.0), (17.0, 5.0), (18.0, 5.0), (19.0, 5.0), (20.0, 5.0), (21.0, 5.0), (22.0, 5.0), (23.0, 5.0), (24.0, 5.0), (25.0, 5.0), (26.0, 5.0), (27.0, 5.0), (28.0, 5.0), (29.0, 5.0), (30.0, 5.0), (31.0, 5.0), (32.0, 5.0), (33.0, 5.0), (34.0, 5.0), (35.0, 5.0), (36.0, 5.0), (37.0, 5.0), (38.0, 5.0), (39.0, 5.0), (40.0, 5.0), (41.0, 5.0), (42.0, 5.0), (43.0, 5.0), (44.0, 5.0), (45.0, 5.0), (45.0, 5.0), (45.0, 4.0), (45.0, 3.0), (45.0, 2.0), (45.0, 1.0), (45.0, 0.0), (45.0, -1.0), (45.0, -2.0), (45.0, -3.0), (45.0, -4.0), (45.0, -5.0), (45.0, -6.0), (45.0, -7.0), (45.0, -8.0), (45.0, -9.0), (45.8358, -9.0684), (46.3674, -9.1457), (46.897, -9.2289), (47.4243, -9.3181), (47.9493, -9.4134), (48.4718, -9.5147), (48.9918, -9.6223), (49.5091, -9.736), (50.0236, -9.8559), (50.5353, -9.9822), (51.044, -10.1148), (51.5496, -10.2538), (52.052, -10.3993), (52.5512, -10.5512), (53.0471, -10.7096), (53.5395, -10.8747), (54.0286, -11.0463), (54.514, -11.2246), (54.996, -11.4095), (55.4742, -11.6012), (55.9488, -11.7996), (56.4196, -12.0047), (56.8867, -12.2166), (57.35, -12.4353), (57.8094, -12.6609), (58.2649, -12.8932), (58.7166, -13.1323), (59.1643, -13.3783), (59.6081, -13.631), (60.0479, -13.8906), (60.4838, -14.1569), (60.9157, -14.43), (61.3436, -14.7098), (61.7675, -14.9963), (62.1875, -15.2895), (62.6035, -15.5893), (63.0156, -15.8957), (63.4237, -16.2087), (63.8278, -16.5281), (64.228, -16.8539), (66.0, -18.0), (67.0, -18.0), (68.0, -18.0), (69.0, -18.0), (70.0, -18.0), (71.0, -18.0), (72.0, -18.0), (73.0, -18.0), (74.0, -18.0), (75.0, -18.0), (76.0, -18.0), (77.0, -18.0), (78.0, -18.0), (79.0, -18.0), (80.0, -18.0), (81.0, -18.0), (82.0, -18.0), (83.0, -18.0), (84.0, -18.0), (85.0, -18.0), (86.0, -18.0), (86.6667, -19.0), (87.3333, -20.0), (88.0, -21.0), (88.6667, -22.0), (89.416, -23.1317), (89.6815, -24.3655), (89.9588, -25.5911), (90.2475, -26.8081), (90.547, -28.0162), (90.8569, -29.2149), (91.1764, -30.4038), (91.505, -31.5826), (91.8418, -32.751), (92.1862, -33.9084), (92.5373, -35.0546), (92.8941, -36.1893), (93.2557, -37.312), (93.6209, -38.4225), (93.9886, -39.5204), (94.3576, -40.6054), (94.7264, -41.677), (95.0937, -42.7352), (95.4577, -43.7794), (95.8169, -44.8095), (96.1692, -45.8251), (96.5129, -46.8259), (96.8456, -47.8117), (97.1652, -48.7821), (97.4692, -49.737), (97.7549, -50.676), (98.0195, -51.5988), (98.26, -52.5054), (98.4732, -53.3953), (98.6556, -54.2683), (98.8036, -55.1243), (98.9134, -55.963), (98.9808, -56.7842), (99.0014, -57.5876), (98.9706, -58.3731), (98.8837, -59.1405), (98.7355, -59.8896), (98.5207, -60.6202), (98.2338, -61.3321), (98.0, -61.5), (97.0, -61.5), (96.0, -61.5), (95.0, -61.5), (94.0, -61.5), (93.0, -61.5), (92.0, -61.5), (91.0, -61.5), (90.0, -61.5), (89.0, -61.5), (88.0, -61.5), (87.0, -61.5), (86.0, -61.5), (85.0, -61.5), (84.0, -61.5), (83.0, -62.0), (78.6667, -63.0), (74.3333, -64.0), (69.1922, -65.6271), (68.293, -65.9913), (67.3522, -66.3456), (66.3692, -66.6891), (65.3435, -66.9), (64.275, -66.9), (63.1635, -66.9), (62.0091, -66.9), (60.812, -66.9), (59.5728, -66.9), (58.2923, -66.9), (56.9717, -66.9), (55.6122, -66.9), (54.2156, -66.9), (52.7838, -66.9), (51.3192, -66.9), (49.8245, -66.9), (48.3026, -66.5), (46.7568, -66.5), (45.1906, -66.5), (43.6078, -66.5), (42.0123, -66.5), (40.4083, -66.5), (23.3844, -65.5), (21.9878, -65.5), (20.6283, -65.5), (19.3076, -65.5), (18.0272, -65.5), (16.788, -65.5), (15.5909, -65.5), (14.4365, -65.5), (13.325, -65.5), (12.2564, -65.5), (11.2308, -65.5), (10.2478, -65.5), (9.307, -65.2), (8.4078, -65.2), (7.5495, -65.2), (4.0, -65.0), (3.0, -65.0), (2.0, -65.0), (1.0, -65.0), (0.0, -65.0), (-1.0, -65.0), (-2.0, -65.0), (-3.0, -65.0), (-4.0, -65.0), (-5.0, -65.0), (-6.0, -65.0), (-7.0, -65.0), (-8.0, -65.0), (-9.0, -65.0), (-10.0, -65.0), (-11.0, -65.0), (-12.0, -65.0), (-13.0, -65.0), (-14.0, -65.0), (-15.0, -65.0), (-16.0, -65.0), (-17.0, -65.0), (-18.0, -65.0), (-19.0, -65.0), (-20.0, -65.0), (-21.0, -65.0), (-22.0, -65.0), (-23.0, -65.0), (-24.0, -65.0), (-25.0, -65.0), (-26.0, -65.0), (-27.0, -65.0), (-28.0, -65.0), (-29.0, -65.0), (-30.0, -65.0), (-31.0, -65.0), (-32.0, -65.0), (-33.0, -65.0), (-34.0, -65.0), (-35.0, -65.0), (-36.0, -65.0), (-37.0, -65.0), (-38.0, -65.0), (-39.0, -65.0), (-40.0, -65.0), (-41.0, -65.0), (-42.0, -65.0), (-43.0, -65.0), (-44.0, -65.0), (-45.0, -65.0), (-46.0, -65.0), (-47.0, -65.0), (-48.0, -65.0), (-49.0, -65.0), (-50.0, -65.0), (-51.0, -65.0), (-52.0, -65.0), (-53.0, -65.0), (-54.0, -65.0), (-55.0, -65.0), (-56.0, -65.0), (-57.0, -65.0), (-56.8, -64.0), (-56.6, -63.0), (-56.4, -62.0), (-56.2, -61.0), (-56.0, -60.0), (-60.0, -60.0), (-60.0, -55.2685), (-60.0, -52.4931), (-59.9266, -50.9207), (-58.355, -50.0), (-56.6089, -50.0), (-54.9615, -50.0), (-54.8, -48.0), (-54.7, -47.0), (-54.6, -46.0), (-54.5, -45.0), (-54.4, -44.0), (-54.3, -43.0), (-54.2, -42.0), (-54.1, -41.0), (-54.0, -40.0), (-53.0, -40.0), (-52.0, -40.0), (-51.0, -40.0), (-50.0, -40.0), (-49.0, -40.0), (-48.0, -40.0), (-47.0, -40.0), (-46.0, -40.0), (-45.0, -40.0), (-44.0, -40.0), (-43.0, -40.0), (-42.0, -40.0), (-41.0, -40.0), (-40.0, -40.0), (-39.0, -40.0), (-38.0, -40.0), (-37.0, -40.0), (-36.0, -40.0), (-35.0, -40.0), (-34.0, -40.0), (-33.0, -40.0), (-32.0, -40.0), (-31.0, -40.0), (-30.0, -40.0), (-29.0, -40.0), (-28.0, -40.0), (-27.0, -40.0), (-26.0, -40.0), (-25.0, -40.0), (-24.0, -40.0), (-23.0, -40.0), (-22.0, -40.0), (-21.0, -40.0), (-20.0, -40.0), (-19.0, -40.0), (-18.0, -40.0), (-17.0, -40.0), (-16.0, -40.0), (-15.0, -40.0), (-14.0, -40.0), (-13.0, -40.0), (-12.0, -40.0), (-11.0, -40.0), (-10.0, -40.0), (-9.0, -40.0), (-8.0, -40.0), (-7.0, -40.0), (-6.0, -40.0), (-5.0, -40.0), (-4.0, -40.0), (-3.0, -40.0), (-1.4722, -38.6405), (-1.2752, -38.1281), (-1.0723, -37.6167), (-0.8638, -37.1064), (-0.6497, -36.5972), (-0.4303, -36.0893), (-0.2056, -35.5828), (0.0241, -35.0778), (0.2587, -34.5744), (0.4982, -34.0728), (0.7423, -33.573), (0.9911, -33.0752), (1.2444, -32.5795), (1.5021, -32.086), (1.7641, -31.5949), (2.0304, -31.1062), (2.3008, -30.6201), (2.5753, -30.1368), (2.8539, -29.6563), (3.1365, -29.1788), (3.423, -28.7044), (3.7134, -28.2333), (4.0077, -27.7655), (4.3058, -27.3012), (4.6077, -26.8405), (4.9134, -26.3835), (5.2228, -25.9305), (5.536, -25.4815), (5.8529, -25.0366), (6.1735, -24.5959), (6.4978, -24.1596), (6.8258, -23.7279), (7.1576, -23.3007), (7.493, -22.8784), (7.8321, -22.4608), (8.175, -22.0483), (8.5215, -21.6408), (8.8719, -21.2386), (9.2259, -20.8416), (9.5837, -20.4501), (9.9453, -20.0641), (10.3107, -19.6837), (10.6799, -19.309), (11.0529, -18.9402), (11.4297, -18.5772), (11.8104, -18.2203), (12.195, -17.8694), (12.5834, -17.5247), (12.9758, -17.1861), (13.372, -16.8539), (13.7722, -16.5281), (14.1763, -16.2087), (14.5844, -15.8957), (14.9965, -15.5893), (15.4125, -15.2895), (15.8324, -14.9963), (16.2564, -14.7098), (16.6843, -14.43), (17.1162, -14.1569), (17.5521, -13.8906), (17.9919, -13.631), (18.4357, -13.3783), (18.8834, -13.1323), (19.3351, -12.8932), (19.7906, -12.6609), (20.25, -12.4353), (20.7133, -12.2166), (21.1804, -12.0047), (21.6512, -11.7996), (22.1258, -11.6012), (22.604, -11.4095), (23.086, -11.2246), (23.0, -10.0), (23.0, -9.0), (23.0, -8.0), (23.0, -7.0)], dtype=float)

# 2. Exact 51 stable/metastable TNOs from Table 1 of Siraj, Chyba & Tremaine (2025, arXiv:2410.18170)
#    Columns: (name, a_AU, q_AU, i_deg, varpi_deg, Omega_deg, is_metastable)
SCT25_TABLE1 = [('1996 GQ21', 92.1, 38.2, 13.38, 190.46, 194.32, False), ('2013 RG124', 92.3, 39.0, 43.46, 323.52, 35.7, False), ('2014 FJ72', 93.5, 38.1, 15.38, 74.71, 302.71, False), ('2005 RP43', 95.8, 38.4, 22.89, 331.27, 344.16, False), ('2014 QR562', 96.2, 39.9, 28.26, 8.02, 148.17, False), ('2010 ER65', 96.7, 40.0, 21.31, 176.23, 212.61, False), ('2000 OM67', 100.2, 39.3, 23.33, 316.53, 327.04, False), ('2014 US277', 100.6, 54.9, 36.36, 133.34, 143.2, False), ('2008 ST291', 101.0, 42.7, 20.75, 296.77, 330.95, False), ('2013 VS46', 102.5, 37.2, 20.17, 335.8, 69.4, False), ('2017 FE173', 103.9, 42.0, 31.03, 160.61, 178.97, False), ('2014 ST373', 107.2, 50.2, 43.15, 67.16, 130.33, False), ('2014 UZ224', 109.5, 38.8, 26.78, 159.61, 130.91, False), ('2005 QU182', 114.2, 37.1, 14.01, 303.17, 78.51, False), ('2020 BB95', 116.7, 38.4, 18.18, 218.17, 91.65, False), ('2014 RV86', 124.0, 39.3, 28.49, 33.07, 129.57, False), ('2013 RE124', 124.0, 40.1, 31.61, 336.11, 175.64, False), ('2014 MJ70', 125.1, 37.7, 15.52, 349.16, 96.04, False), ('2015 KE172', 128.8, 44.2, 38.44, 243.22, 227.64, False), ('2014 QS562', 132.3, 40.4, 24.91, 54.76, 77.32, False), ('2022 GV6', 133.6, 38.2, 13.71, 165.89, 200.68, False), ('2007 TC434', 134.2, 39.6, 26.41, 7.79, 16.19, False), ('2014 JW80', 136.8, 38.1, 40.89, 192.0, 60.8, False), ('2014 VP43', 137.7, 41.0, 35.82, 13.67, 59.35, False), ('2014 SQ403', 142.9, 46.6, 43.99, 11.41, 180.18, False), ('2013 GP136', 148.1, 41.0, 33.62, 253.55, 210.78, False), ('2014 SS349', 148.4, 45.5, 48.18, 292.25, 144.16, False), ('2015 KH163', 152.3, 39.9, 27.19, 298.75, 67.58, False), ('2003 HB57', 155.9, 38.1, 15.53, 208.67, 197.96, True), ('2005 RH52', 159.7, 39.1, 20.44, 339.05, 306.09, False), ('2021 LP43', 165.8, 39.5, 9.0, 144.18, 134.24, True), ('2016 TP120', 170.7, 40.4, 32.64, 116.9, 126.69, False), ('2016 QV89', 177.8, 40.1, 21.36, 93.81, 173.1, False), ('2015 UN105', 194.2, 41.4, 37.02, 1.11, 129.32, False), ('2003 SS422', 200.7, 39.6, 16.78, 358.14, 150.99, True), ('2013 UT15', 208.7, 44.1, 10.62, 83.5, 191.91, False), ('2000 CR105', 222.1, 43.9, 22.77, 84.62, 128.3, False), ('2012 VP113', 273.9, 80.6, 24.02, 24.92, 90.85, False), ('2013 FT28', 281.5, 43.4, 17.43, 258.71, 217.69, False), ('2018 VM35', 295.3, 44.7, 8.47, 135.6, 192.23, False), ('2014 WB556', 301.7, 42.8, 24.15, 350.59, 114.89, False), ('2014 SR349', 324.7, 47.5, 17.94, 16.23, 35.02, False), ('2010 GB174', 339.3, 48.4, 21.57, 117.49, 130.77, False), ('2004 VN112', 355.3, 47.3, 25.5, 33.05, 66.04, False), ('2016 SD106', 386.9, 42.7, 4.8, 22.26, 219.5, True), ('2015 RX245', 467.2, 45.7, 12.1, 73.26, 8.58, True), ('2015 BP519', 484.7, 35.4, 54.12, 122.77, 135.15, True), ('2013 RA109', 527.1, 46.0, 12.4, 7.91, 104.82, True), ('2003 VB12', 541.6, 76.4, 11.93, 95.14, 144.3, False), ('2021 DK18', 735.2, 44.5, 15.45, 196.98, 322.22, True), ('2013 SY99', 884.5, 50.1, 4.21, 61.31, 29.53, True)]

# 3. 2025 extreme discoveries & (541132) Leleakuhonua
#    - 2023 KQ14 "Ammonite": Chen et al. (2025, arXiv:2508.02162), Section 1 & Methods
#    - 2017 OF201: Cheng, Li & Yang (2025, arXiv:2505.15806), Table 1
#    - (541132) Leleakuhonua: Huang & Gladman (2024, arXiv:2310.20614), Table 1
OBJ_KQ14  = ("2023 KQ14",   251.9, 65.9,    10.98,  270.814,  72.104, False)
OBJ_OF201 = ("2017 OF201",  830.1, 44.9189, 16.205, 306.3204, 328.5914, True)
OBJ_LELE  = ("541132 Lele", 1089.6, 65.0,   11.7,   59.0,     301.0,  False)

# 4. Fortney et al. (2016, arXiv:1604.07424) Table 1 + Russell (2025, arXiv:2507.22297) + Phan/Chen limits
PHYSICAL_P9_MODELS = [
    ("Fortney16 5 Me (3+2, 2:1)",              5.0, 4.12, 36.7),
    ("Fortney16 5 Me (4.5+0.5, 2:1)",          5.0, 2.94, 42.2),
    ("Fortney16 5 Me (4.5+0.5, 1:4)",          5.0, 2.71, 38.9),
    ("Fortney16 8 Me (5+3, 2:1)",              8.0, 4.44, 39.5),
    ("Fortney16 8 Me (7+1, 2:1)",              8.0, 3.44, 46.2),
    ("Fortney16 8 Me (7+1, 1:4)",              8.0, 3.17, 42.6),
    ("Fortney16 10 Me (max T~47K)",           10.0, 3.70, 47.0),
    ("Fortney16 20 Me (max T~50K)",           20.0, 4.50, 50.0),
    ("Russell25 mini-Neptune (2.6 Re, 47K)",   6.6, 2.60, 47.0),
    ("Phan/Chen max (12 Me, 3.55 Re, 53K)",   12.0, 3.55, 53.0),
    ("Phan/Chen extreme (17 Me, 3.95 Re,53K)",17.0, 3.95, 53.0),
]

# ==============================================================================
# HELPER FUNCTIONS: COORDINATES, EPHEMERIS, LAMBERT, KEPLER, DES POLYGON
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
    return np.array([cw * xo - sw * yo, sw * xo + cw * yo, 0.0])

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
    """Exact zero-revolution short-way Izzo (2015) Lambert solver."""
    r1 = np.linalg.norm(r1_vec)
    r2 = np.linalg.norm(r2_vec)
    c = np.linalg.norm(r2_vec - r1_vec)
    s = 0.5 * (r1 + r2 + c)
    lam2 = max(0.0, 1.0 - c / s)
    lam = np.sqrt(lam2)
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
    gamma = np.sqrt(mu * s / 2.0)
    rho = (r1 - r2) / c
    sigma = np.sqrt(max(0.0, 1.0 - rho * rho))
    vr1 = gamma * ((lam * y - x) - rho * (lam * y + x)) / r1
    vr2 = -gamma * ((lam * y - x) + rho * (lam * y + x)) / r2
    vt  = gamma * sigma * (y + lam * x)
    ir1, ir2 = r1_vec / r1, r2_vec / r2
    ih = np.cross(ir1, ir2)
    ih_norm = np.linalg.norm(ih)
    if ih_norm < 1e-15: return None
    ih /= ih_norm
    v1 = vr1 * ir1 + (vt / r1) * np.cross(ih, ir1)
    v2 = vr2 * ir2 + (vt / r2) * np.cross(ih, ir2)
    return v1, v2, is_bound

def rv_to_elements(r_vec, v_vec, mu=GM_SUN):
    r = np.linalg.norm(r_vec)
    E = 0.5 * np.dot(v_vec, v_vec) - mu / r
    a = -mu / (2.0 * E) if abs(E) > 1e-15 else np.inf
    h_vec = np.cross(r_vec, v_vec)
    h = np.linalg.norm(h_vec)
    e_vec = np.cross(v_vec, h_vec) / mu - r_vec / r
    e = np.linalg.norm(e_vec)
    inc = np.degrees(np.arccos(np.clip(h_vec[2] / h, -1.0, 1.0)))
    q = h**2 / (mu * (1.0 + e))
    n_vec = np.cross([0.0, 0.0, 1.0], h_vec)
    n = np.linalg.norm(n_vec)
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
        dchi = fc / dfc
        chi -= dchi
        if abs(dchi) < 1e-13: break
    z = alpha * chi * chi
    C, S = stumpff_C(z), stumpff_S(z)
    f = 1.0 - chi**2 * C / r0m
    g = dt_yr - chi**3 * S / np.sqrt(mu)
    r = f * r0 + g * v0
    rm = np.linalg.norm(r)
    fdot = np.sqrt(mu) / (rm * r0m) * (z * S - 1.0) * chi
    gdot = 1.0 - chi**2 * C / rm
    return r, fdot * r0 + gdot * v0

def point_in_des(ra_deg, dec_deg):
    ra = ra_deg - 360.0 if ra_deg > 180.0 else ra_deg
    poly = DES_ROUND19_POLY
    n = len(poly)
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > dec_deg) != (yj > dec_deg)) and (ra < (xj - xi) * (dec_deg - yi) / (yj - yi + 1e-30) + xi):
            inside = not inside
        j = i
    # Exact 3D spherical distance to nearest boundary segment
    def to_v(r, d):
        rr, dd = np.radians(r), np.radians(d)
        return np.array([np.cos(dd)*np.cos(rr), np.cos(dd)*np.sin(rr), np.sin(dd)])
    p = to_v(ra, dec_deg)
    vs = np.column_stack([np.cos(np.radians(poly[:,1]))*np.cos(np.radians(poly[:,0])),
                          np.cos(np.radians(poly[:,1]))*np.sin(np.radians(poly[:,0])),
                          np.sin(np.radians(poly[:,1]))])
    vs_next = np.roll(vs, -1, axis=0)
    ab = vs_next - vs
    t = np.clip(np.sum((p[None, :] - vs) * ab, axis=1) / (np.sum(ab * ab, axis=1) + 1e-30), 0.0, 1.0)
    q = vs + t[:, None] * ab
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    min_d = float(np.degrees(np.arccos(np.clip(np.max(q @ p), -1.0, 1.0))))
    return inside, min_d

def B_nu(lam_um, T):
    lam = lam_um * 1e-6
    nu = C_L / lam
    return (2.0 * H_P * nu**3 / C_L**2) / np.expm1(H_P * nu / (K_B * T))

def implied_distance_au(R_re, S_jy, T, lam_um, emiss=1.0):
    return (R_re * R_E / AU_M) * np.sqrt(emiss * np.pi * B_nu(lam_um, T) / (S_jy * JY))

def opt_mag(R_re, d_au, albedo, m_sun=M_SUN_R):
    return m_sun - 2.5 * np.log10(albedo * (R_re * R_E / AU_M)**2) + 10.0 * np.log10(d_au)

def coupled_opt_mag(S_jy, lam_um, T, R_re, albedo, emiss=1.0, m_sun=M_SUN_R):
    R_au = R_re * R_E / AU_M
    flux_ratio = albedo * (S_jy * JY)**2 / ((emiss * np.pi * B_nu(lam_um, T))**2 * R_au**2)
    return m_sun - 2.5 * np.log10(flux_ratio)

# ==============================================================================
# PART 1: PHAN ET AL. (2025, arXiv:2504.17288) LAMBERT MANIFOLD, PARALLAX, SED
# ==============================================================================
print("=" * 78)
print("PART 1: EXACT 2-EPOCH LAMBERT MANIFOLD, PARALLAX & SED AUDIT (arXiv:2504.17288)")
print("=" * 78)

u1 = radec_to_ecl(35.74075, -48.5125)
u2 = radec_to_ecl(35.18379, -49.2135)
sep_arcmin = np.degrees(np.arccos(np.clip(np.dot(u1, u2), -1.0, 1.0))) * 60.0
assert abs(sep_arcmin - 47.4586) < 1e-3, f"Angular separation mismatch: {sep_arcmin}"
lam1 = np.degrees(np.arctan2(u1[1], u1[0])) % 360.0
bet1 = np.degrees(np.arcsin(u1[2]))
lam2 = np.degrees(np.arctan2(u2[1], u2[0])) % 360.0
bet2 = np.degrees(np.arcsin(u2[2]))
print(f"IRAS  F02211-4844:         ecliptic (lam, bet) = ({lam1:.4f}, {bet1:.4f}) deg | gal b = {radec_to_galactic(35.74075,-48.5125)[1]:.2f} deg")
print(f"AKARI J0220440-491247:     ecliptic (lam, bet) = ({lam2:.4f}, {bet2:.4f}) deg | gal b = {radec_to_galactic(35.18379,-49.2135)[1]:.2f} deg")
print(f"Exact angular separation:  {sep_arcmin:.4f}' (published: 47.4586')")

t1_start, t1_mid, t1_end = jd(1983, 6, 26), jd(1983, 7, 30), jd(1983, 9, 1)
t2_no, t2_yes = jd(2006, 6, 26), jd(2006, 12, 26)
t_des_s, t_des_m, t_des_e = jd(2013, 9, 1), jd(2016, 10, 1), jd(2019, 1, 1)
t_2026 = jd(2026, 12, 28)

# Machine-precision Lambert + Kepler round-trip assertion
r1_t = earth_helio_ecl(t1_mid) + 500.0 * u1
r2_t = earth_helio_ecl(t2_yes) + 502.0 * u2
dt_t = (t2_yes - t1_mid) / 365.25
v1_t, v2_t, isb_t = solve_lambert_izzo(r1_t, r2_t, dt_t)
r2_p, v2_p = propagate_kepler(r1_t, v1_t, dt_t)
assert np.linalg.norm(r2_p - r2_t) < 1e-11 and np.linalg.norm(v2_p - v2_t) < 1e-12
print(f"Lambert+Kepler round-trip check: |dr|={np.linalg.norm(r2_p-r2_t):.2e} AU (PASS)")

# Exact retrograde geometric theorem: (r1 x r2)_z < 0 => i > 90 deg
u1xu2_z = u1[0]*u2[1] - u1[1]*u2[0]
assert u1xu2_z < 0.0
rE2 = earth_helio_ecl(t2_yes)

print("\n[1A] Exact Bound-Orbit Ceilings, Retrograde Thresholds & DES Y6 Sky Corridors:")
for ep_name, t1 in [("1983-06-26 (earliest)", t1_start), ("1983-07-30 (mid-IRAS)", t1_mid), ("1983-09-01 (latest)", t1_end)]:
    rE1 = earth_helio_ecl(t1)
    dt_yr = (t2_yes - t1) / 365.25
    # Exact all-bound retrograde threshold r_retro
    r_retro = 0.0
    for D1 in np.linspace(10.0, 250.0, 2401):
        dD = min(D1 - 1.0, np.sqrt(2.0 * GM_SUN / D1) * dt_yr)
        hz_max = max((rE1[0]+D1*u1[0])*(rE2[1]+D2*u2[1]) - (rE1[1]+D1*u1[1])*(rE2[0]+D2*u2[0]) for D2 in (D1-dD, D1+dD))
        if hz_max >= 0.0:
            r_retro = D1
    # Exact bound ceiling & inclination envelope over (D1, D2)
    r1_max, r1_e06, i_min_200, i_max_200 = 0.0, 0.0, 180.0, 0.0
    des_ra, des_dec, e26_ra, e26_dec = [360., 0.], [90., -90.], [360., 0.], [90., -90.]
    for D1 in np.linspace(200.0, 720.0, 261):
        dD = np.sqrt(2.0 * GM_SUN / D1) * dt_yr * 1.05
        for D2 in np.linspace(D1 - dD, D1 + dD, 25):
            r1v, r2v = rE1 + D1*u1, rE2 + D2*u2
            sol = solve_lambert_izzo(r1v, r2v, dt_yr)
            if sol is None or not sol[2]: continue
            v1, v2, _ = sol
            el = rv_to_elements(r1v, v1)
            rm = np.linalg.norm(r1v)
            if rm > r1_max: r1_max = rm
            if el['e'] <= 0.6 and rm > r1_e06: r1_e06 = rm
            i_min_200 = min(i_min_200, el['i']); i_max_200 = max(i_max_200, el['i'])
            if int(round(D1)) % 20 == 0:
                for te, is_d in [(t_des_s, True), (t_des_m, True), (t_des_e, True), (t_2026, False)]:
                    rt, _ = propagate_kepler(r2v, v2, (te - t2_yes)/365.25)
                    rat, dect = ecl_to_radec(rt - earth_helio_ecl(te))
                    if is_d:
                        des_ra[0]=min(des_ra[0],rat); des_ra[1]=max(des_ra[1],rat)
                        des_dec[0]=min(des_dec[0],dect); des_dec[1]=max(des_dec[1],dect)
                    else:
                        e26_ra[0]=min(e26_ra[0],rat); e26_ra[1]=max(e26_ra[1],rat)
                        e26_dec[0]=min(e26_dec[0],dect); e26_dec[1]=max(e26_dec[1],dect)
    assert i_min_200 > 100.0 and r1_max <= 701.0
    print(f"  {ep_name:22s}: r_max={r1_max:6.2f} AU (e<=0.6: {r1_e06:6.2f} AU), r_retro={r_retro:6.2f} AU, i(r>=200) in [{i_min_200:.2f}, {i_max_200:.2f}] deg")
    print(f"    DES Y6 corridor: RA [{des_ra[0]:.3f}, {des_ra[1]:.3f}], Dec [{des_dec[0]:.3f}, {des_dec[1]:.3f}] | 2026: RA [{e26_ra[0]:.3f}, {e26_ra[1]:.3f}], Dec [{e26_dec[0]:.3f}, {e26_dec[1]:.3f}]")

# Astrometric MC (IRAS 30", AKARI 15", N=1000)
rng = np.random.default_rng(42)
rE1_mid = earth_helio_ecl(t1_mid)
dt_mid = (t2_yes - t1_mid) / 365.25
rmax_mc, i500_mc = [], []
for _ in range(1000):
    d1, d2 = rng.normal(0, 30.0/3600.0, 2), rng.normal(0, 15.0/3600.0, 2)
    u1p = radec_to_ecl(35.74075 + d1[0]/np.cos(np.radians(-48.5125)), -48.5125 + d1[1])
    u2p = radec_to_ecl(35.18379 + d2[0]/np.cos(np.radians(-49.2135)), -49.2135 + d2[1])
    def fpar(D):
        r1, r2 = rE1_mid + D*u1p, rE2 + D*u2p
        r1m, r2m = np.linalg.norm(r1), np.linalg.norm(r2)
        c = np.linalg.norm(r2 - r1); s = 0.5*(r1m + r2m + c)
        lam = np.sqrt(max(0.0, 1.0 - c/s))
        return np.sqrt(2.0*GM_SUN/s**3)*dt_mid - (2.0/3.0)*(1.0 - lam**3)
    rmax_mc.append(brentq(fpar, 500.0, 800.0))
    h = np.cross(rE1_mid + 500.0*u1p, rE2 + 500.0*u2p)
    i500_mc.append(np.degrees(np.arccos(h[2]/np.linalg.norm(h))))
print(f"  Astrometric MC (IRAS 30 arcsec, AKARI 15 arcsec, mid-IRAS): r_max = {np.mean(rmax_mc):.2f} +- {np.std(rmax_mc):.2f} AU, i(500 AU) = {np.mean(i500_mc):.2f} +- {np.std(i500_mc):.2f} deg")

print("\n[1B] Representative Minimum-Energy Bound Lambert Orbits & 67-Day IRAS Parallax Contradiction:")
phan_circ_el = None
phan_ecc_el = None
for D1 in [300.0, 400.0, 500.0, 550.0, 600.0, 650.0, 670.0]:
    res = minimize_scalar(lambda D2: rv_to_elements(rE1_mid + D1*u1, solve_lambert_izzo(rE1_mid + D1*u1, rE2 + D2*u2, dt_mid)[0])['E'],
                          bounds=(D1 - 12.0, D1 + 12.0), method='bounded')
    D2 = res.x
    v1, v2, isb = solve_lambert_izzo(rE1_mid + D1*u1, rE2 + D2*u2, dt_mid)
    el = rv_to_elements(rE1_mid + D1*u1, v1)
    if D1 == 550.0: phan_circ_el = el
    if D1 == 500.0: phan_ecc_el = el
    rs, _ = propagate_kepler(rE1_mid + D1*u1, v1, (t1_start - t1_mid)/365.25)
    re, _ = propagate_kepler(rE1_mid + D1*u1, v1, (t1_end - t1_mid)/365.25)
    us = rs - earth_helio_ecl(t1_start); us /= np.linalg.norm(us)
    ue = re - earth_helio_ecl(t1_end);   ue /= np.linalg.norm(ue)
    shift_67d = np.degrees(np.arccos(np.clip(np.dot(us, ue), -1.0, 1.0))) * 3600.0
    rno, _ = propagate_kepler(rE2 + D2*u2, v2, (t2_no - t2_yes)/365.25)
    uno = rno - earth_helio_ecl(t2_no); uno /= np.linalg.norm(uno)
    shift_6m = np.degrees(np.arccos(np.clip(np.dot(uno, u2), -1.0, 1.0))) * 60.0
    print(f"  D1={D1:5.1f} AU: a={el['a']:7.1f}, e={el['e']:.4f}, q={el['q']:5.1f}, i={el['i']:6.2f}deg | 67d IRAS={shift_67d:5.1f} arcsec ({shift_67d/60:.2f} arcmin), 6m AKARI={shift_6m:.2f} arcmin")
    if D1 <= 670.0:
        assert shift_67d > 300.0, "67-day parallax must exceed 300 arcsec for all bound orbits!"

print("\n[1C] Profiled 3-Band & 4-Band Far-IR Blackbody SED Audit (Table 2 of arXiv:2504.17288):")
T_100_90 = brentq(lambda T: B_nu(100.0, T)/B_nu(90.0, T) - 0.52/0.27, 5.0, 100.0)
print(f"  Observed S100/S90 = 0.52/0.27 = {0.52/0.27:.3f} requires T = {T_100_90:.2f} K (predicting S100/S60 = {B_nu(100,T_100_90)/B_nu(60,T_100_90):.1f} vs obs 2.17)")
print(f"  For any T in [28, 53] K: B_nu(100)/B_nu(90) in [{B_nu(100,53)/B_nu(90,53):.3f}, {B_nu(100,28)/B_nu(90,28):.3f}]")
for label, lams, obs in [
    ("3-band (60, 90, 100 um)", np.array([60., 90., 100.]), np.array([0.24, 0.27, 0.52])),
    ("4-band (60, 65, 90, 100 um)", np.array([60., 65., 90., 100.]), np.array([0.24, 0.09, 0.27, 0.52])),
]:
    def c2(T, sf=0.15):
        sig = sf * obs
        b = np.array([B_nu(l, T) for l in lams])
        A = np.sum(obs * b / sig**2) / np.sum(b**2 / sig**2)
        return np.sum(((obs - A*b)/sig)**2), A*b
    r_opt = minimize_scalar(lambda T: c2(T, 0.15)[0], bounds=(10.0, 150.0), method='bounded')
    chi15, mod = c2(r_opt.x, 0.15)
    chi20, _   = c2(r_opt.x, 0.20)
    print(f"  {label:28s}: best T={r_opt.x:5.2f} K, mod={np.round(mod,3)}, chi2(15%)={chi15:5.2f}, chi2(20%)={chi20:5.2f}")

# ==============================================================================
# PART 2: THERMAL-OPTICAL COUPLING THEOREM & DES Y6 / PS1 / ZTF EXCLUSION
# ==============================================================================
print("\n" + "=" * 78)
print("PART 2: THERMAL-OPTICAL COUPLING & ARCHIVAL DES Y6 / PS1 / ZTF EXCLUSION")
print("=" * 78)

# Verify closed-form algebraic identity to machine precision
_dt = implied_distance_au(3.5, 0.89, 47.0, 90.0, emiss=0.7)
assert abs(opt_mag(3.5, _dt, 0.3, M_SUN_R) - coupled_opt_mag(0.89, 90.0, 47.0, 3.5, 0.3, emiss=0.7, m_sun=M_SUN_R)) < 1e-12
print("Closed-form thermal-optical flux coupling identity verified to <1e-12 mag (PASS)")

print("\n[2A] Official DES Y6 Footprint (des-round19-poly.txt, 553 vertices) Inclusion Check:")
des_checks = [
    ("Phan+25 IRAS 1983 (F02211-4844)",          35.74075, -48.5125),
    ("Phan+25 AKARI 2006 (J0220440-491247)",     35.18379, -49.2135),
    ("Phan+25 DES-Y6 corridor center (2016)",    35.26,    -49.48),
    ("Chen+25 Cand 1 2007 (J0250422-150114)",    42.676,   -15.021),
    ("Chen+25 Cand 2 2006 (J0301112-164240)",    45.297,   -16.711),
]
for name, ra, dec in des_checks:
    ins, dist = point_in_des(ra, dec)
    gl, gb = radec_to_galactic(ra, dec)
    assert ins, f"{name} expected inside DES Y6!"
    print(f"  {name:40s}: INSIDE DES Y6 = {ins} (margin = {dist:5.2f} deg, gal b = {gb:+6.2f} deg)")

# Check maximum 12.5-yr bound-orbit displacement (2006.58 -> 2019.0) for Chen+25 candidates
for d_chk in [115.0, 200.0, 300.0, 500.0]:
    dtheta_deg = np.degrees((np.sqrt(2.0 * GM_SUN / d_chk) * 12.5 + 2.0) / d_chk)
    print(f"  Max 12.5-yr bound displacement (v<=v_esc + 2 AU parallax) at d={d_chk:5.1f} AU: {dtheta_deg:.2f} deg (vs 6.44 deg DES margin)")
assert np.degrees((np.sqrt(2.0 * GM_SUN / 115.0) * 12.5 + 2.0) / 115.0) < 6.44

print("\n[2B] Phan et al. (2025) DES Y6 r-band Brightness & Max Permitted Albedo (r > 23.8):")
for R_re, lbl in [(2.60, "Russell25 6.6Me (2.60 Re)"), (2.94, "Phan min 7Me (2.94 Re)"), (3.55, "12Me (3.55 Re)"), (3.95, "Phan max 17Me (3.95 Re)")]:
    for d in [545.0, 679.3]:
        r03 = opt_mag(R_re, d, 0.30, M_SUN_R)
        r01 = opt_mag(R_re, d, 0.10, M_SUN_R)
        pmax = 0.10 * 10.0**(-0.4 * (23.8 - r01))
        print(f"  {lbl:26s} at d={d:5.1f} AU: r(p=0.3)={r03:5.2f}, r(p=0.1)={r01:5.2f} | DES r>23.8 => p_max={pmax:.4f}")

print("\n[2C] Chen et al. (2025, arXiv:2506.12854) Both Candidates (emiss=1.0 conservative upper-d bound):")
for cname, S_min, S_mean in [("Cand 1 (J0250422-150114: 0.61/1.62 Jy)", 0.61, 1.115),
                             ("Cand 2 (J0301112-164240: 1.27/0.51 Jy)", 0.51, 0.890)]:
    print(f"  -- {cname} --")
    for mlbl, Mm, Rre, Teff in PHYSICAL_P9_MODELS:
        dm = implied_distance_au(Rre, S_mean, Teff, 90.0, 1.0)
        dl = implied_distance_au(Rre, S_min,  Teff, 90.0, 1.0)
        rm03 = coupled_opt_mag(S_mean, 90.0, Teff, Rre, 0.30, 1.0, M_SUN_R)
        rl03 = coupled_opt_mag(S_min,  90.0, Teff, Rre, 0.30, 1.0, M_SUN_R)
        rl01 = coupled_opt_mag(S_min,  90.0, Teff, Rre, 0.10, 1.0, M_SUN_R)
        pmax = 0.10 * 10.0**(-0.4 * (23.8 - rl01))
        assert rl01 < 23.0, f"Expected all models brighter than DES r=23.8!"
        print(f"    {mlbl:39s} | d_mean={dm:5.1f} r_mean(.3)={rm03:5.2f} | d_min={dl:5.1f} r_min(.3)={rl03:5.2f} r_min(.1)={rl01:5.2f} | p_max(DES)={pmax:.4f}")

# ==============================================================================
# PART 3: POST-2025 ETNO CLUSTERING & EXACT LOOK-ELSEWHERE CALIBRATION
# ==============================================================================
print("\n" + "=" * 78)
print("PART 3: POST-2025 ETNO APSIDAL CLUSTERING & LOOK-ELSEWHERE AUDIT")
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
    return float(Rbar), float(np.degrees(np.arctan2(S, C)) % 360.0), float(np.clip(p, 0.0, 1.0))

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

def p2sig(p): return float(norm.isf(p / 2.0))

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

datasets = [
    ("SCT 2025 original (N=51, a<1000)",                     SCT25_TABLE1),
    ("SCT + 2023 KQ14 + 2017 OF201 (N=53, a<1000)",          SCT25_TABLE1 + [OBJ_KQ14, OBJ_OF201]),
    ("SCT + KQ14 + OF201 + Leleakuhonua (N=54, all-a)",      SCT25_TABLE1 + [OBJ_KQ14, OBJ_OF201, OBJ_LELE]),
    ("Strict STABLE only a<1000 (SCT+KQ14, no metastable)",  [o for o in SCT25_TABLE1 + [OBJ_KQ14] if not o[6]]),
]
for lbl, ds in datasets:
    aa = np.array([o[1] for o in ds]); qq = np.array([o[2] for o in ds])
    ii = np.array([o[3] for o in ds]); ww = np.array([o[4] for o in ds]); OO = np.array([o[5] for o in ds])
    mo = aa > 170.0
    st = perm_and_lee(aa, ww, Nperm=10000, seed=42)
    Rb, mang, pray = rayleigh_stats(ww[mo])
    eobs, pe = e_vec_mc(aa[mo], qq[mo], ii[mo], ww[mo], OO[mo], Nmc=100000, seed=7)
    print(f"\n[{lbl}] (N_in={np.sum(~mo)}, N_out={np.sum(mo)})")
    print(f"  Kuiper (170 AU): V={st['V']:.4f}, p_asymp={st['p_ka']:.5f} ({p2sig(st['p_ka']):.2f}sig), p_perm={st['p_kp']:.5f} ({p2sig(st['p_kp']):.2f}sig)")
    print(f"  Watson U^2:      U2={st['U2']:.4f}, p_perm={st['p_up']:.5f} ({p2sig(st['p_up']):.2f}sig)")
    print(f"  LEE ({st['n_splits']} splits): a_best={st['a_best']:.1f} AU, p_min={st['p_min']:.5f} -> p_GLOBAL_LEE={st['p_lee']:.5f} ({p2sig(st['p_lee']):.2f}sig) [TF={st['p_lee']/st['p_min']:.1f}x]")
    print(f"  Rayleigh/3D<e>:  Rbar={Rb:.4f} (<w>={mang:.1f}deg, p={pray:.5f}, {p2sig(pray):.2f}sig) | |<e>|={eobs:.4f} (p={pe:.5f}, {p2sig(pe):.2f}sig)")

# Sednoid-only (q > 60 AU, a > 200 AU) exact MC Rayleigh test
rng_s = np.random.default_rng(99)
sed3 = np.array([24.7, 95.7, 59.0])
sed4 = np.array([24.7, 95.7, 59.0, 270.814])
for lbl, ws in [("Pre-2025 3 sednoids", sed3), ("Post-2025 4 sednoids (+2023 KQ14)", sed4)]:
    Rb = float(np.hypot(np.mean(np.cos(np.radians(ws))), np.mean(np.sin(np.radians(ws)))))
    ang = rng_s.uniform(0, 2*np.pi, size=(300000, len(ws)))
    p_ex = float(np.mean(np.hypot(np.mean(np.cos(ang), axis=1), np.mean(np.sin(ang), axis=1)) >= Rb))
    print(f"  {lbl:36s}: Rbar={Rb:.4f}, p_exact_Rayleigh={p_ex:.4f} ({p2sig(p_ex):.2f}sig)")

# ==============================================================================
# PART 4: EXACT 3D DOUBLE-AVERAGED SECULAR DYNAMICS (4.0 GYR) & VISE QUANTIFICATION
# ==============================================================================
print("\n" + "=" * 78)
print("PART 4: EXACT 3D DOUBLE-AVERAGED SECULAR DYNAMICS (4.0 GYR) & TWO-SIDED VISE")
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

# [4A] Benchmark giant-planet precession vs Chen et al. (2025) N-body rates
pub_rates = {"2023 KQ14": 610.0, "2012 VP113": 284.0, "90377 Sedna": 136.0, "541132 Lele": 51.0}
print("[4A] 4-Giant-Planet Secular Precession Benchmark vs Chen et al. (2025) N-body:")
for name, a, q, inc, varpi, Om in key_objs:
    j0, e0 = elems_to_je(1.0 - q/a, inc, Om, (varpi - Om) % 360.0)
    sol = solve_ivp(gauss_rhs, [0.0, 0.1], np.concatenate([j0, e0]), args=(a, (None,None,0.0), 64, 3.0, False), rtol=1e-8, atol=1e-10)
    _, _, _, _, w1 = je_to_elems(sol.y[:3, -1], sol.y[3:, -1])
    rate = ((w1 - varpi + 180.0) % 360.0 - 180.0) / 0.1
    if name in pub_rates:
        rel = 100.0 * (rate - pub_rates[name]) / pub_rates[name]
        assert abs(rel) < 6.0, f"Precession benchmark failed for {name}: {rel}%"
        print(f"  {name:14s}: {rate:6.1f} deg/Gyr vs Chen+25 {pub_rates[name]:5.1f} deg/Gyr ({rel:+.1f}%) [PASS]")
    else:
        print(f"  {name:14s}: {rate:6.1f} deg/Gyr")

# [4B] Exact non-crossing 4.0-Gyr vZLK destruction by Phan et al. retrograde candidate vs prograde Wide650 & Control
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

print("\n[4C] 4.0-Gyr Double-Averaged Secular Evolution (Nq=64, eps=3.0 AU; exact non-crossing for KQ14 & VP113):")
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

# [4D] Two-sided vise: Instantaneous secular dq/dt (AU/100 Myr) across 8 Omega_p phases + MOID + V_aph
print("\n[4D] Post-2025 Two-Sided Secular Vise (2023 KQ14 vs 2017 OF201, 8 Omega_p phases, varpi_p=247.6 deg):")
def exact_moid(a1, e1, i1, Om1, om1, a2, e2, i2, Om2, om2, N=360):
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
            dy = gauss_rhs(0.0, np.concatenate([j0, e0]), a, ring, 64, 5.0, True)
            lst.append(-a * (np.dot(e0, dy[3:]) / ev) * 0.1)
    R_H = ap * (mp * M_EARTH_MSUN / 3.0)**(1.0/3.0)
    moid_kq = exact_moid(ap, ep, ip, 97.5, 150.1, 251.9, 1-65.9/251.9, 10.98, 72.104, 198.71)
    # Quadrupole torque ratio at a=250 AU, q=45 AU, i=15 deg
    e250 = 1.0 - 45.0/250.0
    dv_p9 = 0.75 * np.sqrt(GM_SUN/250.0**3) * (mp*M_EARTH_MSUN) * (250.0/ap)**3 / (1 - ep**2)**1.5 * np.sqrt(1 - e250**2) * np.degrees(1.0) * 1e9
    # Russell (2025) mini-Neptune V_aph (R = 2.3*(m/6.6)^0.33 Re, p=0.40)
    R_r25 = 2.3 * (mp / 6.6)**0.33
    V_aph = opt_mag(R_r25, ap*(1.0 + ep), 0.40, M_SUN_V)
    print(f"  {mname:30s}: MOID_KQ14={moid_kq:5.1f}AU ({moid_kq/R_H:4.1f}R_H) | med dq/dt: KQ14={np.median(dq_kq):+7.2f}, OF201={np.median(dq_of):+6.2f} AU/100Myr | dvarpi_P9/GP@250={dv_p9/dv_gp_250:.3f} | V_aph={V_aph:.2f}")

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED. Total offline verification runtime: {time.time() - T_GLOBAL_START:.2f} s")
print("=" * 78)
