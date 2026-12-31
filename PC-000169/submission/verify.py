#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons problem PC-000169 (PC-169):
"Is the 125 GeV Higgs boson elementary or composite?" (Revision 1 of issue #12576)

Verifies all four strictly new theorems (100% disjoint from earlier submission #11249):
  Theorem 1: Ground-state Weinberg sum-rule diagnostics and CONDITIONAL spectral-positivity
             multi-pole / Stieltjes-Markov convex-duality bounds on continuum-chiral Sp(4)
             N_f=2 lattice spectra (arXiv:1909.12662v3 Sec. 6.2; arXiv:2606.14546v1 Tables 5 & 12),
             using strictly theory-intrinsic spectral gaps.
  Theorem 2: Exact 4x4 SU(4)/Sp(4) & 5x5 SU(5)/SO(5) canonical f_EW/f_PS dictionary,
             resolution of the sqrt(2) KSRF convention slip between arXiv:1602.06559
             and arXiv:2012.09761v2, collapse of the free (g_*, f) EFT plane onto
             ab initio 1D lattice UV trajectories (with matched W_0=0.35 Sp(4) quenched
             chiral chimera ratios, corrected SU(4) (1/2,0) top partner, and full s_0
             sensitivity bands), and 2026 multi-probe spectrum floors.
  Theorem 3: Exact 1-loop top-partner Coleman-Weinberg potentials derived directly for the
             actual UV cosets SU(5)/SO(5) (5_L + 5bar_R -> Lambda_CB(1/2,0)) and
             SU(4)/Sp(4) (15_adj = 10(Sigma_CB) + 5(Lambda_CB) Subcases 1B-i & 1B-ii;
             6_A = 5(Lambda_CB) + 1(unmeasured M_1)), verified from exact 4x4/5x5 CCWZ
             matrices and exact 1-level & 3-site (2-level) Schur complements.
  Theorem 4: Analyticity, perturbative unitarity, and unitary h+sigma UV-matching audit
             of CMS July 2026 off-shell Higgs compositeness (arXiv:2607.23352v3 Eq. 4),
             plus the 2026 2D Riemannian scalar-manifold curvature plane (K_pi v^2, K_H v^2)
             (arXiv:2608.07332v1, arXiv:2602.23991v3, arXiv:2604.24531v2) and exact
             true 2->n & multi-particle Pbar->n inelastic unitarity separation between
             linear SMEFT and non-linear HEFT (arXiv:2512.13612v2 Eqs. 37-50).

Dependencies: Python 3 standard library, numpy, scipy ONLY. Offline, deterministic.
"""

from fractions import Fraction
from math import factorial
import time
import numpy as np
from scipy.integrate import quad
from scipy.linalg import expm
from scipy.optimize import brentq, linprog, minimize


def check(cond, msg):
    """Explicit runtime assertion that executes even under python3 -O."""
    if not cond:
        raise AssertionError(f"VERIFICATION FAILED: {msg}")


# =============================================================================
# FUNDAMENTAL SM & 2026 EXPERIMENTAL INPUTS (VERBATIM FROM PRIMARY SOURCES)
# =============================================================================
# PDG 2026 (rpp2026-rev-standard-model.pdf, pp. 20-23 & Table 10.8 p. 43):
V_EW = 246.21965        # GeV (from G_F = 1.1663788e-5 GeV^-2)
M_H = 125.13            # GeV (PDG 2026 Eq. 10.34: 125.13 +/- 0.11)
M_T_POLE = 172.60       # GeV (PDG 2026 Eq. 10.37: 172.60 +/- 0.27)
M_T_MSBAR_MT = 162.5    # GeV (MS-bar top mass at mu = m_t)
ALPHA_S_MT = 0.1076     # 6-flavor alpha_s(m_t) from alpha_s(m_Z) = 0.1180
M_W = 80.3625           # GeV (PDG 2026: 80.3625 +/- 0.0077)
M_Z = 91.1879           # GeV (PDG 2026: 91.1879 +/- 0.0020)
SW2 = 0.23122           # PDG 2026 s_hat_Z^2 = 0.23122
CW2 = 1.0 - SW2
G_EW = 2.0 * M_W / V_EW

# PDG 2026 Table 10.8 (U = 0 oblique fit):
S_OBS, SIG_S = 0.008, 0.071
T_OBS, SIG_T = 0.021, 0.055
RHO_ST = 0.92
COV_ST = np.array([[SIG_S**2, RHO_ST * SIG_S * SIG_T],
                   [RHO_ST * SIG_S * SIG_T, SIG_T**2]])
INV_ST = np.linalg.inv(COV_ST)

# ATLAS Run 2 single-Higgs combination (arXiv:2608.07332v1 Sec. 6.1, Fig. 6):
KV_OBS, KV_ERR_HI, KV_ERR_LO = 1.002, 0.027, 0.026

# ATLAS+CMS Run 2 HH combination (arXiv:2602.23991v3, PRL 137 (2026) 131803):
K2V_HH_OBS, K2V_HH_HI, K2V_HH_LO = 1.02, 0.14, 0.15   # 95% CL: 0.73 < k2V < 1.30
KLAM_95_LO, KLAM_95_HI = -0.71, 6.10                  # 95% CL: -0.71 < k_lam < 6.1

# CMS Run 2 VBS VVH (arXiv:2604.24531v2):
# 0.40 < k2V < 1.60 => 1.00 +/- 0.3061 (1.96 sigma = 0.60)
# 0.17 < k2W < 1.84 => 1.005 +/- 0.4260; -0.37 < k2Z < 2.38 => 1.005 +/- 0.7015
K2V_VBS_OBS, K2V_VBS_SIG = 1.00, 0.60 / 1.959964
K2W_VBS_SIG = 0.835 / 1.959964
K2Z_VBS_SIG = 1.375 / 1.959964

# CMS Run 2+3 EXO-25-001 (arXiv:2610.04782v1 Table 2):
W_95_EXO_ALONE = 1.6e-4      # standalone 1D 95% CL upper edge
W_95_EXO_COMB = 4.979e-5     # combined with Run 2 W'->lv prior, W >= 0 (from #11249)

# ATLAS May 2026 pair-produced VLQ T -> Ht (arXiv:2605.28538v1):
MT_VLQ_SINGLET = 1400.0      # GeV
MT_VLQ_DOUBLET = 1560.0      # GeV
MT_VLQ_100HT = 1660.0        # GeV

# Burdman et al. March 2026 radial mode sigma -> hh (arXiv:2603.25882v2):
MSIG_RUN2_LO = 930.0         # GeV (2-sigma lower edge)
MSIG_HLLHC_LO = 1800.0       # GeV (HL-LHC lower edge)

# CMS July 2026 off-shell Higgs compositeness (arXiv:2607.23352v3 Sec. 7, Eq. (4), Table 1):
LAM_H_CMS_OFF_95 = 310.0     # GeV (off-shell only 95% CL)
LAM_H_CMS_COMB_95 = 870.0    # GeV (on+off-shell 95% CL)
LAM_H_CMS_COMB_68 = 1720.0   # GeV (on+off-shell 68% CL)

# 1-sided 95% CL chi^2 threshold (half-chi^2_1) and 2-sided 95% CL threshold:
DC2_95_1SIDED = 2.705543454095404
DC2_95_2SIDED = 3.841458820694124


def mt_msbar_run(mu):
    """1-loop 6-flavor QCD running top mass m_t(mu) in MS-bar."""
    a_mu = ALPHA_S_MT / (1.0 + (7.0 / (2.0 * np.pi)) * ALPHA_S_MT * np.log(mu / M_T_POLE))
    return M_T_MSBAR_MT * (a_mu / ALPHA_S_MT) ** (4.0 / 7.0)


def chi2_stu_u0(S_th, T_th):
    d = np.array([S_th - S_OBS, T_th - T_OBS])
    return float(d @ INV_ST @ d)


def chi2_k2v_comb(k2v):
    s_hh = K2V_HH_LO if k2v < K2V_HH_OBS else K2V_HH_HI
    return ((k2v - K2V_HH_OBS) / s_hh) ** 2 + ((k2v - K2V_VBS_OBS) / K2V_VBS_SIG) ** 2


def chi2_higgs_pngb(xi):
    kV = np.sqrt(1.0 - xi)
    k2V = 1.0 - 2.0 * xi
    s_kv = KV_ERR_LO if kV < KV_OBS else KV_ERR_HI
    return ((kV - KV_OBS) / s_kv) ** 2 + chi2_k2v_comb(k2V)


# =============================================================================
# THEOREM 1: CONDITIONAL WEINBERG SUM-RULE SPECTRAL BOUNDS ON Sp(4) N_f=2
# =============================================================================
def run_theorem_1():
    print("=" * 78)
    print("THEOREM 1: CONDITIONAL WSR SPECTRAL-POSITIVITY BOUNDS ON Sp(4) N_f=2")
    print("=" * 78)

    # Continuum & chiral limit data (units of gradient flow scale w_0):
    # - 1909.12662v3 Table 10 (W_0 = 0.35; Sec. 6.2 found ground-state WSR inconclusive)
    # - 2606.14546v1 Table 5 (W_0 = 0.28125; O(a, a^2) ansatz, statistical fit errors only)
    # - 2606.14546v1 Table 12 (W_0 = 0.28125; Appendix B.3, with O(a m_PS^2) cross term)
    cont_data = {
        "TELOS_2019_1909.12662": (
            0.400, np.hypot(0.016, 0.010),
            1.070, np.hypot(0.190, 0.080),
            0.00617, np.hypot(0.00028, 0.00036),
            0.0291, np.hypot(0.0018, 0.0011),
            0.0390, np.hypot(0.0070, 0.0020),
        ),
        "TELOS_2026_2606.14546_Tab5": (
            0.315, 0.012,
            0.758, 0.055,
            0.00533, 0.00035,
            0.0196, 0.0014,
            0.0397, 0.0076,
        ),
        "TELOS_2026_2606.14546_Tab12": (
            0.320, 0.017,
            0.776, 0.066,
            0.00561, 0.00034,
            0.0198, 0.0016,
            0.0381, 0.0073,
        ),
    }

    rng = np.random.default_rng(20261228)
    N_MC = 150000
    res_t1 = {}

    for label, (mV2, smV2, mA2, smA2, fP2, sfP2, fV2, sfV2, fA2, sfA2) in cont_data.items():
        s0 = 4.0 * np.pi * (fV2 / mV2 - fA2 / mA2)
        s1 = 1.0 - (fA2 + fP2) / fV2
        s2 = 1.0 - (mA2 * fA2) / (mV2 * fV2)

        sig_s0 = 4.0 * np.pi * np.sqrt(
            (sfV2 / mV2) ** 2 + (fV2 * smV2 / mV2**2) ** 2
            + (sfA2 / mA2) ** 2 + (fA2 * smA2 / mA2**2) ** 2
        )
        sig_s1 = np.sqrt((sfA2 / fV2) ** 2 + (sfP2 / fV2) ** 2 + ((fA2 + fP2) * sfV2 / fV2**2) ** 2)
        R2 = (mA2 * fA2) / (mV2 * fV2)
        sig_s2 = R2 * np.sqrt((smA2 / mA2) ** 2 + (sfA2 / fA2) ** 2 + (smV2 / mV2) ** 2 + (sfV2 / fV2) ** 2)

        rV1_3p = np.sqrt(s2 / s1)
        ds0_3p = 4.0 * np.pi * (fV2 / mV2) * (s1**2 / abs(s2))
        s0_3p = s0 + ds0_3p

        # 4-pole algebraic identity verification at intrinsic benchmark (rV1=1.80, rA1=2.20):
        # Exact cancellation of (rA1^2 - rV1^2) in ds0^(V1, A1)
        rV1_t, rA1_t = 1.80, 2.20
        fV1_sq = fV2 * ((-s1) * rA1_t**2 - (-s2)) / (rA1_t**2 - rV1_t**2)
        fA1_sq = fV2 * ((-s1) * rV1_t**2 - (-s2)) / (rA1_t**2 - rV1_t**2)
        ds0_direct = 4.0 * np.pi * (fV1_sq / (rV1_t**2 * mV2) - fA1_sq / (rA1_t**2 * mV2))
        ds0_closed = 4.0 * np.pi * (fV2 / mV2) * ((-s1) * (rV1_t**2 + rA1_t**2) - (-s2)) / (rV1_t**2 * rA1_t**2)
        check(abs(ds0_direct - ds0_closed) < 1e-14, "4-pole (rA1^2 - rV1^2) cancellation identity")
        s0_4p = s0 + ds0_closed

        # Exact variance-cancellation derivative identity (conditional on eta = 0):
        # d(s0_3p)/d(fA2) = -(4*pi / mA2) * (1 - mA2 / (rV1_3p^2 * mV2))^2
        def s0_3p_fn(x_fA2):
            d1_x = x_fA2 + fP2 - fV2
            d2_x = mA2 * x_fA2 - mV2 * fV2
            return 4.0 * np.pi * (fV2 / mV2 - x_fA2 / mA2 + d1_x**2 / d2_x)

        eps = 1e-7
        deriv_fd = (s0_3p_fn(fA2 + eps) - s0_3p_fn(fA2 - eps)) / (2.0 * eps)
        mV1_sq = (s2 / s1) * mV2
        deriv_exact = -(4.0 * np.pi / mA2) * (1.0 - mA2 / mV1_sq) ** 2
        check(abs(deriv_fd - deriv_exact) / abs(deriv_exact) < 1e-8, f"d(s0_3p)/d(fA^2) identity for {label}")
        var_suppression = (1.0 - mA2 / mV1_sq) ** 2

        # Monte Carlo propagation (independent Gaussian inputs truncated to positive domain)
        XmV2 = rng.normal(mV2, smV2, N_MC)
        XmA2 = rng.normal(mA2, smA2, N_MC)
        XfP2 = rng.normal(fP2, sfP2, N_MC)
        XfV2 = rng.normal(fV2, sfV2, N_MC)
        XfA2 = rng.normal(fA2, sfA2, N_MC)
        pos = (XmV2 > 0) & (XmA2 > 0) & (XfP2 > 0) & (XfV2 > 0) & (XfA2 > 0)
        XmV2, XmA2, XfP2, XfV2, XfA2 = XmV2[pos], XmA2[pos], XfP2[pos], XfV2[pos], XfA2[pos]
        S0m = 4.0 * np.pi * (XfV2 / XmV2 - XfA2 / XmA2)
        S1m = 1.0 - (XfA2 + XfP2) / XfV2
        S2m = 1.0 - (XmA2 * XfA2) / (XmV2 * XfV2)
        ok = (S1m < 0) & (S2m < 0)
        RV1m = np.sqrt(S2m[ok] / S1m[ok])
        S0w_m = S0m[ok] + 4.0 * np.pi * (XfV2[ok] / XmV2[ok]) * (S1m[ok] ** 2 / np.abs(S2m[ok]))
        S04_m = S0m + 4.0 * np.pi * (XfV2 / XmV2) * ((-S1m) * (rV1_t**2 + rA1_t**2) - (-S2m)) / (rV1_t**2 * rA1_t**2)

        mV_fPS = np.sqrt(mV2 / fP2)
        smV_fPS = np.std(np.sqrt(XmV2 / XfP2))
        g_ksrf = mV_fPS / np.sqrt(2.0)
        sg_ksrf = smV_fPS / np.sqrt(2.0)
        mAV_fPS = np.sqrt(mA2 / fP2)
        smAV_fPS = np.std(np.sqrt(XmA2 / XfP2))
        fV_fPS = np.sqrt(fV2 / fP2)
        sfV_fPS = np.std(np.sqrt(XfV2 / XfP2))

        res_t1[label] = {
            "s0": s0, "sig_s0": sig_s0, "s1": s1, "sig_s1": sig_s1, "s2": s2, "sig_s2": sig_s2,
            "rV1_3p": rV1_3p, "rV1_lo": np.percentile(RV1m, 16), "rV1_hi": np.percentile(RV1m, 84),
            "s0_3p": s0_3p, "sig_s0_3p": np.std(S0w_m), "s0_4p": s0_4p, "sig_s0_4p": np.std(S04_m),
            "mV_fPS": mV_fPS, "smV_fPS": smV_fPS, "g_ksrf": g_ksrf, "sg_ksrf": sg_ksrf,
            "mAV_fPS": mAV_fPS, "smAV_fPS": smAV_fPS, "fV_fPS": fV_fPS, "sfV_fPS": sfV_fPS,
            "var_supp": var_suppression, "prob_neg": np.mean(ok),
        }

        print(f"\n[{label}]")
        print(f"  mV/fPS = {mV_fPS:.3f}({int(round(smV_fPS*1e3)):d}) | g_KSRF = {g_ksrf:.3f}({int(round(sg_ksrf*1e3)):d}) | mAV/fPS = {mAV_fPS:.3f}({int(round(smAV_fPS*1e3)):d}) | fV/fPS = {fV_fPS:.3f}({int(round(sfV_fPS*1e3)):d})")
        print(f"  s0^(0) = {s0:.4f} +/- {sig_s0:.4f} | s1 = {s1:.4f} +/- {sig_s1:.4f} ({abs(s1)/sig_s1:.2f} sigma) | s2 = {s2:.4f} +/- {sig_s2:.4f} ({abs(s2)/sig_s2:.2f} sigma)")
        print(f"  P(s1<0 & s2<0) = {np.mean(ok)*100:.2f}% | Conditional 3-pole (eta=0) mV1/mV0 = {rV1_3p:.4f} (16-84% [{np.percentile(RV1m,16):.4f}, {np.percentile(RV1m,84):.4f}])")
        print(f"  Conditional (eta=0) fA^2 sensitivity factor (1 - mA^2/mV1^2)^2 = {var_suppression:.4f} ({1.0/var_suppression:.1f}x reduction)")
        print(f"  Conditional s0 (3-pole, eta=0) = {s0_3p:.4f} +/- {np.std(S0w_m):.4f} | (4-pole 1.80,2.20) = {s0_4p:.4f} +/- {np.std(S04_m):.4f}")

    # Verify Table 5 reproduces printed g_VPP^KSRF = 5.43(20) within rounding
    t5 = res_t1["TELOS_2026_2606.14546_Tab5"]
    check(abs(t5["g_ksrf"] - 5.436) < 0.002, "Table 5 g_KSRF match to 2606.14546v1")
    check(abs(t5["s1"] / t5["sig_s1"]) > 3.0, "Table 5 >3 sigma single-pole WSR-1 deficit")
    check(abs(t5["s2"] / t5["sig_s2"]) > 3.5, "Table 5 >3.5 sigma single-pole WSR-2 deficit")
    check(t5["sig_s0"] / t5["sig_s0_3p"] > 3.4, "Table 5 >3.4x conditional error reduction at eta=0")

    # 1B. Conditional Stieltjes-Markov convex-duality LP bounds using ONLY theory-intrinsic
    #     thresholds from 2606.14546v1 Table 5:
    mV2, mA2, fP2, fV2, fA2 = 0.315, 0.758, 0.00533, 0.0196, 0.0397
    s0_0 = 4.0 * np.pi * (fV2 / mV2 - fA2 / mA2)
    d1 = (fA2 + fP2 - fV2) / fV2
    d2 = (mA2 * fA2 - mV2 * fV2) / (mV2 * fV2)
    pref = 4.0 * np.pi * (fV2 / mV2)
    r_A0 = np.sqrt(mA2 / mV2)        # 1.5512 (intrinsic ground-state A_0/V_0 ratio)
    r_3p = np.sqrt(d2 / d1)          # 1.7280 (intrinsic 3-pole minimal V_1 threshold)

    N_grid = 1200
    sm_benchmarks = [
        ("Minimal gap (rV1=mA0/mV0=1.5512, rA1=2.00, rMax=3.50)", r_A0, 2.00, 3.50),
        ("3-pole gap  (rV1=sqrt(d2/d1)=1.7280, rA1=2.00, rMax=3.50)", r_3p, 2.00, 3.50),
        ("3-pole gap  (rV1=sqrt(d2/d1)=1.7280, rA1=2.20, rMax=3.50)", r_3p, 2.20, 3.50),
        ("Cutoff scan (rV1=sqrt(d2/d1)=1.7280, rA1=2.00, rMax=5.00)", r_3p, 2.00, 5.00),
        ("Large-aA branch (rV1=1.5512, rA1=2.40, rMax=3.50; aA>sqrt(aV*b))", r_A0, 2.40, 3.50),
    ]
    lp_bounds = {}
    tested_large_aA = False
    for b_lbl, rV1, rA1, rMax in sm_benchmarks:
        aV, aA, b = rV1**2, rA1**2, rMax**2
        if aA > np.sqrt(aV * b):
            tested_large_aA = True
        eta_crit = (d1 * np.sqrt(aA * b) - d2) / (b - np.sqrt(aA * b))
        sV = np.linspace(aV, b, N_grid)
        sA = np.linspace(aA, b, N_grid)
        branch_tag = "aA<=sqrt(aV*b)" if aA <= np.sqrt(aV * b) else "aA>sqrt(aV*b)"
        print(f"\n[Conditional Stieltjes-Markov LP vs Exact Formulas: {b_lbl}, eta_crit={eta_crit:.4f}, {branch_tag}]")
        lp_bounds[b_lbl] = {}
        for eta in [0.0, 0.5, 1.0, 2.0]:
            c_obj = np.concatenate([1.0 / sV, -1.0 / sA])
            A_eq = np.vstack([
                np.concatenate([np.ones(N_grid), -np.ones(N_grid)]),
                np.concatenate([sV, -sA]),
            ])
            b_eq = np.array([d1, d2])
            A_ub = np.concatenate([np.zeros(N_grid), np.ones(N_grid)])[None, :]
            b_ub = np.array([eta])
            rmin = linprog(c_obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=(0, None), method="highs")
            rmax = linprog(-c_obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=(0, None), method="highs")
            check(rmin.success and rmax.success, f"LP feasible at {b_lbl}, eta={eta}")
            s0_min_lp = s0_0 + pref * rmin.fun
            s0_max_lp = s0_0 + pref * (-rmax.fun)

            if eta <= eta_crit:
                ds0_min_ana = pref * ((d1 + eta) ** 2 / (d2 + eta * b) - eta / b)
            else:
                ds0_min_ana = pref * (2.0 * d1 / np.sqrt(aA * b) - d2 / (aA * b)
                                      - eta * (1.0 / np.sqrt(aA) - 1.0 / np.sqrt(b)) ** 2)
            if aA <= np.sqrt(aV * b):
                h_max_a = (1.0 / np.sqrt(aV) - 1.0 / np.sqrt(b)) ** 2
            else:
                h_max_a = 1.0 / aV + 1.0 / b - aA / (aV * b) - 1.0 / aA
            ds0_max_ana = pref * ((d1 * (aV + b) - d2) / (aV * b) + eta * h_max_a)
            s0_min_ana = s0_0 + ds0_min_ana
            s0_max_ana = s0_0 + ds0_max_ana
            diff = max(abs(s0_min_lp - s0_min_ana), abs(s0_max_lp - s0_max_ana))
            check(diff < 2e-5, f"LP vs closed-form mismatch at {b_lbl}, eta={eta}")
            lp_bounds[b_lbl][eta] = (s0_min_ana, s0_max_ana)
            print(f"  eta={eta:3.1f}: LP=[{s0_min_lp:.5f}, {s0_max_lp:.5f}] | Analytic=[{s0_min_ana:.5f}, {s0_max_ana:.5f}] | max_diff={diff:.2e}")
    check(tested_large_aA, "Piecewise aA > sqrt(aV*b) Stieltjes-Markov branch verified against linprog")

    res_t1["lp_bounds"] = lp_bounds
    return res_t1


# =============================================================================
# THEOREM 2: CANONICAL DICTIONARY, KSRF SLIP, & 2026 UV LATTICE TRAJECTORIES
# =============================================================================
def run_theorem_2():
    print("\n" + "=" * 78)
    print("THEOREM 2: CANONICAL f_EW DICTIONARY & 2026 LATTICE UV SPECTRUM FLOORS")
    print("=" * 78)

    # 2A. Exact 4x4 matrix proof for SU(4)/Sp(4)
    s1 = np.array([[0, 1], [1, 0]], dtype=complex)
    s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
    s3 = np.array([[1, 0], [0, -1]], dtype=complex)
    I2, Z2 = np.eye(2, dtype=complex), np.zeros((2, 2), dtype=complex)
    TL = [np.block([[s / 2, Z2], [Z2, Z2]]) for s in (s1, s2, s3)]
    TR = [np.block([[Z2, Z2], [Z2, -s.T / 2]]) for s in (s1, s2, s3)]
    E_ew = np.block([[1j * s2, Z2], [Z2, -1j * s2]])
    E_tc = np.block([[Z2, I2], [-I2, Z2]])

    for th in [0.0, 0.3, 0.7, np.pi / 2]:
        Sig = np.cos(th) * E_ew + np.sin(th) * E_tc
        check(np.allclose(Sig.conj().T @ Sig, np.eye(4)) and np.allclose(Sig + Sig.T, 0), "SU(4)/Sp(4) Sigma")
        D1 = -1j * (TL[0] @ Sig + Sig @ TL[0].T)
        tr_W1 = np.real(np.trace(D1.conj().T @ D1))
        check(abs(2.0 * (1.0 / 8.0) * tr_W1 - 0.25 * np.sin(th) ** 2) < 1e-14, "SU(4)/Sp(4) M_W^2 identity")
        TLv = 0.5 * (TL[2] - Sig @ TL[2].T @ Sig.conj().T)
        TLa = 0.5 * (TL[2] + Sig @ TL[2].T @ Sig.conj().T)
        TRv = 0.5 * (TR[2] - Sig @ TR[2].T @ Sig.conj().T)
        TRa = 0.5 * (TR[2] + Sig @ TR[2].T @ Sig.conj().T)
        check(abs(np.real(np.trace(TLv @ TLv)) - 0.5 * (1.0 - 0.5 * np.sin(th) ** 2)) < 1e-14, "SU(4)/Sp(4) LL_V")
        check(abs(np.real(np.trace(TLa @ TLa)) - 0.25 * np.sin(th) ** 2) < 1e-14, "SU(4)/Sp(4) LL_A")
        check(abs(np.real(np.trace(TLv @ TRv)) - 0.25 * np.sin(th) ** 2) < 1e-14, "SU(4)/Sp(4) LR_V")
        check(abs(np.real(np.trace(TLa @ TRa)) + 0.25 * np.sin(th) ** 2) < 1e-14, "SU(4)/Sp(4) LR_A")

    # 2B. Exact 5x5 matrix proof for SU(5)/SO(5)
    def E5(i, j):
        M = np.zeros((5, 5), dtype=complex)
        M[i, j], M[j, i] = -1j, 1j
        return M

    TL1_5 = 0.5 * (E5(1, 2) + E5(0, 3))
    TL2_5 = 0.5 * (E5(2, 0) + E5(1, 3))
    TL3_5 = 0.5 * (E5(0, 1) + E5(2, 3))
    TR3_5 = 0.5 * (E5(0, 1) - E5(2, 3))
    Xh5 = np.zeros((5, 5), dtype=complex)
    Xh5[3, 4] = Xh5[4, 3] = 1.0 / np.sqrt(2.0)

    for th in [0.0, 0.3, 0.7, np.pi / 2]:
        Sig5 = expm(2.0j * th * (np.sqrt(2.0) * Xh5))
        check(np.allclose(Sig5, Sig5.T) and np.allclose(Sig5.conj().T @ Sig5, np.eye(5)), "SU(5)/SO(5) Sigma")
        D1_5 = -1j * (TL1_5 @ Sig5 + Sig5 @ TL1_5.T)
        tr5 = np.real(np.trace(D1_5.conj().T @ D1_5))
        check(abs(2.0 * (1.0 / 16.0) * tr5 - 0.25 * np.sin(th) ** 2) < 1e-14, "SU(5)/SO(5) M_W^2 identity")
        TLv5 = 0.5 * (TL3_5 - Sig5 @ TL3_5.T @ Sig5.conj().T)
        TLa5 = 0.5 * (TL3_5 + Sig5 @ TL3_5.T @ Sig5.conj().T)
        TRv5 = 0.5 * (TR3_5 - Sig5 @ TR3_5.T @ Sig5.conj().T)
        TRa5 = 0.5 * (TR3_5 + Sig5 @ TR3_5.T @ Sig5.conj().T)
        check(abs(np.real(np.trace(TLv5 @ TLv5)) - (1.0 - 0.5 * np.sin(th) ** 2)) < 1e-14, "SU(5)/SO(5) LL_V")
        check(abs(np.real(np.trace(TLa5 @ TLa5)) - 0.5 * np.sin(th) ** 2) < 1e-14, "SU(5)/SO(5) LL_A")
        check(abs(np.real(np.trace(TRa5 @ TRa5)) - 0.5 * np.sin(th) ** 2) < 1e-14, "SU(5)/SO(5) RR_A")
        check(abs(np.real(np.trace(TLv5 @ TRv5)) - 0.5 * np.sin(th) ** 2) < 1e-14, "SU(5)/SO(5) LR_V")
        check(abs(np.real(np.trace(TLa5 @ TRa5)) + 0.5 * np.sin(th) ** 2) < 1e-14, "SU(5)/SO(5) LR_A")
        # Also verify sum_{a=1..3} Tr(T_L^a Sigma T_L^{a*} Sigma^*) = -3 cos^2(th) (1502.00390 Eq. (4.25))
        tr_ew = sum(np.real(np.trace(T @ Sig5 @ T.conj() @ Sig5.conj())) for T in (TL1_5, TL2_5, TL3_5))
        check(abs(tr_ew + 3.0 * np.cos(th) ** 2) < 1e-14, "SU(5)/SO(5) EW potential trace")
    print("Matrix algebra verified to <1e-14: SU(4)/Sp(4) (4x4) and SU(5)/SO(5) (5x5) canonical f_EW = f_PS^(92.4) = F_PS^(130.7)/sqrt(2).")

    # 2C. Resolution of sqrt(2) KSRF convention slip between 1602.06559 and 2012.09761v2
    rV_su2, srV_su2 = 13.10, 2.20
    g_lusch_su2, sg_lusch_su2 = 7.80, np.hypot(0.50, 0.10)
    g_ksrf_raw = rV_su2
    g_ksrf_corr = rV_su2 / np.sqrt(2.0)
    sg_ksrf_corr = srV_su2 / np.sqrt(2.0)
    z_raw = abs(g_ksrf_raw - g_lusch_su2) / np.hypot(srV_su2, sg_lusch_su2)
    z_corr = abs(g_ksrf_corr - g_lusch_su2) / np.hypot(sg_ksrf_corr, sg_lusch_su2)
    gamma_over_m_su2 = g_lusch_su2**2 / (48.0 * np.pi)
    check(z_raw > 2.3 and z_corr < 0.95, "KSRF sqrt(2) resolution z-score check")
    print(f"SU(2)_2F KSRF slip resolution: raw 13.1(2.2) vs Luscher 7.8(5) = {z_raw:.2f} sigma -> exact 13.1/sqrt(2) = {g_ksrf_corr:.2f}({sg_ksrf_corr:.2f}) = {z_corr:.2f} sigma (Gamma_V/M_V = {gamma_over_m_su2:.3f}).")

    # 2D. Matched-scale Sp(4) quenched chiral chimera baryon ratios (BOTH at W_0 = 0.35!):
    # - 2311.14663v2 Table 7 (W_0 = 0.35): m_Sigma_CB = 0.840(21), m_Lambda_CB = 1.003(30)
    # - 1912.06505v2 Table 5 (W_0 = 0.35): f_PS^2 = 0.00765(13)(11), m_V^2 = 0.451(13)(5)
    fPS2_q, sfPS2_q = 0.00765, np.hypot(0.00013, 0.00011)
    mV2_q, smV2_q = 0.451, np.hypot(0.013, 0.005)
    fPS_q = np.sqrt(fPS2_q)
    sfPS_q = 0.5 * sfPS2_q / fPS_q
    mV_q = np.sqrt(mV2_q)
    rSig_q = 0.840 / fPS_q
    srSig_q = rSig_q * np.hypot(0.021 / 0.840, sfPS_q / fPS_q)
    rLam_q = 1.003 / fPS_q
    srLam_q = rLam_q * np.hypot(0.030 / 1.003, sfPS_q / fPS_q)
    # Cross-check via dimensionless (M_CB/m_V)_{W0=0.35} * (m_V/f_PS)_{dyn 2606.14546}:
    rV_sp4_dyn = np.sqrt(0.315 / 0.00533)
    rSig_sc = (0.840 / mV_q) * rV_sp4_dyn
    rLam_sc = (1.003 / mV_q) * rV_sp4_dyn
    check(abs(rSig_q - rSig_sc) / rSig_q < 0.002 and abs(rLam_q - rLam_sc) / rLam_q < 0.002,
          "Sp(4) matched W0=0.35 vs m_V-rescaled chimera ratio consistency")
    print(f"\nMatched W_0=0.35 Sp(4) quenched chiral chimera ratios (2311.14663 + 1912.06505):")
    print(f"  M_Sigma_CB(10)/f_EW = {rSig_q:.3f} +/- {srSig_q:.3f} (m_V-rescaled to 2606: {rSig_sc:.3f})")
    print(f"  M_Lambda_CB(5)/f_EW = {rLam_q:.3f} +/- {srLam_q:.3f} (m_V-rescaled to 2606: {rLam_sc:.3f})")

    # Corrected SU(4) 2AS+4F top partner: (J,I)=(1/2,0) Lambda-analogue (1801.05809v2 Sec. 2 & 5)
    # M_Lambda / F_6 = 6.4(4), F_6 = sqrt(2) f_EW => M_Lambda / f_EW = 9.051 +/- 0.566
    rLam_su4 = np.sqrt(2.0) * 6.4
    srLam_su4 = np.sqrt(2.0) * 0.4
    rV6_su4 = np.sqrt(2.0) * 4.6
    srV6_su4 = np.sqrt(2.0) * 0.3

    # SU(2)_2F WSR-1 estimate for s0: fV = M_V / g_VPP = 13.1/7.8 = 1.6795 f_EW, fA^2 = fV^2 - 1
    fV_su2 = 13.10 / 7.80
    s0_su2 = 4.0 * np.pi * (fV_su2**2 / 13.10**2 - (fV_su2**2 - 1.0) / 14.50**2)

    # Exact SU(4) 2010.01920v2 Eq. (26) S_NLO(f_EW):
    L10_SU4 = -0.0100
    T0_F6 = 0.17
    def s_nlo_su4(f_ew):
        F6 = np.sqrt(2.0) * f_ew
        return -(7.0 / (48.0 * np.pi)) * (1.0 + np.log((M_H / F6) ** 2) + np.log(T0_F6**2)) - 16.0 * np.pi * L10_SU4
    check(abs(s_nlo_su4(1100.0 / np.sqrt(2.0)) - 0.8226) < 0.001, "SU(4) 2010.01920 Eq.(26) benchmark match")
    print(f"SU(4) 2AS+4F inputs (1801.05809 Tab. 2 + 2010.01920 Eq. 26): M_V6/f_EW = {rV6_su4:.3f} +/- {srV6_su4:.3f}, M_Lambda_CB(5)/f_EW = {rLam_su4:.3f} +/- {srLam_su4:.3f}, S_NLO(F_6=1.1 TeV) = {s_nlo_su4(1100.0/np.sqrt(2.0)):.4f}")

    # Universal pNGB Higgs-only 95% CL (1-sided) bound (kV + k2V_HH + k2V_VBS):
    rm_h = minimize(lambda x: chi2_higgs_pngb(x[0]), [0.005], bounds=[(0.0, 0.5)])
    xi_higgs = brentq(lambda x: chi2_higgs_pngb(x) - (rm_h.fun + DC2_95_1SIDED), rm_h.x[0], 0.5)
    f_higgs = V_EW / np.sqrt(xi_higgs)
    print(f"\nUniversal pNGB Higgs-only (ATLAS kV + HH k2V + CMS VBS VVH): xi < {xi_higgs:.4f} => f_EW > {f_higgs/1e3:.3f} TeV")

    # Helper for 2026 profile-likelihood bounds at any model/s0
    def solve_uv_bounds(rV, s0_spec, is_su4=False):
        def eval_ewpo(xi, prof=False):
            if xi <= 1e-10:
                S_th, T_ir = 0.0, 0.0
            else:
                f_ew = V_EW / np.sqrt(xi)
                M_V = rV * f_ew
                ln_r = np.log((M_V / M_H) ** 2)
                S_th = xi * s0_spec(f_ew) if is_su4 else xi * s0_spec + (xi / (12.0 * np.pi)) * ln_r
                T_ir = -(3.0 * xi / (16.0 * np.pi * CW2)) * ln_r
            if prof:
                T_opt = T_OBS + RHO_ST * (SIG_T / SIG_S) * (S_th - S_OBS)
                T_th = T_ir + max(0.0, T_opt - T_ir)
            else:
                T_th = T_ir
            return chi2_stu_u0(S_th, T_th)

        def solve_95(fn):
            rm = minimize(lambda x: fn(x[0]), [0.005], bounds=[(1e-7, 0.5)])
            return brentq(lambda x: fn(x) - (rm.fun + DC2_95_1SIDED), rm.x[0], 0.8)

        xi_ew0 = solve_95(lambda x: eval_ewpo(x, False))
        xi_ewp = solve_95(lambda x: eval_ewpo(x, True))
        xi_j0 = solve_95(lambda x: chi2_higgs_pngb(x) + eval_ewpo(x, False))
        xi_jp = solve_95(lambda x: chi2_higgs_pngb(x) + eval_ewpo(x, True))
        return xi_ew0, xi_ewp, xi_j0, xi_jp

    # 2E. Explicit Sp(4) s0 sensitivity band across the full conditional eta in [0, 2] range + raw s0^(0)!
    print("\n[Sp(4) 2F+3AS Continuum-Chiral Sensitivity Band across Conditional s0 Range (Request 1)]")
    for s0_v, s0_lbl in [
        (0.1237, "raw ground-state s0^(0) (Tab. 5)"),
        (0.2800, "eta=2 lower edge (rA1=2.0, rMax=3.5)"),
        (0.3159, "eta=1 lower edge (rA1=2.0, rMax=3.5)"),
        (0.4635, "eta=0 3-pole benchmark (Tab. 5)"),
        (0.5978, "eta=2 upper edge (3-pole gap, rMax=3.5)"),
        (0.7269, "eta=2 upper edge (minimal gap, rMax=3.5)"),
    ]:
        _, _, xi0_s, xip_s = solve_uv_bounds(rV_sp4_dyn, s0_v, False)
        f0_s, fp_s = V_EW / np.sqrt(xi0_s) / 1e3, V_EW / np.sqrt(xip_s) / 1e3
        print(f"  s0={s0_v:.4f} ({s0_lbl:40s}): dT=0 => f>{f0_s:.3f} TeV (MV>{rV_sp4_dyn*f0_s:.2f}) | prof dT>=0 => f>{fp_s:.3f} TeV (MV>{rV_sp4_dyn*fp_s:.2f}, M_Sig>{rSig_q*fp_s:.2f})")

    # Exact Table 5 ratios from 2606.14546v1 (avoiding 3-digit rounding drift):
    rAV_sp4_dyn = np.sqrt(0.758 / 0.00533)
    rfV_sp4_dyn = np.sqrt(0.0196 / 0.00533)
    # 2F. Primary UV Benchmarks Table
    # (name, rV, srV, rAV, srAV, rCB, srCB, cb_lbl, s0_or_fn, rfV, is_su4)
    uv_models = [
        ("SU(2)_2F (1602.06559+2012.09761)",          13.10,       2.20,  14.50,       3.60,  None,          None,      "",            s0_su2,    fV_su2,        False),
        ("Sp(4)_2F+3AS (chiral, eta=0 s0=0.4635)",     rV_sp4_dyn, 0.294, rAV_sp4_dyn, 0.588, rSig_q,        srSig_q,   "Sigma_CB(10)", 0.4635,   rfV_sp4_dyn,   False),
        ("Sp(4)_2F+3AS (chiral, raw s0=0.1237)",       rV_sp4_dyn, 0.294, rAV_sp4_dyn, 0.588, rSig_q,        srSig_q,   "Sigma_CB(10)", 0.1237,   rfV_sp4_dyn,   False),
        ("Sp(4)_2F+3AS (dyn M5 finite-mass, s0=0.192)", 0.3577/0.0445, 0.106, 0.5121/0.0445, 0.142, 0.6762/0.0445, 0.21, "Sigma_CB(M5)", 0.192, 0.0639/0.0445, False),
        ("SU(4)_2AS+4F (1801+2010 Eq.26)",             rV6_su4,    srV6_su4, None,     None,  rLam_su4,      srLam_su4, "Lambda_CB(5)", s_nlo_su4, np.sqrt(2.0), True),
    ]

    uv_results = {}
    for name, rV, srV, rAV, srAV, rCB, srCB, cb_lbl, s0_spec, rfV, is_su4 in uv_models:
        xi_ew0, xi_ewp, xi_j0, xi_jp = solve_uv_bounds(rV, s0_spec, is_su4)
        f_j0 = V_EW / np.sqrt(xi_j0)
        f_jp = V_EW / np.sqrt(xi_jp)

        g_rhoL = np.sqrt(2.0) * rV / rfV
        W_coeff = 0.5 * (G_EW**2) * (M_W**2) * (rfV**2 / rV**4)
        f_W_alone = np.sqrt(W_coeff / W_95_EXO_ALONE)
        f_W_comb = np.sqrt(W_coeff / W_95_EXO_COMB)

        MV_jp = rV * f_jp / 1e3
        MV_jp_m1s = (rV - srV) * f_jp / 1e3
        MV_j0 = rV * f_j0 / 1e3
        MCB_jp = (rCB * f_jp / 1e3) if rCB else None
        MCB_jp_m1s = ((rCB - srCB) * f_jp / 1e3) if rCB else None
        MCB_j0 = (rCB * f_j0 / 1e3) if rCB else None
        f_vlq_d = (MT_VLQ_DOUBLET / rCB) if rCB else None

        uv_results[name] = {
            "xi_j0": xi_j0, "f_j0": f_j0, "xi_jp": xi_jp, "f_jp": f_jp,
            "MV_j0": MV_j0, "MV_jp": MV_jp, "MV_jp_m1s": MV_jp_m1s,
            "MCB_j0": MCB_j0, "MCB_jp": MCB_jp, "MCB_jp_m1s": MCB_jp_m1s,
            "g_rhoL": g_rhoL, "f_W_comb": f_W_comb,
            "rSig_q": rSig_q, "rLam_q": rLam_q, "rLam_su4": rLam_su4, "rV6_su4": rV6_su4,
        }

        print(f"\n[{name}] (g_rhoL = {g_rhoL:.2f})")
        print(f"  EWPO-only: xi < {xi_ew0:.4f} (dT=0) | {xi_ewp:.4f} (prof dT>=0)")
        print(f"  Joint dT_UV=0:    xi < {xi_j0:.4f} => f_EW > {f_j0/1e3:.3f} TeV => M_V > {MV_j0:.2f} TeV"
              + (f", M_AV > {rAV*f_j0/1e3:.2f} TeV" if rAV else "")
              + (f", M_{cb_lbl} > {MCB_j0:.2f} TeV" if rCB else ""))
        print(f"  Joint prof dT>=0: xi < {xi_jp:.4f} => f_EW > {f_jp/1e3:.3f} TeV => M_V > {MV_jp:.2f} TeV (-1sig lat: {MV_jp_m1s:.2f} TeV)"
              + (f", M_{cb_lbl} > {MCB_jp:.2f} TeV (-1sig: {MCB_jp_m1s:.2f} TeV)" if rCB else ""))
        print(f"  CMS EXO-25-001 W: f_EW > {f_W_alone/1e3:.3f} TeV (1D) / {f_W_comb/1e3:.3f} TeV (comb)"
              + (f" | ATLAS VLQ T->Ht (1.56 TeV): f_EW > {f_vlq_d/1e3:.3f} TeV" if rCB else ""))

    # Verify conservative -1sigma floors hold across EVERY UV theory and across the entire s0 range!
    for k, d in uv_results.items():
        check(d["MV_jp_m1s"] > 6.2, f"M_V -1sigma floor check for {k}")
        if d["MCB_jp_m1s"] is not None:
            check(d["MCB_jp_m1s"] > 8.6, f"M_CB -1sigma floor check for {k}")

    return uv_results


# =============================================================================
# THEOREM 3: EXACT 1-LOOP TOP-PARTNER CW POTENTIALS FOR SU(5)/SO(5) & SU(4)/Sp(4)
# =============================================================================
def run_theorem_3(uv_results):
    print("\n" + "=" * 78)
    print("THEOREM 3: EXACT 1-LOOP TOP-PARTNER CW POTENTIALS FOR ACTUAL UV COSETS")
    print("=" * 78)

    Nc = 3.0

    def make_e(n, i, j):
        M = np.zeros((n, n), dtype=complex)
        M[i, j] = 1.0
        return M

    def J_analytic_4(masses):
        m2 = np.array(masses, dtype=float) ** 2
        return sum(2.0 * np.log(masses[i]) / np.prod([m2[i] - m2[j] for j in range(4) if j != i]) for i in range(4))

    def J_deg_2lvl(r, k):
        k2 = k**2
        return ((k2**2 - 1.0) - 2.0 * k2 * np.log(k2)) / (k2 * (r**6) * ((k2 - 1.0) ** 3))

    def f_2lvl(k):
        k2 = k**2
        return np.sqrt(k2 * ((k2**2 - 1.0) - 2.0 * k2 * np.log(k2)) / ((k2 - 1.0) ** 3))

    # Cross-check exact 4-mass and degenerate 2-level CW integrals against quad
    m_test = [1.5, 2.2, 4.1, 5.3]
    Jn4, _ = quad(lambda q: 1.0 / np.prod(q + np.array(m_test) ** 2), 0.0, np.inf, epsabs=1e-15, epsrel=1e-13)
    Ja4 = J_analytic_4(m_test)
    check(abs(Jn4 - Ja4) / Jn4 < 1e-14, "4-mass WSR integral identity")
    Jn_d, _ = quad(lambda q: 1.0 / (((q + 1.5**2) ** 2) * ((q + (1.5 * 1.357) ** 2) ** 2)), 0.0, np.inf, epsabs=1e-15, epsrel=1e-13)
    Ja_d = J_deg_2lvl(1.5, 1.357)
    check(abs(Jn_d - Ja_d) / Jn_d < 1e-14, "Degenerate 2-level WSR integral identity")
    print(f"CW 4-state WSR integral verified vs quad: rel_err = {abs(Jn4-Ja4)/Jn4:.2e} (distinct), {abs(Jn_d-Ja_d)/Jn_d:.2e} (degenerate).")

    # Illustrative finite-mass 2nd-layer chimera ratios from Sp(4) M5 (2506.19804v2 Tables 32-33):
    k_sig_lat = 0.907 / 0.6762   # 1.3413
    k_lam_lat = 0.942 / 0.6861   # 1.3730
    k_avg_lat = 0.5 * (k_sig_lat + k_lam_lat)
    print(f"Sp(4) M5 2nd-layer chimera ratios (2506.19804v2 Tabs 32-33): k_Sigma={k_sig_lat:.4f}, k_Lambda={k_lam_lat:.4f}, k_avg={k_avg_lat:.4f} (f_2lvl={f_2lvl(k_avg_lat):.4f}).")

    # =========================================================================
    # 3A. SU(5)/SO(5) (SU(4) 2AS+4F): 5_L + 5bar_R -> Lambda_CB(1/2, 0) in 5 of SO(5)
    # =========================================================================
    print("\n--- 3A. SU(5)/SO(5) [SU(4) 2AS+4F]: 5_L + 5bar_R -> Lambda_CB(1/2,0) ---")
    def E5(i, j):
        M = np.zeros((5, 5), dtype=complex)
        M[i, j], M[j, i] = -1j, 1j
        return M
    TL3_5 = 0.5 * (E5(0, 1) + E5(2, 3))
    TR3_5 = 0.5 * (E5(0, 1) - E5(2, 3))
    Xh5 = (make_e(5, 3, 4) + make_e(5, 4, 3)) / np.sqrt(2.0)
    # Exact SM spurions matching 1404.7137 Eq. (21), 1502.00390 Eq. (4.1), 1707.06033 Eq. (5.6), 2202.00037 App. A.3 Eqs. (A.14)-(A.15):
    # q_L^5 = (i b_L, b_L, i t_L, -t_L, 0)^T / sqrt(2), t_R^{5bar} = (0, 0, 0, 0, t_R)^T, X = 2/3
    qL_t = np.array([0, 0, 1j, -1, 0], dtype=complex) / np.sqrt(2.0)
    qL_b = np.array([1j, 1, 0, 0, 0], dtype=complex) / np.sqrt(2.0)
    tR_v = np.array([0, 0, 0, 0, 1], dtype=complex)
    # Verify exact SU(2)_L x SU(2)_R x U(1)_X quantum numbers (Q = T_L^3 + T_R^3 + 2/3):
    check(abs(np.real(np.vdot(qL_t, TL3_5 @ qL_t)) - 0.5) < 1e-14 and abs(np.real(np.vdot(qL_t, TR3_5 @ qL_t)) + 0.5) < 1e-14, "SU(5) t_L quantum numbers")
    check(abs(np.real(np.vdot(qL_b, TL3_5 @ qL_b)) + 0.5) < 1e-14 and abs(np.real(np.vdot(qL_b, TR3_5 @ qL_b)) + 0.5) < 1e-14, "SU(5) b_L quantum numbers")
    check(abs(np.real(np.vdot(tR_v, TL3_5 @ tR_v))) < 1e-14 and abs(np.real(np.vdot(tR_v, TR3_5 @ tR_v))) < 1e-14, "SU(5) t_R quantum numbers")

    # Exact 5x5 CCWZ dressing checks: |tL|^2 = 1, |bL|^2 = 1, |tR|^2 = 1 (all theta-indep!), |<tL|tR>|^2 = (1/2)sin^2(2th)
    for th in [0.0, 0.2, 0.4, np.pi / 4]:
        U5 = expm(1j * np.sqrt(2.0) * th * Xh5)
        v_tL = U5.conj().T @ qL_t
        v_bL = U5.conj().T @ qL_b
        v_tR = U5.T @ tR_v
        check(abs(np.linalg.norm(v_tL)**2 - 1.0) < 1e-14, "SU(5)/SO(5) |tL|^2 theta-indep")
        check(abs(np.linalg.norm(v_bL)**2 - 1.0) < 1e-14, "SU(5)/SO(5) |bL|^2 theta-indep")
        check(abs(np.linalg.norm(v_tR)**2 - 1.0) < 1e-14, "SU(5)/SO(5) |tR|^2 theta-indep")
        check(abs(abs(np.vdot(v_tL, v_tR))**2 - 0.5 * np.sin(2.0 * th)**2) < 1e-14, "SU(5)/SO(5) |<tL|tR>|^2 = (1/2)sin^2(2th)")

    # Exact FULL non-perturbative 7x7 1-level CW integral V(th) and V''(th0) check for SU(5)/SO(5):
    M5_chk, y_chk, th_chk = 9.051, 1e-3, 0.25
    U5_c = expm(1j * np.sqrt(2.0) * th_chk * Xh5)
    M7_c = np.zeros((7, 7), dtype=complex)
    M7_c[0, 2:7] = y_chk * (qL_t.conj() @ U5_c); M7_c[1, 2:7] = y_chk * (qL_b.conj() @ U5_c)
    M7_c[2:7, 0] = y_chk * (U5_c.T @ tR_v); M7_c[2:7, 2:7] = M5_chk * np.eye(5)
    H7_c = M7_c.conj().T @ M7_c
    for qv in [1.0, 20.0, 200.0]:
        det_7 = np.linalg.det(qv * np.eye(7) + H7_c).real
        Pi5_c = 1.0 + y_chk**2 / (qv + M5_chk**2)
        Meff5_sq = 0.5 * np.sin(2.0 * th_chk)**2 * (y_chk**4) * (M5_chk / (qv + M5_chk**2))**2
        det_7_ana = ((qv + M5_chk**2)**5) * (qv**2) * (Pi5_c**2 + Meff5_sq / qv) * Pi5_c
        check(abs(det_7 - det_7_ana) / abs(det_7_ana) < 1e-13, "SU(5) 7x7 exact determinant reduction")
    def V_su5_full(angle):
        val, _ = quad(lambda q: q * np.log1p(0.5 * np.sin(2.0 * angle)**2 * (y_chk**4) * (M5_chk / (q + M5_chk**2))**2
                                             / (q * (1.0 + y_chk**2 / (q + M5_chk**2))**2)), 0.0, np.inf, epsabs=0, epsrel=1e-13)
        return -(Nc / (8.0 * np.pi**2)) * val
    eps_th = 1e-4
    v0_5, vp_5, vm_5 = V_su5_full(th_chk), V_su5_full(th_chk + eps_th), V_su5_full(th_chk - eps_th)
    alpha_5 = -((vp_5 - vm_5) / (2.0 * eps_th)) / np.sin(2.0 * th_chk)
    mh2_5_full = 2.0 * alpha_5 * np.cos(2.0 * th_chk) + (vp_5 - 2.0 * v0_5 + vm_5) / (eps_th**2)
    mt_5_ex = np.sort(np.linalg.svd(M7_c, compute_uv=False))[1]
    mh_mt_5_full = np.sqrt(mh2_5_full) / mt_5_ex
    check(abs(mh_mt_5_full - (np.sqrt(Nc) / np.pi) * M5_chk) / ((np.sqrt(Nc) / np.pi) * M5_chk) < 1e-5,
          "SU(5)/SO(5) full non-perturbative CW V''(th0) check")

    # Exact 3-site (2-level chiral-link) 12x12 Schur-complement verification for SU(5)/SO(5):
    m1_s5, m2_s5, D_s5 = 5.0, 9.5, 4.0
    C10 = np.zeros((10, 10), dtype=complex)
    C10[0:5, 0:5] = m1_s5 * np.eye(5)
    C10[5:10, 5:10] = m2_s5 * np.eye(5)
    C10[0:5, 5:10] = D_s5 * np.eye(5)
    M5_plus, M5_minus = np.linalg.svd(np.array([[m1_s5, D_s5], [0.0, m2_s5]]), compute_uv=False)
    yL_s5, yR_s5, th_s5 = 0.05, 0.05, 0.2
    U5_t = expm(1j * np.sqrt(2.0) * th_s5 * Xh5)
    A1_5 = np.zeros((2, 10), dtype=complex); B1_5 = np.zeros((10, 2), dtype=complex)
    A0_5 = np.zeros((2, 10), dtype=complex); B0_5 = np.zeros((10, 2), dtype=complex)
    A1_5[0, 0:5] = yL_s5 * (qL_t.conj() @ U5_t); A1_5[1, 0:5] = yL_s5 * (qL_b.conj() @ U5_t); B1_5[5:10, 0] = yR_s5 * (U5_t.T @ tR_v)
    A0_5[0, 0:5] = yL_s5 * qL_t.conj(); A0_5[1, 0:5] = yL_s5 * qL_b.conj(); B0_5[5:10, 0] = yR_s5 * tR_v
    for qv in [0.5, 10.0, 200.0]:
        invR = np.linalg.inv(qv * np.eye(10) + C10.conj().T @ C10)
        invL = np.linalg.inv(qv * np.eye(10) + C10 @ C10.conj().T)
        check(np.linalg.norm(A1_5 @ invR @ A1_5.conj().T - A0_5 @ invR @ A0_5.conj().T) < 1e-15, "SU(5) dPi_L(q) == 0")
        check(np.linalg.norm(B1_5.conj().T @ invL @ B1_5 - B0_5.conj().T @ invL @ B0_5) < 1e-15, "SU(5) dPi_R(q) == 0")
    V_su5_o4, _ = quad(lambda q: abs((-A1_5 @ np.linalg.inv(q*np.eye(10) + C10.conj().T @ C10) @ C10.conj().T @ B1_5)[0, 0])**2,
                       0.0, np.inf, epsabs=0, epsrel=1e-13)
    V_su5_o4 *= -(Nc / (8.0 * np.pi**2))
    mt_su5_ana = (1.0 / np.sqrt(2.0)) * np.sin(2.0 * th_s5) * yL_s5 * yR_s5 * m1_s5 * D_s5 * m2_s5 / (M5_minus**2 * M5_plus**2)
    mh_mt_su5_num = np.sqrt(-8.0 * V_su5_o4) / mt_su5_ana
    mh_mt_su5_ana = (np.sqrt(Nc) / np.pi) * M5_minus * f_2lvl(M5_plus / M5_minus)
    check(abs(mh_mt_su5_num - mh_mt_su5_ana) / mh_mt_su5_ana < 1e-13, "SU(5)/SO(5) exact 3-site mh/mt check")
    print(f"  5x5 CCWZ, 7x7 full CW (rel_err={abs(mh_mt_5_full-(np.sqrt(Nc)/np.pi)*M5_chk)/((np.sqrt(Nc)/np.pi)*M5_chk):.2e}) & 12x12 3-site Schur verified: dPi_L=dPi_R=0 identically (O(y^2) Delta_alpha == 0); 3-site mh/mt rel_err={abs(mh_mt_su5_num-mh_mt_su5_ana)/mh_mt_su5_ana:.2e}")

    # Lattice SU(4) 2AS+4F evaluation: Lambda_CB(1/2,0) M_5/f_EW = 9.051 +/- 0.566
    r5_su4 = uv_results["SU(4)_2AS+4F (1801+2010 Eq.26)"]["rLam_su4"]
    rV6_su4 = uv_results["SU(4)_2AS+4F (1801+2010 Eq.26)"]["rV6_su4"]
    f_su4_jp = uv_results["SU(4)_2AS+4F (1801+2010 Eq.26)"]["f_jp"]
    mu_su4 = r5_su4 * f_su4_jp
    mt_su4 = mt_msbar_run(mu_su4)
    mh_su5_1lvl = (np.sqrt(Nc) / np.pi) * r5_su4 * mt_su4
    mh_su5_2lvl = mh_su5_1lvl * f_2lvl(k_avg_lat)
    r5_ceil_1 = (np.pi / np.sqrt(Nc)) * (M_H / mt_su4)
    r5_ceil_2 = r5_ceil_1 / f_2lvl(k_avg_lat)
    print(f"  Lattice SU(4) Lambda_CB(1/2,0) (M5/f_EW={r5_su4:.3f}, mu={mu_su4/1e3:.2f} TeV, mt(mu)={mt_su4:.2f} GeV):")
    print(f"    Zero-Delta_beta ceiling: M5/f_EW <= {r5_ceil_1:.3f} (1-lvl) / {r5_ceil_2:.3f} (2-lvl, k={k_avg_lat:.3f})")
    print(f"    1-lvl (already UV-finite!): m_h^nat = {mh_su5_1lvl:.1f} GeV (Delta_beta = {(mh_su5_1lvl/M_H)**2:.1f})")
    print(f"    2-lvl WSR (illustrative k={k_avg_lat:.3f}): m_h^nat = {mh_su5_2lvl:.1f} GeV (Delta_beta = {(mh_su5_2lvl/M_H)**2:.1f})")
    print(f"    O(y^2) quadratic tuning Delta_alpha: IDENTICALLY ZERO (no O(y^2) potential in 5_L + 5bar_R)")
    # Exact 1-pole+1-pole WSR-1/2 EW gauge potential:
    # alpha_EW = [3(3g^2+g'^2)/(128 pi^2)] f_EW^2 [M_V6^2 M_A6^2 / (M_A6^2 - M_V6^2)] ln(M_A6^2 / M_V6^2)
    # Verify exact WSR-1/2 momentum integral int_0^inf dq M_V^2 M_A^2 / [(q+M_V^2)(q+M_A^2)] vs quad:
    I_ew_num, _ = quad(lambda q: (1.5**2) / ((q + 1.0) * (q + 1.5**2)), 0.0, np.inf, epsabs=0, epsrel=1e-13)
    I_ew_ana = (1.5**2 / (1.5**2 - 1.0)) * np.log(1.5**2)
    check(abs(I_ew_num - I_ew_ana) / I_ew_ana < 1e-13, "Exact WSR-1/2 EW gauge momentum integral")
    for rAV_V in [1.3, 1.5, 1.7]:
        wsr_fac = (rAV_V**2 / (rAV_V**2 - 1.0)) * np.log(rAV_V**2)
        R0_1lvl = ((2.0 * M_W**2 + M_Z**2) / (4.0 * mt_su4**2)) * ((rV6_su4 / r5_su4) ** 2) * wsr_fac
        R0_2lvl = R0_1lvl / (f_2lvl(k_avg_lat) ** 2)
        xi_1_yt, xi_1_sc = 0.5 * (1.0 - R0_1lvl), (1.0 - R0_1lvl) / (2.0 - R0_1lvl)
        xi_2_yt, xi_2_sc = 0.5 * (1.0 - R0_2lvl), (1.0 - R0_2lvl) / (2.0 - R0_2lvl)
        print(f"    Exact WSR-1/2 EW-gauge vs top (M_A6/M_V6={rAV_V:.1f}): 1-lvl R0={R0_1lvl:.3f} => xi_nat={xi_1_yt:.3f} (fixed y_t) / {xi_1_sc:.3f} (self-cons m_t) | 2-lvl R0={R0_2lvl:.3f} => xi_nat={xi_2_yt:.3f} / {xi_2_sc:.3f}")

    # =========================================================================
    # 3B. SU(4)/Sp(4) [Sp(4) 2F+3AS]: 15_adj = 10(Sigma_CB) + 5(Lambda_CB)
    # =========================================================================
    print("\n--- 3B. SU(4)/Sp(4) [Sp(4) 2F+3AS]: 15_adj = 10(Sigma_CB) + 5(Lambda_CB) ---")
    s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
    s3 = np.array([[1, 0], [0, -1]], dtype=complex)
    I2, Z2 = np.eye(2, dtype=complex), np.zeros((2, 2), dtype=complex)
    TL3_4 = np.block([[s3 / 2.0, Z2], [Z2, Z2]])
    TR3_4 = np.block([[Z2, Z2], [Z2, -s3.T / 2.0]])
    E0 = np.block([[1j * s2, Z2], [Z2, -1j * s2]])
    E_tc = np.block([[Z2, I2], [-I2, Z2]])
    Xh4 = (-1j / 2.0) * (E_tc @ E0.conj().T)
    A_tL = (make_e(4, 0, 2) - make_e(4, 2, 0)) / np.sqrt(2.0)
    A_bL = (make_e(4, 1, 2) - make_e(4, 2, 1)) / np.sqrt(2.0)
    S_tL = (make_e(4, 0, 2) + make_e(4, 2, 0)) / np.sqrt(2.0)
    S_bL = (make_e(4, 1, 2) + make_e(4, 2, 1)) / np.sqrt(2.0)
    A_tR_5 = np.block([[1j * s2, Z2], [Z2, 1j * s2]]) / 2.0
    A_tR_1 = E0 / 2.0
    S_tR = (make_e(4, 2, 3) + make_e(4, 3, 2)) / np.sqrt(2.0)

    D_tL_10, D_bL_10 = S_tL @ E0.conj().T, S_bL @ E0.conj().T
    D_tL_5,  D_bL_5  = A_tL @ E0.conj().T, A_bL @ E0.conj().T
    D_tR_5,  D_tR_10 = A_tR_5 @ E0.conj().T, S_tR @ E0.conj().T
    # Verify exact SU(2)_L x SU(2)_R quantum numbers of all 6 adjoint spurions:
    for D_sp, tl_exp, tr_exp, nm_sp in [
        (D_tL_10, +0.5, -0.5, "D_tL_10"), (D_bL_10, -0.5, -0.5, "D_bL_10"),
        (D_tL_5,  +0.5, -0.5, "D_tL_5"),  (D_bL_5,  -0.5, -0.5, "D_bL_5"),
        (D_tR_5,   0.0,  0.0, "D_tR_5"),  (D_tR_10,  0.0,  0.0, "D_tR_10"),
    ]:
        tl_v = np.real(np.trace(D_sp.conj().T @ (TL3_4 @ D_sp - D_sp @ TL3_4)))
        tr_v = np.real(np.trace(D_sp.conj().T @ (TR3_4 @ D_sp - D_sp @ TR3_4)))
        check(abs(tl_v - tl_exp) < 1e-14 and abs(tr_v - tr_exp) < 1e-14, f"SU(4) {nm_sp} quantum numbers")

    def split_sp4_adj(D):
        return 0.5 * (D - E0 @ D.T @ E0.conj().T), 0.5 * (D + E0 @ D.T @ E0.conj().T)

    # Exact 4x4 CCWZ dressing & P_LR custodial protection checks for 1B-i and 1B-ii
    for th in [0.0, 0.25, 0.6, np.pi / 2]:
        U4 = expm(1j * th * Xh4)
        check(np.allclose(U4 @ E0 @ U4.T, np.cos(th) * E0 + np.sin(th) * E_tc), "SU(4)/Sp(4) U E0 U^T")
        s2t, sc = np.sin(th)**2, np.sin(th) * np.cos(th)
        # 1B-i: qL in D_L^(10), tR in D_R^(5)
        tL10, tL5 = split_sp4_adj(U4.conj().T @ D_tL_10 @ U4)
        bL10, bL5 = split_sp4_adj(U4.conj().T @ D_bL_10 @ U4)
        tR10, tR5 = split_sp4_adj(U4.conj().T @ D_tR_5  @ U4)
        check(abs(np.linalg.norm(tL5)**2 - 0.5 * s2t) < 1e-14, "1B-i |tL,5|^2 = s^2/2")
        check(abs(np.linalg.norm(bL5)**2) < 1e-14, "1B-i |bL,5|^2 = 0 (P_LR)")
        check(abs(np.linalg.norm(tR10)**2 - s2t) < 1e-14, "1B-i |tR,10|^2 = s^2")
        check(abs(abs(np.trace(tL10.conj().T @ tR10)) - sc / np.sqrt(2.0)) < 1e-14, "1B-i |<tL|tR>_10| = sc/sqrt(2)")
        # 1B-ii: qL in D_L^(5), tR in D_R^(10)
        tL10b, tL5b = split_sp4_adj(U4.conj().T @ D_tL_5  @ U4)
        bL10b, bL5b = split_sp4_adj(U4.conj().T @ D_bL_5  @ U4)
        tR10b, tR5b = split_sp4_adj(U4.conj().T @ D_tR_10 @ U4)
        check(abs(np.linalg.norm(tL10b)**2 - 0.5 * s2t) < 1e-14, "1B-ii |tL,10|^2 = s^2/2")
        check(abs(np.linalg.norm(bL10b)**2 - s2t) < 1e-14, "1B-ii |bL,10|^2 = s^2")
        # P_LR check on b_L in 10: equal weights in (3,1) [upper-left 2x2] and (1,3) [lower-right 2x2]
        n31 = np.linalg.norm(bL10b[:2, :2])**2
        n13 = np.linalg.norm(bL10b[2:, 2:])**2
        check(abs(n31 - 0.5 * s2t) < 1e-14 and abs(n13 - 0.5 * s2t) < 1e-14, "1B-ii P_LR |(3,1)|^2 = |(1,3)|^2 = s^2/2")
        check(abs(np.linalg.norm(tR5b)**2 - 0.5 * s2t) < 1e-14, "1B-ii |tR,5|^2 = s^2/2")
        check(abs(abs(np.trace(tL10b.conj().T @ tR10b)) - 0.5 * sc) < 1e-14, "1B-ii |<tL|tR>_10| = sc/2")

    # Build orthonormal bases B10 (10 matrices) & B5 (5 matrices) for exact 17x17 1-level determinant test
    basis_all = []
    for i in range(4):
        for j in range(i + 1, 4):
            basis_all.append((make_e(4, i, j) + make_e(4, j, i)) / np.sqrt(2.0))
            basis_all.append((-1j * make_e(4, i, j) + 1j * make_e(4, j, i)) / np.sqrt(2.0))
    for d in [np.diag([1, -1, 0, 0]) / np.sqrt(2.0), np.diag([0, 0, 1, -1]) / np.sqrt(2.0), np.diag([1, 1, -1, -1]) / 2.0]:
        basis_all.append(d.astype(complex))
    U10, _, _ = np.linalg.svd(np.column_stack([split_sp4_adj(B)[0].ravel() for B in basis_all if np.linalg.norm(split_sp4_adj(B)[0]) > 1e-10]), full_matrices=False)
    B10 = [U10[:, k].reshape(4, 4) for k in range(10)]
    U5b, _, _ = np.linalg.svd(np.column_stack([split_sp4_adj(B)[1].ravel() for B in basis_all if np.linalg.norm(split_sp4_adj(B)[1]) > 1e-10]), full_matrices=False)
    B5 = [U5b[:, k].reshape(4, 4) for k in range(5)]

    def M_15_1lvl(th, yL, yR, M10, M5, Lt, Lb, Rt):
        U = expm(1j * th * Xh4)
        tLd, bLd, tRd = U.conj().T @ Lt @ U, U.conj().T @ Lb @ U, U.conj().T @ Rt @ U
        M = np.zeros((17, 17), dtype=complex)
        for k in range(10):
            M[0, 2 + k] = yL * np.trace(tLd.conj().T @ B10[k])
            M[1, 2 + k] = yL * np.trace(bLd.conj().T @ B10[k])
            M[2 + k, 0] = yR * np.trace(B10[k].conj().T @ tRd)
            M[2 + k, 2 + k] = M10
        for k in range(5):
            M[0, 12 + k] = yL * np.trace(tLd.conj().T @ B5[k])
            M[1, 12 + k] = yL * np.trace(bLd.conj().T @ B5[k])
            M[12 + k, 0] = yR * np.trace(B5[k].conj().T @ tRd)
            M[12 + k, 12 + k] = M5
        return M

    # Exact 17x17 1-level determinant identity & O(y^4) CW quartic verification for 1B-i & 1B-ii!
    rSig_q = uv_results["Sp(4)_2F+3AS (chiral, eta=0 s0=0.4635)"]["rSig_q"]
    rLam_q = uv_results["Sp(4)_2F+3AS (chiral, eta=0 s0=0.4635)"]["rLam_q"]
    I_sq_ana = ((rSig_q**2 + rLam_q**2) / (rSig_q**2 - rLam_q**2)) * np.log(rSig_q**2 / rLam_q**2) - 2.0
    I_c2_ana = 2.0 * np.log(rSig_q / rLam_q) / (rSig_q**2 - rLam_q**2)
    I_sq_num, _ = quad(lambda q: q * (1.0 / (q + rSig_q**2) - 1.0 / (q + rLam_q**2))**2, 0.0, np.inf, epsabs=1e-14, epsrel=1e-12)
    check(abs(I_sq_num - I_sq_ana) / I_sq_num < 1e-13, "Exact I_sq analytical integral identity")

    # Verify exact 17x17 matrix determinant == exact channel form-factor formula at finite q (zero roundoff!)
    # AND exact O(y^4) momentum integral matches b_c2 + b_ln2 to < 1e-13!
    for lbl_1, Lt, Lb, Rt, yL, yR, c_tL, c_bL, c_tR, c_LR, sgn_L, sgn_R in [
        ("1B-i  (qL in 10, tR in 5, yL=sqrt(2)yR)", D_tL_10, D_bL_10, D_tR_5,  0.4 * np.sqrt(2.0), 0.4, 0.5, 0.0, 1.0, 1.0 / np.sqrt(2.0), -1.0, +1.0),
        ("1B-ii (qL in 5, tR in 10, yR=sqrt(3)yL)", D_tL_5,  D_bL_5,  D_tR_10, 0.4, 0.4 * np.sqrt(3.0), 0.5, 1.0, 0.5, 0.5, +1.0, -1.0),
    ]:
        th_c = 0.45
        s2_c, sc_c = np.sin(th_c)**2, np.sin(th_c) * np.cos(th_c)
        M17 = M_15_1lvl(th_c, yL, yR, rSig_q, rLam_q, Lt, Lb, Rt)
        H17 = M17.conj().T @ M17
        max_det_err = 0.0
        for qv in [1.0, 20.0, 100.0]:
            det_full = np.linalg.det(qv * np.eye(17) + H17).real
            det_comp = ((qv + rSig_q**2)**10) * ((qv + rLam_q**2)**5)
            G10, G5 = 1.0 / (qv + rSig_q**2), 1.0 / (qv + rLam_q**2)
            M10_g, M5_g = rSig_q / (qv + rSig_q**2), rLam_q / (qv + rLam_q**2)
            # Channel weights at th=0: 1B-i has qL in 10, tR in 5; 1B-ii has qL in 5, tR in 10
            G_L0 = G10 if sgn_L < 0 else G5
            G_R0 = G5 if sgn_R > 0 else G10
            dG = G10 - G5
            Pi_tL = 1.0 + yL**2 * (G_L0 + sgn_L * c_tL * s2_c * dG)
            Pi_bL = 1.0 + yL**2 * (G_L0 + sgn_L * c_bL * s2_c * dG)
            Pi_tR = 1.0 + yR**2 * (G_R0 + sgn_R * c_tR * s2_c * dG)
            Mt_sq = (c_LR * sc_c * yL * yR * (M10_g - M5_g))**2
            det_ana = det_comp * (qv**2) * (Pi_tL * Pi_tR + Mt_sq / qv) * Pi_bL
            max_det_err = max(max_det_err, abs(det_full - det_ana) / abs(det_ana))
        check(max_det_err < 1e-13, f"Exact 17x17 determinant reduction for {lbl_1}")
        # Exact O(y^4) quartic momentum integral directly from channel form factors:
        def beta_integrand(q):
            dG = 1.0 / (q + rSig_q**2) - 1.0 / (q + rLam_q**2)
            dM = rSig_q / (q + rSig_q**2) - rLam_q / (q + rLam_q**2)
            return 0.5 * q * ((c_tL * yL**2)**2 + (c_tR * yR**2)**2 + (c_bL * yL**2)**2) * (dG**2) + (c_LR**2) * (yL**2 * yR**2) * (dM**2)
        b_num, _ = quad(beta_integrand, 0.0, np.inf, epsabs=0, epsrel=1e-13)
        b_num *= Nc / (8.0 * np.pi**2)
        b_c2 = (Nc / (8.0 * np.pi**2)) * (c_LR**2) * (yL**2 * yR**2) * ((rSig_q - rLam_q)**2) * I_c2_ana
        b_ln2 = (Nc / (8.0 * np.pi**2)) * 0.5 * ((c_bL**2) * (yL**4) + (c_tL * yL**2 - c_tR * yR**2)**2) * I_sq_ana
        b_ana = b_c2 + b_ln2
        check(abs(b_num - b_ana) / b_ana < 1e-13, f"1-level exact O(y^4) quartic match for {lbl_1}")
        # Also verify exact non-perturbative P_LR protection delta g_{b_L} == 0 on 17x17 zero-mode eigenstate!
        ev_b, ec_b = np.linalg.eigh(M17 @ M17.conj().T)
        vb_0 = ec_b[:, np.argmin(ev_b)]
        U4_c1 = expm(1j * th_c * Xh4)
        TL3_d = U4_c1.conj().T @ TL3_4 @ U4_c1
        B_all_15 = B10 + B5
        TL3_17 = np.zeros((17, 17), dtype=complex)
        TL3_17[0, 0], TL3_17[1, 1] = +0.5, -0.5
        for ia in range(15):
            cm_a = TL3_d @ B_all_15[ia] - B_all_15[ia] @ TL3_d
            for ib in range(15):
                TL3_17[2 + ib, 2 + ia] = np.trace(B_all_15[ib].conj().T @ cm_a)
        dg_bL = np.real(np.vdot(vb_0, TL3_17 @ vb_0)) + 0.5
        check(abs(dg_bL) < 1e-14, f"Exact non-perturbative P_LR protection delta g_bL == 0 for {lbl_1}")
        print(f"  17x17 1-lvl exact CW [{lbl_1}]: det_err={max_det_err:.2e}, beta_rel_err={abs(b_num-b_ana)/b_ana:.2e}, delta_g_bL={dg_bL:+.1e}, b_ln2/b_c2=+{b_ln2/b_c2*100:.2f}%")

    # Enumerate ALL 8 independent sign triples (s10, e5, s5) after fixing overall sign lambda_{10+} = +r_{10+}:
    #   lambda_{10+} = +r_{10+},  lambda_{10-} = s10 * r_{10-}   (s10 = sgn(det M_10))
    #   lambda_{5+}  = e5 * r_{5+}, lambda_{5-}  = e5 * s5 * r_{5-} (e5 = sgn(lambda_{5+}), s5 = sgn(det M_5))
    def solve_3site_15(r10m, r5m, k10, k5):
        r10p, r5p = k10 * r10m, k5 * r5m
        J4_v = J_analytic_4([r10m, r10p, r5m, r5p])
        sols = {}
        unphys = []
        for s10 in (1, -1):
            for e5 in (1, -1):
                for s5 in (1, -1):
                    l10p, l10m = r10p, s10 * r10m
                    l5p, l5m = e5 * r5p, e5 * s5 * r5m
                    tr10, det10 = l10p + l10m, l10p * l10m
                    tr5, det5 = l5p + l5m, l5p * l5m
                    m_s = (det5 - det10) / (tr5 - tr10)
                    D2 = -(m_s - l10p) * (m_s - l10m)
                    D2_5 = -(m_s - l5p) * (m_s - l5m)
                    check(abs(D2 - D2_5) < 1e-10, f"3-site D^2 consistency for ({s10},{e5},{s5})")
                    if D2 <= 0.0:
                        unphys.append((s10, e5, s5))
                        continue
                    D_v = np.sqrt(D2)
                    m10 = tr10 - m_s
                    m5 = tr5 - m_s
                    # Verify 2x2 channel mass matrices reproduce exact signed eigenvalues:
                    ev10 = np.sort(np.linalg.eigvalsh(np.array([[m_s, D_v], [D_v, m10]])))
                    ev5  = np.sort(np.linalg.eigvalsh(np.array([[m_s, D_v], [D_v, m5]])))
                    check(np.allclose(ev10, np.sort([l10m, l10p]), atol=1e-12), f"M_10 eigenvalues ({s10},{e5},{s5})")
                    check(np.allclose(ev5,  np.sort([l5m, l5p]),   atol=1e-12), f"M_5 eigenvalues ({s10},{e5},{s5})")
                    def Gc(q, mc, rm, rp): return (q + mc**2 + D2) / ((q + rm**2) * (q + rp**2))
                    def Mc(q, mc, rm, rp): return (m_s * q + mc * (m_s * mc - D2)) / ((q + rm**2) * (q + rp**2))
                    # Check exact algebraic channel-difference identity at q=1, 10, 100:
                    for qv in [1.0, 10.0, 100.0]:
                        lhs = (Mc(qv, m10, r10m, r10p) - Mc(qv, m5, r5m, r5p))**2 + qv * (Gc(qv, m10, r10m, r10p) - Gc(qv, m5, r5m, r5p))**2
                        rhs = ((m10 - m5)**2 * (D2**2)) / ((qv + r10m**2) * (qv + r10p**2) * (qv + r5m**2) * (qv + r5p**2))
                        check(abs(lhs - rhs) / rhs < 1e-12, f"3-site channel-difference identity ({s10},{e5},{s5}) at q={qv}")
                    Isq_3s, _ = quad(lambda q: q * (Gc(q, m10, r10m, r10p) - Gc(q, m5, r5m, r5p))**2, 0.0, np.inf, epsabs=0, epsrel=1e-12)
                    rat_ln2 = (4.0 / 3.0) * Isq_3s / (((m10 - m5)**2) * (D2**2) * J4_v)
                    # Closed-form UV-finite I_alpha = int_0^inf dq q [G_10(q) - G_5(q)]:
                    def term_a(rm, rp, mc):
                        a1, a2, A = rm**2, rp**2, mc**2 + D2
                        c1 = -a1 * (a1 - A) / (a1 - a2)
                        c2 = a2 * (a2 - A) / (a1 - a2)
                        return -c1 * np.log(a1) - c2 * np.log(a2)
                    I_alpha_ana = term_a(r10m, r10p, m10) - term_a(r5m, r5p, m5)
                    c1_n = (m10**2 + D2) * (r5m**2 + r5p**2) + (r5m * r5p)**2 - (m5**2 + D2) * (r10m**2 + r10p**2) - (r10m * r10p)**2
                    c0_n = (m10**2 + D2) * (r5m * r5p)**2 - (m5**2 + D2) * (r10m * r10p)**2
                    I_alpha_num, _ = quad(lambda q: q * (c1_n * q + c0_n) / ((q + r10m**2) * (q + r10p**2) * (q + r5m**2) * (q + r5p**2)),
                                          0.0, np.inf, epsabs=0, epsrel=1e-12)
                    check(abs(I_alpha_ana - I_alpha_num) / abs(I_alpha_ana) < 1e-11, f"Closed-form I_alpha vs quad ({s10},{e5},{s5})")
                    F_mt = abs(m10 - m5) * D2 / (r10m * r10p * r5m * r5p)
                    sols[(s10, e5, s5)] = {"m": m_s, "D": D_v, "m10": m10, "m5": m5, "rat_ln2": rat_ln2, "I_alpha": I_alpha_ana, "F_mt": F_mt, "J4": J4_v}
        check(len(sols) == 4 and len(unphys) == 4, f"Expected 4 real + 4 unphysical sign triples, got {len(sols)} + {len(unphys)}")
        check(set(sols.keys()) == {(1, 1, 1), (-1, 1, 1), (1, -1, -1), (-1, -1, -1)}, f"Unexpected real sign triples: {set(sols.keys())}")
        return sols

    # Verify exact 32x32 3-site matrix determinant == exact 3-site channel form-factor formula across ALL 4 real branches (1B-i & 1B-ii)!
    BRANCH_ORDER = [(1, 1, 1), (-1, 1, 1), (1, -1, -1), (-1, -1, -1)]
    sols_q_chk = solve_3site_15(rSig_q, rLam_q, k_sig_lat, k_lam_lat)
    r10p_q, r5p_q = k_sig_lat * rSig_q, k_lam_lat * rLam_q
    max_32_err_all = 0.0
    for br_key in BRANCH_ORDER:
        sol_b = sols_q_chk[br_key]
        C30 = np.zeros((30, 30), dtype=complex)
        for k in range(10):
            C30[k, k] = sol_b["m"]; C30[k, 15 + k] = sol_b["D"]; C30[15 + k, k] = sol_b["D"]; C30[15 + k, 15 + k] = sol_b["m10"]
        for k in range(5):
            C30[10 + k, 10 + k] = sol_b["m"]; C30[10 + k, 25 + k] = sol_b["D"]; C30[25 + k, 10 + k] = sol_b["D"]; C30[25 + k, 25 + k] = sol_b["m5"]
        for lbl_3, Lt, Lb, Rt, yL, yR, c_tL, c_bL, c_tR, c_LR, sgn_L, sgn_R in [
            ("3-site 1B-i",  D_tL_10, D_bL_10, D_tR_5,  0.4 * np.sqrt(2.0), 0.4, 0.5, 0.0, 1.0, 1.0 / np.sqrt(2.0), -1.0, +1.0),
            ("3-site 1B-ii", D_tL_5,  D_bL_5,  D_tR_10, 0.4, 0.4 * np.sqrt(3.0), 0.5, 1.0, 0.5, 0.5, +1.0, -1.0),
        ]:
            th_c = 0.45
            s2_c, sc_c = np.sin(th_c)**2, np.sin(th_c) * np.cos(th_c)
            U4_c = expm(1j * th_c * Xh4)
            tLd, bLd, tRd = U4_c.conj().T @ Lt @ U4_c, U4_c.conj().T @ Lb @ U4_c, U4_c.conj().T @ Rt @ U4_c
            A30 = np.zeros((2, 30), dtype=complex); B30 = np.zeros((30, 2), dtype=complex)
            for k in range(10):
                A30[0, k] = yL * np.trace(tLd.conj().T @ B10[k]); A30[1, k] = yL * np.trace(bLd.conj().T @ B10[k]); B30[k, 0] = yR * np.trace(B10[k].conj().T @ tRd)
            for k in range(5):
                A30[0, 10 + k] = yL * np.trace(tLd.conj().T @ B5[k]); A30[1, 10 + k] = yL * np.trace(bLd.conj().T @ B5[k]); B30[10 + k, 0] = yR * np.trace(B5[k].conj().T @ tRd)
            M32 = np.block([[np.zeros((2, 2), dtype=complex), A30], [B30, C30]])
            H32 = M32.conj().T @ M32
            max_32_err = 0.0
            for qv in [1.0, 20.0, 100.0]:
                _, ld_full = np.linalg.slogdet(qv * np.eye(32) + H32)
                _, ld_comp = np.linalg.slogdet(qv * np.eye(30) + C30.conj().T @ C30)
                ratio_full = np.exp(ld_full - ld_comp)
                G10 = (qv + sol_b["m10"]**2 + sol_b["D"]**2) / ((qv + rSig_q**2) * (qv + r10p_q**2))
                G5  = (qv + sol_b["m5"]**2  + sol_b["D"]**2) / ((qv + rLam_q**2) * (qv + r5p_q**2))
                M10_g = (sol_b["m"] * qv + sol_b["m10"] * (sol_b["m"] * sol_b["m10"] - sol_b["D"]**2)) / ((qv + rSig_q**2) * (qv + r10p_q**2))
                M5_g  = (sol_b["m"] * qv + sol_b["m5"]  * (sol_b["m"] * sol_b["m5"]  - sol_b["D"]**2)) / ((qv + rLam_q**2) * (qv + r5p_q**2))
                G_L0 = G10 if sgn_L < 0 else G5
                G_R0 = G5 if sgn_R > 0 else G10
                dG = G10 - G5
                Pi_tL = 1.0 + yL**2 * (G_L0 + sgn_L * c_tL * s2_c * dG)
                Pi_bL = 1.0 + yL**2 * (G_L0 + sgn_L * c_bL * s2_c * dG)
                Pi_tR = 1.0 + yR**2 * (G_R0 + sgn_R * c_tR * s2_c * dG)
                Mt_sq = (c_LR * sc_c * yL * yR * (M10_g - M5_g))**2
                ratio_ana = (qv**2) * (Pi_tL * Pi_tR + Mt_sq / qv) * Pi_bL
                max_32_err = max(max_32_err, abs(ratio_full - ratio_ana) / abs(ratio_ana))
            max_32_err_all = max(max_32_err_all, max_32_err)
            check(max_32_err < 1e-12, f"Exact 32x32 3-site determinant reduction for {lbl_3} {br_key}")
    print(f"  32x32 3-site exact determinant reduction verified across ALL 4 real sign triples (1B-i & 1B-ii; max_err={max_32_err_all:.2e}); exact closed-form I_alpha matches quad (<1e-11).")

    # Direct FULL non-perturbative CW integral int_0^inf dq q ln det K(q, th) & V''(th0) check
    # (verifying 1-level +88.94% and ALL 4 real 3-site branches directly from full V(th), NOT just O(y^4)!):
    def full_V_15(th, yL, yR, c_tL, c_bL, c_tR, c_LR, sL, sR, G10_f, G5_f, M10_f, M5_f):
        s2_v, sc_v = np.sin(th)**2, np.sin(th) * np.cos(th)
        def integ(q):
            G10_v, G5_v = G10_f(q), G5_f(q)
            dG_v, dM_v = G10_v - G5_v, M10_f(q) - M5_f(q)
            GL0_v = G10_v if sL < 0 else G5_v
            GR0_v = G5_v if sR > 0 else G10_v
            PL0_v, PR0_v = 1.0 + yL**2 * GL0_v, 1.0 + yR**2 * GR0_v
            x1 = yL**2 * sL * c_tL * s2_v * dG_v / PL0_v
            x2 = yL**2 * sL * c_bL * s2_v * dG_v / PL0_v
            x3 = yR**2 * sR * c_tR * s2_v * dG_v / PR0_v
            sum_x = s2_v * dG_v * (sL * (c_tL + c_bL) * yL**2) * (yR**2 * GR0_v - yL**2 * GL0_v) / (PL0_v * PR0_v)
            poly = sum_x + x1 * x2 + x2 * x3 + x3 * x1 + x1 * x2 * x3
            Mt2_v = (c_LR * sc_v * yL * yR * dM_v)**2
            return q * (np.log1p(poly) + np.log1p(Mt2_v / (q * PL0_v * (1.0 + x1) * PR0_v * (1.0 + x3))))
        val, _ = quad(integ, 0.0, np.inf, epsabs=0, epsrel=1e-12, limit=200)
        return -(Nc / (8.0 * np.pi**2)) * val

    cw_cases = [
        ("1-lvl", lambda q: 1.0 / (q + rSig_q**2), lambda q: 1.0 / (q + rLam_q**2),
         lambda q: rSig_q / (q + rSig_q**2), lambda q: rLam_q / (q + rLam_q**2),
         1.0 + (4.0 / 3.0) * I_sq_ana / (((rSig_q - rLam_q)**2) * I_c2_ana),
         (np.sqrt(2.0 * Nc) / np.pi) * rSig_q * rLam_q * np.sqrt(np.log(rSig_q / rLam_q) / (rSig_q**2 - rLam_q**2))),
    ]
    for br_key in BRANCH_ORDER:
        sb = sols_q_chk[br_key]
        cw_cases.append((
            f"3-site {br_key}",
            lambda q, s=sb: (q + s["m10"]**2 + s["D"]**2) / ((q + rSig_q**2) * (q + r10p_q**2)),
            lambda q, s=sb: (q + s["m5"]**2  + s["D"]**2) / ((q + rLam_q**2) * (q + r5p_q**2)),
            lambda q, s=sb: (s["m"]*q + s["m10"]*(s["m"]*s["m10"] - s["D"]**2)) / ((q + rSig_q**2) * (q + r10p_q**2)),
            lambda q, s=sb: (s["m"]*q + s["m5"] *(s["m"]*s["m5"]  - s["D"]**2)) / ((q + rLam_q**2) * (q + r5p_q**2)),
            1.0 + sb["rat_ln2"],
            np.sqrt((Nc / np.pi**2) * ((rSig_q * rLam_q * r10p_q * r5p_q)**2) * sb["J4"]),
        ))
    max_full_cw_err = 0.0
    for nm_fcw, G10_f, G5_f, M10_f, M5_f, enh_exp, fac_i_exp in cw_cases:
        for sub_nm, yLr, yRr, ctL, cbL, ctR, cLR, sL, sR, mult_ex in [
            ("1B-i",  np.sqrt(2.0), 1.0, 0.5, 0.0, 1.0, 1.0/np.sqrt(2.0), -1, +1, 1.0),
            ("1B-ii", 1.0, np.sqrt(3.0), 0.5, 1.0, 0.5, 0.5, +1, -1, np.sqrt(enh_exp)),
        ]:
            yL_f, yR_f, th_f, ep_f = 1e-3 * yLr, 1e-3 * yRr, 0.25, 1e-3
            v0_f = full_V_15(th_f, yL_f, yR_f, ctL, cbL, ctR, cLR, sL, sR, G10_f, G5_f, M10_f, M5_f)
            vp_f = full_V_15(th_f + ep_f, yL_f, yR_f, ctL, cbL, ctR, cLR, sL, sR, G10_f, G5_f, M10_f, M5_f)
            vm_f = full_V_15(th_f - ep_f, yL_f, yR_f, ctL, cbL, ctR, cLR, sL, sR, G10_f, G5_f, M10_f, M5_f)
            c_f = -((vp_f - vm_f) / (2.0 * ep_f)) / np.sin(2.0 * th_f)
            mh2_f = 2.0 * c_f * np.cos(2.0 * th_f) + (vp_f - 2.0 * v0_f + vm_f) / (ep_f**2)
            mt_f = cLR * np.sin(th_f) * np.cos(th_f) * yL_f * yR_f * abs(M10_f(0.0) - M5_f(0.0))
            rel_f = abs(np.sqrt(mh2_f) / mt_f - fac_i_exp * mult_ex) / (fac_i_exp * mult_ex)
            max_full_cw_err = max(max_full_cw_err, rel_f)
            check(rel_f < 5e-5, f"Full non-perturbative CW V''(th0) check for {nm_fcw} {sub_nm}")
    print(f"  Full non-perturbative CW integral int dq q ln det K(q,th) & V''(th0) verified across 1-lvl & ALL 4 real 3-site branches for 1B-i & 1B-ii (max rel_err = {max_full_cw_err:.2e}).")

    # Check degenerate 3-site (m, Delta)-independence at k = k_avg_lat for BOTH det-signs s = +1 and s = -1:
    deg_res = {}
    for s_det in (+1, -1):
        deg_rats = []
        for frac in [0.2, 0.5, 0.8]:
            r_d = 10.0
            m_d = s_det * r_d + frac * (k_avg_lat * r_d - s_det * r_d)
            D2_d = -(m_d - k_avg_lat * r_d) * (m_d - s_det * r_d)
            mc_d = k_avg_lat * r_d + s_det * r_d - m_d
            Isq_d, _ = quad(lambda q: q * ((2.0 * D2_d * (m_d + mc_d) * (q - (m_d * mc_d - D2_d))) / (((q + r_d**2)**2) * ((q + (k_avg_lat * r_d)**2)**2)))**2,
                            0.0, np.inf, epsabs=0, epsrel=1e-12)
            deg_rats.append((4.0 / 3.0) * Isq_d / ((D2_d**2) * J_deg_2lvl(r_d, k_avg_lat)))
        check(max(deg_rats) - min(deg_rats) < 1e-12, f"3-site 1B-ii microscopic (m, Delta)-independence (s={s_det:+d})")
        deg_res[s_det] = deg_rats[0]
    print(f"  3-site channel-difference identity verified to <1e-12; degenerate 1B-ii b_ln2/b_c2 = +{deg_res[+1]*100:.2f}% (s=+1, det>0) / +{deg_res[-1]*100:.2f}% (s=-1, det<0) (both (m,Delta)-indep to <1e-12).")

    # Evaluate SU(4)/Sp(4) 15_adj on matched W_0=0.35 quenched chiral & finite-mass M5 across ALL 4 real 3-site branches:
    f_sp4_jp = uv_results["Sp(4)_2F+3AS (chiral, eta=0 s0=0.4635)"]["f_jp"]
    f_sp4_j0 = uv_results["Sp(4)_2F+3AS (chiral, eta=0 s0=0.4635)"]["f_j0"]
    f_m5_jp = uv_results["Sp(4)_2F+3AS (dyn M5 finite-mass, s0=0.192)"]["f_jp"]
    f_m5_j0 = uv_results["Sp(4)_2F+3AS (dyn M5 finite-mass, s0=0.192)"]["f_j0"]

    for tag, r10m, r5m, f_jp, f_j0 in [
        ("Sp(4) quenched chiral (W_0=0.35: 9.604, 11.468)", rSig_q, rLam_q, f_sp4_jp, f_sp4_j0),
        ("Sp(4) dyn M5 finite-mass (15.196, 15.418)",       0.6762 / 0.0445, 0.6861 / 0.0445, f_m5_jp, f_m5_j0),
    ]:
        mu_cb = 0.5 * (r10m + r5m) * f_jp
        mu_cb0 = 0.5 * (r10m + r5m) * f_j0
        mt_r = mt_msbar_run(mu_cb)
        mt_r0 = mt_msbar_run(mu_cb0)
        fac1_i = (np.sqrt(2.0 * Nc) / np.pi) * r10m * r5m * np.sqrt(np.log(r10m / r5m) / (r10m**2 - r5m**2))
        sols = solve_3site_15(r10m, r5m, k_sig_lat, k_lam_lat)
        J4_v = sols[(1, 1, 1)]["J4"]
        fac2_i = np.sqrt((Nc / np.pi**2) * ((r10m * r5m * (k_sig_lat * r10m) * (k_lam_lat * r5m)) ** 2) * J4_v)
        Isq_1l = ((r10m**2 + r5m**2) / (r10m**2 - r5m**2)) * np.log(r10m**2 / r5m**2) - 2.0
        Ic2_1l = 2.0 * np.log(r10m / r5m) / (r10m**2 - r5m**2)
        enh_1l = 1.0 + (4.0 / 3.0) * Isq_1l / (((r10m - r5m)**2) * Ic2_1l)

        mh1_i, mh2_i = fac1_i * mt_r, fac2_i * mt_r
        mh1_ii = mh1_i * np.sqrt(enh_1l)

        xi_p, xi_0 = (V_EW / f_jp)**2, (V_EW / f_j0)**2
        da_i_p, da_i_0, mh2_ii, enh_2l = {}, {}, {}, {}
        for bk in BRANCH_ORDER:
            eff_r3 = abs(sols[bk]["I_alpha"]) / sols[bk]["F_mt"]
            da_i_p[bk] = (np.sqrt(1.0 - xi_p) / xi_p) * (Nc / (2.0 * np.pi**2)) * (mt_r  * V_EW / M_H**2) * eff_r3
            da_i_0[bk] = (np.sqrt(1.0 - xi_0) / xi_0) * (Nc / (2.0 * np.pi**2)) * (mt_r0 * V_EW / M_H**2) * eff_r3
            enh_2l[bk] = 1.0 + sols[bk]["rat_ln2"]
            mh2_ii[bk] = mh2_i * np.sqrt(enh_2l[bk])

        print(f"\n  [SU(4)/Sp(4) 15_adj: {tag}] (mu_prof={mu_cb/1e3:.2f} TeV, mt={mt_r:.2f} GeV | mu_dT0={mu_cb0/1e3:.2f} TeV, mt0={mt_r0:.2f} GeV)")
        print(f"    Subcase 1B-i  (qL in 10, tR in 5; yL=sqrt(2)yR; ln^2=0):")
        print(f"      1-lvl: m_h^nat = {mh1_i:.1f} GeV (Delta_beta = {(mh1_i/M_H)**2:.1f}) | 2-lvl (all 4 branches): m_h^nat = {mh2_i:.1f} GeV (Delta_beta = {(mh2_i/M_H)**2:.1f})")
        print("      Exact UV-finite 3-site Delta_alpha across ALL 4 real sign triples (s10, e5, s5):")
        for bk in BRANCH_ORDER:
            print(f"        ({bk[0]:+d},{bk[1]:+d},{bk[2]:+d}): f_prof={f_jp/1e3:.3f} TeV -> Da_1Bi={da_i_p[bk]:6.0f} (Da_1Bii={np.sqrt(3)*da_i_p[bk]:6.0f}) | f_dT0={f_j0/1e3:.3f} TeV -> Da_1Bi={da_i_0[bk]:6.0f} (Da_1Bii={np.sqrt(3)*da_i_0[bk]:6.0f})")
        print(f"    Subcase 1B-ii (qL in 5, tR in 10; yR=sqrt(3)yL; ln^2 >= 0):")
        print(f"      1-lvl (+{(enh_1l-1)*100:.2f}%): m_h^nat = {mh1_ii:.1f} GeV (Delta_beta = {(mh1_ii/M_H)**2:.1f})")
        for bk in BRANCH_ORDER:
            print(f"      2-lvl ({bk[0]:+d},{bk[1]:+d},{bk[2]:+d}) (+{(enh_2l[bk]-1)*100:5.2f}%): m_h^nat = {mh2_ii[bk]:5.1f} GeV (Delta_beta = {(mh2_ii[bk]/M_H)**2:4.1f})")

    # =========================================================================
    # 3C. SU(4)/Sp(4) Antisymmetric 6_A = 5(Lambda_CB) + 1(unmeasured singlet M_1)
    # =========================================================================
    print("\n--- 3C. SU(4)/Sp(4) Antisymmetric 6_A = 5(Lambda_CB) + 1(unmeasured M_1) ---")
    # Verify exact 4x4 antisymmetric dressing: A_tR_5 gives m_t == 0; A_tR_1 gives exact MCHM5-like dressing
    for th in [0.2, 0.5]:
        U4 = expm(1j * th * Xh4)
        # In 6_A, dressing acts as U^dag A U^* (antisymmetric 4x4); Sp(4) singlet projection is (1/2) Tr(E0^dag A_d)
        tL_d = U4.conj().T @ A_tL @ U4.conj()
        bL_d = U4.conj().T @ A_bL @ U4.conj()
        tR1_d = U4.conj().T @ A_tR_1 @ U4.conj()
        tR5_d = U4.conj().T @ A_tR_5 @ U4.conj()
        # Singlet overlaps s_X = (1/2) Tr(E0^dag X_d)
        s_tL = 0.5 * np.trace(E0.conj().T @ tL_d)
        s_bL = 0.5 * np.trace(E0.conj().T @ bL_d)
        s_tR1 = 0.5 * np.trace(E0.conj().T @ tR1_d)
        s_tR5 = 0.5 * np.trace(E0.conj().T @ tR5_d)
        check(abs(abs(s_tL)**2 - 0.5 * np.sin(th)**2) < 1e-14, "6_A |tL,1|^2 = s^2/2")
        check(abs(s_bL) < 1e-14, "6_A |bL,1|^2 = 0 (P_LR)")
        check(abs(abs(s_tR1)**2 - np.cos(th)**2) < 1e-14, "6_A |tR1,1|^2 = c^2")
        check(abs(s_tR5) < 1e-14, "6_A A_tR^(5) singlet overlap == 0 => m_t == 0")
    # Also verify exact 8x8 matrix determinant for 6_A = 5 + 1 (A_tR^(5) -> m_t == 0; A_tR^(1) -> exact MCHM5 det)
    B1_6A = E0 / 2.0
    raw6_A = [(make_e(4, i, j) - make_e(4, j, i)) / np.sqrt(2.0) for i in range(4) for j in range(i + 1, 4)]
    proj5_A = [X - np.trace(B1_6A.conj().T @ X) * B1_6A for X in raw6_A]
    U5_6A, _, _ = np.linalg.svd(np.column_stack([X.ravel() for X in proj5_A]), full_matrices=False)
    B5_6A = [U5_6A[:, k].reshape(4, 4) for k in range(5)]
    for nm_6, Rt_6 in [("A_tR^(5)", A_tR_5), ("A_tR^(1)", A_tR_1)]:
        th_6, yL_6, yR_6, M5_6, M1_6 = 0.35, 0.3 * np.sqrt(2.0), 0.3, rLam_q, 0.754
        U6 = expm(1j * th_6 * Xh4)
        tL6, bL6, tR6 = U6.conj().T @ A_tL @ U6.conj(), U6.conj().T @ A_bL @ U6.conj(), U6.conj().T @ Rt_6 @ U6.conj()
        M8 = np.zeros((8, 8), dtype=complex)
        M8[0, 2] = yL_6 * np.trace(tL6.conj().T @ B1_6A); M8[1, 2] = yL_6 * np.trace(bL6.conj().T @ B1_6A)
        M8[2, 0] = yR_6 * np.trace(B1_6A.conj().T @ tR6); M8[2, 2] = M1_6
        for k in range(5):
            M8[0, 3 + k] = yL_6 * np.trace(tL6.conj().T @ B5_6A[k]); M8[1, 3 + k] = yL_6 * np.trace(bL6.conj().T @ B5_6A[k])
            M8[3 + k, 0] = yR_6 * np.trace(B5_6A[k].conj().T @ tR6); M8[3 + k, 3 + k] = M5_6
        sv8 = np.sort(np.linalg.svd(M8, compute_uv=False))
        if nm_6 == "A_tR^(5)":
            check(sv8[1] < 1e-15, "6_A 8x8 A_tR^(5) gives m_t == 0 identically")
        else:
            qv = 10.0; det_8 = np.linalg.det(qv * np.eye(8) + M8.conj().T @ M8).real
            G1_6, G5_6 = 1.0 / (qv + M1_6**2), 1.0 / (qv + M5_6**2)
            M1g_6, M5g_6 = M1_6 / (qv + M1_6**2), M5_6 / (qv + M5_6**2)
            Pi_tL6 = 1.0 + yL_6**2 * (G5_6 + 0.5 * np.sin(th_6)**2 * (G1_6 - G5_6))
            Pi_bL6 = 1.0 + yL_6**2 * G5_6
            Pi_tR6 = 1.0 + yR_6**2 * (G1_6 - np.sin(th_6)**2 * (G1_6 - G5_6))
            Mt6_sq = ((np.sin(th_6) * np.cos(th_6) / np.sqrt(2.0)) * yL_6 * yR_6 * (M1g_6 - M5g_6))**2
            det_8_ana = (qv + M1_6**2) * ((qv + M5_6**2)**5) * (qv**2) * (Pi_tL6 * Pi_tR6 + Mt6_sq / qv) * Pi_bL6
            check(abs(det_8 - det_8_ana) / abs(det_8_ana) < 1e-14, "6_A 8x8 A_tR^(1) exact determinant reduction")

    mu_6A = rLam_q * f_sp4_jp
    mt_6A = mt_msbar_run(mu_6A)
    r1_1lvl = brentq(lambda r1: (np.sqrt(2.0 * Nc) / np.pi) * rLam_q * r1 * np.sqrt(np.log(rLam_q / r1) / (rLam_q**2 - r1**2)) * mt_6A - M_H, 0.05, 5.0)
    r1_2lvl = brentq(lambda r1: np.sqrt((Nc / np.pi**2) * ((rLam_q * r1 * (k_lam_lat * rLam_q) * (k_avg_lat * r1)) ** 2) * J_analytic_4([rLam_q, r1, k_lam_lat * rLam_q, k_avg_lat * r1])) * mt_6A - M_H, 0.05, 5.0)
    mh_6A_deg1 = (np.sqrt(Nc) / np.pi) * rLam_q * mt_6A
    mh_6A_deg2 = mh_6A_deg1 * f_2lvl(k_lam_lat)
    print(f"  4x4 6_A dressing verified (A_tR^(5) => m_t==0; A_tR^(1) => exact (M_Lambda, M_1) MCHM5 form).")
    print(f"  With lattice M_Lambda/f_EW = {rLam_q:.3f} (mt({mu_6A/1e3:.2f} TeV) = {mt_6A:.2f} GeV) and UNMEASURED singlet M_1:")
    print(f"    Exact m_h = {M_H} GeV (Delta_beta = 1) requires M_1/f_EW = {r1_1lvl:.3f} (1-lvl) / {r1_2lvl:.3f} (2-lvl, k_1={k_avg_lat:.3f})")
    print(f"    Implied 5-plet/singlet hierarchy: M_Lambda/M_1 = {rLam_q/r1_1lvl:.1f}x (1-lvl) / {rLam_q/r1_2lvl:.1f}x (2-lvl)")
    print(f"    ATLAS May 2026 singlet VLQ M_1 > 1.40 TeV => f_EW > {MT_VLQ_SINGLET/r1_1lvl/1e3:.2f} TeV (1-lvl) / {MT_VLQ_SINGLET/r1_2lvl/1e3:.2f} TeV (2-lvl)")
    print(f"    If M_1 = M_Lambda ({rLam_q:.2f}): m_h^nat = {mh_6A_deg1:.1f} GeV (1-lvl) / {mh_6A_deg2:.1f} GeV (2-lvl)")


# =============================================================================
# THEOREM 4: CMS 2607.23352 OFF-SHELL AUDIT + 2026 CURVATURE & 2->n / Pbar->n UNITARITY
# =============================================================================
def run_theorem_4():
    print("\n" + "=" * 78)
    print("THEOREM 4: CMS 2607.23352 OFF-SHELL AUDIT + 2026 CURVATURE & 2->n / Pbar->n UNITARITY")
    print("=" * 78)

    # 4A. Exact I=0, J=0 V_L V_L -> V_L V_L partial-wave unitarity audit of CMS Eq. (4)
    def a0_I0_exact(s, F_func):
        def A_amp(x):
            return (x / V_EW**2) * (1.0 - (x / (x - M_H**2)) * F_func(x))
        val_s = 3.0 * A_amp(s) * s
        re_tu, _ = quad(lambda t: np.real(A_amp(t)), -s, 0.0, limit=100)
        im_tu, _ = quad(lambda t: np.imag(A_amp(t)), -s, 0.0, limit=100)
        return (val_s + 2.0 * (re_tu + 1j * im_tu)) / (32.0 * np.pi * s)

    s_lqt = 8.0 * np.pi * V_EW**2
    a0_lqt = abs(a0_I0_exact(s_lqt, lambda x: 0.0))
    check(abs(a0_lqt - 0.5) < 1e-12, "Exact Higgsless LQT unitarity scale check")
    a0_sm_2tev = a0_I0_exact(2000.0**2, lambda x: 1.0).real
    check(abs(a0_sm_2tev - (-5.0 * M_H**2 / (32.0 * np.pi * V_EW**2))) < 2e-4, "SM high-energy limit check")
    print(f"Exact LQT check: |a0(Higgsless, {np.sqrt(s_lqt):.4f} GeV)| = {a0_lqt:.12f} | SM a0(2 TeV) = {a0_sm_2tev:.6f}")

    print("\n[CMS 2607.23352v3 Eq. (4) Perturbative Unitarity Breakdown inside Fit Window (<= 3 TeV)]")
    for Lam_H in [310.0, 870.0, 1500.0, 1720.0, 3000.0]:
        F_cms = lambda x, L=Lam_H: (1.0 + abs(x) / L**2) ** (-2)
        s_u = brentq(lambda s: abs(a0_I0_exact(s, F_cms).real) - 0.5, 500.0**2, 10000.0**2)
        E_u = np.sqrt(s_u)
        a0_3 = a0_I0_exact(3000.0**2, F_cms).real
        check(E_u < 1800.0 and a0_3 > 2.4, f"CMS Eq.(4) violates unitarity below 1.8 TeV at Lambda_H={Lam_H}")
        print(f"  Lambda_H = {Lam_H:6.1f} GeV: |Re a0|=1/2 at sqrt(s_U) = {E_u:7.1f} GeV | a0(3 TeV) = {a0_3:.3f} ({2*a0_3:.1f}x ceiling)")

    xi_u, ms_u, gs_u = 0.05, 1500.0, 200.0
    F_unit = lambda x: (1.0 - xi_u) + xi_u * (x - M_H**2) / (x - ms_u**2 + 1j * ms_u * gs_u * (1.0 if x > 0 else 0.0))
    a0_unit_10 = abs(a0_I0_exact(10000.0**2, F_unit))
    check(a0_unit_10 < 0.15, "Unitary h+sigma restores high-energy unitarity")
    print(f"  Unitary h+sigma asymptote: |a0(10 TeV)| = {a0_unit_10:.4f} (vs CMS(870): {abs(a0_I0_exact(10000.0**2, lambda x: (1.0+abs(x)/870.0**2)**(-2))):.2f})")

    print("\n[Unitary pNGB + Radial-Mode UV Matching Lambda_{H,eff} = sqrt(2/xi) * m_sigma]")
    for desc, xi_b, ms_b in [
        ("Minimal pNGB Run-2 edge (xi=0.0618, m_sigma=0.93 TeV)", 0.0618, MSIG_RUN2_LO),
        ("Minimal pNGB HL-LHC edge (xi=0.0618, m_sigma=1.80 TeV)", 0.0618, MSIG_HLLHC_LO),
        ("SU(2)_2F lattice (xi=0.0615, m_sigma~0.8 M_V=10.4 TeV)", 0.0615, 10400.0),
        ("Sp(4)_2F lattice (prof: xi=0.0593, m_sigma~M_V=7.77 TeV)",  0.0593, 7774.0),
        ("Sp(4)_2F lattice (dT=0: xi=0.0173, m_sigma~M_V=14.38 TeV)", 0.0173, 14384.0),
    ]:
        L_eff = np.sqrt(2.0 / xi_b) * ms_b
        check(L_eff > 5.0 * LAM_H_CMS_COMB_95, f"Viable pNGB well above CMS 870 GeV limit: {desc}")
        print(f"  {desc}: Lambda_H,eff = {L_eff/1e3:.2f} TeV ({L_eff/LAM_H_CMS_COMB_95:.2f}x CMS 870 GeV limit)")

    print("\n[High-Energy Longitudinal gg -> Z_L Z_L Uncancelled-Box Ratio (m_4l > 2 m_t = 345 GeV)]")
    for E in [500.0, 750.0, 1000.0, 1500.0, 2000.0]:
        s = E**2
        Fc = (1.0 + s / LAM_H_CMS_COMB_95**2) ** (-2)
        Fp = (1.0 - s / LAM_H_CMS_COMB_95**2 - 1j * 0.15) ** (-2)
        Fu = F_unit(s)
        r_sm = abs(s / (s - M_H**2) - 1.0) ** 2
        r_c = abs(Fc * s / (s - M_H**2) - 1.0) ** 2 / r_sm
        r_u = abs(Fu * s / (s - M_H**2) - 1.0) ** 2 / r_sm
        print(f"  m_4l={E:6.0f} GeV: |F_CMS(870)|={abs(Fc):.3f}, |F_pole(870)|={abs(Fp):.3f}, |F_h+sig|={abs(Fu):.3f} | uncancelled CMS/SM={r_c:7.1f} vs (h+sig)/SM={r_u:6.1f} (ratio={r_c/r_u:.1f}x)")

    # 4B. 2026 2D Riemannian Scalar-Manifold Curvature Plane (K_pi v^2, K_H v^2)
    k2v_best = minimize(lambda x: chi2_k2v_comb(x[0]), [1.01]).x[0]
    cmin_k2v = chi2_k2v_comb(k2v_best)
    k2v_lo68 = brentq(lambda x: chi2_k2v_comb(x) - (cmin_k2v + 1.0), 0.5, k2v_best)
    k2v_hi68 = brentq(lambda x: chi2_k2v_comb(x) - (cmin_k2v + 1.0), k2v_best, 1.5)
    k2v_lo95 = brentq(lambda x: chi2_k2v_comb(x) - (cmin_k2v + DC2_95_2SIDED), 0.4, k2v_best)
    k2v_hi95 = brentq(lambda x: chi2_k2v_comb(x) - (cmin_k2v + DC2_95_2SIDED), k2v_best, 1.6)

    rng = np.random.default_rng(20261228)
    N_MC = 250000
    def r_asym(mu, slo, shi, n):
        u = rng.normal(0.0, 1.0, n)
        return mu + np.where(u < 0.0, u * slo, u * shi)
    kV_mc = r_asym(KV_OBS, KV_ERR_LO, KV_ERR_HI, N_MC)
    k2V_mc = r_asym(k2v_best, k2v_best - k2v_lo68, k2v_hi68 - k2v_best, N_MC)
    Kpi_mc = 1.0 - kV_mc**2
    KH_mc = kV_mc**2 - k2V_mc
    dK_mc = Kpi_mc - KH_mc

    def chi2_const_K(Kv2):
        if Kv2 >= 1.0:
            return 1e9
        kV = np.sqrt(1.0 - Kv2)
        k2V = 1.0 - 2.0 * Kv2
        skv = KV_ERR_LO if kV < KV_OBS else KV_ERR_HI
        return ((kV - KV_OBS) / skv) ** 2 + chi2_k2v_comb(k2V)

    K_best = minimize(lambda x: chi2_const_K(x[0]), [0.0]).x[0]
    cmin_K = chi2_const_K(K_best)
    K_lo95 = brentq(lambda x: chi2_const_K(x) - (cmin_K + DC2_95_2SIDED), -0.3, K_best)
    K_hi95 = brentq(lambda x: chi2_const_K(x) - (cmin_K + DC2_95_2SIDED), K_best, 0.3)
    sig_cust = np.hypot(K2W_VBS_SIG, K2Z_VBS_SIG)

    print("\n[2026 2D Scalar-Manifold Curvature Plane (ATLAS 2608.07332 + HH 2602.23991 + CMS VBS 2604.24531)]")
    print(f"  Combined HH + VBS VVH kappa_2V = {k2v_best:.4f} (+{k2v_hi68-k2v_best:.4f}/-{k2v_best-k2v_lo68:.4f}), 95% CL = [{k2v_lo95:.4f}, {k2v_hi95:.4f}]")
    print(f"  K_pi * v^2 = {np.median(Kpi_mc):+.4f}, 68%=[{np.percentile(Kpi_mc,16):+.4f}, {np.percentile(Kpi_mc,84):+.4f}], 95%=[{np.percentile(Kpi_mc,2.5):+.4f}, {np.percentile(Kpi_mc,97.5):+.4f}]")
    print(f"  K_H  * v^2 = {np.median(KH_mc):+.4f}, 68%=[{np.percentile(KH_mc,16):+.4f}, {np.percentile(KH_mc,84):+.4f}], 95%=[{np.percentile(KH_mc,2.5):+.4f}, {np.percentile(KH_mc,97.5):+.4f}]")
    print(f"  Corr(K_pi, K_H) = {np.corrcoef(Kpi_mc, KH_mc)[0,1]:.4f} | (K_pi - K_H)*v^2 95% = [{np.percentile(dK_mc,2.5):+.4f}, {np.percentile(dK_mc,97.5):+.4f}]")
    print(f"  Custodial curvature splitting (K_HW - K_HZ)*v^2 = 0.00 +/- {sig_cust:.3f} (95% CL: +/- {1.959964*sig_cust:.3f})")
    print(f"  Constant-curvature K_pi=K_H=K: K*v^2 = {K_best:+.4f}, 95% CL = [{K_lo95:+.4f}, {K_hi95:+.4f}] => f_+ > {V_EW/np.sqrt(K_hi95)/1e3:.3f} TeV, f_- > {V_EW/np.sqrt(-K_lo95)/1e3:.3f} TeV")

    M_s4 = np.array([[1.0, np.sqrt(3.0) / 2.0], [np.sqrt(3.0) / 2.0, 0.0]])
    eigs_s4 = np.sort(np.linalg.eigvalsh(M_s4))
    check(np.allclose(eigs_s4, [-0.5, 1.5]), "Coupled 2x2 curvature matrix S^4 eigenvalues")
    for lbl, Kp, KH in [
        ("Constant curvature +95% edge (S^4/S^5)", K_hi95, K_hi95),
        ("Constant curvature -95% edge (SO(4,1)/SO(4))", K_lo95, K_lo95),
        ("Max |K_H| edge (K_pi=0, K_H=-0.280)", 0.0, np.percentile(KH_mc, 2.5)),
        ("Max |K_H| edge (K_pi=0, K_H=+0.273)", 0.0, np.percentile(KH_mc, 97.5)),
    ]:
        lmax = 0.5 * (abs(Kp) + np.sqrt(Kp**2 + 3.0 * KH**2)) / V_EW**2
        Eu = np.sqrt(8.0 * np.pi / lmax) / 1e3
        print(f"  Coupled 2->2 Curvature Ceiling [{lbl}]: E_U = {Eu:.3f} TeV")

    # 4C. Exact 2512.13612v2 Eqs. (37)-(50) true 2->n & multi-particle Pbar->n inelastic unitarity: SMEFT O_6 vs HEFT h^3
    def dfact(n):
        if n <= 0:
            return 1
        r = 1
        for k in range(n, 0, -2):
            r *= k
        return r

    def apply_op(terms, k_times):
        cur = dict(terms)
        for _ in range(k_times):
            nxt = {}
            for p, c in cur.items():
                if p == 0 or c == 0:
                    continue
                nxt[p - 2] = nxt.get(p - 2, Fraction(0)) + c * p
            cur = nxt
        return cur

    def eval_d(terms, a_times):
        cur = dict(terms)
        for _ in range(a_times):
            nxt = {}
            for p, c in cur.items():
                if p == 0 or c == 0:
                    continue
                nxt[p - 1] = nxt.get(p - 1, Fraction(0)) + c * p
            cur = nxt
        return sum(cur.values(), Fraction(0))

    poly_smeft = {6: Fraction(1, 16), 4: Fraction(-3, 16), 2: Fraction(3, 16), 0: Fraction(-1, 16)}
    poly_heft = {3: Fraction(1, 2), 2: Fraction(-3, 2), 1: Fraction(3, 2), 0: Fraction(-1, 2)}

    check(eval_d(apply_op(poly_smeft, 4), 0) == 0, "SMEFT O_6 D_{0,8} vanishes identically")
    check(eval_d(apply_op(poly_heft, 4), 0) == -18, "HEFT h^3 D_{0,8} = -18")
    check(eval_d(apply_op(poly_heft, 5), 0) == 135, "HEFT h^3 D_{0,10} = +135")

    lam_aci = M_H**2 / V_EW**2
    N_ngb = 3
    def build_D_table(poly, max_a=24, max_k=12):
        tbl = {}
        for k in range(max_k + 1):
            t_k = apply_op(poly, k)
            for a in range(max_a + 1):
                tbl[(a, 2 * k)] = float(eval_d(t_k, a))
        return tbl

    D_smeft = build_D_table(poly_smeft, max_a=30, max_k=15)
    D_heft = build_D_table(poly_heft, max_a=30, max_k=15)

    def kappa_ab(abar, bbar, w, D_tbl, dk, P_max=18):
        Pbar = abar + bbar
        C = (dfact(2 * bbar - 1) * (Pbar - 1)
             / (64.0 * np.pi**2 * factorial(abar) * factorial(bbar)
                * (factorial(Pbar - 1) ** 2) * dfact(N_ngb - 2 + 2 * bbar)))
        d_b = bbar % 2
        tot = 0.0
        for P in range(2, P_max + 1):
            alpha_P = 0.0
            for b_out in range(d_b, P + 1, 2):
                a_out = P - b_out
                if P == Pbar and a_out == abar and b_out == bbar:
                    continue
                D_val = D_tbl[(abar + a_out, bbar + b_out)] * dk * lam_aci
                if D_val == 0.0:
                    continue
                coeff = dfact(bbar + b_out - 1) * dfact(bbar + b_out + N_ngb - 2) / (factorial(a_out) * factorial(b_out))
                alpha_P += coeff * (D_val**2)
            if alpha_P > 0.0:
                tot += ((P - 1) * (w ** (P + Pbar - 4)) / (factorial(P - 1) ** 2)) * alpha_P
        return C * tot

    for ch_conv, dk_conv in [((1, 1), 5.1), ((2, 2), 5.1), ((4, 3), 1.0)]:
        lw16 = brentq(lambda x: kappa_ab(ch_conv[0], ch_conv[1], np.exp(x), D_heft, dk_conv, P_max=16) - 1.0, np.log(1e-4), np.log(100.0))
        lw20 = brentq(lambda x: kappa_ab(ch_conv[0], ch_conv[1], np.exp(x), D_heft, dk_conv, P_max=20) - 1.0, np.log(1e-4), np.log(100.0))
        check(abs(np.sqrt(np.exp(lw16)) - np.sqrt(np.exp(lw20))) < 1e-6, f"HEFT series convergence P_max=16 vs 20 at {ch_conv}")

    chs_2ton = [(2, 0), (0, 2), (1, 1)]
    chs_pbar8 = [(a, Pbar - a) for Pbar in range(2, 9) for a in range(Pbar + 1)]
    print("\n[2512.13612v2 True 2->n (Pbar=2) vs Multi-Particle Pbar->n (Pbar<=8) Unitarity Ceilings]")
    for dk_lbl, dk in [("kappa_lambda=+6.10 (dk=+5.10)", KLAM_95_HI - 1.0),
                       ("kappa_lambda=-0.71 (dk=-1.71)", KLAM_95_LO - 1.0),
                       ("HL-LHC benchmark (dk=+1.00)",   1.0)]:
        def min_ceiling(chs, D_tbl):
            best_E, best_ch = np.inf, None
            for ch in chs:
                try:
                    lw = brentq(lambda x: kappa_ab(ch[0], ch[1], np.exp(x), D_tbl, dk, P_max=18) - 1.0,
                                np.log(1e-4), np.log(1e4))
                    E = 4.0 * np.pi * V_EW * np.sqrt(np.exp(lw)) / 1e3
                    if E < best_E:
                        best_E, best_ch = E, ch
                except ValueError:
                    pass
            return best_E, best_ch

        E_s2, ch_s2 = min_ceiling(chs_2ton, D_smeft)
        E_h2, ch_h2 = min_ceiling(chs_2ton, D_heft)
        E_h4, _     = min_ceiling([(2, 2)], D_heft)
        E_s8, ch_s8 = min_ceiling(chs_pbar8, D_smeft)
        E_h8, ch_h8 = min_ceiling(chs_pbar8, D_heft)
        check(abs(E_s2 - E_s8) < 1e-9 and ch_s2 == (2, 0), f"SMEFT O_6 minimum is at true 2->n (2,0) for {dk_lbl}")
        check(E_h2 < E_s2 / 1.55, f"True 2->n HEFT ceiling >1.55x below SMEFT at {dk_lbl}")
        check(E_h8 < E_s8 / 2.25, f"Multi-particle Pbar<=8 HEFT ceiling >2.25x below SMEFT at {dk_lbl}")
        print(f"  {dk_lbl:30s}:")
        print(f"    True 2->n (Pbar=2):        SMEFT O_6 = {E_s2:6.3f} TeV {ch_s2} | HEFT h^3 = {E_h2:5.3f} TeV {ch_h2} (ratio = {E_s2/E_h2:.2f}x)")
        print(f"    Multi-particle (Pbar<=8):  SMEFT O_6 = {E_s8:6.3f} TeV {ch_s8} | HEFT h^3 = {E_h8:5.3f} TeV {ch_h8} (ratio = {E_s8/E_h8:.2f}x; 4->n (2,2) = {E_h4:5.3f} TeV)")


def main():
    t0 = time.perf_counter()
    run_theorem_1()
    uv_res = run_theorem_2()
    run_theorem_3(uv_res)
    run_theorem_4()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL CHECKS PASSED DETERMINISTICALLY IN {dt:.2f} s (exit code 0).")
    print("=" * 78)


if __name__ == "__main__":
    main()
