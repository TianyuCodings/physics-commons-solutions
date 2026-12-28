#!/usr/bin/env python3
"""
Independent self-contained verification script for PC-001492:
"Experimental tests of thermal higgsino and wino dark matter"

Dependencies: Python 3 stdlib + numpy + scipy ONLY. Zero network or external file I/O.
Reproduces and asserts every numerical claim in SOLUTION.md across 4 modules:
  1. Forensic audit of H.E.S.S. 2026 (arXiv:2608.07234, PRL 137, 091002):
     - ~3.1x cumulative J-factor / Table II normalization mismatch across cNFW, FIRE-2, Auriga
     - Factor-of-2 theory convention mismatch on Higgsino (<sv>_{gamma+X} vs <sv>_line)
     - Robustness across 3 pointing-weight models & 0.05 deg / 0.025 deg angular grids
     - All 12 individual FIRE-2 halos (McKeown+ 2022 / Rodd-Safdi-Xu 2024)
  2. Choquet ball-representation theorem for H.E.S.S. ON-OFF, exact 1/R core collapse,
     critical wino core radii r_c^crit, and Gaia DR3 best-fit halo (Ou et al. 2024).
  3. KKT-certified strictly convex non-parametric variational exclusion bounds for the
     2.86 TeV thermal wino (Fermi-LAT 2025, H.E.S.S. 2026 ON-OFF alone, Joint H.E.S.S.+Fermi,
     Gaia DR3 Hankel subtraction, Portail 2017 exact bulge box, Hooper conservative bound,
     oblateness q in [0.5, 1.0], and non-monotonic Cauchy-Schwarz KKT check).
  4. First-principles coupled-channel LO & NLO Riccati Sommerfeld solver (2-ch wino &
     3-ch higgsino with Beneke-Szafron-Urban 2019 & Urban 2021 NLO EW potentials),
     chargino decay lengths, and inelastic direct-detection / solar-capture kinematics.
"""

import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import interp1d
from scipy.optimize import linprog, minimize, minimize_scalar
from scipy.special import i0, i1, j1, k0, k1

# ==============================================================================
# PHYSICAL CONSTANTS & EMBEDDED PRIMARY-LITERATURE DATA TABLES
# ==============================================================================
KPC_CM = 3.085677581491367e21
MSUN_GEV = 1.115416e57
GEV_CM3_TO_MSUN_KPC3 = (KPC_CM**3) / MSUN_GEV  # 2.633519e7 Msun/kpc^3 per GeV/cm^3
G_KPC = 4.30091727e-6                          # kpc (km/s)^2 / Msun
GEV2_TO_CM3S = 1.16733e-17                     # (hbar c)^2 * c in cm^3/s * GeV^2
HBAR_C_CM = 1.973269804e-14                    # GeV * cm

# On-shell EW parameters (Beneke, Szafron, Urban 1909.04584; Urban 2108.07285)
ALPHA_EM = 1.0 / 128.943
MW = 80.385
MZ = 91.1876
CW = MW / MZ
SW2 = 1.0 - CW**2
ALPHA2 = ALPHA_EM / SW2
ALPHA1 = ALPHA_EM / CW**2
GAMMA_E = 0.5772156649015329

# H.E.S.S. 2022 (arXiv:2207.10471 Table II) observed ON/OFF counts in 25 ROIs (0.5..3.0 deg)
HESS_N_ON = np.array([
    326, 1830, 3029, 4736, 6793, 9144, 12036, 15201, 16830, 19530, 23549, 25585,
    27571, 29875, 32328, 35094, 37292, 39957, 42540, 42460, 42282, 42317, 42653, 43188, 42879
], dtype=float)
HESS_N_OFF = np.array([
    298, 1674, 3087, 4665, 6699, 9164, 11899, 15177, 17242, 19721, 23270, 25568,
    27673, 29945, 32518, 34774, 37502, 40159, 42775, 42939, 42415, 42509, 42896, 43011, 43373
], dtype=float)
HESS_N_TOT = HESS_N_ON + HESS_N_OFF

# Three H.E.S.S. IGS pointing-weight models (l_deg, b_deg, weight):
# Model A: Rodd, Safdi, Xu (arXiv:2405.13104 Table I) fitted 17-pointing exposure weights
PTS_MODEL_A = [
    (-0.6, 0.8, 70.8), (0.6, 0.8, 5.2), (-1.8, 2.0, 96.2), (1.8, 2.0, 118.2),
    (-0.6, 3.2, 76.9), (0.6, 3.2, 116.4),
    (0.0, -0.6, 11.3), (0.0, -0.8, 42.8), (-0.4, -0.8, 25.7),
]
# Model B: Uniform 14 IGS pointings from H.E.S.S. 2022 (arXiv:2207.10471 Table I, b=0.8,2.0,3.2)
PTS_MODEL_B = [(l, 0.8, 1.0) for l in [-3.0, -1.8, -0.6, 0.6, 1.8, 3.0]] + \
              [(l, b, 1.0) for l in [-1.8, -0.6, 0.6, 1.8] for b in [2.0, 3.2]]
# Model C: Uniform 14 IGS pointings with 2608.07234 Supplement text (b=0.8,1.6,3.2)
PTS_MODEL_C = [(l, 0.8, 1.0) for l in [-3.0, -1.8, -0.6, 0.6, 1.8, 3.0]] + \
              [(l, b, 1.0) for l in [-1.8, -0.6, 0.6, 1.8] for b in [1.6, 3.2]]

# H.E.S.S. 2026 Fig. 1 vector-extracted observed 95% CL upper limits & theory curves [cm^3 s^-1]
HESS26_FIG1 = {
    "Ein8.178": {1.00: 2.2567e-28, 1.08: 2.2872e-28, 1.10: 2.3693e-28, 2.86: 6.5652e-28, 2.90: 6.6048e-28, 10.0: 2.4999e-27},
    "Ein8.5":   {1.00: 2.0407e-28, 1.08: 2.0694e-28, 2.86: 5.9370e-28, 2.90: 5.9779e-28},
    "NFW":      {1.00: 2.5811e-28, 1.08: 2.6153e-28, 2.86: 7.4919e-28, 2.90: 7.5436e-28},
    "cNFW":     {1.00: 1.1949e-27, 1.08: 1.2240e-27, 2.86: 3.7942e-27, 2.90: 3.8108e-27},
    "FIRE-2":   {1.00: 1.5314e-28, 1.08: 1.5673e-28, 2.86: 4.6265e-28, 2.90: 4.6417e-28},
    "Auriga":   {1.00: 7.3164e-29, 1.08: 7.4876e-29, 2.86: 2.1926e-28, 2.90: 2.2046e-28},
    "Wino_th":     {2.86: 3.7868e-26, 2.90: 3.2267e-26},
    "Higgsino_th": {1.00: 1.9124e-28, 1.08: 1.9009e-28, 1.10: 1.8987e-28, 2.00: 2.1181e-28, 5.00: 9.3849e-28, 7.288: 1.158e-25, 10.0: 8.2803e-28},
}
# Beneke, Hasner, Urban, Vollmann (arXiv:1912.02034 Fig. 2, NLL' semi-inclusive <sv>_{gamma+X}(E_res=m_W), LO pot.)
BENEKE20_HIGGSINO_SEMI = {1.00: 2.2260e-28, 1.08: 2.1813e-28, 2.00: 2.2795e-28, 5.00: 1.1969e-27, 6.903: 1.262e-25, 10.0: 5.4632e-28}

# Exact primary-literature tables (extracted verbatim from arXiv LaTeX/vector PDFs)
HESS26_TAB2 = 1e20 * np.array([[9.4, 8.5, 4.2, 2.9, 8.5, 15.2], [9.9, 8.9, 4.3, 3.5, 10.2, 18.1], [10.0, 9.0, 4.3, 4.1, 11.6, 20.6], [10.2, 9.3, 4.2, 4.7, 13.3, 23.4], [10.3, 9.4, 4.2, 5.1, 14.4, 25.4], [10.3, 9.4, 4.2, 5.7, 15.6, 27.6], [10.4, 9.4, 4.2, 6.2, 16.8, 29.8], [10.4, 9.4, 4.1, 6.7, 17.9, 31.7], [10.4, 9.4, 4.2, 7.3, 18.9, 33.3], [10.5, 9.6, 4.1, 7.9, 20.1, 35.2], [10.3, 9.3, 4.1, 8.3, 20.4, 35.4], [10.2, 9.4, 4.0, 8.9, 21.4, 35.9], [10.2, 9.3, 4.0, 9.4, 21.9, 35.2], [10.2, 9.3, 3.9, 9.9, 22.7, 35.2], [10.0, 9.2, 3.9, 10.4, 23.1, 34.7], [10.0, 9.2, 3.9, 10.9, 23.7, 34.9], [9.8, 9.0, 3.9, 11.4, 23.9, 34.6], [9.8, 8.9, 3.9, 11.9, 24.4, 34.9], [9.7, 8.9, 3.9, 12.4, 24.6, 34.9], [9.6, 8.8, 3.9, 12.9, 24.9, 34.9], [9.6, 8.8, 3.9, 13.4, 25.3, 35.2], [9.5, 8.7, 3.8, 13.9, 25.5, 35.3], [9.3, 8.5, 3.8, 14.3, 25.5, 35.2], [9.3, 8.5, 3.8, 14.9, 25.9, 35.6], [9.1, 8.4, 3.7, 15.2, 25.7, 35.2]])

