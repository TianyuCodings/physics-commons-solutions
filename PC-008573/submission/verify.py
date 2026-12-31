#!/usr/bin/env python3
"""
Standalone verification script for PC-008573 (PC-8573):
"Relative speeds of nearby wide binaries in the low-acceleration regime"

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network, no external file I/O.
Reproduces and asserts every theorem, code/data audit, unified 3D RV likelihood,
error-aware 3D isotropy test (Theorem 3), global Newton-vs-QUMOND Bayes factor,
and 2D hidden-triple identifiability bound reported in SOLUTION.md.
"""
import math
import time
import numpy as np
from scipy.special import logsumexp, i0e
from scipy.stats import norm as snorm

t_start = time.time()

# Physical constants (IAU 2012/2015)
GM_SUN_SI = 1.3271244e20      # m^3 s^-2
AU_M = 1.495978707e11         # m
GM_AU_KMS2 = GM_SUN_SI / AU_M / 1e6  # 887.127867 AU (km/s)^2
A0_CANON = 1.2e-10            # m s^-2
A_EXT_ST = 2.1e-10            # m s^-2 (Saad & Ting 2026a fiducial external field)

# ==============================================================================
# EMBEDDED PUBLISHED DATA TABLES (Extracted verbatim from opened sources)
# ==============================================================================
# 1. C3PO 57 bound pairs (Saad & Ting 2026a, arXiv:2512.19652 / OJAp 10.33232/001c.172194)
#    Fields: (obj_a, inst, s_au, M_tot, v_sky_kms, ev_sky_kms, |vr|_kms, ev_r_kms,
#             r_err_bug_au, r_err_true_au, is_bad_dup_or_corrupt, is_unique_vs_other_cats)
C3PO_57 = [('DY_Binary_13_Star_A', 'VLT', 497.06, 2.46, 0.30418, 0.02355, 0.58137, 0.01955, 88026.2, 1.039, 0, 1), ('Star222b', 'Mage', 345.78, 2.088, 0.4395, 0.01685, 1.54665, 0.04292, 57369.8, 0.711, 0, 1), ('Star404-B', 'Mage', 1667.43, 2.524, 0.22712, 0.03127, 0.08529, 0.00542, 183666.52, 5.009, 0, 1), ('Star252b', 'Mage', 825.2, 1.746, 0.29241, 0.00488, 0.40488, 0.01291, 9043.76, 0.56, 0, 1), ('Star42-B', 'Mage', 446.05, 1.91, 0.4448, 0.01332, 0.38021, 0.10385, 30806.07, 0.627, 0, 1), ('DY_Binary_4_Star_B', 'VLT', 2108.21, 2.106, 0.23473, 0.00707, 0.22017, 0.0133, 12898.47, 1.678, 0, 1), ('DY_Binary_50_Star_A', 'VLT', 331.0, 1.683, 0.55186, 0.00517, 0.0, 0.02965, 6507.44, 0.162, 0, 1), ('DY_Binary_21_Star_B', 'VLT', 4177.45, 1.818, 0.20007, 0.01249, 3.00505, 0.03699, 15007.23, 4.348, 0, 0), ('Star306b', 'Mage', 6222.52, 2.164, 0.18356, 0.01112, 0.12811, 0.00556, 25468.11, 8.241, 0, 1), ('DY_Binary_33_Star_B', 'VLT', 103.22, 1.635, 1.27498, 0.00446, 0.18097, 0.00961, 5462.34, 0.057, 0, 1), ('Star214b', 'Mage', 129.34, 1.866, 1.34332, 0.00552, 0.86429, 0.03293, 3538.6, 0.067, 0, 1), ('Star36-B', 'Mage', 729.16, 1.696, 0.54165, 0.00736, 0.59009, 0.00148, 6777.7, 0.556, 0, 1), ('Star292b', 'Mage', 203.88, 2.186, 1.20855, 0.01719, 0.18036, 0.02277, 45181.79, 0.385, 0, 1), ('Star94-B', 'Mage', 1535.35, 1.984, 0.43712, 0.00913, 0.03178, 0.00567, 30768.03, 1.97, 0, 1), ('DY_Binary_30_Star_A', 'VLT', 571.06, 2.151, 0.74606, 0.01998, 0.22941, 0.0167, 62746.33, 1.235, 0, 1), ('Star68-B', 'Mage', 3006.63, 1.749, 0.29732, 0.01089, 0.0894, 0.06384, 26697.53, 3.625, 0, 1), ('Star54b', 'Mage', 4977.04, 2.315, 0.27626, 0.01253, 0.88041, 0.28128, 16797.23, 6.355, 0, 0), ('DY_Binary_16_Star_A', 'VLT', 899.88, 2.215, 0.61314, 0.00767, 4.7887, 0.42642, 12871.54, 0.649, 0, 1), ('Star286b', 'Mage', 1099.4, 2.03, 0.5338, 0.00804, 0.48051, 0.00938, 16798.09, 1.024, 0, 0), ('Star320b', 'Mage', 139.06, 1.964, 1.47985, 0.00416, 1.85049, 0.01385, 3393.11, 0.069, 1, 0), ('Star98-B', 'Mage', 732.83, 1.997, 0.65957, 0.01787, 0.58796, 0.00541, 43040.79, 1.331, 0, 1), ('Star28-B', 'Mage', 246.88, 2.035, 1.14776, 0.00692, 0.65417, 0.00535, 6350.96, 0.181, 0, 1), ('Star319a2', 'Mage', 139.06, 1.833, 1.47985, 0.00416, 1.39097, 0.00546, 3393.11, 0.069, 1, 0), ('Star322b', 'Mage', 139.06, 1.833, 1.47977, 0.00416, 0.93727, 0.00471, 3393.11, 0.069, 0, 0), ('Star240b', 'Mage', 99.23, 1.706, 1.77697, 0.00289, 0.42269, 0.00462, 1722.97, 0.034, 0, 1), ('DY_Binary_35_Star_A', 'VLT', 585.11, 2.313, 0.92052, 0.01154, 0.27304, 0.02108, 27365.01, 0.58, 0, 1), ('DY_Binary_3_Star_A', 'VLT', 3152.23, 2.241, 0.40264, 0.01599, 0.01105, 0.02469, 36531.39, 4.887, 0, 1), ('Star402-B', 'Mage', 297.37, 1.849, 1.18786, 0.00714, 1.229, 0.01375, 11047.52, 0.248, 0, 1), ('Star56-B', 'Mage', 700.65, 1.968, 0.81924, 0.01111, 1.88172, 0.00827, 26337.29, 0.93, 0, 1), ('Star300b', 'Mage', 544.71, 1.85, 1.02362, 0.00834, 0.58538, 0.01145, 14612.58, 0.485, 0, 1), ('Star64-B', 'Mage', 256.18, 1.688, 1.46747, 0.00561, 4.06295, 0.20881, 6607.92, 0.143, 0, 1), ('Star114B', 'Mage', 1246.32, 2.055, 0.73342, 0.00715, 0.37116, 0.00474, 9202.97, 0.74, 0, 1), ('Star34b', 'Mage', 379.33, 2.158, 1.47563, 0.01252, 0.15404, 0.00604, 10795.96, 0.386, 1, 0), ('DY_Binary_24_Star_B', 'VLT', 639.44, 1.675, 1.00135, 0.00473, 0.04361, 0.0061, 5145.64, 0.265, 0, 1), ('Star30b', 'Mage', 750.19, 2.509, 1.13643, 0.02411, 0.69626, 0.024, 70856.89, 1.909, 0, 1), ('Star66-B', 'Mage', 5779.56, 2.14, 0.38951, 0.01154, 0.79992, 0.00586, 26021.9, 7.271, 0, 0), ('Star34-B', 'Mage', 379.33, 1.96, 1.47563, 0.01252, 0.75326, 0.00273, 10795.96, 0.386, 0, 0), ('DY_Binary_17_Star_A', 'VLT', 3582.44, 2.404, 0.55001, 0.0116, 0.07051, 0.06643, 20767.21, 3.205, 0, 1), ('Star294b', 'Mage', 1964.69, 2.024, 0.68404, 0.00945, 0.24602, 0.00918, 15307.21, 2.179, 0, 1), ('DY_Binary_41_Star_A', 'VLT', 1023.33, 2.593, 1.07914, 0.03388, 0.3836, 0.04167, 108699.0, 3.395, 0, 1), ('DY_Binary_8_Star_A', 'VLT', 1276.09, 2.135, 0.87773, 0.00893, 0.81623, 0.0162, 20682.19, 1.132, 0, 1), ('DY_Binary_28_Star_B', 'VLT', 620.78, 2.061, 1.24488, 0.01126, 0.39502, 0.02222, 19789.37, 0.575, 0, 0), ('DY_Binary_43_Star_A', 'VLT', 4911.44, 2.169, 0.43095, 0.01484, 0.43257, 0.01039, 37639.05, 6.545, 0, 1), ('Star330b', 'Mage', 429.47, 1.605, 1.35292, 0.00533, 1.41153, 0.0079, 6406.19, 0.253, 0, 1), ('Star-216b', 'Mage', 1561.01, 1.894, 0.8757, 0.00453, 0.96972, 0.00815, 2992.31, 0.721, 0, 1), ('Star48-B', 'Mage', 783.02, 2.061, 1.31405, 0.01953, 1.47299, 0.00799, 57698.03, 1.395, 0, 1), ('Star38-B', 'Mage', 3307.75, 2.065, 0.65856, 0.01563, 0.0787, 0.01244, 46507.4, 5.237, 0, 1), ('Star290b', 'Mage', 20586.92, 2.289, 0.29249, 0.01203, 0.18207, 0.01283, 34358.59, 29.146, 0, 1), ('Star70-B', 'Mage', 1066.3, 1.706, 1.17924, 0.00444, 0.36633, 0.00312, 5673.28, 0.544, 0, 1), ('Star304b', 'Mage', 2734.9, 2.127, 0.83328, 0.00928, 0.25132, 0.01834, 12811.86, 2.687, 0, 0), ('DY_Binary_34_Star_B', 'VLT', 4935.35, 2.322, 0.66204, 0.00963, 0.35744, 0.00618, 25319.27, 5.211, 0, 0), ('Star90-B', 'Mage', 25156.36, 2.092, 0.27593, 0.01214, 0.49478, 0.01195, 46581.02, 39.558, 0, 0), ('DY_Binary_49_Star_A', 'VLT', 1210.26, 2.248, 1.41326, 0.01267, 0.83894, 0.02526, 41670.5, 1.913, 0, 1), ('DY_Binary_39_Star_A', 'VLT', 4421.83, 1.987, 0.79303, 0.00766, 0.55733, 0.04447, 16637.52, 3.867, 0, 1), ('Star22-B', 'Mage', 7555.4, 2.152, 0.63784, 0.02907, 0.79237, 0.00828, 134856.05, 20.198, 0, 1), ('Star40-B', 'Mage', 4885.11, 1.859, 1.07701, 0.01258, 0.27857, 0.01489, 52206.64, 7.536, 0, 1), ('DY_Binary_19_Star_B', 'VLT', 4541.35, 2.669, 1.76211, 0.03589, 0.81973, 0.025, 173091.89, 16.263, 0, 1)]

