#!/usr/bin/env python3
"""
PC-002427 Offline Verification Script (Revised)
===============================================
Reproduces every theorem check, asymptotic identity, exact integral,
real-DNS spectral/moment/budget comparison, and numerical table reported
in submission/PC-002427/SOLUTION.md and submission/PC-002427/CHANGES.md.

Dependencies: Python 3 stdlib, numpy, scipy (strictly offline, no network).
Runtime: < 5 seconds.

Embedded real published DNS slices (exact values verified directly from primary public files):
  1. Pirozzoli (2024), J. Fluid Mech. 989, A5 (doi:10.1017/jfm.2024.467) &
     Pirozzoli & Hwang (2026), J. Fluid Mech. 1039, A27 (doi:10.1017/jfm.2026.11812):
     Smooth pipe DNS Cases B-G (Re_tau = 495.6..12054.5), profiles (stat_new/),
     1D azimuthal spectra (spectra_1d/), and TKE budget (tke_2024/).
     Primary URL: https://newton.dma.uniroma1.it/pipe/ (CC BY 4.0).
  2. Hoyas, Oberlack et al. (2022), Phys. Rev. Fluids 7, 014602 &
     Oberlack, Hoyas et al. (2022), Phys. Rev. Lett. 128, 024502:
     Plane channel DNS at Re_tau = 10049.3, raw moments H_U1_Moments.txt.
     Primary DOIs: https://doi.org/10.48328/tudatalib-670 (high moments),
                   https://doi.org/10.48328/tudatalib-658 (mean/variance profiles).
  3. Sillero, Jimenez & Moser (2013), Phys. Fluids 25, 105102:
     ZPG TBL DNS at Re_theta = 6500 (Re_tau = 1989.5), Re_theta.6500.prof and
     pdf_u_6500.h5 (300-bin float64 PDFs).
     Primary URL: https://torroja.dmt.upm.es/turbdata/blayers/high_re/.
"""

import time
import warnings
from fractions import Fraction
import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize_scalar
from scipy.special import erfc, gamma as gamma_fn, lambertw

# ==============================================================================
# EMBEDDED EXACT REAL-DNS DATA SLICES (PROVENANCE ABOVE)
# ==============================================================================

# 1a. Pirozzoli (2024) pipe DNS Case G (Re_tau = 12054.5): (y+, U+, F(y+), <u^2>+)
#     where F(y+) = (U+ + y+ dU+/dy+)^2 computed directly from Pipe_profiles_Retau12000.dat
PIRO12K_F_GRID = np.array([
    [10.761772, 8.804612, 204.869201, 8.786498],
    [12.488112, 9.607383, 222.945137, 9.216780],
    [14.371750, 10.330900, 236.246433, 9.388695],
    [16.414017, 10.972928, 245.702132, 9.359385],
    [18.615498, 11.537331, 252.412210, 9.190758],
    [20.976086, 12.031532, 257.368546, 8.937758],
    [23.495043, 12.464493, 261.343649, 8.643563],
    [29.002373, 13.182671, 268.351672, 8.044832],
    [31.986709, 13.484004, 271.961954, 7.772802],
    [38.403725, 14.003491, 280.003657, 7.316384],
    [41.830280, 14.231405, 284.483122, 7.133752],
    [45.397726, 14.443087, 289.244128, 6.979452],
    [49.102488, 14.641344, 294.248412, 6.850734],
    [56.909066, 15.005967, 304.800375, 6.658051],
    [69.554107, 15.494101, 321.374358, 6.489158],
    [78.562658, 15.790580, 332.534541, 6.430084],
    [92.868152, 16.201850, 349.007860, 6.389435],
    [97.833654, 16.331268, 354.375592, 6.384092],
    [102.891938, 16.457230, 359.668097, 6.381430],
    [123.989090, 16.929770, 379.950771, 6.386604],
    [140.636879, 17.254718, 394.124114, 6.396613],
    [163.800224, 17.653573, 411.621921, 6.407730],
    [187.938545, 18.017532, 427.590358, 6.410718],
    [200.335472, 18.187758, 435.056098, 6.408400],
    [219.304225, 18.429779, 445.662104, 6.400291],
    [251.823738, 18.801161, 461.926292, 6.375610],
    [292.167820, 19.201371, 479.445820, 6.330680],
    [340.819560, 19.616374, 497.757255, 6.262801],
    [398.241288, 20.035372, 516.334177, 6.172998],
    [457.377823, 20.406987, 533.046237, 6.075460],
    [533.455116, 20.818797, 551.837842, 5.949209],
    [619.650054, 21.218519, 570.421836, 5.809124],
    [659.638756, 21.385060, 578.249826, 5.745855],
    [716.428941, 21.604721, 588.697206, 5.658584],
    [824.273920, 21.977278, 606.808458, 5.500145],
    [961.004854, 22.384647, 626.761185, 5.309561],
    [1110.814610, 22.768711, 646.145090, 5.118139],
    [1201.008228, 22.975764, 656.861483, 5.010830],
    [1283.442740, 23.151759, 665.731113, 4.917821],
    [1489.774032, 23.547431, 686.689351, 4.701274],
    [1732.137709, 23.949212, 708.863820, 4.473355],
    [2002.756534, 24.340247, 732.295994, 4.242055],
    [2324.124276, 24.750266, 758.423623, 3.991722],
    [2688.880088, 25.163100, 785.943183, 3.743649],
    [3110.799721, 25.587979, 815.082810, 3.498727],
    [3605.212907, 26.033574, 847.515054, 3.243507],
    [4177.014766, 26.495850, 881.428480, 2.972291],
    [4843.711236, 26.979966, 919.289306, 2.685377],
    [5611.607927, 27.488354, 964.650929, 2.378581],
    [6500.538219, 28.028767, 1010.235382, 2.036441],
])

# 1b. Pirozzoli (2024) y+=15 azimuthal spectral region integrals across Cases B-G:
# (case_tag, Re_tau, I_I(<400), I_II(400..0.5R), I_IV(>0.5R at y+=15),
#  DNS_u2(15), F(15), F(0.10*Re), CBS_unit_int, I_IV_010(>0.5R at Y=0.10))
PIRO_YP15_BUDGET = [
    (500,   495.6,   6.164195, 0.000000, 2.143921, 7.385805, 255.2873, 307.6120, 0.000000, 2.121329),
    (1140,  1132.2,  5.995910, 0.433971, 1.500382, 7.942104, 247.2753, 379.7528, 0.281830, 2.164745),
    (2000,  1972.0,  5.909822, 1.007064, 1.415400, 8.357863, 244.2156, 444.8377, 0.679060, 2.564389),
    (3000,  3026.8,  5.871125, 1.413650, 1.409929, 8.680482, 242.3231, 496.3047, 0.941943, 2.973203),
    (6000,  6006.4,  5.871089, 2.003997, 1.216323, 9.068992, 240.9690, 576.7514, 1.302660, 3.030265),
    (12000, 12054.5, 5.820814, 2.500981, 1.068088, 9.379678, 239.1552, 657.3503, 1.609493, 3.038295),
]

# 1c. Pirozzoli (2024) Case G (Re_tau=12054.5) spectral region decomposition across 8 wall-normal stations:
# (label, y+, I_I, I_II, I_III, I_IV, DNS_u2, F(y+))
PIRO12K_STATIONS = [
    ("yp15",  15.00,   5.820814, 2.500981, 0.000000, 1.068088, 9.379678, 239.1552),
    ("yp50",  50.00,   2.598051, 2.772199, 0.180362, 1.265309, 6.825914, 295.4646),
    ("yp100", 100.00,  1.433309, 2.318623, 1.077624, 1.543823, 6.382952, 356.6422),
    ("yp200", 200.00,  0.758375, 1.783596, 1.904641, 1.952658, 6.408479, 434.8571),
    ("yp400", 400.00,  0.402011, 0.854409, 2.482565, 2.420263, 6.170148, 516.8608),
    ("yR0.1", 1205.45, 0.144550, 0.000000, 1.796768, 3.038295, 5.005700, 657.3503),
    ("yR0.2", 2410.90, 0.066928, 0.000000, 0.920386, 2.907107, 3.929478, 765.3786),
    ("yR0.3", 3616.35, 0.036466, 0.000000, 0.587063, 2.570426, 3.237882, 848.2295),
]

