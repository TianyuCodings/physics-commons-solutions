#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-001115 (PC-1115), Revision 1:
"Effect of fusion-relevant transmutation helium on low-temperature hardening
and embrittlement of RAFM steels"

Dependencies: Python 3 standard library + numpy + scipy ONLY (no network, no numba).
Runtime: < 60 seconds.

Verifies:
  1. Primary-source boron-chemistry & ARBOR2 tensile audit (Dethloff 2012 Table A.2;
     Gaganidze & Petersen 2011 KIT 7596 Tables 9-9, 9-10, 10-5, 10-6, 10-14).
  2. Analytical Theorems 1, 2 (corrected stereological S_v^GB = 3/d_PAG -> 6*R_alpha),
     and 3 (exact Bateman stochastic-dominance ordering).
  3. Channel 1 hardening benchmark (N = 30) WITHOUT the simulated Dethloff 3.7 nm
     f_burst factor (f_burst = 1.0 everywhere), measured bubble-diameter sensitivity,
     superposition-law audit, and strict LOSO-CV.
  4. Quantitative reconstruction of the published Yamamoto, Hribernik & Odette (2024)
     K_Jc(T) micromechanical model (OSTI 2483644 Report 26: sigma_y(T), rising sigma*(T),
     sigma_IG = 3000 - 0.9*He), verified against Report 26 Figs. 9, 10a, 11, 12, and 14.
  5. Channel 2 embrittlement head-to-head benchmark (N = 11) against null mean-shift
     baselines (in-sample & LOSO) and the actual reconstructed YO-2024 K_Jc(T) model;
     true zero-leakage end-to-end joint LOSO-CV (fitting k_He, gamma_IG, c_crit strictly
     on training folds with zero Henry 2008 or YO-2024 gamma_IG input); f_B^GB sensitivity;
     explicit fast-boron ARBOR discrepancy audit; and strictly leak-free IG benchmarks.
  6. Model-conditional 14 MeV fusion bounds (r = 10-12 appm He/dpa, 20-100 dpa,
     200-450 C) via joint hierarchical bootstrap (B = 300, N_MC = 2400) and direct
     side-by-side comparison with OSTI 2483644 Report 26 (He/dpa = 10 and 400 C window).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import math
import time
import numpy as np
from scipy.optimize import least_squares, brentq
from scipy.integrate import quad

T0_START = time.perf_counter()

# ============================================================================
# 1. LOW-HE FISSION BASELINE & FOREMAN-MAKIN SUPERPOSITION (OSTI 2483644 R14)
# ============================================================================
def shear_modulus_ratio(T_C):
    """Temperature-dependent shear modulus ratio mu(T)/mu(25 C) for Fe-9Cr RAFM steel."""
    return (82.0 - 0.026 * T_C) / (82.0 - 0.026 * 25.0)


def yo2020_ni_baseline(alloy_class, dpa, T_irr, T_test):
    """
    Low-He fission hardening baseline Delta_sigma_y,N(dpa, T_irr, T_test) from
    Yamamoto & Odette (2020, OSTI 2483644 Report 14, Eq. 1 & Table 2) with
    SPICE/F82H temperature recovery profile between 310 C and 430 C.
    """
    params = {
        'EUROFER97': (4.5, 437.0, 10.1, 19.4),
        'F82H':      (8.1, 424.1, 25.1,  8.5),
        '9CrW':      (6.8, 436.7, 12.0, 32.4),
        '9CrMo':     (7.7, 539.8,  4.3, 38.1),
    }
    dpa0, dsys, dpap, cyp = params[alloy_class]
    base300 = dsys * math.sqrt(1.0 - math.exp(-dpa / dpa0))
    if dpa > dpap:
        base300 += cyp * (math.sqrt(dpa) - math.sqrt(dpap))
    if T_irr <= 310.0:
        fT = 1.0 + 0.0005 * (300.0 - T_irr)
    elif T_irr < 430.0:
        fT = max(0.0, (1.0 - (T_irr - 310.0) / 120.0) ** 1.8)
    else:
        fT = 0.0
    return max(0.0, base300 * fT * shear_modulus_ratio(T_test))


def fm_superpos(sN, sHe, S=0.2, sig_u=203.0):
    """Foreman-Makin mixed superposition law (Yamamoto & Odette 2020, R14 Eq. 2)."""
    s2 = sN * sN + sHe * sHe
    return S * math.sqrt(s2) + (1.0 - S) * (math.sqrt(s2 + sig_u * sig_u) - sig_u)


def invert_fm_sN(dsy_ref, sHe_ref, S=0.2, sig_u=203.0):
    """Invert fm_superpos(sN, sHe_ref, S, sig_u) == dsy_ref for bare dpa barrier sN >= 0."""
    if dsy_ref <= 0.0 or fm_superpos(0.0, sHe_ref, S, sig_u) >= dsy_ref:
        return 0.0
    lo, hi = 0.0, dsy_ref + 2.0 * sig_u + 1500.0
    for _ in range(64):
        mid = 0.5 * (lo + hi)
        if fm_superpos(mid, sHe_ref, S, sig_u) < dsy_ref:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def mix_superpos(sN, sHe, lam=0.0, S=0.2, sig_u=203.0):
    """General mixed LS/RSS superposition between sN and sHe inside Foreman-Makin."""
    s_rad = (1.0 - lam) * math.sqrt(sN * sN + sHe * sHe) + lam * (sN + sHe)
    return S * s_rad + (1.0 - S) * (math.sqrt(s_rad * s_rad + sig_u * sig_u) - sig_u)


def invert_mix_sN(dsy_ref, sHe_ref, lam=0.0, S=0.2, sig_u=203.0):
    if dsy_ref <= 0.0 or mix_superpos(0.0, sHe_ref, lam, S, sig_u) >= dsy_ref:
        return 0.0
    lo, hi = 0.0, dsy_ref + 2.0 * sig_u + 1500.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if mix_superpos(mid, sHe_ref, lam, S, sig_u) < dsy_ref:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ============================================================================
# 2. AUDITED MULTI-SURROGATE EXPERIMENTAL DATABASES (ALL FROM OPENED SOURCES)
# ============================================================================
# Channel 1 Hardening Database (N = 30):
# (id, group, alloy, T_irr_C, T_test_C, dpa, c_He, c_He_ref, r_He_dpa,
#  dsy_ref_MPa, dsy_He_obs_MPa, err_MPa, is_paired, source)
HARDENING_DATA = [
    # Group 1: Paired 58Ni / 60Ni in HFIR (9.5-11.0 appm He/dpa)
    ("Kim20_300",   "Ni58_60",  "9Cr2WVTa", 301.0, 300.0, 24.0, 228.0,   7.0,  9.5, 471.0, 157.0, 30.0, True,  "Kim et al. 2021 (JNM 545, OSTI 1760135), Tbl 1 & 3"),
    ("Kim20_400",   "Ni58_60",  "9Cr2WVTa", 360.0, 400.0, 24.0, 228.0,   7.0,  9.5,  42.0,  63.0, 25.0, True,  "Kim et al. 2021 (JNM 545, OSTI 1760135), Tbl 1 & 3"),
    ("ORNL23_300",  "Ni58_60",  "F82H",     300.0, 300.0, 85.1, 936.0,  26.0, 11.0, 393.0, 160.0, 32.0, True,  "Bhattacharya et al. ORNL/TM-2023/2970 (OSTI 1994663), Fig 26 & 28"),
    ("ORNL23_RT",   "Ni58_60",  "F82H",     300.0,  25.0, 79.4, 873.0,  25.0, 11.0, 556.0, 101.0, 33.0, True,  "Bhattacharya et al. ORNL/TM-2023/2970 (OSTI 1994663), Fig 28"),

    # Group 2: Paired 10B / 11B (ADS3 vs ADS2 in HFR SPICE & BOR-60 ARBOR; F82H+10B vs 11B in JMTR)
    ("SPICE_250",   "B10_11",   "EUROFER97",250.0, 230.0, 13.6, 439.0,  91.0, 32.3, 445.0,  52.0, 35.0, True,  "Gaganidze 2008 FZKA 7371 / Dethloff 2012 Tbl A.1"),
    ("SPICE_300",   "B10_11",   "EUROFER97",300.0, 300.0, 14.8, 439.0,  91.0, 29.7, 380.0,  -8.0, 35.0, True,  "Dethloff 2012 KIT thesis, Tbl A.1"),
    ("SPICE_405",   "B10_11",   "EUROFER97",405.0,  23.0, 18.1, 439.0,  91.0, 24.3,  48.0,  77.0, 25.0, True,  "Gaganidze 2008 FZKA 7371, App 8.3 & Tbl 2-1"),
    ("ARBOR1_330",  "B10_11",   "EUROFER97",330.0, 330.0, 30.2,  66.2,  19.9,  2.2, 476.7,  31.6, 30.0, True,  "Dethloff 2012 Tbl A.2a (Petersen FZKA 7517)"),
    ("ARBOR2_330",  "B10_11",   "EUROFER97",330.0, 330.0, 69.8, 141.3,  43.8,  2.0, 673.0,  55.2, 45.0, True,  "Dethloff 2012 Tbl A.2b (primary KIT 7596 350C: 563.2, +34.2)"),
    ("Wakai_300RT", "B10_11",   "F82H",     300.0,  20.0,  2.3, 331.0,  14.0,144.0, 200.0,  43.0, 25.0, True,  "Wakai et al. 2004/2005 Mater. Trans., Tbl 2"),
    ("Wakai_300T3", "B10_11",   "F82H",     300.0, 300.0,  2.3, 331.0,  14.0,144.0,  95.0,  52.0, 25.0, True,  "Wakai et al. 2005 Mater. Trans. 46, Tbl 2"),
    ("Wakai_300T4", "B10_11",   "F82H",     300.0, 400.0,  2.3, 331.0,  14.0,144.0,  55.0,  52.0, 25.0, True,  "Wakai et al. 2005 Mater. Trans. 46, Tbl 2"),
    ("Wakai_150RT", "B10_11",   "F82H",     150.0,  20.0,  1.9, 330.0,  15.0,174.0, 347.0, -10.0, 25.0, True,  "Wakai et al. 2005 Mater. Trans. 46, Tbl 3"),

    # Group 3: Pure Isotope 54Fe-F82H (HFIR JP28/29) & ISHI (HFIR 500 C)
    ("Fe54_300",    "Fe54_ISHI","F82H",     300.0,  25.0, 80.0, 180.0,  24.0,  2.25,510.0,  61.0, 52.0, True,  "Bhattacharya et al. DOE/ER-0313/69 (OSTI 1783295) Sec 2.5"),
    ("ISHI_E97_500","Fe54_ISHI","EUROFER97",500.0, 500.0, 21.2,1230.0,   0.0, 58.0,  34.3, 283.7, 45.0, True,  "Yamamoto & Odette OSTI 2483644 R14 Tbl 4"),
    ("ISHI_F82_500","Fe54_ISHI","F82H",     500.0, 500.0, 21.2,1230.0,   0.0, 58.0,  45.9, 413.2, 55.0, True,  "Yamamoto & Odette OSTI 2483644 R14 Tbl 4 (20%CW)"),

    # Group 4: SINQ / STIP Spallation (as-irradiated + 750 C annealed bare He-bubble points)
    ("Knitel_RT",   "SINQ",     "EUROFER97",250.0,  20.0, 11.0, 540.0,   0.0, 49.1,
     yo2020_ni_baseline("EUROFER97", 11.0, 250.0, 20.0), 517.0 - yo2020_ni_baseline("EUROFER97", 11.0, 250.0, 20.0), 40.0, False, "Knitel et al. 2018 NME 17 (STIP-V)"),
    ("Knitel_200",  "SINQ",     "EUROFER97",250.0, 200.0, 11.0, 540.0,   0.0, 49.1,
     yo2020_ni_baseline("EUROFER97", 11.0, 250.0, 200.0), 453.0 - yo2020_ni_baseline("EUROFER97", 11.0, 250.0, 200.0), 40.0, False, "Knitel et al. 2018 NME 17 (STIP-V)"),
    ("Henry_EM10an","SINQ",     "9CrMo",    307.0,  25.0, 19.8,1750.0,   0.0, 88.4,   0.0, 435.0, 35.0, True,  "Henry et al. 2008 JNM 377, Tbl 3 G23 (750C ann)"),
    ("Henry_T91an", "SINQ",     "9CrMo",    292.0,  25.0, 19.9,1825.0,   0.0, 91.7,   0.0, 381.0, 35.0, True,  "Henry et al. 2008 JNM 377, Tbl 3 F10 (750C ann)"),
    ("Hen_EM10_108","SINQ",     "9CrMo",    108.0,  25.0,  6.5, 500.0,   0.0, 76.9,
     yo2020_ni_baseline("9CrMo", 6.5, 108.0, 25.0), (989.0 - 566.0) - yo2020_ni_baseline("9CrMo", 6.5, 108.0, 25.0), 50.0, False, "Henry et al. 2008 Tbl 2-3 G10"),
    ("Hen_EM10_173","SINQ",     "9CrMo",    173.0,  25.0,  9.8, 795.0,   0.0, 81.1,
     yo2020_ni_baseline("9CrMo", 9.8, 173.0, 25.0), (1116.0 - 566.0) - yo2020_ni_baseline("9CrMo", 9.8, 173.0, 25.0), 50.0, False, "Henry et al. 2008 Tbl 2-3 G8"),
    ("Hen_EM10_210","SINQ",     "9CrMo",    210.0,  25.0, 14.1,1205.0,   0.0, 85.5,
     yo2020_ni_baseline("9CrMo", 14.1, 210.0, 25.0), (1234.5 - 566.0) - yo2020_ni_baseline("9CrMo", 14.1, 210.0, 25.0), 50.0, False, "Henry et al. 2008 Tbl 2-3 G4,G6"),
    ("Hen_EM10_245","SINQ",     "9CrMo",    245.0,  25.0, 15.8,1370.0,   0.0, 86.7,
     yo2020_ni_baseline("9CrMo", 15.8, 245.0, 25.0), (1246.0 - 566.0) - yo2020_ni_baseline("9CrMo", 15.8, 245.0, 25.0), 50.0, False, "Henry et al. 2008 Tbl 2-3 G16,G24"),
    ("Hen_EM10_275","SINQ",     "9CrMo",    275.0,  25.0, 18.6,1645.0,   0.0, 88.4,
     yo2020_ni_baseline("9CrMo", 18.6, 275.0, 25.0), (1267.0 - 566.0) - yo2020_ni_baseline("9CrMo", 18.6, 275.0, 25.0), 50.0, False, "Henry et al. 2008 Tbl 2-3 G1"),
    ("Hen_EM10_307","SINQ",     "9CrMo",    307.0,  25.0, 19.8,1750.0,   0.0, 88.4,
     yo2020_ni_baseline("9CrMo", 19.8, 307.0, 25.0), (1256.0 - 566.0) - yo2020_ni_baseline("9CrMo", 19.8, 307.0, 25.0), 50.0, False, "Henry et al. 2008 Tbl 2-3 G15"),
    ("Hen_EM10_366","SINQ",     "9CrMo",    366.0, 350.0, 19.8,1750.0,   0.0, 88.4,
     yo2020_ni_baseline("9CrMo", 19.8, 366.0, 350.0), (1051.0 - 512.0) - yo2020_ni_baseline("9CrMo", 19.8, 366.0, 350.0), 50.0, False, "Henry et al. 2008 Tbl 2-3 G19"),
    ("Jia_F82_250a","SINQ",     "F82H",     250.0,  25.0,  9.1, 532.0,   0.0, 58.5,
     yo2020_ni_baseline("F82H", 9.1, 250.0, 25.0), 388.0 - yo2020_ni_baseline("F82H", 9.1, 250.0, 25.0), 45.0, False, "Jia & Dai 2006 / OSTI 2483644 R26 Fig 9a"),
    ("Jia_F82_250b","SINQ",     "F82H",     250.0,  25.0, 14.7,1176.0,   0.0, 80.0,
     yo2020_ni_baseline("F82H", 14.7, 250.0, 25.0), 575.0 - yo2020_ni_baseline("F82H", 14.7, 250.0, 25.0), 45.0, False, "Jia & Dai 2006 / OSTI 2483644 R26 Fig 9b"),
    ("Jia_F82_400", "SINQ",     "F82H",     400.0,  25.0, 19.5,1560.0,   0.0, 80.0,
     yo2020_ni_baseline("F82H", 19.5, 400.0, 25.0), 369.0 - yo2020_ni_baseline("F82H", 19.5, 400.0, 25.0), 45.0, False, "Jia & Dai 2006 / OSTI 2483644 R26 Fig 9c"),
]