JCUM_TH = np.array([0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 9.95])
HESS26_JCUM = {
    'Ein8.178': np.array([1.1215e+21, 1.4041e+21, 1.697e+21, 1.9968e+21, 2.2954e+21, 2.6003e+21, 2.9078e+21, 3.212e+21, 3.5163e+21, 3.8216e+21, 4.1259e+21, 4.4279e+21, 4.7304e+21, 5.0315e+21, 5.3266e+21, 5.6191e+21, 5.9126e+21, 6.2059e+21, 6.4903e+21, 6.774e+21, 7.0606e+21, 7.3362e+21, 7.6136e+21, 7.8878e+21, 8.158e+21, 8.4279e+21, 9.7312e+21, 1.0968e+22, 1.2141e+22, 1.325e+22, 1.4309e+22, 1.5312e+22, 1.626e+22, 1.7165e+22, 1.8026e+22, 1.8846e+22, 1.9629e+22, 2.0381e+22, 2.1082e+22, 2.1701e+22]),
    'Ein8.5': np.array([1.2516e+21, 1.5649e+21, 1.889e+21, 2.2204e+21, 2.5501e+21, 2.8864e+21, 3.2251e+21, 3.5598e+21, 3.8944e+21, 4.2298e+21, 4.5638e+21, 4.8951e+21, 5.2267e+21, 5.5565e+21, 5.8796e+21, 6.1995e+21, 6.5203e+21, 6.8408e+21, 7.1514e+21, 7.461e+21, 7.7737e+21, 8.0741e+21, 8.3765e+21, 8.6752e+21, 8.9694e+21, 9.2631e+21, 1.068e+22, 1.2021e+22, 1.3292e+22, 1.449e+22, 1.5634e+22, 1.6716e+22, 1.7737e+22, 1.8709e+22, 1.9634e+22, 2.0516e+22, 2.1358e+22, 2.2153e+22, 2.2905e+22, 2.3571e+22]),
    'FIRE-2': np.array([7.1433e+20, 1.0113e+21, 1.3533e+21, 1.7447e+21, 2.1829e+21, 2.6577e+21, 3.1737e+21, 3.728e+21, 4.3178e+21, 4.9317e+21, 5.5733e+21, 6.2432e+21, 6.9358e+21, 7.6489e+21, 8.3802e+21, 9.126e+21, 9.891e+21, 1.067e+22, 1.1452e+22, 1.2245e+22, 1.3046e+22, 1.3862e+22, 1.468e+22, 1.5498e+22, 1.6325e+22, 1.7158e+22, 2.1328e+22, 2.5486e+22, 2.9583e+22, 3.3593e+22, 3.7517e+22, 4.1268e+22, 4.4895e+22, 4.8377e+22, 5.1769e+22, 5.5044e+22, 5.8176e+22, 6.1215e+22, 6.4156e+22, 6.6717e+22]),
    'cNFW': np.array([2.8268e+20, 4.119e+20, 5.5805e+20, 7.24e+20, 9.1398e+20, 1.1241e+21, 1.3557e+21, 1.6055e+21, 1.8789e+21, 2.1716e+21, 2.4848e+21, 2.8165e+21, 3.1739e+21, 3.5584e+21, 3.9442e+21, 4.3631e+21, 4.8093e+21, 5.2679e+21, 5.7259e+21, 6.2095e+21, 6.7197e+21, 7.245e+21, 7.7915e+21, 8.3507e+21, 8.9345e+21, 9.5232e+21, 1.2752e+22, 1.6284e+22, 2.0166e+22, 2.3957e+22, 2.7908e+22, 3.1647e+22, 3.4855e+22, 3.689e+22, 3.6569e+22, 3.6485e+22, 3.6217e+22, 3.6202e+22, 3.6202e+22, 3.6202e+22]),
    'NFW': np.array([1.1074e+21, 1.3128e+21, 1.513e+21, 1.7077e+21, 1.9061e+21, 2.0871e+21, 2.28e+21, 2.461e+21, 2.6492e+21, 2.825e+21, 3.0077e+21, 3.1896e+21, 3.3658e+21, 3.5207e+21, 3.6827e+21, 3.8477e+21, 4.0195e+21, 4.181e+21, 4.3475e+21, 4.4985e+21, 4.6533e+21, 4.8026e+21, 4.9553e+21, 5.1067e+21, 5.2593e+21, 5.4061e+21, 6.1098e+21, 6.7922e+21, 7.4315e+21, 8.0607e+21, 8.6438e+21, 9.2228e+21, 9.7691e+21, 1.0305e+22, 1.0836e+22, 1.1325e+22, 1.1826e+22, 1.232e+22, 1.2807e+22, 1.3237e+22]),
    'Auriga': np.array([1.3114e+21, 1.8411e+21, 2.4479e+21, 3.1405e+21, 3.9145e+21, 4.7542e+21, 5.6684e+21, 6.6522e+21, 7.7019e+21, 8.787e+21, 9.9144e+21, 1.1081e+22, 1.2243e+22, 1.3388e+22, 1.4526e+22, 1.5645e+22, 1.6769e+22, 1.7895e+22, 1.9023e+22, 2.0151e+22, 2.1279e+22, 2.2415e+22, 2.3554e+22, 2.4679e+22, 2.5838e+22, 2.6957e+22, 3.2634e+22, 3.8198e+22, 4.3711e+22, 4.9235e+22, 5.4726e+22, 6.0204e+22, 6.5572e+22, 7.09e+22, 7.6175e+22, 8.1344e+22, 8.6455e+22, 9.149e+22, 9.6452e+22, 1.0093e+23]),
}

CNFW_R = np.array([0.06998, 1.0021, 1.5082, 2.1226, 2.8512, 3.7011, 4.6811, 5.8018, 7.0758, 8.5181, 10.146, 11.981, 14.048, 16.377, 19.001, 21.964, 25.316, 29.118, 33.445, 38.387, 44.056, 50.594, 58.176, 67.025, 77.43, 89.766, 100.0, 100.0])
CNFW_RHO = np.array([10.871, 10.836, 5.7331, 3.3386, 2.0751, 1.351, 0.90987, 0.62836, 0.44215, 0.31543, 0.22726, 0.16484, 0.12004, 0.087558, 0.063836, 0.046431, 0.033628, 0.02421, 0.017295, 0.012237, 0.0085604, 0.0059086, 0.0040155, 0.0026807, 0.0017534, 0.0011204, 0.00080131, 0.00080131])

FIRE2_TH = np.array([0.5, 0.6, 0.75, 0.9, 1.0, 1.2, 1.5, 1.8, 2.1, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0])
FIRE2_DJDO = {
    'Juliet': np.array([5.4819e+24, 5.4717e+24, 5.4362e+24, 5.3764e+24, 5.3323e+24, 5.2198e+24, 5.0467e+24, 4.8665e+24, 4.6568e+24, 4.3618e+24, 3.9355e+24, 3.4618e+24, 2.9707e+24, 2.511e+24, 2.1152e+24, 1.7697e+24, 1.4915e+24, 1.2662e+24, 1.0793e+24, 9.2367e+23, 7.9482e+23, 6.8623e+23, 5.9589e+23, 5.224e+23, 4.6211e+23]),
    'Louise': np.array([1.5116e+24, 1.4933e+24, 1.4675e+24, 1.4448e+24, 1.4299e+24, 1.3992e+24, 1.3461e+24, 1.293e+24, 1.2481e+24, 1.1908e+24, 1.1065e+24, 1.0237e+24, 9.4599e+23, 8.7016e+23, 7.9633e+23, 7.2794e+23, 6.6542e+23, 6.0918e+23, 5.5895e+23, 5.1152e+23, 4.6812e+23, 4.3095e+23, 3.9673e+23, 3.6462e+23, 3.3623e+23]),
    'Remus': np.array([2.974e+24, 2.8043e+24, 2.5947e+24, 2.4466e+24, 2.3832e+24, 2.3064e+24, 2.2268e+24, 2.1391e+24, 2.0369e+24, 1.8938e+24, 1.7173e+24, 1.5572e+24, 1.4031e+24, 1.2569e+24, 1.1218e+24, 9.9572e+23, 8.8122e+23, 7.8081e+23, 6.9479e+23, 6.2341e+23, 5.6171e+23, 5.0612e+23, 4.5792e+23, 4.161e+23, 3.7858e+23]),
    'Romeo': np.array([6.2125e+24, 5.9384e+24, 5.6068e+24, 5.3763e+24, 5.278e+24, 5.1487e+24, 4.9794e+24, 4.8024e+24, 4.5848e+24, 4.2339e+24, 3.7617e+24, 3.3018e+24, 2.8447e+24, 2.407e+24, 2.0317e+24, 1.7253e+24, 1.4744e+24, 1.2644e+24, 1.0847e+24, 9.4053e+23, 8.2162e+23, 7.2048e+23, 6.3708e+23, 5.6684e+23, 5.0692e+23]),
    'Romulus': np.array([1.2084e+25, 1.1881e+25, 1.1603e+25, 1.1375e+25, 1.1241e+25, 1.0956e+25, 1.0324e+25, 9.4498e+24, 8.4741e+24, 7.1832e+24, 5.7084e+24, 4.5156e+24, 3.5984e+24, 2.8826e+24, 2.3291e+24, 1.9071e+24, 1.5701e+24, 1.3093e+24, 1.1029e+24, 9.3698e+23, 8.0252e+23, 6.9434e+23, 6.0416e+23, 5.2921e+23, 4.6758e+23]),
    'Thelma': np.array([5.0014e+23, 4.7339e+23, 4.4306e+23, 4.2474e+23, 4.1895e+23, 4.1475e+23, 4.1059e+23, 4.036e+23, 3.9347e+23, 3.7973e+23, 3.6323e+23, 3.47e+23, 3.3085e+23, 3.1447e+23, 2.9704e+23, 2.8059e+23, 2.6614e+23, 2.5246e+23, 2.3909e+23, 2.2643e+23, 2.1444e+23, 2.0297e+23, 1.9188e+23, 1.8128e+23, 1.7166e+23]),
    'm12b': np.array([1.1398e+24, 1.1426e+24, 1.1476e+24, 1.154e+24, 1.1557e+24, 1.1496e+24, 1.1318e+24, 1.1128e+24, 1.0937e+24, 1.0664e+24, 1.0325e+24, 9.9034e+23, 9.4268e+23, 8.8811e+23, 8.3405e+23, 7.886e+23, 7.3312e+23, 6.7646e+23, 6.2304e+23, 5.6998e+23, 5.2257e+23, 4.7953e+23, 4.3938e+23, 4.017e+23, 3.6726e+23]),
    'm12c': np.array([1.3784e+24, 1.3286e+24, 1.2698e+24, 1.2313e+24, 1.2169e+24, 1.2012e+24, 1.1786e+24, 1.1463e+24, 1.1128e+24, 1.0628e+24, 9.8443e+23, 9.0846e+23, 8.3947e+23, 7.6915e+23, 7.0472e+23, 6.4568e+23, 5.9327e+23, 5.451e+23, 5.0058e+23, 4.5952e+23, 4.2367e+23, 3.9263e+23, 3.643e+23, 3.3769e+23, 3.1179e+23]),
    'm12f': np.array([9.4555e+23, 9.5222e+23, 9.6107e+23, 9.6505e+23, 9.6439e+23, 9.5701e+23, 9.412e+23, 9.2687e+23, 9.1515e+23, 8.9147e+23, 8.5138e+23, 8.1435e+23, 7.7971e+23, 7.3274e+23, 6.868e+23, 6.4564e+23, 6.0139e+23, 5.5307e+23, 5.1167e+23, 4.751e+23, 4.3795e+23, 4.0282e+23, 3.7029e+23, 3.4007e+23, 3.1231e+23]),
    'm12i': np.array([1.8482e+24, 1.751e+24, 1.6399e+24, 1.5698e+24, 1.5436e+24, 1.5127e+24, 1.4738e+24, 1.4358e+24, 1.3941e+24, 1.315e+24, 1.2117e+24, 1.1177e+24, 1.0313e+24, 9.3737e+23, 8.5509e+23, 7.8177e+23, 7.1006e+23, 6.4546e+23, 5.8817e+23, 5.3597e+23, 4.8841e+23, 4.4506e+23, 4.0749e+23, 3.7309e+23, 3.4159e+23]),
    'm12m': np.array([9.0784e+23, 8.0349e+23, 6.9346e+23, 6.3398e+23, 6.1646e+23, 6.0138e+23, 5.8754e+23, 5.7737e+23, 5.6738e+23, 5.5255e+23, 5.2505e+23, 4.9605e+23, 4.681e+23, 4.422e+23, 4.1715e+23, 3.9179e+23, 3.6582e+23, 3.4426e+23, 3.2326e+23, 3.0126e+23, 2.8092e+23, 2.6342e+23, 2.4718e+23, 2.3165e+23, 2.1692e+23]),
    'm12w': np.array([1.8234e+24, 1.7897e+24, 1.7258e+24, 1.6558e+24, 1.6099e+24, 1.5275e+24, 1.4443e+24, 1.3737e+24, 1.2983e+24, 1.1847e+24, 1.0373e+24, 9.0829e+23, 8.0051e+23, 7.0307e+23, 6.2044e+23, 5.5761e+23, 5.0595e+23, 4.6159e+23, 4.2144e+23, 3.8443e+23, 3.508e+23, 3.2172e+23, 2.9951e+23, 2.7929e+23, 2.5909e+23]),
}

