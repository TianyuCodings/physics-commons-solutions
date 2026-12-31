#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-000340:
"The low-frequency metallic response in the thermal Casimir puzzle."

Dependencies: Python 3 standard library + numpy + scipy ONLY (no network, no external files).
Reproduces every theorem check, numerical identity, k_perp-dependent bound,
counterexample verification, and experimental audit reported in SOLUTION.md
and CHANGES.md, asserting all claims with explicit tolerances.
"""

import time
import numpy as np
from scipy import integrate, special, optimize
from scipy.interpolate import CubicSpline

T_START = time.time()

# =============================================================================
# FUNDAMENTAL PHYSICAL CONSTANTS (CODATA 2018 / SI)
# =============================================================================
c = 299792458.0
mu0 = 4.0 * np.pi * 1e-7
eps0 = 1.0 / (mu0 * c**2)
hbar = 1.054571817e-34
eV = 1.602176634e-19
kB = 1.380649e-23
alpha_fs = 7.2973525693e-3
m_e = 9.1093837015e-31

# =============================================================================
# EMBEDDED PUBLISHED EXPERIMENTAL DATASETS
# 1. DKMM2026_DATA & DKMM2026_PHI: 150 field measurements (|B|, Re B, Im B) and
#    60 plotted phases extracted directly from the vector PostScript figures
#    figDKMM-4.ps, figDKMM-5.ps, figDKMM-6.ps, figDKMM-7.ps of arXiv:2611.25856
#    (Dhital, Klimchitskaya, Mostepanenko, Mohideen, Phys. Rev. A 2026).
# 2. BIMONTE2021_DATA: 39 Au-Au sphere-plate Casimir force measurements (95% CL
#    including patch-potential uncertainties, R = 149.7 um, T = 295.25 K) from
#    Bimonte et al., Universe 7, 93 (2021) [arXiv:2104.03857], extracted directly
#    from the vector figure figMetNL-2.ps of arXiv:2112.07283.
# =============================================================================
# Auto-extracted from arXiv:2611.25856 (figDKMM-4..7.ps) and arXiv:2112.07283 (figMetNL-2.ps)
# Format: (f_d_Hz, h_mm, x_mm): (absB, dabsB, reB, dreB, imB, dimB)
DKMM2026_DATA = {
    (12, 42, 42): (202.93, 2.71, 171.339, 3.357, 108.735, 2.13),
    (12, 42, 46): (205.87, 2.25, 177.566, 3.049, 104.177, 1.788),
    (12, 42, 50): (203.01, 2.83, 176.516, 3.562, 100.275, 2.023),
    (12, 42, 54): (208.06, 3.05, 184.046, 3.846, 97.037, 2.028),
    (12, 42, 58): (201.35, 2.28, 180.195, 3.165, 89.842, 1.578),
    (12, 42, 62): (198.11, 2.15, 177.449, 3.033, 88.087, 1.506),
    (12, 46, 42): (154.72, 1.91, 133.174, 5.08, 78.759, 1.579),
    (12, 46, 46): (161.88, 2.74, 142.128, 6.073, 77.491, 1.909),
    (12, 46, 50): (164.89, 2.68, 145.182, 6.106, 78.173, 1.873),
    (12, 46, 54): (165.27, 2.35, 147.906, 5.92, 73.743, 1.617),
    (12, 46, 58): (162.93, 2.24, 147.058, 5.816, 70.143, 1.505),
    (12, 46, 62): (158.34, 1.9, 143.034, 5.407, 67.918, 1.339),
    (12, 50, 42): (126.85, 3.07, 111.689, 6.881, 60.138, 1.956),
    (12, 50, 46): (127.15, 2.6, 112.988, 6.537, 58.317, 1.678),
    (12, 50, 50): (127.98, 2.15, 113.416, 6.148, 59.293, 1.49),
    (12, 50, 54): (136.42, 2.61, 122.925, 6.95, 59.16, 1.625),
    (12, 50, 58): (138.38, 2.1, 126.515, 6.653, 56.064, 1.318),
    (12, 50, 62): (134.23, 7.62, 121.555, 11.448, 56.94, 3.706),
    (12, 56, 42): (83.01, 2.17, 74.224, 5.257, 37.169, 1.376),
    (12, 56, 46): (88.43, 1.99, 80.468, 5.407, 36.671, 1.224),
    (12, 56, 50): (88.13, 1.98, 79.742, 5.355, 37.524, 1.251),
    (12, 56, 54): (92.88, 2.38, 85.177, 5.989, 37.035, 1.352),
    (12, 56, 58): (91.75, 2.32, 85.424, 5.977, 33.478, 1.21),
    (12, 56, 62): (91.6, 2.0, 84.003, 5.588, 36.526, 1.195),
    (12, 62, 42): (57.1, 1.75, 51.623, 5.013, 24.402, 1.028),
    (12, 62, 46): (64.18, 2.01, 59.337, 5.802, 24.457, 1.046),
    (12, 62, 50): (62.52, 1.61, 57.55, 5.307, 24.428, 0.909),
    (12, 62, 54): (67.72, 2.32, 63.222, 6.368, 24.269, 1.109),
    (12, 62, 58): (66.06, 3.16, 61.877, 7.072, 23.134, 1.372),
    (12, 62, 62): (61.77, 2.65, 57.432, 6.281, 22.739, 1.236),
    (15, 42, 42): (210.74, 1.69, 183.6, 2.492, 103.453, 1.404),
    (15, 42, 46): (214.53, 1.68, 189.769, 2.54, 100.054, 1.339),
    (15, 42, 50): (215.74, 1.72, 193.408, 2.616, 95.588, 1.293),
    (15, 42, 54): (216.46, 6.4, 196.497, 6.901, 90.794, 3.189),
    (15, 42, 58): (208.02, 2.04, 188.836, 2.901, 87.254, 1.341),
    (15, 42, 62): (205.8, 1.62, 188.588, 2.532, 82.392, 1.107),
    (15, 46, 42): (163.55, 2.45, 144.137, 5.157, 77.286, 1.65),
    (15, 46, 46): (171.81, 1.78, 154.158, 4.803, 75.855, 1.269),
    (15, 46, 50): (170.96, 1.53, 154.942, 4.609, 72.25, 1.107),
    (15, 46, 54): (173.62, 2.08, 158.61, 5.199, 70.618, 1.296),
    (15, 46, 58): (170.3, 2.04, 156.175, 5.119, 67.907, 1.246),
    (15, 46, 62): (167.53, 2.1, 154.44, 5.148, 64.92, 1.228),
    (15, 50, 42): (128.96, 1.64, 115.31, 4.843, 57.743, 1.034),
    (15, 50, 46): (133.66, 2.06, 121.334, 5.423, 56.064, 1.155),
    (15, 50, 50): (135.89, 1.61, 124.334, 5.114, 54.838, 0.934),
    (15, 50, 54): (139.63, 1.88, 128.53, 5.494, 54.558, 1.017),
    (15, 50, 58): (138.3, 2.27, 127.587, 5.83, 53.371, 1.152),
    (15, 50, 62): (135.35, 1.65, 124.683, 5.171, 52.668, 0.915),
    (15, 56, 42): (87.44, 1.63, 79.504, 5.205, 36.4, 0.984),
    (15, 56, 46): (94.91, 2.07, 87.3, 5.992, 37.237, 1.125),
    (15, 56, 50): (97.87, 2.03, 90.55, 6.119, 37.137, 1.082),
    (15, 56, 54): (97.32, 2.05, 90.672, 6.156, 35.352, 1.042),
    (15, 56, 58): (97.2, 1.77, 91.045, 5.921, 34.04, 0.906),
    (15, 56, 62): (94.61, 1.79, 88.618, 5.827, 33.133, 0.905),
    (15, 62, 42): (62.31, 2.39, 57.314, 5.563, 24.447, 1.218),
    (15, 62, 46): (66.89, 1.56, 62.193, 5.102, 24.624, 0.857),
    (15, 62, 50): (68.46, 1.78, 63.913, 5.414, 24.534, 0.919),
    (15, 62, 54): (70.27, 2.19, 65.82, 5.915, 24.609, 1.049),
    (15, 62, 58): (70.57, 1.75, 66.314, 5.538, 24.136, 0.875),
    (15, 62, 62): (69.84, 1.49, 65.752, 5.263, 23.543, 0.773),
    (20, 42, 42): (226.16, 1.59, 202.398, 2.218, 100.912, 1.105),
    (20, 42, 46): (232.58, 1.49, 211.974, 2.19, 95.71, 0.989),
    (20, 42, 50): (232.94, 1.27, 213.62, 2.003, 92.885, 0.872),
    (20, 42, 54): (228.06, 1.21, 209.774, 1.937, 89.476, 0.826),
    (20, 42, 58): (224.72, 1.05, 208.649, 1.794, 83.454, 0.717),
    (20, 42, 62): (221.87, 1.19, 207.955, 1.932, 77.338, 0.719),
    (20, 46, 42): (172.88, 1.73, 156.169, 3.836, 74.154, 1.017),
    (20, 46, 46): (180.83, 1.22, 165.832, 3.533, 72.106, 0.753),
    (20, 46, 50): (178.07, 1.54, 164.156, 3.809, 69.005, 0.852),
    (20, 46, 54): (178.8, 1.46, 165.19, 3.754, 68.424, 0.812),
    (20, 46, 58): (177.49, 1.3, 165.14, 3.614, 65.05, 0.717),
    (20, 46, 62): (179.66, 1.07, 169.039, 3.468, 60.857, 0.588),
    (20, 50, 42): (136.63, 1.44, 124.525, 3.628, 56.225, 0.84),
    (20, 50, 46): (143.82, 1.38, 132.872, 3.746, 55.038, 0.77),
    (20, 50, 50): (145.35, 1.5, 135.421, 3.916, 52.798, 0.777),
    (20, 50, 54): (145.04, 1.24, 135.587, 3.681, 51.505, 0.666),
    (20, 50, 58): (141.51, 1.36, 132.462, 3.736, 49.789, 0.698),
    (20, 50, 62): (139.75, 1.13, 131.896, 3.519, 46.189, 0.576),
    (20, 56, 42): (94.78, 1.3, 87.115, 3.974, 37.338, 0.752),
    (20, 56, 46): (102.23, 1.21, 95.376, 4.172, 36.803, 0.672),
    (20, 56, 50): (105.4, 1.31, 98.981, 4.388, 36.222, 0.683),
    (20, 56, 54): (104.0, 1.31, 97.666, 4.346, 35.741, 0.68),
    (20, 56, 58): (104.36, 1.23, 98.313, 4.295, 35.008, 0.638),
    (20, 56, 62): (108.29, 1.33, 102.873, 4.545, 33.822, 0.633),
    (20, 62, 42): (65.35, 1.42, 60.968, 3.846, 23.526, 0.671),
    (20, 62, 46): (71.86, 1.63, 67.696, 4.335, 24.105, 0.711),
    (20, 62, 50): (74.53, 7.74, 70.512, 10.238, 24.142, 2.671),
    (20, 62, 54): (74.39, 1.17, 70.421, 4.019, 23.974, 0.54),
    (20, 62, 58): (74.26, 1.08, 70.34, 3.931, 23.809, 0.508),
    (20, 62, 62): (77.15, 1.42, 73.29, 4.379, 24.097, 0.607),
    (25, 42, 42): (241.68, 1.46, 221.127, 1.811, 97.529, 0.799),
    (25, 42, 46): (245.72, 1.16, 227.505, 1.563, 92.843, 0.638),
    (25, 42, 50): (244.86, 1.18, 227.822, 1.588, 89.742, 0.625),
    (25, 42, 54): (238.82, 1.0, 223.696, 1.418, 83.637, 0.53),
    (25, 42, 58): (240.23, 1.33, 227.414, 1.748, 77.418, 0.595),
    (25, 42, 62): (230.61, 0.9, 218.693, 1.324, 73.174, 0.443),
    (25, 46, 42): (184.19, 1.18, 169.798, 3.443, 71.376, 0.632),
    (25, 46, 46): (188.89, 1.2, 175.987, 3.559, 68.615, 0.604),
    (25, 46, 50): (188.09, 3.59, 175.948, 5.799, 66.486, 1.432),
    (25, 46, 54): (188.34, 1.28, 177.094, 3.66, 64.107, 0.593),
    (25, 46, 58): (192.07, 1.08, 182.461, 3.557, 59.99, 0.485),
    (25, 46, 62): (186.93, 1.05, 177.881, 3.466, 57.454, 0.464),
    (25, 50, 42): (145.03, 1.08, 134.469, 3.928, 54.33, 0.574),
    (25, 50, 46): (150.49, 1.11, 141.143, 4.114, 52.21, 0.548),
    (25, 50, 50): (152.15, 0.9, 142.974, 3.958, 52.038, 0.47),
    (25, 50, 54): (150.88, 1.21, 142.487, 4.244, 49.619, 0.553),
    (25, 50, 58): (154.9, 1.17, 147.485, 4.324, 47.352, 0.505),
    (25, 50, 62): (151.28, 0.96, 144.436, 4.061, 44.987, 0.426),
    (25, 56, 42): (99.69, 1.04, 93.558, 4.289, 34.423, 0.533),
    (25, 56, 46): (110.06, 0.81, 103.938, 4.445, 36.195, 0.449),
    (25, 56, 50): (112.67, 0.97, 106.91, 4.706, 35.564, 0.486),
    (25, 56, 54): (113.1, 0.93, 107.686, 4.699, 34.574, 0.458),
    (25, 56, 58): (115.45, 1.12, 110.695, 4.993, 32.789, 0.484),
    (25, 56, 62): (113.14, 1.16, 108.368, 4.948, 32.512, 0.497),
    (25, 62, 42): (71.01, 1.05, 67.141, 3.734, 23.119, 0.485),
    (25, 62, 46): (77.99, 0.9, 74.462, 3.9, 23.192, 0.411),
    (25, 62, 50): (78.93, 1.0, 75.68, 4.049, 22.417, 0.423),
    (25, 62, 54): (80.27, 1.12, 77.122, 4.225, 22.26, 0.448),
    (25, 62, 58): (79.33, 1.08, 76.141, 4.145, 22.265, 0.441),
    (25, 62, 62): (81.32, 1.03, 78.362, 4.192, 21.732, 0.41),
    (50, 42, 42): (278.0, 0.42, 264.84, 0.631, 84.522, 0.201),
    (50, 42, 46): (284.9, 0.65, 273.168, 0.861, 80.916, 0.255),
    (50, 42, 50): (280.27, 0.59, 269.681, 0.803, 76.312, 0.227),
    (50, 42, 54): (276.349, 0.46, 266.808, 0.677, 71.991, 0.183),
    (50, 42, 58): (270.85, 0.43, 262.458, 0.646, 66.9, 0.165),
    (50, 42, 62): (255.85, 0.55, 248.677, 0.752, 60.161, 0.182),
    (50, 46, 42): (213.149, 0.38, 203.837, 2.454, 62.319, 0.162),
    (50, 46, 46): (218.88, 0.53, 210.506, 2.67, 59.964, 0.194),
    (50, 46, 50): (221.17, 0.47, 213.433, 2.643, 57.988, 0.171),
    (50, 46, 54): (217.45, 0.4, 210.429, 2.546, 54.812, 0.146),
    (50, 46, 58): (215.429, 0.54, 209.031, 2.669, 52.117, 0.173),
    (50, 46, 62): (209.119, 0.43, 203.427, 2.505, 48.463, 0.139),
    (50, 50, 42): (163.92, 0.48, 157.331, 2.113, 46.007, 0.171),
    (50, 50, 46): (171.24, 0.5, 165.25, 2.218, 44.897, 0.166),
    (50, 50, 50): (175.2, 0.53, 169.543, 2.293, 44.162, 0.168),
    (50, 50, 54): (176.679, 0.57, 171.506, 2.355, 42.444, 0.171),
    (50, 50, 58): (174.3, 0.57, 169.555, 2.335, 40.394, 0.164),
    (50, 50, 62): (170.829, 0.6, 166.385, 2.332, 38.719, 0.166),
    (50, 56, 42): (113.14, 0.52, 109.13, 3.243, 29.855, 0.2),
    (50, 56, 46): (118.94, 0.51, 115.255, 3.39, 29.378, 0.187),
    (50, 56, 50): (123.04, 0.51, 119.59, 3.5, 28.932, 0.18),
    (50, 56, 54): (126.15, 0.64, 122.867, 3.71, 28.592, 0.205),
    (50, 56, 58): (127.07, 0.44, 124.058, 3.546, 27.503, 0.153),
    (50, 56, 62): (125.07, 0.44, 122.153, 3.498, 26.857, 0.151),
    (50, 62, 42): (79.15, 0.49, 76.595, 2.577, 19.952, 0.162),
    (50, 62, 46): (84.63, 0.45, 82.36, 2.699, 19.47, 0.141),
    (50, 62, 50): (90.27, 0.58, 88.062, 2.983, 19.845, 0.165),
    (50, 62, 54): (93.14, 0.8, 91.139, 3.285, 19.206, 0.202),
    (50, 62, 58): (94.55, 0.53, 92.652, 3.063, 18.85, 0.142),
    (50, 62, 62): (92.919, 0.58, 90.923, 3.064, 19.16, 0.156),
}

# Format: (f_d_Hz, h_mm, x_mm): (phi_deg, dphi_deg) from figDKMM-5.ps
DKMM2026_PHI = {
    (12, 42, 42): (32.4, 0.4),
    (12, 42, 46): (30.4, 0.6),
    (12, 42, 50): (29.6, 0.401),
    (12, 42, 54): (27.8, 0.4),
    (12, 42, 58): (26.5, 0.3),
    (12, 42, 62): (26.4, 0.5),
    (12, 62, 42): (25.3, 0.8),
    (12, 62, 46): (22.4, 0.9),
    (12, 62, 50): (23.0, 1.5),
    (12, 62, 54): (21.0, 0.6),
    (12, 62, 58): (20.5, 1.0),
    (12, 62, 62): (21.6, 1.5),
    (15, 42, 42): (29.4, 0.3),
    (15, 42, 46): (27.8, 0.4),
    (15, 42, 50): (26.3, 0.3),
    (15, 42, 54): (24.8, 0.5),
    (15, 42, 58): (24.8, 0.5),
    (15, 42, 62): (23.6, 0.5),
    (15, 62, 42): (23.1, 0.6),
    (15, 62, 46): (21.6, 1.2),
    (15, 62, 50): (21.0, 1.1),
    (15, 62, 54): (20.5, 0.7),
    (15, 62, 58): (20.0, 1.0),
    (15, 62, 62): (19.7, 1.2),
    (20, 42, 42): (26.5, 0.2),
    (20, 42, 46): (24.3, 0.3),
    (20, 42, 50): (23.5, 0.3),
    (20, 42, 54): (23.1, 0.2),
    (20, 42, 58): (21.8, 0.3),
    (20, 42, 62): (20.4, 0.2),
    (20, 62, 42): (21.1, 0.5),
    (20, 62, 46): (19.6, 0.6),
    (20, 62, 50): (18.9, 0.6),
    (20, 62, 54): (18.8, 0.6),
    (20, 62, 58): (18.7, 0.8),
    (20, 62, 62): (18.2, 0.7),
    (25, 42, 42): (23.8, 0.2),
    (25, 42, 46): (22.2, 0.3),
    (25, 42, 50): (21.5, 0.2),
    (25, 42, 54): (20.5, 0.2),
    (25, 42, 58): (18.8, 0.2),
    (25, 42, 62): (18.5, 0.3),
    (25, 62, 42): (19.0, 0.5),
    (25, 62, 46): (17.3, 0.4),
    (25, 62, 50): (16.5, 0.6),
    (25, 62, 54): (16.1, 0.6),
    (25, 62, 58): (16.3, 0.6),
    (25, 62, 62): (15.5, 0.6),
    (50, 42, 42): (17.7, 0.1),
    (50, 42, 46): (16.5, 0.1),
    (50, 42, 50): (15.8, 0.14),
    (50, 42, 54): (15.1, 0.14),
    (50, 42, 58): (14.3, 0.14),
    (50, 42, 62): (13.6, 0.14),
    (50, 62, 42): (14.6, 0.14),
    (50, 62, 46): (13.3, 0.14),
    (50, 62, 50): (12.7, 0.14),
    (50, 62, 54): (11.9, 0.3),
    (50, 62, 58): (11.5, 0.3),
    (50, 62, 62): (11.9, 0.2),
}

# Format: (a_um, F_mid_fN, F_lo_95CL_fN, F_hi_95CL_fN) from Bimonte et al. (2021) via 2112.07283/figMetNL-2.ps
BIMONTE2021_DATA = [
    (1.001, 390.61, 359.733, 394.006),
    (1.1, 301.474, 275.638, 304.03),
    (1.2, 237.201, 214.667, 239.095),
    (1.3, 192.115, 172.688, 194.086),
    (1.4, 157.622, 141.337, 161.245),
    (1.5, 132.245, 117.082, 134.555),
    (1.6, 112.95, 99.441, 114.993),
    (1.699, 96.278, 84.375, 98.66),
    (1.8, 83.478, 72.688, 85.411),
    (1.901, 73.193, 62.862, 75.299),
    (2.0, 64.538, 55.01, 67.098),
    (2.1, 57.457, 49.314, 59.779),
    (2.199, 51.671, 44.42, 53.731),
    (2.3, 45.639, 38.712, 47.843),
    (2.4, 41.358, 35.399, 43.355),
    (2.5, 37.822, 32.005, 40.152),
    (2.601, 34.122, 28.331, 36.69),
    (2.7, 31.539, 26.177, 33.624),
    (2.8, 28.949, 24.389, 30.714),
    (2.9, 26.151, 21.934, 28.883),
    (3.0, 24.135, 19.899, 26.136),
    (3.099, 22.403, 18.304, 24.472),
    (3.2, 20.665, 16.858, 22.464),
    (3.3, 18.731, 15.361, 20.416),
    (3.4, 17.667, 13.734, 19.728),
    (3.5, 16.046, 12.667, 17.54),
    (3.6, 15.529, 12.844, 17.484),
    (3.7, 13.619, 10.545, 15.974),
    (3.8, 13.384, 10.315, 15.67),
    (3.899, 11.937, 8.583, 14.344),
    (4.0, 11.622, 8.513, 13.658),
    (4.099, 10.334, 7.817, 12.328),
    (4.2, 10.116, 7.932, 12.361),
    (4.301, 9.055, 6.588, 11.17),
    (4.4, 9.2, 6.685, 11.015),
    (4.5, 8.48, 6.126, 10.395),
    (4.6, 8.006, 5.271, 9.9),
    (4.7, 8.238, 5.375, 10.884),
    (4.8, 6.609, 4.512, 9.253),
]


# Shared Gauss-Legendre quadrature nodes/weights
GL96_X, GL96_W = np.polynomial.legendre.leggauss(96)
GL48_X, GL48_W = np.polynomial.legendre.leggauss(48)
GL32_X, GL32_W = np.polynomial.legendre.leggauss(32)
GL16_X, GL16_W = np.polynomial.legendre.leggauss(16)


def branch_p(val):
    """Principal square root with Re(p) >= 0 and Im(p) <= 0 (e^{-i w t} retarded branch)."""
    p = np.sqrt(val + 0j)
    if p.real < 0 or (abs(p.real) < 1e-15 and p.imag > 0):
        p = -p
    return p


def f_T_BM_complex(u):
    """Transverse Lindhard/Boltzmann-Mermin nonlocal factor f_T(u) in C+."""
    u = np.asarray(u, dtype=np.complex128)
    out = np.empty_like(u)
    large = np.abs(u) > 40.0
    if np.any(large):
        inv2 = 1.0 / (u[large]**2)
        out[large] = 1.0 + 0.2*inv2 + (3.0/35.0)*inv2**2 + (1.0/21.0)*inv2**3 + (1.0/33.0)*inv2**4
    small = ~large
    if np.any(small):
        us = u[small]
        val = np.log(us - 1.0) - np.log(us + 1.0)
        out[small] = 1.5 * us**2 - 0.75 * us * (1.0 - us**2) * val
    return out


def f_T_BM_imag(v):
    """Exact real-valued transverse Boltzmann-Mermin factor f_T(i*v) for v > 0."""
    v = np.asarray(v, dtype=np.float64)
    out = np.empty_like(v)
    large = v > 50.0
    if np.any(large):
        inv2 = 1.0 / (v[large]**2)
        out[large] = 1.0 - 0.2*inv2 + (3.0/35.0)*inv2**2 - (1.0/21.0)*inv2**3 + (1.0/33.0)*inv2**4
    small = ~large
    if np.any(small):
        vs = v[small]
        out[small] = -1.5 * vs**2 + 1.5 * vs * (1.0 + vs**2) * np.arctan(1.0 / vs)
    return out


def Rs_Zs_BM_contour(w, kp, wp, gam, vF, phi=0.20):
    """
    Specular-reflection surface impedance Z_s and reflection coefficient R_s(w, kp)
    for the nonlocal Boltzmann-Mermin electron gas using exact Q4 contour rotation
    k_z = s * exp(-i*phi), avoiding both the Q1 electromagnetic pole and the Q1/Q3
    Landau-damping branch cut even at gamma = 0+.
    """
    q = np.sqrt(kp**2 - (w/c)**2) if w < c * kp else -1j * np.sqrt((w/c)**2 - kp**2)
    rot = np.exp(-1j * phi)
    k_scale = max(kp, w/c, wp/c * min(1.0, np.sqrt(w / max(gam, w, 1.0))), 1.0)
    bpts = [0.0, np.arctan(1e-4), np.arctan(1e-2), np.arctan(1e-1), np.arctan(0.5),
            np.arctan(1.0), np.arctan(2.0), np.arctan(10.0), np.arctan(1e2), np.arctan(1e4), 0.5*np.pi]
    I_tot = 0.0j
    for a_b, b_b in zip(bpts[:-1], bpts[1:]):
        th = 0.5*(b_b - a_b)*GL48_X + 0.5*(a_b + b_b)
        wt = 0.5*(b_b - a_b)*GL48_W
        s = k_scale * np.tan(th)
        jac = k_scale / (np.cos(th)**2) * rot
        kz = s * rot
        k = np.sqrt(kp**2 + kz**2)
        u = (w + 1j * gam) / (k * vF)
        eps = 1.0 - (wp**2 / (w * (w + 1j * gam))) * f_T_BM_complex(u)
        I_tot += np.sum(wt * jac / (kp**2 + kz**2 - eps * (w/c)**2))
    inv_peff = (2.0 / np.pi) * I_tot
    Zs = -1j * w * mu0 * inv_peff
    ratio = q * inv_peff
    Rs = (ratio - 1.0) / (ratio + 1.0)
    return Zs, Rs


# =============================================================================
# MODULE 1: CAUSAL-PASSIVITY SUM RULES I & II AND PROPAGATING-ONLY BOUND
# =============================================================================
print("=========================================================================")
print("MODULE 1: HERGLOTZ-NEVANLINNA SUM RULES I & II & PROPAGATING LOWER BOUND")
print("=========================================================================")

wp_Au = 9.0 * eV / hbar
gam_Au = 0.035 * eV / hbar
vF_Au = 1.40e6


def Rs_local(w, kp, eps_fn, mu_fn=lambda z: 1.0, D=None):
    """Exact s-polarized reflection coefficient for half-space (D=None) or slab thickness D."""
    if isinstance(w, complex) and abs(w.real) < 1e-15 and w.imag > 0:
        xi = w.imag
        q = np.hypot(kp, xi / c)
        ep = eps_fn(w)
        mu = mu_fn(w)
        p = np.sqrt(kp**2 + ep * mu * (xi / c)**2)
        rs = (mu * q - p) / (mu * q + p)
        if D is not None:
            e2 = np.exp(-2.0 * p * D)
            rs = rs * (1.0 - e2) / (1.0 - rs**2 * e2)
        Zs = (xi * mu0 / q) * (1.0 + rs) / (1.0 - rs)
        return Zs, rs
    q = np.sqrt(kp**2 - (w/c)**2) if w < c * kp else -1j * np.sqrt((w/c)**2 - kp**2)
    ep = eps_fn(w)
    mu = mu_fn(w)
    p = branch_p(kp**2 - ep * mu * (w / c)**2)
    rs = (mu * q - p) / (mu * q + p)
    if D is not None:
        e2 = np.exp(-2.0 * p * D)
        rs = rs * (1.0 - e2) / (1.0 - rs**2 * e2)
    Zs = (-1j * w * mu0 / q) * (1.0 + rs) / (1.0 - rs)
    return Zs, rs


def verify_sum_rule_I_local(name, kp, eps_fn, mu_fn=lambda z: 1.0, D=None, xi=0.0, t_lo=-12.0):
    """Verify Sum Rule I at imaginary frequency i*xi for a local planar medium."""
    if xi == 0.0:
        # Static limit (use 1j*1e-8 so even macroscopic slabs with w_diff ~ 5 rad/s reach static limit to <1e-10)
        _, rs0 = Rs_local(1j * 1e-8, kp, eps_fn, mu_fn, D)
        lhs = (1.0 + rs0.real) / kp
    else:
        _, rs_xi = Rs_local(1j * xi, kp, eps_fn, mu_fn, D)
        lhs = (1.0 + rs_xi.real) / np.hypot(kp, xi / c)
    w_lc = c * kp
    # Evanescent integral: [0, 0.9 w_lc] in log-w, [0.9 w_lc, w_lc] via w = w_lc sin(th)
    t_bpts = np.linspace(t_lo, np.log(0.9 * w_lc), 24)
    I_ev1 = 0.0
    if D is not None:
        # Smooth Gauss-Legendre quadrature avoids quad roundoff warnings on thin-tail slab integrand
        for a_t, b_t in zip(t_bpts[:-1], t_bpts[1:]):
            ts = 0.5*(b_t - a_t)*GL32_X + 0.5*(a_t + b_t)
            wt = 0.5*(b_t - a_t)*GL32_W
            for tv, wv in zip(ts, wt):
                w_v = np.exp(tv)
                I_ev1 += wv * (w_v**2 / (w_v**2 + xi**2)) * Rs_local(w_v, kp, eps_fn, mu_fn, D)[1].imag / np.sqrt(kp**2 - (w_v/c)**2)
        ths = 0.5*(0.5*np.pi - np.arcsin(0.9))*GL32_X + 0.5*(0.5*np.pi + np.arcsin(0.9))
        wt_th = 0.5*(0.5*np.pi - np.arcsin(0.9))*GL32_W
        I_ev2 = sum(
            wv * (w_lc*np.sin(th))/((w_lc*np.sin(th))**2 + xi**2) * c * Rs_local(w_lc*np.sin(th), kp, eps_fn, mu_fn, D)[1].imag
            for th, wv in zip(ths, wt_th)
        )
    else:
        for a_t, b_t in zip(t_bpts[:-1], t_bpts[1:]):
            val, _ = integrate.quad(
                lambda t: (np.exp(2*t) / (np.exp(2*t) + xi**2)) *
                          Rs_local(np.exp(t), kp, eps_fn, mu_fn, D)[1].imag /
                          np.sqrt(kp**2 - (np.exp(t)/c)**2),
                a_t, b_t, epsabs=0, epsrel=1e-10, limit=150
            )
            I_ev1 += val
        I_ev2, _ = integrate.quad(
            lambda th: (w_lc * np.sin(th)) / ((w_lc * np.sin(th))**2 + xi**2) *
                       c * Rs_local(w_lc * np.sin(th), kp, eps_fn, mu_fn, D)[1].imag,
            np.arcsin(0.9), 0.5 * np.pi, epsabs=0, epsrel=1e-11, limit=150
        )
    I_ev = (2.0 / np.pi) * (I_ev1 + I_ev2)
    # Propagating integral: w = w_lc cosh(s)
    s_bpts = [0.0, 0.1, 0.5, 1.5, 3.0, 5.0, 10.0, 18.0, 28.0]
    if name.startswith("Au Plasma"):
        s_th = np.arccosh(np.hypot(wp_Au, c * kp) / w_lc)
        s_bpts = sorted(set(s_bpts + [s_th]))
    elif name.startswith("Ni Plasma"):
        s_th = np.arccosh(np.hypot(wp_Ni, c * kp) / w_lc)
        s_bpts = sorted(set(s_bpts + [s_th]))
    I_pr = 0.0
    if D is not None:
        for a_s, b_s in zip(s_bpts[:-1], s_bpts[1:]):
            ss = 0.5*(b_s - a_s)*GL32_X + 0.5*(a_s + b_s)
            wt = 0.5*(b_s - a_s)*GL32_W
            for sv, wv in zip(ss, wt):
                w_v = w_lc * np.cosh(sv)
                I_pr += (2.0 / np.pi) * wv * (w_v / (w_v**2 + xi**2)) * c * (1.0 + Rs_local(w_v, kp, eps_fn, mu_fn, D)[1].real)
    else:
        for a_s, b_s in zip(s_bpts[:-1], s_bpts[1:]):
            val, _ = integrate.quad(
                lambda s: (w_lc * np.cosh(s)) / ((w_lc * np.cosh(s))**2 + xi**2) *
                          c * (1.0 + Rs_local(w_lc * np.cosh(s), kp, eps_fn, mu_fn, D)[1].real),
                a_s, b_s, epsabs=0, epsrel=1e-12, limit=200
            )
            I_pr += (2.0 / np.pi) * val
    rhs = I_ev + I_pr
    rel_err = abs(lhs - rhs) / abs(lhs)
    # Also check Sum Rule II at xi = 0 for all half-space models (finite lambda_eff = (1/kp)*(1+Rs0)/(1-Rs0))
    lam_str = ""
    if xi == 0.0 and abs(1.0 - rs0.real) > 1e-6 and D is None:
        lam_lhs = (1.0 / kp) * (1.0 + rs0.real) / (1.0 - rs0.real)
        if name.startswith("Au Plasma") or name.startswith("Ni Plasma"):
            # Integrable 1/sqrt(w^2 - w_th^2) singularity above w_th = sqrt(wp^2 + c^2 kp^2);
            # substitute w = w_th * cosh(u) -> dw = w_th sinh(u) du removes the singularity analytically!
            wp_loc = wp_Au if name.startswith("Au") else wp_Ni
            w_th = np.hypot(wp_loc, c * kp)
            # For Ni Plasma with Debye mu(w), integrate [0, w_th] via log-w then w = w_th sin(th) to remove edge kink
            I_below = 0.0
            if name.startswith("Ni"):
                t_b2 = np.linspace(t_lo, np.log(0.9 * w_th), 20)
                I_b1 = sum(
                    integrate.quad(
                        lambda t: Rs_local(np.exp(t), kp, eps_fn, mu_fn, D)[0].real / np.exp(t),
                        a_t, b_t, epsabs=0, epsrel=1e-9, limit=150
                    )[0] for a_t, b_t in zip(t_b2[:-1], t_b2[1:])
                )
                I_b2, _ = integrate.quad(
                    lambda th: Rs_local(w_th * np.sin(th), kp, eps_fn, mu_fn, D)[0].real *
                               np.cos(th) / (w_th * np.sin(th)**2),
                    np.arcsin(0.9), 0.5 * np.pi, epsabs=0, epsrel=1e-11, limit=150
                )
                I_below = I_b1 + I_b2
            u_bpts = [0.0, 0.2, 1.0, 3.0, 8.0, 18.0, 38.0]
            I_above = sum(
                integrate.quad(
                    lambda u: Rs_local(w_th * np.cosh(u), kp, eps_fn, mu_fn, D)[0].real *
                              np.sinh(u) / (w_th * np.cosh(u)**2),
                    a_u, b_u, epsabs=0, epsrel=1e-12, limit=200
                )[0] for a_u, b_u in zip(u_bpts[:-1], u_bpts[1:])
            )
            lam_rhs = (2.0 / (np.pi * mu0)) * (I_below + I_above)
        else:
            # Sum Rule II: (2/(pi*mu0)) int_0^inf Re Z_s(w, kp) / w^2 dw
            I_z_ev = sum(
                integrate.quad(
                    lambda t: Rs_local(np.exp(t), kp, eps_fn, mu_fn, D)[0].real / np.exp(t),
                    a_t, b_t, epsabs=0, epsrel=1e-9, limit=150
                )[0] for a_t, b_t in zip(t_bpts[:-1], t_bpts[1:])
            )
            I_z_mid, _ = integrate.quad(
                lambda w: Rs_local(w, kp, eps_fn, mu_fn, D)[0].real / w**2,
                0.9 * w_lc, w_lc, epsabs=0, epsrel=1e-11, limit=150
            )
            sz_bpts = [0.0, 0.2, 1.0, 3.0, 8.0, 18.0, 38.0]
            I_z_pr = sum(
                integrate.quad(
                    lambda s: Rs_local(w_lc * np.cosh(s), kp, eps_fn, mu_fn, D)[0].real *
                              np.sinh(s) / (w_lc * np.cosh(s)**2),
                    a_s, b_s, epsabs=0, epsrel=1e-11, limit=150
                )[0] for a_s, b_s in zip(sz_bpts[:-1], sz_bpts[1:])
            )
            lam_rhs = (2.0 / (np.pi * mu0)) * (I_z_ev + I_z_mid + I_z_pr)
        lam_err = abs(lam_lhs - lam_rhs) / abs(lam_lhs)
        assert lam_err < 1e-10, f"Sum Rule II failed for {name}: err={lam_err}"
        lam_str = f" | SR-II err={lam_err:.2e}"
    print(f"  {name:34s}: D_ev={kp*I_ev:.8f}, R_pr={kp*I_pr:.8f}, rel_err={rel_err:.2e}{lam_str}")
    return kp * I_ev, kp * I_pr, rel_err


eps_Au_Dr = lambda z: 1.0 - wp_Au**2 / (z * (z + 1j * gam_Au))
eps_Au_Pl = lambda z: 1.0 - wp_Au**2 / (z**2)
# Drude + interband Lorentz oscillator (illustrative Au d-band at 3.0 eV)
w_L, g_L, f_L = 3.0 * eV / hbar, 0.5 * eV / hbar, 4.0
eps_Au_DL = lambda z: eps_Au_Dr(z) + f_L * w_L**2 / (w_L**2 - z**2 - 1j * g_L * z)
# Cu slab (2611.25856 parameters)
wp_Cu, gam_Cu, D_Cu = 1.12e16, 1.93e13, 0.025
eps_Cu_Dr = lambda z: 1.0 - wp_Cu**2 / (z * (z + 1j * gam_Cu))
# Ferromagnetic Ni with causal Debye permeability (mu_0 = 110, tau_m = 1e-9 s)
wp_Ni, gam_Ni = 4.89 * eV / hbar, 0.0436 * eV / hbar
eps_Ni_Dr = lambda z: 1.0 - wp_Ni**2 / (z * (z + 1j * gam_Ni))
eps_Ni_Pl = lambda z: 1.0 - wp_Ni**2 / (z**2)
mu_Ni_Deb = lambda z: 1.0 + 109.0 / (1.0 - 1j * z * 1e-9)

_, _, err1 = verify_sum_rule_I_local("Au Drude (kp=2e6, xi=0)", 2e6, eps_Au_Dr, t_lo=-2.0)
_, _, err2 = verify_sum_rule_I_local("Au Drude (kp=2e6, xi=2.4e14)", 2e6, eps_Au_Dr, xi=2.4e14, t_lo=-2.0)
_, _, err3 = verify_sum_rule_I_local("Au Plasma (kp=2e6, xi=0)", 2e6, eps_Au_Pl, t_lo=-2.0)
_, _, err4 = verify_sum_rule_I_local("Au Drude+Lorentz (kp=2e6, xi=0)", 2e6, eps_Au_DL, t_lo=-2.0)
_, _, err5 = verify_sum_rule_I_local("Cu slab D=2.5cm (kp=20, xi=0)", 20.0, eps_Cu_Dr, D=D_Cu, t_lo=-14.0)
_, _, err6 = verify_sum_rule_I_local("Ni Drude+Debye mu (kp=2e6, xi=0)", 2e6, eps_Ni_Dr, mu_Ni_Deb, t_lo=-4.0)
_, _, err7 = verify_sum_rule_I_local("Ni Plasma+Debye mu (kp=2e6, xi=0)", 2e6, eps_Ni_Pl, mu_Ni_Deb, t_lo=-4.0)

assert err1 < 1e-10 and err2 < 1e-10 and err3 < 1e-10 and err4 < 1e-10
assert err5 < 1e-7 and err6 < 1e-10 and err7 < 1e-10

# Nonlocal Boltzmann-Mermin (300 K & gamma = 0 pure Landau damping) via Q4 contour rotation
kp_bm = 2e6
w_lc_bm = c * kp_bm
s_wp_bm = np.arccosh(wp_Au / w_lc_bm)
# Contour independence check at gamma = 0
for w_chk in [1e9, 1e13, 1e15, 2e16]:
    _, r_a = Rs_Zs_BM_contour(w_chk, kp_bm, wp_Au, 0.0, vF_Au, phi=0.15)
    _, r_b = Rs_Zs_BM_contour(w_chk, kp_bm, wp_Au, 0.0, vF_Au, phi=0.30)
    assert abs(r_a - r_b) < 1e-13, f"Contour mismatch at w={w_chk}: {abs(r_a-r_b)}"

for gam_val, lbl in [(gam_Au, "BM Au nonlocal (300K, kp=2e6)"), (0.0, "BM Au nonlocal (gam=0, Landau)")]:
    t_bpts = sorted([-4.0, 4.0, 12.0, 18.0, 22.0, 25.0, 28.0, np.log(kp_bm*vF_Au), 31.0, np.log(0.9*w_lc_bm)])
    I_ev1 = sum(
        integrate.quad(
            lambda t: Rs_Zs_BM_contour(np.exp(t), kp_bm, wp_Au, gam_val, vF_Au)[1].imag /
                      np.sqrt(kp_bm**2 - (np.exp(t)/c)**2),
            a_t, b_t, epsrel=1e-10, limit=100
        )[0] for a_t, b_t in zip(t_bpts[:-1], t_bpts[1:])
    )
    I_ev2, _ = integrate.quad(
        lambda th: c * Rs_Zs_BM_contour(w_lc_bm*np.sin(th), kp_bm, wp_Au, gam_val, vF_Au)[1].imag /
                   (w_lc_bm * np.sin(th)),
        np.arcsin(0.9), 0.5*np.pi, epsrel=1e-10, limit=100
    )
    s_bpts = [0.0, 0.2, 1.0, 2.5, s_wp_bm - 0.2, s_wp_bm, s_wp_bm + 0.2, 5.5, 10.0, 20.0]
    I_pr = sum(
        integrate.quad(
            lambda s: c * (1.0 + Rs_Zs_BM_contour(w_lc_bm*np.cosh(s), kp_bm, wp_Au, gam_val, vF_Au)[1].real) /
                      (w_lc_bm * np.cosh(s)),
            a_s, b_s, epsrel=1e-10, limit=100
        )[0] for a_s, b_s in zip(s_bpts[:-1], s_bpts[1:])
    )
    D_ev_bm = (2.0 / np.pi) * kp_bm * (I_ev1 + I_ev2)
    R_pr_bm = (2.0 / np.pi) * kp_bm * I_pr
    err_bm = abs(1.0 - (D_ev_bm + R_pr_bm))
    assert err_bm < 1e-6, f"BM Sum Rule I error too large: {err_bm}"
    print(f"  {lbl:34s}: D_ev={D_ev_bm:.8f}, R_pr={R_pr_bm:.8f}, rel_err={err_bm:.2e}")

# Propagating-only causal lower bound for Au across separations a = 0.2 .. 4.8 um
print("\nPropagating-only causal lower bound (Au Drude optical data, D_evan = 0):")
def R_prop_Au(kp):
    w_lc = c * kp
    s_pts = [0.0, 0.3, 1.0, 2.5, 6.0, 14.0, 28.0]
    I_pr = (2.0 / np.pi) * sum(
        integrate.quad(
            lambda s: c * (1.0 + Rs_local(w_lc * np.cosh(s), kp, eps_Au_Dr)[1].real) / (w_lc * np.cosh(s)),
            s_pts[i], s_pts[i+1], epsabs=0, epsrel=1e-10, limit=150
        )[0] for i in range(len(s_pts) - 1)
    )
    return kp * I_pr

def lam_prop_Au(kp):
    w_lc = c * kp
    s_pts = [0.0, 0.3, 1.0, 2.5, 6.0, 14.0, 28.0]
    val = (2.0 / (np.pi * mu0)) * sum(
        integrate.quad(
            lambda s: Rs_local(w_lc * np.cosh(s), kp, eps_Au_Dr)[0].real * np.sinh(s) / (w_lc * np.cosh(s)**2),
            s_pts[i], s_pts[i+1], epsabs=0, epsrel=1e-10, limit=150
        )[0] for i in range(len(s_pts) - 1)
    )
    return val

lam_p_Au = c / wp_Au
print(f"  Au plasma penetration depth lambda_p = c/wp = {lam_p_Au*1e9:.2f} nm")
for a_um in [0.2, 0.5, 1.0, 2.2, 3.0, 4.8]:
    kp = 1.0 / (2.0 * a_um * 1e-6)
    rpr = R_prop_Au(kp)
    lpr = lam_prop_Au(kp)
    p_pl = np.hypot(kp, wp_Au / c)
    one_plus_rpl = 2.0 * kp / (kp + p_pl)
    assert rpr > one_plus_rpl, "Propagating-only bound should exceed plasma 1+Rs!"
    assert lpr > lam_p_Au, "Propagating-only lambda_prop should exceed lambda_p!"
    print(f"  a={a_um:3.1f} um (kp={kp:.2e} m^-1, c*kp/gam={c*kp/gam_Au:6.2f}): R_prop={rpr:.5f} > 1+Rs_pl={one_plus_rpl:.5f} | lam_prop={lpr*1e9:.2f} nm > lam_p={lam_p_Au*1e9:.2f} nm")

# =============================================================================
# MODULE 2: UNIFIED SPECTRAL NERNST CRITERION AT a = 500 nm (Au)
# =============================================================================
print("\n=========================================================================")
print("MODULE 2: UNIFIED SPECTRAL NERNST CRITERION S_TE(a=500nm, T) (Au)")
print("=========================================================================")

def r_TE_BM_imag_vec(xi, kp_arr, wp, gam, vF):
    kp = np.asarray(kp_arr, dtype=np.float64)[:, None]
    q = np.hypot(kp, xi / c)
    k_scale = np.maximum(np.maximum(kp, xi / c), max(wp/c * min(1.0, np.sqrt(xi / max(gam, xi, 1.0))), 1e5))
    bpts = [0.0, np.arctan(1e-3), np.arctan(1e-1), np.arctan(1.0), np.arctan(10.0), 0.5*np.pi]
    th_all = np.concatenate([0.5*(b - a)*GL32_X + 0.5*(a + b) for a, b in zip(bpts[:-1], bpts[1:])])[None, :]
    wt_all = np.concatenate([0.5*(b - a)*GL32_W for a, b in zip(bpts[:-1], bpts[1:])])[None, :]
    kz = k_scale * np.tan(th_all)
    jac = k_scale / (np.cos(th_all)**2)
    k = np.hypot(kp, kz)
    v = (xi + gam) / (k * vF)
    eps_T = 1.0 + (wp**2 / (xi * (xi + gam))) * f_T_BM_imag(v)
    I_tot = np.sum(wt_all * jac / (k**2 + eps_T * (xi / c)**2), axis=1)
    ratio = q[:, 0] * (2.0 / np.pi) * I_tot
    return (ratio - 1.0) / (ratio + 1.0)

def F_TE_plates(a, T, model, gam0=0.0):
    gam = gam0 + gam_Au * (T / 300.0)**2
    xi_1 = 2.0 * np.pi * kB * T / hbar
    splits = [0.0, 0.5, 2.0, 8.0, 20.0, 40.0]
    s_nodes = np.concatenate([0.5*(b - a_s)*GL16_X + 0.5*(a_s + b) for a_s, b in zip(splits[:-1], splits[1:])])
    s_weights = np.concatenate([0.5*(b - a_s)*GL16_W for a_s, b in zip(splits[:-1], splits[1:])])

    def mode_int(l):
        xi = l * xi_1
        u_min = 2.0 * a * xi / c
        if u_min > 42.0:
            return 0.0
        u = u_min + s_nodes
        q = u / (2.0 * a)
        kp = np.sqrt(np.maximum(q**2 - (xi / c)**2, 0.0))
        if l == 0:
            if model == 'plasma':
                p = np.hypot(kp, wp_Au / c)
                r = (kp - p) / (kp + p)
            else:
                r = np.zeros_like(kp)
        else:
            if model == 'plasma':
                eps = 1.0 + wp_Au**2 / xi**2
                p = np.sqrt(kp**2 + eps * (xi / c)**2)
                r = (q - p) / (q + p)
            elif model in ('drude_ideal', 'drude_imp'):
                eps = 1.0 + wp_Au**2 / (xi * (xi + gam))
                p = np.sqrt(kp**2 + eps * (xi / c)**2)
                r = (q - p) / (q + p)
            elif model == 'BM_ideal':
                r = r_TE_BM_imag_vec(xi, kp, wp_Au, gam, vF_Au)
        return (kB * T / (8.0 * np.pi * a**2)) * np.sum(s_weights * u * np.log(1.0 - (r**2) * np.exp(-u)))

    F_tot = 0.5 * mode_int(0)
    L_cut = 30
    for l in range(1, L_cut):
        F_tot += mode_int(l)
        if 2.0 * a * l * xi_1 / c > 40.0:
            return F_tot
    u1 = 2.0 * a * xi_1 / c
    x_max = 42.0 / u1
    if x_max > L_cut:
        # Split tail cleanly in log(x) up to u_min=0.5, then in linear u_min across [0.5, 42]
        x_mid = max(float(L_cut), 0.5 / u1)
        I_tail = 0.0
        if x_mid > L_cut:
            t_splits = np.linspace(np.log(L_cut), np.log(x_mid), 6)
            for ta, tb in zip(t_splits[:-1], t_splits[1:]):
                ts = 0.5*(tb - ta)*GL16_X + 0.5*(ta + tb)
                wt = 0.5*(tb - ta)*GL16_W
                for tv, wv in zip(ts, wt):
                    xv = np.exp(tv)
                    I_tail += wv * xv * mode_int(xv)
        u_start = max(L_cut * u1, 0.5)
        u_splits = [u_start, 2.0, 8.0, 20.0, 42.0]
        u_splits = sorted(set([u for u in u_splits if u >= u_start]))
        for ua, ub in zip(u_splits[:-1], u_splits[1:]):
            us_v = 0.5*(ub - ua)*GL16_X + 0.5*(ua + ub)
            wt = 0.5*(ub - ua)*GL16_W
            for uv, wv in zip(us_v, wt):
                I_tail += wv * (1.0 / u1) * mode_int(uv / u1)
        fL = mode_int(float(L_cut))
        fpL = mode_int(L_cut + 0.5) - mode_int(L_cut - 0.5)
        F_tot += I_tail + 0.5 * fL - fpL / 12.0
    return F_tot

a_nernst = 500e-9
S_jump_val, _ = integrate.quad(
    lambda kp: kp * np.log(1.0 - ((kp - np.hypot(kp, wp_Au/c))/(kp + np.hypot(kp, wp_Au/c)))**2 * np.exp(-2*a_nernst*kp)),
    0.0, 40.0 / a_nernst, limit=200
)
S_jump = (kB / (4.0 * np.pi)) * S_jump_val
print(f"Exact spectral-jump formula S_Cas(500nm, 0+) = {S_jump*1e12:.6f} pJ/(m^2 K) ({S_jump/(kB/(4*np.pi*a_nernst**2)):.6f} * kB/(4*pi*a^2))")
print(f"  {'T(K)':>8} | {'Drude_ideal':>13} {'Drude_imp':>13} {'Plasma':>13} {'BM_ideal':>13}")
nernst_rows = {}
for T in [100.0, 10.0, 1.0, 0.1, 0.01, 0.001, 0.0001]:
    dT = 0.02 * T
    vals = []
    for mod, g0 in [('drude_ideal', 0.0), ('drude_imp', 1e-3*gam_Au), ('plasma', 0.0), ('BM_ideal', 0.0)]:
        S_v = -(F_TE_plates(a_nernst, T + dT, mod, g0) - F_TE_plates(a_nernst, T - dT, mod, g0)) / (2.0 * dT) * 1e12
        vals.append(S_v)
    nernst_rows[T] = vals
    print(f"  {T:8.4f} | {vals[0]:+13.6f} {vals[1]:+13.6f} {vals[2]:+13.6f} {vals[3]:+13.6f}")

# Assert spectral Nernst theorem quantitatively:
assert abs(nernst_rows[0.0001][0] - S_jump*1e12) / abs(S_jump*1e12) < 1e-4, "Drude ideal must converge to S_jump!"
assert abs(nernst_rows[0.01][2]) < 1e-5 and abs(nernst_rows[0.0001][2]) < 1e-4, "Plasma entropy must vanish at T->0!"
assert abs(nernst_rows[0.0001][3]) < 0.02 * abs(S_jump*1e12), "BM ideal-lattice entropy must drop >50x toward 0 via Landau damping!"
assert abs(nernst_rows[0.0001][1]) < 0.07 * abs(S_jump*1e12), "Drude+impurity entropy must approach 0 at T->0!"

# =============================================================================
# MODULE 3: PASSIVITY NO-GO & FULL 150-POINT AUDIT OF arXiv:2611.25856
# =============================================================================
print("\n=========================================================================")
print("MODULE 3: PASSIVITY NO-GO & 150-POINT AUDIT OF arXiv:2611.25856 (Cu)")
print("=========================================================================")

assert len(DKMM2026_DATA) == 150 and len(DKMM2026_PHI) == 60
max_abs_err = 0.0
max_phi_err = 0.0
for key, (absB, dabsB, reB, dreB, imB, dimB) in DKMM2026_DATA.items():
    max_abs_err = max(max_abs_err, abs(absB - np.hypot(reB, imB)))
    phi_rec = np.degrees(np.arctan2(imB, reB))
    if key in DKMM2026_PHI:
        max_phi_err = max(max_phi_err, abs(phi_rec - DKMM2026_PHI[key][0]))
print(f"Internal consistency (150 pts): max||B|-hypot(Re,Im)| = {max_abs_err:.4f} nT, max|phi-atan2| = {max_phi_err:.4f} deg")
assert max_abs_err < 0.005 and max_phi_err < 0.005

m0_Cu = 2.98e-3
A_eff_s = 2.490e-2
sigma_Cu = 5.77e7
pref_Cu = (mu0 * m0_Cu / (4.0 * np.pi)) * 1e9  # nT * m^3

# Discretize k_perp integral operator A_{i,n} = -pref * k_n^2 J_1(k_n x_i) e^{-2 h_i k_n} dk_n
k_edges = np.concatenate([
    np.linspace(0.0, 50.0, 251),
    np.linspace(50.5, 400.0, 700),
    np.linspace(402.0, 1500.0, 250)
])
k_mid = 0.5 * (k_edges[:-1] + k_edges[1:])
dk = np.diff(k_edges)
hs = [42, 46, 50, 56, 62]
xs = [42, 46, 50, 54, 58, 62]
pairs = [(h, x) for h in hs for x in xs]
A_op = np.zeros((len(pairs), len(k_mid)))
for i, (h, x) in enumerate(pairs):
    A_op[i, :] = -pref_Cu * (k_mid**2) * special.j1(k_mid * (x * 1e-3)) * np.exp(-2.0 * (h * 1e-3) * k_mid) * dk

# Single-point ceiling for 0 <= Im R_s <= 1:
max_pos_ImB = np.sum(np.maximum(A_op, 0.0), axis=1)
idx_42_42 = pairs.index((42, 42))
idx_62_42 = pairs.index((62, 42))
y12_42, s12_42 = DKMM2026_DATA[(12, 42, 42)][4], DKMM2026_DATA[(12, 42, 42)][5]
y50_42, s50_42 = DKMM2026_DATA[(50, 42, 42)][4], DKMM2026_DATA[(50, 42, 42)][5]
y12_62, s12_62 = DKMM2026_DATA[(12, 62, 42)][4], DKMM2026_DATA[(12, 62, 42)][5]
y50_62, s50_62 = DKMM2026_DATA[(50, 62, 42)][4], DKMM2026_DATA[(50, 62, 42)][5]
z12_42 = (y12_42 - max_pos_ImB[idx_42_42]) / s12_42
z50_42 = (y50_42 - max_pos_ImB[idx_42_42]) / s50_42
rat12_62 = y12_62 / max_pos_ImB[idx_62_42]
rat50_62 = y50_62 / max_pos_ImB[idx_62_42]
print(f"Single-point passivity ceiling (0 <= Im R_s <= 1):")
print(f"  (h=42,x=42 mm): max Im B_x <= +{max_pos_ImB[idx_42_42]:.4f} nT | 12Hz: +{y12_42:.2f}±{s12_42:.2f} nT ({z12_42:.1f} sigma) | 50Hz: +{y50_42:.2f}±{s50_42:.2f} nT ({z50_42:.1f} sigma!)")
print(f"  (h=62,x=42 mm): max Im B_x <= +{max_pos_ImB[idx_62_42]:.4f} nT | 12Hz: +{y12_62:.2f}±{s12_62:.2f} nT ({rat12_62:.1f}x ceiling) | 50Hz: +{y50_62:.2f}±{s50_62:.2f} nT ({rat50_62:.1f}x ceiling!)")
assert z50_42 > 400.0 and rat50_62 > 500.0 and rat12_62 > 600.0

# Sum Rule I contradiction even WITHOUT |R_s| <= 1 (allows arbitrary ferromagnetic/nonlocal media):
fds_arr = np.array([12.0, 15.0, 20.0, 25.0, 50.0])
y_62_band = np.array([DKMM2026_DATA[(int(f), 62, 42)][4] for f in fds_arr])
W_band = y_62_band / max_pos_ImB[idx_62_42]  # min sup_k Im R_s(f, k) at each f
D_sr_viol = (2.0 / np.pi) * np.trapezoid(W_band, np.log(fds_arr))
print(f"  Even WITHOUT |R_s|<=1: (62,42 mm) band [12,50]Hz forces <sup_k Im R_s> >= {W_band.min():.1f}..{W_band.max():.1f} => D_evan >= {D_sr_viol:.1f} >> 2 (violates Sum Rule I by >{D_sr_viol/2:.0f}x!)")
assert D_sr_viol > 200.0

# Joint 30-point L_inf passivity LP for RAW vs SIGN-FLIPPED at each frequency:
print("Joint 30-point L_inf LP under 0 <= Im R_s(k) <= 1 (RAW vs SIGN-FLIPPED):")
N_k, M_p = len(k_mid), len(pairs)
for fd in [12, 15, 20, 25, 50]:
    y = np.array([DKMM2026_DATA[(fd, h, x)][4] for h, x in pairs])
    sig = np.array([DKMM2026_DATA[(fd, h, x)][5] for h, x in pairs])
    c_obj = np.zeros(1 + N_k); c_obj[0] = 1.0
    A2 = np.zeros((2 * M_p, 1 + N_k))
    A2[:M_p, 0] = -sig; A2[:M_p, 1:] = A_op
    A2[M_p:, 0] = -sig; A2[M_p:, 1:] = -A_op
    b_raw = np.concatenate([y, -y])
    b_flp = np.concatenate([-y, y])
    bnds = [(0.0, None)] + [(0.0, 1.0)] * N_k
    res_raw = optimize.linprog(c_obj, A_ub=A2, b_ub=b_raw, bounds=bnds, method='highs')
    res_flp = optimize.linprog(c_obj, A_ub=A2, b_ub=b_flp, bounds=bnds, method='highs')
    assert res_raw.success and res_flp.success
    assert res_raw.x[0] > 50.0 and res_flp.x[0] < 4.0
    print(f"  f={fd:2d}Hz: min L_inf violation RAW = {res_raw.x[0]:6.2f} sigma vs SIGN-FLIPPED = {res_flp.x[0]:5.2f} sigma")

# Exact Drude slab comparison across all 150 points + emf linear regression
def calc_drude_Cu(f_d, h_mm, x_mm):
    h, x = h_mm * 1e-3, x_mm * 1e-3
    wd = 2.0 * np.pi * f_d
    kd = wd / c
    eps = 1.0 - wp_Cu**2 / (wd * (wd + 1j * gam_Cu))
    def itg(k):
        q = np.sqrt(k**2 - kd**2)
        p = branch_p(k**2 - eps * kd**2)
        e2 = np.exp(-2.0 * p * D_Cu)
        coth = (1.0 + e2) / (1.0 - e2)
        Rs = (q**2 - p**2) / (q**2 + p**2 + 2.0 * p * q * coth)
        return k**2 * special.j1(k * x) * Rs * np.exp(-2.0 * h * q)
    rv, _ = integrate.quad(lambda k: itg(k).real, kd, 40.0 / h, limit=200)
    iv, _ = integrate.quad(lambda k: itg(k).imag, kd, 40.0 / h, limit=200)
    return -pref_Cu * (rv + 1j * iv)

deltas, dphis_all, dphis_25_50 = [], [], []
V_expt_list, V_drude_list = [], []
for (fd, h, x), (absB, _, reB, _, imB, _) in sorted(DKMM2026_DATA.items()):
    Bd = calc_drude_Cu(fd, h, x)
    phi_e = np.degrees(np.arctan2(imB, reB))
    phi_d = np.degrees(np.angle(Bd))  # negative in e^{-i w t}
    deltas.append((abs(Bd) - absB) / absB)
    dphis_all.append(phi_e - (-phi_d))
    if fd >= 25:
        dphis_25_50.append(phi_e - (-phi_d))
    V_expt_list.append(absB * 2.0 * np.pi * fd * A_eff_s)   # nV
    V_drude_list.append(abs(Bd) * 2.0 * np.pi * fd * A_eff_s)  # nV

deltas = np.array(deltas)
dphis_all = np.array(dphis_all)
dphis_25_50 = np.array(dphis_25_50)
V_expt_arr = np.array(V_expt_list)
V_drude_arr = np.array(V_drude_list)
slope_V, intercept_V = np.polyfit(V_drude_arr, V_expt_arr, 1)
rel_rms_V = np.sqrt(np.mean(((V_expt_arr - (slope_V * V_drude_arr + intercept_V)) / V_expt_arr)**2))
print(f"\nAll 150 points vs Drude slab:")
print(f"  Magnitude deficit delta = (|B_D|-|B_e|)/|B_e|: min={deltas.min()*100:.2f}%, max={deltas.max()*100:.2f}%, mean={deltas.mean()*100:.2f}%")
print(f"  Sign-corrected phase diff phi_e - (-phi_D):    mean={dphis_all.mean():+.2f} deg, std={dphis_all.std():.2f} deg (at 25-50 Hz: mean={dphis_25_50.mean():+.2f} deg, std={dphis_25_50.std():.2f} deg)")
print(f"  Global emf regression (150 pts): V_expt = {slope_V:.4f} * V_Drude {intercept_V:+.2f} nV (relative RMS = {rel_rms_V*100:.2f}%)")
assert 0.08 < deltas.min() < 0.10 and 0.40 < deltas.max() < 0.42
assert abs(dphis_all.mean()) < 1.5 and abs(dphis_25_50.mean()) < 0.7
assert abs(slope_V - 0.9101) < 0.002 and abs(intercept_V + 19.19) < 0.5 and rel_rms_V < 0.03

# Audit of the 5 published emf values at h=x=42 mm (2611.25856 Sec. IV)
print("Audit of published h=x=42 mm emf values (2611.25856 Sec. IV) vs figDKMM-4.ps:")
for fd, e_raw, e_sub in [(50, 2173.0, 2152.0), (25, 945.0, 924.0), (20, 707.0, 686.0), (15, 487.0, 466.0), (12, 381.0, 360.0)]:
    B_fig = DKMM2026_DATA[(fd, 42, 42)][0]
    B_raw = e_raw / (2.0 * np.pi * fd * A_eff_s)
    B_sub = e_sub / (2.0 * np.pi * fd * A_eff_s)
    print(f"  f={fd:2d}Hz: fig4={B_fig:6.2f} nT | from E_raw={e_raw:6.1f} nV -> {B_raw:6.2f} nT | from E_sub={e_sub:6.1f} nV -> {B_sub:6.2f} nT")
assert abs(DKMM2026_DATA[(12, 42, 42)][0] - 381.0 / (2*np.pi*12*A_eff_s)) < 0.1

# =============================================================================
# MODULE 4: EXACT 3D AXISYMMETRIC FINITE-PLATE VIE EDDY-CURRENT AUDIT
# =============================================================================
print("\n=========================================================================")
print("MODULE 4: EXACT 3D AXISYMMETRIC FINITE-PLATE VIE EDDY-CURRENT AUDIT")
print("=========================================================================")

def ring_Br(rho, z, rhop, zp):
    dz = z - zp
    r_plus2 = (rho + rhop)**2 + dz**2
    r_minus2 = (rho - rhop)**2 + dz**2
    m = 4.0 * rho * rhop / r_plus2
    return (mu0 / (2.0 * np.pi)) * (dz / (rho * np.sqrt(r_plus2))) * (
        -special.ellipk(m) + (rhop**2 + rho**2 + dz**2) / r_minus2 * special.ellipe(m)
    )

def solve_finite_disk_VIE(f_d, h, xs_m, Rp, Nr=45, Nz=16):
    wd = 2.0 * np.pi * f_d
    r_edges = Rp * (np.linspace(0.0, 1.0, Nr + 1)**1.3)
    r_mid = 0.5 * (r_edges[:-1] + r_edges[1:])
    dr = np.diff(r_edges)
    z_edges = -D_Cu * (np.linspace(0.0, 1.0, Nz + 1)**1.2)
    z_mid = 0.5 * (z_edges[:-1] + z_edges[1:])
    dz = np.abs(np.diff(z_edges))
    Rg, Zg = np.meshgrid(r_mid, z_mid, indexing='ij')
    dRg, dZg = np.meshgrid(dr, dz, indexing='ij')
    pr, pz, ar = Rg.ravel(), Zg.ravel(), (dRg * dZg).ravel()
    denom = (pr[:, None] + pr[None, :])**2 + (pz[:, None] - pz[None, :])**2
    m = 4.0 * pr[:, None] * pr[None, :] / denom
    np.fill_diagonal(m, 0.5)
    G = (mu0 / np.pi) * np.sqrt(pr[None, :] / pr[:, None]) * (
        (1.0 - 0.5 * m) * special.ellipk(m) - special.ellipe(m)
    ) / np.sqrt(m)
    R_gmd = 0.2235 * (dRg.ravel() + dZg.ravel())
    np.fill_diagonal(G, (mu0 / (2.0 * np.pi)) * (np.log(8.0 * pr / R_gmd) - 2.0))
    A_dip = -(mu0 * m0_Cu / (4.0 * np.pi)) * pr / ((pr**2 + (pz - h)**2)**1.5)
    I_sol = np.linalg.solve(np.diag(1.0 / ar) - 1j * wd * sigma_Cu * G, 1j * wd * sigma_Cu * A_dip)
    return np.array([np.sum(ring_Br(x, h, pr, pz) * I_sol) * 1e9 for x in xs_m])

# Benchmark Rp = 0.80 m against exact infinite slab
for fd, h_mm in [(12, 42), (50, 62)]:
    B_big = solve_finite_disk_VIE(fd, h_mm*1e-3, [0.042, 0.062], Rp=0.80, Nr=65, Nz=18)
    B_inf = np.array([calc_drude_Cu(fd, h_mm, 42), calc_drude_Cu(fd, h_mm, 62)])
    rel = np.abs(B_big - B_inf) / np.abs(B_inf) * 100.0
    print(f"  Benchmark Rp=0.80m (f={fd:2d}Hz, h={h_mm}mm): rel diff vs inf slab = {rel[0]:.3f}%, {rel[1]:.3f}%")
    assert np.all(rel < 1.0)

# Mesh convergence check (45x16 vs 60x20) at Rp = 16.926 cm (equal area to 30x30 cm^2)
B_45 = solve_finite_disk_VIE(12, 0.062, [0.062], Rp=0.16926, Nr=45, Nz=16)[0]
B_60 = solve_finite_disk_VIE(12, 0.062, [0.062], Rp=0.16926, Nr=60, Nz=20)[0]
mesh_diff = abs(B_60 - B_45) / abs(B_60) * 100.0
print(f"  Mesh convergence (45x16 vs 60x20, 12Hz, h=x=62mm): diff = {mesh_diff:.4f}%")
assert mesh_diff < 0.05

# Finite-plate effect for Rp = 15.0 cm (inscribed) and Rp = 16.926 cm (equal-area)
max_shift_15, max_shift_17 = 0.0, 0.0
for fd in [12, 25, 50]:
    for h_mm in [42, 62]:
        B_inf = np.array([calc_drude_Cu(fd, h_mm, 42), calc_drude_Cu(fd, h_mm, 62)])
        B_15 = solve_finite_disk_VIE(fd, h_mm*1e-3, [0.042, 0.062], Rp=0.15, Nr=45, Nz=16)
        B_17 = solve_finite_disk_VIE(fd, h_mm*1e-3, [0.042, 0.062], Rp=0.16926, Nr=45, Nz=16)
        s15 = (np.abs(B_15) / np.abs(B_inf) - 1.0) * 100.0
        s17 = (np.abs(B_17) / np.abs(B_inf) - 1.0) * 100.0
        dp15 = np.degrees(np.angle(B_15) - np.angle(B_inf))
        dp17 = np.degrees(np.angle(B_17) - np.angle(B_inf))
        max_shift_15 = max(max_shift_15, np.max(np.abs(s15)))
        max_shift_17 = max(max_shift_17, np.max(np.abs(s17)))
        print(f"  f={fd:2d}Hz h={h_mm}mm: Rp=15.0cm shift=[{s15[0]:+.2f}%, {s15[1]:+.2f}%] dphi=[{dp15[0]:+.2f},{dp15[1]:+.2f}]deg | Rp=16.93cm shift=[{s17[0]:+.2f}%, {s17[1]:+.2f}%] dphi=[{dp17[0]:+.2f},{dp17[1]:+.2f}]deg")
assert max_shift_15 < 2.5 and max_shift_17 < 1.5

# =============================================================================
# =============================================================================
# MODULE 5: GENUINELY k_perp-DEPENDENT BOUNDS ON D_evan(k_perp)
#           (BIMONTE 2021 Au CASIMIR DATA vs MACROSCOPIC Au & Cu DIPOLE DATA)
# =============================================================================
print("\n=========================================================================")
print("MODULE 5: k_perp-DEPENDENT SPECTRAL-WEIGHT BOUNDS ON D_evan(k_perp)")
print("=========================================================================")

R_sp = 149.7e-6
T_exp = 295.25
kp_tab = np.logspace(1, 8, 160)
Rpr_tab = np.array([R_prop_Au(k) for k in kp_tab])


def R_prop_interp(kp):
    return np.interp(np.log10(np.maximum(kp, 1e1)), np.log10(kp_tab), Rpr_tab)


def F_lpos_PEC(a):
    """Conservative PFA PEC upper bound on all l >= 1 Matsubara modes (fN)."""
    xi_1 = 2.0 * np.pi * kB * T_exp / hbar
    c_fac = 2.0 * np.pi * R_sp * 1e15 * (kB * T_exp / (8.0 * np.pi * a**2))
    F_pec = 0.0
    l = 1
    while True:
        u_min = 2.0 * a * (l * xi_1) / c
        if u_min > 45.0:
            break
        Ipec, _ = integrate.quad(
            lambda u: -2.0 * u * np.log(1.0 - np.exp(-u)),
            u_min, u_min + 45.0, limit=150
        )
        F_pec += c_fac * Ipec
        if c_fac * Ipec < 1e-10 and l > 5:
            break
        l += 1
    return F_pec


def F_te_pfa_func(a, D_fn, k_breaks=()):
    """Exact PFA l=0 TE force (fN) for arbitrary D_evan(k_perp) with non-paramagnetic Au (R_s <= 0)."""
    fac = 2.0 * np.pi * R_sp * 1e15 * 0.5 * (kB * T_exp / (8.0 * np.pi * a**2))
    u_breaks = sorted(set(
        [0.0, 1.0, 4.0, 12.0, 25.0, 45.0] +
        [2.0 * a * kb for kb in k_breaks if 0.0 < 2.0 * a * kb < 45.0]
    ))
    tot = 0.0
    for ua, ub in zip(u_breaks[:-1], u_breaks[1:]):
        us = 0.5 * (ub - ua) * GL32_X + 0.5 * (ua + ub)
        ws = 0.5 * (ub - ua) * GL32_W
        ks = us / (2.0 * a)
        rs = np.minimum(0.0, -1.0 + R_prop_interp(ks) + D_fn(ks))
        tot += np.sum(ws * (-us * np.log(1.0 - rs**2 * np.exp(-us))))
    return fac * tot


# Precompute 1D CubicSpline for universal PEC-sphere azimuthal integral:
# g_m(x) = int_0^1 2*u * [exp(-x*(1-u))*ive(2*m, u*x) - delta_{m,0}*exp(-x)] du
_gx20, _gw20 = np.polynomial.legendre.leggauss(20)
_u_splits = [0.0, 0.85, 0.98, 0.998, 0.9998, 1.0]
_u_gm = np.concatenate([0.5 * (b - a_u) * _gx20 + 0.5 * (a_u + b) for a_u, b in zip(_u_splits[:-1], _u_splits[1:])])
_w_gm = np.concatenate([0.5 * (b - a_u) * _gw20 for a_u, b in zip(_u_splits[:-1], _u_splits[1:])])
_wu2_gm = (2.0 * _w_gm * _u_gm)[:, None]
_s_gm = np.linspace(0.0, np.log1p(1e5), 1000)
_x_gm = np.expm1(_s_gm)
_ux_gm = _u_gm[:, None] * _x_gm[None, :]
_exp_u_gm = np.exp(-_x_gm[None, :] * (1.0 - _u_gm[:, None]))
_g_splines = []
for _m in range(41):
    _itg = _exp_u_gm * special.ive(2 * _m, _ux_gm) - (np.exp(-_x_gm)[None, :] if _m == 0 else 0.0)
    _g_splines.append(CubicSpline(_s_gm, np.sum(_wu2_gm * _itg, axis=0)))

# Verify 1D spline accuracy directly against direct quadrature
_x_chk = np.array([1e-3, 0.1, 1.0, 10.0, 100.0, 1000.0, 1e4])
_max_sp_err = 0.0
for _m in [0, 1, 5, 20, 40]:
    _ex = np.sum(
        _wu2_gm * (np.exp(-_x_chk[None, :] * (1.0 - _u_gm[:, None])) * special.ive(2 * _m, _u_gm[:, None] * _x_chk[None, :]) -
                   (np.exp(-_x_chk)[None, :] if _m == 0 else 0.0)),
        axis=0
    )
    _max_sp_err = max(_max_sp_err, float(np.max(np.abs(_ex - _g_splines[_m](np.log1p(_x_chk))))))
assert _max_sp_err < 1e-8, f"g_m spline error too large: {_max_sp_err}"


def build_split_gl_quad(z, k_breaks=(), n_per_seg=12):
    """Composite Gauss-Legendre radial quadrature split cleanly at discontinuities k_breaks."""
    glx, glw = np.polynomial.legendre.leggauss(n_per_seg)
    base_pts = [0.0, 0.15 / z, 0.6 / z, 2.0 / z, 6.0 / z, 15.0 / z, 30.0 / z]
    pts = sorted(set(base_pts + [kb for kb in k_breaks if 0.0 < kb < 30.0 / z]))
    clean = [pts[0]]
    for p in pts[1:]:
        if p - clean[-1] > 1e-6 / z:
            clean.append(p)
    ks = np.concatenate([0.5 * (b - a_k) * glx + 0.5 * (a_k + b) for a_k, b in zip(clean[:-1], clean[1:])])
    ws = np.concatenate([0.5 * (b - a_k) * glw for a_k, b in zip(clean[:-1], clean[1:])])
    return ks, ws


def precompute_sphere_plate_l0_split(z, k_breaks=(), n_per_seg=12, m_max=40):
    """
    Exact sphere-plate l=0 plane-wave scattering (2104.03857 Sec. 4) with a PEC sphere
    and discontinuity-aligned radial Gauss-Legendre quadrature.
    Returns (F_tm_fN, k_i, w_i, eval_F_te, K0_ex_vec_fN, max_raw_K_pos).
    """
    k_i, w_i = build_split_gl_quad(z, k_breaks, n_per_seg=n_per_seg)
    N_rad = len(k_i)
    sqk = np.sqrt(k_i)
    x_mat = 2.0 * R_sp * np.outer(sqk, sqk)
    s_mat = np.log1p(x_mat)
    exp_stab = np.exp(-R_sp * (sqk[:, None] - sqk[None, :])**2 - z * (k_i[:, None] + k_i[None, :]))
    d_fac = -(k_i[:, None] + k_i[None, :])
    I_mat = np.eye(N_rad)
    F_tm = 0.0
    K_te_list = []
    K0_ex_vec = np.zeros(N_rad)
    max_raw_pos = 0.0
    for m in range(0, m_max + 1):
        mult = 1.0 if m == 0 else 2.0
        Km_tm = special.ive(2 * m, x_mat) - (np.exp(-x_mat) if m == 0 else 0.0)
        M_tm = (w_i[:, None] * R_sp) * exp_stab * Km_tm
        t_tm = mult * 0.5 * kB * T_exp * np.trace(np.linalg.solve(I_mat - M_tm, d_fac * M_tm))
        F_tm += t_tm
        S_int = _g_splines[m](s_mat)
        raw_ker = -Km_tm + S_int
        max_raw_pos = max(max_raw_pos, float(np.max(raw_ker)))
        K_te_base = (w_i[:, None] * R_sp) * exp_stab * np.minimum(0.0, raw_ker)
        K_te_list.append((mult, K_te_base))
        # Exact n=0 single-reflection kernel (linear lower bound on Delta F_TE,0[D])
        K0_ex_vec += mult * 0.5 * kB * T_exp * 1e15 * (-np.diag(d_fac)) * (-np.diag(K_te_base))
        if m > 5 and abs(t_tm) < 1e-8 * abs(F_tm):
            break

    def eval_F_te(r_plate_vec):
        F_te = 0.0
        for mult, K_base in K_te_list:
            M_te = r_plate_vec[:, None] * K_base
            F_te += mult * 0.5 * kB * T_exp * np.trace(np.linalg.solve(I_mat - M_te, d_fac * M_te))
        return -F_te * 1e15

    return -F_tm * 1e15, k_i, w_i, eval_F_te, K0_ex_vec, max_raw_pos


# Cache all 39 Bimonte et al. (2021) separations
bimonte_dict = {row[0]: row for row in BIMONTE2021_DATA}
assert abs(bimonte_dict[2.199][1] - 51.67) < 0.05, "2.2 um median must match 2104.03857 Eq. (81)!"
pfa_cache = {}
ex_base_cache = {}
for row in BIMONTE2021_DATA:
    a_um, f_mid, f_lo, f_hi = row
    a = a_um * 1e-6
    F_lp = F_lpos_PEC(a)
    fac = 2.0 * np.pi * R_sp * 1e15 * 0.5 * (kB * T_exp / (8.0 * np.pi * a**2))
    F0_tm_pfa = fac * special.zeta(3)
    pfa_cache[a_um] = (F_lp, F0_tm_pfa, f_lo, f_mid)
    ex_base_cache[a_um] = precompute_sphere_plate_l0_split(a, (), n_per_seg=12)
    assert ex_base_cache[a_um][5] < 1e-8, "PEC-sphere TE kernel must be non-positive!"

# --- Part 5A: Explicit verification of reviewer's localized-bump counterexample ---
k0_22 = 1.0 / (2.0 * 2.199e-6)
k_bump_lo, k_bump_hi = 0.8 * k0_22, 1.25 * k0_22
D_bump_fn = lambda k: np.where((k >= k_bump_lo) & (k <= k_bump_hi), 0.1, 0.0)
print(f"Part 5A: Reviewer counterexample D=0.1 on [0.8, 1.25]*k0 = [{k_bump_lo:.4e}, {k_bump_hi:.4e}] m^-1 (all 39 a):")
min_m_pfa, worst_a_pfa = 1e99, None
min_m_ex, worst_a_ex = 1e99, None
m_pfa_22, m_ex_22 = None, None
for row in BIMONTE2021_DATA:
    a_um, _, f_lo, _ = row
    a = a_um * 1e-6
    F_lp, F0_tm_pfa, _, _ = pfa_cache[a_um]
    mp = F0_tm_pfa + F_te_pfa_func(a, D_bump_fn, (k_bump_lo, k_bump_hi)) + F_lp - f_lo
    if mp < min_m_pfa:
        min_m_pfa, worst_a_pfa = mp, a_um
    if a_um == 2.199:
        m_pfa_22 = mp
    F_tm_e, k_e, _, eval_te_e, _, _ = precompute_sphere_plate_l0_split(a, (k_bump_lo, k_bump_hi), n_per_seg=10)
    me = F_tm_e + eval_te_e(np.minimum(0.0, -1.0 + R_prop_interp(k_e) + D_bump_fn(k_e))) + F_lp - f_lo
    if me < min_m_ex:
        min_m_ex, worst_a_ex = me, a_um
    if a_um == 2.199:
        m_ex_22 = me
print(f"  PFA+PEC (all 39 a):             min(F - F_lo) = {min_m_pfa:+.4f} fN at a={worst_a_pfa} um (at 2.199 um: {m_pfa_22:+.4f} fN)")
print(f"  EX(Split-GL)+PEC (all 39 a):    min(F - F_lo) = {min_m_ex:+.4f} fN at a={worst_a_ex} um (at 2.199 um: {m_ex_22:+.4f} fN)")
assert min_m_pfa > 0.40 and min_m_ex > 0.005, "Reviewer counterexample must pass all 39 separations in both geometries!"

# --- Part 5B (Tier 1): Constant-D (scale-independent) bounds across all 39 separations ---
print("\nPart 5B (Tier 1): Constant-D (k_perp-independent) 95% CL upper bounds (PEC l >= 1):")
print(f"  {'a(um)':>6} {'1/(2a)':>9} | {'F_lo':>6} {'F_mid':>6} | {'TM0_PFA':>7} {'Fl>0_PEC':>8} | {'D_const(PFA)':>12} {'|Rs|_min':>8} | {'TM0_ex':>7} {'D_const(EX)':>11}")
D_const_pfa_all, D_const_ex_all = {}, {}
for row in BIMONTE2021_DATA:
    a_um, f_mid, f_lo, _ = row
    a = a_um * 1e-6
    F_lp, F0_tm_pfa, _, _ = pfa_cache[a_um]
    dp = optimize.brentq(lambda D: F0_tm_pfa + F_te_pfa_func(a, lambda k: np.full_like(k, D)) + F_lp - f_lo, 0.0, 1.0)
    F0_tm_ex, k_i, _, eval_F_te, _, _ = ex_base_cache[a_um]
    rpr_ki = R_prop_interp(k_i)
    de = optimize.brentq(lambda D: F0_tm_ex + eval_F_te(np.minimum(0.0, -1.0 + rpr_ki + D)) + F_lp - f_lo, 0.0, 1.0, xtol=1e-6)
    D_const_pfa_all[a_um] = dp
    D_const_ex_all[a_um] = de

for a_um in [1.5, 2.0, 2.199, 2.3, 2.5, 2.8, 3.0, 3.5, 4.0, 4.8]:
    a = a_um * 1e-6
    F_lp, F0_tm_pfa, f_lo, f_mid = pfa_cache[a_um]
    fac = 2.0 * np.pi * R_sp * 1e15 * 0.5 * (kB * T_exp / (8.0 * np.pi * a**2))
    u_q = np.concatenate([0.5 * (b - a_u) * GL32_X + 0.5 * (a_u + b) for a_u, b in zip([0, 1, 4, 12, 25, 45][:-1], [0, 1, 4, 12, 25, 45][1:])])
    w_q = np.concatenate([0.5 * (b - a_u) * GL32_W for a_u, b in zip([0, 1, 4, 12, 25, 45][:-1], [0, 1, 4, 12, 25, 45][1:])])
    r_min = optimize.brentq(lambda r: F0_tm_pfa + fac * np.sum(w_q * (-u_q * np.log(1.0 - r**2 * np.exp(-u_q)))) + F_lp - f_lo, 0.0, 0.999999)
    F0_tm_ex = ex_base_cache[a_um][0]
    print(f"  {a_um:6.3f} {1/(2*a):9.2e} | {f_lo:6.2f} {f_mid:6.2f} | {F0_tm_pfa:7.2f} {F_lp:8.2f} | {D_const_pfa_all[a_um]:12.4f} {r_min:8.4f} | {F0_tm_ex:7.2f} {D_const_ex_all[a_um]:11.4f}")

min_a_const_pfa = min(D_const_pfa_all, key=D_const_pfa_all.get)
min_a_const_ex = min(D_const_ex_all, key=D_const_ex_all.get)
print(f"  Tightest constant-D over all 39 a: PFA <= {D_const_pfa_all[min_a_const_pfa]:.4f} (a={min_a_const_pfa} um), EX <= {D_const_ex_all[min_a_const_ex]:.4f} (a={min_a_const_ex} um)")
assert min_a_const_pfa == 2.199 and abs(D_const_pfa_all[2.199] - 0.0276) < 0.0005
assert min_a_const_ex == 2.8 and abs(D_const_ex_all[2.8] - 0.0204) < 0.0005
assert abs(D_const_ex_all[2.199] - 0.0256) < 0.0005

# --- Part 5C (Tier 2): Exact shape-free global weighted-average bounds (NO monotonicity!) ---
print("\nPart 5C (Tier 2): Exact shape-free weighted-average bounds <D_evan>_w (ZERO monotonicity assumption!):")
# Direct adversarial test of both linear lower bounds (PFA concavity & EX n=0 positivity) on 50 random non-monotone profiles!
rng_adv = np.random.default_rng(2026)
a_adv = 2.199e-6
F_tm_adv, k_adv, w_adv, eval_te_adv, K0_ex_adv, _ = ex_base_cache[2.199]
r0_adv = 1.0 - R_prop_interp(k_adv)
F_te_max_ex_adv = eval_te_adv(-r0_adv)
fac_adv = 2.0 * np.pi * R_sp * 1e15 * 0.5 * (kB * T_exp / (8.0 * np.pi * a_adv**2))
u_adv = 2.0 * a_adv * k_adv
K0_pfa_adv = fac_adv * (2.0 * a_adv * w_adv) * u_adv * (-np.log(1.0 - r0_adv**2 * np.exp(-u_adv))) / r0_adv
min_rat_pfa, min_rat_ex = 1e99, 1e99
for tr in range(50):
    if tr == 0:
        D_v = r0_adv.copy()
    elif tr < 10:
        D_v = np.zeros_like(k_adv)
        idx = rng_adv.choice(len(k_adv), size=int(rng_adv.integers(1, 8)), replace=False)
        D_v[idx] = rng_adv.uniform(0.0, 1.0, size=len(idx)) * r0_adv[idx]
    else:
        D_v = rng_adv.uniform(0.0, 1.0, size=len(k_adv)) * r0_adv
    # PFA exact deficit vs concavity linear lower bound
    dF_pfa = fac_adv * np.sum((2.0 * a_adv * w_adv) * u_adv * np.log((1.0 - (r0_adv - D_v)**2 * np.exp(-u_adv)) / (1.0 - r0_adv**2 * np.exp(-u_adv))))
    lb_pfa = np.sum(K0_pfa_adv * D_v)
    if lb_pfa > 1e-12:
        min_rat_pfa = min(min_rat_pfa, dF_pfa / lb_pfa)
    # Exact scattering deficit vs n=0 linear lower bound
    dF_ex = F_te_max_ex_adv - eval_te_adv(-(r0_adv - D_v))
    lb_ex = np.sum(K0_ex_adv * D_v)
    if lb_ex > 1e-12:
        min_rat_ex = min(min_rat_ex, dF_ex / lb_ex)
print(f"  Adversarial verification (50 non-monotone profiles at 2.199 um): min(dF/LB) = {min_rat_pfa:.6f} (PFA), {min_rat_ex:.6f} (EX)")
assert min_rat_pfa >= 1.0 - 1e-12 and min_rat_ex >= 1.0 - 1e-12

D_avg_pfa_all, D_avg_ex_all = {}, {}
for row in BIMONTE2021_DATA:
    a_um, _, f_lo, _ = row
    a = a_um * 1e-6
    F_lp, F0_tm_pfa, _, _ = pfa_cache[a_um]
    F0_te_max_pfa = F_te_pfa_func(a, lambda k: np.zeros_like(k))
    B_pfa = F0_tm_pfa + F0_te_max_pfa + F_lp - f_lo
    fac = 2.0 * np.pi * R_sp * 1e15 * 0.5 * (kB * T_exp / (8.0 * np.pi * a**2))
    ks_l, w_l = [], []
    K0_tot_pfa = 0.0
    for ua, ub in zip([0.0, 1.0, 4.0, 12.0, 25.0, 45.0][:-1], [0.0, 1.0, 4.0, 12.0, 25.0, 45.0][1:]):
        us = 0.5 * (ub - ua) * GL32_X + 0.5 * (ua + ub)
        ws = 0.5 * (ub - ua) * GL32_W
        ks = us / (2.0 * a)
        r0 = 1.0 - R_prop_interp(ks)
        K0_u = fac * us * (-np.log(1.0 - r0**2 * np.exp(-us))) / r0
        K0_tot_pfa += np.sum(ws * K0_u)
        ks_l.append(ks)
        w_l.append(ws * K0_u)
    D_avg_pfa = B_pfa / K0_tot_pfa
    D_avg_pfa_all[a_um] = D_avg_pfa

    F0_tm_ex, k_i, _, eval_F_te, K0_ex_vec, _ = ex_base_cache[a_um]
    r0_ex = 1.0 - R_prop_interp(k_i)
    B_ex = F0_tm_ex + eval_F_te(-r0_ex) + F_lp - f_lo
    D_avg_ex = B_ex / np.sum(K0_ex_vec)
    D_avg_ex_all[a_um] = D_avg_ex
    if a_um in (1.5, 2.0, 2.199, 2.3, 2.5, 2.8, 3.0, 3.5, 4.0, 4.8):
        ks_all = np.concatenate(ks_l)
        cdf_p = np.cumsum(np.concatenate(w_l)) / K0_tot_pfa
        k10_p, k50_p, k90_p = np.interp([0.10, 0.50, 0.90], cdf_p, ks_all)
        cdf_e = np.cumsum(K0_ex_vec) / np.sum(K0_ex_vec)
        k10_e, k50_e, k90_e = np.interp([0.10, 0.50, 0.90], cdf_e, k_i)
        print(f"  a={a_um:5.3f} um | PFA: <D>_w <= {D_avg_pfa:.4f} (k10..90=[{k10_p:.2e},{k90_p:.2e}], med={k50_p:.2e}) | EX: <D>_w <= {D_avg_ex:.4f} (k10..90=[{k10_e:.2e},{k90_e:.2e}], med={k50_e:.2e})")

min_a_avg_pfa = min(D_avg_pfa_all, key=D_avg_pfa_all.get)
min_a_avg_ex = min(D_avg_ex_all, key=D_avg_ex_all.get)
print(f"  Tightest shape-free <D>_w over all 39 a: PFA <= {D_avg_pfa_all[min_a_avg_pfa]:.4f} (a={min_a_avg_pfa} um), EX <= {D_avg_ex_all[min_a_avg_ex]:.4f} (a={min_a_avg_ex} um)")
assert min_a_avg_pfa == 2.199 and abs(D_avg_pfa_all[2.199] - 0.0704) < 0.0005
assert min_a_avg_ex == 2.8 and abs(D_avg_ex_all[2.8] - 0.0282) < 0.0005 and abs(D_avg_ex_all[2.199] - 0.0360) < 0.0005

# --- Part 5D (Tier 3): Exact finite-window bounds (NO monotonicity!) ---
print("\nPart 5D (Tier 3): Exact finite-window bounds inf_{[k1,k2]} D <= c_max and <D>_{win} (all 39 a):")
win_results = {}
for lbl, k1, k2 in [
    ("reviewer [0.8k0, 1.25k0]", k_bump_lo, k_bump_hi),
    ("octave around k0", k0_22 / np.sqrt(2.0), k0_22 * np.sqrt(2.0)),
    ("factor-2 around k0", 0.5 * k0_22, 2.0 * k0_22),
    ("decade around k0", k0_22 / np.sqrt(10.0), k0_22 * np.sqrt(10.0)),
    ("octave around 3e5", 3.0e5 / np.sqrt(2.0), 3.0e5 * np.sqrt(2.0)),
    ("factor-2 around 3e5", 1.5e5, 6.0e5),
    ("decade around 3e5", 3.0e5 / np.sqrt(10.0), 3.0e5 * np.sqrt(10.0)),
]:
    best_pfa, a_pfa = 1.0, None
    best_avg_pfa, aa_pfa = 1.0, None
    best_ex, a_ex = 1.0, None
    best_avg_ex, aa_ex = 1.0, None
    for row in BIMONTE2021_DATA:
        a_um, _, f_lo, _ = row
        a = a_um * 1e-6
        F_lp, F0_tm_pfa, _, _ = pfa_cache[a_um]
        if F0_tm_pfa + F_te_pfa_func(a, lambda k: np.where((k >= k1) & (k <= k2), 1.0, 0.0), (k1, k2)) + F_lp < f_lo:
            cv = optimize.brentq(lambda c_x: F0_tm_pfa + F_te_pfa_func(a, lambda k: np.where((k >= k1) & (k <= k2), c_x, 0.0), (k1, k2)) + F_lp - f_lo, 0.0, 1.0)
            if cv < best_pfa:
                best_pfa, a_pfa = cv, a_um
        fac = 2.0 * np.pi * R_sp * 1e15 * 0.5 * (kB * T_exp / (8.0 * np.pi * a**2))
        B_pfa = F0_tm_pfa + F_te_pfa_func(a, lambda k: np.zeros_like(k)) + F_lp - f_lo
        u1, u2 = 2.0 * a * k1, min(2.0 * a * k2, 45.0)
        if u2 > u1:
            us = 0.5 * (u2 - u1) * GL32_X + 0.5 * (u1 + u2)
            ws = 0.5 * (u2 - u1) * GL32_W
            r0 = 1.0 - R_prop_interp(us / (2.0 * a))
            K0_win = np.sum(ws * fac * us * (-np.log(1.0 - r0**2 * np.exp(-us))) / r0)
            if K0_win > 0 and B_pfa / K0_win < best_avg_pfa:
                best_avg_pfa, aa_pfa = B_pfa / K0_win, a_um
    # Exact branch-and-bound scan across all 39 separations (ordered by D_const_ex_all so pruning is exact!)
    for row in sorted(BIMONTE2021_DATA, key=lambda r: D_const_ex_all[r[0]]):
        a_um, _, f_lo, _ = row
        if D_const_ex_all[a_um] >= best_ex and D_avg_ex_all[a_um] >= best_avg_ex:
            continue
        a = a_um * 1e-6
        F_lp = pfa_cache[a_um][0]
        F_tm_e, k_e, _, eval_te_e, K0_e, _ = precompute_sphere_plate_l0_split(a, (k1, k2), n_per_seg=10)
        r0_e = 1.0 - R_prop_interp(k_e)
        mask = (k_e >= k1) & (k_e <= k2)
        if D_const_ex_all[a_um] < best_ex and F_tm_e + eval_te_e(np.minimum(0.0, -r0_e + np.where(mask, best_ex, 0.0))) + F_lp < f_lo:
            ce = optimize.brentq(lambda c_x: F_tm_e + eval_te_e(np.minimum(0.0, -r0_e + np.where(mask, c_x, 0.0))) + F_lp - f_lo, 0.0, best_ex, xtol=1e-5)
            if ce < best_ex:
                best_ex, a_ex = ce, a_um
        B_ex = F_tm_e + eval_te_e(-r0_e) + F_lp - f_lo
        K0_win_e = np.sum(K0_e[mask])
        if K0_win_e > 0 and B_ex / K0_win_e < best_avg_ex:
            best_avg_ex, aa_ex = B_ex / K0_win_e, a_um
    win_results[lbl] = (best_pfa, best_avg_pfa, best_ex, best_avg_ex)
    print(f"  {lbl:25s} [{k1:.2e},{k2:.2e}]: c_max(PFA)={best_pfa:.4f} (a={a_pfa}), <D>_win(PFA)<={best_avg_pfa:.4f} | c_max(EX)={best_ex:.4f} (a={a_ex}), <D>_win(EX)<={best_avg_ex:.4f}")

assert abs(win_results["reviewer [0.8k0, 1.25k0]"][0] - 0.2003) < 0.001
assert abs(win_results["reviewer [0.8k0, 1.25k0]"][2] - 0.1034) < 0.001
assert win_results["decade around 3e5"][0] < 0.040 and win_results["decade around 3e5"][2] < 0.026

# --- Part 5E (Tier 4): Exact sharp pointwise bounds D_max^mono(k_*) & crossover k_c^max (non-increasing D) ---
print("\nPart 5E (Tier 4): Exact sharp pointwise bounds D_max^mono(k_*) for NON-INCREASING D_evan(k_perp) (all 39 a):")
print(f"  {'k_* (m^-1)':>11} {'1/k_* (um)':>10} | {'D_mono(PFA)':>11} {'tight a':>8} | {'D_mono(EX)':>10} {'tight a':>8}")
mono_pfa, mono_ex = {}, {}
for ks in [3e4, 5e4, 7e4, 1e5, 1.5e5, 2e5, k0_22, 3e5, 5e5, 1e6, 2e6]:
    bp, ap = 1.0, None
    be, ae = 1.0, None
    for row in BIMONTE2021_DATA:
        a_um, _, f_lo, _ = row
        a = a_um * 1e-6
        F_lp, F0_tm_pfa, _, _ = pfa_cache[a_um]
        if F0_tm_pfa + F_te_pfa_func(a, lambda k: np.where(k <= ks, 1.0, 0.0), (ks,)) + F_lp < f_lo:
            cv = optimize.brentq(lambda c_x: F0_tm_pfa + F_te_pfa_func(a, lambda k: np.where(k <= ks, c_x, 0.0), (ks,)) + F_lp - f_lo, 0.0, 1.0)
            if cv < bp:
                bp, ap = cv, a_um
    for row in sorted(BIMONTE2021_DATA, key=lambda r: D_const_ex_all[r[0]]):
        a_um, _, f_lo, _ = row
        if D_const_ex_all[a_um] >= be:
            break
        a = a_um * 1e-6
        F_lp = pfa_cache[a_um][0]
        F_tm_e, k_e, _, eval_te_e, _, _ = precompute_sphere_plate_l0_split(a, (ks,), n_per_seg=10)
        r0_e = 1.0 - R_prop_interp(k_e)
        mask = (k_e <= ks)
        if F_tm_e + eval_te_e(np.minimum(0.0, -r0_e + np.where(mask, be, 0.0))) + F_lp < f_lo:
            ce = optimize.brentq(lambda c_x: F_tm_e + eval_te_e(np.minimum(0.0, -r0_e + np.where(mask, c_x, 0.0))) + F_lp - f_lo, 0.0, be, xtol=1e-5)
            if ce < be:
                be, ae = ce, a_um
    mono_pfa[ks] = bp
    mono_ex[ks] = be
    print(f"  {ks:11.3e} {1e6/ks:10.2f} | {bp:11.4f} {str(ap):>8} | {be:10.4f} {str(ae):>8}")

assert abs(mono_pfa[k0_22] - 0.0641) < 0.001 and abs(mono_ex[k0_22] - 0.0437) < 0.001
assert abs(mono_pfa[1e6] - 0.0289) < 0.001 and abs(mono_ex[1e6] - 0.0208) < 0.001

print("\nExact maximum crossover wavenumber k_c^max for non-increasing D_evan(k_perp) (all 39 a):")
kc_pfa_map, kc_ex_map = {}, {}
for D_low in [0.9999, 0.50, 0.2039, 0.10]:
    best_kp, ap = 1e99, None
    for row in BIMONTE2021_DATA:
        a_um, _, f_lo, _ = row
        a = a_um * 1e-6
        F_lp, F0_tm_pfa, _, _ = pfa_cache[a_um]
        if F0_tm_pfa + F_te_pfa_func(a, lambda k: np.where(k <= 1e7, D_low, 0.0), (1e7,)) + F_lp < f_lo:
            kc = optimize.brentq(lambda kv: F0_tm_pfa + F_te_pfa_func(a, lambda k: np.where(k <= kv, D_low, 0.0), (kv,)) + F_lp - f_lo, 1e2, 1e7)
            if kc < best_kp:
                best_kp, ap = kc, a_um
    # Exact branch-and-bound scan across all 39 separations (D_const_ex_all >= D_low cannot reject D_low*1_{(0,kv]})
    best_ke, ae = 1e99, None
    for row in sorted(BIMONTE2021_DATA, key=lambda r: D_const_ex_all[r[0]]):
        a_um, _, f_lo, _ = row
        if D_const_ex_all[a_um] >= D_low:
            break
        a = a_um * 1e-6
        F_lp = pfa_cache[a_um][0]
        def _res_ke(kv):
            F_tm_e, k_e, _, eval_te_e, _, _ = precompute_sphere_plate_l0_split(a, (kv,), n_per_seg=10)
            r0_e = 1.0 - R_prop_interp(k_e)
            return F_tm_e + eval_te_e(np.minimum(0.0, -r0_e + np.where(k_e <= kv, D_low, 0.0))) + F_lp - f_lo
        k_hi = min(1e6, best_ke)
        if _res_ke(k_hi) < 0:
            ke = optimize.brentq(_res_ke, 1e3, k_hi, xtol=10.0)
            if ke < best_ke:
                best_ke, ae = ke, a_um
    kc_pfa_map[D_low] = best_kp
    kc_ex_map[D_low] = best_ke
    print(f"  D_low={D_low:.4f}: PFA k_c^max={best_kp:.4e} m^-1 (l_c^min={1e6/best_kp:5.2f} um, a={ap}) | EX k_c^max={best_ke:.4e} m^-1 (l_c^min={1e6/best_ke:5.2f} um, a={ae})")

assert abs(kc_pfa_map[0.50] - 6.714e4) < 500.0 and abs(kc_ex_map[0.50] - 4.854e4) < 500.0
assert abs(kc_pfa_map[0.9999] - 6.074e4) < 500.0 and abs(kc_ex_map[0.9999] - 3.682e4) < 500.0

# --- Part 5F: Low-k_perp benchmarks separated by metal (same-metal Au DC vs Cu dipole & DC) ---
print("\nPart 5F: Low-k_perp benchmarks separated by metal (same-metal Au DC vs cross-metal Cu):")
# Same-metal Au DC magnetostatics (chi_Au = -3.45e-5, Henkel 2411.12538)
chi_Au = -3.45e-5
r_dc_Au = chi_Au / (2.0 + chi_Au)
R_prop_Au_20 = R_prop_Au(20.0)
D_ev_Au_dc = (1.0 + r_dc_Au) - R_prop_Au_20
print(f"  [SAME METAL: Au] DC magnetostatics (kp=20 m^-1, chi_Au=-3.45e-5): R_prop={R_prop_Au_20:.6f} => D_evan^Au = {D_ev_Au_dc:.6f}")
print(f"  [SAME METAL: Au] Suppression ratios D_evan^Au(20/m) / bound:")
print(f"    Tier 1 constant-D:           PFA >= {D_ev_Au_dc/D_const_pfa_all[2.199]:.2f}x (a=2.199) | EX >= {D_ev_Au_dc/D_const_ex_all[2.8]:.2f}x (a=2.8), {D_ev_Au_dc/D_const_ex_all[2.199]:.2f}x (a=2.199)")
print(f"    Tier 2 shape-free <D>_w:     PFA >= {D_ev_Au_dc/D_avg_pfa_all[2.199]:.2f}x (a=2.199) | EX >= {D_ev_Au_dc/D_avg_ex_all[2.8]:.2f}x (a=2.8), {D_ev_Au_dc/D_avg_ex_all[2.199]:.2f}x (a=2.199)")
print(f"    Tier 4 monotone at k0:       PFA >= {D_ev_Au_dc/mono_pfa[k0_22]:.2f}x           | EX >= {D_ev_Au_dc/mono_ex[k0_22]:.2f}x")
assert abs(D_ev_Au_dc - 0.999908) < 1e-5

# Cross-metal Cu: sign-corrected 2611.25856v2 Fig. 7 Hankel-Laplace bounds + phase-independent magnitude ratios + DC Cu
ln_f = np.log(fds_arr)
w_trap = np.zeros_like(ln_f)
w_trap[0] = 0.5 * (ln_f[1] - ln_f[0])
w_trap[-1] = 0.5 * (ln_f[-1] - ln_f[-2])
for i in range(1, len(ln_f) - 1):
    w_trap[i] = 0.5 * (ln_f[i + 1] - ln_f[i - 1])

D_cu_bounds = {}
for h, x in [(42, 42), (50, 42), (62, 42), (62, 62)]:
    hm, xm = h * 1e-3, x * 1e-3
    B_pec = pref_Cu * 6.0 * hm * xm / ((xm**2 + 4.0 * hm**2)**2.5)
    pos_l, _ = integrate.quad(lambda k: max(0.0, k**2 * special.j1(k * xm) * np.exp(-2 * hm * k)), 0, 40 / hm, limit=200)
    neg_l, _ = integrate.quad(lambda k: max(0.0, -k**2 * special.j1(k * xm) * np.exp(-2 * hm * k)), 0, 40 / hm, limit=200)
    vals = np.array([DKMM2026_DATA[(int(f), h, x)][4] for f in fds_arr])
    errs = np.array([DKMM2026_DATA[(int(f), h, x)][5] for f in fds_arr])
    D_lb = (2.0 / np.pi) * np.trapezoid(vals, ln_f) / B_pec
    D_err = (2.0 / np.pi) * np.sqrt(np.sum((w_trap * errs)**2)) / B_pec
    dr_vals = np.array([-calc_drude_Cu(int(f), h, x).imag for f in fds_arr])
    D_dr = (2.0 / np.pi) * np.trapezoid(dr_vals, ln_f) / B_pec
    D_cu_bounds[(h, x)] = (D_lb, D_err, D_dr)
    mags = np.array([DKMM2026_DATA[(int(f), h, x)][0] for f in fds_arr])
    print(f"  [Cu] h={h}mm x={x}mm (k~{1/hm:.1f} m^-1): B_PEC={B_pec:6.2f} nT (neg_lobe={neg_l/pos_l*100:.2f}%) | |B|/B_PEC in [{mags.min()/B_pec:.3f},{mags.max()/B_pec:.3f}] | sign-flipped <D_ev^[12,50Hz]> >= {D_lb:.4f}±{D_err:.4f} (pos-lobe >= {(1.0 - neg_l/pos_l)*D_lb:.4f}, Drude: {D_dr:.4f})")

chi_Cu = -9.63e-6
r_dc_Cu = chi_Cu / (2.0 + chi_Cu)
w_lc_cu = c * 20.0
R_prop_Cu_20 = (2.0 / np.pi) * 20.0 * sum(
    integrate.quad(
        lambda s: c * (1.0 + Rs_local(w_lc_cu * np.cosh(s), 20.0, eps_Cu_Dr)[1].real) / (w_lc_cu * np.cosh(s)),
        a_s, b_s, epsabs=0, epsrel=1e-9, limit=150
    )[0] for a_s, b_s in zip([0.0, 0.5, 2.0, 6.0, 12.0, 22.0][:-1], [0.0, 0.5, 2.0, 6.0, 12.0, 22.0][1:])
)
D_ev_Cu_dc = (1.0 + r_dc_Cu) - R_prop_Cu_20
print(f"  [Cu] DC magnetostatics (kp=20 m^-1, chi_Cu=-9.63e-6): R_prop={R_prop_Cu_20:.6f} => D_evan^Cu = {D_ev_Cu_dc:.6f}")
assert D_cu_bounds[(42, 42)][0] > 0.20 and D_ev_Cu_dc > 0.9998

# MODULE 6: DOUBLE-POLE CLASSIFICATION, GRAPHENE ANALOGY & KM MODEL AUDIT
# =============================================================================
print("\n=========================================================================")
print("MODULE 6: DOUBLE-POLE CLASSIFICATION, GRAPHENE & KM (2112.07283) AUDIT")
print("=========================================================================")

# 1. Alpha = 2: 3D Lindhard diamagnetism (Au) & 2D Graphene (2506.14955 Eq. 8, 2601.10478 Eq. 26)
kF_Au = m_e * vF_Au / hbar
chi_L_Au = -(wp_Au**2) / (4.0 * c**2 * kF_Au**2)  # exact Landau diamagnetic susceptibility!
rs_Lind_Au = chi_L_Au / (2.0 + chi_L_Au)
vF_gr = c / 300.0
r_TE_gr_0 = -(np.pi * alpha_fs * vF_gr / (2.0 * c)) / (1.0 + np.pi * alpha_fs * vF_gr / (2.0 * c))
# Graphene regular static TM screening at T = 300 K, q = 5e5 m^-1 (a = 1 um) via 2601.10478 Eq. (20):
q_gr = 5.0e5
eps_L_gr = 1.0 + (np.pi * alpha_fs * c) / (2.0 * vF_gr) + (8.0 * alpha_fs * c * np.log(2.0) / (vF_gr**2 * q_gr)) * (kB * 300.0 / hbar)
r_TM_gr_0 = (eps_L_gr - 1.0) / eps_L_gr
print(f"Alpha = 2 double poles:")
print(f"  3D Lindhard Au: chi_Landau = {chi_L_Au:.3e} => r_TE(0, kp) = {rs_Lind_Au:.3e}")
print(f"  2D Graphene (vF=c/300): r_TE^gr(0, q) = {r_TE_gr_0:.4e} (r_TE^2 = {r_TE_gr_0**2:.3e}) vs r_TM^gr(0, 5e5/m, 300K) = {r_TM_gr_0:.5f} (eps_L = {eps_L_gr:.1f})")
assert abs(r_TE_gr_0) < 5e-5 and r_TM_gr_0 > 0.998

# 2. Frontier KM Nonlocal Model (2112.07283 Eqs. 7-8) passivity & Cu dipole audit
wp_KM = 8.9 * eV / hbar
gam_KM = 35.7e-3 * eV / hbar
vTr_KM = 1.5 * 1.77e6  # exact published Au parameter in 2112.07283 Sec. IV
k_crit_KM = gam_KM / vTr_KM

def Rs_Zs_KM_normal_exact(w, wp, gam, vTr, eps_c=1.0):
    """
    Exact closed-form specular surface impedance & reflection coefficient at normal
    incidence (k_perp = 0) for the KM nonlocal model (2112.07283 Eqs. 7-8):
      D(kz) = kz^2 + b*kz + c0 = (kz - r1)(kz - r2)
      int_0^inf dk_z / D(kz) = [ln(-r2) - ln(-r1)] / (r1 - r2)  (principal branch).
    """
    b = 1j * (wp**2) * vTr / ((c**2) * (w + 1j * gam))
    c0 = (wp**2) * w / ((c**2) * (w + 1j * gam)) - eps_c * (w / c)**2
    disc = np.sqrt(0.25 * b**2 - c0 + 0j)
    r1 = -0.5 * b + disc
    r2 = -0.5 * b - disc
    I_val = (np.log(-r2) - np.log(-r1)) / (r1 - r2)
    inv_peff = (2.0 / np.pi) * I_val
    Zs = -1j * w * mu0 * inv_peff
    q = -1j * (w / c)
    Rs = (q * inv_peff - 1.0) / (q * inv_peff + 1.0)
    return Zs, Rs

def Rs_Zs_KM(w, kp, wp, gam, vTr, eps_c=1.0):
    if kp == 0.0:
        return Rs_Zs_KM_normal_exact(w, wp, gam, vTr, eps_c=eps_c)
    q = np.sqrt(kp**2 - (w/c)**2) if w < c * kp else -1j * np.sqrt((w/c)**2 - kp**2)
    scale = max(kp, w/c, wp/c, gam / vTr)
    bpts = [0.0, np.arctan(1e-3), np.arctan(1e-1), np.arctan(1.0), np.arctan(10.0), np.arctan(1e2), np.arctan(1e3), 0.5*np.pi]
    I_val = 0.0j
    for a_b, b_b in zip(bpts[:-1], bpts[1:]):
        th = 0.5*(b_b - a_b)*GL48_X + 0.5*(a_b + b_b)
        wt = 0.5*(b_b - a_b)*GL48_W
        kz = scale * np.tan(th)
        jac = scale / (np.cos(th)**2)
        k = np.hypot(kp, kz)
        eps_T = eps_c - (wp**2 / (w * (w + 1j * gam))) * (1.0 + 1j * vTr * k / w)
        I_val += np.sum(wt * jac / (k**2 - eps_T * (w/c)**2))
    inv_peff = (2.0 / np.pi) * I_val
    Zs = -1j * w * mu0 * inv_peff
    Rs = (q * inv_peff - 1.0) / (q * inv_peff + 1.0)
    return Zs, Rs

print(f"\nKM Nonlocal Model (2112.07283 Eqs. 7-8) Au audit (k_crit = gam/vTr = {k_crit_KM:.3e} m^-1, wp/c = {wp_KM/c:.3e} m^-1):")
v_crit_KM = 0.5 * np.pi * c * gam_KM / wp_KM
ReZs_asymp = (mu0 * c / (2.0 * wp_KM)) * (gam_KM - (2.0 / np.pi) * (wp_KM / c) * vTr_KM)
# Cross-check exact closed form against tan-mapped adaptive quad at w = 1.1436e15 rad/s (machine precision!)
w_chk_km = 1.1436e15
Zs_cf_chk, _ = Rs_Zs_KM_normal_exact(w_chk_km, wp_KM, gam_KM, vTr_KM)
sc_km = wp_KM / c
def f_th_km(th):
    kz = sc_km * np.tan(th)
    jac = sc_km / (np.cos(th)**2)
    eps_t = 1.0 - (wp_KM**2 / (w_chk_km * (w_chk_km + 1j * gam_KM))) * (1.0 + 1j * vTr_KM * kz / w_chk_km)
    return jac / (kz**2 - eps_t * (w_chk_km / c)**2)
I_q_chk = (
    integrate.quad(lambda th: f_th_km(th).real, 0.0, 0.5 * np.pi, epsrel=1e-12, limit=200)[0] +
    1j * integrate.quad(lambda th: f_th_km(th).imag, 0.0, 0.5 * np.pi, epsrel=1e-12, limit=200)[0]
)
Zs_q_chk = -1j * w_chk_km * mu0 * (2.0 / np.pi) * I_q_chk
assert abs(Zs_cf_chk - Zs_q_chk) / abs(Zs_q_chk) < 1e-13, f"Closed-form KM mismatch: {Zs_cf_chk} vs {Zs_q_chk}"

w_onset = optimize.brentq(lambda w: Rs_Zs_KM_normal_exact(w, wp_KM, gam_KM, vTr_KM)[0].real, 5e13, 1e14)
res_pk = optimize.minimize_scalar(
    lambda lw: -(abs(Rs_Zs_KM_normal_exact(np.exp(lw), wp_KM, gam_KM, vTr_KM)[1])**2 - 1.0),
    bounds=(np.log(w_onset), np.log(wp_KM)), method='bounded'
)
w_pk = np.exp(res_pk.x)
Zs_pk, Rs_pk = Rs_Zs_KM_normal_exact(w_pk, wp_KM, gam_KM, vTr_KM)
Zs_pk_c9, Rs_pk_c9 = Rs_Zs_KM_normal_exact(w_pk, wp_KM, gam_KM, vTr_KM, eps_c=9.0)
Zs_uv, Rs_uv = Rs_Zs_KM_normal_exact(2.0e16, wp_KM, gam_KM, vTr_KM)
print(f"  Analytic passivity threshold: v_crit = (pi/2)*c*gam/wp = {v_crit_KM:.3e} m/s < vTr = {vTr_KM:.3e} m/s (asymptotic IR Re Zs = {ReZs_asymp:+.4f} Ohm)")
print(f"  NORMAL INCIDENCE (kp = 0, ON-SHELL PROPAGATING — exact closed form verified to <1e-10 vs quad):")
print(f"    Passivity violation onset: w_0 = {w_onset:.4e} rad/s ({w_onset*hbar/eV:.5f} eV, lambda = {2*np.pi*c/w_onset*1e6:.2f} um)")
print(f"    Peak sub-plasma gain (eps_c=1): Re(Zs) = {Zs_pk.real:+.4f} Ohm, |Rs|^2 - 1 = {abs(Rs_pk)**2 - 1.0:+.6e} at w = {w_pk:.4e} rad/s ({w_pk*hbar/eV:.4f} eV, lambda = {2*np.pi*c/w_pk*1e6:.2f} um)")
print(f"    Same with core eps_c=9:         Re(Zs) = {Zs_pk_c9.real:+.4f} Ohm, |Rs|^2 - 1 = {abs(Rs_pk_c9)**2 - 1.0:+.6e}")
print(f"    Above plasma (w=2e16 rad/s):    Re(Zs) = {Zs_uv.real:+.2f} Ohm, |Rs|^2 = {abs(Rs_uv)**2:.4f} (active amplification {abs(Rs_uv)**2:.1f}x!)")
assert Zs_pk.real < -0.30 and abs(Rs_pk)**2 > 1.003 and abs(Rs_pk_c9)**2 > 1.003 and abs(Rs_uv)**2 > 40.0

# Evanescent passivity violations well below k_crit
for kp_e, w_e in [(1e6, 1.3e14), (2e6, 1.37e14), (5e6, 1.3e14), (2e7, 1e10)]:
    _, rs_e = Rs_Zs_KM(w_e, kp_e, wp_KM, gam_KM, vTr_KM)
    print(f"  EVANESCENT violation at kp={kp_e:.1e} ({kp_e/k_crit_KM:.3f}*k_crit), w={w_e:.2e}: Im(Rs_KM) = {rs_e.imag:+.4e} < 0")
    assert rs_e.imag < -1e-3 or (kp_e == 2e7 and rs_e.imag < 0)

# KM model prediction on 2611.25856 Copper dipole (f_d = 50 Hz, h = x = 42 mm)
vF_Cu_KM = np.sqrt(2.0 * hbar * wp_Cu / m_e)
vTr_Cu_KM = 1.5 * vF_Cu_KM
B_n_Cu = wp_Cu**2 * vTr_Cu_KM / (gam_Cu * c**2)
_, Rs_km_cu = Rs_Zs_KM(2*np.pi*12.0, 20.0, wp_Cu, gam_Cu, vTr_Cu_KM)
p_pl_cu = np.hypot(20.0, wp_Cu / c)
Rs_pl_cu = (20.0 - p_pl_cu) / (20.0 + p_pl_cu)

def Bx_cu_semi(f_d, h, x, mode):
    wd = 2.0 * np.pi * f_d
    # Smooth composite Gauss-Legendre integration over k in [0, 30/h] (avoids quad chasing ~1e-13 Im noise)
    k_splits = [0.0, 2.0/h, 6.0/h, 15.0/h, 30.0/h]
    tot = 0.0j
    for ka, kb in zip(k_splits[:-1], k_splits[1:]):
        ks = 0.5*(kb - ka)*GL32_X + 0.5*(ka + kb)
        wt = 0.5*(kb - ka)*GL32_W
        for kv, wv in zip(ks, wt):
            if mode == 'KM':
                _, rs = Rs_Zs_KM(wd, kv, wp_Cu, gam_Cu, vTr_Cu_KM)
            else:
                p = np.hypot(kv, wp_Cu / c)
                rs = (kv - p) / (kv + p)
            tot += wv * (kv**2) * special.j1(kv * x) * rs * np.exp(-2.0 * h * kv)
    return -pref_Cu * tot

B_km_50 = Bx_cu_semi(50.0, 0.042, 0.042, 'KM')
B_pl_50 = Bx_cu_semi(50.0, 0.042, 0.042, 'plasma')
print(f"\nKM Model on 2611.25856 Cu plate (B_n = {B_n_Cu:.3e} m^-1):")
print(f"  Rs_KM(12Hz, 20/m) = {Rs_km_cu.real:.8f} {Rs_km_cu.imag:+.3e}i vs Rs_Plasma = {Rs_pl_cu:.8f}")
print(f"  B_x(50Hz, 42, 42): KM = {B_km_50.real:.3f} {B_km_50.imag:+.3e}i nT vs Plasma = {B_pl_50.real:.3f} nT vs Expt = {DKMM2026_DATA[(50,42,42)][0]:.2f} nT")
assert abs(abs(B_km_50) - abs(B_pl_50)) < 0.01 and abs(B_km_50.imag) < 1e-8


# 3. Constructive passive causal non-power-law witness (demonstrates scope of power-law classification & fixed-k sum rules)
print("\nConstructive Passive Causal Non-Power-Law Witness (Request 2 scope demonstration):")
Kp_Au = wp_Au / c
k1_wit, k2_wit = 3.0e4, 1.5e7


def f_witness(k):
    x1 = (k / k1_wit)**6
    x2 = (k / k2_wit)**6
    return (x1 / (1.0 + x1)) / (1.0 + x2)


def Rs_witness_static(kp):
    bpts = sorted(set([0.0, 0.5 * kp, 2.0 * kp, 10.0 * kp, k1_wit, 10.0 * k1_wit, k2_wit, 10.0 * k2_wit, 1e9]))
    val = sum(
        integrate.quad(
            lambda kz: 1.0 / (kp**2 + kz**2 + Kp_Au**2 * f_witness(np.hypot(kp, kz))),
            a_b, b_b, epsabs=0, epsrel=1e-12, limit=150
        )[0] for a_b, b_b in zip(bpts[:-1], bpts[1:])
    )
    # Exact high-kz tail [L, inf) via kz = L / u (eliminates 1/L truncation error)
    L_tail = bpts[-1]
    val += integrate.quad(
        lambda u: (L_tail / u**2) / (kp**2 + (L_tail / u)**2 + Kp_Au**2 * f_witness(np.hypot(kp, L_tail / u))),
        0.0, 1.0, epsabs=0, epsrel=1e-12, limit=100
    )[0]
    ratio = kp * (2.0 / np.pi) * val
    return (ratio - 1.0) / (ratio + 1.0)


def Rs_witness_complex(z_in, kp, phi=0.10):
    """
    Specular surface impedance Z_s and reflection coefficient R_s(z, kp) for the
    constructive witness at any real w > 0 or upper-half-plane z in C+.
    Uses scale-adapted breakpoints (including k_skin, k_res, kp, |z|/c, k1, k2, Kp) and
    optional Q4 contour rotation kz = s*exp(-i*phi) with phi < pi/6 (exact by Cauchy's theorem).
    """
    z = complex(z_in)
    q = branch_p(kp**2 - (z / c)**2)
    rot = np.exp(-1j * phi) if (z.imag == 0.0 and phi > 0.0) else 1.0
    k_skin = abs(Kp_Au * np.sqrt(abs(z) / max(abs(z + 1j * gam_Au), 1e-30)))
    k_res = np.sqrt(max(0.0, (abs(z) / c)**2 - Kp_Au**2 - kp**2))
    scales = [s for s in [1.0, kp, abs(z) / c, k_skin, k1_wit, k2_wit, Kp_Au] if s > 0.0]
    k_min, k_max = min(scales), max(scales)
    pts = [0.0] + list(np.geomspace(max(1e-3, 0.01 * k_min), max(1e9, 100.0 * k_max), 22))
    for s in [0.5 * k1_wit, k1_wit, 2.0 * k1_wit, 0.5 * k2_wit, k2_wit, 2.0 * k2_wit, kp, k_skin, abs(z) / c, k_res]:
        if s > 0.0:
            pts.append(float(s))
    pts = sorted(set(pts))
    I_val = 0.0j
    for a_b, b_b in zip(pts[:-1], pts[1:]):
        s_v = 0.5 * (b_b - a_b) * GL32_X + 0.5 * (a_b + b_b)
        ws_v = 0.5 * (b_b - a_b) * GL32_W
        kz = s_v * rot
        k = np.sqrt(kp**2 + kz**2)
        fk = f_witness(k)
        D = kp**2 + kz**2 - (z / c)**2 + (Kp_Au**2) * fk + (Kp_Au**2) * (1.0 - fk) * z / (z + 1j * gam_Au)
        I_val += np.sum(ws_v * rot / D)
    L_t = pts[-1]
    u_t = 0.5 * GL32_X + 0.5
    w_t = 0.5 * GL32_W
    kz_t = (L_t / u_t) * rot
    k_t = np.sqrt(kp**2 + kz_t**2)
    fk_t = f_witness(k_t)
    D_t = kp**2 + kz_t**2 - (z / c)**2 + (Kp_Au**2) * fk_t + (Kp_Au**2) * (1.0 - fk_t) * z / (z + 1j * gam_Au)
    I_val += np.sum(w_t * (L_t / u_t**2) * rot / D_t)
    inv_peff = (2.0 / np.pi) * I_val
    Zs = -1j * z * mu0 * inv_peff
    Rs = (q * inv_peff - 1.0) / (q * inv_peff + 1.0)
    return Zs, Rs


# Check bulk passivity 0 <= f(k) <= 1, contour independence, C+ analyticity/passivity,
# propagating & evanescent passivity, direct Kramers-Kronig / Sum Rule I, and all 39 Bimonte separations
k_chk_wit = np.logspace(0, 9, 1000)
assert np.all((f_witness(k_chk_wit) >= 0.0) & (f_witness(k_chk_wit) <= 1.0))

# Contour independence (phi=0.06 vs 0.14) across evanescent and propagating regimes
for w_c, kp_c in [(2.0 * np.pi * 50.0, 20.0), (1e12, 2e5), (1.14e15, 0.0), (2e16, 2e5)]:
    _, ra_w = Rs_witness_complex(w_c, kp_c, phi=0.06)
    _, rb_w = Rs_witness_complex(w_c, kp_c, phi=0.14)
    assert abs(ra_w - rb_w) < 1e-13, f"Witness contour mismatch at w={w_c}, kp={kp_c}: {abs(ra_w - rb_w)}"

# Wide (w, kp) passivity & upper-half-plane C+ Herglotz-Nevanlinna verification
min_reZ_prop_w, max_absR_prop_w = np.inf, 0.0
min_imR_evan_w, max_absR_evan_w = np.inf, 0.0
min_reZ_Cp_w = np.inf
for kp_g in [0.0, 20.0, 3.0e4, k0_22, 2.0e6, 1.5e7]:
    for w_g in [10.0, 1e3, 1e8, 1e12, 1e14, 1e15, 2e16]:
        if kp_g > 0.0 and abs(w_g - c * kp_g) / (c * kp_g) < 1e-2:
            continue
        Zg, Rg = Rs_witness_complex(w_g, kp_g)
        if w_g > c * kp_g:
            min_reZ_prop_w = min(min_reZ_prop_w, Zg.real)
            max_absR_prop_w = max(max_absR_prop_w, abs(Rg))
        else:
            min_imR_evan_w = min(min_imR_evan_w, Rg.imag)
            max_absR_evan_w = max(max_absR_evan_w, abs(Rg))
    for z_cp in [1e5 + 1j * 1e4, 1e13 + 1j * 1e12, 1j * 2.4e14]:
        Zcp, _ = Rs_witness_complex(z_cp, kp_g, phi=0.0)
        min_reZ_Cp_w = min(min_reZ_Cp_w, Zcp.real)
assert min_reZ_prop_w > 0.0 and max_absR_prop_w < 1.0
assert min_imR_evan_w > 0.0 and max_absR_evan_w < 1.0 and min_reZ_Cp_w > 0.0
print(f"  Global passivity/C+ check: prop min Re(Zs)={min_reZ_prop_w:.2e} Ohm, max |Rs|={max_absR_prop_w:.8f} | evan min Im(Rs)={min_imR_evan_w:.2e}, max |Rs|={max_absR_evan_w:.8f} | C+ min Re(Zs)={min_reZ_Cp_w:.2e} Ohm")

for lam_um in [30.0, 10.0, 1.65, 0.5]:
    w_v = 2.0 * np.pi * c / (lam_um * 1e-6)
    Zs_w, Rs_w = Rs_witness_complex(w_v, 0.0, phi=0.05)
    _, Rs_dr = Rs_local(w_v, 0.0, eps_Au_Dr)
    assert Zs_w.real > 0.0 and abs(Rs_w)**2 < 1.0
    print(f"  Normal inc lam={lam_um:5.2f} um: Re(Zs)={Zs_w.real:+.4f} Ohm > 0 | |Rs|^2={abs(Rs_w)**2:.6f} vs Drude {abs(Rs_dr)**2:.6f} (rel diff {(abs(Rs_w)**2 - abs(Rs_dr)**2)/abs(Rs_dr)**2*100:+.3f}%)")

for kp_e, w_e in [(20.0, 2.0 * np.pi * 50.0), (2e5, 1e12), (2e6, 1e14)]:
    _, rs_e = Rs_witness_complex(w_e, kp_e, phi=0.05)
    assert rs_e.imag >= 0.0 and abs(rs_e) <= 1.0
    print(f"  Evanescent kp={kp_e:.1e}, w={w_e:.2e}: Rs = {rs_e.real:+.6f} {rs_e.imag:+.4e}i (passive: Im >= 0, |Rs| <= 1)")

# Direct Kramers-Kronig / Sum Rule I verification on the constructive witness at xi=0+ and xi=2.4e14 rad/s
for kp_kk in [20.0, k0_22]:
    rs0_kk = Rs_witness_static(kp_kk)
    _, rs_xi1_kk = Rs_witness_complex(1j * 2.4e14, kp_kk, phi=0.0)
    w_lc_k = c * kp_kk
    xi1_k = 2.4e14
    t_bpts_k = np.linspace(-16.0 if kp_kk < 100.0 else -6.0, np.log(0.9 * w_lc_k), 24)
    I_ev0_k, I_ev1_k = 0.0, 0.0
    for ta, tb in zip(t_bpts_k[:-1], t_bpts_k[1:]):
        ts = 0.5 * (tb - ta) * GL16_X + 0.5 * (ta + tb)
        ws = 0.5 * (tb - ta) * GL16_W
        for tv, wv in zip(ts, ws):
            wf = np.exp(tv)
            imR = Rs_witness_complex(wf, kp_kk, phi=0.05)[1].imag
            dq = np.sqrt(kp_kk**2 - (wf / c)**2)
            I_ev0_k += wv * imR / dq
            I_ev1_k += wv * (wf**2 / (wf**2 + xi1_k**2)) * imR / dq
    ths_k = 0.5 * (0.5 * np.pi - np.arcsin(0.9)) * GL16_X + 0.5 * (0.5 * np.pi + np.arcsin(0.9))
    wths_k = 0.5 * (0.5 * np.pi - np.arcsin(0.9)) * GL16_W
    for th, wv in zip(ths_k, wths_k):
        wf = w_lc_k * np.sin(th)
        imR = Rs_witness_complex(wf, kp_kk, phi=0.05)[1].imag
        I_ev0_k += wv * c * imR / wf
        I_ev1_k += wv * c * (wf / (wf**2 + xi1_k**2)) * imR
    s_wp_k = np.arccosh(max(1.01, np.hypot(wp_Au, c * kp_kk) / w_lc_k))
    s_bpts_k = sorted(set([0.0, 0.2, 0.8, 2.0, 5.0, 11.0, 20.0, 30.0,
                           max(0.0, s_wp_k - 0.4), max(0.0, s_wp_k - 0.05), s_wp_k, s_wp_k + 0.05, s_wp_k + 0.4]))
    I_pr0_k, I_pr1_k = 0.0, 0.0
    for sa, sb in zip(s_bpts_k[:-1], s_bpts_k[1:]):
        ss = 0.5 * (sb - sa) * GL16_X + 0.5 * (sa + sb)
        ws = 0.5 * (sb - sa) * GL16_W
        for sv, wv in zip(ss, ws):
            wf = w_lc_k * np.cosh(sv)
            reR = Rs_witness_complex(wf, kp_kk, phi=0.05)[1].real
            I_pr0_k += wv * c * (1.0 + reR) / wf
            I_pr1_k += wv * c * (wf / (wf**2 + xi1_k**2)) * (1.0 + reR)
    D_ev_kk = (2.0 / np.pi) * kp_kk * I_ev0_k
    R_pr_kk = (2.0 / np.pi) * kp_kk * I_pr0_k
    err0_kk = abs((1.0 + rs0_kk) - (D_ev_kk + R_pr_kk)) / abs(1.0 + rs0_kk)
    lhs1_kk = (1.0 + rs_xi1_kk.real) / np.hypot(kp_kk, xi1_k / c)
    rhs1_kk = (2.0 / np.pi) * (I_ev1_k + I_pr1_k)
    err1_kk = abs(lhs1_kk - rhs1_kk) / abs(lhs1_kk)
    assert err0_kk < 1e-5 and err1_kk < 1e-5, f"Witness Sum Rule I failed at kp={kp_kk}: {err0_kk}, {err1_kk}"
    print(f"  Kramers-Kronig / Sum Rule I (kp={kp_kk:.4e}): D_ev={D_ev_kk:.6f}, R_pr={R_pr_kk:.6f} | SR-I(0) err={err0_kk:.2e}, SR-I(xi1) err={err1_kk:.2e}")

# Also check low-frequency Au half-space dipole reflection (12 & 50 Hz, h=x=42 mm) vs Drude Au
for fd_w in [12.0, 50.0]:
    wd_w = 2.0 * np.pi * fd_w
    B_wit_au, B_dr_au = 0.0j, 0.0j
    for ka, kb in zip([0.0, 2.0/0.042, 6.0/0.042, 15.0/0.042, 30.0/0.042][:-1], [0.0, 2.0/0.042, 6.0/0.042, 15.0/0.042, 30.0/0.042][1:]):
        ks_d = 0.5 * (kb - ka) * GL16_X + 0.5 * (ka + kb)
        ws_d = 0.5 * (kb - ka) * GL16_W
        for kv, wv in zip(ks_d, ws_d):
            _, rw_v = Rs_witness_complex(wd_w, kv, phi=0.05)
            _, rd_v = Rs_local(wd_w, kv, eps_Au_Dr)
            fac_d = wv * (kv**2) * special.j1(kv * 0.042) * np.exp(-2.0 * 0.042 * kv)
            B_wit_au += -pref_Cu * fac_d * rw_v
            B_dr_au += -pref_Cu * fac_d * rd_v
    print(f"  Au half-space dipole f={fd_w:2.0f}Hz (42,42mm): Witness |B|={abs(B_wit_au):.2f} nT vs Drude Au {abs(B_dr_au):.2f} nT (rel diff {abs(B_wit_au - B_dr_au)/abs(B_dr_au)*100:.2f}%, non-Meissner)")

rs0_wit_20 = Rs_witness_static(20.0)
rs0_wit_k0 = Rs_witness_static(k0_22)
kp_w_grid = np.logspace(1, 7.5, 160)
rs0_w_grid = np.array([Rs_witness_static(k) for k in kp_w_grid])
rs0_w_interp = lambda kp: np.interp(np.log10(np.maximum(kp, 1e1)), np.log10(kp_w_grid), rs0_w_grid)

def F_lpos_Drude_Au(a):
    """Intraband Au Drude l >= 1 PFA force (fN) — lower bound on witness l >= 1 force."""
    xi_1 = 2.0 * np.pi * kB * T_exp / hbar
    c_fac = 2.0 * np.pi * R_sp * 1e15 * (kB * T_exp / (8.0 * np.pi * a**2))
    splits = [0.0, 0.5, 2.0, 8.0, 20.0, 45.0]
    s_x = np.concatenate([0.5 * (b - s) * GL16_X + 0.5 * (s + b) for s, b in zip(splits[:-1], splits[1:])])
    s_w = np.concatenate([0.5 * (b - s) * GL16_W for s, b in zip(splits[:-1], splits[1:])])
    tot = 0.0
    l = 1
    while True:
        xi = l * xi_1
        u_min = 2.0 * a * xi / c
        if u_min > 45.0:
            break
        u = u_min + s_x
        q = u / (2.0 * a)
        kp = np.sqrt(np.maximum(q**2 - (xi / c)**2, 0.0))
        eps = 1.0 + wp_Au**2 / (xi * (xi + gam_Au))
        p = np.sqrt(kp**2 + eps * (xi / c)**2)
        rte = (q - p) / (q + p)
        rtm = (eps * q - p) / (eps * q + p)
        I_d = np.sum(s_w * (-u * (np.log(1.0 - rte**2 * np.exp(-u)) + np.log(1.0 - rtm**2 * np.exp(-u)))))
        tot += c_fac * I_d
        if c_fac * I_d < 1e-10 and l > 5:
            break
        l += 1
    return tot

min_m_wit_pfa, wa_wp = 1e99, None
min_m_wit_ex, wa_we = 1e99, None
min_m_wit_pfa_dr, wa_wpd = 1e99, None
for row in BIMONTE2021_DATA:
    a_um, _, f_lo, _ = row
    a = a_um * 1e-6
    F_lp, F0_tm_pfa, _, _ = pfa_cache[a_um]
    fac = 2.0 * np.pi * R_sp * 1e15 * 0.5 * (kB * T_exp / (8.0 * np.pi * a**2))
    F_te_p = 0.0
    for ua, ub in zip([0.0, 1.0, 4.0, 12.0, 25.0, 45.0][:-1], [0.0, 1.0, 4.0, 12.0, 25.0, 45.0][1:]):
        us = 0.5 * (ub - ua) * GL32_X + 0.5 * (ua + ub)
        ws = 0.5 * (ub - ua) * GL32_W
        rs_v = rs0_w_interp(us / (2.0 * a))
        F_te_p += fac * np.sum(ws * (-us * np.log(1.0 - rs_v**2 * np.exp(-us))))
    mp = F0_tm_pfa + F_te_p + F_lp - f_lo
    if mp < min_m_wit_pfa:
        min_m_wit_pfa, wa_wp = mp, a_um
    mp_dr = F0_tm_pfa + F_te_p + F_lpos_Drude_Au(a) - f_lo
    if mp_dr < min_m_wit_pfa_dr:
        min_m_wit_pfa_dr, wa_wpd = mp_dr, a_um
    F_tm_e, k_e, _, eval_te_e, _, _ = ex_base_cache[a_um]
    me = F_tm_e + eval_te_e(rs0_w_interp(k_e)) + F_lp - f_lo
    if me < min_m_wit_ex:
        min_m_wit_ex, wa_we = me, a_um

print(f"  Static limits: R_s(0+, 20/m) = {rs0_wit_20:+.6f} (non-Meissner) | R_s(0+, k0) = {rs0_wit_k0:+.6f} (plasma-like)")
print(f"  All 39 Bimonte a (PEC l>=1):      PFA min(F-F_lo) = {min_m_wit_pfa:+.4f} fN (a={wa_wp} um), EX min(F-F_lo) = {min_m_wit_ex:+.4f} fN (a={wa_we} um)")
print(f"  All 39 Bimonte a (Drude Au l>=1): PFA min(F-F_lo) = {min_m_wit_pfa_dr:+.4f} fN (a={wa_wpd} um)")
assert abs(rs0_wit_20) < 0.015 and rs0_wit_k0 < -0.98 and min_m_wit_pfa > 0.70 and min_m_wit_ex > 0.15 and min_m_wit_pfa_dr > 0.15

print("\n=========================================================================")
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - T_START:.2f} s.")
print("=========================================================================")
