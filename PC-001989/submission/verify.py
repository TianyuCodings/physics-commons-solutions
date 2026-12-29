#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-001989:
Standard Model Yukawa Couplings of the 125 GeV Higgs Boson to First- and
Second-Generation Quarks and Electrons (kappa_u, kappa_d, kappa_s, kappa_c, kappa_e).

Requirements: Python 3 stdlib + numpy + scipy only. Zero network or external file I/O.
All experimental inputs, correlation matrices, off-shell profile likelihood grids,
and 6-category binned H->e+e- spectra are embedded verbatim from published LHC papers
and their official HEPData records (cited inline).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import time
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.interpolate import interp1d, CubicSpline
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import minimize, minimize_scalar, brentq
from scipy.stats import norm, chi2 as chi2_dist

T_START = time.time()

# =============================================================================
# SECTION 1: EMBEDDED PUBLISHED EXPERIMENTAL DATA (VERBATIM FROM PAPERS/HEPDATA)
# =============================================================================
# 1A. CMS Final Run 2 Single-Higgs Combination (arXiv:2602.18611, 13 TeV, 138 fb^-1,
#     m_H = 125.38 GeV, |y_H| < 2.5): HEPData 168509 Tables 7 & 8 (SM-norm-theory-FREE).
#     Order (13): ggH*BZZ, VBF*BZZ, V(qq)H*BZZ, W(lv)H*BZZ, Z(ll,vv)H*BZZ, ttH*BZZ, tH*BZZ,
#                 Bbb/BZZ, BWW/BZZ, Btautau/BZZ, Bgamgam/BZZ, BZgam/BZZ, Bmumu/BZZ.
# 1B. ATLAS NSBI Off-Shell H*->ZZ (arXiv:2412.01548, 13 TeV, 140 fb^-1): HEPData 156805 Table 2.
# 1C. CMS Off-Shell H*->ZZ+WW (arXiv:2607.23352, 13 TeV, 138 fb^-1): HEPData 181167 Table 35.
# 1D. CMS H->e+e- 6-category binned m_ee spectra (arXiv:2208.00265, 13 TeV, 138 fb^-1,
#     m_H = 125.38 GeV): HEPData 131539 Tables 1-6 (40 1-GeV bins, 110.5..149.5 GeV).

CMS_S0_OBS = [1.018, 0.939, 0.697, 1.857, 1.883, 0.949, 5.443, 0.663, 0.949, 0.797, 1.02, 2.414, 1.19]
CMS_S0_EUP = [0.099, 0.177, 0.736, 0.423, 0.468, 0.224, 2.645, 0.169, 0.121, 0.135, 0.12, 1.116, 0.454]
CMS_S0_EDN = [0.092, 0.155, 0.747, 0.36, 0.395, 0.201, 2.422, 0.14, 0.107, 0.121, 0.108, 0.866, 0.401]
CMS_S0_CORR = [
    [1.0, 0.387, -0.11, 0.405, 0.368, 0.367, 0.176, -0.374, -0.721, -0.471, -0.73, -0.214, -0.212],
    [0.387, 1.0, 0.1, 0.329, 0.301, 0.306, 0.099, -0.302, -0.486, -0.613, -0.498, -0.186, -0.228],
    [-0.11, 0.1, 1.0, 0.051, 0.041, 0.053, -0.066, -0.044, 0.015, -0.114, -0.086, 0.009, -0.033],
    [0.405, 0.329, 0.051, 1.0, 0.408, 0.359, 0.008, -0.562, -0.399, -0.402, -0.457, -0.101, -0.117],
    [0.368, 0.301, 0.041, 0.408, 1.0, 0.376, 0.018, -0.699, -0.364, -0.381, -0.396, -0.093, -0.089],
    [0.367, 0.306, 0.053, 0.359, 0.376, 1.0, -0.252, -0.474, -0.383, -0.38, -0.397, -0.093, -0.11],
    [0.176, 0.099, -0.066, 0.008, 0.018, -0.252, 1.0, 0.015, -0.138, -0.088, -0.244, -0.044, -0.042],
    [-0.374, -0.302, -0.044, -0.562, -0.699, -0.474, 0.015, 1.0, 0.373, 0.383, 0.411, 0.094, 0.101],
    [-0.721, -0.486, 0.015, -0.399, -0.364, -0.383, -0.138, 0.373, 1.0, 0.477, 0.629, 0.185, 0.199],
    [-0.471, -0.613, -0.114, -0.402, -0.381, -0.38, -0.088, 0.383, 0.477, 1.0, 0.521, 0.155, 0.184],
    [-0.73, -0.498, -0.086, -0.457, -0.396, -0.397, -0.244, 0.411, 0.629, 0.521, 1.0, 0.187, 0.206],
    [-0.214, -0.186, 0.009, -0.101, -0.093, -0.093, -0.044, 0.094, 0.185, 0.155, 0.187, 1.0, 0.055],
    [-0.212, -0.228, -0.033, -0.117, -0.089, -0.11, -0.042, 0.101, 0.199, 0.184, 0.206, 0.055, 1.0],
]
ATLAS_OFF_MU = [0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0, 1.05, 1.1, 1.15, 1.2, 1.25, 1.3, 1.35, 1.4, 1.45, 1.5, 1.55, 1.6, 1.65, 1.7, 1.75, 1.8, 1.85, 1.9, 1.95, 2.0, 2.05, 2.1, 2.15, 2.2, 2.25, 2.3, 2.35, 2.4, 2.45, 2.5, 2.55, 2.6, 2.65, 2.7, 2.75, 2.8, 2.85, 2.9, 2.95, 3.0]
ATLAS_OFF_OBS = [14.498, 8.201, 6.317, 5.101, 4.207, 3.507, 2.937, 2.46, 2.054, 1.704, 1.401, 1.138, 0.908, 0.71, 0.539, 0.394, 0.273, 0.175, 0.1, 0.046, 0.013, 0.0, 0.007, 0.034, 0.08, 0.145, 0.228, 0.33, 0.45, 0.587, 0.742, 0.913, 1.101, 1.306, 1.526, 1.762, 2.014, 2.28, 2.561, 2.857, 3.167, 3.491, 3.829, 4.181, 4.545, 4.924, 5.315, 5.719, 6.135, 6.565, 7.006, 7.46, 7.926, 8.405, 8.895, 9.396, 9.909, 10.434, 10.97, 11.516, 12.073]
ATLAS_OFF_EXP = [7.561, 3.184, 2.06, 1.526, 1.12, 0.833, 0.654, 0.536, 0.441, 0.352, 0.275, 0.214, 0.172, 0.142, 0.115, 0.087, 0.057, 0.029, 0.008, -0.002, -0.002, 0.006, 0.018, 0.033, 0.053, 0.082, 0.125, 0.184, 0.258, 0.343, 0.437, 0.539, 0.652, 0.782, 0.933, 1.101, 1.278, 1.461, 1.655, 1.875, 2.121, 2.357, 2.618, 2.895, 3.186, 3.492, 3.814, 4.15, 4.502, 4.868, 5.25, 5.646, 6.058, 6.484, 6.926, 7.382, 7.854, 8.341, 8.842, 9.359, 9.891]
CMS_OFF_MU = [0.0, 0.04, 0.08, 0.12, 0.16, 0.2, 0.24, 0.28, 0.32, 0.36, 0.4, 0.44, 0.48, 0.52, 0.56, 0.6, 0.64, 0.68, 0.72, 0.76, 0.8, 0.84, 0.88, 0.92, 0.96, 1.0, 1.04, 1.08, 1.12, 1.16, 1.2, 1.24, 1.28, 1.32, 1.36, 1.4, 1.44, 1.48, 1.52, 1.56, 1.6, 1.64, 1.68, 1.72, 1.76, 1.8, 1.84, 1.88, 1.92, 1.96, 2.0, 2.04, 2.08, 2.12, 2.16, 2.2, 2.24, 2.28, 2.32, 2.36, 2.4, 2.44, 2.48, 2.52, 2.56, 2.6, 2.64, 2.68, 2.72, 2.76, 2.8, 2.84, 2.88, 2.92, 2.96, 3.0, 3.04, 3.08, 3.12, 3.16, 3.2, 3.24, 3.28, 3.32, 3.36, 3.4, 3.44, 3.48, 3.52, 3.56, 3.6, 3.64, 3.68, 3.72, 3.76, 3.8, 3.84, 3.88, 3.92, 3.96, 4.0]
CMS_OFF_OBS = [26.217, 16.369, 13.208, 11.092, 9.4966, 8.2228, 7.1692, 6.2774, 5.51, 4.8413, 4.2533, 3.7329, 3.2691, 2.8549, 2.4832, 2.1495, 1.8498, 1.5808, 1.3396, 1.1239, 0.93161, 0.76104, 0.6107, 0.47896, 0.3647, 0.26656, 0.18421, 0.11729, 0.06557, 0.02888, 0.00718, 0.0, 0.00703, 0.02828, 0.06336, 0.11209, 0.17398, 0.24918, 0.33722, 0.43814, 0.55167, 0.67766, 0.81578, 0.96619, 1.1286, 1.3029, 1.4887, 1.6863, 1.8953, 2.1157, 2.3473, 2.5898, 2.8434, 3.105, 3.3799, 3.6654, 3.9614, 4.2678, 4.5844, 4.9108, 5.2476, 5.5942, 5.9506, 6.3166, 6.6923, 7.0774, 7.4718, 7.8755, 8.2883, 8.7099, 9.1406, 9.5802, 10.029, 10.486, 10.951, 11.425, 11.907, 12.398, 12.896, 13.403, 13.918, 14.44, 14.971, 15.509, 16.055, 16.608, 17.168, 17.737, 18.312, 18.895, 19.485, 20.082, 20.685, 21.296, 21.914, 22.538, 23.169, 23.806, 24.45, 25.1, 25.756]
CMS_OFF_EXP = [8.1378, 3.5384, 2.3809, 1.7198, 1.2899, 0.99286, 0.778, 0.61911, 0.49911, 0.40696, 0.33467, 0.27707, 0.23033, 0.19169, 0.15913, 0.13132, 0.10719, 0.08583, 0.06697, 0.05037, 0.03611, 0.02378, 0.01378, 0.00633, 0.00165, 2e-05, 0.00191, 0.00749, 0.0173, 0.03155, 0.0509, 0.07551, 0.10596, 0.14256, 0.1855, 0.23545, 0.29262, 0.35734, 0.42992, 0.51067, 0.59985, 0.69754, 0.80435, 0.92035, 1.0457, 1.1807, 1.3255, 1.4802, 1.6448, 1.8199, 2.0052, 2.2011, 2.4076, 2.6247, 2.8526, 3.091, 3.3406, 3.601, 3.8725, 4.1549, 4.4481, 4.7525, 5.068, 5.3943, 5.7318, 6.0803, 6.4394, 6.8098, 7.1911, 7.5832, 7.9862, 8.4001, 8.8247, 9.2599, 9.7058, 10.162, 10.629, 11.107, 11.594, 12.093, 12.601, 13.12, 13.648, 14.187, 14.735, 15.294, 15.862, 16.44, 17.027, 17.624, 18.23, 18.846, 19.471, 20.105, 20.748, 21.401, 22.062, 22.732, 23.41, 24.098, 24.793]
CMS_EE_BINNED = [
    ([347, 275, 258, 232, 224, 203, 229, 196, 202, 141, 155, 155, 131, 115, 124, 125, 144, 106, 118, 93, 112, 103, 89, 81, 87, 74, 78, 70, 68, 81, 56, 63, 49, 66, 53, 56, 56, 50, 41, 46],
     [326.46, 293.65, 266.93, 244.89, 226.45, 210.81, 197.36, 185.62, 175.24, 165.95, 157.54, 149.86, 142.78, 136.2, 130.06, 124.3, 118.87, 113.73, 108.86, 104.23, 99.817, 95.613, 91.6, 87.767, 84.101, 80.595, 77.24, 74.027, 70.951, 68.005, 65.183, 62.478, 59.887, 57.404, 55.025, 52.744, 50.558, 48.463, 46.455, 44.531],
     [6.8118e-07, 8.5147e-07, 1.0295e-06, 1.2346e-06, 1.4436e-06, 1.6681e-06, 1.9352e-06, 2.3416e-06, 3.1195e-06, 4.7837e-06, 8.1393e-06, 1.4444e-05, 2.8161e-05, 6.0946e-05, 0.00010754, 0.0001168, 7.117e-05, 2.6479e-05, 8.4025e-06, 3.1698e-06, 1.3411e-06, 5.8829e-07, 2.7286e-07, 1.3546e-07, 7.3536e-08, 4.0639e-08, 2.3222e-08, 1.5481e-08, 9.6758e-09, 5.8055e-09, 3.8703e-09, 2.9028e-09, 2.9028e-09, 1.9352e-09, 9.6758e-10, 9.6758e-10, -0.0, -0.0, -0.0, -0.0]),
    ([3290, 2866, 2719, 2475, 2401, 2167, 1961, 1943, 1783, 1624, 1571, 1380, 1399, 1231, 1214, 1096, 1124, 1055, 1031, 998, 938, 895, 918, 839, 799, 801, 672, 722, 670, 645, 663, 639, 601, 531, 551, 565, 490, 507, 456, 475],
     [3210.2, 2959.3, 2730.9, 2523.2, 2334.9, 2164.4, 2010.3, 1871.3, 1746.1, 1633.4, 1532.2, 1441.3, 1359.7, 1286.3, 1220.3, 1160.7, 1106.9, 1058.0, 1013.3, 972.25, 934.25, 898.79, 865.41, 833.75, 803.45, 774.25, 745.94, 718.37, 691.45, 665.14, 639.46, 614.52, 590.45, 567.45, 545.8, 525.82, 507.89, 492.46, 480.02, 471.15],
     [3.0343e-06, 3.7774e-06, 4.5825e-06, 5.4494e-06, 6.5022e-06, 7.6168e-06, 9.103e-06, 1.1301e-05, 1.5265e-05, 2.3253e-05, 3.9477e-05, 7.0223e-05, 0.00012828, 0.0002382, 0.00037576, 0.00039521, 0.00025284, 0.00010905, 4.0871e-05, 1.5992e-05, 6.5796e-06, 2.8795e-06, 1.4088e-06, 7.7407e-07, 4.6444e-07, 2.9415e-07, 1.8578e-07, 1.2385e-07, 9.2888e-08, 6.1925e-08, 4.6444e-08, 3.0963e-08, 3.0963e-08, 1.5481e-08, -0.0, -0.0, 7.7407e-09, 7.7407e-09, -0.0, 7.7407e-09]),
    ([11929, 11183, 9942, 9369, 8371, 7978, 7226, 6880, 6453, 6040, 5794, 5397, 5058, 4931, 4586, 4464, 4141, 3894, 3685, 3681, 3430, 3213, 3116, 3074, 2919, 2733, 2671, 2585, 2434, 2320, 2352, 2240, 2056, 2154, 2058, 1879, 1866, 1833, 1780, 1717],
     [11995.0, 10946.0, 10038.0, 9245.0, 8549.1, 7934.2, 7387.9, 6900.0, 6462.3, 6067.7, 5710.6, 5386.1, 5090.3, 4819.6, 4571.3, 4342.7, 4131.7, 3936.4, 3755.3, 3586.9, 3430.0, 3283.5, 3146.4, 3017.9, 2897.3, 2783.9, 2677.1, 2576.3, 2481.1, 2391.1, 2305.8, 2225.0, 2148.2, 2075.2, 2005.8, 1939.7, 1876.7, 1816.6, 1759.2, 1704.3],
     [8.1742e-06, 9.6604e-06, 1.1147e-05, 1.288e-05, 1.4614e-05, 1.7091e-05, 2.1055e-05, 2.8238e-05, 4.1985e-05, 6.6012e-05, 0.00010379, 0.00016435, 0.00027693, 0.00047175, 0.00067102, 0.00068328, 0.00047571, 0.00023922, 0.00010199, 4.4215e-05, 2.0064e-05, 9.103e-06, 4.0871e-06, 1.9197e-06, 1.0527e-06, 6.1925e-07, 4.3348e-07, 2.477e-07, 1.2385e-07, 1.2385e-07, 6.1925e-08, -0.0, -0.0, 6.1925e-08, -0.0, -0.0, -0.0, -0.0, 3.0963e-08, -0.0]),
    ([41304, 37494, 34279, 31627, 29623, 27254, 25584, 23806, 22293, 21026, 19566, 18806, 17672, 16653, 15751, 15148, 14480, 13802, 13191, 12384, 12117, 11502, 10804, 10380, 10064, 9716, 9352, 8870, 8565, 8512, 8168, 7763, 7517, 7337, 6942, 6890, 6487, 6314, 6121, 5882],
     [41061.0, 37523.0, 34454.0, 31773.0, 29415.0, 27329.0, 25474.0, 23815.0, 22325.0, 20981.0, 19763.0, 18656.0, 17645.0, 16720.0, 15870.0, 15087.0, 14364.0, 13694.0, 13072.0, 12493.0, 11953.0, 11448.0, 10975.0, 10531.0, 10114.0, 9721.1, 9350.4, 9000.1, 8668.6, 8354.5, 8056.3, 7773.0, 7503.4, 7246.6, 7001.6, 6767.8, 6544.2, 6330.3, 6125.4, 5929.0],
     [1.6844e-05, 1.8825e-05, 2.1798e-05, 2.4275e-05, 2.8238e-05, 3.4183e-05, 4.6072e-05, 6.7375e-05, 0.00010304, 0.00016002, 0.00024423, 0.00036908, 0.00055237, 0.00078274, 0.00096604, 0.00096455, 0.00075623, 0.00047608, 0.00025761, 0.00013004, 6.3659e-05, 3.0467e-05, 1.3871e-05, 6.1925e-06, 2.9724e-06, 1.2385e-06, 4.954e-07, 2.477e-07, -0.0, 2.477e-07, 1.2385e-07, 1.2385e-07, -0.0, 1.2385e-07, 1.2385e-07, -0.0, 1.2385e-07, -0.0, -0.0, -0.0]),
    ([32, 28, 23, 26, 23, 20, 16, 17, 22, 17, 19, 17, 17, 12, 8, 12, 11, 14, 8, 8, 16, 13, 6, 13, 11, 8, 12, 8, 12, 4, 9, 11, 7, 11, 8, 7, 6, 2, 6, 10],
     [30.455, 28.071, 25.998, 24.184, 22.585, 21.17, 19.91, 18.783, 17.771, 16.859, 16.033, 15.283, 14.599, 13.975, 13.403, 12.877, 12.393, 11.946, 11.533, 11.15, 10.794, 10.463, 10.155, 9.867, 9.598, 9.347, 9.111, 8.89, 8.682, 8.487, 8.303, 8.13, 7.967, 7.813, 7.668, 7.53, 7.4, 7.277, 7.161, 7.051],
     [3.4059e-07, 4.2429e-07, 5.2733e-07, 6.5457e-07, 8.1325e-07, 1.0155e-06, 1.2903e-06, 1.7059e-06, 2.4083e-06, 3.6575e-06, 5.8258e-06, 9.4855e-06, 1.6158e-05, 2.8468e-05, 4.3182e-05, 4.5599e-05, 3.061e-05, 1.4441e-05, 6.0967e-06, 2.6512e-06, 1.1628e-06, 5.0605e-07, 2.2908e-07, 1.1466e-07, 6.4828e-08, 4.0397e-08, 2.6609e-08, 1.79e-08, 1.2337e-08, 8.4664e-09, 5.5636e-09, 3.8703e-09, 2.5399e-09, 1.6933e-09, 1.0885e-09, 6.0474e-10, 4.8379e-10, 3.6284e-10, 2.419e-10, 1.2095e-10]),
    ([69, 70, 62, 62, 66, 51, 57, 69, 44, 44, 55, 49, 45, 42, 52, 39, 38, 45, 34, 29, 20, 30, 34, 35, 31, 21, 38, 32, 25, 23, 30, 17, 23, 21, 16, 21, 17, 17, 23, 9],
     [70.741, 68.176, 65.704, 63.321, 61.025, 58.812, 56.679, 54.624, 52.643, 50.734, 48.895, 47.122, 45.413, 43.766, 42.179, 40.65, 39.176, 37.755, 36.386, 35.066, 33.795, 32.569, 31.388, 30.25, 29.153, 28.096, 27.077, 26.095, 25.149, 24.237, 23.358, 22.511, 21.695, 20.908, 20.15, 19.419, 18.715, 18.036, 17.382, 16.752],
     [3.8123e-07, 4.6444e-07, 5.5539e-07, 6.5312e-07, 7.6536e-07, 9.0856e-07, 1.1243e-06, 1.4949e-06, 2.1616e-06, 3.3149e-06, 5.1998e-06, 8.2303e-06, 1.3429e-05, 2.2108e-05, 3.1515e-05, 3.2545e-05, 2.2782e-05, 1.162e-05, 5.2075e-06, 2.4112e-06, 1.1708e-06, 5.7571e-07, 2.8592e-07, 1.4659e-07, 7.8374e-08, 4.4025e-08, 2.6125e-08, 1.5965e-08, 9.6758e-09, 6.2893e-09, 3.8703e-09, 2.419e-09, 1.4514e-09, 9.6758e-10, 4.8379e-10, 4.8379e-10, 4.8379e-10, -0.0, 4.8379e-10, -0.0]),
]