# 1c2. Pirozzoli (2024) Case F (Re_tau=6006.4) stations (yp15..yR0.1) from Pipe_profiles_Retau6000.dat:
# (label, y+, DNS_u2, F(y+), CBS_RegII_unit_int = int d(ln lam)/F(0.11*lam))
PIRO6K_STATIONS = [
    ("yp15",  15.00,  9.068992, 240.9690, 0.00540592),
    ("yp50",  50.00,  6.411104, 296.5351, 0.00496872),
    ("yp100", 100.00, 5.860941, 357.7835, 0.00282939),
    ("yp200", 200.00, 5.756131, 436.8441, 0.00107543),
    ("yp400", 400.00, 5.411213, 522.3725, 0.00000000),
    ("yR0.1", 600.64, 5.034234, 576.7514, 0.00000000),
]

# 1d. Ridge spectral amplitude S_ridge = (k_theta+ E_zz+) at y_e = 0.11*lambda across Re_tau:
# Inner-fixed stations (fixed lam+ = y_e+/0.11 = 454.5, 909.1, 1818.2, 3636.4):
# (Re_tau, Y_e, S_ridge)
PIRO_RIDGE_INNER = {
    "yp50": [
        (495.6, 0.100888, 1.332783), (1132.2, 0.044162, 1.371291),
        (1972.0, 0.025355, 1.397774), (3026.8, 0.016519, 1.372859),
        (6006.4, 0.008324, 1.390442), (12054.5, 0.004148, 1.374046),
    ],
    "yp100": [
        (495.6, 0.201776, 0.945478), (1132.2, 0.088324, 1.358450),
        (1972.0, 0.050710, 1.356809), (3026.8, 0.033038, 1.360511),
        (6006.4, 0.016649, 1.362481), (12054.5, 0.008296, 1.345868),
    ],
    "yp200": [
        (495.6, 0.403551, 0.567274), (1132.2, 0.176647, 1.261531),
        (1972.0, 0.101420, 1.550803), (3026.8, 0.066076, 1.541331),
        (6006.4, 0.033298, 1.633910), (12054.5, 0.016591, 1.543975),
    ],
    "yp400": [
        (1132.2, 0.353294, 0.669331), (1972.0, 0.202840, 1.315927),
        (3026.8, 0.132153, 2.067470), (6006.4, 0.066596, 1.842551),
        (12054.5, 0.033183, 1.809095),
    ],
}

# Outer-fixed station Y_e = 0.10 (fixed Lambda = lam/R = 0.10/0.11 = 0.9091, lam+ = 0.9091*Re_tau):
# (Re_tau, S_ridge(0.1R), S(y+=15), F(15), F(0.1R))
PIRO_RIDGE_OUTER_01 = [
    (495.6,   1.339522, 1.301113, 255.2873, 307.6120),
    (1132.2,  1.362220, 0.881160, 247.2753, 379.7528),
    (1972.0,  1.525619, 0.806571, 244.2156, 444.8377),
    (3026.8,  2.017458, 0.904732, 242.3231, 496.3047),
    (6006.4,  2.017739, 0.769100, 240.9690, 576.7514),
    (12054.5, 2.166018, 0.694868, 239.1552, 657.3503),
]

# Outer-fixed stations Y_e = 0.20 (Lambda = 1.818) and Y_e = 0.30 (Lambda = 2.727):
# (Re_tau, S_ridge(0.2R), S_ridge(0.3R)) from specth_Retau*_yR0.2/0.3.dat
PIRO_RIDGE_OUTER_02_03 = [
    (495.6,   0.9412, 0.6932),
    (1132.2,  1.1813, 0.8185),
    (1972.0,  1.3074, 1.0561),
    (3026.8,  1.7347, 1.0993),
    (6006.4,  1.4463, 1.0803),
    (12054.5, 1.4216, 0.9924),
]

# 1e. Fixed-lambda Bradshaw check & ridge profile at Re_tau=12054.5:
# (lam+, y_e+, S_ridge, S(15), F(y_e+), F(15))
PIRO12K_FIXED_LAM = [
    (454,   49.94,   1.374621, 1.327758, 295.3833, 239.1552),
    (902,   99.22,   1.355134, 0.957899, 355.8261, 239.1552),
    (1803,  198.33,  1.529261, 0.829608, 433.8665, 239.1552),
    (3607,  396.77,  1.817362, 0.816883, 515.8870, 239.1552),
    (10820, 1190.20, 2.163900, 0.693603, 655.6452, 239.1552),
    (18935, 2082.85, 1.907968, 0.593275, 739.0693, 239.1552),
]

# 1f. Pirozzoli Case G (Re_tau=12054.5) TKE budget slice: (Y, y+, <-uv>+, P+, eps+, D_nu+)
PIRO12K_TKE = [
    (0.001192, 14.372,   0.649559, 2.256377e-01, 1.390089e-01, -3.117204e-02),
    (0.004073, 49.102,   0.944912, 4.830103e-02, 5.343634e-02,  4.860502e-04),
    (0.009838, 118.591,  0.968693, 2.082209e-02, 2.035587e-02,  1.471676e-05),
    (0.015083, 181.819,  0.970373, 1.416986e-02, 1.296292e-02, -5.523471e-06),
    (0.030042, 362.138,  0.962645, 7.156686e-03, 6.450684e-03, -3.846297e-08),
    (0.050089, 603.793,  0.945596, 4.175693e-03, 3.876643e-03,  7.850132e-07),
    (0.099632, 1201.008, 0.898578, 1.985343e-03, 1.944416e-03,  8.320996e-07),
    (0.199828, 2408.822, 0.800531, 9.345209e-04, 9.640259e-04,  2.915939e-07),
    (0.300047, 3616.916, 0.702420, 5.984299e-04, 6.309022e-04,  4.304935e-08),
]

# 2. Oberlack, Hoyas et al. (2022) channel DNS (Re_tau=10049.3, H_U1_Moments.txt, tudatalib-670):
# (Y, y+, m1, m2, m3, m4, m5, m6) where m_k = <U+^k>
HOYAS10K_RAW = np.array([
    [0.00153352899, 15.4108944,  10.6889694, 123.699743, 1526.74110,  19863.5160,  270045.423,  3811298.87],
    [0.00487903258, 49.0308671,  14.7087907, 223.258950, 3486.78655,  55889.0742,  917404.159,  15392135.1],
    [0.00988679654, 99.3553945,  16.3668404, 274.141520, 4692.69401,  81983.2178,  1459927.81,  26468164.6],
    [0.01992183520, 200.200518,  18.0782391, 333.001758, 6243.35697,  119021.574,  2304827.98,  45294566.9],
    [0.04982611980, 500.717677,  20.4339808, 423.311074, 8883.60788,  188720.449,  4055428.63,  88093929.9],
    [0.09994918140, 1004.41941,  22.2171849, 498.610215, 11297.5923,  258308.371,  5956652.16,  138474636.0],
    [0.15025290800, 1509.93671,  23.2463031, 544.795250, 12866.5618,  306105.120,  7333188.25,  176836396.0],
    [0.20029106300, 2012.78519,  23.9685540, 578.431786, 14050.4358,  343413.777,  8443136.26,  208747617.0],
    [0.29981048800, 3012.88585,  24.9951968, 627.985749, 15855.6083,  402218.689,  10249379.3,  262302451.0],
    [0.50010871200, 5025.74299,  26.3981027, 699.095900, 18571.0848,  494790.876,  13220250.6,  354195694.0],
    [0.69947613100, 7029.24619,  27.3663778, 750.405999, 20616.0911,  567437.747,  15646031.3,  432153262.0],
])

