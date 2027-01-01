#!/usr/bin/env python3
"""
Standalone verification script for PC-004048 (PC-4048):
"Predicting the dependence of arm-interarm gas metallicity contrasts on galaxy
mass, arm class, and bars across spiral theories."

Dependencies: Python 3 standard library + numpy + scipy ONLY (imports run_suite
from the same directory and strictly forces backend="numpy"; never imports numba,
uses no network, and finishes in < 5 minutes).

Verifies:
  1. Exact re-audit of the 45-galaxy VLT/MUSE catalog (Sanchez-Menguiano et al.
     2020, arXiv:2001.03450, Table 1): subsample splits, KS tests, OLS regressions,
     and exact decomposition of the barred-unbarred spaxel vs. H II jump into
     sample-selection (+0.0026 dex) and paired within-galaxy shift (+0.0069 dex,
     t=2.104, p=0.0439: barred +0.0038 vs. unbarred -0.0031 dex).
  2. Empirical scaling laws and EXACT two-pole advection-diffusion-enrichment
     transfer functions:
       - Exact exponential-release reservoir response H_res = 1/(1 + i*omega_D*tau_SN)
         (NOT the erroneous pure delay exp(-i*omega_D*tau_SN)),
       - Bounded reservoir phase lag |phi_SN| = |arctan(omega_D*tau_SN)| < pi/2
         and low-pass amplitude attenuation (1 + omega_D^2*tau_SN^2)^(-1/2),
       - Cascaded two-pole transfer function T_enr = [(1+i*omega_D*tau_SN)*(i*omega_D+gamma_tot)]^(-1),
         exact real/imaginary parts, and sign-crossover frequency omega_crit = sqrt(gamma_tot/tau_SN).
  3. LIVE pure-NumPy 2D polar compressible chemodynamical solver verification
     (calling run_suite.run_hydro with backend="numpy" exclusively):
       (a) Exact axisymmetric hydrostatic + chemical equilibrium (WITH y_O=0.010 & accretion),
       (b) Uniform-Z constancy across a nonlinear spiral shock (< 1e-13),
       (c) Live linear-amplitude PDE verification that the reservoir Fourier response
           matches H_res = 1/(1 + i*omega_D*tau_SN) and refutes exp(-i*omega_D*tau_SN),
       (d) Live 5-regime hydrodynamic spot-check at log(M*/Msun) = 10.8 across
           QSDW inside CR, QSDW outside CR (R_CR=1.2), transient flocculent TD-F (seed=1031),
           fast bar-locked BD-lock, and resonance-coupled BD-res (t in [1.0, 2.0] Gyr),
           confirming corotation reversal, TD-F advection cancellation, bar-spiral beat
           oscillations in BD-res, and live stop-time convergence ([1.0,1.5] vs [1.5,2.0] Gyr).
  4. Full 45-run unified campaign audit (41 core runs at 80x144 & 128x224 + 4 extended
     3.0 Gyr stop-time convergence runs), verifying every table value, endpoint vs.
     min/max, advection/enrichment share, spaxel-HII shift (including honest non-reproduction
     of the negative unbarred MUSE shift), ablations, resolution & stop-time convergence,
     and PHANGS-MUSE population synthesis.
"""

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
from scipy import stats

import run_suite as rs

GYR_TO_CODE = rs.GYR_TO_CODE
Z_O_SOLAR = rs.Z_O_SOLAR
OH_SOLAR = rs.OH_SOLAR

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

