#!/usr/bin/env python3
"""
Standalone verification script for PC-004048 (PC-4048):
"Predicting the dependence of arm-interarm gas metallicity contrasts on galaxy
mass, arm class, and bars across spiral theories."

Dependencies: Python 3 standard library + numpy + scipy ONLY (no numba, no
network, no external files).

Verifies:
  1. Exact re-audit of the 45-galaxy VLT/MUSE catalog (Sanchez-Menguiano et al.
     2020, arXiv:2001.03450, Table 1): subsample means, KS tests, univariate &
     multivariate OLS, and exact decomposition of the barred-unbarred spaxel vs.
     H II discrepancy into sample-selection (+0.0026 dex) and paired within-galaxy
     operator shift (+0.0069 dex, t=2.104, p=0.0439).
  2. Empirical galaxy scaling laws (Catinella+2018 xGASS, Lelli+2019 SPARC BTFR,
     Belfiore+2017 MaNGA gradients, Yu & Ho 2019 pitch angles, Groves+2023
     PHANGS-MUSE MZR/Re, Krumholz & Ting 2018 turbulent diffusion) and exact
     analytical advection-diffusion-enrichment transfer-function identities.
  3. LIVE pure-NumPy 2D polar finite-volume compressible isothermal Euler +
     consistent 3-tracer oxygen solver (MUSCL-RK2 + HLL):
       (a) Axisymmetric hydrostatic equilibrium test,
       (b) Uniform-Z constancy across a nonlinear spiral shock (< 1e-13),
       (c) Live 3-regime hydrodynamic spot-check at log(M*/Msun) = 10.8:
           QSDW inside CR (+), QSDW outside CR (-), and fast bar-locked BD-lock (-),
           verifying corotation sign reversal, trailing shock offset, and
           SM20-spaxel > SM20-HII > PHANGS-3.6um operator ordering.
  4. Full 41-simulation high-resolution (80x144 & 128x224) multi-theory campaign
     analysis, mass slopes, morphology contrasts, corotation & diffusion ablations,
     resolution convergence, and PHANGS-MUSE vs. VLT/MUSE reconciliation.
"""

import time
import numpy as np
from scipy import stats
from scipy.ndimage import gaussian_filter

KPC_PER_KMS_IN_GYR = 0.97779222
GYR_TO_CODE = 1.0 / KPC_PER_KMS_IN_GYR
Z_O_SOLAR = 0.0057
OH_SOLAR = 8.69

SM20_TABLE1 = [
    ('2MASXJ01504127-1431032', 868.0, 10.8, 'F', 'U', -0.006, 0.008, 0.002, 0.007),
    ('ESO 018--G018', 528.0, 11.4, 'GD', 'B', -0.005, 0.004, 0.005, 0.006),
    ('ESO 184--G082', 181.0, 9.8, 'GD', 'B', -0.036, 0.015, -0.025, 0.005),
    ('ESO 246--G021', 484.0, 11.4, 'GD', 'B', 0.012, 0.009, None, None),
    ('ESO 467--G013', 439.0, 11.0, 'GD', 'U', 0.001, 0.007, -0.003, 0.005),
    ('ESO 478--G006', 462.0, 11.3, 'GD', 'U', 0.004, 0.005, 0.004, 0.005),
    ('ESO 498--G005', 123.0, 10.5, 'GD', 'B', 0.006, 0.005, None, None),
    ('ESO 506--G004', 863.0, 11.0, '---', 'B', 0.009, 0.012, 0.022, 0.007),
    ('ESO 570--G020', 470.0, 11.0, 'F', 'U', 0.006, 0.01, 0.005, 0.007),
    ('IC 1320', 449.0, 10.7, 'F', 'B', 0.022, 0.007, 0.006, 0.006),
    ('IC 2151', 225.0, 10.4, 'F', 'B', 0.02, 0.008, 0.012, 0.005),
    ('MCG--01--57--021', 263.0, 10.7, 'GD', 'B', -0.001, 0.008, 0.002, 0.004),
    ('MCG--04--38--04', 682.0, 11.7, 'GD', 'B', 0.008, 0.007, 0.013, 0.007),
    ('NGC 0289', 68.0, 10.7, 'GD', 'B', 0.006, 0.004, None, None),
    ('NGC 0835', 390.0, 11.0, 'GD', 'B', 0.004, 0.007, None, None),
    ('NGC 0881', 517.0, 11.2, 'GD', 'B', 0.005, 0.006, None, None),
    ('NGC 1080', 744.0, 11.3, 'GD', 'B', 0.028, 0.009, 0.03, 0.006),
    ('NGC 1285', 607.0, 11.2, 'GD', 'B', 0.015, 0.011, 0.001, 0.005),
    ('NGC 1309', 104.0, 11.0, '---', 'U', -0.009, 0.004, None, None),
    ('NGC 1483', 101.0, 10.4, 'F', 'B', -0.052, 0.011, None, None),
    ('NGC 1591', 582.0, 11.1, 'GD', 'B', 0.001, 0.005, 0.003, 0.006),
    ('NGC 1762', 335.0, 11.4, 'GD', 'U', 0.012, 0.004, 0.007, 0.005),
    ('NGC 2370', 439.0, 11.2, 'GD', 'B', 0.007, 0.005, 0.016, 0.006),
    ('NGC 2466', 490.0, 11.2, 'F', 'U', 0.008, 0.005, 0.004, 0.004),
    ('NGC 3120', 149.0, 10.7, 'GD', 'B', 0.014, 0.006, None, None),
    ('NGC 3244', 193.0, 10.7, 'GD', 'U', -0.006, 0.005, -0.006, 0.003),
    ('NGC 3318', 275.0, 10.9, 'GD', 'B', -0.001, 0.006, 0.0, 0.005),
    ('NGC 3363', 562.0, 11.1, 'GD', 'U', 0.018, 0.007, 0.007, 0.006),
    ('NGC 3464', 338.0, 11.1, 'GD', 'B', 0.007, 0.005, 0.022, 0.005),
    ('NGC 3512', 138.0, 10.4, 'GD', 'B', 0.006, 0.005, None, None),
    ('NGC 3783', 200.0, 11.1, 'GD', 'B', 0.007, 0.007, 0.014, 0.004),
    ('NGC 3905', 365.0, 11.4, 'GD', 'B', 0.041, 0.007, 0.042, 0.006),
    ('NGC 4981', 112.0, 11.1, 'GD', 'B', 0.001, 0.005, None, None),
    ('NGC 5339', 659.0, 10.7, 'GD', 'B', 0.002, 0.005, 0.02, 0.007),
    ('NGC 5584', 145.0, None, 'GD', 'B', -0.016, 0.007, None, None),
    ('NGC 6708', 203.0, 10.9, 'GD', 'U', 0.003, 0.007, 0.002, 0.002),
    ('NGC 6754', 365.0, 11.0, 'GD', 'B', 0.031, 0.006, 0.033, 0.004),
    ('NGC 6806', 691.0, 11.3, 'GD', 'B', -0.019, 0.011, -0.012, 0.006),
    ('NGC 7421', 118.0, 10.8, 'GD', 'B', 0.005, 0.005, None, None),
    ('PGC 004701', 450.0, 10.7, 'F', 'U', -0.003, 0.008, 0.003, 0.007),
    ('PGC 1015413', 419.0, 10.0, 'F', 'U', -0.01, 0.014, -0.038, 0.008),
    ('PGC 127886', 528.0, 10.5, 'F', '--', -0.032, 0.009, -0.038, 0.005),
    ('PGC 128348', 317.0, 10.4, 'F', 'U', -0.033, 0.009, -0.024, 0.005),
    ('UGC 01395', 500.0, 11.0, 'GD', 'U', 0.029, 0.007, 0.027, 0.006),
    ('UGC 11214', 188.0, 10.6, 'F', 'U', -0.018, 0.013, -0.029, 0.005),
]

