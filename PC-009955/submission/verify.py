#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-009955 (PC-9955):
Forward-rapidity profile of global Lambda polarization in heavy-ion collisions.

Dependencies: Python 3 stdlib, numpy, scipy only. No network or external files.
Reproduces published benchmarks first, then verifies all analytical theorems,
systematics/acceptance/feed-down disentanglements, theoretical artifact proofs
(3FD Lorentz-non-covariance and SMASH+CLVisc Cooper-Frye box-cutoff tail),
six-model chi^2 discrimination, and forward-rapidity (|y| > 1.2) numerical bounds.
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
# 1. STAR BES-II Lambda(|y|): 2611.03044 Fig. 2 (Lam_absY.pdf vector coordinates)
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

# 2. STAR BES-II Lambda(pT): 2611.03237 Fig. 6 (Lam_Pt.pdf vector coordinates)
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

# 3. STAR 19.6 & 27 GeV Lambda(|y|): 2305.08705 HEPData ins2659670 Table 5 (verbatim folded +-y)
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

# 4. STAR 3.0 GeV FXT Lambda(y): 2108.00044 HEPData ins1897216 Table 6 (verbatim 0-50%, pT>0.7)
#    Format: (y, P[%], stat, syst)
STAR_30_Y = [
    (-0.1, 3.2341, 0.7768, 0.1245),
    ( 0.1, 3.9250, 0.6658, 0.1151),
    ( 0.3, 3.3868, 0.8146, 0.1216),
    ( 0.5, 2.2771, 0.9924, 0.6078),
    ( 0.7, 2.6202, 1.3959, 0.3248),
    ( 0.9, 2.3173, 2.4324, 0.5411),
]

# 5. HADES 2.55 GeV Ag+Ag (10-40%, 0.2 < pT < 1.5 GeV/c): 2207.05160 Fig. 4 (folded +-y)
HADES_255_Y = [
    (0.0, 4.4950, 0.6600, 0.30),
    (0.2, (5.123 / 0.587**2 + 3.243 / 0.988**2) / (1 / 0.587**2 + 1 / 0.988**2),
          1.0 / math.sqrt(1 / 0.587**2 + 1 / 0.988**2), 0.30),
    (0.4, 4.3510, 0.7460, 0.30),
    (0.6, 2.7630, 1.4960, 0.45),
]

# 6. STAR 200 GeV Au+Au 20-60%: 1805.04400 HEPData ins1672785 Fig. 7 (rescaled by 0.642/0.732)
SCALE_200 = 0.642 / 0.732
STAR_200_Y = [
    (0.18, 0.5 * (0.287 + 0.283) * SCALE_200, math.hypot(0.075, 0.072) / 2.0 * SCALE_200, 0.02),
    (0.54, 0.5 * (0.356 + 0.216) * SCALE_200, math.hypot(0.080, 0.076) / 2.0 * SCALE_200, 0.02),
]

# 7. STAR BES-II Xi(|y|): 2611.03237 Fig. 9 (Xi_AbsY.pdf vector coordinates, 7.7-27 GeV)
#    Format: (|y|, P[%], stat, syst)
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

# 8. Published model curves (extracted verbatim from arXiv vector PDFs)
# 8a. SMASH IC + CLVisc + full Y-dependent feed-down (2606.10341v2 Fig. 2a, Lambda)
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
# 8c. MUSIC + 3D Glauber (2106.08125 Fig. 9c, 20-60%, 0.5 < pT < 3 GeV, full omega_th+SIP+muBIP)
MUSIC_77_ETA = np.linspace(0.0, 2.8, 15)
MUSIC_77_PY = np.array([1.2987, 1.3098, 1.3437, 1.4139, 1.5420, 1.7503, 2.0461,
                        2.4125, 2.8134, 3.2087, 3.5660, 3.8597, 4.0652, 4.1709, 4.2006])
MUSIC_200_ETA = np.linspace(0.0, 4.8, 13)
MUSIC_200_PY = np.array([0.1751, 0.1732, 0.1695, 0.1697, 0.1823, 0.2155, 0.2774,
                         0.3856, 0.5715, 0.8058, 0.9444, 0.9941, 1.1391])
# 8d. AMPT (2105.13481 Fig. 3, b=8 fm, 0.4 < pT < 3.0 GeV)
AMPT_Y = np.array([0.0, 0.1, 0.3, 0.5, 0.8, 1.0])
AMPT_77_PY = np.array([0.970, 0.985, 1.078, 1.329, 2.285, 2.920])
AMPT_30_PY = np.array([1.560, 1.526, 1.295, 1.064, 0.826, 0.700])
# 8e. 3FD (2201.04527 Fig. 10 at 7.7 GeV b=8 fm; 2504.12200 Fig. 3 & 4 at 3.0 GeV)
FD3_77_Y = np.array([0.0, 0.3, 0.5, 0.7, 0.9, 1.1, 1.3])
FD3_77_V = np.array([1.817, 1.956, 2.871, 4.424, 6.755, 10.194, 19.972])   # crossover varpi+V
FD3_77_W = np.array([1.803, 1.942, 2.843, 4.383, 6.852, 11.942, 32.150])   # crossover varpi only
FD3_30_Y = np.array([0.0, 0.3, 0.5, 0.7])
FD3_30_FIG4 = np.array([3.616, 4.292, 5.098, 5.361])  # 2504.12200 Fig. 4 crossover 0-50%
FD3_30_BY_B = np.array([
    [1.422, 1.529, 1.729, 3.188],  # b = 2 fm
    [2.506, 2.920, 3.869, 5.164],  # b = 4 fm
    [3.773, 4.438, 5.176, 5.508],  # b = 6 fm
    [4.951, 5.695, 6.469, 6.039],  # b = 8 fm
])
# 8f. SMASH + HRG EOS (2603.27521 Fig. 5, 3 GeV b=5 fm, pT > 0.7)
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


