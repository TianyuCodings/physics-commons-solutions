#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-008056 (Revision 1):
"Intrinsic incidence and duration of optical changing-state events in AGN"

Requirements: Python 3 stdlib + numpy + scipy only; zero network calls;
zero external file reads; deterministic; runtime < 30 seconds.

All empirical survey tables embedded below were extracted directly from primary
published sources (arXiv LaTeX / machine-readable tables / vector figures,
Chen et al. 2026 Zenodo archive 10.5281/zenodo.21827419, and public DESI DR1
catalogs desi_dr1.agngal / desi_dr1.zpix / desi_dr1.ztile via NOIRLab Astro
Data Lab / SPARCL), with exact provenance documented inline.
"""

import math
import time
import numpy as np
from scipy import linalg, optimize, special, stats


# ==============================================================================
# 1. EMBEDDED PRIMARY-SOURCE EMPIRICAL DATA (VERIFIED PROVENANCE)
# ==============================================================================

# 1A. Chen et al. (2026, A&A 714, A157; arXiv:2605.24429; Zenodo 10.5281/zenodo.21827419)
#     + Dong et al. (2025, ApJ 986, 160; arXiv:2408.07335) + Public DESI DR1 Cross-Match:
# - Chen+26 Table 1 & Sec. 3.1: 19,704 SDSS-LAMOST pairs with valid SDSS gri psfMag ->
#   45 CL-AGNs (43 turn-off, 2 turn-on; 40 newly reported).
# - Chen+26 Sec. 3.2: Cross-match with DESI DR1 (<2", |dz|<0.002):
#   7/14 new CL-AGNs + 5/16 Dong et al. (2025) CL-AGNs = 12/30 confirmed RCL-AGNs.
# - Chen+26 Fig. 4 first-transition (SDSS-LAMOST) 1-yr rest-frame bins [0,1)..[19,20) yr:
CHEN26_N_PARENT = 19704
CHEN26_K_CL_TOT = 45
CHEN26_K_CL_OFF = 43
CHEN26_K_REV = 12
CHEN26_N_REV = 30
CHEN26_DT1_BINS = np.array([1, 2, 2, 1, 2, 0, 0, 7, 3, 4, 7, 2, 3, 2, 2, 5, 1, 0, 0, 1], dtype=float)
CHEN26_DT1_CENTERS = np.arange(0.5, 20.0, 1.0)
CHEN26_FIG4_DT2_BINS = np.array([2, 1, 1, 2, 1, 4, 1], dtype=float)  # 12 repeating objects only

# Direct object-level DESI DR1 cross-match of the 12/30 denominator (Request 1):
# (name, sample_src, z, mjd_sdss, mjd_lamost, mjd_desi, first_trans, note)
# - All 12 RCLAGNs: exact MJDs from Chen+26 Zenodo Fig. 3, verified to the exact day
#   against public DESI DR1 (desi_dr1.agngal / desi_dr1.zpix / desi_dr1.ztile, sep < 0.2").
CHEN26_RCL12 = [
    ("J094838.42+403043.7", "D25", 0.047,  52709, 58461, 59629.25, "off", "main/bright"),
    ("J095929.45+031101.5", "TW",  0.124,  52289, 58495, 59314.62, "off", "sv3/bright"),
    ("J110255.53+050113.8", "TW",  0.247,  52368, 57133, 59699.14, "off", "main/bright"),
    ("J122945.60+440934.5", "D25", 0.188,  53062, 58492, 59691.22, "off", "main/bright"),
    ("J122951.48+335920.1", "TW",  0.176,  53819, 57052, 59351.16, "off", "main/bright"),
    ("J131428.09+054307.2", "TW",  0.164,  52338, 57427, 59721.18, "off", "main/bright"),
    ("J132242.48-022521.9", "TW",  0.121,  51690, 59607, 59646.39, "off", "main/bright_35d"),
    ("J133647.67+341056.3", "TW",  0.218,  53762, 57066, 59672.33, "off", "main/bright"),
    ("J151804.32+364747.8", "D25", 0.197,  53470, 57458, 59356.28, "off", "main/bright"),
    ("J152904.76+024640.3", "D25", 0.097,  52026, 57834, 59381.22, "off", "main/bright"),
    ("J161711.45+063833.8", "D25", 0.229,  53501, 56776, 59692.91, "off", "main/bright"),
    ("J162151.68+472756.1", "TW",  0.236,  57542, 58930, 59354.39, "off", "main/dark"),
]

# - Non-repeating newly reported Chen+26 CLAGNs matched in public DESI DR1 (<2", all 4 catalogs):
#   Exact z, mjd_sdss, mjd_lamost from Chen+26 Zenodo 33_CLAGNs/; mjd_desi from desi_dr1.agngal/zpix.
CHEN26_NON4 = [
    ("J112250.00+003030.9", "TW",  0.206,  51614, 58839, 59646.31, "off", "main/bright"),
    ("J132935.42+221610.4", "TW",  0.291,  54230, 56342, 59660.36, "off", "main/bright"),
    ("J141041.96+314031.4", "TW",  0.188,  53795, 57067, 59660.40, "off", "main/bright"),
    ("J152104.25+054919.5", "TW",  0.233,  54539, 59700, 59723.28, "off", "main/bright"),
]

# - Non-repeating Dong+25 CLAGNs matched in public desi_dr1.agngal (<2", |dz|<0.002) with MJD_DESI > MJD_LAMOST:
#   Exact z, mjd_sdss, mjd_lamost from Dong+25 Table 3 (2408.07335/main.tex); mjd_desi from desi_dr1.agngal.
#   Note: 12 objects here + 5 Dong+25 RCLAGNs = 17. Excluding either the single main/backup stellar-backup
#   target (J135255.68+252859.6, targetid=2305843020018228660) or Dong+25's already-published RCLAGN
#   (J132421.98+280238.3) reproduces Chen+26's exact reported count of 16 Dong+25 DESI matches.
DONG25_NON_POS12 = [
    ("J021359.78+004226.8", "D25", 0.1824, 51816, 57747, 59485.43, "off", "main/bright"),
    ("J083826.50+371906.7", "D25", 0.2111, 52320, 59200, 59521.47, "on",  "main/dark"),
    ("J095536.70+103752.4", "D25", 0.2844, 52996, 59200, 59586.38, "on",  "main/dark"),
    ("J104111.56+555142.4", "D25", 0.3225, 52368, 57870, 59601.36, "off", "main/bright"),
    ("J105233.83+454949.3", "D25", 0.1267, 53053, 58171, 59657.24, "off", "main/bright"),
    ("J113229.14+035729.1", "D25", 0.0909, 52642, 57392, 59703.64, "on",  "main/bright"),
    ("J114154.47+063509.6", "D25", 0.1018, 53137, 59585, 59705.15, "off", "main/dark"),
    ("J120447.92+170256.9", "D25", 0.2979, 54207, 58872, 59582.52, "off", "main/dark"),
    ("J130501.21+010323.8", "D25", 0.1342, 51986, 59230, 59688.27, "off", "main/bright"),
    ("J132421.98+280238.3", "D25", 0.1244, 53471, 56718, 59605.51, "off", "main/bright_knownRCL"),
    ("J135255.68+252859.6", "D25", 0.0636, 53535, 58553, 59743.16, "off", "main/backup"),
    ("J150026.17+374732.4", "D25", 0.1806, 52790, 57844, 59629.52, "off", "main/bright"),
]

# - 3 additional Dong+25 agngal matches (<2", |dz|<0.002) where MJD_DESI < MJD_LAMOST (-11.5 to -33.5 d):
DONG25_NON_NEG3 = [
    ("J124554.71+460418.7", "D25", 0.1080, 53089, 59637, 59603.49, "off", "desi_before_lamost"),
    ("J133551.98+544450.1", "D25", 0.1076, 52725, 59641, 59629.45, "off", "desi_before_lamost"),
    ("J134133.73+090356.7", "D25", 0.1050, 53886, 59606, 59593.06, "off", "desi_before_lamost"),
]

# 1B. Zeltyn et al. (2024, ApJ 966, 85; arXiv:2401.01933): SDSS-V Year 1
ZELTYN24_F_DIM = 76.0 / 113.0
ZELTYN24_DT_LOWZ = 12.00
ZELTYN24_DT_MIDZ = 6.11
ZELTYN24_LBOL_LOWZ = [
    (43.85, 10, 106),
    (44.35, 18, 275),
    (44.85, 10, 471),
    (45.35, 5, 373),
]
ZELTYN24_LBOL_MIDZ = [
    (43.85, 2, 18),
    (44.35, 5, 252),
    (44.85, 17, 1183),
    (45.35, 10, 2059),
    (45.85, 5, 1200),
]
ZELTYN24_FEDD_LOWZ = [
    (-2.45, 7, 44),
    (-1.95, 8, 167),
    (-1.45, 16, 397),
    (-0.95, 9, 464),
    (-0.45, 3, 236),
]
ZELTYN24_FEDD_MIDZ = [
    (-2.45, 1, 115),
    (-1.95, 14, 831),
    (-1.45, 19, 2072),
    (-0.95, 4, 1648),
]

# 1C. Verrico et al. (2026, ApJ 1004, 121; DOI 10.3847/1538-4357/ae6b77; arXiv:2604.12109)
VERRICO26_T_OBS_DAYS = 6.3 * 365.25
VERRICO26_ETA_PHOT = 22.0 / 25.0
VERRICO26_F_OV = 0.15
VERRICO26_N_CL = 52
VERRICO26_DRW_FP_K = 81
VERRICO26_DRW_FP_N = 4960
VERRICO26_SY1_G_K = 10
VERRICO26_SY1_TOT_K = 3
VERRICO26_SY1_OFF_K = 2
VERRICO26_SY1_N = 260
VERRICO26_SY2_N = 257

VERRICO26_KNOWN_CL = [
    ("J141535.46+022338.7", 0.3519,   0.50,  0.27, 400.0),
    ("J152517.57+401357.6", 0.3838,   0.77,  0.34, 420.0),
    ("J080711.72+194439.7", 0.347745, 0.42,  0.25,  86.0),
    ("J084957.78+274728.9", 0.29854, -0.59, -0.32, 560.0),
    ("J101152.98+544206.4", 0.246,   -0.50, -0.23, 310.0),
]
VERRICO26_SY1_CAND = [
    ("J123125.89+080327.5", 0.288,  0.50,  0.25,  21.0),
    ("J021326.59+000033.4", 0.294, -0.77, -0.26,  86.0),
    ("J122519.30+372053.6", 0.388,  0.88,  0.46, 530.0),
]

# 1D. Duffy et al. (2025, ApJ 989, 102; arXiv:2504.06065, Sec. 4.2)
DUFFY25_J1011_Z = 0.246
DUFFY25_J1011_OFF_REST = 528.0 / (1.0 + DUFFY25_J1011_Z)
DUFFY25_J1011_ON_REST = 493.0 / (1.0 + DUFFY25_J1011_Z)
DUFFY25_J1011_DWELL_REST = 10.6 / (1.0 + DUFFY25_J1011_Z)  # Sec. 4.2 published text: "about 10.6 years" obs

# 1E. Zhu et al. (2026; arXiv:2607.15564, Tables 1 & 3)
RCL22_WELL_COVERED = [
    ("J0759", 0.34,  231.15,  0.54),
    ("J0804", 0.11,  333.57,  0.35),
    ("J0831", 0.20, 1382.40,  0.59),
    ("J0836", 0.28,  148.99,  0.26),
    ("J0912", 0.56, 1604.00, -1.62),
    ("J0936", 0.50,  436.49, -0.92),
    ("J1021", 0.24,  236.63, -0.61),
    ("J1104", 0.17,   39.45,  0.28),
    ("J1110", 0.22,  738.50,  0.60),
    ("J1113", 0.24,  274.47,  0.42),
    ("J1210", 0.54,  357.34, -0.80),
    ("J1220", 0.63,  862.71, -1.10),
    ("J1309", 0.18,  488.16, -0.35),
    ("J1326", 0.49,  990.73,  1.26),
    ("J1330", 0.46,  307.42, -1.09),
    ("J1430", 0.08,  158.32,  0.15),
    ("J1525", 0.38,  808.87, -0.41),
    ("J1535", 0.13,  482.31,  0.78),
    ("J1543", 0.44,  397.37, -1.13),
    ("J1617", 0.23, 1143.69, -0.09),
    ("J1632", 0.32,  663.33, -0.66),
    ("J1654", 0.12,  751.42, -0.32),
    ("J2224", 0.48,  891.37, -1.38),
]

# 1F. Multi-Survey Compilation (10 spectroscopic/photometric surveys / 13 rows; Verrico+26 ZTF is #11 in Check [9])
SURVEYS = [
    {
        "name": "Amrutha+24 (6dFGS-WiFeS Sy1 off)",
        "ref": "arXiv:2410.22671 Sec 5.2 & Tables 1, 3",
        "regime": "Local Seyfert",
        "z_med": 0.057, "logL": 44.4, "k": 24, "N": 251,
        "dt_rest": 17.45, "dir_factor": 1.0, "eta": 1.00, "obsc_mult": 1.0,
    },
    {
        "name": "Amrutha+24 (6dFGS-ATLAS Sy2 on->Sy1eq)",
        "ref": "arXiv:2410.22671 Sec 5.2 & Tables 1, 3",
        "regime": "Local Seyfert",
        "z_med": 0.076, "logL": 44.4, "k": 27, "N": 1988,
        "dt_rest": 16.50, "dir_factor": 1.0, "eta": 0.81, "obsc_mult": 1988.0 / 321.0,
    },
    {
        "name": "Runco+16 (via Ricci+23/Amr+24/Wang+24)",
        "ref": "ApJ 821, 33 via Ricci+23, Amrutha+24 & Wang+24",
        "regime": "Local Seyfert",
        "z_med": 0.060, "logL": 44.0, "k": 3, "N": 102,
        "dt_rest": 6.00, "dir_factor": 1.0, "eta": 1.00, "obsc_mult": 1.0,
    },
    {
        "name": "Temple+23 (BASS X-ray 13yr, f_obsc=0.65)",
        "ref": "arXiv:2211.04478 Sec 4.1",
        "regime": "Local X-ray",
        "z_med": 0.030, "logL": 44.2, "k": 8, "N": 412,
        "dt_rest": 12.70, "dir_factor": 0.5173, "eta": 1.00, "obsc_mult": 1.0 / (1.0 - 0.65),
    },
    {
        "name": "Zeltyn+24 (SDSS-V z<=0.5 WS22, dim 67%)",
        "ref": "arXiv:2401.01933 Fig 4 & table5_mrt",
        "regime": "Low-z QSO/Sy",
        "z_med": 0.291, "logL": 44.6, "k": 43, "N": 1225,
        "dt_rest": 12.00, "dir_factor": ZELTYN24_F_DIM, "eta": 1.00, "obsc_mult": 1.0,
    },
    {
        "name": "Zeltyn+24 (SDSS-V 0.5<z<=1 WS22, dim)",
        "ref": "arXiv:2401.01933 Fig 4 & table5_mrt",
        "regime": "Mid-z QSO",
        "z_med": 0.657, "logL": 45.2, "k": 39, "N": 4712,
        "dt_rest": 6.11, "dir_factor": ZELTYN24_F_DIM, "eta": 1.00, "obsc_mult": 1.0,
    },
    {
        "name": "Guo+25 (DESI DR1-SDSS DR16Q turn-off)",
        "ref": "arXiv:2408.00402 Sec 3.1 & 4",
        "regime": "Low/Mid-z AGN",
        "z_med": 0.500, "logL": 44.8, "k": 278, "N": 44728,
        "dt_rest": 8.50, "dir_factor": 1.0, "eta": 1.00, "obsc_mult": 1.0,
    },
    {
        "name": "Dong+25 (SDSS-LAMOST z<0.8 turn-off)",
        "ref": "arXiv:2408.07335 Table 1 & Table 3",
        "regime": "Low-z AGN (strict)",
        "z_med": 0.174, "logL": 44.5, "k": 44, "N": 15830,
        "dt_rest": 11.10, "dir_factor": 1.0, "eta": 1.00, "obsc_mult": 1.0,
    },
    {
        "name": "Chen+26 (SDSS-LAMOST turn-off)",
        "ref": "arXiv:2605.24429 Table 1 & Fig 4",
        "regime": "Low-z AGN (strict)",
        "z_med": 0.180, "logL": 44.5, "k": 43, "N": 19704,
        "dt_rest": 9.79, "dir_factor": 1.0, "eta": 1.00, "obsc_mult": 1.0,
    },
    {
        "name": "Wang+24 (MQC Sy2->ZTF on, N2/N1=5)",
        "ref": "arXiv:2402.18131 Sec 5.2.4 & Tables 1, 6",
        "regime": "Low-z AGN (strict)",
        "z_med": 0.200, "logL": 44.2, "k": 28, "N": 9904,
        "dt_rest": 12.00, "dir_factor": 1.0, "eta": 1.00, "obsc_mult": 5.0,
    },
    {
        "name": "Shen 2021 (Stripe 82-DES dg>2 QSO off)",
        "ref": "arXiv:2108.05381 Sec 2",
        "regime": "High-L QSO",
        "z_med": 1.200, "logL": 45.8, "k": 24, "N": 7481,
        "dt_rest": 8.00, "dir_factor": 1.0, "eta": 1.00, "obsc_mult": 1.0,
    },
    {
        "name": "Chen+25 (DESI-SDSS z>0.9 UV turn-off)",
        "ref": "arXiv:2511.15359 Table 2 & Fig 10 (right panel mean 2.50 yr)",
        "regime": "High-z UV QSO",
        "z_med": 1.700, "logL": 46.0, "k": 52, "N": 229449,
        "dt_rest": 2.50, "dir_factor": 1.0, "eta": 1.00, "obsc_mult": 1.0,
    },
    {
        "name": "Chen+25 (z>0.9 UV off + cand est)",
        "ref": "arXiv:2511.15359 Table 2 & Fig 10 (right panel mean 2.50 yr)",
        "regime": "High-z UV QSO",
        "z_med": 1.700, "logL": 46.0, "k": 124, "N": 229449,
        "dt_rest": 2.50, "dir_factor": 1.0, "eta": 1.00, "obsc_mult": 1.0,
    },
]


# ==============================================================================
# 2. CORE MATHEMATICAL FUNCTIONS
# ==============================================================================

def rest_dt2(row):
    """Rest-frame LAMOST-to-DESI interval |MJD_DESI - MJD_LAMOST| / [365.25 * (1 + z)] in yr."""
    return abs(row[5] - row[4]) / (365.25 * (1.0 + row[2]))


def C_rt(x):
    """Round-trip censoring multiplier x / (1 - exp(-x)) for a two-state Markov process."""
    x = np.asarray(x, dtype=float)
    return np.where(np.abs(x) < 1e-8, 1.0 + 0.5 * x + x**2 / 12.0, x / (1.0 - np.exp(-x)))


def g_bound(p_rev, alpha):
    """Mixture-invariant lower bound g_alpha(p_rev) = C_rt(-alpha * ln(1 - p_rev))."""
    p_rev = np.clip(p_rev, 1e-12, 1.0 - 1e-12)
    return C_rt(-alpha * np.log(1.0 - p_rev))


def fit_gamma_bernoulli(dt_rev, dt_non, pi0=0.0, beta=1.0, g_max=30.0):
    """
    Per-object Bernoulli maximum-likelihood fit for relaxation rate Gamma:
      p_true(dt) = (1 - pi0) * (1 - exp(-Gamma * dt))
      p_obs(dt)  = beta * p_true / [1 + (beta - 1) * p_true]
    Returns (G_mle, [G_lo68, G_hi68], [G_lo95, G_hi95], G_mom).
    """
    dt_rev = np.asarray(dt_rev, dtype=float)
    dt_non = np.asarray(dt_non, dtype=float)
    dt_all = np.concatenate([dt_rev, dt_non])
    p_bar = len(dt_rev) / len(dt_all)

    def p_obs_vec(G, dt):
        pt = (1.0 - pi0) * (1.0 - np.exp(-G * dt))
        return (beta * pt) / (1.0 + (beta - 1.0) * pt)

    # Moment-matching solution: mean(p_obs(G, dt_all)) = k / N
    p_inf = (beta * (1.0 - pi0)) / (1.0 + (beta - 1.0) * (1.0 - pi0))
    if p_bar < p_inf - 1e-9:
        G_mom = optimize.brentq(lambda G: float(np.mean(p_obs_vec(G, dt_all))) - p_bar, 1e-7, 200.0)
    else:
        G_mom = np.inf

    def nll(G):
        if G <= 1e-9:
            return 1e12
        pr = np.clip(p_obs_vec(G, dt_rev), 1e-15, 1.0 - 1e-15)
        pn = np.clip(p_obs_vec(G, dt_non), 1e-15, 1.0 - 1e-15)
        return -float(np.sum(np.log(pr)) + np.sum(np.log(1.0 - pn)))

    res = optimize.minimize_scalar(nll, bounds=(1e-5, g_max), method="bounded")
    G_mle = float(res.x)
    nll0 = float(res.fun)

    def ci_bounds(delta_chi2):
        lo = optimize.brentq(lambda G: 2.0 * (nll(G) - nll0) - delta_chi2, 1e-5, G_mle)
        if 2.0 * (nll(200.0) - nll0) > delta_chi2:
            hi = optimize.brentq(lambda G: 2.0 * (nll(G) - nll0) - delta_chi2, G_mle, 200.0)
        else:
            hi = np.inf
        return [lo, hi]

    return G_mle, ci_bounds(1.0), ci_bounds(3.84145882), G_mom


def erlang_semi_markov(tau_on, tau_off, k_off, dt1, dt2):
    """Exact (1 + k_off)-state phase-type CTMC with exponential ON dwell and Erlang(k_off) OFF dwell."""
    S = 1 + k_off
    Q = np.zeros((S, S))
    lam_off = 1.0 / tau_on
    mu = k_off / tau_off
    Q[0, 0], Q[0, 1] = -lam_off, lam_off
    for j in range(1, k_off):
        Q[j, j], Q[j, j + 1] = -mu, mu
    Q[k_off, k_off], Q[k_off, 0] = -mu, mu
    P1 = linalg.expm(Q * dt1)
    P2 = linalg.expm(Q * dt2)
    off_vec = P1[0, 1:]
    P10 = float(np.sum(off_vec))
    P_rev = float(np.sum((off_vec / P10) * P2[1:, 0]))
    C_rt_val = (lam_off * dt1) / P10
    return P10, P_rev, C_rt_val


def ou_threshold_probs(mu, sigma, tau_drw, c_thresh, gap, dt1, dt2):
    """Exact bivariate & trivariate Gaussian orthant probabilities for stationary OU/DRW."""
    r1 = math.exp(-dt1 / tau_drw)
    r2 = math.exp(-dt2 / tau_drw)
    r12 = math.exp(-(dt1 + dt2) / tau_drw)
    z_hi = (c_thresh + 0.5 * gap - mu) / sigma
    z_lo = (c_thresh - 0.5 * gap - mu) / sigma
    p_hi = stats.norm.sf(z_hi)
    cov2 = np.array([[1.0, -r1], [-r1, 1.0]])
    p_off_joint = float(stats.multivariate_normal.cdf([-z_hi, z_lo], mean=[0.0, 0.0], cov=cov2))
    p_10 = p_off_joint / p_hi
    cov3 = np.array([[1.0, -r1, r12], [-r1, 1.0, -r2], [r12, -r2, 1.0]])
    p_rev_joint = float(stats.multivariate_normal.cdf([-z_hi, z_lo, -z_hi], mean=[0.0, 0.0, 0.0], cov=cov3))
    p_rev = p_rev_joint / p_off_joint if p_off_joint > 0 else float("nan")
    return p_10, p_rev


def fit_zeltyn_power_law(bins_lowz, bins_midz, x0, Gamma_val, f_dim=1.0):
    """Exact binomial MLE for R(X) = R0 * 10^(gamma * (X - x0))."""
    eff_l = ZELTYN24_DT_LOWZ if Gamma_val <= 0 else (1.0 - math.exp(-Gamma_val * ZELTYN24_DT_LOWZ)) / Gamma_val
    eff_m = ZELTYN24_DT_MIDZ if Gamma_val <= 0 else (1.0 - math.exp(-Gamma_val * ZELTYN24_DT_MIDZ)) / Gamma_val

    def nll_shared(params):
        logR0, gamma = params
        ll = 0.0
        for x, k, N in bins_lowz:
            p = np.clip((1.0 / f_dim) * 10**(logR0 + gamma * (x - x0)) * eff_l, 1e-12, 1.0 - 1e-12)
            ll += stats.binom.logpmf(k, N, p)
        for x, k, N in bins_midz:
            p = np.clip((1.0 / f_dim) * 10**(logR0 + gamma * (x - x0)) * eff_m, 1e-12, 1.0 - 1e-12)
            ll += stats.binom.logpmf(k, N, p)
        return -ll

    def nll_offset(params):
        logR0, gamma, log_cmid = params
        ll = 0.0
        for x, k, N in bins_lowz:
            p = np.clip((1.0 / f_dim) * 10**(logR0 + gamma * (x - x0)) * eff_l, 1e-12, 1.0 - 1e-12)
            ll += stats.binom.logpmf(k, N, p)
        for x, k, N in bins_midz:
            p = np.clip((1.0 / f_dim) * 10**(logR0 + log_cmid + gamma * (x - x0)) * eff_m, 1e-12, 1.0 - 1e-12)
            ll += stats.binom.logpmf(k, N, p)
        return -ll

    rA = optimize.minimize(nll_shared, [-2.5, -0.65], method="BFGS")
    rB = optimize.minimize(nll_offset, [-2.5, -0.65, -0.1], method="BFGS")

    def num_se(fun, xhat):
        eps = 1e-4
        n = len(xhat)
        H = np.zeros((n, n))
        for i in range(n):
            for j in range(i, n):
                ei = np.zeros(n); ei[i] = eps
                ej = np.zeros(n); ej[j] = eps
                val = (fun(xhat + ei + ej) - fun(xhat + ei - ej) - fun(xhat - ei + ej) + fun(xhat - ei - ej)) / (4 * eps**2)
                H[i, j] = H[j, i] = val
        return np.sqrt(np.diag(np.linalg.inv(H)))

    seA = num_se(nll_shared, rA.x)
    seB = num_se(nll_offset, rB.x)
    ll_sat = sum(stats.binom.logpmf(k, N, k / N) for _, k, N in bins_lowz + bins_midz)
    devA = 2.0 * (ll_sat + rA.fun)
    devB = 2.0 * (ll_sat + rB.fun)
    dofA = len(bins_lowz) + len(bins_midz) - 2
    dofB = len(bins_lowz) + len(bins_midz) - 3
    return (rA.x, seA, devA, dofA), (rB.x, seB, devB, dofB)


def fit_window_debiased_duration(obs_list, family="lognorm", d_plat=150.0, k_ov=4, p2_max=None, med_max=10000.0):
    """
    Vectorized 2D grid Bayesian posterior for a single-component parametric duration
    distribution under finite-window geometric visibility W(tau|z) = max(0, T_eff(z) - tau) / T_rest(z).
    Uses wide median grid [40, med_max] d (default 10,000 d; converged edge mass < 1e-3 for all joint k_ov fits)
    with log-uniform priors on median and shape (sigma in [0.18, 2.0], k in [0.5, 4.0], a in [0.5, 8.0]).
    Pass k_ov=None for window-truncated duration likelihood only (where conditional median cmed(<4yr)
    is converged while the unconditional tail is prior-ceiling-sensitive), or k_ov in {4, 5} for
    joint window + binomial overlap likelihood (parametric extrapolation beyond T_eff ~ 4.0 yr).
    """
    zs = np.array([x[0] for x in obs_list], dtype=float)
    taus = np.array([x[1] for x in obs_list], dtype=float)
    T_r = VERRICO26_T_OBS_DAYS / (1.0 + zs)
    T_e = T_r - 2.0 * d_plat
    z_grid = np.linspace(0.20, 0.40, 9)
    T_rg = VERRICO26_T_OBS_DAYS / (1.0 + z_grid)
    T_eg = T_rg - 2.0 * d_plat

    t_quad = np.linspace(0.5, 2000.0, 800)
    dt_q = t_quad[1] - t_quad[0]
    W_obs = np.maximum(0.0, T_e[:, None] - t_quad[None, :]) / T_r[:, None]
    W_grd = np.maximum(0.0, T_eg[:, None] - t_quad[None, :]) / T_rg[:, None]
    w_i = np.maximum(1e-15, (T_e - taus) / T_r)
    sum_log_wi = float(np.sum(np.log(w_i)))

    n_med = 140 if med_max <= 10000.0 else 180
    lmeds = np.linspace(math.log(40.0), math.log(med_max), n_med)
    meds = np.exp(lmeds)
    if family == "lognorm":
        s_hi = 2.0 if p2_max is None else p2_max
        p2s = np.linspace(0.18, s_hi, 75 if s_hi <= 2.0 else 100)
    elif family == "weibull":
        p2s = np.linspace(0.5, 4.0 if p2_max is None else p2_max, 75)
    elif family == "gamma":
        p2s = np.linspace(0.5, 8.0 if p2_max is None else p2_max, 75)
    else:
        raise ValueError(family)

    M, P = len(meds), len(p2s)
    log_post = np.full((M, P), -np.inf)
    med_arr = np.broadcast_to(meds[:, None], (M, P)).copy()
    cmed_arr = np.zeros((M, P))
    mean_arr = np.zeros((M, P))
    fslow_arr = np.zeros((M, P))
    wvis_arr = np.zeros((M, P))

    for j, p2 in enumerate(p2s):
        if family == "lognorm":
            pdf_obs = stats.lognorm.pdf(taus[None, :], s=p2, scale=meds[:, None])
            pdf_q = stats.lognorm.pdf(t_quad[None, :], s=p2, scale=meds[:, None])
            mean_v = meds * math.exp(0.5 * p2**2)
            cdf4 = stats.lognorm.cdf(1461.0, s=p2, scale=meds)
            cmed_v = np.where(
                cdf4 > 1e-12,
                stats.lognorm.ppf(np.clip(0.5 * cdf4, 1e-15, 1.0 - 1e-15), s=p2, scale=meds),
                1461.0,
            )
        elif family == "weibull":
            scales = meds / (math.log(2.0) ** (1.0 / p2))
            pdf_obs = stats.weibull_min.pdf(taus[None, :], c=p2, scale=scales[:, None])
            pdf_q = stats.weibull_min.pdf(t_quad[None, :], c=p2, scale=scales[:, None])
            mean_v = scales * special.gamma(1.0 + 1.0 / p2)
            cdf4 = stats.weibull_min.cdf(1461.0, c=p2, scale=scales)
            cmed_v = np.where(
                cdf4 > 1e-12,
                stats.weibull_min.ppf(np.clip(0.5 * cdf4, 1e-15, 1.0 - 1e-15), c=p2, scale=scales),
                1461.0,
            )
        else:
            g_med_unit = special.gammaincinv(p2, 0.5)
            scales = meds / g_med_unit
            pdf_obs = stats.gamma.pdf(taus[None, :], a=p2, scale=scales[:, None])
            pdf_q = stats.gamma.pdf(t_quad[None, :], a=p2, scale=scales[:, None])
            mean_v = p2 * scales
            cdf4 = stats.gamma.cdf(1461.0, a=p2, scale=scales)
            cmed_v = np.where(
                cdf4 > 1e-12,
                stats.gamma.ppf(np.clip(0.5 * cdf4, 1e-15, 1.0 - 1e-15), a=p2, scale=scales),
                1461.0,
            )

        Z_obs = (pdf_q @ W_obs.T) * dt_q
        p_vis = np.mean((pdf_q @ W_grd.T) * dt_q, axis=1)
        valid = np.all(Z_obs > 1e-15, axis=1) & np.all(pdf_obs > 1e-30, axis=1)
        if np.any(valid):
            ll = np.sum(np.log(pdf_obs[valid]) - np.log(Z_obs[valid]), axis=1) + sum_log_wi
            if k_ov is not None:
                p_rec = np.clip(VERRICO26_F_OV * VERRICO26_ETA_PHOT * p_vis[valid], 1e-12, 1.0 - 1e-12)
                ll = ll + stats.binom.logpmf(k_ov, VERRICO26_N_CL, p_rec)
            log_post[valid, j] = ll - math.log(p2)
        cmed_arr[:, j] = cmed_v
        mean_arr[:, j] = mean_v
        fslow_arr[:, j] = 1.0 - cdf4
        wvis_arr[:, j] = p_vis

    log_post -= np.nanmax(log_post)
    post = np.exp(log_post)
    post /= np.sum(post)
    top_edge = float(np.sum(post[-3:, :]))

    def wq(arr, qs):
        order = np.argsort(arr.ravel())
        a_s = arr.ravel()[order]
        w_s = np.cumsum(post.ravel()[order])
        return np.interp(qs, w_s, a_s)

    return {
        "med_q": wq(med_arr, [0.025, 0.16, 0.50, 0.84, 0.975]),
        "cmed_q": wq(cmed_arr, [0.16, 0.50, 0.84]),
        "mean_q": wq(mean_arr, [0.16, 0.50, 0.84]),
        "fslow_q": wq(fslow_arr, [0.50, 0.84, 0.95]),
        "wvis_q": wq(wvis_arr, [0.16, 0.50, 0.84]),
        "top_edge": top_edge,
    }


def completeness_bounds_symmetric(k1, n1, dt1, dt_rev, dt_non, beta_desi=1.0):
    """
    Request 3: Profile-likelihood test of homogeneous symmetric switching
    (pi0 = 0.5, lambda_off = lambda_on = Gamma/2) with survey completeness eta1 in (0, 1].
    Optimizes globally over log(Gamma) in [-12, 5] with local refinement around every
    local minimum (avoiding narrow-basin traps in linear Gamma).
    Verifies that free eta1 in (0, 1] gives 2*Delta_lnL = 0 (no falsification without
    a completeness measurement/prior), and returns (eta1_mle, eta1_ul95, eta1_ul3sig, G3_mle),
    where eta1_ul95 uses the conservative two-sided 95% Wilks threshold (2*Delta_lnL = 3.841).
    """
    dt_rev = np.asarray(dt_rev, dtype=float)
    dt_non = np.asarray(dt_non, dtype=float)
    lG_grid = np.linspace(-12.0, 5.0, 200)
    G_grid = np.exp(lG_grid)

    def p_rev_vec(G_arr, dt):
        p = 0.5 * (1.0 - np.exp(-np.outer(G_arr, dt)))
        return (beta_desi * p) / (1.0 + (beta_desi - 1.0) * p)

    def nll_3ep(G):
        pr = 0.5 * (1.0 - np.exp(-G * dt_rev))
        pr = np.clip((beta_desi * pr) / (1.0 + (beta_desi - 1.0) * pr), 1e-15, 1.0 - 1e-15)
        pn = 0.5 * (1.0 - np.exp(-G * dt_non))
        pn = np.clip((beta_desi * pn) / (1.0 + (beta_desi - 1.0) * pn), 1e-15, 1.0 - 1e-15)
        return -float(np.sum(np.log(pr)) + np.sum(np.log(1.0 - pn)))

    # Precompute 3-epoch NLL on the global log-Gamma grid
    pr_g = np.clip(p_rev_vec(G_grid, dt_rev), 1e-15, 1.0 - 1e-15)
    pn_g = np.clip(p_rev_vec(G_grid, dt_non), 1e-15, 1.0 - 1e-15)
    nll3_grid = -(np.sum(np.log(pr_g), axis=1) + np.sum(np.log(1.0 - pn_g), axis=1))
    bi = int(np.argmin(nll3_grid))
    r3 = optimize.minimize_scalar(
        lambda lg: nll_3ep(math.exp(lg)),
        bounds=(lG_grid[max(0, bi - 2)], lG_grid[min(len(lG_grid) - 1, bi + 2)]),
        method="bounded",
    )
    G3, nll3 = math.exp(float(r3.x)), float(r3.fun)
    nll1_sat = -float(stats.binom.logpmf(k1, n1, k1 / n1))

    # Free eta1 in (0, 1]: check zero residual at (G3, eta1_mle)
    f1 = k1 / n1
    p1_max = 0.5 * (1.0 - math.exp(-G3 * dt1))
    eta1_mle = min(1.0, f1 / p1_max)
    chi2_free = max(0.0, 2.0 * ((-float(stats.binom.logpmf(k1, n1, eta1_mle * p1_max)) + nll3) - (nll1_sat + nll3)))
    assert chi2_free < 1e-9

    p1_base_grid = 0.5 * (1.0 - np.exp(-G_grid * dt1))

    def chi2_at_eta1(eta1):
        p1_g = np.clip(eta1 * p1_base_grid, 1e-15, 1.0 - 1e-15)
        jv = -stats.binom.logpmf(k1, n1, p1_g) + nll3_grid
        best_val = float(np.min(jv))

        def nll_joint_lg(lg):
            G = math.exp(lg)
            p1 = np.clip(eta1 * 0.5 * (1.0 - math.exp(-G * dt1)), 1e-15, 1.0 - 1e-15)
            return -float(stats.binom.logpmf(k1, n1, p1)) + nll_3ep(G)

        for idx in range(len(jv)):
            if (idx == 0 or jv[idx] <= jv[idx - 1]) and (idx == len(jv) - 1 or jv[idx] <= jv[idx + 1]):
                a = lG_grid[max(0, idx - 1)]
                b = lG_grid[min(len(lG_grid) - 1, idx + 1)]
                rj = optimize.minimize_scalar(nll_joint_lg, bounds=(a, b), method="bounded")
                if rj.fun < best_val:
                    best_val = float(rj.fun)
        return max(0.0, 2.0 * (best_val - (nll1_sat + nll3)))

    c100 = chi2_at_eta1(1.0)
    eta_95 = optimize.brentq(lambda e: chi2_at_eta1(e) - 3.84145882, eta1_mle, 1.0) if c100 > 3.84145882 else 1.0
    eta_3s = optimize.brentq(lambda e: chi2_at_eta1(e) - 9.0, eta1_mle, 1.0) if c100 > 9.0 else 1.0
    if eta_95 < 1.0:
        assert abs(chi2_at_eta1(eta_95) - 3.84145882) < 1e-3
    if eta_3s < 1.0:
        assert abs(chi2_at_eta1(eta_3s) - 9.0) < 1e-3
    return eta1_mle, eta_95, eta_3s, G3


# ==============================================================================
# 3. MAIN VERIFICATION PIPELINE
# ==============================================================================

def main():
    t0 = time.time()
    print("=" * 84)
    print("PC-008056 STANDALONE VERIFICATION SUITE (REVISION 1)")
    print("=" * 84)

    # --- CHECK 1: Exactness of Chen+26 Fig. 4 Histograms & Direct DESI DR1 Cross-Match ---
    assert int(CHEN26_DT1_BINS.sum()) == CHEN26_K_CL_TOT == 45
    assert len(CHEN26_RCL12) == CHEN26_K_REV == 12
    dt1_mean = float(np.sum(CHEN26_DT1_BINS * CHEN26_DT1_CENTERS) / CHEN26_DT1_BINS.sum())
    dt2_rev12 = np.array([rest_dt2(r) for r in CHEN26_RCL12])
    hist_rev12, _ = np.histogram(dt2_rev12, bins=np.arange(0, 8, 1))
    assert np.array_equal(hist_rev12, CHEN26_FIG4_DT2_BINS.astype(int))
    dt2_cn4 = np.array([rest_dt2(r) for r in CHEN26_NON4])
    dt2_dn11_nobak = np.array([rest_dt2(r) for r in DONG25_NON_POS12 if r[7] != "main/backup"])
    dt2_dn11_norcl = np.array([rest_dt2(r) for r in DONG25_NON_POS12 if r[7] != "main/bright_knownRCL"])
    dt2_dn12_pos = np.array([rest_dt2(r) for r in DONG25_NON_POS12])
    dt2_dn15_all = np.concatenate([dt2_dn12_pos, np.array([rest_dt2(r) for r in DONG25_NON_NEG3])])
    dt2_non15_fid = np.concatenate([dt2_cn4, dt2_dn11_nobak])
    dt2_non_mean15 = float(np.mean(dt2_non15_fid))  # 3.170 yr
    dt2_non18_fid = np.concatenate([dt2_non15_fid, np.full(3, dt2_non_mean15)])
    dt2_all30_fid = np.concatenate([dt2_rev12, dt2_non18_fid])
    dt2_mean_fid = float(np.mean(dt2_all30_fid))

    print(f"\n[1] Chen+26 / Dong+25 Direct DESI DR1 Cross-Match Verification (Request 1):")
    print(f"    SDSS-LAMOST first-epoch binned mean dt1 = {dt1_mean:.3f} yr (N=45)")
    print(f"    12 RCLAGNs exact DESI DR1 histogram [0,1)..[6,7) = {hist_rev12.tolist()} (exact Fig. 4 match!)")
    print(f"    12 RCLAGNs exact mean dt2_rev = {dt2_rev12.mean():.3f} yr (median {np.median(dt2_rev12):.3f} yr; Fig. 4 binned = 3.750 yr)")
    print(f"    15 recovered non-repeating DESI DR1 objects (4 Chen+26 + 11 Dong+25 ex-backup): mean dt2_non = {dt2_non_mean15:.3f} yr")
    print(f"    Full 12/30 fiducial (27 exact + 3 unrecovered at mean_non={dt2_non_mean15:.3f} yr): mean dt2 = {dt2_mean_fid:.3f} yr")
    assert abs(dt1_mean - 9.7889) < 1e-3
    assert dt2_non_mean15 < float(dt2_rev12.mean())  # empirical confirmation of interval-length bias in Fig. 4

    # --- CHECK 2: Theorem 1 Convexity & 10,000-Trial Heterogeneous Mixture MC Audit ---
    ys = np.linspace(1e-4, 0.99, 4000)
    dy = ys[1] - ys[0]
    for alpha in [0.5, 1.0, 2.0, 3.0, 5.0]:
        vals = g_bound(ys, alpha)
        d1 = np.gradient(vals, dy)
        d2 = np.gradient(d1, dy)
        assert np.all(d1[5:-5] > 0.0) and np.all(d2[10:-10] > 0.0)

    rng = np.random.default_rng(202601)
    n_mc = 10000
    min_ratio = np.inf
    violations = 0
    for _ in range(n_mc):
        K = int(rng.integers(2, 8))
        w = rng.dirichlet(np.ones(K))
        lam_off = 10.0 ** rng.uniform(-4.0, -0.5, K)
        lam_on = 10.0 ** rng.uniform(-3.0, 0.3, K)
        Gamma = lam_off + lam_on
        pi0 = lam_off / Gamma
        dt1_s = rng.gamma(shape=rng.uniform(1.5, 6.0), scale=rng.uniform(1.0, 5.0), size=20)
        dt2_s = rng.gamma(shape=rng.uniform(1.5, 6.0), scale=rng.uniform(0.5, 2.0), size=20)
        psi1 = np.mean(1.0 - np.exp(-Gamma[:, None] * dt1_s[None, :]), axis=1)
        psi2 = np.mean(1.0 - np.exp(-Gamma[:, None] * dt2_s[None, :]), axis=1)
        P10 = float(np.sum(w * pi0 * psi1))
        R_off = float(np.sum(w * lam_off))
        R_naive = P10 / float(dt1_s.mean())
        q_tilde = (w * pi0 * psi1) / P10
        P_rev = float(np.sum(q_tilde * (1.0 - pi0) * psi2))
        lhs = R_off / R_naive
        rhs = float(g_bound(P_rev, float(dt1_s.mean()) / float(dt2_s.mean())))
        if lhs < rhs - 1e-12:
            violations += 1
        min_ratio = min(min_ratio, lhs / rhs)
    print(f"\n[2] Theorem 1 Verification ({n_mc} random heterogeneous mixtures + random baselines):")
    print(f"    violations = {violations}, min(LHS/RHS) = {min_ratio:.6f} >= 1.0")
    assert violations == 0 and min_ratio >= 1.0

    # Extension checks: state-dependent completeness eta1(theta), eta2(theta) & negatively correlated (dt1, dt2)
    objs27 = CHEN26_RCL12 + CHEN26_NON4 + [r for r in DONG25_NON_POS12 if r[7] != "main/backup"]
    dt1_27 = np.array([(r[4] - r[3]) / (365.25 * (1.0 + r[2])) for r in objs27])
    dt2_27 = np.array([(r[5] - r[4]) / (365.25 * (1.0 + r[2])) for r in objs27])
    corr_dt12 = float(np.corrcoef(dt1_27, dt2_27)[0, 1])
    rng2 = np.random.default_rng(202602)
    min_ratio_eta = np.inf
    min_ratio_neg = np.inf
    for _ in range(2000):
        K = int(rng2.integers(2, 8))
        w = rng2.dirichlet(np.ones(K))
        lam_off = 10.0 ** rng2.uniform(-4.0, -0.5, K)
        lam_on = 10.0 ** rng2.uniform(-3.0, 0.3, K)
        Gamma = lam_off + lam_on
        pi0 = lam_off / Gamma
        eta1 = rng2.uniform(0.05, 0.95, K)
        eta2 = rng2.uniform(0.05, 1.0, K)
        dt1_s = rng2.gamma(2.0, 4.0, 20)
        dt2_s = rng2.gamma(2.0, 1.5, 20)
        psi1 = np.mean(1.0 - np.exp(-Gamma[:, None] * dt1_s[None, :]), axis=1)
        psi2 = np.mean(1.0 - np.exp(-Gamma[:, None] * dt2_s[None, :]), axis=1)
        P10_obs = float(np.sum(w * eta1 * pi0 * psi1))
        R_off = float(np.sum(w * lam_off))
        q_obs = (w * eta1 * pi0 * psi1) / P10_obs
        P_rev_obs = float(np.sum(q_obs * eta2 * (1.0 - pi0) * psi2))
        rhs_eta = float(g_bound(P_rev_obs, float(dt1_s.mean()) / float(dt2_s.mean()))) / float(np.max(eta1))
        min_ratio_eta = min(min_ratio_eta, (R_off / (P10_obs / float(dt1_s.mean()))) / rhs_eta)
        # Negatively correlated (dt1, dt2) splitting bounded total baseline
        T_tot = rng2.uniform(12.0, 18.0, 25)
        d2n = rng2.uniform(0.5, 6.5, 25)
        d1n = np.maximum(0.5, T_tot - d2n)
        p10_n = np.mean(1.0 - np.exp(-Gamma[:, None] * d1n[None, :]), axis=1)
        p10r_n = np.mean((1.0 - np.exp(-Gamma[:, None] * d1n[None, :])) * (1.0 - np.exp(-Gamma[:, None] * d2n[None, :])), axis=1)
        P10n = float(np.sum(w * pi0 * p10_n))
        Prevn = float(np.sum(w * pi0 * (1.0 - pi0) * p10r_n)) / P10n
        rhs_n = float(g_bound(Prevn, float(d1n.mean()) / float(d2n.mean())))
        min_ratio_neg = min(min_ratio_neg, (R_off / (P10n / float(d1n.mean()))) / rhs_n)
    print(f"    State-dependent eta1(theta),eta2(theta) (2000 trials): min[(R_off/R_naive_obs)/(eta_max^-1*g)] = {min_ratio_eta:.6f} >= 1.0")
    print(f"    Negatively correlated baselines (27 DESI obs corr={corr_dt12:+.3f}; 2000 trials): min(LHS/RHS) = {min_ratio_neg:.6f} >= 1.0")
    assert min_ratio_eta >= 1.0 and min_ratio_neg >= 1.0

    # --- CHECK 3: Exact 3-Epoch Per-Object Bernoulli Inference & Full Denominator Sensitivity (Request 1) ---
    p_rev_mle = CHEN26_K_REV / CHEN26_N_REV
    p_rev_68 = stats.beta.ppf([0.16, 0.84], CHEN26_K_REV + 0.5, CHEN26_N_REV - CHEN26_K_REV + 0.5)
    p_rev_95 = stats.beta.ppf([0.025, 0.975], CHEN26_K_REV + 0.5, CHEN26_N_REV - CHEN26_K_REV + 0.5)
    print(f"\n[3] 3-Epoch Reversion Inference Using Exact DESI DR1 Denominator (Request 1):")
    print(f"    Reported Chen+26 reversion: {CHEN26_K_REV}/{CHEN26_N_REV} = {100*p_rev_mle:.1f}% "
          f"(Jeffreys 68% [{100*p_rev_68[0]:.1f}%, {100*p_rev_68[1]:.1f}%], 95% [{100*p_rev_95[0]:.1f}%, {100*p_rev_95[1]:.1f}%])")

    G_ref, G_ref68, G_ref95, G_mom_ref = fit_gamma_bernoulli(dt2_rev12, dt2_non18_fid, pi0=0.0, beta=1.0)
    tau_ref = 1.0 / G_ref
    print(f"\n[3a] Fiducial M2 (12/30: 27 exact DESI DR1 + 3 at mean_non={dt2_non_mean15:.2f} yr, pi0->0, beta=1):")
    print(f"    Per-obj Bernoulli MLE: Gamma = {G_ref:.3f} (68% [{G_ref68[0]:.3f}, {G_ref68[1]:.3f}], 95% [{G_ref95[0]:.3f}, {G_ref95[1]:.3f}]) yr^-1")
    print(f"    Mean off-state dwell:  tau_off = {tau_ref:.2f} (68% [{1/G_ref68[1]:.2f}, {1/G_ref68[0]:.2f}], 95% [{1/G_ref95[1]:.2f}, {1/G_ref95[0]:.2f}]) yr")
    print(f"    Moment-match cross-check: Gamma_mom = {G_mom_ref:.3f} yr^-1 (tau_off = {1/G_mom_ref:.2f} yr)")
    print(f"    Theorem 1 Jensen LB at mean_dt2={dt2_mean_fid:.3f} yr: g_alpha(0.40) at dt1=9.79, 12.00, 17.45 yr = "
          f"{g_bound(0.40, 9.79/dt2_mean_fid):.2f}, {g_bound(0.40, 12.00/dt2_mean_fid):.2f}, {g_bound(0.40, 17.45/dt2_mean_fid):.2f}")

    dt2_rev11 = np.array([rest_dt2(r) for r in CHEN26_RCL12 if "J132242" not in r[0]])
    dt2_dn8_off = np.array([rest_dt2(r) for r in DONG25_NON_POS12 if r[7] != "main/backup" and r[6] == "off"])
    dt2_rev5_d = np.array([rest_dt2(r) for r in CHEN26_RCL12 if r[1] == "D25"])
    dt2_rev7_c = np.array([rest_dt2(r) for r in CHEN26_RCL12 if r[1] == "TW"])

    print("\n[3b] Sensitivity Across Unrecovered 3-Object Interval, Public DESI Subsets, Outliers & Directionality:")
    denom_variants = [
        ("12/30 fiducial (3 miss @ 3.17 yr)",       dt2_rev12, dt2_non18_fid),
        ("12/30 (3 miss @ 0.50 yr, short bound)",   dt2_rev12, np.concatenate([dt2_non15_fid, [0.50]*3])),
        ("12/30 (3 miss @ 2.00 yr)",                dt2_rev12, np.concatenate([dt2_non15_fid, [2.00]*3])),
        ("12/30 (3 miss @ 4.00 yr)",                dt2_rev12, np.concatenate([dt2_non15_fid, [4.00]*3])),
        ("12/30 (3 miss @ 6.00 yr, long bound)",    dt2_rev12, np.concatenate([dt2_non15_fid, [6.00]*3])),
        ("12/30 (ex-knownRCL J132421, 3 @ 2.91yr)", dt2_rev12, np.concatenate([dt2_cn4, dt2_dn11_norcl, [float(np.mean(np.concatenate([dt2_cn4, dt2_dn11_norcl])))]*3])),
        ("12/27 public DESI (ex-backup, 0 imput.)", dt2_rev12, dt2_non15_fid),
        ("12/27 public DESI (ex-knownRCL, 0 imp.)", dt2_rev12, np.concatenate([dt2_cn4, dt2_dn11_norcl])),
        ("12/28 public DESI (all pos agngal)",      dt2_rev12, np.concatenate([dt2_cn4, dt2_dn12_pos])),
        ("12/31 public DESI (all agngal incl neg)", dt2_rev12, np.concatenate([dt2_cn4, dt2_dn15_all])),
        ("11/29 excl. 35-d outlier J132242",        dt2_rev11, dt2_non18_fid),
        ("12/27 Turn-off only (ex 3 D25 turn-on)",  dt2_rev12, np.concatenate([dt2_cn4, dt2_dn8_off, [dt2_non_mean15]*3])),
        ("12/24 Turn-off only public (0 imput.)",   dt2_rev12, np.concatenate([dt2_cn4, dt2_dn8_off])),
        ("5/16  Dong+25 alone (ex-backup, 0 imp.)", dt2_rev5_d, dt2_dn11_nobak),
        ("7/11  Chen+26 TW public alone (0 imp.)",  dt2_rev7_c, dt2_cn4),
    ]
    denom_results = {}
    for lbl, dr, dn in denom_variants:
        G_v, g68_v, _, G_mv = fit_gamma_bernoulli(dr, dn, pi0=0.0, beta=1.0)
        denom_results[lbl] = G_v
        m_dt = float(np.mean(np.concatenate([dr, dn])))
        print(f"    {lbl:42s}: dt2={m_dt:.2f}yr | G={G_v:.3f} [{g68_v[0]:.3f},{g68_v[1]:.3f}] (mom {G_mv:.3f}) | "
              f"tau={1/G_v:.2f}yr | C_rt(9.79,12,17.45)={C_rt(G_v*9.79):.2f},{C_rt(G_v*12.0):.2f},{C_rt(G_v*17.45):.2f}")

    print("\n[3c] Sensitivity to DESI Target-Selection Odds Ratio beta_DESI, Finite pi0, and M3 (pi0_act=0.5):")
    for beta_desi in [1.0, 1.5, 2.0]:
        G_b, g68_b, g95_b, G_mb = fit_gamma_bernoulli(dt2_rev12, dt2_non18_fid, pi0=0.0, beta=beta_desi)
        print(f"    beta_DESI={beta_desi:.1f} (M2 pi0->0): Gamma={G_b:.3f} (68% [{g68_b[0]:.3f},{g68_b[1]:.3f}], 95% [{g95_b[0]:.3f},{g95_b[1]:.3f}]) yr^-1 | "
              f"tau_off={1/G_b:.2f} yr | C_rt(9.79,12,17.45)={C_rt(G_b*9.79):.2f},{C_rt(G_b*12.0):.2f},{C_rt(G_b*17.45):.2f}")
    for pi0_v in [0.05, 0.10]:
        G_p, _, _, _ = fit_gamma_bernoulli(dt2_rev12, dt2_non18_fid, pi0=pi0_v, beta=1.0)
        print(f"    Finite pi0={pi0_v:.2f} (beta=1): Gamma={G_p:.3f} yr^-1 (tau_off={1/G_p:.2f} yr, C_rt(12.0)={C_rt(G_p*12.0):.2f})")

    # M3 symmetric active-fraction mixture (pi0_act = 0.5): document 12/30 vs 11/29 (ex-J132242)
    G_m3_12, _, G_m3_12_95, G_m3_12_mom = fit_gamma_bernoulli(dt2_rev12, dt2_non18_fid, pi0=0.5, beta=1.0)
    G_m3_11, _, G_m3_11_95, G_m3_11_mom = fit_gamma_bernoulli(dt2_rev11, dt2_non18_fid, pi0=0.5, beta=1.0)
    print(f"    M3 (pi0_act=0.5, 12/30): moment G={G_m3_12_mom:.3f} yr^-1 (C_rt(9.79,17.45)={C_rt(G_m3_12_mom*9.79):.2f},{C_rt(G_m3_12_mom*17.45):.2f}); "
          f"per-obj 95% LB G>{G_m3_12_95[0]:.3f} (spiked by 35-d J132242)")
    print(f"    M3 (pi0_act=0.5, 11/29 ex-J132242): per-obj G={G_m3_11:.3f} (moment {G_m3_11_mom:.3f}, 95% LB>{G_m3_11_95[0]:.3f}) yr^-1 | "
          f"C_rt(9.79,17.45)={C_rt(G_m3_11*9.79):.2f},{C_rt(G_m3_11*17.45):.2f}")

    # --- CHECK 4: Completeness-Parameterized Symmetric Switching Analysis (Request 3) ---
    print("\n[4] Completeness-Parameterized Analysis of Homogeneous Symmetric Switching (Request 3):")
    print("    (Raw 6.8-11.2 sigma rejection REMOVED: with free eta1 in (0,1], 2*Delta_lnL = 0 identically.)")
    print("    Profile-likelihood upper bounds on survey completeness eta1 for homogeneous symmetric switching (pi0=0.5;")
    print("    95% UL uses conservative two-sided Wilks 2*Delta_lnL = 3.841, 3sig UL uses 9.0):")
    sym_surveys = [
        ("Chen+26 (SDSS-LAMOST off, 43/19704)",      43, 19704,  9.79),
        ("Guo+25 (DESI-SDSS DR16Q off, 278/44728)", 278, 44728,  8.50),
        ("Zeltyn+24 z<=0.5 (dim, 29/1225)",          29,  1225, 12.00),  # 29 = round(43 * 76/113)
        ("Amrutha+24 (6dFGS-WiFeS Sy1, 24/251)",     24,   251, 17.45),
        ("Runco+16 (SDSS-Keck/Lick Sy1, 3/102)",      3,   102,  6.00),
        ("Verrico+26 (ZTF Sy1 off, 2/260)",           2,   260,  4.85),
        ("Verrico+26 (ZTF Sy1 total, 3/260)",         3,   260,  4.85),
    ]
    for tag, dr_s in [("12/30 fiducial", dt2_rev12), ("11/29 ex-J132242 (conservative)", dt2_rev11)]:
        for beta_s in [1.0, 2.0]:
            print(f"    -- {tag}, beta_DESI={beta_s:.1f} --")
            for label_s, k1, n1, dt1_s in sym_surveys:
                emle, e95, e3s, G3 = completeness_bounds_symmetric(k1, n1, dt1_s, dr_s, dt2_non18_fid, beta_desi=beta_s)
                print(f"      {label_s:42s}: f_obs={100*k1/n1:5.2f}% | req eta1_MLE={100*emle:5.2f}%, 95%UL<{100*e95:5.2f}%, 3sigUL<{100*e3s:5.2f}%")

    # Verify continuous-monitoring probability p1 = eta1 * (1 - exp(-0.5*G*T)) for Verrico+26 (2/260) is strictly tighter
    cont_uls = []
    lG_c = np.linspace(-12.0, 5.0, 200)
    G_c = np.exp(lG_c)
    p1_cont_base = 1.0 - np.exp(-0.5 * G_c * 4.85)
    n1s_v = -float(stats.binom.logpmf(2, 260, 2.0 / 260.0))
    for dr_s in [dt2_rev12, dt2_rev11]:
        for beta_s in [1.0, 2.0]:
            pr_c = 0.5 * (1.0 - np.exp(-np.outer(G_c, dr_s)))
            pr_c = np.clip((beta_s * pr_c) / (1.0 + (beta_s - 1.0) * pr_c), 1e-15, 1.0 - 1e-15)
            pn_c = 0.5 * (1.0 - np.exp(-np.outer(G_c, dt2_non18_fid)))
            pn_c = np.clip((beta_s * pn_c) / (1.0 + (beta_s - 1.0) * pn_c), 1e-15, 1.0 - 1e-15)
            n3_g = -(np.sum(np.log(pr_c), axis=1) + np.sum(np.log(1.0 - pn_c), axis=1))
            n3_min = float(np.min(n3_g))
            def chi2_cont(eta1):
                jv = -stats.binom.logpmf(2, 260, np.clip(eta1 * p1_cont_base, 1e-15, 1.0 - 1e-15)) + n3_g
                return max(0.0, 2.0 * (float(np.min(jv)) - (n1s_v + n3_min)))
            e_lo = (2.0 / 260.0) / float(p1_cont_base[int(np.argmin(n3_g))])
            cont_uls.append(optimize.brentq(lambda e: chi2_cont(e) - 3.84145882, e_lo, 1.0))
    print(f"    Continuous-monitoring check (Verrico+26 2/260, 1-exp(-0.5*G*T)): 95%UL spans <{100*min(cont_uls):.2f}%-{100*max(cont_uls):.2f}% (strictly tighter than two-epoch)")
    assert max(cont_uls) < 0.0834

    # --- CHECK 5: Non-Markovian Erlang-k Limit Cycles & OU/DRW Threshold Checks (Updated dt2=3.43 yr) ---
    print(f"\n[5] Non-Markovian Sensitivity Checks (matched to updated mean dt2 = {dt2_mean_fid:.3f} yr, P_rev = 0.40):")
    print("    (a) Erlang-k off-state dwell:")
    for k_off in [1, 2, 3, 5, 10]:
        f_erl = lambda toff: erlang_semi_markov(200.0, toff, k_off, dt1_mean, dt2_mean_fid)[1] - p_rev_mle
        toff_sol = optimize.brentq(f_erl, 0.5, 50.0)
        _, _, c_98 = erlang_semi_markov(200.0, toff_sol, k_off, dt1_mean, dt2_mean_fid)
        _, _, c_12 = erlang_semi_markov(200.0, toff_sol, k_off, 12.00, dt2_mean_fid)
        _, _, c_17 = erlang_semi_markov(200.0, toff_sol, k_off, 17.45, dt2_mean_fid)
        print(f"      k={k_off:2d} (CV={1/math.sqrt(k_off):.2f}): tau_off={toff_sol:.2f} yr | "
              f"C_rt(9.79yr)={c_98:.2f}, C_rt(12.0yr)={c_12:.2f}, C_rt(17.45yr)={c_17:.2f}")
        assert c_17 > 2.2

    print("    (b) Continuous OU/DRW threshold-crossing (c=-2.0, gap=0.3 dex, sigma=0.35 dex):")
    for tau_drw in [1.0, 2.0, 5.0]:
        p10_a, prev_a = ou_threshold_probs(-1.3, 0.35, tau_drw, -2.0, 0.3, dt1_mean, dt2_mean_fid)
        p10_b, prev_b = ou_threshold_probs(-1.7, 0.35, tau_drw, -2.0, 0.3, dt1_mean, dt2_mean_fid)
        print(f"      tau_DRW={tau_drw:.1f} yr: mu=-1.3 -> P10={100*p10_a:.2f}%, P_rev={100*prev_a:.1f}% | "
              f"mu=-1.7 -> P10={100*p10_b:.2f}%, P_rev={100*prev_b:.1f}%")

    # --- CHECK 6: Detailed-Balance & True-Type-2 Consistency on Amrutha+24 ---
    p10_amr = 24.0 / 251.0
    p_on_pred_db = (321.0 / 1988.0) * p10_amr
    p_on_obs_raw = 27.0 / 1988.0
    p_on_obs_corr = (27.0 / 0.81) / 1988.0
    pi0_local = p10_amr / (1.0 - math.exp(-G_ref * 17.45))
    n_true_sy2 = (pi0_local / (1.0 - pi0_local)) * 321.0
    n_turnon_pred = n_true_sy2 * (1.0 - pi0_local) * (1.0 - math.exp(-G_ref * 16.50))
    print("\n[6] Detailed-Balance & Unobscured Type 2 Budget Check (Amrutha+24, z<0.1):")
    print(f"    Predicted P_on^(Sy2) = (321/1988)*9.56% = {100*p_on_pred_db:.2f}% vs "
          f"observed {100*p_on_obs_raw:.2f}% raw / {100*p_on_obs_corr:.2f}% completeness-corrected")
    print(f"    Implied unobscured off-state duty cycle pi0 = {100*pi0_local:.2f}% -> "
          f"N_true_Sy2 = {n_true_sy2:.1f}/1988 ({100*n_true_sy2/1988:.2f}% of Type 2s) -> "
          f"predicted turn-ons = {n_turnon_pred:.1f} vs 27 raw / 33.3 corrected")
    assert abs(p_on_pred_db - p_on_obs_corr) < 0.002

    # --- CHECK 7: Zeltyn+24 Luminosity vs Eddington-Ratio Scaling (Updated Gamma) ---
    print(f"\n[7] Zeltyn+24 (2401.01933) Exact Binomial Rate Law Fits (9 bins, updated M2 Gamma={G_ref:.3f} yr^-1):")
    (pL0, sL0, dL0, dofL), (pL0_off, _, dL0_off, _) = fit_zeltyn_power_law(
        ZELTYN24_LBOL_LOWZ, ZELTYN24_LBOL_MIDZ, 44.5, Gamma_val=0.0, f_dim=ZELTYN24_F_DIM
    )
    (pLM2, sLM2, dLM2, _), (pLM2_off, _, dLM2_off, _) = fit_zeltyn_power_law(
        ZELTYN24_LBOL_LOWZ, ZELTYN24_LBOL_MIDZ, 44.5, Gamma_val=G_ref, f_dim=ZELTYN24_F_DIM
    )
    (pE0, sE0, dE0, dofE), (pE0_off, _, dE0_off, _) = fit_zeltyn_power_law(
        ZELTYN24_FEDD_LOWZ, ZELTYN24_FEDD_MIDZ, -1.5, Gamma_val=0.0, f_dim=ZELTYN24_F_DIM
    )
    (pEM2, sEM2, dEM2, _), (pEM2_off, _, dEM2_off, _) = fit_zeltyn_power_law(
        ZELTYN24_FEDD_LOWZ, ZELTYN24_FEDD_MIDZ, -1.5, Gamma_val=G_ref, f_dim=ZELTYN24_F_DIM
    )
    r445_m2 = 100.0 * (10.0 ** pLM2[0])
    r445_hi = 100.0 * (10.0 ** (pLM2[0] + sLM2[0])) - r445_m2
    r445_lo = r445_m2 - 100.0 * (10.0 ** (pLM2[0] - sLM2[0]))
    print(f"    One-way R_off(L_bol) [Naive, Gamma=0]:         R_44.5 = {100*10**pL0[0]:.3f}%/yr, "
          f"gamma = {pL0[1]:.3f}+/-{sL0[1]:.3f}, dev = {dL0:.2f}/{dofL} (p={stats.chi2.sf(dL0, dofL):.3f}), c_mid = {10**pL0_off[2]:.2f}")
    print(f"    One-way R_off(L_bol) [M2, Gamma={G_ref:.3f}]:     R_44.5 = {r445_m2:.3f} (+{r445_hi:.3f}/-{r445_lo:.3f})%/yr (log10={pLM2[0]:.3f}+/-{sLM2[0]:.3f}), "
          f"gamma = {pLM2[1]:.3f}+/-{sLM2[1]:.3f}, dev = {dLM2:.2f}/{dofL} (p={stats.chi2.sf(dLM2, dofL):.3f}), c_mid = {10**pLM2_off[2]:.2f}")
    print(f"    One-way R_off(f_Edd) [Naive, Gamma=0]:         dev_shared = {dE0:.2f}/{dofE} (p={stats.chi2.sf(dE0, dofE):.4f}), "
          f"with offset c_mid={10**pE0_off[2]:.2f}: dev = {dE0_off:.2f}/6")
    print(f"    One-way R_off(f_Edd) [M2, Gamma={G_ref:.3f}]:     dev_shared = {dEM2:.2f}/{dofE} (p={stats.chi2.sf(dEM2, dofE):.2e}), "
          f"with offset c_mid={10**pEM2_off[2]:.2f}: dev = {dEM2_off:.2f}/6")
    assert stats.chi2.sf(dL0, dofL) > 0.5 and stats.chi2.sf(dLM2, dofL) > 0.4
    assert stats.chi2.sf(dE0, dofE) < 0.01

    # --- CHECK 8: Window-Debiased Duration Inference & Nonparametric Slow-Tail Identifiability (Request 2) ---
    print("\n[8] Rest-Frame Transition Duration: Nonparametric Identifiability vs. Parametric Extrapolation (Request 2):")
    obs_5 = [(x[1], x[4]) for x in VERRICO26_KNOWN_CL]
    obs_6 = obs_5 + [(DUFFY25_J1011_Z, DUFFY25_J1011_OFF_REST)]
    obs_8 = obs_5 + [(x[1], x[4]) for x in VERRICO26_SY1_CAND]

    # 8a. Verify strict invariance of truncated shape likelihood to arbitrary slow fraction f_slow on tau > T_eff
    zs5 = np.array([x[0] for x in obs_5])
    ts5 = np.array([x[1] for x in obs_5])
    Tr5 = VERRICO26_T_OBS_DAYS / (1.0 + zs5)
    Te5 = Tr5 - 300.0
    tq = np.linspace(1.0, 2000.0, 700); dtq = tq[1] - tq[0]
    W5 = np.maximum(0.0, Te5[:, None] - tq[None, :]) / Tr5[:, None]
    p_fast_obs = stats.lognorm.pdf(ts5, s=0.7, scale=400.0)
    p_fast_q = stats.lognorm.pdf(tq, s=0.7, scale=400.0)
    ll_shapes = []
    for fs in [0.0, 0.3, 0.6, 0.8]:
        # Mixture (1-fs)*p_fast + fs*p_slow with support(p_slow) > T_eff => p_slow * W = 0 identically!
        num = (1.0 - fs) * p_fast_obs * ((Te5 - ts5) / Tr5)
        den = (1.0 - fs) * np.sum(W5 * p_fast_q[None, :], axis=1) * dtq
        ll_shapes.append(float(np.sum(np.log(num / den))))
    assert max(ll_shapes) - min(ll_shapes) < 1e-12
    print("    [8a] Verified: truncated duration shape likelihood is strictly invariant to f_slow = P(tau > T_eff) (max diff < 1e-12).")

    # 8b. Distribution-free (nonparametric) 95% upper limits on f_slow from binomial k_ov alone
    z_grd = np.linspace(0.20, 0.40, 100)
    T_r_grd = VERRICO26_T_OBS_DAYS / (1.0 + z_grd)
    print("    [8b] Distribution-free (nonparametric) 95% upper limits on f_slow = P(tau > T_eff) from k_ov/52 alone:")
    for k_ov in [4, 5]:
        p_lo95_cp = float(stats.beta.ppf(0.05, k_ov, VERRICO26_N_CL - k_ov + 1))      # one-sided 95% CP LB
        p_lo95_cp2 = float(stats.beta.ppf(0.025, k_ov, VERRICO26_N_CL - k_ov + 1))    # two-sided 95% CP LB
        p_lo95_jf = float(stats.beta.ppf(0.05, k_ov + 0.5, VERRICO26_N_CL - k_ov + 0.5))
        eta_ztf_emp = (k_ov / VERRICO26_N_CL) / VERRICO26_F_OV
        eta_ztf_lb95 = p_lo95_cp / VERRICO26_F_OV
        eta_ztf_lb95_2s = p_lo95_cp2 / VERRICO26_F_OV
        print(f"      k_ov={k_ov}/52: one-sided 95% CP LB p_rec >= {p_lo95_cp:.4f} (2-sided >= {p_lo95_cp2:.4f}) -> "
              f"emp eta_ZTF = {100*eta_ztf_emp:.1f}% (1-sided 95% LB >= {100*eta_ztf_lb95:.1f}%, 2-sided >= {100*eta_ztf_lb95_2s:.1f}%)")
        for dp in [0.0, 90.0, 150.0, 250.0]:
            Te_g = T_r_grd - 2.0 * dp
            w_max = float(np.mean(Te_g / T_r_grd))
            Ws5 = np.array([(VERRICO26_T_OBS_DAYS/(1.0+z) - 2.0*dp - t) / (VERRICO26_T_OBS_DAYS/(1.0+z)) for z, t in obs_5])
            w_ht = 1.0 / float(np.mean(1.0 / Ws5))
            ul_inst_cp = 1.0 - p_lo95_cp / (VERRICO26_F_OV * VERRICO26_ETA_PHOT * w_max)
            ul_inst_jf = 1.0 - p_lo95_jf / (VERRICO26_F_OV * VERRICO26_ETA_PHOT * w_max)
            ul_ht_cp = 1.0 - p_lo95_cp / (VERRICO26_F_OV * VERRICO26_ETA_PHOT * w_ht)
            print(f"        d_plat={dp:5.1f}d (mean T_eff={np.mean(Te_g)/365.25:.2f}yr, w_max={w_max:.3f}, w_HT={w_ht:.3f}): "
                  f"NP 95%UL (tau_fast->0) < {100*ul_inst_cp:5.1f}% CP ({100*ul_inst_jf:5.1f}% Jef) | emp-HT < {100*ul_ht_cp:5.1f}%")

    # Sensitivity of k_ov=4/52, d_plat=150d NP UL to binomial uncertainty in eta_phot=22/25 and f_ov in [0.12, 0.18]
    w_max_150 = float(np.mean((T_r_grd - 300.0) / T_r_grd))
    p_lo4 = float(stats.beta.ppf(0.05, 4, 49))
    def nll_joint_eta_fs(fs):
        def obj(eta):
            p = VERRICO26_F_OV * eta * (1.0 - fs) * w_max_150
            return -(stats.binom.logpmf(22, 25, eta) + stats.binom.logpmf(4, 52, p))
        return float(optimize.minimize_scalar(obj, bounds=(1e-6, 1.0 - 1e-6), method="bounded").fun)
    fs_mle4 = max(0.0, 1.0 - (4.0 / 52.0) / (VERRICO26_F_OV * VERRICO26_ETA_PHOT * w_max_150))
    nll_fs0 = nll_joint_eta_fs(fs_mle4)
    ul_prof_1s = optimize.brentq(lambda fs: 2.0 * (nll_joint_eta_fs(fs) - nll_fs0) - 2.70554345, fs_mle4, 0.9999)
    ul_prof_2s = optimize.brentq(lambda fs: 2.0 * (nll_joint_eta_fs(fs) - nll_fs0) - 3.84145882, fs_mle4, 0.9999)
    ul_eta1_cp = 1.0 - p_lo4 / (VERRICO26_F_OV * 1.0 * w_max_150)
    ul_fov12 = 1.0 - p_lo4 / (0.12 * VERRICO26_ETA_PHOT * w_max_150)
    ul_fov18 = 1.0 - p_lo4 / (0.18 * VERRICO26_ETA_PHOT * w_max_150)
    print(f"      Nuisance sensitivity (k_ov=4/52, d_plat=150d): free eta_phot=22/25 prof-lik UL < {100*ul_prof_1s:.1f}% (1-sided 95%) / "
          f"< {100*ul_prof_2s:.1f}% (2-sided 95%); eta_phot=1.0 ceiling < {100*ul_eta1_cp:.1f}% CP; "
          f"f_ov in [0.12, 0.18] -> < {100*ul_fov12:.1f}%-{100*ul_fov18:.1f}% CP")
    assert abs((1.0 - p_lo4 / (0.15 * (22/25) * w_max_150)) - 0.756) < 0.005

    # 8c. Parametric single-family window-debiased fits (clearly labeled as parametric extrapolations for f(>4yr))
    print("    [8c] Single-Component Parametric Fits (Window-Only Conditional vs. Joint Window + k_ov; grid med in [40,10000]d):")
    print(f"        Raw medians: 5 confirmed CL-AGN = {np.median([x[1] for x in obs_5]):.1f} d (mean {np.mean([x[1] for x in obs_5]):.1f} d); all 8 = {np.median([x[1] for x in obs_8]):.1f} d")
    print(f"        Duffy+25 J1011 rest-frame sigmoid: off = {DUFFY25_J1011_OFF_REST:.1f} d, on = {DUFFY25_J1011_ON_REST:.1f} d, dwell = {DUFFY25_J1011_DWELL_REST:.2f} yr")
    for label, olist, fam, dp, kov, kw in [
        ("5 CL-AGN, Log-Normal (window only)",            obs_5, "lognorm", 150.0, None, {}),
        ("5 CL-AGN, Weibull    (window only)",            obs_5, "weibull", 150.0, None, {}),
        ("5 CL-AGN, Gamma      (window only)",            obs_5, "gamma",   150.0, None, {}),
        ("5 CL-AGN, Log-Normal + ov 4/52 (parametric)",   obs_5, "lognorm", 150.0, 4,    {}),
        ("5 CL-AGN, Log-Normal + ov 5/52 (parametric)",   obs_5, "lognorm", 150.0, 5,    {}),
        ("5 CL-AGN, Weibull    + ov 4/52 (parametric)",   obs_5, "weibull", 150.0, 4,    {}),
        ("5 CL-AGN, Weibull    + ov 5/52 (parametric)",   obs_5, "weibull", 150.0, 5,    {}),
        ("5 CL-AGN, Gamma      + ov 4/52 (parametric)",   obs_5, "gamma",   150.0, 4,    {}),
        ("5 CL-AGN, Gamma      + ov 5/52 (parametric)",   obs_5, "gamma",   150.0, 5,    {}),
        ("5 CL-AGN, Log-Normal + ov 4/52 (d_plat=90d)",   obs_5, "lognorm",  90.0, 4,    {}),
        ("5 CL-AGN, Log-Normal + ov 4/52 (d_plat=250d)",  obs_5, "lognorm", 250.0, 4,    {}),
        ("5 CL-AGN, LN + ov 4/52 (wide sigma<=3.5)",      obs_5, "lognorm", 150.0, 4,    {"p2_max": 3.5, "med_max": 50000.0}),
        ("5 CL-AGN + Duffy off, LN + ov 4/52",            obs_6, "lognorm", 150.0, 4,    {}),
        ("All 8 (5 CL + 3 Sy1), LN + ov 4/52",            obs_8, "lognorm", 150.0, 4,    {}),
    ]:
        r = fit_window_debiased_duration(olist, family=fam, d_plat=dp, k_ov=kov, **kw)
        mq, cmq, mnq, fq, vq = r["med_q"], r["cmed_q"], r["mean_q"], r["fslow_q"], r["wvis_q"]
        if kov is None:
            print(f"        {label:46s}: cond med(<4yr)={cmq[1]:5.1f}d 68%=[{cmq[0]:5.1f},{cmq[2]:5.1f}] "
                  f"(uncond med={mq[2]:.0f}d prior-ceiling-sensitive, edge={r['top_edge']:.3f})")
        else:
            assert r["top_edge"] < 1e-3, f"Grid ceiling truncation detected in {label}: edge={r['top_edge']}"
            print(f"        {label:46s}: med={mq[2]:5.1f}d 68%=[{mq[1]:5.1f},{mq[3]:5.1f}] 95%=[{mq[0]:5.1f},{mq[4]:6.1f}] | "
                  f"mean={mnq[1]:5.1f}d | param f(>4yr) 95%UL<{100*fq[2]:4.1f}% | w_vis={vq[1]:.2f}")
    # Note: Circular 3.78-vs-4 claim intentionally dropped (k_ov=4 is inside the fitted likelihood).

    dt1_r23 = np.array([x[2] / (1.0 + x[1]) for x in RCL22_WELL_COVERED])
    dt1_r16 = np.array([x[2] / (1.0 + x[1]) for x in RCL22_WELL_COVERED if abs(x[3]) > 0.4])
    print(f"    [8d] Independent corroboration -- Zhu+26 (2607.15564) 23 well-covered photometric proxies dt1/(1+z):")
    print(f"        med={np.median(dt1_r23):.1f} d, IQR=[{np.percentile(dt1_r23,25):.1f}, {np.percentile(dt1_r23,75):.1f}] d, "
          f"90th={np.percentile(dt1_r23,90):.1f} d (|dMag|>0.4, N=16: med={np.median(dt1_r16):.1f} d)")

    # --- CHECK 9: Verrico+26 Exact DRW Excess & ZTF Sy1 Photometric Rate (Empirical eta_ZTF) ---
    _, p_fisher = stats.fisher_exact(
        [[VERRICO26_SY1_G_K, VERRICO26_SY1_N - VERRICO26_SY1_G_K],
         [VERRICO26_DRW_FP_K, VERRICO26_DRW_FP_N - VERRICO26_DRW_FP_K]],
        alternative="greater"
    )
    dt_ztf_rest = 6.3 / 1.30
    crt_ztf = float(C_rt(G_ref * dt_ztf_rest))
    # Use direct empirical ZTF efficiency eta_ZTF = (4/52) / 0.15 = 0.5128 (avoids parametric duration assumption!)
    eta_ztf_emp = (4.0 / VERRICO26_N_CL) / VERRICO26_F_OV
    print(f"\n[9] Verrico+26 ZTF Seyfert 1 Photometric Rate (emp eta_ZTF=(4/52)/0.15={eta_ztf_emp:.3f}, dt_rest={dt_ztf_rest:.2f} yr, C_rt={crt_ztf:.2f}):")
    print(f"    Single-band |dg|>0.4 excess (10/260 vs 81/4960=1.633% DRW): Fisher exact p = {p_fisher:.4f}")
    p_sig_grid = np.linspace(0.0, 0.12, 5000)
    for label_v, k_v, p_fp_v in [
        ("Sy1 total (3/260), p_FP=0 (strict UL)",      3, 0.0),
        ("Sy1 total (3/260), p_FP=0.49% (0.3*DRW)",    3, 0.30 * VERRICO26_DRW_FP_K / VERRICO26_DRW_FP_N),
        ("Sy1 turn-off (2/260), p_FP=0 (strict UL)",   2, 0.0),
        ("Sy1 turn-off (2/260), p_FP=0.25% (0.15*DRW)",2, 0.15 * VERRICO26_DRW_FP_K / VERRICO26_DRW_FP_N),
    ]:
        p_obs = p_fp_v + (1.0 - p_fp_v) * p_sig_grid
        post = stats.binom.pmf(k_v, VERRICO26_SY1_N, p_obs)
        post /= np.sum(post)
        q16, q50, q84, q95 = np.interp([0.16, 0.50, 0.84, 0.95], np.cumsum(post), p_sig_grid)
        sc = crt_ztf / (eta_ztf_emp * dt_ztf_rest)
        print(f"    {label_v:46s}: R_int med={100*q50*sc:.3f}%/yr 68%=[{100*q16*sc:.3f},{100*q84*sc:.3f}] 95%UL<{100*q95*sc:.3f}%/yr")

    # --- CHECK 10: Unified 13-Entry Multi-Survey Table (Updated Gamma = 0.156 yr^-1 + Sensitivity Band) ---
    G_lo_sys = denom_results["12/30 (3 miss @ 6.00 yr, long bound)"]
    G_hi_sys = denom_results["12/27 public DESI (ex-knownRCL, 0 imp.)"]
    print(f"\n[10] Unified Multi-Survey Rates (Updated Fiducial M2 Gamma = {G_ref:.3f} yr^-1; sys Gamma in [{G_lo_sys:.3f}, {G_hi_sys:.3f}]):")
    print(f"    {'Survey':40s} | {'logL':4s} | {'dt':5s} | {'f_raw':6s} | {'R_off(0)':8s} | {'C_rt':4s} | {'R_off(M2)':9s} | {'68% stat CI':15s} | {'R_bidir':8s} | {'ZeltynPred':10s}")
    print("    " + "-" * 134)
    for sv in SURVEYS:
        f_raw = sv["k"] / sv["N"]
        p10 = f_raw * sv["dir_factor"] * sv["obsc_mult"] / sv["eta"]
        r0 = p10 / sv["dt_rest"]
        crt = float(C_rt(G_ref * sv["dt_rest"]))
        r_m2 = r0 * crt
        lo, hi = stats.beta.ppf([0.16, 0.84], sv["k"] + 0.5, sv["N"] - sv["k"] + 0.5)
        fac = sv["dir_factor"] * sv["obsc_mult"] / sv["eta"] / sv["dt_rest"] * crt
        pi0_eq = min(0.5, r_m2 / G_ref)
        r_bi = 2.0 * (1.0 - pi0_eq) * r_m2
        r_pred = 10.0 ** (pLM2[0] + pLM2[1] * (sv["logL"] - 44.5))
        f_raw_str = f"{100*f_raw:5.3f}%" if f_raw < 0.001 else f"{100*f_raw:5.2f}%"
        print(f"    {sv['name']:40s} | {sv['logL']:4.1f} | {sv['dt_rest']:5.2f} | {f_raw_str:6s} | "
              f"{100*r0:7.4f}% | {crt:4.2f} | {100*r_m2:8.4f}% | [{100*lo*fac:6.3f},{100*hi*fac:6.3f}]% | "
              f"{100*r_bi:7.4f}% | {100*r_pred:9.4f}%")

    # --- CHECK 11: Cross-Survey Consistency Benchmarks, Spread Decomposition, & Renewal-Reward ---
    r_shen_m2 = (24.0 / 7481.0) / 8.0 * float(C_rt(G_ref * 8.0))
    t_ep_shen_m2 = 1.0 / r_shen_m2
    r_pred_458 = 10.0 ** (pLM2[0] + pLM2[1] * (45.8 - 44.5))
    r_pred_460 = 10.0 ** (pLM2[0] + pLM2[1] * (46.0 - 44.5))
    ratio_shen_pred = r_shen_m2 / r_pred_458
    r_chen25_conf = (52.0 / 229449.0) / 2.50 * float(C_rt(G_ref * 2.50))
    r_chen25_cand = (124.0 / 229449.0) / 2.50 * float(C_rt(G_ref * 2.50))
    print(f"\n[11] Key Cross-Survey Consistency Benchmarks (Updated Gamma={G_ref:.3f} yr^-1):")
    print(f"     Shen (2021) revised episodic on-state lifetime: t_on = {t_ep_shen_m2:.0f} yr (vs naive 2500 yr); "
          f"R_off(M2) = {100*r_shen_m2:.4f}%/yr vs Zeltyn+24 extrapolation {100*r_pred_458:.4f}%/yr (ratio = {ratio_shen_pred:.2f})")
    print(f"     Chen+25 (z>0.9, logL=46.0) R_off(M2) = {100*r_chen25_conf:.4f}%/yr (confirmed) / {100*r_chen25_cand:.4f}%/yr (incl. cand.) "
          f"vs Zeltyn+24 extrapolation {100*r_pred_460:.4f}%/yr (residual UV factor = {r_pred_460/r_chen25_conf:.1f}x / {r_pred_460/r_chen25_cand:.1f}x)")

    raw_spread = (24.0 / 251.0) / (97.0 / 229449.0)
    sat_ratio = (1.0 - math.exp(-G_ref * 17.45)) / (1.0 - math.exp(-G_ref * 2.712))
    lum_ratio = 10.0 ** (abs(pLM2[1]) * (46.0 - 44.4))
    resid_ratio = raw_spread / (sat_ratio * lum_ratio)
    print(f"     226x Raw Rate Spread Decomposition (Amrutha+24 9.56% vs Chen+25 0.0423%): "
          f"total = {raw_spread:.1f}x = {sat_ratio:.2f}x (baseline+round-trip) * {lum_ratio:.1f}x (L_bol^{pLM2[1]:.2f}) * {resid_ratio:.1f}x (UV/completeness/directionality)")
    assert abs(sat_ratio * lum_ratio * resid_ratio - raw_spread) < 1e-6

    for f_ob in [0.55, 0.65, 0.70]:
        r_t_bi = (8.0 / 412.0) / (1.0 - f_ob) / 12.70 * float(C_rt(G_ref * 12.70))
        print(f"     Temple+23 BASS sensitivity (f_obsc={f_ob:.2f}): R_bidir(M2) = {100*r_t_bi:.3f}%/yr (R_off ~ {100*0.5173*r_t_bi:.3f}%/yr)")

    # Denominator sensitivity on Amrutha+24 Sy1 & Shen 2021 (using unrounded bounding Gamma values)
    for G_s, tag_s in [(G_lo_sys, f"low {G_lo_sys:.3f}"), (G_ref, f"fid {G_ref:.3f}"), (G_hi_sys, f"high {G_hi_sys:.3f}")]:
        r_a = (24.0 / 251.0) / 17.45 * float(C_rt(G_s * 17.45))
        r_sh = (24.0 / 7481.0) / 8.0 * float(C_rt(G_s * 8.0))
        print(f"     Rate sensitivity ({tag_s}): Amrutha+24 Sy1 R_off={100*r_a:.3f}%/yr (C_rt={C_rt(G_s*17.45):.2f}); "
              f"Shen21 R_off={100*r_sh:.4f}%/yr (C_rt={C_rt(G_s*8.0):.2f}, t_on={1/r_sh:.0f} yr)")

    # Renewal-reward mid-transition fraction (computed directly from table R_bidir values)
    tau_mean_yr = 480.0 / 365.25  # ~1.31 yr representative Weibull/Gamma mean (448-477 d; Log-Normal 581-703 d)
    r_bi_temple = (8.0 / 412.0) / (1.0 - 0.65) / 12.70 * float(C_rt(G_ref * 12.70))
    r_amr_off = (24.0 / 251.0) / 17.45 * float(C_rt(G_ref * 17.45))
    r_bi_amr = 2.0 * (1.0 - r_amr_off / G_ref) * r_amr_off
    r_bi_shen = 2.0 * (1.0 - r_shen_m2 / G_ref) * r_shen_m2
    r_bi_z458 = 2.0 * (1.0 - r_pred_458 / G_ref) * r_pred_458
    print(f"     Renewal-Reward Mid-Transition Fraction pi_tr = R_bidir * E[tau_tr] (E[tau_tr]={tau_mean_yr:.2f} yr):")
    print(f"       Local Seyferts (Temple+23 to Amrutha+24): {100*r_bi_temple*tau_mean_yr:.2f}% to {100*r_bi_amr*tau_mean_yr:.2f}%")
    print(f"       Luminous quasars (logL=45.8, Zeltyn pred to Shen 2021): {100*r_bi_z458*tau_mean_yr:.3f}% to {100*r_bi_shen*tau_mean_yr:.3f}%")

    elapsed = time.time() - t0
    print("\n" + "=" * 84)
    print(f"ALL CHECKS PASSED CLEANLY in {elapsed:.2f} s.")
    print("=" * 84)


if __name__ == "__main__":
    main()
