#!/usr/bin/env python3
"""
Self-contained offline verification script for PC-006051:
  "Origin and possible connection of the radio synchrotron brightness
   and anisotropy excesses"

Dependencies: Python 3 standard library + numpy + scipy ONLY.
No network calls. No external file I/O. Runs in <15 seconds from any directory.
"""

import math
import time
import numpy as np
from scipy import integrate, optimize, special, stats

T0_WALL = time.time()

# ==============================================================================
# PHYSICAL CONSTANTS & UNIT CONVERSIONS
# ==============================================================================
C_LIGHT = 2.99792458e8        # m s^-1
K_B = 1.380649e-23            # J K^-1
H_PLANCK = 6.62607015e-34     # J s
JY = 1e-26                    # W m^-2 Hz^-1
ARCSEC_TO_RAD = math.pi / (180.0 * 3600.0)
ARCMIN_TO_RAD = math.pi / (180.0 * 60.0)
DEG_TO_RAD = math.pi / 180.0
T_CMB = 2.725                 # K (COBE/FIRAS, Fixsen+2011)


def jy_sr_to_K(nu_MHz):
    """Rayleigh-Jeans conversion from Jy sr^-1 to brightness temperature K."""
    nu = nu_MHz * 1e6
    return JY * (C_LIGHT ** 2) / (2.0 * K_B * (nu ** 2))


def K_to_jy_sr(nu_MHz):
    return 1.0 / jy_sr_to_K(nu_MHz)


def jy2_to_K2(nu_MHz):
    return jy_sr_to_K(nu_MHz) ** 2


def jy_beam_to_K(nu_MHz, fwhm_x_arcsec, fwhm_y_arcsec):
    """Rayleigh-Jeans C_T [K / (Jy/beam)] for an elliptical Gaussian beam."""
    omega_b = (
        (math.pi / (4.0 * math.log(2.0)))
        * (fwhm_x_arcsec * ARCSEC_TO_RAD)
        * (fwhm_y_arcsec * ARCSEC_TO_RAD)
    )
    return jy_sr_to_K(nu_MHz) / omega_b


# ==============================================================================
# EMBEDDED PUBLISHED DATA TABLES & VECTOR-EXTRACTED CURVES
# ==============================================================================

# 1. Cowie et al. (2023, MNRAS 523, 5034; arXiv:2306.00829) gnuplot vector EPS
#    curves: (ell, (Delta T)_ell^2 [K^2]) extracted to <=0.001 dex accuracy.
C23_F9_MOSAIC = np.array([
    (474.16, 58.0957), (508.33, 58.9041), (544.27, 71.8083), (583.48, 72.4729),
    (625.52, 66.0940), (670.59, 64.5891), (718.01, 91.2450), (769.73, 111.7476),
    (825.19, 95.5467), (884.64, 134.3585), (947.20, 192.4496), (1015.44, 130.0949),
    (1088.60, 157.8659), (1165.58, 190.6846), (1249.55, 226.1207), (1339.57, 208.1270),
    (1436.08, 257.2522), (1537.64, 336.0452), (1648.42, 375.3304), (1767.18, 317.9726),
    (1894.49, 447.1354), (2028.46, 411.5542), (2174.60, 537.6080), (2331.27, 584.0873),
    (2499.23, 699.0428), (2675.96, 661.4481), (2868.75, 925.8581), (3075.43, 1087.8469),
    (3297.00, 1092.8699), (3530.14, 1594.4949), (3784.47, 1890.8096),
    (4057.13, 1961.7928), (4344.02, 2211.4161),
])

C23_F9_FRANZEN_FULL = np.array([
    (474.16, 5.3678), (508.33, 8.6670), (544.95, 12.8803), (584.21, 8.7876),
    (625.52, 9.9515), (670.59, 13.2413), (718.90, 28.0568), (770.69, 29.1101),
    (825.19, 18.7923), (884.64, 15.4865), (948.38, 17.0595), (1015.44, 16.8254),
    (1088.60, 23.2280), (1167.03, 28.1864), (1251.10, 22.8039), (1339.57, 21.6771),
    (1436.08, 26.1835), (1539.55, 36.9895), (1650.47, 37.5042), (1767.18, 23.3352),
    (1894.49, 33.2708), (2030.98, 49.6731), (2177.30, 44.6792), (2331.27, 54.9713),
    (2499.23, 62.5395), (2679.29, 56.7728), (2872.32, 97.3236), (3075.43, 84.7614),
    (3297.00, 96.8763), (3534.53, 124.2378), (3784.47, 150.0656),
    (4057.13, 162.2902), (4349.42, 174.7041),
])

C23_F9_FRANZEN_5MJY = np.array([
    (567.05, 0.9990), (583.48, 1.2811), (622.42, 0.9990), (677.28, 0.9990),
    (718.01, 1.2234), (769.73, 1.4710), (825.19, 1.5762), (884.64, 1.3050),
    (947.20, 2.2268), (1015.44, 2.2786), (1088.60, 2.5101), (1165.58, 2.8689),
    (1249.55, 3.2940), (1339.57, 4.4032), (1436.08, 5.1262), (1537.64, 5.9678),
    (1648.42, 6.2780), (1767.18, 7.2084), (1894.49, 8.1632), (2028.46, 8.6272),
    (2174.60, 11.4791), (2331.27, 12.7035), (2499.23, 15.5580), (2675.96, 17.1383),
    (2868.75, 17.4570), (3075.43, 21.0861), (3297.00, 23.7692), (3530.14, 26.9174),
    (3784.47, 32.2150), (4057.13, 38.7333), (4344.02, 40.5594),
])

# Offringa et al. (2022) 140 MHz Field A & Franzen full sim from Cowie+2023 Fig. 14
C23_F14_O22_FIELDA = np.array([
    (451.67, 5.0953), (484.32, 4.3117), (519.33, 1.6014), (556.87, 1.7560),
    (597.12, 2.0632), (641.10, 3.8427), (687.44, 2.0046), (737.14, 3.7122),
    (790.42, 3.3467), (847.56, 3.9096), (908.83, 6.4152), (974.53, 6.0912),
    (1044.97, 6.1973), (1120.51, 4.4890), (1201.51, 7.9385), (1288.37, 11.6090),
    (1381.50, 10.5264), (1481.37, 9.2739), (1590.47, 14.7853), (1705.44, 12.8769),
    (1828.72, 15.7522), (1960.92, 22.2531), (2102.67, 22.2531), (2254.66, 25.5512),
    (2417.65, 21.4974), (2592.41, 31.9849), (2779.81, 46.7737), (2980.76, 47.8635),
    (3196.23, 47.5887), (3427.28, 50.7006), (3679.70, 60.2613),
    (3945.70, 77.6383), (4230.92, 85.1314),
])

C23_F14_FRANZEN_FULL = np.array([
    (474.58, 3.7336), (508.24, 2.7675), (544.98, 4.4890), (583.64, 4.7551),
    (625.83, 3.5044), (671.07, 6.7954), (718.66, 3.9549), (770.62, 5.3664),
    (825.27, 2.4950), (884.93, 1.6963), (947.70, 1.7061), (1016.20, 1.1467),
    (1089.66, 1.0045), (1166.95, 1.2217), (1251.31, 2.1235), (1340.06, 1.6387),
    (1436.93, 1.5381), (1538.85, 1.9703), (1650.09, 1.5922), (1769.37, 2.0279),
    (1894.87, 2.7358), (2031.84, 3.4444), (2175.96, 2.7201), (2333.25, 3.9549),
    (2498.75, 3.6696), (2679.37, 3.2330), (2873.06, 4.0471), (3076.84, 4.8659),
    (3299.26, 6.4152), (3533.27, 5.9183), (3788.68, 6.7564),
    (4057.40, 8.3128), (4350.71, 8.6547),
])

# Same-field threshold test (Cowie+2023 Fig. 13: Field A at 6 mJy vs 170 mJy)
C23_F13_A_6MJY = np.array([
    (901.28, 130.6956), (965.01, 145.3036), (1034.54, 78.3767), (1107.70, 78.0165),
    (1187.50, 112.2636), (1273.05, 134.3585), (1363.08, 134.3585), (1461.28, 241.1847),
    (1564.61, 316.5112), (1677.34, 299.4891), (1795.95, 264.4619), (1925.34, 345.4632),
    (2061.49, 312.1671), (2210.01, 413.4545), (2366.29, 540.0904), (2536.76, 625.8752),
    (2716.15, 673.7495), (2911.84, 930.1331), (3117.74, 1209.4366), (3342.36, 1154.9853),
    (3578.72, 1685.1211), (3836.54, 2054.2808), (4107.84, 1692.9019),
])

C23_F13_A_170MJY = np.array([
    (948.38, 5020.9878), (1015.44, 4043.5035), (1088.60, 3620.2771), (1167.03, 3537.8424),
    (1251.10, 3969.6769), (1339.57, 4929.3141), (1436.08, 5607.9633), (1539.55, 7258.4269),
    (1650.47, 7461.8499), (1767.18, 7813.6360), (1894.49, 9747.3191), (2030.98, 9308.4746),
    (2177.30, 11665.7104), (2331.27, 12909.9886), (2499.23, 13394.6446), (2679.29, 14026.1301),
    (2872.32, 15029.6153), (3075.43, 21232.3408), (3297.00, 18922.6173), (3534.53, 22335.9902),
    (3784.47, 23714.4949), (4057.13, 28512.8449),
])

C23_F13_F_170MJY = np.array([
    (948.38, 852.1822), (1015.44, 798.9564), (1088.60, 982.9991), (1167.03, 1113.1947),
    (1251.10, 1237.6175), (1339.57, 2201.2522), (1436.08, 1780.8983), (1539.55, 2447.2883),
    (1650.47, 2369.6296), (1767.18, 2436.0403), (1894.49, 3052.9321), (2030.98, 4137.7206),
    (2177.30, 5257.7004), (2331.27, 6234.7710), (2499.23, 5926.7031), (2679.29, 6868.0667),
    (2872.32, 8930.4330), (3075.43, 7461.8499), (3297.00, 11140.4959), (3534.53, 12385.6801),
    (3784.47, 12442.8689), (4057.13, 15593.8445),
])