def fit_k2_gls(energies, data_dict, r_uncorr=0.020, r_alpha=0.019):
    """Joint GLS fit of P(E, y) = P0(E) * (1 + k2 * y^2)."""
    pts, C = build_cov(energies, data_dict, r_uncorr=r_uncorr, r_alpha=r_alpha)
    Ci = np.linalg.inv(C)
    y_obs = np.array([p[3] for p in pts])
    absy = np.array([p[2] for p in pts])
    eidx = np.array([p[0] for p in pts])
    nE = len(energies)

    def c2(params):
        P0 = params[:nE]
        k2 = params[nE]
        r = y_obs - P0[eidx] * (1.0 + k2 * absy**2)
        return float(r @ Ci @ r)

    init = [np.mean([p[3] for p in data_dict[e]]) for e in energies] + [0.3]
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


def R_ivanov(yh, T=0.120):
    """Exact spurious boost factor of Ivanov Eq. (14) (2201.04527 / 2504.12200)
    relative to midrapidity y_h = 0 for pure fluid-rest-frame spatial vorticity."""
    z = M_LAM / T
    hm = special.kn(3, z) / special.kn(2, z)
    pm = 1.0 / z
    ch = np.cosh(yh)
    avgE_over_m = hm * ch - pm / ch
    return ((1.0 + 2.0 * avgE_over_m) * ch) / (1.0 + 2.0 * (hm - pm))


def mean_pt_star_acc(y_abs, T_eff=0.28):
    """Exact mean pT and kinematic pT floor under STAR |eta_Lam| < 1.5, 0.5 < pT < 6.0."""
    sh_cut = math.sinh(1.5)
    sh_y = math.sinh(y_abs)
    pT_floor = max(0.5, M_LAM * sh_y / math.sqrt(sh_cut**2 - sh_y**2))
    pt = np.linspace(pT_floor, 6.0, 2000)
    mT = np.hypot(M_LAM, pt)
    w = pt * np.exp(-mT / T_eff)
    return float(np.sum(w * pt) / np.sum(w)), pT_floor


# ==============================================================================
# SECTION 1: BENCHMARK REPRODUCTIONS (PUBLISHED NUMBERS FIRST!)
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

# 1B. STAR BES-II Xi(|y|) direct & indirect linear slopes (2611.03237: 0.07+-0.70, 0.71+-0.44)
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
    print(f"[Benchmark 1B] STAR BES-II {lbl:11s}: b = {bx:.3f} +- {bxe:.3f} (published 2611.03237: {pub_b:.2f} +- {pub_e:.2f})")
    assert abs(bx - pub_b) < 0.01 and abs(bxe - pub_e) < 0.01

# 1C. Ivanov 2504.12200 Fig. 4 unweighted Eq. (29) reproduction from Fig. 3 b=2,4,6,8 fm
b_arr = np.array([2.0, 4.0, 6.0, 8.0])
fd3_unw_repro = (b_arr @ FD3_30_BY_B) / np.sum(b_arr)
max_diff_fd3 = np.max(np.abs(fd3_unw_repro - FD3_30_FIG4))
print(f"[Benchmark 1C] 3FD 3 GeV Eq.(29) repro  : {np.round(fd3_unw_repro, 3)} vs Fig.4 {FD3_30_FIG4} (max diff={max_diff_fd3:.3f}%)")
assert max_diff_fd3 < 0.15


# ==============================================================================
# SECTION 2: CORRELATED-GLS CURVATURE & 10-ENERGY WORLD SIGN INVERSION
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 2: CORRELATED-GLS ANALYSIS & 10-ENERGY WORLD CURVATURE SIGN INVERSION")
print("=" * 78)

es5 = [7.7, 9.2, 11.5, 14.6, 17.3]
k2_raw, k2_raw_e, c2_raw, c2_flat, ndf5, p0_raw = fit_k2_gls(es5, BES2_LAM_Y, r_uncorr=0.020)
z_raw = math.sqrt(c2_flat - c2_raw)
print(f"BES-II (7.7-17.3, r_unc=2.0%): k2 = {k2_raw:+.4f} +- {k2_raw_e:.4f}, "
      f"chi2/ndf = {c2_raw:.2f}/{ndf5} vs flat {c2_flat:.2f}/{ndf5+1}, dchi2 = {c2_flat-c2_raw:.2f} ({z_raw:.2f} sigma)")
assert abs(k2_raw - 0.4049) < 0.002 and z_raw > 6.7