# Channel 2 Embrittlement Transition-Temperature Shift Database (N = 11):
# (id, group, surr_type, alloy, metric, T_irr, dpa, d_PAG_um, c_He, c_He_ref,
#  dsy_ref, dsy_He_meas, dT_He_obs_C, err_C, source)
C_M = {'CVN': 0.48, 'MC': 0.70, 'SP': 0.21}
KAPPA_M = {'CVN': 2.3, 'MC': 3.2, 'SP': 2.1}

EMBRITTLEMENT_DATA = [
    ("Chen_JP27_300", "Ni58_60", "Ni58_HFIR",   "F82H",      "MC",  300.0, 16.0, 45.0, 176.0,  5.0, 340.0, None,   -7.0, 18.0, "Chen et al. 2020 JNM 542 (OSTI 1661236), Fig 6 & 11"),
    ("Chen_JP27_400", "Ni58_60", "Ni58_HFIR",   "F82H",      "MC",  400.0, 21.0, 45.0, 231.0,  6.0,  20.0, None,  +20.0, 18.0, "Chen et al. 2020 JNM 542 (OSTI 1661236), Fig 6 & 11"),
    ("Chen_JP29_70d", "Ni58_60", "Ni58_HFIR",   "F82H",      "MC",  375.0, 70.0, 45.0, 770.0, 21.0,  45.0, None, +132.0, 22.0, "Chen et al. 2020 JNM 542 (OSTI 1661236), Sec 3.5 & Fig 9,11"),
    ("SPICE_250",     "B10_th",  "B10_thermal", "EUROFER97", "CVN", 250.0, 13.6, 21.4, 439.0, 91.0, 445.0, 52.0,  +99.0, 35.0, "Gaganidze 2008 FZKA 7371, App 8.3"),
    ("SPICE_350",     "B10_th",  "B10_thermal", "EUROFER97", "CVN", 350.0, 17.4, 21.4, 439.0, 91.0, 205.0, None, +155.0, 25.0, "Gaganidze 2008 FZKA 7371, App 8.3"),
    ("SPICE_405",     "B10_th",  "B10_thermal", "EUROFER97", "CVN", 405.0, 18.1, 21.4, 439.0, 91.0,  48.0, 77.0, +104.0, 25.0, "Gaganidze 2008 FZKA 7371, App 8.3 & Tbl 2-1"),
    ("ARBOR1_330",    "B10_fast","B10_fast",    "EUROFER97", "CVN", 330.0, 22.4, 21.4,  50.0, 13.0, 476.7, 31.6,  +26.0, 20.0, "Dethloff 2012 Tbl A.2a (BOR-60)"),
    ("ARBOR2_330",    "B10_fast","B10_fast",    "EUROFER97", "CVN", 330.0, 69.8, 21.4, 141.3, 43.8, 673.0, 55.2,  +48.0, 20.0, "Dethloff 2012 Tbl A.2b / KIT 7596 Tbl 9-9,9-10"),
    ("Yao_E97_165",   "SINQ",    "SINQ",        "EUROFER97", "SP",  165.0,  8.5, 16.0, 670.0,  0.0, 420.0, None,    0.0, 20.0, "Yao & Dai 2021 JNM 544, Tbl 2"),
    ("Yao_E97_305",   "SINQ",    "SINQ",        "EUROFER97", "SP",  305.0, 15.8, 16.0,1370.0,  0.0, 430.0, None, +144.0, 25.0, "Yao & Dai 2021 JNM 544, Tbl 2"),
    ("Yao_Opt_305",   "SINQ",    "SINQ",        "OptiferIX", "SP",  305.0, 15.8, 30.0,1370.0,  0.0, 430.0, None, +184.0, 25.0, "Yao & Dai 2021 JNM 544, Tbl 2"),
]

# ============================================================================
# 3. ANALYTICAL SURROGATE KINETICS & GB HELIUM EQUIVALENCE
# ============================================================================
_GL_X, _GL_W = np.polynomial.legendre.leggauss(32)


def K_kin(surr, D_end, eta_s=15.0, D_s=6.0):
    """
    Dose-integrated kinetic GB helium delivery factor:
      K_kin = [ int_0^D g(D) * (k_m(inf)/k_m(D)) dD ] / [ int_0^D g(D) dD ]
    with k_m(D)/k_0 = sqrt(1 + eta_s * (1 - exp(-D/D_s))).
    """
    km_inf = math.sqrt(1.0 + eta_s)

    def eval_seg(a, b):
        D = 0.5 * (b - a) * _GL_X + 0.5 * (a + b)
        w = 0.5 * (b - a) * _GL_W
        rk = km_inf / np.sqrt(1.0 + eta_s * (1.0 - np.exp(-D / D_s)))
        if surr == 'Ni58_HFIR':
            g = np.maximum(0.0, np.exp(-0.006 * D) - np.exp(-0.12 * D))
        elif surr == 'B10_thermal':
            g = np.exp(-D / 0.34)
        elif surr == 'B10_fast':
            g = np.exp(-D / 212.3)
        else:
            g = np.ones_like(D)
        return float(np.sum(w * g * rk)), float(np.sum(w * g))

    if D_end > 2.0:
        n1, d1 = eval_seg(0.0, 2.0)
        n2, d2 = eval_seg(2.0, D_end)
        return (n1 + n2) / max(d1 + d2, 1e-15)
    n, d = eval_seg(0.0, D_end)
    return n / max(d, 1e-15)


def c_eq_GB(c_He, surr_type, T_irr, dpa, d_PAG_um, f_B_GB=0.0, eta_s=15.0, D_s=6.0, T_v=200.0):
    """
    Fusion-equivalent grain-boundary helium concentration [appm], normalized to
    reference 14 MeV fusion (50 dpa, 300 C, homogeneous matrix).
    Uses corrected stereological GB area per unit volume S_v^GB = 3 / d_PAG
    (each GB shared by two grains), giving geometric crossover 6 * R_alpha = 14.4 um
    (R_alpha = 2.4 um). Primary model uses f_B_GB = 0.0 (homogeneous matrix B
    consistent with Dethloff 2012 Sec. 3.4.3.1 AES/EFTEM); sensitivity across
    f_B_GB in [0, 1] is explicitly audited in Check 5.
    """
    if c_He <= 0.0:
        return 0.0
    K_ref = K_kin('fusion', 50.0, eta_s, D_s)
    K_s = K_kin(surr_type, dpa, eta_s, D_s)
    if surr_type in ('B10_thermal', 'B10_fast'):
        chi = (1.0 - f_B_GB) + f_B_GB * max(1.0, d_PAG_um / (6.0 * 2.4))
    else:
        chi = 1.0
    f_mob = 1.0 / (1.0 + math.exp(-(T_irr - T_v) / 25.0))
    return c_He * (K_s / K_ref) * chi * f_mob


# ============================================================================
# 4. CHECK 1: BORON-CHEMISTRY & PRIMARY ARBOR2 AUDIT (DETHLOFF / KIT 7596)
# ============================================================================
print("=" * 78)
print("CHECK 1: BORON-CHEMISTRY & PRIMARY ARBOR2 AUDIT (Dethloff 2012 & KIT 7596)")
print("=" * 78)
ar1_chem_dT = (174.0 - (-74.0)) - (107.0 - (-90.0))
ar1_pair_dT = (174.0 - (-100.0)) - (174.0 - (-74.0))
ar2_chem_dT = (238.0 - (-74.0)) - (136.0 - (-90.8))
ar2_pair_dT = (260.0 - (-100.0)) - (238.0 - (-74.0))
ar1_chem_frac = ar1_chem_dT / (ar1_chem_dT + ar1_pair_dT)
ar2_chem_frac = ar2_chem_dT / (ar2_chem_dT + ar2_pair_dT)
# Primary KIT 7596 ARBOR2 post-irradiation anneal (550C/3h) & separated T_test tensile audit:
ar2_pia_pair_dT = 210.0 - 174.0       # KIT 7596 pp. 19-20 (ADS3 residual 210 C vs ADS2 174 C)
ar2_t350_dsy_ads2 = 977.0 - 413.8     # KIT 7596 Tbl 10-5 & 10-14 (350 C)
ar2_t350_dsy_ads3 = 1004.0 - 406.6    # KIT 7596 Tbl 10-6 & 10-14 (350 C)
ar2_t350_pair_dsy = ar2_t350_dsy_ads3 - ar2_t350_dsy_ads2
ar2_pia350_pair_dsy = (568.0 - 406.6) - (514.0 - 413.8)
ar2_t20_diff_rp02 = 1268.0 - 1199.0   # KIT 7596 Tbl 10-5 & 10-6 (20 C)

