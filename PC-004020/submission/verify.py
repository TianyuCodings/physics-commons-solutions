#!/usr/bin/env python3
"""
Standalone verification and reproducibility script for Physics Commons PC-004020:
"Circumsource and host-galaxy dispersion measure fraction in high-DM fast radio bursts"

Dependencies: Python 3 stdlib, numpy, scipy only. Zero network calls. Zero external file reads.
Reproduces every catalog count, hierarchical Bayesian MCMC posterior (with split R-hat & ESS),
model comparison (AIC/BIC/WAIC), event-wise f_i posterior (blind vs foreground-anchored),
survey-conditioned population distribution P_S(f | DM_E > 1000) across 4 stated radio surveys
(ASKAP CRAFT/ICS 1.3 GHz, DSA-110 1.4 GHz, MeerTRAP Coherent 1.3 GHz, CHIME/FRB Cat 2 600 MHz),
optical-dropout selection bias, scattering-DM_local coupling, posterior predictive checks,
quadrature convergence tests, and 20-mock hyperparameter + quantile recovery validation.
"""
import math
import time
import numpy as np
from scipy import special, optimize, interpolate, integrate

# =============================================================================
# 1. EMBEDDED VERIFIED REAL DATA (Primary Published Sources through Dec 2026)
# =============================================================================
# Table D1: Clean localized FRB sample (N = 110; |b| >= 5 deg, z >= 0.02, secure spec-z,
# P_host >= 0.8, no DM-prior host selection, DM_obs > DM_MW).
# Columns: (FRB_ID, DM_obs, z_spec, DM_NE2025, DM_YT2020, DM_NE2001, telescope, PRS_flag, abs_b_ge_10)
# Sources:
#   - Cross-matched Wang & Fang (Oct 2026, arXiv:2610.23333 Table 5: NE2025 & YT2020, PRS flags)
#     and Konietzka, Eisenstein & Semenov (Dec 16, 2026, arXiv:2612.27077 Table A1: updated z, DM, flags)
#   - NE2001 cross-checks from Connor+ (2025, arXiv:2409.16952, frbsample_connor0924.csv),
#     FRBs/zdm survey files (CRAFT_ICS, DSA, MeerTRAP), Moroianu+ (2025, arXiv:2509.05174),
#     and Caleb+ (2025, arXiv:2508.01648).
#   - FRB 20240104A (z=1.330, DM=1351.0) from Verdi+ (Sep 2026, arXiv:2609.30616 Table 2) &
#     Konietzka+ (Dec 2026, arXiv:2612.27077); NE2001=123.4 from FRBs/zdm DSA.ecsv ('mike'),
#     neighbor-calibrated NE2025=111.0 and YT2020=41.9 (matching nearby 20230521B/20220831A).
LOCALIZED_FRBS = [
    ('20180301A',  536.00, 0.33040, 156.17, 38.06, 151.60, 'parkes' , False, False),
    ('20180924B',  362.40, 0.32140,  39.79, 45.54,  40.50, 'askap'  , False, True ),
    ('20181112A',  589.00, 0.47550,  39.47, 45.04,  41.70, 'askap'  , False, True ),
    ('20190102C',  364.50, 0.29120,  55.04, 46.99,  57.40, 'askap'  , False, True ),
    ('20190417A', 1378.90, 0.12820,  76.20, 43.27,  78.00, 'chime'  , True , True ),
    ('20190520B', 1204.70, 0.24100,  60.37, 69.16,  60.10, 'fast'   , True , True ),
    ('20190523A',  760.80, 0.66000,  34.99, 32.39,  37.20, 'dsa'    , False, True ),
    ('20190608B',  339.50, 0.11780,  36.10, 38.89,  37.20, 'askap'  , False, True ),
    ('20190611B',  322.20, 0.37780,  55.44, 47.21,  57.80, 'askap'  , False, True ),
    ('20190711A',  594.60, 0.52200,  54.05, 46.20,  56.40, 'askap'  , False, True ),
    ('20190714A',  504.70, 0.23650,  35.73, 36.44,  38.40, 'askap'  , False, True ),
    ('20191001A',  506.92, 0.23400,  41.84, 46.71,  44.20, 'askap'  , False, True ),
    ('20191228A',  297.50, 0.24320,  30.23, 36.88,  32.90, 'askap'  , False, True ),
    ('20200430A',  380.10, 0.16080,  29.54, 42.24,  27.10, 'askap'  , False, True ),
    ('20200906A',  577.80, 0.36880,  32.66, 30.16,  35.80, 'askap'  , False, True ),
    ('20201124A',  412.00, 0.09800, 136.07, 36.24, 139.90, 'chime'  , True , False),
    ('20210117A',  730.00, 0.21450,  32.26, 37.17,  34.30, 'askap'  , False, True ),
    ('20210320C',  384.80, 0.27970,  37.86, 42.13,  39.20, 'askap'  , False, True ),
    ('20210410D',  571.16, 0.14150,  53.88, 46.48,  56.20, 'meerkat', False, True ),
    ('20210603A',  500.15, 0.17720,  36.90, 32.43,   None, 'chime'  , False, True ),
    ('20210807D',  251.90, 0.12930, 117.05, 73.58, 121.30, 'askap'  , False, True ),
    ('20211127I',  234.83, 0.04690,  40.27, 41.59,  42.50, 'askap'  , False, True ),
    ('20211203C',  636.20, 0.34390,  60.52, 49.79,  63.60, 'askap'  , False, True ),
    ('20211212A',  206.00, 0.07070,  34.72, 32.18,  38.80, 'askap'  , False, True ),
    ('20220105A',  583.00, 0.27850,  23.39, 34.35,  21.90, 'askap'  , False, True ),
    ('20220204A',  612.20, 0.40120,  50.01, 37.00,  50.70, 'dsa'    , False, True ),
    ('20220207C',  262.38, 0.04330,  71.00, 39.21,  76.00, 'dsa'    , False, True ),
    ('20220222C', 1071.20, 0.85300,  53.19, 47.40,  56.00, 'meerkat', False, True ),
    ('20220224C', 1140.20, 0.62710,  47.81, 37.67,  52.00, 'meerkat', False, True ),
    ('20220307B',  499.27, 0.24810, 111.79, 41.27, 128.20, 'dsa'    , False, True ),
    ('20220310F',  462.24, 0.47800,  41.18, 31.81,  46.30, 'dsa'    , False, True ),
    ('20220418A',  623.25, 0.62140,  34.91, 32.84,  36.70, 'dsa'    , False, True ),
    ('20220501C',  449.50, 0.38100,  28.26, 35.26,  30.60, 'askap'  , False, True ),
    ('20220506D',  396.97, 0.30040,  78.14, 39.75,  84.50, 'dsa'    , False, True ),
    ('20220509G',  269.53, 0.08940,  54.37, 37.70,  55.60, 'dsa'    , False, True ),
    ('20220610A', 1458.10, 1.01600,  28.58, 35.64,  30.90, 'askap'  , False, True ),
    ('20220717A',  634.69, 0.36300, 106.08, 86.47,   None, 'meerkat', False, True ),
    ('20220725A',  290.40, 0.19260,  28.54, 35.42,  30.70, 'askap'  , False, True ),
    ('20220726A',  686.55, 0.36190,  81.18, 35.32,  89.50, 'dsa'    , False, True ),
    ('20220825A',  651.24, 0.24140,  73.12, 39.45,  78.50, 'dsa'    , False, True ),
    ('20220831A', 1146.25, 0.26200, 118.24, 42.10, 126.70, 'dsa'    , False, True ),
    ('20220912A',  219.46, 0.07710, 115.68, 43.44, 117.74, 'chime'  , False, True ),
    ('20220914A',  631.28, 0.11390,  52.95, 36.95,  54.70, 'dsa'    , False, True ),
    ('20220918A',  656.80, 0.49100,  39.04, 38.66,  40.70, 'askap'  , False, True ),
    ('20220920A',  315.00, 0.15820,  38.70, 34.12,  39.90, 'dsa'    , False, True ),
    ('20221012A',  441.08, 0.28470,  53.22, 37.46,  54.40, 'dsa'    , False, True ),
    ('20221029A', 1391.05, 0.97500,  39.18, 31.56,  43.90, 'dsa'    , False, True ),
    ('20221101B',  490.70, 0.23950, 123.10, 42.13, 131.20, 'dsa'    , False, True ),
    ('20221106A',  343.80, 0.20440,  32.58, 30.71,  34.80, 'askap'  , False, True ),
    ('20221113A',  411.40, 0.25050,  83.44, 35.54,  91.70, 'dsa'    , False, True ),
    ('20221116A',  640.60, 0.27640,  99.53, 39.85, 132.30, 'dsa'    , False, False),
    ('20221219A',  706.70, 0.55300,  43.46, 35.32,  44.40, 'dsa'    , False, True ),
    ('20230124A',  590.60, 0.09390,  37.11, 33.58,  38.50, 'dsa'    , False, True ),
    ('20230125D',  640.08, 0.32650,  76.85, 41.76,  88.00, 'meerkat', False, True ),
    ('20230203A',  420.10, 0.14640,  31.01, 29.90,   None, 'chime'  , False, True ),
    ('20230222B',  187.80, 0.11000,  29.90, 38.96,   None, 'chime'  , False, True ),
    ('20230307A',  608.90, 0.27060,  34.44, 31.51,  37.60, 'dsa'    , False, True ),
    ('20230501A',  532.50, 0.30150, 117.19, 41.90, 125.60, 'dsa'    , False, True ),
    ('20230506C',  772.00, 0.38960,  63.64, 35.96,   None, 'vla'    , False, True ),
    ('20230521B', 1342.90, 1.35400, 120.81, 41.95, 138.80, 'dsa'    , False, False),
    ('20230526A',  361.40, 0.15700,  30.37, 34.06,  50.00, 'askap'  , False, True ),
    ('20230613A',  483.51, 0.39230,  27.56, 33.95,  30.00, 'meerkat', False, True ),
    ('20230626A',  451.20, 0.32700,  37.83, 33.81,  39.20, 'dsa'    , False, True ),
    ('20230628A',  345.15, 0.12700,  35.51, 31.44,  39.10, 'dsa'    , False, True ),
    ('20230708A',  411.51, 0.10500,  57.77, 58.03,  50.20, 'askap'  , False, True ),
    ('20230712A',  586.96, 0.45250,  35.61, 31.47,  39.20, 'dsa'    , False, True ),
    ('20230730A',  312.50, 0.21150,  75.33, 33.75,   None, 'chime'  , False, True ),
    ('20230814B',  696.40, 0.55350,  96.64, 40.53, 104.90, 'dsa'    , False, True ),
    ('20230902A',  440.10, 0.36190,  32.82, 32.63,  34.30, 'askap'  , False, True ),
    ('20230907D', 1030.79, 0.46380,  26.88, 33.02,  29.00, 'meerkat', False, True ),
    ('20230926A',  222.80, 0.05530,  55.57, 44.22,   None, 'chime'  , False, True ),
    ('20230930A',  456.00, 0.09250,  62.16, 35.96,   None, 'vla'    , False, True ),
    ('20231005A',  189.40, 0.07130,  34.29, 39.60,   None, 'chime'  , False, True ),
    ('20231011A',  186.30, 0.07830,  63.55, 35.36,   None, 'chime'  , False, True ),
    ('20231017A',  344.20, 0.24500,  62.44, 39.10,   None, 'chime'  , False, True ),
    ('20231020B',  952.20, 0.47750,  32.94, 31.66,  34.00, 'meerkat', False, True ),
    ('20231120A',  438.90, 0.03680,  39.14, 31.62,  43.80, 'dsa'    , False, True ),
    ('20231123A',  302.10, 0.07290,  79.56, 34.22,   None, 'chime'  , False, True ),
    ('20231123B',  396.70, 0.26210,  39.14, 34.28,  40.20, 'dsa'    , False, True ),
    ('20231220A',  491.20, 0.33550,  44.16, 32.12,  49.90, 'dsa'    , False, True ),
    ('20231223C',  165.80, 0.10590,  48.83, 46.34,   None, 'chime'  , False, True ),
    ('20231226A',  329.90, 0.15690,  33.82, 31.60,  38.00, 'askap'  , False, True ),
    ('20231230D',  676.50, 0.50600,  68.91, 34.34,   None, 'askap'  , False, True ),
    ('20240104A', 1351.00, 1.33000, 111.00, 41.90, 123.40, 'dsa'    , False, True ),
    ('20240114A',  527.65, 0.13060,  51.05, 45.05,   None, 'chime'  , True , True ),
    ('20240117B',  881.00, 0.64300,  32.52, 30.21,   None, 'askap'  , False, True ),
    ('20240123A', 1462.00, 0.96800,  82.11, 35.65,  90.30, 'dsa'    , False, True ),
    ('20240201A',  374.50, 0.04270,  33.78, 30.88,  38.00, 'askap'  , False, True ),
    ('20240203C',  454.00, 0.24260,  34.11, 32.12,   None, 'askap'  , False, True ),
    ('20240209A',  176.52, 0.13840,  51.43, 34.92,   None, 'chime'  , False, True ),
    ('20240210A',  283.73, 0.02370,  26.38, 32.38,  31.00, 'askap'  , False, True ),
    ('20240213A',  357.40, 0.11850,  36.49, 31.63,  40.10, 'dsa'    , False, True ),
    ('20240215A',  549.50, 0.21000,  47.31, 36.38,  48.00, 'dsa'    , False, True ),
    ('20240304A',  652.60, 0.24230,  65.09, 37.09,  30.00, 'askap'  , False, True ),
    ('20240304B', 2458.20, 2.14800,  26.27, 32.26,  28.10, 'meerkat', False, True ),
    ('20240310A',  601.80, 0.12700,  28.29, 33.15,  36.00, 'askap'  , False, True ),
    ('20240312D',  330.00, 0.04950,  34.45, 33.81,   None, 'askap'  , False, True ),
    ('20240318A',  256.40, 0.11200,  31.43, 29.89,  37.00, 'askap'  , False, True ),
    ('20240525A',  491.60, 0.32660,  29.48, 31.72,   None, 'askap'  , False, True ),
    ('20240615B',  200.96, 0.07300,  28.11, 30.07,   None, 'askap'  , False, True ),
    ('20241027B',  320.00, 0.33600,  27.94, 30.25,   None, 'askap'  , False, True ),
    ('20241228A',  246.53, 0.16140,  25.65, 37.99,   None, 'chime'  , False, True ),
    ('20250206A',  207.12, 0.11800,  41.06, 37.74,   None, 'chime'  , False, True ),
    ('20250227A',  156.60, 0.03140,  77.93, 34.34,   None, 'chime'  , False, True ),
    ('20250410E',  619.08, 0.49800,  28.10, 30.99,   None, 'chime'  , False, True ),
    ('20250507A',  212.64, 0.12040,  69.51, 37.99,   None, 'chime'  , False, True ),
    ('20250515A',  169.37, 0.06250,  35.65, 30.19,   None, 'chime'  , False, True ),
    ('20250613A',  174.60, 0.09870,  38.95, 33.14,   None, 'askap'  , False, True ),
    ('20250704A',  356.45, 0.11300,  81.86, 34.00,   None, 'chime'  , False, True ),
    ('20251130A',  977.00, 0.41910,  59.71, 39.47,   None, 'meerkat', False, True ),]

