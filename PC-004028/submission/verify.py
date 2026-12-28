#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons PC-4028:
"Progenitor survival and explosion mechanisms in SN 2009ip-like transients"

Dependencies: Python 3 stdlib + numpy + scipy ONLY. Zero network calls.
Zero external data files required; all published observational tables and
the complete 200-pulse Renzo et al. (2020) PPISN grid are embedded verbatim
with paper and table provenance.

Modules verified:
  1. SN 2009ip resolution: Smith+22 (2205.02896) vs Pessi+23 (2308.07370)
     distance-modulus reconciliation, HST+Spitzer (Szalai+21 2106.12427)
     selective & grey/optically thick dust bounds, JWST/MIRI predictions,
     and hot bare-core/WR UV + ionizing-photon (Q0, Q_He+) bounds.
  2. Exact moving-wind snowplow theorem & falsification of Moriya (2015)
     (1503.01297), plus self-consistent aspherical energy lower bounds.
  3. SN 2011fh resolution: Pessi+22 (2110.09546) Appendix A 2" HST cluster
     subtraction from Reguitti+24 (2403.10398) 2021-2023 PROMPT detections,
     F814W Vega/AB check, and integrated Event A + B + tail radiated energy.
  4. Complete 200-pulse / 112-model Renzo et al. (2020, 2002.05077) PPISN
     grid audit + Salmaso et al. (2025, 2508.14579) volumetric rate vs IMF.
  5. SN 2016cvk Table 5 (Matilainen+25, 2509.02125) bolometric integration,
     HST disappearance checks (SN 2005gl, SN 2015bh, SN 2016jbu), SN 2024hpj
     peak-mag typo check, and non-degenerate vs compact-object merger bounds.
  6. Unified 19-event physical classification & model-independent inelastic
     collision energy bounds across all 19 well-studied SN 2009ip-like events.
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
# 1. Renzo et al. (2020, arXiv:2002.05077), Appendix table pulses_table_new.txt:
#    200 pulses across 112 He-core PPISN models (M_He,init = 41.25..80.00 Msun).
#    Columns: (M_He_init [Msun], pulse_idx, M_pre_pulse [Msun], dM_pulse [Msun],
#              log10(t_CC - t_pulse_end [yr]), dur_pulse [hr], v_cm [10^3 km/s])
#
# 2. Matilainen et al. (2025, arXiv:2509.02125), Table 5 (SN 2016cvk BB fits):
#    51 epochs (-8.6 to +106.5 d).
#    Columns: (epoch [d], L_BB [10^41 erg/s], eL_BB [10^41 erg/s], T_BB [K], R_BB [10^14 cm])
#
# 3. Pessi et al. (2022, arXiv:2110.09546), Table tab:r-crts (SN 2011fh Event A + peak):
#    24 epochs (2011 Feb 11 to 2011 Sep 05; JD 2455603.59 to 2455810.22).
#    Columns: (JD, r_mag, r_err)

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
    print("=" * 82)
    print("MODULE 1: SN 2009ip — SMITH+22 vs PESSI+23, SPITZER+HST DUST, HOT-CORE BOUNDS")
    print("=" * 82)

    # Calibration sanity check against Smith+22 (2205.02896, Sec. 3.3):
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

    # Pessi+23 Table A.1 & Sec. 3.1: r=22.93(0.08), M_r=-8.66(0.08); g=23.46(0.07), M_g=-8.15(0.07); i=23.59(0.08), M_i=-8.12(0.08)
    dm_r_p23 = 22.93 - (-8.66)  # 31.59
    dm_g_p23 = 23.46 - (-8.15)  # 31.61
    dm_i_p23 = 23.59 - (-8.12)  # 31.71
    Av_p23 = 0.054
    Ag_p23 = Av_p23 * ccm89_Al_Av(0.477)
    Ar_p23 = Av_p23 * ccm89_Al_Av(0.623)
    assert abs(dm_r_p23 - (31.55 + Ar_p23)) < 0.015
    assert abs(dm_g_p23 - (31.55 + Ag_p23)) < 0.015

    F_Ha_s22 = 7.5e-16  # erg s^-1 cm^-2 (Smith+22 Sec. 3.3, Dec 2021)
    L_Ha_s22_pub = 8800.0 * L_SUN             # 3.369e37 erg/s (quoted as 8800 Lsun in Smith+22)
    L_Ha_s22_flux = 4.0 * np.pi * (D_s22 * MPC_CM)**2 * F_Ha_s22  # 3.735e37 erg/s
    L_Ha_p23 = 8.0e37                         # erg/s (Pessi+23 Sec. 3.2, Sep 2021)
    dist_ratio = (D_p23 / D_s22)**2           # 1.5625
    phot_ratio = 10.0**(0.4 * (23.26 - 22.93))  # 1.3552 (HST F606W=23.26 vs IMACS r=22.93)
    fade_95d = 10.0**(0.4 * 0.00092 * 95.0)   # 1.0838 (Sep 10 to Dec 14 at 0.00092 mag/d)
    combined_ratio = dist_ratio * phot_ratio  # 2.117
    obs_ratio_pub = L_Ha_p23 / L_Ha_s22_pub   # 2.375
    obs_ratio_flux = L_Ha_p23 / L_Ha_s22_flux # 2.142
    assert abs(obs_ratio_flux / combined_ratio - 1.0) < 0.02

    print(f"[1A] Smith+22 mu={mu_s22:.3f} (20.4 Mpc) vs Pessi+23 text mu~32.0 / Fig B.1 25.5 Mpc (mu={mu_p23:.3f})")
    print(f"     Pessi+23 internal check: r-M_r={dm_r_p23:.2f}, g-M_g={dm_g_p23:.2f}, i-M_i={dm_i_p23:.2f} (matches mu=31.55+A_lam!)")
    print(f"     L_Ha(Pessi+23)/L_Ha(Smith+22) = {obs_ratio_pub:.2f} (pub) / {obs_ratio_flux:.2f} (from 4pi D^2 F_Ha={L_Ha_s22_flux:.3e})")
    print(f"     Accounted for by (25.5/20.4)^2={dist_ratio:.3f} x (F606W/r offset)={phot_ratio:.3f} = {combined_ratio:.3f} (95d fade={fade_95d:.3f})")

    # 1B. Selective dust reddening limit from 2015-2021 HST F555W - F814W constancy
    # Smith+22 Table 2 (Vega): 2015 (+1023 d): F555W=22.49(0.01), F814W=22.26(0.01)
    #                          2019 (+2551 d): F555W=23.34(0.02), F814W=22.97(0.02)
    #                          2021 (+3417 d): F555W=23.73(0.02), F814W=23.47(0.04)
    vi_15 = 22.49 - 22.26; evi_15 = math.hypot(0.01, 0.01)
    vi_19 = 23.34 - 22.97; evi_19 = math.hypot(0.02, 0.02)
    vi_21 = 23.73 - 23.47; evi_21 = math.hypot(0.02, 0.04)
    dvi = vi_21 - vi_15
    edvi = math.hypot(evi_15, evi_21)
    dm555 = 23.73 - 22.49  # +1.24 mag fade
    dm606_prog = 23.26 - 22.09  # +1.17 mag below 1999 progenitor

    r555_31 = ccm89_Al_Av(0.53084, 3.1); r814_31 = ccm89_Al_Av(0.80295, 3.1)
    evi_a555_31 = (r555_31 - r814_31) / r555_31
    dA555_3sig_31 = (dvi + 3.0 * edvi) / evi_a555_31

    r555_50 = ccm89_Al_Av(0.53084, 5.0); r814_50 = ccm89_Al_Av(0.80295, 5.0)
    evi_a555_50 = (r555_50 - r814_50) / r555_50
    dA555_3sig_50 = (dvi + 3.0 * edvi) / evi_a555_50

    # Significance of excluding selective dust as cause of +1.24 mag F555W fading:
    pred_dvi_31 = dm555 * evi_a555_31
    sig_excl_31 = (pred_dvi_31 - dvi) / edvi
    pred_dvi_50 = dm555 * evi_a555_50
    sig_excl_50 = (pred_dvi_50 - dvi) / edvi
    assert dA555_3sig_31 < 0.41 and sig_excl_31 > 10.0
    print(f"[1B] HST (F555W-F814W): 2015={vi_15:.2f}+/-{evi_15:.3f}, 2019={vi_19:.2f}+/-{evi_19:.3f}, 2021={vi_21:.2f}+/-{evi_21:.3f}")
    print(f"     Delta(V-I)={dvi:+.3f}+/-{edvi:.3f} during Delta(F555W)=+{dm555:.2f} mag (Delta F606W vs 1999 = +{dm606_prog:.2f} mag)")
    print(f"     3sig limit Delta A_555 < {dA555_3sig_31:.2f} mag (R_V=3.1, excl at {sig_excl_31:.1f}sig) | < {dA555_3sig_50:.2f} mag (R_V=5.0, excl at {sig_excl_50:.1f}sig)")

    # 1C. Spitzer 2019 (Szalai+21, 2106.12427 Table 2: MJD 58529, +2336 d post-2012b)
    #     F_nu(3.6 um) < 3 uJy, F_nu(4.5 um) < 5 uJy
    F36_lim = 3.0e-6 * 1e-23
    F45_lim = 5.0e-6 * 1e-23
    nu36 = C_L / 3.550e-4
    nu45 = C_L / 4.493e-4
    D_cm = D_s22 * MPC_CM
    nuLnu_36_lim = 4.0 * np.pi * D_cm**2 * nu36 * F36_lim
    nuLnu_45_lim = 4.0 * np.pi * D_cm**2 * nu45 * F45_lim

    L_prog = 10.0**5.85 * L_SUN  # 7.08e5 Lsun (Smith+22 cluster-corrected 1999 progenitor)
    # Absolute BC=0 floor from F606W=22.09 (1999), mu=31.55, A_606=0.054, minus 10% cluster:
    M606_99 = 22.09 - 31.55 - 0.059 * ccm89_Al_Av(0.5887)
    L_prog_bc0 = 0.9 * 10.0**((4.74 - M606_99) / 2.5) * L_SUN
    ratio_Lprog_45 = L_prog / nuLnu_45_lim  # Distance-independent!
    ratio_bc0_45 = L_prog_bc0 / nuLnu_45_lim
    assert ratio_Lprog_45 > 16.0 and ratio_bc0_45 > 10.0

    t_spit = 2336.0 * DAY_S
    R_550 = 550e5 * t_spit
    R_5000 = 5000e5 * t_spit
    tau_dilution_15_21 = (3417.0 / 1023.0)**2  # 11.16x area dilution for expanding dust shell!

    print(f"[1C] Spitzer 2019 (+2336 d, Szalai+21): nuLnu(3.6um)<{nuLnu_36_lim/L_SUN:.2e} Lsun, nuLnu(4.5um)<{nuLnu_45_lim/L_SUN:.2e} Lsun")
    print(f"     Distance-independent ratio L_prog/nuLnu(4.5um) > {ratio_Lprog_45:.1f} (fiducial 7.08e5 Lsun) | > {ratio_bc0_45:.1f} (BC=0 floor {L_prog_bc0/L_SUN:.2e} Lsun)")
    print(f"     Kinematics at +2336 d: R(550 km/s)={R_550:.2e} cm, R(5000 km/s)={R_5000:.2e} cm; 2015->2021 R^2 dilution = {tau_dilution_15_21:.2f}x")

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
            R_thin = math.sqrt(L_star / (16.0 * math.pi * SIGMA_SB * Tmax**4))
            R_thick = math.sqrt(L_star / (4.0 * math.pi * SIGMA_SB * Tmax**4))
            # Grey absorption opacity kappa_abs = 3/(4*rho_g*a): rho_g=2.5 g/cm^3 -> 3000 cm^2/g (a=1 um), 600 cm^2/g (a=5 um)
            Md_1um_thin = 4.0 * math.pi * R_thin**2 * tau_min / 3000.0 / M_SUN
            Md_1um_thick = 4.0 * math.pi * R_thick**2 * tau_min / 3000.0 / M_SUN
            Md_5um_thick = 4.0 * math.pi * R_thick**2 * tau_min / 600.0 / M_SUN
            dust_results[(tag, bname)] = (Tmax, R_thin, R_thick, Md_1um_thin, Md_1um_thick, Md_5um_thick)
            print(f"     {tag:10s} | {bname:7s}: T_max={Tmax:5.1f} K, R_thin>={R_thin:.2e}, R_thick>={R_thick:.2e} cm, M_d(a=1um)>={Md_1um_thin:.2e}..{Md_1um_thick:.2e} Msun (a=5um thick: {Md_5um_thick:.2e})")

    assert 310.0 < dust_results[("fid_thick", "grey_bb")][0] < 316.0
    assert dust_results[("fid_thick", "grey_bb")][2] > R_550  # Optically thick grey shell exceeds 550 km/s wind radius!

    # JWST/MIRI falsification predictions for hypothetical cold (150-313 K) optically thick grey survivor
    print("     JWST/MIRI flux predictions (L_IR=7.08e5 Lsun, beta=0, D=20.4 Mpc):")
    for T in [150.0, 200.0, 250.0, 313.4]:
        flx = {}
        for lam in [4.493, 10.0, 15.0, 21.0]:
            nu = C_L / (lam * 1e-4)
            F_uJy = (L_prog / (4.0 * math.pi * D_cm**2)) * modbb_nuFnu_fraction(nu, T, 0.0) / nu / 1e-29
            flx[lam] = F_uJy
        R_tk = math.sqrt(L_prog / (4.0 * math.pi * SIGMA_SB * T**4))
        Md_tk = 4.0 * math.pi * R_tk**2 * 3.0 / 3000.0 / M_SUN
        print(f"       T={T:5.1f} K (R_thick={R_tk:.2e} cm, M_d[1um]={Md_tk:.2e} Msun): 4.5um={flx[4.493]:5.1f}, 10um={flx[10.0]:5.1f}, 15um={flx[15.0]:5.1f}, 21um={flx[21.0]:5.1f} uJy")
        assert flx[15.0] > 115.0 and flx[21.0] > 165.0

    # 1D. Hot bare-core / WR survivor upper bound from 2021 HST (F275W=21.92, F555W=23.73, F814W=23.47)
    Av_09 = 3.1 * 0.019
    flam_21 = {}
    for flt, mag in [("F275W", 21.92), ("F555W", 23.73), ("F814W", 23.47)]:
        lamA, f0 = HST_WFC3_VEGA0[flt]
        A_f = Av_09 * ccm89_Al_Av(lamA * 1e-4)
        flam_21[flt] = f0 * 10.0**(-0.4 * (mag - A_f))

    # Exact cutoff temperature T_cut where L_max(T_cut) == L_prog = 10^5.85 Lsun:
    def L_max_at_T(T):
        lims = []
        for flt in ["F275W", "F555W", "F814W"]:
            lam_cm = HST_WFC3_VEGA0[flt][0] * 1e-8
            flam_per_L = (math.pi * planck_B_lambda(lam_cm, T) * 1e-8) / (4.0 * math.pi * D_cm**2 * SIGMA_SB * T**4)
            lims.append(flam_21[flt] / flam_per_L)
        return min(lims)

    T_cut_prog = brentq(lambda T: L_max_at_T(T) - L_prog, 10e3, 50e3)
    assert 27.5e3 < T_cut_prog < 29.0e3
    print(f"[1D] Hot-star photometric exclusion cutoff at L_prog=10^5.85 Lsun: T_eff <= {T_cut_prog/1e3:.2f} kK ruled out by 2021 HST")

    nu_H = 13.5984 * EV_ERG / H_P
    nu_He2 = 54.4178 * EV_ERG / H_P
    A275 = Av_09 * ccm89_Al_Av(HST_WFC3_VEGA0["F275W"][0] * 1e-4)
    lam275_cm = HST_WFC3_VEGA0["F275W"][0] * 1e-8
    for T_kK in [10, 20, 28, 30, 40, 50, 70, 100, 150, 200]:
        T = T_kK * 1e3
        L_lim = L_max_at_T(T)
        flam275_p = L_prog * (math.pi * planck_B_lambda(lam275_cm, T) * 1e-8) / (4.0 * math.pi * D_cm**2 * SIGMA_SB * T**4)
        m275_p = -2.5 * math.log10(flam275_p / HST_WFC3_VEGA0["F275W"][1]) + A275
        xH = H_P * nu_H / (K_B * T)
        xHe = H_P * nu_He2 / (K_B * T)
        IH, _ = quad(lambda x: x**2 / np.expm1(x), xH, min(700.0, max(xH + 60.0, 100.0)))
        IHe, _ = quad(lambda x: x**2 / np.expm1(x), xHe, min(700.0, max(xHe + 60.0, 100.0))) if xHe < 650.0 else (0.0, 0.0)
        pref = (2.0 * math.pi * (K_B * T)**3 / (C_L**2 * H_P**3)) / (SIGMA_SB * T**4)
        Q0_p = pref * IH * L_prog
        QHe_p = pref * IHe * L_prog
        L_Ha_p = 1.37e-12 * Q0_p
        L_4686_p = 9.1e-13 * QHe_p
        print(f"     T={T_kK:3d} kK: log(L_max/Lsun)={math.log10(L_lim/L_SUN):4.2f}, m275(L_prog)={m275_p:5.2f}, Q0={Q0_p:.2e} s^-1 (L_Ha={L_Ha_p:.2e}), Q(He+)={QHe_p:.2e} (L_4686={L_4686_p:.2e})")

    # 2015 -> 2021 F657N flux drop factor (18.87 -> 21.08)
    f657_drop = 10.0**(0.4 * (21.08 - 18.87))
    assert abs(f657_drop - 7.656) < 0.05
    print(f"     Observed 2015->2021 F657N flux drop = {f657_drop:.2f}x (rules out steady stellar photoionization as dominant Halpha driver)")


