#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons Problem PC-002884 (Revised):
"Validity of the conformal sound-velocity bound in cold dense three-colour QCD"

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network, no external files required.
(If the ancillary HDF5 dataset from arXiv:2406.09273 is present locally, an optional
cross-check against the raw 300x2000 bootstrap and 150x150 GP HDF5 arrays is also executed.)

Verifies:
  1. Exact analytical theorems (Theorem 1: Phi_gamma monotonicity, Rayleigh-Ritz bound,
     Branch-A & Branch-B integrated conformal violation; Theorem 2: global trace-anomaly
     threshold vs local cs^2 in color-superconducting quark matter) via randomized
     multi-phase-transition EOS stress tests and exact sharpness constructions.
  2. Reproduction of coordinated Dec 16, 2026 complete 4-loop N3LO cold QCD pressure
     (arXiv:2612.26762 Tables I-II & Eq. 12; arXiv:2612.27161 Eq. 1, End Matter Table I
     & Eqs. 3-4) and scale-marginalized Bayesian `abc` MHO posteriors (arXiv:2303.02175,
     2612.27161 Fig. 2).
  3. Zero-strangeness N_c = 3 QCD (n_s = 0, mu_u = mu_d = mu_B/3, mu_s = 0; zero astrophysics),
     with all quantitative bounds explicitly framed as CONDITIONAL on their inputs:
       (a) Exact asymptotic-freedom (mu_H -> inf) crossing densities conditional on
           phenomenological SNM parametrizations (Hebeler 1303.4662 Eq. 2 fit and
           (K0, Q0) nuclear-matter Taylor expansions).
       (b) Pure continuum physical-mass N_f = 2+1 lattice QCD (arXiv:2406.09273, NO pQCD)
           + exact Cohen inequality: multi-point a-priori vs post-selected mu_I = 3.13 GeV
           bootstrap bounds, exact bootstrap probabilities P(>1/3), and full look-elsewhere
           (LEE) analysis across the lattice mu_I grid (distribution-free simultaneous
           marginal-rank upper band & optional raw 300x2000 HDF5 cross-check).
       (c) Combined chiPT + LQCD + pQCD Gaussian-Process `mixed_model` (arXiv:2406.09273;
           INCLUDES pQCD, reclassified outside zero-pQCD): 5-decimal verification showing
           +2 sigma at 1.75 n0 is 0.33319 < 1/3 and +2 sigma at 2.00 n0 is 0.33556 > 1/3.
       (d) Complete Dec 2026 N3LO N_f = 2 pQCD + published tabulated Drischler N3LO chiEFT
           (arXiv:2004.07805 Tables I-II, n = 0.21 fm^-3 = 1.31 n0) + correlated BUQEYE GP
           truncation errors + scale-marginalized `abc` MHO posterior + Vuorinen N2LO
           virtual s-quark sea check + EXHAUSTIVE 24-case NLO 2SC pairing minimax
           enumeration (arXiv:2403.18010) across mu_H in {3.0, 4.0} GeV,
           alpha_s(2 GeV) in {0.2710, 0.2994}, X in {1, 2}, sigma in {-0.23, 0, +0.45},
           reporting every holding (17/24) and failing (7/24) case and surviving windows.
  4. Full three-flavor mu_S = 0 QCD (mu_u = mu_d = mu_s = mu_B/3; zero astrophysics):
       (a) EXHAUSTIVE 18-case CFL trace-anomaly threshold table Delta_crit^(A,0),
           Delta_crit^(A,on), and local crossing Delta_crit^(loc) across mu_H in
           {2.6, 3.0, 4.0} GeV, X in {1, 2}, sigma in {-0.23, 0, +0.45} (explicitly
           verifying thresholds up to 78.1 MeV for sigma=0 and 105.3 MeV for sigma=+0.45
           at mu_H=2.6 GeV, compared against arXiv:2504.03834's ~140 MeV upper limit
           with no 60 MeV lower bound) + sub-conformal-local / super-conformal-global check.
       (b) Updated Komoltsev-Kurkela bounds at 1.1 n_0 (Hebeler), 1.31 n_0 (Drischler),
           and 2.0 n_0 (phenomenological SNM Taylor fit) + two-sided CFL gap windows.
  5. Astrophysical neutron-star matter (beta-equilibrated 1.1 n_0 & 2.0 n_0 Hebeler CET):
       TOV M_max and Hinderer tidal deformability Lambda_1.4 for conformal EOSs
       with and without complete Dec 2026 N3LO + NLO CFL upper-envelope constraints.