# 1E. ATLAS Final Run 2 Single-Higgs Combination (arXiv:2608.07332, 13 TeV, 126-140 fb^-1,
#     m_H = 125.09 GeV, |y_H| < 2.5): Fig. 37 (values, SM-norm-theory-FREE) & Fig. 39 (13x13 corr).
#     Order (13): ggF*BZZ, VBF*BZZ, WH*BZZ, ZH*BZZ, ttH*BZZ, tH*BZZ,
#                 Bgamgam/BZZ, BWW/BZZ, Btautau/BZZ, Bbb/BZZ, Bmumu/BZZ, BZgam/BZZ, Bcc/BZZ.
ATLAS_S0_OBS = np.array([0.99, 1.00, 0.94, 1.00, 0.61, 5.23, 1.06, 1.13, 0.98, 0.96, 1.24, 2.07, 1.40])
ATLAS_S0_EUP = np.array([0.09, 0.17, 0.20, 0.24, 0.16, 2.48, 0.13, 0.14, 0.16, 0.20, 0.65, 1.02, 5.67])
ATLAS_S0_EDN = np.array([0.09, 0.15, 0.17, 0.20, 0.14, 2.26, 0.11, 0.12, 0.14, 0.17, 0.62, 0.94, 5.38])
# Fig. 39 original order: BWW, Btt, Bbb, BZg, Bcc, Bmm, Byy, ggF, VBF, WH, ZH, ttH, tH
_C39 = np.array([
    [100,  39,  34,  11,   2,  10,  49, -61, -45, -34, -28, -29, -10],
    [ 39, 100,  32,   9,   2,   8,  43, -35, -56, -26, -28, -25, -14],
    [ 34,  32, 100,   7,   5,   4,  31, -27, -33, -46, -50, -39, -15],
    [ 11,   9,   7, 100,   0,   3,  11, -13, -13,  -6,  -6,  -5,  -2],
    [  2,   2,   5,   0, 100,   0,   2,  -1,  -2,   1,  -7,  -2,  -1],
    [ 10,   8,   4,   3,   0, 100,  10, -14, -10,  -4,  -3,  -4,  -1],
    [ 49,  43,  31,  11,   2,  10, 100, -62, -38, -29, -28, -22, -18],
    [-61, -35, -27, -13,  -1, -14, -62, 100,  29,  25,  22,  22,  11],
    [-45, -56, -33, -13,  -2, -10, -38,  29, 100,  26,  26,  23,   9],
    [-34, -26, -46,  -6,   1,  -4, -29,  25,  26, 100,  24,  23,   7],
    [-28, -28, -50,  -6,  -7,  -3, -28,  22,  26,  24, 100,  23,   9],
    [-29, -25, -39,  -5,  -2,  -4, -22,  22,  23,  23,  23, 100, -33],
    [-10, -14, -15,  -2,  -1,  -1, -18,  11,   9,   7,   9, -33, 100],
], dtype=float) / 100.0
_PERM_AT = [7, 8, 9, 10, 11, 12, 6, 0, 1, 2, 5, 3, 4]
ATLAS_S0_CORR = _C39[np.ix_(_PERM_AT, _PERM_AT)]
CMS_S0_OBS = np.array(CMS_S0_OBS, dtype=float)
CMS_S0_EUP = np.array(CMS_S0_EUP, dtype=float)
CMS_S0_EDN = np.array(CMS_S0_EDN, dtype=float)
CMS_S0_CORR = np.array(CMS_S0_CORR, dtype=float)

# Verify exact symmetry & strict positive-definiteness of both correlation matrices
assert np.allclose(ATLAS_S0_CORR, ATLAS_S0_CORR.T), "ATLAS corr matrix not symmetric"
assert np.allclose(CMS_S0_CORR, CMS_S0_CORR.T), "CMS corr matrix not symmetric"
assert np.min(np.linalg.eigvalsh(ATLAS_S0_CORR)) > 0.2, "ATLAS corr matrix not PD"
assert np.min(np.linalg.eigvalsh(CMS_S0_CORR)) > 0.15, "CMS corr matrix not PD"