GAIA_DR3_TAB1 = np.array([(6.27, 231.07, 1.28, 1.0), (6.78, 230.93, 0.97, 0.97), (7.28, 232.87, 1.13, 0.79), (7.86, 234.14, 0.63, 0.62), (8.19, 232.83, 0.56, 0.55), (8.71, 231.27, 0.54, 0.66), (9.23, 230.47, 0.44, 0.46), (9.72, 229.16, 0.54, 0.43), (10.24, 229.37, 0.25, 0.5), (10.74, 227.95, 0.53, 0.34), (11.23, 227.09, 0.44, 0.46), (11.73, 227.15, 0.35, 0.45), (12.23, 226.9, 0.39, 0.41), (12.73, 225.61, 0.64, 0.53), (13.22, 224.95, 0.66, 0.69), (13.72, 222.79, 0.68, 0.53), (14.22, 222.13, 1.04, 0.64), (14.73, 220.08, 0.65, 0.89), (15.24, 218.25, 1.14, 0.79), (15.72, 221.16, 1.06, 1.24), (16.24, 218.3, 2.17, 1.88), (16.77, 217.07, 1.39, 1.35), (17.21, 219.56, 1.8, 1.69), (17.77, 215.49, 1.98, 2.08), (18.23, 214.62, 2.24, 1.59), (18.73, 210.89, 1.42, 1.32), (19.22, 208.48, 2.2, 1.65), (19.71, 205.97, 1.2, 1.55), (20.22, 202.97, 1.55, 2.25), (20.72, 195.16, 2.6, 1.97), (21.22, 200.2, 2.84, 1.45), (21.72, 201.11, 2.72, 3.81), (22.27, 196.79, 4.82, 6.25), (22.71, 218.65, 14.93, 17.54), (23.4, 192.49, 4.25, 4.8), (25.02, 191.48, 6.41, 9.61), (27.31, 172.98, 15.82, 17.07)])

FERMI25_RC = np.linspace(0.0, 8.0, 17)
FERMI25_MU_EXP = np.array([0.1638, 0.17727, 0.21582, 0.26678, 0.33549, 0.42948, 0.56589, 0.74587, 0.96993, 1.24306, 1.56352, 1.96904, 2.40417, 2.9361, 3.54979, 4.30713, 4.84073])
FERMI25_MU_PC  = np.array([0.08961, 0.10617, 0.10714, 0.12153, 0.14574, 0.17173, 0.22214, 0.29278, 0.38074, 0.48796, 0.61375, 0.77293, 0.94374, 1.15254, 1.39345, 1.69074, 1.90019])
FERMI25_MU_RAW = np.array([0.08961, 0.10617, 0.10714, 0.12153, 0.14574, 0.17173, 0.20586, 0.26385, 0.33817, 0.43058, 0.54364, 0.64237, 0.82617, 1.01186, 1.21164, 1.49684, 1.66498])

# ==============================================================================
# HELPER FUNCTIONS: LOS INTEGRATION & H.E.S.S. ON-OFF GEOMETRY
# ==============================================================================
def rho_ein(r, r_sun=8.178, rho0=0.39, rs=20.0, alpha=0.17, rc=0.0):
    rr = np.maximum(r, rc) if rc > 0 else r
    return rho0 * np.exp(-(2.0 / alpha) * ((rr / rs)**alpha - (r_sun / rs)**alpha))

def rho_nfw(r, r_sun=8.178, rho0=0.39, rs=15.5, rc=0.0):
    rr = np.maximum(r, rc) if rc > 0 else r
    return rho0 * (r_sun / rr) * ((1.0 + r_sun / rs) / (1.0 + rr / rs))**2

def rho_ou24(r):
    # Ou et al. 2024 (arXiv:2303.12838) Eq. (7): Gaia DR3 best-fit cored Einasto
    return 0.447 * np.exp(-(r / 3.86)**0.91 + (8.178 / 3.86)**0.91)

def rho_gnfw(r, gamma=1.2, rho0=0.45, R0=8.2, rs=17.2, rcore=0.2):
    rr = np.maximum(r, rcore)
    num = (rr / rs)**(-gamma) * (1.0 + rr / rs)**(gamma - 3.0)
    den = (R0 / rs)**(-gamma) * (1.0 + R0 / rs)**(gamma - 3.0)
    return rho0 * num / den

_CNFW_LOG_INTERP = interp1d(np.log(CNFW_R), np.log(CNFW_RHO), fill_value="extrapolate")
def rho_cnfw_exact(r):
    return np.exp(_CNFW_LOG_INTERP(np.log(np.clip(r, CNFW_R[0], CNFW_R[-1]))))

TH_SPLINE_GRID = np.concatenate([np.linspace(0.05, 3.0, 120), np.linspace(3.1, 12.0, 90)])
def make_dJdO_from_rho(rho_fn, r_sun=8.178):
    u = np.linspace(-6.0, 6.0, 601)
    vals = []
    for th_deg in TH_SPLINE_GRID:
        th = np.deg2rad(th_deg)
        b = r_sun * np.sin(th)
        s0 = r_sun * np.cos(th)
        s = s0 + b * np.sinh(u)
        m = s > 0
        r = np.sqrt(b**2 + (s[m] - s0)**2)
        vals.append(np.trapezoid(rho_fn(r)**2 * b * np.cosh(u[m]), u[m]) * KPC_CM)
    f = interp1d(TH_SPLINE_GRID, np.log(np.maximum(vals, 1e-30)), kind="cubic", fill_value="extrapolate")
    return lambda th_deg: np.exp(f(th_deg))

def integrate_J_annulus(dJdO_fn, th1_deg, th2_deg, n=41):
    th_deg = np.linspace(th1_deg, th2_deg, n)
    th_rad = np.deg2rad(th_deg)
    return np.trapezoid(2.0 * np.pi * np.sin(th_rad) * dJdO_fn(th_deg), th_rad)

def make_dJdO_from_jcum(jc_vals, scale=1.0):
    th_grid = np.linspace(0.5, 9.95, 250)
    jc_grid = 10.0**np.interp(th_grid, JCUM_TH, np.log10(jc_vals * scale))
    dJ_dth = np.gradient(jc_grid, np.deg2rad(th_grid))
    dJdO = np.maximum(dJ_dth / (2.0 * np.pi * np.sin(np.deg2rad(th_grid))), 0.0)
    return interp1d(th_grid, dJdO, bounds_error=False, fill_value=(dJdO[0], dJdO[-1]))

def build_hess_geometry(pts, dgrid=0.05):
    ls = np.arange(-3.05, 3.051, dgrid)
    bs = np.arange(-3.05, 3.051, dgrid)
    LL, BB = np.meshgrid(ls, bs)
    th_on = np.hypot(LL, BB)
    roi_idx = np.floor((th_on - 0.5) / 0.1).astype(int)
    valid_base = (roi_idx >= 0) & (roi_idx < 25)
    is_masked = lambda l, b: (np.abs(b) < 0.3) | (np.hypot(l + 1.28, b + 0.64) < 0.9)
    mask_on = is_masked(LL, BB)

    roi_data = [[] for _ in range(25)]
    for lp, bp, w_exp in pts:
        psi = np.hypot(LL - lp, BB - bp)
        l_off, b_off = 2.0 * lp - LL, 2.0 * bp - BB
        th_off = np.hypot(l_off, b_off)
        ok = valid_base & (~mask_on) & (~is_masked(l_off, b_off)) & (psi <= 2.5) & (th_off > th_on + 1e-6)
        acc = np.exp(-0.5 * (psi[ok] / 1.27)**2)
        w = w_exp * acc * (dgrid * np.pi / 180.0)**2
        r_ok = roi_idx[ok]
        ton_ok, toff_ok = th_on[ok], th_off[ok]
        for j in range(25):
            sel = (r_ok == j)
            if np.any(sel):
                roi_data[j].append((ton_ok[sel], toff_ok[sel], w[sel]))
    out = []
    for j in range(25):
        ton = np.concatenate([x[0] for x in roi_data[j]])
        toff = np.concatenate([x[1] for x in roi_data[j]])
        w = np.concatenate([x[2] for x in roi_data[j]])
        out.append((ton, toff, w, float(w.sum())))
    return out

def hess_score(geom, dJdO_fn, on_only=False):
    ts = 0.0
    for j in range(25):
        ton, toff, w, wsum = geom[j]
        diff = dJdO_fn(ton) if on_only else (dJdO_fn(ton) - dJdO_fn(toff))
        avg_diff = np.sum(w * diff) / wsum
        ts += HESS_N_TOT[j] * avg_diff**2
    return np.sqrt(ts)

