#!/usr/bin/env python3
"""
Verification script for PC-000559 (PC-559, Revision Round 2):
Mobile gapless spin excitations in the organic insulator beta'-EtMe3Sb[Pd(dmit)2]2.

Self-contained (Python 3 stdlib + numpy + scipy only; no network, no external files).
Reproduces and asserts every theorem, analytical formula, numerical integral,
geometry-specific specular phonon audit (Samples A, B, C, D), convex monotone-l(omega)
bound, 2D two-temperature / 4-field FEM PDE, and dataset audit reported in
SOLUTION.md and CHANGES.md.
"""

import time
import numpy as np
from scipy import integrate, optimize, sparse, special, stats
from scipy.interpolate import CubicSpline
from scipy.sparse.linalg import spsolve

# ==============================================================================
# PHYSICAL CONSTANTS & PUBLISHED CRYSTAL / THERMODYNAMIC PARAMETERS
# ==============================================================================
KB = 1.380649e-23          # J / K (exact SI)
HBAR = 1.054571817e-34     # J s
NA = 6.02214076e23         # mol^-1
MUB_CGS = 9.2740100783e-21 # erg / G
KB_CGS = 1.380649e-16      # erg / K
R_GAS = NA * KB            # 8.314462618 J / (K mol)

# 5 K crystal structure of beta'-EtMe3Sb[Pd(dmit)2]2 (Kato et al., Crystals 12, 102 (2022), Table 1, slow cooling)
A_LAT = 14.342e-10         # m
B_LAT = 6.315e-10          # m
C_LAT = 37.07e-10          # m
BETA_DEG = 97.640          # deg
V_CELL = 3328e-30          # m^3 (Z = 4 formula units = 4 dimers per unit cell)
Z_CELL = 4
V_FU = V_CELL / Z_CELL     # 832.0 A^3
V_MOLAR = NA * V_FU        # 5.01042e-4 m^3/mol
D_LAYER = C_LAT * np.sin(np.deg2rad(BETA_DEG)) / 2.0  # 18.370 A interlayer spacing
A_DIM = V_FU / D_LAYER     # 45.29 A^2 in-plane area per dimer
A_CHAIN = np.sqrt((A_LAT / 2.0)**2 + (B_LAT / 2.0)**2) # 7.835 A C-centered diagonal dimer distance
A_PERP = V_FU / A_CHAIN    # 106.19 A^2 cross-sectional area per chain

# Published specific heat & magnetic susceptibility
GAMMA_SY = 19.9e-3         # J/(K^2 mol), S. Yamashita et al., Nat. Commun. 2, 275 (2011) (cited in Ni et al. 2019)
BETA_C_SY = 24.0e-3        # J/(K^4 mol), quoted in Bourgeois-Hope et al., PRX 9, 041051 (2019)
BETA_C_MY = 22.8e-3        # J/(K^4 mol), quoted in M. Yamashita (2019, 2022)
GAMMA_NI = 14.9e-3         # J/(K^2 mol), Ni et al., PRL 123, 247204 (2019)
BETA_C_NI = 17.1e-3        # J/(K^4 mol), Ni et al. (2019)
CHI_PERP_CGS = 8.0e-4      # emu/mol, Watanabe et al., Nat. Commun. 3, 1090 (2012)
G_CSTAR = 2.0217           # Watanabe et al. (2012)

# Published Fig. 2(b) values extracted from arXiv:1905.08420/Fig2.eps:
# (R_eff [mm], R_eff_err [mm], beta_k [W/(K^4 m)], beta_k_err [W/(K^4 m)])
FIG2B_2019 = {
    'A': (0.1407, 0.0158, 5.708, 1.713),
    'B': (0.1095, 0.0123, 3.184, 0.956),
    'C': (0.1231, 0.0139, 3.720, 1.117),
    'D': (0.1171, 0.0132, 3.668, 1.101),
}
FIG2B_SLOPE_PUB = 6.723 / 0.20e-3  # 33615 W/(K^4 m^2)

# Published Bourgeois-Hope et al., PRX 9, 041051 (2019), Table I (dimensions in um, a in mW/K^2cm, b in mW/K^(2+c)cm)
BH_TABLE1 = [
    ('C1', 'a', 400, 700, 33, -0.016, 0.42, 0.75),
    ('C2', 'b', 450, 975, 41, -0.020, 0.33, 0.58),
    ('C3', '-', 538, 614, 35, -0.025, 0.23, 0.61),
    ('D1', '0/90', 670, 900, 60, -0.019, 0.29, 0.66),
    ('D2', 'a', 550, 1000, 60, -0.019, 0.19, 0.69),
    ('E1', '-', 550, 1000, 60, -0.041, 0.24, 0.56),
    ('F1', 'twin', 500, 550, 20, -0.012, 0.30, 0.74),
    ('G1', 'a', 540, 575, 15, -0.012, 0.21, 0.70),
]

# Exact vector coordinates extracted from IgorPro EPS sources:
#   (1) arXiv:1905.08420/Fig2.eps (panel a: T^2 [K^2], kappa/T [W K^-2 m^-1])
DATA_2019_FIG2A = {
    'A': [
        (0.010090,0.246503), (0.011024,0.274573), (0.012155,0.258760), (0.013787,0.278784), (0.015286,0.303860),
        (0.016654,0.290339), (0.018562,0.305778), (0.019917,0.299298), (0.021667,0.313333), (0.023600,0.317731),
        (0.024850,0.336140), (0.026442,0.328772), (0.026994,0.336491), (0.028402,0.352982), (0.029665,0.356842),
        (0.030941,0.360889), (0.031796,0.378433), (0.033559,0.370012), (0.034677,0.390713), (0.035690,0.395602),
        (0.037006,0.396842), (0.039058,0.425614), (0.040873,0.420865), (0.042307,0.448936), (0.045149,0.448234),
        (0.046464,0.467556), (0.049174,0.486503), (0.051858,0.495626), (0.054410,0.497731), (0.056923,0.533871),
    ],
    'B': [
        (0.019286,0.172982), (0.020325,0.174222), (0.020904,0.168959), (0.021469,0.182292), (0.022403,0.177731),
        (0.022430,0.172982), (0.022851,0.181942), (0.023574,0.177380), (0.024166,0.181754), (0.024534,0.177380),
        (0.024850,0.186667), (0.025008,0.179135), (0.025561,0.177544), (0.026363,0.187018), (0.026981,0.184912),
        (0.027021,0.197193), (0.027297,0.184561), (0.027363,0.203696), (0.028560,0.188772), (0.029257,0.209825),
        (0.029441,0.192468), (0.029849,0.206667), (0.030560,0.211041), (0.030862,0.209123), (0.031546,0.215088),
        (0.032204,0.209123), (0.033322,0.220164), (0.033585,0.215977), (0.035835,0.235088), (0.036072,0.221567),
        (0.036229,0.221053), (0.039018,0.226316), (0.039110,0.238433), (0.042005,0.232819), (0.042255,0.249123),
        (0.042570,0.248421), (0.044386,0.249310), (0.045872,0.254035), (0.045951,0.258082), (0.048240,0.263158),
        (0.049398,0.266667), (0.049569,0.280187), (0.050529,0.276842), (0.051937,0.272117), (0.053792,0.287556),
        (0.054805,0.285965), (0.056896,0.295977), (0.057751,0.301754), (0.057817,0.306503), (0.058856,0.299298),
    ],
    'C': [
        (0.012392,0.090175), (0.012800,0.091930), (0.013182,0.088257), (0.013247,0.090713), (0.013497,0.092982),
        (0.013681,0.092632), (0.013866,0.088257), (0.014023,0.089825), (0.014089,0.101942), (0.014234,0.089661),
        (0.014484,0.094386), (0.014826,0.089310), (0.014865,0.101754), (0.014971,0.098947), (0.015273,0.095789),
        (0.015694,0.104047), (0.015799,0.099649), (0.015891,0.100351), (0.016562,0.107883), (0.016707,0.104912),
        (0.016826,0.100865), (0.017496,0.112468), (0.017667,0.109661), (0.017694,0.107368), (0.018680,0.111930),
        (0.018680,0.120351), (0.018733,0.111579), (0.019878,0.114573), (0.019956,0.123860), (0.019970,0.123158),
        (0.021272,0.124047), (0.021390,0.125965), (0.021443,0.129123), (0.022811,0.128936), (0.022982,0.131415),
        (0.023022,0.137029), (0.024350,0.137544), (0.024653,0.140538), (0.024824,0.146667), (0.026284,0.143509),
        (0.026639,0.148070), (0.026929,0.158082), (0.028336,0.153497), (0.029034,0.157731), (0.029454,0.159135),
        (0.030875,0.163158), (0.031651,0.169661), (0.031704,0.164561), (0.033835,0.169825), (0.034046,0.173871),
        (0.034611,0.184398), (0.036243,0.179649), (0.037203,0.187018), (0.038084,0.191228), (0.039610,0.194035),
        (0.040847,0.199836), (0.041584,0.203509), (0.043715,0.203696), (0.044622,0.212982), (0.045596,0.218246),
        (0.047674,0.219485), (0.049016,0.225450), (0.050253,0.230877), (0.052331,0.231228), (0.053963,0.239836),
        (0.055212,0.247205), (0.057620,0.248234), (0.059369,0.257544),
    ],
    'D': [
        (0.017983,0.105614), (0.019378,0.106854), (0.020588,0.111579), (0.021667,0.116678), (0.023785,0.118596),
        (0.024745,0.124211), (0.024929,0.121754), (0.026034,0.125614), (0.027679,0.130363), (0.033230,0.163158),
        (0.034690,0.163696), (0.036124,0.164912), (0.046135,0.197895), (0.046214,0.190175), (0.048411,0.196140),
        (0.048424,0.198947), (0.050555,0.203860), (0.050621,0.200000), (0.056212,0.219813), (0.059343,0.224211),
    ],
    'Et2Me2Sb': [
        (0.020996,0.029825), (0.022034,0.032117), (0.022259,0.030363), (0.023376,0.031228), (0.023376,0.032117),
        (0.024193,0.035251), (0.024560,0.032982), (0.025560,0.036678), (0.026863,0.039649), (0.026916,0.037544),
        (0.028533,0.041216), (0.030152,0.042292), (0.030415,0.045614), (0.032362,0.047018), (0.034347,0.048421),
        (0.035098,0.053520), (0.037557,0.055251), (0.039925,0.057029), (0.041216,0.063509), (0.044228,0.066503),
        (0.047136,0.069123), (0.049160,0.074035), (0.052975,0.077544), (0.056646,0.080702), (0.058935,0.088070),
    ],
}