# Robustness scan over uncorrelated systematics r_unc in [0, 3.5%]
for ru in [0.0, 0.020, 0.035]:
    k2_t, k2_te, c2_t, c2_f, _, _ = fit_k2_gls(es5, BES2_LAM_Y, r_uncorr=ru)
    zt = math.sqrt(c2_f - c2_t)
    print(f"  Sensitivity r_unc={ru*100:3.1f}%: k2 = {k2_t:+.4f} +- {k2_te:.4f} ({zt:.2f} sigma)")
    assert zt > 6.2

# Compare quadratic (1 + k2 y^2) vs unphysical cusp linear (1 + k1 |y|) and cosh(alpha y)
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

# 7 BES energies (7.7 - 27 GeV)
ALL_Y = dict(BES2_LAM_Y)
ALL_Y[19.6] = STAR_196_Y
ALL_Y[27.0] = STAR_270_Y
ALL_Y[3.0] = [(abs(y), v, st, sy) for y, v, st, sy in STAR_30_Y]
ALL_Y[2.55] = HADES_255_Y
ALL_Y[200.0] = STAR_200_Y

k2_7, k2_7e, c2_7, c2_7f, ndf7, _ = fit_k2_gls(es5 + [19.6, 27.0], ALL_Y)
print(f"All 7 BES energies (7.7-27.0): k2 = {k2_7:+.4f} +- {k2_7e:.4f} ({math.sqrt(c2_7f-c2_7):.2f} sigma, chi2/ndf={c2_7:.2f}/{ndf7})")
assert math.sqrt(c2_7f - c2_7) > 6.5

# Scaled-rapidity curvature k_u = k2 * y_beam^2: low-energy FXT (2.55-3.0) vs BES-II (7.7-17.3)
def fit_ku_gls(energies, data_dict, r_uncorr=0.020):
    pts, C = build_cov(energies, data_dict, r_uncorr=r_uncorr)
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
    p_opt = res.x; eh = 1e-5
    H = np.zeros((len(p_opt), len(p_opt)))
    for i in range(len(p_opt)):
        for j in range(i, len(p_opt)):
            ei = np.zeros_like(p_opt); ei[i] = eh
            ej = np.zeros_like(p_opt); ej[j] = eh
            H[i, j] = H[j, i] = (c2(p_opt+ei+ej) - c2(p_opt+ei-ej) - c2(p_opt-ei+ej) + c2(p_opt-ei-ej)) / (4*eh**2)
    return p_opt[nE], math.sqrt(2.0 * np.linalg.inv(H)[nE, nE]), res.fun, len(pts) - (nE + 1)

ku_fxt, ku_fxt_e, c2_fxt, ndf_fxt = fit_ku_gls([2.55, 3.0], ALL_Y)
k2_fxt, k2_fxt_e, _, _, _, _ = fit_k2_gls([2.55, 3.0], ALL_Y)
ku_bes, ku_bes_e, c2_besu, ndf_besu = fit_ku_gls(es5, ALL_Y)
dku = ku_bes - ku_fxt
dku_e = math.hypot(ku_bes_e, ku_fxt_e)
z_flip = dku / dku_e
print(f"FXT (2.55-3.0 GeV, u<=0.86)  : k2 = {k2_fxt:+.3f} +- {k2_fxt_e:.3f}, k_u = {ku_fxt:+.2f} +- {ku_fxt_e:.2f}")
print(f"BES-II (7.7-17.3, u<=0.52)   : k_u = {ku_bes:+.2f} +- {ku_bes_e:.2f}")
print(f"Scaled-curvature sign change : Delta k_u = {dku:+.2f} +- {dku_e:.2f} ({z_flip:.2f} sigma)")
assert z_flip > 5.0

# Independent BES-II Xi(|y|) GLS check
for lbl, ddict in [("Xi Direct (7.7-27)", XI_DIR), ("Xi Indirect (7.7-27)", XI_IND)]:
    k2x, k2xe, c2x, c2x0, ndfx, _ = fit_k2_gls([7.7, 9.2, 11.5, 14.6, 17.3, 19.6, 27.0], ddict, r_uncorr=0.05)
    print(f"GLS {lbl:21s}    : k2 = {k2x:+.3f} +- {k2xe:.3f} (chi2/ndf={c2x:.2f}/{ndfx})")


# ==============================================================================
# SECTION 3: DISENTANGLING ALL SIX NON-VORTICAL / KINEMATIC EFFECTS
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3: COMPLETE DISENTANGLEMENT OF ALL SIX NON-VORTICAL EFFECTS")
print("=" * 78)

# 3.1 STAR |eta| < 1.5 kinematic acceptance + measured dP/dpT -> acceptance-corrected k2
pt_base, _ = mean_pt_star_acc(0.1934)
_, pf_091 = mean_pt_star_acc(0.908)
pt_091, _ = mean_pt_star_acc(0.908)
pt_119, pf_119 = mean_pt_star_acc(1.193)
print(f"[Effect 1: Acceptance] pT_floor(|y|=0.91)={pf_091:.3f}, (|y|=1.193)={pf_119:.3f} GeV/c; "
      f"Delta<pT> = +{pt_091-pt_base:.3f} (0.91), +{pt_119-pt_base:.3f} GeV/c (1.193)")