# Individual NCP fields A-G from Cowie+2023 Fig. 4
C23_F4_FIELDS = {
    "A": C23_F13_A_6MJY,
    "B": np.array([
        (901.66, 279.4931), (965.70, 295.3786), (1034.28, 279.4931), (1107.73, 449.2000),
        (1187.82, 637.5150), (1272.18, 676.8604), (1362.52, 749.0551), (1461.04, 770.0480),
        (1564.80, 917.3670), (1675.93, 725.2857), (1797.11, 1097.9160), (1924.73, 1307.9600),
        (2061.42, 1357.0623), (2207.81, 1587.1664), (2367.45, 2026.0856), (2535.58, 2252.5432),
        (2715.65, 3653.7864), (2912.01, 4974.9398), (3118.81, 4861.6590), (3340.29, 4817.0723),
        (3581.82, 4332.7918), (3836.19, 4495.4499), (4108.62, 5607.9633),
    ]),
    "C": np.array([
        (901.66, 136.2282), (965.70, 134.3585), (1034.28, 150.7585), (1107.73, 160.8019),
        (1187.82, 173.9011), (1272.18, 215.9403), (1362.52, 366.7840), (1461.04, 382.3107),
        (1564.80, 319.4408), (1675.93, 361.7499), (1797.11, 453.3578), (1924.73, 525.3666),
        (2061.42, 432.9467), (2207.81, 400.3346), (2367.45, 459.6667), (2535.58, 492.5531),
        (2715.65, 780.7640), (2912.01, 956.2008), (3118.81, 1077.8702), (3340.29, 1278.1774),
        (3581.82, 1579.8716), (3836.19, 1587.1664), (4108.62, 1661.9928),
    ]),
    "D": np.array([
        (901.66, 102.3825), (965.70, 123.0984), (1034.28, 123.6668), (1107.73, 220.9719),
        (1187.82, 263.2464), (1272.18, 241.1847), (1362.52, 217.9391), (1461.04, 265.6830),
        (1564.80, 396.6631), (1675.93, 470.3774), (1797.11, 455.4511), (1924.73, 552.6749),
        (2061.42, 363.4202), (2207.81, 532.6776), (2367.45, 594.9499), (2535.58, 787.9907),
        (2715.65, 969.5074), (2912.01, 1243.3320), (3118.81, 1332.2849), (3340.29, 1565.3824),
        (3581.82, 2201.2522), (3836.19, 2447.2883), (4108.62, 2758.6873),
    ]),
    "E": np.array([
        (901.66, 118.0990), (965.70, 164.5487), (1034.28, 157.1404), (1107.73, 159.3271),
        (1187.82, 146.6485), (1272.18, 145.3036), (1362.52, 174.7041), (1461.04, 243.4171),
        (1564.80, 287.3261), (1675.93, 449.2000), (1797.11, 461.7892), (1924.73, 419.2082),
        (2061.42, 470.3774), (2207.81, 490.2893), (2367.45, 584.0873), (2535.58, 759.4790),
        (2715.65, 872.0387), (2912.01, 1010.5484), (3118.81, 1237.6175), (3340.29, 1278.1774),
        (3581.82, 1369.6233), (3836.19, 1631.6480), (4108.62, 1864.8581),
    ]),
    "F": np.array([
        (901.66, 48.7661), (965.70, 126.5483), (1034.28, 163.0396), (1107.73, 190.6846),
        (1187.82, 192.4496), (1272.18, 229.2674), (1362.52, 269.3802), (1461.04, 196.0287),
        (1564.80, 186.3427), (1675.93, 303.6568), (1797.11, 363.4202), (1924.73, 320.9158),
        (2061.42, 436.9540), (2207.81, 396.6631), (2367.45, 419.2082), (2535.58, 488.0359),
        (2715.65, 667.5704), (2912.01, 780.7640), (3118.81, 956.2008), (3340.29, 1181.8974),
        (3581.82, 1565.3824), (3836.19, 1839.2628), (4108.62, 1908.3109),
    ]),
    "G": np.array([
        (901.66, 162.2902), (965.70, 152.8564), (1034.28, 95.9879), (1107.73, 140.6927),
        (1187.82, 154.9836), (1272.18, 217.9391), (1362.52, 175.5107), (1461.04, 237.8744),
        (1564.80, 288.6528), (1675.93, 316.5112), (1797.11, 258.4400), (1924.73, 396.6631),
        (2061.42, 511.0442), (2207.81, 494.8274), (2367.45, 423.0884), (2535.58, 614.4479),
        (2715.65, 925.8581), (2912.01, 1192.8370), (3118.81, 1010.5484), (3340.29, 1154.9853),
        (3581.82, 1654.3541), (3836.19, 1899.5401), (4108.62, 2358.7386),
    ]),
}

# 2. Mandal et al. (2021, A&A 648, A5; arXiv:2011.08829) Table 1 (7th-order polyfit,
#    0.2 mJy - 10 Jy at 150 MHz, Euclidean Jy^1.5 sr^-1)
A_MANDAL = [1.655, -0.1150, 0.2272, 0.51788, -0.449661, 0.160265, -0.028541, 0.002041]

# 3. Fixsen et al. (2011, ApJ 734, 5; arXiv:0901.0555) Table 4
#    (nu_GHz, T_obs [K], sigma [K], is_antenna_temp)
FIXSEN_TAB4 = [
    (0.022, 21200.0, 5125.0, True),
    (0.045,  4355.0,  520.0, True),
    (0.408,    16.24,   3.4, True),
    (1.420,     3.213,  0.53, True),
    (3.20,      2.792,  0.010, False),
    (3.41,      2.771,  0.009, False),
    (7.97,      2.765,  0.014, False),
    (8.33,      2.741,  0.016, False),
    (9.72,      2.732,  0.006, False),
    (10.49,     2.732,  0.006, False),
    (29.5,      2.529,  0.155, False),
    (31.0,      2.573,  0.076, False),
    (90.0,      2.706,  0.019, False),
]

# 4. Dowell & Taylor (2018, ApJL 858, L9; arXiv:1804.08581) Table 2
DOWELL_TAB2 = [
    (0.022, 19212.0, 4095.0),
    (0.040,  5792.0,  963.0),
    (0.046,  4090.0,  691.0),
    (0.050,  3443.0,  526.0),
    (0.060,  2363.0,  365.0),
    (0.070,  1505.0,  208.0),
    (0.080,  1188.0,  112.0),
    (0.408,    15.20,   2.37),
    (1.419,     3.276,  0.167),
    (3.150,     2.788,  0.045),
    (3.410,     2.768,  0.045),
    (7.970,     2.764,  0.060),
    (8.330,     2.741,  0.062),
    (9.720,     2.731,  0.062),
    (10.490,    2.731,  0.065),
]

# 5. Fornengo et al. (2014, JCAP 04, 008; arXiv:1402.2218) Table 3 (GALPROP 4D CR halo)
#    (nu_GHz, T_E [K] above CMB, sig_model [K], sig_zero_level [K])
FORNENGO_TAB3 = [
    (0.022, 10400.0, 2400.0, 5000.0),
    (0.045,  2950.0,  340.0,  544.0),
    (0.408,    11.8,    1.1,    3.0),
    (0.820,    2.21,   0.39,    0.6),
    (1.420,   0.580,  0.025,    0.2),
    (2.326,   0.073,  0.013,   0.08),
]

# 6. Tompkins et al. (2023, MNRAS 521, 332; arXiv:2301.03699) Table 6B (mK -> K)
#    (nu_MHz, Total K, sigma_sym K, SFG K, AGN K, LowerLim K)
TOMPKINS_6B = [
    (150.0,  55.1,    0.60,     29.1,   25.8,   34.2),
    (325.0,   6.39,   0.125,     3.06,   3.36,   4.10),
    (610.0,   1.01,   0.010,     0.578,  0.427,  0.634),
    (1400.0,  0.128,  0.001,     0.0639, 0.0637, 0.0918),
    (3000.0,  0.0164, 0.00024,   0.00852,0.00785,0.0153),
    (5000.0,  0.00484,0.00011,   0.00214,0.00273,0.00271),
    (8400.0,  0.00120,0.000695,  0.00061,0.00057,0.000675),
]

# 7. Singal et al. (2015, ApJL 799, L10; arXiv:1501.00499) Table 1 (Absolute Contour)
SINGAL15_ABS = [
    ("NGC 0253",       1.47, 0.20),
    ("NGC 0891 (1420)",1.06, 0.23),
    ("NGC 0891 (1490)",1.16, 0.25),
    ("NGC 3628",       1.90, 0.22),
    ("NGC 4192",       0.88, 0.20),
    ("NGC 4216",       1.99, 0.23),
    ("NGC 4565",       2.59, 0.21),
    ("NGC 4631 (C87)", 0.69, 0.25),
    ("NGC 4631 (H88)", 0.30, 0.25),
    ("NGC 5907",       2.35, 0.21),
]


# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================
def interp_DT2(curve, ell_grid):
    return 10.0 ** np.interp(np.log10(ell_grid), np.log10(curve[:, 0]), np.log10(curve[:, 1]))


def med_Cl(curve, lmin=1000.0, lmax=4000.0):
    eg = np.geomspace(lmin, lmax, 400)
    dt2 = interp_DT2(curve, eg)
    return float(np.median(dt2 * 2.0 * math.pi / (eg * (eg + 1.0))))


def get_Cl_excess(obs_curve, sim_curve, ell_grid):
    dt2_exc = np.maximum(interp_DT2(obs_curve, ell_grid) - interp_DT2(sim_curve, ell_grid), 0.0)
    return dt2_exc * 2.0 * math.pi / (ell_grid * (ell_grid + 1.0))


def beam_avg_B2(ell, fwhm_x_as, fwhm_y_as):
    """Analytic azimuthal average <|B(ell)|^2>_phi for elliptical Gaussian beam."""
    sx = fwhm_x_as * ARCSEC_TO_RAD / math.sqrt(8.0 * math.log(2.0))
    sy = fwhm_y_as * ARCSEC_TO_RAD / math.sqrt(8.0 * math.log(2.0))
    a = 0.5 * (ell ** 2) * (sx ** 2 + sy ** 2)
    b = 0.5 * (ell ** 2) * abs(sx ** 2 - sy ** 2)
    return np.exp(-(a - b)) * special.ive(0, b)


def parseval_band_limited_K(obs_c, sim_c, nu_L, nu_obs, beta, fx, fy, lmin, lmax=4000.0):
    eg = np.geomspace(lmin, lmax, 2000)
    cl_e = get_Cl_excess(obs_c, sim_c, eg)
    integ = (eg / (2.0 * math.pi)) * cl_e * ((nu_obs / nu_L) ** (2.0 * beta)) * beam_avg_B2(eg, fx, fy)
    return math.sqrt(float(np.trapezoid(integ, eg)))


def parseval_filtered_full_K(C0_L, nu_L, nu_obs, beta, fx, fy, theta_s, lmin):
    fx_e, fy_e = math.hypot(fx, theta_s), math.hypot(fy, theta_s)
    sx_e = fx_e * ARCSEC_TO_RAD / math.sqrt(8.0 * math.log(2.0))
    sy_e = fy_e * ARCSEC_TO_RAD / math.sqrt(8.0 * math.log(2.0))
    lmax = max(50000.0, 15.0 / min(sx_e, sy_e))
    eg = np.geomspace(lmin, lmax, 3000)
    integ = (eg / (2.0 * math.pi)) * C0_L * ((nu_obs / nu_L) ** (2.0 * beta)) * beam_avg_B2(eg, fx_e, fy_e)
    return math.sqrt(float(np.trapezoid(integ, eg)))