# 1F. Orthogonal Direct H->cc Searches (none overlap with ATLAS 2608.07332 or CMS 2602.18611;
#     ATLAS VH(cc) arXiv:2410.19611 is ALREADY inside ATLAS_S0_OBS[12] = Bcc/BZZ, NOT repeated!)
#     - CMS VH(cc) (arXiv:2205.05550, HEPData 128675): mu = 7.7 +3.8/-3.5
#     - CMS ttH(cc) (arXiv:2509.22535, HEPData 159997): mu = -1.6 ± 4.5
#     - CMS boosted H->cc (arXiv:2211.14181): mu = 9.4 +20.3/-19.9
#     - ATLAS VBF H->cc (arXiv:2511.21911, 37.5 fb^-1@13TeV + 51.5 fb^-1@13.6TeV): mu = 18 ± 13
DIRECT_HCC_OBS = np.array([7.7, -1.6, 9.4, 18.0])
DIRECT_HCC_EUP = np.array([3.8,  4.5, 20.3, 13.0])
DIRECT_HCC_EDN = np.array([3.5,  4.5, 19.9, 13.0])

# 1G. Direct H->e+e- Searches (units of BR = 1e-4, conservative Gaussian anchor reproducing
#     BOTH collaborations' exact published unbinned limits):
#     - ATLAS Run 2 (arXiv:1909.10235, 139 fb^-1, m_H=125 GeV):
#       BR_hat = (0.0 ± 1.7_stat ± 0.6_syst)e-4 => sigma = 1.803e-4 (pub 95% CL <3.6e-4 obs / 3.5e-4 exp)
#     - CMS Run 2 (arXiv:2208.00265, 138 fb^-1, m_H=125.38 GeV, HEPData 131539):
#       pub 95% CL <3.0e-4 obs / 3.0e-4 exp => conservative anchor BR_hat = 0.0 ± 1.531e-4
#       (cross-checked directly below via 240-bin Poisson fit to CMS_EE_BINNED!)
BR_SM_EE = 5.18e-9  # SM BR(H->e+e-) at m_H = 125.09-125.38 GeV (CMS 2208.00265, ATLAS 1909.10235)
DIRECT_HEE_OBS = np.array([0.0, 0.0])
DIRECT_HEE_ERR = np.array([np.hypot(1.7, 0.6), 3.0 / 1.95996398454])

# =============================================================================
# SECTION 2: 4-LOOP QCD RGE QUARK MASSES, N4LO WIDTHS & RAPIDITY/VH CHECKS
# =============================================================================
print("=" * 78)
print("1. PERTURBATIVE QCD/EW PHYSICS: 4-LOOP RGE, N4LO WIDTHS, RAPIDITY & VH CHECK")
print("=" * 78)

Z3, Z4, Z5 = 1.2020569031595942, np.pi**4 / 90.0, 1.0369277551433699

def qcd_rge_coeffs(nf):
    b0 = 11.0 - 2.0/3.0 * nf
    b1 = 102.0 - 38.0/3.0 * nf
    b2 = 2857.0/2.0 - 5033.0/18.0 * nf + 325.0/54.0 * nf**2
    b3 = ((149753.0/6.0 + 3564.0*Z3) - (1078361.0/162.0 + 6508.0/27.0*Z3)*nf
          + (50065.0/162.0 + 6472.0/81.0*Z3)*nf**2 + 1093.0/729.0 * nf**3)
    g1 = 4.0
    g2 = 202.0/3.0 - 20.0/9.0 * nf
    g3 = 1249.0 + (-2216.0/27.0 - 160.0/3.0*Z3)*nf - 140.0/81.0 * nf**2
    g4 = ((4603055.0/162.0 + 135680.0/27.0*Z3 - 8800.0*Z5)
          + (-91723.0/27.0 - 34192.0/9.0*Z3 + 880.0*Z4 + 18400.0/9.0*Z5)*nf
          + (5242.0/243.0 + 800.0/9.0*Z3 - 160.0/3.0*Z4)*nf**2
          + (-332.0/243.0 + 64.0/27.0*Z3)*nf**3)
    return (b0, b1, b2, b3), (g1, g2, g3, g4)

def run_qcd(as_init, mu_i, mu_f, nf):
    (b0, b1, b2, b3), (g1, g2, g3, g4) = qcd_rge_coeffs(nf)
    def rhs(t, y):
        a = y[0]
        return [-(b0*a**2 + b1*a**3 + b2*a**4 + b3*a**5),
                -(g1*a + g2*a**2 + g3*a**3 + g4*a**4)]
    sol = solve_ivp(rhs, [2*np.log(mu_i), 2*np.log(mu_f)], [as_init/(4*np.pi), 0.0],
                    rtol=1e-12, atol=1e-14)
    return sol.y[0, -1]*4*np.pi, np.exp(sol.y[1, -1])

def match_as_down(as_hi, nf_lo):
    a = as_hi / np.pi
    c2 = -11.0/72.0
    c3 = -(564731.0/124416.0 - 82043.0/27648.0*Z3) + 2633.0/31104.0*nf_lo
    return as_hi * (1.0 + c2*a**2 + c3*a**3)

def match_m_up(as_hi):
    return 1.0 / (1.0 + (89.0/432.0)*(as_hi/np.pi)**2)

# PDG 2026 Lattice MS-bar inputs (Review 60, Eqs. 60.5, 60.7-60.8, 60.23-60.24)
mZ, mH, as_mZ = 91.188, 125.09, 0.1180
mb_mb, mc_mc = 4.196, 1.275
as_mH, _ = run_qcd(as_mZ, mZ, mH, 5)
as_mb5, _ = run_qcd(as_mZ, mZ, mb_mb, 5)
as_mb4 = match_as_down(as_mb5, 4)
as_2_4, _ = run_qcd(as_mb4, mb_mb, 2.0, 4)
as_mc4, _ = run_qcd(as_mb4, mb_mb, mc_mc, 4)

_, R_2_mb  = run_qcd(as_2_4, 2.0, mb_mb, 4)
_, R_mb_mH = run_qcd(as_mb5, mb_mb, mH, 5)
_, R_mc_mb = run_qcd(as_mc4, mc_mc, mb_mb, 4)
R_2_mH  = R_2_mb  * match_m_up(as_mb5) * R_mb_mH
R_mc_mH = R_mc_mb * match_m_up(as_mb5) * R_mb_mH

PDG26_M_MH = {
    'u': 2.20e-3 * R_2_mH, 'd': 4.69e-3 * R_2_mH, 's': 92.74e-3 * R_2_mH,
    'c': 1.275 * R_mc_mH,  'b': 4.196 * R_mb_mH
}
# Cross-checks against ATLAS 2608.07332 (4.18 -> 2.787 GeV) and LHCHWG-2025-008 (93.5 -> 52.9 MeV)
mb_yr4_check = 4.18 * R_mb_mH
ms_lhchwg_check = 93.5 * R_2_mH
assert abs(mb_yr4_check - 2.787) / 2.787 < 0.003, f"mb running mismatch: {mb_yr4_check}"
assert abs(ms_lhchwg_check - 52.9) / 52.9 < 0.008, f"ms running mismatch: {ms_lhchwg_check}"
print(f"alpha_s(mH=125.09 GeV) = {as_mH:.5f}, running factor m(mH)/m(2 GeV) = {R_2_mH:.5f}")
print(f"PDG 2026 MS-bar masses at mH=125.09 GeV: m_u={PDG26_M_MH['u']*1e3:.3f} MeV, "
      f"m_d={PDG26_M_MH['d']*1e3:.3f} MeV, m_s={PDG26_M_MH['s']*1e3:.2f} MeV, "
      f"m_c={PDG26_M_MH['c']:.4f} GeV, m_b={PDG26_M_MH['b']:.4f} GeV")
print(f"Cross-checks: m_b(mH)[4.18]={mb_yr4_check:.4f} GeV (ATLAS 2608.07332: 2.787 GeV); "
      f"m_s(mH)[93.5]={ms_lhchwg_check:.2f} MeV (LHCHWG-2025-008: 52.9 MeV)")

# CMS 2502.05665 / 2607.23352 Table II SusHi NNLO 13 TeV inputs (baseline for apples-to-apples comparison)
BR_SM = {'b': 0.5824, 'W': 0.2152, 'g': 0.08187, 'tau': 0.06256, 'c': 0.02891, 'Z': 0.02641,
         'gam': 0.00227, 'Zgam': 0.00154, 'mu': 0.000217, 's': 2.152e-4, 'd': 5.552e-7,
         'u': 1.183e-7, 'e': 5.18e-9}
_sbr = sum(BR_SM.values())
for _k in BR_SM: BR_SM[_k] /= _sbr

SIG_GGH_SM = 48.58  # pb (YR4 / CMS 2502.05665 Table II, 13 TeV)
SIG_QQH_SM = {'b': 0.4880, 'c': 7.735e-2, 's': 1.854e-3, 'd': 1.381e-5, 'u': 4.155e-6}
M_RATIO_CMS = {q: np.sqrt(BR_SM[q] / BR_SM['b']) for q in ['u', 'd', 's', 'c']}
# Mass conversion factors kappa_q^(PDG26) / kappa_q^(CMS25):
PDG26_KAPPA_SCALE = {}
for q in ['u', 'd', 's', 'c']:
    ew_fac = 1.010 if q in ('u', 'c') else 1.000
    m_cms = 2.787 * np.sqrt((BR_SM[q] / BR_SM['b']) / ew_fac)
    PDG26_KAPPA_SCALE[q] = m_cms / PDG26_M_MH[q]
print("Mass-convention shift kappa_q(PDG26)/kappa_q(CMS25):",
      {q: round(float(v), 4) for q, v in PDG26_KAPPA_SCALE.items()})

# Rapidity acceptance ratio f(|y_H|<2.5)(q qbar->H) / f(|y_H|<2.5)(gg->H) at 13 TeV
_tau_h = (mH / 13000.0)**2
_ymax = -0.5 * np.log(_tau_h)
def _pdf_shapes(x):
    g  = x**(-1.33) * (1.0 - x)**7.5
    uv = 2.6 * x**(-0.38) * (1.0 - x)**3.6
    dv = 1.4 * x**(-0.38) * (1.0 - x)**4.7
    ub = 0.24 * x**(-1.24) * (1.0 - x)**7.8
    db = 0.27 * x**(-1.24) * (1.0 - x)**7.8
    s  = 0.18 * x**(-1.26) * (1.0 - x)**8.2
    c  = 0.11 * x**(-1.30) * (1.0 - x)**8.5
    return {'g': g, 'u': uv+ub, 'ub': ub, 'd': dv+db, 'db': db, 's': s, 'sb': s, 'c': c, 'cb': c}

def _rap_f(ch):
    def f(y):
        x1, x2 = np.sqrt(_tau_h)*np.exp(y), np.sqrt(_tau_h)*np.exp(-y)
        if x1 >= 1 or x2 >= 1: return 0.0
        p1, p2 = _pdf_shapes(x1), _pdf_shapes(x2)
        return p1['g']*p2['g'] if ch == 'g' else p1[ch]*p2[ch+'b'] + p1[ch+'b']*p2[ch]
    return quad(f, 0.0, 2.5, limit=150)[0] / quad(f, 0.0, _ymax - 1e-4, limit=150)[0]

_fg = _rap_f('g')
EPS_PDF_RAP = {q: _rap_f(q) / _fg for q in ['u', 'd', 's', 'c']}
print("Rapidity acceptance ratios r_q = f(|y|<2.5, qqH)/f(|y|<2.5, ggH):",
      {q: round(v, 3) for q, v in EPS_PDF_RAP.items()})

# =============================================================================
# SECTION 3: EXACT 1-LOOP AMPLITUDES & JOINT 32-OBSERVABLE + OFF-SHELL MODEL
# =============================================================================
def F_half(m_f):
    tau = (mH / (2.0 * m_f))**2
    if tau <= 1.0: f = np.arcsin(np.sqrt(tau))**2
    else:
        eta = np.sqrt(1.0 - 1.0/tau)
        f = -0.25 * (np.log((1.0+eta)/(1.0-eta)) - 1j*np.pi)**2
    return (2.0 / tau**2) * (tau + (tau - 1.0) * f)

def A_1(m_W=80.37):
    tau = (mH / (2.0 * m_W))**2
    f = np.arcsin(np.sqrt(tau))**2
    return -(1.0 / tau**2) * (2*tau**2 + 3*tau + 3*(2*tau - 1)*f)

A_LOOP_G = {q: F_half(m) for q, m in [('t',162.5),('b',2.787),('c',0.629),('s',0.0531),('d',0.00269),('u',0.00126)]}
A_GAM_W = A_1()
A_GAM_F = {'t': 3*(2/3)**2*F_half(162.5), 'b': 3*(-1/3)**2*F_half(2.787), 'c': 3*(2/3)**2*F_half(0.629),
           's': 3*(-1/3)**2*F_half(0.0531), 'd': 3*(-1/3)**2*F_half(0.00269), 'u': 3*(2/3)**2*F_half(0.00126),
           'tau': F_half(1.777), 'mu': F_half(0.10566), 'e': F_half(0.000511)}