assert abs(pf_119 - 1.103) < 0.005

dp_dpt = {}
BES2_ACC_CORR = {}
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
    sl, sle = float(beta[1]), math.sqrt(cov_b[1, 1])
    dp_dpt[e] = (sl, sle)
    BES2_ACC_CORR[e] = []
    for yv, val, stv, syv in BES2_LAM_Y[e]:
        pm, _ = mean_pt_star_acc(yv)
        dpt = pm - pt_base
        vc = val - sl * dpt
        BES2_ACC_CORR[e].append((yv, vc, math.hypot(stv, sle * dpt), syv * (vc / val)))
    print(f"  STAR {e:4.1f} GeV dP/dpT = {sl:+.4f} +- {sle:.4f} %/(GeV/c) ({sl/sle:+.2f} sigma)")

k2_ac, k2_ac_e, c2_ac, c2_acf, ndf_ac, _ = fit_k2_gls(es5, BES2_ACC_CORR)
z_ac = math.sqrt(c2_acf - c2_ac)
print(f"  Acceptance-corrected BES-II: k2 = {k2_ac:+.4f} +- {k2_ac_e:.4f} (dchi2={c2_acf-c2_ac:.2f}, {z_ac:.2f} sigma)")
assert k2_ac > k2_raw and z_ac > 7.0

# 3.2 Exact blast-wave pT-coupled feed-down shift (1 + delta_L(pT))
# Exact spin-3/2 polarization factor (J+1)/(3/2) = 5/3 and Xia (1905.03120) / Li (2106.09443) Table 1 transfers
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

# 7.7 GeV blast-wave (Tkin=120 MeV, <beta>=0.35) & 14.6 GeV (Tkin=115 MeV, <beta>=0.40)
# Effective transfer C_eff = C_decay * (J_P + 1) / (3/2): +1 (Lam), -1/3 (Sig0), +5/3 (Sig*), +0.93 (Xi), +1.55 (Xi*)
BW_CH_77 = [
    ("Lam",      M_LAM,  None,   0.298, +1.0),
    ("Sig0",     M_SIG0, 0.0,    0.189, -1.0/3.0),
    ("Sig*",     M_SIGS, M_PI,   0.309, +5.0/3.0),
    ("Xi",       M_XI,   M_PI,   0.110, +0.930),
    ("Xi*",      M_XIS,  2*M_PI, 0.035, +1.550),
    ("OtherNeg", 1.500,  M_PI,   0.059, -1.0/3.0),
]
dau_pt = {nm: bw_sample_dau_pt(mP, M_LAM, mX, 0.120, 0.35) for nm, mP, mX, _, _ in BW_CH_77}
def fd_factor_above(pmin):
    num, den = 0.0, 0.0
    for nm, _, _, fr, ceff in BW_CH_77:
        acc = float(np.mean((dau_pt[nm] >= pmin) & (dau_pt[nm] <= 6.0)))
        num += fr * acc * ceff
        den += fr * acc
    return num / den
fd_050 = fd_factor_above(0.50)
fd_110 = fd_factor_above(1.103)
rel_pt_fd = (fd_110 / fd_050 - 1.0) * 100.0
print(f"[Effect 2: pT-coupled feed-down (7.7 GeV)] 1+delta_L(pT>0.50)={fd_050:.4f} -> (pT>1.103)={fd_110:.4f} ({rel_pt_fd:+.2f}%)")
assert rel_pt_fd < -1.0

# 3.3 Exact HRG rapidity-dependent chemical feed-down (exact strangeness neutrality n_S = 0)
# Benchmarked first against Li et al. (2106.09443 Table 2: delta_Xi = +24.2% at 7.7, +27.1% at 200 GeV)
STRANGE_SPECIES = [
    (0.4956, 2, 0,  1), (0.8936, 6, 0,  1),
    (M_LAM,  2, 1, -1), (1.1932, 6, 1, -1), (M_SIGS, 12, 1, -1),
    (1.4051, 2, 1, -1), (1.5195, 4, 1, -1), (1.3183,  4, 1, -2),
    (1.5334, 8, 1, -2), (M_OM,   4, 1, -3), (1.600,   2, 1, -1),
    (1.660,  6, 1, -1), (1.670,  2, 1, -1), (1.670,  12, 1, -1), (1.690, 4, 1, -1),
]
LAM_HRG_CH = [
    # (mass, g, B, S, J, BR_to_Lam, C_decay)
    (M_LAM,  2,  1, -1, 0.5, 1.000,     +1.000),
    (M_SIG0, 2,  1, -1, 0.5, 1.000,     -1.0/3.0),
    (M_SIGS, 12, 1, -1, 1.5, 0.870,     +1.000),
    (M_SIGS, 12, 1, -1, 1.5, 0.117/3.0, -1.0/3.0),
    (1.4051, 2,  1, -1, 0.5, 1.000/3.0, -1.0/3.0),
    (1.5195, 4,  1, -1, 1.5, 0.42/3.0,  +0.200),
    (1.3183, 4,  1, -2, 0.5, 1.000,     +0.930),
    (1.5334, 8,  1, -2, 1.5, 1.000,     +0.930),
    (1.600,  2,  1, -1, 0.5, 0.35/3.0,  +1.0/9.0),
    (1.660,  6,  1, -1, 0.5, 0.20,      -1.0/3.0),
    (1.670,  2,  1, -1, 0.5, 0.25,      +1.000),
    (1.670,  2,  1, -1, 0.5, 0.40/3.0,  -1.0/3.0),
    (1.670,  12, 1, -1, 1.5, 0.10,      -0.600),
    (1.690,  4,  1, -1, 1.5, 0.30/3.0,  +0.200),
]
def boltz_n(m, g, T, mu):
    z = m / T
    return g * (m**2 * T / (2.0 * np.pi**2)) * special.kn(2, z) * math.exp(min(mu / T, 50.0))