def PD_ratio_68_to_rms(N_beam, phi_dex=0.0, M=65536, D_span=120.0):
    """
    Numerical FFT inversion of the Scheuer/Condon P(D) characteristic function
    with proper Fourier sign convention (conj(p(omega)) -> right-skewed P(D))
    and wide dynamic range [-D_span/2, +D_span/2] to avoid tail aliasing.
    Returns (sigma_68 / sigma_RMS, captured_variance, skewness).
    """
    if phi_dex <= 0.0:
        S_vals = np.array([math.sqrt(2.0 / N_beam)])
        N_vals = np.array([N_beam])
    else:
        x = np.linspace(-3.5 * phi_dex, 3.5 * phi_dex, 161)
        dx = x[1] - x[0]
        S_rel = 10.0 ** x
        w_S2 = np.exp(-4.0 * math.log(2.0) * (x / phi_dex) ** 2) * dx
        I_rel = np.sum(w_S2)
        C_rel = np.sum(w_S2 * S_rel)
        scale_n = N_beam / ((I_rel ** 2) / C_rel)
        N_vals = scale_n * (w_S2 / S_rel)
        var0 = 0.5 * np.sum(N_vals * (S_rel ** 2))
        S_vals = S_rel / math.sqrt(var0)

    dD = D_span / M
    D_grid = (np.arange(M) - M // 2) * dD
    omega = 2.0 * math.pi * np.fft.rfftfreq(M, d=dD)
    mu = float(np.sum(N_vals * S_vals))
    ln_p = -1j * omega * mu
    EULER_GAMMA = 0.5772156649015329
    for Nk, Sk in zip(N_vals, S_vals):
        a = omega * Sk
        pos = a > 1e-12
        si = np.zeros_like(a)
        ci_term = np.zeros_like(a)
        si_p, ci_p = special.sici(a[pos])
        si[pos] = si_p
        ci_term[pos] = ci_p - EULER_GAMMA - np.log(a[pos])
        ln_p += Nk * (ci_term + 1j * si)
    # P(D) = (1/2pi) int exp(-i omega D) p(omega) d omega -> pass conj(p) to irfft
    pdf = np.maximum(np.fft.fftshift(np.fft.irfft(np.conj(np.exp(ln_p)), n=M)) / dD, 0.0)
    norm = float(np.trapezoid(pdf, D_grid))
    mean = float(np.trapezoid(D_grid * pdf, D_grid)) / norm
    var = float(np.trapezoid(((D_grid - mean) ** 2) * pdf, D_grid)) / norm
    skew = float(np.trapezoid(((D_grid - mean) ** 3) * pdf, D_grid)) / (norm * (var ** 1.5))
    cdf = np.cumsum(pdf) * dD
    cdf /= cdf[-1]
    sig68 = 0.5 * (float(np.interp(0.84, cdf, D_grid)) - float(np.interp(0.16, cdf, D_grid)))
    return sig68, var, skew


def mandal_dNdS(S_Jy, nu_MHz, alpha=-0.7, faint_slope=-1.6):
    fac = (150.0 / nu_MHz) ** alpha
    S150 = S_Jy * fac
    S150_cl = np.clip(S150, 2e-4, 10.0)
    x = np.log10(S150_cl * 1000.0)
    eucl = 10.0 ** sum(a * (x ** i) for i, a in enumerate(A_MANDAL))
    n150 = eucl * (S150_cl ** (-2.5))
    n150 = np.where(S150 < 2e-4, n150 * (S150 / 2e-4) ** faint_slope, n150)
    n150 = np.where(S150 > 10.0, n150 * (S150 / 10.0) ** (-2.5), n150)
    return n150 * fac


def theta_med_arcsec(S_Jy, nu_MHz, model="mandal_fid", alpha=-0.7, k_scale=1.0):
    S14_mJy = S_Jy * 1000.0 * ((1400.0 / nu_MHz) ** alpha)
    if model == "windhorst90":
        return 2.0 * k_scale * (S14_mJy ** 0.3)
    k = np.where(
        S14_mJy < 4.5,
        3.5 - 1.5 * np.exp(-S14_mJy / 2.0),
        2.0 + 1.5 * np.exp(-S14_mJy / 200.0),
    )
    return k * k_scale * (S14_mJy ** 0.3)


def Cl_mandal_resbias(nu_MHz, S_thr_mJy, beam_as, ell_arr, size_model="mandal_fid", q=0.80,
                      S_max_Jy=10.0, alpha=-0.7, k_scale=1.0):
    S_thr = S_thr_mJy * 1e-3
    S = np.geomspace(1e-5, S_max_Jy, 400)
    dlnS = np.gradient(np.log(S))
    nS = mandal_dNdS(S, nu_MHz, alpha=alpha)
    tmed = theta_med_arcsec(S, nu_MHz, model=size_model, alpha=alpha, k_scale=k_scale)
    y = np.concatenate([np.geomspace(1e-6, 1.0, 120), np.linspace(1.01, 40.0, 200)])
    wt_y = np.exp(-y) * np.gradient(y)
    wt_y /= np.sum(wt_y)
    Theta_as = tmed[:, None] * ((y / math.log(2.0)) ** (1.0 / q))[None, :]
    Speak = S[:, None] / (1.0 + (Theta_as / beam_as) ** 2)
    faint_m = (S[:, None] < S_thr).astype(float)
    res_m = ((S[:, None] >= S_thr) & (Speak < S_thr)).astype(float)
    sig_rad2 = ((Theta_as * ARCSEC_TO_RAD) ** 2) / (8.0 * math.log(2.0))
    c2k = jy2_to_K2(nu_MHz)
    S_wt = (S ** 3 * nS * dlnS)[:, None] * wt_y[None, :]
    cf, cr = [], []
    for ell in ell_arr:
        ff = np.exp(-(ell ** 2) * sig_rad2)
        cf.append(np.sum(S_wt * faint_m * ff) * c2k)
        cr.append(np.sum(S_wt * res_m * ff) * c2k)
    cf, cr = np.array(cf), np.array(cr)
    return cf, cr, cf + cr


def Cl_mandal_mosaic_pb(nu_MHz, S_app_mJy, beam_as, ell_arr, A_flat, w_flat, wsum_flat,
                        size_model="mandal_fid", q=0.80, S_max_Jy=10.0, alpha=-0.7):
    """Spatially averaged 7-pointing PB-weighted mosaic residual variance <f_res^2>."""
    S_app = S_app_mJy * 1e-3
    S = np.geomspace(1e-5, S_max_Jy, 350)
    dlnS = np.gradient(np.log(S))
    nS = mandal_dNdS(S, nu_MHz, alpha=alpha)
    tmed = theta_med_arcsec(S, nu_MHz, model=size_model, alpha=alpha)
    y = np.concatenate([np.geomspace(1e-6, 1.0, 90), np.linspace(1.01, 40.0, 140)])
    wt_y = np.exp(-y) * np.gradient(y)
    wt_y /= np.sum(wt_y)
    Theta_as = tmed[:, None] * ((y / math.log(2.0)) ** (1.0 / q))[None, :]
    Speak = S[:, None] / (1.0 + (Theta_as / beam_as) ** 2)
    spk_grid = np.geomspace(1e-6, 10.0, 500)
    fres2_grid = np.empty_like(spk_grid)
    for idx, sp in enumerate(spk_grid):
        fres = np.sum(w_flat * (sp * A_flat < S_app), axis=0) / wsum_flat
        fres2_grid[idx] = float(np.mean(fres ** 2))
    fres2_mat = np.interp(Speak, spk_grid, fres2_grid)
    sig_rad2 = ((Theta_as * ARCSEC_TO_RAD) ** 2) / (8.0 * math.log(2.0))
    c2k = jy2_to_K2(nu_MHz)
    S_wt = (S ** 3 * nS * dlnS)[:, None] * wt_y[None, :] * fres2_mat
    return np.array([float(np.sum(S_wt * np.exp(-(ell ** 2) * sig_rad2)) * c2k) for ell in ell_arr])


# ==============================================================================
# PART 1: PARSEVAL, WINDOW-FUNCTION W_ell, CAUCHY-SCHWARZ & P(D) DECOUPLING
# ==============================================================================
print("=" * 78)
print("PART 1: MULTI-FREQUENCY PARSEVAL, W_ell & P(D) DECOUPLING")
print("=" * 78)

ct_v15 = jy_beam_to_K(1750.0, 150.0, 60.0)
ell_min_v15 = 2.0 * math.pi * 30.6 / (C_LIGHT / 1.75e9)
print(f"Vernstrom+2015 C_T = {ct_v15:.2f} K/(Jy/beam) [published: 44.54], ATCA EW352 ell_min = {ell_min_v15:.1f}")
assert abs(ct_v15 - 44.54) < 0.3 and abs(ell_min_v15 - 1122.3) < 1.0

# 1A. Empirical Gaussian source-size fit to Cowie+2023 f9.eps (ell in [1000, 4000])
m_f9 = (C23_F9_MOSAIC[:, 0] >= 1000.0) & (C23_F9_MOSAIC[:, 0] <= 4000.0)
ell_f = C23_F9_MOSAIC[m_f9, 0]
dt2_exc_f = np.maximum(C23_F9_MOSAIC[m_f9, 1] - interp_DT2(C23_F9_FRANZEN_FULL, ell_f), 1e-6)
cl_exc_f = dt2_exc_f * 2.0 * math.pi / (ell_f * (ell_f + 1.0))
slope_exc, int_exc = np.polyfit(np.log10(ell_f), np.log10(dt2_exc_f), 1)
sig_log_emp = float(np.std(np.log10(dt2_exc_f) - (slope_exc * np.log10(ell_f) + int_exc), ddof=2))
sig_cl = cl_exc_f * (sig_log_emp * math.log(10.0))

def chi2_theta_s(theta_as):
    sig_s = theta_as * ARCSEC_TO_RAD / math.sqrt(8.0 * math.log(2.0))
    W = np.exp(-((ell_f * sig_s) ** 2))
    w_inv = 1.0 / (sig_cl ** 2)
    C0_opt = float(np.sum(cl_exc_f * W * w_inv) / np.sum((W ** 2) * w_inv))
    return float(np.sum(((cl_exc_f - C0_opt * W) / sig_cl) ** 2))

c2_0 = chi2_theta_s(0.0)
th_95 = optimize.brentq(lambda t: chi2_theta_s(t) - c2_0 - 3.841, 0.0, 200.0)
th_99 = optimize.brentq(lambda t: chi2_theta_s(t) - c2_0 - 6.635, 0.0, 200.0)
print(f"Cowie+23 f9 excess (n={len(ell_f)}): DT^2 ~ ell^{slope_exc:.3f}, scatter={sig_log_emp:.4f} dex; "
      f"Gaussian source FWHM < {th_95:.1f}\" (95% CL), < {th_99:.1f}\" (99% CL)")
assert 1.80 < slope_exc < 2.00 and 70.0 < th_95 < 82.0 and 78.0 < th_99 < 90.0

# 1B. Model-independent band-limited Parseval lower bounds (ell in [1122.3, 4000] ONLY)
eg_bl = np.geomspace(ell_min_v15, 4000.0, 2000)
cl_c23_bl = get_Cl_excess(C23_F9_MOSAIC, C23_F9_FRANZEN_FULL, eg_bl)
integ_bl = (eg_bl / (2.0 * math.pi)) * cl_c23_bl * ((1750.0 / 120.6) ** (-5.20)) * beam_avg_B2(eg_bl, 150.0, 60.0)
cdf_bl = np.cumsum(integ_bl * np.gradient(eg_bl))
cdf_bl /= cdf_bl[-1]
l25, l50, l75 = [float(np.interp(p, cdf_bl, eg_bl)) for p in (0.25, 0.50, 0.75)]
print(f"Vernstrom+15 band-limited [1122.3, 4000] integrand quartiles: l25={l25:.0f}, l50={l50:.0f}, l75={l75:.0f}")

C0_c23 = float(np.median(get_Cl_excess(C23_F9_MOSAIC, C23_F9_FRANZEN_FULL, np.geomspace(1000.0, 4000.0, 500))))
C0_qA  = float(np.median(get_Cl_excess(C23_F4_FIELDS["A"], C23_F9_FRANZEN_FULL, np.geomspace(1000.0, 4000.0, 500))))
C0_o22 = float(np.median(get_Cl_excess(C23_F14_O22_FIELDA, C23_F14_FRANZEN_FULL, np.geomspace(1000.0, 4000.0, 500))))

print(f"Median C_ell^exc (1000<=ell<=4000): Cowie+23 Mosaic={C0_c23:.3e}, Quiet Field A={C0_qA:.3e}, Offringa+22 Field A={C0_o22:.3e} K^2 sr")

v15_bl_c23_260 = parseval_band_limited_K(C23_F9_MOSAIC, C23_F9_FRANZEN_FULL, 120.6, 1750.0, -2.60, 150.0, 60.0, ell_min_v15) * 1e3
v15_bl_c23_258 = parseval_band_limited_K(C23_F9_MOSAIC, C23_F9_FRANZEN_FULL, 120.6, 1750.0, -2.58, 150.0, 60.0, ell_min_v15) * 1e3
v15_bl_c23_266 = parseval_band_limited_K(C23_F9_MOSAIC, C23_F9_FRANZEN_FULL, 120.6, 1750.0, -2.66, 150.0, 60.0, ell_min_v15) * 1e3
v15_bl_c23_244 = parseval_band_limited_K(C23_F9_MOSAIC, C23_F9_FRANZEN_FULL, 120.6, 1750.0, -2.44, 150.0, 60.0, ell_min_v15) * 1e3
v15_bl_qA_260  = parseval_band_limited_K(C23_F4_FIELDS["A"], C23_F9_FRANZEN_FULL, 120.6, 1750.0, -2.60, 150.0, 60.0, ell_min_v15) * 1e3
v15_bl_qA_266  = parseval_band_limited_K(C23_F4_FIELDS["A"], C23_F9_FRANZEN_FULL, 120.6, 1750.0, -2.66, 150.0, 60.0, ell_min_v15) * 1e3
v15_bl_o22_260 = parseval_band_limited_K(C23_F14_O22_FIELDA, C23_F14_FRANZEN_FULL, 140.0, 1750.0, -2.60, 150.0, 60.0, ell_min_v15) * 1e3
v15_bl_o22_266 = parseval_band_limited_K(C23_F14_O22_FIELDA, C23_F14_FRANZEN_FULL, 140.0, 1750.0, -2.66, 150.0, 60.0, ell_min_v15) * 1e3
v15_bl_c23_l2k = parseval_band_limited_K(C23_F9_MOSAIC, C23_F9_FRANZEN_FULL, 120.6, 1750.0, -2.60, 150.0, 60.0, 2000.0) * 1e3

print(f"Band-limited [1122.3, 4000] Vernstrom+15 (obs exc 3.4+-1.0 mK, tot 6.9+-0.22 mK):")
print(f"  Cowie+23 Mosaic: beta=-2.66: {v15_bl_c23_266:.2f} mK ({v15_bl_c23_266/3.4:.1f}x) | "
      f"-2.60: {v15_bl_c23_260:.2f} mK ({v15_bl_c23_260/3.4:.1f}x) | "
      f"-2.58: {v15_bl_c23_258:.2f} mK ({v15_bl_c23_258/3.4:.1f}x) | "
      f"-2.44: {v15_bl_c23_244:.2f} mK ({v15_bl_c23_244/3.4:.1f}x)")
print(f"  Cowie+23 Mosaic [2000, 4000] (-2.60): {v15_bl_c23_l2k:.2f} mK ({v15_bl_c23_l2k/3.4:.1f}x)")
print(f"  Cowie+23 Quiet A: -2.66: {v15_bl_qA_266:.2f} mK | -2.60: {v15_bl_qA_260:.2f} mK")
print(f"  Offringa+22 Field A: -2.66: {v15_bl_o22_266:.2f} mK | -2.60: {v15_bl_o22_260:.2f} mK")
assert v15_bl_c23_266 > 18.0 and v15_bl_c23_260 > 21.0 and v15_bl_qA_260 > 20.0

# 1C. Full interferometer-filtered W_ell predictions across all 5 GHz experiments
ct_v14 = jy_beam_to_K(3020.0, 8.0, 8.0)
sig_c_v14_K = 1.20e-6 * ct_v14
print(f"\nVernstrom+14/Condon+12 (3.02 GHz, 8\" beam): C_T = {ct_v14:.1f} K/(Jy/beam), total confusion sigma_c = {sig_c_v14_K*1e3:.2f} mK")
print("Interferometer-filtered W_ell = Theta(l-l_min)*<|B(l)|^2> (beta=-2.60, theta_s in [0\", 60\"]):")
ghz_exps = [
    ("Vernstrom+15 (1.75 GHz, 150\"x60\", b>=30.6m)", 1750.0, 150.0, 60.0, 1122.3, 3.4e-3),
    ("Condon+12/V14(3.02 GHz, 8\", b>=35m)",         3020.0,   8.0,  8.0, 2215.0, sig_c_v14_K),
    ("Fomalont+88  (4.86 GHz, 60\", b>=35m)",        4860.0,  60.0, 60.0, 3564.0, 163.5e-6),
    ("Partridge+97 (8.40 GHz, 60\", b>=35m)",        8400.0,  60.0, 60.0, 6160.0,  54.5e-6),
    ("Subrahm.+00  (8.70 GHz, 120\", b>=30.6m)",     8700.0, 120.0,120.0, 5578.0,  38.15e-6),
    ("Subrahm.+00  (8.70 GHz, 120\", proj>=20m)",    8700.0, 120.0,120.0, 3646.0,  38.15e-6),
]
for ename, nu_o, fx, fy, lmin, lim in ghz_exps:
    c_vals = [parseval_filtered_full_K(C0_c23, 120.6, nu_o, -2.60, fx, fy, t, lmin) for t in (0.0, 30.0, 60.0)]
    o_vals = [parseval_filtered_full_K(C0_o22, 140.0, nu_o, -2.60, fx, fy, t, lmin) for t in (0.0, 30.0, 60.0)]
    unit, mult = ("mK", 1e3) if lim >= 1e-3 else ("uK", 1e6)
    print(f"  {ename:44s}: C23={c_vals[2]*mult:6.1f}..{c_vals[0]*mult:6.1f} {unit} ({c_vals[2]/lim:4.1f}..{c_vals[0]/lim:4.1f}x) | "
          f"O22={o_vals[2]*mult:5.1f}..{o_vals[0]*mult:5.1f} {unit} ({o_vals[2]/lim:3.1f}..{o_vals[0]/lim:3.1f}x)")

def solve_beta_bl(obs_c, sim_c, nu_L, nu_o, fx, fy, lmin, target_K):
    s0 = parseval_band_limited_K(obs_c, sim_c, nu_L, nu_o, 0.0, fx, fy, lmin, 4000.0)
    return math.log(target_K / s0) / math.log(nu_o / nu_L)

def solve_beta_full(C0_L, nu_L, nu_o, fx, fy, th_s, lmin, target_K):
    s0 = parseval_filtered_full_K(C0_L, nu_L, nu_o, 0.0, fx, fy, th_s, lmin)
    return math.log(target_K / s0) / math.log(nu_o / nu_L)

b_c23_v15_bl  = solve_beta_bl(C23_F9_MOSAIC, C23_F9_FRANZEN_FULL, 120.6, 1750.0, 150.0, 60.0, ell_min_v15, 5.4e-3)
b_c23_v15_tot = solve_beta_bl(C23_F9_MOSAIC, C23_F9_FRANZEN_FULL, 120.6, 1750.0, 150.0, 60.0, ell_min_v15, 7.34e-3)
b_c23_v15_60  = solve_beta_full(C0_c23, 120.6, 1750.0, 150.0, 60.0, 60.0, ell_min_v15, 5.4e-3)
b_c23_f88_60  = solve_beta_full(C0_c23, 120.6, 4860.0,  60.0, 60.0, 60.0, 3564.0, 163.5e-6)
b_o22_v15_60  = solve_beta_full(C0_o22, 140.0, 1750.0, 150.0, 60.0, 60.0, ell_min_v15, 5.4e-3)
b_o22_f88_60  = solve_beta_full(C0_o22, 140.0, 4860.0,  60.0, 60.0, 60.0, 3564.0, 163.5e-6)
print(f"\nRequired spectral index beta_anis to evade GHz limits:")
print(f"  Cowie+23 Mosaic: V15 band-limited 2sig(<5.4mK): beta<={b_c23_v15_bl:.2f} | TOT(<7.34mK): beta<={b_c23_v15_tot:.2f} | "
      f"V15(th=60\"): beta<={b_c23_v15_60:.2f} | F88(th=60\",b>=35m): beta<={b_c23_f88_60:.2f}")
print(f"  Offringa+22 A:   V15(th=60\",<5.4mK): beta<={b_o22_v15_60:.2f} | F88(th=60\",b>=35m): beta<={b_o22_f88_60:.2f}")
sig_tension_fix = abs(b_c23_v15_bl - (-2.60)) / 0.04
sig_tension_lwa = abs(b_c23_v15_bl - (-2.66)) / 0.04
print(f"  Band-limited V15 tension with Fixsen+11 (-2.60+-0.04): {sig_tension_fix:.1f} sigma; with Dowell+18 LWA1 (-2.66+-0.04): {sig_tension_lwa:.1f} sigma")
assert b_c23_v15_bl < -3.10 and b_c23_v15_tot < -2.99 and b_c23_f88_60 < -3.30 and sig_tension_fix > 12.0

# 1D. Cauchy-Schwarz effective flux & P(D) 68% half-width verification (right-skewed, wide-span)
omega_v15_sr = (math.pi / (4.0 * math.log(2.0))) * (150.0 * ARCSEC_TO_RAD) * (60.0 * ARCSEC_TO_RAD)
for lab, C0_L, nu_L in [("Cowie+23 Mosaic", C0_c23, 120.6), ("Offringa+22 Field A", C0_o22, 140.0)]:
    C0_jy2 = C0_L * (K_to_jy_sr(nu_L) ** 2)
    T_exc_fix = 1.26 * ((nu_L / 1000.0) ** (-2.60)) - 55.1 * ((nu_L / 150.0) ** (-2.70))
    I_exc = T_exc_fix * K_to_jy_sr(nu_L)
    S_eff_L = C0_jy2 / I_exc
    S_eff_175 = S_eff_L * ((1750.0 / nu_L) ** (-0.60))
    N_beam = (I_exc ** 2 / C0_jy2) * omega_v15_sr
    pk30 = S_eff_175 / (1.0 + (30.0 / 10.0) ** 2)
    pk60 = S_eff_175 / (1.0 + (60.0 / 10.0) ** 2)
    print(f"  Cauchy-Schwarz {lab:20s}: T_exc={T_exc_fix:5.1f} K, S_eff({nu_L:.0f}M)={S_eff_L*1e3:.3f} mJy, "
          f"S_eff(1.75G)={S_eff_175*1e6:.1f} uJy (10\" peak @30\"/60\": {pk30*1e6:.1f}/{pk60*1e6:.1f} uJy), N_beam>={N_beam:.1f}")

r_pd_16_mono, v_m, sk_m = PD_ratio_68_to_rms(15.5, 0.0)
r_pd_16_p1,   v_1, sk_1 = PD_ratio_68_to_rms(15.5, 1.0)
r_pd_16_p2,   v_2, sk_2 = PD_ratio_68_to_rms(15.5, 2.0)
r_pd_180_p2,  v_o, sk_o = PD_ratio_68_to_rms(179.2, 2.0)
print(f"  FFT P(D) sigma_68/sigma_RMS (wide D_span=120, right-skewed):")
print(f"    N=15.5:  mono={r_pd_16_mono:.4f} (var={v_m:.4f}, skew={sk_m:+.2f}) | "
      f"phi=1dex={r_pd_16_p1:.4f} (var={v_1:.4f}, skew={sk_1:+.2f}) | "
      f"phi=2dex={r_pd_16_p2:.4f} (var={v_2:.4f}, skew={sk_2:+.2f})")
print(f"    N=179.2: phi=2dex={r_pd_180_p2:.4f} (var={v_o:.4f}, skew={sk_o:+.2f})")
assert r_pd_16_mono > 0.99 and r_pd_16_p2 > 0.72 and v_2 > 0.97 and sk_m > 0.0 and sk_2 > 2.0
assert v15_bl_c23_260 * r_pd_16_p2 > 15.5

# ==============================================================================
# PART 2: INTERNAL LOFAR THRESHOLD-SCALING, CROSS-FIELD & BRIGHT-SOURCE MC
# ==============================================================================
print("\n" + "=" * 78)
print("PART 2: INTERNAL LOFAR THRESHOLD-SCALING & CROSS-FIELD DIAGNOSTIC")
print("=" * 78)

cl_mos = med_Cl(C23_F9_MOSAIC)
cl_fsim = med_Cl(C23_F9_FRANZEN_FULL)
cl_c23_e = cl_mos - cl_fsim
cl_o22_tot = med_Cl(C23_F14_O22_FIELDA)
cl_o22_fs = med_Cl(C23_F14_FRANZEN_FULL)
cl_o22_e = cl_o22_tot - cl_o22_fs

cl_quiet = [med_Cl(C23_F4_FIELDS[k]) for k in ("A", "C", "D", "E", "F", "G")]
cl_B = med_Cl(C23_F4_FIELDS["B"])
b_ratio = cl_B / float(np.median(cl_quiet))

freq_260 = (140.0 / 120.6) ** (2.0 * 2.60)
freq_266 = (140.0 / 120.6) ** (2.0 * 2.66)
exc_jump = cl_c23_e / cl_o22_e
nonfreq_266 = exc_jump / freq_266
nonfreq_260 = exc_jump / freq_260

cl_A6 = med_Cl(C23_F13_A_6MJY)
cl_A170 = med_Cl(C23_F13_A_170MJY)
cl_F170 = med_Cl(C23_F13_F_170MJY)
exc_6 = cl_A6 - cl_fsim
exc_170 = cl_A170 - cl_F170
jump_170 = exc_170 / exc_6

print(f"Field B (3C 61.1) / quiet-fields median = {b_ratio:.2f}x ({cl_B:.3e} vs {np.median(cl_quiet):.3e} K^2 sr)")
print(f"Offringa+22 -> Cowie+23 excess jump = {exc_jump:.2f}x vs frequency scaling {freq_260:.2f}-{freq_266:.2f}x "
      f"=> {nonfreq_266:.2f}-{nonfreq_260:.2f}x non-frequency jump")
print(f"Same-field Field A (6 -> 170 mJy) additive excess jump = {jump_170:.2f}x ({exc_6:.3e} -> {exc_170:.3e} K^2 sr)")

# Seeded 5000-trial MC bright-source sample variance in 3.8x3.8 deg Field A (S <= 170 mJy)
omega_A = (3.8 * DEG_TO_RAD) ** 2
Sgrid = np.geomspace(2e-4, 0.170, 1500)
Smid = np.sqrt(Sgrid[:-1] * Sgrid[1:])
lam = mandal_dNdS(Smid, 120.6, -0.7) * np.diff(Sgrid) * omega_A
rng = np.random.default_rng(42)
c2k_120 = jy2_to_K2(120.6)
counts_mc = rng.poisson(lam[:, None], size=(len(Smid), 5000))
cl_mc = (Smid ** 2) @ counts_mc / omega_A * c2k_120
mc_mean, mc_std, mc_p99 = float(np.mean(cl_mc)), float(np.std(cl_mc)), float(np.percentile(cl_mc, 99))
print(f"Field A (3.8x3.8 deg) 170 mJy point-source MC (5000 trials): mean={mc_mean:.3e}, "
      f"std/mean={mc_std/mc_mean*100:.1f}%, p99={mc_p99:.3e} << obs {cl_A170:.3e} K^2 sr")
assert b_ratio > 3.0 and nonfreq_266 > 10.0 and jump_170 > 16.0 and mc_p99 < 0.2 * cl_A170

# ==============================================================================
# PART 3: LoTSS (MANDAL+2021) RE-EVALUATION, MOSAIC PB VARIANCE & SENSITIVITY
# ==============================================================================
print("\n" + "=" * 78)
print("PART 3: MANDAL+2021 LoTSS COUNTS, RESOLUTION BIAS & SENSITIVITY ANALYSIS")
print("=" * 78)

# 3A. Verify Franzen+2016 Model A analytic integral matches Cowie+2023 f9 5 mJy cutoff
# (Cowie+23 Sec. 2 draws S_154 in [0.1, 5] mJy at 154 MHz, then scales by (120.6/154)^alpha, alpha~N(-0.6, 0.1^2))
cl_f5_obs = med_Cl(C23_F9_FRANZEN_5MJY)
lnR_120 = math.log(120.6 / 154.0)
cl_f5_ana = (6998.0 * ((5e-3) ** (3 - 1.54) - (1e-4) ** (3 - 1.54)) / (3 - 1.54)) * math.exp(
    2 * (-0.6) * lnR_120 + 0.5 * (2 * 0.1 * lnR_120) ** 2
) * c2k_120
print(f"Calibration check (Franzen 5 mJy cutoff at 154 MHz -> 120.6 MHz): analytic={cl_f5_ana:.3e} vs Cowie+23 f9={cl_f5_obs:.3e} (ratio={cl_f5_obs/cl_f5_ana:.3f})")
assert abs(cl_f5_obs / cl_f5_ana - 1.0) < 0.05

ells_4 = np.array([1000.0, 2000.0, 3000.0, 4000.0])
dt2_fac_4 = ells_4 * (ells_4 + 1.0) / (2.0 * math.pi)
obs_o22_4 = interp_DT2(C23_F14_O22_FIELDA, ells_4)

# 3B. Offringa+2022 Field A (140 MHz, 5.0 mJy & 1.7 mJy)
_, _, ct_o22_5 = Cl_mandal_resbias(140.0, 5.0, 20.0, ells_4, "mandal_fid", 0.80)
pred_o22_5 = ct_o22_5 * dt2_fac_4
frac_o22_5 = pred_o22_5 / obs_o22_4 * 100.0

_, _, ct_o22_17 = Cl_mandal_resbias(140.0, 1.7, 20.0, ells_4, "mandal_fid", 0.80)
pred_o22_17 = ct_o22_17 * dt2_fac_4
# Image-plane cleaning cutoff at 140 MHz -> exponent (gamma - 1) = 0.54
c2k_140 = jy2_to_K2(140.0)
lnR_140 = math.log(140.0 / 154.0)
cl_f17_140_ana = (6998.0 * ((1.7e-3) ** (3 - 1.54) - (1e-4) ** (3 - 1.54)) / (3 - 1.54)) * math.exp(
    (-0.6) * 0.54 * lnR_140 + 0.5 * (0.54 * 0.1 * lnR_140) ** 2
) * c2k_140
wsclean_amp_140 = cl_o22_fs / cl_f17_140_ana
pred_o22_17_amp = pred_o22_17 * wsclean_amp_140

print(f"Offringa+22 Field A (140 MHz) at ell=[1000, 2000, 3000, 4000]:")
print(f"  Observed:                          {np.round(obs_o22_4, 2)} K^2")
print(f"  Mandal+21 fid (5.0 mJy, 20\" beam): {np.round(pred_o22_5, 2)} K^2 ({np.round(frac_o22_5, 1)}% of obs — zero free params)")
print(f"  Mandal+21 fid (1.7 mJy, raw):      {np.round(pred_o22_17, 2)} K^2 ({np.round(pred_o22_17/obs_o22_4*100, 1)}%)")
print(f"  Mandal+21 fid (1.7 mJy x {wsclean_amp_140:.2f}x WSClean): {np.round(pred_o22_17_amp, 2)} K^2 ({np.round(pred_o22_17_amp/obs_o22_4*100, 1)}%)")
assert np.all((frac_o22_5 > 84.0) & (frac_o22_5 < 105.0))

# 3C. Cowie+2023 170 mJy Field A (f13.eps) vs Mandal+2021 + resolution bias
obs_170_2k = float(interp_DT2(C23_F13_A_170MJY, 2000.0))
_, _, ct_170_fid = Cl_mandal_resbias(120.6, 170.0, 20.0, np.array([2000.0]), "mandal_fid", 0.80)
_, _, ct_170_w90 = Cl_mandal_resbias(120.6, 170.0, 20.0, np.array([2000.0]), "windhorst90", 0.62)
dt2_170_fid = float(ct_170_fid[0] * dt2_fac_4[1])
dt2_170_w90 = float(ct_170_w90[0] * dt2_fac_4[1])
print(f"Cowie+23 Field A 170 mJy (l=2000): obs={obs_170_2k:.0f} K^2 | Mandal+res fid={dt2_170_fid:.0f} K^2 ({dt2_170_fid/obs_170_2k*100:.1f}%), W90={dt2_170_w90:.0f} K^2 ({dt2_170_w90/obs_170_2k*100:.1f}%)")
assert 0.60 < dt2_170_fid / obs_170_2k < 0.72 and 0.75 < dt2_170_w90 / obs_170_2k < 0.88

# 3D. Cowie+2023 5.5 mJy NCP Mosaic budget: spatially-averaged PB variance vs mean-S_thr + DI residuals
sigma_pb = 5.6 / math.sqrt(8.0 * math.log(2.0))
centers = [(0.0, 0.0)] + [(4.0 * math.cos(k * math.pi / 3.0), 4.0 * math.sin(k * math.pi / 3.0)) for k in range(6)]
gx = np.linspace(-4.0, 4.0, 41)
X, Y = np.meshgrid(gx, gx)
A_stack = np.array([np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / (2.0 * sigma_pb ** 2)) for cx, cy in centers])
w_pb = A_stack ** 2
w_sum = np.sum(w_pb, axis=0)
S_thr_mean_mos = float(np.mean(5.5 * np.sum(w_pb / np.maximum(A_stack, 0.05), axis=0) / w_sum))