# Columns of CAMPAIGN_45 (produced directly by run_suite.py):
#  0:tag, 1:logM, 2:theory, 3:morphology, 4:NR, 5:Nphi, 6:t_end_gyr, 7:seed,
#  8:sp, 9:sp_std, 10:sp_drift, 11:hii, 12:Ha, 13:p36,
#  14:adv_sp, 15:enr_sp, 16:adv_hii, 17:enr_hii, 18:adv_36, 19:enr_36,
#  20:inCR_sp, 21:outCR_sp, 22:inCR_adv, 23:outCR_adv,
#  24:TL_pot, 25:TL_Ha, 26:sig_full, 27:SFR_ai, 28:phase_gp, 29:Pe_sp, 30:M_perp,
#  31:sp_1_2Gyr (for extended 3.0 Gyr runs)
CAMPAIGN_45 = [
    ('QSDW_GD_M9.5', 9.5000, 'QSDW', 'GD', 80, 144, 2.0000, 0, 0.002992, 0.000706, 0.000523, 0.002859, 0.003032, 0.003497, 0.001066, 0.001664, 0.001016, 0.001593, 0.002318, 0.001018, 0.005320, -0.002430, 0.004025, -0.005825, 0.003959, 0.001606, 0.005331, 1.4879, 7.9808, 19.7928, 1.6806, None),
    ('TD_F_M9.5_s1', 9.5000, 'TD', 'F', 80, 144, 2.0000, 1001, 0.003396, 0.000363, 0.000218, 0.004220, 0.003507, 0.003965, -0.000081, 0.003097, -0.000072, 0.003852, -0.000152, 0.003814, 0.003396, None, -0.000081, None, 0.003186, 0.002785, 0.004305, 1.7454, 0.000000, 0.000000, 0.000000, None),
    ('BD_lock_M9.5', 9.5000, 'BD', 'GD', 80, 144, 2.0000, 0, -0.001287, 0.000095, 0.000146, -0.001459, -0.003304, -0.001291, -0.002891, 0.001527, -0.002717, 0.001196, -0.002326, 0.000966, -0.001178, -0.001297, -0.003614, -0.002827, 0.007865, 0.006914, 0.005693, 2.6755, -5.7692, 24.8832, 2.1129, None),
    ('BD_res_M9.5', 9.5000, 'BD', 'GD', 80, 144, 2.0000, 0, -0.000371, 0.002516, 0.000001, -0.000354, -0.001147, -0.002105, -0.001539, 0.001067, -0.001273, 0.000828, -0.002324, 0.000215, -0.000823, 0.002729, -0.002010, 0.001692, 0.000985, 0.007834, 0.006940, 3.5108, 10.8654, 23.5686, 2.0012, None),
    ('QSDW_GD_M10.0', 10.0000, 'QSDW', 'GD', 80, 144, 2.0000, 0, 0.007577, 0.000906, 0.000158, 0.007414, 0.006726, 0.006059, 0.005150, 0.001997, 0.005248, 0.001784, 0.004540, 0.001235, 0.010301, 0.001232, 0.008565, -0.002804, 0.008367, 0.003286, 0.009151, 1.8105, 9.3269, 28.1593, 1.6730, None),
    ('TD_F_M10.0_s1', 10.0000, 'TD', 'F', 80, 144, 2.0000, 1011, 0.005362, 0.001042, 0.000355, 0.006077, 0.004866, 0.004859, 0.000849, 0.003827, 0.000910, 0.004432, 0.000220, 0.004187, 0.005362, None, 0.000849, None, 0.006908, 0.005694, 0.007132, 2.0979, 0.000000, 0.000000, 0.000000, None),
    ('BD_lock_M10.0', 10.0000, 'BD', 'GD', 80, 144, 2.0000, 0, -0.002051, 0.000190, 0.000123, -0.002831, -0.004488, -0.001464, -0.004037, 0.001948, -0.004061, 0.001220, -0.003772, 0.001955, 0.000329, -0.002259, -0.005906, -0.003873, 0.007971, 0.017571, 0.007901, 2.5759, -3.7500, 35.4015, 2.1032, None),
    ('BD_res_M10.0', 10.0000, 'BD', 'GD', 80, 144, 2.0000, 0, -0.000241, 0.003846, 0.000447, -0.000827, -0.001488, -0.003449, -0.001435, 0.001022, -0.001578, 0.000635, -0.002643, -0.000789, -0.000747, 0.003232, -0.001948, 0.002092, 0.000172, 0.011301, 0.011696, 5.0431, 14.4231, 33.5313, 1.9921, None),
    ('QSDW_GD_M10.4', 10.4000, 'QSDW', 'GD', 80, 144, 2.0000, 0, 0.011911, 0.000665, 0.000132, 0.011665, 0.010019, 0.007979, 0.008443, 0.002792, 0.008717, 0.002356, 0.006023, 0.001540, 0.015053, 0.004593, 0.012699, -0.001469, 0.010340, 0.002527, 0.011220, 2.2137, 10.9135, 41.9583, 1.6707, None),
    ('TD_F_M10.4_s1', 10.4000, 'TD', 'F', 80, 144, 2.0000, 1021, 0.005160, 0.000988, 0.000229, 0.005489, 0.004308, 0.003951, 0.000069, 0.004162, -0.000175, 0.004682, -0.000342, 0.003766, 0.005160, None, 0.000069, None, 0.007346, 0.007142, 0.008186, 2.3429, 0.000000, 0.000000, 0.000000, None),
    ('BD_lock_M10.4', 10.4000, 'BD', 'GD', 80, 144, 2.0000, 0, -0.004466, 0.000351, 0.000079, -0.005988, -0.007497, -0.003399, -0.007183, 0.002682, -0.007034, 0.001044, -0.005572, 0.001668, 0.007008, -0.005470, -0.006701, -0.007226, 0.007772, 0.015399, 0.012184, 3.3123, 13.5577, 52.7494, 2.1003, None),
    ('BD_res_M10.4', 10.4000, 'BD', 'GD', 80, 144, 2.0000, 0, -0.000640, 0.004965, 0.000798, -0.001609, -0.001726, -0.001500, -0.002095, 0.001210, -0.002271, 0.000542, -0.000948, -0.000631, -0.001314, 0.004005, -0.002663, 0.001819, -0.001712, 0.015992, 0.015645, 6.1345, 12.1154, 49.9626, 1.9894, None),
    ('QSDW_GD_M10.8', 10.8000, 'QSDW', 'GD', 80, 144, 2.0000, 0, 0.014085, 0.000798, 0.000540, 0.013146, 0.011646, 0.009224, 0.009464, 0.003659, 0.009436, 0.002913, 0.006914, 0.001777, 0.017367, 0.006440, 0.014202, -0.001571, 0.011168, 0.002391, 0.012257, 2.8209, 10.1923, 66.3136, 1.6464, None),
    ('TD_F_M10.8_s1', 10.8000, 'TD', 'F', 80, 144, 2.0000, 1031, 0.005947, 0.000697, 0.000382, 0.005786, 0.004815, 0.003729, -0.000136, 0.004894, -0.000283, 0.004985, -0.000325, 0.003487, 0.005947, None, -0.000136, None, 0.009409, 0.009154, 0.011106, 2.8280, 0.000000, 0.000000, 0.000000, None),
    ('BD_lock_M10.8', 10.8000, 'BD', 'GD', 80, 144, 2.0000, 0, -0.002027, 0.001544, 0.000821, -0.005893, -0.004231, -0.001510, -0.007119, 0.004528, -0.007960, 0.001875, -0.002561, 0.000234, 0.015116, -0.003427, -0.002585, -0.007496, 0.008143, 0.014854, 0.017395, 5.5359, 28.8462, 83.3686, 2.0699, None),
    ('BD_res_M10.8', 10.8000, 'BD', 'GD', 80, 144, 2.0000, 0, -0.000495, 0.004992, 0.002469, -0.001414, 0.000317, 0.000887, -0.002733, 0.001894, -0.002529, 0.000951, 0.000398, 0.000166, -0.002801, 0.015335, -0.004275, 0.007860, -0.005537, 0.020201, 0.019109, 6.5043, 10.0000, 78.9642, 1.9605, None),
    ('QSDW_GD_M11.1', 11.1000, 'QSDW', 'GD', 80, 144, 2.0000, 0, 0.015135, 0.000835, 0.000812, 0.013673, 0.012356, 0.009651, 0.009848, 0.004193, 0.009651, 0.003184, 0.007120, 0.001983, 0.017942, 0.008598, 0.014146, -0.000161, 0.011431, 0.002623, 0.012621, 3.3993, 9.4712, 93.7961, 1.5975, None),
    ('TD_F_M11.1_s1', 11.1000, 'TD', 'F', 80, 144, 2.0000, 1041, 0.006401, 0.000741, 0.000294, 0.006296, 0.005553, 0.003693, 0.000429, 0.004755, 0.000556, 0.004630, 0.000217, 0.002917, 0.006401, None, 0.000429, None, 0.010797, 0.010989, 0.012758, 3.6159, 0.000000, 0.000000, 0.000000, None),
    ('BD_lock_M11.1', 11.1000, 'BD', 'GD', 80, 144, 2.0000, 0, -0.008731, 0.006913, 0.001370, -0.010477, -0.004873, 0.004816, -0.014407, 0.005426, -0.013225, 0.002412, 0.002302, 0.001452, 0.040010, -0.012710, 0.011392, -0.016522, 0.003916, -0.007392, 0.023000, 9.6535, 27.9808, 117.9192, 2.0083, None),
    ('BD_res_M11.1', 11.1000, 'BD', 'GD', 80, 144, 2.0000, 0, -0.000652, 0.006626, 0.003455, -0.001506, 0.002797, 0.001723, -0.004186, 0.002896, -0.003766, 0.001918, 0.001925, -0.000424, -0.005560, 0.032997, -0.007340, 0.017439, -0.008769, 0.020633, 0.020960, 7.1446, 14.3269, 111.6894, 1.9022, None),
    ('QSDW_GD_M11.4', 11.4000, 'QSDW', 'GD', 80, 144, 2.0000, 0, 0.015715, 0.000931, 0.001117, 0.014020, 0.012819, 0.009711, 0.009583, 0.004897, 0.009609, 0.003550, 0.006853, 0.002302, 0.017613, 0.011292, 0.013081, 0.001432, 0.011320, 0.001175, 0.012609, 4.0493, 9.0385, 131.7853, 1.5256, None),
    ('TD_F_M11.4_s1', 11.4000, 'TD', 'F', 80, 144, 2.0000, 1051, 0.007355, 0.001521, 0.001505, 0.006900, 0.005541, 0.003529, -0.000136, 0.005776, -0.000419, 0.005752, -0.000180, 0.002992, 0.007355, None, -0.000136, None, 0.010846, 0.011764, 0.013844, 4.0222, 0.000000, 0.000000, 0.000000, None),
    ('BD_lock_M11.4', 11.4000, 'BD', 'GD', 80, 144, 2.0000, 0, 0.000477, 0.001219, 0.001606, 0.000503, -0.000150, 0.001712, -0.003835, 0.004157, -0.002522, 0.002975, 0.002085, 0.000036, 0.038882, -0.002717, 0.018360, -0.005683, 0.005306, 0.001766, 0.016900, 8.7741, 22.6923, 165.6786, 1.9180, None),
    ('BD_res_M11.4', 11.4000, 'BD', 'GD', 80, 144, 2.0000, 0, -0.001197, 0.007287, 0.005063, -0.000708, 0.006646, 0.000867, -0.005765, 0.003904, -0.004391, 0.003090, 0.001639, -0.000663, -0.007366, 0.041089, -0.009743, 0.021495, -0.012989, 0.020350, 0.022212, 8.2922, 19.9038, 156.9258, 1.8167, None),
    ('TD_F_M9.5_s2', 9.5000, 'TD', 'F', 80, 144, 2.0000, 2001, 0.002935, 0.000286, 0.000255, 0.003696, 0.003115, 0.003520, -0.000309, 0.002888, -0.000344, 0.003617, -0.000339, 0.003581, 0.002935, None, -0.000309, None, 0.003566, 0.002833, 0.004082, 1.6769, 0.000000, 0.000000, 0.000000, None),
    ('TD_F_M10.4_s2', 10.4000, 'TD', 'F', 80, 144, 2.0000, 2021, 0.005400, 0.000361, 0.000422, 0.005607, 0.004282, 0.004224, 0.000135, 0.004262, 0.000071, 0.004564, 0.000198, 0.003493, 0.005400, None, 0.000135, None, 0.008137, 0.008192, 0.009265, 2.3171, 0.000000, 0.000000, 0.000000, None),
    ('TD_F_M11.1_s2', 11.1000, 'TD', 'F', 80, 144, 2.0000, 2041, 0.007390, 0.001372, 0.000886, 0.007307, 0.005827, 0.004591, -0.000415, 0.006064, -0.000776, 0.006368, -0.000192, 0.003885, 0.007390, None, -0.000415, None, 0.009500, 0.009820, 0.013985, 3.7715, 0.000000, 0.000000, 0.000000, None),
    ('TD_GD_M9.5', 9.5000, 'TD', 'GD', 80, 144, 2.0000, 3001, 0.006994, 0.001682, 0.001097, 0.007086, 0.005487, 0.006218, 0.000589, 0.005766, 0.000469, 0.005983, 0.000363, 0.005477, 0.006994, None, 0.000589, None, 0.011597, 0.008622, 0.008946, 1.9724, 0.000000, 0.000000, 0.000000, None),
    ('TD_GD_M10.4', 10.4000, 'TD', 'GD', 80, 144, 2.0000, 3021, 0.009527, 0.001777, 0.000741, 0.008946, 0.006424, 0.005233, 0.000336, 0.007702, 0.000419, 0.007199, -0.000215, 0.004786, 0.009527, None, 0.000336, None, 0.020549, 0.018063, 0.017774, 3.8036, 0.000000, 0.000000, 0.000000, None),
    ('TD_GD_M10.8', 10.8000, 'TD', 'GD', 80, 144, 2.0000, 3031, 0.014075, 0.004129, 0.005141, 0.011544, 0.008107, 0.004648, 0.001376, 0.009900, 0.001131, 0.008268, 0.000602, 0.003259, 0.014075, None, 0.001376, None, 0.027625, 0.023948, 0.025121, 5.0792, 0.000000, 0.000000, 0.000000, None),
    ('TD_GD_M11.4', 11.4000, 'TD', 'GD', 80, 144, 2.0000, 3051, 0.010788, 0.003248, 0.005175, 0.009995, 0.008641, 0.005197, -0.000154, 0.008709, -0.000043, 0.008133, 0.001170, 0.003348, 0.010788, None, -0.000154, None, 0.015992, 0.014875, 0.019034, 6.4713, 0.000000, 0.000000, 0.000000, None),
    ('QSDW_CR1.2', 10.8000, 'QSDW', 'GD', 80, 144, 2.0000, 0, -0.002422, 0.000451, 0.000163, -0.004169, 0.000063, 0.001508, -0.006514, 0.003638, -0.007010, 0.002572, -0.003510, 0.004781, 0.012875, -0.006071, 0.006499, -0.009617, 0.009380, 0.010063, 0.012134, 2.5646, 8.9423, 24.5044, 0.608398, None),
    ('QSDW_CR1.6', 10.8000, 'QSDW', 'GD', 80, 144, 2.0000, 0, -0.002130, 0.000280, 0.000143, -0.004755, 0.003556, 0.005544, -0.006581, 0.003987, -0.007531, 0.002681, 0.001147, 0.003843, 0.014948, -0.014761, 0.009557, -0.018516, 0.010015, 0.004635, 0.013485, 2.3252, 8.1731, 31.4474, 0.780778, None),
    ('QSDW_CR2.6', 10.8000, 'QSDW', 'GD', 80, 144, 2.0000, 0, 0.018070, 0.000366, 0.000552, 0.015530, 0.011753, 0.011634, 0.016637, 0.000976, 0.015020, 0.000305, 0.011461, -0.000011, 0.018070, None, 0.016637, None, 0.013083, 0.000801, 0.014168, 4.4504, 8.6058, 99.1982, 2.4629, None),
    ('QSDW_D0.25', 10.8000, 'QSDW', 'GD', 80, 144, 2.0000, 0, 0.014600, 0.000896, 0.000617, 0.013591, 0.011891, 0.009904, 0.009367, 0.004213, 0.009249, 0.003479, 0.007302, 0.002036, 0.018059, 0.006542, 0.014394, -0.002343, 0.010001, 0.001604, 0.012604, 2.8209, 10.1923, 66.3136, 1.6464, None),
    ('QSDW_D4.00', 10.8000, 'QSDW', 'GD', 80, 144, 2.0000, 0, 0.012050, 0.000934, 0.000072, 0.011279, 0.010333, 0.007787, 0.009063, 0.002315, 0.009107, 0.001653, 0.006251, 0.001177, 0.014574, 0.006170, 0.012475, 0.001117, 0.013694, 0.005300, 0.011616, 2.8209, 10.1923, 66.3136, 1.6464, None),
    ('QSDW_cons', 10.8000, 'QSDW', 'GD', 80, 144, 2.0000, 0, 0.015294, 0.000568, 0.000472, 0.014273, 0.012444, 0.010047, 0.008749, 0.005135, 0.008702, 0.004334, 0.007089, 0.002272, 0.018294, 0.008307, 0.013853, -0.003140, 0.011226, 0.004533, 0.013307, 2.8474, 8.3654, 66.3136, 1.6464, None),
    ('BD_res_cons', 10.8000, 'BD', 'GD', 80, 144, 2.0000, 0, 0.000058, 0.005804, 0.007349, -0.001072, 0.005753, -0.000911, -0.004260, 0.003639, -0.003598, 0.002132, -0.000156, -0.000979, -0.005280, 0.036639, -0.007189, 0.015823, -0.005901, 0.017226, 0.021262, 6.0371, 13.4615, 78.9642, 1.9605, None),
    ('BD_pure_M10.8', 10.8000, 'BD_PURE', 'GD', 80, 144, 2.0000, 0, -0.003927, 0.000227, 0.000360, -0.004711, -0.002935, 0.003822, -0.006756, 0.002709, -0.006993, 0.002289, 0.002017, 0.001877, 0.000639, -0.004326, -0.001409, -0.007224, 0.006500, -0.002719, 0.013100, 5.5829, 12.3077, 83.3686, 2.0699, None),
    ('CONV_QSDW_128x224', 10.8000, 'QSDW', 'GD', 128, 224, 2.0000, 0, 0.013091, 0.000754, 0.000052, 0.012081, 0.010640, 0.009140, 0.008315, 0.003777, 0.008226, 0.003031, 0.006838, 0.001770, 0.016891, 0.004240, 0.013702, -0.004234, 0.010856, 0.002645, 0.012390, 2.8545, 10.5701, 66.3136, 1.6464, None),
    ('CONV_BDres_128x224', 10.8000, 'BD', 'GD', 128, 224, 2.0000, 0, -0.001020, 0.003479, 0.001646, -0.001642, -0.000693, -0.000202, -0.003064, 0.001807, -0.002485, 0.000778, -0.000194, -0.000110, -0.002216, 0.006394, -0.004075, 0.003180, -0.005663, 0.017555, 0.018531, 8.0007, 12.6408, 78.9642, 1.9605, None),
    ('TCONV_QSDW_3Gyr', 10.8000, 'QSDW', 'GD', 80, 144, 3.0000, 0, 0.014475, 0.000709, 0.001251, 0.013656, 0.012021, 0.009010, 0.010585, 0.003201, 0.010592, 0.002511, 0.006893, 0.001733, 0.017311, 0.007869, 0.014257, 0.002031, 0.012450, 0.002905, 0.012192, 2.7237, 10.1442, 66.3136, 1.6464, 0.014085),
    ('TCONV_TDF_3Gyr', 10.8000, 'TD', 'F', 80, 144, 3.0000, 1031, 0.006247, 0.001544, 0.002274, 0.006358, 0.005511, 0.004583, -0.000027, 0.004959, -0.000279, 0.005326, 0.000035, 0.003856, 0.006247, None, -0.000027, None, 0.009440, 0.008421, 0.011761, 3.0763, 0.000000, 0.000000, 0.000000, 0.005949),
    ('TCONV_BDlock_3Gyr', 10.8000, 'BD', 'GD', 80, 144, 3.0000, 0, -0.003620, 0.002718, 0.000381, -0.007885, -0.005896, 0.002238, -0.009063, 0.004913, -0.010193, 0.001974, -0.001744, 0.002138, 0.020742, -0.005612, -0.001137, -0.009719, 0.007517, 0.018025, 0.019645, 5.1049, 32.3077, 83.3686, 2.0699, -0.002027),
    ('TCONV_BDres_3Gyr', 10.8000, 'BD', 'GD', 80, 144, 3.0000, 0, -0.003164, 0.003534, 0.000310, -0.002853, -0.000215, 0.002437, -0.004562, 0.001232, -0.003725, 0.000746, 0.001265, 0.000661, -0.004541, 0.006302, -0.005633, 0.002804, -0.006853, 0.019127, 0.017406, 6.0896, 9.7115, 78.9642, 1.9605, -0.000495),
]