CAMPAIGN_41 = [
    ('QSDW_GD_M9.5', 9.5, 'QSDW', 'GD', 80, 144, 0.007155, 0.006794, 0.00494, 0.003953, 0.003398, 0.00407, 0.003188, 0.003895, 0.002178, 0.002104, 0.006673, 0.008277, 0.004517, 0.000793, -0.000301, 0.008771, 1.981, 12.5, 19.79, 1.681),
    ('TD_F_M9.5_s1', 9.5, 'TD', 'F', 80, 144, 0.003303, 0.00425, 0.00382, 0.004268, 0.000196, 0.002461, 0.000173, 0.003224, -5.4e-05, 0.003401, 0.003544, 0.002741, 5.4e-05, 0.000526, 0.002944, 0.004272, 1.723, 0.0, 0.0, 0.0),
    ('BD_lock_M9.5', 9.5, 'BD', 'GD', 80, 144, -0.000792, -0.001554, -0.003598, -0.004061, -0.002348, -0.000267, -0.00219, -0.000785, -0.002106, -0.003644, 0.007949, -0.001848, -0.002373, -0.002345, 0.000513, 0.007832, 2.524, -5.0, 19.94, 1.693),
    ('BD_res_M9.5', 9.5, 'BD', 'GD', 80, 144, -0.00062, -0.000693, -0.001358, -0.001337, -0.003671, 0.001004, -0.003547, 0.001099, 0.000433, -0.002545, -0.001965, 0.012026, -0.004388, 0.003069, 0.007703, 0.011591, 3.259, 10.0, 24.05, 2.042),
    ('QSDW_GD_M10.0', 10.0, 'QSDW', 'GD', 80, 144, 0.012942, 0.012056, 0.008563, 0.00625, 0.009138, 0.00463, 0.008775, 0.00419, 0.004047, 0.002637, 0.011674, 0.015896, 0.010619, 0.005689, -0.002603, 0.013859, 2.571, 17.5, 28.16, 1.673),
    ('TD_F_M10.0_s1', 10.0, 'TD', 'F', 80, 144, 0.004292, 0.004578, 0.003901, 0.003975, -0.000156, 0.00317, -0.000389, 0.003534, -0.000871, 0.003453, 0.004859, 0.002971, -0.00022, -9e-06, 0.006693, 0.006884, 2.053, 1.25, 0.0, 0.0),
    ('BD_lock_M10.0', 10.0, 'BD', 'GD', 80, 144, -0.00181, -0.003405, -0.005735, -0.004781, -0.004015, -9.9e-05, -0.003982, -0.001049, -0.003506, -0.003477, 0.010014, -0.003239, -0.003537, -0.004073, 0.002455, 0.009328, 2.691, -10.0, 28.37, 1.686),
    ('BD_res_M10.0', 10.0, 'BD', 'GD', 80, 144, -0.001428, -0.002455, -0.003025, 0.000303, -0.005979, 0.001823, -0.006271, 0.001578, 0.001243, -0.001745, -0.002956, 0.012876, -0.006902, 0.002663, 0.006244, 0.014762, 4.696, 20.0, 34.22, 2.033),
    ('QSDW_GD_M10.4', 10.4, 'QSDW', 'GD', 80, 144, 0.015413, 0.013546, 0.0098, 0.007107, 0.011825, 0.004381, 0.01112, 0.003499, 0.004652, 0.002731, 0.014616, 0.017269, 0.013907, 0.006976, 0.000923, 0.017289, 3.111, 22.5, 41.96, 1.671),
    ('TD_F_M10.4_s1', 10.4, 'TD', 'F', 80, 144, 0.004969, 0.004407, 0.003748, 0.00355, -0.000458, 0.003629, -0.000912, 0.00352, -0.001279, 0.003277, 0.005617, 0.003458, -0.000592, -0.000146, 0.009832, 0.009212, 2.382, 0.0, 0.0, 0.0),
    ('BD_lock_M10.4', 10.4, 'BD', 'GD', 80, 144, -0.00347, -0.004352, -0.007542, -0.006938, -0.00466, -0.000926, -0.004311, -0.001298, -0.005377, -0.004379, 0.008713, -0.004893, -0.003292, -0.004822, 0.007924, 0.011854, 3.282, 2.5, 42.28, 1.683),
    ('BD_res_M10.4', 10.4, 'BD', 'GD', 80, 144, -0.007207, -0.008547, -0.007641, -0.000363, -0.008087, -0.000904, -0.008552, -0.001263, 0.000716, -0.002113, -0.006706, -0.011883, -0.007374, -0.014751, -0.002385, 0.012794, 4.808, 27.5, 50.98, 2.03),
    ('QSDW_GD_M10.8', 10.8, 'QSDW', 'GD', 80, 144, 0.013809, 0.010613, 0.008512, 0.008306, 0.010207, 0.003829, 0.008688, 0.002621, 0.005537, 0.002943, 0.014661, 0.011824, 0.013895, 0.001616, 0.0043, 0.019443, 3.823, 23.75, 66.31, 1.646),
    ('TD_F_M10.8_s1', 10.8, 'TD', 'F', 80, 144, 0.005787, 0.004805, 0.004273, 0.003353, -0.000443, 0.004016, -0.000808, 0.00364, -0.001307, 0.003122, 0.006632, 0.003817, -0.000613, -4.9e-05, 0.011601, 0.011143, 2.826, 0.0, 0.0, 0.0),
    ('BD_lock_M10.8', 10.8, 'BD', 'GD', 80, 144, -0.002639, -0.004165, -0.004736, -0.009533, -0.00675, 0.00086, -0.006972, 0.000506, -0.005894, -0.005906, 0.008055, -0.003845, -0.001769, -0.007319, -0.0049, 0.015008, 5.174, 27.5, 66.82, 1.659),
    ('BD_res_M10.8', 10.8, 'BD', 'GD', 80, 144, -0.002176, -0.001612, 9.5e-05, -0.011141, -0.000591, -0.00138, 0.000121, -0.001161, -0.00889, -0.004959, 0.000509, -0.027197, 0.001325, -0.018446, 0.008026, 0.012994, 6.278, 32.5, 80.58, 2.001),
    ('QSDW_GD_M11.1', 11.1, 'QSDW', 'GD', 80, 144, 0.015146, 0.010912, 0.009252, 0.009523, 0.009889, 0.004702, 0.007244, 0.003537, 0.006367, 0.003303, 0.017933, 0.008656, 0.015903, -0.00412, 0.004836, 0.020043, 4.747, 17.5, 93.8, 1.597),
    ('TD_F_M11.1_s1', 11.1, 'TD', 'F', 80, 144, 0.007054, 0.00619, 0.005392, 0.003541, 0.000306, 0.004391, 0.000302, 0.00403, -0.00113, 0.003219, 0.007995, 0.004866, 9.9e-05, 0.000789, 0.011793, 0.012182, 3.352, 0.0, 0.0, 0.0),
    ('BD_lock_M11.1', 11.1, 'BD', 'GD', 80, 144, -0.000909, -0.003496, -0.000212, -0.001953, -0.011726, 0.004085, -0.01023, 0.002504, 0.003326, -0.004973, 0.014126, -0.002601, 0.004375, -0.013553, -0.017239, 0.016827, 9.062, 27.5, 94.51, 1.61),
    ('BD_res_M11.1', 11.1, 'BD', 'GD', 80, 144, 0.007266, 0.008053, 0.007125, 0.001857, 0.003014, 0.0024, 0.004965, 0.002207, 0.000303, -0.000341, 0.00342, 0.043269, -0.000485, 0.035775, 0.031233, 0.021513, 10.502, 10.0, 113.97, 1.941),
    ('QSDW_GD_M11.4', 11.4, 'QSDW', 'GD', 80, 144, 0.017776, 0.013234, 0.011395, 0.010312, 0.009083, 0.006564, 0.006309, 0.00535, 0.00691, 0.003546, 0.020607, 0.011182, 0.016039, -0.007117, 0.010348, 0.019539, 6.384, 7.5, 131.79, 1.526),
    ('TD_F_M11.4_s1', 11.4, 'TD', 'F', 80, 144, 0.007711, 0.007006, 0.006225, 0.004253, 0.000778, 0.004512, 0.000848, 0.004316, -0.000513, 0.003405, 0.0083, 0.006354, 0.00031, 0.001857, 0.009658, 0.012466, 4.117, 5.0, 0.0, 0.0),
    ('BD_lock_M11.4', 11.4, 'BD', 'GD', 80, 144, 0.00698, 0.003552, 0.002892, 0.002136, 0.000656, 0.003021, -1e-05, 0.001785, 0.003147, -0.000469, 0.014881, 0.006077, 0.005352, 0.000117, -0.001564, 0.014977, 13.475, 22.5, 132.79, 1.537),
    ('BD_res_M11.4', 11.4, 'BD', 'GD', 80, 144, -0.001354, -0.004559, -0.007933, 0.004919, -0.01185, 0.004438, -0.013052, 0.003313, 0.004798, -0.000643, -0.002507, 0.009463, -0.012825, -0.002701, 0.018728, 0.017267, 13.923, 12.5, 160.14, 1.854),
    ('TD_F_M9.5_s2', 9.5, 'TD', 'F', 80, 144, 0.004067, 0.004964, 0.004192, 0.004281, 0.000368, 0.002945, 0.000465, 0.003618, -1e-06, 0.003417, 0.003121, 0.006269, -0.000344, 0.002025, 0.004337, 0.005498, 1.547, 0.0, 0.0, 0.0),
    ('TD_F_M10.4_s2', 10.4, 'TD', 'F', 80, 144, 0.005392, 0.005648, 0.003343, 0.00449, 0.000291, 0.003456, -5.1e-05, 0.003838, -0.000308, 0.003345, 0.00297, 0.011033, -0.00139, 0.004207, 0.010161, 0.009255, 2.007, 2.5, 0.0, 0.0),
    ('TD_F_M11.1_s2', 11.1, 'TD', 'F', 80, 144, 0.00649, 0.006681, 0.005032, 0.004133, -0.000181, 0.004219, -0.000852, 0.004811, -0.000705, 0.003217, 0.004613, 0.010861, -0.001402, 0.002664, 0.010465, 0.011045, 2.875, 2.5, 0.0, 0.0),
    ('TD_GD_M9.5', 9.5, 'TD', 'GD', 80, 144, 0.009847, 0.00889, 0.006199, 0.00779, 0.000617, 0.007399, -8.2e-05, 0.006992, -0.000596, 0.006547, 0.009969, 0.009565, -0.000747, 0.003794, 0.025897, 0.013535, 2.298, 2.5, 0.0, 0.0),
    ('TD_GD_M10.4', 10.4, 'TD', 'GD', 80, 144, 0.011094, 0.009143, 0.006384, 0.008095, 0.000935, 0.007227, 0.000833, 0.006079, 0.000231, 0.006129, 0.009658, 0.014426, -0.001995, 0.007733, 0.036958, 0.02187, 3.275, 0.0, 0.0, 0.0),
    ('TD_GD_M10.8', 10.8, 'TD', 'GD', 80, 144, 0.01432, 0.013504, 0.010036, 0.00789, 0.003964, 0.007503, 0.005172, 0.006579, 0.001298, 0.005239, 0.013757, 0.015622, 0.002043, 0.008402, 0.031702, 0.023107, 3.911, -1.25, 0.0, 0.0),
    ('TD_GD_M11.4', 11.4, 'TD', 'GD', 80, 144, 0.011651, 0.011144, 0.008556, 0.004557, 0.000679, 0.007241, 0.001622, 0.006754, -0.001723, 0.004343, 0.011653, 0.01165, -0.000748, 0.00397, 0.028031, 0.02003, 3.952, 2.5, 0.0, 0.0),
    ('QSDW_CR1.2', 10.8, 'QSDW', 'GD', 80, 144, -0.004475, -0.00625, -0.004031, -0.002917, -0.007836, 0.001211, -0.008634, 0.00041, -0.005607, 0.001395, 0.010092, -0.00795, 0.005465, -0.011009, 0.01549, 0.013573, 2.933, 3.75, 24.5, 0.608),
    ('QSDW_CR1.6', 10.8, 'QSDW', 'GD', 80, 144, 0.002227, 0.002609, 0.008237, 0.005939, -0.004563, 0.004582, -0.002865, 0.003944, 0.002929, 0.003146, 0.014648, -0.006959, 0.009469, -0.014941, 0.009982, 0.016871, 2.84, 10.0, 31.45, 0.781),
    ('QSDW_CR2.6', 10.8, 'QSDW', 'GD', 80, 144, 0.020335, 0.019449, 0.013813, 0.01503, 0.017925, 0.003792, 0.017506, 0.003495, 0.014292, 0.00301, 0.020335, None, 0.017925, None, 0.004218, 0.015647, 6.003, 3.75, 99.2, 2.463),
    ('QSDW_D0.25', 10.8, 'QSDW', 'GD', 80, 144, 0.014071, 0.010576, 0.00862, 0.008677, 0.010209, 0.004025, 0.008397, 0.002794, 0.005711, 0.003119, 0.015355, 0.01108, 0.014717, -0.000292, 0.004171, 0.021066, 3.823, 23.75, 66.31, 1.646),
    ('QSDW_D4.00', 10.8, 'QSDW', 'GD', 80, 144, 0.012277, 0.009924, 0.00782, 0.006902, 0.00923, 0.003285, 0.008442, 0.002225, 0.004687, 0.002385, 0.012292, 0.012243, 0.011152, 0.004751, 0.004675, 0.015231, 3.823, 23.75, 66.31, 1.646),
    ('QSDW_closed', 10.8, 'QSDW', 'GD', 80, 144, 0.013281, 0.010482, 0.009051, 0.008241, 0.009782, 0.00378, 0.008232, 0.002635, 0.005511, 0.002915, 0.014901, 0.009508, 0.013562, 0.000979, 0.006037, 0.019361, 3.804, 23.75, 66.31, 1.646),
    ('BD_res_closed', 10.8, 'BD', 'GD', 80, 144, -0.0022, -0.001365, 0.000832, -0.012404, -0.000542, -0.00133, 0.000147, -0.001116, -0.008996, -0.004774, 0.000261, -0.025128, 0.001295, -0.017664, 0.011086, 0.013293, 6.319, 32.5, 80.58, 2.001),
    ('BD_pure_M10.8', 10.8, 'BD_PURE', 'GD', 80, 144, -1.1e-05, -0.001889, -0.003822, -6.4e-05, -0.005876, 0.002598, -0.006087, 0.001595, -0.002048, -0.000186, -0.003656, 0.008363, -0.011049, 0.00601, 0.014393, 0.010797, 5.916, 12.5, 66.31, 1.646),
    ('CONV_QSDW_128x224', 10.8, 'QSDW', 'GD', 128, 224, 0.01202, 0.009041, 0.007211, 0.007897, 0.008113, 0.003761, 0.006865, 0.00251, 0.004953, 0.003113, 0.013693, 0.00812, 0.012625, -0.002399, 0.004206, 0.019531, 3.836, 22.5, 66.31, 1.646),
    ('CONV_BDres_128x224', 10.8, 'BD', 'GD', 128, 224, -0.000965, -0.000758, 7.7e-05, -0.010831, 0.000674, -0.00125, 0.001206, -0.001301, -0.009375, -0.004048, 0.001491, -0.022606, 0.002284, -0.013513, 0.009306, 0.013557, 7.343, 34.55, 80.58, 2.001),
]