#   (2) arXiv:2002.11838/k_T_LT.eps (main panel: T [K], kappa/T [W K^-2 m^-1])
DATA_2020_FIG2 = {
    'Crystal1_-0.4Kh': [
        (0.200964,0.049546), (0.202973,0.049747), (0.204669,0.050474), (0.208373,0.049913), (0.210234,0.051564),
        (0.212078,0.050904), (0.216408,0.052192), (0.218252,0.052623), (0.219174,0.055004), (0.224113,0.053120),
        (0.224887,0.054013), (0.227060,0.053618), (0.230304,0.055435), (0.232774,0.056161), (0.234930,0.053385),
        (0.238174,0.055798), (0.240479,0.055205), (0.244496,0.054838), (0.245879,0.056161), (0.250670,0.058112),
        (0.253914,0.059404), (0.256383,0.059637), (0.260549,0.060395), (0.264714,0.060596), (0.266871,0.061454),
        (0.272436,0.061390), (0.279697,0.062713), (0.279845,0.063306), (0.287106,0.064530), (0.290037,0.063673),
        (0.294038,0.065522), (0.297446,0.065324), (0.300525,0.066382), (0.304542,0.066351), (0.308246,0.066979),
        (0.311803,0.067409), (0.315655,0.068203), (0.319673,0.068499), (0.323673,0.068863), (0.327230,0.070253),
        (0.331708,0.070652), (0.335874,0.071872), (0.339265,0.072204), (0.343908,0.072670), (0.348996,0.072172),
        (0.351614,0.074257), (0.357475,0.073262), (0.362727,0.074949), (0.365509,0.075213), (0.371535,0.075909),
        (0.377084,0.077796), (0.379866,0.077761), (0.386041,0.078918), (0.392050,0.080407), (0.394833,0.080276),
        (0.401320,0.080837), (0.407494,0.082591), (0.410276,0.082690), (0.417059,0.083649), (0.423859,0.085170),
        (0.426329,0.085205), (0.433738,0.086063), (0.440686,0.087421), (0.443304,0.088116), (0.450861,0.088776),
        (0.458122,0.089637), (0.460591,0.090430), (0.468609,0.090794), (0.476331,0.092879), (0.478653,0.093041),
        (0.486984,0.092614), (0.495167,0.093507), (0.497027,0.094929), (0.506132,0.096217), (0.514924,0.096979),
        (0.516620,0.098302), (0.526037,0.098930), (0.535455,0.099692), (0.536838,0.101114), (0.547029,0.101742),
        (0.556760,0.101841), (0.558291,0.103661), (0.568943,0.104222), (0.578526,0.106540), (0.580683,0.106903),
        (0.591022,0.108325), (0.601214,0.110012), (0.603058,0.110573), (0.614171,0.110640), (0.624972,0.111931),
        (0.626519,0.113914), (0.638407,0.114246), (0.649668,0.115039), (0.651529,0.116694), (0.663564,0.117717),
        (0.674678,0.119637), (0.677147,0.119538),
    ],
    'Crystal2_-1.5Kh': [
        (0.164693,0.016074), (0.167789,0.016141), (0.171032,0.016141), (0.171954,0.016935), (0.174885,0.016702),
        (0.177964,0.016537), (0.179511,0.015478), (0.182129,0.016007), (0.184763,0.016106), (0.188155,0.017662),
        (0.190625,0.017397), (0.193259,0.017034), (0.197424,0.017729), (0.200668,0.017101), (0.203747,0.016967),
        (0.207599,0.016967), (0.210843,0.017066), (0.214086,0.016900), (0.218252,0.017263), (0.221495,0.017232),
        (0.224887,0.017200), (0.229217,0.017464), (0.232609,0.017330), (0.235852,0.017330), (0.241105,0.017761),
        (0.244496,0.017828), (0.247888,0.017828), (0.253749,0.017761), (0.257470,0.017630), (0.261010,0.017860),
        (0.267036,0.018322), (0.270889,0.018025), (0.274593,0.018124), (0.281393,0.018950), (0.285394,0.018389),
        (0.289263,0.018622), (0.296672,0.018258), (0.300837,0.018488), (0.305151,0.018653), (0.312560,0.018720),
        (0.316890,0.018752), (0.321204,0.018918), (0.329387,0.019151), (0.334030,0.019183), (0.338343,0.019218),
        (0.347448,0.019613), (0.352075,0.019613), (0.356866,0.019645), (0.366431,0.019846), (0.371684,0.019846),
        (0.376623,0.020075), (0.386502,0.020111), (0.391754,0.020308), (0.396989,0.020340), (0.407494,0.020439),
        (0.412894,0.020604), (0.418294,0.020869), (0.429721,0.021067), (0.435434,0.021067), (0.440982,0.021268),
        (0.453331,0.021663), (0.459356,0.021631), (0.465382,0.021797), (0.478340,0.022160), (0.484827,0.022125),
        (0.491149,0.022358), (0.504732,0.022654), (0.511680,0.022721), (0.518315,0.022820), (0.533133,0.023416),
        (0.540394,0.023416), (0.547342,0.023582), (0.562308,0.023847), (0.569865,0.024013), (0.577274,0.024013),
        (0.592718,0.024609), (0.600588,0.024874), (0.608458,0.024874), (0.624824,0.025269), (0.633155,0.025138),
        (0.641337,0.025502), (0.658625,0.025269), (0.667433,0.025798), (0.676061,0.026228), (0.694287,0.026260),
    ],
    'Crystal3_-13Kh': [
        (0.195564,0.001785), (0.198034,0.001817), (0.199269,0.002082), (0.199730,0.002050), (0.200816,0.002180),
        (0.202973,0.002247), (0.206529,0.002149), (0.208373,0.002346), (0.209147,0.002611), (0.212852,0.002346),
        (0.214235,0.002216), (0.216556,0.002180), (0.217956,0.002314), (0.219800,0.002283), (0.221347,0.002216),
        (0.222730,0.002216), (0.225513,0.002413), (0.228592,0.002710), (0.230913,0.002611), (0.236001,0.002413),
        (0.240479,0.002413), (0.244809,0.002544), (0.247427,0.002678), (0.250209,0.002844), (0.254062,0.002710),
        (0.258227,0.002678), (0.259314,0.002777), (0.262558,0.002710), (0.266097,0.002745), (0.270279,0.002745),
        (0.274593,0.002812), (0.278298,0.002911), (0.282002,0.003207), (0.285394,0.002875), (0.289263,0.003010),
        (0.295124,0.003010), (0.299751,0.003140), (0.304394,0.003108), (0.308394,0.003207), (0.313334,0.003207),
        (0.317960,0.003274), (0.323212,0.003373), (0.328152,0.003503), (0.333091,0.003503), (0.338343,0.003571),
        (0.343744,0.003638), (0.349144,0.003669), (0.355005,0.003669), (0.361196,0.003768), (0.367353,0.003803),
        (0.372918,0.004131), (0.379405,0.004001), (0.385728,0.004068), (0.392676,0.004266), (0.399936,0.004266),
        (0.407494,0.004333), (0.413355,0.004364), (0.421686,0.004463), (0.429869,0.004562), (0.435434,0.004530),
        (0.444078,0.004696), (0.452573,0.004795), (0.458731,0.004894), (0.467687,0.004929), (0.476496,0.005091),
        (0.485288,0.005190), (0.495315,0.005292), (0.505045,0.005423), (0.512454,0.005522), (0.523716,0.005589),
        (0.534533,0.005719), (0.540855,0.005754), (0.553516,0.005885), (0.565700,0.006051), (0.570804,0.006150),
        (0.584387,0.006248), (0.597345,0.006414), (0.602909,0.006481), (0.617563,0.006615), (0.631772,0.006746),
        (0.637172,0.006778), (0.653076,0.006979), (0.668504,0.007078), (0.673591,0.007109), (0.690879,0.007307),
    ],
}


# ==============================================================================
# THEOREM 1: OLS CURVATURE BIAS, EXPONENT-VS-INTERCEPT BIC DECOMPOSITION & AUDIT
# ==============================================================================
def exact_ols_bias_ratio(r, c, p):
    """Exact ratio a_hat / (b * T_min^c) when fitting a_hat + b_hat * T^p to b * T^c on [T_min, r*T_min]."""
    def mom(k):
        return (r**(k + 1.0) - 1.0) / ((k + 1.0) * (r - 1.0))
    mp = mom(p)
    m2p = mom(2.0 * p)
    mc = mom(c)
    mpc = mom(p + c)
    return (m2p * mc - mp * mpc) / (m2p - mp**2)


def profile_ci_a(T, y, a_best, b_best, c_best, rss_best, weighted=False):
    """Exact 95% profile-likelihood (F-threshold) confidence interval for intercept a in M4: a + b*T^c."""
    n = len(T)
    f_crit = stats.f.ppf(0.95, 1, n - 3)
    thresh = rss_best * (1.0 + f_crit / (n - 3))
    w = (1.0 / y) if weighted else np.ones_like(y)

    def prof_excess(a_val):
        p, _ = optimize.curve_fit(
            lambda t, b, c: (a_val + b * t**c) * w, T, y * w,
            p0=[max(1e-4, b_best), np.clip(c_best, 0.1, 4.5)],
            bounds=([0.0, 0.05], [1e4, 5.0]), maxfev=30000
        )
        return np.sum(((y - (a_val + p[0] * T**p[1])) * w)**2) - thresh

    step = max(0.002, abs(a_best) * 0.1 + 0.005)
    lo = a_best - step
    while lo > -1.0 and prof_excess(lo) < 0.0:
        lo -= step
        step *= 1.3
    ci_lo = optimize.brentq(prof_excess, max(-1.0, lo), a_best)

    step = max(0.002, abs(a_best) * 0.1 + 0.005)
    hi = a_best + step
    while hi < 1.0 and prof_excess(hi) < 0.0:
        hi += step
        step *= 1.3
    ci_hi = optimize.brentq(prof_excess, a_best, min(1.0, hi))
    return ci_lo, ci_hi


def audit_dataset(T, y, p_pub, weighted=False):
    """Fit M_pub, M3 (b*T^c), M4 (a + b*T^c), and M5 (Matthiessen) and decompose BIC gains."""
    n = len(T)
    sig = y if weighted else None
    w = (1.0 / y) if weighted else np.ones_like(y)

    pp, _ = optimize.curve_fit(lambda t, a, b: a + b * t**p_pub, T, y, sigma=sig)
    rss_p = np.sum(((y - (pp[0] + pp[1] * T**p_pub)) * w)**2)

    p3, _ = optimize.curve_fit(
        lambda t, b, c: b * t**c, T, y, p0=[y.max() / T.max(), 1.0], sigma=sig, maxfev=50000
    )
    rss_3 = np.sum(((y - p3[0] * T**p3[1]) * w)**2)

    p4, cov4 = optimize.curve_fit(
        lambda t, a, b, c: a + b * t**c, T, y, p0=[0.0, p3[0], p3[1]],
        sigma=sig, bounds=([-1.0, 0.0, 0.05], [1.0, 1e4, 5.0]), maxfev=50000
    )
    se4 = np.sqrt(np.diag(cov4))
    rss_4 = np.sum(((y - (p4[0] + p4[1] * T**p4[2])) * w)**2)

    p5, _ = optimize.curve_fit(
        lambda t, bB, Ts, m: bB * t**2 / (1.0 + (t / Ts)**m), T, y,
        p0=[5.0, 0.25, 1.5], sigma=sig, bounds=([0.0, 0.01, 0.1], [1e4, 10.0, 6.0]), maxfev=50000
    )
    rss_5 = np.sum(((y - p5[0] * T**2 / (1.0 + (T / p5[1])**p5[2])) * w)**2)

    # Positive dBIC(A -> B) = BIC(A) - BIC(B) favors model B over model A
    dBIC_p4 = n * np.log(rss_p / rss_4) - np.log(n)   # exponent-freeing gain (M_pub -> M4)
    dBIC_43 = n * np.log(rss_4 / rss_3) + np.log(n)   # intercept-zeroing gain (M4 -> M3)
    dBIC_p3 = n * np.log(rss_p / rss_3)               # total gain (M_pub -> M3) == dBIC_p4 + dBIC_43
    dBIC_p5 = n * np.log(rss_p / rss_5) - np.log(n)   # Matthiessen vs M_pub
    assert abs((dBIC_p4 + dBIC_43) - dBIC_p3) < 1e-10

    F_stat = ((rss_3 - rss_4) / 1.0) / (rss_4 / (n - 3))
    p_F = 1.0 - stats.f.cdf(F_stat, 1, n - 3)
    ci_lo, ci_hi = profile_ci_a(T, y, p4[0], p4[1], p4[2], rss_4, weighted=weighted)
    a_bias = np.linalg.lstsq(np.column_stack([np.ones(n), T**p_pub]), p3[0] * T**p3[1], rcond=None)[0][0]

    return dict(
        n=n, a_pub=pp[0], b_pub=pp[1], a_bias=a_bias, c3=p3[1],
        a4=p4[0], b4=p4[1], se4=se4[0], c4=p4[2], rss_p=rss_p, rss_3=rss_3, rss_4=rss_4,
        dBIC_p4=dBIC_p4, dBIC_43=dBIC_43, dBIC_p3=dBIC_p3, dBIC_p5=dBIC_p5,
        p_F=p_F, ci=(ci_lo, ci_hi)
    )


