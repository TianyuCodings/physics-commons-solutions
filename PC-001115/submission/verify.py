#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-001115 (PC-1115), Revision 2:
"Effect of fusion-relevant transmutation helium on low-temperature hardening
and embrittlement of RAFM steels"

Dependencies: Python 3 standard library + numpy + scipy ONLY (no network, no numba).
Runtime: < 60 seconds.

Verifies:
  1. Primary-source boron-chemistry & ARBOR2 tensile audit (Dethloff 2012 Table A.2;
     Gaganidze & Petersen 2011 KIT 7596 Tables 9-9, 9-10, 10-5, 10-6, 10-14), using
     primary single-temperature KIT 7596 350 C ARBOR2 tensile values (563.2, +34.2 MPa)
     instead of Dethloff Table A.2b's mixed 20/350 C average, and Kim et al. (2021)
     exact SiC thermometry 318 C / 42.5 MPa for Kim20_400.
  2. Analytical Theorems 1, 2 (corrected stereological S_v^GB = 3/d_PAG -> 6*R_alpha),
     and 3 (exact Bateman stochastic-dominance ordering).
  3. Channel 1 hardening benchmark (N = 30: 28 direct tensile/hardness measurements
     + 2 TEM-microstructure DBH estimates at 500 C from OSTI 2483644 R14 Table 4,
     audited explicitly via an N = 28 direct-mechanical-only ablation) with f_burst = 1.0
     everywhere, measured TEM bubble-diameter sensitivity, superposition-law audit,
     and strict LOSO-CV.
  4. Quantitative reconstruction of the published Yamamoto, Hribernik & Odette (2024)
     K_Jc(T) micromechanical model (OSTI 2483644 Report 26: sigma_y(T), rising sigma*(T),
     sigma_IG = 3000 - 0.9*He), verified against Report 26 Figs. 9, 10a, 11, 12, and 14.
  5. Channel 2 embrittlement head-to-head benchmark (N = 11) with:
     - Corrected 70 dpa Ni-doped F82H irradiation temperature T_irr = 317 C (Chen et al.
       2020 Sec. 3.5, Figs. 7c-d & 9) plus explicit T_irr, pure 60Ni-derived dsy_ref,
       and test-temperature-to-RT sNref sensitivity audits.
     - Documented, consistently applied (unclamped) primary low-He fission Small Punch
       baseline combining Gaganidze et al. (2008, FZKA 7371 Fig. 5-2, 300-330 C fit)
       with Yao & Dai (2021, Eq. 2) alpha_SP = 0.40, plus full baseline-subtraction
       sensitivity sweeps over uniform 0..100 C subtractions, alpha_SP in [0.30, 0.50],
       and an independent 165 C-only baseline perturbation (f_T(165) in [0.50, 1.50]).
     - True zero-leakage end-to-end joint LOSO-CV with an explicit 4-fold identifiability
       and B10_th flat-cost ridge audit, f_B^GB sensitivity, fast-boron ARBOR discrepancy
       audit, and strictly leak-free IG benchmarks (Set A 4/4 + Set B 3/3).
  6. Model-conditional 14 MeV fusion bounds (r = 10-12 appm He/dpa, 20-100 dpa,
     200-450 C) via joint hierarchical bootstrap (B = 300, N_MC = 2400) propagating
     SINQ baseline correlation uncertainty alpha_SP in [0.30, 0.50] alongside all model
     nuisance parameters, including full MC median [5th, 95th] dpa@300C lifetime bounds,
     and direct side-by-side comparison with OSTI 2483644 Report 26.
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
# 1. LOW-HE FISSION BASELINES & FOREMAN-MAKIN SUPERPOSITION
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