# =============================================================================
# MODULE 1: Exact Re-Audit of Sanchez-Menguiano et al. (2020, 2001.03450) Table 1
# =============================================================================

def audit_sm20_table1():
    print("=" * 74)
    print("MODULE 1: Exact Re-Audit of VLT/MUSE Catalog (arXiv:2001.03450, Table 1)")
    print("=" * 74)
    assert len(SM20_TABLE1) == 45

    dhii = np.array([r[5] for r in SM20_TABLE1], dtype=float)
    dsp  = np.array([np.nan if r[7] is None else r[7] for r in SM20_TABLE1], dtype=float)
    logM = np.array([np.nan if r[2] is None else r[2] for r in SM20_TABLE1], dtype=float)
    arm  = np.array([r[3] for r in SM20_TABLE1])
    bar  = np.array([r[4] for r in SM20_TABLE1])

    sp_ok = np.isfinite(dsp)
    assert int(np.sum(sp_ok)) == 33

    # Group splits (HII)
    hi_h = dhii[logM >= 11.0]
    lo_h = dhii[logM < 11.0]
    gd_h = dhii[arm == "GD"]
    fl_h = dhii[arm == "F"]
    b_h  = dhii[bar == "B"]
    u_h  = dhii[bar == "U"]

    d_mass_h = float(np.mean(hi_h) - np.mean(lo_h))
    d_gd_h   = float(np.mean(gd_h) - np.mean(fl_h))
    d_bar_h  = float(np.mean(b_h)  - np.mean(u_h))

    # Group splits (spaxel)
    hi_s = dsp[sp_ok & (logM >= 11.0)]
    lo_s = dsp[sp_ok & (logM < 11.0)]
    gd_s = dsp[sp_ok & (arm == "GD")]
    fl_s = dsp[sp_ok & (arm == "F")]
    b_s  = dsp[sp_ok & (bar == "B")]
    u_s  = dsp[sp_ok & (bar == "U")]

    d_mass_s = float(np.mean(hi_s) - np.mean(lo_s))
    d_gd_s   = float(np.mean(gd_s) - np.mean(fl_s))
    d_bar_s  = float(np.mean(b_s)  - np.mean(u_s))

    # Exact decomposition of B-U spaxel vs HII jump on the SAME 32 galaxies
    b_h32 = dhii[sp_ok & (bar == "B")]
    u_h32 = dhii[sp_ok & (bar == "U")]
    d_bar_h32 = float(np.mean(b_h32) - np.mean(u_h32))
    sel_shift = d_bar_h32 - d_bar_h

    diff_b = b_s - b_h32
    diff_u = u_s - u_h32
    op_shift = float(np.mean(diff_b) - np.mean(diff_u))
    t_pair, p_pair = stats.ttest_ind(diff_b, diff_u)

    # Exact mass regressions & multivariate OLS
    vm = np.isfinite(logM)
    reg_h = stats.linregress(logM[vm], dhii[vm])
    reg_s = stats.linregress(logM[sp_ok], dsp[sp_ok])

    # Multivariate OLS: Delta(O/H) ~ 1 + (logM - 11) + I(GD) + I(Bar)
    def multi_ols(mask, yvals):
        X = np.column_stack([
            np.ones(int(np.sum(mask))),
            logM[mask] - 11.0,
            (arm[mask] == "GD").astype(float),
            (bar[mask] == "B").astype(float),
        ])
        y = yvals[mask]
        beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
        resid = y - X @ beta
        dof = len(y) - X.shape[1]
        se = np.sqrt(np.diag((np.sum(resid**2) / dof) * np.linalg.inv(X.T @ X)))
        pvals = 2.0 * stats.t.sf(np.abs(beta / se), dof)
        r2 = 1.0 - np.var(resid) / np.var(y)
        return beta, se, pvals, r2

    m_h = vm & np.isin(arm, ["GD", "F"]) & np.isin(bar, ["B", "U"])
    m_s = sp_ok & np.isin(arm, ["GD", "F"]) & np.isin(bar, ["B", "U"])
    bh, seh, ph, r2h = multi_ols(m_h, dhii)
    bs, ses, ps, r2s = multi_ols(m_s, dsp)

    print(f"HII (N=45): mean={np.mean(dhii):+.4f}, Mass(>=11 - <11)={d_mass_h:+.4f} (KS p={stats.ks_2samp(hi_h,lo_h).pvalue:.4f}), "
          f"GD-F={d_gd_h:+.4f} (KS p={stats.ks_2samp(gd_h,fl_h).pvalue:.4f}), B-U={d_bar_h:+.4f} (KS p={stats.ks_2samp(b_h,u_h).pvalue:.4f})")
    print(f"Spaxel (N=33): mean={np.mean(dsp[sp_ok]):+.4f}, Mass={d_mass_s:+.4f} (KS p={stats.ks_2samp(hi_s,lo_s).pvalue:.4f}), "
          f"GD-F={d_gd_s:+.4f} (KS p={stats.ks_2samp(gd_s,fl_s).pvalue:.4f}), B-U={d_bar_s:+.4f} (KS p={stats.ks_2samp(b_s,u_s).pvalue:.4f})")
    print(f"Paired B-U decomposition (same 32 galaxies): total jump={d_bar_s - d_bar_h:+.4f} = "
          f"selection({sel_shift:+.4f}) + within-galaxy operator({op_shift:+.4f}, t={t_pair:.3f}, p={p_pair:.4f})")
    print(f"  Mean(sp - HII): Barred(N=18)={np.mean(diff_b):+.4f}, Unbarred(N=14)={np.mean(diff_u):+.4f}, "
          f"GD(N=22)={np.mean(gd_s - dhii[sp_ok & (arm=='GD')]):+.4f}, F(N=10)={np.mean(fl_s - dhii[sp_ok & (arm=='F')]):+.4f}")
    print(f"Univariate mass OLS: HII={reg_h.slope:+.4f}+/-{reg_h.stderr:.4f} (r={reg_h.rvalue:.3f}, p={reg_h.pvalue:.4f}); "
          f"Spaxel={reg_s.slope:+.4f}+/-{reg_s.stderr:.4f} (r={reg_s.rvalue:.3f}, p={reg_s.pvalue:.4f})")
    print(f"Multivariate OLS HII (N={int(np.sum(m_h))}, R2={r2h:.3f}): "
          f"bM={bh[1]:+.4f} (p={ph[1]:.4f}), bGD={bh[2]:+.4f} (p={ph[2]:.4f}), bB={bh[3]:+.4f} (p={ph[3]:.4f})")
    print(f"Multivariate OLS Sp  (N={int(np.sum(m_s))}, R2={r2s:.3f}): "
          f"bM={bs[1]:+.4f} (p={ps[1]:.4f}), bGD={bs[2]:+.4f} (p={ps[2]:.4f}), bB={bs[3]:+.4f} (p={ps[3]:.4f})")

    # Check exact quantitative assertions
    assert abs(d_mass_h - 0.0149) < 0.0005
    assert abs(d_gd_h   - 0.0148) < 0.0005
    assert abs(d_bar_h  - 0.0046) < 0.0005
    assert abs(d_mass_s - 0.0207) < 0.0005
    assert abs(d_gd_s   - 0.0189) < 0.0005
    assert abs(d_bar_s  - 0.0141) < 0.0005
    assert abs((sel_shift + op_shift) - (d_bar_s - d_bar_h)) < 1e-12
    assert abs(sel_shift - 0.0026) < 0.0005
    assert abs(op_shift  - 0.0069) < 0.0005
    assert abs(p_pair    - 0.0439) < 0.001
    assert abs(reg_h.slope - 0.0236) < 0.0005
    assert abs(reg_s.slope - 0.0288) < 0.0005
    print("  [PASS] Module 1 assertions verified.")