# ==============================================================================
# MODULE 1: FORENSIC AUDIT OF H.E.S.S. 2026 (arXiv:2608.07234)
# ==============================================================================
def run_module_1():
    print("=" * 78)
    print("MODULE 1: FORENSIC AUDIT OF H.E.S.S. 2026 (arXiv:2608.07234, PRL 137, 091002)")
    print("=" * 78)

    # 1A. Audit Table II vs Fig. 3 right (jcum) vs exact LOS integration
    dJ_ein8178 = make_dJdO_from_rho(lambda r: rho_ein(r, 8.178, 0.39, 20.0, 0.17), 8.178)
    dJ_ein85   = make_dJdO_from_rho(lambda r: rho_ein(r, 8.5,   0.39, 20.0, 0.17), 8.5)
    dJ_cnfw_ex = make_dJdO_from_rho(rho_cnfw_exact, 8.178)
    dJ_nfw39   = make_dJdO_from_rho(lambda r: rho_nfw(r, 8.0, 0.39, 15.5), 8.0)
    dJ_nfw32   = make_dJdO_from_rho(lambda r: rho_nfw(r, 8.0, 0.32, 15.5), 8.0)

    J_ex_ein8178 = integrate_J_annulus(dJ_ein8178, 0.5, 3.0)
    J_ex_ein85   = integrate_J_annulus(dJ_ein85, 0.5, 3.0)
    J_ex_cnfw    = integrate_J_annulus(dJ_cnfw_ex, 0.5, 3.0)
    J_ex_nfw32   = integrate_J_annulus(dJ_nfw32, 0.5, 3.0)

    # True 12-halo FIRE-2 geometric mean from McKeown+2022 / Rodd-Safdi-Xu 2024
    log_f2 = np.array([np.log10(FIRE2_DJDO[k]) for k in FIRE2_DJDO])
    dJdO_f2_gmean_arr = 10.0**np.mean(log_f2, axis=0)
    dJ_f2_gmean = interp1d(FIRE2_TH, dJdO_f2_gmean_arr, bounds_error=False, fill_value="extrapolate")
    J_f2_05_3  = integrate_J_annulus(dJ_f2_gmean, 0.5, 3.0, n=101)
    J_f2_05_10 = integrate_J_annulus(dJ_f2_gmean, 0.5, 10.0, n=201)

    # Check ROI-by-ROI ratio of Table II / d(jcum) for Ein8.178, cNFW, FIRE-2, Auriga
    col_map = [("Ein8.5", 0), ("Ein8.178", 1), ("cNFW", 3), ("FIRE-2", 4), ("Auriga", 5)]
    print("1A. Table II vs Fig. 3 right (jcum) vs Exact LOS Integration [0.5-3.0 deg]:")
    tab2_over_jcum = {}
    for nm, col in col_map:
        djc_25 = np.diff(HESS26_JCUM[nm][:26])
        rats = HESS26_TAB2[:, col] / djc_25
        tab2_over_jcum[nm] = (float(rats.mean()), float(rats.std()))
        J_t2 = HESS26_TAB2[:, col].sum()
        djc_tot = HESS26_JCUM[nm][25] - HESS26_JCUM[nm][0]
        print(f"  {nm:9s}: TabII={J_t2:.3e} | jcum(0.5-3)={djc_tot:.3e} | ROI mean(TabII/d_jcum)={rats.mean():.4f} +/- {rats.std():.4f} | jcum(9.95)={HESS26_JCUM[nm][-1]:.3e}")

    assert abs(HESS26_TAB2[:, 1].sum() / J_ex_ein8178 - 0.980) < 0.01
    assert abs(HESS26_TAB2[:, 3].sum() / J_ex_cnfw - 2.678) < 0.02
    assert abs(HESS26_TAB2[:, 4].sum() / J_f2_05_3 - 3.871) < 0.02
    assert abs(J_f2_05_10 / HESS26_JCUM["FIRE-2"][-1] - 1.00) < 0.02  # jcum(10 deg) = true full-azimuth!
    assert abs(tab2_over_jcum["Ein8.178"][0] - 3.100) < 0.02
    assert abs(tab2_over_jcum["FIRE-2"][0] - 3.065) < 0.02
    assert abs(tab2_over_jcum["Auriga"][0] - 3.061) < 0.02
    # Check cNFW artificial flattening for theta > 7 deg in jcum
    assert HESS26_JCUM["cNFW"][-1] <= HESS26_JCUM["cNFW"][33]  # J(9.95) <= J(7.0)!

    print(f"  Exact LOS checks: Ein8.178={J_ex_ein8178:.3e} (TabII/Ex={HESS26_TAB2[:,1].sum()/J_ex_ein8178:.4f}), "
          f"cNFW={J_ex_cnfw:.3e} (TabII/Ex={HESS26_TAB2[:,3].sum()/J_ex_cnfw:.4f}), "
          f"NFW(0.32)={J_ex_nfw32:.3e}")
    print(f"  True 12-halo FIRE-2 geom mean: J(0.5-3)={J_f2_05_3:.3e} (TabII/True={HESS26_TAB2[:,4].sum()/J_f2_05_3:.4f}), "
          f"J(0.5-10)={J_f2_05_10:.3e} vs jcum(9.95)={HESS26_JCUM['FIRE-2'][-1]:.3e}")

    # 1B. H.E.S.S. ON-OFF sensitivity ratios across ALL 3 pointing models + fine grid (0.025 deg)
    geom_A  = build_hess_geometry(PTS_MODEL_A, 0.05)
    geom_Af = build_hess_geometry(PTS_MODEL_A, 0.025)
    geom_B  = build_hess_geometry(PTS_MODEL_B, 0.05)
    geom_C  = build_hess_geometry(PTS_MODEL_C, 0.05)

    dJ_jcum_f2_bug = make_dJdO_from_jcum(HESS26_JCUM["FIRE-2"], tab2_over_jcum["FIRE-2"][0])
    dJ_jcum_f2_fix = make_dJdO_from_jcum(HESS26_JCUM["FIRE-2"], 1.0)
    dJ_jcum_au_bug = make_dJdO_from_jcum(HESS26_JCUM["Auriga"], tab2_over_jcum["Auriga"][0])
    dJ_jcum_au_fix = make_dJdO_from_jcum(HESS26_JCUM["Auriga"], 1.0)
    dJ_jcum_cn_bug = make_dJdO_from_jcum(HESS26_JCUM["cNFW"],   tab2_over_jcum["cNFW"][0])
    dJ_ou24        = make_dJdO_from_rho(rho_ou24, 8.178)
    dJ_hussein_g12 = make_dJdO_from_rho(lambda r: rho_gnfw(r, 1.2, 0.45, 8.2, 17.2, 0.2), 8.2)

    sA0, sAf0, sB0, sC0 = (hess_score(g, dJ_ein8178) for g in (geom_A, geom_Af, geom_B, geom_C))
    sON0 = hess_score(geom_A, dJ_ein8178, on_only=True)

    print("\n1B. H.E.S.S. 2026 ON-OFF Limit Ratios vs Baseline Einasto(8.178):")
    print("    (Published Fig. 1: Ein8.5=0.905, NFW=1.144, cNFW=5.77, FIRE-2=0.684, Auriga=0.349)")
    profiles = [
        ("Ein8.5 (exact)",                  dJ_ein85),
        ("NFW (rs=15.5, r0=8.0, rho=0.39)", dJ_nfw39),
        ("NFW (rs=15.5, r0=8.0, rho=0.32)", dJ_nfw32),
        ("cNFW (buggy TabII+flat>7deg)",    dJ_jcum_cn_bug),
        ("FIRE-2 (buggy 3.07x jcum)",       dJ_jcum_f2_bug),
        ("Auriga (buggy 3.06x jcum)",       dJ_jcum_au_bug),
        ("cNFW (CORRECTED r_c=1 kpc)",      dJ_cnfw_ex),
        ("FIRE-2 (un-inflated jcum 1x)",    dJ_jcum_f2_fix),
        ("FIRE-2 (TRUE 12-halo geom mean)", dJ_f2_gmean),
        ("Auriga (un-inflated jcum 1x)",    dJ_jcum_au_fix),
        ("Hussein+25 AC gNFW(g=1.2,0.45)",  dJ_hussein_g12),
        ("Gaia DR3 best-fit (Ou+ 2024)",    dJ_ou24),
    ]
    ratios = {}
    for lbl, fn in profiles:
        rA  = sA0  / hess_score(geom_A,  fn)
        rAf = sAf0 / hess_score(geom_Af, fn)
        rB  = sB0  / hess_score(geom_B,  fn)
        rC  = sC0  / hess_score(geom_C,  fn)
        rON = sON0 / hess_score(geom_A,  fn, on_only=True)
        ratios[lbl] = (rA, rAf, rB, rC, rON)
        print(f"  {lbl:34s} | A(.05)={rA:7.3f} | A(.025)={rAf:7.3f} | B={rB:7.3f} | C={rC:7.3f} | ON={rON:6.3f}")
        assert abs(rA - rAf) / rA < 0.005  # Grid convergence < 0.5%!

    # Key assertions for Module 1B
    assert abs(ratios["Ein8.5 (exact)"][0] - 0.905) < 0.005
    assert abs(ratios["FIRE-2 (buggy 3.07x jcum)"][0] - 0.625) < 0.02
    assert abs(ratios["Auriga (buggy 3.06x jcum)"][0] - 0.333) < 0.02
    assert 22.0 < ratios["cNFW (CORRECTED r_c=1 kpc)"][0] < 24.0
    assert 3.55 < ratios["FIRE-2 (TRUE 12-halo geom mean)"][0] < 3.85
    assert 0.98 < ratios["Auriga (un-inflated jcum 1x)"][0] < 1.06
    assert 250.0 < ratios["Gaia DR3 best-fit (Ou+ 2024)"][0] < 270.0

    # 1C. Individual 12 FIRE-2 halos at 1.08 TeV thermal Higgsino
    # True NLO+NLL' line cross section = 0.5 * DMgammaSpec(1.901e-28) = 0.9505e-28 cm^3/s
    sv_h_true = 0.5 * HESS26_FIG1["Higgsino_th"][1.08]
    ul_h_base = HESS26_FIG1["Ein8.178"][1.08]
    print(f"\n1C. All 12 Individual FIRE-2 Halos at 1.08 TeV Thermal Higgsino "
          f"(true <sv>_line = {sv_h_true:.3e}, 2608.07234 Fig. 1 = {HESS26_FIG1['Higgsino_th'][1.08]:.3e}):")
    n_surv_true, n_surv_pub = 0, 0
    f2_indiv = []
    for nm, arr in FIRE2_DJDO.items():
        fn = interp1d(FIRE2_TH, arr, bounds_error=False, fill_value="extrapolate")
        rA = sA0 / hess_score(geom_A, fn)
        ul = ul_h_base * rA
        if ul > sv_h_true: n_surv_true += 1
        if ul > HESS26_FIG1["Higgsino_th"][1.08]: n_surv_pub += 1
        f2_indiv.append((rA, nm, integrate_J_annulus(fn, 0.5, 3.0), ul))
    for rA, nm, J3, ul in sorted(f2_indiv):
        print(f"  {nm:8s}: J(0.5-3)={J3:.3e} | ratio={rA:6.3f} | UL={ul:.3e} "
              f"({ul/sv_h_true:5.2f}x true line; {ul/HESS26_FIG1['Higgsino_th'][1.08]:5.2f}x pub Fig.1)")
    assert n_surv_true == 11 and n_surv_pub == 11
    print(f"  -> {n_surv_true}/12 FIRE-2 halos survive (only Romulus reaches {min(x[3] for x in f2_indiv):.3e}).")

    # 1D. Combined Higgsino verdict across all 6 halo models of 2608.07234
    print("\n1D. Corrected H.E.S.S. 2026 Limits vs True 1.08 TeV Thermal Higgsino (<sv>_line = 0.950e-28):")
    corr_summary = [
        ("Einasto (8.178)", ul_h_base),
        ("Einasto (8.5)",   HESS26_FIG1["Ein8.5"][1.08]),
        ("NFW (rho=0.39)",  ul_h_base * ratios["NFW (rs=15.5, r0=8.0, rho=0.39)"][0]),
        ("cNFW (exact)",    ul_h_base * ratios["cNFW (CORRECTED r_c=1 kpc)"][0]),
        ("FIRE-2 (12-gmean)", ul_h_base * ratios["FIRE-2 (TRUE 12-halo geom mean)"][0]),
        ("Auriga (1x jcum)", ul_h_base * ratios["Auriga (un-inflated jcum 1x)"][0]),
    ]
    for nm, ul in corr_summary:
        print(f"  {nm:20s}: UL = {ul:.3e} cm^3/s  ({ul/sv_h_true:5.2f}x above true <sv>_line -> SAFE)")
        assert ul > sv_h_true
    return geom_A, geom_B, geom_C, dJ_ein8178, sA0, sB0, sC0, sON0