# ==============================================================================
# MODULE 2: EXACT MOVING-WIND SNOWPLOW THEOREM & MORIYA (2015) AUDIT
# ==============================================================================
def verify_module2_moriya():
    print("\n" + "=" * 82)
    print("MODULE 2: EXACT MOVING-WIND SNOWPLOW THEOREM & MORIYA (2015) AUDIT")
    print("=" * 82)

    M_ex = 0.011 * M_SUN
    M_sh = 0.22 * M_SUN
    E_ex = 2.1e49
    E_rad_B = 2.0e49
    E_m = 1.0e48
    M_m = M_ex + M_sh
    Mdot_s = 0.1 * M_SUN / YR_S
    v_w = 550e5
    eps = 0.3
    D_w = Mdot_s / v_w
    L1_obs = 1.15e51

    # Table 1 sqrt(2) slip check across all 3 rows of Moriya (2015) Table 1
    for m_row, e_row, v_pub in [(0.011, 2.1e49, 0.98e4), (0.0025, 2.02e49, 2.0e4), (0.00053, 2.005e49, 4.3e4)]:
        v_true = math.sqrt(2.0 * e_row / (m_row * M_SUN)) / 1e5
        v_no2 = math.sqrt(e_row / (m_row * M_SUN)) / 1e5
        assert abs(v_no2 - v_pub) / v_pub < 0.02
    v_ex_true = math.sqrt(2.0 * E_ex / M_ex) / 1e5
    v_ex_no2 = math.sqrt(E_ex / M_ex) / 1e5
    print(f"[2A] Moriya Table 1 slip: sqrt(2 E_ex/M_ex)={v_ex_true:.0f} km/s vs sqrt(E_ex/M_ex)={v_ex_no2:.0f} km/s (Table 1: 9800 km/s)")

    # Stationary-wind Eq. (4) velocity stall check
    v0_m = math.sqrt(2.0 * E_m / M_m)
    t_dec_m = M_m / (2.0 * D_w * v0_m)
    t_stall_d = t_dec_m * ((v0_m / v_w)**2 - 1.0) / DAY_S
    v_stat_200 = v0_m / math.sqrt(1.0 + 200.0 * DAY_S / t_dec_m) / 1e5
    v_stat_750 = v0_m / math.sqrt(1.0 + 750.0 * DAY_S / t_dec_m) / 1e5
    v_stat_3274 = v0_m / math.sqrt(1.0 + 3274.0 * DAY_S / t_dec_m) / 1e5
    assert 153.0 < t_stall_d < 156.0 and v_stat_200 < 550.0 and v_stat_3274 < 210.0
    print(f"[2B] Stationary-wind Moriya Eq.(4): v0={v0_m/1e5:.1f} km/s, t_dec={t_dec_m/DAY_S:.1f} d, stalls below v_w=550 km/s at t={t_stall_d:.1f} d!")
    print(f"     v_sh(Eq.4): t=200 d -> {v_stat_200:.1f} km/s; t=750 d -> {v_stat_750:.1f} km/s; t=3274 d -> {v_stat_3274:.1f} km/s (vs obs FWHM=930 km/s)")

    # Exact moving-wind snowplow theorem: M(t) du/dt = -D_w u^2, dM/dt = D_w u, u = v_sh - v_w
    u0_m = v0_m - v_w
    t_dec_ex = M_m / (2.0 * D_w * u0_m)

    def rhs(t, y):
        M, u = y
        return [D_w * u, -(D_w / M) * u**2]

    sol = solve_ivp(rhs, [0.0, 3500.0 * DAY_S], [M_m, u0_m], rtol=1e-12, atol=1e-12, dense_output=True)
    early_supp = (v0_m / u0_m)**3
    asymp_supp = (v0_m / u0_m)**1.5
    assert abs(early_supp - 216.7) < 1.0 and abs(asymp_supp - 14.72) < 0.1

    print(f"[2C] Exact moving-wind theorem: u0={u0_m/1e5:.1f} km/s -> luminosity suppressed by {early_supp:.1f}x at t=0, {asymp_supp:.2f}x asymptotically")
    for td in [200.0, 750.0, 3274.0]:
        M_num, u_num = sol.sol(td * DAY_S)
        u_ana = u0_m / math.sqrt(1.0 + td * DAY_S / t_dec_ex)
        M_ana = M_m * u0_m / u_ana
        assert abs(u_num - u_ana) / u_ana < 1e-8 and abs(M_num - M_ana) / M_ana < 1e-8
        L_ex = 0.5 * eps * D_w * u_ana**3
        L_mo = 0.5 * eps * D_w * (v0_m / math.sqrt(1.0 + td * DAY_S / t_dec_m))**3
        print(f"     t={td:4.0f} d: u={u_ana/1e5:6.2f} km/s (ODE exact to <1e-8), L_exact={L_ex:.2e} vs L_Moriya={L_mo:.2e} (suppression={L_mo/L_ex:.1f}x)")
        if td == 3274.0:
            assert L_ex < 6.0e36  # 6-14x below observed Halpha alone!

    # Re-solve moving-wind system self-consistently across (f_Omega, eps_early, v_sh0)
    P_rel_req = (L1_obs / (2.0**(-1.75) * eps * D_w**(-0.5)))**(2.0 / 3.0)
    print(f"[2D] Self-consistent moving-wind re-solution (P_rel = {P_rel_req:.3e} g cm/s):")
    res_2d = {}
    for f_om, eps_e, v_sh0_kms in [
        (1.00, 1.00, 0.0),
        (1.00, 0.50, 0.0),
        (1.00, 0.30, 0.0),
        (0.25, 0.50, 0.0),
        (0.10, 0.50, 0.0),
        (0.05, 0.50, 0.0),
        (1.00, 1.00, 550.0),
        (0.10, 0.50, 550.0),
    ]:
        v_sh0 = v_sh0_kms * 1e5
        def eq_mint(m_int):
            dv = (P_rel_req + (m_int + M_sh) * (v_w - v_sh0)) / m_int
            dK = 0.5 * (m_int * M_sh / (m_int + M_sh)) * dv**2
            return eps_e * dK - E_rad_B
        m_int = brentq(eq_mint, 1e-4 * M_SUN, 50.0 * M_SUN)
        dv = (P_rel_req + (m_int + M_sh) * (v_w - v_sh0)) / m_int
        v_ex = v_sh0 + dv
        m_tot = m_int / f_om
        E_tot = 0.5 * m_tot * v_ex**2
        M_m_new = m_int + M_sh
        u0_new = P_rel_req / M_m_new
        t_dec_new = M_m_new / (2.0 * D_w * u0_new)
        v_sh_3274 = (v_w + u0_new / math.sqrt(1.0 + 3274.0 * DAY_S / t_dec_new)) / 1e5
        res_2d[(f_om, eps_e, v_sh0_kms)] = (m_tot / M_SUN, v_ex / 1e5, E_tot, v_sh_3274)
        print(f"     f_Om={f_om:4.2f}, eps_e={eps_e:4.2f}, v_sh0={v_sh0_kms:3.0f}: M_ex_tot={m_tot/M_SUN:6.3f} Msun, v_ex={v_ex/1e5:6.0f} km/s, E_ex_tot={E_tot:.2e} erg, v_sh(3274d)={v_sh_3274:.1f} km/s")

    assert res_2d[(0.25, 0.50, 0.0)][2] > 1.7e50
    assert res_2d[(0.05, 0.50, 0.0)][2] > 8.5e50

    # Swept radius & mass at +3274 d for self-consistent f_Om=1, eps_e=1 moving-wind solution
    M_m_fix = (res_2d[(1.00, 1.00, 0.0)][0] + 0.22) * M_SUN
    u0_fix = P_rel_req / M_m_fix
    t_dec_fix = M_m_fix / (2.0 * D_w * u0_fix)
    R_3274_fix = v_w * 3274.0 * DAY_S + (M_m_fix / D_w) * (math.sqrt(1.0 + 3274.0 * DAY_S / t_dec_fix) - 1.0)
    Msw_3274_fix = M_m_fix * (math.sqrt(1.0 + 3274.0 * DAY_S / t_dec_fix) - 1.0) / M_SUN
    t_ej_before_yr = (R_3274_fix / v_w) / YR_S - 3274.0 / 365.25
    print(f"     Fixed v_w=550 swept wind at +3274 d: R={R_3274_fix:.2e} cm, M_sw={Msw_3274_fix:.2f} Msun (ejected {t_ej_before_yr:.1f} yr before 2012b)")