# =============================================================================
# MODULE 2: Empirical Scaling Relations & Exact Analytical Transfer Function
# =============================================================================

def galaxy_params(logM, bar_present=False, morphology="GD"):
    M_star = 10.0 ** logM
    log_rgas = -0.695 * (logM - 10.0) - 0.545
    M_gas = M_star * (10.0 ** log_rgas)
    M_bar = M_star + M_gas
    f_gas = M_gas / M_bar
    V_flat = 10.0 ** ((np.log10(M_bar) - 1.99) / 3.85)
    R_e = 4.2 * (10.0 ** (0.22 * (logM - 10.5)))
    R_c = 0.35 * R_e
    R_g = 1.50 * R_e
    Sigma_g0 = M_gas / (2.0 * np.pi * (R_g ** 2) * 1.0e6)
    sigma_g = float(np.clip(9.0 + 1.5 * (logM - 10.0), 8.0, 12.5))
    OH_1Re = 8.59 - 0.125 * (max(0.0, 11.0 - logM) ** 1.35)
    Z_O_1Re = Z_O_SOLAR * (10.0 ** (OH_1Re - OH_SOLAR))
    x_m = np.clip((logM - 9.0) / 1.7, 0.0, 1.3)
    g_Re = -0.020 - 0.120 * np.tanh(1.35 * x_m)
    g_Re_eff = g_Re * (0.85 if bar_present else 1.0)
    g_R = g_Re_eff / R_e
    theta_p_deg = float(np.clip(26.0 - 8.133 * (logM - 9.6), 11.5, 28.0))
    if morphology == "F":
        theta_p_deg = min(30.0, theta_p_deg + 2.5)
    theta_p = np.deg2rad(theta_p_deg)
    f_g_KT = f_gas / (f_gas + 0.35 * (1.0 - f_gas))
    Q_eff = 1.5
    F_GD = float(np.clip(0.055 + 0.030 * (logM - 10.0), 0.040, 0.100))
    F_F  = float(np.clip(0.035 + 0.015 * (logM - 10.0), 0.025, 0.055))
    eps_sp_GD = F_GD * np.tan(theta_p) / 2.0
    eps_sp_F  = F_F * np.tan(theta_p) / 4.0
    eps_bar   = float(np.clip(0.065 + 0.020 * (logM - 10.5), 0.045, 0.095))
    return dict(
        logM=logM, M_star=M_star, M_gas=M_gas, M_bar=M_bar, f_gas=f_gas,
        f_g_KT=f_g_KT, Q_eff=Q_eff, V_flat=V_flat, R_e=R_e, R_c=R_c, R_g=R_g,
        Sigma_g0=Sigma_g0, sigma_g=sigma_g, OH_1Re=OH_1Re, Z_O_1Re=Z_O_1Re,
        g_Re=g_Re, g_Re_eff=g_Re_eff, g_R=g_R, theta_p_deg=theta_p_deg,
        theta_p=theta_p, F_GD=F_GD, F_F=F_F, eps_sp_GD=eps_sp_GD,
        eps_sp_F=eps_sp_F, eps_bar=eps_bar, R_bar=0.75 * R_e,
        R_CR_sp=2.00 * R_e, R_CR_bar=1.25 * 0.75 * R_e,
    )