_, _, ct_c23_55 = Cl_mandal_resbias(120.6, 5.5, 20.0, ells_4, "mandal_fid", 0.80)
_, _, ct_c23_pb_mean = Cl_mandal_resbias(120.6, S_thr_mean_mos, 20.0, ells_4, "mandal_fid", 0.80)
ct_c23_pb_exact = Cl_mandal_mosaic_pb(
    120.6, 5.5, 20.0, ells_4, A_stack.reshape(7, -1), w_pb.reshape(7, -1), w_sum.reshape(-1)
)
dt2_c23_55_2k = float(ct_c23_55[1] * dt2_fac_4[1])
dt2_c23_pb_exact_2k = float(ct_c23_pb_exact[1] * dt2_fac_4[1])
dt2_c23_pb_mean_2k = float(ct_c23_pb_mean[1] * dt2_fac_4[1])

cl_bright_10, _ = integrate.quad(lambda s: (s ** 2) * mandal_dNdS(s, 120.6, -0.7), 5.5e-3, 10.0, limit=200)
cl_bright_40, _ = integrate.quad(lambda s: (s ** 2) * mandal_dNdS(s, 120.6, -0.7), 5.5e-3, 40.0, limit=200)
dt2_di_5pct_10 = (0.05 ** 2) * cl_bright_10 * c2k_120 * dt2_fac_4[1]
dt2_di_8pct_10 = (0.08 ** 2) * cl_bright_10 * c2k_120 * dt2_fac_4[1]
dt2_di_5pct_40 = (0.05 ** 2) * cl_bright_40 * c2k_120 * dt2_fac_4[1]
dt2_3c611_2pct = (0.02 ** 2) * ((40.0 ** 2) / ((8.0 * DEG_TO_RAD) ** 2)) * c2k_120 * dt2_fac_4[1]

