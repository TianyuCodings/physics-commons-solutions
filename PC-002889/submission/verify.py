#!/usr/bin/env python3
"""
Standalone verification script for PC-002889 (PC-2889):
"Do early Milky Way r-process abundances require an additional prompt source?"

Dependencies: Python 3 stdlib, numpy, scipy ONLY. Zero network or external file I/O.
Reproduces all primary catalog statistics, equations, bounds, sensitivity surfaces,
convergence checks, per-DTD/per-kick halo inferences, C_SFH ranges, and unified
5-gate prompt-site feasibility tests reported in SOLUTION.md and CHANGES.md.
Exits 0 if and only if all quantitative assertions pass.
"""
import time
import numpy as np
from scipy import integrate, optimize, stats
from scipy.special import erf

T_START = time.time()

# ==============================================================================
# EMBEDDED VERBATIM PRIMARY OBSERVATIONAL CATALOGS
# ==============================================================================
# Battistini & Bensby (2016, J/A+A/586/A49/abundances) crossmatched with
# Bensby et al. (2014, J/A+A/562/A71/tablec3). Format: (Fe/H, Eu/Fe, Mg/Fe, Age_Gyr), N=378
BB16_B14_DATA = [
    (-0.59, 0.37, 0.29, 11.8), (0.18, -0.07, 0.11, 7.7), (0.12, -0.06, -0.01, 6.4), (0.03, -0.04, 0.08, 7.9), (-0.64, 0.32, 0.41, 14.6),
    (-0.54, 0.24, 0.13, 10.2), (-0.3, 0.03, 0.19, 3.6), (0.34, 0.12, 0.02, 1.5), (0.19, -0.06, 0.08, 3.7), (-0.55, 0.36, 0.24, 4.6),
    (-0.15, 0.16, 0.27, 9.2), (-0.38, 0.26, 0.12, 5.3), (-0.24, 0.12, 0.21, 6.7), (-0.29, 0.25, 0.26, 13.2), (-0.59, 0.54, 0.27, 12.8),
    (0.16, -0.08, 0.03, 8.7), (-0.26, 0.17, 0.12, 13.1), (-0.32, 0.26, 0.21, 13.1), (-0.35, 0.19, 0.04, 4.9), (-0.06, 0.1, 0.16, 4.0),
    (0.12, -0.03, 0.11, 4.1), (-0.29, 0.05, 0.06, 5.6), (0.0, 0.01, 0.11, 4.0), (-0.11, 0.08, 0.02, 9.3), (0.04, 0.09, 0.08, 6.9),
    (-0.08, 0.19, 0.24, 14.6), (-0.44, 0.31, 0.26, 13.1), (0.22, -0.02, 0.0, 4.2), (-0.5, 0.22, 0.29, 10.2), (-0.62, 0.32, 0.38, 10.2),
    (0.2, -0.08, 0.12, 4.5), (0.04, 0.05, 0.04, 8.7), (-0.61, 0.47, 0.26, 14.6), (0.0, 0.04, 0.0, 5.6), (-0.23, 0.15, 0.23, 9.8),
    (-0.3, 0.15, 0.15, 3.3), (-0.33, 0.15, 0.18, 3.7), (0.1, -0.06, 0.08, 5.8), (-0.28, 0.25, 0.24, 11.6), (0.04, 0.06, 0.14, 9.6),
    (-0.28, 0.32, 0.14, 13.1), (-0.05, 0.13, 0.14, 10.4), (0.08, -0.04, 0.1, 5.4), (-0.01, 0.13, 0.0, 6.7), (0.03, 0.37, 0.27, 2.4),
    (-0.12, 0.18, 0.01, 4.2), (-0.36, 0.23, 0.33, 14.6), (-0.06, 0.02, 0.06, 13.1), (-0.45, 0.35, 0.19, 4.3), (0.12, -0.12, 0.12, 6.2),
    (-0.23, 0.18, 0.18, 5.1), (-0.14, 0.11, 0.08, 10.2), (-0.7, 0.24, 0.37, 9.1), (-0.13, 0.0, 0.11, 6.0), (0.03, 0.04, 0.02, 6.7),
    (-0.18, 0.07, 0.09, 14.6), (-0.69, 0.44, 0.37, 12.5), (-0.26, 0.29, 0.13, 7.9), (0.07, 0.17, 0.09, 2.7), (-0.45, 0.31, 0.38, 14.7),
    (-0.06, 0.16, 0.08, 3.7), (0.08, -0.1, 0.08, 6.1), (-0.44, 0.32, 0.26, 9.4), (-0.57, 0.37, 0.32, 14.7), (-0.43, 0.34, 0.27, 11.7),
    (-0.05, 0.21, 0.18, 9.4), (-0.54, 0.27, 0.39, 11.7), (-0.81, 0.47, 0.35, 6.4), (0.2, -0.12, 0.02, 7.7), (0.16, 0.05, 0.2, 1.3),
    (-0.13, 0.18, 0.07, 7.5), (-0.93, 0.48, 0.37, 14.8), (-0.52, 0.44, 0.14, 3.6), (-0.16, 0.27, 0.14, 10.2), (-0.46, 0.48, 0.32, 12.1),
    (-0.32, 0.28, 0.31, 12.9), (-0.11, 0.06, -0.05, 4.6), (0.22, -0.01, -0.03, 8.7), (-0.15, 0.15, 0.15, 7.1), (0.08, 0.07, 0.01, 6.9),
    (0.02, 0.09, -0.06, 3.0), (0.15, 0.11, 0.01, 7.6), (-0.35, 0.38, 0.24, 11.0), (0.06, 0.02, -0.03, 4.3), (-0.13, 0.08, 0.17, 6.4),
    (-0.22, 0.28, 0.14, 14.6), (0.22, 0.17, -0.02, 0.4), (-0.34, 0.17, 0.12, 3.9), (-0.28, 0.28, 0.19, 13.1), (0.0, 0.21, 0.07, 1.7),
    (-0.23, 0.11, 0.07, 13.1), (-0.4, 0.28, 0.22, 6.2), (-0.88, 0.52, 0.38, 11.7), (-0.07, 0.03, 0.18, 2.8), (-0.17, 0.19, 0.17, 11.7),
    (-0.16, 0.17, 0.13, 14.8), (-0.33, 0.17, 0.18, 13.1), (0.07, -0.01, -0.02, 6.4), (0.05, 0.03, 0.15, 8.4), (-0.57, 0.39, 0.36, 8.6),
    (-0.06, 0.0, 0.2, 10.6), (-0.44, 0.2, 0.21, 4.7), (-0.26, 0.24, 0.24, 8.2), (0.04, 0.14, 0.13, 9.1), (-0.64, 0.56, 0.34, 3.2),
    (-0.68, 0.32, 0.37, 13.3), (-0.62, 0.33, 0.36, 13.0), (-0.24, 0.35, 0.18, 10.4), (-0.25, 0.18, 0.18, 10.5), (-0.04, 0.1, 0.06, 3.3),
    (-0.04, 0.23, 0.16, 4.5), (-0.96, 0.51, 0.17, 12.6), (-0.26, 0.1, 0.18, 4.6), (-0.35, 0.29, 0.23, 14.6), (-0.44, 0.3, 0.27, 14.6),
    (-0.52, 0.22, 0.21, 8.7), (-0.2, 0.16, 0.08, 7.9), (-0.95, 0.48, 0.44, 14.1), (-0.84, 0.42, 0.31, 11.1), (-0.33, 0.22, 0.08, 10.2),
    (-0.89, 0.45, 0.4, 14.8), (-0.35, 0.43, 0.32, 7.2), (-0.05, 0.17, 0.1, 9.7), (-0.19, 0.05, 0.12, 9.4), (-0.84, 0.46, 0.35, 14.6),
    (-0.32, 0.28, 0.29, 11.3), (-0.04, 0.09, 0.11, 4.9), (-0.03, 0.12, 0.02, 8.0), (-0.33, 0.3, 0.19, 11.3), (-0.03, 0.15, 0.11, 8.1),
    (0.12, -0.02, 0.07, 4.1), (0.14, 0.08, 0.03, 5.2), (-0.23, 0.24, 0.13, 9.1), (0.14, 0.15, 0.03, 3.5), (-0.18, 0.31, 0.31, 5.5),
    (-0.63, 0.48, 0.38, 13.5), (-0.27, 0.17, 0.25, 6.7), (-0.47, 0.35, 0.24, 7.3), (-0.08, 0.14, 0.13, 14.6), (-0.5, 0.34, 0.27, 2.9),
    (0.11, 0.14, 0.06, 4.5), (-0.21, 0.22, 0.21, 14.8), (-0.38, 0.2, 0.09, 7.2), (-0.71, 0.35, 0.41, 4.8), (-0.41, 0.34, 0.4, 9.9),
    (0.07, 0.09, 0.02, 4.0), (-0.52, 0.32, 0.35, 11.7), (-0.28, 0.23, 0.13, 4.8), (-0.55, 0.45, 0.44, 11.2), (-0.43, 0.43, 0.26, 6.1),
    (-0.39, 0.3, 0.27, 12.8), (-0.8, 0.29, 0.38, 14.6), (0.21, 0.04, -0.01, 3.7), (-1.06, 0.41, 0.43, 14.7), (-0.42, 0.27, 0.17, 6.4),
    (-0.12, -0.02, 0.05, 7.9), (-0.68, 0.34, 0.22, 5.6), (-0.35, 0.08, 0.24, 5.7), (-0.41, 0.17, 0.23, 12.4), (-0.35, 0.09, 0.2, 6.3),
    (-1.14, 0.4, 0.4, 13.1), (-0.84, 0.47, 0.37, 14.6), (-0.86, 0.33, 0.22, 11.6), (-0.73, 0.31, 0.38, 11.4), (0.11, -0.08, 0.05, 3.0),
    (-0.44, 0.29, 0.31, 14.6), (0.1, 0.03, 0.07, 7.5), (-1.25, 0.5, 0.38, 8.9), (-0.58, 0.27, 0.23, 3.9), (-0.45, 0.26, 0.23, 13.1),
    (-0.62, 0.19, 0.26, 14.6), (-0.63, 0.25, 0.33, 13.0), (-0.7, 0.22, 0.27, 9.8), (0.0, -0.09, 0.09, 6.6), (-0.13, 0.3, 0.1, 11.0),
    (0.07, -0.01, 0.01, 5.2), (-0.02, 0.13, -0.01, 4.0), (-0.64, 0.28, 0.41, 8.1), (-0.05, -0.12, 0.01, 6.4), (-0.65, 0.32, 0.3, 11.9),
    (-0.59, 0.41, 0.32, 9.1), (0.09, -0.14, 0.02, 6.8), (-0.67, 0.28, 0.3, 14.6), (-0.75, 0.35, 0.39, 13.0), (-0.35, 0.16, 0.27, 6.7),
    (-0.62, 0.44, 0.18, 4.5), (-0.35, 0.19, 0.17, 13.1), (-0.56, 0.32, 0.19, 4.6), (-1.51, 0.39, 0.46, 13.0), (-0.11, 0.01, 0.1, 8.3),
    (-0.81, 0.37, 0.31, 14.7), (-0.81, 0.44, 0.42, 10.9), (0.06, 0.05, -0.02, 5.0), (-0.19, 0.0, 0.15, 14.7), (-0.46, 0.29, 0.37, 2.5),
    (-0.32, 0.22, 0.19, 8.7), (-0.66, 0.32, 0.23, 5.1), (-0.64, 0.24, 0.23, 7.5), (-0.07, 0.12, 0.15, 4.5), (-0.16, 0.26, 0.09, 8.9),
    (0.08, 0.18, 0.09, 3.0), (-0.88, 0.55, 0.4, 14.3), (0.22, -0.02, -0.05, 4.9), (-0.91, 0.41, 0.43, 14.4), (-0.47, 0.35, 0.28, 12.1),
    (-0.11, 0.18, 0.12, 7.5), (-0.08, 0.02, 0.05, 13.1), (-0.27, 0.28, 0.28, 10.2), (-1.03, 0.45, 0.44, 14.7), (0.37, -0.07, -0.03, 2.1),
    (0.07, 0.06, 0.07, 3.8), (-0.33, 0.31, 0.18, 4.7), (-0.06, 0.05, 0.09, 7.5), (0.07, -0.05, 0.06, 9.3), (-0.09, 0.12, 0.2, 10.0),
    (-0.7, 0.27, 0.33, 14.6), (-0.7, 0.39, 0.3, 10.3), (-0.01, 0.03, -0.05, 1.9), (0.01, -0.04, 0.08, 13.1), (-0.31, 0.33, 0.14, 6.4),
    (-0.58, 0.1, 0.39, 10.8), (-0.5, 0.62, 0.38, 13.0), (-0.44, 0.25, 0.09, 4.9), (-0.03, 0.06, 0.06, 11.8), (-0.32, 0.24, 0.31, 8.6),
    (-0.55, 0.29, 0.2, 7.6), (0.07, -0.06, 0.03, 13.9), (-0.08, 0.13, -0.05, 13.1), (-0.3, 0.26, 0.12, 7.4), (-0.49, 0.34, 0.27, 8.7),
    (-0.17, 0.06, 0.11, 8.4), (-0.07, 0.09, 0.03, 6.9), (-0.35, 0.36, 0.09, 3.0), (-0.29, 0.28, 0.28, 11.9), (0.14, 0.17, -0.13, 0.5),
    (-0.23, 0.18, 0.09, 4.6), (-0.25, 0.35, 0.25, 5.4), (-0.39, 0.35, 0.22, 10.1), (-0.5, 0.51, 0.25, 8.7), (-0.08, 0.07, 0.01, 11.6),
    (-0.39, 0.1, 0.07, 6.4), (-0.13, -0.04, 0.16, 3.6), (0.1, 0.04, -0.02, 7.6), (-0.81, 0.41, 0.34, 14.8), (0.03, 0.09, 0.01, 9.7),
    (-0.23, 0.14, 0.16, 3.2), (0.13, 0.05, 0.1, 10.5), (-0.03, 0.05, 0.04, 4.8), (-0.33, 0.2, 0.11, 5.5), (-0.12, 0.08, 0.1, 6.0),
    (0.11, -0.04, 0.06, 13.1), (0.02, -0.01, 0.04, 7.5), (-1.34, 0.51, 0.34, 14.6), (-0.4, 0.28, 0.25, 8.7), (-0.02, 0.07, 0.02, 6.9),
    (0.01, -0.04, -0.01, 8.7), (0.06, 0.1, 0.03, 3.7), (0.05, 0.05, 0.0, 3.9), (-0.08, 0.08, 0.05, 6.9), (-0.53, 0.32, 0.3, 9.5),
    (-0.5, 0.24, 0.15, 6.6), (-0.14, 0.23, 0.2, 13.1), (0.27, -0.17, 0.1, 11.6), (-0.47, 0.34, 0.29, 10.8), (0.19, 0.09, 0.0, 2.0),
    (-0.26, 0.06, 0.22, 14.6), (-0.2, 0.23, 0.01, 2.1), (-0.27, 0.31, 0.14, 9.7), (0.2, -0.29, -0.17, 13.1), (-0.29, 0.17, 0.05, 11.6),
    (0.11, -0.01, -0.02, 6.4), (-0.21, 0.28, 0.23, 10.5), (-0.69, 0.41, 0.36, 14.6), (0.07, -0.1, 0.08, 4.4), (-0.1, 0.06, 0.13, 4.7),
    (-0.56, 0.37, 0.24, 11.8), (-0.07, 0.06, 0.08, 10.2), (0.15, -0.01, 0.01, 9.1), (-0.62, 0.21, 0.13, 5.4), (-0.17, 0.21, 0.18, 10.0),
    (-0.17, 0.38, -0.03, 5.1), (-0.22, 0.3, 0.19, 10.2), (-0.02, 0.07, -0.04, 4.6), (0.13, -0.04, 0.09, 10.2), (0.11, 0.04, 0.05, 10.2),
    (-0.23, 0.24, 0.22, 13.8), (-0.03, 0.09, -0.07, 4.9), (0.11, -0.05, -0.04, 8.7), (0.12, 0.02, -0.04, 1.6), (-0.49, 0.32, 0.15, 3.5),
    (0.06, 0.06, 0.11, 11.6), (-0.37, 0.3, 0.32, 14.2), (-0.22, 0.31, 0.21, 9.7), (-0.29, 0.18, 0.1, 6.8), (-0.53, 0.28, 0.17, 14.6),
    (0.03, 0.01, 0.07, 8.1), (0.24, -0.01, -0.1, 4.9), (-0.01, 0.03, 0.04, 9.4), (0.13, -0.22, 0.02, 5.8), (-1.05, 0.52, 0.44, 12.7),
    (-0.48, 0.22, 0.18, 11.6), (-0.25, 0.13, 0.04, 8.7), (0.11, -0.07, -0.03, 10.2), (-0.25, 0.13, 0.13, 9.6), (-0.04, 0.02, 0.02, 5.4),
    (-0.32, 0.24, 0.28, 14.2), (-0.66, 0.37, 0.35, 12.9), (0.14, -0.08, 0.08, 5.0), (-0.26, 0.08, 0.15, 11.2), (-0.29, 0.16, 0.16, 4.0),
    (0.11, -0.05, 0.12, 4.1), (0.04, -0.01, 0.01, 3.0), (-0.01, 0.09, -0.09, 3.1), (0.15, -0.05, 0.06, 4.0), (-0.44, 0.14, 0.16, 7.2),
    (-0.51, 0.1, 0.21, 10.2), (-1.08, 0.42, 0.41, 13.1), (-0.04, 0.06, 0.11, 4.4), (-0.21, 0.21, 0.16, 1.9), (0.06, 0.09, 0.11, 8.4),
    (0.23, -0.14, 0.05, 5.1), (-0.2, 0.07, 0.14, 4.3), (0.16, -0.15, 0.02, 5.6), (0.01, 0.01, 0.16, 10.4), (0.08, 0.03, -0.06, 3.9),
    (-0.2, 0.12, 0.07, 10.2), (-0.24, 0.11, 0.12, 5.8), (-0.77, 0.46, 0.37, 11.0), (-0.45, 0.28, 0.16, 4.9), (-0.24, 0.14, 0.16, 3.3),
    (-0.34, 0.34, 0.3, 13.1), (-0.42, 0.25, 0.1, 6.6), (-0.31, 0.17, 0.14, 7.9), (-0.08, 0.07, 0.0, 8.8), (-0.11, 0.11, 0.1, 5.5),
    (0.13, -0.06, 0.03, 10.2), (0.01, -0.01, 0.05, 3.4), (-0.08, 0.05, 0.08, 3.4), (0.19, 0.13, 0.06, 8.7), (-0.14, 0.04, 0.14, 6.3),
    (0.24, 0.06, 0.02, 4.9), (-0.2, 0.17, 0.02, 7.9), (-0.13, 0.06, 0.13, 3.6), (-0.14, 0.16, 0.04, 5.6), (-0.27, 0.21, 0.21, 14.7),
    (-0.27, 0.11, 0.23, 9.2), (-0.09, 0.22, 0.05, 1.8), (-0.26, 0.11, 0.15, 4.3), (0.02, 0.07, 0.03, 4.7), (-0.34, 0.31, 0.28, 9.6),
    (-0.48, 0.37, 0.34, 13.1), (-0.37, 0.16, 0.1, 11.6), (-0.14, 0.2, 0.03, 10.3), (-0.06, 0.12, 0.06, 6.5), (-0.28, 0.13, 0.07, 10.2),
    (-0.28, 0.2, 0.28, 7.9), (-0.12, 0.07, 0.1, 5.0), (-0.14, 0.09, -0.02, 9.5), (-0.24, 0.16, 0.23, 9.3), (0.04, 0.04, 0.06, 8.2),
    (-0.05, -0.01, 0.05, 4.6), (-0.14, 0.12, 0.01, 8.1), (-0.05, 0.06, -0.02, 4.9), (-0.29, 0.11, 0.12, 6.9), (-0.14, 0.07, 0.18, 4.8),
    (-0.08, 0.04, 0.18, 3.9), (0.0, 0.13, 0.11, 10.2), (-0.03, 0.03, 0.06, 5.5), (-0.11, 0.15, 0.08, 2.5), (0.01, 0.06, 0.03, 2.9),
    (0.25, -0.06, 0.04, 8.7), (-0.52, 0.34, 0.14, 5.6), (-0.08, 0.05, 0.0, 7.0), (-0.37, 0.21, 0.19, 14.6), (0.02, 0.07, 0.03, 7.2),
    (0.16, -0.06, -0.01, 5.7), (0.2, -0.06, -0.03, 8.7), (-0.38, 0.17, 0.19, 3.2),
]