def verify_analytical_theory():
    print("\n" + "=" * 74)
    print("MODULE 2: Empirical Scaling Relations & Analytical Transfer Functions")
    print("=" * 74)
    # Verify exact algebraic identities of the linear advection-diffusion-enrichment operator
    # (i*omega_D + gamma_diff) * dA_hat = -g_R * v_R1 + S_enr * exp(-i*omega_D*tau_SN)
    # with tight-winding continuity v_R1 = -(omega_D / k_R) * delta_Sig
    for logM in [9.5, 10.4, 10.8, 11.4]:
        p = galaxy_params(logM, bar_present=False, morphology="GD")
        R_ref = 1.35 * p["R_e"]
        Vc = p["V_flat"] * R_ref / np.sqrt(R_ref**2 + p["R_c"]**2)
        Om = Vc / R_ref
        Om_p = p["V_flat"] / np.sqrt(p["R_CR_sp"]**2 + p["R_c"]**2)
        m = 2.0
        k_R = m / (R_ref * np.tan(p["theta_p"]))
        k_tot = m / (R_ref * np.sin(p["theta_p"]))
        D_turb = (p["f_g_KT"] * p["Q_eff"] / (3.0 * np.sqrt(2.0))) * (p["sigma_g"]**2) / Om
        gamma_diff = D_turb * (k_tot**2)
        omega_D = m * (Om - Om_p)
        Pe_sp = abs(omega_D) / gamma_diff
        M_perp = R_ref * abs(Om - Om_p) * np.sin(p["theta_p"]) / p["sigma_g"]

        # Exact complex transfer function check:
        delta_sig = 0.5
        vR1 = -(omega_D / k_R) * delta_sig
        dA_exact = (-p["g_R"] * vR1) / (1j * omega_D + gamma_diff)
        # Closed-form real & imag parts:
        dA_closed = (abs(p["g_R"]) / k_R) * delta_sig * (
            -(omega_D * gamma_diff) / (omega_D**2 + gamma_diff**2)
            + 1j * (omega_D**2) / (omega_D**2 + gamma_diff**2)
        )
        assert abs(dA_exact - dA_closed) < 1e-15

        # Verify quadrature trailing-vs-leading sign: Re(dA * exp(i*psi)) at psi=-pi/2 (trailing) > 0
        val_trail = np.real(dA_exact * np.exp(-1j * np.pi / 2.0))
        val_lead  = np.real(dA_exact * np.exp(+1j * np.pi / 2.0))
        assert val_trail > 0.0 and val_lead < 0.0 and abs(val_trail + val_lead) < 1e-15

        # Verify delayed SNII phase factor: Re(exp(-i*w*tau) / (i*w + g)) = (g cos(w tau) - w sin(w tau)) / (w^2+g^2)
        tau_SN = 0.008 * GYR_TO_CODE
        T_enr_direct = np.real(np.exp(-1j * omega_D * tau_SN) / (1j * omega_D + gamma_diff))
        T_enr_closed = (gamma_diff * np.cos(omega_D * tau_SN) - omega_D * np.sin(omega_D * tau_SN)) / (omega_D**2 + gamma_diff**2)
        assert abs(T_enr_direct - T_enr_closed) < 1e-15

        print(f"  logM={logM:4.1f}: Vflat={p['V_flat']:5.1f} km/s, Re={p['R_e']:4.2f} kpc, f_g={p['f_gas']:.2f}, "
              f"tp={p['theta_p_deg']:4.1f} deg, |g_Re|={abs(p['g_Re']):.3f}, D_turb={D_turb*1e3:4.0f} pc km/s, "
              f"Pe_sp={Pe_sp:5.1f}, M_perp={M_perp:.2f}")

    # Check Krumholz & Ting (2018) Solar-circle normalization at MW mass (~10.75)
    p_mw = galaxy_params(10.75)
    Om_mw = p_mw["V_flat"] / np.sqrt((1.35 * p_mw["R_e"])**2 + p_mw["R_c"]**2)
    D_mw_pc_kms = (p_mw["f_g_KT"] * p_mw["Q_eff"] / (3.0 * np.sqrt(2.0))) * (p_mw["sigma_g"]**2) / Om_mw * 1e3
    assert 150.0 < D_mw_pc_kms < 400.0  # Krumholz & Ting (2018) MW ~ 190-300 pc km/s
    print("  [PASS] Module 2 analytical identities & scaling laws verified.")


# =============================================================================
# MODULE 3: LIVE Vectorized Pure-NumPy 2D Polar Compressible Hydro Solver
# =============================================================================

def _minmod_np(a, b):
    return np.where(a * b > 0.0, np.where(np.abs(a) < np.abs(b), a, b), 0.0)


def _sfr_np(sig, sig_tr, t_dep_H2, t_dep_HI):
    x2 = (sig / sig_tr) ** 2
    f_H2 = x2 / (1.0 + x2)
    return sig * (f_H2 / t_dep_H2 + (1.0 - f_H2) / t_dep_HI)


def _eval_accel_np(R, phi, t, theory, params, R_CR_sp, Omega_sp_ratio, t_ramp):
    NR, Nphi = len(R), len(phi)
    ramp = 0.5 * (1.0 - np.cos(np.pi * min(t / t_ramp, 1.0))) if t_ramp > 0.0 else 1.0
    V2 = params["V_flat"] ** 2
    R_e = params["R_e"]
    R_c = params["R_c"]
    r = R[:, None]
    inv_r = 1.0 / r
    p = phi[None, :]

    if theory == "AXI":
        z = np.zeros((NR, Nphi))
        return z, z, z

    if theory == "QSDW":
        m_sp = 2.0
        tan_tp = np.tan(params["theta_p"])
        k_log = m_sp / tan_tp
        Om_p = params["V_flat"] / np.sqrt(R_CR_sp**2 + R_c**2)
        u_in = (r - 0.42 * R_e) / (0.22 * R_e)
        u_out = (2.80 * R_e - r) / (0.30 * R_e)
        s_in = np.where(u_in <= 0.0, 0.0, np.where(u_in >= 1.0, 1.0, 3*u_in**2 - 2*u_in**3))
        ds_in = np.where((u_in <= 0.0) | (u_in >= 1.0), 0.0, 6*u_in*(1.0 - u_in) / (0.22 * R_e))
        s_out = np.where(u_out <= 0.0, 0.0, np.where(u_out >= 1.0, 1.0, 3*u_out**2 - 2*u_out**3))
        ds_out = np.where((u_out <= 0.0) | (u_out >= 1.0), 0.0, -6*u_out*(1.0 - u_out) / (0.30 * R_e))
        tap = s_in * s_out
        dtap = ds_in * s_out + s_in * ds_out
        amp = ramp * params["eps_sp_GD"] * V2 * tap
        damp = ramp * params["eps_sp_GD"] * V2 * dtap
        psi = m_sp * (p - Om_p * t) + k_log * np.log(r / R_e)
        c, s = np.cos(psi), np.sin(psi)
        return damp * c - amp * s * (k_log * inv_r), -amp * s * m_sp * inv_r, -amp * c

    if theory == "BD":
        R_bar = params["R_bar"]
        Om_bar = params["V_flat"] / np.sqrt(params["R_CR_bar"]**2 + R_c**2)
        Om_p = Om_bar * Omega_sp_ratio
        u_out = (2.80 * R_e - r) / (0.30 * R_e)
        s_out = np.where(u_out <= 0.0, 0.0, np.where(u_out >= 1.0, 1.0, 3*u_out**2 - 2*u_out**3))
        ds_out = np.where((u_out <= 0.0) | (u_out >= 1.0), 0.0, -6*u_out*(1.0 - u_out) / (0.30 * R_e))
        u = r / R_bar
        u2 = u * u
        norm_b = 1.0 / 0.1859032006
        gb = norm_b * u2 / ((1.0 + u2) ** 2.5)
        dgb = norm_b * (2.0 * u * (1.0 + u2) - 5.0 * u2 * u) / (((1.0 + u2) ** 3.5) * R_bar)
        amp_b = ramp * params["eps_bar"] * V2 * gb * s_out
        damp_b = ramp * params["eps_bar"] * V2 * (dgb * s_out + gb * ds_out)
        psi_b = 2.0 * (p - Om_bar * t)
        cb, sb = np.cos(psi_b), np.sin(psi_b)
        ph = -amp_b * cb
        aR = damp_b * cb
        aP = -amp_b * sb * 2.0 * inv_r

        u_in = (r - 0.85 * R_bar) / (0.35 * R_bar)
        s_in = np.where(u_in <= 0.0, 0.0, np.where(u_in >= 1.0, 1.0, 3*u_in**2 - 2*u_in**3))
        ds_in = np.where((u_in <= 0.0) | (u_in >= 1.0), 0.0, 6*u_in*(1.0 - u_in) / (0.35 * R_bar))
        tap = s_in * s_out
        dtap = ds_in * s_out + s_in * ds_out
        amp_s = ramp * 0.85 * params["eps_sp_GD"] * V2 * tap
        damp_s = ramp * 0.85 * params["eps_sp_GD"] * V2 * dtap
        k_log = 2.0 / np.tan(params["theta_p"])
        psi_s = 2.0 * (p - Om_p * t) + k_log * np.log(r / R_bar)
        cs, ss = np.cos(psi_s), np.sin(psi_s)
        ph -= amp_s * cs
        aR += damp_s * cs - amp_s * ss * (k_log * inv_r)
        aP -= amp_s * ss * 2.0 * inv_r
        return aR, aP, ph

    raise ValueError(theory)