# Precompute combined ATLAS (156805) + CMS (181167) off-shell NLL lookup tables
_f_off_at_o = interp1d(ATLAS_OFF_MU, ATLAS_OFF_OBS, kind="cubic", fill_value="extrapolate")
_f_off_at_e = interp1d(ATLAS_OFF_MU, ATLAS_OFF_EXP, kind="cubic", fill_value="extrapolate")
_f_off_cm_o = interp1d(CMS_OFF_MU, CMS_OFF_OBS, kind="cubic", fill_value="extrapolate")
_f_off_cm_e = interp1d(CMS_OFF_MU, CMS_OFF_EXP, kind="cubic", fill_value="extrapolate")

def _make_fast_spline(grid, vals):
    """Horner-evaluated CubicSpline on uniform [0, 3.2] grid (exact to <1e-13 vs interp1d)."""
    cs = CubicSpline(grid, vals, extrapolate=True)
    c = cs.c
    h = float(grid[1] - grid[0])
    inv_h = 1.0 / h
    n_seg = len(grid) - 1
    gmax = float(grid[-1])
    def eval_fn(m):
        if m <= 0.0: m = 0.0
        elif m >= gmax: m = gmax
        idx = int(m * inv_h)
        if idx >= n_seg: idx = n_seg - 1
        dx = m - h * idx
        return ((c[0, idx]*dx + c[1, idx])*dx + c[2, idx])*dx + c[3, idx]
    return eval_fn

def build_offshell_table(off_th=0.12, observed=True):
    fa, fc = (_f_off_at_o, _f_off_cm_o) if observed else (_f_off_at_e, _f_off_cm_e)
    grid = np.linspace(0.0, 3.2, 321)
    vals = np.zeros_like(grid)
    for i, m in enumerate(grid):
        if off_th == 0.0:
            vals[i] = float(fa(np.clip(m, 0.0, 2.95))) + float(fc(np.clip(m, 0.0, 3.45)))
        else:
            r = minimize_scalar(lambda th: float(fa(np.clip(m*(1+off_th*th), 0.0, 2.95)))
                                         + float(fc(np.clip(m*(1+off_th*th), 0.0, 3.45))) + th**2,
                                bounds=(-3.5, 3.5), method="bounded")
            vals[i] = r.fun
    vals -= vals.min()
    return _make_fast_spline(grid, vals)

F_OFF_12 = build_offshell_table(0.12, True)
F_OFF_00 = build_offshell_table(0.00, True)
F_OFF_20 = build_offshell_table(0.20, True)
F_OFF_EXP12 = build_offshell_table(0.12, False)

# Build correlated 32x15 LHCHWG YR4 SM theory Jacobian (shared 100% across ATLAS & CMS)
def build_J32():
    J = np.zeros((32, 15))
    def add_bzz(r):
        J[r,9] += 0.010*(1-0.026); J[r,6] -= 0.014*0.581; J[r,8] -= 0.010*0.215
        J[r,7] -= 0.035*0.082; J[r,10] -= 0.012*0.063; J[r,14] -= 0.025*0.029
    def add_bcc(r):
        J[r,14] += 0.025*(1-0.029); J[r,6] -= 0.014*0.581; J[r,8] -= 0.010*0.215
        J[r,7] -= 0.035*0.082; J[r,10] -= 0.012*0.063; J[r,9] -= 0.010*0.026
    def add_bee(r):
        J[r,6] -= 0.014*0.581; J[r,8] -= 0.010*0.215; J[r,7] -= 0.035*0.082
        J[r,10] -= 0.012*0.063; J[r,9] -= 0.010*0.026; J[r,14] -= 0.025*0.029
    sxs = [0.062, 0.021, 0.020, 0.038, 0.082, 0.100]
    for i in range(6): J[i, i] = sxs[i]; add_bzz(i)
    for r, ni, v in [(6,11,0.018),(7,8,0.010),(8,10,0.012),(9,6,0.014),(10,13,0.012),(11,12,0.054),(12,14,0.025)]:
        J[r, ni] = v; J[r, 9] = -0.010
    wWH, wZH = 1.373*0.6741, 0.884*0.6991
    J[13,0]=0.062; add_bzz(13); J[14,1]=0.021; add_bzz(14)
    J[15,2]=0.020*wWH/(wWH+wZH); J[15,3]=0.038*wZH/(wWH+wZH); add_bzz(15)
    J[16,2]=0.020; add_bzz(16); J[17,3]=0.038; add_bzz(17)
    J[18,4]=0.082; add_bzz(18); J[19,5]=0.100; add_bzz(19)
    for r, ni, v in [(20,6,0.014),(21,8,0.010),(22,10,0.012),(23,11,0.018),(24,12,0.054),(25,13,0.012)]:
        J[r, ni] = v; J[r, 9] = -0.010
    J[26,2]=0.020*0.608; J[26,3]=0.038*0.392; add_bcc(26)
    J[27,4]=0.082; add_bcc(27); J[28,0]=0.062; add_bcc(28); J[29,1]=0.021; add_bcc(29)
    for r in [30, 31]:
        J[r,0]=0.062*0.85; J[r,1]=0.021*0.10; J[r,2]=0.020*0.03; J[r,3]=0.038*0.02; add_bee(r)
    return J

J32 = build_J32()
OBS32 = np.concatenate([ATLAS_S0_OBS, CMS_S0_OBS, DIRECT_HCC_OBS, DIRECT_HEE_OBS])
EUP32 = np.concatenate([ATLAS_S0_EUP, CMS_S0_EUP, DIRECT_HCC_EUP, DIRECT_HEE_ERR])
EDN32 = np.concatenate([ATLAS_S0_EDN, CMS_S0_EDN, DIRECT_HCC_EDN, DIRECT_HEE_ERR])
CORR32 = np.eye(32)
CORR32[:13, :13] = ATLAS_S0_CORR
CORR32[13:26, 13:26] = CMS_S0_CORR

# Exact Woodbury cache for symmetric experimental covariances (algebraically exact to ~1e-13)
_SIG32_SYM = 0.5 * (EUP32 + EDN32)
_COV_EXP_32_SYM = np.outer(_SIG32_SYM, _SIG32_SYM) * CORR32
_INV_EXP_32_SYM = np.linalg.inv(_COV_EXP_32_SYM)
_I15 = np.eye(15)
_INV_SYM_CACHE = {}

def _get_inv_sym(idx):
    key = tuple(idx.tolist())
    val = _INV_SYM_CACHE.get(key)
    if val is None:
        sub_sig = _SIG32_SYM[idx]
        sub_cov = np.outer(sub_sig, sub_sig) * CORR32[np.ix_(idx, idx)]
        val = (np.linalg.inv(sub_cov), J32[idx, :])
        _INV_SYM_CACHE[key] = val
    return val

def pred32(ku=1.0, kd=1.0, ks=1.0, kc=1.0, ke=1.0,
           kW=1.0, kZ=1.0, kt=1.0, kb=1.0, ktau=1.0, kmu=1.0,
           kg=None, kgam=None, kZgam=None, B_bsm=0.0,
           eps_qq={'u':1.0,'d':1.0,'s':1.0,'c':1.0}, include_vh_yuk=False):
    if kg is None:
        dA_l = (ks-1.0)*A_LOOP_G['s'] + (kd-1.0)*A_LOOP_G['d'] + (ku-1.0)*A_LOOP_G['u']
        A_tbc = kt*A_LOOP_G['t'] + kb*A_LOOP_G['b'] + kc*A_LOOP_G['c']
        lf = abs(A_tbc + dA_l)**2 / max(1e-12, abs(A_tbc)**2)
        R_gg_prod = (1.040*kt**2 + 0.002*kb**2 - 0.038*kt*kb - 0.005*kt*kc + 0.00002*kc**2) * lf
        R_gg_dec  = (1.111*kt**2 + 0.012*kb**2 - 0.1229*kt*kb - 0.007*kt*kc + 0.00002*kc**2) * lf
    else:
        R_gg_prod = kg**2; R_gg_dec = kg**2
    if kgam is None:
        dAg = ((kc-1.0)*A_GAM_F['c'] + (ks-1.0)*A_GAM_F['s'] + (kd-1.0)*A_GAM_F['d']
               + (ku-1.0)*A_GAM_F['u'] + (ke-1.0)*A_GAM_F['e'])
        A_b = kW*A_GAM_W + kt*A_GAM_F['t'] + kb*A_GAM_F['b'] + ktau*A_GAM_F['tau'] + A_GAM_F['c']
        g_lf = abs(A_b + dAg)**2 / max(1e-12, abs(A_b)**2)
        k_gam2 = (1.589*kW**2 + 0.072*kt**2 - 0.674*kW*kt + 0.009*kW*ktau + 0.008*kW*kb
                  - 0.002*kt*kb - 0.002*kt*ktau) * g_lf
    else:
        k_gam2 = kgam**2
    k_Zgam2 = (1.118*kW**2 - 0.125*kW*kt + 0.004*kt**2 + 0.003*kW*kb) if kZgam is None else kZgam**2

    d_qqH = (eps_qq['u']*(ku**2 - 1.0)*SIG_QQH_SM['u'] + eps_qq['d']*(kd**2 - 1.0)*SIG_QQH_SM['d']
           + eps_qq['s']*(ks**2 - 1.0)*SIG_QQH_SM['s'] + eps_qq['c']*(kc**2 - 1.0)*SIG_QQH_SM['c']) / SIG_GGH_SM
    R_ggF_tot = R_gg_prod + d_qqH

    d_vh = 0.035*((ku*M_RATIO_CMS['u'])**2 + (kd*M_RATIO_CMS['d'])**2) if include_vh_yuk else 0.0
    k_vbf2 = 0.733*kW**2 + 0.267*kZ**2
    k_WH2 = kW**2 + d_vh
    k_ggZH2 = 2.456*kZ**2 + 0.456*kt**2 - 1.903*kZ*kt - 0.011*kZ*kb + 0.003*kt*kb
    k_ZH2 = (0.761*(kZ**2 + d_vh) + 0.123*k_ggZH2) / 0.884
    wWH, wZH = 1.373*0.6741, 0.884*0.6991
    k_VqqH2 = (wWH*k_WH2 + wZH*k_ZH2) / (wWH + wZH)
    k_VH_comb = (1.373*k_WH2 + 0.884*k_ZH2) / (1.373 + 0.884)
    k_tH2 = (0.0743*(2.633*kt**2 + 3.578*kW**2 - 5.211*kt*kW)
           + 0.0152*(2.909*kt**2 + 2.310*kW**2 - 4.220*kt*kW)) / 0.0895

    k_H_sm2 = (BR_SM['b']*kb**2 + BR_SM['W']*kW**2 + BR_SM['g']*R_gg_dec + BR_SM['tau']*ktau**2
             + BR_SM['Z']*kZ**2 + BR_SM['c']*kc**2 + BR_SM['gam']*k_gam2 + BR_SM['Zgam']*k_Zgam2
             + BR_SM['mu']*kmu**2 + BR_SM['s']*ks**2 + BR_SM['d']*kd**2 + BR_SM['u']*ku**2 + BR_SM['e']*ke**2)
    k_H2 = k_H_sm2 / (1.0 - B_bsm)
    BZZ = kZ**2 / k_H2
    Bcc = kc**2 / k_H2
    R_ee_prod = 0.85*R_ggF_tot + 0.10*k_vbf2 + 0.05*k_VH_comb
    BR_ee_1e4 = R_ee_prod * (ke**2 * BR_SM_EE / k_H2) * 1e4

    p = np.array([
        R_ggF_tot*BZZ, k_vbf2*BZZ, k_WH2*BZZ, k_ZH2*BZZ, kt**2*BZZ, k_tH2*BZZ,
        k_gam2/kZ**2, kW**2/kZ**2, ktau**2/kZ**2, kb**2/kZ**2, kmu**2/kZ**2, k_Zgam2/kZ**2, kc**2/kZ**2,
        R_ggF_tot*BZZ, k_vbf2*BZZ, k_VqqH2*BZZ, k_WH2*BZZ, k_ZH2*BZZ, kt**2*BZZ, k_tH2*BZZ,
        kb**2/kZ**2, kW**2/kZ**2, ktau**2/kZ**2, k_gam2/kZ**2, k_Zgam2/kZ**2, kmu**2/kZ**2,
        k_VH_comb*Bcc, kt**2*Bcc, R_ggF_tot*Bcc, k_vbf2*Bcc, BR_ee_1e4, BR_ee_1e4
    ])
    mu_off = 0.85 * R_gg_prod * kZ**2 + 0.15 * k_vbf2 * kZ**2
    return p, mu_off, k_H2

# Precompute SM Asimov observation vector (30 ones + 2 SM BR_ee ~ 5.18e-5 in 1e-4 units)
OBS32_SM = np.concatenate([np.ones(30), [BR_SM_EE*1e4, BR_SM_EE*1e4]])