# ==============================================================================
# MODULE 2: CHOQUET BALL-REPRESENTATION THEOREM & CORED-HALO CRITICAL RADII
# ==============================================================================
def run_module_2(geom_A, geom_B, geom_C, dJ_ein8178, sA0, sB0, sC0, sON0):
    print("\n" + "=" * 78)
    print("MODULE 2: CHOQUET BALL THEOREM, ON-OFF 1/R CORE COLLAPSE & CRITICAL r_c")
    print("=" * 78)

    r_edges = np.array([
        0.0, 0.035, 0.07136, 0.105, 0.14364, 0.20, 0.30, 0.40, 0.50, 0.65, 0.80, 1.00,
        1.20, 1.40, 1.60, 1.85, 2.10, 2.40, 2.80, 3.30, 3.90, 4.60, 5.40, 6.27, 7.20,
        8.178, 8.23, 9.23, 10.24, 12.23, 15.24, 20.0, 27.31, 40.0
    ])
    R_balls = r_edges[1:]
    Phi_H = np.zeros((25, len(R_balls)))
    Phi_H_ON = np.zeros((25, len(R_balls)))
    r_sun = 8.178
    for j in range(25):
        ton, toff, w, wsum = geom_A[j]
        def ball_L(th_deg):
            th = np.deg2rad(th_deg)[:, None]
            b = r_sun * np.sin(th); s0 = r_sun * np.cos(th)
            sq = np.sqrt(np.maximum(R_balls[None, :]**2 - b**2, 0.0))
            return (np.maximum(s0 + sq, 0.0) - np.maximum(s0 - sq, 0.0)) * KPC_CM
        L_on = ball_L(ton); L_off = ball_L(toff)
        Phi_H[j, :] = np.sum(w[:, None] * (L_on - L_off), axis=0) / wsum
        Phi_H_ON[j, :] = np.sum(w[:, None] * L_on, axis=0) / wsum

    assert Phi_H.min() >= -1e-30, f"Negative Choquet ball kernel: {Phi_H.min()}"
    phi_eff = np.sqrt(np.sum(HESS_N_TOT[:, None] * Phi_H**2, axis=0))
    phi_eff_on = np.sqrt(np.sum(HESS_N_TOT[:, None] * Phi_H_ON**2, axis=0))
    print(f"2A. Choquet positivity verified: min(Phi_H) = {Phi_H.min():.3e} >= 0 across 25 x {len(R_balls)} grid.")
    for Rt in [0.5, 1.0, 2.1, 3.9, 8.178]:
        k = int(np.argmin(np.abs(R_balls - Rt)))
        print(f"  R={R_balls[k]:5.2f} kpc: R*Phi_eff(ON-OFF)={R_balls[k]*phi_eff[k]:.4e} | Phi_eff(ON)/R={phi_eff_on[k]/R_balls[k]:.4e}")
    # Verify R*Phi_eff stays within 3% across R in [2.1, 8.178] kpc (1/R scaling theorem!)
    k1 = int(np.argmin(np.abs(R_balls - 2.1))); k2 = int(np.argmin(np.abs(R_balls - 8.178)))
    assert abs((R_balls[k1]*phi_eff[k1]) / (R_balls[k2]*phi_eff[k2]) - 1.0) < 0.03

    print("\n2B. Critical Core Radii r_c^crit for Thermal Wino in H.E.S.S. 2026 ON-OFF:")
    rcs = [0.0, 0.25, 0.50, 0.75, 1.00, 1.10, 1.25, 1.50, 2.00]
    thr_290 = HESS26_FIG1["Wino_th"][2.90] / HESS26_FIG1["Ein8.178"][2.90]  # 48.854
    thr_286 = HESS26_FIG1["Wino_th"][2.86] / HESS26_FIG1["Ein8.178"][2.86]  # 57.680
    for fam, mk in [
        ("Cored Einasto (rho=0.39, rs=20)", lambda c: (lambda r: rho_ein(r, 8.178, 0.39, 20.0, 0.17, c))),
        ("Cored NFW (rho=0.39, rs=21)",     lambda c: (lambda r: rho_nfw(r, 8.178, 0.39, 21.0, c))),
        ("Cored NFW (rho=0.32, rs=21)",     lambda c: (lambda r: rho_nfw(r, 8.178, 0.32, 21.0, c))),
    ]:
        rAs, rBs, rCs, rONs = [], [], [], []
        for c in rcs:
            fn = make_dJdO_from_rho(mk(c), 8.178)
            rAs.append(sA0 / hess_score(geom_A, fn))
            rBs.append(sB0 / hess_score(geom_B, fn))
            rCs.append(sC0 / hess_score(geom_C, fn))
            rONs.append(sON0 / hess_score(geom_A, fn, on_only=True))
        rc290_A = float(np.interp(np.log10(thr_290), np.log10(rAs), rcs))
        rc290_B = float(np.interp(np.log10(thr_290), np.log10(rBs), rcs))
        rc290_C = float(np.interp(np.log10(thr_290), np.log10(rCs), rcs))
        rc286_A = float(np.interp(np.log10(thr_286), np.log10(rAs), rcs))
        print(f"  {fam}:")
        print(f"    rc=1.0 kpc: ratio A={rAs[4]:.2f}, ON-only={rONs[4]:.2f} | rc=2.0 kpc: ratio A={rAs[-1]:.1f}, ON-only={rONs[-1]:.2f}")
        print(f"    r_c^crit(2.90 TeV) = {rc290_A:.3f} kpc [B={rc290_B:.3f}, C={rc290_C:.3f}] | r_c^crit(2.86 TeV) = {rc286_A:.3f} kpc")
        if "Einasto" in fam:
            assert 1.00 < rc290_A < 1.06 and 1.05 < rc286_A < 1.11
            assert abs(rc290_A - rc290_B) < 0.01 and abs(rc290_A - rc290_C) < 0.01

    return r_edges, Phi_H

