#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-008486:
"Density limits of the monomer-exchange approximation for dynamic Au-Pt Janus clusters"

Dependencies: Python standard library, numpy, scipy ONLY (no network, no external files).

Provenance of embedded experimental data:
  All digitized arrays below were extracted directly from the vector graphics stream
  (Page 4, Fig. 2b, 2c inset, 2d, 2e) and lossless 8-bit RGB image XObject (/Im6,
  object 331, 455x432 px, Fig. 2c heatmap & colorbar LUT) of the published HAL
  postprint of Ginot et al., Nature Communications 9, 696 (2018)
  [DOI: 10.1038/s41467-017-02625-7; HAL: hal-02178336; PMC5814572], at area fraction
  Phi_0 = 0.09, isolated swimmer speed v_0 = 8.6 um/s, and frame interval tau_s = 0.05 s.
"""

import time
import numpy as np
from scipy.linalg import expm, logm
from scipy.optimize import root
from scipy.special import iv

# ==============================================================================
# EMBEDDED EXPERIMENTAL DATA (Ginot et al., Nat. Commun. 9, 696, 2018, Fig. 2)
# ==============================================================================

# Published physical constants (Ginot 2018 Methods & Eqs. 5, 8, 9; Ginot 2015 PRX)
A_COL  = 1.1                              # um, SEM colloid radius (Ginot 2018 Methods)
A_EOS  = 1.39                             # um, effective dense radius (Ginot 2015 PRX: 1.34-1.44 um)
A_CL18 = 1.6                              # um, center-to-center half-spacing inside clusters (Ginot 2018 Eq. 9)
PHI_CL = np.pi / (2.0 * np.sqrt(3.0))     # 0.9069, 2D close-packed cluster fraction (Ginot 2018 Eq. 9)
D_CUT  = 3.4                              # um, Delaunay triangle edge cutoff (Ginot 2018 Methods)
TAU_P  = 0.5                              # s, triangle persistence time (Ginot 2018 Methods)
V0     = 8.6                              # um/s, isolated swimmer speed (Ginot 2018 Fig. 2)
TAU_S  = 0.05                             # s, camera sampling interval (20 fps, Ginot 2018)
PHI0   = 0.09                             # reference area fraction (Ginot 2018 Fig. 2)
N_TOT0 = PHI0 / (np.pi * A_COL**2)        # 0.023676 um^-2
KA0    = 0.50                             # s^-1, published joint-fit monomer aggregation coeff (Eq. 5)
KF0    = 0.52                             # s^-1, published joint-fit monomer fragmentation coeff (Eq. 5)
KAPPA0 = KA0 / KF0                        # 0.961538

# Fig. 2b: Stationary cluster size distribution C_N / C_3 (63 vector points, N=3..66)
FIG2B_CSD = [
    (3, 0.999961), (4, 0.47754), (5, 0.287299), (6, 0.202015), (7, 0.148744), (8, 0.10803),
    (9, 0.089175), (10, 0.072574), (11, 0.061773), (12, 0.057547), (13, 0.047666), (14, 0.039824),
    (15, 0.034809), (16, 0.03035), (17, 0.027972), (18, 0.02338), (19, 0.021221), (20, 0.017295),
    (21, 0.01676), (22, 0.014092), (23, 0.013484), (24, 0.011795), (25, 0.01129), (26, 0.010185),
    (27, 0.008866), (28, 0.008618), (29, 0.007221), (30, 0.007199), (31, 0.007196), (32, 0.006804),
    (33, 0.005694), (34, 0.005523), (35, 0.005418), (36, 0.004572), (37, 0.004192), (38, 0.003706),
    (39, 0.00355), (40, 0.00377), (41, 0.003351), (42, 0.00318), (43, 0.002678), (44, 0.002065),
    (45, 0.001857), (46, 0.001631), (47, 0.001532), (48, 0.00144), (49, 0.00134), (50, 0.001184),
    (51, 0.001268), (52, 0.001318), (53, 0.001179), (54, 0.00102), (55, 0.001025), (56, 0.000812),
    (57, 0.000715), (58, 0.00074), (59, 0.000789), (60, 0.000836), (61, 0.000769), (62, 0.000623),
    (63, 0.000549), (64, 0.000618), (66, 0.000536),
]

# Fig. 2d: Measured monomer aggregation rates C_1 A_N (s^-1, 62 vector points, N=3..64)
FIG2D_C1_AN = [
    (3, 0.9527), (4, 1.1496), (5, 1.1636), (6, 1.2763), (7, 1.3776), (8, 1.3616),
    (9, 1.4599), (10, 1.5562), (11, 1.5451), (12, 1.7435), (13, 1.7522), (14, 1.7447),
    (15, 1.8364), (16, 1.8083), (17, 2.0068), (18, 1.8814), (19, 2.086), (20, 2.0539),
    (21, 2.0732), (22, 2.1749), (23, 2.4082), (24, 2.2226), (25, 2.2596), (26, 2.5332),
    (27, 2.3744), (28, 2.645), (29, 2.4207), (30, 2.4588), (31, 2.4288), (32, 2.8513),
    (33, 2.6131), (34, 2.572), (35, 2.842), (36, 2.9624), (37, 3.0948), (38, 2.8708),
    (39, 2.9621), (40, 3.0342), (41, 2.8726), (42, 3.3287), (43, 3.6434), (44, 3.0508),
    (45, 3.3794), (46, 2.8621), (47, 3.5454), (48, 3.0273), (49, 3.4767), (50, 3.2888),
    (51, 2.9849), (52, 3.7263), (53, 4.3311), (54, 3.5961), (55, 3.971), (56, 4.2762),
    (57, 3.3066), (58, 4.0944), (59, 3.4688), (60, 4.6473), (61, 3.9442), (62, 4.1554),
    (63, 4.103), (64, 4.5772),
]

# Fig. 2d: Measured monomer fragmentation rates F_N (s^-1, 61 vector points, N=4..64)
FIG2D_FN = [
    (4, 1.35), (5, 1.7953), (6, 1.7816), (7, 1.8859), (8, 1.7549), (9, 1.701),
    (10, 1.719), (11, 1.6788), (12, 1.8702), (13, 2.0829), (14, 2.0276), (15, 2.0489),
    (16, 1.9448), (17, 2.2906), (18, 2.197), (19, 2.4123), (20, 2.079), (21, 2.5413),
    (22, 2.2691), (23, 2.4147), (24, 2.5809), (25, 2.5455), (26, 2.6791), (27, 2.6334),
    (28, 2.8819), (29, 2.6415), (30, 2.4537), (31, 2.6906), (32, 3.2672), (33, 3.076),
    (34, 2.966), (35, 3.2465), (36, 3.5701), (37, 3.5052), (38, 3.0491), (39, 2.7571),
    (40, 3.2854), (41, 3.5955), (42, 3.3596), (43, 3.9344), (44, 4.3116), (45, 3.3216),
    (46, 3.4415), (47, 2.9483), (48, 3.426), (49, 3.3404), (50, 3.2714), (51, 3.1451),
    (52, 3.7335), (53, 3.3982), (54, 3.7934), (55, 4.1948), (56, 4.3635), (57, 3.7233),
    (58, 2.8323), (59, 3.5213), (60, 3.742), (61, 4.927), (62, 4.7209), (63, 4.6253),
    (64, 3.3674),
]

# Fig. 2c inset: Conditional size-change histogram at N_0=20, Delta t = tau_s = 0.05 s (%)
FIG2C_INSET_N20_PCT = {-9: 0.2843, -8: 0.7075, -7: 0.4942, -6: 1.4158, -5: 1.5582, -4: 2.5487, -3: 3.7531, -2: 6.6542, -1: 34.8895, 1: 33.2624, 2: 6.5103, 3: 2.6182, 4: 1.3449, 5: 1.1329, 6: 0.638, 7: 0.7075, 8: 0.424, 9: 0.212, 10: 0.1418}

# Fig. 2e: Size persistence probability P(N_0|N_0, Delta t) for Delta t = 1, 2, 3, 5 * tau_s
FIG2E_PERSISTENCE = {
    1: {
        3: 0.9745, 4: 0.9291, 5: 0.9099, 6: 0.8995, 7: 0.8869, 8: 0.8767, 9: 0.8762, 10: 0.8643,
        11: 0.8517, 12: 0.8533, 13: 0.8401, 14: 0.8339, 15: 0.83, 16: 0.8221, 17: 0.8231, 18: 0.8175,
        19: 0.8159, 20: 0.7947, 21: 0.8021, 22: 0.7917, 23: 0.7848, 24: 0.7708, 25: 0.7828, 26: 0.7736,
        27: 0.7467, 28: 0.7625, 29: 0.7446, 30: 0.7521, 31: 0.7562, 32: 0.7443, 33: 0.7239, 34: 0.7284,
        35: 0.7477, 36: 0.698, 37: 0.7148, 38: 0.7202, 39: 0.684, 40: 0.7157, 41: 0.7063, 42: 0.7186,
        43: 0.6928, 44: 0.6683, 45: 0.6671, 46: 0.6929, 47: 0.689, 48: 0.6819, 49: 0.6929, 50: 0.6566,
        51: 0.6986, 52: 0.6673, 53: 0.6397, 54: 0.6225, 55: 0.6667, 56: 0.6044, 57: 0.6507, 58: 0.6007,
        59: 0.6161, 60: 0.638,
    },
    2: {
        3: 0.9498, 4: 0.8685, 5: 0.8338, 6: 0.8155, 7: 0.7948, 8: 0.7764, 9: 0.7758, 10: 0.757,
        11: 0.7365, 12: 0.7396, 13: 0.7171, 14: 0.7085, 15: 0.7034, 16: 0.6923, 17: 0.6958, 18: 0.6875,
        19: 0.6836, 20: 0.6531, 21: 0.6631, 22: 0.6452, 23: 0.6365, 24: 0.6172, 25: 0.6325, 26: 0.6253,
        27: 0.5798, 28: 0.6015, 29: 0.5797, 30: 0.5865, 31: 0.6031, 32: 0.5726, 33: 0.5534, 34: 0.5634,
        35: 0.5875, 36: 0.5301, 37: 0.5603, 38: 0.5411, 39: 0.4989, 40: 0.533, 41: 0.5382, 42: 0.5533,
        43: 0.5145, 44: 0.4923, 45: 0.4583, 46: 0.4952, 47: 0.4905, 48: 0.4901, 49: 0.4961, 50: 0.4632,
        51: 0.5263, 52: 0.4746, 53: 0.4543, 54: 0.441, 55: 0.4883, 56: 0.4178, 57: 0.4633, 58: 0.3957,
        59: 0.3787, 60: 0.4259,
    },
    3: {
        3: 0.9257, 4: 0.8154, 5: 0.7681, 6: 0.7434, 7: 0.7165, 8: 0.6924, 9: 0.6927, 10: 0.6708,
        11: 0.6451, 12: 0.6511, 13: 0.6195, 14: 0.6088, 15: 0.6058, 16: 0.5907, 17: 0.5991, 18: 0.5841,
        19: 0.5852, 20: 0.5516, 21: 0.558, 22: 0.5384, 23: 0.531, 24: 0.5044, 25: 0.521, 26: 0.5192,
        27: 0.4645, 28: 0.4997, 29: 0.4696, 30: 0.4787, 31: 0.492, 32: 0.4601, 33: 0.433, 34: 0.4466,
        35: 0.4784, 36: 0.4251, 37: 0.4546, 38: 0.4202, 39: 0.3837, 40: 0.432, 41: 0.427, 42: 0.4399,
        43: 0.4016, 44: 0.3722, 45: 0.3397, 46: 0.3791, 47: 0.375, 48: 0.3727, 49: 0.3722, 50: 0.3386,
        51: 0.4146, 52: 0.3515, 53: 0.3482, 54: 0.3369, 55: 0.3716, 56: 0.3253, 57: 0.336, 58: 0.2884,
        59: 0.2585, 60: 0.3376,
    },
    5: {
        3: 0.8801, 4: 0.7265, 5: 0.6597, 6: 0.6261, 7: 0.5919, 8: 0.5621, 9: 0.5647, 10: 0.5393,
        11: 0.5068, 12: 0.5209, 13: 0.482, 14: 0.4683, 15: 0.4659, 16: 0.4513, 17: 0.4591, 18: 0.4392,
        19: 0.4465, 20: 0.4125, 21: 0.4161, 22: 0.4001, 23: 0.3936, 24: 0.3615, 25: 0.3829, 26: 0.3774,
        27: 0.322, 28: 0.3649, 29: 0.3374, 30: 0.3391, 31: 0.353, 32: 0.326, 33: 0.3002, 34: 0.3132,
        35: 0.3404, 36: 0.2793, 37: 0.3322, 38: 0.2832, 39: 0.2517, 40: 0.2944, 41: 0.3009, 42: 0.295,
        43: 0.2945, 44: 0.237, 45: 0.2059, 46: 0.2683, 47: 0.2551, 48: 0.2252, 49: 0.2563, 50: 0.2105,
        51: 0.2823, 52: 0.2004, 53: 0.2368, 54: 0.2219, 55: 0.2201, 56: 0.2066, 57: 0.1538, 58: 0.1492,
        59: 0.1496, 60: 0.2237,
    },
}

# Fig. 2c heatmap (/Im6, obj 331): Unoccluded 32x32 raw decoded transition submatrix P_raw(N1|N0, tau_s)
# Rows N0 = 3..34 (index 0..31), Columns N1 = 3..34 (index 0..31); exact colorbar LUT col=443.
FIG2C_P_RAW_32 = np.array([
    [1, 0.020027, 0.003663, 0.000838, 0.000282, 0.000169, 6.2e-05, 4.4e-05, 2.5e-05, 2.5e-05, 2e-05, 1.3e-05, 5e-06, 2e-05, 1.6e-05, 8e-06, 0, 2e-06, 5e-06, 2e-06, 2e-06, 0, 5e-06, 8e-06, 0, 0, 0, 2e-06, 2e-06, 2e-06, 5e-06, 2e-06],
    [0.038023, 0.937903, 0.023509, 0.005737, 0.001929, 0.000401, 0.00018, 5.7e-05, 2e-05, 0, 5e-06, 1e-05, 5e-06, 5e-06, 0, 1e-05, 5e-06, 0, 0, 0, 5e-06, 0, 5e-06, 0, 5e-06, 0, 0, 0, 0, 0, 0, 0],
    [0.012382, 0.04054, 0.937903, 0.027595, 0.006117, 0.002745, 0.001155, 0.000256, 0.000158, 0.000104, 1.7e-05, 1.7e-05, 0, 9e-06, 0, 0, 0, 0, 0, 9e-06, 0, 0, 9e-06, 0, 0, 9e-06, 0, 0, 0, 0, 0, 0],
    [0.003547, 0.014076, 0.038023, 0.937903, 0.032392, 0.006316, 0.003022, 0.001697, 0.000838, 0.000264, 9.8e-05, 1.2e-05, 1.2e-05, 1.2e-05, 0, 0, 0, 1.2e-05, 1.2e-05, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0.002057, 0.005737, 0.012382, 0.043225, 0.879661, 0.034537, 0.007656, 0.003327, 0.002057, 0.001083, 0.000502, 0.000233, 8.3e-05, 0, 3.3e-05, 1.7e-05, 0, 0, 0, 0, 0, 0, 1.7e-05, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0.001272, 0.002057, 0.006316, 0.013202, 0.047588, 0.879661, 0.034537, 0.008987, 0.003663, 0.002338, 0.001809, 0.000984, 0.000256, 0.000218, 0, 0, 0, 0, 0, 2.2e-05, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0.000628, 0.000502, 0.00312, 0.005381, 0.013202, 0.044633, 0.879661, 0.038023, 0.009582, 0.003663, 0.002415, 0.001193, 0.000923, 0.000376, 2.7e-05, 5.5e-05, 2.7e-05, 0, 2.7e-05, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0.000589, 0.000401, 0.001446, 0.004888, 0.006735, 0.012382, 0.047588, 0.879661, 0.043225, 0.009894, 0.003905, 0.002415, 0.001446, 0.000866, 0.000692, 6.7e-05, 0.000169, 9.8e-05, 3.3e-05, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0.000282, 0.000115, 0.000364, 0.002574, 0.005381, 0.006316, 0.013202, 0.052391, 0.879661, 0.047588, 0.009894, 0.004584, 0.002745, 0.001868, 0.000838, 0.000762, 0.000233, 0.000115, 7.8e-05, 0, 0, 0, 4e-05, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0.000376, 0.000169, 4.1e-05, 0.000428, 0.003547, 0.003905, 0.005381, 0.012382, 0.052391, 0.879661, 0.047588, 0.009582, 0.003905, 0.002574, 0.001446, 0.000923, 0.000923, 0.00067, 0.000211, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0.000264, 0.000264, 0, 0.000364, 0.001272, 0.003663, 0.003905, 0.005737, 0.014535, 0.059558, 0.825037, 0.050738, 0.010549, 0.005211, 0.002193, 0.002338, 0.001193, 0.000714, 0.000364, 0.00031, 5.2e-05, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0.000364, 0.000123, 0.000256, 0, 0.000628, 0.001929, 0.003663, 0.003905, 0.006117, 0.015497, 0.059558, 0.825037, 0.050738, 0.011247, 0.005211, 0.001868, 0.002193, 0.000923, 0.000866, 0.000364, 0.00031, 5.9e-05, 0, 0.000123, 0, 0, 0, 0, 0, 0, 0, 0],
    [0.000144, 0, 7.1e-05, 0, 0.000282, 0.001083, 0.002193, 0.003663, 0.005211, 0.00718, 0.014535, 0.059558, 0.825037, 0.052391, 0.012382, 0.004584, 0.002745, 0.002193, 0.001193, 0.001155, 0.000364, 0.000364, 7.1e-05, 7.1e-05, 0, 0, 0, 0, 0, 0, 0, 0],
    [0.000256, 7.8e-05, 7.8e-05, 7.8e-05, 0, 0.000331, 0.001493, 0.001929, 0.00312, 0.004584, 0.007905, 0.015497, 0.063502, 0.825037, 0.059558, 0.010549, 0.005211, 0.003327, 0.002057, 0.001446, 0.001083, 0.000158, 7.8e-05, 0.000256, 7.8e-05, 7.8e-05, 7.8e-05, 0, 0, 0, 7.8e-05, 0],
    [0.000264, 0, 0, 8.6e-05, 0.00018, 0, 0.00018, 0.001356, 0.002834, 0.003547, 0.004439, 0.00718, 0.017617, 0.059558, 0.825037, 0.05586, 0.012382, 0.003663, 0.002574, 0.001272, 0.001493, 0.000866, 0.000838, 0.000342, 8.6e-05, 8.6e-05, 0, 0, 0, 0, 0, 0],
    [0.000211, 0, 0.000211, 0, 0, 0, 0.000211, 0.000628, 0.001592, 0.00312, 0.004164, 0.004439, 0.007656, 0.015497, 0.06557, 0.825037, 0.059558, 0.010549, 0.003327, 0.002574, 0.001809, 0.001446, 0.001083, 0.000628, 0.000104, 0.000104, 0, 0.000104, 0, 0, 0, 0],
    [0.000115, 0.000115, 0, 0.000115, 0, 0, 0.000115, 0.000115, 0.000589, 0.001929, 0.001868, 0.00312, 0.004164, 0.005737, 0.017617, 0.06557, 0.825037, 0.05586, 0.013202, 0.004584, 0.003022, 0.002193, 0.001868, 0.000838, 0.000923, 0.000838, 0.000233, 0.000471, 0, 0, 0, 0],
    [0.000144, 0.000144, 0.000144, 0.000291, 0, 0.000144, 0, 0, 0.000553, 0.001446, 0.001016, 0.002834, 0.00312, 0.005211, 0.007656, 0.014076, 0.07454, 0.79901, 0.069911, 0.014076, 0.005381, 0.002745, 0.002338, 0.001272, 0.001446, 0.000866, 0.000428, 0.000291, 0.000291, 0.000291, 0, 0],
    [0.000291, 0.000144, 0, 0, 0, 0, 0, 0, 0.000442, 0.000714, 0.001193, 0.001929, 0.002057, 0.005211, 0.003547, 0.006117, 0.014076, 0.069911, 0.79901, 0.063502, 0.013202, 0.006117, 0.004439, 0.001929, 0.002834, 0.000714, 0.001016, 0.000442, 0.000291, 0.000291, 0.000144, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0.00018, 0.001272, 0.000866, 0.001929, 0.003547, 0.00312, 0.003905, 0.006735, 0.018784, 0.069911, 0.79901, 0.06557, 0.016002, 0.005381, 0.002834, 0.002745, 0.002338, 0.002193, 0.000692, 0.000866, 0.000342, 0, 0.000342],
    [0.000364, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.00018, 0.00018, 0.001155, 0.002574, 0.003547, 0.002834, 0.005381, 0.006316, 0.018784, 0.07454, 0.79901, 0.069911, 0.011247, 0.004888, 0.003905, 0.003905, 0.002193, 0.002057, 0.001493, 0, 0.000364, 0.000364],
    [0.000211, 0.000211, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.000211, 0.000628, 0.002338, 0.000628, 0.002057, 0.003022, 0.00312, 0.00718, 0.015497, 0.082064, 0.79901, 0.082064, 0.014535, 0.005381, 0.003663, 0.001697, 0.001493, 0.000628, 0.001493, 0.000428, 0.001272],
    [0.000218, 0, 0.000218, 0, 0, 0, 0, 0, 0, 0, 0.000218, 0, 0.00067, 0.00067, 0.001155, 0.002745, 0.002415, 0.00312, 0.005381, 0.005211, 0.016002, 0.076968, 0.79901, 0.069911, 0.014535, 0.006117, 0.00312, 0.002834, 0.002193, 0.001155, 0.00067, 0.000442],
    [0.000471, 0, 0, 0, 0, 0.000256, 0, 0, 0, 0, 0, 0, 0, 0.000471, 0.000984, 0.001493, 0.003022, 0.002193, 0.004164, 0.005381, 0.008429, 0.017617, 0.076968, 0.79901, 0.07454, 0.013202, 0.006316, 0.005211, 0.001929, 0.001929, 0.000471, 0.000984],
    [0.000553, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.000282, 0.000282, 0, 0.001155, 0.001446, 0.002834, 0.002338, 0.003327, 0.005737, 0.006316, 0.009894, 0.015497, 0.087497, 0.749394, 0.082064, 0.014535, 0.005211, 0.005737, 0.00312, 0.003905, 0.002338],
    [0.000291, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.000291, 0.000291, 0.000866, 0.001155, 0.001155, 0.002834, 0.004164, 0.004164, 0.002338, 0.00718, 0.020027, 0.087497, 0.749394, 0.076968, 0.016002, 0.005381, 0.003547, 0.002338, 0.001446],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.000342, 0, 0, 0, 0, 0.000342, 0.000342, 0.002057, 0.001809, 0.002834, 0.004584, 0.002415, 0.002834, 0.009582, 0.020027, 0.087497, 0.749394, 0.076968, 0.022049, 0.009894, 0.002057, 0.001809],
    [0.000692, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.000342, 0, 0.000342, 0.000692, 0.001446, 0.002057, 0.002834, 0.003547, 0.002415, 0.004584, 0.008429, 0.021353, 0.087497, 0.749394, 0.076968, 0.021353, 0.006316, 0.003547],
    [0.000342, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.000342, 0.000342, 0.001016, 0.000342, 0.001016, 0.002834, 0.002415, 0.004888, 0.006117, 0.006117, 0.016002, 0.076968, 0.749394, 0.087497, 0.018191, 0.007656],
    [0.000714, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.000714, 0.000714, 0.000714, 0.002193, 0.001868, 0.001868, 0.002193, 0.006117, 0.006735, 0.022049, 0.087497, 0.749394, 0.082064, 0.020027],
    [0.000428, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.000866, 0.000428, 0.001809, 0.000866, 0.000428, 0.006117, 0.002745, 0.004439, 0.009894, 0.022049, 0.093291, 0.749394, 0.093291],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.000923, 0.000923, 0.002338, 0.001868, 0.001868, 0.00312, 0.002338, 0.004888, 0.003547, 0.008429, 0.021353, 0.093291, 0.749394],
], dtype=float)

# ==============================================================================
# SECTION 1: VERIFICATION OF GINOT ET AL. (2018) FIG. 2b & 2d DATA VS EQS. (5)-(6)
# ==============================================================================

def verify_ginot_baseline():
    print("=" * 78)
    print("SECTION 1: Ginot et al. (2018) Fig. 2b & 2d Baseline Verification (Phi=0.09)")
    print("=" * 78)
    nA = np.array([x[0] for x in FIG2D_C1_AN], dtype=float)
    vA = np.array([x[1] for x in FIG2D_C1_AN], dtype=float)
    nF = np.array([x[0] for x in FIG2D_FN], dtype=float)
    vF = np.array([x[1] for x in FIG2D_FN], dtype=float)

    # OLS fits to Eq. (5): C1*A_N = kA * sqrt(N - 2), F_N = kF * sqrt(N)
    sA = np.sqrt(nA - 2.0)
    sF = np.sqrt(nF)
    kA_ols = float(np.dot(vA, sA) / np.dot(sA, sA))
    kF_ols = float(np.dot(vF, sF) / np.dot(sF, sF))
    rel_rms_A = float(np.sqrt(np.mean(((vA - KA0 * sA) / (KA0 * sA))**2)))
    rel_rms_A_ge4 = float(np.sqrt(np.mean(((vA[nA >= 4] - KA0 * sA[nA >= 4]) / (KA0 * sA[nA >= 4]))**2)))
    rel_rms_F = float(np.sqrt(np.mean(((vF - KF0 * sF) / (KF0 * sF))**2)))

    # Fig. 2b vs Eq. (6): C_N / C_3 = kappa^(N-3) / sqrt(N(N-1)(N-2)/6)
    nC = np.array([x[0] for x in FIG2B_CSD], dtype=float)
    vC = np.array([x[1] for x in FIG2B_CSD], dtype=float)
    eq6 = (KAPPA0**(nC - 3.0)) / np.sqrt(nC * (nC - 1.0) * (nC - 2.0) / 6.0)
    rms_log10_2b = float(np.sqrt(np.mean((np.log10(vC / eq6))**2)))
    # Check Ginot's +/-2% kappa envelope combined in quadrature with 10% point error
    env = np.sqrt((0.02 * (nC - 3.0))**2 + 0.10**2)
    max_exc_2b = float(np.max(np.abs(np.log(vC / eq6)) / env))

    print(f"  Fig. 2d OLS fits: kA = {kA_ols:.4f} s^-1 (pub: {KA0:.2f} +/- 0.005), kF = {kF_ols:.4f} s^-1 (pub: {KF0:.2f} +/- 0.005)")
    print(f"  Fig. 2d RMS relative residuals vs Eq. (5): A_N = {100*rel_rms_A:.1f}% ({100*rel_rms_A_ge4:.1f}% for N>=4), F_N = {100*rel_rms_F:.1f}% (Ginot stated ~10%)")
    print(f"  Fig. 2b vs Eq. (6) (63 pts, N=3..66): RMS log10 residual = {rms_log10_2b:.4f} dex, max/envelope = {max_exc_2b:.2f}")
    assert abs(kA_ols - KA0) < 0.02 and abs(kF_ols - KF0) < 0.02
    assert rms_log10_2b < 0.12


# ==============================================================================
# SECTION 2: FRAME-INTERVAL ALIASING & MATRIX-LOG DECONVOLUTION AT PHI_0 = 0.09
# ==============================================================================

def verify_aliasing_and_deconvolution():
    print("\n" + "=" * 78)
    print("SECTION 2: Finite-tau_s Aliasing vs Matrix-Log Deconvolution (Phi=0.09, tau_s=0.05s)")
    print("=" * 78)

    # 2a. Pure monomer birth-death chain exp(Q_mono * tau_s) on N=3..60 (reflecting & absorbing-surviving)
    for bc in ("reflect", "absorb"):
        Mm = 58
        ns = np.arange(3, 61, dtype=float)
        r_up = KA0 * np.sqrt(ns - 2.0); r_up[-1] = 0.0
        r_dn = KF0 * np.sqrt(ns)
        if bc == "reflect":
            r_dn[0] = 0.0
            Q_m = np.zeros((Mm, Mm))
            for i in range(Mm - 1):
                Q_m[i, i + 1] = r_up[i]
                Q_m[i + 1, i] = r_dn[i + 1]
            np.fill_diagonal(Q_m, -np.sum(Q_m, axis=1))
            P_m = expm(Q_m * TAU_S)
        else:
            Q_ext = np.zeros((Mm + 1, Mm + 1))
            for i in range(Mm):
                if i < Mm - 1:
                    Q_ext[i + 1, i + 2] = r_up[i]
                Q_ext[i + 1, i] = r_dn[i]
            np.fill_diagonal(Q_ext, -np.sum(Q_ext, axis=1))
            P_ext = expm(Q_ext * TAU_S)
            P_s = P_ext[1:, 1:]
            P_m = P_s / np.sum(P_s, axis=1, keepdims=True)
        rel = (KAPPA0**(ns - 3.0)) / np.sqrt(ns * (ns - 1.0) * (ns - 2.0) / 6.0)
        w60 = rel / np.sum(rel)
        f1 = f2 = f3 = 0.0
        for i in range(Mm):
            for j in range(Mm):
                if i == j:
                    continue
                d = abs(j - i)
                val = w60[i] * P_m[i, j]
                if d == 1: f1 += val
                elif d == 2: f2 += val
                else: f3 += val
        ft = f1 + f2 + f3
        i20 = 17
        p1_20 = P_m[i20, i20 - 1] + P_m[i20, i20 + 1]
        p2_20 = P_m[i20, i20 - 2] + P_m[i20, i20 + 2]
        p3_20 = 1.0 - P_m[i20, i20] - p1_20 - p2_20
        pt_20 = p1_20 + p2_20 + p3_20
        print(f"  Pure monomer exp(Q_mono*tau_s) [{bc:7s}] CSD(N=3..60): |dN|=1: {100*f1/ft:.2f}%, |dN|=2: {100*f2/ft:.2f}%, |dN|>=3: {100*f3/ft:.3f}%")
        if bc == "reflect":
            print(f"  Pure monomer exp(Q_mono*tau_s) [N0=20  ]             : |dN|=1: {100*p1_20/pt_20:.2f}%, |dN|=2: {100*p2_20/pt_20:.2f}%, |dN|>=3: {100*p3_20/pt_20:.3f}%")
            assert 0.030 < f2 / ft < 0.036 and f3 / ft < 0.0015

    # 2b. Verify heatmap alignment against Fig. 2e (N0=3..34) & Fig. 2c inset (N0=20)
    Msub = 32
    ratios = []
    for i in range(Msub):
        N0 = i + 3
        off_s = float(np.sum(FIG2C_P_RAW_32[i, :]) - FIG2C_P_RAW_32[i, i])
        exit_2e = 1.0 - FIG2E_PERSISTENCE[1][N0]
        if N0 <= 30:  # zero leakage beyond N1=34
            ratios.append(off_s / exit_2e)
    med_rat = float(np.median(ratios))
    print(f"\n  Heatmap alignment check (N0=3..30): median(off_sum / (1 - P_2e)) = {med_rat:.4f}")
    assert abs(med_rat - 1.0) < 0.02

    # Build stochastic submatrix P_sub_A (exact Fig. 2e diagonal, off-diagonals rescaled)
    # and P_sub_B (raw colorbar off-diagonals directly)
    P_sub_A = np.zeros((Msub, Msub))
    P_sub_B = np.zeros((Msub, Msub))
    for i in range(Msub):
        N0 = i + 3
        row = FIG2C_P_RAW_32[i, :].copy()
        row[i] = 0.0
        s_off = float(np.sum(row))
        scale = (1.0 - FIG2E_PERSISTENCE[1][N0]) / max(s_off, 1e-12)
        P_sub_A[i, :] = row * scale
        P_sub_A[i, i] = FIG2E_PERSISTENCE[1][N0]
        P_sub_B[i, :] = row
        P_sub_B[i, i] = max(0.0, 1.0 - s_off)

    csd_map = dict(FIG2B_CSD)
    w30 = np.array([csd_map[N] for N in range(3, 31)], dtype=float)
    w30 /= np.sum(w30)

    Q_out = {}
    for label, P_mat in [("Method A (Fig 2e diag)", P_sub_A), ("Method B (raw colorbar)", P_sub_B)]:
        Q_raw = np.real(logm(P_mat)) / TAU_S
        off = ~np.eye(Msub, dtype=bool)
        min_neg = float(np.min(Q_raw[off]))
        max_pos = float(np.max(Q_raw[off]))
        Q_pos = Q_raw.copy()
        Q_pos[off] = np.maximum(Q_pos[off], 0.0)
        np.fill_diagonal(Q_pos, 0.0)
        np.fill_diagonal(Q_pos, -np.sum(Q_pos, axis=1))
        recon_err = float(np.max(np.abs(expm(Q_pos * TAU_S) - P_mat)))
        Q_out[label] = Q_pos

        r1 = r2 = r3 = d1 = d2 = d3 = m1 = m2 = m3 = 0.0
        for i in range(28):  # N0 = 3..30
            for j in range(Msub):
                if i == j: continue
                dn = abs(j - i)
                pij, qij = P_mat[i, j], Q_pos[i, j]
                if dn == 1:
                    r1 += w30[i] * pij; d1 += w30[i] * qij; m1 += w30[i] * qij
                elif dn == 2:
                    r2 += w30[i] * pij; d2 += w30[i] * qij; m2 += 2.0 * w30[i] * qij
                else:
                    r3 += w30[i] * pij; d3 += w30[i] * qij; m3 += dn * w30[i] * qij
        rt, dt, mt = r1 + r2 + r3, d1 + d2 + d3, m1 + m2 + m3
        ginot_90 = (r1 + 2.0 * r2) / (rt + r2)
        i20 = 17
        r20 = [sum(P_mat[i20, j] for j in range(Msub) if abs(j - i20) == 1),
               sum(P_mat[i20, j] for j in range(Msub) if abs(j - i20) == 2),
               sum(P_mat[i20, j] for j in range(Msub) if abs(j - i20) >= 3)]
        q20 = [sum(Q_pos[i20, j] for j in range(Msub) if abs(j - i20) == 1),
               sum(Q_pos[i20, j] for j in range(Msub) if abs(j - i20) == 2),
               sum(Q_pos[i20, j] for j in range(Msub) if abs(j - i20) >= 3)]
        print(f"\n  Matrix-log Deconvolution [{label}]:")
        print(f"    Q_raw off-diag range: [{min_neg:.4f}, {max_pos:.4f}] s^-1, recon max|expm(Q_pos*tau)-P|={recon_err:.2e}")
        print(f"    RAW 1-frame (N0=3..30): |dN|=1: {100*r1/rt:.2f}%, |dN|=2: {100*r2/rt:.2f}%, |dN|>=3: {100*r3/rt:.2f}%  (Ginot 2x-doublet mono = {100*ginot_90:.2f}%)")
        print(f"    DECONVOLVED (N0=3..30): |dN|=1: {100*d1/dt:.2f}%, |dN|=2: {100*d2/dt:.2f}%, |dN|>=3: {100*d3/dt:.2f}%  (aliasing removed: d2={100*(r2/rt-d2/dt):+.2f} pp, d3+={100*(r3/rt-d3/dt):+.2f} pp)")
        print(f"    MASS-FLUX   (N0=3..30): |dN|=1: {100*m1/mt:.2f}%, |dN|=2: {100*m2/mt:.2f}%, |dN|>=3: {100*m3/mt:.2f}%  (|dN|>=3 vs |dN|=1 only: {100*m3/(m1+m3):.2f}%)")
        print(f"    At N0=20 RAW / DECV   : |dN|=1: {100*r20[0]/sum(r20):.2f}%/{100*q20[0]/sum(q20):.2f}%, |dN|=2: {100*r20[1]/sum(r20):.2f}%/{100*q20[1]/sum(q20):.2f}%, |dN|>=3: {100*r20[2]/sum(r20):.2f}%/{100*q20[2]/sum(q20):.2f}%")
        assert recon_err < 1e-3 and abs(ginot_90 - 0.897) < 0.005

    # 2c. Fig. 2e dt-independent excess exit rate Delta_Gamma(N0)
    print("\n  Fig. 2e excess exit rate Delta_Gamma(N0) = -(1/dt)*ln(P_exp/P_Skellam) across dt=1,2,3,5*tau_s:")
    for N0 in [5, 10, 20, 30, 40, 45, 50, 55]:
        lam0, mu0 = KA0 * np.sqrt(N0 - 2.0), KF0 * np.sqrt(N0)
        vals = []
        for mult in [1, 2, 3, 5]:
            dt = mult * TAU_S
            p_sk = np.exp(-(lam0 + mu0) * dt) * iv(0, 2.0 * np.sqrt(lam0 * mu0) * dt)
            p_ex = FIG2E_PERSISTENCE[mult][N0]
            vals.append(-(1.0 / dt) * np.log(p_ex / p_sk))
        print(f"    N0={N0:2d}: dt=1,2,3,5 -> {[round(float(v), 2) for v in vals]} => mean = {float(np.mean(vals)):+.2f} s^-1 (mono_tot={lam0+mu0:.2f} s^-1)")

    return Q_out["Method A (Fig 2e diag)"]


# ==============================================================================
# SECTION 3: PARAMETER-FREE 2D BALLISTIC MERGER KERNEL & STICKING EFFICIENCY
# ==============================================================================

def K_ball_scalar(N, M):
    return (np.sqrt(N) + np.sqrt(M)) * np.sqrt(1.0 / N + 1.0 / M)

def build_K_ball(Nmax):
    ns = np.arange(3, Nmax + 1, dtype=float)
    I, J = np.meshgrid(ns, ns, indexing='ij')
    return np.sqrt(I + J) * (1.0 / np.sqrt(I) + 1.0 / np.sqrt(J))

def verify_ballistic_kernel(Q_A):
    print("\n" + "=" * 78)
    print("SECTION 3: Parameter-Free 2D Ballistic Kernel K_ball(N,M) & Detailed-Balance Test")
    print("=" * 78)
    csd_map = dict(FIG2B_CSD)
    Ms = np.arange(3, 11)
    obs_m = np.array([FIG2C_INSET_N20_PCT[int(M)] for M in Ms])
    raw_p = np.array([K_ball_scalar(20.0, float(M)) * csd_map[int(M)] for M in Ms])
    c_amp = float(np.exp(np.mean(np.log(obs_m / raw_p))))
    pred_m = c_amp * raw_p
    rms_dex = float(np.sqrt(np.mean((np.log10(obs_m / pred_m))**2)))
    print(f"  N0=20 merger spectrum (M=+3..+10, 0 shape params): RMS log10 residual = {rms_dex:.3f} dex")
    assert rms_dex < 0.15

    # Zero-parameter detailed-balance skew test Frag(-M)/Merg(+M) at N0=20
    print("  Zero-parameter DB skew test Frag(-M)/Merg(+M) at N0=20:")
    eq6 = lambda n: (KAPPA0**(n - 3.0)) / np.sqrt(n * (n - 1.0) * (n - 2.0) / 6.0)
    for M in [3, 4, 5, 6]:
        obs_r = FIG2C_INSET_N20_PCT[-M] / FIG2C_INSET_N20_PCT[M]
        db_2b = (K_ball_scalar(20.0 - M, M) / K_ball_scalar(20.0, M)) * (csd_map[20 - M] / csd_map[20])
        db_6  = (K_ball_scalar(20.0 - M, M) / K_ball_scalar(20.0, M)) * (eq6(20 - M) / eq6(20))
        print(f"    M={M}: obs={obs_r:.2f}, DB(Fig2b)={db_2b:.2f}, DB(Eq6)={db_6:.2f}")

    # Size-scaling across N0=8..28 in deconvolved Q_A
    prefs = []
    for N0 in range(8, 29, 2):
        i = N0 - 3
        M_hi = min(N0, 34 - N0)
        g_m = sum(Q_A[i, i + M] for M in range(3, M_hi + 1))
        g_1 = Q_A[i, i + 1]
        k_sum = sum(K_ball_scalar(float(N0), float(M)) * csd_map[M] for M in range(3, M_hi + 1))
        prefs.append((g_m / g_1) / (k_sum / np.sqrt(N0 - 2.0)))
    print(f"  N0=8..28 merger-to-monomer prefactor: {np.mean(prefs):.4f} +/- {np.std(prefs):.4f} (CV={100*np.std(prefs)/np.mean(prefs):.1f}%)")
    assert np.std(prefs) / np.mean(prefs) < 0.20


# ==============================================================================
# SECTION 4: FULL BINARY SMOLUCHOWSKI SOLVER (EXACT ANALYTICAL JACOBIAN)
# ==============================================================================

def compute_spt(C, C1, ns, Rn, vi, vj, alpha_cl, use_spt=True):
    M = len(ns)
    if not use_spt:
        return np.ones(M), np.ones_like(vi, dtype=float), 1.0, 0.0
    mass_cl = np.dot(ns, C)
    Phi_cl = np.pi * A_COL**2 * mass_cl
    Phi_1  = np.pi * A_COL**2 * C1
    Psi = alpha_cl * Phi_cl + Phi_1
    Psi_cap = min(Psi, 0.85)
    inv1 = 1.0 / (1.0 - Psi_cap)
    zeta1 = np.dot(Rn, C) + A_COL * C1
    perim = np.pi * zeta1 * (inv1**2)
    g_mono = inv1 + (Rn * A_COL / (Rn + A_COL)) * perim
    g_bi_v = inv1 + (Rn[vi] * Rn[vj] / (Rn[vi] + Rn[vj])) * perim
    g_nuc  = inv1**2
    return g_mono, g_bi_v, g_nuc, Psi

def compute_g_full(C, C1, Rn, Psi, use_spt=True):
    if not use_spt:
        return np.ones((len(Rn), len(Rn)))
    inv1 = 1.0 / (1.0 - min(Psi, 0.85))
    zeta1 = np.dot(Rn, C) + A_COL * C1
    perim = np.pi * zeta1 * (inv1**2)
    return inv1 + (Rn[:, None] * Rn[None, :] / (Rn[:, None] + Rn[None, :])) * perim

def build_model(model_name, theta_cl0=0.65, alpha_cl=1.76, target_f_multi0=0.1078,
                lam_act=0.25, beta_arr=2.0, shat_frac=0.50, Nmax=200):
    M = Nmax - 2
    ns = np.arange(3, Nmax + 1, dtype=float)
    K_ball = build_K_ball(Nmax)
    a_disk = A_COL * np.sqrt(alpha_cl * PHI_CL)
    Rn = a_disk * np.sqrt(ns / PHI_CL)
    ii, jj = np.meshgrid(np.arange(M), np.arange(M), indexing='ij')
    ss = ii + jj + 3
    valid = ss < M
    vi, vj, vs = ii[valid], jj[valid], ss[valid]

    use_spt = model_name not in ('M0_dilute_DB', 'M2_dilute_nonDB')
    c_shat = 0.0

    # Exact SPT-consistent monomer-only steady state C_0 at Phi_0 = 0.09
    C1_0 = (1.0 - theta_cl0) * N_TOT0
    rel = (KAPPA0**(ns - 3.0)) / np.sqrt(ns * (ns - 1.0) * (ns - 2.0) / 6.0)
    C_0 = ((theta_cl0 * N_TOT0) / np.dot(ns, rel)) * rel
    for _ in range(15):
        g_mono0, g_bi0_v, g_nuc0, Psi0 = compute_spt(C_0, C1_0, ns, Rn, vi, vj, alpha_cl, use_spt)
        a0 = KA0 / (C1_0 * g_mono0[12])
        r_up0 = C1_0 * a0 * g_mono0 * np.sqrt(ns - 2.0)
        r_dn0 = KF0 * np.sqrt(ns)
        rel_new = np.ones(M)
        for k in range(1, M):
            rel_new[k] = rel_new[k - 1] * (r_up0[k - 1] / r_dn0[k])
        C3_0 = (theta_cl0 * N_TOT0) / np.dot(ns, rel_new)
        C_0 = C3_0 * rel_new
    g_mono0, g_bi0_v, g_nuc0, Psi0 = compute_spt(C_0, C1_0, ns, Rn, vi, vj, alpha_cl, use_spt)
    K3 = C3_0 / (g_nuc0 * (C1_0**3))

    r_up0 = C1_0 * a0 * g_mono0 * np.sqrt(ns - 2.0); r_up0[-1] = 0.0
    r_dn0 = KF0 * np.sqrt(ns)
    rate_mono0 = np.sum(r_up0[:-1] * C_0[:-1]) + np.sum(r_dn0[1:] * C_0[1:])

    target_rate_m = (0.5 * target_f_multi0 / (1.0 - target_f_multi0)) * rate_mono0
    raw_merge0 = 0.5 * np.sum(g_bi0_v * K_ball[vi, vj] * C_0[vi] * C_0[vj])
    a_cl = target_rate_m / raw_merge0

    # Exact DB kernel at Phi_0 (R_ij(Phi_0) == 0 to machine precision)
    F_DB = np.zeros((M, M))
    F_DB[vi, vj] = a_cl * g_bi0_v * K_ball[vi, vj] * C_0[vi] * C_0[vj] / C_0[vs]

    ni, nj = ns[vi], ns[vj]
    raw_frac = ((ni + nj)**0.75) * np.exp(-1.5 * np.sqrt(np.minimum(ni, nj)))
    F_frac = np.zeros((M, M))
    F_frac[vi, vj] = (target_rate_m / (0.5 * np.sum(raw_frac * C_0[vs]))) * raw_frac

    raw_arr = ((ni + nj)**beta_arr) * np.exp(-1.5 * np.sqrt(np.minimum(ni, nj)))
    F_arr = np.zeros((M, M))
    F_arr[vi, vj] = (target_rate_m / (0.5 * np.sum(raw_arr * C_0[vs]))) * raw_arr

    if model_name in ('M0_dilute_DB', 'M1_SPT_DB'):
        F_mat = F_DB
    elif model_name in ('M2_dilute_nonDB', 'M3_SPT_active_frac'):
        F_mat = (1.0 - lam_act) * F_DB + lam_act * F_frac
    elif model_name == 'M4_SPT_coll_shatter':
        F_mat = (1.0 - shat_frac) * F_DB
        g_full0 = compute_g_full(C_0, C1_0, Rn, Psi0, use_spt)
        coll_rate0 = a_cl * ((g_full0 * K_ball) @ C_0)
        tot_shat0 = np.dot(coll_rate0[3:], C_0[3:])
        c_shat = (shat_frac * target_rate_m) / tot_shat0
    elif model_name == 'M5_SPT_size_arrest':
        F_mat = (1.0 - lam_act) * F_DB + lam_act * F_arr
    else:
        raise ValueError(model_name)

    return {
        'name': model_name, 'a0': a0, 'kF': KF0, 'K3': K3, 'a_cl': a_cl,
        'F_mat': F_mat, 'K_ball': K_ball,
        'use_spt': use_spt, 'alpha_cl': alpha_cl, 'c_shat': c_shat
    }

def solve_smol(Phi, params, C_init=None, Nmax=200, check_aliasing=False):
    M = Nmax - 2
    ns = np.arange(3, Nmax + 1, dtype=float)
    n_tot = Phi / (np.pi * A_COL**2)

    a0, kF, K3, a_cl = params['a0'], params['kF'], params['K3'], params['a_cl']
    F_mat, K_ball = params['F_mat'], params['K_ball']
    use_spt, alpha_cl, c_shat = params['use_spt'], params['alpha_cl'], params['c_shat']
    F3 = kF * np.sqrt(3.0)
    Anuc = K3 * F3
    a_disk = A_COL * np.sqrt(alpha_cl * PHI_CL)
    Rn = a_disk * np.sqrt(ns / PHI_CL)

    ii, jj = np.meshgrid(np.arange(M), np.arange(M), indexing='ij')
    ss = ii + jj + 3
    valid = ss < M
    vi, vj, vs = ii[valid], jj[valid], ss[valid]
    K_v = K_ball[vi, vj]
    F_v = F_mat[vi, vj]
    sqrt_nm2 = np.sqrt(ns - 2.0)
    sqrt_n   = np.sqrt(ns)
    rm_fac   = Rn * A_COL / (Rn + A_COL)
    rbi_fac_v = Rn[vi] * Rn[vj] / (Rn[vi] + Rn[vj])

    if c_shat > 0:
        ni, nj = ns[vi], ns[vj]
        raw_w = np.exp(-1.5 * np.sqrt(np.minimum(ni, nj)))
        sum_w = np.zeros(M)
        np.add.at(sum_w, vs, 0.5 * raw_w)
        w_shat = np.where(sum_w[vs] > 0, raw_w / np.maximum(sum_w[vs], 1e-30), 0.0)
        rbi_full = Rn[:, None] * Rn[None, :] / (Rn[:, None] + Rn[None, :])
    else:
        w_shat = None
        rbi_full = None

    def rhs_only(y):
        C = np.maximum(y, 0.0)
        mass_cl = np.dot(ns, C)
        C1 = max(n_tot - mass_cl, 1e-12 * n_tot)
        if use_spt:
            Phi_cl = np.pi * A_COL**2 * mass_cl
            Phi_1  = np.pi * A_COL**2 * C1
            Psi = alpha_cl * Phi_cl + Phi_1
            inv1 = 1.0 / (1.0 - min(Psi, 0.85))
            inv2 = inv1 * inv1
            zeta1 = np.dot(Rn, C) + A_COL * C1
            perim = np.pi * zeta1 * inv2
            g_mono = inv1 + rm_fac * perim
            g_bi_v = inv1 + rbi_fac_v * perim
            g_nuc  = inv2
        else:
            Psi = 0.0
            g_mono = np.ones(M)
            g_bi_v = np.ones_like(vi, dtype=float)
            g_nuc  = 1.0

        r_up = C1 * a0 * g_mono * sqrt_nm2
        r_up[-1] = 0.0
        r_dn = kF * sqrt_n

        dC = np.zeros(M)
        dC[0] += Anuc * g_nuc * (C1**3) - F3 * C[0]
        J_m = r_up[:-1] * C[:-1] - r_dn[1:] * C[1:]
        dC[:-1] -= J_m
        dC[1:]  += J_m

        A_v = a_cl * g_bi_v * K_v
        if c_shat > 0:
            g_full = (inv1 + rbi_full * perim) if use_spt else np.ones((M, M))
            coll_rate = a_cl * ((g_full * K_ball) @ C)
            F_eff_v = F_v + c_shat * coll_rate[vs] * w_shat
        else:
            F_eff_v = F_v

        R_v = A_v * C[vi] * C[vj] - F_eff_v * C[vs]
        np.add.at(dC, vs, 0.5 * R_v)
        np.add.at(dC, vi, -R_v)
        return dC

    def rhs_and_jac(y):
        C = np.maximum(y, 0.0)
        mass_cl = np.dot(ns, C)
        C1 = max(n_tot - mass_cl, 1e-12 * n_tot)
        if use_spt:
            Phi_cl = np.pi * A_COL**2 * mass_cl
            Phi_1  = np.pi * A_COL**2 * C1
            Psi = alpha_cl * Phi_cl + Phi_1
            Psi_cap = min(Psi, 0.85)
            inv1 = 1.0 / (1.0 - Psi_cap)
            inv2 = inv1 * inv1
            inv3 = inv2 * inv1
            zeta1 = np.dot(Rn, C) + A_COL * C1
            perim = np.pi * zeta1 * inv2
            g_mono = inv1 + rm_fac * perim
            g_bi_v = inv1 + rbi_fac_v * perim
            g_nuc  = inv2
        else:
            Psi = 0.0
            g_mono = np.ones(M)
            g_bi_v = np.ones_like(vi, dtype=float)
            g_nuc  = 1.0

        r_up = C1 * a0 * g_mono * sqrt_nm2
        r_up[-1] = 0.0
        r_dn = kF * sqrt_n

        dC = np.zeros(M)
        dC[0] += Anuc * g_nuc * (C1**3) - F3 * C[0]
        J_m = r_up[:-1] * C[:-1] - r_dn[1:] * C[1:]
        dC[:-1] -= J_m
        dC[1:]  += J_m

        A_v = a_cl * g_bi_v * K_v
        if c_shat > 0:
            g_full = (inv1 + rbi_full * perim) if use_spt else np.ones((M, M))
            GK = g_full * K_ball
            coll_rate = a_cl * (GK @ C)
            F_eff_v = F_v + c_shat * coll_rate[vs] * w_shat
        else:
            F_eff_v = F_v

        R_v = A_v * C[vi] * C[vj] - F_eff_v * C[vs]
        np.add.at(dC, vs, 0.5 * R_v)
        np.add.at(dC, vi, -R_v)

        # Analytical Jacobian J[p, q] = d(dC_p)/d(C_q)
        J = np.zeros((M, M))
        idx = np.arange(M)
        J[0, 0] -= F3
        J[idx[:-1], idx[:-1]] -= r_up[:-1]
        J[idx[:-1], idx[1:]]  += r_dn[1:]
        J[idx[1:],  idx[:-1]] += r_up[:-1]
        J[idx[1:],  idx[1:]]  -= r_dn[1:]

        np.add.at(J, (vs, vi), A_v * C[vj])
        np.add.at(J, (vs, vs), -0.5 * F_eff_v)
        np.add.at(J, (vi, vi), -A_v * C[vj])
        np.add.at(J, (vi, vj), -A_v * C[vi])
        np.add.at(J, (vi, vs), F_eff_v)

        dC1_dC = -ns
        J[0, :] += (3.0 * Anuc * g_nuc * C1 * C1) * dC1_dC
        dJm_dC1 = (r_up[:-1] / C1) * C[:-1]
        J[:-1, :] -= np.outer(dJm_dC1, dC1_dC)
        J[1:,  :] += np.outer(dJm_dC1, dC1_dC)

        if use_spt and Psi < 0.85:
            dPsi_dC   = (np.pi * A_COL**2 * (alpha_cl - 1.0)) * ns
            dzeta1_dC = Rn - A_COL * ns
            dperim_dPsi   = 2.0 * np.pi * zeta1 * inv3
            dperim_dzeta1 = np.pi * inv2
            J[0, :] += (Anuc * (C1**3) * 2.0 * inv3) * dPsi_dC
            dJm_dPsi   = C1 * a0 * (inv2 + rm_fac[:-1] * dperim_dPsi) * sqrt_nm2[:-1] * C[:-1]
            dJm_dzeta1 = C1 * a0 * (rm_fac[:-1] * dperim_dzeta1) * sqrt_nm2[:-1] * C[:-1]
            J[:-1, :] -= np.outer(dJm_dPsi, dPsi_dC) + np.outer(dJm_dzeta1, dzeta1_dC)
            J[1:,  :] += np.outer(dJm_dPsi, dPsi_dC) + np.outer(dJm_dzeta1, dzeta1_dC)
            dAv_dPsi   = a_cl * (inv2 + rbi_fac_v * dperim_dPsi) * K_v * C[vi] * C[vj]
            dAv_dzeta1 = a_cl * (rbi_fac_v * dperim_dzeta1) * K_v * C[vi] * C[vj]
            dC_dPsi   = np.zeros(M); np.add.at(dC_dPsi, vs, 0.5 * dAv_dPsi); np.add.at(dC_dPsi, vi, -dAv_dPsi)
            dC_dzeta1 = np.zeros(M); np.add.at(dC_dzeta1, vs, 0.5 * dAv_dzeta1); np.add.at(dC_dzeta1, vi, -dAv_dzeta1)
            J += np.outer(dC_dPsi, dPsi_dC) + np.outer(dC_dzeta1, dzeta1_dC)

        if c_shat > 0:
            dcoll_dC = a_cl * GK
            if use_spt and Psi < 0.85:
                dc_dPsi   = a_cl * (((inv2 + rbi_full * dperim_dPsi) * K_ball) @ C)
                dc_dzeta1 = a_cl * (((rbi_full * dperim_dzeta1) * K_ball) @ C)
                dcoll_dC = dcoll_dC + np.outer(dc_dPsi, dPsi_dC) + np.outer(dc_dzeta1, dzeta1_dC)
            T = np.zeros((M, M))
            np.add.at(T, (vs, vs), -0.5 * c_shat * w_shat * C[vs])
            np.add.at(T, (vi, vs),  c_shat * w_shat * C[vs])
            J += T @ dcoll_dC

        return dC, J

    if C_init is None:
        lo, hi = 1e-10 * n_tot, min(n_tot, 0.9999 * kF / a0)
        for _ in range(70):
            mid = 0.5 * (lo + hi)
            kap = a0 * mid / kF
            rel = (kap**(ns - 3.0)) / np.sqrt(ns * (ns - 1.0) * (ns - 2.0) / 6.0)
            if mid + K3 * (mid**3) * np.dot(ns, rel) < n_tot: lo = mid
            else: hi = mid
        C1_0 = 0.5 * (lo + hi)
        kap0 = a0 * C1_0 / kF
        C = K3 * (C1_0**3) * (kap0**(ns - 3.0)) / np.sqrt(ns * (ns - 1.0) * (ns - 2.0) / 6.0)
    else:
        C = C_init.copy()

    # Fast adaptive relaxation (calling cheap rhs_only!) + exact linear-coord hybr with analytical Jacobian
    for step in range(150):
        dC = rhs_only(C)
        if np.max(np.abs(dC)) < 1e-4 * n_tot and step >= 15:
            break
        max_rel = np.max(np.abs(dC) / np.maximum(C, 1e-15))
        dt_eff = min(0.025, 0.25 / max(max_rel, 1e-6))
        C = np.maximum(C + dt_eff * dC, 0.0)
        mcl = np.dot(ns, C)
        if mcl > 0.999 * n_tot:
            C *= (0.995 * n_tot / mcl)

    res = root(rhs_and_jac, C, jac=True, method='hybr', tol=1e-13)
    if res.success and np.all(res.x >= -1e-12 * n_tot):
        C = np.maximum(res.x, 0.0)
    res_norm = float(np.max(np.abs(rhs_only(C))) / max(n_tot, 1e-12))

    # If still not converged to 1e-11, do deeper relaxation + Newton polish
    if res_norm > 1e-11:
        for step in range(2500):
            dC = rhs_only(C)
            if np.max(np.abs(dC)) < 1e-8 * n_tot:
                break
            max_rel = np.max(np.abs(dC) / np.maximum(C, 1e-15))
            dt_eff = min(0.025, 0.25 / max(max_rel, 1e-6))
            C = np.maximum(C + dt_eff * dC, 0.0)
            mcl = np.dot(ns, C)
            if mcl > 0.999 * n_tot:
                C *= (0.995 * n_tot / mcl)
        res2 = root(rhs_and_jac, C, jac=True, method='hybr', tol=1e-13)
        if res2.success and np.all(res2.x >= -1e-12 * n_tot):
            C = np.maximum(res2.x, 0.0)
        res_norm = float(np.max(np.abs(rhs_only(C))) / max(n_tot, 1e-12))

    # Observables & Exact Continuity-Flux Identity verification
    mass_cl = np.dot(ns, C)
    C1 = n_tot - mass_cl
    theta_cl = mass_cl / n_tot
    g_mono, g_bi_v, g_nuc, Psi = compute_spt(C, C1, ns, Rn, vi, vj, alpha_cl, use_spt)

    r_up = C1 * a0 * g_mono * sqrt_nm2
    r_dn = kF * sqrt_n
    C_mono = np.zeros(M)
    C_mono[0] = C[0]
    for k in range(1, M):
        C_mono[k] = C_mono[k - 1] * (r_up[k - 1] / r_dn[k])

    A_v = a_cl * g_bi_v * K_v
    if c_shat > 0:
        g_full = compute_g_full(C, C1, Rn, Psi, use_spt)
        coll_rate = a_cl * ((g_full * K_ball) @ C)
        F_eff_v = F_v + c_shat * coll_rate[vs] * w_shat
    else:
        F_eff_v = F_v
    R_v = A_v * C[vi] * C[vj] - F_eff_v * C[vs]

    # Exact Continuity-Flux Identity: J_m^mono + J_m^bi == 0
    J_mono = r_up[:-1] * C[:-1] - r_dn[1:] * C[1:]
    dC_bi = np.zeros(M)
    np.add.at(dC_bi, vs, 0.5 * R_v)
    np.add.at(dC_bi, vi, -R_v)
    J_bi = np.cumsum(dC_bi[::-1])[::-1][1:]
    id_err = float(np.max(np.abs(J_mono + J_bi)) / max(np.max(np.abs(r_up[:-1] * C[:-1])), 1e-30))

    # Verify explicit product formula C_true(N)/C_3 = (C_mono(N)/C_3) * prod_{m=3}^{N-1}(1 + J_m^bi / (C1 A_m C_m))
    # over all observable cluster sizes (C_N / C_3 >= 1e-4, avoiding underflow division in machine-zero tail)
    obs_idx = np.where((ns <= 60) & (C / C[0] >= 1e-4))[0]
    k_max = int(obs_idx[-1]) if len(obs_idx) > 1 else 1
    prod_factors = np.cumprod(1.0 + J_bi[:k_max] / (r_up[:k_max] * C[:k_max]))
    prod_check = (C_mono[1:k_max + 1] / C_mono[0]) * prod_factors
    prod_err = float(np.max(np.abs(prod_check - (C[1:k_max + 1] / C[0])) / (C[1:k_max + 1] / C[0])))

    kappa_15 = float((r_up[12] / np.sqrt(13.0)) / (r_dn[12] / np.sqrt(15.0)))
    kappa_30 = float((r_up[27] / np.sqrt(28.0)) / (r_dn[27] / np.sqrt(30.0)))

    rate_mono = float(np.sum(r_up[:-1] * C[:-1]) + np.sum(r_dn[1:] * C[1:]))
    rate_merge_1 = float(0.5 * np.sum(A_v * C[vi] * C[vj]))
    rate_frag_1  = float(0.5 * np.sum(F_eff_v * C[vs]))
    f_multi_ev   = (rate_merge_1 + rate_frag_1) / (rate_mono + rate_merge_1 + rate_frag_1)
    dM_v = np.minimum(ns[vi], ns[vj])
    mass_merge = float(0.5 * np.sum(dM_v * A_v * C[vi] * C[vj]))
    mass_frag  = float(0.5 * np.sum(dM_v * F_eff_v * C[vs]))
    f_multi_mass = (mass_merge + mass_frag) / (rate_mono + mass_merge + mass_frag)

    rel_true = C / C[0]
    rel_mono = C_mono / C_mono[0]
    obs_60 = (ns <= 60) & (rel_true >= 1e-3)
    lr60 = np.log(np.maximum(rel_true[obs_60], 1e-300) / np.maximum(rel_mono[obs_60], 1e-300))
    env60 = np.sqrt((0.02 * (ns[obs_60] - 3.0))**2 + 0.10**2)
    max_exceed = float(np.max(np.abs(lr60) / env60))

    obs_100 = (ns <= 100) & (rel_true >= 1e-3)
    lr100 = np.log(np.maximum(rel_true[obs_100], 1e-300) / np.maximum(rel_mono[obs_100], 1e-300))
    env100 = np.sqrt((0.02 * (ns[obs_100] - 3.0))**2 + 0.10**2)
    max_exceed_ext = float(np.max(np.abs(lr100) / env100))

    alias_info = {}
    if check_aliasing:
        Ma = min(M, 78)  # N=3..80
        Q_m = np.zeros((Ma, Ma))
        for k in range(Ma - 1):
            Q_m[k, k + 1] = r_up[k]
            Q_m[k + 1, k] = r_dn[k + 1]
        np.fill_diagonal(Q_m, -np.sum(Q_m, axis=1))
        P_m = expm(Q_m * TAU_S)

        Q_f = Q_m.copy()
        mask_m = (vi < Ma) & (vj <= vi) & (vs < Ma)
        w_m = np.where(vi[mask_m] == vj[mask_m], 0.5, 1.0)
        np.add.at(Q_f, (vi[mask_m], vs[mask_m]), w_m * A_v[mask_m] * C[vj[mask_m]])
        mask_f = (vs < Ma) & (vi >= vj)
        w_f = np.where(vi[mask_f] == vj[mask_f], 0.5, 1.0)
        np.add.at(Q_f, (vs[mask_f], vi[mask_f]), w_f * F_eff_v[mask_f])
        np.fill_diagonal(Q_f, 0.0)
        np.fill_diagonal(Q_f, -np.sum(Q_f, axis=1))
        P_f = expm(Q_f * TAU_S)
        w_c = C[:Ma] / np.sum(C[:Ma])

        def ev_fracs(Mat):
            f1 = f2 = f3 = 0.0
            for i in range(Ma):
                for j in range(Ma):
                    if i == j: continue
                    d = abs(j - i)
                    val = w_c[i] * Mat[i, j]
                    if d == 1: f1 += val
                    elif d == 2: f2 += val
                    else: f3 += val
            tot = f1 + f2 + f3
            return f1 / tot, f2 / tot, f3 / tot

        _, m2, m3 = ev_fracs(P_m)
        _, r2, r3 = ev_fracs(P_f)
        _, _, t3  = ev_fracs(Q_f)
        # Also check Ginot's aliased Fig. 2d protocol kappa_meas = (P(+1)+2P(+2)) / (P(-1)+2P(-2)) * sqrt(15/13) at N=15
        i15 = 12
        rp_al = P_f[i15, i15 + 1] + 2.0 * P_f[i15, i15 + 2]
        rm_al = P_f[i15, i15 - 1] + 2.0 * P_f[i15, i15 - 2]
        kap15_al = float((rp_al / rm_al) * np.sqrt(15.0 / 13.0))
        alias_info = {
            'mono_d2': m2, 'mono_d3p': m3, 'raw_d3p': r3, 'true_d3p': t3,
            'kap15_aliased': kap15_al, 'max_exit_tau60': float(np.max(-np.diag(Q_f[:58])) * TAU_S)
        }

    mean_Gamma = (rate_mono + rate_merge_1 + rate_frag_1) / np.sum(C)
    return {
        'Phi': Phi, 'Psi': Psi, 'theta_cl': theta_cl, 'C1': C1, 'n_cl': float(np.sum(C)),
        'kappa_15': kappa_15, 'kappa_30': kappa_30,
        'f_multi_ev': f_multi_ev, 'f_multi_mass': f_multi_mass,
        'max_exceed': max_exceed, 'max_exceed_ext': max_exceed_ext,
        'mean_N': float(np.dot(ns, C) / np.sum(C)),
        'tc_mean': float(1.0 / mean_Gamma),
        'tail_frac': float(np.sum(ns[-5:] * C[-5:]) / max(mass_cl, 1e-30)),
        'res_norm': res_norm, 'id_err': id_err, 'prod_err': prod_err,
        'C': C, 'C_mono': C_mono, 'alias': alias_info
    }

def interp_cross(phis, out_dict, key, thresh=1.0):
    for a, b in zip(phis[:-1], phis[1:]):
        va, vb = out_dict[a][key], out_dict[b][key]
        if va < thresh <= vb:
            return a + (b - a) * (thresh - va) / (vb - va)
    return np.nan if out_dict[phis[-1]][key] < thresh else phis[0]


# ==============================================================================
# SECTIONS 4-7 EXECUTION
# ==============================================================================

def verify_smoluchowski_suite():
    print("\n" + "=" * 78)
    print("SECTION 4: Physical Sticking Efficiencies & Full Binary Smoluchowski Suite (Nmax=200)")
    print("=" * 78)

    # Physical sticking/capture efficiencies s_1 and s_cl at Phi0=0.09
    pref_mono = 2.0 * (A_CL18 / np.sqrt(PHI_CL)) * V0
    pref_bi   = np.sqrt(np.pi / PHI_CL) * A_CL18 * V0
    print(f"  Bare 2D ballistic prefactors (a={A_CL18:.2f} um, v0={V0:.1f} um/s): mono={pref_mono:.2f}, bi={pref_bi:.2f} um^2/s")
    for th0 in [0.45, 0.55, 0.65, 0.72]:
        p = build_model('M3_SPT_active_frac', theta_cl0=th0, alpha_cl=1.76, Nmax=150)
        s1_fig2d = p['a0'] / pref_mono
        s1_true  = 0.68 * s1_fig2d  # accounting for Ginot's 2*P(+2) doublet inclusion
        s_cl     = p['a_cl'] / pref_bi
        print(f"    theta_cl0={th0:.2f}: s1(Fig2d)={s1_fig2d:.2f}, s1(true |dN|=1)={s1_true:.2f}, s_cl={s_cl:.2f}, eta=s_cl/s1(true)={s_cl/s1_true:.2f}")

    # Full 6-model sweep
    Nmax = 200
    Phis = [0.05, 0.07, 0.09, 0.11, 0.13, 0.15, 0.17, 0.20, 0.23, 0.26, 0.30]
    model_specs = [
        ("M0_dilute_DB",        dict(lam_act=0.0,  shat_frac=0.0,  beta_arr=2.0)),
        ("M1_SPT_DB",           dict(lam_act=0.0,  shat_frac=0.0,  beta_arr=2.0)),
        ("M2_dilute_nonDB",     dict(lam_act=0.25, shat_frac=0.0,  beta_arr=2.0)),
        ("M3_SPT_active_frac",  dict(lam_act=0.25, shat_frac=0.0,  beta_arr=2.0)),
        ("M4_SPT_coll_shatter", dict(lam_act=0.0,  shat_frac=0.35, beta_arr=2.0)),
        ("M5_SPT_size_arrest",  dict(lam_act=0.12, shat_frac=0.0,  beta_arr=2.0)),
    ]
    all_out = {}
    for mname, kw in model_specs:
        p = build_model(mname, theta_cl0=0.65, alpha_cl=1.76, Nmax=Nmax, **kw)
        print(f"\n  --- {mname} (theta_cl0=0.65, alpha_cl=1.76, {kw}) ---")
        print("   Phi |  Psi  | th_cl | kap15  | f_ev  | f_mass| <N>  | t_c(s)| exc60| exc100| tail | res_n | id_err | prod_e")
        C_prev = None
        out_m = {}
        for Phi in Phis:
            do_al = Phi in (0.09, 0.15, 0.23, 0.30)
            o = solve_smol(Phi, p, C_init=C_prev, Nmax=Nmax, check_aliasing=do_al)
            C_prev = o['C']
            out_m[Phi] = o
            print(f"  {Phi:4.2f} | {o['Psi']:5.3f} | {o['theta_cl']:5.3f} | {o['kappa_15']:6.4f} | {o['f_multi_ev']*100:4.1f}% | {o['f_multi_mass']*100:4.1f}% | {o['mean_N']:4.1f} | {o['tc_mean']:5.2f} | {o['max_exceed']:4.2f} | {o['max_exceed_ext']:5.2f} | {o['tail_frac']:.3f}| {o['res_norm']:.0e} | {o['id_err']:.0e}  | {o['prod_err']:.0e}")
            assert o['res_norm'] < 1e-11, f"Residual too large in {mname} @ {Phi}: {o['res_norm']}"
            assert o['id_err']   < 1e-12, f"Identity error in {mname} @ {Phi}: {o['id_err']}"
            assert o['prod_err'] < 1e-11, f"Product error in {mname} @ {Phi}: {o['prod_err']}"
        all_out[mname] = out_m
        # Theorem 1 check for M0
        if mname == "M0_dilute_DB":
            assert all(out_m[x]['max_exceed'] < 1e-10 for x in Phis)
        # Summary thresholds above 0.09
        phis_hi = [x for x in Phis if x >= 0.09]
        pe60  = interp_cross(phis_hi, out_m, 'max_exceed', 1.0)
        pe100 = interp_cross(phis_hi, out_m, 'max_exceed_ext', 1.0)
        psup  = interp_cross(phis_hi, out_m, 'kappa_15', 1.0)
        print(f"    => Breakdown thresholds: Phi*_env60 = {pe60:.3f}, Phi*_env100 = {pe100:.3f}, Phi*_sup(kap15=1) = {psup:.3f}")

    # Nmax=200 vs 320 convergence check for M3 and M5 (proving supercritical kappa>1 is cutoff-independent!)
    print("\n  --- Finite-Nmax Convergence Verification (Nmax=200 vs Nmax=320) ---")
    for mname, kw in [("M3_SPT_active_frac", dict(lam_act=0.25)), ("M5_SPT_size_arrest", dict(lam_act=0.12, beta_arr=2.0))]:
        p320 = build_model(mname, theta_cl0=0.65, alpha_cl=1.76, Nmax=320, **kw)
        C_prev = None
        for Phi in [0.09, 0.13, 0.17, 0.23]:
            o320 = solve_smol(Phi, p320, C_init=C_prev, Nmax=320)
            C_prev = o320['C']
            o200 = all_out[mname][Phi]
            print(f"    {mname:19s} Phi={Phi:4.2f}: kap15(200/320)={o200['kappa_15']:.4f}/{o320['kappa_15']:.4f}, f_ev={o200['f_multi_ev']*100:.1f}%/{o320['f_multi_ev']*100:.1f}%, tail320={o320['tail_frac']:.4f}, C_mono/C_3(N=250)={o320['C_mono'][247]/o320['C_mono'][0]:.4f} vs C_true/C_3={o320['C'][247]/o320['C'][0]:.4f}")
            if Phi <= 0.17:
                assert abs(o200['kappa_15'] - o320['kappa_15']) < 0.002 and o320['tail_frac'] < 0.001

    return all_out

def verify_aliasing_scaling_and_upper_bound(all_out):
    print("\n" + "=" * 78)
    print("SECTION 5: Finite-tau_s Aliasing Growth & Analytical Strict-Size-Arrest Upper Bound")
    print("=" * 78)
    for mname in ["M3_SPT_active_frac", "M4_SPT_coll_shatter", "M5_SPT_size_arrest"]:
        print(f"  Aliasing evolution in {mname} (tau_s = 0.05 s):")
        for Phi in [0.09, 0.15, 0.23, 0.30]:
            o = all_out[mname][Phi]
            al = o['alias']
            print(f"    Phi={Phi:4.2f}: true_Q_3+={al['true_d3p']*100:5.2f}%, raw_P_3+={al['raw_d3p']*100:5.2f}% (excess={100*(al['raw_d3p']-al['true_d3p']):+5.2f} pp), mono_d2={al['mono_d2']*100:4.2f}%, mono_d3+={al['mono_d3p']*100:4.2f}%, kap15(true/aliased)={o['kappa_15']:.4f}/{al['kap15_aliased']:.4f}")

    # Analytical strict-size-arrest upper bound (N_arr = 7.2 fixed at Phi0=0.09)
    print("\n  Analytical Strict-Size-Arrest Upper Bound (constant <N>=N_arr, SPT crowding + vapor saturation):")
    alpha_cl = 1.76
    for N_arr in [7.2, 10.0]:
        R_arr = A_COL * np.sqrt(alpha_cl * N_arr)
        def spt_r(Phi_in, th_cl):
            Psi = alpha_cl * Phi_in * th_cl + Phi_in * (1.0 - th_cl)
            inv1 = 1.0 / (1.0 - min(Psi, 0.85))
            n_tot = Phi_in / (np.pi * A_COL**2)
            n_cl = n_tot * th_cl / N_arr
            C1 = n_tot * (1.0 - th_cl)
            zeta1 = R_arr * n_cl + A_COL * C1
            perim = np.pi * zeta1 * inv1**2
            gm = inv1 + (R_arr * A_COL / (R_arr + A_COL)) * perim
            gb = inv1 + (0.5 * R_arr) * perim
            return gm, gb, Psi
        gm0, gb0, _ = spt_r(0.09, 0.65)
        Phi1_0 = 0.09 * 0.35
        rho0 = 0.1078 / (1.0 - 0.1078)
        items = []
        for Phi in [0.09, 0.13, 0.17, 0.20, 0.25, 0.30]:
            th = 0.65
            for _ in range(30):
                gm, gb, _ = spt_r(Phi, th)
                Phi1 = min(Phi * 0.99, Phi1_0 * (gm0 / gm) * (1.04 if Phi > 0.09 else 1.0))
                th = max(0.01, 1.0 - Phi1 / Phi)
            gm, gb, _ = spt_r(Phi, th)
            rho = rho0 * ((gb / gm) / (gb0 / gm0)) * ((Phi * th / N_arr) / (0.09 * 0.65 / 7.2)) * (Phi1_0 / (Phi * (1.0 - th))) * np.sqrt(7.2 / N_arr)
            f_ev = rho / (1.0 + rho)
            rho_m = rho * (0.45 * N_arr)
            f_ms = rho_m / (1.0 + rho_m)
            items.append(f"Phi={Phi:.2f}: f_ev={100*f_ev:4.1f}% (f_mass={100*f_ms:4.1f}%)")
        print(f"    N_arr={N_arr:4.1f}: " + " | ".join(items))

def verify_sensitivity_sweep():
    print("\n" + "=" * 78)
    print("SECTION 6: 16-Case Parameter Sensitivity Sweep for Breakdown Bounds Phi*")
    print("=" * 78)
    cases = [
        ("M3 baseline (th=0.65, a=1.76, l=0.25)", "M3_SPT_active_frac",  0.65, 1.76, 0.25, 2.0, 0.00),
        ("M3 th0=0.45",                           "M3_SPT_active_frac",  0.45, 1.76, 0.25, 2.0, 0.00),
        ("M3 th0=0.55",                           "M3_SPT_active_frac",  0.55, 1.76, 0.25, 2.0, 0.00),
        ("M3 th0=0.72",                           "M3_SPT_active_frac",  0.72, 1.76, 0.25, 2.0, 0.00),
        ("M3 alpha=1.64 (a_eff=1.34 um)",         "M3_SPT_active_frac",  0.65, 1.64, 0.25, 2.0, 0.00),
        ("M3 alpha=2.33 (a_cl=1.60 um)",          "M3_SPT_active_frac",  0.65, 2.33, 0.25, 2.0, 0.00),
        ("M3 lam_act=0.15",                       "M3_SPT_active_frac",  0.65, 1.76, 0.15, 2.0, 0.00),
        ("M3 lam_act=0.35",                       "M3_SPT_active_frac",  0.65, 1.76, 0.35, 2.0, 0.00),
        ("M2 dilute (no SPT, lam=0.25)",          "M2_dilute_nonDB",     0.65, 1.76, 0.25, 2.0, 0.00),
        ("M4 shat=0.25 (th=0.65, a=1.76)",        "M4_SPT_coll_shatter", 0.65, 1.76, 0.00, 2.0, 0.25),
        ("M4 shat=0.35 (th=0.65, a=1.76)",        "M4_SPT_coll_shatter", 0.65, 1.76, 0.00, 2.0, 0.35),
        ("M4 shat=0.50 (th=0.65, a=1.76)",        "M4_SPT_coll_shatter", 0.65, 1.76, 0.00, 2.0, 0.50),
        ("M5 arrest (lam=0.12, beta=2.0)",        "M5_SPT_size_arrest",  0.65, 1.76, 0.12, 2.0, 0.00),
        ("M5 arrest (lam=0.12, b=2.0, th=0.55)",  "M5_SPT_size_arrest",  0.55, 1.76, 0.12, 2.0, 0.00),
        ("M5 arrest (lam=0.12, b=2.0, a=2.33)",   "M5_SPT_size_arrest",  0.65, 2.33, 0.12, 2.0, 0.00),
        ("M5 strong (lam=0.10, beta=2.5)",        "M5_SPT_size_arrest",  0.65, 1.76, 0.10, 2.5, 0.00),
    ]
    phis = [0.09, 0.11, 0.13, 0.15, 0.17, 0.20, 0.23, 0.26]
    print("  Case                                  | exc(0.09) | Phi*_env60 | Phi*_env100 | Phi*_sup | f_ev(0.20) | f_mass(0.20)")
    sup_vals = []
    for lbl, mn, th, acl, lm, bt, sh in cases:
        p = build_model(mn, theta_cl0=th, alpha_cl=acl, lam_act=lm, beta_arr=bt, shat_frac=sh, Nmax=160)
        C_prev = None
        out = {}
        for Phi in phis:
            o = solve_smol(Phi, p, C_init=C_prev, Nmax=160)
            C_prev = o['C']
            out[Phi] = o
        pe60  = interp_cross(phis, out, 'max_exceed', 1.0)
        pe100 = interp_cross(phis, out, 'max_exceed_ext', 1.0)
        psup  = interp_cross(phis, out, 'kappa_15', 1.0)
        sup_vals.append(psup)
        print(f"  {lbl:37s} |   {out[0.09]['max_exceed']:4.2f}    |    {pe60:5.3f}   |    {pe100:5.3f}    |  {psup:5.3f}   |   {out[0.20]['f_multi_ev']*100:4.1f}%    |    {out[0.20]['f_multi_mass']*100:4.1f}%")
    print(f"  => Across all 16 non-DB sensitivity cases: Phi*_sup in [{min(sup_vals):.3f}, {max(sup_vals):.3f}] (median {np.median(sup_vals):.3f})")
    assert 0.115 < min(sup_vals) and max(sup_vals) < 0.155

def verify_geometric_crowding_and_phase_comparison(all_out):
    print("\n" + "=" * 78)
    print("SECTION 7: Geometric Persistent-Triangle Crowding & Phase-Boundary Comparison")
    print("=" * 78)
    ns = np.arange(3, 201, dtype=float)
    Rn_18 = A_CL18 * np.sqrt(ns / PHI_CL)
    Rn_15 = A_EOS  * np.sqrt(ns / PHI_CL)
    for mname in ["M3_SPT_active_frac", "M5_SPT_size_arrest"]:
        print(f"  Geometric crowding diagnostics ({mname}):")
        for Phi in [0.05, 0.09, 0.13, 0.17, 0.20, 0.26, 0.30]:
            o = all_out[mname][Phi]
            C = o['C']
            n_cl = o['n_cl']
            mean_R18 = float(np.dot(Rn_18, C) / n_cl)
            mean_R15 = float(np.dot(Rn_15, C) / n_cl)
            L_cc = 1.0 / np.sqrt(n_cl)
            gap_18 = L_cc - 2.0 * mean_R18
            gap_15 = L_cc - 2.0 * mean_R15
            Psi_18 = (A_CL18**2 / (A_COL**2 * PHI_CL)) * (Phi * o['theta_cl']) + Phi * (1.0 - o['theta_cl'])
            v_cl_tp = 0.5 * np.sqrt(np.pi) * V0 * float(np.dot(ns**(-0.5), C) / n_cl) * TAU_P
            print(f"    Phi={Phi:4.2f}: Psi(1.39)={o['Psi']:.3f}, Psi(1.60)={Psi_18:.3f}, L_cc={L_cc:4.1f} um, gap18={gap_18:4.1f} um, gap15={gap_15:4.1f} um, v_cl*tau_p={v_cl_tp:.2f} um")
    # Halo percolation check: Delaunay edge cutoff d_cut = 3.4 um => halo radius 1.7 um => Psi_halo = (1.7/1.1)^2 * Phi = 2.388*Phi
    phi_halo_perc = 0.676 / ((0.5 * D_CUT / A_COL)**2)
    print(f"  2D continuum disk-halo percolation (r_halo=d_cut/2=1.7 um, eta_c=0.676): Phi_perc,geom = {phi_halo_perc:.3f}")
    print("  Phase-boundary summary:")
    print("    Dynamic-clustering onset Phi_on : 0.03-0.05 (Theurkauff 2012: 0.03; Ginot 2015: ~0.05; Raman 2026: 0.025-0.04; Fadda 2023: 0.05-0.10)")
    print("    Monomer-ME breakdown Phi*_sup   : 0.12-0.15 (supercritical kappa_eff=1 across all 16 non-DB models; Phi*_env ~ 0.12-0.19)")
    print("    Phoretic CMIPS onset (Fadda 23) : 0.13-0.22 (at Pe=21-30; comparable to or slightly above Phi*)")
    print("    Au-Pt dense/solid arrest Phi_end: 0.35-0.50 (Theurkauff 2012: 0.50; Ginot 2015 PRX: nominal Phi_max=0.47, EOS min Z at 0.20-0.28)")

def main():
    t0 = time.time()
    verify_ginot_baseline()
    Q_A = verify_aliasing_and_deconvolution()
    verify_ballistic_kernel(Q_A)
    all_out = verify_smoluchowski_suite()
    verify_aliasing_scaling_and_upper_bound(all_out)
    verify_sensitivity_sweep()
    verify_geometric_crowding_and_phase_comparison(all_out)
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED (runtime: {time.time() - t0:.2f} s)")
    print("=" * 78)

if __name__ == '__main__':
    main()