# =============================================================================
# MODULE 1: Exact Re-Audit of Sanchez-Menguiano et al. (2020, 2001.03450) Table 1
# =============================================================================

def audit_sm20_table1():
    print("=" * 76)
    print("MODULE 1: Exact Re-Audit of VLT/MUSE Catalog (arXiv:2001.03450, Table 1)")
    print("=" * 76)
    assert len(SM20_TABLE1) == 45

    dhii = np.array([r[5] for r in SM20_TABLE1], dtype=float)
    dsp = np.array([np.nan if r[7] is None else r[7] for r in SM20_TABLE1], dtype=float)
    logM = np.array([np.nan if r[2] is None else r[2] for r in SM20_TABLE1], dtype=float)
    arm = np.array([r[3] for r in SM20_TABLE1])
    bar = np.array([r[4] for r in SM20_TABLE1])

    sp_ok = np.isfinite(dsp)
    assert int(np.sum(sp_ok)) == 33

    hi_h, lo_h = dhii[logM >= 11.0], dhii[logM < 11.0]
    gd_h, fl_h = dhii[arm == "GD"], dhii[arm == "F"]
    b_h, u_h = dhii[bar == "B"], dhii[bar == "U"]

    d_mass_h = float(np.mean(hi_h) - np.mean(lo_h))
    d_gd_h = float(np.mean(gd_h) - np.mean(fl_h))
    d_bar_h = float(np.mean(b_h) - np.mean(u_h))

    hi_s, lo_s = dsp[sp_ok & (logM >= 11.0)], dsp[sp_ok & (logM < 11.0)]
    gd_s, fl_s = dsp[sp_ok & (arm == "GD")], dsp[sp_ok & (arm == "F")]
    b_s, u_s = dsp[sp_ok & (bar == "B")], dsp[sp_ok & (bar == "U")]

    d_mass_s = float(np.mean(hi_s) - np.mean(lo_s))
    d_gd_s = float(np.mean(gd_s) - np.mean(fl_s))
    d_bar_s = float(np.mean(b_s) - np.mean(u_s))

    b_h32 = dhii[sp_ok & (bar == "B")]
    u_h32 = dhii[sp_ok & (bar == "U")]
    d_bar_h32 = float(np.mean(b_h32) - np.mean(u_h32))
    sel_shift = d_bar_h32 - d_bar_h

    diff_b = b_s - b_h32
    diff_u = u_s - u_h32
    op_shift = float(np.mean(diff_b) - np.mean(diff_u))
    t_pair, p_pair = stats.ttest_ind(diff_b, diff_u)

    vm = np.isfinite(logM)
    reg_h = stats.linregress(logM[vm], dhii[vm])
    reg_s = stats.linregress(logM[sp_ok], dsp[sp_ok])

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

    assert abs(d_mass_h - 0.0149) < 0.0005
    assert abs(d_gd_h - 0.0148) < 0.0005
    assert abs(d_bar_h - 0.0046) < 0.0005
    assert abs(d_mass_s - 0.0207) < 0.0005
    assert abs(d_gd_s - 0.0189) < 0.0005
    assert abs(d_bar_s - 0.0141) < 0.0005
    assert abs((sel_shift + op_shift) - (d_bar_s - d_bar_h)) < 1e-12
    assert abs(sel_shift - 0.0026) < 0.0005
    assert abs(op_shift - 0.0069) < 0.0005
    assert abs(p_pair - 0.0439) < 0.001
    print("  [PASS] Module 1 assertions verified.")