# Deduplicated RPA DR1 (J/ApJ/858/92) + DR3 (J/ApJ/898/150) + DR4 (2007.00749 datafile5.txt) at [Fe/H] < -2.5
# Format: (Fe/H, is_upper_limit, Eu/Fe), N=179
RPA_MP_DATA = [
    (-4.12, 1, 0.8), (-4.04, 0, 0.5), (-4.0, 1, 0.31), (-3.75, 1, 0.55), (-3.5, 1, 0.3), (-3.42, 0, 0.4),
    (-3.39, 1, 0.0), (-3.36, 0, 0.12), (-3.31, 1, 0.6), (-3.3, 0, 0.2), (-3.22, 1, 0.8), (-3.21, 1, -0.1),
    (-3.13, 0, 0.69), (-3.09, 0, 1.8), (-3.09, 1, 0.0), (-3.08, 1, -0.2), (-3.08, 1, 0.0), (-3.07, 1, 0.1),
    (-3.05, 1, 0.1), (-3.05, 1, 0.5), (-3.04, 0, 0.52), (-3.02, 0, -0.07), (-3.02, 0, 0.49), (-3.01, 0, 0.72),
    (-3.0, 0, -0.14), (-2.99, 0, 0.2), (-2.99, 1, 0.2), (-2.98, 0, 0.4), (-2.98, 1, 0.8), (-2.97, 0, 0.84),
    (-2.96, 0, 0.9), (-2.94, 0, 0.09), (-2.94, 0, 0.2), (-2.94, 0, 2.2), (-2.93, 0, 0.2), (-2.93, 1, 0.3),
    (-2.93, 1, 1.14), (-2.92, 0, -0.2), (-2.91, 0, 0.54), (-2.91, 0, 0.54), (-2.91, 1, -0.28), (-2.9, 0, 0.58),
    (-2.9, 1, 0.15), (-2.89, 1, -0.35), (-2.89, 1, 0.0), (-2.88, 0, 0.3), (-2.88, 0, 0.4), (-2.88, 1, 0.0),
    (-2.87, 0, 0.11), (-2.87, 0, 0.42), (-2.87, 1, 0.2), (-2.85, 0, 0.1), (-2.85, 0, 0.7), (-2.84, 0, 0.1),
    (-2.84, 0, 0.2), (-2.84, 1, 0.5), (-2.83, 0, 1.7), (-2.83, 1, 0.6), (-2.82, 0, -0.06), (-2.82, 0, 0.17),
    (-2.82, 0, 0.22), (-2.81, 0, -0.39), (-2.81, 0, 0.28), (-2.81, 0, 0.31), (-2.81, 0, 0.35), (-2.81, 0, 0.58),
    (-2.81, 0, 1.76), (-2.81, 1, 0.05), (-2.8, 0, 0.4), (-2.8, 0, 0.62), (-2.8, 1, -0.38), (-2.79, 0, 0.04),
    (-2.79, 0, 0.26), (-2.79, 0, 0.6), (-2.79, 0, 1.61), (-2.78, 0, 0.0), (-2.78, 0, 0.13), (-2.78, 0, 0.35),
    (-2.78, 0, 0.46), (-2.78, 0, 0.48), (-2.78, 1, -0.35), (-2.78, 1, 0.0), (-2.76, 0, 0.0), (-2.76, 0, 0.2),
    (-2.76, 0, 1.32), (-2.76, 1, -0.4), (-2.75, 0, -0.05), (-2.75, 0, 0.34), (-2.75, 1, -0.12), (-2.74, 0, -0.01),
    (-2.74, 0, 0.11), (-2.74, 0, 0.3), (-2.73, 0, 0.02), (-2.73, 0, 0.13), (-2.73, 0, 0.32), (-2.73, 0, 0.46),
    (-2.73, 0, 0.52), (-2.73, 0, 0.55), (-2.73, 0, 0.77), (-2.72, 0, 0.3), (-2.71, 0, 0.29), (-2.71, 0, 0.5),
    (-2.71, 0, 0.5), (-2.71, 0, 0.8), (-2.71, 0, 1.45), (-2.7, 0, 0.37), (-2.69, 0, -0.63), (-2.69, 1, -0.4),
    (-2.69, 1, 0.2), (-2.68, 0, 0.1), (-2.68, 0, 0.55), (-2.68, 1, 0.5), (-2.67, 0, -0.45), (-2.67, 0, 0.2),
    (-2.67, 0, 0.67), (-2.66, 0, -0.05), (-2.65, 0, 0.33), (-2.64, 0, -0.28), (-2.64, 0, 0.05), (-2.64, 0, 0.61),
    (-2.64, 1, -0.3), (-2.64, 1, 0.05), (-2.63, 0, 0.02), (-2.63, 0, 0.4), (-2.63, 0, 0.45), (-2.63, 0, 0.5),
    (-2.63, 0, 0.55), (-2.63, 0, 0.62), (-2.62, 0, 0.28), (-2.62, 0, 0.6), (-2.62, 1, 0.2), (-2.61, 0, -0.2),
    (-2.61, 0, 0.0), (-2.61, 0, 0.11), (-2.61, 0, 0.3), (-2.61, 0, 0.9), (-2.61, 1, -0.3), (-2.61, 1, -0.15),
    (-2.61, 1, 0.12), (-2.6, 0, 0.16), (-2.6, 0, 0.5), (-2.6, 0, 0.88), (-2.6, 1, 0.2), (-2.59, 0, -0.15),
    (-2.59, 0, -0.01), (-2.59, 0, 0.04), (-2.59, 0, 0.18), (-2.58, 0, 0.47), (-2.58, 0, 0.73), (-2.58, 1, -0.1),
    (-2.58, 1, 0.7), (-2.57, 0, -0.3), (-2.57, 0, 0.26), (-2.57, 0, 0.38), (-2.57, 0, 0.5), (-2.57, 0, 0.57),
    (-2.57, 0, 1.1), (-2.56, 0, -0.26), (-2.56, 0, 0.2), (-2.56, 0, 0.38), (-2.56, 0, 0.74), (-2.55, 0, 0.33),
    (-2.55, 0, 0.36), (-2.55, 0, 0.55), (-2.54, 0, 0.87), (-2.54, 0, 0.89), (-2.53, 0, 0.12), (-2.53, 0, 0.2),
    (-2.53, 0, 0.48), (-2.53, 0, 0.56), (-2.53, 0, 1.28), (-2.53, 1, -0.05), (-2.52, 0, 0.46), (-2.52, 0, 0.56),
    (-2.52, 0, 0.56), (-2.51, 0, 0.02), (-2.51, 0, 0.06), (-2.51, 0, 0.4), (-2.51, 0, 0.59),
]

# Maoz & Nakar (2024, arXiv:2406.08630, Table 1): 18 Galactic rMSP DNS systems
DNS_18 = [
    ("J1946+2052", 0.045, 0.30, False), ("J1757-1854", 0.076, 0.13, False),
    ("J0737-3039", 0.086, 0.20, False), ("B1913+16",   0.30,  0.11, False),
    ("J1913+1102", 0.47,  2.70, False), ("J0509+3801", 0.58,  0.15, False),
    ("J1756-2251", 1.7,   0.44, False), ("B1534+12",   2.7,   0.25, False),
    ("J1208-5936", 7.2,   11.2, True),  ("J1829+2456", 55.0,  12.3, False),
    ("J1759+5036", 177.0, 11.5, False), ("J1325-6253", 189.0, 11.3, False),
    ("J1411-2551", 466.0, 10.3, False), ("J0453+1559", 1450., 3.90, False),
    ("J1811-1736", 1800., 1.83, False), ("J1518+4904", 8840., 23.8, False),
    ("J1018-1523", 1e4,   12.0, False), ("J1930-1852", 5e5,   0.16, False),
]