assert abs(ar1_chem_dT - 51.0) < 1e-9 and abs(ar1_pair_dT - 26.0) < 1e-9
assert abs(ar2_chem_dT - 85.2) < 1e-9 and abs(ar2_pair_dT - 48.0) < 1e-9
assert abs(ar2_pia_pair_dT - 36.0) < 1e-9
assert abs(ar2_t350_pair_dsy - 34.2) < 1e-9 and abs(ar2_pia350_pair_dsy - 61.2) < 1e-9
print(f"  ARBOR1 (22.4 dpa): ADS2-E97 = +{ar1_chem_dT:.1f} C ({100*ar1_chem_frac:.1f}% non-He B chemistry);")
print(f"    Paired ADS3-ADS2 = +{ar1_pair_dT:.1f} C (note: irr DBTT identical 174 vs 174 C; unirr offset -100 vs -74 C)")
print(f"  ARBOR2 (69.8 dpa): ADS2-E97 = +{ar2_chem_dT:.1f} C ({100*ar2_chem_frac:.1f}% non-He B chemistry);")
print(f"    Paired ADS3-ADS2 = +{ar2_pair_dT:.1f} C (irr DBTT 260 vs 238 C = +22 C; post-550C/3h PIA = +{ar2_pia_pair_dT:.1f} C)")
print(f"  KIT 7596 Primary Tensile Audit (ARBOR2, 70.1 dpa): T_test=350 C -> dsy_ref={ar2_t350_dsy_ads2:.1f} MPa,")
print(f"    paired dsy_He = +{ar2_t350_pair_dsy:.1f} MPa (post-PIA: +{ar2_pia350_pair_dsy:.1f} MPa); T_test=20 C -> dRp02 = +{ar2_t20_diff_rp02:.1f} MPa.")


# ============================================================================
# 5. CHECK 2: ANALYTICAL THEOREMS 1, 2 (CORRECTED), AND 3
# ============================================================================
print("\n" + "=" * 78)
print("CHECK 2: ANALYTICAL THEOREMS 1, 2 (CORRECTED S_v^GB = 3/d_PAG), AND 3")
print("=" * 78)

# Theorem 1a: Volume-invariant Orowan helium-conservation law
M_T, alpha_b, mu_0, b_vec, x_He, d_b0 = 3.06, 0.19, 82000.0, 0.248, 0.85, 1.80
kappa_orowan_0 = M_T * alpha_b * mu_0 * b_vec * math.sqrt(6e-6 / (math.pi * x_He)) / d_b0
for a0 in (0.2866, 0.2950, 0.3100):
    Om = a0**3 / 2.0
    c_appm = 750.0
    N_b = (c_appm * 1e-6 / Om) / (x_He * (math.pi / 6.0) * d_b0**3 / Om)
    sig_d = M_T * alpha_b * mu_0 * b_vec * math.sqrt(N_b * d_b0)
    assert abs(sig_d - kappa_orowan_0 * math.sqrt(c_appm)) < 1e-11
kappa_orowan_fm = M_T * 0.224 * mu_0 * b_vec * math.sqrt(6e-6 / (math.pi * x_He)) / 1.60
print(f"  [PASS] Theorem 1a: Omega cancels identically (err < 1e-11);")
print(f"         kappa_theory(a_b=0.19, d_b=1.80nm)  = {kappa_orowan_0:.4f} MPa/sqrt(appm)")
print(f"         kappa_theory(a_b=0.224, d_b=1.60nm) = {kappa_orowan_fm:.4f} MPa/sqrt(appm)")

# Theorem 1b: Masking monotonicity and quadratic low-He asymptotics
def d_dsyHe_dsN(sN, sHe, S=0.2, su=203.0):
    r1 = math.sqrt(sN**2 + sHe**2)
    r2 = math.sqrt(sN**2 + sHe**2 + su**2)
    r0 = math.sqrt(sN**2 + su**2)
    return S * (sN / r1 - 1.0) + (1.0 - S) * (sN / r2 - sN / r0)

for sN_t, sHe_t in [(50.0, 150.0), (200.0, 300.0), (500.0, 400.0)]:
    eps = 1e-4
    nd = ((fm_superpos(sN_t + eps, sHe_t) - fm_superpos(sN_t + eps, 0.0)) -
          (fm_superpos(sN_t - eps, sHe_t) - fm_superpos(sN_t - eps, 0.0))) / (2.0 * eps)
    ad = d_dsyHe_dsN(sN_t, sHe_t)
    assert abs(nd - ad) < 1e-8 and ad < 0.0
sN_asym, sHe_asym = 500.0, 1.0
asym_pred = (sHe_asym**2 / (2.0 * sN_asym)) * (0.2 + 0.8 * sN_asym / math.sqrt(sN_asym**2 + 203.0**2))
asym_exact = fm_superpos(sN_asym, sHe_asym) - fm_superpos(sN_asym, 0.0)
assert abs(asym_exact / asym_pred - 1.0) < 1e-5
print("  [PASS] Theorem 1b: Masking derivative < 0 (err < 1e-8) & quadratic low-He asymptotics (< 1e-5)")

# Theorem 2: Spherical Helmholtz GB capture & corrected 1D recoil capture (S_v^GB = 3/d_PAG)
for d_pag in (16.0, 21.4, 55.0):
    R_g = 0.5 * d_pag
    km = 30.0
    x = km * R_g
    def c_val(r):
        ratio = math.exp(-km * (R_g - r)) * (1.0 - math.exp(-2.0 * km * r)) / (1.0 - math.exp(-2.0 * km * R_g))
        return (1.0 / km**2) * (1.0 - (R_g / r) * ratio)
    r0, dr = R_g - 0.5 / km, 1e-5
    d2c = (c_val(r0 + dr) - 2.0 * c_val(r0) + c_val(r0 - dr)) / (dr * dr)
    dc = (c_val(r0 + dr) - c_val(r0 - dr)) / (2.0 * dr)
    assert abs(d2c + (2.0 / r0) * dc - (km**2) * c_val(r0) + 1.0) < 1e-5
    eps_r = 1e-6
    flux_num = -(c_val(R_g) - c_val(R_g - eps_r)) / eps_r
    coth_x = (1.0 + math.exp(-2.0 * x)) / (1.0 - math.exp(-2.0 * x))
    flux_ana = (1.0 / km) * (coth_x - 1.0 / x)
    assert abs(flux_num - flux_ana) / flux_ana < 1e-4
R_alpha, km_t = 2.4, 30.0
rec_num, _ = quad(lambda z: math.exp(-km_t * z) / R_alpha, 0.0, R_alpha)
rec_ana = (1.0 - math.exp(-km_t * R_alpha)) / (km_t * R_alpha)
assert abs(rec_num - rec_ana) < 1e-14
# Verify corrected chi_seg genuinely varies with f_B_GB for EUROFER97 (d_PAG = 21.4 um > 14.4 um)
chi_0   = (1.0 - 0.0) + 0.0 * max(1.0, 21.4 / (6.0 * 2.4))
chi_05  = (1.0 - 0.5) + 0.5 * max(1.0, 21.4 / (6.0 * 2.4))
chi_10  = (1.0 - 1.0) + 1.0 * max(1.0, 21.4 / (6.0 * 2.4))
assert abs(chi_0 - 1.0) < 1e-12 and abs(chi_05 - 1.2430555556) < 1e-6 and abs(chi_10 - 1.4861111111) < 1e-6
for st_t in ('Ni58_HFIR', 'fusion', 'B10_fast', 'B10_thermal'):
    D_t = 18.0
    km_inf = math.sqrt(16.0)
    rk = lambda D: km_inf / math.sqrt(1.0 + 15.0 * (1.0 - math.exp(-D / 6.0)))
    gf = {
        'Ni58_HFIR': lambda D: max(0.0, math.exp(-0.006 * D) - math.exp(-0.12 * D)),
        'fusion': lambda D: 1.0,
        'B10_fast': lambda D: math.exp(-D / 212.3),
        'B10_thermal': lambda D: math.exp(-D / 0.34),
    }[st_t]
    q_ref = quad(lambda D: gf(D) * rk(D), 0.0, D_t)[0] / quad(gf, 0.0, D_t)[0]
    assert abs(K_kin(st_t, D_t) - q_ref) < 1e-12
print(f"  [PASS] Theorem 2: Spherical Helmholtz (<1e-4), 1D recoil (<1e-14), GL quad (<1e-12),")
print(f"         corrected chi_seg(21.4 um, 6*R_alpha=14.4 um): f_B=0/0.5/1.0 -> {chi_0:.3f}/{chi_05:.3f}/{chi_10:.3f}")

# Theorem 3: Stochastic-dominance ordering
l1_ni, l2_ni = 0.006, 0.12
g_ni_f = lambda D: math.exp(-l1_ni * D) - math.exp(-l2_ni * D)
G_ni_f = lambda D: (1.0 - math.exp(-l1_ni * D)) / l1_ni - (1.0 - math.exp(-l2_ni * D)) / l2_ni
D_FSD = brentq(lambda D: D * g_ni_f(D) - G_ni_f(D), 26.0, 150.0)
D_SSD = brentq(lambda D: quad(lambda u: u * g_ni_f(u), 0.0, D)[0] / G_ni_f(D) - 0.5 * D, 59.0, 200.0)
assert abs(D_FSD - 58.9991) < 1e-3 and abs(D_SSD - 95.2671) < 1e-3
for eta_t in (3.0, 8.0, 15.0, 30.0, 50.0):
    for D_s_t in (2.0, 4.5, 6.0, 8.1, 15.0):
        for D_end_t in (2.0, 10.0, 20.0, 50.0, 100.0):
            assert K_kin('Ni58_HFIR', D_end_t, eta_t, D_s_t) < K_kin('fusion', D_end_t, eta_t, D_s_t) < K_kin('B10_fast', D_end_t, eta_t, D_s_t) < K_kin('B10_thermal', D_end_t, eta_t, D_s_t)
K_ref50 = K_kin('fusion', 50.0)
print(f"  [PASS] Theorem 3: Strict ordering K_Ni58 < K_fusion < K_B_fast < K_B_thermal (125 triples);")
print(f"         D_FSD = {D_FSD:.3f} dpa, D_SSD = {D_SSD:.3f} dpa; K/K_fus(50dpa): "
      f"Ni58(16/70)={K_kin('Ni58_HFIR',16)/K_ref50:.3f}/{K_kin('Ni58_HFIR',70)/K_ref50:.3f}, "
      f"B_fast(22.4/69.8)={K_kin('B10_fast',22.4)/K_ref50:.3f}/{K_kin('B10_fast',69.8)/K_ref50:.3f}, "
      f"B_th(15)={K_kin('B10_thermal',15)/K_ref50:.3f}")


# ============================================================================
# 6. CHECK 3: CHANNEL 1 HARDENING (NO SIMULATED f_burst!) & SUPERPOSITION AUDIT
# ============================================================================
print("\n" + "=" * 78)
print("CHECK 3: CHANNEL 1 HARDENING (f_burst = 1.0, NO SIMULATED 3.7 nm) & LOSO-CV")
print("=" * 78)

def pred_yo2020_ch1(row):
    _, _, _, Ti, Tt, dpa, cHe, cRef, r, dsy_ref, _, _, _, _ = row
    s1 = 28.4 * max(0.0, math.sqrt(cHe) - 20.8)
    s0 = 28.4 * max(0.0, math.sqrt(cRef) - 20.8)
    sN = invert_fm_sN(dsy_ref, s0, 0.2, 203.0)
    return fm_superpos(sN, s1, 0.2, 203.0) - dsy_ref