CHAE_ST36 = [(1, 4579.62, 9192.21, 3.644, 1.076, 1.076, 0.09991, 0.00834, 0.156, 0.04, 0.01772), (3, 19296.04, 47211.32, 33.638, 2.223, 2.223, 0.3739, 0.01922, 0.386, 0.051, 0.08193), (4, 3353.62, 23196.88, 4.55, 1.119, 1.119, 0.2397, 0.01067, 0.869, 0.061, 0.13654), (5, 2963.02, 53109.41, 5.164, 1.527, 1.527, 0.44068, 0.01858, 0.145, 0.057, 0.2512), (6, 19796.27, 85459.51, 56.286, 1.214, 1.214, 0.41397, 0.02791, 0.011, 0.072, 0.13831), (16, 3125.75, 40183.43, 5.628, 1.156, 1.156, 0.50652, 0.01716, 0.004, 0.072, 0.01957), (20, 3286.71, 4168.42, 1.755, 0.954, 0.954, 0.34001, 0.00557, 0.276, 0.1, 0.0192), (23, 19915.89, 29998.14, 25.63, 1.147, 1.147, 0.13883, 0.01009, 0.16, 0.048, 0.15467), (24, 24669.25, 7552.19, 16.909, 1.737, 1.737, 0.11957, 0.00666, 0.043, 0.033, 0.03671), (26, 4177.45, 15007.23, 4.348, 1.82, 1.82, 0.20007, 0.01249, 0.383, 0.073, 0.04613), (27, 16764.35, 9858.67, 14.57, 2.03, 2.03, 0.13503, 0.00756, 0.283, 0.041, 0.0266), (28, 16354.11, 21783.63, 20.076, 2.25, 2.25, 0.08268, 0.01298, 0.26, 0.094, 0.06033), (30, 9715.79, 42603.13, 16.489, 2.05, 2.05, 0.24894, 0.01504, 0.055, 0.058, 0.04739), (31, 7516.07, 6822.57, 4.512, 1.76, 1.76, 0.18671, 0.0051, 0.119, 0.081, 0.01651), (32, 13099.73, 26017.89, 15.732, 2.01, 2.01, 0.35127, 0.00979, 0.327, 0.042, 0.00694), (33, 30299.29, 18530.84, 36.839, 2.1, 2.1, 0.21559, 0.01064, 0.345, 0.06, 0.08099), (34, 4977.04, 16797.23, 6.355, 2.31, 2.31, 0.27626, 0.01253, 0.076, 0.057, 0.06111), (36, 6690.49, 11816.42, 4.626, 1.88, 1.88, 0.34621, 0.00637, 0.561, 0.082, 0.03985), (39, 11035.29, 10103.65, 9.086, 2.02, 2.02, 0.47403, 0.00571, 0.055, 0.046, 0.10487), (42, 7874.31, 3672.65, 4.18, 1.52, 1.52, 0.20503, 0.00504, 0.595, 0.082, 0.03185), (50, 4733.88, 9776.02, 3.217, 1.87, 1.87, 0.37668, 0.00711, 0.086, 0.062, 0.0311), (51, 4421.63, 21436.42, 4.584, 1.95, 1.95, 0.37303, 0.01014, 0.025, 0.072, 0.05534), (53, 4828.38, 28043.54, 6.045, 2.2, 2.2, 0.33863, 0.01324, 0.468, 0.017, 0.13238), (54, 4935.35, 25319.27, 5.211, 2.33, 2.33, 0.66204, 0.00963, 0.449, 0.004, 0.02312), (55, 3722.38, 1120.39, 1.679, 1.9661, 2.0, 0.3797, 0.00567, 0.464, 0.028, 0.01325), (56, 9085.83, 3911.87, 4.798, 1.84, 1.84, 0.17557, 0.00353, 0.254, 0.035, 0.06856), (57, 4175.29, 6669.98, 2.455, 2.1579, 2.0, 0.25541, 0.00655, 0.197, 0.013, 0.0132), (58, 12334.59, 3878.35, 6.089, 2.03, 2.03, 0.07582, 0.00473, 0.08, 0.003, 0.12085), (59, 5779.59, 26021.9, 7.271, 2.1403, 2.0, 0.38951, 0.01154, 0.861, 0.015, 0.06691), (60, 6747.69, 5122.76, 3.782, 2.5412, 2.0, 0.27311, 0.00503, 0.064, 0.012, 0.06895), (61, 8361.27, 19816.83, 7.472, 2.019, 2.019, 0.37534, 0.00934, 0.018, 0.006, 0.06525), (62, 7749.63, 15493.87, 6.297, 1.562, 1.562, 0.1743, 0.00749, 0.024, 0.009, 0.00614), (65, 5241.62, 14640.54, 4.68, 1.969, 1.969, 0.4372, 0.0079, 0.278, 0.022, 0.06599), (66, 10297.56, 2341.26, 8.027, 1.873, 1.873, 0.09944, 0.00666, 0.253, 0.052, 0.07662), (69, 8822.86, 4532.92, 4.253, 2.064, 2.064, 0.17784, 0.00585, 0.442, 0.034, 0.00815), (75, 4703.12, 4778.74, 2.663, 2.014, 2.014, 0.27663, 0.00423, 0.747, 0.021, 0.01082)]

HARPS_32 = [(1, 4827.78, 2.18, 0.3413, 0.0028, 0.468, 0.0168), (2, 767.07, 1.35, 0.4327, 0.0015, 1.136, 0.0413), (3, 4935.58, 2.22, 0.6589, 0.0021, 0.449, 0.0402), (4, 258.35, 1.73, 0.677, 0.0017, 0.769, 0.0134), (5, 3722.3, 1.85, 0.4313, 0.0011, 0.464, 0.0279), (6, 9083.86, 1.84, 0.2405, 0.0008, 0.254, 0.0354), (7, 283.09, 1.12, 0.8101, 0.0004, 1.278, 0.0414), (8, 1835.95, 1.0, 0.5089, 0.0005, 0.312, 0.0042), (9, 4174.97, 2.26, 0.2725, 0.0017, 0.197, 0.0134), (10, 1417.05, 2.03, 0.9664, 0.0011, 0.59, 0.017), (11, 621.4, 2.03, 1.2464, 0.0025, 0.407, 0.0153), (12, 12334.68, 2.03, 0.1301, 0.001, 0.08, 0.0401), (13, 1083.91, 1.92, 0.6746, 0.0017, 0.18, 0.3001), (14, 960.23, 1.95, 0.6749, 0.0024, 0.506, 0.0417), (15, 1225.33, 1.93, 0.8443, 0.0012, 0.245, 0.3), (16, 233.21, 1.66, 2.8713, 0.001, 0.687, 0.0291), (17, 379.51, 1.73, 1.4737, 0.0025, 0.372, 0.0028), (18, 755.14, 1.78, 1.5447, 0.001, 0.455, 0.0421), (19, 2024.97, 2.08, 0.0616, 0.0034, 0.347, 0.0149), (20, 133.32, 2.26, 4.1858, 0.0017, 1.313, 0.0104), (21, 1930.14, 1.09, 0.3289, 0.0003, 0.73, 0.0085), (22, 30.17, 1.44, 0.9718, 0.001, 0.24, 0.0014), (23, 1099.05, 2.02, 0.5293, 0.002, 0.594, 0.0425), (24, 5775.18, 2.18, 0.3821, 0.002, 0.861, 0.0146), (25, 1665.09, 2.29, 0.7493, 0.0066, 0.16, 0.0424), (26, 2734.95, 2.11, 0.8339, 0.0022, 0.13, 0.0036), (27, 663.82, 2.26, 2.1928, 0.0011, 0.052, 0.0256), (28, 3184.26, 2.46, 0.3909, 0.0052, 0.23, 0.3004), (29, 139.16, 1.93, 1.48, 0.0009, 1.083, 0.0339), (30, 196.34, 2.01, 2.159, 0.0017, 0.615, 0.0128), (31, 6747.21, 2.15, 0.3036, 0.0011, 0.064, 0.0122), (32, 499.85, 1.85, 1.2636, 0.0014, 1.185, 0.0318)]

# Chaname ESPRESSO 12 pairs (Pasquini+ 2026a Table 3 + Pasquini+ 2026b Table B.1 revised masses & GR+CB RV shifts for #1,#2,#5,#6,#11)
CHAN_12 = [(1, 15067.0, 2.32, 0.15734, 0.01205, 0.0676, 0.0453), (2, 13782.0, 2.25, 0.06398, 0.00473, 0.1380, 0.0409), (3, 54249.0, 1.93, 0.11372, 0.00496, 0.0137, 0.044), (4, 26789.0, 1.97, 0.23809, 0.00202, 0.0475, 0.0467), (5, 27096.0, 1.78, 0.25674, 0.0069, 0.0612, 0.0401), (6, 94840.0, 2.14, 0.0666, 0.00686, 0.0411, 0.0402), (7, 10475.0, 1.57, 0.98888, 0.02409, 0.1242, 0.0412), (8, 19202.0, 2.35, 0.12603, 0.00666, 0.2123, 0.0432), (9, 10965.0, 1.54, 0.21076, 0.0015, 0.0618, 0.0402), (10, 14434.0, 2.15, 0.35928, 0.0022, 0.1494, 0.0404), (11, 21693.0, 2.24, 0.38304, 0.04825, 0.4120, 0.0404), (12, 25157.0, 2.0, 0.29403, 0.01215, 0.53, 0.0401)]

MDWARF_24 = [(1, 229.0, 0.43, 1.1449, 0.0007, 0.331, 0.497), (2, 515.0, 1.07, 0.6329, 0.0007, 0.751, 0.083), (3, 235.0, 0.53, 0.16787, 0.0003, 0.54, 0.088), (4, 163.0, 0.39, 1.00984, 0.0004, 0.371, 0.09), (5, 150.0, 0.66, 0.76462, 0.0005, 0.349, 0.142), (6, 122.0, 0.79, 0.9446, 0.0004, 0.13, 0.136), (7, 1030.0, 0.76, 0.31742, 0.0006, 0.072, 0.204), (8, 5081.0, 0.8, 0.14975, 0.0007, 0.066, 0.4), (9, 113.0, 0.37, 0.99, 0.0003, 0.611, 0.289), (10, 2360.0, 0.67, 0.28636, 0.0004, 0.405, 0.249), (11, 229.0, 0.43, 0.91429, 0.0002, 0.029, 0.081), (12, 312.0, 0.86, 0.20002, 0.0004, 0.299, 0.107), (13, 388.0, 0.77, 0.72372, 0.0005, 0.301, 0.195), (14, 1522.0, 0.79, 0.63828, 0.0005, 0.449, 0.081), (15, 143.0, 1.07, 1.74606, 0.0003, 1.37, 0.161), (16, 87.0, 0.5, 0.68311, 0.0003, 1.64, 0.049), (17, 4868.0, 0.85, 0.15288, 0.0006, 0.01, 0.114), (18, 1007.0, 0.75, 0.68435, 0.0001, 0.362, 0.21), (19, 131.0, 0.63, 1.61829, 0.0004, 0.98, 0.385), (20, 168.0, 0.55, 0.94405, 0.0005, 0.7, 0.196), (21, 181.0, 0.55, 1.21926, 0.0006, 0.94, 0.095), (22, 187.0, 1.12, 1.0578, 0.0006, 0.56, 0.251), (23, 1469.0, 0.95, 0.31091, 0.0003, 0.123, 0.321), (24, 198.0, 0.47, 0.40941, 0.0006, 1.26, 0.593)]

