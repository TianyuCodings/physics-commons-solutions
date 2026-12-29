#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-000515:
Enthalpic and entropic stabilization of metallic quasicrystals.

Reproduces and asserts every numerical result, exact algebraic identity,
group-theoretic phason projector, CALPHAD peritectic/congruent reassessment,
two-sublattice solvus curve, Fibonacci approximant scaling extrapolation,
pressure derivative, and cross-family entropy-channel budget reported in
SOLUTION.md.

Dependencies: Python 3 stdlib, numpy, scipy (no network, < 2 s runtime).
"""

import math
import numpy as np
from scipy.optimize import brentq

# =============================================================================
# Fundamental physical constants (CODATA 2018 / exact SI)
# =============================================================================
R_GAS = 8.31446261815324          # J / (mol K)
KB_EV = 8.617333262145179e-5      # eV / K
EV_TO_J = 96485.33212331002       # J / (mol eV)  (Faraday constant)
EV_A3_TO_GPA = 160.2176634        # GPa / (eV / A^3)
GPA_A3_TO_MEV = 1000.0 / EV_A3_TO_GPA  # 6.241509074 meV / (GPa * A^3)
TAU = 0.5 * (1.0 + math.sqrt(5.0))


def H2(p: float) -> float:
    """Binary Shannon entropy -p ln p - (1-p) ln(1-p) in units of k_B."""
    p = min(max(p, 1e-15), 1.0 - 1e-15)
    return -(p * math.log(p) + (1.0 - p) * math.log(1.0 - p))


# =============================================================================
# SECTION 1: Exact Sc-Zn and Yb-Cd convex-hull & CALPHAD reassessment
# Sources: Baek et al. (2025, arXiv:2404.05200, Tables S3-S6);
#          Sannemo-Targama et al. (2026, ACS Omega / PMC13625119, Tables 1-3);
#          Dinsdale (1991, SGTE fusion free energies for Zn, Sc).
# =============================================================================
def dG_fus_Zn(T: float) -> float:
    """SGTE (Dinsdale 1991) liquid-minus-hcp Gibbs energy of Zn [J/mol]."""
    return 7157.213 - 10.292990 * T


def dG_fus_Sc(T: float) -> float:
    """Linearized hcp-to-liquid Gibbs energy of Sc [J/mol] (Tm=1814 K, hcp->bcc->L)."""
    return 18110.0 - 10.26 * T


def G_liq_ScZn(x_Zn: float, T: float) -> float:
    """Redlich-Kister liquid Gibbs energy relative to hcp Sc + hcp Zn [J/mol]
    using Baek et al. (2025) Table S5 parameters."""
    x_Sc = 1.0 - x_Zn
    L0 = -83967.0 + 10.7848 * T
    L1 = 15273.0
    g_ref = x_Sc * dG_fus_Sc(T) + x_Zn * dG_fus_Zn(T)
    g_id = R_GAS * T * (
        x_Sc * math.log(max(x_Sc, 1e-15)) + x_Zn * math.log(max(x_Zn, 1e-15))
    )
    g_ex = x_Sc * x_Zn * (L0 + L1 * (x_Sc - x_Zn))
    return g_ref + g_id + g_ex


def verify_section1_sczn_ybcd():
    print("=" * 78)
    print("SECTION 1: Sc-Zn & Yb-Cd CONVEX HULL, CALPHAD REASSESSMENT, AND PRESSURE")
    print("=" * 78)

    # Exact stoichiometries
    x_Sc6 = 1.0 / 7.0       # ScZn6  (Sc_14.286 Zn_85.714)
    x_Sc12 = 1.0 / 13.0     # ScZn12 (Sc_7.692  Zn_92.308)
    x_QC = 0.12             # Sc12Zn88 (i-ScZn7.33 nominal)

    w6 = (x_QC - x_Sc12) / (x_Sc6 - x_Sc12)
    w12 = 1.0 - w6
    w_qc_for_12 = x_Sc12 / x_QC
    assert abs(w6 - 98.0 / 150.0) < 1e-12
    assert abs(w12 - 52.0 / 150.0) < 1e-12
    assert abs(w_qc_for_12 - 25.0 / 39.0) < 1e-12

    # 1A. Convex-hull comparison: Baek (2025) vs Sannemo-Targama (2026)
    H_ScZn6_Baek, H_ScZn12_Baek, H_iQC_Baek = -237.0, -130.0, -222.0
    H_ScZn6_2026, H_ScZn12_2026 = -250.0, -139.0  # Table 3 (eV -> meV)

    E_tie_Baek = w6 * H_ScZn6_Baek + w12 * H_ScZn12_Baek
    E_tie_Zn_Baek = (x_QC / x_Sc6) * H_ScZn6_Baek
    dE_hull_Baek = H_iQC_Baek - E_tie_Baek
    dE_hull_Zn_Baek = H_iQC_Baek - E_tie_Zn_Baek
    dE_ScZn12_Baek = H_ScZn12_Baek - w_qc_for_12 * H_iQC_Baek

    E_tie_2026 = w6 * H_ScZn6_2026 + w12 * H_ScZn12_2026
    dE_hull_CaseA = H_iQC_Baek - E_tie_2026
    dE_ScZn12_CaseA = H_ScZn12_2026 - w_qc_for_12 * H_iQC_Baek
    # Using Table 3 kJ/mol values (-24.14, -21.42, -13.37 kJ/mol)
    dH_ScZn12_kJ = -13.37 - w_qc_for_12 * (-21.42)
    dE_ScZn12_kJ_meV = dH_ScZn12_kJ * 1000.0 / (EV_TO_J / 1000.0)  # +3.7391 meV/atom

    # Cross-code DFT shift on identical 13-atom ThMn12-type ScZn12:
    cross_code_shift = H_ScZn12_2026 - H_ScZn12_Baek  # -9.0 meV/atom
    H_iQC_CaseB = H_iQC_Baek + cross_code_shift       # -231.0 meV/atom
    dE_hull_CaseB = H_iQC_CaseB - E_tie_2026
    dE_ScZn12_CaseB = H_ScZn12_2026 - w_qc_for_12 * H_iQC_CaseB

    assert abs(dE_hull_Baek - (-22.09333333)) < 1e-4
    assert abs(dE_hull_Zn_Baek - (-22.92)) < 1e-4
    assert abs(dE_hull_CaseA - (-10.48)) < 1e-4
    assert abs(cross_code_shift - (-9.0)) < 1e-9
    assert abs(dE_hull_CaseB - (-19.48)) < 1e-4
    assert abs(dE_ScZn12_CaseA - 3.3076923) < 1e-4
    assert abs(dE_ScZn12_kJ_meV - 3.7391) < 1e-3
    assert abs(dE_ScZn12_CaseB - 9.0769231) < 1e-4

    print(f"Tie-line weights at Sc12Zn88: w(ScZn6) = {w6:.5f}, w(ScZn12) = {w12:.5f}")
    print(f"Baek (2025) hull margin: dE_hull = {dE_hull_Baek:+.2f} meV/at (vs ScZn6+Zn: {dE_hull_Zn_Baek:+.2f} meV/at)")
    print(f"Case A (unshifted Table 3): dE_hull = {dE_hull_CaseA:+.2f} +/- 10 meV/at; ScZn12 above iQC+Zn = {dE_ScZn12_CaseA:+.2f} meV/at ({dE_ScZn12_kJ_meV:+.2f} meV/at from kJ/mol)")
    print(f"Cross-code shift on identical ScZn12 (QE 2026 - DFT-FE 2025) = {cross_code_shift:+.1f} meV/at")
    print(f"Case B (-9 meV shifted iQC = -231 meV/at): dE_hull = {dE_hull_CaseB:+.2f} +/- 10 meV/at; ScZn12 above iQC+Zn = {dE_ScZn12_CaseB:+.2f} meV/at")

    # 1B. Diagnosis of Baek et al. (2025) Table S5 entropy anomaly
    S6_B, S12_B, Sqc_B = -5.7117, -4.3402, -7.5554
    dS_qc_vs_6_B = Sqc_B - S6_B
    dS_qc_vs_tie_B = Sqc_B - (w6 * S6_B + w12 * S12_B)
    assert abs(dS_qc_vs_6_B - (-1.8437)) < 1e-4
    assert abs(dS_qc_vs_tie_B - (-2.3192)) < 1e-4

    # Verify liquid-solid tangent reproduction of Baek Table S5 at Tp = 778.0 K
    xs = np.linspace(0.90, 0.99998, 25000)
    Gls_778 = np.array([G_liq_ScZn(x, 778.0) for x in xs])
    G6_B_778 = -22841.0 - 778.0 * S6_B
    idx_B = int(np.argmin((Gls_778 - G6_B_778) / (xs - 6.0 / 7.0)))
    G_tan_B_778 = G6_B_778 + ((Gls_778[idx_B] - G6_B_778) / (xs[idx_B] - 6.0 / 7.0)) * (0.88 - 6.0 / 7.0)
    G_qc_B_778 = -21467.0 - 778.0 * Sqc_B
    assert abs(G_qc_B_778 - G_tan_B_778) < 5.0  # reproduces Baek equilibrium within 2 J/mol!
    print(f"Baek Table S5 reproduction at Tp=778 K: G_qc - G_tan = {G_qc_B_778 - G_tan_B_778:+.2f} J/mol")
    print(f"Baek Table S5 anomaly: S(iQC)-S(ScZn6) = {dS_qc_vs_6_B:+.4f} J/(mol*K) ({dS_qc_vs_6_B/R_GAS:+.4f} kB/at)")
    print(f"                       S(iQC)-S_tie    = {dS_qc_vs_tie_B:+.4f} J/(mol*K) ({dS_qc_vs_tie_B/R_GAS:+.4f} kB/at)")

    # 1C. Revised Sc-Zn peritectic reassessment with 2026 ACS Omega data
    Tm6, Tp_QC, Tp_12 = 1093.15, 898.15, 778.15
    H6_rev_J, H12_rev_J = -24140.0, -13370.0
    S6_rev = (H6_rev_J - G_liq_ScZn(6.0 / 7.0, Tm6)) / Tm6
    G6_898 = H6_rev_J - Tp_QC * S6_rev
    Gls_898 = np.array([G_liq_ScZn(x, Tp_QC) for x in xs])
    idx898 = int(np.argmin((Gls_898 - G6_898) / (xs - 6.0 / 7.0)))
    slope898 = (Gls_898[idx898] - G6_898) / (xs[idx898] - 6.0 / 7.0)
    G_tan_QC_898 = G6_898 + slope898 * (0.88 - 6.0 / 7.0)
    Gls_778_rev = np.array([G_liq_ScZn(x, Tp_12) for x in xs])

    def eval_sczn_case(H_qc_meV: float):
        H_qc_J = H_qc_meV * EV_TO_J / 1000.0
        S_qc = (H_qc_J - G_tan_QC_898) / Tp_QC
        G_qc_778 = H_qc_J - Tp_12 * S_qc
        idx778 = int(np.argmin((Gls_778_rev - G_qc_778) / (xs - 0.88)))
        slope778 = (Gls_778_rev[idx778] - G_qc_778) / (xs[idx778] - 0.88)
        G_tan_12 = G_qc_778 + slope778 * (12.0 / 13.0 - 0.88)
        S_12 = (H12_rev_J - G_tan_12) / Tp_12
        dH_12_J = H12_rev_J - w_qc_for_12 * H_qc_J
        dS_12_J = S_12 - w_qc_for_12 * S_qc
        T_eut_12 = dH_12_J / dS_12_J
        omega_ratio = math.exp(-(dS_12_J / R_GAS) / 3.0)
        return {
            "S_qc": S_qc,
            "S_12": S_12,
            "dS_qc_6": S_qc - S6_rev,
            "dS_qc_tie": S_qc - (w6 * S6_rev + w12 * S_12),
            "dH_12_meV": dH_12_J * 1000.0 / EV_TO_J,
            "dS_12_J": dS_12_J,
            "T_eut_12": T_eut_12,
            "omega_ratio": omega_ratio,
        }

    caseA = eval_sczn_case(-222.0)
    caseB = eval_sczn_case(-231.0)
    case_up = eval_sczn_case(-212.0)

    assert abs(S6_rev - (-7.0565)) < 1e-3
    assert abs(caseA["dS_qc_6"] - 0.2470) < 5e-3
    assert abs(caseA["dS_12_J"] - 0.8588) < 5e-3
    assert abs(caseA["T_eut_12"] - 420.0) < 1.5
    assert abs(caseA["omega_ratio"] - 0.9662) < 5e-4
    assert abs(caseB["dS_qc_6"] - (-0.720)) < 5e-3
    assert abs(caseB["dS_12_J"] - 1.574) < 5e-3
    assert abs(caseB["T_eut_12"] - 582.9) < 1.5
    assert abs(case_up["dS_qc_6"] - 1.321) < 5e-3

    print(f"Revised ScZn6 (monocl, -24.14 kJ/mol, Tm=1093.15 K): S_rev(ScZn6) = {S6_rev:.4f} J/(mol*K)")
    print(f"  Case A (H_iQC=-222 meV/at): S(iQC)-S(ScZn6) = {caseA['dS_qc_6']:+.4f} J/(mol*K) ({caseA['dS_qc_6']/R_GAS:+.4f} kB/at)")
    print(f"    ScZn12 vs iQC+Zn: dH={caseA['dH_12_meV']:+.2f} meV/at, dS={caseA['dS_12_J']:+.4f} J/(mol*K) ({caseA['dS_12_J']/R_GAS:+.4f} kB/at), T_eut={caseA['T_eut_12']:.1f} K, omega_bar ratio={caseA['omega_ratio']:.4f}")
    print(f"  Case B (H_iQC=-231 meV/at): S(iQC)-S(ScZn6) = {caseB['dS_qc_6']:+.4f} J/(mol*K) ({caseB['dS_qc_6']/R_GAS:+.4f} kB/at)")
    print(f"    ScZn12 vs iQC+Zn: dH={caseB['dH_12_meV']:+.2f} meV/at, dS={caseB['dS_12_J']:+.4f} J/(mol*K) ({caseB['dS_12_J']/R_GAS:+.4f} kB/at), T_eut={caseB['T_eut_12']:.1f} K, omega_bar ratio={caseB['omega_ratio']:.4f}")

    # 1D. Yb-Cd congruent-melting sensitivity (Baek Table S4 & S6)
    x_1451, x_y6, x_yqc = 51.0 / 65.0, 6.0 / 7.0, 5.7 / 6.7
    w_1451 = (x_y6 - x_yqc) / (x_y6 - x_1451)
    w_y6 = 1.0 - w_1451
    E_tie_YbCd_S4 = w_1451 * (-249.0) + w_y6 * (-188.0)
    dE_YbCd_S4 = -201.0 - E_tie_YbCd_S4
    H_tie_YbCd_S6 = w_1451 * (-24064.0) + w_y6 * (-18603.0)
    S_tie_YbCd_S6 = w_1451 * 0.8416 + w_y6 * 0.9936
    dH_YbCd_S6 = -19355.0 - H_tie_YbCd_S6
    dS_YbCd_S6 = 0.8317 - S_tie_YbCd_S6
    assert abs(dE_YbCd_S4 - (-7.6199)) < 1e-3
    assert abs(dH_YbCd_S6 - (-270.35)) < 0.2
    assert abs(dS_YbCd_S6 - (-0.1485)) < 1e-3

    # Congruent melting pin at Tm = 909 K: delta_S = delta_H / 909 K
    dH_plus2 = 2.0 * EV_TO_J / 1000.0
    dS_plus2 = dS_YbCd_S6 + (dH_plus2 - dH_YbCd_S6) / 909.0
    T_eut_plus2 = dH_plus2 / dS_plus2
    dH_plus5 = 5.0 * EV_TO_J / 1000.0
    dS_plus5 = dS_YbCd_S6 + (dH_plus5 - dH_YbCd_S6) / 909.0
    T_eut_plus5 = dH_plus5 / dS_plus5
    assert abs(T_eut_plus2 - 534.2) < 0.5
    assert abs(T_eut_plus5 - 709.8) < 0.5
    print(f"Yb-Cd Table S4 dE_hull = {dE_YbCd_S4:+.2f} meV/at; Table S6 dH = {dH_YbCd_S6:+.1f} J/mol ({dH_YbCd_S6*1000/EV_TO_J:+.2f} meV/at), dS = {dS_YbCd_S6:+.4f} J/(mol*K) ({dS_YbCd_S6/R_GAS:+.4f} kB/at)")
    print(f"  Pinning congruent Tm=909 K: if dE_hull=+2.0 meV/at -> dS_req={dS_plus2/R_GAS:+.4f} kB/at, T_eut={T_eut_plus2:.1f} K; if +5.0 meV/at -> dS_req={dS_plus5/R_GAS:+.4f} kB/at, T_eut={T_eut_plus5:.1f} K")

    # 1E. Exact hydrostatic pressure derivatives d(Delta H)/dP = Delta V
    V_ScZn6, V_ScZn12, V_iScZn, V_Zn = 1.0 / 0.063, 1.0 / 0.065, 1.0 / 0.064, 1.0 / 0.064
    dV_iScZn = V_iScZn - (w6 * V_ScZn6 + w12 * V_ScZn12)
    dV_ScZn12 = V_ScZn12 - (w_qc_for_12 * V_iScZn + (1.0 - w_qc_for_12) * V_Zn)
    dHdP_iScZn = dV_iScZn * GPA_A3_TO_MEV
    dHdP_ScZn12 = dV_ScZn12 * GPA_A3_TO_MEV
    Pc_ScZn12 = caseA["dH_12_meV"] / abs(dHdP_ScZn12)

    V_1451, V_y6, V_iYbCd, V_21 = 1.0 / 0.041, 1.0 / 0.042, 1.0 / 0.043, 1.0 / 0.042
    dV_iYbCd = V_iYbCd - (w_1451 * V_1451 + w_y6 * V_y6)
    dHdP_iYbCd = dV_iYbCd * GPA_A3_TO_MEV
    dHdP_iYbCd_vs_21 = (V_iYbCd - V_21) * GPA_A3_TO_MEV

    assert abs(dHdP_iScZn - (-0.491)) < 1e-2
    assert abs(dHdP_ScZn12 - (-1.500)) < 1e-2
    assert abs(Pc_ScZn12 - 2.49) < 0.05
    assert abs(dHdP_iYbCd - (-3.777)) < 1e-2
    assert abs(dHdP_iYbCd_vs_21 - (-3.456)) < 1e-2
    print(f"Pressure derivatives d(dH)/dP = dV:")
    print(f"  i-ScZn vs ScZn6+ScZn12:    dV = {dV_iScZn:+.4f} A^3/at -> {dHdP_iScZn:+.3f} meV/(at*GPa)")
    print(f"  ScZn12 vs i-ScZn+Zn:       dV = {dV_ScZn12:+.4f} A^3/at -> {dHdP_ScZn12:+.3f} meV/(at*GPa), P_c(T=0) = {Pc_ScZn12:.2f} GPa")
    print(f"  i-YbCd5.7 vs Yb14Cd51+YbCd6: dV = {dV_iYbCd:+.4f} A^3/at -> {dHdP_iYbCd:+.3f} meV/(at*GPa) (vs 2/1 AC: {dHdP_iYbCd_vs_21:+.3f} meV/(at*GPa))")

    return eval_sczn_case, S6_rev, G_tan_QC_898


# =============================================================================
# SECTION 2: Exact Two-Sublattice Solvus & Entropy Bound for Branch-II i-ScZn
# Sources: Yamada et al. (2016, IUCrJ 3, 247; PMC4937780);
#          Sannemo-Targama et al. (2026, ACS Omega; PMC13625119).
# =============================================================================
def verify_section2_solvus(eval_sczn_case):
    print("\n" + "=" * 78)
    print("SECTION 2: EXACT TWO-SUBLATTICE SOLVUS & ENTROPY BOUND FOR i-ScZn")
    print("=" * 78)

    # Site fractions directly from Yamada et al. (2016) 3 compositions:
    # Start (ICO=1, DFP1=0, DFP2=0) -> ScZn7.6045
    # Ref 1 (ICO=1, DFP1=0.145, DFP2=0) -> ScZn7.38
    # Ref 2 (ICO=0.74, DFP1=1.00, DFP2=0.48) -> ScZn7.52
    f_ICO = 1.0 / (1.0 + 7.6045)
    f_d_R1 = (1.0 / (1.0 + 7.38) - f_ICO) / 0.145
    f_d_R2 = (1.0 / (1.0 + 7.52) - 0.74 * f_ICO) / 1.48
    assert abs(f_ICO - 0.11621826) < 1e-6
    assert abs(f_d_R1 - 0.021471) < 1e-4
    assert abs(f_d_R2 - 0.021195) < 1e-4
    assert abs(f_d_R1 - f_d_R2) / f_d_R2 < 0.015  # 1.3% agreement between Ref 1 & Ref 2!
    f_d = f_d_R2

    S_chem_ICO = f_ICO * H2(0.74)
    S_chem_DFP = f_d * H2(0.48)
    S_chem_R2 = S_chem_ICO + S_chem_DFP
    assert abs(S_chem_R2 - 0.08127) < 1e-4

    # Internal equilibrium antisite splitting at Canfield growth T = 480 C (753.15 K)
    T_synth = 753.15
    d_eps_eV = KB_EV * T_synth * math.log((0.74 / 0.26) * (0.52 / 0.48))
    assert abs(d_eps_eV * 1000.0 - 73.08) < 0.05

    def sublattice_eq(x_Sc: float, T: float):
        K = math.exp(d_eps_eV / (KB_EV * T))
        def res(y2):
            r = y2 / (1.0 - y2)
            y1 = (K * r) / (1.0 + K * r)
            return f_ICO * y1 + f_d * (1.0 + y2) - x_Sc
        y2 = brentq(res, 1e-10, 1.0 - 1e-10)
        r = y2 / (1.0 - y2)
        y1 = (K * r) / (1.0 + K * r)
        Sc = f_ICO * H2(y1) + f_d * H2(y2)
        return y1, y2, Sc

    # Exact Clausius-Clapeyron solvus sign bound at x_eq = 0.121, T = 778.15 K
    x_12 = 1.0 / 13.0
    x_eq0 = 0.121
    y1_0, y2_0, Sc_0 = sublattice_eq(x_eq0, 778.15)
    dx = 1e-6
    dS_dx = (sublattice_eq(x_eq0 + dx, 778.15)[2] - sublattice_eq(x_eq0 - dx, 778.15)[2]) / (2.0 * dx)
    dS12_max_kB = ((x_eq0 - x_12) / x_eq0) * (Sc_0 - x_eq0 * dS_dx)
    dS12_max_J = dS12_max_kB * R_GAS
    dE_12_max_573 = 573.15 * KB_EV * 1000.0 * dS12_max_kB
    dE_12_max_778 = 778.15 * KB_EV * 1000.0 * dS12_max_kB

    H_crit = brentq(lambda H: eval_sczn_case(H)["dS_12_J"] - dS12_max_J, -235.0, -205.0)
    assert abs(dS12_max_kB - 0.07053) < 2e-4
    assert abs(dS12_max_J - 0.5865) < 2e-3
    assert abs(H_crit - (-218.58)) < 0.15
    assert abs(dE_12_max_573 - 3.484) < 0.05
    assert abs(dE_12_max_778 - 4.730) < 0.05

    print(f"Yamada (2016) site fractions: f_ICO = {f_ICO:.5f}, f_d(R1) = {f_d_R1:.5f}, f_d(R2) = {f_d_R2:.5f} (1.3% agreement)")
    print(f"Ideal chemical entropy S_chem(R2) = {S_chem_R2:.5f} kB/at ({S_chem_R2*R_GAS:.4f} J/(mol*K))")
    print(f"Internal antisite splitting: eps_ICO - eps_DFP2 = {d_eps_eV*1000:.2f} meV/defect")
    print(f"Exact solvus sign bound (dx_eq/dT < 0): dS_12^tie < {dS12_max_kB:.5f} kB/at ({dS12_max_J:.4f} J/(mol*K))")
    print(f"  => Max T=0 hull height of ScZn12: {dE_12_max_573:.2f} meV/at (stable at 300 C), {dE_12_max_778:.2f} meV/at (stable at 505 C)")
    print(f"  => Critical i-ScZn enthalpy H_crit = {H_crit:.2f} meV/at (within Baek -222 +/- 10 meV/at)")

    # Trace exact two-sublattice solvus at H_iQC = -215.0 meV/at (0.7 sigma inside Baek)
    H_test = -215.0
    c_t = eval_sczn_case(H_test)
    s0_kB = (c_t["S_qc"] / R_GAS - Sc_0) / 0.120
    S_12_kB = c_t["S_12"] / R_GAS

    def H_ord(eps2_eV):
        y1, y2, _ = sublattice_eq(0.120, 753.15)
        return H_test / 1000.0 - (eps2_eV + d_eps_eV) * f_ICO * (1.0 - y1) - eps2_eV * f_d * (1.0 - y2)

    def tan_res(x, T, eps2_eV):
        y1, y2, Sc = sublattice_eq(x, T)
        Ho = H_ord(eps2_eV)
        Gq = Ho + (eps2_eV + d_eps_eV) * f_ICO * (1.0 - y1) + eps2_eV * f_d * (1.0 - y2) - KB_EV * T * (s0_kB * x + Sc)
        dGq_dx = -(eps2_eV + KB_EV * T * math.log((1.0 - y2) / y2)) - KB_EV * T * s0_kB
        G12 = -0.139 - KB_EV * T * S_12_kB
        return (Gq - G12) / (x - x_12) - dGq_dx

    eps2_fit = brentq(lambda e2: tan_res(0.121, 778.15, e2), -5.0, 5.0)
    tie_slope_meV = (250.0 - 139.0) / (1.0 / 7.0 - 1.0 / 13.0)
    eps2_ex = eps2_fit * 1000.0 - tie_slope_meV
    eps1_ex = (eps2_fit + d_eps_eV) * 1000.0 - tie_slope_meV
    assert abs(eps2_ex - 74.7) < 0.5
    assert abs(eps1_ex - 147.8) < 0.5

    solvus_pts = {}
    for T_C in [550, 505, 400, 300, 200]:
        T_K = T_C + 273.15
        x_sol = brentq(lambda x: tan_res(x, T_K, eps2_fit), 0.10, 0.158)
        f_prec = max(0.0, (x_sol - 0.120) / (x_sol - x_12))
        solvus_pts[T_C] = (x_sol, f_prec)
        print(f"  Solvus T={T_C:3d} C ({T_K:5.1f} K): x_Sc^eq = {100*x_sol:5.2f} at.%, ScZn12 precip from Sc12Zn88 = {100*f_prec:4.1f}%")
    assert 0.123 < solvus_pts[400][0] < 0.125
    assert 0.126 < solvus_pts[300][0] < 0.128
    assert 0.129 < solvus_pts[200][0] < 0.132
    print(f"  Excess Zn-on-Sc antisite energies above ScZn6-ScZn12 tie-line: DFP2 = {eps2_ex:+.1f} meV, ICO = {eps1_ex:+.1f} meV")


# =============================================================================
# SECTION 3: Exact 6D Phason-Strain Group Theory & Fibonacci Approximant Scaling
# Sources: Mihalkovic & Henley (2002, cond-mat/0205271);
#          Yamada et al. (2016, PMC4937780);
#          Mihalkovic & Widom (2020, arXiv:1908.03417, Table II);
#          Mihalkovic & Widom (2023, arXiv:2302.12110, Table III).
# =============================================================================
def verify_section3_phason_and_fibonacci():
    print("\n" + "=" * 78)
    print("SECTION 3: ICOSAHEDRAL PHASON IRREPS & FIBONACCI APPROXIMANT SCALING")
    print("=" * 78)

    # 3A. Exact 6D Fibonacci cubic approximant phason strain M_n = (-1)^(n+1) tau^-(2n+1)
    fib = [0, 1, 1, 2, 3, 5, 8, 13, 21]
    for n in range(1, 7):
        p, q = fib[n + 1], fib[n]
        M_exact = (q * TAU - p) / (p * TAU + q)
        M_closed = ((-1) ** (n + 1)) * (TAU ** (-(2 * n + 1)))
        assert abs(M_exact - M_closed) < 1e-15
    print("Verified exact identity M_{F_{n+1}/F_n} = (-1)^(n+1) * tau^(-(2n+1)) for n=1..6 to < 1e-15.")

    # 3B. Exact icosahedral group I (|I|=60) irrep projectors P4, P5 on 3x3 phason strain E = nabla h
    e_par = np.array([
        [1, TAU, 0], [-1, TAU, 0], [0, 1, TAU], [0, -1, TAU], [TAU, 0, 1], [TAU, 0, -1]
    ], dtype=float) / math.sqrt(1.0 + TAU ** 2)
    e_perp = np.array([
        [TAU, -1, 0], [-TAU, -1, 0], [0, TAU, -1], [0, -TAU, -1], [-1, 0, TAU], [-1, 0, -TAU]
    ], dtype=float) / math.sqrt(1.0 + TAU ** 2)
    verts_par = np.vstack([e_par, -e_par])
    verts_perp = np.vstack([e_perp, -e_perp])

    def rot_axis(axis, theta):
        u = np.array(axis, dtype=float)
        u /= np.linalg.norm(u)
        K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]])
        return np.eye(3) + math.sin(theta) * K + (1.0 - math.cos(theta)) * (K @ K)

    def get_Rperp(Rp):
        pe = np.zeros_like(e_perp)
        for k in range(6):
            idx = int(np.argmax(verts_par @ (Rp @ e_par[k])))
            pe[k] = verts_perp[idx]
        return 0.5 * (pe.T @ e_perp)

    Rp5 = rot_axis(e_par[0], 2.0 * math.pi / 5.0)
    Rp3 = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], dtype=float)
    U5 = np.kron(get_Rperp(Rp5), Rp5)
    U3 = np.kron(get_Rperp(Rp3), Rp3)
    G = [np.eye(9)]
    queue = [np.eye(9)]
    while queue:
        g = queue.pop()
        for gen in (U5, U3):
            h = g @ gen
            if not any(np.allclose(h, x, atol=1e-7) for x in G):
                G.append(h)
                queue.append(h)
    assert len(G) == 60

    E_cub = np.eye(3).reshape(9)
    P4 = (4.0 / 3.0) * sum(np.outer(g @ E_cub, g @ E_cub) for g in G) / len(G)
    P5 = np.eye(9) - P4
    assert np.allclose(P4 @ P4, P4, atol=1e-12)
    assert np.allclose(P5 @ P5, P5, atol=1e-12)
    assert abs(np.trace(P4) - 4.0) < 1e-12 and abs(np.trace(P5) - 5.0) < 1e-12
    assert abs(float(E_cub @ P4 @ E_cub) - 3.0) < 1e-12
    assert abs(float(E_cub @ P5 @ E_cub) - 0.0) < 1e-12

    # Check both uniform-strain stability (-3/5 < K2/K1 < 3/4) and 3-fold hydrodynamic limit (-3/4)
    def K_hydro(q, K1, K2):
        c4 = K1 + (5.0 / 3.0) * K2
        c5 = K1 - (4.0 / 3.0) * K2
        P = c4 * P4 + c5 * P5
        M = np.zeros((3, 3))
        for i in range(3):
            for k in range(3):
                ei = np.zeros((3, 3)); ei[i, :] = q
                ek = np.zeros((3, 3)); ek[k, :] = q
                M[i, k] = float(ei.reshape(9) @ P @ ek.reshape(9))
        return M

    q3 = np.array([1.0, 1.0, 1.0]) / math.sqrt(3.0)
    q5 = np.array([1.0, TAU, 0.0]) / math.sqrt(1.0 + TAU ** 2)
    assert abs(np.min(np.linalg.eigvalsh(K_hydro(q3, 1.0, -0.75)))) < 1e-12
    assert abs(np.min(np.linalg.eigvalsh(K_hydro(q5, 1.0, +0.75)))) < 1e-12

    # Softening factor 1 + (5/3)*(K2/K1) for i-ScZn (-0.53) and i-AlPdMn (-0.52)
    soft_ScZn = 1.0 + (5.0 / 3.0) * (-0.53)
    soft_AlPdMn = 1.0 + (5.0 / 3.0) * (-0.52)
    assert abs(soft_ScZn - 0.1166667) < 1e-6
    assert abs(soft_AlPdMn - 0.1333333) < 1e-6

    # Hydrodynamic cubic-approximant elastic penalty in i-AlPdMn at T = 1000 K (K1/kBT = 0.1 atom^-1)
    K1_1000 = 0.1 * KB_EV * 1000.0 * 1000.0  # meV/atom = 8.6173
    c4_AlPdMn = K1_1000 * soft_AlPdMn
    f_ph_11 = 1.5 * c4_AlPdMn * (TAU ** (-6))
    f_ph_21 = 1.5 * c4_AlPdMn * (TAU ** (-10))
    f_ph_32 = 1.5 * c4_AlPdMn * (TAU ** (-14))
    f_ph_53 = 1.5 * c4_AlPdMn * (TAU ** (-18))
    assert abs(f_ph_11 - 0.0960) < 1e-3
    assert abs(f_ph_21 - 0.0140) < 1e-3
    assert abs(f_ph_32 - 0.00204) < 1e-4

    print(f"Exact cubic strain E = M_n * I_3 lies 100% in Gamma_4 (|E_4|^2=3 M_n^2, |E_5|^2=0).")
    print(f"Gamma_4 stiffness factor 1 + (5/3)(K2/K1): i-ScZn = {soft_ScZn:.4f} (8.6x soft), i-AlPdMn = {soft_AlPdMn:.4f} (7.5x soft)")
    print(f"i-AlPdMn hydrodynamic penalty at 1000 K: 1/1={f_ph_11:.4f}, 2/1={f_ph_21:.4f}, 3/2={f_ph_32:.5f}, 5/3={f_ph_53:.5f} meV/at")

    # 3C. Fixed-composition i-AlCuFe (Al65.0Cu22.5Fe12.5) DFT scaling (Mihalkovic & Widom 2020, Table II)
    Ms = np.array([TAU ** (-5), TAU ** (-7), TAU ** (-9)])  # 2/1, 3/2, 5/3
    H_ACF = np.array([-284.6, -290.1, -293.0])
    dE_ACF = np.array([12.50, 7.10, 4.00])
    EOPP_ACF = np.array([5.3, 0.9, 0.0])

    ratio_H = (H_ACF[0] - H_ACF[2]) / (H_ACF[1] - H_ACF[2])
    ratio_dE = (dE_ACF[0] - dE_ACF[2]) / (dE_ACF[1] - dE_ACF[2])
    ratio_EOPP = (EOPP_ACF[0] - EOPP_ACF[2]) / (EOPP_ACF[1] - EOPP_ACF[2])
    alpha_H = math.log(ratio_H - 1.0) / (2.0 * math.log(TAU))
    alpha_dE = math.log(ratio_dE - 1.0) / (2.0 * math.log(TAU))
    alpha_EOPP = math.log(ratio_EOPP - 1.0) / (2.0 * math.log(TAU))

    # Endpoint extrapolations (2/1 & 5/3) and 3-point OLS extrapolations for dE_inf
    c2_ep = (dE_ACF[0] - dE_ACF[2]) / (Ms[0] ** 2 - Ms[2] ** 2)
    dE_inf_quad_ep = dE_ACF[2] - c2_ep * (Ms[2] ** 2)
    c1_ep = (dE_ACF[0] - dE_ACF[2]) / (Ms[0] - Ms[2])
    dE_inf_cusp_ep = dE_ACF[2] - c1_ep * Ms[2]

    X2 = np.vstack([np.ones(3), Ms ** 2]).T
    b2, *_ = np.linalg.lstsq(X2, dE_ACF, rcond=None)
    X1 = np.vstack([np.ones(3), Ms]).T
    b1, *_ = np.linalg.lstsq(X1, dE_ACF, rcond=None)

    assert abs(ratio_H - 2.89655) < 1e-4
    assert abs(alpha_H - 0.6650) < 1e-3
    assert abs(alpha_EOPP - 1.6489) < 1e-3
    assert abs(dE_inf_cusp_ep - 2.548) < 0.02
    assert abs(dE_inf_quad_ep - 3.815) < 0.02
    assert abs(b1[0] - 2.919) < 0.02
    assert abs(b2[0] - 4.823) < 0.02

    print(f"i-AlCuFe fixed-comp scaling ratio (2/1-5/3)/(3/2-5/3): DFT H={ratio_H:.3f} (alpha={alpha_H:.3f}), EOPP={ratio_EOPP:.3f} (alpha={alpha_EOPP:.3f})")
    print(f"  vs theory: locked cusp |M_n|^1 -> {TAU**2+1:.3f}; smooth elastic M_n^2 -> {TAU**4+1:.3f}")
    print(f"  Extrapolated dE_hull^inf(Al65Cu22.5Fe12.5):")
    print(f"    Locked cusp |M_n|^1:  endpoint = {dE_inf_cusp_ep:+.2f}, 3-pt OLS = {b1[0]:+.2f} meV/at")
    print(f"    Quadratic   M_n^2:    endpoint = {dE_inf_quad_ep:+.2f}, 3-pt OLS = {b2[0]:+.2f} meV/at")


# =============================================================================
# SECTION 4: Cross-Family Entropy-Channel Budget & Stabilization Thresholds
# =============================================================================
def verify_section4_cross_family():
    print("\n" + "=" * 78)
    print("SECTION 4: CROSS-FAMILY ENTROPY-CHANNEL BUDGET & STABILIZATION CRITERIA")
    print("=" * 78)

    # 4A. Electronic pseudogap destabilization Delta F_e(T) = -(pi^2/6) * Delta D(E_F) * (kB T)^2
    def dFe_meV(dD_states_per_eV: float, T: float) -> float:
        return -(math.pi ** 2 / 6.0) * dD_states_per_eV * ((KB_EV * T) ** 2) * 1000.0

    # Check Widom & Mihalkovic (2024, arXiv:2308.09192): i-AlCuFe D(E_F)=0.2 -> F_e(300K)=-0.22, F_e(1200K)=-3.52 meV/at
    Fe_300 = dFe_meV(0.2, 300.0)
    Fe_1200 = dFe_meV(0.2, 1200.0)
    assert abs(Fe_300 - (-0.220)) < 0.01
    assert abs(Fe_1200 - (-3.518)) < 0.02
    # Relative to competing phases with higher D(E_F) by +0.3 to +0.5 states/eV/atom:
    dFe_rel_1000_lo = dFe_meV(-0.3, 1000.0)
    dFe_rel_1000_hi = dFe_meV(-0.5, 1000.0)
    assert abs(dFe_rel_1000_lo - 3.665) < 0.02
    assert abs(dFe_rel_1000_hi - 6.108) < 0.02

    # 4B. Tsai tetrahedron orientational entropy (1/1 AC vs iQC)
    n_TC_11 = 2.0 / 168.0               # 1/84 = 0.011905 clusters/atom in 1/1 AC (Cd6Yb, Cd6Ca, Zn6Sc)
    n_TC_iQC = (1.0 / 8.6045) / 12.0    # 0.009685 clusters/atom in i-ScZn (103.3 atoms/Tsai cluster)
    S_tet_2_11 = n_TC_11 * math.log(2.0)
    S_tet_6_11 = n_TC_11 * math.log(6.0)
    dS_tet_2 = (n_TC_iQC - n_TC_11) * math.log(2.0)
    dS_tet_6 = (n_TC_iQC - n_TC_11) * math.log(6.0)
    assert abs(S_tet_2_11 - 0.008252) < 1e-5
    assert abs(S_tet_6_11 - 0.021331) < 1e-5
    assert abs(dS_tet_2 - (-0.001539)) < 1e-5
    assert abs(dS_tet_6 - (-0.003978)) < 1e-5

    # 4C. d-AlCoCu exact entropy decomposition (Huang, Widom, Mihalkovic 2024, arXiv:2404.14086)
    S_ph_bowtie = math.log(30.0 ** 2) / 83.0
    TS_ph_1000 = 1000.0 * KB_EV * 1000.0 * S_ph_bowtie
    # Harmonic vibrational stabilization of Q8 (dE=+3.0 meV/at) alone at T=700 K:
    dS_vib_Q8 = 3.0 / (700.0 * KB_EV * 1000.0)
    # Combined stabilization at T=590 K -> total effective dS = 3.0 / (590 * kB):
    dS_tot_Q8_590 = 3.0 / (590.0 * KB_EV * 1000.0)
    # Ideal mixing entropy at Al65Co17.5Cu17.5:
    S_ideal_AlCoCu = -(0.65 * math.log(0.65) + 0.175 * math.log(0.175) + 0.175 * math.log(0.175))
    assert abs(S_ph_bowtie - 0.08196) < 2e-4
    assert abs(TS_ph_1000 - 7.063) < 0.02
    assert abs(dS_vib_Q8 - 0.04973) < 5e-4
    assert abs(S_ideal_AlCoCu - 0.8902) < 1e-3

    # 4D. i-AlCuFe stabilization threshold (Mihalkovic & Widom 2020, arXiv:1908.03417)
    # dE_inf in [2.55, 3.82] meV/at (endpoint bracket) and 5/3 at +4.0 meV/at stabilized above T=600 K:
    dS_req_ACF_53 = 4.0 / (600.0 * KB_EV * 1000.0)
    dS_req_ACF_lo = 2.548 / (600.0 * KB_EV * 1000.0)
    assert abs(dS_req_ACF_53 - 0.07736) < 5e-4

    # 4E. i-TiZrNi experimental reversible W <-> i at 570 C = 843.15 K (Hennig et al. 2005, cond-mat/0205202)
    # If i is low-T phase (stable below 843 K), then H(i) < H(W) AND S(W) > S(i);
    # Non-interacting CCT gives dE(i - W) = +3 to +6 meV/at -> inter-tile CCT interaction must be <= -3 meV/at!
    # Minimum entropy excess of W over i if dH(W - i) ~ 1-3 meV/at at T_tr = 843 K:
    dS_W_minus_i_per_meV = 1.0 / (843.15 * KB_EV * 1000.0)  # 0.01376 kB/at per meV/at
    assert abs(dS_W_minus_i_per_meV - 0.01376) < 1e-4

    print(f"Electronic pseudogap F_e(D=0.2): 300 K -> {Fe_300:.3f} meV/at, 1200 K -> {Fe_1200:.3f} meV/at")
    print(f"  Pseudogap destabilization at 1000 K for dD = -0.3..-0.5: +{dFe_rel_1000_lo:.2f}..+{dFe_rel_1000_hi:.2f} meV/at")
    print(f"Tsai tetrahedron entropy: 1/1 AC (1/84) = {S_tet_2_11:.5f} (W=2) .. {S_tet_6_11:.5f} (W=6) kB/at")
    print(f"  Difference iQC - 1/1 AC above Tc (103.3 vs 84 at/cluster): {dS_tet_2:+.5f} .. {dS_tet_6:+.5f} kB/at")
    print(f"d-AlCoCu Q8: S_phason(bowtie) = {S_ph_bowtie:.5f} kB/at ({TS_ph_1000:.2f} meV/at at 1000 K),")
    print(f"  dS_vib(700 K) = {dS_vib_Q8:.5f} kB/at, dS_tot(590 K) = {dS_tot_Q8_590:.5f} kB/at, S_ideal = {S_ideal_AlCoCu:.4f} kB/at")
    print(f"i-AlCuFe (T_stab=600 K): dS_tot required = {dS_req_ACF_lo:.4f}..{dS_req_ACF_53:.4f} kB/at")
    print(f"i-TiZrNi (W <-> i at 843 K): dS(W-i) = {dS_W_minus_i_per_meV:.5f} kB/at per meV/at of H(W)-H(i)")


def main():
    eval_sczn_case, _, _ = verify_section1_sczn_ybcd()
    verify_section2_solvus(eval_sczn_case)
    verify_section3_phason_and_fibonacci()
    verify_section4_cross_family()
    print("\nALL ASSERTIONS PASSED (exit code 0).")


if __name__ == "__main__":
    main()