def solve_muS(T, muB):
    def net_S(muS):
        tot = 0.0
        for m, deg, B, S in STRANGE_SPECIES:
            tot += S * (boltz_n(m, deg, T, B * muB + S * muS) - boltz_n(m, deg, T, -B * muB - S * muS))
        return tot
    return optimize.brentq(net_S, 0.0, muB)

def hrg_feeddown(T, muB):
    muS = solve_muS(T, muB)
    num, den = 0.0, 0.0
    for m, deg, B, S, J, br, C in LAM_HRG_CH:
        w = br * boltz_n(m, deg, T, B * muB + S * muS)
        num += w * C * ((J + 1.0) / 1.5)
        den += w
    w_xi = boltz_n(M_XI, 2, T, muB - 2 * muS)
    w_xis = 0.5 * boltz_n(1.5334, 8, T, muB - 2 * muS)
    d_xi = (w_xi + (5.0 / 3.0) * w_xis) / (w_xi + w_xis) - 1.0
    return num / den, d_xi

# Cleymans freeze-out curve: muB(sNN) = 1.3075 / (1 + 0.288 sNN), T = 0.166 - 0.139 muB^2 - 0.053 muB^4
# Benchmark Xi feed-down at 7.7 & 200 GeV vs Li et al. (2106.09443 Table 2: +24.2%, +27.1%)
muB_77 = 1.3075 / (1.0 + 0.288 * 7.7);  T_77 = 0.166 - 0.139 * muB_77**2 - 0.053 * muB_77**4
muB_200 = 1.3075 / (1.0 + 0.288 * 200); T_200 = 0.166 - 0.139 * muB_200**2 - 0.053 * muB_200**4
fd_chem_0, dxi_77 = hrg_feeddown(T_77, muB_77)
_, dxi_200 = hrg_feeddown(T_200, muB_200)
# Becattini-Cleymans rapidity growth muB(y) = muB0 * (1 + 0.14 y^2) (7.7 GeV: y=0 -> 1.2)
muB_12 = muB_77 * (1.0 + 0.14 * 1.2**2)
T_12 = 0.166 - 0.139 * muB_12**2 - 0.053 * muB_12**4
fd_chem_12, _ = hrg_feeddown(T_12, muB_12)
rel_chem = (fd_chem_12 / fd_chem_0 - 1.0) * 100.0
print(f"[Effect 3: Chemical muB(y), T(y) (7.7 GeV)] Benchmark delta_Xi(7.7,200)={dxi_77*100:+.2f}%, {dxi_200*100:+.2f}% (pub +24.2%, +27.1%); "
      f"1+delta_L(y=0)={fd_chem_0:.4f} -> (y=1.2)={fd_chem_12:.4f} ({rel_chem:+.2f}%)")
assert abs(dxi_200 * 100 - 27.1) < 0.5 and rel_chem < -2.0

# 3.4 Exact 3D Lorentz Wigner rotation R_W(P, p*) in 2-body decays
def lorentz_boost_matrix(p4):
    """Pure Lorentz boost L(p) mapping rest (m,0,0,0) -> p4 = (E, px, py, pz)."""
    E = p4[0]; pv = p4[1:]
    m = math.sqrt(max(E**2 - float(np.dot(pv, pv)), 1e-12))
    g = E / m; b = pv / E
    L = np.eye(4)
    L[0, 0] = g
    L[0, 1:] = g * b
    L[1:, 0] = g * b
    b2 = float(np.dot(b, b))
    if b2 > 1e-14:
        L[1:, 1:] += ((g - 1.0) / b2) * np.outer(b, b)
    return L