CHAE26_LATEST_36 = [(1, 'A', 4581.0, 1.076, 0.09782, 0.015, 0.171, 0.07718), (3, 'A', 19322.0, 2.223, 0.33421, 0.015, 0.677, 0.10345), (5, 'A', 2975.0, 1.527, 0.44021, 0.015, 0.13, 0.08645), (16, 'A', 3125.0, 1.156, 0.50579, 0.015, 0.148, 0.09567), (20, 'A', 3288.0, 0.954, 0.33725, 0.015, 0.437, 0.11982), (23, 'A', 19865.0, 1.147, 0.10035, 0.015, 0.173, 0.08161), (24, 'A', 24684.0, 1.737, 0.12584, 0.015, 0.07, 0.0729), (25, 'L', 6524.0, 1.98, 0.58139, 0.015, 0.337, 0.1843), (26, 'L', 4181.0, 1.82, 0.19548, 0.015, 0.383, 0.09201), (27, 'L', 16772.0, 2.03, 0.13604, 0.015, 0.283, 0.0735), (30, 'L', 9723.0, 2.05, 0.25002, 0.015, 0.055, 0.08417), (31, 'L', 7518.0, 1.76, 0.18385, 0.015, 0.119, 0.15317), (32, 'L', 13101.0, 2.01, 0.35547, 0.015, 0.327, 0.09302), (33, 'L', 30340.0, 2.1, 0.23065, 0.015, 0.345, 0.18879), (34, 'L', 4972.0, 2.31, 0.27572, 0.015, 0.076, 0.07452), (36, 'L', 6695.0, 1.88, 0.35146, 0.015, 0.561, 0.16225), (38, 'L', 10968.0, 1.66, 0.20371, 0.015, 0.023, 0.13346), (39, 'L', 11055.0, 2.02, 0.47382, 0.015, 0.055, 0.09841), (42, 'L', 7870.0, 1.52, 0.19775, 0.015, 0.595, 0.14617), (45, 'L', 4710.0, 1.88, 0.40398, 0.015, 0.43, 0.1409), (50, 'L', 4731.0, 1.87, 0.37835, 0.015, 0.086, 0.12194), (51, 'L', 4426.0, 1.95, 0.37316, 0.015, 0.025, 0.09437), (53, 'H', 4839.0, 2.18, 0.32539, 0.015, 0.468, 0.04346), (54, 'H', 4933.0, 2.22, 0.66453, 0.015, 0.449, 0.0402), (55, 'H', 3722.0, 1.85, 0.51069, 0.015, 0.464, 0.04883), (56, 'H', 9075.0, 1.84, 0.19791, 0.015, 0.254, 0.05315), (57, 'H', 4174.0, 2.26, 0.25723, 0.015, 0.197, 0.04206), (58, 'H', 12310.0, 2.03, 0.0881, 0.015, 0.08, 0.04011), (59, 'H', 5786.0, 2.18, 0.38949, 0.015, 0.861, 0.04272), (60, 'H', 6755.0, 2.15, 0.27053, 0.015, 0.064, 0.04176), (61, 'M', 8370.0, 2.019, 0.37557, 0.015, 0.018, 0.05632), (62, 'M', 7750.0, 1.562, 0.17436, 0.015, 0.024, 0.05869), (65, 'M', 5247.0, 1.969, 0.44063, 0.015, 0.278, 0.14271), (66, 'S', 10311.0, 1.873, 0.204, 0.015, 0.253, 0.18832), (69, 'S', 8824.0, 2.064, 0.20446, 0.015, 0.442, 0.11132), (72, 'S', 2516.0, 2.027, 0.57063, 0.015, 0.292, 0.04554)]

# 2. C3PO HEALPix-mismatched rows (published Gaia DR3 source_id vs CSV ra/dec from c3po_wide_binaries.csv)
C3PO_HEALPIX_BAD = [
    ("Star320b/Star3192", 6409419145097654016, 317.60809, -54.57462, 6463958151650359040, 317.60666, -54.57384),
    ("Star34b/Star33a",   4666907516760096512, 225.90001, -27.84161, 4666907551119833984, 225.89847, -27.84315),
]

# 3. C3PO vs HARPS/ESPRESSO uncorrupted RV overlaps:
#    (c3po_obj, inst, ref_label, |c3po_rv|, c3po_sig, |ref_raw|, |ref_corr|, ref_raw_sig)
C3PO_RV_OVERLAPS = [
    ("DY_Binary_28_Star_B", "VLT",  "HARPS#11",       0.3950, 0.0222, 0.4170, 0.4070, 0.0153),
    ("DY_Binary_34_Star_B", "VLT",  "HARPS#3",        0.3574, 0.0062, 0.3690, 0.4490, 0.0036),
    ("Star286b",            "Mage", "HARPS#23",       0.4805, 0.0094, 0.5940, 0.5940, 0.0144),
    ("Star304b",            "Mage", "HARPS#26",       0.2513, 0.0183, 0.0700, 0.1300, 0.0036),
    ("Star319a2",           "Mage", "HARPS#29(dup1)", 1.3910, 0.0055, 1.0530, 1.0830, 0.0339),
    ("Star322b",            "Mage", "HARPS#29(dup2)", 0.9373, 0.0047, 1.0530, 1.0830, 0.0339),
    ("Star34-B",            "Mage", "HARPS#17",       0.7533, 0.0027, 0.4020, 0.3720, 0.0028),
    ("Star66-B",            "Mage", "HARPS#24",       0.7999, 0.0059, 0.9010, 0.8610, 0.0146),
    ("Star90-B",            "Mage", "Chan#12",        0.4948, 0.0120, 0.5100, 0.5300, 0.0032),
]

# 4. Pflamm-Altenburg (2025, arXiv:2509.01493) published 2-body QUMOND (GC - 1Msun - 1Msun) curves
#    extracted directly from published gnuplot vector PDFs (da-dz_banik*.pdf, collinear) and tb_angle_boost.pdf (9 kAU, 3D angle)
DZ_PA_SIMPLE = np.array([0.1, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 15.0, 20.0, 30.0, 50.0, 75.0, 500.0])
G_PA_SIMPLE  = np.array([1.0, 1.0066, 1.0248, 1.0486, 1.0848, 1.1211, 1.1584, 1.2026, 1.2308, 1.2645, 1.2947, 1.3215, 1.3460, 1.4037, 1.4615, 1.5117, 1.5357, 1.5544, 1.5600])
DZ_PA_MCG08  = np.array([0.1, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 15.0, 20.0, 30.0, 40.0, 50.0, 75.0, 500.0])
G_PA_MCG08   = np.array([1.0, 1.0000, 1.0030, 1.0161, 1.0409, 1.0731, 1.1090, 1.1459, 1.1820, 1.2159, 1.2470, 1.2760, 1.3010, 1.3610, 1.4210, 1.4730, 1.4930, 1.5041, 1.5160, 1.5200])
DZ_PA_STD    = np.array([0.1, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 15.0, 20.0, 30.0, 40.0, 50.0, 75.0, 500.0])
G_PA_STD     = np.array([1.0, 1.0000, 1.0000, 1.0000, 1.0020, 1.0050, 1.0111, 1.0200, 1.0309, 1.0439, 1.0570, 1.0700, 1.0831, 1.1181, 1.1559, 1.1920, 1.2059, 1.2140, 1.2229, 1.2300])
TH_PA_9KAU   = np.deg2rad(np.arange(0, 91, 10, dtype=float))
G_PA_9KAU_3D = np.array([1.2162, 1.2180, 1.2232, 1.2313, 1.2415, 1.2529, 1.2642, 1.2742, 1.2816, 1.2846])

def _dz2x(dz): return np.log10(GM_SUN_SI * 2.0 / (dz * 1e3 * AU_M)**2)
X_PA_SIMPLE, Y_PA_SIMPLE = _dz2x(DZ_PA_SIMPLE)[::-1], G_PA_SIMPLE[::-1]
X_PA_MCG08,  Y_PA_MCG08  = _dz2x(DZ_PA_MCG08)[::-1],  G_PA_MCG08[::-1]
X_PA_STD,    Y_PA_STD    = _dz2x(DZ_PA_STD)[::-1],    G_PA_STD[::-1]

# 5. Pittordis, Sutherland & Shepherd (2025, arXiv:2504.07569) Tables 2 & 3
PSS25_TABLE3 = [
    (1.25,  1.77, 2723, 53.2, 2724,  77.1),
    (1.77,  2.50, 2455, 70.6, 2456, 104.6),
    (2.50,  3.50, 1964, 48.9, 1966,  97.1),
    (3.50,  5.00, 1728, 40.9, 1731, 112.3),
    (5.00,  7.10, 1305, 54.3, 1312, 103.0),
    (7.10, 10.00,  990, 36.9, 1004,  65.9),
    (10.00,14.10,  720, 52.5,  747,  61.1),
    (14.10,20.00,  548, 66.3,  590,  83.0),
]
PSS25_TABLE2 = [
    (1.25,  1.77, 0.446, 0.353, 0.200, 0.87, 1.98),
    (1.77,  2.50, 0.415, 0.339, 0.246, 0.93, 2.24),
    (2.50,  3.50, 0.379, 0.331, 0.290, 1.00, 2.51),
    (3.50,  5.00, 0.349, 0.312, 0.340, 1.08, 2.88),
    (5.00,  7.10, 0.325, 0.287, 0.388, 1.17, 3.34),
    (7.10, 10.00, 0.292, 0.265, 0.442, 1.31, 3.85),
    (10.00,14.10, 0.262, 0.249, 0.489, 1.46, 4.42),
    (14.10,20.00, 0.231, 0.230, 0.539, 1.66, 5.16),
]

# 6. Shepherd, Sutherland & Pittordis (2026, arXiv:2612.01848) Tables 1-9 Not-Detectable fractions
SSP26_NONDET = {
    "PSS25_cuts":      {"Newton": (0.302, 0.352, 0.395), "Trans": (0.325, 0.381, 0.449), "MOND": (0.341, 0.391, 0.480)},
    "Hernandez23_cuts":{"Newton": (0.172, 0.151, 0.000), "Trans": (0.216, 0.235, 0.023), "MOND": (0.261, 0.310, 0.151)},
    "LongTerm_10yr":   {"Newton": (0.049, 0.050, 0.025), "Trans": (0.061, 0.062, 0.040), "MOND": (0.073, 0.074, 0.059)},
}

# ==============================================================================
# HELPER FUNCTIONS (HEALPix decoder, MOND EFE, 3D Orbital MC Bank & Likelihoods)
# ==============================================================================
def nest2ang(nside, ipix):
    npface = nside * nside
    face, ipf = divmod(ipix, npface)
    ix = iy = bit = 0
    tmp = ipf
    while tmp > 0:
        ix |= (tmp & 1) << bit
        iy |= ((tmp >> 1) & 1) << bit
        tmp >>= 2
        bit += 1
    jrll = (2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4)
    jpll = (1, 3, 5, 7, 0, 2, 4, 6, 1, 3, 5, 7)
    jrt, jpt, nl4 = ix + iy, ix - iy, 4 * nside
    jr = jrll[face] * nside - jrt - 1
    if jr < nside:
        nr, z, kshift = jr, 1.0 - (jr * jr) / (3.0 * nside * nside), 0
    elif jr > 3 * nside:
        nr = nl4 - jr
        z, kshift = (nr * nr) / (3.0 * nside * nside) - 1.0, 0
    else:
        nr, z, kshift = nside, (2 * nside - jr) * 2.0 / (3.0 * nside), (jr - nside) & 1
    jp = (jpll[face] * nr + jpt + 1 + kshift) // 2
    if jp > nl4: jp -= nl4
    if jp < 1: jp += nl4
    phi = (jp - 0.5 * (kshift + 1)) * (math.pi / (2.0 * nr))
    return math.degrees(phi) % 360.0, 90.0 - math.degrees(math.acos(max(-1.0, min(1.0, z))))