# 3a. Sillero, Jimenez & Moser (2013) ZPG TBL DNS Re_theta=6500 (Re_tau=1989.5, U_inf+=27.18111):
# (y/d99, y+, U+, U_mode+, p(0), p_max, skew, M1, M2, M3, M4, M5) from pdf_u_6500.h5
TORROJA6500_UINF = 27.181110
TORROJA6500_SLICE = np.array([
    [0.00761, 15.13,   10.65669, 11.19724, 0.121479, 0.123303,  0.01638, 8.615991, 13.467503, 17.737624, 21.730465, 25.659990],
    [0.02451, 48.77,   14.72857, 14.92352, 0.162163, 0.162462, -0.09588, 5.774082,  9.694704, 13.394875, 16.894208, 20.221212],
    [0.04950, 98.49,   16.35615, 16.41590, 0.173583, 0.173688,  0.00767, 4.870753,  8.094784, 11.138589, 14.050803, 16.873000],
    [0.10000, 198.96,  18.06228, 18.12078, 0.179302, 0.179503, -0.01920, 4.465628,  7.341472, 10.005095, 12.510289, 14.902887],
    [0.20024, 398.39,  19.96455, 20.23402, 0.194495, 0.195318, -0.09566, 3.828655,  6.312424,  8.630726, 10.825062, 12.922850],
    [0.29880, 594.46,  21.29797, 21.54567, 0.209064, 0.210950, -0.17573, 3.344101,  5.563285,  7.683954,  9.739182, 11.745309],
    [0.39864, 793.10,  22.44854, 22.85635, 0.224123, 0.228865, -0.26800, 2.893704,  4.890459,  6.890502,  8.915176, 10.954498],
    [0.49932, 993.42,  23.49611, 23.94585, 0.245788, 0.253135, -0.37198, 2.406825,  4.155431,  6.039104,  8.054558, 10.133514],
    [0.59812, 1189.98, 24.42599, 24.90678, 0.271186, 0.285820, -0.51788, 1.957293,  3.471620,  5.198524,  7.074600,  9.001640],
    [0.69776, 1388.21, 25.24826, 25.93704, 0.300227, 0.340894, -0.71606, 1.509716,  2.807999,  4.426973,  6.246633,  8.159939],
    [0.80223, 1596.05, 25.98983, 26.66899, 0.342759, 0.559824, -1.05541, 1.031818,  2.126720,  3.565418,  5.158312,  6.801953],
    [0.90064, 1791.85, 26.55355, 26.90626, 0.494763, 1.001296, -1.58749, 0.594988,  1.502021,  2.745586,  4.171070,  5.694605],
    [1.00255, 1994.59, 26.93085, 27.07857, 1.338308, 1.663114, -2.30285, 0.246608,  0.841405,  1.661703,  2.538772,  3.396929],
])

# 3b. Sillero et al. (2013) ZPG TBL DNS Re_theta=6500 outer irrotational free stream (Re_theta.6500.prof):
# (y/d99, U+, u_rms+, v_rms+, -<uv>+, omega_rms+) showing nonzero non-turbulent irrotational fluctuations
TORROJA6500_OUTER_IRROT = [
    (0.99985, 26.92436, 0.507002, 0.426746,  7.097893e-02, 1.511869e-02),
    (1.09936, 27.10110, 0.295702, 0.300808,  2.288578e-02, 8.815736e-03),
    (1.20170, 27.16141, 0.167018, 0.198562,  4.798022e-03, 4.616117e-03),
    (1.30084, 27.17427, 0.109176, 0.132283,  6.873378e-04, 2.098327e-03),
    (1.40229, 27.17659, 0.080960, 0.092355,  3.723181e-05, 6.540346e-04),
    (1.49980, 27.17708, 0.065129, 0.070425, -6.570724e-06, 2.576640e-04),
    (1.79701, 27.17899, 0.042257, 0.036031, -1.035314e-05, 7.187109e-06),
]