def run_numpy_hydro(logM=10.8, theory="QSDW", NR=48, Nphi=84, t_end_gyr=0.35,
                    R_CR_over_Re=2.0, Omega_sp_ratio=1.0, y_O=0.010, g_Re_override=None,
                    accretion_mode="eq"):
    """Vectorized pure-NumPy 2D polar finite-volume MUSCL-RK2 + HLL solver."""
    params = galaxy_params(logM, bar_present=(theory == "BD"), morphology="GD")
    if g_Re_override is not None:
        params["g_Re_eff"] = g_Re_override
        params["g_R"] = g_Re_override / params["R_e"]

    R_e, R_c, R_g = params["R_e"], params["R_c"], params["R_g"]
    V_flat, c_eff = params["V_flat"], params["sigma_g"]
    c2 = c_eff * c_eff

    R_face = np.linspace(0.35 * R_e, 3.15 * R_e, NR + 1)
    R = 0.5 * (R_face[:-1] + R_face[1:])
    dR = R_face[1] - R_face[0]
    dphi = 2.0 * np.pi / Nphi
    phi = (np.arange(Nphi) + 0.5) * dphi

    Sig0 = params["Sigma_g0"] * np.exp(-R / R_g)
    Vc = V_flat * R / np.sqrt(R**2 + R_c**2)
    Om = Vc / R
    vphi0 = np.sqrt(np.maximum(Vc**2 - c2 * (R / R_g), 0.25 * Vc**2))
    OH_init = params["OH_1Re"] + params["g_R"] * (R - R_e)
    Zinit = Z_O_SOLAR * (10.0 ** (OH_init - OH_SOLAR))
    Z1Re = params["Z_O_1Re"]
    D_turb = (params["f_g_KT"] * params["Q_eff"] / (3.0 * np.sqrt(2.0))) * c2 / Om

    sig_tr = 10.0 * ((Z1Re / Z_O_SOLAR) ** (-0.5))
    t_dep_H2, t_dep_HI = 2.0 * GYR_TO_CODE, 20.0 * GYR_TO_CODE
    R_rec = 0.40
    tau_SN = 0.008 * GYR_TO_CODE
    sfr0 = _sfr_np(Sig0, sig_tr, t_dep_H2, t_dep_HI)
    Sig_acc = ((1.0 - R_rec) * sfr0) if accretion_mode == "eq" else np.zeros(NR)
    Z_acc = (0.20 * Zinit) if accretion_mode == "eq" else np.zeros(NR)

    damp = np.zeros(NR)
    n_sp = 5
    for i in range(n_sp):
        w = ((n_sp - i) / n_sp) ** 2
        damp[i] = w * Om[i]
        damp[NR - 1 - i] = w * Om[NR - 1 - i]

    R_CR_sp = R_CR_over_Re * R_e
    t_end = t_end_gyr * GYR_TO_CODE
    t_ramp = 0.08 * GYR_TO_CODE

    U = np.zeros((7, NR, Nphi))
    U[0] = Sig0[:, None]
    U[2] = (R * Sig0 * vphi0)[:, None]
    U[3] = (Sig0 * Zinit)[:, None]
    U[4] = (Sig0 * Zinit)[:, None]
    U[5] = (Sig0 * Z1Re)[:, None]
    U[6] = (y_O * sfr0 * tau_SN)[:, None]

    r_col = R[:, None]
    rm_col = R_face[:-1, None]
    rp_col = R_face[1:, None]
    aR_axi = -(V_flat**2) * r_col / (r_col**2 + R_c**2)
    Df_R = 0.5 * (D_turb[:-1] + D_turb[1:])[:, None] / dR
    Di_P = (D_turb / (R * dphi))[:, None]

    def rhs_fn(U_in, t_cur):
        aR_na, aP_na, _ = _eval_accel_np(R, phi, t_cur, theory, params, R_CR_sp, Omega_sp_ratio, t_ramp)
        sig = np.maximum(U_in[0], 1e-6)
        inv_s = 1.0 / sig
        prim = np.empty_like(U_in)
        prim[0] = sig
        prim[1] = U_in[1] * inv_s
        prim[2] = U_in[2] * inv_s / r_col
        prim[3:] = U_in[3:] * inv_s

        # Radial fluxes (faces 1..NR-1)
        FR = np.zeros((7, NR + 1, Nphi))
        p_pad = np.pad(prim, ((0, 0), (1, 1), (0, 0)), mode="edge")
        dp_b = p_pad[:, 1:-1, :] - p_pad[:, :-2, :]
        dp_f = p_pad[:, 2:, :]   - p_pad[:, 1:-1, :]
        slope_r = _minmod_np(dp_b, dp_f)
        pL = prim[:, :-1, :] + 0.5 * slope_r[:, :-1, :]
        pR = prim[:, 1:, :]  - 0.5 * slope_r[:, 1:, :]
        sL, sR = np.maximum(pL[0], 1e-6), np.maximum(pR[0], 1e-6)
        vRL, vRR = pL[1], pR[1]
        vPL, vPR = pL[2], pR[2]
        SL = np.minimum(vRL, vRR) - c_eff
        SR = np.maximum(vRL, vRR) + c_eff
        f0L, f0R = sL * vRL, sR * vRR
        f1L, f1R = f0L * vRL + c2 * sL, f0R * vRR + c2 * sR
        f2L, f2R = f0L * vPL, f0R * vPR
        inv_dS = 1.0 / np.maximum(SR - SL, 1e-12)
        slsr = SL * SR
        F0 = np.where(SL >= 0.0, f0L, np.where(SR <= 0.0, f0R, (SR*f0L - SL*f0R + slsr*(sR - sL)) * inv_dS))
        F1 = np.where(SL >= 0.0, f1L, np.where(SR <= 0.0, f1R, (SR*f1L - SL*f1R + slsr*(f0R - f0L)) * inv_dS))
        F2 = np.where(SL >= 0.0, f2L, np.where(SR <= 0.0, f2R, (SR*f2L - SL*f2R + slsr*(sR*vPR - sL*vPL)) * inv_dS))
        FR[0, 1:NR] = F0; FR[1, 1:NR] = F1; FR[2, 1:NR] = F2
        sig_f = 0.5 * (prim[0, :-1] + prim[0, 1:])
        for k in range(3, 7):
            Fk = F0 * np.where(F0 >= 0.0, pL[k], pR[k])
            if k < 6:
                Fk = Fk - sig_f * Df_R * (prim[k, 1:] - prim[k, :-1])
            FR[k, 1:NR] = Fk
        FR[1, 0] = c2 * prim[0, 0]
        FR[1, NR] = c2 * prim[0, NR - 1]

        # Azimuthal fluxes (periodic)
        p_m1 = np.roll(prim,  1, axis=2)
        p_p1 = np.roll(prim, -1, axis=2)
        slope_p = _minmod_np(prim - p_m1, p_p1 - prim)
        qL = prim + 0.5 * slope_p
        qR = np.roll(prim - 0.5 * slope_p, -1, axis=2)
        sL, sR = np.maximum(qL[0], 1e-6), np.maximum(qR[0], 1e-6)
        vRL, vRR = qL[1], qR[1]
        vPL, vPR = qL[2], qR[2]
        SL = np.minimum(vPL, vPR) - c_eff
        SR = np.maximum(vPL, vPR) + c_eff
        f0L, f0R = sL * vPL, sR * vPR
        f1L, f1R = f0L * vRL, f0R * vRR
        f2L, f2R = f0L * vPL + c2 * sL, f0R * vPR + c2 * sR
        inv_dS = 1.0 / np.maximum(SR - SL, 1e-12)
        slsr = SL * SR
        FP = np.empty((7, NR, Nphi))
        F0p = np.where(SL >= 0.0, f0L, np.where(SR <= 0.0, f0R, (SR*f0L - SL*f0R + slsr*(sR - sL)) * inv_dS))
        FP[0] = F0p
        FP[1] = np.where(SL >= 0.0, f1L, np.where(SR <= 0.0, f1R, (SR*f1L - SL*f1R + slsr*(sR*vRR - sL*vRL)) * inv_dS))
        FP[2] = np.where(SL >= 0.0, f2L, np.where(SR <= 0.0, f2R, (SR*f2L - SL*f2R + slsr*(f0R - f0L)) * inv_dS))
        sig_fp = 0.5 * (prim[0] + p_p1[0])
        for k in range(3, 7):
            Fk = F0p * np.where(F0p >= 0.0, qL[k], qR[k])
            if k < 6:
                Fk = Fk - sig_fp * Di_P * (p_p1[k] - prim[k])
            FP[k] = Fk

        FP_m1 = np.roll(FP, 1, axis=2)
        div = (rp_col * FR[:, 1:, :] - rm_col * FR[:, :-1, :]) / (r_col * dR) + (FP - FP_m1) / (r_col * dphi)
        div[2] = (rp_col**2 * FR[2, 1:, :] - rm_col**2 * FR[2, :-1, :]) / (r_col * dR) + (FP[2] - FP_m1[2]) / dphi

        sfr = _sfr_np(sig, sig_tr, t_dep_H2, t_dep_HI)
        gas_sink = (1.0 - R_rec) * sfr
        net_gas = Sig_acc[:, None] - gas_sink
        ej_rel = U_in[6] / tau_SN

        rhs = -div
        rhs[0] += net_gas
        rhs[1] += (sig * prim[2]**2 + c2 * sig) / r_col + sig * (aR_axi + aR_na) + net_gas * prim[1]
        rhs[2] += r_col * sig * aP_na + net_gas * (r_col * prim[2])
        rhs[3] += ej_rel - gas_sink * prim[3] + (Sig_acc * Z_acc)[:, None]
        rhs[4] += net_gas * prim[4]
        rhs[5] += ej_rel + net_gas * prim[5]
        rhs[6] += y_O * sfr - ej_rel

        if np.any(damp > 0.0):
            dm = damp[:, None]
            rhs[0] -= dm * (U_in[0] - Sig0[:, None])
            rhs[1] -= dm * U_in[1]
            rhs[2] -= dm * (U_in[2] - (R * Sig0 * vphi0)[:, None])
            rhs[3] -= dm * (U_in[3] - (Sig0 * Zinit)[:, None])
            rhs[4] -= dm * (U_in[4] - (Sig0 * Zinit)[:, None])
            rhs[5] -= dm * (U_in[5] - (Sig0 * Z1Re)[:, None])
            rhs[6] -= dm * (U_in[6] - (y_O * sfr0 * tau_SN)[:, None])
        return rhs

    t = 0.0
    nsteps = 0
    dt_diff = float(np.min(0.22 * np.minimum(dR**2, (R * dphi)**2) / np.maximum(D_turb, 1e-12)))
    while t < t_end - 1e-12:
        sig = np.maximum(U[0], 1e-6)
        vR_abs = np.abs(U[1] / sig)
        vP_abs = np.abs(U[2] / (sig * r_col))
        rate = np.max((vR_abs + c_eff) / dR + (vP_abs + c_eff) / (r_col * dphi))
        dt = min(0.38 / rate, dt_diff, t_end - t)
        U1 = U + dt * rhs_fn(U, t)
        U1[0] = np.maximum(U1[0], 1e-5)
        U1[3:] = np.maximum(U1[3:], 0.0)
        U = 0.5 * (U + U1 + dt * rhs_fn(U1, t + dt))
        U[0] = np.maximum(U[0], 1e-5)
        U[3:] = np.maximum(U[3:], 0.0)
        t += dt
        nsteps += 1

    _, _, Phi_na = _eval_accel_np(R, phi, t_end, theory, params, R_CR_sp, Omega_sp_ratio, t_ramp)
    sig = U[0]
    sfr = _sfr_np(sig, sig_tr, t_dep_H2, t_dep_HI)
    return dict(params=params, R=R, phi=phi, dR=dR, dphi=dphi, nsteps=nsteps,
                sig=sig, vR=U[1]/sig, Zf=U[3]/sig, Za=U[4]/sig, Ze=U[5]/sig,
                sfr=sfr, Phi_na=Phi_na, Zinit=Zinit, theory=theory)