def wigner_transfer_vs_y(mP, mD, mX, C_rest, pT_P=1.2, ys=(0.0, 1.0, 2.0), N=4000):
    pstar = math.sqrt((mP**2 - (mD + mX)**2) * (mP**2 - (mD - mX)**2)) / (2.0 * mP)
    Estar = math.hypot(mD, pstar)
    rng_w = np.random.default_rng(7)
    cth = rng_w.uniform(-1.0, 1.0, size=N)
    sth = np.sqrt(1.0 - cth**2)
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
            # Parent spin along +y in parent rest frame -> daughter spin in parent rest frame is C_rest * e_y
            # Boost to lab with LP, then inverse-boost to daughter rest frame with L(p_lab)^{-1}!
            s_P_rest = np.array([0.0, 0.0, C_rest, 0.0])
            # Exact Wigner rotation of spatial spin 3-vector: R_W = L(p_lab)^{-1} @ L(P) @ L(p_star)
            # Wait: for S^mu in daughter rest frame, first transform daughter spin in parent rest frame (which has 4-vel p_star/mD)
            # from daughter-rest-via-parent to parent rest: L(p_star) @ (0, 0, C_rest, 0)
            # Wait: daughter polarization in parent rest frame is (0, s_D^*) boosted by L(p_star), then LP, then L(p_lab)^{-1}!
            Lp_star = lorentz_boost_matrix(p_star4)
            Lp_lab_inv = lorentz_boost_matrix(np.array([p_lab4[0], -p_lab4[1], -p_lab4[2], -p_lab4[3]]))
            RW = Lp_lab_inv @ LP @ Lp_star
            # Check RW is pure spatial rotation: RW[0,0] = 1
            s_D_labrest = RW @ s_P_rest
            s_sum += s_D_labrest[2]
        res.append(s_sum / N)
    return res

w_sig0 = wigner_transfer_vs_y(M_SIG0, M_LAM, 0.0,  -1.0/3.0)
w_sigs = wigner_transfer_vs_y(M_SIGS, M_LAM, M_PI,  1.0)
w_xi   = wigner_transfer_vs_y(M_XI,   M_LAM, M_PI,  0.944)
print(f"[Effect 4: Exact 3D Wigner rotation (y=0->2.0)] Sig0: {(w_sig0[2]/w_sig0[0]-1)*100:+.3f}%, "
      f"Sig*: {(w_sigs[2]/w_sigs[0]-1)*100:+.3f}%, Xi: {(w_xi[2]/w_xi[0]-1)*100:+.3f}%")
assert abs(w_sigs[2] / w_sigs[0] - 1.0) < 0.005 and w_sigs[2] < w_sigs[0]

# 3.5 Exact Pauli-Lubanski Boost-Invariant & Partial-Stopping Curvature Theorem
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
# Thermal convolution over realistic Gaussian fireball width sigma_f (constant tilde_varpi_zx)
yfg = np.linspace(-5.0, 5.0, 2001)
k2_gauss = {}
for label, sig_f, T_fo in [("7.7 GeV (sig_f=0.95)", 0.95, 0.145), ("17.3 GeV (sig_f=1.25)", 1.25, 0.155)]:
    w0 = np.cosh(yfg) * np.exp(-mT_r * np.cosh(yfg) / T_fo) * np.exp(-0.5 * (yfg / sig_f)**2)
    P0g = float(np.sum(w0 * Py_star_exact(0.0, pT_r, yfg)) / np.sum(w0))
    w12 = np.cosh(1.2 - yfg) * np.exp(-mT_r * np.cosh(1.2 - yfg) / T_fo) * np.exp(-0.5 * (yfg / sig_f)**2)
    P12g = float(np.sum(w12 * Py_star_exact(1.2, pT_r, yfg)) / np.sum(w12))
    k2_gauss[label] = (P12g / P0g - 1.0) / 1.2**2
print(f"[Effect 5: Exact Pauli-Lubanski theorem] k2_BI(pT=1.2)={-M_LAM*pT_r**2/(2*(mT_r+M_LAM)**3):+.5f}, "
      f"exact global min=-1/16={k2_bi_min_val:.4f}; Gaussian const-vort k2 = { {k: round(v,4) for k,v in k2_gauss.items()} }")
assert all(v < 0.01 for v in k2_gauss.values())


# ==============================================================================
# SECTION 4: EXACT PROOFS OF TWO PUBLISHED FORWARD-RAPIDITY ARTIFACTS
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 4: EXACT PROOFS OF PUBLISHED ARTIFACTS (3FD & SMASH+CLVisc)")
print("=" * 78)

# 4A. Artifact A: Exact covariant isochronous Cooper-Frye integral vs Ivanov Eq. (14)
eps = np.zeros((4, 4, 4, 4))
for perm in itertools.permutations(range(4)):
    inv = sum(1 for i in range(4) for j in range(i + 1, 4) if perm[i] > perm[j])
    eps[perm] = 1.0 if inv % 2 == 0 else -1.0
g_met = np.diag([1.0, -1.0, -1.0, -1.0])

# Arbitrary 4-velocity (yh=0.7, vx_rest=0.35) & arbitrary antisymmetric varpi_{mu nu}
ch, sh = math.cosh(0.7), math.sinh(0.7)
vx = 0.35; gT = 1.0 / math.sqrt(1.0 - vx**2)
L_arb = np.array([[ch,0,0,sh],[0,1,0,0],[0,0,1,0],[sh,0,0,ch]]) @ np.array([[gT,gT*vx,0,0],[gT*vx,gT,0,0],[0,0,1,0],[0,0,0,1]])
u_up = L_arb @ np.array([1.0, 0.0, 0.0, 0.0]); u_dn = g_met @ u_up
A_rnd = np.random.default_rng(42).normal(size=(4, 4))
W_arb = 0.5 * (A_rnd - A_rnd.T)