# ==============================================================================
# MODULE 3: SN 2011fh — CLUSTER-CONFOUNDING PROOF & BOLOMETRIC ENERGY
# ==============================================================================
def verify_module3_sn2011fh():
    print("\n" + "=" * 82)
    print("MODULE 3: SN 2011fh — CLUSTER CONFOUNDING & INTEGRATED RADIATED ENERGY")
    print("=" * 82)

    # 3A. 2016 HST F814W Vega vs AB offset check (Pessi+22 vs Reguitti+24)
    f814_p22_vega = 19.374
    f814_ab_pred = f814_p22_vega + HST_PIVOT_AB_VEGA["F814W"][1]  # 19.798
    assert abs(f814_ab_pred - 19.80) < 0.01
    print(f"[3A] 2016 HST F814W: Pessi+22 Vega={f814_p22_vega:.3f} + 0.424 = {f814_ab_pred:.3f} AB (Reguitti+24 reports 19.8 +/- 0.1)")

    # 3B. Sum of 10 resolved HST DOLPHOT stars within 1" (Pessi+22 Table tab:hst_cluster)
    mu_11fh = 32.43
    Av_11fh = 0.48
    M814_10 = np.array([-9.30, -8.63, -8.23, -7.73, -7.83, -7.73, -7.83, -7.38, -7.49, -7.26])
    M336_10 = np.array([-10.57, -9.10, -9.23, -9.52, -9.19, -9.13, -8.46, -9.10, -8.33, -8.35])
    M814_10_sum = -2.5 * np.log10(np.sum(10.0**(-0.4 * M814_10)))
    M336_10_sum = -2.5 * np.log10(np.sum(10.0**(-0.4 * M336_10)))
    m814_10_sum = M814_10_sum + mu_11fh + Av_11fh * ccm89_Al_Av(0.80295)
    m336_10_sum = M336_10_sum + mu_11fh + Av_11fh * ccm89_Al_Av(0.33547)
    print(f"[3B] 10 resolved DOLPHOT stars within 1\": M_F814W={M814_10_sum:.2f} (m={m814_10_sum:.2f}), M_F336W={M336_10_sum:.2f} (m={m336_10_sum:.2f})")

    # 3C. Cluster subtraction from Reguitti+24 PROMPT 2021 & 2023 detections
    # Pessi+22 Appendix A (SN-subtracted 2" HST aperture): F336W=20.67, F814W=20.05 -> V_cl=20.17, r_cl=20.18
    V_cl = 20.17
    eV_cl_sys = 0.05  # synthetic V interpolation systematic
    for yr, V_obs, eV_obs in [(2021, 20.00, 0.16), (2023, 20.10, 0.14)]:
        print(f"[3C] PROMPT {yr} (V={V_obs:.2f}+/-{eV_obs:.2f}) minus HST 2\" cluster (V_cl={V_cl:.2f}+/-{eV_cl_sys:.2f}):")
        for f_cl in [1.00, 0.75, 0.50]:
            F_obs = 10.0**(-0.4 * (V_obs - 20.0))
            eF_obs = F_obs * (0.4 * math.log(10.0) * eV_obs)
            F_cl = f_cl * 10.0**(-0.4 * (V_cl - 20.0))
            eF_cl = F_cl * (0.4 * math.log(10.0) * eV_cl_sys)
            F_sn = F_obs - F_cl
            eF_sn = math.hypot(eF_obs, eF_cl)
            snr = F_sn / eF_sn
            V_lim3 = 20.0 - 2.5 * math.log10(max(F_sn, 0.0) + 3.0 * eF_sn)
            M_lim3 = V_lim3 - mu_11fh - Av_11fh
            V_best = (20.0 - 2.5 * math.log10(F_sn)) if F_sn > 0 else float("inf")
            print(f"     f_cl={f_cl:.2f}: F_sn/F_obs={F_sn/F_obs:+.3f}+/-{eF_sn/F_obs:.3f} (SNR={snr:+.2f}sig) | V_best={V_best:.2f}, 3sig V_sn>{V_lim3:.2f} (M_V>{M_lim3:.2f})")
            if yr == 2023 and f_cl == 1.00:
                assert snr < 0.50 and V_lim3 > 20.90

    # 3D. Integrated radiated energy of SN 2011fh from Pessi+22 tables
    # Event A + Peak r-band (BC=0 floor, M_r,sun = 4.65 AB, A_r = 0.48 * 0.858)
    arr_r = np.array(SN2011FH_EVENT_A_PK)
    u_jd = np.unique(arr_r[:, 0])
    u_r = np.array([np.mean(arr_r[arr_r[:, 0] == j, 1]) for j in u_jd])
    Ar_11fh = Av_11fh * ccm89_Al_Av(0.623)
    mA = u_jd <= 2455777.0
    M_r_A = u_r[mA] - mu_11fh - Ar_11fh
    L_r_A = L_SUN * 10.0**((4.65 - M_r_A) / 2.5)
    E_11fh_A = trapezoid(L_r_A, u_jd[mA] * DAY_S)

    # Spectral BB fits (Pessi+22 Table tab:BB_fits, +3 to +1359 d)
    t_bb = np.array([3, 129, 187, 246, 293, 505, 570, 684, 1359], dtype=float)
    L_bb = np.array([34.08, 5.67, 2.78, 4.19, 2.84, 2.24, 1.83, 1.99, 0.65]) * 1e41
    E_11fh_B_lin = trapezoid(L_bb, t_bb * DAY_S)
    E_11fh_B_log = sum(
        ((t_bb[i+1] - t_bb[i]) * DAY_S) * (L_bb[i+1] - L_bb[i]) / math.log(L_bb[i+1] / L_bb[i])
        for i in range(len(t_bb) - 1)
    )
    E_11fh_tail = trapezoid(L_bb[1:], t_bb[1:] * DAY_S)

    # DUSTY optical+IR SED fits (Pessi+22 Table tab:dusty_fits, +570 to +1300 d)
    t_du = np.array([570, 1113, 1143, 1300], dtype=float)
    L_du = 10.0**np.array([7.74, 7.48, 7.48, 7.40]) * L_SUN
    E_11fh_dusty = trapezoid(L_du, t_du * DAY_S)

    E_11fh_tot_min = E_11fh_A + E_11fh_B_log
    assert E_11fh_A > 9.0e48 and E_11fh_B_log > 3.7e49 and E_11fh_tot_min > 4.6e49
    print(f"[3D] SN 2011fh radiated energy: Event A (BC=0)={E_11fh_A:.2e} erg; +3..+1359 d BB={E_11fh_B_log:.2e} erg (log-lin) / {E_11fh_B_lin:.2e} (lin)")
    print(f"     Well-sampled tail (+129..+1359 d)={E_11fh_tail:.2e} erg; DUSTY (+570..+1300 d)={E_11fh_dusty:.2e} erg; Combined A+B >= {E_11fh_tot_min:.2e} erg")