def verify_theorem_1():
    print("=" * 84)
    print("THEOREM 1: CURVATURE-EXTRAPOLATION BIAS & EXPONENT-VS-INTERCEPT BIC AUDIT")
    print("=" * 84)

    # 1. Verify exact closed-form OLS bias formula
    for r, c, p in [(3.368, 0.728, 1.0), (2.190, 1.398, 2.0), (1.817, 1.348, 2.0), (2.500, 2.500, 2.0)]:
        exact = exact_ols_bias_ratio(r, c, p)
        u = np.linspace(1.0, r, 50000)
        coef = np.linalg.lstsq(np.column_stack([np.ones_like(u), u**p]), u**c, rcond=None)[0]
        err = abs(exact - coef[0])
        assert err < 5e-5, f"OLS bias mismatch: {err}"
        assert (exact > 0.0) if c < p else (exact < 0.0)
        print(f"  Bias theorem check (r={r:.3f}, c={c:.3f}, p={p:.0f}): exact={exact:+.6f}, num={coef[0]:+.6f}, diff={err:.2e}")

    for p in [1.0, 2.0]:
        for r in [1.2, 2.0, 3.5, 6.0]:
            for c in np.linspace(0.1, p - 0.05, 15):
                assert exact_ols_bias_ratio(r, c, p) > 0.0

    # 2. Full two-step BIC decomposition (M_pub -> M4 -> M3) under BOTH unweighted & relative-error likelihoods
    all_sets = [
        ('2019_A', DATA_2019_FIG2A['A'], 2.0, True),
        ('2019_B', DATA_2019_FIG2A['B'], 2.0, True),
        ('2019_C', DATA_2019_FIG2A['C'], 2.0, True),
        ('2019_D', DATA_2019_FIG2A['D'], 2.0, True),
        ('2019_Et2Me2Sb', DATA_2019_FIG2A['Et2Me2Sb'], 2.0, True),
        ('2020_Crystal1', DATA_2020_FIG2['Crystal1_-0.4Kh'], 1.0, False),
        ('2020_Crystal2', DATA_2020_FIG2['Crystal2_-1.5Kh'], 1.0, False),
        ('2020_Crystal3', DATA_2020_FIG2['Crystal3_-13Kh'], 1.0, False),
    ]
    res = {'unw': {}, 'rel': {}}
    for mode, wflag in [('unw', False), ('rel', True)]:
        print(f"\n  [{mode.upper()} LIKELIHOOD] Units: W K^-2 m^-1 (x10 = mW K^-2 cm^-1); dBIC(A->B)>0 favors B:")
        print(f"  {'Dataset':<15} {'n':>3} {'a_pub':>8} {'a_bias':>8} {'c_M3':>6} {'a_M4 +- SE':>18} {'c_M4':>5} "
              f"{'dBIC(p->4)':>10} {'dBIC(4->3)':>10} {'dBIC(p->3)':>10} {'p_F(a=0)':>9} {'95% Prof CI for a':>19}")
        for name, pairs, p_pub, is_T2 in all_sets:
            arr = np.array(pairs, dtype=float)
            T = np.sqrt(np.maximum(arr[:, 0], 1e-12)) if is_T2 else arr[:, 0]
            y = arr[:, 1]
            r = audit_dataset(T, y, p_pub, weighted=wflag)
            res[mode][name] = r
            print(f"  {name:<15} {r['n']:3d} {r['a_pub']:+8.5f} {r['a_bias']:+8.5f} {r['c3']:6.3f} "
                  f"{r['a4']:+8.5f}+-{r['se4']:.5f} {r['c4']:5.2f} {r['dBIC_p4']:+10.2f} {r['dBIC_43']:+10.2f} "
                  f"{r['dBIC_p3']:+10.2f} {r['p_F']:9.4g} [{r['ci'][0]:+.4f},{r['ci'][1]:+.4f}]")

    # 3. Crystal #1 sub-range scan (T <= T_cut)
    arr1 = np.array(DATA_2020_FIG2['Crystal1_-0.4Kh'])
    print("\n  Crystal #1 sub-range sensitivity scan (M4: a + b*T^c vs M3: b*T^c):")
    sub_res = {}
    for Tcut in [0.35, 0.40, 0.50, 0.60, 0.68]:
        m = arr1[:, 0] <= Tcut
        ru = audit_dataset(arr1[m, 0], arr1[m, 1], 1.0, weighted=False)
        rr = audit_dataset(arr1[m, 0], arr1[m, 1], 1.0, weighted=True)
        sub_res[Tcut] = (ru, rr)
        print(f"    T<={Tcut:.2f} K (n={ru['n']:2d}): unw a4={ru['a4']:+.5f}+-{ru['se4']:.5f} (c={ru['c4']:.3f}, dBIC4->3={ru['dBIC_43']:+.2f}, CI=[{ru['ci'][0]:+.4f},{ru['ci'][1]:+.4f}]) | "
              f"rel a4={rr['a4']:+.5f}+-{rr['se4']:.5f} (dBIC4->3={rr['dBIC_43']:+.2f})")

    # Assertions
    assert 1.5 < res['unw']['2019_C']['dBIC_43'] < 2.5 and 3.0 < res['rel']['2019_C']['dBIC_43'] < 4.5
    assert 2.0 < res['unw']['2019_D']['dBIC_43'] < 3.5 and 2.0 < res['rel']['2019_D']['dBIC_43'] < 3.5
    assert res['unw']['2019_C']['ci'][1] < 0.010 and res['rel']['2019_C']['ci'][1] < 0.020
    assert res['rel']['2019_D']['ci'][0] < 0.0 < 0.050 < res['rel']['2019_D']['ci'][1]
    assert abs(res['unw']['2019_D']['a4'] - (-0.02859)) < 1e-4 and abs(res['unw']['2019_D']['se4'] - 0.05571) < 1e-4
    assert -4.0 < res['unw']['2020_Crystal1']['dBIC_43'] < -2.5
    assert -1.5 < res['rel']['2020_Crystal1']['dBIC_43'] < 0.5
    assert abs(res['unw']['2020_Crystal1']['a4'] - 0.00618) < 1e-4
    assert res['unw']['2020_Crystal1']['a_pub'] / res['unw']['2020_Crystal1']['a4'] > 3.3
    assert res['unw']['2020_Crystal2']['a4'] / res['unw']['2020_Crystal1']['a4'] > 2.2
    assert sub_res[0.40][0]['dBIC_43'] > 3.5 and sub_res[0.60][0]['ci'][0] < 0.0 < sub_res[0.60][0]['ci'][1]
    assert res['unw']['2019_A']['dBIC_43'] < -30.0 and res['rel']['2019_A']['dBIC_43'] < -30.0
    assert res['unw']['2019_B']['dBIC_43'] < -7.0 and res['rel']['2019_B']['dBIC_43'] < -7.0
    assert res['unw']['2020_Crystal2']['dBIC_43'] < -100.0 and res['rel']['2020_Crystal2']['dBIC_43'] < -80.0
    print("  [PASS] Theorem 1 verified: Freeing exponent c drives the large BIC gains over fixed-p fits;")
    print("         C & D only marginally favor a=0 vs M4 (2-4 BIC units; D underconstrained);")
    print("         full-range Crystal #1 favors small a=+0.0062+-0.0020 (3.4x below linear, 2.29x below #2).")
    return res


# ==============================================================================
# THEOREM 2: INFINITE-ROD CHRISTOFFEL CASIMIR & GEOMETRY-SPECIFIC SPECULAR AUDIT
# ==============================================================================
def casimir_rect_exact(w, t):
    """Exact Casimir (1938) diffuse boundary mean free path for infinite rectangular rod w x t."""
    def avg_dxy(phi):
        c, s = np.cos(phi), np.sin(phi)
        if w * s <= t * c:
            I = 0.5 * w**2 * t / c - (1.0 / 6.0) * w**3 * s / c**2
        else:
            I = 0.5 * t**2 * w / s - (1.0 / 6.0) * t**3 * c / s**2
        return I / (w * t)
    val, _ = integrate.quad(avg_dxy, 0.0, np.pi / 2.0, epsabs=1e-12, epsrel=1e-12)
    return 1.5 * val


def exact_phi_avg_casimir(ar, az, w, t):
    """Exact closed-form azimuthal Casimir integral for infinite rectangular bar w x t."""
    if ar < 1e-14 or az < 1e-14:
        return 0.0
    r = (w * az) / (t * ar)
    if r >= 1.0:
        I1 = (t / (2.0 * az)) * (np.pi / 4.0) - (t**2 * ar / (6.0 * w * az**2)) / 3.0
        return (2.0 / np.pi) * I1
    phi0 = np.arcsin(r)
    c0 = np.sqrt(1.0 - r * r)
    s0 = r
    I1 = (t / (2.0 * az)) * (0.5 * phi0 + 0.5 * s0 * c0) - (t**2 * ar / (6.0 * w * az**2)) * ((1.0 - c0**3) / 3.0)
    I2 = (w / (2.0 * ar)) * (np.log((1.0 + c0) / s0) - c0) - (w**2 * az / (6.0 * t * ar**2)) * (c0 / s0 - (0.5 * np.pi - phi0))
    return (2.0 / np.pi) * (I1 + I2)


def christoffel_casimir_inf_exact(c11, c12, c13, c33, c44, w=20.0, t=1.0):
    """Machine-precision infinite-rod (L -> inf, 4-probe) Casimir conductivity for hexagonal crystal."""
    c66 = 0.5 * (c11 - c12)
    if not (c11 > abs(c12) and c44 > 0 and c66 > 0 and (c11 + c12) * c33 > 2.0 * c13**2 + 1e-9):
        return None

    def eval_th(th):
        st, ct = np.sin(th), np.cos(th)
        M = np.array([
            [c11 * st**2 + c44 * ct**2, 0.0, (c13 + c44) * st * ct],
            [0.0, c66 * st**2 + c44 * ct**2, 0.0],
            [(c13 + c44) * st * ct, 0.0, c44 * st**2 + c33 * ct**2],
        ])
        vals, vecs = np.linalg.eigh(M)
        vp = np.sqrt(np.maximum(vals, 1e-15))
        dGx = np.array([[2 * c11 * st, 0.0, (c13 + c44) * ct], [0.0, 2 * c66 * st, 0.0], [(c13 + c44) * ct, 0.0, 2 * c44 * st]])
        dGz = np.array([[2 * c44 * ct, 0.0, (c13 + c44) * st], [0.0, 2 * c44 * ct, 0.0], [(c13 + c44) * st, 0.0, 2 * c33 * ct]])
        ic = 0.0; ik = 0.0
        for s in range(3):
            u = vecs[:, s]
            vr = float(u @ (dGx @ u)) / (2.0 * vp[s])
            vz = float(u @ (dGz @ u)) / (2.0 * vp[s])
            vn = np.hypot(vr, vz)
            ic += st / vp[s]**3
            ik += st * (vr**2 / (vn * vp[s]**3)) * exact_phi_avg_casimir(abs(vr) / vn, abs(vz) / vn, w, t)
        return ic, ik

    I_C, _ = integrate.quad(lambda th: eval_th(th)[0], 0.0, 0.5 * np.pi, epsabs=1e-10, epsrel=1e-10, limit=200)
    I_k, _ = integrate.quad(lambda th: eval_th(th)[1], 0.0, 0.5 * np.pi, epsabs=1e-8, epsrel=1e-8, limit=300)
    v_D = (I_C / 3.0)**(-1.0 / 3.0)
    return (3.0 * (I_k / np.sqrt(w * t)) / I_C) / v_D


def christoffel_casimir_hex(c11, c12, c13, c33, c44, w=20.0, t=1.0, L=None, nth=128, nph=128):
    """Exact Casimir ballistic conductivity for transversely isotropic elastic tensor."""
    c66 = 0.5 * (c11 - c12)
    if not (c11 > abs(c12) and c44 > 0 and c66 > 0 and (c11 + c12) * c33 > 2.0 * c13**2 + 1e-9):
        return None
    xi, wxi = np.polynomial.legendre.leggauss(nth)
    th = 0.25 * np.pi * (xi + 1.0)
    wth = 0.25 * np.pi * wxi
    st, ct = np.sin(th), np.cos(th)

    M = np.zeros((nth, 3, 3))
    M[:, 0, 0] = c11 * st**2 + c44 * ct**2
    M[:, 1, 1] = c66 * st**2 + c44 * ct**2
    M[:, 2, 2] = c44 * st**2 + c33 * ct**2
    M[:, 0, 2] = M[:, 2, 0] = (c13 + c44) * st * ct
    vals, vecs = np.linalg.eigh(M)
    vp = np.sqrt(np.maximum(vals, 1e-15))

    dGx = np.zeros_like(M); dGz = np.zeros_like(M)
    dGx[:, 0, 0] = 2 * c11 * st; dGx[:, 1, 1] = 2 * c66 * st; dGx[:, 2, 2] = 2 * c44 * st
    dGx[:, 0, 2] = dGx[:, 2, 0] = (c13 + c44) * ct
    dGz[:, 0, 0] = 2 * c44 * ct; dGz[:, 1, 1] = 2 * c44 * ct; dGz[:, 2, 2] = 2 * c33 * ct
    dGz[:, 0, 2] = dGz[:, 2, 0] = (c13 + c44) * st

    vr = np.einsum('...is,...ij,...js->...s', vecs, dGx, vecs) / (2.0 * vp)
    vz = np.einsum('...is,...ij,...js->...s', vecs, dGz, vecs) / (2.0 * vp)
    vgn = np.sqrt(vr**2 + vz**2)
    ar = np.abs(vr) / vgn
    az = np.abs(vz) / vgn

    eta, weta = np.polynomial.legendre.leggauss(nph)
    u = 0.5 * (eta + 1.0)
    ph = 0.5 * np.pi * u**2
    wph = np.pi * u * (0.5 * weta)

    cp = np.cos(ph)[None, None, :]
    sp = np.sin(ph)[None, None, :]
    ax = ar[:, :, None] * cp
    ay = ar[:, :, None] * sp
    az3 = np.broadcast_to(az[:, :, None], ax.shape)
    W = (st * wth)[:, None, None] * (wph / (0.5 * np.pi))[None, None, :]

    ay_s = np.maximum(ay, 1e-15)
    az_s = np.maximum(az3, 1e-15)
    if L is None:
        sy = w / ay_s
        sz = t / az_s
        s1 = np.minimum(sy, sz)
        s2 = np.maximum(sy, sz)
        lw = s1 * (0.5 - s1 / (6.0 * s2))
    else:
        ax_s = np.maximum(ax, 1e-15)
        S = np.sort(np.stack([L / ax_s, w / ay_s, t / az_s], axis=-1), axis=-1)
        s1, s2, s3 = S[..., 0], S[..., 1], S[..., 2]
        ar_, br_ = s1 / s2, s1 / s3
        lw = s1 * (0.5 - (ar_ + br_) / 6.0 + (ar_ * br_) / 12.0)

    I_C = np.sum((st * wth)[:, None] / vp**3)
    wt = W * (vr[:, :, None]**2 * cp**2) / (vgn[:, :, None] * vp[:, :, None]**3)
    I_k = np.sum(wt * lw)
    v_D = (I_C / 3.0)**(-1.0 / 3.0)
    Reff = np.sqrt(w * t)
    return (3.0 * (I_k / Reff) / I_C) / v_D