def ang_dist_deg(ra1, dec1, ra2, dec2):
    r1, d1, r2, d2 = map(math.radians, (ra1, dec1, ra2, dec2))
    return math.degrees(math.acos(max(-1.0, min(1.0, math.sin(d1)*math.sin(d2) + math.cos(d1)*math.cos(d2)*math.cos(r1-r2)))))

def mu_b(x, b):
    return x / (1.0 + x) if b == 1 else x / np.sqrt(1.0 + x**2)

def nu_b(y, b):
    if b == 1:
        return 0.5 + np.sqrt(0.25 + 1.0 / np.maximum(y, 1e-30))
    return np.sqrt(0.5 + np.sqrt(0.25 + 1.0 / np.maximum(y**2, 1e-30)))

def a_eff_buggy_st(aN, cos_th, a0, a_ext, b):
    a_tot = np.sqrt(aN**2 + a_ext**2 + 2.0*aN*a_ext*cos_th)
    mu_t = mu_b(a_tot / a0, b); mu_e = mu_b(a_ext / a0, b)
    inner = mu_t**2 * aN**2 + (mu_t - mu_e)**2 * a_ext**2 + 2.0*mu_t*(mu_t - mu_e)*aN*a_ext*cos_th
    return np.sqrt(np.maximum(inner, 0.0))

def a_eff_true_qumond(aN, cos_th, a0, g_N_ext, b):
    y_tot = np.sqrt(aN**2 + g_N_ext**2 + 2.0*aN*g_N_ext*cos_th) / a0
    nu_t = nu_b(y_tot, b); nu_e = nu_b(g_N_ext / a0, b)
    inner = nu_t**2 * aN**2 + (nu_t - nu_e)**2 * g_N_ext**2 + 2.0*nu_t*(nu_t - nu_e)*aN*g_N_ext*cos_th
    return np.sqrt(np.maximum(inner, 0.0))

def gamma_qumond_1b_mls(gN):
    y_tot = np.sqrt((gN / A0_CANON)**2 + 1.2**2)
    sy = np.sqrt(y_tot); em = np.exp(-sy)
    nu = 1.0 / (1.0 - em); kap = -0.5 * sy * em / (1.0 - em)
    return nu * (1.0 + kap / 3.0)

def gamma_mond_curve(gN, name):
    if name == "Newton": return np.ones_like(gN)
    if name == "QUMOND_1b_MLS": return gamma_qumond_1b_mls(gN)
    lg = np.log10(np.maximum(gN, 1e-15))
    if name == "QUMOND_2b_McG08":  return np.interp(lg, X_PA_MCG08,  Y_PA_MCG08)
    if name == "QUMOND_2b_Simple": return np.interp(lg, X_PA_SIMPLE, Y_PA_SIMPLE)
    if name == "QUMOND_2b_Std":    return np.interp(lg, X_PA_STD,    Y_PA_STD)
    raise ValueError(name)

def log_rice(v, mu, sig):
    z = (v * mu) / (sig * sig)
    return np.log(np.maximum(v, 1e-12) / (sig * sig)) - 0.5*((v - mu)/sig)**2 + np.log(np.maximum(i0e(z), 1e-300))

def log_folded_norm(v, mu, sig):
    c = -0.5 * math.log(2.0 * math.pi) - np.log(sig)
    return c + np.logaddexp(-0.5*((v - mu)/sig)**2, -0.5*((v + mu)/sig)**2)

def log_t5(res, sig):
    return -3.0 * np.log1p(0.2 * (res / sig)**2)

def build_bank(alpha_e, N_mc=25_000, seed=2026):
    rng = np.random.default_rng(seed)
    e = np.minimum(rng.beta(alpha_e + 1.0, 1.0, N_mc), 0.99)
    M_an = rng.uniform(0.0, 2.0*np.pi, N_mc)
    E = M_an + e*np.sin(M_an) + 0.5*e**2*np.sin(2.0*M_an)
    for _ in range(8):
        E -= (E - e*np.sin(E) - M_an) / (1.0 - e*np.cos(E))
    nu = 2.0 * np.arctan2(np.sqrt((1.0+e)/(1.0-e))*np.sin(E/2.0), np.cos(E/2.0))
    cos_i = rng.uniform(-1.0, 1.0, N_mc); sin_i = np.sqrt(1.0 - cos_i**2)
    om = rng.uniform(0.0, 2.0*np.pi, N_mc); phi = om + nu
    r_over_a = (1.0 - e**2) / (1.0 + e*np.cos(nu))
    sin_psi = np.sqrt(np.cos(phi)**2 + (cos_i*np.sin(phi))**2)
    g = r_over_a * sin_psi
    fac_p = np.sqrt(sin_psi / (1.0 + e*np.cos(nu)))
    u_r = np.abs(fac_p * sin_i * (np.cos(phi) + e*np.cos(om)))
    u_sky = np.hypot(-fac_p*(np.sin(phi) + e*np.sin(om)), fac_p*cos_i*(np.cos(phi) + e*np.cos(om)))
    m_fac = np.exp(rng.normal(0.0, 0.025, N_mc))
    return dict(u_sky=u_sky*m_fac, u_r=u_r*m_fac, u_sky_raw=u_sky, u_r_raw=u_r,
                sin_psi2=sin_psi**2, g=g, N=N_mc)

# ==============================================================================
# SECTION 1: THEOREM 1 & AUDIT OF SAAD & TING (2026a, arXiv:2512.19652 / OJAp 172194)
# ==============================================================================
print("=" * 78)
print("SECTION 1: THEOREM 1 & AUDIT OF SAAD & TING (2026a, C3PO, OJAp 172194)")
print("=" * 78)

def int_sqrt_1_plus_cu2(c):
    """Closed-form integral int_0^1 sqrt(1 + c u^2) du."""
    if c > 0.0:
        sc = math.sqrt(c)
        return 0.5 * (math.sqrt(1.0 + c) + math.asinh(sc) / sc)
    sc = math.sqrt(-c)
    return 0.5 * (math.sqrt(1.0 + c) + math.asin(sc) / sc)

cos_grid = np.linspace(-1.0, 1.0, 2001)
for b in (1, 2):
    xe = A_EXT_ST / A0_CANON
    mu_e = mu_b(xe, b)
    Le = 1.0 / (1.0 + xe**b)
    # Analytic deep-EFE eigenvalues (Theorem 1):
    A_perp_st = mu_e; A_par_st = mu_e * (1.0 + Le)
    A_perp_tr = 1.0 / mu_e; A_par_tr = 1.0 / (mu_e * (1.0 + Le))
    # Closed-form isotropic integrals over u = cos(theta) in [0,1]:
    iso_st = mu_e * int_sqrt_1_plus_cu2((1.0 + Le)**2 - 1.0)
    iso_tr = (1.0 / mu_e) * int_sqrt_1_plus_cu2((1.0 / (1.0 + Le))**2 - 1.0)
    # Numerical trapezoidal check at r = 50 kAU (M=2 Msun):
    aN50 = GM_SUN_SI * 2.0 / (50e3 * AU_M)**2
    g_N_ext = mu_e * A_EXT_ST
    num_st = float(np.trapezoid(a_eff_buggy_st(aN50, cos_grid, A0_CANON, A_EXT_ST, b), cos_grid) / (2.0 * aN50))
    num_tr = float(np.trapezoid(a_eff_true_qumond(aN50, cos_grid, A0_CANON, g_N_ext, b), cos_grid) / (2.0 * aN50))
    assert abs(iso_st - num_st) < 5e-4 and abs(iso_tr - num_tr) < 5e-4
    assert iso_st < 1.0 < iso_tr
    print(f"  Theorem 1 (b={b}): ST deep-EFE <a_eff/a_N> = {iso_st:.4f} (num {num_st:.4f}; A_perp={A_perp_st:.4f}, A_par={A_par_st:.4f})")
    print(f"                 True QUMOND    <a_eff/a_N> = {iso_tr:.4f} (num {num_tr:.4f}; A_perp={A_perp_tr:.4f}, A_par={A_par_tr:.4f})")

# HEALPix bit-decoding proof of C3PO astrometry mismatches
print("  C3PO Gaia DR3 HEALPix astrometry integrity audit:")
for lbl, id_a, ra_a, dec_a, id_b, ra_b, dec_b in C3PO_HEALPIX_BAD:
    rha, dha = nest2ang(4096, id_a >> 35); rhb, dhb = nest2ang(4096, id_b >> 35)
    da = ang_dist_deg(rha, dha, ra_a, dec_a); db = ang_dist_deg(rhb, dhb, ra_b, dec_b)
    assert max(da, db) > 9.0
    print(f"    {lbl:18s}: err_A = {da:5.2f} deg, err_B = {db:5.2f} deg")

# C3PO vs HARPS/ESPRESSO RV systematic floor & r_err inflation
c3po_rerr_rat = [x[8]/x[2] for x in C3PO_57]
rv_diffs = np.array([x[3] - x[5] for x in C3PO_RV_OVERLAPS])
rms_rv = float(np.sqrt(np.mean(rv_diffs**2))) * 1000.0
mike_diffs = np.array([x[3] - x[5] for x in C3PO_RV_OVERLAPS if x[1] == "Mage"])
rms_mike = float(np.sqrt(np.mean(mike_diffs**2))) * 1000.0
dup_spread = abs(1.3910 - 0.9373) * 1000.0
n_c3po_unb = sum(1 for x in C3PO_57 if math.hypot(x[4], x[6]) / math.sqrt(GM_AU_KMS2 * x[3] / x[2]) > math.sqrt(2))
n_c3po_clean_bound = sum(1 for x in C3PO_57 if x[10]==0 and math.hypot(x[4], x[6]) / math.sqrt(GM_AU_KMS2 * x[3] / x[2]) <= math.sqrt(2))
assert n_c3po_unb == 10 and n_c3po_clean_bound == 44
print(f"  C3PO 57 audit: median buggy r_err/r_obs = {np.median(c3po_rerr_rat):.2f} (max {np.max(c3po_rerr_rat):.1f}); "
      f"3D-unbound = {n_c3po_unb}/57; clean unique 3D-bound = {n_c3po_clean_bound}")
print(f"  C3PO vs HARPS/ESPRESSO RV RMS = {rms_rv:.1f} m/s (MIKE-only = {rms_mike:.1f} m/s; HD201247 self-dup spread = {dup_spread:.1f} m/s)")

# C3PO clean 3D-bound (N=44) log10(a0) re-inference: buggy vs true QUMOND EFE
bk_c3po = build_bank(1.0, 20_000, seed=77)
rng_c = np.random.default_rng(78)
cos_th_mc = rng_c.uniform(-1.0, 1.0, bk_c3po['N'])
log10_a0_grid = np.linspace(-12.0, -8.0, 41)
a0_grid = 10.0**log10_a0_grid
c3po_bound44 = [x for x in C3PO_57 if x[10]==0 and math.hypot(x[4], x[6]) / math.sqrt(GM_AU_KMS2 * x[3] / x[2]) <= math.sqrt(2)]