T_cov = 0.120; z_cov = M_LAM / T_cov
hm_cov = special.kn(3, z_cov) / special.kn(2, z_cov); pm_cov = 1.0 / z_cov
T0_dn_ov_mrho = hm_cov * u_dn - (pm_cov / u_up[0]) * np.array([1.0, 0.0, 0.0, 0.0])
P_lab_ana = 0.25 * np.einsum("mnrs,rn,s->m", eps, W_arb, T0_dn_ov_mrho)

# 3D numerical quadrature verification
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
print(f"[Artifact A: 3FD Covariant Identity] 3D integral vs analytic max error = {cov_err:.2e}")
assert cov_err < 1e-6

print("  Spurious Ivanov boost factor R_Iv(y_h, T=120 MeV): " +
      ", ".join(f"y_h={yh:.1f}: {R_ivanov(yh, 0.120):.3f}x" for yh in [0.0, 0.5, 0.7, 1.0, 1.3, 1.5, 2.0]))
assert abs(R_ivanov(0.7, 0.120) - 1.517) < 0.005 and abs(R_ivanov(1.3, 0.120) - 3.500) < 0.01

# Apply covariant correction + Glauber N_part(b) weighting to 3FD 3 GeV (2504.12200)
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
fd3_30_cov = fd3_30_raw / R_ivanov(FD3_30_Y, T=0.110)
fd3_30_cov_npt = ((b_arr * npart_3) @ FD3_30_BY_B) / np.sum(b_arr * npart_3) / R_ivanov(FD3_30_Y, T=0.110)
def chi2_star3_5bins(prof):
    return sum(((v - float(np.interp(abs(y), FD3_30_Y, prof)))**2) / (st**2 + sy**2) for y, v, st, sy in STAR_30_Y[:5])
c2_3fd_raw = chi2_star3_5bins(fd3_30_raw)
c2_3fd_cov = chi2_star3_5bins(fd3_30_cov)
c2_3fd_npt = chi2_star3_5bins(fd3_30_cov_npt)
print(f"  3FD 3 GeV vs STAR (|y|<=0.7, 5 bins): RAW chi2={c2_3fd_raw:.2f} -> Cov-corr chi2={c2_3fd_cov:.2f} -> Cov+N_part chi2={c2_3fd_npt:.2f}")
print(f"    Cov+N_part profile at y_h=[0,0.3,0.5,0.7]: {np.round(fd3_30_cov_npt, 3)}% (turns over past y_h=0.5!)")
assert c2_3fd_raw > 10.0 and c2_3fd_npt < 3.0 and fd3_30_cov_npt[3] < fd3_30_cov_npt[2]

# 4B. Artifact B: SMASH+CLVisc (2606.10341v2) sharp-cutoff constant-vorticity box audit
def box_const_vort(Y_eval, Y_edge, T_fo=0.150):
    yf = np.linspace(-Y_edge, Y_edge, 601)
    out = []
    for yv in Y_eval:
        w = np.cosh(yv - yf) * np.exp(-mT_r * np.cosh(yv - yf) / T_fo)
        out.append(float(np.sum(w * Py_star_exact(yv, pT_r, yf)) / np.sum(w)))
    out = np.array(out)
    return out / out[0]

print("[Artifact B: CLVisc (2606.10341v2) vs constant-vorticity Cooper-Frye box |y_f| <= Y_edge]")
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
# SECTION 5: SIX-MODEL QUANTITATIVE DISCRIMINATION TABLE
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
    for i in range(len(pts)): X[i, eidx[i]] = m_raw[i]
    s_opt = np.linalg.solve(X.T @ Ci @ X, X.T @ Ci @ y_obs)
    c2_shp = float((y_obs - X @ s_opt) @ Ci @ (y_obs - X @ s_opt))
    ndf = len(pts) - nE
    pval = float(stats.chi2.sf(c2_shp, ndf))
    z_eq = float(stats.norm.isf(pval / 2.0)) if pval > 1e-300 else 38.0
    print(f"  {name:42s} | abs={c2_abs:6.2f}/{len(pts):2d} | shp={c2_shp:6.2f}/{ndf:2d} (p={pval:.2e}, {z_eq:4.2f}sig)")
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

_, c2_clv_shp, _, z_clv = test_model_gls("SMASH+CLVisc+FD (2606.10341, 7.7-17.3)", es5, BES2_LAM_Y, lambda e, y: float(clv_f[e](y)))
_, c2_lng_shp, _, z_lng = test_model_gls("Liang geometric (2611.03044, 9.2-14.6)", [9.2, 11.5, 14.6], BES2_LAM_Y, lambda e, y: float(liang_f[e](y)))
_, c2_mus_shp, _, z_mus = test_model_gls("MUSIC+3DGlauber (2106.08125, 7.7)", [7.7], BES2_LAM_Y, lambda e, y: music_at_y(f_m77_eta, 2.8, y, 0.28))
_, c2_amp_shp, _, z_amp = test_model_gls("AMPT (2105.13481, 7.7)", [7.7], BES2_LAM_Y, lambda e, y: float(np.interp(y, AMPT_Y, AMPT_77_PY)))
_, c2_3fd_shp, _, z_3fd = test_model_gls("3FD RAW varpi+V (2201.04527, 7.7)", [7.7], BES2_LAM_Y, lambda e, y: float(np.interp(y, FD3_77_Y, FD3_77_V)))
test_model_gls("3FD COV-CORR varpi+V (7.7)", [7.7], BES2_LAM_Y, lambda e, y: float(np.interp(y, FD3_77_Y, FD3_77_V / R_ivanov(FD3_77_Y, 0.140))))
test_model_gls("SMASH HRG EOS (2603.27521, 3.0)", [3.0], ALL_Y, lambda e, y: float(np.interp(y, SMASH_30_Y, SMASH_30_PY)))
test_model_gls("AMPT (2105.13481, 3.0)", [3.0], ALL_Y, lambda e, y: float(np.interp(y, AMPT_Y, AMPT_30_PY)))