# =============================================================================
# MODULE 2: Empirical Scaling Relations & Exact Two-Pole Transfer Functions
# =============================================================================

def verify_analytical_theory():
    print("\n" + "=" * 76)
    print("MODULE 2: Scaling Relations & Exact Two-Pole Enrichment Transfer Function")
    print("=" * 76)
    tau_SN = 0.008 * GYR_TO_CODE
    for logM in [9.5, 10.0, 10.4, 10.8, 11.1, 11.4]:
        p = rs.galaxy_params(logM, bar_present=False, morphology="GD")
        R_ref = 1.35 * p["R_e"]
        Vc = p["V_flat"] * R_ref / np.sqrt(R_ref ** 2 + p["R_c"] ** 2)
        Om = Vc / R_ref
        Om_p = p["V_flat"] / np.sqrt(p["R_CR_sp"] ** 2 + p["R_c"] ** 2)
        m = 2.0
        k_R = m / (R_ref * np.tan(p["theta_p"]))
        k_tot = m / (R_ref * np.sin(p["theta_p"]))
        D_turb = (p["f_g_KT"] * p["Q_eff"] / (3.0 * np.sqrt(2.0))) * (p["sigma_g"] ** 2) / Om
        gamma_diff = D_turb * (k_tot ** 2)
        # Equilibrium chemical turnover rate gamma_chem = (y_O/(0.8*Z)) * nu_SFR0
        Sig0 = p["Sigma_g0"] * np.exp(-R_ref / p["R_g"])
        sig_tr = 10.0 * ((p["Z_O_1Re"] / Z_O_SOLAR) ** (-0.5))
        sfr0 = rs._sfr(Sig0, sig_tr, 2.0 * GYR_TO_CODE, 20.0 * GYR_TO_CODE)
        gamma_chem = (0.010 / (0.80 * p["Z_O_1Re"])) * (sfr0 / Sig0)
        gamma_tot = gamma_diff + gamma_chem
        omega_D = m * (Om - Om_p)
        Pe_sp = abs(omega_D) / gamma_diff
        Pe_eff = abs(omega_D) / gamma_tot

        tf = rs.linear_transfer_functions(omega_D, gamma_tot, tau_SN, p["g_R"], k_R, 0.010, p["Z_O_1Re"])

        # 1. Advection closed-form identity
        dA_adv_closed = (abs(p["g_R"]) / k_R) * (
            -(omega_D * gamma_tot) / (omega_D ** 2 + gamma_tot ** 2)
            + 1j * (omega_D ** 2) / (omega_D ** 2 + gamma_tot ** 2)
        )
        assert abs(tf["T_adv"] - dA_adv_closed) < 1e-15

        # Trailing (psi=-pi/2) > 0, leading (psi=+pi/2) < 0, exact quadrature antisymmetry
        v_tr = np.real(tf["T_adv"] * np.exp(-1j * np.pi / 2.0))
        v_le = np.real(tf["T_adv"] * np.exp(+1j * np.pi / 2.0))
        assert v_tr > 0.0 and v_le < 0.0 and abs(v_tr + v_le) < 1e-15

        # 2. Exact exponential-release reservoir transfer function H_res = 1/(1 + i*omega_D*tau_SN)
        H_res_mag = 1.0 / np.sqrt(1.0 + (omega_D * tau_SN) ** 2)
        assert abs(abs(tf["H_res"]) - H_res_mag) < 1e-15
        assert abs(tf["phi_SN"]) < 0.5 * np.pi  # Strictly bounded in (-pi/2, +pi/2)!
        assert abs(np.angle(tf["H_res"]) + tf["phi_SN"]) < 1e-15

        # 3. Exact cascaded two-pole enrichment transfer function T_enr = H_res * H_mix
        T_enr_re = (gamma_tot - (omega_D ** 2) * tau_SN) / ((1.0 + (omega_D * tau_SN) ** 2) * (omega_D ** 2 + gamma_tot ** 2))
        T_enr_im = -omega_D * (1.0 + gamma_tot * tau_SN) / ((1.0 + (omega_D * tau_SN) ** 2) * (omega_D ** 2 + gamma_tot ** 2))
        assert abs(np.real(tf["T_enr"]) - T_enr_re) < 1e-15
        assert abs(np.imag(tf["T_enr"]) - T_enr_im) < 1e-15

        # Exact polar identity: T_enr = |T_enr| * exp(-i*(phi_SN + phi_mix))
        T_enr_polar = np.exp(-1j * tf["phi_enr"]) / np.sqrt((1.0 + (omega_D * tau_SN) ** 2) * (omega_D ** 2 + gamma_tot ** 2))
        assert abs(tf["T_enr"] - T_enr_polar) < 1e-15

        # Exact sign-crossover check: Re[T_enr] < 0 iff |omega_D| > omega_crit = sqrt(gamma_tot / tau_SN)
        assert (np.real(tf["T_enr"]) < 0.0) == (abs(omega_D) > tf["omega_crit"])

        print(
            f"  logM={logM:4.1f}: D_turb={D_turb*1e3:4.0f} pc km/s, Pe_sp={Pe_sp:5.1f}, Pe_eff={Pe_eff:4.1f}, "
            f"wD*tau={omega_D*tau_SN:.3f}, phi_SN={np.rad2deg(tf['phi_SN']):4.1f}d, "
            f"phi_enr={np.rad2deg(tf['phi_enr']):5.1f}d, w_crit={tf['omega_crit']*GYR_TO_CODE:.1f} Gyr^-1 "
            f"(wD={omega_D*GYR_TO_CODE:.1f} Gyr^-1)"
        )

    # Explicitly verify monotonic non-oscillating sign behavior of 1/(1+i*w*tau) vs spurious pure delay exp(-i*w*tau)
    w_grid = np.linspace(15.0, 600.0, 200)
    gt = 1.0
    re_exact = (gt - w_grid ** 2 * tau_SN) / ((1.0 + (w_grid * tau_SN) ** 2) * (w_grid ** 2 + gt ** 2))
    re_delay = (gt * np.cos(w_grid * tau_SN) - w_grid * np.sin(w_grid * tau_SN)) / (w_grid ** 2 + gt ** 2)
    assert np.all(re_exact < 0.0)          # Exact two-pole stays strictly negative for all w > w_crit!
    assert np.any(re_delay > 0.0)          # Erroneous pure delay spuriously flips back positive for w*tau > pi!

    # Check Krumholz & Ting (2018) Milky Way normalization at logM = 10.75
    p_mw = rs.galaxy_params(10.75)
    Om_mw = p_mw["V_flat"] / np.sqrt((1.35 * p_mw["R_e"]) ** 2 + p_mw["R_c"] ** 2)
    D_mw = (p_mw["f_g_KT"] * p_mw["Q_eff"] / (3.0 * np.sqrt(2.0))) * (p_mw["sigma_g"] ** 2) / Om_mw * 1e3
    assert 150.0 < D_mw < 400.0
    print("  [PASS] Module 2 analytical two-pole transfer functions & scaling laws verified.")