print("  C3PO clean 3D-bound (N=44) log10(a0) posterior (buggy inverted EFE vs true QUMOND EFE):")
for b in (1, 2):
    d2_vals = {}
    for mode in ("buggy_st", "true_qumond"):
        logL = np.zeros_like(log10_a0_grid)
        for x in c3po_bound44:
            s_au, M, vs_k, evs_k, vr_k, evr_k = x[2], x[3], x[4], x[5], x[6], x[7]
            vc = math.sqrt(GM_AU_KMS2 * M / s_au)
            aN_mc = (GM_SUN_SI * M / (s_au * AU_M)**2) * bk_c3po['sin_psi2']
            vs_o, vr_o = vs_k / vc, vr_k / vc
            sig_s = max(evs_k / vc, 0.02); sig_r = max(math.hypot(evr_k, 0.020) / vc, 0.02)
            for ia, a0 in enumerate(a0_grid):
                if mode == "buggy_st":
                    gam_mc = a_eff_buggy_st(aN_mc, cos_th_mc, a0, A_EXT_ST, b) / aN_mc
                else:
                    gam_mc = a_eff_true_qumond(aN_mc, cos_th_mc, a0, mu_b(A_EXT_ST/a0, b)*A_EXT_ST, b) / aN_mc
                sg = np.sqrt(gam_mc)
                ll_s = -0.5 * ((vs_o - sg * bk_c3po['u_sky']) / sig_s)**2
                ll_r = np.logaddexp(log_t5(vr_o - sg * bk_c3po['u_r'], sig_r),
                                    log_t5(vr_o + sg * bk_c3po['u_r'], sig_r))
                logL[ia] += logsumexp(ll_s + ll_r) - math.log(bk_c3po['N'])
        logP = logL - logsumexp(logL); cdf = np.cumsum(np.exp(logP))
        med = float(np.interp(0.5, cdf, log10_a0_grid))
        p_lt = float(np.interp(math.log10(A0_CANON), log10_a0_grid, cdf))
        d2 = 2.0 * float(np.interp(math.log10(A0_CANON), log10_a0_grid, logL) - logL[0])
        d2_vals[mode] = d2
        print(f"    b={b} {mode:12s}: med log10(a0)={med:6.2f}, P(a0<1.2e-10)={p_lt*100:5.1f}%, 2ln[L(a0_can)/L(Newton)]={d2:+6.2f}")
    if b == 1:
        assert d2_vals["buggy_st"] < -3.0 and abs(d2_vals["true_qumond"]) < 1.2
    else:
        assert d2_vals["buggy_st"] < 0.0 and abs(d2_vals["true_qumond"]) < 0.6
    assert d2_vals["true_qumond"] > d2_vals["buggy_st"]  # Fixing inverted EFE eliminates artificial rejection!

# ==============================================================================
# SECTION 2: THEOREM 2 & AUDIT OF SAAD & TING (2026b, arXiv:2603.11015 / OJAp 170182)
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 2: THEOREM 2 & AUDIT OF SAAD & TING (2026b, Chae 36, OJAp 170182)")
print("=" * 78)

bk12 = build_bank(1.2, 40_000, seed=123)
u3_mc = np.hypot(bk12['u_sky_raw'], bk12['u_r_raw'])
mean_opik = float(np.mean(u3_mc)); med_opik = float(np.median(u3_mc))
w_bpl = bk12['g']**0.6; w_bpl /= np.sum(w_bpl)
mean_bpl = float(np.sum(w_bpl * u3_mc))
idx_u = np.argsort(u3_mc); med_bpl = float(u3_mc[idx_u[np.searchsorted(np.cumsum(w_bpl[idx_u]), 0.5)]])
assert mean_bpl < mean_opik and med_bpl < med_opik
print(f"  Theorem 2B (alpha_e=1.2): Opik E[nu3D]={mean_opik:.4f} (med={med_opik:.4f}) -> "
      f"BPL(g^0.6) E[nu3D]={mean_bpl:.4f} (med={med_bpl:.4f}), shift = {(mean_bpl/mean_opik-1)*100:+.2f}% "
      f"=> inferred gamma shifts UP by ~{(mean_opik/mean_bpl)**2-1:+.1%}!")

# Chae ST36 r_err inflation statistics
st_rerr_rat = [x[2]/x[1] for x in CHAE_ST36]
st_true_rat = [x[3]/x[1] for x in CHAE_ST36]
st_infl = [x[2]/x[3] for x in CHAE_ST36]
st_dvplx = [x[10]*1000.0 for x in CHAE_ST36]
assert abs(np.median(st_infl) - 2085.0) < 20.0
print(f"  Chae ST36 r_err bug: median buggy/r_obs={np.median(st_rerr_rat):.2f} (frac>1: {np.mean(np.array(st_rerr_rat)>1)*100:.1f}%), "
      f"true={np.median(st_true_rat)*100:.4f}%, median inflation={np.median(st_infl):.1f}x, median v_sys plx dv={np.median(st_dvplx):.1f} m/s")

# Reproduce buggy vs fixed forward-model gamma on Chae ST36 (Student-t5 RV likelihood)
rng_st = np.random.default_rng(456)
M_st = 35_000
us_s, ur_s, gs_s = bk12['u_sky'][:M_st], bk12['u_r'][:M_st], bk12['g'][:M_st]
log_a_mc = rng_st.uniform(-1.0, 2.5, M_st)
z_norm_st = rng_st.normal(0.0, 1.0, M_st)
a_rat_mc = np.exp(log_a_mc)
rp_rat_mc = a_rat_mc * gs_s
inv_sq_rp = 1.0 / np.sqrt(np.maximum(rp_rat_mc, 1e-6))
gam_st = np.linspace(0.5, 2.5, 61)
st_meds = {}

for mode in ("geom_exact_rperp", "bpl_exact_rperp", "bpl_5pct_rerr", "bpl_buggy_rerr", "bpl_buggy_plus_plx"):
    logL = np.zeros_like(gam_st)
    for x in CHAE_ST36:
        cid, s_au, r_bug, r_tr, M_tr, M_st_v, v_sky, ev_sky, vr, vr_sig, dv_plx = x
        vc = math.sqrt(GM_AU_KMS2 * M_tr / s_au)
        vs_o, vr_o = v_sky / vc, vr / vc
        sig_s = math.hypot(ev_sky, 0.015 * vc) / vc
        if mode == "bpl_buggy_plus_plx": sig_s = math.hypot(sig_s, dv_plx / vc)
        sig_r = math.hypot(vr_sig, 0.020) / vc
        if mode == "geom_exact_rperp":
            lw = np.zeros(M_st); usb, urb = us_s, ur_s
        elif mode == "bpl_exact_rperp":
            in_r = (gs_s >= math.exp(-2.5)) & (gs_s <= math.exp(1.0))
            lw = np.where(in_r, -0.6*np.logaddexp(0.0, np.log((s_au/np.maximum(gs_s,1e-9))/5000.0)), -1e9)
            usb, urb = us_s, ur_s
        elif mode == "bpl_5pct_rerr":
            # Importance sampling in r_proj_ratio ~ N(1, rf) with Jacobian d(log a) = d(r_proj)/r_proj
            rf = max(0.05 * s_au, r_tr) / s_au
            rp_loc = np.clip(1.0 + rf * z_norm_st, 0.05, 5.0)
            a_loc = rp_loc / np.maximum(gs_s, 1e-9)
            in_r = (a_loc >= math.exp(-1.0)) & (a_loc <= math.exp(2.5))
            lw = np.where(in_r, -np.log(rp_loc) - 0.6*np.logaddexp(0.0, np.log((s_au*a_loc)/5000.0)), -1e9)
            inv_sq_loc = 1.0 / np.sqrt(rp_loc)
            usb, urb = us_s * inv_sq_loc, ur_s * inv_sq_loc
        else:
            rf = r_bug / s_au
            lw = -0.6*np.logaddexp(0.0, np.log((s_au*a_rat_mc)/5000.0)) - 0.5*((1.0 - rp_rat_mc)/rf)**2
            usb, urb = us_s * inv_sq_rp, ur_s * inv_sq_rp
        lw -= logsumexp(lw)
        keep = lw > (np.max(lw) - 16.0)
        lwk, usk, urk = lw[keep], usb[keep], urb[keep]
        sg = np.sqrt(gam_st)[:, None]
        lls = -0.5*((vs_o - sg*usk[None,:])/sig_s)**2
        llr = np.logaddexp(log_t5(vr_o - sg*urk[None,:], sig_r), log_t5(vr_o + sg*urk[None,:], sig_r))
        logL += logsumexp(lwk[None,:] + lls + llr, axis=1)
    logP = logL - np.log(gam_st); logP -= logsumexp(logP); cdf = np.cumsum(np.exp(logP))
    med, p16, p84 = np.interp([0.5, 0.16, 0.84], cdf, gam_st)
    st_meds[mode] = float(med)
    print(f"    {mode:22s}: gamma = {med:.2f} [{p16:.2f}, {p84:.2f}], P(gamma<1)={float(np.interp(1.0, gam_st, cdf)):.4f}")

assert st_meds["bpl_exact_rperp"] > st_meds["geom_exact_rperp"]  # Zero-r_err BPL shifts UP!
assert st_meds["bpl_5pct_rerr"]   > st_meds["geom_exact_rperp"]  # Fixed 5% r_err shifts UP!
assert st_meds["bpl_buggy_rerr"]  < st_meds["bpl_5pct_rerr"] - 0.65  # Buggy r_err causes massive collapse!

# ==============================================================================
# SECTION 3: UNIFIED DEDUPLICATED 3D RV META-CATALOG (CORE 95 & FULL 139)
#            + THEOREM 3 (ERROR-AWARE 3D ISOTROPY AUDIT) + GLOBAL MODEL COMPARISON
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3: UNIFIED 3D RV META-CATALOG (CORE 95 & FULL 139) & 3D ISOTROPY AUDIT")
print("=" * 78)

# Verify cross-catalog overlap Chae#38 (LCO) == Chan#9 (ESPRESSO, TYC 752-1389-1/1649-1) via HEALPix
ra38a, dec38a = nest2ang(4096, 3158926322836178816 >> 35)
ra38b, dec38b = nest2ang(4096, 3158878734598549376 >> 35)
sep38_a = ang_dist_deg(ra38a, dec38a, 104.52843, 10.64266) * 3600.0
sep38_b = ang_dist_deg(ra38b, dec38b, 104.54791, 10.60863) * 3600.0
assert sep38_a < 52.0 and sep38_b < 52.0  # within 1 Gaia DR3 HEALPix level-12 pixel (51.5 arcsec)
print(f"  Cross-catalog dedup check: Chae#38 (LCO) == Chan#9 (ESPRESSO, TYC 752-1389-1/1649-1), "
      f"HEALPix sep = ({sep38_a:.1f}\", {sep38_b:.1f}\") -> retaining multi-epoch ESPRESSO Chan#9.")

