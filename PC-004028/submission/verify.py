#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons PC-004028 (PC-4028):
"Progenitor survival and explosion mechanisms in SN 2009ip-like transients"
(Revision Round 2)

Dependencies: Python 3 stdlib + numpy + scipy ONLY. Zero network calls.
Zero external data files required; all published observational tables, the
complete 200-pulse Renzo et al. (2020) bare-He PPISN grid, and the Woosley
(2017) H-rich blue-star (B-series) PPISN table are embedded verbatim with
paper and table provenance.

Modules verified:
  1. SN 2009ip resolution: Smith+22 (2205.02896) vs Pessi+23 (2308.07370)
     distance-modulus reconciliation, HST+Spitzer (Szalai+21 2106.12427)
     selective & grey/optically thick dust bounds, JWST/MIRI predictions,
     hot bare-core/WR UV + ionizing-photon (Q0, Q_He+) bounds for both
     L_prog = 10^5.85 Lsun and Woosley (2017) dormant contracting He cores
     (L = 10^40 erg/s).
  2. Closed-form moving-wind thin-shell snowplow audit of Moriya (2015,
     1503.01297): demonstrates that for a 2012a inner shell co-moving with the
     550 km/s wind, Moriya's model is NOT falsified on energetics (luminosities
     are only 6.5-11.4% below Eq. 4 for Table 1 parameters, or 7.7-13.8% for
     the direct algebraic root of Eq. (10) (eqMex); spherical f_Omega=1 refits
     still need only 2.36-4.37e49 erg), verifies numerical ODE convergence to the
     2^(-5/2) analytical asymptote, and quantifies how disk asphericity
     (f_Omega=0.05-0.25 assuming isotropic ejecta) scales E_ex,tot to
     (0.95-4.73)e50 erg (eps_early=1) or (1.75-8.73)e50 erg (eps_early=0.5).
  3. SN 2011fh audit (with unsupported cluster subtraction withdrawn):
     2016 HST F814W Vega/AB check (Pessi+22 vs Reguitti+24), 2021-2023 PROMPT
     absolute magnitude check (M_V = -12.7..-12.9, exceeding quiescent stars),
     and integrated Event A + B + tail radiated energy (>= 4.66e49 erg).
  4. PPISN grid & population audit (like-for-like):
     - Renzo+20 (2002.05077) Table 2 (200 pulses / 112 bare-He models):
       FINAL-pulse survival ceiling (264.6 d; 0/112 >= 1 yr) vs NON-FINAL pulse
       survival times (49 pulses in 46/112 models >= 1 yr; 42 in 39 >= 10 yr;
       37 in 34 >= 1000 yr, up to 9772 yr).
     - Woosley (2017, 1608.08939) Model He52 peak-to-bulk velocity ratio
       (8000 / 2500 = 3.20) & Table 4 H-rich B-series bulk v_rms (531-2813 km/s),
       kinetic-energy budgets, and dormant survival times (1.2-20 yr).
     - Corrected volumetric-rate vs IMF comparison (showing 1.47-1.63% for
       95-140 Msun is 69-76% of the 2.14% +/- 0.81% floor, and 3.32-3.63% for
       70-140 Msun exceeds it, so raw IMF counts alone do NOT exclude single-star
       PPISN dominance) alongside the 11-event local emission-line oxygen
       metallicity audit (10/11 central estimates > Zsun/3; 8/11 firmly >= 0.47 Zsun;
       only LSQ13zm firmly <= Zsun/3).
  5. SN 2016cvk Table 5 (Matilainen+25, 2509.02125) bolometric integration,
     HST disappearance checks (SN 2005gl, SN 2015bh, SN 2016jbu), SN 2024hpj
     peak-mag typo check (Salmaso+26, 2508.14579), and merger energy bounds.
  6. Unified 19-event like-for-like physical classification & model-independent
     inelastic collision energy bounds.
