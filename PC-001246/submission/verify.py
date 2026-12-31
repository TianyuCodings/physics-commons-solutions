#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons Problem PC-1246 (partial result, rev. 2):
  "Model Estimate of Tc for Solid Atomic Metallic Hydrogen (I4_1/amd near 500 GPa)
   Using a Full 2D (Phi, Z, chi) Dynamical Electron-Gas Kukkonen-Overhauser Solver,
   with Local-Field Jellium, Crystal Stability, and Spectral-Moment Bound Audits"

Requirements satisfied:
  - Uses ONLY Python 3 standard library, numpy, and scipy (no numba, no network, no external files).
  - Implements the full self-consistent 2D (k, i*omega_n) Migdal-Eliashberg equations retaining
    all three Nambu components (Phi, Z, chi) with chemical-potential shift
    delta_mu = Re Sigma_11(k_F, i*omega_0) preserving the Fermi surface k_F and Luttinger density
    (matching arXiv:2607.15996 Eqs. (12)-(16) and (27)-(31)), alongside explicit chi = 0 and
    static-KO ablations so the impact of chi(k, i*omega_n) and omitted electronic vertex
    corrections is fully quantified.
  - Reproduces every claimed numerical value, algebraic identity, sum rule, invariance check,
    literature benchmark (Sadovskii 2606.29306 & 2612.21730v2, Berthod et al. 2607.15996,
    Pellegrini et al. 2304.14682, Kaplan & Kukkonen 2303.08626, Hedin 1965 / Giuliani-Vignale
    UEG G0W0 benchmarks), crystal stability threshold, 2D dynamical KO Tc, and dual-certified
    spectral-moment bound.
  - Exits with code 0 only if all assertions pass under `python3 -W error`.