def pred_orowan_ch1(row, k_He, S=0.2, sig_u=203.0, T_v=200.0, lam=0.0):
    """Orowan Ch1 prediction with f_burst = 1.0 identically (no simulated burst factor)."""
    _, _, _, Ti, Tt, dpa, cHe, cRef, r, dsy_ref, _, _, _, _ = row
    mu_r = shear_modulus_ratio(Tt)
    f_mob = 1.0 / (1.0 + math.exp(-(Ti - T_v) / 25.0))
    s1 = k_He * mu_r * f_mob * math.sqrt(max(0.0, cHe))
    s0 = k_He * mu_r * f_mob * math.sqrt(max(0.0, cRef))
    if lam == 0.0:
        sN = invert_fm_sN(dsy_ref, s0, S, sig_u)
        return fm_superpos(sN, s1, S, sig_u) - dsy_ref
    sN = invert_mix_sN(dsy_ref, s0, lam, S, sig_u)
    return mix_superpos(sN, s1, lam, S, sig_u) - dsy_ref


def fit_ch1_k(rows, S=0.2, sig_u=203.0, T_v=200.0, lam=0.0):
    res = least_squares(
        lambda x: np.array([(pred_orowan_ch1(r, x[0], S, sig_u, T_v, lam) - r[10]) / r[11] for r in rows]),
        [12.0], bounds=([2.0], [35.0])
    )
    return float(res.x[0])


# Null mean baseline for Ch1
y_ch1 = np.array([r[10] for r in HARDENING_DATA])
rmse_ch1_mean_in = float(np.sqrt(np.mean((y_ch1 - np.mean(y_ch1))**2)))
groups_ch1 = sorted(set(r[1] for r in HARDENING_DATA))
e_ch1_mean_lo = []
for g in groups_ch1:
    m_tr = float(np.mean([r[10] for r in HARDENING_DATA if r[1] != g]))
    e_ch1_mean_lo.extend(m_tr - r[10] for r in HARDENING_DATA if r[1] == g)
rmse_ch1_mean_lo = float(np.sqrt(np.mean(np.array(e_ch1_mean_lo)**2)))

# Benchmark YO-2020
e_yo1 = np.array([pred_yo2020_ch1(r) - r[10] for r in HARDENING_DATA])
e_yo1_p = np.array([pred_yo2020_ch1(r) - r[10] for r in HARDENING_DATA if r[12]])
rmse_yo1 = float(np.sqrt(np.mean(e_yo1**2)))
rmse_yo1_p = float(np.sqrt(np.mean(e_yo1_p**2)))

# Literature-parameter (unfitted to hardening) Orowan models WITH f_burst = 1.0:
e_0p_rss = np.array([pred_orowan_ch1(r, kappa_orowan_0, 1.0, 0.0) - r[10] for r in HARDENING_DATA])
e_0p_rss_p = np.array([pred_orowan_ch1(r, kappa_orowan_0, 1.0, 0.0) - r[10] for r in HARDENING_DATA if r[12]])
rmse_0p_rss = float(np.sqrt(np.mean(e_0p_rss**2)))
rmse_0p_rss_p = float(np.sqrt(np.mean(e_0p_rss_p**2)))

e_0p_fm = np.array([pred_orowan_ch1(r, kappa_orowan_fm, 0.2, 203.0) - r[10] for r in HARDENING_DATA])
e_0p_fm_p = np.array([pred_orowan_ch1(r, kappa_orowan_fm, 0.2, 203.0) - r[10] for r in HARDENING_DATA if r[12]])
rmse_0p_fm = float(np.sqrt(np.mean(e_0p_fm**2)))
rmse_0p_fm_p = float(np.sqrt(np.mean(e_0p_fm_p**2)))

# 1-parameter fitted Orowan-FM and Orowan-RSS (f_burst = 1.0)
k_fm_full = fit_ch1_k(HARDENING_DATA, 0.2, 203.0)
k_rss_full = fit_ch1_k(HARDENING_DATA, 1.0, 0.0)
e_fm1 = np.array([pred_orowan_ch1(r, k_fm_full, 0.2, 203.0) - r[10] for r in HARDENING_DATA])
e_fm1_p = np.array([pred_orowan_ch1(r, k_fm_full, 0.2, 203.0) - r[10] for r in HARDENING_DATA if r[12]])
rmse_fm1 = float(np.sqrt(np.mean(e_fm1**2)))
rmse_fm1_p = float(np.sqrt(np.mean(e_fm1_p**2)))

# Strict LOSO-CV for 1p Orowan-FM
loso_fm1 = []
loso_fm1_by_g = {}
for g in groups_ch1:
    tr = [r for r in HARDENING_DATA if r[1] != g]
    te = [r for r in HARDENING_DATA if r[1] == g]
    kg = fit_ch1_k(tr, 0.2, 203.0)
    ge = np.array([pred_orowan_ch1(r, kg, 0.2, 203.0) - r[10] for r in te])
    loso_fm1.extend(ge)
    loso_fm1_by_g[g] = (float(np.sqrt(np.mean(ge**2))), kg)
rmse_fm1_loso = float(np.sqrt(np.mean(np.array(loso_fm1)**2)))

assert rmse_0p_rss < rmse_yo1 and rmse_0p_fm < rmse_yo1 and rmse_fm1_loso < rmse_yo1
print(f"  Null Mean-Hardening Baseline: In-sample = {rmse_ch1_mean_in:5.1f} MPa | LOSO = {rmse_ch1_mean_lo:5.1f} MPa")
print(f"  YO-2020 (SPI 2p threshold):   All RMSE = {rmse_yo1:5.1f} MPa | Paired = {rmse_yo1_p:5.1f} MPa")
print(f"  Lit-param Orowan-RSS (k={kappa_orowan_0:.2f}, fb=1.0): All = {rmse_0p_rss:5.1f} MPa ({100*(1-(rmse_0p_rss/rmse_yo1)**2):.1f}% MSE red. vs YO20) | Paired = {rmse_0p_rss_p:5.1f} MPa")
print(f"  Lit-param Orowan-FM  (k={kappa_orowan_fm:.2f}, fb=1.0): All = {rmse_0p_fm:5.1f} MPa ({100*(1-(rmse_0p_fm/rmse_yo1)**2):.1f}% MSE red. vs YO20) | Paired = {rmse_0p_fm_p:5.1f} MPa")
print(f"  1p Orowan-FM (k={k_fm_full:.2f}, fb=1.0): In-sample = {rmse_fm1:5.1f} MPa | Paired = {rmse_fm1_p:5.1f} MPa | Strict LOSO = {rmse_fm1_loso:5.1f} MPa ({100*(1-(rmse_fm1_loso/rmse_yo1)**2):.1f}% vs YO20, {100*(1-(rmse_fm1_loso/rmse_ch1_mean_lo)**2):.1f}% vs LOSO mean)")
for g in groups_ch1:
    yo_g = float(np.sqrt(np.mean([(pred_yo2020_ch1(r) - r[10])**2 for r in HARDENING_DATA if r[1] == g])))
    p0_g = float(np.sqrt(np.mean([(pred_orowan_ch1(r, kappa_orowan_fm, 0.2, 203.0) - r[10])**2 for r in HARDENING_DATA if r[1] == g])))
    lm, kg = loso_fm1_by_g[g]
    print(f"    Holdout {g:10s}: Lit-FM={p0_g:5.1f} | 1p-FM LOSO={lm:5.1f} (k={kg:.2f}) | YO-2020={yo_g:5.1f} MPa")

# Primary KIT 7596 ARBOR2 350 C sensitivity check:
hard_kit = [
    ("ARBOR2_330", "B10_11", "EUROFER97", 331.5, 350.0, 70.1, 141.3, 43.8, 2.0, 563.2, 34.2, 35.0, True, "KIT 7596 Tbl 10-5,10-6,10-14 (350 C)")
    if r[0] == "ARBOR2_330" else r for r in HARDENING_DATA
]
k_fm_kit = fit_ch1_k(hard_kit, 0.2, 203.0)
rmse_fm_kit = float(np.sqrt(np.mean([(pred_orowan_ch1(r, k_fm_kit, 0.2, 203.0) - r[10])**2 for r in hard_kit])))
print(f"  KIT 7596 ARBOR2 (350 C: 563.2, +34.2 MPa) sensitivity: k_FM = {k_fm_kit:.2f}, RMSE = {rmse_fm_kit:.1f} MPa")

# Measured TEM bubble-diameter sensitivity (Dethloff Fig 3.13 ARBOR1 weighted mean = 1.33 nm;
# HFIR/SINQ 1.60-1.80 nm; dual-beam/ISHI 2.10 nm):
d_ar1_wmean = (938*1.6 + 1589*1.1 + 598*1.5 + 794*1.3) / (938 + 1589 + 598 + 794)
assert abs(d_ar1_wmean - 1.32123) < 1e-4
print(f"\n  Measured TEM Bubble-Diameter Sensitivity (ARBOR1 Dethloff Fig 3.13 weighted mean = {d_ar1_wmean:.2f} nm):")
for d_nm, label in [(d_ar1_wmean, "ARBOR1 TEM weighted mean"), (1.60, "HFIR/SINQ loop-bubble"), (1.80, "OSTI R14 Tbl 4 E97 ISHI"), (2.10, "Dethloff Sec 3.5 dual-beam")]:
    k_rss_d = M_T * 0.19  * mu_0 * b_vec * math.sqrt(6e-6 / (math.pi * x_He)) / d_nm
    k_fm_d  = M_T * 0.224 * mu_0 * b_vec * math.sqrt(6e-6 / (math.pi * x_He)) / d_nm
    rm_rss = float(np.sqrt(np.mean([(pred_orowan_ch1(r, k_rss_d, 1.0, 0.0) - r[10])**2 for r in HARDENING_DATA])))
    rm_fm  = float(np.sqrt(np.mean([(pred_orowan_ch1(r, k_fm_d,  0.2, 203.0) - r[10])**2 for r in HARDENING_DATA])))
    print(f"    d_b = {d_nm:.2f} nm ({label:26s}): RSS(a=0.19) k={k_rss_d:5.2f} -> {rm_rss:5.1f} MPa | FM(a=0.224) k={k_fm_d:5.2f} -> {rm_fm:5.1f} MPa")

# Superposition-law audit (pure RSS lam=0 vs mixed LS/RSS lam=0.25, 0.50, 1.0)
print("\n  Superposition-Law Audit (s_rad = (1-lam)*sqrt(sN^2+sHe^2) + lam*(sN+sHe)):")
for lam_t in (0.0, 0.25, 0.50, 1.0):
    kl = fit_ch1_k(HARDENING_DATA, 0.2, 203.0, 200.0, lam_t)
    lo_e = []
    for g in groups_ch1:
        kg = fit_ch1_k([r for r in HARDENING_DATA if r[1] != g], 0.2, 203.0, 200.0, lam_t)
        lo_e.extend(pred_orowan_ch1(r, kg, 0.2, 203.0, 200.0, lam_t) - r[10] for r in HARDENING_DATA if r[1] == g)
    rm_lo = float(np.sqrt(np.mean(np.array(lo_e)**2)))
    p300 = pred_orowan_ch1([r for r in HARDENING_DATA if r[0] == 'ORNL23_300'][0], kl, 0.2, 203.0, 200.0, lam_t)
    pRT  = pred_orowan_ch1([r for r in HARDENING_DATA if r[0] == 'ORNL23_RT'][0],  kl, 0.2, 203.0, 200.0, lam_t)
    pa1  = pred_orowan_ch1([r for r in HARDENING_DATA if r[0] == 'ARBOR1_330'][0], kl, 0.2, 203.0, 200.0, lam_t)
    pa2  = pred_orowan_ch1([r for r in HARDENING_DATA if r[0] == 'ARBOR2_330'][0], kl, 0.2, 203.0, 200.0, lam_t)
    print(f"    lam={lam_t:.2f} (k={kl:5.2f}): LOSO={rm_lo:5.1f} MPa | ORNL 300C/RT={p300:5.1f}/{pRT:5.1f} (inv={p300>pRT}) | ARBOR1/2={pa1:4.1f}/{pa2:4.1f} MPa")