def verify_theorem_1():
    print("=" * 78)
    print("THEOREM 1: AUDIT OF PH26 & CONDITIONAL CONTINUOUS BRADSHAW-STOKES MATCHING")
    print("=" * 78)

    # Published parameters of Pirozzoli & Hwang (2026), JFM 1039 A27:
    kappa, B = 0.387, 4.53
    beta = 0.11
    lam_s, lam_l_R = 400.0, 0.50
    y_s = beta * lam_s      # 44.0
    Y_l = beta * lam_l_R    # 0.055
    Y_star = 0.10
    A_II, alpha = 3.37, 0.18
    A_III, q_III = 4.8, 1.0 / 3.0
    D_IV = 0.025
    p1 = A_III * (1.0 + (3.0 * q_III - 2.0) + (1.0 - 2.0 * q_III))   # 1.60
    P1 = A_III * (1.0 + (3.0 * q_III - 2.0) / 2.0 + (1.0 - 2.0 * q_III) / 3.0)  # 44/15
    assert abs(p1 - 1.60) < 1e-12
    assert abs(P1 - 44.0 / 15.0) < 1e-12

    yp_grid, U_grid, F_grid, u2_grid = PIRO12K_F_GRID.T
    F15 = float(np.interp(15.0, yp_grid, F_grid))
    s44 = float(np.sqrt(np.interp(44.0, yp_grid, F_grid)))
    F01 = 657.3503      # exact DNS F(0.10*Re_tau) at Re_tau=12054.5
    I_IV_G = 3.038295   # in-sample DNS Region IV integral at Y=0.10, Case G (Re_tau=12054.5)
    I_IV_F = 3.030265   # cross-Re_tau DNS Region IV integral at Y=0.10, Case F (Re_tau=6006.4)
    I_IV_E = 2.973203   # cross-Re_tau DNS Region IV integral at Y=0.10, Case E (Re_tau=3026.8)
    I_I_15 = 5.820814

    def s_log(yp):
        return np.log(yp) / kappa + B + 1.0 / kappa

    def P_func(z):
        return A_III * (z - 0.5 * z**2 + (1.0 / 9.0) * z**3)

    # --- Part 1A: Exact asymptotic pathologies of PH26 ---
    print("\n[1A] Pirozzoli & Hwang (2026) ridge jump & PC-2427 outer collapse:")
    print(f"  Region III ridge value p(1) = {p1:.4f}, integral ceiling P(1) = 44/15 = {P1:.6f}")
    yp_out_ph26 = np.exp(2.0 / alpha - 1.0 - kappa * B)
    print(f"  PH26 'outer peak' fixed inner location: y+_out = exp(2/alpha - 1 - kappa*B) = {yp_out_ph26:.1f}")
    for lam in [1e4, 1e6, 1e9, 1e12, 1e20]:
        s_ii_ridge = A_II * (lam**(-alpha)) * (s_log(beta * lam)**2) / F15
        print(f"    lam+ = {lam:7.0e}: S_II(ridge) = {s_ii_ridge:.5f} vs S_III(ridge) = {p1:.4f} (ratio = {s_ii_ridge/p1:.4f})")
    assert A_II * (1e20**(-alpha)) * (s_log(beta * 1e20)**2) / F15 < 0.06

    print("\n  Conditional CBS (assuming S_inf(0+) = S0 = 1.60 > 0) vs PH26 at fixed Y=0.02, 0.055:")
    print(f"  {'Re_tau':>10} {'PH26(Y=.02)':>12} {'PH26(Y=.055)':>13} {'CBS(Y=.02)':>11} {'CBS(Y=.055)':>12} {'CBS_in(15)':>11} {'CBS_yp_pk':>10} {'CBS_u2_pk':>10} {'g_II+IV(.02)':>13}")
    for Re in [12055.0, 20000.0, 98190.0, 1e6, 1e8, 1e10, 1e12, 1e15, 1e20]:
        s_l = s_log(Y_l * Re)
        s_st = s_log(Y_star * Re)

        def eval_ph26(Y):
            yp = Y * Re
            uI = 14.8 * yp**(-0.75) + 94.4 * yp**(-1.0)
            Fy = s_log(yp)**2
            uII = (A_II * Fy / (alpha * F15)) * ((yp / beta)**(-alpha) - (lam_l_R * Re)**(-alpha))
            uIII = P1 - P_func(y_s / yp)
            uIV = D_IV * (Re**(-alpha)) * Fy
            return uI + uII + uIII + uIV

        def eval_cbs(yp):
            s = s_log(yp)
            uI = 14.8 * yp**(-0.75) + 94.4 * yp**(-1.0)
            uII = kappa * p1 * s * (1.0 - s / s_l)
            uIII = P1 - P_func(y_s / yp)
            uIV = I_IV_G * (s / s_st)**2
            return uI + uII + uIII + uIV

        ph02, ph055 = eval_ph26(0.02), eval_ph26(0.055)
        cbs02, cbs055 = eval_cbs(0.02 * Re), eval_cbs(0.055 * Re)
        cbs_in = I_I_15 + kappa * p1 * F15 * (1.0 / s44 - 1.0 / s_l) + I_IV_G * F15 / (s_st**2)
        ygrid = np.geomspace(44.0, Y_l * Re, 1500)
        vals = eval_cbs(ygrid)
        imax = int(np.argmax(vals))
        yp_pk, u2_pk = float(ygrid[imax]), float(vals[imax])

        s02 = s_log(0.02 * Re)
        d1 = p1 * (1.0 - 2.0 * s02 / s_l) + (2.0 * I_IV_G / (kappa * s_st**2)) * s02
        d2 = -2.0 * p1 / (kappa * s_l) + 2.0 * I_IV_G / (kappa**2 * s_st**2)
        geff_24 = d2 / d1

        print(f"  {Re:10.3e} {ph02:12.4f} {ph055:13.4f} {cbs02:11.4f} {cbs055:12.4f} {cbs_in:11.4f} {yp_pk:10.1f} {u2_pk:10.4f} {geff_24:13.4f}")
        if Re == 1e20:
            assert abs(ph02 - P1) < 0.25 and abs(ph055 - P1) < 0.15
            cbs02_lim = P1 + I_IV_G + p1 * np.log(Y_l / 0.02)
            cbs055_lim = P1 + I_IV_G
            assert abs(cbs02 - cbs02_lim) < 0.30 and abs(cbs055 - cbs055_lim) < 0.15
            assert geff_24 < 0.05

    cbs_in_lim = I_I_15 + kappa * p1 * F15 / s44
    print(f"  Conditional CBS inner-peak finite limit (y+=15, Re_tau->inf): {cbs_in_lim:.4f}")
    print(f"  Conditional CBS outer limits (Re_tau->inf): Y=0.055 -> {P1 + I_IV_G:.4f}, Y=0.020 -> {P1 + I_IV_G + p1*np.log(Y_l/0.02):.4f}")
    print(f"  Conditional CBS mesolayer outer-peak asymptotic prefactor: sqrt(Y_l * exp(-(kappa*B+1))) = {np.sqrt(Y_l*np.exp(-(kappa*B+1.0))):.5f} * Re_tau^(1/2)")

    # --- Part 1B: Apparent spectral slope & power-law ridge inner-peak obstruction ---
    lams = np.geomspace(1e3, 1e4, 100)
    slope_log, _ = np.polyfit(np.log(lams), np.log(1.0 / (s_log(beta * lams)**2)), 1)
    alpha_eff_log = -slope_log
    slope_dns, _ = np.polyfit(np.log(lams), np.log(1.0 / np.interp(beta * lams, yp_grid, F_grid)), 1)
    alpha_eff_dns = -slope_dns
    print(f"\n[1B] Zero-exponent Bradshaw spectral slope -d ln[1/F(beta*lam+)] / d ln lam+ on [1e3, 1e4]:")
    print(f"  Log-law F: alpha_eff = {alpha_eff_log:.4f}; DNS F (Case G): alpha_eff = {alpha_eff_dns:.4f}")
    assert 0.20 < alpha_eff_log < 0.26 and 0.20 < alpha_eff_dns < 0.26

    print("\n  Conditional inner-peak turnover under pure power-law ridge S_inf(Lam) = c*Lam^(1/4):")
    vals_pow = []
    for Re in [1e4, 1e5, 1e6, 1e9, 1e12]:
        u_lo = lam_s / Re
        I_num, _ = quad(lambda u: (u**(0.25 - 1.0)) / (s_log(beta * u * Re)**2), u_lo, lam_l_R, limit=200)
        I_asymp = (kappa**2) * (lam_l_R**0.25) / (0.25 * (np.log(Re)**2))
        vals_pow.append(I_num)
        print(f"    Re={Re:7.0e}: int_(lam_s/Re)^0.5 u^(-3/4)/F(beta u Re) du = {I_num:.5e} (asymp {I_asymp:.5e})")
    assert all(vals_pow[i+1] < vals_pow[i] for i in range(1, len(vals_pow)-1)), "Power-law ridge must decay for Re_tau >= 1e5"

    # --- Part 1C: Complete DNS ridge analysis on Pirozzoli (2024) pipe spectra (Point 1) ---
    print("\n[1C] Complete DNS ridge analysis on Pirozzoli (2024) pipe spectra (Re_tau = 496..12055):")
    print("  (i) Fixed inner stations y_e+ = 50, 100, 200, 400 (FIXED moderate lam+ = 455..3636;")
    print("      probes inner limit Lam->0 at fixed lam+, NOT the PC-2427 limit lam+->inf then Lam->0+):")
    for st, lam_p in [("yp50", 454.5), ("yp100", 909.1), ("yp200", 1818.2), ("yp400", 3636.4)]:
        arr = np.array(PIRO_RIDGE_INNER[st])
        sub = arr[arr[:, 1] <= 0.11]
        Sr = sub[:, 2]
        Y_span = sub[0, 1] / sub[-1, 1]
        expected_bd_drop = 1.0 - Y_span**(-0.25)
        actual_rel_std = np.std(Sr) / np.mean(Sr)
        print(f"    Fixed {st:5s} (lam+={lam_p:6.1f}): Re_tau {sub[0,0]:5.0f}->{sub[-1,0]:5.0f} (Y_e {sub[0,1]:.4f}->{sub[-1,1]:.4f}, {Y_span:4.1f}x): S_ridge = {np.round(Sr,3)} (rel std {100*actual_rel_std:.2f}%, vs naive Lam^(1/4) drop {100*expected_bd_drop:.1f}%)")
        if st in ("yp50", "yp100", "yp200"):
            assert actual_rel_std < 0.04

    print("\n  (ii) Fixed outer stations Y_e = 0.10 (Lambda = lam/R = 0.909; actively using PIRO_RIDGE_OUTER_01)")
    print("       and Y_e = 0.20, 0.30 (Lambda = 1.818, 2.727):")
    s01_vals = [row[1] for row in PIRO_RIDGE_OUTER_01]
    for (Re, S01, S15_01, f15, f01), (_, S02, S03) in zip(PIRO_RIDGE_OUTER_01, PIRO_RIDGE_OUTER_02_03):
        lam_p_01 = (0.10 / beta) * Re
        brad_01 = S15_01 * f01 / f15
        print(f"    Re={Re:7.1f} (lam+={lam_p_01:7.1f} at 0.1R): S_ridge(0.1R)={S01:.4f} [S(15)*F(0.1R)/F(15)={brad_01:.4f}] | S_ridge(0.2R)={S02:.4f} | S_ridge(0.3R)={S03:.4f}")
    rise_01_total = (s01_vals[-1] - s01_vals[0]) / s01_vals[0]
    rise_01_6k12k = (s01_vals[-1] - s01_vals[-2]) / s01_vals[-2]
    print(f"    => At fixed Lambda = 0.909, S_ridge RISES from {s01_vals[0]:.3f} to {s01_vals[-1]:.3f} ({100*rise_01_total:+.1f}% overall; {100*rise_01_6k12k:+.1f}% from Re_tau=6006 to 12055)!")
    assert s01_vals[0] < 1.35 and s01_vals[-1] > 2.15 and rise_01_total > 0.60

    print("\n  (iii) Along the ridge at Re_tau = 12054.5 (variation across Lambda = lam/R = 0.038..1.57):")
    ReG = 12054.5
    for lv, ye, Sr, S15, Fe, f15 in PIRO12K_FIXED_LAM:
        Lam = lv / ReG
        pred = S15 * Fe / f15
        rel_diff = (pred - Sr) / Sr
        print(f"    lam+={lv:5d} (Lambda={Lam:.4f}, y_e+={ye:6.1f}): S_ridge={Sr:.4f} | Brad S(15)*F(y_e)/F(15)={pred:.4f} ({100*rel_diff:+.2f}%)")
    # Effective local power-law slope of S_ridge over Lambda = 0.075..0.30 at Re_tau=12054.5
    lam_lo_12k, sr_lo_12k = PIRO12K_FIXED_LAM[1][0], PIRO12K_FIXED_LAM[1][2]  # lam+=902 (Lam=0.0748), S=1.3551
    lam_hi_12k, sr_hi_12k = PIRO12K_FIXED_LAM[3][0], PIRO12K_FIXED_LAM[3][2]  # lam+=3607 (Lam=0.2992), S=1.8174
    slope_ridge_12k = np.log(sr_hi_12k / sr_lo_12k) / np.log(lam_hi_12k / lam_lo_12k)
    sr_ycut_lo = PIRO_RIDGE_INNER["yp100"][-1][2]  # 1.3459 at Lam=0.0754
    sr_ycut_hi = PIRO_RIDGE_INNER["yp400"][-1][2]  # 1.8091 at Lam=0.3017
    slope_ycut_12k = np.log(sr_ycut_hi / sr_ycut_lo) / np.log(4.0)
    print(f"    => Over Lambda = 0.075..0.30 at Re_tau=12055, S_ridge rises {sr_lo_12k:.3f} -> {sr_hi_12k:.3f} ({100*(sr_hi_12k/sr_lo_12k - 1):+.1f}%, local slope d ln S/d ln Lam = {slope_ridge_12k:+.4f}; y-cut slope = {slope_ycut_12k:+.4f}).")
    assert 0.20 < slope_ridge_12k < 0.23 and 0.20 < slope_ycut_12k < 0.23

    print("\n  (iv) Fixed-Lambda cross-Re_tau test (Re_tau = 6006 -> 12055, doubling lam+ at MATCHED Lambda):")
    matched_pairs = [
        (0.0755, PIRO_RIDGE_INNER["yp50"][-2][2],  PIRO_RIDGE_INNER["yp100"][-1][2], "yp50@6k -> yp100@12k"),
        (0.1511, PIRO_RIDGE_INNER["yp100"][-2][2], PIRO_RIDGE_INNER["yp200"][-1][2], "yp100@6k -> yp200@12k"),
        (0.3022, PIRO_RIDGE_INNER["yp200"][-2][2], PIRO_RIDGE_INNER["yp400"][-1][2], "yp200@6k -> yp400@12k"),
        (0.9091, PIRO_RIDGE_OUTER_01[-2][1],       PIRO_RIDGE_OUTER_01[-1][1],       "yR0.1@6k -> yR0.1@12k"),
    ]
    for Lam, s6k, s12k, desc in matched_pairs:
        pct = 100.0 * (s12k - s6k) / s6k
        print(f"    Lambda={Lam:.4f} ({desc:22s}): S_ridge(6k)={s6k:.4f} -> S_ridge(12k)={s12k:.4f} ({pct:+.1f}%)")
    print("    => DNS up to Re_tau=12055 has NOT converged to a constant small-Lambda plateau S_inf(0+).")

    # --- Part 1D: Honest parameter-accounted CBS vs PH26 profile & Region II/IV tests (Point 2) ---
    print("\n[1D] Honest input-accounted CBS vs PH26 tests (in-sample AND cross-Re_tau):")
    print("  Input audit relative to PH26:")
    print("    Shared PH26-calibrated inputs: Region I (0.129, 14.8, 94.4, 0.86), Region III (A_III=4.8, q=1/3 => S0=p(1)=1.60), cutoffs (beta=0.11, lam_s+=400, lam_l/R=0.5).")
    print("    Eliminated relative to PH26:   2 Region II parameters (A=3.37, alpha=0.18).")
    print("    Replaced (NOT eliminated):     1 Region IV parameter (D=0.025) replaced by 1 outer Region IV integral I_IV(Y*=0.10).")

    # Region II & Region IV tests at y+=15 across Re_tau = 1132..12055
    print("\n  Region II & Region IV at y+=15 across Cases C-G (using S0=p(1)=1.60 and cross-Re_tau I_IV_F=3.0303):")
    max_err_160, max_err_155 = 0.0, 0.0
    for tag, Re, I1, I2, I4_15, u2_15, f15, f01, cbs_u, I4_01 in PIRO_YP15_BUDGET[1:]:
        pred_II_160 = 1.60 * cbs_u
        pred_II_155 = 1.55 * cbs_u
        e160 = (pred_II_160 - I2) / I2
        e155 = (pred_II_155 - I2) / I2
        max_err_160 = max(max_err_160, abs(e160))
        max_err_155 = max(max_err_155, abs(e155))
        pred_IV_F = I_IV_F * f15 / f01
        pred_IV_ph = D_IV * (Re**(-alpha)) * f15
        print(f"    Re={Re:7.1f}: I_II DNS={I2:.4f} CBS(1.60)={pred_II_160:.4f}({100*e160:+.1f}%) | I_IV(0.1R)={I4_01:.4f} | I_IV(15) DNS={I4_15:.4f} CBS(I_IV_F)={pred_IV_F:.4f}({100*(pred_IV_F-I4_15)/I4_15:+.1f}%) PH26={pred_IV_ph:.4f}({100*(pred_IV_ph-I4_15)/I4_15:+.1f}%)")
    assert max_err_160 < 0.085 and max_err_155 < 0.05

    # Region IV Bradshaw constancy I_IV(y+)/F(y+) across 2 decades at Re_tau=12054.5
    iv_ratios = [row[5] / row[7] for row in PIRO12K_STATIONS[:6]]
    rel_spread = (max(iv_ratios) - min(iv_ratios)) / np.mean(iv_ratios)
    print(f"\n  Case G (Re_tau=12055) Bradshaw ratio I_IV(y+)/F(y+) for y+=15..1205 (Y=0.0012..0.10):")
    print(f"    ratios = {[round(x, 5) for x in iv_ratios]} (mean={np.mean(iv_ratios):.5f}, full spread={100*rel_spread:.1f}%)")
    assert rel_spread < 0.10

    # Profile comparisons on Case G (Re_tau = 12054.5): In-sample vs Cross-Re_tau vs Analytical log F vs PH26
    print("\n  Case G (Re_tau=12054.5) wall-normal profile comparison (y+=15..1205; NOT independent of PH26 Reg I/III & S0):")
    def eval_case_G_profile(I_IV_val, use_logF=False, is_ph26=False):
        errs, errs_50 = [], []
        rows_out = []
        for st, yp, dI1, dI2, dI3, dI4, u2_d, Fy_dns in PIRO12K_STATIONS[:6]:
            Fy = (s_log(yp)**2) if (use_logF and yp >= 50.0) else Fy_dns
            F01_use = (s_log(1205.45)**2) if use_logF else F01
            fI = 0.129 * yp**2
            fO = 14.8 * yp**(-0.75) + 94.4 * yp**(-1.0)
            ph_I = (fI**(-0.86) + fO**(-0.86))**(-1.0 / 0.86)
            if yp < y_s:
                ph_III = 0.0
            elif yp <= Y_l * 12054.5:
                ph_III = P1 - P_func(y_s / yp)
            else:
                ph_III = P_func(Y_l * 12054.5 / yp) - P_func(y_s / yp)

            if is_ph26:
                if yp < y_s:
                    uII = (A_II * Fy / (alpha * F15)) * (lam_s**(-alpha) - (lam_l_R * 12054.5)**(-alpha))
                elif yp <= Y_l * 12054.5:
                    uII = (A_II * Fy / (alpha * F15)) * ((yp / beta)**(-alpha) - (lam_l_R * 12054.5)**(-alpha))
                else:
                    uII = 0.0
                uIV = D_IV * (12054.5**(-alpha)) * Fy
            else:
                lam_lo = max(lam_s, yp / beta)
                if lam_lo < lam_l_R * 12054.5:
                    lg = np.geomspace(lam_lo, lam_l_R * 12054.5, 400)
                    Fe_g = (s_log(beta * lg)**2) if use_logF else np.interp(beta * lg, yp_grid, F_grid)
                    uII = p1 * Fy * float(np.trapezoid(1.0 / Fe_g, np.log(lg)))
                else:
                    uII = 0.0
                uIV = I_IV_val * Fy / F01_use

            tot = ph_I + uII + ph_III + uIV
            errs.append(tot - u2_d)
            if yp >= 50.0:
                errs_50.append(tot - u2_d)
            rows_out.append((st, yp, u2_d, tot, tot - u2_d))
        return float(np.sqrt(np.mean(np.array(errs)**2))), float(np.sqrt(np.mean(np.array(errs_50)**2))), rows_out

    rmse_in, rmse_in_50, rows_in = eval_case_G_profile(I_IV_G, use_logF=False, is_ph26=False)
    rmse_F, rmse_F_50, rows_F = eval_case_G_profile(I_IV_F, use_logF=False, is_ph26=False)
    rmse_E, rmse_E_50, _ = eval_case_G_profile(I_IV_E, use_logF=False, is_ph26=False)
    rmse_Flog, rmse_Flog_50, _ = eval_case_G_profile(I_IV_F, use_logF=True, is_ph26=False)
    rmse_ph, rmse_ph_50, rows_ph = eval_case_G_profile(None, use_logF=False, is_ph26=True)

    for (st, yp, u2_d, tot_in, err_in), (_, _, _, tot_F, err_F), (_, _, _, tot_ph, err_ph) in zip(rows_in, rows_F, rows_ph):
        print(f"    {st:6s} (y+={yp:6.1f}): DNS={u2_d:.3f} | CBS_inSample={tot_in:.3f}({err_in:+.3f}) | CBS_crossReF={tot_F:.3f}({err_F:+.3f}) | PH26={tot_ph:.3f}({err_ph:+.3f})")
    print(f"    RMSE(y+=15..1205) / RMSE(50..1205):")
    print(f"      CBS in-sample    (I_IV_G=3.0383, DNS F):             {rmse_in:.4f} / {rmse_in_50:.4f}")
    print(f"      CBS cross-Re_tau (I_IV_F=3.0303, DNS F):             {rmse_F:.4f} / {rmse_F_50:.4f}")
    print(f"      CBS cross-Re_tau (I_IV_E=2.9732, DNS F):             {rmse_E:.4f} / {rmse_E_50:.4f}")
    print(f"      CBS cross-Re_tau (I_IV_F=3.0303, log F on y+>=50):   {rmse_Flog:.4f} / {rmse_Flog_50:.4f}")
    print(f"      PH26             (A=3.37, alpha=0.18, D=0.025):      {rmse_ph:.4f} / {rmse_ph_50:.4f}")
    assert abs(rmse_in - 0.2077) < 0.002 and abs(rmse_ph - 0.1588) < 0.002 and rmse_F < 0.22

    # Also cross-check Case F (Re_tau = 6006.4) using Case E's I_IV_E vs in-sample I_IV_F vs PH26
    F15F = PIRO6K_STATIONS[0][3]
    F01F = PIRO6K_STATIONS[-1][3]
    errs_6k_E, errs_6k_F, errs_6k_ph = [], [], []
    for st, yp, u2_d, Fy, u_int in PIRO6K_STATIONS:
        fI = 0.129 * yp**2
        fO = 14.8 * yp**(-0.75) + 94.4 * yp**(-1.0)
        ph_I = (fI**(-0.86) + fO**(-0.86))**(-1.0 / 0.86)
        if yp < y_s:
            ph_III = 0.0
            ph_II = (A_II * Fy / (alpha * F15F)) * (lam_s**(-alpha) - (lam_l_R * 6006.4)**(-alpha))
        elif yp <= Y_l * 6006.4:
            ph_III = P1 - P_func(y_s / yp)
            ph_II = (A_II * Fy / (alpha * F15F)) * ((yp / beta)**(-alpha) - (lam_l_R * 6006.4)**(-alpha))
        else:
            ph_III = P_func(Y_l * 6006.4 / yp) - P_func(y_s / yp)
            ph_II = 0.0
        ph_IV = D_IV * (6006.4**(-alpha)) * Fy
        cbs_II = p1 * Fy * u_int
        errs_6k_E.append(ph_I + cbs_II + ph_III + I_IV_E * Fy / F01F - u2_d)
        errs_6k_F.append(ph_I + cbs_II + ph_III + I_IV_F * Fy / F01F - u2_d)
        errs_6k_ph.append(ph_I + ph_II + ph_III + ph_IV - u2_d)
    r6E = float(np.sqrt(np.mean(np.array(errs_6k_E)**2)))
    r6F = float(np.sqrt(np.mean(np.array(errs_6k_F)**2)))
    r6p = float(np.sqrt(np.mean(np.array(errs_6k_ph)**2)))
    print(f"    Case F (Re_tau=6006) RMSE(y+=15..601): CBS(I_IV_E)={r6E:.4f} | CBS(I_IV_F, in-sample)={r6F:.4f} | PH26={r6p:.4f}")
    assert r6E < 0.22 and r6F < 0.22


