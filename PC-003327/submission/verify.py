#!/usr/bin/env python3
"""
Verification script for PC-003327 (PC-3327) [Revised for Issue #11911, Round 2]:
Generic zero-temperature antiferromagnetic or spin-density-wave correlations
in the pure cuprate pseudogap ground state.

Reproduces every numerical quantity, benchmark, distribution-independent
hyperfine leverage check, Cu wipeout diagnostic, matching-temperature
conditional exclusion bound, corrected Eq. (7a)-(7c) spectral-kernel
efficiency & distributed-tau / unsampled-gap minimax bounds, VFT / sub-Tmin
breakdown checks, static Zeeman linewidth audit, and harmonized spectral-slope
conversion reported in SOLUTION.md and CHANGES.md.

Dependencies: Python 3 standard library + numpy + scipy (no network access).
"""

import os

for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np
from scipy.special import roots_legendre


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
GAMMA_17O   = 2.0 * np.pi * 5.772e6    # 17O (I=5/2): 5.772 MHz/T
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

# 48-point Gauss-Legendre nodes/weights on [-1, 1] for fast, high-accuracy BPP integrals
GL_X, GL_W = roots_legendre(48)


def form_factor_63Cu_c(A_ab, B):
    """63Cu form factor for H || c: F_c(q) = [A_ab + 2 B (cos qx + cos qy)]^2 [T^2 / mu_B^2]."""
    return (A_ab + 2.0 * B * (np.cos(QX) + np.cos(QY))) ** 2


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


def bpp_distributed_SI(T, h_si_T, E0, dE, ac, da, B_T, gamma_rad):
    """Slichter SI distributed BPP integral: 1/T1 = (gamma^2 * h_SI^2 / (2 w)) * <sech(a + E/T + ln w)>."""
    w = gamma_rad * B_T
    e_grid = np.linspace(max(0.0, E0 - 5.0 * dE), E0 + 5.0 * dE, 180)
    a_grid = np.linspace(ac - 5.0 * da, ac + 5.0 * da, 180)
    E, A = np.meshgrid(e_grid, a_grid, indexing="ij")
    W = np.exp(-0.5 * ((E - E0) / dE) ** 2) * np.exp(-0.5 * ((A - ac) / da) ** 2)
    W /= np.sum(W)
    y = A + E / T + np.log(w)
    rate = (gamma_rad ** 2) * (h_si_T ** 2) / (2.0 * w) / np.cosh(np.clip(y, -50.0, 50.0))
    return float(np.sum(rate * W))


def spectral_efficiency_vinograd(T_meas, E0_arr, rel_dE, da, tau_inf=0.02e-12, B_T=28.5, gamma_rad=GAMMA_63CU):
    """
    Dimensionless BPP spectral-kernel efficiency I_P(w_L; T_j) in (0, 1]:
      I_P(w_L; T_j) = < sech(a + E/T_j + ln w_L) >_{E>0, a}
    under the Vinograd (2022) / Missiaen (2025) truncated-Gaussian E0 > 0 and
    Gaussian a = ln(tau_inf) model. Returns array of shape (len(T_meas), len(E0_arr)).
    """
    wL = gamma_rad * B_T
    ac = np.log(tau_inf)
    T = np.asarray(T_meas, dtype=float)[:, None]
    E0 = np.asarray(E0_arr, dtype=float)[None, :]
    lnw_ac = ac + np.log(wL)
    if rel_dE == 0.0 and da == 0.0:
        y = lnw_ac + E0 / T
        return 1.0 / np.cosh(np.clip(y, -700.0, 700.0))
    if rel_dE > 0.0:
        xe_lo = max(0.0, 1.0 - 6.0 * rel_dE)
        xe_hi = 1.0 + 6.0 * rel_dE
        xe = 0.5 * (xe_hi - xe_lo) * GL_X + 0.5 * (xe_hi + xe_lo)
        we = GL_W * np.exp(-0.5 * ((xe - 1.0) / rel_dE) ** 2)
        we /= np.sum(we)
    else:
        xe = np.array([1.0])
        we = np.array([1.0])
    if da > 0.0:
        za = 6.0 * GL_X * da
        wa = GL_W * np.exp(-0.5 * (za / da) ** 2)
        wa /= np.sum(wa)
    else:
        za = np.array([0.0])
        wa = np.array([1.0])
    ratio = E0 / T
    out = np.zeros_like(ratio)
    for k in range(len(xe)):
        y = (lnw_ac + ratio * xe[k])[:, :, None] + za[None, None, :]
        out += we[k] * np.sum(wa[None, None, :] / np.cosh(np.clip(y, -700.0, 700.0)), axis=-1)
    return out