d_300_fm = pred_orowan_ch1([r for r in HARDENING_DATA if r[0] == 'ORNL23_300'][0], k_fm_full, 0.2, 203.0)
d_RT_fm  = pred_orowan_ch1([r for r in HARDENING_DATA if r[0] == 'ORNL23_RT'][0],  k_fm_full, 0.2, 203.0)
assert d_300_fm > d_RT_fm
print(f"  [PASS] ORNL FY22 Test-T Inversion (lam=0): +{d_300_fm:.1f} MPa (300C) > +{d_RT_fm:.1f} MPa (RT) [Obs: +160 > +101 MPa]")


# ============================================================================
# 7. CHECK 4: RECONSTRUCTION OF ACTUAL YAMAMOTO-ODETTE 2024 K_Jc(T) MODEL
#             (OSTI 2483644 REPORT 26: sigma_y(T), sigma*(T), sigma_IG(He))
# ============================================================================
print("\n" + "=" * 78)
print("CHECK 4: PUBLISHED YAMAMOTO-ODETTE 2024 K_Jc(T) MODEL (OSTI 2483644 R26)")
print("=" * 78)

def yo2024_KJc(p, T_C, dsy_RT, He, use_IG=True):
    """
    Published Yamamoto, Hribernik & Odette (2024, OSTI 2483644 Report 26)
    micromechanical K_Jc(T) model for F82H:
      - Static yield stress sig_y(T) with baseline sig_y(25 C) = 538 MPa, thermal
        Peierls component sig_t0*exp(-T_K/T_t), and modulus-scaled athermal slope.
      - Rising cleavage fracture stress sig*(T; dsy_RT) with low-T floor 2000 MPa
        and dislocation-confinement shift T_knee = -70 C + k_dsy * dsy_RT (Figs. 6a & 10a).
      - Intergranular fracture stress sig_IG(He) = 3000 - 0.9 * He (Report 26 Eq. 2).
      - Effective local fracture stress sig_eff = min(sig*(T), sig_IG(He)).
      - Plane-strain SSY critical-area relation K_Jc = 30 + sig_y*exp(c0 + c1*rho + c2*rho^2).
    """
    beta_E, sig_t0, T_t, k_dsy, m_star, c0, c1, c2 = p
    T_K = T_C + 273.15
    sig_a0 = 538.0 - sig_t0 * math.exp(-298.15 / T_t)
    fE = max(0.08, 1.0 - beta_E * (T_C - 25.0))
    sig_y = (sig_a0 + dsy_RT) * fE + sig_t0 * math.exp(-T_K / T_t)
    sig_star = max(2000.0, 2000.0 + m_star * (T_C - (-70.0 + k_dsy * dsy_RT)))
    sig_eff = min(sig_star, 3000.0 - 0.9 * He) if use_IG else sig_star
    rho = sig_eff / max(sig_y, 1.0)
    expo = min(20.0, c0 + c1 * rho + c2 * rho * rho)
    return 30.0 + sig_y * math.exp(expo)


def yo2024_find_T0(p, dsy_RT, He, use_IG=True):
    """Solve K_Jc(T) = 100 MPa*sqrt(m) for Master Curve reference temperature T_0 [C]."""
    def f(T):
        return yo2024_KJc(p, T, dsy_RT, He, use_IG) - 100.0
    Ts = np.linspace(-220.0, 1800.0, 203)
    vals = [f(t) for t in Ts]
    for i in range(len(Ts) - 1):
        if vals[i] <= 0.0 <= vals[i + 1]:
            return brentq(f, Ts[i], Ts[i + 1])
    return -220.0 if vals[0] > 0 else 1800.0


# Calibrate strictly to published OSTI 2483644 Report 26 curves (Unirr F82H, Figs. 9a-c, 10a, 11a-b):
inv300 = 1.0 / shear_modulus_ratio(300.0)
r26_cal_pts = [
    ("Unirr_F82H",      0.0,          0.0, False, -103.0,  2.0),
    ("Fig11a_4dpa",   264.8*inv300,  40.0, False,  117.0, 15.0),
    ("Fig11a_16dpa",  393.6*inv300, 160.0, False,  297.0, 15.0),
    ("Fig11a_36dpa_c",430.0*inv300, 360.0, False,  347.0, 15.0),
    ("Fig11a_36dpa_i",430.0*inv300, 360.0, True,   402.0, 15.0),
    ("Fig11b_64dpa_c",462.6*inv300, 640.0, False,  412.0, 15.0),
    ("Fig11b_64dpa_i",462.6*inv300, 640.0, True,   707.0, 20.0),
    ("Fig9a_532_c",   388.0,        532.0, False,  245.0, 12.0),
    ("Fig9a_532_i",   388.0,        532.0, True,   385.0, 12.0),
    ("Fig9b_1176_c",  575.0,       1176.0, False,  475.0, 15.0),
    ("Fig9b_1176_i",  575.0,       1176.0, True,  1050.0, 20.0),
    ("Fig9c_1560_c",  369.0,       1560.0, False,  230.0, 12.0),
    ("Fig9c_1560_i",  369.0,       1560.0, True,  1075.0, 20.0),
]

def _res_r26(x):
    errs = [(yo2024_find_T0(x, dsy, He, uig) - T0_obs) / w for _, dsy, He, uig, T0_obs, w in r26_cal_pts]
    errs.append((yo2024_KJc(x, -63.0, 0.0, 0.0, False) - 179.7) / 8.0)
    errs.append((yo2024_KJc(x, -163.0, 0.0, 0.0, False) - 52.4) / 6.0)
    _, _, _, k_dsy, m_star, _, _, _ = x
    tk388 = -70.0 + k_dsy * 388.0
    errs.append((tk388 - 15.0) / 12.0)
    errs.append((2000.0 + m_star * (200.0 - tk388) - 2521.0) / 20.0)
    errs.append((2000.0 + m_star * (355.0 - tk388) - 3000.0) / 20.0)
    return np.array(errs)

yo24_params = least_squares(
    _res_r26,
    [0.00046, 1200.0, 45.0, 0.22, 2.90, -18.0, 7.0, -0.6],
    bounds=([0.00025, 200.0, 20.0, 0.10, 2.0, -35.0, -5.0, -3.0],
            [0.00065, 4000.0, 150.0, 0.35, 4.0,   5.0, 15.0,  3.0])
).x
r26_cal_rmse = float(np.sqrt(np.mean([(yo2024_find_T0(yo24_params, dsy, He, uig) - T0_obs)**2
                                      for _, dsy, He, uig, T0_obs, _ in r26_cal_pts])))
T0_yo24_unirr = yo2024_find_T0(yo24_params, 0.0, 0.0, False)
K_mc_m163 = yo2024_KJc(yo24_params, -163.0, 0.0, 0.0, False)
K_mc_m103 = yo2024_KJc(yo24_params, -103.0, 0.0, 0.0, False)
K_mc_m63  = yo2024_KJc(yo24_params,  -63.0, 0.0, 0.0, False)
assert abs(T0_yo24_unirr - (-103.0)) < 1.0 and r26_cal_rmse < 40.0
print(f"  Calibrated to OSTI 2483644 R26 Figs. 6a, 9a-c, 10a, 11a-b (13 curves, -103 to +1075 C):")
print(f"    Reproduction RMSE = {r26_cal_rmse:.1f} C | T_0(unirr) = {T0_yo24_unirr:.1f} C (target -103.0 C)")
print(f"    Unirr ASTM E1921 MC shape: K(-163)={K_mc_m163:.1f} (52.4), K(-103)={K_mc_m103:.1f} (100.0), K(-63)={K_mc_m63:.1f} (179.7) MPa*sqrt(m)")
print(f"    sigma*(T; 388 MPa): knee = {-70.0 + yo24_params[3]*388.0:.1f} C, slope = {yo24_params[4]:.2f} MPa/C")

# Reproduce Report 26 Fig. 12 & Fig. 14 (F82H, He/dpa = 10, dpa at dT_0 = 300 C):
def yo24_f82h_dsy_RT(dpa, Ti):
    if Ti == 300.0:
        ni_Ti = 424.1 * math.sqrt(1.0 - math.exp(-dpa / 8.1)) + (8.5 * (math.sqrt(dpa) - math.sqrt(25.1)) if dpa > 25.1 else 0.0)
    elif Ti == 350.0:
        ni_Ti = 180.0 * math.sqrt(1.0 - math.exp(-dpa / 6.0))
    elif Ti == 400.0:
        ni_Ti = -2.5 * math.sqrt(dpa)
    else:
        ni_Ti = -5.8 * math.sqrt(dpa)
    sHe = 28.4 * max(0.0, math.sqrt(10.0 * dpa) - 20.8)
    if ni_Ti >= 0.0:
        sN = invert_fm_sN(ni_Ti, 0.0, 0.2, 203.0)
        dsy_Ti = fm_superpos(sN, sHe, 0.2, 203.0)
    else:
        dsy_Ti = ni_Ti + fm_superpos(0.0, sHe, 0.2, 203.0)
    return dsy_Ti / shear_modulus_ratio(Ti)

yo24_r26_fig12 = {}
yo24_r26_fig14 = {}
print("  Reproduction of Report 26 Fig. 12 & Fig. 14 (F82H, 10 appm He/dpa):")
for Ti, fig14_pub in ((300.0, 7.0), (350.0, 69.0), (400.0, 99.0), (450.0, 107.0)):
    for dpa in (20.0, 40.0, 60.0, 80.0, 100.0):
        yo24_r26_fig12[(Ti, dpa)] = yo2024_find_T0(yo24_params, yo24_f82h_dsy_RT(dpa, Ti), 10.0 * dpa, True) - T0_yo24_unirr
    dpa_300 = brentq(lambda d: yo2024_find_T0(yo24_params, yo24_f82h_dsy_RT(d, Ti), 10.0 * d, True) - T0_yo24_unirr - 300.0, 0.5, 200.0)
    yo24_r26_fig14[Ti] = dpa_300
    print(f"    T_irr={Ti:3.0f} C: dT0(20..100dpa)={[round(yo24_r26_fig12[(Ti, d)]) for d in (20,40,60,80,100)]} C | dpa@300C = {dpa_300:5.1f} (R26 Fig 14: ~{fig14_pub:.0f})")
assert yo24_r26_fig14[300.0] < 10.0 < 60.0 < yo24_r26_fig14[350.0] < 85.0 < yo24_r26_fig14[400.0] < yo24_r26_fig14[450.0]


# ============================================================================
# 8. CHECK 5: CHANNEL 2 EMBRITTLEMENT BENCHMARK, ZERO-LEAKAGE LOSO-CV,
#             f_B SENSITIVITY, ARBOR AUDIT, AND LEAK-FREE IG CHECKS
# ============================================================================
print("\n" + "=" * 78)
print("CHECK 5: CHANNEL 2 HEAD-TO-HEAD BENCHMARK, ZERO-LEAKAGE LOSO & LEAK-FREE IG")
print("=" * 78)

# Null mean-shift baselines (Reviewer Point 2)
y_ch2 = np.array([r[12] for r in EMBRITTLEMENT_DATA])
rmse_ch2_mean_in = float(np.sqrt(np.mean((y_ch2 - np.mean(y_ch2))**2)))
e_ch2_mean_lo = []
for g in ('Ni58_60', 'B10_th', 'B10_fast', 'SINQ'):
    m_tr = float(np.mean([r[12] for r in EMBRITTLEMENT_DATA if r[1] != g]))
    e_ch2_mean_lo.extend(m_tr - r[12] for r in EMBRITTLEMENT_DATA if r[1] == g)
rmse_ch2_mean_lo = float(np.sqrt(np.mean(np.array(e_ch2_mean_lo)**2)))
assert abs(rmse_ch2_mean_in - 64.4) < 0.1 and abs(rmse_ch2_mean_lo - 71.6) < 0.1

# Actual published YO-2024 K_Jc(T) predictions on N=11
def pred_real_yo2024_ch2(row):
    id_, grp, st, alloy, met, Ti, dpa, dpag, cHe, cRef, sNref, _, _, _, _ = row
    s1 = 28.4 * max(0.0, math.sqrt(cHe) - 20.8)
    s0 = 28.4 * max(0.0, math.sqrt(cRef) - 20.8)
    sN = invert_fm_sN(sNref, s0, 0.2, 203.0)
    dsy_hi = fm_superpos(sN, s1, 0.2, 203.0)
    T0_hi = yo2024_find_T0(yo24_params, dsy_hi, cHe, True)
    T0_lo = yo2024_find_T0(yo24_params, sNref, cRef, True)
    return (T0_hi - T0_lo) * (C_M[met] / C_M['MC'])

