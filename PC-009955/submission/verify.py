#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-009955 (PC-9955):
Forward-rapidity profile of global Lambda polarization in heavy-ion collisions.

Dependencies: Python 3 stdlib, numpy, scipy only. No network or external files.
Reproduces published benchmarks first, then verifies:
  1. Correlated-systematics GLS curvature, non-parametric bin-to-bin ratios,
     complete 2.55-200 GeV world excitation function (including 200 GeV STAR
     anchor), FXT vs. BES-II scaled-rapidity curvature comparison (distinguishing
     the 5.23-sigma drop in k_u from a sign inversion below zero), and
     experimental Lambda-AntiLambda rapidity-curvature splitting constraints on
     the baryonic spin-Hall effect (SHE) from STAR 19.6, 27.0, and 200 GeV HEPData.
  2. All six non-vortical/kinematic/feed-down effects (including correlated
     per-energy acceptance propagation with +1/+2 sigma stress tests, HRG
     chemical feed-down splitting between Lambda and AntiLambda, and
     boost-invariant antithetic 3D relativistic Monte Carlo of parent rapidity
     smearing), plus exact closed-form azimuthal-averaged Pauli-Lubanski
     (tilde_varpi_{zx} & tilde_varpi_{tx}), thermal-shear (SIP: Liu-Yin u-frame
     & Becattini t-frame), and spin-Hall (SHE: nabla(mu/T)) identities,
     Gaussian-fireball convolutions, hadron-mass/species scaling across
     Lambda, Xi^-, and Omega^-, and joint (pT, |y|) gradient-channel
     confrontation (including radial transverse flow u^r).
  3. Exact covariant isochronous Cooper-Frye identity (both lab-frame analytic
     and full 3D numerical quadrature of rest-frame <P^{*y}>_exact across y_h
     and fluid-frame time-space vorticity ratio r_t) vs. 3FD Eq. (12)
     (2201.04527v2 / 2504.12200v2), with idealized r_t=0 benchmark estimate and
     explicit r_t sensitivity; and SMASH+CLVisc (2606.10341v2) kinematic-ceiling
     audit & finite-support Cooper-Frye constant-vorticity degeneracy test.
  4. Quantitative six-model correlated-GLS shape discrimination table inside
     |y| <= 1.2 (including MUSIC+3DGlauber at 200 GeV), forward-rapidity
     (|y| > 1.2) binary production ceilings, Glauber+ OAM peak benchmarks,
     quantum-statistical saturation bounds, and an experimental 3-sigma/5-sigma
     falsification precision table for STAR FXT / FAIR-CBM / NICA-MPD and the
     STAR Forward Upgrade.