print(f"Cowie+23 NCP Mosaic (l=2000, obs=418.7 K^2):")
print(f"  Mandal+res (5.5 mJy flat)={dt2_c23_55_2k:.1f} K^2 | Spatially-averaged 7-pointing PB mosaic={dt2_c23_pb_exact_2k:.1f} K^2 "
      f"(mean-S_thr {S_thr_mean_mos:.2f} mJy approx={dt2_c23_pb_mean_2k:.1f} K^2)")
print(f"  DI amplitude residuals (5.5 mJy-10 Jy): 5%->{dt2_di_5pct_10:.1f} K^2, 8%->{dt2_di_8pct_10:.1f} K^2; "
      f"(to 40 Jy): 5%->{dt2_di_5pct_40:.1f} K^2; 3C 61.1 alone (2% in 8x8 deg)->{dt2_3c611_2pct:.1f} K^2")
assert 70.0 < dt2_c23_pb_exact_2k < 85.0 and 100.0 < dt2_c23_pb_mean_2k < 125.0 and dt2_di_5pct_10 > 180.0

# 3E. Sensitivity analysis: source-size distribution (q, k_scale), alpha, DI floor & astrometric dipoles
print("\nLOFAR Anisotropy Sensitivity Analysis:")
print("  (a) Source-size distribution & spectral-index sweep:")
for lab, smod, qv, ks, av in [
    ("Mandal fid (q=0.80, k=1.0, a=-0.7)", "mandal_fid", 0.80, 1.00, -0.7),
    ("Steeper tail (q=1.00, k=1.0)",       "mandal_fid", 1.00, 1.00, -0.7),
    ("Flatter tail (q=0.62, k=1.0)",       "mandal_fid", 0.62, 1.00, -0.7),
    ("Compact sizes (q=0.80, k=0.75)",     "mandal_fid", 0.80, 0.75, -0.7),
    ("Extended sizes (q=0.80, k=1.25)",    "mandal_fid", 0.80, 1.25, -0.7),
    ("Windhorst90 (k=2\", q=0.62)",        "windhorst90", 0.62, 1.00, -0.7),
    ("Spectral index a=-0.6 (fid size)",   "mandal_fid", 0.80, 1.00, -0.6),
    ("Spectral index a=-0.8 (fid size)",   "mandal_fid", 0.80, 1.00, -0.8),
]:
    _, _, c_o = Cl_mandal_resbias(140.0, 5.0, 20.0, ells_4, smod, qv, alpha=av, k_scale=ks)
    _, _, c_1 = Cl_mandal_resbias(120.6, 170.0, 20.0, np.array([2000.0]), smod, qv, alpha=av, k_scale=ks)
    fo = c_o * dt2_fac_4 / obs_o22_4 * 100.0
    f1 = float(c_1[0] * dt2_fac_4[1] / obs_170_2k * 100.0)
    print(f"    {lab:36s}: O22(l=1k..4k)={np.round(fo,1)}% | C23_170(l=2k)={f1:5.1f}%")