# ==============================================================================
# SOLAR & PHYSICAL CONSTANTS (Asplund+2009 / Sneden+2008 / Fishbach+2026)
# ==============================================================================
X_H_SUN = 0.7381
A_FE, A_EU, A_MG = 55.845, 151.964, 24.305
X_FE_SUN = X_H_SUN * 10.0**(7.50 - 12.0) * (A_FE / 1.00794)
X_EU_SUN = X_H_SUN * 10.0**(0.52 - 12.0) * (A_EU / 1.00794)
X_MG_SUN = X_H_SUN * 10.0**(7.60 - 12.0) * (A_MG / 1.00794)
R_FRAC_EU = 0.942  # Sneden+2008 solar r-process Eu fraction
X_EU_R_SUN = R_FRAC_EU * X_EU_SUN
EU_OVER_FE_SUN = X_EU_SUN / X_FE_SUN  # 2.8494e-7

# Fishbach, Ji, Fong & Wu (2026, arXiv:2604.05059) MW heavy-r (Z>=56) inventory
X_R_HEAVY = 3.18e-8
SIG_X_R_HEAVY = 0.70e-8
M_STAR_MW = 5.4e10
M_BAR_EQ_CGM = 2.2 * M_STAR_MW     # 11.88e10 M_sun (stars + 20% ISM + 100% CGM)
M_BAR_EQ_NOCGM = 1.2 * M_STAR_MW   # 6.48e10 M_sun (stars + 20% ISM)
M_R_MW_CGM = M_BAR_EQ_CGM * X_R_HEAVY          # 3777.8 M_sun
SIG_M_R_CGM = M_BAR_EQ_CGM * SIG_X_R_HEAVY     # 831.6 M_sun
M_R_MW_NOCGM = M_BAR_EQ_NOCGM * X_R_HEAVY      # 2060.6 M_sun
SIG_M_R_NOCGM = M_BAR_EQ_NOCGM * SIG_X_R_HEAVY # 453.6 M_sun
F_EU_IN_HEAVY = X_EU_R_SUN / X_R_HEAVY         # 0.010915
N_MWEG = 1.16e-2                               # Mpc^-3
TAU_GAL = 13.0                                 # Gyr
MR_PREF = (100e-9 / N_MWEG) * (TAU_GAL * 1e9) * 0.01  # 1120.69 M_sun

# Perley+2020 (arXiv:2009.01242, ZTF BTS) local CCSN rate
R_CCSN_0 = 1.01e5  # Gpc^-3 yr^-1 (+0.50/-0.35 e5)
Y_FE_CC = 0.070    # M_sun Fe / CCSN
Y_FE_IA = 0.700    # M_sun Fe / SN Ia
Z90 = float(stats.norm.ppf(0.95))

assert abs(EU_OVER_FE_SUN - 2.8494e-7) < 1e-10
assert abs(MR_PREF - 1120.69) < 0.05
assert abs(M_R_MW_CGM - 3777.8) < 1.0
assert abs(M_R_MW_NOCGM - 2060.6) < 1.0

# ==============================================================================
# STEP 0: VERIFY EMBEDDED PRIMARY CATALOG STATISTICS (BB16+B14 & RPA DR1+3+4)
# ==============================================================================
print("=" * 84)
print("STEP 0: VERBATIM PRIMARY CATALOG VERIFICATION")
print("=" * 84)
bb = np.array(BB16_B14_DATA, dtype=float)
bb_feh, bb_eufe, bb_mgfe, bb_age = bb[:, 0], bb[:, 1], bb[:, 2], bb[:, 3]
bb_eumg = bb_eufe - bb_mgfe
assert len(bb) == 378

s_eufe = float(np.polyfit(bb_feh, bb_eufe, 1)[0])
s_mgfe = float(np.polyfit(bb_feh, bb_mgfe, 1)[0])
s_eumg = float(np.polyfit(bb_feh, bb_eumg, 1)[0])
rng0 = np.random.default_rng(42)
boot_eumg = np.array([np.polyfit(bb_feh[idx], bb_eumg[idx], 1)[0]
                      for idx in (rng0.integers(0, len(bb), len(bb)) for _ in range(5000))])
eumg_lo, eumg_hi = np.percentile(boot_eumg, [2.5, 97.5])
p_eumg_pos = float(np.mean(boot_eumg > 0.0))

m_age = (bb_age > 0.0) & (bb_age <= 14.0)
s_age = float(np.polyfit(bb_age[m_age], bb_eumg[m_age], 1)[0])
boot_age = np.array([np.polyfit(bb_age[m_age][idx], bb_eumg[m_age][idx], 1)[0]
                     for idx in (rng0.integers(0, m_age.sum(), m_age.sum()) for _ in range(5000))])
age_lo, age_hi = np.percentile(boot_age, [2.5, 97.5])
med_thick = float(np.median(bb_eumg[m_age & (bb_age > 9.0)]))
med_thin = float(np.median(bb_eumg[m_age & (bb_age < 7.0)]))

print(f"BB16+Bensby14 (N={len(bb)}): d[Eu/Fe]/d[Fe/H]={s_eufe:+.4f}, d[Mg/Fe]/d[Fe/H]={s_mgfe:+.4f}")
print(f"  SN-Ia-free d[Eu/Mg]/d[Fe/H]={s_eumg:+.4f} (95% CI [{eumg_lo:+.4f}, {eumg_hi:+.4f}], P(>0)={p_eumg_pos:.5f})")
print(f"  SN-Ia-free d[Eu/Mg]/dAge={s_age:+.5f} dex/Gyr (95% CI [{age_lo:+.5f}, {age_hi:+.5f}], N={m_age.sum()}); Thick={med_thick:+.3f}, Thin={med_thin:+.3f}")
assert s_eumg < -0.08 and eumg_hi < -0.05 and p_eumg_pos < 1e-4

rpa_arr = np.array(RPA_MP_DATA, dtype=float)
rpa_feh, rpa_ul, rpa_eu = rpa_arr[:, 0], rpa_arr[:, 1].astype(bool), rpa_arr[:, 2]
assert len(rpa_arr) == 179 and int((~rpa_ul).sum()) == 134 and int(rpa_ul.sum()) == 45

def km_left_censored(vals, is_ul):
    y = -np.asarray(vals, dtype=float)
    event = ~np.asarray(is_ul, dtype=bool)
    order = np.argsort(y)
    y, event = y[order], event[order]
    uniq = np.unique(y[event])
    S = 1.0
    xs, Fs = [], []
    for u in uniq:
        n_risk = np.sum(y >= u)
        d = np.sum((y == u) & event)
        S *= (1.0 - d / n_risk)
        xs.append(-u); Fs.append(S)
    xs = np.array(xs[::-1]); Fs = np.array(Fs[::-1])
    def qval(q):
        idx = np.searchsorted(Fs, q)
        return float(xs[min(idx, len(xs) - 1)])
    return qval(0.25), qval(0.50), qval(0.75)

rpa_q25, rpa_q50, rpa_q75 = km_left_censored(rpa_eu, rpa_ul)
rpa_iqr = rpa_q75 - rpa_q25
rpa_r1 = float(np.mean((~rpa_ul) & (rpa_eu >= 0.3) & (rpa_eu <= 0.7)))
rpa_r2 = float(np.mean((~rpa_ul) & (rpa_eu > 0.7)))
print(f"RPA DR1+DR3+DR4 [Fe/H]<-2.5 (N=179: 134 det, 45 UL): mean[Fe/H]={rpa_feh.mean():.2f}, "
      f"KM med={rpa_q50:+.3f}, Q25={rpa_q25:+.3f}, Q75={rpa_q75:+.3f}, IQR={rpa_iqr:.3f}, r-I={rpa_r1:.3f}, r-II={rpa_r2:.3f}")
assert abs(rpa_q50 - 0.260) < 0.005 and abs(rpa_iqr - 0.530) < 0.005

# ==============================================================================
# MODULE 1: GWTC-6.0 GLOBAL & DIFFERENTIAL-RETENTION HEAVY-r (Z>=56) BUDGET
# ==============================================================================
print("\n" + "=" * 84)
print("MODULE 1: GWTC-6.0 GLOBAL HEAVY-r (Z>=56) BUDGET OVER JUSTIFIED C_SFH INTERVAL")
print("=" * 84)

def sample_split_lognorm(q5, q50, q95, size, rng):
    z = rng.standard_normal(size)
    return np.where(z < 0, q50 * np.exp(z * np.log(q50 / q5) / Z90),
                           q50 * np.exp(z * np.log(q95 / q50) / Z90))

rng1 = np.random.default_rng(20261227)
N_MC = 200_000

# GWTC-6.0 Table 2 (arXiv:2612.23189): local z=0 rates in Gpc^-3 yr^-1
R_bns_def = sample_split_lognorm(3.9, 15.4, 45.5, N_MC, rng1)
R_bns_pix = sample_split_lognorm(6.0, 33.1, 107.7, N_MC, rng1)
R_nsbh_def = sample_split_lognorm(5.6, 13.6, 27.0, N_MC, rng1)
R_nsbh_pix = sample_split_lognorm(5.0, 13.8, 31.8, N_MC, rng1)
f_em_nsbh = rng1.uniform(0.0, 0.20, N_MC)
R_nsm_def = R_bns_def + f_em_nsbh * R_nsbh_def
R_nsm_pix = R_bns_pix + f_em_nsbh * R_nsbh_pix
R_nsm_pix_cap20 = R_bns_pix + 20.0

M_mw_cgm = np.clip(rng1.normal(M_R_MW_CGM, SIG_M_R_CGM, N_MC), 500.0, None)
M_mw_nocgm = np.clip(rng1.normal(M_R_MW_NOCGM, SIG_M_R_NOCGM, N_MC), 300.0, None)
nuc_fac = 10.0**(rng1.normal(0.0, 0.15, N_MC))  # An+2026 (2610.23395) 90% CI ~ +/-0.25 dex

R_cc_mc = sample_split_lognorm(6.6e4, 10.1e4, 15.1e4, N_MC, rng1)
eta_def = R_bns_def / R_cc_mc
eta_pix = R_bns_pix / R_cc_mc

assert abs(np.percentile(R_bns_def, 50) - 15.4) < 0.2
assert abs(np.percentile(R_bns_def, 95) - 45.5) < 0.5
assert abs(np.percentile(R_bns_pix, 50) - 33.1) < 0.3
assert abs(np.percentile(R_bns_pix, 95) - 107.7) < 1.0

R_TB26 = (1.0 / 300.0) * R_CCSN_0
p_def_tb = float(np.mean(R_bns_def >= R_TB26))
p_pix_tb = float(np.mean(R_bns_pix >= R_TB26))
print(f"GWTC-6.0 eta_BNS,0: Default med={np.median(eta_def):.3e} [{np.percentile(eta_def,5):.2e}, {np.percentile(eta_def,95):.2e}] | "
      f"PixelPop med={np.median(eta_pix):.3e} [{np.percentile(eta_pix,5):.2e}, {np.percentile(eta_pix,95):.2e}]")
print(f"Tsujimoto & Baba (2612.11926) A_NSM=1/300 -> R_BNS,0={R_TB26:.1f} Gpc^-3 yr^-1 "
      f"({R_TB26/15.4:.1f}x Def med, {R_TB26/45.5:.2f}x Def 90% up, {R_TB26/107.7:.2f}x Pix 90% up; P_Def={p_def_tb:.6f}, P_Pix={p_pix_tb:.5f})")
assert p_def_tb < 1e-4 and p_pix_tb < 2e-3

# Justified C_SFH grid derived in Module 2 below:
#   1.00 = constant-rate benchmark (reference only)
#   1.80..3.62 = Madau-Dickinson (2014) SFH convolved with all 7 DTDs (D1b=1.80, D1=2.01, D3=2.20, D4=2.55, D2=2.56, D2b=3.19, D5=3.62)
#   2.61 = calibrated MW SFH + POSYDON D3; 3.09 = calibrated MW SFH + Khadkikar GP med D2; 4.49 = calibrated MW SFH + Maoz-Nakar D5
C_GRID_MAIN = [1.00, 1.80, 2.00, 2.56, 2.61, 3.00, 3.09, 3.62, 4.49]
print(f"\n{'Rate Model':18s} | {'Budget':6s} | {'C_SFH':5s} | {'m_ej':5s} | {'f_nonBNS med [90% CI]':22s} | {'P(close)':8s} | {'Pi_req(50/95%)':14s}")
m1_results = {}
for mname, R_arr in [("Default CBC-6", R_bns_def), ("Default+EM_NSBH", R_nsm_def),
                     ("PixelPop", R_bns_pix), ("PixelPop+EM_NSBH", R_nsm_pix),
                     ("PixelPop+20NSBH", R_nsm_pix_cap20)]:
    for bname, M_arr in [("MW+CGM", M_mw_cgm), ("NoCGM", M_mw_nocgm)]:
        for C_sfh in C_GRID_MAIN:
            if bname == "NoCGM" and C_sfh not in [1.00, 1.80, 2.61, 3.00, 3.62]:
                continue
            if "EM_NSBH" in mname and (bname == "NoCGM" or C_sfh not in [1.80, 2.61, 3.62]):
                continue
            if mname == "PixelPop+20NSBH" and C_sfh not in [1.80, 2.61, 3.00, 3.62]:
                continue
            for mej in [0.005, 0.010, 0.020, 0.030]:
                if mej != 0.010 and not (bname == "MW+CGM" and C_sfh in [2.61, 3.00, 3.62] and mname in ["Default CBC-6", "PixelPop"]):
                    continue
                ratio = MR_PREF * (R_arr / 100.0) * (mej / 0.01) * C_sfh / M_arr
                f_non = np.clip(1.0 - ratio, 0.0, 1.0)
                q5, q50, q95 = np.percentile(f_non, [5, 50, 95])
                pc = float(np.mean(ratio >= 1.0))
                pi50, pi05 = np.percentile(M_arr / (MR_PREF * (R_arr / 100.0) * C_sfh), [50, 5])
                m1_results[(mname, bname, C_sfh, mej)] = (q50, q5, q95, pc, pi50, pi05)
                print(f"{mname:18s} | {bname:6s} | {C_sfh:5.2f} | {mej:5.3f} | {q50:.3f} [{q5:.3f}, {q95:.3f}]  | {pc:8.4f} | {pi50:5.2f}x / {pi05:4.2f}x")