def aniso_specular_p1_factors(av, c44_r, c66_r, c13_r, w, L, nth=48, nph=48):
    """
    Exact elastic-anisotropy factors (relative to single-v_D Debye) for perfectly specular
    p=1 limits: (1) all-4-wall radiative/Landauer waveguide (p_y=p_z=1), and
    (2) basal-mirror plate (p_z=1, diffuse y=0,w and x=0,L).
    """
    c11 = av**2; c66 = c66_r * c11; c12 = c11 - 2.0 * c66; c13 = c13_r * av
    if not (c11 > abs(c12) and c44_r > 0 and c66 > 0 and (c11 + c12) > 2.0 * c13**2 + 1e-9):
        return None
    xi, wxi = np.polynomial.legendre.leggauss(nth)
    th = 0.25 * np.pi * (xi + 1.0); wth = 0.25 * np.pi * wxi
    st, ct = np.sin(th), np.cos(th)
    M = np.zeros((nth, 3, 3))
    M[:, 0, 0] = c11 * st**2 + c44_r * ct**2
    M[:, 1, 1] = c66 * st**2 + c44_r * ct**2
    M[:, 2, 2] = c44_r * st**2 + 1.0 * ct**2
    M[:, 0, 2] = M[:, 2, 0] = (c13 + c44_r) * st * ct
    vals, vecs = np.linalg.eigh(M)
    vp = np.sqrt(np.maximum(vals, 1e-15))
    dGx = np.zeros_like(M); dGz = np.zeros_like(M)
    dGx[:, 0, 0] = 2 * c11 * st; dGx[:, 1, 1] = 2 * c66 * st; dGx[:, 2, 2] = 2 * c44_r * st
    dGx[:, 0, 2] = dGx[:, 2, 0] = (c13 + c44_r) * ct
    dGz[:, 0, 0] = 2 * c44_r * ct; dGz[:, 1, 1] = 2 * c44_r * ct; dGz[:, 2, 2] = 2.0 * ct
    dGz[:, 0, 2] = dGz[:, 2, 0] = (c13 + c44_r) * st
    vr = np.einsum('...is,...ij,...js->...s', vecs, dGx, vecs) / (2.0 * vp)
    vz = np.einsum('...is,...ij,...js->...s', vecs, dGz, vecs) / (2.0 * vp)
    vgn = np.sqrt(vr**2 + vz**2)
    ar = np.abs(vr) / vgn
    I_C = np.sum((st * wth)[:, None] / vp**3)
    v_D = (I_C / 3.0)**(-1.0 / 3.0)
    I_rad = (2.0 / np.pi) * np.sum((st * wth)[:, None] * np.abs(vr) / vp**3)
    f_rad = (2.0 * I_rad / I_C) / v_D

    eta, weta = np.polynomial.legendre.leggauss(nph)
    u = 0.5 * (eta + 1.0); ph = 0.5 * np.pi * u**2; wph = np.pi * u * (0.5 * weta)
    cp = np.cos(ph)[None, None, :]; sp = np.sin(ph)[None, None, :]
    ax = np.maximum(ar[:, :, None] * cp, 1e-15); ay = np.maximum(ar[:, :, None] * sp, 1e-15)
    s1 = np.minimum(L / ax, w / ay); s2 = np.maximum(L / ax, w / ay)
    ls = s1 * (0.5 - s1 / (6.0 * s2))
    W = (st * wth)[:, None, None] * (wph / (0.5 * np.pi))[None, None, :]
    I_k = np.sum(W * (vr[:, :, None]**2 * cp**2) / (vgn[:, :, None] * vp[:, :, None]**3) * ls)
    l_eff_bas = 3.0 * (I_k / I_C) / v_D
    return f_rad, l_eff_bas


# Precomputed quadrature nodes for exact discrete-bounce Soffer & Ziman survival integrals
_XG_D, _WG_D = np.polynomial.legendre.leggauss(28)
_X_DEB = 0.5 * (_XG_D + 1.0) * 16.0 + 0.02
_WX_DEB = (15.0 / (4.0 * np.pi**4)) * _X_DEB**4 * np.exp(_X_DEB) / (np.exp(_X_DEB) - 1.0)**2 * (0.5 * _WG_D * 16.0)
_WX_DEB /= np.sum(_WX_DEB)

_XI_A, _WXI_A = np.polynomial.legendre.leggauss(28)
_PSI_A = 0.25 * np.pi * (_XI_A + 1.0); _WPSI_A = 0.25 * np.pi * _WXI_A
_EC_A, _WEC_A = np.polynomial.legendre.leggauss(28)
_CHI_A = 0.25 * np.pi * (_EC_A + 1.0); _WCHI_A = 0.25 * np.pi * _WEC_A
_PSIM, _CHIM = np.meshgrid(_PSI_A, _CHI_A, indexing='ij')
_AX = np.cos(_PSIM).ravel()
_AY = (np.sin(_PSIM) * np.cos(_CHIM)).ravel()
_AZ = (np.sin(_PSIM) * np.sin(_CHIM)).ravel()
_WU = ((np.sin(_PSIM) * _WPSI_A[:, None]) * _WCHI_A[None, :] / (0.5 * np.pi)).ravel()
_ANG_W = 3.0 * _WU * _AX**2
_SG_S, _WSG_S = np.polynomial.legendre.leggauss(28)
_U_S = 0.5 * (_SG_S + 1.0); _WU_S = 0.5 * _WSG_S


def specular_plate_survival(T_arr, eta_nm, beta_vol, v_D, w, t, L=None, all_walls=False, ziman=False, use_spline=True):
    """
    Exact discrete-bounce ray-survival conductivity on plate [0,L]x[0,w]x[0,t] under
    Soffer (p = exp(-4 eta^2 q^2 a_n^2)) or Ziman (p = exp(-4 eta^2 q^2)) reflection,
    for either basal-only specular walls (z=0,t; diffuse y=0,w and x=0,L) or all-4 lateral
    walls specular (y=0,w and z=0,t; diffuse ends x=0,L).
    """
    eta = eta_nm * 1e-9
    ds_y = w / np.maximum(_AY, 1e-12)
    ds_z = t / np.maximum(_AZ, 1e-12)
    sx = (L / np.maximum(_AX, 1e-12)) if (L is not None) else np.full_like(_AX, 1e30)
    if not all_walls:
        s_max = np.minimum(sx, ds_y) if (L is not None) else ds_y
        s_big = np.maximum(sx, ds_y) if (L is not None) else np.full_like(ds_y, 1e30)
        s_val = _U_S[:, None] * s_max[None, :]
        w_s_geo = (_WU_S[:, None] * s_max[None, :]) * (1.0 - _U_S[:, None]) * (1.0 - s_val / s_big[None, :])
        rz = s_val / ds_z[None, :]; nz = np.floor(rz); fz = rz - nz
    else:
        assert L is not None
        s_max = sx
        s_val = _U_S[:, None] * s_max[None, :]
        w_s_geo = (_WU_S[:, None] * s_max[None, :]) * (1.0 - _U_S[:, None])
        rz = s_val / ds_z[None, :]; nz = np.floor(rz); fz = rz - nz
        ry = s_val / ds_y[None, :]; ny = np.floor(ry); fy = ry - ny

    T_arr = np.asarray(T_arr, dtype=float)
    interp = use_spline and (len(T_arr) > 10)
    T_nodes = np.geomspace(T_arr.min(), T_arr.max(), 8) if interp else T_arr
    pref = (1.0 / 3.0) * beta_vol * v_D
    ones_ang = np.ones((1, len(_AZ)))
    out_n = np.empty(len(T_nodes))

    for i, T in enumerate(T_nodes):
        q = _X_DEB[:, None] * (KB * T / (HBAR * v_D))
        if eta > 0.0:
            az_fac = ones_ang if ziman else (_AZ[None, :]**2)
            pz = np.minimum(np.exp(-4.0 * eta**2 * q**2 * az_fac), 1.0 - 1e-12)
        else:
            pz = np.ones((len(_X_DEB), len(_AZ)))
        lnpz = np.log(np.maximum(pz, 1e-300))
        l_ex = np.zeros_like(pz)
        if not all_walls:
            for k in range(len(_U_S)):
                l_ex += w_s_geo[k][None, :] * np.exp(np.maximum(nz[k][None, :] * lnpz, -700.0)) * (1.0 - fz[k][None, :] * (1.0 - pz))
        else:
            if eta > 0.0:
                ay_fac = ones_ang if ziman else (_AY[None, :]**2)
                py = np.minimum(np.exp(-4.0 * eta**2 * q**2 * ay_fac), 1.0 - 1e-12)
            else:
                py = np.ones_like(pz)
            lnpy = np.log(np.maximum(py, 1e-300))
            for k in range(len(_U_S)):
                Pz = np.exp(np.maximum(nz[k][None, :] * lnpz, -700.0)) * (1.0 - fz[k][None, :] * (1.0 - pz))
                Py = np.exp(np.maximum(ny[k][None, :] * lnpy, -700.0)) * (1.0 - fy[k][None, :] * (1.0 - py))
                l_ex += w_s_geo[k][None, :] * Pz * Py
        out_n[i] = pref * float(_WX_DEB @ (l_ex @ _ANG_W)) * T**2

    if interp:
        cs = CubicSpline(np.log(T_nodes), np.log(out_n))
        return np.exp(cs(np.log(T_arr)))
    return out_n


_XG_W, _WG_W = np.polynomial.legendre.leggauss(120)

def debye_cdf_W(u):
    """Exact cumulative Debye weight F_W(u) = int_0^u (15/(4 pi^4)) x^4 e^x / (e^x - 1)^2 dx."""
    if u <= 0.0:
        return 0.0
    if u >= 40.0:
        return 1.0
    x = 0.5 * u * (_XG_W + 1.0)
    wx = 0.5 * u * _WG_W
    W = (15.0 / (4.0 * np.pi**4)) * x**4 * np.exp(-x) / (1.0 - np.exp(-x))**2
    return float(np.sum(W * wx))


def fit_monotone_debye_bounded(T, y, pref, l_max_mm=None):
    """
    Exact convex QP minimizing ||kappa_ph(T)/T - y||^2 over ALL non-increasing
    non-negative mean-free-path spectra 0 <= l_bar(omega) <= l_max_mm in the Debye kernel:
      kappa_ph(T)/T = pref * T^2 * int_0^inf W(x) l_bar(k_B T x / hbar) dx.
    When l_max_mm is None: solves unconstrained NNLS (demonstrating why Lemma 2 alone does not
    forbid a > 0, c > 2 fits). When l_max_mm is finite: solves exact simplex-ball FISTA QP.
    """
    w_grid = np.concatenate([np.geomspace(0.005, 8.0, 90), [1e6]])
    X = np.array([[pref * 1e-3 * Ti**2 * debye_cdf_W(wj / Ti) for wj in w_grid] for Ti in T])
    if l_max_mm is None:
        c, _ = optimize.nnls(X, y)
    else:
        def proj_simplex_ball(v, R):
            v = np.maximum(v, 0.0)
            if np.sum(v) <= R:
                return v
            u = np.sort(v)[::-1]
            cssv = np.cumsum(u) - R
            ind = np.arange(1, len(u) + 1)
            rho = ind[u - cssv / ind > 0][-1]
            theta = cssv[rho - 1] / float(rho)
            return np.maximum(v - theta, 0.0)

        XtX = X.T @ X
        Xty = X.T @ y
        L_lip = float(np.linalg.norm(XtX, 2))
        c = np.zeros(len(w_grid))
        z = c.copy()
        tk = 1.0
        for _ in range(8000):
            c_new = proj_simplex_ball(z - (XtX @ z - Xty) / L_lip, l_max_mm)
            tn = 0.5 * (1.0 + np.sqrt(1.0 + 4.0 * tk**2))
            z = c_new + ((tk - 1.0) / tn) * (c_new - c)
            c = c_new; tk = tn
    y_hat = X @ c
    rss = float(np.sum((y - y_hat)**2))
    a_fake = float(np.polyfit(T**2, y_hat, 1)[1])
    return rss, a_fake, float(np.sum(c)), y_hat