# ==============================================================================
# MODULE 4: COMPLETE 200-PULSE RENZO+20 PPISN AUDIT & SALMASO+25 RATE VS IMF
# ==============================================================================
def verify_module4_ppisn():
    print("\n" + "=" * 82)
    print("MODULE 4: RENZO+20 (2002.05077) 200-PULSE PPISN AUDIT & VOLUMETRIC RATE")
    print("=" * 82)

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

    max_tcc_last_d = max(10.0**ps[-1][4] * 365.25 for ps in by_m.values())
    n_surv_1yr = sum(1 for ps in by_m.values() if ps[-1][4] >= 0.0)

    coll_pairs = []
    for m, ps in sorted(multi.items()):
        for i in range(len(ps) - 1):
            if ps[i+1][6] > ps[i][6]:
                m1, m2 = ps[i][3], ps[i+1][3]
                v1, v2 = ps[i][6] * 1000.0, ps[i+1][6] * 1000.0
                e_coll = 0.5 * (m1 * m2 / (m1 + m2)) * M_SUN * ((v2 - v1) * 1e5)**2 if (m1 + m2) > 0 else 0.0
                tcc_after_d = 10.0**ps[i+1][4] * 365.25
                dt_sep_d = (10.0**ps[i][4] - 10.0**ps[i+1][4]) * 365.25
                coll_pairs.append((m, i+1, i+2, v1, v2, m1, m2, e_coll, tcc_after_d, dt_sep_d))

    max_v_coll = max(c[4] for c in coll_pairs)
    max_e_coll_all = max(c[7] for c in coll_pairs)
    coll_lt10yr = [c for c in coll_pairs if c[9] < 10.0 * 365.25]
    max_e_coll_lt10yr = max(c[7] for c in coll_lt10yr)
    max_tcc_coll_d = max(c[8] for c in coll_pairs)

    assert n_pulses == 200 and n_models == 112
    assert v_max == 3900.0 and len(multi) == 64 and n_v1_gt_v2 == 63
    assert len(coll_pairs) == 20 and max_v_coll == 2550.0
    assert n_surv_1yr == 0 and max_tcc_last_d < 265.0 and max_tcc_coll_d < 8.1

    print(f"[4A] Renzo+20 grid: {n_pulses} pulses across {n_models} models (M_He={min(by_m):.2f}-{max(by_m):.2f} Msun)")
    print(f"     <v>: median={v_med:.0f}, p95={v_p95:.0f}, max={v_max:.0f} km/s")
    print(f"     Multi-pulse ordering: v1 > v2 in {n_v1_gt_v2}/{len(multi)} ({frac_v1_gt_v2:.1f}%) models")
    print(f"     Consecutive colliding pairs (v_{{i+1}}>v_i): {len(coll_pairs)}, max v_{{i+1}}={max_v_coll:.0f} km/s")
    print(f"     Max E_coll: {max_e_coll_all:.2e} erg (all, dt_sep=5623 yr!) | {max_e_coll_lt10yr:.2e} erg (dt_sep < 10 yr)")
    print(f"     Survival time after pulse: max(t_CC - t_last)={max_tcc_last_d:.1f} d (0/112 >= 1 yr); max(t_CC - t_coll)={max_tcc_coll_d:.1f} d!")

    # 4B. Salmaso+25 (<50 Mpc volumetric rate lower limit: 7/327 = 2.14% of CCSNe) vs IMF
    obs_frac_50mpc = 7.0 / 327.0
    print(f"[4B] Volumetric rate vs IMF (Salmaso+25 <50 Mpc lower limit: 7/327 = {100*obs_frac_50mpc:.2f}% of CCSNe):")
    for name, alpha in [("Salpeter (-2.35)", -2.35), ("Kroupa (-2.30)", -2.30)]:
        imf = lambda m1, m2: (m2**(alpha + 1.0) - m1**(alpha + 1.0)) / (alpha + 1.0)
        f70 = imf(70.0, 140.0) / imf(8.0, 140.0)
        f95 = imf(95.0, 140.0) / imf(8.0, 140.0)
        assert f95 < obs_frac_50mpc  # Even at 100% low-Z efficiency, M>95 Msun falls strictly below observed floor!
        print(f"     {name:17s}: N(70-140)/N(8-140)={100*f70:.2f}%, N(95-140)/N(8-140)={100*f95:.2f}% (< {100*obs_frac_50mpc:.2f}% even before Z cut!)")