def measure_spot(res):
    R, phi = res["R"], res["phi"]
    R_e = res["params"]["R_e"]
    R_min = max(0.65 * R_e, 0.95 * res["params"]["R_bar"]) if res["theory"] == "BD" else 0.65 * R_e
    rmask = (R >= R_min) & (R <= 2.35 * R_e)
    R_s = R[rmask]
    area = R_s[:, None] * np.ones((1, len(phi)))
    to_OH = lambda Z: OH_SOLAR + np.log10(np.maximum(Z, 1e-8) / Z_O_SOLAR)
    OHf, OHa, OHe = to_OH(res["Zf"][rmask]), to_OH(res["Za"][rmask]), to_OH(res["Ze"][rmask])
    sfr_s, Phi_s = res["sfr"][rmask], res["Phi_na"][rmask]

    sigR = max(0.4, 0.17 / res["dR"])
    sigP = max(0.4, 0.17 / (np.median(R_s) * res["dphi"]))
    sfr_sm = gaussian_filter(sfr_s, sigma=(sigR, sigP), mode=("nearest", "wrap"))
    sm = lambda OH: gaussian_filter(sfr_s * OH, sigma=(sigR, sigP), mode=("nearest", "wrap")) / np.maximum(sfr_sm, 1e-30)

    arm_gas = sfr_s >= np.quantile(sfr_s, 0.75, axis=1, keepdims=True)
    arm_pot = Phi_s <= np.quantile(Phi_s, 0.25, axis=1, keepdims=True)
    sfr_med = np.median(sfr_s, axis=1, keepdims=True)
    w_sp  = np.where(sfr_sm > 0.10 * np.median(sfr_sm, axis=1, keepdims=True), area, 0.0)
    w_hii = np.where(sfr_s > 0.50 * sfr_med, area * np.minimum(sfr_s / np.maximum(sfr_med, 1e-30), 3.0)**0.5, 0.0)
    w_Ha  = np.where(sfr_s > 0.50 * sfr_med, area * sfr_s, 0.0)

    def con(OH, am, w):
        dOH = OH - np.sum(OH * w, axis=1, keepdims=True) / np.maximum(np.sum(w, axis=1, keepdims=True), 1e-30)
        wa, wi = w * am, w * (~am)
        return float(np.sum(dOH * wa) / np.sum(wa) - np.sum(dOH * wi) / np.sum(wi))

    return dict(
        sp=con(sm(OHf), arm_gas, w_sp),
        hii=con(OHf, arm_gas, w_hii),
        p36=con(OHf, arm_pot, w_Ha),
        adv=con(sm(OHa), arm_gas, w_sp),
        enr=con(sm(OHe), arm_gas, w_sp),
    )


def verify_live_numpy_hydro():
    print("\n" + "=" * 74)
    print("MODULE 3: LIVE Pure-NumPy 2D Polar Compressible Hydrodynamic Verification")
    print("=" * 74)
    t0 = time.time()
    # 3a. Axisymmetric equilibrium test
    r_axi = run_numpy_hydro(logM=10.8, theory="AXI", NR=48, Nphi=64, t_end_gyr=0.15, y_O=0.0, accretion_mode="none")
    max_vR = float(np.max(np.abs(r_axi["vR"][7:-7])))
    max_dOH = float(np.max(np.abs(np.log10(r_axi["Za"][7:-7] / r_axi["Zinit"][7:-7, None]))))
    print(f"  [3a] Axisymmetric equilibrium (48x64, {r_axi['nsteps']} steps): "
          f"max|vR|={max_vR:.3e} km/s, max|dOH_adv|={max_dOH:.3e} dex")
    assert max_vR < 0.05 and max_dOH < 1e-3

    # 3b. Uniform-Z shock constancy test
    r_unif = run_numpy_hydro(logM=10.8, theory="QSDW", NR=48, Nphi=84, t_end_gyr=0.25,
                             R_CR_over_Re=2.0, y_O=0.0, g_Re_override=0.0, accretion_mode="none")
    z0 = r_unif["params"]["Z_O_1Re"]
    err_Z = float(np.max(np.abs(r_unif["Za"][7:-7] - z0)) / z0)
    sig_ratio = float(np.max(r_unif["sig"][7:-7]) / np.min(r_unif["sig"][7:-7]))
    print(f"  [3b] Uniform-Z nonlinear shock constancy (Sig_max/Sig_min={sig_ratio:.2f}): max|dZ|/Z0={err_Z:.3e}")
    assert sig_ratio > 2.5 and err_Z < 1e-13

    # 3c. Live 3-regime hydrodynamic spot-check at logM = 10.8
    r_in  = run_numpy_hydro(logM=10.8, theory="QSDW", NR=48, Nphi=84, t_end_gyr=0.35, R_CR_over_Re=2.0)
    r_out = run_numpy_hydro(logM=10.8, theory="QSDW", NR=48, Nphi=84, t_end_gyr=0.35, R_CR_over_Re=1.2)
    r_bd  = run_numpy_hydro(logM=10.8, theory="BD",   NR=48, Nphi=84, t_end_gyr=0.35, Omega_sp_ratio=1.0)
    m_in, m_out, m_bd = measure_spot(r_in), measure_spot(r_out), measure_spot(r_bd)
    print(f"  [3c] Live QSDW inside CR (R_CR=2.0Re): sp={m_in['sp']:+.4f}, HII={m_in['hii']:+.4f}, "
          f"3.6um={m_in['p36']:+.4f} (adv={m_in['adv']:+.4f}, enr={m_in['enr']:+.4f})")
    print(f"  [3c] Live QSDW outside CR(R_CR=1.2Re): sp={m_out['sp']:+.4f}, HII={m_out['hii']:+.4f}, "
          f"3.6um={m_out['p36']:+.4f} (adv={m_out['adv']:+.4f}, enr={m_out['enr']:+.4f})")
    print(f"  [3c] Live Fast Bar-Locked(BD-lock)   : sp={m_bd['sp']:+.4f}, HII={m_bd['hii']:+.4f}, "
          f"3.6um={m_bd['p36']:+.4f} (adv={m_bd['adv']:+.4f}, enr={m_bd['enr']:+.4f})")
    print(f"  Live pure-NumPy hydro runtime: {time.time() - t0:.2f}s")

    # Core physical assertions reproduced live without Numba!
    assert m_in["sp"] > 0.008 and m_in["adv"] > 0.005 and m_in["enr"] > 0.002
    assert m_in["sp"] > m_in["hii"] > m_in["p36"]  # Exact operator ordering!
    assert m_out["adv"] < -0.003                   # Exact corotation sign reversal!
    assert m_bd["adv"]  < -0.002                   # Exact fast-bar outside-CR negative advection!
    print("  [PASS] Module 3 live pure-NumPy hydrodynamic tests verified.")