def make_rec(uid, src, s_au, M, v_sky, ev_sky, vr, ev_r, flags=None):
    vc = math.sqrt(GM_AU_KMS2 * M / s_au)
    v3d = math.hypot(v_sky, vr)
    return dict(uid=uid, src=src, s_au=s_au, M=M, v_sky=v_sky, ev_sky=ev_sky, vr=vr, ev_r=ev_r,
                v_3d=v3d, v_c=vc, nu_3d=v3d/vc, aN_proj=GM_SUN_SI*M/(s_au*AU_M)**2, flags=flags or set())

harps_cat = [make_rec(f"HARPS#{r[0]}", "HARPS", r[1], r[2], r[3], r[4], r[5], r[6], {"unb"} if r[0]==24 else None) for r in HARPS_32]
chan_cat  = [make_rec(f"Chan#{r[0]}",  "Chaname", r[1], r[2], r[3], r[4], r[5], r[6], {"unb"} if r[0] in (7,11,12) else None) for r in CHAN_12]
md_cat    = [make_rec(f"Md#{r[0]}",    "Mdwarf", r[1], r[2], r[3], r[4], r[5], r[6]) for r in MDWARF_24]
chae_all36 = [make_rec(f"Chae#{r[0]}", f"Chae26({r[1]})", r[2], r[3], r[4], r[5], r[6], r[7], {"TWHya"} if r[0]==42 else None) for r in CHAE26_LATEST_36]
chae_uniq27 = [x for x in chae_all36 if x['src'] != "Chae26(H)" and x['uid'] != "Chae#38"]
chae_no359 = [x for x in chae_all36 if x['uid'] not in ("Chae#3", "Chae#59")]
c3po_uniq44 = [make_rec(x[0], f"C3PO({x[1]})", x[2], x[3], x[4], x[5], x[6],
                        math.hypot(x[7], 0.185 if x[1]=="Mage" else 0.025))
               for x in C3PO_57 if x[11] == 1]

core95 = harps_cat + chan_cat + md_cat + chae_uniq27
full139 = core95 + c3po_uniq44
assert len(chae_uniq27) == 27 and len(core95) == 95 and len(full139) == 139
core_hi = [x for x in core95 if x['aN_proj'] >= 1e-9]
core_lo = [x for x in core95 if x['aN_proj'] < 1e-9]
pasq_lo = [x for x in (harps_cat + chan_cat + md_cat) if x['aN_proj'] < 1e-9]
full_hi = [x for x in full139 if x['aN_proj'] >= 1e-9]
full_lo = [x for x in full139 if x['aN_proj'] < 1e-9]
assert len(core_hi) == 47 and len(core_lo) == 48 and len(pasq_lo) == 23 and len(full_hi) == 84 and len(full_lo) == 55

# Orbit banks (used by both Theorem 3 isotropy null and unified 3D likelihood)
bk08 = build_bank(0.8, 25_000, seed=101)
bk10 = build_bank(1.0, 25_000, seed=102)
bk12_u = build_bank(1.2, 25_000, seed=103)

def get_bk(s_au, fixed_th=False):
    if fixed_th: return bk10
    return bk08 if s_au < 1000.0 else (bk10 if s_au < 3000.0 else bk12_u)

# Theorem 3: Error-aware 3D velocity isotropy test (per-pair v_r and v_sky errors in null)
def isotropy_null_mc(grp, bk_mode="bk12_raw", sky_noise="2D", gamma_mode=1.0, bpl_weight=False,
                     N_sim=200_000, seed=42, top_k=0):
    rng = np.random.default_rng(seed)
    N = len(grp)
    vr_obs = np.array([x['vr'] / x['v_c'] for x in grp])
    vs_obs = np.array([x['v_sky'] / x['v_c'] for x in grp])
    R_obs = float(np.sum(vr_obs**2) / np.sum(vs_obs**2))
    sr = np.array([x['ev_r'] / x['v_c'] for x in grp])
    ss = np.array([x['ev_sky'] / x['v_c'] for x in grp])

    if not bpl_weight and bk_mode in ("bk12_raw", "bk10_raw") and isinstance(gamma_mode, (int, float)):
        bk = bk12_u if bk_mode == "bk12_raw" else bk10
        idx = rng.integers(0, bk['N'], size=(N_sim, N))
        sg = math.sqrt(float(gamma_mode))
        ur_t = sg * bk['u_r_raw'][idx]
        us_t = sg * bk['u_sky_raw'][idx]
        u_r2_bar = float(np.mean(bk['u_r_raw']**2))
        u_s2_bar = float(np.mean(bk['u_sky_raw']**2))
        c_sky = 0.0 if sky_noise == "none" else (2.0 if sky_noise == "2D" else 1.0)
        analytic_rat = (float(gamma_mode)*u_r2_bar + (0.0 if sky_noise == "none" else float(np.mean(sr**2)))) / \
                       (float(gamma_mode)*u_s2_bar + c_sky*float(np.mean(ss**2)))
    else:
        ur_t = np.empty((N_sim, N), dtype=np.float64)
        us_t = np.empty((N_sim, N), dtype=np.float64)
        use_mfac = bk_mode.endswith("mfac")
        for j, x in enumerate(grp):
            bk = get_bk(x['s_au']) if bk_mode.startswith("hwang") else (bk10 if bk_mode.startswith("bk10") else bk12_u)
            ur_arr = bk['u_r'] if use_mfac else bk['u_r_raw']
            us_arr = bk['u_sky'] if use_mfac else bk['u_sky_raw']
            if bpl_weight:
                lw = -0.6 * np.logaddexp(0.0, np.log((x['s_au'] / np.maximum(bk['g'], 1e-6)) / 5000.0))
                lw -= logsumexp(lw)
                cdf = np.cumsum(np.exp(lw)); cdf[-1] = 1.0
                idx = np.searchsorted(cdf, rng.random(N_sim))
            else:
                idx = rng.integers(0, bk['N'], size=N_sim)
            if isinstance(gamma_mode, (int, float)):
                sg = math.sqrt(float(gamma_mode))
            else:
                sg = np.sqrt(gamma_mond_curve(x['aN_proj'] * bk['sin_psi2'][idx], gamma_mode))
            ur_t[:, j] = sg * ur_arr[idx]
            us_t[:, j] = sg * us_arr[idx]
        analytic_rat = float('nan')

    if sky_noise == "none":
        vr_sim, vs_sim = ur_t, us_t
    else:
        vr_sim = ur_t + rng.normal(0.0, 1.0, size=(N_sim, N)) * sr[None, :]
        if sky_noise == "2D":
            ex = rng.normal(0.0, 1.0, size=(N_sim, N)) * ss[None, :]
            ey = rng.normal(0.0, 1.0, size=(N_sim, N)) * ss[None, :]
            vs_sim = np.hypot(us_t + ex, ey)
        elif sky_noise == "1D_abs":
            vs_sim = np.abs(us_t + rng.normal(0.0, 1.0, size=(N_sim, N)) * ss[None, :])
        else:
            raise ValueError(sky_noise)

    sum_vr2 = np.sum(vr_sim**2, axis=1)
    sum_vs2 = np.sum(vs_sim**2, axis=1)
    R_mc = sum_vr2 / sum_vs2
    p_R = float(np.mean(R_mc >= R_obs))
    out = dict(R_obs=R_obs, R_mean=float(np.mean(R_mc)), R_med=float(np.median(R_mc)),
               mc_rat=float(np.mean(sum_vr2)/np.mean(sum_vs2)), analytic_rat=analytic_rat,
               p_R=p_R, se_R=math.sqrt(p_R*(1.0 - p_R)/N_sim))

    if top_k > 0:
        nu3d_sim = np.hypot(vr_sim, vs_sim)
        frac_r_sim = np.abs(vr_sim) / np.maximum(nu3d_sim, 1e-12)
        topk_idx = np.argpartition(nu3d_sim, -top_k, axis=1)[:, -top_k:]
        rows = np.arange(N_sim)[:, None]
        topk_frac = frac_r_sim[rows, topk_idx]
        obs_topk = sorted(grp, key=lambda z: -z['nu_3d'])[:top_k]
        min_obs = min(z['vr'] / z['v_3d'] for z in obs_topk)
        mean_obs = float(np.mean([z['vr'] / z['v_3d'] for z in obs_topk]))
        p_min = float(np.mean(np.min(topk_frac, axis=1) >= min_obs))
        p_mean = float(np.mean(np.mean(topk_frac, axis=1) >= mean_obs))
        p_hi = float(np.mean(frac_r_sim[nu3d_sim > 1.0] >= min_obs))
        out.update(min_obs=min_obs, mean_obs=mean_obs, p_top_min=p_min, p_top_mean=p_mean, p_hi=p_hi)
    return out

N_ISO_MC = 200_000
print(f"  Theorem 3 Error-Aware 3D Isotropy Audit (N_sim={N_ISO_MC:,}, 2D sky + 1D RV Gaussian errors in null):")
rho0_th = float(np.mean(bk10['u_r_raw']**2) / np.mean(bk10['u_sky_raw']**2))
u_r2_b = float(np.mean(bk12_u['u_r_raw']**2)); u_s2_b = float(np.mean(bk12_u['u_sky_raw']**2))
assert abs(rho0_th - 0.5) < 0.01 and abs(u_r2_b/u_s2_b - 0.495) < 0.01
print(f"    Noiseless sin(psi)-coupled rho_0 = E[u_r^2]/E[u_sky^2]: thermal (alpha_e=1.0) = {rho0_th:.4f} (analytic 0.5000); "
      f"superthermal (alpha_e=1.2) = {u_r2_b/u_s2_b:.4f} (E[u_r^2]={u_r2_b:.5f}, E[u_sky^2]={u_s2_b:.5f})")

iso_res = {}
for idx_g, (name, grp) in enumerate([("Core High-acc", core_hi), ("Pasquini Low-acc", pasq_lo),
                                     ("Latest Chae26 FULL 36", chae_all36), ("Latest Chae26 UNIQUE 27", chae_uniq27),
                                     ("Latest Chae26 excl #3,#59", chae_no359), ("Core ALL Low-acc", core_lo)]):
    N = len(grp)
    r_err = isotropy_null_mc(grp, "bk12_raw", "2D", 1.0, False, N_ISO_MC, 42 + idx_g, top_k=(5 if N==36 else (3 if N==34 else 0)))
    r_nl  = isotropy_null_mc(grp, "bk12_raw", "none", 1.0, False, N_ISO_MC, 142 + idx_g, top_k=(5 if N==36 else 0))
    assert abs(r_err['mc_rat'] - r_err['analytic_rat']) < 3e-3
    vr_k = np.array([x['vr'] for x in grp]); vs_k = np.array([x['v_sky'] for x in grp])
    evr_k = np.array([x['ev_r'] for x in grp]); evs_k = np.array([x['ev_sky'] for x in grp])
    rms_evr = math.sqrt(float(np.mean(evr_k**2))) * 1000.0
    net_ex = math.sqrt(max((float(np.sum(vr_k**2 - evr_k**2)) - 0.5*float(np.sum(vs_k**2 - 2.0*evs_k**2)))/N, 0.0)) * 1000.0
    iso_res[name] = r_err
    print(f"    {name:27s} (N={N:2d}): R={r_err['R_obs']:.3f} | null E[R]={r_err['R_mean']:.3f} (analytic rat={r_err['analytic_rat']:.3f}), "
          f"p_R={r_err['p_R']:.5f}+/-{r_err['se_R']:.5f} [noiseless p={r_nl['p_R']:.5f}] | sig_vr={rms_evr:3.0f}, net_ex={net_ex:3.0f} m/s")
    if N == 36:
        top5 = sorted(grp, key=lambda z: -z['nu_3d'])[:5]
        assert all(z['vr']/z['v_3d'] > 0.831 for z in top5)
        print(f"      Chae 36 top-5 (min={r_err['min_obs']:.4f}, mean={r_err['mean_obs']:.4f}): "
              f"error-aware p_top5_min={r_err['p_top_min']:.5f}, p_top5_mean={r_err['p_top_mean']:.5f}, "
              f"P(|vr|/v3d>=0.831|nu>1)={r_err['p_hi']:.4f} [noiseless: p_top5_min={r_nl['p_top_min']:.5f}, P={r_nl['p_hi']:.4f}]")
    if N == 34:
        r34_t5 = isotropy_null_mc(grp, "bk12_raw", "2D", 1.0, False, N_ISO_MC, 242, top_k=5)
        print(f"      Chae 34 excl #3,#59 top-3 (min={r_err['min_obs']:.4f}): p_top3_min={r_err['p_top_min']:.5f} | "
              f"top-5 (min={r34_t5['min_obs']:.4f}, mean={r34_t5['mean_obs']:.4f}): p_top5_min={r34_t5['p_top_min']:.5f}, p_top5_mean={r34_t5['p_top_mean']:.5f}")