def sinq_sp_fission_baseline(dpa, alpha_sp=0.40):
    """
    Primary-source dose-matched low-He fission Small Punch DBTT shift baseline:
      Delta_DBTT_CVN^fission(D) = 217.5 * (1 - exp(-D / 7.2)) [C]
        (Gaganidze et al. 2008, FZKA 7371, Fig. 5-2, p. 26: weighted least-squares
         fit to European EUROFER97 KLST Charpy fission database at 300-330 C;
         verified against direct SPICE EUROFER97 ANL 187-190 C & OPTIFER-Ia 185 C)
      Delta_DBTT_SP^base(D) = alpha_sp * Delta_DBTT_CVN^fission(D)
        (Yao & Dai 2021, J. Nucl. Mater. 544, 152725, Eq. 2, pp. 1 & 6:
         canonical alpha_sp = 0.40 for 3x0.25 mm SP vs KLST CVN; Eq. 1 FM steel
         correlation range alpha_sp in [0.30, 0.50]).
    Applied consistently WITHOUT ad hoc clamping at 0 C.
    """
    return alpha_sp * 217.5 * (1.0 - math.exp(-dpa / 7.2))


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
# Channel 1 Hardening Database (N = 30: 28 direct tensile/hardness measurements
# + 2 TEM-microstructure DBH model estimates ISHI_E97_500 & ISHI_F82_500):
# (id, group, alloy, T_irr_C, T_test_C, dpa, c_He, c_He_ref, r_He_dpa,
#  dsy_ref_MPa, dsy_He_obs_MPa, err_MPa, is_paired, source)
HARDENING_DATA = [
    # Group 1: Paired 58Ni / 60Ni in HFIR (9.5-11.0 appm He/dpa)
    ("Kim20_300",   "Ni58_60",  "9Cr2WVTa", 301.0, 300.0, 24.0, 228.0,   7.0,  9.5, 471.0, 157.0, 30.0, True,  "Kim et al. 2021 (JNM 545, OSTI 1760135), Tbl 1 (SiC 301 C) & Tbl 3"),
    ("Kim20_400",   "Ni58_60",  "9Cr2WVTa", 318.0, 400.0, 24.0, 228.0,   7.0,  9.5,  42.5,  63.0, 25.0, True,  "Kim et al. 2021 (JNM 545, OSTI 1760135), Tbl 1 (SiC 318 C, tgt 400 C, >375 C Sec 3.3) & Tbl 3 (42.5/105.5 MPa)"),
    ("ORNL23_300",  "Ni58_60",  "F82H",     300.0, 300.0, 85.1, 936.0,  26.0, 11.0, 393.0, 160.0, 32.0, True,  "Bhattacharya et al. ORNL/TM-2023/2970 (OSTI 1994663), Fig 26 & 28"),
    ("ORNL23_RT",   "Ni58_60",  "F82H",     300.0,  25.0, 79.4, 873.0,  25.0, 11.0, 556.0, 101.0, 33.0, True,  "Bhattacharya et al. ORNL/TM-2023/2970 (OSTI 1994663), Fig 28"),

    # Group 2: Paired 10B / 11B (ADS3 vs ADS2 in HFR SPICE & BOR-60 ARBOR; F82H+10B vs 11B in JMTR)
    ("SPICE_250",   "B10_11",   "EUROFER97",250.0, 230.0, 13.6, 439.0,  91.0, 32.3, 445.0,  52.0, 35.0, True,  "Gaganidze 2008 FZKA 7371 / Dethloff 2012 Tbl A.1"),
    ("SPICE_300",   "B10_11",   "EUROFER97",300.0, 300.0, 14.8, 439.0,  91.0, 29.7, 380.0,  -8.0, 35.0, True,  "Dethloff 2012 KIT thesis, Tbl A.1"),
    ("SPICE_405",   "B10_11",   "EUROFER97",405.0,  23.0, 18.1, 439.0,  91.0, 24.3,  48.0,  77.0, 25.0, True,  "Gaganidze 2008 FZKA 7371, App 8.3 & Tbl 2-1"),
    ("ARBOR1_330",  "B10_11",   "EUROFER97",330.0, 330.0, 30.2,  66.2,  19.9,  2.2, 476.7,  31.6, 30.0, True,  "Dethloff 2012 Tbl A.2a (Petersen FZKA 7517)"),
    ("ARBOR2_330",  "B10_11",   "EUROFER97",331.5, 350.0, 70.1, 141.3,  43.8,  2.0, 563.2,  34.2, 35.0, True,  "Gaganidze & Petersen 2011 KIT 7596 Tbl 10-5,10-6,10-14 (350 C primary; Dethloff A.2b mixed 20/350 C audited)"),
    ("Wakai_300RT", "B10_11",   "F82H",     300.0,  20.0,  2.3, 331.0,  14.0,144.0, 200.0,  43.0, 25.0, True,  "Wakai et al. 2004/2005 Mater. Trans., Tbl 2"),
    ("Wakai_300T3", "B10_11",   "F82H",     300.0, 300.0,  2.3, 331.0,  14.0,144.0,  95.0,  52.0, 25.0, True,  "Wakai et al. 2005 Mater. Trans. 46, Tbl 2"),
    ("Wakai_300T4", "B10_11",   "F82H",     300.0, 400.0,  2.3, 331.0,  14.0,144.0,  55.0,  52.0, 25.0, True,  "Wakai et al. 2005 Mater. Trans. 46, Tbl 2"),
    ("Wakai_150RT", "B10_11",   "F82H",     150.0,  20.0,  1.9, 330.0,  15.0,174.0, 347.0, -10.0, 25.0, True,  "Wakai et al. 2005 Mater. Trans. 46, Tbl 3"),

    # Group 3: Pure Isotope 54Fe-F82H (HFIR JP28/29 direct HV) & ISHI (HFIR 500 C TEM-DBH model est.)
    ("Fe54_300",    "Fe54_ISHI","F82H",     300.0,  25.0, 80.0, 180.0,  24.0,  2.25,510.0,  61.0, 52.0, True,  "Bhattacharya et al. DOE/ER-0313/69 (OSTI 1783295) Sec 2.5 (direct HV)"),
    ("ISHI_E97_500","Fe54_ISHI","EUROFER97",500.0, 500.0, 21.2,1230.0,   0.0, 58.0,  34.3, 283.7, 45.0, True,  "Yamamoto & Odette OSTI 2483644 R14 Tbl 4 (TEM-DBH model est., not direct tensile)"),
    ("ISHI_F82_500","Fe54_ISHI","F82H",     500.0, 500.0, 21.2,1230.0,   0.0, 58.0,  45.9, 413.2, 55.0, True,  "Yamamoto & Odette OSTI 2483644 R14 Tbl 4 (20%CW, TEM-DBH model est., not direct tensile)"),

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

# Raw TOTAL Small Punch shifts from Yao & Dai (2021, JNM 544, 152725, Table 2, p. 2, +/-15 C):
SINQ_RAW_TOTAL_SP = {
    "Yao_E97_165":  60.0,  # Eurofer 97: -190 -> -130 C (8.5 dpa, 670 appm, 165 C)
    "Yao_E97_305": 225.0,  # Eurofer 97: -190 ->  +35 C (15.8 dpa, 1370 appm, 305 C)
    "Yao_Opt_305": 265.0,  # Optifer-IX: -175 ->  +90 C (15.8 dpa, 1370 appm, 305 C)
    "Yao_Opt_165":  85.0,  # Optifer-IX: -175 ->  -90 C (8.5 dpa, 670 appm, 165 C; N=12 sensitivity)
}


def build_embrittlement_data(sinq_base_fn=None, clamp_sinq=False,
                             chen_T=317.0, chen_dsy=45.0,
                             sinq_dsy_model=True, add_opt165=False):
    """
    Construct the N=11 (or N=12) Channel 2 embrittlement database cleanly from primary
    inputs. Default uses:
      - Chen_JP29_70d T_irr = 317.0 C (Chen et al. 2020 Sec. 3.5, Figs. 7c-d & 9)
        and dsy_ref = 45.0 MPa reflecting observed 60Ni control dT_0q = +29 C (Sec. 4).
      - Yao & Dai (2021) Table 2 raw total SP shifts minus documented dose-matched
        fission baseline sinq_sp_fission_baseline(dpa, alpha_sp=0.40) (FZKA 7371 Fig. 5-2
        x Yao & Dai Eq. 2), applied consistently WITHOUT clamping at 0 C, and
        dsy_ref = yo2020_ni_baseline('EUROFER97', dpa, T_irr, 25.0).
    """
    if sinq_base_fn is None:
        sinq_base_fn = lambda dpa, Ti: sinq_sp_fission_baseline(dpa, 0.40)

    def _sinq_shift(row_id, dpa, Ti):
        val = SINQ_RAW_TOTAL_SP[row_id] - sinq_base_fn(dpa, Ti)
        return max(0.0, val) if clamp_sinq else val

    dsy_sq_85  = yo2020_ni_baseline("EUROFER97",  8.5, 165.0, 25.0) if sinq_dsy_model else 420.0
    dsy_sq_158 = yo2020_ni_baseline("EUROFER97", 15.8, 305.0, 25.0) if sinq_dsy_model else 430.0

    rows = [
        ("Chen_JP27_300", "Ni58_60", "Ni58_HFIR",   "F82H",      "MC",  300.0, 16.0, 45.0, 176.0,  5.0, 340.0, None,   -7.0, 18.0, "Chen et al. 2020 JNM 542 (OSTI 1661236), Fig 6c-d & 11"),
        ("Chen_JP27_400", "Ni58_60", "Ni58_HFIR",   "F82H",      "MC",  400.0, 21.0, 45.0, 231.0,  6.0,  20.0, None,  +20.0, 18.0, "Chen et al. 2020 JNM 542 (OSTI 1661236), Fig 6c-d & 11"),
        ("Chen_JP29_70d", "Ni58_60", "Ni58_HFIR",   "F82H",      "MC", chen_T, 70.0, 45.0, 770.0, 21.0, chen_dsy, None, +132.0, 22.0, "Chen et al. 2020 JNM 542 (OSTI 1661236), Sec 3.5 & Fig 7c-d,9,11"),
        ("SPICE_250",     "B10_th",  "B10_thermal", "EUROFER97", "CVN", 250.0, 13.6, 21.4, 439.0, 91.0, 445.0, 52.0,  +99.0, 35.0, "Gaganidze 2008 FZKA 7371, App 8.3.8-8.3.9"),
        ("SPICE_350",     "B10_th",  "B10_thermal", "EUROFER97", "CVN", 350.0, 17.4, 21.4, 439.0, 91.0, 205.0, None, +155.0, 25.0, "Gaganidze 2008 FZKA 7371, App 8.3.8-8.3.9"),
        ("SPICE_405",     "B10_th",  "B10_thermal", "EUROFER97", "CVN", 405.0, 18.1, 21.4, 439.0, 91.0,  48.0, 77.0, +104.0, 25.0, "Gaganidze 2008 FZKA 7371, App 8.3.8-8.3.9 & Tbl 2-1"),
        ("ARBOR1_330",    "B10_fast","B10_fast",    "EUROFER97", "CVN", 330.0, 22.4, 21.4,  50.0, 13.0, 476.7, 31.6,  +26.0, 20.0, "Dethloff 2012 Tbl A.2a (BOR-60)"),
        ("ARBOR2_330",    "B10_fast","B10_fast",    "EUROFER97", "CVN", 334.9, 69.8, 21.4, 141.3, 43.8, 563.2, 34.2,  +48.0, 20.0, "KIT 7596 Tbl 4-1, 9-9, 9-10, 10-5, 10-6, 10-14 (334.9 C CVN, 350 C primary tensile)"),
        ("Yao_E97_165",   "SINQ",    "SINQ",        "EUROFER97", "SP",  165.0,  8.5, 16.0, 670.0,  0.0, dsy_sq_85,  None, _sinq_shift("Yao_E97_165",  8.5, 165.0), 20.0, "Yao & Dai 2021 Tbl 2 minus FZKA 7371 Fig 5-2 x 0.40"),
        ("Yao_E97_305",   "SINQ",    "SINQ",        "EUROFER97", "SP",  305.0, 15.8, 16.0,1370.0,  0.0, dsy_sq_158, None, _sinq_shift("Yao_E97_305", 15.8, 305.0), 25.0, "Yao & Dai 2021 Tbl 2 minus FZKA 7371 Fig 5-2 x 0.40"),
        ("Yao_Opt_305",   "SINQ",    "SINQ",        "OptiferIX", "SP",  305.0, 15.8, 30.0,1370.0,  0.0, dsy_sq_158, None, _sinq_shift("Yao_Opt_305", 15.8, 305.0), 25.0, "Yao & Dai 2021 Tbl 2 minus FZKA 7371 Fig 5-2 x 0.40"),
    ]
    if add_opt165:
        rows.append(
            ("Yao_Opt_165", "SINQ", "SINQ", "OptiferIX", "SP", 165.0, 8.5, 30.0, 670.0, 0.0, dsy_sq_85, None, _sinq_shift("Yao_Opt_165", 8.5, 165.0), 20.0, "Yao & Dai 2021 Tbl 2 minus FZKA 7371 Fig 5-2 x 0.40")
        )
    return rows


EMBRITTLEMENT_DATA = build_embrittlement_data()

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
ar2_pia_pair_dT = 210.0 - 174.0       # KIT 7596 pp. 19-20 (ADS3 residual 210 C vs ADS2 174 C)
ar2_t350_dsy_ads2 = 977.0 - 413.8     # KIT 7596 Tbl 10-5 & 10-14 (350 C)
ar2_t350_dsy_ads3 = 1004.0 - 406.6    # KIT 7596 Tbl 10-6 & 10-14 (350 C)
ar2_t350_pair_dsy = ar2_t350_dsy_ads3 - ar2_t350_dsy_ads2
ar2_pia350_pair_dsy = (568.0 - 406.6) - (514.0 - 413.8)
ar2_t20_diff_rp02 = 1268.0 - 1199.0   # KIT 7596 Tbl 10-5 & 10-6 (20 C raw dRp02)
ar2_t20_pair_dsy  = (1268.0 - 502.0) - (1199.0 - 499.0)  # vs FZKA 7371 App 8.3.8-8.3.9 unirr RT (502/499 MPa)

assert abs(ar1_chem_dT - 51.0) < 1e-9 and abs(ar1_pair_dT - 26.0) < 1e-9
assert abs(ar2_chem_dT - 85.2) < 1e-9 and abs(ar2_pair_dT - 48.0) < 1e-9
assert abs(ar2_pia_pair_dT - 36.0) < 1e-9
assert abs(ar2_t350_pair_dsy - 34.2) < 1e-9 and abs(ar2_pia350_pair_dsy - 61.2) < 1e-9
assert abs(ar2_t20_pair_dsy - 66.0) < 1e-9
print(f"  ARBOR1 (22.4 dpa): ADS2-E97 = +{ar1_chem_dT:.1f} C ({100*ar1_chem_frac:.1f}% non-He B chemistry);")
print(f"    Paired ADS3-ADS2 = +{ar1_pair_dT:.1f} C (note: irr DBTT identical 174 vs 174 C; unirr offset -100 vs -74 C)")
print(f"  ARBOR2 (69.8 dpa): ADS2-E97 = +{ar2_chem_dT:.1f} C ({100*ar2_chem_frac:.1f}% non-He B chemistry);")
print(f"    Paired ADS3-ADS2 = +{ar2_pair_dT:.1f} C (irr DBTT 260 vs 238 C = +22 C; post-550C/3h PIA = +{ar2_pia_pair_dT:.1f} C)")
print(f"  KIT 7596 Primary Tensile Audit (ARBOR2, 70.1 dpa, 331.5 C): T_test=350 C -> dsy_ref={ar2_t350_dsy_ads2:.1f} MPa,")
print(f"    paired dsy_He = +{ar2_t350_pair_dsy:.1f} MPa (post-PIA: +{ar2_pia350_pair_dsy:.1f} MPa); T_test=20 C -> dRp02 = +{ar2_t20_diff_rp02:.1f} MPa (paired vs FZKA 7371 unirr RT: +{ar2_t20_pair_dsy:.1f} MPa).")
print("    Note: Dethloff Tbl A.2b (673.0, +55.2 MPa) averaged 20 C and 350 C irr. tests against 350 C unirr. mean; KIT 7596 350 C is now primary.")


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


y_ch1 = np.array([r[10] for r in HARDENING_DATA])
rmse_ch1_mean_in = float(np.sqrt(np.mean((y_ch1 - np.mean(y_ch1))**2)))
groups_ch1 = sorted(set(r[1] for r in HARDENING_DATA))
e_ch1_mean_lo = []
for g in groups_ch1:
    m_tr = float(np.mean([r[10] for r in HARDENING_DATA if r[1] != g]))
    e_ch1_mean_lo.extend(m_tr - r[10] for r in HARDENING_DATA if r[1] == g)
rmse_ch1_mean_lo = float(np.sqrt(np.mean(np.array(e_ch1_mean_lo)**2)))

e_yo1 = np.array([pred_yo2020_ch1(r) - r[10] for r in HARDENING_DATA])
e_yo1_p = np.array([pred_yo2020_ch1(r) - r[10] for r in HARDENING_DATA if r[12]])
rmse_yo1 = float(np.sqrt(np.mean(e_yo1**2)))
rmse_yo1_p = float(np.sqrt(np.mean(e_yo1_p**2)))

e_0p_rss = np.array([pred_orowan_ch1(r, kappa_orowan_0, 1.0, 0.0) - r[10] for r in HARDENING_DATA])
e_0p_rss_p = np.array([pred_orowan_ch1(r, kappa_orowan_0, 1.0, 0.0) - r[10] for r in HARDENING_DATA if r[12]])
rmse_0p_rss = float(np.sqrt(np.mean(e_0p_rss**2)))
rmse_0p_rss_p = float(np.sqrt(np.mean(e_0p_rss_p**2)))

e_0p_fm = np.array([pred_orowan_ch1(r, kappa_orowan_fm, 0.2, 203.0) - r[10] for r in HARDENING_DATA])
e_0p_fm_p = np.array([pred_orowan_ch1(r, kappa_orowan_fm, 0.2, 203.0) - r[10] for r in HARDENING_DATA if r[12]])
rmse_0p_fm = float(np.sqrt(np.mean(e_0p_fm**2)))
rmse_0p_fm_p = float(np.sqrt(np.mean(e_0p_fm_p**2)))

k_fm_full = fit_ch1_k(HARDENING_DATA, 0.2, 203.0)
e_fm1 = np.array([pred_orowan_ch1(r, k_fm_full, 0.2, 203.0) - r[10] for r in HARDENING_DATA])
e_fm1_p = np.array([pred_orowan_ch1(r, k_fm_full, 0.2, 203.0) - r[10] for r in HARDENING_DATA if r[12]])
rmse_fm1 = float(np.sqrt(np.mean(e_fm1**2)))
rmse_fm1_p = float(np.sqrt(np.mean(e_fm1_p**2)))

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

hard_deth = [
    ("ARBOR2_330", "B10_11", "EUROFER97", 330.0, 330.0, 69.8, 141.3, 43.8, 2.0, 673.0, 55.2, 45.0, True, "Dethloff 2012 Tbl A.2b (mixed 20/350 C)")
    if r[0] == "ARBOR2_330" else r for r in HARDENING_DATA
]
k_fm_deth = fit_ch1_k(hard_deth, 0.2, 203.0)
rmse_fm_deth = float(np.sqrt(np.mean([(pred_orowan_ch1(r, k_fm_deth, 0.2, 203.0) - r[10])**2 for r in hard_deth])))
print(f"  Dethloff Tbl A.2b ARBOR2 (mixed 20/350 C: 673.0, +55.2 MPa) sensitivity: k_FM = {k_fm_deth:.2f}, RMSE = {rmse_fm_deth:.1f} MPa")

hard_kim400 = [
    tuple([r[0], r[1], r[2], 400.0, r[4], r[5], r[6], r[7], r[8], 42.5, r[10], r[11], r[12], r[13]])
    if r[0] == "Kim20_400" else r for r in HARDENING_DATA
]
k_fm_kim400 = fit_ch1_k(hard_kim400, 0.2, 203.0)
rmse_fm_kim400 = float(np.sqrt(np.mean([(pred_orowan_ch1(r, k_fm_kim400, 0.2, 203.0) - r[10])**2 for r in hard_kim400])))
print(f"  Kim20_400 target-T sensitivity (T_irr=400 C vs SiC 318 C): k_FM = {k_fm_kim400:.3f} (vs {k_fm_full:.3f}), RMSE = {rmse_fm_kim400:.2f} MPa")

# Direct-Mechanical-Only Channel 1 Ablation (N = 28: exclude 2 TEM-DBH model estimates from OSTI R14 Tbl 4)
hard_mech28 = [r for r in HARDENING_DATA if not r[0].startswith("ISHI_")]
k_fm_28 = fit_ch1_k(hard_mech28, 0.2, 203.0)
rmse_fm_28 = float(np.sqrt(np.mean([(pred_orowan_ch1(r, k_fm_28, 0.2, 203.0) - r[10])**2 for r in hard_mech28])))
rmse_yo_28 = float(np.sqrt(np.mean([(pred_yo2020_ch1(r) - r[10])**2 for r in hard_mech28])))
loso_28 = []
for g in sorted(set(r[1] for r in hard_mech28)):
    kg28 = fit_ch1_k([r for r in hard_mech28 if r[1] != g], 0.2, 203.0)
    loso_28.extend(pred_orowan_ch1(r, kg28, 0.2, 203.0) - r[10] for r in hard_mech28 if r[1] == g)
rmse_loso_28 = float(np.sqrt(np.mean(np.array(loso_28)**2)))
k_no_fe28 = fit_ch1_k([r for r in hard_mech28 if r[1] != "Fe54_ISHI"], 0.2, 203.0)
fe54_row = [r for r in hard_mech28 if r[0] == "Fe54_300"][0]
fe54_pred = pred_orowan_ch1(fe54_row, k_no_fe28, 0.2, 203.0)
assert rmse_loso_28 < rmse_yo_28
print(f"  Direct-Mechanical-Only Ablation (N=28, excl. 2 TEM-DBH ISHI 500 C est.): k_FM = {k_fm_28:.2f}, In = {rmse_fm_28:.1f},")
print(f"    Strict LOSO = {rmse_loso_28:.1f} MPa vs YO-2020 = {rmse_yo_28:.1f} MPa ({100*(1-(rmse_loso_28/rmse_yo_28)**2):.1f}% MSE red.); Fe54_300 OOS = {fe54_pred:+.1f} vs obs +61.0 +/- 52 MPa")

d_ar1_wmean = (938*1.6 + 1589*1.1 + 598*1.5 + 794*1.3) / (938 + 1589 + 598 + 794)
assert abs(d_ar1_wmean - 1.32123) < 1e-4
print(f"\n  Measured TEM Bubble-Diameter Sensitivity (ARBOR1 Dethloff Fig 3.13 weighted mean = {d_ar1_wmean:.2f} nm):")
for d_nm, label in [(d_ar1_wmean, "ARBOR1 TEM weighted mean"), (1.60, "HFIR/SINQ loop-bubble"), (1.80, "OSTI R14 Tbl 4 E97 ISHI"), (2.10, "Dethloff Sec 3.5 dual-beam")]:
    k_rss_d = M_T * 0.19  * mu_0 * b_vec * math.sqrt(6e-6 / (math.pi * x_He)) / d_nm
    k_fm_d  = M_T * 0.224 * mu_0 * b_vec * math.sqrt(6e-6 / (math.pi * x_He)) / d_nm
    rm_rss = float(np.sqrt(np.mean([(pred_orowan_ch1(r, k_rss_d, 1.0, 0.0) - r[10])**2 for r in HARDENING_DATA])))
    rm_fm  = float(np.sqrt(np.mean([(pred_orowan_ch1(r, k_fm_d,  0.2, 203.0) - r[10])**2 for r in HARDENING_DATA])))
    print(f"    d_b = {d_nm:.2f} nm ({label:26s}): RSS(a=0.19) k={k_rss_d:5.2f} -> {rm_rss:5.1f} MPa | FM(a=0.224) k={k_fm_d:5.2f} -> {rm_fm:5.1f} MPa")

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
    micromechanical K_Jc(T) model for F82H.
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
# 8. CHECK 5: CHANNEL 2 EMBRITTLEMENT BENCHMARK, SINQ BASELINE & CHEN 317 C
#             AUDITS, ZERO-LEAKAGE LOSO-CV, f_B SENSITIVITY & LEAK-FREE IG
# ============================================================================
print("\n" + "=" * 78)
print("CHECK 5: CHANNEL 2 BENCHMARK, SINQ BASELINE SWEEP, CHEN 317 C & LEAK-FREE IG")
print("=" * 78)

def pred_real_yo2024_ch2(row):
    id_, grp, st, alloy, met, Ti, dpa, dpag, cHe, cRef, sNref, _, _, _, _ = row
    s1 = 28.4 * max(0.0, math.sqrt(cHe) - 20.8)
    s0 = 28.4 * max(0.0, math.sqrt(cRef) - 20.8)
    sN = invert_fm_sN(sNref, s0, 0.2, 203.0)
    dsy_hi = fm_superpos(sN, s1, 0.2, 203.0)
    T0_hi = yo2024_find_T0(yo24_params, dsy_hi, cHe, True)
    T0_lo = yo2024_find_T0(yo24_params, sNref, cRef, True)
    return (T0_hi - T0_lo) * (C_M[met] / C_M['MC'])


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


# External Henry 2008 elastic IG fracture-stress anchor (1 external SINQ datum)
ceq_henry = c_eq_GB(1710.0, 'SINQ', 346.0, 19.3, 30.0, f_B_GB=0.0)
gamma_henry = (3000.0 - 1115.0) / ceq_henry
c_crit_odette = (3000.0 - 2350.0) / gamma_henry

surr_map_ch1 = {'Ni58_60': 'Ni58_60', 'B10_th': 'B10_11', 'B10_fast': 'B10_11', 'SINQ': 'SINQ'}
k_fold_ch1 = {g: fit_ch1_k([r for r in HARDENING_DATA if r[1] != surr_map_ch1[g]], 0.2, 203.0) for g in surr_map_ch1}


def evaluate_ch2_dataset(data, f_B_GB=0.0):
    """Evaluate all Ch2 benchmarks and LOSO-CV protocols on a given dataset."""
    y = np.array([r[12] for r in data])
    mean_in = float(np.sqrt(np.mean((y - np.mean(y))**2)))
    mean_lo_e = []
    for g in ('Ni58_60', 'B10_th', 'B10_fast', 'SINQ'):
        m_tr = float(np.mean([r[12] for r in data if r[1] != g]))
        mean_lo_e.extend(m_tr - r[12] for r in data if r[1] == g)
    mean_lo = float(np.sqrt(np.mean(np.array(mean_lo_e)**2)))

    yo24_all = float(np.sqrt(np.mean([(pred_real_yo2024_ch2(r) - r[12])**2 for r in data])))
    yo24_nosp = float(np.sqrt(np.mean([(pred_real_yo2024_ch2(r) - r[12])**2 for r in data if r[4] != 'SP'])))
    lit_0pfm = float(np.sqrt(np.mean([(pred_unified_ch2(r, kappa_orowan_fm, gamma_henry, c_crit_odette, 0.2, 203.0, f_B_GB) - r[12])**2 for r in data])))
    lit_1pfm = float(np.sqrt(np.mean([(pred_unified_ch2(r, k_fm_full, gamma_henry, c_crit_odette, 0.2, 203.0, f_B_GB) - r[12])**2 for r in data])))

    cc_full = float(least_squares(
        lambda x: np.array([(pred_unified_ch2(r, k_fm_full, gamma_henry, x[0], 0.2, 203.0, f_B_GB) - r[12]) / r[13] for r in data]),
        [700.0], bounds=([200.0], [1600.0])
    ).x[0])
    in_rmse = float(np.sqrt(np.mean([(pred_unified_ch2(r, k_fm_full, gamma_henry, cc_full, 0.2, 203.0, f_B_GB) - r[12])**2 for r in data])))

    lg_errs, zl_errs = [], []
    lg_by_g, zl_by_g = {}, {}
    for ch2_g in ('Ni58_60', 'B10_th', 'B10_fast', 'SINQ'):
        kg = k_fold_ch1[ch2_g]
        tr2 = [r for r in data if r[1] != ch2_g]
        te2 = [r for r in data if r[1] == ch2_g]
        # A) Literature-gamma_IG Joint LOSO-CV (YO-2024 0.90 on SINQ fold)
        gam_lg = 0.900 if ch2_g == 'SINQ' else gamma_henry
        cc_lg = float(least_squares(
            lambda x: np.array([(pred_unified_ch2(r, kg, gam_lg, x[0], 0.2, 203.0, f_B_GB) - r[12]) / r[13] for r in tr2]),
            [700.0], bounds=([200.0], [1600.0])
        ).x[0])
        ge_lg = np.array([pred_unified_ch2(r, kg, gam_lg, cc_lg, 0.2, 203.0, f_B_GB) - r[12] for r in te2])
        lg_errs.extend(ge_lg)
        lg_by_g[ch2_g] = (float(np.sqrt(np.mean(ge_lg**2))), kg, gam_lg, cc_lg)
        # B) TRUE ZERO-LEAKAGE Joint LOSO-CV (fit k_He, gamma_IG, c_crit on training fold only)
        r2 = least_squares(
            lambda x: np.array([(pred_unified_ch2(r, kg, x[0], x[1], 0.2, 203.0, f_B_GB) - r[12]) / r[13] for r in tr2]),
            [0.95, 700.0], bounds=([0.30, 200.0], [2.50, 1600.0])
        )
        gam_zl, cc_zl = float(r2.x[0]), float(r2.x[1])
        ge_zl = np.array([pred_unified_ch2(r, kg, gam_zl, cc_zl, 0.2, 203.0, f_B_GB) - r[12] for r in te2])
        zl_errs.extend(ge_zl)
        yo_g = float(np.sqrt(np.mean([(pred_real_yo2024_ch2(r) - r[12])**2 for r in te2])))
        zl_by_g[ch2_g] = (float(np.sqrt(np.mean(ge_zl**2))), yo_g, kg, gam_zl, cc_zl)

    return {
        'mean_in': mean_in, 'mean_lo': mean_lo,
        'yo24_all': yo24_all, 'yo24_nosp': yo24_nosp,
        'lit_0pfm': lit_0pfm, 'lit_1pfm': lit_1pfm,
        'cc_full': cc_full, 'in_rmse': in_rmse,
        'lg_rmse': float(np.sqrt(np.mean(np.array(lg_errs)**2))), 'lg_by_g': lg_by_g,
        'zl_rmse': float(np.sqrt(np.mean(np.array(zl_errs)**2))), 'zl_by_g': zl_by_g,
    }


res_main = evaluate_ch2_dataset(EMBRITTLEMENT_DATA, f_B_GB=0.0)
c_crit_full = res_main['cc_full']
_, _, _, gam_nosinq, cc_nosinq = res_main['zl_by_g']['SINQ']

assert res_main['zl_rmse'] < res_main['mean_in'] < res_main['mean_lo'] < res_main['yo24_all']
print("  Primary SINQ Small Punch Baseline (Gaganidze 2008 FZKA 7371 Fig 5-2 x Yao & Dai 2021 Eq 2, UNCLAMPED):")
for rid, dpa_v, Ti_v in (("Yao_E97_165", 8.5, 165.0), ("Yao_E97_305", 15.8, 305.0),
                         ("Yao_Opt_305", 15.8, 305.0), ("Yao_Opt_165", 8.5, 165.0)):
    b_sp = sinq_sp_fission_baseline(dpa_v, 0.40)
    raw = SINQ_RAW_TOTAL_SP[rid]
    tag = "primary N=11" if rid != "Yao_Opt_165" else "N=12 sensitivity"
    print(f"    {rid:12s} ({dpa_v:4.1f} dpa, {Ti_v:3.0f} C): raw={raw:5.1f} C - base={b_sp:4.1f} C = {raw-b_sp:+6.1f} C  [{tag}]")

print(f"\n  Null Mean-Shift Baselines (N=11):           In-sample = {res_main['mean_in']:.1f} C | LOSO = {res_main['mean_lo']:.1f} C")
print(f"  Actual Published YO-2024 K_Jc(T) (R26):     All (N=11) = {res_main['yo24_all']:.1f} C | MC+CVN only (N=8) = {res_main['yo24_nosp']:.1f} C")
print(f"  Literature-Anchored Ch2 (Henry + Odette, zero DBTT fit): Lit-FM Ch1 = {res_main['lit_0pfm']:.1f} C | 1p-FM Ch1 = {res_main['lit_1pfm']:.1f} C")
print(f"  Unified In-Sample (1p-FM + Henry gam + 1p c_crit={c_crit_full:.0f}): RMSE = {res_main['in_rmse']:.1f} C")
print(f"  Lit-gamma Joint LOSO-CV (uses YO24 0.90 on SINQ fold):  RMSE = {res_main['lg_rmse']:.1f} C ({100*(1-(res_main['lg_rmse']/res_main['mean_lo'])**2):.1f}% MSE red. vs LOSO mean)")
print(f"  TRUE ZERO-LEAKAGE Joint LOSO-CV (fits k, gam, c_crit):  RMSE = {res_main['zl_rmse']:.1f} C ({100*(1-(res_main['zl_rmse']/res_main['mean_lo'])**2):.1f}% MSE red. vs LOSO mean; {100*(1-(res_main['zl_rmse']/res_main['mean_in'])**2):.1f}% vs in-sample mean)")
for g in ('Ni58_60', 'B10_th', 'B10_fast', 'SINQ'):
    zl_r, yo_r, kg, gg, ccg = res_main['zl_by_g'][g]
    lg_r = res_main['lg_by_g'][g][0]
    win_str = "OUR MODEL WINS" if zl_r < yo_r else "REAL YO-2024 WINS"
    print(f"    Holdout {g:8s}: Zero-Leak LOSO={zl_r:5.1f} C (Lit-gam={lg_r:5.1f}) vs Real YO-2024={yo_r:5.1f} C [{win_str}] (k={kg:.2f}, gam={gg:.3f}, cc={ccg:.0f})")

# --- SINQ Baseline-Subtraction Sensitivity Sweep (Round-2 Request 2) ---
print("\n  SINQ Baseline-Subtraction Sensitivity Sweep (Chen T_irr = 317 C, UNCLAMPED unless noted):")
print(f"    {'Baseline Definition':34s} | {'SINQ Inputs (C)':18s} | {'MeanLO':>6s} | {'YO24':>5s} | {'In':>4s} | {'cc':>4s} | {'LitG':>5s} | {'ZL-LOSO':>7s} | {'MSEred':>7s} | {'SINQ':>5s}")
sweep_zl = {}
for b_val in (0.0, 20.0, 40.0, 60.0, 75.0, 80.0, 81.0, 90.0, 100.0):
    d_b = build_embrittlement_data(sinq_base_fn=lambda d, t, bv=b_val: bv, clamp_sinq=False)
    r_b = evaluate_ch2_dataset(d_b)
    sweep_zl[b_val] = r_b['zl_rmse']
    mse_r = 100.0 * (1.0 - (r_b['zl_rmse'] / r_b['mean_lo'])**2)
    s_in = f"{60-b_val:+.0f}/{225-b_val:+.0f}/{265-b_val:+.0f}"
    print(f"    Uniform unclamped  {b_val:5.1f} C         | {s_in:18s} | {r_b['mean_lo']:6.1f} | {r_b['yo24_all']:5.1f} | {r_b['in_rmse']:4.1f} | {r_b['cc_full']:4.0f} | {r_b['lg_rmse']:5.1f} | {r_b['zl_rmse']:7.1f} | {mse_r:+6.1f}% | {r_b['zl_by_g']['SINQ'][0]:5.1f}")
# Explicit comparison to Round-1's clamped 81 C (at 317 C and old 375 C):
d_r1_317 = build_embrittlement_data(sinq_base_fn=lambda d, t: 81.0, clamp_sinq=True, chen_T=317.0, sinq_dsy_model=False)
r_r1_317 = evaluate_ch2_dataset(d_r1_317)
print(f"    [Audit] R1 clamped 81 C (T=317 C)  | {'0/+144/+184':18s} | {r_r1_317['mean_lo']:6.1f} | {r_r1_317['yo24_all']:5.1f} | {r_r1_317['in_rmse']:4.1f} | {r_r1_317['cc_full']:4.0f} | {r_r1_317['lg_rmse']:5.1f} | {r_r1_317['zl_rmse']:7.1f} | {100*(1-(r_r1_317['zl_rmse']/r_r1_317['mean_lo'])**2):+6.1f}% | {r_r1_317['zl_by_g']['SINQ'][0]:5.1f}")
assert sweep_zl[100.0] < 40.0 and sweep_zl[0.0] > 100.0

print("\n  Physically Documented Dose-Matched SINQ Baseline Sensitivity (FZKA 7371 Fig 5-2 x alpha_SP, UNCLAMPED):")
for a_sp in (0.30, 0.35, 0.40, 0.45, 0.50):
    d_a = build_embrittlement_data(sinq_base_fn=lambda d, t, av=a_sp: sinq_sp_fission_baseline(d, av), clamp_sinq=False)
    r_a = evaluate_ch2_dataset(d_a)
    b85, b158 = sinq_sp_fission_baseline(8.5, a_sp), sinq_sp_fission_baseline(15.8, a_sp)
    mse_r = 100.0 * (1.0 - (r_a['zl_rmse'] / r_a['mean_lo'])**2)
    tag = " [PRIMARY]" if abs(a_sp - 0.40) < 1e-9 else ""
    print(f"    alpha_SP={a_sp:.2f} (base {b85:4.1f}/{b158:4.1f} C)    | MeanLO={r_a['mean_lo']:4.1f} | YO24={r_a['yo24_all']:4.1f} | In={r_a['in_rmse']:4.1f} (cc={r_a['cc_full']:4.0f}) | LitG={r_a['lg_rmse']:4.1f} | ZL={r_a['zl_rmse']:4.1f} C ({mse_r:+5.1f}%) | SINQ={r_a['zl_by_g']['SINQ'][0]:4.1f}{tag}")
# Self-consistent C_SP * dsy_N baseline & N=12 sensitivity (+Yao_Opt_165):
d_csp = build_embrittlement_data(sinq_base_fn=lambda d, t: C_M['SP'] * yo2020_ni_baseline('EUROFER97', d, t, 25.0), clamp_sinq=False)
r_csp = evaluate_ch2_dataset(d_csp)
print(f"    Self-consist C_SP*dsy_N (90.3/93.4)| MeanLO={r_csp['mean_lo']:4.1f} | YO24={r_csp['yo24_all']:4.1f} | In={r_csp['in_rmse']:4.1f} (cc={r_csp['cc_full']:4.0f}) | LitG={r_csp['lg_rmse']:4.1f} | ZL={r_csp['zl_rmse']:4.1f} C ({100*(1-(r_csp['zl_rmse']/r_csp['mean_lo'])**2):+5.1f}%) | SINQ={r_csp['zl_by_g']['SINQ'][0]:4.1f}")
d_n12 = build_embrittlement_data(add_opt165=True)
r_n12 = evaluate_ch2_dataset(d_n12)
print(f"    N=12 (+Yao_Opt_165 = +24.7 C)      | MeanLO={r_n12['mean_lo']:4.1f} | YO24={r_n12['yo24_all']:4.1f} | In={r_n12['in_rmse']:4.1f} (cc={r_n12['cc_full']:4.0f}) | LitG={r_n12['lg_rmse']:4.1f} | ZL={r_n12['zl_rmse']:4.1f} C ({100*(1-(r_n12['zl_rmse']/r_n12['mean_lo'])**2):+5.1f}%) | SINQ={r_n12['zl_by_g']['SINQ'][0]:4.1f}")

# --- Independent 165 C SINQ Fission-Baseline Temperature-Validity Perturbation ---
# FZKA 7371 Fig. 5-2 is a 300-330 C fit applied at 165 C (8.5 dpa); perturb ONLY
# the 165 C baseline by f_T(165) in [0.50, 1.50] while holding 305 C fixed at 77.3 C.
print("\n  Independent 165 C SINQ Baseline Temperature-Validity Audit (305 C baseline fixed at 77.3 C):")
b165_nom = sinq_sp_fission_baseline(8.5, 0.40)
b305_nom = sinq_sp_fission_baseline(15.8, 0.40)
z165_vals, c165_vals = [], []
for f_t165 in (0.50, 0.70, 0.85, 1.00, 1.15, 1.30, 1.50):
    b165_v = b165_nom * f_t165
    d_t165 = build_embrittlement_data(sinq_base_fn=lambda d, t, b1=b165_v, b3=b305_nom: b1 if t < 200.0 else b3, clamp_sinq=False)
    r_t165 = evaluate_ch2_dataset(d_t165)
    z165_vals.append(r_t165['zl_rmse'])
    c165_vals.append(r_t165['cc_full'])
    mse_r = 100.0 * (1.0 - (r_t165['zl_rmse'] / r_t165['mean_lo'])**2)
    print(f"    f_T(165)={f_t165:.2f} (b165={b165_v:4.1f} C -> Yao_165={60.0-b165_v:+5.1f} C) | MeanLO={r_t165['mean_lo']:4.1f} | In={r_t165['in_rmse']:4.1f} (cc={r_t165['cc_full']:3.0f}) | LitG={r_t165['lg_rmse']:4.1f} | ZL={r_t165['zl_rmse']:4.1f} C ({mse_r:+5.1f}%) | SINQ={r_t165['zl_by_g']['SINQ'][0]:4.1f}")
assert max(c165_vals) - min(c165_vals) < 2.0 and max(z165_vals) - min(z165_vals) < 1.5

# --- 4-Fold Identifiability & B10_th Flat-Cost Ridge Audit (2p Zero-Leakage LOSO-CV) ---
print("\n  4-Fold Identifiability & B10_th Flat-Cost Ridge Audit (1p Lit-gamma vs 2p Zero-Leakage LOSO):")
c_prof = np.linspace(300.0, 1400.0, 1101)
for ch2_g in ('Ni58_60', 'B10_th', 'B10_fast', 'SINQ'):
    kg = k_fold_ch1[ch2_g]
    tr2 = [r for r in EMBRITTLEMENT_DATA if r[1] != ch2_g]
    te2 = [r for r in EMBRITTLEMENT_DATA if r[1] == ch2_g]
    dTh_a = np.array([pred_unified_ch2(r, kg, 0.0, 5000.0) for r in tr2])
    mult_a = np.array([C_M[r[4]] / KAPPA_M[r[4]] for r in tr2])
    c1_a = np.array([c_eq_GB(r[8], r[2], r[5], r[6], r[7]) for r in tr2])
    c0_a = np.array([c_eq_GB(r[9], r[2], r[5], r[6], r[7]) for r in tr2])
    obs_a = np.array([r[12] for r in tr2])
    err_a = np.array([r[13] for r in tr2])
    gam_fix = 0.900 if ch2_g == 'SINQ' else gamma_henry
    costs_1p, costs_2p, gams_2p = np.empty_like(c_prof), np.empty_like(c_prof), np.empty_like(c_prof)
    for ii, cc in enumerate(c_prof):
        X = mult_a * (np.maximum(0.0, c1_a - cc) - np.maximum(0.0, c0_a - cc))
        Xw, Rw = X / err_a, (obs_a - dTh_a) / err_a
        den = float(np.sum(Xw * Xw))
        g_opt = float(np.clip(np.sum(Xw * Rw) / den, 0.30, 2.50)) if den > 1e-12 else 0.95
        costs_2p[ii] = float(np.sum(((dTh_a + g_opt * X - obs_a) / err_a)**2))
        gams_2p[ii] = g_opt
        costs_1p[ii] = float(np.sum(((dTh_a + gam_fix * X - obs_a) / err_a)**2))
    f1 = c_prof[costs_1p <= np.min(costs_1p) + 1e-4]
    f2_mask = costs_2p <= np.min(costs_2p) + 1e-4
    f2 = c_prof[f2_mask]
    assert (f1[-1] - f1[0]) <= 2.0  # 1p Lit-gamma uniquely identified on ALL 4 folds
    if ch2_g != 'B10_th':
        assert (f2[-1] - f2[0]) <= 2.0  # 2p uniquely identified on Ni58_60, B10_fast, SINQ
        print(f"    Fold {ch2_g:8s}: 1p UNIQUE (cc={f1[0]:.0f}) | 2p UNIQUE (cc={f2[0]:.0f}, gam={gams_2p[f2_mask][0]:.3f}, test={res_main['zl_by_g'][ch2_g][0]:.1f} C)")
    else:
        ceq_y = c_eq_GB(1370.0, 'SINQ', 305.0, 15.8, 16.0)
        g_phys_max = 3000.0 / ceq_y  # sig_IG(1630) >= 0 physical non-negativity bound
        ss_oth = sum(sum(1 for r in EMBRITTLEMENT_DATA if r[1] == og) * res_main['zl_by_g'][og][0]**2 for og in ('Ni58_60', 'B10_fast', 'SINQ'))
        rb_box, ra_box, rb_phys, ra_phys = [], [], [], []
        for cc_r, g_r in zip(f2, gams_2p[f2_mask]):
            ee = [pred_unified_ch2(r, kg, g_r, cc_r) - r[12] for r in te2]
            rb_v = float(np.sqrt(np.mean(np.array(ee)**2)))
            ra_v = float(np.sqrt((ss_oth + sum(x * x for x in ee)) / len(EMBRITTLEMENT_DATA)))
            rb_box.append(rb_v); ra_box.append(ra_v)
            if g_r <= g_phys_max:
                rb_phys.append(rb_v); ra_phys.append(ra_v)
        yo_b10 = res_main['zl_by_g']['B10_th'][1]
        assert max(rb_box) < yo_b10  # Beats Real YO-2024 EVERYWHERE along the entire exact flat ridge!
        print(f"    Fold {ch2_g:8s}: 1p UNIQUE (cc={f1[0]:.0f}) | 2p FLAT RIDGE (single high-He level 1630 appm above 707 appm):")
        print(f"      Physically non-negative sig_IG>=0 (gam<={g_phys_max:.3f}, cc in [{f2[0]:.0f},{f2[gams_2p[f2_mask]<=g_phys_max][-1]:.0f}]): B10_th in [{min(rb_phys):.1f}, {max(rb_phys):.1f}] C -> ZL in [{min(ra_phys):.1f}, {max(ra_phys):.1f}] C")
        print(f"      Full solver box (gam<=2.50, cc in [{f2[0]:.0f},{f2[-1]:.0f}]): B10_th in [{min(rb_box):.1f}, {max(rb_box):.1f}] C -> ZL in [{min(ra_box):.1f}, {max(ra_box):.1f}] C (beats YO24 {yo_b10:.1f} C everywhere)")

# --- Chen et al. (2020) 70 dpa Temperature & Matrix-Hardening Audit (Round-2 Request 3) ---
print("\n  Chen et al. (2020) 70 dpa Ni-F82H Audit (Request 3: T_irr 375 C -> 317 C & dsy_ref):")
fmob_375 = 1.0 / (1.0 + math.exp(-(375.0 - 200.0) / 25.0))
fmob_317 = 1.0 / (1.0 + math.exp(-(317.0 - 200.0) / 25.0))
ceq_375 = c_eq_GB(770.0, 'Ni58_HFIR', 375.0, 70.0, 45.0)
ceq_317 = c_eq_GB(770.0, 'Ni58_HFIR', 317.0, 70.0, 45.0)
print(f"    T_irr 375 -> 317 C: f_mob = {fmob_375:.4f} -> {fmob_317:.4f} | c_eq^GB(770 appm) = {ceq_375:.1f} -> {ceq_317:.1f} appm")
for label_c, cT, cdsy in [
    ("Old T_irr=375 C, dsy_ref=45.0 MPa (FZKA SINQ)", 375.0, 45.0),
    ("Corrected T_irr=317 C, dsy_ref=45.0 MPa [PRIMARY]", 317.0, 45.0),
    ("Corrected T_irr=317 C, dsy_ref=41.4 MPa (29/0.70)", 317.0, 29.0 / 0.70),
    ("Nominal 317 C dsy_ref=406.2 MPa (contradicts 60Ni +29C)", 317.0, yo2020_ni_baseline('F82H', 70.0, 317.0, 25.0)),
]:
    r_c = evaluate_ch2_dataset(build_embrittlement_data(chen_T=cT, chen_dsy=cdsy))
    print(f"    {label_c:55s}: In={r_c['in_rmse']:4.1f} (cc={r_c['cc_full']:3.0f}) | LitG={r_c['lg_rmse']:4.1f} | ZL={r_c['zl_rmse']:4.1f} C | YO24={r_c['yo24_all']:5.1f} C")
# Additional primary-source consistency checks: (a) pure 60Ni dT0q/0.70 across all 3 Chen rows,
# (b) test-temperature-to-RT scaling of SPICE/ARBOR sNref, (c) Dethloff Tbl A.2b mixed ARBOR2 sNref
d_chen_pure = [
    r[:10] + ({'Chen_JP27_300': 221.0 / 0.70, 'Chen_JP27_400': 0.0, 'Chen_JP29_70d': 29.0 / 0.70}[r[0]],) + r[11:]
    if r[0] in ('Chen_JP27_300', 'Chen_JP27_400', 'Chen_JP29_70d') else r for r in EMBRITTLEMENT_DATA
]
r_cp = evaluate_ch2_dataset(d_chen_pure)
print(f"    {'All 3 Chen rows pure 60Ni dT0q/0.70 (315.7/0/41.4 MPa)':55s}: In={r_cp['in_rmse']:4.1f} (cc={r_cp['cc_full']:3.0f}) | LitG={r_cp['lg_rmse']:4.1f} | ZL={r_cp['zl_rmse']:4.1f} C | YO24={r_cp['yo24_all']:5.1f} C")
t_sref = {'SPICE_250': 230.0, 'SPICE_350': 100.0, 'SPICE_405': 23.0, 'ARBOR1_330': 330.0, 'ARBOR2_330': 350.0}
d_rt_sref = [
    r[:10] + (r[10] / shear_modulus_ratio(t_sref[r[0]]),) + r[11:]
    if r[0] in t_sref else r for r in EMBRITTLEMENT_DATA
]
r_rts = evaluate_ch2_dataset(d_rt_sref)
print(f"    {'SPICE/ARBOR sNref scaled to 25 C via 1/mu_r(T_test)':55s}: In={r_rts['in_rmse']:4.1f} (cc={r_rts['cc_full']:3.0f}) | LitG={r_rts['lg_rmse']:4.1f} | ZL={r_rts['zl_rmse']:4.1f} C | YO24={r_rts['yo24_all']:5.1f} C")
d_ar2_deth = [
    r[:5] + (330.0,) + r[6:10] + (673.0, 55.2) + r[12:]
    if r[0] == 'ARBOR2_330' else r for r in EMBRITTLEMENT_DATA
]
r_ad = evaluate_ch2_dataset(d_ar2_deth)
print(f"    {'Dethloff Tbl A.2b mixed ARBOR2 (673.0 MPa, 330 C)':55s}: In={r_ad['in_rmse']:4.1f} (cc={r_ad['cc_full']:3.0f}) | LitG={r_ad['lg_rmse']:4.1f} | ZL={r_ad['zl_rmse']:4.1f} C | YO24={r_ad['yo24_all']:5.1f} C")

# Fast-Boron ARBOR Discrepancy Printout
p_ar1_uni = pred_unified_ch2([r for r in EMBRITTLEMENT_DATA if r[0] == 'ARBOR1_330'][0], k_fm_full, gamma_henry, c_crit_full)
p_ar2_uni = pred_unified_ch2([r for r in EMBRITTLEMENT_DATA if r[0] == 'ARBOR2_330'][0], k_fm_full, gamma_henry, c_crit_full)
p_ar1_yo  = pred_real_yo2024_ch2([r for r in EMBRITTLEMENT_DATA if r[0] == 'ARBOR1_330'][0])
p_ar2_yo  = pred_real_yo2024_ch2([r for r in EMBRITTLEMENT_DATA if r[0] == 'ARBOR2_330'][0])
print(f"\n  Fast-Boron ARBOR Discrepancy Audit:")
print(f"    ARBOR1 (obs +26.0 C): Our model = {p_ar1_uni:+.1f} C | Real YO-2024 K_Jc(T) = {0.0 if abs(p_ar1_yo) < 1e-9 else p_ar1_yo:+.1f} C")
print(f"    ARBOR2 (obs +48.0 C): Our model = {p_ar2_uni:+.1f} C | Real YO-2024 K_Jc(T) = {0.0 if abs(p_ar2_yo) < 1e-9 else p_ar2_yo:+.1f} C")

# Boron Partitioning Fraction f_B^GB Sensitivity (Corrected 6*R_alpha = 14.4 um)
print("\n  Boron Partitioning Fraction f_B^GB Sensitivity (Corrected 6*R_alpha = 14.4 um):")
for fB_t in (0.0, 0.25, 0.50, 1.0):
    r_fb = evaluate_ch2_dataset(EMBRITTLEMENT_DATA, f_B_GB=fB_t)
    sp250 = pred_unified_ch2([r for r in EMBRITTLEMENT_DATA if r[0] == 'SPICE_250'][0], k_fm_full, gamma_henry, r_fb['cc_full'], 0.2, 203.0, fB_t)
    ar2   = pred_unified_ch2([r for r in EMBRITTLEMENT_DATA if r[0] == 'ARBOR2_330'][0], k_fm_full, gamma_henry, r_fb['cc_full'], 0.2, 203.0, fB_t)
    print(f"    f_B={fB_t:.2f}: c_crit={r_fb['cc_full']:5.0f} | In-RMSE={r_fb['in_rmse']:5.1f} C | Zero-Leak LOSO={r_fb['zl_rmse']:5.1f} C | SPICE_250={sp250:5.1f} C | ARBOR2={ar2:4.1f} C")

# Leak-Free Intergranular (IG) Classification Benchmarks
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

ceq_wakai_250_f0 = c_eq_GB(331.0, 'B10_thermal', 250.0, 2.3, 55.0, f_B_GB=0.0)
ceq_wakai_300_f0 = c_eq_GB(331.0, 'B10_thermal', 300.0, 2.3, 55.0, f_B_GB=0.0)
ceq_wakai_250_f5 = c_eq_GB(331.0, 'B10_thermal', 250.0, 2.3, 55.0, f_B_GB=0.5)
ceq_wakai_300_f5 = c_eq_GB(331.0, 'B10_thermal', 300.0, 2.3, 55.0, f_B_GB=0.5)
print(f"    [NOTE] Wakai 2004 F82H+10B JMTR (331 appm, 250 C Sec 2 / 300 C Abst & Wakai 2005 Tbl 2, d_PAG=55um):")
print(f"           c_eqGB = {ceq_wakai_250_f0:.0f}/{ceq_wakai_300_f0:.0f} (fB=0) / {ceq_wakai_250_f5:.0f}/{ceq_wakai_300_f5:.0f} (fB=0.5) > c_crit;")
print("           ductile necking (RA 79%->70%) with true fracture-stress drop 2150->1200 MPa (not elastic brittle IG).")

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
# Joint hierarchical bootstrap (B=300, N_MC=2400) propagating Yao & Dai Eq. 1
# SINQ baseline correlation uncertainty alpha_SP in [0.30, 0.50] alongside all
# model nuisance parameters (f_B_GB=0.0, f_burst=1.0).
rng = np.random.default_rng(20261115)
N_BOOT = 300
N_MC = 2400

ch1_by_g = {g: [r for r in HARDENING_DATA if r[1] == g] for g in groups_ch1}

b_S   = rng.uniform(0.10, 0.35, size=N_BOOT)
b_su  = rng.uniform(170.0, 240.0, size=N_BOOT)
b_Tv  = rng.uniform(180.0, 220.0, size=N_BOOT)
b_eta = rng.uniform(8.0, 25.0, size=N_BOOT)
b_Ds  = rng.uniform(4.5, 8.1, size=N_BOOT)
b_gam = rng.uniform(0.85, 1.10, size=N_BOOT)
b_asp = rng.uniform(0.30, 0.50, size=N_BOOT)  # Yao & Dai 2021 Eq. 1 SP-to-CVN range
k_boots = np.empty(N_BOOT)
cc_boots = np.empty(N_BOOT)
cc_boots_fixed_asp = np.empty(N_BOOT)

ch2_fixed_by_g = {g: [r for r in EMBRITTLEMENT_DATA if r[1] == g] for g in ('Ni58_60', 'B10_th', 'B10_fast', 'SINQ')}

for b in range(N_BOOT):
    b1 = []
    for g, lst in ch1_by_g.items():
        idx = rng.integers(0, len(lst), size=len(lst))
        b1.extend(lst[i] for i in idx)
    emb_b = build_embrittlement_data(sinq_base_fn=lambda d, t, av=b_asp[b]: sinq_sp_fission_baseline(d, av), clamp_sinq=False)
    ch2_b_by_g = {g: [r for r in emb_b if r[1] == g] for g in ('Ni58_60', 'B10_th', 'B10_fast', 'SINQ')}
    b2, b2_fix = [], []
    for g in ('Ni58_60', 'B10_th', 'B10_fast', 'SINQ'):
        lst = ch2_b_by_g[g]
        lst_fix = ch2_fixed_by_g[g]
        idx = rng.integers(0, len(lst), size=len(lst))
        b2.extend(lst[i] for i in idx)
        b2_fix.extend(lst_fix[i] for i in idx)
    kb = fit_ch1_k(b1, b_S[b], b_su[b], b_Tv[b])
    rb = least_squares(
        lambda x: np.array([
            (pred_unified_ch2(r, kb, b_gam[b], x[0], b_S[b], b_su[b], 0.0, b_eta[b], b_Ds[b], b_Tv[b]) - r[12]) / r[13]
            for r in b2
        ]),
        [700.0], bounds=([350.0], [1200.0])
    )
    rb_fix = least_squares(
        lambda x: np.array([
            (pred_unified_ch2(r, kb, b_gam[b], x[0], b_S[b], b_su[b], 0.0, b_eta[b], b_Ds[b], b_Tv[b]) - r[12]) / r[13]
            for r in b2_fix
        ]),
        [700.0], bounds=([350.0], [1200.0])
    )
    k_boots[b] = kb
    cc_boots[b] = float(rb.x[0])
    cc_boots_fixed_asp[b] = float(rb_fix.x[0])

print(f"  Joint Hierarchical Bootstrap (B={N_BOOT}, f_B=0, f_burst=1, alpha_SP in [0.30, 0.50]):")
print(f"    k_He(FM) = {np.median(k_boots):.2f} [{np.percentile(k_boots,5):.2f}, {np.percentile(k_boots,95):.2f}] MPa/sqrt(appm)")
print(f"    c_crit   = {np.median(cc_boots):.0f} [{np.percentile(cc_boots,5):.0f}, {np.percentile(cc_boots,95):.0f}] appm eq.GB  (fixed alpha_SP=0.40: {np.median(cc_boots_fixed_asp):.0f} [{np.percentile(cc_boots_fixed_asp,5):.0f}, {np.percentile(cc_boots_fixed_asp,95):.0f}])")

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


def _K_kin_fus_vec(D_end, eta_s, D_s):
    """Exact vectorized equivalent of K_kin('fusion', D_end, eta_s, D_s) over N_MC draws."""
    D_end = np.asarray(D_end, dtype=float)
    km_inf = np.sqrt(1.0 + eta_s)
    # Split [0, 2] + [2, D_end] when D_end > 2.0, else [0, D_end]
    gt2 = D_end > 2.0
    # Segment 1: [0, min(D_end, 2.0)]
    b1 = np.where(gt2, 2.0, D_end)
    D1 = 0.5 * b1[:, None] * (_GL_X[None, :] + 1.0)
    w1 = 0.5 * b1[:, None] * _GL_W[None, :]
    n1 = np.sum(w1 * km_inf[:, None] / np.sqrt(1.0 + eta_s[:, None] * (1.0 - np.exp(-D1 / D_s[:, None]))), axis=1)
    # Segment 2: [2.0, D_end] where D_end > 2.0
    b2 = np.where(gt2, D_end - 2.0, 0.0)
    D2 = 2.0 + 0.5 * b2[:, None] * (_GL_X[None, :] + 1.0)
    w2 = 0.5 * b2[:, None] * _GL_W[None, :]
    n2 = np.sum(w2 * km_inf[:, None] / np.sqrt(1.0 + eta_s[:, None] * (1.0 - np.exp(-D2 / D_s[:, None]))), axis=1)
    return (n1 + np.where(gt2, n2, 0.0)) / np.maximum(D_end, 1e-15)


def _yo2020_ni_vec(is_E, dpa, Ti, Tt):
    """Exact vectorized equivalent of yo2020_ni_baseline for EUROFER97/F82H mix."""
    dpa = np.asarray(dpa, dtype=float)
    dpa0 = np.where(is_E, 4.5, 8.1)
    dsys = np.where(is_E, 437.0, 424.1)
    dpap = np.where(is_E, 10.1, 25.1)
    cyp  = np.where(is_E, 19.4, 8.5)
    base300 = dsys * np.sqrt(1.0 - np.exp(-dpa / dpa0)) + np.where(dpa > dpap, cyp * (np.sqrt(np.maximum(dpa, dpap)) - np.sqrt(dpap)), 0.0)
    if Ti <= 310.0:
        fT = 1.0 + 0.0005 * (300.0 - Ti)
    elif Ti < 430.0:
        fT = max(0.0, (1.0 - (Ti - 310.0) / 120.0) ** 1.8)
    else:
        fT = 0.0
    return np.maximum(0.0, base300 * fT * shear_modulus_ratio(Tt))


def _invert_fm_sN_vec(dsy_ref, S, sig_u):
    """Exact vectorized inversion of fm_superpos(sN, 0.0, S, sig_u) == dsy_ref."""
    lo = np.zeros_like(dsy_ref, dtype=float)
    hi = dsy_ref + 2.0 * sig_u + 1500.0
    for _ in range(64):
        mid = 0.5 * (lo + hi)
        val = S * mid + (1.0 - S) * (np.sqrt(mid * mid + sig_u * sig_u) - sig_u)
        lo = np.where(val < dsy_ref, mid, lo)
        hi = np.where(val < dsy_ref, hi, mid)
    return np.where(dsy_ref <= 0.0, 0.0, 0.5 * (lo + hi))


def _fm_superpos_vec(sN, sHe, S, sig_u):
    s2 = sN * sN + sHe * sHe
    return S * np.sqrt(s2) + (1.0 - S) * (np.sqrt(s2 + sig_u * sig_u) - sig_u)


mc_is_E = (np.arange(N_MC) % 2 == 0)
mc_Kr = _K_kin_fus_vec(np.full(N_MC, 50.0), mc_eta, mc_Ds)

print("\n  --- Table 1: Model-Conditional 14 MeV Fusion Bounds at r = 10 appm He/dpa (median [5th, 95th pct]) ---")
print(f"  {'T_irr':>5s} | {'dpa':>4s} | {'c_He':>5s} | {'dsy_He@Tirr (MPa)':>19s} | {'dDBTT_He CVN (C)':>19s} | {'dT0_He MC (C)':>19s} | {'Tot dT0 MC (C)':>16s}")

fusion_table = {}
for Ti in (250.0, 300.0, 350.0, 400.0, 450.0):
    mu_Ti = shear_modulus_ratio(Ti)
    f_mob_v = 1.0 / (1.0 + np.exp(-(Ti - mc_Tv) / 25.0))
    f_coars_v = np.exp(-mc_qcoars * max(0.0, Ti - 350.0) / 100.0)
    for dpa in (20.0, 40.0, 60.0, 80.0, 100.0):
        c_He = 10.0 * dpa
        dsy_N_Ti = _yo2020_ni_vec(mc_is_E, dpa, Ti, Ti)
        dsy_N_RT = _yo2020_ni_vec(mc_is_E, dpa, Ti, 25.0)
        sHe_RT = mc_k * f_mob_v * f_coars_v * math.sqrt(c_He)
        sHe_Ti = sHe_RT * mu_Ti
        sN_Ti = _invert_fm_sN_vec(dsy_N_Ti, mc_S, mc_su)
        sN_RT = _invert_fm_sN_vec(dsy_N_RT, mc_S, mc_su)
        dsy_arr = _fm_superpos_vec(sN_Ti, sHe_Ti, mc_S, mc_su) - dsy_N_Ti
        dsy_He_RT = _fm_superpos_vec(sN_RT, sHe_RT, mc_S, mc_su) - dsy_N_RT
        K_f = _K_kin_fus_vec(np.full(N_MC, dpa), mc_eta, mc_Ds)
        ceq = c_He * (K_f / mc_Kr) * f_mob_v
        dsig_IG = mc_gam * np.maximum(0.0, ceq - mc_cc)
        dcvn_arr = mc_Ccvn * dsy_He_RT + (mc_Ccvn / mc_kcvn) * dsig_IG
        dmc_arr  = mc_Cmc  * dsy_He_RT + (mc_Cmc  / mc_kmc)  * dsig_IG
        tot_mc_arr = mc_Cmc * dsy_N_RT + dmc_arr
        pct = lambda a: (float(np.median(a)), float(np.percentile(a, 5)), float(np.percentile(a, 95)))
        sm, sl, sh = pct(dsy_arr)
        cm, cl, ch = pct(dcvn_arr)
        mm, ml, mh = pct(dmc_arr)
        tm, tl, th = pct(tot_mc_arr)
        fusion_table[(Ti, dpa)] = (sm, sl, sh, cm, cl, ch, mm, ml, mh, tm, tl, th)
        print(f"  {Ti:5.0f} | {dpa:4.0f} | {c_He:5.0f} | {sm:4.0f} [{sl:4.0f}, {sh:4.0f}]   | {cm:4.0f} [{cl:4.0f}, {ch:4.0f}]   | {mm:4.0f} [{ml:4.0f}, {mh:4.0f}]   | {tm:4.0f} [{tl:3.0f},{th:3.0f}]")

print("\n  --- Table 2: Direct He/dpa = 10 Total dT_0 Comparison — Our Model vs OSTI 2483644 Report 26 ---")
print(f"  {'T_irr':>5s} | {'dpa':>4s} | {'Our Tot dT0 [5,95]':>20s} | {'YO-2024 R26 K_Jc(T)':>19s} | {'Diff (Ours - YO24)':>18s}")
for Ti in (300.0, 350.0, 400.0, 450.0):
    for dpa in (20.0, 40.0, 60.0, 80.0, 100.0):
        tm, tl, th = fusion_table[(Ti, dpa)][9:12]
        tyo = yo24_r26_fig12[(Ti, dpa)]
        print(f"  {Ti:5.0f} | {dpa:4.0f} | {tm:4.0f} [{tl:3.0f}, {th:3.0f}] C    | {tyo:7.0f} C           | {tm - tyo:+7.0f} C")

print("\n  --- 400 C Embrittlement Window (MC median [5th, 95th] dpa at Total dT_0 = 300 C, He/dpa = 10) ---")
dpa300_summary = {}
for Ti in (300.0, 350.0, 400.0, 450.0):
    f_mob_v = 1.0 / (1.0 + np.exp(-(Ti - mc_Tv) / 25.0))
    f_coars_v = np.exp(-mc_qcoars * max(0.0, Ti - 350.0) / 100.0)
    lo = np.full(N_MC, 0.2)
    hi = np.full(N_MC, 260.0)
    for _ in range(24):
        mid = 0.5 * (lo + hi)
        c_He = 10.0 * mid
        dsy_N = _yo2020_ni_vec(mc_is_E, mid, Ti, 25.0)
        sN = _invert_fm_sN_vec(dsy_N, mc_S, mc_su)
        sHe = mc_k * f_mob_v * f_coars_v * np.sqrt(c_He)
        dsy_He = _fm_superpos_vec(sN, sHe, mc_S, mc_su) - dsy_N
        ceq = c_He * (_K_kin_fus_vec(mid, mc_eta, mc_Ds) / mc_Kr) * f_mob_v
        tot = mc_Cmc * (dsy_N + dsy_He) + (mc_Cmc / mc_kmc) * mc_gam * np.maximum(0.0, ceq - mc_cc)
        lo = np.where(tot < 300.0, mid, lo)
        hi = np.where(tot < 300.0, hi, mid)
    dpa_arr = 0.5 * (lo + hi)
    dm, dl, dh = float(np.median(dpa_arr)), float(np.percentile(dpa_arr, 5)), float(np.percentile(dpa_arr, 95))
    dpa300_summary[Ti] = (dm, dl, dh)
    print(f"    T_irr={Ti:3.0f} C: Our model dpa@300C = {dm:5.1f} [{dl:5.1f}, {dh:5.1f}] dpa | Reconstructed YO-2024 R26 = {yo24_r26_fig14[Ti]:5.1f} dpa (R26 Fig 14: ~{ {300:7,350:69,400:99,450:107}[int(Ti)] } dpa)")
assert dpa300_summary[300.0][0] < dpa300_summary[350.0][0] < dpa300_summary[400.0][0] < dpa300_summary[450.0][0]

print("\n  --- Table 3: Fusion-Spectrum Ratio Sensitivity (r = 12 appm He/dpa) ---")
for Ti in (300.0, 350.0, 400.0):
    mu_Ti = shear_modulus_ratio(Ti)
    f_mob_v = 1.0 / (1.0 + np.exp(-(Ti - mc_Tv) / 25.0))
    f_coars_v = np.exp(-mc_qcoars * max(0.0, Ti - 350.0) / 100.0)
    for dpa in (30.0, 50.0, 70.0):
        c12 = 12.0 * dpa
        dsy_N_Ti = _yo2020_ni_vec(mc_is_E, dpa, Ti, Ti)
        dsy_N_RT = _yo2020_ni_vec(mc_is_E, dpa, Ti, 25.0)
        sHe_RT = mc_k * f_mob_v * f_coars_v * math.sqrt(c12)
        sHe_Ti = sHe_RT * mu_Ti
        sN_Ti = _invert_fm_sN_vec(dsy_N_Ti, mc_S, mc_su)
        sN_RT = _invert_fm_sN_vec(dsy_N_RT, mc_S, mc_su)
        dsy12 = _fm_superpos_vec(sN_Ti, sHe_Ti, mc_S, mc_su) - dsy_N_Ti
        dsy_RT = _fm_superpos_vec(sN_RT, sHe_RT, mc_S, mc_su) - dsy_N_RT
        ceq = c12 * (_K_kin_fus_vec(np.full(N_MC, dpa), mc_eta, mc_Ds) / mc_Kr) * f_mob_v
        dmc12 = mc_Cmc * dsy_RT + (mc_Cmc / mc_kmc) * mc_gam * np.maximum(0.0, ceq - mc_cc)
        print(f"    T_irr={Ti:3.0f} C, {dpa:2.0f} dpa ({c12:3.0f} appm): dsy_He = {np.median(dsy12):4.0f} [{np.percentile(dsy12,5):3.0f}, {np.percentile(dsy12,95):3.0f}] MPa | "
              f"dT0_He = {np.median(dmc12):4.0f} [{np.percentile(dmc12,5):3.0f}, {np.percentile(dmc12,95):3.0f}] C")

print("\n  --- Table 4: Two Model-Conditional Critical Helium Thresholds (r = 10 appm/dpa) ---")
thresh_summary = {}
for Ti in (200.0, 250.0, 300.0, 350.0, 400.0, 450.0):
    mu_Ti = shear_modulus_ratio(Ti)
    f_mob_v = 1.0 / (1.0 + np.exp(-(Ti - mc_Tv) / 25.0))
    f_coars_v = np.exp(-mc_qcoars * max(0.0, Ti - 350.0) / 100.0)
    lo = np.full(N_MC, 1.0)
    hi = np.full(N_MC, 8000.0)
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        dsy_N = _yo2020_ni_vec(mc_is_E, mid / 10.0, Ti, Ti)
        sN = _invert_fm_sN_vec(dsy_N, mc_S, mc_su)
        sHe = mc_k * mu_Ti * f_mob_v * f_coars_v * np.sqrt(mid)
        cond = (_fm_superpos_vec(sN, sHe, mc_S, mc_su) - dsy_N) < 50.0
        lo = np.where(cond, mid, lo)
        hi = np.where(cond, hi, mid)
    cH_arr = 0.5 * (lo + hi)
    lo = np.full(N_MC, 10.0)
    hi = np.full(N_MC, 4000.0)
    for _ in range(28):
        mid = 0.5 * (lo + hi)
        cond = (mid * (_K_kin_fus_vec(mid / 10.0, mc_eta, mc_Ds) / mc_Kr) * f_mob_v) < mc_cc
        lo = np.where(cond, mid, lo)
        hi = np.where(cond, hi, mid)
    cIG_arr = 0.5 * (lo + hi)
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