"""

import math
import os
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline, interp1d
from scipy.optimize import brentq
from scipy.stats import norm

# =============================================================================
# Physical Constants (CODATA 2018 / PDG / IAU)
# =============================================================================
HBARC = 0.1973269804               # GeV * fm
FM3_TO_GEV3 = HBARC ** 3           # 1 fm^-3 in GeV^3
MEV_FM3_TO_GEV4 = 1e-3 * HBARC**3  # 1 MeV/fm^3 in GeV^4
MN_SNM = 0.93891875                # (m_p + m_n)/2 in GeV
ZETA2 = math.pi ** 2 / 6.0
LN2 = math.log(2.0)
G_C4_KM2 = 6.67430e-11 / (2.99792458e8)**4 * 1.602176634e32 * 1e6  # km^-2 / (MeV/fm^3)
MSUN_KM = 1.476625038              # G M_sun / c^2 in km

# =============================================================================
# Published Input Tables (embedded verbatim from cited papers / ancillary HDF5)
# =============================================================================
# 1. Drischler, Melendez, Furnstahl, Phillips, PRC 102, 054315 (2020) [arXiv:2004.07805]
#    Tables I & II: N3LO chiEFT E/A(n) [MeV] for SNM, n = 0.05..0.21 fm^-3
N_DRISCHLER = np.array([0.05 + 0.01 * i for i in range(17)])
EA_SNM_450_N3LO = np.array([
    -8.41, -9.22, -10.01, -10.78, -11.50, -12.20, -12.80, -13.36,
    -13.82, -14.19, -14.47, -14.66, -14.72, -14.65, -14.50, -14.23, -13.83
])
EA_SNM_500_N3LO = np.array([
    -8.37, -9.20, -9.97, -10.71, -11.40, -12.01, -12.57, -13.05,
    -13.46, -13.76, -13.97, -14.10, -14.14, -14.04, -13.88, -13.59, -13.23
])

# 2. Abbott et al. (NPLQCD), arXiv:2406.09273 ancillary dataset publish_data.h5
#    Continuum-extrapolated physical-mass N_f = 2+1 isospin lattice QCD (300 mu_I grid
#    points in [0.14, 3.14] GeV x 2000 correlated bootstraps).
#    Exact 27-point empirical quantiles of p_I / p_SB (p_SB = mu_I^4 / (32 pi^2))
#    at representative pre-specified and extremal mu_I grid points:
LAT_Q95_R15 = 0.975775   # 95% simultaneous marginal-rank quantile on mu_I in [1.50, 3.14] GeV (164 pts)
LAT_Q95_RALL = 0.984750  # 95% simultaneous marginal-rank quantile on mu_I in [0.70, 3.14] GeV (244 pts)
LAT_Q_PROBS = np.array([
    0.00, 0.01, 0.025, 0.05, 0.10, 0.16, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45,
    0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.84, 0.90, 0.95, 0.975,
    LAT_Q95_R15, LAT_Q95_RALL, 0.99, 1.00
])
# Dictionary: grid_index -> (mu_I [GeV], exact 27-point p_I/p_SB empirical quantile array)
LAT_GRID_QUANTILES = {
    186: (2.0062207358, np.array([
        0.742181, 0.815909, 0.844073, 0.871964, 0.907113, 0.940550, 0.956319,
        0.980719, 1.002696, 1.020458, 1.039117, 1.058843, 1.079220, 1.098597,
        1.117722, 1.135698, 1.157647, 1.182660, 1.209074, 1.230406, 1.272336,
        1.334722, 1.406365, 1.417274, 1.458475, 1.493871, 1.666273
    ])),
    235: (2.4978595318, np.array([
        0.584500, 0.672091, 0.718464, 0.747400, 0.783259, 0.817694, 0.839041,
        0.858779, 0.878337, 0.898555, 0.915401, 0.935199, 0.956109, 0.974971,
        0.993690, 1.012761, 1.035128, 1.059863, 1.086128, 1.106446, 1.150069,
        1.213488, 1.279848, 1.286767, 1.322412, 1.380539, 1.620342
    ])),
    285: (2.9995317726, np.array([
        0.403106, 0.577528, 0.637104, 0.674721, 0.722013, 0.759323, 0.780007,
        0.802387, 0.822586, 0.847484, 0.867833, 0.888983, 0.909147, 0.931526,
        0.954037, 0.974577, 0.996905, 1.021955, 1.052816, 1.077209, 1.122541,
        1.182672, 1.252983, 1.255987, 1.313072, 1.370468, 1.607173
    ])),
    286: (3.0095652174, np.array([
        0.399358, 0.573829, 0.633188, 0.673596, 0.720469, 0.758568, 0.779114,
        0.801504, 0.821547, 0.846976, 0.866703, 0.889099, 0.908103, 0.929833,
        0.952333, 0.974606, 0.995290, 1.022016, 1.052592, 1.077094, 1.123105,
        1.182972, 1.253494, 1.255715, 1.314174, 1.369143, 1.606790
    ])),
    290: (3.0496989967, np.array([
        0.384112, 0.564908, 0.624975, 0.666353, 0.716522, 0.754449, 0.776095,
        0.798012, 0.820054, 0.844072, 0.863951, 0.885963, 0.906894, 0.927037,
        0.950708, 0.973612, 0.994584, 1.022693, 1.052160, 1.077550, 1.124659,
        1.187875, 1.259300, 1.261536, 1.314633, 1.367134, 1.606803
    ])),
    292: (3.0697658863, np.array([
        0.376419, 0.562559, 0.619834, 0.662972, 0.711548, 0.753031, 0.774852,
        0.797341, 0.818987, 0.841544, 0.863997, 0.885684, 0.906598, 0.926834,
        0.950221, 0.972324, 0.995170, 1.022307, 1.054301, 1.078942, 1.126143,
        1.188277, 1.260916, 1.264016, 1.318874, 1.372895, 1.612975
    ])),
    296: (3.1098996656, np.array([
        0.361003, 0.548389, 0.612121, 0.651833, 0.705242, 0.748321, 0.770581,
        0.795408, 0.818892, 0.839616, 0.863381, 0.884150, 0.905325, 0.925356,
        0.950249, 0.972616, 0.995886, 1.023581, 1.056132, 1.079494, 1.128712,
        1.191411, 1.271697, 1.275620, 1.328204, 1.384630, 1.625504
    ])),
    298: (3.1299665552, np.array([
        0.353363, 0.541485, 0.605088, 0.647402, 0.703622, 0.745517, 0.768179,
        0.796021, 0.816984, 0.837829, 0.863172, 0.882785, 0.904293, 0.924972,
        0.951563, 0.973261, 0.997244, 1.024236, 1.057236, 1.080421, 1.130666,
        1.194374, 1.273976, 1.278650, 1.328820, 1.390692, 1.631927
    ])),
    299: (3.1400000000, np.array([
        0.349560, 0.537019, 0.602474, 0.646274, 0.701794, 0.743786, 0.767779,
        0.796131, 0.816609, 0.837594, 0.862909, 0.882477, 0.904659, 0.925444,
        0.950641, 0.973371, 0.997148, 1.025112, 1.057969, 1.080863, 1.131525,
        1.196823, 1.272882, 1.279983, 1.327907, 1.393790, 1.635188
    ])),
}

# Exact empirical CDF of the distribution-free simultaneous max-rank statistic
# R_b = max_{i in G} u_{i,b} (from all 2000 continuum bootstraps in publish_data.h5),
# evaluated on u = np.linspace(0.0, 1.0, 41):
LAT_R_UGRID = np.linspace(0.0, 1.0, 41)
LAT_R15_CDF = np.array([
    0.00000, 0.00400, 0.00750, 0.01350, 0.02200, 0.03450, 0.04800, 0.06500,
    0.08450, 0.10200, 0.12200, 0.13950, 0.16450, 0.18550, 0.21100, 0.23000,
    0.25100, 0.27000, 0.29350, 0.31900, 0.34300, 0.36900, 0.39600, 0.42200,
    0.44750, 0.47100, 0.49750, 0.52950, 0.56100, 0.59150, 0.62100, 0.65050,
    0.67950, 0.71150, 0.74800, 0.78250, 0.82050, 0.85850, 0.89950, 0.94850,
    1.00000
])
LAT_RALL_CDF = np.array([
    0.00000, 0.00100, 0.00200, 0.00350, 0.00750, 0.01400, 0.02000, 0.03150,
    0.04000, 0.05100, 0.06550, 0.07900, 0.09550, 0.11450, 0.13150, 0.14850,
    0.16050, 0.17750, 0.19550, 0.21800, 0.24200, 0.26800, 0.29100, 0.31650,
    0.33750, 0.36000, 0.38650, 0.41850, 0.44800, 0.47900, 0.51550, 0.55350,
    0.59250, 0.62850, 0.66950, 0.71350, 0.76300, 0.81000, 0.86150, 0.92400,
    1.00000
])

# Combined chiPT + LQCD + NNLO pQCD GP `mixed_model` from publish_data.h5 (j = 30..49):
# IMPORTANT: THIS MODEL INCLUDES pQCD (NOT ZERO-pQCD).
# Columns: (mu_I [GeV], P/P_SB mean, P/P_SB 1-sigma std)
GP_MIXED_HIGH_MU = np.array([
    [1.61054, 1.312692, 0.132191], [1.80440, 1.185089, 0.130285],
    [2.02158, 1.092982, 0.128181], [2.26490, 1.023874, 0.125211],
    [2.53752, 0.971831, 0.123165], [2.84294, 0.958537, 0.129154],
    [3.18513, 0.995767, 0.225673], [3.56850, 1.011289, 0.233945],
    [3.99802, 0.995702, 0.198039], [4.47923, 0.976050, 0.165304],
    [5.01837, 0.959737, 0.137696], [5.62240, 0.946723, 0.114536],
    [6.29913, 0.936425, 0.095163], [7.05731, 0.928352, 0.078986],
    [7.90676, 0.922097, 0.065491], [8.85844, 0.917332, 0.054242],
    [9.92468, 0.913781, 0.044870], [11.11925, 0.911226, 0.037063],
    [12.45760, 0.909478, 0.030565], [13.95704, 0.908395, 0.025160],
])

# 3. Hebeler, Lattimer, Pethick, Schwenk, ApJ 773, 11 (2013) [arXiv:1303.4662]
#    Tables 5 & 7: BPS outer crust + soft/intermediate/stiff CET EOS (P, eps in MeV/fm^3)
BPS_CRUST = [
    (6.303e-25, 4.385e-12), (6.303e-24, 4.407e-12), (6.303e-23, 4.547e-12),
    (7.551e-22, 6.472e-12), (8.737e-21, 9.150e-12), (1.061e-19, 2.516e-11),
    (3.632e-18, 1.183e-10), (1.186e-16, 6.416e-10), (6.081e-15, 5.825e-9),
    (3.100e-14, 1.463e-8),  (1.517e-13, 3.675e-8),  (7.183e-13, 9.228e-8),
    (3.286e-12, 2.319e-7),  (1.447e-11, 5.825e-7),  (6.088e-11, 1.463e-6),
    (2.441e-10, 3.676e-6),  (3.282e-10, 4.627e-6),  (8.955e-10, 9.233e-6),
    (2.392e-9,  1.842e-5),  (6.278e-9,  3.676e-5),  (1.625e-8,  7.337e-5),
    (4.166e-8,  1.464e-4),  (5.453e-8,  1.843e-4),  (1.017e-7,  2.922e-4),
    (1.890e-7,  4.631e-4),  (2.577e-7,  5.830e-4),  (3.143e-7,  7.342e-4),
    (4.281e-7,  9.245e-4),  (7.938e-7,  1.465e-3),  (1.470e-6,  2.323e-3),
    (2.722e-6,  3.683e-3),  (3.533e-6,  4.637e-3),  (4.807e-6,  5.836e-3),
    (6.540e-6,  7.353e-3),  (8.893e-6,  9.256e-3),  (1.209e-5,  1.166e-2),
    (1.562e-5,  1.468e-2),  (2.124e-5,  1.848e-2),  (2.888e-5,  2.328e-2),
    (3.713e-5,  2.931e-2),  (5.048e-5,  3.692e-2),  (6.865e-5,  4.649e-2),
    (9.330e-5,  5.852e-2),  (1.269e-4,  7.376e-2),  (1.621e-4,  9.284e-2),
    (1.805e-4,  1.029e-1),  (2.053e-4,  1.169e-1),  (2.791e-4,  1.473e-1),
    (3.630e-4,  1.855e-1),  (4.871e-4,  2.398e-1),  (4.924e-4,  2.488e-1),
    (5.212e-4,  2.917e-1),  (5.678e-4,  3.688e-1),  (6.135e-4,  4.443e-1),
    (6.759e-4,  5.427e-1),  (7.601e-4,  6.673e-1),  (8.731e-4,  8.207e-1),
    (5.799e-3,  3.762),     (1.166e-2,  7.530),     (2.085e-2,  11.30),
    (3.216e-2,  15.08),     (4.515e-2,  18.86),     (5.961e-2,  22.64),
    (7.544e-2,  26.42),     (9.260e-2,  30.21),     (1.110e-1,  34.00),
    (1.308e-1,  37.79),     (1.518e-1,  41.58),     (1.742e-1,  45.38),
    (1.980e-1,  49.18),     (2.231e-1,  52.98),     (2.497e-1,  56.78),
    (2.777e-1,  60.58),     (3.073e-1,  64.38),     (3.385e-1,  68.19),
    (3.713e-1,  72.00),     (4.054e-1,  75.81),
]
HEBELER_SOFT_1P1 = [
    (0.4470, 87.90), (0.7162, 108.2), (0.9094, 119.5), (1.154, 131.5),
    (1.464, 144.4),  (1.851, 158.0),  (2.163, 167.8),
]
HEBELER_STIFF_1P1 = [
    (0.6960, 87.99), (1.150, 108.4),  (1.473, 119.7),  (1.880, 131.9),
    (2.392, 144.8),  (3.028, 158.7),  (3.542, 168.5),
]
HEBELER_SOFT_2P0 = HEBELER_SOFT_1P1 + [
    (2.465, 183.3), (2.780, 198.8), (3.106, 214.3), (3.445, 229.8), (3.795, 245.4),
    (4.157, 261.0), (4.529, 276.6), (4.911, 292.2), (5.304, 307.9),
]
HEBELER_INTERM_2P0 = HEBELER_SOFT_1P1 + [
    (3.064, 183.3), (4.220, 198.9), (5.677, 214.6), (7.481, 230.3), (9.684, 246.3),
    (12.34, 262.3), (15.51, 278.6), (19.25, 295.0), (23.64, 311.7),
]


# =============================================================================
# Core Thermodynamic Bounds (Theorems 1 & 2)
# =============================================================================
def branch_A_bound(muL, pL, muH, nH, pH):
    """Exact Komoltsev-Kurkela Branch A minimum cs^2_lim (handles muL=0, pL=0 too)."""
    dp = pH - pL
    if dp <= 0.0:
        return np.nan
    if muL <= 0.0 and pL <= 0.0:
        epsH = muH * nH - pH
        return pH / epsH if epsH > 0.0 else np.inf

    def fA(cs2):
        g = 1.0 / cs2
        lr = g * math.log(muL / muH)
        t = math.exp(lr) if lr > -500.0 else 0.0
        return (nH / (g + 1.0)) * (muH - muL * t) - dp

    if fA(100.0) < 0.0:
        return np.inf
    if fA(1e-6) >= 0.0:
        return 0.0
    return brentq(fA, 1e-6, 100.0, xtol=1e-13)


def branch_B_bound(muL, nL, pL, muH, pH):
    """Exact Komoltsev-Kurkela Branch B minimum cs^2_lim."""
    dp = pH - pL
    if dp <= 0.0 or muH <= muL:
        return np.nan

    def fB(cs2):
        g = 1.0 / cs2
        lr = g * math.log(muH / muL)
        if lr > 500.0:
            return 1e200
        return (nL / (g + 1.0)) * (muH * math.exp(lr) - muL) - dp

    if fB(100.0) > 0.0:
        return np.inf
    if fB(1e-3) <= 0.0:
        return 0.0
    return brentq(fB, 1e-3, 100.0, xtol=1e-13)


def kk_bounds(muL, nL, pL, muH, nH, pH):
    cA = branch_A_bound(muL, pL, muH, nH, pH)
    cB = branch_B_bound(muL, nL, pL, muH, pH)
    if np.isnan(cA) or np.isnan(cB):
        return np.nan, cA, cB
    return max(cA, cB), cA, cB


def phi_gamma_bound(nL, eL, mu_min, muH, pH_upper):
    """
    Exact ground-state-agnostic Rayleigh-Ritz variational bound (Theorem 1c):
    Minimum cs^2_lim = 1/g such that
      sup_{mu1 in (eL, muH]} nL*(mu1 - eL)/(mu1^(g+1) - mu_min^(g+1)) <= pH_upper/(muH^(g+1) - mu_min^(g+1)).
    """
    if muH <= eL or pH_upper <= 0.0:
        return 0.0

    def res(cs2):
        g = 1.0 / cs2
        if mu_min <= 0.0:
            mu1_star = min(((g + 1.0) / g) * eL, muH)
            lhs = math.log(nL * (mu1_star - eL)) - (g + 1.0) * math.log(mu1_star)
            rhs = math.log(pH_upper) - (g + 1.0) * math.log(muH)
            return lhs - rhs
        r = mu_min / eL
        if r >= 1.0 - 1e-12:
            lhs = math.log(nL / (g + 1.0)) - g * math.log(mu_min)
            lrH = (g + 1.0) * math.log(mu_min / muH)
            denH = (g + 1.0) * math.log(muH) + (math.log(-math.expm1(lrH)) if lrH > -500.0 else 0.0)
            return lhs - (math.log(pH_upper) - denH)
        x_star = brentq(lambda x: x**g * (g * x - g - 1.0) + r**(g + 1.0),
                        1.0, (g + 1.0) / g + 1e-12, xtol=1e-13)
        mu1_star = min(x_star * eL, muH)
        lr1 = (g + 1.0) * math.log(mu_min / mu1_star)
        den1 = (g + 1.0) * math.log(mu1_star) + math.log(-math.expm1(lr1))
        lrH = (g + 1.0) * math.log(mu_min / muH)
        denH = (g + 1.0) * math.log(muH) + (math.log(-math.expm1(lrH)) if lrH > -500.0 else 0.0)
        return (math.log(nL * (mu1_star - eL)) - den1) - (math.log(pH_upper) - denH)

    if res(100.0) > 0.0:
        return np.inf
    if res(0.01) <= 0.0:
        return 0.0
    return brentq(res, 0.01, 100.0, xtol=1e-13)


def vec_branch_B(muL, nL, pL, muH_arr, pH_mat):
    """Vectorized exact bisection for branch_B_bound over shape (M, B) for HDF5 cross-checks."""
    dp = pH_mat - pL
    lo = np.full_like(pH_mat, 0.05)
    hi = np.full_like(pH_mat, 2.0)
    log_r = np.log(muH_arr / muL)[:, None]
    muH_col = muH_arr[:, None]
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        g = 1.0 / mid
        val = (nL / (g + 1.0)) * (muH_col * np.exp(np.minimum(g * log_r, 500.0)) - muL) - dp
        lo = np.where(val > 0.0, mid, lo)
        hi = np.where(val <= 0.0, mid, hi)
    return 0.5 * (lo + hi)


# =============================================================================
# Perturbative QCD (Complete Dec 16, 2026 N3LO + m_s + NLO CFL & 2SC)
# =============================================================================
def beta_coeffs(Nc, Nf):
    CA = float(Nc)
    CF = (Nc**2 - 1.0) / (2.0 * Nc)
    TF = 0.5
    b0 = (11.0 / 3.0 * CA - 4.0 / 3.0 * TF * Nf) / 4.0
    b1 = (34.0 / 3.0 * CA**2 - 20.0 / 3.0 * CA * TF * Nf - 4.0 * CF * TF * Nf) / 16.0
    b2 = (2857.0 / 54.0 * CA**3
          + (2.0 * CF**2 - 205.0 / 9.0 * CF * CA - 1415.0 / 27.0 * CA**2) * TF * Nf
          + (44.0 / 9.0 * CF + 158.0 / 27.0 * CA) * TF**2 * Nf**2) / 64.0
    return b0, b1, b2


def alpha_s_run(L_GeV, order=3, Nf=3, as_ref=0.2994, L_ref=2.0):
    b0, b1, b2 = beta_coeffs(3, Nf)
    if abs(L_GeV - L_ref) < 1e-14:
        return as_ref
    def rhs(t, y):
        a = y[0]
        if order == 1:
            return [-2.0 * b0 * a**2]
        elif order == 2:
            return [-2.0 * (b0 * a**2 + b1 * a**3)]
        return [-2.0 * (b0 * a**2 + b1 * a**3 + b2 * a**4)]
    sol = solve_ivp(rhs, [math.log(L_ref), math.log(L_GeV)], [as_ref / math.pi],
                    rtol=1e-12, atol=1e-14, method="DOP853")
    return sol.y[0, -1] * math.pi


def ms_run(L_GeV, ms_ref=0.0938, L_ref=2.0, Nf=3, as_ref=0.2994):
    b0, b1, b2 = beta_coeffs(3, Nf)
    g0 = 1.0
    g1 = (202.0 / 3.0 - 20.0 / 9.0 * Nf) / 16.0
    g2 = (1249.0 - (2216.0 / 27.0 + 160.0 / 3.0 * 1.2020569031595942) * Nf
          - 140.0 / 81.0 * Nf**2) / 64.0
    if abs(L_GeV - L_ref) < 1e-14:
        return ms_ref
    def rhs(t, y):
        a, lnm = y
        da = -2.0 * (b0 * a**2 + b1 * a**3 + b2 * a**4)
        dlnm = -2.0 * (g0 * a + g1 * a**2 + g2 * a**3)
        return [da, dlnm]
    sol = solve_ivp(rhs, [math.log(L_ref), math.log(L_GeV)],
                    [as_ref / math.pi, math.log(ms_ref)], rtol=1e-12, atol=1e-14, method="DOP853")
    return math.exp(sol.y[1, -1])


def pqcd_order_terms(muB, X, Nf=3, as_ref=None, loop_ord=3, source="2612.26762"):
    """Returns [d0, d1, d2, d3] where p_NQM / p_free = sum d_k at loop_ord-loop running."""
    if as_ref is None:
        as_ref = 0.2994 if Nf == 3 else 0.2710
    muq = muB / 3.0
    L = 2.0 * X * muq
    als = alpha_s_run(L, order=loop_ord, Nf=Nf, as_ref=as_ref, L_ref=2.0)
    a = als / math.pi
    Nc = 3
    dA = 8.0
    CA = 3.0
    CF = 4.0 / 3.0
    b0_t = 11.0 * Nc / (6.0 * Nf) - 1.0 / 3.0
    b1_t = 17.0 * Nc**2 / (12.0 * Nf**2) + 1.0 / (8.0 * Nc * Nf) - 13.0 * Nc / (24.0 * Nf)
    delta = -0.85638  # Vuorinen 2003
    a11 = -2.0
    a21 = -1.0
    a22 = b0_t * a11
    a23 = dA * ((1.0 / Nc) * (11.0/6.0 - math.pi**2/8.0 - 5.0/4.0*LN2 + LN2**2 - 3.0/16.0*delta)
                - 415.0 / (192.0 * Nf) - 51.0 / (64.0 * Nc**2 * Nf))
    lnX = math.log(X)
    lnNfa = math.log(Nf * a)
    d0 = 1.0
    d1 = a * a11
    d2 = Nf * a**2 * (a21 * lnNfa + a22 * lnX + a23)
    if Nf == 3 and source == "2612.26762":
        d3 = a**3 * (-198.94 - 59.40019 * lnNfa + (33.0 / 4.0) * lnNfa**2
                     - 164.55590 * lnX - (81.0 / 2.0) * lnX**2 - 27.0 * lnX * lnNfa)
    elif Nf == 3 and source == "2612.27161":
        d3 = 9.0 * a**3 * ((11.0/12.0)*lnNfa**2 - (3.0*lnX + 6.5968)*lnNfa
                           - 4.5*lnX**2 - 18.283988*lnX + 5.1342 + (2.0/3.0)*(-40.84))
    else:
        a31 = 11.0 * dA / (32.0 * Nf)
        a32 = dA * (0.023665 / Nc - 2.4396 / Nf - 0.52037 / (Nc**2 * Nf))
        a33 = 2.0 * b0_t * a21
        a34 = b0_t**2 * a11
        a35 = b0_t * a21 + 2.0 * b0_t * a23 + b1_t * a11
        c0 = 0.011*Nf - 5.58*CF**2/Nf + 15.25*CA*CF/Nf - 18.272*CA**2/Nf - 3.17*CF + 0.384*CA
        a36 = dA * (0.10091 / Nc + 1.7864 / Nf + 0.34245 / (Nc**2 * Nf) + 3.0 * c0 / (4.0 * Nc * Nf))
        d3 = (Nf**2) * a**3 * (a31 * lnNfa**2 + a32 * lnNfa + a33 * lnNfa * lnX
                               + a34 * lnX**2 + a35 * lnX + a36)
    return np.array([d0, d1, d2, d3]), als


def pqcd_pressure(muB, X, Nf=3, order="N3LO", as_ref=None, include_ms=True,
                  Delta_gap=0.0, sigma_gap=0.0, muB_ref=2.6, source="2612.26762"):
    """Full pressure p(muB) [GeV^4] for Nf=3 (+m_s + NLO CFL) or Nf=2 (+ NLO 2SC)."""
    if as_ref is None:
        as_ref = 0.2994 if Nf == 3 else 0.2710
    loop_ord = {"LO": 1, "NLO": 1, "N2LO": 2, "N3LO": 3}[order]
    k_max = {"LO": 0, "NLO": 1, "N2LO": 2, "N3LO": 3}[order]
    ds, als = pqcd_order_terms(muB, X, Nf=Nf, as_ref=as_ref, loop_ord=loop_ord, source=source)
    Pnorm = float(np.sum(ds[:k_max + 1]))
    muq = muB / 3.0
    L = 2.0 * X * muq
    pfree = 3.0 * Nf * muq**4 / (12.0 * math.pi**2)
    lnX = math.log(X)

    ms_bar = 0.0
    if include_ms and Nf == 3:
        ms = ms_run(L, ms_ref=0.0938, L_ref=2.0, Nf=3, as_ref=as_ref)
        ms_bar = ms / muq
        Pnorm += (-ms_bar**2 + (7.0 - 12.0 * math.log(ms_bar / 2.0)) / 24.0 * ms_bar**4
                  - (2.0 * als * ms_bar**2) / (3.0 * math.pi) * (5.0 + 6.0 * lnX))

    if Delta_gap > 0.0:
        D = Delta_gap * (muB / muB_ref)**sigma_gap
        D_bar = D / muq
        if Nf == 3:
            # Geissel-Gorda-Braun 2504.03834 Eqs. (10)-(11) (NLO CFL under NS neutrality)
            gamma1 = 4.0 - (4.0 / 3.0) * ms_bar**2 + 40.9 * als
            Pnorm += gamma1 * D_bar**2 - 0.25 * ms_bar**4
        else:
            # Geissel-Gorda-Braun 2403.18010 Eq. (6) (NLO 2SC in Nf=2)
            gamma1 = 2.0 + 1.09 * (4.0 * math.pi * als)
            Pnorm += gamma1 * D_bar**2

    return pfree * Pnorm


def pqcd_thermo(muB, X, **kwargs):
    """Exact thermodynamic p, nB, eps, Delta, cs^2 at fixed renormalization scale bar_Lambda."""
    p0 = pqcd_pressure(muB, X, **kwargs)
    dmu = 1e-4 * muB
    L_fixed = 2.0 * X * (muB / 3.0)
    pp = pqcd_pressure(muB + dmu, L_fixed / (2.0 * (muB + dmu) / 3.0), **kwargs)
    pm = pqcd_pressure(muB - dmu, L_fixed / (2.0 * (muB - dmu) / 3.0), **kwargs)
    nB = (pp - pm) / (2.0 * dmu)
    d2p = (pp - 2.0 * p0 + pm) / (dmu**2)
    eps = muB * nB - p0
    Delta = (1.0 / 3.0) - p0 / eps
    cs2 = nB / (muB * d2p)
    return p0, nB, eps, Delta, cs2


# =============================================================================
# Analytic Gorda et al. (2303.02175 Eqs. 16-29, 2612.27161) abc MHO Model
# =============================================================================
def abc_evidence_and_posterior(deltas, d_next_grid, eps=0.1, omega=1.0, xi=2.0, eta=0.1):
    k = len(deltas) - 1
    xa, wa = np.polynomial.legendre.leggauss(60)
    a_pos = 0.5 * (xa + 1.0)
    w_pos = 0.5 * wa
    a_grid = np.concatenate([-a_pos[::-1], a_pos])
    w_grid = np.concatenate([w_pos[::-1], w_pos])
    P0_a = 0.5 * (1.0 + omega) * (1.0 - np.abs(a_grid))**omega

    def integrate_bc(r_min, r_max, m):
        c_low = max(eta, 0.5 * (r_max - r_min), r_max / (xi + 1.0), -r_min / (xi + 1.0))
        c1 = r_min / (xi - 1.0)
        c2 = -r_max / (xi - 1.0)
        pts = sorted([c_low] + [cp for cp in (c1, c2) if cp > c_low])
        total = 0.0
        for i in range(len(pts)):
            lo = pts[i]
            hi = pts[i + 1] if i + 1 < len(pts) else np.inf
            cmid = 0.5 * (lo + hi) if np.isfinite(hi) else lo + 1.0
            A_u, B_u = (xi, 0.0) if xi * cmid < r_min + cmid else (1.0, r_min)
            A_l, B_l = (-xi, 0.0) if -xi * cmid > r_max - cmid else (-1.0, r_max)
            A, B = A_u - A_l, B_u - B_l
            if np.isfinite(hi):
                total += A * (lo**(2.0 - m) - hi**(2.0 - m)) / (m - 2.0) + B * (lo**(1.0 - m) - hi**(1.0 - m)) / (m - 1.0)
            else:
                total += A * (lo**(2.0 - m)) / (m - 2.0) + B * (lo**(1.0 - m)) / (m - 1.0)
        return max(0.0, total)

    pref_ev = (eps * eta**eps) / (2.0 * xi) * (0.5**(k + 1))
    pref_pr = (eps * eta**eps) / (2.0 * xi) * (0.5**(k + 2))
    m_ev, m_pr = k + 3.0 + eps, k + 4.0 + eps
    ev = 0.0
    post_num = np.zeros_like(d_next_grid, dtype=float)
    js = np.arange(k + 1)
    pow_ev = k * (k + 1) // 2
    pow_pr = (k + 1) * (k + 2) // 2

    for ia, a in enumerate(a_grid):
        wa_p0 = w_grid[ia] * P0_a[ia]
        abs_a = abs(a)
        rs = deltas / (a**js)
        rmin, rmax = float(np.min(rs)), float(np.max(rs))
        ev += wa_p0 * pref_ev * (abs_a**(-pow_ev)) * integrate_bc(rmin, rmax, m_ev)
        r_next = d_next_grid / (a**(k + 1))
        fac = wa_p0 * pref_pr * (abs_a**(-pow_pr))
        for j, rn in enumerate(r_next):
            post_num[j] += fac * integrate_bc(min(rmin, rn), max(rmax, rn), m_pr)

    return ev, (post_num / ev if ev > 0.0 else np.zeros_like(d_next_grid))


def pqcd_order_diffs_2612(muB, X, Nf=3, as_ref=None):
    d1, _ = pqcd_order_terms(muB, X, Nf=Nf, as_ref=as_ref, loop_ord=1)
    d2, _ = pqcd_order_terms(muB, X, Nf=Nf, as_ref=as_ref, loop_ord=2)
    d3, _ = pqcd_order_terms(muB, X, Nf=Nf, as_ref=as_ref, loop_ord=3)
    p0 = 1.0
    p1 = float(np.sum(d1[:2]))
    p2 = float(np.sum(d2[:3]))
    p3 = float(np.sum(d3[:4]))
    return np.array([p0, p1 - p0, p2 - p1, p3 - p2])


# =============================================================================
# TOV & Tidal Deformability (Hinderer 2008) + KK Upper Envelope
# =============================================================================
def make_eos(low_pts, high_eps_of_P, P_match):
    P_lo = np.array([x[0] for x in low_pts])
    e_lo = np.array([x[1] for x in low_pts])
    log_P, log_e = np.log(P_lo), np.log(e_lo)
    def eps_of_P(P):
        if P <= P_lo[0]:
            return e_lo[0]
        if P <= P_match:
            return math.exp(float(np.interp(math.log(P), log_P, log_e)))
        return high_eps_of_P(P)
    return eps_of_P


def kk_upper_envelope_eps_of_P(muL, nL, pL, muH, nH, pH, cslim=1.0 / 3.0):
    g = 1.0 / cslim
    dp = pH - pL
    c_min, _, _ = kk_bounds(muL, nL, pL, muH, nH, pH)
    if np.isnan(c_min) or c_min > cslim:
        return None, None, None, c_min

    def diff_P(mu):
        P_stiff = pL + (nL / (g + 1.0)) * (mu * (mu / muL)**g - muL)
        P_down = pH - (nH / (g + 1.0)) * (muH - mu * (mu / muH)**g)
        return P_down - P_stiff

    if diff_P(muL) >= 0.0:
        mu_c = muL
    elif diff_P(muH) <= 0.0:
        mu_c = muH
    else:
        mu_c = brentq(diff_P, muL, muH, xtol=1e-13)

    Pc_GeV4 = pL + (nL / (g + 1.0)) * (mu_c * (mu_c / muL)**g - muL)
    eL_GeV4 = muL * nL - pL
    mus_env = np.linspace(mu_c, muH, 300)
    Ps_env, es_env = [], []
    for m0 in mus_env:
        p0 = pH - (nH / (g + 1.0)) * (muH - m0 * (m0 / muH)**g)
        n0 = ((g + 1.0) * dp - nH * (muH - m0 * (m0 / muH)**g)) / (m0 - muL * (muL / m0)**g)
        Ps_env.append(p0 / MEV_FM3_TO_GEV4)
        es_env.append((m0 * n0 - p0) / MEV_FM3_TO_GEV4)
    env_interp = interp1d(np.array(Ps_env), np.array(es_env), kind="linear",
                          bounds_error=False, fill_value="extrapolate")

    def eps_env(P_MeV_fm3):
        P = P_MeV_fm3 * MEV_FM3_TO_GEV4
        if P <= Pc_GeV4:
            return (eL_GeV4 + g * (P - pL)) / MEV_FM3_TO_GEV4
        elif P <= pH:
            return float(env_interp(P_MeV_fm3))
        return (muH * nH - pH + g * (P - pH)) / MEV_FM3_TO_GEV4

    return eps_env, Pc_GeV4 / MEV_FM3_TO_GEV4, mu_c, c_min


def solve_tov_and_lambda(Pc, eps_of_P, compute_lambda=True):
    ec = float(eps_of_P(Pc))
    r0 = 1e-4
    m0 = (4.0 * math.pi / 3.0) * r0**3 * (G_C4_KM2 * ec)
    p0 = Pc - (2.0 * math.pi / 3.0) * G_C4_KM2 * (ec + Pc) * (ec + 3.0 * Pc) * r0**2

    def get_deps_dP(P):
        dP = max(1e-4 * P, 1e-10)
        ep = float(eps_of_P(P + dP))
        em = float(eps_of_P(max(P - dP, 1e-24)))
        return (ep - em) / (P + dP - max(P - dP, 1e-24))

    def rhs(r, st):
        P, m = st[0], st[1]
        if P <= 0.0:
            return [0.0] * len(st)
        eps = float(eps_of_P(P))
        e_g, p_g = G_C4_KM2 * eps, G_C4_KM2 * P
        f = 1.0 - 2.0 * m / r
        if f <= 1e-9:
            return [0.0] * len(st)
        dP_g = -(e_g + p_g) * (m + 4.0 * math.pi * r**3 * p_g) / (r**2 * f)
        dm = 4.0 * math.pi * r**2 * e_g
        if not compute_lambda:
            return [dP_g / G_C4_KM2, dm]
        y = st[2]
        F_r = (1.0 - 4.0 * math.pi * r**2 * (e_g - p_g)) / f
        dnu_dr = 2.0 * (m + 4.0 * math.pi * r**3 * p_g) / (r**2 * f)
        Q_r = (4.0 * math.pi * (5.0 * e_g + 9.0 * p_g + (e_g + p_g) * get_deps_dP(P))
               - 6.0 / r**2) / f - dnu_dr**2
        dy = -(y**2 + y * F_r + r**2 * Q_r) / r
        return [dP_g / G_C4_KM2, dm, dy]

    def surface(r, st):
        return st[0] - 1e-11
    surface.terminal = True
    surface.direction = -1

    y_init = [p0, m0, 2.0] if compute_lambda else [p0, m0]
    sol = solve_ivp(rhs, [r0, 30.0], y_init, events=surface, method="RK45",
                    rtol=1e-6, atol=1e-9, max_step=0.05)
    if sol.t_events[0].size > 0:
        R = float(sol.t_events[0][0])
        m_s = float(sol.y_events[0][0][1])
        yR = float(sol.y_events[0][0][2]) if compute_lambda else None
    else:
        R = float(sol.t[-1])
        m_s = float(sol.y[1, -1])
        yR = float(sol.y[2, -1]) if compute_lambda else None
    M = m_s / MSUN_KM
    if not compute_lambda:
        return M, R, np.nan
    C = m_s / R
    num = (8.0 / 5.0) * C**5 * (1.0 - 2.0 * C)**2 * (2.0 + 2.0 * C * (yR - 1.0) - yR)
    den = (2.0 * C * (6.0 - 3.0 * yR + 3.0 * C * (5.0 * yR - 8.0))
           + 4.0 * C**3 * (13.0 - 11.0 * yR + C * (3.0 * yR - 2.0) + 2.0 * C**2 * (1.0 + yR))
           + 3.0 * (1.0 - 2.0 * C)**2 * (2.0 - yR + 2.0 * C * (yR - 1.0)) * math.log(1.0 - 2.0 * C))
    k2 = num / den if den != 0.0 else 0.0
    return M, R, (2.0 / 3.0) * k2 / (C**5)


def compute_star_summary(eos, compute_lambda=True):
    Pcs = np.geomspace(15.0, 1400.0, 24)
    Ms = np.array([solve_tov_and_lambda(pc, eos, False)[0] for pc in Pcs])
    idx = int(np.argmax(Ms))
    Pfine = np.geomspace(Pcs[max(0, idx - 1)], Pcs[min(len(Pcs) - 1, idx + 1)], 9)
    Mfine = [solve_tov_and_lambda(pc, eos, False) for pc in Pfine]
    j = int(np.argmax([x[0] for x in Mfine]))
    Mmax, Rmax = Mfine[j][0], Mfine[j][1]
    R14, L14 = np.nan, np.nan
    if compute_lambda:
        for k in range(idx):
            if Ms[k] <= 1.4 <= Ms[k + 1]:
                pc14 = brentq(lambda pc: solve_tov_and_lambda(pc, eos, False)[0] - 1.4,
                              Pcs[k], Pcs[k + 1], xtol=1e-2)
                _, R14, L14 = solve_tov_and_lambda(pc14, eos, True)
                break
    return Mmax, Rmax, R14, L14


# =============================================================================
# VERIFICATION SUITE
# =============================================================================
def main():
    t0 = time.time()
    print("=" * 84)
    print("VERIFICATION SUITE FOR PC-002884 (REVISED SUBMISSION)")
    print("=" * 84)

    # -------------------------------------------------------------------------
    # SECTION 1: Randomized & Sharpness Verification of Theorems 1 & 2
    # -------------------------------------------------------------------------
    print("\n[1] Stress-Testing Theorems 1 & 2 on 200 Random Multi-PT EOSs + Sharpness")
    rng = np.random.default_rng(2884)
    mu_on = 0.923
    mu_grid = np.linspace(mu_on, 4.0, 4000)
    for gamma in [1.0, 2.0, 3.0, 4.0]:
        for _ in range(50):
            n_jump0 = rng.uniform(0.5e-3, 2.0e-3)
            cs2_inv = rng.uniform(gamma, gamma + 5.0, size=len(mu_grid))
            n_arr = np.zeros_like(mu_grid)
            n_arr[0] = n_jump0
            pt_indices = rng.choice(np.arange(100, len(mu_grid) - 100), size=3, replace=False)
            pt_factors = rng.uniform(1.05, 1.8, size=3)
            pt_map = dict(zip(pt_indices, pt_factors))
            for i in range(1, len(mu_grid)):
                n_arr[i] = n_arr[i - 1] * (mu_grid[i] / mu_grid[i - 1])**cs2_inv[i]
                if i in pt_map:
                    n_arr[i] *= pt_map[i]
            P_arr = np.concatenate([[0.0], np.cumsum(0.5 * (n_arr[:-1] + n_arr[1:]) * np.diff(mu_grid))])
            N_gamma = n_arr / (mu_grid**gamma)
            Phi_gamma = P_arr[1:] / (mu_grid[1:]**(gamma + 1.0) - mu_on**(gamma + 1.0))
            assert np.all(np.diff(N_gamma) >= -1e-12 * N_gamma[:-1]), "N_gamma monotonicity failed!"
            assert np.all(np.diff(Phi_gamma) >= -1e-11 * Phi_gamma[:-1]), "Phi_gamma monotonicity failed!"
            i_L = 400
            nL_t = n_arr[i_L]
            eL_true = (mu_grid[i_L] * nL_t - P_arr[i_L]) / nL_t
            eL_trial = eL_true + rng.uniform(0.0, 0.05)
            c_rr = phi_gamma_bound(nL_t, eL_trial, mu_on, mu_grid[-1], P_arr[-1])
            assert c_rr <= 1.0 / gamma + 1e-6, f"Rayleigh-Ritz bound violated: {c_rr} > {1/gamma}"
            if gamma == 3.0:
                muH_t, nH_t, pH_t = mu_grid[-1], n_arr[-1], P_arr[-1]
                assert muH_t * nH_t - 4.0 * pH_t >= (mu_on / muH_t)**4 * muH_t * nH_t - 1e-10

    for _ in range(50):
        cs2_arr = 0.25 + 0.55 * np.exp(-0.5 * ((mu_grid - rng.uniform(1.2, 2.5)) / rng.uniform(0.15, 0.5))**2)
        cs2_arr = np.clip(cs2_arr, 0.05, 0.95)
        n_arr = np.zeros_like(mu_grid)
        n_arr[0] = rng.uniform(0.8e-3, 2.5e-3)
        for i in range(1, len(mu_grid)):
            n_arr[i] = n_arr[i - 1] * (mu_grid[i] / mu_grid[i - 1])**(1.0 / cs2_arr[i])
            if i in (600, 2000):
                n_arr[i] *= rng.uniform(1.0, 1.4)
        P_arr = np.concatenate([[0.0], np.cumsum(0.5 * (n_arr[:-1] + n_arr[1:]) * np.diff(mu_grid))])
        integrand = np.maximum(0.0, 3.0 - 1.0 / cs2_arr)
        I_exact = float(np.trapezoid(integrand / mu_grid, mu_grid))
        muH_t, nH_t, pH_t = mu_grid[-1], n_arr[-1], P_arr[-1]
        I_A = max(0.0, math.log(4.0 * pH_t / (muH_t * nH_t * (1.0 - (mu_on / muH_t)**4))))
        muL_t, nL_t, pL_t = mu_grid[300], n_arr[300], P_arr[300]
        I_B1 = max(0.0, math.log((nL_t / muL_t**3) / (nH_t / muH_t**3)))
        I_B2 = max(0.0, math.log(((nL_t / (4.0 * muL_t**3)) * (muH_t**4 - muL_t**4)) / (pH_t - pL_t)))
        assert I_exact + 2e-3 >= max(I_A, I_B1, I_B2), f"Integrated violation failed: {I_exact} < {max(I_A, I_B1, I_B2)}"

    n_sharp = 1.5e-3 * (mu_grid / mu_on)**3
    P_sharp = (1.5e-3 / (4.0 * mu_on**3)) * (mu_grid**4 - mu_on**4)
    Phi_sharp = P_sharp[1:] / (mu_grid[1:]**4 - mu_on**4)
    assert np.max(np.abs(Phi_sharp - Phi_sharp[0])) < 1e-15
    assert abs(phi_gamma_bound(1.5e-3, mu_on, mu_on, mu_grid[-1], P_sharp[-1]) - 1.0 / 3.0) < 1e-10
    print("  PASS: All 200 multi-PT EOS monotonicity/Rayleigh-Ritz tests, 50 integrated-violation")
    print("        tests (Branch A & B), and exact sharpness identity verified.")

    # -------------------------------------------------------------------------
    # SECTION 2: Verification of Complete Dec 16, 2026 N3LO pQCD & `abc` MHO Model
    # -------------------------------------------------------------------------
    print("\n[2] Complete Dec 16, 2026 4-Loop N3LO pQCD (2612.26762 & 2612.27161) & abc MHO")
    CA, CF = 3.0, 4.0 / 3.0
    p00h_3 = (3*CA**2*(-18.262159116331128578) + 3*CA*CF*(15.202644555174946069)
              + 3*CF**2*(-5.5428296865966600150) + 9*CA*(-4.5097441154776067583)
              + 9*CF*(6.1540694284057909966) + 27*(0.22772676004252931134))
    c0_exact = (p00h_3 / 9.0 + 11.0 * LN2**2 + (67.0 / 3.0) * LN2
                - (137.0 / 12.0) * ZETA2 * LN2 + 35.0 / 6.0 - (175.0 / 24.0) * ZETA2)
    assert abs(p00h_3 - (-381.97395526323424)) < 1e-12
    assert abs(c0_exact - (-40.85432907480570)) < 1e-12
    c0_nf2 = 0.011*2 - 5.58*CF**2/2 + 15.25*CA*CF/2 - 18.272*CA**2/2 - 3.17*CF + 0.384*CA
    print(f"  2612.26762 exact 4-loop hard coeff (Nc=Nf=3): p00h = {p00h_3:.10f}, c0 = {c0_exact:.10f}")
    print(f"  2612.27161 Eq. (4) (Nc=3, Nf=2):              c0 = {c0_nf2:.4f} +/- 0.1640")
    for muB in [2.6, 3.0, 4.0]:
        pfree = 3.0 * (muB / 3.0)**4 / (4.0 * math.pi**2)
        p_26762 = pqcd_pressure(muB, 1.0, Nf=3, order="N3LO", include_ms=False, source="2612.26762") / pfree
        p_27161 = pqcd_pressure(muB, 1.0, Nf=3, order="N3LO", include_ms=False, source="2612.27161") / pfree
        p_n2 = pqcd_pressure(muB, 1.0, Nf=3, order="N2LO", include_ms=False) / pfree
        assert abs(p_26762 - p_27161) < 2e-4
        print(f"  Nf=3 massless X=1 muB={muB:.1f} GeV: N2LO={p_n2:.5f} -> N3LO(26762)={p_26762:.5f}, N3LO(27161)={p_27161:.5f}")

    X_grid = np.geomspace(0.5, 2.0, 25)
    logX_grid = np.log(X_grid)
    p_grid = np.linspace(0.25, 1.05, 161)
    for muB in [3.0, 5.0]:
        evs, posts = [], []
        for X in X_grid:
            ds = pqcd_order_diffs_2612(muB, X, Nf=3, as_ref=0.2994)
            ev, post = abc_evidence_and_posterior(ds, p_grid - float(np.sum(ds)))
            evs.append(ev)
            posts.append(post)
        w = np.array(evs) / np.trapezoid(evs, logX_grid)
        post_sm = np.trapezoid(np.array(posts) * w[:, None], logX_grid, axis=0)
        post_sm /= np.trapezoid(post_sm, p_grid)
        cdf = np.concatenate([[0.0], np.cumsum(0.5 * (post_sm[:-1] + post_sm[1:]) * np.diff(p_grid))])
        q025, q16, q50, q84, q975 = np.interp([0.025, 0.16, 0.50, 0.84, 0.975], cdf, p_grid)
        print(f"  abc MHO Nf=3 N3LO muB={muB:.1f} GeV: med={q50:.4f}, 68%=[{q16:.4f},{q84:.4f}], 95%=[{q025:.4f},{q975:.4f}]")
        if muB == 5.0:
            assert 0.71 < q16 < 0.73 and 0.78 < q84 < 0.80

    # -------------------------------------------------------------------------
    # SECTION 3: Zero-Strangeness N_c = 3 QCD (n_s = 0; ZERO Astrophysics)
    # -------------------------------------------------------------------------
    print("\n[3] Zero-Strangeness N_c = 3 QCD (n_s = 0, mu_u = mu_d = mu_B/3, mu_s = 0)")

    # 3a. Exact Asymptotic Freedom (mu_H -> inf), CONDITIONAL on phenomenological SNM fits
    lim_N3 = 2.0 / (81.0 * math.pi**2)
    lim_Phi3 = 2.0 / (324.0 * math.pi**2)
    print(f"  [3a] Exact asymptotic-freedom ceiling (conditional on phenomenological SNM fits):")
    print(f"       n_B/mu_B^3 <= {lim_N3:.6e}, P_B/mu_B^4 <= {lim_Phi3:.6e}")

    def hebeler_snm(n_fm):
        nb = n_fm / 0.16
        T0, al, et, gm = 36.84, 5.87, 3.81, 4.0 / 3.0
        e_MeV = T0 * (0.6 * nb**(2.0 / 3.0) - 0.5 * al * nb + 0.5 * et * nb**gm)
        p_MeV = 0.16 * T0 * (0.4 * nb**(5.0 / 3.0) - 0.5 * al * nb**2 + 0.5 * gm * et * nb**(gm + 1.0))
        eL = MN_SNM + e_MeV * 1e-3
        muL = eL + (p_MeV / n_fm) * 1e-3
        return n_fm * FM3_TO_GEV3, eL, muL, p_MeV * MEV_FM3_TO_GEV4

    af_cases = [("Hebeler 1303.4662 fit (K=236)", hebeler_snm, MN_SNM - 0.016)]
    for K0, Q0 in [(220, -400), (240, -400), (240, -300), (240, -200), (240, 0), (260, -300)]:
        def _t(n_fm, K0=K0, Q0=Q0):
            x = (n_fm - 0.16) / 0.16
            e_MeV = -15.86 + (K0 / 18.0) * x**2 + (Q0 / 162.0) * x**3
            p_MeV = n_fm**2 * ((K0 / 9.0) * x + (Q0 / 54.0) * x**2) / 0.16
            eL = MN_SNM + e_MeV * 1e-3
            return n_fm * FM3_TO_GEV3, eL, eL + (p_MeV / n_fm) * 1e-3, p_MeV * MEV_FM3_TO_GEV4
        af_cases.append((f"SNM Taylor K0={K0} Q0={Q0:+d}", _t, MN_SNM - 0.01586))

    ns_scan = np.linspace(0.17, 0.50, 331)
    for label, fn, mu_on_s in af_cases:
        n3s = np.array([fn(n)[0] / fn(n)[2]**3 for n in ns_scan])
        phis = []
        for n in ns_scan:
            nL, eL, _, _ = fn(n)
            r = mu_on_s / eL
            if r >= 1.0 - 1e-12:
                phis.append(nL / (4.0 * mu_on_s**3))
            else:
                xs = brentq(lambda x: x**3 * (3.0 * x - 4.0) + r**4, 1.0, 4.0 / 3.0 + 1e-12)
                m1 = xs * eL
                phis.append(nL * (m1 - eL) / (m1**4 - mu_on_s**4))
        phis = np.array(phis)
        i_a = int(np.where(n3s > lim_N3)[0][0])
        i_r = int(np.where(phis > lim_Phi3)[0][0])
        n_anc = brentq(lambda n: fn(n)[0] / fn(n)[2]**3 - lim_N3, ns_scan[i_a - 1], ns_scan[i_a])
        n_rr = ns_scan[i_r]
        nL2, _, muL2, _ = fn(0.32)
        rat2 = (nL2 / muL2**3) / lim_N3
        assert rat2 > 1.0 and 1.70 < n_anc / 0.16 < 2.00
        print(f"    {label:30s}: n_crit(anchor)={n_anc/0.16:.2f} n0, n_crit(RR)={n_rr/0.16:.2f} n0, "
              f"@2n0 ratio={rat2:.4f}, I_int>={math.log(rat2):.4f}")

    # 3b. Pure Continuum Physical-Mass N_f = 2+1 Lattice QCD (2406.09273, NO pQCD) + Exact Cohen
    #     Includes full multi-point and Look-Elsewhere Effect (LEE) analysis!
    print("\n  [3b] Pure Continuum N_f = 2+1 Lattice QCD (2406.09273, NO pQCD) + Cohen + LEE Analysis")
    cs500 = CubicSpline(N_DRISCHLER, EA_SNM_500_N3LO)

    lat_anchors = [
        ("Emp Sat n0=0.164 (1.00 n0)", 0.164 * FM3_TO_GEV3, MN_SNM - 0.01586, MN_SNM - 0.01586, 0.0, MN_SNM - 0.01586),
        ("Drischler L=500 n=0.19 (1.19 n0)", 0.19 * FM3_TO_GEV3, MN_SNM + EA_SNM_500_N3LO[14] * 1e-3,
         MN_SNM + (EA_SNM_500_N3LO[14] + 0.19 * float(cs500.derivative(1)(0.19))) * 1e-3,
         (0.19**2 * float(cs500.derivative(1)(0.19))) * MEV_FM3_TO_GEV4, MN_SNM - 0.01414),
        ("Drischler L=500 n=0.21 (1.31 n0)", 0.21 * FM3_TO_GEV3, MN_SNM + EA_SNM_500_N3LO[16] * 1e-3,
         MN_SNM + (EA_SNM_500_N3LO[16] + 0.21 * float(cs500.derivative(1)(0.21))) * 1e-3,
         (0.21**2 * float(cs500.derivative(1)(0.21))) * MEV_FM3_TO_GEV4, MN_SNM - 0.01414),
        ("SNM Taylor K0=240 Q0=0 (1.75 n0)", 0.28 * FM3_TO_GEV3, MN_SNM + (-15.86 + (240.0/18.0)*0.75**2)*1e-3,
         MN_SNM + (-15.86 + (240.0/18.0)*0.75**2 + (240.0/9.0)*0.75*1.75)*1e-3,
         (0.28**2 * (240.0/9.0) * 0.75 / 0.16) * MEV_FM3_TO_GEV4, MN_SNM - 0.01586),
        ("SNM Taylor K0=240 Q0=0 (2.00 n0)", 0.32 * FM3_TO_GEV3, MN_SNM + (-15.86 + (240.0/18.0)*1.0**2)*1e-3,
         MN_SNM + (-15.86 + (240.0/18.0)*1.0**2 + (240.0/9.0)*1.0*2.0)*1e-3,
         (0.32**2 * (240.0/9.0) * 1.0 / 0.16) * MEV_FM3_TO_GEV4, MN_SNM - 0.01586),
    ]

    i_q50 = int(np.argmin(np.abs(LAT_Q_PROBS - 0.50)))
    i_q84 = int(np.argmin(np.abs(LAT_Q_PROBS - 0.84)))
    i_q95 = int(np.argmin(np.abs(LAT_Q_PROBS - 0.95)))
    i_r15 = int(np.argmin(np.abs(LAT_Q_PROBS - LAT_Q95_R15)))
    i_rall = int(np.argmin(np.abs(LAT_Q_PROBS - LAT_Q95_RALL)))

    def eval_lat_at_idx(idx, nL, eL, muL, pL, mu_on_a):
        muI_val, q_arr = LAT_GRID_QUANTILES[idx]
        muB_val = 1.5 * muI_val
        pSB = muI_val**4 / (32.0 * math.pi**2)
        cB_med = branch_B_bound(muL, nL, pL, muB_val, q_arr[i_q50] * pSB)
        cB_05 = branch_B_bound(muL, nL, pL, muB_val, q_arr[i_q95] * pSB)
        cB_16 = branch_B_bound(muL, nL, pL, muB_val, q_arr[i_q84] * pSB)
        cP_med = phi_gamma_bound(nL, eL, mu_on_a, muB_val, q_arr[i_q50] * pSB)
        cP_05 = phi_gamma_bound(nL, eL, mu_on_a, muB_val, q_arr[i_q95] * pSB)
        p_crit_B = pL + (nL / 4.0) * (muB_val * (muB_val / muL)**3 - muL)
        prob_B = float(np.interp(p_crit_B / pSB, q_arr, LAT_Q_PROBS))
        r_on = mu_on_a / eL
        if r_on >= 1.0 - 1e-12:
            p_crit_P = (nL / (4.0 * mu_on_a**3)) * (muB_val**4 - mu_on_a**4)
        else:
            xs = brentq(lambda x: x**3 * (3.0 * x - 4.0) + r_on**4, 1.0, 4.0 / 3.0 + 1e-12)
            m1 = xs * eL
            p_crit_P = nL * (m1 - eL) * (muB_val**4 - mu_on_a**4) / (m1**4 - mu_on_a**4)
        prob_P = float(np.interp(p_crit_P / pSB, q_arr, LAT_Q_PROBS))
        cB_sim15 = branch_B_bound(muL, nL, pL, muB_val, q_arr[i_r15] * pSB)
        cB_simall = branch_B_bound(muL, nL, pL, muB_val, q_arr[i_rall] * pSB)
        return cB_med, cB_05, cB_16, prob_B, cP_med, cP_05, prob_P, cB_sim15, cB_simall

    print(f"    Simultaneous rank-band 95% marginal quantiles: q95(R_[1.5,3.14])={LAT_Q95_R15:.6f} "
          f"(N_eff={0.05/(1-LAT_Q95_R15):.2f}), q95(R_[0.7,3.14])={LAT_Q95_RALL:.6f} "
          f"(N_eff={0.05/(1-LAT_Q95_RALL):.2f})")

    for label, nL, eL, muL, pL, mu_on_a in lat_anchors:
        res_298 = eval_lat_at_idx(298, nL, eL, muL, pL, mu_on_a)  # post-selected 3.13 GeV
        res_299 = eval_lat_at_idx(299, nL, eL, muL, pL, mu_on_a)  # a-priori endpoint 3.14 GeV
        res_285 = eval_lat_at_idx(285, nL, eL, muL, pL, mu_on_a)  # a-priori round 3.00 GeV
        res_235 = eval_lat_at_idx(235, nL, eL, muL, pL, mu_on_a)  # a-priori round 2.50 GeV
        # Best pointwise prob and best 95% simultaneous rank lower bound across embedded grid:
        all_evals = {idx: eval_lat_at_idx(idx, nL, eL, muL, pL, mu_on_a) for idx in LAT_GRID_QUANTILES}
        max_u = max(v[3] for v in all_evals.values())
        p_sim15 = float(np.interp(max_u, LAT_R_UGRID, LAT_R15_CDF))
        p_simall = float(np.interp(max_u, LAT_R_UGRID, LAT_RALL_CDF))
        c_sim15_95 = max(v[7] for v in all_evals.values())
        c_simall_95 = max(v[8] for v in all_evals.values())

        print(f"    {label:33s}")
        print(f"      Pointwise @3.14 (a-priori end): KK med={res_299[0]:.5f} [5%={res_299[1]:.5f},16%={res_299[2]:.5f}] "
              f"P(>1/3)={res_299[3]:.4f} | Phi={res_299[4]:.5f} (5%={res_299[5]:.5f}, P={res_299[6]:.4f})")
        print(f"      Pointwise @3.13 (post-select) : KK med={res_298[0]:.5f} [5%={res_298[1]:.5f},16%={res_298[2]:.5f}] "
              f"P(>1/3)={res_298[3]:.4f} | @3.00 P={res_285[3]:.4f}, @2.50 P={res_235[3]:.4f}")
        print(f"      LEE Simultaneous Rank Band    : [1.50,3.14] P_sim={p_sim15:.4f} (95%L={c_sim15_95:.5f}) "
              f"| [0.70,3.14] P_sim={p_simall:.4f} (95%L={c_simall_95:.5f})")

        if "1.00 n0" in label:
            assert res_299[0] > 0.305 and res_299[1] > 0.288 and c_sim15_95 > 0.285
        if "1.75 n0" in label:
            assert res_298[0] > 1.0 / 3.0 and res_298[1] < 1.0 / 3.0
            assert 0.59 < res_298[3] < 0.62 and 0.44 < p_sim15 < 0.47 and c_sim15_95 < 1.0 / 3.0
        if "2.00 n0" in label:
            assert res_298[0] > 1.0 / 3.0 and res_298[1] < 1.0 / 3.0
            assert 0.71 < res_298[3] < 0.74 and 0.58 < p_sim15 < 0.61 and c_sim15_95 < 1.0 / 3.0

    # Optional exact cross-check against raw 300x2000 publish_data.h5 if provided locally
    _h5_cands = [
        os.environ.get("PC2884_PUBLISH_H5", ""),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "publish_data.h5"),
    ]
    raw_h5 = next((p for p in _h5_cands if p and os.path.exists(p)), "")
    if raw_h5:
        with open(raw_h5, "rb") as f:
            raw = f.read()
        mu_I_h5 = np.frombuffer(raw, dtype="<f8", count=300, offset=14404096)
        p_h5 = np.frombuffer(raw, dtype="<f8", count=300 * 2000, offset=9604096).reshape(300, 2000)
        p_SB_h5 = mu_I_h5**4 / (32.0 * math.pi**2)
        for idx, (muI_e, q_e) in LAT_GRID_QUANTILES.items():
            assert abs(mu_I_h5[idx] - muI_e) < 1e-9
            qs_h5 = np.percentile(p_h5[idx] / p_SB_h5[idx], 100.0 * LAT_Q_PROBS)
            assert np.max(np.abs(qs_h5 - q_e)) < 2e-6
        # Cross-check exact 300x2000 simultaneous rank band and union P_any on 1.75 & 2.00 n0:
        idx_15 = np.where(mu_I_h5 >= 1.5)[0]
        N_b = p_h5.shape[1]
        u_15 = np.zeros((len(idx_15), N_b))
        for k, i in enumerate(idx_15):
            o = np.argsort(p_h5[i])
            r = np.empty(N_b)
            r[o] = (np.arange(N_b) + 0.5) / N_b
            u_15[k] = r
        R_15_h5 = np.max(u_15, axis=0)
        assert abs(float(np.percentile(R_15_h5, 95)) - LAT_Q95_R15) < 1e-5
        for label, nL, eL, muL, pL, mu_on_a in lat_anchors[3:]:
            mH15 = 1.5 * mu_I_h5[idx_15]
            pc15 = pL + (nL / 4.0) * (mH15 * (mH15 / muL)**3 - muL)
            p_any = float(np.mean(np.any(p_h5[idx_15] < pc15[:, None], axis=0)))
            u_crit = np.mean(p_h5[idx_15] < pc15[:, None], axis=1)
            p_sim_exact = float(np.mean(R_15_h5 < np.max(u_crit)))
            cs_mat = vec_branch_B(muL, nL, pL, mH15, p_h5[idx_15])
            cs_max = np.max(cs_mat, axis=0)
            cs_min_hi = np.min(cs_mat[mu_I_h5[idx_15] >= 2.5], axis=0)
            print(f"      [HDF5 300x2000 exact] {label}: P_any={p_any:.4f} (med max={np.median(cs_max):.5f}), "
                  f"P_all[>=2.5]={np.mean(cs_min_hi>1/3):.4f} (med min={np.median(cs_min_hi):.5f}), "
                  f"P_sim_rank={p_sim_exact:.4f}")
        print("    (Raw 300x2000 publish_data.h5 cross-check: EXACT match to embedded tables.)")

    # 3c. Combined chiPT + LQCD + NNLO pQCD GP `mixed_model` (INCLUDES pQCD, NOT zero-pQCD!)
    print("\n  [3c] Combined chiPT + LQCD + pQCD GP `mixed_model` (2406.09273; INCLUDES pQCD!)")
    for label, nL, eL, muL, pL, _ in lat_anchors:
        best_gp_med, best_gp_2s = 0.0, 0.0
        mu_med, mu_2s = 0.0, 0.0
        for mu_I_g, r_m, r_s in GP_MIXED_HIGH_MU:
            mH_g = 1.5 * mu_I_g
            psb_g = mu_I_g**4 / (32.0 * math.pi**2)
            cm = branch_B_bound(muL, nL, pL, mH_g, r_m * psb_g)
            c2 = branch_B_bound(muL, nL, pL, mH_g, (r_m + 2.0 * r_s) * psb_g)
            if cm > best_gp_med:
                best_gp_med, mu_med = cm, mu_I_g
            if c2 > best_gp_2s:
                best_gp_2s, mu_2s = c2, mu_I_g
        # Exact pointwise z-score at mu_I = 13.95704 GeV (highest GP point, dominated by pQCD)
        mu_top, r_m_top, r_s_top = GP_MIXED_HIGH_MU[-1]
        mH_top = 1.5 * mu_top
        p_crit_top = pL + (nL / 4.0) * (mH_top * (mH_top / muL)**3 - muL)
        z_top = (p_crit_top / (mu_top**4 / (32.0 * math.pi**2)) - r_m_top) / r_s_top
        status_2s = "EXCEEDS 1/3" if best_gp_2s > 1.0 / 3.0 else "BELOW 1/3"
        print(f"    {label:33s}: med={best_gp_med:.5f} (@muI={mu_med:5.2f}), "
              f"+2sigma={best_gp_2s:.5f} (@muI={mu_2s:5.2f}, {status_2s}), "
              f"z(@13.96)={z_top:+.3f} (P_pw={norm.cdf(z_top):.4f})")
        if "1.75 n0" in label:
            # Reviewer Request 1(a): explicitly verify 0.33319 < 1/3!
            assert best_gp_2s < 1.0 / 3.0 and abs(best_gp_2s - 0.33319) < 1e-5
        if "2.00 n0" in label:
            assert best_gp_2s > 1.0 / 3.0 and abs(best_gp_2s - 0.33556) < 1e-5

    # 3d. Complete Dec 2026 N3LO N_f = 2 pQCD + Published Tabulated Drischler N3LO chiEFT (1.31 n0)
    print("\n  [3d] Complete Dec 2026 N3LO N_f = 2 pQCD + Published Tabulated Drischler N3LO chiEFT (1.31 n0)")
    n_fm = 0.21
    nL_dr = n_fm * FM3_TO_GEV3
    p_MeV_500 = n_fm**2 * float(cs500.derivative(1)(n_fm))
    eL_500 = MN_SNM + EA_SNM_500_N3LO[-1] * 1e-3
    muL_500 = eL_500 + (p_MeV_500 / n_fm) * 1e-3
    pL_500 = p_MeV_500 * MEV_FM3_TO_GEV4
    mu_on_500 = MN_SNM - 0.01414

    for muH in [3.0, 4.0]:
        for X in [1.0, 2.0]:
            pH3, nH3, _, _, _ = pqcd_thermo(muH, X, Nf=2, order="N3LO", as_ref=0.2710, include_ms=False)
            pH2, nH2, _, _, _ = pqcd_thermo(muH, X, Nf=2, order="N2LO", as_ref=0.2710, include_ms=False)
            c3, _, _ = kk_bounds(muL_500, nL_dr, pL_500, muH, nH3, pH3)
            c2, _, _ = kk_bounds(muL_500, nL_dr, pL_500, muH, nH2, pH2)
            cPhi3 = phi_gamma_bound(nL_dr, eL_500, mu_on_500, muH, pH3)
            I_B = max(0.0, math.log(((nL_dr / (4.0 * muL_500**3)) * (muH**4 - muL_500**4)) / (pH3 - pL_500)))
            assert c3 > 1.0 / 3.0
            if muH == 3.0:
                assert cPhi3 > 1.0 / 3.0
            print(f"    Unpaired Nf=2 (FLAG) muH={muH:.1f} X={X:.0f}: N3LO KK={c3:.4f} (N2LO={c2:.4f}), "
                  f"Phi={cPhi3:.4f}, I_int>={I_B:.4f}")

        evs, posts = [], []
        for X in X_grid:
            ds = pqcd_order_diffs_2612(muH, X, Nf=2, as_ref=0.2710)
            ev, post = abc_evidence_and_posterior(ds, p_grid - float(np.sum(ds)))
            evs.append(ev)
            posts.append(post)
        w = np.array(evs) / np.trapezoid(evs, logX_grid)
        post_sm = np.trapezoid(np.array(posts) * w[:, None], logX_grid, axis=0)
        post_sm /= np.trapezoid(post_sm, p_grid)
        cdf = np.concatenate([[0.0], np.cumsum(0.5 * (post_sm[:-1] + post_sm[1:]) * np.diff(p_grid))])
        q16, q50, q84 = np.interp([0.16, 0.50, 0.84], cdf, p_grid)
        pfree2 = 2.0 * 3.0 * (muH / 3.0)**4 / (12.0 * math.pi**2)
        p_crit_B = pL_500 + (nL_dr / 4.0) * (muH * (muH / muL_500)**3 - muL_500)
        r_on = mu_on_500 / eL_500
        xs = brentq(lambda x: x**3 * (3.0 * x - 4.0) + r_on**4, 1.0, 4.0 / 3.0 + 1e-12)
        m1 = xs * eL_500
        p_crit_Phi = nL_dr * (m1 - eL_500) * (muH**4 - mu_on_500**4) / (m1**4 - mu_on_500**4)
        prob_KK = float(np.interp(p_crit_B / pfree2, p_grid, cdf))
        prob_Phi = float(np.interp(p_crit_Phi / pfree2, p_grid, cdf))
        c_med = branch_B_bound(muL_500, nL_dr, pL_500, muH, q50 * pfree2)
        c_lo = branch_B_bound(muL_500, nL_dr, pL_500, muH, q84 * pfree2)
        c_hi = branch_B_bound(muL_500, nL_dr, pL_500, muH, q16 * pfree2)
        assert c_lo > 1.0 / 3.0 and prob_KK > 0.88
        print(f"    abc MHO Nf=2 N3LO muH={muH:.1f}: cs2_B={c_med:.4f} (68%=[{c_lo:.4f},{c_hi:.4f}]), "
              f"P_KK(>1/3)={prob_KK:.4f}, P_Phi(>1/3)={prob_Phi:.4f}")

    # Correlated BUQEYE GP truncation uncertainty on Drischler N3LO SNM (2004.07805 Eq. 10)
    kf_snm = (6.0 * np.pi**2 * N_DRISCHLER / 4.0)**(1.0 / 3.0)
    kf0_snm = (6.0 * np.pi**2 * 0.16 / 4.0)**(1.0 / 3.0)
    yref = 16.0 * (kf_snm / kf0_snm)**2
    Q_ch = (kf_snm * HBARC) / 0.600
    cbar_snm, ell_snm = 2.9, 0.48
    N_pts = len(kf_snm)
    K_cov = np.array([[(cbar_snm**2) * yref[i] * yref[j] * ((Q_ch[i]*Q_ch[j])**5 / (1.0 - Q_ch[i]*Q_ch[j]))
                       * math.exp(-0.5 * ((kf_snm[i] - kf_snm[j]) / ell_snm)**2)
                       for j in range(N_pts)] for i in range(N_pts)])
    L_chol = np.linalg.cholesky(K_cov + 1e-6 * np.eye(N_pts))
    rng_gp = np.random.default_rng(2026)
    draws = EA_SNM_500_N3LO[None, :] + rng_gp.standard_normal((2000, N_pts)) @ L_chol.T
    muLs_gp, pLs_gp = [], []
    for s in range(2000):
        cs_s = CubicSpline(N_DRISCHLER, draws[s])
        pm = n_fm**2 * float(cs_s.derivative(1)(n_fm))
        muLs_gp.append(MN_SNM + (draws[s, -1] + pm / n_fm) * 1e-3)
        pLs_gp.append(max(pm, 0.0) * MEV_FM3_TO_GEV4)
    pH_3_X2 = pqcd_pressure(3.0, 2.0, Nf=2, order="N3LO", as_ref=0.2710, include_ms=False)
    cBs_gp = np.array([branch_B_bound(mL, nL_dr, pL, 3.0, pH_3_X2) for mL, pL in zip(muLs_gp, pLs_gp)])
    p_gp_gt = float(np.mean(cBs_gp > 1.0 / 3.0))
    assert p_gp_gt > 0.999
    print(f"    BUQEYE GP chiEFT UQ (2000 draws, muH=3.0 X=2): cs2_B={np.median(cBs_gp):.4f} "
          f"[5%={np.percentile(cBs_gp, 5):.4f}], P(>1/3)={p_gp_gt:.4f}")

    # Vuorinen (2003) hep-ph/0305183 Eq. (5.14) N2LO virtual s-quark sea shift check
    for muB in [3.0, 4.0]:
        for X in [1.0, 2.0]:
            ds2_f, _ = pqcd_order_terms(muB, X, Nf=2, as_ref=0.2710, loop_ord=2)
            p_flag = float(np.sum(ds2_f[:3]))
            als3 = alpha_s_run(2.0 * X * (muB / 3.0), order=2, Nf=3, as_ref=0.2994, L_ref=2.0)
            a3 = als3 / math.pi
            a23_nf2 = 8.0 * ((1.0/3.0)*(11.0/6.0 - math.pi**2/8.0 - 5.0/4.0*LN2 + LN2**2 - 3.0/16.0*(-0.85638))
                             - 415.0/384.0 - 51.0/1152.0)
            b0_nf2 = 11.0 * 3.0 / 12.0 - 1.0 / 3.0
            p_2p1 = (1.0 - 2.0*a3 + 2.0*a3**2 * (-math.log(2.0*a3) - 2.0*b0_nf2*math.log(X) + a23_nf2)
                     + (2.0 / 3.0) * a3**2 * (math.log(X) + 11.0 / 6.0))
            assert p_2p1 < p_flag
            if muB == 3.0:
                print(f"    Vuorinen N2LO sea check (muB=3.0, X={X:.0f}): FLAG Nf=2={p_flag:.5f} > Nf=2+1(mu_s=0)={p_2p1:.5f}")

    # EXHAUSTIVE 24-CASE NLO 2SC PAIRING MINIMAX ENUMERATION (Reviewer Request 1b)
    print("\n  [3e] EXHAUSTIVE 24-Case NLO 2SC Minimax Enumeration (arXiv:2403.18010, Drischler 1.31 n0)")
    print(f"    {'muH':>4s} {'as':>6s} {'X':>3s} {'sig':>6s} | {'D=0':>7s} | {'grid5MeV':>8s} {'@D':>4s} | "
          f"{'exact_min':>9s} {'@D*[MeV]':>8s} | {'Window [D_B, D_A] MeV':>21s} | Status")
    Ds_2sc = np.linspace(0.0, 0.35, 71)
    n_2sc_hold, n_2sc_fail = 0, 0
    for muH in [3.0, 4.0]:
        for as_val in [0.2710, 0.2994]:
            for X in [1.0, 2.0]:
                for sig in [-0.23, 0.0, 0.45]:
                    p0, n0, _, _, _ = pqcd_thermo(muH, X, Nf=2, order="N3LO", as_ref=as_val, include_ms=False)
                    c0, _, _ = kk_bounds(muL_500, nL_dr, pL_500, muH, n0, p0)

                    best_g, best_Dg = 1e9, 0.0
                    for D in Ds_2sc:
                        pH, nH, _, _, _ = pqcd_thermo(muH, X, Nf=2, order="N3LO", as_ref=as_val,
                                                      include_ms=False, Delta_gap=D, sigma_gap=sig, muB_ref=muH)
                        c, _, _ = kk_bounds(muL_500, nL_dr, pL_500, muH, nH, pH)
                        if c < best_g:
                            best_g, best_Dg = c, D

                    def diff_AB(D):
                        pH, nH, _, _, _ = pqcd_thermo(muH, X, Nf=2, order="N3LO", as_ref=as_val,
                                                      include_ms=False, Delta_gap=D, sigma_gap=sig, muB_ref=muH)
                        _, cA, cB = kk_bounds(muL_500, nL_dr, pL_500, muH, nH, pH)
                        return cA - cB

                    if diff_AB(0.0) >= 0.0:
                        D_star, c_exact = 0.0, c0
                    else:
                        D_star = brentq(diff_AB, 0.0, 0.50, xtol=1e-10)
                        pH, nH, _, _, _ = pqcd_thermo(muH, X, Nf=2, order="N3LO", as_ref=as_val,
                                                      include_ms=False, Delta_gap=D_star, sigma_gap=sig, muB_ref=muH)
                        c_exact, _, _ = kk_bounds(muL_500, nL_dr, pL_500, muH, nH, pH)

                    def gB_2sc(D):
                        pH = pqcd_pressure(muH, X, Nf=2, order="N3LO", as_ref=as_val, include_ms=False,
                                           Delta_gap=D, sigma_gap=0.0, muB_ref=muH)
                        return (pH - pL_500) - (nL_dr / 4.0) * (muH * (muH / muL_500)**3 - muL_500)

                    def gA_2sc(D):
                        pH, nH, _, _, _ = pqcd_thermo(muH, X, Nf=2, order="N3LO", as_ref=as_val,
                                                      include_ms=False, Delta_gap=D, sigma_gap=sig, muB_ref=muH)
                        return (nH / 4.0) * (muH - muL_500 * (muL_500 / muH)**3) - (pH - pL_500)

                    DB = 0.0 if gB_2sc(0.0) >= 0.0 else brentq(gB_2sc, 0.0, 0.50, xtol=1e-10)
                    DA = brentq(gA_2sc, 0.0, 0.50, xtol=1e-10) if (gA_2sc(0.0) >= 0.0 and gA_2sc(0.50) < 0.0) else 0.0
                    holds = c_exact > 1.0 / 3.0
                    assert holds == (DB > DA), "Window closure inconsistency!"
                    if holds:
                        n_2sc_hold += 1
                    else:
                        n_2sc_fail += 1
                    win_str = "CLOSED" if holds else f"[{DB*1e3:6.2f}, {DA*1e3:6.2f}]"
                    st_str = "HOLD (>1/3)" if holds else "FAIL (<=1/3)"
                    print(f"    {muH:4.1f} {as_val:6.4f} {X:3.1f} {sig:+6.2f} | {c0:7.5f} | {best_g:8.5f} {best_Dg*1e3:4.0f} | "
                          f"{c_exact:9.5f} {D_star*1e3:8.2f} | {win_str:>21s} | {st_str}")
                    # Explicit assertions on Reviewer Request 1(b) examples:
                    if muH == 3.0 and as_val == 0.2710 and X == 2.0 and sig == 0.45:
                        assert not holds and abs(best_g - 0.33287) < 2e-5 and abs(c_exact - 0.33269) < 2e-5
                    if muH == 4.0 and as_val == 0.2710 and X == 1.0 and sig == 0.45:
                        assert not holds and abs(c_exact - 0.33085) < 2e-5
    assert n_2sc_hold == 17 and n_2sc_fail == 7
    print(f"    SUMMARY: {n_2sc_hold}/24 cases HOLD (>1/3, window CLOSED); {n_2sc_fail}/24 cases FAIL (<=1/3, window open).")

    # -------------------------------------------------------------------------
    # SECTION 4: Full Three-Flavor mu_S = 0 QCD (ZERO Astrophysics)
    # -------------------------------------------------------------------------
    print("\n[4] Full Three-Flavor mu_S = 0 QCD (Dec 2026 N3LO + m_s + NLO CFL Pairing)")

    # 4a. EXHAUSTIVE 18-case CFL Trace-Anomaly Threshold Table (Reviewer Request 2)
    print("  [4a] Exhaustive 18-Case CFL Trace-Anomaly Threshold Delta_crit^(A) vs Local Delta_crit^(loc):")
    print("       (Compare against arXiv:2504.03834 95% upper bound ~140 MeV at mu_H=2.6 GeV; NO 60 MeV lower bound)")
    for muH in [2.6, 3.0, 4.0]:
        for X in [1.0, 2.0]:
            for sig in [-0.23, 0.0, 0.45]:
                def tr0(D):
                    pH, nH, _, _, _ = pqcd_thermo(muH, X, Nf=3, order="N3LO", include_ms=True,
                                                  Delta_gap=D, sigma_gap=sig, muB_ref=muH)
                    return 4.0 * pH - muH * nH
                def tron(D):
                    pH, nH, _, _, _ = pqcd_thermo(muH, X, Nf=3, order="N3LO", include_ms=True,
                                                  Delta_gap=D, sigma_gap=sig, muB_ref=muH)
                    return 4.0 * pH - muH * nH + (0.9227 / muH)**4 * muH * nH
                def loc(D):
                    _, _, _, _, cs2_l = pqcd_thermo(muH, X, Nf=3, order="N3LO", include_ms=True,
                                                    Delta_gap=D, sigma_gap=sig, muB_ref=muH)
                    return cs2_l - 1.0 / 3.0
                Dc0 = brentq(tr0, 0.0, 0.50)
                Dcon = brentq(tron, 0.0, 0.50)
                Dloc = brentq(loc, 0.0, 0.50)
                assert Dcon < Dc0 < Dloc
                if muH == 2.6 and X == 1.0 and sig == 0.0:
                    assert abs(Dc0 * 1e3 - 78.10) < 0.05  # confirms > 60 MeV (Reviewer Request 2)
                if muH == 2.6 and X == 1.0 and sig == 0.45:
                    assert abs(Dc0 * 1e3 - 105.35) < 0.05  # confirms > 100 MeV (Reviewer Request 2)
                print(f"    muH={muH:.1f} X={X:.0f} sig={sig:+.2f}: D_crit(0)={Dc0*1e3:6.2f} MeV, "
                      f"D_crit(on)={Dcon*1e3:6.2f} MeV, D_loc={Dloc*1e3:6.2f} MeV (ratio={Dc0/Dloc:.3f})")

    p100, n100, e100, Del100, cs2_100 = pqcd_thermo(2.6, 1.0, Nf=3, order="N3LO", include_ms=True,
                                                    Delta_gap=0.10, sigma_gap=-0.23, muB_ref=2.6)
    I_A0 = math.log(4.0 * p100 / (2.6 * n100))
    I_Aon = math.log(4.0 * p100 / (2.6 * n100 * (1.0 - (0.9227 / 2.6)**4)))
    assert cs2_100 < 1.0 / 3.0 and (p100 / e100) > 0.38 and Del100 < -0.04
    print(f"    Sub-conformal-local / super-conformal-global example (muH=2.6, X=1, sig=-0.23, D=100 MeV):")
    print(f"      cs2_loc={cs2_100:.4f} < 1/3, YET p/eps={p100/e100:.4f} > 1/3 (Delta={Del100:+.4f}), I_int>={I_A0:.4f} ({I_Aon:.4f} w/ onset)")

    # 4b. Updated Komoltsev-Kurkela & Two-Sided CFL Gap Window [Delta_crit^(B), Delta_crit^(A)]
    print("  [4b] Updated Komoltsev-Kurkela (Unpaired) & Two-Sided CFL Gap Window [D_B, D_A]:")
    muL_heb_s = (167.8 + 2.163) / 0.176 * 1e-3
    nL_heb = 0.176 * FM3_TO_GEV3
    pL_heb_s = 2.163 * MEV_FM3_TO_GEV4
    muL_snm2 = MN_SNM + (-15.86 + (240.0/18.0)*1.0**2 + (240.0/9.0)*1.0*2.0) * 1e-3
    nL_snm2 = 0.32 * FM3_TO_GEV3
    pL_snm2 = (0.32**2 * (240.0 / 9.0) * 1.0 / 0.16) * MEV_FM3_TO_GEV4

    for alabel, muL, nL, pL in [
        ("Hebeler 1.1n0 soft", muL_heb_s, nL_heb, pL_heb_s),
        ("Drischler L=500 1.31n0", muL_500, nL_dr, pL_500),
        ("SNM Taylor 2.0n0 (K=240)", muL_snm2, nL_snm2, pL_snm2),
    ]:
        for muH in [2.6, 3.0]:
            for X in [1.0, 2.0]:
                pH3, nH3, _, _, _ = pqcd_thermo(muH, X, Nf=3, order="N3LO", include_ms=True)
                pH2, nH2, _, _, _ = pqcd_thermo(muH, X, Nf=3, order="N2LO", include_ms=True)
                c3, _, _ = kk_bounds(muL, nL, pL, muH, nH3, pH3)
                c2, _, _ = kk_bounds(muL, nL, pL, muH, nH2, pH2)
                def gB(D):
                    pH = pqcd_pressure(muH, X, Nf=3, order="N3LO", include_ms=True, Delta_gap=D, sigma_gap=0.0, muB_ref=muH)
                    return (pH - pL) - (nL / 4.0) * (muH * (muH / muL)**3 - muL)
                DB = 0.0 if gB(0.0) >= 0.0 else brentq(gB, 0.0, 0.50)
                wins = []
                for sig in [-0.23, 0.0, 0.45]:
                    def gA(D):
                        pH, nH, _, _, _ = pqcd_thermo(muH, X, Nf=3, order="N3LO", include_ms=True,
                                                      Delta_gap=D, sigma_gap=sig, muB_ref=muH)
                        return (nH / 4.0) * (muH - muL * (muL / muH)**3) - (pH - pL)
                    DA = brentq(gA, 0.0, 0.50) if (gA(0.0) >= 0.0 and gA(0.50) < 0.0) else 0.0
                    wins.append("CLOSED" if DB > DA else f"[{DB*1e3:.1f},{DA*1e3:.1f}]")
                print(f"    {alabel:25s} muH={muH:.1f} X={X:.0f} | D=0 N3LO={c3:.4f} (N2LO={c2:.4f}) | "
                      f"sig=-0.23:{wins[0]:11s} sig=0:{wins[1]:11s} sig=+0.45:{wins[2]}")
                if alabel.startswith("SNM Taylor 2.0") and muH == 2.6 and X == 1.0:
                    assert wins[0] == "CLOSED" and wins[1] == "CLOSED"

    Ds_cfl = np.linspace(0.0, 0.25, 101)
    for sig, expected_min in [(-0.23, 0.3408), (0.0, 0.3374)]:
        cmin_D = min(kk_bounds(muL_snm2, nL_snm2, pL_snm2, 2.6,
                               *pqcd_thermo(2.6, 1.0, Nf=3, order="N3LO", include_ms=True,
                                            Delta_gap=D, sigma_gap=sig, muB_ref=2.6)[1::-1])[0]
                     for D in Ds_cfl)
        assert cmin_D > 1.0 / 3.0 and abs(cmin_D - expected_min) < 1e-3
        print(f"    Verified closed-window minimax (2.0n0, muH=2.6, X=1, sig={sig:+.2f}): min_D cs2 = {cmin_D:.4f} > 1/3")

    # -------------------------------------------------------------------------
    # SECTION 5: Astrophysical Neutron Stars (TOV + Tidal Lambda_1.4 + N3LO/CFL)
    # -------------------------------------------------------------------------
    print("\n[5] Astrophysical Neutron Stars: Conformal (cs^2 <= 1/3) TOV + GW170817 + N3LO/CFL")
    for name, pts in [
        ("Hebeler 1.1n0 SOFT  (no pQCD)", HEBELER_SOFT_1P1),
        ("Hebeler 1.1n0 STIFF (no pQCD)", HEBELER_STIFF_1P1),
        ("Hebeler 2.0n0 SOFT  (no pQCD)", HEBELER_SOFT_2P0),
        ("Hebeler 2.0n0 INTER (no pQCD)", HEBELER_INTERM_2P0),
    ]:
        pL_m, eL_m = pts[-1]
        eos = make_eos(BPS_CRUST + pts, lambda P, eL=eL_m, pL=pL_m: eL + 3.0 * (P - pL), pL_m)
        Mmax, Rmax, R14, L14 = compute_star_summary(eos, compute_lambda=True)
        print(f"  {name:32s}: M_max={Mmax:.4f} M_sun (R={Rmax:.2f} km), R_1.4={R14:.2f} km, Lambda_1.4={L14:6.1f}")
        if "1.1n0" in name:
            assert L14 > 1100.0
        if "2.0n0 INTER" in name:
            assert Mmax < 2.00

    muL_heb_st = (168.5 + 3.542) / 0.176 * 1e-3
    pL_heb_st = 3.542 * MEV_FM3_TO_GEV4
    for D_MeV in [0, 50, 80]:
        pH, nH, _, _, _ = pqcd_thermo(2.6, 2.0, Nf=3, order="N3LO", include_ms=True,
                                      Delta_gap=D_MeV * 1e-3, sigma_gap=0.0, muB_ref=2.6)
        hi_env, Pc_tr, muc, cmin = kk_upper_envelope_eps_of_P(muL_heb_st, nL_heb, pL_heb_st, 2.6, nH, pH, 1.0 / 3.0)
        if hi_env is None:
            assert D_MeV == 80 and cmin > 1.0 / 3.0
            print(f"  Hebeler 1.1n0 STIFF + N3LO(2.6, X=2, D={D_MeV:2d} MeV): INFEASIBLE (cs2_min={cmin:.4f} > 1/3)")
        else:
            eos_env = make_eos(BPS_CRUST + HEBELER_STIFF_1P1, hi_env, 3.542)
            Mmax, Rmax, _, _ = compute_star_summary(eos_env, compute_lambda=False)
            if D_MeV == 50:
                assert Mmax < 1.95
            print(f"  Hebeler 1.1n0 STIFF + N3LO(2.6, X=2, D={D_MeV:2d} MeV): M_max(KK env)={Mmax:.4f} M_sun "
                  f"(Pc_tr={Pc_tr:.1f} MeV/fm^3, mu_c={muc:.3f} GeV)")

    elapsed = time.time() - t0
    print("\n" + "=" * 84)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {elapsed:.1f}s (exit code 0).")
    print("=" * 84)


if __name__ == "__main__":
    main()