# Legacy linear stand-in (only reported for audit comparison to previous submission, withdrawn)
def pred_legacy_standin_ch2(row, sig_f_star=2350.0):
    id_, grp, st, alloy, met, Ti, dpa, dpag, cHe, cRef, sNref, _, _, _, _ = row
    s1 = 28.4 * max(0.0, math.sqrt(cHe) - 20.8)
    s0 = 28.4 * max(0.0, math.sqrt(cRef) - 20.8)
    sN = invert_fm_sN(sNref, s0, 0.2, 203.0)
    dsy = fm_superpos(sN, s1, 0.2, 203.0) - sNref
    df1 = max(0.0, sig_f_star - (3000.0 - 0.9 * cHe))
    df0 = max(0.0, sig_f_star - (3000.0 - 0.9 * cRef))
    return C_M[met] * dsy + (C_M[met] / KAPPA_M[met]) * (df1 - df0)

# Our unified Ch2 model (f_burst = 1.0, primary f_B_GB = 0.0)
def pred_unified_ch2(row, k_He, gamma_IG, c_crit, S=0.2, sig_u=203.0,
                     f_B_GB=0.0, eta_s=15.0, D_s=6.0, T_v=200.0):
    id_, grp, st, alloy, met, Ti, dpa, dpag, cHe, cRef, sNref, _, _, _, _ = row
    f_mob = 1.0 / (1.0 + math.exp(-(Ti - T_v) / 25.0))
    s1 = k_He * f_mob * math.sqrt(max(0.0, cHe))
    s0 = k_He * f_mob * math.sqrt(max(0.0, cRef))
    sN = invert_fm_sN(sNref, s0, S, sig_u)
    dsy = fm_superpos(sN, s1, S, sig_u) - sNref
    dT_h = C_M[met] * dsy
    ceq1 = c_eq_GB(cHe, st, Ti, dpa, dpag, f_B_GB, eta_s, D_s, T_v)
    ceq0 = c_eq_GB(cRef, st, Ti, dpa, dpag, f_B_GB, eta_s, D_s, T_v)
    dT_nhe = (C_M[met] / KAPPA_M[met]) * gamma_IG * (max(0.0, ceq1 - c_crit) - max(0.0, ceq0 - c_crit))
    return dT_h + dT_nhe

# External Henry 2008 elastic IG fracture-stress anchor (1 external SINQ datum!)
ceq_henry = c_eq_GB(1710.0, 'SINQ', 346.0, 19.3, 30.0, f_B_GB=0.0)
gamma_henry = (3000.0 - 1115.0) / ceq_henry
c_crit_odette = (3000.0 - 2350.0) / gamma_henry

# Evaluate real YO-2024 K_Jc(T) & legacy stand-in
e_real_yo24 = np.array([pred_real_yo2024_ch2(r) - r[12] for r in EMBRITTLEMENT_DATA])
rmse_real_yo24 = float(np.sqrt(np.mean(e_real_yo24**2)))
e_real_yo24_nosp = np.array([pred_real_yo2024_ch2(r) - r[12] for r in EMBRITTLEMENT_DATA if r[4] != 'SP'])
rmse_real_yo24_nosp = float(np.sqrt(np.mean(e_real_yo24_nosp**2)))
rmse_legacy_2350 = float(np.sqrt(np.mean([(pred_legacy_standin_ch2(r, 2350.0) - r[12])**2 for r in EMBRITTLEMENT_DATA])))

# Literature-anchored (zero DBTT fitting, 1 Henry point + Odette 2350 MPa)
rmse_lit_0pfm = float(np.sqrt(np.mean([(pred_unified_ch2(r, kappa_orowan_fm, gamma_henry, c_crit_odette, 0.2, 203.0, 0.0) - r[12])**2 for r in EMBRITTLEMENT_DATA])))
rmse_lit_1pfm = float(np.sqrt(np.mean([(pred_unified_ch2(r, k_fm_full, gamma_henry, c_crit_odette, 0.2, 203.0, 0.0) - r[12])**2 for r in EMBRITTLEMENT_DATA])))

# Full in-sample fit (1p-FM Ch1 + Henry gamma_IG + 1p c_crit on Ch2)
res_cc_full = least_squares(
    lambda x: np.array([(pred_unified_ch2(r, k_fm_full, gamma_henry, x[0], 0.2, 203.0, 0.0) - r[12]) / r[13] for r in EMBRITTLEMENT_DATA]),
    [700.0], bounds=([250.0], [1300.0])
)
c_crit_full = float(res_cc_full.x[0])
rmse_uni_insample = float(np.sqrt(np.mean([(pred_unified_ch2(r, k_fm_full, gamma_henry, c_crit_full, 0.2, 203.0, 0.0) - r[12])**2 for r in EMBRITTLEMENT_DATA])))

# A) Literature-gamma_IG Joint LOSO-CV (explicitly disclosing YO-2024's 0.90 cites Henry 2006/2008!)
surr_map_ch1 = {'Ni58_60': 'Ni58_60', 'B10_th': 'B10_11', 'B10_fast': 'B10_11', 'SINQ': 'SINQ'}
litgam_loso_errs = []
litgam_loso_by_g = {}
for ch2_g in ('Ni58_60', 'B10_th', 'B10_fast', 'SINQ'):
    tr1 = [r for r in HARDENING_DATA if r[1] != surr_map_ch1[ch2_g]]
    kg = fit_ch1_k(tr1, 0.2, 203.0)
    tr2 = [r for r in EMBRITTLEMENT_DATA if r[1] != ch2_g]
    te2 = [r for r in EMBRITTLEMENT_DATA if r[1] == ch2_g]
    gam_g = 0.900 if ch2_g == 'SINQ' else gamma_henry
    ccg = float(least_squares(
        lambda x: np.array([(pred_unified_ch2(r, kg, gam_g, x[0], 0.2, 203.0, 0.0) - r[12]) / r[13] for r in tr2]),
        [700.0], bounds=([250.0], [1300.0])
    ).x[0])
    ge = np.array([pred_unified_ch2(r, kg, gam_g, ccg, 0.2, 203.0, 0.0) - r[12] for r in te2])
    litgam_loso_errs.extend(ge)
    litgam_loso_by_g[ch2_g] = (float(np.sqrt(np.mean(ge**2))), kg, gam_g, ccg)
rmse_litgam_loso = float(np.sqrt(np.mean(np.array(litgam_loso_errs)**2)))

# B) TRUE ZERO-LEAKAGE End-to-End Joint LOSO-CV:
#    Hold out each surrogate family from BOTH Ch1 AND Ch2, and fit BOTH (gamma_IG, c_crit)
#    strictly on non-holdout Ch2 rows (ZERO Henry 2008 / ZERO YO-2024 gamma_IG leakage!)
zl_loso_errs = []
zl_loso_by_g = {}
for ch2_g in ('Ni58_60', 'B10_th', 'B10_fast', 'SINQ'):
    tr1 = [r for r in HARDENING_DATA if r[1] != surr_map_ch1[ch2_g]]
    kg = fit_ch1_k(tr1, 0.2, 203.0)
    tr2 = [r for r in EMBRITTLEMENT_DATA if r[1] != ch2_g]
    te2 = [r for r in EMBRITTLEMENT_DATA if r[1] == ch2_g]
    r2 = least_squares(
        lambda x: np.array([(pred_unified_ch2(r, kg, x[0], x[1], 0.2, 203.0, 0.0) - r[12]) / r[13] for r in tr2]),
        [0.95, 700.0], bounds=([0.30, 200.0], [2.50, 1400.0])
    )
    gam_g, ccg = float(r2.x[0]), float(r2.x[1])
    ge = np.array([pred_unified_ch2(r, kg, gam_g, ccg, 0.2, 203.0, 0.0) - r[12] for r in te2])
    zl_loso_errs.extend(ge)
    yo_g = float(np.sqrt(np.mean([(pred_real_yo2024_ch2(r) - r[12])**2 for r in te2])))
    zl_loso_by_g[ch2_g] = (float(np.sqrt(np.mean(ge**2))), yo_g, kg, gam_g, ccg)
rmse_zl_loso = float(np.sqrt(np.mean(np.array(zl_loso_errs)**2)))
_, _, _, gam_nosinq, cc_nosinq = zl_loso_by_g['SINQ']

assert rmse_zl_loso < rmse_ch2_mean_in < rmse_ch2_mean_lo < rmse_real_yo24
print(f"  Null Mean-Shift Baselines (N=11):           In-sample = {rmse_ch2_mean_in:.1f} C | LOSO = {rmse_ch2_mean_lo:.1f} C")
print(f"  Actual Published YO-2024 K_Jc(T) (R26):     All (N=11) = {rmse_real_yo24:.1f} C | MC+CVN only (N=8) = {rmse_real_yo24_nosp:.1f} C")
print(f"  [Withdrawn] Legacy Linear Stand-In (2350):  All (N=11) = {rmse_legacy_2350:.1f} C (worse than mean; replaced by real K_Jc(T))")
print(f"  Literature-Anchored Ch2 (Henry + Odette, zero DBTT fit): Lit-FM Ch1 = {rmse_lit_0pfm:.1f} C | 1p-FM Ch1 = {rmse_lit_1pfm:.1f} C")
print(f"  Unified In-Sample (1p-FM + Henry gam + 1p c_crit={c_crit_full:.0f}): RMSE = {rmse_uni_insample:.1f} C")
print(f"  Lit-gamma Joint LOSO-CV (uses YO24 0.90 on SINQ fold):  RMSE = {rmse_litgam_loso:.1f} C ({100*(1-(rmse_litgam_loso/rmse_ch2_mean_lo)**2):.1f}% MSE red. vs LOSO mean)")
print(f"  TRUE ZERO-LEAKAGE Joint LOSO-CV (fits k, gam, c_crit):  RMSE = {rmse_zl_loso:.1f} C ({100*(1-(rmse_zl_loso/rmse_ch2_mean_lo)**2):.1f}% MSE red. vs LOSO mean; {100*(1-(rmse_zl_loso/rmse_ch2_mean_in)**2):.1f}% vs in-sample mean)")
for g in ('Ni58_60', 'B10_th', 'B10_fast', 'SINQ'):
    zl_r, yo_r, kg, gg, ccg = zl_loso_by_g[g]
    lg_r = litgam_loso_by_g[g][0]
    win_str = "OUR MODEL WINS" if zl_r < yo_r else "REAL YO-2024 WINS"
    print(f"    Holdout {g:8s}: Zero-Leak LOSO={zl_r:5.1f} C (Lit-gam={lg_r:5.1f}) vs Real YO-2024={yo_r:5.1f} C [{win_str}] (k={kg:.2f}, gam={gg:.3f}, cc={ccg:.0f})")

# Explicit Fast-Boron ARBOR Discrepancy Printout (Reviewer Point 3)
p_ar1_uni = pred_unified_ch2([r for r in EMBRITTLEMENT_DATA if r[0] == 'ARBOR1_330'][0], k_fm_full, gamma_henry, c_crit_full)
p_ar2_uni = pred_unified_ch2([r for r in EMBRITTLEMENT_DATA if r[0] == 'ARBOR2_330'][0], k_fm_full, gamma_henry, c_crit_full)
p_ar1_yo  = pred_real_yo2024_ch2([r for r in EMBRITTLEMENT_DATA if r[0] == 'ARBOR1_330'][0])
p_ar2_yo  = pred_real_yo2024_ch2([r for r in EMBRITTLEMENT_DATA if r[0] == 'ARBOR2_330'][0])
print(f"\n  Fast-Boron ARBOR Discrepancy Audit (Reviewer Point 3):")
print(f"    ARBOR1 (obs +26.0 C): Our model = {p_ar1_uni:+.1f} C | Real YO-2024 K_Jc(T) = {0.0 if abs(p_ar1_yo) < 1e-9 else p_ar1_yo:+.1f} C")
print(f"    ARBOR2 (obs +48.0 C): Our model = {p_ar2_uni:+.1f} C | Real YO-2024 K_Jc(T) = {0.0 if abs(p_ar2_yo) < 1e-9 else p_ar2_yo:+.1f} C")