print("\n--- With An+2026 (+/-0.25 dex) nuclear systematics (MW+CGM, m_ej=0.010) ---")
m1_an26 = {}
for mname, R_arr in [("Default+An26", R_bns_def), ("PixelPop+An26", R_bns_pix)]:
    for C_sfh in [1.80, 2.61, 3.00, 3.62]:
        ratio = MR_PREF * (R_arr / 100.0) * C_sfh * nuc_fac / M_mw_cgm
        q5, q50, q95 = np.percentile(np.clip(1.0 - ratio, 0.0, 1.0), [5, 50, 95])
        pc = float(np.mean(ratio >= 1.0))
        m1_an26[(mname, C_sfh)] = (q50, q5, q95, pc)
        print(f"{mname:18s} | MW+CGM | {C_sfh:5.2f} | 0.010 | {q50:.3f} [{q5:.3f}, {q95:.3f}]  | {pc:8.4f} |")

# Key Module 1 assertions across justified C_SFH interval [1.80, 3.62] and MW POSYDON 2.61
assert abs(m1_results[("Default CBC-6", "MW+CGM", 2.61, 0.010)][0] - 0.880) < 0.005
assert abs(m1_results[("Default CBC-6", "MW+CGM", 2.61, 0.010)][1] - 0.612) < 0.008
assert abs(m1_results[("Default CBC-6", "MW+CGM", 2.61, 0.010)][2] - 0.971) < 0.005
assert m1_results[("Default CBC-6", "MW+CGM", 1.80, 0.010)][3] < 0.001
assert m1_results[("Default CBC-6", "MW+CGM", 2.61, 0.010)][3] < 0.003
assert m1_results[("Default CBC-6", "MW+CGM", 3.62, 0.010)][3] < 0.010
assert m1_results[("Default CBC-6", "NoCGM", 3.62, 0.010)][3] < 0.055
assert m1_results[("PixelPop", "MW+CGM", 2.61, 0.010)][3] < 0.05
assert m1_results[("PixelPop", "MW+CGM", 3.00, 0.010)][3] > 0.05

# ==============================================================================
# MODULE 2: 5-DTD DISK (378 BB16+B14) + 18-DNS + POSYDON + TB26 RECYCLING
# ==============================================================================
print("\n" + "=" * 84)
print("MODULE 2: 5-DTD DISK (378 BB16+Bensby14) + 18-DNS + C_SFH + POSYDON + RECYCLING")
print("=" * 84)

tau_tot_merging = np.array([tg + tc for _, tg, tc, ll in DNS_18 if (tg + tc) < 13.5 and not ll])
assert len(tau_tot_merging) == 8
T_H = 13.5
tau_fine = np.geomspace(1e-3, T_H, 4000)

def make_piecewise_gp(f40, f100, f150, alpha_late, t_grid):
    p = np.zeros_like(t_grid)
    p[(t_grid >= 0.010) & (t_grid < 0.040)] = f40 / 0.030
    p[(t_grid >= 0.040) & (t_grid < 0.100)] = (f100 - f40) / 0.060
    p[(t_grid >= 0.100) & (t_grid < 0.150)] = (f150 - f100) / 0.050
    m4 = t_grid >= 0.150
    tail_int = (T_H**(1.0 + alpha_late) - 0.150**(1.0 + alpha_late)) / (1.0 + alpha_late)
    p[m4] = (1.0 - f150) * (t_grid[m4]**alpha_late) / tail_int
    return p / np.trapezoid(p, t_grid)

def make_dtd_grid(dtd_name, t_grid):
    t = t_grid
    if dtd_name == "D1_t-1_10Myr":
        p = np.where(t >= 0.010, np.maximum(t, 1e-4)**(-1.0), 0.0)
    elif dtd_name == "D1b_t-1_40Myr":
        p = np.where(t >= 0.040, np.maximum(t, 1e-4)**(-1.0), 0.0)
    elif dtd_name == "D2_Khadkikar26_GP_med":
        return make_piecewise_gp(0.024, 0.093, 0.170, -1.46, t)
    elif dtd_name == "D2b_Khadkikar26_GP_fast90":
        return make_piecewise_gp(0.151, 0.282, 0.370, -1.75, t)
    elif dtd_name == "D3_POSYDON_40Myr":
        p = np.where(t >= 0.040, (np.maximum(t - 0.040, 0.0)**0.35) / (1.0 + (t / 0.090)**1.65), 0.0)
    elif dtd_name == "D4_BeniaminiPiran_t-5/7":
        p = np.where(t < 0.005, 0.0, np.where(t < 0.25, (np.maximum(t, 1e-4)/0.25)**(-5.0/7.0), (np.maximum(t, 1e-4)/0.25)**(-1.3)))
    elif dtd_name == "D5_MaozNakar_2PL":
        p = np.where(t >= 0.010, (np.maximum(t, 1e-4)**(-1.0)) * (np.exp(-t/0.30) + 0.025), 0.0)
    else:
        raise ValueError(dtd_name)
    return p / np.trapezoid(p, t)

DTD_NAMES = [
    "D1_t-1_10Myr", "D1b_t-1_40Myr", "D2_Khadkikar26_GP_med",
    "D2b_Khadkikar26_GP_fast90", "D3_POSYDON_40Myr",
    "D4_BeniaminiPiran_t-5/7", "D5_MaozNakar_2PL",
]
DTD_ARRAYS = {k: make_dtd_grid(k, tau_fine) for k in DTD_NAMES}

# --- Calibrated One-Zone Disk GCE (Fe+Mg anchored strictly to 378 Bensby+14 stars; ZERO Eu used) ---
dt_gce = 0.01
t_gce = np.arange(0.0, 13.0 + 1e-9, dt_gce)
N_t = len(t_gce)

def recycle_op(Q, f_out, t_rec):
    if f_out <= 0.0: return Q.copy()
    shift = int(round(t_rec / dt_gce))
    Q_del = np.zeros_like(Q)
    if shift < N_t: Q_del[shift:] = Q[:N_t - shift]
    return (1.0 - f_out) * Q + f_out * Q_del

def solve_fe_mg(A_ia_rel, Y_mg_cc, eta_w=1.8, tau_in=5.0, tau_sf=1.8, t_min_ia=0.10, alpha_ia=1.07,
                f_out_cc=0.0, t_rec_cc=0.0, f_out_ia=0.0, t_rec_ia=0.0):
    lf = 1.0 - 0.35 + eta_w
    fg = np.zeros(N_t); psi = np.zeros(N_t)
    A_inf = 0.30 * np.exp(-t_gce / 0.5) / 0.5 + 0.70 * np.exp(-t_gce / tau_in) / tau_in
    fg[0] = 0.005
    for k in range(N_t - 1):
        psi[k] = fg[k] / tau_sf
        fg[k + 1] = max(fg[k] + (-lf * psi[k] + A_inf[k]) * dt_gce, 1e-6)
    psi[-1] = fg[-1] / tau_sf
    n_cc = 0.01
    g_ia = np.where(t_gce >= t_min_ia, np.maximum(t_gce, t_min_ia)**(-alpha_ia), 0.0)
    g_ia /= np.trapezoid(g_ia, t_gce)
    E_cc_fe = recycle_op(n_cc * Y_FE_CC * psi, f_out_cc, t_rec_cc)
    E_cc_mg = recycle_op(n_cc * Y_mg_cc * psi, f_out_cc, t_rec_cc)
    E_ia_fe = recycle_op(A_ia_rel * n_cc * Y_FE_IA * (np.convolve(psi, g_ia)[:N_t] * dt_gce), f_out_ia, t_rec_ia)
    M_fe, M_mg = np.zeros(N_t), np.zeros(N_t)
    for k in range(N_t - 1):
        M_fe[k + 1] = max(M_fe[k] + (-(M_fe[k]/fg[k])*lf*psi[k] + E_cc_fe[k] + E_ia_fe[k])*dt_gce, 1e-18)
        M_mg[k + 1] = max(M_mg[k] + (-(M_mg[k]/fg[k])*lf*psi[k] + E_cc_mg[k])*dt_gce, 1e-18)
    feh = np.log10(np.maximum(M_fe / fg, 1e-18) / X_FE_SUN)
    mgh = np.log10(np.maximum(M_mg / fg, 1e-18) / X_MG_SUN)
    return fg, psi, feh, mgh, mgh - feh, lf

def cal_fe_mg(tb=False):
    kw_tb = dict(f_out_cc=0.8, t_rec_cc=0.2, f_out_ia=1.0, t_rec_ia=0.7) if tb else {}
    def loss(p):
        a_ia, y_mg, ew, t_ia = p
        if not (0.05 < a_ia < 1.0 and 0.03 < y_mg < 0.30 and 0.5 < ew < 6.0 and 0.04 < t_ia < 1.0):
            return 1e9
        _, _, feh, _, mgfe, _ = solve_fe_mg(a_ia, y_mg, eta_w=ew, t_min_ia=t_ia, **kw_tb)
        return float(np.mean((bb_mgfe - np.interp(bb_feh, feh[1:], mgfe[1:]))**2) + 0.5*(feh[-1] - 0.30)**2)
    return optimize.minimize(loss, [0.30, 0.10, 2.0, 0.30], method='Nelder-Mead', options={'maxiter': 1500}).x

CAL_STD = cal_fe_mg(tb=False)
CAL_TB = cal_fe_mg(tb=True)
fg_s, psi_s, feh_s, mgh_s, mgfe_s, lf_s = solve_fe_mg(CAL_STD[0], CAL_STD[1], eta_w=CAL_STD[2], t_min_ia=CAL_STD[3])
fg_tb, psi_tb, feh_tb, mgh_tb, mgfe_tb, lf_tb = solve_fe_mg(
    CAL_TB[0], CAL_TB[1], eta_w=CAL_TB[2], t_min_ia=CAL_TB[3], f_out_cc=0.8, t_rec_cc=0.2, f_out_ia=1.0, t_rec_ia=0.7
)
rms_mg = float(np.sqrt(np.mean((bb_mgfe - np.interp(bb_feh, feh_s[1:], mgfe_s[1:]))**2)))
print(f"Calibrated Fe+Mg backbone (ZERO Eu data): A_Ia/CC={CAL_STD[0]:.3f}, Y_Mg={CAL_STD[1]:.4f}, eta_w={CAL_STD[2]:.2f}, t_Ia={CAL_STD[3]:.2f} Gyr, RMS={rms_mg:.3f} dex")
assert rms_mg < 0.09

# Exact flat LCDM z(t) & MD14 SFR for C_MD14, alongside calibrated MW SFH C_MW
H0_GYR = 67.4 / 977.7922
z_tab = np.concatenate([[0.0], np.geomspace(1e-5, 20.0, 2000)])
t_lb_tab = integrate.cumulative_trapezoid(
    1.0 / (H0_GYR * (1.0 + z_tab) * np.sqrt(0.315 * (1.0 + z_tab)**3 + 0.685)), z_tab, initial=0.0
)
t_age_tab = t_lb_tab[-1] - t_lb_tab
t_conv = np.linspace(0.0, T_H, 1351)
dt_conv = t_conv[1] - t_conv[0]
z_conv = np.interp(np.clip(t_conv, 0.0, t_lb_tab[-1]), t_age_tab[::-1], z_tab[::-1])
sfr_md_grid = 0.015 * (1.0 + z_conv)**2.7 / (1.0 + ((1.0 + z_conv) / 2.9)**5.6)

print(f"\n{'DTD Model':26s} | {'f<40M':6s} | {'f<100M':6s} | {'f<150M':6s} | {'f>1Gyr':6s} | {'lnL_8DNS':8s} | {'P(N4993)':8s} | {'C_MD14':6s} | {'C_MW':5s}")
c_md_map, c_mw_map = {}, {}
for name in DTD_NAMES:
    p = DTD_ARRAYS[name]
    cdf = integrate.cumulative_trapezoid(p, tau_fine, initial=0.0)
    f40, f100, f150 = [float(np.interp(x, tau_fine, cdf)) for x in [0.04, 0.10, 0.15]]
    f_gt1 = float(1.0 - np.interp(1.0, tau_fine, cdf))
    w_obs = tau_fine * p
    p_obs_8 = np.interp(tau_tot_merging, tau_fine, w_obs / np.trapezoid(w_obs, tau_fine))
    lnL_8 = float(np.sum(np.log(np.maximum(p_obs_8, 1e-30))))
    p_old = float(1.0 - np.interp(11.7, tau_fine, cdf))
    p_n4993 = 1.0 - (1.0 - p_old)**2
    p_c = np.interp(t_conv, tau_fine, p, left=0.0, right=0.0); p_c /= np.trapezoid(p_c, t_conv)
    R_md = np.convolve(sfr_md_grid, p_c)[:len(t_conv)] * dt_conv
    C_md = float(np.trapezoid(R_md, t_conv) / (T_H * R_md[-1]))
    g_mw = make_dtd_grid(name, np.maximum(t_gce, 1e-4)); g_mw[0] = 0.0; g_mw /= np.trapezoid(g_mw, t_gce)
    R_mw = np.convolve(psi_s, g_mw)[:N_t] * dt_gce
    C_mw = float(np.trapezoid(R_mw, t_gce) / (13.0 * R_mw[-1]))
    c_md_map[name] = C_md; c_mw_map[name] = C_mw
    print(f"{name:26s} | {f40:6.3f} | {f100:6.3f} | {f150:6.3f} | {f_gt1:6.3f} | {lnL_8:8.2f} | {p_n4993:8.4f} | {C_md:6.2f} | {C_mw:5.2f}")
    if name == "D2_Khadkikar26_GP_med":
        assert abs(f40 - 0.024) < 0.002 and abs(f100 - 0.093) < 0.002 and abs(f150 - 0.170) < 0.002
    if name == "D5_MaozNakar_2PL":
        assert p_n4993 < 0.005