# ==============================================================================
# MODULE 3: KKT-CERTIFIED CONVEX-VARIATIONAL PROFILE-INDEPENDENT WINO EXCLUSION
# ==============================================================================
def run_module_3(r_edges, Phi_H):
    print("\n" + "=" * 78)
    print("MODULE 3: KKT-CERTIFIED CONVEX-VARIATIONAL BOUNDS (2.86 TeV THERMAL WINO)")
    print("=" * 78)

    # 3A. Exact Gaia DR3 (Ou et al. 2024) Hankel-transform B2 baryonic subtraction
    DISKS = [(3.65e10, 2.35, 0.14), (2.20e5, 3.30, 0.09), (7.00e7, 5.00, 0.10),
             (8.20e9, 18.24, 0.52), (1.30e9, 2.57, 0.08)]
    M_B, R_B = 1.55e10, 0.70
    xg12, wg12 = np.polynomial.legendre.leggauss(12)

    def disk_vc2(R, M0, Rd, zd):
        tot = 0.0
        for m in range(60):
            a, b = m * np.pi / R, (m + 1) * np.pi / R
            k = 0.5 * (b - a) * xg12 + 0.5 * (b + a)
            w = 0.5 * (b - a) * wg12
            tot += np.sum(w * (k * j1(k * R)) / ((1.0 + (k * Rd)**2)**1.5 * (1.0 + k * zd)))
        return G_KPC * M0 * R * tot

    # Verify Freeman thin-disk (zd=0) analytical identity at R=8.19 kpc!
    y_fr = 8.19 / (2.0 * 2.35)
    v2_fr = (G_KPC * 3.65e10 / 2.35) * 2.0 * y_fr**2 * (i0(y_fr) * k0(y_fr) - i1(y_fr) * k1(y_fr))
    v2_hk = disk_vc2(8.19, 3.65e10, 2.35, 0.0)
    assert abs(v2_hk / v2_fr - 1.0) < 1e-4, f"Freeman Hankel check failed: {v2_hk/v2_fr}"

    gaia_R = GAIA_DR3_TAB1[:, 0]; gaia_vc = GAIA_DR3_TAB1[:, 1]
    gaia_stat = np.maximum(GAIA_DR3_TAB1[:, 2], GAIA_DR3_TAB1[:, 3])
    gaia_tot5 = np.hypot(gaia_stat, 0.05 * gaia_vc)
    v2_bary = np.array([G_KPC * M_B * R / (R + R_B)**2 + sum(disk_vc2(R, *d) for d in DISKS) for R in gaia_R])
    M_DM_nom = gaia_R * np.maximum(gaia_vc**2 - v2_bary, 0.0) / G_KPC
    M_DM_c15 = gaia_R * np.maximum((gaia_vc - gaia_tot5)**2 - 1.15 * v2_bary, 0.0) / G_KPC
    print(f"3A. Gaia DR3 Hankel B2 subtraction (Freeman check rel err = {abs(v2_hk/v2_fr-1):.2e}):")
    for idx in [0, 4, 8, 18]:
        print(f"  R={gaia_R[idx]:5.2f} kpc: vc={gaia_vc[idx]:5.1f}, vbary={np.sqrt(v2_bary[idx]):5.1f} -> "
              f"M_DM={M_DM_nom[idx]/1e10:.3f}e10 Msun (cons -5%vc,+15%b: {M_DM_c15[idx]/1e10:.3f}e10)")
    assert abs(M_DM_nom[4] / 1e10 - 4.703) < 0.02

    # 3B. Exact 19-annulus Fermi-LAT 2025 shell kernel & calibration against 17 core_einasto points
    N_SH = len(r_edges) - 1
    r_mid = 0.5 * (r_edges[:-1] + r_edges[1:])
    V_shell = (4.0 / 3.0) * np.pi * (r_edges[1:]**3 - r_edges[:-1]**3)
    U_tri = np.triu(np.ones((N_SH, N_SH)))

    K_F = np.zeros((19, N_SH)); Om_F = np.zeros(19)
    for j in range(19):
        th1, th2 = 1.0 + j, 2.0 + j
        th_d = 0.5 * (th2 - th1) * xg12 + 0.5 * (th2 + th1)
        w_th = np.deg2rad(0.5 * (th2 - th1) * wg12)
        th = np.deg2rad(th_d)
        phi_unm = 2.0 * np.pi - 4.0 * np.arcsin(np.minimum(1.0, 1.0 / th_d))
        dOm = phi_unm * np.sin(th) * w_th
        Om_F[j] = np.sum(dOm)
        b = 8.23 * np.sin(th)[:, None]; s0 = 8.23 * np.cos(th)[:, None]
        sq = np.sqrt(np.maximum(r_edges[None, :]**2 - b**2, 0.0))
        L_ball = np.maximum(s0 + sq, 0.0) - np.maximum(s0 - sq, 0.0)
        K_F[j, :] = np.sum(dOm[:, None] * np.diff(L_ball, axis=1), axis=0) * KPC_CM
    assert np.all(K_F >= -1e-30)

    xg6, wg6 = np.polynomial.legendre.leggauss(6)
    def shell_rho2(rho_fn):
        out = np.zeros(N_SH)
        for m in range(N_SH):
            a, b = r_edges[m], r_edges[m + 1]
            r = 0.5 * (b - a) * xg6 + 0.5 * (b + a); w = 0.5 * (b - a) * wg6
            out[m] = np.sum(w * r**2 * rho_fn(r)**2) / np.sum(w * r**2)
        return out

    J_ein_rc = np.array([K_F @ shell_rho2(lambda r, c=rc: rho_ein(r, 8.23, 0.40, 20.0, 0.17, c)) for rc in FERMI25_RC])
    th_mid_F = np.arange(1.5, 20.5, 1.0)
    res_cal = minimize(
        lambda p: np.max(np.abs(1.0 / np.sqrt(np.sum((np.exp(2*p[0]) / (Om_F * th_mid_F**(-p[1])))[None, :] * J_ein_rc**2, axis=1)) / FERMI25_MU_EXP - 1.0)),
        [-46.0, 0.5], method="Nelder-Mead", options={"xatol": 1e-9, "fatol": 1e-9}
    )
    W_F = np.exp(2.0 * res_cal.x[0]) / (Om_F * th_mid_F**(-res_cal.x[1]))
    mu_pred_rc = 1.0 / np.sqrt(np.sum(W_F[None, :] * J_ein_rc**2, axis=1))
    max_cal_err = float(np.max(np.abs(mu_pred_rc / FERMI25_MU_EXP - 1.0)))
    pc_ratio_cored = float(np.max(FERMI25_MU_PC[2:] / FERMI25_MU_EXP[2:]))  # conservative max for r_c >= 1 kpc (= 0.4964)
    assert max_cal_err < 0.04

    mu_ou24_F = float(1.0 / np.sqrt(np.sum(W_F * (K_F @ shell_rho2(rho_ou24))**2)))
    print(f"\n3B. Fermi-LAT 2025 calibration (17 core_einasto points): p_bg={res_cal.x[1]:.4f}, "
          f"max rel err={100*max_cal_err:.2f}%, max(PC/exp, rc>=1)={pc_ratio_cored:.4f}")
    print(f"    Gaia DR3 best-fit halo (Ou+ 2024) in Fermi-LAT 2025: mu_exp={mu_ou24_F:.4f}, mu_PC~{mu_ou24_F*pc_ratio_cored:.4f} (< 1 EXCLUDED)")
    assert mu_ou24_F < 0.75

    # 3C. Exact Portail et al. (2017) bulge box [-2.2,2.2]x[-1.4,1.4]x[-1.2,1.2] kpc
    nx, ny, nz = 110, 70, 60
    dx, dy, dz = 2.2 / nx, 1.4 / ny, 1.2 / nz
    xs = (np.arange(nx) + 0.5) * dx; ys = (np.arange(ny) + 0.5) * dy; zs = (np.arange(nz) + 0.5) * dz
    RR = np.sqrt(xs[:, None, None]**2 + ys[None, :, None]**2 + zs[None, None, :]**2).ravel()
    V_box = np.histogram(RR, bins=r_edges)[0].astype(float) * (8.0 * dx * dy * dz)
    assert abs(V_box.sum() - 29.568) < 1e-6

    # 3D. KKT-certified convex solver in d_k = rho_k - rho_{k+1} >= 0 (monotonic) or rho_m >= 0 (non-monotonic)
    idx_823 = int(np.argmin(np.abs(r_edges - 8.23)))
    def solve_fermi_kkt(A_ub, b_ub, monotonic=True, label=""):
        M_map = U_tri if monotonic else np.eye(N_SH)
        A_var = A_ub @ M_map
        def fun_grad(x):
            rho = M_map @ x
            J = K_F @ (rho * rho)
            F = float(np.sum(W_F * J * J))
            g = M_map.T @ (4.0 * rho * (K_F.T @ (W_F * J)))
            return F, g
        lp0 = linprog(np.ones(N_SH), A_ub=A_var, b_ub=b_ub, bounds=[(0, None)] * N_SH, method="highs")
        assert lp0.success
        cons = [{"type": "ineq", "fun": lambda x: b_ub - A_var @ x, "jac": lambda x: -A_var}]
        sol = minimize(fun_grad, lp0.x, jac=True, method="SLSQP", bounds=[(0, None)] * N_SH,
                       constraints=cons, options={"ftol": 1e-13, "maxiter": 2000})
        x = np.maximum(sol.x, 0.0)
        # Exact Frank-Wolfe polish + LP duality certificate
        for _ in range(400):
            F, g = fun_grad(x)
            lp = linprog(g, A_ub=A_var, b_ub=b_ub, bounds=[(0, None)] * N_SH, method="highs")
            gap = float(np.dot(g, x - lp.x))
            if gap <= 1e-9 * max(F, 1e-12):
                break
            v = lp.x - x
            ls = minimize_scalar(lambda a: fun_grad(x + a * v)[0], bounds=(0.0, 1.0), method="bounded", options={"xatol": 1e-12})
            if ls.fun < F:
                x = x + ls.x * v
            else:
                break
        F_opt, g_opt = fun_grad(x)
        lp_c = linprog(g_opt, A_ub=A_var, b_ub=b_ub, bounds=[(0, None)] * N_SH, method="highs")
        gap = float(np.dot(g_opt, x - lp_c.x))
        L_dual = max(F_opt - max(gap, 0.0), 0.0)
        rel_gap = max(gap, 0.0) / F_opt
        assert rel_gap < 1e-6, f"KKT gap too large in {label}: {rel_gap}"
        mu_cert = 1.0 / np.sqrt(L_dual)
        rho_opt = M_map @ x
        print(f"  [{label:46s}] mu_exp<={mu_cert:.4f} (gap={rel_gap:.1e}) | mu_PC<={mu_cert*pc_ratio_cored:.4f}")
        return mu_cert, rho_opt

    def row_M(R_t): return np.where(r_edges[1:] <= R_t + 1e-6, V_shell * GEV_CM3_TO_MSUN_KPC3, 0.0)
    row_box = V_box * GEV_CM3_TO_MSUN_KPC3
    row_sun = np.zeros(N_SH); row_sun[idx_823 - 1] = 1.0

    print("\n3C. KKT-Certified Fermi-LAT 2025 Profile-Independent Bounds (2.86 TeV Thermal Wino):")
    m_gp_1e8, rho_gp = solve_fermi_kkt(np.vstack([-row_M(8.23), -row_box, -row_sun, +row_M(0.14364)]),
                                       np.array([-4.0e10, -2.2e9, -0.30, 1e8]), True, "Gaia + Portail 2sig (2.2e9), cap=1e8")
    m_gp_3e8, _      = solve_fermi_kkt(np.vstack([-row_M(8.23), -row_box, -row_sun, +row_M(0.14364)]),
                                       np.array([-4.0e10, -2.2e9, -0.30, 3e8]), True, "Gaia + Portail 2sig (2.2e9), cap=3e8")
    m_p_1e8,  _      = solve_fermi_kkt(np.vstack([-row_box, -row_sun, +row_M(0.14364)]),
                                       np.array([-2.2e9, -0.30, 1e8]), True, "Portail 2sig ONLY (2.2e9), cap=1e8")
    m_gh_1e8, _      = solve_fermi_kkt(np.vstack([-row_M(8.23), -row_box, -row_sun, +row_M(0.14364)]),
                                       np.array([-4.0e10, -1.7e9, -0.30, 1e8]), True, "Gaia + Hooper min (1.7e9), cap=1e8")
    m_gh_3e8, _      = solve_fermi_kkt(np.vstack([-row_M(8.23), -row_box, -row_sun, +row_M(0.14364)]),
                                       np.array([-4.0e10, -1.7e9, -0.30, 3e8]), True, "Gaia + Hooper min (1.7e9), cap=3e8")
    m_g_mult, _      = solve_fermi_kkt(np.vstack([-row_M(6.27), -row_M(8.23), -row_M(10.24), -row_M(15.24), -row_sun, +row_M(0.14364)]),
                                       np.array([-float(np.interp(r, gaia_R, M_DM_nom)) for r in [6.27, 8.23, 10.24, 15.24]] + [-0.30, 1e8]),
                                       True, "Multi-R Gaia nom ONLY (ZERO bulge), cap=1e8")
    m_nm,     _      = solve_fermi_kkt(np.vstack([-row_M(8.23), -row_box, +row_M(0.14364)]),
                                       np.array([-4.0e10, -2.2e9, 1e8]), False, "NON-MONOTONIC Gaia+Portail 2sig, cap=1e8")

    assert m_gp_1e8 < 0.87 and m_gp_1e8 * pc_ratio_cored < 0.44
    assert m_p_1e8  < 1.00 and m_nm < 0.91
    assert m_gh_3e8 * pc_ratio_cored < 0.82
    assert m_g_mult * pc_ratio_cored < 0.58

    # 3D. H.E.S.S. 2026 ON-OFF ALONE & JOINT H.E.S.S. 2026 + Fermi-LAT 2025 in Choquet mu-space
    rho2_ein_H = shell_rho2(lambda r: rho_ein(r, 8.178, 0.39, 20.0, 0.17))
    mu_ein_H = np.zeros(N_SH); mu_ein_H[:-1] = np.maximum(rho2_ein_H[:-1] - rho2_ein_H[1:], 0.0); mu_ein_H[-1] = rho2_ein_H[-1]
    mu_H_ein_286 = HESS26_FIG1["Ein8.178"][2.86] / HESS26_FIG1["Wino_th"][2.86]
    W_H = HESS_N_TOT * ((1.0 / mu_H_ein_286**2) / np.sum(HESS_N_TOT * (Phi_H @ mu_ein_H)**2))
    Psi_F = K_F @ U_tri
    Q_F = (Psi_F.T * W_F[None, :]) @ Psi_F
    Q_H = (Phi_H.T * W_H[None, :]) @ Phi_H
    Q_joint = Q_F + Q_H

    def solve_choquet(Q, M_gaia, M_box, rho_sun, rho_max=None, M_cap71=None, label=""):
        w_g = row_M(8.23); w_b = row_box; w_71 = row_M(0.07136)
        def fj(mu):
            qmu = Q @ mu
            return float(mu @ qmu), 2.0 * qmu
        def mcon(mu, wv, Mt, s=1.0):
            return s * (float(np.dot(wv, np.sqrt(np.maximum(U_tri @ mu, 1e-18)))) - Mt)
        def mjac(mu, wv, s=1.0):
            return s * (U_tri.T @ (0.5 * wv / np.sqrt(np.maximum(U_tri @ mu, 1e-18))))
        e_sun = np.zeros(N_SH); e_sun[idx_823 - 1:] = 1.0
        cons = [
            {"type": "ineq", "fun": lambda mu: mcon(mu, w_g, M_gaia, +1.0), "jac": lambda mu: mjac(mu, w_g, +1.0)},
            {"type": "ineq", "fun": lambda mu: mcon(mu, w_b, M_box,  +1.0), "jac": lambda mu: mjac(mu, w_b, +1.0)},
            {"type": "ineq", "fun": lambda mu: float(e_sun @ mu - rho_sun**2), "jac": lambda mu: e_sun},
        ]
        if rho_max is not None:
            cons.append({"type": "ineq", "fun": lambda mu: float(rho_max**2 - np.sum(mu)), "jac": lambda mu: -np.ones(N_SH)})
        if M_cap71 is not None:
            cons.append({"type": "ineq", "fun": lambda mu: mcon(mu, w_71, M_cap71, -1.0), "jac": lambda mu: mjac(mu, w_71, -1.0)})
        rho0 = np.where(r_mid <= 2.5, 4.0, np.where(r_mid <= 8.5, 0.8, 0.05))
        mu0 = np.zeros(N_SH); mu0[:-1] = np.maximum(rho0[:-1]**2 - rho0[1:]**2, 1e-6); mu0[-1] = rho0[-1]**2
        sol = minimize(fj, mu0, jac=True, method="SLSQP", bounds=[(0, None)] * N_SH,
                       constraints=cons, options={"ftol": 1e-13, "maxiter": 2000})
        mu_opt = np.maximum(sol.x, 0.0)
        ts_tot = float(mu_opt @ (Q @ mu_opt))
        ts_f = float(mu_opt @ (Q_F @ mu_opt)); ts_h = float(mu_opt @ (Q_H @ mu_opt))
        mu_lim = 1.0 / np.sqrt(ts_tot)
        rho_o = np.sqrt(np.maximum(U_tri @ mu_opt, 0.0))
        print(f"  [{label:46s}] mu_exp={mu_lim:.4f} (TS: F={ts_f:.3f}, H={ts_h:.3f}) | rho(0.1)={rho_o[2]:.2f}, rho(1)={rho_o[11]:.2f}")
        return mu_lim

    print("\n3D. Choquet mu-Space Convex Bounds: H.E.S.S. 2026 Alone vs Joint H.E.S.S. + Fermi-LAT:")
    m_hess_only  = solve_choquet(Q_H,     4.0e10, 2.2e9, 0.30, label="H.E.S.S. 2026 ON-OFF ALONE (Gaia+Portail 2s)")
    m_joint_r500 = solve_choquet(Q_joint, 4.0e10, 2.2e9, 0.30, rho_max=500.0, label="JOINT HESS+Fermi (Gaia+Portail, rho0<=500)")
    m_joint_m71  = solve_choquet(Q_joint, 4.0e10, 2.2e9, 0.30, M_cap71=1e8,   label="JOINT HESS+Fermi (Gaia+Portail, M71<=1e8)")
    assert m_hess_only > 60.0
    assert m_joint_r500 < 0.78 and m_joint_m71 < 0.82

    # 3E. Oblateness check (q in [0.5, 1.0] at fixed Portail box mass)
    rho_ext_fn = interp1d(r_mid, rho_gp, bounds_error=False, fill_value=(rho_gp[0], rho_gp[-1]))
    nx_o, ny_o, nz_o = 40, 26, 22
    xo = (np.arange(nx_o) + 0.5) * (2.2 / nx_o); yo = (np.arange(ny_o) + 0.5) * (1.4 / ny_o); zo = (np.arange(nz_o) + 0.5) * (1.2 / nz_o)
    XX, YY, ZZ = np.meshgrid(xo, yo, zo, indexing="ij")
    m1_box = np.sqrt(XX**2 + YY**2 + ZZ**2)
    u_o = np.linspace(-5.0, 5.0, 141)
    def eval_oblate(rho_1d, q):
        mq = np.sqrt(XX**2 + YY**2 + (ZZ / q)**2)
        A_box = np.sum(rho_1d(m1_box)) / np.sum(rho_1d(mq))
        J_ann = np.zeros(19)
        for j in range(19):
            th_deg = 1.5 + j; th = np.deg2rad(th_deg); dth = np.deg2rad(1.0)
            phis = np.linspace(np.arcsin(min(1.0, 1.0 / th_deg)), 0.5 * np.pi, 14)
            b = 8.23 * np.sin(th); s0 = 8.23 * np.cos(th)
            s = s0 + b * np.sinh(u_o); ok = s > 0; s = s[ok]; ds_du = b * np.cosh(u_o[ok])
            r2 = (b**2 + (s - s0)**2)[:, None]
            z2 = (s[:, None] * np.sin(th) * np.sin(phis[None, :]))**2
            m_val = np.sqrt(r2 + z2 * (1.0 / q**2 - 1.0))
            los = np.trapezoid((A_box * rho_1d(m_val))**2 * ds_du[:, None], u_o[ok], axis=0) * KPC_CM
            J_ann[j] = 4.0 * np.sin(th) * dth * np.trapezoid(los, phis)
        return float(1.0 / np.sqrt(np.sum(W_F * J_ann**2)))

    print("\n3E. Oblateness Check (q = c/a aligned with disk, fixed Portail box mass):")
    m1_e = eval_oblate(rho_ext_fn, 1.0); m1_o = eval_oblate(rho_ou24, 1.0)
    for q in [1.0, 0.70, 0.50]:
        me = eval_oblate(rho_ext_fn, q); mo = eval_oblate(rho_ou24, q)
        print(f"  q={q:.2f}: extremal ratio={me/m1_e:.4f} | Ou+2024 ratio={mo/m1_o:.4f} (mu_exp={mo:.4f})")
        if q == 0.50:
            assert me / m1_e < 0.85 and mo / m1_o < 1.16