print("  (b) DI amplitude floor vs astrometric-offset dipole residuals (5.5 mJy-10 Jy):")
for eps in (0.02, 0.05, 0.08, 0.10):
    dt2_amp = (eps ** 2) * cl_bright_10 * c2k_120 * dt2_fac_4
    print(f"    Amplitude floor eps={eps*100:4.1f}%: DT^2(1k..4k)={np.round(dt2_amp, 1)} K^2 (slope ell^2.00)")
for dth_as in (1.0, 3.0, 5.0, 10.0):
    dth_rad = dth_as * ARCSEC_TO_RAD
    # 2D Gaussian astrometric error with rms dth_as: <|1 - exp(-i ell.dx)|^2> = 2*(1 - exp(-0.25*(ell*dth)^2))
    dip_fac = 2.0 * (1.0 - np.exp(-0.25 * ((ells_4 * dth_rad) ** 2)))
    dt2_ast = dip_fac * cl_bright_10 * c2k_120 * dt2_fac_4
    sl_ast = float(np.polyfit(np.log10(ells_4), np.log10(dt2_ast), 1)[0])
    print(f"    Astrometric RMS {dth_as:4.1f}\":   DT^2(1k..4k)={np.round(dt2_ast, 1)} K^2 (slope ell^{sl_ast:.2f})")
assert 3.9 < sl_ast < 4.05

# ==============================================================================
# PART 4: TODARELLO+2024 CROSS-CORRELATION FLOOR & 2-HALO CLUSTERING SENSITIVITY
# ==============================================================================
print("\n" + "=" * 78)
print("PART 4: TODARELLO+2024 RE-EVALUATION & 2-HALO CLUSTERING SENSITIVITY")
print("=" * 78)

I_gt5_150, _ = integrate.quad(lambda s: s * mandal_dNdS(s, 150.0, -0.7), 5e-3, 100.0, limit=200)
T_gt5_150 = I_gt5_150 * jy_sr_to_K(150.0)
T_sub5_150 = 55.1 - T_gt5_150  # Tompkins+2023 Table 6B (55.1 K total) minus Mandal+21 >5 mJy
T_sub5_140 = T_sub5_150 * ((140.0 / 150.0) ** (-2.70))
T_bts_tod = 150.0              # Todarello+2024 Sec. 1 normalized below-5-mJy RSB excess
T_fix_140 = 1.26 * (0.140 ** (-2.60))
T_dow_140 = 30.4 * ((140.0 / 310.0) ** (-2.58))
T_tod_140 = 30.4 * ((140.0 / 310.0) ** (-2.66))
print(f"150 MHz: Tompkins+23 total=55.1 K, Mandal >5 mJy={T_gt5_150:.1f} K => sub-5 mJy={T_sub5_150:.1f} K")
print(f"140 MHz sub-5 mJy known sources = {T_sub5_140:.1f} K ({T_sub5_140/12.0:.2f}x Todarello+24's 12 K estimate)")
print(f"  Fraction of Todarello+24 normalized excess (T_bts=150 K): {T_sub5_140/T_bts_tod*100:.1f}% (EXCEEDS >=20% = 30 K floor!)")
print(f"  Fraction of total 140 MHz RSB: Fixsen+11={T_sub5_140/T_fix_140*100:.1f}%, Dowell+18={T_sub5_140/T_dow_140*100:.1f}%, Todarello Eq.1={T_sub5_140/T_tod_140*100:.1f}%")
assert 34.0 < T_sub5_140 < 38.5 and T_sub5_140 / T_bts_tod > 0.22 and T_sub5_140 / 12.0 > 2.8

# Planck 2018 LCDM + Eisenstein-Hu (1998) linear 2-halo Limber clustering (fine z-grid)
H0, OM_M, OM_B, OM_L, N_S, SIGMA8 = 67.4, 0.315, 0.0493, 0.685, 0.965, 0.811
h_cos = H0 / 100.0

def E_z(z):
    return np.sqrt(OM_M * ((1.0 + z) ** 3) + OM_L)

def chi_Mpc(z):
    return integrate.quad(lambda zp: (C_LIGHT * 1e-3 / H0) / E_z(zp), 0.0, z)[0]

def growth_D(z):
    def integ(a):
        return (a * np.sqrt(OM_M / (a ** 3) + OM_L)) ** (-3.0)
    return (E_z(z) * integrate.quad(integ, 1e-5, 1.0 / (1.0 + z))[0]) / (E_z(0.0) * integrate.quad(integ, 1e-5, 1.0)[0])

def T_eh98(k_Mpc):
    omh2, obh2, fb = OM_M * (h_cos ** 2), OM_B * (h_cos ** 2), OM_B / OM_M
    th27 = T_CMB / 2.7
    s = 44.5 * math.log(9.83 / omh2) / math.sqrt(1.0 + 10.0 * (obh2 ** 0.75))
    ag = 1.0 - 0.328 * math.log(431.0 * omh2) * fb + 0.38 * math.log(22.3 * omh2) * (fb ** 2)
    geff = OM_M * h_cos * (ag + (1.0 - ag) / (1.0 + ((0.43 * k_Mpc * s) ** 4)))
    q = (k_Mpc / h_cos) * (th27 ** 2) / geff
    L0 = np.log(2.0 * math.e + 1.8 * q)
    C0 = 14.2 + 731.0 / (1.0 + 62.5 * q)
    return L0 / (L0 + C0 * (q ** 2))

k_norm = np.geomspace(1e-4, 1e2, 4000)
xk = k_norm * (8.0 / h_cos)
Wk = 3.0 * (np.sin(xk) - xk * np.cos(xk)) / (xk ** 3)
A_PLIN = (SIGMA8 ** 2) / float(np.trapezoid((k_norm ** 2 / (2.0 * math.pi ** 2)) * (k_norm ** N_S) * (T_eh98(k_norm) ** 2) * (Wk ** 2), k_norm))

z_g = np.linspace(0.002, 10.0, 500)
chi_g = np.array([chi_Mpc(z) for z in z_g])
D_g = np.array([growth_D(z) for z in z_g])
dchidz_g = (C_LIGHT * 1e-3 / H0) / E_z(z_g)

def Cl_2halo_frac(ell_arr, w_z_arr, b_eff=1.0, R_smooth_Mpch=0.0):
    w = w_z_arr / float(np.trapezoid(w_z_arr, z_g))
    df_dchi = w / dchidz_g
    b_arr = np.asarray(b_eff)
    sig_sm = (R_smooth_Mpch / h_cos) / math.sqrt(8.0 * math.log(2.0))
    out = []
    for ell in ell_arr:
        k = (ell + 0.5) / chi_g
        P = A_PLIN * (k ** N_S) * (T_eh98(k) ** 2) * (D_g ** 2) * (b_arr ** 2)
        if sig_sm > 0.0:
            P = P * np.exp(-((k * sig_sm) ** 2))
        out.append(float(np.trapezoid(((df_dchi / chi_g) ** 2) * P * dchidz_g, z_g)))
    return np.array(out)

ell_h = np.array([2000.0, 4047.0, 8095.0])
w_tod_gauss = np.exp(-0.5 * ((z_g - 1.0) / 0.5) ** 2)
w_tod_vol   = np.where(z_g <= 5.0, (chi_g ** 2) * dchidz_g * w_tod_gauss, 0.0)
w_z02       = np.where(z_g <= 2.0, dchidz_g, 0.0)

rms_tod_b1   = np.sqrt(Cl_2halo_frac(ell_h, w_tod_gauss, b_eff=1.0) * ell_h * (ell_h + 1.0) / (2.0 * math.pi))
rms_vol_b1   = np.sqrt(Cl_2halo_frac(ell_h, w_tod_vol,   b_eff=1.0) * ell_h * (ell_h + 1.0) / (2.0 * math.pi))
rms_z02      = np.sqrt(Cl_2halo_frac(ell_h, w_z02,       b_eff=1.0) * ell_h * (ell_h + 1.0) / (2.0 * math.pi))
rms_z02_2mpc = np.sqrt(Cl_2halo_frac(ell_h, w_z02,       b_eff=1.0, R_smooth_Mpch=2.0) * ell_h * (ell_h + 1.0) / (2.0 * math.pi))

# Known sub-5 mJy SFGs 2-halo power at 120.6 MHz & 140 MHz
w_sfg = np.exp(-0.5 * ((z_g - 1.0) / 0.6) ** 2)
cl2h_sfg_2k = float(Cl_2halo_frac(np.array([2000.0]), w_sfg, b_eff=1.5)[0])
dt2_sfg_140_2k = cl2h_sfg_2k * (T_sub5_140 ** 2) * (2000.0 * 2001.0 / (2 * math.pi))
T_sub5_120 = T_sub5_150 * ((120.6 / 150.0) ** (-2.70))
dt2_sfg_120_2k = cl2h_sfg_2k * (T_sub5_120 ** 2) * (2000.0 * 2001.0 / (2 * math.pi))