def verify_theorem_2(res_t1):
    print("\n" + "=" * 84)
    print("THEOREM 2: INFINITE-ROD CHRISTOFFEL CASIMIR & GEOMETRY-SPECIFIC SPECULAR AUDIT")
    print("=" * 84)

    beta_vol_MY = BETA_C_MY / V_MOLAR
    beta_vol_SY = BETA_C_SY / V_MOLAR
    vD_MY = ((2.0 * np.pi**2 / 5.0) * KB * (KB / HBAR)**3 / beta_vol_MY)**(1.0 / 3.0)
    vD_SY = ((2.0 * np.pi**2 / 5.0) * KB * (KB / HBAR)**3 / beta_vol_SY)**(1.0 / 3.0)
    pref_MY = (1.0 / 3.0) * beta_vol_MY * vD_MY
    pref_SY = (1.0 / 3.0) * beta_vol_SY * vD_SY
    print(f"  5 K molar volume V_m = {V_MOLAR*1e6:.2f} cm^3/mol (d = {D_LAYER*1e10:.3f} A, A_dim = {A_DIM*1e20:.2f} A^2)")
    print(f"  Debye (beta_C=22.8): b_vol = {beta_vol_MY:.2f} J/K^4m^3, v_D = {vD_MY:.1f} m/s, (1/3)b_vol*v_D = {pref_MY:.1f} W/K^4m^2")
    print(f"  Debye (beta_C=24.0): b_vol = {beta_vol_SY:.2f} J/K^4m^3, v_D = {vD_SY:.1f} m/s, (1/3)b_vol*v_D = {pref_SY:.1f} W/K^4m^2")

    # 1. Exact Casimir & Infinite-Rod Christoffel Diffuse Benchmarks
    sq_exact = 1.5 * (np.log(1.0 + np.sqrt(2.0)) + (1.0 - np.sqrt(2.0)) / 3.0)
    sq_num = casimir_rect_exact(1.0, 1.0)
    lC_20 = casimir_rect_exact(20.0, 1.0)
    assert abs(sq_exact - sq_num) < 1e-10
    vtr_over_vD_iso = ((1.0 / 3.0 + 2.0) / (3.0**(-1.5) + 2.0)) / ((3.0 / (3.0**(-1.5) + 2.0))**(1.0 / 3.0))
    iso_exact_20 = pref_MY * (lC_20 / np.sqrt(20.0)) * vtr_over_vD_iso

    r_sq = christoffel_casimir_inf_exact(3.0, 1.0, 1.0, 3.0, 1.0, w=1.0, t=1.0)
    r_iso_inf = christoffel_casimir_inf_exact(3.0, 1.0, 1.0, 3.0, 1.0, w=20.0, t=1.0)
    r_iso_L40 = christoffel_casimir_hex(3.0, 1.0, 1.0, 3.0, 1.0, w=20.0, t=1.0, L=40.0, nth=128, nph=128)
    r_iso_box = christoffel_casimir_hex(3.0, 1.0, 1.0, 3.0, 1.0, w=20.0, t=1.0, L=20.0, nth=128, nph=128)
    assert abs(r_sq / vtr_over_vD_iso - sq_exact) < 1e-9
    assert abs(pref_MY * r_iso_inf - iso_exact_20) / iso_exact_20 < 1e-9

    cands_all = []; cands_lay = []
    for av in [1.0, 1.25, 1.5, 2.0, 2.5, 3.0]:
        for c44_r in [0.1, 0.25, 0.5]:
            for c66_r in [0.2, 0.3, 0.4]:
                for c13_r in [0.1, 0.25, 0.4]:
                    c11 = av**2; c66 = c66_r * c11; c12 = c11 - 2.0 * c66; c13 = c13_r * av
                    r = christoffel_casimir_hex(c11, c12, c13, 1.0, c44_r, w=20.0, t=1.0, L=None, nth=64, nph=64)
                    if r is not None:
                        cands_all.append((r, (av, c44_r, c66_r, c13_r)))
                        if av >= 1.5:
                            cands_lay.append((r, (av, c44_r, c66_r, c13_r)))
    cands_all.sort(reverse=True); cands_lay.sort(reverse=True)

    def eval_cfg(pars, L=None):
        av, c44_r, c66_r, c13_r = pars
        c11 = av**2; c66 = c66_r * c11; c12 = c11 - 2.0 * c66; c13 = c13_r * av
        if L is None:
            return pref_MY * christoffel_casimir_inf_exact(c11, c12, c13, 1.0, c44_r, w=20.0, t=1.0)
        return pref_MY * christoffel_casimir_hex(c11, c12, c13, 1.0, c44_r, w=20.0, t=1.0, L=L, nth=128, nph=128)

    max_all = max((eval_cfg(p, L=None), p) for _, p in cands_all[:10])
    max_lay = max((eval_cfg(p, L=None), p) for _, p in cands_lay[:10])
    ceil_iso = pref_MY * r_iso_inf
    ceil_typ = eval_cfg((2.0, 0.25, 0.30, 0.25), L=None)
    ceil_lay = max_lay[0]
    ceil_foc = max_all[0]
    print(f"\n  1. Infinite-Rod (L=inf, 4-probe, w/t=20) Diffuse Casimir Benchmarks (beta_C=22.8):")
    print(f"     Isotropic (nu=0.25):                  {ceil_iso:7.0f} W/(K^4 m^2)  [L=40t: {pref_MY*r_iso_L40:6.0f}, L=20t: {pref_MY*r_iso_box:6.0f}]")
    print(f"     Typical layered (2.0,0.25,0.30,0.25): {ceil_typ:7.0f} W/(K^4 m^2)")
    print(f"     Max layered v_ab/v_c>=1.5 {max_lay[1]}: {ceil_lay:7.0f} W/(K^4 m^2)")
    print(f"     Max full elastic box {max_all[1]}:      {ceil_foc:7.0f} W/(K^4 m^2)")
    for s, (Reff_mm, Reff_err, bk, bk_err) in FIG2B_2019.items():
        ratio_obs = bk / (Reff_mm * 1e-3)
        ratio_low = (bk - bk_err) / ((Reff_mm + Reff_err) * 1e-3)
        print(f"     Sample {s}: {ratio_obs:6.0f} W/(K^4 m^2) (1-sig low {ratio_low:6.0f}) = "
              f"{ratio_obs/ceil_iso:.2f}x iso | {ratio_obs/ceil_lay:.2f}x layered | {ratio_obs/ceil_foc:.2f}x focus")
        if s in ('B', 'C', 'D'):
            assert ratio_obs / ceil_lay < 1.35 and ratio_low < ceil_lay

    # 2. Lemma 2 Scope Audit: Confirm M4 exponents c=2.55 (A), 2.18 (B) do NOT violate Lemma 2!
    print("\n  2. Lemma 2 (Monotone Specularity Bound d ln(kappa_ph/T)/d ln T < 2) Scope Audit:")
    for s in ('A', 'B'):
        arr = np.array(DATA_2019_FIG2A[s])
        T = np.sqrt(arr[:, 0]); y = arr[:, 1]
        r1 = res_t1['unw'][f'2019_{s}']
        dlog_m4 = r1['c4'] * r1['b4'] * T**r1['c4'] / (r1['a4'] + r1['b4'] * T**r1['c4'])
        pq = np.polyfit(np.log(T), np.log(y), 2)
        dlog_quad = 2.0 * pq[0] * np.log(T) + pq[1]
        # Constructive counterexample: unconstrained monotone l_bar(omega) >= 0 (a_true = 0)
        rss_u, a_u, l0_u, y_u = fit_monotone_debye_bounded(T, y, pref_MY, l_max_mm=None)
        p4_u, _ = optimize.curve_fit(lambda t, a, b, c: a + b * t**c, T, y_u,
                                     p0=[r1['a4'], r1['b4'], r1['c4']], bounds=([-1, 0, 0.05], [1, 1e4, 5.0]), maxfev=50000)
        dlog_u = np.diff(np.log(y_u)) / np.diff(np.log(T))
        print(f"     Sample {s}: M4 a={r1['a4']:+.4f}, c={r1['c4']:.3f} => TOTAL dln(k/T)/dlnT in [{dlog_m4.min():.3f}, {dlog_m4.max():.3f}] < 1.5 < 2.0!")
        print(f"       Log-log quad local slope in [{dlog_quad.min():.3f}, {dlog_quad.max():.3f}]; M3 c={r1['c3']:.3f}.")
        print(f"       Unconstrained monotone Debye (a_true=0, max dlog={dlog_u.max():.3f}<2): RSS={rss_u:.4e} (vs M4 {r1['rss_4']:.4e}), "
              f"fits a+bT^c with a={p4_u[0]:+.4f}, c={p4_u[2]:.3f}!")
        # Assert the reviewer's exact point: total log-slope stays below 1.5, and unconstrained monotone Debye achieves c > 2 & RSS <= RSS_M4!
        assert dlog_m4.max() < 1.50 and dlog_quad.max() < 1.50
        assert dlog_u.max() < 2.0 and p4_u[2] > 2.10 and rss_u <= r1['rss_4'] * 1.01

    # 3. Elastic-Anisotropy Ceiling for Perfectly Specular (p=1) Limits
    l_iso_A15 = specular_plate_survival(np.array([0.10]), 0.0, beta_vol_MY, vD_MY, 629.2e-6, 31.46e-6, L=1.5e-3, use_spline=False)[0] / (pref_MY * 0.01)
    max_frad = 0.0; max_fbas = 0.0; max_frad_lay = 0.0; max_fbas_lay = 0.0
    for av in [1.0, 1.25, 1.5, 2.0, 2.5, 3.0]:
        for c44_r in [0.1, 0.25, 0.5]:
            for c66_r in [0.2, 0.3, 0.4]:
                for c13_r in [0.1, 0.25, 0.4]:
                    out = aniso_specular_p1_factors(av, c44_r, c66_r, c13_r, 629.2e-6, 1.5e-3, nth=36, nph=36)
                    if out is None:
                        continue
                    fr, lb = out
                    rb = lb / l_iso_A15
                    max_frad = max(max_frad, fr); max_fbas = max(max_fbas, rb)
                    if av >= 1.5:
                        max_frad_lay = max(max_frad_lay, fr); max_fbas_lay = max(max_fbas_lay, rb)
    print(f"\n  3. Elastic-Anisotropy Bounds on Specular (p=1) Limits (full hexagonal box):")
    print(f"     Max all-4-wall radiative factor: {max_frad:.4f}x (layered v_ab/v_c>=1.5: {max_frad_lay:.4f}x)")
    print(f"     Max basal-mirror (p_z=1) factor: {max_fbas:.4f}x (layered v_ab/v_c>=1.5: {max_fbas_lay:.4f}x)")
    assert max_frad < 1.03 and max_fbas < 1.03

    # Verify discrete-bounce solver against exact diffuse Casimir, radiative 3/4*L, and non-spline quadrature
    lC_20_dim = casimir_rect_exact(20.0, 1.0) / np.sqrt(20.0)
    Reff_A = FIG2B_2019['A'][0] * 1e-3
    wA20, tA20 = Reff_A * np.sqrt(20.0), Reff_A / np.sqrt(20.0)
    kd_chk = specular_plate_survival(np.array([0.20]), 1e5, beta_vol_MY, vD_MY, wA20, tA20, L=None, use_spline=False)[0] / (0.20**2 * Reff_A)
    assert abs(kd_chk - pref_MY * lC_20_dim) / (pref_MY * lC_20_dim) < 0.01
    krad_chk = specular_plate_survival(np.array([0.10]), 0.0, beta_vol_MY, vD_MY, wA20, tA20, L=2.0e-3, all_walls=True, use_spline=False)[0]
    assert abs(krad_chk - pref_MY * 0.75 * 2.0e-3 * 0.01) / krad_chk < 1e-4
    TA_all = np.sqrt(np.array(DATA_2019_FIG2A['A'])[:, 0])
    k_ns = specular_plate_survival(TA_all, 5.0, beta_vol_MY, vD_MY, wA20, tA20, L=2.0e-3, use_spline=False)
    k_sp = specular_plate_survival(TA_all, 5.0, beta_vol_MY, vD_MY, wA20, tA20, L=2.0e-3, use_spline=True)
    assert np.max(np.abs(k_ns - k_sp) / k_ns) < 1e-4

    # Check Lemma 2 holds strictly on discrete-bounce Soffer curves (including L = inf)
    T_chk = np.linspace(0.10, 0.24, 15)
    for L_test in [1.5e-3, 3.0e-3, None]:
        ke_t = specular_plate_survival(T_chk, 5.0, beta_vol_MY, vD_MY, wA20, tA20, L=L_test, use_spline=False)
        assert np.all(np.diff(np.log(ke_t)) / np.diff(np.log(T_chk)) < 2.0)

    # 4. Geometry-Specific Specular Audit for Samples A, B, C, D on their OWN R_eff cross-sections!
    print("\n  4. Geometry-Specific Specular Phonon Audit (Samples A, B, C, D on their own Fig. 2(b) R_eff):")

    def run_soffer_ziman_audit(T, y, rss4, w, t, L_mm, all_walls=False, ziman=False):
        L = None if L_mm is None else L_mm * 1e-3
        n = len(T)
        # Single coarse grid scan reused for max_a, fixed-scale RSS, and free-scale RSS!
        grid_le = np.linspace(-0.4, 2.0, 13)
        grid_curves = [specular_plate_survival(T, 10.0**le, beta_vol_MY, vD_MY, w, t, L=L, all_walls=all_walls, ziman=ziman) for le in grid_le]
        vals_a = [float(np.polyfit(T**2, ke, 1)[1]) for ke in grid_curves]
        vals_r = [float(np.sum((y - ke)**2)) for ke in grid_curves]
        vals_f = [float(np.sum((y - (float(np.dot(y, ke) / np.dot(ke, ke))) * ke)**2)) for ke in grid_curves]

        def bracket(idx):
            return grid_le[max(0, idx - 1)], grid_le[min(len(grid_le) - 1, idx + 1)]

        # 1. Max forced-T^2 fake_a
        ia = int(np.argmax(vals_a))
        res_a = optimize.minimize_scalar(
            lambda le: -float(np.polyfit(T**2, specular_plate_survival(T, 10.0**le, beta_vol_MY, vD_MY, w, t, L=L, all_walls=all_walls, ziman=ziman), 1)[1]),
            bounds=bracket(ia), method='bounded', options={'xatol': 1e-2}
        )
        max_a = -res_a.fun; eta_a = 10.0**res_a.x

        # 2. Best direct fixed-scale fit
        ir = int(np.argmin(vals_r))
        res_r = optimize.minimize_scalar(
            lambda le: float(np.sum((y - specular_plate_survival(T, 10.0**le, beta_vol_MY, vD_MY, w, t, L=L, all_walls=all_walls, ziman=ziman))**2)),
            bounds=bracket(ir), method='bounded', options={'xatol': 1e-2}
        )
        best_rss = res_r.fun; best_eta = 10.0**res_r.x

        # 3. Best free-scale fit (pure shape test!)
        def rss_free(le):
            ke = specular_plate_survival(T, 10.0**le, beta_vol_MY, vD_MY, w, t, L=L, all_walls=all_walls, ziman=ziman)
            S = float(np.dot(y, ke) / np.dot(ke, ke))
            return float(np.sum((y - S * ke)**2))
        i_f = int(np.argmin(vals_f))
        res_f = optimize.minimize_scalar(rss_free, bounds=bracket(i_f), method='bounded', options={'xatol': 1e-2})
        dBIC_fix = n * np.log(best_rss / rss4) - 2.0 * np.log(n)
        dBIC_free = n * np.log(res_f.fun / rss4) - 1.0 * np.log(n)
        return dict(max_a=max_a, eta_a=eta_a, best_rss=best_rss, best_eta=best_eta,
                    dBIC_fix=dBIC_fix, rss_free=res_f.fun, dBIC_free=dBIC_free)

    # 4a. Sample A & Sample B comprehensive geometry table
    for s in ('A', 'B'):
        arr = np.array(DATA_2019_FIG2A[s])
        T = np.sqrt(arr[:, 0]); y = arr[:, 1]; n = len(T)
        r1 = res_t1['unw'][f'2019_{s}']
        Reff_um = FIG2B_2019[s][0] * 1e3
        Reff_err = FIG2B_2019[s][1] * 1e3
        leff_min_mm = (y[0] / (pref_MY * T[0]**2)) * 1e3
        print(f"\n  --- Sample {s}: R_eff={Reff_um:.1f}+-{Reff_err:.1f} um, T in [{T[0]:.4f},{T[-1]:.4f}] K, "
              f"obs a_pub={r1['a_pub']:.5f}, k/T(Tmin)={y[0]:.4f} (needs l_eff={leff_min_mm:.3f} mm), RSS_M4={r1['rss_4']:.4e} ---")

        # Basal p_z=1 geometric ceiling & bounded monotone-l(omega) QP
        w20 = Reff_um * np.sqrt(20.0) * 1e-6; t20 = Reff_um / np.sqrt(20.0) * 1e-6
        w40 = Reff_um * np.sqrt(40.0) * 1e-6; t40 = Reff_um / np.sqrt(40.0) * 1e-6
        for L_mm in [1.5, 2.0, 3.0]:
            k0_20 = specular_plate_survival(np.array([T[0]]), 0.0, beta_vol_MY, vD_MY, w20, t20, L=L_mm * 1e-3, use_spline=False)[0]
            l_bas_20 = (k0_20 / (pref_MY * T[0]**2)) * 1e3
            k0_40 = specular_plate_survival(np.array([T[0]]), 0.0, beta_vol_MY, vD_MY, w40, t40, L=L_mm * 1e-3, use_spline=False)[0]
            l_bas_40 = (k0_40 / (pref_MY * T[0]**2)) * 1e3
            rss_qp, af_qp, _, _ = fit_monotone_debye_bounded(T, y, pref_MY, l_max_mm=l_bas_20)
            print(f"    [Basal p_z=1 mirror, L={L_mm:.1f}mm] w/t=20: l_max={l_bas_20:.3f}mm, k/T(Tmin)<={k0_20:.4f} "
                  f"(w/t=40: {l_bas_40:.3f}mm, k/T<={k0_40:.4f}) | Monotone-QP minRSS={rss_qp:.3e} (RSS/M4={rss_qp/r1['rss_4']:.2f}x, n*ln={n*np.log(rss_qp/r1['rss_4']):+.1f})")
            if s == 'A':
                assert k0_20 * max_fbas < y[0] and k0_40 < y[0] and rss_qp / r1['rss_4'] > 10.0
            else:
                assert l_bas_20 > leff_min_mm  # Sample B does NOT violate basal p_z=1 magnitude ceiling!
                if L_mm == 3.0:
                    assert rss_qp / r1['rss_4'] < 1.10  # Sample B allows competitive arbitrary monotone fit!

        # Check Sample A all-4-wall Landauer limit (3/4*L) and +30% * 1.028 anisotropy on basal L=3mm
        if s == 'A':
            for lbl, lcap in [('basal L=3mm x 1.30*1.028 (1.192 mm)', 0.8923 * 1.30 * 1.028),
                              ('4-wall waveguide L=1.5mm (1.125 mm)', 1.125),
                              ('4-wall waveguide L=2.0mm (1.500 mm)', 1.500),
                              ('4-wall waveguide L=3.0mm (2.250 mm)', 2.250)]:
                rss_qp, af_qp, _, _ = fit_monotone_debye_bounded(T, y, pref_MY, l_max_mm=lcap)
                print(f"    [Monotone-QP {lbl}] minRSS={rss_qp:.3e} (RSS/M4={rss_qp/r1['rss_4']:.2f}x, n*ln={n*np.log(rss_qp/r1['rss_4']):+.1f}, fake_a={af_qp:+.4f})")
            assert fit_monotone_debye_bounded(T, y, pref_MY, l_max_mm=1.500)[0] / r1['rss_4'] > 2.5

        # Discrete-bounce Soffer & Ziman scans on sample's own geometry
        cfgs = [
            ('Soffer basal w/t=20', Reff_um, 20.0, False, False, [1.5, 2.0, 3.0, None]),
            ('Soffer basal w/t=10', Reff_um, 10.0, False, False, [1.5, 3.0]),
            ('Soffer basal w/t=40', Reff_um, 40.0, False, False, [1.5, 3.0]),
            ('Soffer basal +1sig w/t=20', Reff_um + Reff_err, 20.0, False, False, [3.0]),
            ('Ziman  basal w/t=20', Reff_um, 20.0, False, True,  [1.5, 2.0, 3.0]),
            ('Soffer 4-wall w/t=20', Reff_um, 20.0, True,  False, [1.5, 2.0, 3.0]),
        ]
        if s == 'A':
            # Also explicitly verify Round-1 600x33 um (w/t=18.18) and BH Table I nominal 1000x50 um
            cfgs.append(('Soffer basal 600x33um', 140.71, 600.0 / 33.0, False, False, [1.5, 2.0, 3.0]))
            cfgs.append(('Soffer basal BH-nom 1000x50', np.sqrt(1000.0 * 50.0), 20.0, False, False, [3.0]))
        for cname, Ru, ar, aw, zim, Llist in cfgs:
            wu = Ru * np.sqrt(ar) * 1e-6; tu = Ru / np.sqrt(ar) * 1e-6
            for L_mm in Llist:
                out = run_soffer_ziman_audit(T, y, r1['rss_4'], wu, tu, L_mm, all_walls=aw, ziman=zim)
                Ls = "inf" if L_mm is None else f"{L_mm:.1f}"
                print(f"    [{cname:<27} L={Ls:>3}mm] max_a={out['max_a']:.4f}(@{out['eta_a']:4.1f}nm) | "
                      f"fixRSS={out['best_rss']:.3e}(dBIC={out['dBIC_fix']:+6.1f}) | freeS dBIC={out['dBIC_free']:+6.1f}")
                if s == 'A' and (not aw) and (not zim) and (L_mm is not None):
                    assert out['max_a'] < 0.085 and out['dBIC_fix'] > 85.0 and out['dBIC_free'] > 85.0
                if s == 'A' and (not aw) and zim and (L_mm is not None):
                    assert out['max_a'] < 0.095 and out['dBIC_fix'] > 85.0 and out['dBIC_free'] > 45.0
                if s == 'A' and aw and L_mm == 3.0:
                    assert out['max_a'] < r1['a_pub'] and out['dBIC_fix'] > 60.0
                if s == 'B' and (not aw) and (not zim) and (L_mm is not None):
                    assert out['max_a'] < r1['a_pub'] and out['dBIC_fix'] > 70.0 and out['dBIC_free'] > 65.0
                if s == 'B' and (not aw) and zim and L_mm == 3.0:
                    assert out['max_a'] > r1['a_pub']  # Honest finding: basal Ziman reaches a_pub at L=3mm on Sample B!
                if s == 'B' and aw and L_mm == 1.5:
                    assert out['max_a'] > r1['a_pub']  # Honest finding: 4-wall Soffer exceeds a_pub at L=1.5mm on Sample B!

    # 4b. Samples C & D on their OWN R_eff cross-sections (basal Soffer reproduction with zero spinons)
    print("\n  --- Samples C & D on their own Fig. 2(b) R_eff (basal Soffer, w/t=20, zero spinons) ---")
    for s in ('C', 'D'):
        arr = np.array(DATA_2019_FIG2A[s])
        T = np.sqrt(arr[:, 0]); y = arr[:, 1]
        r1 = res_t1['unw'][f'2019_{s}']
        Reff = FIG2B_2019[s][0] * 1e-3
        w20 = Reff * np.sqrt(20.0); t20 = Reff / np.sqrt(20.0)
        for L_mm, eta_nm in [(1.5, 10.0), (2.0, 10.0), (2.0, 15.0)]:
            ke = specular_plate_survival(T, eta_nm, beta_vol_MY, vD_MY, w20, t20, L=L_mm * 1e-3)
            p2 = np.polyfit(T**2, ke, 1)
            p3, _ = optimize.curve_fit(lambda x, b, c: b * x**c, T, ke)
            rss = float(np.sum((y - ke)**2))
            print(f"    Sample {s} (R_eff={Reff*1e6:.1f}um) L={L_mm:.1f}mm eta={eta_nm:4.1f}nm: "
                  f"c={p3[1]:.3f}, fake_a={p2[1]:+.4f} (obs {r1['a_pub']:+.4f}), beta/R_eff={p2[0]/Reff:6.0f}, RSS={rss:.3e} (vs M_pub {r1['rss_p']:.3e})")
        # Bounded monotone QP at l_max = 0.40 mm (< basal p_z=1 limit at L=1.0 mm)
        rss_qp, af_qp, _, _ = fit_monotone_debye_bounded(T, y, pref_MY, l_max_mm=0.40)
        print(f"    Sample {s} Monotone-QP (l_max=0.40mm): minRSS={rss_qp:.3e} (vs M4 {r1['rss_4']:.3e}), fake_a={af_qp:+.4f}")
        assert rss_qp <= r1['rss_4'] * 1.01

    assert 14100.0 < ceil_iso < 14400.0
    assert 23000.0 < ceil_lay < 24500.0
    assert 27500.0 < ceil_foc < 29000.0
    print("\n  [PASS] Theorem 2 verified: Infinite-rod Casimir benchmarks & Lemma 2 scope verified;")
    print("         Sample A fails all basal-specular models for L<=3mm (both magnitude & monotone-QP);")
    print("         Sample B fails basal-Soffer (dBIC>+71) but permits basal-Ziman (3mm) / 4-wall / general monotone spectra.")
    return beta_vol_MY, vD_MY


