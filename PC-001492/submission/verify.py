#!/usr/bin/env python3
"""
Independent self-contained verification script for PC-001492 (Revision Round 2, issue #11895):
"Experimental tests of thermal higgsino and wino dark matter"

Dependencies: Python 3 stdlib + numpy + scipy ONLY. Zero network or external file I/O.

Modules:
  1. Forensic audit of H.E.S.S. 2026 (arXiv:2608.07234, PRL 137, 091002):
       - Direct LOS integration of density_profiles.pdf (Fig. 3L) vs Supplement Table II,
         cumulative-J panel (jcum, Fig. 3R), Montanari et al. (2023) arXiv:2210.03140 Table II
         (cNFW), McKeown et al. (2022) arXiv:2111.03076 (12 FIRE-2 halos), and Hussein et al.
         (2025) arXiv:2501.14868 primary GitHub .npy data (6 Auriga halos + MW_Bracketed_Range).
       - Zero-proxy NFW Table II vs Fig. 1 inconsistency proof and uniform scale-rescalings
         of published cNFW and FIRE-2 limits (including 2210.03140 Fig. 2R integration).
       - Revised thermal higgsino verdict: 5/6 models do not exclude; raw Auriga still excludes
         the 1.08 TeV thermal higgsino by 1.27x (conditional on face-value H.E.S.S. baseline),
         while Hussein+ MW_Bracketed_Range does not (1.51x flat / 1.13x gamma=1.3 above thermal).
       - Explicit non-validation diagnostic of the H.E.S.S. ON-OFF proxy vs published Fig. 1.
  2. Choquet ball-representation theorem for reflected-background ON-OFF geometries
     (analytical positivity & 1/R core-collapse scaling) + explicitly labeled unvalidated
     proxy estimates for critical core radii r_c^crit.
  3. Actual-data Fermi-LAT stacked 1-10 deg Poisson profile likelihood (arXiv:2507.15934v2
     Fig. 4, Eq. 17: 4,396 exact integer photon counts & p8r3 background template, reproducing
     Fig. 9 within 3.3% on the conservative side):
       - Gaia DR3 (Ou et al. 2024) Hankel-transform B2 baryonic subtraction (with Freeman check).
       - Mass-budget-conditional, zero-surrogate, KKT-certified (duality gap < 1e-9) global
         variational bounds directly on the actual Fermi-LAT Poisson profile likelihood over
         arbitrary spherical (monotonic & non-monotonic) and oblate (q >= 0.5) halos satisfying
         the Portail (2017) inner-box dark-matter mass budget, plus 4FGL mask insensitivity,
         nuclear cap sensitivity M_DM(<144 pc), and Ou+ 2024 stacked limit.
       - Explicit Portail-box mass check for cored Einasto profiles (rs=20 kpc, alpha=0.17,
         rho_sun=0.38 GeV/cm^3): confirms M_box < 2.7e9 (2.2e9) M_sun once r_c > 1.84 (2.23) kpc,
         demonstrating that the large cores excluded in arXiv:2507.15934v2 (up to r_c ~ 6.7 kpc)
         lie outside the Portail-box-constrained feasible set, alongside direct verification of
         arXiv:2507.15934v2 Fig. 8 crossings and Fig. 6 Fermi-LAT Milky Way dwarf spheroidal
         exclusion (Ackermann et al. 2015, arXiv:1503.02641).
       - Multi-Annulus Poisson Profile Likelihood Convexity Theorem verification (with 2-annulus
         upward-fluctuation lower-envelope test & matched-background 9-annulus Asimov test).
       - Clearly labeled 19-annulus expected-sensitivity surrogate ONLY (using Fig. 8 r_c grid).
  4. Coupled-channel LO & NLO Riccati Sommerfeld solver (2-ch wino & 3-ch
     higgsino with Beneke-Szafron-Urban 2019 & Urban 2021 NLO EW potentials), factor-of-2
     convention proof on 2608.07234 Fig. 1, chargino decay lengths, and 2026 inelastic
     Xe / solar-Fe capture kinematics.
"""

import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import interp1d
from scipy.optimize import brentq, linprog, minimize, minimize_scalar
from scipy.special import i0, i1, j1, k0, k1

T_START = time.perf_counter()

# ==============================================================================
# PHYSICAL CONSTANTS & EMBEDDED PRIMARY-LITERATURE DATA TABLES
# ==============================================================================
KPC_CM = 3.085677581491367e21
MSUN_GEV = 1.115416e57
GEV_CM3_TO_MSUN_KPC3 = (KPC_CM**3) / MSUN_GEV   # 2.633519e7 Msun/kpc^3 per GeV/cm^3
G_KPC = 4.30091727e-6                           # kpc (km/s)^2 / Msun
GEV2_TO_CM3S = 1.16733e-17                      # (hbar c)^2 * c in cm^3/s * GeV^2
HBAR_C_CM = 1.973269804e-14                     # GeV * cm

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

# Rodd, Safdi, Xu (arXiv:2405.13104 Table I) H.E.S.S. IGS pointing weights (for diagnostic proxy)
PTS_MODEL_A = [
    (-0.6, 0.8, 70.8), (0.6, 0.8, 5.2), (-1.8, 2.0, 96.2), (1.8, 2.0, 118.2),
    (-0.6, 3.2, 76.9), (0.6, 3.2, 116.4),
    (0.0, -0.6, 11.3), (0.0, -0.8, 42.8), (-0.4, -0.8, 25.7),
]

# H.E.S.S. 2026 Fig. 1 vector-extracted observed 95% CL upper limits & theory curves [cm^3 s^-1]
HESS26_FIG1 = {
    "Ein8.178":    {1.00: 2.2567e-28, 1.08: 2.2872e-28, 1.10: 2.3693e-28, 2.86: 6.5652e-28, 2.90: 6.6048e-28},
    "Ein8.5":      {1.08: 2.0694e-28, 2.90: 5.9779e-28},
    "NFW":         {1.08: 2.6153e-28, 2.90: 7.5436e-28},
    "cNFW":        {1.08: 1.2240e-27, 2.90: 3.8108e-27},
    "FIRE-2":      {1.08: 1.5673e-28, 2.90: 4.6417e-28},
    "Auriga":      {1.08: 7.4876e-29, 2.90: 2.2046e-28},
    "Wino_th":     {2.86: 3.7868e-26, 2.90: 3.2267e-26},
    "Higgsino_th": {1.08: 1.9009e-28},
}
# Beneke, Hasner, Urban, Vollmann (arXiv:1912.02034 Fig. 2, NLL' semi-inclusive <sv>_{gamma+X}, LO pot.)
BENEKE20_HIGGSINO_SEMI_108 = 2.1813e-28

# H.E.S.S. 2026 Supplement Table II: solid angles [1e-4 sr] and full-azimuth J-factors [1e20 GeV^2 cm^-5]
# Columns: [Ein8.5, Ein8.178, NFW, cNFW, FIRE-2, Auriga]
TAB2_OMEGA = np.array([
    1.05, 1.24, 1.44, 1.63, 1.82, 2.01, 2.20, 2.39, 2.58, 2.78, 2.97, 3.16, 3.35,
    3.54, 3.73, 3.92, 4.11, 4.31, 4.50, 4.69, 4.88, 5.07, 5.26, 5.45, 5.64
]) * 1e-4
HESS26_TAB2 = 1e20 * np.array([
    [9.4, 8.5, 4.2, 2.9, 8.5, 15.2], [9.9, 8.9, 4.3, 3.5, 10.2, 18.1], [10.0, 9.0, 4.3, 4.1, 11.6, 20.6],
    [10.2, 9.3, 4.2, 4.7, 13.3, 23.4], [10.3, 9.4, 4.2, 5.1, 14.4, 25.4], [10.3, 9.4, 4.2, 5.7, 15.6, 27.6],
    [10.4, 9.4, 4.2, 6.2, 16.8, 29.8], [10.4, 9.4, 4.1, 6.7, 17.9, 31.7], [10.4, 9.4, 4.2, 7.3, 18.9, 33.3],
    [10.5, 9.6, 4.1, 7.9, 20.1, 35.2], [10.3, 9.3, 4.1, 8.3, 20.4, 35.4], [10.2, 9.4, 4.0, 8.9, 21.4, 35.9],
    [10.2, 9.3, 4.0, 9.4, 21.9, 35.2], [10.2, 9.3, 3.9, 9.9, 22.7, 35.2], [10.0, 9.2, 3.9, 10.4, 23.1, 34.7],
    [10.0, 9.2, 3.9, 10.9, 23.7, 34.9], [9.8, 9.0, 3.9, 11.4, 23.9, 34.6], [9.8, 8.9, 3.9, 11.9, 24.4, 34.9],
    [9.7, 8.9, 3.9, 12.4, 24.6, 34.9], [9.6, 8.8, 3.9, 12.9, 24.9, 34.9], [9.6, 8.8, 3.9, 13.4, 25.3, 35.2],
    [9.5, 8.7, 3.8, 13.9, 25.5, 35.3], [9.3, 8.5, 3.8, 14.3, 25.5, 35.2], [9.3, 8.5, 3.8, 14.9, 25.9, 35.6],
    [9.1, 8.4, 3.7, 15.2, 25.7, 35.2]
])
TAB2_COLS = ["Ein8.5", "Ein8.178", "NFW", "cNFW", "FIRE-2", "Auriga"]

