#!/usr/bin/env python3
"""
Verification script for PC-003327 (PC-3327):
Generic zero-temperature antiferromagnetic or spin-density-wave correlations
in the pure cuprate pseudogap ground state.

Reproduces every numerical quantity, benchmark, theorem verification,
exclusion contour, and cross-family spectral-slope conversion reported in
SOLUTION.md using only published equations, hyperfine couplings, and
measured experimental data from directly opened papers.

Dependencies: Python 3 standard library + numpy + scipy (no network access).
"""

import sys
import numpy as np


# ==============================================================================
# 0. CODATA SI Constants & Nuclear Properties
# ==============================================================================
KB_EV = 8.617333262e-5         # Boltzmann constant [eV / K]
HBAR_EVS = 6.582119569e-16     # Reduced Planck constant [eV * s]
GAMMA_E = 1.76085963e11        # Electron gyromagnetic ratio [rad s^-1 T^-1]
GAMMA_RE_SQ = 0.2905           # (gamma_n * r_e)^2 [barn sr^-1] (Anderson 2025 Eq. S1; Radaelli 2026 Eq. 3)

# Nuclear gyromagnetic ratios [rad s^-1 T^-1]
GAMMA_63CU  = 2.0 * np.pi * 11.285e6   # 63Cu (I=3/2): 11.285 MHz/T (Kawasaki 2021 Sec. III.B)
GAMMA_65CU  = 2.0 * np.pi * 12.089e6   # 65Cu (I=3/2): 12.089 MHz/T (Kawasaki 2021 Sec. III.B)
GAMMA_139LA = 2.0 * np.pi * 6.0146e6   # 139La (I=7/2): 6.0146 MHz/T
GAMMA_17O   = 2.0 * np.pi * 5.772e6    # 17O (I=5/2): 5.772 MHz/T (Wu 2015 p. 19)
GAMMA_89Y   = 2.0 * np.pi * 2.086e6    # 89Y (I=1/2): 2.086 MHz/T

# Nuclear quadrupole moments [barn] (Kawasaki 2021 Sec. III.B)
Q_63CU = -0.211
Q_65CU = -0.195

RATIO_MAG_65_63 = (GAMMA_65CU / GAMMA_63CU) ** 2
RATIO_QUAD_65_63 = (Q_65CU / Q_63CU) ** 2
assert abs(RATIO_MAG_65_63 - 1.1476) < 1e-3, "65Cu/63Cu magnetic ratio mismatch"
assert abs(RATIO_QUAD_65_63 - 0.8541) < 1e-3, "65Cu/63Cu quadrupolar ratio mismatch"


# ==============================================================================
# 1. 2D Brillouin Zone Grid & Shastry-Mila-Rice-Zha-Barzykin-Pines Form Factors
#    Source: Zha, Barzykin, Pines, PRB 54, 7561 (1996) [cond-mat/9601016]
# ==============================================================================
N_GRID = 256
_q1d = np.linspace(0.0, 2.0 * np.pi, N_GRID, endpoint=False)
QX, QY = np.meshgrid(_q1d, _q1d, indexing="ij")


def form_factor_63Cu_c(A_ab, B):
    """63Cu form factor for H || c: F_c(q) = [A_ab + 2 B (cos qx + cos qy)]^2 [T^2 / mu_B^2]."""
    return (A_ab + 2.0 * B * (np.cos(QX) + np.cos(QY))) ** 2


def form_factor_63Cu_ab_eff(A_c, B):
    """63Cu c-axis component squared: F_ab^eff(q) = [A_c + 2 B (cos qx + cos qy)]^2 [T^2 / mu_B^2]."""
    return (A_c + 2.0 * B * (np.cos(QX) + np.cos(QY))) ** 2


def form_factor_17O_c(Cc_old=3.3, zeta_par=1.42, zeta_perp=0.91, r=0.25):
    """Planar 17O form factor for H || c from ZBP96 Eq. (7) [T^2 / mu_B^2], x/y-bond averaged."""
    def one_bond(q_along, q_trans):
        val = np.zeros_like(QX)
        for zeta in (zeta_par, zeta_perp):
            val += (
                2.0
                * (Cc_old / (1.0 + 2.0 * r)) ** 2
                * (np.cos(q_along / 2.0) ** 2)
                * (zeta * (1.0 + 2.0 * r) - 2.0 * r + 2.0 * r * np.cos(q_trans)) ** 2
            )
        return val
    return 0.5 * (one_bond(QX, QY) + one_bond(QY, QX))