def chi2_eval(pred, mu_off, idx=None, use_off=True, f_off=F_OFF_12, asym_mode="sym", asimov=False):
    ob_all = OBS32_SM if asimov else OBS32
    if asym_mode == "sym":
        if idx is None:
            d = pred - ob_all
            W = pred[:, None] * J32
            Cinv_d = _INV_EXP_32_SYM @ d
            Cinv_W = _INV_EXP_32_SYM @ W
            Wt_Cinv_d = W.T @ Cinv_d
            cf = cho_factor(_I15 + W.T @ Cinv_W, lower=True, check_finite=False)
            c2 = float(d @ Cinv_d - Wt_Cinv_d @ cho_solve(cf, Wt_Cinv_d, check_finite=False))
        else:
            Cinv, Jsub = _get_inv_sym(idx)
            pr = pred[idx]
            d = pr - ob_all[idx]
            W = pr[:, None] * Jsub
            Cinv_d = Cinv @ d
            Cinv_W = Cinv @ W
            Wt_Cinv_d = W.T @ Cinv_d
            cf = cho_factor(_I15 + W.T @ Cinv_W, lower=True, check_finite=False)
            c2 = float(d @ Cinv_d - Wt_Cinv_d @ cho_solve(cf, Wt_Cinv_d, check_finite=False))
    else:
        if idx is None: idx = np.arange(32)
        pr, ob, eu, ed = pred[idx], ob_all[idx], EUP32[idx], EDN32[idx]
        sig = np.where(pr >= ob, eu, ed)
        cov = np.outer(sig, sig)*CORR32[np.ix_(idx, idx)] + (pr[:,None]*J32[idx,:]) @ (pr[:,None]*J32[idx,:]).T
        d = pr - ob
        c2 = float(d @ np.linalg.solve(cov, d))
    if use_off:
        c2 += float(f_off(mu_off if 0.0 <= mu_off <= 3.2 else (0.0 if mu_off < 0.0 else 3.2)))
    return c2

# Verify Woodbury fast path matches direct solve to <1e-11
_p_chk, _m_chk, _ = pred32(ku=1200.0, kc=2.1, kW=1.05, kZ=0.98)
_d_chk = _p_chk - OBS32
_W_chk = _p_chk[:, None] * J32
_c2_direct = float(_d_chk @ np.linalg.solve(_COV_EXP_32_SYM + _W_chk @ _W_chk.T, _d_chk))
assert abs(chi2_eval(_p_chk, _m_chk, idx=None, use_off=False, asym_mode="sym") - _c2_direct) < 1e-11

# =============================================================================
# SECTION 4: VALIDATION AGAINST PUBLISHED ATLAS & CMS BENCHMARKS
# =============================================================================
print("\n" + "=" * 78)
print("2. VALIDATION AGAINST PUBLISHED ATLAS (2608.07332) & CMS (2602.18611) BENCHMARKS")
print("=" * 78)

# 2A. ATLAS resolved kappas, free |kc| (Table 5: <4.1), and B_u (Table 8 Scen 2: <18%)
idx_at = np.arange(13)
r_at = minimize(lambda x: chi2_eval(*pred32(kW=x[0],kZ=x[1],kt=x[2],kb=x[3],ktau=x[4],kmu=x[5],kc=x[2])[:2],
                                    idx=idx_at, use_off=False), np.ones(6), method="BFGS")
r_at_kc = minimize(lambda x: chi2_eval(*pred32(kW=x[0],kZ=x[1],kt=x[2],kb=x[3],ktau=x[4],kmu=x[5],kc=x[6])[:2],
                                       idx=idx_at, use_off=False), np.ones(7), method="BFGS")
at_kc95 = brentq(lambda v: minimize(lambda q: chi2_eval(*pred32(kW=q[0],kZ=q[1],kt=q[2],kb=q[3],ktau=q[4],kmu=q[5],kc=v)[:2],
                                                        idx=idx_at, use_off=False) - r_at_kc.fun,
                                    r_at_kc.x[:6], method="BFGS").fun - 3.84146, 1.0, 8.0, xtol=1e-3)
def _at_B(Bv):
    return minimize(lambda x: chi2_eval(*pred32(kW=x[0],kZ=x[0],kt=x[1],kb=x[2],ktau=x[3],kmu=x[4],
                                                kg=x[5],kgam=x[6],kZgam=x[7],kc=x[8],B_bsm=Bv)[:2],
                                        idx=idx_at, use_off=False),
                    [0.99,0.88,0.93,0.95,1.08,0.99,1.00,1.38,1.0], method="L-BFGS-B",
                    bounds=[(0.5,1.0),(0.4,1.6),(0.4,1.6),(0.4,1.6),(0.2,2.0),(0.4,1.6),(0.4,1.6),(0.2,2.5),(0.0,6.0)]).fun
_atB0 = _at_B(0.0)
at_B95_1s = brentq(lambda b: _at_B(b) - _atB0 - 2.70554, 0.0, 0.5, xtol=5e-4)
at_B95_2s = brentq(lambda b: _at_B(b) - _atB0 - 3.84146, 0.0, 0.5, xtol=5e-4)
print(f"ATLAS 2608.07332 resolved: kW={r_at.x[0]:.3f}, kZ={r_at.x[1]:.3f}, kt={r_at.x[2]:.3f}, "
      f"kb={r_at.x[3]:.3f}, ktau={r_at.x[4]:.3f}, kmu={r_at.x[5]:.3f}")
print(f"  ATLAS free |kc| < {at_kc95:.2f} (Table 5 pub: <4.1); B_u < {100*at_B95_1s:.1f}% [1s] / {100*at_B95_2s:.1f}% [2s] (Table 8 pub: <18%)")
assert 3.8 < at_kc95 < 4.3 and 0.17 < at_B95_1s < 0.21

# 2B. CMS resolved kappas and B_undet (2602.18611 / HEPData 168509: <20.6% / 21%)
idx_cm = np.arange(13, 26)
r_cm = minimize(lambda x: chi2_eval(*pred32(kW=x[0],kZ=x[1],kt=x[2],kb=x[3],ktau=x[4],kmu=x[5],kc=x[2])[:2],
                                    idx=idx_cm, use_off=False), np.ones(6), method="BFGS")
def _cm_B(Bv):
    return minimize(lambda x: chi2_eval(*pred32(kW=x[0],kZ=x[1],kt=x[2],kb=x[3],ktau=x[4],kmu=x[5],
                                                kg=x[6],kgam=x[7],kZgam=x[8],kc=x[2],B_bsm=Bv)[:2],
                                        idx=idx_cm, use_off=False),
                    [0.99,0.99,0.85,0.95,0.90,1.08,0.98,1.02,1.55], method="L-BFGS-B",
                    bounds=[(0.5,1.0),(0.5,1.0),(0.4,1.6),(0.4,1.6),(0.4,1.6),(0.2,2.0),(0.4,1.6),(0.4,1.6),(0.2,2.5)]).fun
_cmB0 = _cm_B(0.0)
cm_B95_1s = brentq(lambda b: _cm_B(b) - _cmB0 - 2.70554, 0.0, 0.5, xtol=5e-4)
cm_B95_2s = brentq(lambda b: _cm_B(b) - _cmB0 - 3.84146, 0.0, 0.5, xtol=5e-4)
print(f"CMS   2602.18611 resolved: kW={r_cm.x[0]:.3f}, kZ={r_cm.x[1]:.3f}, kt={r_cm.x[2]:.3f}, "
      f"kb={r_cm.x[3]:.3f}, ktau={r_cm.x[4]:.3f}, kmu={r_cm.x[5]:.3f}")
print(f"  CMS   B_undet < {100*cm_B95_1s:.1f}% [1s] / {100*cm_B95_2s:.1f}% [2s] (pub: <20.6% / 21%)")
assert 0.19 < cm_B95_1s < 0.24

# 2C. Combined ATLAS+CMS Off-shell mu_off and Gamma_H
r_off_o = minimize_scalar(lambda m: float(F_OFF_12(m)), bounds=(0.1, 2.5), method="bounded")
off_lo68 = brentq(lambda m: float(F_OFF_12(m)) - 1.0, 0.01, r_off_o.x)
off_hi68 = brentq(lambda m: float(F_OFF_12(m)) - 1.0, r_off_o.x, 3.0)
off_lo95 = brentq(lambda m: float(F_OFF_12(m)) - 3.84146, 0.01, r_off_o.x)
off_hi95 = brentq(lambda m: float(F_OFF_12(m)) - 3.84146, r_off_o.x, 3.1)
print(f"Combined Off-Shell (ATLAS 2412.01548 + CMS 2607.23352, 12% corr th):")
print(f"  mu_off = {r_off_o.x:.3f} +{off_hi68-r_off_o.x:.3f}/-{r_off_o.x-off_lo68:.3f} "
      f"(95% CL [{off_lo95:.3f}, {off_hi95:.3f}]) -> Gamma_H = {4.10*r_off_o.x:.2f} "
      f"+{4.10*(off_hi68-r_off_o.x):.2f}/-{4.10*(r_off_o.x-off_lo68):.2f} MeV (95% [{4.10*off_lo95:.2f}, {4.10*off_hi95:.2f}] MeV)")

# 2D. Single-channel validation of CMS 2607.23352 inclusive H->4l (+ CMS off-shell)
_sig_tot = 55.69  # pb (13 TeV YR4 inclusive total SM cross section)
_fgg, _fvv, _ftt = 48.58/_sig_tot, (3.782+1.373+0.884)/_sig_tot, (0.507+0.488+0.074)/_sig_tot
def _chi2_cms4l(ku=1.0, kd=1.0, ks=1.0, kc=1.0, kV=1.0, B_bsm=0.0):
    dA = (ks-1)*A_LOOP_G['s'] + (kd-1)*A_LOOP_G['d'] + (ku-1)*A_LOOP_G['u']
    A0 = A_LOOP_G['t'] + A_LOOP_G['b'] + kc*A_LOOP_G['c']
    Rgg = (1.040 + 0.002 - 0.038 - 0.005*kc) * abs(A0+dA)**2 / abs(A0)**2
    dqq = ((ku**2-1)*SIG_QQH_SM['u'] + (kd**2-1)*SIG_QQH_SM['d'] + (ks**2-1)*SIG_QQH_SM['s'] + (kc**2-1)*SIG_QQH_SM['c']) / _sig_tot
    kH2 = (1.0 + BR_SM['W']*(kV**2-1) + BR_SM['Z']*(kV**2-1) + BR_SM['g']*(Rgg-1)
           + BR_SM['c']*(kc**2-1) + BR_SM['s']*(ks**2-1) + BR_SM['d']*(kd**2-1) + BR_SM['u']*(ku**2-1)) / (1.0 - B_bsm)
    mon = (kV**2 / kH2) * (_fgg*Rgg + dqq + _fvv*kV**2 + _ftt)
    moff = (0.85*Rgg + 0.15*kV**2) * kV**2
    return ((mon - 1.00)/0.095)**2 + float(_f_off_cm_o(np.clip(moff, 0.0, 3.45)))
_f0_4l = minimize(lambda x: _chi2_cms4l(kV=x[0], B_bsm=x[1]), [1.0, 0.0], bounds=[(0.5, 1.0), (0.0, 0.5)]).fun
_v4l = {q: brentq(lambda v: minimize(lambda x: _chi2_cms4l(**{f'k{q}':v,'kV':x[0],'B_bsm':x[1]}), [1.0,0.0],
                                     bounds=[(0.5,1.0),(0.0,0.5)]).fun - _f0_4l - 3.84146, 0.0, hm, xtol=hm*5e-4)
        for q, hm in [('u', 4500), ('d', 1500), ('s', 60), ('c', 6)]}
print(f"CMS 2607.23352 4l-only inclusive benchmark (|kV|<=1, no off-shell qq->H*->4l):")
print(f"  |ku|<{_v4l['u']:.0f}, |kd|<{_v4l['d']:.0f}, |ks|<{_v4l['s']:.1f}, |kc|<{_v4l['c']:.1f} "
      f"(CMS 2607.23352 pub incl. off-shell qqH*: 2100, 860, 38, 3.3)")

# =============================================================================
# SECTION 5: DIRECT COMBINATIONS FOR kappa_e (H->e+e-) AND kappa_c (H->c cbar)
# =============================================================================
print("\n" + "=" * 78)
print("3. DIRECT ATLAS + CMS COMBINATIONS FOR kappa_e (H->e+e-) AND kappa_c (H->c cbar)")
print("=" * 78)