"""

import math
from collections import defaultdict
import numpy as np
from scipy.integrate import quad, solve_ivp, trapezoid
from scipy.optimize import brentq
from scipy.special import gamma, zeta

# ==============================================================================
# PHYSICAL CONSTANTS (CGS, CODATA / IAU 2015)
# ==============================================================================
H_P = 6.62607015e-27          # erg s
C_L = 2.99792458e10           # cm s^-1
K_B = 1.380649e-16            # erg K^-1
SIGMA_SB = 5.670374419e-5     # erg cm^-2 s^-1 K^-4
G_N = 6.67430e-8              # cm^3 g^-1 s^-2
M_SUN = 1.98847e33            # g
R_SUN = 6.957e10              # cm
L_SUN = 3.828e33              # erg s^-1
PC_CM = 3.0856775814913673e18 # cm
MPC_CM = 1e6 * PC_CM          # cm
DAY_S = 86400.0               # s
YR_S = 365.25 * DAY_S         # s
EV_ERG = 1.602176634e-12      # erg eV^-1

# ==============================================================================
# EMBEDDED PUBLISHED DATA TABLES (VERBATIM FROM ARXIV SOURCES)
# ==============================================================================
# 1. Renzo et al. (2020, arXiv:2002.05077), Table 2 (pulses_table_new.txt):
#    200 pulses across 112 bare He-core PPISN models (M_He,init = 41.25..80.00 Msun, Z=0.001).
#    Columns: (M_He_init [Msun], pulse_idx, M_pre_pulse [Msun], dM_pulse [Msun],
#              log10(t_CC - t_pulse_end [yr]), dur_pulse [hr], v_cm [10^3 km/s])
RENZO20_PULSES = [
    (41.25, 1, 34.6, 0.0, -6.14, 0.0, 3.83),
    (42.0, 1, 35.14, 0.0, -4.79, 0.0, 2.84),
    (42.25, 1, 35.33, 0.0, -4.21, 1.0, 2.45),
    (42.5, 1, 35.51, 0.01, -3.84, 1.0, 1.97),
    (42.75, 1, 35.69, 0.02, -3.75, 2.0, 1.87),
    (43.0, 1, 35.87, 0.01, -3.74, 2.0, 1.85),
    (43.25, 1, 36.05, 0.02, -3.59, 2.0, 1.77),
    (43.5, 1, 36.23, 1.52, -1.92, 105.0, 3.87),
    (43.75, 1, 36.42, 0.55, -2.32, 33.0, 3.52),
    (44.0, 1, 36.59, 0.87, -2.06, 73.0, 3.63),
    (44.25, 1, 36.77, 0.54, -2.21, 53.0, 3.27),
    (44.5, 1, 36.95, 0.05, -3.37, 4.0, 1.72),
    (44.75, 1, 37.13, 0.06, -3.15, 6.0, 1.64),
    (45.0, 1, 37.31, 0.07, -3.08, 7.0, 1.64),
    (45.25, 1, 37.5, 0.07, -3.01, 8.0, 1.61),
    (45.5, 1, 37.67, 0.09, -3.01, 9.0, 1.57),
    (45.75, 1, 37.85, 0.05, -2.89, 11.0, 1.46),
    (46.0, 1, 38.03, 0.06, -2.85, 12.0, 1.55),
    (46.25, 1, 38.21, 0.03, -2.81, 11.0, 1.37),
    (46.5, 1, 38.39, 0.03, -2.8, 10.0, 1.4),
    (46.75, 1, 38.56, 0.13, -2.74, 16.0, 1.59),
    (47.0, 1, 38.74, 0.09, -2.72, 17.0, 1.54),
    (47.25, 1, 38.92, 0.29, -2.62, 21.0, 1.66),
    (47.5, 1, 39.1, 0.44, -2.46, 30.0, 1.64),
    (47.75, 1, 39.28, 0.03, -2.73, 15.0, 1.36),
    (48.0, 1, 39.45, 0.61, -2.23, 51.0, 1.78),
    (48.25, 1, 39.64, 0.48, -2.36, 38.0, 1.56),
    (48.75, 1, 39.98, 0.89, -2.06, 76.0, 1.61),
    (49.0, 1, 40.17, 1.08, -1.76, 152.0, 1.63),
    (49.25, 1, 40.34, 1.14, -1.74, 160.0, 1.62),
    (49.5, 1, 40.52, 0.52, -2.3, 43.0, 1.78),
    (49.75, 1, 40.7, 1.64, -1.69, 180.0, 1.66),
    (50.0, 1, 40.88, 1.24, -1.84, 127.0, 1.67),
    (50.25, 1, 41.05, 1.84, -1.63, 208.0, 1.7),
    (50.5, 1, 41.23, 1.69, -1.78, 145.0, 1.78),
    (50.75, 1, 41.41, 1.97, -1.62, 213.0, 1.75),
    (51.0, 1, 41.58, 0.4, -1.27, 30.0, 2.21),
    (51.0, 2, 41.18, 1.61, -2.74, 16.0, 1.45),
    (51.5, 1, 41.93, 1.85, -1.58, 231.0, 1.88),
    (51.75, 1, 42.11, 0.43, -1.25, 35.0, 2.11),
    (51.75, 2, 41.68, 1.7, -2.39, 36.0, 1.64),
    (52.0, 1, 42.28, 0.74, -1.1, 65.0, 2.22),
    (52.0, 2, 41.53, 1.49, -2.78, 15.0, 1.51),
    (52.25, 1, 42.46, 0.15, -1.9, 110.0, 1.92),
    (52.5, 1, 42.64, 0.09, -1.83, 131.0, 1.6),
    (52.75, 1, 42.81, 0.39, -1.71, 169.0, 1.86),
    (53.0, 1, 42.98, 0.24, -1.86, 120.0, 1.51),
    (53.25, 1, 43.16, 0.12, -2.13, 65.0, 1.59),
    (53.5, 1, 43.33, 1.41, -1.5, 280.0, 1.99),
    (53.75, 1, 43.5, 1.23, -1.56, 240.0, 1.95),
    (54.0, 1, 43.68, 1.56, -1.32, 417.0, 1.81),
    (54.5, 1, 44.03, 1.75, -1.43, 328.0, 1.95),
    (54.75, 1, 44.2, 1.29, -1.23, 203.0, 2.12),
    (54.75, 2, 42.9, 0.56, -2.57, 24.0, 1.51),
    (55.0, 1, 44.37, 1.19, -1.37, 372.0, 1.97),
    (55.25, 1, 44.55, 0.32, -1.24, 3.0, 2.19),
    (55.25, 2, 44.23, 0.78, -1.24, 282.0, 1.85),
    (55.25, 3, 43.45, 0.25, -2.26, 48.0, 1.49),
    (55.5, 1, 44.72, 1.32, -1.4, 351.0, 1.88),
    (55.75, 1, 44.89, 0.44, -1.21, 4.0, 2.14),
    (55.75, 2, 44.45, 1.06, -1.76, 152.0, 1.68),
    (56.0, 1, 45.07, 0.5, -1.06, 3.0, 2.16),
    (56.0, 2, 44.57, 1.1, -1.58, 231.0, 1.76),
    (56.25, 1, 45.24, 0.52, -1.07, 3.0, 2.18),
    (56.25, 2, 44.72, 1.13, -1.74, 161.0, 1.59),
    (56.5, 1, 45.42, 0.64, -0.94, 6.0, 2.14),
    (56.5, 2, 44.77, 0.75, -1.98, 91.0, 1.48),
    (56.75, 1, 45.59, 0.63, -0.95, 6.0, 2.14),
    (56.75, 2, 44.96, 1.81, -1.81, 135.0, 1.79),
    (57.0, 1, 45.76, 0.69, -0.84, 5.0, 2.16),
    (57.0, 2, 45.07, 1.39, -0.85, 1249.0, 1.66),
    (57.25, 1, 45.93, 0.74, -0.78, 9.0, 2.14),
    (57.25, 2, 45.19, 1.58, -0.78, 1449.0, 1.67),
    (57.5, 1, 46.1, 0.89, -0.57, 17.0, 2.14),
    (57.5, 2, 45.21, 1.31, -1.93, 103.0, 1.54),
    (57.75, 1, 46.27, 0.99, -0.41, 30.0, 2.15),
    (57.75, 2, 45.28, 2.22, -1.6, 218.0, 1.96),
    (58.0, 1, 46.45, 1.09, -0.26, 29.0, 2.16),
    (58.0, 2, 45.35, 2.29, -1.57, 234.0, 1.65),
    (58.25, 1, 46.62, 1.16, -0.15, 34.0, 2.16),
    (58.25, 2, 45.45, 2.9, -0.15, 6239.0, 1.77),
    (58.5, 1, 46.79, 1.08, -0.3, 34.0, 2.15),
    (58.5, 2, 45.71, 1.7, -1.77, 150.0, 1.63),
    (58.75, 1, 46.96, 1.29, 0.03, 38.0, 2.18),
    (58.75, 2, 45.67, 1.68, -1.25, 496.0, 1.76),
    (59.0, 1, 47.13, 1.18, -0.14, 34.0, 2.16),
    (59.0, 2, 45.95, 3.26, -0.14, 6323.0, 1.85),
    (59.25, 1, 47.31, 1.45, 0.27, 38.0, 2.2),
    (59.25, 2, 45.86, 1.69, -1.15, 451.0, 1.87),
    (59.5, 1, 47.48, 1.31, 0.04, 36.0, 2.18),
    (59.5, 2, 46.17, 1.04, -1.34, 147.0, 1.71),
    (59.5, 3, 44.19, 0.47, -3.1, 7.0, 1.7),
    (59.75, 1, 47.65, 1.5, 0.32, 38.0, 2.2),
    (59.75, 2, 46.15, 1.61, -1.09, 242.0, 1.63),
    (60.25, 1, 48.0, 1.38, 0.14, 38.0, 2.18),
    (60.25, 2, 46.61, 1.8, -1.26, 228.0, 1.66),
    (60.25, 3, 44.24, 0.02, -4.15, 1.0, 1.73),
    (60.75, 1, 48.33, 1.61, 0.47, 39.0, 2.2),
    (60.75, 2, 46.71, 2.06, -1.28, 458.0, 1.58),
    (61.75, 1, 49.0, 1.8, 0.71, 44.0, 2.23),
    (61.75, 2, 47.2, 1.26, -1.55, 247.0, 1.69),
    (62.75, 1, 49.67, 2.14, 1.21, 49.0, 2.29),
    (62.75, 2, 47.53, 1.91, -1.46, 305.0, 1.79),
    (63.75, 1, 50.34, 2.66, 1.98, 84.0, 2.39),
    (63.75, 2, 47.67, 1.56, -1.78, 147.0, 1.51),
    (64.25, 1, 50.67, 2.72, 2.04, 78.0, 2.39),
    (64.25, 2, 47.94, 1.46, -1.68, 185.0, 1.5),
    (64.75, 1, 51.01, 2.99, 2.43, 100.0, 2.47),
    (64.75, 2, 48.0, 1.25, -1.74, 160.0, 1.34),
    (65.75, 1, 51.66, 3.44, 2.89, 187.0, 2.58),
    (65.75, 2, 48.16, 0.01, -1.57, 43.0, 0.72),
    (65.75, 3, 44.89, 1.11, -2.43, 32.0, 1.98),
    (66.25, 1, 52.0, 3.64, 3.03, 332.0, 2.67),
    (66.25, 2, 48.27, 1.16, -1.53, 257.0, 1.17),
    (66.75, 1, 52.32, 3.75, 3.14, 165.0, 2.81),
    (66.75, 2, 48.47, 2.55, -1.52, 267.0, 1.11),
    (67.25, 1, 52.65, 3.8, 3.22, 113.0, 2.96),
    (67.25, 2, 48.71, 0.0, -1.17, 33.0, 0.56),
    (67.25, 3, 44.4, 1.22, -2.08, 73.0, 1.92),
    (67.75, 1, 52.99, 3.91, 3.22, 128.0, 2.89),
    (67.75, 2, 45.2, 1.57, -1.6, 219.0, 2.11),
    (68.25, 1, 53.31, 3.97, 3.35, 254.0, 3.25),
    (68.25, 2, 49.15, 0.0, -1.11, 6.0, 0.47),
    (68.25, 3, 44.24, 1.35, -2.31, 43.0, 1.78),
    (68.75, 1, 53.63, 3.94, 3.36, 221.0, 3.33),
    (68.75, 2, 44.54, 1.52, -1.99, 88.0, 1.86),
    (69.25, 1, 53.97, 4.08, 3.43, 226.0, 3.69),
    (69.25, 2, 44.08, 1.64, -1.95, 95.0, 1.92),
    (69.75, 1, 54.29, 4.2, 3.47, 390.0, 3.86),
    (69.75, 2, 44.31, 0.47, -1.25, 271.0, 2.34),
    (69.75, 3, 44.31, 1.84, -1.25, 488.0, 2.15),
    (70.25, 1, 54.62, 4.72, 3.51, 176.0, 3.9),
    (70.25, 2, 43.59, 1.62, -1.88, 95.0, 1.87),
    (70.75, 1, 54.94, 4.89, 3.53, 218.0, 3.89),
    (70.75, 2, 49.77, 0.0, -0.88, 49.0, 0.51),
    (70.75, 3, 43.49, 0.8, -1.98, 87.0, 2.11),
    (71.0, 1, 55.11, 5.02, 3.54, 196.0, 3.89),
    (71.0, 2, 49.8, 0.0, -0.8, 83.0, 0.58),
    (71.0, 3, 43.41, 0.82, -2.07, 74.0, 2.13),
    (71.25, 1, 55.26, 5.73, 3.58, 125.0, 3.86),
    (71.25, 2, 49.22, 0.01, -0.85, 130.0, 0.63),
    (71.25, 3, 42.61, 0.79, -2.1, 69.0, 2.15),
    (71.5, 1, 55.42, 5.39, 3.56, 78.0, 3.88),
    (71.5, 2, 49.73, 0.01, -0.78, 134.0, 0.68),
    (71.5, 3, 43.06, 0.72, -2.45, 31.0, 2.02),
    (71.75, 1, 55.59, 5.97, 3.59, 294.0, 3.84),
    (71.75, 2, 49.31, 0.01, -0.83, 161.0, 0.72),
    (71.75, 3, 42.48, 0.48, -3.05, 8.0, 1.77),
    (72.0, 1, 55.74, 5.85, 3.59, 236.0, 3.85),
    (72.0, 2, 49.58, 0.01, -0.78, 173.0, 0.77),
    (72.0, 3, 42.63, 0.73, -2.28, 46.0, 2.25),
    (72.25, 1, 55.91, 7.37, 3.63, 603.0, 3.63),
    (72.25, 2, 48.19, 0.01, -0.92, 194.0, 0.81),
    (72.25, 3, 41.57, 0.42, -3.12, 7.0, 1.83),
    (72.5, 1, 56.07, 7.32, 3.63, 656.0, 3.63),
    (72.5, 2, 48.41, 1.3, -0.88, 243.0, 0.71),
    (72.5, 3, 41.66, 0.54, -2.94, 10.0, 1.94),
    (72.75, 1, 56.24, 7.77, 3.64, 891.0, 3.59),
    (72.75, 2, 48.11, 1.35, -0.88, 273.0, 0.73),
    (72.75, 3, 41.39, 0.59, -2.77, 15.0, 2.05),
    (73.0, 1, 56.39, 8.29, 3.66, 1444.0, 3.55),
    (73.0, 2, 42.48, 0.38, -0.93, 281.0, 2.55),
    (73.0, 3, 42.48, 1.74, -0.93, 1030.0, 2.26),
    (73.25, 1, 56.55, 8.91, 3.67, 1746.0, 3.48),
    (73.25, 2, 42.16, 0.44, -0.97, 316.0, 2.52),
    (73.25, 3, 42.16, 1.75, -0.97, 938.0, 2.27),
    (73.5, 1, 56.72, 9.98, 3.7, 2120.0, 3.43),
    (73.5, 2, 46.34, 1.31, -1.02, 265.0, 0.75),
    (73.5, 3, 40.11, 0.47, -2.76, 15.0, 2.02),
    (73.75, 1, 56.87, 10.38, 3.7, 3240.0, 3.43),
    (73.75, 2, 46.09, 1.3, -1.04, 266.0, 0.75),
    (73.75, 3, 39.92, 0.45, -2.8, 14.0, 2.01),
    (74.75, 1, 57.51, 12.68, 3.74, 3825.0, 3.37),
    (74.75, 2, 44.46, 0.01, -1.23, 215.0, 0.83),
    (74.75, 3, 38.68, 0.43, -2.63, 21.0, 2.08),
    (75.0, 1, 57.68, 13.47, 3.75, 1685.0, 3.34),
    (75.0, 2, 44.2, 5.5, 3.75, 49697937.0, 0.8),
    (75.0, 3, 38.34, 1.27, -1.67, 187.0, 2.33),
    (75.25, 1, 57.84, 13.33, 3.75, 1850.0, 3.35),
    (75.25, 2, 44.51, 5.66, 3.75, 49472412.0, 0.86),
    (75.25, 3, 38.49, 1.67, -1.74, 160.0, 2.43),
    (75.5, 1, 57.99, 13.89, 3.76, 1400.0, 3.31),
    (75.5, 2, 44.1, 5.49, 3.76, 50205810.0, 0.85),
    (75.5, 3, 38.25, 1.3, -1.66, 192.0, 2.35),
    (76.25, 1, 58.47, 15.93, 3.78, 1875.0, 3.28),
    (76.25, 2, 42.18, 1.72, -1.39, 358.0, 1.03),
    (76.5, 1, 58.63, 16.99, 3.79, 542.0, 3.23),
    (76.5, 2, 41.28, 1.69, -1.48, 289.0, 0.99),
    (76.75, 1, 58.79, 18.06, 3.8, 888.0, 3.19),
    (76.75, 2, 40.39, 1.61, -1.64, 201.0, 0.92),
    (77.0, 1, 58.96, 19.04, 3.81, 1106.0, 3.15),
    (77.0, 2, 39.57, 2.26, -1.79, 144.0, 1.02),
    (77.25, 1, 59.1, 20.35, 3.82, 958.0, 3.09),
    (77.25, 2, 38.43, 1.99, -2.0, 88.0, 1.14),
    (77.5, 1, 59.27, 21.33, 3.82, 991.0, 3.05),
    (77.5, 2, 37.61, 1.75, -2.09, 72.0, 1.03),
    (77.75, 1, 59.43, 22.45, 3.83, 1234.0, 3.01),
    (77.75, 2, 36.66, 1.55, -2.25, 49.0, 0.99),
    (80.0, 1, 60.84, 41.62, 3.99, 20748.0, 2.35),
    (80.0, 2, 19.03, 0.01, -4.41, 0.0, 2.55),
]

# 2. Woosley (2017, arXiv:1608.08939), Table 4 (BLUE STAR MODELS, B80-B120):
#    Columns: (name, M_He [Msun], M_H [Msun], L_preSN [10^40 erg/s], T_eff [kK],
#              Duration [10^7 s], M_final [Msun], KE_eject [10^50 erg])
WOOSLEY17_BMODELS = [
    ("B80",     35.1, 10.5, 0.62, 23.9, 0.0016, 44.1,  0.042),
    ("B90",     39.2, 10.6, 0.71, 25.0, 0.102,  36.4,  4.1),
    ("B95",     43.0, 10.8, 0.80, 26.1, 0.215,  38.8,  5.6),
    ("B100",    44.8, 10.8, 0.83, 26.6, 1.11,   39.2,  8.1),
    ("B105",    47.4, 10.8, 0.89, 27.5, 6.32,   43.5,  6.3),
    ("B110-5",  49.8,  6.0, 0.92, 45.8, 33.2,   44.9,  7.9),
    ("B110",    49.8, 10.9, 1.01, 31.1, 13.9,   45.1,  8.7),
    ("B110-20", 49.9, 21.0, 1.06, 26.3, 16.4,   45.5,  7.6),
    ("B115-5",  51.8,  4.9, 0.97, 48.9, 17.7,   45.9,  7.3),
    ("B115",    51.9, 11.0, 1.01, 29.4, 14.6,   45.3, 11.5),
    ("B115-20", 52.0, 19.3, 1.11, 31.8, 45.4,   46.3,  8.6),
    ("B120",    55.1, 10.8, 1.06, 30.7, 199.0,  50.9, 11.8),
]

# 3. Matilainen et al. (2025, arXiv:2509.02125), Table 5 (SN 2016cvk BB fits):
#    51 epochs (-8.6 to +106.5 d).
#    Columns: (epoch [d], L_BB [10^41 erg/s], eL_BB [10^41 erg/s], T_BB [K], R_BB [10^14 cm])
SN2016CVK_TABLE5 = [
    (-8.6, 142.0, 49.8, 13200.0, 8.1),
    (-6.2, 189.0, 75.6, 13800.0, 8.5),
    (-5.2, 193.0, 73.1, 13600.0, 8.9),
    (-1.6, 198.0, 46.9, 13300.0, 9.5),
    (1.4, 148.0, 24.9, 11400.0, 11.1),
    (4.4, 130.0, 19.3, 10800.0, 11.6),
    (7.2, 108.0, 15.0, 10000.0, 12.3),
    (7.4, 107.0, 14.5, 9900.0, 12.6),
    (10.4, 86.1, 11.3, 9000.0, 13.5),
    (13.1, 72.1, 10.2, 8400.0, 14.4),
    (16.4, 58.6, 9.5, 7800.0, 15.0),
    (21.3, 45.5, 8.3, 7200.0, 15.6),
    (21.4, 44.8, 9.1, 7100.0, 15.6),
    (21.4, 44.7, 9.1, 7100.0, 15.6),
    (22.1, 43.6, 8.6, 7100.0, 15.6),
    (22.2, 43.9, 8.6, 7100.0, 15.7),
    (24.3, 40.4, 7.7, 6900.0, 15.8),
    (27.9, 34.6, 7.2, 6700.0, 15.6),
    (32.3, 28.9, 7.4, 6600.0, 14.8),
    (38.3, 22.9, 7.7, 6300.0, 14.2),
    (40.1, 21.6, 7.6, 6200.0, 14.3),
    (43.1, 19.9, 7.0, 6000.0, 14.5),
    (45.2, 19.1, 7.0, 5800.0, 15.2),
    (46.3, 18.0, 7.1, 5800.0, 14.9),
    (46.9, 17.6, 6.9, 5800.0, 14.7),
    (52.0, 16.9, 6.0, 5600.0, 15.4),
    (53.0, 17.4, 6.2, 5600.0, 15.6),
    (55.0, 15.9, 5.2, 5600.0, 14.9),
    (55.3, 15.6, 4.9, 5600.0, 14.8),
    (55.3, 15.6, 4.9, 5600.0, 14.8),
    (58.6, 15.0, 4.6, 5600.0, 14.4),
    (61.3, 13.5, 3.8, 5700.0, 13.6),
    (61.3, 13.5, 3.8, 5700.0, 13.6),
    (62.0, 13.2, 3.8, 5700.0, 13.4),
    (62.0, 13.2, 3.7, 5700.0, 13.4),
    (64.6, 12.1, 3.5, 5700.0, 12.6),
    (67.3, 10.7, 2.8, 5800.0, 11.7),
    (67.3, 10.7, 2.8, 5800.0, 11.7),
    (69.6, 9.3, 2.3, 5800.0, 11.0),
    (74.9, 6.5, 1.5, 5500.0, 9.8),
    (74.9, 6.5, 1.5, 5500.0, 9.8),
    (78.9, 4.8, 1.2, 5400.0, 9.1),
    (81.9, 4.4, 1.1, 5400.0, 8.5),
    (85.2, 4.0, 1.1, 5300.0, 8.3),
    (89.6, 3.4, 1.1, 5100.0, 8.4),
    (89.6, 3.4, 1.1, 5100.0, 8.4),
    (90.9, 3.5, 1.1, 5200.0, 8.2),
    (97.2, 3.2, 1.0, 5100.0, 8.1),
    (99.2, 3.0, 1.0, 5200.0, 7.8),
    (102.5, 3.0, 1.0, 5100.0, 7.8),
    (106.5, 2.8, 1.0, 5200.0, 7.4),
]

# 4. Pessi et al. (2022, arXiv:2110.09546), Table tab:r-crts (SN 2011fh Event A + peak):
#    24 epochs (2011 Feb 11 to 2011 Sep 05; JD 2455603.59 to 2455810.22).
SN2011FH_EVENT_A_PK = [
    (2455603.5911, 17.636, 0.146),
    (2455617.25406, 17.216, 0.061),
    (2455617.4946, 17.549, 0.102),
    (2455665.05019, 17.037, 0.054),
    (2455676.10863, 17.176, 0.063),
    (2455677.4096, 17.271, 0.098),
    (2455691.0465, 16.845, 0.052),
    (2455708.02969, 16.936, 0.053),
    (2455715.3151, 16.716, 0.075),
    (2455716.22604, 16.883, 0.072),
    (2455728.86432, 16.855, 0.089),
    (2455734.03201, 16.671, 0.073),
    (2455739.96366, 16.694, 0.045),
    (2455741.29443, 16.799, 0.067),
    (2455742.91587, 16.861, 0.057),
    (2455742.91587, 16.837, 0.058),
    (2455759.84951, 16.614, 0.048),
    (2455770.90473, 16.264, 0.036),
    (2455776.20691, 16.342, 0.068),
    (2455782.84013, 15.726, 0.037),
    (2455798.24181, 14.942, 0.028),
    (2455799.24933, 14.962, 0.029),
    (2455809.21792, 15.362, 0.031),
    (2455810.22498, 15.321, 0.033),
]

# 5. Quantitative gas-phase oxygen abundances 12+log10(O/H) across 11 well-studied
#    SN 2009ip-like sites (10 spectroscopic emission-line measurements + 1 BCDG global
#    estimate for LSQ13zm; verified verbatim from primary TeX).
#    Solar benchmark: 12+log10(O/H)_sun = 8.69 (Asplund+09/21); single-star PPI ceiling
#    Z_sun/3 = 0.333 -> 8.213 dex (8.283 dex on Caffau+11 8.76 solar scale).
#    Columns: (event, oh_low, oh_high, oh_rep, firm_above_z3, oh_te_anchored, calibrator_note, arxiv_id)
LOCAL_METALLICITY_TABLE = [
    ("SN 2009ip",  8.20,  8.60,  8.40,  False, 8.338, "PP04 N2 gradient (0.32-0.81 Zsun on 8.69; Margutti+14 quote 0.4-0.9)", "1306.0038"),
    ("SN 2011fh",  8.36,  8.42,  8.39,  True,  8.310, "D16 nearest H II (0.50 Zsun)",                                         "2110.09546"),
    ("LSQ13zm",    7.93,  8.21,  8.07,  False, 8.070, "BCDG global L-Z / Izotov+15 (0.17-0.33 Zsun)",                         "1604.00013"),
    ("SN 2015bh",  8.46,  8.52,  8.46,  True,  8.460, "M13 N2 adjacent SF (0.59 Zsun)",                                       "1606.09025"),
    ("SN 2016bdu", 8.250, 8.429, 8.316, False, 8.316, "IFS M13 N2 8.43(0.26)/O3N2 8.32(0.11)/D16 8.25 (0.36-0.55)",         "2306.09647"),
    ("SN 2016cvk", 8.456, 8.603, 8.529, True,  8.456, "IFS M13 N2 8.53/O3N2 8.46/D16 8.60 (0.58-0.82 Zsun)",                "2306.09647"),
    ("SN 2016jbu", 8.66,  8.66,  8.66,  True,  8.560, "MUSE D16 median (0.93 Zsun)",                                          "2102.09576"),
    ("SN 2019zrk", 8.45,  8.49,  8.47,  True,  8.470, "M13 O3N2 two SDSS host regions (0.58-0.63 Zsun)",                     "2206.06497"),
    ("SN 2021foa", 8.59,  8.66,  8.625, True,  8.590, "M13 N2 8.59 / D16 8.66 adj. H II (0.79-0.93 Zsun)",                  "2206.00625"),
    ("SN 2021qqp", 8.27,  8.45,  8.36,  True,  8.360, "M08 [OIII]/[OII] log(Z/Zsun)=-0.33+/-0.09 (0.47 Zsun; C17 8.28-8.43)","2305.11168"),
    ("SN 2023ldh", 8.45,  8.51,  8.48,  True,  8.480, "M13 O3N2 adj. H II (0.62 Zsun)",                                       "2503.23123"),
]


# ==============================================================================
# RADIATIVE & EXTINCTION UTILITIES
# ==============================================================================
def planck_B_lambda(lam_cm, T):
    """Planck function B_lambda [erg s^-1 cm^-2 sr^-1 cm^-1]."""
    x = np.clip(H_P * C_L / (lam_cm * K_B * T), 1e-12, 700.0)
    return (2.0 * H_P * C_L**2 / lam_cm**5) / np.expm1(x)


def ccm89_Al_Av(lam_um, Rv=3.1):
    """Cardelli, Clayton & Mathis (1989) extinction law A(lam)/A_V."""
    x = 1.0 / lam_um
    if x < 1.1:
        a = 0.574 * x**1.61
        b = -0.527 * x**1.61
    elif x < 3.3:
        y = x - 1.82
        a = (1.0 + 0.17699*y - 0.50447*y**2 - 0.02427*y**3 + 0.72085*y**4
             + 0.01979*y**5 - 0.77530*y**6 + 0.32999*y**7)
        b = (1.41338*y + 2.28305*y**2 + 1.07233*y**3 - 5.38434*y**4
             - 0.62251*y**5 + 5.30260*y**6 - 2.09002*y**7)
    else:
        Fa = -0.04473*(x - 5.9)**2 - 0.009779*(x - 5.9)**3 if x >= 5.9 else 0.0
        Fb = 0.2130*(x - 5.9)**2 + 0.1207*(x - 5.9)**3 if x >= 5.9 else 0.0
        a = 1.752 - 0.316*x - 0.104/((x - 4.67)**2 + 0.341) + Fa
        b = -3.090 + 1.825*x + 1.206/((x - 4.62)**2 + 0.263) + Fb
    return a + b / Rv


# HST WFC3/UVIS & IR pivot wavelengths (A) and standard AB - Vega offsets (STScI WFC3 Handbook)
HST_PIVOT_AB_VEGA = {
    "F275W": (2709.7, +1.500),
    "F336W": (3354.7, +1.180),
    "F555W": (5308.4, -0.020),
    "F606W": (5887.0, +0.090),
    "F657N": (6566.6, +0.350),
    "F814W": (8029.5, +0.424),
    "F160W": (15369.0, +1.251),
}

HST_WFC3_VEGA0 = {}
for _flt, (_lamA, _ab_m_v) in HST_PIVOT_AB_VEGA.items():
    _flam_ab0 = 3.63078e-20 * C_L / ((_lamA * 1e-8)**2) * 1e-8
    HST_WFC3_VEGA0[_flt] = (_lamA, _flam_ab0 * 10.0**(-0.4 * _ab_m_v))


def modbb_nuFnu_fraction(nu_hz, T, beta):
    """Dimensionless ratio nu * F_nu / F_bol_IR for Q_abs(nu) ~ nu^beta."""
    norm = gamma(4.0 + beta) * zeta(4.0 + beta)
    x = H_P * nu_hz / (K_B * T)
    if x > 700.0:
        return 0.0
    return (x**(4.0 + beta) / np.expm1(x)) / norm


# ==============================================================================
# MODULE 1: SN 2009ip — SMITH+22 vs PESSI+23, SPITZER+HST DUST, HOT-CORE BOUNDS
# ==============================================================================
def verify_module1_sn2009ip():
    print("=" * 84)
    print("MODULE 1: SN 2009ip — SMITH+22 vs PESSI+23, SPITZER+HST DUST, HOT-CORE BOUNDS")
    print("=" * 84)

    # Calibration check against Smith+22 (2205.02896, Sec. 3.3):
    # F657N = 21.08 Vega mag -> 6.9e-18 erg s^-1 cm^-2 A^-1
    f657_calc = HST_WFC3_VEGA0["F657N"][1] * 10.0**(-0.4 * 21.08)
    rel_cal_err = abs(f657_calc - 6.9e-18) / 6.9e-18
    assert rel_cal_err < 0.025, f"F657N calibration mismatch: {f657_calc}"
    print(f"[Calib] WFC3 F657N=21.08 -> {f657_calc:.2e} erg/s/cm^2/A (Smith+22: 6.9e-18, diff={100*rel_cal_err:.1f}%)")

    # 1A. Smith+22 vs Pessi+23 distance-modulus & Halpha luminosity reconciliation
    D_s22 = 20.4  # Mpc (Smith+22: mu = 31.55)
    D_p23 = 25.5  # Mpc (Pessi+23 Fig. B.1 caption; text Sec. 2 states mu ~ 32.0)
    mu_s22 = 5.0 * np.log10(D_s22 * 1e6) - 5.0
    mu_p23 = 5.0 * np.log10(D_p23 * 1e6) - 5.0

    dm_r_p23 = 22.93 - (-8.66)  # 31.59
    dm_g_p23 = 23.46 - (-8.15)  # 31.61
    dm_i_p23 = 23.59 - (-8.12)  # 31.71
    Av_p23 = 0.054
    Ag_p23 = Av_p23 * ccm89_Al_Av(0.477)
    Ar_p23 = Av_p23 * ccm89_Al_Av(0.623)
    assert abs(dm_r_p23 - (31.55 + Ar_p23)) < 0.015
    assert abs(dm_g_p23 - (31.55 + Ag_p23)) < 0.015

    F_Ha_s22 = 7.5e-16  # erg s^-1 cm^-2 (Smith+22 Sec. 3.3, Dec 2021)
    L_Ha_s22_pub = 8800.0 * L_SUN             # 3.369e37 erg/s
    L_Ha_s22_flux = 4.0 * np.pi * (D_s22 * MPC_CM)**2 * F_Ha_s22  # 3.735e37 erg/s
    L_Ha_p23 = 8.0e37                         # erg/s (Pessi+23 Sec. 3.2, Sep 2021)
    F_Ha_p23_at255 = L_Ha_p23 / (4.0 * np.pi * (D_p23 * MPC_CM)**2)  # 1.028e-15 erg/s/cm^2
    dist_ratio = (D_p23 / D_s22)**2           # 1.5625
    fade_95d = 10.0**(0.4 * 0.00092 * 95.0)   # 1.0838 (Sep 10 -> Dec 14 in F657N)
    flux_ratio_at255 = F_Ha_p23_at255 / F_Ha_s22                     # 1.3709
    resid_cal_ratio = flux_ratio_at255 / fade_95d                    # 1.2649 (0.255 mag)
    # Consistent AB-to-AB check: convert Dec 2021 HST continuum (7.5e-19 erg/s/cm^2/A) +
    # Halpha (7.5e-16 erg/s/cm^2) over PS1 r-band effective width (1398 A, pivot 6176 A)
    # to synthetic r_AB, and compare with WFC3 F606W_AB = 23.26 + 0.090 = 23.35 AB
    f606_s22_ab = 23.26 + HST_PIVOT_AB_VEGA["F606W"][1]              # 23.350 AB
    flam_r_hst = (7.5e-19 * 1398.0 + F_Ha_s22) / 1398.0              # 1.286e-18 erg/s/cm^2/A
    fnu_r_hst = flam_r_hst * (6176e-8)**2 / (C_L * 1e-8)
    r_ab_hst_dec = -2.5 * math.log10(fnu_r_hst / 3.63078e-20)        # 23.365 AB
    r_ab_hst_sep = r_ab_hst_dec - 0.00068 * 95.0                     # 23.300 AB (epoch-matched)
    phot_ratio_ab_dec = 10.0**(0.4 * (r_ab_hst_dec - 22.93))         # 1.493
    phot_ratio_ab_sep = 10.0**(0.4 * (r_ab_hst_sep - 22.93))         # 1.407
    obs_ratio_pub = L_Ha_p23 / L_Ha_s22_pub   # 2.375
    obs_ratio_flux = L_Ha_p23 / L_Ha_s22_flux # 2.142
    assert abs(dist_ratio * fade_95d * resid_cal_ratio - obs_ratio_flux) < 1e-9
    assert abs(r_ab_hst_dec - 23.365) < 0.01

    print(f"[1A] Smith+22 mu={mu_s22:.3f} (20.4 Mpc) vs Pessi+23 text mu~32.0 / Fig B.1 25.5 Mpc (mu={mu_p23:.3f})")
    print(f"     Pessi+23 internal check: r-M_r={dm_r_p23:.2f}, g-M_g={dm_g_p23:.2f}, i-M_i={dm_i_p23:.2f} (matches mu=31.55+A_lam)")
    print(f"     L_Ha(Pessi+23)/L_Ha(Smith+22) = {obs_ratio_pub:.2f} (pub) / {obs_ratio_flux:.2f} (from 4pi D^2 F_Ha={L_Ha_s22_flux:.3e})")
    print(f"     AB-consistent decomposition: (25.5/20.4)^2={dist_ratio:.3f} x (95d Ha fade)={fade_95d:.3f} x (ground/HST cal)={resid_cal_ratio:.3f} = {obs_ratio_flux:.3f}")
    print(f"     HST Dec 2021 F606W_AB={f606_s22_ab:.2f}, synthetic r_AB={r_ab_hst_dec:.2f} ({r_ab_hst_sep:.2f} epoch-matched to Sep 10 vs Pessi+23 r_AB=22.93 +/- 0.08 -> {phot_ratio_ab_sep:.2f}x / {phot_ratio_ab_dec:.2f}x)")

    # 1B. Selective dust reddening limit from 2015-2021 HST F555W - F814W constancy
    vi_15 = 22.49 - 22.26; evi_15 = math.hypot(0.01, 0.01)
    vi_19 = 23.34 - 22.97; evi_19 = math.hypot(0.02, 0.02)
    vi_21 = 23.73 - 23.47; evi_21 = math.hypot(0.02, 0.04)
    dvi = vi_21 - vi_15
    edvi = math.hypot(evi_15, evi_21)
    dm555 = 23.73 - 22.49
    dm606_prog = 23.26 - 22.09

    r555_31 = ccm89_Al_Av(0.53084, 3.1); r814_31 = ccm89_Al_Av(0.80295, 3.1)
    evi_a555_31 = (r555_31 - r814_31) / r555_31
    dA555_3sig_31 = (dvi + 3.0 * edvi) / evi_a555_31

    r555_50 = ccm89_Al_Av(0.53084, 5.0); r814_50 = ccm89_Al_Av(0.80295, 5.0)
    evi_a555_50 = (r555_50 - r814_50) / r555_50
    dA555_3sig_50 = (dvi + 3.0 * edvi) / evi_a555_50

    sig_excl_31 = (dm555 * evi_a555_31 - dvi) / edvi
    sig_excl_50 = (dm555 * evi_a555_50 - dvi) / edvi
    assert dA555_3sig_31 < 0.41 and sig_excl_31 > 10.0
    print(f"[1B] HST (F555W-F814W): 2015={vi_15:.2f}+/-{evi_15:.3f}, 2019={vi_19:.2f}+/-{evi_19:.3f}, 2021={vi_21:.2f}+/-{evi_21:.3f}")
    print(f"     Delta(V-I)={dvi:+.3f}+/-{edvi:.3f} during Delta(F555W)=+{dm555:.2f} mag (Delta F606W vs 1999 = +{dm606_prog:.2f} mag)")
    print(f"     3sig limit Delta A_555 < {dA555_3sig_31:.2f} mag (R_V=3.1, excl at {sig_excl_31:.1f}sig) | < {dA555_3sig_50:.2f} mag (R_V=5.0, excl at {sig_excl_50:.1f}sig)")

    # 1C. Spitzer 2019 (Szalai+21, 2106.12427 Table 2: MJD 58529, +2336 d post-2012b)
    F36_lim = 3.0e-6 * 1e-23
    F45_lim = 5.0e-6 * 1e-23
    nu36 = C_L / 3.550e-4
    nu45 = C_L / 4.493e-4
    D_cm = D_s22 * MPC_CM
    nuLnu_36_lim = 4.0 * np.pi * D_cm**2 * nu36 * F36_lim
    nuLnu_45_lim = 4.0 * np.pi * D_cm**2 * nu45 * F45_lim

    L_prog = 10.0**5.85 * L_SUN  # 7.08e5 Lsun
    M606_99 = 22.09 - 31.55 - 0.059 * ccm89_Al_Av(0.5887)
    L_prog_bc0 = 0.9 * 10.0**((4.74 - M606_99) / 2.5) * L_SUN
    ratio_Lprog_45 = L_prog / nuLnu_45_lim
    ratio_bc0_45 = L_prog_bc0 / nuLnu_45_lim
    assert ratio_Lprog_45 > 16.0 and ratio_bc0_45 > 10.0

    t_spit = 2336.0 * DAY_S
    R_550 = 550e5 * t_spit
    tau_dilution_15_21 = (3417.0 / 1023.0)**2        # 11.16x from 2012a onset
    tau_dilution_15_21_12b = (3367.0 / 973.0)**2     # 11.97x from 2012b onset

    print(f"[1C] Spitzer 2019 (+2336 d, Szalai+21): nuLnu(3.6um)<{nuLnu_36_lim/L_SUN:.2e} Lsun, nuLnu(4.5um)<{nuLnu_45_lim/L_SUN:.2e} Lsun")
    print(f"     Distance-independent L_prog/nuLnu(4.5um) > {ratio_Lprog_45:.1f} (fiducial 7.08e5 Lsun) | > {ratio_bc0_45:.1f} (BC=0 floor after 10% cluster corr: {L_prog_bc0/L_SUN:.2e} Lsun)")
    print(f"     Kinematics at +2336 d: R(550 km/s)={R_550:.2e} cm; 2015->2021 R^2 dilution = {tau_dilution_15_21:.2f}x (2012a) / {tau_dilution_15_21_12b:.2f}x (2012b)")

    dust_results = {}
    for tag, L_star, f_abs in [
        ("fid_thick", L_prog, 1.0),
        ("fid_mindim", L_prog, 1.0 - 10.0**(-0.4 * dm606_prog)),
        ("bc0_mindim", L_prog_bc0, 1.0 - 10.0**(-0.4 * dm606_prog)),
    ]:
        L_IR = L_star * f_abs
        tau_min = 3.0 if f_abs > 0.99 else -math.log(1.0 - f_abs)
        for beta, bname in [(0.0, "grey_bb"), (1.0, "carb"), (2.0, "sil")]:
            def f_ex(T):
                r36 = (L_IR * modbb_nuFnu_fraction(nu36, T, beta)) / nuLnu_36_lim
                r45 = (L_IR * modbb_nuFnu_fraction(nu45, T, beta)) / nuLnu_45_lim
                return max(r36, r45) - 1.0
            Tmax = brentq(f_ex, 50.0, 900.0)
            # R_thin: grey-grain radiative-equilibrium lower bound (small grains with Q_UV>Q_IR lie even farther out)
            # R_thick: blackbody surface-area lower bound sqrt(L_IR / (4 pi sigma T^4)) (exact for beta=0 thick shell;
            #          strict lower bound for beta>0 where Q_IR <= 1 requires even larger emitting area)
            R_thin = math.sqrt(L_star / (16.0 * math.pi * SIGMA_SB * Tmax**4))
            R_thick = math.sqrt(L_IR / (4.0 * math.pi * SIGMA_SB * Tmax**4))
            Md_1um_thin = 4.0 * math.pi * R_thin**2 * tau_min / 3000.0 / M_SUN
            Md_1um_thick = 4.0 * math.pi * R_thick**2 * tau_min / 3000.0 / M_SUN
            Md_5um_thick = 4.0 * math.pi * R_thick**2 * tau_min / 600.0 / M_SUN
            dust_results[(tag, bname)] = (Tmax, R_thin, R_thick, Md_1um_thin, Md_1um_thick, Md_5um_thick)
            print(f"     {tag:10s} | {bname:7s}: T_max={Tmax:5.1f} K, R_thin>={R_thin:.2e}, R_BB>={R_thick:.2e} cm, M_d(1um)>={Md_1um_thin:.2e}..{Md_1um_thick:.2e} Msun (5um BB: {Md_5um_thick:.2e})")

    assert 310.0 < dust_results[("fid_thick", "grey_bb")][0] < 316.0
    assert dust_results[("fid_thick", "grey_bb")][2] > R_550

    print("     JWST/MIRI flux predictions (L_IR=7.08e5 Lsun, beta=0, D=20.4 Mpc):")
    for T in [150.0, 200.0, 250.0, 313.4]:
        flx = {}
        for lam in [4.493, 10.0, 15.0, 21.0]:
            nu = C_L / (lam * 1e-4)
            flx[lam] = (L_prog / (4.0 * math.pi * D_cm**2)) * modbb_nuFnu_fraction(nu, T, 0.0) / nu / 1e-29
        R_tk = math.sqrt(L_prog / (4.0 * math.pi * SIGMA_SB * T**4))
        Md_tk = 4.0 * math.pi * R_tk**2 * 3.0 / 3000.0 / M_SUN
        print(f"       T={T:5.1f} K (R_thick={R_tk:.2e} cm, M_d[1um]={Md_tk:.2e} Msun): 4.5um={flx[4.493]:5.1f}, 10um={flx[10.0]:5.1f}, 15um={flx[15.0]:5.1f}, 21um={flx[21.0]:5.1f} uJy")
        assert flx[15.0] > 115.0 and flx[21.0] > 165.0

    # 1D. Hot bare-core / WR survivor AND Woosley (2017) dormant contracting He-core bounds
    Av_09 = 3.1 * 0.019
    flam_21 = {}
    for flt, mag in [("F275W", 21.92), ("F555W", 23.73), ("F814W", 23.47)]:
        lamA, f0 = HST_WFC3_VEGA0[flt]
        A_f = Av_09 * ccm89_Al_Av(lamA * 1e-4)
        flam_21[flt] = f0 * 10.0**(-0.4 * (mag - A_f))

    def L_max_at_T(T):
        lims = []
        for flt in ["F275W", "F555W", "F814W"]:
            lam_cm = HST_WFC3_VEGA0[flt][0] * 1e-8
            flam_per_L = (math.pi * planck_B_lambda(lam_cm, T) * 1e-8) / (4.0 * math.pi * D_cm**2 * SIGMA_SB * T**4)
            lims.append(flam_21[flt] / flam_per_L)
        return min(lims)

    T_cut_prog = brentq(lambda T: L_max_at_T(T) - L_prog, 10e3, 60e3)
    L_dorm_ppisn = 1.0e40  # Woosley (2017) Sec. 4.3 & Sec. 11 dormant contracting He core (~2.61e6 Lsun)
    T_cut_dorm = brentq(lambda T: L_max_at_T(T) - L_dorm_ppisn, 20e3, 100e3)
    assert 27.5e3 < T_cut_prog < 29.0e3
    assert 50.0e3 < T_cut_dorm < 53.0e3
    print(f"[1D] Hot-star photometric cutoffs against 2021 HST (F275W=21.92, F555W=23.73, F814W=23.47):")
    print(f"     L_prog=10^5.85 Lsun       -> T_eff <= {T_cut_prog/1e3:.2f} kK excluded")
    print(f"     Dormant PPISN 10^40 erg/s -> T_eff <= {T_cut_dorm/1e3:.2f} kK excluded (hotter 70-150 kK cores hide below F275W=21.92)")

    nu_H = 13.5984 * EV_ERG / H_P
    nu_He2 = 54.4178 * EV_ERG / H_P
    A275 = Av_09 * ccm89_Al_Av(HST_WFC3_VEGA0["F275W"][0] * 1e-4)
    lam275_cm = HST_WFC3_VEGA0["F275W"][0] * 1e-8

    def bb_ion_props(T, L_star):
        flam275 = L_star * (math.pi * planck_B_lambda(lam275_cm, T) * 1e-8) / (4.0 * math.pi * D_cm**2 * SIGMA_SB * T**4)
        m275 = -2.5 * math.log10(flam275 / HST_WFC3_VEGA0["F275W"][1]) + A275
        xH = H_P * nu_H / (K_B * T)
        xHe = H_P * nu_He2 / (K_B * T)
        IH, _ = quad(lambda x: x**2 / np.expm1(x), xH, min(700.0, max(xH + 60.0, 100.0)))
        IHe, _ = quad(lambda x: x**2 / np.expm1(x), xHe, min(700.0, max(xHe + 60.0, 100.0))) if xHe < 650.0 else (0.0, 0.0)
        pref = (2.0 * math.pi * (K_B * T)**3 / (C_L**2 * H_P**3)) / (SIGMA_SB * T**4)
        Q0 = pref * IH * L_star
        QHe = pref * IHe * L_star
        return m275, Q0, 1.37e-12 * Q0, QHe, 9.1e-13 * QHe

    for T_kK in [10, 20, 28, 40, 50, 70, 100, 150]:
        T = T_kK * 1e3
        L_lim = L_max_at_T(T)
        m275_p, Q0_p, LHa_p, QHe_p, L4686_p = bb_ion_props(T, L_prog)
        fcov_p = L_Ha_s22_flux / LHa_p if LHa_p > 0 else float("inf")
        fcov_str = f", f_cov<={fcov_p:.2f}" if T_kK >= 70 else ""
        print(f"     L_prog | T={T_kK:3d} kK: log(L_max/Lsun)={math.log10(L_lim/L_SUN):4.2f}, m275={m275_p:5.2f}, Q0={Q0_p:.2e} (L_Ha={LHa_p:.2e}{fcov_str}), Q(He+)={QHe_p:.2e} (L_4686={L4686_p:.2e})")

    for T_kK in [40, 50, 70, 100, 150]:
        m275_d, Q0_d, LHa_d, QHe_d, L4686_d = bb_ion_props(T_kK * 1e3, L_dorm_ppisn)
        fcov_max = L_Ha_s22_flux / LHa_d
        print(f"     Dormant 1e40 | T={T_kK:3d} kK: m275={m275_d:5.2f}, Q0={Q0_d:.2e} (L_Ha={LHa_d:.2e} -> f_cov<={fcov_max:.2f}), Q(He+)={QHe_d:.2e} (L_4686={L4686_d:.2e})")
        if T_kK >= 70:
            assert m275_d > 21.92 and fcov_max < 0.20

    f657_drop = 10.0**(0.4 * (21.08 - 18.87))
    assert abs(f657_drop - 7.656) < 0.05
    print(f"     Observed 2015->2021 F657N flux drop = {f657_drop:.2f}x (disfavors steady stellar photoionization as dominant Halpha driver)")


# ==============================================================================
# MODULE 2: MOVING-WIND SNOWPLOW AUDIT OF MORIYA (2015) — HONEST KINEMATICS
# ==============================================================================
def verify_module2_moriya():
    print("\n" + "=" * 84)
    print("MODULE 2: MOVING-WIND SNOWPLOW AUDIT OF MORIYA (2015) (CO-MOVING 2012a SHELL)")
    print("=" * 84)

    M_sh = 0.22 * M_SUN
    E_rad_B = 2.0e49
    Mdot_s = 0.1 * M_SUN / YR_S
    v_w = 550e5
    eps = 0.3
    D_w = Mdot_s / v_w
    L1_obs = 1.15e51

    # 2A. Minor arithmetic checks on Moriya (2015) Table 1 and Eq. (9)-(10)
    M_ex_t1 = 0.011 * M_SUN
    E_ex_t1 = 2.1e49
    E_m_t1 = 1.0e48
    for m_row, e_row, v_pub in [(0.011, 2.1e49, 0.98e4), (0.0025, 2.02e49, 2.0e4), (0.00053, 2.005e49, 4.3e4)]:
        v_no2 = math.sqrt(e_row / (m_row * M_SUN)) / 1e5
        assert abs(v_no2 - v_pub) / v_pub < 0.02
    v_ex_t1_true = math.sqrt(2.0 * E_ex_t1 / M_ex_t1)
    v_ex_t1_no2 = math.sqrt(E_ex_t1 / M_ex_t1)

    # Exact root of Moriya Eq. (eqMex) for Mdot_s = 0.1 Msun/yr, L1 = 1.15e51, eps = 0.3
    term_eq = M_sh**2 + (2.0**(13.0 / 3.0)) * (eps**(-4.0 / 3.0)) * (L1_obs**(4.0 / 3.0)) * (D_w**(2.0 / 3.0)) * M_sh / E_rad_B
    M_ex_eq = -0.5 * M_sh + 0.5 * math.sqrt(term_eq)
    E_ex_eq = E_rad_B * (M_ex_eq + M_sh) / M_sh
    E_m_eq = (M_ex_eq / (M_ex_eq + M_sh)) * E_ex_eq
    v_ex_eq = math.sqrt(2.0 * E_ex_eq / M_ex_eq)
    assert abs(M_ex_eq / M_SUN - 0.01667) < 0.0002
    print(f"[2A] Moriya (2015) Table 1 checks:")
    print(f"     Table 1 v_ex slip: sqrt(2 E_ex/M_ex)={v_ex_t1_true/1e5:.0f} km/s vs printed sqrt(E_ex/M_ex)={v_ex_t1_no2/1e5:.0f} km/s")
    print(f"     Exact Eq.(eqMex) root: M_ex={M_ex_eq/M_SUN:.4f} Msun (Table 1: 0.011), E_ex={E_ex_eq:.3e} erg (Table 1: 2.1e49), E_m={E_m_eq:.3e} erg, v_ex={v_ex_eq/1e5:.0f} km/s")

    # 2B. Moving-wind ODE vs closed-form solution for CO-MOVING 2012a inner shell (v_sh0 = v_w = 550 km/s)
    #     Galilean invariance in the wind rest frame:
    #     dM/dt = D_w u, M du/dt = -D_w u^2  =>  u(t) = u0 (1 + 2 D_w u0 t / M_m)^(-1/2),
    #     where u0 = v_m - v_w = (M_ex / M_m) * (v_ex - v_w) = v0 * (1 - v_w / v_ex).
    def check_comoving_case(label, M_ex_c, E_ex_c, E_m_c):
        M_m_c = M_ex_c + M_sh
        v_ex_c = math.sqrt(2.0 * E_ex_c / M_ex_c)
        v0_m = math.sqrt(2.0 * E_m_c / M_m_c)
        u0_co = (M_ex_c / M_m_c) * (v_ex_c - v_w)
        t_dec_m = M_m_c / (2.0 * D_w * v0_m)
        t_dec_co = M_m_c / (2.0 * D_w * u0_co)

        def rhs(t, y):
            M, u = y
            return [D_w * u, -(D_w / M) * u**2]

        sol = solve_ivp(rhs, [0.0, 3500.0 * DAY_S], [M_m_c, u0_co], rtol=1e-12, atol=1e-12, dense_output=True)
        print(f"[2B] Co-moving 2012a inner shell (v_sh0 = v_w = 550 km/s) — {label}:")
        print(f"     v0(Eq.4)={v0_m/1e5:.1f} km/s, u0={u0_co/1e5:.1f} km/s (u0/v0={u0_co/v0_m:.4f}), v_m(t=0)={(v_w+u0_co)/1e5:.1f} km/s")
        diffs_pct = {}
        for td in [0.0, 200.0, 750.0, 3274.0]:
            M_num, u_num = sol.sol(td * DAY_S)
            u_ana = u0_co / math.sqrt(1.0 + td * DAY_S / t_dec_co)
            M_ana = M_m_c * u0_co / u_ana
            assert abs(u_num - u_ana) / u_ana < 1e-8 and abs(M_num - M_ana) / M_ana < 1e-8
            L_co = 0.5 * eps * D_w * u_ana**3
            L_mo = 0.5 * eps * D_w * (v0_m / math.sqrt(1.0 + td * DAY_S / t_dec_m))**3
            pct_below = 100.0 * (1.0 - L_co / L_mo)
            diffs_pct[td] = pct_below
            v_sh_lab = (v_w + u_ana) / 1e5
            print(f"     t={td:4.0f} d: L_co={L_co:.3e} vs L_Eq4={L_mo:.3e} ({pct_below:5.2f}% below Eq.4, ODE<1e-8) | v_sh={v_sh_lab:.1f} km/s")
        return diffs_pct

    pct_t1 = check_comoving_case("Moriya Table 1 (0.011 Msun, 2.1e49 erg)", M_ex_t1, E_ex_t1, E_m_t1)
    pct_eq = check_comoving_case("Exact Eq.(eqMex) (0.0167 Msun, 2.15e49 erg)", M_ex_eq, E_ex_eq, E_m_eq)
    assert 6.0 < pct_t1[3274.0] < 7.0 and 11.0 < pct_t1[0.0] < 12.0
    assert 7.0 < pct_eq[3274.0] < 8.5 and 13.0 < pct_eq[0.0] < 14.5

    # 2C. Self-consistent moving-wind re-solutions (asymptotic prefactor 2^(-5/2) for P_rel = M_m u0)
    #     L(t -> inf) = (eps/2) D_w u0^3 (2 D_w u0 / M_m)^(-3/2) t^(-3/2) = 2^(-5/2) eps D_w^(-1/2) P_rel^(3/2) t^(-3/2).
    P_rel_req = (L1_obs / (2.0**(-2.5) * eps * D_w**(-0.5)))**(2.0 / 3.0)
    L1_chk = (2.0**(-2.5)) * eps * (D_w**(-0.5)) * (P_rel_req**1.5)
    assert abs(L1_chk / L1_obs - 1.0) < 1e-12

    # Direct numerical ODE verification of convergence to analytical asymptote L1_obs * t^(-3/2) at t = 1e6 d
    def rhs_asy(t, y):
        M, u = y
        return [D_w * u, -(D_w / M) * u**2]
    M_m_asy = M_ex_eq + M_sh
    u0_asy = P_rel_req / M_m_asy
    t_dec_asy = M_m_asy / (2.0 * D_w * u0_asy)
    t_asy = 1.0e6 * DAY_S
    sol_asy = solve_ivp(rhs_asy, [0.0, t_asy], [M_m_asy, u0_asy], rtol=1e-12, atol=1e-12)
    u_asy_num = sol_asy.y[1, -1]
    L_asy_num = 0.5 * eps * D_w * u_asy_num**3
    L_asy_ana = L1_obs * t_asy**(-1.5)
    L_exact_ana = L_asy_ana * (1.0 + t_dec_asy / t_asy)**(-1.5)
    assert abs(L_asy_num / L_exact_ana - 1.0) < 1e-10
    assert abs(L_asy_num / L_asy_ana - 1.0) < 5e-4
    print(f"[2C] Self-consistent moving-wind re-solutions (P_rel = {P_rel_req:.3e} g cm/s, 2^(-5/2) prefactor):")
    print(f"     Asymptotic ODE check (t=1e6 d): L_num/L_closed={L_asy_num/L_exact_ana:.12f}, L_num/(L1*t^-1.5)={L_asy_num/L_asy_ana:.6f} (matches (1+t_dec/t)^-1.5={(1+t_dec_asy/t_asy)**(-1.5):.6f})")

    res_2c = {}
    for v_sh0_kms, f_om, eps_e in [
        (550.0, 1.00, 1.00),
        (550.0, 0.25, 1.00),
        (550.0, 0.10, 1.00),
        (550.0, 0.05, 1.00),
        (550.0, 1.00, 0.50),
        (550.0, 0.25, 0.50),
        (550.0, 0.10, 0.50),
        (550.0, 0.05, 0.50),
        (0.0,   1.00, 1.00),
        (0.0,   1.00, 0.50),
    ]:
        v_sh0 = v_sh0_kms * 1e5
        def eq_mint(m_int):
            dv = (P_rel_req + (m_int + M_sh) * (v_w - v_sh0)) / m_int
            dK = 0.5 * (m_int * M_sh / (m_int + M_sh)) * dv**2
            return eps_e * dK - E_rad_B
        m_int = brentq(eq_mint, 1e-5 * M_SUN, 50.0 * M_SUN)
        dv = (P_rel_req + (m_int + M_sh) * (v_w - v_sh0)) / m_int
        v_ex = v_sh0 + dv
        m_tot = m_int / f_om
        E_tot = 0.5 * m_tot * v_ex**2
        M_m_new = m_int + M_sh
        u0_new = P_rel_req / M_m_new
        t_dec_new = M_m_new / (2.0 * D_w * u0_new)
        v_sh_3274 = (v_w + u0_new / math.sqrt(1.0 + 3274.0 * DAY_S / t_dec_new)) / 1e5
        L_3274 = 0.5 * eps * D_w * (u0_new / math.sqrt(1.0 + 3274.0 * DAY_S / t_dec_new))**3
        res_2c[(v_sh0_kms, f_om, eps_e)] = (m_tot / M_SUN, v_ex / 1e5, E_tot, v_sh_3274, L_3274)
        print(f"     v_sh0={v_sh0_kms:3.0f}, f_Om={f_om:4.2f}, eps_e={eps_e:4.2f}: M_ex_tot={m_tot/M_SUN:6.4f} Msun, v_ex={v_ex/1e5:6.0f} km/s, E_ex_tot={E_tot:.2e} erg, v_sh(3274d)={v_sh_3274:.1f} km/s, L(3274d)={L_3274:.2e}")

    # Verify spherical refits remain 2.3-4.5e49 erg while isotropic-ejecta disk f_Omega=0.05-0.25
    # scales to 0.95-4.73e50 erg (eps_e=1.0) or 1.75-8.73e50 erg (eps_e=0.5)
    assert 2.3e49 < res_2c[(550.0, 1.00, 1.00)][2] < 2.5e49
    assert 9.3e49 < res_2c[(550.0, 0.25, 1.00)][2] < 9.6e49
    assert 4.65e50 < res_2c[(550.0, 0.05, 1.00)][2] < 4.80e50
    assert 4.3e49 < res_2c[(550.0, 1.00, 0.50)][2] < 4.5e49
    assert 1.70e50 < res_2c[(550.0, 0.25, 0.50)][2] < 1.80e50
    assert 8.65e50 < res_2c[(550.0, 0.05, 0.50)][2] < 8.85e50


# ==============================================================================
# MODULE 3: SN 2011fh — PHOTOMETRIC CONSISTENCY & BOLOMETRIC ENERGY
#           (CLUSTER-CONFOUNDED SUBTRACTION COMPLETELY WITHDRAWN)
# ==============================================================================
def verify_module3_sn2011fh():
    print("\n" + "=" * 84)
    print("MODULE 3: SN 2011fh — HST VEGA/AB, LATE M_V, & INTEGRATED RADIATED ENERGY")
    print("=" * 84)

    # 3A. 2016 HST F814W Vega vs AB offset check (Pessi+22 vs Reguitti+24)
    f814_p22_vega = 19.374
    f814_ab_pred = f814_p22_vega + HST_PIVOT_AB_VEGA["F814W"][1]  # 19.798
    assert abs(f814_ab_pred - 19.80) < 0.01
    print(f"[3A] 2016 HST F814W: Pessi+22 Vega={f814_p22_vega:.3f} + 0.424 = {f814_ab_pred:.3f} AB (Reguitti+24 reports 19.8 +/- 0.1)")

    # 3B. Late-time 2021-2023 PROMPT absolute magnitude under both Pessi+22 and Reguitti+24 distance/extinction
    #     (Reguitti+24 Sect. 3 describes template-subtracted PSF photometry on clear-filter images scaled to V
    #      and detects 1500-2000 km/s Halpha/He I at +12 yr; cluster subtraction is withdrawn. Because
    #      M_bol = M_V + BC_V with BC_V <= 0 for any stellar photosphere, a continuum source at M_V = -12.7..-12.9
    #      implies M_bol <= -12.7..-12.9: ~2.7-2.9 mag brighter than cool hypergiants near the Humphreys-Davidson
    #      limit [BC_V ~ 0, M_V ~ M_bol ~ -10] and exceeding even the bolometric magnitude of hot quiescent stars
    #      like R136a1 [M_bol ~ -12.2, whose optical M_V ~ -7.7 for BC_V ~ -4.5 is ~5 mag fainter in V].)
    mu_p22, Av_p22 = 32.43, 0.48
    mu_r24, Av_r24 = 32.59, 0.237
    for yr, V_obs, eV_obs in [(2021, 20.00, 0.16), (2023, 20.10, 0.14)]:
        MV_p22 = V_obs - mu_p22 - Av_p22
        MV_r24 = V_obs - mu_r24 - Av_r24
        assert MV_p22 < -12.7 and MV_r24 < -12.6
        print(f"[3B] PROMPT {yr} (clear->V={V_obs:.2f}+/-{eV_obs:.2f}): M_V={MV_p22:.2f} (Pessi+22) | M_V={MV_r24:.2f} (Reguitti+24; M_bol<=M_V, vs HD limit M_V~-10 and R136a1 M_bol=-12.2 / M_V~-7.7)")

    # 3C. Integrated radiated energy of SN 2011fh from Pessi+22 published tables
    arr_r = np.array(SN2011FH_EVENT_A_PK)
    u_jd = np.unique(arr_r[:, 0])
    u_r = np.array([np.mean(arr_r[arr_r[:, 0] == j, 1]) for j in u_jd])
    Ar_11fh = Av_p22 * ccm89_Al_Av(0.623)
    mA = u_jd <= 2455777.0
    M_r_A = u_r[mA] - mu_p22 - Ar_11fh
    # Solar r-band AB magnitude M_{r,sun} = 4.65 (Willmer 2018; conservative by 8.6% vs strict BC_r=0 using M_{bol,sun}=4.74)
    L_r_A = L_SUN * 10.0**((4.65 - M_r_A) / 2.5)
    L_r_A_bc0 = L_SUN * 10.0**((4.74 - M_r_A) / 2.5)
    E_11fh_A = trapezoid(L_r_A, u_jd[mA] * DAY_S)
    E_11fh_A_bc0 = trapezoid(L_r_A_bc0, u_jd[mA] * DAY_S)

    t_bb = np.array([3, 129, 187, 246, 293, 505, 570, 684, 1359], dtype=float)
    L_bb = np.array([34.08, 5.67, 2.78, 4.19, 2.84, 2.24, 1.83, 1.99, 0.65]) * 1e41
    E_11fh_B_lin = trapezoid(L_bb, t_bb * DAY_S)
    E_11fh_B_log = sum(
        ((t_bb[i+1] - t_bb[i]) * DAY_S) * (L_bb[i+1] - L_bb[i]) / math.log(L_bb[i+1] / L_bb[i])
        for i in range(len(t_bb) - 1)
    )
    E_11fh_tail = trapezoid(L_bb[1:], t_bb[1:] * DAY_S)

    t_du = np.array([570, 1113, 1143, 1300], dtype=float)
    L_du = 10.0**np.array([7.74, 7.48, 7.48, 7.40]) * L_SUN
    E_11fh_dusty = trapezoid(L_du, t_du * DAY_S)

    E_11fh_tot_min = E_11fh_A + E_11fh_B_log
    assert E_11fh_A > 9.0e48 and E_11fh_B_log > 3.7e49 and E_11fh_tot_min > 4.6e49
    print(f"[3C] SN 2011fh radiated energy: Event A (M_r,sun=4.65)={E_11fh_A:.2e} erg (strict BC_r=0: {E_11fh_A_bc0:.2e} erg); +3..+1359 d BB={E_11fh_B_log:.2e} erg (log-lin) / {E_11fh_B_lin:.2e} (lin)")
    print(f"     Well-sampled tail (+129..+1359 d)={E_11fh_tail:.2e} erg; DUSTY (+570..+1300 d)={E_11fh_dusty:.2e} erg; Combined A+B >= {E_11fh_tot_min:.2e} erg")


# ==============================================================================
# MODULE 4: PPISN GRID AUDIT (RENZO+20 & WOOSLEY 2017), CORRECTED RATE, & Z
# ==============================================================================
def verify_module4_ppisn():
    print("\n" + "=" * 84)
    print("MODULE 4: PPISN AUDIT (RENZO+20, WOOSLEY 2017, CORRECTED RATE, & 11-SITE Z)")
    print("=" * 84)

    # 4A. Renzo+20 (2002.05077) Table 2: explicit FINAL vs NON-FINAL pulse survival statistics
    by_m = defaultdict(list)
    for r in RENZO20_PULSES:
        by_m[r[0]].append(r)

    n_pulses = len(RENZO20_PULSES)
    n_models = len(by_m)
    vs = np.array([r[6] * 1000.0 for r in RENZO20_PULSES])
    v_med, v_p95, v_max = float(np.median(vs)), float(np.percentile(vs, 95)), float(vs.max())

    multi = {m: ps for m, ps in by_m.items() if len(ps) >= 2}
    n_v1_gt_v2 = sum(1 for ps in multi.values() if ps[0][6] > ps[1][6])
    frac_v1_gt_v2 = 100.0 * n_v1_gt_v2 / len(multi)

    final_pulses = [ps[-1] for ps in by_m.values()]
    max_tcc_last_d = max(10.0**p[4] * 365.25 for p in final_pulses)
    n_final_ge_1yr = sum(1 for p in final_pulses if p[4] >= 0.0)

    nonfinal_pulses = [p for ps in by_m.values() for p in ps[:-1]]
    nf_ge_1yr = [p for p in nonfinal_pulses if p[4] >= 0.0]
    nf_ge_1yr_models = {p[0] for p in nf_ge_1yr}
    nf_ge_10yr = [p for p in nonfinal_pulses if p[4] >= 1.0]
    nf_ge_10yr_models = {p[0] for p in nf_ge_10yr}
    nf_ge_100yr = [p for p in nonfinal_pulses if p[4] >= 2.0]
    nf_ge_100yr_models = {p[0] for p in nf_ge_100yr}
    nf_ge_1000yr = [p for p in nonfinal_pulses if p[4] >= 3.0]
    nf_ge_1000yr_models = {p[0] for p in nf_ge_1000yr}
    max_tcc_nonfinal_yr = max(10.0**p[4] for p in nonfinal_pulses)

    coll_pairs = []
    for m, ps in sorted(multi.items()):
        for i in range(len(ps) - 1):
            if ps[i+1][6] > ps[i][6]:
                m1, m2 = ps[i][3], ps[i+1][3]
                v1, v2 = ps[i][6] * 1000.0, ps[i+1][6] * 1000.0
                e_coll = 0.5 * (m1 * m2 / (m1 + m2)) * M_SUN * ((v2 - v1) * 1e5)**2 if (m1 + m2) > 0 else 0.0
                tcc_after_d = 10.0**ps[i+1][4] * 365.25
                dt_sep_d = (10.0**ps[i][4] - 10.0**ps[i+1][4]) * 365.25
                is_final = (i + 1 == len(ps) - 1)
                coll_pairs.append((m, i+1, i+2, v1, v2, m1, m2, e_coll, tcc_after_d, dt_sep_d, is_final))

    max_v_coll = max(c[4] for c in coll_pairs)
    coll_lt10yr = [c for c in coll_pairs if c[9] < 10.0 * 365.25]
    max_e_coll_lt10yr = max(c[7] for c in coll_lt10yr)
    max_tcc_coll_d = max(c[8] for c in coll_pairs)
    n_coll_final = sum(1 for c in coll_pairs if c[10])

    assert n_pulses == 200 and n_models == 112
    assert v_max == 3900.0 and len(multi) == 64 and n_v1_gt_v2 == 63
    assert n_final_ge_1yr == 0 and 264.0 < max_tcc_last_d < 265.5
    assert len(nonfinal_pulses) == 88
    assert len(nf_ge_1yr) == 49 and len(nf_ge_1yr_models) == 46
    assert len(nf_ge_10yr) == 42 and len(nf_ge_10yr_models) == 39
    assert len(nf_ge_100yr) == 40 and len(nf_ge_100yr_models) == 37
    assert len(nf_ge_1000yr) == 37 and len(nf_ge_1000yr_models) == 34
    assert len(coll_pairs) == 20 and n_coll_final == 20 and max_v_coll == 2550.0 and max_tcc_coll_d < 8.1

    print(f"[4A] Renzo+20 bare-He grid: {n_pulses} pulses across {n_models} models (M_He={min(by_m):.2f}-{max(by_m):.2f} Msun, Z=0.001)")
    print(f"     FINAL pulse survival time: max(t_CC - t_last) = {max_tcc_last_d:.1f} d ({n_final_ge_1yr}/{n_models} >= 1 yr)")
    print(f"     NON-FINAL pulse survival times (88 pulses across 64 multi-pulse models):")
    print(f"       >= 1 yr    (log10>=0): {len(nf_ge_1yr):2d} pulses in {len(nf_ge_1yr_models):2d}/{n_models} models ({100*len(nf_ge_1yr_models)/n_models:.1f}%)")
    print(f"       >= 10 yr   (log10>=1): {len(nf_ge_10yr):2d} pulses in {len(nf_ge_10yr_models):2d}/{n_models} models")
    print(f"       >= 100 yr  (log10>=2): {len(nf_ge_100yr):2d} pulses in {len(nf_ge_100yr_models):2d}/{n_models} models")
    print(f"       >= 1000 yr (log10>=3): {len(nf_ge_1000yr):2d} pulses in {len(nf_ge_1000yr_models):2d}/{n_models} models (max = {max_tcc_nonfinal_yr:.0f} yr)")
    print(f"     Bare-He mass-averaged <v_cm>: median={v_med:.0f}, p95={v_p95:.0f}, max={v_max:.0f} km/s (does NOT bound H-rich line-wing velocities)")
    print(f"     Bare-He multi-pulse ordering: v1 > v2 in {n_v1_gt_v2}/{len(multi)} ({frac_v1_gt_v2:.1f}%) models; {len(coll_pairs)} colliding pairs (all final, t_CC<={max_tcc_coll_d:.2f} d; max E_coll={max_e_coll_lt10yr:.2e} erg for dt<10 yr)")

    # 4B. Woosley (2017, 1608.08939) He52 peak-vs-bulk & H-rich B-series Table 4 benchmarks
    v_peak_he52, v_avg_he52 = 8000.0, 2500.0
    ratio_he52 = v_peak_he52 / v_avg_he52
    assert abs(ratio_he52 - 3.20) < 1e-9
    b_vrms, b_kes = [], []
    for nm, mhe, mh, l40, teff, dur7, mfin, ke50 in WOOSLEY17_BMODELS:
        mej = (mhe + mh) - mfin
        b_vrms.append(math.sqrt(2.0 * ke50 * 1e50 / (mej * M_SUN)) / 1e5)
        b_kes.append(ke50 * 1e50)
    assert 520.0 < min(b_vrms) < 540.0 and 2800.0 < max(b_vrms) < 2830.0
    assert abs(max(b_kes) - 1.18e51) < 1e48
    print(f"[4B] Woosley (2017) benchmarks:")
    print(f"     Model He52 pulse 1: <v>~{v_avg_he52:.0f} km/s vs outer peak ~{v_peak_he52:.0f} km/s (ratio={ratio_he52:.2f}x; 4.6 yr dormant survival)")
    print(f"     H-rich B-series (B80-B120, Table 4): M_ej=1.5-25.4 Msun, KE_tot={min(b_kes):.2e}..{max(b_kes):.2e} erg, bulk v_rms={min(b_vrms):.0f}-{max(b_vrms):.0f} km/s")

    # 4C. Corrected volumetric-rate vs IMF comparison + 11-site local emission-line metallicity audit
    obs_frac_50mpc = 7.0 / 327.0
    obs_poiss_50mpc = math.sqrt(7.0) / 327.0
    print(f"[4C] Population-level PPISN tests (CORRECTED volumetric-rate interpretation + 11-site Z):")
    print(f"     (i) Volumetric rate (Salmaso+26 <50 Mpc floor: 7/327 = {100*obs_frac_50mpc:.2f}% +/- {100*obs_poiss_50mpc:.2f}% Poisson) vs raw IMF:")
    for name, alpha in [("Salpeter (-2.35)", -2.35), ("Kroupa (-2.30)", -2.30)]:
        imf = lambda m1, m2: (m2**(alpha + 1.0) - m1**(alpha + 1.0)) / (alpha + 1.0)
        f70 = imf(70.0, 140.0) / imf(8.0, 140.0)
        f95 = imf(95.0, 140.0) / imf(8.0, 140.0)
        f70_40 = imf(70.0, 140.0) / imf(8.0, 40.0)
        f95_40 = imf(95.0, 140.0) / imf(8.0, 40.0)
        share_95 = 100.0 * f95 / obs_frac_50mpc
        share_70 = 100.0 * f70 / obs_frac_50mpc
        assert 68.0 < share_95 < 77.0 and 154.0 < share_70 < 171.0
        print(f"         {name:17s}: N(70-140)/N(8-140)={100*f70:.2f}% ({share_70:.0f}% of 2.14% floor; vs [8-40]: {100*f70_40:.2f}%)")
        print(f"                           N(95-140)/N(8-140)={100*f95:.2f}% ({share_95:.1f}% of 2.14% floor; vs [8-40]: {100*f95_40:.2f}%) -> raw IMF alone does NOT exclude PPISN dominance")

    # Local oxygen-abundance distribution across 11 measured sites + calibrator/solar-scale robustness check
    oh_sun = 8.69                                  # Asplund+09 / Asplund+21
    oh_sun_caffau = 8.76                           # Caffau+11 higher solar benchmark
    oh_ppi_ceil = oh_sun + math.log10(1.0 / 3.0)   # 8.213 dex
    oh_ppi_ceil_caffau = oh_sun_caffau + math.log10(1.0 / 3.0)  # 8.283 dex
    # Verify PP04 N2 -> M13 N2 conversion for SN 2009ip (8.20..8.60 -> 8.176..8.500, mid 8.338)
    n2_09_mid = (8.40 - 8.90) / 0.57
    oh_09_m13 = 8.743 + 0.462 * n2_09_mid
    assert abs(oh_09_m13 - 8.338) < 0.002
    # Verify Curti+17 T_e-anchored O3O2 on Hiramatsu+24 SN 2021qqp [OIII]5007 / [OII]3727+3729 = 3.6/3.7 (or 3.6/1.8)
    c17_full = 8.69 + brentq(lambda x: (-0.691 - 2.944 * x - 1.308 * x**2) - math.log10(3.6 / 3.7), -1.5, 0.3)
    c17_3727 = 8.69 + brentq(lambda x: (-0.691 - 2.944 * x - 1.308 * x**2) - math.log10(3.6 / 1.8), -1.5, 0.3)
    assert 8.40 < c17_full < 8.46 and 8.26 < c17_3727 < 8.30

    n_z_meas = len(LOCAL_METALLICITY_TABLE)
    n_central_above = sum(1 for row in LOCAL_METALLICITY_TABLE if row[3] > oh_ppi_ceil)
    n_firm_above = sum(1 for row in LOCAL_METALLICITY_TABLE if row[4])
    n_te_asplund = sum(1 for row in LOCAL_METALLICITY_TABLE if row[5] > oh_ppi_ceil)
    n_te_caffau = sum(1 for row in LOCAL_METALLICITY_TABLE if row[5] > oh_ppi_ceil_caffau)
    assert n_z_meas == 11 and n_central_above == 10 and n_firm_above == 8
    assert n_te_asplund == 10 and n_te_caffau == 10
    print(f"     (ii) Oxygen-abundance distribution across {n_z_meas} sites vs single-star PPI ceiling Z<=Zsun/3 ({oh_ppi_ceil:.2f} dex on 8.69):")
    for ev, olo, ohi, orep, firm, ote, note, aid in LOCAL_METALLICITY_TABLE:
        z_rep = 10.0**(orep - oh_sun)
        flag = "firm >Z/3" if firm else (">Z/3(edge)" if orep > oh_ppi_ceil else "<= Zsun/3")
        print(f"          {ev:10s}: 12+log(O/H)={orep:5.2f} ({z_rep:4.2f} Zsun, Te-scale~{ote:5.2f}) [{flag:10s}] | {note} ({aid})")
    print(f"          Summary: {n_central_above}/{n_z_meas} central estimates > Zsun/3 ({n_firm_above}/{n_z_meas} firmly >= 0.47 Zsun; only LSQ13zm firmly <= Zsun/3)")
    print(f"          Calibrator/solar-scale robustness: uniform Te-anchored scale (PP04->M13, D16-0.08..-0.10, M08->C17 {c17_3727:.2f}-{c17_full:.2f}) keeps {n_te_asplund}/11 > {oh_ppi_ceil:.2f} (Asplund 8.69) and {n_te_caffau}/11 > {oh_ppi_ceil_caffau:.2f} (Caffau 8.76)")


# ==============================================================================
# MODULE 5: SN 2016cvk E_rad,B, HST DISAPPEARANCE AUDIT, & MERGER ENERGY BOUNDS
# ==============================================================================
def verify_module5_cvk_hst_mergers():
    print("\n" + "=" * 84)
    print("MODULE 5: SN 2016cvk INTEGRATION, HST DISAPPEARANCES, & MERGER BOUNDS")
    print("=" * 84)

    arr = np.array(SN2016CVK_TABLE5)
    ep, L, eL, T, R = arr[:, 0], arr[:, 1]*1e41, arr[:, 2]*1e41, arr[:, 3], arr[:, 4]*1e14
    i_pk = int(np.argmax(L))
    L_sb_pk = 4.0 * math.pi * R[i_pk]**2 * SIGMA_SB * T[i_pk]**4
    assert abs(L_sb_pk / L[i_pk] - 1.0) < 0.03

    u_ep = np.unique(ep)
    u_L = np.array([np.mean(L[ep == t]) for t in u_ep])
    u_eL = np.array([np.mean(eL[ep == t]) for t in u_ep])
    E_cvk = trapezoid(u_L, u_ep * DAY_S)
    w = np.zeros_like(u_ep)
    w[0] = 0.5 * (u_ep[1] - u_ep[0]) * DAY_S
    w[-1] = 0.5 * (u_ep[-1] - u_ep[-2]) * DAY_S
    w[1:-1] = 0.5 * (u_ep[2:] - u_ep[:-2]) * DAY_S
    eE_stat = float(np.sqrt(np.sum((w * u_eL)**2)))
    eE_corr = float(np.sum(w * u_eL))
    assert 4.10e49 < E_cvk < 4.16e49
    print(f"[5A] SN 2016cvk Table 5 (51 rows, 44 unique epochs, -8.6..+106.5 d):")
    print(f"     SB check at t=-1.6 d: 4pi R^2 sigma T^4={L_sb_pk:.2e} vs L_BB={L[i_pk]:.2e} erg/s (confirms header 'cm^-2' typo)")
    print(f"     E_rad,B = {E_cvk:.3e} erg (+/- {eE_stat:.2e} stat, +/- {eE_corr:.2e} full-corr)")

    dm_05gl = 25.9 - 24.04
    dm814_15bh = 25.55 - 21.80; edm814_15bh = math.hypot(0.20, 0.02)
    dm555_15bh = 25.94 - 22.73; edm555_15bh = math.hypot(0.14, 0.04)
    dvi_15bh = (25.94 - 25.25) - (22.73 - 21.80)
    dm814_16jbu = 25.855 - 23.447; edm814_16jbu = math.hypot(0.146, 0.019)
    dm350_16jbu = 25.685 - 23.625
    dm160_16jbu = 23.744 - 20.726
    Mo_24hpj_true = 17.11 - 34.36 - 0.08 * ccm89_Al_Av(0.679)
    assert abs(Mo_24hpj_true - (-17.31)) < 0.02
    print(f"[5B] Other HST disappearances:")
    print(f"     SN 2005gl : Delta V > +{dm_05gl:.2f} mag (24.04 -> >25.9)")
    print(f"     SN 2015bh : Delta F814W = +{dm814_15bh:.2f}+/-{edm814_15bh:.2f}, Delta F555W = +{dm555_15bh:.2f}+/-{edm555_15bh:.2f}, Delta(V-I)={dvi_15bh:+.2f} mag (bluer)")
    print(f"     SN 2016jbu: Delta F814W = +{dm814_16jbu:.2f}+/-{edm814_16jbu:.2f}, Delta F350LP=+{dm350_16jbu:.2f}, Delta F160W=+{dm160_16jbu:.2f} mag")
    print(f"     SN 2024hpj check: m_o=17.11, mu=34.36, A_o=0.06 -> M_o={Mo_24hpj_true:.2f} (Salmaso+26 text typo prints -16.32)")

    print("[5C] Orbital energy E_orb = G M1 M2 / (2 a) and v_esc = sqrt(2 G (M1+M2) / a):")
    for label, M1, M2, a_rsun in [
        ("Non-deg LBV+O (60+30 Msun, a=30 Rsun)", 60.0, 30.0, 30.0),
        ("Non-deg LBV+O (60+30 Msun, a=10 Rsun)", 60.0, 30.0, 10.0),
        ("Non-deg YSG+MS (20+10 Msun, a=100 Rsun)", 20.0, 10.0, 100.0),
        ("NS + He-core (1.4+8 Msun, a=0.5 Rsun)", 8.0, 1.4, 0.5),
        ("BH + He-core (5+10 Msun, a=0.5 Rsun)", 10.0, 5.0, 0.5),
    ]:
        E_orb = G_N * (M1 * M_SUN) * (M2 * M_SUN) / (2.0 * a_rsun * R_SUN)
        v_esc = math.sqrt(2.0 * G_N * ((M1 + M2) * M_SUN) / (a_rsun * R_SUN)) / 1e5
        print(f"     {label:40s}: E_orb={E_orb:.2e} erg, v_esc={v_esc:5.0f} km/s")


# ==============================================================================
# MODULE 6: UNIFIED 19-EVENT LIKE-FOR-LIKE CLASSIFICATION & ENERGY BOUNDS
# ==============================================================================
def verify_module6_catalog():
    print("\n" + "=" * 84)
    print("MODULE 6: UNIFIED 19-EVENT LIKE-FOR-LIKE CLASSIFICATION & INELASTIC BOUNDS")
    print("=" * 84)

    # Columns: (name, D_Mpc, M_B_pk, E_rad_B_erg, v_line_kms, v_kind, v_csm_kms,
    #           Z_local_str, survival_status, tier, mech_class)
    EVENTS = [
        ("SN 2009ip",  20.4, -18.0,  3.20e49, 13000, "PCyg_wing",      550, "0.32-0.81 Zsun", "disappeared_HST",      "Tier1_H3_excl_or_disfav",            "H1_or_H2_favored_H3_disfavored_HST"),
        ("SN 2005gl",  66.0, -17.6,  None,     2000, "early_base",     400, "---",            "disappeared_HST",      "Tier1_H3_excl_or_disfav",            "H1_or_H2_favored_H3_disfavored_HST"),
        ("SN 2010mc", 152.0, -18.4,  3.00e49, 10000, "PCyg_broad",     500, "dwarf",          "unconstrained",        "Tier3_H1_H2_H3_open",                "H1_H2_H3_open"),
        ("SN 2011fh",  30.7, -17.88, 3.71e49,  6430, "PCyg_wing",      200, "0.50 Zsun",      "persistent_ambiguous", "Tier3_H1_H2_H3_open",                "H1_H2_H3_open"),
        ("LSQ13zm",   122.0, -18.46, None,    22000, "PCyg10k/22k",    500, "0.17-0.33 Zsun", "unconstrained",        "Tier2_H1H2_fav_H3_not_strictly_excl","H1_or_H2_favored_H3_open"),
        ("SN 2013gc",  12.4, -16.6,  None,     3400, "broad_em",       560, "---",            "faded_ground",         "Tier3_H1_H2_H3_open",                "H1_H2_H3_open"),
        ("SN 2015bh",  28.8, -17.8,  1.85e49,  6800, "PCyg_wing",     1000, "0.59 Zsun",      "disappeared_HST",      "Tier1_H3_excl_or_disfav",            "H1_or_H2_favored_H3_disfavored_HST"),
        ("SN 2016bdu", 76.1, -18.0,  None,    13000, "PCyg9.5k/13k",   500, "0.36-0.55 Zsun", "unconstrained",        "Tier2_H1H2_fav_H3_not_strictly_excl","H1_or_H2_favored_H3_open"),
        ("SN 2016cvk", 43.3, -18.3,  4.13e49, 12500, "BVZI_6.5k/12.5k",850, "0.58-0.82 Zsun", "unconstrained",        "Tier1_H3_excl_or_disfav",            "H1_favored_H2_allowed_H3_disfavored"),
        ("SN 2016jbu", 20.9, -18.26, 1.81e49, 10000, "PCyg_wing",      500, "0.93 Zsun",      "disappeared_HST",      "Tier1_H3_excl_or_disfav",            "H1_favored_H2_allowed_H3_excluded"),
        ("SN 2018cnf", 99.5, -18.13, None,     6600, "broad_FWHM",     420, "massive host",   "unconstrained",        "Tier3_H1_H2_H3_open",                "H1_H2_H3_open"),
        ("SN 2019zrk",150.0, -19.2,  5.00e49, 16000, "PCyg_edge",      500, "0.58-0.63 Zsun", "unconstrained",        "Tier2_H1H2_fav_H3_not_strictly_excl","H1_or_H2_favored_H3_open"),
        ("SN 2021foa", 34.8, -18.0,  None,     6000, "broad_FWHM",     400, "0.79-0.93 Zsun", "unconstrained",        "Tier2_H1H2_fav_H3_not_strictly_excl","H1_or_H2_favored_H3_open"),
        ("SN 2021qqp",181.0, -19.5,  9.50e49,  8500, "PCyg_min",       500, "0.47 Zsun(loc)", "unconstrained",        "Tier2_H1H2_fav_H3_not_strictly_excl","H1_or_H2_favored_H3_open"),
        ("SN 2022mop", 70.7, -18.2,  8.90e48,  3400, "nebular_em",     800, "---",            "unconstrained",        "Tier1_H3_excl_or_disfav",            "H2_favored_H3_excluded"),
        ("SN 2022pda",253.8, -19.6,  None,    14000, "wing_IbnIIn",   1900, "---",            "unconstrained",        "Tier3_H1_H2_H3_open",                "H1_H2_H3_open"),
        ("SN 2023ldh", 54.5, -18.53, None,    10000, "PCyg4k/10k",     500, "0.62 Zsun",      "unconstrained",        "Tier2_H1H2_fav_H3_not_strictly_excl","H1_or_H2_favored_H3_open"),
        ("SN 2023vbg", 72.7, -18.3,  None,     3140, "interm_FWHM",    500, "<1.02 Zsun(SED)","unconstrained",        "Tier3_H1_H2_H3_open",                "H1_H2_H3_open"),
        ("SN 2024hpj", 74.0, -17.31, None,    15000, "PCyg10k/15k",    220, ">1.23 Zsun(SED)","unconstrained",        "Tier2_H1H2_fav_H3_not_strictly_excl","H1_or_H2_favored_H3_open"),
    ]
    assert len(EVENTS) == 19

    print(f"  {'Event':10s} {'v_obs':>6s} {'v_type':15s} {'E_rad,B':>9s} {'E_min(sph/dsk)':>19s} {'Z_local':16s} | {'Survival':20s} | {'Tier'}")
    for ev in EVENTS:
        name, D, Mpk, Erad, vobs, vkind, vcsm, zstr, surv, tier, mech = ev
        eta_kin = (1.0 - vcsm / vobs)**2
        if Erad is not None:
            E_sph = Erad / (0.5 * 1.0 * eta_kin)
            E_dsk = Erad / (0.5 * 0.25 * eta_kin)
            ebnd = f"{E_sph:.2e}/{E_dsk:.2e}"
            er_s = f"{Erad:.2e}"
        else:
            ebnd = "---"
            er_s = "---"
        print(f"  {name:10s} {vobs:6d} {vkind:15s} {er_s:>9s} {ebnd:>19s} {zstr:16s} | {surv:20s} | {tier}")

    surv_counts = defaultdict(int)
    tier_counts = defaultdict(int)
    for ev in EVENTS:
        surv_counts[ev[8]] += 1
        tier_counts[ev[9]] += 1

    print("\n[6A] Like-for-like population tallies across all 19 well-studied SN 2009ip-like transients:")
    print(f"     Progenitor survival: disappeared_HST={surv_counts['disappeared_HST']}, faded_ground={surv_counts['faded_ground']}, "
          f"persistent_ambiguous={surv_counts['persistent_ambiguous']}, unconstrained={surv_counts['unconstrained']} (CONFIRMED SURVIVORS = 0/19)")
    print(f"     Like-for-like mechanism tiers:")
    print(f"       Tier 1 (H3 excluded or strongly disfavored via HST/mass/[OI]/SESN): {tier_counts['Tier1_H3_excl_or_disfav']}/19")
    print(f"       Tier 2 (H1/H2 favored on E_SN / bulk P-Cygni / Z>Zsun/3; H3 open pending HST): {tier_counts['Tier2_H1H2_fav_H3_not_strictly_excl']}/19")
    print(f"       Tier 3 (H1, H2, and H3/PPISN open on individual-event data): {tier_counts['Tier3_H1_H2_H3_open']}/19")

    assert surv_counts["disappeared_HST"] == 4
    assert surv_counts["faded_ground"] == 1
    assert surv_counts["persistent_ambiguous"] == 1
    assert surv_counts["unconstrained"] == 13
    assert tier_counts["Tier1_H3_excl_or_disfav"] == 6
    assert tier_counts["Tier2_H1H2_fav_H3_not_strictly_excl"] == 7
    assert tier_counts["Tier3_H1_H2_H3_open"] == 6
    assert sum(tier_counts.values()) == 19


if __name__ == "__main__":
    verify_module1_sn2009ip()
    verify_module2_moriya()
    verify_module3_sn2011fh()
    verify_module4_ppisn()
    verify_module5_cvk_hst_mergers()
    verify_module6_catalog()
    print("\nALL PC-4028 REVISION-2 QUANTITATIVE VERIFICATION CHECKS PASSED (EXIT 0).")
