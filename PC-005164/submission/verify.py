#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons PC-5164 (PC-005164):
Dimensional scaling law alpha = d - 2 for the hyperuniformity exponent of ideal
maximally random jammed (MRJ) hypersphere packings.

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no numba, no network).
Verifies and asserts ALL analytical theorems, published EPS figure audits,
multi-dimension / multi-protocol ensemble model comparisons (d = 3, 4, 5, 6),
and live from-scratch strictly jammed packings in d = 3, 4, 5.
"""
import time
import numpy as np
from scipy.special import erfcx, gamma, jv, gammaincc
from scipy.optimize import brentq, curve_fit, minimize
from scipy.integrate import quad
from scipy.spatial import cKDTree
from scipy.stats import chi2 as chi2_dist


# =============================================================================
# Embedded Calibrated Published EPS Data from Maher, Jiao, & Torquato (2023)
# (arXiv:2311.06970, fig4b.eps, fig5b.eps, fig8b.eps; axis-calibrated to <0.5 px)
# =============================================================================
MAHER_EPS_DATA = {'fig5b_d=3, N=5k': {'d': 3, 'N': 5000, 'k0': 0.392667, 'kD': [0.53795, 0.92108, 1.32996, 1.7141, 2.05581, 2.41939, 2.79387, 3.15383, 3.51994, 3.89891, 4.26989, 4.64089, 5.02505, 5.37955, 5.73728, 6.11881, 6.47646, 6.85502, 7.22828, 7.59306, 7.97624, 8.34709, 8.73518, 9.07234, 9.45826], 'Sk': [0.00277, 0.003611, 0.005967, 0.007254, 0.008697, 0.010141, 0.011823, 0.014576, 0.017721, 0.022154, 0.029286, 0.039811, 0.056431, 0.083409, 0.132194, 0.231013, 0.451383, 1.042754, 2.477076, 3.764936, 2.808567, 1.54127, 0.932603, 0.657933, 0.526274]}, 'fig5b_d=4, N=10k': {'d': 4, 'N': 10000, 'k0': 0.691317, 'kD': [1.65666, 2.32067, 2.97966, 3.64198, 4.30235, 4.96828, 5.62966, 6.30703, 6.95966, 7.62187, 8.28411, 8.93594, 9.45826], 'Sk': [0.003713, 0.006957, 0.012502, 0.019001, 0.026934, 0.047068, 0.084581, 0.182224, 0.526274, 1.699429, 2.582981, 1.607166, 1.028303]}, 'fig5b_d=5, N=20k': {'d': 5, 'N': 20000, 'k0': 0.983413, 'kD': [2.34719, 3.28799, 4.23767, 5.17962, 6.11881, 7.03918, 8.00651, 8.93594, 9.45826], 'Sk': [0.004773, 0.012328, 0.025119, 0.0484, 0.116591, 0.341455, 1.26774, 2.037469, 1.498848]}, 'fig4b_d=4, N=25k': {'d': 4, 'N': 25000, 'k0': 0.550088, 'kD': [1.10141, 1.54441, 1.98692, 2.42906, 2.86721, 3.30968, 3.74803, 4.19063, 4.64089, 5.07437, 5.51307, 5.97062, 6.40457, 6.84819, 7.29923, 7.7305, 8.18725, 8.61587], 'Sk': [0.002336, 0.004112, 0.006327, 0.009734, 0.013268, 0.016021, 0.022737, 0.028203, 0.038962, 0.053826, 0.077426, 0.129155, 0.224325, 0.445782, 0.960409, 1.857829, 2.636651, 1.736865]}, 'fig4b_d=4, N=20k': {'d': 4, 'N': 20000, 'k0': 0.581647, 'kD': [1.49117, 2.09094, 2.69004, 3.28864, 3.88185, 4.4809, 5.07437, 5.6736, 6.28319, 6.87007, 7.46401, 8.05774, 8.671, 9.27161, 9.45073], 'Sk': [0.003844, 0.006499, 0.010696, 0.016238, 0.022737, 0.032268, 0.052396, 0.094756, 0.188302, 0.470451, 1.3815, 2.532263, 2.041463, 1.207456, 1.055339]}, 'fig4b_d=4, N=10k': {'d': 4, 'N': 10000, 'k0': 0.691317, 'kD': [1.65138, 2.31559, 2.97907, 3.64198, 4.29893, 4.96234, 5.63752, 6.28319, 6.95827, 7.60821, 8.29237, 8.95199, 9.45073], 'Sk': [0.003692, 0.006952, 0.012572, 0.01883, 0.027086, 0.047045, 0.083941, 0.183298, 0.52396, 1.690714, 2.566591, 1.602058, 1.013556]}, 'fig4b_d=4, N=5k': {'d': 4, 'N': 5000, 'k0': 0.822119, 'kD': [1.97428, 2.75956, 3.55024, 4.34025, 5.13952, 5.93266, 6.7184, 7.51177, 8.29237, 9.09588, 9.45073], 'Sk': [0.004224, 0.009224, 0.016458, 0.028203, 0.049649, 0.10273, 0.30576, 1.363022, 2.636651, 1.41921, 1.069645]}, 'fig8b_d=5, N=10k': {'d': 5, 'N': 10000, 'k0': 1.129645, 'kD': [2.70319, 3.78819, 4.86891, 5.94906, 7.02765, 7.55011], 'Sk': [0.006373, 0.019409, 0.041252, 0.091845, 0.321467, 0.659902]}, 'fig8b_d=5, N=20k': {'d': 5, 'N': 20000, 'k0': 0.983413, 'kD': [2.34696, 3.28898, 4.22729, 5.1651, 6.10155, 7.55011], 'Sk': [0.004881, 0.012346, 0.025343, 0.048526, 0.115828, 0.691243]}, 'fig8b_d=5, N=50k': {'d': 5, 'N': 50000, 'k0': 0.818743, 'kD': [1.95764, 2.74339, 3.52605, 4.30829, 5.0894, 5.87426, 6.6667, 7.43946, 7.55011], 'Sk': [0.004101, 0.007763, 0.01419, 0.026241, 0.046867, 0.105562, 0.31776, 1.234581, 1.308304]}}

# =============================================================================
# Embedded Ensemble-Averaged Mode-Binned S(k) from our 52-Packing Campaign
# (d=3,4,5,6; 44 strictly jammed with excess_strict >= 0; decompress + LS-MD)
# =============================================================================
OUR_ENSEMBLES = {'d3_N5000_strict': {'d': 3, 'N': 5000, 'n_cfg': 10, 'n_total_files': 12, 'phi_mean': 0.64514, 'phi_std': 0.00051, 'phi_R_mean': 0.01884, 'exc_min': 45, 'exc_med': 79.0, 'exc_max': 95, 'k0': 0.3881, 'kcut': 3.0, 'kD': [0.39398, 0.60727, 0.86214, 0.9645, 1.18867, 1.35381, 1.50923, 1.69914, 1.87972, 2.06752, 2.26654, 2.43004, 2.59961, 2.80155], 'S_all': [0.001863, 0.002633, 0.003316, 0.004028, 0.005031, 0.005233, 0.005717, 0.006064, 0.006856, 0.008064, 0.008218, 0.009017, 0.010278, 0.010875], 'SE': [0.000336, 0.000259, 0.000271, 0.000302, 0.000269, 0.000329, 0.000286, 0.000234, 0.000338, 0.000247, 0.000284, 0.000294, 0.000278, 0.00028], 'S_bb': [0.023064, 0.028126, 0.026545, 0.02506, 0.027185, 0.022304, 0.026761, 0.028557, 0.028822, 0.027998, 0.029509, 0.029117, 0.032389, 0.030883], 'S_rr': [1.151856, 1.276289, 1.207536, 1.065215, 1.111671, 0.962314, 1.044912, 1.070193, 1.080901, 0.983551, 1.06763, 0.970577, 1.015077, 0.957561], 'S_cross': [-0.04267, -0.048827, -0.045436, -0.040508, -0.042693, -0.03481, -0.040305, -0.042111, -0.04178, -0.037909, -0.040779, -0.037873, -0.040641, -0.037494], 'n_m': [30, 100, 149, 121, 311, 287, 356, 659, 515, 1031, 828, 1025, 1331, 1453]}, 'd4_N5000_strict': {'d': 4, 'N': 5000, 'n_cfg': 12, 'n_total_files': 12, 'phi_mean': 0.45962, 'phi_std': 0.00032, 'phi_R_mean': 0.01003, 'exc_min': 41, 'exc_med': 101.5, 'exc_max': 169, 'k0': 0.8102, 'kcut': 3.8, 'kD': [0.82568, 1.16769, 1.43013, 1.63639, 1.68166, 1.88091, 2.0684, 2.25712, 2.47599, 2.62685, 2.81172, 3.01524, 3.16544, 3.3882, 3.52845, 3.73187], 'S_all': [0.004177, 0.0047, 0.005032, 0.005577, 0.005678, 0.008461, 0.00835, 0.008269, 0.009238, 0.010858, 0.011077, 0.012792, 0.013609, 0.015176, 0.016482, 0.018601], 'SE': [0.000513, 0.000471, 0.000319, 0.000907, 0.00049, 0.000456, 0.000331, 0.000466, 0.000371, 0.000342, 0.000352, 0.00036, 0.00033, 0.000458, 0.000324, 0.000391], 'S_bb': [0.01503, 0.015603, 0.01403, 0.015132, 0.017927, 0.019035, 0.019263, 0.018823, 0.020819, 0.021343, 0.021977, 0.025338, 0.024335, 0.024974, 0.027245, 0.029827], 'S_rr': [1.093626, 1.05265, 0.842839, 0.857643, 1.132954, 1.081508, 1.014459, 1.014656, 1.033812, 1.029757, 0.985559, 1.033948, 0.997026, 0.9341, 1.014429, 1.021957], 'S_cross': [-0.021083, -0.02149, -0.017507, -0.018118, -0.023348, -0.021286, -0.020977, -0.020409, -0.021787, -0.020605, -0.020608, -0.02274, -0.02044, -0.018919, -0.020675, -0.021155], 'n_m': [48, 144, 192, 45, 116, 347, 704, 317, 632, 1020, 983, 1193, 1803, 969, 2698, 2234]}, 'd4_N10000_strict': {'d': 4, 'N': 10000, 'n_cfg': 7, 'n_total_files': 8, 'phi_mean': 0.45929, 'phi_std': 0.00023, 'phi_R_mean': 0.01177, 'exc_min': 29, 'exc_med': 89.0, 'exc_max': 173, 'k0': 0.6847, 'kcut': 3.8, 'kD': [0.69415, 0.98029, 0.99317, 1.2023, 1.38829, 1.64265, 1.81204, 2.00679, 2.15417, 2.35117, 2.55234, 2.68459, 2.91409, 3.05937, 3.23604, 3.41669, 3.59119], 'S_all': [0.003425, 0.0032, 0.004117, 0.00429, 0.005083, 0.006438, 0.007447, 0.007225, 0.008044, 0.009412, 0.0099, 0.010846, 0.012433, 0.012616, 0.013817, 0.015499, 0.016788], 'SE': [0.000737, 0.000335, 0.001385, 0.0004, 0.000649, 0.000296, 0.000475, 0.000697, 0.000307, 0.000367, 0.000313, 0.00036, 0.000318, 0.000378, 0.000289, 0.000451, 0.000424], 'S_bb': [0.021081, 0.013174, 0.007259, 0.016823, 0.023335, 0.018189, 0.021284, 0.019786, 0.021014, 0.02098, 0.020656, 0.024194, 0.025801, 0.025973, 0.026848, 0.027595, 0.029271], 'S_rr': [1.406996, 0.903656, 0.619867, 1.083299, 1.32819, 1.056421, 1.127149, 1.121322, 1.069664, 1.013535, 0.974231, 1.028246, 1.037899, 0.990098, 0.990642, 0.975989, 0.993771], 'S_cross': [-0.034227, -0.020595, -0.010704, -0.025082, -0.033561, -0.023944, -0.026912, -0.025547, -0.025294, -0.023262, -0.021902, -0.025124, -0.025321, -0.024734, -0.024383, -0.023276, -0.023892], 'n_m': [28, 75, 9, 112, 84, 447, 281, 146, 806, 654, 955, 864, 1533, 1179, 2210, 1134, 1573]}, 'd4_N5000_ls_all': {'d': 4, 'N': 5000, 'n_cfg': 4, 'n_total_files': 4, 'phi_mean': 0.45655, 'phi_std': 0.00018, 'phi_R_mean': 0.0113, 'exc_min': -255, 'exc_med': -108.0, 'exc_max': 54, 'k0': 0.8186, 'kcut': 3.8, 'kD': [0.82419, 1.16558, 1.42754, 1.64773, 1.7312, 1.87548, 2.08851, 2.32836, 2.47257, 2.63805, 2.81841, 3.03968, 3.18575, 3.38405, 3.52922], 'S_all': [0.003972, 0.004927, 0.005825, 0.005464, 0.007441, 0.008152, 0.008462, 0.009309, 0.010484, 0.011182, 0.011907, 0.01342, 0.013914, 0.016972, 0.016789], 'SE': [0.00115, 0.00102, 0.000629, 0.000619, 0.001876, 0.000699, 0.000505, 0.00124, 0.000767, 0.00065, 0.000663, 0.00052, 0.000706, 0.000938, 0.000537], 'S_bb': [0.014947, 0.016315, 0.016932, 0.016761, 0.023377, 0.016968, 0.021918, 0.015734, 0.023607, 0.023493, 0.025052, 0.025607, 0.0263, 0.031565, 0.029592], 'S_rr': [0.983396, 1.006226, 0.925902, 1.041538, 0.8578, 0.963083, 1.077125, 0.826772, 1.067643, 0.973323, 1.107554, 1.003108, 0.923163, 1.080308, 0.995322], 'S_cross': [-0.022233, -0.022228, -0.021618, -0.023338, -0.026092, -0.019717, -0.025421, -0.015489, -0.024927, -0.023013, -0.025411, -0.023096, -0.022592, -0.02652, -0.023683], 'n_m': [16, 48, 64, 44, 7, 115, 297, 49, 208, 390, 282, 579, 414, 335, 944]}, 'd5_N5000_strict': {'d': 5, 'N': 5000, 'n_cfg': 10, 'n_total_files': 10, 'phi_mean': 0.31105, 'phi_std': 0.00021, 'phi_R_mean': 0.00632, 'exc_min': 95, 'exc_med': 161.0, 'exc_max': 214, 'k0': 1.2763, 'kcut': 4.5, 'kD': [1.2996, 1.83792, 2.25074, 2.56067, 2.61314, 2.92588, 3.21181, 3.53831, 3.87285, 4.11992], 'S_all': [0.002922, 0.00674, 0.008977, 0.009792, 0.010167, 0.011681, 0.013506, 0.015151, 0.019269, 0.022797], 'SE': [0.000435, 0.00051, 0.000457, 0.001007, 0.00049, 0.000449, 0.000373, 0.000592, 0.000899, 0.000677], 'S_bb': [0.011918, 0.012787, 0.017412, 0.015607, 0.016243, 0.01847, 0.019756, 0.021935, 0.02614, 0.029594], 'S_rr': [1.283178, 0.987301, 1.143462, 0.996401, 1.088052, 1.033, 0.966194, 0.954552, 0.952815, 0.999646], 'S_cross': [-0.017052, -0.012156, -0.015593, -0.012024, -0.012781, -0.013295, -0.012277, -0.012672, -0.012729, -0.013032], 'n_m': [50, 200, 398, 76, 388, 598, 1117, 662, 566, 1077]}, 'd6_N2500_strict': {'d': 6, 'N': 2500, 'n_cfg': 4, 'n_total_files': 6, 'phi_mean': 0.20214, 'phi_std': 0.0004, 'phi_R_mean': 0.004, 'exc_min': 92, 'exc_med': 118.0, 'exc_max': 141, 'k0': 1.9391, 'kcut': 5.0, 'kD': [1.98803, 2.81154, 3.44034, 3.80337, 3.98681, 4.44919], 'S_all': [0.009047, 0.011958, 0.013979, 0.016706, 0.019313, 0.02737], 'SE': [0.001609, 0.001208, 0.00175, 0.007961, 0.002191, 0.00224], 'S_bb': [0.012276, 0.016253, 0.015758, 0.022316, 0.02554, 0.031446], 'S_rr': [1.420411, 1.039799, 0.714389, 0.869612, 1.122496, 1.07313], 'S_cross': [-0.008884, -0.008402, -0.004512, -0.009209, -0.010604, -0.008284], 'n_m': [24, 120, 52, 8, 97, 120]}, 'd6_N2500_all': {'d': 6, 'N': 2500, 'n_cfg': 6, 'n_total_files': 6, 'phi_mean': 0.20222, 'phi_std': 0.00035, 'phi_R_mean': 0.0044, 'exc_min': -63, 'exc_med': 97.0, 'exc_max': 141, 'k0': 1.9391, 'kcut': 5.0, 'kD': [1.98812, 2.81165, 3.44109, 3.7838, 3.98609, 4.44663], 'S_all': [0.008572, 0.011436, 0.016243, 0.014496, 0.01908, 0.0271], 'SE': [0.001189, 0.00092, 0.001668, 0.006455, 0.00199, 0.001803], 'S_bb': [0.012142, 0.016256, 0.01911, 0.022868, 0.024369, 0.030722], 'S_rr': [1.232128, 1.041906, 0.832043, 0.956238, 1.120955, 1.022485], 'S_cross': [-0.008842, -0.009397, -0.006523, -0.012781, -0.010195, -0.007963], 'n_m': [36, 180, 76, 10, 131, 180]}}


def unit_ball_volume(d):
    return np.pi ** (0.5 * d) / gamma(0.5 * d + 1.0)


# =============================================================================
# SECTION 1: Exact d -> inf 1RSB Joint (rho, z) Structure Factor Matrix
# =============================================================================
def verify_1rsb_replica_theory():
    print("=== [1/5] Exact d -> inf 1RSB Joint (rho, z) Structure Factor Matrix ===")
    def G(x):
        return np.sqrt(np.pi * x) * erfcx(np.sqrt(x))
    def Gp(x):
        return (1.0 + 0.5 / x) * G(x) - 1.0
    def Gpp(x):
        return -G(x) / (2.0 * x * x) + (1.0 + 0.5 / x) * Gp(x)
    def Gppp(x):
        return G(x) / (x**3) - Gp(x) / (x * x) + (1.0 + 0.5 / x) * Gpp(x)

    # 1a. Derivative identities
    for x0 in [0.01, 0.2, 0.5, 1.5, 5.0]:
        eps = 1e-5 * x0
        assert abs((G(x0 + eps) - G(x0 - eps)) / (2 * eps) - Gp(x0)) / abs(Gp(x0)) < 1e-8
        assert abs((Gp(x0 + eps) - Gp(x0 - eps)) / (2 * eps) - Gpp(x0)) / abs(Gpp(x0)) < 1e-8
        assert abs((Gpp(x0 + eps) - Gpp(x0 - eps)) / (2 * eps) - Gppp(x0)) / abs(Gppp(x0)) < 1e-7

    # 1b. Unique 1RSB threshold alpha_th where d[alpha * G'(alpha)]/dalpha = 0 (kappa_2 = -1)
    alpha_th = brentq(lambda x: Gp(x) + x * Gpp(x), 0.05, 5.0, xtol=1e-15)
    phi_hat_th = 1.0 / (alpha_th * Gp(alpha_th))
    g0_th = phi_hat_th * G(alpha_th)
    fpp_th = 2.0 * Gpp(alpha_th) + alpha_th * Gppp(alpha_th)
    c_k2 = alpha_th * np.sqrt(2.0 * abs(fpp_th))
    assert abs(alpha_th - 0.302433771077) < 1e-9
    assert abs(phi_hat_th - 6.258122065348) < 1e-9
    assert abs(g0_th - 3.604867542155) < 1e-9
    assert g0_th > 2.0  # Gardner-unstable at finite phi_hat!
    print(f"  1RSB threshold: alpha_th={alpha_th:.10f}, phi_hat_th={phi_hat_th:.10f}, "
          f"g0_th={g0_th:.10f} (>2 => Gardner unstable), c_k2={c_k2:.8f}")

    # 1c. Exact Godfrey-Moore identity: S_1RSB(0)^-1 == -phi_hat * d^2/dphi_hat^2 [phi_hat * Sigma_1RSB(phi_hat)]
    d_test = 100.0
    max_rel = 0.0
    for a in [1e-4, 0.005, 0.05, 0.15, 0.25, 0.29]:
        ph = 1.0 / (a * Gp(a))
        g0 = ph * G(a)
        k2 = a * Gpp(a) / Gp(a)
        invS = 1.0 + d_test * (ph - g0 + 1.0 / (2.0 * (1.0 + k2)))

        def d_phi_Sigma(ph_v):
            a_s = brentq(lambda x: x * Gp(x) - 1.0 / ph_v, 1e-14, alpha_th - 1e-12, xtol=1e-15)
            s_v = -np.log(ph_v) - 0.5 * d_test * np.log(a_s) + 0.5 * d_test * ph_v * (G(a_s) - 1.0)
            ds = -1.0 / ph_v + 0.5 * d_test * (G(a_s) - 1.0)
            return s_v + ph_v * ds

        h = min(1e-6 * ph, 1e-4 * (ph - phi_hat_th))
        gm_invS = -ph * (d_phi_Sigma(ph + h) - d_phi_Sigma(ph - h)) / (2.0 * h)
        rel = abs(invS - gm_invS) / invS
        max_rel = max(max_rel, rel)
        assert rel < 1e-7
    print(f"  Godfrey-Moore exact identity verified across 0 < alpha < alpha_th (max rel err = {max_rel:.2e})")

    # 1d. Gardner-stable GCP branch (alpha -> 0, phi_hat_GCP ~ ln d, fixed eps >= 0)
    d_val = 10000.0
    ph_gcp = np.log(d_val) + np.log(np.log(d_val))
    for eps in [0.1, 0.01, 0.0]:
        for k in [0.0, 1e-3, 1e-2, 0.1, 0.5]:
            Kq = np.exp(-0.5 * k * k)
            g0 = 2.0 * (1.0 + eps)
            k2 = -0.5 / (1.0 + eps)
            denom = 2.0 + k2 * (1.0 + Kq)
            Mq = 1.0 + d_val * (ph_gcp - g0) * Kq + d_val * Kq * Kq / denom
            Gq = d_val * (1.0 + Kq) * (g0 - Kq / denom)
            Szz0 = d_val * (1.0 + Kq) * (g0 - (1.0 + Kq) / denom)
            Srr = 1.0 / Mq
            Srz = Gq / Mq
            Szz = Szz0 + Gq * Gq / Mq
            zbar = d_val * g0
            Szp = Szz - 2.0 * zbar * Srz + zbar * zbar * Srr
            det_S = Srr * Szz - Srz * Srz
            assert Srr > 0.0 and Szz >= -1e-12 and det_S >= -1e-12 and Szp >= -1e-12
    Srr0_gcp = 1.0 / (1.0 + d_val * (ph_gcp - 1.0))
    Szz0_gcp = (2.0 * d_val) ** 2 * Srr0_gcp
    assert Srr0_gcp > 0.0 and Szz0_gcp > 0.0
    print(f"  Gardner-stable GCP (d=10^4, phi_hat~{ph_gcp:.3f}): S_rr(0)={Srr0_gcp:.4e} > 0 (NON-HU!), "
          f"S_z'(0)==0 (exact HU alpha_z=2), S_zz(0)=4d^2 S_rr(0)={Szz0_gcp/d_val:.4f}*d > 0")

    # 1e. Exact 1RSB threshold scaling alpha = 2 (NOT d - 2!) + sqrt crossover + Gardner instability check
    k_fit = np.logspace(-4, -2, 20)
    Kq_fit = np.exp(-0.5 * k_fit**2)
    dS_fit = 1.0 / ((phi_hat_th - g0_th) * Kq_fit + Kq_fit**2 / (1.0 - Kq_fit))
    slope_th = float(np.polyfit(np.log(k_fit), np.log(dS_fit), 1)[0])
    assert abs(slope_th - 2.0) < 1e-4
    assert abs(dS_fit[0] / (0.5 * k_fit[0]**2) - 1.0) < 1e-6

    dphi = 1e-8
    ph = phi_hat_th + dphi
    a_s = brentq(lambda x: x * Gp(x) - 1.0 / ph, 1e-12, alpha_th, xtol=1e-15)
    g0_s = ph * G(a_s); k2_s = a_s * Gpp(a_s) / Gp(a_s)
    dS0_s = 1.0 / (ph - g0_s + 1.0 / (2.0 * (1.0 + k2_s)))
    ratio_sq = dS0_s / (2.0 * c_k2 * np.sqrt(dphi))
    assert abs(ratio_sq - 1.0) < 5e-4

    a_fin = 0.05
    ph_f = 1.0 / (a_fin * Gp(a_fin)); g0_f = ph_f * G(a_fin); k2_f = a_fin * Gpp(a_fin) / Gp(a_fin)
    assert g0_f - 1.0 / (1.0 + k2_f) < 0.0  # negative 1RSB contact variance => fullRSB needed at finite phi_hat
    print(f"  1RSB threshold exponent: alpha={slope_th:.8f} (exact 2, NOT d-2!), sqrt-crossover ratio={ratio_sq:.6f} [PASS]")


# =============================================================================
# SECTION 2: Exact OZ / Fourier-Bessel Duality & Decorrelation Bochner Theorem
# =============================================================================
def verify_oz_and_bochner():
    print("\n=== [2/5] Exact OZ / Fourier-Bessel Duality & Decorrelation Bochner Theorem ===")
    a, r = 0.01, 12.0
    pts = np.linspace(0.0, 65.0, 261)

    for d, alpha, exp_sign in [(3, 1.0, -1), (5, 3.0, +1), (4, 1.0, -1)]:
        exact_pref = (2.0**alpha * gamma(0.5 * (d + alpha))) / (np.pi**(0.5 * d) * gamma(-0.5 * alpha))
        assert np.sign(exact_pref) == exp_sign
        nu = 0.5 * d - 1.0
        val = sum(quad(lambda k: (k**(0.5 * d + alpha)) * jv(nu, k * r) * np.exp(-a * k * k),
                       pts[i], pts[i + 1], epsabs=1e-13, epsrel=1e-11)[0] for i in range(len(pts) - 1))
        num_pref = ((2.0 * np.pi)**(-0.5 * d)) * (r**(1.0 - 0.5 * d)) * val * (r**(d + alpha))
        rel = abs(num_pref - exact_pref) / abs(exact_pref)
        assert rel < 1e-2
        print(f"  h_d(r): d={d}, alpha={alpha:.0f} -> r^-{d+alpha:.0f}, pref={exact_pref:+.6f} (num={num_pref:+.6f}, rel={rel:.2e})")

    for d, alpha in [(3, 1.0), (4, 2.0), (5, 3.0), (6, 4.0)]:
        exact_c = -gamma(0.5 * (d - alpha)) / ((2.0**alpha) * (np.pi**(0.5 * d)) * gamma(0.5 * alpha))
        nu = 0.5 * d - 1.0
        val = sum(quad(lambda k: -(k**(0.5 * d - alpha)) * jv(nu, k * r) * np.exp(-a * k * k),
                       pts[i], pts[i + 1], epsabs=1e-13, epsrel=1e-11)[0] for i in range(len(pts) - 1))
        num_c = ((2.0 * np.pi)**(-0.5 * d)) * (r**(1.0 - 0.5 * d)) * val * (r**(d - alpha))
        rel = abs(num_c - exact_c) / abs(exact_c)
        assert rel < 1e-2 and exact_c < 0.0
    print("  c_d(r): alpha = d - 2 <=> c_d(r) ~ -B_d / r^2 (slower than d-D Coulomb r^{-(d-2)} for d >= 5) verified.")

    for d in [3, 4, 5, 6, 10, 50]:
        Z = 2.0 * d
        phi_t = (1.0 + Z) / (2.0**d)
        kD = 0.1
        th = gamma(0.5 * d + 1.0) * ((0.5 * kD)**(-0.5 * d)) * jv(0.5 * d, kD)
        Kd = gamma(0.5 * d) * ((0.5 * kD)**(1.0 - 0.5 * d)) * jv(0.5 * d - 1.0, kD)
        S_val = 1.0 - (2.0**d) * phi_t * th + Z * Kd
        C2 = -3.0 / (2.0 * (d + 2.0))
        assert S_val < 0.0 and abs(S_val / (kD**2) - C2) < 1e-3
    print("  Decorrelation-Principle Bochner violation C_2 = -3/(2(d+2)) < 0 verified for d = 3..50 [PASS]")


# =============================================================================
# SECTION 3: Exact Audit of Maher et al. (2023) EPS Figures, Spreadability Bias,
#            and Non-Hyperuniform High-d Shoulder Illusion
# =============================================================================
def verify_maher_audit_and_spreadability():
    print("\n=== [3/5] Maher et al. (2023) EPS Audit, Spreadability Cutoff Bias & Shoulder Illusion ===")
    for key in ["fig5b_d=4, N=10k", "fig5b_d=5, N=20k", "fig4b_d=4, N=5k",
                "fig4b_d=4, N=10k", "fig8b_d=5, N=10k", "fig8b_d=5, N=20k", "fig8b_d=5, N=50k"]:
        rec = MAHER_EPS_DATA[key]
        ratio = rec['kD'][0] / rec['k0']
        assert 2.35 < ratio < 2.45, f"{key}: ratio={ratio}"
    print("  Confirmed: ALL 4D (N=5k,10k) and 5D (N=10k,20k,50k) curves start at k_min = 2.39*k_0 (discarding k < 2*k_0)!")

    k3 = np.array(MAHER_EPS_DATA["fig5b_d=3, N=5k"]['kD'])
    S3 = np.array(MAHER_EPS_DATA["fig5b_d=3, N=5k"]['Sk'])
    sl3 = float(np.polyfit(np.log(k3[(k3 >= 0.50) & (k3 <= 2.85)]), np.log(S3[(k3 >= 0.50) & (k3 <= 2.85)]), 1)[0])
    sl4 = float(np.polyfit(np.log(k3[(k3 >= 1.65) & (k3 <= 4.35)]), np.log(S3[(k3 >= 1.65) & (k3 <= 4.35)]), 1)[0])
    sl5 = float(np.polyfit(np.log(k3[(k3 >= 2.34) & (k3 <= 5.20)]), np.log(S3[(k3 >= 2.34) & (k3 <= 5.20)]), 1)[0])
    assert 0.88 < sl3 < 0.95 and 1.42 < sl4 < 1.52 and 2.25 < sl5 < 2.35
    print(f"  Maher OWN d=3 curve fitted in 3D/4D/5D windows -> alpha = {sl3:.3f} / {sl4:.3f} / {sl5:.3f}!")

    slopes_5d = []
    for key in ["fig8b_d=5, N=10k", "fig8b_d=5, N=20k", "fig8b_d=5, N=50k"]:
        kd = MAHER_EPS_DATA[key]['kD']; sk = MAHER_EPS_DATA[key]['Sk']
        slopes_5d.append(float(np.log(sk[1] / sk[0]) / np.log(kd[1] / kd[0])))
    assert slopes_5d[0] > slopes_5d[1] > slopes_5d[2] and slopes_5d[2] < 2.0
    print(f"  Maher OWN 5D fig8b lowest-pair slope (N=10k -> 20k -> 50k): "
          f"{slopes_5d[0]:.2f} -> {slopes_5d[1]:.2f} -> {slopes_5d[2]:.2f} (monotonically drops below 2!)")

    def spread_eff(d, alpha_true, kmin, t):
        p = 0.5 * (d + alpha_true)
        u = (kmin**2) * t
        Gp_u = gamma(p) * gammaincc(p, u)
        return alpha_true + 2.0 * (u**p) * np.exp(-u) / Gp_u, gammaincc(p, (4.5**2) * t) / gammaincc(p, u)

    ae3, sh3 = spread_eff(3, 1.0, 0.538, 0.40)
    ae4, sh4 = spread_eff(4, 1.0, 1.657, 0.40)
    ae5, sh5 = spread_eff(5, 1.0, 2.347, 0.40)
    ae5_0, _ = spread_eff(5, 0.0, 2.347, 0.40)
    assert abs(ae3 - 1.024) < 0.01 and abs(ae4 - 1.772) < 0.01 and abs(ae5 - 2.900) < 0.01 and abs(ae5_0 - 2.431) < 0.01
    assert sh3 < 0.01 and sh4 < 0.01 and sh5 < 0.03
    print(f"  Spreadability cutoff bias at t=0.40 (true alpha=1): d=3 -> {ae3:.3f}, d=4 -> {ae4:.3f}, d=5 -> {ae5:.3f} (true alpha=0 in d=5 -> {ae5_0:.3f}!)")

    def S_PY3(k, phi=0.58):
        l1 = (1.0 + 2.0 * phi)**2 / (1.0 - phi)**4
        l2 = -(1.0 + 0.5 * phi)**2 / (1.0 - phi)**4
        s, c = np.sin(k), np.cos(k)
        I2 = (s - k * c) / k**3
        I3 = (2.0 * k * s - (k**2 - 2.0) * c - 2.0) / k**4
        I5 = ((4.0 * k**3 - 24.0 * k) * s - (k**4 - 12.0 * k**2 + 24.0) * c + 24.0) / k**6
        return 1.0 / (1.0 + 24.0 * phi * (l1 * I2 + 6.0 * phi * l2 * I3 + 0.5 * phi * l1 * I5))

    py_4 = float(np.polyfit(np.log(np.linspace(1.657, 4.30, 8)), np.log(S_PY3(np.linspace(1.657, 4.30, 8))), 1)[0])
    py_5 = float(np.polyfit(np.log(np.linspace(2.347, 5.18, 5)), np.log(S_PY3(np.linspace(2.347, 5.18, 5))), 1)[0])
    assert py_4 > 1.2 and py_5 > 2.2
    print(f"  Exact non-HU 3D PY fluid (phi=0.58, S(0)=0.0014): apparent alpha in 4D/5D Maher windows = {py_4:.3f} / {py_5:.3f} [PASS]")


# =============================================================================
# SECTION 4: Multi-Dimension / Multi-Protocol Model Comparison (d = 3, 4, 5, 6)
# =============================================================================
def verify_ensemble_model_comparison():
    print("\n=== [4/5] Weighted Model Comparison Across Our 52 Strictly Jammed Packings (d = 3, 4, 5, 6) ===")
    for name in ["d3_N5000_strict", "d4_N5000_strict", "d4_N10000_strict",
                 "d4_N5000_ls_all", "d5_N5000_strict", "d6_N2500_strict", "d6_N2500_all"]:
        rec = OUR_ENSEMBLES[name]
        d = rec['d']
        x = np.array(rec['kD']); y = np.array(rec['S_all']); s = np.array(rec['SE'])
        Scr = np.array(rec['S_cross'])
        n_b = len(x)
        a_c = float(d - 2)

        p1, _ = curve_fit(lambda k, C: C * k**a_c, x, y, sigma=s, absolute_sigma=True, p0=[1e-3])
        chi1 = float(np.sum(((y - p1[0] * x**a_c) / s)**2))
        bic1 = chi1 + np.log(n_b)
        pval1 = float(chi2_dist.sf(chi1, n_b - 1))

        p2, cov2 = curve_fit(lambda k, C, a: C * k**a, x, y, sigma=s, absolute_sigma=True, p0=[3e-3, 1.0], bounds=([0, 0], [10, 8]))
        chi2 = float(np.sum(((y - p2[0] * x**p2[1]) / s)**2))
        bic2 = chi2 + 2.0 * np.log(n_b)
        a_val, a_err = float(p2[1]), float(np.sqrt(cov2[1, 1]))
        z_below = (a_c - a_val) / a_err

        p3, cov3 = curve_fit(lambda k, S0, c2: S0 + c2 * k**2, x, y, sigma=s, absolute_sigma=True, p0=[2e-3, 1e-3], bounds=([0, 0], [1, 1]))
        chi3 = float(np.sum(((y - (p3[0] + p3[1] * x**2)) / s)**2))
        bic3 = chi3 + 2.0 * np.log(n_b)
        S0, S0_err, c2 = float(p3[0]), float(np.sqrt(cov3[0, 0])), float(p3[1])

        assert np.all(Scr < 0.0), f"Expected negative S_cross in {name}"
        if d == 3:
            assert pval1 > 0.05 and abs(a_val - 0.963) < 0.02 and bic1 < bic3 - 20.0
        else:
            assert pval1 < 1e-10, f"Expected conjecture rejection in {name}, got p={pval1}"
            assert z_below > 10.0, f"Expected >10 sigma below d-2 in {name}, got {z_below}"
            assert bic1 - bic3 > 50.0, f"Expected dBIC > 50 in {name}"
            assert S0 > 0.0015 and 9e-4 < c2 < 1.3e-3

        print(f"  {name:16s} (d={d}, N={rec['N']:5d}, n={rec['n_cfg']:2d}, R={100*rec['phi_R_mean']:.2f}%): "
              f"chi2(k^{d-2})={chi1:6.1f}/{n_b-1:2d} (p={pval1:.1e}) | "
              f"alpha={a_val:.3f}+-{a_err:.3f} ({z_below:+.1f}sig) | "
              f"S0={S0:.5f}+-{S0_err:.5f}, c2={c2:.2e} (dBIC={bic1-bic3:+.1f})")
    print("  All d=3,4,5,6 model comparisons & rattler anti-correlation checks [PASS]")


# =============================================================================
# SECTION 5: Live From-Scratch Pure-NumPy/SciPy Strictly Jammed Verification
# =============================================================================
def _build_pairs(s, H, r_cut):
    s_mod = np.mod(s, 1.0)
    s_mod[s_mod >= 1.0] = 0.0
    s_min = np.linalg.svd(H, compute_uv=False)[-1]
    pairs = cKDTree(s_mod, boxsize=1.0).query_pairs(r=r_cut / s_min, output_type='ndarray')
    if len(pairs) == 0:
        return np.empty(0, dtype=np.int64), np.empty(0, dtype=np.int64)
    return pairs[:, 0], pairs[:, 1]


def _eval_ufp(s, H, pi, pj, D=1.0):
    N, d = s.shape
    F = np.zeros((N, d))
    P_sum = np.zeros((d, d))
    if len(pi) == 0:
        return 0.0, F, P_sum, 0
    ds = s[pi] - s[pj]; ds -= np.round(ds)
    dr = ds @ H.T
    r2 = np.sum(dr * dr, axis=1)
    m = r2 < D * D
    if not np.any(m):
        return 0.0, F, P_sum, 0
    pi_c, pj_c, dr_c = pi[m], pj[m], dr[m]
    r = np.sqrt(r2[m])
    ov = 1.0 - r / D
    U = 0.5 * float(np.sum(ov * ov))
    fac = ov / (D * r)
    fij = dr_c * fac[:, None]
    np.add.at(F, pi_c, fij); np.add.at(F, pj_c, -fij)
    P_sum = (dr_c * fac[:, None]).T @ dr_c
    return U, F, P_sum, int(len(pi_c))


def _fire_init(s, H, D=1.0, max_steps=1500, f_tol=1e-5, skin=0.25):
    N, d = s.shape
    s = np.mod(s, 1.0).copy(); H = H.copy()
    Hinv = np.linalg.inv(H)
    v = np.zeros((N, d))
    dt, dt_max, alpha, n_pos = 0.05, 0.35, 0.1, 0
    pi, pj = _build_pairs(s, H, D + skin)
    s_ref = s.copy()
    U, F, P_sum, nc = _eval_ufp(s, H, pi, pj, D)
    for step in range(1, max_steps + 1):
        if (U == 0.0 and step > 2) or float(np.max(np.abs(F))) < f_tol:
            break
        if float(np.sum(F * v)) > 0.0:
            n_pos += 1
            if n_pos > 5:
                dt = min(dt * 1.1, dt_max); alpha *= 0.99
            fn2 = float(np.sum(F * F))
            if fn2 > 0.0:
                v = (1.0 - alpha) * v + alpha * np.sqrt(float(np.sum(v * v)) / fn2) * F
        else:
            n_pos = 0; dt = max(dt * 0.5, 1e-4); alpha = 0.1; v[:] = 0.0
        v += dt * F
        mdx = float(np.max(np.abs(dt * v)))
        if mdx > 0.08 * D:
            v *= (0.08 * D) / mdx
        s = np.mod(s + (dt * v) @ Hinv.T, 1.0)
        if step % 15 == 0:
            ds_r = s - s_ref; ds_r -= np.round(ds_r)
            if 2.0 * float(np.max(np.linalg.norm(ds_r @ H.T, axis=1))) > 0.72 * skin:
                pi, pj = _build_pairs(s, H, D + skin); s_ref = s.copy()
        U, F, P_sum, nc = _eval_ufp(s, H, pi, pj, D)
    return s, H, U, float(np.trace(P_sum)) / (d * abs(np.linalg.det(H)))


def _lbfgs_deformable(s, H, D=1.0, deformable=True, maxiter=900, skin=0.12):
    N, d = s.shape
    V = abs(np.linalg.det(H)); L = V ** (1.0 / d)
    s0 = np.mod(s, 1.0).copy(); H0 = H.copy()
    pi, pj = _build_pairs(s0, H0, D + skin)
    off = [(a, b) for a in range(d) for b in range(a + 1, d)]
    n_pos = N * d; n_st = (d - 1 + len(off)) if deformable else 0
    sc_s = L; sc_e = np.sqrt(0.5 * N) * D if deformable else 1.0

    def build_HA(ev):
        E = np.zeros((d, d))
        for a in range(d - 1): E[a, a] = ev[a] / sc_e
        E[d - 1, d - 1] = -np.sum(E.diagonal()[:d - 1])
        for k, (a, b) in enumerate(off): E[a, b] = E[b, a] = ev[d - 1 + k] / sc_e
        A = np.eye(d) + E
        detA = np.linalg.det(A)
        if detA <= 0.2:
            return None, A
        return (detA ** (-1.0 / d) * A) @ H0, A

    def fg(z):
        s_c = s0 + z[:n_pos].reshape(N, d) / sc_s
        if deformable:
            H_c, A = build_HA(z[n_pos:])
            if H_c is None:
                return 1e20, np.zeros(n_pos + n_st)
        else:
            H_c = H0
        U, F, P_sum, _ = _eval_ufp(s_c, H_c, pi, pj, D)
        gs = -(F @ H_c) / sc_s
        if not deformable:
            return U, gs.ravel()
        P_dev = P_sum - (np.trace(P_sum) / d) * np.eye(d)
        G_A = -(P_dev @ np.linalg.inv(A).T)
        ge = np.empty(n_st)
        for a in range(d - 1): ge[a] = (G_A[a, a] - G_A[d - 1, d - 1]) / sc_e
        for k, (a, b) in enumerate(off): ge[d - 1 + k] = (G_A[a, b] + G_A[b, a]) / sc_e
        return U, np.concatenate([gs.ravel(), ge])

    bounds = [(-0.06 * sc_s, 0.06 * sc_s)] * n_pos + [(-0.08 * sc_e, 0.08 * sc_e)] * n_st
    res = minimize(fg, np.zeros(n_pos + n_st), method='L-BFGS-B', jac=True, bounds=bounds,
                   options={'maxiter': maxiter, 'ftol': 0.0, 'gtol': 1e-13, 'maxcor': 25})
    s_out = np.mod(s0 + res.x[:n_pos].reshape(N, d) / sc_s, 1.0)
    H_out = build_HA(res.x[n_pos:])[0] if deformable else H0.copy()
    pi, pj = _build_pairs(s_out, H_out, D + 0.05)
    U, F, P_sum, nc = _eval_ufp(s_out, H_out, pi, pj, D)
    trP = float(np.trace(P_sum))
    P_iso = trP / (d * V)
    fmax = float(np.max(np.abs(F)))
    serr = float(np.max(np.abs(P_sum - (trP / d) * np.eye(d))) / (V * P_iso)) if P_iso > 1e-20 else 0.0
    return s_out, H_out, U, P_iso, fmax, serr, nc


def verify_live_strict_jamming():
    print("\n=== [5/5] Live From-Scratch Pure-NumPy/SciPy Strictly Jammed Verification (d = 3, 4, 5) ===")
    rng = np.random.default_rng(123)
    d_fd, N_fd = 4, 50
    H0 = ((N_fd * unit_ball_volume(d_fd) * 0.5**d_fd / 0.55) ** (1.0 / d_fd)) * np.eye(d_fd)
    s0 = rng.random((N_fd, d_fd)); L0 = abs(np.linalg.det(H0)) ** (1.0 / d_fd)
    pi_fd, pj_fd = _build_pairs(s0, H0, 1.3)
    off = [(a, b) for a in range(d_fd) for b in range(a + 1, d_fd)]
    n_p = N_fd * d_fd; sc_s = L0; sc_e = np.sqrt(0.5 * N_fd)

    def fg_fd(z):
        E = np.zeros((d_fd, d_fd))
        for a in range(d_fd - 1): E[a, a] = z[n_p + a] / sc_e
        E[d_fd - 1, d_fd - 1] = -np.sum(E.diagonal()[:d_fd - 1])
        for k, (a, b) in enumerate(off): E[a, b] = E[b, a] = z[n_p + d_fd - 1 + k] / sc_e
        A = np.eye(d_fd) + E
        Hc = (np.linalg.det(A) ** (-1.0 / d_fd) * A) @ H0
        U, F, Ps, _ = _eval_ufp(s0 + z[:n_p].reshape(N_fd, d_fd) / sc_s, Hc, pi_fd, pj_fd)
        gs = -(F @ Hc) / sc_s
        GA = -((Ps - (np.trace(Ps) / d_fd) * np.eye(d_fd)) @ np.linalg.inv(A).T)
        ge = np.empty(d_fd - 1 + len(off))
        for a in range(d_fd - 1): ge[a] = (GA[a, a] - GA[d_fd - 1, d_fd - 1]) / sc_e
        for k, (a, b) in enumerate(off): ge[d_fd - 1 + k] = (GA[a, b] + GA[b, a]) / sc_e
        return U, np.concatenate([gs.ravel(), ge])

    z_t = rng.normal(0.0, 0.03, size=n_p + d_fd - 1 + len(off))
    _, g_an = fg_fd(z_t)
    max_err = 0.0
    for idx in list(range(6)) + list(range(n_p, len(z_t))):
        zp = z_t.copy(); zp[idx] += 1e-6; zm = z_t.copy(); zm[idx] -= 1e-6
        max_err = max(max_err, abs((fg_fd(zp)[0] - fg_fd(zm)[0]) / 2e-6 - g_an[idx]))
    assert max_err < 1e-7
    print(f"  Exact deformable-box analytical gradient vs central FD (d=4, nonzero strain): max_err = {max_err:.2e} [PASS]")

    for d, N in [(3, 220), (4, 220), (5, 280)]:
        t0 = time.time()
        rng = np.random.default_rng(700 + d)
        v_s = unit_ball_volume(d) * 0.5**d
        phi = {3: 0.645, 4: 0.460, 5: 0.320}[d] * 1.12
        H = ((N * v_s / phi) ** (1.0 / d)) * np.eye(d)
        s = rng.random((N, d))
        s, H, U, P = _fire_init(s, H, max_steps=2000, f_tol=1e-5, skin=0.25)
        s, H, U, P, fm, sm, nc = _lbfgs_deformable(s, H, deformable=True, maxiter=400, skin=0.22)
        phi_prev, P_prev = None, None
        s_last, H_last, phi_last = s.copy(), H.copy(), phi
        for _ in range(14):
            if 8e-5 <= P <= 4e-4:
                break
            if phi_prev is not None and P_prev > P:
                sl = (P_prev - P) / (phi_prev - phi)
                phi_new = phi - P / sl + max(1.8e-4, P * 0.25) / sl
                if phi_new >= phi or phi_new <= 0: phi_new = phi * 0.995
            else:
                phi_new = phi * (1.0 - min(0.03, 0.35 * P / (P + 0.05)))
            phi_prev, P_prev = phi, P
            s_last, H_last, phi_last = s.copy(), H.copy(), phi
            s_t, H_t, U_t, P_t, fm, sm, nc = _lbfgs_deformable(s, H * (phi / phi_new)**(1.0 / d), maxiter=400, skin=0.20)
            if P_t < 8e-5 or U_t == 0:
                lo, hi = phi_new, phi_last
                for _ in range(10):
                    mid = 0.5 * (lo + hi)
                    s_m, H_m, U_m, P_m, fm, sm, nc = _lbfgs_deformable(s_last, H_last * (phi_last / mid)**(1.0 / d), maxiter=400, skin=0.16)
                    if P_m >= 8e-5:
                        hi = mid; s, H, phi, U, P = s_m, H_m, mid, U_m, P_m
                        if P <= 4e-4: break
                    else:
                        lo = mid
                phi_prev, P_prev = None, None
            else:
                s, H, phi, U, P = s_t, H_t, phi_new, U_t, P_t
        for _ in range(2):
            s, H, U, P, fm, sm, nc = _lbfgs_deformable(s, H, maxiter=1200, skin=0.14)
        for _ in range(6):
            if P >= 4e-5:
                break
            phi_b = phi * 1.006
            H = H * (phi / phi_b) ** (1.0 / d); phi = phi_b
            s, H, U, P, fm, sm, nc = _lbfgs_deformable(s, H, maxiter=1200, skin=0.16)

        pi, pj = _build_pairs(s, H, 1.0001)
        ds = s[pi] - s[pj]; ds -= np.round(ds)
        r = np.linalg.norm(ds @ H.T, axis=1)
        m_c = r <= 1.0
        pi, pj = pi[m_c], pj[m_c]
        alive = np.ones(N, dtype=bool)
        while True:
            deg = np.zeros(N, dtype=np.int64)
            em = alive[pi] & alive[pj]
            np.add.at(deg, pi[em], 1); np.add.at(deg, pj[em], 1)
            na = alive & (deg >= d + 1)
            if np.array_equal(na, alive): break
            alive = na
        em = alive[pi] & alive[pj]
        N_b = int(np.sum(alive)); N_r = N - N_b
        ne = int(np.sum(em)); Z_iso = d * (N_b - 1) + d * (d + 1) // 2
        exc = ne - Z_iso
        assert P > 1e-5 and fm < 1e-7 and sm < 1e-5 and exc >= 0, f"d={d} failed strict jamming: P={P}, fm={fm}, sm={sm}, exc={exc}"

        # First two reciprocal shells (|n|^2 = 1 and 2: d + d(d-1) = d^2 half-space modes!)
        m_list = list(np.eye(d, dtype=np.int64))
        for a in range(d):
            for b in range(a + 1, d):
                v1 = np.zeros(d, dtype=np.int64); v1[a] = 1; v1[b] = 1
                v2 = np.zeros(d, dtype=np.int64); v2[a] = 1; v2[b] = -1
                m_list.extend([v1, v2])
        modes = np.array(m_list, dtype=np.int64)
        ph_all = 2.0 * np.pi * (modes @ s.T)
        S_all = float(np.mean((np.cos(ph_all).sum(1)**2 + np.sin(ph_all).sum(1)**2) / N))
        ph_b = ph_all[:, alive]
        S_bb = float(np.mean((np.cos(ph_b).sum(1)**2 + np.sin(ph_b).sum(1)**2) / N_b))
        if N_r > 0:
            ph_r = ph_all[:, ~alive]
            S_rr = float(np.mean((np.cos(ph_r).sum(1)**2 + np.sin(ph_r).sum(1)**2) / N_r))
            re_b, im_b = np.cos(ph_b).sum(1), np.sin(ph_b).sum(1)
            re_r, im_r = np.cos(ph_r).sum(1), np.sin(ph_r).sum(1)
            S_cross = float(np.mean(2.0 * (re_b * re_r + im_b * im_r) / N))
            id_err = abs(S_all - ((N_b / N) * S_bb + (N_r / N) * S_rr + S_cross))
            assert id_err < 1e-13
            s_pert = s.copy()
            s_pert[~alive] = np.mod(s[~alive] + rng.normal(0.0, 1e-3 / abs(np.linalg.det(H))**(1.0 / d), size=(N_r, d)), 1.0)
            ph_p = 2.0 * np.pi * (modes @ s_pert.T)
            S_pert = float(np.mean((np.cos(ph_p).sum(1)**2 + np.sin(ph_p).sum(1)**2) / N))
            assert abs(S_pert - S_all) < 5e-4
        else:
            S_cross = 0.0; id_err = 0.0

        z_bb = deg[alive].astype(np.float64); zbar = float(np.mean(z_bb)); dz_bb = z_bb - zbar
        re_z, im_z = np.cos(ph_b) @ z_bb, np.sin(ph_b) @ z_bb
        re_dz, im_dz = np.cos(ph_b) @ dz_bb, np.sin(ph_b) @ dz_bb
        re_b0, im_b0 = np.cos(ph_b).sum(1), np.sin(ph_b).sum(1)
        Sz = float(np.mean((re_z**2 + im_z**2) / N_b))
        Szp = float(np.mean((re_dz**2 + im_dz**2) / N_b))
        Srz = float(np.mean((re_z * re_b0 + im_z * im_b0) / N_b))
        z_id_err = abs(Szp - (Sz - 2.0 * zbar * Srz + (zbar**2) * S_bb))
        assert z_id_err < 1e-11 and Szp < Sz
        print(f"  Live d={d} (N={N}, {time.time()-t0:.1f}s): phi={phi:.5f}, P={P:.1e}, fm={fm:.1e}, sm={sm:.1e}, "
              f"exc={exc:+d}, R={100*N_r/N:.1f}%, id_err={id_err:.1e}, S_z'={Szp:.2f} < S_z={Sz:.2f} [PASS]")


if __name__ == "__main__":
    t_start = time.time()
    verify_1rsb_replica_theory()
    verify_oz_and_bochner()
    verify_maher_audit_and_spreadability()
    verify_ensemble_model_comparison()
    verify_live_strict_jamming()
    print(f"\nALL PC-5164 VERIFICATION CHECKS PASSED in {time.time() - t_start:.1f}s!")