assert abs(min(c_md_map.values()) - 1.80) < 0.02 and abs(max(c_md_map.values()) - 3.62) < 0.02
assert abs(c_mw_map["D3_POSYDON_40Myr"] - 2.61) < 0.02

# MW SFH-integrated POSYDON metallicity boost bar_E_Z (Table 1 of 2610.05773)
g_pos_gce = make_dtd_grid("D3_POSYDON_40Myr", np.maximum(t_gce, 1e-4)); g_pos_gce[0] = 0.0; g_pos_gce /= np.trapezoid(g_pos_gce, t_gce)
R_no_ez = np.convolve(psi_s, g_pos_gce)[:N_t] * dt_gce
c_mw_no_ez = float(np.trapezoid(R_no_ez, t_gce) / (13.0 * R_no_ez[-1]))
print("\nMW SFH-integrated POSYDON metallicity-dependent BNS boost:")
for label, (ez_m4, ez_m1, ez_0) in [
    ("POSYDON M08 (min alpha_CE=1)", (1.3, 1.6, 1.0)),
    ("POSYDON M04 (mid alpha_CE=1)", (2.6, 2.5, 1.0)),
    ("POSYDON M03 (max alpha_CE=1)", (9.8, 6.7, 1.0)),
    ("POSYDON M14 (ext alpha_CE=3)", (77.5, 9.0, 1.0)),
]:
    ez_t = 10.0**np.interp(feh_s, [-4.0, -1.0, 0.0, 0.5], [np.log10(ez_m4), np.log10(ez_m1), 0.0, 0.0])
    bar_ez = float(np.trapezoid(psi_s * ez_t, t_gce) / np.trapezoid(psi_s, t_gce))
    R_ez = np.convolve(psi_s * ez_t, g_pos_gce)[:N_t] * dt_gce
    c_ez = float(np.trapezoid(R_ez, t_gce) / (13.0 * R_ez[-1]))
    print(f"  {label:30s}: bar_E_Z={bar_ez:4.2f}x, C_eff={c_mw_no_ez:.2f}->{c_ez:.2f} (net global boost {c_ez/c_mw_no_ez:.2f}x)")
    if "M03" in label:
        assert 1.5 < c_ez / c_mw_no_ez < 1.85

SIG_DISK = 0.10
def run_disk_eu(dtd_name="D1_t-1_10Myr", f_prompt_z0=0.0, posydon_ez=None, tb_recycling=False):
    fg, psi, feh, mgh, mgfe, lf = (fg_tb, psi_tb, feh_tb, mgh_tb, mgfe_tb, lf_tb) if tb_recycling else (fg_s, psi_s, feh_s, mgh_s, mgfe_s, lf_s)
    g_bns = make_dtd_grid(dtd_name, np.maximum(t_gce, 1e-4)); g_bns[0] = 0.0; g_bns /= np.trapezoid(g_bns, t_gce)
    ez_t = np.ones(N_t) if posydon_ez is None else 10.0**np.interp(
        feh, [-4.0, -1.0, 0.0, 0.5], [np.log10(posydon_ez[0]), np.log10(posydon_ez[1]), 0.0, 0.0]
    )
    R_bns_shape = np.convolve(psi * ez_t, g_bns)[:N_t] * dt_gce
    M_eu_b, M_eu_p = np.zeros(N_t), np.zeros(N_t)
    for k in range(N_t - 1):
        M_eu_b[k + 1] = max(M_eu_b[k] + (-(M_eu_b[k]/fg[k])*lf*psi[k] + 0.01*R_bns_shape[k])*dt_gce, 1e-30)
        M_eu_p[k + 1] = max(M_eu_p[k] + (-(M_eu_p[k]/fg[k])*lf*psi[k] + 0.01*psi[k])*dt_gce, 1e-30)
    Z_b, Z_p = M_eu_b / fg, M_eu_p / fg
    idx_sun = int(np.argmin(np.abs(feh - 0.0)))
    Z_mix = (1.0 - f_prompt_z0) * (Z_b / Z_b[idx_sun]) + f_prompt_z0 * (Z_p / Z_p[idx_sun])
    Z_mix *= X_EU_SUN
    eufe_raw = np.log10(np.maximum(Z_mix, 1e-30) / X_EU_SUN) - feh
    delta_norm = float(np.mean(bb_eufe - np.interp(bb_feh, feh[1:], eufe_raw[1:])))
    Z_eu = Z_mix * (10.0**delta_norm)
    euh = np.log10(np.maximum(Z_eu, 1e-30) / X_EU_SUN)
    eufe, eumg = euh - feh, euh - mgh
    sc_bns = float((1.0 - f_prompt_z0) * X_EU_SUN * (10.0**delta_norm) / Z_b[idx_sun])
    f_p_hist = (f_prompt_z0 * (Z_p / Z_p[idx_sun])) / np.maximum((1.0 - f_prompt_z0)*(Z_b/Z_b[idx_sun]) + f_prompt_z0*(Z_p/Z_p[idx_sun]), 1e-30)
    return feh[1:], eufe[1:], eumg[1:], f_p_hist[1:], sc_bns

def eval_disk(fm, efm, emm):
    c_ef = float(np.sum(((bb_eufe - np.interp(bb_feh, fm, efm)) / SIG_DISK)**2))
    c_em = float(np.sum(((bb_eumg - np.interp(bb_feh, fm, emm)) / SIG_DISK)**2))
    m_sl = (fm >= -1.0) & (fm <= 0.2)
    return c_ef, c_em, float(np.polyfit(fm[m_sl], efm[m_sl], 1)[0]), float(np.polyfit(fm[m_sl], emm[m_sl], 1)[0])

print("\n--- Disk Model Comparison on 378 BB16+Bensby14 stars (Obs: dEuFe/dFe=-0.424, dEuMg/dFe=-0.088) ---")
print(f"{'Scenario':36s} | {'chi2_EuFe':9s} | {'chi2_EuMg':9s} | {'dEuFe/dFe':9s} | {'dEuMg/dFe':9s} | {'eta*mEu req':11s}")
disk_table = {}
for label, kw in [
    ("D1 Pure BNS (t^-1, 10Myr)",          dict(dtd_name="D1_t-1_10Myr", f_prompt_z0=0.0)),
    ("D2 Pure BNS (Khadkikar26 GP med)",   dict(dtd_name="D2_Khadkikar26_GP_med", f_prompt_z0=0.0)),
    ("D2b Pure BNS (Khadkikar26 GP fast)", dict(dtd_name="D2b_Khadkikar26_GP_fast90", f_prompt_z0=0.0)),
    ("D3 Pure BNS (POSYDON 40M, no EZ)",   dict(dtd_name="D3_POSYDON_40Myr", f_prompt_z0=0.0)),
    ("D3+EZ_min (POSYDON M08: 1.3/1.6/1)", dict(dtd_name="D3_POSYDON_40Myr", f_prompt_z0=0.0, posydon_ez=(1.3, 1.6, 1.0))),
    ("D3+EZ_mid (POSYDON M04: 2.6/2.5/1)", dict(dtd_name="D3_POSYDON_40Myr", f_prompt_z0=0.0, posydon_ez=(2.6, 2.5, 1.0))),
    ("D3+EZ_fid (POSYDON M03: 9.8/6.7/1)", dict(dtd_name="D3_POSYDON_40Myr", f_prompt_z0=0.0, posydon_ez=(9.8, 6.7, 1.0))),
    ("D3+EZ_ext (POSYDON M14: 77.5/9/1)",  dict(dtd_name="D3_POSYDON_40Myr", f_prompt_z0=0.0, posydon_ez=(77.5, 9.0, 1.0))),
    ("D4 Pure BNS (BeniaminiPiran t^-5/7)",dict(dtd_name="D4_BeniaminiPiran_t-5/7", f_prompt_z0=0.0)),
    ("D5 Pure BNS (MaozNakar 18-DNS)",     dict(dtd_name="D5_MaozNakar_2PL", f_prompt_z0=0.0)),
    ("TB26 Recycling + D1 (t^-1, 10Myr)",  dict(dtd_name="D1_t-1_10Myr", f_prompt_z0=0.0, tb_recycling=True)),
    ("TB26 Recycling + D2 (GP med)",       dict(dtd_name="D2_Khadkikar26_GP_med", f_prompt_z0=0.0, tb_recycling=True)),
    ("Pure Prompt (f_prompt=1.0)",         dict(dtd_name="D1_t-1_10Myr", f_prompt_z0=1.0)),
]:
    fm, efm, emm, _, sc = run_disk_eu(**kw)
    c_ef, c_em, sl_ef, sl_em = eval_disk(fm, efm, emm)
    disk_table[label] = (c_ef, c_em, sl_ef, sl_em, sc)
    print(f"{label:36s} | {c_ef:9.1f} | {c_em:9.1f} | {sl_ef:+9.4f} | {sl_em:+9.4f} | {sc:11.3e}")

for k in ["D1 Pure BNS (t^-1, 10Myr)", "D2 Pure BNS (Khadkikar26 GP med)", "D3 Pure BNS (POSYDON 40M, no EZ)",
          "D4 Pure BNS (BeniaminiPiran t^-5/7)", "D5 Pure BNS (MaozNakar 18-DNS)", "TB26 Recycling + D1 (t^-1, 10Myr)"]:
    assert disk_table[k][3] > 0.05
assert disk_table["D3+EZ_fid (POSYDON M03: 9.8/6.7/1)"][3] < -0.10

print("\n--- Disk Profile-Likelihood 95% CI on f_prompt(z=0) (free Eu norm, NO GWTC-6.0 prior) ---")
fp_disk = np.linspace(0.0, 1.0, 51)
for lbl, dname, ez in [
    ("D1 t^-1 (EZ=1)",            "D1_t-1_10Myr",            None),
    ("D2 Khadkikar GP med (EZ=1)","D2_Khadkikar26_GP_med",   None),
    ("D3 POSYDON 40M (EZ=1)",     "D3_POSYDON_40Myr",        None),
    ("D4 BeniaminiPiran (EZ=1)",  "D4_BeniaminiPiran_t-5/7", None),
    ("D5 MaozNakar 18-DNS (EZ=1)","D5_MaozNakar_2PL",        None),
    ("D3 POSYDON + M04 (mid EZ)", "D3_POSYDON_40Myr",        (2.6, 2.5, 1.0)),
    ("D3 POSYDON + M03 (max EZ)", "D3_POSYDON_40Myr",        (9.8, 6.7, 1.0)),
]:
    cefs, cems = [], []
    for fp in fp_disk:
        fm, efm, emm, _, _ = run_disk_eu(dtd_name=dname, f_prompt_z0=fp, posydon_ez=ez)
        ce, cm, _, _ = eval_disk(fm, efm, emm)
        cefs.append(ce); cems.append(cm)
    cefs, cems = np.array(cefs), np.array(cems)
    ib = int(np.argmin(cefs)); ok_ef = fp_disk[(cefs - cefs[ib]) <= 3.841]
    im = int(np.argmin(cems)); ok_em = fp_disk[(cems - cems[im]) <= 3.841]
    print(f"  {lbl:28s}: [Eu/Fe] best={fp_disk[ib]:.2f} [{ok_ef[0]:.2f},{ok_ef[-1]:.2f}] (dchi2(0)={cefs[0]-cefs[ib]:6.1f}) | "
          f"[Eu/Mg] best={fp_disk[im]:.2f} [{ok_em[0]:.2f},{ok_em[-1]:.2f}] (dchi2(0)={cems[0]-cems[im]:6.1f})")
    if "M03" in lbl:
        assert 0.55 <= ok_em[0] <= 0.65 and 0.75 <= ok_ef[0] <= 0.85

print("\nAllowed prompt enrichment history f_prompt([Fe/H]) (D2 Khadkikar GP, EZ=1):")
for fp0 in [0.50, 0.70, 0.85, 0.88, 0.90]:
    fm, _, _, fph, _ = run_disk_eu(dtd_name="D2_Khadkikar26_GP_med", f_prompt_z0=fp0)
    vals = [float(np.interp(x, fm, fph)) for x in [-2.5, -2.0, -1.5, -1.0, -0.5, 0.0]]
    print(f"  f_prompt(z=0)={fp0:.2f} -> [Fe/H]=(-2.5,-2.0,-1.5,-1.0,-0.5,0.0): " + ", ".join(f"{v:.3f}" for v in vals))

# ==============================================================================
# MODULE 3: EXACT-THINNING DISCRETE STOCHASTIC HALO INFERENCE ([Fe/H] < -2.5)
# ==============================================================================
print("\n" + "=" * 84)
print("MODULE 3: CALIBRATED DISCRETE STOCHASTIC HALO INFERENCE ([Fe/H] < -2.5)")
print("=" * 84)

def maxwell_cdf(v_crit, sigma_k):
    if sigma_k <= 1e-9: return np.ones_like(v_crit, dtype=float)
    x = v_crit / sigma_k
    return erf(x / np.sqrt(2.0)) - np.sqrt(2.0 / np.pi) * x * np.exp(-0.5 * x**2)