# H.E.S.S. 2026 Supplement Fig. 3R (jcum_einasto_fire2_cnfw_nfw_auriga.pdf)
JCUM_TH = np.array([
    0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0,
    2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0,
    6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 9.95
])
HESS26_JCUM = {
    'Ein8.178': np.array([1.1215e+21, 1.4041e+21, 1.6970e+21, 1.9968e+21, 2.2954e+21, 2.6003e+21, 2.9078e+21, 3.2120e+21, 3.5163e+21, 3.8216e+21, 4.1259e+21, 4.4279e+21, 4.7304e+21, 5.0315e+21, 5.3266e+21, 5.6191e+21, 5.9126e+21, 6.2059e+21, 6.4903e+21, 6.7740e+21, 7.0606e+21, 7.3362e+21, 7.6136e+21, 7.8878e+21, 8.1580e+21, 8.4279e+21, 9.7312e+21, 1.0968e+22, 1.2141e+22, 1.3250e+22, 1.4309e+22, 1.5312e+22, 1.6260e+22, 1.7165e+22, 1.8026e+22, 1.8846e+22, 1.9629e+22, 2.0381e+22, 2.1082e+22, 2.1701e+22]),
    'Ein8.5':   np.array([1.2759e+21, 1.5743e+21, 1.8832e+21, 2.1984e+21, 2.5179e+21, 2.8427e+21, 3.1684e+21, 3.4957e+21, 3.8225e+21, 4.1516e+21, 4.4823e+21, 4.8117e+21, 5.1414e+21, 5.4716e+21, 5.7991e+21, 6.1267e+21, 6.4539e+21, 6.7793e+21, 7.1045e+21, 7.4272e+21, 7.7468e+21, 8.0659e+21, 8.3827e+21, 8.6987e+21, 9.0124e+21, 9.2882e+21, 1.0774e+22, 1.2194e+22, 1.3569e+22, 1.4914e+22, 1.6227e+22, 1.7501e+22, 1.8746e+22, 1.9958e+22, 2.1137e+22, 2.2292e+22, 2.3413e+22, 2.4517e+22, 2.5604e+22, 2.6562e+22]),
    'NFW':      np.array([1.5403e+21, 1.7128e+21, 1.8881e+21, 2.0637e+21, 2.2398e+21, 2.4161e+21, 2.5919e+21, 2.7676e+21, 2.9430e+21, 3.1180e+21, 3.2927e+21, 3.4671e+21, 3.6410e+21, 3.8147e+21, 3.9880e+21, 4.1609e+21, 4.3335e+21, 4.5059e+21, 4.6778e+21, 4.8495e+21, 5.0209e+21, 5.1920e+21, 5.3627e+21, 5.5333e+21, 5.7035e+21, 5.8104e+21, 6.6968e+21, 7.5122e+21, 8.3168e+21, 9.1046e+21, 9.8825e+21, 1.0649e+22, 1.1404e+22, 1.2148e+22, 1.2886e+22, 1.3612e+22, 1.4331e+22, 1.5042e+22, 1.5742e+22, 1.6373e+22]),
    'cNFW':     np.array([3.3075e+20, 4.4215e+20, 5.7740e+20, 7.3502e+20, 9.1394e+20, 1.1142e+21, 1.3357e+21, 1.5784e+21, 1.8424e+21, 2.1277e+21, 2.4342e+21, 2.7619e+21, 3.1109e+21, 3.4810e+21, 3.8721e+21, 4.2839e+21, 4.7155e+21, 5.1669e+21, 5.6374e+21, 6.1268e+21, 6.6347e+21, 7.1604e+21, 7.7036e+21, 8.2640e+21, 8.8407e+21, 9.6473e+21, 1.2673e+22, 1.6223e+22, 1.9830e+22, 2.3401e+22, 2.6815e+22, 2.9896e+22, 3.2449e+22, 3.4281e+22, 3.5396e+22, 3.5979e+22, 3.6213e+22, 3.6285e+22, 3.6305e+22, 3.6305e+22]),
    'FIRE-2':   np.array([7.5515e+20, 1.0507e+21, 1.3910e+21, 1.7782e+21, 2.2121e+21, 2.6901e+21, 3.2087e+21, 3.7676e+21, 4.3612e+21, 4.9854e+21, 5.6380e+21, 6.3145e+21, 7.0124e+21, 7.7366e+21, 8.4847e+21, 9.2571e+21, 1.0056e+22, 1.0870e+22, 1.1704e+22, 1.2553e+22, 1.3409e+22, 1.4272e+22, 1.5141e+22, 1.6011e+22, 1.6881e+22, 1.7195e+22, 2.1897e+22, 2.6203e+22, 3.0462e+22, 3.4648e+22, 3.8698e+22, 4.2602e+22, 4.6363e+22, 4.9963e+22, 5.3358e+22, 5.6579e+22, 5.9631e+22, 6.2496e+22, 6.5177e+22, 6.6667e+22]),
    'Auriga':   np.array([1.3114e+21, 1.8411e+21, 2.4479e+21, 3.1405e+21, 3.9145e+21, 4.7542e+21, 5.6684e+21, 6.6522e+21, 7.7019e+21, 8.7870e+21, 9.9144e+21, 1.1081e+22, 1.2243e+22, 1.3388e+22, 1.4526e+22, 1.5645e+22, 1.6769e+22, 1.7895e+22, 1.9023e+22, 2.0151e+22, 2.1279e+22, 2.2415e+22, 2.3554e+22, 2.4679e+22, 2.5838e+22, 2.6957e+22, 3.2634e+22, 3.8198e+22, 4.3711e+22, 4.9235e+22, 5.4726e+22, 6.0204e+22, 6.5572e+22, 7.0900e+22, 7.6175e+22, 8.1344e+22, 8.6455e+22, 9.1490e+22, 9.6452e+22, 1.0093e+23]),
}

# H.E.S.S. 2026 Supplement Fig. 3L (density_profiles.pdf) extracted curves [r in kpc, rho in GeV/cm^3]
DP_R = np.array([
    0.06, 0.06958, 0.08068, 0.09356, 0.10849, 0.1258, 0.14588, 0.16916,
    0.19616, 0.22747, 0.26377, 0.30587, 0.35469, 0.41129, 0.47694, 0.55306,
    0.64132, 0.74368, 0.86237, 1, 1.2452, 1.5505, 1.9307, 2.4041,
    2.9936, 3.7276, 4.6416, 5.7797, 7.1969, 8.9615, 11.159, 13.895,
    17.302, 21.544, 26.827, 33.405, 41.596, 51.795, 64.495, 80.309,
    100
])
DP_RHO = {
    'NFW': np.array([
        90.829, 90.829, 78.629, 67.668, 58.237, 50.122, 43.136, 37.083,
        31.854, 27.362, 23.504, 20.151, 17.267, 14.796, 12.647, 10.804,
        9.2181, 7.8469, 6.6721, 5.6563, 4.4101, 3.4162, 2.6254, 1.9988,
        1.5053, 1.1184, 0.81824, 0.58939, 0.41572, 0.28778, 0.19442, 0.12852,
        0.08288, 0.0522, 0.03211, 0.01933, 0.01138, 0.00658, 0.00375, 0.0021,
        0.00116
    ]),
    'cNFW': np.array([
        10.871, 10.871, 10.869, 10.867, 10.865, 10.863, 10.861, 10.859,
        10.857, 10.855, 10.853, 10.852, 10.85, 10.848, 10.846, 10.844,
        10.842, 10.84, 10.838, 10.836, 7.7263, 5.4874, 3.8787, 2.7316,
        1.9152, 1.3349, 0.92293, 0.63252, 0.4287, 0.28681, 0.18912, 0.1227,
        0.0779, 0.04844, 0.02935, 0.01735, 0.00994, 0.00554, 0.00299, 0.00157,
        0.0008
    ]),
    'FIRE-2': np.array([
        30.957, 30.68, 30.4, 30.041, 29.636, 29.154, 28.587, 27.956,
        27.219, 26.319, 25.278, 24.05, 22.601, 20.839, 18.957, 17.359,
        15.689, 13.661, 11.767, 10.066, 7.7835, 5.9463, 4.4922, 3.3221,
        2.4204, 1.7288, 1.26, 0.8607, 0.5902, 0.39121, 0.24116, 0.15416,
        0.09882, 0.06351, 0.04045, 0.0249, 0.01497, 0.0094, 0.00558, 0.00326,
        0.0017
    ]),
    'Auriga': np.array([
        209.68, 197.97, 198.78, 198.38, 198.96, 188.11, 178.06, 166.85,
        150.17, 131.34, 108.17, 89.507, 73.829, 62.303, 50.875, 40.743,
        31.539, 23.352, 17.111, 12.535, 7.9763, 5.4214, 3.8283, 2.6676,
        1.8479, 1.2659, 0.85348, 0.57248, 0.37962, 0.25169, 0.16923, 0.11448,
        0.07606, 0.0495, 0.03182, 0.02004, 0.01226, 0.00726, 0.00421, 0.00242,
        0.00134
    ]),
}

# Montanari, Moulin, Rodd (2023) arXiv:2210.03140 Table II masked ROIs (0.5..1.0 deg)
# and Fig. 2R (dJdOm_profiles.pdf) unmasked cNFW dJ/dOmega [GeV^2 cm^-5 sr^-1] over 0.5..3.0 deg
M23_OM   = np.array([0.69, 0.88, 1.07, 1.26, 1.45]) * 1e-4
M23_CNFW = np.array([0.63, 0.84, 1.05, 1.26, 1.47]) * 1e20
M23_FIG2_TH = np.array([0.5, 1.0, 1.5, 2.0, 2.5, 3.0])
M23_FIG2_DJ = np.array([1.1312, 1.1266, 1.1189, 1.1081, 1.0941, 1.0767]) * 1e24

# Hussein et al. (2025) arXiv:2501.14868 primary GitHub simulation data (6 Auriga halos & MW_Bracketed_Range)
AUR_R = np.array([
    0.02, 0.0241, 0.02903, 0.03497, 0.04214, 0.05076, 0.06116, 0.07368,
    0.08877, 0.10694, 0.12884, 0.15523, 0.18701, 0.22531, 0.27144, 0.32702,
    0.39399, 0.47466, 0.57186, 0.68896, 0.83004, 1, 1.2081, 1.4595,
    1.7632, 2.1301, 2.5733, 3.1088, 3.7557, 4.5373, 5.4814, 6.622,
    8, 10.809, 14.603, 19.73, 26.656, 36.014, 48.658, 65.74,
    88.819, 120
])
AUR_HALOS = {
    6: np.array([
        1555.7, 387.26, 469.95, 159.54, 232.78, 206.51, 199.9, 173.42,
        196.43, 189.53, 183.57, 162.34, 153.52, 130.76, 100.4, 79.37,
        61.019, 48.546, 36.689, 26.783, 18.919, 12.534, 8.3924, 6.1509,
        4.5266, 3.2503, 2.3564, 1.7327, 1.2444, 0.8914, 0.62531, 0.4399,
        0.29544, 0.17788, 0.09694, 0.05244, 0.02693, 0.01396, 0.00673, 0.00304,
        0.00138, 0.00059
    ]),
    16: np.array([
        958.29, 569.73, 227.82, 148.92, 116.3, 125.84, 92.885, 92.798,
        86.179, 90.564, 89.826, 77.451, 78.844, 83.338, 79.544, 73.624,
        63.607, 51.201, 38.124, 25.683, 15.456, 9.6701, 6.7383, 4.7999,
        3.5201, 2.5314, 1.8455, 1.3989, 1.0537, 0.78924, 0.58458, 0.43057,
        0.29552, 0.18234, 0.10336, 0.05722, 0.02915, 0.01517, 0.0079, 0.0038,
        0.00181, 0.00073
    ]),
    21: np.array([
        727.22, 537.31, 191.93, 112.78, 149.59, 104.41, 104.51, 92.51,
        114.15, 101.67, 101.24, 89.483, 82.841, 73.52, 64.081, 53.453,
        43.648, 35.055, 25.864, 18.427, 13.073, 9.3767, 7.0725, 5.2784,
        3.9871, 2.9533, 2.1153, 1.5595, 1.1674, 0.86183, 0.63248, 0.44543,
        0.29426, 0.17232, 0.0925, 0.04778, 0.02515, 0.01402, 0.00757, 0.00372,
        0.00193, 0.00073
    ]),
    23: np.array([
        641.22, 317.22, 155.59, 176.33, 83.303, 89.812, 70.186, 66.809,
        65.592, 73.157, 64.675, 65.135, 66.155, 61.756, 56.101, 48.409,
        39.889, 32.615, 24.953, 18.092, 11.988, 8.3603, 6.0032, 4.501,
        3.382, 2.5475, 1.9072, 1.4298, 1.0749, 0.80351, 0.59597, 0.43394,
        0.29451, 0.17442, 0.09253, 0.04861, 0.02486, 0.01277, 0.00622, 0.00299,
        0.0014, 0.00061
    ]),
    24: np.array([
        586.84, 315.42, 201.94, 233.38, 99.694, 137.65, 126.76, 116.61,
        86.56, 96.498, 90.369, 90.493, 86.022, 77.304, 68.059, 56.886,
        45.865, 36.439, 29.017, 22.462, 14.991, 9.1237, 5.936, 4.2374,
        3.1653, 2.427, 1.8578, 1.4143, 1.0586, 0.79005, 0.58257, 0.42709,
        0.29538, 0.18317, 0.10695, 0.06078, 0.03288, 0.01747, 0.00881, 0.00422,
        0.0019, 0.00077
    ]),
    27: np.array([
        472.39, 327.05, 158.2, 93.803, 89.938, 88.628, 129.65, 67.39,
        87.716, 74.206, 74.91, 67.053, 70.23, 66.644, 58.83, 47.259,
        36.477, 30.149, 23.531, 17.517, 11.994, 8.5477, 6.3461, 4.8421,
        3.6789, 2.6992, 1.985, 1.4623, 1.0875, 0.81288, 0.60298, 0.43678,
        0.29483, 0.17488, 0.0943, 0.0501, 0.02651, 0.01412, 0.00696, 0.00345,
        0.00172, 0.00074
    ]),
}
MW_R = np.array([
    0.22713, 0.28007, 0.34534, 0.42584, 0.52509, 0.64747, 0.79838, 0.98446,
    1.2139, 1.4968, 1.8457, 2.2759, 2.8064, 3.4605, 4.267, 5.2615,
    6.4878, 8, 10.809, 14.603, 19.73, 26.656, 36.014, 48.658,
    65.74, 88.819, 120
])
MW_HI = np.array([
    68.275, 48.639, 36.9, 28.576, 21.01, 15.688, 12.06, 9.1129,
    6.8511, 5.1333, 3.8955, 2.8434, 2.1125, 1.4965, 1.0738, 0.75006,
    0.5174, 0.34443, 0.19859, 0.11132, 0.06721, 0.03815, 0.02167, 0.0117,
    0.0065, 0.00272, 0.00135
])
MW_LO = np.array([
    4.9509, 3.8321, 3.4541, 3.2107, 2.976, 2.6915, 2.4807, 2.2327,
    1.9966, 1.7521, 1.5082, 1.2503, 1.0268, 0.8314, 0.658, 0.50394,
    0.37623, 0.27851, 0.16636, 0.09213, 0.05046, 0.02617, 0.01266, 0.00627,
    0.00278, 0.00132, 0.00065
])