def lognormal_peak_efficiency(sigma):
    """Exact I_peak(sigma) = int N(u; 0, sigma^2) sech(u) du for centered log-normal P(ln tau_c)."""
    if sigma == 0.0:
        return 1.0
    # Split integration over [-10*sigma, 10*sigma] using fine grid (converged to < 1e-12)
    u = np.linspace(-min(10.0 * sigma, 200.0), min(10.0 * sigma, 200.0), 40001)
    du = u[1] - u[0]
    pdf = np.exp(-0.5 * (u / sigma) ** 2) / (np.sqrt(2.0 * np.pi) * sigma)
    return float(np.sum(pdf / np.cosh(np.clip(u, -700.0, 700.0))) * du)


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
        print(f"  Predicted 139La 1/(T1c T) [A_La={A_La:.2f}] = {val:.5f} s^-1 K^-1")
    assert 15.0 <= T1cT_63Cu_22 <= 30.0
    assert 0.0005 <= T1cT_139La_22[0.15] <= 0.0015

    # ==========================================================================
    # SECTION 3: 2D BZ Hyperfine Form Factors & Leverage Matrix vs (delta, xi/a)
    # ==========================================================================
    print("\n=== [3] HYPERFINE FORM-FACTOR LEVERAGE MATRIX vs (delta, xi/a) ===")
    Fc_YBCO    = form_factor_63Cu_c(3.1, 4.06)   # ZBP96 Table IV (YBCO6.63)
    Fc_YBCO_Wu = form_factor_63Cu_c(3.1, 3.80)   # Wu 2011 B=3.8 T/muB (conservative lower Cu coupling)
    FO_YBCO    = form_factor_17O_c(3.3, 1.42, 0.91, 0.25)

    g_ratio_sq = (GAMMA_63CU / GAMMA_139LA) ** 2
    print(f"  (gamma_63Cu / gamma_139La)^2 = {g_ratio_sq:.4f}")
    print(f"  {'delta':>5} {'xi/a':>5} | {'<63Fc>Y663':>10} {'<63Fc>Wu':>9} {'<63Fc>LSCO':>10} {'<17Fc>Y':>8} | {'Rmin(cons)':>10} {'Rmax(cons)':>10} {'Rmax(nom)':>10}")
    for delta, xi in [(0.00, 2.0), (0.00, 5.0), (0.00, 15.0), (0.08, 5.0), (0.12, 5.0), (0.14, 5.0), (0.16, 5.0)]:
        W = lorentzian_4peak_weight(delta, xi)
        fy = float(np.mean(Fc_YBCO * W))
        fw = float(np.mean(Fc_YBCO_Wu * W))
        fl = float(np.mean(Fc_LSCO * W))
        fo = float(np.mean(FO_YBCO * W))
        rmin_c = fw / (0.17 ** 2)
        rmax_c = g_ratio_sq * rmin_c
        rmax_n = g_ratio_sq * fy / (0.15 ** 2)
        print(f"  {delta:5.2f} {xi:5.1f} | {fy:10.1f} {fw:9.1f} {fl:10.1f} {fo:8.2f} | {rmin_c:10.0f} {rmax_c:10.0f} {rmax_n:10.0f}")

    W_ic5 = lorentzian_4peak_weight(0.14, 5.0)
    W_cm5 = lorentzian_4peak_weight(0.00, 5.0)
    Fc_cons = float(np.mean(Fc_YBCO_Wu * W_ic5))  # 81.56 T^2/muB^2 (A_eff = 9.03 T/muB)
    Fc_nom  = float(np.mean(Fc_YBCO * W_cm5))     # 156.94 T^2/muB^2 (A_eff = 12.53 T/muB)
    print(f"  Reference conservative <63Fc> (Wu B=3.8, delta=0.14, xi=5a)  = {Fc_cons:.2f} T^2/muB^2 (A_eff={np.sqrt(Fc_cons):.2f} T/muB)")
    print(f"  Reference nominal      <63Fc> (ZBP B=4.06, delta=0.00, xi=5a)= {Fc_nom:.2f} T^2/muB^2 (A_eff={np.sqrt(Fc_nom):.2f} T/muB)")

    # ==========================================================================
    # SECTION 4: Numerical Verification of Two-Field Leverage Inequality (Eq. 6)
    # ==========================================================================
    print("\n=== [4] NUMERICAL VERIFICATION OF TWO-FIELD LEVERAGE INEQUALITY (Eq. 6) ===")
    B_la_t, B_cu_t = 34.0, 28.5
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
    print(f"  Inequality bounds for (B_La={B_la_t} T, B_Cu={B_cu_t} T, cons): [{R_lo_th:.1f}, {R_hi_th:.1f}]")
    for dname, w_dist in dists.items():
        w_norm = w_dist / np.sum(w_dist)
        ratio_val = float(np.sum(K_cu * w_norm) / np.sum(K_la * w_norm))
        print(f"    {dname:36s}: R_Cu/La = {ratio_val:8.1f}")
        assert R_lo_th * (1.0 - 1e-6) <= ratio_val <= R_hi_th * (1.0 + 1e-6)

    # ==========================================================================
    # SECTION 5: Vinograd 2022 Unit Audit & Eu-LSCO 2025 Moment Calibration
    # ==========================================================================
    print("\n=== [5] VINOGRAD 2022 (LSCO) UNIT AUDIT & MISSIAEN 2025 (Eu-LSCO) MOMENTS ===")
    ac_vin = np.log(0.02e-12)
    g_la_Hz = 6.0146e6
    r34 = bpp_distributed_T1inv(7.5, 0.0355,  66.5, 0.40 * 66.5, ac_vin, 2.2, 34.0, g_la_Hz, GAMMA_139LA)
    r19 = bpp_distributed_T1inv(4.0, 0.0085,  33.5, 0.37 * 33.5, ac_vin, 3.8, 19.0, g_la_Hz, GAMMA_139LA)
    r37 = bpp_distributed_T1inv(1.7, 0.00085, 10.0, 4.2,         ac_vin, 9.0,  3.7, g_la_Hz, GAMMA_139LA)
    print("  Vinograd 2022 reproduction (gamma_Hz in gamma^2, w_L=2*pi*f):")
    print(f"    LSCO p=0.148, 34 T, 7.5 K: calc={r34:.2f} s^-1 vs Fig.1b ~9.5 s^-1")
    print(f"    LSCO p=0.148, 19 T, 4.0 K: calc={r19:.3f} s^-1 vs Fig.12a ~0.80 s^-1")
    print(f"    LSCO p=0.148, 3.7 T, 1.7 K: calc={r37:.4f} s^-1 vs Fig.12b 0.018 s^-1")
    assert abs(r34 - 9.5) / 9.5 < 0.05
    assert abs(r19 - 0.80) / 0.80 < 0.06
    assert abs(r37 - 0.018) / 0.018 < 0.08

    conv_vin_to_si = np.sqrt(2.0) / (2.0 * np.pi)
    print(f"  Slichter SI conversion: h_SI = [sqrt(2)/(2*pi)] * h_Vin = {conv_vin_to_si:.4f} * h_Vin (1/{1/conv_vin_to_si:.3f})")
    for label, h_vin_mT in [
        ("LSCO p=0.122 (28 T)",   57.0),
        ("LSCO p=0.148 (34 T)",   35.5),
        ("LSCO p=0.155 (28 T)",    7.3),
        ("LSCO p=0.171 (44.7 T)",  5.2),
    ]:
        h_si = conv_vin_to_si * h_vin_mT
        m_nom = (h_si * 1e-3) / 0.15
        m_lo  = (h_si * 1e-3) / 0.17
        m_hi  = (h_si * 1e-3) / 0.13
        print(f"    {label:22s}: h_Vin={h_vin_mT:4.1f} mT -> h_SI={h_si:5.2f} mT -> m_ab={m_nom*1e3:5.1f} [{m_lo*1e3:4.1f}, {m_hi*1e3:4.1f}] m_muB")

    # Eu-LSCO p=0.21 (Missiaen et al. 2025 [2411.01907] Figs. 5, 9: 29 T, 6 K, 1/T1=10.0 s^-1, E0=69 K, dE/E0=0.30)
    r_unit_eu21 = bpp_distributed_SI(6.0, 1.0, 69.0, 0.30 * 69.0, ac_vin, 2.2, 29.0, GAMMA_139LA)
    h_si_eu21 = np.sqrt(10.0 / r_unit_eu21)
    m_eu21_nom = h_si_eu21 / 0.15
    m_eu21_lo, m_eu21_hi = h_si_eu21 / 0.17, h_si_eu21 / 0.13
    # Unconditional single-tau lower bounds Eq. (7b) for Eu-LSCO p=0.21 and p=0.24
    h_min_eu21 = np.sqrt(2.0 * (GAMMA_139LA * 29.0) * 10.0) / GAMMA_139LA
    h_min_eu24 = np.sqrt(2.0 * (GAMMA_139LA * 29.0) * 0.37) / GAMMA_139LA
    I_eu21_6K = float(spectral_efficiency_vinograd([6.0], [69.0], 0.30, 2.2, 0.02e-12, 29.0, GAMMA_139LA)[0, 0])
    ratio_eu21 = h_si_eu21 / h_min_eu21
    print("  Eu-LSCO p=0.21 (29 T, 6 K, 10.0 s^-1, E0=69 K, dE/E0=0.30, da=2.2):")
    print(f"    Distributed BPP: h_SI={h_si_eu21*1e3:.2f} mT -> m_ab={m_eu21_nom*1e3:.1f} [{m_eu21_lo*1e3:.1f}, {m_eu21_hi*1e3:.1f}] m_muB")
    print(f"    Single-tau floor [Eq. (7b)]: h_SI>={h_min_eu21*1e3:.2f} mT -> m_ab>={h_min_eu21/0.15*1e3:.1f} [{h_min_eu21/0.17*1e3:.1f}, {h_min_eu21/0.13*1e3:.1f}] m_muB")
    print(f"    Exact reconciliation check: m_dist/m_floor = {ratio_eu21:.3f} vs 1/sqrt(I_P) = {1.0/np.sqrt(I_eu21_6K):.3f} (I_P={I_eu21_6K:.4f})")
    print("  Eu-LSCO p=0.24 (29 T, 1.7 K, 0.37 s^-1 raw, p~p*):")
    print(f"    Single-tau floor [Eq. (7b)]: h_SI>={h_min_eu24*1e3:.2f} mT -> m_ab>={h_min_eu24/0.15*1e3:.1f} [{h_min_eu24/0.17*1e3:.1f}, {h_min_eu24/0.13*1e3:.1f}] m_muB")
    assert m_eu21_nom * 1e3 > 40.0
    assert h_min_eu21 / 0.15 * 1e3 > 25.0
    assert abs(ratio_eu21 - 1.0 / np.sqrt(I_eu21_6K)) < 0.01

    # ==========================================================================
    # SECTION 6: Direct 63Cu Redfield Wipeout Diagnostic (Request 1, Round 1)
    # ==========================================================================
    print("\n=== [6] 63Cu REDFIELD WIPEOUT DIAGNOSTIC (t_r=15 us, R=0.5) ===")
    t_r = 15e-6
    for pct, surv in [(99, 0.01), (90, 0.10), (50, 0.50)]:
        T2R_w = -np.log(surv) / (2.0 * t_r)
        T1_w = T2R_w / 3.5
        vals = []
        for B in (28.5, 30.0, 43.0, 45.0):
            w = GAMMA_63CU * B
            mc = np.sqrt(2.0 * w * T1_w / (GAMMA_63CU ** 2 * Fc_cons)) * 1e3
            mn = np.sqrt(2.0 * w * T1_w / (GAMMA_63CU ** 2 * Fc_nom)) * 1e3
            vals.append(f"{B:.1f}T: {mc:.1f}/{mn:.1f}")
        print(f"  {pct:2d}% decay (1/T2R>={T2R_w:7.0f}, 1/T1>={T1_w:6.0f} s^-1) min local m_wipe^(1) [cons/nom m_muB]: " + " | ".join(vals))

    # Distributed bulk wipeout threshold at 28.5 T for typical glassy sigma=4.1 (I_peak=0.2865)
    I_sig41 = lognormal_peak_efficiency(4.1)
    T1_w99 = -np.log(0.01) / (2.0 * t_r * 3.5)
    m_w99_28_c = np.sqrt(2.0 * (GAMMA_63CU * 28.5) * T1_w99 / (GAMMA_63CU ** 2 * Fc_cons)) * 1e3
    m_w99_28_n = np.sqrt(2.0 * (GAMMA_63CU * 28.5) * T1_w99 / (GAMMA_63CU ** 2 * Fc_nom)) * 1e3
    print(f"  Distributed bulk 99% wipeout threshold at 28.5 T (sigma=4.1, 1/sqrt(I_peak)={1/np.sqrt(I_sig41):.2f}x): "
          f"{m_w99_28_c/np.sqrt(I_sig41):.1f} (cons) / {m_w99_28_n/np.sqrt(I_sig41):.1f} (nom) m_muB")

    print("\n  Model-independent Eq. (6) -> Redfield echo survival test at B_Cu = 28.5 T (2*t_r = 30 us):")
    B_cu_ref = 28.5
    wipe_refs = [
        ("LSCO p=0.122 (28T, 17K, subtr)",    28.0, 46.0,   85.5, "REGIME I (WIPEOUT)"),
        ("LSCO p=0.148 (34T, 7K, subtr)",     34.0,  9.5,   53.3, "REGIME I (WIPEOUT)"),
        ("Eu-LSCO p=0.21 (29T, 6K, raw)",     29.0, 10.0,   49.1, "REGIME I (WIPEOUT)"),
        ("LSCO p=0.155 (28T, 2.6K peak)",     28.0,  0.62,  11.0, "REGIME II (marginal/partial)"),
        ("LSCO p=0.155 (28T, 4.2K shoulder)", 28.0,  0.17,  11.0, "REGIME II (SUB-WIPEOUT)"),
        ("Eu-LSCO p=0.24 (29T, 1.8K raw)",    29.0,  0.35,   5.0, "REGIME II (SUB-WIPEOUT, floor)"),
        ("LSCO p=0.171 (44.7T, 1.5K subtr)",  44.7,  0.047,  7.8, "REGIME II (SUB-WIPEOUT)"),
        ("LSCO p=0.171 (44.7T, 2.0K subtr)",  44.7,  0.040,  7.8, "REGIME II (SUB-WIPEOUT)"),
        ("LSCO p=0.171 (44.7T, 4.5K subtr)",  44.7,  0.036,  7.8, "REGIME II (SUB-WIPEOUT)"),
    ]
    for lbl, B_la, r_la, m_mub, reg in wipe_refs:
        b2 = (B_la / B_cu_ref) ** 2
        R_min_c = min(g_ratio_sq, b2) * Fc_cons / (0.17 ** 2)
        R_max_c = max(g_ratio_sq, b2) * Fc_cons / (0.17 ** 2)
        R_max_n = max(g_ratio_sq, b2) * Fc_nom  / (0.15 ** 2)
        t1_lo_c = R_min_c * r_la
        t1_hi_c = R_max_c * r_la
        t1_hi_n = R_max_n * r_la
        surv_hi_c = np.exp(-7.0 * t_r * t1_lo_c)
        surv_lo_c = np.exp(-7.0 * t_r * t1_hi_c)
        surv_lo_n = np.exp(-7.0 * t_r * t1_hi_n)
        print(f"    {lbl:34s} | T1_pred=[{t1_lo_c:8.0f},{t1_hi_c:8.0f}] (nom<={t1_hi_n:8.0f}) s^-1 | surv=[{surv_lo_c:.3f},{surv_hi_c:.3f}] (nom>={surv_lo_n:.3f}) | {reg}")
        if "REGIME I (" in reg:
            assert surv_hi_c < 0.06, f"Expected strong wipeout for {lbl}"
        if "p=0.171" in lbl:
            assert surv_lo_n > 0.85, f"Expected no wipeout for {lbl}"

    # ==========================================================================
    # SECTION 7: Matching-Temperature Conditional Exclusion Tables
    # ==========================================================================
    def print_excl_row(target_lbl, B_cu, r_cu, ref_lbl, B_la, r_la, T_match):
        b2 = (B_la / B_cu) ** 2
        ex_017 = min(g_ratio_sq, b2) * Fc_cons / (0.17 ** 2) * r_la / r_cu
        ex_025 = min(g_ratio_sq, b2) * Fc_cons / (0.25 ** 2) * r_la / r_cu
        ex_fc  = g_ratio_sq * Fc_cons / (0.17 ** 2) * r_la / r_cu
        ex_fn  = g_ratio_sq * Fc_nom  / (0.15 ** 2) * r_la / r_cu
        print(f"  T={T_match:7s} | {target_lbl:34s} ({r_cu:5.1f} s^-1) vs {ref_lbl:28s} ({r_la:5.3f} s^-1) | >= {ex_017:6.1f}x (0.17) | >= {ex_025:5.1f}x (0.25) | fast={ex_fc:7.1f}x/{ex_fn:7.1f}x")
        return ex_017, ex_025, ex_fc, ex_fn

    print("\n=== [7A] STRICTLY CDW-FREE TARGETS (La-Bi2201 p=0.184, 0.198 at 28.5 T) -- SUB-WIPEOUT REFS AT MATCHING T ===")
    print("  (NOTE: Strong-moment Regime I refs LSCO p=0.122, p=0.148 & Eu-LSCO p=0.21 WITHDRAWN unconditionally; no I*T wipeout data!)")
    # Vector-exact Zheng 2005 (cond-mat/0502117) Fig. 1 & Fig. 2 datasets: (T [K], 1/T1T [s^-1 K^-1])
    bi184_T = np.array([1.8, 2.4, 3.4, 4.2, 12.1, 20.1])
    bi184_r = bi184_T * np.array([5.17, 5.32, 5.27, 5.53, 6.49, 7.68])
    bi198_T = np.array([4.86, 10.11, 15.11, 20.10])
    bi198_r = bi198_T * np.array([9.22, 9.98, 10.63, 11.60])
    bi162_28_T = np.array([1.6, 8.1, 12.1, 15.1, 20.1])
    bi162_28_r = bi162_28_T * np.array([4.24, 4.75, 4.89, 5.02, 5.37])
    bi162_43_T = np.array([3.1, 15.1])
    bi162_43_r = bi162_43_T * np.array([4.50, 5.42])

    # Vector-exact Wu 2011 (1109.2011) Fig. S15 datasets: (T [K], 1/T1T [s^-1 K^-1])
    y108_T = np.array([1.39, 2.22, 4.18, 6.75, 9.02, 9.95, 13.56, 16.65, 19.95])
    y108_r = y108_T * np.array([5.73, 5.11, 5.18, 5.69, 4.71, 4.34, 4.39, 4.22, 4.28])
    y12_T  = np.array([1.29, 1.91, 2.63, 4.18, 9.12, 16.44, 24.18])
    y12_r  = y12_T * np.array([2.46, 2.30, 2.69, 3.16, 2.82, 2.35, 2.36])

    r_bi184_20 = float(np.interp(2.0, bi184_T, bi184_r))
    r_bi184_26 = float(np.interp(2.6, bi184_T, bi184_r))
    r_y108_26  = float(np.interp(2.6, y108_T, y108_r))
    r_y108_60  = float(np.interp(6.0, y108_T, y108_r))
    r_y12_60   = float(np.interp(6.0, y12_T, y12_r))
    r_y12_70   = float(np.interp(7.0, y12_T, y12_r))

    ex1  = print_excl_row("Bi2201 p=0.184 (28.5T, tot, interp)", 28.5, r_bi184_20,       "LSCO p=0.171 (44.7T, subtr)",  44.7, 0.040, "2.0 K")
    ex2  = print_excl_row("Bi2201 p=0.184 (28.5T, tot, direct)", 28.5, float(bi184_r[1]),"LSCO p=0.171 (44.7T, subtr)",  44.7, 0.040, "2.0-2.4")
    ex3  = print_excl_row("Bi2201 p=0.184 (28.5T, tot, interp)", 28.5, r_bi184_26,       "LSCO p=0.155 (28T, peak)",     28.0, 0.620, "2.6 K")
    ex4  = print_excl_row("Bi2201 p=0.184 (28.5T, tot, direct)", 28.5, float(bi184_r[3]),"LSCO p=0.155 (28T, shoulder)", 28.0, 0.170, "4.2 K")
    ex5  = print_excl_row("Bi2201 p=0.184 (28.5T, tot, direct)", 28.5, float(bi184_r[0]),"Eu-LSCO p=0.24 (29T, raw)",    29.0, 0.350, "1.8 K")
    ex6  = print_excl_row("Bi2201 p=0.184 (28.5T, tot, direct)", 28.5, float(bi184_r[0]),"Eu-LSCO p=0.24 (29T, bg-sub)", 29.0, 0.190, "1.8 K")
    ex7  = print_excl_row("Bi2201 p=0.198 (28.5T, tot, direct)", 28.5, float(bi198_r[0]),"LSCO p=0.171 (44.7T, subtr)",  44.7, 0.036, "4.5-4.9")
    ex8  = print_excl_row("Bi2201 p=0.198 (28.5T, 50% mag est)", 28.5, 0.5*float(bi198_r[0]), "LSCO p=0.171 (44.7T, subtr)", 44.7, 0.036, "4.5-4.9")
    ex9  = print_excl_row("Bi2201 p=0.198 (28.5T, tot, direct)", 28.5, float(bi198_r[0]),"LSCO p=0.155 (28T, shoulder)", 28.0, 0.130, "4.9 K")
    ex10 = print_excl_row("Bi2201 p=0.198 (28.5T, 50% mag est)", 28.5, 0.5*float(bi198_r[0]), "LSCO p=0.155 (28T, shoulder)", 28.0, 0.130, "4.9 K")
    assert ex1[0] > 20.0 and ex4[0] > 18.0 and ex7[0] > 5.0

    print("\n=== [7B] COMPARISON SAMPLES WITH CDW ORDER (EXPLICITLY SEPARATED FROM CDW-FREE CLAIM) ===")
    print("  --- YBCO p=0.108 (28.5 T, static 3D CDW; DIRECT NO-WIPEOUT VERIFIED in Wu 2011 [1109.2011] Fig. 3g!) ---")
    ey1 = print_excl_row("YBCO p=0.108 (28.5T, CDW+, NoWipe)", 28.5, float(y108_r[7]), "LSCO p=0.122 (28T, subtr)",   28.0, 46.0,   "16.7-17")
    ey2 = print_excl_row("YBCO p=0.108 (28.5T, CDW+, NoWipe)", 28.5, float(y108_r[3]), "LSCO p=0.148 (34T, subtr)",   34.0,  9.5,   "6.8-7.0")
    ey3 = print_excl_row("YBCO p=0.108 (28.5T, CDW+, NoWipe)", 28.5, r_y108_60,        "Eu-LSCO p=0.21 (29T, raw)",   29.0, 10.0,   "6.0 K")
    ey4 = print_excl_row("YBCO p=0.108 (28.5T, CDW+, NoWipe)", 28.5, r_y108_26,        "LSCO p=0.155 (28T, peak)",    28.0,  0.620, "2.6 K")
    ey5 = print_excl_row("YBCO p=0.108 (28.5T, CDW+, NoWipe)", 28.5, float(y108_r[0]), "LSCO p=0.171 (44.7T, subtr)", 44.7,  0.047, "1.4-1.5")
    assert ey1[0] > 1500.0 and ey2[0] > 900.0 and ey3[0] > 800.0 and ey5[0] > 35.0

    print("  --- YBCO p=0.12 (33.5 T, static 3D CDW; DIRECT NO-WIPEOUT in Wu 2011 Fig. 3g; note SC downturn <4 K) ---")
    print_excl_row("YBCO p=0.12 (33.5T, CDW+, NoWipe)",  33.5, float(y12_r[5]), "LSCO p=0.122 (28T, subtr)",   28.0, 46.0,   "16.4-17")
    print_excl_row("YBCO p=0.12 (33.5T, CDW+, NoWipe)",  33.5, r_y12_70,        "LSCO p=0.148 (34T, subtr)",   34.0,  9.5,   "7.0 K")
    print_excl_row("YBCO p=0.12 (33.5T, CDW+, NoWipe)",  33.5, r_y12_60,        "Eu-LSCO p=0.21 (29T, raw)",   29.0, 10.0,   "6.0 K")
    print_excl_row("YBCO p=0.12 (33.5T, CDW+, NoWipe)",  33.5, float(y12_r[2]), "LSCO p=0.155 (28T, peak)",    28.0,  0.620, "2.6 K")
    print_excl_row("YBCO p=0.12 (33.5T, CDW+, NoWipe)",  33.5, float(y12_r[0]), "LSCO p=0.171 (44.7T, subtr)", 44.7,  0.047, "1.3-1.5")

    print("  --- Bi2201 p=0.162 (28.5 T & 43 T, short-range RIXS CDW; NO I*T wipeout plot -> SUB-WIPEOUT REFS ONLY) ---")
    print_excl_row("Bi2201 p=0.162 (28.5T, SR-CDW, tot)", 28.5, float(bi162_28_r[0]),     "LSCO p=0.171 (44.7T, subtr)", 44.7, 0.047, "1.5-1.6")
    print_excl_row("Bi2201 p=0.162 (43.0T, SR-CDW, tot)", 43.0, float(bi162_43_r[0]),     "LSCO p=0.171 (44.7T, subtr)", 44.7, 0.038, "3.1 K")
    print_excl_row("Bi2201 p=0.162 (43.0T, SR-CDW, mag)", 43.0, 0.5*float(bi162_43_r[0]), "LSCO p=0.171 (44.7T, subtr)", 44.7, 0.038, "3.1 K")

    # ==========================================================================
    # SECTION 8: Corrected Eq. (7a)-(7c) Analysis -- Distributed P(tau_c),
    #            Unsampled T-Gaps, Breakdown Audit, and Static Bounds (Round 2)
    # ==========================================================================
    print("\n=== [8A] EQ. (7a)-(7c) SPECTRAL-KERNEL EFFICIENCY I_P(w_L; T) <= 1 & LOG-NORMAL BROADENING ===")
    for sig in (0.0, 1.0, 2.0, 3.0, 4.1, 5.0, 7.5, 9.0, 12.0):
        Ip = lognormal_peak_efficiency(sig)
        infl = 1.0 / np.sqrt(Ip)
        asym = ((2.0 / np.pi) ** 0.25) * np.sqrt(sig) if sig > 0 else 1.0
        print(f"  sigma = {sig:4.1f}: I_peak = {Ip:.4f} | upper-bound inflation 1/sqrt(I_peak) = {infl:.3f}x (asymp {asym:.3f}x)")
        assert 0.0 < Ip <= 1.0 + 1e-12
        if sig >= 7.5:
            assert abs(infl - asym) / asym < 0.03

    print("\n=== [8B] EQ. (7c) SINGLE-TAU AT MEASURED T_j vs. GAP-MINIMAX & DISTRIBUTED GLASSY BOUNDS ===")
    # Use the exact vector-extracted Section 7 arrays directly (single source of truth;
    # restores the 9.95 K point in YBCO p=0.108 and avoids rounding discrepancies).
    t_sweeps = [
        ("Bi2201 p=0.184 (28.5 T, CDW-free, non-wiped frac)", 28.5, list(zip(bi184_T, bi184_r))),
        ("Bi2201 p=0.198 (28.5 T, CDW-free, non-wiped frac)", 28.5, list(zip(bi198_T, bi198_r))),
        ("Bi2201 p=0.162 (28.5 T, SR-CDW, non-wiped frac)",   28.5, list(zip(bi162_28_T, bi162_28_r))),
        ("Bi2201 p=0.162 (43.0 T, SR-CDW, non-wiped frac)",   43.0, list(zip(bi162_43_T, bi162_43_r))),
        ("YBCO p=0.108 (28.5 T, CDW+, NO WIPEOUT Fig. 3g)",   28.5, list(zip(y108_T, y108_r))),
    ]

    glass_models = [
        ("Single-tau Arrhenius (dE=0, da=0)",             0.00, 0.0),
        ("Eu-LSCO p=0.21 glass (dE/E0=0.30, da=2.2)",     0.30, 2.2),
        ("LSCO p=0.148 34T glass (dE/E0=0.40, da=2.2)",   0.40, 2.2),
        ("LSCO p=0.148 19T glass (dE/E0=0.37, da=3.8)",   0.37, 3.8),
        ("Broad low-B/near-p* glass (dE/E0=0.42, da=9.0)",0.42, 9.0),
    ]

    nom_ratio = np.sqrt(Fc_cons / Fc_nom)  # converts cons m_ab bound to nom m_ab bound

    for title, B_T, pts in t_sweeps:
        wL = GAMMA_63CU * B_T
        tau_pk_ns = 1e9 / wL
        L_B = -np.log(wL * 0.02e-12)
        T_arr = np.array([p[0] for p in pts])
        r_arr = np.array([p[1] for p in pts])
        m1_c = np.sqrt(2.0 * wL * r_arr / (GAMMA_63CU ** 2 * Fc_cons)) * 1e3
        m1_n = m1_c * nom_ratio
        print(f"\n  {title} [tau_pk = {tau_pk_ns:.3f} ns, L = {L_B:.3f}]:")
        print(f"    Single-tau at measured T_j ONLY: m_BPP^(1) = [{np.min(m1_c):.2f}, {np.max(m1_c):.2f}] (cons) / [{np.min(m1_n):.2f}, {np.max(m1_n):.2f}] (nom) m_muB")
        for T_K, r_obs, mc, mn in zip(T_arr, r_arr, m1_c, m1_n):
            print(f"      T={T_K:4.1f} K (1/T1={r_obs:5.1f} s^-1): m_BPP^(1) = {mc:4.2f} (cons) / {mn:4.2f} (nom) m_muB")
        for mname, rde, da in glass_models:
            n_scan = 20000 if (rde == 0.0 and da == 0.0) else 400
            Tpk_grid = np.linspace(float(np.min(T_arr)), float(np.max(T_arr)), n_scan)
            E0_grid = L_B * Tpk_grid
            I_mat = spectral_efficiency_vinograd(T_arr, E0_grid, rde, da, 0.02e-12, B_T, GAMMA_63CU)
            assert np.all((I_mat >= 0.0) & (I_mat <= 1.0 + 1e-12))
            bnds_c = np.min(m1_c[:, None] / np.sqrt(np.maximum(I_mat, 1e-300)), axis=0)
            imax = int(np.argmax(bnds_c))
            # Also evaluate specifically at measured T_j
            I_meas = spectral_efficiency_vinograd(T_arr, L_B * T_arr, rde, da, 0.02e-12, B_T, GAMMA_63CU)
            b_meas_c = np.min(m1_c[:, None] / np.sqrt(np.maximum(I_meas, 1e-300)), axis=0)
            extra = ""
            if "p=0.184" in title:
                gm = (Tpk_grid >= 4.2) & (Tpk_grid <= 12.1)
                ig = int(np.argmax(bnds_c[gm]))
                extra = f" | gap[4.2-12.1] max={bnds_c[gm][ig]:5.2f} (T_pk={Tpk_grid[gm][ig]:4.1f} K)"
            print(f"    {mname:48s}: at-T_j=[{np.min(b_meas_c):4.2f},{np.max(b_meas_c):4.2f}] | minimax[T_min,T_max]={bnds_c[imax]:5.2f} cons / {bnds_c[imax]*nom_ratio:5.2f} nom (T_pk={Tpk_grid[imax]:4.1f} K){extra}")

    # Explicit verification assertions on key Round-2 numbers
    wL_28 = GAMMA_63CU * 28.5
    L_28 = -np.log(wL_28 * 0.02e-12)
    T184 = bi184_T
    r184 = bi184_r
    m1_184 = np.sqrt(2.0 * wL_28 * r184 / (GAMMA_63CU ** 2 * Fc_cons)) * 1e3
    Tpk_184_fine = np.linspace(float(T184[0]), float(T184[-1]), 20000)
    b_184_1tau = np.min(m1_184[:, None] / np.sqrt(np.maximum(spectral_efficiency_vinograd(T184, L_28 * Tpk_184_fine, 0.0, 0.0, 0.02e-12, 28.5), 1e-300)), axis=0)
    assert 6.15 <= float(np.max(b_184_1tau)) <= 6.20, "Bi2201 p=0.184 single-tau Arrhenius gap max check"

    print("\n=== [8C] MODEL-DEPENDENCE & BREAKDOWN AUDIT (PROVING NO MODEL-INDEPENDENT UPPER BOUND FROM EQ. 5) ===")
    print("  1) tau_inf sensitivity for Bi2201 p=0.184 across [1.8, 20.1] K and [4.2, 12.1] K gap (all 4 glass models + 1-tau):")
    Tpk_184 = np.linspace(float(T184[0]), float(T184[-1]), 400)
    gm184_fine = (Tpk_184_fine >= 4.2) & (Tpk_184_fine <= 12.1)
    gm184 = (Tpk_184 >= 4.2) & (Tpk_184 <= 12.1)
    for tau_ps in (0.002, 0.02, 0.2):
        Lt = -np.log(wL_28 * tau_ps * 1e-12)
        parts = []
        for lbl, rde, da in [
            ("1-tau", 0.0, 0.0),
            ("Eu21(0.30,2.2)", 0.30, 2.2),
            ("LSCO148(0.40,2.2)", 0.40, 2.2),
            ("LSCO148_19(0.37,3.8)", 0.37, 3.8),
            ("Broad(0.42,9.0)", 0.42, 9.0),
        ]:
            grid = Tpk_184_fine if (rde == 0.0 and da == 0.0) else Tpk_184
            gm = gm184_fine if (rde == 0.0 and da == 0.0) else gm184
            Im = spectral_efficiency_vinograd(T184, Lt * grid, rde, da, tau_ps * 1e-12, 28.5)
            bc = np.min(m1_184[:, None] / np.sqrt(np.maximum(Im, 1e-300)), axis=0)
            parts.append(f"{lbl}: all={np.max(bc):5.2f}/gap={np.max(bc[gm]):5.2f}")
        print(f"    tau_inf={tau_ps:5.3f} ps (L={Lt:5.2f}): " + " | ".join(parts))

    print("  2) Sharp Vogel-Fulcher-Tammann (VFT) freezing inside 4.2-12.1 K gap of Bi2201 p=0.184 (T_pk=7.0 K):")
    for T_VF in (0.0, 2.0, 4.5, 6.0):
        E0_vf = L_28 * (7.0 - T_VF)
        I_all = np.where(
            T184 <= T_VF,
            0.0,
            1.0 / np.cosh(np.clip(ac_vin + E0_vf / np.maximum(T184 - T_VF, 1e-12) + np.log(wL_28), -700.0, 700.0)),
        )
        b_all = np.where(I_all == 0.0, np.inf, m1_184 / np.sqrt(np.maximum(I_all, 1e-300)))
        b_min = float(np.min(b_all))
        print(f"    T_VF={T_VF:3.1f} K (E0={E0_vf:5.1f} K): I(4.2)={I_all[3]:.2e}, I(12.1)={I_all[4]:.2e} -> Eq.(7c) bound = {b_min:6.2f} m_muB (cons)")
        if T_VF == 6.0:
            assert b_min > 40.0, "Confirm VFT gap hiding exceeds Cu wipeout threshold"

    print("  3) Sub-T_min freezing (T_pk < T_min) for Bi2201 p=0.198 (T_min=4.86 K) & Bi2201 p=0.184 (T_min=1.8 K):")
    T198 = bi198_T
    r198 = bi198_r
    m1_198 = np.sqrt(2.0 * wL_28 * r198 / (GAMMA_63CU ** 2 * Fc_cons)) * 1e3
    for Tpk in (1.0, 1.5, 2.0, 2.6):
        vals = []
        for lbl, rde, da in [("1-tau", 0.0, 0.0), ("Eu21(0.30,2.2)", 0.30, 2.2), ("LSCO148(0.40,2.2)", 0.40, 2.2), ("Broad(0.42,9.0)", 0.42, 9.0)]:
            Im = spectral_efficiency_vinograd(T198, [L_28 * Tpk], rde, da, 0.02e-12, 28.5)[:, 0]
            vals.append(f"{lbl}={np.min(m1_198 / np.sqrt(np.maximum(Im, 1e-300))):5.2f}")
        print(f"    Bi2201 p=0.198, T_pk={Tpk:3.1f} K: " + " | ".join(vals) + " m_muB")
    for Tpk in (0.5, 1.0, 1.5):
        vals = []
        for lbl, rde, da in [("1-tau", 0.0, 0.0), ("Eu21(0.30,2.2)", 0.30, 2.2), ("LSCO148(0.40,2.2)", 0.40, 2.2), ("Broad(0.42,9.0)", 0.42, 9.0)]:
            Im = spectral_efficiency_vinograd(T184, [L_28 * Tpk], rde, da, 0.02e-12, 28.5)[:, 0]
            vals.append(f"{lbl}={np.min(m1_184 / np.sqrt(np.maximum(Im, 1e-300))):5.2f}")
        print(f"    Bi2201 p=0.184, T_pk={Tpk:3.1f} K: " + " | ".join(vals) + " m_muB")

    # 8D: Direct Bi2201 p=0.162 measured 1/T2 at 45 T (Mei 2012 Fig. 2a)
    print("\n=== [8D] Bi2201 p=0.162 MEASURED 1/T2(45 T, Mei 2012 Fig. 2a) -- EQ. (7c) SINGLE-TAU vs DISTRIBUTED ===")
    wL_45 = GAMMA_63CU * 45.0
    L_45 = -np.log(wL_45 * 0.02e-12)
    T_t2 = np.array([2.0, 7.0, 17.0])
    t2_vals = np.array([3500.0, 4000.0, 5500.0])
    m1_t2 = np.sqrt(2.0 * wL_45 * (t2_vals / 3.5) / (GAMMA_63CU ** 2 * Fc_cons)) * 1e3
    for T_K, t2_inv, m1v in zip(T_t2, t2_vals, m1_t2):
        # Evaluated at T_pk = T_K (measured temperature) under Eu21, LSCO148, Broad glass
        I_eu = float(spectral_efficiency_vinograd([T_K], [L_45 * T_K], 0.30, 2.2, 0.02e-12, 45.0)[0, 0])
        I_l148 = float(spectral_efficiency_vinograd([T_K], [L_45 * T_K], 0.40, 2.2, 0.02e-12, 45.0)[0, 0])
        I_br = float(spectral_efficiency_vinograd([T_K], [L_45 * T_K], 0.42, 9.0, 0.02e-12, 45.0)[0, 0])
        print(f"  T={T_K:4.1f} K (1/T2={t2_inv:.0f} s^-1): single-tau m_BPP^(1) = {m1v:.2f} | dist. glass = {m1v/np.sqrt(I_eu):.2f} (Eu21) / {m1v/np.sqrt(I_l148):.2f} (LSCO148) / {m1v/np.sqrt(I_br):.2f} (broad) m_muB")

    # 8E: Genuine model-independent static bounds (Zeeman 2nd-order linewidth & Hg1201 elastic NS)
    print("\n=== [8E] MODEL-INDEPENDENT STATIC BOUNDS (ZEEMAN LINEWIDTH & Hg1201 ELASTIC NEUTRON) ===")
    for label, B_T, dB_det, A_z in [
        ("Bi2201 p=0.162 (30 T, 4.2 K, Mei 2012 Sec. II.D)", 30.0, 0.0160, 19.4),
        ("YBCO p=0.108 (28.5 T, 1.5 K, Wu 2011 p. 5)",       28.5, 0.0614, 30.7),
        ("YBCO p=0.108 (30.0 T, 1.5 K, Wu 2011 p. 5)",       30.0, 0.0614, 30.7),
    ]:
        m_z = dB_det / A_z * 1e3
        h_2 = np.sqrt(2.0 * B_T * dB_det)
        m_ab_c = h_2 / np.sqrt(Fc_cons) * 1e3
        m_ab_n = h_2 / np.sqrt(Fc_nom) * 1e3
        print(f"  {label:50s}: m_z <= {m_z:.2f} m_muB | m_ab(m_z=0) <= {m_ab_c:.1f} (cons) / {m_ab_n:.1f} (nom) m_muB")
        assert m_ab_c > 86.0, "Confirm conservative 2nd-order bound exceeds all LSCO moments (<= 86 m_muB)"

    sigma_per_muB2 = 1000.0 * GAMMA_RE_SQ / 4.0  # 72.625 mbarn / mu_B^2
    tau_ns_res = HBAR_EVS / (0.6e-3)             # 1.10 ps
    m_Hg_comm_lo = np.sqrt(0.4 / (sigma_per_muB2 * 0.80 * 1.0)) * 1e3
    m_Hg_comm_hi = np.sqrt(0.4 / (sigma_per_muB2 * 0.60 * 0.5)) * 1e3
    m_Hg_ic_hi   = np.sqrt(0.4 * 2.0 / (sigma_per_muB2 * 0.60 * 0.5)) * 1e3
    print(f"  Hg1201-UD55 (p=0.064, B=0, sigma_el < 0.4 mbarn, tau_c > {tau_ns_res*1e12:.2f} ps):")
    print(f"    Commensurate m_AF <= {m_Hg_comm_lo:.1f}-{m_Hg_comm_hi:.1f} m_muB | IC 2-domain m_AF <= {m_Hg_ic_hi:.1f} m_muB")

    # ==========================================================================
    # SECTION 9: Harmonized Low-Energy Spectral Slope S0 (CDW-Free vs CDW-Bearing)
    # ==========================================================================
    print("\n=== [9] HARMONIZED w->0 AF SPECTRAL SLOPE S0 [muB^2 eV^-2 f.u.^-1] ===")
    def calc_S0(invT1T, gamma_n, Fc_T2):
        return invT1T / (2.0 * KB_EV * HBAR_EVS * (gamma_n ** 2) * Fc_T2)

    rows = [
        # Strictly CDW-free (or nearly CDW-free) pseudogap samples
        ("CDW-FREE", "Bi2201 p=0.184 (28.5T, 1.8K, tot)",       "63Cu",  5.170, GAMMA_63CU,  Fc_cons, Fc_nom),
        ("CDW-FREE", "Bi2201 p=0.198 (28.5T, 4.9K, tot)",       "63Cu",  9.220, GAMMA_63CU,  Fc_cons, Fc_nom),
        ("CDW-FREE", "Bi2201 p=0.198 (28.5T, 4.9K, 50% mag)",   "63Cu",  4.610, GAMMA_63CU,  Fc_cons, Fc_nom),
        # Comparison samples with static / short-range CDW order
        ("CDW-BEARING", "LSCO p=0.122 (28T, 17K, static CDW)",  "139La", 2.700, GAMMA_139LA, 0.13**2, 0.17**2),
        ("CDW-BEARING", "LSCO p=0.148 (34T, 6-7K, RXS/beta)",   "139La", 1.250, GAMMA_139LA, 0.13**2, 0.17**2),
        ("CDW-BEARING", "LSCO p=0.155 (28T, 2.6K, RXS/beta)",   "139La", 0.240, GAMMA_139LA, 0.13**2, 0.17**2),
        ("CDW-BEARING", "LSCO p=0.171 (44.7T, 1.5K, RXS/beta)", "139La", 0.031, GAMMA_139LA, 0.13**2, 0.17**2),
        ("CDW-BEARING", "Eu-LSCO p=0.21 (29T, 6K, LTT CDW)",    "139La", 1.670, GAMMA_139LA, 0.13**2, 0.17**2),
        ("CDW-BEARING", "YBCO p=0.108 (28.5T, 1.4K, 3D CDW)",   "63Cu",  5.730, GAMMA_63CU,  Fc_cons, Fc_nom),
        ("CDW-BEARING", "YBCO p=0.108 (28.5T, 6.8K, 3D CDW)",   "63Cu",  5.690, GAMMA_63CU,  Fc_cons, Fc_nom),
        ("CDW-BEARING", "YBCO p=0.12 (33.5T, 4.2K, 3D CDW)",    "63Cu",  3.160, GAMMA_63CU,  Fc_cons, Fc_nom),
        ("CDW-BEARING", "Bi2201 p=0.162 (28.5T, 1.6K, tot)",    "63Cu",  4.240, GAMMA_63CU,  Fc_cons, Fc_nom),
        ("CDW-BEARING", "Bi2201 p=0.162 (43T, 3.1K, tot)",      "63Cu",  4.500, GAMMA_63CU,  Fc_cons, Fc_nom),
        ("CDW-BEARING", "Bi2201 p=0.162 (43T, 3.1K, 50% mag)",  "63Cu",  2.250, GAMMA_63CU,  Fc_cons, Fc_nom),
        # Overdoped > p* benchmarks
        ("OVERDOPED>p*", "LSCO p=0.210 (45T, 1.5K)",            "139La", 0.005, GAMMA_139LA, 0.13**2, 0.17**2),
        ("OVERDOPED>p*", "LSCO p=0.250 (26T, 1.34K exc)",       "139La", 0.008, GAMMA_139LA, 0.13**2, 0.17**2),
    ]
    S0_dict = {}
    print(f"  {'Class':12s} | {'System & Conditions':38s} | {'Nuc':>5} | {'1/T1T':>6} | {'S0_lo':>10} {'S0_hi':>10}")
    for cls, lbl, nuc, rate, gam, f_lo, f_hi in rows:
        s_lo = calc_S0(rate, gam, f_hi)
        s_hi = calc_S0(rate, gam, f_lo)
        S0_dict[lbl] = (s_lo, s_hi)
        print(f"  {cls:12s} | {lbl:38s} | {nuc:>5} | {rate:6.3f} | {s_lo:10.1f} {s_hi:10.1f}")
    print(f"  {'OVERDOPED>p*':12s} | {'LSCO p=0.22 (B=0 INS, 26K, Zhu 2023)':38s} | {'INS':>5} | {'---':>6} | {S0_loc_22:10.1f} {S0_loc_22:10.1f}")

    # Conservative S0 separation ratios (lower bound of La-214 / upper bound of Cu target)
    r_S0_171_Bi184 = S0_dict["LSCO p=0.171 (44.7T, 1.5K, RXS/beta)"][0] / S0_dict["Bi2201 p=0.184 (28.5T, 1.8K, tot)"][1]
    r_S0_148_Y108  = S0_dict["LSCO p=0.148 (34T, 6-7K, RXS/beta)"][0]   / S0_dict["YBCO p=0.108 (28.5T, 6.8K, 3D CDW)"][1]
    r_S0_171_Y108  = S0_dict["LSCO p=0.171 (44.7T, 1.5K, RXS/beta)"][0] / S0_dict["YBCO p=0.108 (28.5T, 1.4K, 3D CDW)"][1]
    print("\n  Conservative S0 ratios (La-214 S0_lo / Cu S0_hi, matching T):")
    print(f"    LSCO p=0.171 (1.5K) vs CDW-free Bi2201 p=0.184 (1.8K, tot): >= {r_S0_171_Bi184:.1f}x")
    print(f"    LSCO p=0.148 (6-7K) vs CDW+ YBCO p=0.108 (6.8K, NoWipe):    >= {r_S0_148_Y108:.0f}x")
    print(f"    LSCO p=0.171 (1.5K) vs CDW+ YBCO p=0.108 (1.4K, NoWipe):    >= {r_S0_171_Y108:.1f}x")
    assert r_S0_171_Bi184 > 55.0
    assert r_S0_148_Y108 > 2000.0

    # Korringa check for Bi2201 p=0.162 (Mei 2012 K_s(0) = 0.15%)
    Korr_const = (HBAR_EVS / (4.0 * np.pi * KB_EV)) * ((GAMMA_E / GAMMA_63CU) ** 2)
    T1T_Korr_Bi = (0.0015 ** 2) / Korr_const
    K_alpha_28_tot = 4.24 / T1T_Korr_Bi
    K_alpha_43_tot = 4.50 / T1T_Korr_Bi
    K_alpha_43_mag = 2.25 / T1T_Korr_Bi
    print(f"\n  Korringa baseline for Bi2201 p=0.162 (K_s(0)=0.15%, S_63={Korr_const:.3e} s K): (1/T1T)_Korr = {T1T_Korr_Bi:.2f} s^-1 K^-1")
    print(f"  K(alpha): {K_alpha_28_tot:.2f} (28.5T 1.6K tot) | {K_alpha_43_tot:.2f} (43T 3.1K tot) | {K_alpha_43_mag:.2f} (43T 3.1K 50% mag)")

    print("\nALL CHECKS PASSED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
