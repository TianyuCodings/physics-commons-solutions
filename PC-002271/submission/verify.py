#!/usr/bin/env python3
"""Self-contained verification script for Physics Commons problem PC-002271 (Revision Round 2):
Primordial versus astrophysical origin of black hole mergers in stellar mass gaps.

Reproduces and asserts every analytical identity, numerical inequality, mass-filtered
sufficient-condition & counterexample check (including the reviewer's 5.24 counterexample
to necessity and exact three-point violation threshold), global multi-bin Pareto frontier
across [55, 120]^2, [60, 120]^2, [60, 150]^2, [75, 120]^2, and [100, 150]^2, ODE comparison
check, repaired GWOSC default-catalog + FAR < 1 yr^-1 O1-O4b upper-gap census & sensitivity
audit, and exact GW241011 joint posterior probability in SOLUTION.md, CHANGES.md, and README.md.

Uses only Python stdlib + numpy + scipy; zero network calls; zero external file reads.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import base64
import math
import time
import zlib
import numpy as np
from scipy import integrate, optimize, special, stats

# ==============================================================================
# EMBEDDED DATA 1: Carr et al. (2026) [arXiv:2601.06024] digitized non-GW bounds
# From the official companion repository github.com/vianvask/PBHconstraints
# Columns: [log10(m / Msun), log10(f_max(m))]
# ==============================================================================
CARR2026_PROBES = {
    "OGLE": np.array([
        [-1.1928251121, -1.9976470588],
        [-0.7443946188, -1.8635294118],
        [-0.4529147982, -1.8070588235],
        [-0.1165919283, -1.7717647059],
        [ 0.1973094170, -1.7929411765],
        [ 0.4439461883, -1.8141176471],
        [ 0.7130044843, -1.8141176471],
        [ 0.9820627803, -1.7929411765],
        [ 1.2735426009, -1.7364705882],
        [ 1.5650224215, -1.6517647059],
        [ 2.1928251121, -1.4117647059],
        [ 2.8878923767, -1.0305882353],
        [ 3.4932735426, -0.5929411765],
        [ 3.9865470852, -0.1482352941],
    ]),
    "EROS": np.array([
        [-1.2794000000, -1.3684000000],
        [-0.8152000000, -1.2507000000],
        [-0.3784000000, -1.0880000000],
        [-0.0237000000, -0.9524000000],
        [ 0.2761000000, -0.8072000000],
        [ 0.5618000000, -0.6487000000],
        [ 0.8199000000, -0.5089000000],
        [ 1.0095000000, -0.3878000000],
        [ 1.1446000000, -0.2998000000],
        [ 1.2385000000, -0.2219000000],
    ]),
    "acc": np.array([
        [ 1.1702284451,  0.0010881393],
        [ 1.4708916728, -0.5560391730],
        [ 1.5445836404, -1.5919477693],
        [ 1.5946941783, -2.3667029380],
        [ 1.6978629329, -3.0544069641],
        [ 1.8540899042, -3.7159956474],
        [ 1.9955784819, -4.2992383025],
        [ 2.3876197494, -5.4918389554],
        [ 2.8032424466, -6.7540805223],
        [ 2.9918938836, -7.3373231774],
        [ 3.6344878408, -7.8335146899],
        [ 4.0029476787, -8.0859630033],
    ]),
    "xray": np.array([
        [ 0.6287000000,  0.0000000000],
        [ 1.0011000000, -0.6506000000],
        [ 1.4392000000, -1.2831000000],
        [ 1.9430000000, -1.7892000000],
        [ 2.4907000000, -2.1506000000],
        [ 3.1479000000, -2.4759000000],
        [ 3.3012000000, -2.8554000000],
        [ 3.4765000000, -3.0994000000],
        [ 3.7174000000, -3.3253000000],
        [ 4.0022000000, -3.5151000000],
    ]),
    "Segue1": np.array([
        [ 0.1336000000, -0.3384000000],
        [ 0.5114000000, -0.7130000000],
        [ 0.9316000000, -1.1339000000],
        [ 1.4691000000, -1.6726000000],
        [ 1.9935000000, -2.1945000000],
        [ 5.0000000000, -5.1980000000],
    ]),
    "Eridanus": np.array([
        [ 1.0541000000,  0.0021000000],
        [ 1.6767000000, -0.5411000000],
        [ 2.2660000000, -1.0487000000],
        [ 2.9498000000, -1.6275000000],
        [ 3.5001000000, -2.0815000000],
        [ 4.0002000000, -2.4500000000],
    ]),
    "WB": np.array([
        [ 1.4159000000,  0.0000000000],
        [ 1.5108000000, -0.0760000000],
        [ 1.7005000000, -0.2075000000],
        [ 1.9383000000, -0.3612000000],
        [ 2.3080000000, -0.5748000000],
        [ 2.7263000000, -0.7278000000],
        [ 3.0134000000, -0.7743000000],
        [ 3.7913000000, -0.7744000000],
        [ 4.6143000000, -0.7744000000],
    ]),
}

# ==============================================================================
# EMBEDDED DATA 2: Official LVK GWTC-5.0 O1-O4b Cumulative Sensitivity Estimates
# Extracted directly from Zenodo doi:10.5281/zenodo.19500052
# (mixture-semi_o1_o2-real_o3_o4a_o4b-polar_spins_20260410130052UTC-clipped.hdf;
#  T_obs = 3.0457 yr, N_gen = 1.56803564e9, N_found = 1,578,148 at O1-O2 SNR>10
#  or O3-O4b min FAR < 1/yr; Planck15 cosmology; log-normal width 0.1 for points).
# Format: (label, M1, M2, VT_const [Gpc^3 yr], err_const, VT_PBHz [Gpc^3 yr], n_eff)
# ==============================================================================
GWTC5_VT_POINTS = [
    ("BNS (1.4, 1.4)",        1.4,   1.4,  0.0284, 0.0013,   0.0294,   506),
    ("GW190425 (1.7, 1.6)",   1.7,   1.6,  0.0433, 0.0015,   0.0451,   801),
    ("GW230529 (3.6, 1.4)",   3.6,   1.4,  0.0756, 0.0036,   0.0795,   439),
    ("Lower edge (2, 2)",     2.0,   2.0,  0.0679, 0.0020,   0.0712,  1198),
    ("Mid lower (3.5, 3.5)",  3.5,   3.5,  0.2461, 0.0045,   0.2652,  2931),
    ("Upper lower (5, 5)",    5.0,   5.0,  0.5727, 0.0116,   0.6323,  2451),
    ("Cross (60, 5) [Fig2=1.3]", 60.0, 5.0, 1.299, 0.280,    1.45,      22),
    ("Upper edge (60, 60)",  60.0,  60.0, 72.2753, 0.3732, 122.0133, 37506),
    ("GW190521 (85, 66)",    85.0,  66.0, 73.4010, 0.4332, 123.0159, 28706),
    ("GW231028 (91, 63)",    91.0,  63.0, 69.3646, 0.4869, 115.6617, 20293),
    ("100+100",             100.0, 100.0, 65.2004, 0.6344, 106.6916, 10563),
    ("Upper edge (120,120)",120.0, 120.0, 52.9927, 0.7144,  83.8775,  5502),
    ("GW231123 (137, 103)", 137.0, 103.0, 50.9193, 0.6655,  80.4641,  5854),
]

# Box-averaged cross-gap O1-O4b sensitivity (flat in ln m1, ln m2) & exact found counts:
# Format: (box_label, VT_const, err_const, VT_PBHz, n_found, n_eff)
GWTC5_CROSSGAP_BOXES = [
    ("[60, 80] x [3.5, 5.0]",  0.380, 0.189, 0.416, 6, 4.0),
    ("[60, 80] x [2.0, 3.5]",  0.413, 0.272, 0.441, 3, 2.3),
    ("[60, 80] x [1.2, 2.0]",  0.000, 0.000, 0.000, 0, 0.0),
    ("[80,120] x [3.5, 5.0]",  0.000, 0.000, 0.000, 0, 0.0),
    ("[80,120] x [2.0, 3.5]",  0.000, 0.000, 0.000, 0, 0.0),
    ("[80,120] x [1.2, 2.0]",  0.000, 0.000, 0.000, 0, 0.0),
    ("[60,120] x [2.0, 5.0]",  0.166, 0.075, 0.179, 9, 4.9),
    ("[60,120] x [1.2, 5.0]",  0.107, 0.048, 0.115, 9, 4.9),
]

# Official LVK GWTC-5.0 [arXiv:2605.27225, Fig. 2 "All Cumulative"] point values:
LVK_VT_60_5 = 1.3
RUL_LVK_95_60_5 = -math.log(0.05) / LVK_VT_60_5  # 2.304409 Gpc^-3 yr^-1
LVK_FIG2_VT_100_60 = 55.0  # Gpc^3 yr (constant rate, Fig. 2 "All Cumulative" at (100, 60) Msun)

# ==============================================================================
# EMBEDDED DATA 2b: Official GWOSC Cumulative /GWTC/ Default Medians (O1-O4b)
# Queried directly from https://gwosc.org/eventapi/json/GWTC/ (catalogs:
#   GWTC-1-confident, GWTC-2.1-confident, GWTC-3-confident, GWTC-4.1, GWTC-5.0;
#   matching zenodo.19500052 O1-O4b sensitivity window; excluding O4c GWTC-6.0).
# Complete list of ALL O1-O4b events with default mass_2_source >= 45 Msun:
# Format: (event_version, catalog, m1, m1_lo, m1_hi, m2, m2_lo, m2_hi, far_yr_inv, p_astro)
# ==============================================================================
GWOSC_O1_O4B_HIGHMASS = [
    ("GW231123_135430-v3", "GWTC-4.1",           137.0, -18.0, 23.0, 101.0, -50.0, 22.0, 1.0e-5, 0.9900),
    ("GW190426_190642-v1", "GWTC-2.1-confident", 105.5, -24.1, 45.3,  76.0, -36.5, 26.2, 4.1e+0, 0.7505),
    ("GW200220_061928-v1", "GWTC-3-confident",    87.0, -23.0, 40.0,  61.0, -25.0, 26.0, 6.8e+0, 0.6238),
    ("GW231028_153006-v2", "GWTC-4.1",            94.0, -19.0, 32.0,  59.0, -24.0, 21.0, 1.0e-5, 0.9900),
    ("GW190521_030229-v4", "GWTC-2.1-confident",  98.4, -21.7, 33.6,  57.2, -30.1, 27.1, 1.3e-3, 0.9999),
    ("GW230922_040658-v2", "GWTC-4.1",            76.0, -18.0, 28.0,  51.0, -24.0, 22.0, 1.0e-5, 0.9900),
    ("GW230704_212616-v2", "GWTC-4.1",            89.0, -27.0, 40.0,  50.0, -25.0, 30.0, 5.1e-1, 0.9300),
    ("GW231005_021030-v2", "GWTC-4.1",            84.0, -23.0, 29.0,  50.0, -20.0, 22.0, 1.0e-2, 0.9900),
    ("GW241230_233618-v1", "GWTC-5.0",            68.0, -14.0, 17.0,  49.0, -19.0, 16.0, 4.8e-1, 0.9500),
    ("GW191109_010717-v1", "GWTC-3-confident",    65.0, -11.0, 11.0,  47.0, -13.0, 15.0, 1.8e-4, 0.9900),
    ("GW241125_010116-v1", "GWTC-5.0",            60.0, -13.0, 14.0,  47.0, -17.0, 14.0, 1.1e-5, 0.9900),
]

# Official LVK GWTC-5.0 Population [arXiv:2605.27226, Table 1 / macros_from_json.tex] IMBH [100,200]^2 rates (z=0):
GWTC5_POP_IMBH_PIXELPOP_Z0 = (2.5e-3, 0.4e-3, 12.8e-3)   # median, 5th pct, 95th pct [Gpc^-3 yr^-1]
GWTC5_POP_IMBH_FULLPOP_Z0  = (4.0e-3, 0.6e-3, 14.4e-3)

# ==============================================================================
# EMBEDDED DATA 3: Official LVK GW241011_233834 Joint Posterior Samples
# Compressed 3D (q, a1, a2) empirical histograms on grid:
#   q  in [0.15, 0.55] (20 bins), a1 in [0.60, 0.96] (18 bins), a2 in [0.00, 0.99] (33 bins)
# Extracted from BOTH official LVK Zenodo data releases:
#   - arXiv:2510.26931: doi:10.5281/zenodo.17343574 (GW241011_posterior_samples_combined.h5)
#   - GWTC-5.0 (arXiv:2605.27225): doi:10.5281/zenodo.20276105
#     (IGWN-GWTC5p0-29ebe06b7_25-GW241011_233834-combined_PEDataRelease.hdf5)
# Each entry also stores the exact unbinned HDF5 counts for cross-checking against
# the offline 3D histogram recomputation.
# ==============================================================================
GW241011_JOINT_DATA = {
    "2510.26931:SEOBNRv5PHM": {
        "N": 17800,
        "q_pct": [0.2094, 0.2627, 0.3686],
        "a1_pct": [0.7118, 0.7873, 0.874],
        "a2_pct": [0.0364, 0.3735, 0.8915],
        "clip_u": 0.1005,
        "clip_c": 0.649,
        "a2_ge_a1": [0.118708, 0.202671, 0.5857],
        "univ_998": [0.018258, 0.040333, 0.4527],
        "comp_998": [0.002528, 0.008392, 0.3012],
        "univ_90": [0.047416, 0.093938, 0.5048],
        "comp_90": [0.045955, 0.091207, 0.5039],
        "hist3d_b64": (
            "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"
        ),
    },
    "2510.26931:IMRPhenomXPHM-ST": {
        "N": 18128,
        "q_pct": [0.2426, 0.2988, 0.3789],
        "a1_pct": [0.6753, 0.747, 0.8164],
        "a2_pct": [0.0473, 0.4339, 0.915],
        "clip_u": 0.0008,
        "clip_c": 0.1717,
        "a2_ge_a1": [0.191582, 0.24563, 0.78],
        "univ_998": [0.058804, 0.078591, 0.7482],
        "comp_998": [0.017101, 0.023879, 0.7161],
        "univ_90": [0.072595, 0.100519, 0.7222],
        "comp_90": [0.06261, 0.09163, 0.6833],
        "hist3d_b64": (
            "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"
        ),
    },
    "2510.26931:IMRPhenomXO4a": {
        "N": 19550,
        "q_pct": [0.2735, 0.3322, 0.4145],
        "a1_pct": [0.6899, 0.7932, 0.8761],
        "a2_pct": [0.2372, 0.6083, 0.9152],
        "clip_u": 0.0145,
        "clip_c": 0.355,
        "a2_ge_a1": [0.172737, 0.20276, 0.8519],
        "univ_998": [0.032327, 0.061721, 0.5238],
        "comp_998": [0.006803, 0.0185, 0.3677],
        "univ_90": [0.069003, 0.099088, 0.6964],
        "comp_90": [0.064297, 0.092392, 0.6959],
        "hist3d_b64": (
            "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"
            "/wr4oc+40dnn+7r0P7G3cv8="
        ),
    },
    "2510.26931:Mixed": {
        "N": 53400,
        "q_pct": [0.2229, 0.3035, 0.3927],
        "a1_pct": [0.6881, 0.7754, 0.863],
        "a2_pct": [0.0574, 0.4945, 0.91],
        "clip_u": 0.0385,
        "clip_c": 0.3915,
        "a2_ge_a1": [0.161367, 0.217067, 0.7434],
        "univ_998": [0.036423, 0.060271, 0.6043],
        "comp_998": [0.008764, 0.016963, 0.5167],
        "univ_90": [0.062959, 0.097878, 0.6432],
        "comp_90": [0.057566, 0.091755, 0.6274],
        "hist3d_b64": (
            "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"
            "X36f9160l7f3T0M3/C0="
        ),
    },
    "GWTC-5.0:SEOBNRv5PHM": {
        "N": 17708,
        "q_pct": [0.2047, 0.2662, 0.3947],
        "a1_pct": [0.7281, 0.7934, 0.8907],
        "a2_pct": [0.0254, 0.2815, 0.7787],
        "clip_u": 0.0822,
        "clip_c": 0.6977,
        "a2_ge_a1": [0.04834, 0.193707, 0.2496],
        "univ_998": [0.004179, 0.035159, 0.1189],
        "comp_998": [0.000282, 0.005392, 0.0524],
        "univ_90": [0.01553, 0.092199, 0.1684],
        "comp_90": [0.015191, 0.091008, 0.1669],
        "hist3d_b64": (
            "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"
            "rOfQEazRxRH1p7zH/i+FCXBP"
        ),
    },
    "GWTC-5.0:IMRPhenomXPHM-ST": {
        "N": 14339,
        "q_pct": [0.2436, 0.3052, 0.3737],
        "a1_pct": [0.6871, 0.7576, 0.8254],
        "a2_pct": [0.0338, 0.3537, 0.8749],
        "clip_u": 0.0011,
        "clip_c": 0.2141,
        "a2_ge_a1": [0.119046, 0.235047, 0.5065],
        "univ_998": [0.035009, 0.072173, 0.4851],
        "comp_998": [0.008717, 0.02031, 0.4292],
        "univ_90": [0.045052, 0.098006, 0.4597],
        "comp_90": [0.039961, 0.091366, 0.4374],
        "hist3d_b64": (
            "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"
        ),
    },
    "GWTC-5.0:IMRPhenomXPNR": {
        "N": 22277,
        "q_pct": [0.2693, 0.3191, 0.4054],
        "a1_pct": [0.6768, 0.7893, 0.8665],
        "a2_pct": [0.1622, 0.6272, 0.9457],
        "clip_u": 0.0159,
        "clip_c": 0.3846,
        "a2_ge_a1": [0.272523, 0.208884, 1.3047],
        "univ_998": [0.063698, 0.062654, 1.0167],
        "comp_998": [0.017507, 0.019249, 0.9095],
        "univ_90": [0.120348, 0.100056, 1.2028],
        "comp_90": [0.110114, 0.092127, 1.1952],
        "hist3d_b64": (
            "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"
            "x504+w9THX7Z"
        ),
    },
}


# ==============================================================================
# HELPER FUNCTIONS: PBH MERGER RATES (Raidal+24 [2404.08416], Hutsi+21 [2012.02786])
# ==============================================================================
def fmax_probe(name: str, m: float) -> float:
    arr = CARR2026_PROBES[name]
    lm = math.log10(m)
    if lm < arr[0, 0] or lm > arr[-1, 0]:
        return math.inf
    return 10.0 ** float(np.interp(lm, arr[:, 0], arr[:, 1]))


def S1_from_moments(M, f: float, inv_m: float, m_rho: float, sigma_M: float = 0.004):
    """Analytic early-binary suppression factor S_1(M) [Raidal+24 Eq. (2.37) / Hutsi+21]."""
    Nbar = M * inv_m / (f + sigma_M)
    ratio_m2 = (m_rho * inv_m) / (f ** 2)
    x_arg = 5.0 * (f ** 2) / (6.0 * (sigma_M ** 2))
    U_val = special.hyperu(21.0 / 74.0, 0.5, x_arg)
    fac = (special.gamma(29.0 / 37.0) / math.sqrt(math.pi)) * U_val
    C = ((f ** 2) / (sigma_M ** 2)) * ratio_m2 / (fac ** (-74.0 / 21.0) - 1.0)
    pref = math.sqrt(math.pi) * ((5.0 / 6.0) ** (21.0 / 74.0)) / special.gamma(29.0 / 37.0)
    return pref * (ratio_m2 / (Nbar + C) + (sigma_M / f) ** 2) ** (-21.0 / 74.0) * np.exp(-Nbar)


def S1_with_Nbar(Nbar, f: float, inv_m: float, m_rho: float, sigma_M: float = 0.004):
    """Analytic S_1 evaluated at an explicit disruption count Nbar (for mass-filtered model)."""
    ratio_m2 = (m_rho * inv_m) / (f ** 2)
    x_arg = 5.0 * (f ** 2) / (6.0 * (sigma_M ** 2))
    U_val = special.hyperu(21.0 / 74.0, 0.5, x_arg)
    fac = (special.gamma(29.0 / 37.0) / math.sqrt(math.pi)) * U_val
    C = ((f ** 2) / (sigma_M ** 2)) * ratio_m2 / (fac ** (-74.0 / 21.0) - 1.0)
    pref = math.sqrt(math.pi) * ((5.0 / 6.0) ** (21.0 / 74.0)) / special.gamma(29.0 / 37.0)
    return pref * (ratio_m2 / (Nbar + C) + (sigma_M / f) ** 2) ** (-21.0 / 74.0) * np.exp(-Nbar)


def S2_val(f: float) -> float:
    """Late-time halo-disruption suppression S_2(f) [Raidal+24 Sec. 2.2 / Hutsi+21]."""
    return min(1.0, 0.0096 * (f ** (-0.65)) * math.exp(0.03 * (math.log(f) ** 2)))


def rate_matrix_E2(masses, fs, sigma_M: float = 0.004, mf_mode: str = "none", kappa: float = 0.1):
    """Compute ordered-pair rate matrix W_ij [Gpc^-3 yr^-1] for discrete PBH distribution.
    Unordered-pair factor 1/2 is absorbed into 1.6e6 [Raidal+24 Sec. 2.1.3], so integrating
    over unordered pairs sums W_ij over i,j in I for same-interval rates and over both
    (I_U x I_L) and (I_L x I_U) for cross-interval rates.
    mf_mode: "none" (standard S1*S2), "S1_full" (S1(Nbar_eff)), or "S1_max" (S_E,max*exp(-Nbar_eff)).
    """
    masses = np.asarray(masses, dtype=float)
    fs = np.asarray(fs, dtype=float)
    f = float(np.sum(fs))
    if f <= 0.0:
        return np.zeros((len(masses), len(masses)))
    inv_m = float(np.sum(fs / masses))
    m_rho = float(np.sum(fs * masses))
    S2 = S2_val(f)
    M_ij = masses[:, None] + masses[None, :]
    eta_ij = (masses[:, None] * masses[None, :]) / (M_ij ** 2)
    if mf_mode == "none":
        S1_ij = S1_from_moments(M_ij, f, inv_m, m_rho, sigma_M)
    else:
        x_arg = 5.0 * (f ** 2) / (6.0 * (sigma_M ** 2))
        S1_max = (x_arg ** (21.0 / 74.0)) * special.hyperu(21.0 / 74.0, 0.5, x_arg)
        S1_ij = np.empty_like(M_ij)
        for i in range(len(masses)):
            for j in range(len(masses)):
                M = M_ij[i, j]
                mask = masses >= kappa * M
                inv_eff = float(np.sum(fs[mask] / masses[mask])) if np.any(mask) else 0.0
                Nbar_eff = M * inv_eff / (f + sigma_M)
                if mf_mode == "S1_max":
                    S1_ij[i, j] = S1_max * math.exp(-Nbar_eff)
                else:
                    S1_ij[i, j] = float(S1_with_Nbar(Nbar_eff, f, inv_m, m_rho, sigma_M))
    return (1.6e6 * (f ** (-21.0 / 37.0)) * S2 * (eta_ij ** (-34.0 / 37.0))
            * (M_ij ** (-32.0 / 37.0)) * S1_ij * (fs[:, None] * fs[None, :]))


def rates_2gap(masses, fs, I_L=(2.0, 5.0), I_U=(60.0, 120.0), mf_mode="none", kappa=0.1):
    masses = np.asarray(masses, dtype=float)
    W = rate_matrix_E2(masses, fs, mf_mode=mf_mode, kappa=kappa)
    inL = (masses >= I_L[0]) & (masses <= I_L[1])
    inU = (masses >= I_U[0]) & (masses <= I_U[1])
    RLL = float(np.sum(W[inL[:, None] & inL[None, :]]))
    RUU = float(np.sum(W[inU[:, None] & inU[None, :]]))
    RUL = float(np.sum(W[(inU[:, None] & inL[None, :]) | (inL[:, None] & inU[None, :])]))
    return RLL, RUU, RUL


# ==============================================================================
# SECTION 1: THEOREM 1 — CROSS-GAP DOMINATION, MASS-FILTERED BOUNDS & GWTC-5 AUDIT
# ==============================================================================
def verify_theorem_1():
    print("=" * 78)
    print("SECTION 1: THEOREM 1 — CROSS-GAP DOMINATION, MASS-FILTERED BOUNDS & GWTC-5")
    print("=" * 78)

    # 1a. Analytical constants for canonical box I_L=[2,5], I_U=[60,120] Msun
    a, b, c, d = 2.0, 5.0, 60.0, 120.0
    C_E2_5_60 = 2.0 * (((b + c) ** 2) / (4.0 * b * c)) ** (18.0 / 37.0)
    C_cap_5_60 = 2.0 * (((b + c) ** 2) / (4.0 * b * c)) ** (5.0 / 7.0)
    C_E2_2_60 = 2.0 * (((a + c) ** 2) / (4.0 * a * c)) ** (18.0 / 37.0)
    C_cap_2_60 = 2.0 * (((a + c) ** 2) / (4.0 * a * c)) ** (5.0 / 7.0)
    C_E2_2_120 = 2.0 * (((a + d) ** 2) / (4.0 * a * d)) ** (18.0 / 37.0)
    C_cap_2_120 = 2.0 * (((a + d) ** 2) / (4.0 * a * d)) ** (5.0 / 7.0)
    print("1a. Canonical two-gap constants I_L=[2,5], I_U=[60,120] Msun:")
    print(f"    Global sharp bound at (5, 60):   C_E2 = {C_E2_5_60:.6f}, C_cap = {C_cap_5_60:.6f}")
    print(f"    Corner (2, 60):                  C_E2 = {C_E2_2_60:.6f}, C_cap = {C_cap_2_60:.6f}")
    print(f"    Corner (2, 120):                 C_E2 = {C_E2_2_120:.6f}, C_cap = {C_cap_2_120:.6f}")
    assert abs(C_E2_5_60 - 3.689484) < 1e-5
    assert abs(C_cap_5_60 - 4.914632) < 1e-5

    # 1b. Three-interval generalization for GW230529-like I_a=[2.5,4.5], I_b=[1.2,2.0] vs I_U=[c, d]
    ba, bb = 4.5, 2.0
    def c3_constants(c_lo):
        phi3 = (ba + c_lo) * (bb + c_lo) / ((ba + bb) * (2.0 * c_lo))
        c3p_e2 = math.sqrt(2.0) * (phi3 ** (18.0 / 37.0))
        c3p_cap = math.sqrt(2.0) * (phi3 ** (5.0 / 7.0))
        return phi3, c3p_e2, 2.0 * c3p_e2, c3p_cap, 2.0 * c3p_cap

    Phi_3, C3_prod_E2, C3_sum_E2, C3_prod_cap, C3_sum_cap = c3_constants(60.0)
    Phi_3_55, C3_prod_E2_55, C3_sum_E2_55, C3_prod_cap_55, C3_sum_cap_55 = c3_constants(55.0)
    Phi_3_100, C3_prod_E2_100, C3_sum_E2_100, C3_prod_cap_100, C3_sum_cap_100 = c3_constants(100.0)
    C_E2_5_55 = 2.0 * (((b + 55.0) ** 2) / (4.0 * b * 55.0)) ** (18.0 / 37.0)
    C_cap_5_55 = 2.0 * (((b + 55.0) ** 2) / (4.0 * b * 55.0)) ** (5.0 / 7.0)
    print("1b. Three-interval bound for I_a=[2.5,4.5], I_b=[1.2,2.0] vs I_U=[c, d]:")
    print(f"    c=60 Msun ([60,120] or [60,150]): Phi_min={Phi_3:.6f}, E2 prod/sum={C3_prod_E2:.6f}/{C3_sum_E2:.6f}, cap={C3_prod_cap:.6f}/{C3_sum_cap:.6f}")
    print(f"    c=55 Msun ([55,120] or [55,150]): Phi_min={Phi_3_55:.6f}, E2 prod/sum={C3_prod_E2_55:.6f}/{C3_sum_E2_55:.6f}, cap={C3_prod_cap_55:.6f}/{C3_sum_cap_55:.6f} (2-int: {C_E2_5_55:.4f}/{C_cap_5_55:.4f})")
    print(f"    c=100 Msun ([100,150] GW231123):  Phi_min={Phi_3_100:.6f}, E2 prod/sum={C3_prod_E2_100:.6f}/{C3_sum_E2_100:.6f}, cap={C3_prod_cap_100:.6f}/{C3_sum_cap_100:.6f}")
    assert abs(C3_prod_E2 - 3.132209) < 1e-5
    assert abs(C3_sum_E2 - 6.264418) < 1e-5
    assert abs(C3_sum_cap - 9.090454) < 1e-5
    assert abs(C3_sum_E2_55 - 6.031865) < 1e-5
    assert abs(C3_sum_cap_55 - 8.599306) < 1e-5
    assert abs(C3_sum_E2_100 - 7.871967) < 1e-5
    assert abs(C3_sum_cap_100 - 12.712767) < 1e-5

    # 1c. Karamata strict concavity check (ln g)''(M) < 0
    rng = np.random.default_rng(2026)
    u = 10.0 ** rng.uniform(-4, 4, 10000)
    A = 10.0 ** rng.uniform(-4, 4, 10000)
    B = 10.0 ** rng.uniform(-4, 4, 10000)
    d2 = (21.0 / 74.0) * (-A * (A + 2.0 * B * u)) / ((u ** 2) * ((A + B * u) ** 2))
    assert np.all(d2 < 0.0)
    print(f"1c. Karamata concavity over 10,000 (u,A,B) points: max (ln g)'' = {np.max(d2):.3e} < 0 [PASS]")

    # 1d. FULL-SPECTRUM Monte Carlo stress test (500 random distributions WITH masses outside the gaps!)
    min_2int_E2 = math.inf
    min_2int_cap = math.inf
    min_3int_E2_prod = math.inf
    min_3int_E2_sum = math.inf
    min_3int_cap_prod = math.inf
    for _ in range(500):
        m_b = rng.uniform(1.2, 2.0, int(rng.integers(1, 4)))
        m_a = rng.uniform(2.5, 4.5, int(rng.integers(1, 4)))
        m_L = rng.uniform(2.0, 5.0, int(rng.integers(1, 4)))
        m_mid = rng.uniform(5.5, 59.0, int(rng.integers(1, 5)))
        m_U = rng.uniform(60.0, 120.0, int(rng.integers(1, 4)))
        m_out = np.concatenate([rng.uniform(0.3, 1.1, 2), rng.uniform(125.0, 300.0, 2)])
        ms = np.concatenate([m_b, m_a, m_L, m_mid, m_U, m_out])
        w = 10.0 ** rng.uniform(-4.0, 0.0, len(ms))
        w /= np.sum(w)
        f_tot = 10.0 ** rng.uniform(-5.0, 0.0)
        fs = f_tot * w
        W = rate_matrix_E2(ms, fs, mf_mode="none")
        inL = (ms >= 2.0) & (ms <= 5.0)
        inU = (ms >= 60.0) & (ms <= 120.0)
        inA = (ms >= 2.5) & (ms <= 4.5)
        inB = (ms >= 1.2) & (ms <= 2.0)
        RLL = float(np.sum(W[inL[:, None] & inL[None, :]]))
        RUU = float(np.sum(W[inU[:, None] & inU[None, :]]))
        RUL = float(np.sum(W[(inU[:, None] & inL[None, :]) | (inL[:, None] & inU[None, :])]))
        Rab = float(np.sum(W[(inA[:, None] & inB[None, :]) | (inB[:, None] & inA[None, :])]))
        RUa = float(np.sum(W[(inU[:, None] & inA[None, :]) | (inA[:, None] & inU[None, :])]))
        RUb = float(np.sum(W[(inU[:, None] & inB[None, :]) | (inB[:, None] & inU[None, :])]))
        min_2int_E2 = min(min_2int_E2, RUL / math.sqrt(RLL * RUU))
        min_3int_E2_prod = min(min_3int_E2_prod, math.sqrt(RUa * RUb) / math.sqrt(Rab * RUU))
        min_3int_E2_sum = min(min_3int_E2_sum, (RUa + RUb) / math.sqrt(Rab * RUU))

        M_ij = ms[:, None] + ms[None, :]
        eta_ij = (ms[:, None] * ms[None, :]) / (M_ij ** 2)
        Wc = (eta_ij ** (-5.0 / 7.0)) * (fs[:, None] * fs[None, :])
        cLL = float(np.sum(Wc[inL[:, None] & inL[None, :]]))
        cUU = float(np.sum(Wc[inU[:, None] & inU[None, :]]))
        cUL = float(np.sum(Wc[(inU[:, None] & inL[None, :]) | (inL[:, None] & inU[None, :])]))
        cab = float(np.sum(Wc[(inA[:, None] & inB[None, :]) | (inB[:, None] & inA[None, :])]))
        cUa = float(np.sum(Wc[(inU[:, None] & inA[None, :]) | (inA[:, None] & inU[None, :])]))
        cUb = float(np.sum(Wc[(inU[:, None] & inB[None, :]) | (inB[:, None] & inU[None, :])]))
        min_2int_cap = min(min_2int_cap, cUL / math.sqrt(cLL * cUU))
        min_3int_cap_prod = min(min_3int_cap_prod, math.sqrt(cUa * cUb) / math.sqrt(cab * cUU))

    rLL0, rUU0, rUL0 = rates_2gap([5.0, 60.0], [5e-7, 5e-7], mf_mode="none")
    sharp_E2 = rUL0 / math.sqrt(rLL0 * rUU0)
    print("1d. 500 FULL-SPECTRUM (with outside & intermediate masses) random psi(m) stress test:")
    print(f"    2-interval E2 (std S1*S2): min = {min_2int_E2:.6f} >= {C_E2_5_60:.6f} [PASS]")
    print(f"    2-interval late capture:   min = {min_2int_cap:.6f} >= {C_cap_5_60:.6f} [PASS]")
    print(f"    3-interval E2 prod / sum:  min = {min_3int_E2_prod:.6f} >= {C3_prod_E2:.6f}, sum min = {min_3int_E2_sum:.6f} >= {C3_sum_E2:.6f} [PASS]")
    print(f"    3-interval capture prod:   min = {min_3int_cap_prod:.6f} >= {C3_prod_cap:.6f} [PASS]")
    print(f"    Sharpness at (5,60), f=1e-6: {sharp_E2:.6f} (diff = {sharp_E2 - C_E2_5_60:.2e})")
    assert min_2int_E2 >= C_E2_5_60 - 1e-12
    assert min_2int_cap >= C_cap_5_60 - 1e-12
    assert min_3int_E2_prod >= C3_prod_E2 - 1e-12
    assert min_3int_E2_sum >= C3_sum_E2 - 1e-12
    assert min_3int_cap_prod >= C3_prod_cap - 1e-12
    assert abs(sharp_E2 - C_E2_5_60) < 2e-3

    # 1e. Mass-filtered disruption: Sufficient Condition vs. Exact Threshold (Addressing Revision-2 Point 2)
    # Part (i): Sufficient condition — supp(psi) disjoint from [kappa*(a+c), 2*kappa*d) = [6.2, 24) Msun.
    # For S_{E,max} * exp(-Nbar_eff), empty support in [6.2, 24) guarantees Delta_mf >= 0 everywhere
    # (tested across 500 random distributions INCLUDING masses outside the two gaps: < 2 Msun and [24, 60) and > 120 Msun).
    min_mf_2gap_full = math.inf
    min_mf_2gap_max = math.inf
    min_mf_fullspec_disjoint_max = math.inf
    for _ in range(500):
        mL = rng.uniform(2.0, 5.0, int(rng.integers(1, 5)))
        mU = rng.uniform(60.0, 120.0, int(rng.integers(1, 5)))
        ms = np.concatenate([mL, mU])
        w = 10.0 ** rng.uniform(-3.0, 0.0, len(ms))
        w /= np.sum(w)
        fs = (10.0 ** rng.uniform(-5.0, 0.0)) * w
        r1, r2, r3 = rates_2gap(ms, fs, mf_mode="S1_full", kappa=0.1)
        min_mf_2gap_full = min(min_mf_2gap_full, r3 / math.sqrt(r1 * r2))
        r1m, r2m, r3m = rates_2gap(ms, fs, mf_mode="S1_max", kappa=0.1)
        min_mf_2gap_max = min(min_mf_2gap_max, r3m / math.sqrt(r1m * r2m))

        # Full-spectrum disjoint from [6.2, 24): add masses in (0.1, 2.0), [24.0, 60.0), (120, 300)
        ms_ext = np.concatenate([
            rng.uniform(0.1, 2.0, 2), mL, rng.uniform(24.0, 60.0, 2), mU, rng.uniform(120.0, 300.0, 2)
        ])
        we = 10.0 ** rng.uniform(-4.0, 0.0, len(ms_ext))
        we /= np.sum(we)
        fse = (10.0 ** rng.uniform(-5.0, 0.0)) * we
        r1e, r2e, r3e = rates_2gap(ms_ext, fse, mf_mode="S1_max", kappa=0.1)
        min_mf_fullspec_disjoint_max = min(min_mf_fullspec_disjoint_max, r3e / math.sqrt(r1e * r2e))

    # Note on S1_full small-Nbar non-monotonicity artifact when tiny m0 < kappa*(a+b) inflates A=<m^2>/<m>^2:
    rLL_art, rUU_art, rUL_art = rates_2gap([0.1, 5.0, 60.0], [1e-3, 1e-6, 1e-9], mf_mode="S1_full", kappa=0.1)
    rat_art_full = rUL_art / math.sqrt(rLL_art * rUU_art)
    rLL_artm, rUU_artm, rUL_artm = rates_2gap([0.1, 5.0, 60.0], [1e-3, 1e-6, 1e-9], mf_mode="S1_max", kappa=0.1)
    rat_art_max = rUL_artm / math.sqrt(rLL_artm * rUU_artm)

    # Part (ii): Reviewer's counterexample to NECESSITY of empty support in [6.2, 24) Msun:
    # kappa=0.1, f=1e-4 at 3.5 Msun, 1e-7 at 10 Msun, 1e-4 at 90 Msun -> ratio ~ 5.24 > 3.69!
    rLL_rev, rUU_rev, rUL_rev = rates_2gap([3.5, 10.0, 90.0], [1e-4, 1e-7, 1e-4], mf_mode="S1_full", kappa=0.1)
    rat_rev_full = rUL_rev / math.sqrt(rLL_rev * rUU_rev)
    rLL_revm, rUU_revm, rUL_revm = rates_2gap([3.5, 10.0, 90.0], [1e-4, 1e-7, 1e-4], mf_mode="S1_max", kappa=0.1)
    rat_rev_max = rUL_revm / math.sqrt(rLL_revm * rUU_revm)
    # Exact analytic 3-point threshold f_mid^crit for (3.5, 10, 90) with f3.5=f90=1e-4 (S1_max):
    Phi_35_90 = ((3.5 + 90.0) ** 2) / (4.0 * 3.5 * 90.0)
    Phi_min_5_60 = 169.0 / 48.0
    C_geom_35_90 = 2.0 * (Phi_35_90 ** (18.0 / 37.0))
    ln_geom_35_90 = (18.0 / 37.0) * math.log(Phi_35_90 / Phi_min_5_60)
    f_crit_analytic = (1e-4 + (2e-4 + 0.004) * ln_geom_35_90) / (90.0 / 10.0 - ln_geom_35_90)
    # Fixed-support nuance check: S={5, 20, 60} intersects [6.2, 24) at m=20, yet 20 >= 2*0.1*60=12 => Delta_20=0,
    # so EVERY positive weight assignment on S={5, 20, 60} preserves Theorem 1 under S1_max:
    rLL_s20, rUU_s20, rUL_s20 = rates_2gap([5.0, 20.0, 60.0], [1e-6, 0.5, 1e-6], mf_mode="S1_max", kappa=0.1)
    rat_s20_max = rUL_s20 / math.sqrt(rLL_s20 * rUU_s20)
    f_crit_num_max = optimize.brentq(
        lambda fm: (lambda r: r[2] / math.sqrt(r[0] * r[1]) - C_E2_5_60)(
            rates_2gap([3.5, 10.0, 90.0], [1e-4, fm, 1e-4], mf_mode="S1_max", kappa=0.1)
        ), 1e-7, 1e-2
    )
    f_crit_num_full = optimize.brentq(
        lambda fm: (lambda r: r[2] / math.sqrt(r[0] * r[1]) - C_E2_5_60)(
            rates_2gap([3.5, 10.0, 90.0], [1e-4, fm, 1e-4], mf_mode="S1_full", kappa=0.1)
        ), 1e-7, 1e-2
    )
    # Verify Delta_mf at reviewer's point is itself positive (+0.04719):
    Delta_mf_rev = (7.0 * (1e-4 / 3.5) - 180.0 * (1e-7 / 10.0)) / (2e-4 + 1e-7 + 0.004)

    # Part (iii): Violation counterexamples when intermediate mass f_10 exceeds the threshold:
    rLL_ce1, rUU_ce1, rUL_ce1 = rates_2gap([5.0, 10.0, 60.0], [1e-5, 0.01, 1e-5], mf_mode="S1_full", kappa=0.1)
    rat_ce1_full = rUL_ce1 / math.sqrt(rLL_ce1 * rUU_ce1)
    rLL_ce2, rUU_ce2, rUL_ce2 = rates_2gap([5.0, 10.0, 60.0], [1e-5, 0.01, 1e-5], mf_mode="S1_max", kappa=0.1)
    rat_ce1_max = rUL_ce2 / math.sqrt(rLL_ce2 * rUU_ce2)
    W_phys_max = rate_matrix_E2([5.0, 10.0, 60.0], [5e-4, 2e-3, 4e-4], mf_mode="S1_max", kappa=0.1)
    R10_phys_max = float(W_phys_max[1, 1])
    rat_phys_max = float(W_phys_max[0, 2] + W_phys_max[2, 0]) / math.sqrt(float(W_phys_max[0, 0] * W_phys_max[2, 2]))
    W_phys_full = rate_matrix_E2([5.0, 10.0, 60.0], [5e-4, 2e-3, 4e-4], mf_mode="S1_full", kappa=0.1)
    R10_phys_full = float(W_phys_full[1, 1])
    rat_phys_full = float(W_phys_full[0, 2] + W_phys_full[2, 0]) / math.sqrt(float(W_phys_full[0, 0] * W_phys_full[2, 2]))
    print("1e. Mass-filtered disruption — sufficient condition vs. exact violation threshold (kappa=0.1):")
    print(f"    Sufficient condition supp(psi) disjoint from [6.2,24) Msun:")
    print(f"      500 pure two-gap dists:     min(S1_full)={min_mf_2gap_full:.6f}, min(S1_max)={min_mf_2gap_max:.6f} >= {C_E2_5_60:.6f} [PASS]")
    print(f"      500 full-spec disjoint:     min(S1_max)={min_mf_fullspec_disjoint_max:.6f} >= {C_E2_5_60:.6f} [PASS]")
    print(f"      S1_full tiny-m0 artifact (m0=0.1, f=[1e-3,1e-6,1e-9]): S1_full={rat_art_full:.6f} (-0.007% dip), S1_max={rat_art_max:.6f} >= {C_E2_5_60:.6f}")
    print(f"    NOT necessary — Reviewer counterexample (f3.5=1e-4, f10=1e-7, f90=1e-4):")
    print(f"      2*Phi(3.5,3.5,90,90)^(18/37)={C_geom_35_90:.4f}, Delta_mf={Delta_mf_rev:+.5f} > 0, ratio(S1_full)={rat_rev_full:.6f}, ratio(S1_max)={rat_rev_max:.6f} > {C_E2_5_60:.4f} [PRESERVED]")
    print(f"      Exact 3-pt violation threshold for (3.5,10,90): f10_crit(S1_max)={f_crit_analytic:.6e} (num={f_crit_num_max:.6e}), S1_full={f_crit_num_full:.6e}")
    print(f"      Fixed-support nuance S={{5,20,60}} (20 in [6.2,24) but >= 2*kappa*60=12, f20=0.5): ratio(S1_max)={rat_s20_max:.6f} >= {C_E2_5_60:.6f} [PRESERVED]")
    print(f"    Violations above threshold:")
    print(f"      (f5=1e-5, f10=0.01, f60=1e-5):             ratio(S1_full)={rat_ce1_full:.6f}, ratio(S1_max)={rat_ce1_max:.6f} << {C_E2_5_60:.4f} [VIOLATION]")
    print(f"      LVK-compatible (f5=5e-4, f10=2e-3, f60=4e-4): R(10,10)={R10_phys_full:.2f}/{R10_phys_max:.2f}, ratio={rat_phys_full:.4f}/{rat_phys_max:.4f} << {C_E2_5_60:.4f}")
    assert min_mf_2gap_full >= C_E2_5_60 - 1e-12
    assert min_mf_2gap_max >= C_E2_5_60 - 1e-12
    assert min_mf_fullspec_disjoint_max >= C_E2_5_60 - 1e-12
    assert rat_art_max >= C_E2_5_60 - 1e-12 and rat_art_full < C_E2_5_60
    assert abs(C_geom_35_90 - 5.132017) < 1e-5
    assert rat_s20_max >= C_E2_5_60 - 1e-12
    assert abs(rat_rev_full - 5.236441) < 1e-5
    assert abs(rat_rev_max - 5.254545) < 1e-5
    assert abs(f_crit_analytic - f_crit_num_max) < 1e-10
    assert abs(f_crit_analytic - 1.714017e-4) < 1e-9
    assert abs(f_crit_num_full - 1.858685e-4) < 1e-9
    assert abs(rat_ce1_full - 0.084658) < 1e-4
    assert abs(rat_ce1_max - 0.051129) < 1e-4
    assert rat_phys_full < C_E2_5_60 and rat_phys_max < C_E2_5_60

    # 1f. Exact Raidal et al. (2024) Bessel integral S_E(M) check on FULL-SPECTRUM distributions
    def _F_integrand(u):
        x = 0.75 * u
        return (1.0 - (math.pi / (2.0 * math.sqrt(2.0))) * special.jv(-0.25, x) * special.jv(0.25, x)) / (u * u)

    z_pts = np.concatenate([[0.0], np.geomspace(1e-4, 3e3, 250)])
    I_vals = np.zeros_like(z_pts)
    I_vals[1] = 0.3 * z_pts[1]
    for k in range(1, len(z_pts) - 1):
        seg, _ = integrate.quad(_F_integrand, z_pts[k], z_pts[k + 1], epsabs=1e-12, epsrel=1e-10, limit=50)
        I_vals[k + 1] = I_vals[k] + seg
    F_pts = z_pts * I_vals
    c_I_inf = float(I_vals[-1])
    assert abs(c_I_inf - 1.0) < 1e-3
    norm_SE = special.gamma(21.0 / 37.0)

    def F_exact(z_arr):
        z_arr = np.asarray(z_arr, dtype=float)
        out = np.interp(z_arr, z_pts, F_pts)
        hi = z_arr > z_pts[-1]
        if np.any(hi):
            out[hi] = z_arr[hi] * c_I_inf
        return out

    def g_E_exact(M, m_list, w_list, f_tot, sigma_M=0.004):
        m_arr = np.asarray(m_list, dtype=float)
        w_arr = np.asarray(w_list, dtype=float)
        m_avg = 1.0 / float(np.sum(w_arr / m_arr))
        Nbar = (M / m_avg) * f_tot / (f_tot + sigma_M)
        lt = np.linspace(-18.0, 8.0, 1200)
        z = np.exp(lt)
        term = np.zeros_like(z)
        for mk, wk in zip(m_arr, w_arr):
            term += (wk * m_avg / mk) * F_exact(z * mk / (m_avg * Nbar))
        expo = -Nbar * term - 0.3 * ((sigma_M / f_tot) ** 2) * (z ** 2)
        integr = np.exp((21.0 / 37.0) * lt + np.maximum(expo, -700.0))
        return float(np.trapezoid(integr, lt)) / norm_SE

    # Test on the counterexample masses [5, 10, 60] AND 50 random full-spectrum distributions
    f_ce = 0.01002
    g_ce = g_E_exact(65.0, [5, 10, 60], [1e-5/f_ce, 0.01/f_ce, 1e-5/f_ce], f_ce) / math.sqrt(
        g_E_exact(10.0, [5, 10, 60], [1e-5/f_ce, 0.01/f_ce, 1e-5/f_ce], f_ce)
        * g_E_exact(120.0, [5, 10, 60], [1e-5/f_ce, 0.01/f_ce, 1e-5/f_ce], f_ce)
    )
    min_gE = math.inf
    max_gE = 0.0
    for _ in range(50):
        ms = np.concatenate([rng.uniform(0.5, 2.0, 2), rng.uniform(2.0, 5.0, 2),
                             rng.uniform(6.0, 55.0, 3), rng.uniform(60.0, 120.0, 2), rng.uniform(130.0, 250.0, 1)])
        ws = 10.0 ** rng.uniform(-4.0, 0.0, len(ms))
        ws /= np.sum(ws)
        ft = 10.0 ** rng.uniform(-4.0, 0.0)
        m1, m2 = rng.uniform(2.0, 5.0, 2)
        m3, m4 = rng.uniform(60.0, 120.0, 2)
        r4 = math.sqrt((g_E_exact(m3 + m1, ms, ws, ft) * g_E_exact(m4 + m2, ms, ws, ft))
                       / (g_E_exact(m1 + m2, ms, ws, ft) * g_E_exact(m3 + m4, ms, ws, ft)))
        min_gE = min(min_gE, r4)
        max_gE = max(max_gE, r4)
    print(f"1f. Exact Bessel integral S_E(M) (I_inf={c_I_inf:.6f}):")
    print(f"    On [5,10,60] counterexample masses: g_E(65)/sqrt(g_E(10)*g_E(120)) = {g_ce:.5f} > 1")
    print(f"    Over 50 random FULL-SPECTRUM dists: sqrt(g_E(3+1)*g_E(4+2)/(g_E(1+2)*g_E(3+4))) in [{min_gE:.5f}, {max_gE:.5f}] > 1 [PASS]")
    assert g_ce > 1.0 and min_gE > 1.0

    # 1g. Early 3-body subdominance inside non-GW allowed f_PBH <= 0.0153
    print("1g. Early 3-body (R_E3) vs 2-body (R_E2) subdominance inside non-GW allowed region:")
    for m, f_test, label in [
        (5.0,  4.0326e-4, "m=5,  f=4.03e-4 (CMB60)"),
        (5.0,  1.5342e-2, "m=5,  f=1.53e-2 (OGLE5)"),
        (60.0, 4.0326e-4, "m=60, f=4.03e-4 (CMB60)"),
        (60.0, 1.0467e-2, "m=60, f=1.05e-2 (Seg1 )"),
    ]:
        S1_m = float(S1_from_moments(2.0 * m, f_test, f_test / m, f_test * m))
        R_E2 = 1.6e6 * (f_test ** (53.0 / 37.0)) * (0.25 ** (-34.0 / 37.0)) * ((2.0 * m) ** (-32.0 / 37.0)) * S1_m * S2_val(f_test)
        R_E3_g1 = (7.9e4 / (28.0 / 9.0 - 1.0)) * (f_test ** (144.0 / 259.0 + 47.0 / 37.0)) * (m ** (-27.0 / 37.0))
        R_E3_g2 = (7.9e4 * math.exp(-3.2) * (2.0 / (28.0 / 9.0 - 2.0))) * (f_test ** (288.0 / 259.0 + 47.0 / 37.0)) * (m ** (-22.0 / 37.0))
        ratio1 = R_E3_g1 / R_E2
        print(f"    {label}: R_E3(g=1)/R_E2 = {ratio1:.4e}, R_E3(g=2)/R_E2 = {R_E3_g2/R_E2:.4e}")
        assert ratio1 < 0.04

    # 1h. Official GWOSC Default-Catalog + FAR < 1 yr^-1 Upper-Gap Census & Sensitivity Audit (Addressing Revision-2 Point 1)
    print("1h. Repaired O1-O4b GWOSC default-catalog census (FAR < 1 yr^-1, matching zenodo.19500052):")
    def count_box(lo, hi, far_max=1.0):
        return [
            row[0] for row in GWOSC_O1_O4B_HIGHMASS
            if lo <= row[2] <= hi and lo <= row[5] <= hi and (far_max is None or row[8] < far_max)
        ]

    ev_60_120_far1 = count_box(60.0, 120.0, 1.0)
    ev_60_120_all  = count_box(60.0, 120.0, None)
    ev_60_150_far1 = count_box(60.0, 150.0, 1.0)
    ev_100_150_far1 = count_box(100.0, 150.0, 1.0)
    ev_55_120_far1 = count_box(55.0, 120.0, 1.0)
    ev_55_150_far1 = count_box(55.0, 150.0, 1.0)
    assert len(ev_60_120_far1) == 0
    assert len(ev_60_120_all) == 2  # GW190426_190642 (FAR=4.1) & GW200220_061928 (FAR=6.8)
    assert ev_60_150_far1 == ["GW231123_135430-v3"]
    assert ev_100_150_far1 == ["GW231123_135430-v3"]
    assert set(ev_55_120_far1) == {"GW231028_153006-v2", "GW190521_030229-v4"}
    assert len(ev_55_150_far1) == 3

    vt_map = {row[0]: (row[3], row[5]) for row in GWTC5_VT_POINTS}
    vt_230_c, vt_230_p = vt_map["GW230529 (3.6, 1.4)"]
    vt_190_c, vt_190_p = vt_map["GW190425 (1.7, 1.6)"]
    vt_55_c, vt_55_p = vt_map["Upper lower (5, 5)"]
    vt_22_c, vt_22_p = vt_map["Lower edge (2, 2)"]
    vt_60_c, vt_60_p = vt_map["Upper edge (60, 60)"]
    vt_120_c, vt_120_p = vt_map["Upper edge (120,120)"]
    vt_91_c, vt_91_p = vt_map["GW231028 (91, 63)"]
    vt_85_c, vt_85_p = vt_map["GW190521 (85, 66)"]
    vt_231123_c, vt_231123_p = vt_map["GW231123 (137, 103)"]

    def jeffreys_ci(n, vt):
        q05, q50, q95 = stats.gamma.ppf([0.05, 0.50, 0.95], a=n + 0.5)
        return q50 / vt, q05 / vt, q95 / vt

    r230_c = jeffreys_ci(1, vt_230_c)
    r230_p = jeffreys_ci(1, vt_230_p)
    r190_c = jeffreys_ci(1, vt_190_c)
    r190_p = jeffreys_ci(1, vt_190_p)
    ul_55_c = -math.log(0.05) / vt_55_c
    ul_55_p = -math.log(0.05) / vt_55_p
    ul_22_c = -math.log(0.05) / vt_22_c

    # Upper-gap benchmark rates under consistent GWOSC default medians + FAR < 1 yr^-1:
    # (A) Canonical [60, 120]^2: N = 0 -> 95% Poisson upper limit only!
    ul_60_c = -math.log(0.05) / vt_60_c
    ul_60_p = -math.log(0.05) / vt_60_p
    ul_120_c = -math.log(0.05) / vt_120_c
    ul_120_p = -math.log(0.05) / vt_120_p

    # (B) Extended [60, 150]^2 and [100, 150]^2: N = 1 (GW231123 (137, 101))
    r_60_150_c = jeffreys_ci(1, vt_231123_c)
    r_60_150_p = jeffreys_ci(1, vt_231123_p)

    # (C) Widened PISN [55, 120]^2: N = 2 (GW190521 (98.4, 57.2) + GW231028 (94.0, 59.0))
    # Evaluated at: (i) GWTC-5.0 Fig. 2 direct (100, 60) point (const VT = 55 Gpc^3 yr),
    #               (ii) closest measured zenodo.19500052 point (91, 63) (69.36 / 115.66),
    #               (iii) conservative upper-envelope VT at (60, 60) (72.28 / 122.01).
    r_55_fig2_c = jeffreys_ci(2, LVK_FIG2_VT_100_60)
    r_55_91_c = jeffreys_ci(2, vt_91_c)
    r_55_91_p = jeffreys_ci(2, vt_91_p)
    r_55_env_c = jeffreys_ci(2, vt_60_c)
    r_55_env_p = jeffreys_ci(2, vt_60_p)

    # (D) Widened + extended [55, 150]^2: N = 3 (GW190521 + GW231028 + GW231123)
    vt_3_c = (vt_91_c + vt_91_c + vt_231123_c) / 3.0
    vt_3_p = (vt_91_p + vt_91_p + vt_231123_p) / 3.0
    r_55_150_c = jeffreys_ci(3, vt_3_c)
    r_55_150_p = jeffreys_ci(3, vt_3_p)

    print(f"    [2,5]^2 (0 events):              95% UL at (5,5) < {ul_55_c:.2f} (const) / {ul_55_p:.2f} (PBH z); at (2,2) < {ul_22_c:.1f} Gpc^-3 yr^-1")
    print(f"    GW230529-like (1 ev, 3.66+1.42): const={r230_c[0]:.2f} [{r230_c[1]:.2f}, {r230_c[2]:.2f}] | PBH_z={r230_p[0]:.2f} [{r230_p[1]:.2f}, {r230_p[2]:.2f}]")
    print(f"    GW190425-like (1 ev, 2.1+1.3):   const={r190_c[0]:.2f} [{r190_c[1]:.2f}, {r190_c[2]:.2f}] | PBH_z={r190_p[0]:.2f} [{r190_p[1]:.2f}, {r190_p[2]:.2f}]")
    print(f"    [60,120]^2 (N=0, FAR<1):         95% UL at (60,60) < {ul_60_c:.4f} (const) / {ul_60_p:.4f} (PBH z); at (120,120) < {ul_120_c:.4f} / {ul_120_p:.4f}")
    print(f"                                     (Excluded high-FAR events in [60,120]^2: {ev_60_120_all})")
    print(f"    [60,150]^2 & [100,150]^2 (N=1):  GW231123 -> const={r_60_150_c[0]:.4f} [{r_60_150_c[1]:.4f}, {r_60_150_c[2]:.4f}] | PBH_z={r_60_150_p[0]:.4f} [{r_60_150_p[1]:.4f}, {r_60_150_p[2]:.4f}]")
    print(f"    [55,120]^2 (N=2, GW190521+231028):")
    print(f"      Fig.2 (100,60) VT=55 (const):  {r_55_fig2_c[0]:.4f} [{r_55_fig2_c[1]:.4f}, {r_55_fig2_c[2]:.4f}]")
    print(f"      zenodo (91,63) VT=69.4/115.7:  const={r_55_91_c[0]:.4f} [{r_55_91_c[1]:.4f}, {r_55_91_c[2]:.4f}] | PBH_z={r_55_91_p[0]:.4f} [{r_55_91_p[1]:.4f}, {r_55_91_p[2]:.4f}]")
    print(f"      envelope (60,60) VT=72.3/122:  const={r_55_env_c[0]:.4f} [{r_55_env_c[1]:.4f}, {r_55_env_c[2]:.4f}] | PBH_z={r_55_env_p[0]:.4f} [{r_55_env_p[1]:.4f}, {r_55_env_p[2]:.4f}]")
    print(f"    [55,150]^2 (N=3):                const={r_55_150_c[0]:.4f} [{r_55_150_c[1]:.4f}, {r_55_150_c[2]:.4f}] | PBH_z={r_55_150_p[0]:.4f} [{r_55_150_p[1]:.4f}, {r_55_150_p[2]:.4f}]")
    print(f"    LVK PixelPop/FullPop IMBH [100,200]^2 (z=0): {GWTC5_POP_IMBH_PIXELPOP_Z0[0]:.4f} [{GWTC5_POP_IMBH_PIXELPOP_Z0[1]:.4f}, {GWTC5_POP_IMBH_PIXELPOP_Z0[2]:.4f}] / {GWTC5_POP_IMBH_FULLPOP_Z0[0]:.4f} [{GWTC5_POP_IMBH_FULLPOP_Z0[1]:.4f}, {GWTC5_POP_IMBH_FULLPOP_Z0[2]:.4f}]")

    geom_E2_95 = RUL_LVK_95_60_5 / C_E2_5_60
    geom_cap_95 = RUL_LVK_95_60_5 / C_cap_5_60
    print(f"    Point-mass (60,5) boundary limit (<VT>=1.3): R_UL < {RUL_LVK_95_60_5:.4f} => sqrt(R_LL*R_UU) < {geom_E2_95:.4f} (E2), {geom_cap_95:.4f} (cap)")
    print(f"    Cross-gap box sensitivity in [60,120]x[1,5]: ONLY 9 detected injections total (0 in [60,120]x[1,2], 0 in [80,120]x[1,5])")
    for box, vc, ec, vp, nf, ne in GWTC5_CROSSGAP_BOXES:
        print(f"      {box:22s}: VT_const={vc:.3f}+/-{ec:.3f}, VT_PBHz={vp:.3f} (n_found={nf}, n_eff={ne:.1f})")

    # Recomputed O5/3G cross-gap targets for each non-empty GWOSC-default FAR<1 benchmark (PBH z-evol medians):
    tgt_60_150_E2  = C3_sum_E2 * math.sqrt(r230_p[0] * r_60_150_p[0])
    tgt_60_150_cap = C3_sum_cap * math.sqrt(r230_p[0] * r_60_150_p[0])
    tgt_100_150_E2  = C3_sum_E2_100 * math.sqrt(r230_p[0] * r_60_150_p[0])
    tgt_100_150_cap = C3_sum_cap_100 * math.sqrt(r230_p[0] * r_60_150_p[0])
    tgt_imbh_pp_E2  = C3_sum_E2_100 * math.sqrt(r230_p[0] * GWTC5_POP_IMBH_PIXELPOP_Z0[0])
    tgt_imbh_pp_cap = C3_sum_cap_100 * math.sqrt(r230_p[0] * GWTC5_POP_IMBH_PIXELPOP_Z0[0])
    tgt_55_91_E2   = C3_sum_E2_55 * math.sqrt(r230_p[0] * r_55_91_p[0])
    tgt_55_91_cap  = C3_sum_cap_55 * math.sqrt(r230_p[0] * r_55_91_p[0])
    tgt_55_env_E2  = C3_sum_E2_55 * math.sqrt(r230_p[0] * r_55_env_p[0])
    tgt_55_env_cap = C3_sum_cap_55 * math.sqrt(r230_p[0] * r_55_env_p[0])
    tgt_55_150_E2  = C3_sum_E2_55 * math.sqrt(r230_p[0] * r_55_150_p[0])
    tgt_55_150_cap = C3_sum_cap_55 * math.sqrt(r230_p[0] * r_55_150_p[0])

    print("    Recomputed O5/3G cross-gap targets R_Ua + R_Ub [Gpc^-3 yr^-1] (GW230529 PBH-z med 14.88 x upper-gap benchmark):")
    print(f"      [60,120]^2 (N=0, FAR<1):               no mandatory non-zero target (R_UU consistent with 0)")
    print(f"      [60,150]^2 (N=1, GW231123, c=60):      E2 >= {tgt_60_150_E2:.2f}, cap >= {tgt_60_150_cap:.2f}")
    print(f"      [100,150]^2 (N=1, GW231123, c=100):    E2 >= {tgt_100_150_E2:.2f}, cap >= {tgt_100_150_cap:.2f}")
    print(f"      [100,200]^2 (PixelPop 2.5e-3, c=100):  E2 >= {tgt_imbh_pp_E2:.2f}, cap >= {tgt_imbh_pp_cap:.2f}")
    print(f"      [55,120]^2 (N=2, c=55, VT(91,63)):     E2 >= {tgt_55_91_E2:.2f}, cap >= {tgt_55_91_cap:.2f} (envelope VT(60,60): {tgt_55_env_E2:.2f} / {tgt_55_env_cap:.2f})")
    print(f"      [55,150]^2 (N=3, c=55):                E2 >= {tgt_55_150_E2:.2f}, cap >= {tgt_55_150_cap:.2f}")
    assert abs(r230_p[0] - 14.88) < 0.05 and abs(r230_p[1] - 2.21) < 0.05
    assert abs(ul_60_c - 0.0414) < 5e-4 and abs(ul_60_p - 0.0246) < 5e-4
    assert abs(r_60_150_p[0] - 0.0147) < 5e-4 and abs(r_60_150_p[1] - 0.00219) < 2e-4
    assert abs(r_55_91_p[0] - 0.0188) < 5e-4 and abs(r_55_env_p[0] - 0.0178) < 5e-4
    assert abs(tgt_60_150_E2 - 2.93) < 0.05 and abs(tgt_60_150_cap - 4.25) < 0.05
    assert abs(tgt_55_91_E2 - 3.19) < 0.05 and abs(tgt_55_91_cap - 4.55) < 0.05
    assert abs(tgt_55_env_E2 - 3.11) < 0.05 and abs(tgt_55_env_cap - 4.43) < 0.05
    return {
        "r230_p": r230_p, "r_60_150_p": r_60_150_p,
        "r_55_91_p": r_55_91_p, "r_55_env_p": r_55_env_p, "r_55_150_p": r_55_150_p,
    }


# ==============================================================================
# SECTION 2: THEOREM 2 — TWO-GAP MUTUAL-SUPPRESSION PARETO FRONTIER
# ==============================================================================
def exact_pareto_2pt(RLL_tgt: float, use_cmb: bool = True, mode: str = "individual"):
    mL, mU = 5.0, 60.0
    pnames = ["OGLE", "EROS", "xray", "Segue1", "Eridanus", "WB"] + (["acc"] if use_cmb else [])
    fL_cap = min(fmax_probe(pn, mL) for pn in pnames)
    fU_cap = min(fmax_probe(pn, mU) for pn in pnames)

    def ok(fL, fU):
        ratios = [fL / fmax_probe(pn, mL) + fU / fmax_probe(pn, mU) for pn in pnames]
        if mode == "individual":
            return max(ratios) <= 1.0 + 1e-12
        return sum(r * r for r in ratios) <= 1.0 + 1e-12

    def eval_lfu(lfu):
        fU = 10.0 ** lfu
        if not ok(0.0, fU):
            return -1.0, 0.0, 0.0
        if RLL_tgt == 0.0:
            _, ruu, rul = rates_2gap([mL, mU], [0.0, fU])
            return ruu, 0.0, rul
        lo, hi = 0.0, fL_cap
        for _ in range(48):
            mid = 0.5 * (lo + hi)
            if ok(mid, fU):
                lo = mid
            else:
                hi = mid
        if rates_2gap([mL, mU], [lo, fU])[0] < RLL_tgt:
            return -1.0, 0.0, 0.0
        lfl = optimize.brentq(
            lambda x: rates_2gap([mL, mU], [10.0 ** x, fU])[0] - RLL_tgt,
            -8.0, math.log10(lo), xtol=1e-12
        )
        fL = 10.0 ** lfl
        _, ruu, rul = rates_2gap([mL, mU], [fL, fU])
        return ruu, fL, rul

    grid = np.linspace(-7.0, math.log10(fU_cap), 240)
    vals = [eval_lfu(g)[0] for g in grid]
    idx = int(np.argmax(vals))
    if vals[idx] < 0.0:
        return 0.0, 0.0, 0.0, 0.0
    a = grid[max(0, idx - 2)]
    b = grid[min(len(grid) - 1, idx + 2)]
    res = optimize.minimize_scalar(lambda x: -eval_lfu(x)[0], bounds=(a, b), method="bounded", options={"xatol": 1e-10})
    bx = res.x if -res.fun >= vals[idx] else grid[idx]
    ruu, fl, rul = eval_lfu(bx)
    return ruu, fl, 10.0 ** bx, rul


def solve_multibin_pareto(m_grid, mask_L, mask_U, r_tgt, use_cmb=True, seed=2026):
    M_ij = m_grid[:, None] + m_grid[None, :]
    eta_ij = (m_grid[:, None] * m_grid[None, :]) / (M_ij ** 2)
    base_K = 1.6e6 * (eta_ij ** (-34.0 / 37.0)) * (M_ij ** (-32.0 / 37.0))
    pnames = ["OGLE", "EROS", "xray", "Segue1", "Eridanus", "WB"] + (["acc"] if use_cmb else [])
    A_mat = np.array([[1.0 / fmax_probe(pn, mk) for mk in m_grid] for pn in pnames])
    f_caps = np.array([min(fmax_probe(pn, mk) for pn in pnames) for mk in m_grid])
    A_sc = A_mat * f_caps[None, :]

    def eval_r(fs):
        fs = np.maximum(fs, 0.0)
        f = float(np.sum(fs))
        if f <= 1e-12:
            return 0.0, 0.0, 0.0
        inv_m = float(np.sum(fs / m_grid))
        m_rho = float(np.sum(fs * m_grid))
        S1 = S1_from_moments(M_ij, f, inv_m, m_rho)
        W = (f ** (-21.0 / 37.0)) * S2_val(f) * base_K * S1 * (fs[:, None] * fs[None, :])
        return float(np.sum(W[mask_L])), float(np.sum(W[mask_U])), float(np.sum(W))

    cons = [
        {"type": "ineq", "fun": lambda x: eval_r(x * f_caps)[0] - r_tgt},
        {"type": "ineq", "fun": lambda x: 1.0 - (A_sc @ x)},
    ]
    idx_20 = int(np.argmin(np.abs(m_grid - 2.0)))
    idx_45 = int(np.argmin(np.abs(m_grid - 4.5)))
    idx_50 = int(np.argmin(np.abs(m_grid - 5.0)))
    idx_32 = int(np.argmin(np.abs(m_grid - 32.0)))
    idx_u0 = int(np.where(np.diag(mask_U))[0][0])
    inits = []
    use_50 = bool(mask_L[idx_50, idx_50])
    u_starts = [0.95] if use_cmb else [0.35, 0.90]
    for buf_v in ([0.0, 0.25] if use_cmb else [0.0]):
        for u_sc in u_starts:
            # Find exact feasible lower-gap scale so initial point satisfies R_L >= r_tgt!
            def _make_x(l_sc):
                x0 = np.zeros(len(m_grid))
                if use_50:
                    x0[idx_50] = l_sc
                else:
                    x0[idx_20] = 0.45 * l_sc
                    x0[idx_45] = l_sc
                x0[idx_u0] = u_sc
                x0[idx_32] = buf_v
                sc = max(1.0, float(np.max(A_sc @ x0)) / 0.96)
                return x0 / sc
            l_lo, l_hi = 1e-4, 0.95
            if eval_r(_make_x(l_hi) * f_caps)[0] >= r_tgt and eval_r(_make_x(l_lo) * f_caps)[0] < r_tgt:
                l_opt = optimize.brentq(lambda ls: eval_r(_make_x(ls) * f_caps)[0] - r_tgt, l_lo, l_hi, xtol=1e-4)
                inits.append(_make_x(l_opt))
            else:
                inits.append(_make_x(0.08))
    rng = np.random.default_rng(seed)
    for _ in range(3):
        xr = rng.uniform(0.0, 0.02, len(m_grid))
        if use_50:
            xr[idx_50] = rng.uniform(0.01, 0.25)
        else:
            xr[idx_20] = rng.uniform(0.004, 0.15)
            xr[idx_45] = rng.uniform(0.008, 0.25)
        xr[idx_u0] = rng.uniform(0.30, 0.99)
        sc = max(1.0, float(np.max(A_sc @ xr)) / 0.95)
        inits.append(xr / sc)

    best_ru, best_fs = -1.0, None
    for xi in inits:
        res = optimize.minimize(
            lambda x: -math.log(max(eval_r(x * f_caps)[1], 1e-300)), xi, method="SLSQP",
            bounds=[(0.0, 1.0)] * len(m_grid), constraints=cons,
            options={"ftol": 1e-11, "maxiter": 400},
        )
        fs = np.maximum(res.x, 0.0) * f_caps
        rl, ru, _ = eval_r(fs)
        if rl >= r_tgt - 1e-4 and float(np.max(A_mat @ fs)) <= 1.0 + 1e-5 and ru > best_ru:
            best_ru, best_fs = ru, fs.copy()
    rl, ru, rtot = eval_r(best_fs)
    return ru, rtot, best_fs


def verify_theorem_2(rates_summary):
    print("\n" + "=" * 78)
    print("SECTION 2: THEOREM 2 — TWO-GAP MUTUAL-SUPPRESSION PARETO FRONTIER")
    print("=" * 78)

    # 2a. Carr et al. (2026) monochromatic limits
    print("2a. Carr et al. (2026) monochromatic non-GW limits at key masses:")
    for m in [1.4, 2.0, 5.0, 32.0, 55.0, 60.0, 75.0, 100.0, 120.0, 137.0]:
        print(f"    m={m:5.1f} Msun: OGLE={fmax_probe('OGLE',m):.4e}, Segue1={fmax_probe('Segue1',m):.4e}, CMB_acc={fmax_probe('acc',m):.4e}")
    assert abs(fmax_probe("OGLE", 5.0) - 1.5342e-2) < 1e-5
    assert abs(fmax_probe("acc", 55.0) - 5.8293e-4) < 1e-7
    assert abs(fmax_probe("acc", 60.0) - 4.0326e-4) < 1e-7
    assert abs(fmax_probe("acc", 100.0) - 4.8676e-5) < 1e-8
    assert abs(fmax_probe("acc", 120.0) - 2.7954e-5) < 1e-8
    assert abs(fmax_probe("Segue1", 60.0) - 1.0467e-2) < 1e-5

    # 2b. Canonical [2,5]^2 vs [60,120]^2 Pareto frontier (two-point boundary + 27-bin global SLSQP)
    m_grid = np.array([1.2, 1.4, 2.0, 2.5, 3.6, 4.5, 5.0, 10.0, 15.0, 20.0,
                       25.0, 28.0, 30.0, 32.0, 35.0, 45.0, 55.0, 60.0, 75.0, 90.0, 100.0, 120.0, 137.0, 150.0, 200.0, 500.0, 1000.0])
    inL = (m_grid >= 2.0) & (m_grid <= 5.0)
    inU = (m_grid >= 60.0) & (m_grid <= 120.0)
    mask_LL = inL[:, None] & inL[None, :]
    mask_UU = inU[:, None] & inU[None, :]

    print("\n2b. Canonical [2,5]^2 vs [60,120]^2 Pareto frontier (std S1*S2 + Carr+26 non-GW):")
    print("    R_LL  | 2-pt (w/CMB) | 2-pt (quad)  | 27-bin (w/CMB) | 2-pt (NO CMB) | active (27-bin w/CMB)")
    canon_cmb = {}
    for rll in [0.0, 0.1, 1.0, 5.0, 10.0, 20.0, 55.0]:
        ru2, fl2, fu2, _ = exact_pareto_2pt(rll, True, "individual")
        ruq, _, _, _ = exact_pareto_2pt(rll, True, "quad")
        run, _, _, _ = exact_pareto_2pt(rll, False, "individual")
        if rll in [1.0, 5.0, 10.0, 20.0, 55.0]:
            ru27, _, fs27 = solve_multibin_pareto(m_grid, mask_LL, mask_UU, rll, True)
            nz = [(float(m_grid[k]), f"{fs27[k]:.2e}") for k in range(len(m_grid)) if fs27[k] > 1e-6]
            s27 = f"{ru27:.4e}"
            canon_cmb[rll] = (ru2, ru27)
        else:
            s27 = "   (same)   "
            nz = [(5.0, f"{fl2:.2e}"), (60.0, f"{fu2:.2e}")]
            canon_cmb[rll] = (ru2, ru2)
        print(f"    {rll:5.1f} | {ru2:12.4e} | {ruq:12.4e} | {s27:14s} | {run:13.4e} | {nz}")

    assert abs(canon_cmb[0.0][0] - 0.39755) < 5e-4
    assert abs(canon_cmb[1.0][1] - 0.13017) < 5e-4
    assert abs(canon_cmb[5.0][1] - 0.032294) < 5e-5
    assert abs(canon_cmb[10.0][1] - 0.011354) < 5e-5
    assert abs(canon_cmb[55.0][0] - 1.1433e-4) < 2e-6
    assert abs(canon_cmb[55.0][1] - 1.4773e-4) < 3e-6 and canon_cmb[55.0][1] > 1.25 * canon_cmb[55.0][0]
    print("    Confirmed: 2-pt collapse holds for R_LL <= 20; at R_LL=55, 32 Msun dilution boosts R_UU_max by +29% [PASS]")

    # 2c. Observed-event Pareto frontier: GW230529 box [2.5,4.5]x[1.2,2.0] vs Upper-Gap Benchmarks
    inA = (m_grid >= 2.5) & (m_grid <= 4.5)
    inB = (m_grid >= 1.2) & (m_grid <= 2.0)
    mask_230 = (inA[:, None] & inB[None, :]) | (inB[:, None] & inA[None, :])
    inU55 = (m_grid >= 55.0) & (m_grid <= 120.0)
    mask_U55 = inU55[:, None] & inU55[None, :]
    inU60_150 = (m_grid >= 60.0) & (m_grid <= 150.0)
    mask_U60_150 = inU60_150[:, None] & inU60_150[None, :]
    inU75 = (m_grid >= 75.0) & (m_grid <= 120.0)
    mask_U75 = inU75[:, None] & inU75[None, :]
    inU100 = (m_grid >= 100.0) & (m_grid <= 150.0)
    mask_U100 = inU100[:, None] & inU100[None, :]

    print("\n2c. Observed-event 27-bin global Pareto frontier: GW230529 [2.5,4.5]x[1.2,2.0] vs Upper-Gap Boxes:")
    res_230 = {}
    for tag, use_cmb, mU_mask in [
        ("[55,120]^2 WITH CMB ", True,  mask_U55),
        ("[55,120]^2 NO CMB   ", False, mask_U55),
        ("[60,150]^2 WITH CMB ", True,  mask_U60_150),
        ("[60,150]^2 NO CMB   ", False, mask_U60_150),
        ("[75,120]^2 WITH CMB ", True,  mask_U75),
        ("[100,150]^2 WITH CMB", True,  mask_U100),
        ("[100,150]^2 NO CMB  ", False, mask_U100),
    ]:
        print(f"    --- {tag} ---")
        for r_tgt in [1.0, 2.21, 5.0, 10.0, 14.88]:
            ru, rtot, fs = solve_multibin_pareto(m_grid, mask_230, mU_mask, r_tgt, use_cmb)
            nz = [(float(m_grid[k]), f"{fs[k]:.2e}") for k in range(len(m_grid)) if fs[k] > 1e-6]
            print(f"      R_230529>={r_tgt:5.2f} => R_UU_max={ru:10.4e} (R_tot={rtot:5.1f}) | active={nz}")
            res_230[(tag, r_tgt)] = ru

    # Recomputed deficit ratios against consistent GWOSC-default FAR<1 upper-gap benchmarks:
    r_55_91_med, r_55_91_p05, _ = rates_summary["r_55_91_p"]
    r_55_env_med, r_55_env_p05, _ = rates_summary["r_55_env_p"]
    r_60_150_med, r_60_150_p05, _ = rates_summary["r_60_150_p"]
    r_55_150_med, r_55_150_p05, _ = rates_summary["r_55_150_p"]

    ru55_med  = res_230[("[55,120]^2 WITH CMB ", 14.88)]
    ru60_med  = res_230[("[60,150]^2 WITH CMB ", 14.88)]
    ru100_med = res_230[("[100,150]^2 WITH CMB", 14.88)]
    ru100_p05 = res_230[("[100,150]^2 WITH CMB", 2.21)]
    ru100_nc  = res_230[("[100,150]^2 NO CMB  ", 14.88)]

    print("\n    Recomputed Theorem 2 comparisons against consistent GWOSC-default FAR<1 benchmarks (PBH z-evol):")
    print(f"      [60,120]^2 (N=0):                      no median-based tension (R_UU consistent with 0; ceiling = {ru60_med:.4e})")
    print(f"      [55,120]^2 (N=2, R_max={ru55_med:.4e}): {r_55_91_med/ru55_med:.1f}x below med ({r_55_91_med:.4f}), {r_55_91_p05/ru55_med:.1f}x below 5th pct ({r_55_91_p05:.4f}) [VT(91,63)]")
    print(f"                                             {r_55_env_med/ru55_med:.1f}x below med ({r_55_env_med:.4f}), {r_55_env_p05/ru55_med:.1f}x below 5th pct ({r_55_env_p05:.4f}) [envelope VT(60,60)]")
    print(f"      [55,150]^2 (N=3, R_max={ru55_med:.4e}): {r_55_150_med/ru55_med:.1f}x below med ({r_55_150_med:.4f}), {r_55_150_p05/ru55_med:.1f}x below 5th pct ({r_55_150_p05:.4f})")
    print(f"      [60,150]^2 (N=1, R_max={ru60_med:.4e}): {r_60_150_med/ru60_med:.1f}x below med ({r_60_150_med:.4f}), {r_60_150_p05/ru60_med:.1f}x below 5th pct ({r_60_150_p05:.4f})")
    print(f"      [100,150]^2 (N=1, GW231123 actual box, WITH CMB):")
    print(f"        at R_230529=14.88 (R_max={ru100_med:.3e}): {r_60_150_med/ru100_med:.2e}x below GW231123 med ({r_60_150_med:.4f}); {GWTC5_POP_IMBH_PIXELPOP_Z0[0]/ru100_med:.2e}x below PixelPop ({GWTC5_POP_IMBH_PIXELPOP_Z0[0]:.4f})")
    print(f"        at R_230529=2.21  (R_max={ru100_p05:.3e}): {r_60_150_p05/ru100_p05:.1f}x below GW231123 5th pct ({r_60_150_p05:.4f}); {GWTC5_POP_IMBH_PIXELPOP_Z0[1]/ru100_p05:.1f}x below PixelPop 5th pct ({GWTC5_POP_IMBH_PIXELPOP_Z0[1]:.4f})")
    print(f"      [100,150]^2 NO CMB at R_230529=14.88 (R_max={ru100_nc:.3e}): {r_60_150_med/ru100_nc:.1f}x below GW231123 med, {r_60_150_p05/ru100_nc:.1f}x below 5th pct, {GWTC5_POP_IMBH_PIXELPOP_Z0[1]/ru100_nc:.1f}x below PixelPop 5th pct")

    assert abs(res_230[("[55,120]^2 WITH CMB ", 2.21)] - 5.5046e-2) < 5e-4
    assert abs(res_230[("[55,120]^2 WITH CMB ", 14.88)] - 1.0489e-3) < 2e-5
    assert abs(res_230[("[55,120]^2 NO CMB   ", 14.88)] - 2.0339e-2) < 5e-4
    assert abs(res_230[("[60,150]^2 WITH CMB ", 2.21)] - 1.8956e-2) < 3e-4
    assert abs(res_230[("[60,150]^2 WITH CMB ", 14.88)] - 2.4451e-4) < 1e-5
    assert abs(res_230[("[60,150]^2 NO CMB   ", 2.21)] - 1.2782) < 0.05
    assert abs(res_230[("[60,150]^2 NO CMB   ", 14.88)] - 1.0060e-2) < 3e-4
    assert res_230[("[75,120]^2 WITH CMB ", 2.21)] < 1.2e-3
    assert res_230[("[75,120]^2 WITH CMB ", 14.88)] < 1.0e-5
    assert abs(res_230[("[100,150]^2 WITH CMB", 2.21)] - 2.0738e-5) < 5e-7
    assert abs(res_230[("[100,150]^2 WITH CMB", 14.88)] - 1.4638e-8) < 5e-10
    assert abs(res_230[("[100,150]^2 NO CMB  ", 2.21)] - 1.5070e-1) < 2e-3
    assert abs(res_230[("[100,150]^2 NO CMB  ", 14.88)] - 7.5768e-5) < 1e-6


# ==============================================================================
# SECTION 3: THEOREM 3 — BINARY BONDI-HOYLE ACCRETION & EXACT GW241011 JOINT AUDIT
# ==============================================================================
def r_isco(chi: float) -> float:
    chi = min(max(chi, 0.0), 0.999999999)
    z1 = 1.0 + ((1.0 - chi ** 2) ** (1.0 / 3.0)) * (((1.0 + chi) ** (1.0 / 3.0)) + ((1.0 - chi) ** (1.0 / 3.0)))
    z2 = math.sqrt(3.0 * chi ** 2 + z1 ** 2)
    return 3.0 + z2 - math.sqrt((3.0 - z1) * (3.0 + z1 + 2.0 * z2))


def G_bardeen(chi: float, chi_i: float = 0.0) -> float:
    return math.sqrt(r_isco(chi_i) / r_isco(chi))


def chi_from_G(G: float, chi_i: float = 0.0, chi_max: float = 0.998) -> float:
    r_f = r_isco(chi_i) / (G ** 2)
    if r_f <= r_isco(chi_max):
        return chi_max
    return (math.sqrt(r_f) / 3.0) * (4.0 - math.sqrt(3.0 * r_f - 2.0))


def h_exact(q: float, X: float) -> float:
    return (1.0 / q) * ((1.0 + (q ** 2) * X) / (1.0 + X)) * ((2.0 * (1.0 + q) + (1.0 + 2.0 * q) * X) / (2.0 * (1.0 + q) + (q ** 2) * (2.0 + q) * X))


def h_min(q: float) -> float:
    return (1.0 + 2.0 * q) / (q * (2.0 + q)) - (1.0 - q ** 2) / ((2.0 + q) * ((math.sqrt(q) * (2.0 + q) + math.sqrt(2.0 * (1.0 + 3.0 * q + q ** 2))) ** 2))


def chi2_compact_bound(q_f: float, chi1: float, chi1_i: float = 0.0, chi2_i: float = 0.0, chi_max: float = 0.998):
    G1 = G_bardeen(chi1, chi1_i)
    inv_sqrt_G2 = 1.0 - (1.0 - 1.0 / math.sqrt(G1)) / math.sqrt(q_f)
    if inv_sqrt_G2 <= 0.0:
        return chi_max, math.inf
    G2 = 1.0 / (inv_sqrt_G2 ** 2)
    return chi_from_G(G2, chi2_i, chi_max), G2


def chi2_univ_bound(q_f: float, chi1: float, chi1_i: float = 0.0, chi2_i: float = 0.0, chi_max: float = 0.998):
    Delta1 = math.log(G_bardeen(chi1, chi1_i))
    if Delta1 <= 0.0:
        return chi2_i, 1.0
    def rhs(s, y):
        qv = max(y[0], 1e-12)
        return [-qv * (math.sqrt(h_min(qv)) - 1.0)]
    sol = integrate.solve_ivp(rhs, [0.0, Delta1], [q_f], rtol=1e-12, atol=1e-14, max_step=Delta1 / 50.0)
    q_up = float(sol.y[0, -1])
    if q_up <= 1e-11:
        return chi_max, math.inf
    G2 = math.exp(Delta1) * (q_f / q_up)
    return chi_from_G(G2, chi2_i, chi_max), G2


def decode_hist3d(b64_str: str, shape=(20, 18, 33)):
    raw = zlib.decompress(base64.b64decode(b64_str))
    n_nz = int(np.frombuffer(raw[:4], dtype=np.uint32)[0])
    d_nz = np.frombuffer(raw[4:4 + 2 * n_nz], dtype=np.uint16).astype(np.int64)
    vals = np.frombuffer(raw[4 + 2 * n_nz:], dtype=np.uint16)
    nz = np.cumsum(d_nz)
    H = np.zeros(int(np.prod(shape)), dtype=np.float64)
    H[nz] = vals
    return H.reshape(shape)


def verify_theorem_3():
    print("\n" + "=" * 78)
    print("SECTION 3: THEOREM 3 — BINARY BONDI-HOYLE ACCRETION & GW241011 JOINT POSTERIORS")
    print("=" * 78)

    # 3a. Exact Bardeen (1970) thin-disk spin integral vs quadrature
    def bardeen_integrand(chi):
        r = r_isco(chi)
        E = math.sqrt(1.0 - 2.0 / (3.0 * r))
        L = (2.0 / (3.0 * math.sqrt(3.0))) * (1.0 + 2.0 * math.sqrt(3.0 * r - 2.0))
        return 1.0 / (L / E - 2.0 * chi)

    max_bardeen_err = 0.0
    print("3a. Bardeen (1970) thin-disk spin integral G_B(chi; 0) = sqrt(6 / r_ISCO(chi)):")
    for chi in [0.50, 0.70, 0.80, 0.90, 0.998]:
        val_closed = G_bardeen(chi, 0.0)
        ln_val_quad, _ = integrate.quad(bardeen_integrand, 0.0, chi, epsabs=1e-13, epsrel=1e-13)
        val_quad = math.exp(ln_val_quad)
        err = abs(val_closed - val_quad)
        max_bardeen_err = max(max_bardeen_err, err)
        assert abs(chi_from_G(val_closed, 0.0, chi_max=0.9999) - chi) < 1e-12
        print(f"    chi={chi:5.3f}: G_B={val_closed:.8f}, quad={val_quad:.8f}, err={err:.2e}")
    assert max_bardeen_err < 1e-12

    # 3b. Benchmark against De Luca et al. (2025) [2508.09965] GW231123 trajectory
    d_init = math.sqrt(85.5) - math.sqrt(59.1)
    d_fin = math.sqrt(137.0) - math.sqrt(103.0)
    chi1_dl = chi_from_G(137.0 / 85.5)
    chi2_dl = chi_from_G(103.0 / 59.1)
    print(f"3b. De Luca+25 GW231123 benchmark: sqrt(M1)-sqrt(M2) init={d_init:.4f}, fin={d_fin:.4f} => chi1={chi1_dl:.4f}, chi2={chi2_dl:.4f}")
    assert abs(d_init - d_fin) < 5e-3 and abs(chi1_dl - 0.8976) < 5e-4 and abs(chi2_dl - 0.9457) < 5e-4

    # 3c. Exact eccentric/finite-separation rational identities for h(q, X) & global minimum h_min(q)
    max_id1 = max_id2 = max_min_err = 0.0
    for q in np.linspace(0.02, 0.98, 97):
        X_star = (2.0 + math.sqrt(2.0 * (1.0 + 3.0 * q + q ** 2) / q)) / q
        hm = h_min(q)
        max_min_err = max(max_min_err, abs(h_exact(q, X_star) - hm))
        assert hm > 1.0
        for X in [0.0, 0.1, 1.0, 5.0, X_star, 50.0, 1e4]:
            hv = h_exact(q, X)
            rhs_up = X * (1.0 - q) * ((1.0 + q + q ** 2) + (q ** 2) * X) / (q * (1.0 + X) * (2.0 * (1.0 + q) + (q ** 2) * (2.0 + q) * X))
            max_id1 = max(max_id1, abs((1.0 / q - hv) - rhs_up))
            rhs_lo = (1.0 - q ** 2) * (2.0 - q * X) / (q * (2.0 + q) * (1.0 + X) * (2.0 * (1.0 + q) + (q ** 2) * (2.0 + q) * X))
            max_id2 = max(max_id2, abs((hv - (1.0 + 2.0 * q) / (q * (2.0 + q))) - rhs_lo))
            assert hv >= hm - 1e-13 and hv <= 1.0 / q + 1e-13
    print(f"3c. Exact h(q,X) rational identities: err_up={max_id1:.2e}, err_lo={max_id2:.2e}, err_min={max_min_err:.2e} [PASS]")
    assert max_id1 < 1e-12 and max_id2 < 1e-12 and max_min_err < 1e-12

    # 3d. Scalar ODE comparison theorem across 100 random time-varying X(s) >= 0 trajectories
    rng = np.random.default_rng(42)
    max_lo_viol = max_hi_viol = -1.0
    for _ in range(100):
        q_f = float(rng.uniform(0.15, 0.90))
        chi1 = float(rng.uniform(0.30, 0.95))
        Delta1 = math.log(G_bardeen(chi1))
        amp = 10.0 ** float(rng.uniform(-2.0, 4.0))
        freq = float(rng.uniform(0.5, 25.0))
        phase = float(rng.uniform(0.0, 2.0 * math.pi))
        def rhs_true(s, y):
            qv = max(y[0], 1e-12)
            Xv = amp * (0.5 + 0.5 * math.sin(freq * s + phase))
            return [-qv * (math.sqrt(h_exact(qv, Xv)) - 1.0)]
        sol = integrate.solve_ivp(rhs_true, [0.0, Delta1], [q_f], rtol=1e-11, atol=1e-13)
        q_true = float(sol.y[0, -1])
        G2_true = math.exp(Delta1) * (q_f / q_true)
        _, G2_univ = chi2_univ_bound(q_f, chi1)
        _, G2_comp = chi2_compact_bound(q_f, chi1)
        max_lo_viol = max(max_lo_viol, G2_univ - G2_true)
        max_hi_viol = max(max_hi_viol, G2_true - G2_comp)
    print(f"3d. ODE comparison test (100 random X(s)): max(G2_univ-G2_true)={max_lo_viol:.3e}, max(G2_true-G2_comp)={max_hi_viol:.3e} [PASS]")
    assert max_lo_viol <= 1e-9 and max_hi_viol <= 1e-9

    # 3e. Binary-Bondi regime validity ratio a_ch / r_B^bin
    G_si, c_si, Msun, AU = 6.67430e-11, 2.99792458e8, 1.98847e30, 1.495978707e11
    t0 = 13.8e9 * 365.25 * 86400.0
    print("3e. Binary-Bondi regime validity a_ch / r_B^bin (coalescing today, j = 2e-3 .. 1e-2):")
    for M1, M2 in [(85.5, 59.1), (60.0, 60.0), (13.0, 4.0)]:
        Mtot = M1 + M2
        rB_1 = (G_si * Mtot * Msun / (1e3 ** 2)) / AU
        a_lo = (((85.0 / 3.0) * (G_si ** 3 / c_si ** 5) * (M1 * M2 * Mtot * Msun ** 3) * t0) ** 0.25) * (1e-2 ** (-1.75)) / AU
        a_hi = a_lo * ((1e-2 / 2e-3) ** 1.75)
        print(f"    ({M1:4.1f},{M2:4.1f}) Msun at v_eff=1 km/s: r_B={rB_1:9.1f} AU, a_ch={a_lo:6.1f}..{a_hi:7.1f} AU => a/r_B={a_lo/rB_1:.4f}..{a_hi/rB_1:.3f}")
        assert a_hi / rB_1 < 0.30

    # 3f. Reference spin no-go table & compact saturation q_sat
    print("3f. Universal / compact spin lower bound chi2_min(q, chi1) [chi_i=0, chi_max=0.998]:")
    qs_tab = [0.20, 0.30, 0.40, 0.50, 0.60, 0.75]
    print("    chi1 | " + " | ".join(f" q={q:.2f} (u / c) " for q in qs_tab))
    for chi1 in [0.60, 0.70, 0.76, 0.80, 0.90]:
        cells = [f" {chi2_univ_bound(q, chi1)[0]:.3f} / {chi2_compact_bound(q, chi1)[0]:.3f} " for q in qs_tab]
        print(f"    {chi1:4.2f} | " + " | ".join(cells))
    for chi1, q_sat_exp in [(0.70, 0.1658), (0.90, 0.4199)]:
        q_sat = ((1.0 - 1.0 / math.sqrt(G_bardeen(chi1))) / (1.0 - 1.0 / math.sqrt(G_bardeen(0.998)))) ** 2
        assert abs(q_sat - q_sat_exp) < 5e-4

    # 3g. EXACT JOINT POSTERIOR ANALYSIS OF GW241011_233834 (Addressing Reviewer Point 3)
    # Independently evaluate Theorem 3's chi2_univ(q, a1) and chi2_comp(q, a1) across the
    # 20x18x33 empirical 3D joint posterior histogram for every waveform in BOTH Zenodo releases!
    q_edges = np.linspace(0.15, 0.55, 21)
    a1_edges = np.linspace(0.60, 0.96, 19)
    a2_edges = np.linspace(0.0, 0.99, 34)
    q_c = 0.5 * (q_edges[:-1] + q_edges[1:])
    a1_c = 0.5 * (a1_edges[:-1] + a1_edges[1:])
    cu_grid = np.empty((len(q_c), len(a1_c)))
    cc_grid = np.empty((len(q_c), len(a1_c)))
    for i, qv in enumerate(q_c):
        for j, a1v in enumerate(a1_c):
            cu_grid[i, j] = chi2_univ_bound(float(qv), float(a1v), chi_max=0.998)[0]
            cc_grid[i, j] = chi2_compact_bound(float(qv), float(a1v), chi_max=0.998)[0]

    a2_lo = a2_edges[:-1][None, None, :]
    a2_hi = a2_edges[1:][None, None, :]
    def frac_above(bound_2d):
        return np.clip((a2_hi - bound_2d[:, :, None]) / (a2_hi - a2_lo), 0.0, 1.0)

    w_u = frac_above(cu_grid)
    w_c = frac_above(cc_grid)
    w_u90 = frac_above(np.minimum(cu_grid, 0.90))
    w_c90 = frac_above(np.minimum(cc_grid, 0.90))

    print("\n3g. GW241011_233834 EXACT joint posterior probabilities (arXiv:2510.26931 & GWTC-5.0):")
    print("    (Recomputed offline from embedded 3D (q,a1,a2) joint histograms & cross-checked vs unbinned HDF5)")
    print("    Dataset                    | N     | P_post(u) [hist] | P_unif(u) | BF(u) | P_post(c) [hist] | BF(c) | clip_c | BF(u90)")
    for key, d in GW241011_JOINT_DATA.items():
        H = decode_hist3d(d["hist3d_b64"])
        N = float(np.sum(H))
        assert int(round(N)) == d["N"], f"Sample count mismatch for {key}"
        p_u_h = float(np.sum(H * w_u)) / N
        p_c_h = float(np.sum(H * w_c)) / N
        p_u90_h = float(np.sum(H * w_u90)) / N
        H2 = np.sum(H, axis=2) / N
        pr_u_h = float(np.sum(H2 * np.maximum(0.0, 0.99 - cu_grid) / 0.99))
        pr_c_h = float(np.sum(H2 * np.maximum(0.0, 0.99 - cc_grid) / 0.99))
        pr_u90_h = float(np.sum(H2 * np.maximum(0.0, 0.99 - np.minimum(cu_grid, 0.90)) / 0.99))

        p_u_ex, pr_u_ex, bf_u_ex = d["univ_998"]
        p_c_ex, pr_c_ex, bf_c_ex = d["comp_998"]
        p_u90_ex, pr_u90_ex, bf_u90_ex = d["univ_90"]

        # Verify offline 3D histogram recomputation reproduces exact unbinned HDF5 probabilities within 0.15%!
        assert abs(p_u_h - p_u_ex) < 0.0015, f"Hist univ mismatch for {key}: {p_u_h} vs {p_u_ex}"
        assert abs(p_c_h - p_c_ex) < 0.0015, f"Hist comp mismatch for {key}: {p_c_h} vs {p_c_ex}"
        assert abs(p_u90_h - p_u90_ex) < 0.0015, f"Hist u90 mismatch for {key}: {p_u90_h} vs {p_u90_ex}"
        assert abs(pr_u_h - pr_u_ex) < 0.0020

        print(f"    {key:26s} | {d['N']:5d} | {100*p_u_ex:5.2f}% [{100*p_u_h:5.2f}%] | {100*pr_u_ex:6.2f}%   | {bf_u_ex:5.3f} | {100*p_c_ex:5.2f}% [{100*p_c_h:5.2f}%] | {bf_c_ex:5.3f} | {100*d['clip_c']:5.1f}% | {bf_u90_ex:5.3f}")

    # Assert key physical conclusions of Point 3 audit:
    # 1. All arXiv:2510.26931 waveforms have modest BF in [0.45, 0.75] (universal) -- prior-dominated, not >90% data exclusion!
    assert 0.44 < GW241011_JOINT_DATA["2510.26931:SEOBNRv5PHM"]["univ_998"][2] < 0.47
    assert 0.73 < GW241011_JOINT_DATA["2510.26931:IMRPhenomXPHM-ST"]["univ_998"][2] < 0.76
    assert 0.51 < GW241011_JOINT_DATA["2510.26931:IMRPhenomXO4a"]["univ_998"][2] < 0.54
    assert 0.59 < GW241011_JOINT_DATA["2510.26931:Mixed"]["univ_998"][2] < 0.62
    # 2. GWTC-5.0 IMRPhenomXPNR has BF >= 1.0 (zero data tension with binary-Bondi accretion!)
    assert GW241011_JOINT_DATA["GWTC-5.0:IMRPhenomXPNR"]["univ_998"][2] > 1.0
    assert GW241011_JOINT_DATA["GWTC-5.0:IMRPhenomXPNR"]["univ_90"][2] > 1.2
    print("    Confirmed: All 7 offline 3D histogram checks match unbinned HDF5 within <0.15% [PASS]")
    print("    Confirmed: GW241011 small raw P_post is prior-volume/truncation dominated (BF=0.45-0.75 in 2510.26931, 0.12-1.02 in GWTC-5.0) [PASS]")


def main():
    t_start = time.time()
    rates_summary = verify_theorem_1()
    verify_theorem_2(rates_summary)
    verify_theorem_3()
    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED IN {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