def compute_p_eff_bns(dtd_p, t_star, sigma_k, M_mix):
    R_kpc, v_esc = (M_mix / 3e7)**(1.0 / 3.0), 35.0 * (M_mix / 3e7)**(1.0 / 3.0)
    m = tau_fine <= t_star
    if not np.any(m): return 0.0
    t = tau_fine[m]
    v_crit = np.maximum(v_esc, 0.977792 * R_kpc / np.maximum(t, 1e-6))
    return float(np.trapezoid((1.0 - t / t_star) * dtd_p[m] * maxwell_cdf(v_crit, sigma_k), t))

_PARCEL_CACHE = {}
def get_parcels(M_mix, N_halo, seed):
    key = (M_mix, N_halo, seed)
    if key not in _PARCEL_CACHE:
        rng = np.random.default_rng(seed)
        feh_s = rpa_feh[rng.integers(0, len(rpa_feh), N_halo)]
        n_cc = np.maximum(rng.poisson(M_mix * X_FE_SUN * (10.0**feh_s) / Y_FE_CC), 1)
        M_fe = n_cc * Y_FE_CC * 10.0**(rng.normal(0.0, 0.15 / np.sqrt(n_cc)))
        obs_noise = rng.normal(0.0, 0.12, N_halo)
        _PARCEL_CACHE[key] = (n_cc, M_fe, obs_noise)
    return _PARCEL_CACHE[key]

SIG_LN_EJ = 0.25 * np.log(10.0)
VAR_UNIT_LN = np.exp(SIG_LN_EJ**2) - 1.0

def fast_compound_lognorm_sum(counts, m0, rng):
    out = np.zeros(len(counts))
    small = (counts > 0) & (counts <= 30)
    if np.any(small):
        c_s = counts[small]; tot = int(c_s.sum())
        draws = np.exp(np.log(max(m0, 1e-30)) - 0.5*SIG_LN_EJ**2 + SIG_LN_EJ*rng.standard_normal(tot))
        cs = np.empty(tot + 1); cs[0] = 0.0; np.cumsum(draws, out=cs[1:])
        ends = np.cumsum(c_s); out[small] = cs[ends] - cs[ends - c_s]
    big = counts > 30
    if np.any(big):
        c_b = counts[big].astype(float)
        s2_fw = np.log(1.0 + VAR_UNIT_LN / c_b)
        out[big] = np.exp(np.log(c_b * max(m0, 1e-30)) - 0.5*s2_fw + np.sqrt(s2_fw)*rng.standard_normal(big.sum()))
    return out

def simulate_halo(eta_bns_eff, m_eu_bns, p_eff_bns, eta_prompt, m_eu_prompt,
                  M_mix=3e7, N_halo=2000, mgf_floor_eufe=None, seed=12345):
    n_cc, M_fe, obs_noise = get_parcels(M_mix, N_halo, seed)
    rng = np.random.default_rng(seed + 7919)
    n_bns = rng.poisson(np.maximum(eta_bns_eff * p_eff_bns * n_cc, 0.0)) if (eta_bns_eff * p_eff_bns > 0) else np.zeros(N_halo, dtype=int)
    n_prm = rng.poisson(np.maximum(eta_prompt * n_cc, 0.0)) if (eta_prompt > 0) else np.zeros(N_halo, dtype=int)
    M_eu_tot = fast_compound_lognorm_sum(n_bns, m_eu_bns, rng) + fast_compound_lognorm_sum(n_prm, m_eu_prompt, rng)
    if mgf_floor_eufe is not None:
        M_eu_tot = M_eu_tot + M_fe * EU_OVER_FE_SUN * (10.0**mgf_floor_eufe)
    eufe = np.full(N_halo, -1.0)
    pos = M_eu_tot > 0.0
    if np.any(pos):
        eufe[pos] = np.maximum(np.log10((M_eu_tot[pos] / M_fe[pos]) / EU_OVER_FE_SUN) + obs_noise[pos], -1.0)
    return eufe, (M_eu_tot <= 0.0)

def summarize_smooth(eufe_raw, is_zero, nuc_shift=0.0):
    eufe = np.where(is_zero, -1.0, np.maximum(eufe_raw + nuc_shift, -1.0))
    f0 = float(np.mean(is_zero | (eufe <= -1.0 + 1e-9)))
    q25, q50, q75 = np.percentile(eufe, [25.0, 50.0, 75.0])
    return float(q50), float(q75 - q25), f0

# --- 3A. Exact Poisson-Thinning vs Brute-Force Event-by-Event Cross-Validation ---
def bruteforce_check(dtd_name, eta_bns_eff, m_eu_bns, t_star=0.30, sigma_kick=50.0, M_mix=3e7, N_halo=20000, seed=78):
    rng = np.random.default_rng(seed)
    feh_s = rpa_feh[rng.integers(0, len(rpa_feh), N_halo)]
    n_cc = np.maximum(rng.poisson(M_mix * X_FE_SUN * (10.0**feh_s) / Y_FE_CC), 1)
    M_fe = n_cc * Y_FE_CC * 10.0**(rng.normal(0.0, 0.15 / np.sqrt(n_cc)))
    R_kpc, v_esc = (M_mix / 3e7)**(1.0 / 3.0), 35.0 * (M_mix / 3e7)**(1.0 / 3.0)
    cdf = integrate.cumulative_trapezoid(DTD_ARRAYS[dtd_name], tau_fine, initial=0.0); cdf /= cdf[-1]
    n_born = rng.poisson(eta_bns_eff * n_cc)
    tot_born = int(n_born.sum())
    t_b = rng.uniform(0.0, t_star, tot_born)
    tau_d = np.interp(rng.uniform(0.0, 1.0, tot_born), cdf, tau_fine)
    vk = np.linalg.norm(rng.normal(0.0, sigma_kick, (tot_born, 3)), axis=1)
    surv = (t_b + tau_d < t_star) & (vk < np.maximum(v_esc, 0.977792 * R_kpc / np.maximum(tau_d, 1e-6)))
    draws = np.where(surv, np.exp(np.log(m_eu_bns) - 0.5*SIG_LN_EJ**2 + SIG_LN_EJ*rng.standard_normal(tot_born)), 0.0)
    cs = np.concatenate([[0.0], np.cumsum(draws)])
    ends = np.cumsum(n_born)
    M_eu = cs[ends] - cs[ends - n_born]
    eufe = np.full(N_halo, -1.0)
    pos = M_eu > 0.0
    eufe[pos] = np.maximum(np.log10((M_eu[pos] / M_fe[pos]) / EU_OVER_FE_SUN) + rng.normal(0.0, 0.12, pos.sum()), -1.0)
    return (*summarize_smooth(eufe, ~pos, 0.0), float(np.mean(surv)))

p_eff_chk = compute_p_eff_bns(DTD_ARRAYS["D1_t-1_10Myr"], 0.30, 50.0, 3e7)
er_t, iz_t = simulate_halo(0.040, 1.0915e-4, p_eff_chk, 0.0, 1.0915e-4, M_mix=3e7, N_halo=20000, seed=77)
thin_chk = summarize_smooth(er_t, iz_t, 0.0)
bf_chk = bruteforce_check("D1_t-1_10Myr", 0.040, 1.0915e-4, 0.30, 50.0, 3e7, 20000, 78)
print(f"3A. Poisson-Thinning vs Brute-Force Check (N=20000, D1 t^-1, 50 km/s):")
print(f"  Thinning:    med={thin_chk[0]:+.4f}, IQR={thin_chk[1]:.4f}, f0={thin_chk[2]:.4f}, p_eff={p_eff_chk:.5f}")
print(f"  Brute-Force: med={bf_chk[0]:+.4f}, IQR={bf_chk[1]:.4f}, f0={bf_chk[2]:.4f}, p_emp={bf_chk[3]:.5f}")
assert abs(thin_chk[0] - bf_chk[0]) < 0.015 and abs(thin_chk[1] - bf_chk[1]) < 0.02 and abs(thin_chk[2] - bf_chk[2]) < 0.01

# --- 3B. Seed & Sample-Size Convergence Check ---
print("3B. Seed & Sample-Size Convergence Check (med~+0.28, IQR~0.47, f0~0.08):")
for N_h in [1000, 2000, 5000, 20000]:
    ms, is_, fs = [], [], []
    for sd in [11, 22, 33, 44, 55]:
        er, iz = simulate_halo(1.5e-4, 1.0915e-4, 0.05, 3.6e-3, 1.2e-5, M_mix=3e7, N_halo=N_h, seed=sd)
        m_, i_, f_ = summarize_smooth(er, iz, 0.0)
        ms.append(m_); is_.append(i_); fs.append(f_)
    print(f"  N_halo={N_h:5d}: med={np.mean(ms):+.4f}+/-{np.std(ms):.4f}, IQR={np.mean(is_):.4f}+/-{np.std(is_):.4f}, f0={np.mean(fs):.4f}+/-{np.std(fs):.4f}")
    if N_h == 20000:
        assert np.std(ms) < 0.008 and np.std(is_) < 0.008 and np.std(fs) < 0.005

def halo_chi2(med, iqr, f0, dataset="Brauer_RPA"):
    if dataset == "Brauer_RPA":
        return ((med - 0.30)/0.10)**2 + ((iqr - 0.50)/(0.15 if iqr >= 0.50 else 0.10))**2 + (((f0 - 0.04)/0.10)**2 if f0 > 0.04 else 0.0)
    elif dataset == "Verbatim_RPA179":
        return ((med - 0.26)/0.08)**2 + ((iqr - 0.53)/0.10)**2 + (((f0 - 0.04)/0.10)**2 if f0 > 0.04 else 0.0)
    elif dataset == "Brauer_R14":
        return ((med - 0.20)/0.20)**2 + ((iqr - 0.38)/(0.51 if iqr >= 0.38 else 0.14))**2 + (((f0 - 0.04)/0.11)**2 if f0 > 0.04 else 0.0)
    raise ValueError(dataset)

ETA_LOG_DEF = (float(np.median(np.log10(eta_def))),
               float((np.median(np.log10(eta_def)) - np.percentile(np.log10(eta_def), 5))/Z90),
               float((np.percentile(np.log10(eta_def), 95) - np.median(np.log10(eta_def)))/Z90))
ETA_LOG_PIX = (float(np.median(np.log10(eta_pix))),
               float((np.median(np.log10(eta_pix)) - np.percentile(np.log10(eta_pix), 5))/Z90),
               float((np.percentile(np.log10(eta_pix), 95) - np.median(np.log10(eta_pix)))/Z90))

def gwtc6_chi2(eta_bns0, mode="Default"):
    if mode == "Free": return 0.0
    mu, slo, shi = ETA_LOG_DEF if mode == "Default" else ETA_LOG_PIX
    x = np.log10(eta_bns0)
    return ((x - mu) / (shi if x >= mu else slo))**2

M_mix_grid = [1e7, 3e7, 1e8]
t_star_grid = [0.15, 0.30, 0.50]
nuc_grid = [-0.15, 0.0, +0.15, +0.25]
CHI2_95 = float(stats.chi2.ppf(0.95, 3))  # 7.815

def profile_bns_only(dtd_name, gwtc_mode="Default", ez_halo=1.0, sigma_kick=50.0, mej_heavy=0.010, mgf_floor=None, dataset="Brauer_RPA"):
    best = (1e9, None)
    m_eu_b = F_EU_IN_HEAVY * mej_heavy
    eta_grid = np.geomspace(5e-5, 3e-3, 10) if gwtc_mode != "Free" else np.geomspace(1e-4, 3e-2, 14)
    for Mm in M_mix_grid:
        for ts in t_star_grid:
            p_eff = compute_p_eff_bns(DTD_ARRAYS[dtd_name], ts, sigma_kick, Mm)
            if p_eff <= 1e-6: continue
            for eta0 in eta_grid:
                c_gw = gwtc6_chi2(eta0, gwtc_mode)
                if c_gw > best[0]: continue
                er, iz = simulate_halo(eta0 * ez_halo, m_eu_b, p_eff, 0.0, m_eu_b, M_mix=Mm, N_halo=2000, mgf_floor_eufe=mgf_floor, seed=101)
                for nuc in nuc_grid:
                    c_nuc = (nuc / 0.15)**2
                    med, iqr, f0 = summarize_smooth(er, iz, nuc)
                    c_tot = halo_chi2(med, iqr, f0, dataset) + c_gw + c_nuc
                    if c_tot < best[0]:
                        best = (c_tot, (med, iqr, f0, Mm, ts, eta0, nuc, c_gw))
    return best

print("\n--- 3C. Pure BNS-Only & MGF-Hybrid Halo Survival Test (pass chi2 <= 7.815) ---")
surv_res = {}
surv_configs = []
for dname in DTD_NAMES:
    for gmode in ["Default", "PixelPop"]:
        for sk in [50.0, 0.0]:
            surv_configs.append((f"{dname} ({gmode}, EZ=1, {sk:.0f}k)", dict(dtd_name=dname, gwtc_mode=gmode, ez_halo=1.0, sigma_kick=sk)))