# =============================================================================
# MODULE 3: LIVE Pure-NumPy 2D Hydrodynamic Verification (NO Numba)
# =============================================================================

def verify_live_numpy_hydro():
    print("\n" + "=" * 76)
    print("MODULE 3: LIVE Pure-NumPy 2D Polar Hydrodynamic Verification (backend='numpy')")
    print("=" * 76)
    t0 = time.time()

    # 3a. Exact axisymmetric hydrostatic AND chemical equilibrium (WITH y_O=0.010 & accretion!)
    r_axi = rs.run_hydro(logM=10.8, theory="AXI", NR=32, Nphi=48, t_end_gyr=0.20,
                         y_O=0.010, accretion_mode="eq", return_series=False, backend="numpy")
    max_vR = float(np.max(np.abs(r_axi["vR"][6:-6])))
    max_dOH_f = float(np.max(np.abs(np.log10(r_axi["Zf"][6:-6] / r_axi["Zinit"][6:-6, None]))))
    max_dOH_e = float(np.max(np.abs(np.log10(r_axi["Ze"][6:-6] / r_axi["params"]["Z_O_1Re"]))))
    print(f"  [3a] Axisymmetric hydrostatic+chemical eq (32x48, {r_axi['nsteps']}st): "
          f"max|vR|={max_vR:.2e} km/s, max|dOH_full|={max_dOH_f:.2e}, max|dOH_enr|={max_dOH_e:.2e} dex")
    assert max_vR < 0.05 and max_dOH_f < 2e-3 and max_dOH_e < 1e-3

    # 3b. Uniform-Z shock constancy (< 1e-13 across a nonlinear spiral shock)
    r_unif = rs.run_hydro(logM=10.8, theory="QSDW", NR=32, Nphi=64, t_end_gyr=0.25,
                          R_CR_over_Re=2.0, y_O=0.0, g_Re_override=0.0, accretion_mode="none",
                          return_series=False, backend="numpy")
    z0 = r_unif["params"]["Z_O_1Re"]
    err_Z = float(np.max(np.abs(r_unif["Za"][6:-6] - z0)) / z0)
    sig_rat = float(np.max(r_unif["sig"][6:-6]) / np.min(r_unif["sig"][6:-6]))
    print(f"  [3b] Uniform-Z nonlinear shock constancy (Sig_max/Sig_min={sig_rat:.2f}): max|dZ|/Z0={err_Z:.3e}")
    assert sig_rat > 2.5 and err_Z < 1e-13

    # 3c. Live linear-amplitude PDE verification of H_res = 1/(1 + i*omega_D*tau_SN) vs exp(-i*omega_D*tau_SN)
    r_lin = rs.run_hydro(logM=10.8, theory="QSDW", NR=32, Nphi=64, t_end_gyr=0.80,
                         R_CR_over_Re=2.0, eps_scale=0.02, tau_SN_gyr=0.050,
                         return_series=False, backend="numpy")
    R_l, p_l = r_lin["R"], r_lin["params"]
    ir = int(np.argmin(np.abs(R_l - 0.90 * p_l["R_e"])))
    tau_50 = 0.050 * GYR_TO_CODE
    Om_l = p_l["V_flat"] / np.sqrt(R_l[ir] ** 2 + p_l["R_c"] ** 2)
    Om_pl = p_l["V_flat"] / np.sqrt(p_l["R_CR_sp"] ** 2 + p_l["R_c"] ** 2)
    wt = 2.0 * (Om_l - Om_pl) * tau_50
    nu = r_lin["sfr"][ir] / r_lin["sig"][ir]
    rel = r_lin["qej"][ir] / tau_50
    H_pde = np.fft.rfft(rel - np.mean(rel))[2] / (0.010 * np.fft.rfft(nu - np.mean(nu))[2])
    H_exp = 1.0 / (1.0 + 1j * wt)
    phi_pde_deg = float(np.rad2deg(np.angle(H_pde)))
    phi_exp_deg = float(np.rad2deg(np.angle(H_exp)))
    phi_del_deg = float(-np.rad2deg(wt))
    print(f"  [3c] Live linear-PDE reservoir response (wD*tau={wt:.2f}): "
          f"|H_pde|={abs(H_pde):.3f} vs |1/(1+iwt)|={abs(H_exp):.3f} (pure delay=1.000); "
          f"phase={phi_pde_deg:+.1f}d vs {phi_exp_deg:+.1f}d (pure delay={phi_del_deg:+.1f}d)")
    assert abs(H_pde) < 0.55 and abs(abs(H_pde) - abs(H_exp)) < 0.08
    assert -85.0 < phi_pde_deg < -45.0 and abs(phi_pde_deg - phi_exp_deg) < 12.0

    # 3d. Live 5-regime spot-check + live stop-time convergence at logM=10.8 (36x64, [1.0, 2.0] Gyr)
    regimes = [
        ("QSDW_inCR",  "QSDW", "GD", 2.0, 1.0,  0),
        ("QSDW_outCR", "QSDW", "GD", 1.2, 1.0,  0),
        ("TD_F",       "TD",   "F",  2.0, 1.0,  1031),
        ("BD_lock",    "BD",   "GD", 2.0, 1.0,  0),
        ("BD_res",     "BD",   "GD", 2.0, 0.45, 0),
    ]
    live = {}
    for lbl, th, mo, rcr, omr, sd in regimes:
        snaps = rs.run_hydro(logM=10.8, theory=th, morphology=mo, NR=36, Nphi=64,
                             t_end_gyr=2.0, t_avg_start_gyr=1.0, dt_snap_gyr=0.05,
                             R_CR_over_Re=rcr, Omega_sp_ratio=omr, seed=sd,
                             return_series=True, backend="numpy")
        m = rs.summarize_time_series(snaps, t_start=1.0, t_end=2.0)
        live[lbl] = m
        print(f"  [3d] Live {lbl:10s} [1-2 Gyr]: sp={m['sp']:+.4f} (std={m['sp_std']:.4f}, drift={m['sp_drift']:.4f}), "
              f"hii={m['hii']:+.4f}, p36={m['p36']:+.4f} (adv={m['adv_sp']:+.4f}, enr={m['enr_sp']:+.4f})")

    print(f"  Live pure-NumPy hydro runtime: {time.time() - t0:.2f}s")

    # Core physical & stationarity assertions reproduced live in pure NumPy!
    assert live["QSDW_inCR"]["sp"] > 0.008 and live["QSDW_inCR"]["adv_sp"] > 0.005 and live["QSDW_inCR"]["enr_sp"] > 0.002
    assert live["QSDW_inCR"]["sp"] > live["QSDW_inCR"]["hii"] > live["QSDW_inCR"]["p36"]
    assert live["QSDW_outCR"]["adv_sp"] < -0.003 and live["QSDW_outCR"]["sp"] < 0.0
    assert live["TD_F"]["sp"] > 0.003 and live["TD_F"]["enr_sp"] > 0.002 and abs(live["TD_F"]["adv_sp"]) < 0.0025
    assert live["QSDW_inCR"]["sp"] > live["TD_F"]["sp"]
    assert live["BD_lock"]["adv_sp"] < -0.003
    assert live["BD_res"]["sp_std"] > 0.0015 and abs(live["BD_res"]["sp"]) < 0.005
    # Stop-time split-window stationarity check ([1.0,1.5] vs [1.5,2.0] Gyr)
    for lbl in ("QSDW_inCR", "QSDW_outCR", "TD_F", "BD_lock"):
        assert live[lbl]["sp_drift"] < 0.0025
    print("  [PASS] Module 3 live pure-NumPy hydrodynamic tests (including TD-F, BD-res & stationarity) verified.")


