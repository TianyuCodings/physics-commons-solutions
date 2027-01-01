#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-006828 (PC-6828):
"Hydrogen stoichiometry and crystal structure of the cubic Pm-3m MgIrHx phase"

Dependencies: Python 3 standard library, numpy, scipy only (NO numba, NO network,
NO external file reads). Every experimental and published DFT datum is embedded
verbatim with exact source provenance.

Runs 6 quantitative verification suites:
  Suite 1: Third-order Birch-Murnaghan EOS audit on 12 cold-compression DAC (P,V)
           points vector-extracted from Hansen et al. (PRB 110, 214513 / arXiv:2406.09538).
  Suite 2: Cross-functional volume calibration (7-phase PBEsol + 6-phase PBE),
           conditional stoichiometry bounds for a fully occupied 1:1 Mg:Ir lattice
           (delta = 0), Dolui et al. Im-3m Mg4Ir3H6 (MgIr0.75H1.5) subcell-volume
           calibration, and widened unconditional (delta, x) stoichiometry bounds
           when XRD-compatible disordered Ir vacancies (delta > 0) are allowed.
  Suite 3: Full 0-27.6 GPa compression excess volume Delta V_H(P) (for both delta = 0
           and Ir-deficient delta > 0 hosts) and Voigt-Reuss-Hill bulk-modulus
           systematics calibrated against NIST-JARVIS CsCl-MgRh.
  Suite 4: Reference-free autoclave grand-canonical thermodynamics (723.15 K,
           100-250 bar H2) anchored to experimental Mg/MgH2 van 't Hoff equilibrium
           across three DFT sets (Alexandria PBEsol, OQMD PBE, Alexandria SCAN),
           demonstrating explicit DFT-functional dependence and entropy/temperature
           sensitivity for the 1->2 transition versus cross-functional exclusion of 2->3.
  Suite 5: 1-bar Cu K-alpha powder XRD quantitative test (and limitation audit) of
           Yvon & Renaudin's (doi:10.1002/0470862106.ia087, Sec. 3.14) reported
           CsCl-type metal substructure on embedded Fig. 2a windows: Mg2IrH5
           internal-standard calibration, continuous Ir-vacancy / antisite /
           substitutional / Mg-vacancy chi2 scans, Rietveld phase fractions, ordered
           Im-3m Mg4Ir3H6 (321)_BCC exclusion, and tetragonal-splitting bound.
  Suite 6: Exhaustive 3D Pm-3m asymmetric-unit steric / Switendick-Westlake void proof
           at 0 GPa and 27.6 GPa, 12h conflict-graph max independent set, and coherent
           neutron powder diffraction (NPD) vs Cu K-alpha XRD structure-factor contrast
           across stoichiometric (delta = 0) and Ir-vacant (delta > 0) deuterides.