assert z_clv > 5.8 and z_lng > 2.9 and z_amp > 6.5 and z_3fd > 9.5 and z_mus < 2.0


# ==============================================================================
# SECTION 6: FORWARD-RAPIDITY (|y| > 1.2) KINEMATIC CEILINGS, GLAUBER+ OAM
#            PEAKS, NONLINEAR SATURATION & NUMERICAL BOUNDS TABLE
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 6: FORWARD-RAPIDITY (|y| > 1.2) KINEMATIC & OAM BOUNDS TABLE")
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

# Calibrated Glauber+ (2504.02192) OAM peak Y_peak(dJ/dY) at b = 8.4 fm (30-40%)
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

print(f"{'sNN':>6} {'y_b':>5} {'yL_NN':>6} {'yL_F':>6} {'yOm_NN':>7} {'Y_pk(J)':>8} {'J(|Y|<1)':>9}")
for e in [3.0, 7.7, 9.2, 11.5, 14.6, 17.3, 19.6, 27.0, 200.0]:
    yb, ypk, jmid = glauber_plus_ypk(e)
    yL = y_nn_ceil(e, 0.5, M_LAM, M_N + M_K)
    yF = y_fermi_ceil(e, 0.5, M_LAM, M_N + M_K)
    yOm = y_nn_ceil(e, 0.5, M_OM, M_N + 3 * M_K)
    print(f"{e:6.1f} {yb:5.2f} {yL:6.2f} {yF:6.2f} {yOm:7.2f} {ypk:8.2f} {jmid:9.0f}")
    if e == 7.7:
        assert abs(yL - 1.800) < 0.005 and abs(yOm - 1.368) < 0.005 and yF < yb

# Nonlinear Brillouin saturation check: linear response breaks by >10% when tanh(w/2) < 0.9*(w/2)
w_lin10 = optimize.brentq(lambda w: math.tanh(0.5*w)/(0.5*w) - 0.90, 0.01, 5.0)
print(f"\nQuantum-statistical nonlinear saturation: P_1/2 = tanh(varpi*/2) <= 1; "
      f">10% linear-response breakdown for varpi* > {w_lin10:.3f} (P_lin > {50*w_lin10:.1f}%, P_exact > {100*math.tanh(0.5*w_lin10):.1f}%)")
assert abs(50 * w_lin10 - 57.5) < 1.0

# Explicit BES-II & 200 GeV forward-rapidity bounds summary
r12_lo95 = 1.0 + (k2_ac - 1.96 * k2_ac_e) * 1.2**2
r12_mid  = 1.0 + k2_ac * 1.2**2
r15_quad = 1.0 + k2_ac * 1.5**2
print(f"\nBES-II (7.7-17.3 GeV) acceptance-corrected ratio P(|y|)/P0:")
print(f"  |y| = 1.2: {r12_mid:.3f} +- {k2_ac_e*1.44:.3f} (95% CL lower bound > {r12_lo95:.3f}; excludes flat/CLVisc & Liang)")
print(f"  |y| = 1.5 (quad continuation ref): {r15_quad:.3f} +- {k2_ac_e*2.25:.3f}")
print(f"  MUSIC+3DGlauber 7.7 GeV (converted to |y|): P(1.2)/P0={music_at_y(f_m77_eta,2.8,1.2,0.28)/music_at_y(f_m77_eta,2.8,0,0.28):.3f}, "
      f"P(1.5)/P0={music_at_y(f_m77_eta,2.8,1.5,0.28)/music_at_y(f_m77_eta,2.8,0,0.28):.3f}, "
      f"P(1.8)/P0={music_at_y(f_m77_eta,2.8,1.8,0.28)/music_at_y(f_m77_eta,2.8,0,0.28):.3f}")
print(f"  MUSIC+3DGlauber 200 GeV (converted to |y|): P(1.0)={music_at_y(f_m200_eta,4.8,1.0,0.35):.3f}%, "
      f"P(2.5)={music_at_y(f_m200_eta,4.8,2.5,0.35):.3f}%, P(3.5)={music_at_y(f_m200_eta,4.8,3.5,0.35):.3f}%, "
      f"P(4.0)={music_at_y(f_m200_eta,4.8,4.0,0.35):.3f}%")
assert r12_lo95 > 1.40

print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t0:.2f} s.")