# ==============================================================================
# THEOREM 3: EXACT 4-PROBE SANDERS-WALTON NO-GO & SPECTRAL DETAILED BALANCE
# ==============================================================================
def kappa_eff_4probe(kp, ks, g, L_t, L_tot, f_s=0.0):
    lam = np.sqrt(kp * ks / (g * (kp + ks)))
    xt = L_t / (2.0 * lam)
    xL = L_tot / (2.0 * lam)
    ratio = np.exp(xt - xL) / xt if xL > 500.0 else (np.sinh(xt) / np.cosh(xL)) / xt
    return (kp + ks) / (1.0 + ((ks - f_s * (kp + ks)) / kp) * ratio)


def kappa_eff_ks_inf(kp, g, L_t, L_tot):
    """Exact analytical supremum lim_{ks -> inf} kappa_eff(kp, ks, g, L_t, L_tot) at f_s = 0."""
    lam_p = np.sqrt(kp / g)
    xt = L_t / (2.0 * lam_p)
    xL = L_tot / (2.0 * lam_p)
    if xL > 500.0:
        return kp * xt * np.exp(xL - xt)
    return kp * xt * np.cosh(xL) / np.sinh(xt)


def moment_W(m):
    return special.gamma(5.0 + m) * special.zeta(4.0 + m, 1.0) / (special.gamma(5.0) * special.zeta(4.0, 1.0))


def spectral_kappa_suppression(lB_over_lphs, m):
    """Exact Debye-weighted phonon conductivity suppression for Gamma_ph-s(omega) ~ omega^m."""
    if m == 0:
        return 1.0 / (1.0 + lB_over_lphs)
    xm = moment_W(m)
    def integrand(x):
        ex = np.exp(-x)
        W = (15.0 / (4.0 * np.pi**4)) * (x**4) * ex / (1.0 - ex)**2
        return W / (1.0 + lB_over_lphs * (x**m) / xm)
    val, _ = integrate.quad(integrand, 1e-6, 80.0, epsabs=1e-12, epsrel=1e-12)
    return val