"""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import math
import time
import numpy as np
from scipy import stats
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.optimize import brentq, least_squares, minimize


# =============================================================================
# EMBEDDED EXPERIMENTAL AND PUBLISHED DFT DATA (WITH PROVENANCE)
# =============================================================================

# 1. Cold-compression DAC (P [GPa], V [A^3]) for Pm-3m MgIrHx (Z=1), vector-extracted
# from arXiv:2406.09538 Fig. S10 (fig_Pm-3m_SI.pdf) and cross-checked against
# commented-out Table S1 in SI.tex (cells P1, SS1, SS3 before laser heating).
# Error bars in fig_Pm-3m_SI.pdf: sigma_P = 0.500 GPa, sigma_V / V = 0.500%.
PV_DAC = np.array([
    [ 0.3546, 33.5908],
    [ 1.5004, 33.1662],
    [ 2.1150, 32.9463],
    [ 3.7816, 32.3300],
    [ 4.9274, 32.0713],
    [10.1773, 30.7502],
    [10.8752, 30.6704],
    [11.6148, 30.5971],
    [17.2397, 29.3794],
    [17.8334, 29.3450],
    [24.1250, 28.4785],
    [27.6041, 27.8772],
], dtype=float)

# Hansen et al. plotted red BM3 curve in fig_Pm-3m_SI.pdf (reported: 33.7(1), 94(6), 4.7(6)):
HANSEN_BM3 = (33.6590, 94.19, 4.714)

# 2. Raw 1-bar Cu K-alpha (lambda = 1.5406 A) powder XRD windows vector-extracted from
# arXiv:2406.09538 Fig. 2a (fig_XRD_flat_v2.pdf, 150-bar autoclave sample, red OBS circles).
# Q calibrated from exact axis ticks Q = 2, 3, 4, 5, 6 A^-1 (max residual 0.00013 A^-1);
# quiet baseline y_base = 769.5 subtracted so quiet windows center on I = 0.
WIN_100_Q = np.array([1.8201, 1.8201, 1.8226, 1.8226, 1.8251, 1.8276, 1.8301, 1.8326, 1.8351, 1.8376, 1.8401, 1.8426, 1.8451, 1.8474, 1.8498, 1.8498, 1.8523, 1.8548, 1.8573, 1.8598, 1.8623, 1.8648, 1.8648, 1.8673, 1.8698, 1.8698, 1.8723, 1.8723, 1.8748, 1.8748, 1.8773, 1.8798, 1.8798, 1.8823, 1.8823, 1.8848, 1.8848, 1.8871, 1.8871, 1.8895, 1.892, 1.892, 1.8945, 1.8945, 1.897, 1.897, 1.8995, 1.902, 1.902, 1.9045, 1.9045, 1.907, 1.907, 1.9095, 1.912, 1.912, 1.9145, 1.9145, 1.917, 1.917, 1.9195, 1.922, 1.9245, 1.9269, 1.9292, 1.9292, 1.9317, 1.9342, 1.9367, 1.9367, 1.9392, 1.9392, 1.9417, 1.9442, 1.9467, 1.9467, 1.9492, 1.9492, 1.9517, 1.9517, 1.9542, 1.9567, 1.9567, 1.9592, 1.9592, 1.9617, 1.9642, 1.9666, 1.9689, 1.9714, 1.9714, 1.9739, 1.9764, 1.9789, 1.9814, 1.9839, 1.9864, 1.9889, 1.9914, 1.9939, 1.9939, 1.9964, 1.9989, 1.9989, 2.0014, 2.0014, 2.0039, 2.0039, 2.0063, 2.0063, 2.0086, 2.0111, 2.0136, 2.0161, 2.0186])
WIN_100_I = np.array([4.02, 3.01, 3.01, 4.02, 3.01, 4.02, 4.02, 4.02, 4.02, 4.02, 4.02, 4.02, 4.02, 4.02, 4.02, 5.03, 5.03, 5.03, 5.03, 6.04, 6.04, 6.04, 7.05, 7.05, 8.05, 9.0, 9.0, 9.95, 11.97, 13.98, 14.99, 19.02, 26.96, 35.02, 50.01, 71.05, 101.04, 140.98, 170.97, 177.02, 163.02, 141.99, 120.0, 92.98, 68.03, 45.99, 34.01, 25.95, 21.03, 17.0, 16.0, 12.98, 11.97, 11.97, 10.96, 9.95, 9.0, 8.05, 9.0, 8.05, 7.05, 7.05, 8.05, 9.0, 9.0, 9.95, 10.96, 12.98, 13.98, 16.0, 18.01, 19.02, 20.02, 21.03, 20.02, 19.02, 18.01, 16.0, 14.99, 13.98, 11.97, 9.95, 9.0, 8.05, 7.05, 6.04, 5.03, 5.03, 4.02, 3.01, 4.02, 4.02, 4.02, 3.01, 3.01, 3.01, 3.01, 3.01, 3.01, 3.01, 2.01, 2.01, 2.01, 3.01, 3.01, 2.01, 2.01, 3.01, 3.01, 2.01, 3.01, 2.01, 2.01, 2.01, 2.01])
WIN_110_Q = np.array([2.6017, 2.6042, 2.6042, 2.6067, 2.6092, 2.6117, 2.6142, 2.6167, 2.6167, 2.6192, 2.6217, 2.6242, 2.6267, 2.6267, 2.6292, 2.6317, 2.6342, 2.6342, 2.6365, 2.6389, 2.6414, 2.6439, 2.6439, 2.6464, 2.6489, 2.6489, 2.6514, 2.6514, 2.6539, 2.6539, 2.6564, 2.6589, 2.6589, 2.6614, 2.6614, 2.6639, 2.6639, 2.6664, 2.6664, 2.6689, 2.6714, 2.6714, 2.6737, 2.6737, 2.6762, 2.6762, 2.6786, 2.6786, 2.6811, 2.6811, 2.6836, 2.6861, 2.6861, 2.6886, 2.6886, 2.6911, 2.6911, 2.6936, 2.6936, 2.6961, 2.6986, 2.7011, 2.7011, 2.7036, 2.7061, 2.7086, 2.7111, 2.7134, 2.7158, 2.7183, 2.7183, 2.7208, 2.7233, 2.7258, 2.7283, 2.7283, 2.7308, 2.7308, 2.7333, 2.7333, 2.7358, 2.7358, 2.7383, 2.7383, 2.7408, 2.7433, 2.7433, 2.7458, 2.7483, 2.7483, 2.7508, 2.7531, 2.7555, 2.7555, 2.758, 2.758, 2.7605, 2.7605, 2.763, 2.763, 2.7655, 2.7655, 2.768, 2.7705, 2.7705, 2.773, 2.773, 2.7755, 2.778, 2.7805, 2.783, 2.7855, 2.788, 2.7905, 2.7905, 2.7928, 2.7952, 2.7977, 2.8002, 2.8027, 2.8052, 2.8077, 2.8077, 2.8102, 2.8102, 2.8127, 2.8152, 2.8177, 2.8202, 2.8202, 2.8227, 2.8227, 2.8252, 2.8252, 2.8277, 2.8302, 2.8302, 2.8325, 2.8325, 2.8349, 2.8349, 2.8374, 2.8399, 2.8399, 2.8424, 2.8449, 2.8449, 2.8474, 2.8474, 2.8499, 2.8499, 2.8524, 2.8549, 2.8574, 2.8599, 2.8624, 2.8649, 2.8674, 2.8699, 2.8722, 2.8746, 2.8771, 2.8796, 2.8796, 2.8821, 2.8846, 2.8846, 2.8871, 2.8871, 2.8896, 2.8921, 2.8921, 2.8946, 2.8946, 2.8971, 2.8996, 2.9021, 2.9046, 2.9071, 2.9096, 2.9119, 2.9143, 2.9168, 2.9193])
WIN_110_I = np.array([3.01, 3.01, 4.02, 4.02, 4.02, 4.02, 4.02, 4.02, 3.01, 3.01, 3.01, 3.01, 3.01, 4.02, 4.02, 4.02, 4.02, 5.03, 5.03, 6.04, 7.05, 8.05, 9.0, 9.0, 10.96, 11.97, 12.98, 13.98, 17.0, 20.02, 23.05, 27.97, 35.02, 45.99, 58.96, 81.0, 114.01, 160.0, 220.98, 287.0, 326.94, 323.03, 282.98, 247.0, 228.04, 215.0, 183.95, 141.99, 104.0, 74.96, 56.95, 46.99, 38.04, 32.0, 26.96, 24.0, 21.03, 18.01, 16.0, 14.99, 12.98, 10.96, 9.95, 9.0, 8.05, 7.05, 7.05, 7.05, 7.05, 7.05, 6.04, 7.05, 7.05, 8.05, 8.05, 9.0, 9.0, 9.95, 10.96, 11.97, 12.98, 14.99, 16.0, 17.0, 19.02, 21.03, 22.04, 24.0, 25.95, 25.0, 24.0, 23.05, 22.04, 19.02, 17.0, 16.0, 13.98, 12.98, 11.97, 9.95, 9.0, 8.05, 7.05, 7.05, 5.03, 5.03, 4.02, 4.02, 4.02, 3.01, 3.01, 3.01, 3.01, 2.01, 3.01, 2.01, 2.01, 2.01, 2.01, 2.01, 2.01, 3.01, 2.01, 2.01, 3.01, 3.01, 3.01, 3.01, 3.01, 4.02, 4.02, 5.03, 6.04, 7.05, 8.05, 9.95, 10.96, 11.97, 13.98, 13.98, 17.0, 17.0, 16.0, 13.98, 12.98, 11.97, 10.96, 9.0, 7.05, 6.04, 5.03, 4.02, 3.01, 3.01, 3.01, 3.01, 3.01, 3.01, 3.01, 3.01, 3.01, 3.01, 3.01, 2.01, 3.01, 2.01, 3.01, 3.01, 2.01, 2.01, 3.01, 2.01, 3.01, 2.01, 2.01, 2.01, 2.01, 2.01, 2.01, 2.01, 2.01, 2.01, 2.01, 1.0])
WIN_321_EMPTY_Q = np.array([3.5521, 3.5545, 3.557, 3.5595, 3.5621, 3.5645, 3.567, 3.5695, 3.5721, 3.5746, 3.5771, 3.5795, 3.5819, 3.5842, 3.5867, 3.5892, 3.5918, 3.5942, 3.5967, 3.5967, 3.5992, 3.6018, 3.6043, 3.6067, 3.6092, 3.6118, 3.6143, 3.6168, 3.6191, 3.6216, 3.6239, 3.6264, 3.629, 3.6315, 3.634, 3.6364, 3.639, 3.6415, 3.644, 3.6465, 3.649, 3.6515, 3.654, 3.6565, 3.6588, 3.6612, 3.6637, 3.6661, 3.6687, 3.6712, 3.6737, 3.6762, 3.6787, 3.6812, 3.6837, 3.6862, 3.6887, 3.6912, 3.6937, 3.6962, 3.6985, 3.7009, 3.7034, 3.7058, 3.7084, 3.7084, 3.7109, 3.7109, 3.7134, 3.7159, 3.7184])
WIN_321_EMPTY_I = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 1.0, 1.0, 1.0, 1.0])
WIN_200_Q = np.array([3.7009, 3.7034, 3.7058, 3.7084, 3.7084, 3.7109, 3.7109, 3.7134, 3.7159, 3.7184, 3.7209, 3.7234, 3.7259, 3.7284, 3.7284, 3.7309, 3.7309, 3.7334, 3.7359, 3.7382, 3.7406, 3.7431, 3.7431, 3.7456, 3.7481, 3.7506, 3.7506, 3.7531, 3.7556, 3.7581, 3.7606, 3.7631, 3.7631, 3.7656, 3.7681, 3.7681, 3.7706, 3.7706, 3.7731, 3.7731, 3.7756, 3.7756, 3.7779, 3.7779, 3.7803, 3.7803, 3.7828, 3.7853, 3.7853, 3.7878, 3.7878, 3.7903, 3.7903, 3.7928, 3.7928, 3.7953, 3.7953, 3.7978, 3.8003, 3.8028, 3.8028, 3.8053, 3.8078, 3.8103, 3.8128, 3.8153, 3.8176, 3.8176, 3.82, 3.8225, 3.825, 3.8275, 3.8275, 3.83, 3.83, 3.8325, 3.8325, 3.835, 3.8375, 3.84, 3.8425, 3.845, 3.8475, 3.85, 3.8525, 3.8525, 3.855, 3.8573, 3.8573, 3.8597, 3.8622, 3.8647, 3.8672, 3.8697, 3.8697, 3.8722, 3.8722, 3.8747, 3.8772, 3.8797, 3.8822, 3.8847, 3.8847, 3.8872, 3.8872, 3.8897, 3.8897, 3.8922, 3.8947, 3.897, 3.8994, 3.8994, 3.9019, 3.9044, 3.9069, 3.9094, 3.9119, 3.9144, 3.9144, 3.9169, 3.9169, 3.9194, 3.9219, 3.9219, 3.9244, 3.9269, 3.9294, 3.9319, 3.9342, 3.9367, 3.9391, 3.9416, 3.9441, 3.9466, 3.9491, 3.9516, 3.9541, 3.9566, 3.9591])
WIN_200_I = np.array([0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.0, 1.0, 0.0, 0.0, 1.0, 0.0, 0.0, 1.0, 0.0, 0.0, 1.0, 1.0, 1.0, 1.0, 2.01, 2.01, 2.01, 3.01, 4.02, 5.03, 6.04, 8.05, 9.95, 12.98, 17.0, 22.04, 28.98, 34.01, 38.04, 39.05, 37.03, 33.0, 28.98, 25.95, 25.95, 25.0, 23.05, 19.02, 14.99, 11.97, 9.95, 8.05, 6.04, 6.04, 4.02, 4.02, 3.01, 3.01, 2.01, 2.01, 2.01, 2.01, 2.01, 2.01, 2.01, 1.0, 1.0, 1.0, 1.0, 1.0, 0.0, 1.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 1.0, 0.0, 1.0, 1.0, 1.0, 1.0, 1.0, 2.01, 1.0, 1.0, 2.01, 2.01, 2.01, 2.01, 2.01, 3.01, 2.01, 2.01, 3.01, 3.01, 2.01, 2.01, 2.01, 2.01, 1.0, 2.01, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.0, 0.0, 1.0, 1.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])

# Full simultaneous multi-peak deconvolved integrated areas from Fig. 2a (OBS & FIT)
# 10 non-overlapping Fm-3m Mg2IrH5 peaks (excluding 222, 422, 600 overlapping fcc Ir):
MG2_CLEAN_PEAKS = [
    # (hkl, mult, Q_obs, type, A_obs, dA_obs, A_fit)
    ("111",  8, 1.6371, "odd",  8.175, 0.280, 8.310),
    ("200",  6, 1.8899, "4n+2", 2.378, 0.080, 2.244),
    ("220", 12, 2.6719, "4n",   5.157, 0.115, 5.243),
    ("311", 24, 3.1324, "odd",  3.847, 0.108, 3.854),
    ("400",  6, 3.7779, "4n",   0.789, 0.028, 0.848),
    ("331", 24, 4.1157, "odd",  1.370, 0.051, 1.334),
    ("420", 24, 4.2230, "4n+2", 0.840, 0.056, 0.624),
    ("511", 32, 4.9068, "odd",  0.770, 0.050, 0.761),
    ("440", 12, 5.3416, "4n",   0.354, 0.038, 0.362),
    ("531", 48, 5.5861, "odd",  0.790, 0.037, 0.693),
]

# 7 isolated Pm-3m MgIrHx peaks from simultaneous deconvolution of Fig. 2a:
PM3M_PEAKS = [
    # (hkl, s=h2+k2+l2, mult, Q_obs, parity, A_obs, dA_obs, A_fit)
    ("100", 1,  6, 1.9437, "odd",  0.585, 0.186, 0.651),
    ("110", 2, 12, 2.7484, "even", 0.771, 0.218, 0.738),
    ("111", 3,  8, 3.3664, "odd",  0.081, 0.164, 0.099),
    ("200", 4,  6, 3.8862, "even", 0.086, 0.045, 0.122),
    ("210", 5, 24, 4.3437, "odd",  0.085, 0.068, 0.096),
    ("211", 6, 24, 4.7579, "even", 0.127, 0.074, 0.099),
    ("300", 9, 30, 5.8293, "odd",  0.035, 0.048, 0.037),
]

# Dolui et al. (arXiv:2310.07562, SM_arxiv.tex lines 364-388) CASTEP PBEsol Im-3m Mg4Ir3H6:
DOLUI_IM3M_A_PRIM = 5.51451            # BCC primitive cell length (A), alpha=beta=gamma=109.47122 deg
DOLUI_IM3M_V_PRIM = 129.091873959026   # primitive volume (A^3) for 4 CsCl subcells (Mg4Ir3H6 = MgIr0.75H1.5)
DOLUI_IM3M_U_H = 0.7600830742351       # fractional H coordinate in primitive BCC cell

# Cromer-Mann atomic X-ray form factor coefficients (Int. Tables Crystallogr. C):
CROMER_MANN = {
    "Ir": ([30.5296, 19.1235, 15.5133, 7.6261], [1.9163, 0.2584, 9.7976, 46.7577], 4.1704),
    "Mg": ([ 5.4204,  2.1735,  1.2269, 2.3073], [2.8275, 79.2611, 0.3808,  7.1937], 0.8584),
    "H":  ([ 0.489918, 0.262003, 0.196767, 0.049879], [20.6593, 7.74039, 49.5519, 2.20159], 0.001305),
}

# Coherent neutron scattering lengths in fm (Sears, Neutron News 3, 26-37, 1992):
B_NEUTRON = {"Ir": 10.6, "Mg": 5.375, "D": 6.671, "H": -3.739}


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def bm3_P(V, V0, K0, Kp):
    x = (V0 / V) ** (1.0 / 3.0)
    return 1.5 * K0 * (x**7 - x**5) * (1.0 + 0.75 * (Kp - 4.0) * (x**2 - 1.0))


def bm3_dPdV(V, V0, K0, Kp):
    eps = 1e-6 * V
    return (bm3_P(V + eps, V0, K0, Kp) - bm3_P(V - eps, V0, K0, Kp)) / (2.0 * eps)


def bm3_V_scalar(P, V0, K0, Kp):
    return brentq(lambda v: bm3_P(v, V0, K0, Kp) - P, 0.3 * V0, 1.3 * V0)


def bm3_V(P_arr, V0, K0, Kp):
    return np.array([bm3_V_scalar(float(p), V0, K0, Kp) for p in P_arr])


def f_xray0(el, q):
    s = q / (4.0 * math.pi)
    a, b, c = CROMER_MANN[el]
    return c + sum(ai * math.exp(-bi * s * s) for ai, bi in zip(a, b))


def lp_Q(q, lam=1.5406):
    # Integrated powder intensity over dQ = (2*pi/lam)*cos(theta)*d(2theta):
    # cos(theta) Jacobian cancels 1/cos(theta) in Bragg-Brentano LP factor.
    sinth = q * lam / (4.0 * math.pi)
    th = math.asin(sinth)
    return (1.0 + math.cos(2.0 * th) ** 2) / (math.sin(th) ** 2)


def pv(q, q0, amp, fw, eta):
    sig = fw / (2.0 * math.sqrt(2.0 * math.log(2.0)))
    gam = fw / 2.0
    return amp * (eta / (1.0 + ((q - q0) / gam) ** 2) + (1.0 - eta) * np.exp(-0.5 * ((q - q0) / sig) ** 2))


def pv_area(amp, fw, eta):
    return amp * fw * (eta * math.pi / 2.0 + (1.0 - eta) * math.sqrt(math.pi / math.log(2.0)) / 2.0)


def gen_pm3m_orbit(xyz):
    pts = set()
    x, y, z = xyz
    for p in ((x, y, z), (x, z, y), (y, x, z), (y, z, x), (z, x, y), (z, y, x)):
        for sx in (1, -1):
            for sy in (1, -1):
                for sz in (1, -1):
                    pt = tuple(round((s * c) % 1.0, 6) for s, c in zip((sx, sy, sz), p))
                    pt = tuple(0.0 if abs(v - 1.0) < 1e-5 or abs(v) < 1e-5 else v for v in pt)
                    pts.add(pt)
    return np.array(sorted(pts), dtype=float)


# =============================================================================
# SUITE 1: COLD-COMPRESSION DAC BM3 EOS AUDIT (0.35 - 27.6 GPa)
# =============================================================================

def run_suite_1():
    print("=" * 78)
    print("SUITE 1: Cold-Compression DAC BM3 Equation of State (0.35 - 27.6 GPa)")
    print("=" * 78)
    P_dat, V_dat = PV_DAC[:, 0], PV_DAC[:, 1]
    sig_P = np.full_like(P_dat, 0.500)
    sig_V = 0.005 * V_dat

    def res_ev(par):
        dPdV = bm3_dPdV(V_dat, *par)
        seff = np.sqrt(sig_P**2 + (dPdV * sig_V) ** 2)
        return (bm3_P(V_dat, *par) - P_dat) / seff

    r_unw_P = least_squares(lambda par: bm3_P(V_dat, *par) - P_dat, [33.7, 94.0, 4.7])
    r_ev = least_squares(res_ev, [33.7, 94.0, 4.7])
    r_unw_V = least_squares(lambda par: bm3_V(P_dat, *par) - V_dat, [33.7, 94.0, 4.7])
    r_bm2 = least_squares(lambda par: res_ev([par[0], par[1], 4.0]), [33.7, 94.0])

    P_han = bm3_P(V_dat, *HANSEN_BM3)
    V_han = bm3_V(P_dat, *HANSEN_BM3)
    rms_P = float(np.sqrt(np.mean((P_han - P_dat) ** 2)))
    rms_V = float(np.sqrt(np.mean((V_han - V_dat) ** 2)))
    chi2_han = float(np.sum(res_ev(HANSEN_BM3) ** 2))

    J_ev = r_ev.jac
    err_ev = np.sqrt(np.diag(np.linalg.inv(J_ev.T @ J_ev)))
    J_up = r_unw_P.jac
    s2_up = float(np.sum(r_unw_P.fun**2)) / (len(P_dat) - 3)
    err_up = np.sqrt(np.diag(np.linalg.inv(J_up.T @ J_up) * s2_up))
    J_bm2 = r_bm2.jac
    err_bm2 = np.sqrt(np.diag(np.linalg.inv(J_bm2.T @ J_bm2)))

    print(f"  Hansen red BM3 curve : V0={HANSEN_BM3[0]:.4f} A^3 (a0={HANSEN_BM3[0]**(1/3):.4f} A), "
          f"K0={HANSEN_BM3[1]:.2f} GPa, K'={HANSEN_BM3[2]:.3f}")
    print(f"    vs 12 DAC points   : rms_P={rms_P:.3f} GPa, rms_V={rms_V:.4f} A^3, chi2_eff={chi2_han:.3f} (df=9)")
    print(f"  Unweighted P(V) BM3  : V0={r_unw_P.x[0]:.4f}({err_up[0]:.4f}), K0={r_unw_P.x[1]:.2f}({err_up[1]:.2f}), "
          f"K'={r_unw_P.x[2]:.3f}({err_up[2]:.3f})")
    print(f"  Eff-Var P(V) BM3     : V0={r_ev.x[0]:.4f}({err_ev[0]:.4f}), K0={r_ev.x[1]:.2f}({err_ev[1]:.2f}), "
          f"K'={r_ev.x[2]:.3f}({err_ev[2]:.3f}), chi2_eff={np.sum(r_ev.fun**2):.3f}")
    print(f"  Unweighted V(P) BM3  : V0={r_unw_V.x[0]:.4f}, K0={r_unw_V.x[1]:.2f}, K'={r_unw_V.x[2]:.3f}")
    print(f"  Eff-Var BM2 (K'=4)   : V0={r_bm2.x[0]:.4f}({err_bm2[0]:.4f}), K0={r_bm2.x[1]:.2f}({err_bm2[1]:.2f}), "
          f"chi2_eff={np.sum(r_bm2.fun**2):.3f} (df=10)")

    assert abs(HANSEN_BM3[0] - 33.659) < 0.01
    assert rms_P < 0.35 and rms_V < 0.07 and chi2_han < 2.0
    assert 33.60 < r_ev.x[0] < 33.75
    assert 85.0 < r_ev.x[1] < 96.0
    print("  [PASS] Suite 1 verified.\n")


# =============================================================================
# SUITE 2: VOLUME CALIBRATION, CONDITIONAL (delta=0) & VACANCY-WIDENED x(delta)
# =============================================================================

def run_suite_2():
    print("=" * 78)
    print("SUITE 2: Volume Calibration, Conditional (1:1) & Vacancy-Widened x(delta)")
    print("=" * 78)

    # 7 same-system PBEsol benchmarks (Alexandria VASP PBEsol + Hansen CASTEP PBEsol) vs 300 K Exp
    pbesol_calib = [
        ("hcp Mg (per at)",       "agm002159593", 22.4829, 23.240),
        ("fcc Ir (per at)",       "agm003284823", 14.0739, 14.145),
        ("fcc Rh (per at)",       "agm003157177", 13.4613, 13.755),
        ("rutile MgH2 (f.u.)",    "agm002070690", 30.0297, 30.822),
        ("CsCl MgRh (Z=1)",       "agm002161092", 29.3452, 29.766),
        ("MgRhH1 (x->1.00)",      "agm002153892", 32.8554, 33.293),  # Bonhomme MgRhD0.94: 33.093 + 0.06*3.33
        ("Mg2IrH5 (Z=4 CASTEP)",  "Hansen-2024",  287.950, 295.10),
    ]
    ratios_ps = np.array([ve / vd for _, _, vd, ve in pbesol_calib])
    r_ps_mean = float(np.mean(ratios_ps))
    r_ps_sd = float(np.std(ratios_ps, ddof=1))
    r_ps_pred_sd = r_ps_sd * math.sqrt(1.0 + 1.0 / len(ratios_ps))
    df_ps = len(ratios_ps) - 1
    r_ps_hyd_mean = float(np.mean(ratios_ps[[3, 5, 6]]))

    print(f"  PBEsol (7 phases): r_mean={r_ps_mean:.4f}, sample_SD={r_ps_sd:.4f}, pred_SD={r_ps_pred_sd:.4f} (df={df_ps})")
    print(f"  PBEsol (3 hydrides only): r_hyd_mean={r_ps_hyd_mean:.4f}")

    # 6 same-system Alexandria PBE benchmarks vs 300 K Exp
    pbe_calib = [
        ("hcp Mg (per at)",     "agm002159593", 23.0210, 23.240),
        ("fcc Ir (per at)",     "agm003284823", 14.5392, 14.145),
        ("fcc Rh (per at)",     "agm003157177", 14.1655, 13.755),
        ("rutile MgH2 (f.u.)",  "agm002070690", 30.0870, 30.822),
        ("CsCl MgRh (Z=1)",     "agm002161092", 30.3940, 29.766),
        ("Mg2IrH5 (Z=4 I4mm)",  "agm005867299", 290.904, 295.10),
    ]
    ratios_pbe = np.array([ve / vd for _, _, vd, ve in pbe_calib])
    r_pbe_mean = float(np.mean(ratios_pbe))
    r_pbe_sd = float(np.std(ratios_pbe, ddof=1))
    r_pbe_pred_sd = r_pbe_sd * math.sqrt(1.0 + 1.0 / len(ratios_pbe))
    df_pbe = len(ratios_pbe) - 1
    print(f"  PBE    (6 phases): r_mean={r_pbe_mean:.4f}, sample_SD={r_pbe_sd:.4f}, pred_SD={r_pbe_pred_sd:.4f} (df={df_pbe})")

    # Alexandria PBEsol CsCl-derived MgIrHx (Z=1, fully occupied 1:1 lattice, delta = 0)
    v_ps = {
        0: (29.3581, "agm002160748 Pm-3m"),
        1: (32.5557, "agm002216403 P4/mmm"),
        2: (37.1997, "agm002215676 P4/mmm"),
        3: (43.4706, "agm002339932 Pm-3m"),
    }
    V_dac, s_dac = 33.66, 0.10
    V_xrd, s_xrd = 33.85, 0.10

    print("\n  [A] Conditional on fully occupied 1:1 Mg:Ir lattice (delta = 0):")
    t_vals = {}
    p_vals = {}
    for x, (vd, tag) in v_ps.items():
        vc = vd * r_ps_mean
        sc = vd * r_ps_pred_sd
        st_dac = math.hypot(sc, s_dac)
        td = (vc - V_dac) / st_dac
        pd = float(2.0 * stats.t.sf(abs(td), df=df_ps))
        st_xrd = math.hypot(sc, s_xrd)
        tx = (vc - V_xrd) / st_xrd
        sc_dis = math.hypot(sc, 0.015 * vc if x in (1, 2) else 0.0)
        z_dis = (vc - V_dac) / math.hypot(sc_dis, s_dac)
        t_vals[x], p_vals[x] = td, pd
        print(f"    x={x} ({tag:20s}): V_DFT={vd:7.4f} -> V_cal={vc:5.2f}+/-{sc:.2f} | "
              f"DAC: dV={vc-V_dac:+6.2f}, t={td:+6.2f} (p={pd:.2e}, z_dis={z_dis:+6.2f}) | XRD: t={tx:+6.2f}")

    # Cross-check OQMD PBE end-members (entry 306282 CsCl-MgIr V=30.1324, entry 1488910/5863323 Pm-3m MgIrH3 V=43.9570)
    print("\n  OQMD PBE cross-check (6-phase Alexandria PBE calibration, df=5, delta = 0):")
    for x, vd, eid in [(0, 30.1324, "oqmd:306282"), (3, 43.9570, "oqmd:5863323")]:
        vc = vd * r_pbe_mean
        sc = vd * r_pbe_pred_sd
        td = (vc - V_dac) / math.hypot(sc, s_dac)
        pd = float(2.0 * stats.t.sf(abs(td), df=df_pbe))
        print(f"    x={x} ({eid:12s}): V_PBE={vd:7.4f} -> V_cal={vc:5.2f}+/-{sc:.2f} | DAC: t={td:+6.2f} (p={pd:.2e})")
        assert abs(td) > 4.0

    # Contrast Delta V / H in MgIrHx vs Mg2IrH5/6/7 (CASTEP PBEsol in 2406.09538: Z=4 volumes 287.95, 287.34, 289.15 A^3)
    dV_mgir = [v_ps[i + 1][0] - v_ps[i][0] for i in range(3)]
    dV_mg2ir = [(287.34 - 287.95) / 4.0, (289.15 - 287.34) / 4.0]
    print(f"\n  Stepwise dV/H in CsCl-MgIrHx (PBEsol, delta=0): {[round(v, 3) for v in dV_mgir]} A^3/H")
    print(f"  Stepwise dV/H in FCC Mg2IrH5/6/7              : {[round(v, 3) for v in dV_mg2ir]} A^3/H")

    # Continuous x inversion at delta = 0 (PCHIP & CubicSpline + 50,000-draw Student-t MC)
    xs = np.array([0.0, 1.0, 2.0, 3.0])
    vs_raw = np.array([v_ps[i][0] for i in range(4)])
    f_v_pchip = PchipInterpolator(xs, vs_raw)
    inv_pchip = PchipInterpolator(vs_raw, xs)
    inv_cspl = CubicSpline(vs_raw, xs)
    rng = np.random.default_rng(2026)
    Nmc = 50000
    r_samp = r_ps_mean + r_ps_pred_sd * rng.standard_t(df=df_ps, size=Nmc)
    v_dac_samp = V_dac + s_dac * rng.normal(size=Nmc)
    v_xrd_samp = V_xrd + s_xrd * rng.normal(size=Nmc)

    ci_out = {}
    print("\n  Continuous stoichiometry inversion conditional on delta = 0 (fully occupied 1:1):")
    for lbl, vo, vsamp in [("DAC V0=33.66(10)", V_dac, v_dac_samp), ("XRD V0=33.85(10)", V_xrd, v_xrd_samp)]:
        xp = float(inv_pchip(vo / r_ps_mean))
        xc = float(inv_cspl(vo / r_ps_mean))
        x_mc = inv_pchip(np.clip(vsamp / r_samp, vs_raw[0], vs_raw[-1]))
        lo, hi = [float(z) for z in np.percentile(x_mc, [2.5, 97.5])]
        x_dis1 = float(inv_pchip(vo / (r_ps_mean * 1.010)))
        x_hyd = float(inv_pchip(vo / r_ps_hyd_mean))
        ci_out[lbl] = (xp, lo, hi)
        print(f"    {lbl}: x_PCHIP={xp:.3f}, x_Spline={xc:.3f}, MC_95%CI=[{lo:.3f}, {hi:.3f}] "
              f"(+1% disorder -> {x_dis1:.3f}; hydride r -> {x_hyd:.3f})")

    # Direct 4d->5d Bonhomme MgRh/MgRhD0.94 empirical scaling (conditional on delta = 0)
    V_mgir0_emp = 29.3581 * (29.766 / 29.3452)
    dV_mgarh = (33.093 - 29.766) / 0.94
    x_emp_dac = (V_dac - V_mgir0_emp) / dV_mgarh
    x_emp_xrd = (V_xrd - V_mgir0_emp) / dV_mgarh
    print(f"  Direct Bonhomme 4d->5d scaling (delta=0, V0_MgIr={V_mgir0_emp:.3f}, dV/D={dV_mgarh:.3f}): "
          f"x(DAC)={x_emp_dac:.3f}, x(XRD)={x_emp_xrd:.3f}")

    # [B] Ir-vacancy stoichiometry widening: Dolui et al. Im-3m Mg4Ir3H6 (MgIr0.75H1.5) anchor
    print("\n  [B] Widened stoichiometry bounds with disordered Ir vacancies MgIr_{1-delta}H_x:")
    a_conv_im = DOLUI_IM3M_A_PRIM * 2.0 / math.sqrt(3.0)
    V_sub_im = DOLUI_IM3M_V_PRIM / 4.0
    V_sub_im_cal = V_sub_im * r_ps_mean
    s_sub_im_cal = V_sub_im * r_ps_pred_sd
    t_im_dac = (V_sub_im_cal - V_dac) / math.hypot(s_sub_im_cal, s_dac)
    p_im_dac = float(2.0 * stats.t.sf(abs(t_im_dac), df=df_ps))
    t_im_xrd = (V_sub_im_cal - V_xrd) / math.hypot(s_sub_im_cal, s_xrd)
    c2v = 71.5228 / 71.8359  # Alexandria VASP PBEsol / Dolui CASTEP PBEsol on Fm-3m Mg2IrH6
    V_sub_im_vasp = V_sub_im * c2v
    V_sub_im_castep_cal = V_sub_im * (295.10 / 287.950)
    delta_6f_im = 2.0 * (DOLUI_IM3M_U_H - 0.75)

    V_0_x15 = float(f_v_pchip(1.50))
    dV_vac_raw = (V_0_x15 - V_sub_im) / 0.25
    dV_vac_c2v = (V_0_x15 - V_sub_im_vasp) / 0.25
    omega_ir_ps = 14.0739

    print(f"    Dolui Im-3m Mg4Ir3H6 (MgIr0.75H1.5): a_conv={a_conv_im:.5f} A, V_sub_PBEsol={V_sub_im:.4f} A^3")
    print(f"      Calibrated 300 K V_sub = {V_sub_im_cal:.3f} +/- {s_sub_im_cal:.3f} A^3 "
          f"(CASTEP->VASP: {V_sub_im_vasp*r_ps_mean:.3f}; CASTEP Mg2IrH5 r: {V_sub_im_castep_cal:.3f} A^3)")
    print(f"      vs DAC 33.66(10): dV={V_sub_im_cal-V_dac:+.3f} A^3, t={t_im_dac:+.2f} (p={p_im_dac:.3e}) | vs XRD: t={t_im_xrd:+.2f}")
    print(f"      Im-3m H off-centering from ideal CsCl 3c along 6f: delta_6f = {delta_6f_im:.4f} ({(DOLUI_IM3M_U_H-0.75)*a_conv_im:.4f} A)")
    print(f"    Anchored Ir-vacancy contraction (vs V_PBEsol(0, 1.5)={V_0_x15:.4f} A^3):")
    print(f"      dV_vac = {dV_vac_raw:.3f} A^3/Ir ({100*dV_vac_raw/omega_ir_ps:.1f}% Omega_Ir) "
          f"[with CASTEP->VASP offset: {dV_vac_c2v:.3f} A^3/Ir, {100*dV_vac_c2v/omega_ir_ps:.1f}% Omega_Ir]")

    print(f"\n    (delta, x) trade-off table [dV_vac = {dV_vac_raw:.3f} A^3/Ir]:")
    print(f"    {'delta':>6s} | {'x_DAC':>6s} {'95% CI DAC':>16s} | {'x_DAC(+1.5%dis)':>15s} | "
          f"{'x_XRD':>6s} {'95% CI XRD':>16s} | {'H/Ir':>5s} | {'Vcal(0)':>7s} {'Vcal(2)':>7s} {'Vcal(3)':>7s}")
    x_by_delta = {}
    for delta in (0.00, 0.05, 0.10, 0.15, 0.178, 0.20, 0.25, 0.30, 0.35, 0.462):
        shift = delta * dV_vac_raw
        xd = float(inv_pchip(V_dac / r_ps_mean + shift))
        xd_dis = float(inv_pchip(V_dac / (r_ps_mean * 1.015) + shift))
        xx = float(inv_pchip(V_xrd / r_ps_mean + shift))
        xmc_d = inv_pchip(np.clip(v_dac_samp / r_samp + shift, vs_raw[0], vs_raw[-1]))
        xmc_x = inv_pchip(np.clip(v_xrd_samp / r_samp + shift, vs_raw[0], vs_raw[-1]))
        lo_d, hi_d = [float(z) for z in np.percentile(xmc_d, [2.5, 97.5])]
        lo_x, hi_x = [float(z) for z in np.percentile(xmc_x, [2.5, 97.5])]
        v0c = (vs_raw[0] - shift) * r_ps_mean
        v2c = (vs_raw[2] - shift) * r_ps_mean
        v3c = (vs_raw[3] - shift) * r_ps_mean
        x_by_delta[delta] = (xd, lo_d, hi_d, v0c, v2c, v3c)
        print(f"    {delta:6.3f} | {xd:6.3f} [{lo_d:5.3f}, {hi_d:5.3f}] | {xd_dis:15.3f} | "
              f"{xx:6.3f} [{lo_x:5.3f}, {hi_x:5.3f}] | {xd/(1-delta):5.2f} | {v0c:7.2f} {v2c:7.2f} {v3c:7.2f}")
    delta_x2_dac = (vs_raw[2] - V_dac / r_ps_mean) / dV_vac_raw
    print(f"    Exact Ir-vacancy fraction where x_DAC reaches 2.00: delta = {delta_x2_dac:.4f}")

    # Sensitivity at delta = 0.25 across dV_vac and local H-expansion slopes
    print("\n    Sensitivity at delta = 0.25 (MgIr0.75Hx, DAC 33.66 A^3):")
    for dv in (8.00, dV_vac_raw, dV_vac_c2v, 11.50):
        xd_s = float(inv_pchip(V_dac / r_ps_mean + 0.25 * dv))
        print(f"      dV_vac = {dv:5.2f} A^3/Ir ({100*dv/omega_ir_ps:4.1f}% Omega_Ir): x_DAC = {xd_s:.3f} (H/Ir = {xd_s/0.75:.2f})")
    for sl_lbl, sl in [("PBEsol 1->2 (4.74 A^3/H)", 4.644 * r_ps_mean),
                       ("Bonhomme MgRhD (3.54 A^3/H)", 3.539),
                       ("Peisl metal-H (2.90 A^3/H)", 2.90)]:
        xl_d = 1.50 + (V_dac - V_sub_im_cal) / sl
        xl_x = 1.50 + (V_xrd - V_sub_im_cal) / sl
        print(f"      Local expansion above MgIr0.75H1.5 ({sl_lbl}): x_DAC = {xl_d:.3f}, x_XRD = {xl_x:.3f}")

    # Assertions
    assert p_vals[0] < 1e-4 and p_vals[2] < 1e-4 and p_vals[3] < 1e-6
    assert p_vals[1] > 0.10
    assert 0.85 < ci_out["DAC V0=33.66(10)"][1] < 1.00 < ci_out["DAC V0=33.66(10)"][2] < 1.40
    assert 1.05 < x_emp_dac < 1.15
    # Vacancy assertions: MgIr0.75H1.5 calibrated volume is strictly below 33.66 A^3 -> x(0.25) > 1.5
    assert V_sub_im_cal < 33.10 < V_dac
    assert x_by_delta[0.25][0] > 1.60 and x_by_delta[0.25][1] > 1.45 and x_by_delta[0.25][2] > 1.80
    # Unconditional exclusion of x=0 and x=3 across the full XRD Dchi2<=1 range delta in [0, 0.462]
    assert all(x_by_delta[d][3] < 30.0 for d in x_by_delta)  # V_cal(x=0) < 30.0 << 33.66
    assert all(x_by_delta[d][5] > 39.5 for d in x_by_delta)  # V_cal(x=3) >= 39.79 >> 33.66
    assert 0.40 < delta_x2_dac < 0.462
    print("  [PASS] Suite 2 verified.\n")
    return r_ps_mean, dV_vac_raw


# =============================================================================
# SUITE 3: FULL 0-27.6 GPa EXCESS VOLUME Delta V_H(P) & K0 SYSTEMATICS
# =============================================================================

def run_suite_3(r_ps_mean, dV_vac_raw):
    print("=" * 78)
    print("SUITE 3: Full 0-27.6 GPa Delta V_H(P) & Bulk-Modulus Systematics")
    print("=" * 78)

    # Elemental room-temperature volumes (A^3/at) and bulk moduli (GPa):
    # Mg: 23.240 A^3, 35.6 GPa; Rh: 13.755 A^3, 269 GPa; Ir: 14.145 A^3, 355 GPa.
    def vrh_K(V1, K1, V2, K2):
        f1 = V1 / (V1 + V2)
        f2 = 1.0 - f1
        Kv = f1 * K1 + f2 * K2
        Kr = 1.0 / (f1 / K1 + f2 / K2)
        return Kv, Kr, 0.5 * (Kv + Kr)

    _, _, Kvrh_rh = vrh_K(23.240, 35.6, 13.755, 269.0)
    _, _, Kvrh_ir = vrh_K(23.240, 35.6, 14.145, 355.0)
    _, _, Kvrh_mgrich = vrh_K(1.42 * 23.240, 35.6, 0.58 * 14.145, 355.0)
    K_jarvis_mgrh = 121.47  # NIST-JARVIS dft_3d_JVASP-20106 CsCl-MgRh
    K_mgir_scaled = K_jarvis_mgrh * (Kvrh_ir / Kvrh_rh)
    K_mgrich_scaled = K_jarvis_mgrh * (Kvrh_mgrich / Kvrh_rh)

    print(f"  VRH MgRh={Kvrh_rh:.1f} GPa (JARVIS JVASP-20106={K_jarvis_mgrh:.2f} GPa, scale={K_jarvis_mgrh/Kvrh_rh:.3f})")
    print(f"  VRH MgIr={Kvrh_ir:.1f} GPa -> Scaled K0(CsCl-MgIr) = {K_mgir_scaled:.1f} GPa")
    print(f"  Hypothetical H-free Mg1.42Ir0.58: VRH={Kvrh_mgrich:.1f} GPa (scaled={K_mgrich_scaled:.1f} GPa)")

    V0_host = 29.3581 * r_ps_mean
    dV_rows = []
    for P, Vexp in PV_DAC:
        d120 = Vexp - bm3_V_scalar(P, V0_host, 120.0, 4.5)
        d140 = Vexp - bm3_V_scalar(P, V0_host, 140.0, 4.5)
        d160 = Vexp - bm3_V_scalar(P, V0_host, 160.0, 4.5)
        dV_rows.append((P, Vexp, d120, d140, d160))
    print(f"  Delta V_H(P) [delta=0, V0_host={V0_host:.2f} A^3, K'=4.5]:")
    print(f"    P= 0.35 GPa: +{dV_rows[0][2]:.3f} (K=120), +{dV_rows[0][3]:.3f} (K=140), +{dV_rows[0][4]:.3f} (K=160) A^3")
    print(f"    P=10.88 GPa: +{dV_rows[6][2]:.3f} (K=120), +{dV_rows[6][3]:.3f} (K=140), +{dV_rows[6][4]:.3f} (K=160) A^3")
    print(f"    P=27.60 GPa: +{dV_rows[-1][2]:.3f} (K=120), +{dV_rows[-1][3]:.3f} (K=140), +{dV_rows[-1][4]:.3f} (K=160) A^3")

    # Check H-free Ir-vacant host (delta=0.25): smaller V0_host -> EVEN LARGER Delta V_H(P)
    V0_host_vac25 = (29.3581 - 0.25 * dV_vac_raw) * r_ps_mean
    dV_vac25_27 = PV_DAC[-1, 1] - bm3_V_scalar(PV_DAC[-1, 0], V0_host_vac25, 160.0, 4.5)
    print(f"  Ir-vacant H-free host (delta=0.25, V0_host={V0_host_vac25:.2f} A^3): "
          f"Delta V_H(27.60 GPa, K=160) = +{dV_vac25_27:.3f} A^3 (even larger)")

    dV0 = HANSEN_BM3[0] - V0_host
    for Kh in (120.0, 140.0, 160.0):
        KH = dV0 / (HANSEN_BM3[0] / HANSEN_BM3[1] - V0_host / Kh)
        print(f"  Reuss partial H bulk modulus (delta=0, K_host={Kh:.0f} GPa): K_H = {KH:.1f} GPa")
        assert 15.0 < KH < 50.0

    assert all(r[4] > 1.50 for r in dV_rows)
    assert all(r[2] > 2.30 for r in dV_rows)
    assert dV_vac25_27 > 3.50
    print("  [PASS] Suite 3 verified.\n")


# =============================================================================
# SUITE 4: FUNCTIONAL-DEPENDENT & ENTROPY-SENSITIVE AUTOCLAVE THERMODYNAMICS
# =============================================================================

def run_suite_4():
    print("=" * 78)
    print("SUITE 4: DFT-Functional-Dependent & Entropy-Sensitive Thermodynamics (723 K)")
    print("=" * 78)

    kB = 8.617333262e-5   # eV/K
    R_gas = 8.314462618   # J/(mol K)
    T = 723.15            # 450 C (Hansen et al. autoclave)
    T_bon = 748.15        # 475 C (Bonhomme 1995 p. 53 & Yvon-Renaudin Sec. 3.14 MgRh synthesis)
    B_H2 = 16.4e-6        # m^3/mol experimental second virial coeff of H2 near 723-748 K

    def fugacity_H2(P_bar, temp):
        phi = math.exp(B_H2 * (P_bar * 1e5) / (R_gas * temp))
        return P_bar * phi, phi

    # Experimental Mg + H2 <-> MgH2 van 't Hoff equilibrium (Stampfer 1960 / Bogdanovic 1999):
    dH_mgh2 = -74500.0  # J/mol H2
    dS_mgh2 = -135.0    # J/(mol K)
    f_eq_mgh2 = math.exp(dH_mgh2 / (R_gas * T) - dS_mgh2 / R_gas)
    f_eq_mgh2_748 = math.exp(dH_mgh2 / (R_gas * T_bon) - dS_mgh2 / R_gas)
    P_eq_mgh2 = brentq(lambda p: fugacity_H2(p, T)[0] - f_eq_mgh2, 1.0, 200.0)
    f150, phi150 = fugacity_H2(150.0, T)
    f250, phi250 = fugacity_H2(250.0, T)
    f130_723, phi130_723 = fugacity_H2(130.0, T)
    f130_748, phi130_748 = fugacity_H2(130.0, T_bon)
    dmu150 = 0.5 * kB * T * math.log(f150 / f_eq_mgh2)
    dmu250 = 0.5 * kB * T * math.log(f250 / f_eq_mgh2)
    TS_ln3 = kB * T * math.log(3.0)
    TS_latgas = -3.0 * kB * T * ((1.0 / 3.0) * math.log(1.0 / 3.0) + (2.0 / 3.0) * math.log(2.0 / 3.0))

    print(f"  Mg/MgH2 van 't Hoff: 723.15 K -> f_eq={f_eq_mgh2:.2f} bar (P_eq={P_eq_mgh2:.2f} bar); "
          f"748.15 K -> f_eq={f_eq_mgh2_748:.2f} bar")
    print(f"  H2 fugacity: 130 bar (748 K) -> {f130_748:.2f} bar; 130 bar (723 K) -> {f130_723:.2f} bar; "
          f"150 bar (723 K) -> {f150:.2f} bar (dmu_H={dmu150:+.4f} eV/H); 250 bar -> {f250:.2f} bar")
    print(f"  Config entropy at 723.15 K (x=1,2 on 3c): T*kB*ln3={TS_ln3*1e3:.2f} meV/fu, "
          f"T*S_latgas={TS_latgas*1e3:.2f} meV/fu")

    # Exact total energies per formula unit (eV) from Alexandria PBEsol & Alexandria SCAN
    E_ps = {
        "Mg": -3.434271 / 2.0,          # agm002159593
        "MgH2": -17.705065 / 2.0,       # agm002070690 (rutile)
        "MgIr0": -11.906126,            # agm002160748
        "MgIr1": -15.647593,            # agm002216403
        "MgIr2": -19.202819,            # agm002215676
        "MgIr3": -22.519224,            # agm002339932
        "MgRh0": -10.611080,            # agm002161092
        "MgRh1": -14.410670,            # agm002153892
        "MgRh2": -18.054449,            # agm002153079
        "MgRh3": -21.422339,            # agm002153282
    }
    E_sc = {
        "Mg": -9.936159 / 2.0,          # agm002159593
        "MgH2": -25.429422 / 2.0,       # agm002070690
        "MgIr0": -76.811718,            # agm002160748
        "MgIr1": -80.632483,            # agm002216403
        "MgIr2": -84.264208,            # agm002215676
        "MgIr3": -87.618162,            # agm002339932
        "MgRh0": -39.803652,            # agm002161092
        "MgRh1": -43.687167,            # agm002153892
        "MgRh2": -47.402484,            # agm002153079
        "MgRh3": -50.857328,            # agm002153282
    }

    ddH_12 = {}
    ddH_01 = {}
    res_func = {}
    for fname, E in [("Alexandria PBEsol", E_ps), ("Alexandria SCAN", E_sc)]:
        muH = 0.5 * (E["MgH2"] - E["Mg"])
        print(f"\n  [{fname}] mu_H(Mg/MgH2) = {muH:.6f} eV/H:")
        dH = {}
        for sys_n in ("MgIr", "MgRh"):
            d01 = (E[f"{sys_n}1"] - E[f"{sys_n}0"]) - muH
            d12 = (E[f"{sys_n}2"] - E[f"{sys_n}1"]) - muH
            d23 = (E[f"{sys_n}3"] - E[f"{sys_n}2"]) - muH
            dH[sys_n] = (d01, d12, d23)
            f01_S = f_eq_mgh2 * math.exp(2.0 * (d01 - TS_ln3) / (kB * T))
            f12 = f_eq_mgh2 * math.exp(2.0 * d12 / (kB * T))
            f23_S = f_eq_mgh2 * math.exp(2.0 * (d23 + TS_ln3) / (kB * T))
            phis_S = [
                (E[f"{sys_n}{x}"] - E[f"{sys_n}0"]) - x * (muH + dmu150) - (TS_ln3 if x in (1, 2) else 0.0)
                for x in range(4)
            ]
            res_func[(fname, sys_n)] = (d01, d12, d23, f01_S, f12, f23_S, phis_S)
            print(f"    {sys_n}: dH_rel = ({d01:+.4f}, {d12:+.4f}, {d23:+.4f}) eV/H | "
                  f"f_eq(w/S) = ({f01_S:.2e}, {f12:.2e}, {f23_S:.2e}) bar | "
                  f"Phi_150bar(w/S) = {[round(v, 4) for v in phis_S]}")
        ddH_01[fname] = dH["MgIr"][0] - dH["MgRh"][0]
        ddH_12[fname] = dH["MgIr"][1] - dH["MgRh"][1]

    # Third functional benchmark: OQMD PBE for full 4d MgRhHx series + MgIr 0->3 avg
    # OQMD formation energies (eV/at): MgH2 (3742): -0.18449785; MgRh (17646): -0.47604426;
    # P4/mmm MgRhH (1369878): -0.43082137; P4/mmm MgRhH2 (1374877): -0.37033780; Pm-3m MgRhH3 (1370916): -0.28022714;
    # CsCl MgIr (306282): -0.27756081; Pm-3m MgIrH3 (1488910/5863323): -0.17478916.
    dH_mgh2_oq = 3.0 * (-0.18449784617834) / 2.0
    dHf_rh0 = 2.0 * (-0.476044259583335)
    dHf_rh1 = 3.0 * (-0.430821367116949)
    dHf_rh2 = 4.0 * (-0.370337798383755)
    dHf_rh3 = 5.0 * (-0.280227135143839)
    d01_rh_pbe = (dHf_rh1 - dHf_rh0) - dH_mgh2_oq
    d12_rh_pbe = (dHf_rh2 - dHf_rh1) - dH_mgh2_oq
    d23_rh_pbe = (dHf_rh3 - dHf_rh2) - dH_mgh2_oq
    f01_rh_pbe = f_eq_mgh2 * math.exp(2.0 * (d01_rh_pbe - TS_ln3) / (kB * T))
    f12_rh_pbe = f_eq_mgh2 * math.exp(2.0 * d12_rh_pbe / (kB * T))
    f12_rh_pbe_748 = f_eq_mgh2_748 * math.exp(2.0 * d12_rh_pbe / (kB * T_bon))
    f23_rh_pbe = f_eq_mgh2 * math.exp(2.0 * (d23_rh_pbe + TS_ln3) / (kB * T))
    print("\n  [OQMD PBE] 4d control MgRhHx (intermediate between PBEsol and SCAN):")
    print(f"    MgRh: dH_rel = ({d01_rh_pbe:+.4f}, {d12_rh_pbe:+.4f}, {d23_rh_pbe:+.4f}) eV/H | "
          f"f_eq(723K, w/S) = ({f01_rh_pbe:.2e}, {f12_rh_pbe:.2e}, {f23_rh_pbe:.2e}) bar [1->2 at 748K: {f12_rh_pbe_748:.0f} bar]")

    dH_03_oqmd_perH = (5.0 * (-0.1747891591438389) - 2.0 * (-0.277560814583335)) / 3.0
    dH_rel_03_oqmd = dH_03_oqmd_perH - dH_mgh2_oq
    f_03_oqmd = f_eq_mgh2 * math.exp(2.0 * dH_rel_03_oqmd / (kB * T))
    print(f"    MgIr 0->3 avg relative to Mg/MgH2: dH_rel={dH_rel_03_oqmd:+.4f} eV/H -> f_eq_avg={f_03_oqmd:.2e} bar")

    # Functional-spread summary for 1->2 on MgRh (PBEsol -> PBE -> SCAN) and MgIr (PBEsol -> SCAN)
    spread_rh = res_func[("Alexandria SCAN", "MgRh")][1] - res_func[("Alexandria PBEsol", "MgRh")][1]
    spread_ir = res_func[("Alexandria SCAN", "MgIr")][1] - res_func[("Alexandria PBEsol", "MgIr")][1]
    print(f"\n  Functional spread on dH_rel(1->2) [SCAN - PBEsol]: MgRh={spread_rh:+.4f} eV/H, MgIr={spread_ir:+.4f} eV/H")
    print(f"  Direct DFT verdict on x=2 at 723.15 K, 150 bar:")
    print(f"    PBEsol: x=2 BELOW x=1 (Phi2={res_func[('Alexandria PBEsol', 'MgIr')][6][2]:+.4f} vs "
          f"Phi1={res_func[('Alexandria PBEsol', 'MgIr')][6][1]:+.4f} eV/fu; f_eq(1->2)={res_func[('Alexandria PBEsol', 'MgIr')][4]:.1f} bar)")
    print(f"    SCAN  : x=1 BELOW x=2 (Phi1={res_func[('Alexandria SCAN', 'MgIr')][6][1]:+.4f} vs "
          f"Phi2={res_func[('Alexandria SCAN', 'MgIr')][6][2]:+.4f} eV/fu; f_eq(1->2)={res_func[('Alexandria SCAN', 'MgIr')][4]:.2e} bar)")

    # DFT-dependent & entropy-sensitive audit of the MgRh-anchored Ir-Rh shift estimate
    dd12_scan = ddH_12["Alexandria SCAN"]
    dd12_ps = ddH_12["Alexandria PBEsol"]
    f_lb_naive = f130_723 * math.exp(2.0 * dd12_scan / (kB * T))
    # Temperature cooling factor from Bonhomme's 748.15 K (475 C) down to Hansen's 723.15 K (450 C)
    fac_T_45 = math.exp((-45000.0 / R_gas) * (1.0 / T - 1.0 / T_bon))
    fac_T_60 = math.exp((-60000.0 / R_gas) * (1.0 / T - 1.0 / T_bon))
    fac_T_74 = math.exp((-74500.0 / R_gas) * (1.0 / T - 1.0 / T_bon))
    f_anchor_723_mid = f130_748 * fac_T_60

    print("\n  DFT-shifted MgRh-anchored f_eq(1->2, MgIr, 723 K) sensitivity audit (NOT model-independent):")
    print(f"    DFT Ir-Rh shift DeltaDelta H(1->2): PBEsol={dd12_ps:+.4f}, SCAN={dd12_scan:+.4f} eV/H")
    print(f"    Naive (723 K anchor, dS=0, SCAN shift): > {f_lb_naive:.0f} bar")
    print(f"    748->723 K T-scaling factor for dH_12=(-45, -60, -74.5 kJ/mol H2): "
          f"({fac_T_45:.3f}, {fac_T_60:.3f}, {fac_T_74:.3f}) -> T-adj anchor = {f_anchor_723_mid:.1f} bar (mid)")
    print(f"    {'ddH (eV/H)':>11s} | {'ddS (J/molH2 K)':>15s} | {'f_lb no-Tcorr (bar)':>19s} | {'f_lb 748->723K (bar)':>20s}")
    ddS_2ln3 = 2.0 * R_gas * math.log(3.0)  # +18.27 J/(mol H2 K) = 1 kB ln 3 per H
    sens_grid = {}
    for ddH_val in (dd12_scan, 0.050, 0.030):
        ddS_list = (-ddS_2ln3, 0.0, ddS_2ln3, 25.0) if ddH_val == dd12_scan else (0.0, ddS_2ln3, 25.0)
        for ddS_val in ddS_list:
            f_nt = f130_723 * math.exp(2.0 * ddH_val / (kB * T) - ddS_val / R_gas)
            f_wt = f_anchor_723_mid * math.exp(2.0 * ddH_val / (kB * T) - ddS_val / R_gas)
            sens_grid[(round(ddH_val, 4), round(ddS_val, 1))] = (f_nt, f_wt)
            print(f"    {ddH_val:+11.4f} | {ddS_val:+15.2f} | {f_nt:19.1f} | {f_wt:20.1f}")

    # Entropic hull stabilization of disordered cubic MgIrH1 at 723 K
    print(f"  0 K hull distance of MgIrH1: 82.2 meV/fu (PBEsol), 108.3 meV/fu (SCAN) vs -T*S_config = -68.5 to -119.0 meV/fu at 723 K")

    # Assertions verifying BOTH functional disagreement on x=2 AND cross-functional exclusion of x=3
    assert res_func[("Alexandria PBEsol", "MgIr")][6][2] < res_func[("Alexandria PBEsol", "MgIr")][6][1]  # PBEsol favors x=2 at 150 bar
    assert 60.0 < res_func[("Alexandria PBEsol", "MgIr")][4] < 80.0
    assert res_func[("Alexandria SCAN", "MgIr")][6][1] < res_func[("Alexandria SCAN", "MgIr")][6][2]    # SCAN favors x=1 at 150 bar
    assert res_func[("Alexandria SCAN", "MgIr")][4] > 1e4
    assert res_func[("Alexandria PBEsol", "MgRh")][1] < d12_rh_pbe < res_func[("Alexandria SCAN", "MgRh")][1]  # PBEsol < PBE < SCAN
    # Entropy sensitivity assertion: +2 R ln 3 (+18.27 J/(mol H2 K)) drops T-adjusted estimate inside 100-250 bar!
    assert sens_grid[(round(dd12_scan, 4), round(ddS_2ln3, 1))][1] < 200.0
    # Cross-functional x=3 exclusion
    assert res_func[("Alexandria PBEsol", "MgIr")][5] > 1e6
    assert res_func[("Alexandria SCAN", "MgIr")][5] > 1e9
    assert f_03_oqmd > 1e4
    print("  [PASS] Suite 4 verified.\n")


# =============================================================================
# SUITE 5: XRD TEST OF YVON & RENAUDIN'S REPORTED CsCl SUBSTRUCTURE
# =============================================================================

def run_suite_5():
    print("=" * 78)
    print("SUITE 5: 1-Bar Cu K-alpha XRD Test of Yvon & Renaudin's Reported CsCl Sublattice")
    print("=" * 78)

    lam = 1.5406
    fp_ir, fpp_ir = -6.71, 8.38
    fp_mg, fpp_mg = 0.16, 0.18

    # 5A: Internal-standard calibration on 10 non-overlapping Mg2IrH5 peaks
    def loss_mg2(params):
        sc, Bir, Bmg = params
        chi2 = 0.0
        for _, m, q, typ, _, _, af in MG2_CLEAN_PEAKS:
            s2 = (q / (4.0 * math.pi)) ** 2
            fir = (f_xray0("Ir", q) + fp_ir + 1j * fpp_ir) * math.exp(-Bir * s2)
            fmg = (f_xray0("Mg", q) + fp_mg + 1j * fpp_mg) * math.exp(-Bmg * s2)
            F = 4.0 * fir if typ == "odd" else (4.0 * (fir - 2.0 * fmg) if typ == "4n+2" else 4.0 * (fir + 2.0 * fmg))
            pred = sc * m * (abs(F) ** 2) * lp_Q(q, lam)
            chi2 += ((pred - af) / (0.05 * af)) ** 2
        return chi2

    r_mg2 = minimize(loss_mg2, [3.6e-7, 0.5, 1.0], bounds=[(1e-12, None), (0.0, 5.0), (0.0, 5.0)])
    sc_mg2, Bir_cal, Bmg_cal = [float(x) for x in r_mg2.x]
    print(f"  Mg2IrH5 internal-standard calibration: sc={sc_mg2:.4e}, B_Ir={Bir_cal:.3f} A^2, B_Mg={Bmg_cal:.3f} A^2")

    # 5B: Direct raw-data (100)/(110) deconvolution & SNR on embedded WIN_100 and WIN_110
    noise_empty = float(np.std(WIN_321_EMPTY_I[:60]))
    peak_100 = float(np.max(WIN_100_I[(WIN_100_Q > 1.93) & (WIN_100_Q < 1.96)]))
    bg_100 = float(np.median(WIN_100_I[WIN_100_Q > 1.98]))
    snr_100 = (peak_100 - bg_100) / max(noise_empty, 0.35)
    print(f"  Raw Pm-3m (100) peak height={peak_100:.2f} above local bg={bg_100:.2f} (SNR > {snr_100:.1f} sigma)")

    eta_pm = 0.5
    def resid_100_110(p):
        bg10, bg11, bg20, bg21 = p[:4]
        mg200 = p[4:8]; mg220 = p[8:12]; ir111 = p[12:16]
        q100, A100, fw100, q110, A110, fw110 = p[16:22]
        r1 = bg10 + bg11 * (WIN_100_Q - 1.92) + pv(WIN_100_Q, *mg200) + pv(WIN_100_Q, q100, A100, fw100, eta_pm) - WIN_100_I
        r2 = bg20 + bg21 * (WIN_110_Q - 2.75) + pv(WIN_110_Q, *mg220) + pv(WIN_110_Q, *ir111) + pv(WIN_110_Q, q110, A110, fw110, eta_pm) - WIN_110_I
        return np.concatenate([r1, r2])

    x0_r = [0, 0, 0, 0, 1.890, 175, 0.010, 0.5, 2.672, 325, 0.013, 0.5, 2.838, 15, 0.017, 0.5,
            1.944, 20, 0.021, 2.748, 24, 0.023]
    res_r = least_squares(resid_100_110, x0_r, max_nfev=8000)
    pr = res_r.x
    Jr = res_r.jac
    s2r = float(np.sum(res_r.fun**2)) / (len(res_r.fun) - len(pr))
    covr = np.linalg.inv(Jr.T @ Jr) * s2r
    a100 = pv_area(pr[17], pr[18], eta_pm)
    a110 = pv_area(pr[20], pr[21], eta_pm)
    R_100_110 = a100 / a110
    grad_R = np.zeros(len(pr))
    grad_R[17] = R_100_110 / pr[17]; grad_R[18] = R_100_110 / pr[18]
    grad_R[20] = -R_100_110 / pr[20]; grad_R[21] = -R_100_110 / pr[21]
    sig_R = float(math.sqrt(float(grad_R @ covr @ grad_R)))
    print(f"  Direct raw-window fit (eta=0.5): Q(100)={pr[16]:.4f}, Q(110)={pr[19]:.4f}, "
          f"A(100)/A(110)={R_100_110:.3f}+/-{sig_R:.3f}")

    # 5C: 7-peak Pm-3m metal-sublattice chi2 test & continuous disorder/vacancy scans
    def pm3m_unit_I(q, parity, a_mg, a_ir, b_mg, b_ir, Bir, Bmg):
        s2 = (q / (4.0 * math.pi)) ** 2
        fir = (f_xray0("Ir", q) + fp_ir + 1j * fpp_ir) * math.exp(-Bir * s2)
        fmg = (f_xray0("Mg", q) + fp_mg + 1j * fpp_mg) * math.exp(-Bmg * s2)
        f1a = a_mg * fmg + a_ir * fir
        f1b = b_mg * fmg + b_ir * fir
        F = (f1a + f1b) if parity == "even" else (f1a - f1b)
        return (abs(F) ** 2) * lp_Q(q, lam)

    ys_o = np.array([r[5] for r in PM3M_PEAKS])
    sigs_o = np.array([r[6] for r in PM3M_PEAKS])
    w_o = 1.0 / (sigs_o ** 2)

    def fit_sublattice(a_mg, a_ir, b_mg, b_ir):
        def eval_m(Badd):
            preds = np.array([m * pm3m_unit_I(q, par, a_mg, a_ir, b_mg, b_ir, Bir_cal + Badd, Bmg_cal + Badd)
                              for _, _, m, q, par, _, _, _ in PM3M_PEAKS])
            sc = float(np.sum(w_o * preds * ys_o) / np.sum(w_o * preds**2))
            c2 = float(np.sum(w_o * (sc * preds - ys_o) ** 2))
            return c2, sc, sc * preds
        rm = minimize(lambda x: eval_m(x[0])[0], [2.0], bounds=[(-Bir_cal, 8.0)])
        c2, sc, pr_m = eval_m(float(rm.x[0]))
        return c2, float(rm.x[0]), float(pr_m[0] / pr_m[1])

    # Exact minimum of disordered Ir-vacancy model Mg(1a)Ir_{1-delta}(1b)
    r_dmin = minimize(lambda x: fit_sublattice(1.0, 0.0, 0.0, 1.0 - x[0])[0], [0.20], bounds=[(0.0, 0.85)])
    delta_best = float(r_dmin.x[0])
    c2_best, dB_best, r10_best = fit_sublattice(1.0, 0.0, 0.0, 1.0 - delta_best)

    print("\n  7-peak Pm-3m metal-sublattice test of Yvon & Renaudin CsCl arrangement (OBS chi2, df=5):")
    chi2_models = {}
    for label, a_mg, a_ir, b_mg, b_ir in [
        ("Ordered 1:1 CsCl MgIr (d=0,p=0)",   1.0, 0.0, 0.0, 1.0),
        ("Disordered Ir-vac MgIr0.90 (d=0.10)", 1.0, 0.0, 0.0, 0.90),
        (f"Disordered Ir-vac best (d={delta_best:.3f})", 1.0, 0.0, 0.0, 1.0 - delta_best),
        ("Disordered Ir-vac MgIr0.75 (d=0.25)", 1.0, 0.0, 0.0, 0.75),
        ("Disordered Ir-vac MgIr0.65 (d=0.35)", 1.0, 0.0, 0.0, 0.65),
        ("Disordered Ir-vac MgIr0.50 (d=0.50)", 1.0, 0.0, 0.0, 0.50),
        ("Antisite p=0.05",                    0.95, 0.05, 0.05, 0.95),
        ("Antisite p=0.10",                    0.90, 0.10, 0.10, 0.90),
        ("Antisite p=0.20",                    0.80, 0.20, 0.20, 0.80),
        ("Antisite p=0.25",                    0.75, 0.25, 0.25, 0.75),
        ("Full BCC disorder (p=0.50)",         0.50, 0.50, 0.50, 0.50),
        ("Mg-subst Mg1.42Ir0.58",              1.0, 0.0, 0.42, 0.58),
        ("Mg-vac Mg0.50Ir (eta=0.50)",         0.50, 0.0, 0.0, 1.0),
        ("Simple cubic Ir (no Mg)",            0.0, 0.0, 0.0, 1.0),
    ]:
        c2, dB, r10 = fit_sublattice(a_mg, a_ir, b_mg, b_ir)
        chi2_models[label] = c2
        print(f"    {label:36s}: chi2={c2:6.3f}, dB={dB:+.2f} A^2, pred (100)/(110)={r10:.3f}")

    # Delta chi2 = 1 and 4 bounds above chi2_min on delta and p (plus chi2_red=1 rescaled diagnostic)
    d_1sig = brentq(lambda d: fit_sublattice(1.0, 0.0, 0.0, 1.0 - d)[0] - (c2_best + 1.0), delta_best, 0.85)
    d_2sig = brentq(lambda d: fit_sublattice(1.0, 0.0, 0.0, 1.0 - d)[0] - (c2_best + 4.0), delta_best, 0.85)
    p_1sig = brentq(lambda p: fit_sublattice(1.0 - p, p, p, 1.0 - p)[0] - (c2_best + 1.0), 0.05, 0.50)
    p_2sig = brentq(lambda p: fit_sublattice(1.0 - p, p, p, 1.0 - p)[0] - (c2_best + 4.0), 0.05, 0.50)
    s2_xrd = c2_best / 5.0  # reduced chi2 (df = 5)
    dchi2_eff_ord = (chi2_models["Ordered 1:1 CsCl MgIr (d=0,p=0)"] - c2_best) / s2_xrd
    dchi2_eff_v25 = (chi2_models["Disordered Ir-vac MgIr0.75 (d=0.25)"] - c2_best) / s2_xrd
    d_1sig_eff_lo = brentq(lambda d: fit_sublattice(1.0, 0.0, 0.0, 1.0 - d)[0] - (c2_best + s2_xrd), 0.0, delta_best)
    d_1sig_eff_hi = brentq(lambda d: fit_sublattice(1.0, 0.0, 0.0, 1.0 - d)[0] - (c2_best + s2_xrd), delta_best, 0.85)
    print(f"  XRD non-uniqueness bounds above chi2_min={c2_best:.3f} (chi2_red={s2_xrd:.4f}, conservative dA_obs):")
    print(f"    Raw Dchi2<=1 / <=4 on delta: <= {d_1sig:.3f} / <= {d_2sig:.3f}; on p: <= {p_1sig:.3f} / <= {p_2sig:.3f}")
    print(f"    Rescaled to chi2_red=1: Dchi2_eff(1:1)={dchi2_eff_ord:.2f} vs Dchi2_eff(MgIr0.75)={dchi2_eff_v25:.2f}; "
          f"Dchi2_eff<=1 spans delta in [{d_1sig_eff_lo:.3f}, {d_1sig_eff_hi:.3f}]")

    # Lattice parameter with zero-shift from all 7 Pm-3m peaks
    ss_pm = np.array([r[1] for r in PM3M_PEAKS], dtype=float)
    qs_pm = np.array([r[3] for r in PM3M_PEAKS], dtype=float)
    coef_pm, *_ = np.linalg.lstsq(np.column_stack([np.sqrt(ss_pm), np.ones_like(ss_pm)]), qs_pm, rcond=None)
    a_xrd = float(2.0 * math.pi / coef_pm[0])
    V_xrd = a_xrd ** 3
    print(f"  1-bar XRD Pm-3m lattice (zero-shift dQ0={coef_pm[1]:+.4f}): a0={a_xrd:.4f} A, V0={V_xrd:.2f} A^3 "
          f"(cf. Yvon & Renaudin Sec. 3.14: a = 3.23 A)")

    # Hill-Howard Rietveld weight fractions at common B = (Bir_cal, Bmg_cal)
    pr_sameB = np.array([m * pm3m_unit_I(q, par, 1.0, 0.0, 0.0, 1.0, Bir_cal, Bmg_cal)
                         for _, _, m, q, par, _, _, _ in PM3M_PEAKS])
    sc_pm_sameB = float(np.sum(w_o * pr_sameB * ys_o) / np.sum(w_o * pr_sameB**2))
    q_ir111 = 2.8376
    s2_ir = (q_ir111 / (4.0 * math.pi)) ** 2
    F_ir111 = 4.0 * (f_xray0("Ir", q_ir111) + fp_ir + 1j * fpp_ir) * math.exp(-Bir_cal * s2_ir)
    sc_ir = 0.252 / (8.0 * (abs(F_ir111) ** 2) * lp_Q(q_ir111, lam))
    W_mg2 = sc_mg2 * 294.91 * 4.0 * (2 * 24.305 + 192.217 + 5 * 1.008)
    W_pm = sc_pm_sameB * V_xrd * 1.0 * (24.305 + 192.217 + 1.008)
    W_ir = sc_ir * 56.58 * 4.0 * 192.217
    W_tot = W_mg2 + W_pm + W_ir
    print(f"  Rietveld phase fractions (assuming 1:1 MgIrH): Mg2IrH5={100*W_mg2/W_tot:.1f} wt%, "
          f"Pm-3m={100*W_pm/W_tot:.1f} wt%, Ir={100*W_ir/W_tot:.1f} wt%")

    # 5D: Dolui et al. (2310.07562) ordered Im-3m Mg4Ir3H6 exclusion via (321)_BCC at Q = 3.638 A^-1
    a_im = 2.0 * 3.231
    q_321 = 2.0 * math.pi * math.sqrt(14.0) / a_im
    q_220 = 2.0 * math.pi * math.sqrt(8.0) / a_im
    ir_pos = np.array([[0, .5, .5], [.5, 0, .5], [.5, .5, 0], [.5, 0, 0], [0, .5, 0], [0, 0, .5]])
    mg_pos = np.array([[i, j, k] for i in (.25, .75) for j in (.25, .75) for k in (.25, .75)])
    def F2_im3m(g_vec, q):
        s2 = (q / (4.0 * math.pi)) ** 2
        fir = (f_xray0("Ir", q) + fp_ir + 1j * fpp_ir) * math.exp(-Bir_cal * s2)
        fmg = (f_xray0("Mg", q) + fp_mg + 1j * fpp_mg) * math.exp(-Bmg_cal * s2)
        F = fir * np.sum(np.exp(2j * math.pi * (ir_pos @ g_vec))) + fmg * np.sum(np.exp(2j * math.pi * (mg_pos @ g_vec)))
        return float(abs(F) ** 2)
    I_321_rel = (48 * F2_im3m(np.array([3, 2, 1]), q_321) * lp_Q(q_321, lam)) / (
                 12 * F2_im3m(np.array([2, 2, 0]), q_220) * lp_Q(q_220, lam))
    pred_A321 = I_321_rel * 0.771
    pred_H321 = pred_A321 / (0.028 * 1.25)
    m321 = (WIN_321_EMPTY_Q >= 3.60) & (WIN_321_EMPTY_Q <= 3.68)
    obs_321_max = float(np.max(WIN_321_EMPTY_I[m321]))
    obs_321_mean = float(np.mean(WIN_321_EMPTY_I[m321]))
    print(f"\n  Ordered Dolui Im-3m Mg4Ir3H6 superlattice test at (321)_BCC Q={q_321:.4f} A^-1:")
    print(f"    Predicted I(321)/I(110)_Cu = {I_321_rel:.3f} (area~{pred_A321:.3f}, height~{pred_H321:.2f})")
    print(f"    Observed in [3.60,3.68] (N={m321.sum()}): max={obs_321_max:.2f}, mean={obs_321_mean:.2f} -> ORDERED SUPERCELL EXCLUDED")

    # 5E: Profile chi2 bound on tetragonal distortion eps = c/a - 1 across WIN_100, WIN_110, WIN_200
    sig1 = np.sqrt(0.35**2 + 0.03 * np.maximum(WIN_100_I, 0.0))
    sig2 = np.sqrt(0.35**2 + 0.03 * np.maximum(WIN_110_I, 0.0))
    sig3 = np.sqrt(0.35**2 + 0.03 * np.maximum(WIN_200_I, 0.0))

    def fit_tet(eps):
        def resid(p):
            a0, w0, w1, eta_p, A100, A110, A200 = p[:7]
            mg200 = p[7:11]; mg220 = p[11:15]; ir111 = p[15:19]; mg400 = p[19:23]
            bg = p[23:29]
            a = a0 * (1.0 + eps) ** (-1.0 / 3.0)
            c = a0 * (1.0 + eps) ** (2.0 / 3.0)
            fw = lambda q: math.sqrt(w0 * w0 + (w1 * q) ** 2)
            qa1, qc1 = 2.0 * math.pi / a, 2.0 * math.pi / c
            m1 = (bg[0] + bg[1] * (WIN_100_Q - 1.92) + pv(WIN_100_Q, *mg200)
                  + (4.0 / 6.0) * pv(WIN_100_Q, qa1, A100, fw(qa1), eta_p)
                  + (2.0 / 6.0) * pv(WIN_100_Q, qc1, A100, fw(qc1), eta_p))
            qa2 = 2.0 * math.pi * math.sqrt(2.0) / a
            qc2 = 2.0 * math.pi * math.sqrt(1.0 / (a * a) + 1.0 / (c * c))
            m2 = (bg[2] + bg[3] * (WIN_110_Q - 2.75) + pv(WIN_110_Q, *mg220) + pv(WIN_110_Q, *ir111)
                  + (4.0 / 12.0) * pv(WIN_110_Q, qa2, A110, fw(qa2), eta_p)
                  + (8.0 / 12.0) * pv(WIN_110_Q, qc2, A110, fw(qc2), eta_p))
            qa3, qc3 = 4.0 * math.pi / a, 4.0 * math.pi / c
            m3 = (bg[4] + bg[5] * (WIN_200_Q - 3.83) + pv(WIN_200_Q, *mg400)
                  + (4.0 / 6.0) * pv(WIN_200_Q, qa3, A200, fw(qa3), eta_p)
                  + (2.0 / 6.0) * pv(WIN_200_Q, qc3, A200, fw(qc3), eta_p))
            return np.concatenate([(m1 - WIN_100_I) / sig1, (m2 - WIN_110_I) / sig2, (m3 - WIN_200_I) / sig3])

        x0 = [3.2335, 0.015, 0.006, 0.5, 22, 26, 4.0,
              1.890, 175, 0.010, 0.5, 2.672, 325, 0.013, 0.5, 2.838, 15, 0.017, 0.5, 3.778, 38, 0.017, 0.5,
              0, 0, 0, 0, 0, 0]
        lb = [3.20, 0.008, 0.002, 0.0, 0, 0, 0,
              1.87, 50, 0.005, 0, 2.65, 100, 0.005, 0, 2.81, 0, 0.005, 0, 3.75, 10, 0.005, 0,
              -10, -20, -10, -20, -10, -20]
        ub = [3.27, 0.050, 0.020, 1.0, 100, 100, 30,
              1.91, 400, 0.04, 1, 2.69, 600, 0.04, 1, 2.86, 60, 0.04, 1, 3.80, 100, 0.04, 1,
              10, 20, 10, 20, 10, 20]
        res = least_squares(resid, x0, bounds=(lb, ub), max_nfev=6000)
        return float(np.sum(res.fun**2)), len(res.fun) - len(x0)

    c2_0, dof_t = fit_tet(0.0)
    scale_t = c2_0 / dof_t
    print(f"\n  Tetragonal splitting profile test (cubic chi2={c2_0:.1f}, dof={dof_t}, red={scale_t:.2f}):")
    dchi2_eff = {}
    for eps in (-0.012, -0.008, -0.005, 0.005, 0.008, 0.0125, 0.160):
        c2_e, _ = fit_tet(eps)
        de = (c2_e - c2_0) / scale_t
        dchi2_eff[eps] = de
        print(f"    eps={eps:+.4f}: dchi2_eff={de:+7.2f}")

    # Assertions: explicitly verify BOTH CsCl ordering confirmation AND vacancy non-uniqueness!
    c2_ord = chi2_models["Ordered 1:1 CsCl MgIr (d=0,p=0)"]
    c2_v25 = chi2_models["Disordered Ir-vac MgIr0.75 (d=0.25)"]
    assert c2_best < c2_v25 < c2_ord < 0.30   # disordered Ir-vac gives lower chi2 than ideal 1:1!
    assert dchi2_eff_v25 < dchi2_eff_ord      # holds also under chi2_red=1 rescaling
    assert d_1sig > 0.40                      # XRD cannot exclude delta up to ~0.46 at 1-sigma
    assert chi2_models["Full BCC disorder (p=0.50)"] > 10.0
    assert snr_100 > 40.0
    assert obs_321_max == 0.0 and I_321_rel > 0.10
    assert dchi2_eff[0.008] > 20.0 and dchi2_eff[-0.008] > 20.0
    assert dchi2_eff[0.0125] > 100.0 and dchi2_eff[0.160] > 1000.0
    print("  [PASS] Suite 5 verified.\n")


# =============================================================================
# SUITE 6: 3D ASYMMETRIC-UNIT STERIC VOID PROOF & NEUTRON DIFFRACTION SIGNATURE
# =============================================================================

def run_suite_6():
    print("=" * 78)
    print("SUITE 6: 3D Pm-3m Steric / Switendick-Westlake Proof & NPD Predictions")
    print("=" * 78)

    r_Mg = 1.600

    # 6A: Exhaustive 3D scan of Pm-3m asymmetric unit (0 <= z <= y <= x <= 0.5), 101^3 grid
    g = np.linspace(0.0, 0.5, 101)
    X, Y, Z = np.meshgrid(g, g, g, indexing="ij")
    pts = np.column_stack([X[(Z <= Y) & (Y <= X)], Y[(Z <= Y) & (Y <= X)], Z[(Z <= Y) & (Y <= X)]])
    site_3c = np.array([0.5, 0.5, 0.0])

    void_stats = {}
    for lbl, a, d_ir_cut, d_mg_cut in [
        ("0 GPa (a=3.2288 A), d_Mg>=1.95",    3.2288, 1.50, 1.95),
        ("0 GPa (a=3.2288 A), d_Mg>=2.10",    3.2288, 1.50, 2.10),
        ("27.6 GPa (a=3.0321 A), d_Mg>=1.85", 3.0321, 1.50, 1.85),
        ("27.6 GPa (a=3.0321 A), d_Mg>=2.05", 3.0321, 1.50, 2.05),
    ]:
        d_mg = np.linalg.norm(pts, axis=1) * a
        d_ir = np.linalg.norm(pts - 0.5, axis=1) * a
        ok = (d_ir >= d_ir_cut) & (d_mg >= d_mg_cut)
        frac_pct = 100.0 * float(np.mean(ok))
        max_d3c = float(np.max(np.linalg.norm(pts[ok] - site_3c, axis=1) * a))
        void_stats[lbl] = (frac_pct, max_d3c)
        print(f"  {lbl:36s}: {frac_pct:5.2f}% of ASU, max dist from 3c = {max_d3c:.3f} A")

    a0, a27 = 3.2288, 3.0321
    d_hh_0 = a0 / math.sqrt(2.0)
    d_hh_27 = a27 / math.sqrt(2.0)
    print(f"  3c site: 0 GPa -> d(Ir-H)={a0/2:.3f}, d(Mg-H)={d_hh_0:.3f}, d(H-H)NN={d_hh_0:.3f} A (>2.10)")
    print(f"           27.6 GPa -> d(Ir-H)={a27/2:.3f}, d(Mg-H)={d_hh_27:.3f}, d(H-H)NN={d_hh_27:.3f} A (>2.10)")
    print(f"  3d site: 0 GPa -> d(Mg-H)={a0/2:.3f} A (r_h={a0/2-r_Mg:+.3f} A); "
          f"27.6 GPa -> d(Mg-H)={a27/2:.3f} A (r_h={a27/2-r_Mg:+.3f} A) -> FORBIDDEN")

    # Exact 12h conflict-graph maximum independent set under Switendick d_HH >= 2.10 A
    orb12h = gen_pm3m_orbit((0.25, 0.5, 0.0))
    adj = np.zeros((12, 12), dtype=int)
    for i in range(12):
        for j in range(12):
            if i == j:
                continue
            df = orb12h[i] - orb12h[j]
            df -= np.round(df)
            if np.linalg.norm(df) * a0 < 2.10:
                adj[i, j] = 1
    max_ind_12h = 0
    for mask in range(1 << 12):
        nodes = [i for i in range(12) if (mask >> i) & 1]
        if all(adj[nodes[p], nodes[q]] == 0 for p in range(len(nodes)) for q in range(p + 1, len(nodes))):
            if len(nodes) > max_ind_12h:
                max_ind_12h = len(nodes)
    print(f"  12h (0.25,0.5,0) Switendick graph degree={int(adj.sum(axis=1)[0])}, exact max packing = {max_ind_12h} H/cell")

    # 6B: Coherent Neutron Powder Diffraction (NPD) structure-factor contrast vs XRD
    def F_N(h, k, l, x, site="3c", b_iso=B_NEUTRON["D"], occ_ir=1.0, delta=0.03):
        F_met = B_NEUTRON["Mg"] + occ_ir * B_NEUTRON["Ir"] * ((-1) ** (h + k + l))
        if site == "3c":
            g3 = np.exp(1j * np.pi * (k + l)) + np.exp(1j * np.pi * (h + l)) + np.exp(1j * np.pi * (h + k))
            F_h = (x / 3.0) * b_iso * g3
        elif site == "3d":
            g3 = np.exp(1j * np.pi * h) + np.exp(1j * np.pi * k) + np.exp(1j * np.pi * l)
            F_h = (x / 3.0) * b_iso * g3
        elif site == "6f":
            g6 = (2.0 * np.cos(2.0 * np.pi * h * delta) * np.exp(1j * np.pi * (k + l))
                  + 2.0 * np.cos(2.0 * np.pi * k * delta) * np.exp(1j * np.pi * (h + l))
                  + 2.0 * np.cos(2.0 * np.pi * l * delta) * np.exp(1j * np.pi * (h + k)))
            F_h = (x / 6.0) * b_iso * g6
        elif site == "12h":
            g12 = np.sum(np.exp(2j * np.pi * (orb12h @ np.array([h, k, l]))))
            F_h = (x / 12.0) * b_iso * g12
        return float(np.real(F_met + F_h))

    x_extinct = (B_NEUTRON["Ir"] - B_NEUTRON["Mg"]) / B_NEUTRON["D"]
    print(f"\n  NPD (deuteride) F_N(111) extinction on 3c (delta=0) at x = {x_extinct:.4f}:")
    print(f"  {'Model':30s} | {'|F100|^2':>8s} {'|F110|^2':>8s} {'|F111|^2':>8s} {'|F200|^2':>8s} | {'R111/110':>8s} {'R200/110':>8s}")
    npd_ratios = {}
    for lbl, x, site, b_iso, occ_ir in [
        ("MgIr (x=0, delta=0)",          0.00, "3c",  B_NEUTRON["D"], 1.00),
        ("MgIrD1.0 on 3c (delta=0)",     1.00, "3c",  B_NEUTRON["D"], 1.00),
        ("MgIrD1.0 on 6f (d=0.03)",      1.00, "6f",  B_NEUTRON["D"], 1.00),
        ("MgIrD1.0 on 3d",               1.00, "3d",  B_NEUTRON["D"], 1.00),
        ("MgIrD1.0 on 12h (u=0.25)",     1.00, "12h", B_NEUTRON["D"], 1.00),
        ("MgIrD2.0 on 3c (delta=0)",     2.00, "3c",  B_NEUTRON["D"], 1.00),
        ("MgIrD3.0 on 3c (delta=0)",     3.00, "3c",  B_NEUTRON["D"], 1.00),
        ("MgIr0.82D1.50 on 3c (d=0.18)", 1.50, "3c",  B_NEUTRON["D"], 0.82),
        ("MgIr0.75D1.50 on 3c (d=0.25)", 1.50, "3c",  B_NEUTRON["D"], 0.75),
        ("MgIr0.75D1.65 on 3c (d=0.25)", 1.65, "3c",  B_NEUTRON["D"], 0.75),
        ("MgIrH1.0 on 3c (protide)",     1.00, "3c",  B_NEUTRON["H"], 1.00),
    ]:
        f100 = F_N(1, 0, 0, x, site, b_iso, occ_ir) ** 2
        f110 = F_N(1, 1, 0, x, site, b_iso, occ_ir) ** 2
        f111 = F_N(1, 1, 1, x, site, b_iso, occ_ir) ** 2
        f200 = F_N(2, 0, 0, x, site, b_iso, occ_ir) ** 2
        npd_ratios[lbl] = (f111 / f110, f200 / f110)
        print(f"  {lbl:30s} | {f100:8.2f} {f110:8.2f} {f111:8.2f} {f200:8.2f} | {f111/f110:8.4f} {f200/f110:8.4f}")

    # Contrast with Cu K-alpha X-ray H sensitivity (x=0 vs x=1 vs x=3 on 3c)
    max_xrd_shift_1 = 0.0
    max_xrd_shift_3 = 0.0
    for h, k, l in ((1, 0, 0), (1, 1, 0), (1, 1, 1), (2, 0, 0)):
        q = 2.0 * math.pi * math.sqrt(h * h + k * k + l * l) / a0
        fir = f_xray0("Ir", q) - 6.71 + 8.38j
        fmg = f_xray0("Mg", q) + 0.16 + 0.18j
        fh = f_xray0("H", q)
        g3c = np.exp(1j * np.pi * (k + l)) + np.exp(1j * np.pi * (h + l)) + np.exp(1j * np.pi * (h + k))
        sp = (-1) ** (h + k + l)
        F0 = abs(fmg + fir * sp) ** 2
        F1 = abs(fmg + fir * sp + (1.0 / 3.0) * fh * g3c) ** 2
        F3 = abs(fmg + fir * sp + fh * g3c) ** 2
        max_xrd_shift_1 = max(max_xrd_shift_1, abs(F1 / F0 - 1.0) * 100.0)
        max_xrd_shift_3 = max(max_xrd_shift_3, abs(F3 / F0 - 1.0) * 100.0)
    print(f"  Cu K-alpha XRD max |F_X|^2 shift across (100)-(200): x=1 -> {max_xrd_shift_1:.2f}%, x=3 -> {max_xrd_shift_3:.2f}%")

    # Assertions
    assert d_hh_0 > 2.10 and d_hh_27 > 2.10
    assert void_stats["27.6 GPa (a=3.0321 A), d_Mg>=1.85"][0] < 0.50
    assert void_stats["27.6 GPa (a=3.0321 A), d_Mg>=2.05"][1] < 0.15
    assert max_ind_12h == 2
    r1 = npd_ratios["MgIrD1.0 on 3c (delta=0)"][0]
    assert r1 < 0.015
    assert npd_ratios["MgIr (x=0, delta=0)"][0] / r1 > 9.0
    assert npd_ratios["MgIrD1.0 on 3d"][0] / r1 > 60.0
    assert npd_ratios["MgIrD2.0 on 3c (delta=0)"][0] / r1 > 40.0
    assert npd_ratios["MgIr0.82D1.50 on 3c (d=0.18)"][0] / r1 > 34.0
    assert npd_ratios["MgIr0.75D1.50 on 3c (d=0.25)"][0] / r1 > 45.0
    assert npd_ratios["MgIr0.75D1.65 on 3c (d=0.25)"][0] / r1 > 65.0
    assert max_xrd_shift_1 < 2.0 and max_xrd_shift_3 < 5.0
    print("  [PASS] Suite 6 verified.\n")


def main():
    t0 = time.time()
    run_suite_1()
    r_ps_mean, dV_vac_raw = run_suite_2()
    run_suite_3(r_ps_mean, dV_vac_raw)
    run_suite_4()
    run_suite_5()
    run_suite_6()
    elapsed = time.time() - t0
    print("=" * 78)
    print(f"ALL 6 VERIFICATION SUITES PASSED in {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