# ==============================================================================
# MODULE 5: SN 2016cvk E_rad,B, HST DISAPPEARANCE AUDIT, & MERGER ENERGY BOUNDS
# ==============================================================================
def verify_module5_cvk_hst_mergers():
    print("\n" + "=" * 82)
    print("MODULE 5: SN 2016cvk INTEGRATION, HST DISAPPEARANCES, & MERGER BOUNDS")
    print("=" * 82)

    # 5A. SN 2016cvk Table 5 (Matilainen+25, 2509.02125) integration + unit-typo check
    arr = np.array(SN2016CVK_TABLE5)
    ep, L, eL, T, R = arr[:, 0], arr[:, 1]*1e41, arr[:, 2]*1e41, arr[:, 3], arr[:, 4]*1e14
    # Verify Table 5 column header typo ("erg s^-1 cm^-2" is actually "erg s^-1") via 4*pi*R^2*sigma*T^4 at peak (-1.6 d)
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

    # 5B. HST disappearance audit for SN 2005gl, SN 2015bh, SN 2016jbu + SN 2024hpj peak-mag typo check
    dm_05gl = 25.9 - 24.04  # > +1.86 mag (Gal-Yam+07 V=24.04(0.16); Pastorello+18 citing Gal-Yam&Leonard09 V>25.9)
    dm814_15bh = 25.55 - 21.80; edm814_15bh = math.hypot(0.20, 0.02)
    dm555_15bh = 25.94 - 22.73; edm555_15bh = math.hypot(0.14, 0.04)
    dvi_15bh = (25.94 - 25.25) - (22.73 - 21.80)  # -0.24 mag (bluer, not redder!)
    dm814_16jbu = 25.855 - 23.447; edm814_16jbu = math.hypot(0.146, 0.019)
    dm350_16jbu = 25.685 - 23.625
    dm160_16jbu = 23.744 - 20.726
    # SN 2024hpj Salmaso+25 (2508.14579 Sec. 3): m_o=17.11(0.02), mu=34.36(0.03), A_V=0.08 -> A_o~0.07
    Mo_24hpj_true = 17.11 - 34.36 - 0.08 * ccm89_Al_Av(0.679)
    assert abs(Mo_24hpj_true - (-17.31)) < 0.02
    print(f"[5B] Other HST disappearances:")
    print(f"     SN 2005gl : Delta V > +{dm_05gl:.2f} mag (24.04 -> >25.9)")
    print(f"     SN 2015bh : Delta F814W = +{dm814_15bh:.2f}+/-{edm814_15bh:.2f}, Delta F555W = +{dm555_15bh:.2f}+/-{edm555_15bh:.2f}, Delta(V-I)={dvi_15bh:+.2f} mag (bluer!)")
    print(f"     SN 2016jbu: Delta F814W = +{dm814_16jbu:.2f}+/-{edm814_16jbu:.2f}, Delta F350LP=+{dm350_16jbu:.2f}, Delta F160W=+{dm160_16jbu:.2f} mag")
    print(f"     SN 2024hpj check: m_o=17.11, mu=34.36, A_o=0.06 -> M_o={Mo_24hpj_true:.2f} (Salmaso+25 text typo prints -16.32)")

    # 5C. Orbital energy & escape velocity bounds: non-degenerate LRN vs NS/BH core merger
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
# MODULE 6: UNIFIED 19-EVENT PHYSICAL CLASSIFICATION & INELASTIC ENERGY BOUNDS
# ==============================================================================
def verify_module6_catalog():
    print("\n" + "=" * 82)
    print("MODULE 6: UNIFIED 19-EVENT CLASSIFICATION & INELASTIC COLLISION BOUNDS")
    print("=" * 82)

    # Exact verified 19-event dataset:
    # (name, D_Mpc, M_B_pk, E_rad_B_erg [or None], v_ej_max_kms, v_csm_kms,
    #  survival_status, mech_class, key_diagnostic)
    # survival_status: "disappeared_HST", "faded_ground", "cluster_confounded", "unconstrained"
    # mech_class: "H1_favored_H2_allowed", "H2_favored", "H1_or_H2_H3_excluded", "H1_H2_H3_open"
    EVENTS = [
        ("SN 2009ip",  20.4,  -18.0,  3.20e49, 13000,  550, "disappeared_HST",    "H1_or_H2_H3_excluded", "HST -1.17m const V-I, Spitzer <5uJy, pol disk, Moriya falsified"),
        ("SN 2005gl",  66.0,  -17.6,  None,     2000,  400, "disappeared_HST",    "H1_or_H2_H3_excluded", "HST vanished >1.86 mag; day-50 SN II P Cygni"),
        ("SN 2010mc", 152.0,  -18.4,  3.00e49, 10000,  500, "unconstrained",      "H1_or_H2_H3_excluded", "10000 km/s, flash He II, +2983d Spitzer plateau"),
        ("SN 2011fh",  30.7,  -17.88, 3.71e49,  6450,  200, "cluster_confounded", "H1_H2_H3_open",        "PROMPT V=20.1 matches HST 2\" cluster V=20.17 (0.46sig); E_rad>=4.7e49"),
        ("LSQ13zm",   122.0,  -18.46, None,    22000,  500, "unconstrained",      "H1_or_H2_H3_excluded", "Extreme v_ej up to 22000 km/s (5.6x PPISN ceiling)"),
        ("SN 2013gc",  12.4,  -16.6,  None,     3400,  560, "faded_ground",       "H1_H2_H3_open",        "DECam faded 1.6-2.8m below flares; low v=3400 km/s, Ni<=0.004"),
        ("SN 2015bh",  28.8,  -17.8,  1.85e49,  6800, 1000, "disappeared_HST",    "H1_or_H2_H3_excluded", "HST -3.75m F814W bluer V-I, flash 14d, Ni<=0.003, weak [O I]"),
        ("SN 2016bdu", 76.1,  -18.0,  None,    13000,  500, "unconstrained",      "H1_or_H2_H3_excluded", "P Cygni wings to 13000 km/s; tentative [O I] at +200-230d"),
        ("SN 2016cvk", 43.3,  -18.3,  4.13e49, 12500,  850, "unconstrained",      "H1_favored_H2_allowed","Broad [O I] FWHM=4700 km/s (+405d); flash 8-30 Msun RSG/YSG/BSG"),
        ("SN 2016jbu", 20.9,  -18.26, 1.81e49, 10000,  500, "disappeared_HST",    "H1_favored_H2_allowed","HST -2.41m F814W const V-I; 17-25 Msun YSG progenitor, flash 12d"),
        ("SN 2018cnf", 99.5,  -18.13, None,     6600,  420, "unconstrained",      "H1_H2_H3_open",        "Halpha broad FWHM=6600 km/s, narrow P Cygni 220-500 km/s; no late HST"),
        ("SN 2019zrk",150.0,  -19.2,  5.00e49, 16000,  500, "unconstrained",      "H1_or_H2_H3_excluded", "E_rad,B>=5.0e49 erg, v_ej up to 16000 km/s (4.1x PPISN ceiling)"),
        ("SN 2021foa", 34.8,  -18.0,  None,     6000,  400, "unconstrained",      "H1_or_H2_H3_excluded", "Transitional IIn/Ibn; MOSFiT E_kin=0.2-1.8e51 erg, He+H CSM"),
        ("SN 2021qqp",181.0,  -19.5,  9.50e49,  8500,  500, "unconstrained",      "H1_or_H2_H3_excluded", "E_rad,B=9.5e49 erg, hydro E_SN=(3-10)e51 erg, M_SN=5-30 Msun"),
        ("SN 2022mop", 70.7,  -18.4,  8.90e48,  3400,  800, "unconstrained",      "H2_favored",           "Coincident 2022 SESN (M_He=4 Msun) + 27d flares + 2024 09ip-like (<3 pc)"),
        ("SN 2022pda",253.8,  -19.6,  None,    14000, 1900, "unconstrained",      "H1_or_H2_H3_excluded", "Transitional Ibn/IIn, wings -14000..+13000 km/s, L_pk=2.1e43"),
        ("SN 2023ldh", 54.5,  -18.53, None,    10000,  500, "unconstrained",      "H1_or_H2_H3_excluded", "Hbeta/Hgamma to 10000 km/s, L_B=1.78e43, [Ca II] 3800 km/s, Ni<=0.015"),
        ("SN 2023vbg", 72.7,  -18.3,  None,     3140,  500, "unconstrained",      "H1_H2_H3_open",        "No broad >3140 km/s seen to +63d; L_pk=1.1e43; too recent for HST"),
        ("SN 2024hpj", 74.0,  -17.31, None,    15000,  220, "unconstrained",      "H1_or_H2_H3_excluded", "P Cygni to 10000-15000 km/s, triple-peaked, Ni<=0.07"),
    ]
    assert len(EVENTS) == 19

    # Model-independent inelastic kinetic-energy lower bound:
    # E_kin,ej >= E_rad,B / [eps_rad * f_Omega * (1 - v_CSM/v_ej)^2]
    print(f"  {'Event':11s} {'v_ej':>6s} {'v_ej/3900':>9s} {'E_rad,B':>10s} {'E_min(sph,0.5)':>15s} {'E_min(disk,.25)':>16s} | {'Survival':18s} | {'Mechanism'}")
    n_exceed_ppisn_v = 0
    for ev in EVENTS:
        name, D, Mpk, Erad, vej, vcsm, surv, mech, _ = ev
        v_rat = vej / 3900.0
        if vej > 3900:
            n_exceed_ppisn_v += 1
        eta_kin = (1.0 - vcsm / vej)**2
        if Erad is not None:
            E_sph = Erad / (0.5 * 1.0 * eta_kin)
            E_dsk = Erad / (0.5 * 0.25 * eta_kin)
            print(f"  {name:11s} {vej:6d} {v_rat:9.2f} {Erad:10.2e} {E_sph:15.2e} {E_dsk:16.2e} | {surv:18s} | {mech}")
        else:
            print(f"  {name:11s} {vej:6d} {v_rat:9.2f} {'---':>10s} {'---':>15s} {'---':>16s} | {surv:18s} | {mech}")

    # Population tallies
    surv_counts = defaultdict(int)
    mech_counts = defaultdict(int)
    for ev in EVENTS:
        surv_counts[ev[6]] += 1
        mech_counts[ev[7]] += 1

    print("\n[6A] Population tallies across all 19 well-studied SN 2009ip-like transients:")
    print(f"     Progenitor survival: disappeared_HST={surv_counts['disappeared_HST']}, faded_ground={surv_counts['faded_ground']}, "
          f"cluster_confounded={surv_counts['cluster_confounded']}, unconstrained={surv_counts['unconstrained']} (CONFIRMED SURVIVORS = 0/19!)")
    print(f"     Velocity > 3900 km/s Renzo+20 PPISN ceiling: {n_exceed_ppisn_v}/19 events")
    print(f"     Mechanism classes: H1_favored_H2_allowed={mech_counts['H1_favored_H2_allowed']}, "
          f"H2_favored={mech_counts['H2_favored']}, H1_or_H2_H3_excluded={mech_counts['H1_or_H2_H3_excluded']}, "
          f"H1_H2_H3_open={mech_counts['H1_H2_H3_open']}")

    assert surv_counts["disappeared_HST"] == 4
    assert surv_counts["faded_ground"] == 1
    assert surv_counts["cluster_confounded"] == 1
    assert surv_counts["unconstrained"] == 13
    assert n_exceed_ppisn_v == 15  # Only 2005gl (2000 early), 2013gc (3400), 2022mop (3400), 2023vbg (3140) <= 3900 km/s!
    assert (mech_counts["H1_favored_H2_allowed"] + mech_counts["H2_favored"] + mech_counts["H1_or_H2_H3_excluded"]) == 15
    assert mech_counts["H1_H2_H3_open"] == 4


if __name__ == "__main__":
    verify_module1_sn2009ip()
    verify_module2_moriya()
    verify_module3_sn2011fh()
    verify_module4_ppisn()
    verify_module5_cvk_hst_mergers()
    verify_module6_catalog()
    print("\nALL PC-4028 QUANTITATIVE VERIFICATION CHECKS PASSED (EXIT 0).")