# Sensitivity to N=12 adding Yao_Opt_165 (8.5 dpa, 670 appm, 165 C, obs SP dDBTT_He = 85 - 81 = +4 C)
emb_12 = EMBRITTLEMENT_DATA + [("Yao_Opt_165", "SINQ", "SINQ", "OptiferIX", "SP", 165.0, 8.5, 30.0, 670.0, 0.0, 420.0, None, +4.0, 20.0, "Yao & Dai 2021 Tbl 2")]
rmse_12_uni = float(np.sqrt(np.mean([(pred_unified_ch2(r, k_fm_full, gamma_henry, c_crit_full) - r[12])**2 for r in emb_12])))
rmse_12_yo  = float(np.sqrt(np.mean([(pred_real_yo2024_ch2(r) - r[12])**2 for r in emb_12])))
print(f"  N=12 Sensitivity (+Yao_Opt_165, +4 C): Unified in-sample = {rmse_12_uni:.1f} C | Real YO-2024 = {rmse_12_yo:.1f} C")

# Explicit f_B^GB Sensitivity under corrected S_v^GB = 3/d_PAG (6*R_alpha = 14.4 um)
print("\n  Boron Partitioning Fraction f_B^GB Sensitivity (Corrected 6*R_alpha = 14.4 um):")
for fB_t in (0.0, 0.25, 0.50, 1.0):
    cc_fb = float(least_squares(
        lambda x: np.array([(pred_unified_ch2(r, k_fm_full, gamma_henry, x[0], 0.2, 203.0, fB_t) - r[12]) / r[13] for r in EMBRITTLEMENT_DATA]),
        [700.0], bounds=([200.0], [1600.0])
    ).x[0])
    rm_in_fb = float(np.sqrt(np.mean([(pred_unified_ch2(r, k_fm_full, gamma_henry, cc_fb, 0.2, 203.0, fB_t) - r[12])**2 for r in EMBRITTLEMENT_DATA])))
    zl_fb = []
    for ch2_g in ('Ni58_60', 'B10_th', 'B10_fast', 'SINQ'):
        kg = fit_ch1_k([r for r in HARDENING_DATA if r[1] != surr_map_ch1[ch2_g]], 0.2, 203.0)
        tr2 = [r for r in EMBRITTLEMENT_DATA if r[1] != ch2_g]
        te2 = [r for r in EMBRITTLEMENT_DATA if r[1] == ch2_g]
        r2 = least_squares(lambda x: np.array([(pred_unified_ch2(r, kg, x[0], x[1], 0.2, 203.0, fB_t) - r[12]) / r[13] for r in tr2]),
                           [0.95, 700.0], bounds=([0.30, 200.0], [2.50, 1600.0]))
        zl_fb.extend(pred_unified_ch2(r, kg, float(r2.x[0]), float(r2.x[1]), 0.2, 203.0, fB_t) - r[12] for r in te2)
    rm_zl_fb = float(np.sqrt(np.mean(np.array(zl_fb)**2)))
    sp250 = pred_unified_ch2([r for r in EMBRITTLEMENT_DATA if r[0] == 'SPICE_250'][0], k_fm_full, gamma_henry, cc_fb, 0.2, 203.0, fB_t)
    ar2   = pred_unified_ch2([r for r in EMBRITTLEMENT_DATA if r[0] == 'ARBOR2_330'][0], k_fm_full, gamma_henry, cc_fb, 0.2, 203.0, fB_t)
    print(f"    f_B={fB_t:.2f}: c_crit={cc_fb:5.0f} | In-RMSE={rm_in_fb:5.1f} C | Zero-Leak LOSO={rm_zl_fb:5.1f} C | SPICE_250={sp250:5.1f} C | ARBOR2={ar2:4.1f} C")

# Leak-Free Intergranular (IG) Classification Benchmarks (Reviewer Point 1)
# SET A: Strictly Independent External Brittle-IG vs Cleavage-Only Benchmarks
#        (NEVER used in Ch2 DBTT fitting OR gamma_IG calibration!)
ig_set_a = [
    ("Knitel 2018 E97 SINQ (540, 250C)",    540.0, 'SINQ',   250.0, 11.0, 16.0, False, "cleavage only, NO IG (external)"),
    ("Fission E97 78 dpa (23, 325C)",        23.0, 'fusion', 325.0, 78.0, 16.0, False, "Yao 2021 ref [21], NO IG (external)"),
    ("Jia & Dai 2006 F82H SINQ (1176,250C)",1176.0,'SINQ',   250.0, 14.7, 45.0, True,  "OSTI R26 Fig 9b, IG fracture (external)"),
    ("Jia & Dai 2006 F82H SINQ (1560,400C)",1560.0,'SINQ',   400.0, 19.5, 45.0, True,  "OSTI R26 Fig 9c, IG fracture (external)"),
]
print("\n  IG Validation Set A — 4 Genuinely Independent External Fractographic Benchmarks:")
for name, cHe, st, Ti, dp, dg, obs_ig, note in ig_set_a:
    ceq = c_eq_GB(cHe, st, Ti, dp, dg, f_B_GB=0.0)
    p_full = (ceq > c_crit_full)
    p_zl   = (ceq > cc_nosinq)
    assert p_full == obs_ig and p_zl == obs_ig
    print(f"    [PASS] {name:38s}: c_eqGB={ceq:6.0f} | full(cc={c_crit_full:.0f})={str(p_full):5s} | no-SINQ(cc={cc_nosinq:.0f})={str(p_zl):5s} ({note})")

# Qualitative external fracture-stress degradation check (Wakai 2004 — NOT brittle elastic IG!)
ceq_wakai_f0 = c_eq_GB(331.0, 'B10_thermal', 250.0, 2.3, 55.0, f_B_GB=0.0)
ceq_wakai_f5 = c_eq_GB(331.0, 'B10_thermal', 250.0, 2.3, 55.0, f_B_GB=0.5)
print(f"    [NOTE] Wakai 2004 F82H+10B JMTR (331, 250C, d_PAG=55um): c_eqGB={ceq_wakai_f0:.0f} (fB=0) / {ceq_wakai_f5:.0f} (fB=0.5) > c_crit;")
print("           ductile necking (RA 79%->70%) with true fracture-stress drop 2150->1200 MPa (not elastic brittle IG).")

# SET B: Previously Overlapping Points Evaluated STRICTLY OUT-OF-SAMPLE (SINQ Holdout Fold ONLY!)
ig_set_b = [
    ("Yao 2021 E97 SINQ (670, 165C)",   670.0, 'SINQ', 165.0,  8.5, 16.0, False, "held out from SINQ fold"),
    ("Yao 2021 E97 SINQ (1370, 305C)", 1370.0, 'SINQ', 305.0, 15.8, 16.0, True,  "held out from SINQ fold"),
    ("Henry 2008 EM10 SINQ (1710,346C)",1710.0,'SINQ', 346.0, 19.3, 30.0, True,  "held out from SINQ fold & gamma_IG"),
]
print(f"\n  IG Validation Set B — 3 Previously Overlapping SINQ Points Evaluated Strictly Held-Out")
print(f"  (Zero-SINQ-leakage parameters fitted ONLY on Ni58+B10: gamma_IG={gam_nosinq:.3f} MPa/appm, c_crit={cc_nosinq:.0f} appm):")
for name, cHe, st, Ti, dp, dg, obs_ig, note in ig_set_b:
    ceq = c_eq_GB(cHe, st, Ti, dp, dg, f_B_GB=0.0)
    sig_oos = 3000.0 - gam_nosinq * ceq
    pred_oos = (ceq > cc_nosinq)
    assert pred_oos == obs_ig
    print(f"    [PASS] {name:35s}: c_eqGB={ceq:6.0f} | OOS sig_IG={sig_oos:5.0f} MPa -> IG={str(pred_oos):5s} ({note})")
henry_oos_sig = 3000.0 - gam_nosinq * ceq_henry
print(f"    Henry 1710 appm strictly out-of-sample fracture stress: pred = {henry_oos_sig:.0f} MPa vs obs = 1115 MPa (brittle IG confirmed).")


# ============================================================================
# 9. CHECK 6: MODEL-CONDITIONAL 14 MeV FUSION BOUNDS & COMPARISON VS OSTI R26
# ============================================================================
print("\n" + "=" * 78)
print("CHECK 6: MODEL-CONDITIONAL 14 MeV FUSION BOUNDS & OSTI 2483644 COMPARISON")
print("=" * 78)
# Clean joint hierarchical bootstrap (B=300, N_MC=2400; inert f_B dummy removed; f_B_GB=0.0)
rng = np.random.default_rng(20261115)
N_BOOT = 300
N_MC = 2400

ch1_by_g = {g: [r for r in HARDENING_DATA if r[1] == g] for g in groups_ch1}
ch2_by_g = {g: [r for r in EMBRITTLEMENT_DATA if r[1] == g] for g in ('Ni58_60', 'B10_th', 'B10_fast', 'SINQ')}

b_S   = rng.uniform(0.10, 0.35, size=N_BOOT)
b_su  = rng.uniform(170.0, 240.0, size=N_BOOT)
b_Tv  = rng.uniform(180.0, 220.0, size=N_BOOT)
b_eta = rng.uniform(8.0, 25.0, size=N_BOOT)
b_Ds  = rng.uniform(4.5, 8.1, size=N_BOOT)
b_gam = rng.uniform(0.85, 1.10, size=N_BOOT)
k_boots = np.empty(N_BOOT)
cc_boots = np.empty(N_BOOT)

for b in range(N_BOOT):
    b1 = []
    for g, lst in ch1_by_g.items():
        idx = rng.integers(0, len(lst), size=len(lst))
        b1.extend(lst[i] for i in idx)
    b2 = []
    for g, lst in ch2_by_g.items():
        idx = rng.integers(0, len(lst), size=len(lst))
        b2.extend(lst[i] for i in idx)
    kb = fit_ch1_k(b1, b_S[b], b_su[b], b_Tv[b])
    rb = least_squares(
        lambda x: np.array([
            (pred_unified_ch2(r, kb, b_gam[b], x[0], b_S[b], b_su[b], 0.0, b_eta[b], b_Ds[b], b_Tv[b]) - r[12]) / r[13]
            for r in b2
        ]),
        [700.0], bounds=([350.0], [1200.0])
    )
    k_boots[b] = kb
    cc_boots[b] = float(rb.x[0])

print(f"  Joint Hierarchical Bootstrap (B={N_BOOT}, f_B=0, f_burst=1):")
print(f"    k_He(FM) = {np.median(k_boots):.2f} [{np.percentile(k_boots,5):.2f}, {np.percentile(k_boots,95):.2f}] MPa/sqrt(appm)")
print(f"    c_crit   = {np.median(cc_boots):.0f} [{np.percentile(cc_boots,5):.0f}, {np.percentile(cc_boots,95):.0f}] appm eq.GB")

b_idx     = rng.integers(0, N_BOOT, size=N_MC)
mc_k      = k_boots[b_idx]
mc_cc     = cc_boots[b_idx]
mc_S      = b_S[b_idx]
mc_su     = b_su[b_idx]
mc_Tv     = b_Tv[b_idx]
mc_eta    = b_eta[b_idx]
mc_Ds     = b_Ds[b_idx]
mc_gam    = b_gam[b_idx]
mc_Ccvn   = rng.uniform(0.42, 0.56, size=N_MC)
mc_Cmc    = rng.uniform(0.63, 0.77, size=N_MC)
mc_kcvn   = rng.uniform(2.1, 2.6, size=N_MC)
mc_kmc    = rng.uniform(2.9, 3.5, size=N_MC)
mc_qcoars = rng.uniform(0.0, 0.25, size=N_MC)

print("\n  --- Table 1: Model-Conditional 14 MeV Fusion Bounds at r = 10 appm He/dpa (median [5th, 95th pct]) ---")
print(f"  {'T_irr':>5s} | {'dpa':>4s} | {'c_He':>5s} | {'dsy_He@Tirr (MPa)':>19s} | {'dDBTT_He CVN (C)':>19s} | {'dT0_He MC (C)':>19s} | {'Tot dT0 MC (C)':>16s}")