# =============================================================================
# MODULE 4: Full 45-Run Unified Campaign Audit (41 Core + 4 Extended 3.0 Gyr)
# =============================================================================

def verify_campaign_45():
    print("\n" + "=" * 76)
    print("MODULE 4: Full 45-Run Unified Campaign Audit (80x144, 128x224 & 3.0 Gyr)")
    print("=" * 76)
    assert len(CAMPAIGN_45) == 45
    specs = rs.build_campaign_specs()
    assert len(specs) == 45
    # Verify 1-to-1 tag, resolution, stop-time, and seed alignment with run_suite.py!
    for s, r in zip(specs, CAMPAIGN_45):
        assert s["tag"] == r[0] and s["logM"] == r[1] and s["theory"] == r[2]
        assert s["NR"] == r[4] and s["Nphi"] == r[5] and s["t_end_gyr"] == r[6] and s["seed"] == r[7]

    by_tag = {r[0]: r for r in CAMPAIGN_45}
    masses = [9.5, 10.0, 10.4, 10.8, 11.1, 11.4]

    def get_series(prefix):
        sp, hii, p36, adv, enr, std, drf = [], [], [], [], [], [], []
        for lm in masses:
            t1 = f"{prefix}{lm:.1f}" + ("_s1" if prefix == "TD_F_M" else "")
            r1 = by_tag[t1]
            if prefix == "TD_F_M" and f"{prefix}{lm:.1f}_s2" in by_tag:
                r2 = by_tag[f"{prefix}{lm:.1f}_s2"]
                sp.append(0.5 * (r1[8] + r2[8]))
                std.append(0.5 * (r1[9] + r2[9]))
                drf.append(0.5 * (r1[10] + r2[10]))
                hii.append(0.5 * (r1[11] + r2[11]))
                p36.append(0.5 * (r1[13] + r2[13]))
                adv.append(0.5 * (r1[14] + r2[14]))
                enr.append(0.5 * (r1[15] + r2[15]))
            else:
                sp.append(r1[8]); std.append(r1[9]); drf.append(r1[10])
                hii.append(r1[11]); p36.append(r1[13]); adv.append(r1[14]); enr.append(r1[15])
        return tuple(np.array(x, dtype=float) for x in (sp, hii, p36, adv, enr, std, drf))

    q_sp, q_hi, q_36, q_adv, q_enr, _, q_drf = get_series("QSDW_GD_M")
    t_sp, t_hi, t_36, t_adv, t_enr, _, t_drf = get_series("TD_F_M")
    bl_sp, bl_hi, bl_36, bl_adv, bl_enr, _, _ = get_series("BD_lock_M")
    br_sp, br_hi, br_36, br_adv, br_enr, br_std, _ = get_series("BD_res_M")

    sq = stats.linregress(masses, q_sp)
    st = stats.linregress(masses, t_sp)
    sbl = stats.linregress(masses, bl_sp)
    sbr = stats.linregress(masses, br_sp)

    # QSDW shares across logM >= 10.0
    q_adv_sh = 100.0 * q_adv[1:] / q_sp[1:]
    q_enr_sh = 100.0 * q_enr[1:] / q_sp[1:]
    q_nl_sh = 100.0 * (q_sp[1:] - q_adv[1:] - q_enr[1:]) / q_sp[1:]
    print(f"  QSDW-GD mass slope (sp): {sq.slope:+.4f} dex/dex (r={sq.rvalue:+.3f}), "
          f"9.5->11.4: {q_sp[0]:+.4f} -> {q_sp[-1]:+.4f} [min={q_sp.min():+.4f}, max={q_sp.max():+.4f}]")
    print(f"  QSDW-GD adv/enr/nl shares (logM>=10.0): adv={q_adv_sh.min():.1f}%..{q_adv_sh.max():.1f}% (M11.4={q_adv_sh[-1]:.1f}%), "
          f"enr={q_enr_sh.min():.1f}%..{q_enr_sh.max():.1f}% (M11.4={q_enr_sh[-1]:.1f}%), "
          f"nl={q_nl_sh.min():.1f}%..{q_nl_sh.max():.1f}%")
    print(f"  TD-F    mass slope (sp): {st.slope:+.4f} dex/dex (r={st.rvalue:+.3f}), "
          f"9.5->11.4: {t_sp[0]:+.4f} -> {t_sp[-1]:+.4f}, mean adv={np.mean(t_adv):+.4f}+/-{np.std(t_adv):.4f} dex")
    print(f"  BD-lock 9.5->11.4: {bl_sp[0]:+.4f} -> {bl_sp[-1]:+.4f} [min={bl_sp.min():+.4f}, max={bl_sp.max():+.4f}], slope={sbl.slope:+.4f}")
    print(f"  BD-res  9.5->11.4: {br_sp[0]:+.4f} -> {br_sp[-1]:+.4f} [min={br_sp.min():+.4f}, max={br_sp.max():+.4f}], beat std={br_std.min():.4f}..{br_std.max():.4f}")
    print(f"  GD vs F at fixed mass (logM=10.4..11.1): mean(QSDW-GD - TD-F) = {np.mean(q_sp[2:5]-t_sp[2:5]):+.4f} dex (sp), {np.mean(q_hi[2:5]-t_hi[2:5]):+.4f} dex (HII)")
    print(f"  Operator attenuation QSDW-GD (logM>=10.0): mean(3.6um/sp)={np.mean(q_36[1:]/q_sp[1:]):.3f} ({(1-np.mean(q_36[1:]/q_sp[1:]))*100:.1f}% reduction)")
    print(f"  Operator shift (sp - HII):")
    print(f"    QSDW-GD: range [{(q_sp-q_hi).min():+.4f}, {(q_sp-q_hi).max():+.4f}], mean={np.mean(q_sp-q_hi):+.4f}")
    print(f"    BD-lock: range [{(bl_sp-bl_hi).min():+.4f}, {(bl_sp-bl_hi).max():+.4f}], mean={np.mean(bl_sp-bl_hi):+.4f}")
    print(f"    BD-res : range [{(br_sp-br_hi).min():+.4f}, {(br_sp-br_hi).max():+.4f}], mean={np.mean(br_sp-br_hi):+.4f}")
    print(f"    TD-F   : range [{(t_sp-t_hi).min():+.4f}, {(t_sp-t_hi).max():+.4f}], mean={np.mean(t_sp-t_hi):+.4f} (does NOT reach MUSE unbarred -0.0031 dex)")

    # Corotation sweep
    cr_tags = [("1.2", "QSDW_CR1.2"), ("1.6", "QSDW_CR1.6"), ("2.0", "QSDW_GD_M10.8"), ("2.6", "QSDW_CR2.6")]
    print("  Corotation sweep (R_CR/Re):",
          ", ".join(f"{r}:sp={by_tag[t][8]:+.4f}(adv={by_tag[t][14]:+.4f},enr={by_tag[t][15]:+.4f})" for r, t in cr_tags))

    # Resolution convergence (80x144 -> 128x224)
    dq_conv = abs(by_tag["CONV_QSDW_128x224"][8] - by_tag["QSDW_GD_M10.8"][8])
    db_conv = abs(by_tag["CONV_BDres_128x224"][8] - by_tag["BD_res_M10.8"][8])
    dsig_conv = abs(by_tag["CONV_QSDW_128x224"][26] - by_tag["QSDW_GD_M10.8"][26])
    print(f"  Resolution convergence (80x144 -> 128x224): |d_sp(QSDW)|={dq_conv:.4f}, |d_sp(BD-res)|={db_conv:.4f}, |d_sig(QSDW)|={dsig_conv:.4f} dex")

    # Extended stop-time convergence ([1.0,2.0] vs [2.0,3.0] Gyr at 80x144)
    for ttag in ("TCONV_QSDW_3Gyr", "TCONV_TDF_3Gyr", "TCONV_BDlock_3Gyr", "TCONV_BDres_3Gyr"):
        r = by_tag[ttag]
        diff = abs(r[8] - r[31])
        print(f"  Stop-time convergence {ttag:18s}: [1-2 Gyr]={r[31]:+.4f} -> [2-3 Gyr]={r[8]:+.4f} (|diff|={diff:.4f}, std={r[9]:.4f})")
        assert diff < max(0.0020, 1.0 * r[9])

    # Diffusion & mass-conserving hydro ablations
    d025, d400 = by_tag["QSDW_D0.25"], by_tag["QSDW_D4.00"]
    print(f"  Diffusion ablation (0.25x -> 4.0x D_turb): sp={d025[8]:+.4f} -> {d400[8]:+.4f} dex; sigma(O/H)={d025[26]:.4f} -> {d400[26]:.4f} dex")
    qc, brc = by_tag["QSDW_cons"], by_tag["BD_res_cons"]
    print(f"  Mass-conserving (S_Sigma=0) ablation: QSDW {by_tag['QSDW_GD_M10.8'][8]:+.4f} -> {qc[8]:+.4f}; BD-res {by_tag['BD_res_M10.8'][8]:+.4f} -> {brc[8]:+.4f}")

    # PHANGS-MUSE population synthesis (logM=10.4, 15/19=78.9% barred, 3.6um mask)
    f_bar = 15.0 / 19.0
    phangs_q = (1.0 - f_bar) * by_tag["QSDW_GD_M10.4"][13] + f_bar * 0.5 * (by_tag["BD_lock_M10.4"][13] + by_tag["BD_res_M10.4"][13])
    t36_104 = 0.5 * (by_tag["TD_F_M10.4_s1"][13] + by_tag["TD_F_M10.4_s2"][13])
    phangs_t = (1.0 - f_bar) * t36_104 + f_bar * 0.5 * (by_tag["BD_lock_M10.4"][13] + by_tag["BD_res_M10.4"][13])
    print(f"  PHANGS-MUSE synthesis (logM=10.4, 78.9% barred, 3.6um): {phangs_q:+.4f} dex (unbarred QSDW) / {phangs_t:+.4f} dex (unbarred TD-F)")

    # Assertions matching every claim in SOLUTION.md
    assert abs(sq.slope - 0.0069) < 0.0005 and sq.rvalue > 0.96
    assert abs(q_adv_sh[-1] - 61.0) < 0.1 and abs(q_enr_sh[-1] - 31.2) < 0.1
    assert abs(q_nl_sh.min() - 5.7) < 0.1 and abs(q_nl_sh.max() - 7.9) < 0.1
    assert abs(st.slope - 0.0020) < 0.0005 and st.rvalue > 0.95
    assert abs(np.mean(t_adv)) < 0.0005
    assert np.all(q_sp[1:] > t_sp[1:])
    assert np.all(q_sp > q_hi) and np.all(q_sp[1:] > q_36[1:])
    assert np.all(bl_adv < 0.0) and np.all(br_sp < 0.0)
    assert by_tag["QSDW_CR1.2"][8] < 0.0 < by_tag["QSDW_CR2.6"][8]
    assert by_tag["QSDW_CR2.6"][15] < by_tag["QSDW_GD_M10.8"][15]  # enr drops when CR leaves analysis zone!
    assert dq_conv < 0.0015 and db_conv < 0.0010 and dsig_conv < 0.0005
    assert d400[26] < d025[26]
    assert abs(phangs_q) < 0.002 and abs(phangs_t) < 0.002
    assert abs(q_drf.max()) < 0.0015 and abs(t_drf.max()) < 0.0020
    # Verify honest non-reproduction of negative unbarred MUSE shift (-0.0031 dex)
    assert np.mean(t_sp - t_hi) > -0.0010 and np.mean(q_sp - q_hi) > 0.0
    print("  [PASS] Module 4 full 45-run unified campaign assertions verified.")


if __name__ == "__main__":
    t_start = time.time()
    audit_sm20_table1()
    verify_analytical_theory()
    verify_live_numpy_hydro()
    verify_campaign_45()
    print("\n" + "=" * 76)
    print(f"ALL ASSERTIONS PASSED in {time.time() - t_start:.2f}s wall time (pure NumPy+SciPy).")
    print("=" * 76)