# =============================================================================
# MODULE 4: Full 41-Simulation High-Resolution Campaign Audit & Reconciliation
# =============================================================================

def verify_campaign_41():
    print("\n" + "=" * 74)
    print("MODULE 4: Full 41-Simulation High-Resolution Campaign Audit (80x144 & 128x224)")
    print("=" * 74)
    assert len(CAMPAIGN_41) == 41
    by_tag = {r[0]: r for r in CAMPAIGN_41}
    # Columns: 0:tag, 1:logM, 2:theory, 3:morph, 4:NR, 5:Nphi,
    # 6:sp, 7:hii, 8:Ha, 9:p36, 10:adv_sp, 11:enr_sp, 12:adv_hii, 13:enr_hii,
    # 14:adv_36, 15:enr_36, 16:inCR_sp, 17:outCR_sp, 18:inCR_adv, 19:outCR_adv,
    # 20:TL_in, 21:sig_full, 22:SFR_ai, 23:phase_gp, 24:Pe_sp, 25:M_perp

    masses = [9.5, 10.0, 10.4, 10.8, 11.1, 11.4]
    def get_series(prefix):
        sp, hi, p36, adv, enr = [], [], [], [], []
        for lm in masses:
            t1 = f"{prefix}{lm:.1f}" + ("_s1" if prefix == "TD_F_M" else "")
            r1 = by_tag[t1]
            if prefix == "TD_F_M" and f"{prefix}{lm:.1f}_s2" in by_tag:
                r2 = by_tag[f"{prefix}{lm:.1f}_s2"]
                sp.append(0.5*(r1[6]+r2[6])); hi.append(0.5*(r1[7]+r2[7])); p36.append(0.5*(r1[9]+r2[9]))
                adv.append(0.5*(r1[10]+r2[10])); enr.append(0.5*(r1[11]+r2[11]))
            else:
                sp.append(r1[6]); hi.append(r1[7]); p36.append(r1[9]); adv.append(r1[10]); enr.append(r1[11])
        return np.array(sp), np.array(hi), np.array(p36), np.array(adv), np.array(enr)

    q_sp, q_hi, q_36, q_adv, q_enr = get_series("QSDW_GD_M")
    t_sp, t_hi, t_36, t_adv, t_enr = get_series("TD_F_M")
    bl_sp, bl_hi, bl_36, bl_adv, bl_enr = get_series("BD_lock_M")
    br_sp, br_hi, br_36, br_adv, br_enr = get_series("BD_res_M")

    sq = stats.linregress(masses, q_sp)
    st = stats.linregress(masses, t_sp)
    print(f"  QSDW-GD mass slope (sp): {sq.slope:+.4f} dex/dex (r={sq.rvalue:+.2f}), range [{q_sp.min():+.4f}, {q_sp.max():+.4f}]")
    print(f"  TD-F    mass slope (sp): {st.slope:+.4f} dex/dex (r={st.rvalue:+.2f}), range [{t_sp.min():+.4f}, {t_sp.max():+.4f}], mean adv={np.mean(t_adv):+.4f} dex")
    print(f"  GD vs F at fixed mass (logM=10.4..11.1): mean(QSDW-GD - TD-F) = {np.mean(q_sp[2:5] - t_sp[2:5]):+.4f} dex (sp), {np.mean(q_hi[2:5] - t_hi[2:5]):+.4f} dex (HII)")
    print(f"  Operator attenuation QSDW-GD: mean(3.6um / sp) = {np.mean(q_36 / q_sp):.3f} ({(1 - np.mean(q_36/q_sp))*100:.1f}% reduction)")
    print(f"  Operator shift (sp - HII): QSDW-GD={np.mean(q_sp-q_hi):+.4f}, BD-lock={np.mean(bl_sp-bl_hi):+.4f}, TD-F={np.mean(t_sp-t_hi):+.4f}")

    # Corotation sweep at logM=10.8
    cr_tags = [("1.2", "QSDW_CR1.2"), ("1.6", "QSDW_CR1.6"), ("2.0", "QSDW_GD_M10.8"), ("2.6", "QSDW_CR2.6")]
    cr_str = ", ".join(f"{r}:sp={by_tag[t][6]:+.4f}(adv={by_tag[t][10]:+.4f})" for r, t in cr_tags)
    print(f"  Corotation sweep (R_CR/Re): {cr_str}")

    # High-res convergence (80x144 vs 128x224)
    dq_conv = abs(by_tag["CONV_QSDW_128x224"][6] - by_tag["QSDW_GD_M10.8"][6])
    db_conv = abs(by_tag["CONV_BDres_128x224"][6] - by_tag["BD_res_M10.8"][6])
    dsig_conv = abs(by_tag["CONV_QSDW_128x224"][21] - by_tag["QSDW_GD_M10.8"][21])
    print(f"  Resolution convergence (80x144 -> 128x224): |d_sp(QSDW)|={dq_conv:.4f}, |d_sp(BD-res)|={db_conv:.4f}, |d_sig(QSDW)|={dsig_conv:.4f} dex")

    # Diffusion ablation (16x dynamic range: 0.25x to 4x Krumholz-Ting)
    d025, d400 = by_tag["QSDW_D0.25"], by_tag["QSDW_D4.00"]
    print(f"  Diffusion ablation (0.25x -> 4.0x D_turb): sp={d025[6]:+.4f} -> {d400[6]:+.4f} dex; sigma(O/H)={d025[21]:.4f} -> {d400[21]:.4f} dex")

    # PHANGS-MUSE population synthesis (mean logM=10.43, 15/19 = 78.9% barred, 4/19 = 21.1% unbarred, 3.6um Halpha-wt)
    f_bar_phangs = 15.0 / 19.0
    # At logM = 10.4: unbarred QSDW-GD 3.6um = +0.0071, barred 50/50 BD-lock/BD-res 3.6um = 0.5*(-0.0069 + -0.0004) = -0.00365
    phangs_pred = (1.0 - f_bar_phangs) * by_tag["QSDW_GD_M10.4"][9] + f_bar_phangs * 0.5 * (by_tag["BD_lock_M10.4"][9] + by_tag["BD_res_M10.4"][9])
    print(f"  PHANGS-MUSE population synthesis (logM~10.4, 79% barred, 3.6um mask): predicted Delta(O/H) = {phangs_pred:+.4f} dex (obs ~0.00 dex!)")

    # Assertions on all key scientific claims
    assert abs(sq.slope - 0.0045) < 0.0005
    assert abs(st.slope - 0.0021) < 0.0005
    assert abs(np.mean(t_adv)) < 0.0005                  # Exact TD-F advection cancellation
    assert np.all(q_sp > t_sp)                           # QSDW-GD > TD-F at all masses
    assert np.all(q_sp > q_hi) and np.all(q_sp > q_36)   # Exact QSDW operator ordering at all masses
    assert np.all((bl_sp - bl_hi) > 0.0)                 # BD-lock sp > HII at all 6 masses
    assert by_tag["QSDW_CR1.2"][6] < 0.0 < by_tag["QSDW_CR2.6"][6]
    assert dq_conv < 0.0020 and db_conv < 0.0015 and dsig_conv < 0.0005
    assert d400[21] < d025[21]                           # Higher diffusion lowers sigma(O/H)
    assert abs(phangs_pred) < 0.003                      # Reconciles PHANGS-MUSE null result!
    print("  [PASS] Module 4 full 41-run campaign assertions verified.")


if __name__ == "__main__":
    t_start = time.time()
    audit_sm20_table1()
    verify_analytical_theory()
    verify_live_numpy_hydro()
    verify_campaign_41()
    print("\n" + "=" * 74)
    print(f"ALL ASSERTIONS PASSED in {time.time() - t_start:.2f}s wall time.")
    print("=" * 74)