# 3A. Raw 240-bin 6-category Poisson fit cross-check of CMS H->e+e- (HEPData 131539)
m_bins = np.arange(110.5, 150.0, 1.0)
x_ee = (m_bins - 125.38) / 20.0
X_ee = np.vstack([np.ones_like(x_ee), x_ee, x_ee**2]).T
raw_hats, raw_sigs = [], []
for N_c, B_c, S_c in CMS_EE_BINNED:
    N_a, B_a, S14 = np.array(N_c, float), np.array(B_c, float), np.array(S_c, float)*(1e-4/BR_SM_EE)
    def _nll(p):
        lam = B_a * np.exp(X_ee @ p[1:]) + p[0]*S14
        if np.any(lam <= 0): return 1e12
        return 2.0 * np.sum(lam - N_a + np.where(N_a > 0, N_a*np.log(N_a/lam), 0.0))
    rr = minimize(_nll, np.zeros(4), method="BFGS")
    Jc = np.column_stack([S14, B_a[:, None]*X_ee])
    sig_c = np.sqrt(np.linalg.inv(Jc.T @ (Jc / B_a[:, None]))[0, 0])
    raw_hats.append(rr.x[0]); raw_sigs.append(sig_c)
w_raw = 1.0 / np.array(raw_sigs)**2
br_cms_raw = np.sum(w_raw * np.array(raw_hats)) / np.sum(w_raw)
sig_cms_raw = 1.0 / np.sqrt(np.sum(w_raw))
print(f"CMS H->e+e- 240-bin Poisson cross-check (HEPData 131539): BR_hat = ({br_cms_raw:+.2f} ± {sig_cms_raw:.2f}) x 10^-4")
assert abs(sig_cms_raw - DIRECT_HEE_ERR[1]) / DIRECT_HEE_ERR[1] < 0.02

# Joint ATLAS (1909.10235) + CMS (2208.00265) CLs combination with 4.8% correlated production XS theory error
def _nll_ee_comb(br4, bh_a, s_a, bh_c, s_c, rel_th=0.048, rel_exp=0.03):
    def f(th):
        sc = 1.0 + rel_th * th
        return ((br4*sc - bh_a)/np.hypot(s_a, rel_exp*br4*sc))**2 + ((br4*sc - bh_c)/np.hypot(s_c, rel_exp*br4*sc))**2 + th**2
    return minimize_scalar(f, bounds=(-4, 4), method="bounded").fun

def _cls_ee(bh_a, s_a, bh_c, s_c):
    r0 = minimize_scalar(lambda b: _nll_ee_comb(b, bh_a, s_a, bh_c, s_c), bounds=(-5, 5), method="bounded")
    bh, fmin = r0.x, r0.fun
    f0 = _nll_ee_comb(0.0, bh_a, s_a, bh_c, s_c)
    def cls_o(b):
        q = 0.0 if b <= bh else max(0.0, _nll_ee_comb(b, bh_a, s_a, bh_c, s_c) - (fmin if bh >= 0 else f0))
        qA = max(0.0, _nll_ee_comb(b, 0.0, s_a, 0.0, s_c))
        sq, sqA = np.sqrt(q), np.sqrt(qA)
        if q <= qA: return (1 - norm.cdf(sq)) / max(1e-12, norm.cdf(sqA - sq))
        return (1 - norm.cdf((q+qA)/(2*sqA))) / max(1e-12, 1 - norm.cdf((q-qA)/(2*sqA)))
    def cls_e(b):
        qA = max(0.0, _nll_ee_comb(b, 0.0, s_a, 0.0, s_c))
        return (1 - norm.cdf(np.sqrt(qA))) / 0.5
    return bh, brentq(lambda b: cls_o(b) - 0.05, 0.1, 6.0), brentq(lambda b: cls_e(b) - 0.05, 0.1, 6.0)

_, br_ee_obs_cons, br_ee_exp_cons = _cls_ee(0.0, DIRECT_HEE_ERR[0], 0.0, DIRECT_HEE_ERR[1])
bh_ee_raw, br_ee_obs_raw, br_ee_exp_raw = _cls_ee(0.0, DIRECT_HEE_ERR[0], br_cms_raw, sig_cms_raw)
ke_dir_cons = np.sqrt(br_ee_obs_cons * 1e-4 / BR_SM_EE)
ke_dir_raw  = np.sqrt(br_ee_obs_raw * 1e-4 / BR_SM_EE)
print(f"Direct ATLAS+CMS H->e+e- (conservative pub-anchored CLs 95% CL):")
print(f"  BR(H->e+e-) < {br_ee_obs_cons:.3f} x 10^-4 (obs & exp) => |kappa_e| < {ke_dir_cons:.1f} (vs CMS <240, ATLAS <260)")
print(f"  [Cross-check w/ raw 240-bin CMS fit: BR_hat={bh_ee_raw:+.2f}e-4, Obs < {br_ee_obs_raw:.3f}e-4 => |kappa_e| < {ke_dir_raw:.1f}]")
assert 2.25 < br_ee_obs_cons < 2.35 and 208 < ke_dir_cons < 214

# 3B. Direct ATLAS + CMS H->c cbar combination (5 independent channels + Run-2-only 4 channels)
def direct_cc_run(label, chs):
    def nll(mu, data):
        def f(th):
            me = mu * (1.0 + 0.025*th)
            return th**2 + sum(((me - mo)/(eu if me >= mo else ed))**2 for mo, eu, ed in data)
        return minimize_scalar(f, bounds=(-4, 4), method="bounded").fun
    r = minimize_scalar(lambda m: nll(m, chs), bounds=(-10, 20), method="bounded")
    mh, fm = r.x, r.fun
    su = brentq(lambda m: nll(m, chs) - fm - 1.0, mh, mh+25) - mh
    sd = mh - brentq(lambda m: nll(m, chs) - fm - 1.0, mh-25, mh)
    f0 = nll(0.0, chs)
    asim0 = [(0.0, eu, ed) for _, eu, ed in chs]
    asim1 = [(1.0, eu, ed) for _, eu, ed in chs]
    def cls_o(mu):
        q = 0.0 if mu <= mh else max(0.0, nll(mu, chs) - (fm if mh >= 0 else f0))
        qA = max(0.0, nll(mu, asim0))
        sq, sqA = np.sqrt(q), np.sqrt(qA)
        if q <= qA: return (1 - norm.cdf(sq)) / max(1e-12, norm.cdf(sqA - sq))
        return (1 - norm.cdf((q+qA)/(2*sqA))) / max(1e-12, 1 - norm.cdf((q-qA)/(2*sqA)))
    mu95_o = brentq(lambda m: cls_o(m) - 0.05, 0.5, 40.0)
    mu95_e = brentq(lambda m: (1 - norm.cdf(np.sqrt(nll(m, asim0))))/0.5 - 0.05, 0.5, 40.0)
    mu_of_kc = lambda k: k**2 / (1.0 + BR_SM['c']*(k**2 - 1.0))
    f_phys = nll(max(0.0, mh), chs)
    k_start = 0.0 if mh <= 0 else np.sqrt(mh / (1.0 - BR_SM['c']*(mh - 1.0)))
    kc95_o = brentq(lambda k: nll(mu_of_kc(k), chs) - f_phys - 3.84146, k_start, 15.0)
    kc95_e = brentq(lambda k: nll(mu_of_kc(k), asim1) - 3.84146, 1.0, 15.0)
    print(f"  {label:44s}: mu={mh:+.2f} +{su:.2f}/-{sd:.2f} | CLs mu95={mu95_o:.2f} ({mu95_e:.2f} exp) | |kc|<{kc95_o:.2f} ({kc95_e:.2f} exp)")
    return mh, su, sd, mu95_o, mu95_e, kc95_o, kc95_e

ch_at_vh  = [(1.0, 5.4, 5.2)]
ch_at_vbf = [(18.0, 13.0, 13.0)]
ch_cm_vh  = [(7.7, 3.8, 3.5)]
ch_cm_tth = [(-1.6, 4.5, 4.5)]
ch_cm_bst = [(9.4, 20.3, 19.9)]
print("Direct H->c cbar validations & ATLAS+CMS combination:")
direct_cc_run("Val: CMS ttH alone (pub 7.8/8.7, 3.0/3.3)", ch_cm_tth)
direct_cc_run("Val: CMS VH+ttH (pub 9.32/5.64, 3.5/2.7)", ch_cm_vh + ch_cm_tth)
direct_cc_run("Val: ATLAS VH+VBF (pub 13/10, 4.7/3.9)", ch_at_vh + ch_at_vbf)
_, _, _, mu_cc5_o, mu_cc5_e, kc_dir5_o, kc_dir5_e = direct_cc_run("ATLAS+CMS Direct (all 5 channels)", ch_at_vh + ch_at_vbf + ch_cm_vh + ch_cm_tth + ch_cm_bst)
_, _, _, mu_cc4_o, mu_cc4_e, kc_dir4_o, kc_dir4_e = direct_cc_run("ATLAS+CMS Direct (Run 2 only, 4 ch)", ch_at_vh + ch_cm_vh + ch_cm_tth + ch_cm_bst)
assert kc_dir5_o < 3.45 and kc_dir4_o < 3.35 and kc_dir5_e < 2.68

# =============================================================================
# SECTION 6: GLOBAL MULTI-CHANNEL COMBINATIONS (SCENARIOS 1, 2A, 2B, 3A, 3B)
# =============================================================================
print("\n" + "=" * 78)
print("4. GLOBAL ATLAS + CMS 2026 COMBINATION (VALIDATED CONSERVATIVE 'sym' BASELINE)")
print("=" * 78)

p_sm, mo_sm, _ = pred32()
c2_sm_on = chi2_eval(p_sm, mo_sm, use_off=False, asym_mode="sym")
c2_sm_tot = chi2_eval(p_sm, mo_sm, use_off=True, asym_mode="sym")
print(f"SM Goodness-of-Fit: chi2(32 on-shell) = {c2_sm_on:.2f} (p = {1-chi2_dist.cdf(c2_sm_on, 32):.3f}); "
      f"+ off-shell = {c2_sm_tot:.2f} (p_33 = {1-chi2_dist.cdf(c2_sm_tot, 33):.3f})")

# Scenario 1: Single-parameter (both Observed & Expected SM Asimov!)
print("\n--- SCENARIO 1: Single-Parameter (all others = SM, B_BSM = 0) ---")
res1_obs = {}
for is_asim, tag in [(False, "Observed"), (True, "Expected")]:
    fo = F_OFF_EXP12 if is_asim else F_OFF_12
    print(f"  [{tag}]")
    for q, hm in [('u', 2000), ('d', 1000), ('s', 50), ('c', 5.0), ('e', 350)]:
        def f1(v):
            return chi2_eval(*pred32(**{f'k{q}': v})[:2], use_off=True, f_off=fo, asym_mode="sym", asimov=is_asim)
        if q == 'c':
            r1 = minimize_scalar(f1, bounds=(-3.0, 0.0), method="bounded")
            r2 = minimize_scalar(f1, bounds=(0.0, 3.0), method="bounded")
            f0, bx = (r1.fun, r1.x) if r1.fun < r2.fun else (r2.fun, r2.x)
            lo = brentq(lambda v: f1(v) - f0 - 3.84146, -hm, bx)
            hi = brentq(lambda v: f1(v) - f0 - 3.84146, bx, hm)
            if not is_asim: res1_obs[q] = (lo, hi)
            print(f"    kappa_c: best={bx:+.2f} (dchi2_SM={f1(1)-f0:.2f}), 95% CL = [{lo:+.2f}, {hi:+.2f}] "
                  f"| bar_kc = [{lo*M_RATIO_CMS['c']:+.3f}, {hi*M_RATIO_CMS['c']:+.3f}]")
        else:
            f0 = f1(0.0)
            hi = brentq(lambda v: f1(v) - f0 - 3.84146, 0.0, hm)
            lo = -brentq(lambda v: f1(-v) - f0 - 3.84146, 0.0, hm)
            if not is_asim: res1_obs[q] = (lo, hi)
            bs = f" | bar_k_{q} = [{lo*M_RATIO_CMS[q]:+.3f}, {hi*M_RATIO_CMS[q]:+.3f}]" if q in M_RATIO_CMS else ""
            print(f"    kappa_{q}: 95% CL = [{lo:+.2f}, {hi:+.2f}]{bs}")

SCALES = {'u': 1000.0, 'd': 500.0, 's': 20.0, 'c': 2.0, 'e': 200.0}

