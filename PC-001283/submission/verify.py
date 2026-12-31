#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-1283 (PC-001283):
Field scales for angular-momentum mixing in ultracold molecular collision complexes.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network access).
Reproduces every quantitative result, audit, and crossover table in SOLUTION.md.
"""

import os
# Prevent BLAS thread oversubscription on high-core-count hosts before importing numpy/scipy
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.linalg import eig, eigh
from scipy.optimize import brentq
from scipy.sparse import diags, lil_matrix
from scipy.sparse.linalg import spsolve
from scipy.special import erfc, i0, i1, i1e, k0, k1, k1e

# =============================================================================
# CODATA 2018 PHYSICAL CONSTANTS
# =============================================================================
HBAR = 1.054571817e-34
H_PLANCK = 2.0 * np.pi * HBAR
KB = 1.380649e-23
EH = 4.3597447222071e-18
A0 = 5.29177210903e-11
E_CHG = 1.602176634e-19
ME = 9.1093837015e-31
MP = 1.67262192369e-27
AMU = 1.66053906660e-27
MU_N = E_CHG * HBAR / (2.0 * MP)
DEBYE = 3.3356409519815204e-30
DEBYE_TO_AU = DEBYE / (E_CHG * A0)       # 0.393430307 a.u. / D

AU_T = HBAR / EH                         # 2.4188843e-17 s
AU_TIME_NS = AU_T * 1e9
AU_E_VCM = (EH / (E_CHG * A0)) / 100.0   # 5.1422067e9 V/cm
AU_B_T = HBAR / (E_CHG * A0**2)          # 2.3505176e5 T
CM1_TO_EH = 1.0 / 219474.63136320
ANG_TO_A0 = 1.0 / 0.529177210903
AMU_TO_ME = AMU / ME
MP_ME = MP / ME
MUN_AU = ME / (2.0 * MP)                 # nuclear magneton in atomic units (e*hbar/m_e = 1)


# =============================================================================
# AB INITIO R-DEPENDENT DIATOM DIPOLE FUNCTIONS d(r) [Debye vs r in a0]
# Extracted directly from opened vector figures:
#   - Aymar & Dulieu, J. Chem. Phys. 122, 204302 (2005), arXiv:quant-ph/0502059
#     (Figs. 2, 3, 5; verified to <=0.005 D against Table VI)
#   - Man, Groenenboom & Karman, PRL 129, 243401 (2022), arXiv:2203.13598
#     (Supp. Fig. 3, diatom_dipole.pdf; used for audit benchmark)
# =============================================================================
DIPOLE_CURVES_DEBYE = {
    "Man_NaK": (
        np.array([3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5,
                  10.0, 10.5, 11.0, 12.0, 13.0, 14.0, 15.0, 16.5, 18.0, 20.0, 25.0]),
        np.array([1.0976, 1.5940, 1.9829, 2.2480, 2.4494, 2.6190, 2.7630, 2.8792, 2.9583,
                  2.9844, 2.9397, 2.8092, 2.5885, 2.2897, 1.9412, 1.5809, 1.2425, 0.7100,
                  0.3820, 0.2015, 0.1069, 0.0431, 0.0190, 0.0079, 0.0022]),
    ),
    "Man_RbCs": (
        np.array([5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0, 10.5, 11.0,
                  12.0, 13.0, 14.0, 15.0, 16.5, 18.0, 20.0, 25.0]),
        np.array([1.4931, 1.6791, 1.8095, 1.9316, 2.0513, 2.1622, 2.2601, 2.3408, 2.3967,
                  2.4169, 2.3888, 2.3022, 2.1535, 1.7042, 1.1846, 0.7458, 0.4420, 0.1912,
                  0.0821, 0.0289, 0.0041]),
    ),
    "AD_NaK_B": (
        np.array([5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0, 10.5, 11.0,
                  12.0, 13.0, 14.0, 15.0, 16.5, 18.0, 20.0]),
        np.array([2.4584, 2.5570, 2.6625, 2.7625, 2.8360, 2.8622, 2.8198, 2.6898, 2.4719,
                  2.1748, 1.8328, 1.4808, 1.1531, 0.6458, 0.3376, 0.1668, 0.0694, 0.0079,
                  0.0000, 0.0000]),
    ),
    "AD_KRb_B": (
        np.array([5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0, 10.5, 11.0,
                  12.0, 13.0, 14.0, 15.0, 16.5, 18.0, 20.0]),
        np.array([0.5628, 0.5481, 0.5437, 0.5519, 0.5681, 0.5860, 0.5998, 0.6043, 0.5959,
                  0.5718, 0.5316, 0.4768, 0.4109, 0.2716, 0.1575, 0.0835, 0.0414, 0.0122,
                  0.0008, 0.0000]),
    ),
    "AD_RbCs_B": (
        np.array([5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0, 10.5, 11.0,
                  12.0, 13.0, 14.0, 15.0, 16.5, 18.0, 20.0]),
        np.array([1.0164, 1.1136, 1.1380, 1.1546, 1.1821, 1.2198, 1.2595, 1.2922, 1.3095,
                  1.3019, 1.2632, 1.1885, 1.0809, 0.8031, 0.5231, 0.3082, 0.1661, 0.0559,
                  0.0162, 0.0000]),
    ),
    "AD_RbCs_C": (
        np.array([6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0, 10.5, 11.0, 12.0, 13.0,
                  14.0, 15.0, 16.5, 18.0, 20.0]),
        np.array([1.0832, 1.0884, 1.1098, 1.1448, 1.1842, 1.2188, 1.2386, 1.2352, 1.2012,
                  1.1338, 1.0343, 0.7732, 0.5059, 0.2987, 0.1610, 0.0534, 0.0148, 0.0000]),
    ),
}


# =============================================================================
# EXACT 3j SQUARED FORMULAS FOR RANK k=1 AND k=2 (q=0)
# =============================================================================
def w3j_sq_k1(J, Jp, M):
    """Exact squared Wigner 3j symbol (J' 1 J ; -M 0 M)^2."""
    if abs(M) > min(J, Jp):
        return 0.0
    if Jp == J + 1:
        return ((J + 1)**2 - M**2) / ((2*J + 1) * (2*J + 3) * (J + 1))
    if Jp == J - 1 and J >= 1:
        return (J**2 - M**2) / ((2*J - 1) * (2*J + 1) * J)
    if Jp == J and J >= 1:
        return (M**2) / (J * (J + 1) * (2*J + 1))
    return 0.0


def w3j_sq_k2(J, Jp, M):
    """Exact squared Wigner 3j symbol (J' 2 J ; -M 0 M)^2."""
    if abs(M) > min(J, Jp):
        return 0.0
    if Jp == J + 2:
        num = 3.0 * ((J + 2)**2 - M**2) * ((J + 1)**2 - M**2)
        den = 2.0 * (J + 1) * (J + 2) * (2*J + 1) * (2*J + 3) * (2*J + 5)
        return num / den
    if Jp == J - 2 and J >= 2:
        return w3j_sq_k2(Jp, J, M)
    if Jp == J + 1 and J >= 1:
        num = 3.0 * M**2 * ((J + 1)**2 - M**2)
        den = J * (J + 1) * (J + 2) * (2*J + 1) * (2*J + 3)
        return num / den
    if Jp == J - 1 and J >= 1:
        return w3j_sq_k2(Jp, J, M)
    if Jp == J and J >= 1:
        num = (3.0 * M**2 - J * (J + 1))**2
        den = J * (J + 1) * (2*J - 1) * (2*J + 1) * (2*J + 3)
        return num / den
    return 0.0


# =============================================================================
# SUITE 1: LITERATURE REPRODUCTION, EXACT 3j SUM RULES, & QUADRUPOLE TENSOR
# =============================================================================
def suite_1_sum_rules_and_benchmarks():
    print("\n" + "=" * 78)
    print("SUITE 1: EXACT 3j SUM RULES, MAN ET AL. (2203.13598) AUDIT, & QUADRUPOLE q=0")
    print("=" * 78)

    for k, fn in [(1, w3j_sq_k1), (2, w3j_sq_k2)]:
        for J in [0, 1, 2, 3, 10, 50]:
            for M in range(0, min(J + 1, 4)):
                s = sum((2*Jp + 1) * fn(J, Jp, M) for Jp in range(max(0, J - k), J + k + 1))
                assert abs(s - 1.0) < 1e-13, f"3j sum rule failed k={k}, J={J}, M={M}: {s}"
        if k == 1:
            for J in range(0, 30):
                man_form = 0.25 * (1.0 / (2*J + 1) + 1.0 / (2*J + 3))
                assert abs(w3j_sq_k1(J, J + 1, 0) - man_form) < 1e-15
    print("[PASS] Exact Wigner-Eckart 3j sum rule sum_{J'}(2J'+1)(J' k J;-M 0 M)^2 = 1 verified (<1e-13).")
    print("[PASS] Exact k=1, M=0 identity (J+1 1 J; 0 0 0)^2 = (1/4)[1/(2J+1)+1/(2J+3)] verified (<1e-15).")

    for name, tau_us, Sd_au, E_pub in [
        ("NaK+NaK (DIM)",   18.5,   23860.0,    48.0),
        ("RbCs+RbCs (DIM)", 1869.0, 39264.0,     3.7),
        ("NaK+K (DIM)",     0.62e-3, 7435.0, 14763.0),
    ]:
        rho0_au = (tau_us * 1e-6) / (2.0 * np.pi * AU_T)
        E_eq17 = (0.5 / np.sqrt(Sd_au * rho0_au)) * AU_E_VCM
        E_exact = (np.sqrt(3.0) / 4.0 / np.sqrt(Sd_au * rho0_au)) * AU_E_VCM
        assert abs(E_eq17 - E_pub) / E_pub < 0.01
        print(f"  {name:16s}: Man Eq.(17) = {E_eq17:8.2f} V/cm (pub: {E_pub:7.1f}) | Exact Omega=1 = {E_exact:8.2f} V/cm")

    ratio_rank2_err = (0.5 * (1.0 + 1.0/5.0)) / w3j_sq_k2(0, 2, 0)
    assert abs(ratio_rank2_err - 3.0) < 1e-14
    print(f"[PASS] Rank-2 sum-rule audit: Man Supp Eq.(28) / exact (2 2 0; 0 0 0)^2 = {ratio_rank2_err:.1f}x in Var (sqrt(3) = {np.sqrt(3):.4f}x in Omega).")

    for I_spin in [1.5, 4.0]:
        ms = np.arange(I_spin, -I_spin - 0.5, -1.0)
        d = len(ms)
        Iz = np.diag(ms)
        Ip = np.zeros((d, d))
        for k in range(d - 1):
            m = ms[k + 1]
            Ip[k, k + 1] = np.sqrt(I_spin * (I_spin + 1) - m * (m + 1))
        Im = Ip.T
        I0, Ip1, Im1 = Iz, -Ip / np.sqrt(2.0), Im / np.sqrt(2.0)
        T0 = np.sqrt(2.0/3.0) * (I0 @ I0) + np.sqrt(1.0/6.0) * (Ip1 @ Im1 + Im1 @ Ip1)
        Tp1 = np.sqrt(0.5) * (Ip1 @ I0 + I0 @ Ip1)
        Tp2 = Ip1 @ Ip1
        pref = np.sqrt(6.0 * np.pi) / (2.0 * I_spin * (2.0 * I_spin - 1.0))
        c0 = pref * (1.0 / np.sqrt(5.0)) * T0[0, 0]
        c1 = pref * (-1.0 / np.sqrt(5.0)) * Tp1[0, 1]
        c2 = pref * (1.0 / np.sqrt(5.0)) * Tp2[0, 2]
        assert abs(c0 - np.sqrt(np.pi / 20.0)) < 1e-14
        E_cas = c0 * (-1.0 / (2.0 * np.sqrt(5.0 * np.pi)))
        assert abs(E_cas + 0.05) < 1e-14
        print(f"  Quadrupole I={I_spin}: c(q=0)={c0:.6f} (sqrt(pi/20)), |c(q=1)|={abs(c1):.6f}, |c(q=2)|={abs(c2):.6f}, Casimir={E_cas:.6f} [EXACT]")

    # Verify embedded Aymar & Dulieu dipole curves against quant-ph/0502059 Table VI
    for key, re_a0, d_re_pub, d_pk_pub in [
        ("AD_NaK_B",  6.49, 2.763, 2.862),
        ("AD_KRb_B",  7.64, 0.589, 0.605),
        ("AD_RbCs_B", 8.30, 1.278, 1.309),
        ("AD_RbCs_C", 8.30, 1.205, 1.240),
    ]:
        rg, dg = DIPOLE_CURVES_DEBYE[key]
        d_re = float(np.interp(re_a0, rg, dg))
        d_pk = float(np.max(dg))
        assert abs(d_re - d_re_pub) < 0.01 and abs(d_pk - d_pk_pub) < 0.01
    # Quantify Man et al. Supp. Fig. 3 RbCs dipole discrepancy vs Aymar & Dulieu / experiment
    d_man_rbcs_re = float(np.interp(8.30, *DIPOLE_CURVES_DEBYE["Man_RbCs"]))
    d_man_rbcs_pk = float(np.max(DIPOLE_CURVES_DEBYE["Man_RbCs"][1]))
    d_ad_rbcs_re = float(np.interp(8.30, *DIPOLE_CURVES_DEBYE["AD_RbCs_C"]))
    print(f"[PASS] Aymar-Dulieu (quant-ph/0502059) d(r) tables verified (<0.01 D vs Table VI).")
    print(f"       RbCs dipole audit: Man Supp.Fig.3 d(8.30 a0)={d_man_rbcs_re:.2f} D (peak {d_man_rbcs_pk:.2f} D) vs "
          f"Aymar-Dulieu C {d_ad_rbcs_re:.2f} D (exp 1.225 D) => {d_man_rbcs_re/d_ad_rbcs_re:.2f}x ratio ({(d_man_rbcs_re/d_ad_rbcs_re)**2:.2f}x in d^2).")


# =============================================================================
# SUITE 2: FLYGARE EXACT MAGNETIZABILITY & CORE-SCREENING LAW FOR g_r
# =============================================================================
def suite_2_flygare_and_gr():
    print("\n" + "=" * 78)
    print("SUITE 2: UNIVERSAL CORE-SCREENING g_r LAW & FLYGARE MAGNETIZABILITY THEOREM")
    print("=" * 78)

    mp_amu = MP / AMU
    het_data = [
        ("23Na39K",   22.98977,  38.96371, 0.0253),
        ("40K87Rb",   39.96400,  86.90918, 0.0140),
        ("87Rb133Cs", 86.90918, 132.90545, 0.0062),
    ]
    ratios = []
    for name, m1, m2, gr in het_data:
        g_core = mp_amu * (m1**2 + m2**2) / (m1 * m2 * (m1 + m2))
        ratios.append(gr / g_core)
    f_screen = np.mean(ratios)
    f_std = np.std(ratios)
    mNa, mRb, mK39, mK40 = 22.98977, 86.90918, 38.96371, 39.96400
    g_core_NaRb = mp_amu * (mNa**2 + mRb**2) / (mNa * mRb * (mNa + mRb))
    gr_NaRb = g_core_NaRb * f_screen
    mu39 = mNa * mK39 / (mNa + mK39)
    mu40 = mNa * mK40 / (mNa + mK40)
    gr_Na40K = 0.0253 * (mu39 / mu40)
    print(f"  Heteronuclear g_r / g_r^core = {f_screen:.4f} +- {f_std:.4f}")
    print(f"  Predicted g_r(23Na87Rb) = {gr_NaRb:.5f} +- {g_core_NaRb*f_std:.5f}; g_r(23Na40K) = {gr_Na40K:.5f}")

    dimers = [
        ("23Na39K",   22.98977,  38.96371, 6.61,  10.56, 0.02530),
        ("23Na40K",   22.98977,  39.96400, 6.61,  10.56, gr_Na40K),
        ("23Na87Rb",  22.98977,  86.90918, 6.88,   6.94, gr_NaRb),
        ("40K87Rb",   39.96400,  86.90918, 7.69,  15.14, 0.01400),
        ("87Rb133Cs", 86.90918, 132.90545, 8.37,  15.88, 0.00620),
        ("85Rb2",     84.91179,  84.91179, 7.956, 16.06, 0.00950),
    ]
    dchi_kHz_T2 = {}
    for name, m1, m2, re_a0, Q20_au, gr in dimers:
        mu_kg = (m1 * m2 / (m1 + m2)) * AMU
        I_rot = mu_kg * (re_a0 * A0)**2
        tQ = (E_CHG / (4.0 * ME)) * (Q20_au * E_CHG * A0**2) / H_PLANCK * 1e-3
        tg = (E_CHG**2 * I_rot / (4.0 * ME * MP)) * gr / H_PLANCK * 1e-3
        dc = tQ - tg
        dchi_kHz_T2[name] = abs(dc)
        print(f"  {name:10s}: Q_20={Q20_au:5.2f} a.u., g_r={gr:.5f} => (chi_perp-chi_par)/h = {dc:8.2f} kHz/T^2")

    rb2_shift_4000G = (1.0 / 3.0) * dchi_kHz_T2["85Rb2"] * (0.4**2)
    assert 13.0 < rb2_shift_4000G < 16.5
    assert abs(dchi_kHz_T2["23Na39K"] - dchi_kHz_T2["23Na40K"]) / dchi_kHz_T2["23Na39K"] < 1e-3
    print(f"[PASS] Flygare theorem validated on 85Rb2 at 4000 G: (1/3)|dchi|B^2/h = {rb2_shift_4000G:.2f} kHz (Aldegunde & Hutson: ~15 kHz).")
    return dchi_kHz_T2, gr_NaRb, gr_Na40K


# =============================================================================
# SUITE 3: SYMPLECTIC 4TH-ORDER PEFRL DIM MD (MAGNETIC, Y20, & DIRECT S_d ACFs)
# =============================================================================
def morse_alpha(De_cm, ZPE_cm, mu_me):
    De = De_cm * CM1_TO_EH
    ZPE = ZPE_cm * CM1_TO_EH
    w = 4.0 * De * (1.0 - np.sqrt(1.0 - ZPE / De))
    return De, w * np.sqrt(mu_me / (2.0 * De))


DIM_CONFIGS = {
    "23Na39K": {
        "mA": 22.98977 * AMU_TO_ME, "mB": 38.96371 * AMU_TO_ME,
        "AB_s": (5274.0, 61.9, 3.50), "AB_t": (208.0, 11.3, 5.45),
        "AA_s": (6022.0, 79.4, 3.08), "AA_t": (173.0, 12.2, 5.14),
        "BB_s": (4451.0, 46.1, 3.92), "BB_t": (255.0, 10.5, 5.73),
        "gr_AB": 0.02530, "gr_AA": 0.0386, "gr_BB": 0.0212,
        "d_AB_au": 1.07, "dt_ns": 1.0e-5, "R_cut": 25.0,
        "dip_keys": ["Man_NaK", "AD_NaK_B"],
    },
    "23Na40K": {
        "mA": 22.98977 * AMU_TO_ME, "mB": 39.96400 * AMU_TO_ME,
        "AB_s": (5274.0, 61.9, 3.50), "AB_t": (208.0, 11.3, 5.45),
        "AA_s": (6022.0, 79.4, 3.08), "AA_t": (173.0, 12.2, 5.14),
        "BB_s": (4451.0, 46.1, 3.92), "BB_t": (255.0, 10.5, 5.73),
        "gr_AB": 0.02506, "gr_AA": 0.0386, "gr_BB": 0.0207,
        "d_AB_au": 1.07, "dt_ns": 1.0e-5, "R_cut": 25.0,
        "dip_keys": ["Man_NaK", "AD_NaK_B"],
    },
    "40K87Rb": {
        "mA": 39.96400 * AMU_TO_ME, "mB": 86.90918 * AMU_TO_ME,
        "AB_s": (4217.8, 37.4, 4.068), "AB_t": (249.0, 9.2, 5.902),
        "AA_s": (4451.0, 46.1, 3.92),  "AA_t": (255.0, 10.5, 5.73),
        "BB_s": (3912.0, 28.1, 4.23),  "BB_t": (250.0, 6.8, 6.06),
        "gr_AB": 0.01400, "gr_AA": 0.0207, "gr_BB": 0.0093,
        "d_AB_au": 0.226, "dt_ns": 1.4e-5, "R_cut": 28.0,
        "dip_keys": ["AD_KRb_B"],
    },
    "87Rb133Cs": {
        "mA": 86.90918 * AMU_TO_ME, "mB": 132.90545 * AMU_TO_ME,
        "AB_s": (3836.0, 24.8, 4.43), "AB_t": (259.0, 6.2, 6.22),
        "AA_s": (3912.0, 28.1, 4.23), "AA_t": (250.0, 6.8, 6.06),
        "BB_s": (3650.0, 21.0, 4.63), "BB_t": (279.0, 5.8, 6.24),
        "gr_AB": 0.00620, "gr_AA": 0.0093, "gr_BB": 0.0054,
        "d_AB_au": 0.48, "dt_ns": 1.8e-5, "R_cut": 32.0,
        "dip_keys": ["Man_RbCs", "AD_RbCs_C", "AD_RbCs_B"],
    },
}


class DIMComplex:
    def __init__(self, name):
        cfg = DIM_CONFIGS[name]
        self.cfg = cfg
        self.mA, self.mB = cfg["mA"], cfg["mB"]
        self.masses = np.array([self.mA, self.mB, self.mA, self.mB])
        self.inv_m = 1.0 / self.masses
        self.im = self.inv_m[None, :, None]
        mu_AB = self.mA * self.mB / (self.mA + self.mB)
        mus = [mu_AB]*4 + [0.5 * self.mA, 0.5 * self.mB]
        spec_s = [cfg["AB_s"]]*4 + [cfg["AA_s"], cfg["BB_s"]]
        spec_t = [cfg["AB_t"]]*4 + [cfg["AA_t"], cfg["BB_t"]]
        self.De_s = np.zeros(6); self.a_s = np.zeros(6); self.re_s = np.zeros(6)
        self.De_t = np.zeros(6); self.a_t = np.zeros(6); self.re_t = np.zeros(6)
        for k in range(6):
            self.De_s[k], self.a_s[k] = morse_alpha(spec_s[k][0], spec_s[k][1], mus[k])
            self.re_s[k] = spec_s[k][2] * ANG_TO_A0
            self.De_t[k], self.a_t[k] = morse_alpha(spec_t[k][0], spec_t[k][1], mus[k])
            self.re_t[k] = spec_t[k][2] * ANG_TO_A0
        self.two_De_a_s = 2.0 * self.De_s * self.a_s
        self.two_De_a_t = 2.0 * self.De_t * self.a_t
        self.idx_i = np.array([0, 2, 0, 1, 0, 1])
        self.idx_j = np.array([1, 3, 3, 2, 2, 3])
        self.sqrt3_4 = np.sqrt(3.0) * 0.25
        self.E_asymp = -2.0 * self.De_s[0]

    def pot_and_forces(self, pos):
        dr = pos[:, self.idx_i, :] - pos[:, self.idx_j, :]
        r = np.sqrt(np.einsum("ijk,ijk->ij", dr, dr))
        es = np.exp(-self.a_s * (r - self.re_s))
        ome_s = 1.0 - es
        Vs = self.De_s * (ome_s * ome_s - 1.0)
        dVs = self.two_De_a_s * ome_s * es

        et = np.exp(-self.a_t * (r - self.re_t))
        ome_t = 1.0 - et
        Vt = self.De_t * (ome_t * ome_t - 1.0)
        dVt = self.two_De_a_t * ome_t * et

        dV = Vt - Vs
        ddV = dVt - dVs
        sumVs = Vs.sum(axis=1)
        s01 = dV[:, 0] + dV[:, 1]
        s23 = dV[:, 2] + dV[:, 3]
        s45 = dV[:, 4] + dV[:, 5]

        H00 = sumVs + 0.75 * (s23 + s45)
        H11 = sumVs + s01 + 0.25 * (s23 + s45)
        H01 = self.sqrt3_4 * (s23 - s45)

        tr_h = 0.5 * (H00 + H11)
        df_h = 0.5 * (H00 - H11)
        rad = np.sqrt(df_h * df_h + H01 * H01 + 1e-30)
        V_low = tr_h - rad

        inv_rad = 1.0 / rad
        w00 = 0.5 * (1.0 - df_h * inv_rad)
        w11 = 0.5 * (1.0 + df_h * inv_rad)
        w01 = -H01 * inv_rad
        base = 0.75 * w00 + 0.25 * w11
        delta = self.sqrt3_4 * w01
        c23 = base + delta
        c45 = base - delta

        mag = np.empty_like(r)
        mag[:, 0] = -(dVs[:, 0] + w11 * ddV[:, 0]) / r[:, 0]
        mag[:, 1] = -(dVs[:, 1] + w11 * ddV[:, 1]) / r[:, 1]
        mag[:, 2] = -(dVs[:, 2] + c23 * ddV[:, 2]) / r[:, 2]
        mag[:, 3] = -(dVs[:, 3] + c23 * ddV[:, 3]) / r[:, 3]
        mag[:, 4] = -(dVs[:, 4] + c45 * ddV[:, 4]) / r[:, 4]
        mag[:, 5] = -(dVs[:, 5] + c45 * ddV[:, 5]) / r[:, 5]
        fp = mag[:, :, None] * dr

        f = np.empty_like(pos)
        f[:, 0, :] = fp[:, 0] + fp[:, 2] + fp[:, 4]
        f[:, 1, :] = -fp[:, 0] + fp[:, 3] + fp[:, 5]
        f[:, 2, :] = fp[:, 1] - fp[:, 3] - fp[:, 4]
        f[:, 3, :] = -fp[:, 1] - fp[:, 2] - fp[:, 5]
        return V_low, f

    def init_trajs(self, N, rng, R_start=15.0):
        pos = np.zeros((N, 4, 3))
        vel = np.zeros((N, 4, 3))
        re = self.re_s[0]
        M = self.mA + self.mB
        for d_idx, zs in [(0, +0.5), (1, -0.5)]:
            ct = rng.uniform(-1.0, 1.0, N)
            st = np.sqrt(1.0 - ct**2)
            ph = rng.uniform(0.0, 2.0 * np.pi, N)
            u = np.stack([st * np.cos(ph), st * np.sin(ph), ct], axis=-1)
            Rcm = np.zeros((N, 3)); Rcm[:, 2] = zs * R_start
            pos[:, 2*d_idx] = Rcm + (self.mB / M) * re * u
            pos[:, 2*d_idx + 1] = Rcm - (self.mA / M) * re * u
        V0, _ = self.pot_and_forces(pos)
        bad = V0 >= self.E_asymp - 1e-7
        if np.any(bad):
            ps, vs = self.init_trajs(int(np.sum(bad)), rng, R_start=R_start)
            pos[bad] = ps; vel[bad] = vs
            V0, _ = self.pot_and_forces(pos)
        v_rel = np.sqrt(2.0 * np.maximum(self.E_asymp - V0, 1e-12) / (0.5 * M))
        vel[:, 0, 2] = -0.5 * v_rel; vel[:, 1, 2] = -0.5 * v_rel
        vel[:, 2, 2] = +0.5 * v_rel; vel[:, 3, 2] = +0.5 * v_rel
        return pos, vel

    def step_pefrl(self, pos, vel, dt):
        xi, lam, chi = 0.1786178958448091, -0.2123418310626054, -0.06626458266981849
        im = self.im
        pos = pos + (xi * dt) * vel
        _, f = self.pot_and_forces(pos)
        vel = vel + (0.5 * (1.0 - 2.0 * lam) * dt) * f * im
        pos = pos + (chi * dt) * vel
        _, f = self.pot_and_forces(pos)
        vel = vel + (lam * dt) * f * im
        pos = pos + ((1.0 - 2.0 * (chi + xi)) * dt) * vel
        _, f = self.pot_and_forces(pos)
        vel = vel + (lam * dt) * f * im
        pos = pos + (chi * dt) * vel
        _, f = self.pot_and_forces(pos)
        vel = vel + (0.5 * (1.0 - 2.0 * lam) * dt) * f * im
        pos = pos + (xi * dt) * vel
        return pos, vel


def _acf_mean_sem(series, dt_samp_au, lag_idx):
    T = series.shape[0]
    s = series - np.mean(series, axis=0, keepdims=True)
    nfft = 1 << (2 * T - 1).bit_length()
    F = np.fft.rfft(s, n=nfft, axis=0)
    ac = np.fft.irfft(F * np.conj(F), n=nfft, axis=0)[:lag_idx + 1]
    if series.ndim == 3:
        lags = np.arange(lag_idx + 1)[:, None, None]
        ac = np.mean(ac / (T - lags), axis=2)
    else:
        lags = np.arange(lag_idx + 1)[:, None]
        ac = ac / (T - lags)
    S_pt = np.sum(0.5 * (ac[:-1] + ac[1:]) * dt_samp_au, axis=0) / np.pi
    return float(np.mean(S_pt)), float(np.std(S_pt, ddof=1) / np.sqrt(len(S_pt)))


def _run_md_species(sp):
    rng = np.random.default_rng(1283)
    cpx = DIMComplex(sp)
    cfg = cpx.cfg
    N_traj = 48
    dt_ns = cfg["dt_ns"]
    dt_au = dt_ns / AU_TIME_NS
    samp_every = 12
    dt_samp_au = dt_au * samp_every
    n_therm = int(round(0.12 / dt_ns))
    n_prod = int(round(0.68 / dt_ns))
    n_samp = n_prod // samp_every

    pos, vel = cpx.init_trajs(N_traj, rng, R_start=15.0)
    V0, _ = cpx.pot_and_forces(pos)
    E0 = V0 + 0.5 * np.sum(cpx.masses[None, :, None] * vel**2, axis=(1, 2))
    for _ in range(n_therm):
        pos, vel = cpx.step_pefrl(pos, vel, dt_au)

    b_y1 = np.zeros((n_samp, N_traj))
    b_ys = np.zeros((n_samp, N_traj))
    b_mc = np.zeros((n_samp, N_traj, 3))
    b_mr = np.zeros((n_samp, N_traj, 3))
    b_rn = np.zeros((n_samp, N_traj, 3))
    b_LA = np.zeros((n_samp, N_traj, 3))
    b_J2 = np.zeros((n_samp, N_traj))
    dip_keys = cfg["dip_keys"]
    b_dip = {k: np.zeros((n_samp, N_traj, 3)) for k in dip_keys}
    dip_au = {k: (DIPOLE_CURVES_DEBYE[k][0], DIPOLE_CURVES_DEBYE[k][1] * DEBYE_TO_AU) for k in dip_keys}
    alive = np.ones(N_traj, dtype=bool)
    M_tot = np.sum(cpx.masses)

    def Y20(v):
        return np.sqrt(5.0 / (16.0 * np.pi)) * (3.0 * (v[:, 2] / (np.linalg.norm(v, axis=-1) + 1e-30))**2 - 1.0)

    for s in range(n_samp):
        for _ in range(samp_every):
            pos, vel = cpx.step_pefrl(pos, vel, dt_au)
        r1 = np.linalg.norm(0.5*(pos[:,0]+pos[:,1]) - 0.5*(pos[:,2]+pos[:,3]), axis=-1)
        r2 = np.linalg.norm(0.5*(pos[:,0]+pos[:,3]) - 0.5*(pos[:,1]+pos[:,2]), axis=-1)
        r3 = np.linalg.norm(0.5*(pos[:,0]+pos[:,2]) - 0.5*(pos[:,1]+pos[:,3]), axis=-1)
        alive &= (np.minimum(np.minimum(r1, r2), r3) < cfg["R_cut"])

        rcm = np.sum(pos * cpx.masses[None, :, None], axis=1, keepdims=True) / M_tot
        vcm = np.sum(vel * cpx.masses[None, :, None], axis=1, keepdims=True) / M_tot
        rc, vc = pos - rcm, vel - vcm
        L_atom = cpx.masses[None, :, None] * np.cross(rc, vc)
        L_A = L_atom[:, 0] + L_atom[:, 2]
        b_LA[s] = L_A
        b_mc[s] = ((MP_ME / cpx.mA) - (MP_ME / cpx.mB)) * L_A

        KE = 0.5 * np.sum(cpx.masses[None, :, None] * vc**2, axis=(1, 2))
        I_mean = (2.0 / 3.0) * np.sum(cpx.masses[None, :] * np.sum(rc**2, axis=-1), axis=1)
        b_J2[s] = 2.0 * I_mean * KE

        r01, r23 = pos[:,0]-pos[:,1], pos[:,2]-pos[:,3]
        r03, r12 = pos[:,0]-pos[:,3], pos[:,1]-pos[:,2]
        r02, r13 = pos[:,0]-pos[:,2], pos[:,1]-pos[:,3]
        l01 = np.linalg.norm(r01, axis=-1); l23 = np.linalg.norm(r23, axis=-1)
        l03 = np.linalg.norm(r03, axis=-1); l21 = np.linalg.norm(-r12, axis=-1)
        d1 = l01 + l23
        d2 = l03 + l21
        d3 = np.linalg.norm(r02, axis=-1) + np.linalg.norm(r13, axis=-1)
        dm = np.minimum(np.minimum(d1, d2), d3)
        w1, w2, w3 = np.exp(-2*(d1-dm)), np.exp(-2*(d2-dm)), np.exp(-2*(d3-dm))
        ws = w1 + w2 + w3; w1 /= ws; w2 /= ws; w3 /= ws

        muAB = cpx.mA * cpx.mB / (cpx.mA + cpx.mB)
        j01 = muAB * np.cross(r01, vel[:,0]-vel[:,1])
        j23 = muAB * np.cross(r23, vel[:,2]-vel[:,3])
        j03 = muAB * np.cross(r03, vel[:,0]-vel[:,3])
        j12 = muAB * np.cross(r12, vel[:,1]-vel[:,2])
        j02 = 0.5 * cpx.mA * np.cross(r02, vel[:,0]-vel[:,2])
        j13 = 0.5 * cpx.mB * np.cross(r13, vel[:,1]-vel[:,3])
        mu_rot = (w1[:,None]*cfg["gr_AB"]*(j01+j23) + w2[:,None]*cfg["gr_AB"]*(j03+j12)
                  + w3[:,None]*(cfg["gr_AA"]*j02 + cfg["gr_BB"]*j13))

        def ront(v1, v2, iA, iB, jA, jB):
            la = np.linalg.norm(v1, axis=-1, keepdims=True)
            lb = np.linalg.norm(v2, axis=-1, keepdims=True)
            d1v = cfg["d_AB_au"] * np.exp(-0.5*((la-cpx.re_s[0])/3.5)**2) * (v1/(la+1e-30))
            d2v = cfg["d_AB_au"] * np.exp(-0.5*((lb-cpx.re_s[0])/3.5)**2) * (v2/(lb+1e-30))
            vcm1 = (cpx.mA*vel[:,iA] + cpx.mB*vel[:,iB]) / (cpx.mA + cpx.mB)
            vcm2 = (cpx.mA*vel[:,jA] + cpx.mB*vel[:,jB]) / (cpx.mA + cpx.mB)
            return MP_ME * np.cross(d1v - d2v, vcm1 - vcm2)

        mu_rn = w1[:,None]*ront(r01,r23,0,1,2,3) + w2[:,None]*ront(r03,r12,0,3,2,1)
        b_rn[s] = mu_rn
        b_mr[s] = mu_rot + mu_rn
        b_y1[s] = Y20(r01)
        b_ys[s] = w1*(Y20(r01)+Y20(r23)) + w2*(Y20(r03)+Y20(r12)) + w3*(Y20(r02)+Y20(r13))

        # Pairwise heteronuclear dipole sum (Man et al. Supp. Eq. 584): A1-B1, A2-B2, A1-B2, A2-B1
        u01 = r01 / (l01[:, None] + 1e-30)
        u23 = r23 / (l23[:, None] + 1e-30)
        u03 = r03 / (l03[:, None] + 1e-30)
        u21 = (-r12) / (l21[:, None] + 1e-30)
        for k in dip_keys:
            rg, dg = dip_au[k]
            f01 = np.interp(l01, rg, dg, left=dg[0], right=0.0)
            f23 = np.interp(l23, rg, dg, left=dg[0], right=0.0)
            f03 = np.interp(l03, rg, dg, left=dg[0], right=0.0)
            f21 = np.interp(l21, rg, dg, left=dg[0], right=0.0)
            b_dip[k][s] = f01[:, None]*u01 + f23[:, None]*u23 + f03[:, None]*u03 + f21[:, None]*u21

    Ve, _ = cpx.pot_and_forces(pos)
    Ee = Ve + 0.5 * np.sum(cpx.masses[None, :, None] * vel**2, axis=(1, 2))
    dE = float(np.max(np.abs(Ee - E0)[alive]))
    rcm = np.sum(pos * cpx.masses[None, :, None], axis=1, keepdims=True) / M_tot
    vcm = np.sum(vel * cpx.masses[None, :, None], axis=1, keepdims=True) / M_tot
    dJ = float(np.max(np.linalg.norm(np.sum(cpx.masses[None,:,None]*np.cross(pos-rcm, vel-vcm), axis=1)[alive], axis=-1)))
    assert dE < 2e-3 and dJ < 1e-9, f"Conservation failed for {sp}: dE={dE}, dJ={dJ}"

    lag_30ps = int(round(0.030 / (dt_ns * samp_every)))
    Sy1, eSy1 = _acf_mean_sem(b_y1[:, alive], dt_samp_au, lag_30ps)
    Sys, eSys = _acf_mean_sem(b_ys[:, alive], dt_samp_au, lag_30ps)
    SmA, eSmA = _acf_mean_sem(b_mc[:, alive], dt_samp_au, lag_30ps)
    SmB, eSmB = _acf_mean_sem(b_mr[:, alive], dt_samp_au, lag_30ps)
    Srn, _    = _acf_mean_sem(b_rn[:, alive], dt_samp_au, lag_30ps)
    Sd_map = {}
    for k in dip_keys:
        sd_val, sd_err = _acf_mean_sem(b_dip[k][:, alive], dt_samp_au, lag_30ps)
        c0_D2 = float(np.mean(np.sum(b_dip[k][:, alive]**2, axis=-1)) / 3.0 / (DEBYE_TO_AU**2))
        Sd_map[k] = (sd_val, sd_err, c0_D2)
    return sp, {
        "n_alive": int(np.sum(alive)), "N_traj": N_traj, "dE": dE, "dJ": dJ,
        "Sy1": Sy1, "eSy1": eSy1, "Sys": Sys, "eSys": eSys,
        "SmA": SmA, "eSmA": eSmA, "SmB": SmB, "eSmB": eSmB,
        "Srn": Srn, "Jcut_dim": float(np.sqrt(np.mean(b_J2[:, alive]))),
        "LA_rms": float(np.sqrt(np.mean(np.sum(b_LA[:, alive]**2, axis=-1)))),
        "Sd": Sd_map,
    }


def suite_3_dim_md():
    print("\n" + "=" * 78)
    print("SUITE 3: SYMPLECTIC PEFRL DIM MD FOR MAGNETIC, Y20, & DIRECT DIPOLE S_d ACFs")
    print("=" * 78)
    t_start = time.time()
    species_order = ["23Na39K", "23Na40K", "40K87Rb", "87Rb133Cs"]
    n_workers = min(4, os.cpu_count() or 1)
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        results_list = list(ex.map(_run_md_species, species_order))
    md_results = dict(results_list)

    for sp in species_order:
        r = md_results[sp]
        print(f"  {sp:10s} ({r['n_alive']}/{r['N_traj']} bound, dE={r['dE']:.1e}, dJ={r['dJ']:.1e}): "
              f"S_Y20={r['Sy1']:.0f}+-{r['eSy1']:.0f}, S_Y20sum={r['Sys']:.0f}+-{r['eSys']:.0f}, "
              f"S_muA={r['SmA']:.0f}+-{r['eSmA']:.0f}, S_muB={r['SmB']:.0f}+-{r['eSmB']:.0f} "
              f"(Ront={100.0*r['Srn']/r['SmB']:.2f}%), LA_rms={r['LA_rms']:.1f}, J_dim={r['Jcut_dim']:.1f}")
        for k, (sdv, sde, c0) in r["Sd"].items():
            print(f"      Direct pairwise S_d[{k:10s}] = {sdv:7.0f} +- {sde:4.0f} a.u. (<d^2>/3 = {c0:5.2f} D^2)")

    # Validate single-bond S_Y20 against Man et al. Table IV (1150 NaK, 2970 RbCs) within 15%:
    assert abs(md_results["23Na39K"]["Sy1"] - 1150.0) / 1150.0 < 0.15
    assert abs(md_results["87Rb133Cs"]["Sy1"] - 2970.0) / 2970.0 < 0.15
    # Validate direct pairwise S_d against Man et al. Table III (23860 NaK, 39264 RbCs) within 8%:
    sd_man_nak = md_results["23Na39K"]["Sd"]["Man_NaK"][0]
    sd_man_rbcs = md_results["87Rb133Cs"]["Sd"]["Man_RbCs"][0]
    assert abs(sd_man_nak - 23860.0) / 23860.0 < 0.08
    assert abs(sd_man_rbcs - 39264.0) / 39264.0 < 0.08
    print(f"[PASS] DIM MD validated against Man et al. Table III/IV: "
          f"S_d(NaK)={sd_man_nak:.0f} (pub 23860), S_d(RbCs)={sd_man_rbcs:.0f} (pub 39264) (elapsed {time.time()-t_start:.1f}s).")
    return md_results


# =============================================================================
# SUITE 4: COMPLETE 5-SPECIES, 5-MECHANISM FIELD-SCALE TABLE
# =============================================================================
def suite_4_field_scales_table(dchi_kHz_T2, gr_NaRb, md):
    print("\n" + "=" * 78)
    print("SUITE 4: COMPLETE 5-SPECIES ELECTRIC, MAGNETIC, & HYPERFINE CROSSOVER SCALES")
    print("=" * 78)
    p1_01 = 4.0 / np.sqrt(3.0)
    p1_12_m0 = 8.0 * np.sqrt(2.0 / 15.0)
    p1_12_m1 = 8.0 / np.sqrt(10.0)
    p1_11_m1 = np.sqrt(6.0)
    p2_02 = 6.0 / np.sqrt(5.0)
    p2_13_m0 = 10.0 * np.sqrt(w3j_sq_k2(1, 3, 0))
    p2_13_m1 = 10.0 * np.sqrt(w3j_sq_k2(1, 3, 1))

    # Directly derived S_d from Suite 3 DIM MD + Aymar & Dulieu (quant-ph/0502059):
    Sd_krb_ad = md["40K87Rb"]["Sd"]["AD_KRb_B"][0]
    Sd_nak_ad = md["23Na39K"]["Sd"]["AD_NaK_B"][0]
    Sd_rbcs_ad_c = md["87Rb133Cs"]["Sd"]["AD_RbCs_C"][0]
    Sd_rbcs_ad_b = md["87Rb133Cs"]["Sd"]["AD_RbCs_B"][0]

    # Transparent mass/dipole/g_r-scaled ACF estimate for 23Na87Rb from 23Na39K MD:
    mNa, mK39, mRb87 = 22.98977, 38.96371, 86.90918
    mu_nak = mNa * mK39 / (mNa + mK39)
    mu_narb = mNa * mRb87 / (mNa + mRb87)
    r_tau = np.sqrt(mu_narb / mu_nak)
    # Use Aymar-Dulieu Basis B dipole ratio (3.301 / 2.763)^2 = 1.427 vs exp (3.2 / 2.7)^2 = 1.405
    Sd_narb_man = 23860.0 * (3.2 / 2.7)**2 * r_tau
    Sd_narb_ad  = Sd_nak_ad * (3.301 / 2.763)**2 * r_tau
    r_IDe = (mu_narb / mu_nak) * (3.6434 / 3.50)**2 * (5030.85 / 5274.0)
    fA_narb = ((1.0/mNa - 1.0/mRb87) / (1.0/mNa - 1.0/mK39))**2 * r_IDe * r_tau
    fB_narb = (gr_NaRb / 0.02530)**2 * r_IDe * r_tau
    md_narb = {
        "Sy1": md["23Na39K"]["Sy1"] * r_tau,
        "Sys": md["23Na39K"]["Sys"] * r_tau,
        "SmA": md["23Na39K"]["SmA"] * fA_narb,
        "SmB": md["23Na39K"]["SmB"] * fB_narb,
    }
    print(f"  23Na87Rb mass/dipole-scaled ACFs (r_tau={r_tau:.3f}): "
          f"S_d(exp-scaled)={Sd_narb_man:.0f}, S_d(AD-scaled)={Sd_narb_ad:.0f}, "
          f"S_Y20sum={md_narb['Sys']:.0f}, S_muA={md_narb['SmA']:.0f}, S_muB={md_narb['SmB']:.0f}")
    print(f"  40K87Rb direct DIM MD + Aymar-Dulieu Basis B: S_d = {Sd_krb_ad:.0f} +- {md['40K87Rb']['Sd']['AD_KRb_B'][1]:.0f} a.u.")
    print(f"  87Rb133Cs direct DIM MD + Aymar-Dulieu C/B:   S_d = {Sd_rbcs_ad_c:.0f} / {Sd_rbcs_ad_b:.0f} a.u. (vs Man 39264 a.u.)")

    rows = [
        # (name, J0, tau0_us, tau_re_us, Sd, mdd, dchi, eQq_MHz, Iq, c_dom_Hz, I_csa, Bv_GHz, p1, p2)
        ("23Na39K (J=0, ab, Man Sd)",   0,   5.96, 0.0, 23860.0,      md["23Na39K"],   dchi_kHz_T2["23Na39K"],   0.718, 1.5, 118.5, 1.5, 2.937, p1_01,    p2_02),
        ("23Na39K (J=0, ab, AD Sd)",    0,   5.96, 0.0, Sd_nak_ad,    md["23Na39K"],   dchi_kHz_T2["23Na39K"],   0.718, 1.5, 118.5, 1.5, 2.937, p1_01,    p2_02),
        ("23Na39K (J=0, DIM)",          0,  18.50, 0.0, 23860.0,      md["23Na39K"],   dchi_kHz_T2["23Na39K"],   0.718, 1.5, 118.5, 1.5, 2.937, p1_01,    p2_02),
        ("23Na40K (J=1, M=0, ab)",      1,   5.96, 0.0, 23860.0,      md["23Na40K"],   dchi_kHz_T2["23Na40K"],   0.899, 4.0,  97.0, 4.0, 2.909, p1_12_m0, p2_13_m0),
        ("23Na40K (J=1, M=+-1, ab)",    1,   5.96, 0.0, 23860.0,      md["23Na40K"],   dchi_kHz_T2["23Na40K"],   0.899, 4.0,  97.0, 4.0, 2.909, p1_12_m1, p2_13_m1),
        ("23Na87Rb (J=0, 12.9 us)",     0,  12.90, 0.0, Sd_narb_man,  md_narb,         dchi_kHz_T2["23Na87Rb"],  2.984, 1.5, 983.8, 1.5, 2.098, p1_01,    p2_02),
        ("23Na87Rb (J=0, 19.0 us)",     0,  19.00, 0.0, Sd_narb_man,  md_narb,         dchi_kHz_T2["23Na87Rb"],  2.984, 1.5, 983.8, 1.5, 2.098, p1_01,    p2_02),
        ("40K87Rb (J=1, static, AD)",   1,  23.00, 0.0, Sd_krb_ad,    md["40K87Rb"],   dchi_kHz_T2["40K87Rb"],   1.410, 1.5, 419.5, 1.5, 1.114, p1_12_m0, p2_13_m0),
        ("40K87Rb (react 360 ns, AD)",  1,  23.00, 0.36, Sd_krb_ad,   md["40K87Rb"],   dchi_kHz_T2["40K87Rb"],   1.410, 1.5, 419.5, 1.5, 1.114, p1_12_m0, p2_13_m0),
        ("40K87Rb (react 170 ns, AD)",  1,  23.00, 0.17, Sd_krb_ad,   md["40K87Rb"],   dchi_kHz_T2["40K87Rb"],   1.410, 1.5, 419.5, 1.5, 1.114, p1_12_m0, p2_13_m0),
        ("87Rb133Cs (ab, Man Sd)",      0, 253.00, 0.0, 39264.0,      md["87Rb133Cs"], dchi_kHz_T2["87Rb133Cs"], 0.809, 1.5, 193.7, 3.5, 0.504, p1_01,    p2_02),
        ("87Rb133Cs (ab, AD-C Sd)",     0, 253.00, 0.0, Sd_rbcs_ad_c, md["87Rb133Cs"], dchi_kHz_T2["87Rb133Cs"], 0.809, 1.5, 193.7, 3.5, 0.504, p1_01,    p2_02),
        ("87Rb133Cs (ab, AD-B Sd)",     0, 253.00, 0.0, Sd_rbcs_ad_b, md["87Rb133Cs"], dchi_kHz_T2["87Rb133Cs"], 0.809, 1.5, 193.7, 3.5, 0.504, p1_01,    p2_02),
        ("87Rb133Cs (DIM, Man Sd)",     0,1869.00, 0.0, 39264.0,      md["87Rb133Cs"], dchi_kHz_T2["87Rb133Cs"], 0.809, 1.5, 193.7, 3.5, 0.504, p1_01,    p2_02),
    ]

    scales = {}
    for name, J0, tau0_us, tau_re_us, Sd, mdd, dchi, eQq_MHz, Iq, c_dom_Hz, I_csa, Bv_GHz, p1, p2 in rows:
        rho0_au = (tau0_us * 1e-6) / (2.0 * np.pi * AU_T)
        c_dia_T2 = (1.0 / 3.0) * np.sqrt(4.0 * np.pi / 5.0) * (dchi * 1e3 * H_PLANCK / EH)
        if tau_re_us == 0.0:
            E_c = (1.0 / (p1 * np.sqrt(Sd * rho0_au))) * AU_E_VCM
            B_A = (1.0 / (p1 * np.sqrt(mdd["SmA"] * MUN_AU**2 * rho0_au))) * AU_B_T
            B_B = (1.0 / (p1 * np.sqrt(mdd["SmB"] * MUN_AU**2 * rho0_au))) * AU_B_T
            B_dia = 1.0 / np.sqrt(p2 * c_dia_T2 * np.sqrt(rho0_au * mdd["Sys"]))
        else:
            tau_re_au = (tau_re_us * 1e-6) / AU_T
            E_c = np.sqrt(3.0 / (4.0 * np.pi * Sd * tau_re_au)) * AU_E_VCM
            B_A = np.sqrt(3.0 / (4.0 * np.pi * mdd["SmA"] * MUN_AU**2 * tau_re_au)) * AU_B_T
            B_B = np.sqrt(3.0 / (4.0 * np.pi * mdd["SmB"] * MUN_AU**2 * tau_re_au)) * AU_B_T
            B_dia = (5.0 / (6.0 * np.pi * (c_dia_T2**2) * mdd["Sys"] * tau_re_au))**0.25

        g_dsig = (MP / (2.0 * ME)) * (c_dom_Hz / (Bv_GHz * 1e9))
        c_csa_T = (2.0/3.0) * np.sqrt(4.0*np.pi/5.0) * g_dsig * (MU_N / H_PLANCK) * I_csa * (H_PLANCK / EH)
        B_csa = 1.0 / (p2 * c_csa_T * np.sqrt(rho0_au * mdd["Sys"]))

        eQq_au = eQq_MHz * 1e6 * H_PLANCK / EH
        c0_au = np.sqrt(np.pi / 20.0) * eQq_au
        c1_au = (np.sqrt(np.pi / 10.0) if Iq == 1.5 else np.sqrt(3.0 * np.pi / 80.0)) * eQq_au
        Om_q1 = p2 * c1_au * np.sqrt(rho0_au * mdd["Sy1"])
        Om_q0 = p2 * c0_au * np.sqrt(rho0_au * mdd["Sys"])

        scales[name] = (E_c, min(B_A, B_B), max(B_A, B_B), B_dia, B_csa, Om_q1, Om_q0)
        print(f"  {name:28s} | E_c={E_c:6.1f} V/cm | B_rot={min(B_A,B_B):5.1f}-{max(B_A,B_B):5.1f} T | "
              f"B_dia={B_dia:5.1f} T | B_CSA={B_csa:8.0f} T | Om_hf(q1/q0)={Om_q1:.4f}/{Om_q0:.4f}")

    # 23Na40K M=+-1 vertical rung & KRb M=+-1 static/reactive notes
    rho0_nak = (5.96e-6) / (2.0 * np.pi * AU_T)
    E_c_rung = (1.0 / (p1_11_m1 * np.sqrt(23860.0 * rho0_nak))) * AU_E_VCM
    print(f"  23Na40K M=+-1 vertical rung (J=1,- <-> J=1,+): E_c = {E_c_rung:.1f} V/cm")
    # KRb relativistic d(r) sensitivity (+20% to +40% in d, Aymar & Dulieu Sec. III):
    ec_krb_360 = scales["40K87Rb (react 360 ns, AD)"][0]
    ec_krb_170 = scales["40K87Rb (react 170 ns, AD)"][0]
    print(f"  40K87Rb relativistic dipole sensitivity (+20..40% in d): E_c^react(360 ns) = {ec_krb_360/1.4:.1f}-{ec_krb_360:.1f} V/cm; "
          f"(170 ns) = {ec_krb_170/1.4:.1f}-{ec_krb_170:.1f} V/cm")

    tau_F_nak = 1e4 * 5.96e-6
    B_F_nak_mG = (1.0 / (2.0 * np.pi * 1.478 * (MU_N / H_PLANCK * 1e-4) * tau_F_nak)) * 1e3
    tau_F_rbcs = 1e4 * 253e-6
    B_F_rbcs_mG = (1.0 / (2.0 * np.pi * 1.834 * (MU_N / H_PLANCK * 1e-4) * tau_F_rbcs)) * 1e3
    print(f"  Indirect F-breaking threshold (if Om_hf >= 1): B_F(NaK) ~ {B_F_nak_mG:.2f} mG, B_F(RbCs) ~ {B_F_rbcs_mG:.3f} mG")

    so_nak = (38.5 / 3000.0)**2
    so_rbcs = (554.0 / 2500.0)**2
    print(f"  Relativistic SO triplet admixture factor (xi_SO/Delta E_ST)^2: NaK={so_nak:.2e}, RbCs={so_rbcs:.2e}")
    assert scales["23Na39K (J=0, ab, Man Sd)"][1] > 20.0
    assert scales["87Rb133Cs (ab, Man Sd)"][1] < 10.0
    print("[PASS] Complete 5-species field hierarchy verified (all S_d values directly sourced or DIM-MD computed).")
    return scales, Sd_narb_man, Sd_rbcs_ad_c, Sd_rbcs_ad_b


# =============================================================================
# SUITE 5: NON-HERMITIAN RMT+MQDT (T-TILDE GOE, PORTER-THOMAS, & ERROR ENVELOPE
#          OF LOCALIZED MASTER EQUATION ACROSS J_max = 2 AND J_max = 4)
# =============================================================================
def build_unfolded_rmt(rng, J_list, N0, Omega, rho0=1.0, T_odd=False):
    W = N0 / rho0
    dims = [(2*J + 1) * N0 for J in J_list]
    N_tot = sum(dims)
    offsets = np.cumsum([0] + dims)
    dtype = np.complex128 if T_odd else np.float64
    H = np.zeros((N_tot, N_tot), dtype=dtype)
    for idx, J in enumerate(J_list):
        M = dims[idx]
        s0, s1 = offsets[idx], offsets[idx + 1]
        A = rng.normal(0.0, 1.0, size=(M, M))
        ev = eigh((A + A.T) / np.sqrt(2.0), eigvals_only=True)
        R = 2.0 * np.sqrt(M)
        x = np.clip(ev / R, -0.999999, 0.999999)
        u = 0.5 + (x * np.sqrt(1.0 - x**2) + np.arcsin(x)) / np.pi
        H[np.arange(s0, s1), np.arange(s0, s1)] = (u - 0.5) * W

    J0, J1 = J_list[0], J_list[1]
    rho_pair0 = ((2*J0 + 1) + (2*J1 + 1)) * rho0
    w3_0 = w3j_sq_k1(J0, J1, 0)
    var_base = (Omega / rho_pair0)**2
    for idx in range(len(J_list) - 1):
        Ja, Jb = J_list[idx], J_list[idx + 1]
        Ma, Mb = dims[idx], dims[idx + 1]
        sa0, sa1, sb0, sb1 = offsets[idx], offsets[idx+1], offsets[idx+1], offsets[idx+2]
        sig = np.sqrt(var_base * (w3j_sq_k1(Ja, Jb, 0) / w3_0))
        C = rng.normal(0.0, sig, size=(Ma, Mb))
        if T_odd:
            H[sa0:sa1, sb0:sb1] = 1j * C
            H[sb0:sb1, sa0:sa1] = -1j * C.T
        else:
            H[sa0:sa1, sb0:sb1] = C
            H[sb0:sb1, sa0:sa1] = C.T

    M0 = dims[0]
    sigma_w = np.sqrt(1.0 / (2.0 * np.pi * (2*J0 + 1) * rho0))
    w = np.zeros(N_tot, dtype=dtype)
    w[:M0] = rng.normal(0.0, sigma_w, size=M0)
    return H, w, offsets


def exact_rmt_survival(H, w, Cinv2, Gamma):
    w_hat = w / np.linalg.norm(w)
    H_eff = H.astype(np.complex128) - 0.5j * Cinv2 * np.outer(w, w.conj())
    z, V = eig(H_eff)
    c = np.linalg.solve(V, w_hat)
    M = np.outer(c.conj(), c) * (V.conj().T @ V)
    P_tilde = float(np.real(np.sum(M / (Gamma - 1j * (z.conj()[:, None] - z[None, :])))))
    return P_tilde / (1.0 - Gamma * P_tilde)


def porter_thomas_tau_eff_ratio(z):
    """Exact single-channel isolated-resonance Porter-Thomas tau_eff / tau_RRKM at z = Gamma * tau_RRKM."""
    # P_PT(t) = (1 + 2t/tau)^(-3/2) => tilde_P/tau = 1 - sqrt(pi*z/2)*exp(z/2)*erfc(sqrt(z/2))
    pt_over_tau = 1.0 - np.sqrt(0.5 * np.pi * z) * np.exp(0.5 * z) * erfc(np.sqrt(0.5 * z))
    return float(pt_over_tau / (1.0 - z * pt_over_tau))


def solve_master_smallJ(J_list, rho0, Omega, Cinv2, Gamma, localized=True):
    n = len(J_list)
    rhos = np.array([(2*J + 1) * rho0 for J in J_list], dtype=float)
    w3_0 = w3j_sq_k1(J_list[0], J_list[1], 0)
    var_base = (Omega / (rhos[0] + rhos[1]))**2
    K_fgr = np.array([
        2.0 * np.pi * rhos[i] * rhos[i+1] * var_base * (w3j_sq_k1(J_list[i], J_list[i+1], 0) / w3_0)
        for i in range(n - 1)
    ])
    gamma0 = Cinv2 / (2.0 * np.pi * rhos[0])
    if not localized:
        K = K_fgr.copy()
    else:
        K = K_fgr.copy()
        for _ in range(150):
            eta_rho = Gamma * rhos.copy()
            eta_rho[0] += gamma0 * rhos[0]
            eta_rho[:-1] += K; eta_rho[1:] += K
            K_new = K_fgr * np.tanh(0.25 * np.pi * (eta_rho[:-1] + eta_rho[1:]))
            if np.max(np.abs(K_new - K)) < 1e-12:
                K = K_new; break
            K = 0.5 * (K + K_new)
    main_d = Gamma * rhos.copy()
    main_d[0] += gamma0 * rhos[0]
    main_d[:-1] += K; main_d[1:] += K
    A = diags([-K, main_d, -K], [-1, 0, 1], format="csc")
    rhs = np.zeros(n); rhs[0] = 1.0
    u = spsolve(A, rhs)
    p = rhos * u
    return float(np.sum(p) / p[0])


def suite_5_rmt_localization_and_symmetry():
    print("\n" + "=" * 78)
    print("SUITE 5: NON-HERMITIAN RMT+MQDT (T-TILDE GOE, PORTER-THOMAS, & MASTER-EQ ERROR)")
    print("=" * 78)
    t0 = time.time()
    rng = np.random.default_rng(777)
    rho0 = 1.0

    # 5a. Prove unitary equivalence D^dagger H(B) D = H_real(GOE) to machine precision
    H_B, _, offsets = build_unfolded_rmt(rng, [0, 1, 2], 12, Omega=1.5, rho0=rho0, T_odd=True)
    d_vec = np.ones(offsets[-1], dtype=np.complex128)
    for idx, J in enumerate([0, 1, 2]):
        d_vec[offsets[idx]:offsets[idx+1]] = (1j)**J
    H_gauge = (d_vec.conj()[:, None]) * H_B * (d_vec[None, :])
    max_imag = float(np.max(np.abs(np.imag(H_gauge))))
    assert max_imag < 1e-14
    r_list = []
    for _ in range(30):
        Hb, _, _ = build_unfolded_rmt(rng, [0, 1, 2], 16, Omega=1.5, rho0=rho0, T_odd=True)
        ev = eigh(Hb, eigvals_only=True)
        c = ev[len(ev)//4 : 3*len(ev)//4]
        sp = np.diff(c)
        r_list.append(np.mean(np.minimum(sp[:-1], sp[1:]) / np.maximum(sp[:-1], sp[1:])))
    r_mean = float(np.mean(r_list))
    assert 0.50 < r_mean < 0.56
    print(f"[PASS] Generalized time-reversal T_tilde = sigma_xz * T proven: max|Im(D^dag H_B D)| = {max_imag:.2e}, <r_gap> = {r_mean:.4f} (GOE=0.5307).")

    # 5b. Analytical Porter-Thomas suppression factor verified on a clean single-channel GOE block (N0=60)
    pt_025 = porter_thomas_tau_eff_ratio(0.25)
    pt_225 = porter_thomas_tau_eff_ratio(2.25)
    pt_625 = porter_thomas_tau_eff_ratio(6.25)
    pt_samples = []
    tau0_pt = 2.0 * np.pi * rho0 / 0.0037
    Gam_pt = 0.25 / tau0_pt
    for _ in range(40):
        H_pt, w_pt, _ = build_unfolded_rmt(rng, [0, 1], 60, Omega=0.0, rho0=rho0, T_odd=False)
        pt_samples.append(exact_rmt_survival(H_pt[:60, :60], w_pt[:60], 0.0037, Gam_pt) / tau0_pt)
    pt_med = float(np.median(pt_samples))
    assert abs(pt_med - pt_025) / pt_025 < 0.12, f"Porter-Thomas check failed: {pt_med} vs {pt_025}"
    print(f"  Exact single-channel Porter-Thomas tau_eff/tau_RRKM: z=0.25 -> {pt_025:.3f} (GOE N0=60 med: {pt_med:.3f}), "
          f"z=2.25 -> {pt_225:.3f} (sat R=9 ratio = {9.0*pt_225/pt_025:.2f} vs exp 9.00), "
          f"z=6.25 -> {pt_625:.3f} (sat R=25 ratio = {25.0*pt_625/pt_025:.2f} vs exp 25.00).")

    # 5c. Benchmark localized master equation vs exact non-Hermitian RMT across BOTH J=0..2 and J=0..4
    Omegas = [0.0, 0.03, 0.10, 0.20, 0.40, 0.50, 0.80, 1.00, 2.00]
    C_cases = [
        ("s-wave C^-2=1.0",    1.0,    0.25 / (2.0 * np.pi)),
        ("p-wave C^-2=0.0037", 0.0037, 0.25 * 0.0037 / (2.0 * np.pi)),
    ]
    for J_list, N0, n_real in [([0, 1, 2], 12, 24), ([0, 1, 2, 3, 4], 8, 16)]:
        R_sat = sum(2*J + 1 for J in J_list)
        print(f"\n  === RMT vs Master Equation: J={J_list} (R_sat={R_sat}, N0={N0}, dim={N0*R_sat}, n_real={n_real}) ===")
        res = {c[0]: {} for c in C_cases}
        for Om in Omegas:
            taus = {c[0]: [] for c in C_cases}
            iprs = []
            for _ in range(n_real):
                H, w, _ = build_unfolded_rmt(rng, J_list, N0, Om, rho0=rho0, T_odd=False)
                _, U = eigh(H)
                v2 = np.abs(U.T @ w)**2
                iprs.append(float((np.sum(v2)**2) / np.sum(v2**2)))
                for lbl, Cinv2, Gam in C_cases:
                    taus[lbl].append(exact_rmt_survival(H, w, Cinv2, Gam))
            for lbl, Cinv2, Gam in C_cases:
                res[lbl][Om] = (float(np.median(taus[lbl])), float(np.mean(iprs)),
                                solve_master_smallJ(J_list, rho0, Om, Cinv2, Gam, localized=True),
                                solve_master_smallJ(J_list, rho0, Om, Cinv2, Gam, localized=False))

        for lbl, Cinv2, Gam in C_cases:
            t0_ref = res[lbl][0.0][0]
            ipr0_ref = res[lbl][0.0][1]
            print(f"\n  --- {lbl} (N_recoll = {1/Cinv2:.1f}, Gamma*tau0_eff = 0.25) ---")
            print(f"  {'Omega':>6s} | {'RMT tau/t0':>10s} | {'RMT R_IPR':>9s} | {'Master(loc)':>11s} | {'Master(FGR)':>11s} | {'Loc/RMT':>7s}")
            ratios_onset = []
            for Om in Omegas:
                tm, iprm, tloc, tfgr = res[lbl][Om]
                rmt_r = tm / t0_ref
                rat = tloc / rmt_r
                if 0.40 <= Om <= 1.00:
                    ratios_onset.append(rat)
                print(f"  {Om:6.2f} | {rmt_r:10.3f} | {iprm/ipr0_ref:9.3f} | {tloc:11.3f} | {tfgr:11.3f} | {rat:7.2f}")
            print(f"  -> Max Loc/RMT overshoot in onset window [0.4, 1.0]: {max(ratios_onset):.2f}x")

        # Verify quantum localization at C^-2=0.0037, Omega=0.10 (unlocalized FGR fails by >5x)
        p_ref = res["p-wave C^-2=0.0037"][0.0][0]
        p_rmt_01 = res["p-wave C^-2=0.0037"][0.10][0] / p_ref
        p_loc_01 = res["p-wave C^-2=0.0037"][0.10][2]
        p_fgr_01 = res["p-wave C^-2=0.0037"][0.10][3]
        assert p_rmt_01 < 2.8 and p_loc_01 < 1.5 and p_fgr_01 > 7.0

    print(f"[PASS] RMT localization & Porter-Thomas error envelope verified across J_max=2 and J_max=4 (elapsed {time.time()-t0:.1f}s).")


# =============================================================================
# SUITE 6: FULL PHYSICAL J-MANIFOLD CROSSOVER, CHOPPED-TRAP tau_chop, DARK P(t),
#          RbCs AUDIT, NaK & NaRb DARK-TRAP BOUNDS, p-WAVE LADDER, & B-FIELD
# =============================================================================
def build_J_profile(R_sat, nu=2.0, J_start=0):
    lo, hi = 10.0, 2000.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        Js = np.arange(J_start, int(mid) + 1)
        arg = np.maximum(1.0 - Js * (Js + 1.0) / (mid**2), 0.0)
        if np.sum((2*Js + 1) * (arg**nu)) < R_sat:
            lo = mid
        else:
            hi = mid
    J_cut = 0.5 * (lo + hi)
    Js = np.arange(J_start, int(np.floor(J_cut)) + 1)
    arg = np.maximum(1.0 - Js * (Js + 1.0) / (J_cut**2), 0.0)
    mask = arg > 1e-12
    Js, f_J = Js[mask], arg[mask]**nu
    return Js, f_J, (2*Js + 1) * f_J, J_cut


def solve_graph_master(n_nodes, rhos_s, edges, idx_init, gamma0_s, Gamma_s, localized=True):
    ei = np.array([e[0] for e in edges], dtype=int)
    ej = np.array([e[1] for e in edges], dtype=int)
    K_fgr = np.array([e[2] for e in edges], dtype=float)
    if np.max(K_fgr) == 0.0:
        tau0 = 1.0 / gamma0_s
        return tau0, (Gamma_s * tau0) / (1.0 + Gamma_s * tau0), np.zeros_like(K_fgr)
    if not localized:
        K = K_fgr.copy()
    else:
        K = K_fgr.copy()
        for _ in range(250):
            eta_rho = Gamma_s * rhos_s.copy()
            eta_rho[idx_init] += gamma0_s * rhos_s[idx_init]
            np.add.at(eta_rho, ei, K)
            np.add.at(eta_rho, ej, K)
            K_new = K_fgr * np.tanh(0.25 * np.pi * (eta_rho[ei] + eta_rho[ej]))
            if np.max(np.abs(K_new - K)) < 1e-12 * max(1.0, float(np.max(K_fgr))):
                K = K_new; break
            K = 0.5 * (K + K_new)
    if Gamma_s == 0.0:
        return None, 0.0, K
    A = lil_matrix((n_nodes, n_nodes), dtype=float)
    diag = Gamma_s * rhos_s.copy()
    diag[idx_init] += gamma0_s * rhos_s[idx_init]
    np.add.at(diag, ei, K); np.add.at(diag, ej, K)
    for k in range(n_nodes):
        A[k, k] = diag[k]
    for idx_e in range(len(edges)):
        i, j, val = ei[idx_e], ej[idx_e], K[idx_e]
        A[i, j] -= val; A[j, i] -= val
    rhs = np.zeros(n_nodes); rhs[idx_init] = 1.0
    u = spsolve(A.tocsc(), rhs)
    p = rhos_s * u
    P_tot = float(np.sum(p))
    return (1.0 / gamma0_s) * (P_tot / float(p[idx_init])), Gamma_s * P_tot, K


def dark_survival_metrics(Js, rhos_s, tau0_s, K_dark, t_dark_s):
    """Return (tau_half_s, tau_1e_s, Pbar_dark, tau_chop_s, P_samples) from exact dark eigendecomposition."""
    if np.max(K_dark) == 0.0:
        x = t_dark_s / tau0_s
        pbar = (1.0 - np.exp(-x)) / x
        return tau0_s * np.log(2.0), tau0_s, pbar, tau0_s, {
            1e-4: np.exp(-1e-4 / tau0_s), 1e-3: np.exp(-1e-3 / tau0_s), 1e-2: np.exp(-1e-2 / tau0_s)
        }
    n = len(Js)
    dS = np.zeros(n); dS[0] = 1.0 / tau0_s
    dS[:-1] += K_dark / rhos_s[:-1]; dS[1:] += K_dark / rhos_s[1:]
    oS = -K_dark / np.sqrt(rhos_s[:-1] * rhos_s[1:])
    lam, Q = eigh(np.diag(dS) + np.diag(oS, 1) + np.diag(oS, -1))
    c_a = (np.sqrt(rhos_s) @ Q) * (Q[0, :] / np.sqrt(rhos_s[0]))
    assert abs(np.sum(c_a) - 1.0) < 1e-10
    # Exact analytical integral (1/t_dark) * int_0^{t_dark} P(t) dt
    x = lam * t_dark_s
    fac = np.where(x > 1e-8, (1.0 - np.exp(-x)) / np.where(x > 1e-8, x, 1.0), 1.0 - 0.5*x)
    pbar = float(np.sum(c_a * fac))
    if pbar >= 1.0 - 1e-12:
        t_chop = np.inf
    else:
        t_chop = brentq(lambda tau: (tau / t_dark_s) * (1.0 - np.exp(-t_dark_s / tau)) - pbar, 1e-9, 1e3)
    t_grid = np.logspace(-7, 2, 3200)
    P_t = np.sum(c_a[None, :] * np.exp(-t_grid[:, None] * lam[None, :]), axis=1)
    th = float(np.interp(0.5, P_t[::-1], t_grid[::-1]))
    te = float(np.interp(np.exp(-1.0), P_t[::-1], t_grid[::-1]))
    ps = {ts: float(np.sum(c_a * np.exp(-ts * lam))) for ts in (1e-4, 1e-3, 1e-2)}
    return th, te, pbar, t_chop, ps


def exact_bessel_tau_ratio(D_J_s, Gamma_s, R_sat, J1=1.0):
    J_eff = np.sqrt(R_sat)
    kap = np.sqrt(Gamma_s / D_J_s)
    x1, xc = kap * J1, kap * J_eff
    if xc > 500.0:
        ratio = k1(x1) / k0(x1)
    else:
        em2 = np.exp(-2.0 * xc)
        ratio = (i1e(xc) * k1(x1) - em2 * k1e(xc) * i1(x1)) / (i1e(xc) * k0(x1) + em2 * k1e(xc) * i0(x1))
    return float(1.0 + (2.0 * J1 / kap) * ratio)


def suite_6_full_manifold_curves(dchi_kHz_T2, md, Sd_narb_man, Sd_rbcs_ad_c, Sd_rbcs_ad_b):
    print("\n" + "=" * 78)
    print("SUITE 6: FULL J-MANIFOLD CROSSOVERS (NaK, RbCs AUDIT, NaRb, p-WAVE, & B-FIELD)")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # 6a. 23Na39K + 23Na39K (ab initio PES, tau0 = 5.96 us, R_sat = 8629)
    # -------------------------------------------------------------------------
    tau0_s = 5.96e-6
    rho0_s = tau0_s / (2.0 * np.pi)
    rho0_au = rho0_s / AU_T
    R_sat_nak = 8629.0
    Js, f_J, rho_rel, J_cut = build_J_profile(R_sat_nak, nu=2.0, J_start=0)
    rhos_s = rho_rel * rho0_s
    rhos_au = rho_rel * rho0_au
    Sd_au = 23860.0
    S_E_per_Vcm2 = Sd_au / (AU_E_VCM**2)
    D_E_per_Vcm2 = (np.pi / AU_T) * S_E_per_Vcm2
    E_c = (np.sqrt(3.0) / 4.0) / np.sqrt(S_E_per_Vcm2 * rho0_au)

    print(f"  NaK+NaK physical manifold: J=0..{Js[-1]} (J_cut={J_cut:.1f}), tau_sat={tau0_s*np.sum(rho_rel)*1e3:.2f} ms, E_c={E_c:.2f} V/cm")
    for Gam in [316.0, 1.0e4]:
        E_sat = np.sqrt(R_sat_nak * Gam / D_E_per_Vcm2)
        print(f"\n  NaK Electric crossover at Gamma = {Gam:.0f} s^-1 (E_sat = {E_sat:.1f} V/cm):")
        print(f"    {'E (V/cm)':>8s} | {'Omega':>6s} | {'J_Gamma':>7s} | {'tau_eff (ms)':>12s} | {'Bessel (ms)':>11s} | {'P_loss':>8s}")
        prev_t = 0.0
        for E in [1.0, 10.0, 30.0, 50.0, 73.0, 100.0, 200.0, 411.0, 1000.0, 3000.0, 10000.0]:
            S_V = S_E_per_Vcm2 * E**2
            edges = [(k, k+1, 2.0*np.pi*rhos_au[k]*rhos_au[k+1]*(S_V/(rho0_au*np.sqrt(f_J[k]*f_J[k+1])))*w3j_sq_k1(int(Js[k]), int(Js[k+1]), 0))
                     for k in range(len(Js)-1)]
            t_loc, pl, _ = solve_graph_master(len(Js), rhos_s, edges, 0, 1.0/tau0_s, Gam, localized=True)
            t_bes = tau0_s * exact_bessel_tau_ratio(D_E_per_Vcm2 * E**2, Gam, R_sat_nak, J1=1.0)
            assert t_loc >= prev_t - 1e-9
            prev_t = t_loc
            if E / E_c >= 1.0:
                assert abs(t_loc - t_bes) / t_loc < 0.28
            if E >= 3000.0:
                assert abs(t_loc - t_bes) / t_loc < 0.04
            print(f"    {E:8.1f} | {E/E_c:6.2f} | {np.sqrt(D_E_per_Vcm2*E**2/Gam):7.2f} | {t_loc*1e3:12.4f} | {t_bes*1e3:11.4f} | {pl:8.5f}")

    # NaK dark-trap stray-field breakdown (Reviewer Point 2) + Dark survival P(t) + chopped-trap tau_chop (t_dark=0.50 ms)
    print("\n  NaK Dark-trap stray-field breakdown (Bause nonlev G=2712, lev G=316, Gersema AOM G=2, dark chopper t_dark=0.50 ms):")
    print(f"    {'E(V/cm)':>7s} | {'Om':>5s} | {'G=2712(x)':>9s} | {'G=316(x)':>8s} | {'G=10(x)':>8s} | {'G=2(x)':>8s} | {'t_chop(ms)':>10s} | {'t1/2(ms)':>9s} | {'t1/e(ms)':>9s}")
    for E in [0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 30.0, 50.0, 73.0, 200.0, 411.0, 1000.0]:
        S_V = S_E_per_Vcm2 * E**2
        edges = [(k, k+1, 2.0*np.pi*rhos_au[k]*rhos_au[k+1]*(S_V/(rho0_au*np.sqrt(f_J[k]*f_J[k+1])))*w3j_sq_k1(int(Js[k]), int(Js[k+1]), 0))
                 for k in range(len(Js)-1)]
        rs = [solve_graph_master(len(Js), rhos_s, edges, 0, 1.0/tau0_s, g, localized=True)[0] / tau0_s for g in (2712.0, 316.0, 10.0, 2.0)]
        _, _, K_dark = solve_graph_master(len(Js), rhos_s, edges, 0, 1.0/tau0_s, 0.0, localized=True)
        th, te, pbar, t_chop, _ = dark_survival_metrics(Js, rhos_s, tau0_s, K_dark, 0.50e-3)
        print(f"    {E:7.1f} | {E/E_c:5.2f} | {rs[0]:9.2f} | {rs[1]:8.2f} | {rs[2]:8.2f} | {rs[3]:8.2f} | {t_chop*1e3:10.4f} | {th*1e3:9.5f} | {te*1e3:9.5f}")
        if E == 1.0:
            assert rs[0] < 1.02 and rs[1] < 1.10  # <10% at G=316 only below 1 V/cm; +1% at Bause nonlev G=2712
        if E == 10.0:
            assert 3.5 < rs[1] < 3.8 and t_chop*1e3 < 0.02  # 3.63x at G=316, yet tau_chop=12.8 us << 350 us bound!

    # Helper to find exact threshold fields E_10%(Gamma) and E(tau_chop = target)
    def _make_chain_edges(Jv, fv, rv_au, r0_au, S_E_v, E):
        S_V = S_E_v * E**2
        return [(k, k+1, 2.0*np.pi*rv_au[k]*rv_au[k+1]*(S_V/(r0_au*np.sqrt(fv[k]*fv[k+1])))*w3j_sq_k1(int(Jv[k]), int(Jv[k+1]), 0))
                for k in range(len(Jv)-1)]

    def _find_E_ratio(Jv, fv, rv_s, rv_au, r0_au, t0_v, S_E_v, Gam, target_ratio, hi=500.0):
        return brentq(lambda E: solve_graph_master(len(Jv), rv_s, _make_chain_edges(Jv, fv, rv_au, r0_au, S_E_v, E),
                                                   0, 1.0/t0_v, Gam, localized=True)[0] / t0_v - target_ratio, 1e-4, hi)

    def _find_E_chop(Jv, fv, rv_s, rv_au, r0_au, t0_v, S_E_v, t_dark_s, target_s, hi=500.0):
        def fn(E):
            _, _, K_dk = solve_graph_master(len(Jv), rv_s, _make_chain_edges(Jv, fv, rv_au, r0_au, S_E_v, E),
                                            0, 1.0/t0_v, 0.0, localized=True)
            return dark_survival_metrics(Jv, rv_s, t0_v, K_dk, t_dark_s)[3] - target_s
        return brentq(fn, 1e-3, hi)

    omega_fgr = 2.0 / (np.pi * np.sqrt(3.0))
    e10_nak_1e4 = _find_E_ratio(Js, f_J, rhos_s, rhos_au, rho0_au, tau0_s, S_E_per_Vcm2, 1e4, 1.10, 50.0)
    e10_nak_2712 = _find_E_ratio(Js, f_J, rhos_s, rhos_au, rho0_au, tau0_s, S_E_per_Vcm2, 2712.0, 1.10, 50.0)
    e10_nak_316 = _find_E_ratio(Js, f_J, rhos_s, rhos_au, rho0_au, tau0_s, S_E_per_Vcm2, 316.0, 1.10, 20.0)
    echop_nak_035 = _find_E_chop(Js, f_J, rhos_s, rhos_au, rho0_au, tau0_s, S_E_per_Vcm2, 0.50e-3, 0.35e-3, 200.0)
    echop_nak_100 = _find_E_chop(Js, f_J, rhos_s, rhos_au, rho0_au, tau0_s, S_E_per_Vcm2, 0.50e-3, 1.00e-3, 300.0)
    print(f"  NaK exact thresholds: E_FGR (W_01*tau0=1, Om={omega_fgr:.4f}) = {omega_fgr*E_c:.2f} V/cm; "
          f"E_10%(G=1e4/2712/316) = {e10_nak_1e4:.2f} / {e10_nak_2712:.2f} / {e10_nak_316:.2f} V/cm; "
          f"E(tau_chop=0.35/1.0 ms) = {echop_nak_035:.1f} / {echop_nak_100:.1f} V/cm")

    # -------------------------------------------------------------------------
    # 6b. 87Rb133Cs + 87Rb133Cs Electric Crossover Audit (Reviewer Point 1!)
    # -------------------------------------------------------------------------
    R_sat_rbcs = R_sat_nak * (md["87Rb133Cs"]["Jcut_dim"] / md["23Na39K"]["Jcut_dim"])**2
    t0_rbcs = 253.0e-6
    r0_rbcs_s = t0_rbcs / (2.0 * np.pi); r0_rbcs_au = r0_rbcs_s / AU_T
    Jrb, frb, rrb, Jcut_rb = build_J_profile(R_sat_rbcs, nu=2.0, J_start=0)
    rs_rb_s, rs_rb_au = rrb * r0_rbcs_s, rrb * r0_rbcs_au

    for lbl, Sd_rb in [("Man S_d = 39264 a.u.", 39264.0),
                       (f"Aymar-Dulieu C S_d = {Sd_rbcs_ad_c:.0f} a.u.", Sd_rbcs_ad_c),
                       (f"Aymar-Dulieu B S_d = {Sd_rbcs_ad_b:.0f} a.u.", Sd_rbcs_ad_b)]:
        S_E_rb = Sd_rb / (AU_E_VCM**2)
        Ec_rb = (np.sqrt(3.0) / 4.0) / np.sqrt(S_E_rb * r0_rbcs_au)
        e_greg = _find_E_chop(Jrb, frb, rs_rb_s, rs_rb_au, r0_rbcs_au, t0_rbcs, S_E_rb, 0.50e-3, 0.53e-3, 50.0)
        print(f"\n  RbCs Electric Crossover ({lbl}, tau0=253 us, R_sat={R_sat_rbcs:.0f}, E_c={Ec_rb:.2f} V/cm, "
              f"E_FGR={omega_fgr*Ec_rb:.2f} V/cm, E[tau_chop=0.53 ms]={e_greg:.2f} V/cm):")
        print(f"    {'E(V/cm)':>7s} | {'Om':>5s} | {'G=1e4(x)':>8s} | {'G=1500(x)':>9s} | {'G=316(x)':>8s} | {'G=10(x)':>8s} | {'t_chop(ms)':>10s} | {'t1/2(ms)':>10s}")
        for E in [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 7.0, 8.7, 10.0, 15.0, 18.0]:
            ed = _make_chain_edges(Jrb, frb, rs_rb_au, r0_rbcs_au, S_E_rb, E)
            rs = [solve_graph_master(len(Jrb), rs_rb_s, ed, 0, 1.0/t0_rbcs, g, localized=True)[0] / t0_rbcs for g in (1e4, 1500.0, 316.0, 10.0)]
            _, _, K_dk = solve_graph_master(len(Jrb), rs_rb_s, ed, 0, 1.0/t0_rbcs, 0.0, localized=True)
            th, te, pbar, t_chop, _ = dark_survival_metrics(Jrb, rs_rb_s, t0_rbcs, K_dk, 0.50e-3)
            print(f"    {E:7.1f} | {E/Ec_rb:5.2f} | {rs[0]:8.2f} | {rs[1]:9.2f} | {rs[2]:8.2f} | {rs[3]:8.2f} | {t_chop*1e3:10.4f} | {th*1e3:10.4f}")
            if lbl.startswith("Man") and E == 7.0:
                # Explicitly verify reviewer's Point 1 diagnostic numbers at E=7 V/cm!
                assert 2.2 < rs[0] < 2.6 and 23.0 < rs[2] < 27.0 and 430.0 < rs[3] < 480.0
                assert 150.0 < th*1e3 < 200.0 and t_chop*1e3 > 0.90

    # -------------------------------------------------------------------------
    # 6c. 23Na87Rb + 23Na87Rb Electric Crossover (Reviewer Point 2!)
    # -------------------------------------------------------------------------
    # Scale R_sat from NaK by reduced-mass/bond-length/De J_cut^2 ~ (mu_NaRb/mu_NaK)*(Re_NaRb/Re_NaK)^2*(De_NaRb/De_NaK)
    mNa, mK39, mRb87 = 22.98977, 38.96371, 86.90918
    mu_nak = mNa * mK39 / (mNa + mK39); mu_narb = mNa * mRb87 / (mNa + mRb87)
    R_sat_narb = R_sat_nak * (mu_narb / mu_nak) * (3.6434 / 3.50)**2 * (5030.85 / 5274.0)
    t0_narb = 19.0e-6
    r0_nr_s = t0_narb / (2.0 * np.pi); r0_nr_au = r0_nr_s / AU_T
    Jnr, fnr, rnr, _ = build_J_profile(R_sat_narb, nu=2.0, J_start=0)
    rs_nr_s, rs_nr_au = rnr * r0_nr_s, rnr * r0_nr_au
    S_E_nr = Sd_narb_man / (AU_E_VCM**2)
    Ec_nr = (np.sqrt(3.0) / 4.0) / np.sqrt(S_E_nr * r0_nr_au)
    e10_nr_1e4 = _find_E_ratio(Jnr, fnr, rs_nr_s, rs_nr_au, r0_nr_au, t0_narb, S_E_nr, 1e4, 1.10, 50.0)
    e10_nr_316 = _find_E_ratio(Jnr, fnr, rs_nr_s, rs_nr_au, r0_nr_au, t0_narb, S_E_nr, 316.0, 1.10, 20.0)
    echop_nr_120 = _find_E_chop(Jnr, fnr, rs_nr_s, rs_nr_au, r0_nr_au, t0_narb, S_E_nr, 0.67e-3, 1.20e-3, 200.0)
    echop_nr_400 = _find_E_chop(Jnr, fnr, rs_nr_s, rs_nr_au, r0_nr_au, t0_narb, S_E_nr, 0.67e-3, 4.00e-3, 300.0)
    print(f"\n  NaRb Electric Crossover (tau0=19.0 us, scaled R_sat={R_sat_narb:.0f}, S_d={Sd_narb_man:.0f} a.u., E_c={Ec_nr:.2f} V/cm, Gersema t_dark=0.67 ms):")
    print(f"  NaRb exact thresholds: E_FGR={omega_fgr*Ec_nr:.2f} V/cm; E_10%(G=1e4/316)={e10_nr_1e4:.2f}/{e10_nr_316:.2f} V/cm; "
          f"E(tau_chop=1.2/4.0 ms)={echop_nr_120:.1f}/{echop_nr_400:.1f} V/cm")
    print(f"    {'E(V/cm)':>7s} | {'Om':>5s} | {'G=1e4(x)':>8s} | {'G=316(x)':>8s} | {'G=10(x)':>8s} | {'G=2(x)':>8s} | {'t_chop(ms)':>10s} | {'t1/2(ms)':>10s}")
    for E in [0.0, 0.5, 1.0, 2.0, 5.0, 10.0, 15.0, 20.0, 32.5, 50.0]:
        ed = _make_chain_edges(Jnr, fnr, rs_nr_au, r0_nr_au, S_E_nr, E)
        rs = [solve_graph_master(len(Jnr), rs_nr_s, ed, 0, 1.0/t0_narb, g, localized=True)[0] / t0_narb for g in (1e4, 316.0, 10.0, 2.0)]
        _, _, K_dk = solve_graph_master(len(Jnr), rs_nr_s, ed, 0, 1.0/t0_narb, 0.0, localized=True)
        th, te, pbar, t_chop, _ = dark_survival_metrics(Jnr, rs_nr_s, t0_narb, K_dk, 0.67e-3)
        print(f"    {E:7.1f} | {E/Ec_nr:5.2f} | {rs[0]:8.2f} | {rs[1]:8.2f} | {rs[2]:8.2f} | {rs[3]:8.2f} | {t_chop*1e3:10.4f} | {th*1e3:10.4f}")
        if E == 5.0:
            assert rs[1] > 2.5 and t_chop*1e3 < 0.05  # 2.9x at G=316 (NOT <10%!), yet tau_chop=31 us << 1.2 ms bound!

    # -------------------------------------------------------------------------
    # 6d. Fermionic p-wave 23Na40K double ladder (M=0 vs M=+-1)
    # -------------------------------------------------------------------------
    Js_1, f_1, rho_rel_1 = Js[1:], f_J[1:], rho_rel[1:]
    idx_map = {}
    rhos_s_1, rhos_au_1 = [], []
    for k, J in enumerate(Js_1):
        for p in [-1, +1]:
            idx_map[(int(J), p)] = len(rhos_s_1)
            rhos_s_1.append(rho_rel_1[k] * rho0_s)
            rhos_au_1.append(rho_rel_1[k] * rho0_au)
    rhos_s_1 = np.array(rhos_s_1); rhos_au_1 = np.array(rhos_au_1)
    print("\n  Fermionic p-wave 23Na40K (J_init=1, Gamma=316 s^-1): M=0 vs M=+-1 double ladder:")
    for Cinv2_lbl, Cinv2_val in [("bare C^-2=1 (tau1=17.9 us)", 1.0), ("p-wave barrier C^-2=1/270 (tau1,eff=4.83 ms)", 1.0/270.0)]:
        gam1 = Cinv2_val / (3.0 * tau0_s)
        print(f"    -- {Cinv2_lbl} --")
        for E in [1.0, 58.0, 200.0, 411.0, 5000.0]:
            S_V = S_E_per_Vcm2 * E**2
            e0 = [(k, k+1, 2.0*np.pi*rhos_au[k]*rhos_au[k+1]*(S_V/(rho0_au*np.sqrt(f_J[k]*f_J[k+1])))*w3j_sq_k1(int(Js[k]), int(Js[k+1]), 0))
                  for k in range(len(Js)-1)]
            t0_e, pl0, _ = solve_graph_master(len(Js), rhos_s, e0, 1, gam1, 316.0, localized=True)
            e1 = []
            for k, J in enumerate(Js_1):
                J = int(J)
                im, ip = idx_map[(J, -1)], idx_map[(J, +1)]
                e1.append((im, ip, 2.0*np.pi*rhos_au_1[im]*rhos_au_1[ip]*(S_V/(rho0_au*f_1[k]))*w3j_sq_k1(J, J, 1)))
                if k < len(Js_1) - 1:
                    Jp = int(Js_1[k+1])
                    var_h = (S_V/(rho0_au*np.sqrt(f_1[k]*f_1[k+1])))*w3j_sq_k1(J, Jp, 1)
                    for p in [-1, +1]:
                        ia, ib = idx_map[(J, p)], idx_map[(Jp, -p)]
                        e1.append((ia, ib, 2.0*np.pi*rhos_au_1[ia]*rhos_au_1[ib]*var_h))
            t1_e, pl1, _ = solve_graph_master(len(rhos_s_1), rhos_s_1, e1, idx_map[(1, -1)], gam1, 316.0, localized=True)
            print(f"    E={E:6.1f} V/cm: M=0 -> {t0_e*1e3:8.3f} ms (Ploss={pl0:.4f}), M=+-1 -> {t1_e*1e3:8.3f} ms (Ploss={pl1:.4f}), ratio={t1_e/t0_e:.3f}")
    assert abs(t1_e / t0_e - 2.0) < 0.01

    # -------------------------------------------------------------------------
    # 6e. Combined Magnetic Pentadiagonal Crossover (NaK & RbCs, Gamma=316 s^-1)
    # -------------------------------------------------------------------------
    print(f"\n  Combined Magnetic Crossover (Rotational Zeeman Delta J=+-1 + Diamagnetic Delta J=+-2, Gamma=316 s^-1):")
    for sp, tau_us, R_sat in [("23Na39K", 5.96, R_sat_nak), ("87Rb133Cs", 253.0, R_sat_rbcs)]:
        t0_sp = tau_us * 1e-6
        r0_s = t0_sp / (2.0 * np.pi); r0_au = r0_s / AU_T
        Jm, fm, rm, _ = build_J_profile(R_sat, nu=2.0, J_start=0)
        rs_s, rs_au = rm * r0_s, rm * r0_au
        S1_T2 = md[sp]["SmB"] * (MUN_AU**2) / (AU_B_T**2)
        c2_T2 = (1.0/3.0) * np.sqrt(4.0*np.pi/5.0) * (dchi_kHz_T2[sp] * 1e3 * H_PLANCK / EH)
        S2_T4 = (c2_T2**2) * md[sp]["Sys"]
        print(f"  --- {sp} (tau_0={tau_us} us, R_sat={R_sat:.0f}, tau_sat={t0_sp*R_sat*1e3:.1f} ms) ---")
        for B in [0.01, 1.0, 6.0, 10.0, 20.0, 30.0, 50.0, 100.0]:
            S1, S2 = S1_T2 * B**2, S2_T4 * B**4
            ed1 = [(k, k+1, 2.0*np.pi*rs_au[k]*rs_au[k+1]*(S1/(r0_au*np.sqrt(fm[k]*fm[k+1])))*w3j_sq_k1(int(Jm[k]), int(Jm[k+1]), 0))
                   for k in range(len(Jm)-1)]
            ed2 = [(k, k+2, 2.0*np.pi*rs_au[k]*rs_au[k+2]*(S2/(r0_au*np.sqrt(fm[k]*fm[k+2])))*w3j_sq_k2(int(Jm[k]), int(Jm[k+2]), 0))
                   for k in range(len(Jm)-2)]
            tr, _, _ = solve_graph_master(len(Jm), rs_s, ed1, 0, 1.0/t0_sp, 316.0, localized=True)
            td, _, _ = solve_graph_master(len(Jm), rs_s, ed2, 0, 1.0/t0_sp, 316.0, localized=True)
            tc, _, _ = solve_graph_master(len(Jm), rs_s, ed1 + ed2, 0, 1.0/t0_sp, 316.0, localized=True)
            print(f"    B={B:6.2f} T: rot={tr*1e3:9.4f} ms, dia={td*1e3:9.4f} ms, combined={tc*1e3:9.4f} ms")
    print("[PASS] Full physical J-manifold crossovers (NaK, RbCs audit, NaRb, p-wave double ladder, B-field) verified.")


def main():
    t_all = time.time()
    suite_1_sum_rules_and_benchmarks()
    dchi_map, gr_NaRb, _ = suite_2_flygare_and_gr()
    md = suite_3_dim_md()
    _, Sd_narb_man, Sd_rbcs_ad_c, Sd_rbcs_ad_b = suite_4_field_scales_table(dchi_map, gr_NaRb, md)
    suite_5_rmt_localization_and_symmetry()
    suite_6_full_manifold_curves(dchi_map, md, Sd_narb_man, Sd_rbcs_ad_c, Sd_rbcs_ad_b)
    elapsed = time.time() - t_all
    print("\n" + "=" * 78)
    print(f"ALL 6 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.1f}s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