# ==============================================================================
# MODULE 4: COUPLED-CHANNEL LO & NLO RICCATI SOMMERFELD SOLVER + 2026 SYNTHESIS
# ==============================================================================
def dV_W_fit(r):
    x = MW * r; x0 = 555.0 / 94.0
    if x < 1e-4:
        return (ALPHA2**2 / (2.0 * np.pi * r)) * ((19.0 / 6.0) * np.log(x) - 1960.0 / 433.0)
    if x > 1e3:
        return (9.0 * ALPHA2**2) / (np.pi * MW**4 * r**5)
    L = np.log(x); pref = 2595.0 * ALPHA2**2 / (np.pi * r)
    if x < x0:
        num = 79.0*(L - 787.0/12.0)*(L - 736.0/373.0)*(L - 116.0/65.0)*(L**2 - 286.0*L/59.0 + 533.0/77.0)
        den = 34.0*(L - 512.0/19.0)*(L - 339.0/176.0)*(L - 501.0/281.0)*(L**2 - 268.0*L/61.0 + 38.0/7.0)
        return -pref * np.exp(-num / den)
    num = 13267.0*(L - 76.0/43.0)*(L - 28.0/17.0)*(L + 37.0/30.0)*(L**2 - 389.0*L/88.0 + 676.0/129.0)
    den = 5.0*(L - 191.0/108.0)*(L - 256.0/153.0)*(L + 8412.0/13.0)*(L**2 - 457.0*L/103.0 + 773.0/146.0)
    return pref * np.exp(-num / den)

def dV_T3T3_fit(r):
    x = MW * r
    dv0 = (ALPHA2**2 / (2.0 * np.pi * r)) * ((19.0 / 6.0) * np.log(MZ * r) - 1960.0 / 433.0)
    dvinf = (ALPHA_EM**2 / (2.0 * np.pi * r)) * (-80.0 / 9.0) * (np.log(MZ * r) + GAMMA_E)
    interp = -(ALPHA_EM / r) * (-1.0/30.0 + (4.0/135.0)*np.log(x)) / (
        1.0 + (58.0/79.0)*x**(-17.0/15.0) + (1.0/30.0)*x**(119.0/120.0) + (8.0/177.0)*x**(17.0/8.0))
    return dvinf / (1.0 + (32.0/11.0)*x**(-22.0/9.0)) + dv0 / (1.0 + (7.0/59.0)*x**(61.0/29.0)) + interp

def dV_YY_fit(r):
    # Urban (2108.07285) Eq. (4.24): carries opposite sign to V_tree^{YY} = +alpha/r (verified vs Fig. RatioYY)
    x = MW * r; x1 = 718.0 / 853.0
    dv0 = (ALPHA1**2 / (2.0 * np.pi * r)) * ((41.0 / 6.0) * np.log(MZ * r) + 1.97247)
    dvinf = (ALPHA_EM**2 / (2.0 * np.pi * r)) * (80.0 / 9.0) * (np.log(MZ * r) + GAMMA_E)
    if x <= x1:
        t1 = dv0 / (1.0 + (97.0/12306436.0)*np.exp(-(484.0/119.0)*x))
        t2 = -(ALPHA_EM**2 / r) * (71.0/104.0 + (145.0/2109.0)*x) / (1.0 + (262.0/185.0)*np.exp(-(961.0/412.0)*x))
        t3 = ((41.0/(19.0*r)) + (42.0/11.0)*MW) / (1.0 + 126870.0*np.exp((484.0/119.0)*x))
        return t1 + t2 + t3
    if x > 200.0:
        return dvinf
    t1 = dvinf / (1.0 + np.exp(356.0/185.0 - (191.0/179.0)*x))
    t2 = (ALPHA_EM**2 / r) * (
        (-85336.0/177.0 - 272.0*x/21.0) / (1.0 + np.exp((398.0/373.0)*x - 127.0/66.0))
        + (4402.0/9.0 - (959.0/93.0)*np.sqrt(x) + 564.0*x/35.0) / (1.0 + np.exp((643.0/602.0)*x - 2157.0/1120.0))
    )
    return t1 + t2

def dV_T3T3_plus_T3Y_fit(r):
    x = MW * r; L = np.log(x)
    dv0 = (ALPHA2**2 / (2.0 * np.pi * r)) * ((19.0 / 6.0) * np.log(MZ * r) - 1960.0 / 433.0)
    dvinf = (ALPHA_EM**2 / (2.0 * np.pi * r)) * (-80.0 / 9.0) * (np.log(MZ * r) + GAMMA_E)
    num = (ALPHA_EM / r) * (-77.0/57.0 + (71.0/485.0)*L - (64.0/263.0)*L**2)
    den = (1.0 + (268.0/7.0)*x**(-220.0/109.0)) * (1.0 + (686.0/145.0)*x**(48.0/43.0))
    return dv0 / (1.0 + (62.0/161.0)*x**(203.0/185.0)) + 2.0*dvinf / (1.0 + (807.0/280.0)*x**(-267.0/268.0)) + num / den

def dV_Zonly_fit(r):
    x = MW * r; x2 = 1382.0 / 275.0
    if x > 300.0:
        Gz = (ALPHA_EM / (CW**2 * SW2)) * ((27.0 - 54.0*SW2 + 76.0*SW2**2)/36.0 + (9.0 - 12.0*SW2 + 8.0*SW2**2)/72.0)
        return (12.0 * ALPHA_EM / (np.pi * SW2 * CW**2 * MZ**4 * r**5)) * Gz
    L = np.log(x)
    if x <= x2:
        num = 597.0*(L - 1667.0/108.0)*(L - 837.0/503.0)*(L - 55.0/34.0)*(L - 961.0/911.0)*(L**2 - (1715.0/563.0)*L + 2072.0/587.0)
        den = 83.0*(L - 841.0/31.0)*(L - 292.0/133.0)*(L - 1733.0/1054.0)*(L - 2105.0/1302.0)*(L**2 - (729.0/263.0)*L + 1422.0/451.0)
        return -(ALPHA_EM**2 / r) * np.exp(num / den)
    num = 3710.0*(L - 637.0/396.0)*(L + 2999.0/875.0)*(L**2 - (7506.0/1819.0)*L + 1097.0/240.0)*(L**2 - (5789.0/2180.0)*L + 2399.0/1326.0)
    den = 933.0*(L - 398.0/247.0)*(L - 933.0/613.0)*(L + 2137.0/662.0)*(L**2 - (2785.0/664.0)*L + 8311.0/1749.0)
    return (ALPHA_EM**2 / r) * np.exp(-num / den)

def solve_riccati(M, V_func, n_ch, v_rel=1e-3, r_min=1e-6, r_max=6.0):
    E = 0.25 * M * v_rel**2
    k0 = np.sqrt(M * E)
    V_inf = V_func(r_max)
    h0 = np.zeros((n_ch, n_ch), dtype=complex)
    for i in range(n_ch):
        arg = M * (E - V_inf[i, i])
        h0[i, i] = 1j * np.sqrt(arg) if arg >= 0 else -np.sqrt(-arg)
    I_n = np.eye(n_ch)
    def rhs_u(u, y):
        r = np.exp(u); H = y.reshape((n_ch, n_ch))
        return (r * (-(H @ H) - M * (E * I_n - V_func(r)))).ravel()
    sol = solve_ivp(rhs_u, (np.log(r_max), np.log(r_min)), h0.ravel(), method="DOP853", rtol=1e-9, atol=1e-11)
    assert sol.success
    return np.imag(sol.y[:, -1].reshape((n_ch, n_ch))) / k0