def profile_point(fix_dict, float_sm=False, cap_kV=True, use_off=True, resolved=True,
                  float_Bbsm=True, f_off=F_OFF_12, eps_qq={'u':1.0,'d':1.0,'s':1.0,'c':1.0},
                  include_vh_yuk=False, use_r3_vbf=True, asym_mode="sym", asimov=False):
    free_l = [q for q in ['u', 'd', 's', 'c', 'e'] if f'k{q}' not in fix_dict]
    idx_use = None if use_r3_vbf else np.array([i for i in range(32) if i != 29])
    def unpack(x):
        kw = dict(fix_dict); kw['eps_qq'] = eps_qq; kw['include_vh_yuk'] = include_vh_yuk
        i = 0
        for q in free_l:
            kw[f'k{q}'] = np.sqrt(max(0.0, x[i]))*SCALES[q] if q in ('u','d','e') else x[i]*SCALES[q]
            i += 1
        kw['kW'], kw['kZ'] = x[i], x[i+1]; i += 2
        if float_Bbsm: kw['B_bsm'] = x[i]; i += 1
        if float_sm:
            kw['kt'], kw['kb'], kw['ktau'], kw['kmu'] = x[i:i+4]; i += 4
            if not resolved: kw['kg'], kw['kgam'], kw['kZgam'] = x[i:i+3]; i += 3
        return kw
    bnds = [((0.0, 9.0) if q in ('u','d','e') else (-4.0, 4.0)) for q in free_l]
    kv_hi = 1.0 if cap_kV else 1.8
    bnds += [(0.5, kv_hi), (0.5, kv_hi)]
    if float_Bbsm: bnds.append((0.0, 0.6))
    if float_sm:
        bnds += [(0.4,1.8),(0.4,1.8),(0.4,1.8),(0.2,2.0)]
        if not resolved: bnds += [(0.3,1.8),(0.4,1.8),(0.2,2.5)]
    # Multi-start seeds covering both zero light-Yukawa and large-u/d valleys (essential in free-kV fits!)
    seeds_cfg = []
    if not cap_kV:
        for cs in ([0.95, -0.95] if 'c' in free_l else [None]):
            seeds_cfg.append((cs, 0.0, 0.0, 0.0))
            seeds_cfg.append((cs, 2.0 if 'u' in free_l else 0.0, 1.5 if ('u' not in free_l and 'd' in free_l) else 0.0, 0.0))
    else:
        for cs in ([0.85, -0.85] if 'c' in free_l else [None]):
            seeds_cfg.append((cs, 0.0, 0.0, 0.0))
    best_f, best_x = 1e18, None
    for cs, yu_s, yd_s, b_s in seeds_cfg:
        x0 = []
        for q in free_l:
            if q == 'c': x0.append(cs)
            elif q == 's': x0.append(0.05)
            elif q == 'u': x0.append(yu_s)
            elif q == 'd': x0.append(yd_s)
            else: x0.append(0.0)
        x0 += [0.99 if cap_kV else 1.08, 0.99 if cap_kV else 1.06]
        if float_Bbsm: x0.append(b_s)
        if float_sm:
            x0 += [0.94, 0.94, 0.93, 1.09]
            if not resolved: x0 += [0.99, 1.02, 1.48]
        r = minimize(lambda x: chi2_eval(*pred32(**unpack(x))[:2], idx=idx_use, use_off=use_off,
                                         f_off=f_off, asym_mode=asym_mode, asimov=asimov),
                     x0, method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-11, "gtol": 1e-7})
        if r.fun < best_f: best_f, best_x = r.fun, r.x
    return best_f, unpack(best_x)

def run_global_scenario(title, float_sm, cap_kV, use_off, resolved, asym_mode="sym", asimov=False):
    fo = F_OFF_EXP12 if asimov else F_OFF_12
    f0, kw0 = profile_point({}, float_sm=float_sm, cap_kV=cap_kV, use_off=use_off,
                            resolved=resolved, f_off=fo, asym_mode=asym_mode, asimov=asimov)
    sm_ref = chi2_eval(*pred32()[:2], use_off=use_off, f_off=fo, asym_mode=asym_mode, asimov=asimov)
    print(f"\n--- {title} ---")
    print(f"  Global min chi2 = {f0:.3f} (SM dchi2 = {sm_ref - f0:.2f}) | "
          f"best: kW={kw0['kW']:.3f}, kZ={kw0['kZ']:.3f}, kt={kw0.get('kt',1):.3f}, kb={kw0.get('kb',1):.3f}, "
          f"ku={kw0['ku']:.0f}, kc={kw0['kc']:+.2f}, B_bsm={kw0.get('B_bsm',0):.3f}")
    out = {}
    for q, (hmax, sym_neg) in [('u',(3400.0,True)), ('d',(1800.0,True)), ('s',(90.0,False)), ('c',(6.0,False)), ('e',(350.0,True))]:
        def dc(v):
            f, _ = profile_point({f'k{q}': v}, float_sm=float_sm, cap_kV=cap_kV, use_off=use_off,
                                 resolved=resolved, f_off=fo, asym_mode=asym_mode, asimov=asimov)
            return f - f0
        bv = kw0[f'k{q}']
        dc_check = dc(bv)
        assert dc_check > -0.02, f"Missed global min in {title} for {q}: dc({bv})={dc_check}"
        xlo, step = max(0.0, bv), hmax / 18.0
        xhi = xlo + step
        while xhi <= hmax and dc(xhi) < 3.84146: xlo = xhi; xhi += step
        hi95 = brentq(lambda v: dc(v) - 3.84146, xlo, xhi, xtol=hmax*2e-4)
        if sym_neg:
            lo95 = -hi95
        else:
            xhn = min(0.0, bv); xln = xhn - step
            while xln >= -hmax and dc(xln) < 3.84146: xhn = xln; xln -= step
            lo95 = brentq(lambda v: dc(v) - 3.84146, xln, xhn, xtol=hmax*2e-4)
        out[q] = (lo95, hi95)
        bs = f" | bar_k_{q} = [{lo95*M_RATIO_CMS[q]:+.3f}, {hi95*M_RATIO_CMS[q]:+.3f}]" if q in M_RATIO_CMS else ""
        print(f"  kappa_{q}: 95% CL = [{lo95:+.2f}, {hi95:+.2f}]{bs}")
    return f0, out

_, res2A = run_global_scenario("SCENARIO 2A (Obs): |kV|<=1, kt=kb=1, all light kq + B_BSM>=0 (matched to CMS 2607.23352)", False, True, True, True)
_, res2Ae = run_global_scenario("SCENARIO 2A (Exp SM Asimov): |kV|<=1, kt=kb=1", False, True, True, True, asimov=True)
_, res2B = run_global_scenario("SCENARIO 2B (Obs): |kV|<=1, ALL SM couplings (Resolved) + all light kq + B_BSM>=0", True, True, True, True)
_, res3A = run_global_scenario("SCENARIO 3A (Obs): Free kV, kt=kb=1 + off-shell (matched to CMS 2607.23352 All free)", False, False, True, True)
_, res3B = run_global_scenario("SCENARIO 3B (Obs): Free kV, ALL SM couplings (Resolved) + all light kq + B_BSM>=0 + off-shell", True, False, True, True)

# Assert genuine observed improvements on u, d, s over strongest published record (CMS 2607.23352:
# |kV|<=1: 2100, 860, 38; All free: 3000, 1600, 98), and verify kappa_c consistency with ATLAS 2608.07332 Table 8.
assert res1_obs['u'][1] < 1300 and res1_obs['d'][1] < 570 and res1_obs['s'][1] < 26
assert res2A['u'][1] < 1300 and res2A['d'][1] < 560 and res2A['s'][1] < 26
assert res2B['u'][1] < 1200 and res2B['d'][1] < 510 and res2B['s'][1] < 25
assert res3A['u'][1] < 1850 and res3A['d'][1] < 880 and res3A['s'][1] < 42
assert res3B['u'][1] < 2900 and res3B['d'][1] < 1450 and res3B['s'][1] < 66
assert res3B['c'][1] > 3.3  # Explicitly confirms Scen 3B kappa_c is looser than ATLAS 2608.07332 Table 8 Scen 3 (<3.3)

# =============================================================================
# SECTION 7: ATLAS 2608.07332 TABLES 5, 8, 9, 16, 19, 20 MATCHED kappa_c & RATIOS
# =============================================================================
print("\n" + "=" * 78)
print("5. ATLAS 2608.07332 TABLES 5 & 8 MATCHED kappa_c (OBS & EXP) & MODEL-INDEP. RATIOS")
print("=" * 78)

def run_atlas_matched_kc(lbl, res_f, cust, cap, fB, off, idx_use=None, asimov=False, f_off_use=None):
    fo = f_off_use if f_off_use is not None else (F_OFF_EXP12 if asimov else F_OFF_12)
    def _solve(fkc=None, warm=None):
        kv_hi = 1.0 if cap else 1.8
        bnds = [(0.5,kv_hi)] + ([] if cust else [(0.5,kv_hi)]) + [(0.4,1.8)]*3 + [(0.2,2.0)]
        x0 = [0.99 if cap else 1.02] + ([] if cust else [0.99 if cap else 1.02]) + [0.93,0.95,0.93,1.08]
        if not res_f: bnds += [(0.4,1.8),(0.4,1.8),(0.2,2.5)]; x0 += [0.99,1.02,1.45]
        if fB: bnds.append((0.0,0.6)); x0.append(0.0)
        if fkc is None: bnds.append((-6.0,6.0)); x0.append(1.5)
        def unp(x):
            i = 0; kw = {'ku':1.0,'kd':1.0,'ks':1.0,'ke':1.0}
            kw['kW'] = x[i]; i += 1
            kw['kZ'] = kw['kW'] if cust else x[i]
            if not cust: i += 1
            kw['kt'], kw['kb'], kw['ktau'], kw['kmu'] = x[i:i+4]; i += 4
            if not res_f: kw['kg'], kw['kgam'], kw['kZgam'] = x[i:i+3]; i += 3
            if fB: kw['B_bsm'] = x[i]; i += 1
            kw['kc'] = fkc if fkc is not None else x[i]
            return kw
        sts = [x0, [*x0[:-1], -1.5], [*x0[:-1], 0.1]] if fkc is None else ([warm] if warm is not None else [x0])
        best = (1e18, None, None)
        for s in sts:
            r = minimize(lambda x: chi2_eval(*pred32(**unp(x))[:2], idx=idx_use, use_off=off,
                                             f_off=fo, asym_mode="sym", asimov=asimov),
                         s, method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-10})
            if r.fun < best[0]: best = (r.fun, unp(r.x), r.x)
        return best
    f0, kw0, x0_opt = _solve(None); bc = kw0['kc']; w0 = x0_opt[:-1]
    hi = brentq(lambda v: _solve(v, warm=w0)[0] - f0 - 3.84146, max(abs(bc), 0.1), 8.0, xtol=1e-3)
    if not res_f:
        # In effective-loop models pred32 depends on kc strictly via kc^2: exact kc -> -kc symmetry
        assert abs(_solve(hi, warm=w0)[0] - _solve(-hi, warm=w0)[0]) < 1e-5
        lo = -hi
    else:
        lo = brentq(lambda v: _solve(v, warm=w0)[0] - f0 - 3.84146, -8.0, -max(abs(bc), 0.1), xtol=1e-3)
    print(f"  {lbl:54s}: kc in [{lo:+.2f}, {hi:+.2f}] (best={bc:+.2f})")
    return lo, hi, bc

# First verify ATLAS-only expected & observed reproduction of ATLAS 2608.07332 Tables 8 & 19:
print("ATLAS-only benchmark reproduction of 2608.07332 Tables 8 & 19 (13 Stage-0 + ATLAS NSBI H*->ZZ):")
run_atlas_matched_kc("AT-only Obs: Eff kW=kZ B=0 (T8 S1 <4.0)",         False, True,  False, False, False, idx_use=idx_at, asimov=False, f_off_use=_f_off_at_o)
run_atlas_matched_kc("AT-only Exp: Eff kW=kZ B=0 (T19 S1 <3.99)",       False, True,  False, False, False, idx_use=idx_at, asimov=True,  f_off_use=_f_off_at_e)
run_atlas_matched_kc("AT-only Obs: Eff kW=kZ<=1 B>=0 (T8 S2 <2.4)",     False, True,  True,  True,  False, idx_use=idx_at, asimov=False, f_off_use=_f_off_at_o)
run_atlas_matched_kc("AT-only Exp: Eff kW=kZ<=1 B>=0 (T19 S2 <2.59)",   False, True,  True,  True,  False, idx_use=idx_at, asimov=True,  f_off_use=_f_off_at_e)
run_atlas_matched_kc("AT-only Obs: Eff kW=kZ free B>=0+off (T8 S3 <3.3)",False, True, False, True,  True,  idx_use=idx_at, asimov=False, f_off_use=_f_off_at_o)
run_atlas_matched_kc("AT-only Exp: Eff kW=kZ free B>=0+off (T19 <3.85)",False, True,  False, True,  True,  idx_use=idx_at, asimov=True,  f_off_use=_f_off_at_e)