def verify_theorem_3(beta_vol, v_D):
    print("\n" + "=" * 84)
    print("THEOREM 3: 4-PROBE SPINON-PHONON DECOUPLING NO-GO & SPECTRAL DETAILED BALANCE")
    print("=" * 84)

    T0 = 0.10
    kp_A = 5.77 * T0**3
    ks_A = 0.192 * T0
    kp_BH_010 = 0.042 * T0**1.75
    kp_Ni_016 = 0.0365 * 0.16**2

    g_mins = {}
    print("  Part A: Universal intrinsic g_sp(T) cross-sample no-go test (requiring Y-A kappa_eff/T(0.10K) >= 0.22):")
    for label, (yA_Lt, yA_Ltot, bh_Lt, bh_Ltot, ni_Lt, ni_Ltot) in [
        ('4-probe realistic', (1.0e-3, 1.5e-3, 0.40e-3, 0.80e-3, 1.0e-3, 2.0e-3)),
        ('2-probe worst-case', (1.0e-3, 1.0e-3, 0.40e-3, 0.40e-3, 2.0e-3, 2.0e-3)),
    ]:
        lg_min = optimize.brentq(lambda lg: kappa_eff_4probe(kp_A, ks_A, 10**lg, yA_Lt, yA_Ltot) / T0 - 0.22, 0.0, 12.0)
        g_min = 10.0**lg_min
        g_mins[label] = g_min
        pred_bh = kappa_eff_4probe(kp_BH_010, ks_A, g_min, bh_Lt, bh_Ltot) / T0
        meas_bh = kp_BH_010 / T0
        pred_ni_p0 = kappa_eff_4probe(kp_Ni_016, 0.192 * 0.16, g_min, ni_Lt, ni_Ltot) / 0.16
        pred_ni_p4 = kappa_eff_4probe(kp_Ni_016, 0.192 * 0.16, g_min * (0.16 / 0.10)**4, ni_Lt, ni_Ltot) / 0.16
        meas_ni = kp_Ni_016 / 0.16
        l_phs_max_mm = (beta_vol * T0**3 * v_D / g_min) * 1e3
        print(f"    [{label:<18}] g_min(0.10K)={g_min:.3e} W/(K m^3) (l_phs <= {l_phs_max_mm:.3f} mm):")
        print(f"      BH-C1 (0.10 K): pred={pred_bh:.4f} vs meas={meas_bh:.4f} W/(K^2 m) -> {pred_bh/meas_bh:.1f}x excess!")
        print(f"      Ni #2 (0.16 K): pred(p=0..4)=[{pred_ni_p0:.4f}, {pred_ni_p4:.4f}] vs meas={meas_ni:.4f} -> {pred_ni_p0/meas_ni:.1f}x-{pred_ni_p4/meas_ni:.1f}x excess!")
        assert pred_bh / meas_bh > 12.0 and pred_ni_p0 / meas_ni > 25.0

    val_num = kappa_eff_4probe(5.77e-3, 1e6, 5e4, 1.0e-3, 1.5e-3)
    val_lim = kappa_eff_ks_inf(5.77e-3, 5e4, 1.0e-3, 1.5e-3)
    assert abs(val_num - val_lim) / val_lim < 1e-6

    print("\n  Part B: Exact spectral detailed-balance ceiling on Sample A (<=20% phonon bending at 0.24 K, f_s=0):")
    print(f"  {'m':>2} {'L_end(mm)':>9} {'l_B(mm)':>8} {'g_max(0.10K)':>13} {'max k/T(ks=0.192)':>18} {'max k/T(ks=inf)':>16} {'obs(0.10K)':>11}")
    for m in [0, 1, 2]:
        r_max_024 = optimize.brentq(lambda r: spectral_kappa_suppression(r, m) - 0.80, 0.0, 10.0)
        r_max_010 = r_max_024 * (0.10 / 0.24)**m
        for l_B_mm, Lend_mm in [(0.099, 0.25), (0.141, 0.00), (0.141, 0.25), (0.141, 0.50), (0.274, 0.25)]:
            l_phs_min = (l_B_mm * 1e-3) / r_max_010
            g_max = beta_vol * (0.10**3) * v_D / l_phs_min
            kp_010 = 5.77 * (0.10**3) * spectral_kappa_suppression(r_max_010, m)
            ke_fin = kappa_eff_4probe(kp_010, 0.192 * 0.10, g_max, 1.0e-3, (1.0 + 2.0 * Lend_mm) * 1e-3) / 0.10
            ke_inf = kappa_eff_ks_inf(kp_010, g_max, 1.0e-3, (1.0 + 2.0 * Lend_mm) * 1e-3) / 0.10
            print(f"  {m:2d} {Lend_mm:9.2f} {l_B_mm:8.3f} {g_max:13.3e} {ke_fin:18.4f} {ke_inf:16.4f} {0.2465:11.4f}")
            if m >= 1 and Lend_mm <= 0.25:
                assert ke_inf < 0.2465, f"Expected strict ks=inf violation for m={m}, l_B={l_B_mm}, L_end={Lend_mm}"
    print("  [PASS] Theorem 3 verified: No universal g_sp(T) decouples BH/Ni while coupling Yamashita A;")
    print("         for m>=1 and L_end<=0.25 mm (even down to l_B=0.099 mm), ks->inf stays strictly below 0.2465 W/K^2m.")
    return g_mins


# ==============================================================================
# THEOREM 4: TWO-TEMPERATURE 2D OBLIQUE-CHAIN PDE (KENNY ET AL.) & LF-muSR AUDIT
# ==============================================================================
def graded_grid_1d(L, n, beta=2.0):
    """Smooth boundary-clustered 1D grid on [0, L] to resolve spinon-phonon boundary layers."""
    s = np.linspace(-1.0, 1.0, n + 1)
    x = 0.5 * L * (1.0 + np.tanh(beta * s) / np.tanh(beta))
    x[0] = 0.0
    x[-1] = L
    return x


def assemble_q1_rect(xs, ys, kxx, kyy, kxy):
    """Vectorized Q1 bilinear stiffness K and mass M matrices on tensor-product grid (xs, ys)."""
    nx, ny = len(xs) - 1, len(ys) - 1
    N = (nx + 1) * (ny + 1)
    HX, HY = np.meshgrid(np.diff(xs), np.diff(ys), indexing='ij')
    HX = HX.ravel(); HY = HY.ravel()
    ne = nx * ny
    gp = [-1.0 / np.sqrt(3.0), 1.0 / np.sqrt(3.0)]
    Ke_all = np.zeros((ne, 4, 4))
    Me_all = np.zeros((ne, 4, 4))
    detJ = 0.25 * HX * HY
    for xi in gp:
        for eta in gp:
            Nvec = 0.25 * np.array([(1 - xi) * (1 - eta), (1 + xi) * (1 - eta), (1 + xi) * (1 + eta), (1 - xi) * (1 + eta)])
            dNdx = 0.25 * np.array([-(1 - eta), (1 - eta), (1 + eta), -(1 + eta)])[None, :] * (2.0 / HX[:, None])
            dNdy = 0.25 * np.array([-(1 - xi), -(1 + xi), (1 + xi), (1 - xi)])[None, :] * (2.0 / HY[:, None])
            Ke_all += detJ[:, None, None] * (
                kxx * dNdx[:, :, None] * dNdx[:, None, :]
                + kyy * dNdy[:, :, None] * dNdy[:, None, :]
                + kxy * (dNdx[:, :, None] * dNdy[:, None, :] + dNdy[:, :, None] * dNdx[:, None, :])
            )
            Me_all += detJ[:, None, None] * np.outer(Nvec, Nvec)[None, :, :]
    ix_g, iy_g = np.meshgrid(np.arange(nx), np.arange(ny), indexing='ij')
    n0 = ix_g * (ny + 1) + iy_g
    en = np.stack([n0, n0 + (ny + 1), n0 + (ny + 1) + 1, n0 + 1], axis=-1).reshape(-1, 4)
    rows = np.repeat(en, 4, axis=1).ravel()
    cols = np.tile(en, (1, 4)).ravel()
    K = sparse.coo_matrix((Ke_all.ravel(), (rows, cols)), shape=(N, N)).tocsr()
    M = sparse.coo_matrix((Me_all.ravel(), (rows, cols)), shape=(N, N)).tocsr()
    return K, M


def _build_coupled_matrix(xs, ys, theta_deg, kp, kpar, gsp, mode='AB', eps_reg=1e-9, G_pc=None):
    N = len(xs) * len(ys)
    th = np.deg2rad(theta_deg)
    c, s = np.cos(th), np.sin(th)
    Kp, M = assemble_q1_rect(xs, ys, kp, kp, 0.0)
    if mode == 'single':
        Ka, _ = assemble_q1_rect(xs, ys, kpar * (c * c + eps_reg * s * s), kpar * (s * s + eps_reg * c * c), kpar * (1 - eps_reg) * c * s)
        A = sparse.bmat([[Kp + gsp * M, -gsp * M], [-gsp * M, Ka + gsp * M]], format='csr')
        return A, 2 * N, [0]
    elif mode == 'AB':
        Ka, _ = assemble_q1_rect(xs, ys, 0.5 * kpar * (c * c + eps_reg * s * s), 0.5 * kpar * (s * s + eps_reg * c * c), 0.5 * kpar * (1 - eps_reg) * c * s)
        Kb, _ = assemble_q1_rect(xs, ys, 0.5 * kpar * (c * c + eps_reg * s * s), 0.5 * kpar * (s * s + eps_reg * c * c), -0.5 * kpar * (1 - eps_reg) * c * s)
        A = sparse.bmat([
            [Kp + gsp * M,  -0.5 * gsp * M,      -0.5 * gsp * M],
            [-0.5 * gsp * M, Ka + 0.5 * gsp * M,  None],
            [-0.5 * gsp * M, None,                Kb + 0.5 * gsp * M],
        ], format='csr')
        return A, 3 * N, [0]
    elif mode == 'AB_4field':
        Ka, _ = assemble_q1_rect(xs, ys, 0.5 * kpar * (c * c + eps_reg * s * s), 0.5 * kpar * (s * s + eps_reg * c * c), 0.5 * kpar * (1 - eps_reg) * c * s)
        Kb, _ = assemble_q1_rect(xs, ys, 0.5 * kpar * (c * c + eps_reg * s * s), 0.5 * kpar * (s * s + eps_reg * c * c), -0.5 * kpar * (1 - eps_reg) * c * s)
        Kph = 0.5 * Kp
        A = sparse.bmat([
            [Kph + (0.5 * gsp + G_pc) * M, -G_pc * M,                      -0.5 * gsp * M,      None],
            [-G_pc * M,                    Kph + (0.5 * gsp + G_pc) * M,    None,               -0.5 * gsp * M],
            [-0.5 * gsp * M,               None,                            Ka + 0.5 * gsp * M,  None],
            [None,                         -0.5 * gsp * M,                  None,                Kb + 0.5 * gsp * M],
        ], format='csr')
        return A, 4 * N, [0, 1]
    raise ValueError(mode)


def solve_2temp_2probe(L, w, theta_deg, kp, kpar, gsp, mode='AB', nx=40, ny=40, beta=2.2, G_pc=None):
    """2-probe two-temperature FEM with PHONON-ONLY contacts (f_s=0; spinons insulating on ALL boundaries)."""
    xs = graded_grid_1d(L, nx, beta=beta)
    ys = graded_grid_1d(w, ny, beta=beta)
    N = (nx + 1) * (ny + 1)
    A, ndof, dir_blocks = _build_coupled_matrix(xs, ys, theta_deg, kp, kpar, gsp, mode=mode, G_pc=G_pc)
    is_dir = np.zeros(ndof, dtype=bool)
    u_bc = np.zeros(ndof)
    iy_all = np.arange(ny + 1)
    for b in dir_blocks:
        off = b * N
        is_dir[off + iy_all] = True; u_bc[off + iy_all] = 1.0
        is_dir[off + nx * (ny + 1) + iy_all] = True; u_bc[off + nx * (ny + 1) + iy_all] = 0.0
    free = ~is_dir
    u = u_bc.copy()
    u[free] = spsolve(A[free, :][:, free], -A[free, :][:, is_dir] @ u_bc[is_dir])
    return float(u @ (A @ u)) * (L / w)


def solve_2temp_4probe(L_t, L_tot, w, theta_deg, kp, kpar, gsp, mode='AB', nx_seg=14, ny=30):
    """4-probe two-temperature FEM: phonon-only heater/sink at x=0,L_tot (f_s=0); Tp read at interior x=L_end, L_tot-L_end."""
    L_end = 0.5 * (L_tot - L_t)
    x1 = graded_grid_1d(L_end, nx_seg, beta=1.8)
    x2 = L_end + graded_grid_1d(L_t, 2 * nx_seg, beta=1.6)
    x3 = (L_end + L_t) + graded_grid_1d(L_end, nx_seg, beta=1.8)
    xs = np.concatenate([x1[:-1], x2[:-1], x3])
    i_t1, i_t2 = nx_seg, 3 * nx_seg
    ys = graded_grid_1d(w, ny, beta=1.8)
    nx = len(xs) - 1
    N = (nx + 1) * (ny + 1)
    A, ndof, dir_blocks = _build_coupled_matrix(xs, ys, theta_deg, kp, kpar, gsp, mode=mode)
    is_dir = np.zeros(ndof, dtype=bool)
    u_bc = np.zeros(ndof)
    iy_all = np.arange(ny + 1)
    for b in dir_blocks:
        off = b * N
        is_dir[off + iy_all] = True; u_bc[off + iy_all] = 1.0
        is_dir[off + nx * (ny + 1) + iy_all] = True; u_bc[off + nx * (ny + 1) + iy_all] = 0.0
    free = ~is_dir
    u = u_bc.copy()
    u[free] = spsolve(A[free, :][:, free], -A[free, :][:, is_dir] @ u_bc[is_dir])
    Q = float(u @ (A @ u))
    Tp = u[:N].reshape(nx + 1, ny + 1)
    dT_avg = (np.trapezoid(Tp[i_t1, :], ys) - np.trapezoid(Tp[i_t2, :], ys)) / w
    dT_edge = Tp[i_t1, 0] - Tp[i_t2, 0]
    return (Q / w) * L_t / dT_avg, (Q / w) * L_t / dT_edge