# Sensitivity matrix for Chae 36 & Chae 34 (1D sky noise, ST36 ev_sky, BPL+Hwang+5%M, thermal, QUMOND)
st_evs_map = {r[0]: r[7] for r in CHAE_ST36}
chae36_st_evs = [make_rec(f"Chae#{r[0]}", f"Chae26({r[1]})", r[2], r[3], r[4], st_evs_map.get(r[0], 0.010), r[6], r[7]) for r in CHAE26_LATEST_36]
print("  Theorem 3 Sensitivity Checks on Chae 36 and Chae 34 (N_sim=200,000):")
sens_res = {}
for k_s, (lbl, bkm, sn, gm, bpl, ds) in enumerate([
    ("1D_abs sky noise (bk12, g=1.0)",      "bk12_raw",   "1D_abs", 1.0,              False, chae_all36),
    ("ST36 Gaia ev_sky (bk12, 2D, g=1.0)",  "bk12_raw",   "2D",     1.0,              False, chae36_st_evs),
    ("Hwang+BPL+5%M (2D, g=1.0)",           "hwang_mfac", "2D",     1.0,              True,  chae_all36),
    ("Thermal alpha_e=1.0 (2D, g=1.0)",     "bk10_raw",   "2D",     1.0,              False, chae_all36),
    ("QUMOND const g=1.44 (bk12, 2D)",      "bk12_raw",   "2D",     1.44,             False, chae_all36),
    ("QUMOND 2b-McG08 (Hwang+BPL+5%M, 2D)", "hwang_mfac", "2D",     "QUMOND_2b_McG08",True,  chae_all36),
]):
    ds34 = [x for x in ds if x['uid'] not in ("Chae#3", "Chae#59")]
    s36 = isotropy_null_mc(ds,   bkm, sn, gm, bpl, N_ISO_MC, 300 + 2*k_s,     top_k=5)
    s34 = isotropy_null_mc(ds34, bkm, sn, gm, bpl, N_ISO_MC, 300 + 2*k_s + 1, top_k=3)
    sens_res[lbl] = (s36, s34)
    print(f"    {lbl:37s} | 36: E[R]={s36['R_mean']:.3f} p_R={s36['p_R']:.5f} top5_min={s36['p_top_min']:.5f} top5_mean={s36['p_top_mean']:.5f} | "
          f"34: E[R]={s34['R_mean']:.3f} p_R={s34['p_R']:.5f} top3_min={s34['p_top_min']:.5f}")

# Assertions for revised Theorem 3
assert 0.008 < iso_res["Latest Chae26 FULL 36"]['p_R'] < 0.018
assert iso_res["Latest Chae26 excl #3,#59"]['p_R'] > 0.10
assert iso_res["Core ALL Low-acc"]['p_R'] > 0.10
assert 0.0015 < iso_res["Latest Chae26 FULL 36"]['p_top_min'] < 0.0040
assert 0.005 < iso_res["Latest Chae26 FULL 36"]['p_top_mean'] < 0.012
assert abs(sens_res["1D_abs sky noise (bk12, g=1.0)"][0]['p_R'] - iso_res["Latest Chae26 FULL 36"]['p_R']) < 0.002
assert sens_res["QUMOND const g=1.44 (bk12, 2D)"][0]['R_mean'] < iso_res["Latest Chae26 FULL 36"]['R_mean']

# Unified 3D marginalized + outlier-mixture likelihood engine
def log_p_out(vs, vr, sig_s, sig_r, kernel="maxwell_iso"):
    if kernel == "maxwell_iso":
        ss, sr = math.hypot(1.5, sig_s), math.hypot(1.5, sig_r)
        return math.log(max(vs,1e-12)/(ss*ss)) - 0.5*(vs/ss)**2 + math.log(math.sqrt(2.0/math.pi)/sr) - 0.5*(vr/sr)**2
    elif kernel == "uniform_3d":
        nu = math.hypot(vs, vr)
        return -20.0 if nu >= 3.5 else math.log(max(vs,1e-12)/(3.5*max(nu*nu, 1e-12)))
    raise ValueError(kernel)

# Build physical triple bank
rng_t = np.random.default_rng(999)
N_t = bk12_u['N']
vk = np.minimum(np.exp(rng_t.normal(math.log(0.95), 0.75, N_t)), 8.0)
ct = rng_t.uniform(-1, 1, N_t); st = np.sqrt(1-ct**2); ph = rng_t.uniform(0, 2*np.pi, N_t)
ut_sky = np.hypot(bk12_u['u_sky'] + vk*st*np.cos(ph), vk*st*np.sin(ph))
ut_r = np.abs(bk12_u['u_r']*rng_t.choice([-1.0, 1.0], N_t) + vk*ct)

gam_g = np.linspace(0.50, 2.50, 65)
f_g = np.linspace(0.0, 0.55, 56)

def fit_reg(sample, label, mode="3D", kernel="maxwell_iso", bpl=True, fixed_th=False):
    N = len(sample); lp_orb = np.zeros((N, len(gam_g))); lp_out = np.zeros(N)
    for i, p in enumerate(sample):
        vs, vr = p['v_sky']/p['v_c'], p['vr']/p['v_c']
        sig_s, sig_r = math.hypot(p['ev_sky']/p['v_c'], 0.025), math.hypot(p['ev_r']/p['v_c'], 0.025)
        if mode == "3D":
            lp_out[i] = (float(logsumexp(log_rice(vs, ut_sky, sig_s) + log_folded_norm(vr, ut_r, sig_r)) - math.log(N_t))
                         if kernel == "phys_triple" else log_p_out(vs, vr, sig_s, sig_r, kernel))
        elif mode == "2D":
            ss = math.hypot(1.5, sig_s); lp_out[i] = math.log(max(vs,1e-12)/(ss*ss)) - 0.5*(vs/ss)**2
        else:
            sr = math.hypot(1.5, sig_r); lp_out[i] = math.log(math.sqrt(2.0/math.pi)/sr) - 0.5*(vr/sr)**2
        bk = get_bk(p['s_au'], fixed_th)
        if bpl:
            lw = -0.6*np.logaddexp(0.0, np.log((p['s_au']/np.maximum(bk['g'],1e-6))/5000.0)); lw -= logsumexp(lw)
        else:
            lw = np.full(bk['N'], -math.log(bk['N']))
        for ig, gm in enumerate(gam_g):
            sg = math.sqrt(gm)
            if mode == "3D": lp_orb[i, ig] = logsumexp(lw + log_rice(vs, sg*bk['u_sky'], sig_s) + log_folded_norm(vr, sg*bk['u_r'], sig_r))
            elif mode == "2D": lp_orb[i, ig] = logsumexp(lw + log_rice(vs, sg*bk['u_sky'], sig_s))
            else: lp_orb[i, ig] = logsumexp(lw + log_folded_norm(vr, sg*bk['u_r'], sig_r))
    ll_s = np.sum(lp_orb, axis=0)
    ll_2d = np.array([ll_s if fv==0 else np.sum(np.logaddexp(math.log(1-fv)+lp_orb, math.log(fv)+lp_out[:,None]), axis=0) for fv in f_g]).T
    logP = ll_2d - np.log(gam_g)[:,None]; logP -= logsumexp(logP)
    cdf_g = np.cumsum(np.sum(np.exp(logP), axis=1))
    gm, g16, g84, g025, g975 = np.interp([0.5, 0.16, 0.84, 0.025, 0.975], cdf_g, gam_g)
    cdf_f = np.cumsum(np.sum(np.exp(logP), axis=0))
    fm, f16, f84 = np.interp([0.5, 0.16, 0.84], cdf_f, f_g)
    ig1 = int(np.argmin(np.abs(gam_g - 1.0))); ig144 = int(np.argmin(np.abs(gam_g - 1.44)))
    d2_144 = 2.0*(float(np.max(ll_2d[ig144,:])) - float(np.max(ll_2d[ig1,:])))
    d2_mix = 2.0*(float(np.max(ll_2d)) - float(np.max(ll_s)))
    print(f"    {label:38s} [{mode}] (N={N:2d}): gamma={gm:.2f} [{g16:.2f},{g84:.2f}] (95%[{g025:.2f},{g975:.2f}]), "
          f"f={fm:.2f} [{f16:.2f},{f84:.2f}] | mix={d2_mix:+5.1f} | 2lnL(1.44/1)={d2_144:+5.2f}")
    return dict(gm=float(gm), g16=float(g16), g84=float(g84), g025=float(g025), g975=float(g975), fm=float(fm), d2_144=d2_144, d2_mix=d2_mix)

print("  Regime-by-regime 3D likelihood (Latest Tables, BPL + Hwang alpha_e):")
r_hi = fit_reg(core_hi, "Core High-acc (aN>=1e-9)")
r_pasq = fit_reg(pasq_lo, "Pasquini Low-acc (all incl 4 unb)")
r_ch36 = fit_reg(chae_all36, "Latest Chae26 FULL 36")
r_ch36_2d = fit_reg(chae_all36, "Latest Chae26 FULL 36", mode="2D")
r_ch27 = fit_reg(chae_uniq27, "Latest Chae26 UNIQUE 27")
r_lo = fit_reg(core_lo, "Core ALL Low-acc [maxwell_iso]")
r_lo_u = fit_reg(core_lo, "Core ALL Low-acc [uniform_3d]", kernel="uniform_3d")
r_lo_t = fit_reg(core_lo, "Core ALL Low-acc [phys_triple]", kernel="phys_triple")
r_lo_op = fit_reg(core_lo, "Core ALL Low-acc [Opik+thermal]", bpl=False, fixed_th=True)
r_lo_no42 = fit_reg([x for x in core_lo if "TWHya" not in x['flags']], "Core Low-acc (excl TW Hya #42)")
r_fhi = fit_reg(full_hi, "Full High-acc (aN>=1e-9)")
r_flo = fit_reg(full_lo, "Full Low-acc [maxwell_iso]")

assert 0.95 < r_hi['gm'] < 1.08 and 0.94 < r_fhi['gm'] < 1.05   # High-acc Newtonian calibration!
assert r_lo['d2_mix'] > 50.0                                     # Mixture strongly required!
assert 1.05 < r_lo['gm'] < 1.30 and r_lo['g025'] < 1.0 < r_lo['g975']  # 95% CI spans Newton & QUMOND!