surv_configs.extend([
    ("D3 POSYDON 40M (Default, EZ=9.8 M03, 50k)",  dict(dtd_name="D3_POSYDON_40Myr", gwtc_mode="Default", ez_halo=9.8, sigma_kick=50.0)),
    ("D3 POSYDON 40M (Default, EZ=9.8 M03, 0k)",   dict(dtd_name="D3_POSYDON_40Myr", gwtc_mode="Default", ez_halo=9.8, sigma_kick=0.0)),
    ("D3 POSYDON 40M (PixelPop, EZ=9.8 M03, 50k)", dict(dtd_name="D3_POSYDON_40Myr", gwtc_mode="PixelPop", ez_halo=9.8, sigma_kick=50.0)),
    ("D3 POSYDON 40M (PixelPop, EZ=9.8 M03, 0k)",  dict(dtd_name="D3_POSYDON_40Myr", gwtc_mode="PixelPop", ez_halo=9.8, sigma_kick=0.0)),
    ("D3 POSYDON 40M (Default, EZ=77.5 M14, 50k)", dict(dtd_name="D3_POSYDON_40Myr", gwtc_mode="Default", ez_halo=77.5, sigma_kick=50.0)),
    ("D2 GP med (Default, Verbatim RPA N=179)",    dict(dtd_name="D2_Khadkikar26_GP_med", gwtc_mode="Default", ez_halo=1.0, sigma_kick=50.0, dataset="Verbatim_RPA179")),
    ("D2 GP med (Default, Brauer R14)",            dict(dtd_name="D2_Khadkikar26_GP_med", gwtc_mode="Default", ez_halo=1.0, sigma_kick=50.0, dataset="Brauer_R14")),
    ("HYBRID: D2 GP+Default+Patel25 MGF(-0.7)",    dict(dtd_name="D2_Khadkikar26_GP_med", gwtc_mode="Default", ez_halo=1.0, sigma_kick=50.0, mgf_floor=-0.70)),
    ("HYBRID: D2 GP+PixelPop+Patel25 MGF(-0.7)",   dict(dtd_name="D2_Khadkikar26_GP_med", gwtc_mode="PixelPop", ez_halo=1.0, sigma_kick=50.0, mgf_floor=-0.70)),
])
for label, kw in surv_configs:
    cmin, info = profile_bns_only(**kw)
    med, iqr, f0, Mm, ts, e0, nuc, cgw = info
    surv_res[label] = cmin
    print(f"  {label:46s} | c2={cmin:6.2f} | med={med:+5.2f} | IQR={iqr:4.2f} | f0={f0:5.3f} | {'PASS' if cmin <= CHI2_95 else 'FAIL'}")

# All 7 constant-EZ DTDs fail under Default CBC-6 at BOTH 50 km/s AND 0 km/s!
for dname in DTD_NAMES:
    assert surv_res[f"{dname} (Default, EZ=1, 50k)"] > CHI2_95
    assert surv_res[f"{dname} (Default, EZ=1, 0k)"] > CHI2_95
    assert surv_res[f"{dname} (PixelPop, EZ=1, 50k)"] > CHI2_95
assert surv_res["D3 POSYDON 40M (Default, EZ=9.8 M03, 50k)"] > CHI2_95
assert surv_res["D3 POSYDON 40M (Default, EZ=9.8 M03, 0k)"] <= CHI2_95
assert surv_res["D3 POSYDON 40M (PixelPop, EZ=9.8 M03, 50k)"] <= CHI2_95
assert surv_res["HYBRID: D2 GP+Default+Patel25 MGF(-0.7)"] > 30.0

print("\n--- 3D. Free-t_min BNS-Only Survival Boundary (t^-1 DTD, profiling M_mix & t_star, pass chi2<=7.815) ---")
for gmode in ["Default", "PixelPop", "Free"]:
    for sk in [0.0, 50.0]:
        row = []
        for tmin_myr in [1.0, 3.0, 5.0, 10.0, 20.0, 40.0, 100.0]:
            p_tmp = np.where(tau_fine >= tmin_myr * 1e-3, np.maximum(tau_fine, 1e-4)**(-1.0), 0.0)
            DTD_ARRAYS["_tmp"] = p_tmp / np.trapezoid(p_tmp, tau_fine)
            cmin, _ = profile_bns_only("_tmp", gwtc_mode=gmode, ez_halo=1.0, sigma_kick=sk)
            row.append(f"{tmin_myr:3.0f}M:{cmin:5.1f}")
            if gmode == "Default" and tmin_myr == 1.0:
                assert cmin > CHI2_95
            if gmode == "Free" and tmin_myr == 100.0:
                assert cmin < CHI2_95
        print(f"  GWTC={gmode:8s}, sig_k={sk:2.0f} km/s | " + " | ".join(row))

print("\n--- 3E. Full Per-DTD, Per-Rate & Per-Kick Inference on f_prompt([Fe/H]<-2.5) ---")
print("  Profile-likelihood (no prior on f_prompt; conditional on GWTC-6.0 rate model, DTD, kick, EZ)")
print("  Data-free Bayesian prior baselines: Flat U(0,1) = 0.500 [0.025, 0.975] | Sym Log-Unif r in [0.01,99] = 0.500 [0.012, 0.988]")
fp_fine = np.array([0.0, 0.15, 0.30, 0.45, 0.60, 0.70, 0.80, 0.85, 0.90, 0.95, 0.98, 1.0])

def infer_fp(dtd_name, gwtc_mode="Default", ez_halo=1.0, sigma_kick=50.0, dataset="Brauer_RPA",
             n_eta=6, eta_hi_def=2.5e-3, nucs=(-0.15, 0.0, +0.15)):
    m_eu_b = F_EU_IN_HEAVY * 0.010
    eta0_grid = np.geomspace(5e-5, eta_hi_def, n_eta) if gwtc_mode == "Default" else np.geomspace(8e-5, 4e-3, n_eta)
    meup_grid = [3e-5, 1.0e-4]
    prof_c2 = np.full(len(fp_fine), 1e9)
    log_marg = np.zeros(len(fp_fine))
    for i_f, fp in enumerate(fp_fine):
        log_terms = []
        for Mm in M_mix_grid:
            for ts in t_star_grid:
                p_eff = compute_p_eff_bns(DTD_ARRAYS[dtd_name], ts, sigma_kick, Mm)
                for eta0 in eta0_grid:
                    c_gw = gwtc6_chi2(eta0, gwtc_mode)
                    eb = eta0 * ez_halo
                    for mp in meup_grid:
                        eta_p = eb * p_eff * (m_eu_b / mp) * (fp / (1.0 - fp)) if fp < 0.9999 else (Y_FE_CC * EU_OVER_FE_SUN * 10.0**0.30) / mp
                        er, iz = simulate_halo(eb, m_eu_b, p_eff, eta_p, mp, M_mix=Mm, N_halo=2000, seed=2026)
                        for nuc in nucs:
                            med, iqr, f0 = summarize_smooth(er, iz, nuc)
                            c_tot = halo_chi2(med, iqr, f0, dataset) + c_gw + (nuc / 0.15)**2
                            if c_tot < prof_c2[i_f]: prof_c2[i_f] = c_tot
                            log_terms.append(-0.5 * c_tot)
        mm = max(log_terms)
        log_marg[i_f] = mm + np.log(np.mean(np.exp(np.array(log_terms) - mm)))
    dchi2 = prof_c2 - np.min(prof_c2)
    def lb(th):
        if dchi2[0] <= th: return 0.0
        for k in range(len(fp_fine) - 1):
            if dchi2[k] >= th and dchi2[k + 1] <= th:
                return float(fp_fine[k] + (dchi2[k] - th) / (dchi2[k] - dchi2[k + 1]) * (fp_fine[k + 1] - fp_fine[k]))
        return float(fp_fine[np.argmin(prof_c2)])
    post_u = np.exp(log_marg - np.max(log_marg))
    cdf_u = integrate.cumulative_trapezoid(post_u, fp_fine, initial=0.0); cdf_u /= cdf_u[-1]
    u_q = [float(np.interp(q, cdf_u, fp_fine)) for q in [0.50, 0.025, 0.975]]
    fp_lu = np.linspace(0.01, 0.99, 99)
    lm_lu = np.interp(fp_lu, fp_fine, log_marg)
    post_lu = np.exp(lm_lu - np.max(lm_lu)) / (fp_lu * (1.0 - fp_lu))
    cdf_lu = integrate.cumulative_trapezoid(post_lu, fp_lu, initial=0.0); cdf_lu /= cdf_lu[-1]
    lu_q = [float(np.interp(q, cdf_lu, fp_lu)) for q in [0.50, 0.025, 0.975]]
    return float(fp_fine[np.argmin(prof_c2)]), float(np.min(prof_c2)), float(dchi2[0]), lb(3.841), lb(2.706), u_q, lu_q

print(f"\n{'DTD / EZ | Rate | Kick':42s} | {'best':4s} | {'dchi2(0)':8s} | {'LB2s':5s} | {'LB1s':5s} | {'Flat U(0,1) [95%CI]':19s} | {'LogU [95%CI]':19s}")
inf_res = {}
inf_list = []
for dname in DTD_NAMES:
    for gmode in ["Default", "PixelPop"]:
        for sk in [50.0, 0.0]:
            inf_list.append((f"{dname} | {gmode:8s} | {sk:2.0f}k", dict(dtd_name=dname, gwtc_mode=gmode, ez_halo=1.0, sigma_kick=sk)))
for gmode in ["Default", "PixelPop"]:
    for sk in [50.0, 0.0]:
        inf_list.append((f"D3_POSYDON+M03(9.8) | {gmode:8s} | {sk:2.0f}k", dict(dtd_name="D3_POSYDON_40Myr", gwtc_mode=gmode, ez_halo=9.8, sigma_kick=sk)))

for label, kw in inf_list:
    best, mc2, dc0, lb2, lb1, uq, luq = infer_fp(**kw)
    inf_res[label] = (best, mc2, dc0, lb2, lb1, uq, luq)
    print(f"{label:42s} | {best:4.2f} | {dc0:8.1f} | {lb2:5.3f} | {lb1:5.3f} | {uq[0]:.3f} [{uq[1]:.3f},{uq[2]:.3f}] | {luq[0]:.3f} [{luq[1]:.3f},{luq[2]:.3f}]")

# Exact assertions matching all per-DTD & per-kick bounds
assert abs(inf_res["D1_t-1_10Myr | Default  | 50k"][3] - 0.773) < 0.005
assert abs(inf_res["D4_BeniaminiPiran_t-5/7 | Default  | 50k"][3] - 0.707) < 0.005
assert abs(inf_res["D5_MaozNakar_2PL | Default  | 50k"][3] - 0.570) < 0.005
assert abs(inf_res["D1_t-1_10Myr | Default  |  0k"][3] - 0.511) < 0.005
assert abs(inf_res["D4_BeniaminiPiran_t-5/7 | Default  |  0k"][3] - 0.431) < 0.005
assert abs(inf_res["D5_MaozNakar_2PL | Default  |  0k"][3] - 0.297) < 0.005
assert abs(inf_res["D2_Khadkikar26_GP_med | Default  | 50k"][3] - 0.873) < 0.005
assert abs(inf_res["D2_Khadkikar26_GP_med | Default  |  0k"][3] - 0.563) < 0.005
assert abs(inf_res["D3_POSYDON_40Myr | Default  | 50k"][3] - 0.896) < 0.005
assert abs(inf_res["D3_POSYDON+M03(9.8) | Default  | 50k"][3] - 0.367) < 0.005
assert inf_res["D3_POSYDON+M03(9.8) | PixelPop |  0k"][3] == 0.0
# Every constant-EZ DTD requires f_prompt > 0 at 95% CL (2-sided) across both rates and kicks
for dname in DTD_NAMES:
    for gmode in ["Default", "PixelPop"]:
        for sk in [50.0, 0.0]:
            assert inf_res[f"{dname} | {gmode:8s} | {sk:2.0f}k"][3] > 0.04

print("\n--- 3F. Halo Dataset Cross-Checks (Verbatim RPA N=179 & Brauer R14, Default CBC-6) ---")
ds_res = {}
for ds in ["Verbatim_RPA179", "Brauer_R14"]:
    for dname in ["D2_Khadkikar26_GP_med", "D1_t-1_10Myr", "D4_BeniaminiPiran_t-5/7", "D5_MaozNakar_2PL"]:
        for sk in [50.0, 0.0]:
            best, mc2, dc0, lb2, lb1, uq, luq = infer_fp(dtd_name=dname, gwtc_mode="Default", ez_halo=1.0, sigma_kick=sk, dataset=ds)
            ds_res[(ds, dname, sk)] = (dc0, lb2, lb1, uq)
            print(f"  {ds:15s} | {dname:24s} | {sk:2.0f}k | dchi2(0)={dc0:6.1f} | LB2s={lb2:.3f} | LB1s={lb1:.3f} | Flat={uq[0]:.3f}[{uq[1]:.3f},{uq[2]:.3f}]")

# Grid-refinement stability check (10-pt eta0 up to 3e-3 + nuc=+0.25)
print("\n--- 3G. Nuisance-Grid Refinement Check (10-pt eta0 up to 3e-3 + nuc=+0.25, Default) ---")
for dname in ["D2_Khadkikar26_GP_med", "D1_t-1_10Myr", "D4_BeniaminiPiran_t-5/7", "D5_MaozNakar_2PL"]:
    for sk in [50.0, 0.0]:
        _, _, dc0_r, lb2_r, lb1_r, _, _ = infer_fp(
            dtd_name=dname, gwtc_mode="Default", ez_halo=1.0, sigma_kick=sk,
            n_eta=10, eta_hi_def=3.0e-3, nucs=(-0.15, 0.0, +0.15, +0.25)
        )
        lb2_orig = inf_res[f"{dname} | Default  | {sk:2.0f}k"][3]
        print(f"  {dname:24s} | {sk:2.0f}k | orig LB2s={lb2_orig:.3f} -> refined LB2s={lb2_r:.3f} (diff={lb2_r - lb2_orig:+.3f}, dchi2(0)={dc0_r:5.1f})")
        assert abs(lb2_r - lb2_orig) < 0.045

# ==============================================================================
# MODULE 4: UNIFIED 5-GATE LATE-2026 PROMPT-SITE FEASIBILITY MATRIX
# ==============================================================================
print("\n" + "=" * 84)
print("MODULE 4: UNIFIED LATE-2026 CANDIDATE PROMPT-SITE 5-GATE FEASIBILITY MATRIX")
print("=" * 84)
N_CCSN_MW = 1.0e9
M_EU_MW_TOT = M_R_MW_CGM * F_EU_IN_HEAVY  # 41.24 M_sun
F_NON_261 = m1_results[("Default CBC-6", "MW+CGM", 2.61, 0.010)][0]  # 0.880
F_NON_180 = m1_results[("Default CBC-6", "MW+CGM", 1.80, 0.010)][0]  # 0.917
F_NON_362 = m1_results[("Default CBC-6", "MW+CGM", 3.62, 0.010)][0]  # 0.834
M_EU_RESID_FID = F_NON_261 * M_EU_MW_TOT  # 36.30 M_sun (Default CBC-6, C_SFH=2.61)
M_EU_RESID_LO = F_NON_362 * M_EU_MW_TOT   # 34.41 M_sun (C_SFH=3.62)
M_EU_RESID_HI = F_NON_180 * M_EU_MW_TOT   # 37.82 M_sun (C_SFH=1.80)
M_EU_RETII_LO, M_EU_RETII_HI = 6.63e-5, 6.63e-4  # Ji+2023 (2207.03499) M_H = 1e6..1e7 M_sun