def verify_theorem_2():
    print("\n" + "=" * 78)
    print("THEOREM 2: CUMULANT STOKES-LAYER EXTENSION & LYAPUNOV/HOLDER CONSTRAINTS")
    print("=" * 78)

    kappa, B = 0.387, 4.53
    beta, Y_l = 0.11, 0.055
    def s_log(yp): return np.log(yp) / kappa + B + 1.0 / kappa

    print("\n[2A] Exact cumulant Bradshaw-Stokes integral kappa_{2q,II}(y+, Re_tau):")
    Re_test = 1e6
    Y_test = 0.02
    yp_test = Y_test * Re_test
    s_y = s_log(yp_test)
    s_l = s_log(Y_l * Re_test)
    L_Re = kappa * s_l
    u_ln = np.log(Y_l / Y_test)
    for q in range(1, 6):
        num_int, _ = quad(lambda t: (s_y / s_log(beta * np.exp(t)))**(2 * q),
                          np.log(yp_test / beta), np.log(Y_l * Re_test / beta), epsrel=1e-12)
        closed_form = (kappa / (2 * q - 1)) * s_y * (1.0 - (s_y / s_l)**(2 * q - 1))
        asymp_2term = u_ln * (1.0 - q * u_ln / L_Re)
        rel_err = abs(num_int - closed_form) / closed_form
        pk_exp = (2.0 * q)**(-1.0 / (2 * q - 1))
        print(f"  q={q}: numeric={num_int:.10f}, closed={closed_form:.10f} (rel err={rel_err:.2e}) | 2-term asymp={asymp_2term:.6f} | peak exp={pk_exp:.4f}")
        assert rel_err < 1e-11

    print("\n  Exact Oberlack/Hoyas 10k channel DNS central moments & cumulants (Re_tau=10049.3):")
    print(f"  {'Y':>7} {'y+':>7} {'M1':>7} {'M2':>7} {'M3':>7} {'K=c4/c2^2':>10} {'k4/k2^2':>9} {'k4':>9}")
    for row in HOYAS10K_RAW:
        Y, yp, m1, m2, m3, m4, m5, m6 = row
        c2 = m2 - m1**2
        c4 = m4 - 4*m3*m1 + 6*m2*m1**2 - 3*m1**4
        c6 = m6 - 6*m5*m1 + 15*m4*m1**2 - 20*m3*m1**3 + 15*m2*m1**4 - 5*m1**6
        M1, M2, M3 = c2, c4**0.5, c6**(1.0 / 3.0)
        K = c4 / (c2**2)
        k4 = c4 - 3.0 * c2**2
        assert M1 <= M2 <= M3
        d2L = 3.0 * np.log(M3) - 4.0 * np.log(M2) + 1.0 * np.log(M1)
        assert d2L >= -1e-12
        print(f"  {Y:7.4f} {yp:7.1f} {M1:7.3f} {M2:7.3f} {M3:7.3f} {K:10.4f} {k4/c2**2:9.4f} {k4:9.2f}")

    print("\n[2B] Published CS2025 (PNAS 2025 / arXiv:2406.18711v2) moment parameter audits:")
    tbl_A = np.array([1.19, 2.06, 2.93, 3.81, 4.68])
    gauss_fac = np.array([float(np.prod(np.arange(1, 2*q, 2)))**(1.0/q) for q in range(1, 6)])
    max_tbl_gauss_diff = np.max(np.abs(tbl_A / tbl_A[0] - gauss_fac) / gauss_fac)
    print(f"  CS2025 TBL A_q/A_1 = {np.round(tbl_A/tbl_A[0], 4)} vs Gaussian [(2q-1)!!]^(1/q) = {np.round(gauss_fac, 4)} (max rel diff = {100*max_tbl_gauss_diff:.2f}%)")
    assert max_tbl_gauss_diff < 0.002

    pipe_A = np.array([1.25, 1.98, 2.60, 3.70])
    print(f"  CS2025 Pipe A_q (q=1,2,3,5): (A_2/A_1)^2 = {(pipe_A[1]/pipe_A[0])**2:.4f} (sub-Gaussian)")

    tbl_a = np.array([9.7, 15.2, 20.2, 25.2, 29.5])
    tbl_b = np.array([9.3, 14.1, 17.9, 22.0, 25.0])
    pipe_a = np.array([10.2, 16.0, 21.0, 31.0])
    pipe_b = np.array([9.8, 15.0, 19.0, 26.8])
    r_tbl = tbl_b / tbl_a
    r_pipe = pipe_b / pipe_a
    print(f"  CS2025 beta_q/alpha_q (must be constant if M_q/M_1=const_q):")
    print(f"    TBL  (q=1..5):    {np.round(r_tbl, 4)} (strictly decreasing by {100*(r_tbl[0]-r_tbl[-1])/r_tbl[0]:.1f}%)")
    print(f"    Pipe (q=1,2,3,5): {np.round(r_pipe, 4)} (strictly decreasing by {100*(r_pipe[0]-r_pipe[-1])/r_pipe[0]:.1f}%)")
    assert np.all(np.diff(r_tbl) < 0) and np.all(np.diff(r_pipe) < 0)
    for q_idx in [1, 2, 3]:
        q = q_idx + 1
        d2 = (q + 1) * np.log(tbl_a[q_idx + 1]) - 2 * q * np.log(tbl_a[q_idx]) + (q - 1) * np.log(tbl_a[q_idx - 1])
        assert d2 > 0