def verify_theorem_4(g_mins):
    print("\n" + "=" * 84)
    print("THEOREM 4: TWO-TEMPERATURE 2D OBLIQUE-CHAIN AUDIT (KENNY ET AL.) & LF-muSR")
    print("=" * 84)

    T0 = 0.10
    kp_C1 = 0.042 * T0**1.75
    kpar_min = 0.192 * T0
    g_min_4p = g_mins['4-probe realistic']
    g_min_2p = g_mins['2-probe worst-case']

    print("  1. Graded 2D two-temperature FEM verification vs exact 1D Sanders-Walton (theta=0, f_s=0):")
    for gsp in [1e3, 1e5, g_min_4p, 1e7]:
        sw2 = kappa_eff_4probe(kp_C1, kpar_min, gsp, 400e-6, 400e-6)
        f2 = solve_2temp_2probe(400e-6, 700e-6, 0.0, kp_C1, kpar_min, gsp, mode='AB', nx=40, ny=10)
        sw4 = kappa_eff_4probe(kp_C1, kpar_min, gsp, 400e-6, 800e-6)
        f4, _ = solve_2temp_4probe(400e-6, 800e-6, 700e-6, 0.0, kp_C1, kpar_min, gsp, mode='AB', nx_seg=14, ny=10)
        assert abs(f2 - sw2) / sw2 < 2e-3 and abs(f4 - sw4) / sw4 < 5e-3
        print(f"     g={gsp:.2e}: 2-probe err={abs(f2-sw2)/sw2:.2e} | 4-probe err={abs(f4-sw4)/sw4:.2e}")

    print("\n  2. Explicit 4-field (TpA, TpB, TsA, TsB) interlayer phonon check across d = 1.837 nm (BH-C1, 32.5 deg):")
    k_3f = solve_2temp_2probe(400e-6, 700e-6, 32.5, kp_C1, kpar_min, 1e7, mode='AB', nx=32, ny=32) / T0
    for kpc_rat in [1.0, 1e-2, 1e-4, 1e-6]:
        G_pc = (kp_C1 * kpc_rat) / D_LAYER**2
        k_4f = solve_2temp_2probe(400e-6, 700e-6, 32.5, kp_C1, kpar_min, 1e7, mode='AB_4field', nx=32, ny=32, G_pc=G_pc) / T0
        diff = abs(k_4f - k_3f) / k_3f
        assert diff < 5e-4
        print(f"     kappa_pc/kappa_p = {kpc_rat:.0e} (G_pc={G_pc:.2e} W/Km^3): 3-field={k_3f:.5f}, 4-field={k_4f:.5f}, rel_diff={diff:.2e}")

    bh_oriented = [
        ('C1', 'a', 400e-6, 700e-6, 0.042 * T0**1.75),
        ('D2', 'a', 550e-6, 1000e-6, 0.019 * T0**1.69),
        ('G1', 'a', 540e-6, 575e-6, 0.021 * T0**1.70),
        ('C2', 'b', 450e-6, 975e-6, 0.033 * T0**1.58),
    ]
    th_tB = np.rad2deg(np.arctan(B_LAT / A_LAT))
    print(f"\n  3. Two-temperature oblique-chain transport (f_s=0, J_z=0, chain-aligned Sample A kpar/T=0.192):")
    print(f"     [4-probe, L_end=0.20 mm, g_min={g_min_4p:.3e} W/(K m^3)]")
    print(f"     {'Chain Model':<22} {'Sample':<7} {'meas':>7} | {'AB avg':>8} {'AB edge':>8} {'1L avg':>8} | {'AB/meas':>8} {'1L/meas':>8}")
    for mname, th_a in [(f'C2/c t_B ({th_tB:.2f} deg)', th_tB), ('Oshima t_r (32.5 deg)', 32.5)]:
        for sname, ax, Lt, wt, kps in bh_oriented:
            th = th_a if ax == 'a' else (90.0 - th_a)
            k_ab_avg, k_ab_edge = solve_2temp_4probe(Lt, Lt + 400e-6, wt, th, kps, kpar_min, g_min_4p, mode='AB', nx_seg=14, ny=30)
            k_1l_avg, _ = solve_2temp_4probe(Lt, Lt + 400e-6, wt, th, kps, kpar_min, g_min_4p, mode='single', nx_seg=14, ny=30)
            k_ab_avg /= T0; k_ab_edge /= T0; k_1l_avg /= T0; km = kps / T0
            print(f"     {mname:<22} {sname}({ax})   {km:7.4f} | {k_ab_avg:8.4f} {k_ab_edge:8.4f} {k_1l_avg:8.4f} | {k_ab_avg/km:7.1f}x {k_1l_avg/km:7.1f}x")
            if ax == 'a':
                assert k_ab_avg / km > 10.5 and k_1l_avg / km > 4.5

    print(f"\n     [2-probe worst case, L_end=0, g_min={g_min_2p:.3e} W/(K m^3)]")
    print(f"     {'Chain Model':<22} {'Sample':<7} {'meas':>7} | {'AB 2p':>8} {'1L 2p':>8} | {'AB/meas':>8} {'1L/meas':>8}")
    for mname, th_a in [(f'C2/c t_B ({th_tB:.2f} deg)', th_tB), ('Oshima t_r (32.5 deg)', 32.5)]:
        for sname, ax, Lt, wt, kps in bh_oriented:
            th = th_a if ax == 'a' else (90.0 - th_a)
            k_ab = solve_2temp_2probe(Lt, wt, th, kps, kpar_min, g_min_2p, mode='AB', nx=34, ny=34) / T0
            k_1l = solve_2temp_2probe(Lt, wt, th, kps, kpar_min, g_min_2p, mode='single', nx=34, ny=34) / T0
            km = kps / T0
            print(f"     {mname:<22} {sname}({ax})   {km:7.4f} | {k_ab:8.4f} {k_1l:8.4f} | {k_ab/km:7.1f}x {k_1l/km:7.1f}x")
            if ax == 'a':
                assert k_ab / km > 10.0 and k_1l / km > 8.0

    print("\n  4. Exact parameter regimes where Kenny et al. series-resistance suppression operates:")
    print("     (a) 4-probe BH-C1 ratio k_eff(a-axis)/k_eff(chain) vs g_sp (exhibiting intermediate-g dip):")
    for gsp in [1e3, 1e4, 1e5, g_min_4p, 1e6, 1e7, 1e9]:
        k0, _ = solve_2temp_4probe(400e-6, 800e-6, 700e-6, 0.0, kp_C1, kpar_min, gsp, mode='AB', nx_seg=12, ny=24)
        k24, _ = solve_2temp_4probe(400e-6, 800e-6, 700e-6, th_tB, kp_C1, kpar_min, gsp, mode='AB', nx_seg=12, ny=24)
        k32, _ = solve_2temp_4probe(400e-6, 800e-6, 700e-6, 32.5, kp_C1, kpar_min, gsp, mode='AB', nx_seg=12, ny=24)
        print(f"         g={gsp:.2e}: chain={k0/T0:.5f} | AB(t_B)/ch={k24/k0:.3f} | AB(t_r)/ch={k32/k0:.3f}")

    def ab_c1_32(lg):
        return solve_2temp_4probe(400e-6, 800e-6, 700e-6, 32.5, kp_C1, kpar_min, 10.0**lg, mode='AB', nx_seg=12, ny=24)[0] / T0
    g_sup_2x = 10.0**optimize.brentq(lambda lg: ab_c1_32(lg) - 2.0 * (kp_C1 / T0), 0.0, 8.0)
    g_sup_12 = 10.0**optimize.brentq(lambda lg: ab_c1_32(lg) - 1.2 * (kp_C1 / T0), 0.0, 8.0)
    print(f"         Unbroken AB BH-C1 <= 2.0x kp requires g_sp <= {g_sup_2x:.2e} ({g_min_4p/g_sup_2x:.1f}x below g_min); "
          f"<= 1.2x kp requires g_sp <= {g_sup_12:.2e} ({g_min_4p/g_sup_12:.1f}x below g_min)")
    assert g_min_4p / g_sup_2x > 14.0 and g_min_4p / g_sup_12 > 70.0

    lam_bh = np.sqrt(kp_C1 * kpar_min / (g_min_4p * (kp_C1 + kpar_min)))
    print(f"     (b) Periodic broken chains (segment length l_seg) on BH-C1 at g_min={g_min_4p:.2e} (lambda_eq={lam_bh*1e6:.2f} um):")
    for lseg_um in [10.0, 50.0, 100.0, 200.0, 500.0]:
        z = (lseg_um * 1e-6) / (2.0 * lam_bh)
        ke = (kp_C1 + kpar_min) / (1.0 + (kpar_min / kp_C1) * (np.tanh(z) / z)) / T0
        print(f"         l_seg={lseg_um:5.1f} um: k_eff/T = {ke:.5f} W/(K^2 m) ({ke/(kp_C1/T0):.2f}x kp/T)")

    k_1l_long = solve_2temp_2probe(2000e-6, 500e-6, 32.5, kp_C1, kpar_min, 1e9, mode='single', nx=50, ny=24) / T0
    k_ab_long = solve_2temp_2probe(2000e-6, 500e-6, 32.5, kp_C1, kpar_min, 1e9, mode='AB', nx=50, ny=24) / T0
    k_ser_exact = (kp_C1 * (kp_C1 + kpar_min) / (kp_C1 + kpar_min * np.sin(np.deg2rad(32.5))**2)) / T0
    k_ab_bulk = (kp_C1 + kpar_min * np.cos(np.deg2rad(32.5))**2) / T0
    print(f"     (c) Long bar (L/w=4.0, 32.5 deg, g=1e9): 1-layer={k_1l_long:.4f} (exact series limit {k_ser_exact:.4f}) "
          f"vs AB-layer={k_ab_long:.4f} (bulk cos^2 limit {k_ab_bulk:.4f}) W/(K^2 m)")
    assert k_1l_long < 1.5 * k_ser_exact and abs(k_ab_long - k_ab_bulk) / k_ab_bulk < 0.05

    J_gamma = (2.0 / 3.0) * R_GAS / GAMMA_SY
    J_chi = NA * (G_CSTAR**2) * (MUB_CGS**2) / (np.pi**2 * KB_CGS * CHI_PERP_CGS)
    RW_exp = (4.0 * np.pi**2 * KB_CGS**2 / (3.0 * G_CSTAR**2 * MUB_CGS**2)) * (CHI_PERP_CGS / (GAMMA_SY * 1e7))
    RW_ni = RW_exp * (GAMMA_SY / GAMMA_NI)

    k1D_per_um = (np.pi * KB**2 / (3.0 * HBAR)) * (1e-6 / A_PERP)
    kF_2D = np.sqrt(2.0 * np.pi / A_DIM)
    k2D_per_um = (np.pi / 6.0) * (KB**2 / HBAR) * (kF_2D / D_LAYER) * 1e-6

    lE_A_ch = 0.192 / k1D_per_um
    lE_A_tr = (0.192 / np.cos(np.deg2rad(32.5))**2) / k1D_per_um
    lE_A_tB = (0.192 / np.cos(np.deg2rad(th_tB))**2) / k1D_per_um
    lE_BH_tr_bulk = (0.002 / np.cos(np.deg2rad(32.5))**2) / k1D_per_um

    D_par = 0.95e12
    D_spin = D_par * A_CHAIN**2
    v_s_250 = (np.pi / 2.0) * (250.0 * KB) * A_CHAIN / HBAR
    l_s_musr = D_spin / v_s_250
    cs_over_T = GAMMA_SY / V_MOLAR
    kappa_einstein_T = cs_over_T * D_spin
    ratio_sep_a = (lE_A_tr * 1e-6) / l_s_musr
    ratio_sep_ch = (lE_A_ch * 1e-6) / l_s_musr

    print("\n  Part B: 1D Bethe-Ansatz Thermodynamics, Universal c=1 CFT Transport & Oshima 2024 LF-muSR:")
    print(f"    1D Heisenberg J_gamma = {J_gamma:.1f} K, J_chi = {J_chi:.1f} K; Wilson ratio R_W = {RW_exp:.3f} (Ni gamma: {RW_ni:.3f}; exact 1D = 2.000)")
    print(f"    Universal 1D c=1 (kappa_||/T)/l_E = {k1D_per_um:.4f} W/(K^2 m um) (2D spinon FS: {k2D_per_um:.4f} W/(K^2 m um))")
    print(f"    Yamashita A (0.192): l_E = {lE_A_ch:.3f} um ({lE_A_ch*1e-6/A_CHAIN:.0f} dimers, chain-aligned) | {lE_A_tr:.3f} um ({lE_A_tr*1e-6/A_CHAIN:.0f} dimers, a-axis t_r) | {lE_A_tB:.3f} um (t_B)")
    print(f"    BH C1 upper bound (<0.002): l_E < {lE_BH_tr_bulk*1e3:.2f} nm ({lE_BH_tr_bulk*1e-6/A_CHAIN:.1f} dimers, AB-coupled t_r)")
    print(f"    Oshima PRL 2024 (D_||=0.95 THz): D_spin={D_spin:.3e} m^2/s, v_s(250K)={v_s_250:.3e} m/s, l_s={l_s_musr*1e10:.3f} A ({l_s_musr/A_CHAIN:.4f} dimers)")
    print(f"    Einstein diffusive kappa_s/T = (c_s/T)*D_spin = {kappa_einstein_T:.3e} W/(K^2 m) ({kappa_einstein_T*10:.3e} mW/K^2cm)")
    print(f"    Required spin-energy decoupling if Yamashita A + Oshima coexist: l_E/l_s = {ratio_sep_ch:.0f}x (chain-aligned) to {ratio_sep_a:.0f}x (a-axis); kappa_A/kappa_diff = {0.192/kappa_einstein_T:.0f}x")

    assert ratio_sep_ch > 7000.0 and ratio_sep_a > 9000.0 and 0.192 / kappa_einstein_T > 7500.0
    assert 0.002 / kappa_einstein_T > 80.0
    print("  [PASS] Theorem 4 verified: Full two-temperature / 4-field PDE quantifies both the unbroken")
    print("         universal-g_sp excess (11-31x on C1/D2/G1) and the three regimes where Kenny series suppression works.")


def main():
    t0 = time.perf_counter()
    res_t1 = verify_theorem_1()
    beta_vol, v_D = verify_theorem_2(res_t1)
    g_mins = verify_theorem_3(beta_vol, v_D)
    verify_theorem_4(g_mins)
    dt = time.perf_counter() - t0
    print("\n" + "=" * 84)
    print(f"ALL PC-000559 VERIFICATIONS PASSED (exit 0) in {dt:.2f} s.")
    print("=" * 84)


if __name__ == '__main__':
    main()