print("2-halo linear fractional RMS sensitivity (Holder 2014 95% UL: <0.99% at 120\" / <0.90% at 60\"):")
for wlab, wz in [("Gaussian df/dz (z0=1,s=0.5)", w_tod_gauss), ("Todarello Eq.6 vol-wt", w_tod_vol)]:
    for blab, bz in [("b=0.5 (dwarf min)", 0.5), ("b=1.0 (fiducial)", 1.0), ("b=1.5 (SFG)", 1.5), ("b(z)=1+0.84z", 1.0 + 0.84 * z_g)]:
        r_h = np.sqrt(Cl_2halo_frac(ell_h, wz, b_eff=bz) * ell_h * (ell_h + 1.0) / (2.0 * math.pi)) * 100.0
        print(f"  {wlab:28s} | {blab:18s}: 120\"={r_h[1]:.2f}% ({r_h[1]/0.99:.2f}x) | 60\"={r_h[2]:.2f}% ({r_h[2]/0.90:.2f}x)")

# Full interferometer beam-filtered Parseval 2-halo RMS check (b=1.0)
eg_2h = np.geomspace(1000.0, 40000.0, 100)
cl_g_b1 = Cl_2halo_frac(eg_2h, w_tod_gauss, b_eff=1.0)
cl_v_b1 = Cl_2halo_frac(eg_2h, w_tod_vol,   b_eff=1.0)
m_f88 = eg_2h >= 3564.0
m_s00_p = eg_2h >= 3646.0
m_s00_u = eg_2h >= 5578.0
rms_f88_g = math.sqrt(float(np.trapezoid((eg_2h[m_f88]/(2*math.pi))*cl_g_b1[m_f88]*beam_avg_B2(eg_2h[m_f88], 60.0, 60.0), eg_2h[m_f88]))) * 100.0
rms_f88_v = math.sqrt(float(np.trapezoid((eg_2h[m_f88]/(2*math.pi))*cl_v_b1[m_f88]*beam_avg_B2(eg_2h[m_f88], 60.0, 60.0), eg_2h[m_f88]))) * 100.0
rms_s00_gp = math.sqrt(float(np.trapezoid((eg_2h[m_s00_p]/(2*math.pi))*cl_g_b1[m_s00_p]*beam_avg_B2(eg_2h[m_s00_p], 120.0, 120.0), eg_2h[m_s00_p]))) * 100.0
rms_s00_gu = math.sqrt(float(np.trapezoid((eg_2h[m_s00_u]/(2*math.pi))*cl_g_b1[m_s00_u]*beam_avg_B2(eg_2h[m_s00_u], 120.0, 120.0), eg_2h[m_s00_u]))) * 100.0
print(f"  Beam-filtered Parseval 2-halo (b=1): Fomalont+88 60\" (b>=35m) = {rms_f88_g:.2f}% (Gauss) / {rms_f88_v:.2f}% (vol-wt) "
      f"[{rms_f88_g/0.90:.2f}-{rms_f88_v/0.90:.2f}x H14]; Subrahm.+00 120\" = {rms_s00_gp:.2f}% (proj>=20m) / {rms_s00_gu:.2f}% (unproj>=30.6m)")
print(f"  Holder top-hat z=[0,2] (b=1): point={np.round(rms_z02*100,2)}% | 2 Mpc/h smooth={np.round(rms_z02_2mpc*100,2)}%")
print(f"  Known sub-5mJy SFG 2-halo DT^2(l=2000, b=1.5): 140 MHz={dt2_sfg_140_2k:.2f} K^2, 120.6 MHz={dt2_sfg_120_2k:.2f} K^2 (subdominant)")
assert rms_tod_b1[1] > 0.030 and rms_vol_b1[1] > 0.033 and rms_f88_g > 2.3 and rms_z02_2mpc[1] < 0.0099

# ==============================================================================
# PART 5: MULTI-FREQUENCY MONOPOLE JOINT FIT, GALACTIC MARGINALIZATION & 21-CM
# ==============================================================================
print("\n" + "=" * 78)
print("PART 5: MONOPOLE JOINT FIT, GALACTIC MARGINALIZATION & 2025-26 CONSTRAINTS")
print("=" * 78)

def T_ant_to_thermo(T_A, nu_GHz):
    x0 = H_PLANCK * (nu_GHz * 1e9) / K_B
    return x0 / math.log(1.0 + x0 / T_A)

def thermo_to_T_ant(T_th, nu_GHz):
    x0 = H_PLANCK * (nu_GHz * 1e9) / K_B
    return x0 / (math.exp(x0 / T_th) - 1.0)

def fit_lsq_cov(res_fn, p0):
    res = optimize.least_squares(res_fn, p0, method="lm")
    J = res.jac
    chi2 = float(np.sum(res.fun ** 2))
    dof = len(res.fun) - len(p0)
    cov = np.linalg.inv(J.T @ J)
    errs = np.sqrt(np.diag(cov))
    corr = cov / np.outer(errs, errs)
    return res.x, errs, cov, corr, chi2, dof

# 5A. Weighted power-law fit to Tompkins+2023 Table 6B discrete-source EBL
nu_t_GHz = np.array([r[0] / 1000.0 for r in TOMPKINS_6B])
T_t_K    = np.array([r[1] for r in TOMPKINS_6B])
sig_t_K  = np.array([r[2] for r in TOMPKINS_6B])
p_ebl, e_ebl, _, _, c2_ebl_fit, dof_ebl_fit = fit_lsq_cov(
    lambda p: (T_t_K - p[0] * (nu_t_GHz ** p[1])) / sig_t_K, [0.32, -2.70]
)
A_EBL, B_EBL = float(p_ebl[0]), float(p_ebl[1])
print(f"Tompkins+23 Table 6B weighted EBL fit: T_EBL = ({A_EBL:.4f}+-{e_ebl[0]:.4f}) * (nu/GHz)^({B_EBL:.4f}+-{e_ebl[1]:.4f}) K")

# 5B. Multi-frequency monopole fits with full Hessian covariance
def res_fixsen(p, use_firas=True):
    T0, TR, beta = p
    r = []
    for nu, Tobs, sig, is_ant in FIXSEN_TAB4:
        Ta = thermo_to_T_ant(T0, nu) + TR * (nu ** beta)
        Tm = Ta if is_ant else T_ant_to_thermo(Ta, nu)
        r.append((Tobs - Tm) / sig)
    if use_firas:
        r.append((T0 - 2.725) / 0.001)
    return np.array(r)

def res_dowell(p, lwa_only=False):
    T0, TR310, beta = p
    r = []
    for nu, Tobs, sig in DOWELL_TAB2:
        if lwa_only and nu in (0.022, 0.046):
            continue
        if nu >= 3.0:
            Ta = thermo_to_T_ant(T0, nu) + TR310 * ((nu / 0.310) ** beta)
            Tm = T_ant_to_thermo(Ta, nu)
        else:
            Tm = T0 + TR310 * ((nu / 0.310) ** beta)
        r.append((Tobs - Tm) / sig)
    return np.array(r)

def res_galprop_arcade(p, include_zl=True):
    T0, TR, beta = p
    r = []
    for nu, TE, sm, sz in FORNENGO_TAB3:
        sig = math.hypot(sm, sz) if include_zl else sm
        r.append((TE - TR * (nu ** beta)) / sig)
    for nu, Tobs, sig, is_ant in FIXSEN_TAB4:
        if nu < 3.0:
            continue
        Ta = thermo_to_T_ant(T0, nu) + TR * (nu ** beta)
        Tm = T_ant_to_thermo(Ta, nu)
        r.append((Tobs - Tm) / sig)
    r.append((T0 - 2.725) / 0.001)
    return np.array(r)

x_ff, e_ff, _, cr_ff, c2_ff, dof_ff = fit_lsq_cov(lambda p: res_fixsen(p, True),  [2.725, 1.26, -2.60])
x_fn, e_fn, _, cr_fn, c2_fn, dof_fn = fit_lsq_cov(lambda p: res_fixsen(p, False), [2.729, 1.19, -2.62])
x_da, e_da, _, cr_da, c2_da, dof_da = fit_lsq_cov(lambda p: res_dowell(p, False), [2.722, 30.4, -2.58])
x_dl, e_dl, _, cr_dl, c2_dl, dof_dl = fit_lsq_cov(lambda p: res_dowell(p, True),  [2.732, 28.5, -2.66])
x_gp, e_gp, _, cr_gp, c2_gp, dof_gp = fit_lsq_cov(lambda p: res_galprop_arcade(p, True), [2.725, 1.15, -2.50])

print("Multi-frequency monopole fits (exact Hessian 1-sigma errors & TR-beta correlation):")
print(f"  Fixsen+11 (+FIRAS, csc|b|): T0={x_ff[0]:.4f}+-{e_ff[0]:.4f} K, TR(1G)={x_ff[1]:.3f}+-{e_ff[1]:.3f} K, beta={x_ff[2]:.3f}+-{e_ff[2]:.3f}, rho={cr_ff[1,2]:+.3f}, chi2={c2_ff:.2f}/{dof_ff} (p={stats.chi2.sf(c2_ff,dof_ff):.3f})")
print(f"  Fixsen+11 (no FIRAS):       T0={x_fn[0]:.4f}+-{e_fn[0]:.4f} K, TR(1G)={x_fn[1]:.3f}+-{e_fn[1]:.3f} K, beta={x_fn[2]:.3f}+-{e_fn[2]:.3f}, rho={cr_fn[1,2]:+.3f}, chi2={c2_fn:.2f}/{dof_fn}")
print(f"  Dowell+18 (All, csc|b|):    T0={x_da[0]:.4f}+-{e_da[0]:.4f} K, TR(310M)={x_da[1]:.2f}+-{e_da[1]:.2f} K, beta={x_da[2]:.3f}+-{e_da[2]:.3f}, rho={cr_da[1,2]:+.3f}, chi2={c2_da:.2f}/{dof_da}")
print(f"  Dowell+18 (LWA1 <100 MHz):  T0={x_dl[0]:.4f}+-{e_dl[0]:.4f} K, TR(310M)={x_dl[1]:.2f}+-{e_dl[1]:.2f} K, beta={x_dl[2]:.3f}+-{e_dl[2]:.3f}, rho={cr_dl[1,2]:+.3f}, chi2={c2_dl:.2f}/{dof_dl}")
print(f"  GALPROP+ARCADE (+FIRAS,zl): T0={x_gp[0]:.4f}+-{e_gp[0]:.4f} K, TR(1G)={x_gp[1]:.3f}+-{e_gp[1]:.3f} K, beta={x_gp[2]:.3f}+-{e_gp[2]:.3f}, rho={cr_gp[1,2]:+.3f}, chi2={c2_gp:.2f}/{dof_gp} (p={stats.chi2.sf(c2_gp,dof_gp):.3f})")
assert abs(x_ff[1] - 1.291) < 0.02 and abs(x_ff[2] - (-2.592)) < 0.01 and abs(x_da[1] - 30.34) < 0.2

# 5C. Spherical Galactic halo csc|b| leakage & explicit Galactic marginalization test
bs_deg = np.linspace(15.0, 89.0, 150)
ls_rad = np.linspace(0.0, 2.0 * math.pi, 360, endpoint=False)
csc_b = 1.0 / np.sin(bs_deg * DEG_TO_RAD)
w_lat = np.cos(bs_deg * DEG_TO_RAD)
X_mat = np.vstack([np.ones_like(csc_b), csc_b]).T
leak_dict = {}
a0_dict = {}
for eta in (1.8, 2.1, 2.4):
    L_b = np.array([
        np.mean((np.cos(ls_rad) * math.cos(bd * DEG_TO_RAD) + np.sqrt(eta ** 2 - 1.0 + (np.cos(ls_rad) * math.cos(bd * DEG_TO_RAD)) ** 2)) / eta)
        for bd in bs_deg
    ])
    a0, a1 = np.linalg.solve((X_mat.T * w_lat) @ X_mat, (X_mat.T * w_lat) @ L_b)
    L_mono = 0.5 * (1.0 + ((eta ** 2 - 1.0) / (2.0 * eta)) * math.log((eta + 1.0) / (eta - 1.0)))
    leak_dict[eta] = a0 / L_mono * 100.0
    a0_dict[eta] = float(a0)
    print(f"Spherical halo R_h/R_sun={eta:.1f}: csc|b| intercept a0={a0:.4f} T_GC ({leak_dict[eta]:.1f}% of halo monopole leaks into 'extragalactic' intercept)")