def verify_theorem_3():
    print("\n" + "=" * 78)
    print("THEOREM 3: EXACT LAMBERT-W INVERSION, REALIZABILITY & ZERO-DENSITY OBSTRUCTION")
    print("=" * 78)

    mu, sigma = 5.5, 5.0
    a = mu / sigma  # 1.1

    def hankel_det_exact(seq, n, shift=0):
        A = [[Fraction(seq[i + j + shift]) for j in range(n)] for i in range(n)]
        det = Fraction(1)
        for k in range(n):
            piv = next(i for i in range(k, n) if A[i][k] != 0)
            if piv != k:
                A[k], A[piv] = A[piv], A[k]
                det = -det
            det *= A[k][k]
            for i in range(k + 1, n):
                fac = A[i][k] / A[k][k]
                for j in range(k, n):
                    A[i][j] -= fac * A[k][j]
        return det

    m_exact = [(Fraction(11, 2) + Fraction(5, 1) * q)**q for q in range(21)]
    for n in range(1, 11):
        assert hankel_det_exact(m_exact, n, 0) > 0
        assert hankel_det_exact(m_exact, n, 1) > 0
    print("\n[3A] Exact rational Stieltjes Hankel determinants H_n > 0 and H_n^(1) > 0 verified for all n = 1..10.")

    rs = np.geomspace(1.0 / np.e + 1e-5, 1e4, 400)
    imW = np.imag(lambertw(-rs + 1e-12j, k=0))
    assert float(imW.min()) > 0.0
    print(f"  Pick / Bernstein check: min Im W_0(-r + i0) on r in (1/e, 1e4] = {imW.min():.5e} > 0.")

    def p_a_exact(u, a_val=1.1):
        def integrand(th):
            if th < 1e-12 or th > np.pi - 1e-12:
                return 0.0
            s = np.sin(th)
            c = np.cos(th)
            xw = th * c / s
            if -xw > 700.0:
                return 0.0
            z = (th / s) * np.exp(-xw)
            arg = -u * z + (a_val - 1.0) * xw
            if arg < -700.0:
                return 0.0
            amp = np.exp(arg)
            phase = (a_val - 1.0) * th
            return (amp / np.pi) * (np.cos(phase) + (c / s - th / (s * s)) * np.sin(phase))
        res, _ = quad(integrand, 0.0, np.pi, limit=400, epsabs=1e-14, epsrel=1e-12)
        return res

    def p_S_lqng(v):
        if v == 0.0:
            return 0.0
        return abs(v) * p_a_exact((v * v) / sigma, a) / sigma

    print("\n[3B] Exact moment verification of conformal integral p_a(u) against (a + q)^q:")
    for q in range(6):
        m_num, _ = quad(lambda u: (u**q) * p_a_exact(u, a), 0.0, 220.0, limit=200, epsrel=1e-10)
        m_ref = (a + q)**q
        rel_err = abs(m_num - m_ref) / m_ref
        print(f"  q={q}: int u^q p_a(u) du = {m_num:14.8f}, exact = {m_ref:14.8f}, rel_err = {rel_err:.2e}")
        assert rel_err < 1e-10

    res_opt = minimize_scalar(lambda v: -p_S_lqng(v), bounds=(0.5, 5.0), method="bounded")
    v_peak = float(res_opt.x)
    p_peak = float(-res_opt.fun)
    print(f"\n[3C] Unique symmetrized velocity PDF p_S(v) for CS2025 (mu=5.5, sigma=5, a=1.1):")
    print(f"  Bimodal twin peaks at v = +/-{v_peak:.5f} (p_S = {p_peak:.6f}); p_S(0) = 0 identically!")
    assert abs(v_peak - 2.03734) < 1e-4 and abs(p_peak - 0.130237) < 1e-4

    for v in [0.01, 0.10, 1.0, v_peak, 5.0, 8.0, 12.0]:
        ps = p_S_lqng(v)
        gtail = (np.exp(a) / np.sqrt(2.0 * np.pi * sigma * np.e)) * np.exp(-v * v / (sigma * np.e))
        print(f"  v={v:6.3f}: p_S(v) = {ps:.6e}, Gaussian tail = {gtail:.6e}, ratio = {ps/gtail:.5f}")
    assert abs(p_S_lqng(12.0) / ((np.exp(a) / np.sqrt(2*np.pi*sigma*np.e)) * np.exp(-144.0/(sigma*np.e))) - 0.953) < 0.01

    tor_inner = TORROJA6500_SLICE[:6]  # y/d99 = 0.0076..0.2988
    p0_ratios = tor_inner[:, 4] / tor_inner[:, 5]
    print(f"  Torroja TBL Re_theta=6500 DNS p(0)/p_max on y+=15..y/d99=0.30: min={p0_ratios.min():.4f}, max={p0_ratios.max():.4f} (unimodal near u'=0)")
    assert p0_ratios.min() > 0.98

    delta = 0.002
    prob_num, _ = quad(lambda u: p_a_exact(u, a), 0.0, (delta**2) / sigma, limit=200)
    taub = ((delta**2 / sigma)**a) * (np.log(sigma / delta**2))**(a - 1.0) / gamma_fn(a + 1.0)
    print(f"  Small-delta Tauberian check (delta=0.002): P(|u+|<=delta)={prob_num:.4e}, Tauberian={taub:.4e}, P/(2*delta)={prob_num/(2*delta):.4e} -> 0")
    assert prob_num / (2.0 * delta) < 1e-4