def lorentzian_4peak_weight(delta_rlu, xi_a):
    """Normalized 4-peak periodic 2D Lorentzian weight W(q) proportional to lim_{w->0} chi''(q,w)/w."""
    d = 2.0 * np.pi * delta_rlu
    peaks = [
        (np.pi + d, np.pi),
        (np.pi - d, np.pi),
        (np.pi, np.pi + d),
        (np.pi, np.pi - d),
    ]
    W = np.zeros_like(QX)
    for Qx, Qy in peaks:
        d2 = 2.0 * (2.0 - np.cos(QX - Qx) - np.cos(QY - Qy))
        W += 1.0 / (1.0 + (xi_a ** 2) * d2) ** 2
    return W / np.mean(W)


def bpp_distributed_T1inv(T, h_T, E0, dE, ac, da, B_T, g_num, g_om):
    """Distributed BPP integral from Vinograd et al., PRB 106, 054522 (2022) [2207.04405] Eq. (4)."""
    w = g_om * B_T
    e_grid = np.linspace(max(0.0, E0 - 5.0 * dE), E0 + 5.0 * dE, 180)
    a_grid = np.linspace(ac - 5.0 * da, ac + 5.0 * da, 180)
    E, A = np.meshgrid(e_grid, a_grid, indexing="ij")
    W = np.exp(-0.5 * ((E - E0) / dE) ** 2) * np.exp(-0.5 * ((A - ac) / da) ** 2)
    W /= np.sum(W)
    y = A + E / T + np.log(w)
    rate = (h_T ** 2) * (g_num ** 2) * (1.0 / w) / np.cosh(np.clip(y, -50.0, 50.0))
    return float(np.sum(rate * W))