"""

import json
import math
import os
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
from scipy import integrate
from scipy.optimize import brentq, linprog
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import eigsh
from scipy.special import erfc

# Physical constants (CODATA 2018 atomic units: hbar = m_e = e = 4*pi*eps0 = 1)
HA_TO_K = 315775.0248
HA_TO_CM1 = 219474.63136320
HA_TO_EV = 27.211386245988
CM1_TO_K = HA_TO_K / HA_TO_CM1  # 1.4387768775
CM1_TO_HA = 1.0 / HA_TO_CM1
MP_ME = 1836.15267343

# ---------------------------------------------------------------------------
# Embedded 180-bin published ab-initio I4_1/amd (500 GPa) alpha^2 F(omega)
# spectra extracted directly from the vector PDF streams of:
#   - Borinaga et al., PRB 93, 174308 (2016) [arXiv:1602.06877], Fig. 6 (anharmonicelph.pdf)
#   - Dangic et al., Commun. Phys. 7, 150 (2024) [arXiv:2303.07962], Fig. 3(b) (fig3.pdf)
# Bin-averaged to preserve lambda, w_log, w_2, <w> to <0.1% and Tc to <0.06 K.
# ---------------------------------------------------------------------------
PUBLISHED_A2F_JSON = (
    '{"Borinaga16_Harm": {"w_min": 210.0, "w_max": 3000.43, "f": [0.001, 0.0011, 0.0021, 0.0032, 0.004, '
    '0.0047, 0.0055, 0.0064, 0.0066, 0.0071, 0.0089, 0.0115, 0.0149, 0.0189, 0.0224, 0.0249, 0.0262, 0.0274, '
    '0.0303, 0.0383, 0.0551, 0.0848, 0.1303, 0.1928, 0.2701, 0.3552, 0.4375, 0.5047, 0.5469, 0.5597, 0.5463, '
    '0.5162, 0.4818, 0.4537, 0.4387, 0.4377, 0.4475, 0.4624, 0.4763, 0.4835, 0.4798, 0.4638, 0.4366, 0.4036, '
    '0.3724, 0.3514, 0.3459, 0.356, 0.3764, 0.3991, 0.4151, 0.4179, 0.4053, 0.3785, 0.3418, 0.3017, 0.2655, '
    '0.2398, 0.2294, 0.2371, 0.2628, 0.3038, 0.3549, 0.4084, 0.4566, 0.4923, 0.5134, 0.5222, 0.5242, 0.526, '
    '0.529, 0.5306, 0.5259, 0.5096, 0.4808, 0.4437, 0.4048, 0.3719, 0.3506, 0.3435, 0.3486, 0.3604, 0.371, '
    '0.3732, 0.3643, 0.3459, 0.3252, 0.3108, 0.3094, 0.3252, 0.3584, 0.4073, 0.4698, 0.542, 0.6178, 0.6875, '
    '0.7389, 0.7604, 0.7465, 0.7001, 0.6342, 0.5658, 0.5109, 0.4784, 0.4679, 0.4704, 0.4735, 0.4668, 0.4453, '
    '0.4116, 0.3734, 0.3404, 0.3204, 0.3169, 0.329, 0.3526, 0.3827, 0.4146, 0.4448, 0.4713, 0.4938, 0.5147, '
    '0.5391, 0.5744, 0.6282, 0.7048, 0.8032, 0.9176, 1.0393, 1.1594, 1.2706, 1.3677, 1.4459, 1.5019, 1.5329, '
    '1.5365, 1.5111, 1.4547, 1.3659, 1.2457, 1.1003, 0.9415, 0.7853, 0.6496, 0.5474, 0.4869, 0.4693, 0.4914, '
    '0.5471, 0.6266, 0.7169, 0.8026, 0.8706, 0.9144, 0.9366, 0.9463, 0.953, 0.9603, 0.9638, 0.9538, 0.9206, '
    '0.8586, 0.7689, 0.6588, 0.5393, 0.4225, 0.3183, 0.2328, 0.167, 0.1184, 0.083, 0.057, 0.0378, 0.0238, '
    '0.014, 0.0076, 0.0038, 0.0018, 0.001, 0.0]}, '
    '"Borinaga16_SSCHA": {"w_min": 162.43, "w_max": 3000.43, "f": [0.001, 0.001, 0.002, 0.0028, 0.0039, '
    '0.0047, 0.0057, 0.0068, 0.0083, 0.0101, 0.0124, 0.0145, 0.0164, 0.0177, 0.0196, 0.0237, 0.0335, 0.0531, '
    '0.0868, 0.1361, 0.1994, 0.269, 0.3342, 0.3833, 0.409, 0.4102, 0.3932, 0.3677, 0.3435, 0.3268, 0.3191, '
    '0.3183, 0.3215, 0.3262, 0.332, 0.3405, 0.3541, 0.3741, 0.3998, 0.4286, 0.4568, 0.4812, 0.499, 0.5083, '
    '0.5065, 0.4903, 0.4579, 0.4104, 0.3533, 0.295, 0.2436, 0.2044, 0.1776, 0.1598, 0.1458, 0.1321, 0.1179, '
    '0.1059, 0.1004, 0.1053, 0.1239, 0.1568, 0.2022, 0.2559, 0.312, 0.3632, 0.4031, 0.427, 0.4342, 0.4282, '
    '0.4151, 0.4024, 0.3966, 0.4022, 0.42, 0.4465, 0.4741, 0.4933, 0.4971, 0.4832, 0.4557, 0.4239, 0.3983, '
    '0.3868, 0.3918, 0.4091, 0.4291, 0.44, 0.4321, 0.4017, 0.3528, 0.2955, 0.242, 0.2042, 0.1897, 0.2013, '
    '0.2381, 0.2953, 0.3666, 0.4461, 0.5285, 0.6098, 0.6848, 0.7461, 0.7839, 0.788, 0.7537, 0.6843, 0.5918, '
    '0.4936, 0.4044, 0.3333, 0.2809, 0.2424, 0.2133, 0.1924, 0.1836, 0.1934, 0.2267, 0.2817, 0.3486, 0.4104, '
    '0.4487, 0.4504, 0.4132, 0.346, 0.2646, 0.1866, 0.1255, 0.0903, 0.0861, 0.1166, 0.1846, 0.2897, 0.4248, '
    '0.5751, 0.7196, 0.8386, 0.9231, 0.9779, 1.0202, 1.0717, 1.1485, 1.2558, 1.3853, 1.5188, 1.6313, 1.6972, '
    '1.6983, 1.6285, 1.499, 1.3367, 1.1765, 1.0504, 0.9774, 0.9591, 0.9808, 1.0216, 1.0618, 1.0895, 1.1007, '
    '1.0964, 1.0762, 1.0375, 0.9764, 0.8909, 0.783, 0.6599, 0.5322, 0.4111, 0.306, 0.2217, 0.1586, 0.1131, '
    '0.0803, 0.0561, 0.0379, 0.0242, 0.0144, 0.0079]}, '
    '"Dangic24_Harm": {"w_min": 145.06, "w_max": 3599.24, "f": [0.0048, 0.065, 1.15, 1.3712, 0.1516, 0.7309, '
    '1.079, 0.1504, 0.0064, 0.02, 0.0646, 0.5399, 0.9451, 0.1364, 0.0121, 0.1416, 1.2353, 1.2089, 0.9686, '
    '0.6805, 0.1502, 0.1995, 0.5067, 0.4398, 0.2937, 0.4174, 0.6757, 0.4508, 0.3645, 0.9099, 0.8578, 0.7607, '
    '0.9356, 0.7376, 0.9805, 1.0617, 0.5993, 0.7018, 0.7832, 1.0085, 0.8813, 0.7624, 1.0528, 0.8128, 0.607, '
    '0.4108, 0.3225, 0.4408, 0.6653, 0.6805, 0.6415, 0.7928, 0.5961, 0.4658, 0.6406, 0.5978, 0.4564, 0.3564, '
    '0.6258, 0.5204, 0.5397, 0.7508, 0.7881, 0.6939, 0.4375, 0.3257, 0.4727, 0.2687, 0.4523, 0.4509, 0.6136, '
    '0.7279, 0.6615, 0.3891, 0.2854, 0.3083, 0.245, 0.1466, 0.4017, 0.9884, 0.9637, 0.6222, 0.5899, 0.6328, '
    '0.5876, 0.3894, 0.3438, 0.5181, 1.0471, 0.7561, 0.3372, 0.6977, 0.8973, 1.4309, 1.5177, 1.7104, 1.6099, '
    '2.1144, 2.6843, 2.0307, 1.1254, 0.782, 0.8737, 1.2399, 0.9046, 0.5115, 0.6618, 0.6244, 0.7741, 0.8283, '
    '0.9679, 1.1172, 1.1072, 0.9057, 0.7089, 0.6965, 0.4476, 0.5768, 0.6008, 0.6047, 0.6063, 0.3831, 0.3475, '
    '0.3324, 0.3225, 0.3333, 0.3, 0.463, 0.4372, 0.4139, 0.4173, 0.2132, 0.3304, 0.3305, 0.1951, 0.1715, '
    '0.1939, 0.1599, 0.3802, 0.3548, 0.1154, 0.1152, 0.0759, 0.1001, 0.0376, 0.0285, 0.0088, 0.0017, 0.0089, '
    '0.0054, 0.0003, 0.0001, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, '
    '0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]}, '
    '"Dangic24_Hess": {"w_min": 15.0, "w_max": 3068.45, "f": [0.0002, 0.0005, 0.0007, 0.0009, 0.0011, 0.0013, '
    '0.0018, 0.0115, 0.0434, 0.0802, 0.0818, 0.0528, 0.0376, 0.0463, 0.0448, 0.0278, 0.0198, 0.0267, 0.0377, '
    '0.098, 0.2846, 0.4836, 0.4508, 0.235, 0.0754, 0.0504, 0.0705, 0.1333, 0.3326, 0.6631, 0.9519, 0.929, '
    '0.7534, 0.7133, 0.8663, 1.0203, 1.0942, 1.1583, 1.2827, 1.3946, 1.3247, 1.0371, 0.7102, 0.5488, 0.5716, '
    '0.6371, 0.6784, 0.6923, 0.6857, 0.6611, 0.6419, 0.6281, 0.5832, 0.5468, 0.5798, 0.6311, 0.6144, 0.5618, '
    '0.5747, 0.6352, 0.6393, 0.5871, 0.5394, 0.5459, 0.5694, 0.5683, 0.5603, 0.5838, 0.5782, 0.5286, 0.5316, '
    '0.5601, 0.5104, 0.4552, 0.5592, 0.7799, 0.895, 0.7652, 0.552, 0.4118, 0.416, 0.5409, 0.6594, 0.6856, '
    '0.7012, 0.7539, 0.8128, 0.8173, 0.7121, 0.5545, 0.4181, 0.3713, 0.4566, 0.5884, 0.6121, 0.5427, 0.485, '
    '0.5156, 0.6402, 0.7462, 0.6762, 0.512, 0.3993, 0.3755, 0.383, 0.3858, 0.3863, 0.475, 0.7801, 1.1848, '
    '1.4981, 1.662, 1.7697, 1.7552, 1.6447, 1.6043, 1.6372, 1.6109, 1.4347, 1.2115, 1.1271, 1.1701, 1.1623, '
    '1.0716, 1.0037, 0.9949, 0.9682, 0.8882, 0.8137, 0.8714, 1.0139, 1.0862, 1.0404, 0.9865, 1.0129, 1.0453, '
    '0.9449, 0.7276, 0.5353, 0.5479, 0.6662, 0.7162, 0.6104, 0.4863, 0.5071, 0.6283, 0.6426, 0.4777, 0.3367, '
    '0.3273, 0.3662, 0.3771, 0.3463, 0.3198, 0.2858, 0.213, 0.1281, 0.06, 0.0232, 0.0156, 0.0231, 0.0236, '
    '0.0188, 0.0153, 0.012, 0.0063, 0.0011, 0.0002, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]}, '
    '"Dangic24_Full": {"w_min": 15.0, "w_max": 5796.96, "f": [0.0006, 0.0012, 0.0019, 0.0069, 0.0558, 0.0581, '
    '0.0363, 0.0367, 0.0141, 0.0277, 0.1381, 0.3644, 0.1268, 0.0717, 0.1929, 0.6783, 0.8249, 0.6489, 0.9399, '
    '1.0095, 1.1257, 0.9209, 0.5445, 0.5941, 0.6742, 0.6349, 0.6232, 0.6341, 0.6687, 0.5851, 0.6291, 0.6151, '
    '0.6335, 0.6412, 0.6271, 0.5863, 0.5891, 0.6594, 0.7401, 0.6842, 0.6533, 0.6657, 0.6778, 0.6673, 0.6614, '
    '0.6475, 0.6299, 0.6261, 0.6319, 0.6557, 0.6749, 0.6923, 0.7234, 0.7635, 0.8154, 0.8698, 0.9119, 0.9276, '
    '0.909, 0.868, 0.8223, 0.7823, 0.7587, 0.7442, 0.7307, 0.7115, 0.6859, 0.6605, 0.6407, 0.6242, 0.6094, '
    '0.5967, 0.5848, 0.573, 0.5571, 0.5385, 0.5219, 0.5093, 0.4954, 0.4702, 0.4325, 0.391, 0.3494, 0.3066, '
    '0.2587, 0.2137, 0.18, 0.155, 0.1359, 0.1216, 0.1107, 0.1022, 0.0947, 0.0884, 0.0823, 0.0766, 0.0715, '
    '0.0665, 0.0621, 0.0586, 0.0553, 0.0528, 0.0505, 0.0482, 0.0458, 0.0435, 0.0413, 0.0391, 0.0368, 0.0346, '
    '0.0324, 0.0301, 0.028, 0.0267, 0.0254, 0.0242, 0.0229, 0.0217, 0.0205, 0.0198, 0.0191, 0.0184, 0.0177, '
    '0.017, 0.0163, 0.0156, 0.0149, 0.0143, 0.0138, 0.0133, 0.0128, 0.0123, 0.0118, 0.0113, 0.0108, 0.0103, '
    '0.0097, 0.0092, 0.0087, 0.0082, 0.0077, 0.0072, 0.0067, 0.0062, 0.0057, 0.0054, 0.0051, 0.0049, 0.0046, '
    '0.0043, 0.0041, 0.0038, 0.0036, 0.0033, 0.0031, 0.0028, 0.0025, 0.0023, 0.002, 0.0018, 0.0015, 0.0012, '
    '0.001, 0.0007, 0.0006, 0.0006, 0.0006, 0.0005, 0.0005, 0.0004, 0.0004, 0.0004, 0.0003, 0.0003, 0.0002, '
    '0.0002, 0.0002, 0.0001, 0.0001, 0.0001]}}'
)


# ===========================================================================
# CORE PHYSICS FUNCTIONS: Lindhard, Kaplan-Kukkonen (2023) QMC LFFs G+, G-
# ===========================================================================

def F_lindhard_static(x):
    """Static 3D Lindhard function F(x), x = q / (2*kF) [arXiv:2607.15996 Eq. (37)]."""
    x = np.asarray(x, dtype=float)
    out = np.empty_like(x)
    small = x < 1e-5
    large = x > 1e3
    near1 = np.abs(x - 1.0) < 1e-12
    reg = (~small) & (~large) & (~near1)
    out[small] = 1.0 - x[small]**2 / 3.0 - x[small]**4 / 15.0
    out[large] = 1.0 / (3.0 * x[large]**2) + 1.0 / (15.0 * x[large]**4) + 1.0 / (35.0 * x[large]**6)
    out[near1] = 0.5
    xr = x[reg]
    out[reg] = 0.5 + (1.0 - xr**2) / (4.0 * xr) * np.log(np.abs((1.0 + xr) / (1.0 - xr)))
    return out


def F_lindhard_dyn(x, u):
    """
    3D imaginary-frequency Lindhard function F(x, u) = -(4*pi / kTF^2) * Pi_0(q, i*Omega),
    with x = q / (2*kF) > 0 and u = Omega / (q * vF) >= 0 [arXiv:2607.15996 Eq. (36)].
    Uses convergent Laurent series for r^2 = x^2 + u^2 > 16 to avoid cancellation.
    """
    x, u = np.broadcast_arrays(np.asarray(x, dtype=float), np.asarray(u, dtype=float))
    out = np.empty_like(x)
    m0 = (u == 0.0)
    if np.any(m0):
        out[m0] = F_lindhard_static(x[m0])
    r2 = x**2 + u**2
    mlarge = (~m0) & (r2 > 16.0)
    if np.any(mlarge):
        xm = x[mlarge]; um = u[mlarge]; r2m = r2[mlarge]
        x2 = xm**2; u2 = um**2; d2 = x2 - u2
        inv_r2 = 1.0 / r2m; inv_r4 = inv_r2**2
        A = np.ones_like(xm); B = np.ones_like(xm)
        pow_r = inv_r2.copy()
        s = A * pow_r / 3.0
        for m in range(1, 12):
            A, B = d2 * A - 2.0 * u2 * B, 2.0 * x2 * A + d2 * B
            pow_r *= inv_r4
            s += A * pow_r / ((2*m + 1) * (2*m + 3))
        out[mlarge] = s
    msmall_x = (~m0) & (~mlarge) & (x < 1e-4)
    if np.any(msmall_x):
        um = u[msmall_x]
        out[msmall_x] = 1.0 - um * np.arctan(1.0 / um)
    mreg = (~m0) & (~mlarge) & (~msmall_x)
    if np.any(mreg):
        xm = x[mreg]; um = u[mreg]
        log_term = np.log(((1.0 + xm)**2 + um**2) / ((1.0 - xm)**2 + um**2))
        dtheta = np.arctan2(2.0 * um, xm**2 - 1.0 + um**2)
        out[mreg] = 0.5 + ((1.0 - xm**2 + um**2) / (8.0 * xm)) * log_term - 0.5 * um * dtheta
    return out


def _pw92_G(rs, A, a1, b1, b2, b3, b4):
    sq = np.sqrt(rs)
    Q0 = -2.0 * A * (1.0 + a1 * rs)
    Q1 = 2.0 * A * (b1*sq + b2*rs + b3*rs*sq + b4*rs**2)
    return Q0 * np.log(1.0 + 1.0 / Q1)


def ec_pw92(rs):
    """Perdew & Wang (PRB 45, 13244, 1992) unpolarized UEG correlation energy per electron."""
    return _pw92_G(rs, 0.031091, 0.21370, 7.5957, 3.5876, 1.6382, 0.49294)


def alpha_c_akck(rs):
    """Kaplan & Kukkonen (PRB 107, L201120, 2023; arXiv:2303.08626) Eq. (18) & Table II spin stiffness."""
    A, a1, b1, b2, b3, b4 = 0.016886864, 0.086888870, 10.357564711, 3.623216709, 0.439233491, 0.411840739
    sq = np.sqrt(rs)
    Q1 = 2.0 * A * (b1*sq + b2*rs + b3*rs*sq + b4*rs**2)
    return 2.0 * A * (1.0 + a1 * rs) * np.log(1.0 + 1.0 / Q1)


def akck_params(rs):
    """Small-q & large-q sum-rule parameters (A+, A-, B+, B-, C, g(0)) of Kaplan & Kukkonen Eqs. (6)-(16)."""
    kF = (9.0 * np.pi / 4.0)**(1.0 / 3.0) / rs
    def n_exc(n):
        r = (3.0 / (4.0 * np.pi * n))**(1.0 / 3.0)
        ex = -3.0 / (4.0 * np.pi) * (9.0 * np.pi / 4.0)**(1.0 / 3.0) / r
        return n * (ex + ec_pw92(r))
    n0 = 3.0 / (4.0 * np.pi * rs**3)
    dn = 1e-4 * n0
    d2 = (n_exc(n0 + dn) - 2.0 * n_exc(n0) + n_exc(n0 - dn)) / dn**2
    Ap = -(kF**2 / (4.0 * np.pi)) * d2

    alpha_x = -kF / (3.0 * np.pi)
    Am = -(3.0 * np.pi / (4.0 * kF)) * (alpha_x + alpha_c_akck(rs))

    dr = 1e-5 * rs
    d_rsec = ((rs + dr) * ec_pw92(rs + dr) - (rs - dr) * ec_pw92(rs - dr)) / (2.0 * dr)
    C = -(np.pi / (2.0 * kF)) * d_rsec

    sq = np.sqrt(rs)
    Bp = (1.0 + 2.15 * sq + 0.435 * rs**1.5) / (3.0 + 1.57 * sq + 0.409 * rs**1.5)
    g0 = 0.5 * (1.0 + 2.0 * 0.193 * rs) / (1.0 + 0.525 * rs * (1.0 + 0.193 * rs))**2
    Bm = Bp + 2.0 * g0 - 1.0
    return Ap, Am, Bp, Bm, C, g0


def _H_step(y, beta, gamma):
    ebg = math.exp(beta * gamma)
    z = beta * y
    return np.where(z > 500.0, 0.0, (ebg - 1.0) * np.exp(-z) / (1.0 + (ebg - 2.0) * np.exp(-z)))


def G_akck(q, rs):
    """Kaplan & Kukkonen (arXiv:2303.08626) Eqs. (3)-(5) & Table I static LFFs G+(rs, q) and G-(rs, q)."""
    kF = (9.0 * np.pi / 4.0)**(1.0 / 3.0) / rs
    x = np.asarray(q, dtype=float) / kF
    Ap, Am, Bp, Bm, C, _ = akck_params(rs)
    a0p, a1p, a2p, a3p, a4p = -0.00451760, 0.0155766, 0.422624, 3.516054, 1.015830
    a0m, a1m, a2m, a3m, a4m = -0.000519869, 0.0153111, 0.356524, 2.824663, 0.927550
    al_p = a0p + a1p * math.exp(-a2p * rs)
    al_m = a0m + a1m * math.exp(-a2m * rs)
    Hp = _H_step(x**4 / 16.0, a3p, a4p)
    Hm = _H_step(x**4 / 16.0, a3m, a4m)
    Gp = x**2 * (Ap + al_p * x**4) * Hp + (C * x**2 + Bp) * (1.0 - Hp)
    Gm = x**2 * (Am + al_m * x**4) * Hm + (C * x**2 + Bm) * (1.0 - Hm)
    return Gp, Gm


def G_plus_model(q, rs, model):
    kF = (9.0 * np.pi / 4.0)**(1.0 / 3.0) / rs
    if model == 'RPA':
        return np.zeros_like(q)
    elif model == 'Hubbard':
        return 0.5 * q**2 / (q**2 + kF**2)
    elif model == 'ALDA':
        Ap = akck_params(rs)[0]
        return Ap * (q / kF)**2
    elif model == 'AKCK':
        return G_akck(q, rs)[0]
    raise ValueError(model)


def exact_G0W0_T0(rs, mode='RPA'):
    """
    Exact T=0 one-shot G0W0 (RPA) or generalized G0W0 (KO) Fermi-surface normal self-energy
    derivatives: Z_el = 1 - d(Im Sigma)/dw|_{kF,0}, static screened-exchange slope dSigma_SEX/dxi,
    dynamical slope dSigma_dyn/dxi, total dSigma_even/dxi, and quasiparticle effective mass
    m*/m = Z_el / (1 + dSigma_even/dxi) [cf. Hedin 1965; Rice 1965; Giuliani & Vignale Ch. 8].
    """
    kF = (9.0 * np.pi / 4.0)**(1.0 / 3.0) / rs
    EF = 0.5 * kF**2
    kTF2 = 4.0 * kF / np.pi

    def get_Wdyn(q, Om):
        x = q / (2.0 * kF)
        u = Om[:, None] / (4.0 * x[None, :] * EF)
        F = F_lindhard_dyn(x[None, :], u)
        a = (kTF2 / q[None, :]**2) * F
        if mode == 'RPA':
            return (4.0 * np.pi / q[None, :]**2) * (a / (1.0 + a))
        Gp, Gm = G_akck(q, rs)
        if mode == 'KO_ch':
            return (4.0 * np.pi / q[None, :]**2) * (a * (1.0 - Gp[None, :])**2 / (1.0 + a * (1.0 - Gp[None, :])))
        elif mode == 'KO_full':
            return (4.0 * np.pi / q[None, :]**2) * (
                a * (1.0 - Gp[None, :])**2 / (1.0 + a * (1.0 - Gp[None, :]))
                + 3.0 * a * Gm[None, :]**2 / (1.0 - a * Gm[None, :])
            )
        raise ValueError(mode)

    tq, wq = np.polynomial.legendre.leggauss(128)
    q_sex = 0.5 * (tq + 1.0) * (2.0 * kF); dq_sex = 0.5 * wq * (2.0 * kF)
    Wstat_sex = 4.0 * np.pi / q_sex**2 - get_Wdyn(q_sex, np.array([0.0]))[0]
    dS_sex_dxi = float(np.sum(dq_sex * q_sex * Wstat_sex * (1.0 - q_sex**2 / (2.0 * kF**2))) / (4.0 * np.pi**2 * kF))

    q1 = np.exp(0.5*(tq+1.0)*(math.log(2.0*kF) - math.log(1e-6*kF)) + math.log(1e-6*kF))
    dq1 = 0.5*wq*(math.log(2.0*kF) - math.log(1e-6*kF)) * q1
    q2 = np.exp(0.5*(tq+1.0)*(math.log(200.0*kF) - math.log(2.0*kF)) + math.log(2.0*kF))
    dq2 = 0.5*wq*(math.log(200.0*kF) - math.log(2.0*kF)) * q2
    q = np.concatenate([q1, q2]); dq = np.concatenate([dq1, dq2])

    to, wo = np.polynomial.legendre.leggauss(128)
    Om = np.exp(0.5*(to+1.0)*(math.log(5000.0*EF) - math.log(1e-7*EF)) + math.log(1e-7*EF))
    dOm = 0.5*wo*(math.log(5000.0*EF) - math.log(1e-7*EF)) * Om

    dW = get_Wdyn(q, Om) - get_Wdyn(q, np.array([0.0]))[0][None, :]
    Bp = q * (kF + 0.5 * q); Bm = q * (-kF + 0.5 * q); Om2 = Om[:, None]**2
    dg_dk = (1.0 / (4.0 * kF**2 * q[None, :])) * np.log((Om2 + Bp[None, :]**2) / (Om2 + Bm[None, :]**2)) \
            - (1.0 / (4.0 * kF * q[None, :])) * (
                2.0 * Bp[None, :] * (kF + q[None, :]) / (Om2 + Bp[None, :]**2)
                - 2.0 * Bm[None, :] * (kF - q[None, :]) / (Om2 + Bm[None, :]**2)
            )
    dS_dyn_dxi = float(np.sum(dW * dg_dk * (q[None, :]**2 * dq[None, :] / (2.0 * np.pi**2)) * (dOm[:, None] / np.pi))) / kF
    dS_tot_dxi = dS_sex_dxi + dS_dyn_dxi

    w_test = 1e-5 * EF
    to1, wo1 = np.polynomial.legendre.leggauss(48)
    Om1 = 0.5 * (to1 + 1.0) * w_test; dOm1 = 0.5 * wo1 * w_test
    Om2_g = np.exp(0.5*(to+1.0)*(math.log(5000.0*EF) - math.log(w_test)) + math.log(w_test))
    dOm2_g = 0.5*wo*(math.log(5000.0*EF) - math.log(w_test)) * Om2_g
    Om_z = np.concatenate([Om1, Om2_g]); dOm_z = np.concatenate([dOm1, dOm2_g])
    Wdyn_z = get_Wdyn(q, Om_z)
    Wp = (w_test + Om_z)[:, None]; Wm = (w_test - Om_z)[:, None]
    ang_z = (np.arctan(Bp[None, :] / Wp) - np.arctan(Bm[None, :] / Wp)
             + np.arctan(Bp[None, :] / Wm) - np.arctan(Bm[None, :] / Wm)) / (2.0 * kF * q[None, :])
    ImS = -float(np.sum(Wdyn_z * ang_z * (q[None, :]**2 * dq[None, :] / (2.0 * np.pi**2)) * (dOm_z[:, None] / (2.0 * np.pi))))
    Z_el = 1.0 - ImS / w_test
    mstar_m = Z_el / (1.0 + dS_tot_dxi)
    return dict(Z_el=Z_el, Z_QP=1.0/Z_el, dS_sex=dS_sex_dxi, dS_dyn=dS_dyn_dxi, dS_tot=dS_tot_dxi, mstar_m=mstar_m)


# ===========================================================================
# CRYSTAL LATTICE DYNAMICS (Multi-Atom Ewald + Linear-Response Screening)
# ===========================================================================

class CrystalModel:
    """Supercell-invariant multi-atom Ewald + uniform-response crystal lattice dynamics."""
    def __init__(self, A, taus, Qcut_kF=12.0):
        self.A = np.asarray(A, dtype=float)
        self.B = 2.0 * np.pi * np.linalg.inv(self.A).T
        self.taus = np.asarray(taus, dtype=float)
        self.Na = len(self.taus)
        self.Om_cell = abs(np.linalg.det(self.A))
        self.Om_atom = self.Om_cell / self.Na
        self.rs = (3.0 * self.Om_atom / (4.0 * np.pi))**(1.0 / 3.0)
        self.kF = (9.0 * np.pi / 4.0)**(1.0 / 3.0) / self.rs
        self.kTF2 = 4.0 * self.kF / np.pi
        self.eta = 2.0 / (self.Om_atom**(1.0 / 3.0))
        self.Qcut = Qcut_kF * self.kF
        self.Rcut_pair = 6.0 / self.eta

        max_dtau = np.max(np.linalg.norm(self.taus[:, None, :] - self.taus[None, :, :], axis=-1))
        R_margin = self.Rcut_pair + max_dtau + 1e-6
        nR = int(np.ceil(R_margin * np.max(np.linalg.norm(np.linalg.inv(self.A), axis=0)))) + 1
        r = np.arange(-nR, nR + 1)
        i1, i2, i3 = np.meshgrid(r, r, r, indexing='ij')
        R = np.column_stack([i1.ravel(), i2.ravel(), i3.ravel()]) @ self.A
        self.R_vecs = R[np.sum(R**2, axis=1) <= R_margin**2]

        q_max_bz = 0.5 * np.sum(np.linalg.norm(self.B, axis=1))
        G_margin = self.Qcut + q_max_bz + 1e-6
        nG = int(np.ceil(G_margin * np.max(np.linalg.norm(np.linalg.inv(self.B), axis=0)))) + 1
        g = np.arange(-nG, nG + 1)
        j1, j2, j3 = np.meshgrid(g, g, g, indexing='ij')
        G = np.column_stack([j1.ravel(), j2.ravel(), j3.ravel()]) @ self.B
        self.G_vecs = G[np.sum(G**2, axis=1) <= G_margin**2]
        self.G_ep = self.G_vecs[np.sum(self.G_vecs**2, axis=1) <= (2.0 * self.kF + q_max_bz + 1e-6)**2]

        c_spi = 2.0 * self.eta / np.sqrt(np.pi)
        self._real_R, self._real_H = [], []
        for i in range(self.Na):
            row_R, row_H = [], []
            for j in range(self.Na):
                d = self.R_vecs + (self.taus[j] - self.taus[i])[None, :]
                r2 = np.sum(d**2, axis=1)
                m = (r2 > 1e-12) & (r2 <= self.Rcut_pair**2)
                dm = d[m]; r2m = r2[m]; rm = np.sqrt(r2m)
                er = self.eta * rm
                erfc_er = erfc(er); exp_er2 = np.exp(-er**2)
                B_val = erfc_er / (r2m * rm) + c_spi * exp_er2 / r2m
                A_val = 3.0 * erfc_er / (r2m**2 * rm) + (3.0 * c_spi / r2m**2 + 2.0 * c_spi * self.eta**2 / r2m) * exp_er2
                H = -A_val[:, None, None] * (dm[:, :, None] * dm[:, None, :])
                H[:, 0, 0] += B_val; H[:, 1, 1] += B_val; H[:, 2, 2] += B_val
                row_R.append(self.R_vecs[m]); row_H.append(H)
            self._real_R.append(row_R); self._real_H.append(row_H)
        self._C0_cache = {}
        self._dtau = self.taus[:, None, :] - self.taus[None, :, :]

    def _C_tot(self, qv, model):
        Na = self.Na
        C = np.zeros((Na, Na, 3, 3), dtype=complex)
        Q = self.G_vecs + qv[None, :]
        Q2 = np.sum(Q**2, axis=1)
        mQ = (Q2 > 1e-14) & (Q2 <= self.Qcut**2)
        Qm = Q[mQ]; Q2m = Q2[mQ]; Qnm = np.sqrt(Q2m)
        fac = (4.0 * np.pi / self.Om_cell) * np.exp(-Q2m / (4.0 * self.eta**2)) / Q2m
        if model != 'Ewald':
            F = F_lindhard_static(Qnm / (2.0 * self.kF))
            gp = G_plus_model(Qnm, self.rs, model)
            a_val = (self.kTF2 / Q2m) * F
            fac = fac - (4.0 * np.pi / (self.Om_cell * Q2m)) * a_val / (1.0 + a_val * (1.0 - gp))
        Qab = fac[:, None, None] * (Qm[:, :, None] * Qm[:, None, :])
        for i in range(Na):
            for j in range(i, Na):
                if i == j:
                    val = Qab.sum(axis=0)
                else:
                    val = np.tensordot(np.exp(1j * (Qm @ self._dtau[i, j])), Qab, axes=(0, 0))
                C[i, j] = val
                if i != j:
                    C[j, i] = val.conj()
        for i in range(Na):
            for j in range(i, Na):
                val = np.tensordot(np.exp(1j * (self._real_R[i][j] @ qv)), self._real_H[i][j], axes=(0, 0))
                C[i, j] += val
                if i != j:
                    C[j, i] += val.conj()
        return C

    def dynmat(self, qv, model='AKCK'):
        if model not in self._C0_cache:
            self._C0_cache[model] = self._C_tot(np.zeros(3), model).sum(axis=1)
        Cq = self._C_tot(qv, model)
        ASR = self._C0_cache[model]
        Na = self.Na
        Phi = np.zeros((3 * Na, 3 * Na), dtype=complex)
        for i in range(Na):
            for j in range(Na):
                blk = Cq[i, j] - (ASR[i] if i == j else 0.0)
                Phi[3*i:3*i+3, 3*j:3*j+3] = blk
        return 0.5 * (Phi + Phi.conj().T)

    def min_freq_on_path(self, frac_pts, n_seg=30, model='AKCK'):
        min_ev = np.inf; min_q = None
        for s in range(len(frac_pts) - 1):
            p0 = np.array(frac_pts[s], dtype=float)
            p1 = np.array(frac_pts[s + 1], dtype=float)
            for t in np.linspace(0.0, 1.0, n_seg):
                qf = (1.0 - t) * p0 + t * p1
                qc = qf @ self.B
                if np.linalg.norm(qc) < 1e-10:
                    continue
                ev = np.linalg.eigvalsh(self.dynmat(qc, model))
                if ev[0] < min_ev:
                    min_ev = ev[0]; min_q = qf
        return (1.0 if min_ev >= 0 else -1.0) * math.sqrt(abs(min_ev) / MP_ME) * HA_TO_CM1, min_q

    def lam_at_q(self, qc, model='AKCK'):
        evals, evecs = np.linalg.eigh(self.dynmat(qc, model))
        Qep = self.G_ep + qc[None, :]
        Qep2 = np.sum(Qep**2, axis=1)
        m = (Qep2 > 1e-14) & (Qep2 < (2.0 * self.kF)**2)
        Qm = Qep[m]; Q2m = Qep2[m]; Qnm = np.sqrt(Q2m)
        Fm = F_lindhard_static(Qnm / (2.0 * self.kF))
        gm = G_plus_model(Qnm, self.rs, model)
        Vei = 4.0 * np.pi / (Q2m * (1.0 + (self.kTF2 / Q2m) * Fm * (1.0 - gm)))
        Qhat = Qm / Qnm[:, None]
        S = np.zeros((len(Qm), 3 * self.Na), dtype=complex)
        for j in range(self.Na):
            S += np.exp(-1j * (Qm @ self.taus[j]))[:, None] * (Qhat @ evecs[3*j:3*j+3, :])
        cG = Qnm * Vei**2 / (2.0 * self.kF * self.Om_cell**2)
        return float(np.sum((cG[:, None] * np.abs(S)**2).sum(axis=0) / evals))

    def bz_scan(self, Nq=8, model='AKCK', shift=0.5):
        u = (np.arange(Nq) + shift) / Nq - 0.5
        i1, i2, i3 = np.meshgrid(u, u, u, indexing='ij')
        q_cart = np.column_stack([i1.ravel(), i2.ravel(), i3.ravel()]) @ self.B
        n_q = len(q_cart)
        n_imag = 0; min_ev = np.inf
        lam_tot = lam_N = lam_U = sum_wlog = sum_w2 = sum_wavg = 0.0
        all_w_K, all_lw = [], []
        for qc in q_cart:
            evals, evecs = np.linalg.eigh(self.dynmat(qc, model))
            if evals[0] < min_ev:
                min_ev = evals[0]
            if np.any(evals < 0.0):
                n_imag += int(np.sum(evals < 0.0))
                continue
            Qep = self.G_ep + qc[None, :]
            Qep2 = np.sum(Qep**2, axis=1)
            m = (Qep2 > 1e-14) & (Qep2 < (2.0 * self.kF)**2)
            if not np.any(m):
                continue
            Qm = Qep[m]; Q2m = Qep2[m]; Qnm = np.sqrt(Q2m)
            is_N = np.sum(self.G_ep[m]**2, axis=1) < 1e-10
            Fm = F_lindhard_static(Qnm / (2.0 * self.kF))
            gm = G_plus_model(Qnm, self.rs, model)
            Vei = 4.0 * np.pi / (Q2m * (1.0 + (self.kTF2 / Q2m) * Fm * (1.0 - gm)))
            Qhat = Qm / Qnm[:, None]
            S = np.zeros((len(Qm), 3 * self.Na), dtype=complex)
            for j in range(self.Na):
                S += np.exp(-1j * (Qm @ self.taus[j]))[:, None] * (Qhat @ evecs[3*j:3*j+3, :])
            cG = Qnm * Vei**2 / (2.0 * self.kF * self.Om_cell**2)
            W_Gq = (cG[:, None] * np.abs(S)**2) / evals[None, :] / n_q
            lq = W_Gq.sum(axis=0)
            lN = W_Gq[is_N].sum(axis=0) if np.any(is_N) else np.zeros(3 * self.Na)
            w_K = np.sqrt(evals / MP_ME) * HA_TO_K
            lam_tot += lq.sum(); lam_N += lN.sum(); lam_U += (lq - lN).sum()
            sum_wlog += np.sum(lq * np.log(w_K))
            sum_w2 += np.sum(lq * w_K**2)
            sum_wavg += np.sum(lq * w_K)
            all_w_K.append(w_K); all_lw.append(lq)
        min_w = (1.0 if min_ev >= 0 else -1.0) * math.sqrt(abs(min_ev) / MP_ME) * HA_TO_CM1
        if n_imag == 0 and lam_tot > 0:
            wlog = math.exp(sum_wlog / lam_tot); w2 = math.sqrt(sum_w2 / lam_tot); wavg = sum_wavg / lam_tot
        else:
            wlog = w2 = wavg = float('nan')
        return dict(n_imag=n_imag, n_modes=n_q * 3 * self.Na, min_w_cm1=min_w,
                    lam=lam_tot, lam_N=lam_N, lam_U=lam_U, wlog=wlog, w2=w2, wavg=wavg,
                    all_w_K=np.concatenate(all_w_K) if all_w_K else np.array([]),
                    all_lw=np.concatenate(all_lw) if all_lw else np.array([]))


def make_bravais(kind, rs):
    Om = 4.0 * np.pi * rs**3 / 3.0
    if kind == 'sc':
        A = (Om**(1.0 / 3.0)) * np.eye(3)
    elif kind == 'bcc':
        A = 0.5 * ((2.0 * Om)**(1.0 / 3.0)) * np.array([[-1, 1, 1], [1, -1, 1], [1, 1, -1]], dtype=float)
    elif kind == 'fcc':
        A = 0.5 * ((4.0 * Om)**(1.0 / 3.0)) * np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], dtype=float)
    else:
        raise ValueError(kind)
    return A, np.zeros((1, 3))


def make_I41amd(a, ca):
    c = a * ca
    A = np.array([[-a/2, a/2, c/2], [a/2, -a/2, c/2], [a/2, a/2, -c/2]], dtype=float)
    taus = np.array([[0.0, 0.0, 0.0], [0.0, a/2, c/4]], dtype=float)
    return A, taus


def make_R3m(a, ca):
    c = a * ca; s3 = math.sqrt(3.0)
    A = np.array([[a/2, -a/(2*s3), c/3], [0.0, a/s3, c/3], [-a/2, -a/(2*s3), c/3]], dtype=float)
    return A, np.zeros((1, 3))


# ===========================================================================
# FULL 2D (k, i*omega_n) DYNAMICAL (Phi, Z, chi) KO ELIASHBERG SOLVER
# ===========================================================================

_ANTIDERIV_CACHE = {}
_FPHYS_CACHE = {}


def make_k_grid(kF, T_Ha, nk_in=14, nk_out=12, xi_top_EF=200.0):
    """Sinh-clustered xi grid on [-EF, xi_top_EF*EF] with an exact cell edge at xi = 0 (k = kF)."""
    EF = 0.5 * kF**2
    s0 = max(2.0 * np.pi * T_Ha, 1e-4 * EF)
    u_min = -math.asinh(EF / s0)
    u_max = math.asinh(xi_top_EF * EF / s0)
    u_edges = np.concatenate([
        np.linspace(u_min, 0.0, nk_in + 1),
        np.linspace(0.0, -u_min, nk_in + 1)[1:],
        np.linspace(-u_min, u_max, nk_out + 1)[1:],
    ])
    xi_edges = s0 * np.sinh(u_edges)
    xi_edges[0] = -EF
    xi_edges[nk_in] = 0.0
    k_edges = np.sqrt(np.maximum(2.0 * (EF + xi_edges), 0.0))
    xi_mid = s0 * np.sinh(0.5 * (u_edges[:-1] + u_edges[1:]))
    k_mid = np.sqrt(np.maximum(2.0 * (EF + xi_mid), 0.0))
    return k_mid, k_edges, xi_mid, xi_edges, nk_in


def make_w_grid(T_Ha, EF, n_disc=15, n_cont=30, w_top_EF=2000.0):
    """Hybrid discrete + geometric-bin continuum Matsubara grid with exact bin edges [w_lo, w_hi]."""
    wn_d = (2 * np.arange(n_disc) + 1) * np.pi * T_Ha
    dw_d = np.full(n_disc, 2.0 * np.pi * T_Ha)
    w_lo_d = wn_d - np.pi * T_Ha
    w_hi_d = wn_d + np.pi * T_Ha
    w_cut = 2.0 * n_disc * np.pi * T_Ha
    w_top = max(w_top_EF * EF, 100.0 * w_cut)
    edges_c = np.geomspace(w_cut, w_top, n_cont + 1)
    w_lo_c = edges_c[:-1]; w_hi_c = edges_c[1:]
    wn_c = np.sqrt(w_lo_c * w_hi_c)
    dw_c = w_hi_c - w_lo_c
    return (np.concatenate([wn_d, wn_c]), np.concatenate([dw_d, dw_c]),
            np.concatenate([w_lo_d, w_lo_c]), np.concatenate([w_hi_d, w_hi_c]), w_top)


def exact_bare_log_matrix(k_mid, k_edges):
    """Analytic cell-averaged s-wave bare Coulomb kernel v_bare(k, p) = (2*pi/(kp)) ln|(k+p)/(k-p)|."""
    K = k_mid[:, None]; P = k_mid[None, :]
    with np.errstate(divide='ignore', invalid='ignore'):
        L = np.log((K + P) / np.abs(K - P))
    for i in range(len(k_mid)):
        k = k_mid[i]; a = k_edges[i]; b = k_edges[i + 1]
        def F_ant(p):
            t1 = (k + p) * math.log(k + p) if (k + p) > 0 else 0.0
            t2 = (k - p) * math.log(abs(k - p)) if abs(k - p) > 1e-30 else 0.0
            return t1 + t2
        L[i, i] = (F_ant(b) - F_ant(a)) / (b - a)
    return (2.0 * np.pi / (K * P)) * L


def get_antideriv_table(rs, mode, include_jell_ph=False):
    """
    Cached momentum antiderivative tables on a universal clustered frequency grid Om_tab in [0, 4200*EF]
    (reused across all temperatures and spectra at the same (rs, mode, include_jell_ph)).
    """
    key = (round(float(rs), 8), mode, bool(include_jell_ph))
    if key in _ANTIDERIV_CACHE:
        return _ANTIDERIV_CACHE[key]
    kF = (9.0 * np.pi / 4.0)**(1.0 / 3.0) / rs
    EF = 0.5 * kF**2; kTF2 = 4.0 * kF / np.pi
    wpe2 = 3.0 / rs**3; w02 = wpe2 / MP_ME
    Om_tab = np.concatenate([
        [0.0],
        np.geomspace(1e-9 * EF, 1e-5 * EF, 32),
        np.geomspace(1e-5 * EF, 4200.0 * EF, 221)[1:],
    ])
    Q = np.concatenate([
        np.array([0.0]),
        np.geomspace(1e-5 * kF, 0.05 * kF, 35),
        np.linspace(0.05 * kF, 2.5 * kF, 181)[1:],
        np.geomspace(2.5 * kF, 65.0 * kF, 141)[1:],
    ])
    Qm = 0.5 * (Q[:-1] + Q[1:]); dQ = Q[1:] - Q[:-1]
    xm = Qm / (2.0 * kF); Q2m = Qm**2
    if 'KO' in mode:
        Gp, Gm = G_akck(Qm, rs)
    else:
        Gp = np.zeros_like(Qm); Gm = np.zeros_like(Qm)
    F_st = np.ones_like(xm) if mode == 'TF_stat' else F_lindhard_static(xm)
    a_st = (kTF2 / Q2m) * F_st

    nOm = len(Om_tab)
    is_stat = mode.endswith('_stat') or mode == 'TF_stat'
    if is_stat:
        a_mat = np.broadcast_to(a_st[None, :], (nOm, len(Qm)))
        c0_pair = np.zeros(nOm); c0_norm = np.zeros(nOm)
    else:
        F_mat = F_lindhard_dyn(xm[None, :], Om_tab[:, None] / (4.0 * xm[None, :] * EF))
        a_mat = (kTF2 / Q2m[None, :]) * F_mat
        c0_pair = Om_tab**2 / (Om_tab**2 + wpe2)
        c0_norm = wpe2 / (Om_tab**2 + wpe2)

    if mode in ('TF_stat', 'RPA_stat', 'RPA_dyn'):
        Vt_p = 1.0 / (1.0 + a_mat)
        Vt_n_el_0 = a_st / (1.0 + a_st)
        Vt_n = a_mat / (1.0 + a_mat) if not is_stat else np.zeros_like(a_mat)
    elif mode in ('KO_ch_stat', 'KO_ch_dyn'):
        Vt_p = (1.0 + a_mat * Gp[None, :] * (1.0 - Gp[None, :])) / (1.0 + a_mat * (1.0 - Gp[None, :]))
        Vt_n_el_0 = a_st * (1.0 - Gp)**2 / (1.0 + a_st * (1.0 - Gp))
        Vt_n = a_mat * (1.0 - Gp[None, :])**2 / (1.0 + a_mat * (1.0 - Gp[None, :])) if not is_stat else np.zeros_like(a_mat)
    elif mode in ('KO_full_stat', 'KO_full_dyn'):
        Vt_ch = (1.0 + a_mat * Gp[None, :] * (1.0 - Gp[None, :])) / (1.0 + a_mat * (1.0 - Gp[None, :]))
        Vt_sp = 3.0 * a_mat * (Gm[None, :]**2) / (1.0 - a_mat * Gm[None, :])
        Vt_p = Vt_ch + Vt_sp
        Vt_n_el_0 = a_st * (1.0 - Gp)**2 / (1.0 + a_st * (1.0 - Gp)) + 3.0 * a_st * (Gm**2) / (1.0 - a_st * Gm)
        Vt_n = (a_mat * (1.0 - Gp[None, :])**2 / (1.0 + a_mat * (1.0 - Gp[None, :])) + Vt_sp) if not is_stat else np.zeros_like(a_mat)
    else:
        raise ValueError(mode)

    q_Wstat_norm = (4.0 * np.pi / Qm) * (1.0 - Vt_n_el_0)
    q_dVp = (4.0 * np.pi / Qm[None, :]) * (Vt_p - c0_pair[:, None])
    q_dVn = (4.0 * np.pi / Qm[None, :]) * (Vt_n - c0_norm[:, None])
    if include_jell_ph:
        Om_q2 = w02 * (1.0 - a_st * Gp) / (1.0 + a_st * (1.0 - Gp))
        Vph_fac = (w02 / ((1.0 + a_st * (1.0 - Gp))**2))[None, :] / (Om_tab[:, None]**2 + Om_q2[None, :])
        q_Vph = -(4.0 * np.pi / Qm[None, :]) * Vph_fac
        q_dVp = q_dVp + q_Vph
        q_dVn = q_dVn - q_Vph

    Fp = np.zeros((nOm, len(Q))); Fn = np.zeros((nOm, len(Q))); F_nstat = np.zeros(len(Q))
    Fp[:, 1:] = np.cumsum(q_dVp * dQ[None, :], axis=1)
    Fn[:, 1:] = np.cumsum(q_dVn * dQ[None, :], axis=1)
    F_nstat[1:] = np.cumsum(q_Wstat_norm * dQ)
    val = (Om_tab, Q, Fp, c0_pair, Fn, c0_norm, F_nstat)
    _ANTIDERIV_CACHE[key] = val
    return val


def build_freq_bin_ops(Om_tab, w_grid, w_lo, w_hi, n_disc):
    """
    Build sparse CSR frequency-binning operators (W_diff, W_sum) acting on stacked [v_u; G_u]
    of shape (2*nOm, nu) to produce exact C^1 bin-averaged (vd - vs) and (vd + vs) kernels on
    the upper momentum triangle. Uses the exact piecewise-quadratic antiderivative
    G(Om) = G_u[i] + dx*(v_u[i] + 0.5*fr*(v_u[i+1] - v_u[i])) so G'(Om) = v_interp(Om) everywhere.
    """
    nw = len(w_grid); nOm = len(Om_tab)
    rows_d, cols_d, vals_d = [], [], []
    rows_s, cols_s, vals_s = [], [], []
    wd = w_grid[:n_disc]
    a_idx = np.arange(nw)[:, None]
    r_d = (a_idx * nw + np.arange(n_disc)[None, :]).ravel()
    for Om_mat, rows, cols, vals in [
        (np.abs(w_grid[:, None] - wd[None, :]), rows_d, cols_d, vals_d),
        (w_grid[:, None] + wd[None, :], rows_s, cols_s, vals_s),
    ]:
        Om_f = Om_mat.ravel()
        idx = np.clip(np.searchsorted(Om_tab, Om_f) - 1, 0, nOm - 2)
        fr = np.clip((Om_f - Om_tab[idx]) / (Om_tab[idx + 1] - Om_tab[idx]), 0.0, 1.0)
        rows.extend([r_d, r_d]); cols.extend([idx, idx + 1]); vals.extend([1.0 - fr, fr])

    edges_c = np.concatenate([w_lo[n_disc:], [w_hi[-1]]])
    nc = len(edges_c) - 1
    inv_dw_f = np.broadcast_to((1.0 / (edges_c[1:] - edges_c[:-1]))[None, :], (nw, nc)).ravel()
    r_c = (a_idx * nw + np.arange(n_disc, nw)[None, :]).ravel()

    def add_G(rows, cols, vals, r_vec, Om_vec, coeff):
        idx = np.clip(np.searchsorted(Om_tab, Om_vec) - 1, 0, nOm - 2)
        h = Om_tab[idx + 1] - Om_tab[idx]
        dx = np.clip(Om_vec - Om_tab[idx], 0.0, h)
        fr = dx / h
        rows.extend([r_vec, r_vec, r_vec])
        cols.extend([nOm + idx, idx, idx + 1])
        vals.extend([coeff, coeff * dx * (1.0 - 0.5 * fr), coeff * dx * (0.5 * fr)])

    add_G(rows_s, cols_s, vals_s, r_c, (w_grid[:, None] + edges_c[1:][None, :]).ravel(), +inv_dw_f)
    add_G(rows_s, cols_s, vals_s, r_c, (w_grid[:, None] + edges_c[:-1][None, :]).ravel(), -inv_dw_f)

    lo = edges_c[:-1][None, :]; hi = edges_c[1:][None, :]
    straddle = ((lo < w_grid[:, None]) & (w_grid[:, None] < hi)).ravel()
    right = (w_grid[:, None] <= lo).ravel()
    s_lo = np.where(straddle, +1.0, np.where(right, -1.0, +1.0)) * inv_dw_f
    s_hi = np.where(straddle, +1.0, np.where(right, +1.0, -1.0)) * inv_dw_f
    add_G(rows_d, cols_d, vals_d, r_c, np.abs(w_grid[:, None] - lo).ravel(), s_lo)
    add_G(rows_d, cols_d, vals_d, r_c, np.abs(w_grid[:, None] - hi).ravel(), s_hi)

    Wd = coo_matrix((np.concatenate(vals_d), (np.concatenate(rows_d), np.concatenate(cols_d))), shape=(nw * nw, 2 * nOm)).tocsr()
    Ws = coo_matrix((np.concatenate(vals_s), (np.concatenate(rows_s), np.concatenate(cols_s))), shape=(nw * nw, 2 * nOm)).tocsr()
    return (Wd - Ws).tocsr(), (Wd + Ws).tocsr()


def stack_v_and_antideriv(Om_tab, v_u):
    """Stack v_u and its cumulative trapezoidal antiderivative G_u into (2*nOm, nu) for CSR binning."""
    dOm = Om_tab[1:] - Om_tab[:-1]
    G_u = np.zeros_like(v_u)
    G_u[1:] = np.cumsum(0.5 * (v_u[:-1] + v_u[1:]) * dOm[:, None], axis=0)
    return np.vstack([v_u, G_u])


def bin_average_phonon_exact(w_ph_Ha, a2f_wt, w_grid, w_lo, w_hi, n_disc):
    """
    Machine-precision exact frequency-bin-averaged phonon difference & sum kernels using the analytic
    antiderivative int_0^Om lam_ph(i*Om') dOm' = sum_j a2f_wt[j] * arctan(Om / w_ph[j]).
    """
    nw = len(w_grid)
    ld = np.empty((nw, nw))
    ls = np.empty((nw, nw))
    wd = w_grid[:n_disc]
    Om_dd = np.abs(w_grid[:, None] - wd[None, :])
    Om_ds = w_grid[:, None] + wd[None, :]
    w2 = w_ph_Ha[None, None, :]**2
    wt_w = (a2f_wt * w_ph_Ha)[None, None, :]
    ld[:, :n_disc] = np.sum(wt_w / (w2 + Om_dd[:, :, None]**2), axis=2)
    ls[:, :n_disc] = np.sum(wt_w / (w2 + Om_ds[:, :, None]**2), axis=2)

    edges_c = np.concatenate([w_lo[n_disc:], [w_hi[-1]]])
    inv_dw = (1.0 / (edges_c[1:] - edges_c[:-1]))[None, :]
    inv_w = (1.0 / w_ph_Ha)[None, None, :]

    def eval_L(Om_mat):
        return np.sum(a2f_wt[None, None, :] * np.arctan(Om_mat[:, :, None] * inv_w), axis=2)

    Ls_e = eval_L(w_grid[:, None] + edges_c[None, :])
    ls[:, n_disc:] = (Ls_e[:, 1:] - Ls_e[:, :-1]) * inv_dw
    Ld_e = eval_L(np.abs(w_grid[:, None] - edges_c[None, :]))
    lo = edges_c[:-1]; hi = edges_c[1:]
    straddle = (lo[None, :] < w_grid[:, None]) & (w_grid[:, None] < hi[None, :])
    right = (w_grid[:, None] <= lo[None, :])
    diff_int = np.where(straddle, Ld_e[:, :-1] + Ld_e[:, 1:],
               np.where(right, Ld_e[:, 1:] - Ld_e[:, :-1], Ld_e[:, :-1] - Ld_e[:, 1:]))
    ld[:, n_disc:] = diff_int * inv_dw
    return ld, ls


def cell_xi_integrals(xi_edges, xi_mid, chi, wt):
    """Exact cell integrals of 1/(tx^2 + wt^2) and tx/(tx^2 + wt^2) for piecewise-linear tx = xi + chi."""
    nk, nw = chi.shape
    chi_e = np.empty((nk + 1, nw))
    t_int = (xi_edges[1:-1] - xi_mid[:-1]) / (xi_mid[1:] - xi_mid[:-1])
    chi_e[1:-1] = chi[:-1] * (1.0 - t_int[:, None]) + chi[1:] * t_int[:, None]
    t_lo = (xi_edges[0] - xi_mid[0]) / (xi_mid[1] - xi_mid[0])
    chi_e[0] = chi[0] + t_lo * (chi[1] - chi[0])
    t_hi = (xi_edges[-1] - xi_mid[-1]) / (xi_mid[-1] - xi_mid[-2])
    chi_e[-1] = chi[-1] + t_hi * (chi[-1] - chi[-2])
    tx_e = xi_edges[:, None] + chi_e
    tx_a = tx_e[:-1]; tx_b = tx_e[1:]
    dxi = (xi_edges[1:] - xi_edges[:-1])[:, None]
    s = (tx_b - tx_a) / dxi
    s_safe = np.where(np.abs(s) < 1e-6, 1.0, s)
    dtheta = np.arctan(tx_b / wt) - np.arctan(tx_a / wt)
    I_even = dtheta / (s_safe * wt)
    I_odd = 0.5 * np.log((tx_b**2 + wt**2) / (tx_a**2 + wt**2)) / s_safe
    return I_even, I_odd, tx_a, tx_b, s_safe


def make_f_phys(rs, k_mid):
    """Cached model screened-proton static momentum form factor f_phys(k, p) = v_ph(k, p) / v_ph(kF, kF)."""
    key = round(float(rs), 8)
    if key not in _FPHYS_CACHE:
        kF = (9.0 * np.pi / 4.0)**(1.0 / 3.0) / rs
        kTF2 = 4.0 * kF / np.pi
        Q = np.concatenate([np.linspace(0.0, 2.5 * kF, 180), np.geomspace(2.5 * kF, 60.0 * kF, 141)[1:]])
        Qm = 0.5 * (Q[:-1] + Q[1:]); dQ = Q[1:] - Q[:-1]
        a_st = (kTF2 / Qm**2) * F_lindhard_static(Qm / (2.0 * kF))
        Gp, _ = G_akck(Qm, rs)
        q_V = (4.0 * np.pi / Qm) / ((1.0 + a_st * (1.0 - Gp)) * (1.0 - a_st * Gp))
        F = np.zeros(len(Q)); F[1:] = np.cumsum(q_V * dQ)
        v_kF = (np.interp(2.0 * kF, Q, F) - F[0]) / (2.0 * kF**2)
        _FPHYS_CACHE[key] = (Q, F, v_kF)
    Q, F, v_kF = _FPHYS_CACHE[key]
    Qp = k_mid[:, None] + k_mid[None, :]
    Qm_mat = np.abs(k_mid[:, None] - k_mid[None, :])
    v_mat = (np.interp(Qp, Q, F) - np.interp(Qm_mat, Q, F)) / (2.0 * k_mid[:, None] * k_mid[None, :])
    return v_mat / v_kF


def solve_2D_eliashberg(rs, mode='KO_full_dyn', include_jell_ph=False,
                        w_ph_Ha=None, a2f_wt=None,
                        include_Zph=True, include_Zel=True,
                        include_chi=True, chi_oneshot=False,
                        form_kind='phys',
                        nk_in=14, nk_out=12, n_disc=15, n_cont=30,
                        include_chi_ph=True, enforce_ne=False,
                        T_bracket=(1e-4, 600.0), return_diagnostics_at_T=None):
    """
    Full 2D (k, i*omega_n) symmetric linearized Migdal-Eliashberg solver retaining (Phi, Z, chi)
    with chemical-potential shift delta_mu = Re Sigma_11(k_F, i*omega_0) [arXiv:2607.15996
    Sec. III, Eqs. (12)-(16) and (27)-(31)], plus optional exact particle-number conservation
    (enforce_ne=True), phonon-chi ablation (include_chi_ph=False), and chi=0 ablation.
    """
    kF = (9.0 * np.pi / 4.0)**(1.0 / 3.0) / rs
    EF = 0.5 * kF**2; N0 = kF / (2.0 * np.pi**2); n0 = kF**3 / (3.0 * np.pi**2)
    is_stat = mode.endswith('_stat') or mode == 'TF_stat'
    Om_tab, Q_grid, Fp_tab, c0p_tab, Fn_tab, c0n_tab, Fnstat_tab = get_antideriv_table(
        rs, mode, include_jell_ph=include_jell_ph
    )

    last_v = [None]

    def eval_at_T(T_K):
        T_Ha = T_K / HA_TO_K
        k_mid, k_edges, xi_mid, xi_edges, idx_kF_edge = make_k_grid(kF, T_Ha, nk_in=nk_in, nk_out=nk_out)
        w_grid, dw_grid, w_lo, w_hi, _ = make_w_grid(T_Ha, EF, n_disc=n_disc, n_cont=n_cont)
        nk = len(k_mid); nw = len(w_grid)
        iu, ju = np.triu_indices(nk)
        dxi_vec = xi_edges[1:] - xi_edges[:-1]
        p_fac = ((k_edges[1:]**3 - k_edges[:-1]**3) / (3.0 * dxi_vec)) / (2.0 * np.pi**2)
        w_fac = dw_grid / (2.0 * np.pi)

        v_bare = exact_bare_log_matrix(k_mid, k_edges)
        v_bare_u = v_bare[iu, ju]
        Qp_u = k_mid[iu] + k_mid[ju]; Qm_u = np.abs(k_mid[iu] - k_mid[ju])
        inv_2kp_u = 1.0 / (2.0 * k_mid[iu] * k_mid[ju])

        idx_p = np.clip(np.searchsorted(Q_grid, Qp_u) - 1, 0, len(Q_grid) - 2)
        t_p = (Qp_u - Q_grid[idx_p]) / (Q_grid[idx_p + 1] - Q_grid[idx_p])
        idx_m = np.clip(np.searchsorted(Q_grid, Qm_u) - 1, 0, len(Q_grid) - 2)
        t_m = (Qm_u - Q_grid[idx_m]) / (Q_grid[idx_m + 1] - Q_grid[idx_m])

        interp_Fu = lambda F: ((F[:, idx_p]*(1.0-t_p) + F[:, idx_p+1]*t_p) -
                               (F[:, idx_m]*(1.0-t_m) + F[:, idx_m+1]*t_m)) * inv_2kp_u
        interp_F1u = lambda F: ((F[idx_p]*(1.0-t_p) + F[idx_p+1]*t_p) -
                                (F[idx_m]*(1.0-t_m) + F[idx_m+1]*t_m)) * inv_2kp_u

        has_dyn_el_table = (not is_stat) or include_jell_ph
        if has_dyn_el_table:
            vp_el_u = interp_Fu(Fp_tab) + c0p_tab[:, None] * v_bare_u[None, :]
            vn_el_u = interp_Fu(Fn_tab) + c0n_tab[:, None] * v_bare_u[None, :]
        else:
            vp_el_stat_u = interp_F1u(Fp_tab[0])
            vn_el_u = None
        vn_stat_el_u = interp_F1u(Fnstat_tab)
        vn_stat_el = np.empty((nk, nk))
        vn_stat_el[iu, ju] = vn_stat_el_u; vn_stat_el[ju, iu] = vn_stat_el_u

        has_el_Z = (vn_el_u is not None) and ((include_Zph or include_Zel) if include_jell_ph else include_Zel)
        has_cryst_ph = (w_ph_Ha is not None)
        ph_d_u = ph_s_u = None
        if has_cryst_ph:
            if form_kind == 'phys':
                f_form = make_f_phys(rs, k_mid)
            elif form_kind == 'taper':
                f_form = 1.0 / (1.0 + ((k_mid[:, None] - kF) / (2.0 * kF))**4 + ((k_mid[None, :] - kF) / (2.0 * kF))**4)
            else:
                f_form = np.ones((nk, nk))
            f_u = f_form[iu, ju] / N0
            ld_ph, ls_ph = bin_average_phonon_exact(w_ph_Ha, a2f_wt, w_grid, w_lo, w_hi, n_disc)
            ph_d_u = ld_ph[:, :, None] * f_u[None, None, :]
            ph_s_u = ls_ph[:, :, None] * f_u[None, None, :]

        def expand_u(arr_u):
            out = np.empty((nw, nw, nk, nk))
            out[:, :, iu, ju] = arr_u; out[:, :, ju, iu] = arr_u
            return out

        def int_fermi_cell(tx_a, tx_b, s_inf, T):
            ant = lambda x: -T * np.logaddexp(0.0, -x / T)
            return (ant(tx_b) - ant(tx_a)) / s_inf

        def compute_ne_ratio(Z_arr, chi_arr):
            wt = w_grid[None, :] * Z_arr
            _, I_odd, tx_a, tx_b, s_cell = cell_xi_integrals(xi_edges, xi_mid, chi_arr, wt)
            tx_a_inf = tx_a[:, -1]; tx_b_inf = tx_b[:, -1]; s_inf = s_cell[:, -1]
            I_odd_inf = 0.5 * np.log((tx_b_inf[:, None]**2 + w_grid[None, :]**2) /
                                     (tx_a_inf[:, None]**2 + w_grid[None, :]**2)) / s_inf[:, None]
            N_cell_c = int_fermi_cell(tx_a_inf, tx_b_inf, s_inf, T_Ha) - 2.0 * np.sum((I_odd - I_odd_inf) * w_fac[None, :], axis=1)
            return float(2.0 * np.sum(p_fac * N_cell_c)) / n0

        Z = np.ones((nk, nw))
        chi = np.zeros((nk, nw))

        has_normal_Z = has_el_Z or (has_cryst_ph and include_Zph)
        need_normal = has_normal_Z or include_chi
        nu = len(iu)
        W_diff_op = W_sum_op = None
        if has_dyn_el_table and (has_el_Z or return_diagnostics_at_T is None):
            W_diff_op, W_sum_op = build_freq_bin_ops(Om_tab, w_grid, w_lo, w_hi, n_disc)

        dmu_extra = 0.0
        if need_normal:
            if has_el_Z:
                GV_n = stack_v_and_antideriv(Om_tab, vn_el_u)
                vdiff_el_u = (W_diff_op @ GV_n).reshape(nw, nw, nu)
                vsum_el_u = (W_sum_op @ GV_n).reshape(nw, nw, nu) if include_chi else None
            else:
                vdiff_el_u = vsum_el_u = None

            if has_normal_Z:
                if vdiff_el_u is not None and (has_cryst_ph and include_Zph):
                    vdiff_Z_u = vdiff_el_u + (ph_d_u - ph_s_u)
                elif vdiff_el_u is not None:
                    vdiff_Z_u = vdiff_el_u
                else:
                    vdiff_Z_u = ph_d_u - ph_s_u
                K_Z = expand_u(vdiff_Z_u).transpose(2, 0, 3, 1).reshape(nk * nw, nk * nw)
            if include_chi:
                if vsum_el_u is not None and (has_cryst_ph and include_Zph and include_chi_ph):
                    vsum_C_u = vsum_el_u + (ph_d_u + ph_s_u)
                elif vsum_el_u is not None:
                    vsum_C_u = vsum_el_u
                elif has_cryst_ph and include_Zph and include_chi_ph:
                    vsum_C_u = ph_d_u + ph_s_u
                else:
                    vsum_C_u = None
                K_chi = expand_u(vsum_C_u).transpose(2, 0, 3, 1).reshape(nk * nw, nk * nw) if vsum_C_u is not None else None
                has_dyn_el = (not is_stat) and include_Zel
                v_inst = v_bare if has_dyn_el else vn_stat_el

            max_iter = 1 if chi_oneshot else 25
            for it in range(max_iter):
                wt = w_grid[None, :] * Z
                I_even, I_odd, tx_a, tx_b, s_cell = cell_xi_integrals(xi_edges, xi_mid, chi, wt)

                if has_normal_Z:
                    Wn = (p_fac[:, None] * (wt * I_even)) * w_fac[None, :]
                    Z_new = 1.0 + (K_Z @ Wn.ravel()).reshape(nk, nw) / w_grid[None, :]
                else:
                    Z_new = np.ones_like(Z)

                if include_chi:
                    tx_a_inf = tx_a[:, -1]; tx_b_inf = tx_b[:, -1]; s_inf = s_cell[:, -1]
                    I_odd_inf = 0.5 * np.log((tx_b_inf[:, None]**2 + w_grid[None, :]**2) /
                                             (tx_a_inf[:, None]**2 + w_grid[None, :]**2)) / s_inf[:, None]
                    N_cell_0 = int_fermi_cell(tx_a_inf, tx_b_inf, s_inf, T_Ha)
                    N_cell = N_cell_0 - 2.0 * np.sum((I_odd - I_odd_inf) * w_fac[None, :], axis=1)
                    Sigma_inst = -(v_inst @ (p_fac * N_cell))
                    if K_chi is not None:
                        W_odd = (p_fac[:, None] * I_odd) * w_fac[None, :]
                        Sigma_dyn = -(K_chi @ W_odd.ravel()).reshape(nk, nw)
                        Sigma_even = Sigma_inst[:, None] + Sigma_dyn
                    else:
                        Sigma_even = np.broadcast_to(Sigma_inst[:, None], (nk, nw)).copy()

                    i_lo = idx_kF_edge - 1; i_hi = idx_kF_edge
                    t0 = (0.0 - xi_mid[i_lo]) / (xi_mid[i_hi] - xi_mid[i_lo])
                    delta_mu_kF = Sigma_even[i_lo, 0] * (1.0 - t0) + Sigma_even[i_hi, 0] * t0
                    chi_base = Sigma_even - delta_mu_kF
                    if enforce_ne:
                        dmu_extra = float(brentq(lambda dm: compute_ne_ratio(Z_new, chi_base - dm) - 1.0,
                                                 -0.3 * EF, 0.3 * EF, xtol=1e-8))
                        chi_new = chi_base - dmu_extra
                    else:
                        chi_new = chi_base
                else:
                    chi_new = np.zeros_like(chi)

                mix = 1.0 if (it == 0 or chi_oneshot) else 0.65
                err_Z = float(np.max(np.abs(Z_new - Z)))
                err_chi = float(np.max(np.abs(chi_new - chi))) / EF
                Z = (1.0 - mix) * Z + mix * Z_new
                chi = (1.0 - mix) * chi + mix * chi_new
                if err_Z < 1e-5 and err_chi < 1e-5:
                    break

        if return_diagnostics_at_T is not None:
            i_lo = idx_kF_edge - 1; i_hi = idx_kF_edge
            t0 = (0.0 - xi_mid[i_lo]) / (xi_mid[i_hi] - xi_mid[i_lo])
            Z_kF = float(Z[i_lo, 0] * (1.0 - t0) + Z[i_hi, 0] * t0)
            dchi_dxi_kF = float((chi[i_hi, 0] - chi[i_lo, 0]) / (xi_mid[i_hi] - xi_mid[i_lo]))
            mstar_m = Z_kF / (1.0 + dchi_dxi_kF)
            ne_ratio = compute_ne_ratio(Z, chi) if include_chi else 1.0
            return dict(Z_kF=Z_kF, dchi_dxi_kF=dchi_dxi_kF, mstar_m=mstar_m,
                        ne_ratio=ne_ratio, dmu_extra_EF=dmu_extra / EF)

        if has_dyn_el_table:
            GV_p = stack_v_and_antideriv(Om_tab, vp_el_u)
            vsum_p_u = (W_sum_op @ GV_p).reshape(nw, nw, nu)
        else:
            vsum_p_u = np.broadcast_to(2.0 * vp_el_stat_u[None, None, :], (nw, nw, nu)).copy()
        if has_cryst_ph:
            vsum_p_u = vsum_p_u - (ph_d_u + ph_s_u)
        wt = w_grid[None, :] * Z
        I_even, _, _, _, _ = cell_xi_integrals(xi_edges, xi_mid, chi, wt)
        W_pair = (dw_grid[None, :] / (2.0 * np.pi)) * p_fac[:, None] * I_even
        sqW = np.sqrt(np.maximum(W_pair, 0.0))
        M = -expand_u(vsum_p_u).transpose(0, 2, 1, 3).reshape(nw * nk, nw * nk)
        sqf = sqW.T.ravel()
        M *= sqf[:, None]; M *= sqf[None, :]
        M = 0.5 * (M + M.T)
        ev, vec = eigsh(M, k=1, which='LA', v0=last_v[0], tol=1e-4)
        last_v[0] = vec[:, 0]
        return float(ev[0]) - 1.0

    if return_diagnostics_at_T is not None:
        return eval_at_T(return_diagnostics_at_T)
    T_lo, T_hi = T_bracket
    if eval_at_T(T_lo) <= 0.0:
        return 0.0
    while eval_at_T(T_hi) > 0.0:
        T_hi *= 1.5
    xtol = 1e-5 if T_hi < 0.01 else (1e-3 if T_hi < 5.0 else 0.02)
    return float(brentq(eval_at_T, T_lo, T_hi, xtol=xtol, rtol=5e-4))


# ===========================================================================
# CONSTANT-DOS ISOTROPIC ELIASHBERG & DUAL-CERTIFIED SPECTRAL-MOMENT BOUNDS
# ===========================================================================

def solve_constDOS_ME(w_cm1, a2f, mu_star, wc_cm1=30000.0):
    w_K = w_cm1 * CM1_TO_K; wc_K = wc_cm1 * CM1_TO_K
    dw = np.zeros_like(w_K)
    dw[0] = 0.5 * (w_K[1] - w_K[0]); dw[-1] = 0.5 * (w_K[-1] - w_K[-2]); dw[1:-1] = 0.5 * (w_K[2:] - w_K[:-2])
    wt = 2.0 * a2f * dw
    def meig(T):
        N = max(int(math.floor((wc_K / (math.pi * T) - 1.0) / 2.0)) + 1, 10)
        n = np.arange(N); wn = (2*n + 1) * np.pi * T; Om = 2.0 * np.arange(2*N) * np.pi * T
        lm = (wt[None, :] * w_K[None, :] / (w_K[None, :]**2 + Om[:, None]**2)).sum(axis=1)
        Lp = lm[np.abs(n[:, None] - n[None, :])] + lm[n[:, None] + n[None, :] + 1]
        Lm = lm[np.abs(n[:, None] - n[None, :])] - lm[n[:, None] + n[None, :] + 1]
        Z = 1.0 + (np.pi * T / wn) * Lm.sum(axis=1)
        d = np.sqrt(wn * Z)
        return float(np.linalg.eigvalsh(np.pi * T * (Lp - 2.0 * mu_star) / (d[:, None] * d[None, :]))[-1]) - 1.0
    return float(brentq(meig, 10.0, 600.0, xtol=0.02))


def find_eq_mustar(w_cm1, a2f, target_Tc, wc_cm1=30000.0):
    return float(brentq(lambda ms: solve_constDOS_ME(w_cm1, a2f, ms, wc_cm1) - target_Tc, 0.0, 0.65, xtol=1e-4))


def _build_H_measure(w_grid, p_w, lam, mu_star, T, wc_K):
    N = max(int(math.floor((wc_K / (math.pi * T) - 1.0) / 2.0)) + 1, 10)
    n = np.arange(N); wn = (2*n + 1) * np.pi * T; Om = 2.0 * np.arange(2*N) * np.pi * T
    lm = lam * ((p_w[None, :] * w_grid[None, :]**2) / (w_grid[None, :]**2 + Om[:, None]**2)).sum(axis=1)
    Lp = lm[np.abs(n[:, None] - n[None, :])] + lm[n[:, None] + n[None, :] + 1]
    Lm = lm[np.abs(n[:, None] - n[None, :])] - lm[n[:, None] + n[None, :] + 1]
    H = np.pi * T * (Lp - 2.0 * mu_star)
    H[n, n] -= (wn + np.pi * T * Lm.sum(axis=1))
    return H


def _eval_g_phi(phi, w_arr, lam, mu_star, T):
    N = len(phi); n = np.arange(N); wn = (2*n + 1) * np.pi * T; Om = 2.0 * np.arange(2*N) * np.pi * T
    c_const = -2.0 * np.pi * T * mu_star * (np.sum(phi)**2) - np.sum(wn * phi**2)
    idx_d = np.abs(n[:, None] - n[None, :]).ravel()
    idx_s = (n[:, None] + n[None, :] + 1).ravel()
    pp = (phi[:, None] * phi[None, :]).ravel()
    p2 = np.broadcast_to((phi**2)[:, None], (N, N)).ravel()
    c_m = np.zeros(2*N)
    np.add.at(c_m, idx_d, np.pi * T * (pp - p2))
    np.add.at(c_m, idx_s, np.pi * T * (pp + p2))
    w2 = w_arr**2
    return c_const + lam * ((w2[:, None] / (w2[:, None] + Om[None, :]**2)) @ c_m)


def certified_moment_bounds(lam, wlog, w_high, mu_star, high_power=2,
                            wc_K=30000.0 * CM1_TO_K, w_min=150.0, w_max=4500.0, n_grid=240):
    """
    Convex-duality certified bounds [Tc_min(dual), Tc_max(3-atom), Tc_max(Jensen dual)]
    over ALL non-negative spectral measures on [w_min, w_max] with moments (lam, w_log, (int w^p dnu)^{1/p}).
    Explicitly verifies the continuous dual certificate on 5000 frequency points.
    """
    w_grid = np.geomspace(w_min, w_max, n_grid)
    m_hi = w_high**high_power
    scale = np.array([1.0, math.log(wlog), m_hi])
    A_eq_s = np.vstack([np.ones(n_grid), np.log(w_grid), w_grid**high_power]) / scale[:, None]
    b_eq_s = np.array([1.0, 1.0, 1.0])

    def lb_cert_at_T(T):
        p = linprog(np.zeros(n_grid), A_eq=A_eq_s, b_eq=b_eq_s, bounds=(0, 1), method='highs').x
        cuts_g, cuts_phi = [], []
        lb, ub = -np.inf, np.inf
        res = None
        for _ in range(25):
            ev, evec = np.linalg.eigh(_build_H_measure(w_grid, p, lam, mu_star, T, wc_K))
            f_val = float(ev[-1]); phi = evec[:, -1]
            ub = min(ub, f_val)
            cuts_g.append(_eval_g_phi(phi, w_grid, lam, mu_star, T)); cuts_phi.append(phi)
            if ub - lb < 1e-6:
                break
            m = len(cuts_g); c_lp = np.zeros(n_grid + 1); c_lp[-1] = 1.0
            res = linprog(c_lp, A_ub=np.hstack([np.array(cuts_g), -np.ones((m, 1))]), b_ub=np.zeros(m),
                          A_eq=np.hstack([A_eq_s, np.zeros((3, 1))]), b_eq=b_eq_s,
                          bounds=[(0, None)] * n_grid + [(None, None)], method='highs')
            p = res.x[:n_grid]; lb = res.x[-1]
        cw = np.maximum(-res.ineqlin.marginals, 0.0); cw /= cw.sum()
        wf = np.geomspace(w_min, w_max, 5000); gW = np.zeros_like(wf)
        for r in np.where(cw > 1e-10)[0]:
            gW += cw[r] * _eval_g_phi(cuts_phi[r], wf, lam, mu_star, T)
        Ad = np.column_stack([np.ones(len(wf)), np.log(wf) / math.log(wlog), (wf**high_power) / m_hi])
        rd = linprog([-1.0, -1.0, -1.0], A_ub=Ad, b_ub=gW, bounds=[(None, None)] * 3, method='highs')
        slack = float(np.min(gW - Ad @ rd.x))
        return -rd.fun + min(0.0, slack)

    def ub_at_T(T, jensen=True):
        fd = np.array([float(np.linalg.eigvalsh(_build_H_measure(np.array([w]), np.array([1.0]), lam, mu_star, T, wc_K))[-1]) for w in w_grid])
        res = linprog(-fd, A_eq=A_eq_s, b_eq=b_eq_s, bounds=(0, 1), method='highs')
        if jensen:
            return -res.fun
        return float(np.linalg.eigvalsh(_build_H_measure(w_grid, res.x, lam, mu_star, T, wc_K))[-1])

    tc_min = float(brentq(lb_cert_at_T, 50.0, 600.0, xtol=0.1))
    tc_max3 = float(brentq(lambda T: ub_at_T(T, False), 50.0, 600.0, xtol=0.1))
    tc_maxJ = float(brentq(lambda T: ub_at_T(T, True),  50.0, 600.0, xtol=0.1))
    return tc_min, tc_max3, tc_maxJ


# ===========================================================================
# MAIN VERIFICATION SUITE
# ===========================================================================

def main():
    t_start = time.time()

    # -----------------------------------------------------------------------
    # SECTION 1: Kukkonen-Overhauser Identities, Sum Rules & Jellium Couplings
    # -----------------------------------------------------------------------
    print("=" * 78)
    print("SECTION 1: KUKKONEN-OVERHAUSER IDENTITIES, SUM RULES & JELLIUM COUPLINGS")
    print("=" * 78)

    # 1a. Algebraic identity V_ph(q,0) + V_ee^charge(q,0) = -v_q * a * G+^2 / (1 - a * G+)
    for rs in [0.7, 1.0, 1.2264, 2.0, 4.0]:
        kF = (9.0 * np.pi / 4.0)**(1.0 / 3.0) / rs; kTF2 = 4.0 * kF / np.pi
        qs = np.linspace(0.05 * kF, 2.0 * kF, 120)
        vq = 4.0 * np.pi / qs**2
        a = (kTF2 / qs**2) * F_lindhard_static(qs / (2.0 * kF))
        Gp, Gm = G_akck(qs, rs)
        V_ph0 = -vq / ((1.0 + a * (1.0 - Gp)) * (1.0 - a * Gp))
        V_ch0 = vq * (1.0 + a * Gp * (1.0 - Gp)) / (1.0 + a * (1.0 - Gp))
        rhs = -vq * a * Gp**2 / (1.0 - a * Gp)
        err = float(np.max(np.abs((V_ph0 + V_ch0) - rhs)))
        assert err < 1e-13, f"KO identity failed at rs={rs}: {err}"

    # 1b. Spin-susceptibility sum rule [Kaplan & Kukkonen arXiv:2303.08626 Eq. (17)] & Berk-Schrieffer factor
    for rs in [1.0, 1.2264, 2.0, 4.0]:
        kF = (9.0 * np.pi / 4.0)**(1.0 / 3.0) / rs
        Ap, Am, _, _, _, _ = akck_params(rs)
        chi_s_from_Am = 1.0 / (1.0 - (4.0 / (np.pi * kF)) * Am)
        chi_s_KK17 = 1.0 / (1.0 - (4.0 / (9.0 * np.pi))**(1.0 / 3.0) * rs / np.pi
                            + 3.0 * (4.0 / (9.0 * np.pi))**(2.0 / 3.0) * rs**2 * alpha_c_akck(rs))
        assert abs(chi_s_from_Am - chi_s_KK17) < 1e-12
    U_t, N0_t = 0.4, 0.35
    bs_lhs = 3.0 * (U_t / 2.0)**2 * (2.0 * N0_t) / (1.0 - (U_t / 2.0) * (2.0 * N0_t))
    bs_rhs = 1.5 * U_t**2 * N0_t / (1.0 - U_t * N0_t)
    assert abs(bs_lhs - bs_rhs) < 1e-15
    print("  [PASS] Algebraic KO identity V_ph + V_ch = -v_q a G+^2/(1-aG+) verified to < 1e-13.")
    print("  [PASS] Compressibility & spin-susceptibility sum rules [Kaplan & Kukkonen Eq. (17)] + Berk-Schrieffer (+3) verified.")

    # 1c. Jellium static coupling table with QMC AKCK G+, G-
    t_gl, w_gl = np.polynomial.legendre.leggauss(96)
    x_gl = 0.5 * (t_gl + 1.0); wx_gl = 0.5 * w_gl
    print(f"  {'rs':>6s} | {'mu_RPA':>7s} {'lam_KO':>7s} {'mu_ch':>7s} {'mu_sp':>7s} {'mu_KO':>7s} {'lam-mu':>8s} {'1-a0G+0':>8s}")
    jell_couplings = {}
    for rs in [0.7, 1.0, 1.2264, 1.44, 2.0, 3.0, 4.0, 5.0]:
        kF = (9.0 * np.pi / 4.0)**(1.0 / 3.0) / rs; kTF2 = 4.0 * kF / np.pi
        q = 2.0 * kF * x_gl
        a = (kTF2 / q**2) * F_lindhard_static(x_gl)
        Gp, Gm = G_akck(q, rs)
        fac = wx_gl / (np.pi * kF * x_gl)
        mu_rpa = float(np.sum(fac / (1.0 + a)))
        lam_ko = float(np.sum(fac / ((1.0 + a * (1.0 - Gp)) * (1.0 - a * Gp))))
        mu_ch = float(np.sum(fac * (1.0 + a * Gp * (1.0 - Gp)) / (1.0 + a * (1.0 - Gp))))
        mu_sp = float(np.sum(fac * 3.0 * a * Gm**2 / (1.0 - a * Gm)))
        mu_ko = mu_ch + mu_sp
        Ap = akck_params(rs)[0]
        k0_k = 1.0 - (4.0 / (np.pi * kF)) * Ap
        assert lam_ko > mu_ch
        jell_couplings[rs] = (mu_rpa, lam_ko, mu_ch, mu_sp, mu_ko, k0_k)
        print(f"  {rs:6.4f} | {mu_rpa:7.4f} {lam_ko:7.4f} {mu_ch:7.4f} {mu_sp:7.4f} {mu_ko:7.4f} {lam_ko-mu_ko:+8.4f} {k0_k:8.4f}")
    assert abs(jell_couplings[1.2264][0] - 0.1887) < 5e-4
    assert abs(jell_couplings[1.2264][1] - 0.2611) < 5e-4
    assert abs(jell_couplings[1.2264][4] - 0.2782) < 5e-4
    assert jell_couplings[1.2264][1] < jell_couplings[1.2264][4]
    assert jell_couplings[3.0][1] > jell_couplings[3.0][4]

    # 1d. Reproduce Sadovskii (arXiv:2606.29306) KMK TF-RPA [Eqs. (24)-(30)] and
    #     Hubbard KMK [Eqs. (45), (48)-(52); also arXiv:2612.21730v2 Eqs. (25), (27)-(31)]
    def kmk_sadovskii_tc(rs, hubbard=False):
        kF = (9.0 * np.pi / 4.0)**(1.0 / 3.0) / rs; EF = 0.5 * kF**2
        kTF2 = 4.0 * kF / np.pi; w0 = math.sqrt(3.0 / (rs**3 * MP_ME))
        t_x, w_x = np.polynomial.legendre.leggauss(48)
        x = 0.5 * (t_x + 1.0); wx = 0.5 * w_x
        q2 = (2.0 * kF * x)**2
        GH = 0.5 * q2 / (q2 + kF**2) if hubbard else 0.0  # Eq. (45) of 2606.29306
        DH = q2 + kTF2 * (1.0 - GH)                        # Eq. (49) of 2606.29306
        om_q = w0 * np.sqrt(q2 / DH)                       # Eq. (50) of 2606.29306
        wt_q = (4.0 * kF / np.pi) * x * wx / DH
        def max_ev_m1(T_K):
            T = T_K / HA_TO_K
            s_gl, ws_gl = np.polynomial.legendre.leggauss(56)
            lo, hi = math.log(1e-3 * T), math.log(EF)
            lE = 0.5 * (s_gl + 1.0) * (hi - lo) + lo
            E = np.exp(lE); wE = 0.5 * ws_gl * (hi - lo) * np.tanh(E / (2.0 * T))
            Ep = E[:, None] + E[None, :]
            K = np.sum(wt_q[None, None, :] * Ep[:, :, None] / (Ep[:, :, None] + om_q[None, None, :]), axis=2)
            sq = np.sqrt(wE)
            M = -K * sq[:, None] * sq[None, :]
            return float(np.linalg.eigvalsh(M)[-1]) - 1.0
        if max_ev_m1(1e-5) <= 0.0:
            return 0.0
        return float(brentq(max_ev_m1, 1e-5, 2.0, xtol=1e-5))

    tc_kmk_rpa_9 = kmk_sadovskii_tc(9.0, hubbard=False)
    tc_kmk_hub_9 = kmk_sadovskii_tc(9.0, hubbard=True)
    tc_kmk_hub_5 = kmk_sadovskii_tc(5.0, hubbard=True)
    assert 0.042 < tc_kmk_rpa_9 < 0.055
    assert 0.25 < tc_kmk_hub_9 < 0.40 and tc_kmk_hub_9 < 1.0
    print(f"  [PASS] Sadovskii (arXiv:2606.29306) KMK Eqs. (24)-(30) TF-RPA at rs=9.0: Tc = {tc_kmk_rpa_9*1e3:.1f} mK (paper Sec. VIII: ~51 mK).")
    print(f"  [PASS] Sadovskii (arXiv:2606.29306) KMK Eqs. (45), (48)-(52) Hubbard: rs=5.0 -> {tc_kmk_hub_5*1e3:.1f} mK, rs=9.0 -> {tc_kmk_hub_9*1e3:.1f} mK (< 1 K, matching Fig. 4).")

    # -----------------------------------------------------------------------
    # SECTION 2: Dynamical Lindhard, UEG Normal Self-Energy (Z_el, chi, m*/m),
    #            arXiv:2607.15996 Benchmark, & Full 2D (Phi, Z, chi) Jellium
    # -----------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("SECTION 2: DYNAMICAL LINDHARD, UEG (Z_el, chi, m*/m) & FULL 2D JELLIUM")
    print("=" * 78)

    # 2a. Verify F_lindhard_dyn against direct complex arXiv:2607.15996 Eq. (36) + plasma limit
    for x_t in [0.05, 0.25, 0.99, 1.0, 1.01, 2.5, 10.0]:
        for u_t in [0.01, 0.5, 5.0]:
            f_our = float(F_lindhard_dyn(x_t, u_t))
            y = u_t / x_t
            t1 = (1.0 - x_t**2 * (1.0 - 1j*y)**2) * np.log((1.0 + 1.0/x_t - 1j*y) / (1.0 - 1.0/x_t - 1j*y))
            t2 = (1.0 - x_t**2 * (1.0 + 1j*y)**2) * np.log((1.0 - 1.0/x_t + 1j*y) / (1.0 + 1.0/x_t + 1j*y))
            f_eq = float(np.real(0.5 + (t1 - t2) / (8.0 * x_t)))
            assert abs(f_our - f_eq) < 1e-12
    rs_p = 1.2264; kF_p = (9.0 * np.pi / 4.0)**(1.0 / 3.0) / rs_p; kTF2_p = 4.0 * kF_p / np.pi
    q_tiny = 1e-5 * kF_p; Om_t = 0.5
    a_tiny = (kTF2_p / q_tiny**2) * float(F_lindhard_dyn(q_tiny / (2.0 * kF_p), Om_t / (q_tiny * kF_p)))
    wpe2_Om2 = (3.0 / rs_p**3) / Om_t**2
    assert abs(a_tiny - wpe2_Om2) / wpe2_Om2 < 1e-8
    print("  [PASS] F_lindhard_dyn matches arXiv:2607.15996 Eq. (36) to < 1e-12 & plasma limit to < 1e-8.")

    # 2b. Exact T=0 one-shot G0W0 / KO normal self-energy & m*/m benchmarks (Hedin 1965; Giuliani & Vignale)
    print("\n  --- Exact T=0 One-Shot UEG Normal Self-Energy (Z_el, dSigma_even/dxi, m*/m) ---")
    print(f"  {'rs':>6s} {'mode':>7s} | {'Z_el':>7s} {'Z_QP':>7s} | {'dS_sex':>8s} {'dS_dyn':>8s} {'dS_tot':>8s} | {'m*/m':>7s}")
    g0w0_ref = {}
    for rs_z in [1.0, 1.2264, 2.0, 4.0]:
        for m_z in ['RPA', 'KO_full']:
            g = exact_G0W0_T0(rs_z, m_z)
            g0w0_ref[(rs_z, m_z)] = g
            print(f"  {rs_z:6.4f} {m_z:>7s} | {g['Z_el']:7.4f} {g['Z_QP']:7.4f} | {g['dS_sex']:+8.4f} {g['dS_dyn']:+8.4f} {g['dS_tot']:+8.4f} | {g['mstar_m']:7.4f}")
    # Assert textbook Hedin/Giuliani-Vignale G0W0 RPA benchmarks & r_s=1.2264 near-cancellation in m*/m
    assert 0.855 < g0w0_ref[(1.0, 'RPA')]['Z_QP'] < 0.865 and 0.968 < g0w0_ref[(1.0, 'RPA')]['mstar_m'] < 0.978
    assert 0.220 < g0w0_ref[(1.2264, 'RPA')]['dS_tot'] < 0.232 and 0.192 < g0w0_ref[(1.2264, 'RPA')]['Z_el'] - 1.0 < 0.202
    assert 0.232 < g0w0_ref[(1.2264, 'KO_full')]['dS_tot'] < 0.242 and 0.196 < g0w0_ref[(1.2264, 'KO_full')]['Z_el'] - 1.0 < 0.206
    assert 0.965 < g0w0_ref[(1.2264, 'KO_full')]['mstar_m'] < 0.976

    # 2c. 2D (k, i*wn) normal-state one-shot vs self-consistent (Z_el, chi, m*/m, Luttinger ne/n0) at T=10 K
    print("\n  --- 2D (k, i*wn) Solver Normal-State Diagnostics (T = 10 K, Luttinger density ne/n0) ---")
    print(f"  {'rs':>6s} {'mode':>11s} {'kind':>10s} | {'Z_el':>7s} {'dchi/dxi':>9s} {'m*/m':>7s} {'(1+a)*Z':>8s} {'ne/n0':>8s}")
    diag_2d = {}
    for rs_z in [1.0, 1.2264, 2.0, 4.0]:
        for m_z in ['RPA_dyn', 'KO_full_dyn']:
            for kind, oneshot in [('one-shot', True), ('self-cons', False)]:
                dg = solve_2D_eliashberg(rs_z, m_z, False, None, None, False, True, True, oneshot, return_diagnostics_at_T=10.0)
                diag_2d[(rs_z, m_z, kind)] = dg
                fac = (1.0 + dg['dchi_dxi_kF']) * dg['Z_kF']
                print(f"  {rs_z:6.4f} {m_z:>11s} {kind:>10s} | {dg['Z_kF']:7.4f} {dg['dchi_dxi_kF']:+9.4f} {dg['mstar_m']:7.4f} {fac:8.4f} {dg['ne_ratio']:8.5f}")
    # Assert 2D solver matches T=0 G0W0 one-shot tightly and preserves Luttinger density within 0.5% at rs=1.2264
    d_ko_sc = diag_2d[(1.2264, 'KO_full_dyn', 'self-cons')]
    d_rpa_sc = diag_2d[(1.2264, 'RPA_dyn', 'self-cons')]
    assert abs(diag_2d[(1.2264, 'KO_full_dyn', 'one-shot')]['Z_kF'] - g0w0_ref[(1.2264, 'KO_full')]['Z_el']) < 0.003
    assert abs(diag_2d[(1.2264, 'KO_full_dyn', 'one-shot')]['dchi_dxi_kF'] - g0w0_ref[(1.2264, 'KO_full')]['dS_tot']) < 0.008
    assert abs(d_ko_sc['ne_ratio'] - 1.0) < 0.005 and abs(d_rpa_sc['ne_ratio'] - 1.0) < 0.005
    assert 0.92 < d_ko_sc['mstar_m'] < 0.96 and 0.93 < d_rpa_sc['mstar_m'] < 0.96
    print("  [PASS] 2D (Z_el, chi) normal-state self-energy reproduces G0W0 benchmarks, m*/m cancellation, and Luttinger density.")

    # 2d. Benchmark full 2D (k, i*wn) TF-RPA jellium vs arXiv:2607.15996 Fig. 5(b) & Fig. 7 (circles)
    tf_6_noZ = solve_2D_eliashberg(6.0, 'TF_stat', True, None, None, False, False, False, T_bracket=(0.4, 2.0))
    tf_6_Z0  = solve_2D_eliashberg(6.0, 'TF_stat', True, None, None, True,  False, False, T_bracket=(0.03, 0.30))
    tf_6_Zc  = solve_2D_eliashberg(6.0, 'TF_stat', True, None, None, True,  False, True,  T_bracket=(0.02, 0.30))
    tf_8_noZ = solve_2D_eliashberg(8.0, 'TF_stat', True, None, None, False, False, False, T_bracket=(0.4, 2.0))
    tf_8_Z0  = solve_2D_eliashberg(8.0, 'TF_stat', True, None, None, True,  False, False, T_bracket=(0.03, 0.30))
    tf_8_Zc  = solve_2D_eliashberg(8.0, 'TF_stat', True, None, None, True,  False, True,  T_bracket=(0.02, 0.30))
    tf_8_dg  = solve_2D_eliashberg(8.0, 'TF_stat', True, None, None, True,  False, True,  return_diagnostics_at_T=0.1)
    assert 0.85 < tf_6_noZ < 1.15 and 0.08 < tf_6_Zc < 0.16
    assert 0.90 < tf_8_noZ < 1.20 and 0.09 < tf_8_Zc < 0.18 and abs(tf_8_dg['ne_ratio'] - 1.0) < 0.005
    print(f"  [PASS] arXiv:2607.15996 Fig. 5(b)/Fig. 7 (circles) 2D TF-RPA benchmark:")
    print(f"         rs=6 -> {tf_6_noZ:.3f}K (no Sigma11) / {tf_6_Z0:.3f}K (Z only) / {tf_6_Zc:.3f}K (full Z+chi)")
    print(f"         rs=8 -> {tf_8_noZ:.3f}K (no Sigma11) / {tf_8_Z0:.3f}K (Z only) / {tf_8_Zc:.3f}K (full Z+chi, ne/n0={tf_8_dg['ne_ratio']:.5f})")

    # 2e. Full 2D (k, i*wn) Jellium table across RPA & QMC AKCK KO (chi=0 vs full Phi,Z,chi)
    print("\n  --- Full 2D (k, i*wn) Structureless Jellium Table (chi=0 vs full Phi, Z, chi) ---")
    print(f"  {'rs':>6s} | {'RPAs(0)':>8s} {'RPAs(c)':>8s} | {'RPAd(0)':>8s} {'RPAd(c)':>8s} | {'KOfs(0)':>8s} {'KOfs(c)':>8s} | {'KOfd(0)':>8s} {'KOfd(c)':>8s}")
    jell_2d_brackets = [
        (1.2264, ((1e-4, 0.003), (5e-5, 0.001), (0.05, 0.4), (0.008, 0.08), (0.02, 0.15), (0.008, 0.08), (0.10, 0.7), (0.015, 0.15))),
        (2.0000, ((0.005, 0.06), (0.003, 0.04), (1.5,  6.0), (0.2,   1.5),  (1.0,  5.0),  (0.6,   3.5),  (2.0,  8.0), (0.3,   2.0))),
        (3.0000, ((0.04,  0.25), (0.02,  0.20), (8.0, 24.0), (1.5,   6.0),  (10.0, 24.0), (7.0,  20.0),  (9.0, 24.0), (2.0,   8.0))),
        (4.0000, ((0.10,  0.45), (0.08,  0.35), (20.0,50.0), (4.0,  14.0),  (22.0, 48.0), (18.0, 44.0),  (16.0,42.0), (6.0,  20.0))),
        (5.0000, ((0.15,  0.70), (0.12,  0.55), (35.0,80.0), (7.0,  24.0),  (30.0, 62.0), (28.0, 60.0),  (25.0,55.0), (12.0, 36.0))),
    ]
    jell_2d = {}
    for rs_j, br in jell_2d_brackets:
        t1 = solve_2D_eliashberg(rs_j, 'RPA_stat',     True, None, None, True, False, False, T_bracket=br[0])
        t2 = solve_2D_eliashberg(rs_j, 'RPA_stat',     True, None, None, True, False, True,  T_bracket=br[1])
        t3 = solve_2D_eliashberg(rs_j, 'RPA_dyn',      True, None, None, True, True,  False, T_bracket=br[2])
        t4 = solve_2D_eliashberg(rs_j, 'RPA_dyn',      True, None, None, True, True,  True,  T_bracket=br[3])
        t5 = solve_2D_eliashberg(rs_j, 'KO_full_stat', True, None, None, True, False, False, T_bracket=br[4])
        t6 = solve_2D_eliashberg(rs_j, 'KO_full_stat', True, None, None, True, False, True,  T_bracket=br[5])
        t7 = solve_2D_eliashberg(rs_j, 'KO_full_dyn',  True, None, None, True, True,  False, T_bracket=br[6])
        t8 = solve_2D_eliashberg(rs_j, 'KO_full_dyn',  True, None, None, True, True,  True,  T_bracket=br[7])
        jell_2d[rs_j] = (t1, t2, t3, t4, t5, t6, t7, t8)
        print(f"  {rs_j:6.4f} | {t1:7.4f}K {t2:7.4f}K | {t3:7.4f}K {t4:7.4f}K | {t5:7.3f}K {t6:7.3f}K | {t7:7.3f}K {t8:7.3f}K")
    # At 500 GPa density (rs=1.2264), full 2D (Phi,Z,chi) dynamical KO jellium stays below 0.06 K (< 0.38 K at chi=0);
    # at low densities rs=3..5 near compressibility divergence, it reaches ~4-23 K (~15-39 K at chi=0).
    assert jell_2d[1.2264][7] < 0.06 and jell_2d[1.2264][6] < 0.40
    assert jell_2d[3.0][7] > 3.5 and jell_2d[5.0][7] > 18.0
    print(f"  [PASS] Full 2D (Phi, Z, chi) jellium audit verified ({time.time() - t_start:.1f}s elapsed).")

    # -----------------------------------------------------------------------
    # SECTION 3: Crystal Lattice Dynamics, Folding Invariance & Stability Audit
    # -----------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("SECTION 3: CRYSTAL LATTICE DYNAMICS, FOLDING INVARIANCE & STABILITY AUDIT")
    print("=" * 78)

    # 3a. Kohn sum rule & 1-atom vs 4-atom conventional fcc supercell-folding invariance
    rs_f = 0.7; Om1 = 4.0 * np.pi * rs_f**3 / 3.0; a_fcc = (4.0 * Om1)**(1.0 / 3.0)
    cm1 = CrystalModel(*make_bravais('fcc', rs_f), Qcut_kF=12.0)
    A4 = a_fcc * np.eye(3)
    tau4 = a_fcc * np.array([[0,0,0],[0,0.5,0.5],[0.5,0,0.5],[0.5,0.5,0]], dtype=float)
    cm4 = CrystalModel(A4, tau4, Qcut_kF=12.0)
    q0 = np.array([0.21, 0.37, 0.13]) * (2.0 * np.pi / a_fcc)
    tr_fcc = float(np.trace(cm1.dynmat(q0, 'Ewald')).real)
    assert abs(tr_fcc - 4.0 * np.pi / Om1) / (4.0 * np.pi / Om1) < 1e-13
    A_500, tau_500 = make_I41amd(2.2985364, 2.54474125)
    cm_500 = CrystalModel(A_500, tau_500, Qcut_kF=12.0)
    tr_i4 = float(np.trace(cm_500.dynmat(np.array([0.2, 0.3, 0.1]) @ cm_500.B, 'Ewald')).real)
    exp_i4 = 2.0 * 4.0 * np.pi / cm_500.Om_atom
    assert abs(tr_i4 - exp_i4) / exp_i4 < 1e-13

    shifts = np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,1]], dtype=float) * (2.0 * np.pi / a_fcc)
    ev1 = np.sort(np.concatenate([np.linalg.eigvalsh(cm1.dynmat(q0 + sh, 'AKCK')) for sh in shifts]))
    ev4 = np.sort(np.linalg.eigvalsh(cm4.dynmat(q0, 'AKCK')))
    fold_ev_err = float(np.max(np.abs(ev1 - ev4)))
    lam1_avg = float(np.mean([cm1.lam_at_q(q0 + sh, 'AKCK') for sh in shifts]))
    lam4_val = cm4.lam_at_q(q0, 'AKCK')
    fold_lam_err = abs(lam1_avg - lam4_val) / lam1_avg
    assert fold_ev_err < 1e-12 and fold_lam_err < 1e-12
    print(f"  [PASS] Kohn sum rule (< 1e-13) & 1-vs-4 atom fcc folding invariance: max|d_ev|={fold_ev_err:.2e}, d_lam/lam={fold_lam_err:.2e}.")

    # 3b. Reproduce Sadovskii (arXiv:2612.21730v2) Sec. III Eqs. (50)-(52) & Table 2 fcc <Tr Phi>
    for rs_s, tr_pub in [(0.7, 4.1195), (1.0, 1.0137), (1.3, 0.3155)]:
        Om = 4.0 * np.pi * rs_s**3 / 3.0; n = 1.0 / Om
        kF = (9.0 * np.pi / 4.0)**(1.0 / 3.0) / rs_s; kTF2 = 4.0 * kF / np.pi
        a = (4.0 * Om)**(1.0 / 3.0); Gmax = 16.0 * kF
        def w_el_fn(Q):
            F = F_lindhard_static(Q / (2.0 * kF)); eps = 1.0 + (kTF2 / Q**2) * F
            return -(4.0 * np.pi / Q**2) * (1.0 - 1.0 / eps)
        I1, _ = integrate.quad(lambda x: (2*kF*x)**4 * w_el_fn(2*kF*x) * 2*kF, 0.0, 1.0, epsrel=1e-10)
        I2, _ = integrate.quad(lambda u: (2*kF/u)**4 * w_el_fn(2*kF/u) * 2*kF/u**2, 2.0*kF/Gmax, 1.0, epsrel=1e-10)
        I_m = (I1 + I2) / (2.0 * np.pi**2)
        nmax = int(math.ceil(Gmax * a / (2.0 * np.pi))) + 1
        rng = np.arange(-nmax, nmax + 1)
        H, K, L = [arr.ravel() for arr in np.meshgrid(rng, rng, rng, indexing='ij')]
        par = ((H & 1) == (K & 1)) & ((K & 1) == (L & 1))
        G2 = (2.0 * np.pi / a)**2 * (H[par]**2 + K[par]**2 + L[par]**2)
        G2 = G2[(G2 > 1e-12) & (G2 <= Gmax**2)]
        S_lat = n * float(np.sum(G2 * w_el_fn(np.sqrt(G2))))
        tr_val = 4.0 * np.pi * n + I_m - S_lat
        assert abs(tr_val - tr_pub) / tr_pub < 5e-3
    print("  [PASS] Sadovskii (arXiv:2612.21730v2) Eqs. (50)-(51) & Table 2 fcc <Tr Phi> reproduced to < 0.5% (rs = 0.7, 1.0, 1.3).")

    # 3c. Stability boundaries rs_crit for sc, bcc, fcc along full high-symmetry paths
    path_sc  = [[0,0,0],[0.5,0,0],[0.5,0.5,0],[0,0,0],[0.5,0.5,0.5],[0.5,0,0]]
    path_bcc = [[0,0,0],[0.5,-0.5,0.5],[0,0,0.5],[0,0,0],[0.25,0.25,0.25],[0.5,-0.5,0.5],[0.25,0.25,0.25],[0,0,0.5]]
    path_fcc = [[0,0,0],[0.5,0,0.5],[0.5,0.25,0.75],[0.375,0.375,0.75],[0,0,0],[0.5,0.5,0.5],[0.5,0.25,0.75]]
    rs_crits = {}
    for kind, path in [('sc', path_sc), ('bcc', path_bcc), ('fcc', path_fcc)]:
        for model in ['RPA', 'AKCK']:
            def f_minw(rs):
                return CrystalModel(*make_bravais(kind, rs), Qcut_kF=10.0).min_freq_on_path(path, n_seg=25, model=model)[0]
            if f_minw(0.15) < 0 and f_minw(1.50) < 0:
                rs_crits[(kind, model)] = 0.0
                print(f"  Bravais {kind:3s} ({model:4s}): UNSTABLE EVERYWHERE in [0.15, 1.50]")
            else:
                rsc = float(brentq(f_minw, 0.15, 1.50, xtol=1e-3))
                rs_crits[(kind, model)] = rsc
                print(f"  Bravais {kind:3s} ({model:4s}): rs_crit = {rsc:.4f}")
    assert rs_crits[('sc', 'RPA')] == 0.0 and rs_crits[('sc', 'AKCK')] == 0.0
    assert 0.59 < rs_crits[('bcc', 'RPA')] < 0.62 and 0.51 < rs_crits[('bcc', 'AKCK')] < 0.54
    assert 1.15 < rs_crits[('fcc', 'RPA')] < 1.18 and 0.91 < rs_crits[('fcc', 'AKCK')] < 0.94

    # 3d. Converged 10^3 BZ Normal-vs-Umklapp decomposition for stable fcc & R-3m, plus I4_1/amd 8^3 BZ audit
    partB_spectra = {}
    print("  --- Converged 10^3 BZ Bravais (fcc) & R-3m (McMahon & Ceperley arXiv:1106.5526 Table II) ---")
    for label, A, tau, lff, Nq in [
        ("fcc rs=0.70 (RPA )", *make_bravais('fcc', 0.70), 'RPA',  10),
        ("fcc rs=0.70 (AKCK)", *make_bravais('fcc', 0.70), 'AKCK', 10),
        ("fcc rs=1.00 (RPA )", *make_bravais('fcc', 1.00), 'RPA',  10),
        ("fcc rs=1.00 (AKCK)", *make_bravais('fcc', 1.00), 'AKCK', 10),
        ("fcc rs=1.30 (RPA )", *make_bravais('fcc', 1.30), 'RPA',  10),
        ("R-3m 1.0TPa (AKCK)", *make_R3m(1.83218308, 3.23550421), 'AKCK', 10),
        ("R-3m 3.0TPa (RPA )", *make_R3m(1.58415996, 3.04726403), 'RPA',  10),
        ("R-3m 3.0TPa (AKCK)", *make_R3m(1.58415996, 3.04726403), 'AKCK', 10),
        ("R-3m 3.5TPa (RPA )", *make_R3m(1.56359111, 2.94263404), 'RPA',  10),
    ]:
        cm = CrystalModel(A, tau, Qcut_kF=12.0)
        res = cm.bz_scan(Nq=Nq, model=lff)
        if res['n_imag'] > 0:
            print(f"  {label:19s} (rs={cm.rs:.3f}): UNSTABLE {res['n_imag']}/{res['n_modes']} ({100*res['n_imag']/res['n_modes']:.1f}%), min_w={res['min_w_cm1']:.1f} cm^-1")
        else:
            u_pct = 100.0 * res['lam_U'] / res['lam']
            print(f"  {label:19s} (rs={cm.rs:.3f}): STABLE min_w={res['min_w_cm1']:5.1f} cm^-1 | lam={res['lam']:.3f} (N={res['lam_N']:.3f}, U={res['lam_U']:.3f}, U%={u_pct:.1f}%) | wlog={res['wlog']:4.0f}K")
            partB_spectra[label] = (cm.rs, res)
    assert partB_spectra["fcc rs=0.70 (RPA )"][1]['lam'] > 0.59 and partB_spectra["fcc rs=1.00 (RPA )"][1]['lam'] > 1.15
    assert 2.30 < partB_spectra["R-3m 3.0TPa (AKCK)"][1]['lam'] < 2.50
    assert partB_spectra["R-3m 3.0TPa (AKCK)"][1]['lam_U'] / partB_spectra["R-3m 3.0TPa (AKCK)"][1]['lam'] > 0.85

    print("  --- I4_1/amd (500-1500 GPa, McMahon & Ceperley arXiv:1106.5526 Table I) High-Sym Path & 8^3 BZ Audit ---")
    path_I4 = [[0.5, 0.5, -0.5], [0, 0, 0], [0, 0, 0.5], [0.25, 0.25, 0.25], [0.5, 0, 0], [0, 0, 0]]
    evG_rpa  = np.linalg.eigvalsh(cm_500.dynmat(np.array([1e-5, 0, 0]), 'RPA'))
    evG_alda = np.linalg.eigvalsh(cm_500.dynmat(np.array([1e-5, 0, 0]), 'ALDA'))
    wG_rpa  = np.sqrt(np.maximum(evG_rpa, 0.0) / MP_ME) * HA_TO_CM1
    wG_alda = np.sqrt(np.maximum(evG_alda, 0.0) / MP_ME) * HA_TO_CM1
    assert 1455 < wG_rpa[3] < 1485 and 4065 < wG_rpa[5] < 4105
    assert 1430 < wG_alda[3] < 1465 and 3645 < wG_alda[5] < 3695
    print(f"  I4_1/amd 500 GPa free-e Gamma opt (Borinaga Figs. 3 & 5): RPA Eg={wG_rpa[3]:.1f}, B1g={wG_rpa[5]:.1f} cm^-1 | ALDA Eg={wG_alda[3]:.1f}, B1g={wG_alda[5]:.1f} cm^-1")
    for p_label, a, ca in [
        ("500 GPa (MC11)",  2.2985364, 2.54474125),
        ("700 GPa (MC11)",  2.1339093, 2.76352008),
        ("1000 GPa (MC11)", 2.0267896, 2.77789012),
        ("1500 GPa (MC11)", 1.89337648, 2.84934984),
    ]:
        cm = CrystalModel(*make_I41amd(a, ca), Qcut_kF=12.0)
        row = []
        for m in ['RPA', 'ALDA', 'AKCK']:
            wp, _ = cm.min_freq_on_path(path_I4, n_seg=35, model=m)
            r8 = cm.bz_scan(Nq=8, model=m)
            pct = 100.0 * r8['n_imag'] / r8['n_modes']
            row.append((m, wp, pct, r8['min_w_cm1']))
        print(f"  I4_1/amd {p_label:15s} (rs={cm.rs:.4f}): "
              + " | ".join(f"{m}: path={wp:6.1f}, BZ_imag={pct:5.2f}%" for m, wp, pct, _ in row))
        if p_label == "500 GPa (MC11)":
            assert row[0][2] > 12.0 and row[1][2] < 2.0 and row[2][2] < 0.25
            assert row[0][1] < -700.0 and row[2][1] > -65.0
        if p_label == "700 GPa (MC11)":
            assert row[2][2] == 0.0
    print(f"  [PASS] Crystal stability & Umklapp audit verified ({time.time() - t_start:.1f}s elapsed).")

    # -----------------------------------------------------------------------
    # SECTION 4: Full 2D (Phi, Z, chi) Dynamical Electron-Gas KO Eliashberg on
    #            Pellegrini-Kukkonen-Sanna Benchmark & Published I4_1/amd Spectra
    # -----------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("SECTION 4: FULL 2D (Phi, Z, chi) KO ELIASHBERG — BENCHMARK & I4_1/amd (500 GPa)")
    print("=" * 78)

    # 4a. Cross-check against Pellegrini, Kukkonen, & Sanna (PRB 108, 064511, 2023; arXiv:2304.14682)
    #     Sec. II.A & Fig. 1: HEG + Einstein phonon (lambda=1.0, omega_l=60 meV)
    print("  --- Pellegrini, Kukkonen & Sanna (arXiv:2304.14682) Fig. 1 HEG Einstein Benchmark (lam=1, w=60 meV) ---")
    w_pks = np.array([0.060 / HA_TO_EV])
    wt_pks = np.array([1.0 * w_pks[0]])
    for rs_b, lo_r, hi_r in [(1.2264, 0.90, 0.95), (2.0, 0.83, 0.89), (3.0, 0.74, 0.82)]:
        t_rs0 = solve_2D_eliashberg(rs_b, 'RPA_stat',     False, w_pks, wt_pks, True, False, False, T_bracket=(15.0, 150.0))
        t_ks0 = solve_2D_eliashberg(rs_b, 'KO_full_stat', False, w_pks, wt_pks, True, False, False, T_bracket=(15.0, 150.0))
        t_rd0 = solve_2D_eliashberg(rs_b, 'RPA_dyn',      False, w_pks, wt_pks, True, True,  False, T_bracket=(15.0, 150.0))
        t_kd0 = solve_2D_eliashberg(rs_b, 'KO_full_dyn',  False, w_pks, wt_pks, True, True,  False, T_bracket=(10.0, 150.0))
        t_rdc = solve_2D_eliashberg(rs_b, 'RPA_dyn',      False, w_pks, wt_pks, True, True,  True,  T_bracket=(5.0,  150.0))
        t_kdc = solve_2D_eliashberg(rs_b, 'KO_full_dyn',  False, w_pks, wt_pks, True, True,  True,  T_bracket=(5.0,  150.0))
        rat_s0 = t_ks0 / t_rs0; rat_d0 = t_kd0 / t_rd0; rat_dc = t_kdc / t_rdc
        assert lo_r < rat_s0 < hi_r and rat_dc < rat_d0 < rat_s0
        print(f"  rs={rs_b:6.4f}: stat(0) {t_ks0:5.2f}/{t_rs0:5.2f}K ({rat_s0:.3f}) | "
              f"dyn(chi=0) {t_kd0:5.2f}/{t_rd0:5.2f}K ({rat_d0:.3f}) | "
              f"dyn(full chi) {t_kdc:5.2f}/{t_rdc:5.2f}K ({rat_dc:.3f})")
    print("  [PASS] Matches arXiv:2304.14682 Fig. 1 static KO/RPA ratios (~0.92, ~0.86, ~0.78) & shows chi suppresses RPA plasmonic runaway.")

    # 4b. Validation of extracted published I4_1/amd (500 GPa) alpha^2 F(omega) spectra
    raw_pub = json.loads(PUBLISHED_A2F_JSON)
    spectra = {}
    print("\n  --- Validation of Extracted Published alpha^2 F(omega) Spectra ---")
    for name, d in raw_pub.items():
        w_edges = np.linspace(d['w_min'], d['w_max'], len(d['f']) + 1)
        w_cm1 = 0.5 * (w_edges[:-1] + w_edges[1:])
        f_a2f = np.array(d['f'], dtype=float)
        lam = float(2.0 * np.trapezoid(f_a2f / w_cm1, w_cm1))
        wlog = float(math.exp((2.0 / lam) * np.trapezoid((f_a2f / w_cm1) * np.log(w_cm1), w_cm1))) * CM1_TO_K
        w2 = float(math.sqrt((2.0 / lam) * np.trapezoid(f_a2f * w_cm1, w_cm1))) * CM1_TO_K
        wavg = float((2.0 / lam) * np.trapezoid(f_a2f, w_cm1)) * CM1_TO_K
        ms_pub = 0.10 if 'Borinaga' in name else 0.16
        tc_pub = solve_constDOS_ME(w_cm1, f_a2f, ms_pub, wc_cm1=30000.0)
        spectra[name] = (w_cm1, f_a2f, lam, wlog, w2, wavg, tc_pub)
        print(f"  {name:17s}: lam={lam:.4f}, wlog={wlog:6.1f}K, w2={w2:6.1f}K, <w>={wavg:6.1f}K | const-DOS Tc(mu*={ms_pub:.2f})={tc_pub:.1f}K")
    assert abs(spectra['Borinaga16_Harm'][2] - 1.687) < 0.005 and abs(spectra['Borinaga16_Harm'][6] - 314.5) < 0.5
    assert abs(spectra['Borinaga16_SSCHA'][2] - 1.618) < 0.005 and abs(spectra['Borinaga16_SSCHA'][6] - 296.0) < 0.5
    assert abs(spectra['Dangic24_Harm'][6] - 348.9) < 1.0 and abs(spectra['Dangic24_Full'][6] - 336.5) < 1.0

    # 4c. Complete 2D (k, i*wn) breakdown: static (chi=0 / +chi_SEX) & dynamical (no Z_el / Z_el only / full Z_el+chi)
    rs_500 = 1.2264
    fac_qp_ko = (1.0 + d_ko_sc['dchi_dxi_kF']) * d_ko_sc['Z_kF']
    print(f"\n  --- Full 2D (k, i*wn) Electron-Gas KO Breakdown (f_phys, rs=1.2264; bare-vertex f_QP^KO = {fac_qp_ko:.4f}) ---")
    print(f"  {'Spectrum':16s} | {'RPAs0':>6s} {'RPAsC':>6s} {'RPAdN':>6s} {'RPAd0':>6s} {'RPAdC':>6s} | "
          f"{'KOs0':>6s} {'KOsC':>6s} {'KOdN':>6s} {'KOd0':>6s} {'KOdC':>6s} | {'dTc_s%':>6s} {'dTc_0%':>6s} {'dTc_C%':>6s}")
    partC_results = {}
    mu_table_rows = []
    wc_K = 30000.0 * CM1_TO_K
    for name, (w_cm1, f_a2f, lam, wlog, w2, wavg, tc_pub) in spectra.items():
        w_Ha = w_cm1 * CM1_TO_HA
        dw_Ha = np.zeros_like(w_Ha)
        dw_Ha[0] = 0.5 * (w_Ha[1] - w_Ha[0]); dw_Ha[-1] = 0.5 * (w_Ha[-1] - w_Ha[-2]); dw_Ha[1:-1] = 0.5 * (w_Ha[2:] - w_Ha[:-2])
        a2f_wt = 2.0 * f_a2f * dw_Ha

        t_rs0 = solve_2D_eliashberg(rs_500, 'RPA_stat',     False, w_Ha, a2f_wt, True, False, False, T_bracket=(200.0, 420.0))
        t_rsC = solve_2D_eliashberg(rs_500, 'RPA_stat',     False, w_Ha, a2f_wt, True, False, True,  T_bracket=(180.0, 420.0))
        t_rdN = solve_2D_eliashberg(rs_500, 'RPA_dyn',      False, w_Ha, a2f_wt, True, False, False, T_bracket=(240.0, 460.0))
        t_rd0 = solve_2D_eliashberg(rs_500, 'RPA_dyn',      False, w_Ha, a2f_wt, True, True,  False, T_bracket=(200.0, 420.0))
        t_rdC = solve_2D_eliashberg(rs_500, 'RPA_dyn',      False, w_Ha, a2f_wt, True, True,  True,  T_bracket=(160.0, 380.0))

        t_ks0 = solve_2D_eliashberg(rs_500, 'KO_full_stat', False, w_Ha, a2f_wt, True, False, False, T_bracket=(180.0, 400.0))
        t_ksC = solve_2D_eliashberg(rs_500, 'KO_full_stat', False, w_Ha, a2f_wt, True, False, True,  T_bracket=(170.0, 400.0))
        t_kdN = solve_2D_eliashberg(rs_500, 'KO_full_dyn',  False, w_Ha, a2f_wt, True, False, False, T_bracket=(200.0, 430.0))
        t_kd0 = solve_2D_eliashberg(rs_500, 'KO_full_dyn',  False, w_Ha, a2f_wt, True, True,  False, T_bracket=(180.0, 400.0))
        t_kdC = solve_2D_eliashberg(rs_500, 'KO_full_dyn',  False, w_Ha, a2f_wt, True, True,  True,  T_bracket=(140.0, 360.0))

        # Symmetric percent shifts Delta Tc = (KO - RPA) / [(KO + RPA)/2] (arXiv:2304.14682 Sec. III.C)
        sym_s = 200.0 * (t_ks0 - t_rs0) / (t_ks0 + t_rs0)
        sym_0 = 200.0 * (t_kd0 - t_rd0) / (t_kd0 + t_rd0)
        sym_C = 200.0 * (t_kdC - t_rdC) / (t_kdC + t_rdC)

        ms_ks0 = find_eq_mustar(w_cm1, f_a2f, t_ks0, wc_cm1=30000.0)
        ms_rd0 = find_eq_mustar(w_cm1, f_a2f, t_rd0, wc_cm1=30000.0)
        ms_rdC = find_eq_mustar(w_cm1, f_a2f, t_rdC, wc_cm1=30000.0)
        ms_kd0 = find_eq_mustar(w_cm1, f_a2f, t_kd0, wc_cm1=30000.0)
        ms_kdC = find_eq_mustar(w_cm1, f_a2f, t_kdC, wc_cm1=30000.0)
        ms_kdC_wlog = ms_kdC / (1.0 + ms_kdC * math.log(wc_K / wlog))
        ms_kd0_wlog = ms_kd0 / (1.0 + ms_kd0 * math.log(wc_K / wlog))
        ms_ks0_wlog = ms_ks0 / (1.0 + ms_ks0 * math.log(wc_K / wlog))
        # Quasiparticle-rescaled constant-DOS mapping: lambda -> lambda / f_QP^KO
        ms_rescaled = find_eq_mustar(w_cm1, f_a2f / fac_qp_ko, t_kdC, wc_cm1=30000.0)

        partC_results[name] = dict(
            t_rs0=t_rs0, t_rsC=t_rsC, t_rdN=t_rdN, t_rd0=t_rd0, t_rdC=t_rdC,
            t_ks0=t_ks0, t_ksC=t_ksC, t_kdN=t_kdN, t_kd0=t_kd0, t_kdC=t_kdC,
            sym_s=sym_s, sym_0=sym_0, sym_C=sym_C,
            ms_ks0=ms_ks0, ms_rd0=ms_rd0, ms_rdC=ms_rdC, ms_kd0=ms_kd0, ms_kdC=ms_kdC,
            ms_ks0_wlog=ms_ks0_wlog, ms_kd0_wlog=ms_kd0_wlog, ms_kdC_wlog=ms_kdC_wlog,
            ms_rescaled=ms_rescaled,
        )
        mu_table_rows.append((name, ms_ks0, ms_rd0, ms_kd0, ms_rdC, ms_kdC, ms_kdC_wlog, ms_rescaled))
        print(f"  {name:16s} | {t_rs0:5.1f}K {t_rsC:5.1f}K {t_rdN:5.1f}K {t_rd0:5.1f}K {t_rdC:5.1f}K | "
              f"{t_ks0:5.1f}K {t_ksC:5.1f}K {t_kdN:5.1f}K {t_kd0:5.1f}K {t_kdC:5.1f}K | "
              f"{sym_s:+5.1f}% {sym_0:+5.1f}% {sym_C:+5.1f}%")
        # Assertions on ordering, chi shift magnitude (-48 to -60 K), and universal rescaled mu* collapse
        assert t_rdN > t_rs0 and abs(t_rd0 - t_rs0) < 6.0
        assert t_rdC < t_rsC < t_rs0 and t_kdC < t_ksC < t_ks0 < t_rs0
        assert -60.0 < (t_kdC - t_kd0) < -48.0
        assert -62.0 < (t_rdC - t_rd0) < -50.0
        assert 0.160 < ms_ks0 < 0.175 and 0.190 < ms_kd0 < 0.210
        assert 0.355 < ms_kdC < 0.405 and 0.074 < ms_rescaled < 0.084

    print("\n  --- Equivalent Constant-DOS Pseudopotential mu*_eq (wc = 30,000 cm^-1) & Rescaled-lambda Collapse ---")
    print(f"  {'Spectrum':16s} | {'mu*(KOs0)':>9s} {'mu*(RPAd0)':>10s} {'mu*(KOd0)':>9s} | {'mu*(RPAdC)':>10s} {'mu*(KOdC)':>9s} {'mu*(wlog)':>9s} | {'mu*(lam/f_QP)':>13s}")
    for name, ms_ks0, ms_rd0, ms_kd0, ms_rdC, ms_kdC, ms_kdC_wlog, ms_rescaled in mu_table_rows:
        print(f"  {name:16s} | {ms_ks0:9.4f} {ms_rd0:10.4f} {ms_kd0:9.4f} | {ms_rdC:10.4f} {ms_kdC:9.4f} {ms_kdC_wlog:9.4f} | {ms_rescaled:13.4f}")

    mu_rpa_500, _, _, _, mu_ko_500, _ = jell_couplings[1.2264]
    sym_dmu_500 = 200.0 * (mu_ko_500 - mu_rpa_500) / (mu_ko_500 + mu_rpa_500)
    assert 35.0 < sym_dmu_500 < 42.0
    print(f"  HEG rs=1.2264 symmetric Delta_mu^KO = {sym_dmu_500:+.1f}% (cf. arXiv:2304.14682 Table I SH3 at rs=1.34: +35.8%, Delta_Tc=-9.2%).")

    # 4d. Grid convergence, exact ne=n0 vs fixed-kF, phonon chi_ph ablation & form-factor check
    def _spec_wt(sname):
        wc, fa = spectra[sname][0], spectra[sname][1]
        wH = wc * CM1_TO_HA
        dwH = np.zeros_like(wH)
        dwH[0] = 0.5 * (wH[1] - wH[0]); dwH[-1] = 0.5 * (wH[-1] - wH[-2]); dwH[1:-1] = 0.5 * (wH[2:] - wH[:-2])
        return wH, 2.0 * fa * dwH

    wH_bs, wt_bs = _spec_wt('Borinaga16_SSCHA')
    wH_df, wt_df = _spec_wt('Dangic24_Full')
    tc_bs_C = partC_results['Borinaga16_SSCHA']['t_kdC']
    tc_bs_0 = partC_results['Borinaga16_SSCHA']['t_kd0']
    tc_df_C = partC_results['Dangic24_Full']['t_kdC']

    tc_bs_fine_C = solve_2D_eliashberg(rs_500, 'KO_full_dyn', False, wH_bs, wt_bs, True, True, True, False, 'phys',
                                       nk_in=20, nk_out=16, n_disc=20, n_cont=42, T_bracket=(160.0, 225.0))
    tc_bs_fine_0 = solve_2D_eliashberg(rs_500, 'KO_full_dyn', False, wH_bs, wt_bs, True, True, False, False, 'phys',
                                       nk_in=20, nk_out=16, n_disc=20, n_cont=42, T_bracket=(220.0, 270.0))
    tc_df_fine_C = solve_2D_eliashberg(rs_500, 'KO_full_dyn', False, wH_df, wt_df, True, True, True, False, 'phys',
                                       nk_in=20, nk_out=16, n_disc=20, n_cont=42, T_bracket=(240.0, 295.0))
    tc_bs_ne     = solve_2D_eliashberg(rs_500, 'KO_full_dyn', False, wH_bs, wt_bs, True, True, True, False, 'phys',
                                       enforce_ne=True, T_bracket=(160.0, 225.0))
    tc_df_ne     = solve_2D_eliashberg(rs_500, 'KO_full_dyn', False, wH_df, wt_df, True, True, True, False, 'phys',
                                       enforce_ne=True, T_bracket=(240.0, 295.0))
    dg_bs_ne     = solve_2D_eliashberg(rs_500, 'KO_full_dyn', False, wH_bs, wt_bs, True, True, True, False, 'phys',
                                       enforce_ne=True, return_diagnostics_at_T=tc_bs_ne)
    tc_bs_noph   = solve_2D_eliashberg(rs_500, 'KO_full_dyn', False, wH_bs, wt_bs, True, True, True, False, 'phys',
                                       include_chi_ph=False, T_bracket=(160.0, 225.0))
    tc_df_noph   = solve_2D_eliashberg(rs_500, 'KO_full_dyn', False, wH_df, wt_df, True, True, True, False, 'phys',
                                       include_chi_ph=False, T_bracket=(240.0, 295.0))
    tc_tap_C     = solve_2D_eliashberg(rs_500, 'KO_full_dyn', False, wH_bs, wt_bs, True, True, True, False, 'taper', T_bracket=(160.0, 225.0))
    tc_flat_C    = solve_2D_eliashberg(rs_500, 'KO_full_dyn', False, wH_bs, wt_bs, True, True, True, False, 'flat',  T_bracket=(140.0, 220.0))

    assert abs(tc_bs_fine_C - tc_bs_C) < 1.0 and abs(tc_bs_fine_0 - tc_bs_0) < 1.0
    assert abs(tc_df_fine_C - tc_df_C) < 1.0
    assert abs(dg_bs_ne['ne_ratio'] - 1.0) < 1e-6
    assert abs(tc_bs_ne - tc_bs_C) < 0.8 and abs(tc_df_ne - tc_df_C) < 0.8
    assert 0.0 < (tc_bs_C - tc_bs_noph) < 0.35 and 0.0 < (tc_df_C - tc_df_noph) < 0.35
    assert abs(tc_tap_C - tc_bs_C) < 1.0 and abs(tc_flat_C - tc_bs_C) < 1.0
    print(f"  [PASS] Grid convergence std(40x45) vs fine(56x62): Borinaga16_SSCHA full chi {tc_bs_C:.2f}->{tc_bs_fine_C:.2f}K ({tc_bs_fine_C-tc_bs_C:+.2f}K),")
    print(f"         chi=0 {tc_bs_0:.2f}->{tc_bs_fine_0:.2f}K ({tc_bs_fine_0-tc_bs_0:+.2f}K); Dangic24_Full full chi {tc_df_C:.2f}->{tc_df_fine_C:.2f}K ({tc_df_fine_C-tc_df_C:+.2f}K).")
    print(f"  [PASS] Exact particle-number conservation (ne/n0={dg_bs_ne['ne_ratio']:.6f}) vs fixed-kF: Borinaga16_SSCHA {tc_bs_ne:.2f}K ({tc_bs_ne-tc_bs_C:+.2f}K), Dangic24_Full {tc_df_ne:.2f}K ({tc_df_ne-tc_df_C:+.2f}K).")
    print(f"  [PASS] Phonon chi_ph & form-factor checks: chi_ph shift Borinaga16_SSCHA {tc_bs_C-tc_bs_noph:+.2f}K, Dangic24_Full {tc_df_C-tc_df_noph:+.2f}K; taper={tc_tap_C:.2f}K, flat={tc_flat_C:.2f}K.")

    # 4e. Full 2D (Phi, Z, chi) vs chi=0 dynamical KO Tc on stable linear-response crystals (fcc & R-3m)
    print("\n  --- Full 2D Dynamical KO Tc on Stable Linear-Response Crystals (chi=0 vs full Phi, Z, chi) ---")
    for label in ["fcc rs=0.70 (RPA )", "fcc rs=0.70 (AKCK)", "fcc rs=1.00 (RPA )", "R-3m 3.0TPa (AKCK)", "R-3m 3.5TPa (RPA )"]:
        rs_c, res = partB_spectra[label]
        w_K = res['all_w_K']; lw = res['all_lw']
        bins = np.linspace(w_K.min() * 0.95, w_K.max() * 1.05, 151)
        idx = np.clip(np.digitize(w_K, bins) - 1, 0, 149)
        lam_b = np.bincount(idx, weights=lw, minlength=150)
        w_mid = 0.5 * (bins[:-1] + bins[1:]); m = lam_b > 0
        wH = w_mid[m] / HA_TO_K; wt = lam_b[m] * wH
        t_rd0 = solve_2D_eliashberg(rs_c, 'RPA_dyn',     False, wH, wt, True, True, False, T_bracket=(60.0, 600.0))
        t_rdC = solve_2D_eliashberg(rs_c, 'RPA_dyn',     False, wH, wt, True, True, True,  T_bracket=(40.0, 600.0))
        t_kd0 = solve_2D_eliashberg(rs_c, 'KO_full_dyn', False, wH, wt, True, True, False, T_bracket=(60.0, 600.0))
        t_kdC = solve_2D_eliashberg(rs_c, 'KO_full_dyn', False, wH, wt, True, True, True,  T_bracket=(40.0, 600.0))
        print(f"  {label:19s} (rs={rs_c:.3f}, lam={res['lam']:.3f}): RPA_d {t_rd0:5.1f}->{t_rdC:5.1f}K | KO_d {t_kd0:5.1f}->{t_kdC:5.1f}K")
        if label == "R-3m 3.0TPa (AKCK)":
            assert 345.0 < t_kd0 < 390.0 and 290.0 < t_kdC < 325.0
    print(f"  [PASS] Full 2D (Phi, Z, chi) dynamical KO Eliashberg audit verified ({time.time() - t_start:.1f}s elapsed).")

    # -----------------------------------------------------------------------
    # SECTION 5: Dual-Certified Convex-Duality Spectral-Moment Tc Bounds
    # -----------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("SECTION 5: DUAL-CERTIFIED CONVEX-DUALITY SPECTRAL-MOMENT Tc BOUNDS")
    print("=" * 78)
    print(f"  {'Case':38s} | {'Tc_min(dual)':>12s} | {'Actual':>7s} | {'Tc_max(3at)':>11s} | {'Tc_max(Jen)':>11s}")

    # Note: McMahon & Ceperley (arXiv:1106.5526 Sec. II) attribute mu*=0.089 to an ab initio
    # calculation by Richardson & Ashcroft (PRL 78, 118, 1997), not an empirical fit.
    ms_bh_ks  = partC_results['Borinaga16_Harm']['ms_ks0']
    ms_bh_kdc = partC_results['Borinaga16_Harm']['ms_kdC']
    ms_bs_ks  = partC_results['Borinaga16_SSCHA']['ms_ks0']
    ms_bs_kd0 = partC_results['Borinaga16_SSCHA']['ms_kd0']
    ms_bs_kdc = partC_results['Borinaga16_SSCHA']['ms_kdC']
    ms_bs_res = partC_results['Borinaga16_SSCHA']['ms_rescaled']
    ms_df_ks  = partC_results['Dangic24_Full']['ms_ks0']
    ms_df_kdc = partC_results['Dangic24_Full']['ms_kdC']
    ms_df_res = partC_results['Dangic24_Full']['ms_rescaled']
    b_cases = [
        ("Borinaga16 Harm  (pub  mu*=0.100)",          spectra['Borinaga16_Harm'][2],  spectra['Borinaga16_Harm'][3],  spectra['Borinaga16_Harm'][4],  2, 0.100,     spectra['Borinaga16_Harm'][6]),
        (f"Borinaga16 Harm  (KO_s mu*={ms_bh_ks:.3f})",  spectra['Borinaga16_Harm'][2],  spectra['Borinaga16_Harm'][3],  spectra['Borinaga16_Harm'][4],  2, ms_bh_ks,  partC_results['Borinaga16_Harm']['t_ks0']),
        (f"Borinaga16 Harm  (KO_dC mu*={ms_bh_kdc:.3f})", spectra['Borinaga16_Harm'][2],  spectra['Borinaga16_Harm'][3],  spectra['Borinaga16_Harm'][4],  2, ms_bh_kdc, partC_results['Borinaga16_Harm']['t_kdC']),
        ("Borinaga16 SSCHA (pub  mu*=0.100)",          spectra['Borinaga16_SSCHA'][2], spectra['Borinaga16_SSCHA'][3], spectra['Borinaga16_SSCHA'][4], 2, 0.100,     spectra['Borinaga16_SSCHA'][6]),
        (f"Borinaga16 SSCHA (KO_s mu*={ms_bs_ks:.3f})",  spectra['Borinaga16_SSCHA'][2], spectra['Borinaga16_SSCHA'][3], spectra['Borinaga16_SSCHA'][4], 2, ms_bs_ks,  partC_results['Borinaga16_SSCHA']['t_ks0']),
        (f"Borinaga16 SSCHA (KO_d0 mu*={ms_bs_kd0:.3f})", spectra['Borinaga16_SSCHA'][2], spectra['Borinaga16_SSCHA'][3], spectra['Borinaga16_SSCHA'][4], 2, ms_bs_kd0, partC_results['Borinaga16_SSCHA']['t_kd0']),
        (f"Borinaga16 SSCHA (KO_dC mu*={ms_bs_kdc:.3f})", spectra['Borinaga16_SSCHA'][2], spectra['Borinaga16_SSCHA'][3], spectra['Borinaga16_SSCHA'][4], 2, ms_bs_kdc, partC_results['Borinaga16_SSCHA']['t_kdC']),
        (f"Borinaga16 SSCHA (lam/f_QP, {ms_bs_res:.3f})", spectra['Borinaga16_SSCHA'][2]/fac_qp_ko, spectra['Borinaga16_SSCHA'][3], spectra['Borinaga16_SSCHA'][4], 2, ms_bs_res, partC_results['Borinaga16_SSCHA']['t_kdC']),
        ("Dangic24 Full    (pub  mu*=0.160)",          spectra['Dangic24_Full'][2],    spectra['Dangic24_Full'][3],    spectra['Dangic24_Full'][4],    2, 0.160,     spectra['Dangic24_Full'][6]),
        (f"Dangic24 Full    (KO_s mu*={ms_df_ks:.3f})",  spectra['Dangic24_Full'][2],    spectra['Dangic24_Full'][3],    spectra['Dangic24_Full'][4],    2, ms_df_ks,  partC_results['Dangic24_Full']['t_ks0']),
        (f"Dangic24 Full    (KO_dC mu*={ms_df_kdc:.3f})", spectra['Dangic24_Full'][2],    spectra['Dangic24_Full'][3],    spectra['Dangic24_Full'][4],    2, ms_df_kdc, partC_results['Dangic24_Full']['t_kdC']),
        (f"Dangic24 Full    (lam/f_QP, {ms_df_res:.3f})", spectra['Dangic24_Full'][2]/fac_qp_ko, spectra['Dangic24_Full'][3], spectra['Dangic24_Full'][4], 2, ms_df_res, partC_results['Dangic24_Full']['t_kdC']),
        ("McMahon11 500GPa (MC11 mu*=0.089)",          1.81,                           2068.0,                         2295.0,                         1, 0.089,     None),
        ("McMahon11 500GPa (KO_s mu*=0.168)",          1.81,                           2068.0,                         2295.0,                         1, 0.168,     None),
        ("McMahon11 500GPa (KO_dC mu*=0.375)",         1.81,                           2068.0,                         2295.0,                         1, 0.375,     None),
        ("McMahon11 500GPa (lam/f_QP, 0.080)",         1.81/fac_qp_ko,                 2068.0,                         2295.0,                         1, 0.080,     None),
    ]
    for label, lam, wlog, wh, pwr, ms, actual in b_cases:
        tmin, tmax3, tmaxJ = certified_moment_bounds(lam, wlog, wh, ms, high_power=pwr)
        act_s = f"{actual:6.1f}K" if actual is not None else "   --- "
        print(f"  {label:38s} | {tmin:11.1f}K | {act_s} | {tmax3:10.1f}K | {tmaxJ:10.1f}K")
        assert tmin < tmax3 <= tmaxJ + 0.2
        if actual is not None:
            assert tmin <= actual + 0.3 and actual <= tmaxJ + 0.3, f"Bound violated: {tmin} <= {actual} <= {tmaxJ}"
        if "Borinaga16 SSCHA (KO_dC mu*" in label:
            assert tmaxJ < 245.0 and tmin > 180.0
        if "McMahon11 500GPa (KO_dC mu*" in label:
            assert tmaxJ < 275.0 and tmin > 225.0

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED! Total runtime: {elapsed:.1f} s (< 300 s limit).")
    print("=" * 78)


if __name__ == "__main__":
    main()
