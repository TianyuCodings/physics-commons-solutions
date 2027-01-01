#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-5336 (PC-005336):
"Natural astrophysical synthesis and observational detection of transactinide
superheavy elements" (revision addressing all reviewer requests on issue #12924).

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network, no external files).
Runtime: < 5 seconds.

Modules verified:
  1. Exact QED MeV opacity (Klein-Nishina + unscreened Bethe-Heitler vs Racah limits & Chen+22).
  2. Ray-integrated core-shell & two-component wind radiative transfer + zero-free-parameter
     benchmark of Holmbeck+23b Fig. 2 FRDM actinides against Wang+20 Fig. 4 (0.4-3.4%, 5-300 d)
     + exact Zhu+21 thermalization validation against Holmbeck+23b 1-day Case B masses.
  3. Verbatim 94-row Holmbeck+23b Appendix A audit (Rf A=267-275 verification & forensic
     reconciliation of Appendix A vs Fig. 2: t_th,f=206.4 d, t_th,a=103.2 d, M_ej=0.010 M_sun).
  4. Full all-fissioning-nuclei MeV comparison: Full HFB (Z=all, f_act in [0.50, 0.75, 1.00])
     vs HFB actinides-only (Z<104) vs HFB Z>=104-only vs Full FRDM (Z=all), rigorously
     separating genuinely mass- & distance-independent optically thin temporal shape ratios
     (F5/F30, F7/F30, alpha_gamma[5->30 d] tested over 100x mass span & wind obscuration),
     distance-independent R_{gamma/bol}(t), and conditional mass-/distance-dependent raw fluxes.
  5. Transient-exposure-corrected 3-sigma ToO & survey horizons (COSI, AMEGO, AMEGO-X) +
     exact GWTC-3 volumetric BNS rates (including 10 Mpc = 0.00419-0.712 events/century,
     40 Mpc = 0.268-45.6 events/century) and required flux-sensitivity gains.
  6. Nuclear-physics & stellar-abundance audit: NUBASE2020/AME2020, Petermann+12 barriers,
     Giuliani+18 BCPM-FRLDM 2.31 MeV -> 18.66 decades (4.62e18), BCPM-HFB14 1.03 MeV ->
     8.32 decades, L^2 triangle-inequality HFB14-FRLDM bracket [1.28, 3.34] MeV, and
     Roederer+23 A_fis>260 mass-balance degeneracy (explicitly including Rf A=267-275).
  7. Kilonova optical/NIR spectroscopy dilution bound (Domoto+24/25 Table 1).