# McKeown et al. (2022) arXiv:2111.03076 (12 FIRE-2 halos dJ/dOmega [GeV^2 cm^-5 sr^-1])
FIRE2_TH = np.array([0.5, 0.6, 0.75, 0.9, 1.0, 1.2, 1.5, 1.8, 2.1, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0])
FIRE2_DJ = {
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

# Ou et al. (2024) arXiv:2303.12838 Table 1 Gaia DR3 circular velocity curve (R [kpc], vc, err+, err- [km/s])
GAIA_DR3_TAB1 = np.array([
    (6.27, 231.07, 1.28, 1.0), (6.78, 230.93, 0.97, 0.97), (7.28, 232.87, 1.13, 0.79), (7.86, 234.14, 0.63, 0.62),
    (8.19, 232.83, 0.56, 0.55), (8.71, 231.27, 0.54, 0.66), (9.23, 230.47, 0.44, 0.46), (9.72, 229.16, 0.54, 0.43),
    (10.24, 229.37, 0.25, 0.5), (10.74, 227.95, 0.53, 0.34), (11.23, 227.09, 0.44, 0.46), (11.73, 227.15, 0.35, 0.45),
    (12.23, 226.9, 0.39, 0.41), (12.73, 225.61, 0.64, 0.53), (13.22, 224.95, 0.66, 0.69), (13.72, 222.79, 0.68, 0.53),
    (14.22, 222.13, 1.04, 0.64), (14.73, 220.08, 0.65, 0.89), (15.24, 218.25, 1.14, 0.79), (15.72, 221.16, 1.06, 1.24),
    (16.24, 218.3, 2.17, 1.88), (16.77, 217.07, 1.39, 1.35), (17.21, 219.56, 1.8, 1.69), (17.77, 215.49, 1.98, 2.08),
    (18.23, 214.62, 2.24, 1.59), (18.73, 210.89, 1.42, 1.32), (19.22, 208.48, 2.2, 1.65), (19.71, 205.97, 1.2, 1.55),
    (20.22, 202.97, 1.55, 2.25), (20.72, 195.16, 2.6, 1.97), (21.22, 200.2, 2.84, 1.45), (21.72, 201.11, 2.72, 3.81),
    (22.27, 196.79, 4.82, 6.25), (22.71, 218.65, 14.93, 17.54), (23.4, 192.49, 4.25, 4.8), (25.02, 191.48, 6.41, 9.61),
    (27.31, 172.98, 15.82, 17.07)
])

# Safdi & Xu (2025) arXiv:2507.15934v2 Fig. 4 (bkg_sub_analysis.pdf), Eq. (17):
# 16-bin stacked 1-10 deg Fermi-LAT exact integer photon counts & vector-extracted templates (31.7..1262 GeV)
FERMI25_N16 = np.array([1295, 875, 635, 460, 317, 247, 190, 90, 88, 65, 39, 38, 24, 9, 15, 9], dtype=float)
FERMI25_B16 = np.array([
    1252.8009, 900.2921, 643.4866, 459.5455, 328.9349, 234.0571, 165.5521, 117.4156,
    83.5962, 59.6734, 42.6552, 30.4980, 21.7231, 15.1568, 10.2585, 6.8147
])
FERMI25_S16 = np.array([
    104.3100, 93.1219, 81.2056, 68.9395, 57.2279, 46.3629, 36.6383, 28.2416,
    21.2890, 15.5710, 10.9631, 7.3811, 4.7179, 2.8322, 1.5593, 0.8041
])
# Safdi & Xu (2025) arXiv:2507.15934v2 Fig. 5 (J_factor_figure.pdf):
# tick-calibrated Thelma dJ/dOmega [1-2..9-10 deg, GeV^2 cm^-5 sr^-1]
FERMI25_THELMA_DJ9 = np.array([
    4.1726, 3.8442, 3.4950, 3.1684, 2.8452, 2.5567, 2.2998, 2.0628, 1.8511
]) * 1e23
# Dessert et al. (2023) arXiv:2207.10090 Fig. 1 SMask (435x435) |b|>=1 + 4FGL unmasked fractions
FERMI_FPS_9 = np.array([0.80815, 0.86075, 0.89996, 0.93109, 0.95515, 0.96560, 0.96135, 0.97249, 0.92382])

# Safdi & Xu (2025) arXiv:2507.15934v2 Fig. 8 (core_einasto.pdf) vector-extracted curves:
# 19-annulus cored Einasto (rs=20 kpc, alpha=0.17, rho_sun=0.38 GeV/cm^3, r_sun=8.23 kpc) 95% CL limits
FERMI25_RC = np.array([
    0.00000, 0.51724, 1.03448, 1.55172, 2.06897, 2.58621, 3.10345, 3.62069, 4.13793,
    4.65517, 5.17241, 5.68966, 6.20690, 6.72414, 7.24138, 7.75862, 8.17028
])
FERMI25_MU_OBS_PC = np.array([
    0.08961, 0.10617, 0.10714, 0.12153, 0.14574, 0.17173, 0.22214, 0.29278, 0.38074,
    0.48796, 0.61375, 0.77294, 0.94374, 1.15255, 1.39345, 1.69074, 1.90020
])
FERMI25_MU_OBS_RAW = np.array([
    0.08961, 0.10617, 0.10714, 0.12153, 0.14574, 0.17173, 0.20586, 0.26385, 0.33817,
    0.43058, 0.54364, 0.64237, 0.82617, 1.01186, 1.21164, 1.49684, 1.66498
])
FERMI25_MU_EXP = np.array([
    0.16380, 0.17727, 0.21582, 0.26679, 0.33549, 0.42948, 0.56589, 0.74587, 0.96994,
    1.24307, 1.56352, 1.96905, 2.40417, 2.93610, 3.54980, 4.30714, 4.84074
])
# Safdi & Xu (2025) arXiv:2507.15934v2 Fig. 6 (wino_money_thelma.pdf) at m_chi = 2.86 TeV [cm^3 s^-1]:
# Total thermal wino cross section & Fermi-LAT 15-dSph W+W- limit (Ackermann et al. 2015, arXiv:1503.02641)
FERMI25_WINO_TOT_286 = 1.80235e-24
FERMI15_DWARF_WW_286 = 1.05495e-24

# ==============================================================================
# HELPER FUNCTIONS: LOS INTEGRATION & H.E.S.S. ON-OFF GEOMETRY
# ==============================================================================
def rho_ein(r, r_sun=8.178, rho0=0.39, rs=20.0, alpha=0.17, rc=0.0):
    rr = np.maximum(np.asarray(r, dtype=float), rc) if rc > 0 else np.asarray(r, dtype=float)
    return rho0 * np.exp(-(2.0 / alpha) * ((rr / rs)**alpha - (r_sun / rs)**alpha))

def rho_nfw(r, r_sun=8.0, rho0=0.32, rs=15.5, rc=0.0):
    rr = np.maximum(np.asarray(r, dtype=float), rc) if rc > 0 else np.asarray(r, dtype=float)
    return rho0 * (r_sun / rr) * ((1.0 + r_sun / rs) / (1.0 + rr / rs))**2

def rho_ou24(r):
    # Ou et al. (2024) arXiv:2303.12838 Eq. (7): Gaia DR3 best-fit cored Einasto
    return 0.447 * np.exp(-(np.asarray(r, dtype=float) / 3.86)**0.91 + (8.178 / 3.86)**0.91)

def make_loglog_rho(r_grid, rho_grid):
    lr = np.log(r_grid); lrho = np.log(np.maximum(rho_grid, 1e-30))
    def fn(r):
        ra = np.asarray(r, dtype=float)
        val = np.exp(np.interp(np.log(np.maximum(ra, r_grid[0])), lr, lrho))
        return np.where(ra <= r_grid[-1], val, 0.0)
    return fn

TH_SPLINE_GRID = np.concatenate([np.linspace(0.05, 3.0, 90), np.linspace(3.1, 12.0, 70)])
def make_dJdO_from_rho(rho_fn, r_sun=8.178):
    u = np.linspace(-6.0, 6.0, 401)
    vals = []
    for th_deg in TH_SPLINE_GRID:
        th = np.deg2rad(th_deg)
        b = r_sun * np.sin(th); s0 = r_sun * np.cos(th)
        s = s0 + b * np.sinh(u)
        m = (s > 0.0) & (s < r_sun + 120.0)
        r = np.sqrt(b**2 + (s[m] - s0)**2)
        vals.append(np.trapezoid(rho_fn(r)**2 * b * np.cosh(u[m]), u[m]) * KPC_CM)
    f = interp1d(TH_SPLINE_GRID, np.log(np.maximum(vals, 1e-30)), kind="cubic", fill_value="extrapolate")
    return lambda th_deg: np.exp(f(th_deg))

def integrate_J_annulus(dJdO_fn, th1_deg, th2_deg, n=61):
    th_deg = np.linspace(th1_deg, th2_deg, n)
    th_rad = np.deg2rad(th_deg)
    return float(np.trapezoid(2.0 * np.pi * np.sin(th_rad) * dJdO_fn(th_deg), th_rad))

def make_dJdO_from_jcum(jc_vals, scale=1.0):
    th_grid = np.linspace(0.5, 9.95, 250)
    jc_grid = 10.0**np.interp(th_grid, JCUM_TH, np.log10(jc_vals * scale))
    dJ_dth = np.gradient(jc_grid, np.deg2rad(th_grid))
    dJdO = np.maximum(dJ_dth / (2.0 * np.pi * np.sin(np.deg2rad(th_grid))), 0.0)
    return interp1d(th_grid, dJdO, bounds_error=False, fill_value=(dJdO[0], dJdO[-1]))

def build_hess_geometry(pts, dgrid=0.05):
    ls = np.arange(-3.05, 3.051, dgrid); bs = np.arange(-3.05, 3.051, dgrid)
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
        r_ok = roi_idx[ok]; ton_ok, toff_ok = th_on[ok], th_off[ok]
        for j in range(25):
            sel = (r_ok == j)
            if np.any(sel): roi_data[j].append((ton_ok[sel], toff_ok[sel], w[sel]))
    out = []
    for j in range(25):
        ton = np.concatenate([x[0] for x in roi_data[j]])
        toff = np.concatenate([x[1] for x in roi_data[j]])
        w = np.concatenate([x[2] for x in roi_data[j]])
        out.append((ton, toff, w, float(w.sum())))
    return out

def hess_score(geom, dJdO_fn, beta_sys=0.0):
    """UNVALIDATED reflected-background Fisher ON-OFF proxy score."""
    ts = 0.0
    for j in range(25):
        ton, toff, w, wsum = geom[j]
        avg_diff = np.sum(w * (dJdO_fn(ton) - dJdO_fn(toff))) / wsum
        eff_n = HESS_N_TOT[j] / (1.0 + (beta_sys * HESS_N_OFF[j])**2 / HESS_N_TOT[j])
        ts += eff_n * avg_diff**2
    return float(np.sqrt(ts))

# ==============================================================================
# MODULE 1: FORENSIC AUDIT OF H.E.S.S. 2026 (arXiv:2608.07234)
# ==============================================================================
def run_module_1():
    print("=" * 78)
    print("MODULE 1: FORENSIC AUDIT OF H.E.S.S. 2026 (arXiv:2608.07234, PRL 137, 091002)")
    print("=" * 78)

    # 1A. Direct LOS J(0.5-3 deg) of density_profiles.pdf (Fig. 3L) vs Table II & jcum (Fig. 3R)
    dJ_ein85   = make_dJdO_from_rho(lambda r: rho_ein(r, 8.5,   0.39), 8.5)
    dJ_ein8178 = make_dJdO_from_rho(lambda r: rho_ein(r, 8.178, 0.39), 8.178)
    dJ_nfw_t1  = make_dJdO_from_rho(lambda r: rho_nfw(r, 8.0,   0.32), 8.0)
    dJ_nfw_039 = make_dJdO_from_rho(lambda r: rho_nfw(r, 8.0,   0.39), 8.0)
    dJ_dp_nfw  = make_dJdO_from_rho(make_loglog_rho(DP_R, DP_RHO['NFW']),    8.0)
    dJ_dp_cnfw = make_dJdO_from_rho(make_loglog_rho(DP_R, DP_RHO['cNFW']),   8.0)
    dJ_dp_f2   = make_dJdO_from_rho(make_loglog_rho(DP_R, DP_RHO['FIRE-2']), 8.3)
    dJ_dp_aur80= make_dJdO_from_rho(make_loglog_rho(DP_R, DP_RHO['Auriga']), 8.0)
    dJ_dp_aur82= make_dJdO_from_rho(make_loglog_rho(DP_R, DP_RHO['Auriga']), 8.178)

    J_los = {
        "Ein8.5":   integrate_J_annulus(dJ_ein85,    0.5, 3.0),
        "Ein8.178": integrate_J_annulus(dJ_ein8178,  0.5, 3.0),
        "NFW_T1":   integrate_J_annulus(dJ_nfw_t1,   0.5, 3.0),
        "NFW":      integrate_J_annulus(dJ_dp_nfw,   0.5, 3.0),
        "cNFW":     integrate_J_annulus(dJ_dp_cnfw,  0.5, 3.0),
        "FIRE-2":   integrate_J_annulus(dJ_dp_f2,    0.5, 3.0),
        "Auriga":   integrate_J_annulus(dJ_dp_aur80, 0.5, 3.0),
        "Aur_8178": integrate_J_annulus(dJ_dp_aur82, 0.5, 3.0),
    }

    print("\n1A. Table II vs Direct LOS Integration of Fig. 3L (density_profiles.pdf) & Fig. 3R (jcum):")
    print(f"  {'Profile':9s} | {'Table II':>10s} | {'Fig3L LOS':>10s} | {'TabII/LOS':>9s} | {'d_jcum':>10s} | {'TabII/jcum':>10s}")
    for c_idx, name in enumerate(TAB2_COLS):
        jt = float(HESS26_TAB2[:, c_idx].sum())
        jl = J_los[name]
        dj = float(HESS26_JCUM[name][25] - HESS26_JCUM[name][0])
        print(f"  {name:9s} | {jt:10.3e} | {jl:10.3e} | {jt/jl:9.3f} | {dj:10.3e} | {jt/dj:10.3f}")
    print(f"  Note: Table II solid-angle sum = {TAB2_OMEGA.sum():.3e} sr (analytic 0.5-3.0 deg = {2*np.pi*(np.cos(np.deg2rad(0.5))-np.cos(np.deg2rad(3.0))):.3e} sr)")
    print(f"  Note: NFW Table I analytical (rho_sun=0.32, rs=15.5, r_sun=8.0) LOS = {J_los['NFW_T1']:.3e} (TabII/LOS={HESS26_TAB2[:,2].sum()/J_los['NFW_T1']:.3f})")
    print(f"  Note: Auriga Fig. 3L integrated at r_sun=8.178 kpc gives {J_los['Aur_8178']:.3e} (above Table II's 7.874e22).")

    # Direct table-to-table & Fig. 2R cNFW check vs Montanari et al. (2023) arXiv:2210.03140
    dJdO_m23_cnfw = M23_CNFW / M23_OM
    dJdO_t2_cnfw  = HESS26_TAB2[:5, 3] / TAB2_OMEGA[:5]
    ratios_m23 = dJdO_t2_cnfw / dJdO_m23_cnfw
    f_m23_dj = interp1d(M23_FIG2_TH, np.log(M23_FIG2_DJ), kind="linear")
    J_m23_cnfw = integrate_J_annulus(lambda th: np.exp(f_m23_dj(th)), 0.5, 3.0)
    cnfw_inf_m23 = float(HESS26_TAB2[:, 3].sum() / J_m23_cnfw)
    print(f"  Direct Table-to-Table cNFW dJ/dOmega (0.5-1.0 deg) 2608.07234 / 2210.03140: {np.round(ratios_m23, 3).tolist()} (mean {ratios_m23.mean():.3f}x)")
    print(f"  2210.03140 Fig. 2R cNFW J(0.5-3.0 deg) = {J_m23_cnfw:.3e} GeV^2 cm^-5 (TabII / 2210.03140 = {cnfw_inf_m23:.3f}x)")

    cnfw_inf = float(HESS26_TAB2[:, 3].sum() / J_los["cNFW"])
    f2_inf_dp = float(HESS26_TAB2[:, 4].sum() / J_los["FIRE-2"])
    assert abs(cnfw_inf - 2.68) < 0.05 and abs(cnfw_inf_m23 - 2.51) < 0.02
    assert abs(f2_inf_dp - 2.64) < 0.05
    assert 3.00 < HESS26_TAB2[:, 1].sum() / (HESS26_JCUM['Ein8.178'][25] - HESS26_JCUM['Ein8.178'][0]) < 3.15
    assert 3.00 < HESS26_TAB2[:, 5].sum() / (HESS26_JCUM['Auriga'][25] - HESS26_JCUM['Auriga'][0]) < 3.15
    assert J_los["Aur_8178"] > 1.70e23 and np.all(ratios_m23 > 2.70)

    # 1B. Primary Simulation Benchmarks: Hussein+ 2025 (6 Auriga halos + MW_Bracketed_Range) & McKeown+ 2022 (12 FIRE-2)
    print("\n1B. Primary Simulation Audits:")
    print("  [Hussein et al. (2025) arXiv:2501.14868 — 6 Auriga Halos (rho(8)=0.30, r_sun=8.0)]:")
    aur_Js = []
    for hn in [6, 16, 21, 23, 24, 27]:
        jh = integrate_J_annulus(make_dJdO_from_rho(make_loglog_rho(AUR_R, AUR_HALOS[hn]), 8.0), 0.5, 3.0)
        aur_Js.append(jh)
        print(f"    Auriga Halo {hn:2d}: J(0.5-3 deg) = {jh:.4e} GeV^2 cm^-5")
    J_aur_ind_gm = float(np.exp(np.mean(np.log(aur_Js))))
    rho_aur_gm = np.exp(np.mean(np.log([AUR_HALOS[h] for h in [6, 16, 21, 23, 24, 27]]), axis=0))
    J_aur_gm80 = integrate_J_annulus(make_dJdO_from_rho(make_loglog_rho(AUR_R, rho_aur_gm), 8.0),   0.5, 3.0)
    J_aur_gm82 = integrate_J_annulus(make_dJdO_from_rho(make_loglog_rho(AUR_R, rho_aur_gm), 8.178), 0.5, 3.0)
    dJ_mw_hi_flat = make_dJdO_from_rho(make_loglog_rho(MW_R, MW_HI), 8.178)
    J_mw_hi    = integrate_J_annulus(dJ_mw_hi_flat, 0.5, 3.0)
    J_mw_lo    = integrate_J_annulus(make_dJdO_from_rho(make_loglog_rho(MW_R, MW_LO), 8.178), 0.5, 3.0)
    # Resolution-cut check below MW_R[0] = 0.227 kpc: steepest Hussein+ inner slope gamma = 1.3 & strictly defined 1.6-3.0 deg
    lr_mw, lrho_mw = np.log(MW_R), np.log(MW_HI)
    def rho_mw_hi_g13(r):
        ra = np.asarray(r, dtype=float)
        val = np.exp(np.interp(np.log(np.maximum(ra, MW_R[0])), lr_mw, lrho_mw))
        val = np.where(ra < MW_R[0], MW_HI[0] * (np.maximum(ra, 1e-4) / MW_R[0])**(-1.3), val)
        return np.where(ra <= MW_R[-1], val, 0.0)
    J_mw_hi_g13 = integrate_J_annulus(make_dJdO_from_rho(rho_mw_hi_g13, 8.178), 0.5, 3.0)
    J_mw_16_30  = integrate_J_annulus(dJ_mw_hi_flat, 1.6, 3.0)
    print(f"    6-halo Auriga gmean profile: J(r_sun=8.0) = {J_aur_gm80:.4e}, J(r_sun=8.178) = {J_aur_gm82:.4e} (gmean of J_h = {J_aur_ind_gm:.4e})")
    print(f"    vs Table II Auriga ({HESS26_TAB2[:,5].sum():.4e}): TabII / 6-halo gmean = {HESS26_TAB2[:,5].sum()/J_aur_gm80:.3f} (CONSISTENT!)")
    print(f"    MW_Bracketed_Range (MW-calibrated AC, r>=0.227 kpc): flat-clamped upper = {J_mw_hi:.4e} ({HESS26_TAB2[:,5].sum()/J_mw_hi:.2f}x below TabII),")
    print(f"      gamma=1.3 inner continuation = {J_mw_hi_g13:.4e} ({HESS26_TAB2[:,5].sum()/J_mw_hi_g13:.2f}x below TabII), strictly-defined 1.6-3.0 deg = {J_mw_16_30:.4e} ({HESS26_TAB2[11:,5].sum()/J_mw_16_30:.2f}x below TabII), lower = {J_mw_lo:.4e}")
    assert 0.95 < HESS26_TAB2[:, 5].sum() / J_aur_gm80 < 1.05
    assert 1.85 < HESS26_TAB2[:, 5].sum() / J_mw_hi < 2.00 and 1.40 < HESS26_TAB2[:, 5].sum() / J_mw_hi_g13 < 1.50

    # McKeown et al. (2022) 12 FIRE-2 halos
    f2_Js = {}
    for name, arr in FIRE2_DJ.items():
        fn = interp1d(FIRE2_TH, np.log(arr), fill_value="extrapolate")
        f2_Js[name] = integrate_J_annulus(lambda th: np.exp(fn(th)), 0.5, 3.0)
    J_f2_gm = float(np.exp(np.mean(np.log(list(f2_Js.values())))))
    f2_inf_gm = float(HESS26_TAB2[:, 4].sum() / J_f2_gm)
    n_f2_below = sum(1 for v in f2_Js.values() if v < HESS26_TAB2[:, 4].sum())
    print(f"\n  [McKeown et al. (2022) arXiv:2111.03076 — 12 FIRE-2 Halos]:")
    print(f"    12-halo gmean J(0.5-3 deg) = {J_f2_gm:.4e} (Table II / gmean = {f2_inf_gm:.2f}x; {n_f2_below}/12 halos below Table II)")
    print(f"    Range: Thelma = {f2_Js['Thelma']:.3e} .. Romulus = {f2_Js['Romulus']:.3e} GeV^2 cm^-5")
    assert n_f2_below == 11 and 3.70 < f2_inf_gm < 4.00

    # 1C. Zero-Proxy Proofs & Uniform Scale-Rescalings
    print("\n1C. Zero-Proxy Proofs & Uniform Scale-Rescaled Limits:")
    nfw_rat = HESS26_TAB2[:, 2] / HESS26_TAB2[:, 1]
    print(f"  [NFW internal inconsistency]: J_j(NFW)/J_j(Ein8.178) in [{nfw_rat.min():.3f}, {nfw_rat.max():.3f}] across all 25 ROIs")
    print(f"    (total ratio = {HESS26_TAB2[:,1].sum()/HESS26_TAB2[:,2].sum():.3f}x), incompatible with Fig. 1's 1.144x (vs H.E.S.S. 2022's 2.22x).")
    assert nfw_rat.max() < 0.50

    pub_cnfw_rat = HESS26_FIG1["cNFW"][2.90] / HESS26_FIG1["Ein8.178"][2.90]
    pub_wino_margin_cnfw = HESS26_FIG1["Wino_th"][2.90] / HESS26_FIG1["cNFW"][2.90]
    cnfw_rescaled_rat = pub_cnfw_rat * cnfw_inf
    cnfw_rescaled_m23 = pub_cnfw_rat * cnfw_inf_m23
    wino_margin_rescaled = pub_wino_margin_cnfw / cnfw_inf
    wino_margin_m23 = pub_wino_margin_cnfw / cnfw_inf_m23
    print(f"  [cNFW uniform scale-rescaling]: {cnfw_inf:.3f}x Table II inflation weakens published {pub_cnfw_rat:.2f}x to {cnfw_rescaled_rat:.2f}x Ein8.178 ({cnfw_rescaled_m23:.2f}x via 2210.03140's {cnfw_inf_m23:.2f}x)")
    print(f"    => 2.90 TeV thermal wino margin shrinks from {pub_wino_margin_cnfw:.2f}x to <= {wino_margin_rescaled:.2f}x ({wino_margin_m23:.2f}x via 2210.03140).")

    sv_higg_true = 0.5 * HESS26_FIG1["Higgsino_th"][1.08]  # = 9.5045e-29 cm^3/s (proven in Module 4)
    lim_f2_dp = HESS26_FIG1["FIRE-2"][1.08] * f2_inf_dp
    lim_f2_gm = HESS26_FIG1["FIRE-2"][1.08] * f2_inf_gm
    lim_mwhi  = HESS26_FIG1["Auriga"][1.08] * (HESS26_TAB2[:, 5].sum() / J_mw_hi)
    lim_mwhi_g13 = HESS26_FIG1["Auriga"][1.08] * (HESS26_TAB2[:, 5].sum() / J_mw_hi_g13)
    print(f"\n  [REVISED Thermal Higgsino Verdict (1.08 TeV, true <sv>_line = {sv_higg_true:.4e} cm^3/s)]:")
    print(f"    Einasto 8.178 (pub):  {HESS26_FIG1['Ein8.178'][1.08]:.3e} ({HESS26_FIG1['Ein8.178'][1.08]/sv_higg_true:.2f}x above -> NOT excluded)")
    print(f"    Einasto 8.5   (pub):  {HESS26_FIG1['Ein8.5'][1.08]:.3e} ({HESS26_FIG1['Ein8.5'][1.08]/sv_higg_true:.2f}x above -> NOT excluded)")
    print(f"    NFW           (pub):  {HESS26_FIG1['NFW'][1.08]:.3e} ({HESS26_FIG1['NFW'][1.08]/sv_higg_true:.2f}x above -> NOT excluded)")
    print(f"    cNFW     (rescaled):  {HESS26_FIG1['cNFW'][1.08]*cnfw_inf:.3e} ({HESS26_FIG1['cNFW'][1.08]*cnfw_inf/sv_higg_true:.1f}x above -> NOT excluded)")
    print(f"    FIRE-2   (rescaled):  {lim_f2_dp:.3e}..{lim_f2_gm:.3e} ({lim_f2_dp/sv_higg_true:.2f}..{lim_f2_gm/sv_higg_true:.2f}x above -> NOT excluded)")
    print(f"    Auriga   (published): {HESS26_FIG1['Auriga'][1.08]:.3e} (STILL EXCLUDED by {sv_higg_true/HESS26_FIG1['Auriga'][1.08]:.2f}x; down from 2.54x, face-value H.E.S.S. baseline)")
    print(f"    Hussein+ MW_Bracketed_Range upper (scaled): {lim_mwhi:.3e} flat ({lim_mwhi/sv_higg_true:.2f}x above), {lim_mwhi_g13:.3e} gamma=1.3 ({lim_mwhi_g13/sv_higg_true:.2f}x above -> NOT excluded)")
    assert abs(sv_higg_true / HESS26_FIG1["Auriga"][1.08] - 1.269) < 0.01
    assert lim_f2_dp / sv_higg_true > 4.30 and lim_mwhi / sv_higg_true > 1.50 and lim_mwhi_g13 / sv_higg_true > 1.10

    # 1D. UNVALIDATED H.E.S.S. ON-OFF Proxy Diagnostic
    print("\n1D. UNVALIDATED H.E.S.S. ON-OFF Proxy Diagnostic (explicitly NOT reproducing Fig. 1):")
    geom = build_hess_geometry(PTS_MODEL_A, dgrid=0.05)
    dJ_cnfw_t2_jcum = make_dJdO_from_jcum(HESS26_JCUM['cNFW'],
                                          scale=float(HESS26_TAB2[:, 3].sum() / (HESS26_JCUM['cNFW'][25] - HESS26_JCUM['cNFW'][0])))
    dJ_f2_gm = interp1d(FIRE2_TH, np.exp(np.mean(np.log(list(FIRE2_DJ.values())), axis=0)), fill_value="extrapolate")
    dJ_ou24  = make_dJdO_from_rho(rho_ou24, 8.178)

    for beta_sys, lbl in [(0.0, "stat-only (beta=0)"), (0.01, "1% bkg sys (beta=0.01)")]:
        sc_ein = hess_score(geom, dJ_ein8178, beta_sys)
        r_e85   = sc_ein / hess_score(geom, dJ_ein85, beta_sys)
        r_nfw32 = sc_ein / hess_score(geom, dJ_nfw_t1, beta_sys)
        r_nfw39 = sc_ein / hess_score(geom, dJ_nfw_039, beta_sys)
        r_ct2j  = sc_ein / hess_score(geom, dJ_cnfw_t2_jcum, beta_sys)
        r_ct2d  = sc_ein / hess_score(geom, lambda th: dJ_dp_cnfw(th) * cnfw_inf, beta_sys)
        r_ccor  = sc_ein / hess_score(geom, dJ_dp_cnfw, beta_sys)
        r_f2gm  = sc_ein / hess_score(geom, dJ_f2_gm, beta_sys)
        r_ou    = sc_ein / hess_score(geom, dJ_ou24, beta_sys)
        w_marg  = (HESS26_FIG1["Wino_th"][2.90] / HESS26_FIG1["Ein8.178"][2.90]) / r_ccor
        print(f"  [{lbl}]:")
        print(f"    Published-input checks: Ein8.5={r_e85:.3f} (pub 0.905), NFW(0.32)={r_nfw32:.2f}/NFW(0.39)={r_nfw39:.2f} (pub 1.144),")
        print(f"                            cNFW(TabII+jcum)={r_ct2j:.2f} / cNFW(TabII+Fig3L)={r_ct2d:.2f} (pub 5.77).")
        print(f"    UNVALIDATED proxy estimates: cNFW(corrected)={r_ccor:.1f}x (wino margin ~{w_marg:.2f}x), FIRE-2 gmean={r_f2gm:.2f}x, Ou+2024={r_ou:.0f}x.")
    return geom, dJ_ein8178

# ==============================================================================
# MODULE 2: CHOQUET BALL THEOREM & UNVALIDATED CORE-RADIUS ESTIMATES
# ==============================================================================
def run_module_2(geom, dJ_ein8178):
    print("\n" + "=" * 78)
    print("MODULE 2: CHOQUET BALL THEOREM & UNVALIDATED CORE-RADIUS ESTIMATES")
    print("=" * 78)

    r_sun = 8.178
    def L_ball(R, th_deg):
        th = np.deg2rad(th_deg)
        b = r_sun * np.sin(th); s0 = r_sun * np.cos(th)
        sq = np.sqrt(np.maximum(R**2 - b**2, 0.0))
        return (np.maximum(s0 + sq, 0.0) - np.maximum(s0 - sq, 0.0)) * KPC_CM

    R_vals = np.array([0.08, 0.15, 0.3, 0.6, 1.0, 2.0, 3.0, 6.0, 8.178, 12.0, 50.0, 100.0])
    phi_min = np.inf
    phi_r12 = {}
    for R in R_vals:
        for j in range(25):
            ton, toff, w, wsum = geom[j]
            val = float(np.sum(w * (L_ball(R, ton) - L_ball(R, toff))) / wsum)
            if val < phi_min: phi_min = val
            if j == 12: phi_r12[float(R)] = val
    ton12, toff12, w12, wsum12 = geom[12]
    b_diff_sq = float(np.sum(w12 * ((r_sun * np.sin(np.deg2rad(toff12)))**2 - (r_sun * np.sin(np.deg2rad(ton12)))**2)) / wsum12) * KPC_CM
    cos_floor = float(np.sum(w12 * r_sun * (np.cos(np.deg2rad(ton12)) - np.cos(np.deg2rad(toff12)))) / wsum12) * KPC_CM
    r3, r6 = 3.0 * phi_r12[3.0], 6.0 * phi_r12[6.0]
    print(f"2A. Choquet Ball Kernel Verification (all 25 ROIs, R in [0.08, 100] kpc):")
    print(f"    min_{{j,R}} Phi_j(R) = {phi_min:.4e} cm >= 0 (non-negative for ALL R > 0!)")
    print(f"    Inner-core 1/R regime (r_sun*sin(th) << R <= r_sun, ROI 13): 3*Phi(3)={r3:.4e}, 6*Phi(6)={r6:.4e}, exact <b_OFF^2-b_ON^2>={b_diff_sq:.4e} cm*kpc")
    outer_asymp = cos_floor + b_diff_sq / 200.0
    print(f"    Outer R > r_sun asymptote (ROI 13, R=100 kpc): Phi(100)={phi_r12[100.0]:.4e} vs exact r_sun<dcos>+<db^2>/(2R)={outer_asymp:.4e} cm")
    assert phi_min >= -1e-12
    assert abs(r6 / b_diff_sq - 1.0) < 0.01 and abs(phi_r12[100.0] / outer_asymp - 1.0) < 1e-4

    # 2B. Explicitly labeled UNVALIDATED proxy estimates for critical wino core radii
    sc_ein = hess_score(geom, dJ_ein8178, 0.0)
    target_wino = HESS26_FIG1["Wino_th"][2.90] / HESS26_FIG1["Ein8.178"][2.90]  # 48.85x Ein8.178
    rc_ein = brentq(lambda rc: sc_ein / hess_score(geom, make_dJdO_from_rho(lambda r: rho_ein(r, 8.178, 0.39, 20.0, 0.17, rc), 8.178)) - target_wino, 0.3, 3.0, xtol=2e-3)
    rc_nfw32 = brentq(lambda rc: sc_ein / hess_score(geom, make_dJdO_from_rho(lambda r: rho_nfw(r, 8.0, 0.32, 15.5, rc), 8.0)) - target_wino, 0.2, 3.0, xtol=2e-3)
    rc_nfw39 = brentq(lambda rc: sc_ein / hess_score(geom, make_dJdO_from_rho(lambda r: rho_nfw(r, 8.178, 0.39, 15.5, rc), 8.178)) - target_wino, 0.2, 3.0, xtol=2e-3)
    print(f"2B. UNVALIDATED ON-OFF Proxy Estimates of Critical Wino Core Radii (margin {target_wino:.2f}x Ein8.178):")
    print(f"    Einasto (rho_sun=0.39): r_c^crit ~ {rc_ein:.2f} kpc")
    print(f"    NFW (rho_sun=0.32, Tab I): r_c^crit ~ {rc_nfw32:.2f} kpc; NFW (rho_sun=0.39): r_c^crit ~ {rc_nfw39:.2f} kpc")

# ==============================================================================
# MODULE 3: MASS-BUDGET-CONDITIONAL FERMI-LAT POISSON LIKELIHOOD & COMPARISONS
# ==============================================================================
def pll_stacked(mu, N_use=FERMI25_N16, B_use=FERMI25_B16, S_use=FERMI25_S16):
    def dL(th): return np.sum(N_use * B_use / (mu * S_use + th * B_use) - B_use)
    lo = max(1e-6, -np.min(mu * S_use / B_use) + 1e-6) if mu < 0 else 1e-6
    hi = 5.0
    while dL(hi) > 0: hi *= 2.0
    th = brentq(dL, lo, hi, xtol=1e-13)
    lam = mu * S_use + th * B_use
    return float(np.sum(N_use * np.log(lam) - lam)), float(th)

def run_module_3():
    print("\n" + "=" * 78)
    print("MODULE 3: MASS-BUDGET-CONDITIONAL FERMI-LAT BOUNDS & 2507.15934v2 COMPARISON")
    print("=" * 78)

    # 3A. Gaia DR3 (Ou et al. 2024) Hankel-transform B2 baryonic subtraction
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

    y_fr = 8.19 / (2.0 * 2.35)
    v2_fr = (G_KPC * 3.65e10 / 2.35) * 2.0 * y_fr**2 * (i0(y_fr) * k0(y_fr) - i1(y_fr) * k1(y_fr))
    v2_hk = disk_vc2(8.19, 3.65e10, 2.35, 0.0)
    assert abs(v2_hk / v2_fr - 1.0) < 1e-4

    gaia_R = GAIA_DR3_TAB1[:, 0]; gaia_vc = GAIA_DR3_TAB1[:, 1]
    gaia_stat = np.maximum(GAIA_DR3_TAB1[:, 2], GAIA_DR3_TAB1[:, 3])
    gaia_tot5 = np.hypot(gaia_stat, 0.05 * gaia_vc)
    v2_bary = np.array([G_KPC * M_B * R / (R + R_B)**2 + sum(disk_vc2(R, *d) for d in DISKS) for R in gaia_R])
    M_DM_nom = gaia_R * np.maximum(gaia_vc**2 - v2_bary, 0.0) / G_KPC
    M_DM_c15 = gaia_R * np.maximum((gaia_vc - gaia_tot5)**2 - 1.15 * v2_bary, 0.0) / G_KPC
    print(f"\n3A. Gaia DR3 (Ou et al. 2024) Hankel B2 subtraction (Freeman check rel err = {abs(v2_hk/v2_fr-1):.2e}):")
    for idx in [0, 4, 8, 18]:
        print(f"    R={gaia_R[idx]:5.2f} kpc: vc={gaia_vc[idx]:5.1f}, vbary={np.sqrt(v2_bary[idx]):5.1f} -> "
              f"M_DM={M_DM_nom[idx]/1e10:.3f}e10 Msun (cons -5%vc,+15%b: {M_DM_c15[idx]/1e10:.3f}e10)")
    assert abs(M_DM_nom[4] / 1e10 - 4.703) < 0.02

    # 3B. Actual-data stacked 1-10 deg Fermi-LAT Poisson profile likelihood (2507.15934v2 Fig. 4, Eq. 17)
    rm = minimize_scalar(lambda m: -pll_stacked(m)[0], bounds=(-0.5, 1.0), method='bounded', options={'xatol': 1e-12})
    mu_hat_the = float(rm.x)
    ll_max, _ = pll_stacked(mu_hat_the)
    ll_0, th_0 = pll_stacked(0.0)
    ll_base = ll_0 if mu_hat_the < 0 else ll_max
    ts_disc = float(np.sign(mu_hat_the) * 2.0 * (ll_max - ll_0))
    mu95_obs_the = float(brentq(lambda m: 2.0 * (ll_base - pll_stacked(m)[0]) - 2.705543454, 0.0, 2.0, xtol=1e-12))
    la0, _ = pll_stacked(0.0, th_0 * FERMI25_B16)
    mu95_exp_the = float(brentq(lambda m: 2.0 * (la0 - pll_stacked(m, th_0 * FERMI25_B16)[0]) - 2.705543454, 0.0, 2.0, xtol=1e-12))
    print(f"\n3B. Actual-Data Stacked 1-10 deg Fermi-LAT Poisson Profile Likelihood (2507.15934v2 Fig. 4, Eq. 17):")
    print(f"    N_tot = {int(FERMI25_N16.sum())} photons, p8r3 sum = {FERMI25_B16.sum():.2f}, Thelma 2.86 TeV wino sum = {FERMI25_S16.sum():.2f}")
    print(f"    mu_hat = {mu_hat_the:.5f}, sign*TS = {ts_disc:.5f}, theta_hat(0) = {th_0:.5f}")
    print(f"    mu95_obs = {mu95_obs_the:.5f} (Fig. 9: 0.4506, +3.3% conservative)")
    print(f"    mu95_exp = {mu95_exp_the:.5f} (Fig. 9: 0.4689, +3.8% conservative)")
    assert abs(mu95_obs_the / 0.4506 - 1.0) < 0.04 and abs(mu95_exp_the / 0.4689 - 1.0) < 0.04

    # Solid angles & radial shell kernels (r_sun = 8.23 kpc)
    r_sun = 8.23
    r_edges = np.array([
        0.0, 0.035, 0.07136, 0.105, 0.14364, 0.20, 0.30, 0.40, 0.50, 0.65, 0.80, 1.00,
        1.25, 1.50, 1.80, 2.15, 2.50, 2.90, 3.35, 3.85, 4.40, 5.00, 5.65, 6.27, 6.95,
        7.60, 8.23, 9.20, 10.24, 12.0, 15.24, 20.0, 30.0, 50.0, 100.0
    ])
    M = len(r_edges) - 1
    r_mid = 0.5 * (r_edges[:-1] + r_edges[1:])
    V_shell = (4.0 / 3.0) * np.pi * (r_edges[1:]**3 - r_edges[:-1]**3)

    Om_geo_9 = np.zeros(9)
    K_ann = np.zeros((9, M))
    for i in range(9):
        th1, th2 = 1.0 + i, 2.0 + i
        th_d = 0.5 * (th2 - th1) * xg12 + 0.5 * (th2 + th1)
        w_th = np.deg2rad(0.5 * (th2 - th1) * wg12)
        th = np.deg2rad(th_d)
        phi_unm = 2.0 * np.pi - 4.0 * np.arcsin(np.minimum(1.0, np.sin(np.deg2rad(1.0)) / np.sin(th)))
        dOm = phi_unm * np.sin(th) * w_th
        Om_geo_9[i] = float(np.sum(dOm))
        b = r_sun * np.sin(th)[:, None]; s0 = r_sun * np.cos(th)[:, None]
        sq = np.sqrt(np.maximum(r_edges[None, :]**2 - b**2, 0.0))
        L_ball = np.maximum(s0 + sq, 0.0) - np.maximum(s0 - sq, 0.0)
        K_ann[i, :] = np.sum(dOm[:, None] * np.diff(L_ball, axis=1), axis=0) * KPC_CM

    J_THE_SMASK = float(np.sum(FERMI25_THELMA_DJ9 * Om_geo_9 * FERMI_FPS_9))
    J_THE_NOPSK = float(np.sum(FERMI25_THELMA_DJ9 * Om_geo_9))
    K_stack_sm = np.sum(K_ann * FERMI_FPS_9[:, None], axis=0)
    K_stack_np = np.sum(K_ann, axis=0)
    print(f"    J_Thelma(1-10 deg, |b|>=1): 4FGL SMask = {J_THE_SMASK:.4e}, no PS = {J_THE_NOPSK:.4e} GeV^2 cm^-5")

    # Portail et al. (2017) bulge box [-2.2, 2.2] x [-1.4, 1.4] x [-1.2, 1.2] kpc
    nx, ny, nz = 110, 70, 60
    dx, dy, dz = 2.2 / nx, 1.4 / ny, 1.2 / nz
    xg = (np.arange(nx) + 0.5) * dx; yg = (np.arange(ny) + 0.5) * dy; zg = (np.arange(nz) + 0.5) * dz
    XX, YY, ZZ = np.meshgrid(xg, yg, zg, indexing='ij')
    RR = np.sqrt(XX**2 + YY**2 + ZZ**2)
    dV_box = 8.0 * dx * dy * dz
    V_box = np.histogram(RR, bins=r_edges)[0].astype(float) * dV_box
    assert abs(V_box.sum() - 29.568) < 1e-6

    def row_M(r_cut): return (V_shell * (r_edges[1:] <= r_cut + 1e-9)) * GEV_CM3_TO_MSUN_KPC3
    row_box = V_box * GEV_CM3_TO_MSUN_KPC3
    idx_sun = int(np.argmin(np.abs(r_edges[1:] - r_sun)))
    row_sun = np.zeros(M); row_sun[idx_sun] = 1.0

    def solve_stacked_kkt(K_vec, J_the_ref, A_ub, b_ub, monotonic=True, label=""):
        U = np.triu(np.ones((M, M))) if monotonic else np.eye(M)
        A_var = A_ub @ U
        row_sc = np.maximum(np.max(np.abs(A_var), axis=1), 1.0)
        A_sc = A_var / row_sc[:, None]; b_sc = b_ub / row_sc
        K_sc = K_vec / 1e22
        lp0 = linprog(np.ones(M), A_ub=A_sc, b_ub=b_sc, bounds=[(0, None)] * M, method='highs')
        assert lp0.success
        def fg(x):
            rho = U @ x
            return float(np.sum(K_sc * rho**2)), U.T @ (2.0 * K_sc * rho)
        cons = [{'type': 'ineq', 'fun': lambda x, i=i: b_sc[i] - float(np.dot(A_sc[i], x)),
                 'jac': lambda x, i=i: -A_sc[i]} for i in range(len(b_sc))]
        sol = minimize(fg, lp0.x, jac=True, method='SLSQP', bounds=[(0, None)] * M,
                       constraints=cons, options={'ftol': 1e-15, 'maxiter': 800})
        x = np.maximum(sol.x, 0.0)
        for _ in range(50):
            fv, gv = fg(x)
            rlp = linprog(gv, A_ub=A_sc, b_ub=b_sc, bounds=[(0, None)] * M, method='highs')
            s = rlp.x
            gap = float(np.dot(gv, x - s))
            if gap <= 1e-12 * max(fv, 1e-12): break
            dr = U @ (s - x); den = 2.0 * float(np.sum(K_sc * dr**2))
            x = x + (min(1.0, gap / den) if den > 1e-30 else 0.0) * (s - x)
        fv, gv = fg(x)
        rlp = linprog(gv, A_ub=A_sc, b_ub=b_sc, bounds=[(0, None)] * M, method='highs')
        gap = max(float(np.dot(gv, x - rlp.x)), 0.0)
        J_lb = (fv - gap) * 1e22
        rel_gap = gap / max(fv, 1e-30)
        mu_obs_c = mu95_obs_the * (J_the_ref / J_lb)
        mu_exp_c = mu95_exp_the * (J_the_ref / J_lb)
        ts_obs_1 = 2.0 * (ll_base - pll_stacked(J_lb / J_the_ref)[0])
        print(f"    {label:54s} | J_lb={J_lb:.4e} (gap={rel_gap:.1e}) | mu_obs<={mu_obs_c:.4f}, mu_exp<={mu_exp_c:.4f}, TS(1)>={ts_obs_1:.2f}")
        assert rel_gap < 1e-9
        return J_lb, mu_obs_c, mu_exp_c, U @ x

    print("\n  [Mass-Budget-Conditional Zero-Surrogate KKT-Certified Bounds on Stacked 1-10 deg Fermi-LAT Data]:")
    A_std = np.vstack([-row_M(8.23), -row_box, -row_sun, +row_M(0.14364)])
    _, m_sm, _, rho_p1s = solve_stacked_kkt(K_stack_sm, J_THE_SMASK, A_std, np.array([-4.00e10, -2.7e9, -0.30, 1e8]), True,  "Gaia con (4.0e10)+Portail 1s (2.7e9), rho>=0.30 [SMask]")
    _, m_np, _, _       = solve_stacked_kkt(K_stack_np, J_THE_NOPSK, A_std, np.array([-4.00e10, -2.7e9, -0.30, 1e8]), True,  "Gaia con (4.0e10)+Portail 1s (2.7e9), rho>=0.30 [NoPS]")
    assert abs(m_sm / m_np - 1.0) < 0.005  # < 0.5% mask sensitivity

    _, m_nom_c, _, _    = solve_stacked_kkt(K_stack_sm, J_THE_SMASK, A_std, np.array([-4.70e10, -3.2e9, -0.38, 1e8]), True,  "Gaia nom (4.7e10)+Portail cen (3.2e9), rho>=0.38")
    _, m_ext_g, _, _    = solve_stacked_kkt(K_stack_sm, J_THE_SMASK, A_std, np.array([-2.85e10, -2.7e9, -0.30, 1e8]), True,  "Gaia -5%vc/+15%b (2.85e10)+Portail 1s (2.7e9)")
    _, m_no_g,  _, _    = solve_stacked_kkt(K_stack_sm, J_THE_SMASK, A_std, np.array([ 0.0,     -2.7e9, -0.30, 1e8]), True,  "Portail 1s ONLY (ZERO Gaia, 2.7e9), rho>=0.30")
    _, m_p1s_nm, _, _   = solve_stacked_kkt(K_stack_sm, J_THE_SMASK, A_std, np.array([-4.00e10, -2.7e9, -0.30, 1e8]), False, "Gaia con (4.0e10)+Portail 1s (2.7e9), NON-MONOTONIC")
    _, m_nom_p2, _, _   = solve_stacked_kkt(K_stack_sm, J_THE_SMASK, A_std, np.array([-4.70e10, -2.2e9, -0.30, 1e8]), True,  "Gaia nom (4.7e10)+Portail 2s (2.2e9), rho>=0.30")
    _, m_con_p2, _, _   = solve_stacked_kkt(K_stack_sm, J_THE_SMASK, A_std, np.array([-4.00e10, -2.2e9, -0.30, 1e8]), True,  "Gaia con (4.0e10)+Portail 2s (2.2e9), rho>=0.30")
    _, m_con_p2nm, _, _ = solve_stacked_kkt(K_stack_sm, J_THE_SMASK, A_std, np.array([-4.00e10, -2.2e9, -0.30, 1e8]), False, "Gaia con (4.0e10)+Portail 2s (2.2e9), NON-MONOTONIC")
    _, m_hoop, _, _     = solve_stacked_kkt(K_stack_sm, J_THE_SMASK, A_std, np.array([-4.00e10, -1.7e9, -0.30, 1e8]), True,  "Gaia con (4.0e10)+Hooper min (1.7e9), rho>=0.30")
    assert m_nom_c < 0.50 and m_sm < 0.71 and m_ext_g < 0.74 and m_no_g < 0.75 and m_p1s_nm < 0.73 and m_nom_p2 < 1.00

    # Reference nuclear DM masses inside r < 143.64 pc (1 deg) for cuspy benchmark halos
    r_nuc = np.linspace(1e-6, 0.14364, 2001)
    M_nuc_ein  = float(np.trapezoid(4*np.pi*r_nuc**2 * rho_ein(r_nuc, 8.178, 0.39), r_nuc) * GEV_CM3_TO_MSUN_KPC3)
    M_nuc_nfw  = float(np.trapezoid(4*np.pi*r_nuc**2 * rho_nfw(r_nuc, 8.0, 0.32), r_nuc) * GEV_CM3_TO_MSUN_KPC3)
    M_nuc_aur6 = float(np.trapezoid(4*np.pi*r_nuc**2 * make_loglog_rho(AUR_R, AUR_HALOS[6])(r_nuc), r_nuc) * GEV_CM3_TO_MSUN_KPC3)
    print("\n  [Nuclear Mass Cap Sensitivity M_DM(<144 pc) (Gaia 4.0e10 + Portail 1s 2.7e9 + rho>=0.30)]:")
    print(f"    Benchmark M_DM(<144 pc): NFW(0.32)={M_nuc_nfw:.2e}, Einasto(8.178)={M_nuc_ein:.2e}, Auriga H6={M_nuc_aur6:.2e} M_sun (vs M_tot<150 pc ~ 5.0e8)")
    for cap in [5e7, 1e8, 2e8, 3e8, 5e8]:
        solve_stacked_kkt(K_stack_sm, J_THE_SMASK, A_std, np.array([-4.00e10, -2.7e9, -0.30, cap]), True, f"Nuclear cap M_DM(<144 pc) <= {cap:.1e} M_sun")

    # Ou+ 2024 stacked limit
    M_box_ou = float(np.sum(rho_ou24(RR)) * dV_box * GEV_CM3_TO_MSUN_KPC3)
    rho_ou_sh = rho_ou24(r_mid)
    J_ou_sm = float(np.sum(K_stack_sm * rho_ou_sh**2))
    print(f"\n  [Ou et al. (2024) Gaia DR3 Best-Fit Halo on Stacked 1-10 deg Data]:")
    print(f"    M_box = {M_box_ou:.3e} M_sun, J_stack(SMask) = {J_ou_sm:.4e} => mu95_obs = {mu95_obs_the*J_THE_SMASK/J_ou_sm:.4f}, mu95_exp = {mu95_exp_the*J_THE_SMASK/J_ou_sm:.4f}")

    # 3B-bis. Explicit Comparison with Safdi & Xu (arXiv:2507.15934v2) Cored Einasto & Milky Way Dwarfs
    print("\n3B-bis. Cored Einasto Portail-Box Mass Check & Complementary Comparison with arXiv:2507.15934v2:")
    def M_box_cored_ein(rc, r_s_sun=8.23, rho_sun=0.38):
        return float(np.sum(rho_ein(RR, r_sun=r_s_sun, rho0=rho_sun, rs=20.0, alpha=0.17, rc=rc)) * dV_box * GEV_CM3_TO_MSUN_KPC3)

    rc_32 = brentq(lambda rc: M_box_cored_ein(rc) - 3.2e9, 0.0, 10.0)
    rc_27 = brentq(lambda rc: M_box_cored_ein(rc) - 2.7e9, 0.0, 10.0)
    rc_22 = brentq(lambda rc: M_box_cored_ein(rc) - 2.2e9, 0.0, 10.0)
    rc_17 = brentq(lambda rc: M_box_cored_ein(rc) - 1.7e9, 0.0, 10.0)
    rc_27_8178 = brentq(lambda rc: M_box_cored_ein(rc, 8.178) - 2.7e9, 0.0, 10.0)
    rc_22_8178 = brentq(lambda rc: M_box_cored_ein(rc, 8.178) - 2.2e9, 0.0, 10.0)
    M_box_0   = M_box_cored_ein(0.0)
    r_sph823  = np.linspace(0.0, 8.23, 4001)
    M_823_0   = float(np.trapezoid(4*np.pi*r_sph823**2 * rho_ein(r_sph823, 8.23, 0.38, 20.0, 0.17, 0.0), r_sph823) * GEV_CM3_TO_MSUN_KPC3)
    M_box_67  = M_box_cored_ein(6.7)
    M_box_37_02 = M_box_cored_ein(3.7, 8.23, 0.20)

    def mu_stacked_ein(rc):
        j_val = float(np.sum(K_stack_sm * rho_ein(r_mid, 8.23, 0.38, 20.0, 0.17, rc)**2))
        return mu95_obs_the * J_THE_SMASK / j_val

    rc_stack_crit = brentq(lambda rc: mu_stacked_ein(rc) - 1.0, 0.0, 8.0)
    rc_fig8_raw = float(np.interp(0.0, np.log10(FERMI25_MU_OBS_RAW), FERMI25_RC))
    rc_fig8_pc  = float(np.interp(0.0, np.log10(FERMI25_MU_OBS_PC),  FERMI25_RC))
    rc_fig8_exp = float(np.interp(0.0, np.log10(FERMI25_MU_EXP),     FERMI25_RC))
    mu_dwarf_286 = FERMI15_DWARF_WW_286 / FERMI25_WINO_TOT_286

    print(f"    Cored Einasto (rs=20 kpc, alpha=0.17, rho_sun=0.38 GeV/cm^3, r_sun=8.23 kpc):")
    print(f"      M_box(r_c=0) = {M_box_0:.4e} M_sun (M_DM(<8.23 kpc) = {M_823_0:.4e} M_sun)")
    print(f"      M_box = 3.2e9 M_sun (Portail cen) crossed at r_c = {rc_32:.3f} kpc")
    print(f"      M_box = 2.7e9 M_sun (Portail -1s) crossed at r_c = {rc_27:.3f} kpc (r_sun=8.178: {rc_27_8178:.3f} kpc)")
    print(f"      M_box = 2.2e9 M_sun (Portail -2s) crossed at r_c = {rc_22:.3f} kpc (r_sun=8.178: {rc_22_8178:.3f} kpc)")
    print(f"      M_box = 1.7e9 M_sun (Hooper min)  crossed at r_c = {rc_17:.3f} kpc")
    print(f"      At r_c = 6.7 kpc (rho_sun=0.38): M_box = {M_box_67:.3e} M_sun (OUTSIDE Portail set!), stacked mu95_obs = {mu_stacked_ein(6.7):.2f}")
    print(f"      At r_c = 3.7 kpc (rho_sun=0.20): M_box = {M_box_37_02:.3e} M_sun (OUTSIDE Portail set!)")
    print(f"      Stacked 1-10 deg cored-Einasto exclusion crosses mu95_obs=1 at r_c = {rc_stack_crit:.3f} kpc")
    print(f"    Safdi & Xu (arXiv:2507.15934v2) Fig. 8 19-annulus cored-Einasto crossings (mu95=1):")
    print(f"      Unconstrained obs: r_c = {rc_fig8_raw:.2f} kpc (~6.7 kpc reported), P.C. obs: {rc_fig8_pc:.2f} kpc, expected: {rc_fig8_exp:.2f} kpc")
    print(f"    Milky Way dwarf spheroidal search (Ackermann et al. 2015, arXiv:1503.02641; 2507.15934v2 Fig. 6):")
    print(f"      15-dSph W+W- 95% UL = {FERMI15_DWARF_WW_286:.3e} vs 2.86 TeV wino {FERMI25_WINO_TOT_286:.3e} cm^3/s => mu95_dwarf = {mu_dwarf_286:.3f} < 1 ({1/mu_dwarf_286:.2f}x exclusion, independent of MW profile)")
    assert 1.80 < rc_27 < 1.88 and 2.18 < rc_22 < 2.26
    assert 6.60 < rc_fig8_raw < 6.80 and 6.30 < rc_fig8_pc < 6.45 and 4.15 < rc_fig8_exp < 4.25
    assert M_box_67 < 0.5e9 and mu_dwarf_286 < 0.65

    # Oblateness check directly on actual stacked 1-10 deg Fermi-LAT likelihood
    print("\n  [Oblateness Check (q = c/a aligned with disk, fixed Portail box mass) on Actual Stacked Data]:")
    def eval_step(m_arr, rho_sh):
        return rho_sh[np.clip(np.searchsorted(r_edges, m_arr, side='right') - 1, 0, M - 1)]
    m1_box = np.sqrt(XX**2 + YY**2 + ZZ**2)
    u_o = np.linspace(0.0, 1.0, 100)
    J_q = {}
    for q in [1.0, 0.70, 0.50]:
        mq_box = np.sqrt(XX**2 + YY**2 + (ZZ / q)**2)
        A_box = float(np.sum(eval_step(m1_box, rho_p1s)) / np.sum(eval_step(mq_box, rho_p1s)))
        ann_J = np.zeros(9)
        for i in range(9):
            th_a = np.linspace(np.deg2rad(1.0 + i), np.deg2rad(2.0 + i), 6)
            ang = np.zeros(len(th_a))
            for kt, t in enumerate(th_a):
                s0 = r_sun * np.cos(t); sm = r_sun + 100.0
                s = np.concatenate([(s0 - s0 * np.sinh(5.0 * u_o) / np.sinh(5.0))[::-1][:-1],
                                    s0 + (sm - s0) * np.sinh(5.0 * u_o) / np.sinh(5.0)])
                pmin = np.arcsin(min(1.0, np.sin(np.deg2rad(1.0)) / np.sin(t)))
                if pmin >= 0.5 * np.pi - 1e-9: continue
                phis = np.linspace(pmin, 0.5 * np.pi, 14)
                xg_ = r_sun - s[:, None] * np.cos(t)
                yg_ = s[:, None] * np.sin(t) * np.cos(phis)[None, :]
                zg_ = s[:, None] * np.sin(t) * np.sin(phis)[None, :]
                rho_g = A_box * eval_step(np.sqrt(xg_**2 + yg_**2 + (zg_ / q)**2), rho_p1s)
                ang[kt] = 4.0 * np.trapezoid(np.trapezoid(rho_g**2, s, axis=0) * KPC_CM, phis) * np.sin(t)
            ann_J[i] = np.trapezoid(ang, th_a) * FERMI_FPS_9[i]
        J_q[q] = float(np.sum(ann_J))
        print(f"    q = {q:.2f}: A_box = {A_box:.4f}, J_stack(q) = {J_q[q]:.4e}, J(q)/J(1.0) = {J_q[q]/J_q[1.0]:.4f}")
    assert J_q[0.70] > J_q[1.0] and J_q[0.50] > J_q[1.0]

    # 3C. Multi-Annulus Poisson Profile Likelihood Convexity Theorem
    print("\n3C. Multi-Annulus Poisson Profile Likelihood Convexity Theorem:")
    J_scan = np.linspace(0.0, 2.0, 81)
    psi_vals = np.array([2.0 * (ll_0 - pll_stacked(float(jv))[0]) for jv in J_scan])
    d2_psi = np.diff(psi_vals, 2) / (J_scan[1] - J_scan[0])**2
    # Verify C^1 convex non-decreasing LOWER envelope psi_lower_i(J) <= psi_i(J) <= TS(mu=1)
    # on a 2-annulus upward-fluctuation Poisson test (where naive max(0, psi_i) violates <= TS)
    B_t1, S_t1 = 0.5 * FERMI25_B16, 0.5 * FERMI25_S16
    N_t1 = B_t1 + 2.0 * S_t1  # annulus 1 has strong upward fluctuation (J_hat_1 = 2 > 0)
    N_t2 = B_t1               # annulus 2 matches background (J_hat_2 = 0)
    l0_t1, _ = pll_stacked(0.0, N_t1, B_t1, S_t1)
    l0_t2, _ = pll_stacked(0.0, N_t2, B_t1, S_t1)
    jhat_t1 = float(minimize_scalar(lambda j: -pll_stacked(j, N_t1, B_t1, S_t1)[0], bounds=(0.0, 5.0), method='bounded').x)
    psi_min_t1 = 2.0 * (l0_t1 - pll_stacked(jhat_t1, N_t1, B_t1, S_t1)[0])
    psi1_at1 = 2.0 * (l0_t1 - pll_stacked(1.0, N_t1, B_t1, S_t1)[0])
    psi2_at1 = 2.0 * (l0_t2 - pll_stacked(1.0, N_t2, B_t1, S_t1)[0])
    psi_low_sum = (psi_min_t1 if 1.0 <= jhat_t1 else psi1_at1) + psi2_at1
    # Joint one-sided profile TS(mu=1) for the 2-annulus system
    def joint_ll_2ann(mu):
        return pll_stacked(mu, N_t1, B_t1, S_t1)[0] + pll_stacked(mu, N_t2, B_t1, S_t1)[0]
    mu_hat_2 = float(minimize_scalar(lambda m: -joint_ll_2ann(m), bounds=(0.0, 5.0), method='bounded').x)
    assert 0.0 < mu_hat_2 < 1.0
    ts_joint_2 = 2.0 * (joint_ll_2ann(mu_hat_2) - joint_ll_2ann(1.0))
    naive_clamp_sum = max(0.0, psi1_at1) + max(0.0, psi2_at1)
    assert psi_low_sum <= psi1_at1 + psi2_at1 + 1e-12 <= ts_joint_2 + 1e-12
    assert naive_clamp_sum > ts_joint_2  # confirms naive max(0, psi_i) is NOT a valid lower bound

    w_ann = (Om_geo_9 * FERMI_FPS_9) / np.sum(Om_geo_9 * FERMI_FPS_9)
    s_unit = FERMI25_S16 / J_THE_SMASK
    psi_9_asimov = []
    for i in range(9):
        Bi = w_ann[i] * (th_0 * FERMI25_B16)
        Si = (FERMI25_THELMA_DJ9[i] * Om_geo_9[i] * FERMI_FPS_9[i]) * s_unit
        l0i, _ = pll_stacked(0.0, Bi, Bi, Si)
        l1i, _ = pll_stacked(1.0, Bi, Bi, Si)
        psi_9_asimov.append(2.0 * (l0i - l1i))
    ts_stack_asimov = 2.0 * (la0 - pll_stacked(1.0, th_0 * FERMI25_B16)[0])
    print(f"    Verified concavity of l(J) / convexity of psi(J) = 2[l(0)-l(J)] on actual 16-bin data:")
    print(f"    min(d^2 psi / dJ^2) = {d2_psi.min():.4f} > 0 (strictly convex everywhere on J/J_Thelma in [0, 2])")
    print(f"    2-annulus upward-fluctuation check: sum(psi_lower)={psi_low_sum:.3f} <= sum(psi)={psi1_at1+psi2_at1:.3f} <= TS(1)={ts_joint_2:.3f} (while naive max(0,psi)={naive_clamp_sum:.3f} > TS(1))")
    print(f"    9-annulus Asimov profile TS(mu=1, Thelma) = {sum(psi_9_asimov):.3f} vs stacked Asimov {ts_stack_asimov:.3f} (identical total bg th_0*B)")
    assert d2_psi.min() > 0.0 and sum(psi_9_asimov) > ts_stack_asimov

    # 3D. Clearly Labeled 19-Annulus Expected-Sensitivity Surrogate ONLY (Fig. 8 r_c grid)
    print("\n3D. LABELED SURROGATE ONLY — 19-Annulus Expected-Sensitivity Model (2507.15934v2 Fig. 8):")
    print("    (Fitted to expected cored-Einasto limits ONLY; no observed-data claim.)")
    K_19 = np.zeros((19, M))
    for i in range(19):
        th1, th2 = 1.0 + i, 2.0 + i
        th_d = 0.5 * (th2 - th1) * xg12 + 0.5 * (th2 + th1)
        w_th = np.deg2rad(0.5 * (th2 - th1) * wg12)
        th = np.deg2rad(th_d)
        phi_unm = 2.0 * np.pi - 4.0 * np.arcsin(np.minimum(1.0, np.sin(np.deg2rad(1.0)) / np.sin(th)))
        dOm = phi_unm * np.sin(th) * w_th
        b = r_sun * np.sin(th)[:, None]; s0 = r_sun * np.cos(th)[:, None]
        sq = np.sqrt(np.maximum(r_edges[None, :]**2 - b**2, 0.0))
        L_ball = np.maximum(s0 + sq, 0.0) - np.maximum(s0 - sq, 0.0)
        K_19[i, :] = np.sum(dOm[:, None] * np.diff(L_ball, axis=1), axis=0) * KPC_CM
    th_19 = np.arange(1.5, 20.5, 1.0)
    J_cored = np.array([K_19 @ (rho_ein(r_mid, 8.23, 0.38, 20.0, 0.17, rc)**2) for rc in FERMI25_RC])
    def fit_loss(par):
        w = np.exp(par[0]) * (th_19**(-par[1]))
        mu_p = 1.0 / np.sqrt(np.sum(w[None, :] * J_cored**2, axis=1))
        return float(np.sum((np.log(mu_p) - np.log(FERMI25_MU_EXP))**2))
    res_f = minimize(fit_loss, [-100.0, 2.0], method='Nelder-Mead')
    W_F = np.exp(res_f.x[0]) * (th_19**(-res_f.x[1]))
    mu_fit = 1.0 / np.sqrt(np.sum(W_F[None, :] * J_cored**2, axis=1))
    max_err = float(np.max(np.abs(mu_fit / FERMI25_MU_EXP - 1.0)))
    mu_ou_sur = float(1.0 / np.sqrt(np.sum(W_F * (K_19 @ (rho_ou_sh**2))**2)))
    print(f"    2-parameter expected-limit surrogate max rel err = {max_err*100:.2f}%; Ou+2024 surrogate mu_exp = {mu_ou_sur:.4f}")
    assert max_err < 0.03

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
    x = MW * r; x1 = 718.0 / 853.0
    dv0 = (ALPHA1**2 / (2.0 * np.pi * r)) * ((41.0 / 6.0) * np.log(MZ * r) + 1.97247)
    dvinf = (ALPHA_EM**2 / (2.0 * np.pi * r)) * (80.0 / 9.0) * (np.log(MZ * r) + GAMMA_E)
    if x <= x1:
        t1 = dv0 / (1.0 + (97.0/12306436.0)*np.exp(-(484.0/119.0)*x))
        t2 = -(ALPHA_EM**2 / r) * (71.0/104.0 + (145.0/2109.0)*x) / (1.0 + (262.0/185.0)*np.exp(-(961.0/412.0)*x))
        t3 = ((41.0/(19.0*r)) + (42.0/11.0)*MW) / (1.0 + 126870.0*np.exp((484.0/119.0)*x))
        return t1 + t2 + t3
    if x > 200.0: return dvinf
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

    eta = ALPHA_EM / 1e-2
    S_coul_ex = (2.0 * np.pi * eta) / (1.0 - np.exp(-2.0 * np.pi * eta))
    S_coul_nm = solve_riccati(1000.0, lambda r: np.array([[-ALPHA_EM / r]]), 1, v_rel=1e-2, r_min=1e-7, r_max=200.0)[0, 0]
    assert abs(S_coul_nm / S_coul_ex - 1.0) < 1e-4
    print(f"4A. 1-ch Coulomb verification: exact={S_coul_ex:.6f}, Riccati={S_coul_nm:.6f} (rel err={abs(S_coul_nm/S_coul_ex-1):.2e})")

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
    print(f"    At 2.86 TeV: LO S11={Sw_lo[1,1]:.2f} (tree*S={sv_w_line_lo:.3e}), "
          f"NLO S11={Sw_nlo[1,1]:.2f} (+{100*(Sw_nlo[1,1]/Sw_lo[1,1]-1):.1f}%, tree*S={sv_w_line_nlo:.3e})")
    assert abs(Mw_res_lo - 2286.0) < 4.0 and abs(Mw_res_nlo - 2419.0) < 3.0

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
    pred_semi_108 = BENEKE20_HIGGSINO_SEMI_108 * nlo_lo_rat
    pub_fig1_108  = HESS26_FIG1["Higgsino_th"][1.08]
    print(f"4C. 3-ch Higgsino: M_res1(LO)={Mh_res_lo:.1f} GeV, M_res1(NLO)={Mh_res_nlo:.1f} GeV (+{100*(Mh_res_nlo/Mh_res_lo-1):.2f}%)")
    print(f"    At 1.08 TeV: S33(LO)={Sh_lo_108:.4f}, S33(NLO)={Sh_nlo_108:.4f} (NLO/LO={nlo_lo_rat:.4f})")
    print(f"    Factor-of-2 proof on 2608.07234 Fig. 1:")
    print(f"      1912.02034 NLL' <sv>_{{gamma+X}} (LO pot.) * NLO/LO = {pred_semi_108:.4e} cm^3/s")
    print(f"      2608.07234 Fig. 1 plotted Higgsino curve           = {pub_fig1_108:.4e} cm^3/s (ratio={pub_fig1_108/pred_semi_108:.4f}!)")
    print(f"      TRUE <sv>_line = 0.5 * <sv>_{{gamma+X}}              = {0.5*pub_fig1_108:.4e} cm^3/s")
    assert abs(pub_fig1_108 / pred_semi_108 - 1.0) < 0.01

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
    m_chi_h = 1080.0
    m_Xe = 122.3; mu_Xe = m_chi_h * m_Xe / (m_chi_h + m_Xe)
    m_Fe = 52.0;  mu_Fe = m_chi_h * m_Fe / (m_chi_h + m_Fe)
    v_max_earth = (544.0 + 250.0) / 299792.458
    v_max_sun   = np.hypot(1380.0, 600.0) / 299792.458
    dmax_Xe_keV = 0.5 * mu_Xe * v_max_earth**2 * 1e6
    dmax_Fe_keV = 0.5 * mu_Fe * v_max_sun**2 * 1e6
    print(f"4D. Collider & Inelastic Kinematics:")
    print(f"    Wino chargino (dm=164.1 MeV): c*tau = {ctau_w:.2f} cm (BR(pi+)={br_w*100:.1f}%)")
    print(f"    Higgsino chargino (dm=355 MeV): c*tau = {ctau_h:.2f} cm (BR(pi+)={br_h*100:.1f}%)")
    print(f"    1.08 TeV Higgsino inelastic ceilings: lab Xe = {dmax_Xe_keV:.0f} keV; solar-core Fe = {dmax_Fe_keV:.0f} keV (Pospelov & Ramani 2026: delta > 566 keV)")
    assert 5.4 < ctau_w < 6.4 and 0.60 < ctau_h < 0.72
    assert 350 < dmax_Xe_keV < 410 and dmax_Fe_keV > 566

if __name__ == "__main__":
    geom, dJ_ein = run_module_1()
    run_module_2(geom, dJ_ein)
    run_module_3()
    run_module_4()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.perf_counter() - T_START:.2f} s.")
    print("=" * 78)