def verify_theorem_4():
    print("\n" + "=" * 78)
    print("THEOREM 4: GEOMETRY DIFFERENTIATION — EXACT TWO-STATE LTV & LINEAR MVP")
    print("=" * 78)

    # --- Part 4A: Exact Law of Total Variance, model-dependent proxy diagnosis, & self-consistent bounds ---
    print("\n[4A] Exact two-state Law of Total Variance on Torroja TBL Re_theta=6500 DNS:")
    print("  General exact identity (allows sigma_NT^2 >= 0 and U_NT(Y) != U_inf):")
    print("    M1 = gI * sigma_T^2 + (1 - gI) * sigma_NT^2 + ((1 - gI)/gI) * (U_NT - U)^2")
    print("  Model-free bound holds for U_NT(Y): gI >= (U_NT - U)^2 / ((U_NT - U)^2 + M1), and V_jump/M1 <= 1 ALWAYS.")
    print("  Replacing U_NT -> U_inf is a MODEL ASSUMPTION (quiescent freestream; Eq. for q>=2 also assumes u'_NT=0).\n")

    print("  Direct DNS evidence of nonzero irrotational fluctuations (sigma_NT^2 > 0) in Re_theta.6500.prof:")
    print(f"  {'y/d99':>6} {'U+':>8} {'u_rms+':>8} {'v_rms+':>8} {'-<uv>+':>11} {'omega_rms+':>11}")
    for yd, Um, urms, vrms, uv, om in TORROJA6500_OUTER_IRROT:
        print(f"  {yd:6.3f} {Um:8.4f} {urms:8.5f} {vrms:8.5f} {uv:11.3e} {om:11.3e}")
    # Confirm nonzero irrotational velocity rms at y/d99=1.50 despite negligible shear stress & vorticity
    assert TORROJA6500_OUTER_IRROT[5][2] > 0.06 and abs(TORROJA6500_OUTER_IRROT[5][4]) < 1e-4

    print("\n  Outer-region jump-variance audit (y/d99 = 0.10..1.003):")
    print("    Proxy A (INCONSISTENT at y/d99>=0.90): U_NT = U_inf + borrowed Chauhan fit (d_c/d99=1.25)")
    print("    Proxy B (self-consistent, <1 everywhere): U_NT = U_mode(DNS) + Chauhan fit (d_c/d99=1.25)")
    print("    Proxy C (self-consistent, <1 everywhere): U_NT = U_inf + adjusted scale (d_c/d99=1.35)")
    print(f"  {'y/d99':>6} {'Uinf-U':>7} {'Umode-U':>8} {'M1':>6} {'gMin_inf':>9} {'gCh(1.25)':>10} {'JV/M1(A)':>15} {'JV/M1(B)':>9} {'gCh(1.35)':>10} {'JV/M1(C)':>9}")
    max_jv_B, max_jv_C = 0.0, 0.0
    inconsistent_flags = 0
    for row in TORROJA6500_SLICE[3:]:  # y/d99 = 0.10..1.003
        yd, yp, Um, Umode, p0, pm, sk, M1, M2, M3, M4, M5 = row
        du_inf = TORROJA6500_UINF - Um
        du_mode = max(0.0, Umode - Um)
        gmin_inf = (du_inf**2) / (du_inf**2 + M1)
        g125 = 0.5 * erfc((yd / 1.25 - 0.69) / (np.sqrt(2.0) * 0.11))
        g135 = 0.5 * erfc((yd / 1.35 - 0.69) / (np.sqrt(2.0) * 0.11))
        jv_A = (((1.0 - g125) / max(g125, 1e-12)) * du_inf**2) / M1
        jv_B = (((1.0 - g125) / max(g125, 1e-12)) * du_mode**2) / M1
        jv_C = (((1.0 - g135) / max(g135, 1e-12)) * du_inf**2) / M1
        max_jv_B = max(max_jv_B, jv_B)
        max_jv_C = max(max_jv_C, jv_C)
        flag = " (!>1)" if jv_A > 1.0 else ""
        if jv_A > 1.0:
            inconsistent_flags += 1
        print(f"  {yd:6.3f} {du_inf:7.3f} {du_mode:8.3f} {M1:6.3f} {gmin_inf:9.4f} {g125:10.4f} {jv_A:9.4f}{flag:6s} {jv_B:9.4f} {g135:10.4f} {jv_C:9.4f}")
        if yd <= 0.30:
            assert 1.0 - g125 < 1e-4 and jv_A < 3e-4
        if 0.49 <= yd <= 0.51:
            assert 0.02 < jv_A < 0.03 and jv_C < 0.015
        if 0.59 <= yd <= 0.61:
            assert 0.10 < jv_A < 0.12 and jv_C < 0.06
    assert inconsistent_flags == 2, "Proxy A must flag the exact 2 impossible >1 ratios at y/d99=0.90, 1.00"
    assert max_jv_B < 0.60 and max_jv_C < 0.60, "Self-consistent proxies B and C must stay strictly < 1 everywhere"
    print(f"  => At y/d99 = 0.50-0.60, jump variance is only 2.3%-10.9% (Proxy A) or 1.0%-4.9% (Proxy C) — NOT dominant!")
    print(f"  => Proxy A exceeds 1.0 at y/d99=0.90 (1.032) and 1.00 (1.393), diagnosing mismatch of U_NT=U_inf + borrowed d_c=1.25*d99.")
    print(f"  => Self-consistent proxies stay strictly < 1 everywhere (max Proxy B = {max_jv_B:.4f}, max Proxy C = {max_jv_C:.4f}).")

    gI_025 = 0.5 * erfc((0.25 - 0.69) / (np.sqrt(2.0) * 0.11))
    print(f"  Super-exponential overlap bound: 1 - gamma_I(Y_c=0.25) = {1.0 - gI_025:.3e} (drops out as Y->0)")
    assert 1.0 - gI_025 < 5e-5

    # --- Part 4B: Monkewitz-Nagib linear MVP S_lin*Y in Bradshaw's F(y+) ---
    print("\n[4B] Monkewitz-Nagib linear MVP term S_lin*Y in Bradshaw's F(y+) (Pipe vs Channel vs ZPG TBL):")
    kappa, B, beta, Y_l, S0 = 0.387, 4.53, 0.11, 0.055, 1.60
    Re = 12054.5
    geffs = {}
    for name, Slin in [("ZPG TBL (S_lin=0.00)", 0.0), ("Channel (S_lin=1.14)", 1.1368), ("Pipe (S_lin=2.71)", 2.7051)]:
        def eval_M(Y):
            lams = np.geomspace(Y / beta, Y_l / beta, 400)
            def Fl(yo): return (np.log(yo * Re) / kappa + B + 1.0 / kappa + 2.0 * Slin * yo)**2
            return S0 * Fl(Y) * float(np.trapezoid(1.0 / Fl(beta * lams), np.log(lams)))
        dt = 1e-3
        g_list = []
        for Y0 in [0.02, 0.04]:
            fm, f0, fp = eval_M(Y0 * np.exp(-dt)), eval_M(Y0), eval_M(Y0 * np.exp(dt))
            g_list.append(((fp - 2 * f0 + fm) / dt**2) / ((fp - fm) / (2 * dt)))
        geffs[name] = g_list
        print(f"  {name:22s}: M_II(0.02)={eval_M(0.02):.4f}, g_eff(0.02)={g_list[0]:.4f}, g_eff(0.04)={g_list[1]:.4f}")
    assert abs(geffs["Pipe (S_lin=2.71)"][1] - geffs["ZPG TBL (S_lin=0.00)"][1]) < 0.015