# Global all-acceleration model comparison (Newton vs 4 QUMOND models)
print("  Global All-Acceleration Model Comparison (Core 95 & Full 139, 2-regime f_out):")
models = ["Newton", "QUMOND_2b_Std", "QUMOND_2b_McG08", "QUMOND_2b_Simple", "QUMOND_1b_MLS"]
for cname, cat in [("CORE 95", core95), ("FULL 139", full139)]:
    lp_out_a = np.array([log_p_out(p['v_sky']/p['v_c'], p['vr']/p['v_c'],
                                   math.hypot(p['ev_sky']/p['v_c'],0.025),
                                   math.hypot(p['ev_r']/p['v_c'],0.025)) for p in cat])
    is_lo = np.array([p['aN_proj'] < 1e-9 for p in cat])
    res = {}
    for m in models:
        lp_orb_a = np.zeros(len(cat))
        for i, p in enumerate(cat):
            bk = get_bk(p['s_au'])
            lw = -0.6*np.logaddexp(0.0, np.log((p['s_au']/np.maximum(bk['g'],1e-6))/5000.0)); lw -= logsumexp(lw)
            sg = np.sqrt(gamma_mond_curve(p['aN_proj']*bk['sin_psi2'], m))
            lp_orb_a[i] = float(logsumexp(lw + log_rice(p['v_sky']/p['v_c'], sg*bk['u_sky'], math.hypot(p['ev_sky']/p['v_c'],0.025))
                                          + log_folded_norm(p['vr']/p['v_c'], sg*bk['u_r'], math.hypot(p['ev_r']/p['v_c'],0.025))))
        lhi = np.array([float(np.sum(lp_orb_a[~is_lo])) if fv==0 else float(np.sum(np.logaddexp(math.log(1-fv)+lp_orb_a[~is_lo], math.log(fv)+lp_out_a[~is_lo]))) for fv in f_g])
        llo = np.array([float(np.sum(lp_orb_a[is_lo]))  if fv==0 else float(np.sum(np.logaddexp(math.log(1-fv)+lp_orb_a[is_lo],  math.log(fv)+lp_out_a[is_lo])))  for fv in f_g])
        logZ = float((logsumexp(lhi) - math.log(len(f_g))) + (logsumexp(llo) - math.log(len(f_g))))
        res[m] = (float(np.sum(lp_orb_a)), float(np.max(lhi)+np.max(llo)), logZ, f_g[int(np.argmax(lhi))], f_g[int(np.argmax(llo))])
    ref = res["Newton"]
    print(f"    --- {cname} ---")
    for m in models:
        ll0, ll2, lz, fhi, flo = res[m]
        lnbf = lz - ref[2]
        if m != "Newton":
            assert abs(lnbf) < 1.2  # Indistinguishable from Newton once 2-regime f_out is modeled!
        print(f"      {m:17s}: d2lnL(f=0)={2*(ll0-ref[0]):+6.1f} | d2lnL(2-reg f={fhi:.2f},{flo:.2f})={2*(ll2-ref[1]):+5.2f} | ln(BF vs N)={lnbf:+5.2f}")

# ==============================================================================
# SECTION 4: 2D DISPUTE AUDIT — PSS25 2-BODY QUMOND, SHEPHERD+26 SELECTION DRIFT,
#            CRAMER-RAO CALIBRATION & THEOREM 4 MINIMUM TRIPLE BOUND
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 4: 2D DISPUTE — PSS25 2-BODY QUMOND, SELECTION DRIFT & THEOREM 4")
print("=" * 78)

# 4A. PSS25 Eqs. (8)-(13) vs Pflamm-Altenburg (2025) 2-body QUMOND
bk13 = build_bank(1.3, 100_000, seed=7)
vt_B = np.sort(bk13['u_sky_raw'])
pB = np.array([float(np.mean(vt_B < 0.8)), float(np.mean((vt_B >= 0.8) & (vt_B < 1.5))), float(np.mean(vt_B >= 1.5))])
m0 = float(np.median(vt_B))

max_trans_diff = max(abs(float(gamma_qumond_1b_mls(10.0**x)) - float(np.interp(x, X_PA_MCG08, Y_PA_MCG08))) / float(np.interp(x, X_PA_MCG08, Y_PA_MCG08))
                     for x in (-9.0, -9.3, -9.5, -9.7, -9.92, -10.2))
assert max_trans_diff < 0.04
gN_9kAU = GM_SUN_SI * 2.0 / (9.0e3 * AU_M)**2
g1b_9kAU = float(gamma_qumond_1b_mls(gN_9kAU))
g2b_9kAU_3d = float(np.trapezoid(G_PA_9KAU_3D * np.sin(TH_PA_9KAU), TH_PA_9KAU) / np.trapezoid(np.sin(TH_PA_9KAU), TH_PA_9KAU))
assert abs(g1b_9kAU - g2b_9kAU_3d) / g2b_9kAU_3d < 1e-3
tot_dc = sum(r[5]-r[3] for r in PSS25_TABLE3)
sub_71 = sum(r[5]-r[3] for r in PSS25_TABLE3 if r[1] <= 7.15)
est_mcg = est_sim = est_std = 0.0
for rlo, rhi, nN, cN, nM, cM in PSS25_TABLE3:
    rmid = math.sqrt(rlo*rhi)
    gN_3d = (GM_SUN_SI * 1.4 / (rmid*1e3*AU_M)**2) * bk13['sin_psi2']
    dv_1b  = float(np.mean(np.sqrt(gamma_qumond_1b_mls(gN_3d)) - 1.0))
    dv_mcg = float(np.mean(np.sqrt(gamma_mond_curve(gN_3d, "QUMOND_2b_McG08")) - 1.0))
    dv_sim = float(np.mean(np.sqrt(gamma_mond_curve(gN_3d, "QUMOND_2b_Simple")) - 1.0))
    dv_std = float(np.mean(np.sqrt(gamma_mond_curve(gN_3d, "QUMOND_2b_Std")) - 1.0))
    dc = cM - cN
    est_mcg += dc*(dv_mcg/dv_1b)**2; est_sim += dc*(dv_sim/dv_1b)**2; est_std += dc*(dv_std/dv_1b)**2
print(f"  PSS25 Table 3: total dchi2={tot_dc:.1f}; 1.25-7.1 kAU share={sub_71:.1f} ({100*sub_71/tot_dc:.1f}%); "
      f"max |PSS25_MLS - PA25_McG08(collinear)| in transition = {max_trans_diff*100:.2f}%")
print(f"  9 kAU 3D angle-avg check (tb_angle_boost.pdf): PSS25_1b_MLS={g1b_9kAU:.4f} vs PA25_2b_McG08_3D={g2b_9kAU_3d:.4f} "
      f"(diff={abs(g1b_9kAU/g2b_9kAU_3d - 1.0)*100:.2f}%)")
print(f"  Quadratic-Fisher rescaled dchi2: 2b-McG08={est_mcg:.1f} (/1.37={est_mcg/1.37:.1f}), "
      f"2b-Simple={est_sim:.1f} (/1.37={est_sim/1.37:.1f}), 2b-Std={est_std:.1f} (/1.37={est_std/1.37:.1f})")

# 4B. Shepherd+ (2026) Tables 1-9 selection-drift bias
f0_pre = 0.373
w_post_pss = {"Newton": np.array([0.446, 0.353, 0.200]), "Trans": np.array([0.379, 0.331, 0.290]), "MOND": np.array([0.277, 0.257, 0.466])}
w_pre = {k: (w_post_pss[k]/np.array(SSP26_NONDET["PSS25_cuts"][k])) / np.sum(w_post_pss[k]/np.array(SSP26_NONDET["PSS25_cuts"][k])) for k in w_post_pss}
print("  Shepherd+ (2026) Tables 1-9 selection-drift bias f_post(5-20 kAU) / f_post(0.625-1.25 kAU):")
for surv, regs in SSP26_NONDET.items():
    S_bin = 0.97 if "Hernandez" in surv else 1.0
    fp = {}
    for reg, S_tup in regs.items():
        Sa = float(np.sum(w_pre[reg] * np.array(S_tup)))
        fp[reg] = (f0_pre * Sa) / (f0_pre * Sa + (1.0 - f0_pre) * S_bin)
    drift = fp["MOND"] / fp["Newton"]
    surv_mid = regs["MOND"][1] / regs["Newton"][1]
    assert drift > 1.15
    print(f"    {surv:18s}: f_post(Newton)={fp['Newton']*100:5.2f}% -> f_post(MOND)={fp['MOND']*100:5.2f}% "
          f"(ratio={drift:.2f}x; S_trip(MOND/Newton) in 0.8<vt<1.5: {surv_mid:.2f}x)")

# 4C. Theorem 4: Closed-form minimum hidden-triple fraction & Cramer-Rao calibration bounds
pT_cal = np.array(PSS25_TABLE2[0][2:5]); pT_cal = pT_cal / np.sum(pT_cal)
f_ref = 0.185
I_full = float(np.sum((pT_cal - pB)**2 / ((1-f_ref)*pB + f_ref*pT_cal)))
qT = pT_cal[0] + pT_cal[1]; fe = f_ref*qT/(1-f_ref+f_ref*qT); dfe = qT/(1-f_ref+f_ref*qT)**2
I_t15 = float(np.sum((pT_cal[:2]/qT - pB[:2])**2 / ((1-fe)*pB[:2] + fe*(pT_cal[:2]/qT)))) * dfe**2
print(f"  Cramer-Rao Info at 1.25-1.77 kAU (f=0.185): I_full={I_full:.3f}, I_(vt<1.5)={I_t15:.4f} (ratio={I_full/I_t15:.1f}x loss from vt<1.5 cut)")

print("  Theorem 4 (Closed-form minimum hidden-triple fraction to mimic gamma_app at 14.1-20 kAU):")
medT, p90T = PSS25_TABLE2[-1][5], PSS25_TABLE2[-1][6]
mu_ln, sig_ln = math.log(medT), math.log(p90T / medT) / 1.2815515655
FT15 = float(snorm.cdf((math.log(1.5) - mu_ln) / sig_ln))
for g_app in (1.10, 1.20, 1.30, 1.44):
    m_star = math.sqrt(g_app) * m0
    FB_s = float(np.searchsorted(vt_B, m_star)) / len(vt_B)
    FT_s = float(snorm.cdf((math.log(m_star) - mu_ln) / sig_ln))
    f_abs = (FB_s - 0.5) / FB_s
    f_all = (FB_s - 0.5) / (FB_s - FT_s)
    fe_15 = (FB_s - 0.5) / (FB_s - FT_s / FT15)
    f_15  = fe_15 / (FT15 + fe_15 * (1.0 - FT15))
    print(f"    gamma_app={g_app:.2f}: f_abs_min(any triple)={f_abs*100:5.1f}% | f_PSS25(all vt)={f_all*100:5.1f}% | f_PSS25(vt<1.5)={f_15*100:5.1f}%")
    if abs(g_app - 1.44) < 1e-6:
        assert 0.20 < f_abs < 0.22 and 0.26 < f_all < 0.29 and 0.59 < f_15 < 0.64

print("\nALL VERIFICATION CHECKS AND ASSERTIONS PASSED! Elapsed: %.1f s" % (time.time() - t_start))