"""

import math
import time
import numpy as np
from scipy import integrate, optimize

t_start = time.perf_counter()

# =============================================================================
# 1. FUNDAMENTAL CONSTANTS (CODATA 2018 / IAU 2015)
# =============================================================================
r_e_cm = 2.8179403262e-13
alpha_fs = 1.0 / 137.035999084
m_e_MeV = 0.51099895000
N_A = 6.02214076e23
MeV_to_erg = 1.602176634e-6
c_cgs = 2.99792458e10
M_sun_g = 1.98847e33
day_s = 86400.0
yr_s = 365.25 * day_s
kpc_cm = 3.0856775814913673e21
Mpc_cm = 3.0856775814913673e24

# =============================================================================
# 2. EMBEDDED VERBATIM PUBLISHED DATASETS
# =============================================================================

# 2A. Holmbeck et al. (2023b, ApJL 951, L13, arXiv:2304.02125) Fig. 2
# Exact vector vertices extracted directly from heavy_element_heating2.pdf
# (unthermalized specific heating rate qdot in erg g^-1 s^-1 vs time in days).
HOLMBECK23B_FIG2 = {
    'HFB_all': [
        (0.048328, 3.62967e+12), (0.067722, 2.38486e+12), (0.082879, 1.90160e+12),
        (0.10078,  1.56505e+12), (0.12743,  1.26932e+12), (0.1979,   8.59660e+11),
        (0.24409,  6.96204e+11), (0.2923,   5.68756e+11), (0.3466,   4.60370e+11),
        (0.41715,  3.56801e+11), (0.49563,  2.74885e+11), (0.59906,  2.01717e+11),
        (0.77687,  1.28075e+11), (1.1209,   6.73543e+10), (1.3202,   5.19518e+10),
        (1.5627,   4.07982e+10), (1.8448,   3.30127e+10), (2.2155,   2.68146e+10),
        (4.409,    1.25445e+10), (5.5294,   9.45438e+09), (6.8542,   7.07258e+09),
        (8.7006,   5.00127e+09), (11.873,   3.10228e+09), (15.521,   2.07057e+09),
        (17.96,    1.70519e+09), (20.252,   1.48560e+09), (22.649,   1.33294e+09),
        (25.706,   1.20710e+09), (29.8,     1.10293e+09), (35.618,   1.01171e+09),
        (94.602,   6.57733e+08), (129.3,    5.55749e+08), (171.49,   4.67818e+08),
        (232.35,   3.80786e+08), (365.76,   2.73105e+08), (784.0,    1.52777e+08),
        (981.67,   1.25540e+08), (1166.8,   1.05519e+08), (1368.2,   8.77377e+07),
    ],
    'HFB_lt104': [
        (0.04393,  1.79055e+12), (0.07717,  7.11960e+11), (0.096827, 5.06519e+11),
        (0.12144,  3.69615e+11), (0.15182,  2.77524e+11), (0.19326,  2.08694e+11),
        (0.24986,  1.57869e+11), (0.64458,  5.79529e+10), (0.84074,  4.20728e+10),
        (1.1209,   2.89789e+10), (1.5976,   1.78211e+10), (3.0826,   7.16296e+09),
        (4.0089,   5.07831e+09), (5.2347,   3.65591e+09), (6.4728,   2.87512e+09),
        (8.0649,   2.29930e+09), (9.854,    1.91771e+09), (12.173,   1.61619e+09),
        (14.899,   1.39969e+09), (17.96,    1.24914e+09), (22.154,   1.12250e+09),
        (28.163,   1.01421e+09), (75.116,   6.84399e+08), (109.74,   5.71448e+08),
        (148.88,   4.85261e+08), (204.33,   4.00915e+08), (287.51,   3.19352e+08),
        (476.47,   2.22816e+08), (718.54,   1.63740e+08), (902.35,   1.35519e+08),
        (1087.4,   1.13596e+08), (1256.9,   9.71146e+07),
    ],
    'HFB_lt90': [
        (0.04503,  1.13656e+12), (0.061711, 7.69464e+11), (0.084884, 5.06307e+11),
        (0.21198,  1.49544e+11), (0.31371,  9.25901e+10), (0.47157,  5.59385e+10),
        (0.62888,  3.82029e+10), (0.86203,  2.44331e+10), (1.95,     7.50750e+09),
        (2.4965,   5.47522e+09), (3.2319,   4.03825e+09), (7.4292,   1.55131e+09),
        (9.2773,   1.15942e+09), (11.873,   8.19508e+08), (20.252,   3.81756e+08),
        (24.355,   3.02802e+08), (29.8,     2.41716e+08), (39.026,   1.83458e+08),
        (72.68,    9.97450e+07), (92.166,   8.09560e+07), (113.65,   6.88741e+07),
        (148.88,   5.72503e+07), (261.43,   4.00324e+07), (433.4,    2.95301e+07),
        (805.82,   2.05238e+07), (1008.1,   1.75458e+07), (1219.7,   1.50001e+07),
    ],
    'FRDM_all': [
        (0.042164, 1.13437e+12), (0.055698, 8.06678e+11), (0.070243, 5.93638e+11),
        (0.087492, 4.33429e+11), (0.11298,  2.92742e+11), (0.19221,  1.28129e+11),
        (0.22961,  1.00282e+11), (0.27568,  7.99746e+10), (0.33046,  6.54900e+10),
        (0.42863,  5.05121e+10), (0.64572,  3.35850e+10), (0.81276,  2.60704e+10),
        (1.0203,   1.98650e+10), (1.3154,   1.43237e+10), (2.2846,   6.95387e+09),
        (2.8198,   5.45052e+09), (3.4237,   4.45485e+09), (4.561,    3.40152e+09),
        (7.7607,   2.07229e+09), (10.943,   1.46571e+09), (16.737,   9.55340e+08),
        (20.803,   7.86143e+08), (25.267,   6.73357e+08), (36.085,   5.21617e+08),
        (49.348,   4.14445e+08), (61.29,    3.46497e+08), (73.828,   2.91426e+08),
        (88.261,   2.41756e+08), (105.32,   1.96068e+08), (122.55,   1.60302e+08),
        (142.13,   1.28576e+08), (165.72,   9.93995e+07), (192.94,   7.47844e+07),
        (220.47,   5.66623e+07), (254.44,   4.08779e+07), (321.15,   2.30971e+07),
        (399.4,    1.35325e+07), (433.23,   1.13409e+07), (476.29,   9.47917e+06),
        (519.36,   8.26895e+06), (562.42,   7.47241e+06), (615.41,   6.84986e+06),
        (680.87,   6.38384e+06), (768.15,   6.01673e+06), (920.9,    5.64887e+06),
        (1348.2,   4.99436e+06),
    ],
    'FRDM_lt104': [
        (0.042164, 1.13096e+12), (0.055698, 8.04494e+11), (0.070243, 5.92242e+11),
        (0.087492, 4.32535e+11), (0.11298,  2.92176e+11), (0.19221,  1.27826e+11),
        (0.22961,  1.00028e+11), (0.27568,  7.97639e+10), (0.33046,  6.53156e+10),
        (0.42863,  5.03782e+10), (0.63196,  3.42565e+10), (0.79465,  2.66690e+10),
        (0.99348,  2.04579e+10), (1.2812,   1.47676e+10), (2.3505,   6.67978e+09),
        (2.8886,   5.27755e+09), (3.5209,   4.30963e+09), (4.7914,   3.23682e+09),
        (7.5732,   2.11675e+09), (10.644,   1.50619e+09), (17.186,   9.31647e+08),
        (21.26,    7.71860e+08), (26.085,   6.57518e+08), (40.384,   4.81484e+08),
        (52.309,   3.95747e+08), (65.316,   3.27329e+08), (78.519,   2.73926e+08),
        (93.133,   2.27471e+08), (108.56,   1.88662e+08), (126.46,   1.53305e+08),
        (146.05,   1.23118e+08), (165.72,   9.93995e+07), (192.94,   7.47844e+07),
        (220.47,   5.66623e+07), (254.44,   4.08779e+07), (321.15,   2.30971e+07),
        (399.4,    1.35325e+07), (433.23,   1.13409e+07), (476.29,   9.47917e+06),
        (519.36,   8.26895e+06), (562.42,   7.47241e+06), (615.41,   6.84986e+06),
        (680.87,   6.38384e+06), (768.15,   6.01673e+06), (920.9,    5.64887e+06),
        (1348.2,   4.99436e+06),
    ],
    'FRDM_lt90': [
        (0.045169, 9.98952e+11), (0.057152, 7.60820e+11), (0.070243, 5.85088e+11),
        (0.085858, 4.41988e+11), (0.10824,  3.11394e+11), (0.20249,  1.18119e+11),
        (0.24086,  9.34977e+10), (0.28738,  7.55168e+10), (0.35038,  6.09738e+10),
        (0.4917,   4.35757e+10), (0.65955,  3.22349e+10), (0.83243,  2.47695e+10),
        (1.0471,   1.86505e+10), (1.3498,   1.32697e+10), (2.5498,   5.55867e+09),
        (3.1747,   4.27045e+09), (4.0283,   3.28855e+09), (6.4633,   1.96523e+09),
        (7.9645,   1.52486e+09), (9.7468,   1.16392e+09), (11.841,   8.75258e+08),
        (14.847,   6.11023e+08), (24.448,   2.72700e+08), (30.998,   1.92789e+08),
        (41.538,   1.29275e+08), (78.519,   5.44342e+07), (142.13,   2.36746e+07),
        (192.94,   1.50130e+07), (295.06,   7.91565e+06), (338.54,   6.62635e+06),
        (382.01,   5.80607e+06), (418.87,   5.34516e+06), (476.29,   4.89527e+06),
        (533.71,   4.62545e+06), (615.41,   4.40297e+06), (768.15,   4.18778e+06),
        (1275.5,   3.78282e+06),
    ],
}

_FIG2_LOG = {
    k: (np.log10([p[0] for p in pts]), np.log10([p[1] for p in pts]))
    for k, pts in HOLMBECK23B_FIG2.items()
}

def q_fig2(curve, t_d):
    lt, lq = _FIG2_LOG[curve]
    return 10.0 ** np.interp(np.log10(t_d), lt, lq)

# 2B. Wang et al. (2020, ApJL 903, L3, arXiv:2008.03335) Fig. 4
# Exact vector curve values from lc_FRDM_10r_3.pdf at 10 kpc (0.01 M_sun, 0.3c core-shell):
# epoch_d: (F_prompt_fission_GEF, F_beta_gt35, F_total_observed) [ph cm^-2 s^-1]
WANG20_FIG4_REF = {
    1:   (1.7521e-04, 7.4589e-05, 2.5000e-04),
    3:   (3.6431e-04, 1.7700e-04, 5.4172e-04),
    5:   (4.3900e-04, 2.1470e-04, 6.5380e-04),
    10:  (4.6246e-04, 2.2539e-04, 6.8878e-04),
    30:  (3.8139e-04, 1.8522e-04, 5.6729e-04),
    60:  (2.7223e-04, 1.3196e-04, 4.0426e-04),
    100: (1.7391e-04, 8.4150e-05, 2.5817e-04),
    300: (2.0049e-05, 9.4495e-06, 2.9499e-05),
}

# 2C. Holmbeck et al. (2023b, arXiv:2304.02125) Appendix A (verbatim 94 rows)
# Tuple: (nuclide, X_HFB, Qdot_HFB_erg_s, ch_HFB, X_FRDM, Qdot_FRDM_erg_s, ch_FRDM)
HOLMBECK23B_APP_A = {
    0.3125: [  # Table A1: 7.5 hours (39 rows)
        ('267Rf', None, None, None, 6.56e-07, 8.93e+38, 'f'),
        ('268Rf', 9.36e-07, 6.69e+36, 'a', 2.79e-10, 1.18e+32, 'a'),
        ('269Rf', 9.89e-03, 1.41e+39, 'f', 6.08e-06, 6.18e+36, 'a'),
        ('270Rf', 2.01e-03, 2.31e+41, 'f', 3.34e-06, 3.83e+38, 'f'),
        ('271Rf', 9.51e-03, 3.17e+41, 'f', 6.61e-10, 2.20e+34, 'f'),
        ('272Rf', 6.44e-09, 1.07e+38, 'f', 6.95e-12, 1.16e+35, 'f'),
        ('273Rf', 1.98e-03, 2.60e+42, 'f', 1.19e-06, 1.56e+39, 'f'),
        ('274Rf', 2.27e-11, 3.30e+36, 'f', None, None, None),
        ('275Rf', 5.36e-03, 1.41e+42, 'f', 5.45e-12, 1.43e+33, 'f'),
        ('276Rf', 1.13e-10, 3.12e+35, 'f', 1.47e-08, 4.04e+37, 'f'),
        ('277Rf', 1.06e-05, 9.20e+37, 'b', None, None, None),
        ('278Rf', 9.24e-12, 5.06e+32, 'f', 1.37e-09, 7.49e+34, 'f'),
        ('279Rf', 3.61e-09, 9.01e+34, 'b', None, None, None),
        ('269Db', 5.91e-07, 4.74e+38, 'a', None, None, None),
        ('271Db', None, None, None, 3.64e-06, 5.89e+37, 'a'),
        ('272Db', None, None, None, 1.14e-12, 1.26e+32, 'f'),
        ('273Db', 2.65e-04, 1.22e+41, 'f', 9.51e-07, 4.37e+38, 'f'),
        ('275Db', 9.90e-05, 2.34e+42, 'f', 4.64e-12, 1.09e+35, 'f'),
        ('276Db', 1.57e-09, 2.85e+37, 'f', None, None, None),
        ('277Db', 2.88e-05, 3.14e+40, 'f', 3.30e-09, 3.48e+36, 'f'),
        ('278Db', 2.65e-06, 8.47e+39, 'f', 8.32e-11, 3.56e+34, 'f'),
        ('279Db', 9.55e-09, 3.14e+37, 'f', None, None, None),
        ('280Db', 8.54e-10, 4.48e+36, 'f', None, None, None),
        ('281Db', 3.45e-10, 1.27e+36, 'f', None, None, None),
        ('273Sg', 4.27e-07, 1.83e+40, 'f', 6.32e-09, 2.71e+38, 'f'),
        ('275Sg', 1.83e-04, 6.58e+41, 'f', 2.92e-09, 1.05e+37, 'f'),
        ('276Sg', 1.42e-12, 1.05e+36, 'f', None, None, None),
        ('277Sg', 7.82e-06, 6.03e+40, 'f', 1.83e-09, 1.41e+37, 'f'),
        ('278Sg', 7.15e-09, 1.36e+39, 'f', 9.57e-12, 1.82e+36, 'f'),
        ('279Sg', 1.16e-04, 4.54e+40, 'f', 1.86e-09, 7.28e+35, 'f'),
        ('280Sg', 2.27e-09, 1.53e+37, 'f', None, None, None),
        ('281Sg', 1.70e-06, 5.00e+36, 'f', None, None, None),
        ('282Sg', 9.35e-10, 3.10e+35, 'f', None, None, None),
        ('283Sg', 6.28e-12, 2.87e+33, 'f', None, None, None),
        ('277Bh', 5.39e-10, 5.20e+37, 'a', 3.80e-11, 5.09e+35, 'f'),
        ('282Bh', 1.01e-10, 1.94e+35, 'f', None, None, None),
        ('283Bh', 2.40e-11, 3.81e+33, 'f', None, None, None),
        ('282Hs', 3.48e-12, 7.56e+33, 'f', None, None, None),
        ('283Hs', 1.61e-12, 2.54e+31, 'a', None, None, None),
    ],
    1.0: [  # Table A2: 1 day (26 rows)
        ('267Rf', None, None, None, 7.82e-07, 1.06e+39, 'f'),
        ('268Rf', 3.02e-07, 2.13e+36, 'a', 2.66e-10, 1.12e+32, 'a'),
        ('269Rf', 1.02e-02, 1.44e+39, 'f', 5.44e-06, 5.47e+36, 'a'),
        ('270Rf', 1.17e-03, 1.33e+41, 'f', 1.94e-06, 2.21e+38, 'f'),
        ('271Rf', 7.63e-03, 2.53e+41, 'f', None, None, None),
        ('273Rf', 5.57e-06, 7.30e+39, 'f', 1.02e-08, 1.34e+37, 'f'),
        ('275Rf', 1.73e-04, 4.51e+40, 'f', None, None, None),
        ('276Rf', None, None, None, 4.96e-12, 1.36e+34, 'f'),
        ('277Rf', 1.04e-10, 6.37e+32, 'f', None, None, None),
        ('278Rf', None, None, None, 2.67e-11, 1.46e+33, 'f'),
        ('269Db', 6.11e-07, 4.83e+38, 'a', None, None, None),
        ('271Db', None, None, None, 6.72e-07, 1.08e+37, 'a'),
        ('273Db', 3.50e-05, 1.60e+40, 'f', 1.42e-07, 6.50e+37, 'f'),
        ('275Db', 3.19e-06, 7.50e+40, 'f', None, None, None),
        ('277Db', 9.38e-11, 1.02e+35, 'f', None, None, None),
        ('278Db', 1.91e-12, 6.08e+33, 'f', 1.62e-12, 6.93e+32, 'f'),
        ('273Sg', 5.70e-08, 2.43e+39, 'f', 9.50e-10, 4.06e+37, 'f'),
        ('275Sg', 6.06e-06, 2.17e+40, 'f', None, None, None),
        ('277Sg', 2.14e-11, 1.64e+35, 'f', None, None, None),
        ('279Sg', 1.52e-05, 5.91e+39, 'f', 5.54e-10, 2.16e+35, 'f'),
        ('281Sg', 1.68e-06, 4.90e+36, 'f', None, None, None),
        ('282Sg', 8.36e-11, 2.76e+34, 'f', None, None, None),
        ('282Bh', 1.02e-11, 1.95e+34, 'f', None, None, None),
        ('283Bh', 9.81e-12, 1.55e+33, 'f', None, None, None),
        ('282Hs', 3.69e-13, 7.97e+32, 'f', None, None, None),
        ('283Hs', 2.15e-12, 3.35e+31, 'a', None, None, None),
    ],
    7.0: [  # Table A3: 1 week (17 rows)
        ('267Rf', None, None, None, 9.97e-08, 1.31e+38, 'f'),
        ('268Rf', 6.28e-10, 4.08e+33, 'a', 1.73e-10, 6.71e+31, 'a'),
        ('269Rf', 9.65e-03, 1.32e+39, 'f', 2.05e-06, 1.90e+36, 'a'),
        ('270Rf', 5.70e-05, 6.33e+39, 'f', 1.74e-08, 1.93e+36, 'f'),
        ('271Rf', 2.20e-03, 7.10e+40, 'f', None, None, None),
        ('273Rf', 1.02e-10, 1.30e+35, 'f', None, None, None),
        ('275Rf', 7.35e-11, 1.87e+34, 'f', None, None, None),
        ('277Rf', 9.13e-11, 5.46e+32, 'f', None, None, None),
        ('269Db', 5.79e-07, 4.23e+38, 'a', None, None, None),
        ('271Db', None, None, None, 1.05e-12, 1.54e+31, 'a'),
        ('273Db', 1.38e-10, 6.15e+34, 'f', None, None, None),
        ('275Db', 1.34e-12, 3.07e+34, 'f', None, None, None),
        ('277Db', 7.18e-11, 7.57e+34, 'f', None, None, None),
        ('275Sg', 2.31e-12, 8.03e+33, 'f', None, None, None),
        ('277Sg', 1.56e-11, 1.16e+35, 'f', None, None, None),
        ('279Sg', 3.79e-10, 1.44e+35, 'f', None, None, None),
        ('281Sg', 1.54e-06, 4.38e+36, 'f', None, None, None),
    ],
    30.0: [  # Table A4: 1 month (12 rows)
        ('267Rf', None, None, None, 3.68e-11, 4.38e+34, 'f'),
        ('268Rf', None, None, None, 3.30e-11, 9.56e+30, 'a'),
        ('269Rf', 7.79e-03, 9.65e+38, 'f', 4.95e-08, 3.44e+34, 'a'),
        ('270Rf', 9.14e-10, 9.17e+34, 'f', None, None, None),
        ('271Rf', 1.87e-05, 5.46e+38, 'f', None, None, None),
        ('273Rf', 7.28e-11, 8.39e+34, 'f', None, None, None),
        ('277Rf', 6.53e-11, 3.53e+32, 'f', None, None, None),
        ('269Db', 4.67e-07, 2.57e+38, 'a', None, None, None),
        ('273Db', 1.19e-11, 4.81e+33, 'f', None, None, None),
        ('277Db', 5.13e-11, 4.89e+34, 'f', None, None, None),
        ('277Sg', 1.12e-11, 7.53e+34, 'f', None, None, None),
        ('281Sg', 1.10e-06, 2.83e+36, 'f', None, None, None),
    ],
}

# 2D. NUBASE2020 + AME2020 experimental audit (verified from IAEA raw files)
NUBASE2020_AUDIT = [
    ('252Cf', 252,  98, 966.066, 0.03103, +2.500, False, 'Too slow (2.645 yr, b_sf=3.1%); dominates 10^3-10^4 d'),
    ('254Cf', 254,  98,  60.500, 0.99690, +3.052, False, 'Dominates 15-300 d (flat/slow over 5-30 d)'),
    ('256Fm', 256, 100,   0.109, 0.91900, +1.700, False, 'Doubly blocked: 256Cf (12.3 m, 100% SF) & Q_b(256Cf->Es)=-0.144 MeV'),
    ('256Md', 256, 101,   0.054, 0.03000, -1.971, False, 'Beta-blocked (Q_b<0) and b_sf < 3%'),
    ('257Fm', 257, 100, 100.500, 0.00210, +0.813, False, 'Negligible SF (0.21%) and too slow (100.5 d)'),
    ('259Md', 259, 101,   0.067, 1.00000, +0.140, False, 'Blocked by 259Fm (1.5 s, 100% SF)'),
    ('260Md', 260, 101,  27.800, 1.00000, -0.784, False, 'Beta-blocked: Q_b(260Fm->260Md)=-0.784 MeV < 0'),
    ('262Lr', 262, 103,   0.167, 0.10000, -2.004, False, 'Beta-blocked (Q_b<0) and b_sf < 10%'),
    ('266Lr', 266, 103,   0.917, 1.00000, None,   False, 'Z=103 N=163; all neutron-rich A=266 parents unmeasured'),
]
NUBASE2020_Z104_STATS = {
    'GS_total': 188,
    'GS_measured_T12': 118,
    'all_states_measured_T12': 154,
    'max_Z': 118,
    'max_N_measured': 177,
    'longest_GS': ('268Db', 268, 105, 29.0 / 24.0),
    'second_GS':  ('267Rf', 267, 104,  2.5 / 24.0),
}

# =============================================================================
# 3. MODULE 1: EXACT QED MEV GAMMA OPACITY BENCHMARK vs CHEN+22 (NIST XCOM)
# =============================================================================
def sigma_KN(E_MeV):
    x = E_MeV / m_e_MeV
    t1 = ((1.0 + x) / (x**3)) * (2.0 * x * (1.0 + x) / (1.0 + 2.0 * x) - math.log(1.0 + 2.0 * x))
    t2 = math.log(1.0 + 2.0 * x) / (2.0 * x)
    t3 = -(1.0 + 3.0 * x) / ((1.0 + 2.0 * x)**2)
    return 2.0 * math.pi * (r_e_cm**2) * (t1 + t2 + t3)

def sigma_pair_BH_dimless(k):
    """Exact unscreened nuclear Bethe-Heitler cross-section in units of alpha * Z^2 * r_e^2."""
    if k <= 2.0:
        return 0.0
    def integrand(ep):
        em = k - ep
        pp = math.sqrt(max(ep*ep - 1.0, 0.0))
        pm = math.sqrt(max(em*em - 1.0, 0.0))
        if pp <= 1e-14 or pm <= 1e-14:
            return 0.0
        L = 2.0 * math.log((ep * em + pp * pm + 1.0) / k)
        lp = 2.0 * math.log(ep + pp)
        lm = 2.0 * math.log(em + pm)
        t1 = -4.0 / 3.0 - 2.0 * ep * em * (pp*pp + pm*pm) / (pp*pp * pm*pm)
        t2 = ep * lm / (pm**3) + em * lp / (pp**3) - lp * lm / (pp * pm)
        t3 = L * (
            -8.0 / 3.0 * ep * em / (pp * pm)
            + (k*k / (pp**3 * pm**3)) * (ep*ep * em*em + pp*pp * pm*pm - ep * em)
            - (k / (2.0 * pp * pm)) * (
                (ep * em - pp*pp) * lp / (pp**3)
                + (ep * em - pm*pm) * lm / (pm**3)
            )
        )
        return (pp * pm / (k**3)) * (t1 + t2 + t3)
    val, _ = integrate.quad(integrand, 1.0, k - 1.0, epsabs=1e-12, epsrel=1e-9)
    return val

def kappa_rproc(E_MeV, comp):
    s_kn = sigma_KN(E_MeV)
    s_bh_u = alpha_fs * (r_e_cm**2) * sigma_pair_BH_dimless(E_MeV / m_e_MeV)
    return sum(X * (N_A / A) * (Z * s_kn + (Z**2) * s_bh_u) for X, Z, A in comp)

bh_thr = sigma_pair_BH_dimless(2.01)
racah_thr = (math.pi / 12.0) * (0.01**3)
bh_ur = sigma_pair_BH_dimless(1000.0)
racah_ur = (28.0 / 9.0) * math.log(2000.0) - 218.0 / 27.0
assert abs(bh_thr / racah_thr - 0.9864) < 0.002
assert abs(bh_ur / racah_ur - 1.0) < 1e-3

comp_dyn = [(0.30, 54, 132), (0.10, 64, 158), (0.39, 78, 195), (0.18, 92, 238), (0.03, 104, 272)]
comp_wind = [(0.60, 38, 90), (0.35, 52, 130), (0.05, 64, 158)]
kap_dyn_42 = kappa_rproc(4.2, comp_dyn)
kap_dyn_50 = kappa_rproc(5.0, comp_dyn)
assert 0.035 < kap_dyn_42 < 0.043 and 0.036 < kap_dyn_50 < 0.044
kappa_35_10 = 0.0390   # cm^2 g^-1 (matches Chen+22 NIST XCOM over 3.5-7 MeV)
kappa_wind_MeV = 0.0335

print("========================================================================")
print("1. QED MEV OPACITY BENCHMARK (Klein-Nishina + Bethe-Heitler vs Chen+22)")
print("========================================================================")
print(f"  BH threshold (k=2.01) / Racah = {bh_thr/racah_thr:.5f} (exact 0.9865)")
print(f"  BH UR limit (k=1000)  / Racah = {bh_ur/racah_ur:.6f}")
for E in [1.0, 2.0, 3.5, 4.2, 5.0, 7.0, 10.0]:
    print(f"  E = {E:4.1f} MeV: kappa_dyn = {kappa_rproc(E, comp_dyn):.4f} cm^2/g, kappa_wind = {kappa_rproc(E, comp_wind):.4f} cm^2/g")

# =============================================================================
# 4. MODULE 2: VECTORIZED RADIATIVE TRANSFER, WANG+20 BENCHMARK & THERMALIZATION
# =============================================================================
NODES_X, WEIGHTS_X = np.polynomial.legendre.leggauss(20)
NODES_MU, WEIGHTS_MU = np.polynomial.legendre.leggauss(24)

def escape_prob_uniform(tau_0):
    if tau_0 < 1e-8:
        return 1.0 - 0.75 * tau_0
    return (3.0 / (4.0 * tau_0)) * (
        1.0 - 1.0 / (2.0 * tau_0**2) + (1.0 / tau_0 + 1.0 / (2.0 * tau_0**2)) * math.exp(-2.0 * tau_0)
    )

def _precompute_coreshell_geom(f_shell=0.10, rho_ratio=1000.0):
    r_vol = ((1.0 - f_shell) / f_shell) / rho_ratio
    eta = (r_vol / (1.0 + r_vol)) ** (1.0 / 3.0)
    mu = NODES_MU[None, :]
    wmu = 0.5 * WEIGHTS_MU[None, :]
    # Core grid (nx, nmu)
    xc = (0.5 * eta * (NODES_X + 1.0))[:, None]
    wc = (0.5 * eta * WEIGHTS_X * (3.0 * (0.5 * eta * (NODES_X + 1.0))**2 / (eta**3)))[:, None]
    s_out_c = -xc * mu + np.sqrt(np.maximum(xc*xc * mu*mu + 1.0 - xc*xc, 0.0))
    s_c_in = -xc * mu + np.sqrt(np.maximum(xc*xc * mu*mu + eta*eta - xc*xc, 0.0))
    # Shell grid (nx, nmu)
    xs_1d = 0.5 * (1.0 - eta) * NODES_X + 0.5 * (1.0 + eta)
    xs = xs_1d[:, None]
    ws = (0.5 * (1.0 - eta) * WEIGHTS_X * (3.0 * xs_1d**2 / (1.0 - eta**3)))[:, None]
    s_out_s = -xs * mu + np.sqrt(np.maximum(xs*xs * mu*mu + 1.0 - xs*xs, 0.0))
    b2_s = xs*xs * (1.0 - mu*mu)
    hit = (mu < 0.0) & (b2_s < eta*eta)
    s_c_sh = np.where(hit, 2.0 * np.sqrt(np.maximum(eta*eta - b2_s, 0.0)), 0.0)
    return (eta, f_shell, wc, wmu, s_c_in, s_out_c - s_c_in, ws, s_c_sh, s_out_s - s_c_sh)

_CS_GEOM_DEFAULT = _precompute_coreshell_geom(0.10, 1000.0)

def escape_prob_coreshell(t_s, M_g, v0, f_shell=0.10, rho_ratio=1000.0, kappa=kappa_35_10):
    geom = _CS_GEOM_DEFAULT if (f_shell == 0.10 and rho_ratio == 1000.0) else _precompute_coreshell_geom(f_shell, rho_ratio)
    eta, fs, wc, wmu, sc_in, ss_in, ws, sc_sh, ss_sh = geom
    a = v0 * t_s
    R_c = eta * a
    rho_1 = ((1.0 - fs) * M_g) / ((4.0 / 3.0) * math.pi * (R_c**3))
    rho_2 = (fs * M_g) / ((4.0 / 3.0) * math.pi * (a**3 - R_c**3))
    tau_1 = kappa * rho_1 * a
    tau_2 = kappa * rho_2 * a
    P_core = float(np.sum(wc * wmu * np.exp(-(tau_1 * sc_in + tau_2 * ss_in))))
    P_shell = float(np.sum(ws * wmu * np.exp(-(tau_1 * sc_sh + tau_2 * ss_sh))))
    return (1.0 - fs) * P_core + fs * P_shell

def escape_prob_twocomp(t_s, M_dyn_g, v_dyn, M_wind_g, v_wind, kappa_dyn=kappa_35_10, kappa_wind=kappa_wind_MeV):
    tau_dyn = 3.0 * kappa_dyn * M_dyn_g / (4.0 * math.pi * (v_dyn * t_s)**2)
    P_bare = escape_prob_uniform(tau_dyn)
    tau_env = 3.0 * kappa_wind * M_wind_g / (4.0 * math.pi * (v_wind * t_s)**2)
    P_ensh = P_bare * math.exp(-tau_env)
    eta_w = min(v_wind / v_dyn, 0.99)
    rho_d = M_dyn_g / ((4.0 / 3.0) * math.pi * ((v_dyn * t_s)**3 - (v_wind * t_s)**3))
    rho_w = M_wind_g / ((4.0 / 3.0) * math.pi * (v_wind * t_s)**3)
    td = kappa_dyn * rho_d * (v_dyn * t_s)
    tw = kappa_wind * rho_w * (v_dyn * t_s)
    xs_1d = 0.5 * (1.0 - eta_w) * NODES_X + 0.5 * (1.0 + eta_w)
    xs = xs_1d[:, None]
    ws = (0.5 * (1.0 - eta_w) * WEIGHTS_X * (3.0 * xs_1d**2 / (1.0 - eta_w**3)))[:, None]
    mu = NODES_MU[None, :]
    wmu = 0.5 * WEIGHTS_MU[None, :]
    s_out = -xs * mu + np.sqrt(np.maximum(xs*xs * mu*mu + 1.0 - xs*xs, 0.0))
    b2 = xs*xs * (1.0 - mu*mu)
    hit = (mu < 0.0) & (b2 < eta_w*eta_w)
    s_c = np.where(hit, 2.0 * np.sqrt(np.maximum(eta_w*eta_w - b2, 0.0)), 0.0)
    tau = tw * s_c + td * (s_out - s_c)
    P_outer = float(np.sum(ws * wmu * np.exp(-tau)))
    return P_bare, P_outer, P_ensh

# Prompt fission gamma yields >3.5 MeV from Wang et al. (2020, Fig. 1)
Y_GEF_gt35 = 0.2138     # ph / fission (>3.5 MeV)
Y_FREYA_gt35 = 0.1586   # ph / fission (>3.5 MeV)
Y_EXP_gt35 = 0.1181     # ph / fission (>3.5 MeV, 252Cf(sf))
frac_35_50 = 0.856      # fraction of >3.5 MeV photons in COSI 3.5-5.0 MeV band
E_mean_gt35 = 4.23      # MeV mean photon energy (>3.5 MeV)
Q_fis_act_MeV = 220.0   # MeV / fission for actinides (90 <= Z <= 103)
Q_fis_she_MeV = 250.0   # MeV / fission for transactinides (Z >= 104)

# Exact Zhu et al. (2021, arXiv:2010.03668, Eqs. 5-10) thermalization efficiencies
def f_therm_beta(t_d, M_msun, v_c):
    M01 = M_msun / 0.01
    v02 = v_c / 0.2
    t_b = 12.9 * (M01 ** (2.0 / 3.0)) * (v02 ** (-2.0))
    t_g = 0.3 * (M01 ** 0.5) * (v02 ** (-1.0))
    return 0.25 / (1.0 + t_d / t_b) + 0.25 * (1.0 - math.exp(-((t_g / t_d) ** 2)))

def f_therm_alpha(t_d, M_msun, v_c):
    t_a = 2.0 * 12.9 * ((M_msun / 0.01) ** (2.0 / 3.0)) * ((v_c / 0.2) ** (-2.0))
    return (1.0 + t_d / t_a) ** (-1.5)

def f_therm_fis(t_d, M_msun, v_c):
    t_f = 4.0 * 12.9 * ((M_msun / 0.01) ** (2.0 / 3.0)) * ((v_c / 0.2) ** (-2.0))
    return 1.0 / (1.0 + t_d / t_f)

def q_eff_bol(model, t_d, M_msun, v_c, f_hfb_act=0.75):
    fb = f_therm_beta(t_d, M_msun, v_c)
    fa = f_therm_alpha(t_d, M_msun, v_c)
    ff = f_therm_fis(t_d, M_msun, v_c)
    if model == 'HFB_all':
        q90 = q_fig2('HFB_lt90', t_d)
        qact = max(q_fig2('HFB_lt104', t_d) - q90, 0.0)
        qshe = max(q_fig2('HFB_all', t_d) - q_fig2('HFB_lt104', t_d), 0.0)
        return q90 * fb + qact * (f_hfb_act * ff + (1.0 - f_hfb_act) * fa) + qshe * ff
    elif model == 'HFB_lt104':
        q90 = q_fig2('HFB_lt90', t_d)
        qact = max(q_fig2('HFB_lt104', t_d) - q90, 0.0)
        return q90 * fb + qact * (f_hfb_act * ff + (1.0 - f_hfb_act) * fa)
    elif model == 'HFB_lt90':
        return q_fig2('HFB_lt90', t_d) * fb
    elif model == 'FRDM_all':
        q90 = q_fig2('FRDM_lt90', t_d)
        qact = max(q_fig2('FRDM_lt104', t_d) - q90, 0.0)
        qshe = max(q_fig2('FRDM_all', t_d) - q_fig2('FRDM_lt104', t_d), 0.0)
        return q90 * fb + (qact + qshe) * ff
    raise ValueError(model)

print("\n========================================================================")
print("2. ZERO-FREE-PARAMETER BENCHMARK: HOLMBECK FIG 2 -> WANG+20 FIG 4 & CASE B")
print("========================================================================")
max_err_5_300 = 0.0
for td in [1, 3, 5, 10, 30, 60, 100, 300]:
    P_cs = escape_prob_coreshell(td * day_s, 0.01 * M_sun_g, 0.3 * c_cgs, 0.10, 1000.0, kappa_35_10)
    q_act_frdm = q_fig2('FRDM_lt104', td) - q_fig2('FRDM_lt90', td)
    F_pred = (0.01 * M_sun_g) * (q_act_frdm / (Q_fis_act_MeV * MeV_to_erg)) * Y_GEF_gt35 * P_cs / (4.0 * math.pi * (10.0 * kpc_cm)**2)
    F_w_fis, F_w_bet, F_w_tot = WANG20_FIG4_REF[td]
    err_pct = 100.0 * (F_pred / F_w_fis - 1.0)
    if td >= 5:
        max_err_5_300 = max(max_err_5_300, abs(err_pct))
    print(f"  t={td:3d} d: P_esc={P_cs:.4f} | pred={F_pred:.4e} vs Wang_fis={F_w_fis:.4e} ({err_pct:+.2f}%) | Wang beta/fis={F_w_bet/F_w_fis:.3f}")
assert max_err_5_300 < 3.5, f"Wang+20 5-300 d benchmark error too high: {max_err_5_300}%"

# Verify FRDM actinide decay T1/2 in Fig. 2 matches 254Cf (60.5 d)
q_frdm_act_30 = q_fig2('FRDM_lt104', 30.0) - q_fig2('FRDM_lt90', 30.0)
q_frdm_act_60 = q_fig2('FRDM_lt104', 60.0) - q_fig2('FRDM_lt90', 60.0)
q_frdm_act_100 = q_fig2('FRDM_lt104', 100.0) - q_fig2('FRDM_lt90', 100.0)
q_frdm_act_200 = q_fig2('FRDM_lt104', 200.0) - q_fig2('FRDM_lt90', 200.0)
t12_frdm_act_30_100 = 70.0 * math.log(2.0) / math.log(q_frdm_act_30 / q_frdm_act_100)
t12_frdm_act_60_200 = 140.0 * math.log(2.0) / math.log(q_frdm_act_60 / q_frdm_act_200)
print(f"  FRDM Fig. 2 actinide effective T1/2: 30->100 d = {t12_frdm_act_30_100:.2f} d, 60->200 d = {t12_frdm_act_60_200:.2f} d (254Cf = 60.5 d)")
assert 57.0 < t12_frdm_act_30_100 < 62.0 and 59.0 < t12_frdm_act_60_200 < 63.0

# Verify Case B bolometrically rescaled 1-day masses against Holmbeck+23b (0.00051, 0.00163, 0.00541 M_sun)
Q_ref_1d = 0.005 * M_sun_g * q_eff_bol('FRDM_all', 1.0, 0.005, 0.1)
print("  Holmbeck+23b Fig. 4 1-day bolometrically rescaled masses (v=0.1c):")
for mod, pub_M in [('HFB_all', 0.00051), ('HFB_lt104', 0.00163), ('HFB_lt90', 0.00541)]:
    M_fit = optimize.brentq(lambda m: m * M_sun_g * q_eff_bol(mod, 1.0, m, 0.1, 0.75) - Q_ref_1d, 1e-5, 0.05)
    print(f"    {mod:10s}: computed {M_fit:.5f} M_sun vs published {pub_M:.5f} M_sun (ratio {M_fit/pub_M:.3f})")
    assert abs(M_fit / pub_M - 1.0) < 0.07

# =============================================================================
# 5. MODULE 3: VERBATIM 94-ROW APPENDIX A AUDIT & FORENSIC RECONCILIATION
# =============================================================================
print("\n========================================================================")
print("3. HOLMBECK+23b APPENDIX A AUDIT (94 ROWS, Rf A=267-275 & M_ej CHECK)")
print("========================================================================")
total_rows = sum(len(v) for v in HOLMBECK23B_APP_A.values())
assert total_rows == 94

# Verify Rf (Z=104) fissioning mass numbers in Appendix A (refutes A_fis >= 278!)
rf_fis_HFB = sorted(set(
    int(nuc[:-2]) for rows in HOLMBECK23B_APP_A.values()
    for nuc, xh, qh, ch, xf, qf, cf in rows
    if nuc.endswith('Rf') and ch == 'f'
))
rf_fis_FRDM = sorted(set(
    int(nuc[:-2]) for rows in HOLMBECK23B_APP_A.values()
    for nuc, xh, qh, ch, xf, qf, cf in rows
    if nuc.endswith('Rf') and cf == 'f'
))
assert rf_fis_HFB == [269, 270, 271, 272, 273, 274, 275, 276, 277, 278]
assert 267 in rf_fis_FRDM
print(f"  Appendix A fissioning Rf (Z=104) A in HFB : {rf_fis_HFB} (dominant A=269-275; Z/A=0.3782-0.3866)")
print(f"  Appendix A fissioning Rf (Z=104) A in FRDM: {rf_fis_FRDM} (includes 267Rf; Z/A={104/267:.4f})")

# Check Appendix A sums vs Fig. 2 (Z=all - Z<104) at 0.005 vs 0.010 M_sun
for td, label in [(0.3125, '7.5 h'), (1.0, '1 d'), (7.0, '7 d'), (30.0, '30 d')]:
    rows = HOLMBECK23B_APP_A[td]
    Qh_tot = sum(qh for _, _, qh, _, _, _, _ in rows if qh is not None)
    Qh_fis = sum(qh for _, _, qh, ch, _, _, _ in rows if qh is not None and ch == 'f')
    Qf_tot = sum(qf for _, _, _, _, _, qf, _ in rows if qf is not None)
    q_she_fig2 = q_fig2('HFB_all', td) - q_fig2('HFB_lt104', td)
    Q_fig2_005 = 0.005 * M_sun_g * q_she_fig2 * f_therm_fis(td, 0.005, 0.1)
    Q_fig2_010 = 0.010 * M_sun_g * q_she_fig2 * f_therm_fis(td, 0.010, 0.1)
    print(f"  {label:5s}: AppA Q_HFB={Qh_tot:.3e} (fis {100*Qh_fis/Qh_tot:.2f}%, FRDM {Qf_tot:.3e}) | AppA/Fig2(0.005)={Qh_tot/Q_fig2_005:.3f} | AppA/Fig2(0.010)={Qh_tot/Q_fig2_010:.3f}")

# Forensic thermalization time check on unfed 281Sg and 269Db across 7.5 h -> 30 d!
# For an unfed nuclide, Q(t)/X(t) = const * f_therm(t) = const * (1 + t/t_th)^(-n)
sg281 = {td: [(xh, qh) for nuc, xh, qh, *_ in rows if nuc == '281Sg'][0] for td, rows in HOLMBECK23B_APP_A.items()}
r_sg_7h = sg281[0.3125][1] / sg281[0.3125][0]
r_sg_30d = sg281[30.0][1] / sg281[30.0][0]
# (1 + 30/t_th) / (1 + 0.3125/t_th) = r_sg_7h / r_sg_30d
rho_sg = r_sg_7h / r_sg_30d
t_th_f_fit = (30.0 - rho_sg * 0.3125) / (rho_sg - 1.0)
# 281Sg decay constant from X(30d)/X(0.3125d)
lam_281Sg = math.log(sg281[0.3125][0] / sg281[30.0][0]) / ((30.0 - 0.3125) * day_s)
Q_281Sg_at_005 = (sg281[0.3125][1] / f_therm_fis(0.3125, 0.005, 0.1)) / ((sg281[0.3125][0] * 0.005 * M_sun_g * N_A / 281.0) * lam_281Sg) / MeV_to_erg
Q_281Sg_at_010 = (sg281[0.3125][1] / f_therm_fis(0.3125, 0.010, 0.1)) / ((sg281[0.3125][0] * 0.010 * M_sun_g * N_A / 281.0) * lam_281Sg) / MeV_to_erg
# 269Db (alpha emitter, n=1.5)
db269 = {td: [(xh, qh) for nuc, xh, qh, *_ in rows if nuc == '269Db'][0] for td, rows in HOLMBECK23B_APP_A.items()}
rho_db = (db269[0.3125][1] / db269[0.3125][0]) / (db269[30.0][1] / db269[30.0][0])
rho_db_lin = rho_db ** (1.0 / 1.5)
t_th_a_fit = (30.0 - rho_db_lin * 0.3125) / (rho_db_lin - 1.0)
print(f"  Forensic thermalization fit from App A: t_th,f = {t_th_f_fit:.1f} d (Zhu+21 for 0.010 M_sun,0.1c = 206.4 d; 0.005 M_sun = 130.0 d)")
print(f"                                          t_th,a = {t_th_a_fit:.1f} d (Zhu+21 for 0.010 M_sun,0.1c = 103.2 d; 0.005 M_sun =  65.0 d)")
print(f"  281Sg implied b_f*Q_f: {Q_281Sg_at_005:.1f} MeV at 0.005 M_sun (unphysical) vs {Q_281Sg_at_010:.1f} MeV at 0.010 M_sun (physical)")
assert 200.0 < t_th_f_fit < 215.0 and 100.0 < t_th_a_fit < 107.0
assert 245.0 < Q_281Sg_at_010 < 280.0

# =============================================================================
# 6. MODULE 4: FULL ALL-FISSIONING-NUCLEI COMPARISON & OBSERVABLE CLASSIFICATION
# =============================================================================
def fission_rate_per_g(model, t_d, f_hfb_act=0.75, Q_she=Q_fis_she_MeV, Q_act=Q_fis_act_MeV):
    if model == 'HFB_all':
        q_she = max(q_fig2('HFB_all', t_d) - q_fig2('HFB_lt104', t_d), 0.0)
        q_act = max(q_fig2('HFB_lt104', t_d) - q_fig2('HFB_lt90', t_d), 0.0)
        return q_she / (Q_she * MeV_to_erg) + f_hfb_act * q_act / (Q_act * MeV_to_erg)
    elif model == 'HFB_she':
        q_she = max(q_fig2('HFB_all', t_d) - q_fig2('HFB_lt104', t_d), 0.0)
        return q_she / (Q_she * MeV_to_erg)
    elif model == 'HFB_act':
        q_act = max(q_fig2('HFB_lt104', t_d) - q_fig2('HFB_lt90', t_d), 0.0)
        return f_hfb_act * q_act / (Q_act * MeV_to_erg)
    elif model == 'FRDM_all':
        q_she = max(q_fig2('FRDM_all', t_d) - q_fig2('FRDM_lt104', t_d), 0.0)
        q_act = max(q_fig2('FRDM_lt104', t_d) - q_fig2('FRDM_lt90', t_d), 0.0)
        return q_she / (Q_she * MeV_to_erg) + q_act / (Q_act * MeV_to_erg)
    raise ValueError(model)

def flux_gt35(model, t_d, M_msun=0.01, v_c=0.3, D_kpc=10.0, geom='coreshell',
              f_hfb_act=0.75, Q_she=Q_fis_she_MeV, Y=Y_GEF_gt35, M_wind=0.0, v_wind=0.08):
    R_g = fission_rate_per_g(model, t_d, f_hfb_act=f_hfb_act, Q_she=Q_she)
    if geom == 'thin':
        P = 1.0
    elif geom == 'uniform':
        tau = 3.0 * kappa_35_10 * (M_msun * M_sun_g) / (4.0 * math.pi * (v_c * c_cgs * t_d * day_s)**2)
        P = escape_prob_uniform(tau)
    elif geom == 'coreshell':
        P = escape_prob_coreshell(t_d * day_s, M_msun * M_sun_g, v_c * c_cgs, 0.10, 1000.0, kappa_35_10)
    else:
        raise ValueError(geom)
    if M_wind > 0.0:
        tau_w = 3.0 * kappa_wind_MeV * (M_wind * M_sun_g) / (4.0 * math.pi * (v_wind * c_cgs * t_d * day_s)**2)
        P *= math.exp(-tau_w)
    return (M_msun * M_sun_g) * R_g * Y * P / (4.0 * math.pi * (D_kpc * kpc_cm)**2)

def R_gamma_bol(model, t_d, M_msun, v_c, geom='coreshell', f_hfb_act=0.75, Y=Y_GEF_gt35):
    R_g = fission_rate_per_g(model, t_d, f_hfb_act=f_hfb_act)
    if geom == 'coreshell':
        P = escape_prob_coreshell(t_d * day_s, M_msun * M_sun_g, v_c * c_cgs, 0.10, 1000.0, kappa_35_10)
    elif geom == 'uniform':
        tau = 3.0 * kappa_35_10 * (M_msun * M_sun_g) / (4.0 * math.pi * (v_c * c_cgs * t_d * day_s)**2)
        P = escape_prob_uniform(tau)
    else:
        P = 1.0
    L_gam_g = R_g * Y * (E_mean_gt35 * MeV_to_erg) * P
    bol_mod = 'HFB_lt104' if model == 'HFB_act' else ('HFB_all' if model == 'HFB_she' else model)
    return L_gam_g / q_eff_bol(bol_mod, t_d, M_msun, v_c, f_hfb_act=f_hfb_act)

print("\n========================================================================")
print("4A. MASS- AND DISTANCE-INDEPENDENT TEMPORAL SHAPE RATIOS & SLOPES")
print("========================================================================")
# Check strict M,D independence in optically thin limit & robustness across 100x mass span & wind
for glabel, kw in [
    ("Optically thin (exact M,D-independent)",       dict(geom='thin')),
    ("Core-shell 0.01 M_sun, 0.3c (Case A)",         dict(geom='coreshell', M_msun=0.01, v_c=0.3)),
    ("Core-shell 0.00051 M_sun, 0.3c (low-mass)",    dict(geom='coreshell', M_msun=0.00051, v_c=0.3)),
    ("Core-shell 0.05 M_sun, 0.3c (heavy ejecta)",   dict(geom='coreshell', M_msun=0.05, v_c=0.3)),
    ("Uniform 0.005 M_sun, 0.1c (Holmbeck Fig 3)",   dict(geom='uniform',   M_msun=0.005, v_c=0.1)),
    ("Case A + wind screen (0.03 M_sun, 0.08c)",     dict(geom='coreshell', M_msun=0.01, v_c=0.3, M_wind=0.03, v_wind=0.08)),
]:
    print(f"  [{glabel}]")
    for mlabel, mod, fa in [
        ("Full HFB (f_act=1.00)", 'HFB_all',  1.00),
        ("Full HFB (f_act=0.75)", 'HFB_all',  0.75),
        ("Full HFB (f_act=0.50)", 'HFB_all',  0.50),
        ("HFB Z>=104 only",       'HFB_she',  0.00),
        ("HFB act Z<104 (f=1)",   'HFB_act',  1.00),
        ("Full FRDM (Z=all)",     'FRDM_all', 1.00),
    ]:
        f3, f5, f7, f15, f30 = [flux_gt35(mod, t, f_hfb_act=fa, **kw) for t in [3, 5, 7, 15, 30]]
        a5_30 = math.log(f30 / f5) / math.log(30.0 / 5.0)
        a7_30 = math.log(f30 / f7) / math.log(30.0 / 7.0)
        a3_15 = math.log(f15 / f3) / math.log(15.0 / 3.0)
        print(f"    {mlabel:22s}: F5/F30={f5/f30:6.2f} (a5-30={a5_30:+5.2f}) | F7/F30={f7/f30:5.2f} (a7-30={a7_30:+5.2f}) | F3/F15={f3/f15:5.2f} (a3-15={a3_15:+5.2f})")

# Key assertions on mass- & distance-independent temporal separation
F5_30_hfb_thin_100 = flux_gt35('HFB_all', 5, geom='thin', f_hfb_act=1.00) / flux_gt35('HFB_all', 30, geom='thin', f_hfb_act=1.00)
F5_30_hfb_thin_75  = flux_gt35('HFB_all', 5, geom='thin', f_hfb_act=0.75) / flux_gt35('HFB_all', 30, geom='thin', f_hfb_act=0.75)
F5_30_hfb_thin_50  = flux_gt35('HFB_all', 5, geom='thin', f_hfb_act=0.50) / flux_gt35('HFB_all', 30, geom='thin', f_hfb_act=0.50)
F5_30_hfb_act_thin = flux_gt35('HFB_act', 5, geom='thin', f_hfb_act=1.00) / flux_gt35('HFB_act', 30, geom='thin', f_hfb_act=1.00)
F5_30_frdm_thin    = flux_gt35('FRDM_all', 5, geom='thin') / flux_gt35('FRDM_all', 30, geom='thin')
assert F5_30_hfb_thin_100 / F5_30_frdm_thin > 6.5
assert F5_30_hfb_thin_100 / F5_30_hfb_act_thin > 4.5
print(f"  Thin F5/F30 separation: Full HFB (f=0.50..1.00) / Full FRDM = {F5_30_hfb_thin_100/F5_30_frdm_thin:.2f}..{F5_30_hfb_thin_50/F5_30_frdm_thin:.2f}x (fiducial {F5_30_hfb_thin_75/F5_30_frdm_thin:.2f}x)")
print(f"  Thin F5/F30 separation: Full HFB (f=0.50..1.00) / HFB Z<104 = {F5_30_hfb_thin_100/F5_30_hfb_act_thin:.2f}..{F5_30_hfb_thin_50/F5_30_hfb_act_thin:.2f}x (fiducial {F5_30_hfb_thin_75/F5_30_hfb_act_thin:.2f}x)")

print("\n========================================================================")
print("4B. DISTANCE-INDEPENDENT R_{gamma/bol} & CONDITIONAL RAW FLUX CONTRASTS")
print("========================================================================")
print("  [HFB Z>=104 share of HFB Z>=90 heating & fission rate, and HFB vs FRDM]")
for td in [1, 3, 5, 7, 10, 15, 30, 100, 300]:
    q_she = q_fig2('HFB_all', td) - q_fig2('HFB_lt104', td)
    q_act = q_fig2('HFB_lt104', td) - q_fig2('HFB_lt90', td)
    q_frdm_act = q_fig2('FRDM_lt104', td) - q_fig2('FRDM_lt90', td)
    r_she = fission_rate_per_g('HFB_she', td)
    r_h100 = fission_rate_per_g('HFB_all', td, 1.00)
    r_h75  = fission_rate_per_g('HFB_all', td, 0.75)
    print(f"    t={td:3d} d: q_SHE={q_she:.3e}, q_HFBact={q_act:.3e} (HFBact/FRDMact={q_act/q_frdm_act:5.2f}x) | SHE fis share (f=1.0/0.75)={100*r_she/r_h100:5.1f}%/{100*r_she/r_h75:5.1f}%")

# Assert HFB actinide dominance at late times (t >= 30 d)
assert (q_fig2('HFB_lt104', 30.0) - q_fig2('HFB_lt90', 30.0)) > 6.0 * (q_fig2('HFB_all', 30.0) - q_fig2('HFB_lt104', 30.0))

print("\n  [Distance-independent R_{gamma/bol}(t): Case A (0.01 M_sun, 0.3c) & Case B (bol-matched, 0.1c)]")
for td in [1, 3, 5, 7, 10, 15, 30, 100]:
    rA_h100 = R_gamma_bol('HFB_all',  td, 0.01, 0.3, 'coreshell', 1.00)
    rA_h75  = R_gamma_bol('HFB_all',  td, 0.01, 0.3, 'coreshell', 0.75)
    rA_act  = R_gamma_bol('HFB_act',  td, 0.01, 0.3, 'coreshell', 1.00)
    rA_frdm = R_gamma_bol('FRDM_all', td, 0.01, 0.3, 'coreshell', 1.00)
    rB_h100 = R_gamma_bol('HFB_all',  td, 0.00051, 0.1, 'uniform', 1.00)
    rB_h75  = R_gamma_bol('HFB_all',  td, 0.00051, 0.1, 'uniform', 0.75)
    rB_act  = R_gamma_bol('HFB_act',  td, 0.00163, 0.1, 'uniform', 1.00)
    rB_frdm = R_gamma_bol('FRDM_all', td, 0.00500, 0.1, 'uniform', 1.00)
    print(f"    t={td:3d} d: CaseA HFB(0.75/1.0)={rA_h75:.2e}/{rA_h100:.2e} HFBact={rA_act:.2e} FRDM={rA_frdm:.2e} | CaseB HFB(0.75/1.0)={rB_h75:.2e}/{rB_h100:.2e} HFBact={rB_act:.2e} FRDM={rB_frdm:.2e} ({rB_h75/rB_frdm:.1f}-{rB_h100/rB_frdm:.1f}x)")

# Assert R_{gamma/bol} rises (does NOT fall) from 1 d -> 10 d -> 30 d when HFB actinides are included!
assert R_gamma_bol('HFB_all', 30.0, 0.01, 0.3, 'coreshell', 0.75) > R_gamma_bol('HFB_all', 10.0, 0.01, 0.3, 'coreshell', 0.75) > R_gamma_bol('HFB_all', 1.0, 0.01, 0.3, 'coreshell', 0.75)

print("\n  [CONDITIONAL (mass- & distance-dependent!) raw flux F_{>3.5}(t) at 10 kpc]")
for td in [1, 3, 5, 7, 10, 15, 30, 100]:
    fA_h75  = flux_gt35('HFB_all',  td, 0.01, 0.3, 10.0, 'coreshell', 0.75)
    fA_h100 = flux_gt35('HFB_all',  td, 0.01, 0.3, 10.0, 'coreshell', 1.00)
    fA_frdm = flux_gt35('FRDM_all', td, 0.01, 0.3, 10.0, 'coreshell', 1.00)
    fB_h75  = flux_gt35('HFB_all',  td, 0.00051, 0.1, 10.0, 'uniform', 0.75)
    fB_h100 = flux_gt35('HFB_all',  td, 0.00051, 0.1, 10.0, 'uniform', 1.00)
    fB_frdm = flux_gt35('FRDM_all', td, 0.00500, 0.1, 10.0, 'uniform', 1.00)
    print(f"    t={td:3d} d: CaseA HFB(0.75-1.0)/FRDM={fA_h75/fA_frdm:5.2f}-{fA_h100/fA_frdm:5.2f}x (F_HFB75={fA_h75:.3e}) | CaseB HFB(0.75-1.0)/FRDM={fB_h75/fB_frdm:5.2f}-{fB_h100/fB_frdm:5.2f}x")

print("\n  [Two-component wind obscuration check (M_dyn=0.01, v_dyn=0.3c; M_wind=0.03, v_wind=0.08c)]")
for td in [1, 3, 5, 10, 30]:
    Pb, Po, Pe = escape_prob_twocomp(td * day_s, 0.01 * M_sun_g, 0.3 * c_cgs, 0.03 * M_sun_g, 0.08 * c_cgs)
    print(f"    t={td:2d} d: P_bare={Pb:.4f}, P_outer_tidal={Po:.4f}, P_enshrouded={Pe:.4f}")

# =============================================================================
# 7. MODULE 5: COSI / AMEGO / AMEGO-X 3-SIGMA HORIZONS & GWTC-3 BNS RATES
# =============================================================================
# Verified from Tomsick+23 (2308.12362, Fig. 2b), McEnery+19 (1907.07558), Caputo+22 (2208.04990, Fig. 13)
F_ref_COSI   = (2.0e-10 / MeV_to_erg) * (1.0 / 3.5 - 1.0 / 5.0)
F_ref_AMEGO  = 9.0e-6 * (1.0 / 3.5 - 1.0 / 10.0)
F_ref_AMEGOX = (1.7e-11 / MeV_to_erg) * (1.0 / 3.5 - 1.0 / 10.0)
assert 1.5e-6 < F_ref_AMEGO < 2.5e-6

missions = [
    ("COSI (3.5-5 MeV)",     F_ref_COSI,   0.25 * 2.0 * yr_s, 0.25, frac_35_50),
    ("AMEGO (3.5-10 MeV)",   F_ref_AMEGO,  0.20 * 5.0 * yr_s, 0.20, 1.0),
    ("AMEGO-X (3.5-10 MeV)", F_ref_AMEGOX, 0.20 * 3.0 * yr_s, 0.20, 1.0),
]

def avg_flux_10kpc(model, t1, t2, M_msun, v_c, geom='coreshell', f_hfb_act=0.75, Y=Y_GEF_gt35):
    ts = np.geomspace(t1, t2, 160)
    fs = np.array([flux_gt35(model, float(td), M_msun, v_c, 10.0, geom, f_hfb_act, Y=Y) for td in ts])
    return float(np.trapezoid(fs, ts) / (t2 - t1))

R_BNS_lo, R_BNS_hi = 10.0, 1700.0  # Gpc^-3 yr^-1 (GWTC-3, Abbott+23, PRX 13, 011048, Table II)
FRAG_BETA_MULT = 1.487             # Wang+20 Fig. 4 total/prompt ratio across 3-100 d

print("\n========================================================================")
print("5. TRANSIENT 3-SIGMA DETECTION HORIZONS & GWTC-3 VOLUMETRIC BNS RATES")
print("========================================================================")
horizon_table = {}
for label, mod, t1, t2, M, v, g, fa in [
    ("Full HFB Z=all (f=1.00, 0.01 M_sun, 0.3c, [1-10d])",   'HFB_all',  1.0,  10.0, 0.01,    0.3, 'coreshell', 1.00),
    ("Full HFB Z=all (f=0.75, 0.01 M_sun, 0.3c, [1-10d])",   'HFB_all',  1.0,  10.0, 0.01,    0.3, 'coreshell', 0.75),
    ("Full HFB Z=all (f=0.50, 0.01 M_sun, 0.3c, [1-10d])",   'HFB_all',  1.0,  10.0, 0.01,    0.3, 'coreshell', 0.50),
    ("HFB Z>=104 only (0.01 M_sun, 0.3c, [1-10d])",          'HFB_she',  1.0,  10.0, 0.01,    0.3, 'coreshell', 0.00),
    ("HFB act Z<104 (f=1.00, 0.01 M_sun, 0.3c, [5-100d])",   'HFB_act',  5.0, 100.0, 0.01,    0.3, 'coreshell', 1.00),
    ("Full FRDM Z=all (0.01 M_sun, 0.3c, [5-100d])",         'FRDM_all', 5.0, 100.0, 0.01,    0.3, 'coreshell', 1.00),
    ("Full HFB Case B (f=0.75, 0.00051 M_sun, 0.1c, [1-10d])",'HFB_all', 1.0,  10.0, 0.00051, 0.1, 'uniform',   0.75),
    ("Full FRDM Case B (0.005 M_sun, 0.1c, [5-100d])",       'FRDM_all', 5.0, 100.0, 0.00500, 0.1, 'uniform',   1.00),
]:
    F_gef = avg_flux_10kpc(mod, t1, t2, M, v, g, fa, Y_GEF_gt35)
    F_exp = avg_flux_10kpc(mod, t1, t2, M, v, g, fa, Y_EXP_gt35)
    dt_s = (t2 - t1) * day_s
    print(f"  [{label}] <F_gef(10kpc)> = {F_gef:.3e} ph cm^-2 s^-1")
    for mname, F_ref, T_ref, f_duty, bfrac in missions:
        F_lim_ToO = F_ref * math.sqrt(T_ref / dt_s)
        F_lim_surv = F_ref * math.sqrt(T_ref / (f_duty * dt_s))
        D_ToO = 10.0 * math.sqrt((F_gef * bfrac) / F_lim_ToO)
        D_ToO_tot = D_ToO * math.sqrt(FRAG_BETA_MULT)
        D_exp = 10.0 * math.sqrt((F_exp * bfrac) / F_lim_ToO)
        D_surv = 10.0 * math.sqrt((F_gef * bfrac) / F_lim_surv)
        V_gpc3 = (4.0 / 3.0) * math.pi * ((D_ToO * 1e-6) ** 3)
        horizon_table[(label, mname)] = (D_ToO, D_ToO_tot, D_exp, D_surv, V_gpc3 * R_BNS_lo, V_gpc3 * R_BNS_hi)
        print(f"    {mname:21s}: D_ToO(GEF)={D_ToO:5.1f} kpc (+fragB:{D_ToO_tot:5.1f}, Exp:{D_exp:5.1f}) | D_surv={D_surv:5.1f} kpc | rate={V_gpc3*R_BNS_lo:.2e}..{V_gpc3*R_BNS_hi:.2e} yr^-1")

D_amx_fid = horizon_table[("Full HFB Z=all (f=0.75, 0.01 M_sun, 0.3c, [1-10d])", "AMEGO-X (3.5-10 MeV)")][0]
D_amx_hi  = horizon_table[("Full HFB Z=all (f=1.00, 0.01 M_sun, 0.3c, [1-10d])", "AMEGO-X (3.5-10 MeV)")][0]
assert 235.0 < D_amx_fid < 250.0 and 245.0 < D_amx_hi < 256.0

# Exact volumetric BNS rates at key distances (fixing Reviewer Request 3!)
V_10Mpc = (4.0 / 3.0) * math.pi * (0.01 ** 3)
V_40Mpc = (4.0 / 3.0) * math.pi * (0.04 ** 3)
rate_10Mpc_yr = (V_10Mpc * R_BNS_lo, V_10Mpc * R_BNS_hi)
rate_10Mpc_century = (rate_10Mpc_yr[0] * 100.0, rate_10Mpc_yr[1] * 100.0)
rate_40Mpc_century = (V_40Mpc * R_BNS_lo * 100.0, V_40Mpc * R_BNS_hi * 100.0)
assert abs(rate_10Mpc_century[0] - 0.0041888) < 1e-5
assert abs(rate_10Mpc_century[1] - 0.71209) < 1e-4

gain_10Mpc_fid = (10000.0 / D_amx_fid) ** 2
gain_10Mpc_hi  = (10000.0 / D_amx_hi) ** 2
gain_40Mpc_fid = (40000.0 / D_amx_fid) ** 2
gain_40Mpc_hi  = (40000.0 / D_amx_hi) ** 2
print(f"\n  Exact 10 Mpc sphere: V = {V_10Mpc:.5e} Gpc^3 -> {rate_10Mpc_yr[0]:.3e}..{rate_10Mpc_yr[1]:.3e} yr^-1 = {rate_10Mpc_century[0]:.5f}..{rate_10Mpc_century[1]:.3f} events/century")
print(f"  Exact 40 Mpc sphere: V = {V_40Mpc:.5e} Gpc^3 -> {V_40Mpc*R_BNS_lo:.3e}..{V_40Mpc*R_BNS_hi:.3e} yr^-1 = {rate_40Mpc_century[0]:.3f}..{rate_40Mpc_century[1]:.2f} events/century")
print(f"  Flux-sensitivity gain beyond AMEGO-X ({D_amx_fid:.1f}-{D_amx_hi:.1f} kpc): 10 Mpc = {gain_10Mpc_hi:.0f}-{gain_10Mpc_fid:.0f}x; 40 Mpc = {gain_40Mpc_hi:.0f}-{gain_40Mpc_fid:.0f}x")

# =============================================================================
# 8. MODULE 6: NUCLEAR PHYSICS, GIULIANI+18 (2.31 MeV) & ROEDERER+23 AUDIT
# =============================================================================
a_pet, b_pet = 8.08, -24.05  # Petermann+12 (arXiv:1207.3432, Eq. 1)
Bf_1s   = (math.log10(1.0) - b_pet) / a_pet
Bf_1d   = (math.log10(day_s) - b_pet) / a_pet
Bf_100d = (math.log10(100.0 * day_s) - b_pet) / a_pet
Bf_1Gyr = (math.log10(1e9 * yr_s) - b_pet) / a_pet

# Giuliani et al. (2018, PRC 97, 034323, arXiv:1704.00554, Sec. III.B, 3,640 nuclei)
rms_BCPM_FRLDM = 2.31  # MeV (CORRECTED from 2.03 MeV per Reviewer Request 2!)
rms_BCPM_HFB14 = 1.03  # MeV
rms_BCPM_TF    = 2.55  # MeV
rms_HFB14_FRLDM_lo = abs(rms_BCPM_FRLDM - rms_BCPM_HFB14)  # exact L^2 triangle lower bound = 1.28 MeV
rms_HFB14_FRLDM_hi = rms_BCPM_FRLDM + rms_BCPM_HFB14       # exact L^2 triangle upper bound = 3.34 MeV

dlogt_BCPM_FRLDM = a_pet * rms_BCPM_FRLDM
dlogt_BCPM_HFB14 = a_pet * rms_BCPM_HFB14
dlogt_tri_lo     = a_pet * rms_HFB14_FRLDM_lo
dlogt_tri_hi     = a_pet * rms_HFB14_FRLDM_hi

assert abs(dlogt_BCPM_FRLDM - 18.6648) < 1e-4
assert abs(10.0**dlogt_BCPM_FRLDM / 4.6217e18 - 1.0) < 1e-3
assert abs(rms_HFB14_FRLDM_lo - 1.28) < 1e-9 and abs(rms_HFB14_FRLDM_hi - 3.34) < 1e-9

# NUBASE2020 audit
n_nubase_sf = len(NUBASE2020_AUDIT)
n_exp_confounders = sum(1 for row in NUBASE2020_AUDIT if row[6])
assert n_nubase_sf == 9 and n_exp_confounders == 0

# Roederer+23 (arXiv:2312.06844) A_fis > 260 mass-balance degeneracy
# Ru-Ag: 44 <= Z <= 47 (A = 99-110), Gd-Pt: 64 <= Z <= 78 (A > 150) -> A_fis > 260.
# Post-freeze-out Z=104 (Rf) in Holmbeck+23b has A=267-275 (Z/A = 0.3782-0.3895), strictly inside A>260!
A_rf_min_obs = min(rf_fis_HFB + rf_fis_FRDM)
A_rf_max_dom = 275
assert 260 < A_rf_min_obs == 267 < 278

print("\n========================================================================")
print("6. NUCLEAR BARRIERS (GIULIANI+18), NUBASE2020 & ROEDERER+23 AUDIT")
print("========================================================================")
print(f"  NUBASE2020 Z>=104: {NUBASE2020_Z104_STATS['GS_total']} GS ({NUBASE2020_Z104_STATS['GS_measured_T12']} meas. T1/2), max Z={NUBASE2020_Z104_STATS['max_Z']}, max N={NUBASE2020_Z104_STATS['max_N_measured']}")
print(f"  NUBASE2020 90<=Z<=103 (0.05-2000 d, b_sf>=1e-3): {n_nubase_sf} nuclides, {n_exp_confounders} confirmed r-process 1-15 d SF confounders")
print(f"  Petermann+12 critical Bf: 1 s={Bf_1s:.2f}, 1 d={Bf_1d:.2f}, 100 d={Bf_100d:.2f}, 1 Gyr={Bf_1Gyr:.2f} MeV")
print(f"  Giuliani+18 BCPM-FRLDM RMS = {rms_BCPM_FRLDM:.2f} MeV -> Delta log10(t_sf) = {dlogt_BCPM_FRLDM:.2f} decades (factor {10**dlogt_BCPM_FRLDM:.2e})")
print(f"  Giuliani+18 BCPM-HFB14 RMS = {rms_BCPM_HFB14:.2f} MeV -> Delta log10(t_sf) = {dlogt_BCPM_HFB14:.2f} decades (factor {10**dlogt_BCPM_HFB14:.2e})")
print(f"  Exact L^2 triangle bound HFB14-FRLDM RMS in [{rms_HFB14_FRLDM_lo:.2f}, {rms_HFB14_FRLDM_hi:.2f}] MeV -> [{dlogt_tri_lo:.2f}, {dlogt_tri_hi:.2f}] decades")
print(f"  Roederer+23 A_fis>260 overlaps BOTH Z=91-103 actinides AND post-freeze-out Z=104 Rf (A={A_rf_min_obs}-{A_rf_max_dom}, Z/A={104/A_rf_max_dom:.4f}-{104/A_rf_min_obs:.4f})")

# =============================================================================
# 9. MODULE 7: KILONOVA OPTICAL/NIR SPECTROSCOPY BOUND (DOMOTO+24/25)
# =============================================================================
X_lan_domoto_light = 5.8e-4
X_lan_washout = 3.0 * X_lan_domoto_light  # 1.74e-3
X_lan_dyn = 0.10
X_SHE_HFB_1d = sum(xh for _, xh, _, _, _, _, _ in HOLMBECK23B_APP_A[1.0] if xh is not None)
X_SHE_FRDM_1d = sum(xf for _, _, _, _, xf, _, _ in HOLMBECK23B_APP_A[1.0] if xf is not None)
f_dyn_max = X_lan_washout / X_lan_dyn
X_SHE_diluted_max = f_dyn_max * X_SHE_HFB_1d
assert abs(X_lan_washout - 1.74e-3) < 1e-6
assert abs(f_dyn_max - 0.0174) < 1e-5
assert 3.0e-4 < X_SHE_diluted_max < 3.6e-4

print("\n========================================================================")
print("7. KILONOVA OPTICAL/NIR SPECTROSCOPY BOUND (DOMOTO+24/25)")
print("========================================================================")
print(f"  1-day Z>=104 mass fraction: X_SHE(HFB) = {X_SHE_HFB_1d:.4f}, X_SHE(FRDM) = {X_SHE_FRDM_1d:.2e}")
print(f"  Domoto+24 washout X_lan <= {X_lan_washout:.4e} -> f_dyn <= {f_dyn_max:.4f} -> X_SHE_diluted <= {X_SHE_diluted_max:.2e}")

elapsed = time.perf_counter() - t_start
print("\n========================================================================")
print(f"ALL VERIFICATION ASSERTIONS PASSED IN {elapsed:.2f} s")
print("========================================================================")