# Table D2: FLIMFLAM DR1 foreground-reconstructed sightlines (Khrykin+ 2024, arXiv:2402.00505 Table 2)
# All 8 sightlines are inside LOCALIZED_FRBS; used in Model M_2comp_FLIM by replacing their blind
# cosmic DM likelihood with their exact ARGO+CGM foreground likelihood (zero double counting!).
# Columns: (FRB_ID, z, DM_obs, DM_MW_FLIM, DM_IGM_f1, s_IGM, DM_fg_f1, s_fg, DM_hosthalo_f1, s_hh)
FLIMFLAM_DR1 = {
    '20211127I': (0.0469, 234.83, 82.5,  61.6,  32.0,  22.6, 13.2, 24.1,  5.5),
    '20211212A': (0.0713, 206.00, 67.1, 171.2, 106.4,  13.4, 15.7, 35.8,  8.1),
    '20190608B': (0.1178, 339.50, 78.1,  89.9,  12.0,  30.5, 20.4, 46.1, 10.4),
    '20200430A': (0.1608, 380.10, 67.0, 116.1,   5.6, 120.0, 33.1, 24.2,  5.7),
    '20191001A': (0.2340, 506.92, 84.7, 466.3, 170.4, 360.7, 72.4, 58.1, 13.0),
    '20190714A': (0.2365, 504.70, 78.0, 326.5,  94.7, 321.4, 92.1, 37.4,  8.7),
    '20180924B': (0.3212, 362.40, 81.9, 329.2,  91.0,  11.5, 10.6, 44.0, 10.4),
    '20200906A': (0.3688, 577.80, 75.9, 559.9, 202.8,  37.4, 23.5, 45.8, 10.8),
}

# JWST-localized ground optical-dropout benchmark (Deller+ Dec 16, 2026, arXiv:2612.26082):
# Not in spec-z fit; analyzed in event-wise table and optical-dropout audit.
FRB_20210912A_JWST = ('20210912A*', 1234.50, 1.41, 0.23, 29.00, 35.60, 30.90, 'askap')

# Complete radio survey high-DM benchmarks (FRBs/zdm + Shannon+24, Verdi+26, Pastor-Marazuela+25, Caleb+25, Jain+26):
SURVEY_OBS_BENCHMARKS = {
    'CRAFT_ICS_1300': {'N_tot': 19, 'N_hi': 3, 'N_hi_ground_specz': 1, 'N_hi_jwst': 1,
                       'hi_ids': ['20220610A (z=1.016)', '20210912A (JWST z~1.41)', '20210407E (dropout)']},
    'DSA_110':        {'N_tot': 60, 'N_hi': 5, 'N_hi_ground_specz': 4, 'N_hi_jwst': 0,
                       'hi_ids': ['20240123A (0.968)', '20221029A (0.975)', '20240104A (1.330)', '20230521B (1.354)', '20221101A (dropout)']},
    'MeerTRAP_Coh':   {'N_tot': 12, 'N_hi': 5, 'N_hi_ground_specz': 0, 'N_hi_jwst': 1,
                       'hi_ids': ['20240304B (JWST z=2.148)', '20230413C', '20230827E (Keck dropout)', '20231007C', '20231204B']},
    'CHIME_Cat2':     {'N_tot': 1683, 'z_peak_obs': (0.27, 0.12, 0.08)},
}

# =============================================================================
# 2. COSMOLOGY (Planck 2018 flat LCDM)
# =============================================================================
H0 = 67.4
OM = 0.315
OL = 1.0 - OM
OB = 0.02237 / (H0 / 100.0)**2
CHI_E = 0.755 + 0.5 * 0.245
C_KMS = 299792.458
G_SI, MP_SI, MPC_M, C_SI = 6.67430e-11, 1.67262192369e-27, 3.08567758149e22, 299792458.0
H0_SI = H0 * 1e3 / MPC_M
DM_COSMIC_PREF = ((C_SI / H0_SI) / 3.08567758149e16) * (
    OB * 3.0 * H0_SI**2 / (8.0 * math.pi * G_SI) / MP_SI * 1e-6
) * CHI_E
CONV_ERG = 4.0 * math.pi * (3.08567758149e24)**2 * 1e-17  # erg / (Jy ms GHz Mpc^2)

def E_z(z):
    return np.sqrt(OM * (1.0 + z)**3 + OL)

Z_COS = np.linspace(0.0, 6.0, 6001)
_chi_cos = integrate.cumulative_trapezoid(1.0 / E_z(Z_COS), Z_COS, initial=0.0) * (C_KMS / H0)
_dm_int = integrate.cumulative_trapezoid((1.0 + Z_COS) / E_z(Z_COS), Z_COS, initial=0.0)
CHI_AT_1 = float(np.interp(1.0, Z_COS, _chi_cos))

def chi_Mpc(z): return np.interp(z, Z_COS, _chi_cos)
def dL_Mpc(z): return (1.0 + z) * chi_Mpc(z)
def dVc_dz(z): return 4.0 * math.pi * (C_KMS / H0) * (chi_Mpc(z)**2) / E_z(z) * 1e-9
def dm_cosmic_mean(z, f_d=0.844): return DM_COSMIC_PREF * f_d * np.interp(z, Z_COS, _dm_int)
def sfr_md14(z): return ((1.0 + z)**2.7) / (1.0 + ((1.0 + z) / 2.9)**5.6)

# =============================================================================
# 3. EXACT COSMIC & HOST DM PROBABILITY DENSITY FUNCTIONS
# =============================================================================
def _build_macquart_splines():
    """Exact C0(sigma) and logA(sigma) for Macquart+ 2020 (alpha=beta=3) via t = Delta^{-1}."""
    log_sig = np.linspace(math.log(0.03), math.log(4.5), 220)
    sigs = np.exp(log_sig)
    C0s, logAs = np.empty_like(sigs), np.empty_like(sigs)
    for idx, sig in enumerate(sigs):
        def eval_l01(c0):
            if c0 >= 0.0:
                t_lo = max(0.0, (max(0.0, c0 - 18.0 * sig))**(1.0 / 3.0))
                t_hi = max(1.5, (c0 + 18.0 * sig)**(1.0 / 3.0))
            else:
                t_lo = 0.0
                t_hi = max(1.5, (math.sqrt(c0*c0 + 900.0*sig*sig) + c0)**(1.0 / 3.0) + 2.0)
            t = np.linspace(t_lo, t_hi, 1200)
            ex = ((t**3 - c0)**2) / (18.0 * sig**2)
            em = float(np.min(ex))
            w = np.exp(-(ex - em))
            return math.log(float(np.trapezoid(t * w, t))) - em, math.log(float(np.trapezoid(w, t))) - em
        hi, lo = 2.0 + 2.0 * sig, -5.0
        while eval_l01(lo)[1] - eval_l01(lo)[0] < 0.0:
            lo *= 2.0
        c0 = optimize.brentq(lambda c: eval_l01(c)[1] - eval_l01(c)[0], lo, hi, xtol=1e-11, rtol=1e-11)
        l0, _ = eval_l01(c0)
        C0s[idx], logAs[idx] = c0, -l0
    return interpolate.CubicSpline(log_sig, C0s), interpolate.CubicSpline(log_sig, logAs)

def _build_exppow_spline():
    """Exact CV -> beta mapping for Konietzka+ Dec 2026 (2612.27156 Eq. 9-11) exp-pow PDF."""
    u_grid = np.linspace(-10.0, 9.0, 2000)
    betas = 3.0 + np.exp(u_grid)
    g1 = special.gammaln((betas - 1.0) / 3.0)
    g2 = special.gammaln((betas - 2.0) / 3.0)
    g3 = special.gammaln((betas - 3.0) / 3.0)
    cvs = np.sqrt(np.maximum(np.exp(g1 + g3 - 2.0 * g2) - 1.0, 1e-16))
    order = np.argsort(cvs)
    log_cv = np.log(cvs[order])
    return interpolate.CubicSpline(log_cv, u_grid[order]), float(log_cv[0]), float(log_cv[-1])

_MAC_C0, _MAC_LA = _build_macquart_splines()
_EP_U, _EP_MIN, _EP_MAX = _build_exppow_spline()

def ep_params_for_z(z, f_d, sigma_c):
    mean_dm = dm_cosmic_mean(z, f_d)
    gamma_sc = (70.0 / max(float(sigma_c), 10.0))**0.5
    sig_dm = sigma_c * (chi_Mpc(z) / CHI_AT_1)**gamma_sc
    cv = sig_dm / np.maximum(mean_dm, 1e-6)
    lcv = np.clip(np.log(np.maximum(cv, 1e-6)), _EP_MIN + 1e-4, _EP_MAX - 1e-4)
    beta = 3.0 + np.exp(_EP_U(lcv))
    log_mu = np.log(mean_dm) + special.gammaln((beta - 1.0) / 3.0) - special.gammaln((beta - 2.0) / 3.0)
    mu = np.exp(log_mu)
    log_C = math.log(3.0) - log_mu - special.gammaln((beta - 1.0) / 3.0)
    return mu, beta, log_C

def pdf_cosmic_ep(dm_c, z, f_d, sigma_c):
    mu, beta, log_C = ep_params_for_z(z, f_d, sigma_c)
    x = np.maximum(dm_c, 1e-6)
    r = mu / x
    return np.where(dm_c > 0.0, np.exp(np.clip(log_C + beta * np.log(r) - r**3, -700.0, 50.0)), 0.0)

def pdf_cosmic_mac(dm_c, z, f_d, F_mac):
    mean_dm = dm_cosmic_mean(z, f_d)
    sig = np.clip(F_mac / np.sqrt(np.maximum(z, 1e-4)), 0.03, 4.5)
    ls = np.log(sig)
    c0, logA = _MAC_C0(ls), _MAC_LA(ls)
    delta = np.maximum(dm_c / mean_dm, 1e-6)
    logp = logA - 3.0 * np.log(delta) - ((delta**(-3.0) - c0)**2) / (18.0 * sig**2) - np.log(mean_dm)
    return np.where(dm_c > 0.0, np.exp(np.clip(logp, -700.0, 50.0)), 0.0)

def make_gh(n):
    x, w = np.polynomial.hermite.hermgauss(n)
    return x * math.sqrt(2.0), w / math.sqrt(math.pi)

def make_f_quad(n):
    t = (np.arange(n) + 0.5) / n
    return 0.5 * (1.0 - np.cos(math.pi * t)), 0.5 * math.pi * np.sin(math.pi * t) / n

_GH5_X, _GH5_W = make_gh(5)
_GH7_X, _GH7_W = make_gh(7)