print("\nJoint ATLAS+CMS matched to ATLAS 2608.07332 Tables 5, 8, 16, 19, 20:")
kc_res_b0_o  = run_atlas_matched_kc("Obs: Res  sep kW,kZ  B=0 (ATLAS T5 <4.1)",             True,  False, False, False, False, asimov=False)
kc_res_b0_e  = run_atlas_matched_kc("Exp: Res  sep kW,kZ  B=0 (ATLAS T16 <4.2)",            True,  False, False, False, False, asimov=True)
kc_eff_b0_o  = run_atlas_matched_kc("Obs: Eff  sep kW,kZ  B=0 (ATLAS T5 <4.2)",             False, False, False, False, False, asimov=False)
kc_eff_b0_e  = run_atlas_matched_kc("Exp: Eff  sep kW,kZ  B=0 (ATLAS T16 <4.2)",            False, False, False, False, False, asimov=True)
kc_t8s1_o    = run_atlas_matched_kc("Obs: Eff  kW=kZ      B=0 (ATLAS T8 S1 <4.0)",          False, True,  False, False, False, asimov=False)
kc_t8s1_e    = run_atlas_matched_kc("Exp: Eff  kW=kZ      B=0 (ATLAS T19 S1 <3.99)",        False, True,  False, False, False, asimov=True)
kc_t8s2_o    = run_atlas_matched_kc("Obs: Eff  kW=kZ<=1   B>=0 (ATLAS T8 S2 <2.4)",         False, True,  True,  True,  False, asimov=False)
kc_t8s2_e    = run_atlas_matched_kc("Exp: Eff  kW=kZ<=1   B>=0 (ATLAS T19 S2 <2.59)",       False, True,  True,  True,  False, asimov=True)
kc_t8s3_o    = run_atlas_matched_kc("Obs: Eff  kW=kZ free B>=0+off (T8 S3 <3.3 / T20 <3.49)",False, True, False, True,  True,  asimov=False)
kc_t8s3_e    = run_atlas_matched_kc("Exp: Eff  kW=kZ free B>=0+off (T19 <3.85 / T20 <3.75)",False, True,  False, True,  True,  asimov=True)

# Leave-one-out diagnostic showing CMS VH(cc) (+1.9 sigma excess) pulls Table 8 S2/S3 obs limits above ATLAS
idx_no_cmvh = np.array([i for i in range(32) if i != 26])
print("Leave-one-out diagnostic (excluding CMS VH(cc) +1.9 sigma excess):")
run_atlas_matched_kc("Obs excl. CMS VH(cc): Eff kW=kZ<=1 B>=0",          False, True, True,  True, False, idx_use=idx_no_cmvh, asimov=False)
run_atlas_matched_kc("Obs excl. CMS VH(cc): Eff kW=kZ free B>=0+off",    False, True, False, True, True,  idx_use=idx_no_cmvh, asimov=False)

# Assert genuine observed improvements in B_BSM=0 fits, and honest reproduction of looser obs / tighter exp in T8 S2/S3
assert max(abs(kc_res_b0_o[0]), abs(kc_res_b0_o[1])) < 3.50 < 4.1
assert max(abs(kc_eff_b0_o[0]), abs(kc_eff_b0_o[1])) < 3.55 < 4.2
assert max(abs(kc_t8s1_o[0]),   abs(kc_t8s1_o[1]))   < 3.55 < 4.0
assert kc_t8s2_o[1] > 2.4 and kc_t8s2_e[1] < 2.25 < 2.59
assert kc_t8s3_o[1] > 3.3 and kc_t8s3_e[1] < 2.65 < 3.75

# Completely model-independent lambda ratios (exact cancellation of Gamma_H!)
def pred_lam(p):
    kgZ, ltg, lZg, lWZ, lgamZ, ltauZ, lbZ, lmuZ, lZgamZ, lcb, leZ100 = p
    ggF = kgZ**2
    vbf = (0.733*lWZ**2 + 0.267)*lZg**2; wh = lWZ**2*lZg**2
    ggzh = 2.456*lZg**2 + 0.456*ltg**2 - 1.903*lZg*ltg - 0.011*lbZ*lZg**2 + 0.003*ltg*lbZ*lZg
    zh = (0.761*lZg**2 + 0.123*ggzh)/0.884
    wWH, wZH = 1.373*0.6741, 0.884*0.6991
    vqq = (wWH*wh + wZH*zh)/(wWH+wZH); vh = (1.373*wh + 0.884*zh)/(1.373+0.884)
    tth = ltg**2
    th = (0.0743*(2.633*ltg**2 + 3.578*lWZ**2*lZg**2 - 5.211*ltg*lWZ*lZg)
        + 0.0152*(2.909*ltg**2 + 2.310*lWZ**2*lZg**2 - 4.220*ltg*lWZ*lZg))/0.0895
    lcZ2 = (lcb*lbZ)**2; leZ2 = (leZ100*100.0)**2
    br_ee4 = (0.85 + 0.10*vbf + 0.05*vh)*ggF*leZ2*BR_SM_EE*1e4
    return np.array([ggF, vbf*ggF, wh*ggF, zh*ggF, tth*ggF, th*ggF,
                     lgamZ**2, lWZ**2, ltauZ**2, lbZ**2, lmuZ**2, lZgamZ**2, lcZ2,
                     ggF, vbf*ggF, vqq*ggF, wh*ggF, zh*ggF, tth*ggF, th*ggF,
                     lbZ**2, lWZ**2, ltauZ**2, lgamZ**2, lZgamZ**2, lmuZ**2,
                     vh*ggF*lcZ2, tth*ggF*lcZ2, ggF*lcZ2, vbf*ggF*lcZ2, br_ee4, br_ee4])

p0_l = np.array([1.0, 0.88, 1.0, 1.0, 1.02, 0.93, 0.96, 1.1, 1.45, 2.0, 0.0])
bnds_l = [(0.5,1.5),(0.4,1.6),(0.5,1.6),(0.5,1.6),(0.5,1.6),(0.4,1.6),(0.4,1.6),(0.2,2.2),(0.2,2.6),(0.0,10.0),(0.0,5.0)]
rl0 = minimize(lambda p: chi2_eval(pred_lam(p), 1.0, use_off=False, asym_mode="sym"), p0_l, method="L-BFGS-B", bounds=bnds_l)
fl0 = rl0.fun
def _plam(idx_fix, val, ratio_to=None, asimov=False, r_ref=rl0):
    def f(q):
        v_ins = (val*q[ratio_to]/100.0) if ratio_to is not None else val
        return chi2_eval(pred_lam(np.insert(q, idx_fix, v_ins)), 1.0, use_off=False, asym_mode="sym", asimov=asimov) - r_ref.fun
    return minimize(f, np.delete(r_ref.x, idx_fix), method="L-BFGS-B",
                    bounds=[bnds_l[i] for i in range(11) if i != idx_fix]).fun

lcb_95   = brentq(lambda v: _plam(9, v) - 3.84146, rl0.x[9], 6.0, xtol=1e-3)
leZ_95   = brentq(lambda v: _plam(10, v/100.0) - 3.84146, 0.0, 400.0, xtol=0.05)
letau_95 = brentq(lambda v: _plam(10, v, ratio_to=5) - 3.84146, 0.0, 400.0, xtol=0.05)
lemu_95  = brentq(lambda v: _plam(10, v, ratio_to=7) - 3.84146, 0.0, 600.0, xtol=0.05)

rl0e = minimize(lambda p: chi2_eval(pred_lam(p), 1.0, use_off=False, asym_mode="sym", asimov=True),
                np.array([1.0,1.0,1.0,1.0,1.0,1.0,1.0,1.0,1.0,1.0,0.0]), method="L-BFGS-B", bounds=bnds_l)
lcb_95_e = brentq(lambda v: _plam(9, v, asimov=True, r_ref=rl0e) - 3.84146, 1.0, 6.0, xtol=1e-3)
leZ_95_e = brentq(lambda v: _plam(10, v/100.0, asimov=True, r_ref=rl0e) - 3.84146, 0.0, 400.0, xtol=0.05)

print(f"\nModel-independent coupling ratios (zero Gamma_H / kV / off-shell assumptions; chi2_min={fl0:.2f}/21 dof):")
print(f"  |kappa_c / kappa_b|   < {lcb_95:.2f} obs / {lcb_95_e:.2f} exp (best {rl0.x[9]:.2f}; vs ATLAS 2608.07332 T9 <3.8/3.5, ATLAS 2410.19611 <3.6/3.5)")
print(f"  |kappa_e / kappa_Z|   < {leZ_95:.1f} obs / {leZ_95_e:.1f} exp")
print(f"  |kappa_e / kappa_tau| < {letau_95:.1f}  (|y_e/y_tau| < {letau_95*0.511/1776.86:.4f})")
print(f"  |kappa_e / kappa_mu|  < {lemu_95:.1f}  (|y_e/y_mu|  < {lemu_95*0.511/105.658:.3f})")
assert lcb_95 < 3.4 < 3.6 and lcb_95_e < 2.6 < 3.5

# =============================================================================
# SECTION 8: SYSTEMATIC & ROBUSTNESS SENSITIVITY AUDIT (ON SCENARIO 1 & 3A)
# =============================================================================
print("\n" + "=" * 78)
print("6. SYSTEMATIC & ROBUSTNESS SENSITIVITY AUDIT")
print("=" * 78)

def _rob_s1(lbl, eps_qq={'u':1.0,'d':1.0,'s':1.0,'c':1.0}, include_vh_yuk=False, use_r3_vbf=True, asym_mode="sym"):
    idx_u = None if use_r3_vbf else np.array([i for i in range(32) if i != 29])
    res = {}
    for q, hm in [('u',2000),('d',1000),('s',50),('c',5.0)]:
        def f1(v): return chi2_eval(*pred32(**{f'k{q}':v,'eps_qq':eps_qq,'include_vh_yuk':include_vh_yuk})[:2],
                                    idx=idx_u, use_off=True, asym_mode=asym_mode)
        if q == 'c':
            r = minimize_scalar(f1, bounds=(0.0,3.0), method="bounded")
            res[q] = max(abs(brentq(lambda v: f1(v)-r.fun-3.84146, -hm, r.x)),
                         abs(brentq(lambda v: f1(v)-r.fun-3.84146, r.x, hm)))
        else:
            f0 = f1(0.0)
            res[q] = brentq(lambda v: f1(v) - f0 - 3.84146, 0.0, hm)
    print(f"  [Scen 1] {lbl:40s}: |ku|<{res['u']:6.1f}, |kd|<{res['d']:5.1f}, |ks|<{res['s']:4.1f}, |kc|<{res['c']:.2f}")

_rob_s1("Baseline (sym, eps_q=1.0, CMS25 masses)")
_rob_s1("PDF rapidity-corr (r_u=0.80, r_d=0.91)", eps_qq=EPS_PDF_RAP)
_rob_s1("Low acceptance (eps_q = 0.50)", eps_qq={'u':0.5,'d':0.5,'s':0.5,'c':0.5})
_rob_s1("Include t-channel qq'->WH,ZH Yukawa", include_vh_yuk=True)
_rob_s1("Run 2 only (exclude ATLAS VBF H->cc)", use_r3_vbf=False)
_rob_s1("Piecewise-asymmetric covariance", asym_mode="piecewise")

# Check off-shell theory correlation sensitivity (0%, 12%, 20%) on Scenario 3A!
for th_lbl, fo in [("0% uncorr", F_OFF_00), ("12% corr (baseline)", F_OFF_12), ("20% corr", F_OFF_20)]:
    if fo is F_OFF_12:
        print(f"  [Scen 3A] Off-shell theory {th_lbl:20s}: |ku|<{res3A['u'][1]:6.1f}, |kd|<{res3A['d'][1]:5.1f}, |ks|<{res3A['s'][1]:4.1f}")
        continue
    f0, _ = profile_point({}, float_sm=False, cap_kV=False, use_off=True, resolved=True, f_off=fo, asym_mode="sym")
    def _hi(q, hm):
        dc = lambda v: profile_point({f'k{q}':v}, float_sm=False, cap_kV=False, use_off=True, resolved=True, f_off=fo, asym_mode="sym")[0] - f0
        ref = res3A[q][1]
        xlo, xhi = 0.90*ref, 1.10*ref
        while dc(xlo) >= 3.84146: xlo *= 0.85
        while dc(xhi) <= 3.84146: xhi *= 1.15
        return brentq(lambda v: dc(v) - 3.84146, xlo, xhi, xtol=hm*5e-4)
    print(f"  [Scen 3A] Off-shell theory {th_lbl:20s}: |ku|<{_hi('u',2500):6.1f}, |kd|<{_hi('d',1200):5.1f}, |ks|<{_hi('s',60):4.1f}")

# Effective-kg flat direction verification (exact invariance when kg^2 absorbs qq->H and off-shell qq->H*->VV is omitted)
f_eff_0, _ = profile_point({'ku': 0.0}, float_sm=True, cap_kV=False, use_off=True, resolved=False, asym_mode="sym")
f_eff_3k, kw_3k = profile_point({'ku': 3000.0}, float_sm=True, cap_kV=False, use_off=True, resolved=False, asym_mode="sym")
print(f"\nEffective-kg degeneracy check (no off-shell qq->H*->VV): "
      f"dchi2(ku=3000 vs 0) = {f_eff_3k - f_eff_0:.2f} (kg drops to {kw_3k['kg']:.3f}, kZ rises to {kw_3k['kZ']:.3f})")
assert (f_eff_3k - f_eff_0) < 3.84146, "Expected flat direction in effective-kg without off-shell qq->H*->VV!"

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS AND VERIFICATIONS PASSED in {time.time() - T_START:.1f}s.")
print("=" * 78)