def run_module_4():
    print("\n" + "=" * 78)
    print("MODULE 4: COUPLED-CHANNEL LO & NLO RICCATI SOMMERFELD + 2026 SYNTHESIS")
    print("=" * 78)

    # 4A. 1-channel Coulomb verification
    eta = ALPHA_EM / 1e-2
    S_coul_ex = (2.0 * np.pi * eta) / (1.0 - np.exp(-2.0 * np.pi * eta))
    S_coul_nm = solve_riccati(1000.0, lambda r: np.array([[-ALPHA_EM / r]]), 1, v_rel=1e-2, r_min=1e-7, r_max=200.0)[0, 0]
    assert abs(S_coul_nm / S_coul_ex - 1.0) < 1e-4
    print(f"4A. 1-ch Coulomb verification: exact={S_coul_ex:.6f}, Riccati={S_coul_nm:.6f} (rel err={abs(S_coul_nm/S_coul_ex-1):.2e})")

    # 4B. 2-channel Wino (dm = 164.1 MeV): LO & NLO resonances + 2.86 TeV cross sections
    dm_w = 0.1641
    def V_w_LO(r):
        v12 = -np.sqrt(2.0) * ALPHA2 * np.exp(-MW * r) / r
        v22 = 2.0 * dm_w - ALPHA_EM / r - ALPHA2 * CW**2 * np.exp(-MZ * r) / r
        return np.array([[0.0, v12], [v12, v22]])
    def V_w_NLO(r):
        V = V_w_LO(r)
        V[0, 1] += -np.sqrt(2.0) * dV_W_fit(r); V[1, 0] = V[0, 1]
        V[1, 1] += -dV_T3T3_fit(r)
        return V

    def find_res(Vfn, n_ch, m_lo, m_hi):
        Ms = np.linspace(m_lo, m_hi, 17)
        Ss = [solve_riccati(M, Vfn, n_ch, r_max=6.0)[-1, -1] for M in Ms]
        i = int(np.argmax(Ss))
        Ms2 = np.linspace(Ms[max(0, i-1)], Ms[min(len(Ms)-1, i+1)], 15)
        Ss2 = [solve_riccati(M, Vfn, n_ch, r_max=6.0)[-1, -1] for M in Ms2]
        return float(Ms2[int(np.argmax(Ss2))])

    Mw_res_lo  = find_res(V_w_LO,  2, 2270.0, 2300.0)
    Mw_res_nlo = find_res(V_w_NLO, 2, 2405.0, 2435.0)
    Sw_lo  = solve_riccati(2860.0, V_w_LO,  2, r_max=6.0)
    Sw_nlo = solve_riccati(2860.0, V_w_NLO, 2, r_max=6.0)
    Gamma_w = (2.0 * np.pi * ALPHA2**2 * SW2) / 2860.0**2
    sv_w_line_lo  = Sw_lo[1, 1]  * Gamma_w * GEV2_TO_CM3S
    sv_w_line_nlo = Sw_nlo[1, 1] * Gamma_w * GEV2_TO_CM3S
    print(f"4B. 2-ch Wino: M_res1(LO)={Mw_res_lo:.1f} GeV, M_res1(NLO)={Mw_res_nlo:.1f} GeV (1909.04584: 2283 -> 2419 GeV)")
    print(f"    At 2.86 TeV: LO S11={Sw_lo[1,1]:.2f} (line_tree*S={sv_w_line_lo:.3e}), "
          f"NLO S11={Sw_nlo[1,1]:.2f} (+{100*(Sw_nlo[1,1]/Sw_lo[1,1]-1):.1f}%, line_tree*S={sv_w_line_nlo:.3e})")
    assert abs(Mw_res_lo - 2286.0) < 4.0 and abs(Mw_res_nlo - 2419.0) < 3.0

    # 4C. 3-channel Higgsino (dm_ch = 355 MeV): LO & NLO resonances + factor-of-2 proof on 2608.07234 Fig. 1
    dm_ch = 0.355
    def V_h_LO(r, dm_N=0.020):
        v12 = -(ALPHA_EM / (4.0 * SW2 * CW**2)) * np.exp(-MZ * r) / r
        v13 = -(ALPHA2 / (2.0 * np.sqrt(2.0))) * np.exp(-MW * r) / r
        v33 = 2.0 * dm_ch - ALPHA_EM / r - ((1.0 - 2.0 * CW**2)**2 * ALPHA_EM / (4.0 * SW2 * CW**2)) * np.exp(-MZ * r) / r
        return np.array([[0.0, v12, v13], [v12, 2.0 * dm_N, v13], [v13, v13, v33]])
    def V_h_NLO(r, dm_N=0.020):
        V = V_h_LO(r, dm_N)
        dv12 = -0.25 * dV_Zonly_fit(r)
        dv13 = -(1.0 / (2.0 * np.sqrt(2.0))) * dV_W_fit(r)
        dv33 = -0.5 * dV_T3T3_plus_T3Y_fit(r) + 0.25 * dV_T3T3_fit(r) + 0.25 * dV_YY_fit(r)
        V[0, 1] += dv12; V[1, 0] += dv12
        V[0, 2] += dv13; V[2, 0] += dv13; V[1, 2] += dv13; V[2, 1] += dv13
        V[2, 2] += dv33
        return V

    Mh_res_lo  = find_res(V_h_LO,  3, 6910.0, 6980.0)
    Mh_res_nlo = find_res(V_h_NLO, 3, 7310.0, 7390.0)
    Sh_lo_108  = solve_riccati(1080.0, V_h_LO,  3, r_max=6.0)[2, 2]
    Sh_nlo_108 = solve_riccati(1080.0, V_h_NLO, 3, r_max=6.0)[2, 2]
    nlo_lo_rat = Sh_nlo_108 / Sh_lo_108
    # Predict NLO+NLL' semi-inclusive rate <sv>_{gamma+X} from 1912.02034 (LO pot.) * (S33_NLO/S33_LO):
    pred_semi_108 = BENEKE20_HIGGSINO_SEMI[1.08] * nlo_lo_rat
    pub_fig1_108  = HESS26_FIG1["Higgsino_th"][1.08]
    print(f"4C. 3-ch Higgsino: M_res1(LO)={Mh_res_lo:.1f} GeV, M_res1(NLO)={Mh_res_nlo:.1f} GeV (+{100*(Mh_res_nlo/Mh_res_lo-1):.2f}%)")
    print(f"    At 1.08 TeV: S33(LO)={Sh_lo_108:.4f}, S33(NLO)={Sh_nlo_108:.4f} (NLO/LO={nlo_lo_rat:.4f})")
    print(f"    Factor-of-2 proof on 2608.07234 Fig. 1:")
    print(f"      1912.02034 NLL' <sv>_{{gamma+X}} (LO pot.) * NLO/LO = {pred_semi_108:.4e} cm^3/s")
    print(f"      2608.07234 Fig. 1 plotted Higgsino curve           = {pub_fig1_108:.4e} cm^3/s (ratio={pub_fig1_108/pred_semi_108:.4f}!)")
    print(f"      TRUE <sv>_line = 0.5 * <sv>_{{gamma+X}}              = {0.5*pub_fig1_108:.4e} cm^3/s")
    assert abs(pub_fig1_108 / pred_semi_108 - 1.0) < 0.01  # Matches semi-inclusive 2*<sv>_line to < 1%!

    # Sensitivity across dm_N in [0.2 MeV, 200 MeV]
    s33_02  = solve_riccati(1080.0, lambda r: V_h_NLO(r, 2e-4), 3, r_max=6.0)[2, 2]
    s33_200 = solve_riccati(1080.0, lambda r: V_h_NLO(r, 0.20), 3, r_max=6.0)[2, 2]
    print(f"    Neutral-splitting stability (dm_N = 0.2 -> 200 MeV): S33 = {s33_02:.4f} -> {s33_200:.4f} ({100*(s33_200/s33_02-1):+.2f}%)")
    assert abs(s33_200 / s33_02 - 1.0) < 0.06

    # 4D. Disappearing-track decay lengths & inelastic direct-detection / solar-capture kinematics
    G_F, f_pi, V_ud, m_pi = 1.1663787e-5, 0.13041, 0.97373, 0.13957039
    def chargino_ctau(dm, c2):
        G_pi = (c2 * G_F**2 / np.pi) * f_pi**2 * V_ud**2 * dm**3 * np.sqrt(1.0 - (m_pi / dm)**2)
        G_e  = (c2 * G_F**2 * dm**5) / (15.0 * np.pi**3)
        xm   = 0.105658 / dm
        f_mu = np.sqrt(1 - xm**2)*(1 - 4.5*xm**2 - 4*xm**4) + 7.5*xm**4*np.log((1 + np.sqrt(1 - xm**2))/xm)
        return HBAR_C_CM / (G_pi + G_e * (1.0 + f_mu)), G_pi / (G_pi + G_e * (1.0 + f_mu))

    ctau_w, br_w = chargino_ctau(0.1641, 2.0)
    ctau_h, br_h = chargino_ctau(0.355,  1.0)
    # Inelastic kinematic ceiling: delta_max = 0.5 * mu_{chi,N} * v_max^2
    m_chi_h = 1080.0
    m_Xe = 122.3; mu_Xe = m_chi_h * m_Xe / (m_chi_h + m_Xe)
    m_Fe = 52.0;  mu_Fe = m_chi_h * m_Fe / (m_chi_h + m_Fe)
    v_max_earth = (544.0 + 250.0) / 299792.458  # Galactic v_esc + v_Earth ~ 794 km/s
    v_max_sun   = np.hypot(1380.0, 600.0) / 299792.458  # Solar core v_esc ~ 1380 km/s + halo tail
    dmax_Xe_keV = 0.5 * mu_Xe * v_max_earth**2 * 1e6
    dmax_Fe_keV = 0.5 * mu_Fe * v_max_sun**2 * 1e6
    print(f"\n4D. Collider Disappearing Tracks & Inelastic Scattering Kinematics:")
    print(f"    Wino (dm=164.1 MeV): c*tau = {ctau_w:.2f} cm (BR_pi={100*br_w:.1f}%) | Higgsino (dm=355 MeV): c*tau = {ctau_h:.2f} cm (BR_pi={100*br_h:.1f}%)")
    print(f"    Inelastic ceilings (m_chi=1.08 TeV): Xe at Earth (794 km/s) = {dmax_Xe_keV:.1f} keV | Fe in Solar core (~1505 km/s) = {dmax_Fe_keV:.1f} keV")
    assert 5.7 < ctau_w < 6.2 and 0.55 < ctau_h < 0.70
    assert 360.0 < dmax_Xe_keV < 410.0 and 580.0 < dmax_Fe_keV < 680.0

if __name__ == "__main__":
    t0 = time.time()
    geom_A, geom_B, geom_C, dJ_ein8178, sA0, sB0, sC0, sON0 = run_module_1()
    r_edges, Phi_H = run_module_2(geom_A, geom_B, geom_C, dJ_ein8178, sA0, sB0, sC0, sON0)
    run_module_3(r_edges, Phi_H)
    run_module_4()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED IN {time.time() - t0:.1f} s (exit code 0).")
    print("=" * 78)