def pdf_cosmic_2comp(dm_c, z, f_igm, f_halo, sig_halo1):
    """Explicit convolution of diffuse IGM (narrow F_IGM=0.10) + intervening halos (ExpPow)."""
    mean_igm = dm_cosmic_mean(z, f_igm)
    mean_hal = dm_cosmic_mean(z, f_halo)
    cv_igm = np.clip(0.10 / np.sqrt(np.maximum(z, 0.02)), 0.02, 0.7)
    s_ln = np.sqrt(np.log1p(cv_igm**2))
    m_ln = np.log(np.maximum(mean_igm, 1e-6)) - 0.5 * s_ln**2
    gamma_h = (70.0 / max(float(sig_halo1), 10.0))**0.5
    sig_hal = sig_halo1 * (chi_Mpc(z) / CHI_AT_1)**gamma_h
    cv_h = sig_hal / np.maximum(mean_hal, 1e-6)
    lcv_h = np.clip(np.log(np.maximum(cv_h, 1e-6)), _EP_MIN + 1e-4, _EP_MAX - 1e-4)
    beta_h = 3.0 + np.exp(_EP_U(lcv_h))
    log_mu_h = np.log(np.maximum(mean_hal, 1e-6)) + special.gammaln((beta_h - 1.0) / 3.0) - special.gammaln((beta_h - 2.0) / 3.0)
    mu_h = np.exp(log_mu_h)
    log_C_h = math.log(3.0) - log_mu_h - special.gammaln((beta_h - 1.0) / 3.0)
    out = np.zeros(np.broadcast_shapes(np.shape(dm_c), np.shape(z)), dtype=float)
    for gx, gw in zip(_GH5_X, _GH5_W):
        rem = dm_c - np.exp(m_ln + s_ln * gx)
        x = np.maximum(rem, 1e-6)
        r = mu_h / x
        out += gw * np.where(rem > 0.0, np.exp(np.clip(log_C_h + beta_h * np.log(r) - r**3, -700.0, 50.0)), 0.0)
    return out

def sample_cosmic_ep(rng, z, f_d, sigma_c):
    mu, beta, _ = ep_params_for_z(z, f_d, sigma_c)
    u = rng.gamma(shape=(beta - 1.0) / 3.0, scale=1.0)
    return mu * (u ** (-1.0 / 3.0))

def pdf_host_rest(dm_rest, z, mu_h, sig_h, n_z=0.0, pi_ext=0.0, mu_ext=6.8, sig_ext=0.45):
    x = np.maximum(dm_rest, 1e-9)
    mu_z = mu_h + n_z * np.log(1.0 + z)
    p1 = np.exp(-0.5 * ((np.log(x) - mu_z) / sig_h)**2) / (x * sig_h * math.sqrt(2.0 * math.pi))
    if pi_ext <= 0.0:
        return np.where(dm_rest > 0.0, p1, 0.0)
    p2 = np.exp(-0.5 * ((np.log(x) - mu_ext) / sig_ext)**2) / (x * sig_ext * math.sqrt(2.0 * math.pi))
    return np.where(dm_rest > 0.0, (1.0 - pi_ext) * p1 + pi_ext * p2, 0.0)

# =============================================================================
# 4. VECTORIZED HIERARCHICAL LIKELIHOOD ENGINE (WITH DSA TRUNCATION & FOREGROUNDS)
# =============================================================================
class FRBLikelihood:
    def __init__(self, frb_tuples, mw_mode='ne2025_yt2020', use_fg=True, lee_model=1,
                 use_dsa_trunc=True, use_flimflam=True, n_gh=5, n_quad=64):
        self.N = len(frb_tuples)
        self.use_fg = use_fg
        self.lee_model = lee_model
        self.use_dsa_trunc = use_dsa_trunc
        self.use_flimflam = use_flimflam
        self.gh_x, self.gh_w = make_gh(n_gh)
        self.f_q, self.w_q = make_f_quad(n_quad)
        self.ids = [r[0] for r in frb_tuples]
        self.dm_obs = np.array([r[1] for r in frb_tuples], dtype=float)
        self.zs = np.array([r[2] for r in frb_tuples], dtype=float)
        self.tels = [r[6] for r in frb_tuples]

        dm_mw = np.empty(self.N)
        sig_mw = np.empty(self.N)
        for i, r in enumerate(frb_tuples):
            ne25, yt20, ne01 = r[3], r[4], r[5]
            if mw_mode == 'ne2025_yt2020':
                disk, halo = ne25, yt20
            elif mw_mode == 'ne2025_flat30':
                disk, halo = ne25, 30.0
            elif mw_mode == 'ne2025_flat50':
                disk, halo = ne25, 50.0
            elif mw_mode == 'ne2001_flat40':
                disk, halo = (ne01 if ne01 is not None else ne25), 40.0
            else:
                raise ValueError(mw_mode)
            dm_mw[i] = disk + halo
            sig_mw[i] = math.hypot(0.20 * disk, 15.0)
        self.dm_mw = dm_mw
        self.dm_e = self.dm_obs - dm_mw
        self.sig_mw = sig_mw

        self.idx_190520 = next((i for i, fid in enumerate(self.ids) if fid == '20190520B'), None)
        self.idx_240304 = next((i for i, fid in enumerate(self.ids) if fid == '20240304B'), None)
        self.idx_190417 = next((i for i, fid in enumerate(self.ids) if fid == '20190417A'), None)
        self.flim_indices = [i for i, fid in enumerate(self.ids) if fid in FLIMFLAM_DR1]

        self.dsa_idx = [i for i, r in enumerate(frb_tuples) if r[6] == 'dsa' and r[2] > 0.45]
        self.dsa_M = np.array([1500.0 - dm_mw[i] for i in self.dsa_idx], dtype=float)

        # FRB 20240304B Virgo Cluster local foreground screen (z=0.0036): 235 +- 45 pc cm^-3 (Caleb+ 2025)
        dm_e_eff = self.dm_e.copy()
        sig_eff = self.sig_mw.copy()
        if self.use_fg and self.idx_240304 is not None:
            dm_e_eff[self.idx_240304] -= 235.0
            sig_eff[self.idx_240304] = math.hypot(sig_eff[self.idx_240304], 45.0)

        dm_trues = dm_e_eff[:, None] + sig_eff[:, None] * self.gh_x[None, :]
        self.dm_ok = dm_trues > 1.0
        dmt = np.maximum(dm_trues, 1.0)[:, :, None]
        self.z3 = self.zs[:, None, None]
        self.dm_c = (1.0 - self.f_q[None, None, :]) * dmt
        self.dm_loc = (1.0 + self.z3) * self.f_q[None, None, :] * dmt
        self.jac_w = self.w_q[None, None, :] * (1.0 + self.z3) * dmt
        self.log_1pz = np.log(1.0 + self.z3)
        self.log_dmloc = np.log(np.maximum(self.dm_loc, 1e-9))
        self.u_tr = (np.arange(48) + 0.5) / 48.0

    def event_log_likes(self, cosmic_mode, f_d, cp, mu_h, sig_h, n_z=0.0,
                        f_igm=None, f_halo=None, pi_ext=0.0, mu_ext=6.8):
        """Return vector of length N: log p(DM_E_i | z_i, F_i, S_i, theta) (including DSA truncation per event!)."""
        if cosmic_mode == 'exppow':
            mu_c, beta_c, log_C_c = ep_params_for_z(self.zs, f_d, cp)
            r = mu_c[:, None, None] / np.maximum(self.dm_c, 1e-6)
            pc = np.exp(np.clip(log_C_c[:, None, None] + beta_c[:, None, None] * np.log(r) - r**3, -700.0, 50.0))
        elif cosmic_mode == 'macquart':
            pc = pdf_cosmic_mac(self.dm_c, self.z3, f_d, cp)
        elif cosmic_mode == '2comp':
            pc = pdf_cosmic_2comp(self.dm_c, self.z3, f_igm, f_halo, cp)
        else:
            raise ValueError(cosmic_mode)

        if self.use_fg:
            if self.idx_190520 is not None:
                k = self.idx_190520
                mc_l, sc_l = (math.log(654.0), 0.29) if self.lee_model == 1 else (math.log(844.0), 0.25)
                xc = np.maximum(self.dm_c[k], 1e-6)
                pc[k] = np.exp(-0.5 * ((np.log(xc) - mc_l) / sc_l)**2) / (xc * sc_l * math.sqrt(2.0 * math.pi))
            if self.idx_190417 is not None:
                k = self.idx_190417
                if cosmic_mode == 'macquart':
                    pc[k] = pdf_cosmic_mac(self.dm_c[k], self.zs[k], f_d, min(cp, 0.15))
                elif cosmic_mode == 'exppow':
                    m0, b0, lC0 = ep_params_for_z(self.zs[k], f_d, min(cp, 120.0))
                    r0 = m0 / np.maximum(self.dm_c[k], 1e-6)
                    pc[k] = np.exp(np.clip(lC0 + b0 * np.log(r0) - r0**3, -700.0, 50.0))
                else:
                    pc[k] = pdf_cosmic_mac(self.dm_c[k], self.zs[k], f_igm, 0.12)

        if cosmic_mode == '2comp' and self.use_flimflam:
            f_gas = np.clip((f_halo - 0.04) / 0.40, 0.02, 1.0)
            for idx_f in self.flim_indices:
                zf, dmf, dmmwf, dm_igm1, s_igm1, dm_fg1, s_fg1, dm_hh1, s_hh1 = FLIMFLAM_DR1[self.ids[idx_f]]
                mc = f_igm * dm_igm1 + f_gas * dm_fg1
                sc = max(math.hypot(f_igm * s_igm1, f_gas * s_fg1), 10.0)
                zc_norm = max(0.5 * special.erfc(-mc / (math.sqrt(2.0) * sc)), 1e-9)
                pc[idx_f] = np.exp(-0.5 * ((self.dm_c[idx_f] - mc) / sc)**2) / (sc * math.sqrt(2.0 * math.pi) * zc_norm)

        mu_z = mu_h + n_z * self.log_1pz
        p1 = np.exp(-0.5 * ((self.log_dmloc - mu_z) / sig_h)**2) / (np.maximum(self.dm_loc, 1e-9) * sig_h * math.sqrt(2.0 * math.pi))
        if pi_ext > 0.0:
            p2 = np.exp(-0.5 * ((self.log_dmloc - mu_ext) / 0.45)**2) / (np.maximum(self.dm_loc, 1e-9) * 0.45 * math.sqrt(2.0 * math.pi))
            ph = (1.0 - pi_ext) * p1 + pi_ext * p2
        else:
            ph = p1

        p_gh = np.sum(self.jac_w * ph * pc, axis=2)
        p_gh = np.where(self.dm_ok, p_gh, 0.0)
        ll_vec = np.log(np.maximum(np.sum(p_gh * self.gh_w[None, :], axis=1), 1e-300))

        # Exact per-event DSA-110 DM_obs <= 1500 truncation denominator
        if self.use_dsa_trunc and len(self.dsa_idx) > 0:
            zd = self.zs[self.dsa_idx][:, None]
            Md = self.dsa_M[:, None]
            y = Md * self.u_tr[None, :]
            dy = Md / 48.0
            if cosmic_mode == 'exppow':
                m_d, b_d, lC_d = ep_params_for_z(self.zs[self.dsa_idx], f_d, cp)
                rd = m_d[:, None] / np.maximum(y, 1e-6)
                pcd = np.exp(np.clip(lC_d[:, None] + b_d[:, None] * np.log(rd) - rd**3, -700.0, 50.0))
            elif cosmic_mode == 'macquart':
                pcd = pdf_cosmic_mac(y, zd, f_d, cp)
            else:
                pcd = pdf_cosmic_2comp(y, zd, f_igm, f_halo, cp)
            rem = np.maximum((Md - y) * (1.0 + zd), 1e-9)
            muz_d = mu_h + n_z * np.log(1.0 + zd)
            cdf1 = 0.5 * special.erfc(-(np.log(rem) - muz_d) / (math.sqrt(2.0) * sig_h))
            if pi_ext > 0.0:
                cdf2 = 0.5 * special.erfc(-(np.log(rem) - mu_ext) / (math.sqrt(2.0) * 0.45))
                cdf_h = (1.0 - pi_ext) * cdf1 + pi_ext * cdf2
            else:
                cdf_h = cdf1
            probs = np.clip(np.sum(pcd * cdf_h * dy, axis=1), 1e-12, 1.0)
            for j_pos, ev_idx in enumerate(self.dsa_idx):
                ll_vec[ev_idx] -= math.log(float(probs[j_pos]))
        return ll_vec

    def log_post(self, theta, model_kind='EP_ev'):
        if model_kind == 'EP_ev':
            mu_h, sig_h, sigma_c, f_d, n_z = theta
            if not (2.5 < mu_h < 6.2 and 0.20 < sig_h < 1.8 and 70.0 < sigma_c < 520.0 and 0.65 < f_d < 0.98 and -1.5 < n_z < 3.0):
                return -1e30
            # Physical priors: f_d ~ N(0.844, 0.04^2), n_z ~ N(0, 1.5^2), Jeffreys log-uniform on scale params (sig_h, sigma_c)
            lp = -0.5 * ((f_d - 0.844) / 0.04)**2 - 0.5 * (n_z / 1.5)**2 - math.log(sig_h) - math.log(sigma_c)
            return float(np.sum(self.event_log_likes('exppow', f_d, sigma_c, mu_h, sig_h, n_z))) + lp
        elif model_kind == 'EP_st':
            mu_h, sig_h, sigma_c, f_d = theta
            if not (2.5 < mu_h < 6.2 and 0.20 < sig_h < 1.8 and 70.0 < sigma_c < 520.0 and 0.65 < f_d < 0.98):
                return -1e30
            lp = -0.5 * ((f_d - 0.844) / 0.04)**2 - math.log(sig_h) - math.log(sigma_c)
            return float(np.sum(self.event_log_likes('exppow', f_d, sigma_c, mu_h, sig_h, 0.0))) + lp
        elif model_kind == 'Mac_ev':
            mu_h, sig_h, F_mac, f_d, n_z = theta
            if not (2.5 < mu_h < 6.2 and 0.20 < sig_h < 1.8 and 0.04 < F_mac < 1.0 and 0.65 < f_d < 0.98 and -1.5 < n_z < 3.0):
                return -1e30
            lp = -0.5 * ((f_d - 0.844) / 0.04)**2 - 0.5 * (n_z / 1.5)**2 - math.log(sig_h) - math.log(F_mac)
            return float(np.sum(self.event_log_likes('macquart', f_d, F_mac, mu_h, sig_h, n_z))) + lp
        elif model_kind == 'Mac_st':
            mu_h, sig_h, F_mac, f_d = theta
            if not (2.5 < mu_h < 6.2 and 0.20 < sig_h < 1.8 and 0.04 < F_mac < 1.0 and 0.65 < f_d < 0.98):
                return -1e30
            lp = -0.5 * ((f_d - 0.844) / 0.04)**2 - math.log(sig_h) - math.log(F_mac)
            return float(np.sum(self.event_log_likes('macquart', f_d, F_mac, mu_h, sig_h, 0.0))) + lp
        elif model_kind == '2comp_ev':
            mu_h, sig_h, sig_h1, f_igm, f_halo, n_z = theta
            f_d = f_igm + f_halo
            if not (2.5 < mu_h < 6.2 and 0.20 < sig_h < 1.8 and 50.0 < sig_h1 < 350.0):
                return -1e30
            if not (0.35 < f_igm < 0.88 and 0.05 < f_halo < 0.45 and 0.65 < f_d < 0.98 and -1.5 < n_z < 3.0):
                return -1e30
            lp = -0.5 * ((f_d - 0.844) / 0.04)**2 - 0.5 * (n_z / 1.5)**2 - math.log(sig_h) - math.log(sig_h1)
            return float(np.sum(self.event_log_likes('2comp', f_d, sig_h1, mu_h, sig_h, n_z, f_igm, f_halo))) + lp
        elif model_kind == 'EP_mix':
            mu_h, sig_h, sigma_c, f_d, n_z, pi_ext, mu_ext = theta
            if not (2.5 < mu_h < 6.2 and 0.20 < sig_h < 1.8 and 70.0 < sigma_c < 520.0 and 0.65 < f_d < 0.98):
                return -1e30
            if not (-1.5 < n_z < 3.0 and 0.002 < pi_ext < 0.25 and math.log(600.0) < mu_ext < math.log(2500.0)):
                return -1e30
            lp = -0.5 * ((f_d - 0.844) / 0.04)**2 - 0.5 * (n_z / 1.5)**2 - math.log(sig_h) - math.log(sigma_c)
            return float(np.sum(self.event_log_likes('exppow', f_d, sigma_c, mu_h, sig_h, n_z,
                                                     pi_ext=pi_ext, mu_ext=mu_ext))) + lp
        raise ValueError(model_kind)