assert 95.0 < leak_dict[2.1] < 96.0

a0_sc = a0_dict[2.1]
beta_sc, lnA_sc = np.polyfit(np.log([0.150, 0.408, 1.420]), np.log([129.0, 6.9, 0.30]), 1)
A_sc = math.exp(lnA_sc)
L_pole_sc = math.sqrt(2.1 ** 2 - 1.0) / 2.1
T_halo_320 = A_sc * (3.20 ** beta_sc) * L_pole_sc * 1e3
T_halo_320_sh = 0.30 * ((3.20 / 1.42) ** (-2.55)) * L_pole_sc * 1e3
T_tomp_320 = 16.4 * ((3.20 / 3.00) ** (-2.70))
T_arc_320_above_cmb = (2.792 - 2.725) * 1e3
rem_320 = T_arc_320_above_cmb - T_tomp_320 - T_halo_320
print(f"SC13 halo fit: {A_sc:.3f}*(nu/GHz)^{beta_sc:.3f} K -> at 3.20 GHz pole: {T_halo_320:.1f} mK (beta=-2.55: {T_halo_320_sh:.1f} mK) "
      f"vs ARCADE 2 above CMB+discrete ({T_arc_320_above_cmb - T_tomp_320:.1f}+-10 mK) -> leaves {rem_320:.1f} mK")
assert abs(beta_sc - (-2.690)) < 0.01 and 24.0 < rem_320 < 27.0

# Joint likelihood marginalization over spherical halo + Tompkins+23 EBL on Fixsen+11 + FIRAS
def res_joint_model(p, mode="eg_only", A_h_fix=A_sc, b_h_fix=beta_sc, b_eg_fix=None):
    r = []
    for nu, Tobs, sig, is_ant in FIXSEN_TAB4:
        T_ebl = A_EBL * (nu ** B_EBL)
        if mode == "ebl_only":
            T0 = p[0]; T_add = 0.0
        elif mode == "sc13_fixed":
            T0 = p[0]; T_add = A_h_fix * (nu ** b_h_fix) * a0_sc
        elif mode == "free_halo":
            T0, A_h, b_h = p; T_add = A_h * (nu ** b_h) * a0_sc
        elif mode == "eg_only":
            T0, A_eg, b_eg = p; T_add = A_eg * (nu ** b_eg)
        elif mode == "sc13_plus_eg_fixed_beta":
            T0, A_eg = p; T_add = A_h_fix * (nu ** b_h_fix) * a0_sc + A_eg * (nu ** b_eg_fix)
        else:
            T0, A_eg, b_eg = p; T_add = A_h_fix * (nu ** b_h_fix) * a0_sc + A_eg * (nu ** b_eg)
        Ta = thermo_to_T_ant(T0, nu) + T_ebl + T_add
        Tm = Ta if is_ant else T_ant_to_thermo(Ta, nu)
        r.append((Tobs - Tm) / sig)
    r.append((T0 - 2.725) / 0.001)
    return np.array(r)

x_null, _, _, _, c2_null, dof_null = fit_lsq_cov(lambda p: res_joint_model(p, "ebl_only"), [2.725])
x_h0, e_h0, _, _, c2_h0, dof_h0 = fit_lsq_cov(lambda p: res_joint_model(p, "sc13_fixed"), [2.725])
x_h1, e_h1, _, cr_h1, c2_h1, dof_h1 = fit_lsq_cov(lambda p: res_joint_model(p, "free_halo"), [2.725, 1.1, -2.57])
x_eg, e_eg, _, cr_eg, c2_eg, dof_eg = fit_lsq_cov(lambda p: res_joint_model(p, "eg_only"), [2.725, 0.97, -2.57])

print("\nJoint Monopole + Tompkins+23 EBL + Galactic Halo Marginalization (Fixsen+11 + FIRAS):")
print(f"  H_null (CMB + EBL only):                T0={x_null[0]:.4f} K, chi2={c2_null:.2f}/{dof_null}")
print(f"  H0 (CMB + EBL + SC13 fixed halo):       T0={x_h0[0]:.4f}+-{e_h0[0]:.4f} K, chi2={c2_h0:.2f}/{dof_h0} (p={stats.chi2.sf(c2_h0,dof_h0):.3e}, Dchi2 vs H1={c2_h0-c2_h1:+.2f})")
print(f"  H1 (CMB + EBL + free halo, T_EG=0):     T0={x_h1[0]:.4f}+-{e_h1[0]:.4f} K, A_h={x_h1[1]:.3f}+-{e_h1[1]:.3f} K ({x_h1[1]/A_sc:.2f}x SC13), "
      f"b_h={x_h1[2]:.3f}+-{e_h1[2]:.3f}, chi2={c2_h1:.2f}/{dof_h1}")
print(f"  H_EG (CMB + EBL + free EG, no halo):    T0={x_eg[0]:.4f}+-{e_eg[0]:.4f} K, A_eg={x_eg[1]:.3f}+-{e_eg[1]:.3f} K, "
      f"b_eg={x_eg[2]:.3f}+-{e_eg[2]:.3f}, rho={cr_eg[1,2]:+.3f}, chi2={c2_eg:.2f}/{dof_eg}")

# Allowed Galactic vs extragalactic split for synchrotron EG excess (beta_eg = -2.60) across halo priors
print("  Allowed Galactic vs extragalactic excess split (synchrotron beta_eg=-2.60 prior):")
for plab, Ah, bh in [
    ("Plane-parallel (no spherical halo)", 0.0,   -2.690),
    ("SC13 nominal (0.720 K, b=-2.690)",   A_sc,  beta_sc),
    ("SC13 flattened (0.720 K, b=-2.55)",  A_sc,  -2.550),
    ("SC13 +20% amp (0.864 K, b=-2.690)",  1.2*A_sc, beta_sc),
]:
    xp, ep, _, _, c2p, dofp = fit_lsq_cov(
        lambda p: res_joint_model(p, "sc13_plus_eg_fixed_beta", A_h_fix=Ah, b_h_fix=bh, b_eg_fix=-2.60),
        [2.725, 0.5]
    )
    Th_142 = Ah * (1.42 ** bh) * a0_sc
    Th_320 = Ah * (3.20 ** bh) * a0_sc
    Te_142 = xp[1] * (1.42 ** (-2.60))
    Te_320 = xp[1] * (3.20 ** (-2.60))
    fg_142 = Th_142 / (Th_142 + Te_142) * 100.0
    fg_320 = Th_320 / (Th_320 + Te_320) * 100.0
    print(f"    {plab:36s}: A_eg={xp[1]:.3f}+-{ep[1]:.3f} K | f_Gal(1.42G)={fg_142:4.1f}%, f_Gal(3.20G)={fg_320:4.1f}% | chi2={c2p:.2f}/{dofp}")
assert c2_null > 100.0 and c2_h0 - c2_h1 > 8.5 and x_h1[1] / A_sc > 1.45

# Singal+2015 Table 1 edge-on spiral axial-ratio statistical test
d10 = np.array([r[1] for r in SINGAL15_ABS])
m10 = np.array([r[2] for r in SINGAL15_ABS])
d8 = np.array([1.47, 1.11, 1.90, 0.88, 1.99, 2.59, 0.495, 2.35])
m8 = np.array([0.20, 0.24, 0.22, 0.20, 0.23, 0.21, 0.25, 0.21])
p_w10 = stats.wilcoxon(d10 - m10, alternative="greater").pvalue
p_w8  = stats.wilcoxon(d8 - m8, alternative="greater").pvalue
t8_res = stats.ttest_rel(d8, m8, alternative="greater")
print(f"Singal+2015 edge-on spirals (A/B-1): 10/10 maps med {np.median(d10):.2f} vs {np.median(m10):.2f} (Wilcoxon p={p_w10:.4e}); "
      f"8/8 unique galaxies med {np.median(d8):.2f} vs {np.median(m8):.2f} (Wilcoxon p={p_w8:.4e}, t={t8_res.statistic:.2f}, p={t8_res.pvalue:.4e})")
assert p_w10 < 1e-3 and p_w8 < 5e-3 and t8_res.pvalue < 1e-3

# 5D. Multi-frequency excess ratio, McKay+2025 150 MHz revision, and 2022-2026 21-cm bounds
ratios_fix = [1.26 * ((nu / 1000.0) ** (-2.60)) / Tt for nu, Tt, *_ in TOMPKINS_6B]
ratios_dow = [30.4 * ((nu / 310.0) ** (-2.58)) / Tt for nu, Tt, *_ in TOMPKINS_6B]
# McKay+2025 (arXiv:2509.11846) GINAN 60-350 MHz: revises 150 MHz excess upward +17% to 201+-24 K (vs 171 K)
T_mckay_150_exc = 201.0
T_mckay_150_tot = T_mckay_150_exc + 55.1  # using Tompkins+23 55.1 K discrete EBL (McKay used 39 K Gervasi)
# HERA z=8 (Abdurashidova+22 in Singal+23): A_r < 31 at 78 MHz (68% CL)
T_hera_78 = 31.0 * T_CMB
T_fix_78_exc = 1.26 * (0.078 ** (-2.60)) - 55.1 * ((78.0 / 150.0) ** (-2.70))
T_dow_78_exc = 30.4 * ((78.0 / 310.0) ** (-2.58)) - 55.1 * ((78.0 / 150.0) ** (-2.70))
# Dhandha+2025 (arXiv:2508.13761): T_rad(z=15) <= 47 K vs T_CMB(z=15) = 2.725*16 = 43.6 K (95% CI)
T_cmb_z15 = T_CMB * 16.0
dT_rad_z15_max = 47.0 - T_cmb_z15
print(f"Monopole / Tompkins+23 discrete EBL (150 MHz-8.4 GHz): Fixsen+11={min(ratios_fix):.2f}-{max(ratios_fix):.2f}x, Dowell+18={min(ratios_dow):.2f}-{max(ratios_dow):.2f}x")
print(f"McKay+2025 (60-350 MHz GINAN): 150 MHz excess revised +17% -> 201+-24 K (3.65x Tompkins+23 55.1 K EBL alone; Landecker scale 1.144+-0.021)")
print(f"HERA z=8 21-cm limit (A_r < 31 at 78 MHz, 68% CL): T_exc(78 MHz) < {T_hera_78:.1f} K "
      f"({T_hera_78/T_fix_78_exc*100:.1f}% of Fixsen+11 / {T_hera_78/T_dow_78_exc*100:.1f}% of Dowell+18)")
print(f"Dhandha+2025 multi-wavelength 95% CI: T_rad(z=15) <= 47 K vs T_CMB(15)={T_cmb_z15:.1f} K => excess <= {dT_rad_z15_max:.1f} K ({dT_rad_z15_max/T_cmb_z15*100:.1f}% of CMB at z=15; subject to Dhandha+2026 SPH caveat)")
assert T_hera_78 / T_fix_78_exc < 0.14 and T_hera_78 / T_dow_78_exc < 0.12 and dT_rad_z15_max < 4.0

print(f"\nALL VERIFICATION ASSERTIONS PASSED in {time.time() - T0_WALL:.2f} s.")