def main():
    # ==========================================================================
    # SECTION 1: Benchmark 1 -- Moriya/ZBP96 Prefactor vs ZBP96 Tables III & IV
    # ==========================================================================
    print("=== [1] BENCHMARK 1: ZBP96 Tables III & IV Prefactor Verification ===")
    zbp_cases = [
        ("La2CuO4 (comm)",     1.8, 3.61, 0.000,       138.0),
        ("LSCO x=0.10",        1.8, 4.60, 0.175 / 2.0,  95.2),
        ("LSCO x=0.14",        1.8, 5.00, 0.245 / 2.0,  93.5),
        ("LSCO x=0.15",        1.8, 5.10, 0.263 / 2.0,  94.2),
        ("YBCO6 (comm)",       3.1, 3.98, 0.000,       135.0),
        ("YBCO6.63 (d=0.1pi)", 3.1, 4.06, 0.100 / 2.0, 145.0),
        ("YBCO7 (d=0.1pi)",    3.1, 4.30, 0.100 / 2.0, 126.0),
    ]
    for name, Aab, B, d_rlu, pub in zbp_cases:
        A_eff = abs(Aab + 2.0 * B * (np.cos(np.pi) + np.cos(np.pi - 2.0 * np.pi * d_rlu)))
        coeff = 2.0 * np.pi / (KB_EV * HBAR_EVS * (GAMMA_63CU ** 2) * (A_eff ** 2))
        err = 100.0 * (coeff - pub) / pub
        print(f"  {name:20s}: A_eff={A_eff:5.2f} T/muB | calc={coeff:5.1f} vs pub={pub:5.1f} sK/eV^2 ({err:+.2f}%)")
        if d_rlu == 0.0 or "LSCO" in name:
            assert abs(err) < 0.8, f"ZBP96 sharp-peak mismatch on {name}"
        else:
            assert abs(err) < 7.0, f"ZBP96 YBCO broad-peak mismatch on {name}"

    # ==========================================================================
    # SECTION 2: Benchmark 2 -- Zero-Free-Parameter INS -> NMR (LSCO x=0.22, 26 K)
    # ==========================================================================
    print("\n=== [2] BENCHMARK 2: Zero-Free-Parameter INS -> NMR (LSCO x=0.22, 26 K) ===")
    chi_delta_22 = 71.0       # mu_B^2 eV^-1 f.u.^-1 (Zhu et al. 2023 [2201.11719])
    hbar_Gamma_22 = 4.6e-3    # eV
    xi_a_22 = 19.0 / 3.78     # 5.0265 (a = 3.78 A)
    d22 = 2.0 * np.pi * 0.134

    S0_q_22 = np.zeros_like(QX)
    for Qx, Qy in [(np.pi + d22, np.pi), (np.pi - d22, np.pi), (np.pi, np.pi + d22), (np.pi, np.pi - d22)]:
        d2 = 2.0 * (2.0 - np.cos(QX - Qx) - np.cos(QY - Qy))
        S0_q_22 += (chi_delta_22 / hbar_Gamma_22) / (1.0 + (xi_a_22 ** 2) * d2) ** 2

    S0_loc_22 = float(np.mean(S0_q_22))
    Fc_LSCO = form_factor_63Cu_c(1.8, 5.10)
    T1cT_63Cu_22 = 2.0 * KB_EV * HBAR_EVS * (GAMMA_63CU ** 2) * float(np.mean(Fc_LSCO * S0_q_22))
    T1cT_139La_22 = {
        A_La: 2.0 * KB_EV * HBAR_EVS * (GAMMA_139LA ** 2) * (A_La ** 2) * S0_loc_22
        for A_La in (0.13, 0.15, 0.17)
    }
    print(f"  Peak slope chi_delta/(hbar*Gamma) = {chi_delta_22/hbar_Gamma_22:.1f} muB^2 eV^-2 f.u.^-1")
    print(f"  BZ-avg local slope S0_loc         = {S0_loc_22:.1f} muB^2 eV^-2 f.u.^-1")
    print(f"  Predicted 63Cu 1/(T1c T)          = {T1cT_63Cu_22:.2f} s^-1 K^-1 (exp: 15-30 s^-1 K^-1)")
    for A_La, val in T1cT_139La_22.items():
        print(f"  Predicted 139La 1/(T1c T) [A_La={A_La:.2f}] = {val:.5f} s^-1 K^-1 (exp mag ~0.001-0.002 s^-1 K^-1 at 26 K)")
    assert 15.0 <= T1cT_63Cu_22 <= 30.0, "INS->63Cu cross-validation out of range"
    assert 0.0005 <= T1cT_139La_22[0.15] <= 0.0015, "INS->139La cross-validation out of range"

    # ==========================================================================
    # SECTION 3: 2D BZ Hyperfine Form Factors & Leverage Matrix vs (delta, xi/a)
    # ==========================================================================
    print("\n=== [3] PILLAR 1: Hyperfine Form-Factor Leverage Matrix vs (delta, xi/a) ===")
    Fc_YBCO    = form_factor_63Cu_c(3.1, 4.06)   # ZBP96 Table IV (YBCO6.63)
    Fc_YBCO_Wu = form_factor_63Cu_c(3.1, 3.80)   # Wu 2011 B=3.8 T/muB (strictly conservative lower Cu coupling)
    FO_YBCO    = form_factor_17O_c(3.3, 1.42, 0.91, 0.25)

    g_ratio_sq = (GAMMA_63CU / GAMMA_139LA) ** 2
    print(f"  (gamma_63Cu / gamma_139La)^2 = {g_ratio_sq:.4f}")
    print(f"  {'delta':>5} {'xi/a':>5} | {'<63Fc>Y663':>10} {'<63Fc>Wu':>9} {'<63Fc>LSCO':>10} {'<17Fc>Y':>8} | {'Rmin(cons)':>10} {'Rmax(cons)':>10} {'Rmax(nom)':>10}")
    for delta in (0.00, 0.04, 0.08, 0.12, 0.14, 0.16):
        for xi in (2.0, 5.0, 15.0):
            W = lorentzian_4peak_weight(delta, xi)
            fy = float(np.mean(Fc_YBCO * W))
            fw = float(np.mean(Fc_YBCO_Wu * W))
            fl = float(np.mean(Fc_LSCO * W))
            fo = float(np.mean(FO_YBCO * W))
            rmin_c = fw / (0.17 ** 2)
            rmax_c = g_ratio_sq * rmin_c
            rmax_n = g_ratio_sq * fy / (0.15 ** 2)
            print(f"  {delta:5.2f} {xi:5.1f} | {fy:10.1f} {fw:9.1f} {fl:10.1f} {fo:8.2f} | {rmin_c:10.0f} {rmax_c:10.0f} {rmax_n:10.0f}")

    # Key reference values used across all downstream bounds:
    W_ic5 = lorentzian_4peak_weight(0.14, 5.0)
    W_cm5 = lorentzian_4peak_weight(0.00, 5.0)
    Fc_cons = float(np.mean(Fc_YBCO_Wu * W_ic5))  # 81.6 T^2/muB^2 (A_eff = 9.03 T/muB)
    Fc_nom  = float(np.mean(Fc_YBCO * W_cm5))     # 156.9 T^2/muB^2 (A_eff = 12.53 T/muB)
    print(f"  Reference conservative <63Fc> (Wu B=3.8, delta=0.14, xi=5a) = {Fc_cons:.2f} T^2/muB^2 (A_eff={np.sqrt(Fc_cons):.2f} T/muB)")
    print(f"  Reference nominal      <63Fc> (ZBP B=4.06, delta=0.00, xi=5a)= {Fc_nom:.2f} T^2/muB^2 (A_eff={np.sqrt(Fc_nom):.2f} T/muB)")

    # ==========================================================================
    # SECTION 4: Numerical Proof of Distribution-Independent Two-Field Theorem
    # ==========================================================================
    print("\n=== [4] NUMERICAL VERIFICATION OF TWO-FIELD LEVERAGE THEOREM ===")
    # Test across 5 diverse correlation-time distributions P(tau_c) at B_La=34 T, B_Cu=43 T
    B_la_t, B_cu_t = 34.0, 43.0
    w_la_t = GAMMA_139LA * B_la_t
    w_cu_t = GAMMA_63CU * B_cu_t
    A_la_t = 0.17
    R_lo_th = min(g_ratio_sq, (B_la_t / B_cu_t) ** 2) * Fc_cons / (A_la_t ** 2)
    R_hi_th = max(g_ratio_sq, (B_la_t / B_cu_t) ** 2) * Fc_cons / (A_la_t ** 2)

    tau_grid = np.logspace(-15, -4, 4000)
    K_la = (GAMMA_139LA ** 2) * (A_la_t ** 2) * tau_grid / (1.0 + (w_la_t * tau_grid) ** 2)
    K_cu = (GAMMA_63CU ** 2) * Fc_cons * tau_grid / (1.0 + (w_cu_t * tau_grid) ** 2)

    dists = {
        "Fast delta (tau=1e-14 s)":           (np.abs(np.log10(tau_grid) + 14.0) < 0.02).astype(float),
        "Peak delta (tau=1/w_La)":            (np.abs(np.log10(tau_grid) - np.log10(1.0 / w_la_t)) < 0.02).astype(float),
        "Slow delta (tau=1e-6 s)":            (np.abs(np.log10(tau_grid) + 6.0) < 0.02).astype(float),
        "Log-uniform (10^-14 to 10^-6 s)":    ((tau_grid >= 1e-14) & (tau_grid <= 1e-6)).astype(float),
        "Vinograd glassy log-normal (4 K)":   np.exp(-0.5 * ((np.log(tau_grid) - (np.log(0.02e-12) + 66.5 / 4.0)) / 7.5) ** 2),
        "Bimodal fast+slow glass":            np.exp(-0.5 * ((np.log10(tau_grid) + 13.0) / 0.5) ** 2) + 0.5 * np.exp(-0.5 * ((np.log10(tau_grid) + 8.0) / 0.5) ** 2),
    }
    print(f"  Theorem bounds for (B_La={B_la_t} T, B_Cu={B_cu_t} T, cons): [{R_lo_th:.1f}, {R_hi_th:.1f}]")
    for dname, w_dist in dists.items():
        w_norm = w_dist / np.sum(w_dist)
        ratio_val = float(np.sum(K_cu * w_norm) / np.sum(K_la * w_norm))
        print(f"    {dname:36s}: R_Cu/La = {ratio_val:8.1f}")
        assert R_lo_th * (1.0 - 1e-6) <= ratio_val <= R_hi_th * (1.0 + 1e-6), f"Theorem violated for {dname}"

    # ==========================================================================
    # SECTION 5: Vinograd 2022 Unit-Convention Reconciliation
    # ==========================================================================
    print("\n=== [5] PILLAR 2A: Vinograd 2022 (2207.04405) Unit-Convention Audit ===")
    ac_vin = np.log(0.02e-12)
    g_la_Hz = 6.0146e6
    r34 = bpp_distributed_T1inv(7.5, 0.0355,  66.5, 0.40 * 66.5, ac_vin, 2.2, 34.0, g_la_Hz, GAMMA_139LA)
    r19 = bpp_distributed_T1inv(4.0, 0.0085,  33.5, 0.37 * 33.5, ac_vin, 3.8, 19.0, g_la_Hz, GAMMA_139LA)
    r37 = bpp_distributed_T1inv(1.7, 0.00085, 10.0, 4.2,         ac_vin, 9.0,  3.7, g_la_Hz, GAMMA_139LA)
    print(f"  Reproduction (gamma_Hz in gamma^2, w_L=2*pi*f):")
    print(f"    LSCO p=0.148, 34 T, 7.5 K: calc={r34:.2f} s^-1 vs Fig.1b ~9.5 s^-1")
    print(f"    LSCO p=0.148, 19 T, 4.0 K: calc={r19:.3f} s^-1 vs Fig.12a ~0.80 s^-1")
    print(f"    LSCO p=0.148, 3.7 T, 1.7 K: calc={r37:.4f} s^-1 vs Fig.12b 0.018 s^-1")
    assert abs(r34 - 9.5) / 9.5 < 0.05
    assert abs(r19 - 0.80) / 0.80 < 0.06
    assert abs(r37 - 0.018) / 0.018 < 0.08

    conv_vin_to_si = np.sqrt(2.0) / (2.0 * np.pi)
    print(f"  Exact Slichter SI conversion: h_SI = [sqrt(2)/(2*pi)] * h_Vin = {conv_vin_to_si:.4f} * h_Vin (1/{1/conv_vin_to_si:.3f})")
    for label, h_vin_mT in [
        ("LSCO p=0.122 (28 T)",  57.0),
        ("LSCO p=0.148 (34 T)",  35.5),
        ("LSCO p=0.155 (28 T)",   7.3),
        ("LSCO p=0.171 (44.7 T)", 5.2),
    ]:
        h_si = conv_vin_to_si * h_vin_mT
        m_nom = (h_si * 1e-3) / 0.15
        m_lo  = (h_si * 1e-3) / 0.17
        m_hi  = (h_si * 1e-3) / 0.13
        print(f"    {label:22s}: h_Vin={h_vin_mT:4.1f} mT -> h_SI={h_si:5.2f} mT -> m_ab={m_nom:.4f} [{m_lo:.4f}, {m_hi:.4f}] muB")

    # ==========================================================================
    # SECTION 6: Full Cross-Family Exclusion Ratio Table (Including Wide A_La=0.25 Stress Test)
    # ==========================================================================
    print("\n=== [6] PILLAR 2B: Full Distribution-Independent Exclusion Ratios ===")
    la_positives = [
        ("LSCO p=0.122 (28T, 17K)",  28.0, 52.0),
        ("LSCO p=0.148 (34T, 7K)",   34.0,  9.5),
        ("LSCO p=0.155 (28T, 2.6K)", 28.0,  0.62),
        ("LSCO p=0.171 (44.7T,1.5K)",44.7,  0.047),
        ("Eu-LSCO p=0.21 (29T, 6K)", 29.0, 10.0),
        ("Eu-LSCO p=0.24 (29T,1.8K)",29.0,  0.37),
    ]
    cu_nulls = [
        ("Bi2201 p=0.162 (43T, 2K, tot)",      43.0,  9.6),
        ("Bi2201 p=0.162 (43T, 2K, mag 50%)",  43.0,  4.8),
        ("Bi2201 p=0.184 (28.5T, 2K, CDW-0)",  28.5, 12.0),
        ("Bi2201 p=0.198 (28.5T, 2K, CDW-0)",  28.5, 19.0),
        ("Bi2201 p=0.198 (28.5T, 2K, mag50%)", 28.5,  9.5),
        ("YBCO p=0.108 (30T, 1.5K, tot)",      30.0,  9.0),
    ]
    for cu_name, B_cu, r_cu in cu_nulls:
        print(f"  Target: {cu_name:35s} (1/T1 = {r_cu:4.1f} s^-1)")
        for la_name, B_la, r_la in la_positives:
            b2 = (B_la / B_cu) ** 2
            ex_min_017 = min(g_ratio_sq, b2) * Fc_cons / (0.17 ** 2) * r_la / r_cu
            ex_min_025 = min(g_ratio_sq, b2) * Fc_cons / (0.25 ** 2) * r_la / r_cu
            ex_fast_c  = g_ratio_sq * Fc_cons / (0.17 ** 2) * r_la / r_cu
            ex_fast_n  = g_ratio_sq * Fc_nom  / (0.15 ** 2) * r_la / r_cu
            print(f"    vs {la_name:26s}: min(A=0.17)>={ex_min_017:7.1f}x | min(A=0.25)>={ex_min_025:6.1f}x | fast_cons={ex_fast_c:8.1f}x | fast_nom={ex_fast_n:9.1f}x")
            if "p=0.148" in la_name or "p=0.21" in la_name:
                assert ex_min_017 > 800.0
            if "p=0.171" in la_name:
                assert ex_min_017 > 10.0

    # ==========================================================================
    # SECTION 7: Closed (m_ab, tau_c) Exclusion Contours & Vector-Geometry Bounds
    # ==========================================================================
    print("\n=== [7] PILLAR 2C: Closed (m_ab, tau_c) Exclusion Bounds & Vector Geometry ===")
    # Explicit published detection thresholds dB_det [T] and staggered/uniform A_z [T/muB]:
    # - Bi2201 p=0.162 (30 T, 4.2 K, Mei 2012 Sec. II.D): FWHM=0.16 T, dB_det=0.016 T, A_hf=19.4 T/muB -> m_z <= 0.82 m_muB (< 1 m_muB)
    # - Bi2201 p=0.162 (43 T, 2 K, Zheng 2005 Fig. 2 & Mei 2012 Fig. 3): 1/T1=9.6 s^-1 (4.8 mag), FWHM=0.24 T -> dB_det=0.024 T
    # - YBCO p=0.108 (30 T, 1.5 K, Wu 2011 p. 2): 1/T1 <= 9.0 s^-1, |A_c-4B|=30.7 T/muB, m_z <= 2.0 m_muB -> dB_det=0.0614 T
    for label, B_T, T1inv_obs, dB_det, A_z in [
        ("Bi2201 p=0.162 (43 T, 2 K, tot)",   43.0,  9.6, 0.0240, 19.4),
        ("Bi2201 p=0.162 (43 T, 2 K, mag)",   43.0,  4.8, 0.0240, 19.4),
        ("Bi2201 p=0.162 (30 T, 4.2 K, tot)", 30.0, 20.2, 0.0160, 19.4),
        ("YBCO p=0.108 (30 T, 1.5 K, tot)",   30.0,  9.0, 0.0614, 30.7),
    ]:
        wL = GAMMA_63CU * B_T
        tau_pk = 1.0 / wL
        m_pk_c  = np.sqrt(2.0 * wL * T1inv_obs / (GAMMA_63CU ** 2 * Fc_cons))
        m_pk_n  = np.sqrt(2.0 * wL * T1inv_obs / (GAMMA_63CU ** 2 * Fc_nom))
        m_1ps_c = np.sqrt(T1inv_obs / (GAMMA_63CU ** 2 * Fc_cons) * (1.0 + (wL * 1e-12) ** 2) / 1e-12)
        m_10ns_c = np.sqrt(T1inv_obs / (GAMMA_63CU ** 2 * Fc_cons) * (1.0 + (wL * 1e-8) ** 2) / 1e-8)
        m_z_1st = dB_det / A_z
        h_2nd = np.sqrt(2.0 * B_T * dB_det)
        m_ab_2nd_c = h_2nd / np.sqrt(Fc_cons)
        m_ab_2nd_n = h_2nd / np.sqrt(Fc_nom)
        print(f"  {label}:")
        print(f"    tau_pk={tau_pk*1e9:.3f} ns | m_ab(tau_pk) <= {m_pk_c*1e3:.2f} m_muB (cons) / {m_pk_n*1e3:.2f} m_muB (nom)")
        print(f"    m_ab(1 ps) <= {m_1ps_c*1e3:.2f} m_muB | m_ab(10 ns) <= {m_10ns_c*1e3:.2f} m_muB (cons)")
        print(f"    Static 1st-order m_z <= {m_z_1st*1e3:.2f} m_muB | Static 2nd-order m_ab (m_z=0) <= {m_ab_2nd_c*1e3:.1f} m_muB (cons) / {m_ab_2nd_n*1e3:.1f} m_muB (nom)")

    # Curro Redfield Cu-wipeout threshold (Curro et al., PRL 85, 642 (2000) [cond-mat/9911268])
    t_r = 15e-6
    T2R_wipe = np.log(100.0) / (2.0 * t_r)
    T1_wipe = T2R_wipe / 3.5  # (beta + R) = 3 + 0.5 for XY in-plane spins
    wL_45 = GAMMA_63CU * 45.0
    m_wipe_45 = np.sqrt(2.0 * wL_45 * T1_wipe / (GAMMA_63CU ** 2 * Fc_cons))
    # Direct Bi2201 T2=4500 s^-1 at 45 T (Mei 2012 Fig. 2a) -> T1_Redfield <= 4500/3.5 = 1286 s^-1
    m_T2_45 = np.sqrt(2.0 * wL_45 * (4500.0 / 3.5) / (GAMMA_63CU ** 2 * Fc_cons))
    print(f"  Curro Redfield 99% wipeout (t_r=15 us, R=0.5): 1/T2R >= {T2R_wipe:.0f} s^-1 -> 1/T1 >= {T1_wipe:.0f} s^-1 -> m_ab(tau_pk, 45T) >= {m_wipe_45*1e3:.1f} m_muB (cons)")
    print(f"  Bi2201 measured 1/T2(45T, 4.2K)=4500 s^-1 -> m_ab(tau_pk, 45T) <= {m_T2_45*1e3:.1f} m_muB (cons)")

    # Hg1201-UD55 elastic neutron bound (Anderson et al. 2025 [2412.03524] p. 4)
    sigma_per_muB2 = 1000.0 * GAMMA_RE_SQ / 4.0  # 72.625 mbarn / mu_B^2
    tau_ns_res = HBAR_EVS / (0.6e-3)  # HWHM = 0.6 meV (FWHM = 1.2 meV) -> 1.10 ps
    m_Hg_comm_lo = np.sqrt(0.4 / (sigma_per_muB2 * 0.80 * 1.0))
    m_Hg_comm_hi = np.sqrt(0.4 / (sigma_per_muB2 * 0.60 * 0.5))
    m_Hg_ic_hi   = np.sqrt(0.4 * 2.0 / (sigma_per_muB2 * 0.60 * 0.5))
    print(f"  Hg1201-UD55 (p=0.064, sigma_el < 0.4 mbarn, tau_c > {tau_ns_res*1e12:.2f} ps):")
    print(f"    Commensurate m_AF <= {m_Hg_comm_lo*1e3:.1f}-{m_Hg_comm_hi*1e3:.1f} m_muB | IC 2-domain m_AF <= {m_Hg_ic_hi*1e3:.1f} m_muB")

    # ==========================================================================
    # SECTION 8: Harmonized Low-Energy Spectral Slope S0 Across All 5 Families
    # ==========================================================================
    print("\n=== [8] PILLAR 3: Harmonized Low-Energy AF Spectral Slope S0 [muB^2 eV^-2 f.u.^-1] ===")
    def calc_S0(invT1T, gamma_n, Fc_T2):
        return invT1T / (2.0 * KB_EV * HBAR_EVS * (gamma_n ** 2) * Fc_T2)

    rows = [
        ("LSCO p=0.122 (28T, 17K, CDW+)",       "139La", 2.700, GAMMA_139LA, 0.13**2, 0.17**2),
        ("LSCO p=0.148 (34T, 6K, CDW?)",        "139La", 1.250, GAMMA_139LA, 0.13**2, 0.17**2),
        ("LSCO p=0.155 (28T, 2.6K, CDW?)",      "139La", 0.240, GAMMA_139LA, 0.13**2, 0.17**2),
        ("LSCO p=0.171 (44.7T, 1.5K, CDW?)",    "139La", 0.031, GAMMA_139LA, 0.13**2, 0.17**2),
        ("Eu-LSCO p=0.21 (29T, 6K, CDW+)",      "139La", 1.670, GAMMA_139LA, 0.13**2, 0.17**2),
        ("LSCO p=0.210 (>p*, 45T, 1.5K)",       "139La", 0.005, GAMMA_139LA, 0.13**2, 0.17**2),
        ("LSCO p=0.250 (>p*, 26T, 1.34K exc)",  "139La", 0.008, GAMMA_139LA, 0.13**2, 0.17**2),
        ("YBCO p=0.108 (30T, 1.5K, tot)",       "63Cu",  4.500, GAMMA_63CU,  Fc_cons, Fc_nom),
        ("Bi2201 p=0.162 (43T, 2K, mag 50%)",   "63Cu",  2.400, GAMMA_63CU,  Fc_cons, Fc_nom),
        ("Bi2201 p=0.162 (43T, 2K, 100% tot)",  "63Cu",  4.800, GAMMA_63CU,  Fc_cons, Fc_nom),
        ("Bi2201 p=0.184 (28.5T, 2K, CDW-0)",   "63Cu",  6.000, GAMMA_63CU,  Fc_cons, Fc_nom),
        ("Bi2201 p=0.198 (28.5T, 2K, mag 50%)", "63Cu",  4.750, GAMMA_63CU,  Fc_cons, Fc_nom),
    ]
    print(f"  {'System & Conditions':38s} | {'Nuc':>5} | {'1/T1T':>6} | {'S0_lo':>10} {'S0_hi':>10}")
    S0_dict = {}
    for lbl, nuc, rate, gam, f_lo, f_hi in rows:
        s_lo = calc_S0(rate, gam, f_hi)
        s_hi = calc_S0(rate, gam, f_lo)
        S0_dict[lbl] = (s_lo, s_hi)
        print(f"  {lbl:38s} | {nuc:>5} | {rate:6.3f} | {s_lo:10.1f} {s_hi:10.1f}")
    print(f"  {'LSCO p=0.22 (B=0 INS, 26K, Zhu 2023)':38s} | {'INS':>5} | {'---':>6} | {S0_loc_22:10.1f} {S0_loc_22:10.1f}")

    # Verify orders-of-magnitude separation between La-214 freezing and Bi2201/YBCO:
    ratio_S0_148_vs_Bi162 = S0_dict["LSCO p=0.148 (34T, 6K, CDW?)"][0] / S0_dict["Bi2201 p=0.162 (43T, 2K, 100% tot)"][1]
    ratio_S0_171_vs_Bi184 = S0_dict["LSCO p=0.171 (44.7T, 1.5K, CDW?)"][0] / S0_dict["Bi2201 p=0.184 (28.5T, 2K, CDW-0)"][1]
    print(f"\n  Conservative S0 separation (La-214 lower bound / Cu upper bound):")
    print(f"    LSCO p=0.148 vs Bi2201 p=0.162 (total): >= {ratio_S0_148_vs_Bi162:.0f}x")
    print(f"    LSCO p=0.171 vs Bi2201 p=0.184 (CDW-0): >= {ratio_S0_171_vs_Bi184:.1f}x")
    assert ratio_S0_148_vs_Bi162 > 2000.0
    assert ratio_S0_171_vs_Bi184 > 50.0

    # Korringa check for Bi2201 p=0.162 (Mei 2012 K_s(0) = 0.15%)
    Korr_const = (HBAR_EVS / (4.0 * np.pi * KB_EV)) * ((GAMMA_E / GAMMA_63CU) ** 2)
    T1T_Korr_Bi = (0.0015 ** 2) / Korr_const
    K_alpha_mag = 2.4 / T1T_Korr_Bi
    K_alpha_tot = 4.8 / T1T_Korr_Bi
    print(f"\n  Korringa baseline for Bi2201 p=0.162 (K_s(0)=0.15%): (1/T1T)_Korr = {T1T_Korr_Bi:.2f} s^-1 K^-1")
    print(f"  Effective Korringa ratio K(alpha) = {K_alpha_mag:.2f} (mag 50%) / {K_alpha_tot:.2f} (100% tot)")

    print("\nALL CHECKS PASSED SUCCESSFULLY.")


if __name__ == "__main__":
    main()