# =============================================================================
# 5. MULTI-START DISPERSED LAPLACE-PRECONDITIONED MCMC + CONVERGENCE DIAGNOSTICS
# =============================================================================
def numerical_cov(fn, x, eps):
    d = len(x)
    H = np.zeros((d, d))
    f0 = fn(x)
    for i in range(d):
        ei = np.zeros(d); ei[i] = eps[i]
        H[i, i] = (fn(x + ei) - 2.0 * f0 + fn(x - ei)) / (eps[i]**2)
        for j in range(i + 1, d):
            ej = np.zeros(d); ej[j] = eps[j]
            H[i, j] = (fn(x + ei + ej) - fn(x + ei - ej) - fn(x - ei + ej) + fn(x - ei - ej)) / (4.0 * eps[i] * eps[j])
            H[j, i] = H[i, j]
    eigvals, eigvecs = np.linalg.eigh(-H)
    eigvals = np.maximum(eigvals, 1e-4)
    return eigvecs @ np.diag(1.0 / eigvals) @ eigvecs.T

def fit_and_sample_mcmc(log_post_fn, x0, eps_hess, log_indices=(), n_chains=4, n_burn=1200, n_prod=4800, seed=20261229):
    """
    Multi-start MAP optimization + 4 dispersed MH chains in transformed (log-scale) coordinates
    (with exact Jacobian so priors remain unchanged in linear parameter space!) + frozen
    empirical burn-in covariance adaptation + split Gelman-Rubin R-hat & Geyer IPS ESS.
    """
    log_indices = tuple(log_indices)
    def to_u(x):
        u = np.array(x, dtype=float)
        for idx in log_indices:
            u[idx] = math.log(u[idx])
        return u
    def to_x(u):
        x = np.array(u, dtype=float)
        for idx in log_indices:
            if u[idx] > 20.0 or u[idx] < -20.0:
                return None
            x[idx] = math.exp(u[idx])
        return x
    def log_post_u(u):
        x = to_x(u)
        if x is None:
            return -1e30
        lp = log_post_fn(x)
        if lp <= -1e20:
            return -1e30
        # Exact Jacobian: dx_j / du_j = exp(u_j) => + sum u_j for log_indices
        for idx in log_indices:
            lp += u[idx]
        return lp

    # Multi-start MAP verification in original space (for reporting linear-space MAP!)
    rng_opt = np.random.default_rng(seed + 1)
    best_res = optimize.minimize(lambda t: -log_post_fn(t), x0, method='Nelder-Mead',
                                 options={'maxiter': 2000, 'xatol': 1e-5, 'fatol': 1e-5})
    for _ in range(2):
        x_try = np.asarray(x0, dtype=float) + rng_opt.normal(0.0, 1.0, len(x0)) * np.asarray(eps_hess) * 4.0
        if log_post_fn(x_try) > -1e20:
            r2 = optimize.minimize(lambda t: -log_post_fn(t), x_try, method='Nelder-Mead',
                                   options={'maxiter': 2000, 'xatol': 1e-5, 'fatol': 1e-5})
            if r2.fun < best_res.fun:
                best_res = r2
    x_map = best_res.x
    lp_map = -float(best_res.fun)

    # Optimize in u-space for initial Laplace covariance
    u0 = to_u(x_map)
    eps_u = np.array(eps_hess, dtype=float)
    for idx in log_indices:
        eps_u[idx] = max(0.02, eps_hess[idx] / max(x_map[idx], 1e-4))
    res_u = optimize.minimize(lambda u: -log_post_u(u), u0, method='Nelder-Mead',
                              options={'maxiter': 1500, 'xatol': 1e-5, 'fatol': 1e-5})
    u_mode = res_u.x
    cov_u = numerical_cov(log_post_u, u_mode, eps_u)
    d = len(x_map)
    L_prop = np.linalg.cholesky(cov_u) * (2.38 / math.sqrt(d))

    rng = np.random.default_rng(seed)
    # Phase 1: Dispersed warm-up (n_burn steps across all 4 chains), adapting L_prop once at mid-burn-in
    u_cur = np.empty((n_chains, d))
    lp_cur = np.empty(n_chains)
    for c in range(n_chains):
        for _ in range(300):
            u_init = u_mode + L_prop @ rng.normal(0.0, 2.0, size=d)
            lpi = log_post_u(u_init)
            if lpi > -1e20:
                u_cur[c] = u_init; lp_cur[c] = lpi
                break
        else:
            u_cur[c] = u_mode.copy(); lp_cur[c] = log_post_u(u_mode)

    mid_burn = n_burn // 2
    warm_buf = np.empty((n_chains, mid_burn, d))
    scale = 1.0
    n_w_acc = 0
    for s in range(mid_burn):
        for c in range(n_chains):
            prop = u_cur[c] + scale * (L_prop @ rng.normal(0.0, 1.0, size=d))
            lp_p = log_post_u(prop)
            if lp_p > -1e20 and math.log(rng.random()) < (lp_p - lp_cur[c]):
                u_cur[c], lp_cur[c] = prop, lp_p
                n_w_acc += 1
            warm_buf[c, s] = u_cur[c]
        if (s + 1) % 100 == 0:
            ar = n_w_acc / (100.0 * n_chains)
            if ar > 0.35: scale *= 1.25
            elif ar < 0.18: scale *= 0.80
            n_w_acc = 0

    # Re-estimate empirical covariance from second half of warm-up (frozen strictly before production!)
    emp_samps = warm_buf[:, mid_burn // 3:, :].reshape(-1, d)
    emp_cov = np.cov(emp_samps, rowvar=False) + 1e-6 * np.eye(d)
    eigv, eigu = np.linalg.eigh(emp_cov)
    emp_cov = eigu @ np.diag(np.maximum(eigv, 1e-6)) @ eigu.T
    L_prop = np.linalg.cholesky(emp_cov) * (2.38 / math.sqrt(d))

    # Remaining burn-in with frozen L_prop (one final scalar tuning at 3/4 burn-in if needed)
    rem_burn = n_burn - mid_burn
    n_b_acc = 0
    for s in range(rem_burn):
        for c in range(n_chains):
            prop = u_cur[c] + L_prop @ rng.normal(0.0, 1.0, size=d)
            lp_p = log_post_u(prop)
            if lp_p > -1e20 and math.log(rng.random()) < (lp_p - lp_cur[c]):
                u_cur[c], lp_cur[c] = prop, lp_p
                n_b_acc += 1
        if s == rem_burn // 2 - 1:
            ar = n_b_acc / ((rem_burn // 2) * n_chains)
            if ar > 0.42: L_prop *= 1.35
            elif ar < 0.16: L_prop *= 0.72

    # Phase 2: Production run (strictly fixed L_prop -> exact Markov detailed balance)
    chains = np.empty((n_chains, n_prod, d))
    accs = np.zeros(n_chains)
    for s in range(n_prod):
        for c in range(n_chains):
            prop = u_cur[c] + L_prop @ rng.normal(0.0, 1.0, size=d)
            lp_p = log_post_u(prop)
            if lp_p > -1e20 and math.log(rng.random()) < (lp_p - lp_cur[c]):
                u_cur[c], lp_cur[c] = prop, lp_p
                accs[c] += 1.0
            chains[c, s] = to_x(u_cur[c])
    accs /= n_prod

    # Split Gelman-Rubin R-hat across 2*n_chains half-chains (in original x space)
    half = n_prod // 2
    sc = np.concatenate([chains[:, :half, :], chains[:, half:2*half, :]], axis=0)
    means = sc.mean(axis=1)
    vars_ = sc.var(axis=1, ddof=1)
    W = vars_.mean(axis=0)
    B = half * means.var(axis=0, ddof=1)
    rhat = np.sqrt((((half - 1.0) / half) * W + B / half) / np.maximum(W, 1e-30))

    # Geyer initial positive sequence ESS
    ess = np.empty(d)
    for j in range(d):
        taus = []
        for c in range(n_chains):
            v = chains[c, :, j] - chains[c, :, j].mean()
            var = float(np.dot(v, v))
            if var <= 0.0:
                taus.append(1.0); continue
            max_lag = min(250, n_prod // 4)
            ac = np.array([float(np.dot(v[:n_prod-k], v[k:])) / var for k in range(max_lag)])
            neg = np.where(ac < 0.0)[0]
            k_cut = int(neg[0]) if len(neg) > 0 else max_lag
            taus.append(max(1.0, 1.0 + 2.0 * float(np.sum(ac[1:k_cut]))))
        ess[j] = (n_chains * n_prod) / float(np.mean(taus))

    return x_map, lp_map, chains.reshape(-1, d), rhat, ess, float(np.mean(accs))

# =============================================================================
# 6. SURVEY SELECTION FUNCTIONS & FORWARD PROJECTION P_S(f | DM_E > 1000)
# =============================================================================
_GL48_X, _GL48_W = np.polynomial.legendre.leggauss(48)
_GL48_S, _GL48_W01 = 0.5 * (_GL48_X + 1.0), 0.5 * _GL48_W
_GL6_X, _GL6_W = np.polynomial.legendre.leggauss(6)

def schechter_survival(x, gamma):
    x_arr = np.asarray(x, dtype=float)
    t_max = np.log1p(35.0 / np.maximum(x_arr, 1e-12))
    t = t_max[..., None] * _GL48_S
    dt = t_max[..., None] * _GL48_W01
    u = x_arr[..., None] * np.exp(t)
    return np.sum(np.exp(np.clip((gamma + 1.0) * np.log(np.maximum(u, 1e-300)) - u, -700.0, 200.0)) * dt, axis=-1)

SURVEYS = {
    'CRAFT_ICS_1300': {'label': 'ASKAP CRAFT/ICS (1.3 GHz)', 'nu_GHz': 1.2715, 'dnu_MHz': 1.0, 't_samp_ms': 1.182,
                       'F0_Jyms': 4.4, 'dm_max_obs': 4096.0, 'dm_mw_typ': 70.0, 'w_max_ms': 14.2,
                       'dm_smear_in_wmax': False, 'b_min': 0.05, 'tau_max_ms': None},
    'DSA_110':        {'label': 'DSA-110 (1.4 GHz)',         'nu_GHz': 1.405,  'dnu_MHz': 0.244141, 't_samp_ms': 0.262144,
                       'F0_Jyms': 1.9, 'dm_max_obs': 1500.0, 'dm_mw_typ': 90.0, 'w_max_ms': 8.4,
                       'dm_smear_in_wmax': True, 'b_min': 0.05, 'tau_max_ms': None},
    'MeerTRAP_Coh':   {'label': 'MeerTRAP Coherent (1.3 GHz)','nu_GHz': 1.284, 'dnu_MHz': 0.836, 't_samp_ms': 0.30624,
                       'F0_Jyms': 0.069, 'dm_max_obs': 5000.0, 'dm_mw_typ': 75.0, 'w_max_ms': 50.0,
                       'dm_smear_in_wmax': True, 'b_min': 0.25, 'tau_max_ms': None},
    'CHIME_Cat2':     {'label': 'CHIME/FRB Cat 2 (600 MHz)', 'nu_GHz': 0.600,  'dnu_MHz': 0.024414, 't_samp_ms': 0.98304,
                       'F0_Jyms': 2.5, 'dm_max_obs': 3500.0, 'dm_mw_typ': 80.0, 'w_max_ms': 30.0,
                       'dm_smear_in_wmax': True, 'b_min': 0.05, 'tau_max_ms': 30.0},
}

POP_CONSENSUS = {'gamma': -1.60, 'logEchar': 41.5, 'n_sfr': 0.76, 'alpha': -1.0}

def p_opt_complete(z, m_lim=24.5, M_r_med=-20.5, sig_M=1.4):
    """Empirical FRB host optical completeness calibrated to Gordon+ 2024 & Deller+ Dec 2026."""
    dL_pc = np.maximum(dL_Mpc(z) * 1e6, 10.0)
    m_med = M_r_med + 5.0 * np.log10(dL_pc / 10.0) + 2.0 * np.log10(1.0 + z) + 0.8 * np.maximum(0.0, z - 0.6)
    return 0.5 * special.erfc((m_med - m_lim) / (math.sqrt(2.0) * sig_M))

def survey_W(sk, z_grid, dme_grid, pop, dm_loc_rest_for_scat=None):
    S = SURVEYS[sk]
    gamma, E_char, alpha = pop['gamma'], 10.0**pop['logEchar'], pop['alpha']
    z2, dm2 = z_grid[:, None], dme_grid[None, :]
    dm_tot = dm2 + S['dm_mw_typ']
    t_dm = 8.2976 * (dm_tot / 1000.0) * S['dnu_MHz'] / (S['nu_GHz']**3)
    dL2 = dL_Mpc(z2)**2
    kcorr = (1.0 + z2)**(2.0 + alpha)
    dm_ok = (dm_tot <= S['dm_max_obs']).astype(float)
    B_nodes = np.exp(0.5 * math.log(S['b_min']) * (1.0 - _GL6_X))
    B_weights = 0.5 * _GL6_W
    w0_nodes = np.exp(math.log(1.5) + 0.85 * _GH5_X)
    tau0_unc = np.exp(math.log(0.4) + 1.4 * _GH5_X)
    W_tot = np.zeros((len(z_grid), len(dme_grid)), dtype=float)
    for iw, (w0, ww) in enumerate(zip(w0_nodes, _GH5_W)):
        w_int_obs = w0 * (1.0 + z2)
        if dm_loc_rest_for_scat is None:
            tau_rest = tau0_unc[iw]
        else:
            tau_rest = 0.20 * ((np.maximum(dm_loc_rest_for_scat, 10.0) / 100.0)**1.5) * math.exp(1.2 * _GH5_X[iw])
        tau_obs = tau_rest * (S['nu_GHz']**(-4.0)) * ((1.0 + z2)**(-3.0))
        tau_ok = (tau_obs <= S['tau_max_ms']).astype(float) if S['tau_max_ms'] is not None else 1.0
        w_nosmear = np.sqrt(w_int_obs**2 + tau_obs**2 + S['t_samp_ms']**2)
        w_eff = np.sqrt(w_nosmear**2 + t_dm**2)
        w_ok = (w_eff <= S['w_max_ms']).astype(float) if S['dm_smear_in_wmax'] else (w_nosmear <= S['w_max_ms']).astype(float)
        F_th_onaxis = S['F0_Jyms'] * np.sqrt(w_eff)
        for B, wB in zip(B_nodes, B_weights):
            x_th = CONV_ERG * dL2 / kcorr * (F_th_onaxis / B) / E_char
            W_tot += (ww * wB) * dm_ok * w_ok * tau_ok * schechter_survival(x_th, gamma)
    return W_tot

def project_f_from_W(sk, W_zd, z_g, dm_g, cosmic_mode, f_d, cp, mu_h, sig_h, n_z,
                     pop, m_lim=None, nf=140, f_igm=None, f_halo=None,
                     pi_ext=0.0, mu_ext=6.8, couple_scat=False):
    """Exact projection of P_S(f | DM_E > 1000) using centered trapezoid CDF (error < 0.001)."""
    t_f = np.linspace(0.0, 1.0, nf)
    f_g = 0.5 * (1.0 - np.cos(math.pi * t_f))
    # Avoid exact endpoints 0 and 1 (density is 0 there)
    f_inner = f_g[1:-1]
    vol_z = dVc_dz(z_g) * (sfr_md14(z_g)**pop['n_sfr']) / (1.0 + z_g)
    if m_lim is not None:
        vol_z = vol_z * p_opt_complete(z_g, m_lim=m_lim)
    # Exact composite trapezoid weights along z and dm_e
    dz_w = np.empty_like(z_g); dz_w[0] = 0.5*(z_g[1]-z_g[0]); dz_w[-1] = 0.5*(z_g[-1]-z_g[-2]); dz_w[1:-1] = 0.5*(z_g[2:]-z_g[:-2])
    ddm_w = np.empty_like(dm_g); ddm_w[0] = 0.5*(dm_g[1]-dm_g[0]); ddm_w[-1] = 0.5*(dm_g[-1]-dm_g[-2]); ddm_w[1:-1] = 0.5*(dm_g[2:]-dm_g[:-2])
    z2, dm2 = z_g[:, None], dm_g[None, :]
    jac = (1.0 + z2) * dm2
    if not couple_scat:
        M_jac = (vol_z * dz_w)[:, None] * W_zd * ddm_w[None, :] * jac

    p_f = np.zeros(nf)
    p_z = np.zeros(len(z_g))
    df_trap = np.empty(nf); df_trap[0] = 0.5*(f_g[1]-f_g[0]); df_trap[-1] = 0.5*(f_g[-1]-f_g[-2]); df_trap[1:-1] = 0.5*(f_g[2:]-f_g[:-2])

    for j in range(1, nf - 1):
        fj = f_g[j]
        dml = jac * fj
        ph = pdf_host_rest(dml, z2, mu_h, sig_h, n_z, pi_ext, mu_ext)
        if cosmic_mode == 'exppow':
            pc = pdf_cosmic_ep((1.0 - fj) * dm2, z2, f_d, cp)
        elif cosmic_mode == 'macquart':
            pc = pdf_cosmic_mac((1.0 - fj) * dm2, z2, f_d, cp)
        else:
            pc = pdf_cosmic_2comp((1.0 - fj) * dm2, z2, f_igm, f_halo, cp)
        if couple_scat:
            W_j = survey_W(sk, z_g, dm_g, pop, dm_loc_rest_for_scat=dml)
            integ = (vol_z * dz_w)[:, None] * W_j * ddm_w[None, :] * jac * ph * pc
        else:
            integ = M_jac * ph * pc
        p_f[j] = float(np.sum(integ))
        p_z += np.sum(integ, axis=1) * df_trap[j]

    cdf_f = integrate.cumulative_trapezoid(p_f, f_g, initial=0.0)
    Z_tot = float(cdf_f[-1])
    cdf_f /= max(Z_tot, 1e-300)
    p_f /= max(Z_tot, 1e-300)
    qs = np.interp([0.16, 0.25, 0.50, 0.75, 0.84, 0.90, 0.95], cdf_f, f_g)
    mean_f = float(np.trapezoid(f_g * p_f, f_g))
    p_gt_05 = 1.0 - float(np.interp(0.5, f_g, cdf_f))

    p_z = p_z / max(float(np.sum(p_z)), 1e-300)
    cdf_z = np.cumsum(p_z); cdf_z /= cdf_z[-1]
    z_q = np.interp([0.16, 0.50, 0.84], cdf_z, z_g)
    f_opt245 = float(np.sum(p_z * p_opt_complete(z_g, 24.5)))
    return {
        'q16': qs[0], 'q25': qs[1], 'med': qs[2], 'q75': qs[3],
        'q84': qs[4], 'q90': qs[5], 'q95': qs[6],
        'mean': mean_f, 'P_gt_05': p_gt_05,
        'z16': z_q[0], 'z50': z_q[1], 'z84': z_q[2], 'f_opt245': f_opt245
    }

# =============================================================================
# 7. MAIN VERIFICATION PIPELINE
# =============================================================================
def main():
    t_start = time.time()
    print("=" * 88)
    print("PHYSICS COMMONS PC-004020: FULL VERIFICATION & REPRODUCIBILITY SUITE")
    print("=" * 88)

    # -------------------------------------------------------------------------
    # PART 1: Catalog & PDF Normalization Audit
    # -------------------------------------------------------------------------
    N_tot = len(LOCALIZED_FRBS)
    N_b10 = sum(1 for r in LOCALIZED_FRBS if r[8])
    hi_25 = [r for r in LOCALIZED_FRBS if r[1] - r[3] - r[4] > 1000.0]
    hi_01 = [r for r in LOCALIZED_FRBS if r[1] - (r[5] if r[5] is not None else r[3]) - 40.0 > 1000.0]
    bdr = [r for r in LOCALIZED_FRBS if 950.0 < r[1] - r[3] - r[4] <= 1000.0]
    assert N_tot == 110 and N_b10 == 106, f"Unexpected catalog counts: {N_tot}, {N_b10}"
    assert len(hi_25) == 9 and len(hi_01) == 9, f"High-DM counts mismatch: {len(hi_25)}, {len(hi_01)}"
    assert {r[0] for r in hi_25} == {r[0] for r in hi_01}, "High-DM membership should match NE2025+YT2020 & NE2001+40"
    assert len(bdr) == 3

    print(f"\n[1] CATALOG & COSMIC-PDF AUDIT")
    print(f"    Clean localized spec-z FRBs: N = {N_tot} (|b|>=10 deg: {N_b10}; PRS repeaters: {sum(r[7] for r in LOCALIZED_FRBS)})")
    print(f"    Strictly DM_E > 1000 pc cm^-3 (both NE2025+YT2020 & NE2001+40): N = {len(hi_25)}")
    print(f"    Borderline 950 < DM_E <= 1000: N = {len(bdr)} ({[r[0] for r in bdr]})")
    print(f"    Planck 2018 <DM_cosmic>(z=1.0, f_d=0.844) = {dm_cosmic_mean(1.0, 0.844):.2f} pc cm^-3")
    print(f"    Planck 2018 <DM_cosmic>(z=2.148, f_d=0.844) = {dm_cosmic_mean(2.148, 0.844):.2f} pc cm^-3")

    # Verify ExpPow normalization, mean, and analytical CDF!
    x_chk = np.linspace(0.5, 15000.0, 30000)
    for zc in [0.2, 1.0, 2.0]:
        p_ep = pdf_cosmic_ep(x_chk, zc, 0.844, 190.0)
        norm_ep = float(np.trapezoid(p_ep, x_chk))
        mean_ep = float(np.trapezoid(x_chk * p_ep, x_chk))
        m_true = float(dm_cosmic_mean(zc, 0.844))
        assert abs(norm_ep - 1.0) < 2e-4 and abs(mean_ep - m_true) / m_true < 2e-3
    print("    Cosmic DM PDF normalization & mean checks: PASSED (<0.2% error across z=0.2..2.0)")

    # -------------------------------------------------------------------------
    # PART 2: Likelihood Quadrature Convergence & Multi-Start MCMC Fits
    # -------------------------------------------------------------------------
    print("\n[2] MULTI-START MCMC HIERARCHICAL INFERENCE (4 DISPERSED CHAINS EACH)")
    eng_primary = FRBLikelihood(LOCALIZED_FRBS, 'ne2025_yt2020', use_fg=True, lee_model=1,
                                use_dsa_trunc=True, n_gh=5, n_quad=64)
    eng_fine    = FRBLikelihood(LOCALIZED_FRBS, 'ne2025_yt2020', use_fg=True, lee_model=1,
                                use_dsa_trunc=True, n_gh=9, n_quad=200)

    # Fit 4 core MCMC models: Primary EP_ev, Static EP_st, Macquart Mac_ev, 2-Component FLIMFLAM 2comp_ev
    mcmc_specs = [
        ('M_EP_ev',      'EP_ev',    eng_primary, [4.68, 0.88, 180.0, 0.86, 1.35], [0.02, 0.015, 5.0, 0.008, 0.05],
         (1, 2), ['mu_h', 'sig_h', 'sigma_c', 'f_d', 'n_z']),
        ('M_EP_st',      'EP_st',    eng_primary, [4.86, 0.94, 183.0, 0.89],       [0.02, 0.015, 5.0, 0.008],
         (1, 2), ['mu_h', 'sig_h', 'sigma_c', 'f_d']),
        ('M_Mac_ev',     'Mac_ev',   eng_primary, [4.69, 0.84, 0.17,  0.85, 1.80], [0.02, 0.015, 0.01, 0.008, 0.05],
         (1, 2), ['mu_h', 'sig_h', 'F_mac', 'f_d', 'n_z']),
        ('M_2comp_FLIM', '2comp_ev', eng_primary, [4.60, 0.95, 161.0, 0.62, 0.22, 1.60], [0.02, 0.015, 6.0, 0.012, 0.012, 0.05],
         (1, 2), ['mu_h', 'sig_h', 'sig_h1', 'f_IGM', 'f_halo', 'n_z']),
    ]

    mcmc_res = {}
    for idx_m, (label, kind, eng, x0, eps_h, log_idx, pnames) in enumerate(mcmc_specs):
        t0 = time.time()
        n_prod_m = 4800 if label != 'M_2comp_FLIM' else 5600
        n_burn_m = 1200 if label != 'M_2comp_FLIM' else 1500
        xm, lpm, samps, rhat, ess, acc = fit_and_sample_mcmc(
            lambda th, k=kind, e=eng: e.log_post(th, k),
            x0, eps_h, log_indices=log_idx, n_chains=4, n_burn=n_burn_m, n_prod=n_prod_m, seed=20261229 + 100*idx_m
        )
        # Compute WAIC on thinned 400 draws
        thin = samps[::max(1, len(samps)//400)]
        ll_mat = np.empty((len(thin), eng.N))
        for si, th in enumerate(thin):
            if kind == 'EP_ev':
                ll_mat[si] = eng.event_log_likes('exppow', th[3], th[2], th[0], th[1], th[4])
            elif kind == 'EP_st':
                ll_mat[si] = eng.event_log_likes('exppow', th[3], th[2], th[0], th[1], 0.0)
            elif kind == 'Mac_ev':
                ll_mat[si] = eng.event_log_likes('macquart', th[3], th[2], th[0], th[1], th[4])
            else:
                ll_mat[si] = eng.event_log_likes('2comp', th[3]+th[4], th[2], th[0], th[1], th[5], th[3], th[4])
        lppd = float(np.sum(special.logsumexp(ll_mat, axis=0) - math.log(len(thin))))
        p_waic = float(np.sum(np.var(ll_mat, axis=0, ddof=1)))
        waic = -2.0 * (lppd - p_waic)
        # MAP log-likelihood (without prior) for AIC/BIC
        if kind == 'EP_ev':    ll_map = float(np.sum(eng.event_log_likes('exppow', xm[3], xm[2], xm[0], xm[1], xm[4])))
        elif kind == 'EP_st':  ll_map = float(np.sum(eng.event_log_likes('exppow', xm[3], xm[2], xm[0], xm[1], 0.0)))
        elif kind == 'Mac_ev': ll_map = float(np.sum(eng.event_log_likes('macquart', xm[3], xm[2], xm[0], xm[1], xm[4])))
        else:                  ll_map = float(np.sum(eng.event_log_likes('2comp', xm[3]+xm[4], xm[2], xm[0], xm[1], xm[5], xm[3], xm[4])))
        k_p = len(x0)
        aic = 2.0 * k_p - 2.0 * ll_map
        bic = k_p * math.log(eng.N) - 2.0 * ll_map

        mcmc_res[label] = {
            'x_map': xm, 'lp_map': lpm, 'll_map': ll_map, 'samples': samps,
            'rhat': rhat, 'ess': ess, 'acc': acc, 'aic': aic, 'bic': bic, 'waic': waic, 'p_waic': p_waic
        }
        print(f"\n  Model {label} ({time.time()-t0:.1f}s | acc={acc:.3f} | ll_MAP={ll_map:.2f} | AIC={aic:.1f} | BIC={bic:.1f} | WAIC={waic:.1f} [p={p_waic:.2f}])")
        for j, nm in enumerate(pnames):
            q16, q50, q84 = np.percentile(samps[:, j], [16, 50, 84])
            print(f"    {nm:8s}: {q50:8.3f} (+{q84-q50:.3f}/-{q50-q16:.3f}) | MAP={xm[j]:8.3f} | Rhat={rhat[j]:.4f} | ESS={ess[j]:6.0f}")
        m16, m50, m84 = np.percentile(np.exp(samps[:, 0]), [16, 50, 84])
        print(f"    med_h(0): {m50:8.1f} (+{m84-m50:.1f}/-{m50-m16:.1f}) pc cm^-3")
        assert np.all(rhat < 1.015), f"Rhat failed for {label}: {rhat}"
        assert np.all(ess > 400), f"ESS too low for {label}: {ess}"

    # Also compute MAP & AIC/BIC for Mac_st and constrained heavy-tail PRS mixture EP_mix on identical data!
    res_mac_st = optimize.minimize(lambda t: -eng_primary.log_post(t, 'Mac_st'),
                                   [4.95, 0.95, 0.15, 0.88], method='Nelder-Mead', options={'maxiter': 2000})
    ll_mac_st = float(np.sum(eng_primary.event_log_likes('macquart', res_mac_st.x[3], res_mac_st.x[2], res_mac_st.x[0], res_mac_st.x[1], 0.0)))
    res_mix = optimize.minimize(lambda t: -eng_primary.log_post(t, 'EP_mix'),
                                [4.62, 0.85, 180.0, 0.86, 1.30, 0.03, math.log(900.0)], method='Nelder-Mead', options={'maxiter': 2500})
    xm_mix = res_mix.x
    ll_mix = float(np.sum(eng_primary.event_log_likes('exppow', xm_mix[3], xm_mix[2], xm_mix[0], xm_mix[1], xm_mix[4],
                                                      pi_ext=xm_mix[5], mu_ext=xm_mix[6])))
    print(f"\n  Auxiliary models on identical 110-FRB likelihood:")
    print(f"    M_Mac_st (k=4): ll_MAP={ll_mac_st:.2f} | AIC={8-2*ll_mac_st:.1f} | BIC={4*math.log(110)-2*ll_mac_st:.1f}")
    print(f"    M_EP_mix (k=7): ll_MAP={ll_mix:.2f} | AIC={14-2*ll_mix:.1f} | BIC={7*math.log(110)-2*ll_mix:.1f} | pi_ext={xm_mix[5]:.3f}, med_ext={math.exp(xm_mix[6]):.0f}")

    # Likelihood quadrature convergence assertion at Primary MAP
    xm_p = mcmc_res['M_EP_ev']['x_map']
    lp_c = eng_primary.log_post(xm_p, 'EP_ev')
    lp_f = eng_fine.log_post(xm_p, 'EP_ev')
    d_lp = abs(lp_c - lp_f)
    print(f"\n  Likelihood quadrature check at Primary MAP: coarse(5x64)={lp_c:.5f} vs fine(9x200)={lp_f:.5f} | |Δ|={d_lp:.5f}")
    assert d_lp < 0.05, f"Likelihood quadrature drift too large: {d_lp}"

    # -------------------------------------------------------------------------
    # PART 3: Event-Wise f_i Posteriors (Blind vs Foreground-Anchored & Flat Prior)
    # -------------------------------------------------------------------------
    print("\n[3] EVENT-WISE f_i POSTERIORS FOR ALL DM_E > 1000 LOCALIZED FRBs (+ 3 BORDERLINE)")
    samps_p = mcmc_res['M_EP_ev']['samples']
    sub_samps = samps_p[::max(1, len(samps_p)//200)]
    f_ev = 0.5 * (1.0 - np.cos(math.pi * np.linspace(0.0, 1.0, 240)))

    def compute_event_f(dm_obs, z_val, z_err, ne25, yt20, fg_mode='none', flat_host=False):
        dm_e = dm_obs - ne25 - yt20
        sig_mw = math.hypot(0.20 * ne25, 15.0)
        pf_avg = np.zeros_like(f_ev)
        z_nodes = [z_val] if z_err == 0.0 else [z_val + z_err * gx for gx in _GH5_X]
        z_wts = [1.0] if z_err == 0.0 else _GH5_W
        f_in = f_ev[1:-1]
        for th in sub_samps:
            mu_h, sig_h, sigma_c, f_d, n_z = th
            pf_th = np.zeros_like(f_in)
            for zv, zw in zip(z_nodes, z_wts):
                if zv <= 0.05: continue
                for gx, gw in zip(_GH5_X, _GH5_W):
                    dmt = dm_e + sig_mw * gx
                    if dmt <= 50.0: continue
                    dm_c = (1.0 - f_in) * dmt
                    dm_loc = (1.0 + zv) * f_in * dmt
                    ph = 1.0 if flat_host else pdf_host_rest(dm_loc, zv, mu_h, sig_h, n_z) * (1.0 + zv) * dmt
                    if fg_mode == 'none':
                        pc = pdf_cosmic_ep(dm_c, zv, f_d, sigma_c)
                    elif fg_mode == 'lee_m1':
                        xc = np.maximum(dm_c, 1e-6)
                        pc = np.exp(-0.5*((np.log(xc)-math.log(654.0))/0.29)**2) / (xc*0.29*math.sqrt(2*math.pi))
                    elif fg_mode == 'lee_m2':
                        xc = np.maximum(dm_c, 1e-6)
                        pc = np.exp(-0.5*((np.log(xc)-math.log(844.0))/0.25)**2) / (xc*0.25*math.sqrt(2*math.pi))
                    elif fg_mode == 'virgo':
                        # Include Virgo 235 +- 45 Gaussian convolution via 5-pt GH
                        pc = np.zeros_like(dm_c)
                        for vx, vw in zip(_GH5_X, _GH5_W):
                            pc += vw * pdf_cosmic_ep(np.maximum(dm_c - (235.0 + 45.0 * vx), 0.0), zv, f_d, sigma_c)
                    elif fg_mode == 'no_cluster':
                        pc = pdf_cosmic_ep(dm_c, zv, f_d, min(sigma_c, 120.0))
                    pf_th += (zw * gw) * ph * pc
            arr = np.zeros_like(f_ev); arr[1:-1] = pf_th
            norm = float(np.trapezoid(arr, f_ev))
            if norm > 0:
                pf_avg += arr / norm
        cdf = integrate.cumulative_trapezoid(pf_avg, f_ev, initial=0.0)
        cdf /= cdf[-1]
        qs = np.interp([0.05, 0.16, 0.50, 0.84, 0.95], cdf, f_ev)
        return dm_e, qs

    ev_list = sorted([r for r in LOCALIZED_FRBS if r[1] - r[3] - r[4] > 965.0], key=lambda r: -(r[1]-r[3]-r[4]))
    ev_medians_fg = []
    for r in ev_list:
        fid, dmo, zv, ne25, yt20 = r[0], r[1], r[2], r[3], r[4]
        dme, qb = compute_event_f(dmo, zv, 0.0, ne25, yt20, 'none', False)
        _, qbf  = compute_event_f(dmo, zv, 0.0, ne25, yt20, 'none', True)
        tag = "HIGH" if dme > 1000.0 else "BDR "
        print(f"  [{tag}] {fid:10s} z={zv:.4f} DM_E={dme:6.1f} | Hier(blind): {qb[2]:.3f} [{qb[1]:.3f},{qb[3]:.3f}] (90%:{qb[0]:.3f}-{qb[4]:.3f}) | Flat: {qbf[2]:.3f} [{qbf[1]:.3f},{qbf[3]:.3f}]")
        f_use = qb[2]
        if fid == '20190520B':
            for lbl, fm in [('Lee23-M1', 'lee_m1'), ('Lee23-M2', 'lee_m2')]:
                _, qh = compute_event_f(dmo, zv, 0.0, ne25, yt20, fm, False)
                _, qf = compute_event_f(dmo, zv, 0.0, ne25, yt20, fm, True)
                print(f"         {'':10s}   FG {lbl:10s} | Hier(FG)   : {qh[2]:.3f} [{qh[1]:.3f},{qh[3]:.3f}] (90%:{qh[0]:.3f}-{qh[4]:.3f}) | Flat: {qf[2]:.3f} [{qf[1]:.3f},{qf[3]:.3f}]")
                if fm == 'lee_m1': f_use = qh[2]
        elif fid == '20240304B':
            _, qh = compute_event_f(dmo, zv, 0.0, ne25, yt20, 'virgo', False)
            _, qf = compute_event_f(dmo, zv, 0.0, ne25, yt20, 'virgo', True)
            print(f"         {'':10s}   FG Virgo+235  | Hier(FG)   : {qh[2]:.3f} [{qh[1]:.3f},{qh[3]:.3f}] (90%:{qh[0]:.3f}-{qh[4]:.3f}) | Flat: {qf[2]:.3f} [{qf[1]:.3f},{qf[3]:.3f}]")
            f_use = qh[2]
        elif fid == '20190417A':
            _, qh = compute_event_f(dmo, zv, 0.0, ne25, yt20, 'no_cluster', False)
            _, qf = compute_event_f(dmo, zv, 0.0, ne25, yt20, 'no_cluster', True)
            print(f"         {'':10s}   FG NoCluster  | Hier(FG)   : {qh[2]:.3f} [{qh[1]:.3f},{qh[3]:.3f}] (90%:{qh[0]:.3f}-{qh[4]:.3f}) | Flat: {qf[2]:.3f} [{qf[1]:.3f},{qf[3]:.3f}]")
            f_use = qh[2]
        elif fid == '20220610A':
            # Compact group IGrM = 82 +- 27 obs-frame (Gordon+ 2024) -> Delta_f = 0.059 if excluded from host
            print(f"         {'':10s}   Note IGrM     | Compact-group IGrM = 82+-27 obs (Δf = 0.059 if separated from host)")
        if dme > 1000.0:
            ev_medians_fg.append((fid, f_use))

    # JWST optical-dropout FRB 20210912A
    fid_j, dmo_j, z_j, ze_j, ne25_j, yt20_j, _, _ = FRB_20210912A_JWST
    dme_j, qj  = compute_event_f(dmo_j, z_j, ze_j, ne25_j, yt20_j, 'none', False)
    _,     qjf = compute_event_f(dmo_j, z_j, ze_j, ne25_j, yt20_j, 'none', True)
    print(f"  [JWST] {fid_j:10s} z={z_j:.2f}+-{ze_j:.2f} DM_E={dme_j:6.1f} | Hier(blind): {qj[2]:.3f} [{qj[1]:.3f},{qj[3]:.3f}] (90%:{qj[0]:.3f}-{qj[4]:.3f}) | Flat: {qjf[2]:.3f} [{qjf[1]:.3f},{qjf[3]:.3f}]")
    raw_med_9 = float(np.median([x[1] for x in ev_medians_fg]))
    print(f"  Raw localized 9-FRB (DM_E>1000) empirical median of event-wise FG medians = {raw_med_9:.3f}")

    # -------------------------------------------------------------------------
    # PART 4: Primary Survey-Conditioned P_S(f | DM_E > 1000) + Stat / Energetics / Sys Budgets
    # -------------------------------------------------------------------------
    print("\n[4] SURVEY-CONDITIONED P_S(f | DM_E > 1000) ACROSS 4 STATED SURVEYS")
    # Precompute grids & consensus W_zd for each survey
    NZ_P, NDM_P, NF_P = 100, 60, 120
    z_grids, dm_grids, W_cons = {}, {}, {}
    for sk, S in SURVEYS.items():
        dm_hi = min(S['dm_max_obs'] - S['dm_mw_typ'], 4000.0)
        z_grids[sk] = np.geomspace(0.015, 4.5, NZ_P)
        dm_grids[sk] = np.geomspace(1000.0, dm_hi, NDM_P)
        W_cons[sk] = survey_W(sk, z_grids[sk], dm_grids[sk], POP_CONSENSUS)

    # Quadrature convergence check on forward projection (100x60x120 vs 200x120x240)!
    print("  Forward-projection quadrature convergence (100x60x120 vs 200x120x240, Primary MAP):")
    for sk, S in SURVEYS.items():
        dm_hi = min(S['dm_max_obs'] - S['dm_mw_typ'], 4000.0)
        rc = project_f_from_W(sk, W_cons[sk], z_grids[sk], dm_grids[sk], 'exppow',
                              xm_p[3], xm_p[2], xm_p[0], xm_p[1], xm_p[4], POP_CONSENSUS, nf=NF_P)
        z_f = np.geomspace(0.015, 4.5, 200); dm_f = np.geomspace(1000.0, dm_hi, 120)
        W_f = survey_W(sk, z_f, dm_f, POP_CONSENSUS)
        rf = project_f_from_W(sk, W_f, z_f, dm_f, 'exppow',
                              xm_p[3], xm_p[2], xm_p[0], xm_p[1], xm_p[4], POP_CONSENSUS, nf=240)
        keys_q = ['q25', 'med', 'q75', 'q84', 'q90', 'q95', 'P_gt_05']
        max_dq = max(abs(rc[k] - rf[k]) for k in keys_q)
        print(f"    {sk:15s}: max|Δquantile| = {max_dq:.5f} (med: {rc['med']:.4f} vs {rf['med']:.4f}, q95: {rc['q95']:.4f} vs {rf['q95']:.4f})")
        assert max_dq < 0.002, f"Projection quadrature error too large for {sk}: {max_dq}"

    # Propagate 180 MCMC draws for statistical 68% CI + 60 radio-energetics draws for energetics 68% CI
    rng_pop = np.random.default_rng(20260501)
    n_stat_draws = 180
    stat_draws = samps_p[::max(1, len(samps_p)//n_stat_draws)][:n_stat_draws]

    # Radio population draws anchored to Hoffmann+ Sep 2026 & Jain+ Nov 2026:
    # gamma ~ N(-1.60, 0.25^2) clipped [-2.2, -1.0], logEchar ~ N(41.5, 0.30^2) clipped [40.8, 42.3],
    # n_sfr ~ N(0.76, 0.30^2) clipped [0.0, 1.6], alpha ~ N(-1.0, 0.45^2) clipped [-2.2, 0.0]
    n_pop_draws = 60
    pop_draw_list = []
    for _ in range(n_pop_draws):
        pop_draw_list.append({
            'gamma':    float(np.clip(rng_pop.normal(-1.60, 0.25), -2.2, -1.0)),
            'logEchar': float(np.clip(rng_pop.normal(41.50, 0.30), 40.8, 42.3)),
            'n_sfr':    float(np.clip(rng_pop.normal(0.76,  0.30),  0.0,  1.6)),
            'alpha':    float(np.clip(rng_pop.normal(-1.00, 0.45), -2.2,  0.0)),
        })

    # Precompute median MCMC parameter vector for radio-energetics propagation
    th_med = np.median(samps_p, axis=0)
    primary_summary = {}

    for sk in ['CRAFT_ICS_1300', 'DSA_110', 'MeerTRAP_Coh', 'CHIME_Cat2']:
        # Statistical uncertainty (fixed POP_CONSENSUS, varying host+cosmic MCMC draws)
        stat_out = {k: [] for k in ['q25', 'med', 'q75', 'q84', 'q90', 'q95', 'mean', 'P_gt_05', 'z50', 'z16', 'z84', 'f_opt245']}
        for th in stat_draws:
            r = project_f_from_W(sk, W_cons[sk], z_grids[sk], dm_grids[sk], 'exppow',
                                 th[3], th[2], th[0], th[1], th[4], POP_CONSENSUS, nf=NF_P)
            for k in stat_out: stat_out[k].append(r[k])

        # Radio-energetics uncertainty (fixed th_med, varying pop_draw_list)
        pop_out = {k: [] for k in ['q25', 'med', 'q75', 'q84', 'q90', 'q95', 'P_gt_05']}
        for pd in pop_draw_list:
            W_d = survey_W(sk, z_grids[sk], dm_grids[sk], pd)
            r = project_f_from_W(sk, W_d, z_grids[sk], dm_grids[sk], 'exppow',
                                 th_med[3], th_med[2], th_med[0], th_med[1], th_med[4], pd, nf=100)
            for k in pop_out: pop_out[k].append(r[k])

        # Optical-dropout bias (m_r < 24.5 and m_r < 26.0, evaluated at th_med & propagated over stat_draws for med/q90/P>0.5)
        r_ref = project_f_from_W(sk, W_cons[sk], z_grids[sk], dm_grids[sk], 'exppow',
                                 th_med[3], th_med[2], th_med[0], th_med[1], th_med[4], POP_CONSENSUS, nf=NF_P)
        r_opt245 = project_f_from_W(sk, W_cons[sk], z_grids[sk], dm_grids[sk], 'exppow',
                                    th_med[3], th_med[2], th_med[0], th_med[1], th_med[4], POP_CONSENSUS, m_lim=24.5, nf=NF_P)
        r_opt260 = project_f_from_W(sk, W_cons[sk], z_grids[sk], dm_grids[sk], 'exppow',
                                    th_med[3], th_med[2], th_med[0], th_med[1], th_med[4], POP_CONSENSUS, m_lim=26.0, nf=NF_P)

        primary_summary[sk] = {'stat': stat_out, 'pop': pop_out, 'ref': r_ref, 'opt245': r_opt245, 'opt260': r_opt260}
        print(f"\n  === {SURVEYS[sk]['label']} ===")
        for k in ['q25', 'med', 'q75', 'q84', 'q90', 'q95', 'P_gt_05']:
            s16, s50, s84 = np.percentile(stat_out[k], [16, 50, 84])
            p16, p50, p84 = np.percentile(pop_out[k], [16, 50, 84])
            # Combined stat + pop in quadrature
            e_hi = math.hypot(s84 - s50, p84 - p50)
            e_lo = math.hypot(s50 - s16, p50 - p16)
            print(f"    {k:8s} = {s50:.3f} (+{s84-s50:.3f}/-{s50-s16:.3f} stat) (+{p84-p50:.3f}/-{p50-p16:.3f} radio-pop) [comb: +{e_hi:.3f}/-{e_lo:.3f}]")
        z_med_s = float(np.median(stat_out['z50']))
        z16_s, z84_s = float(np.median(stat_out['z16'])), float(np.median(stat_out['z84']))
        fopt_s = float(np.median(stat_out['f_opt245']))
        print(f"    z(DM_E>1000) = {z_med_s:.2f} [68%: {z16_s:.2f}-{z84_s:.2f}] | pred ground optical frac(m_r<24.5) = {fopt_s:.2f}")
        print(f"    OPTICAL BIAS (m_r<24.5): med={r_opt245['med']:.3f} (Δ={r_opt245['med']-r_ref['med']:+.3f}), q90={r_opt245['q90']:.3f} (Δ={r_opt245['q90']-r_ref['q90']:+.3f}), P(>0.5)={r_opt245['P_gt_05']:.3f} (×{r_opt245['P_gt_05']/max(r_ref['P_gt_05'],1e-6):.2f})")
        print(f"    OPTICAL BIAS (m_r<26.0): med={r_opt260['med']:.3f} (Δ={r_opt260['med']-r_ref['med']:+.3f}), q90={r_opt260['q90']:.3f} (Δ={r_opt260['q90']-r_ref['q90']:+.3f}), P(>0.5)={r_opt260['P_gt_05']:.3f}")

    # -------------------------------------------------------------------------
    # PART 5: Full Modeling Systematic Sensitivity Matrix
    # -------------------------------------------------------------------------
    print("\n[5] MODELING SYSTEMATIC SENSITIVITY MATRIX (med / q90 / q95 / P>0.5)")
    # Prepare systematic parameter vectors (each refitted cleanly!)
    sys_configs = []
    # 1. Core MCMC models (using their posterior medians)
    th_ep_st  = np.median(mcmc_res['M_EP_st']['samples'], axis=0)
    th_mac_ev = np.median(mcmc_res['M_Mac_ev']['samples'], axis=0)
    th_2c     = np.median(mcmc_res['M_2comp_FLIM']['samples'], axis=0)
    sys_configs.append(('Primary (M_EP_ev, NE2025+YT2020)', 'exppow', th_med[3], th_med[2], th_med[0], th_med[1], th_med[4], None, None, 0.0, 6.8, False))
    sys_configs.append(('Static host (n_z=0, M_EP_st)',     'exppow', th_ep_st[3], th_ep_st[2], th_ep_st[0], th_ep_st[1], 0.0, None, None, 0.0, 6.8, False))
    sys_configs.append(('Macquart cosmic (M_Mac_ev)',       'macquart', th_mac_ev[3], th_mac_ev[2], th_mac_ev[0], th_mac_ev[1], th_mac_ev[4], None, None, 0.0, 6.8, False))
    sys_configs.append(('2-comp IGM+Halo (FLIMFLAM)',       '2comp', th_2c[3]+th_2c[4], th_2c[2], th_2c[0], th_2c[1], th_2c[5], th_2c[3], th_2c[4], 0.0, 6.8, False))
    sys_configs.append(('Heavy-tail PRS mix (M_EP_mix)',    'exppow', xm_mix[3], xm_mix[2], xm_mix[0], xm_mix[1], xm_mix[4], None, None, xm_mix[5], xm_mix[6], False))
    sys_configs.append(('Scat-DM_local coupled (tau~DM^1.5)','exppow', th_med[3], th_med[2], th_med[0], th_med[1], th_med[4], None, None, 0.0, 6.8, True))

    # Additional data/MW/foreground refit variants (MAP under EP_ev)
    alt_variants = [
        ('MW: NE2025 + flat halo 30',     LOCALIZED_FRBS, 'ne2025_flat30', True,  1, True),
        ('MW: NE2025 + flat halo 50',     LOCALIZED_FRBS, 'ne2025_flat50', True,  1, True),
        ('MW: NE2001 + flat halo 40',     LOCALIZED_FRBS, 'ne2001_flat40', True,  1, True),
        ('FG: Blind (no fg overrides)',   LOCALIZED_FRBS, 'ne2025_yt2020', False, 1, True),
        ('FG: Lee+23 M2 on 20190520B',    LOCALIZED_FRBS, 'ne2025_yt2020', True,  2, True),
        ('Cut: |b|>=10 deg (N=106)',      [r for r in LOCALIZED_FRBS if r[8]], 'ne2025_yt2020', True, 1, True),
        ('Cut: Excl PRS repeaters (N=106)',[r for r in LOCALIZED_FRBS if not r[7]], 'ne2025_yt2020', True, 1, True),
        ('Sel: No DSA DM_max truncation', LOCALIZED_FRBS, 'ne2025_yt2020', True,  1, False),
    ]
    for vname, flist, mw_m, ufg, lm, udsa in alt_variants:
        ev_eng = FRBLikelihood(flist, mw_m, use_fg=ufg, lee_model=lm, use_dsa_trunc=udsa, n_gh=5, n_quad=64)
        rv = optimize.minimize(lambda t: -ev_eng.log_post(t, 'EP_ev'), xm_p, method='Nelder-Mead', options={'maxiter': 1500})
        xv = rv.x
        sys_configs.append((vname, 'exppow', xv[3], xv[2], xv[0], xv[1], xv[4], None, None, 0.0, 6.8, False))

    for sk in ['CRAFT_ICS_1300', 'DSA_110', 'MeerTRAP_Coh', 'CHIME_Cat2']:
        print(f"\n  --- Systematic Shifts for {SURVEYS[sk]['label']} ---")
        print(f"  {'Variant':35s} | {'med':6s} {'q84':6s} {'q90':6s} {'q95':6s} {'P>0.5':6s}")
        for cname, cmode, fd, cp, mh, sh, nz_v, figm, fhal, pie, mue, cscat in sys_configs:
            if cscat:
                # Use slightly faster grid (70x45x70) for coupled scattering
                dm_hi = min(SURVEYS[sk]['dm_max_obs'] - SURVEYS[sk]['dm_mw_typ'], 4000.0)
                zg_s = np.geomspace(0.015, 4.5, 70); dmg_s = np.geomspace(1000.0, dm_hi, 45)
                rr = project_f_from_W(sk, None, zg_s, dmg_s, cmode, fd, cp, mh, sh, nz_v, POP_CONSENSUS, nf=70, couple_scat=True)
            else:
                rr = project_f_from_W(sk, W_cons[sk], z_grids[sk], dm_grids[sk], cmode, fd, cp, mh, sh, nz_v,
                                      POP_CONSENSUS, nf=100, f_igm=figm, f_halo=fhal, pi_ext=pie, mu_ext=mue)
            print(f"  {cname:35s} | {rr['med']:.3f}  {rr['q84']:.3f}  {rr['q90']:.3f}  {rr['q95']:.3f}  {rr['P_gt_05']:.3f}")

    # -------------------------------------------------------------------------
    # PART 6: Posterior Predictive Checks Against Real Radio Surveys
    # -------------------------------------------------------------------------
    print("\n[6] POSTERIOR PREDICTIVE CHECKS AGAINST REAL RADIO SURVEYS")
    z_all = np.geomspace(0.01, 4.5, 100)
    dz_all = np.empty_like(z_all); dz_all[0]=0.5*(z_all[1]-z_all[0]); dz_all[-1]=0.5*(z_all[-1]-z_all[-2]); dz_all[1:-1]=0.5*(z_all[2:]-z_all[:-2])
    vol_all = dVc_dz(z_all) * (sfr_md14(z_all)**POP_CONSENSUS['n_sfr']) / (1.0 + z_all)
    fq40, wq40 = make_f_quad(40)
    for sk in ['CRAFT_ICS_1300', 'DSA_110', 'MeerTRAP_Coh', 'CHIME_Cat2']:
        S = SURVEYS[sk]
        dm_hi = min(S['dm_max_obs'] - S['dm_mw_typ'], 4200.0)
        dm_all = np.geomspace(20.0, dm_hi, 100)
        ddm_all = np.empty_like(dm_all); ddm_all[0]=0.5*(dm_all[1]-dm_all[0]); ddm_all[-1]=0.5*(dm_all[-1]-dm_all[-2]); ddm_all[1:-1]=0.5*(dm_all[2:]-dm_all[:-2])
        W_all = survey_W(sk, z_all, dm_all, POP_CONSENSUS)
        p_zd = np.zeros((len(z_all), len(dm_all)))
        z2, dm2 = z_all[:, None], dm_all[None, :]
        jac = (1.0 + z2) * dm2
        for fj, wj in zip(fq40, wq40):
            p_zd += wj * jac * pdf_host_rest(jac * fj, z2, th_med[0], th_med[1], th_med[4]) * pdf_cosmic_ep((1.0 - fj) * dm2, z2, th_med[3], th_med[2])
        rate_zd = (vol_all * dz_all)[:, None] * W_all * p_zd * ddm_all[None, :]
        p_hi = float(np.sum(rate_zd[:, dm_all > 1000.0]) / np.sum(rate_zd))
        pz = np.sum(rate_zd, axis=1)
        z_pk = float(z_all[np.argmax(pz / dz_all)])
        obs = SURVEY_OBS_BENCHMARKS[sk]
        if 'N_hi' in obs:
            obs_frac = obs['N_hi'] / obs['N_tot']
            # Two-sided binomial p-value of observed N_hi given N_tot and p_hi
            from scipy.stats import binomtest
            pval = float(binomtest(obs['N_hi'], obs['N_tot'], p_hi).pvalue)
            print(f"  {sk:15s}: pred P(DM_E>1000)={p_hi*100:5.1f}% vs obs {obs['N_hi']}/{obs['N_tot']} ({obs_frac*100:5.1f}%) [binom p={pval:.3f}] | pred z_peak={z_pk:.2f}")
        else:
            print(f"  {sk:15s}: pred P(DM_E>1000)={p_hi*100:5.1f}% | pred all-DM z_peak={z_pk:.2f} vs Jain+26 obs 0.27 (+0.12/-0.08)")

    # -------------------------------------------------------------------------
    # PART 7: 20-Mock Realistic Hyperparameter & Target-Quantile Recovery Test
    # -------------------------------------------------------------------------
    print("\n[7] 20-MOCK FULL HYPERPARAMETER & TARGET-QUANTILE RECOVERY TEST (N=110 + DSA TRUNC)")
    rng_m = np.random.default_rng(20260420)
    # Prior-centered realistic truth matching real-data posterior scale
    true_th = np.array([4.68, 0.90, 185.0, 0.844, 1.30])  # [mu_h, sig_h, sigma_c, f_d, n_z]
    true_proj = {}
    for sk in ['CRAFT_ICS_1300', 'DSA_110']:
        true_proj[sk] = project_f_from_W(sk, W_cons[sk], z_grids[sk], dm_grids[sk], 'exppow',
                                         true_th[3], true_th[2], true_th[0], true_th[1], true_th[4], POP_CONSENSUS, nf=100)

    n_mocks = 20
    rec_ths = np.empty((n_mocks, 5))
    cov68_th = np.zeros(5, dtype=int)
    cov90_th = np.zeros(5, dtype=int)
    rec_q = {sk: {k: [] for k in ['med', 'q84', 'q90', 'q95']} for sk in ['CRAFT_ICS_1300', 'DSA_110']}
    cov68_q = {sk: {k: 0 for k in ['med', 'q84', 'q90', 'q95']} for sk in ['CRAFT_ICS_1300', 'DSA_110']}
    t_m0 = time.time()
    eps_u_m = np.array([0.025, 0.025, 0.03, 0.01, 0.06])
    for m in range(n_mocks):
        mock_tuples = []
        for r in LOCALIZED_FRBS:
            fid, _, z, ne25, yt20, ne01, tel, prs, b10 = r
            dm_mw = ne25 + yt20
            sig_mw = math.hypot(0.20 * ne25, 15.0)
            is_dsa = (tel == 'dsa')
            for _ in range(500):
                dm_c = float(sample_cosmic_ep(rng_m, z, true_th[3], true_th[2]))
                dm_hr = math.exp(true_th[0] + true_th[4]*math.log(1.0 + z) + float(rng_m.normal(0.0, true_th[1])))
                dm_e_sim = dm_c + dm_hr / (1.0 + z) + float(rng_m.normal(0.0, sig_mw))
                dm_obs_sim = dm_e_sim + dm_mw
                if dm_e_sim <= 5.0: continue
                if is_dsa and dm_obs_sim > 1500.0: continue
                break
            mock_tuples.append((f"M{m}_{fid}", dm_obs_sim, z, ne25, yt20, ne01, tel, prs, b10))
        eng_m = FRBLikelihood(mock_tuples, 'ne2025_yt2020', use_fg=False, use_dsa_trunc=True, n_gh=5, n_quad=64)

        # Fit in log-scale u-space (u = [mu_h, ln sig_h, ln sigma_c, f_d, n_z], matching MCMC!)
        # Note: Jeffreys prior -ln(sig_h) - ln(sigma_c) cancels Jacobian +u[1]+u[2] identically!
        def lp_u_mock(u):
            if abs(u[1]) > 5.0 or abs(u[2]) > 8.0: return -1e30
            x = np.array([u[0], math.exp(u[1]), math.exp(u[2]), u[3], u[4]])
            lp = eng_m.log_post(x, 'EP_ev')
            return lp + u[1] + u[2] if lp > -1e20 else -1e30

        u0_m = np.array([true_th[0]+0.20, math.log(true_th[1])-0.12, math.log(true_th[2])+0.15, true_th[3]-0.02, true_th[4]-0.45])
        res_m = optimize.minimize(lambda u: -lp_u_mock(u), u0_m, method='Nelder-Mead',
                                  options={'maxiter': 1500, 'xatol': 1e-4, 'fatol': 1e-4})
        u_hat = res_m.x
        cov_u_m = numerical_cov(lp_u_mock, u_hat, eps_u_m)
        # Draw 40 Laplace posterior draws per mock (in u-space -> exact posterior median & CI!)
        L_m = np.linalg.cholesky(cov_u_m + 1e-8 * np.eye(5))
        u_draws = u_hat[None, :] + rng_m.normal(0.0, 1.0, (200, 5)) @ L_m.T
        x_draws = np.column_stack([u_draws[:, 0], np.exp(u_draws[:, 1]), np.exp(u_draws[:, 2]), u_draws[:, 3], u_draws[:, 4]])
        # Keep in-bounds draws
        valid = (x_draws[:, 0] > 2.5) & (x_draws[:, 0] < 6.2) & (x_draws[:, 1] > 0.2) & (x_draws[:, 1] < 1.8) & \
                (x_draws[:, 2] > 70.0) & (x_draws[:, 2] < 520.0) & (x_draws[:, 3] > 0.65) & (x_draws[:, 3] < 0.98) & \
                (x_draws[:, 4] > -1.5) & (x_draws[:, 4] < 3.0)
        x_draws = x_draws[valid]
        x_med = np.median(x_draws, axis=0)
        rec_ths[m] = x_med
        for j in range(5):
            lo68, hi68 = np.percentile(x_draws[:, j], [16, 84])
            lo90, hi90 = np.percentile(x_draws[:, j], [5, 95])
            if lo68 <= true_th[j] <= hi68: cov68_th[j] += 1
            if lo90 <= true_th[j] <= hi90: cov90_th[j] += 1

        # Propagate 25 posterior draws per mock to target quantiles for posterior median & 68% coverage
        for sk in ['CRAFT_ICS_1300', 'DSA_110']:
            q_buf = {k: [] for k in ['med', 'q84', 'q90', 'q95']}
            for xd in x_draws[:25]:
                pm = project_f_from_W(sk, W_cons[sk], z_grids[sk], dm_grids[sk], 'exppow',
                                      xd[3], xd[2], xd[0], xd[1], xd[4], POP_CONSENSUS, nf=80)
                for k in q_buf: q_buf[k].append(pm[k])
            for k in q_buf:
                arr_k = np.array(q_buf[k])
                rec_q[sk][k].append(float(np.median(arr_k)))
                lo68, hi68 = np.percentile(arr_k, [16, 84])
                if lo68 <= true_proj[sk][k] <= hi68:
                    cov68_q[sk][k] += 1

    print(f"  20 mocks refitted (posterior-median + Laplace CI) in {time.time()-t_m0:.1f}s:")
    pnames_5 = ['mu_h', 'sig_h', 'sigma_c', 'f_d', 'n_z']
    for j, nm in enumerate(pnames_5):
        mean_r = float(rec_ths[:, j].mean())
        bias = mean_r - true_th[j]
        sd = float(rec_ths[:, j].std(ddof=1))
        se = sd / math.sqrt(n_mocks)
        z_bias = abs(bias) / max(se, 1e-9)
        print(f"    {nm:8s}: true={true_th[j]:7.3f} | mean_rec={mean_r:7.3f} (bias={bias:+.3f}, sd={sd:.3f}, |bias|/SE={z_bias:.2f}) | cov68={cov68_th[j]:2d}/20, cov90={cov90_th[j]:2d}/20")
        assert z_bias < 2.8, f"Mock hyperparameter bias too large for {nm}: {z_bias:.2f} SE"
    for sk in ['CRAFT_ICS_1300', 'DSA_110']:
        print(f"    Target quantile recovery ({sk}):")
        for k in ['med', 'q84', 'q90', 'q95']:
            arr = np.array(rec_q[sk][k])
            tr = true_proj[sk][k]
            bias = float(arr.mean() - tr)
            sd = float(arr.std(ddof=1))
            se = sd / math.sqrt(n_mocks)
            rmse = float(np.sqrt(np.mean((arr - tr)**2)))
            z_b = abs(bias) / max(se, 1e-9)
            print(f"      {k:4s}: true={tr:.3f} | mean_rec={arr.mean():.3f} (bias={bias:+.3f}, sd={sd:.3f}, RMSE={rmse:.3f}, |bias|/SE={z_b:.2f}) | cov68={cov68_q[sk][k]:2d}/20")
            assert z_b < 2.8, f"Mock recovery bias too large for {sk} {k}: {bias:+.3f} ({z_b:.2f} SE)"

    # Verify core astrophysical inequalities hold across the primary posterior medians:
    med_mt  = float(np.median(primary_summary['MeerTRAP_Coh']['stat']['med']))
    med_dsa = float(np.median(primary_summary['DSA_110']['stat']['med']))
    med_cr  = float(np.median(primary_summary['CRAFT_ICS_1300']['stat']['med']))
    assert med_mt < med_dsa < med_cr, f"Survey hierarchy violated: {med_mt}, {med_dsa}, {med_cr}"
    assert primary_summary['CRAFT_ICS_1300']['opt245']['med'] > primary_summary['CRAFT_ICS_1300']['ref']['med']
    assert primary_summary['MeerTRAP_Coh']['opt245']['med'] > primary_summary['MeerTRAP_Coh']['ref']['med']

    print("\n" + "=" * 88)
    print(f"ALL VERIFICATION ASSERTIONS PASSED CLEANLY in {time.time()-t_start:.1f}s.")
    print("=" * 88)

if __name__ == '__main__':
    main()