def verify_theorem_5():
    print("\n" + "=" * 78)
    print("THEOREM 5: DISTINGUISHED-LIMIT OBSTRUCTION IN CHEN & SREENIVASAN (2026) KH")
    print("=" * 78)

    def solve_kh(sigma, g):
        M = np.array([[3.0, -1.0], [2.0, -2.0]])
        rhs = np.array([g, g + sigma])
        A, B = np.linalg.solve(M, rhs)
        assert abs(A - (g - sigma) / 4.0) < 1e-14
        assert abs(B - (-g - 3.0 * sigma) / 4.0) < 1e-14
        return A, B

    print("\n[5A] Consistent distinguished-limit exponents along y+ ~ Re_tau^sigma (sigma in [0, 1]):")
    print(f"  {'Regime':28s} {'sigma':>6} {'g(sigma)':>9} {'A_lead':>8} {'B_lead':>8} {'2A_sub':>8} {'B_sub':>8} {'2(A_sub-A_lead)':>16}")
    regimes = [
        ("Fixed inner y+",          0.00, -1.00),
        ("Lower overlap (s=0.25)",  0.25, -0.25),
        ("Mesolayer peak (s=0.50)", 0.50, -0.50),
        ("Upper overlap (s=0.75)",  0.75, -0.25),
        ("Fixed outer Y (PC-2427)", 1.00, -1.00),
    ]
    for name, sig, g in regimes:
        Al, Bl = solve_kh(sig, 0.0)
        As, Bs = solve_kh(sig, g)
        print(f"  {name:28s} {sig:6.2f} {g:9.2f} {Al:8.3f} {Bl:8.3f} {2*As:8.3f} {Bs:8.3f} {2*(As-Al):16.3f}")
        if sig in (0.0, 0.5, 0.75):
            assert abs(2.0 * As - (-0.5)) < 1e-12
        if sig == 1.0:
            assert abs(2.0 * As - (-1.0)) < 1e-12
        if sig > 0:
            assert abs(Al - (-sig / 4.0)) < 1e-12 and abs(Bl - (-3.0 * sig / 4.0)) < 1e-12

    A_cs, B_cs = solve_kh(0.0, -0.5)
    assert abs(A_cs - (-0.125)) < 1e-14 and abs(B_cs - 0.125) < 1e-14
    print(f"\n  CS2026 mixed-limit reproduction (sigma_visc=0, g=-1/2 from sigma_RS=1/2): A'={A_cs:.4f}, B'={B_cs:+.4f}, 2A'={2*A_cs:.4f}")

    kappa = 0.39
    Re_c = 12054.5
    yp_pk = np.sqrt(Re_c / kappa)
    defect_exact = 1.0 / (kappa * yp_pk) + yp_pk / Re_c
    defect_2 = 2.0 / np.sqrt(kappa * Re_c)
    assert abs(defect_exact - defect_2) < 1e-15
    print(f"  Exact Reynolds-stress peak defect at Re_tau=12054.5 (kappa=0.39): 2/sqrt(kappa*Re_tau) = {defect_exact:.5f} (CS2026 PDF Eq. 3.6 / HTML Eq. 9 omits factor 2 -> {defect_2/2:.5f})")

    print("\n[5B] Pirozzoli Case G (Re_tau=12054.5) exact TKE budget in overlap layer:")
    print(f"  {'Y':>7} {'y+':>7} {'1-<-uv>+':>10} {'eps+/P+':>8} {'|Dnu+|/P+':>11} {'1/y+':>10} {'eta+/y+':>9}")
    max_dnu_ratio = 0.0
    for Y, yp, uv, P, eps, Dnu in PIRO12K_TKE:
        eta_p = eps**(-0.25)
        r_dnu = abs(Dnu) / P
        if Y >= 0.009:
            max_dnu_ratio = max(max_dnu_ratio, r_dnu)
        print(f"  {Y:7.4f} {yp:7.1f} {1.0-uv:10.5f} {eps/P:8.4f} {r_dnu:11.3e} {1.0/yp:10.3e} {eta_p/yp:9.4f}")
    print(f"  Max |D_nu+|/P+ across overlap Y in [0.01, 0.30]: {max_dnu_ratio:.3e} (viscous diffusion negligible by >10^3x)")
    assert max_dnu_ratio < 1e-3


def main():
    t0 = time.time()
    warnings.filterwarnings("error")
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    verify_theorem_4()
    verify_theorem_5()
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL 5 THEOREM VERIFICATION SUITES PASSED CLEANLY WITH ZERO WARNINGS ({dt:.2f} s)")
    print("=" * 78)


if __name__ == "__main__":
    main()