"""

import itertools
import math
import time
import numpy as np
from scipy import optimize, special, stats
from scipy.interpolate import interp1d

t0 = time.time()

# ==============================================================================
# PHYSICAL CONSTANTS (PDG 2024)
# ==============================================================================
M_N = 0.938919       # isospin-averaged nucleon mass [GeV]
M_P = 0.938272       # proton mass [GeV]
M_PI = 0.139570      # charged pion mass [GeV]
M_K = 0.493677       # charged kaon mass [GeV]
M_LAM = 1.115683     # Lambda mass [GeV]
M_SIG0 = 1.192642    # Sigma^0 mass [GeV]
M_SIGS = 1.3846      # Sigma*(1385) average mass [GeV]
M_XI = 1.32171       # Xi^- mass [GeV]
M_XIS = 1.53180      # Xi*(1530) mass [GeV]
M_OM = 1.67245       # Omega^- mass [GeV]
P_FERMI = 0.250      # Au nuclear Fermi momentum [GeV/c]

# ==============================================================================
# EMBEDDED PUBLISHED EXPERIMENTAL DATA & MODEL CURVES (WITH FULL PROVENANCE)
# ==============================================================================
# 1. STAR BES-II Lambda(|y|): arXiv:2611.03044 Fig. 2 (Lam_absY.pdf vector coordinates)
#    Au+Au 20-50%, 0.5 < pT < 6.0 GeV/c, |eta| < 1.5. Format: (|y|, P[%], stat, syst)
BES2_LAM_Y = {
    7.7:  [(0.1934, 1.9524, 0.0878, 0.0761),
           (0.5684, 2.1061, 0.1042, 0.0821),
           (0.8977, 2.6935, 0.1828, 0.1050)],
    9.2:  [(0.1933, 1.6407, 0.0662, 0.0942),
           (0.5706, 1.8694, 0.0775, 0.1073),
           (0.9064, 1.9544, 0.1320, 0.1122),
           (1.1900, 2.8644, 0.6266, 0.1644)],
    11.5: [(0.1932, 1.3404, 0.0583, 0.0692),
           (0.5724, 1.4331, 0.0663, 0.0740),
           (0.9088, 1.8292, 0.1070, 0.0944),
           (1.1924, 2.6610, 0.4370, 0.1374)],
    14.6: [(0.1931, 1.0599, 0.0531, 0.0656),
           (0.5749, 1.1872, 0.0604, 0.0735),
           (0.9114, 1.4000, 0.0954, 0.0867),
           (1.1941, 1.6117, 0.3536, 0.0998)],
    17.3: [(0.1937, 0.8844, 0.0687, 0.0696),
           (0.5758, 1.1321, 0.0776, 0.0890),
           (0.9147, 1.1064, 0.1227, 0.0870),
           (1.1950, 0.8788, 0.4372, 0.0691)],
}

# 2. STAR BES-II Lambda(pT): arXiv:2611.03237v1 Fig. 7 (Lam_Pt.pdf vector coordinates)
#    Au+Au 20-50%, |eta| < 1.5. Format: (pT [GeV/c], P[%], stat, syst)
BES2_LAM_PT = {
    7.7:  [(0.638, 2.5173, 0.1683, 0.0867), (0.811, 2.4281, 0.1654, 0.0836),
           (0.963, 2.1936, 0.1450, 0.0755), (1.122, 2.2880, 0.1641, 0.0788),
           (1.312, 2.0581, 0.1510, 0.0709), (1.741, 1.6692, 0.1523, 0.0575)],
    9.2:  [(0.639, 2.0882, 0.1292, 0.0744), (0.812, 1.8764, 0.1255, 0.0668),
           (0.964, 1.7442, 0.1094, 0.0621), (1.122, 1.7232, 0.1227, 0.0614),
           (1.313, 2.0412, 0.1113, 0.0727), (1.749, 1.4876, 0.1083, 0.0530)],
    11.5: [(0.640, 1.4720, 0.1157, 0.0573), (0.812, 1.6889, 0.1115, 0.0657),
           (0.964, 1.5277, 0.0961, 0.0594), (1.122, 1.5929, 0.1064, 0.0620),
           (1.314, 1.4058, 0.0949, 0.0547), (1.764, 1.4129, 0.0888, 0.0550)],
    14.6: [(0.641, 1.1504, 0.1081, 0.0489), (0.813, 1.2391, 0.1050, 0.0527),
           (0.965, 1.2188, 0.0885, 0.0518), (1.123, 1.1157, 0.0968, 0.0474),
           (1.314, 1.1127, 0.0849, 0.0473), (1.774, 1.2811, 0.0785, 0.0545)],
    17.3: [(0.641, 0.7740, 0.1407, 0.0250), (0.813, 0.9400, 0.1349, 0.0303),
           (0.965, 1.2208, 0.1151, 0.0394), (1.123, 1.0908, 0.1255, 0.0352),
           (1.315, 1.0732, 0.1095, 0.0346), (1.780, 0.9699, 0.0968, 0.0313)],
}

# 3. STAR 19.6 & 27 GeV Lambda(|y|): arXiv:2305.08705 HEPData ins2659670 Table 5 (folded +-y)
STAR_196_Y = [
    (0.125, 1.0927, 0.0924, 0.0272),
    (0.375, 0.7928, 0.0922, 0.0211),
    (0.625, 0.7773, 0.0932, 0.0200),
    (0.875, 1.0314, 0.1133, 0.0267),
    (1.250, 1.0633, 0.1379, 0.0314),
]
STAR_270_Y = [
    (0.125, 0.5992, 0.0986, 0.0129),
    (0.375, 0.6691, 0.0969, 0.0128),
    (0.625, 0.8550, 0.1067, 0.0175),
    (0.875, 0.8596, 0.1604, 0.0225),
]

# 3b. Unfolded STAR 19.6 & 27 GeV separated Lambda and AntiLambda(y):
#     arXiv:2305.08705 HEPData ins2659670 Table 5 (Au+Au 20-50%, pT > 0.4 GeV/c, alpha=0.732)
#     Format: (y_mid, P[%], stat, syst)
STAR_196_270_LLBAR_Y = {
    (19.6, "L"): [
        (-1.250, 0.915185, 0.203404, 0.0381462), (-0.875, 1.02976, 0.159869, 0.0337577),
        (-0.625, 0.906467, 0.131228, 0.0212536), (-0.375, 0.772733, 0.129633, 0.0268152),
        (-0.125, 1.14143,  0.130889, 0.0343022), ( 0.125, 1.04423,  0.130412, 0.0201510),
        ( 0.375, 0.813225, 0.131035, 0.0152967), ( 0.625, 0.645948, 0.132309, 0.0187009),
        ( 0.875, 1.03299,  0.160558, 0.0196472), ( 1.250, 1.18946,  0.187656, 0.0245590),
    ],
    (19.6, "Lbar"): [
        (-1.250, 1.09254,  0.579566, 0.0386959), (-0.875, 0.971003, 0.440818, 0.0355008),
        (-0.625, 0.678633, 0.320202, 0.0365542), (-0.375, 1.45647,  0.290671, 0.0359889),
        (-0.125, 0.647764, 0.284318, 0.0196762), ( 0.125, 0.590765, 0.285109, 0.0239672),
        ( 0.375, 1.06463,  0.295073, 0.0225052), ( 0.625, 0.677829, 0.323179, 0.0619268),
        ( 0.875, 1.03011,  0.444598, 0.1007130), ( 1.250, 0.699151, 0.528334, 0.0885270),
    ],
    (27.0, "L"): [
        (-0.875, 0.878127, 0.238614, 0.0166880), (-0.625, 0.973236, 0.156505, 0.0185316),
        (-0.375, 0.723467, 0.140512, 0.0138734), (-0.125, 0.490007, 0.140762, 0.0124586),
        ( 0.125, 0.704119, 0.138032, 0.0133592), ( 0.375, 0.619780, 0.133871, 0.0117371),
        ( 0.625, 0.752200, 0.145904, 0.0164275), ( 0.875, 0.844363, 0.216608, 0.0283463),
    ],
    (27.0, "Lbar"): [
        (-0.875, 0.858313, 0.509929, 0.0727811), (-0.625, 0.851233, 0.307365, 0.0182575),
        (-0.375, 0.828669, 0.259288, 0.0213225), (-0.125, 0.485379, 0.250876, 0.0355314),
        ( 0.125, 1.26378,  0.246143, 0.0279145), ( 0.375, 0.843253, 0.247866, 0.0224347),
        ( 0.625, 0.721896, 0.285277, 0.0362166), ( 0.875, 0.630095, 0.460980, 0.0218364),
    ],
}

# 4. STAR 3.0 GeV FXT Lambda(y): arXiv:2108.00044 HEPData ins1897216 Table 6 (0-50%, pT>0.7)
STAR_30_Y = [
    (-0.1, 3.2341, 0.7768, 0.1245),
    ( 0.1, 3.9250, 0.6658, 0.1151),
    ( 0.3, 3.3868, 0.8146, 0.1216),
    ( 0.5, 2.2771, 0.9924, 0.6078),
    ( 0.7, 2.6202, 1.3959, 0.3248),
    ( 0.9, 2.3173, 2.4324, 0.5411),
]

# 5. HADES 2.55 GeV Ag+Ag (10-40%, 0.2 < pT < 1.5 GeV/c): arXiv:2207.05160 Fig. 4 (folded +-y)
HADES_255_Y = [
    (0.0, 4.4950, 0.6600, 0.30),
    (0.2, (5.123 / 0.587**2 + 3.243 / 0.988**2) / (1 / 0.587**2 + 1 / 0.988**2),
          1.0 / math.sqrt(1 / 0.587**2 + 1 / 0.988**2), 0.30),
    (0.4, 4.3510, 0.7460, 0.30),
    (0.6, 2.7630, 1.4960, 0.45),
]

# 6. STAR 200 GeV Au+Au 20-60%: arXiv:1805.04400 HEPData ins1672785 Fig. 7 (0.5<pT<6, |eta|<1)
#    Original values use alpha_Lam = 0.642; rescaled by 0.642/0.732 for PDG 2020/2024 alpha_Lam=0.732
#    (matching HEPData v2 "Figure 7 with New alpha" and 2106.08125 Fig. 10).
#    Format: (eta, P[%], stat, sym_sys) where sym_sys = 0.5*(|sys+| + |sys-|) * SCALE_200.
SCALE_200 = 0.642 / 0.732
STAR_200_ETA_LLBAR = {
    (200.0, "L"): [
        (-0.71, 0.356 * SCALE_200, 0.080 * SCALE_200, 0.5 * (0.088 + 0.108) * SCALE_200),
        (-0.24, 0.287 * SCALE_200, 0.075 * SCALE_200, 0.5 * (0.071 + 0.087) * SCALE_200),
        ( 0.26, 0.283 * SCALE_200, 0.072 * SCALE_200, 0.5 * (0.070 + 0.086) * SCALE_200),
        ( 0.72, 0.216 * SCALE_200, 0.076 * SCALE_200, 0.5 * (0.054 + 0.065) * SCALE_200),
    ],
    (200.0, "Lbar"): [
        (-0.71, 0.253 * SCALE_200, 0.090 * SCALE_200, 0.5 * (0.106 + 0.090) * SCALE_200),
        (-0.24, 0.246 * SCALE_200, 0.083 * SCALE_200, 0.5 * (0.101 + 0.086) * SCALE_200),
        ( 0.26, 0.351 * SCALE_200, 0.080 * SCALE_200, 0.5 * (0.145 + 0.123) * SCALE_200),
        ( 0.72, 0.214 * SCALE_200, 0.086 * SCALE_200, 0.5 * (0.088 + 0.075) * SCALE_200),
    ],
}

# 7. STAR BES-II Xi(|y|): arXiv:2611.03237v1 Fig. 9 (Xi_AbsY.pdf vector coordinates, 7.7-27 GeV)
XI_DIR = {
    7.7:  [(0.1627, 2.0992, 1.4757, 0.1712), (0.4828, 3.7247, 1.7534, 0.3037), (0.7909, 5.4322, 2.9682, 0.6238)],
    9.2:  [(0.1649, 2.1006, 0.8170, 0.1926), (0.4877, 3.0785, 0.9804, 0.2823), (0.7954, 2.8987, 1.6365, 0.4313), (1.0746, -0.6996, 5.3597, 0.2553)],
    11.5: [(0.1661, 1.6732, 0.6578, 0.1280), (0.4911, 2.2226, 0.7651, 0.1700), (0.8012, 1.0601, 1.2008, 0.1014), (1.0822, 1.7464, 3.6224, 0.1112)],
    14.6: [(0.1662, 1.6138, 0.5158, 0.3062), (0.4945, 1.4130, 0.5918, 0.2681), (0.8064, 1.1529, 0.8729, 0.2188), (1.0883, 1.4702, 2.4839, 1.2998)],
    17.3: [(0.1673, 1.8794, 0.6722, 0.2391), (0.4943, 2.3850, 0.7671, 0.3034), (0.8073, 0.5530, 1.0542, 0.3037), (1.0913, 4.9480, 3.1940, 0.1867)],
    19.6: [(0.1663, 1.4260, 0.4350, 0.2828), (0.4948, 0.6406, 0.4932, 0.1525), (0.8069, 0.7455, 0.7240, 0.1479), (1.0890, 3.3714, 1.9328, 0.6686)],
    27.0: [(0.1663, -0.9715, 0.8041, 0.3815), (0.4950, 1.1944, 0.8375, 0.3735), (0.8073, 2.2454, 1.2217, 0.5747)],
}
XI_IND = {
    7.7:  [(0.1777, 1.2583, 0.8535, 0.1830), (0.4978, 1.2375, 1.0475, 0.0940), (0.8059, 4.6703, 1.8115, 0.3286)],
    9.2:  [(0.1799, 1.1162, 0.4854, 0.0806), (0.5027, 1.6429, 0.5773, 0.1186), (0.8104, 2.7913, 0.9682, 0.2014), (1.0896, 3.4669, 3.5877, 0.3167)],
    11.5: [(0.1811, 1.3201, 0.3898, 0.0819), (0.5061, 1.9544, 0.4472, 0.1213), (0.8162, 1.5329, 0.8981, 0.0951), (1.0972, -0.2013, 2.2326, 0.0289)],
    14.6: [(0.1812, 1.6583, 0.2994, 0.2885), (0.5095, 2.4118, 0.3419, 0.4196), (0.8215, 2.0189, 0.4963, 0.3513), (1.1033, 1.3844, 1.3152, 0.2409)],
    17.3: [(0.1823, 1.5113, 0.3924, 0.1066), (0.5093, 1.8827, 0.4456, 0.1328), (0.8223, 1.4358, 0.6376, 0.1013), (1.1063, 2.5234, 1.9155, 0.2214)],
    19.6: [(0.1813, 1.2604, 0.2523, 0.2194), (0.5098, 1.2673, 0.2848, 0.2205), (0.8219, 2.2733, 0.4116, 0.3956), (1.1040, 2.2286, 1.0357, 0.3878)],
    27.0: [(0.1813, 1.1946, 0.4627, 0.2306), (0.5100, 0.8724, 0.4835, 0.1684), (0.8223, 0.6472, 0.7135, 0.1250)],
}

# 8. Published model curves (extracted from arXiv vector PDFs)
# 8a. SMASH IC + CLVisc + full Y-dependent feed-down (G.-H. Li et al., arXiv:2606.10341v2 Fig. 4a)
CLVISC_Y = np.array([0.0, 0.5, 1.0, 1.2, 1.5, 2.0, 2.5])
CLVISC_LAM = {
    7.7:  np.array([2.430, 2.322, 2.317, 2.337, 2.515, 3.401, 4.998]),
    9.2:  np.array([1.991, 1.888, 1.856, 1.839, 1.886, 2.386, 3.453]),
    11.5: np.array([1.411, 1.388, 1.377, 1.385, 1.409, 1.622, 2.172]),
    14.6: np.array([1.084, 1.058, 1.021, 1.022, 1.047, 1.172, 1.452]),
    17.3: np.array([0.835, 0.802, 0.767, 0.793, 0.837, 0.987, 1.170]),
    19.6: np.array([0.659, 0.649, 0.650, 0.661, 0.706, 0.878, 1.032]),
    27.0: np.array([0.532, 0.509, 0.453, 0.428, 0.420, 0.514, 0.804]),
}
# 8b. Liang et al. geometric model (1912.10223; plotted in 2611.03044 Fig. 2)
LIANG_CURVES = {
    9.2:  (np.linspace(0.0, 1.3, 14),
           np.array([1.9192, 1.9208, 1.9257, 1.9339, 1.9453, 1.9598, 1.9775,
                     1.9983, 2.0220, 2.0486, 2.0781, 2.1104, 2.1454, 2.1831])),
    11.5: (np.linspace(0.0, 1.6, 17),
           np.array([1.6655, 1.6671, 1.6718, 1.6795, 1.6904, 1.7042, 1.7209,
                     1.7404, 1.7627, 1.7876, 1.8151, 1.8450, 1.8773, 1.9118,
                     1.9486, 1.9875, 2.0284])),
    14.6: (np.linspace(0.0, 2.0, 21),
           np.array([1.4402, 1.4417, 1.4462, 1.4537, 1.4642, 1.4775, 1.4937,
                     1.5125, 1.5339, 1.5577, 1.5839, 1.6123, 1.6429, 1.6754,
                     1.7098, 1.7460, 1.7839, 1.8234, 1.8646, 1.9073, 1.9515])),
}
# 8c. MUSIC + 3D Glauber (arXiv:2106.08125 Fig. 10b,c, 20-60%, 0.5 < pT < 3 GeV, omega_th+SIP+muBIP)
MUSIC_77_ETA = np.linspace(0.0, 2.8, 15)
MUSIC_77_PY = np.array([1.2987, 1.3098, 1.3437, 1.4139, 1.5420, 1.7503, 2.0461,
                        2.4125, 2.8134, 3.2087, 3.5660, 3.8597, 4.0652, 4.1709, 4.2006])
MUSIC_200_ETA = np.linspace(0.0, 4.8, 13)
MUSIC_200_PY = np.array([0.1751, 0.1732, 0.1695, 0.1697, 0.1823, 0.2155, 0.2774,
                         0.3856, 0.5715, 0.8058, 0.9444, 0.9941, 1.1391])
MUSIC_200_LBAR_PY = np.array([0.1968, 0.1971, 0.1983, 0.2044, 0.2235, 0.2607, 0.3144,
                              0.3801, 0.4639, 0.6129, 0.8193, 0.9669, 1.2497])
# 8d. AMPT (arXiv:2105.13481 Fig. 3, b=8 fm, 0.4 < pT < 3.0 GeV)
AMPT_Y = np.array([0.0, 0.1, 0.3, 0.5, 0.8, 1.0])
AMPT_77_PY = np.array([0.970, 0.985, 1.078, 1.329, 2.285, 2.920])
AMPT_30_PY = np.array([1.560, 1.526, 1.295, 1.064, 0.826, 0.700])
# 8e. 3FD (arXiv:2201.04527v2 Fig. 9 at 7.7 GeV b=8 fm; arXiv:2504.12200v2 Figs. 3 & 4 at 3.0 GeV)
FD3_77_Y = np.array([0.0, 0.3, 0.5, 0.7, 0.9, 1.1, 1.3])
FD3_77_V = np.array([1.817, 1.956, 2.871, 4.424, 6.755, 10.194, 19.972])   # crossover varpi+V
FD3_77_W = np.array([1.803, 1.942, 2.843, 4.383, 6.852, 11.942, 32.150])   # crossover varpi only
FD3_30_Y = np.array([0.0, 0.3, 0.5, 0.7])
FD3_30_FIG4 = np.array([3.616, 4.292, 5.098, 5.361])  # 2504.12200v2 Fig. 4 crossover 0-50%
FD3_30_BY_B = np.array([
    [1.422, 1.529, 1.729, 3.188],  # b = 2 fm
    [2.506, 2.920, 3.869, 5.164],  # b = 4 fm
    [3.773, 4.438, 5.176, 5.508],  # b = 6 fm
    [4.951, 5.695, 6.469, 6.039],  # b = 8 fm
])
# 8f. SMASH + HRG EOS (arXiv:2603.27521 Fig. 5, 3 GeV b=5 fm, pT > 0.7)
SMASH_30_Y = np.array([0.0, 0.444, 0.889, 1.249])
SMASH_30_PY = np.array([3.020, 3.119, 3.268, 3.514])


# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================
def build_cov(energies, data_dict, r_uncorr=0.020, r_alpha=0.019):
    """Block systematic covariance matrix across energies and |y| bins."""
    pts = []
    for ei, e in enumerate(energies):
        for y, val, st, sy in data_dict[e]:
            r_tot = sy / max(abs(val), 1e-6)
            r_unc = min(r_uncorr, r_tot)
            r_cor = math.sqrt(max(0.0, r_tot**2 - r_unc**2))
            pts.append((ei, e, y, val, st, r_unc * abs(val), r_cor * abs(val), sy))
    N = len(pts)
    C = np.zeros((N, N))
    for i in range(N):
        ei, _, _, val, st, su, sc, _ = pts[i]
        C[i, i] = st**2 + su**2 + sc**2
        for j in range(i + 1, N):
            ej, _, _, valj, _, _, scj, _ = pts[j]
            cov_ij = (sc * scj) if (ei == ej) else (r_alpha * abs(val)) * (r_alpha * abs(valj))
            C[i, j] = C[j, i] = cov_ij
    return pts, C


def fit_k2_from_cov(energies, pts, C, y_obs_override=None):
    """Joint GLS fit of P(E, y) = P0(E) * (1 + k2 * y^2) given prebuilt covariance C."""
    Ci = np.linalg.inv(C)
    y_obs = np.array([p[3] for p in pts]) if y_obs_override is None else np.asarray(y_obs_override)
    absy = np.array([p[2] for p in pts])
    eidx = np.array([p[0] for p in pts])
    nE = len(energies)

    def c2(params):
        P0 = params[:nE]
        k2 = params[nE]
        r = y_obs - P0[eidx] * (1.0 + k2 * absy**2)
        return float(r @ Ci @ r)

    init = [float(np.mean(y_obs[eidx == ei])) for ei in range(nE)] + [0.3]
    res = optimize.minimize(c2, init, method="BFGS")
    p_opt = res.x
    eh = 1e-5
    H = np.zeros((len(p_opt), len(p_opt)))
    for i in range(len(p_opt)):
        for j in range(i, len(p_opt)):
            ei = np.zeros_like(p_opt); ei[i] = eh
            ej = np.zeros_like(p_opt); ej[j] = eh
            H[i, j] = H[j, i] = (
                c2(p_opt + ei + ej) - c2(p_opt + ei - ej)
                - c2(p_opt - ei + ej) + c2(p_opt - ei - ej)
            ) / (4.0 * eh**2)
    cov_p = 2.0 * np.linalg.inv(H)
    res0 = optimize.minimize(lambda p: c2(np.append(p, 0.0)), init[:-1], method="BFGS")
    ndf = len(pts) - (nE + 1)
    return p_opt[nE], math.sqrt(cov_p[nE, nE]), res.fun, res0.fun, ndf, p_opt[:nE]


def fit_k2_gls(energies, data_dict, r_uncorr=0.020, r_alpha=0.019):
    pts, C = build_cov(energies, data_dict, r_uncorr=r_uncorr, r_alpha=r_alpha)
    return fit_k2_from_cov(energies, pts, C)


def fit_ku_gls(energies, data_dict, r_uncorr=0.020, r_alpha=0.019):
    """Joint GLS fit of P(E, u) = P0(E) * (1 + k_u * u^2) where u = |y| / y_beam."""
    pts, C = build_cov(energies, data_dict, r_uncorr=r_uncorr, r_alpha=r_alpha)
    Ci = np.linalg.inv(C)
    y_obs = np.array([p[3] for p in pts])
    u_val = np.array([p[2] / math.acosh(p[1] / (2.0 * M_N)) for p in pts])
    eidx = np.array([p[0] for p in pts])
    nE = len(energies)

    def c2(params):
        r = y_obs - params[:nE][eidx] * (1.0 + params[nE] * u_val**2)
        return float(r @ Ci @ r)

    init = [np.mean([p[3] for p in data_dict[e]]) for e in energies] + [0.0]
    res = optimize.minimize(c2, init, method="BFGS")
    res0 = optimize.minimize(lambda p: c2(np.append(p, 0.0)), init[:-1], method="BFGS")
    p_opt = res.x; eh = 1e-5
    H = np.zeros((len(p_opt), len(p_opt)))
    for i in range(len(p_opt)):
        for j in range(i, len(p_opt)):
            ei = np.zeros_like(p_opt); ei[i] = eh
            ej = np.zeros_like(p_opt); ej[j] = eh
            H[i, j] = H[j, i] = (
                c2(p_opt + ei + ej) - c2(p_opt + ei - ej)
                - c2(p_opt - ei + ej) + c2(p_opt - ei - ej)
            ) / (4.0 * eh**2)
    ku = p_opt[nE]
    kue = math.sqrt(2.0 * np.linalg.inv(H)[nE, nE])
    return ku, kue, res.fun, res0.fun, len(pts) - (nE + 1)


def R_ivanov(yh, T=0.120, r_t=0.0):
    """Exact boost distortion ratio of Ivanov Eq. (12) (2201.04527v2 / 2504.12200v2)
    relative to the covariant lab-frame isochronous Cooper-Frye integral (normalized at y_h=0)
    for fluid-frame time-space-to-spatial vorticity ratio r_t = tilde_varpi_{tx} / tilde_varpi_{zx}."""
    z = M_LAM / T
    hm = special.kn(3, z) / special.kn(2, z)
    pm = 1.0 / z
    ch = np.cosh(yh)
    sh = np.sinh(yh)
    th = np.tanh(yh)
    P_iv = (1.0 / 6.0) * (1.0 + 2.0 * (hm * ch - pm / ch)) * (ch - sh * r_t)
    P_iv_0 = (1.0 / 6.0) * (1.0 + 2.0 * (hm - pm))
    P_ex = 0.5 * ((hm - pm) + pm * th * r_t)
    P_ex_0 = 0.5 * (hm - pm)
    return (P_iv / P_iv_0) / (P_ex / P_ex_0)


def mean_pt_star_acc(y_abs, T_eff=0.28):
    """Exact mean pT and kinematic pT floor under STAR |eta_Lam| < 1.5, 0.5 < pT < 6.0."""
    sh_cut = math.sinh(1.5)
    sh_y = math.sinh(y_abs)
    pT_floor = max(0.5, M_LAM * sh_y / math.sqrt(sh_cut**2 - sh_y**2))
    pt = np.linspace(pT_floor, 6.0, 2000)
    mT = np.hypot(M_LAM, pt)
    w = pt * np.exp(-mT / T_eff)
    return float(np.sum(w * pt) / np.sum(w)), pT_floor


def boost_z(yf):
    ch, sh = math.cosh(yf), math.sinh(yf)
    return np.array([[ch, 0.0, 0.0, sh],
                     [0.0, 1.0, 0.0, 0.0],
                     [0.0, 0.0, 1.0, 0.0],
                     [sh, 0.0, 0.0, ch]])


# ==============================================================================
# SECTION 1: BENCHMARK REPRODUCTIONS (PUBLISHED NUMBERS FIRST)
# ==============================================================================
print("=" * 78)
print("SECTION 1: PUBLISHED BENCHMARK REPRODUCTIONS")
print("=" * 78)

# 1A. STAR BES-II combined Lambda(|y|) linear slope (2611.03044: b = 0.498 +- 0.103)
bins_lam = {0: [], 1: [], 2: [], 3: []}
for e in [7.7, 9.2, 11.5, 14.6, 17.3]:
    for idx, (y, val, st, sy) in enumerate(BES2_LAM_Y[e]):
        bins_lam[idx].append((y, val, math.hypot(st, sy)))
yc_l, vc_l, ec_l = [], [], []
for idx in range(4):
    arr = np.array(bins_lam[idx])
    w = 1.0 / arr[:, 2]**2
    yc_l.append(np.sum(w * arr[:, 0]) / np.sum(w))
    vc_l.append(np.sum(w * arr[:, 1]) / np.sum(w))
    ec_l.append(math.sqrt(1.0 / np.sum(w)))
yc_l, vc_l, ec_l = map(np.array, (yc_l, vc_l, ec_l))
X_l = np.column_stack([np.ones_like(yc_l), yc_l])
W_l = np.diag(1.0 / ec_l**2)
cov_l = np.linalg.inv(X_l.T @ W_l @ X_l)
beta_l = cov_l @ (X_l.T @ W_l @ vc_l)
b_lam, b_lam_e = beta_l[1], math.sqrt(cov_l[1, 1])
print(f"[Benchmark 1A] STAR BES-II Lambda slope : b = {b_lam:.4f} +- {b_lam_e:.4f} (published 2611.03044: 0.498 +- 0.103)")
assert abs(b_lam - 0.498) < 0.002 and abs(b_lam_e - 0.103) < 0.002

# 1B. STAR BES-II Xi(|y|) direct & indirect linear slopes (2611.03237v1: 0.07+-0.70, 0.71+-0.44)
for lbl, ddict, pub_b, pub_e in [
    ("Xi Direct",   XI_DIR, 0.07, 0.70),
    ("Xi Indirect", XI_IND, 0.71, 0.44),
]:
    bins_x = {0: [], 1: [], 2: [], 3: []}
    for e, pts in ddict.items():
        for idx, (y, val, st, sy) in enumerate(pts):
            bins_x[idx].append((y, val, math.hypot(st, sy)))
    yx, vx, ex = [], [], []
    for idx in range(4):
        arr = np.array(bins_x[idx])
        w = 1.0 / arr[:, 2]**2
        yx.append(np.sum(w * arr[:, 0]) / np.sum(w))
        vx.append(np.sum(w * arr[:, 1]) / np.sum(w))
        ex.append(math.sqrt(1.0 / np.sum(w)))
    yx, vx, ex = map(np.array, (yx, vx, ex))
    Xx = np.column_stack([np.ones_like(yx), yx])
    Wx = np.diag(1.0 / ex**2)
    cov_x = np.linalg.inv(Xx.T @ Wx @ Xx)
    betax = cov_x @ (Xx.T @ Wx @ vx)
    bx, bxe = betax[1], math.sqrt(cov_x[1, 1])
    print(f"[Benchmark 1B] STAR BES-II {lbl:11s}: b = {bx:.3f} +- {bxe:.3f} (published 2611.03237v1: {pub_b:.2f} +- {pub_e:.2f})")
    assert abs(bx - pub_b) < 0.01 and abs(bxe - pub_e) < 0.01

# 1C. Ivanov 2504.12200v2 Fig. 4 unweighted Eq. (28) reproduction from Fig. 3 b=2,4,6,8 fm
b_arr = np.array([2.0, 4.0, 6.0, 8.0])
fd3_unw_repro = (b_arr @ FD3_30_BY_B) / np.sum(b_arr)
max_diff_fd3 = np.max(np.abs(fd3_unw_repro - FD3_30_FIG4))
print(f"[Benchmark 1C] 3FD 3 GeV Eq.(28) repro  : {np.round(fd3_unw_repro, 3)} vs Fig.4 {FD3_30_FIG4} (max diff={max_diff_fd3:.3f}%)")
assert max_diff_fd3 < 0.15


# ==============================================================================
# SECTION 2: CORRELATED-GLS CURVATURE, NON-PARAMETRIC RATIOS & WORLD k_u DROP
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 2: CORRELATED-GLS CURVATURE, NON-PARAMETRIC RATIOS & SCALED k_u")
print("=" * 78)

es5 = [7.7, 9.2, 11.5, 14.6, 17.3]
k2_raw, k2_raw_e, c2_raw, c2_flat, ndf5, p0_raw = fit_k2_gls(es5, BES2_LAM_Y, r_uncorr=0.020)
z_raw = math.sqrt(c2_flat - c2_raw)
print(f"BES-II (7.7-17.3, r_unc=2.0%): k2 = {k2_raw:+.4f} +- {k2_raw_e:.4f}, "
      f"chi2/ndf = {c2_raw:.2f}/{ndf5} vs flat {c2_flat:.2f}/{ndf5+1}, dchi2 = {c2_flat-c2_raw:.2f} ({z_raw:.2f} sigma)")
assert abs(k2_raw - 0.4049) < 0.002 and z_raw > 6.7

for ru in [0.0, 0.020, 0.035]:
    k2_t, k2_te, c2_t, c2_f, _, _ = fit_k2_gls(es5, BES2_LAM_Y, r_uncorr=ru)
    zt = math.sqrt(c2_f - c2_t)
    print(f"  Sensitivity r_unc={ru*100:3.1f}%: k2 = {k2_t:+.4f} +- {k2_te:.4f} ({zt:.2f} sigma)")
    assert zt > 6.2

pts5, C5 = build_cov(es5, BES2_LAM_Y, r_uncorr=0.020)
Ci5 = np.linalg.inv(C5)
y_obs5 = np.array([p[3] for p in pts5])
absy5 = np.array([p[2] for p in pts5])
eidx5 = np.array([p[0] for p in pts5])
res_lin = optimize.minimize(
    lambda p: float((y_obs5 - p[:5][eidx5] * (1.0 + p[5] * absy5)) @ Ci5 @ (y_obs5 - p[:5][eidx5] * (1.0 + p[5] * absy5))),
    list(p0_raw) + [0.4], method="BFGS"
)
res_cosh = optimize.minimize(
    lambda p: float((y_obs5 - p[:5][eidx5] * np.cosh(p[5] * absy5)) @ Ci5 @ (y_obs5 - p[:5][eidx5] * np.cosh(p[5] * absy5))),
    list(p0_raw) + [0.85], method="BFGS"
)
print(f"  Functional form comparison (ndf=13): quad chi2={c2_raw:.2f}, cosh chi2={res_cosh.fun:.2f} (alpha={abs(res_cosh.x[5]):.3f}), linear-cusp chi2={res_lin.fun:.2f}")
assert c2_raw < res_lin.fun - 2.0

# Model-independent (non-parametric) bin-to-bin ratios P(bin k) / P(bin 0)
def fit_nonparam_ratios(energies, data_dict, C_override=None, y_override=None):
    pts, C = build_cov(energies, data_dict, r_uncorr=0.020)
    if C_override is not None:
        C = C_override
    Ci = np.linalg.inv(C)
    y_obs = np.array([p[3] for p in pts]) if y_override is None else np.asarray(y_override)
    eidx = np.array([p[0] for p in pts])
    bidx = []
    for e in energies:
        bidx.extend(range(len(data_dict[e])))
    bidx = np.array(bidx)
    nE = len(energies)
    def c2(params):
        P0 = params[:nE]
        R = np.array([1.0, params[nE], params[nE + 1], params[nE + 2]])
        r = y_obs - P0[eidx] * R[bidx]
        return float(r @ Ci @ r)
    init = [data_dict[e][0][1] for e in energies] + [1.1, 1.3, 1.6]
    res = optimize.minimize(c2, init, method="BFGS")
    p_opt = res.x; eh = 1e-5
    H = np.zeros((len(p_opt), len(p_opt)))
    for i in range(len(p_opt)):
        for j in range(i, len(p_opt)):
            ei = np.zeros_like(p_opt); ei[i] = eh
            ej = np.zeros_like(p_opt); ej[j] = eh
            H[i, j] = H[j, i] = (c2(p_opt + ei + ej) - c2(p_opt + ei - ej)
                                 - c2(p_opt - ei + ej) + c2(p_opt - ei - ej)) / (4.0 * eh**2)
    cov_p = 2.0 * np.linalg.inv(H)
    return p_opt[nE:], np.sqrt(np.diag(cov_p)[nE:]), res.fun, len(pts) - len(p_opt)

R_raw, Re_raw, c2_np_raw, ndf_np = fit_nonparam_ratios(es5, BES2_LAM_Y)
bin_ys = [float(np.mean([BES2_LAM_Y[e][k][0] for e in es5 if len(BES2_LAM_Y[e]) > k])) for k in range(4)]
print(f"Non-parametric BES-II bin ratios R_k = P(bin k)/P(bin 0, <|y|>={bin_ys[0]:.3f}) (raw chi2/ndf={c2_np_raw:.2f}/{ndf_np}):")
for k in range(1, 4):
    z1 = (R_raw[k - 1] - 1.0) / Re_raw[k - 1]
    lo95 = R_raw[k - 1] - 1.6449 * Re_raw[k - 1]
    print(f"  bin {k} (<|y|>={bin_ys[k]:.3f}): RAW R_{k}/0 = {R_raw[k-1]:.3f} +- {Re_raw[k-1]:.3f} ({z1:+.2f} sig > 1, 95% 1-sided lo > {lo95:.3f})")
assert R_raw[1] - 1.6449 * Re_raw[1] > 1.20 and R_raw[2] - 1.6449 * Re_raw[2] > 1.30

# World dataset (7 BES energies + FXT 2.55 & 3.0 GeV)
ALL_Y = dict(BES2_LAM_Y)
ALL_Y[19.6] = STAR_196_Y
ALL_Y[27.0] = STAR_270_Y
ALL_Y[3.0] = [(abs(y), v, st, sy) for y, v, st, sy in STAR_30_Y]
ALL_Y[2.55] = HADES_255_Y

k2_7, k2_7e, c2_7, c2_7f, ndf7, _ = fit_k2_gls(es5 + [19.6, 27.0], ALL_Y)
print(f"All 7 BES energies (7.7-27.0): k2 = {k2_7:+.4f} +- {k2_7e:.4f} ({math.sqrt(c2_7f-c2_7):.2f} sigma, chi2/ndf={c2_7:.2f}/{ndf7})")
assert math.sqrt(c2_7f - c2_7) > 6.5

# Scaled-rapidity curvature k_u = k2 * y_beam^2 (honest distinction: drop in k_u vs. sign inversion)
ku_had, ku_had_e, c2_had, c2_had0, _ = fit_ku_gls([2.55], ALL_Y)
ku_s3,  ku_s3_e,  c2_s3,  c2_s30,  _ = fit_ku_gls([3.0], ALL_Y)
ku_fxt, ku_fxt_e, c2_fxt, c2_fxt0, ndf_fxt = fit_ku_gls([2.55, 3.0], ALL_Y)
k2_fxt, k2_fxt_e, _, _, _, _ = fit_k2_gls([2.55, 3.0], ALL_Y)
ku_bes, ku_bes_e, c2_besu, c2_besu0, ndf_besu = fit_ku_gls(es5, ALL_Y)
ku_7e,  ku_7e_e,  _, _, _ = fit_ku_gls(es5 + [19.6, 27.0], ALL_Y)

z_fxt_wald = ku_fxt / ku_fxt_e
z_fxt_lr = math.sqrt(max(0.0, c2_fxt0 - c2_fxt))
dku = ku_bes - ku_fxt
dku_e = math.hypot(ku_bes_e, ku_fxt_e)
z_drop = dku / dku_e
dku_au = ku_bes - ku_s3
dku_au_e = math.hypot(ku_bes_e, ku_s3_e)
z_drop_au = dku_au / dku_au_e
print(f"HADES 2.55 GeV Ag+Ag alone   : k_u = {ku_had:+.3f} +- {ku_had_e:.3f} (Wald {ku_had/ku_had_e:+.2f} sig from 0)")
print(f"STAR 3.0 GeV Au+Au alone     : k_u = {ku_s3:+.3f} +- {ku_s3_e:.3f} (Wald {ku_s3/ku_s3_e:+.2f} sig from 0)")
print(f"FXT (2.55+3.0 GeV, u<=0.86)  : k2 = {k2_fxt:+.3f} +- {k2_fxt_e:.3f}, k_u = {ku_fxt:+.3f} +- {ku_fxt_e:.3f} "
      f"(only {abs(z_fxt_wald):.2f} sig Wald / {z_fxt_lr:.2f} sig LR from 0 -> consistent with flat!)")
print(f"BES-II (7.7-17.3, u<=0.52)   : k_u = {ku_bes:+.3f} +- {ku_bes_e:.3f} (LR {math.sqrt(c2_besu0-c2_besu):.2f} sig > 0)")
print(f"BES 7-E (7.7-27.0)           : k_u = {ku_7e:+.3f} +- {ku_7e_e:.3f}")
print(f"Curvature drop BES-II vs FXT : Delta k_u = {dku:+.2f} +- {dku_e:.2f} ({z_drop:.2f} sigma; Au+Au-only 3 GeV: {dku_au:+.2f} +- {dku_au_e:.2f}, {z_drop_au:.2f} sigma)")
assert abs(z_fxt_wald) < 1.6 and z_drop > 5.0 and z_drop_au > 3.8

xi_k2 = {}
for lbl, ddict in [("Xi Direct (7.7-27)", XI_DIR), ("Xi Indirect (7.7-27)", XI_IND)]:
    k2x, k2xe, c2x, c2x0, ndfx, _ = fit_k2_gls([7.7, 9.2, 11.5, 14.6, 17.3, 19.6, 27.0], ddict, r_uncorr=0.05)
    xi_k2[lbl] = (k2x, k2xe)
    print(f"GLS {lbl:21s}    : k2 = {k2x:+.3f} +- {k2xe:.3f} (chi2/ndf={c2x:.2f}/{ndfx})")

# 2B. Complete 200 GeV STAR anchor (1805.04400 Fig. 7 / HEPData ins1672785) in 2.55-200 GeV world table
def eta_to_mean_y(eta_val, T_eff=0.35, pmin=0.5, pmax=6.0):
    """Thermal-weighted mean rapidity <y>(eta) for Lambda over pmin < pT < pmax."""
    pt = np.linspace(pmin, pmax, 2000)
    mT = np.hypot(M_LAM, pt)
    w = pt * np.exp(-mT / T_eff)
    return float(np.sum(w * np.arcsinh((pt / mT) * math.sinh(eta_val))) / np.sum(w))

STAR_200_Y_LLBAR = {
    (200.0, sp): [(eta_to_mean_y(eta, T_eff=0.35), v, st, sy) for eta, v, st, sy in STAR_200_ETA_LLBAR[(200.0, sp)]]
    for sp in ("L", "Lbar")
}
y200_mapped = [row[0] for row in STAR_200_Y_LLBAR[(200.0, "L")]]
print("STAR 200 GeV thermal <y>(eta) [T_eff=0.35 GeV]: " + ", ".join(f"{e:+.2f}->{ym:+.3f}" for (e,_,_,_), ym in zip(STAR_200_ETA_LLBAR[(200.0, "L")], y200_mapped)))
assert abs(y200_mapped[0] - (-0.498)) < 0.002 and abs(y200_mapped[1] - (-0.163)) < 0.002 and abs(y200_mapped[2] - 0.177) < 0.002 and abs(y200_mapped[3] - 0.506) < 0.002
yb_200 = math.acosh(200.0 / (2.0 * M_N))

def fit_200_combined_gls(ds_200, r_cor_ep=0.25):
    """Correlated-GLS fit of P_s(y) = P0_s * (1 + k2 * y^2) over Lambda & AntiLambda at 200 GeV."""
    pts = []
    for si, sp in enumerate(("L", "Lbar")):
        for xval, v, st, sy in ds_200[(200.0, sp)]:
            pts.append((si, abs(xval), v, st, sy))
    N = len(pts); C = np.zeros((N, N))
    for i in range(N):
        _, _, v, st, sy = pts[i]; rc = min(r_cor_ep, sy / v)
        C[i, i] = st**2 + sy**2
        for j in range(i + 1, N):
            _, _, vj, _, syj = pts[j]; rcj = min(r_cor_ep, syj / vj)
            C[i, j] = C[j, i] = (rc * v) * (rcj * vj)
    Ci = np.linalg.inv(C)
    y_obs = np.array([p[2] for p in pts]); ax = np.array([p[1] for p in pts]); s_idx = np.array([p[0] for p in pts])
    def c2(params):
        r = y_obs - params[:2][s_idx] * (1.0 + params[2] * ax**2)
        return float(r @ Ci @ r)
    res = optimize.minimize(c2, [0.25, 0.25, 0.0], method="BFGS")
    p_opt = res.x; eh = 1e-5; H = np.zeros((3, 3))
    for i in range(3):
        for j in range(i, 3):
            ei = np.zeros(3); ei[i] = eh; ej = np.zeros(3); ej[j] = eh
            H[i, j] = H[j, i] = (c2(p_opt+ei+ej)-c2(p_opt+ei-ej)-c2(p_opt-ei+ej)+c2(p_opt-ei-ej))/(4*eh**2)
    cov_p = 2.0 * np.linalg.inv(H)
    return p_opt[2], math.sqrt(cov_p[2, 2]), res.fun, N - 3

k2_200c, k2_200ce, c2_200c, ndf_200c = fit_200_combined_gls(STAR_200_Y_LLBAR, r_cor_ep=0.25)
k2_200c_lo, k2_200ce_lo, _, _ = fit_200_combined_gls(STAR_200_Y_LLBAR, r_cor_ep=0.02)
k2_200c_hi, k2_200ce_hi, _, _ = fit_200_combined_gls(STAR_200_Y_LLBAR, r_cor_ep=0.35)
keta_200c, keta_200ce, _, _ = fit_200_combined_gls(STAR_200_ETA_LLBAR, r_cor_ep=0.25)
ku_200c, ku_200ce = k2_200c * yb_200**2, k2_200ce * yb_200**2
print(f"STAR 200 GeV (L+Lb, |eta|<1, |y|<=0.506, u<=0.094): k2 = {k2_200c:+.3f} +- {k2_200ce:.3f} "
      f"(k_eta = {keta_200c:+.3f} +- {keta_200ce:.3f}), k_u = {ku_200c:+.1f} +- {ku_200ce:.1f} (chi2/ndf={c2_200c:.2f}/{ndf_200c})")
print(f"  200 GeV r_cor sensitivity: r_cor=2% -> k2={k2_200c_lo:+.3f}+-{k2_200ce_lo:.3f}, r_cor=35% -> k2={k2_200c_hi:+.3f}+-{k2_200ce_hi:.3f}")
assert abs(k2_200c - (-0.389)) < 0.005 and abs(k2_200ce - 1.100) < 0.01 and abs(ku_200c - (-11.2)) < 0.2
assert abs(keta_200c - (-0.192)) < 0.005 and abs(k2_200c_lo - (-0.516)) < 0.005 and abs(k2_200c_hi - (-0.385)) < 0.005

# 2C. Experimental Lambda - AntiLambda Rapidity-Curvature Splitting Constraint on SHE (partial_x(mu_B/T))
#     Verify folding consistency of unfolded HEPData ins2659670 Table 5 with STAR_196_Y / STAR_270_Y
def fold_signed_bins(rows):
    by_ay = {}
    for y, v, st, sy in rows:
        by_ay.setdefault(round(abs(y), 4), []).append((v, st, sy))
    out = []
    for ay in sorted(by_ay):
        arr = by_ay[ay]; ws = [1.0 / s[1]**2 for s in arr]
        out.append((ay, sum(w * s[0] for w, s in zip(ws, arr)) / sum(ws),
                    1.0 / math.sqrt(sum(ws)), sum(w * s[2] for w, s in zip(ws, arr)) / sum(ws)))
    return out

for e_chk, ref_tbl in [(19.6, STAR_196_Y), (27.0, STAR_270_Y)]:
    fld = fold_signed_bins(STAR_196_270_LLBAR_Y[(e_chk, "L")])
    for (ay1, v1, st1, _), (ay2, v2, st2, _) in zip(fld, ref_tbl):
        assert abs(ay1 - ay2) < 1e-4 and abs(v1 - v2) < 1e-4 and abs(st1 - st2) < 1e-4

def fit_L_Lbar_splitting(datasets, energies, use_folded=False, r_alpha=0.019, r_ep=0.010, extra_cor_frac=0.0):
    """Joint correlated-GLS fit of P_L(E,y)=P0_{E,L}(1+k2_L y^2) and P_Lb(E,y)=P0_{E,Lb}(1+k2_Lb y^2).
    Common multiplicative scale systematics (alpha_Lam across all bins/species/energies, R_EP per energy
    across both species) cancel identically in the relative curvatures k2_L, k2_Lb and Delta_k2."""
    pts = []
    for ei, e in enumerate(energies):
        for si, sp in enumerate(("L", "Lbar")):
            rows = fold_signed_bins(datasets[(e, sp)]) if use_folded else [(abs(y), v, st, sy) for y, v, st, sy in datasets[(e, sp)]]
            for ay, v, st, sy in rows:
                pts.append((ei, e, si, ay, v, st, sy))
    N = len(pts); C = np.zeros((N, N))
    for i in range(N):
        ei, _, si, _, v, st, sy = pts[i]
        rt = sy / max(abs(v), 1e-6); ra = min(r_alpha, rt)
        rep = min(r_ep, math.sqrt(max(0.0, rt**2 - ra**2)))
        rrem = math.sqrt(max(0.0, rt**2 - ra**2 - rep**2))
        rcsp = extra_cor_frac * rrem
        C[i, i] = st**2 + sy**2
        for j in range(i + 1, N):
            ej, _, sj, _, vj, _, syj = pts[j]
            rtj = syj / max(abs(vj), 1e-6); raj = min(r_alpha, rtj)
            repj = min(r_ep, math.sqrt(max(0.0, rtj**2 - raj**2)))
            rremj = math.sqrt(max(0.0, rtj**2 - raj**2 - repj**2))
            rcspj = extra_cor_frac * rremj
            cov_ij = (ra * abs(v)) * (raj * abs(vj))
            if ei == ej:
                cov_ij += (rep * abs(v)) * (repj * abs(vj))
                if si == sj:
                    cov_ij += (rcsp * abs(v)) * (rcspj * abs(vj))
            C[i, j] = C[j, i] = cov_ij
    Ci = np.linalg.inv(C)
    y_obs = np.array([p[4] for p in pts]); ay_arr = np.array([p[3] for p in pts])
    nE = len(energies); p_idx = np.array([2 * p[0] + p[2] for p in pts]); s_idx = np.array([p[2] for p in pts])
    def c2(params):
        r = y_obs - params[:2 * nE][p_idx] * (1.0 + params[2 * nE:][s_idx] * ay_arr**2)
        return float(r @ Ci @ r)
    init = [float(np.mean(y_obs[p_idx == k])) for k in range(2 * nE)] + [0.1, 0.0]
    res = optimize.minimize(c2, init, method="BFGS")
    p_opt = res.x; eh = 1e-5; H = np.zeros((len(p_opt), len(p_opt)))
    for i in range(len(p_opt)):
        for j in range(i, len(p_opt)):
            ei_v = np.zeros_like(p_opt); ei_v[i] = eh; ej_v = np.zeros_like(p_opt); ej_v[j] = eh
            H[i, j] = H[j, i] = (c2(p_opt+ei_v+ej_v)-c2(p_opt+ei_v-ej_v)-c2(p_opt-ei_v+ej_v)+c2(p_opt-ei_v-ej_v))/(4*eh**2)
    cov_p = 2.0 * np.linalg.inv(H)
    iL, iB = 2 * nE, 2 * nE + 1
    kL, kLe = p_opt[iL], math.sqrt(cov_p[iL, iL])
    kB, kBe = p_opt[iB], math.sqrt(cov_p[iB, iB])
    dk = kL - kB; dke = math.sqrt(cov_p[iL, iL] + cov_p[iB, iB] - 2.0 * cov_p[iL, iB])
    rho_LB = cov_p[iL, iB] / (kLe * kBe)
    return (kL, kLe), (kB, kBe), (dk, dke), rho_LB, res.fun, N - len(p_opt)

print("\n[Lambda - AntiLambda Rapidity-Curvature Splitting (SHE Constraint) from STAR HEPData]")
(kL19, kL19e), (kB19, kB19e), (dk19, dk19e), _, c2_19s, ndf_19s = fit_L_Lbar_splitting(STAR_196_270_LLBAR_Y, [19.6])
(kL27, kL27e), (kB27, kB27e), (dk27, dk27e), _, c2_27s, ndf_27s = fit_L_Lbar_splitting(STAR_196_270_LLBAR_Y, [27.0])
(kL1927, kL1927e), (kB1927, kB1927e), (dk1927, dk1927e), rho1927, c2_1927s, ndf_1927s = fit_L_Lbar_splitting(STAR_196_270_LLBAR_Y, [19.6, 27.0])
_, _, (dk1927_cor, dk1927_core), _, _, _ = fit_L_Lbar_splitting(STAR_196_270_LLBAR_Y, [19.6, 27.0], extra_cor_frac=1.0)
_, _, (dk1927_fld, dk1927_flde), _, _, _ = fit_L_Lbar_splitting(STAR_196_270_LLBAR_Y, [19.6, 27.0], use_folded=True)
(kL200, kL200e), (kB200, kB200e), (dk200, dk200e), _, c2_200s, ndf_200s = fit_L_Lbar_splitting(STAR_200_Y_LLBAR, [200.0], r_alpha=0.02, r_ep=0.25)
(_, _), (_, _), (dk200_eta, dk200_etae), _, _, _ = fit_L_Lbar_splitting(STAR_200_ETA_LLBAR, [200.0], r_alpha=0.02, r_ep=0.25)

k2_she_1927, k2_she_1927e = 0.5 * dk1927, 0.5 * dk1927e
k2_she_ul95 = k2_she_1927 + 1.6449 * k2_she_1927e
k2_she_ci95 = (k2_she_1927 - 1.9600 * k2_she_1927e, k2_she_1927 + 1.9600 * k2_she_1927e)
z_she_vs_bes2 = (2.0 * k2_raw - dk1927) / math.hypot(dk1927e, 2.0 * k2_raw_e)
z_she_vs_7efix = (2.0 * k2_7 - dk1927) / dk1927e

print(f"  STAR 19.6 GeV (2305.08705 T5, 20 bins): k2_L={kL19:+.3f}+-{kL19e:.3f}, k2_Lb={kB19:+.3f}+-{kB19e:.3f} | Delta_k2={dk19:+.3f}+-{dk19e:.3f} (chi2/ndf={c2_19s:.2f}/{ndf_19s})")
print(f"  STAR 27.0 GeV (2305.08705 T5, 16 bins): k2_L={kL27:+.3f}+-{kL27e:.3f}, k2_Lb={kB27:+.3f}+-{kB27e:.3f} | Delta_k2={dk27:+.3f}+-{dk27e:.3f} (chi2/ndf={c2_27s:.2f}/{ndf_27s})")
print(f"  STAR 19.6+27  (36 bins, rho_LB={rho1927:+.3f}): k2_L={kL1927:+.3f}+-{kL1927e:.3f}, k2_Lb={kB1927:+.3f}+-{kB1927e:.3f} | Delta_k2={dk1927:+.3f}+-{dk1927e:.3f} ({dk1927/dk1927e:+.2f} sig, chi2/ndf={c2_1927s:.2f}/{ndf_1927s})")
print(f"    (Sensitivity: all-sys-corr Delta_k2={dk1927_cor:+.3f}+-{dk1927_core:.3f}; folded Delta_k2={dk1927_fld:+.3f}+-{dk1927_flde:.3f})")
print(f"  STAR 200 GeV  (1805.04400 F7,  8 bins): k2_L={kL200:+.3f}+-{kL200e:.3f}, k2_Lb={kB200:+.3f}+-{kB200e:.3f} | Delta_k2={dk200:+.3f}+-{dk200e:.3f} (eta-space {dk200_eta:+.3f}+-{dk200_etae:.3f})")
print(f"  Empirical 19.6-27 GeV SHE curvature: k2_SHE = {k2_she_1927:+.3f} +- {k2_she_1927e:.3f} "
      f"(95% CI [{k2_she_ci95[0]:+.3f}, {k2_she_ci95[1]:+.3f}], 1-sided 95% UL < {k2_she_ul95:+.3f}; "
      f"vs pure-SHE BES-II: {z_she_vs_bes2:.2f} sig, vs fixed 7-E: {z_she_vs_7efix:.2f} sig)")
assert abs(dk1927 - 0.163) < 0.003 and abs(dk1927e - 0.282) < 0.003 and abs(rho1927) < 1e-3
assert abs(k2_she_ul95 - 0.313) < 0.005 and abs(dk200 - 0.726) < 0.01
assert abs(z_she_vs_bes2 - 2.08) < 0.02 and abs(z_she_vs_7efix - 1.94) < 0.02
assert abs(dk19 - 0.039) < 0.003 and abs(dk27 - 0.927) < 0.003

# Per-energy k_u at 19.6 and 27.0 GeV (for complete 2.55-200 GeV world table)
yb_196 = math.acosh(19.6 / (2.0 * M_N)); yb_270 = math.acosh(27.0 / (2.0 * M_N))
ku_196, ku_196e = kL19 * yb_196**2, kL19e * yb_196**2
ku_270, ku_270e = kL27 * yb_270**2, kL27e * yb_270**2
print(f"  Scaled-rapidity k_u (19.6, 27.0 GeV Lambda): 19.6 GeV = {ku_196:+.2f} +- {ku_196e:.2f}, 27.0 GeV = {ku_270:+.2f} +- {ku_270e:.2f}")
assert abs(ku_196 - 0.79) < 0.02 and abs(ku_270 - 7.68) < 0.05


# ==============================================================================
# SECTION 3: SIX KINEMATIC/FEED-DOWN EFFECTS + EXACT SIP & SHE GRADIENT ANALYSIS
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3: SIX KINEMATIC/FEED-DOWN EFFECTS + SIP & SHE GRADIENT ANALYSIS")
print("=" * 78)

# 3.1 Effect 1: STAR |eta| < 1.5 acceptance + measured dP/dpT (2611.03237v1 Fig. 7)
#     with FULL correlated slope-uncertainty covariance across |y| bins per energy
pt_base, _ = mean_pt_star_acc(0.1934)
pt_091, pf_091 = mean_pt_star_acc(0.908)
pt_119, pf_119 = mean_pt_star_acc(1.193)
print(f"[Effect 1: Acceptance] pT_floor(|y|=0.908)={pf_091:.3f}, (|y|=1.193)={pf_119:.3f} GeV/c; "
      f"Delta<pT> = +{pt_091-pt_base:.3f} (0.908), +{pt_119-pt_base:.3f} GeV/c (1.193)")
assert abs(pf_119 - 1.103) < 0.005

dp_dpt = {}
for e in es5:
    pts = BES2_LAM_PT[e]
    x = np.array([p[0] for p in pts]); y = np.array([p[1] for p in pts])
    st = np.array([p[2] for p in pts]); sy = np.array([p[3] for p in pts])
    n = len(x); C = np.zeros((n, n))
    for i in range(n):
        rt = sy[i] / y[i]; ru = min(0.02, rt); rc = math.sqrt(max(0.0, rt**2 - ru**2))
        C[i, i] = st[i]**2 + (ru * y[i])**2 + (rc * y[i])**2
        for j in range(i + 1, n):
            rtj = sy[j] / y[j]; ruj = min(0.02, rtj); rcj = math.sqrt(max(0.0, rtj**2 - ruj**2))
            C[i, j] = C[j, i] = (rc * y[i]) * (rcj * y[j])
    Ci = np.linalg.inv(C)
    X = np.column_stack([np.ones(n), x])
    cov_b = np.linalg.inv(X.T @ Ci @ X)
    beta = cov_b @ (X.T @ Ci @ y)
    dp_dpt[e] = (float(beta[1]), math.sqrt(cov_b[1, 1]))

dpt5 = np.array([mean_pt_star_acc(p[2])[0] - pt_base for p in pts5])
y_acc_corr = np.array([p[3] - dp_dpt[p[1]][0] * dpt5[i] for i, p in enumerate(pts5)])
C5_ac = C5.copy()
for i in range(len(pts5)):
    for j in range(len(pts5)):
        if pts5[i][0] == pts5[j][0]:
            sle = dp_dpt[pts5[i][1]][1]
            C5_ac[i, j] += (sle**2) * dpt5[i] * dpt5[j]

# Per-energy acceptance shift breakdown (explicitly noting positive central dP/dpT at 14.6 & 17.3 GeV!)
for e in es5:
    sl, sle = dp_dpt[e]
    ptse, Ce = build_cov([e], BES2_LAM_Y, r_uncorr=0.020)
    k2e_r, k2e_re, _, _, _, _ = fit_k2_from_cov([e], ptse, Ce)
    dpte = np.array([mean_pt_star_acc(p[2])[0] - pt_base for p in ptse])
    y_ac_e = np.array([p[3] - sl * dpte[i] for i, p in enumerate(ptse)])
    Ce_ac = Ce + (sle**2) * np.outer(dpte, dpte)
    k2e_a, k2e_ae, _, _, _, _ = fit_k2_from_cov([e], ptse, Ce_ac, y_ac_e)
    print(f"  STAR {e:4.1f} GeV: dP/dpT={sl:+.4f}+-{sle:.4f} ({sl/sle:+.2f} sig) | "
          f"k2_raw={k2e_r:+.3f}+-{k2e_re:.3f} -> k2_acc={k2e_a:+.3f}+-{k2e_ae:.3f} (acc shift {k2e_r-k2e_a:+.4f})")

k2_ac, k2_ac_e, c2_ac, c2_acf, ndf_ac, p0_ac = fit_k2_from_cov(es5, pts5, C5_ac, y_acc_corr)
z_ac = math.sqrt(c2_acf - c2_ac)
print(f"  Combined acceptance-corrected BES-II (corr slope cov): k2 = {k2_ac:+.4f} +- {k2_ac_e:.4f} (dchi2={c2_acf-c2_ac:.2f}, {z_ac:.2f} sigma)")
assert k2_ac > k2_raw and z_ac > 7.0

# Acceptance-corrected non-parametric bin ratios
R_ac, Re_ac, c2_np_ac, _ = fit_nonparam_ratios(es5, BES2_LAM_Y, C_override=C5_ac, y_override=y_acc_corr)
print(f"  Acceptance-corrected non-parametric bin ratios (chi2/ndf={c2_np_ac:.2f}/{ndf_np}):")
for k in range(1, 4):
    z1 = (R_ac[k - 1] - 1.0) / Re_ac[k - 1]
    lo95 = R_ac[k - 1] - 1.6449 * Re_ac[k - 1]
    print(f"    bin {k} (<|y|>={bin_ys[k]:.3f}): ACC R_{k}/0 = {R_ac[k-1]:.3f} +- {Re_ac[k-1]:.3f} ({z1:+.2f} sig > 1, 95% 1-sided lo > {lo95:.3f})")

# Worst-case stress test: shift all five dP/dpT upward by +1 sigma and +2 sigma simultaneously
for nsig in [1.0, 2.0]:
    y_st = np.array([p[3] - (dp_dpt[p[1]][0] + nsig * dp_dpt[p[1]][1]) * dpt5[i] for i, p in enumerate(pts5)])
    k2_s, k2_se, c2_s, c2_sf, _, _ = fit_k2_from_cov(es5, pts5, C5, y_st)
    print(f"  Acceptance stress test (all dP/dpT +{nsig:.0f} sigma): k2 = {k2_s:+.4f} +- {k2_se:.4f} ({math.sqrt(c2_sf-c2_s):.2f} sigma)")
    assert math.sqrt(c2_sf - c2_s) > 6.5

# 3.2 Effect 2: Blast-wave pT-coupled feed-down shift (1 + delta_L(pT)) at 7.7 & 14.6 GeV
rng = np.random.default_rng(2026)
def bw_sample_dau_pt(mP, mD, mX, Tkin, beta_avg, N=80000):
    p_grid = np.linspace(0.01, 6.0, 600)
    mT_g = np.hypot(mP, p_grid)
    r_g = np.linspace(0.02, 0.98, 25)
    rho = np.arctanh(np.minimum(1.5 * beta_avg * r_g, 0.95))
    pdf = np.zeros_like(p_grid)
    for rg, rh in zip(r_g, rho):
        pdf += rg * p_grid * mT_g * special.i0(p_grid * np.sinh(rh) / Tkin) * special.k1(mT_g * np.cosh(rh) / Tkin)
    pdf /= np.sum(pdf)
    pP = rng.choice(p_grid, size=N, p=pdf)
    if mX is None:
        return pP
    pstar = math.sqrt((mP**2 - (mD + mX)**2) * (mP**2 - (mD - mX)**2)) / (2.0 * mP)
    Estar = math.hypot(mD, pstar)
    cth = rng.uniform(-1.0, 1.0, size=N)
    sth = np.sqrt(1.0 - cth**2)
    phi = rng.uniform(0.0, 2.0 * np.pi, size=N)
    pxs, pys = pstar * sth * np.cos(phi), pstar * sth * np.sin(phi)
    EP = np.hypot(mP, pP)
    gam = EP / mP; bg = pP / mP
    return np.hypot(gam * pxs + bg * Estar, pys)

BW_CH = [
    ("Lam",      M_LAM,  None,   0.298, +1.0),
    ("Sig0",     M_SIG0, 0.0,    0.189, -1.0 / 3.0),
    ("Sig*",     M_SIGS, M_PI,   0.309, +5.0 / 3.0),
    ("Xi",       M_XI,   M_PI,   0.110, +0.930),
    ("Xi*",      M_XIS,  2*M_PI, 0.035, +1.550),
    ("OtherNeg", 1.500,  M_PI,   0.059, -1.0 / 3.0),
]
dk2_ptfd = {}
for lbl, Tkin, bavg in [("7.7 GeV", 0.120, 0.35), ("14.6 GeV", 0.115, 0.40)]:
    dau_pt = {nm: bw_sample_dau_pt(mP, M_LAM, mX, Tkin, bavg) for nm, mP, mX, _, _ in BW_CH}
    def fd_above(pmin):
        num = sum(fr * float(np.mean((dau_pt[nm] >= pmin) & (dau_pt[nm] <= 6.0))) * ceff for nm, _, _, fr, ceff in BW_CH)
        den = sum(fr * float(np.mean((dau_pt[nm] >= pmin) & (dau_pt[nm] <= 6.0))) for nm, _, _, fr, _ in BW_CH)
        return num / den
    f050, f110 = fd_above(0.50), fd_above(1.103)
    rel = (f110 / f050 - 1.0) * 100.0
    dk2_ptfd[lbl] = (f110 / f050 - 1.0) / 1.193**2
    print(f"[Effect 2: pT-coupled feed-down ({lbl})] 1+delta_L(pT>0.50)={f050:.4f} -> (pT>1.103)={f110:.4f} ({rel:+.2f}%, dk2={dk2_ptfd[lbl]:+.4f})")
assert dk2_ptfd["7.7 GeV"] < -0.008 and dk2_ptfd["14.6 GeV"] < -0.005

# 3.3 Effect 3: HRG rapidity-dependent chemical feed-down (exact strangeness neutrality n_S=0)
STRANGE_SPECIES = [
    (0.4956, 2, 0,  1), (0.8936, 6, 0,  1),
    (M_LAM,  2, 1, -1), (1.1932, 6, 1, -1), (M_SIGS, 12, 1, -1),
    (1.4051, 2, 1, -1), (1.5195, 4, 1, -1), (1.3183,  4, 1, -2),
    (1.5334, 8, 1, -2), (M_OM,   4, 1, -3), (1.600,   2, 1, -1),
    (1.660,  6, 1, -1), (1.670,  2, 1, -1), (1.670,  12, 1, -1), (1.690, 4, 1, -1),
]
LAM_HRG_CH = [
    (M_LAM,  2,  1, -1, 0.5, 1.000,     +1.000),
    (M_SIG0, 2,  1, -1, 0.5, 1.000,     -1.0 / 3.0),
    (M_SIGS, 12, 1, -1, 1.5, 0.870,     +1.000),
    (M_SIGS, 12, 1, -1, 1.5, 0.117/3.0, -1.0 / 3.0),
    (1.4051, 2,  1, -1, 0.5, 1.000/3.0, -1.0 / 3.0),
    (1.5195, 4,  1, -1, 1.5, 0.42/3.0,  +0.200),
    (1.3183, 4,  1, -2, 0.5, 1.000,     +0.930),
    (1.5334, 8,  1, -2, 1.5, 1.000,     +0.930),
    (1.600,  2,  1, -1, 0.5, 0.35/3.0,  +1.0 / 9.0),
    (1.660,  6,  1, -1, 0.5, 0.20,      -1.0 / 3.0),
    (1.670,  2,  1, -1, 0.5, 0.25,      +1.000),
    (1.670,  2,  1, -1, 0.5, 0.40/3.0,  -1.0 / 3.0),
    (1.670,  12, 1, -1, 1.5, 0.10,      -0.600),
    (1.690,  4,  1, -1, 1.5, 0.30/3.0,  +0.200),
]
def boltz_n(m, g, T, mu):
    z = m / T
    return g * (m**2 * T / (2.0 * np.pi**2)) * special.kn(2, z) * math.exp(min(mu / T, 50.0))
def solve_muS(T, muB):
    return optimize.brentq(
        lambda muS: sum(S * (boltz_n(m, deg, T, B * muB + S * muS) - boltz_n(m, deg, T, -B * muB - S * muS))
                        for m, deg, B, S in STRANGE_SPECIES),
        0.0, muB
    )
def hrg_feeddown(T, muB):
    muS = solve_muS(T, muB)
    num = sum(br * boltz_n(m, deg, T, B * muB + S * muS) * C * ((J + 1.0) / 1.5) for m, deg, B, S, J, br, C in LAM_HRG_CH)
    den = sum(br * boltz_n(m, deg, T, B * muB + S * muS) for m, deg, B, S, J, br, C in LAM_HRG_CH)
    w_xi = boltz_n(M_XI, 2, T, muB - 2 * muS)
    w_xis = 0.5 * boltz_n(1.5334, 8, T, muB - 2 * muS)
    d_xi = (w_xi + (5.0 / 3.0) * w_xis) / (w_xi + w_xis) - 1.0
    return num / den, d_xi

muB_200 = 1.3075 / (1.0 + 0.288 * 200); T_200 = 0.166 - 0.139 * muB_200**2 - 0.053 * muB_200**4
_, dxi_200 = hrg_feeddown(T_200, muB_200)
dk2_chem = {}
dxi_77 = 0.0
for e in es5:
    mu0 = 1.3075 / (1.0 + 0.288 * e); T0 = 0.166 - 0.139 * mu0**2 - 0.053 * mu0**4
    mu12 = mu0 * (1.0 + 0.14 * 1.2**2); T12 = 0.166 - 0.139 * mu12**2 - 0.053 * mu12**4
    f0, dxi_e = hrg_feeddown(T0, mu0)
    f12, _ = hrg_feeddown(T12, mu12)
    if e == 7.7: dxi_77 = dxi_e
    dk2_chem[e] = (f12 / f0 - 1.0) / 1.2**2
    if e in (7.7, 17.3):
        print(f"[Effect 3: Chemical muB(y), T(y) ({e:4.1f} GeV)] 1+delta_L(y=0)={f0:.4f} -> (y=1.2)={f12:.4f} ({(f12/f0-1)*100:+.2f}%, dk2={dk2_chem[e]:+.4f})")
print(f"  HRG benchmark delta_Xi(7.7, 200 GeV) = {dxi_77*100:+.2f}%, {dxi_200*100:+.2f}% (pub 2106.09443 Table 2: +24.2%, +27.1%)")
assert abs(dxi_200 * 100 - 27.1) < 0.5 and dk2_chem[7.7] < -0.015

# 3.3b Effect 3b: HRG chemical feed-down splitting for AntiLambda vs Lambda
#      Flips (B, S) -> (-B, -S) for antibaryons while keeping the identical exact n_S(T, muB, muS)=0
#      solution and CP-invariant spin-transfer factors C_{Pbar->Lbar} = +C_{P->L} across all 14 channels.
def hrg_feeddown_pair(T, muB):
    muS = solve_muS(T, muB)
    num_L  = sum(br * boltz_n(m, deg, T, +(B * muB + S * muS)) * C * ((J + 1.0) / 1.5) for m, deg, B, S, J, br, C in LAM_HRG_CH)
    den_L  = sum(br * boltz_n(m, deg, T, +(B * muB + S * muS)) for m, deg, B, S, J, br, C in LAM_HRG_CH)
    num_Lb = sum(br * boltz_n(m, deg, T, -(B * muB + S * muS)) * C * ((J + 1.0) / 1.5) for m, deg, B, S, J, br, C in LAM_HRG_CH)
    den_Lb = sum(br * boltz_n(m, deg, T, -(B * muB + S * muS)) for m, deg, B, S, J, br, C in LAM_HRG_CH)
    return num_L / den_L, num_Lb / den_Lb, muS

print("[Effect 3b: HRG chemical feed-down splitting Lambda vs AntiLambda (n_S=0, muB(y)=muB0*(1+0.14*y^2))]")
dk2_chem_split = {}
for e_ch in (7.7, 11.5, 17.3, 19.6, 27.0):
    mu0 = 1.3075 / (1.0 + 0.288 * e_ch); T0 = 0.166 - 0.139 * mu0**2 - 0.053 * mu0**4
    mu12 = mu0 * (1.0 + 0.14 * 1.2**2); T12 = 0.166 - 0.139 * mu12**2 - 0.053 * mu12**4
    fL0, fB0, ms0 = hrg_feeddown_pair(T0, mu0)
    fL12, fB12, ms12 = hrg_feeddown_pair(T12, mu12)
    dkL = (fL12 / fL0 - 1.0) / 1.2**2
    dkB = (fB12 / fB0 - 1.0) / 1.2**2
    ddk = dkL - dkB
    fL12_cT, fB12_cT, _ = hrg_feeddown_pair(T0, mu12)
    ddk_cT = (fL12_cT / fL0 - 1.0) / 1.44 - (fB12_cT / fB0 - 1.0) / 1.44
    mu12_hi = mu0 * (1.0 + 0.25 * 1.2**2); T12_hi = 0.166 - 0.139 * mu12_hi**2 - 0.053 * mu12_hi**4
    fL12_hi, fB12_hi, _ = hrg_feeddown_pair(T12_hi, mu12_hi)
    ddk_hi = (fL12_hi / fL0 - 1.0) / 1.44 - (fB12_hi / fB0 - 1.0) / 1.44
    dk2_chem_split[e_ch] = (dkL, dkB, ddk, ddk_cT, ddk_hi, fL0, fB0)
    print(f"  {e_ch:4.1f} GeV (muS={ms0*1e3:4.1f}->{ms12*1e3:4.1f} MeV): "
          f"L {fL0:.4f}->{fL12:.4f} (dk2={dkL:+.4f}) | Lb {fB0:.4f}->{fB12:.4f} (dk2={dkB:+.4f}) | "
          f"Delta_k2_chem(L-Lb)={ddk:+.4f} [const-T:{ddk_cT:+.4f}; a_mu=0.25:{ddk_hi:+.4f}]")
print(f"  Chemical splitting magnitude vs SHE: |Delta_k2_chem| <= {abs(dk2_chem_split[7.7][2]):.4f} (7.7 GeV) "
      f"and {abs(dk2_chem_split[19.6][2]):.4f} (19.6 GeV) — opposite sign to tilted SHE (+0.211 to +0.842) "
      f"and {abs(dk2_chem_split[19.6][2])/dk1927e*100:.1f}% of STAR 19.6-27 GeV error (0.282)")
assert abs(dk2_chem_split[7.7][2] - (-0.0111)) < 0.0005
assert abs(dk2_chem_split[11.5][2] - (-0.0075)) < 0.0005
assert abs(dk2_chem_split[17.3][2] - (-0.0052)) < 0.0005
assert abs(dk2_chem_split[19.6][2] - (-0.0047)) < 0.0005
assert abs(dk2_chem_split[27.0][2] - (-0.0035)) < 0.0005
assert all(v[2] < 0.0 and abs(v[2]) < 0.015 and abs(v[4]) < 0.025 for v in dk2_chem_split.values())

# 3.4 Effect 4: Relativistic 3D Lorentz Wigner rotation R_W(P, p*) in 2-body decays (4000-sample MC)
def lorentz_boost_matrix(p4):
    E = p4[0]; pv = p4[1:]
    m = math.sqrt(max(E**2 - float(np.dot(pv, pv)), 1e-12))
    g = E / m; b = pv / E
    L = np.eye(4)
    L[0, 0] = g; L[0, 1:] = g * b; L[1:, 0] = g * b
    b2 = float(np.dot(b, b))
    if b2 > 1e-14:
        L[1:, 1:] += ((g - 1.0) / b2) * np.outer(b, b)
    return L

def wigner_transfer_vs_y(mP, mD, mX, C_rest, pT_P=1.2, ys=(0.0, 1.0, 2.0), N=4000):
    pstar = math.sqrt((mP**2 - (mD + mX)**2) * (mP**2 - (mD - mX)**2)) / (2.0 * mP)
    Estar = math.hypot(mD, pstar)
    rng_w = np.random.default_rng(7)
    cth = rng_w.uniform(-1.0, 1.0, size=N); sth = np.sqrt(1.0 - cth**2)
    phi_d = rng_w.uniform(0.0, 2.0 * np.pi, size=N)
    phi_P = rng_w.uniform(0.0, 2.0 * np.pi, size=N)
    mT_P = math.hypot(mP, pT_P)
    res = []
    for yv in ys:
        EP = mT_P * math.cosh(yv); pzP = mT_P * math.sinh(yv)
        s_sum = 0.0
        for i in range(N):
            P4 = np.array([EP, pT_P * math.cos(phi_P[i]), pT_P * math.sin(phi_P[i]), pzP])
            LP = lorentz_boost_matrix(P4)
            p_star4 = np.array([Estar, pstar * sth[i] * math.cos(phi_d[i]),
                                pstar * sth[i] * math.sin(phi_d[i]), pstar * cth[i]])
            p_lab4 = LP @ p_star4
            Lp_star = lorentz_boost_matrix(p_star4)
            Lp_lab_inv = lorentz_boost_matrix(np.array([p_lab4[0], -p_lab4[1], -p_lab4[2], -p_lab4[3]]))
            RW = Lp_lab_inv @ LP @ Lp_star
            s_D_labrest = RW @ np.array([0.0, 0.0, C_rest, 0.0])
            s_sum += s_D_labrest[2]
        res.append(s_sum / N)
    return res

w_sig0 = wigner_transfer_vs_y(M_SIG0, M_LAM, 0.0, -1.0 / 3.0)
w_sigs = wigner_transfer_vs_y(M_SIGS, M_LAM, M_PI, 1.0)
w_xi   = wigner_transfer_vs_y(M_XI,   M_LAM, M_PI, 0.944)
dk2_wig = (0.309 * (w_sigs[2] / w_sigs[0] - 1.0) + 0.110 * (w_xi[2] / w_xi[0] - 1.0)) / 2.0**2
print(f"[Effect 4: 3D Wigner rotation MC (y=0->2.0)] Sig0: {(w_sig0[2]/w_sig0[0]-1)*100:+.3f}%, "
      f"Sig*: {(w_sigs[2]/w_sigs[0]-1)*100:+.3f}%, Xi: {(w_xi[2]/w_xi[0]-1)*100:+.3f}% (eff dk2={dk2_wig:+.5f})")
assert abs(w_sigs[2] / w_sigs[0] - 1.0) < 0.005 and w_sigs[2] < w_sigs[0]

# 3.5 Effect 5: Exact Pauli-Lubanski Boost-Invariant & Partial-Stopping Curvature Theorem
def Py_star_exact(y, pT, yf, m=M_LAM):
    mT = np.hypot(m, pT)
    return (1.0 / (2.0 * m)) * (mT * np.cosh(y - yf) - (pT**2 * np.cosh(yf)) / (2.0 * (mT * np.cosh(y) + m)))

pT_r = 1.2; mT_r = math.hypot(M_LAM, pT_r)
for alpha_L in [1.0, 0.5, 0.0]:
    k2_ana = (mT_r * (1 - alpha_L)**2 + 0.5 * (mT_r - M_LAM) * (mT_r / (mT_r + M_LAM) - alpha_L**2)) / (mT_r + M_LAM)
    dy = 1e-4
    k2_num = (Py_star_exact(dy, pT_r, alpha_L * dy) / Py_star_exact(0.0, pT_r, 0.0) - 1.0) / dy**2
    assert abs(k2_ana - k2_num) < 1e-7
k2_bi_min_val = -M_LAM * (2.0 * math.sqrt(2.0) * M_LAM)**2 / (2.0 * (3.0 * M_LAM + M_LAM)**3)
assert abs(k2_bi_min_val + 1.0 / 16.0) < 1e-12

yfg = np.linspace(-5.0, 5.0, 2001)
k2_gauss = {}
for label, sig_f, T_fo in [("7.7 GeV (sig_f=0.95)", 0.95, 0.145), ("17.3 GeV (sig_f=1.25)", 1.25, 0.155)]:
    w0 = np.cosh(yfg) * np.exp(-mT_r * np.cosh(yfg) / T_fo) * np.exp(-0.5 * (yfg / sig_f)**2)
    P0g = float(np.sum(w0 * Py_star_exact(0.0, pT_r, yfg)) / np.sum(w0))
    w12 = np.cosh(1.2 - yfg) * np.exp(-mT_r * np.cosh(1.2 - yfg) / T_fo) * np.exp(-0.5 * (yfg / sig_f)**2)
    P12g = float(np.sum(w12 * Py_star_exact(1.2, pT_r, yfg)) / np.sum(w12))
    k2_gauss[label] = (P12g / P0g - 1.0) / 1.2**2
print(f"[Effect 5: Exact Pauli-Lubanski theorem (pure tilde_varpi_zx)] k2_BI(pT=1.2)={-M_LAM*pT_r**2/(2*(mT_r+M_LAM)**3):+.5f}, "
      f"global min=-1/16={k2_bi_min_val:.4f}; Gaussian const-vort k2 = { {k: round(v,4) for k,v in k2_gauss.items()} }")
assert all(v < 0.0 for v in k2_gauss.values())

# 3.6 Effect 6: Boost-invariant parent rapidity smearing in 2-body decays
#     Because Delta_y = y_D - y_P is strictly invariant under longitudinal boosts,
#     conditioning on daughter rapidity y_D weights each decay sample by exp(-(y_D - Delta_y)^2/(2 sig_P^2))
#     with antithetic +-Delta_y symmetrization, eliminating finite-bin sampling noise.
def decay_rapidity_smearing(k2_prim, sig_P, Tkin=0.120, beta_avg=0.35, N=80000):
    rng_s = np.random.default_rng(2026)
    y_eval = np.array([0.0, 1.2])
    num = np.zeros_like(y_eval)
    den = np.zeros_like(y_eval)
    per_ch = {}
    for nm, mP, mX, fr, ceff in BW_CH:
        p_grid = np.linspace(0.02, 5.0, 300)
        mT_g = np.hypot(mP, p_grid)
        r_g = np.linspace(0.02, 0.98, 20)
        rho = np.arctanh(np.minimum(1.5 * beta_avg * r_g, 0.95))
        pdf = np.zeros_like(p_grid)
        for rg, rh in zip(r_g, rho):
            pdf += rg * p_grid * mT_g * special.i0(p_grid * np.sinh(rh) / Tkin) * special.k1(mT_g * np.cosh(rh) / Tkin)
        pdf /= np.sum(pdf)
        pTP = rng_s.choice(p_grid, size=N, p=pdf)
        if mX is None:
            dy = np.zeros(N); pTD = pTP
        else:
            pstar = math.sqrt((mP**2 - (M_LAM + mX)**2) * (mP**2 - (M_LAM - mX)**2)) / (2.0 * mP)
            Estar = math.hypot(M_LAM, pstar)
            cth = rng_s.uniform(-1.0, 1.0, size=N); sth = np.sqrt(1.0 - cth**2)
            phi_d = rng_s.uniform(0.0, 2.0 * np.pi, size=N)
            mTP = np.hypot(mP, pTP); gam = mTP / mP; bg = pTP / mP
            pxs = pstar * sth * np.cos(phi_d); pys = pstar * sth * np.sin(phi_d); pzs = pstar * cth
            ED = gam * Estar + bg * pxs
            pxD = gam * pxs + bg * Estar; pyD = pys; pzD = pzs
            pTD = np.hypot(pxD, pyD)
            dy_raw = 0.5 * np.log((ED + pzD) / (ED - pzD))
            dy = np.concatenate([dy_raw, -dy_raw])
            pTD = np.concatenate([pTD, pTD])
        acc = (pTD >= 0.5) & (pTD <= 6.0)
        dy_a = dy[acc]
        sig_dy = float(np.std(dy_a))
        w_mat = np.exp(-0.5 * ((y_eval[:, None] - dy_a[None, :]) / sig_P)**2)
        yP_mat = y_eval[:, None] - dy_a[None, :]
        P_ch = np.sum(w_mat * (1.0 + k2_prim * yP_mat**2), axis=1) / np.sum(w_mat, axis=1)
        per_ch[nm] = (sig_dy, float((P_ch[1] / P_ch[0] - 1.0) / 1.2**2))
        w_y = np.mean(w_mat, axis=1) * float(np.mean(acc))
        num += fr * ceff * w_y * P_ch
        den += fr * w_y
    P_inc = num / den
    return float((P_inc[1] / P_inc[0] - 1.0) / 1.2**2), per_ch

smear_fac = {}
for lbl, sp, tk, ba in [("7.7 GeV", 0.95, 0.120, 0.35), ("17.3 GeV", 1.25, 0.115, 0.40)]:
    k2_out, ch_d = decay_rapidity_smearing(0.45, sp, Tkin=tk, beta_avg=ba)
    smear_fac[lbl] = k2_out / 0.45
    print(f"[Effect 6: Parent rapidity smearing ({lbl}, sig_P={sp})] k2_prim=0.450 -> k2_incl={k2_out:.4f} "
          f"(damping {(smear_fac[lbl]-1)*100:+.2f}%; Sig* sig_dy={ch_d['Sig*'][0]:.4f}, Xi sig_dy={ch_d['Xi'][0]:.4f})")
assert smear_fac["7.7 GeV"] < smear_fac["17.3 GeV"] < 0.995

# Conditional pure-spatial-vorticity-only estimate (explicitly computed from Effects 1-6;
# strictly conditional on tilde_varpi_{tx} = 0, SIP = 0, SHE = 0, equilibrium freeze-out!
# Note: k2_ac uses STAR's measured inclusive dP/dpT, which already incorporates pT-coupled
# feed-down (Effect 2), so dk2_ptfd is NOT subtracted a second time to avoid double-counting.)
k2_cond_77 = (k2_ac - dk2_chem[7.7] - dk2_wig - k2_gauss["7.7 GeV (sig_f=0.95)"]) / smear_fac["7.7 GeV"]
k2_cond_77_e = k2_ac_e / smear_fac["7.7 GeV"]
k2_cond_17 = (k2_ac - dk2_chem[17.3] - dk2_wig - k2_gauss["17.3 GeV (sig_f=1.25)"]) / smear_fac["17.3 GeV"]
k2_cond_17_e = k2_ac_e / smear_fac["17.3 GeV"]
print(f"  [Conditional spatial-vorticity-only estimate (assuming tilde_varpi_tx=SIP=SHE=0, no Effect 1/2 double-count)]:")
print(f"    7.7 GeV freeze-out params : k2_cond = {k2_cond_77:+.4f} +- {k2_cond_77_e:.4f}")
print(f"    17.3 GeV freeze-out params: k2_cond = {k2_cond_17:+.4f} +- {k2_cond_17_e:.4f}")
assert abs(k2_cond_77 - 0.4570) < 0.002 and abs(k2_cond_17 - 0.4480) < 0.002

# 3.7 Exact closed-form azimuthal-averaged identities for tilde_varpi_{tx}, SIP, and SHE
eps = np.zeros((4, 4, 4, 4))
for perm in itertools.permutations(range(4)):
    inv = sum(1 for i in range(4) for j in range(i + 1, 4) if perm[i] > perm[j])
    eps[perm] = 1.0 if inv % 2 == 0 else -1.0
g_met = np.diag([1.0, -1.0, -1.0, -1.0])

def verify_gradient_identities(yv, pTv, yfv):
    mTv = math.hypot(M_LAM, pTv); Ev = mTv * math.cosh(yv)
    L = boost_z(yfv); Linv = boost_z(-yfv)
    u_up = L @ np.array([1.0, 0.0, 0.0, 0.0]); u_dn = g_met @ u_up
    t_dn = np.array([1.0, 0.0, 0.0, 0.0])
    w_zx, w_tx = 0.37, 0.29
    W_t = np.zeros((4, 4))
    W_t[3, 1] = w_zx; W_t[1, 3] = -w_zx; W_t[0, 1] = w_tx; W_t[1, 0] = -w_tx
    W_lab = Linv.T @ W_t @ Linv
    ax = 0.27
    alpha_dn = Linv.T @ np.array([0.13, ax, 0.0, -0.19])
    xi_tx, xi_xz = 0.23, 0.31
    xi_t = np.diag([0.11, 0.17, 0.19, -0.15])
    xi_t[0, 1] = xi_t[1, 0] = xi_tx; xi_t[1, 3] = xi_t[3, 1] = xi_xz; xi_t[0, 3] = xi_t[3, 0] = 0.09
    xi_dn = Linv.T @ xi_t @ Linv
    phis = np.linspace(0, 2 * np.pi, 64, endpoint=False)
    pth_n = pshe_n = psipu_n = psipt_n = 0.0
    for ph in phis:
        p_up = np.array([Ev, pTv * math.cos(ph), pTv * math.sin(ph), mTv * math.sinh(yv)])
        p_dn = g_met @ p_up
        udotp = float(np.dot(u_up, p_dn))
        Pth = (1.0 / (4.0 * M_LAM)) * np.einsum("mnrs,rn,s->m", eps, W_lab, p_dn)
        pth_n += Pth[2] - p_up[2] * Pth[0] / (Ev + M_LAM)
        Pshe = (1.0 / (2.0 * M_LAM * udotp)) * np.einsum("mnab,n,a,b->m", eps, alpha_dn, p_dn, u_dn)
        pshe_n += Pshe[2] - p_up[2] * Pshe[0] / (Ev + M_LAM)
        pxi = p_up @ xi_dn
        Psipu = (1.0 / (2.0 * M_LAM * udotp)) * np.einsum("mnab,n,b,a->m", eps, p_dn, u_dn, pxi)
        psipu_n += Psipu[2] - p_up[2] * Psipu[0] / (Ev + M_LAM)
        Psipt = (1.0 / (2.0 * M_LAM * Ev)) * np.einsum("mnab,n,b,a->m", eps, p_dn, t_dn, pxi)
        psipt_n += Psipt[2] - p_up[2] * Psipt[0] / (Ev + M_LAM)
    Nph = len(phis)
    dy = yv - yfv
    pth_a = (1.0 / (2.0 * M_LAM)) * (
        (mTv * math.cosh(dy) - pTv**2 * math.cosh(yfv) / (2.0 * (Ev + M_LAM))) * w_zx
        + (mTv * math.sinh(dy) + pTv**2 * math.sinh(yfv) / (2.0 * (Ev + M_LAM))) * w_tx
    )
    pshe_a = -(1.0 / (2.0 * M_LAM)) * ax * (math.tanh(dy) + pTv**2 * math.sinh(yfv) / (2.0 * mTv * math.cosh(dy) * (Ev + M_LAM)))
    psipu_a = (1.0 / (2.0 * M_LAM)) * (
        (mTv * math.sinh(dy) + pTv**2 * math.sinh(yfv) / (2.0 * (Ev + M_LAM))) * xi_tx
        + ((mTv**2 * math.sinh(dy)**2 - 0.5 * pTv**2) / (mTv * math.cosh(dy))
           + pTv**2 * math.sinh(yfv) * math.tanh(dy) / (2.0 * (Ev + M_LAM))) * xi_xz
    )
    psipt_a = (1.0 / (2.0 * M_LAM * Ev)) * (
        (mTv**2 * math.sinh(yv) * math.cosh(dy) + 0.5 * pTv**2 * math.sinh(yfv)) * xi_tx
        + (mTv**2 * math.sinh(yv) * math.sinh(dy) - 0.5 * pTv**2 * math.cosh(yfv)) * xi_xz
    )
    return max(abs(pth_n/Nph - pth_a), abs(pshe_n/Nph - pshe_a), abs(psipu_n/Nph - psipu_a), abs(psipt_n/Nph - psipt_a))

grad_err = max(verify_gradient_identities(1.1, 1.2, 0.7), verify_gradient_identities(0.8, 0.9, 0.8))
print(f"[Gradient Channels: Exact 4D-tensor check of tilde_varpi_tx, SIP(u), SIP(t), SHE] max err = {grad_err:.2e}")
assert grad_err < 1e-14

# Gaussian-fireball convolution (sig_f=0.95, T=145 MeV, pT=1.2 GeV/c) demonstrating positive O(y^2) shifts
def conv_gauss(fn_y_yf, sig_f=0.95, T_fo=0.145):
    res = []
    for yv in (0.0, 1.2):
        w = np.cosh(yv - yfg) * np.exp(-mT_r * np.cosh(yv - yfg) / T_fo) * np.exp(-0.5 * (yfg / sig_f)**2)
        res.append(float(np.sum(w * fn_y_yf(yv, yfg)) / np.sum(w)))
    return res[0], res[1], res[1] - res[0]

v_wzx  = conv_gauss(lambda yv, yf: Py_star_exact(yv, pT_r, yf))
v_wtx  = conv_gauss(lambda yv, yf: (1.0/(2*M_LAM)) * (mT_r*np.sinh(yv - yf) + pT_r**2*np.sinh(yf)/(2*(mT_r*np.cosh(yv)+M_LAM))) * yf)
v_she  = conv_gauss(lambda yv, yf: -(1.0/(2*M_LAM)) * (np.tanh(yv - yf) + pT_r**2*np.sinh(yf)/(2*mT_r*np.cosh(yv - yf)*(mT_r*np.cosh(yv)+M_LAM))) * (-yf))
v_sipu = conv_gauss(lambda yv, yf: (1.0/(2*M_LAM)) * ((mT_r**2*np.sinh(yv-yf)**2 - 0.5*pT_r**2)/(mT_r*np.cosh(yv-yf)) + pT_r**2*np.sinh(yf)*np.tanh(yv-yf)/(2*(mT_r*np.cosh(yv)+M_LAM))))
v_sipt = conv_gauss(lambda yv, yf: (1.0/(2*M_LAM*mT_r*np.cosh(yv))) * (mT_r**2*np.sinh(yv)*np.sinh(yv-yf) - 0.5*pT_r**2*np.cosh(yf)))
print("  Gaussian fireball (sig_f=0.95, T=145 MeV, pT=1.2) response Delta(y=1.2 - y=0):")
print(f"    Const tilde_varpi_zx (=1)        : y=0 {v_wzx[0]:+.5f} -> y=1.2 {v_wzx[1]:+.5f} (Delta={v_wzx[2]:+.5f})")
print(f"    Odd tilde_varpi_tx / xi_tx (=yf) : y=0 {v_wtx[0]:+.5f} -> y=1.2 {v_wtx[1]:+.5f} (Delta={v_wtx[2]:+.5f}, +{v_wtx[2]/v_wzx[0]*100:.1f}% of unit w_zx)")
print(f"    Odd SHE d_x(mu/T) (=-yf, b=+1)   : y=0 {v_she[0]:+.5f} -> y=1.2 {v_she[1]:+.5f} (Delta={v_she[2]:+.5f}, +{v_she[2]/v_wzx[0]*100:.1f}% of unit w_zx)")
print(f"    Const SIP_u xi_xz (=1)           : y=0 {v_sipu[0]:+.5f} -> y=1.2 {v_sipu[1]:+.5f} (Delta={v_sipu[2]:+.5f}, +{v_sipu[2]/v_wzx[0]*100:.1f}% of unit w_zx)")
print(f"    Const SIP_t xi_xz (=1)           : y=0 {v_sipt[0]:+.5f} -> y=1.2 {v_sipt[1]:+.5f} (Delta={v_sipt[2]:+.5f}, +{v_sipt[2]/v_wzx[0]*100:.1f}% of unit w_zx)")
assert v_wzx[2] < 0 and v_wtx[2] > 0.15 and v_she[2] > 0.10 and v_sipu[2] > 0.01 and v_sipt[2] > 0.08

print("  BES-II (7.7-17.3 GeV) quantitative SHE predictions for separated AntiLambda(|y|) [leading-order P0_L=P0_Lb]:")
for f_she in (0.0, 0.25, 0.50, 0.75, 1.00):
    kB_ac = (1.0 - 2.0 * f_she) * k2_ac; dk_ac = 2.0 * f_she * k2_ac
    kB_rw = (1.0 - 2.0 * f_she) * k2_raw; dk_rw = 2.0 * f_she * k2_raw
    sig3 = math.sqrt(max(0.0, (dk_ac / 3.0)**2 - k2_ac_e**2)) if dk_ac > 3.0 * k2_ac_e else 0.0
    print(f"    f_SHE={f_she*100:3.0f}%: k2_Lb(acc)={kB_ac:+.3f} [raw {kB_rw:+.3f}] | Delta_k2(acc)={dk_ac:+.3f} [raw {dk_rw:+.3f}] | 3-sig target sig(k2_Lb)<={sig3:.3f}")
assert abs(2.0 * 0.50 * k2_ac - 0.421) < 0.002 and abs(2.0 * 1.00 * k2_ac - 0.842) < 0.002

# 3.8 Hadron-Mass & Species Scaling (Lambda, Xi^-, Omega^-) of tilde_varpi_{zx}, tilde_varpi_{tx}, SIP & SHE
#     In linear response (2606.10341v2 Eq. 3), spin factor (S_H+1)/3 cancels in normalized ratios P_H(y)/P_H(0),
#     isolating pure hadron-mass m_H and thermal-smearing width sigma_th(m_H) scaling!
def species_kernels(yv, pT, yf, mH):
    mT = np.hypot(mH, pT); E = mT * np.cosh(yv); dy = yv - yf
    k_wzx  = (1.0 / (2.0 * mH)) * (mT * np.cosh(dy) - pT**2 * np.cosh(yf) / (2.0 * (E + mH)))
    k_wtx  = (1.0 / (2.0 * mH)) * (mT * np.sinh(dy) + pT**2 * np.sinh(yf) / (2.0 * (E + mH)))
    k_she  = -(1.0 / (2.0 * mH)) * (np.tanh(dy) + pT**2 * np.sinh(yf) / (2.0 * mT * np.cosh(dy) * (E + mH)))
    k_sipu = (1.0 / (2.0 * mH)) * ((mT**2 * np.sinh(dy)**2 - 0.5 * pT**2) / (mT * np.cosh(dy))
                                   + pT**2 * np.sinh(yf) * np.tanh(dy) / (2.0 * (E + mH)))
    k_sipt = (1.0 / (2.0 * mH * E)) * (mT**2 * np.sinh(yv) * np.sinh(dy) - 0.5 * pT**2 * np.cosh(yf))
    return k_wzx, k_wtx, k_she, k_sipu, k_sipt

def eval_species_scaling(mH, sig_f=0.95, T_fo=0.145, c2_vort=0.50, pt_int=True):
    if pt_int:
        pt_g = np.linspace(0.5, 6.0, 120)
        PT, YF = np.meshgrid(pt_g, yfg, indexing="ij")
        MT = np.hypot(mH, PT)
    else:
        PT = 1.2; YF = yfg; MT = math.hypot(mH, PT)
    res = {}
    for yv in (0.0, 1.2):
        dy = yv - YF
        w = (PT * MT if pt_int else 1.0) * np.cosh(dy) * np.exp(-MT * np.cosh(dy) / T_fo) * np.exp(-0.5 * (YF / sig_f)**2)
        W = np.sum(w)
        kw, kt, ks, ksu, kst = species_kernels(yv, PT, YF, mH)
        res[yv] = {
            "const_wzx": float(np.sum(w * kw) / W),
            "rise_wzx":  float(np.sum(w * kw * (1.0 + c2_vort * YF**2)) / W),
            "odd_wtx":   float(np.sum(w * kt * YF) / W),
            "odd_she":   float(np.sum(w * ks * (-YF)) / W),
            "sipu":      float(np.sum(w * ksu) / W),
            "sipt":      float(np.sum(w * kst) / W),
        }
    P0 = res[0.0]["const_wzx"]
    w0_th = np.cosh(yfg) * np.exp(-math.hypot(mH, 1.2) * np.cosh(yfg) / T_fo)
    sig_th = math.sqrt(float(np.sum(w0_th * yfg**2) / np.sum(w0_th)))
    return {
        "sig_th": sig_th,
        "P0_wzx": P0,
        "k2_const": (res[1.2]["const_wzx"] / P0 - 1.0) / 1.44,
        "k2_rise":  (res[1.2]["rise_wzx"] / res[0.0]["rise_wzx"] - 1.0) / 1.44,
        "d_wtx":    (res[1.2]["odd_wtx"] - res[0.0]["odd_wtx"]) / P0,
        "d_she":    (res[1.2]["odd_she"] - res[0.0]["odd_she"]) / P0,
        "d_sipu":   (res[1.2]["sipu"] - res[0.0]["sipu"]) / P0,
        "d_sipt":   (res[1.2]["sipt"] - res[0.0]["sipt"]) / P0,
        "k2_she_unit": (res[1.2]["odd_she"] - res[0.0]["odd_she"]) / (1.44 * P0),
    }

print("\n[Hadron-Mass & Species Scaling (Lambda, Xi^-, Omega^-) — pT-integrated 0.5-6.0 GeV/c, sig_f=0.95, T=145 MeV]")
sp_int = {nm: eval_species_scaling(mH, 0.95, 0.145, 0.50, pt_int=True) for nm, mH in [("Lambda", M_LAM), ("Xi-", M_XI), ("Omega-", M_OM)]}
sp_fix = {nm: eval_species_scaling(mH, 0.95, 0.145, 0.50, pt_int=False) for nm, mH in [("Lambda", M_LAM), ("Xi-", M_XI), ("Omega-", M_OM)]}
sp_om160 = eval_species_scaling(M_OM, 0.95, 0.160, 0.50, pt_int=True)
sp_lam125 = eval_species_scaling(M_LAM, 1.25, 0.155, 0.50, pt_int=True)

for nm in ("Lambda", "Xi-", "Omega-"):
    r = sp_int[nm]
    print(f"  {nm:7s} (sig_th@1.2={r['sig_th']:.4f}): rise_wzx k2={r['k2_rise']:+.4f} | odd_wtx/P0={r['d_wtx']:+.4f} | "
          f"odd_she/P0={r['d_she']:+.4f} | SIPu/P0={r['d_sipu']:+.4f} | SIPt/P0={r['d_sipt']:+.4f}")
for key, lbl in [("k2_rise", "Rising w_zx(yf)"), ("d_wtx", "Odd w_tx/xi_tx"), ("d_she", "Odd SHE"), ("d_sipu", "Const SIP_u"), ("d_sipt", "Const SIP_t")]:
    r_xi = sp_int["Xi-"][key] / sp_int["Lambda"][key]
    r_om = sp_int["Omega-"][key] / sp_int["Lambda"][key]
    r_om_fix = sp_fix["Omega-"][key] / sp_fix["Lambda"][key]
    r_om_160 = sp_om160[key] / sp_int["Lambda"][key]
    print(f"  Ratio {lbl:16s}: Xi/Lam={r_xi:.3f} ({(r_xi-1)*100:+5.1f}%), Om/Lam={r_om:.3f} ({(r_om-1)*100:+5.1f}%) "
          f"[fixed-pT={r_om_fix:.3f}, Om@160MeV={r_om_160:.3f}]")
assert abs(sp_int["Xi-"]["k2_rise"] / sp_int["Lambda"]["k2_rise"] - 1.043) < 0.003
assert abs(sp_int["Omega-"]["k2_rise"] / sp_int["Lambda"]["k2_rise"] - 1.101) < 0.003
assert abs(sp_int["Xi-"]["d_wtx"] / sp_int["Lambda"]["d_wtx"] - 0.865) < 0.003
assert abs(sp_int["Omega-"]["d_wtx"] / sp_int["Lambda"]["d_wtx"] - 0.702) < 0.003
assert abs(sp_int["Xi-"]["d_she"] / sp_int["Lambda"]["d_she"] - 0.767) < 0.003
assert abs(sp_int["Omega-"]["d_she"] / sp_int["Lambda"]["d_she"] - 0.520) < 0.003
assert abs(sp_int["Xi-"]["d_sipu"] / sp_int["Lambda"]["d_sipu"] - 0.758) < 0.003
assert abs(sp_int["Omega-"]["d_sipu"] / sp_int["Lambda"]["d_sipu"] - 0.507) < 0.003
assert abs(sp_int["Xi-"]["d_sipt"] / sp_int["Lambda"]["d_sipt"] - 0.853) < 0.003
assert abs(sp_int["Omega-"]["d_sipt"] / sp_int["Lambda"]["d_sipt"] - 0.680) < 0.003
assert sp_om160["k2_rise"] / sp_int["Lambda"]["k2_rise"] > 1.07 and sp_om160["d_she"] / sp_int["Lambda"]["d_she"] < 0.56

# Map 19.6-27 GeV empirical SHE bound to dimensionless dipole c_SHE / bar_varpi_zx (sig_f=1.25, T=155 MeV)
k2_she_unit_1927 = sp_lam125["k2_she_unit"]
c_she_1927 = k2_she_1927 / k2_she_unit_1927; c_she_1927e = k2_she_1927e / k2_she_unit_1927
c_she_ul95 = k2_she_ul95 / k2_she_unit_1927
muB_77 = 1.3075 / (1.0 + 0.288 * 7.7); T_77 = 0.166 - 0.139 * muB_77**2 - 0.053 * muB_77**4
muB_196 = 1.3075 / (1.0 + 0.288 * 19.6); T_196 = 0.166 - 0.139 * muB_196**2 - 0.053 * muB_196**4
muB_270 = 1.3075 / (1.0 + 0.288 * 27.0); T_270 = 0.166 - 0.139 * muB_270**2 - 0.053 * muB_270**4
print(f"  19.6-27 GeV SHE dipole ratio c_SHE/w_zx (sig_f=1.25, T=155): {c_she_1927:+.2f} +- {c_she_1927e:.2f} (95% 1-sided UL < {c_she_ul95:.2f}); "
      f"muB/T = {muB_77/T_77:.2f} (7.7) vs {muB_196/T_196:.2f} (19.6) & {muB_270/T_270:.2f} (27.0)")
assert abs(c_she_ul95 - 3.18) < 0.01

# Quantitative STAR BES-II Xi vs 7-energy BES Lambda comparison
dk_xi_ind = xi_k2["Xi Indirect (7.7-27)"][0] - k2_7
dk_xi_ind_e = math.hypot(xi_k2["Xi Indirect (7.7-27)"][1], k2_7e)
dk_xi_dir = xi_k2["Xi Direct (7.7-27)"][0] - k2_7
dk_xi_dir_e = math.hypot(xi_k2["Xi Direct (7.7-27)"][1], k2_7e)
print(f"  STAR BES-II Xi vs 7-E Lambda: Delta k2(Xi_ind - Lam) = {dk_xi_ind:+.3f} +- {dk_xi_ind_e:.3f} ({dk_xi_ind/dk_xi_ind_e:+.2f} sig); "
      f"Delta k2(Xi_dir - Lam) = {dk_xi_dir:+.3f} +- {dk_xi_dir_e:.3f} ({dk_xi_dir/dk_xi_dir_e:+.2f} sig)")
assert abs(dk_xi_ind - 0.150) < 0.005 and abs(dk_xi_dir - (-0.349)) < 0.005

# 3.9 Joint (pT, |y|) Hydrodynamic Gradient-Channel Confrontation (including radial transverse flow u^r)
print("\n[3.9 Joint (pT, |y|) Hydrodynamic Gradient-Channel Confrontation (2611.03237v1 Fig. 7 & exact 4D kernels)]")
def fit_bes2_rel_pt_slope(e, r_uncorr=0.020):
    """Correlated-GLS fit of P(pT) = P1 * (1 + beta_pT * (pT - 1.0)) canceling common scale systematics."""
    pts = BES2_LAM_PT[e]
    x = np.array([p[0] for p in pts]); y = np.array([p[1] for p in pts])
    st = np.array([p[2] for p in pts]); sy = np.array([p[3] for p in pts])
    n = len(x); C = np.zeros((n, n))
    for i in range(n):
        rt = sy[i] / y[i]; ru = min(r_uncorr, rt); rc = math.sqrt(max(0.0, rt**2 - ru**2))
        C[i, i] = st[i]**2 + (ru * y[i])**2 + (rc * y[i])**2
        for j in range(i + 1, n):
            rtj = sy[j] / y[j]; ruj = min(r_uncorr, rtj); rcj = math.sqrt(max(0.0, rtj**2 - ruj**2))
            C[i, j] = C[j, i] = (rc * y[i]) * (rcj * y[j])
    Ci = np.linalg.inv(C)
    def c2(params):
        r = y - params[0] * (1.0 + params[1] * (x - 1.0))
        return float(r @ Ci @ r)
    res = optimize.minimize(c2, [float(np.mean(y)), -0.1], method="BFGS")
    p_opt = res.x; eh = 1e-5; H = np.zeros((2, 2))
    for i in range(2):
        for j in range(i, 2):
            ei = np.zeros(2); ei[i] = eh; ej = np.zeros(2); ej[j] = eh
            H[i, j] = H[j, i] = (c2(p_opt+ei+ej)-c2(p_opt+ei-ej)-c2(p_opt-ei+ej)+c2(p_opt-ei-ej))/(4*eh**2)
    cov_p = 2.0 * np.linalg.inv(H)
    return float(p_opt[0]), float(p_opt[1]), math.sqrt(cov_p[1, 1]), float(res.fun)

bes2_beta_pt = {}
for e in es5:
    p1_e, bp_e, bpe_e, c2p_e = fit_bes2_rel_pt_slope(e, r_uncorr=0.020)
    bes2_beta_pt[e] = (p1_e, bp_e, bpe_e, c2p_e)
    print(f"  STAR {e:4.1f} GeV (Fig. 7): P(1.0)={p1_e:.3f}%, beta_pT={bp_e:+.4f}+-{bpe_e:.4f} (GeV/c)^-1 ({bp_e/bpe_e:+.2f} sig, chi2/4={c2p_e:.2f})")
_, bp77_unc, bpe77_unc, _ = fit_bes2_rel_pt_slope(7.7, r_uncorr=1.0)
_, bp92_unc, bpe92_unc, _ = fit_bes2_rel_pt_slope(9.2, r_uncorr=1.0)
w_lo = 1.0 / bes2_beta_pt[7.7][2]**2 + 1.0 / bes2_beta_pt[9.2][2]**2
bp_lo = (bes2_beta_pt[7.7][1] / bes2_beta_pt[7.7][2]**2 + bes2_beta_pt[9.2][1] / bes2_beta_pt[9.2][2]**2) / w_lo
bpe_lo = 1.0 / math.sqrt(w_lo)
w_hi = 1.0 / bes2_beta_pt[14.6][2]**2 + 1.0 / bes2_beta_pt[17.3][2]**2
bp_hi = (bes2_beta_pt[14.6][1] / bes2_beta_pt[14.6][2]**2 + bes2_beta_pt[17.3][1] / bes2_beta_pt[17.3][2]**2) / w_hi
bpe_hi = 1.0 / math.sqrt(w_hi)
dbp_eh, dbpe_eh = bp_hi - bp_lo, math.hypot(bpe_hi, bpe_lo)
print(f"  Combined BES-II beta_pT: 7.7+9.2 GeV = {bp_lo:+.4f}+-{bpe_lo:.4f} ({bp_lo/bpe_lo:+.2f} sig) vs "
      f"14.6+17.3 GeV = {bp_hi:+.4f}+-{bpe_hi:.4f} ({bp_hi/bpe_hi:+.2f} sig) | shift = {dbp_eh:+.4f}+-{dbpe_eh:.4f} ({dbp_eh/dbpe_eh:+.2f} sig)")
print(f"  Uncorrelated-systematics stress check (r_unc=100%): 7.7 GeV beta_pT={bp77_unc:+.4f}+-{bpe77_unc:.4f} ({bp77_unc/bpe77_unc:+.2f} sig), "
      f"9.2 GeV={bp92_unc:+.4f}+-{bpe92_unc:.4f} ({bp92_unc/bpe92_unc:+.2f} sig)")
assert abs(bes2_beta_pt[7.7][1] - (-0.3323)) < 0.002 and abs(bp77_unc / bpe77_unc - (-3.99)) < 0.05
assert abs(bp_lo - (-0.2628)) < 0.002 and abs(dbp_eh / dbpe_eh - 3.50) < 0.05

# Verify exact Bjorken midrapidity identity <P_th^{*y}>(y=y_f=0) = (mT + m_Lam)/(4 m_Lam)
pt_prof_grid = np.array([0.5, 1.0, 1.5, 2.0, 3.0])
kw_bj = species_kernels(0.0, pt_prof_grid, 0.0, M_LAM)[0]
kw_bj_exact = (np.hypot(M_LAM, pt_prof_grid) + M_LAM) / (4.0 * M_LAM)
assert float(np.max(np.abs(kw_bj - kw_bj_exact))) < 1e-15

# Exact pT-dependence P_Lam(pT; |y|) over pT in [0.5, 3.0] GeV/c for sig_f=0.95 & 1.25, T=145 MeV
yg_pt = np.linspace(-1.0, 1.0, 41)
yfg_pt = np.linspace(-4.5, 4.5, 451)
Y_pt, YF_pt = np.meshgrid(yg_pt, yfg_pt, indexing="ij")
pt_diag = {}
for sig_f_p in (0.95, 1.25):
    T_p = 0.145
    om = {k: [] for k in ("const_wzx", "rise_wzx", "odd_wtx", "odd_she", "sipu", "sipt")}
    o0 = {k: [] for k in om}; o12 = {k: [] for k in om}
    for pt in pt_prof_grid:
        mT = math.hypot(M_LAM, pt)
        dy_m = Y_pt - YF_pt
        wm = np.cosh(dy_m) * np.exp(-mT * np.cosh(dy_m) / T_p) * np.exp(-0.5 * (YF_pt / sig_f_p)**2)
        Wm = np.sum(wm)
        kw, kt, ks, ksu, kst = species_kernels(Y_pt, pt, YF_pt, M_LAM)
        om["const_wzx"].append(float(np.sum(wm * kw) / Wm))
        om["rise_wzx"].append(float(np.sum(wm * kw * (1.0 + 0.5 * YF_pt**2)) / Wm))
        om["odd_wtx"].append(float(np.sum(wm * kt * YF_pt) / Wm))
        om["odd_she"].append(float(np.sum(wm * ks * (-YF_pt)) / Wm))
        om["sipu"].append(float(np.sum(wm * ksu) / Wm))
        om["sipt"].append(float(np.sum(wm * kst) / Wm))
        for yv, dct in ((0.0, o0), (1.2, o12)):
            dy1 = yv - yfg_pt
            w1 = np.cosh(dy1) * np.exp(-mT * np.cosh(dy1) / T_p) * np.exp(-0.5 * (yfg_pt / sig_f_p)**2)
            W1 = np.sum(w1)
            kw1, kt1, ks1, ksu1, kst1 = species_kernels(yv, pt, yfg_pt, M_LAM)
            dct["const_wzx"].append(float(np.sum(w1 * kw1) / W1))
            dct["rise_wzx"].append(float(np.sum(w1 * kw1 * (1.0 + 0.5 * yfg_pt**2)) / W1))
            dct["odd_wtx"].append(float(np.sum(w1 * kt1 * yfg_pt) / W1))
            dct["odd_she"].append(float(np.sum(w1 * ks1 * (-yfg_pt)) / W1))
            dct["sipu"].append(float(np.sum(w1 * ksu1) / W1))
            dct["sipt"].append(float(np.sum(w1 * kst1) / W1))
    om = {k: np.array(v) for k, v in om.items()}
    o0 = {k: np.array(v) for k, v in o0.items()}
    o12 = {k: np.array(v) for k, v in o12.items()}
    print(f"  Gaussian fireball pT profiles (sig_f={sig_f_p:.2f}, T=145 MeV, |y|<1; linear slope over BES-II window 0.5-2.0 GeV/c):")
    ch_res = {}
    for k in ("const_wzx", "rise_wzx", "odd_wtx", "odd_she", "sipu", "sipt"):
        sl_wzx = float(np.polyfit(pt_prof_grid[:4], om[k][:4], 1)[0]) / om["const_wzx"][1]
        sl_self = float(np.polyfit(pt_prof_grid[:4], om[k][:4], 1)[0]) / om[k][1]
        k2_pt = (o12[k] / o0[k] - 1.0) / 1.44 if k == "rise_wzx" else (o12[k] - o0[k]) / (1.44 * o0["const_wzx"])
        ch_res[k] = (om[k], sl_wzx, sl_self, k2_pt)
        lbl_sl = f"beta_self={sl_self:+.4f}" if k in ("const_wzx", "rise_wzx") else f"s_pT/P_zx={sl_wzx:+.4f}"
        print(f"    {k:10s}: |y|<1(0.5,1,2,3)=[{om[k][0]:+.4f},{om[k][1]:+.4f},{om[k][3]:+.4f},{om[k][4]:+.4f}] | "
              f"{lbl_sl} | k2(0.5,1,2,3)=[{k2_pt[0]:+.4f},{k2_pt[1]:+.4f},{k2_pt[3]:+.4f},{k2_pt[4]:+.4f}]")
    # Single-gradient-driver joint (pT, |y|) test: const_wzx + c * X matching k2_ac=+0.421 at pT=1.0 GeV/c
    R_tgt = 1.0 + 1.44 * k2_ac
    drv = {}
    for ch in ("odd_wtx", "odd_she", "sipu", "sipt"):
        c_req = (R_tgt * o0["const_wzx"][1] - o12["const_wzx"][1]) / (o12[ch][1] - R_tgt * o0[ch][1])
        P_mix = om["const_wzx"] + c_req * om[ch]
        beta_mix = float(np.polyfit(pt_prof_grid[:4], P_mix[:4], 1)[0]) / P_mix[1]
        drv[ch] = (c_req, beta_mix, float(P_mix[3]))
    print(f"    Single-driver match to k2_acc={k2_ac:+.3f} (const_wzx + c*X -> beta_pT(|y|<1)): "
          + ", ".join(f"{ch}(c={drv[ch][0]:+.2f}): {drv[ch][1]:+.3f}" for ch in ("odd_wtx", "odd_she", "sipu", "sipt")))
    # Exact 2x2 two-channel homogeneous feasibility solver: const_wzx + a*X_rise + b*X_sip matching BOTH k2_acc & beta_pT(7.7+9.2)
    x4 = pt_prof_grid[:4]; w_sl = (x4 - np.mean(x4)) / np.sum((x4 - np.mean(x4))**2)
    yf2_om = 2.0 * (om["rise_wzx"] - om["const_wzx"])
    yf2_o0 = 2.0 * (o0["rise_wzx"] - o0["const_wzx"])
    yf2_o12 = 2.0 * (o12["rise_wzx"] - o12["const_wzx"])
    rise_map = {"yf2_wzx": (yf2_om, yf2_o0, yf2_o12),
                "odd_wtx": (om["odd_wtx"], o0["odd_wtx"], o12["odd_wtx"]),
                "odd_she": (om["odd_she"], o0["odd_she"], o12["odd_she"])}
    two_ch = {}
    for rnm, (rom, r0, r12) in rise_map.items():
        for snm in ("sipu", "sipt"):
            som, s0, s12 = om[snm], o0[snm], o12[snm]
            A2 = np.array([
                [r12[1] - R_tgt * r0[1], s12[1] - R_tgt * s0[1]],
                [float(np.dot(w_sl, rom[:4])) - bp_lo * rom[1], float(np.dot(w_sl, som[:4])) - bp_lo * som[1]],
            ])
            rhs2 = np.array([
                R_tgt * o0["const_wzx"][1] - o12["const_wzx"][1],
                bp_lo * om["const_wzx"][1] - float(np.dot(w_sl, om["const_wzx"][:4])),
            ])
            a_s, b_s = np.linalg.solve(A2, rhs2)
            P_m = om["const_wzx"] + a_s * rom + b_s * som
            P0_m = o0["const_wzx"][1] + a_s * r0[1] + b_s * s0[1]
            P12_m = o12["const_wzx"][1] + a_s * r12[1] + b_s * s12[1]
            k2_chk = (P12_m / P0_m - 1.0) / 1.44
            bp_chk = float(np.polyfit(x4, P_m[:4], 1)[0]) / P_m[1]
            assert abs(k2_chk - k2_ac) < 1e-12 and abs(bp_chk - bp_lo) < 1e-12
            two_ch[(rnm, snm)] = (float(a_s), float(b_s), float(P_m[3]/P_m[1]), float(P_m[4]/P_m[1]),
                                  float(P0_m / o0["const_wzx"][1] - 1.0))
    print(f"    Two-channel exact joint match (k2_acc={k2_ac:+.4f}, beta_pT={bp_lo:+.4f}; const_wzx + a*rise + b*SIP):")
    for (rnm, snm), (a_s, b_s, r20, r30, dp0) in two_ch.items():
        print(f"      {rnm:7s} + {snm:4s}: a={a_s:+.3f}, b(xi_xz/w_zx)={b_s:+.3f} | P(2)/P(1)={r20:.3f}, P(3)/P(1)={r30:.3f} | dP0(y=0)={dp0*100:+5.1f}%")
    pt_diag[sig_f_p] = (ch_res, drv, two_ch)

assert abs(pt_diag[0.95][0]["const_wzx"][2] - 0.2482) < 0.002
assert abs(pt_diag[0.95][0]["rise_wzx"][2] - 0.2370) < 0.002
assert abs(pt_diag[0.95][0]["sipu"][1] - (-0.3769)) < 0.003
assert abs(pt_diag[0.95][0]["sipt"][1] - (-0.3830)) < 0.003
assert abs(pt_diag[1.25][0]["const_wzx"][2] - 0.2456) < 0.002
assert abs(pt_diag[1.25][0]["rise_wzx"][2] - 0.2296) < 0.002
assert abs(pt_diag[1.25][0]["sipu"][1] - (-0.3797)) < 0.003
assert abs(pt_diag[1.25][0]["sipt"][1] - (-0.3860)) < 0.003
assert pt_diag[0.95][1]["odd_wtx"][1] > 0.40 and pt_diag[0.95][1]["odd_she"][1] > 0.39
assert pt_diag[0.95][1]["sipu"][2] < -0.5 and pt_diag[0.95][1]["sipt"][2] < 0.0
assert pt_diag[1.25][1]["odd_wtx"][1] > 0.45 and pt_diag[1.25][1]["odd_she"][1] > 0.44
assert pt_diag[1.25][1]["sipu"][2] < -1.0 and pt_diag[1.25][1]["sipt"][2] < -0.2
assert abs(pt_diag[0.95][0]["odd_wtx"][3][4] / pt_diag[0.95][0]["odd_wtx"][3][0] - 2.86) < 0.03
assert abs(pt_diag[1.25][0]["odd_wtx"][3][4] / pt_diag[1.25][0]["odd_wtx"][3][0] - 3.75) < 0.04
assert abs(pt_diag[0.95][0]["sipt"][3][4] / pt_diag[0.95][0]["sipt"][3][0] - 0.75) < 0.02
# Assert two-channel joint feasibility findings: strictly positive P(3)/P(1)>0.40 ONLY for O(1) SIP b in [1.23, 1.52] & 19-43% midrapidity suppression
for sf_k in (0.95, 1.25):
    for (rnm, snm), (a_s, b_s, r20, r30, dp0) in pt_diag[sf_k][2].items():
        assert 1.23 < b_s < 1.53 and r20 > 0.70 and r30 > 0.42 and -0.45 < dp0 < -0.15

# Vectorized exact 4D Levi-Civita radial transverse flow u^r check for uniform tilde_varpi_{zx}=1 (y=y_f=0, T=145 MeV)
def radial_flow_wzx_vec(v_r, T_fo=0.145, pt_arr=pt_prof_grid, isochronous=False):
    W_t = np.zeros((4, 4)); W_t[3, 1] = 1.0; W_t[1, 3] = -1.0
    phis_r = np.linspace(0, 2.0 * np.pi, 32, endpoint=False)
    phis_p = np.linspace(0, 2.0 * np.pi, 32, endpoint=False)
    # Build boost matrices L(phi_r) and L_inv(phi_r) for all 32 ring angles
    Nr = len(phis_r); Np = len(phis_p)
    u_dn_all = np.zeros((Nr, 4))
    c_all = np.zeros((Nr, 4, 4))
    g_r = 1.0 / math.sqrt(1.0 - v_r**2) if v_r > 0.0 else 1.0
    for ir, phr in enumerate(phis_r):
        b = np.array([v_r * math.cos(phr), v_r * math.sin(phr), 0.0])
        L = np.eye(4); Linv = np.eye(4)
        if v_r > 1e-14:
            L[0, 0] = g_r; L[0, 1:] = g_r * b; L[1:, 0] = g_r * b
            L[1:, 1:] += ((g_r - 1.0) / (v_r**2)) * np.outer(b, b)
            Linv[0, 0] = g_r; Linv[0, 1:] = -g_r * b; Linv[1:, 0] = -g_r * b
            Linv[1:, 1:] += ((g_r - 1.0) / (v_r**2)) * np.outer(b, b)
        u_dn_all[ir] = g_met @ L[:, 0]
        W_lab = Linv.T @ W_t @ Linv
        c_all[ir] = np.einsum("mnrs,rn->ms", eps, W_lab) / (4.0 * M_LAM)
    out = []
    for pt in pt_arr:
        mT = math.hypot(M_LAM, pt)
        p_up = np.column_stack([np.full(Np, mT), pt * np.cos(phis_p), pt * np.sin(phis_p), np.zeros(Np)])
        p_dn = p_up * np.array([1.0, -1.0, -1.0, -1.0])
        pdotu = np.einsum("pa,ra->rp", p_up, u_dn_all)
        w = (mT if isochronous else pdotu) * np.exp(-pdotu / T_fo)
        P4 = np.einsum("rma,pa->rpm", c_all, p_dn)
        Pstar_y = P4[:, :, 2] - p_up[None, :, 2] * P4[:, :, 0] / (mT + M_LAM)
        out.append(float(np.sum(w * Pstar_y) / np.sum(w)))
    return np.array(out)

rf_beta = {}
rf_beta_iso = {}
print("  4D Levi-Civita radial-flow u^r effect on uniform tilde_varpi_zx=1 (y=y_f=0, T=145 MeV; dSigma~u_mu vs isochronous):")
for vr in (0.0, 0.35, 0.50):
    vals_vr = radial_flow_wzx_vec(vr, isochronous=False)
    vals_iso = radial_flow_wzx_vec(vr, isochronous=True)
    if vr == 0.0:
        assert float(np.max(np.abs(vals_vr - kw_bj_exact))) < 1e-14
        assert float(np.max(np.abs(vals_iso - kw_bj_exact))) < 1e-14
    sl_vr = float(np.polyfit(pt_prof_grid[:4], vals_vr[:4], 1)[0]) / vals_vr[1]
    sl_iso = float(np.polyfit(pt_prof_grid[:4], vals_iso[:4], 1)[0]) / vals_iso[1]
    rf_beta[vr] = (vals_vr, sl_vr)
    rf_beta_iso[vr] = (vals_iso, sl_iso)
    rel_diff = (sl_iso / sl_vr - 1.0) * 100.0
    print(f"    v_r={vr:.2f}: P(0.5,1,1.5,2,3)={np.round(vals_vr, 4)} -> beta_pT(0.5-2.0)={sl_vr:+.4f} (GeV/c)^-1 "
          f"({(sl_vr/rf_beta[0.0][1]-1)*100:+.1f}% vs v_r=0) | isochronous={sl_iso:+.4f} ({rel_diff:+.2f}%)")
assert abs(rf_beta[0.0][1] - 0.2734) < 0.002 and abs(rf_beta[0.35][1] - 0.1539) < 0.002 and abs(rf_beta[0.50][1] - 0.0963) < 0.002
assert abs(rf_beta_iso[0.35][1] / rf_beta[0.35][1] - 1.0) < 0.015 and abs(rf_beta_iso[0.50][1] / rf_beta[0.50][1] - 1.0) < 0.025

# Combined radial-flow u^r + homogeneous SIP_u/SIP_t test: does v_r reduce the O(1) SIP ratio b needed for beta_pT=-0.2628?
def radial_flow_sip_vec(v_r, T_fo=0.145, pt_arr=pt_prof_grid):
    xi_t = np.zeros((4, 4)); xi_t[1, 3] = xi_t[3, 1] = 1.0
    phis_r = np.linspace(0, 2.0 * np.pi, 32, endpoint=False)
    phis_p = np.linspace(0, 2.0 * np.pi, 32, endpoint=False)
    Nr, Np = len(phis_r), len(phis_p)
    u_dn = np.zeros((Nr, 4)); xi_lab = np.zeros((Nr, 4, 4))
    g_r = 1.0 / math.sqrt(1.0 - v_r**2) if v_r > 0.0 else 1.0
    for ir, phr in enumerate(phis_r):
        b = np.array([v_r * math.cos(phr), v_r * math.sin(phr), 0.0])
        L = np.eye(4); Linv = np.eye(4)
        if v_r > 1e-14:
            L[0, 0] = g_r; L[0, 1:] = g_r * b; L[1:, 0] = g_r * b; L[1:, 1:] += ((g_r - 1.0) / (v_r**2)) * np.outer(b, b)
            Linv[0, 0] = g_r; Linv[0, 1:] = -g_r * b; Linv[1:, 0] = -g_r * b; Linv[1:, 1:] += ((g_r - 1.0) / (v_r**2)) * np.outer(b, b)
        u_dn[ir] = g_met @ L[:, 0]; xi_lab[ir] = Linv.T @ xi_t @ Linv
    t_dn = np.array([1.0, 0.0, 0.0, 0.0])
    out_u, out_t = [], []
    for pt in pt_arr:
        mT = math.hypot(M_LAM, pt)
        p_up = np.column_stack([np.full(Np, mT), pt * np.cos(phis_p), pt * np.sin(phis_p), np.zeros(Np)])
        p_dn = p_up * np.array([1.0, -1.0, -1.0, -1.0])
        pdotu = np.einsum("pa,ra->rp", p_up, u_dn)
        w = pdotu * np.exp(-pdotu / T_fo); Wsum = np.sum(w)
        pxi = np.einsum("ps,rsa->rpa", p_up, xi_lab)
        Pu4 = np.einsum("mnab,pn,rb,rpa->rpm", eps, p_dn, u_dn, pxi) / (2.0 * M_LAM * pdotu[:, :, None])
        Pt4 = np.einsum("mnab,pn,b,rpa->rpm", eps, p_dn, t_dn, pxi) / (2.0 * M_LAM * mT)
        out_u.append(float(np.sum(w * (Pu4[:, :, 2] - p_up[None, :, 2] * Pu4[:, :, 0] / (mT + M_LAM))) / Wsum))
        out_t.append(float(np.sum(w * (Pt4[:, :, 2] - p_up[None, :, 2] * Pt4[:, :, 0] / (mT + M_LAM))) / Wsum))
    return np.array(out_u), np.array(out_t)

print("  Combined radial-flow u^r + homogeneous SIP (y=y_f=0, T=145 MeV; required b=xi_xz/w_zx for beta_pT=-0.2628):")
rf_sip_req = {}
x4_rf = pt_prof_grid[:4]; w_sl_rf = (x4_rf - np.mean(x4_rf)) / np.sum((x4_rf - np.mean(x4_rf))**2)
for vr in (0.0, 0.35, 0.50):
    pw = rf_beta[vr][0]; psu, pst = radial_flow_sip_vec(vr)
    su = float(np.dot(w_sl_rf, psu[:4])) / pw[1]; st = float(np.dot(w_sl_rf, pst[:4])) / pw[1]
    bu = (bp_lo * pw[1] - float(np.dot(w_sl_rf, pw[:4]))) / (float(np.dot(w_sl_rf, psu[:4])) - bp_lo * psu[1])
    bt = (bp_lo * pw[1] - float(np.dot(w_sl_rf, pw[:4]))) / (float(np.dot(w_sl_rf, pst[:4])) - bp_lo * pst[1])
    rf_sip_req[vr] = (bu, bt, su, st)
    print(f"    v_r={vr:.2f}: s_sipu/Pw={su:+.4f}, s_sipt/Pw={st:+.4f} -> req b(SIP_u)={bu:+.3f}, req b(SIP_t)={bt:+.3f}")
# Radial blue-shifting suppresses SIP slope even faster than w_zx, INCREASING required b monotonically with v_r!
assert rf_sip_req[0.50][0] > rf_sip_req[0.35][0] > rf_sip_req[0.0][0] > 1.15
assert rf_sip_req[0.50][1] > rf_sip_req[0.35][1] > rf_sip_req[0.0][1] > 1.15


# ==============================================================================
# SECTION 4: THEORETICAL AUDITS (3FD LORENTZ-NON-COVARIANCE & CLVISC DEGENERACY)
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 4: THEORETICAL AUDITS (3FD COVARIANCE & SMASH+CLVisc KINEMATICS)")
print("=" * 78)

# 4A. 3FD exact covariant isochronous Cooper-Frye identity (arbitrary u^mu & varpi_{mu nu})
ch, sh = math.cosh(0.7), math.sinh(0.7)
vx = 0.35; gT = 1.0 / math.sqrt(1.0 - vx**2)
L_arb = boost_z(0.7) @ np.array([[gT, gT*vx, 0, 0], [gT*vx, gT, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
u_up = L_arb @ np.array([1.0, 0.0, 0.0, 0.0]); u_dn = g_met @ u_up
A_rnd = np.random.default_rng(42).normal(size=(4, 4))
W_arb = 0.5 * (A_rnd - A_rnd.T)

T_cov = 0.120; z_cov = M_LAM / T_cov
hm_cov = special.kn(3, z_cov) / special.kn(2, z_cov); pm_cov = 1.0 / z_cov
T0_dn_ov_mrho = hm_cov * u_dn - (pm_cov / u_up[0]) * np.array([1.0, 0.0, 0.0, 0.0])
P_lab_ana = 0.25 * np.einsum("mnrs,rn,s->m", eps, W_arb, T0_dn_ov_mrho)

p_g = np.linspace(1e-4, 4.5, 180); dp_g = p_g[1] - p_g[0]
mu_g, mu_w = np.polynomial.legendre.leggauss(32)
phi_g = np.linspace(0, 2 * np.pi, 28, endpoint=False); dphi_g = 2 * np.pi / len(phi_g)
PG, MUG, PHIG = np.meshgrid(p_g, mu_g, phi_g, indexing="ij")
EtG = np.hypot(M_LAM, PG)
pt4 = np.stack([EtG, PG*np.sqrt(1-MUG**2)*np.cos(PHIG), PG*np.sqrt(1-MUG**2)*np.sin(PHIG), PG*MUG], axis=-1)
p4_up = np.tensordot(pt4, L_arb.T, axes=([-1], [0]))
EG = p4_up[..., 0]
p4_dn = p4_up * np.array([1.0, -1.0, -1.0, -1.0])
wtG = np.exp(-EtG / T_cov) * (EG / EtG) * PG**2 * dp_g * mu_w[None, :, None] * dphi_g
c_mat = np.einsum("mnrs,rn->ms", eps, W_arb) / (4.0 * M_LAM)
P_lab_num = np.sum(wtG[..., None] * np.tensordot(p4_dn, c_mat.T, axes=([-1], [0])), axis=(0, 1, 2)) / np.sum(wtG)
cov_err = float(np.max(np.abs(P_lab_ana - P_lab_num)))

# Also verify exact longitudinal formula WITH nonzero tilde_varpi_{tx} against 3D quadrature
L_z07 = boost_z(0.7); Linv_z07 = boost_z(-0.7)
W_t07 = np.zeros((4, 4)); W_t07[3, 1] = 1.0; W_t07[1, 3] = -1.0; W_t07[0, 1] = 0.4; W_t07[1, 0] = -0.4
W_l07 = Linv_z07.T @ W_t07 @ Linv_z07
p4_z = np.tensordot(pt4, L_z07.T, axes=([-1], [0]))
EGz = p4_z[..., 0]; wtGz = np.exp(-EtG / T_cov) * (EGz / EtG) * PG**2 * dp_g * mu_w[None, :, None] * dphi_g
c_z = np.einsum("mnrs,rn->ms", eps, W_l07) / (4.0 * M_LAM)
Pz_num = float(np.sum(wtGz * np.tensordot(p4_z * np.array([1,-1,-1,-1]), c_z.T, axes=([-1],[0]))[..., 2]) / np.sum(wtGz))
Pz_ana = 0.5 * ((hm_cov - pm_cov) * 1.0 + pm_cov * math.tanh(0.7) * 0.4)
cov_err_tx = abs(Pz_num - Pz_ana)
print(f"[Audit 4A: 3FD Covariant Identity] arbitrary (u,W) 3D-quad err = {cov_err:.2e}; nonzero w_tx=0.4 err = {cov_err_tx:.2e}")
assert cov_err < 1e-6 and cov_err_tx < 1e-6

print("  Idealized pure-spatial-vorticity (r_t=0) Ivanov factor R_Iv(y_h, T=120 MeV): " +
      ", ".join(f"y_h={yh:.1f}: {R_ivanov(yh, 0.120, 0.0):.3f}x" for yh in [0.0, 0.5, 0.7, 1.0, 1.3, 1.5, 2.0]))
print("  Sensitivity of R_Iv(y_h=0.7, T=120 MeV) to r_t = tilde_varpi_tx/tilde_varpi_zx: " +
      ", ".join(f"r_t={rt:+.1f}: {R_ivanov(0.7, 0.120, rt):.3f}x" for rt in [-0.3, 0.0, +0.3, +0.5]))
assert abs(R_ivanov(0.7, 0.120, 0.0) - 1.517) < 0.005 and abs(R_ivanov(1.3, 0.120, 0.0) - 3.500) < 0.01

# Full 3D numerical quadrature of rest-frame <P^{*y}>_exact(y_h, T; r_t) vs lab-frame R_Iv
# Reuses precomputed 3D (p, mu, phi) grid pt4 to verify both y_h and r_t scans cleanly & rapidly.
def quad_3d_rest_frame(yh, T=0.120, r_t=0.0):
    Lz = boost_z(yh); Linvz = boost_z(-yh)
    Wt = np.zeros((4, 4)); Wt[3, 1] = 1.0; Wt[1, 3] = -1.0; Wt[0, 1] = r_t; Wt[1, 0] = -r_t
    Wl = Linvz.T @ Wt @ Linvz
    p4u = np.tensordot(pt4, Lz.T, axes=([-1], [0]))
    Eg = p4u[..., 0]; pyg = p4u[..., 2]
    p4d = p4u * np.array([1.0, -1.0, -1.0, -1.0])
    wt = np.exp(-EtG / T) * (Eg / EtG) * PG**2 * dp_g * mu_w[None, :, None] * dphi_g
    cm = np.einsum("mnrs,rn->ms", eps, Wl) / (4.0 * M_LAM)
    P4 = np.tensordot(p4d, cm.T, axes=([-1], [0]))
    Wsum = float(np.sum(wt))
    Plab = float(np.sum(wt * P4[..., 2]) / Wsum)
    Pstar = float(np.sum(wt * (P4[..., 2] - pyg * P4[..., 0] / (Eg + M_LAM))) / Wsum)
    return Plab, Pstar

Plab0_3d, Pstar0_3d = quad_3d_rest_frame(0.0, 0.120, 0.0)
Piv0_120 = (1.0 / 6.0) * (1.0 + 2.0 * (hm_cov - pm_cov))
assert abs(Piv0_120 - Pstar0_3d) < 1e-6  # Exact rest-frame isotropy identity at y_h=0: P_Iv(0) == <P^*y>(0)
rf_yh_shifts = {}
rf_yh_str = []
for yh in [0.7, 1.0, 1.3, 1.5, 2.0]:
    ch_y, sh_y = math.cosh(yh), math.sinh(yh)
    Piv_y = (1.0 / 6.0) * (1.0 + 2.0 * (hm_cov * ch_y - pm_cov / ch_y)) * ch_y
    _, Ps_y = quad_3d_rest_frame(yh, 0.120, 0.0)
    R_star = Piv_y / Ps_y  # Identical to (Piv_y/Piv0)/(Ps_y/Pstar0) since Piv0 == Pstar0
    R_lab = float(R_ivanov(yh, 0.120, 0.0))
    sh_pct = (R_star / R_lab - 1.0) * 100.0
    rf_yh_shifts[yh] = (R_lab, R_star, sh_pct)
    rf_yh_str.append(f"y_h={yh:.1f}: {R_star:.3f}x ({sh_pct:+.2f}%)")
print(f"  3D rest-frame <P^*y>_exact check (T=120 MeV, P_Iv(0)=<P^*y>(0)={Pstar0_3d:.6f}, err={abs(Piv0_120-Pstar0_3d):.2e}):")
print("    r_t=0 scan   : " + ", ".join(rf_yh_str))

rf_rt_shifts = {}
rf_rt_str = []
for rt in [-0.3, 0.0, +0.3, +0.5]:
    ch_7, sh_7 = math.cosh(0.7), math.sinh(0.7)
    Piv_rt = (1.0 / 6.0) * (1.0 + 2.0 * (hm_cov * ch_7 - pm_cov / ch_7)) * (ch_7 - sh_7 * rt)
    _, Ps_rt = quad_3d_rest_frame(0.7, 0.120, rt)
    R_star = Piv_rt / Ps_rt
    R_lab = float(R_ivanov(0.7, 0.120, rt))
    sh_pct = (R_star / R_lab - 1.0) * 100.0
    rf_rt_shifts[rt] = (R_lab, R_star, sh_pct)
    rf_rt_str.append(f"r_t={rt:+.1f}: {R_star:.3f}x ({sh_pct:+.2f}%)")
print("    r_t@y_h=0.7  : " + ", ".join(rf_rt_str))
assert abs(rf_yh_shifts[0.7][2] - 0.49) < 0.03 and abs(rf_yh_shifts[1.0][2] - 0.93) < 0.03
assert abs(rf_yh_shifts[1.3][2] - 1.42) < 0.03 and abs(rf_yh_shifts[1.5][2] - 1.76) < 0.03 and abs(rf_yh_shifts[2.0][2] - 2.53) < 0.05
assert abs(rf_rt_shifts[-0.3][1] - 1.853) < 0.005 and abs(rf_rt_shifts[0.0][1] - 1.524) < 0.005
assert abs(rf_rt_shifts[0.3][1] - 1.214) < 0.005 and abs(rf_rt_shifts[0.5][1] - 1.016) < 0.005

# Idealized pure-spatial-vorticity estimate + Glauber N_part(b) weighting for 3FD 3 GeV (2504.12200v2)
R_AU, A_AU, N_AU = 6.38, 0.535, 197.0
r_tab = np.linspace(0, 14, 250); z_tab = np.linspace(-14, 14, 301)
rho_ws = 1.0 / (1.0 + np.exp((np.hypot(r_tab[:, None], z_tab[None, :]) - R_AU) / A_AU))
Tu = np.trapezoid(rho_ws, z_tab, axis=1)
T_ws = Tu * (N_AU / (2 * np.pi * np.trapezoid(r_tab * Tu, r_tab)))
def get_T_ws(r): return np.interp(r, r_tab, T_ws, right=0.0)
xs_g = np.linspace(-10, 10, 101); dx_g = xs_g[1] - xs_g[0]
XXg, YYg = np.meshgrid(xs_g, xs_g, indexing="ij")
npart_3 = np.array([
    float(np.sum(
        get_T_ws(np.hypot(XXg+bv/2, YYg)) * (1 - (1 - 4.3*get_T_ws(np.hypot(XXg-bv/2, YYg))/N_AU)**N_AU)
        + get_T_ws(np.hypot(XXg-bv/2, YYg)) * (1 - (1 - 4.3*get_T_ws(np.hypot(XXg+bv/2, YYg))/N_AU)**N_AU)
    ) * dx_g**2)
    for bv in b_arr
])
fd3_30_raw = (b_arr @ FD3_30_BY_B) / np.sum(b_arr)
fd3_30_npt_raw = ((b_arr * npart_3) @ FD3_30_BY_B) / np.sum(b_arr * npart_3)
fd3_30_cov = fd3_30_raw / R_ivanov(FD3_30_Y, T=0.110, r_t=0.0)
fd3_30_cov_npt = fd3_30_npt_raw / R_ivanov(FD3_30_Y, T=0.110, r_t=0.0)

def chi2_star3_5bins(prof):
    return sum(((v - float(np.interp(abs(y), FD3_30_Y, prof)))**2) / (st**2 + sy**2) for y, v, st, sy in STAR_30_Y[:5])

c2_3fd_raw = chi2_star3_5bins(fd3_30_raw)
c2_3fd_npt_only = chi2_star3_5bins(fd3_30_npt_raw)
c2_3fd_cov = chi2_star3_5bins(fd3_30_cov)
c2_3fd_npt = chi2_star3_5bins(fd3_30_cov_npt)
print(f"  3FD 3 GeV vs STAR (|y|<=0.7, 5 bins): RAW chi2={c2_3fd_raw:.2f} | N_part-only={c2_3fd_npt_only:.2f} | "
      f"Ideal r_t=0 Cov={c2_3fd_cov:.2f} | Ideal r_t=0 Cov+N_part={c2_3fd_npt:.2f}")
print(f"    Idealized (r_t=0) Cov+N_part profile at y_h=[0,0.3,0.5,0.7]: {np.round(fd3_30_cov_npt, 3)}%")
for r0 in [-0.3, 0.0, +0.3, +0.5]:
    prof_rt = fd3_30_npt_raw / R_ivanov(FD3_30_Y, T=0.110, r_t=r0 * np.tanh(FD3_30_Y / 0.5))
    print(f"    Sensitivity r_t(y_h)={r0:+.1f}*tanh(y_h/0.5): {np.round(prof_rt, 3)}%, chi2/5={chi2_star3_5bins(prof_rt):.2f}")
assert c2_3fd_raw > 10.0 and c2_3fd_npt < 3.0 and fd3_30_cov_npt[3] < fd3_30_cov_npt[2]

# 4B. SMASH+CLVisc (2606.10341v2) finite-support Cooper-Frye kinematic degeneracy test
#     (Demonstrates sufficiency/degeneracy with constant tilde_varpi_zx, NOT proof that CLVisc vorticity is constant!)
def box_const_vort(Y_eval, Y_edge, T_fo=0.150):
    yf = np.linspace(-Y_edge, Y_edge, 601)
    out = []
    for yv in Y_eval:
        w = np.cosh(yv - yf) * np.exp(-mT_r * np.cosh(yv - yf) / T_fo)
        out.append(float(np.sum(w * Py_star_exact(yv, pT_r, yf)) / np.sum(w)))
    out = np.array(out)
    return out / out[0]

print("[Audit 4B: Finite-support Cooper-Frye constant-vorticity degeneracy vs CLVisc (2606.10341v2)]")
for e in [7.7, 9.2, 11.5, 14.6]:
    yb = math.acosh(e / (2.0 * M_N))
    clv_r = CLVISC_LAM[e] / CLVISC_LAM[e][0]
    res_ye = optimize.minimize_scalar(lambda ye: float(np.sum((box_const_vort(CLVISC_Y, ye) - clv_r)**2)),
                                      bounds=(0.9, 2.3), method="bounded")
    box_r = box_const_vort(CLVISC_Y, res_ye.x)
    merr = float(np.max(np.abs(box_r - clv_r)))
    print(f"  {e:4.1f} GeV (y_b={yb:.2f}, Y_edge={res_ye.x:.2f}): CLV(2.0/0)={clv_r[5]:.3f} vs Box={box_r[5]:.3f} | "
          f"CLV(2.5/0)={clv_r[6]:.3f} vs Box={box_r[6]:.3f} | max_err={merr:.3f}")
    assert merr < 0.05


# ==============================================================================
# SECTION 5: SIX-MODEL QUANTITATIVE DISCRIMINATION TABLE (INSIDE |y| <= 1.2)
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 5: SIX-MODEL QUANTITATIVE DISCRIMINATION TABLE (GLS chi^2)")
print("=" * 78)

def test_model_gls(name, energies, data_dict, model_fn, r_uncorr=0.020):
    pts, C = build_cov(energies, data_dict, r_uncorr=r_uncorr)
    Ci = np.linalg.inv(C)
    y_obs = np.array([p[3] for p in pts])
    m_raw = np.array([model_fn(p[1], p[2]) for p in pts])
    c2_abs = float((y_obs - m_raw) @ Ci @ (y_obs - m_raw))
    nE = len(energies)
    eidx = np.array([p[0] for p in pts])
    X = np.zeros((len(pts), nE))
    for i in range(len(pts)):
        X[i, eidx[i]] = m_raw[i]
    s_opt = np.linalg.solve(X.T @ Ci @ X, X.T @ Ci @ y_obs)
    c2_shp = float((y_obs - X @ s_opt) @ Ci @ (y_obs - X @ s_opt))
    ndf = len(pts) - nE
    pval = float(stats.chi2.sf(c2_shp, ndf))
    z_eq = float(stats.norm.isf(pval / 2.0)) if pval > 1e-300 else 38.0
    print(f"  {name:44s} | abs={c2_abs:6.2f}/{len(pts):2d} | shp={c2_shp:6.2f}/{ndf:2d} (p={pval:.2e}, {z_eq:4.2f}sig)")
    return c2_abs, c2_shp, ndf, z_eq

clv_f = {e: interp1d(CLVISC_Y, CLVISC_LAM[e], fill_value="extrapolate") for e in CLVISC_LAM}
liang_f = {e: interp1d(LIANG_CURVES[e][0], LIANG_CURVES[e][1], fill_value="extrapolate") for e in LIANG_CURVES}
f_m77_eta = interp1d(MUSIC_77_ETA, MUSIC_77_PY, kind="cubic", fill_value="extrapolate")
f_m200_eta = interp1d(MUSIC_200_ETA, MUSIC_200_PY, kind="cubic", fill_value="extrapolate")
def music_at_y(f_eta, eta_max, y_abs, T_eff):
    pt = np.linspace(0.5, 3.0, 500)
    mT = np.hypot(M_LAM, pt)
    eta = np.arcsinh((mT / pt) * math.sinh(y_abs))
    w = pt * np.exp(-mT / T_eff)
    return float(np.sum(w * f_eta(np.minimum(eta, eta_max))) / np.sum(w))

_, c2_clv_shp, _, z_clv = test_model_gls("SMASH+CLVisc+FD (2606.10341v2, 7.7-17.3)", es5, BES2_LAM_Y, lambda e, y: float(clv_f[e](y)))
_, c2_lng_shp, _, z_lng = test_model_gls("Liang geometric (2611.03044, 9.2-14.6)", [9.2, 11.5, 14.6], BES2_LAM_Y, lambda e, y: float(liang_f[e](y)))
_, c2_mus_shp, _, z_mus = test_model_gls("MUSIC+3DGlauber (2106.08125, 7.7)", [7.7], BES2_LAM_Y, lambda e, y: music_at_y(f_m77_eta, 2.8, y, 0.28))
_, c2_amp_shp, _, z_amp = test_model_gls("AMPT (2105.13481, 7.7)", [7.7], BES2_LAM_Y, lambda e, y: float(np.interp(y, AMPT_Y, AMPT_77_PY)))
_, c2_3fd_shp, _, z_3fd = test_model_gls("3FD RAW varpi+V (2201.04527v2, 7.7)", [7.7], BES2_LAM_Y, lambda e, y: float(np.interp(y, FD3_77_Y, FD3_77_V)))
test_model_gls("3FD ideal r_t=0 R_Iv-corr (7.7)", [7.7], BES2_LAM_Y, lambda e, y: float(np.interp(y, FD3_77_Y, FD3_77_V / R_ivanov(FD3_77_Y, 0.140, 0.0))))
test_model_gls("SMASH HRG EOS (2603.27521, 3.0)", [3.0], ALL_Y, lambda e, y: float(np.interp(y, SMASH_30_Y, SMASH_30_PY)))
test_model_gls("AMPT (2105.13481, 3.0)", [3.0], ALL_Y, lambda e, y: float(np.interp(y, AMPT_Y, AMPT_30_PY)))

# Test MUSIC+3DGlauber (2106.08125 Fig. 10b, f=0.15) directly in eta-space against STAR 200 GeV (1805.04400 Fig. 7)
f_m200_lbar_eta = interp1d(MUSIC_200_ETA, MUSIC_200_LBAR_PY, kind="cubic", fill_value="extrapolate")
pts200_all = []
for si, sp in enumerate(("L", "Lbar")):
    for eta, v, st, sy in STAR_200_ETA_LLBAR[(200.0, sp)]:
        pts200_all.append((si, abs(eta), v, st, sy))
N200 = len(pts200_all); C200 = np.zeros((N200, N200))
for i in range(N200):
    _, _, v, st, sy = pts200_all[i]; rc = min(0.25, sy / v)
    C200[i, i] = st**2 + sy**2
    for j in range(i + 1, N200):
        _, _, vj, _, syj = pts200_all[j]; rcj = min(0.25, syj / vj)
        C200[i, j] = C200[j, i] = (rc * v) * (rcj * vj)
Ci200 = np.linalg.inv(C200)
y200_vec = np.array([p[2] for p in pts200_all])
m200_vec = np.array([float(f_m200_eta(p[1])) if p[0] == 0 else float(f_m200_lbar_eta(p[1])) for p in pts200_all])
c2_m200_abs = float((y200_vec - m200_vec) @ Ci200 @ (y200_vec - m200_vec))
X200 = np.zeros((N200, 2))
for i, p in enumerate(pts200_all): X200[i, p[0]] = m200_vec[i]
s200 = np.linalg.solve(X200.T @ Ci200 @ X200, X200.T @ Ci200 @ y200_vec)
c2_m200_shp = float((y200_vec - X200 @ s200) @ Ci200 @ (y200_vec - X200 @ s200))
p_m200_abs = float(stats.chi2.sf(c2_m200_abs, N200))
p_m200_shp = float(stats.chi2.sf(c2_m200_shp, N200 - 2))
# Also Lambda-only (4 bins)
C200_L = C200[:4, :4]; Ci200_L = np.linalg.inv(C200_L)
y200_L = y200_vec[:4]; m200_L = m200_vec[:4]
c2_m200L_abs = float((y200_L - m200_L) @ Ci200_L @ (y200_L - m200_L))
s200_L = float((m200_L @ Ci200_L @ y200_L) / (m200_L @ Ci200_L @ m200_L))
c2_m200L_shp = float((y200_L - s200_L * m200_L) @ Ci200_L @ (y200_L - s200_L * m200_L))
print(f"  {'MUSIC+3DGlauber (2106.08125, 200 Lam)':44s} | abs={c2_m200L_abs:6.2f}/ 4 | shp={c2_m200L_shp:6.2f}/ 3 (p={stats.chi2.sf(c2_m200L_shp,3):.2e}, {stats.norm.isf(stats.chi2.sf(c2_m200L_shp,3)/2):.2f}sig)")
print(f"  {'MUSIC+3DGlauber (2106.08125, 200 L+Lb)':44s} | abs={c2_m200_abs:6.2f}/ 8 | shp={c2_m200_shp:6.2f}/ 6 (p={p_m200_shp:.2e}, {stats.norm.isf(p_m200_shp/2):.2f}sig)")
assert c2_m200_abs < 3.0 and p_m200_shp > 0.90 and c2_m200L_abs < 2.2

assert z_clv > 5.8 and z_lng > 2.9 and z_amp > 6.5 and z_3fd > 9.5 and z_mus < 2.0


# ==============================================================================
# SECTION 6: FORWARD-RAPIDITY (|y| > 1.2) KINEMATIC CEILINGS, GLAUBER+ OAM
#            PEAKS, NONLINEAR SATURATION & HONEST BOUNDARY ANCHORS
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 6: FORWARD-RAPIDITY KINEMATIC DOMAIN, GLAUBER+ OAM & BENCHMARKS")
print("=" * 78)

def y_nn_ceil(sNN, pT, mH, mR):
    Es = (sNN**2 + mH**2 - mR**2) / (2.0 * sNN)
    mT = math.hypot(mH, pT)
    return math.acosh(Es / mT) if Es > mT else 0.0

def y_fermi_ceil(sNN, pT=0.5, mH=M_LAM, mR=M_N+M_K, pF=P_FERMI):
    yb = math.acosh(sNN / (2.0 * M_N))
    best = 0.0
    for pz1 in np.linspace(-pF, pF, 21):
        E1r = math.hypot(M_N, pz1)
        E1 = math.cosh(yb)*E1r + math.sinh(yb)*pz1
        p1 = math.sinh(yb)*E1r + math.cosh(yb)*pz1
        for pz2 in np.linspace(-pF, pF, 21):
            E2r = math.hypot(M_N, pz2)
            E2 = math.cosh(yb)*E2r - math.sinh(yb)*pz2
            p2 = -math.sinh(yb)*E2r + math.cosh(yb)*pz2
            Et = E1 + E2; Pt = p1 + p2; se = Et**2 - Pt**2
            if se <= (mH + mR)**2: continue
            Es = (se + mH**2 - mR**2) / (2.0 * math.sqrt(se))
            mT = math.hypot(mH, pT)
            if Es <= mT: continue
            yv = 0.5 * math.log((Et + Pt) / (Et - Pt)) + math.acosh(Es / mT)
            if yv > best: best = yv
    return best

SIGMA_NN = {3.0: 4.3, 7.7: 3.1, 9.2: 3.1, 11.5: 3.1, 14.6: 3.15, 17.3: 3.2, 19.6: 3.2, 27.0: 3.3, 200.0: 4.2}
def glauber_plus_ypk(sNN, b=8.4, sigma=1.0):
    yb = math.acosh(sNN / (2.0 * M_N))
    e_bar = 0.2075 + 0.0500 * yb
    sig = SIGMA_NN[sNN]
    xs = np.linspace(-10, 10, 61); dx = xs[1] - xs[0]
    XX, YY = np.meshgrid(xs, xs, indexing="ij")
    TA = get_T_ws(np.hypot(XX + b/2, YY)); TB = get_T_ws(np.hypot(XX - b/2, YY))
    nA = TA * (1 - (1 - sig*TB/N_AU)**N_AU); nB = TB * (1 - (1 - sig*TA/N_AU)**N_AU)
    m = (nA > 1e-6) & (nB > 1e-6)
    xm, nAm, nBm = XX[m], nA[m], nB[m]
    e_g = np.linspace(0.005, 0.995, 120); de = e_g[1] - e_g[0]
    yl = (1.0 - e_g) * yb; ylm = (1.0 - e_bar) * yb
    if abs(ylm - 0.5*yb) < 1e-6: a_q, b_q = 0.0, 1.0/yb
    else:
        den = 2.0 * yb * ylm * (yb - ylm)
        a_q, b_q = (2.0*ylm - yb)/den, (yb**2 - 2.0*ylm**2)/den
    X = a_q*yl**2 + b_q*yl; dX = 2.0*a_q*yl + b_q
    ok = (X > 1e-10) & (X < 1.0 - 1e-10)
    fe = np.zeros_like(e_g)
    fe[ok] = yb * (dX[ok] / (sigma*math.sqrt(2*np.pi)*X[ok]*(1-X[ok]))) * np.exp(-0.5*(np.log(X[ok]/(1-X[ok]))/sigma)**2)
    fe /= np.sum(fe) * de
    ycm = np.arctanh(((nAm - nBm) / (nAm + nBm)) * math.tanh(yb))
    rat = nAm / nBm
    Ye = np.linspace(0.0, yb, 41); Ym = 0.5*(Ye[:-1] + Ye[1:]); dY = Ye[1] - Ye[0]
    dJ = np.zeros(len(Ym))
    for ev, fv in zip(e_g, fe):
        if fv <= 0: continue
        we = fv * de * dx * dx
        sh2, ch2 = math.sinh(2*ev*yb), math.cosh(2*ev*yb)
        YA = ycm + np.arctanh(sh2 / (rat + ch2)); YB = YA - 2*ev*yb
        lam = np.sqrt((nAm**2 + 2*nAm*nBm*math.cosh(2*yb) + nBm**2) / (nAm**2 + 2*nAm*nBm*ch2 + nBm**2))
        for Ya, na in [(YA, nAm), (YB, nBm)]:
            idx = np.searchsorted(Ye, np.abs(Ya)) - 1
            v = (idx >= 0) & (idx < len(Ym))
            if np.any(v):
                wJ = -we * xm[v] * (1.0/0.197327) * lam[v] * M_N * na[v] * np.sinh(Ya[v])
                np.add.at(dJ, idx[v], 0.5 * wJ / dY)
    return yb, float(Ym[np.argmax(dJ)]), float(2.0 * np.sum(dJ[Ym < 1.0]) * dY)

print(f"{'sNN':>6} {'y_b':>6} {'yL_NN':>6} {'yL_F':>6} {'yOm_NN':>7} {'Y_pk(J)':>8} {'J(|Y|<1)':>9}")
for e in [3.0, 7.7, 9.2, 11.5, 14.6, 17.3, 19.6, 27.0, 200.0]:
    yb, ypk, jmid = glauber_plus_ypk(e)
    yL = y_nn_ceil(e, 0.5, M_LAM, M_N + M_K)
    yF = y_fermi_ceil(e, 0.5, M_LAM, M_N + M_K)
    yOm = y_nn_ceil(e, 0.5, M_OM, M_N + 3 * M_K)
    print(f"{e:6.1f} {yb:6.3f} {yL:6.3f} {yF:6.3f} {yOm:7.3f} {ypk:8.2f} {jmid:9.0f}")
    if e == 7.7:
        assert abs(yL - 1.800) < 0.005 and abs(yOm - 1.368) < 0.005 and yF < yb

w_lin10 = optimize.brentq(lambda w: math.tanh(0.5 * w) / (0.5 * w) - 0.90, 0.01, 5.0)
print(f"\nQuantum-statistical nonlinear saturation: P_1/2 = tanh(varpi*/2) <= 1; "
      f">10% linear-response departure for varpi* > {w_lin10:.3f} (P_lin > {50*w_lin10:.1f}%, P_exact > {100*math.tanh(0.5*w_lin10):.1f}%)")
assert abs(50 * w_lin10 - 58.38) < 0.1

print(f"\nParametric vs non-parametric BES-II boundary summaries at |y| <= 1.2:")
print(f"  Non-parametric bin 2 (<|y|>=0.908)/bin 0 (<|y|>=0.193): ACC = {R_ac[1]:.3f} +- {Re_ac[1]:.3f} (95% 1-sided CL > {R_ac[1]-1.6449*Re_ac[1]:.3f})")
print(f"  Non-parametric bin 3 (<|y|>=1.193)/bin 0 (<|y|>=0.193): ACC = {R_ac[2]:.3f} +- {Re_ac[2]:.3f} (95% 1-sided CL > {R_ac[2]-1.6449*Re_ac[2]:.3f})")
print(f"  Parametric quadratic fit evaluated at |y|=1.2 (model-dependent summary): P(1.2)/P0 = {1+k2_ac*1.44:.3f} +- {k2_ac_e*1.44:.3f}")
print(f"  MUSIC+3DGlauber 7.7 GeV (converted to |y|): P(1.2)/P0={music_at_y(f_m77_eta,2.8,1.2,0.28)/music_at_y(f_m77_eta,2.8,0,0.28):.3f}, "
      f"P(1.5)/P0={music_at_y(f_m77_eta,2.8,1.5,0.28)/music_at_y(f_m77_eta,2.8,0,0.28):.3f}, "
      f"P(1.8)/P0={music_at_y(f_m77_eta,2.8,1.8,0.28)/music_at_y(f_m77_eta,2.8,0,0.28):.3f}")
print(f"  MUSIC+3DGlauber 200 GeV (converted to |y|): P(1.0)={music_at_y(f_m200_eta,4.8,1.0,0.35):.3f}%, "
      f"P(2.0)={music_at_y(f_m200_eta,4.8,2.0,0.35):.3f}%, P(2.5)={music_at_y(f_m200_eta,4.8,2.5,0.35):.3f}%, "
      f"P(3.5)={music_at_y(f_m200_eta,4.8,3.5,0.35):.3f}%, P(4.0)={music_at_y(f_m200_eta,4.8,4.0,0.35):.3f}%")
print(f"  MUSIC+3DGlauber 200 GeV Lam vs Lbar (Fig. 10b): eta=0: {MUSIC_200_PY[0]:.3f}% vs {MUSIC_200_LBAR_PY[0]:.3f}% | "
      f"eta=3.6: {MUSIC_200_PY[9]:.3f}% vs {MUSIC_200_LBAR_PY[9]:.3f}% (SHE-driven ordering inversion)")
assert MUSIC_200_PY[0] < MUSIC_200_LBAR_PY[0] and MUSIC_200_PY[9] > MUSIC_200_LBAR_PY[9]

# 6B. Forward-Rapidity (|y| > 1.2) Experimental Falsification Precision Table (3-sigma & 5-sigma)
print("\n[Section 6B: Forward-Rapidity Experimental Falsification Precision Table (3-sigma & 5-sigma)]")
P0_77_exp = float(p0_raw[0])
R_plat_12 = 1.0 + k2_ac * 1.44
P0_77_mus = music_at_y(f_m77_eta, 2.8, 0.0, 0.28)
fd3_77_cov = FD3_77_V / R_ivanov(FD3_77_Y, 0.140, 0.0)

# 6B.1 STAR FXT / FAIR-CBM / NICA-MPD (3.0 GeV & 7.7 GeV)
print(f"  STAR FXT / FAIR-CBM / NICA-MPD (3.0-7.7 GeV; BES-II anchor P0(7.7)={P0_77_exp:.3f}%, flat plateau R={R_plat_12:.3f}):")
# 3.0 GeV |y|=0.7: raw 3FD (Eq. 28 repro 5.420%, R=1.443) vs idealized r_t=0 Cov+N_part (3.408%, R=1.025)
dP_3fd30 = float(fd3_30_raw[3] - fd3_30_cov_npt[3])
dR_3fd30 = float(fd3_30_raw[3] / fd3_30_raw[0] - fd3_30_cov_npt[3] / fd3_30_cov_npt[0])
star30_y07_err = math.hypot(STAR_30_Y[4][2], STAR_30_Y[4][3])
print(f"    3.0 GeV |y|=0.7 [Raw 3FD 5.420% vs Ideal r_t=0 Cov+N_part 3.408%]: dP={dP_3fd30:.3f}%, dR={dR_3fd30:.3f} | "
      f"3sig: sig(P)<={dP_3fd30/3:.3f}%, sig(R)<={dR_3fd30/3:.3f} | 5sig: sig(P)<={dP_3fd30/5:.3f}%, sig(R)<={dR_3fd30/5:.3f} "
      f"(STAR 3 GeV current err={star30_y07_err:.3f}%)")
# 7.7 GeV |y|=1.3 (published 3FD endpoint): raw 3FD (19.972%, R=10.992) vs ideal r_t=0 cov 3FD (5.646%, R=3.107) & vs plateau (1.606)
dP_3fd77 = float(FD3_77_V[6] - fd3_77_cov[6])
dR_3fd77 = float(FD3_77_V[6] / FD3_77_V[0] - fd3_77_cov[6] / fd3_77_cov[0])
dR_3fd77_pl = float(fd3_77_cov[6] / fd3_77_cov[0] - R_plat_12)
print(f"    7.7 GeV |y|=1.3 [Raw 3FD 19.972% vs Ideal r_t=0 Cov 5.646%]      : dP={dP_3fd77:.3f}%, dR={dR_3fd77:.3f} | "
      f"3sig: sig(P)<={dP_3fd77/3:.3f}%, sig(R)<={dR_3fd77/3:.3f} | 5sig: sig(P)<={dP_3fd77/5:.3f}%, sig(R)<={dR_3fd77/5:.3f}")
print(f"    7.7 GeV |y|=1.3 [Ideal r_t=0 Cov 3FD R=3.107 vs Plateau R=1.606] : dR={dR_3fd77_pl:.3f} | "
      f"3sig: sig(P)<={P0_77_exp*dR_3fd77_pl/3:.3f}%, sig(R)<={dR_3fd77_pl/3:.3f} | 5sig: sig(P)<={P0_77_exp*dR_3fd77_pl/5:.3f}%, sig(R)<={dR_3fd77_pl/5:.3f}")

prec_77 = {}
for yv in (1.5, 1.8):
    R_mus = music_at_y(f_m77_eta, 2.8, yv, 0.28) / P0_77_mus
    for tag, r1, r2 in [("MUSIC vs Plateau(1.606)", R_mus, R_plat_12),
                        ("MUSIC vs Turnover(1.000)", R_mus, 1.0),
                        ("Plateau vs Turnover(1.000)", R_plat_12, 1.0)]:
        dR = abs(r1 - r2)
        prec_77[(yv, tag)] = (dR, P0_77_exp * dR / 3.0, dR / 3.0, P0_77_exp * dR / 5.0, dR / 5.0)
        print(f"    7.7 GeV |y|={yv:.1f} [{tag}]" + " " * (28 - len(tag)) + f": dR={dR:.3f} | "
              f"3sig: sig(P)<={P0_77_exp*dR/3:.3f}%, sig(R)<={dR/3:.3f} | 5sig: sig(P)<={P0_77_exp*dR/5:.3f}%, sig(R)<={dR/5:.3f}")
delta0_77 = BES2_LAM_Y[7.7][0][2] / BES2_LAM_Y[7.7][0][1]
R_m77_15 = music_at_y(f_m77_eta, 2.8, 1.5, 0.28) / P0_77_mus
sigR_fwd_15 = math.sqrt((prec_77[(1.5, "MUSIC vs Plateau(1.606)")][2])**2 - (R_m77_15 * delta0_77)**2)
print(f"    (Propagating existing STAR 7.7 GeV bin-0 stat anchor delta_0={delta0_77*100:.2f}% tightens |y|=1.5 3-sig sig(R) from {prec_77[(1.5, 'MUSIC vs Plateau(1.606)')][2]:.3f} to {sigR_fwd_15:.3f})")

# 6B.2 STAR Forward Upgrade (200 GeV, |y|=2.5, 3.0, 3.5, 4.0 & eta=3.6 SHE splitting)
P0_200_mus = music_at_y(f_m200_eta, 4.8, 0.0, 0.35)
w200_L = [1.0 / row[2]**2 for row in STAR_200_ETA_LLBAR[(200.0, "L")]]
P0_200_star = sum(w * row[1] for w, row in zip(w200_L, STAR_200_ETA_LLBAR[(200.0, "L")])) / sum(w200_L)
st200_min = min(row[2] for row in STAR_200_ETA_LLBAR[(200.0, "L")])
st200_max = max(row[2] for row in STAR_200_ETA_LLBAR[(200.0, "L")])
print(f"  STAR Forward Upgrade (200 GeV; MUSIC flat plateau P0={P0_200_mus:.3f}%, STAR midrapidity mean={P0_200_star:.3f}%, Run-14 bin stat={st200_min:.3f}-{st200_max:.3f}%):")
prec_200 = {}
for yv in (2.5, 3.0, 3.5, 4.0):
    Pm = music_at_y(f_m200_eta, 4.8, yv, 0.35)
    dP = Pm - P0_200_mus; dR = Pm / P0_200_mus - 1.0
    dP_st = Pm - P0_200_star
    prec_200[yv] = (Pm, dP, dR, dP / 3.0, dR / 3.0, dP / 5.0, dR / 5.0, dP_st / 3.0)
    print(f"    200 GeV |y|={yv:.1f} [MUSIC {Pm:.3f}% vs flat {P0_200_mus:.3f}%]: dP={dP:.3f}%, dR={dR:.3f} | "
          f"3sig: sig(P)<={dP/3:.3f}%, sig(R)<={dR/3:.3f} | 5sig: sig(P)<={dP/5:.3f}%, sig(R)<={dR/5:.3f} "
          f"[vs STAR 0.249%: 3sig<={dP_st/3:.3f}%]")
dP_she36 = float(MUSIC_200_PY[9] - MUSIC_200_LBAR_PY[9])
print(f"    200 GeV eta=3.6 [MUSIC SHE Lam {MUSIC_200_PY[9]:.3f}% vs Lbar {MUSIC_200_LBAR_PY[9]:.3f}%]: dP={dP_she36:.3f}% | "
      f"3sig: sig(dP)<={dP_she36/3:.3f}% (per-sp<={dP_she36/(3*math.sqrt(2)):.3f}%) | "
      f"5sig: sig(dP)<={dP_she36/5:.3f}% (per-sp<={dP_she36/(5*math.sqrt(2)):.3f}%)")
assert abs(dP_3fd30 - 2.012) < 0.005 and abs(dP_3fd77 - 14.326) < 0.01
assert abs(prec_77[(1.5, "MUSIC vs Plateau(1.606)")][1] - 0.657) < 0.005
assert abs(prec_77[(1.8, "MUSIC vs Plateau(1.606)")][1] - 0.874) < 0.005
assert abs(sigR_fwd_15 - 0.322) < 0.003
assert abs(prec_200[2.5][3] - 0.089) < 0.002 and abs(prec_200[3.0][0] - 0.695) < 0.003
assert abs(prec_200[3.5][3] - 0.245) < 0.002 and abs(prec_200[4.0][3] - 0.279) < 0.002
assert abs(dP_she36 / 3.0 - 0.064) < 0.002 and abs(dP_she36 / (3.0 * math.sqrt(2.0)) - 0.045) < 0.002
assert abs(st200_min - 0.063) < 0.002 and abs(st200_max - 0.070) < 0.002

print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t0:.2f} s.")