# Exact Asplund+2009 + Sneden+2008 solar r-process Eu / Lanthanide & Eu / 3rd-peak ratios
lanth_asplund = [
    (57, 138.9, 1.10, 0.25), (58, 140.1, 1.58, 0.19), (59, 140.9, 0.72, 0.51),
    (60, 144.2, 1.42, 0.42), (62, 150.4, 0.96, 0.69), (63, 152.0, 0.52, 0.94),
    (64, 157.3, 1.07, 0.85), (65, 158.9, 0.30, 0.93), (66, 162.5, 1.10, 0.85),
    (67, 164.9, 0.48, 0.92), (68, 167.3, 0.92, 0.83), (69, 168.9, 0.10, 0.87),
    (70, 173.0, 0.84, 0.67), (71, 175.0, 0.10, 0.80),
]
m_eu_r_only = (10.0**(0.52 - 12.0)) * 152.0 * 0.94
F_EU_IN_LANTH_R = m_eu_r_only / sum((10.0**(le - 12.0)) * A * rf for _, A, le, rf in lanth_asplund)
peak3 = [(76, 190.2, 1.40, 0.91), (77, 192.2, 1.38, 0.99), (78, 195.1, 1.62, 0.95), (79, 197.0, 0.92, 0.94)]
F_EU_OVER_A190 = m_eu_r_only / sum((10.0**(le - 12.0)) * A * rf for _, A, le, rf in peak3)

N_CC_3E7 = 3e7 * X_FE_SUN * (10.0**(-2.8)) / Y_FE_CC  # 878.4 CCSNe at [Fe/H]=-2.8, M_mix=3e7 M_sun
N_CC_1E8 = 1e8 * X_FE_SUN * (10.0**(-2.8)) / Y_FE_CC  # 2928.0 CCSNe at [Fe/H]=-2.8, M_mix=1e8 M_sun

# Model-independent Yield Sweet Spot from Gate 1 / Gate 2 (<N_r> in [2, 5])
m_eu_sw3_lo = (M_EU_RESID_FID / N_CCSN_MW) / (5.0 / N_CC_3E7)
m_eu_sw3_hi = (M_EU_RESID_FID / N_CCSN_MW) / (2.0 / N_CC_3E7)
m_eu_sw8_lo = (M_EU_RESID_FID / N_CCSN_MW) / (5.0 / N_CC_1E8)
m_eu_sw8_hi = (M_EU_RESID_FID / N_CCSN_MW) / (2.0 / N_CC_1E8)
print(f"Residual MW Eu (Default CBC-6): {M_EU_RESID_FID:.2f} M_sun at C_SFH=2.61 ([{M_EU_RESID_LO:.2f}, {M_EU_RESID_HI:.2f}] M_sun over C_SFH=1.80..3.62)")
print(f"Solar r-process mass ratios: Eu/Lanthanides(57-71)={F_EU_IN_LANTH_R:.4f}, Eu/3rd-peak(A>190)={F_EU_OVER_A190:.4f}")
print(f"N_CC([Fe/H]=-2.8): {N_CC_3E7:.1f} (M_mix=3e7 M_sun), {N_CC_1E8:.1f} (M_mix=1e8 M_sun)")
print(f"Gate 2 (<N_r> in [2,5]) M_Eu window:")
print(f"  M_mix=3e7 M_sun: [{m_eu_sw3_lo:.2e}, {m_eu_sw3_hi:.2e}] M_sun (eta_req in [2.28e-3, 5.69e-3] CCSN^-1)")
print(f"  M_mix=1e8 M_sun: [{m_eu_sw8_lo:.2e}, {m_eu_sw8_hi:.2e}] M_sun (eta_req in [6.83e-4, 1.71e-3] CCSN^-1)")

# Exact Prasanna+26 NS-B4e15 nu2e51 duration window for Gate 2 (<N_r> in [2, 5])
dot_eu_a190 = 8.9e-4 * F_EU_OVER_A190                # 2.316e-5 M_sun/s (Table 1 A>190 flux)
dot_eu_xla = 1.0e-2 * (10.0**(-1.05)) * F_EU_IN_LANTH_R  # 3.757e-5 M_sun/s (Table 1 Mdot_ub * Table 2 X_La)
print(f"Proto-magnetar NS-B4e15 nu2e51 Gate 2 t_acc window:")
print(f"  Via A>190 ({dot_eu_a190:.2e} M_sun/s): [{m_eu_sw3_lo/dot_eu_a190:.2f}, {m_eu_sw3_hi/dot_eu_a190:.2f}] s (3e7) | [{m_eu_sw8_lo/dot_eu_a190:.2f}, {m_eu_sw8_hi/dot_eu_a190:.2f}] s (1e8)")
print(f"  Via X_La  ({dot_eu_xla:.2e} M_sun/s): [{m_eu_sw3_lo/dot_eu_xla:.2f}, {m_eu_sw3_hi/dot_eu_xla:.2f}] s (3e7) | [{m_eu_sw8_lo/dot_eu_xla:.2f}, {m_eu_sw8_hi/dot_eu_xla:.2f}] s (1e8)")

# Unified 5-Gate Matrix
# Rate ceiling = None for direct-horizon collapsars because arXiv:2611.21788 Sec. IV.6 states
# the GW231123 merger rate (0.08 +0.19/-0.07 Gpc^-3 yr^-1) samples ONLY the merging-binary subset.
SITES = [
    ("1. Standard LGRB Collapsar (2610.31758)",          0.0,                        0.30,   1e-3),
    ("2a. Dir-Hor Collapsar P_S SkyNet (2611.21788)",  1.90e-6,                    3.60,   None),
    ("2a'. Dir-Hor Collapsar P_S solar-La proxy",      1.4e-4*F_EU_IN_LANTH_R,     3.60,   None),
    ("2b. Dir-Hor Collapsar P_W SkyNet (2611.21788)",  8.00e-8,                    0.75,   None),
    ("3a. MGF - Pitik+26 GR-RHD (2611.07022)",         1.44e-12*F_EU_IN_LANTH_R,   0.0,    0.40),
    ("3b. MGF - Patel+25 per magnetar (2501.17253)",   1.00e-6,                    0.0,    0.10),
    ("4. Non-dipolar 3D MR-SN O/W/L1-90/L2 (2401)",    0.0,                        0.13,   1e-2),
    ("5a. 3D MR-SN Model P (2206.11914 Me)",           5.48e-7,                    0.302,  1e-2),
    ("5b. 3D MR-SN Aligned Dipole S (2206.11914)",     3.57e-6,                    0.336,  1e-2),
    ("5c. 3D Pure Dipole L1-0 (2401.14402 est)",       1.50e-5,                    0.0091, 1e-2),
    ("5d. 2D Aligned Dipole 35OC-RsN (2206.11914)",    7.45e-5,                    0.0827, 1e-2),
    ("6a0. Proto-Mag NS-B4e15 nu2e51 t=0.5s (2609)",   0.5*8.9e-4*F_EU_OVER_A190,  0.30,   1e-3),
    ("6a1. Proto-Mag NS-B4e15 nu2e51 t=1.0s (2609)",   1.0*8.9e-4*F_EU_OVER_A190,  0.30,   1e-3),
    ("6a2. Proto-Mag NS-B4e15 nu2e51 t=2.0s (2609)",   2.0*8.9e-4*F_EU_OVER_A190,  0.30,   1e-3),
    ("6b.  Proto-Mag NS-B4e15 nu2e51 t=20s  (2609)",   20.*8.9e-4*F_EU_OVER_A190,  0.30,   1e-3),
    ("6c.  Proto-Mag NS-B1e16 nu2e51 t=20s  (2609)",   20.*1.4e-3*F_EU_OVER_A190,  0.30,   1e-3),
]

print(f"\n{'Site':46s} | {'M_Eu':8s} | {'[Eu/Fe]':7s} | {'eta_req':8s} | {'<Nr>3e7':7s} | {'<Nr>1e8':7s} | {'G2(3e7/1e8)':11s} | {'c2(3e7/1e8)':11s} | {'Fe':4s} | {'Ret2':4s} | {'Rate':6s}")
site_res = {}
for name, meu, mfe, eta_max in SITES:
    if meu <= 0.0:
        print(f"{name:46s} | {'0':>8s} | {'-inf':>7s} | {'inf':>8s} | {'N/A':>7s} | {'N/A':>7s} | {'FAIL/FAIL':11s} | {'N/A':>11s} | {'FAIL':4s} | {'FAIL':4s} | {'FAIL':6s}")
        site_res[name] = ("FAIL", "FAIL", "FAIL", "FAIL", "FAIL", np.nan, np.nan)
        continue
    eufe_ej = np.inf if mfe <= 0 else float(np.log10((meu / mfe) / EU_OVER_FE_SUN))
    eta_req = M_EU_RESID_FID / (N_CCSN_MW * meu)
    nr_3e7 = eta_req * N_CC_3E7
    nr_1e8 = eta_req * N_CC_1E8
    g2_3 = "PASS" if (2.0 <= nr_3e7 <= 5.0) else "FAIL"
    g2_8 = "PASS" if (2.0 <= nr_1e8 <= 5.0) else "FAIL"
    ok_fe = "PASS" if eufe_ej >= 1.7 else ("MARG" if eufe_ej >= 0.7 else "FAIL")
    ok_ret = "PASS" if (M_EU_RETII_LO <= meu <= M_EU_RETII_HI) else ("MARG" if meu >= 1.0e-5 else "FAIL")
    ok_rate = "UNCON" if eta_max is None else ("PASS" if eta_req <= eta_max else "FAIL")

    # Direct discrete halo simulator cross-check at M_mix = 3e7 and 1e8 M_sun
    c2s = []
    for Mm in [3e7, 1e8]:
        if eta_req > 1.0:
            c2s.append(np.nan)
            continue
        er, iz = simulate_halo(0.0, meu, 0.0, eta_req, meu, M_mix=Mm, N_halo=5000, seed=2026)
        best_c = 1e9
        for nuc in [-0.15, 0.0, +0.15]:
            med, iqr, f0 = summarize_smooth(er, iz, nuc)
            c = halo_chi2(med, iqr, f0, "Brauer_RPA") + (nuc / 0.15)**2
            if c < best_c: best_c = c
        c2s.append(best_c)

    eufe_s = "+inf" if np.isinf(eufe_ej) else f"{eufe_ej:+7.2f}"
    c2_str = "N/A" if np.isnan(c2s[0]) else f"{c2s[0]:5.1f}/{c2s[1]:5.1f}"
    print(f"{name:46s} | {meu:8.2e} | {eufe_s:>7s} | {eta_req:8.2e} | {nr_3e7:7.2f} | {nr_1e8:7.2f} | {g2_3+'/'+g2_8:11s} | {c2_str:>11s} | {ok_fe:4s} | {ok_ret:4s} | {ok_rate:6s}")
    site_res[name] = (g2_3, g2_8, ok_fe, ok_ret, ok_rate, c2s[0], c2s[1])

# Strict consistency assertions on Module 4 (Request 3)
# 1. Direct-horizon collapsar P_S SkyNet: exact [Eu/Fe]=+0.27 (FAIL Fe ceiling), Rate=UNCON (no 1e-5 ceiling!)
assert site_res["2a. Dir-Hor Collapsar P_S SkyNet (2611.21788)"][2] == "FAIL"
assert site_res["2a. Dir-Hor Collapsar P_S SkyNet (2611.21788)"][4] == "UNCON"
# 2. 2D Aligned Dipole 35OC-RsN FAILS Gate 2 at BOTH 3e7 AND 1e8 M_sun (and fails discrete halo chi2 > 7.815!)
assert site_res["5d. 2D Aligned Dipole 35OC-RsN (2206.11914)"][0] == "FAIL"
assert site_res["5d. 2D Aligned Dipole 35OC-RsN (2206.11914)"][1] == "FAIL"
assert site_res["5d. 2D Aligned Dipole 35OC-RsN (2206.11914)"][6] > CHI2_95
# 3. Proto-magnetar NS-B4e15 t=2.0s FAILS Gate 2 at 3e7 M_sun (chi2 > 50) and PASSES Gate 2 at 1e8 M_sun (chi2 < 7.815)
assert site_res["6a2. Proto-Mag NS-B4e15 nu2e51 t=2.0s (2609)"][0] == "FAIL"
assert site_res["6a2. Proto-Mag NS-B4e15 nu2e51 t=2.0s (2609)"][1] == "PASS"
assert site_res["6a2. Proto-Mag NS-B4e15 nu2e51 t=2.0s (2609)"][5] > 50.0
assert site_res["6a2. Proto-Mag NS-B4e15 nu2e51 t=2.0s (2609)"][6] < CHI2_95
# 4. 3D Pure Dipole L1-0 PASSES Gate 2 at 3e7 M_sun (chi2 < 7.815)
assert site_res["5c. 3D Pure Dipole L1-0 (2401.14402 est)"][0] == "PASS"
assert site_res["5c. 3D Pure Dipole L1-0 (2401.14402 est)"][5] < CHI2_95
# 5. Proto-magnetar t=20s FAILS Gate 2 at BOTH 3e7 AND 1e8 M_sun
assert site_res["6b.  Proto-Mag NS-B4e15 nu2e51 t=20s  (2609)"][0] == "FAIL"
assert site_res["6b.  Proto-Mag NS-B4e15 nu2e51 t=20s  (2609)"][1] == "FAIL"

elapsed = time.time() - T_START
print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY. Total elapsed: {elapsed:.2f} s")
assert elapsed < 300.0