fusion_table = {}
for Ti in (250.0, 300.0, 350.0, 400.0, 450.0):
    for dpa in (20.0, 40.0, 60.0, 80.0, 100.0):
        c_He = 10.0 * dpa
        mu_Ti = shear_modulus_ratio(Ti)
        dsy_arr = np.empty(N_MC)
        dcvn_arr = np.empty(N_MC)
        dmc_arr = np.empty(N_MC)
        tot_mc_arr = np.empty(N_MC)
        ni_E_Ti, ni_F_Ti = yo2020_ni_baseline('EUROFER97', dpa, Ti, Ti), yo2020_ni_baseline('F82H', dpa, Ti, Ti)
        ni_E_RT, ni_F_RT = yo2020_ni_baseline('EUROFER97', dpa, Ti, 25.0), yo2020_ni_baseline('F82H', dpa, Ti, 25.0)
        for s in range(N_MC):
            is_E = (s % 2 == 0)
            dsy_N_Ti = ni_E_Ti if is_E else ni_F_Ti
            dsy_N_RT = ni_E_RT if is_E else ni_F_RT
            f_mob = 1.0 / (1.0 + math.exp(-(Ti - mc_Tv[s]) / 25.0))
            f_coars = math.exp(-mc_qcoars[s] * max(0.0, Ti - 350.0) / 100.0)
            sHe_Ti = mc_k[s] * mu_Ti * f_mob * f_coars * math.sqrt(c_He)
            sHe_RT = mc_k[s] * 1.0   * f_mob * f_coars * math.sqrt(c_He)
            sN_Ti = invert_fm_sN(dsy_N_Ti, 0.0, mc_S[s], mc_su[s])
            sN_RT = invert_fm_sN(dsy_N_RT, 0.0, mc_S[s], mc_su[s])
            dsy_He_Ti = fm_superpos(sN_Ti, sHe_Ti, mc_S[s], mc_su[s]) - dsy_N_Ti
            dsy_He_RT = fm_superpos(sN_RT, sHe_RT, mc_S[s], mc_su[s]) - dsy_N_RT
            K_f = K_kin('fusion', dpa, mc_eta[s], mc_Ds[s])
            K_r = K_kin('fusion', 50.0, mc_eta[s], mc_Ds[s])
            ceq = c_He * (K_f / K_r) * f_mob
            dsig_IG = mc_gam[s] * max(0.0, ceq - mc_cc[s])
            dcvn = mc_Ccvn[s] * dsy_He_RT + (mc_Ccvn[s] / mc_kcvn[s]) * dsig_IG
            dmc  = mc_Cmc[s]  * dsy_He_RT + (mc_Cmc[s]  / mc_kmc[s])  * dsig_IG
            dsy_arr[s] = dsy_He_Ti
            dcvn_arr[s] = dcvn
            dmc_arr[s] = dmc
            tot_mc_arr[s] = mc_Cmc[s] * dsy_N_RT + dmc
        pct = lambda a: (float(np.median(a)), float(np.percentile(a, 5)), float(np.percentile(a, 95)))
        sm, sl, sh = pct(dsy_arr)
        cm, cl, ch = pct(dcvn_arr)
        mm, ml, mh = pct(dmc_arr)
        tm, tl, th = pct(tot_mc_arr)
        fusion_table[(Ti, dpa)] = (sm, sl, sh, cm, cl, ch, mm, ml, mh, tm, tl, th)
        print(f"  {Ti:5.0f} | {dpa:4.0f} | {c_He:5.0f} | {sm:4.0f} [{sl:4.0f}, {sh:4.0f}]   | {cm:4.0f} [{cl:4.0f}, {ch:4.0f}]   | {mm:4.0f} [{ml:4.0f}, {mh:4.0f}]   | {tm:4.0f} [{tl:3.0f},{th:3.0f}]")

# Table 2: Direct Side-by-Side Comparison of He/dpa = 10 Total Delta T_0 vs OSTI 2483644 Report 26!
print("\n  --- Table 2: Direct He/dpa = 10 Total dT_0 Comparison — Our Model vs OSTI 2483644 Report 26 ---")
print(f"  {'T_irr':>5s} | {'dpa':>4s} | {'Our Tot dT0 [5,95]':>20s} | {'YO-2024 R26 K_Jc(T)':>19s} | {'Diff (Ours - YO24)':>18s}")
for Ti in (300.0, 350.0, 400.0, 450.0):
    for dpa in (20.0, 40.0, 60.0, 80.0, 100.0):
        tm, tl, th = fusion_table[(Ti, dpa)][9:12]
        tyo = yo24_r26_fig12[(Ti, dpa)]
        print(f"  {Ti:5.0f} | {dpa:4.0f} | {tm:4.0f} [{tl:3.0f}, {th:3.0f}] C    | {tyo:7.0f} C           | {tm - tyo:+7.0f} C")

# Also compute dpa @ Tot dT_0 = 300 C for our median model (50/50 E97-F82H) vs YO-2024 Fig 14!
print("\n  --- 400 C Embrittlement Window (dpa at Total dT_0 = 300 C, He/dpa = 10) ---")
k_med = float(np.median(k_boots))
cc_med = float(np.median(cc_boots))
gam_med = float(np.median(b_gam))
for Ti in (300.0, 350.0, 400.0, 450.0):
    def our_tot_dT0(dpa):
        c_He = 10.0 * dpa
        dsy_N = 0.5 * (yo2020_ni_baseline('EUROFER97', dpa, Ti, 25.0) + yo2020_ni_baseline('F82H', dpa, Ti, 25.0))
        f_mob = 1.0 / (1.0 + math.exp(-(Ti - 200.0) / 25.0))
        f_coars = math.exp(-0.125 * max(0.0, Ti - 350.0) / 100.0)
        sHe = k_med * f_mob * f_coars * math.sqrt(c_He)
        sN = invert_fm_sN(dsy_N, 0.0, 0.225, 205.0)
        dsy_He = fm_superpos(sN, sHe, 0.225, 205.0) - dsy_N
        ceq = c_He * (K_kin('fusion', dpa) / K_ref50) * f_mob
        return 0.70 * (dsy_N + dsy_He) + (0.70 / 3.2) * gam_med * max(0.0, ceq - cc_med)
    dpa_our = brentq(lambda d: our_tot_dT0(d) - 300.0, 0.5, 250.0)
    print(f"    T_irr={Ti:3.0f} C: Our model dpa@300C = {dpa_our:5.1f} dpa | Reconstructed YO-2024 R26 = {yo24_r26_fig14[Ti]:5.1f} dpa (R26 Fig 14: ~{ {300:7,350:69,400:99,450:107}[int(Ti)] } dpa)")

# Table 3: Ratio sensitivity (r = 12 appm/dpa) & two critical thresholds
print("\n  --- Table 3: Fusion-Spectrum Ratio Sensitivity (r = 12 appm He/dpa) ---")
for Ti in (300.0, 350.0, 400.0):
    for dpa in (30.0, 50.0, 70.0):
        c12 = 12.0 * dpa
        mu_Ti = shear_modulus_ratio(Ti)
        ni_E_Ti, ni_F_Ti = yo2020_ni_baseline('EUROFER97', dpa, Ti, Ti), yo2020_ni_baseline('F82H', dpa, Ti, Ti)
        ni_E_RT, ni_F_RT = yo2020_ni_baseline('EUROFER97', dpa, Ti, 25.0), yo2020_ni_baseline('F82H', dpa, Ti, 25.0)
        dsy12, dmc12 = np.empty(N_MC), np.empty(N_MC)
        for s in range(N_MC):
            is_E = (s % 2 == 0)
            dsy_N_Ti = ni_E_Ti if is_E else ni_F_Ti
            dsy_N_RT = ni_E_RT if is_E else ni_F_RT
            f_mob = 1.0 / (1.0 + math.exp(-(Ti - mc_Tv[s]) / 25.0))
            f_coars = math.exp(-mc_qcoars[s] * max(0.0, Ti - 350.0) / 100.0)
            sHe_Ti = mc_k[s] * mu_Ti * f_mob * f_coars * math.sqrt(c12)
            sHe_RT = mc_k[s] * 1.0   * f_mob * f_coars * math.sqrt(c12)
            sN_Ti = invert_fm_sN(dsy_N_Ti, 0.0, mc_S[s], mc_su[s])
            sN_RT = invert_fm_sN(dsy_N_RT, 0.0, mc_S[s], mc_su[s])
            dsy12[s] = fm_superpos(sN_Ti, sHe_Ti, mc_S[s], mc_su[s]) - dsy_N_Ti
            dsy_RT = fm_superpos(sN_RT, sHe_RT, mc_S[s], mc_su[s]) - dsy_N_RT
            ceq = c12 * (K_kin('fusion', dpa, mc_eta[s], mc_Ds[s]) / K_kin('fusion', 50.0, mc_eta[s], mc_Ds[s])) * f_mob
            dmc12[s] = mc_Cmc[s] * dsy_RT + (mc_Cmc[s] / mc_kmc[s]) * mc_gam[s] * max(0.0, ceq - mc_cc[s])
        print(f"    T_irr={Ti:3.0f} C, {dpa:2.0f} dpa ({c12:3.0f} appm): dsy_He = {np.median(dsy12):4.0f} [{np.percentile(dsy12,5):3.0f}, {np.percentile(dsy12,95):3.0f}] MPa | "
              f"dT0_He = {np.median(dmc12):4.0f} [{np.percentile(dmc12,5):3.0f}, {np.percentile(dmc12,95):3.0f}] C")

print("\n  --- Table 4: Two Model-Conditional Critical Helium Thresholds (r = 10 appm/dpa) ---")
thresh_summary = {}
for Ti in (200.0, 250.0, 300.0, 350.0, 400.0, 450.0):
    cH_arr = np.empty(N_MC)
    cIG_arr = np.empty(N_MC)
    mu_Ti = shear_modulus_ratio(Ti)
    for s in range(N_MC):
        alloy = 'EUROFER97' if (s % 2 == 0) else 'F82H'
        f_mob = 1.0 / (1.0 + math.exp(-(Ti - mc_Tv[s]) / 25.0))
        f_coars = math.exp(-mc_qcoars[s] * max(0.0, Ti - 350.0) / 100.0)
        lo, hi = 1.0, 8000.0
        for _ in range(30):
            mid = 0.5 * (lo + hi)
            dsy_N = yo2020_ni_baseline(alloy, mid / 10.0, Ti, Ti)
            sN = invert_fm_sN(dsy_N, 0.0, mc_S[s], mc_su[s])
            sHe = mc_k[s] * mu_Ti * f_mob * f_coars * math.sqrt(mid)
            if fm_superpos(sN, sHe, mc_S[s], mc_su[s]) - dsy_N < 50.0:
                lo = mid
            else:
                hi = mid
        cH_arr[s] = 0.5 * (lo + hi)
        lo, hi = 10.0, 4000.0
        K_r = K_kin('fusion', 50.0, mc_eta[s], mc_Ds[s])
        for _ in range(28):
            mid = 0.5 * (lo + hi)
            if mid * (K_kin('fusion', mid / 10.0, mc_eta[s], mc_Ds[s]) / K_r) * f_mob < mc_cc[s]:
                lo = mid
            else:
                hi = mid
        cIG_arr[s] = 0.5 * (lo + hi)
    cHm, cHl, cHh = float(np.median(cH_arr)), float(np.percentile(cH_arr, 5)), float(np.percentile(cH_arr, 95))
    cIm, cIl, cIh = float(np.median(cIG_arr)), float(np.percentile(cIG_arr, 5)), float(np.percentile(cIG_arr, 95))
    thresh_summary[Ti] = (cHm, cHl, cHh, cIm, cIl, cIh)
    print(f"    T_irr={Ti:3.0f} C | c_He,H*(50 MPa) = {cHm:4.0f} [{cHl:4.0f}, {cHh:4.0f}] appm | "
          f"c_He,IG*(NHE onset) = {cIm:4.0f} [{cIl:4.0f}, {cIh:4.0f}] appm")

assert thresh_summary[400.0][0] < thresh_summary[300.0][0] < thresh_summary[250.0][0] < thresh_summary[200.0][0]
assert fusion_table[(400.0, 60.0)][9] < fusion_table[(300.0, 60.0)][9]
assert fusion_table[(400.0, 40.0)][6] > fusion_table[(300.0, 40.0)][6]

elapsed = time.perf_counter() - T0_START
print("\n" + "=" * 78)
print(f"ALL CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s (exit 0).")
print("=" * 78)
